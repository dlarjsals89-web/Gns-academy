(function () {
  /* 🚫 상점 메뉴는 모든 화면에서 없앤다(원장님 2026-12-22 「상점 메뉴 아예 없애」) — 상점 화면 자체는 주소로만 남는다 */
  try {
    var noShop = document.createElement('style'); noShop.id = 'gnsNoShop';
    noShop.textContent = 'a[href$="coin-shop.html"],a[href$="shop-proto.html"],a[href*="coin-shop.html?"],a[href*="shop-proto.html?"],a[href$="pet-proto.html"],a[href$="battle-proto.html"],a[href$="defense-proto.html"]{display:none!important}';
    (document.head || document.documentElement).appendChild(noShop);
  } catch (e) { }
})();
/* =====================================================================
   🧭 GNS 공통 이동 메뉴 — 모든 화면 맨 위 한 줄 (2026-12-12)
   ---------------------------------------------------------------------
   · 화면 사이 이동은 이 줄 하나로 통일한다. 화면마다 흩어져 있던 바로가기는 숨긴다.
   · 오른쪽 학생 칩 = 지금 보고 있는 학생. 바꾸면 모든 화면이 그 학생 것으로 열린다.
       저장: gns-students-v1.selected · gns-active-student-v1 · gns-exam-last-student-v1
       (진도표·3D·상점·펫은 selected/active 를, 시험장은 last 를 먼저 본다)
   · 학생 비밀번호·원장 PIN 잠금은 진도표와 같은 규칙(GNS_LOCK)을 따른다.
   · 다른 화면으로 갈 때 3D 는 ?student= 를 붙여 그 학생으로 바로 연다.
   · 화면 위에 고정돼 있던 머리줄은 이 줄 높이만큼 아래로 내린다.
   ===================================================================== */
(function () {
  'use strict';
  if (window.__GNS_NAV) return;
  /* 학생 앱(GNS 진도표 WebView — User-Agent 에 GNSStudent/ · 또는 주소에 ?app=1)에서는 공통 이동 메뉴를 띄우지 않는다.
     학생 폰에서 시험장·명부·성적표 같은 관리자 화면으로 가는 길을 막기 위한 것이다. */
  try {
    if (/GNSStudent\//.test(navigator.userAgent || '')) return;
    if (/(?:^|[?&])app=1(?:&|$)/.test(location.search || '')) return;
    if (/(?:^|[?&])guest=1(?:&|$)/.test(location.search || "")) return;   /* 공개 둘러보기 */
  } catch (e) { }
  /* 🎓 웹/PWA 학생 로그인 세션 — 있으면 관리자 메뉴 대신 학생용 4탭(진도표·성적표·3D·상점)+로그아웃 막대를 그린다.
     math-3d · my-report 처럼 data-student-only="1" 로 부른 화면에서는 세션이 있을 때만 막대를 띄운다(없으면 원래 화면 그대로). */
  var STUDENT_ONLY = false;
  try { var _cs = document.currentScript; STUDENT_ONLY = !!(_cs && _cs.getAttribute && _cs.getAttribute('data-student-only') === '1'); } catch (e) { }
  var WEB_SESS = null;
  try {
    var _ws = JSON.parse(localStorage.getItem('gns-web-session-v1') || 'null');
    if (_ws && _ws.token && _ws.sid && (!_ws.expiresAt || +_ws.expiresAt > Date.now())) WEB_SESS = _ws;
  } catch (e) { }
  if (STUDENT_ONLY && !WEB_SESS) return;
  if (WEB_SESS) { window.__GNS_NAV = true; buildStudentWebNav(WEB_SESS); return; }

  window.__GNS_NAV = true;

  var H = 38;
  /* iOS 홈 화면 웹앱(전체화면, black-translucent) — 상태표시줄·노치 자리(env(safe-area-inset-top))만큼 내려서 그린다 */
  function safeTop() {
    try {
      if (!document.body) return 0;
      var p = document.createElement('div');
      p.style.cssText = 'position:fixed;left:0;top:0;width:0;height:env(safe-area-inset-top,0px);visibility:hidden;pointer-events:none';
      document.body.appendChild(p);
      var h = p.offsetHeight || 0;
      if (p.parentNode) p.parentNode.removeChild(p);
      return h;
    } catch (e) { return 0; }
  }
  var ST = safeTop();
  try { if (window.top !== window) { /* 화면 안에 숨은 틀(자동 인쇄 대기)은 이름을 갖지 않는다 — 메뉴가 그 틀 안에서 열려 안 보이던 문제 */ } else if (here0() === 'exam-zone.html') window.name = 'gns-exam'; else if (!window.name || window.name === 'gns-exam') window.name = 'gns-main'; } catch (e) { }
  function here0() { return (location.pathname.split('/').pop() || 'index.html').toLowerCase(); }
  var PAGES = [
    ['index.html', '🏠', '학원'],
    ['exam-zone.html', '📝', '시험장'],
    ['world.html', '🗺️', '진도표'],
    ['math-3d.html', '🏙️', '3D'],
    ['print-room.html', '🖨️', '인쇄실'],
    ['roster.html', '📋', '학생 명부'],
    ['report.html', '📊', '성적표'],
    ['grade-live.html', '📡', '채점 현황'],
    ['coin-shop.html#deco', '🧥', '꾸미기'],
    ['office.html', '🏢', '사무실'],
    ['lab.html', '🧪', '실험실']
  ];
  /* 화면마다 흩어져 있던 '다른 화면으로 가기' — 이 줄로 모았으니 숨긴다 (단원 시험 보기 같은 상황별 단추는 남김) */
  var HIDE = {
    'world.html': '#gnsTabs, .pill.exam, .pill.map3d, a.gc.l-exam, a.gc.l-shop, a.gc.pet, a.gc.shop',
    'coin-shop.html': 'nav:not(#gnsTop) a[href="exam-zone.html"], nav:not(#gnsTop) a[href="math-3d.html"], nav:not(#gnsTop) a[href="world.html"], nav:not(#gnsTop) a[aria-current="page"]',
    'exam-zone.html': '.quicknav a.qn, a.hub-link, a[href="grade-live.html"], a[href="index.html"]',
    'office.html': 'a.back, a.vbtn[href="grade-live.html"]',
    'report.html': 'a.rnav',
    'print-room.html': 'a.bt.g[href="world.html"]',
    'math-3d.html': 'a.fj.link',
    'grade-live.html': 'a[href="exam-zone.html"]'
  };

  var here = (location.pathname.split('/').pop() || 'index.html').toLowerCase();
  if (here === '' || here.indexOf('.html') < 0) here = 'index.html';

  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { } }
  function doc() { try { var d = JSON.parse(lsGet('gns-students-v1') || 'null'); return d && Array.isArray(d.students) ? d : { students: [] }; } catch (e) { return { students: [] }; } }
  function students() { return doc().students.filter(function (s) { return s && s.name && !s.demo; }); }
  function qs(k) { try { return new URLSearchParams(location.search).get(k); } catch (e) { return null; } }
  function activeId() {
    var l = students(), d = doc(), ids = {};
    l.forEach(function (s) { ids[String(s.id)] = 1; });
    var q = qs('student') || qs('stu');
    if (q && ids[q]) return q;
    if (d.selected && ids[String(d.selected)]) return String(d.selected);
    var a = String(lsGet('gns-active-student-v1') || '').replace(/^"|"$/g, '');
    return ids[a] ? a : '';
  }
  function nameOf(id) { var s = students().filter(function (x) { return String(x.id) === String(id); })[0]; return s ? s.name : ''; }
  function writeActive(id) {
    /* 명부(학생 목록)는 절대 새로 쓰지 않는다 — 고른 학생 표시(selected)만 바꾸고, 저장 시각(exportedAt)도 그대로 둔다.
       (예전에는 저장 시각을 지금으로 바꿔 이 기기 명부가 '최신'으로 보이게 만들었다 — 2026-12-13 명부 사고) */
    try {
      var raw = JSON.parse(lsGet('gns-students-v1') || 'null');
      if (raw && Array.isArray(raw.students) && raw.students.length) { raw.selected = id || null; lsSet('gns-students-v1', JSON.stringify(raw)); }
    } catch (e) { }
    lsSet('gns-active-student-v1', id || null);
    lsSet('gns-exam-last-student-v1', id || null);
    if (id) lsSet('gns-exam-blank-v1', null);
  }
  /* 열려 있는 시험장 창은 새로고침하지 않고 앞으로만 — 채점 중이던 화면이 처음으로 돌아가지 않게 (2026-12-23)
     주소 없이 열면 같은 이름의 창은 그대로 돌아온다. 새로 생긴 빈 창이거나 시험장이 아닌 화면일 때만 주소를 넣는다. */
  function openExam(url) {
    var w = window.open('', 'gns-exam'); if (!w) return;
    var on = false;
    try { on = /\/exam-zone\.html$/i.test(w.location.pathname); } catch (er) { }
    if (!on) w.location.href = new URL(url, location.href).href;
    try { w.focus(); } catch (er) { }
  }
  function hrefFor(page, id) {
    if (!id) return page;
    if (page === 'math-3d.html') return page + '?student=' + encodeURIComponent(id);
    return page;
  }

  var css = document.createElement('style');
  css.id = 'gnsNavCss';
  css.textContent =
    '#gnsTop{position:fixed;left:0;right:0;top:0;height:' + (H + ST) + 'px;padding-top:' + ST + 'px;z-index:59;display:flex;align-items:center;gap:6px;padding:' + ST + 'px 8px 0 6px;' +
    'background:#0A1324;border-bottom:1px solid rgba(120,200,240,.22);font:600 13px/1 "Pretendard","Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,sans-serif;color:#DCE8F7;box-sizing:border-box}' +
    '#gnsTop *{box-sizing:border-box}' +
    '#gnsTop .gt-links{flex:1;min-width:0;display:flex;gap:2px;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch}' +
    '#gnsTop .gt-links::-webkit-scrollbar{display:none}' +
    '#gnsTop a{flex:none;display:inline-flex;align-items:center;gap:4px;height:28px;padding:0 9px;border-radius:8px;color:#BFD3EA;text-decoration:none;white-space:nowrap}' +
    '#gnsTop a:hover{background:rgba(255,255,255,.07);color:#fff}' +
    '#gnsTop a.on{background:#1C3A5C;color:#fff;box-shadow:inset 0 -2px 0 #4FD1E8}' +
    '#gnsTop .gt-stu{flex:none;position:relative}' +
    '#gnsTop .gt-stu button{height:28px;max-width:160px;padding:0 10px;border-radius:999px;border:1px solid rgba(255,214,120,.55);background:rgba(255,200,90,.12);color:#FFE6A8;font:inherit;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
    '#gnsTop .gt-stu button.none{border-color:rgba(255,255,255,.25);background:transparent;color:#BFD3EA}' +
    '#gnsTop .gt-menu{position:absolute;right:0;top:34px;min-width:200px;max-height:60vh;overflow:auto;background:#0E1A30;border:1px solid rgba(120,200,240,.3);border-radius:12px;padding:6px;box-shadow:0 12px 30px rgba(0,0,0,.45)}' +
    '#gnsTop .gt-menu[hidden]{display:none}' +
    '#gnsTop .gt-menu b{display:block;font-size:11px;color:#8FA8C6;padding:6px 8px 4px}' +
    '#gnsTop .gt-menu button{display:block;width:100%;text-align:left;height:auto;max-width:none;padding:9px 10px;border:0;border-radius:8px;background:transparent;color:#E5EEF9;font:inherit;cursor:pointer}' +
    '#gnsTop .gt-menu button:hover,#gnsTop .gt-menu button.on{background:#1C3A5C}' +
    '#gnsTop .gt-menu input{width:100%;height:32px;margin:2px 0 4px;padding:0 9px;border-radius:8px;border:1px solid rgba(255,255,255,.2);background:#081222;color:#fff;font:inherit}' +
    '@media (max-width:700px){#gnsTop a span{display:none}#gnsTop a{padding:0 8px;font-size:16px}#gnsTop a.on span{display:inline;font-size:12px}}' +
    '@media print{#gnsTop{display:none!important}}' +
    'html.gns-nav body{padding-top:' + (H + ST) + 'px!important}' +
    '@media print{html.gns-nav body{padding-top:0!important}}';

  function build() {
    if (document.getElementById('gnsTop')) return;
    document.head.appendChild(css);
    var id = activeId();
    var bar = document.createElement('nav');
    bar.id = 'gnsTop';
    bar.setAttribute('aria-label', 'GNS 화면 이동');
    var links = '<div class="gt-links">' + PAGES.map(function (p) {
      return '<a href="' + hrefFor(p[0], id) + '" data-page="' + p[0] + '"' + (p[0].split('#')[0] === here ? ' class="on" aria-current="page"' : '') + '>' + p[1] + '<span>' + p[2] + '</span></a>';
    }).join('') + '</div>';
    bar.innerHTML = links + '<div class="gt-stu"><button type="button" id="gtStuBtn" aria-haspopup="true"></button><div class="gt-menu" id="gtStuMenu" hidden></div></div>';
    document.body.insertBefore(bar, document.body.firstChild);
    document.documentElement.classList.add('gns-nav');
    paintChip();
    /* 좁은 화면에서도 지금 화면 칸이 보이게 */
    try { var onA = bar.querySelector('a.on'), gl = bar.querySelector('.gt-links'); if (onA && gl) gl.scrollLeft = Math.max(0, onA.offsetLeft - (gl.clientWidth - onA.offsetWidth) / 2); } catch (er) { }

    /* 다른 화면으로 갈 때 — 그때의 학생을 붙여 보낸다 */
    bar.querySelector('.gt-links').addEventListener('click', function (e) {
      var a = e.target.closest('a[data-page]'); if (!a) return;
      a.href = hrefFor(a.dataset.page, activeId());
      /* 📝 시험장 창은 따로 하나만 — 자동 채점이 돌고 있는 창을 다른 화면으로 넘기지 않는다
           · 시험장에서 다른 화면을 누르면 → 다른 창(gns-main)에서 연다
           · 다른 화면에서 시험장을 누르면 → 이미 열린 시험장 창으로 간다(없으면 새 창) */
      if (a.dataset.page === here) return;
      if (here === 'exam-zone.html') { e.preventDefault(); var w = window.open(a.href, 'gns-main'); if (w) try { w.focus(); } catch (er) { } }
      else if (a.dataset.page === 'exam-zone.html') { e.preventDefault(); openExam(a.href); }
      else if (a.dataset.page === 'index.html') { e.preventDefault(); var hw = window.open(a.href, '_blank'); if (!hw) location.href = a.href; }   /* 학원 홈은 손님용이라 메뉴가 없다 — 새 창으로 */
    });
    var btn = bar.querySelector('#gtStuBtn'), menu = bar.querySelector('#gtStuMenu');
    btn.addEventListener('click', function (e) { e.stopPropagation(); if (menu.hidden) openMenu(); else menu.hidden = true; });
    document.addEventListener('click', function (e) { if (!menu.hidden && !bar.contains(e.target)) menu.hidden = true; });
    menu.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-id]'); if (!b) return;
      menu.hidden = true;
      choose(b.dataset.id);
    });
    menu.addEventListener('input', function (e) {
      if (e.target.tagName !== 'INPUT') return;
      var q = e.target.value.trim();
      [].forEach.call(menu.querySelectorAll('button[data-id]'), function (b) { b.hidden = !!q && b.dataset.id !== '' && b.textContent.indexOf(q) < 0; });
    });
    shift();
    hideOld();
    setTimeout(shift, 600); setTimeout(hideOld, 600); setTimeout(shift, 2000); setTimeout(hideOld, 2000);
    applyToPage();
  }
  function paintChip() {
    var btn = document.getElementById('gtStuBtn'); if (!btn) return;
    var id = window.GNS_EXAM_BLANK ? '' : activeId(), nm = id ? nameOf(id) : '';   /* 시험장은 채점이 끝나면 학생 칸을 비운다 */
    btn.textContent = nm ? '👦 ' + nm : '👥 학생 선택';
    btn.className = nm ? '' : 'none';
    btn.title = nm ? '지금 보고 있는 학생 — 눌러서 바꾸기. 다른 화면으로 가도 이 학생 것만 보입니다' : '학생을 고르면 모든 화면이 그 학생 것으로 열립니다';
  }
  function openMenu() {
    var menu = document.getElementById('gtStuMenu'), id = activeId(), l = students();
    menu.innerHTML = '<b>학생 고르기 — 모든 화면에 적용</b>' + (l.length > 8 ? '<input type="search" placeholder="이름 찾기">' : '') +
      '<button type="button" data-id=""' + (id ? '' : ' class="on"') + '>👥 선택 안 함 (전체 보기)</button>' +
      l.map(function (s) { return '<button type="button" data-id="' + String(s.id).replace(/"/g, '&quot;') + '"' + (String(s.id) === id ? ' class="on"' : '') + '>' + String(s.name).replace(/[<>&]/g, '') + '</button>'; }).join('');
    menu.hidden = false;
  }
  function choose(id) {
    if (String(id) === activeId() && !window.GNS_EXAM_BLANK) return;
    function go() {
      writeActive(id);
      /* 주소에 다른 학생이 붙어 있으면 떼고 새로 연다 — 화면이 그 학생 것으로 처음부터 다시 그려진다 */
      var u = new URL(location.href);
      u.searchParams.delete('student'); u.searchParams.delete('stu'); u.searchParams.delete('stage');
      if (id && here === 'math-3d.html') u.searchParams.set('student', id);
      location.href = u.toString();
    }
    var L = window.GNS_LOCK;
    if (id && L && L.isAdmin && !L.isAdmin()) {
      if (L.studentPin && L.studentPin(id) && L.gateStudent) { L.gateStudent(id, go, { sub: '이 학생의 진도를 열려면 학생이 정한 4자리 비밀번호가 필요합니다.' }); return; }
      var cfg = L.cfg ? L.cfg() : {};
      if (cfg.lockSwitch && L.require) { L.require({ sub: '학생을 바꾸려면 원장님 PIN이 필요합니다.' }, go); return; }
    }
    go();
  }

  /* 화면 맨 위에 붙어 있던 고정 머리줄·전체 화면 판은 이 줄 높이만큼 내린다 */
  function shift() {
    var all = document.body.getElementsByTagName('*');
    for (var i = 0; i < all.length; i++) {
      var el = all[i];
      if (el.id === 'gnsTop' || el._gnsShift || el.closest('#gnsTop')) continue;
      var cs = getComputedStyle(el);
      if (cs.position !== 'fixed' && cs.position !== 'sticky') continue;
      if (cs.display === 'none') continue;
      if (cs.position === 'sticky') { var pf = el.parentElement, inFix = false; while (pf && pf !== document.body) { if (getComputedStyle(pf).position === 'fixed') { inFix = true; break; } pf = pf.parentElement; } if (inFix) continue; }   /* 창 안의 머리줄은 내리지 않는다 */
      var t = parseFloat(cs.top);
      if (isNaN(t) || t > 4 || t < -1) continue;
      /* 화면 전체를 덮는 창(모달·가림막)이 열려 있지 않은 상태에서만 잰다 — 닫힌 모달은 그냥 둬도 위에 뜬다 */
      if (+cs.zIndex >= 59 && cs.position === 'fixed' && el.offsetHeight > window.innerHeight * 0.8 && cs.visibility !== 'hidden' && cs.opacity !== '0') continue;
      el._gnsShift = 1;
      el.style.top = (t + H + safeTop()) + 'px';
    }
  }
  function hideOld() {
    var sel = HIDE[here];
    if (sel) [].forEach.call(document.querySelectorAll(sel), function (a) { if (!a.closest('#gnsTop')) a.style.display = 'none'; });
    /* '…로 돌아가기' 글자 링크도 모두 이 줄로 대신한다 */
    [].forEach.call(document.querySelectorAll('a[href$=".html"]'), function (a) {
      if (a.closest('#gnsTop')) return;
      if (/로 돌아가기$|로 가기$/.test((a.textContent || '').trim()) && !a.closest('.backexam,#backExam')) a.style.display = 'none';
    });
  }

  /* 학생을 고른 채로 들어온 화면 — 그 학생 것만 보이게 */
  function applyToPage() {
    var id = activeId(); if (!id) return;
    function setSel(selector) {
      var s = document.querySelector(selector);
      if (!s || s.value === id) return false;
      if (![].some.call(s.options || [], function (o) { return o.value === id; })) return false;
      s.value = id; s.dispatchEvent(new Event('change', { bubbles: true }));
      return true;
    }
    var tries = 0;
    (function again() {
      var done = 0;
      if (here === 'report.html') { ['#rF', '#pS', '#rS', '#phS'].forEach(function (s) { if (setSel(s)) done++; }); }
      if (here === 'print.html') { if (setSel('#stu')) done++; }
      if (here === 'math-3d.html' && !qs('student') && window.GNS_MAP && window.GNS_MAP.student && window.GNS_MAP.ready) {
        try { window.GNS_MAP.student(id, { silent: true }); done++; } catch (e) { }
      }
      if (!done && ++tries < 12) setTimeout(again, 500);
    })();
  }

  window.addEventListener('storage', function (e) { if (e.key === 'gns-students-v1' || e.key === 'gns-active-student-v1') paintChip(); });
  document.addEventListener('gns:student-change', paintChip);
  window.GNS_NAV = { activeId: activeId, choose: choose, shift: shift, height: H };

  /* ------------------------------------------------------------------
     🎓 웹/PWA 학생 로그인 모드 — 상단 4탭(진도표 · 성적표 · 3D · 상점) + 로그아웃
     안드로이드 앱(GNSStudent UA)에서는 위에서 일찍 return 되므로 절대 뜨지 않는다.
     ------------------------------------------------------------------ */
  function buildStudentWebNav(sess) {
    var here = (location.pathname.split('/').pop() || '').toLowerCase();
    if (here === '' || here.indexOf('.html') < 0) here = 'world.html';
    var activeHere = (here === 'shop-proto.html') ? 'coin-shop.html' : here;
    var TABS = [
      ['world.html', '🗺️', '진도표', '진도표'],
      ['my-report.html', '📊', '성적표', '성적표'],
      ['math-3d.html', '🏝️', '하늘섬', '하늘섬'],
      ['coin-shop.html#deco', '🧥', '꾸미기', '꾸미기']
    ];
    var H2 = 42;
    function safeTop() {
      try {
        if (!document.body) return 0;
        var p = document.createElement('div');
        p.style.cssText = 'position:fixed;left:0;top:0;width:0;height:env(safe-area-inset-top,0px);visibility:hidden;pointer-events:none';
        document.body.appendChild(p);
        var h = p.offsetHeight || 0;
        if (p.parentNode) p.parentNode.removeChild(p);
        return h;
      } catch (e) { return 0; }
    }
    function build() {
      if (document.getElementById('gnsTop')) return;
      var ST = safeTop();
      var css = document.createElement('style');
      css.id = 'gnsNavCss';
      css.textContent =
        '#gnsTop.gw-top{position:fixed;left:0;right:0;top:0;height:' + (H2 + ST) + 'px;padding:' + ST + 'px 6px 0 6px;z-index:59;' +
        'display:flex;align-items:center;gap:4px;background:#0A1324;border-bottom:1px solid rgba(120,200,240,.22);' +
        'font:700 12px/1 "Pretendard","Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,sans-serif;color:#DCE8F7;box-sizing:border-box}' +
        '#gnsTop.gw-top *{box-sizing:border-box}' +
        '#gnsTop .gw-tabs{flex:1;min-width:0;display:flex;gap:3px}' +
        '#gnsTop .gw-tab{flex:1 1 0;min-width:0;display:inline-flex;align-items:center;justify-content:center;gap:3px;height:30px;padding:0 3px;' +
        'border-radius:9px;color:#BFD3EA;text-decoration:none;white-space:nowrap;overflow:hidden}' +
        '#gnsTop .gw-tab .gw-ico{font-size:13px;line-height:1;flex:none}' +
        '#gnsTop .gw-tab .gw-lbl{overflow:hidden;text-overflow:ellipsis}' +
        '#gnsTop .gw-tab.on{background:#1C3A5C;color:#fff;box-shadow:inset 0 -2px 0 #4FD1E8}' +
        '#gnsTop .gw-out{flex:none;height:30px;padding:0 8px;border-radius:9px;border:1px solid rgba(255,214,120,.42);' +
        'background:rgba(255,200,90,.08);color:#FFE6A8;font:inherit;font-size:11px;font-weight:800;cursor:pointer;white-space:nowrap}' +
        '#gnsTop .gw-out:hover{background:rgba(255,200,90,.16)}' +
        '@media (max-width:350px){#gnsTop .gw-tab{font-size:11px;gap:2px}#gnsTop .gw-tab .gw-ico{font-size:12px}#gnsTop .gw-out{padding:0 6px;font-size:10.5px}}' +
        'html.gns-nav body{padding-top:' + (H2 + ST) + 'px!important}' +
        '@media print{#gnsTop{display:none!important}html.gns-nav body{padding-top:0!important}}';
      document.head.appendChild(css);
      /* 학생 화면에서는 관리자 메뉴·다른 화면 중복 바로가기를 감춘다 (앱 inject.js 와 같은 규칙) */
      var HIDE2 = {
        'world.html': '.stu-switch,.pill.exam,.pill.map3d,#gnsTabs,a.gc.l-exam,a.gc.l-shop,a.gc.pet,a.gc.shop,#unlockBtn,#cloudBtn,#dirPill{display:none!important}',
        'math-3d.html': '#buildbar,#bb-reset,#progress-flag,#progress-reset,#cloud-chip,#cloud-pop,.status-block,#student-menu,#student-menu-add,#stu-export,#stu-import{display:none!important}',
        'coin-shop.html': '#adminBtn,#adminPanel,nav.nav{display:none!important}',
        'shop-proto.html': ':root{--gnsnav:0px!important}'
      };
      var hideCss = document.createElement('style');
      hideCss.id = 'gnsStudentWebCss';
      hideCss.textContent = HIDE2[here] || '';
      document.head.appendChild(hideCss);

      var bar = document.createElement('nav');
      bar.id = 'gnsTop';
      bar.className = 'gw-top';
      bar.setAttribute('aria-label', '학생 화면 이동');
      bar.innerHTML = '<div class="gw-tabs">' + TABS.map(function (t) {
        var on = (t[0].split('#')[0] === activeHere);
        return '<a class="gw-tab' + (on ? ' on' : '') + '" href="' + t[0] + '" data-page="' + t[0] + '"' +
          (on ? ' aria-current="page"' : '') + ' title="' + t[3] + '"><span class="gw-ico" aria-hidden="true">' + t[1] +
          '</span><span class="gw-lbl">' + t[2] + '</span></a>';
      }).join('') + '</div><button type="button" class="gw-out" id="gwLogout" title="' +
        String(sess.name || '').replace(/"/g, '&quot;') + ' 님 · 로그아웃">로그아웃</button>';
      document.body.insertBefore(bar, document.body.firstChild);
      document.documentElement.classList.add('gns-nav', 'gns-student-web');

      var out = bar.querySelector('#gwLogout');
      if (out) out.addEventListener('click', function () {
        if (!window.confirm('로그아웃할까요?\n학원 기록은 그대로 있고, 다시 로그인하면 또 보여요.')) return;
        out.disabled = true; out.textContent = '…';
        var go = function () { location.replace('student-login.html?logout=1'); };
        try {
          if (window.GNS_WEB_SESSION && window.GNS_WEB_SESSION.logout) {
            window.GNS_WEB_SESSION.logout().then(go, go);
            return;
          }
        } catch (e) { }
        /* 세션 도우미 스크립트가 없는 화면용 대비책 */
        try {
          if (sess.token) fetch('https://qwxeaswadydjelnhnfyp.supabase.co/rest/v1/rpc/gns_student_logout', {
            method: 'POST', headers: { 'apikey': 'sb_publishable_NwbrndVteMGBKVSBEWslUA_nvbDl0sX', 'Authorization': 'Bearer sb_publishable_NwbrndVteMGBKVSBEWslUA_nvbDl0sX', 'Content-Type': 'application/json' },
            body: JSON.stringify({ p_token: sess.token }), cache: 'no-store'
          }).catch(function () { });
        } catch (e) { }
        try {
          ['gns-web-session-v1', 'gns-students-v1', 'gns-exams-v1', 'gns-active-student-v1', 'gns-exam-last-student-v1', 'gns_shared_by_student_v1', 'gns_shared_v1', 'gns-coins-v1'].forEach(function (k) { try { localStorage.removeItem(k); } catch (e) { } });
        } catch (e) { }
        setTimeout(go, 150);
      });

      /* math-3d 처럼 화면 맨 위에 고정된 머리줄은 이 막대 높이만큼 아래로 내린다 */
      try {
        [].forEach.call(document.body.getElementsByTagName('*'), function (el) {
          if (el.id === 'gnsTop' || el.closest('#gnsTop')) return;
          var cs = getComputedStyle(el);
          if (cs.position !== 'fixed' && cs.position !== 'sticky') return;
          if (cs.display === 'none') return;
          var t = parseFloat(cs.top);
          if (isNaN(t) || t > 4 || t < -1) return;
          if (+cs.zIndex >= 59 && cs.position === 'fixed' && el.offsetHeight > window.innerHeight * 0.8) return;
          el.style.top = (t + H2 + ST) + 'px';
        });
      } catch (e) { }
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build);
    else build();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build);
  else build();
})();
