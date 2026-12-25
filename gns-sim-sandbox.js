/* 🧪 GNS 시뮬레이션 모드 (주소 끝에 ?sim=1) — 실제 원생 자료와 완전히 분리한다.
   · gns- · gns_ 로 시작하는 저장소(localStorage·sessionStorage·IndexedDB)는 모두 "gnssim:" 앞머리를 붙인 별도 칸을 쓴다.
   · Supabase 표(gns_state 등) 읽기·쓰기는 막는다 → 실제 명부·출석·인쇄 대기와 섞이지 않는다.
   · gns-grade 는 AI 채점(grade)·정답표 읽기만 통과시키고, 보관함 저장(archive-add)·글씨 견본 등은 막는다.
   · ?sim=1 이 없으면 아무것도 하지 않는다. */
(function () {
  var on = /[?&]sim=1(&|$)/.test(location.search);
  if (!on) return;
  window.GNS_SIM = true;
  var SIM_PAGES = /^(report|exam-zone|world|math-3d|coin-shop|shop-proto|my-report|lab|roster)\.html/;
  var P = "gnssim:";
  function map(k) { k = String(k); return /^gns[-_]/.test(k) ? P + k : k; }
  try {
    var S = Storage.prototype, g = S.getItem, s = S.setItem, r = S.removeItem;
    S.getItem = function (k) { return g.call(this, map(k)); };
    S.setItem = function (k, v) { return s.call(this, map(k), v); };
    S.removeItem = function (k) { return r.call(this, map(k)); };
  } catch (e) { }
  try {
    var F = IDBFactory.prototype, io = F.open, del = F.deleteDatabase;
    F.open = function (n, v) { n = /^gns/.test(String(n)) ? P + n : n; return v === undefined ? io.call(this, n) : io.call(this, n, v); };
    F.deleteDatabase = function (n) { return del.call(this, /^gns/.test(String(n)) ? P + n : n); };
  } catch (e) { }
  function fake(obj) { return Promise.resolve(new Response(JSON.stringify(obj), { status: 200, headers: { "Content-Type": "application/json" } })); }
  var f0 = window.fetch.bind(window);
  window.fetch = function (u, o) {
    var url = String((u && u.url) || u || "");
    if (/supabase\.co\/rest\/v1\//.test(url)) return fake([]);
    if (/supabase\.co\/functions\/v1\//.test(url)) {
      if (!/\/gns-grade(\?|$)/.test(url)) return fake({ ok: true, sim: true });
      if (o && typeof o.body === "string") {
        try {
          var b = JSON.parse(o.body), a = String(b.action || "grade");
          if (a === "grade") {
            b.dual = false; b.use_handwriting = false;
            o = Object.assign({}, o, { body: JSON.stringify(b) });
          } else if (a === "claude-grade" && window.__GNS_GT) {
            /* 채점 점검 화면(grade-check.html) — 채점만 해 보고 저장은 하지 않는다 */
          } else if (!/^(key-plan|key-list|sheet-list|sheet-get)$/.test(a)) {
            return fake({ ok: true, sim: true, items: [] });
          }
        } catch (e) { }
      }
    }
    return f0(u, o);
  };
  if (navigator.sendBeacon) navigator.sendBeacon = function () { return true; };
  document.addEventListener("DOMContentLoaded", function () {
    var b = document.createElement("div");
    b.id = "simBadge";
    b.innerHTML = "🧪 실험 공간 — 가상 학생 전용 · 실제 원생·클라우드와 분리됨 · <a href=\"lab.html?sim=1\" style=\"color:#FFE27A;pointer-events:auto\">실험실로</a>";
    b.style.cssText = "position:fixed;left:50%;top:0;transform:translateX(-50%);z-index:2147483600;background:#5B2B9E;color:#fff;" +
      "font:800 12px/1.2 system-ui,'Malgun Gothic',sans-serif;padding:5px 12px;border-radius:0 0 10px 10px;box-shadow:0 4px 14px rgba(0,0,0,.3);pointer-events:none;white-space:nowrap;max-width:96vw;overflow:hidden;text-overflow:ellipsis";
    document.body.appendChild(b);
    document.querySelectorAll('a[href]').forEach(function (a) {
      var h = a.getAttribute("href") || "";
      if (SIM_PAGES.test(h) && !/sim=1/.test(h)) a.setAttribute("href", h + (h.indexOf("?") < 0 ? "?" : "&") + "sim=1");
    });
  });
  /* 나중에 그려지는 메뉴(gns-nav 등)도 — 누르는 순간 ?sim=1 을 붙여 실험 공간 밖으로 새지 않게 */
  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest("a[href]") : null; if (!a) return;
    var h = a.getAttribute("href") || "";
    if (SIM_PAGES.test(h) && !/sim=1/.test(h)) a.setAttribute("href", h + (h.indexOf("?") < 0 ? "?" : "&") + "sim=1");
  }, true);
  /* location.href 로 옮겨 가는 화면도 */
  window.GNS_SIM_URL = function (h) { h = String(h || ""); return (SIM_PAGES.test(h) && !/sim=1/.test(h)) ? h + (h.indexOf("?") < 0 ? "?" : "&") + "sim=1" : h; };
})();
