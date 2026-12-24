/* =====================================================================
   GNS 웹/PWA 학생 로그인 세션 도우미  (student-login.html · gns-nav.js 공용)
   ---------------------------------------------------------------------
   · 안드로이드 학생 앱(Prefs + CloudClient + inject.js)과 같은 서버 함수만 쓴다:
       gns_student_login(p_name, p_pin, p_grade) → 세션 토큰
       gns_student_pull(p_token)                 → 내 학생 1명 + 내 시험 기록만
       gns_student_logout(p_token)               → 세션 삭제
   · 서버 주소와 키는 앱이 쓰는 것과 같은 **공개(publishable/anon) 키**뿐이다.
     (service_role 등 민감한 키는 절대 넣지 않는다.)
   · 로그인에 성공하면 안드로이드 앱의 inject.js 와 똑같이
     localStorage(gns-students-v1 · gns-exams-v1 · gns-active-student-v1)를
     '내 학생 1명 + 내 기록'으로 맞춰, world.html · my-report.html · math-3d.html ·
     coin-shop.html 이 그대로 내 데이터를 읽게 한다.
   · 세션 토큰은 gns-web-session-v1 에만 보관한다. (4자리 PIN 은 저장하지 않는다)
   ===================================================================== */
(function () {
  'use strict';
  if (window.GNS_WEB_SESSION) return;

  var SB_URL = 'https://qwxeaswadydjelnhnfyp.supabase.co';
  var SB_KEY = 'sb_publishable_NwbrndVteMGBKVSBEWslUA_nvbDl0sX';

  var SESSION_KEY = 'gns-web-session-v1';
  var STU_KEY = 'gns-students-v1';
  var EXAM_KEY = 'gns-exams-v1';
  var ACTIVE_KEY = 'gns-active-student-v1';
  var EXAM_LAST_KEY = 'gns-exam-last-student-v1';
  var WKEY = 'gns_shared_by_student_v1';
  var WMIRROR = 'gns_shared_v1';
  var COIN_KEY = 'gns-coins-v1';

  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } }
  function lsDel(k) { try { localStorage.removeItem(k); } catch (e) { } }
  function readJSON(k) { try { return JSON.parse(lsGet(k) || 'null'); } catch (e) { return null; } }

  /* ------------------------------------------------------------ 세션 */

  function getSession() {
    var s = readJSON(SESSION_KEY);
    if (!s || !s.token || !s.sid) return null;
    if (s.expiresAt && +s.expiresAt <= Date.now()) return null;
    return s;
  }

  function expiryMs(res) {
    var now = Date.now();
    var sec = (res && res.expiresIn != null) ? Number(res.expiresIn) : NaN;
    if (isFinite(sec) && sec > 0) return now + Math.max(60, sec) * 1000;
    if (res && res.expiresAt) {
      var t = Date.parse(res.expiresAt);
      if (isFinite(t) && t > now) return t;
    }
    return now + 30 * 24 * 3600 * 1000;
  }

  function saveSession(sess) {
    return lsSet(SESSION_KEY, JSON.stringify(sess));
  }

  /* ------------------------------------------------------------ Supabase RPC */

  function rpc(fn, args) {
    if (typeof fetch !== 'function') {
      return Promise.reject(new Error('이 브라우저에서는 로그인을 할 수 없어요. 브라우저를 새로 열어 주세요.'));
    }
    var ctrl = null, timer = null;
    try {
      ctrl = new AbortController();
      timer = setTimeout(function () { try { ctrl.abort(); } catch (e) { } }, 16000);
    } catch (e) { ctrl = null; }

    var opt = {
      method: 'POST',
      headers: {
        'apikey': SB_KEY,
        'Authorization': 'Bearer ' + SB_KEY,
        'Content-Type': 'application/json; charset=utf-8',
        'Accept': 'application/json'
      },
      body: JSON.stringify(args || {}),
      cache: 'no-store'
    };
    if (ctrl) opt.signal = ctrl.signal;

    return fetch(SB_URL + '/rest/v1/rpc/' + encodeURIComponent(fn), opt).then(function (r) {
      if (r.status === 404) throw new Error('서버 로그인 기능이 아직 준비되지 않았어요. 학원에 문의해 주세요. (HTTP 404)');
      if (r.status === 401 || r.status === 403) throw new Error('서버 연결 키가 맞지 않아요. (HTTP ' + r.status + ')');
      return r.text().then(function (t) {
        var text = (t || '').trim();
        var data = null;
        if (text) { try { data = JSON.parse(text); } catch (e) { data = null; } }
        if (r.status >= 400) {
          var m = (data && data.message) ? String(data.message) : text;
          if (m && m.length > 120) m = m.slice(0, 120) + '…';
          throw new Error('서버 오류 (HTTP ' + r.status + ')' + (m ? ' · ' + m : ''));
        }
        if (!data) throw new Error('서버 응답을 읽지 못했어요.');
        if (Object.prototype.toString.call(data) === '[object Array]') data = data[0] || {};
        return data;
      });
    }).then(function (v) {
      if (timer) clearTimeout(timer);
      return v;
    }, function (e) {
      if (timer) clearTimeout(timer);
      if (e && e.name === 'AbortError') throw new Error('서버 응답이 늦어요. 잠시 후 다시 해 주세요.');
      if (e && e.message) throw e;
      throw new Error('인터넷 연결을 확인해 주세요.');
    });
  }

  /* ------------------------------------------------------------ 내 데이터만 로컬에 맞추기 (inject.js 와 같은 규칙) */

  function applyStudentData(pull, sess) {
    if (!pull || !pull.ok || !pull.student || !pull.student.id) {
      throw new Error((pull && pull.message) || '내 데이터를 받아오지 못했어요.');
    }
    var myId = String(sess.sid || '').trim();
    var mine = pull.student;
    if (String(mine.id) !== myId) {
      throw new Error('학생 정보가 로그인 정보와 맞지 않아요. 다시 로그인해 주세요.');
    }
    var myName = String(mine.name || sess.name || '');

    /* 1) 학생 저장소 — 내 학생 1명만 남긴다 (다른 학생 기록이 이 기기에 남지 않게) */
    var store = readJSON(STU_KEY);
    var stuList = (store && Object.prototype.toString.call(store.students) === '[object Array]') ? store.students : [];
    var curMine = null;
    for (var i = 0; i < stuList.length; i++) {
      var s = stuList[i];
      if (s && s.id && String(s.id) === myId) { curMine = s; break; }
    }
    var target = curMine || {};
    for (var k in mine) {
      if (!Object.prototype.hasOwnProperty.call(mine, k)) continue;
      if (k === 'conquest' || k === 'avatar') continue;
      target[k] = mine[k];
    }
    /* 진도 깃발 — 이 기기에 있던 것 + 서버 것 (켜기만 하고 끄지 않는다) */
    var cqFrom = (mine.conquest && typeof mine.conquest === 'object') ? mine.conquest : {};
    var cqTo = (target.conquest && typeof target.conquest === 'object') ? target.conquest : (target.conquest = {});
    for (var u in cqFrom) {
      if (!Object.prototype.hasOwnProperty.call(cqFrom, u)) continue;
      var dst = cqTo[u] || (cqTo[u] = {});
      var src = cqFrom[u] || {};
      for (var stg in src) {
        if (!Object.prototype.hasOwnProperty.call(src, stg)) continue;
        if (src[stg] && !dst[stg]) dst[stg] = true;
      }
    }
    /* 원장님이 취소한 통과(cqOff)는 이 기기에 남아 있던 것도 지운다 */
    var off = (target.cqOff && typeof target.cqOff === 'object') ? target.cqOff : {};
    Object.keys(off).forEach(function (k) {
      var p = k.split('|');
      if (+off[k] > 0 && cqTo[p[0]] && !(cqFrom[p[0]] || {})[p[1]]) { delete cqTo[p[0]][p[1]]; if (!Object.keys(cqTo[p[0]]).length) delete cqTo[p[0]]; }
    });
    /* 내 캐릭터 — 이 기기에서 꾸민 옷장(cos 포함)을 지우지 않는다. 없을 때만 서버 값 */
    if (mine.avatar && typeof mine.avatar === 'object') {
      if (!target.avatar || typeof target.avatar !== 'object') target.avatar = mine.avatar;
    }

    var ok1 = lsSet(STU_KEY, JSON.stringify({
      app: 'GNS 수학 교육과정 3D 보드게임 여정 맵 · 학생 진도 백업',
      version: 4,
      students: [target],
      selected: myId
    }));
    var ok2 = lsSet(ACTIVE_KEY, myId);
    lsSet(EXAM_LAST_KEY, myId);
    if (!ok1 || !ok2) throw new Error('이 브라우저에 저장할 수 없어요. 시크릿 모드를 끄거나 저장 공간을 비워 주세요.');

    /* 2) 시험 기록 — 내 것만 */
    var recs = [];
    var cr = (pull.records && Object.prototype.toString.call(pull.records) === '[object Array]') ? pull.records : [];
    for (var r = 0; r < cr.length; r++) {
      var rec = cr[r];
      if (!rec || rec.demo) continue;
      var rid = rec.studentId != null ? String(rec.studentId) : '';
      if (rid && rid !== myId) continue;
      if (!rid && rec.name && myName && String(rec.name) !== myName) continue;
      recs.push(rec);
    }
    lsSet(EXAM_KEY, JSON.stringify({ version: 1, records: recs }));

    /* 3) 원장(체험) 로그인 — 안드로이드 앱처럼 체험용 코인 지갑(10만)을 이 기기에만 채운다 */
    if (myId === 'principal') {
      try {
        var box = readJSON(WKEY);
        var wDirty = false;
        if (!box || typeof box !== 'object' || Object.prototype.toString.call(box) === '[object Array]') { box = { v: 1, byStudent: {} }; wDirty = true; }
        if (!box.byStudent || typeof box.byStudent !== 'object' || Object.prototype.toString.call(box.byStudent) === '[object Array]') { box.byStudent = {}; wDirty = true; }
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
          lsSet(WKEY, JSON.stringify(box));
          var mir = box.byStudent.principal;
          lsSet(WMIRROR, JSON.stringify(Object.assign({}, mir, {
            v: 1, at: new Date().toISOString(), updated: Date.now(),
            source: 'gns-wallet · 학생별 지갑', mirrorOf: 'principal',
            student: { id: 'principal', name: myName, grade: String(mine.grade || '전체') }
          })));
        }
      } catch (e) { }
    }
    return true;
  }

  /* ------------------------------------------------------------ 로그인 · 로그아웃 */

  function login(name, pin, grade) {
    return rpc('gns_student_login', {
      p_name: name == null ? '' : String(name).trim(),
      p_pin: pin == null ? '' : String(pin).trim(),
      p_grade: (grade == null || String(grade).trim() === '') ? null : String(grade).trim()
    }).then(function (res) {
      if (!res || !res.ok) return res || { ok: false, error: 'UNKNOWN', message: '로그인하지 못했어요. 잠시 후 다시 해 주세요.' };
      var sess = {
        v: 1,
        token: String(res.token || ''),
        sid: String(res.sid || ''),
        name: String(res.name || ''),
        grade: String(res.grade || ''),
        principal: !!(res.principal || res.sid === 'principal'),
        expiresAt: expiryMs(res),
        savedAt: Date.now()
      };
      if (!sess.token || !sess.sid) throw new Error('로그인 응답이 올바르지 않아요. 다시 시도해 주세요.');
      /* 다른 학생이 로그인하는 경우에만 이전 학생의 지갑을 치운다. 같은 학생이면 이 기기의 진도·코인을 남겨 둔 채 합친다. */
      var prev = getSession();
      if (prev && prev.sid && String(prev.sid) !== sess.sid) { lsDel(WKEY); lsDel(WMIRROR); lsDel(COIN_KEY); }
      if (!saveSession(sess)) throw new Error('이 브라우저에 로그인 정보를 저장할 수 없어요. 시크릿 모드를 끄고 다시 열어 주세요.');
      return rpc('gns_student_pull', { p_token: sess.token }).then(function (pull) {
        if (!pull || !pull.ok) {
          lsDel(SESSION_KEY);
          throw new Error((pull && pull.message) || '내 데이터를 받아오지 못했어요.');
        }
        try {
          applyStudentData(pull, sess);
          try { lsSet('gns-web-session-hash-v1', pullHash(pull)); } catch (e2) { }
          try { lsSet('gns-web-pass-seen-v1', JSON.stringify((pull.records || []).map(function (r) { return String(r.id || [r.unit, r.stage, r.at].join('|')); }).slice(-500))); } catch (e3) { }
        } catch (e) {
          lsDel(SESSION_KEY);
          throw e;
        }
        return { ok: true, session: sess, pull: pull };
      }, function (err) {
        lsDel(SESSION_KEY);
        throw err;
      });
    });
  }

  function clearLocalData() {
    [SESSION_KEY, STU_KEY, EXAM_KEY, ACTIVE_KEY, EXAM_LAST_KEY, WKEY, WMIRROR, COIN_KEY, 'gns-web-session-hash-v1', 'gns-web-session-pulled-v1', 'gns-web-pass-seen-v1', 'gns-web-pass-new-v1'].forEach(lsDel);
  }

  function logout() {
    var s = getSession();
    var token = s && s.token;
    clearLocalData();   /* 이 기기의 내 데이터는 먼저 바로 지운다 */
    if (!token) return Promise.resolve(true);
    var sent = rpc('gns_student_logout', { p_token: token }).then(function () { return true; }, function () { return true; });
    /* 서버 응답이 늦어도 화면이 멈추지 않게 1.5초만 기다린다 (요청은 이미 나감) */
    return Promise.race([sent, new Promise(function (res) { setTimeout(function () { res(true); }, 1500); })]);
  }

  /* ------------------------------------------------------------ 자동 새로고침 (2026-12-21)
     예전엔 로그인할 때 한 번만 내 데이터를 받아서, 아이폰(웹·홈 화면 앱)에서는 그 뒤 학원에서
     통과한 결과가 다시 로그인할 때까지 안 보였다. 이제 화면을 열 때·다시 볼 때·보는 동안 2분마다
     서버에서 다시 받아, 바뀐 것이 있으면 화면을 새로 그린다(페이지 새로고침). */
  var REFRESH_KEY = 'gns-web-session-pulled-v1';
  var refreshing = false;
  var HASH_KEY = 'gns-web-session-hash-v1';
  /* 서버가 준 내용만 비교한다 (화면이 로컬에 쓰는 값 때문에 계속 새로고침되지 않게) */
  function pullHash(pull) {
    var t = JSON.stringify({ s: pull.student || null, r: pull.records || null });
    var h = 0; for (var i = 0; i < t.length; i++) { h = (h * 31 + t.charCodeAt(i)) | 0; }
    return t.length + ':' + h;
  }
  function refresh(force) {
    var sess = getSession();
    if (!sess || refreshing) return Promise.resolve(false);
    if (/(?:^|[?&])guest=1(?:&|$)/.test(location.search || '')) return Promise.resolve(false);
    var last = +(lsGet(REFRESH_KEY) || 0);
    if (!force && Date.now() - last < 30000) return Promise.resolve(false);
    refreshing = true;
    lsSet(REFRESH_KEY, String(Date.now()));
    return rpc('gns_student_pull', { p_token: sess.token }).then(function (pull) {
      refreshing = false;
      if (!pull || !pull.ok) {
        /* 세션이 끝났으면(다른 기기 로그인·만료) 로그인 화면으로 */
        if (pull && /세션|token|로그인/i.test(String(pull.message || ''))) { lsDel(SESSION_KEY); }
        return false;
      }
      var hash = pullHash(pull), prevHash = lsGet(HASH_KEY);
      var changed = hash !== prevHash;   /* 처음(예전 로그인 기기)도 한 번은 새로 받아 다시 그린다 */
      lsSet(HASH_KEY, hash);
      if (changed) {
        var buildUnit = '';
        /* 🎉 새로 통과한 시험 찾기 — 처음 받는 기기(prevHash 없음)는 지난 기록까지 축하하지 않는다 */
        try {
          var seen = readJSON('gns-web-pass-seen-v1') || null;
          var recs = Object.prototype.toString.call(pull.records) === '[object Array]' ? pull.records : [];
          var ids = recs.map(function (r) { return String(r.id || [r.unit, r.stage, r.at].join('|')); });
          var today = new Date(); today.setHours(0, 0, 0, 0);
          var fresh = seen ? recs.filter(function (r, i) { return seen.indexOf(ids[i]) < 0 && r.pass; })
                           : recs.filter(function (r) { return r.pass && +r.at >= today.getTime(); });   /* 처음이면 오늘 통과한 것만 */
          {
            if (fresh.length) lsSet('gns-web-pass-new-v1', JSON.stringify(fresh.slice(-5).map(function (r) { return { unit: r.unit, stage: r.stage, score: r.score }; })));
            if (fresh.length) buildUnit = String(fresh[fresh.length - 1].unit || '');
          }
          lsSet('gns-web-pass-seen-v1', JSON.stringify(ids.slice(-500)));
        } catch (e) { }
        applyStudentData(pull, sess);
      }
      if (changed) {
        try { window.dispatchEvent(new CustomEvent('gns-student-data-updated')); } catch (e) { }
        /* 화면들이 처음 열 때 한 번 읽으니, 바뀌었으면 다시 연다 — 입력 중이면 건너뛴다 */
        var ae = document.activeElement;
        var typing = ae && /^(INPUT|TEXTAREA|SELECT)$/.test(ae.tagName);
        if (!typing && !window.GNS_NO_AUTO_RELOAD) setTimeout(function () {
          /* 🏛️ 새로 통과했으면 어제 만든 3D 건설 연출(math-3d.html?build=)로 — 3D 화면이면 다시 열기만 해도 못 본 장면을 틀어 준다 */
          if (buildUnit && !/math-3d/.test(location.pathname || '')) location.href = 'math-3d.html?build=' + encodeURIComponent(buildUnit);
          else location.reload();
        }, 150);
      }
      return changed;
    }, function () { refreshing = false; return false; });
  }
  if (typeof document !== 'undefined' && !/student-login/.test(location.pathname || '')) {
    setTimeout(function () { refresh(false); }, 600);
    document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') refresh(false); });
    window.addEventListener('pageshow', function (ev) { if (ev.persisted) refresh(true); });
    setInterval(function () { if (document.visibilityState === 'visible') refresh(false); }, 120000);
  }

  /* 🎉 통과 축하 메시지 — 자동 새로고침으로 새 통과가 들어오면 화면 위에 띄운다 (안드로이드 앱의 통과 알림 대신) */
  var STAGE_KO = { concept: '개념', calc: '계산력', app: '응용', chal: '도전' };
  function unitNameOf(id) {
    try { var G = window.GNS; if (G && G.UNITS) { for (var i = 0; i < G.UNITS.length; i++) if (G.UNITS[i][0] === id) return G.UNITS[i][1]; } } catch (e) { }
    try { var U = window.__GNS_UNITS__; if (U) for (var j = 0; j < U.length; j++) if (U[j].id === id) return U[j].name; } catch (e) { }
    return id;
  }
  /* 📱 학생 앱 — 지난번에 본 뒤로 새로 통과한 단계가 있으면 앱을 열었을 때 한 번 축하한다(2026-12-23). 처음 여는 기기는 지난 기록까지 축하하지 않는다 */
  function appPassNews() {
    if (!/GNSStudent\//.test(navigator.userAgent || '') || /GNSGuest/.test(navigator.userAgent || '')) return;
    try {
      var doc = readJSON('gns-students-v1') || {}, l = doc.students || [], me = null, i;
      for (i = 0; i < l.length; i++) if (String(l[i].id) === String(doc.selected)) me = l[i];
      me = me || (l.length === 1 ? l[0] : null); if (!me || me.demo) return;
      var now = [], cq = me.conquest || {};
      Object.keys(cq).forEach(function (u) { ['concept', 'calc', 'app', 'chal'].forEach(function (k) { if (cq[u] && cq[u][k]) now.push(u + '|' + k); }); });
      var box = readJSON('gns-app-pass-seen-v1'), seen = box && box.id === String(me.id) ? box.p : null;
      lsSet('gns-app-pass-seen-v1', JSON.stringify({ id: String(me.id), p: now }));
      if (!seen) return;
      var fresh = now.filter(function (x) { return seen.indexOf(x) < 0; });
      if (fresh.length) lsSet('gns-web-pass-new-v1', JSON.stringify((readJSON('gns-web-pass-new-v1') || []).concat(fresh.map(function (x) { return { unit: x.split('|')[0], stage: x.split('|')[1] }; }))));
    } catch (e) { }
  }
  /* 학년·수능 범위·전체를 끝낸 순간이면 한 줄 더 */
  function bigNews(list) {
    try {
      var g = window.__gnsProgUnits && window.__gnsProgUnits(); if (!g) return '';
      var m = window.GNS_PROG.milestone(g.us, list.map(function (r) { return r.unit; }), g.grade);
      return m ? '<div style="margin-top:6px;font-size:17px;font-weight:900">' + m + '</div>' : '';
    } catch (e) { return ''; }
  }
  /* 🔊 새로 통과했으면 "통과!" 하고 말해 준다 — 같은 통과는 한 번만. 소리가 막힌 브라우저에서는 화면을 처음 누를 때 나온다 (2026-12-24) */
  function passVoice(list) {
    try {
      var sig = JSON.stringify(list); if (lsGet('gns-pass-voiced-v1') === sig) return;
      var a = new Audio('assets/pass-voice.mp3'), ok = function () { lsSet('gns-pass-voiced-v1', sig); };
      var p = a.play(); if (!p || !p.then) { ok(); return; }
      p.then(ok, function () {
        var go = function () { document.removeEventListener('pointerdown', go, true); a.play().then(ok, function () { }); };
        document.addEventListener('pointerdown', go, true);
      });
    } catch (e) { }
  }
  function showPassNews() {
    appPassNews();
    var fresh = readJSON('gns-web-pass-new-v1'); if (fresh && fresh.length) passVoice(fresh);
    if (/math-3d/.test(location.pathname || '')) return;   /* 3D 는 건물이 올라가는 장면이 축하를 대신한다 — 메시지는 다음 화면에서 */
    var list = readJSON('gns-web-pass-new-v1');
    if (!list || !list.length) return;
    /* 앱이 켜지자마자 스스로 새로고침해도 사라지지 않게 — 2초쯤 보였거나 눌러 닫았을 때 비로소 '본 것'으로 친다 */
    var seenT = setTimeout(function () { lsDel('gns-web-pass-new-v1'); }, 2000), more = Math.max(0, list.length - 5); list = list.slice(-5);
    var box = document.createElement('div');
    box.setAttribute('role', 'status');
    box.style.cssText = 'position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom,0px) + 18px);transform:translateX(-50%);z-index:99999;width:min(420px,92vw);' +
      'background:linear-gradient(135deg,#1F7A5C,#34A6A7);color:#fff;border-radius:16px;padding:14px 16px;box-shadow:0 12px 34px rgba(0,0,0,.4);' +
      'font:700 15px/1.5 system-ui,-apple-system,"Apple SD Gothic Neo",sans-serif;text-align:center;cursor:pointer';
    box.innerHTML = '<div style="font-size:30px;margin-bottom:4px">🎉</div>' + list.map(function (r) {
      return '<div><b>' + String(unitNameOf(r.unit)).replace(/[<>&]/g, '') + '</b> ' + (STAGE_KO[r.stage] || '') + ' 통과!' + (r.score != null ? ' <span style="opacity:.85">(' + Math.round(+r.score) + '점)</span>' : '') + '</div>';
    }).join('') + bigNews(list) + (more ? '<div>그 밖에 ' + more + '개 단계 통과!</div>' : '') + '<div style="font-size:11.5px;opacity:.8;margin-top:6px">눌러서 닫기</div>';
    box.onclick = function () { clearTimeout(seenT); lsDel('gns-web-pass-new-v1'); box.remove(); };
    (document.body || document.documentElement).appendChild(box);
    setTimeout(function () { if (box.parentNode) box.remove(); }, 7000);
  }
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(showPassNews, 400); });
    else setTimeout(showPassNews, 400);
  }

  window.GNS_WEB_SESSION = {
    refresh: refresh,
    SB_URL: SB_URL,
    SB_KEY: SB_KEY,
    SESSION_KEY: SESSION_KEY,
    getSession: getSession,
    saveSession: saveSession,
    clearLocalData: clearLocalData,
    applyStudentData: applyStudentData,
    rpc: rpc,
    login: login,
    logout: logout
  };
})();
