-- 🆘 비상 채점반 대기줄 — Gemini가 끝내 실패한 시험지를 원장님 PC의 Claude가 채점한다.
-- 읽기·쓰기는 gns-grade 함수(service role)만 한다. 태블릿·브라우저에서 직접 읽을 수 없다(정책 없음 = 모두 거부).
create table if not exists public.gns_grade_rescue (
  id uuid primary key,
  created_at timestamptz not null default now(),
  status text not null default 'wait',          -- wait | done | fail
  student_id text, student_name text,
  unit text, unit_label text, stage text, exam_code text,
  reason text,
  prompt text,
  schema jsonb,
  images jsonb,                                  -- 채점이 끝나면 비운다
  result jsonb,
  model text,
  note text,
  done_at timestamptz
);
create index if not exists gns_grade_rescue_status_idx on public.gns_grade_rescue (status, created_at);
alter table public.gns_grade_rescue enable row level security;
