-- 🤖 서버 Claude 채점 스위치·사용량 (2026-12-25)
-- 읽기·쓰기는 gns-grade 함수(service role)만 한다 (정책 없음 = 공개 키로는 모두 거부).
-- 끄기: update public.gns_ai_conf set val = val || '{"on":false}' where key='engine';  → 5분 안에 모든 시험장이 예전 방식(원장님 PC의 Claude)으로 돌아간다
create table if not exists public.gns_ai_conf (
  key text primary key,
  val jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
alter table public.gns_ai_conf enable row level security;
insert into public.gns_ai_conf(key, val) values
  ('engine', '{"on": false, "model": "claude-sonnet-5-6", "effort": "medium", "effort_big": "low", "cap": 200}'),
  ('health', '{}')
on conflict (key) do nothing;

create table if not exists public.gns_ai_usage (
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),
  kind text,                 -- grade | regrade
  model text,
  exam_code text,
  in_tok int, out_tok int,
  ms int,
  ok boolean not null default false,
  err text
);
create index if not exists gns_ai_usage_at_idx on public.gns_ai_usage (at desc);
alter table public.gns_ai_usage enable row level security;

-- 2026-12-28: 표를 만들 때 service_role 권한이 빠져 서버가 스위치를 못 읽었다(403 → 늘 '꺼짐'). 서버 함수만 읽고 쓰게 권한을 준다.
grant select, insert, update on public.gns_ai_conf to service_role;
grant select, insert on public.gns_ai_usage to service_role;
