/* ============================================================================
   📁 GNS 시험지 PC 자동 저장 (2026-12-21 원장님 요청)
   ----------------------------------------------------------------------------
   · 클라우드 보관함(gns_exam_archive)에서 아직 PC에 없는 시험지를 골라 둔 폴더에 저장한다.
   · 저장 위치: <고른 폴더>/GNS 시험지/<학생>/<단원 단계>/
        2026-12-23_1824_92점_v01_채점_1쪽.jpg … 원본_2쪽.jpg · 답.txt
     → 날짜·시각이 이름에 들어가 예전 사진을 덮어쓰지 않는다 (2026-12-23 원장님)
     → 1년 지난 사진은 원장님 PC의 예약 작업(클로드/도구/gns-photo-clean.py)이 지운다 · 답.txt 는 남긴다
   · 시험장(exam-zone.html)이 1분마다 새로 확정된 시험지를 자동으로 저장한다.
     시험지 보관함(archive.html)의 내려받기 버튼도 같은 방식으로 저장한다.
   · 폴더 기억: IndexedDB gns-archive-dir (archive.html 과 같은 저장 — 한쪽에서 고르면 양쪽에서 쓴다)
   · 원장님 코드: localStorage gns-print-staff-v1 (인쇄실·보관함과 같은 코드)
   ========================================================================== */
(function () {
  'use strict';
  var CODE_KEY = 'gns-print-staff-v1';
  var DAY_KEY = 'gns-archive-auto-day-v1';
  var STAGE = { concept: '1단계 개념', calc: '2단계 계산', app: '3단계 응용', chal: '4단계 도전' };
  var FILES = ['채점_1쪽.jpg', '채점_2쪽.jpg', '원본_1쪽.jpg', '원본_2쪽.jpg', '답.txt'];

  function readLS(k) { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return null; } }
  function cfg() {
    var c = readLS('gns-cloud-v1') || {};
    var u = String(c.url || '').trim().replace(/\/+$/, '').replace(/\/rest\/v1(\/.*)?$/i, '');
    if (u && !/^https?:\/\//i.test(u)) u = 'https://' + u;
    return { url: u, key: String(c.key || '').trim() };
  }
  async function fn(body, ms) {
    var c = cfg();
    if (!c.url || !c.key) throw new Error('NO_CLOUD');
    var ctl = new AbortController(), t = setTimeout(function () { ctl.abort(); }, ms || 60000);
    try {
      var r = await fetch(c.url + '/functions/v1/gns-grade', { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: c.key, Authorization: 'Bearer ' + c.key }, body: JSON.stringify(body), signal: ctl.signal });
      var j = {}; try { j = await r.json(); } catch (e) { }
      if (!r.ok) throw new Error((j && j.error) || ('HTTP ' + r.status));
      return j;
    } finally { clearTimeout(t); }
  }
  function code() { try { return String(localStorage.getItem(CODE_KEY) || '').trim(); } catch (e) { return ''; } }
  function setCode(v) { try { localStorage.setItem(CODE_KEY, String(v || '').trim()); } catch (e) { } }
  function safe(s) { return String(s == null ? '' : s).replace(/[\\/:*?"<>|]+/g, '_').replace(/\s+/g, ' ').trim().slice(0, 60) || '이름없음'; }
  function today() { var d = new Date(); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); }

  /* ---- 폴더 기억 ---- */
  function idb() { return new Promise(function (r) { try { var q = indexedDB.open('gns-archive-dir', 1); q.onupgradeneeded = function () { q.result.createObjectStore('h'); }; q.onsuccess = function () { r(q.result); }; q.onerror = function () { r(null); }; } catch (e) { r(null); } }); }
  async function dirSave(h) { var db = await idb(); if (!db) return; try { db.transaction('h', 'readwrite').objectStore('h').put(h, 'dir'); } catch (e) { } }
  async function dirLoad() { var db = await idb(); if (!db) return null; return new Promise(function (r) { try { var q = db.transaction('h', 'readonly').objectStore('h').get('dir'); q.onsuccess = function () { r(q.result || null); }; q.onerror = function () { r(null); }; } catch (e) { r(null); } }); }
  async function dirReady(h, ask) {
    if (!h) return null;
    try {
      var p = await h.queryPermission({ mode: 'readwrite' });
      if (p !== 'granted' && ask) p = await h.requestPermission({ mode: 'readwrite' });
      return p === 'granted' ? h : null;
    } catch (e) { return null; }
  }
  async function pick() {
    if (!window.showDirectoryPicker) return null;
    try { var h = await window.showDirectoryPicker({ mode: 'readwrite', id: 'gns-archive' }); await dirSave(h); return h; } catch (e) { return null; }
  }

  /* ---- 파일 ---- */
  function dataToBlob(d) { var m = /^data:([^;]+);base64,(.*)$/.exec(d || ''); if (!m) return null; var bin = atob(m[2]); var a = new Uint8Array(bin.length); for (var i = 0; i < bin.length; i++) a[i] = bin.charCodeAt(i); return new Blob([a], { type: m[1] }); }
  async function sub(dir, name) { return dir.getDirectoryHandle(name, { create: true }); }
  async function put(dir, name, blob) { var f = await dir.getFileHandle(name, { create: true }); var w = await f.createWritable(); await w.write(blob); await w.close(); }
  function isTeach(a) { return /^📖/.test(String(a.steps || '')); }
  function noteOf(a) { if (isTeach(a)) return 'teach'; var n = String(a.steps || '').trim(); if (!n || !/[①②③④⑤]/.test(n)) return ''; var d = a.points != null && a.max != null ? Number(a.max) - Number(a.points) : 0; return ((d > 0 ? '-' + (Math.round(d * 10) / 10) + '점 ' : '') + n).slice(0, 60); }
  function markedBlob(dataUrl, marks) {
    return new Promise(function (res) {
      if (!dataUrl || !marks.length) { res(null); return; }
      var im = new Image();
      im.onload = function () {
        try {
          var W = im.naturalWidth, H = im.naturalHeight, cv = document.createElement('canvas'); cv.width = W; cv.height = H; var g = cv.getContext('2d'); g.drawImage(im, 0, 0);
          g.lineCap = 'round'; g.lineJoin = 'round'; var placed = [];
          marks.forEach(function (a) {
            var b4 = a.box.map(Number), t = b4[0], l = b4[1], b = b4[2], r = b4[3];
            var x0 = l / 1000 * W, x1 = r / 1000 * W, y0 = t / 1000 * H, y1 = b / 1000 * H, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, h = Math.max(y1 - y0, W * .025), w = Math.max(x1 - x0, h);
            var part = !a.ok && Number(a.points) > 0; var th = isTeach(a); g.strokeStyle = th ? 'rgba(255,200,0,.95)' : 'rgba(226,30,30,.88)'; g.lineWidth = Math.max(3, Math.min(W, H) * .006) * (th ? 1.6 : 1); g.beginPath();      /* 📖 풀이해준 문항은 노란 동그라미 */
            if (a.ok || th) g.ellipse(cx, cy, w / 2 + h * .35, h / 2 + h * .35, 0, 0, Math.PI * 2);
            else if (part) { var z = h * 1.2; g.moveTo(cx, cy - z * .8); g.lineTo(cx + z * .85, cy + z * .6); g.lineTo(cx - z * .85, cy + z * .6); g.closePath(); }
            else { var z2 = h * 1.1; g.moveTo(cx - z2 * .55, cy); g.lineTo(cx - z2 * .1, cy + z2 * .5); g.lineTo(cx + z2 * .7, cy - z2 * .7); }
            g.stroke();
            var tx = noteOf(a); if (!tx) return;
            var fs = Math.max(14, Math.round(Math.min(W, H) * .017)); g.font = "800 " + fs + "px 'Noto Sans KR',sans-serif"; g.textBaseline = 'middle';
            var tw = g.measureText(tx).width, pad = fs * .35, bh = fs * 1.45, x = x1 + fs * 1.2, y = cy;
            if (x + tw + pad * 2 > W) { x = Math.max(4, W - tw - pad * 2 - 4); y = y1 + bh * .8; }
            placed.forEach(function (p) { if (Math.abs(p.y - y) < bh && x < p.x + p.w && x + tw + pad * 2 > p.x) y = p.y + bh + 2; }); placed.push({ x: x, y: y, w: tw + pad * 2 });
            g.fillStyle = 'rgba(255,255,255,.9)'; g.fillRect(x, y - bh / 2, tw + pad * 2, bh); g.strokeStyle = 'rgba(226,30,30,.7)'; g.lineWidth = Math.max(1.5, fs * .08); g.strokeRect(x, y - bh / 2, tw + pad * 2, bh); g.fillStyle = '#c81e1e'; g.fillText(tx, x + pad, y);
          });
          cv.toBlob(function (bb) { res(bb); }, 'image/jpeg', .9);
        } catch (e) { res(null); }
      };
      im.onerror = function () { res(null); }; im.src = dataUrl;
    });
  }
  function ansText(it) {
    return '학생: ' + (it.student_name || '') + '\n단원: ' + (it.unit_label || it.unit || '') + '\n단계: ' + (STAGE[it.stage] || it.stage || '') + '\n점수: ' + (it.score != null ? it.score : '') +
      '\n확정: ' + new Date(it.confirmed_at).toLocaleString('ko-KR') + (it.exam_code ? '\n시험지: ' + it.exam_code : '') + '\n\n문항 | 학생 답 | 정답 | 결과\n' +
      (it.answers || []).map(function (a) { return [a.label || a.no, a.student_answer || '', a.correct_answer || '', (a.ok ? 'O' : (Number(a.points) > 0 ? '△' : 'X')) + (a.points != null && a.max != null ? ' ' + a.points + '/' + a.max : ''), noteOf(a)].filter(function (v, ix) { return ix < 4 || v; }).join(' | '); }).join('\n');
  }
  /** 파일 이름 앞부분 — 날짜·시각·점수·회차가 들어가 예전 사진을 덮어쓰지 않는다 (예: 2026-12-23_1824_92점_v01_) */
  function baseOf(it) {
    var d = new Date(it.confirmed_at), p = function (n) { return ('0' + n).slice(-2); };
    var v = /-(v\d+)$/.exec(String(it.exam_code || ''));
    return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + '_' + p(d.getHours()) + p(d.getMinutes()) + '_' + (it.score != null ? it.score : '-') + '점_' + (v ? v[1] : 'n' + it.id) + '_';
  }
  /** 한 장 저장 — 사진을 다 쓴 뒤 답.txt 를 마지막에 쓴다. 이미 있던 파일은 지우지 않는다 */
  async function saveOne(root, it) {
    var am = (it.answers || []).filter(function (a) { return Array.isArray(a.box); });
    var m1 = await markedBlob(it.photo1, am.filter(function (a) { return (Number(a.img) || 1) === 1; }));
    var m2 = await markedBlob(it.photo2, am.filter(function (a) { return Number(a.img) === 2; }));
    var files = { '채점_1쪽.jpg': m1, '채점_2쪽.jpg': m2, '원본_1쪽.jpg': dataToBlob(it.photo1), '원본_2쪽.jpg': dataToBlob(it.photo2), '답.txt': new Blob(['\ufeff' + ansText(it)], { type: 'text/plain' }) };
    if (!files['원본_1쪽.jpg'] && !files['원본_2쪽.jpg']) throw new Error('사진을 받지 못함');
    var d1 = await sub(root, 'GNS 시험지'), d2 = await sub(d1, safe(it.student_name || it.student_id)), d3 = await sub(d2, safe((it.unit_label || it.unit || '단원') + ' ' + (STAGE[it.stage] || it.stage || '')));
    var b = baseOf(it);
    for (var i = 0; i < FILES.length; i++) if (files[FILES[i]]) await put(d3, b + FILES[i], files[FILES[i]]);
  }

  /** 아직 PC에 없는 시험지를 모두 저장 (opt.all: 예전에 덮어써진 것까지 서버에 사진이 남은 시험지 전부) */
  /* 이 PC에 이미 받은 시험지 번호 — 전부 대조하다가 창이 꺼져도 받은 데서 이어 간다 */
  var GOT = 'gns-archive-got-v2';
  function gotIds() { var o = {}; (readLS(GOT) || []).forEach(function (i) { o[i] = 1; }); return o; }
  function markGot(id) { try { var a = readLS(GOT) || []; if (a.indexOf(id) < 0) a.push(id); localStorage.setItem(GOT, JSON.stringify(a.slice(-3000))); } catch (e) { } }
  var running = false;
  async function run(opt) {
    opt = opt || {};
    var log = opt.log || function () { }, prog = opt.progress || function () { };
    if (running) return { busy: true };
    var root = opt.root || await dirReady(await dirLoad(), !!opt.ask);
    if (!root) throw new Error('NO_DIR');
    var staff = String(opt.code || code()).trim();
    if (!staff) throw new Error('NO_CODE');
    running = true;
    try {
      var j = await fn({ action: 'archive-list', staff_code: staff }, 30000), list = (j.items || []).slice();
      if (opt.all) {
        var have = {}, got = gotIds(); list.forEach(function (x) { have[x.id] = 1; });
        ((await fn({ action: 'archive-list', staff_code: staff, all: true }, 30000)).items || []).forEach(function (x) { if (!have[x.id] && !got[x.id]) list.push(x); });
      }
      if (!list.length) { log('새로 저장할 시험지가 없어요'); return { saved: 0, marked: 0, failed: 0, folder: root.name }; }
      var saved = 0, marked = 0, failed = 0;
      for (var n = 0; n < list.length; n++) {
        var x = list[n];
        try {
          var g = await fn({ action: 'archive-get', staff_code: staff, id: x.id }, 60000);
          if (g.item && (g.item.photo1 || g.item.photo2)) {
            await saveOne(root, g.item); saved++; markGot(x.id);
            log('저장 ' + (x.student_name || '') + ' · ' + (x.unit_label || '') + ' · ' + (STAGE[x.stage] || ''));
            /* 파일을 다 쓴 다음에만 '받음' 표시 — 한 장씩 표시해서 중간에 꺼져도 나머지는 다음에 저장된다 */
            if (!x.exported_at) { await fn({ action: 'archive-mark', staff_code: staff, ids: [x.id] }, 60000); marked++; }
          } else if (!x.exported_at) throw new Error('사진을 받지 못함');
        } catch (e) { failed++; log('실패 #' + x.id + ' · ' + (e.message || e)); }
        prog((n + 1) / list.length);
      }
      log('완료 · 시험지 ' + saved + '개 저장' + (failed ? ' · 실패 ' + failed + '개 (다음에 다시 저장)' : ''));
      return { saved: saved, marked: marked, failed: failed, folder: root.name };
    } finally { running = false; }
  }

  window.GnsArchiveSync = {
    run: run, pick: pick, dirLoad: dirLoad, dirSave: dirSave, dirReady: dirReady,
    code: code, setCode: setCode, today: today, DAY_KEY: DAY_KEY,
    lastDay: function () { try { return localStorage.getItem(DAY_KEY) || ''; } catch (e) { return ''; } },
    fullDone: function () { try { return localStorage.getItem('gns-archive-full-v2') === '1'; } catch (e) { return true; } },
    markFull: function () { try { localStorage.setItem('gns-archive-full-v2', '1'); } catch (e) { } },
    markDay: function () { try { localStorage.setItem(DAY_KEY, today()); } catch (e) { } }
  };
})();
