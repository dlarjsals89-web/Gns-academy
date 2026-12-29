/* =====================================================================
   GNS 학생 기록 합치기 — gns-merge.js (2026-12-23)
   · 시험장 · 진도표 · 3D · 학생 명부가 함께 쓴다. 기기마다 합치는 규칙이 조금씩 달라 기록이 빠지거나
     취소한 통과가 되살아나던 문제를 한 곳에서 막는다. 몇 번을 불러도 결과가 같다.
   · 시험(exams): 둘 다 남긴다. 같은 시험은 더 새로 고친 쪽(edAt), 같은 시험지(pkey)는 마지막 것
   · 통과 취소(cqOff): 더 새로운 표시를 따르되, 취소한 뒤에 진짜로 통과한 시험이 있으면 통과를 살린다
   · 응시 요약(hist): 둘 다 남긴다. 취소·교체한 시험(off)은 어느 기기에서 와도 되살리지 않는다
   · 친 회차(exVer): 둘 다 남긴다. 취소한 회차는 '안 친 것'
   ===================================================================== */
(function (root) {
  'use strict';
  function obj(v) { return !!v && typeof v === 'object' && !Array.isArray(v); }
  function copy(v) { return JSON.parse(JSON.stringify(v)); }
  function exams(a, b) {
    var out = [], at = {};
    (Array.isArray(a) ? a : []).concat(Array.isArray(b) ? b : []).forEach(function (x) {
      if (!x || !x.unit) return;
      var k = x.id ? 'i' + x.id : 'u' + [x.unit, x.stage, x.at, x.score].join('|');
      if (at[k] == null) { at[k] = out.length; out.push(x); }
      else if ((+x.edAt || 0) > (+out[at[k]].edAt || 0)) out[at[k]] = x;
    });
    out.sort(function (p, q) { return (+p.at || 0) - (+q.at || 0); });
    var last = {};
    out.forEach(function (x, i) { var p = x.pkey || x.code; if (p) last[p] = i; });
    return out.filter(function (x, i) { var p = x.pkey || x.code; return !p || last[p] === i; }).slice(-200);
  }
  function hist(mine, other) {
    var oh = other.hist; if (!obj(oh)) oh = {};
    if (!obj(mine.hist)) { if (!Object.keys(oh).length) return; mine.hist = {}; }
    Object.keys(oh).concat(Object.keys(mine.hist)).forEach(function (hk, i, all) {
      if (all.indexOf(hk) !== i) return;
      var a = obj(mine.hist[hk]) ? mine.hist[hk] : { a: [], w: {}, x: {} }, b = obj(oh[hk]) ? oh[hk] : { a: [], w: {}, x: {} };
      var off = {}, best = {}, ea = +a.edAt || 0, eb = +b.edAt || 0;
      [a.off, b.off].forEach(function (o) { if (obj(o)) Object.keys(o).forEach(function (m) { off[m] = 1; }); });
      (eb > ea ? (b.a || []).concat(a.a || []) : (a.a || []).concat(b.a || [])).forEach(function (q) {
        if (!Array.isArray(q) || off[q[1] + ':' + Math.round(+q[0] || 0)]) return;
        var k = 'v' + (+q[2] || 0);
        if (!best[k] || (+q[1] || 0) > (+best[k][1] || 0)) best[k] = q;
      });
      a.a = Object.keys(best).map(function (k) { return best[k]; }).sort(function (p, q) { return (p[1] || 0) - (q[1] || 0); }).slice(-40);
      ['w', 'x'].forEach(function (f) {
        var m = obj(a[f]) ? a[f] : {}, o = obj(b[f]) ? b[f] : {};
        if (eb > ea) m = copy(o);
        else if (eb === ea) Object.keys(o).forEach(function (n) { m[n] = Math.max(+m[n] || 0, +o[n] || 0); });
        a[f] = m;
      });
      if (Object.keys(off).length) a.off = off;
      if (Math.max(ea, eb)) a.edAt = Math.max(ea, eb);
      mine.hist[hk] = a;
    });
  }
  function student(mine, other) {
    if (!obj(mine) || !obj(other)) return mine;
    mine.exams = exams(mine.exams, other.exams);
    if (!obj(mine.conquest)) mine.conquest = {};
    var cq = obj(other.conquest) ? other.conquest : {};
    Object.keys(cq).forEach(function (u) { Object.keys(cq[u] || {}).forEach(function (s) { if (cq[u][s]) (mine.conquest[u] = mine.conquest[u] || {})[s] = true; }); });
    var off = {};
    [mine.cqOff, other.cqOff].forEach(function (o) { if (obj(o)) Object.keys(o).forEach(function (k) { if (Math.abs(+o[k] || 0) > Math.abs(+off[k] || 0)) off[k] = +o[k]; }); });
    Object.keys(off).forEach(function (k) {
      if (!(off[k] > 0)) return;
      var p = k.split('|'), again = 0;
      mine.exams.forEach(function (x) { if (x.unit === p[0] && x.stage === p[1] && x.pass && !x.void && (+x.at || 0) > off[k]) again = Math.max(again, +x.at); });
      if (again) { off[k] = -again; (mine.conquest[p[0]] = mine.conquest[p[0]] || {})[p[1]] = true; return; }
      var c = mine.conquest[p[0]]; if (c) delete c[p[1]];
      if (c && !Object.keys(c).length) delete mine.conquest[p[0]];
      /* 완공이 취소된 단원은 '완공' 상태도 내린다(지금 위치가 다음 단원으로 건너뛰지 않게) */
      if (c && Object.keys(c).length && obj(mine.statuses) && mine.statuses[p[0]] === 'done') mine.statuses[p[0]] = 'active';
    });
    if (Object.keys(off).length) mine.cqOff = off;
    hist(mine, other);
    var ev = {};
    [mine.exVer, other.exVer].forEach(function (o) { if (obj(o)) Object.keys(o).forEach(function (k) { if (o[k] && (!ev[k] || (+o[k].at || 0) > (+ev[k].at || 0))) ev[k] = o[k]; }); });
    if (Object.keys(ev).length) mine.exVer = ev;
    /* 📖 풀이해준 시험지 등록(taught): 둘 다 남기고, 같은 시험지는 나중 것 (뺀 것은 void 표시) */
    var tg = {};
    [mine.taught, other.taught].forEach(function (o) { if (obj(o)) Object.keys(o).forEach(function (k) { if (o[k] && (!tg[k] || (+o[k].at || 0) > (+tg[k].at || 0))) tg[k] = o[k]; }); });
    if (Object.keys(tg).length) mine.taught = tg;
    return mine;
  }
  /* 이 기기에만 있는 기록이 서버 것보다 많은가 — 거의 동시에 올려 서버에서 밀려난 기록을 스스로 다시 올리기 위해 */
  function extra(local, row) {
    var lr = (local && local.exams && local.exams.records) || [], cr = (row && row.exams && row.exams.records) || [], seen = {}, i;
    var pk = {}; cr.forEach(function (r) { if (r && r.id) { seen[r.id] = +r.edAt || 1; var p = r.pkey || r.code; if (p) pk[r.studentId + '|' + p] = Math.max(pk[r.studentId + '|' + p] || 0, +r.at || 0); } });
    for (i = 0; i < lr.length; i++) {
      var r = lr[i]; if (!r || !r.id || r.demo) continue;
      if (seen[r.id]) { if ((+r.edAt || 1) > seen[r.id]) return true; continue; }
      var p2 = r.pkey || r.code; if (p2 && (pk[r.studentId + '|' + p2] || 0) >= (+r.at || 0)) continue;
      if (cr.length >= 1500 && (+r.at || 0) <= (+cr[0].at || 0)) continue;
      return true;
    }
    var by = {}; (((row || {}).students || {}).students || []).forEach(function (s) { if (s && s.id) by[s.id] = s; });
    return (((local || {}).students || {}).students || []).some(function (s) {
      if (!s || !s.id || s.demo) return false;
      var c = by[s.id]; if (!c) return false;
      if ((+s.rAt || 0) > (+c.rAt || 0)) return true;
      var a = s.conquest || {}, b = c.conquest || {};
      if (Object.keys(a).some(function (u) { return Object.keys(a[u] || {}).some(function (k) { return a[u][k] && !(b[u] || {})[k]; }); })) return true;
      var oa = s.cqOff || {}, ob = c.cqOff || {};
      if (Object.keys(oa).some(function (k) { return Math.abs(+oa[k] || 0) > Math.abs(+ob[k] || 0); })) return true;
      var ids = {}; (c.exams || []).forEach(function (x) { if (x && x.id) ids[x.id] = 1; if (x && (x.pkey || x.code)) ids['p' + (x.pkey || x.code)] = 1; });
      if ((s.exams || []).some(function (x) { return x && x.id && !ids[x.id] && !ids['p' + (x.pkey || x.code)]; }) && (c.exams || []).length < 200) return true;
      var ta = s.taught || {}, tc = c.taught || {};
      if (Object.keys(ta).some(function (k) { return ta[k] && (+ta[k].at || 0) > (+(tc[k] || {}).at || 0); })) return true;
      var ha = s.hist || {}, hb = c.hist || {};
      return Object.keys(ha).some(function (k) { return !hb[k]; });
    });
  }
  /* 화면을 열 때 한 번 — 취소된 통과가 이 기기에 남아 있으면 지운다 (학생 앱·웹 로그인 학생에게도 취소가 보이게) */
  try {
    var raw = root.localStorage && root.localStorage.getItem('gns-students-v1');
    if (raw && raw.indexOf('"cqOff"') >= 0) {
      var doc = JSON.parse(raw), hit = 0;
      (doc.students || []).forEach(function (s) {
        var o = s && s.cqOff; if (!obj(o)) return;
        if (Object.keys(o).some(function (k) { var p = k.split('|'); return +o[k] > 0 && ((s.conquest || {})[p[0]] || {})[p[1]]; })) { student(s, {}); hit++; }
      });
      if (hit) root.localStorage.setItem('gns-students-v1', JSON.stringify(doc));
    }
  } catch (e) { }
  /* 🪶 합친 문서가 서버 것과 내용이 똑같은가 (키·줄 차례와 '고른 학생'은 무시) — 똑같으면 다시 올릴 필요가 없다 (2026-12-24) */
  function canon(v) {
    if (Array.isArray(v)) return '[' + v.map(canon).join(',') + ']';
    if (v && typeof v === 'object') return '{' + Object.keys(v).sort().filter(function (k) { return v[k] !== undefined; }).map(function (k) { return JSON.stringify(k) + ':' + canon(v[k]); }).join(',') + '}';
    return JSON.stringify(v === undefined ? null : v);
  }
  function rows(l) { return (Array.isArray(l) ? l : []).map(function (x) { return String(x && x.id) + canon(x); }).sort().join('\n'); }
  function sameDoc(doc, row) {
    try {
      var a = doc.students, b = row.students; if (!a || !b) return false;
      var top = function (o) { var c = {}; Object.keys(o).forEach(function (k) { if (k !== 'students' && k !== 'selected') c[k] = o[k]; }); return canon(c); };
      return top(a) === top(b) && rows(a.students) === rows(b.students) && rows(doc.exams && doc.exams.records) === rows(row.exams && row.exams.records);
    } catch (e) { return false; }
  }
  root.GNS_MERGE = { student: student, exams: exams, extra: extra, sameDoc: sameDoc };
})(typeof window !== 'undefined' ? window : globalThis);

/* =====================================================================
   지금 위치 · 맨 위 한 줄 — 진도표 · 내 성적표 · 3D · 성적표(원장님)가 함께 쓰는 규칙 한 벌 (2026-12-23 전 직원 투표 K1·K2·K8)
   us: [{ id, tier, full(시험으로 완공), past(완공 또는 등록 때 넘긴 단원), active(진행 중) }] 배우는 순서대로
   · 지금 학년부터 위로만 찾는다 — 끝까지 다 했으면 아래 학년(초4)으로 내려가지 않고 멈춘다
   · '수능까지 N단원'은 학생이 등록한 학년부터 센다(새 고등학생에게 초4부터 111단원으로 나오던 것)
   ===================================================================== */
(function (root) {
  'use strict';
  var ORD = ['e4', 'e5', 'e6', 'm1', 'm2', 'm3', 'ch1', 'ch2', 'alg', 'cal', 'prob', 'adv'];
  var LB = { e4: '초4', e5: '초5', e6: '초6', m1: '중1', m2: '중2', m3: '중3', ch1: '공통수학1', ch2: '공통수학2', alg: '대수', cal: '미적분1', prob: '확률과 통계', adv: '기하·미적분2' };
  function place(us, grade) {
    function of(t) { return us.filter(function (u) { return u.tier === t; }); }
    function open(t) { return of(t).some(function (u) { return !u.past; }); }
    function count(l) { return l.filter(function (u) { return u.full; }).length; }
    var ts = ORD.filter(function (t) { return of(t).length; }), gi = ts.indexOf(grade), cur = gi >= 0 ? grade : '';
    if (!cur || !open(cur)) {
      var nt = ts.slice(gi + 1).filter(function (t) { return t !== 'adv' && open(t); })[0] || '';
      if (!nt && open('adv') && of('adv').some(function (u) { return u.active || u.full; })) nt = 'adv';   /* 심화는 스스로 시작한 학생만 */
      cur = nt;
    }
    var l = cur ? of(cur) : [], unit = l.filter(function (u) { return u.active; })[0] || l.filter(function (u) { return !u.past; })[0] || null;
    var st = grade === 'adv' || gi < 0 ? 0 : gi, main = ts.filter(function (t) { return t !== 'adv'; }), range = main.slice(st);
    var cs = us.filter(function (u) { return range.indexOf(u.tier) >= 0; }), full = count(cs), left = cs.length - full;
    var allCs = us.filter(function (u) { return u.tier !== 'adv'; }), csDone = count(allCs) === allCs.length, all = count(us) === us.length;
    var end = grade === 'adv' || (csDone && of('adv').length && !open('adv')) ? 'adv' : main[main.length - 1];
    var done = '';
    if (!unit) {
      if (all) done = us.length + '단원 모두 완공!';
      else if (grade === 'adv') done = LB.adv + ' ' + of('adv').length + '단원 모두 완공!';
      else if (csDone) done = '수능 범위 완공! 심화는 선택이에요';
      else if (!left) done = (range.length > 1 ? LB[range[0]] + '부터 ' + LB[end] + '까지 ' : LB[end] + ' ') + cs.length + '단원 모두 완공!';
      else done = LB[end] + '까지 다 지나왔어요';
    }
    var tier = unit ? unit.tier : end, tl = of(tier), line;
    if (unit) line = LB[tier] + ' ' + tl.length + '단원 중 ' + count(tl) + '단원 완공' + (tier === 'adv' ? '' : ' · 수능까지 ' + left + '단원 남음');
    else line = left && grade !== 'adv' ? '수능까지 ' + left + '단원 남음' : done;
    return { unit: unit, tier: tier, tierLabel: LB[tier], tierDone: count(tl), tierTot: tl.length, done: done, line: line, left: left, full: full, tot: cs.length, from: LB[range[0]], csDone: csDone, all: all };
  }
  /* 방금 완공한 단원들로 큰 마디 축하 한 줄 (학년 · 수능 범위 · 전체) — 없으면 '' */
  function milestone(us, ids, grade) {
    var hit = us.filter(function (u) { return ids.indexOf(u.id) >= 0 && u.full; }); if (!hit.length) return '';
    if (us.every(function (u) { return u.full; })) return '👑 ' + us.length + '단원 모두 완공! 정말 대단해요';
    var cs = us.filter(function (u) { return u.tier !== 'adv'; });
    if (hit.some(function (u) { return u.tier !== 'adv'; }) && cs.every(function (u) { return u.full; })) return '🎉 수능 범위 ' + cs.length + '단원 완공! 심화는 선택이에요';
    var t = hit.map(function (u) { return u.tier; }).filter(function (x) { return us.every(function (u) { return u.tier !== x || u.full; }); })[0];
    if (!t) return '';
    var p = place(us, grade), n = us.filter(function (u) { return u.tier === t; }).length;
    return '🏆 ' + LB[t] + ' ' + n + '단원 모두 완공!' + (p.unit && p.tier !== t ? ' 다음은 ' + LB[p.tier] + (/[가-힣]$/.test(LB[p.tier]) && (LB[p.tier].charCodeAt(LB[p.tier].length - 1) - 0xAC00) % 28 ? '이에요' : '예요') : '');
  }
  root.GNS_PROG = { place: place, milestone: milestone, LABEL: LB };
})(typeof window !== 'undefined' ? window : globalThis);
