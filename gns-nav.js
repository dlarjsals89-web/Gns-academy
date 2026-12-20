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
  try { if (here0() === 'exam-zone.html') window.name = 'gns-exam'; else if (!window.name || window.name === 'gns-exam') window.name = 'gns-main'; } catch (e) { }
  function here0() { return (location.pathname.split('/').pop() || 'index.html').toLowerCase(); }
  var PAGES = [
    ['index.html', '🏠', '학원'],
    ['exam-zone.html', '📝', '시험장'],
    ['world.html', '🗺️', '진도표'],
    ['math-3d.html', '🏙️', '3D'],
    ['print-room.html', '🖨️', '인쇄실'],
    ['roster.html', '📋', '학생 명부'],
    ['coin-shop.html', '🎁', '코인 상점'],
    ['shop-proto.html', '🛒', '108 상점'],
    ['pet-proto.html', '🐾', '펫'],
    ['report.html', '📊', '성적표'],
    ['grade-live.html', '📡', '채점 현황'],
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
      return '<a href="' + hrefFor(p[0], id) + '" data-page="' + p[0] + '"' + (p[0] === here ? ' class="on" aria-current="page"' : '') + '>' + p[1] + '<span>' + p[2] + '</span></a>';
    }).join('') + '</div>';
    bar.innerHTML = links + '<div class="gt-stu"><button type="button" id="gtStuBtn" aria-haspopup="true"></button><div class="gt-menu" id="gtStuMenu" hidden></div></div>';
    document.body.insertBefore(bar, document.body.firstChild);
    document.documentElement.classList.add('gns-nav');
    paintChip();

    /* 다른 화면으로 갈 때 — 그때의 학생을 붙여 보낸다 */
    bar.querySelector('.gt-links').addEventListener('click', function (e) {
      var a = e.target.closest('a[data-page]'); if (!a) return;
      a.href = hrefFor(a.dataset.page, activeId());
      /* 📝 시험장 창은 따로 하나만 — 자동 채점이 돌고 있는 창을 다른 화면으로 넘기지 않는다
           · 시험장에서 다른 화면을 누르면 → 다른 창(gns-main)에서 연다
           · 다른 화면에서 시험장을 누르면 → 이미 열린 시험장 창으로 간다(없으면 새 창) */
      if (a.dataset.page === here) return;
      if (here === 'exam-zone.html') { e.preventDefault(); var w = window.open(a.href, 'gns-main'); if (w) try { w.focus(); } catch (er) { } }
      else if (a.dataset.page === 'exam-zone.html') { e.preventDefault(); var w2 = window.open(a.href, 'gns-exam'); if (w2) try { w2.focus(); } catch (er) { } }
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
    var id = activeId(), nm = id ? nameOf(id) : '';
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
    if (String(id) === activeId()) return;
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
      if (L.studentPin && L.studentPin(id) && L.gateStudent) { L.gateStudent(id, go, { sub: '이 학생의 진도·코인을 열려면 학생이 정한 4자리 비밀번호가 필요합니다.' }); return; }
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

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build);
  else build();
})();
