/* ============================================================================
   GNS 진도표 — 학생 폰 앱이 페이지 안에 심는 스크립트 (v1.2.1 · 원장 이름 로그인)
   ----------------------------------------------------------------------------
   대상 화면 : world.html(진도표) · my-report.html(성적표) · math-3d.html(3D)
               · coin-shop.html(상점) · shop-proto.html(캐릭터 상점·강화)
   · 학생 폰에는 **내 데이터만** 내려온다 (서버 gns_student_pull 응답):
        GnsNative.getCloud() = { ok:true, student:{…pin·memo 없음…}, records:[내 기록만], updated_at }
   · 페이지 저장소(gns-students-v1 · gns-exams-v1)를 '내 학생 1명 + 내 기록'으로 맞춘다.
        - 이전 버전 앱에서 남은 다른 학생·다른 기록은 지운다.
        - 내 학생의 진도 깃발(conquest)은 이미 폰에 있던 것도 합집합으로 더한다(지우지 않음).
        - world.html·math-3d.html 이 저장소에 덧붙이는 필드(exportedAt·combat 등)는 건드리지 않는다.
   · 공통 이동 메뉴(gns-nav)와 관리자·원장 기능을 숨긴다 (화면마다 무엇을 숨기는지는 HIDE_CSS).
   · 화면 사이 이동은 앱 탭으로 넘긴다 : GnsApp.openTab('progress'|'report'|'3d'|'shop')
        (상점 안에서 캐릭터 상점 shop-proto.html 은 같은 탭 안에서 열고, 뒤로가기로 돌아온다)
   · window.GnsApp : 페이지가 앱에게 말을 거는 창구 (notifyPass · openSettings · syncNow · openTab)
   · 원장(체험) 로그인 — sid 가 'principal' 이면 서버가 개인정보 없는 원장 체험용 학생 객체
        { id:'principal', name:'임건민 (원장)', grade:'전체' } + records:[] 를 준다.
        이 폰에 아직 원장 지갑이 없을 때만 체험용 코인(100,000) 지갑을 채워 상점·캐릭터 구매를 시험해 볼 수 있게 한다
        (localStorage 에만 쓰고 학원 서버에는 쓰지 않는다).
   · 마지막에 'reload' 를 돌려주면 앱이 페이지를 한 번 새로 고친다 (세션당 최대 2회).
   ========================================================================== */
(function () {
  try {
    /* ── 0-1. 지금 화면 ─────────────────────────────────────────────────── */
    var here = '';
    try { here = (location.pathname.split('/').pop() || '').toLowerCase(); } catch (e) { }
    if (here.indexOf('.html') < 0) here = 'index.html';

    /* 앱 탭 이름 — 이 화면들은 앱 탭으로 넘긴다 */
    var TABS = {
      'world.html': 'report',      /* v1.4.0 — 진도표·상점 탭은 없어졌다 → 내 진도 */
      'my-report.html': 'report',
      'math-3d.html': '3d',
      'coin-shop.html': 'report'
    };

    if (!window.GnsApp) {
      window.GnsApp = {
        version: '1.2.1',
        notifyPass: function (t, b) {
          try { window.GnsNative.notifyPass(String(t || '통과닷!'), String(b || '')); } catch (e) { }
        },
        openSettings: function () {
          try { window.GnsNative.openSettings(); } catch (e) { }
        },
        syncNow: function () {
          try { window.GnsNative.requestSync(); } catch (e) { }
        },
        openTab: function (name) {
          try { window.GnsNative.openTab(String(name || '')); } catch (e) { }
        },
        toast: function (m) {
          try { window.GnsNative.toast(String(m || '')); } catch (e) { }
        }
      };
    }

    function toast(m) {
      try { window.GnsNative.toast(String(m || '')); } catch (e) { }
    }

    /* ── 0-2. 앱에서 숨길 것 (화면마다) ─────────────────────────────────── */
    var COMMON_CSS =
      '#gnsTop,#gnsNav{display:none!important}' +                 /* 공통 이동 줄 · 게임 전환 줄 */
      'html.gns-nav body{padding-top:0!important}';
    var HIDE_CSS = {
      'world.html':
        '#gnsTop,.pill.exam,.pill.map3d,#gnsTabs,a.gc.l-exam,a.gc.l-shop,a.gc.pet,a.gc.shop,' +
        '#unlockBtn,#cloudBtn,#dirPill{display:none!important}',
      /* 3D — 원장용 도구(체험 층 쌓기·초기화·예시 진도·진도 상태 바꾸기·서버 설정·학생 관리·내보내기)는 감춘다 */
      'math-3d.html':
        '#buildbar,#bb-reset,#progress-flag,#progress-reset,#cloud-chip,#cloud-pop,#mode-seg,#menu-open,#hint,#tp-toggle,#tip,#rel-chips,#mood-chips,' +
        '.status-block,#student-menu,#student-menu-add,#stu-export,#stu-import{display:none!important}',
      /* 코인 상점 — 원장님 상점 관리와 화면 이동 줄(앱 탭이 대신한다)은 감춘다. 교환·옷장·캐릭터 상점은 그대로 */
      'coin-shop.html':
        '#adminBtn,#adminPanel,nav.nav{display:none!important}',
      /* 캐릭터 상점 — 위쪽 게임 전환 줄(배틀·디펜스·펫)만 감춘다 */
      'shop-proto.html': ':root{--gnsnav:0px!important}'
    };
    try {
      var css = document.getElementById('gnsAppHideCss');
      if (!css) {
        css = document.createElement('style');
        css.id = 'gnsAppHideCss';
        (document.head || document.documentElement).appendChild(css);
      }
      var rules = COMMON_CSS + (HIDE_CSS[here] || '');
      if (css.textContent !== rules) css.textContent = rules;
      var top = document.getElementById('gnsTop');
      if (top && top.parentNode) top.parentNode.removeChild(top);
      document.documentElement.classList.remove('gns-nav');
    } catch (e) { }

    /* ── 0-3. 화면 이동 — 앱 탭으로 넘기고, 관리자 화면은 막는다 ───────── */
    function fileNameOf(href) {
      var h = String(href || '').split('#')[0].split('?')[0];
      var n = h.split('/').pop().toLowerCase();
      return n;
    }
    function routeTo(file) {
      if (file === 'shop-proto.html') { try { window.GnsNative.openTab('report'); } catch (e) { } return; }
      if (file === 'privacy.html') { location.href = 'privacy.html'; return; }
      var tab = TABS[file];
      if (tab) {
        try { window.GnsNative.openTab(tab); return; } catch (e) { }
        location.href = file;
        return;
      }
      toast('앱에서는 이 화면을 열 수 없어요');
    }
    try {
      document.addEventListener('click', function (e) {
        var a = (e.target && e.target.closest) ? e.target.closest('a[href]') : null;
        if (!a) return;
        var href = a.getAttribute('href') || '';
        if (!href || href.charAt(0) === '#') return;
        if (/^(https?:|mailto:|tel:|javascript:|data:)/i.test(href)) return;
        var file = fileNameOf(href);
        if (!/\.html?$/.test(file)) return;
        if (file === here) return;
        e.preventDefault();
        e.stopPropagation();
        routeTo(file);
      }, true);
    } catch (e) { }

    /* ── 1. 내 학생·내 기록을 페이지 저장소에 맞춘다 ──────────────────── */
    var A = {};
    try { A = JSON.parse(window.GnsNative.getConfig() || '{}') || {}; } catch (e) { }
    var myId = String(A.sid || '').trim();
    if (!myId) return 'ok';

    var cloud = null;
    try { cloud = JSON.parse(window.GnsNative.getCloud() || 'null'); } catch (e) { }
    if (!cloud || !cloud.ok || !cloud.student || !cloud.student.id) return 'ok';

    var mine = cloud.student;
    if (String(mine.id) !== myId) return 'ok';
    var myName = String(mine.name || A.name || '');

    var STU = 'gns-students-v1', EXAM = 'gns-exams-v1', ACTIVE = 'gns-active-student-v1';
    var changed = false;
    function same(a, b) { try { return JSON.stringify(a) === JSON.stringify(b); } catch (e) { return a === b; } }

    /* ── 1-1. 학생 저장소 : 내 학생 1명만 남긴다 ─────────────────────── */
    var store = null;
    try { store = JSON.parse(localStorage.getItem(STU) || 'null'); } catch (e) { }
    var stuList = (store && Array.isArray(store.students)) ? store.students : [];
    var curMine = null, hasOtherStu = false;
    for (var i = 0; i < stuList.length; i++) {
      var s = stuList[i];
      if (!s || !s.id) continue;
      if (String(s.id) === myId) curMine = s; else hasOtherStu = true;
    }

    var writeStore = false;
    var target;
    if (curMine) {
      target = curMine;
    } else {
      target = {};
      writeStore = true;
    }
    if (hasOtherStu || stuList.length !== 1) writeStore = true;

    /* 서버 학생 객체의 필드를 그대로 반영 (conquest·avatar 는 아래에서 따로) */
    for (var k in mine) {
      if (!Object.prototype.hasOwnProperty.call(mine, k)) continue;
      if (k === 'conquest' || k === 'avatar') continue;
      if (!same(target[k], mine[k])) { target[k] = mine[k]; writeStore = true; }
    }
    /* 진도 깃발 — 폰에 있던 것 + 서버 것 (켜기만 하고 끄지 않는다) */
    var cqFrom = (mine.conquest && typeof mine.conquest === 'object') ? mine.conquest : {};
    var cqTo = (target.conquest && typeof target.conquest === 'object') ? target.conquest : (target.conquest = {});
    for (var u in cqFrom) {
      if (!Object.prototype.hasOwnProperty.call(cqFrom, u)) continue;
      var dst = cqTo[u] || (cqTo[u] = {});
      var src = cqFrom[u] || {};
      for (var stg in src) {
        if (!Object.prototype.hasOwnProperty.call(src, stg)) continue;
        if (src[stg] && !dst[stg]) { dst[stg] = true; writeStore = true; }
      }
    }
    /* 내 캐릭터 — 폰에서 꾸민 것(옷장 cos 포함)을 지우지 않는다. 폰에 아직 없을 때만 서버 값을 받는다 */
    if (mine.avatar && typeof mine.avatar === 'object') {
      if (!target.avatar || typeof target.avatar !== 'object') { target.avatar = mine.avatar; writeStore = true; }
    }
    if (!store || String(store.selected || '') !== myId) writeStore = true;

    if (writeStore) {
      try {
        localStorage.setItem(STU, JSON.stringify({
          app: 'GNS 수학 교육과정 3D 보드게임 여정 맵 · 학생 진도 백업',
          version: 4, students: [target], selected: myId
        }));
        changed = true;
      } catch (e) { }
    }
    try {
      if (String(localStorage.getItem(ACTIVE) || '') !== myId) {
        localStorage.setItem(ACTIVE, myId); changed = true;
      }
    } catch (e) { }

    /* ── 1-2. 시험 기록 : 내 기록만 남긴다 ───────────────────────────── */
    var recs = [];
    var cr = Array.isArray(cloud.records) ? cloud.records : [];
    for (var r = 0; r < cr.length; r++) {
      var rec = cr[r];
      if (!rec || rec.demo) continue;
      var rid = rec.studentId != null ? String(rec.studentId) : '';
      if (rid && rid !== myId) continue;
      if (!rid && rec.name && myName && String(rec.name) !== myName) continue;
      recs.push(rec);
    }
    var curEx = null;
    try { curEx = JSON.parse(localStorage.getItem(EXAM) || 'null'); } catch (e) { }
    var curRecs = (curEx && Array.isArray(curEx.records)) ? curEx.records : [];
    var mineNow = [], otherNow = false;
    for (var j = 0; j < curRecs.length; j++) {
      var x = curRecs[j];
      if (!x) continue;
      var xid = x.studentId != null ? String(x.studentId) : '';
      if (x.demo) continue;
      if (xid === myId || (!xid && myName && String(x.name || '') === myName)) mineNow.push(x);
      else otherNow = true;
    }
    if (otherNow || !same(mineNow, recs)) {
      try {
        localStorage.setItem(EXAM, JSON.stringify({ version: 1, records: recs }));
        changed = true;
      } catch (e) { }
    }

    /* ── 1-3. 원장(체험) 로그인 — 이 폰에만 체험용 지갑(코인)을 채워 둔다 ── */
    if (myId === 'principal') {
      try {
        var WKEY = 'gns_shared_by_student_v1', WMIRROR = 'gns_shared_v1';
        var box = null;
        try { box = JSON.parse(localStorage.getItem(WKEY) || 'null'); } catch (e) { box = null; }
        var wDirty = false;
        if (!box || typeof box !== 'object' || Array.isArray(box)) { box = { v: 1, byStudent: {} }; wDirty = true; }
        if (!box.byStudent || typeof box.byStudent !== 'object' || Array.isArray(box.byStudent)) { box.byStudent = {}; wDirty = true; }
        if (!box.byStudent.principal) {
          box.byStudent.principal = {
            v: 2, coins: 100000, xp: 0,
            pet: { species: 'dragon', lv: 1, name: '청룡', icon: '🐉' },
            wins: 0, pvpWins: 0, battleClears: 0, defenseWave: 0, coopClears: 0,
            owned: {}, def: { cleared: {}, chapter: 1, diff: 'normal' },
            cosmetics: { owned: {} }, updated: Date.now()
          };
          wDirty = true;
        }
        if (wDirty) {
          try {
            localStorage.setItem(WKEY, JSON.stringify(box));
            var mir = box.byStudent.principal;
            try {
              localStorage.setItem(WMIRROR, JSON.stringify(Object.assign({}, mir, {
                v: 1, at: new Date().toISOString(), updated: Date.now(),
                source: 'gns-wallet · 학생별 지갑', mirrorOf: 'principal',
                student: { id: 'principal', name: myName, grade: String(mine.grade || '전체') }
              })));
            } catch (e) { }
            changed = true;
          } catch (e) { }
        }
      } catch (e) { }
    }

    if (changed) {
      var cnt = parseInt(sessionStorage.getItem('gnsPrepN') || '0', 10) || 0;
      if (cnt < 2) {
        try { sessionStorage.setItem('gnsPrepN', String(cnt + 1)); } catch (e) { }
        return 'reload';
      }
      return 'changed';
    }
    return 'ok';
  } catch (e) {
    return 'err';
  }
})();
