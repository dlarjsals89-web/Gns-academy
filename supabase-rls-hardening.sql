-- =====================================================================
-- GNS 시험장 · Supabase RLS 강화 SQL
--   표: public.gns_state  (행 id = 'gns-main' · 'gns-games' · 'gns-shop' · 'gns-attend'(프린트실 출결) · 'gns-remote-cam-*')
--
--   지금까지 안내해 온 정책은
--       for all to anon using (true) with check (true)
--   로, anon key만 알면 누구나 **모든 행을 읽고·덮어쓰고·지울 수 있었다.**
--   anon key는 시험장 HTML 안에 들어가는 공개 키라서, 학원 밖으로 화면 주소만
--   퍼져도 그대로 노출된다. 아래 SQL은 그 범위를 좁혀 둔다.
--
--   실행 방법: Supabase → SQL Editor → 아래 전체 붙여넣기 → Run (한 번만)
-- =====================================================================

-- 1) RLS 켜기
alter table public.gns_state enable row level security;

-- 2) 예전의 넓은 정책들 지우기
drop policy if exists gns_public_rw on public.gns_state;   -- 실제 DB 에 있던 '누구나 전부' 정책
drop policy if exists gns_state_rw on public.gns_state;
drop policy if exists gns_state_all on public.gns_state;
drop policy if exists gns_state_read on public.gns_state;
drop policy if exists gns_state_write on public.gns_state;
drop policy if exists gns_state_insert on public.gns_state;
drop policy if exists gns_state_update on public.gns_state;
drop policy if exists gns_state_delete on public.gns_state;

-- 3) 읽기 — 시험장·3D 맵·상점이 같은 진도를 보려면 anon 읽기는 필요하다
create policy gns_state_read on public.gns_state
  for select to anon
  using (id in ('gns-main', 'gns-games', 'gns-shop', 'gns-attend') or id like 'gns-remote-cam-%');

-- 4) 새 행 — 정해진 세 줄만 만들 수 있다
create policy gns_state_insert on public.gns_state
  for insert to anon
  with check (id in ('gns-main', 'gns-games', 'gns-shop', 'gns-attend') or id like 'gns-remote-cam-%');

-- 5) 고치기 — 정해진 세 줄만, id는 바꾸지 못하게 (with check 로 id 고정)
create policy gns_state_update on public.gns_state
  for update to anon
  using (id in ('gns-main', 'gns-games', 'gns-shop', 'gns-attend') or id like 'gns-remote-cam-%')
  with check (id in ('gns-main', 'gns-games', 'gns-shop', 'gns-attend') or id like 'gns-remote-cam-%');

-- 5-1) 📡 원격 카메라(공기계 → 태블릿) 행 — 자리 1/2/3 마다 세 줄을 더 쓴다
--      gns-remote-cam-{1|2|3}      : 송출기가 올리는 고화질 촬영본
--      gns-remote-cam-{1|2|3}-pv   : 송출기가 올리는 저용량 프리뷰
--      gns-remote-cam-{1|2|3}-ctl  : 태블릿이 쓰는 시청 핑·촬영 요청·확대 배율
--      위 정책의 'gns-remote-cam-%' 가 세 줄을 모두 덮는다 (표 구조는 그대로, JSON만 담는다)

-- 6) 지우기 — anon 에게는 **허용하지 않는다** (정책을 만들지 않으면 막힌다)
--    학원 자료를 통째로 지우는 사고를 막기 위한 것으로, 필요하면 대시보드에서만 한다.

-- ---------------------------------------------------------------------
-- (선택) 더 조이는 방법 — 학원 기기만 쓰게 하려면
--   1. Supabase → Authentication → Users 에서 학원 계정 1개를 만든다.
--   2. 아래처럼 anon 대신 authenticated 로 바꾼다.
--   3. 시험장 화면은 로그인 세션(supabase anon key + 로그인)으로 접근한다.
--
--   drop policy if exists gns_state_read   on public.gns_state;
--   drop policy if exists gns_state_insert on public.gns_state;
--   drop policy if exists gns_state_update on public.gns_state;
--   create policy gns_state_read   on public.gns_state for select to authenticated using (true);
--   create policy gns_state_insert on public.gns_state for insert to authenticated
--     with check (id in ('gns-main', 'gns-games', 'gns-shop', 'gns-attend') or id like 'gns-remote-cam-%');
--   create policy gns_state_update on public.gns_state for update to authenticated
--     using (id in ('gns-main', 'gns-games', 'gns-shop', 'gns-attend'))
--     with check (id in ('gns-main', 'gns-games', 'gns-shop', 'gns-attend') or id like 'gns-remote-cam-%');
-- ---------------------------------------------------------------------

-- 확인: 정책 목록
-- select schemaname, tablename, policyname, cmd, roles, qual, with_check
--   from pg_policies where tablename = 'gns_state';
