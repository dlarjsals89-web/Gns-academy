-- =====================================================================
-- GNS 진도표 학생 앱 · 로그인(RPC) SQL  (v1.4 — 비밀번호 미설정 학생은 이름만으로 로그인)
--   실행 방법: Supabase → SQL Editor → 아래 전체를 붙여넣고 Run (한 번만 · 다시 실행해도 안전)
--   · v1.2.1 앱의 '원장 이름 로그인'을 쓰려면 이 파일을 SQL Editor 에서 한 번 다시 실행해야 합니다.
--   · v1.4 — 비밀번호를 아직 정하지 않은 학생은 비밀번호 칸을 비워 두고 이름만 넣어 로그인할 수 있습니다(응답에 pinNotSet:true).
--            비밀번호가 이미 있는 학생은 빈 비번을 받지 않고, 원장('임건민'·'원장'·'원장님'·'principal')은 빈 비번을 절대 허용하지 않습니다.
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
--          → 성공: { ok:true, token, sid, name, grade, expiresAt, expiresIn, pinNotSet? }
--          → 실패: { ok:false, error:'WRONG_PIN'|'LOCKED'|'NOT_FOUND'|'AMBIGUOUS_NAME'|
--                                    'PIN_NOT_SET'|'PIN_UNSUPPORTED'|'BAD_INPUT'|'NO_DATA', message, ... }
--        · 원장 이름 로그인 (v1.2.1)
--          입력한 이름이 '임건민' · '원장' · '원장님' · 'principal' 이고(일반 학생 명부에서 못 찾았을 때),
--          PIN 이 원장 PIN 이면 sid='principal', name='임건민 (원장)', grade='전체' 세션을 발급합니다.
--          원장 PIN 우선순위: gns_state(students 문서)의 adminPin → settings.adminPin
--          (v1.3: 기본값 9393 은 더 이상 받지 않음 · 원장 PIN 4~8자리 · 원장은 3회 실패 → 1시간 잠금)
--          원장 PIN 설정(SQL Editor 에서 원장님이 직접, 숫자 부분만 바꿔 실행):
--            update public.gns_state set students = jsonb_set(students, '{adminPin}',
--              to_jsonb(encode(extensions.digest('여기에새PIN', 'sha256'), 'hex'))) where id = 'gns-main';
--          (adminPin 은 4자리 평문 · SHA-256 hex 64자리 · gns-wallet 원장 잠금 해시(FNV-1a 8자리) ·
--           {pin:'9393'} 또는 {salt,hash,alg:'sha256'} 객체를 모두 받습니다.)
--          원장 이름들은 한 잠금 칸 '@principal' 을 함께 씀 (v1.3: 3회 실패 → 1시간 잠금).
--     4) gns_student_pull(token)
--          → { ok:true, student(pin·memo 제외), records(본인 것만), updated_at }
--          · sid='principal' 세션이면 개인정보 없는 원장 체험용 학생 객체
--            { id:'principal', name:'임건민 (원장)', grade:'전체', statuses:{}, conquest:{}, avatar } 와
--            records: [] 를 돌려줍니다 (다른 학생 정보는 절대 내려보내지 않음).
--     5) gns_student_logout(token)
--
--   PIN 검증식 (웹 math-3d.html · roster.html 과 같은 방식)
--      SHA-256( 'gns-pin:' || salt || ':' || pin ) = pin.hash   (hex, 소문자)
-- =====================================================================

create extension if not exists pgcrypto;

-- ---------------------------------------------------------------------
-- 0) 원장 잠금 해시 도우미 — gns-wallet.js 의 pinHash 와 같은 FNV-1a 32bit
--      pinHash(v) = fnv1a( 'gns.9393::' || v )  → 8자리 hex
--    (gns_student_login 안에서만 부르므로 anon 실행 권한은 주지 않는다)
-- ---------------------------------------------------------------------
create or replace function public.gns_pin_fnv1a(p_text text) returns text
language plpgsql
immutable
as $$
declare
  v_h bigint := 2166136261;
  v_i int;
  v_n int := char_length(coalesce(p_text, ''));
begin
  for v_i in 1..v_n loop
    v_h := ((v_h # ascii(substr(p_text, v_i, 1))::bigint) * 16777619) & 4294967295;
  end loop;
  return lpad(to_hex(v_h), 8, '0');
end;
$$;

revoke all on function public.gns_pin_fnv1a(text) from public;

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
--    · 원장 이름(임건민·원장·원장님·principal)은 함께 '@principal' 칸에 센다 (v1.2.1)
-- ---------------------------------------------------------------------
create table if not exists public.gns_login_attempts (
  k            text primary key,          -- 소문자·공백제거 이름 (원장은 '@principal')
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
  -- v1.2.1 원장 이름 로그인
  v_is_principal boolean := false;
  v_att_key text;
  v_adm_j   jsonb;
  v_adm     text;
  v_ok      boolean := false;
  v_pname   text := '임건민 (원장)';
  v_pgrade  text := '전체';
begin
  -- 기본 검사 (v1.4 — 비밀번호는 비워 둘 수 있다. 학생은 이름만으로 로그인, 원장은 빈 비번 금지)
  if v_key = '' then
    return jsonb_build_object('ok', false, 'error', 'BAD_INPUT',
      'message', '이름을 넣어 주세요.');
  end if;
  -- 원장 호칭/성함인가 · 시도 횟수 칸(원장 이름들은 한 칸을 함께 쓴다)
  v_is_principal := v_key in ('임건민', '원장', '원장님', 'principal');
  -- v1.4 — 원장은 빈 비번을 절대 허용하지 않는다
  if v_is_principal and v_pin = '' then
    return jsonb_build_object('ok', false, 'error', 'BAD_INPUT',
      'message', '원장 비밀번호를 넣어 주세요.');
  end if;
  -- v1.3 — 학생은 숫자 4자리, 원장은 4~8자리(더 긴 원장 PIN 허용)
  -- v1.4 — 빈 비번은 여기서 막지 않고 명부의 pin 설정 여부로 학생만 판정한다
  if v_pin <> '' and v_pin !~ (case when v_is_principal then '^[0-9]{4,8}$' else '^[0-9]{4}$' end) then
    return jsonb_build_object('ok', false, 'error', 'BAD_INPUT',
      'message', '비밀번호는 숫자 4자리예요.');
  end if;
  v_att_key := case when v_is_principal then '@principal' else v_key end;

  -- 잠금 확인 (5회 실패 → 10분)
  select locked_until into v_locked
    from public.gns_login_attempts
   where k = v_att_key;
  if v_locked is not null and v_locked > v_now then
    return jsonb_build_object('ok', false, 'error', 'LOCKED',
      'message', '비밀번호를 여러 번 틀려서 잠시 잠겼어요. 잠시 후 다시 해 주세요.',
      'retryAfter', ceil(extract(epoch from (v_locked - v_now)))::int);
  end if;

  -- 학원 기록 읽기
  select students, exams, updated_at
    into v_state
    from public.gns_state
   where id = 'gns-main';
  if not found then
    return jsonb_build_object('ok', false, 'error', 'NO_DATA',
      'message', '학원 기록을 찾지 못했어요. 잠시 후 다시 해 주세요.');
  end if;
  v_doc := v_state.students;   -- null 이면 아래 매칭 결과가 비고, 원장 기본 PIN 규칙으로 넘어간다

  -- 같은 이름 후보 (시범 학생·지운 학생 제외)
  select coalesce(jsonb_agg(s), '[]'::jsonb)
    into v_matches
    from jsonb_array_elements(coalesce(v_doc -> 'students', '[]'::jsonb)) as s
   where jsonb_typeof(s) = 'object'
     and coalesce(s -> 'demo', 'false'::jsonb) <> 'true'::jsonb
     and coalesce(v_doc -> 'deleted' ->> (s ->> 'id'), '') = ''
     and lower(btrim(coalesce(s ->> 'name', ''))) = v_key;

  v_count := jsonb_array_length(v_matches);

  -- ------------------------------------------------------------------
  -- 3-A) 일반 학생 명부에서 찾지 못했고 '원장 이름'이면 → 원장 세션
  -- ------------------------------------------------------------------
  if v_count = 0 and v_is_principal then
    v_adm_j := null;
    if jsonb_typeof(v_doc -> 'adminPin') in ('string', 'number', 'object') then
      v_adm_j := v_doc -> 'adminPin';
    elsif jsonb_typeof(v_doc -> 'settings' -> 'adminPin') in ('string', 'number', 'object') then
      v_adm_j := v_doc -> 'settings' -> 'adminPin';
    end if;

    if v_adm_j is null then
      -- v1.3 — 기본값 9393 은 공개 저장소에 적혀 있어 누구나 알 수 있으므로 더는 받지 않는다.
      --        원장 PIN(adminPin)을 서버에 저장해야 원장 이름 로그인이 열린다.
      return jsonb_build_object('ok', false, 'error', 'PIN_NOT_SET',
        'message', '원장 비밀번호가 아직 서버에 설정되지 않았어요.');
    elsif jsonb_typeof(v_adm_j) in ('string', 'number') then
      v_adm := btrim(coalesce(v_adm_j #>> '{}', ''));
      if v_adm ~ '^[0-9]{4}$' then
        v_ok := (v_pin = v_adm);
      elsif v_adm ~* '^[0-9a-f]{8}$' then
        v_ok := (public.gns_pin_fnv1a('gns.9393::' || v_pin) = lower(v_adm));
      elsif v_adm ~* '^[0-9a-f]{64}$' then
        v_ok := (encode(digest(v_pin, 'sha256'), 'hex') = lower(v_adm));
      else
        -- 알 수 없는 형식의 adminPin 은 기본값으로 대신하지 않고 막는다
        v_ok := false;
      end if;
    elsif jsonb_typeof(v_adm_j) = 'object' then
      if btrim(coalesce(v_adm_j ->> 'pin', '')) ~ '^[0-9]{4}$' then
        v_ok := (v_pin = btrim(v_adm_j ->> 'pin'));
      elsif coalesce(btrim(v_adm_j ->> 'hash'), '') <> '' then
        if lower(coalesce(nullif(btrim(coalesce(v_adm_j ->> 'alg', '')), ''), 'sha256')) = 'fnv' then
          v_ok := false;   -- 옛 브라우저 대체 해시(fnv)는 서버에서 확인하지 않는다
        else
          v_ok := (encode(digest('gns-pin:' || coalesce(v_adm_j ->> 'salt', '') || ':' || v_pin, 'sha256'), 'hex')
                   = lower(btrim(v_adm_j ->> 'hash')));
        end if;
      else
        v_ok := false;
      end if;
    else
      v_ok := false;
    end if;

    if not v_ok then
      -- v1.3 — 원장은 더 엄격하게: 3회 틀리면 1시간 잠금 (무작위 대입 방지)
      insert into public.gns_login_attempts as a (k, fails, locked_until, updated_at)
      values (v_att_key, 1, null, v_now)
      on conflict (k) do update
        set fails = case
                      when a.locked_until is not null and a.locked_until <= v_now then 1
                      else a.fails + 1
                    end,
            locked_until = null,
            updated_at = v_now
      returning fails into v_fails;

      if coalesce(v_fails, 1) >= 3 then
        update public.gns_login_attempts
           set fails = 0, locked_until = v_now + interval '1 hour', updated_at = v_now
         where k = v_att_key;
        return jsonb_build_object('ok', false, 'error', 'LOCKED',
          'message', '비밀번호를 3번 틀렸어요. 1시간 뒤에 다시 해 주세요.',
          'retryAfter', 3600);
      end if;

      return jsonb_build_object('ok', false, 'error', 'WRONG_PIN',
        'message', '원장 비밀번호가 맞지 않아요.',
        'remaining', 3 - coalesce(v_fails, 1));
    end if;

    -- 성공 — 시도 횟수 지우고, 오래된 세션 정리하고, 새 토큰 발급
    delete from public.gns_login_attempts where k = v_att_key;
    delete from public.gns_sessions where expires_at <= v_now;

    v_token := encode(gen_random_bytes(24), 'hex');   -- 48자리 hex
    v_exp   := v_now + interval '30 days';
    insert into public.gns_sessions (token, sid, name, grade, created_at, expires_at)
    values (v_token, 'principal', v_pname, v_pgrade, v_now, v_exp);

    return jsonb_build_object(
      'ok', true,
      'token', v_token,
      'sid', 'principal',
      'name', v_pname,
      'grade', v_pgrade,
      'principal', true,
      'expiresAt', to_char(v_exp at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"'),
      'expiresIn', extract(epoch from (v_exp - v_now))::bigint
    );
  end if;

  if v_state.students is null then
    return jsonb_build_object('ok', false, 'error', 'NO_DATA',
      'message', '학원 기록을 찾지 못했어요. 잠시 후 다시 해 주세요.');
  end if;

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

  -- 아직 4자리 비밀번호를 정하지 않은 학생 (v1.4 — 비번 칸이 비어 있으면 이름만으로 로그인 성공)
  if v_pin_rec is null
     or jsonb_typeof(v_pin_rec) <> 'object'
     or coalesce(v_pin_rec ->> 'hash', '') = '' then
    if v_pin <> '' then
      -- 아직 비번을 정하지 않았는데 비번을 넣어 왔다 — 실패 횟수는 올리지 않는다
      return jsonb_build_object('ok', false, 'error', 'PIN_NOT_SET',
        'message', '아직 비밀번호가 정해지지 않았어요. 비밀번호 칸을 비워 두고 이름만 넣어 로그인해 주세요.');
    end if;
    -- 성공 — 시도 횟수 지우고, 오래된 세션 정리하고, 새 토큰 발급 (pinNotSet: true)
    delete from public.gns_login_attempts where k = v_att_key;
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
      'pinNotSet', true,
      'expiresAt', to_char(v_exp at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"'),
      'expiresIn', extract(epoch from (v_exp - v_now))::bigint
    );
  end if;

  -- v1.4 — 비밀번호가 이미 정해진 학생은 빈 비번을 받지 않는다 (시도 횟수는 올리지 않는다)
  if v_pin = '' then
    return jsonb_build_object('ok', false, 'error', 'BAD_INPUT',
      'message', '비밀번호가 설정된 학생이에요. 숫자 4자리 비밀번호를 넣어 주세요.');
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
    values (v_att_key, 1, null, v_now)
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
       where k = v_att_key;
      return jsonb_build_object('ok', false, 'error', 'LOCKED',
        'message', '비밀번호를 5번 틀렸어요. 10분 뒤에 다시 해 주세요.',
        'retryAfter', 600);
    end if;

    return jsonb_build_object('ok', false, 'error', 'WRONG_PIN',
      'message', '비밀번호가 맞지 않아요.',
      'remaining', 5 - coalesce(v_fails, 1));
  end if;

  -- 성공 — 시도 횟수 지우고, 오래된 세션 정리하고, 새 토큰 발급
  delete from public.gns_login_attempts where k = v_att_key;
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
--    · sid='principal' 세션(v1.2.1)은 개인정보 없는 원장 체험용 객체 + 빈 기록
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
  v_upd    timestamptz;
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

  -- 4-A) 원장 체험 세션 — 개인정보(다른 학생·시험 기록)는 절대 내려보내지 않는다
  if v_sess.sid = 'principal' then
    select updated_at into v_upd from public.gns_state where id = 'gns-main';
    return jsonb_build_object(
      'ok', true,
      'principal', true,
      'student', jsonb_build_object(
        'id', 'principal',
        'name', v_sess.name,
        'grade', coalesce(nullif(btrim(coalesce(v_sess.grade, '')), ''), '전체'),
        'statuses', '{}'::jsonb,
        'conquest', '{}'::jsonb,
        'avatar', jsonb_build_object('hair', 'short', 'color', '#34518F', 'acc', 'none')
      ),
      'records', '[]'::jsonb,
      'updated_at', v_upd
    );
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
--  where proname in ('gns_student_login', 'gns_student_pull', 'gns_student_logout', 'gns_pin_fnv1a');
