/* ============================================================================
   📁 GNS 시험지 PC 자동 저장 (2026-12-21 원장님 요청)
   ----------------------------------------------------------------------------
   · 클라우드 보관함(gns_exam_archive)에서 아직 PC에 없는 시험지를 골라 둔 폴더에 저장한다.
   · 저장 위치: <고른 폴더>/GNS 시험지/<학생>/<단원 단계>/
        채점_1쪽.jpg · 채점_2쪽.jpg · 원본_1쪽.jpg · 원본_2쪽.jpg · 답.txt
     → 같은 학생 · 같은 단원 · 같은 단계 시험지는 **마지막에 확정한 시험지로 덮어쓴다** (파일이 쌓이지 않음)
   · 시험장(exam-zone.html)이 매일 밤 12시(꺼져 있었으면 다음에 켤 때) 자동으로 부른다.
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
  async function del(dir, name) { try { await dir.removeEntry(name); } catch (e) { } }
  function noteOf(a) { var n = String(a.steps || '').trim(); if (!n || !/[①②③④⑤]/.test(n)) return ''; var d = a.points != null && a.max != null ? Number(a.max) - Number(a.points) : 0; return ((d > 0 ? '-' + (Math.round(d * 10) / 10) + '점 ' : '') + n).slice(0, 60); }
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
            var part = !a.ok && Number(a.points) > 0; g.strokeStyle = 'rgba(226,30,30,.88)'; g.lineWidth = Math.max(3, Math.min(W, H) * .006); g.beginPath();
            if (a.ok) g.ellipse(cx, cy, w / 2 + h * .35, h / 2 + h * .35, 0, 0, Math.PI * 2);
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
      '\n확정: ' + new Date(it.confirmed_at).toLocaleString('ko-KR') + (it.exam_code ? '\n시험지: ' + it.exam_code : '') + '\n(같은 단원·단계는 마지막 시험지로 덮어써요)\n\n문항 | 학생 답 | 정답 | 결과\n' +
      (it.answers || []).map(function (a) { return [a.label || a.no, a.student_answer || '', a.correct_answer || '', (a.ok ? 'O' : (Number(a.points) > 0 ? '△' : 'X')) + (a.points != null && a.max != null ? ' ' + a.points + '/' + a.max : ''), noteOf(a)].filter(function (v, ix) { return ix < 4 || v; }).join(' | '); }).join('\n');
  }
  /** 한 장 저장 — 같은 학생·단원·단계 폴더의 고정 파일 이름에 덮어쓴다 */
  async function saveOne(root, it) {
    var am = (it.answers || []).filter(function (a) { return Array.isArray(a.box); });
    var m1 = await markedBlob(it.photo1, am.filter(function (a) { return (Number(a.img) || 1) === 1; }));
    var m2 = await markedBlob(it.photo2, am.filter(function (a) { return Number(a.img) === 2; }));
    var files = { '채점_1쪽.jpg': m1, '채점_2쪽.jpg': m2, '원본_1쪽.jpg': dataToBlob(it.photo1), '원본_2쪽.jpg': dataToBlob(it.photo2), '답.txt': new Blob(['\ufeff' + ansText(it)], { type: 'text/plain' }) };
    var d1 = await sub(root, 'GNS 시험지'), d2 = await sub(d1, safe(it.student_name || it.student_id)), d3 = await sub(d2, safe((it.unit_label || it.unit || '단원') + ' ' + (STAGE[it.stage] || it.stage || '')));
    for (var i = 0; i < FILES.length; i++) {
      var n = FILES[i];
      if (files[n]) await put(d3, n, files[n]); else await del(d3, n);    /* 새 시험지에 없는 쪽(예: 2쪽)은 지난 파일을 지운다 */
    }
  }
  function keyOf(x) { return String(x.student_id || x.student_name) + '|' + String(x.unit) + '|' + String(x.stage); }

  /** 아직 PC에 없는 시험지를 모두 저장 — 같은 학생·단원·단계는 가장 늦게 확정한 한 장만 받아 덮어쓴다 */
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
      var j = await fn({ action: 'archive-list', staff_code: staff }, 30000);
      var list = (j.items || []).slice().sort(function (a, b) { return Date.parse(a.confirmed_at) - Date.parse(b.confirmed_at); });
      if (!list.length) { log('새로 저장할 시험지가 없어요'); return { saved: 0, marked: 0 }; }
      var last = {};
      list.forEach(function (x) { last[keyOf(x)] = x; });
      var pickList = Object.keys(last).map(function (k) { return last[k]; });
      var done = [], ok = {}, i = 0;
      for (var n = 0; n < pickList.length; n++) {
        var x = pickList[n]; i++;
        try {
          var g = await fn({ action: 'archive-get', staff_code: staff, id: x.id }, 60000);
          await saveOne(root, g.item);
          ok[keyOf(x)] = true;
          log('저장 ' + (x.student_name || '') + ' · ' + (x.unit_label || '') + ' · ' + (STAGE[x.stage] || ''));
        } catch (e) { log('실패 #' + x.id + ' · ' + (e.message || e)); }
        prog(i / pickList.length);
      }
      /* 덮어쓴 예전 것(같은 학생·단원·단계)도 '받음'으로 표시 — 다음에 다시 받지 않게 */
      list.forEach(function (x) { if (ok[keyOf(x)]) done.push(x.id); });
      var marked = 0;
      if (done.length) {
        try { var m = await fn({ action: 'archive-mark', staff_code: staff, ids: done }, 60000); marked = (m && m.marked) || done.length; }
        catch (e) { log('저장은 끝났지만 클라우드 표시 실패 · ' + (e.message || e)); }
      }
      log('완료 · ' + Object.keys(ok).length + '개 시험지 저장 (확정 ' + done.length + '장 반영 · 같은 단원·단계는 마지막 것으로 덮어씀)');
      return { saved: Object.keys(ok).length, marked: marked, folder: root.name };
    } finally { running = false; }
  }

  window.GnsArchiveSync = {
    run: run, pick: pick, dirLoad: dirLoad, dirSave: dirSave, dirReady: dirReady,
    code: code, setCode: setCode, today: today, DAY_KEY: DAY_KEY,
    lastDay: function () { try { return localStorage.getItem(DAY_KEY) || ''; } catch (e) { return ''; } },
    markDay: function () { try { localStorage.setItem(DAY_KEY, today()); } catch (e) { } }
  };
})();
