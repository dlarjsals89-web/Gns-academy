/* ============================================================================
   GNS 진도표 — 학생 폰 앱이 world.html / my-report.html 안에 심는 스크립트 (v1.1.0)
   ----------------------------------------------------------------------------
   · 학생 폰에는 **내 데이터만** 내려온다 (서버 gns_student_pull 응답):
        GnsNative.getCloud() = { ok:true, student:{…pin·memo 없음…}, records:[내 기록만], updated_at }
   · 페이지 저장소(gns-students-v1 · gns-exams-v1)를 '내 학생 1명 + 내 기록'으로 맞춘다.
        - 이전 버전 앱에서 남은 다른 학생·다른 기록은 지운다.
        - 내 학생의 진도 깃발(conquest)은 이미 폰에 있던 것도 합집합으로 더한다(지우지 않음).
        - world.html 이 저장소에 덧붙이는 필드(exportedAt·combat 등)는 건드리지 않는다.
   · 공통 이동 메뉴(gns-nav)와 관리자 화면 단추는 숨긴다.
   · window.GnsApp : 페이지가 앱에게 말을 거는 창구 (notifyPass · openSettings · syncNow)
   · 마지막에 'reload' 를 돌려주면 앱이 페이지를 한 번 새로 고친다 (세션당 최대 2회).
   ========================================================================== */
(function () {
  try {
    if (!window.GnsApp) {
      window.GnsApp = {
        version: '1.1.0',
        notifyPass: function (t, b) {
          try { window.GnsNative.notifyPass(String(t || '통과닷!'), String(b || '')); } catch (e) {}
        },
        openSettings: function () {
          try { window.GnsNative.openSettings(); } catch (e) {}
        },
        syncNow: function () {
          try { window.GnsNative.requestSync(); } catch (e) {}
        }
      };
    }

    /* ── 0. 공통 이동 메뉴(gns-nav) · 관리자 화면 단추 숨김 ───────────────── */
    try {
      var css = document.getElementById('gnsAppHideCss');
      if (!css) {
        css = document.createElement('style');
        css.id = 'gnsAppHideCss';
        css.textContent =
          '#gnsTop,.pill.exam,.pill.map3d,#gnsTabs,a.gc.l-exam,a.gc.l-shop,a.gc.pet,a.gc.shop,' +
          '#unlockBtn,#cloudBtn,#dirPill{display:none!important}' +
          'html.gns-nav body{padding-top:0!important}';
        (document.head || document.documentElement).appendChild(css);
      }
      var top = document.getElementById('gnsTop');
      if (top && top.parentNode) top.parentNode.removeChild(top);
      document.documentElement.classList.remove('gns-nav');
    } catch (e) {}

    var A = {};
    try { A = JSON.parse(window.GnsNative.getConfig() || '{}') || {}; } catch (e) {}
    var myId = String(A.sid || '').trim();
    if (!myId) return 'ok';

    var cloud = null;
    try { cloud = JSON.parse(window.GnsNative.getCloud() || 'null'); } catch (e) {}
    if (!cloud || !cloud.ok || !cloud.student || !cloud.student.id) return 'ok';

    var mine = cloud.student;
    if (String(mine.id) !== myId) return 'ok';
    var myName = String(mine.name || A.name || '');

    var STU = 'gns-students-v1', EXAM = 'gns-exams-v1', ACTIVE = 'gns-active-student-v1';
    var changed = false;
    function same(a, b) { try { return JSON.stringify(a) === JSON.stringify(b); } catch (e) { return a === b; } }

    /* ── 1. 학생 저장소 : 내 학생 1명만 남긴다 ───────────────────────────── */
    var store = null;
    try { store = JSON.parse(localStorage.getItem(STU) || 'null'); } catch (e) {}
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

    /* 서버 학생 객체의 필드를 그대로 반영 (conquest 는 아래에서 합집합) */
    for (var k in mine) {
      if (!Object.prototype.hasOwnProperty.call(mine, k)) continue;
      if (k === 'conquest') continue;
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
    if (!store || String(store.selected || '') !== myId) writeStore = true;

    if (writeStore) {
      try {
        localStorage.setItem(STU, JSON.stringify({
          app: 'GNS 수학 교육과정 3D 보드게임 여정 맵 · 학생 진도 백업',
          version: 4, students: [target], selected: myId
        }));
        changed = true;
      } catch (e) {}
    }
    try {
      if (String(localStorage.getItem(ACTIVE) || '') !== myId) {
        localStorage.setItem(ACTIVE, myId); changed = true;
      }
    } catch (e) {}

    /* ── 2. 시험 기록 : 내 기록만 남긴다 ───────────────────────────────── */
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
    try { curEx = JSON.parse(localStorage.getItem(EXAM) || 'null'); } catch (e) {}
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
      } catch (e) {}
    }

    if (changed) {
      var cnt = parseInt(sessionStorage.getItem('gnsPrepN') || '0', 10) || 0;
      if (cnt < 2) {
        try { sessionStorage.setItem('gnsPrepN', String(cnt + 1)); } catch (e) {}
        return 'reload';
      }
      return 'changed';
    }
    return 'ok';
  } catch (e) {
    return 'err';
  }
})();
