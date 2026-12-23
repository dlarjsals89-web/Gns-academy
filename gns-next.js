/* =====================================================================
   GNS · 다음 1칸 (gns-next.js)  — 2026-12-12 회의 확정 표준 규칙 한 벌

   지금까지 '다음'을 네 화면이 서로 다르게 계산했다
     world.recommendOf · print-room.myPart · 수학의 산 callOf · exam-zone(같은 단원 다음 회차).
   이 파일이 그 표준 한 벌이다. 새 화면(trail.html)과 접점(프린트실·시험장)은
   여기만 읽는다. **진도를 쓰지 않는다** — 읽기 전용. 쓰기는 시험장 확정 경로 하나뿐.

   표준 '다음 1칸' 우선순위 (수학의 산 callOf 승계)
     ① 실패한 칸 재도전  ② 1칸 남은 바위  ③ 켜던 바위  ④ 선수 열린 다음 바위  ⑤ 복습

   구멍 3색 (회의 확정)
     완료(done)   — 그 바위의 디딤돌을 다 켰다
     미달(short)  — 시험 80점 미만 / 하다 만 칸 → '진단 확인'
     미확인(unknown) — 기록이 아예 없다 → '확인 필요' (구멍으로 세지 않는다)

   선수 폐포는 **같은 층 선수까지** 포함한다 (math-3d 의 tierIndex < base 필터가
   163개 중 66개(40.5%)를 빠뜨린 버그를 여기서는 고친 규칙으로 계산한다).

   파일 하나로 끝난다 — window.GNS(gns-curriculum.js)만 있으면 된다.
   ===================================================================== */
(function () {
  'use strict';
  if (window.GNS_NEXT) return;
  var G = window.GNS;
  if (!G) { window.GNS_NEXT = null; return; }

  var PASS = 80;
  var WEEK_KEY = 'gns-weeks-v1';
  var STAGE_SHORT = { concept: '개념·서술형', calc: '계산력', app: '응용·심화' };
  var STAGE_ICON = { concept: '📘', calc: '⚡', app: '🏆' };
  var MIN_PER_TILE = { concept: 12, calc: 15, app: 12 };
  /* 시험지가 아직 없는 신설 단원 — '시험지 준비 중'으로만 표시하고 '오늘의 한 칸'에서 뒤로 미룬다 */
  var FRESH = { 'p-case': true };

  var U = G.UNIT_BY_ID, ORDER = G.UNIT_ORDER;

  /* ---------------------------------------------------------------- 기본 */
  function num(v, d) { v = +v; return isFinite(v) ? v : (d || 0); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }
  function unit(id) { return U[id] || null; }
  function unitName(id) { return (U[id] && U[id].n) || String(id || ''); }
  function stagesOf(id) { var u = U[id]; return u ? (u.stages === 2 ? ['concept', 'app'] : ['concept', 'calc', 'app']) : ['concept', 'calc', 'app']; }
  function stageShort(s) { return STAGE_SHORT[s] || s; }
  function tierLabel(id) { var u = U[id]; return u ? (G.TIER_BY_ID[u.tier] || {}).label || u.tier : ''; }
  function coinsOf(st) {
    var w = null;
    try { w = JSON.parse(localStorage.getItem('gns_shared_by_student_v1') || 'null'); } catch (e) { w = null; }
    var rec = w && w.byStudent && w.byStudent[String(st && st.id)];
    return rec ? Math.max(0, Math.round(num(rec.coins, 0))) : 0;
  }

  /* ---------------------------------------------------------------- 진도 */
  function cq(st, id) { return (st && st.conquest && st.conquest[id]) || {}; }
  function level(st, id) { var c = cq(st, id), n = 0; stagesOf(id).forEach(function (s) { if (c[s]) n++; }); return n; }
  function full(st, id) { return !!id && level(st, id) >= stagesOf(id).length; }
  function examsOf(st, id) {
    return ((st && st.exams) || []).filter(function (e) { return e && !e.void && e.unit === id; });
  }
  function lastExam(st, id) {
    var l = examsOf(st, id).slice().sort(function (a, b) { return num(b.at) - num(a.at); });
    return l[0] || null;
  }
  /* 완료 / 미달 / 미확인 — 기록 없음을 구멍으로 세지 않는다 */
  function status3(st, id) {
    if (full(st, id)) return 'done';
    var ex = examsOf(st, id);
    if (ex.length) {
      var bad = ex.some(function (e) { return e.pass === false || (num(e.score, 0) < num(e.passMark, PASS)); });
      return bad ? 'short' : 'short';        /* 통과했지만 아직 단원이 안 끝난 칸도 '더 다질 곳' */
    }
    if (level(st, id) > 0) return 'short';
    if (st && st.statuses && st.statuses[id]) return 'short';
    return 'unknown';
  }
  /* 시험 1회의 실패 정보 — 미달 문장용 */
  function failNote(st, id) {
    var e = lastExam(st, id);
    if (!e || e.pass !== false) return null;
    var mark = num(e.passMark, PASS);
    var gap = Math.max(0, Math.round(mark - num(e.score, 0)));
    return { unit: id, stage: e.stage, score: Math.round(num(e.score, 0)), mark: mark, gap: gap };
  }

  /* ------------------------------------------------- 선수 폐포 (같은 층 포함) */
  var CLOSURE = null;
  function closureOf(id) {
    if (!CLOSURE) CLOSURE = {};
    if (CLOSURE[id]) return CLOSURE[id];
    var seen = {}, q = (G.PRE[id] || []).slice(), h = 0;
    q.forEach(function (p) { seen[p] = 1; });
    while (h < q.length) {
      var x = q[h++];
      (G.PRE[x] || []).forEach(function (p) { if (!seen[p]) { seen[p] = 1; q.push(p); } });
    }
    CLOSURE[id] = Object.keys(seen);
    return CLOSURE[id];
  }
  function prereqMissing(st, id) {
    var out = { short: [], unknown: [], done: 0, total: 0 };
    closureOf(id).forEach(function (p) {
      out.total++;
      var s = status3(st, p);
      if (s === 'done') out.done++;
      else if (s === 'short') out.short.push(p);
      else out.unknown.push(p);
    });
    out.short.sort(function (a, b) { return (G.TIER_INDEX[U[a].tier] - G.TIER_INDEX[U[b].tier]) || (ORDER.indexOf(a) - ORDER.indexOf(b)); });
    return out;
  }
  /* 열쇠 문장 — "3개 메우면 4칸이 열려요" (금지: "이 구멍이 67단원을 막습니다") */
  function unlockSentence(st, id) {
    var m = prereqMissing(st, id);
    if (!m.short.length) return '';
    var opens = Object.keys(U).filter(function (x) {
      return (G.SUC[id] || []).indexOf(x) >= 0;
    }).length;
    return m.short.length + '개를 메우면 ' + (opens || 1) + '칸이 열려요';
  }

  /* ---------------------------------------------------------------- 관문 */
  function gateObj(no) { return G.GATE_BY_NO[no] || null; }
  function gateNeedWindows(no) {
    var g = gateObj(no); if (!g) return 0;
    return g.need.reduce(function (a, id) { return a + stagesOf(id).length; }, 0);
  }
  function gateDoneWindows(st, no) {
    var g = gateObj(no); if (!g) return 0;
    return g.need.reduce(function (a, id) { return a + level(st, id); }, 0);
  }
  function gateLeft(st, no) {
    var g = gateObj(no); if (!g) return 0;
    return g.need.reduce(function (a, id) { return a + Math.max(0, stagesOf(id).length - level(st, id)); }, 0);
  }
  function gatesLeft(st) {
    var n = 0;
    for (var no = 1; no <= 9; no++) if (gateLeft(st, no) > 0) n++;
    return n;
  }
  /* 지금 관문부터 정상까지 남은 고개 — 중2면 5개(5·6·7·8·9), 고1 진입이면 3개 */
  function gatesLeftFrom(st, gno) {
    var n = 0;
    for (var no = Math.max(1, +gno || 1); no <= 9; no++) if (gateLeft(st, no) > 0) n++;
    return n;
  }
  function tierLeft(st, tier) {
    return ORDER.filter(function (id) { return U[id].tier === tier; })
      .reduce(function (a, id) { return a + Math.max(0, stagesOf(id).length - level(st, id)); }, 0);
  }
  /* 몇 부 능선인가 — 관문 필수 칸의 3분의 1씩 */
  function partOf(st, no) {
    var tot = gateNeedWindows(no) || 1;
    var r = gateDoneWindows(st, no) / tot;
    if (r >= 1) return 3;
    if (r >= 2 / 3) return 3;
    if (r >= 1 / 3) return 2;
    return 1;
  }

  /* ------------------------------------------------------- 다음 1칸 규칙 */
  function tile(unitId, stageId, why) {
    var u = U[unitId] || {};
    return {
      unit: unitId, stage: stageId, why: why,
      name: u.n || unitId, tiers: u.tier, gate: G.GATE_OF[unitId] || 0,
      gateName: (gateObj(G.GATE_OF[unitId] || 0) || {}).name || '정상',
      stageName: stageShort(stageId), mins: MIN_PER_TILE[stageId] || 12,
      fresh: !!FRESH[unitId]
    };
  }
  function missingStages(st, id) {
    return stagesOf(id).filter(function (s) { return !cq(st, id)[s]; });
  }
  /* 선수 가운데 '미달'만 문을 막는다 — 기록 없음(미확인)은 막지 않는다 */
  function blockedBy(st, id) {
    return closureOf(id).filter(function (p) { return status3(st, p) === 'short'; });
  }
  function gradeTierIndex(st) {
    var gi = st && st.grade != null ? G.TIER_INDEX[st.grade] : -1;
    if (gi == null || gi < 0) {
      gi = 0;
      ORDER.some(function (id) {
        if (level(st, id) > 0) { gi = G.TIER_INDEX[U[id].tier]; return true; }
        return false;
      });
    }
    return gi;
  }
  /* 코스(학년) 순서대로 '지금 열린 바위'를 찾는다 */
  function openUnitsInTier(st, tier) {
    var need = [], side = [];
    ORDER.forEach(function (id) {
      if (U[id].tier !== tier) return;
      if (full(st, id)) return;
      var block = blockedBy(st, id);
      if (block.length) return;                 /* 미달 선수가 있으면 이 바위는 아직 */
      (G.SIDE_OF[id] ? side : need).push(id);
    });
    return need.concat(side);
  }
  function tiersFrom(st) {
    var start = gradeTierIndex(st);
    return G.GATE_TIERS.slice(Math.min(start, G.GATE_TIERS.length - 1));
  }

  function nextTile(st, opts) {
    opts = opts || {};
    if (!st) return null;
    var ex = (st.exams || []).filter(function (e) { return e && !e.void; }).sort(function (a, b) { return num(b.at) - num(a.at); });

    /* ① 실패한 칸 재도전 — 방금 친 시험의 그 단원·그 단계 */
    for (var i = 0; i < ex.length; i++) {
      var e = ex[i];
      if (!e || e.pass !== false) continue;
      if (full(st, e.unit)) continue;
      if (stagesOf(e.unit).indexOf(e.stage) < 0) continue;
      if (FRESH[e.unit] && opts.printableOnly) continue;
      return tile(e.unit, e.stage, 'retry');
    }

    var tiers = tiersFrom(st);
    /* ② 1칸 남은 바위 → ③ 켜던 바위 */
    var t2 = null, t3 = null;
    tiers.some(function (tier) {
      return openUnitsInTier(st, tier).some(function (id) {
        var miss = missingStages(st, id);
        if (FRESH[id] && opts.printableOnly) return false;
        if (miss.length === 1 && !t2) t2 = tile(id, miss[0], 'lastTier');
        if (!t3 && (level(st, id) > 0 || (st.statuses && st.statuses[id] === 'active'))) t3 = tile(id, miss[0], 'active');
        return !!(t2 && t3);
      });
    });
    if (t2) return t2;
    if (t3) return t3;

    /* ④ 선수 열린 다음 바위 */
    var t4 = null;
    tiers.some(function (tier) {
      var list = openUnitsInTier(st, tier);
      for (var k = 0; k < list.length; k++) {
        if (FRESH[list[k]] && opts.printableOnly) continue;
        t4 = tile(list[k], missingStages(st, list[k])[0], 'open');
        return true;
      }
      return false;
    });
    if (t4) return t4;

    /* ⑤ 복습 — 다 켠 바위 가운데 가장 오래 손대지 않은 곳 */
    var best = null, bestAt = Infinity;
    ORDER.forEach(function (id) {
      if (!full(st, id)) return;
      var last = lastExam(st, id);
      var at = last ? num(last.at, 0) : 0;
      if (at < bestAt) { bestAt = at; best = id; }
    });
    if (best) {
      var stg = stagesOf(best)[0];
      return tile(best, stg, 'review');
    }
    return null;
  }

  /* -------------------------------------------------- 위치 문장 (1개+1개) */
  function position(st, opts) {
    if (!st) return null;
    /* 시험지가 아직 없는 신설 단원은 '오늘의 한 칸'에서 뒤로 미룬다 (그런 칸밖에 없으면 그대로) */
    var next = nextTile(st, opts || { printableOnly: true }) || nextTile(st);
    var curId = next ? next.unit : null;
    var gno = curId ? (G.GATE_OF[curId] || 9) : 9;
    if (!curId) {
      /* 완주 — 다 켠 경우 */
      return { gate: 9, gateName: '정상', part: 3, done: true, next: null,
        line1: '정상 · 수능 완주', line2: '남은 고개 없음 · 이 코스 0칸' };
    }
    var g = gateObj(gno);
    var part = partOf(st, gno);
    var left = gatesLeftFrom(st, gno);
    var cl = tierLeft(st, U[curId].tier);
    return {
      gate: gno, gateName: (g && g.name) || '정상', part: part,
      tier: U[curId].tier, tierLabel: (G.TIER_BY_ID[U[curId].tier] || {}).label || '',
      gatesLeft: left, courseLeft: cl, done: false, next: next,
      line1: ((g && g.name) || '정상') + ' · ' + part + '부 능선',
      line2: '정상까지 ' + (left || 0) + '개 고개 · 이 코스 ' + cl + '칸 남음'
    };
  }

  /* ---------------------------------------------------- 앞 5칸 · 뒤 2칸 */
  /* 지금 서 있는 칸을 기준으로 코스 순서의 디딤돌 목록을 만든다 */
  function courseTiles(st) {
    var out = [];
    ORDER.forEach(function (id) {
      stagesOf(id).forEach(function (s) {
        out.push({ unit: id, stage: s, done: !!cq(st, id)[s], status: status3(st, id) });
      });
    });
    return out;
  }
  function trailWindow(st, opts) {
    opts = opts || {};
    var ahead = opts.ahead || 5, behind = opts.behind || 2;
    var all = courseTiles(st);
    var nextId = nextTile(st, { printableOnly: !!opts.printableOnly }) || nextTile(st);
    var idx = 0;
    if (nextId) {
      for (var i = 0; i < all.length; i++) {
        if (all[i].unit === nextId.unit && all[i].stage === nextId.stage) { idx = i; break; }
      }
    } else idx = all.length;
    var from = Math.max(0, idx - behind), to = Math.min(all.length, idx + ahead);
    var rows = all.slice(from, to).map(function (t, k) {
      var j = from + k;
      return Object.assign({}, t, {
        here: j === idx, past: j < idx, dist: j - idx,
        name: unitName(t.unit), gate: G.GATE_OF[t.unit] || 0,
        stageName: stageShort(t.stage), icon: STAGE_ICON[t.stage] || '',
        isUnitStart: j === 0 || all[j - 1].unit !== t.unit,
        isUnitEnd: j === all.length - 1 || all[j + 1].unit !== t.unit,
        unitLevel: level(st, t.unit), unitStages: stagesOf(t.unit).length,
        side: !!G.SIDE_OF[t.unit]
      });
    });
    /* 뒤 2칸이 없으면(코스 시작) 안개 대신 '출발' 표시 */
    var fogTop = to < all.length;
    return { rows: rows.reverse(), idx: idx, total: all.length, rest: all.length - to, fogTop: fogTop, startPad: from === 0 };
  }

  /* ---------------------------------------------------------------- 시계 */
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function dayKey(d) { d = d || new Date(); return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  /* 월요일 시작 주 — '2026-W50' */
  function weekKey(d) {
    d = d ? new Date(d) : new Date();
    var t = new Date(d.getFullYear(), d.getMonth(), d.getDate());
    var day = (t.getDay() + 6) % 7;               /* 월=0 */
    t.setDate(t.getDate() - day);
    var thu = new Date(t.getTime()); thu.setDate(thu.getDate() + 3);
    var jan1 = new Date(thu.getFullYear(), 0, 1);
    var week = Math.floor((thu - jan1) / 604800000) + 1;
    return thu.getFullYear() + '-W' + (week < 10 ? '0' : '') + week;
  }
  function weekStart(d) {
    d = d ? new Date(d) : new Date();
    var t = new Date(d.getFullYear(), d.getMonth(), d.getDate());
    t.setDate(t.getDate() - ((t.getDay() + 6) % 7));
    return t.getTime();
  }
  function readWeeks() {
    try { return JSON.parse(localStorage.getItem(WEEK_KEY) || 'null') || null; } catch (e) { return null; }
  }
  function writeWeeks(doc) {
    try { localStorage.setItem(WEEK_KEY, JSON.stringify(doc)); return true; } catch (e) { return false; }
  }
  /* 주간 버킷 — 시험장 확정 때 한 번 부른다. 없으면 exams 최근 기록으로 되살린다 */
  function weekBump(st, rec) {
    if (!st || !st.id || !rec || !rec.unit) return null;
    var doc = readWeeks() || { v: 1, byStudent: {} };
    doc.byStudent = doc.byStudent || {};
    var sid = String(st.id), wk = weekKey(rec.at || Date.now());
    var mine = doc.byStudent[sid] = doc.byStudent[sid] || {};
    var b = mine[wk] = mine[wk] || { tries: 0, pass: 0, reviews: 0, units: {} };
    b.tries = num(b.tries) + 1;
    if (rec.pass) b.pass = num(b.pass) + 1;
    var ti = G.TIER_INDEX[(U[st.grade] || {}).tier || st.grade];
    if (ti != null && ti >= 0 && U[rec.unit] && G.TIER_INDEX[U[rec.unit].tier] < ti) b.reviews = num(b.reviews) + 1;
    b.units = b.units || {};
    if (rec.pass) b.units[rec.unit + ':' + rec.stage] = 1;
    writeWeeks(doc);
    return b;
  }
  function weekStats(st) {
    var wk = weekKey();
    var out = { key: wk, tries: 0, pass: 0, reviews: 0, newTiles: 0, goalTries: 3, goalReviews: 1, from: 'exams' };
    if (!st) return out;
    var doc = readWeeks();
    var b = doc && doc.byStudent && doc.byStudent[String(st.id)] && doc.byStudent[String(st.id)][wk];
    if (b) {
      out.tries = num(b.tries); out.pass = num(b.pass); out.reviews = num(b.reviews);
      out.newTiles = Object.keys(b.units || {}).length;
      out.from = 'weeks';
      return out;
    }
    var t0 = weekStart();
    var ti = G.TIER_INDEX[(U[st.grade] || {}).tier || st.grade];
    var seen = {};
    (st.exams || []).forEach(function (e) {
      if (!e || num(e.at) < t0) return;
      out.tries++;
      if (e.pass) out.pass++;
      if (ti != null && ti >= 0 && U[e.unit] && G.TIER_INDEX[U[e.unit].tier] < ti) out.reviews++;
      if (e.pass) seen[e.unit + ':' + e.stage] = 1;
    });
    out.newTiles = Object.keys(seen).length;
    return out;
  }
  function monthStats(st) {
    var out = { newTiles: 0, goal: 2, tries: 0 };
    if (!st) return out;
    var now = new Date(), t0 = new Date(now.getFullYear(), now.getMonth(), 1).getTime();
    var seen = {}, tries = 0;
    (st.exams || []).forEach(function (e) {
      if (!e || num(e.at) < t0) return;
      tries++;
      if (e.pass) seen[e.unit + ':' + e.stage] = 1;
    });
    out.newTiles = Object.keys(seen).length;
    out.tries = tries;
    /* 목표는 최근 4주 속도의 1.2배로 자동 보정 (최소 2칸) */
    var t4 = Date.now() - 28 * 86400000, n4 = {};
    (st.exams || []).forEach(function (e) { if (e && e.pass && num(e.at) >= t4) n4[e.unit + ':' + e.stage] = 1; });
    out.goal = Math.max(2, Math.min(6, Math.round(Object.keys(n4).length * 1.2)));
    return out;
  }
  /* 연속 주 — 이번 주에 시도가 있으면 지난주부터 거꾸로 센다 */
  function weekHasActivity(st, doc, lo) {
    var hi = lo + 7 * 86400000;
    var b = doc && doc.byStudent && doc.byStudent[String(st.id)] && doc.byStudent[String(st.id)][weekKey(new Date(lo))];
    if (b) return num(b.tries) > 0;
    return (st.exams || []).some(function (e) { return num(e.at) >= lo && num(e.at) < hi; });
  }
  function streakWeeks(st) {
    if (!st) return 0;
    var doc = readWeeks(), n = 0, t = weekStart();
    for (var i = 0; i < 60; i++) {
      var has = weekHasActivity(st, doc, t - i * 7 * 86400000);
      if (has) n++;
      else if (i === 0) continue;      /* 이번 주는 아직 시작일 수 있다 — 0주차가 비어도 끊긴 것으로 보지 않는다 */
      else break;
    }
    return n;
  }
  /* 최근 3개월 속도 — 같은 속도 리그의 기준 (주당 새 칸) */
  function speedOf(st) {
    if (!st) return 0;
    var t0 = Date.now() - 91 * 86400000, seen = {};
    (st.exams || []).forEach(function (e) { if (e && e.pass && num(e.at) >= t0) seen[e.unit + ':' + e.stage] = 1; });
    return Object.keys(seen).length / 13;
  }

  /* ------------------------------------------------------ 같은 속도 리그 */
  function league(st, all) {
    all = (all || []).filter(function (s) { return s && s.id && !s.demo && String(s.id) !== String(st && st.id); });
    if (!st) return { members: [], rival: null, size: 0 };
    var mine = monthStats(st);
    var mySpeed = speedOf(st), myGrade = (U[st.grade] || {}).tier || st.grade;
    var rows = all.map(function (s) {
      var g = (U[s.grade] || {}).tier || s.grade;
      return { id: String(s.id), name: s.name || '학생', grade: g, month: monthStats(s).newTiles, speed: speedOf(s), same: g === myGrade };
    }).filter(function (r) { return r.same; });
    rows.sort(function (a, b) { return Math.abs(a.speed - mySpeed) - Math.abs(b.speed - mySpeed); });
    var near = rows.slice(0, 5);
    var me = { id: String(st.id), name: st.name || '나', grade: myGrade, month: mine.newTiles, speed: mySpeed, me: true };
    var members = near.concat([me]).sort(function (a, b) { return b.month - a.month || b.speed - a.speed; });
    var rival = near.length ? near[0] : null;
    return { members: members, rival: rival, size: members.length, mySpeed: mySpeed };
  }

  /* ------------------------------------------------------------ 내보내기 */
  window.GNS_NEXT = {
    PASS: PASS, WEEK_KEY: WEEK_KEY, FRESH: FRESH,
    unit: unit, unitName: unitName, stagesOf: stagesOf, stageShort: stageShort, tierLabel: tierLabel,
    cq: cq, level: level, full: full, status3: status3, examsOf: examsOf, lastExam: lastExam, failNote: failNote,
    closureOf: closureOf, prereqMissing: prereqMissing, unlockSentence: unlockSentence,
    gateObj: gateObj, gateLeft: gateLeft, gatesLeft: gatesLeft, gatesLeftFrom: gatesLeftFrom,
    gateNeedWindows: gateNeedWindows,
    gateDoneWindows: gateDoneWindows, partOf: partOf, tierLeft: tierLeft,
    nextTile: nextTile, position: position, courseTiles: courseTiles, trailWindow: trailWindow, missingStages: missingStages,
    blockedBy: blockedBy, openUnitsInTier: openUnitsInTier,
    weekKey: weekKey, weekStart: weekStart, weekBump: weekBump, weekStats: weekStats, monthStats: monthStats,
    streakWeeks: streakWeeks, speedOf: speedOf, league: league,
    coinsOf: coinsOf, esc: esc, num: num, dayKey: dayKey
  };
})();
