/* =====================================================================
   GNS 앱 셸 서비스워커 (sw.js)
   · 목적: 인터넷이 잠깐 끊기거나 학원 와이파이가 흔들려도 화면 껍데기는 열린다.
   · 전략
       - 화면(HTML)은 네트워크 우선 → 실패하면 마지막으로 받은 화면
       - 같은 출처의 정적 파일(js·css·png·json)은 캐시 우선 → 없으면 받아서 저장
       - Gemini·Supabase 등 다른 출처 요청은 절대 건드리지 않는다
   · 새로 배포하면 VER 을 올린다 (activate 에서 옛 캐시를 지운다)
   ===================================================================== */
var VER = 'gns-shell-2026-12-09-2';
var SHELL = [
  'index.html',
  'exam-zone.html',
  'world.html',
  'math-3d.html',
  'coin-shop.html',
  'report.html',
  'print-room.html',
  'gns-wallet.js',
  'gns-wallet.js?v=11',
  'journey-board.js',
  'journey-board.js?v=1',
  'icon-print-192.png',
  'data/answer-keys.json',
  'icon-192.png'
];

self.addEventListener('install', function (e) {
  self.skipWaiting();
  e.waitUntil(
    caches.open(VER).then(function (c) {
      /* 하나가 없어도 설치는 계속되게 파일마다 따로 담는다 */
      return Promise.all(SHELL.map(function (u) {
        return c.add(new Request(u, { cache: 'reload' })).catch(function () { });
      }));
    })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (k) { return k === VER ? null : caches.delete(k); }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (!req || req.method !== 'GET') return;
  var url;
  try { url = new URL(req.url); } catch (err) { return; }
  if (url.origin !== self.location.origin) return;   /* Gemini · Supabase · 구글 폰트는 그대로 */

  /* 화면 이동 — 네트워크 우선, 끊기면 마지막 사본 */
  if (req.mode === 'navigate') {
    e.respondWith(
      fetch(req).then(function (res) {
        var copy = res.clone();
        caches.open(VER).then(function (c) { c.put(req, copy); }).catch(function () { });
        return res;
      }).catch(function () {
        return caches.match(req).then(function (hit) {
          return hit || caches.match('exam-zone.html') || caches.match('index.html');
        });
      })
    );
    return;
  }

  /* 정적 파일 — 캐시 우선 */
  e.respondWith(
    caches.match(req).then(function (hit) {
      if (hit) return hit;
      return fetch(req).then(function (res) {
        if (res && res.status === 200 && (res.type === 'basic' || res.type === 'default')) {
          var copy = res.clone();
          caches.open(VER).then(function (c) { c.put(req, copy); }).catch(function () { });
        }
        return res;
      }).catch(function () { return hit; });
    })
  );
});
