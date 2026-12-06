/* =====================================================================
   GNS 3년 캠페인 — 배틀 · 디펜스 공용 진행 곡선 (gns-campaign.js)
   ---------------------------------------------------------------------
   ▸ 목표: '열심히 공부하는 학생'이 번 코인과 에너지를 모두 게임에 쓰면
     마지막 스테이지까지 약 3년(156주)이 걸리게 한다.
   ▸ 기준 학생: 2주에 1단원을 끝낸다 (단계 통과 1회 ≈ 500코인, 단원 완성 ≈ +650코인).
       → 1주 ≈ 1,050코인 · 3년 ≈ 164,000코인 (COINS_3Y)
   ▸ 스테이지 s 의 적은 '그 시점까지 번 코인으로 만들 수 있는 가장 강한 5인 덱'
     (위인 구매 · 레벨업 · ★승급을 가장 효율 좋게 한 결과)과 같은 힘으로 맞춘다.
     그래서 코인을 덜 썼거나 아직 그만큼 공부하지 않았으면 이길 수 없다.
   ▸ 에너지: 시험 단계를 새로 통과할 때마다 +3 (시험장 exam-zone 이 적립).
     배틀 1스테이지 · 디펜스 1판에 1씩 쓴다. 처음 1회 10 지급, 최대 60.
   ▸ 게임에서 이겨도 코인은 입장료보다 적게 준다 — 게임만 반복해서는 강해지지 않는다.
   ===================================================================== */
(function () {
  'use strict';
  var H = window.GNS_HEROES_108 || [];
  var STARTER = ['gauss', 'pythagoras', 'newton', 'euclid', 'pascal', 'ada'];
  var MAX_LV = 20, MAX_STAR = 5;
  var LV_COST = function (lv) { return lv * 35; };
  var LV_MUL = function (lv) { return 1 + 0.06 * (lv - 1); };
  var STAR_MUL = function (st) { return 1 + 0.10 * (st - 1); };
  var SKL = function (lv, st) { return (1 + 0.04 * (lv - 1)) * (1 + 0.16 * (st - 1)); };

  var WEEKS = 156;
  var COINS_PER_WEEK = 1050;
  var COINS_3Y = WEEKS * COINS_PER_WEEK;          /* 163,800 */
  var STAGES = 300;                                /* 배틀: 6시대 × 50 */
  var DEF_STAGES = 150;                            /* 디펜스: 6시대 × 25 */
  var ENERGY_START = 10, ENERGY_MAX = 60, ENERGY_PER_PASS = 3;

  /* 진행 곡선 — 초반은 빨리, 후반은 천천히(체감 성장).
     t = 진행률(0~1) → 그때까지 번 코인 비율 b = t^1.25 */
  function budgetAt(stage, total) {
    var n = total || STAGES;
    var t = Math.max(0, Math.min(1, stage / n));
    return Math.round(COINS_3Y * Math.pow(t, 1.25));
  }
  function weekOf(stage, total) {
    var n = total || STAGES;
    return Math.round(WEEKS * Math.max(0, Math.min(1, stage / n)));
  }

  /* 위인 한 명의 힘 — 공격·체력의 기하평균 × 스킬 배율의 제곱근 */
  var RAW = {};
  H.forEach(function (h) { RAW[h.id] = h; });
  function unitPow(id, lv, st) {
    var h = RAW[id]; if (!h) return 0;
    var m = LV_MUL(lv) * STAR_MUL(st);
    return Math.sqrt(h.atk * h.hp) * m * Math.sqrt(SKL(lv, st));
  }
  /* 도감 공명 — 덱 밖 위인도 모을수록·승급할수록 팀 전체가 강해진다 (배틀·디펜스 공통)
     시작 6명 외 위인 1명당 +0.9%, 모든 보유 위인의 ★1단계당 +0.4% */
  function collBonus(own) {
    var n = 0, st = 0;
    Object.keys(own || {}).forEach(function (id) {
      if (!RAW[id]) return;
      if (STARTER.indexOf(id) < 0) n++;
      st += Math.max(0, ((own[id] && own[id].star) || 1) - 1);
    });
    return 1 + 0.009 * n + 0.004 * st;
  }
  function teamPow(own) {
    var arr = Object.keys(own).map(function (id) { return unitPow(id, own[id].lv, own[id].star); });
    arr.sort(function (a, b) { return b - a; });
    var s = 0; for (var i = 0; i < Math.min(5, arr.length); i++) s += arr[i];
    return s * collBonus(own);
  }

  /* 코인 B 로 만들 수 있는 가장 강한 덱 — 효율(늘어난 힘 ÷ 코인) 순으로 산다 */
  var PLAN_STEP = 1000, PLAN = null;
  function buildPlan() {
    if (PLAN) return PLAN;
    var own = {};
    STARTER.forEach(function (id) { if (RAW[id]) own[id] = { lv: 1, star: 1 }; });
    var spent = 0, out = [];
    var base = teamPow(own);
    function snap() { return { spent: spent, pow: teamPow(own), rel: teamPow(own) / base, own: JSON.parse(JSON.stringify(own)) }; }
    out.push(snap());
    var nextMark = PLAN_STEP;
    var guard = 0;
    while (spent < COINS_3Y * 1.6 && guard++ < 6000) {
      var cur = teamPow(own), best = null;
      /* 현재 상위 8명만 후보로 (덱은 5명) */
      var ids = Object.keys(own).sort(function (a, b) { return unitPow(b, own[b].lv, own[b].star) - unitPow(a, own[a].lv, own[a].star); });
      ids.forEach(function (id) {
        var o = own[id];
        if (o.lv < MAX_LV) {
          var c = LV_COST(o.lv); o.lv++; var g = (teamPow(own) - cur) / c; o.lv--;
          if (!best || g > best.g) best = { g: g, c: c, act: function () { own[id].lv++; } };
        }
        if (o.star < MAX_STAR) {
          var c2 = RAW[id].price; o.star++; var g2 = (teamPow(own) - cur) / c2; o.star--;
          if (!best || g2 > best.g) best = { g: g2, c: c2, act: function () { own[id].star++; } };
        }
      });
      H.forEach(function (h) {
        if (own[h.id]) return;
        own[h.id] = { lv: 1, star: 1 };
        var g = (teamPow(own) - cur) / h.price;
        delete own[h.id];
        if (g > 0 && (!best || g > best.g)) best = { g: g, c: h.price, act: function () { own[h.id] = { lv: 1, star: 1 }; } };
      });
      if (!best || best.g <= 0) break;
      best.act(); spent += best.c;
      while (spent >= nextMark) { out.push(snap()); nextMark += PLAN_STEP; }
    }
    out.push(snap());
    PLAN = out;
    return PLAN;
  }
  /* 코인 B 일 때의 최적 덱 힘 (시작 덱 = 1) */
  function powerAt(budget) {
    var P = buildPlan();
    var i = Math.min(P.length - 1, Math.max(0, Math.floor(budget / PLAN_STEP)));
    return P[i].rel;
  }
  /* 코인 B 일 때의 최적 덱 — 상위 5명 {id, lv, star} */
  function deckAt(budget) {
    var P = buildPlan();
    var i = Math.min(P.length - 1, Math.max(0, Math.floor(budget / PLAN_STEP)));
    var own = P[i].own;
    return Object.keys(own).map(function (id) { return { id: id, lv: own[id].lv, star: own[id].star, p: unitPow(id, own[id].lv, own[id].star) }; })
      .sort(function (a, b) { return b.p - a.p; }).slice(0, 5);
  }

  /* ---------------- 에너지 (학생 지갑에 함께 저장) ---------------- */
  function W() { return window.GNS_WALLET || null; }
  function energyOf(st) {
    var e = st && typeof st.energy === 'number' && isFinite(st.energy) ? st.energy : null;
    return e == null ? ENERGY_START : Math.max(0, Math.min(ENERGY_MAX, Math.round(e)));
  }
  function energy() {
    var w = W(); if (!w || !w.state) return ENERGY_START;
    try { return energyOf(w.state()); } catch (e) { return ENERGY_START; }
  }
  function spendEnergy(n, why) {
    var w = W(); if (!w || !w.state || !w.write) return { ok: true, energy: ENERGY_START };
    var s = w.state(), e = energyOf(s); n = n || 1;
    if (e < n) return { ok: false, energy: e, need: n - e };
    s.energy = e - n;
    try { w.write(s, why || '게임 에너지 사용'); } catch (er) { }
    return { ok: true, energy: s.energy };
  }

  window.GNS_CAMPAIGN = {
    WEEKS: WEEKS, COINS_PER_WEEK: COINS_PER_WEEK, COINS_3Y: COINS_3Y,
    STAGES: STAGES, DEF_STAGES: DEF_STAGES,
    ENERGY_START: ENERGY_START, ENERGY_MAX: ENERGY_MAX, ENERGY_PER_PASS: ENERGY_PER_PASS,
    budgetAt: budgetAt, weekOf: weekOf, powerAt: powerAt, deckAt: deckAt, plan: buildPlan,
    unitPow: unitPow, collBonus: collBonus, collOfState: function (st) { return collBonus((st && st.owned) || {}); }, energy: energy, energyOf: energyOf, spendEnergy: spendEnergy
  };
})();
