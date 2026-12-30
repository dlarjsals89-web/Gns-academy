/* ✏️ 채점된 시험지 위에 펜으로 다시 풀기 (2026-12-30 원장님)
   GnsPen.open({ key, title, pages: [{ src, marked, svg(ratio) }], start })
     src = 채점 표시가 없는 사진 · marked = 채점 표시까지 그려진 사진(있으면) · svg = 사진 위에 얹을 채점 표시
   · 펜(S펜·애플펜슬)은 쓰기, 손가락은 밀어서 이동. 펜이 없는 기기는 ‘손가락으로 쓰기’를 켠다
   · 사진 아래에 하얀 풀이 칸이 있다 · 쓴 것은 이 기기에만 저장된다(점수·성적표·원본 사진은 바뀌지 않는다) */
(function () {
  'use strict';
  var PAD = 0.75;                       /* 풀이 칸 높이 = 사진 너비의 75% */
  var COLORS = [['파랑', '#1746d1'], ['검정', '#111111'], ['초록', '#0a8a3a']];
  var db = null;
  function store(mode, fn) {
    return new Promise(function (ok) {
      function go() {
        try {
          var tx = db.transaction('ink', mode), rq = fn(tx.objectStore('ink'));
          tx.oncomplete = function () { ok(rq && rq.result); };
          tx.onerror = tx.onabort = function () { ok(null); };
        } catch (e) { ok(null); }
      }
      if (db) return go();
      try {
        var r = indexedDB.open('gns-pen', 1);
        r.onupgradeneeded = function () { r.result.createObjectStore('ink'); };
        r.onsuccess = function () { db = r.result; go(); };
        r.onerror = function () { ok(null); };
      } catch (e) { ok(null); }
    });
  }
  var V = null, S = null;
  function build() {
    var st = document.createElement('style');
    st.textContent = '#gnsPen{position:fixed;inset:0;z-index:10050;background:#dfe5ec;display:none;flex-direction:column;font:700 15px/1.3 system-ui,"Noto Sans KR",sans-serif;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}' +
      '#gnsPen .gp-top{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:8px 10px;background:#15324a;color:#fff}' +
      '#gnsPen .gp-t{flex:1 1 140px;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
      '#gnsPen button{min-height:42px;min-width:42px;padding:4px 12px;border-radius:10px;border:0;background:#34506B;color:#fff;font:800 15px/1.2 inherit;cursor:pointer}' +
      '#gnsPen button.on{background:#F6B93B;color:#3d2600}#gnsPen .gp-x{background:#B3261E}' +
      '#gnsPen .gp-c i{display:block;width:20px;height:20px;border-radius:50%;border:2px solid #fff}#gnsPen .gp-c.on i{border-color:#3d2600}' +
      '#gnsPen .gp-sc{flex:1;overflow:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain}' +
      '#gnsPen .gp-pg{position:relative;margin:0 auto;background:#fff;box-shadow:0 2px 14px rgba(0,0,0,.2)}' +
      '#gnsPen .gp-pic{position:relative}#gnsPen .gp-pic img{display:block;width:100%;pointer-events:none}#gnsPen .gp-pic svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}' +
      '#gnsPen .gp-pad{border-top:2px dashed #9fb3c8;color:#8093a8;font-size:13px;padding:6px 10px;box-sizing:border-box}' +
      '#gnsPen canvas{position:absolute;left:0;top:0;width:100%;height:100%;cursor:crosshair}' +
      '#gnsPen .gp-msg{padding:40px 16px;text-align:center;color:#334}';
    document.head.appendChild(st);
    V = document.createElement('div'); V.id = 'gnsPen'; V.setAttribute('role', 'dialog'); V.setAttribute('aria-label', '시험지 다시 풀기');
    V.innerHTML = '<div class="gp-top"><span class="gp-t"></span><span class="gp-pgs"></span>' +
      COLORS.map(function (c, i) { return '<button type="button" class="gp-c" data-gp="c' + i + '" aria-label="' + c[0] + ' 펜"><i style="background:' + c[1] + '"></i></button>'; }).join('') +
      '<button type="button" data-gp="w">굵기</button><button type="button" data-gp="er">🧽 지우개</button><button type="button" data-gp="un">↩ 되돌리기</button><button type="button" data-gp="cl">모두 지우기</button>' +
      '<button type="button" data-gp="mk">채점 표시</button><button type="button" data-gp="fg">👆 손가락으로 쓰기</button><button type="button" data-gp="z">🔍 확대</button><button type="button" class="gp-x" data-gp="x">닫기</button></div>' +
      '<div class="gp-sc"><div class="gp-pg"><div class="gp-pic"><img alt="시험지"><span class="gp-sv"></span></div><div class="gp-pad">여기는 풀이 칸이에요</div><canvas></canvas></div><div class="gp-msg" hidden></div></div>';
    /* body 에 화면 확대(zoom)가 걸린 앱에서도 펜 자리가 어긋나지 않게 html 바로 아래에 붙인다 */
    document.documentElement.appendChild(V);
    V.addEventListener('click', function (e) { var b = e.target.closest('[data-gp]'); if (b) act(b.getAttribute('data-gp')); });
    var cv = q('canvas');
    cv.addEventListener('pointerdown', down); cv.addEventListener('pointermove', move);
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    cv.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    /* 펜으로 쓸 때는 화면이 밀리지 않게, 손가락일 때는 평소처럼 밀리게 */
    ['touchstart', 'touchmove'].forEach(function (n) {
      cv.addEventListener(n, function (e) {
        if (!S) return;
        var t = e.changedTouches && e.changedTouches[0];
        var pen = S.cur || (t && t.touchType === 'stylus') || Date.now() - S.penAt < 400;
        if ((pen || (S.finger && e.touches.length === 1)) && e.cancelable) e.preventDefault();
      }, { passive: false });
    });
    window.addEventListener('resize', function () { if (S) fit(); });
    window.addEventListener('pagehide', function () { save(true); });
    document.addEventListener('visibilitychange', function () { if (document.hidden) save(true); });
    document.addEventListener('keydown', function (e) { if (S && e.key === 'Escape') act('x'); });
  }
  function q(s) { return V.querySelector(s); }
  function btn(a) { return q('[data-gp="' + a + '"]'); }
  function ink() { return S.ink[S.pg] || (S.ink[S.pg] = []); }
  function paint() {
    q('.gp-t').textContent = '✏️ 다시 풀기 · ' + (S.o.title || '');
    q('.gp-pgs').innerHTML = S.o.pages.length > 1 ? S.o.pages.map(function (p, i) { return '<button type="button" data-gp="p' + i + '"' + (i === S.pg ? ' class="on"' : '') + '>' + (i + 1) + '쪽</button>'; }).join(' ') : '';
    COLORS.forEach(function (c, i) { btn('c' + i).classList.toggle('on', !S.er && S.col === i); });
    btn('er').classList.toggle('on', S.er); btn('w').textContent = '굵기 ' + ['가늘게', '보통', '굵게'][S.w];
    btn('mk').classList.toggle('on', S.mk); btn('mk').textContent = S.mk ? '채점 표시 보임' : '채점 표시 가림';
    btn('fg').classList.toggle('on', S.finger); btn('z').classList.toggle('on', S.z > 1); btn('z').textContent = '🔍 ' + (S.z === 1 ? '확대' : Math.round(S.z * 100) + '%');
  }
  function show() {
    var s = S, pg = s.pg, p = s.o.pages[pg], im = q('img'), src = (s.mk && p.marked) || p.src;
    paint();
    function ready() {
      if (S !== s || s.pg !== pg || !im.naturalWidth) return;
      s.R = im.naturalHeight / im.naturalWidth;
      q('.gp-sv').innerHTML = s.mk && p.svg ? p.svg(s.R) : '';
      q('.gp-msg').hidden = true; q('.gp-pg').style.visibility = ''; fit();
    }
    if (im.getAttribute('src') === src && im.complete && im.naturalWidth) return ready();
    q('.gp-sv').innerHTML = '';
    im.onload = ready;
    im.onerror = function () { if (S !== s) return; q('.gp-pg').style.visibility = 'hidden'; var m = q('.gp-msg'); m.hidden = false; m.textContent = '사진을 불러오지 못했어요. 닫고 다시 열어 주세요.'; };
    im.src = src;
  }
  function fit() {
    if (!S || !S.R) return;
    var W = Math.max(200, Math.min(1000, q('.gp-sc').clientWidth)) * S.z, H = W * (S.R + PAD), cv = q('canvas');
    q('.gp-pg').style.width = W + 'px'; q('.gp-pad').style.height = W * PAD + 'px';
    /* 태블릿 메모리를 넘지 않게 그림판 크기를 1,200만 점으로 제한한다 */
    var d = Math.min(window.devicePixelRatio || 1, 2.5, Math.sqrt(12e6 / (W * H)));
    cv.width = Math.round(W * d); cv.height = Math.round(H * d);
    draw();
  }
  function line(c, k, from) {
    var a = k.p, W = c.canvas.width;
    c.strokeStyle = c.fillStyle = k.c; c.lineCap = c.lineJoin = 'round';
    if (a.length === 3) { c.beginPath(); c.arc(a[0] * W, a[1] * W, k.w * W / 2, 0, 7); c.fill(); return; }
    for (var i = Math.max(3, from || 3); i < a.length; i += 3) {
      c.lineWidth = k.w * W * (0.55 + 0.9 * a[i + 2]);
      c.beginPath(); c.moveTo(a[i - 3] * W, a[i - 2] * W); c.lineTo(a[i] * W, a[i + 1] * W); c.stroke();
    }
  }
  function draw() { var c = q('canvas').getContext('2d'); c.clearRect(0, 0, c.canvas.width, c.canvas.height); ink().forEach(function (k) { line(c, k); }); }
  function pt(e) {
    var r = q('canvas').getBoundingClientRect(), f = function (v) { return Math.round(v * 1e4) / 1e4; };
    return [f((e.clientX - r.left) / r.width), f((e.clientY - r.top) / r.width), Math.round((e.pointerType === 'pen' && e.pressure ? e.pressure : 0.5) * 100) / 100];
  }
  function erase(e) {
    var a = pt(e), rr = 0.014 / Math.sqrt(S.z), L = ink(), hit = false;
    for (var i = L.length - 1; i >= 0; i--) {
      var p = L[i].p;
      for (var j = 0; j < p.length; j += 3) {
        var x0 = p[Math.max(0, j - 3)], y0 = p[Math.max(0, j - 3) + 1], dx = p[j] - x0, dy = p[j + 1] - y0, n = dx * dx + dy * dy;
        var t = n ? Math.max(0, Math.min(1, ((a[0] - x0) * dx + (a[1] - y0) * dy) / n)) : 0;
        if (Math.hypot(x0 + dx * t - a[0], y0 + dy * t - a[1]) < rr) { S.gone.push([i, L[i]]); L.splice(i, 1); hit = true; break; }
      }
    }
    if (hit) draw();
  }
  function down(e) {
    if (!S || S.cur || !S.R) return;
    if (e.pointerType === 'pen') S.penAt = Date.now();
    if (e.pointerType === 'touch' && (!S.finger || Date.now() - S.penAt < 800)) return;   /* 손바닥·손가락은 이동 */
    if (e.pointerType === 'mouse' && e.button) return;
    e.preventDefault();
    try { q('canvas').setPointerCapture(e.pointerId); } catch (x) { }
    S.er1 = S.er || e.button === 5 || (e.buttons & 32) > 0 || (e.pointerType === 'pen' && (e.buttons & 2) > 0);     /* 펜 뒤쪽·옆 단추 = 지우개 */
    S.cur = { id: e.pointerId, touch: e.pointerType === 'touch' }; S.gone = [];
    if (S.er1) { erase(e); return; }
    S.cur.k = { c: COLORS[S.col][1], w: [0.0016, 0.0028, 0.005][S.w], p: pt(e) };
    ink().push(S.cur.k); line(q('canvas').getContext('2d'), S.cur.k);
  }
  function move(e) {
    if (!S || !S.cur || S.cur.id !== e.pointerId) return;
    if (e.pointerType === 'pen') S.penAt = Date.now();
    var L = e.getCoalescedEvents ? e.getCoalescedEvents() : []; if (!L.length) L = [e];
    if (S.er1) { L.forEach(erase); return; }
    var k = S.cur.k, n = k.p.length;
    L.forEach(function (v) { var a = pt(v), m = k.p.length; if (Math.hypot(a[0] - k.p[m - 3], a[1] - k.p[m - 2]) > 0.0006) k.p.push(a[0], a[1], a[2]); });
    if (k.p.length > n) line(q('canvas').getContext('2d'), k, n);
  }
  function up(e) {
    if (!S || !S.cur || S.cur.id !== e.pointerId) return;
    if (e.pointerType === 'pen') S.penAt = Date.now();
    if (S.er1) { if (S.gone.length) S.undo.push({ pg: S.pg, back: S.gone }); }
    else if (e.type === 'pointercancel' && S.cur.touch) { ink().pop(); draw(); }           /* 두 손가락 확대로 넘어간 것 */
    else S.undo.push({ pg: S.pg, add: S.cur.k });
    S.cur = null; S.dirty = true; save();
  }
  var timer = 0;
  function save(now) {
    if (!S || !S.dirty) return;
    clearTimeout(timer);
    var s = S, go = function () { if (!s.dirty) return; s.dirty = false; var v = { at: Date.now(), ink: s.ink }; store('readwrite', function (o) { return s.ink.some(function (a) { return a && a.length; }) ? o.put(v, s.o.key) : o.delete(s.o.key); }); };
    if (now) go(); else timer = setTimeout(go, 600);
  }
  function act(a) {
    if (!S) return;
    if (a === 'x') { save(true); V.style.display = 'none'; document.documentElement.style.overflow = S.ov; q('img').removeAttribute('src'); S = null; return; }
    if (/^c\d$/.test(a)) { S.col = +a[1]; S.er = false; }
    else if (/^p\d$/.test(a)) { if (S.pg !== +a[1]) { S.pg = +a[1]; q('.gp-sc').scrollTop = 0; show(); } return; }
    else if (a === 'w') S.w = (S.w + 1) % 3;
    else if (a === 'er') S.er = !S.er;
    else if (a === 'fg') S.finger = !S.finger;
    else if (a === 'mk') { S.mk = !S.mk; show(); return; }
    else if (a === 'z') { S.z = S.z === 1 ? 1.5 : S.z === 1.5 ? 2.2 : 1; fit(); }
    else if (a === 'un') {
      var u = S.undo.pop(); if (!u) return;
      var L = S.ink[u.pg] || (S.ink[u.pg] = []);
      if (u.add) { var i = L.indexOf(u.add); if (i >= 0) L.splice(i, 1); }
      else u.back.slice().reverse().forEach(function (g) { L.splice(Math.min(g[0], L.length), 0, g[1]); });
      S.dirty = true; save();
      if (u.pg !== S.pg) { S.pg = u.pg; show(); return; }
      draw();
    } else if (a === 'cl') {
      if (!ink().length || !confirm('이 쪽에 쓴 것을 모두 지울까요? (시험지 사진과 점수는 그대로예요)')) return;
      S.undo.push({ pg: S.pg, back: ink().map(function (k, i) { return [i, k]; }).reverse() });
      S.ink[S.pg] = []; S.dirty = true; save(); draw();
    }
    paint();
  }
  window.GnsPen = {
    open: function (o) {
      if (!o || !o.pages || !o.pages.length) return;
      if (!V) build();
      if (S) act('x');
      var s = { o: o, pg: Math.min(o.start || 0, o.pages.length - 1), ink: [], undo: [], gone: [], col: 0, w: 1, er: false, mk: true, finger: false, z: 1, penAt: 0, cur: null, R: 0, dirty: false, ov: document.documentElement.style.overflow };
      V.style.display = 'flex'; document.documentElement.style.overflow = 'hidden'; q('.gp-sc').scrollTop = 0; q('.gp-pg').style.visibility = 'hidden';
      S = s;
      store('readonly', function (st) { return st.get(o.key); }).then(function (v) { if (S !== s) return; s.ink = (v && v.ink) || []; show(); });
    }
  };
})();
