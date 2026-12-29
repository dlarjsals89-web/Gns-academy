/* 🏆 ④ 도전 시험 — 여러 화면이 함께 쓰는 규칙 (2026-12-24)
   · 새 형식(6문항 · 단원마다 5회) 시험지가 서버에 올라간 단원 목록 · 학년 제한 · 최고 점수 · 동상 색 · 랭킹
   · 단원을 새로 올리면 NEW 목록에 더한다. */
(function () {
  'use strict';
  var NEW = {
   c1: "cont diff diffapp incdec indef int intapp limit tan",
   c2: "diff diffapp expdiff int intapp intfn seq series trigdiff",
   e34: "add angle circle frac graph meas move mul num plane polygon rule tri",
   e56: "area avg carea cong cube cuboid decdiv decmul div est fracadd fracdiv fracmul fracop line mixed pattern prism prob prop ratio round vol",
   g: "conic coord dot ellipse hyper parab space veceq vector",
   h1: "complex eqineq factor matrix perm poly quadeq quadfn rem",
   h2: "circle func irrfn line move plane prop ratfn set",
   m1: "basic construct coord expr int lineq lineq-app planefig prime prop solid stat",
   m2: "case ineq linfn linfn-eq poly prob pyth quad rat sim sys trig",
   m3: "circle factor quadeq quadfn sin sqrt stat",
   p: "binom comb cond dist est indep normal perm prob",
   s: "exp expfn induct seq seqsum trig trigapp trigfn"
  };
  var E6 = /^e56-(fracdiv|decdiv|prism|carea|round|cube|vol|ratio|prop|line)$/;
  var TIER = { e34: 'e4', m1: 'm1', m2: 'm2', m3: 'm3', h1: 'ch1', h2: 'ch2', s: 'alg', c1: 'cal', p: 'prob', c2: 'adv', g: 'adv' };
  /* 학년 높이 — 고1(공통수학1·2)은 한 칸, 고2·3 선택 과목은 한 칸으로 본다 */
  var LV = { e4: 1, e5: 2, e6: 3, m1: 4, m2: 5, m3: 6, ch1: 7, ch2: 7, alg: 8, cal: 8, prob: 8, adv: 8 };
  var OLD = /^(s-|c2-diffapp$|c2-intapp$)/;   /* 예전 10문항 도전(1~20회)이 있는 단원 — 새 형식은 21~25회 */
  var set = {}; Object.keys(NEW).forEach(function (p) { NEW[p].split(' ').forEach(function (n) { set[p + '-' + n] = 1; }); });
  function has(id) { id = String(id || ''); return !!set[id] || OLD.test(id); }
  function tierOf(id) { id = String(id || ''); var p = id.split('-')[0]; return p === 'e56' ? (E6.test(id) ? 'e6' : 'e5') : (TIER[p] || ''); }
  /* 자기 학년과 위 학년만 도전할 수 있다(아래 학년 단원은 막는다 — 원장님 2026-12-24) */
  function open(grade, id) { var a = LV[grade], b = LV[tierOf(id)]; return !a || !b || b >= a; }
  /* 고를 수 있는 회차 — 새 묶음 */
  function vers(id) { if (!set[id]) return OLD.test(id) ? [1, 20] : [0, 0]; return OLD.test(id) ? [21, 25] : [1, 5]; }
  /* 동상 색 — 40점 동 · 60점 은 · 80점 금 · 100점 금 + 빛 받침대 (40점 아래는 동상 없음) */
  function medal(sc) { return sc >= 100 ? 'light' : sc >= 80 ? 'gold' : sc >= 60 ? 'silver' : sc >= 40 ? 'bronze' : ''; }
  var MEDAL_KO = { light: '빛나는 황금', gold: '황금', silver: '은빛', bronze: '구릿빛' };
  /* 시험장에서 채점한 도전 최고 점수 (없으면 -1) */
  function best(st, id) {
    var b = -1; if (!st) return b;
    (Array.isArray(st.exams) ? st.exams : []).forEach(function (e) { if (e && e.unit === id && e.stage === 'chal' && !e.void && !e.taught && +e.score > b) b = Math.round(+e.score); });
    var h = (st.hist || {})[id + '|chal']; if (h && Array.isArray(h.a)) h.a.forEach(function (q) { if (q && !q[4] && +q[0] > b) b = Math.round(+q[0]); });
    return b;
  }
  /* 시험 기록 → 랭킹 (서버 gns_chal_rank 와 같은 규칙: 같은 점수면 먼저 받은 사람이 위, 1등이었던 시간은 이어서 더한다) */
  function rank(records, students, id, meId, now) {
    var nm = {}; (students || []).forEach(function (s) { if (s && !s.demo) nm[String(s.id)] = s; });
    var rs = (records || []).filter(function (r) { return r && r.unit === id && r.stage === 'chal' && !r.demo && !r.void && !r.taught && +r.score > 0 && nm[String(r.studentId)]; }).sort(function (a, b) { return (+a.at - +b.at) || (String(a.id) < String(b.id) ? -1 : 1); });
    var top = null, bs = 0, since = 0, hold = {}, m = {};
    rs.forEach(function (r) {
      var s = String(r.studentId), sc = +r.score, at = +r.at || 0;
      if (sc > bs) { if (top !== s) { if (top) hold[top] = (hold[top] || 0) + at - since; top = s; since = at; } bs = sc; }
      if (!m[s] || sc > m[s].s) m[s] = { s: sc, at: at };
    });
    var rows = Object.keys(m).map(function (s) { return { s: m[s].s, at: m[s].at, n: nm[s].name || '', g: nm[s].grade || '', me: s === String(meId || ''), h: hold[s] || 0 }; })
      .sort(function (a, b) { return b.s - a.s || a.at - b.at; });
    rows.forEach(function (r, i) { r.r = i + 1; });
    return { ok: true, unit: id, now: now || Date.now(), since: since, rows: rows.filter(function (r) { return r.r <= 10 || r.me; }) };
  }
  function dur(ms) {
    var m = Math.max(0, Math.floor(ms / 60000)), d = Math.floor(m / 1440), h = Math.floor(m % 1440 / 60);
    return d ? d + '일 ' + h + '시간' : h ? h + '시간 ' + (m % 60) + '분' : m + '분';
  }
  /* 로그인한 학생의 출입표(토큰) — 안드로이드 앱 또는 웹 로그인 */
  function token() {
    try { if (window.GnsNative && window.GnsNative.getToken) { var t = window.GnsNative.getToken(); if (t) return String(t); } } catch (e) { }
    try { var s = JSON.parse(localStorage.getItem('gns-web-session-v1') || 'null'); if (s && s.token && !(+s.expiresAt && +s.expiresAt <= Date.now())) return String(s.token); } catch (e) { }
    return '';
  }
  function fetchRank(id) {
    var tk = token(); if (!tk) return Promise.resolve(null);
    var K = 'sb_publishable_NwbrndVteMGBKVSBEWslUA_nvbDl0sX', ac = window.AbortController ? new AbortController() : null, tm = setTimeout(function () { if (ac) ac.abort(); }, 12000);
    return fetch('https://qwxeaswadydjelnhnfyp.supabase.co/rest/v1/rpc/gns_chal_rank', { method: 'POST', cache: 'no-store', signal: ac ? ac.signal : undefined, headers: { apikey: K, Authorization: 'Bearer ' + K, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_token: tk, p_unit: id }) })
      .then(function (r) { clearTimeout(tm); return r.ok ? r.json() : null; }, function () { clearTimeout(tm); return null; }).catch(function () { return null; });
  }
  window.GNS_CHAL = { has: has, isNew: function (id) { return !!set[id]; }, tierOf: tierOf, open: open, vers: vers, medal: medal, MEDAL_KO: MEDAL_KO, best: best, rank: rank, dur: dur, token: token, fetchRank: fetchRank };
})();
