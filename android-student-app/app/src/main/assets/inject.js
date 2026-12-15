/* ============================================================================
   GNS 진도표 — 학생 폰 앱이 world.html 안에 심는 스크립트
   ----------------------------------------------------------------------------
   · window.GnsApp  : 페이지가 앱에게 말을 거는 창구
        GnsApp.notifyPass(제목, 내용)   → 폰 알림 띄우기
        GnsApp.openSettings()           → 앱 설정 열기
        GnsApp.syncNow()                → 지금 학원 기록 확인
   · 앱이 마지막으로 받아 둔 학원 기록(GnsNative.getCloud)을 페이지 저장소에
     **더하기만** 한다 (합집합). 학생 폰은 학원 기록을 덮어쓰지 않는다.
   · '내 학생'을 고른 뒤에는 그 학생의 진도표가 바로 보이게 selected 를 맞춘다.
   마지막에 'reload' 를 돌려주면 앱이 페이지를 한 번 새로 고친다.
   ========================================================================== */
(function () {
  try {
    if (!window.GnsApp) {
      window.GnsApp = {
        version: '1.0.0',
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

    var A = {};
    try { A = JSON.parse(window.GnsNative.getConfig() || '{}') || {}; } catch (e) {}

    var row = null;
    try { row = JSON.parse(window.GnsNative.getCloud() || 'null'); } catch (e) {}

    var changed = false;
    var STU = 'gns-students-v1', EXAM = 'gns-exams-v1', ACTIVE = 'gns-active-student-v1';

    /* ── 1. 학생 명부 : 없으면 더하고, 있으면 진도(합집합)만 합친다 ───────── */
    var store = null;
    try { store = JSON.parse(localStorage.getItem(STU) || 'null'); } catch (e) {}
    if (!store || !store.students || !store.students.length) {
      store = store || {};
      store.students = [];
    }

    try {
      var cs = (row && row.students && row.students.students) || [];
      var byId = {};
      for (var i = 0; i < store.students.length; i++) {
        var s = store.students[i];
        if (s && s.id) byId[String(s.id)] = s;
      }
      for (var n = 0; n < cs.length; n++) {
        var c = cs[n];
        if (!c || !c.id) continue;
        var id = String(c.id);
        var mine = byId[id];
        if (!mine) { store.students.push(c); byId[id] = c; changed = true; continue; }

        /* 진도 깃발 — 있는 것만 켠다 (끄지 않는다) */
        var cq = c.conquest || {};
        for (var u in cq) {
          if (!Object.prototype.hasOwnProperty.call(cq, u)) continue;
          var dst = mine.conquest && typeof mine.conquest === 'object' ? mine.conquest : (mine.conquest = {});
          var to = dst[u] || (dst[u] = {});
          var from = cq[u] || {};
          for (var k in from) {
            if (!Object.prototype.hasOwnProperty.call(from, k)) continue;
            if (from[k] && !to[k]) { to[k] = true; changed = true; }
          }
        }

        /* 단원 상태 */
        if (c.statuses && typeof c.statuses === 'object') {
          var ms = mine.statuses && typeof mine.statuses === 'object' ? mine.statuses : (mine.statuses = {});
          for (var u2 in c.statuses) {
            if (!Object.prototype.hasOwnProperty.call(c.statuses, u2)) continue;
            if (c.statuses[u2] && !ms[u2]) { ms[u2] = c.statuses[u2]; changed = true; }
          }
        }

        /* 전투 기록 — 큰 값만 (작은 값으로 되돌리지 않는다) */
        if (c.combat && typeof c.combat === 'object') {
          var mc = mine.combat && typeof mine.combat === 'object' ? mine.combat : (mine.combat = {});
          var keys = ['atk', 'def', 'wins', 'losses', 'coinGained', 'coinSpent'];
          for (var q = 0; q < keys.length; q++) {
            var kk = keys[q];
            var b2 = +c.combat[kk] || 0;
            if (b2 > (+mc[kk] || 0)) { mc[kk] = b2; changed = true; }
          }
          if (c.combat.pet && typeof c.combat.pet === 'object') {
            var mp = mc.pet && typeof mc.pet === 'object' ? mc.pet : (mc.pet = { stage: 0, xp: 0, fed: 0, name: '' });
            if ((+c.combat.pet.xp || 0) > (+mp.xp || 0)) { mp.xp = +c.combat.pet.xp; changed = true; }
            if ((+c.combat.pet.stage || 0) > (+mp.stage || 0)) { mp.stage = +c.combat.pet.stage; changed = true; }
            if (c.combat.pet.species && !mp.species) { mp.species = c.combat.pet.species; changed = true; }
          }
        }
      }
    } catch (e) {}

    /* 내 학생 맞추기 */
    var sel = '';
    try {
      if (A.sid) {
        var has = false;
        for (var a = 0; a < store.students.length; a++) {
          if (String(store.students[a].id) === String(A.sid)) has = true;
        }
        if (has && String(store.selected || '') !== String(A.sid)) {
          store.selected = String(A.sid);
          changed = true;
        }
        if (has) sel = String(A.sid);
      }
      if (!sel && store.selected) sel = String(store.selected);
    } catch (e) {}

    if (changed || sel) {
      try { localStorage.setItem(STU, JSON.stringify(store)); } catch (e) {}
    }
    if (sel) {
      try { localStorage.setItem(ACTIVE, sel); } catch (e) {}
    }

    /* ── 2. 시험 기록 : id 기준으로 없는 것만 더한다 ───────────────────── */
    try {
      var cr = (row && row.exams && row.exams.records) || [];
      if (cr.length) {
        var ex = null;
        try { ex = JSON.parse(localStorage.getItem(EXAM) || 'null'); } catch (e) {}
        if (!ex || !ex.records || !ex.records.length) { ex = ex || { version: 1 }; ex.records = ex.records || []; }
        var seen = {};
        for (var r = 0; r < ex.records.length; r++) {
          if (ex.records[r] && ex.records[r].id) seen[String(ex.records[r].id)] = 1;
        }
        var added = 0;
        for (var j = 0; j < cr.length; j++) {
          var rec = cr[j];
          if (!rec || !rec.id || seen[String(rec.id)]) continue;
          if (rec.demo) continue;
          ex.records.push(rec);
          seen[String(rec.id)] = 1;
          added++;
        }
        if (added) {
          ex.records.sort(function (x, y) { return (+x.at || 0) - (+y.at || 0); });
          if (ex.records.length > 1500) ex.records = ex.records.slice(-1500);
          try { localStorage.setItem(EXAM, JSON.stringify(ex)); } catch (e) {}
          changed = true;
        }
      }
    } catch (e) {}

    /* 페이지 쪽에 이미 들어 있는 연결 정보·학생을 앱에 보고한다 */
    try {
      var pc = null;
      try { pc = JSON.parse(localStorage.getItem('gns-cloud-v1') || 'null'); } catch (e) {}
      var sn = '';
      for (var m = 0; m < store.students.length; m++) {
        if (String(store.students[m].id) === String(sel)) sn = String(store.students[m].name || '');
      }
      window.GnsNative.report(
        (pc && pc.url) ? pc.url : (A.url || ''),
        (pc && pc.key) ? pc.key : '',
        sel, sn);
    } catch (e) {}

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
