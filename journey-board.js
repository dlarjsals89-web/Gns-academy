/* =====================================================================
   🧭 한눈에 보기 — 102단원 여정 판 (math-3d.html 전용 · 2026-12-09)

   처음 취지 네 가지를 한 화면에 모은다.
     ① 전체 과정   — 12개 학년·과정의 102단원을 스크롤 없이 한 판에
     ② 연관 단원   — 단원을 누르면 선수·후속 계보가 선으로 이어진다 (평소엔 전체 연결이 옅게)
     ③ 시험 → 반영 — 통과한 단계만큼 타일이 차오르고, 최근 통과는 반짝인다
     ④ 내 업적     — 정복 단원 · 도장 · 통과 시험 · 위인 · 펫 · 코인
     ⑤ 경쟁        — '내 위치 공개'를 켠 학생끼리만 서로의 위치·순위가 보인다 (기본 꺼짐)

   · 3D 엔진은 건드리지 않는다 — window.GNS_MAP 공개 API 만 읽는다
   · 좁은 화면에서는 층 이동 패널을 접어 섬이 가려지지 않게 한다
   ===================================================================== */
(function () {
  'use strict';

  var NEW_MS = 72 * 3600 * 1000;       /* '최근 통과' 반짝임 — 3일 */
  var WEEK_MS = 7 * 24 * 3600 * 1000;
  var root = null, openBtn = null, sel = null, showWeb = true, lastSig = '', pollT = 0, lastModel = null;

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function M() { return window.GNS_MAP; }

  /* ------------------------------------------------------------------
     스타일
     ------------------------------------------------------------------ */
  var CSS = [
    '#jb-open{position:fixed;left:14px;top:calc(var(--top-actual,var(--top-h,56px)) + 50px);z-index:11;appearance:none;cursor:pointer;',
    'display:flex;align-items:center;gap:7px;padding:8px 13px 8px 10px;border-radius:999px;font:inherit;font-size:12.5px;font-weight:800;letter-spacing:-.02em;',
    'color:#06202A;background:linear-gradient(160deg,#8FF3FF,#22D3EE);border:1px solid rgba(255,255,255,.35);box-shadow:0 8px 22px rgba(34,211,238,.32)}',
    '#jb-open small{font-size:10px;font-weight:800;opacity:.7}',
    '#jb-open:active{transform:translateY(1px)}',
    'body.card-open #jb-open,body.tier-open #jb-open,body.drawer-open #jb-open{display:none}',
    '@media (max-width:820px){#jb-open{left:8px;top:calc(var(--top-actual,var(--top-h,56px)) + 8px);padding:7px 11px 7px 9px;font-size:12px}}',

    '#jb{position:fixed;inset:0;z-index:8000;display:none;flex-direction:column;color:#E6F6FF;',
    'background:radial-gradient(120% 80% at 50% 0%,rgba(24,44,84,.96),rgba(4,9,22,.985));backdrop-filter:blur(6px);font-size:12px}',
    '#jb.on{display:flex}',
    '#jb *{box-sizing:border-box}',
    '.jb-head{flex:0 0 auto;display:flex;align-items:center;gap:10px;padding:10px 14px;border-bottom:1px solid rgba(120,200,230,.16)}',
    '.jb-head h2{margin:0;font-size:15px;font-weight:850;letter-spacing:-.03em;flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.jb-head h2 em{font-style:normal;font-size:11px;font-weight:700;color:#8FD8EA;margin-left:6px}',
    '.jb-btn{appearance:none;cursor:pointer;font:inherit;font-size:11.5px;font-weight:800;color:#CFEFFA;background:rgba(12,28,44,.7);',
    'border:1px solid rgba(120,200,230,.28);border-radius:9px;padding:7px 10px;white-space:nowrap}',
    '.jb-btn.on{color:#06202A;background:#22D3EE;border-color:transparent}',
    '.jb-btn.x{width:34px;padding:7px 0;font-size:14px}',
    '.jb-body{flex:1 1 auto;min-height:0;overflow:auto;padding:10px 14px 12px;display:flex;flex-direction:column;gap:10px;overscroll-behavior:contain}',

    /* 업적 */
    '.jb-me{display:flex;gap:12px;align-items:center;padding:10px 12px;border-radius:14px;background:linear-gradient(160deg,rgba(255,201,77,.10),rgba(34,211,238,.06));border:1px solid rgba(255,214,128,.22)}',
    '.jb-me.guest{background:rgba(12,28,44,.5);border-color:rgba(120,200,230,.18);color:#A9CFDD;font-weight:700}',
    '.jb-av{flex:0 0 auto;width:46px;height:60px;border-radius:10px;background:rgba(0,0,0,.25);overflow:hidden;display:flex;align-items:flex-end;justify-content:center}',
    '.jb-av canvas{width:46px;height:auto;display:block}',
    '.jb-me-main{flex:1;min-width:0}',
    '.jb-me-top{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}',
    '.jb-me-top b{font-size:15px;font-weight:850;letter-spacing:-.03em}',
    '.jb-me-top .big{font-size:20px;font-weight:900;color:#FFD980;font-variant-numeric:tabular-nums;letter-spacing:-.02em}',
    '.jb-me-top .big small{font-size:11px;font-weight:800;color:#C9B37A}',
    '.jb-me-top .wk{font-size:10.5px;font-weight:800;color:#7CF0B5}',
    '.jb-bar{height:6px;border-radius:6px;background:rgba(255,255,255,.08);overflow:hidden;margin:6px 0 7px}',
    '.jb-bar i{display:block;height:100%;border-radius:6px;background:linear-gradient(90deg,#22D3EE,#FFD980)}',
    '.jb-chips{display:flex;gap:5px;flex-wrap:wrap}',
    '.jb-chip{display:inline-flex;align-items:center;gap:4px;padding:4px 8px;border-radius:999px;font-size:10.5px;font-weight:800;background:rgba(6,16,30,.6);border:1px solid rgba(120,200,230,.18);white-space:nowrap}',
    '.jb-chip b{color:#FFE9A8;font-variant-numeric:tabular-nums}',
    '.jb-log{margin-top:6px;font-size:10.5px;color:#9CC9D8;font-weight:700;display:flex;gap:10px;flex-wrap:wrap}',
    '.jb-log span b{color:#7CF0B5}',

    /* 경쟁 */
    '.jb-race{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:8px 10px;border-radius:12px;background:rgba(12,28,44,.5);border:1px solid rgba(120,200,230,.16)}',
    '.jb-sw{display:inline-flex;align-items:center;gap:7px;cursor:pointer;font-weight:800;font-size:11.5px;white-space:nowrap}',
    '.jb-sw input{position:absolute;opacity:0;pointer-events:none}',
    '.jb-sw i{width:34px;height:20px;border-radius:20px;background:rgba(255,255,255,.14);position:relative;transition:.18s;flex:0 0 auto}',
    '.jb-sw i:after{content:"";position:absolute;left:2px;top:2px;width:16px;height:16px;border-radius:50%;background:#DDEFF6;transition:.18s}',
    '.jb-sw input:checked + i{background:#22D3EE}',
    '.jb-sw input:checked + i:after{left:16px;background:#fff}',
    '.jb-sw input:focus-visible + i{box-shadow:0 0 0 2px #fff}',
    '.jb-race .note{font-size:10.5px;color:#8FB8C8;font-weight:700;flex:1;min-width:140px}',
    '.jb-rank{display:flex;gap:5px;flex-wrap:wrap;flex:1 1 100%}',
    '.jb-rk{display:inline-flex;align-items:center;gap:5px;padding:4px 9px 4px 5px;border-radius:999px;font-size:10.5px;font-weight:800;background:rgba(6,16,30,.6);border:1px solid rgba(192,132,252,.3);cursor:pointer;appearance:none;color:inherit;font-family:inherit}',
    '.jb-rk .n{width:17px;height:17px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:9.5px;background:#C084FC;color:#1B0B2E;font-weight:900}',
    '.jb-rk.me{border-color:#FFD980}.jb-rk.me .n{background:#FFD980;color:#2A1D00}',
    '.jb-rk.pick{box-shadow:0 0 0 2px #C084FC}',
    '.jb-rk b{color:#FFE9A8;font-variant-numeric:tabular-nums}',

    /* 판 */
    '.jb-board{position:relative;display:flex;flex-direction:column;gap:5px;padding:2px 0}',
    '.jb-board svg{position:absolute;left:0;top:0;pointer-events:none;overflow:visible;z-index:1}',
    '.jb-goal{display:flex;align-items:center;gap:8px;font-size:10px;font-weight:900;letter-spacing:.08em;color:#FFD980;margin:1px 0}',
    '.jb-goal:before,.jb-goal:after{content:"";flex:1;height:1px;background:linear-gradient(90deg,transparent,rgba(255,217,128,.55),transparent)}',
    '.jb-row{display:flex;align-items:stretch;gap:6px;position:relative}',
    '.jb-lab{flex:0 0 74px;display:flex;flex-direction:column;justify-content:center;padding:2px 8px;border-radius:9px;background:rgba(12,28,44,.55);border:1px solid rgba(120,200,230,.14);cursor:pointer;appearance:none;color:inherit;font:inherit;text-align:left}',
    '.jb-lab b{font-size:11.5px;font-weight:850;letter-spacing:-.03em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.jb-lab small{font-size:9.5px;font-weight:800;color:#8FD8EA;font-variant-numeric:tabular-nums}',
    '.jb-lab.full{border-color:rgba(255,217,128,.5)}.jb-lab.full small{color:#FFD980}',
    '.jb-lab.out b{color:#D8B4FE}',
    '.jb-tiles{flex:1;min-width:0;display:flex;gap:4px}',
    '.jb-t{position:relative;z-index:2;flex:1 1 0;min-width:0;max-width:118px;height:38px;appearance:none;cursor:pointer;font:inherit;color:#CFE6F0;',
    'border-radius:8px;border:1px solid rgba(120,200,230,.20);border-top:3px solid var(--dc,#22D3EE);background:rgba(8,20,36,.82);padding:2px 4px;overflow:hidden;',
    'display:flex;align-items:center;justify-content:center;text-align:center;transition:opacity .18s,transform .12s,box-shadow .18s}',
    '.jb-t .fill{position:absolute;left:0;right:0;bottom:0;height:0;background:linear-gradient(180deg,rgba(34,211,238,.34),rgba(34,211,238,.14));transition:height .5s}',
    '.jb-t .nm{position:relative;font-size:10px;font-weight:750;line-height:1.15;letter-spacing:-.04em;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;word-break:keep-all}',
    '.jb-t .sh{position:relative;display:none;font-size:8.5px;font-weight:800;letter-spacing:-.06em;white-space:nowrap}',
    '.jb-t.need:after{content:"";position:absolute;right:3px;top:2px;width:4px;height:4px;border-radius:50%;background:#FF8FA3}',
    '.jb-t.act{border-color:#22D3EE;box-shadow:0 0 0 1px rgba(34,211,238,.6) inset}',
    '.jb-t.done{color:#2A1D00;background:linear-gradient(170deg,#FFE9A8,#FFC24B);border-color:#FFD980;font-weight:900}',
    '.jb-t.done .fill{display:none}.jb-t.done .nm,.jb-t.done .sh{font-weight:900}',
    '.jb-t.new{animation:jbNew 1.6s ease-in-out infinite}',
    '@keyframes jbNew{0%,100%{box-shadow:0 0 0 0 rgba(124,240,181,0)}50%{box-shadow:0 0 0 3px rgba(124,240,181,.75),0 0 16px rgba(124,240,181,.55)}}',
    '.jb-board.has-sel .jb-t{opacity:.22}',
    '.jb-board.has-sel .jb-t.anc,.jb-board.has-sel .jb-t.desc{opacity:.72}',
    '.jb-board.has-sel .jb-t.pre,.jb-board.has-sel .jb-t.post,.jb-board.has-sel .jb-t.sel{opacity:1}',
    '.jb-t.pre{box-shadow:0 0 0 2px #38BDF8}.jb-t.post{box-shadow:0 0 0 2px #34D399}',
    '.jb-t.sel{box-shadow:0 0 0 2px #fff,0 0 18px rgba(255,255,255,.5);transform:scale(1.06);z-index:3}',
    '.jb-board.has-rival .jb-t{opacity:.3}.jb-board.has-rival .jb-t.rv{opacity:1;box-shadow:0 0 0 2px #C084FC}',
    '.jb-pin{position:absolute;z-index:4;transform:translate(-50%,-70%);pointer-events:none;display:flex;align-items:center;gap:2px;padding:1px 5px;border-radius:999px;',
    'font-size:9px;font-weight:900;white-space:nowrap;background:#C084FC;color:#1B0B2E;box-shadow:0 2px 8px rgba(0,0,0,.45)}',
    '.jb-pin.me{background:#FFD980;color:#2A1D00}',

    /* 범례 · 안내 바 */
    '.jb-leg{display:flex;gap:10px;flex-wrap:wrap;font-size:10px;font-weight:750;color:#9CC9D8;align-items:center}',
    '.jb-leg i{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:4px;vertical-align:-1px}',
    '.jb-info{flex:0 0 auto;border-top:1px solid rgba(120,200,230,.16);padding:9px 14px calc(9px + env(safe-area-inset-bottom,0px));background:rgba(4,10,22,.9);display:flex;gap:10px;align-items:center;min-height:58px}',
    '.jb-info .t{flex:1;min-width:0}',
    '.jb-info .t b{display:block;font-size:13.5px;font-weight:850;letter-spacing:-.03em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.jb-info .t span{display:block;font-size:10.5px;font-weight:700;color:#9CC9D8;margin-top:2px;line-height:1.35}',
    '.jb-info .t span em{font-style:normal;color:#38BDF8}.jb-info .t span u{text-decoration:none;color:#34D399}',
    '.jb-info .go{flex:0 0 auto;appearance:none;cursor:pointer;font:inherit;font-size:12px;font-weight:850;color:#2A1D00;background:linear-gradient(160deg,#FFE9A8,#FFC24B);border:0;border-radius:10px;padding:10px 12px;white-space:nowrap}',
    '.jb-info.idle .t b{font-size:12px;color:#A9CFDD;font-weight:750;white-space:normal}',

    '@media (max-width:820px){',
    '.jb-head{padding:8px 10px}.jb-body{padding:8px 8px 10px;gap:8px}',
    '.jb-lab{flex-basis:44px;padding:1px 4px}.jb-lab b{font-size:10px}.jb-lab small{font-size:8.5px}',
    '.jb-tiles{gap:3px}.jb-row{gap:4px}',
    '.jb-t{height:28px;border-radius:6px;padding:0 1px;border-top-width:3px}',
    '.jb-t .nm{display:none}.jb-t .sh{display:block}',
    '.jb-me{padding:8px 9px;gap:9px}.jb-me-top .big{font-size:17px}.jb-chip{font-size:10px;padding:3px 7px}',
    '.jb-info{padding-left:10px;padding-right:10px}',
    /* 층 이동 패널 — 폰에서는 접어서 오른쪽 섬을 가리지 않는다 */
    '.floor-jump.fj-min{width:46px;top:auto;bottom:calc(var(--bar-actual,var(--bar-h,62px)) + 52px);transform:none}',
    '.floor-jump.fj-min .fj-panel{display:none}',
    '}',
    '.floor-jump .fj-toggle{display:none;appearance:none;cursor:pointer;font:inherit;font-size:10px;font-weight:850;color:#9FE6F5;align-items:center;justify-content:center;',
    'height:30px;border-radius:11px;background:rgba(8,20,36,.78);border:1px solid rgba(120,200,230,.3)}',
    '@media (max-width:820px){.floor-jump .fj-toggle{display:flex}body.drawer-open .floor-jump .fj-toggle{display:none}}',
    '@media (prefers-reduced-motion:reduce){.jb-t.new{animation:none;box-shadow:0 0 0 2px rgba(124,240,181,.8)}.jb-t,.jb-t .fill{transition:none}}'
  ].join('');

  /* ------------------------------------------------------------------
     데이터 모으기
     ------------------------------------------------------------------ */
  function conqSetOf(s) {
    var m = M(), set = {};
    (s.done || []).forEach(function (id) { if (m.byId[id]) set[id] = 1; });
    Object.keys(s.levels || {}).forEach(function (id) {
      var u = m.byId[id];
      if (u && s.levels[id] >= u.stageCount) set[id] = 1;
    });
    return set;
  }
  function stampsOf(s) {
    var n = 0;
    Object.keys(s.levels || {}).forEach(function (id) { n += s.levels[id] || 0; });
    return n;
  }
  function frontierOf(set) {
    var m = M(), best = null;
    Object.keys(set).forEach(function (id) {
      var u = m.byId[id];
      if (u && (!best || u.index > best.index)) best = u;
    });
    return best;
  }
  function walletOf(id) {
    try { return window.GNS_WALLET ? window.GNS_WALLET.stateOf(id) : null; } catch (e) { return null; }
  }
  function heroName(id) {
    var a = window.GNS_HEROES_108;
    if (Array.isArray(a)) for (var i = 0; i < a.length; i++) if (a[i] && a[i].id === id) return a[i].name || id;
    return id;
  }

  function buildModel() {
    var m = M(), list = [], curId = null;
    try { list = m.students.list(); curId = m.students.current(); } catch (e) {}
    var me = null;
    list.forEach(function (s) { s._set = conqSetOf(s); s._n = Object.keys(s._set).length; s._stamps = stampsOf(s); if (s.id === curId) me = s; });
    var now = Date.now(), fresh = {}, best = {}, passN = 0, weekN = 0, log = [];
    if (me) {
      (me.exams || []).forEach(function (e) {
        var k = e.unit + '|' + e.stage;
        if (best[k] == null || e.score > best[k]) best[k] = e.score;
        if (e.pass) {
          passN++;
          if (now - e.at < NEW_MS) fresh[e.unit] = 1;
          if (now - e.at < WEEK_MS) weekN++;
        }
      });
      log = (me.exams || []).filter(function (e) { return e.pass && m.byId[e.unit]; }).slice(-3).reverse();
    }
    /* 공개한 학생끼리만 — 나도 공개했을 때에만 다른 학생이 보인다 */
    var rivals = [];
    if (me && me.share) {
      rivals = list.filter(function (s) { return s.share && !s.demo; });
      rivals.sort(function (a, b) { return (b._n - a._n) || (b._stamps - a._stamps) || (a.name < b.name ? -1 : 1); });
    }
    var totalStamps = 0;
    m.units.forEach(function (u) { totalStamps += u.stageCount || 0; });
    return { me: me, list: list, rivals: rivals, fresh: fresh, best: best, passN: passN, weekN: weekN, log: log,
             wallet: me ? walletOf(me.id) : null, totalStamps: totalStamps };
  }

  function unitState(u, mo) {
    var m = M(), st = m.statuses ? m.statuses[u.id] : null;
    var lv = mo.me ? ((mo.me.levels || {})[u.id] || 0) : 0;
    var done = mo.me ? !!mo.me._set[u.id] : st === 'done';
    return { done: done, active: !done && (st === 'active' || lv > 0), lv: lv };
  }

  function signature() {
    var m = M(), cur = null, s = '';
    try { cur = m.students.current(); } catch (e) {}
    try {
      m.students.list().forEach(function (x) {
        if (x.id === cur || x.share) s += x.id + ':' + (x.done || []).length + ':' + stampsOf(x) + ':' + (x.share ? 1 : 0) + ':' + (x.exams || []).length + ';';
      });
    } catch (e) {}
    var w = cur ? walletOf(cur) : null;
    if (w) s += '|' + w.coins + ':' + Object.keys(w.owned || {}).length + ':' + (w.pet ? w.pet.lv : '');
    var st = m.statuses || {}, d = 0;
    Object.keys(st).forEach(function (k) { if (st[k] === 'done') d++; });
    return cur + '|' + s + '|' + d;
  }

  /* ------------------------------------------------------------------
     그리기
     ------------------------------------------------------------------ */
  var rivalPick = null;

  function meHTML(mo) {
    var m = M(), me = mo.me;
    if (!me) {
      return '<div class="jb-me guest">👤 학생을 고르면 정복한 단원 · 통과한 시험 · 위인 · 펫이 여기에 쌓여 보입니다. 지금은 전체 교육과정 보기입니다.</div>';
    }
    var total = m.units.length, pct = Math.round(me._n / total * 100);
    var w = mo.wallet || {}, owned = w.owned || {}, ids = Object.keys(owned);
    ids.sort(function (a, b) { return ((owned[b] && owned[b].lv) || 0) - ((owned[a] && owned[a].lv) || 0); });
    var chips = [];
    chips.push('<span class="jb-chip">🏅 도장 <b>' + me._stamps + '</b>/' + mo.totalStamps + '</span>');
    chips.push('<span class="jb-chip">📝 통과 시험 <b>' + mo.passN + '</b>회</span>');
    if (ids.length) chips.push('<span class="jb-chip">🦸 위인 <b>' + ids.length + '</b>명 · ' + esc(heroName(ids[0])) + '</span>');
    if (w.pet) chips.push('<span class="jb-chip">' + esc(w.pet.icon || '🐾') + ' ' + esc(w.pet.name || '펫') + ' <b>Lv.' + (+w.pet.lv || 1) + '</b></span>');
    if (w.coins != null) chips.push('<span class="jb-chip">🪙 <b>' + (+w.coins || 0).toLocaleString('ko-KR') + '</b></span>');
    var log = mo.log.map(function (e) {
      var d = new Date(e.at), u = m.byId[e.unit];
      return '<span>' + (d.getMonth() + 1) + '/' + d.getDate() + ' ' + esc(u.name) + ' <b>' + (+e.score || 0) + '점 통과</b></span>';
    }).join('');
    return '<div class="jb-me"><div class="jb-av" id="jb-av"></div><div class="jb-me-main">' +
      '<div class="jb-me-top"><b>' + esc(me.name) + '</b><span class="big">' + me._n + '<small> / ' + total + ' 단원 정복 · ' + pct + '%</small></span>' +
      (mo.weekN ? '<span class="wk">최근 7일 +' + mo.weekN + '단계</span>' : '') + '</div>' +
      '<div class="jb-bar"><i style="width:' + Math.max(pct, me._n ? 2 : 0) + '%"></i></div>' +
      '<div class="jb-chips">' + chips.join('') + '</div>' +
      (log ? '<div class="jb-log">' + log + '</div>' : '') +
      '</div></div>';
  }

  function raceHTML(mo) {
    var me = mo.me;
    if (!me) return '';
    var h = '<div class="jb-race"><label class="jb-sw"><input type="checkbox" id="jb-share"' + (me.share ? ' checked' : '') + '><i></i>🏁 내 위치 공개</label>';
    if (!me.share) {
      h += '<span class="note">켜면 공개한 친구들과 서로의 위치 · 순위가 보입니다. 끄면 나도 안 보이고 친구도 안 보입니다.</span>';
    } else if (mo.rivals.length <= 1) {
      h += '<span class="note">아직 공개한 친구가 없습니다. 친구가 공개하면 여기에 순위가 생깁니다.</span>';
    } else {
      var myIx = -1;
      mo.rivals.forEach(function (s, i) { if (s.id === me.id) myIx = i; });
      var gap = myIx > 0 ? (mo.rivals[myIx - 1]._n - me._n) : 0;
      h += '<span class="note">' + mo.rivals.length + '명 중 <b style="color:#FFD980">' + (myIx + 1) + '위</b>' +
        (myIx > 0 ? ' · 앞 친구까지 ' + (gap > 0 ? gap + '단원' : '도장 차이') : ' · 선두') + ' — 이름을 누르면 그 친구가 정복한 단원이 보입니다</span>';
      h += '<div class="jb-rank">' + mo.rivals.map(function (s, i) {
        return '<button type="button" class="jb-rk' + (s.id === me.id ? ' me' : '') + (rivalPick === s.id ? ' pick' : '') + '" data-rv="' + esc(s.id) + '">' +
          '<span class="n">' + (i + 1) + '</span>' + esc(s.name) + ' <b>' + s._n + '</b></button>';
      }).join('') + '</div>';
    }
    return h + '</div>';
  }

  function boardHTML(mo) {
    var m = M(), dom = {};
    (m.domains || []).forEach(function (d) { dom[d.id] = d; });
    var tiers = m.tiers.slice().reverse(), h = '', goalDone = false;
    tiers.forEach(function (t) {
      var us = m.units.filter(function (u) { return u.tier === t.id; });
      if (!us.length) return;
      if (t.exam && !goalDone) { goalDone = true; h += '<div class="jb-goal">🏆 2028 수능 완주선</div>'; }
      var doneN = 0;
      var tiles = us.map(function (u) {
        var s = unitState(u, mo); if (s.done) doneN++;
        var d = dom[u.domain] || {};
        var cls = 'jb-t' + (s.done ? ' done' : s.active ? ' act' : '') + (u.need ? ' need' : '') + (mo.fresh[u.id] ? ' new' : '');
        var fill = s.done ? 100 : Math.round(s.lv / (u.stageCount || 3) * 100);
        var nm = String(u.name || '');
        return '<button type="button" class="' + cls + '" data-id="' + esc(u.id) + '" style="--dc:' + esc(d.color || '#22D3EE') + '" title="' + esc(nm) + '" aria-label="' + esc(t.label + ' ' + nm) + '">' +
          '<span class="fill" style="height:' + fill + '%"></span><span class="nm">' + esc(nm) + '</span><span class="sh">' + esc(nm.replace(/\s/g, '').slice(0, 2)) + '</span></button>';
      }).join('');
      h += '<div class="jb-row"><button type="button" class="jb-lab' + (doneN === us.length ? ' full' : '') + (t.exam ? '' : ' out') + '" data-tier="' + esc(t.id) + '" title="' + esc(t.label) + ' 도시로 가기">' +
        '<b>' + esc(t.short || t.label) + '</b><small>' + doneN + '/' + us.length + '</small></button><div class="jb-tiles">' + tiles + '</div></div>';
    });
    return h;
  }

  function chainOf(id) {
    var m = M(), up = {}, down = {}, st, c;
    st = (m.byId[id].prereqs || []).slice();
    while (st.length) { c = st.pop(); if (up[c] || !m.byId[c]) continue; up[c] = 1; (m.byId[c].prereqs || []).forEach(function (p) { if (!up[p]) st.push(p); }); }
    st = (m.byId[id].postreqs || []).slice();
    while (st.length) { c = st.pop(); if (down[c] || !m.byId[c]) continue; down[c] = 1; (m.byId[c].postreqs || []).forEach(function (p) { if (!down[p]) st.push(p); }); }
    return { up: up, down: down };
  }

  function infoHTML(mo) {
    var m = M();
    if (!sel || !m.byId[sel]) {
      return '<div class="t"><b>단원을 누르면 필요한 선수 단원(파랑)과 이어지는 후속 단원(초록)이 선으로 이어집니다. 금색은 정복, 차오르는 칸은 통과한 단계입니다.</b></div>';
    }
    var u = m.byId[sel], s = unitState(u, mo), t = null, dom = null;
    m.tiers.forEach(function (x) { if (x.id === u.tier) t = x; });
    (m.domains || []).forEach(function (d) { if (d.id === u.domain) dom = d; });
    var ch = chainOf(sel);
    var stat = s.done ? '정복 완료 👑' : (mo.me ? (s.lv + '/' + u.stageCount + '단계 통과') : (s.active ? '진행 중' : '남은 단원'));
    var sc = [];
    if (mo.me) (u.stageIds || []).forEach(function (k) { var b = mo.best[u.id + '|' + k]; if (b != null) sc.push(b + '점'); });
    return '<div class="t"><b>' + esc((t ? t.label + ' · ' : '') + u.name) + '</b>' +
      '<span>' + esc(dom ? dom.name : '') + ' · ' + stat + (sc.length ? ' · 최고 ' + sc.join('/') : '') +
      ' · <em>선수 ' + (u.prereqs || []).length + ' (계보 ' + Object.keys(ch.up).length + ')</em> · <u>후속 ' + (u.postreqs || []).length + ' (계보 ' + Object.keys(ch.down).length + ')</u></span></div>' +
      '<button type="button" class="go" id="jb-go">3D에서 보기</button>';
  }

  function drawLinks() {
    if (!root) return;
    var board = root.querySelector('.jb-board'), svg = board && board.querySelector('svg');
    if (!svg) return;
    var m = M(), br = board.getBoundingClientRect(), pos = {};
    board.querySelectorAll('.jb-t').forEach(function (el) {
      var r = el.getBoundingClientRect();
      pos[el.dataset.id] = { x: r.left - br.left + r.width / 2, t: r.top - br.top, b: r.bottom - br.top, el: el };
    });
    svg.setAttribute('width', board.scrollWidth); svg.setAttribute('height', board.scrollHeight);
    var ch = sel && m.byId[sel] ? chainOf(sel) : null, inSet = null, paths = '';
    if (ch) { inSet = {}; inSet[sel] = 1; Object.keys(ch.up).forEach(function (k) { inSet[k] = 1; }); Object.keys(ch.down).forEach(function (k) { inSet[k] = 1; }); }
    function path(a, b, color, w, op) {
      var p = pos[a], q = pos[b]; if (!p || !q) return;
      var d;
      if (Math.abs(p.t - q.t) < 4) {                    /* 같은 학년 — 위로 살짝 휘는 호 */
        var lift = Math.min(16, 6 + Math.abs(p.x - q.x) * 0.08);
        d = 'M' + p.x.toFixed(1) + ',' + p.t.toFixed(1) + ' C' + p.x.toFixed(1) + ',' + (p.t - lift).toFixed(1) + ' ' + q.x.toFixed(1) + ',' + (q.t - lift).toFixed(1) + ' ' + q.x.toFixed(1) + ',' + q.t.toFixed(1);
      } else {
        var lowIsP = p.t > q.t, y1 = lowIsP ? p.t : p.b, y2 = lowIsP ? q.b : q.t, mid = (y1 + y2) / 2;
        d = 'M' + p.x.toFixed(1) + ',' + y1.toFixed(1) + ' C' + p.x.toFixed(1) + ',' + mid.toFixed(1) + ' ' + q.x.toFixed(1) + ',' + mid.toFixed(1) + ' ' + q.x.toFixed(1) + ',' + y2.toFixed(1);
      }
      paths += '<path d="' + d + '" fill="none" stroke="' + color + '" stroke-width="' + w + '" stroke-opacity="' + op + '" stroke-linecap="round"/>';
    }
    m.edges.forEach(function (e) {
      if (!ch) { if (showWeb && !rivalPick) path(e.a, e.b, '#7FD9F0', 1, 0.20); return; }
      if (!inSet[e.a] || !inSet[e.b]) return;
      var direct = e.a === sel || e.b === sel;
      var upSide = e.b === sel || !!ch.up[e.b];
      path(e.a, e.b, upSide ? '#38BDF8' : '#34D399', direct ? 2.4 : 1.1, direct ? 0.95 : 0.42);
    });
    svg.innerHTML = paths;

    /* 위치 핀 — 나(⭐)와 공개한 친구들의 가장 앞선 정복 단원 */
    board.querySelectorAll('.jb-pin').forEach(function (x) { x.remove(); });
    var mo = lastModel; if (!mo || !mo.me) return;
    var who = mo.rivals.length ? mo.rivals : [mo.me], stack = {};
    who.forEach(function (s) {
      var f = frontierOf(s._set); if (!f || !pos[f.id]) return;
      var k = stack[f.id] = (stack[f.id] || 0) + 1, p = pos[f.id];
      var pin = document.createElement('span');
      pin.className = 'jb-pin' + (s.id === mo.me.id ? ' me' : '');
      pin.textContent = (s.id === mo.me.id ? '⭐ ' : '') + s.name;
      pin.style.left = p.x + 'px'; pin.style.top = (p.t - (k - 1) * 13) + 'px';
      board.appendChild(pin);
    });
  }

  function applySel() {
    if (!root) return;
    var m = M(), board = root.querySelector('.jb-board');
    var ch = sel && m.byId[sel] ? chainOf(sel) : null, u = ch ? m.byId[sel] : null;
    var rv = null;
    if (rivalPick && lastModel) lastModel.rivals.forEach(function (s) { if (s.id === rivalPick) rv = s; });
    board.classList.toggle('has-sel', !!ch);
    board.classList.toggle('has-rival', !ch && !!rv);
    board.querySelectorAll('.jb-t').forEach(function (el) {
      var id = el.dataset.id;
      el.classList.toggle('sel', !!ch && id === sel);
      el.classList.toggle('pre', !!ch && u.prereqs.indexOf(id) >= 0);
      el.classList.toggle('post', !!ch && u.postreqs.indexOf(id) >= 0);
      el.classList.toggle('anc', !!ch && !!ch.up[id]);
      el.classList.toggle('desc', !!ch && !!ch.down[id]);
      el.classList.toggle('rv', !ch && !!rv && !!rv._set[id]);
    });
    var info = root.querySelector('.jb-info');
    info.className = 'jb-info' + (ch ? '' : ' idle');
    info.innerHTML = infoHTML(lastModel);
    drawLinks();
  }

  function render() {
    if (!root) return;
    var m = M(), mo = lastModel = buildModel();
    if (sel && !m.byId[sel]) sel = null;
    if (rivalPick && !mo.rivals.some(function (s) { return s.id === rivalPick; })) rivalPick = null;
    var body = root.querySelector('.jb-body'), keep = body.scrollTop;
    body.innerHTML = meHTML(mo) + raceHTML(mo) +
      '<div class="jb-board"><svg aria-hidden="true"></svg>' + boardHTML(mo) + '</div>' +
      '<div class="jb-leg"><span><i style="background:#FFC24B"></i>정복</span><span><i style="background:rgba(34,211,238,.5)"></i>통과한 단계만큼 차오름</span>' +
      '<span><i style="background:#7CF0B5"></i>최근 3일 통과</span><span><i style="background:#FF8FA3;border-radius:50%"></i>수능 필수</span>' +
      (m.domains || []).map(function (d) { return '<span><i style="background:' + esc(d.color) + ';height:3px;vertical-align:3px"></i>' + esc(d.name) + '</span>'; }).join('') + '</div>';
    body.scrollTop = keep;
    if (mo.me && window.GNS_AVATAR) {
      try {
        var cv = window.GNS_AVATAR.canvas(mo.me.avatar, 132, 176), box = body.querySelector('#jb-av');
        if (cv && box) box.appendChild(cv);
      } catch (e) {}
    }
    root.querySelector('#jb-web').classList.toggle('on', showWeb);
    applySel();
    lastSig = signature();
  }

  /* ------------------------------------------------------------------
     열기 · 닫기 · 이벤트
     ------------------------------------------------------------------ */
  function open(id) {
    if (!root) mount();
    sel = (id && M().byId[id]) ? id : (M().state && M().state.selected) || null;
    rivalPick = null;
    root.classList.add('on');
    root.setAttribute('aria-hidden', 'false');
    render();
    requestAnimationFrame(drawLinks);
    clearInterval(pollT);
    pollT = setInterval(function () { if (isOpen() && signature() !== lastSig) render(); }, 1200);
    var x = root.querySelector('#jb-close'); if (x) x.focus();
  }
  function close() {
    if (!root) return;
    root.classList.remove('on');
    root.setAttribute('aria-hidden', 'true');
    clearInterval(pollT);
    if (openBtn) openBtn.focus();
  }
  function isOpen() { return !!root && root.classList.contains('on'); }

  function mount() {
    root = document.createElement('section');
    root.id = 'jb';
    root.setAttribute('role', 'dialog');
    root.setAttribute('aria-modal', 'true');
    root.setAttribute('aria-label', '한눈에 보기 — 102단원 여정 판');
    root.setAttribute('aria-hidden', 'true');
    root.innerHTML = '<div class="jb-head"><h2>🧭 한눈에 보기<em>' + M().units.length + '단원 · 아래에서 위로 올라갑니다</em></h2>' +
      '<button type="button" class="jb-btn" id="jb-web" title="전체 연결선 켜기/끄기">🔗 전체 연결</button>' +
      '<button type="button" class="jb-btn x" id="jb-close" aria-label="닫기">✕</button></div>' +
      '<div class="jb-body"></div><div class="jb-info idle"></div>';
    document.body.appendChild(root);

    root.addEventListener('click', function (e) {
      var t = e.target.closest('.jb-t');
      if (t) { rivalPick = null; sel = (sel === t.dataset.id) ? null : t.dataset.id; syncRank(); applySel(); return; }
      if (e.target.closest('#jb-close')) { close(); return; }
      if (e.target.closest('#jb-web')) { showWeb = !showWeb; root.querySelector('#jb-web').classList.toggle('on', showWeb); drawLinks(); return; }
      if (e.target.closest('#jb-go')) { var id = sel; close(); try { M().select(id); } catch (er) {} return; }
      var rk = e.target.closest('.jb-rk');
      if (rk) { sel = null; rivalPick = (rivalPick === rk.dataset.rv) ? null : rk.dataset.rv; syncRank(); applySel(); return; }
      var lab = e.target.closest('.jb-lab');
      if (lab) { close(); try { M().tier(lab.dataset.tier); } catch (er) {} return; }
      if (e.target.closest('.jb-board') && sel) { sel = null; applySel(); }
    });
    root.addEventListener('change', function (e) {
      if (e.target && e.target.id === 'jb-share') {
        try { M().students.setShare(e.target.checked); } catch (er) {}
        render();
      }
    });
    window.addEventListener('resize', function () { if (isOpen()) drawLinks(); });
  }
  function syncRank() {
    root.querySelectorAll('.jb-rk').forEach(function (b) { b.classList.toggle('pick', b.dataset.rv === rivalPick); });
  }

  function init() {
    var st = document.createElement('style');
    st.id = 'jb-style'; st.textContent = CSS;
    document.head.appendChild(st);

    openBtn = document.createElement('button');
    openBtn.type = 'button'; openBtn.id = 'jb-open';
    openBtn.title = '102단원 · 연관 단원 · 내 업적을 한 화면에 (단축키 O)';
    openBtn.innerHTML = '🧭 한눈에 보기 <small>' + M().units.length + '단원</small>';
    openBtn.addEventListener('click', function () { open(); });
    document.body.appendChild(openBtn);

    document.addEventListener('keydown', function (e) {
      var tag = (e.target && e.target.tagName) || '';
      if (/INPUT|TEXTAREA|SELECT/.test(tag) || e.ctrlKey || e.metaKey || e.altKey) return;
      if (isOpen() && e.key === 'Escape') { e.stopPropagation(); if (sel || rivalPick) { sel = null; rivalPick = null; syncRank(); applySel(); } else close(); }
      else if (!isOpen() && (e.key === 'o' || e.key === 'O')) open();
    }, true);

    /* 폰 — 층 이동 패널을 접어 오른쪽 섬을 가리지 않게 (↑↓ 는 그대로) */
    var rail = document.getElementById('floor-jump');
    if (rail && !rail.querySelector('.fj-toggle')) {
      var tg = document.createElement('button');
      tg.type = 'button'; tg.className = 'fj-toggle'; tg.setAttribute('aria-label', '층 목록 펼치기/접기');
      var paint = function () { var min = rail.classList.contains('fj-min'); tg.textContent = min ? '층 ☰' : '접기 ✕'; tg.setAttribute('aria-expanded', String(!min)); };
      if (window.innerWidth <= 820) rail.classList.add('fj-min');
      tg.addEventListener('click', function (e) { e.stopPropagation(); rail.classList.toggle('fj-min'); paint(); });
      rail.addEventListener('click', function (e) { if (e.target.closest('.fj') && window.innerWidth <= 820) { rail.classList.add('fj-min'); paint(); } });
      rail.insertBefore(tg, rail.firstChild);
      paint();
    }

    window.GNS_BOARD = { open: open, close: close, isOpen: isOpen, render: render,
      state: function () { return { sel: sel, rival: rivalPick, web: showWeb }; } };
  }

  var tries = 0;
  (function wait() {
    if (window.GNS_MAP && window.GNS_MAP.units && window.GNS_MAP.students && document.body) { init(); return; }
    if (++tries < 200) setTimeout(wait, 100);
  })();
})();
