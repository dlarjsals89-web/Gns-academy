/* =====================================================================
   GNS 앱 셸 서비스워커 (sw.js)
   · 목적: 인터넷이 잠깐 끊기거나 학원 와이파이가 흔들려도 화면 껍데기는 열린다.
   · 전략
       - 화면(HTML)은 네트워크 우선 → 실패하면 마지막으로 받은 화면
       - 같은 출처의 정적 파일(js·css·png·json)은 캐시 우선 → 없으면 받아서 저장
       - Gemini·Supabase 등 다른 출처 요청은 절대 건드리지 않는다
   · 새로 배포하면 VER 을 올린다 (activate 에서 옛 캐시를 지운다)
   ===================================================================== */
var VER = 'gns-shell-2026-12-21-roster1-k6-ws-p-b-r';
var SHELL = [
  'index.html',
  'exam-zone.html',
  'world.html',
  'student-login.html',
  'my-report.html',
  'math-3d.html',
  'math-mountain.html',
  'math-train.html',
  'coin-shop.html',
  'report.html',
  'print-room.html',
  'roster.html',
  'gns-curriculum.js',
  'gns-curriculum.js?v=1',
  'gns-wallet.js',
  'gns-wallet.js?v=19',
  'gns-nav.js?v=7',
  'gns-web-session.js',
  'gns-web-session.js?v=1',
  'gns-hero3d.js?v=19',
  'gns-student3d.js?v=8',
  'manifest-student.webmanifest',
  'apple-touch-icon.png',
  'icon-student-192.png',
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
      /* 브라우저 HTTP 캐시(깃허브 10분)도 건너뛰고 늘 새 화면을 받는다 — 새로고침해도 옛 화면이 뜨던 문제 */
      fetch(new Request(req.url, { cache: 'no-cache', credentials: 'same-origin', redirect: 'follow' })).catch(function () { return fetch(req); }).then(function (res) {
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

/* 🔔 실시간 채점 현황 알림을 누르면 현황 창으로 */
self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  var url = (e.notification.data && e.notification.data.url) || 'grade-live.html';
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (list) {
    for (var i = 0; i < list.length; i++) { if (/grade-live\.html/.test(list[i].url) && 'focus' in list[i]) return list[i].focus(); }
    if (self.clients.openWindow) return self.clients.openWindow(url);
  }));
});
