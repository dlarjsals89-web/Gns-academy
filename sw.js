/* =====================================================================
   GNS 앱 셸 서비스워커 (sw.js)
   · 목적: 인터넷이 잠깐 끊기거나 학원 와이파이가 흔들려도 화면 껍데기는 열린다.
   · 전략
       - 화면(HTML)은 네트워크 우선 → 실패하면 마지막으로 받은 화면
       - 같은 출처의 정적 파일(js·css·png·json)은 캐시 우선 → 없으면 받아서 저장
       - Gemini·Supabase 등 다른 출처 요청은 절대 건드리지 않는다
   · 새로 배포하면 VER 을 올린다 (activate 에서 옛 캐시를 지운다)
   ===================================================================== */
var VER = 'gns-shell-2026-12-30-flow2';
/* 3D 엔진 파일(three.js 등)은 배포해도 바뀌지 않는다 — 따로 담아 두고 VER 이 올라가도 지우지 않는다(매번 600KB 를 다시 받지 않게).
   엔진 파일 내용을 바꾸면 반드시 주소의 ?v= 숫자를 올린다(그래야 새로 받는다). */
var KEEP = 'gns-vendor-1';
var VENDOR = [
  'vendor/three-r128.min.js?v=1',
  'vendor/orbit-controls-r128.js?v=1',
  'vendor/postfx-r128.min.js?v=2'
];
/* 2026-12-23 — 학생 폰이 정답표·관리자 화면(시험장·성적 관리·명부·인쇄실)을 미리 받지 않게 목록에서 뺐다.
   선생님 기기는 그 화면을 열 때 저절로 저장된다(아래 fetch 처리). */
var SHELL = [
  'index.html',
  'world.html',
  'student-login.html',
  'my-report.html',
  'math-3d.html',
  'gns-curriculum.js?v=13',
  'gns-chal.js?v=4',
  'gns-wallet.js?v=24',
  'gns-merge.js?v=4',
  'gns-nav.js?v=14',
  'gns-web-session.js?v=10',
  'gns-pen.js?v=1',
  'manifest-student.webmanifest',
  'apple-touch-icon.png',
  'icon-student-192.png',
  'icon-print-192.png',
  'icon-192.png'
];

self.addEventListener('install', function (e) {
  self.skipWaiting();
  e.waitUntil(
    caches.open(VER).then(function (c) {
      /* ⚡ 2026-12-23 — 'reload'(무조건 다시 받기) → 'no-cache'(바뀐 파일만 다시 받기). 사이트를 고칠 때마다 앱 첫 실행에서 2MB 를 통째로 다시 받아 느려지던 것 */
      /* 하나가 없어도 설치는 계속되게 파일마다 따로 담는다 */
      return Promise.all(SHELL.map(function (u) {
        return c.add(new Request(u, { cache: 'no-cache' })).catch(function () { });
      }));
    }).then(function () {
      return caches.open(KEEP).then(function (k) {
        return Promise.all(VENDOR.map(function (u) {
          return k.match(u).then(function (hit) { return hit ? null : k.add(new Request(u, { cache: 'reload' })).catch(function () { }); });
        }));
      });
    }).catch(function () { })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (k) { return (k === VER || k === KEEP) ? null : caches.delete(k); }));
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
          /* 주소 뒤에 ?student=… 가 붙어 있어도 저장해 둔 그 화면을 연다 */
          return hit || caches.match(req, { ignoreSearch: true });
        }).then(function (hit) { return hit || caches.match('index.html');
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
          caches.open(/\/vendor\//.test(url.pathname) ? KEEP : VER).then(function (c) { c.put(req, copy); }).catch(function () { });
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
