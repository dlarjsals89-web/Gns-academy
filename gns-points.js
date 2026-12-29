/* =====================================================================
   💯 문항 점수 나누기 (100점 기준) — 시험지 인쇄 · 답지 · 채점이 모두 이 규칙 하나를 쓴다 (2026-12-29 원장님)
   · 서술형은 배점도 부분점수도 정수. (예: 서술형 5점짜리 3개 + 빈칸 15개 = 30점 → 서술형 17점씩, 빈칸 3.3점씩)
   · 객관식·단답·빈칸·계산은 남은 점수를 원래 비율대로 나눈다(소수 가능). 합계는 늘 100점.
   · 원래 합계가 100점인 시험지는 그대로 둔다.
   ===================================================================== */
(function (root) {
  'use strict';
  function n0(v) { v = Number(v); return isFinite(v) && v > 0 ? v : 0; }
  /* 비율(w)대로 total 을 정수로 나눈다 — 나머지는 소수 부분이 큰 것부터, 같으면 뒤 문항부터 */
  function split(w, total) {
    var sum = w.reduce(function (a, b) { return a + b; }, 0);
    if (!sum) return w.map(function () { return 0; });
    var ex = w.map(function (x) { return x * total / sum; });
    var out = ex.map(function (x) { return Math.floor(x + 1e-9); });
    var left = total - out.reduce(function (a, b) { return a + b; }, 0);
    ex.map(function (x, i) { return { i: i, f: Math.round((x - out[i]) * 1e6) }; })
      .sort(function (a, b) { return b.f - a.f || b.i - a.i; })
      .slice(0, left).forEach(function (o) { out[o.i]++; });
    return out;
  }
  /* list = [{points, essay}] (시험지 한 장 전체 문항) → 문항별 100점 기준 점수 */
  function weights(list) {
    var raw = list.map(function (x) { return n0(x.points); });
    var total = raw.reduce(function (a, b) { return a + b; }, 0);
    if (!total || Math.abs(total - 100) < 1e-6) return raw;
    var es = 0, rest = 0;
    list.forEach(function (x, i) { if (x.essay) es += raw[i]; else rest += raw[i]; });
    if (es && !rest) return split(raw, 100);
    var out = raw.map(function (p, i) { return list[i].essay ? Math.max(p ? 1 : 0, Math.round(p * 100 / total)) : 0; });
    var left = 100 - out.reduce(function (a, b) { return a + b; }, 0);
    return out.map(function (v, i) { return list[i].essay ? v : Math.round(raw[i] * left / rest * 1e4) / 1e4; });
  }
  /* 서술형 부분점수 — 정답표 점수(5점 중 3점)를 100점 기준 정수로. 덜 쓴 답이 만점이 되거나, 조금 맞은 답이 0점이 되지 않는다 */
  function part(got, rawMax, max) {
    got = n0(got); rawMax = n0(rawMax); max = n0(max);
    if (!got || !max) return 0;
    if (!rawMax || got >= rawMax - 1e-9) return max;
    return Math.max(1, Math.min(max - 1, Math.round(got / rawMax * max)));
  }
  function each(doc, fn) { ((doc && doc.pages) || []).forEach(function (pg, i) { ((pg && pg.parts) || []).forEach(function (pt) { ((pt && pt.items) || []).forEach(function (it) { fn(it, pt, i); }); }); }); }
  function isEssay(it, pt) { return it.type === 'essay' || (pt && pt.kind) === 'essay' || Array.isArray(it.rubric); }
  function sheetWeights(doc) { var l = []; each(doc, function (it, pt) { l.push({ points: it.points, essay: isEssay(it, pt) }); }); return weights(l); }
  /* 시험지·답지 한 장을 100점 기준으로 바꾼 사본 */
  function to100(doc) {
    var w = sheetWeights(doc), total = 0;
    each(doc, function (it) { total += n0(it.points); });
    if (!total || Math.abs(total - 100) < 1e-6) return doc;
    var c = JSON.parse(JSON.stringify(doc)), k = 0;
    each(c, function (it) {
      it.points = w[k++];
      if (Array.isArray(it.rubric) && it.rubric.length) { var r = split(it.rubric.map(function (x) { return n0(x && x.points); }), it.points); it.rubric.forEach(function (x, i) { if (x) x.points = r[i]; }); }
    });
    c.points = 100;
    return c;
  }
  root.GNS_PTS = { weights: weights, sheetWeights: sheetWeights, split: split, part: part, to100: to100, isEssay: isEssay };
})(typeof window !== 'undefined' ? window : globalThis);
