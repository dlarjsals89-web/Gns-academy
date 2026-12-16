-- =====================================================================
-- GNS 진도표 학생 앱 · 로그인(RPC) SQL
--   실행 방법: Supabase → SQL Editor → 아래 전체를 붙여넣고 Run (한 번만)
--   · 여러 번 실행해도 안전합니다 (idempotent).
--   · 기존 학원 태블릿(exam-zone.html · roster.html · world.html · report.html)이
--     쓰는 public.gns_state 표와 정책은 건드리지 않습니다.
--   · 학생 데이터는 지금처럼 public.gns_state (id = 'gns-main') 의
--     students · exams JSON 안에 있고, 아래 함수들이 그 안에서 읽습니다.
--
--   만드는 것
--     1) gns_sessions        로그인 세션(토큰) 표 — 앱에서만 via 함수로 접근 (RLS + 권한 차단)
--     2) gns_login_attempts  비밀번호 시도 횟수 표 — 5번 틀리면 10분 잠금
--     3) gns_student_login(이름, 4자리 PIN, 학년[선택])
--          → 성공: { ok:true, token, sid, name, grade, expiresAt, expiresIn }
--          → 실패: { ok:false, error:'WRONG_PIN'|'LOCKED'|'NOT_FOUND'|'AMBIGUOUS_NAME'|
--                                    'PIN_NOT_SET'|'PIN_UNSUPPORTED'|'BAD_INPUT'|'NO_DATA', message, ... }
--     4) gns_student_pull(token)
--          → { ok:true, student(pin·memo 제외), records(본인 것만), updated_at }
--     5) gns_student_logout(token)
--
--   PIN 검증식 (웹 math-3d.html · roster.html 과 같은 방식)
--      SHA-256( 'gns-pin:' || salt || ':' || pin ) = pin.hash   (hex, 소문자)
-- =====================================================================

create extension if not exists pgcrypto;

-- ---------------------------------------------------------------------
-- 1) 세션 표
-- ---------------------------------------------------------------------
create table if not exists public.gns_sessions (
  token      text primary key,
  sid        text not null,
  name       text not null,
  grade      text,
  created_at timestamptz not null default now(),
  expires_at timestamptz not null
);

create index if not exists gns_sessions_sid_idx on public.gns_sessions (sid);
create index if not exists gns_sessions_expires_idx on public.gns_sessions (expires_at);

-- 앱(anon)이 REST 로 이 표를 직접 읽고/쓰지 못하게 막는다. 함수(SECURITY DEFINER)만 접근.
alter table public.gns_sessions enable row level security;
revoke all on table public.gns_sessions from anon, authenticated;

-- ---------------------------------------------------------------------
-- 2) 로그인 시도 횟수 표 (이름 기준 · 5회 실패 → 10분 잠금)
-- ---------------------------------------------------------------------
create table if not exists public.gns_login_attempts (
  k            text primary key,          -- 소문자·공백제거 이름
  fails        int not null default 0,
  locked_until timestamptz,
  updated_at   timestamptz not null default now()
);

alter table public.gns_login_attempts enable row level security;
revoke all on table public.gns_login_attempts from anon, authenticated;

-- ---------------------------------------------------------------------
-- 3) gns_student_login — 이름 + 4자리 PIN 확인 → 세션 토큰 발급
-- ---------------------------------------------------------------------
create or replace function public.gns_student_login(
  p_name  text,
  p_pin   text,
  p_grade text default null
) returns jsonb
language plpgsql
security definer
set search_path = public, extensions, pg_temp
as $$
declare
  v_key     text := lower(btrim(coalesce(p_name, '')));
  v_pin     text := btrim(coalesce(p_pin, ''));
  v_grade   text := nullif(btrim(coalesce(p_grade, '')), '');
  v_now     timestamptz := now();
  v_state   record;
  v_doc     jsonb;
  v_matches jsonb;
  v_count   int;
  v_grades  jsonb;
  v_stu     jsonb;
  v_sid     text;
  v_name    text;
  v_sgrade  text;
  v_pin_rec jsonb;
  v_alg     text;
  v_hash    text;
  v_locked  timestamptz;
  v_fails   int;
  v_token   text;
  v_exp     timestamptz;
begin
  -- 기본 검사
  if v_key = '' or v_pin = '' then
    return jsonb_build_object('ok', false, 'error', 'BAD_INPUT',
      'message', '이름과 4자리 비밀번호를 넣어 주세요.');
  end if;
  if v_pin !~ '^[0-9]{4}$' then
    return jsonb_build_object('ok', false, 'error', 'BAD_INPUT',
      'message', '비밀번호는 숫자 4자리예요.');
  end if;

  -- 잠금 확인 (5회 실패 → 10분)
  select locked_until into v_locked
    from public.gns_login_attempts
   where k = v_key;
  if v_locked is not null and v_locked > v_now then
    return jsonb_build_object('ok', false, 'error', 'LOCKED',
      'message', '비밀번호를 5번 틀려서 잠시 잠겼어요. 잠시 후 다시 해 주세요.',
      'retryAfter', ceil(extract(epoch from (v_locked - v_now)))::int);
  end if;

  -- 학원 기록 읽기
  select students, exams, updated_at
    into v_state
    from public.gns_state
   where id = 'gns-main';
  if not found or v_state.students is null then
    return jsonb_build_object('ok', false, 'error', 'NO_DATA',
      'message', '학원 기록을 찾지 못했어요. 잠시 후 다시 해 주세요.');
  end if;
  v_doc := v_state.students;

  -- 같은 이름 후보 (시범 학생·지운 학생 제외)
  select coalesce(jsonb_agg(s), '[]'::jsonb)
    into v_matches
    from jsonb_array_elements(coalesce(v_doc -> 'students', '[]'::jsonb)) as s
   where jsonb_typeof(s) = 'object'
     and coalesce(s -> 'demo', 'false'::jsonb) <> 'true'::jsonb
     and coalesce(v_doc -> 'deleted' ->> (s ->> 'id'), '') = ''
     and lower(btrim(coalesce(s ->> 'name', ''))) = v_key;

  v_count := jsonb_array_length(v_matches);
  if v_count = 0 then
    return jsonb_build_object('ok', false, 'error', 'NOT_FOUND',
      'message', '이 이름으로 등록된 학생을 찾지 못했어요. 이름을 다시 확인해 주세요.');
  end if;

  -- 동명이인: 학년(p_grade)으로 구분
  if v_count > 1 and v_grade is not null then
    select coalesce(jsonb_agg(s), '[]'::jsonb)
      into v_matches
      from jsonb_array_elements(v_matches) as s
     where btrim(coalesce(s ->> 'grade', '')) = v_grade;
    v_count := jsonb_array_length(v_matches);
  end if;

  if v_count > 1 then
    select coalesce(jsonb_agg(distinct btrim(coalesce(s ->> 'grade', ''))), '[]'::jsonb)
      into v_grades
      from jsonb_array_elements(v_matches) as s
     where btrim(coalesce(s ->> 'grade', '')) <> '';
    return jsonb_build_object('ok', false, 'error', 'AMBIGUOUS_NAME',
      'message', '같은 이름이 여러 명이에요. 학년을 골라 주세요.',
      'grades', v_grades);
  elsif v_count = 0 then
    return jsonb_build_object('ok', false, 'error', 'NOT_FOUND',
      'message', '그 학년에는 이 이름의 학생이 없어요.');
  end if;

  v_stu    := v_matches -> 0;
  v_sid    := btrim(coalesce(v_stu ->> 'id', ''));
  v_name   := btrim(coalesce(v_stu ->> 'name', ''));
  v_sgrade := btrim(coalesce(v_stu ->> 'grade', ''));
  v_pin_rec := v_stu -> 'pin';

  -- 아직 4자리 비밀번호를 정하지 않은 학생
  if v_pin_rec is null
     or jsonb_typeof(v_pin_rec) <> 'object'
     or coalesce(v_pin_rec ->> 'hash', '') = '' then
    return jsonb_build_object('ok', false, 'error', 'PIN_NOT_SET',
      'message', '아직 비밀번호가 정해지지 않았어요. 선생님께 받아 주세요.');
  end if;

  v_alg  := lower(coalesce(nullif(btrim(v_pin_rec ->> 'alg'), ''), 'sha256'));
  v_hash := lower(btrim(coalesce(v_pin_rec ->> 'hash', '')));
  if v_alg <> 'sha256' then
    -- 아주 오래된 브라우저에서만 쓰는 대체 해시(fnv) — 서버에서 확인할 수 없다
    return jsonb_build_object('ok', false, 'error', 'PIN_UNSUPPORTED',
      'message', '선생님께 비밀번호를 다시 정해 달라고 해 주세요.');
  end if;

  -- PIN 검증
  if encode(digest('gns-pin:' || coalesce(v_pin_rec ->> 'salt', '') || ':' || v_pin, 'sha256'), 'hex') <> v_hash then
    insert into public.gns_login_attempts as a (k, fails, locked_until, updated_at)
    values (v_key, 1, null, v_now)
    on conflict (k) do update
      set fails = case
                    when a.locked_until is not null and a.locked_until <= v_now then 1
                    else a.fails + 1
                  end,
          locked_until = null,
          updated_at = v_now
    returning fails into v_fails;

    if coalesce(v_fails, 1) >= 5 then
      update public.gns_login_attempts
         set fails = 0, locked_until = v_now + interval '10 minutes', updated_at = v_now
       where k = v_key;
      return jsonb_build_object('ok', false, 'error', 'LOCKED',
        'message', '비밀번호를 5번 틀렸어요. 10분 뒤에 다시 해 주세요.',
        'retryAfter', 600);
    end if;

    return jsonb_build_object('ok', false, 'error', 'WRONG_PIN',
      'message', '비밀번호가 맞지 않아요.',
      'remaining', 5 - coalesce(v_fails, 1));
  end if;

  -- 성공 — 시도 횟수 지우고, 오래된 세션 정리하고, 새 토큰 발급
  delete from public.gns_login_attempts where k = v_key;
  delete from public.gns_sessions where expires_at <= v_now;

  v_token := encode(gen_random_bytes(24), 'hex');   -- 48자리 hex
  v_exp   := v_now + interval '30 days';
  insert into public.gns_sessions (token, sid, name, grade, created_at, expires_at)
  values (v_token, v_sid, v_name, v_sgrade, v_now, v_exp);

  return jsonb_build_object(
    'ok', true,
    'token', v_token,
    'sid', v_sid,
    'name', v_name,
    'grade', v_sgrade,
    'expiresAt', to_char(v_exp at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"'),
    'expiresIn', extract(epoch from (v_exp - v_now))::bigint
  );
end;
$$;

-- ---------------------------------------------------------------------
-- 4) gns_student_pull — 세션 토큰 확인 후 본인 데이터만 돌려준다
--    · 학생 객체 1명 (pin · memo 제외)
--    · 그 학생의 시험 기록(exams.records)만
-- ---------------------------------------------------------------------
create or replace function public.gns_student_pull(
  p_token text
) returns jsonb
language plpgsql
security definer
set search_path = public, extensions, pg_temp
as $$
declare
  v_token  text := btrim(coalesce(p_token, ''));
  v_now    timestamptz := now();
  v_sess   public.gns_sessions%rowtype;
  v_state  record;
  v_stu    jsonb;
  v_records jsonb;
begin
  if v_token = '' then
    return jsonb_build_object('ok', false, 'error', 'INVALID_TOKEN',
      'message', '다시 로그인해 주세요.');
  end if;

  select * into v_sess
    from public.gns_sessions
   where token = v_token and expires_at > v_now
   limit 1;
  if not found then
    return jsonb_build_object('ok', false, 'error', 'INVALID_TOKEN',
      'message', '로그인이 끝났어요. 다시 로그인해 주세요.');
  end if;

  select students, exams, updated_at
    into v_state
    from public.gns_state
   where id = 'gns-main';
  if not found or v_state.students is null then
    return jsonb_build_object('ok', false, 'error', 'NO_DATA',
      'message', '학원 기록을 찾지 못했어요.');
  end if;

  -- 이 학생 1명 — pin·memo 는 절대 내려보내지 않는다
  select (s - 'pin' - 'memo')
    into v_stu
    from jsonb_array_elements(coalesce(v_state.students -> 'students', '[]'::jsonb)) as s
   where jsonb_typeof(s) = 'object'
     and btrim(coalesce(s ->> 'id', '')) = v_sess.sid
   limit 1;
  if v_stu is null then
    return jsonb_build_object('ok', false, 'error', 'STUDENT_GONE',
      'message', '학생 정보를 찾지 못했어요. 선생님께 알려 주세요.');
  end if;

  -- 이 학생의 시험 기록만 (데모 제외 · studentId 우선, 없으면 이름)
  select coalesce(jsonb_agg(r), '[]'::jsonb)
    into v_records
    from jsonb_array_elements(coalesce(v_state.exams -> 'records', '[]'::jsonb)) as r
   where jsonb_typeof(r) = 'object'
     and coalesce(r -> 'demo', 'false'::jsonb) <> 'true'::jsonb
     and (
           btrim(coalesce(r ->> 'studentId', '')) = v_sess.sid
           or (
             coalesce(btrim(r ->> 'studentId'), '') = ''
             and btrim(coalesce(r ->> 'name', '')) = v_sess.name
           )
         );

  return jsonb_build_object(
    'ok', true,
    'student', v_stu,
    'records', v_records,
    'updated_at', v_state.updated_at
  );
end;
$$;

-- ---------------------------------------------------------------------
-- 5) gns_student_logout — 세션 토큰 삭제
-- ---------------------------------------------------------------------
create or replace function public.gns_student_logout(
  p_token text
) returns jsonb
language plpgsql
security definer
set search_path = public, extensions, pg_temp
as $$
declare
  v_token text := btrim(coalesce(p_token, ''));
begin
  if v_token <> '' then
    delete from public.gns_sessions where token = v_token;
  end if;
  return jsonb_build_object('ok', true);
end;
$$;

-- ---------------------------------------------------------------------
-- 6) 실행 권한 — 앱(anon)이 RPC 로 부를 수 있게
-- ---------------------------------------------------------------------
revoke all on function public.gns_student_login(text, text, text) from public;
revoke all on function public.gns_student_pull(text) from public;
revoke all on function public.gns_student_logout(text) from public;

grant execute on function public.gns_student_login(text, text, text) to anon, authenticated;
grant execute on function public.gns_student_pull(text) to anon, authenticated;
grant execute on function public.gns_student_logout(text) to anon, authenticated;

-- 확인 (선택) — Supabase Table Editor 에서는 gns_sessions · gns_login_attempts 가 보이면 정상
-- select proname, pg_get_function_identity_arguments(oid) from pg_proc
--  where proname in ('gns_student_login', 'gns_student_pull', 'gns_student_logout');
