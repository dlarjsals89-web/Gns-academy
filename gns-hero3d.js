/* =====================================================================
   GNS · 3D 위인 캐릭터 v2 — gns-hero3d.js
   상점 그림(SD 애니 일러스트)의 느낌을 살린 3D 위인.
   · 얼굴: 큰 애니 눈(눈동자색·반짝이·속눈썹) · 위인별 눈썹·입·볼터치를 캔버스로 그려 입힌다
   · 만화풍 3단 명암(툰) + 검은 외곽선
   · 누가 누군지 알게: 머리색·머리 모양, 수염, 장신구(왕관·월계관·터번·고글…), 소품(지팡이·구슬·칼…),
     옷 색, 속성 빛을 크고 또렷하게
   · 각성 단계(1~5)에 따라 금빛 어깨갑옷·가슴판·보석 → 속성 오라 → 발밑 마법진 → 후광
   관절 이름·회전 방향은 하늘섬 거주 학생(resTick)과 같다: armR.rotation.z + 가 오른팔 들기.
   필요: window.THREE (r128). 선택: window.GNS_HEROES_108 · window.GNS_ELEM · window.getHero108Stage
   ===================================================================== */
(function () {
  'use strict';
  function three() { return window.THREE; }
  var ELEM_COL = { fire: '#FF7A4C', water: '#4FB8FF', grass: '#37C98F', light: '#FFD76B', dark: '#A98BFF' };
  var DEF_LOOK = { skin: '#F7D8BC', skinD: '#E2AF8C', hair: '#3A2A22', hairD: '#241812', eye: '#3A5A9A', coat: '#2B4B7C', coat2: '#1A3256',
    trim: '#F2C868', pants: '#1E3557', boot: '#5A3A24', cape: '#7A2C36', cape2: '#4E1A22', style: 'swept', beard: 'none',
    acc: 'none', prop: 'book', eyeStyle: 'normal', brow: 'gentle', mouth: 'smile', blush: 0.25 };
  var OUTLINE = 0x1C1424;

  function heroById(id) {
    var L = window.GNS_HEROES_108;
    if (!L || !id) return null;
    for (var i = 0; i < L.length; i++) if (L[i].id === id) return L[i];
    return null;
  }
  function col(hex, fb) { var THREE = three(); try { return new THREE.Color(hex || fb || '#888888'); } catch (e) { return new THREE.Color(fb || '#888888'); } }
  function shade(c, k) { return c.clone().multiplyScalar(k); }
  function mix(a, b, t) { return a.clone().lerp(b, t); }

  /* ---------- 재질: 툰(3단 명암) · 빛 · 외곽선 ---------- */
  var M = null;
  function mats() {
    if (M) return M;
    var THREE = three();
    var data = new Uint8Array([120, 120, 120, 255, 188, 188, 188, 255, 232, 232, 232, 255]);
    var grad = new THREE.DataTexture(data, 3, 1, THREE.RGBAFormat);
    grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.generateMipmaps = false; grad.needsUpdate = true;
    M = {
      grad: grad,
      toon: new THREE.MeshToonMaterial({ color: 0xffffff, vertexColors: true, gradientMap: grad }),
      flatToon: new THREE.MeshToonMaterial({ color: 0xffffff, vertexColors: true, gradientMap: grad, flatShading: true }),
      glow: new THREE.MeshBasicMaterial({ color: 0xffffff, vertexColors: true }),
      line: new THREE.MeshBasicMaterial({ color: OUTLINE, side: THREE.BackSide })
    };
    return M;
  }

  /* ---------- 부위 병합 + 외곽선 ---------- */
  function Part() { this.items = []; }
  Part.prototype.add = function (geo, c, pos, rot, scl, glow, noLine) {
    this.items.push({ g: geo, c: c, p: pos || [0, 0, 0], r: rot || [0, 0, 0], s: scl || [1, 1, 1], glow: !!glow, noLine: !!noLine || !!glow });
    return this;
  };
  function pushGeo(bk, g, cc) {
    var p = g.attributes.position.array, n = g.attributes.normal.array, cnt = g.attributes.position.count;
    for (var i = 0; i < cnt; i++) {
      bk.p.push(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]);
      bk.n.push(n[i * 3], n[i * 3 + 1], n[i * 3 + 2]);
      bk.c.push(cc.r, cc.g, cc.b);
    }
  }
  Part.prototype.bake = function (lineW, flat) {
    var THREE = three(), MM = mats();
    var bks = { toon: { p: [], n: [], c: [] }, glow: { p: [], n: [], c: [] }, line: { p: [], n: [] } };
    var m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    var lw = lineW == null ? 0.014 : lineW;
    this.items.forEach(function (it) {
      e.set(it.r[0], it.r[1], it.r[2]); q.setFromEuler(e);
      m4.compose(new THREE.Vector3(it.p[0], it.p[1], it.p[2]), q, new THREE.Vector3(it.s[0], it.s[1], it.s[2]));
      var src = it.g.clone(); src.applyMatrix4(m4); src.computeVertexNormals();
      var g = src.index ? src.toNonIndexed() : src.clone();
      pushGeo(it.glow ? bks.glow : bks.toon, g, it.c);
      if (!it.noLine && lw > 0) {
        /* 외곽선 — 같은 자리 정점의 법선을 평균내서 바깥으로 부풀린 뒷면 껍질(갈라짐 없게) */
        var sp = src.attributes.position.array, sn = src.attributes.normal.array, idx = src.index ? src.index.array : null;
        var avg = {}, vc = src.attributes.position.count, k, a, kk;
        var key = function (i) { return Math.round(sp[i * 3] * 1e4) + ',' + Math.round(sp[i * 3 + 1] * 1e4) + ',' + Math.round(sp[i * 3 + 2] * 1e4); };
        var keys = new Array(vc);
        for (k = 0; k < vc; k++) { kk = keys[k] = key(k); a = avg[kk] || (avg[kk] = [0, 0, 0]); a[0] += sn[k * 3]; a[1] += sn[k * 3 + 1]; a[2] += sn[k * 3 + 2]; }
        var n = idx ? idx.length : vc;
        for (var t = 0; t < n; t++) {
          var vi = idx ? idx[t] : t, av = avg[keys[vi]], l = Math.hypot(av[0], av[1], av[2]) || 1;
          bks.line.p.push(sp[vi * 3] + av[0] / l * lw, sp[vi * 3 + 1] + av[1] / l * lw, sp[vi * 3 + 2] + av[2] / l * lw);
          bks.line.n.push(av[0] / l, av[1] / l, av[2] / l);
        }
      }
      src.dispose(); g.dispose();
    });
    var out = new THREE.Group();
    [['toon', flat ? MM.flatToon : MM.toon], ['glow', MM.glow], ['line', MM.line]].forEach(function (pr) {
      var bk = bks[pr[0]]; if (!bk.p.length) return;
      var geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(bk.p, 3));
      geo.setAttribute('normal', new THREE.Float32BufferAttribute(bk.n, 3));
      if (bk.c) geo.setAttribute('color', new THREE.Float32BufferAttribute(bk.c, 3));
      geo.computeBoundingSphere();
      out.add(new THREE.Mesh(geo, pr[1]));
    });
    return out;
  };

  /* ---------- 공용 지오메트리 ---------- */
  var G = null;
  function geos() {
    if (G) return G;
    var THREE = three();
    G = {
      box: new THREE.BoxGeometry(1, 1, 1),
      sph: new THREE.SphereGeometry(1, 22, 16),
      sphLo: new THREE.SphereGeometry(1, 12, 9),
      cap: new THREE.SphereGeometry(1, 22, 14, 0, Math.PI * 2, 0, Math.PI * 0.55),
      capBack: new THREE.SphereGeometry(1, 18, 14, Math.PI * 0.92, Math.PI * 1.16, 0, Math.PI * 0.8),   /* 뒤통수만 덮는 긴 머리(얼굴은 열어 둠) */
      capBob: new THREE.SphereGeometry(1, 22, 14, 0, Math.PI * 2, 0, Math.PI * 0.78),
      halfSph: new THREE.SphereGeometry(1, 14, 8, 0, Math.PI * 2, 0, Math.PI * 0.5),
      cone: new THREE.ConeGeometry(1, 1, 10),
      cone4: new THREE.ConeGeometry(1, 1, 4),
      cyl: new THREE.CylinderGeometry(1, 1, 1, 16),
      cylLo: new THREE.CylinderGeometry(1, 1, 1, 8),
      torso: new THREE.CylinderGeometry(0.84, 1, 1, 16),
      skirt: new THREE.CylinderGeometry(0.7, 1, 1, 18),
      sleeve: new THREE.CylinderGeometry(0.75, 1, 1, 12),
      tor: new THREE.TorusGeometry(1, 0.14, 8, 24),
      torThin: new THREE.TorusGeometry(1, 0.06, 6, 28),
      torHalf: new THREE.TorusGeometry(1, 0.08, 6, 16, Math.PI),
      oct: new THREE.OctahedronGeometry(1, 0),
      ico1: new THREE.IcosahedronGeometry(1, 1),
      ico0: new THREE.IcosahedronGeometry(1, 0),
      cyl6: new THREE.CylinderGeometry(1, 1, 1, 6),
      cone5: new THREE.ConeGeometry(1, 1, 5)
    };
    return G;
  }

  /* ---------- 캔버스 텍스처: 얼굴 · 마법진 · 빛 ---------- */
  function shadeHex(hex, k) {
    var c = col(hex);
    if (k > 1) c.lerp(col('#FFFFFF'), Math.min(1, k - 1)); else c.multiplyScalar(k);
    return '#' + c.getHexString();
  }
  function faceTexture(lk) {
    var THREE = three();
    var S = 256, c = document.createElement('canvas'); c.width = c.height = S;
    var x = c.getContext('2d');
    var eye = lk.eye || '#3A5A9A', es = lk.eyeStyle || 'normal', brow = lk.brow || 'gentle', mouth = lk.mouth || 'smile';
    var eh = es === 'narrow' ? 0.66 : (es === 'sleepy' ? 0.52 : (es === 'wide' || es === 'sparkle' ? 1.1 : (es === 'sharp' ? 0.74 : 0.92)));
    var cy = 112;
    [-1, 1].forEach(function (sx) {
      var ex = S / 2 + sx * 48, w = 28, h = 36 * eh;
      x.fillStyle = '#FFFFFF'; x.beginPath(); x.ellipse(ex, cy, w, h, 0, 0, Math.PI * 2); x.fill();
      var gr = x.createLinearGradient(0, cy - h, 0, cy + h);
      gr.addColorStop(0, shadeHex(eye, 0.42)); gr.addColorStop(0.55, eye); gr.addColorStop(1, shadeHex(eye, 1.5));
      x.fillStyle = gr; x.beginPath(); x.ellipse(ex, cy + 2, w * 0.82, h * 0.92, 0, 0, Math.PI * 2); x.fill();
      x.fillStyle = '#120E1A'; x.beginPath(); x.ellipse(ex, cy + 2, w * 0.36, h * 0.44, 0, 0, Math.PI * 2); x.fill();
      x.fillStyle = '#FFFFFF'; x.beginPath(); x.ellipse(ex - sx * 6 - 4, cy - h * 0.36, 7.5, 9, 0, 0, Math.PI * 2); x.fill();
      x.beginPath(); x.arc(ex + 8, cy + h * 0.42, 3.8, 0, Math.PI * 2); x.fill();
      if (es === 'sparkle') { x.beginPath(); x.arc(ex - 3, cy + 5, 2.8, 0, Math.PI * 2); x.fill(); }
      /* 윗 속눈썹 — 굵게, 바깥 끝 살짝 올림 */
      x.strokeStyle = '#1A1220'; x.lineCap = 'round'; x.lineWidth = 7.5;
      x.beginPath(); x.ellipse(ex, cy, w + 2, h + 2, 0, Math.PI * 1.08, Math.PI * 1.92); x.stroke();
      x.lineWidth = 4.5; x.beginPath(); x.moveTo(ex + sx * (w + 1), cy - h * 0.5); x.lineTo(ex + sx * (w + 10), cy - h * 0.82); x.stroke();
      x.lineWidth = 3; x.beginPath(); x.ellipse(ex, cy, w, h + 1, 0, Math.PI * 0.18, Math.PI * 0.82); x.stroke();
      x.fillStyle = 'rgba(255,255,255,.35)'; x.beginPath(); x.ellipse(ex, cy + h * 0.55, w * 0.55, h * 0.18, 0, 0, Math.PI * 2); x.fill();
      /* 눈썹 — 위인 성격(엄격·온화·걱정…) */
      var by = cy - h - 20, tilt = { stern: 0.34, angry: 0.48, worry: -0.32, gentle: -0.08, easy: 0, playful: -0.16 }[brow] || 0;
      x.strokeStyle = shadeHex(lk.hairD || lk.hair || '#3A2A22', 0.75); x.lineWidth = (brow === 'stern' || brow === 'angry') ? 8 : 6;
      x.beginPath(); x.moveTo(ex - sx * 21, by + tilt * 13); x.quadraticCurveTo(ex, by - 7, ex + sx * 23, by - tilt * 13); x.stroke();
      var bl = Math.max(0.14, Math.min(0.6, lk.blush || 0.2));
      var rg = x.createRadialGradient(ex + sx * 12, cy + 50, 2, ex + sx * 12, cy + 50, 24);
      rg.addColorStop(0, 'rgba(255,120,130,' + bl + ')'); rg.addColorStop(1, 'rgba(255,120,130,0)');
      x.fillStyle = rg; x.beginPath(); x.arc(ex + sx * 12, cy + 50, 24, 0, Math.PI * 2); x.fill();
    });
    x.fillStyle = 'rgba(170,90,70,.55)'; x.beginPath(); x.ellipse(S / 2 + 2, cy + 44, 4, 2.6, 0, 0, Math.PI * 2); x.fill();   /* 코 */
    var my = cy + 68; x.strokeStyle = '#5A2A2A'; x.lineWidth = 4.5; x.lineCap = 'round';
    if (mouth === 'open' || mouth === 'smile') {
      x.fillStyle = '#7A2C30'; x.beginPath(); x.moveTo(S / 2 - 15, my - 2); x.quadraticCurveTo(S / 2, my + (mouth === 'open' ? 24 : 16), S / 2 + 15, my - 2); x.closePath(); x.fill();
      x.fillStyle = '#FF8E9A'; x.beginPath(); x.ellipse(S / 2, my + (mouth === 'open' ? 12 : 8), 6.5, 3.6, 0, 0, Math.PI * 2); x.fill();
    } else if (mouth === 'smirk') {
      x.beginPath(); x.moveTo(S / 2 - 11, my + 2); x.quadraticCurveTo(S / 2 + 4, my + 7, S / 2 + 14, my - 5); x.stroke();
    } else if (mouth === 'firm') {
      x.beginPath(); x.moveTo(S / 2 - 10, my + 2); x.lineTo(S / 2 + 10, my + 2); x.stroke();
    } else {
      x.beginPath(); x.moveTo(S / 2 - 8, my); x.quadraticCurveTo(S / 2, my + 7, S / 2 + 8, my); x.stroke();
    }
    var t = new THREE.CanvasTexture(c); t.anisotropy = 4;
    return t;
  }
  var TX = {};
  function circleTexture() {
    if (TX.circle) return TX.circle;
    var THREE = three(), S = 256, c = document.createElement('canvas'); c.width = c.height = S;
    var x = c.getContext('2d'); x.translate(S / 2, S / 2); x.strokeStyle = '#FFFFFF'; x.fillStyle = '#FFFFFF';
    x.lineWidth = 5; x.beginPath(); x.arc(0, 0, 118, 0, Math.PI * 2); x.stroke();
    x.lineWidth = 2.5; x.beginPath(); x.arc(0, 0, 98, 0, Math.PI * 2); x.stroke();
    x.beginPath(); x.arc(0, 0, 58, 0, Math.PI * 2); x.stroke();
    for (var i = 0; i < 6; i++) { var a = i / 6 * Math.PI * 2; x.beginPath(); x.moveTo(Math.cos(a) * 98, Math.sin(a) * 98); x.lineTo(Math.cos(a + 2.094) * 98, Math.sin(a + 2.094) * 98); x.stroke(); }
    x.font = 'bold 15px serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
    var gl = 'Σπ∞√∫Δθλφ±÷≠'.split('');
    for (var j = 0; j < 12; j++) { x.save(); x.rotate(j / 12 * Math.PI * 2); x.fillText(gl[j], 0, -108); x.restore(); }
    TX.circle = new THREE.CanvasTexture(c); return TX.circle;
  }
  function haloTexture() {
    if (TX.halo) return TX.halo;
    var THREE = three(), S = 256, c = document.createElement('canvas'); c.width = c.height = S;
    var x = c.getContext('2d'); x.translate(S / 2, S / 2);
    var g = x.createRadialGradient(0, 0, 70, 0, 0, 124);
    g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.55, 'rgba(255,255,255,.55)'); g.addColorStop(0.7, 'rgba(255,255,255,.9)'); g.addColorStop(0.85, 'rgba(255,255,255,.25)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = g; x.beginPath(); x.arc(0, 0, 124, 0, Math.PI * 2); x.fill();
    x.fillStyle = 'rgba(255,255,255,.85)';
    for (var i = 0; i < 12; i++) { x.save(); x.rotate(i / 12 * Math.PI * 2); x.beginPath(); x.moveTo(0, -126); x.lineTo(5, -108); x.lineTo(-5, -108); x.closePath(); x.fill(); x.restore(); }
    TX.halo = new THREE.CanvasTexture(c); return TX.halo;
  }
  function glowTexture() {
    if (TX.glow) return TX.glow;
    var THREE = three(), S = 128, c = document.createElement('canvas'); c.width = c.height = S;
    var x = c.getContext('2d'), g = x.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,.45)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = g; x.fillRect(0, 0, S, S);
    TX.glow = new THREE.CanvasTexture(c); return TX.glow;
  }

  /* =====================================================================
     build(heroOrId, opts) → rig
     opts.elem · opts.stage(1~5) · opts.fx(오라·마법진, 기본 true) · opts.line(외곽선 굵기)
     ===================================================================== */
  function build(heroOrId, opts) {
    var THREE = three(); if (!THREE) return null;
    opts = opts || {};
    var hero = (typeof heroOrId === 'string') ? heroById(heroOrId) : heroOrId;
    /* 피타고라스 전용: 로우폴리 3D + 목·어깨·팔꿈치·고관절·무릎 전 관절 가동 모델 */
    if (hero && GLB_HERO[hero.id] && opts.puppet !== true && !GLB_FAILED[hero.id]) return buildGLBHero(hero, opts);
    /* 기본: 상점 그림 그대로 움직이는 '그림 인형' — 그림이 없거나 opts.puppet === false 면 3D 모델 */
    if (hero && opts.puppet !== false && PUPPET[hero.id]) return buildPuppet(hero, opts);
    var lk = Object.assign({}, DEF_LOOK, (hero && hero.look) || {});
    var elem = opts.elem || (hero && hero.elem) || 'light';
    var stage = opts.stage;
    if (!stage && hero && window.getHero108Stage) { try { stage = window.getHero108Stage(hero.id); } catch (e) { } }
    stage = Math.max(1, Math.min(5, stage || 1));
    var E = (window.GNS_ELEM && window.GNS_ELEM[elem]) || null;
    var EC = col((E && E.color) || ELEM_COL[elem] || '#FFD76B');
    var g = geos(), MM = mats(), LW = opts.line == null ? 0.016 : opts.line;
    var C = {
      skin: col(lk.skin), hair: col(lk.hair), hairD: col(lk.hairD || lk.hair),
      coat: col(lk.coat), coat2: col(lk.coat2 || lk.coat), trim: col(lk.trim), pants: col(lk.pants),
      boot: col(lk.boot), cape: col(lk.cape), cape2: col(lk.cape2 || lk.cape), white: col('#FFFFFF'), ink: col('#1E1A26'),
      gold: col('#F4C24E'), goldD: col('#B9832A'), metal: col('#C9D2DE'), wood: col('#7A4A2A'), leaf: col('#57B65E'), elem: EC, elemL: mix(EC, col('#FFFFFF'), 0.45)
    };
    var armor = stage >= 2, ornate = stage >= 3;

    var root = new THREE.Group();
    /* --- 다리 (관절 y=0.40) --- */
    function leg(x) {
      var pv = new THREE.Group(); pv.position.set(x, 0.40, 0);
      var P = new Part();
      P.add(g.cylLo, C.pants, [0, -0.15, 0], 0, [0.075, 0.3, 0.075]);
      P.add(g.box, C.boot, [0, -0.33, 0.035], 0, [0.17, 0.14, 0.26]);
      P.add(g.box, armor ? C.gold : shade(C.boot, 0.8), [0, -0.25, 0.0], 0, [0.18, 0.05, 0.2]);
      pv.add(P.bake(LW)); root.add(pv); return pv;
    }
    var legL = leg(-0.1), legR = leg(0.1);

    /* --- 몸 (관절 y=0.40) — 로브 + 단계별 갑옷 --- */
    var body = new THREE.Group(); body.position.y = 0.40;
    var B = new Part();
    B.add(g.torso, C.coat, [0, 0.22, 0], 0, [0.22, 0.42, 0.17]);
    B.add(g.skirt, C.coat2, [0, -0.06, 0], 0, [0.3, 0.3, 0.24]);
    B.add(g.cyl, C.trim, [0, -0.2, 0], 0, [0.305, 0.035, 0.245], false, true);
    B.add(g.cyl, C.trim, [0, 0.06, 0], 0, [0.232, 0.06, 0.18]);
    B.add(g.box, C.trim, [0, 0.24, 0.162], [0.08, 0, 0], [0.05, 0.36, 0.02], false, true);
    B.add(g.tor, C.coat2, [0, 0.43, 0], [Math.PI / 2, 0, 0], [0.15, 0.13, 0.15]);
    if (armor) {
      B.add(g.box, C.gold, [0, 0.27, 0.12], [0.1, 0, 0], [0.3, 0.22, 0.08]);
      B.add(g.oct, C.elem, [0, 0.28, 0.17], 0, [0.045, 0.055, 0.03], true);
      [-1, 1].forEach(function (sx) {
        B.add(g.halfSph, C.gold, [sx * 0.22, 0.38, 0], [0, 0, -sx * 0.5], [0.13, 0.1, 0.13]);
        if (ornate) B.add(g.oct, C.elem, [sx * 0.27, 0.43, 0.05], 0, [0.03, 0.035, 0.02], true);
      });
      B.add(g.box, C.goldD, [0, 0.06, 0.175], 0, [0.1, 0.08, 0.03]);
    }
    body.add(B.bake(LW));

    /* 망토 (어깨 피벗) */
    var cape = new THREE.Group(); cape.position.set(0, 0.42, -0.15);
    var CP = new Part();
    CP.add(g.box, C.cape, [0, -0.32, -0.03], [0.1, 0, 0], [0.5, 0.72, 0.035]);
    CP.add(g.box, ornate ? C.elem : C.cape2, [0, -0.32, -0.005], [0.1, 0, 0], [0.44, 0.66, 0.02], false, true);
    CP.add(g.box, C.trim, [0, -0.67, -0.06], [0.1, 0, 0], [0.52, 0.045, 0.045], false, true);
    cape.add(CP.bake(LW)); body.add(cape);

    /* --- 팔 (어깨 관절) — 왼손에 소품 --- */
    function arm(x, withProp) {
      var pv = new THREE.Group(); pv.position.set(x, 0.36, 0);
      var P = new Part();
      P.add(g.sleeve, C.coat, [0, -0.13, 0], 0, [0.065, 0.26, 0.065]);
      P.add(g.cyl, armor ? C.gold : C.trim, [0, -0.25, 0], 0, [0.085, 0.045, 0.085]);
      P.add(g.sphLo, C.skin, [0, -0.31, 0], 0, [0.07, 0.07, 0.07]);
      if (withProp) addProp(P, lk.prop, C, g);
      pv.add(P.bake(LW)); body.add(pv); return pv;
    }
    var armL = arm(-0.27, true), armR = arm(0.27, false);

    /* --- 머리 (목 관절 y=0.46) — 상점 그림에서 잘라 낸 그 위인의 얼굴·머리를 그대로 얹는다 ---
       그림 머리는 늘 카메라를 보는 판(스프라이트)이라 어느 쪽에서 봐도 상점 그림과 같은 얼굴.
       그림을 못 불러오면 3D로 만든 머리로 대신한다. */
    var head = new THREE.Group(); head.position.y = 0.46;
    var hy = 0.4, HR = 0.46;
    head.add(make3DHead(lk, C, g, MM, LW));
    body.add(head);
    root.add(body);

    /* --- 속성 연출: 발밑 고리(1~) · 오라(3~) · 마법진(4~) · 후광(5) --- */
    var fx = { ring: null, circle: null, aura: null, halo: null, sparks: null };
    if (opts.fx !== false) {
      var F = new Part();
      F.add(g.torThin, C.elem, [0, 0.015, 0], [Math.PI / 2, 0, 0], [0.4, 0.4, 0.4], true);
      fx.ring = F.bake(0); root.add(fx.ring);
      if (stage >= 3) {
        var sm = new THREE.SpriteMaterial({ map: glowTexture(), color: EC, transparent: true, opacity: 0.38, depthWrite: false, blending: THREE.AdditiveBlending });
        fx.aura = new THREE.Sprite(sm); fx.aura.scale.set(2.0, 2.4, 1); fx.aura.position.set(0, 1.0, -0.35); root.add(fx.aura);
      }
      if (stage >= 4) {
        var cm = new THREE.MeshBasicMaterial({ map: circleTexture(), color: EC, transparent: true, opacity: 0.75, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
        fx.circle = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.3), cm); fx.circle.rotation.x = -Math.PI / 2; fx.circle.position.y = 0.02; root.add(fx.circle);
        var pts = [];
        for (var i = 0; i < 14; i++) pts.push((Math.random() - 0.5) * 1.1, Math.random() * 1.8, (Math.random() - 0.5) * 0.8);
        var pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
        fx.sparks = new THREE.Points(pg, new THREE.PointsMaterial({ color: C.elemL, size: 0.07, map: glowTexture(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
        root.add(fx.sparks);
      }
      if (stage >= 5) {
        var Hh = new Part();
        Hh.add(g.torThin, C.gold, [0, 0, 0], 0, [0.36, 0.36, 0.36], true);
        fx.halo = Hh.bake(0); fx.halo.position.set(0, hy + 0.2, -0.3); head.add(fx.halo);
      }
    }
    /* 머리 위 이름표 — 상징 기호(Σ·π·E=mc²…) + 이름. 하늘섬처럼 멀리서 볼 때 누가 누군지 알게 */
    if (opts.label && hero) {
      var lab = labelSprite(hero, EC);
      lab.position.set(0, 0.86 + 1.6, 0); root.add(lab); fx.label = lab;
    }
    return { group: root, body: body, head: head, armL: armL, armR: armR, legL: legL, legR: legR, cape: cape, fx: fx, look: lk, hero: hero, elem: elem, stage: stage, baseY: 0 };
  }

  /* =====================================================================
     🗿 GLB 3D 모델 히어로 — 피타고라스(TRELLIS)·가우스(Meshy) 등
     10관절(목·어깨·팔꿈치·고관절·무릎) 이름을 우리 관절 이름에 맞춰 움직인다.
     · 파일: assets/models/{id}.glb  · 키를 기준으로 자동 크기 정규화(발이 바닥에 닿게)
     · 뼈대 이름은 Meshy·Mixamo·직접 스키닝 이름을 모두 받아 준다.
     · 못 불러오면 그림 인형으로 자동 폴백(빈 허공에 연출만 뜨는 일 없게)
     ===================================================================== */
  var GLB_HERO = {
    /* 피타고라스도 다른 위인과 같은 2D 그림으로 되돌림(원장님 2026-12-25). 다시 3D 로 쓰려면:
       pythagoras: { file: 'pythagoras.glb', h: 2.15, v: 2 } */
    /* 가우스 3D 모델(gauss.glb)이 assets/models 에 들어오면 아래 한 줄만 풀면 된다:
       gauss: { file: 'gauss.glb', h: 2.15, v: 1 } */
  };
  var GLB_FAILED = {};
  /* 이름을 소문자·영숫자만 남겨 비교한다(mixamorig:LeftArm → mixamorigleftarm) */
  var BONE_ALIAS = {
    body: ['body', 'hips', 'pelvis', 'spine', 'spine1', 'spine2', 'root'],
    head: ['head', 'neck', 'neck1'],
    armL: ['arml', 'leftarm', 'leftupperarm', 'upperarml', 'lupperarm', 'leftshoulder', 'shoulderl', 'leftarm1'],
    elbowL: ['elbowl', 'leftforearm', 'leftlowerarm', 'forearml', 'lforearm', 'leftarm2'],
    armR: ['armr', 'rightarm', 'rightupperarm', 'upperarmr', 'rupperarm', 'rightshoulder', 'shoulderr', 'rightarm1'],
    elbowR: ['elbowr', 'rightforearm', 'rightlowerarm', 'forearmr', 'rforearm', 'rightarm2'],
    legL: ['legl', 'leftupleg', 'leftupperleg', 'uplegl', 'lupleg', 'leftthigh', 'thighl', 'leftleg1', 'lefthip'],
    kneeL: ['kneel', 'leftleg', 'leftlowerleg', 'legl2', 'lleg', 'leftshin', 'shinl', 'leftcalf', 'calfl', 'leftleg2'],
    legR: ['legr', 'rightupleg', 'rightupperleg', 'uplegr', 'rupleg', 'rightthigh', 'thighr', 'rightleg1', 'righthip'],
    kneeR: ['kneer', 'rightleg', 'rightlowerleg', 'legr2', 'rleg', 'rightshin', 'shinr', 'rightcalf', 'calfr', 'rightleg2']
  };
  function normBone(n) { return String(n || '').toLowerCase().replace(/[^a-z0-9]/g, ''); }
  function mapBones(raw) {
    var out = {}, used = {};
    var names = Object.keys(raw);
    /* 1차: 별칭과 정확히 같은 이름 */
    Object.keys(BONE_ALIAS).forEach(function (key) {
      var al = BONE_ALIAS[key];
      for (var i = 0; i < al.length; i++) {
        for (var j = 0; j < names.length; j++) {
          if (used[names[j]]) continue;
          if (normBone(names[j]) === al[i]) { out[key] = raw[names[j]]; used[names[j]] = 1; return; }
        }
      }
    });
    /* 2차: 이름 끝에 별칭이 붙은 경우(mixamorig:LeftArm 등) */
    Object.keys(BONE_ALIAS).forEach(function (key) {
      if (out[key]) return;
      var al = BONE_ALIAS[key];
      for (var i = 0; i < al.length; i++) {
        for (var j = 0; j < names.length; j++) {
          if (used[names[j]]) continue;
          var nn = normBone(names[j]);
          if (nn.length > al[i].length && nn.slice(-al[i].length) === al[i]) { out[key] = raw[names[j]]; used[names[j]] = 1; return; }
        }
      }
    });
    return out;
  }
  var GLTF_CACHE = { loaderReady: 0, cbs: [], gltf: null, loading: false, modelCbs: [] };
  function withGLTFLoader(cb) {
    var THREE = three();
    if (THREE && THREE.GLTFLoader) return cb();
    GLTF_CACHE.cbs.push(cb);
    if (GLTF_CACHE.loaderReady) return;
    GLTF_CACHE.loaderReady = 1;
    var sc = document.createElement('script');
    sc.src = ASSET_BASE + 'vendor/GLTFLoader.js';
    sc.onload = function () { GLTF_CACHE.loaderReady = 2; var q = GLTF_CACHE.cbs.splice(0); q.forEach(function (fn) { try { fn(); } catch (e) { } }); };
    sc.onerror = function () { GLTF_CACHE.loaderReady = 0; };
    document.head.appendChild(sc);
  }
  function buildGLBHero(hero, opts) {
    var THREE = three(), g = geos();
    var cfg = (hero && GLB_HERO[hero.id]) || {};
    var elem = opts.elem || (hero && hero.elem) || 'grass';
    var stage = opts.stage;
    if (!stage && hero && window.getHero108Stage) { try { stage = window.getHero108Stage(hero.id); } catch (e) { } }
    stage = Math.max(1, Math.min(5, stage || 5));
    var E = (window.GNS_ELEM && window.GNS_ELEM[elem]) || null;
    var EC = col((E && E.color) || ELEM_COL[elem] || '#37C98F');
    var root = new THREE.Group();
    var dummy = function () { return new THREE.Object3D(); };
    var rig = {
      group: root, body: dummy(), head: dummy(),
      armL: dummy(), armR: dummy(), legL: dummy(), legR: dummy(),
      cape: null,
      joints: { elbowL: dummy(), elbowR: dummy(), kneeL: dummy(), kneeR: dummy() },
      glbBones: null,
      fx: {}, hero: hero, elem: elem, stage: stage, baseY: 0
    };
    withGLTFLoader(function () {
      var loader = new THREE.GLTFLoader();
      var url = ASSET_BASE + 'assets/models/' + (cfg.file || (hero.id + '.glb')) + '?v=' + (cfg.v || 1);
      loader.load(url, function (gltf) {
        var model = gltf.scene;
        /* 자동 크기 정규화 — 키를 cfg.h 로 맞추고 발이 y=0 에 닿게, 가운데를 축에 맞춘다 */
        var box = new THREE.Box3().setFromObject(model);
        var size = box.getSize(new THREE.Vector3());
        var SCL = cfg.h / ((size.y || 1) || 1);
        model.scale.setScalar(SCL);
        model.position.set(
          -((box.min.x + box.max.x) / 2) * SCL,
          -box.min.y * SCL,
          -((box.min.z + box.max.z) / 2) * SCL
        );
        if (cfg.yaw) model.rotation.y = cfg.yaw;
        var bones = {};
        model.traverse(function (o) {
          if (o.isBone && o.name) bones[o.name] = o;
          if (o.isMesh || o.isSkinnedMesh) {
            o.frustumCulled = false;
            var m = o.material;
            if (m && m.map) {
              m.emissiveMap = m.map;
              m.emissive = new THREE.Color(0xffffff);
              m.emissiveIntensity = 0.42;
              m.roughness = 0.85;
              m.metalness = 0.05;
              m.needsUpdate = true;
            }
          }
        });
        root.add(model);
        rig.glbRawBones = bones;
        rig.glbBones = mapBones(bones);
      }, undefined, function () {
        /* 불러오기 실패 → 그림 인형으로 폴백 */
        if (GLB_FAILED[hero.id]) return;
        GLB_FAILED[hero.id] = 1;
        try {
          var p = buildPuppet(hero, { elem: elem, stage: stage, fx: false });
          while (p.group.children.length) root.add(p.group.children[0]);
          rig.body = p.body; rig.head = p.head; rig.armL = p.armL; rig.armR = p.armR;
          rig.legL = p.legL; rig.legR = p.legR; rig.joints = null; rig.puppet = p.puppet;
        } catch (e) { }
      });
    });

    /* --- 속성 연출 --- */
    var fx = rig.fx;
    if (opts.fx !== false) {
      var F = new Part();
      F.add(g.torThin, EC, [0, 0.015, 0], [Math.PI / 2, 0, 0], [0.46, 0.46, 0.46], true);
      fx.ring = F.bake(0); root.add(fx.ring);
      if (stage >= 3) {
        var sm = new THREE.SpriteMaterial({ map: glowTexture(), color: EC, transparent: true, opacity: 0.34, depthWrite: false, blending: THREE.AdditiveBlending });
        fx.aura = new THREE.Sprite(sm); fx.aura.scale.set(2.1, 2.5, 1); fx.aura.position.set(0, 1.05, -0.35); root.add(fx.aura);
      }
      if (stage >= 4) {
        var cm = new THREE.MeshBasicMaterial({ map: circleTexture(), color: EC, transparent: true, opacity: 0.72, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
        fx.circle = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.4), cm); fx.circle.rotation.x = -Math.PI / 2; fx.circle.position.y = 0.02; root.add(fx.circle);
        var pts = [];
        for (var i = 0; i < 14; i++) pts.push((Math.random() - 0.5) * 1.1, Math.random() * 1.8, (Math.random() - 0.5) * 0.8);
        var pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
        fx.sparks = new THREE.Points(pg, new THREE.PointsMaterial({ color: mix(EC, col('#FFFFFF'), 0.45), size: 0.07, map: glowTexture(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
        root.add(fx.sparks);
      }
      if (stage >= 5) {
        var hm = new THREE.SpriteMaterial({ map: haloTexture(), color: 0xFFE6A0, transparent: true, opacity: 0.85, depthWrite: false, blending: THREE.AdditiveBlending });
        fx.haloSp = new THREE.Sprite(hm); fx.haloSp.scale.set(1.25, 1.25, 1); fx.haloSp.position.set(0, 1.65, -0.2); root.add(fx.haloSp);
      }
    }
    if (opts.label && hero) {
      var lab = labelSprite(hero, EC);
      lab.position.set(0, 2.45, 0); root.add(lab); fx.label = lab;
    }
    return rig;
  }

  /* =====================================================================
     🧑‍🎓 학생 3D 캐릭터 — assets/models/student-boy1·boy2·girl1·girl2.glb
     · 학생 아바타(GNS_AVATAR)의 머리 모양으로 남/여를 고르고, 학생 id 로 1·2번을 나눈다
       (아바타에 model:'boy1' 처럼 4종 중 하나를 직접 적어 두면 그걸 먼저 쓴다)
     · 위인 GLB 와 같은 10관절 뼈대·같은 rig 모양 → fxTick 으로 그대로 움직인다
     · 불러오지 못하면 rig.failed = true → 부르는 쪽이 기존 2D 그림으로 폴백
     ===================================================================== */
  var GLB_STUDENT = {
    boy1: { file: 'student-boy1.glb', v: 11, h: 2.5 },
    boy2: { file: 'student-boy2.glb', v: 10, h: 2.5 },
    girl1: { file: 'student-girl1.glb', v: 11, h: 2.5 },
    girl2: { file: 'student-girl2.glb', v: 10, h: 2.5 }
  };
  var STUDENT_FAILED = {};
  /* 머리 모양 → 여학생 3D 모델. 나머지 머리(짧은·삐죽·투블럭·울프컷 등)는 남학생 3D 모델 */
  var STUDENT_GIRL_HAIR = { bob: 1, pony: 1, twin: 1, long: 1, bun: 1, wave: 1, halfbun: 1, hime: 1, braid: 1, rollbun: 1, sidetail: 1, wavebob: 1, curlylong: 1, halfup: 1, twintail: 1, longspiky: 1, pixie: 1 };
  function studentModelKey(av, seed) {
    av = av || {};
    var m = String(av.model || av.m3d || '');
    if (GLB_STUDENT[m]) return m;
    var fem = !!STUDENT_GIRL_HAIR[av.hair || 'short'];
    var s = String(seed == null ? '' : seed), h = 0;
    for (var i = 0; i < s.length; i++) h = (h * 33 + s.charCodeAt(i)) >>> 0;
    return (fem ? 'girl' : 'boy') + ((h & 1) ? 2 : 1);
  }
  function buildStudent(av, seed, opts) {
    opts = opts || {};
    var THREE = three();
    if (!THREE) return null;
    var key = studentModelKey(av, seed), cfg = GLB_STUDENT[key];
    var dummy = function () { return new THREE.Object3D(); };
    var root = new THREE.Group();
    var rig = {
      group: root, body: dummy(), head: dummy(),
      armL: dummy(), armR: dummy(), legL: dummy(), legR: dummy(),
      joints: { elbowL: dummy(), elbowR: dummy(), kneeL: dummy(), kneeR: dummy() },
      glbBones: null, fx: {}, baseY: 0, student: true, model: key, ready: false, failed: false
    };
    if (!cfg || STUDENT_FAILED[key]) {
      rig.failed = true;
      if (opts.onFail) { try { opts.onFail(rig); } catch (e) { } }
      return rig;
    }
    withGLTFLoader(function () {
      var loader = new THREE.GLTFLoader();
      var url = ASSET_BASE + 'assets/models/' + cfg.file + '?v=' + (cfg.v || 1);
      loader.load(url, function (gltf) {
        var model = gltf.scene;
        /* 자동 크기 정규화 — 학생 키를 cfg.h 로 맞추고 발이 y=0 에 닿게, 가운데를 축에 맞춘다 */
        var box = new THREE.Box3().setFromObject(model);
        var size = box.getSize(new THREE.Vector3());
        var SCL = (cfg.h || 2.5) / ((size.y || 1) || 1);
        model.scale.setScalar(SCL);
        model.position.set(-((box.min.x + box.max.x) / 2) * SCL, -box.min.y * SCL, -((box.min.z + box.max.z) / 2) * SCL);
        var bones = {};
        model.traverse(function (o) {
          if (o.isBone && o.name) bones[o.name] = o;
          if (o.isMesh || o.isSkinnedMesh) {
            o.frustumCulled = false;
            var m = o.material;
            if (m) { if (m.name !== 'StuSkin') { m.roughness = 0.92; m.metalness = 0.02; } m.needsUpdate = true; }
          }
        });
        root.add(model);
        rig.glbRawBones = bones;
        rig.glbBones = mapBones(bones);
        rig.modelObj = model;
        rig.ready = true;
        /* 👕 표정 · 옷 색 · 코인 상점 의상 · 춤 — gns-student3d.js (처음 한 번만 불러온다) */
        rig.dress = function (nav) { av = nav || av; withStu3D(function () { try { window.GNS_STU3D.dress(rig, av); } catch (e) { } }); };
        rig.dress(av);
        if (opts.onLoad) { try { opts.onLoad(rig); } catch (e) { } }
      }, undefined, function () {
        /* 불러오기 실패 → 부르는 쪽이 기존 2D 그림 인형으로 폴백 */
        STUDENT_FAILED[key] = 1; rig.failed = true;
        if (opts.onFail) { try { opts.onFail(rig); } catch (e) { } }
      });
    });
    return rig;
  }
  var STU3D_Q = null;
  function withStu3D(cb) {
    if (window.GNS_STU3D) return cb();
    if (STU3D_Q) { STU3D_Q.push(cb); return; }
    STU3D_Q = [cb];
    var sc = document.createElement('script');
    sc.src = ASSET_BASE + 'gns-student3d.js?v=14';
    sc.onload = function () { var q = STU3D_Q || []; STU3D_Q = null; q.forEach(function (fn) { try { fn(); } catch (e) { } }); };
    sc.onerror = function () { STU3D_Q = null; };
    document.head.appendChild(sc);
  }
  function labelSprite(hero, EC) {
    var THREE = three(), W = 400, Hh = 80, c = document.createElement('canvas'); c.width = W; c.height = Hh;
    var x = c.getContext('2d'), name = hero.name || '', gl = hero.glyph || '';
    x.font = '900 30px "Noto Sans KR", sans-serif';
    var gw = gl ? x.measureText(gl).width : 0; x.font = '800 30px "Noto Sans KR", sans-serif';
    var nw = x.measureText(name).width, tw = Math.min(W - 8, gw + nw + (gl ? 52 : 28)), x0 = (W - tw) / 2;
    x.fillStyle = 'rgba(10,14,26,.84)'; roundRect(x, x0, 14, tw, 52, 26); x.fill();
    x.strokeStyle = '#' + EC.getHexString(); x.lineWidth = 3.5; roundRect(x, x0, 14, tw, 52, 26); x.stroke();
    x.textBaseline = 'middle';
    var cx = x0 + 14;
    if (gl) { x.font = '900 30px "Noto Sans KR", sans-serif'; x.fillStyle = '#' + EC.getHexString(); x.fillText(gl, cx, 41); cx += gw + 10; }
    x.font = '800 30px "Noto Sans KR", sans-serif'; x.fillStyle = '#FFF6DC'; x.fillText(name, cx, 41);
    var t = new THREE.CanvasTexture(c); t.anisotropy = 4;
    var sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, depthTest: false }));
    sp.scale.set(3.4, 3.4 * Hh / W, 1); sp.renderOrder = 10;
    return sp;
  }
  function roundRect(x, a, b, w, h, r) { x.beginPath(); x.moveTo(a + r, b); x.arcTo(a + w, b, a + w, b + h, r); x.arcTo(a + w, b + h, a, b + h, r); x.arcTo(a, b + h, a, b, r); x.arcTo(a, b, a + w, b, r); x.closePath(); }


  /* =====================================================================
     🎨 그림 인형 — 상점 그림(단계별 heroes-base · s2 · s3 · s4 · heroes)을 머리와 몸 두 장으로 나눠 움직인다.
     같은 그림의 같은 자리라 가만히 있으면 상점 그림과 똑같고, 움직여도 그림체가 하나로 이어진다.
     · 머리: 목을 축으로 갸웃·끄덕임  · 몸: 숨쉬기(살짝 늘었다 줄었다)·걸음 흔들림·콩 뛰기 찌그러짐
     · 손 인사: 몸을 좌우로 흔들고 머리 위에 👋 말풍선
     PUPPET[id][단계-1] = [목x, 목y, 발y, 머리 왼쪽x, 머리 위y, 머리 오른쪽x] (그림 256px 기준, 자동 측정)
     ===================================================================== */
  var PUPPET = {"ada":[[141,135,249,47,13,235],[141,135,249,47,13,235],[142,136,249,48,15,236],[134,136,249,40,14,228],[134,136,249,40,14,228]],"ahmose":[[144,135,249,67,15,221],[144,134,249,69,14,219],[143,135,249,69,15,217],[141,136,249,66,16,216],[141,136,249,66,16,216]],"alhazen":[[134,152,249,62,13,206],[135,152,249,63,13,207],[132,152,249,59,13,205],[131,153,249,59,14,203],[131,153,249,59,14,203]],"aljabr":[[134,152,249,63,12,205],[134,152,249,63,12,205],[133,152,249,62,12,204],[130,152,249,59,12,201],[130,152,249,59,12,201]],"ampere":[[129,134,249,45,12,213],[130,134,249,47,12,213],[130,134,249,48,12,212],[130,134,249,50,13,210],[130,134,249,50,13,210]],"anaximander":[[137,152,249,60,12,214],[131,152,248,60,13,202],[127,153,248,44,14,210],[125,155,248,39,19,211],[125,155,248,39,19,211]],"angle":[[136,148,249,68,42,204],[137,146,249,70,38,204],[133,148,249,66,43,200],[124,149,249,58,44,190],[124,149,249,58,44,190]],"apollodorus":[[117,134,249,49,14,185],[116,134,249,49,14,183],[115,134,249,47,13,183],[124,134,249,63,15,185],[124,134,249,63,15,185]],"apollonius":[[137,153,249,59,14,215],[136,153,249,62,15,210],[133,153,249,60,14,206],[125,153,249,55,14,195],[125,153,249,55,14,195]],"archimedes":[[131,154,249,40,17,222],[130,153,249,39,14,221],[130,154,249,35,14,225],[133,157,249,33,23,233],[133,157,249,33,23,233]],"aristotle":[[118,152,249,47,11,189],[129,150,247,58,11,200],[128,153,248,44,15,212],[133,162,249,40,36,226],[133,162,249,40,36,226]],"bayes":[[129,134,249,58,13,200],[128,134,249,58,13,198],[128,134,249,59,14,197],[122,134,249,59,14,185],[122,134,249,59,14,185]],"bell":[[135,136,249,55,16,215],[135,135,248,57,16,213],[127,136,248,56,19,198],[133,138,248,56,22,210],[133,138,248,56,22,210]],"bernoulli":[[136,134,249,63,14,209],[134,134,247,55,14,213],[127,136,248,38,17,216],[130,139,248,44,23,216],[130,139,248,44,23,216]],"biruni":[[134,152,249,63,12,205],[134,151,248,63,11,205],[124,153,248,54,15,194],[117,154,248,28,17,206],[117,154,248,28,17,206]],"bohr":[[111,134,249,34,12,188],[120,133,247,32,12,208],[124,136,248,53,18,195],[131,145,249,39,34,223],[131,145,249,39,34,223]],"boyle":[[133,136,249,63,17,203],[134,136,249,63,17,205],[134,136,249,63,18,205],[129,136,249,62,19,196],[129,136,249,62,19,196]],"briggs":[[138,134,249,59,12,217],[137,134,249,60,12,214],[135,134,249,62,12,208],[129,134,249,56,13,202],[129,134,249,56,13,202]],"brunelleschi":[[137,135,249,51,14,223],[136,134,249,51,13,221],[135,134,249,52,13,218],[134,136,249,44,15,224],[134,136,249,44,15,224]],"burgi":[[135,134,249,64,13,206],[134,134,249,54,13,214],[136,134,249,63,13,209],[131,134,249,52,14,210],[131,134,249,52,14,210]],"cantor":[[136,152,249,50,12,222],[138,152,249,53,12,223],[139,152,249,60,13,218],[136,152,249,59,13,213],[136,152,249,59,13,213]],"chance":[[123,136,249,25,15,221],[123,136,249,25,15,221],[123,136,249,26,15,220],[123,136,249,36,15,210],[123,136,249,36,15,210]],"choiseokjeong":[[115,160,249,21,29,209],[119,157,247,31,25,207],[125,157,248,41,24,209],[132,155,247,20,19,244],[132,155,247,20,19,244]],"circle":[[135,134,249,74,13,196],[134,134,249,73,13,195],[134,134,249,73,13,195],[131,134,249,70,15,192],[131,134,249,70,15,192]],"copernicus":[[113,152,249,42,13,184],[122,154,248,51,19,193],[127,157,248,44,25,210],[121,155,248,35,19,207],[121,155,248,35,19,207]],"ctesibius":[[145,136,249,85,18,205],[146,136,249,86,19,206],[147,136,249,87,19,207],[134,139,249,74,24,194],[134,139,249,74,24,194]],"curie":[[140,134,249,79,15,201],[135,134,247,75,15,195],[135,138,249,67,21,203],[123,141,247,46,29,200],[123,141,247,46,29,200]],"curve":[[117,152,249,38,13,196],[116,152,249,42,13,190],[123,152,249,43,13,203],[133,153,249,52,15,214],[133,153,249,52,15,214]],"davinci":[[133,153,249,50,13,216],[131,153,249,48,14,214],[136,154,247,40,17,232],[132,152,245,9,14,255],[132,152,245,9,14,255]],"demorgan":[[145,135,249,58,14,232],[141,134,249,64,14,218],[140,134,249,66,13,214],[140,134,249,59,14,221],[140,134,249,59,14,221]],"desargues":[[135,134,249,74,13,196],[136,134,249,75,13,197],[134,134,249,73,13,195],[127,134,249,66,14,188],[127,134,249,66,14,188]],"descartes":[[140,134,249,67,13,213],[139,134,249,71,14,207],[135,134,249,71,14,199],[138,135,249,68,15,208],[138,135,249,68,15,208]],"dinostratus":[[147,135,249,60,14,234],[148,135,249,58,14,238],[147,135,249,62,14,232],[141,135,249,63,15,219],[141,135,249,63,15,219]],"diophantus":[[139,134,249,55,13,223],[141,134,249,57,13,225],[139,134,249,58,14,220],[131,136,249,46,15,216],[131,136,249,46,15,216]],"durer":[[133,134,249,57,12,209],[134,134,249,60,12,208],[132,134,249,55,12,209],[126,134,249,56,13,196],[126,134,249,56,13,196]],"edison":[[129,136,249,59,17,199],[128,136,248,47,17,209],[127,134,248,44,14,210],[121,138,248,16,20,226],[121,138,248,16,20,226]],"einstein":[[133,137,249,48,18,218],[133,137,249,50,18,216],[135,136,249,50,17,220],[135,137,249,49,18,221],[135,137,249,49,18,221]],"equal":[[113,136,249,53,17,173],[116,134,249,55,15,177],[115,136,249,55,17,175],[121,136,249,61,19,181],[121,136,249,61,19,181]],"escher":[[137,134,249,60,12,214],[138,134,249,61,12,215],[138,134,249,61,13,215],[133,134,249,61,13,205],[133,134,249,61,13,205]],"euclid":[[117,152,249,27,12,207],[118,152,249,35,12,201],[117,152,249,38,13,196],[128,153,249,47,15,209],[128,153,249,47,15,209]],"eudoxus":[[117,133,249,56,12,178],[119,135,249,21,13,217],[123,136,248,44,18,202],[131,136,248,33,17,229],[131,136,248,33,17,229]],"euler":[[137,134,249,48,12,226],[136,134,249,53,12,219],[135,134,249,51,11,219],[132,134,249,52,12,212],[132,134,249,52,12,212]],"eutocius":[[140,152,249,69,13,211],[140,152,249,69,13,211],[139,152,249,68,13,210],[128,154,249,56,16,199],[128,154,249,56,16,199]],"faraday":[[130,134,249,46,12,214],[130,134,249,47,13,213],[130,134,249,49,13,211],[130,134,249,45,13,215],[130,134,249,45,13,215]],"fermat":[[151,134,249,90,13,212],[150,134,249,89,15,211],[148,135,249,71,15,225],[141,136,249,66,17,216],[141,136,249,66,17,216]],"fibonacci":[[133,132,249,53,10,213],[134,132,248,61,10,207],[130,133,248,63,13,197],[133,133,247,38,11,228],[133,133,247,38,11,228]],"foucault":[[127,134,249,48,14,206],[126,134,249,49,13,203],[123,134,249,46,14,200],[133,134,249,72,15,194],[133,134,249,72,15,194]],"fourier":[[136,134,249,64,13,208],[129,136,248,65,18,193],[126,136,248,52,19,200],[121,140,248,38,25,204],[121,140,248,38,25,204]],"fractio":[[129,138,249,45,20,213],[129,138,249,44,21,214],[130,138,249,45,20,215],[124,138,249,39,21,209],[124,138,249,39,21,209]],"galileo":[[112,134,249,43,13,181],[120,132,247,54,13,186],[120,134,248,35,13,205],[134,139,248,51,23,217],[134,139,248,51,23,217]],"galois":[[149,134,249,52,10,246],[147,133,249,56,10,238],[147,133,249,54,10,240],[145,134,249,52,12,238],[145,134,249,52,12,238]],"gauss":[[138,142,249,51,29,225],[139,142,249,55,29,223],[138,143,249,54,30,222],[127,142,249,43,29,211],[127,142,249,43,29,211]],"guericke":[[144,152,249,73,13,215],[139,153,248,34,13,244],[127,155,249,12,16,242],[119,154,248,0,14,239],[119,154,248,0,14,239]],"harriot":[[139,134,249,66,13,212],[138,134,249,67,12,209],[139,134,249,67,12,211],[138,134,249,65,13,211],[138,134,249,65,13,211]],"heisenberg":[[142,135,249,76,16,208],[140,134,247,78,15,203],[135,134,247,52,14,218],[132,135,248,58,16,206],[132,135,248,58,16,206]],"hipparchus":[[137,136,249,62,18,212],[135,136,248,50,16,220],[131,136,248,57,18,205],[125,138,249,50,22,200],[125,138,249,50,22,200]],"hooke":[[138,134,249,41,10,235],[139,134,249,43,10,235],[136,134,249,44,12,228],[139,134,249,50,11,228],[139,134,249,50,11,228]],"hypatia":[[133,133,249,67,12,199],[133,133,249,71,12,195],[135,134,249,67,13,203],[130,134,249,69,14,191],[130,134,249,69,14,191]],"ictinus":[[138,133,249,48,10,228],[139,133,249,54,10,224],[139,133,249,48,10,230],[135,133,249,51,10,219],[135,133,249,51,10,219]],"imhotep":[[138,132,249,65,10,211],[138,133,249,66,11,210],[139,132,249,62,10,216],[130,133,249,49,11,211],[130,133,249,49,11,211]],"jangyeongsil":[[137,142,249,54,27,220],[132,140,248,50,26,214],[138,140,248,48,25,228],[127,140,248,43,26,211],[127,140,248,43,26,211]],"joule":[[138,134,249,39,11,237],[138,134,249,40,11,236],[139,134,249,42,11,236],[137,134,249,45,11,229],[137,134,249,45,11,229]],"kepler":[[132,137,249,69,20,195],[133,138,248,45,21,221],[124,141,248,57,29,191],[116,140,248,16,25,216],[116,140,248,16,25,216]],"khayyam":[[122,152,249,51,13,193],[121,152,249,50,13,192],[127,153,249,57,14,197],[131,154,249,61,16,201],[131,154,249,61,16,201]],"klein":[[114,136,249,47,18,181],[111,136,249,43,19,179],[113,136,249,46,18,180],[117,136,249,54,18,180],[117,136,249,54,18,180]],"laplace":[[133,134,249,58,14,208],[128,134,249,57,14,199],[122,136,249,59,17,185],[115,138,248,43,22,187],[115,138,248,43,22,187]],"lavoisier":[[131,133,249,66,12,196],[126,132,247,64,11,188],[127,136,248,56,18,198],[116,136,248,41,18,191],[116,136,248,41,18,191]],"leibniz":[[139,152,249,53,12,225],[138,153,249,41,13,235],[136,153,247,38,16,234],[128,151,248,29,8,227],[128,151,248,29,8,227]],"liuhui":[[126,134,249,59,13,193],[126,134,249,61,13,191],[124,134,249,61,13,187],[127,134,249,62,14,192],[127,134,249,62,14,192]],"mahavira":[[139,154,249,69,16,209],[138,154,249,68,16,208],[132,154,249,62,16,202],[125,157,249,57,24,193],[125,157,249,57,24,193]],"mendel":[[129,140,249,65,27,193],[130,140,248,51,25,209],[137,140,248,50,24,224],[130,144,247,48,35,212],[130,144,247,48,35,212]],"menelaus":[[103,140,249,31,24,175],[104,140,249,32,24,176],[104,140,249,31,24,177],[118,139,249,51,24,185],[118,139,249,51,24,185]],"mersenne":[[115,134,249,46,14,184],[117,134,249,48,15,186],[117,134,249,47,13,187],[130,134,249,64,14,196],[130,134,249,64,14,196]],"mirror":[[145,134,249,84,15,206],[144,134,249,83,15,205],[144,134,249,83,15,205],[128,138,249,70,22,187],[128,138,249,70,22,187]],"mobius":[[130,139,249,39,22,221],[130,138,249,42,21,218],[131,139,249,26,21,236],[131,138,249,29,20,233],[131,138,249,29,20,233]],"monge":[[145,136,249,82,19,208],[145,137,249,82,20,208],[143,138,249,84,21,202],[132,138,249,72,22,192],[132,138,249,72,22,192]],"napier":[[139,154,249,64,16,214],[139,153,249,63,15,215],[134,154,249,58,17,210],[136,154,249,63,18,209],[136,154,249,63,18,209]],"newton":[[130,134,249,60,12,200],[129,133,249,59,11,199],[129,134,249,59,12,199],[129,134,249,63,13,195],[129,134,249,63,13,195]],"noether":[[132,138,249,60,20,204],[129,137,248,39,19,219],[132,138,248,45,20,219],[134,137,248,57,20,211],[134,137,248,57,20,211]],"oresme":[[138,133,249,77,12,199],[139,133,249,78,12,200],[137,134,249,76,13,198],[135,134,249,74,13,196],[135,134,249,74,13,196]],"pappus":[[132,134,249,48,12,216],[133,134,248,45,12,221],[143,134,248,53,13,233],[131,137,248,15,17,247],[131,137,248,15,17,247]],"pascal":[[119,139,249,56,24,182],[119,139,249,55,24,183],[120,138,249,56,23,184],[115,138,249,52,23,178],[115,138,249,52,23,178]],"peano":[[137,134,249,44,13,230],[137,134,249,49,13,225],[139,134,249,52,12,226],[136,135,249,51,14,221],[136,135,249,51,14,221]],"plato":[[127,152,249,56,13,198],[131,153,248,60,15,202],[128,153,248,58,15,198],[125,162,248,45,38,205],[125,162,248,45,38,205]],"poincare":[[137,133,249,69,12,205],[135,129,241,70,12,200],[126,132,247,45,12,207],[122,134,248,39,14,205],[122,134,248,39,14,205]],"polykleitos":[[142,136,249,82,17,202],[144,136,249,84,17,204],[142,135,249,82,16,202],[128,137,249,69,20,187],[128,137,249,69,20,187]],"poncelet":[[137,138,249,49,20,225],[137,139,249,49,22,225],[137,138,249,49,21,225],[133,141,249,47,26,219],[133,141,249,47,26,219]],"prime":[[142,140,249,79,25,205],[142,140,249,79,25,205],[137,141,249,76,28,198],[129,144,249,68,33,190],[129,144,249,68,33,190]],"ptolemy":[[112,157,249,45,26,179],[119,157,247,23,25,215],[117,157,248,42,25,192],[120,177,248,15,71,225],[120,177,248,15,71,225]],"pythagoras":[[130,153,249,49,14,211],[130,152,249,48,12,212],[129,153,249,53,14,205],[126,154,249,53,16,199],[126,154,249,53,16,199]],"ramanujan":[[133,134,249,72,14,194],[129,134,248,67,14,191],[134,134,248,74,15,194],[132,134,247,30,14,234],[132,134,247,30,14,234]],"ratio":[[136,134,249,64,12,208],[135,133,249,68,12,202],[136,134,249,68,13,204],[132,134,249,62,12,202],[132,134,249,62,12,202]],"recorde":[[137,133,249,53,10,221],[137,133,249,56,11,218],[137,133,249,58,11,216],[128,134,249,51,12,205],[128,134,249,51,12,205]],"riemann":[[131,152,249,60,12,202],[130,152,249,59,13,201],[130,152,249,59,13,201],[125,154,249,56,17,194],[125,154,249,56,17,194]],"roentgen":[[123,136,249,38,16,208],[123,136,249,42,18,204],[124,136,249,38,17,210],[119,136,249,34,17,204],[119,136,249,34,17,204]],"schrodinger":[[137,137,249,56,19,218],[138,135,247,60,17,216],[136,136,248,45,18,227],[128,136,247,25,18,231],[128,136,247,25,18,231]],"shannon":[[131,137,249,61,19,201],[129,136,248,54,17,204],[129,136,248,66,19,192],[128,137,248,61,21,196],[128,137,248,61,21,196]],"shenkuo":[[136,152,249,65,11,207],[125,152,248,55,13,195],[131,152,247,37,13,225],[128,153,248,30,14,226],[128,153,248,30,14,226]],"stevin":[[109,136,249,44,19,174],[109,136,249,46,19,172],[113,136,249,53,17,173],[120,136,249,60,17,180],[120,136,249,60,17,180]],"tartaglia":[[133,134,249,53,12,213],[133,134,249,57,12,209],[133,134,249,57,12,209],[132,134,249,52,12,212],[132,134,249,52,12,212]],"tesla":[[141,133,249,66,11,216],[142,133,249,68,11,216],[137,133,249,61,11,213],[134,134,249,73,13,195],[134,134,249,73,13,195]],"thales":[[133,155,249,53,19,213],[127,153,247,48,18,206],[128,154,248,43,16,213],[128,155,248,37,19,219],[128,155,248,37,19,219]],"theodorus":[[141,136,249,54,16,228],[140,136,249,55,16,225],[138,137,249,50,18,226],[141,136,249,61,17,221],[141,136,249,61,17,221]],"turing":[[134,137,249,70,20,198],[133,138,249,69,21,197],[133,137,249,72,20,194],[126,139,249,65,24,187],[126,139,249,65,24,187]],"vitruvius":[[116,134,249,55,15,177],[116,134,249,55,15,177],[114,134,249,53,15,175],[120,134,249,59,15,181],[120,134,249,59,15,181]],"watt":[[147,136,249,59,16,235],[146,136,249,59,16,233],[145,136,249,64,16,226],[138,136,249,57,18,219],[138,136,249,57,18,219]],"zeno":[[117,134,249,34,12,200],[123,134,248,41,12,205],[120,134,248,23,13,217],[123,136,247,12,15,234],[123,136,247,12,15,234]],"zhangheng":[[112,152,249,41,11,183],[119,151,248,48,11,190],[129,159,248,63,30,195],[124,165,248,25,42,223],[124,165,248,25,42,223]]};
  /* 5단계는 화려한 상점 카드(heroes/) 대신, 4단계를 바탕으로 빛 테두리·금빛 윤곽만 더한 '또렷한 각성' 그림(heroes-s5c/)을 쓴다.
     불꽃·마법진·후광은 그림이 아니라 화면에서 따로 띄운다 → 움직여도 효과가 판처럼 같이 기울지 않는다. */
  var STAGE_DIR = ['heroes-base', 'heroes-s2', 'heroes-s3', 'heroes-s4', 'heroes-s5c'];
  var STAGE_EXT = ['png', 'png', 'png', 'png', 'webp'];
  var ASSET_BASE = (function () { try { var s = document.currentScript && document.currentScript.src; return s ? s.replace(/[^\/]*$/, '') : ''; } catch (e) { return ''; } })();
  var ART_TEX = {};
  function artTexture(id, st) {
    var THREE = three(), key = id + '@' + st;
    if (ART_TEX[key]) return ART_TEX[key];
    var rec = { img: null, clones: [] };
    new THREE.ImageLoader().load(ASSET_BASE + 'assets/' + STAGE_DIR[st - 1] + '/' + id + '.' + STAGE_EXT[st - 1], function (img) {
      rec.img = img;
      rec.clones.forEach(function (t) { t.image = img; t.needsUpdate = true; });
    }, undefined, function () { delete ART_TEX[key]; });
    ART_TEX[key] = rec; return rec;
  }
  /* 그림의 한 구역만 보여 주는 판 — 같은 그림을 머리·몸이 나눠 쓴다 */
  function regionSprite(rec, x0, y0, x1, y1, order) {
    var THREE = three();
    var t = new THREE.Texture(); t.anisotropy = 4; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
    if (rec.img) { t.image = rec.img; t.needsUpdate = true; } else rec.clones.push(t);
    t.repeat.set((x1 - x0) / 256, (y1 - y0) / 256);
    t.offset.set(x0 / 256, 1 - y1 / 256);
    var m = new THREE.SpriteMaterial({ map: t, transparent: true, alphaTest: 0.04, depthWrite: true });
    var sp = new THREE.Sprite(m); sp.renderOrder = order || 0; sp.userData.puppet = true;
    return sp;
  }
  function buildPuppet(hero, opts) {
    var THREE = three(), g = geos();
    var elem = opts.elem || hero.elem || 'light';
    var stage = opts.stage;
    if (!stage && window.getHero108Stage) { try { stage = window.getHero108Stage(hero.id); } catch (e) { } }
    stage = Math.max(1, Math.min(5, stage || 1));
    var E = (window.GNS_ELEM && window.GNS_ELEM[elem]) || null;
    var EC = col((E && E.color) || ELEM_COL[elem] || '#FFD76B');
    var P = PUPPET[hero.id][stage - 1], nX = P[0], nY = P[1], fY = P[2], hx0 = P[3], hy0 = P[4], hx1 = P[5];
    var K = 2.3 / 256;                   /* 그림 256px = 2.3 (발~머리 약 2) */
    var root = new THREE.Group();
    var tex = artTexture(hero.id, stage);
    /* 몸 — 목 조금 위부터 발까지 (머리와 겹치는 띠는 머리가 덮는다) */
    var ov = Math.round((nY - hy0) * 0.45), by0 = Math.max(0, nY - ov);   /* 몸 그림이 머리 아래쪽 절반까지 받쳐서, 고개를 기울여도 틈이 안 보인다 */
    var bodySp = regionSprite(tex, 0, by0, 256, 256, 1);
    bodySp.scale.set(256 * K, (256 - by0) * K, 1);
    bodySp.center.set(nX / 256, (256 - fY) / (256 - by0));
    var body = new THREE.Group(); body.add(bodySp); root.add(body);
    /* 머리 — 머리 상자에서 목까지, 목이 축 */
    var headSp = regionSprite(tex, hx0, hy0, hx1, nY, 2);
    headSp.scale.set((hx1 - hx0) * K, (nY - hy0) * K, 1);
    headSp.center.set((nX - hx0) / (hx1 - hx0), 0);
    var neckH = (fY - nY) * K;
    headSp.position.y = neckH;
    var head = new THREE.Group(); head.add(headSp); root.add(head);
    /* resTick·Show 가 돌리는 관절(보이지 않음) — 회전값을 그림 움직임으로 옮긴다 */
    var dummy = function () { var o = new THREE.Object3D(); root.add(o); return o; };
    var rig = { group: root, body: dummy(), head: dummy(), armL: dummy(), armR: dummy(), legL: dummy(), legR: dummy(), cape: null,
      puppet: { body: bodySp, head: headSp, neckH: neckH, bw: bodySp.scale.x, bh: bodySp.scale.y, hw: headSp.scale.x, hh: headSp.scale.y, wave: null },
      fx: {}, hero: hero, elem: elem, stage: stage, baseY: 0 };
    /* 👋 손 인사 말풍선 */
    var wv = emojiSprite('👋'); wv.position.set(0.55, neckH + (nY - hy0) * K * 0.9, 0); wv.visible = false; root.add(wv); rig.puppet.wave = wv;
    /* 속성 연출 — 발밑 고리 · 오라(3) · 마법진(4) */
    if (opts.fx !== false) {
      var F = new Part();
      F.add(g.torThin, EC, [0, 0.015, 0], [Math.PI / 2, 0, 0], [0.5, 0.5, 0.5], true);
      rig.fx.ring = F.bake(0); root.add(rig.fx.ring);
      if (stage >= 3) {
        var sm = new THREE.SpriteMaterial({ map: glowTexture(), color: EC, transparent: true, opacity: 0.3, depthWrite: false, blending: THREE.AdditiveBlending });
        rig.fx.aura = new THREE.Sprite(sm); rig.fx.aura.scale.set(2.2, 2.6, 1); rig.fx.aura.position.set(0, 1.0, 0); rig.fx.aura.renderOrder = 0; root.add(rig.fx.aura);
      }
      if (stage >= 4) {
        var cm = new THREE.MeshBasicMaterial({ map: circleTexture(), color: EC, transparent: true, opacity: 0.7, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
        rig.fx.circle = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5), cm); rig.fx.circle.rotation.x = -Math.PI / 2; rig.fx.circle.position.y = 0.02; root.add(rig.fx.circle);
      }
      if (stage >= 5) {
        /* 각성 — 머리 뒤 금빛 후광 + 위로 떠오르는 빛 알갱이 */
        var hm = new THREE.SpriteMaterial({ map: haloTexture(), color: 0xFFE6A0, transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending });
        rig.fx.haloSp = new THREE.Sprite(hm); rig.fx.haloSp.scale.set(1.25, 1.25, 1); rig.fx.haloSp.renderOrder = 0;
        rig.fx.haloSp.position.set(0, neckH + (nY - hy0) * K * 0.62, 0); root.add(rig.fx.haloSp);
        var pts = [];
        for (var i = 0; i < 16; i++) pts.push((Math.random() - 0.5) * 1.4, Math.random() * 2.2, (Math.random() - 0.5) * 0.4);
        var pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
        rig.fx.sparks = new THREE.Points(pg, new THREE.PointsMaterial({ color: mix(EC, col('#FFFFFF'), 0.5), size: 0.09, map: glowTexture(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
        root.add(rig.fx.sparks);
      }
    }
    if (opts.label) { var lab = labelSprite(hero, EC); lab.position.set(0, neckH + (nY - hy0) * K + 0.32, 0); root.add(lab); rig.fx.label = lab; }
    return rig;
  }
  function emojiSprite(ch) {
    var THREE = three(), S = 96, c = document.createElement('canvas'); c.width = c.height = S;
    var x = c.getContext('2d');
    x.fillStyle = 'rgba(255,255,255,.95)'; x.beginPath(); x.arc(S / 2, S / 2 - 4, 38, 0, Math.PI * 2); x.fill();
    x.beginPath(); x.moveTo(S / 2 - 14, S / 2 + 26); x.lineTo(S / 2 - 26, S - 4); x.lineTo(S / 2 + 2, S / 2 + 32); x.fill();
    x.font = '46px "Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
    x.fillText(ch, S / 2, S / 2 - 2);
    var sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
    sp.scale.set(0.5, 0.5, 1); sp.renderOrder = 5;
    return sp;
  }
  /* 관절 회전값 → 그림 인형 움직임 (하늘섬 resTick · 진도표 Show 둘 다 이걸로) */
  function puppetSync(r, t) {
    var p = r.puppet; if (!p) return;
    var walk = r.legL.rotation.x, armUp = Math.max(r.armR.rotation.z, -r.armL.rotation.z);
    var waving = r.armR.rotation.z > 1.2 && r.armL.rotation.z > -1.2;
    var jumping = r.armR.rotation.z > 1.2 && r.armL.rotation.z < -1.2;
    var breath = r.body.scale.y || 1;
    /* 몸: 숨쉬기(세로) · 걸음 흔들림 · 인사할 때 좌우로 들썩 · 뛸 때 늘어남 */
    var sy = breath * (jumping ? 1.05 : 1), sx = 1 / Math.sqrt(sy);
    if (r.rigid) { sy = 1; sx = 1; }   /* 하늘섬: 머리·몸이 한 장처럼 — 따로 움직여 목이 잘려 보이지 않게(2026-12-21) */
    p.body.scale.set(p.bw * sx, p.bh * sy, 1);
    var sway = walk * 0.16 + (waving ? Math.sin(t * 9) * 0.07 : 0) + r.body.rotation.z * 0.8;
    if (r.rigid) sway = 0;
    p.body.material.rotation = sway;
    /* 머리: 목을 축으로 갸웃(z)·두리번(y는 살짝 기울기로)·끄덕(x는 내려앉기) — 몸 흔들림을 조금 따라감 */
    /* 머리는 몸과 한 덩어리로 — 따로 까딱이지 않게(2026-12-18 원장님: 무섭다) */
    p.head.material.rotation = sway;
    p.head.position.y = p.neckH * sy;
    p.head.position.x = -Math.sin(sway) * p.neckH;
    if (p.wave) {
      p.wave.visible = waving;
      if (waving) { p.wave.material.rotation = Math.sin(t * 10) * 0.35; var k = 0.5 + Math.abs(Math.sin(t * 5)) * 0.06; p.wave.scale.set(k, k, 1); }
    }
  }
  /* 그림을 못 불러올 때 쓰는 3D 머리 */
  function make3DHead(lk, C, g, MM, LW) {
    var THREE = three(), hg = new THREE.Group();
    var H = new Part(), HR = 0.46, hy = 0.4;
    H.add(g.sph, C.skin, [0, hy, 0], 0, [HR, HR * 0.95, HR * 0.92]);
    H.add(g.cylLo, C.skin, [0, 0.02, 0], 0, [0.08, 0.1, 0.08], false, true);
    addHair(H, lk, C, g, HR, hy);
    addBeard(H, lk.beard, C, g, HR, hy);
    addAcc(H, lk.acc, C, g, HR, hy);
    hg.add(H.bake(LW));
    var faceGeo = new THREE.SphereGeometry(HR * 1.006, 28, 20, Math.PI / 2 - 0.95, 1.9, Math.PI * 0.3, Math.PI * 0.42);
    var face = new THREE.Mesh(faceGeo, new THREE.MeshToonMaterial({ map: faceTexture(lk), transparent: true, gradientMap: MM.grad, depthWrite: false }));
    face.scale.set(1, 0.95, 0.92); face.position.y = hy; face.renderOrder = 2;
    hg.add(face);
    return hg;
  }

  /* ---------- 머리 모양 — 위인을 알아보는 첫째 단서 ---------- */
  function addHair(H, lk, C, g, R, hy) {
    var st = lk.style || 'swept', hc = C.hair, hd = C.hairD, hl = mix(C.hair, col('#FFFFFF'), 0.25);
    function clump(x, y, z, rx, ry, rz, sx, sy, c) { H.add(g.cone, c || hc, [x, y, z], [rx, ry, rz], [sx, sy, sx * 0.8]); }
    if (st === 'bald') {
      [-1, 1].forEach(function (s) {
        H.add(g.sphLo, hc, [s * R * 0.86, hy - 0.02, -0.1], 0, [0.12, 0.15, 0.2]);
        H.add(g.sphLo, hd, [s * R * 0.8, hy - 0.1, -0.2], 0, [0.1, 0.12, 0.14]);
      });
      H.add(g.sphLo, hd, [0, hy - 0.05, -R * 0.82], 0, [0.26, 0.14, 0.12]);
      return;
    }
    var bob = (st === 'bob' || st === 'long' || st === 'twintail' || st === 'braid' || st === 'wavy');
    /* 정수리 — 앞쪽 가장자리를 들어 올려 이마·눈썹이 보이게 */
    H.add(g.cap, hc, [0, hy + 0.05, -0.03], [-0.34, 0, 0], [R * 1.07, R * 1.05, R * 1.07]);
    if (bob) H.add(g.capBack, hd, [0, hy + 0.02, -0.02], [0, 0, 0], [R * 1.09, R * 1.08, R * 1.09]);
    /* 앞머리 — 이마 위로 내려오는 덩어리 5개 */
    for (var i = 0; i < 5; i++) {
      var a = (i - 2) * 0.36;
      clump(Math.sin(a) * R * 0.78, hy + 0.2 - Math.abs(i - 2) * 0.03, Math.cos(a) * R * 0.74, 2.6, 0, -a * 0.9, 0.1, 0.26, i % 2 ? hc : hl);
    }
    [-1, 1].forEach(function (s) { clump(s * R * 0.9, hy - 0.06, R * 0.18, Math.PI, 0, s * 0.18, 0.09, 0.3, hd); });
    /* 머리 윤기 — 정수리 앞쪽 하이라이트 띠 */
    H.add(g.torHalf, mix(C.hair, col('#FFFFFF'), 0.55), [0, hy + R * 0.62, R * 0.12], [-0.55, 0, 0], [R * 0.78, R * 0.78, R * 0.6], false, true);
    if (st === 'spiky') {
      for (var k = 0; k < 11; k++) {
        var b = (k / 10 - 0.5) * 2.8, up = 0.5 + 0.5 * Math.cos(b);
        clump(Math.sin(b) * R * 0.74, hy + R * 0.8 + up * 0.08, -0.04 - Math.cos(b) * 0.14, -0.5, 0, -b * 0.8, 0.15, 0.5 + up * 0.18, k % 3 === 0 ? hl : (k % 2 ? hd : hc));
      }
      for (var k2 = 0; k2 < 5; k2++) { var b2 = (k2 / 4 - 0.5) * 2.2; clump(Math.sin(b2) * R * 0.6, hy + R * 0.3, -R * 0.78, -1.9, 0, -b2 * 0.6, 0.12, 0.34, hd); }
    }
    if (st === 'curl' || st === 'wavy' || st === 'messy') {
      var n = st === 'messy' ? 12 : 10;
      for (var m = 0; m < n; m++) {
        var c2 = m / n * Math.PI * 2, rr = R * (st === 'curl' ? 0.96 : 0.9);
        H.add(g.sphLo, m % 3 === 0 ? hl : (m % 2 ? hd : hc), [Math.sin(c2) * rr, hy + 0.2 + Math.cos(c2 * 2) * 0.05, Math.cos(c2) * rr * 0.85 - 0.06], 0, [0.14, 0.13, 0.14]);
      }
      if (st !== 'messy') for (var m2 = 0; m2 < 5; m2++) H.add(g.sphLo, m2 % 2 ? hd : hc, [(m2 - 2) * 0.14, hy + R * 0.86, -0.05], 0, [0.15, 0.13, 0.15]);
    }
    if (st === 'long' || st === 'wavy') {
      for (var j = 0; j < 7; j++) {
        var c3 = (j / 6 - 0.5) * 2.6;
        clump(Math.sin(c3) * R * 0.88, hy - 0.3, -Math.cos(c3) * R * 0.62 - 0.02, Math.PI - 0.15, 0, -c3 * 0.08, 0.13, 0.7, j % 2 ? hd : hc);
      }
    }
    if (st === 'swept') {
      H.add(g.sphLo, hl, [0.06, hy + R * 0.8, 0.14], [0.3, 0, -0.35], [0.3, 0.1, 0.22]);
      clump(0.2, hy + R * 0.74, 0.12, -0.9, 0, -1.1, 0.1, 0.34, hc);
    }
    if (st === 'bun') { H.add(g.sph, hc, [0, hy + R * 0.86, -R * 0.48], 0, [0.18, 0.17, 0.18]); H.add(g.torThin, C.trim, [0, hy + R * 0.86, -R * 0.48], [0.9, 0, 0], [0.16, 0.16, 0.16]); }
    if (st === 'ponytail') {
      H.add(g.cyl, C.trim, [0, hy + 0.14, -R * 0.98], [Math.PI / 2 - 0.4, 0, 0], [0.06, 0.05, 0.06]);
      clump(0, hy - 0.16, -R * 1.12, Math.PI + 0.25, 0, 0, 0.13, 0.6, hc);
    }
    if (st === 'twintail') [-1, 1].forEach(function (s) {
      H.add(g.sphLo, C.trim, [s * R * 0.92, hy + 0.12, -0.12], 0, [0.05, 0.05, 0.05]);
      clump(s * R * 1.05, hy - 0.2, -0.12, Math.PI, 0, s * 0.3, 0.13, 0.6, hc);
    });
    if (st === 'braid') for (var q = 0; q < 6; q++) H.add(g.sphLo, q % 2 ? hd : hc, [R * 0.55, hy - 0.12 - q * 0.11, R * 0.32 - q * 0.01], 0, [0.085, 0.075, 0.085]);
  }
  function addBeard(H, kind, C, g, R, hy) {
    if (!kind || kind === 'none') return;
    var bc = C.hair, bd = C.hairD, mz = R * 0.86;
    if (kind === 'stache' || kind === 'short' || kind === 'full' || kind === 'long') {
      [-1, 1].forEach(function (s) { H.add(g.cone, bc, [s * 0.06, hy - 0.13, mz + 0.02], [0, 0, s * 1.75], [0.035, 0.12, 0.03]); });
    }
    if (kind === 'goatee') { H.add(g.cone, bc, [0, hy - 0.33, R * 0.7], [Math.PI + 0.3, 0, 0], [0.06, 0.16, 0.05]); return; }
    if (kind === 'short') H.add(g.sphLo, bc, [0, hy - 0.26, R * 0.6], 0, [0.25, 0.13, 0.18]);
    if (kind === 'full') { H.add(g.sphLo, bc, [0, hy - 0.22, R * 0.5], 0, [0.36, 0.2, 0.24]); H.add(g.sphLo, bd, [0, hy - 0.34, R * 0.52], 0, [0.22, 0.12, 0.16]); }
    if (kind === 'long') {
      H.add(g.sphLo, bc, [0, hy - 0.24, R * 0.58], 0, [0.28, 0.14, 0.18]);
      H.add(g.cone, bc, [0, hy - 0.5, R * 0.62], [Math.PI + 0.22, 0, 0], [0.2, 0.42, 0.13]);
      H.add(g.cone, bd, [0, hy - 0.52, R * 0.66], [Math.PI + 0.25, 0, 0], [0.09, 0.32, 0.07]);
    }
  }
  function addAcc(H, kind, C, g, R, hy) {
    var top = hy + R * 0.92;
    switch (kind) {
      case 'crown':
        H.add(g.cyl, C.gold, [0, top + 0.04, 0], 0, [0.25, 0.11, 0.25]);
        for (var i = 0; i < 6; i++) { var a = i / 6 * Math.PI * 2; H.add(g.cone4, C.gold, [Math.sin(a) * 0.22, top + 0.17, Math.cos(a) * 0.22], 0, [0.055, 0.16, 0.055]); H.add(g.sphLo, C.goldD, [Math.sin(a) * 0.22, top + 0.26, Math.cos(a) * 0.22], 0, [0.025, 0.025, 0.025], false, true); }
        H.add(g.oct, C.elem, [0, top + 0.05, 0.25], 0, [0.05, 0.065, 0.035], true);
        break;
      case 'laurel':
        for (var l = 0; l < 14; l++) {
          var b = (l / 13) * Math.PI * 1.7 - Math.PI * 0.85 + Math.PI;
          H.add(g.sphLo, l % 2 ? C.leaf : shade(C.leaf, 0.75), [Math.sin(b) * R * 1.0, hy + R * 0.5 + Math.cos(b) * 0.02, Math.cos(b) * R * 0.98], [0, b, 0.6], [0.05, 0.03, 0.09]);
        }
        H.add(g.torThin, C.gold, [0, hy + R * 0.5, 0], [Math.PI / 2 - 0.2, 0, 0], [R, R, R]);
        break;
      case 'turban':
        H.add(g.sph, C.white, [0, top - 0.05, -0.03], 0, [R * 1.04, R * 0.6, R * 1.04]);
        H.add(g.tor, C.coat2, [0, top - 0.12, -0.02], [Math.PI / 2 - 0.1, 0, 0], [R * 0.98, R * 0.98, R * 0.98]);
        H.add(g.oct, C.elem, [0, top - 0.04, R * 1.0], 0, [0.06, 0.08, 0.04], true);
        break;
      case 'goggles':
        H.add(g.cyl, C.ink, [0, hy + 0.24, -0.02], [-0.2, 0, 0], [R * 1.05, 0.06, R * 1.02]);
        [-1, 1].forEach(function (sx) { H.add(g.tor, C.goldD, [sx * 0.15, hy + 0.27, R * 0.9], [-0.2, 0, 0], [0.09, 0.09, 0.09]); H.add(g.cyl, C.elemL, [sx * 0.15, hy + 0.27, R * 0.9], [Math.PI / 2 - 0.2, 0, 0], [0.08, 0.02, 0.08], true); });
        break;
      case 'beret':
        H.add(g.sph, C.cape, [0.06, top - 0.01, -0.04], [-0.1, 0, -0.25], [R * 1.05, 0.11, R * 1.0]);
        H.add(g.cylLo, C.cape2, [0.06, top + 0.1, -0.04], 0, [0.02, 0.06, 0.02]);
        break;
      case 'headband':
        H.add(g.cyl, C.elem, [0, hy + 0.24, -0.02], [-0.18, 0, 0], [R * 1.05, 0.07, R * 1.02]);
        H.add(g.cone, C.elem, [-0.1, hy + 0.12, -R * 1.02], [0.6, 0, 0.5], [0.06, 0.28, 0.02]);
        break;
      case 'helmet':
        H.add(g.cap, C.metal, [0, hy + 0.05, -0.01], [-0.12, 0, 0], [R * 1.14, R * 1.14, R * 1.14]);
        H.add(g.box, C.gold, [0, top + 0.03, 0], 0, [0.06, 0.16, R * 1.8]);
        H.add(g.cone, C.cape, [0, top + 0.16, -0.12], [-0.7, 0, 0], [0.07, 0.36, 0.05]);
        break;
      case 'wizard':
        H.add(g.cyl, C.cape, [0, top - 0.06, 0], 0, [R * 1.3, 0.04, R * 1.3]);
        H.add(g.cone, C.cape, [0, top + 0.3, -0.06], [-0.2, 0, 0.15], [R * 0.72, 0.72, R * 0.72]);
        H.add(g.cyl, C.trim, [0, top - 0.01, 0], 0, [R * 0.76, 0.05, R * 0.76]);
        H.add(g.oct, C.elem, [0.02, top + 0.1, R * 0.66], 0, [0.05, 0.06, 0.035], true);
        break;
      case 'horns':
        [-1, 1].forEach(function (sx) { H.add(g.cone, C.white, [sx * R * 0.62, top - 0.02, -0.02], [0, 0, -sx * 0.55], [0.07, 0.3, 0.07]); });
        break;
      case 'hood':
        H.add(g.capBob, C.cape, [0, hy + 0.03, -0.06], [-0.28, 0, 0], [R * 1.2, R * 1.2, R * 1.2]);
        break;
    }
  }
  /* ---------- 소품 (왼손) — 크게, 끝에 속성 보석 ---------- */
  function addProp(P, kind, C, g) {
    var hy = -0.32;
    switch (kind) {
      case 'staff': case 'spear': case 'scythe':
        P.add(g.cylLo, C.wood, [0, hy + 0.2, 0.06], 0, [0.028, 1.25, 0.028]);
        P.add(g.cyl, C.gold, [0, hy + 0.78, 0.06], 0, [0.045, 0.05, 0.045]);
        if (kind === 'staff') { P.add(g.torHalf, C.wood, [0, hy + 0.92, 0.06], [0, Math.PI / 2, 0], [0.1, 0.1, 0.1]); P.add(g.sph, C.elem, [0, hy + 0.93, 0.06], 0, [0.085, 0.085, 0.085], true); }
        if (kind === 'spear') P.add(g.cone4, C.metal, [0, hy + 0.95, 0.06], 0, [0.06, 0.26, 0.06]);
        if (kind === 'scythe') P.add(g.cone4, C.metal, [0.16, hy + 0.84, 0.06], [0, 0, -1.9], [0.04, 0.38, 0.02]);
        break;
      case 'wand': case 'quill':
        if (kind === 'quill') { P.add(g.cone, C.white, [0, hy + 0.12, 0.12], [0.5, 0, 0], [0.07, 0.4, 0.02]); P.add(g.cylLo, C.goldD, [0, hy - 0.04, 0.04], [0.5, 0, 0], [0.012, 0.1, 0.012]); }
        else { P.add(g.cylLo, C.wood, [0, hy + 0.12, 0.08], [0.5, 0, 0], [0.02, 0.38, 0.02]); P.add(g.oct, C.elem, [0, hy + 0.3, 0.19], 0, [0.05, 0.065, 0.05], true); }
        break;
      case 'orb':
        P.add(g.sph, C.elem, [0, hy - 0.02, 0.13], 0, [0.13, 0.13, 0.13], true);
        P.add(g.torThin, C.gold, [0, hy - 0.02, 0.13], [1.1, 0, 0.4], [0.16, 0.16, 0.16]);
        break;
      case 'sword': case 'axe': case 'hammer':
        P.add(g.cylLo, C.wood, [0, hy + 0.06, 0.06], 0, [0.024, 0.34, 0.024]);
        if (kind === 'sword') { P.add(g.box, C.metal, [0, hy + 0.48, 0.06], 0, [0.07, 0.56, 0.022]); P.add(g.cone4, C.metal, [0, hy + 0.8, 0.06], [0, Math.PI / 4, 0], [0.05, 0.1, 0.016]); P.add(g.box, C.gold, [0, hy + 0.2, 0.06], 0, [0.22, 0.05, 0.06]); P.add(g.oct, C.elem, [0, hy + 0.2, 0.1], 0, [0.03, 0.035, 0.02], true); }
        if (kind === 'axe') P.add(g.box, C.metal, [0.08, hy + 0.22, 0.06], [0, 0, 0.15], [0.17, 0.2, 0.03]);
        if (kind === 'hammer') { P.add(g.box, C.metal, [0, hy + 0.24, 0.06], 0, [0.26, 0.14, 0.14]); P.add(g.box, C.gold, [0, hy + 0.24, 0.06], 0, [0.1, 0.15, 0.15]); }
        break;
      case 'shield':
        P.add(g.cyl, C.gold, [-0.07, hy + 0.1, 0.02], [0, 0, Math.PI / 2], [0.23, 0.05, 0.23]);
        P.add(g.cyl, C.coat, [-0.1, hy + 0.1, 0.02], [0, 0, Math.PI / 2], [0.18, 0.02, 0.18], false, true);
        P.add(g.oct, C.elem, [-0.12, hy + 0.1, 0.02], 0, [0.04, 0.06, 0.06], true);
        break;
      case 'bow':
        P.add(g.torHalf, C.wood, [0, hy + 0.05, 0.08], [0, Math.PI / 2, Math.PI / 2], [0.34, 0.34, 0.34]);
        P.add(g.cylLo, C.white, [0, hy + 0.05, 0.08], 0, [0.006, 0.68, 0.006], false, true);
        break;
      case 'fan':
        P.add(g.cyl, C.trim, [0, hy + 0.14, 0.1], [Math.PI / 2, 0, 0], [0.24, 0.012, 0.24]);
        P.add(g.cyl, C.elem, [0, hy + 0.14, 0.108], [Math.PI / 2, 0, 0], [0.14, 0.01, 0.14], true);
        break;
      case 'compass':
        P.add(g.cone4, C.metal, [-0.03, hy + 0.14, 0.08], [Math.PI, 0, 0.18], [0.03, 0.34, 0.03]);
        P.add(g.cone4, C.metal, [0.03, hy + 0.14, 0.08], [Math.PI, 0, -0.18], [0.03, 0.34, 0.03]);
        P.add(g.sphLo, C.gold, [0, hy + 0.3, 0.08], 0, [0.04, 0.04, 0.04]);
        break;
      default: /* book */
        P.add(g.box, C.cape, [0, hy - 0.04, 0.12], [0.25, 0, 0], [0.26, 0.32, 0.08]);
        P.add(g.box, C.white, [0.01, hy - 0.04, 0.12], [0.25, 0, 0], [0.23, 0.3, 0.06], false, true);
        P.add(g.box, C.gold, [-0.12, hy - 0.04, 0.12], [0.25, 0, 0], [0.03, 0.33, 0.085], false, true);
    }
  }

  /* =====================================================================
     전시용 움직임 — stand 숨쉬기·두리번 · wave 오른팔 들어 인사 · step 제자리 걸음 · hop 콩 뛰기
     ===================================================================== */
  function Show(rig, seed) {
    this.rig = rig; this.state = 'wave'; this.t = 0; this.dur = 2.2; this.ph = (seed || 0) * 1.7;
    this.queue = ['stand', 'step', 'stand', 'wave', 'stand', 'hop', 'stand', 'wave'];
    this.qi = 0;
  }
  Show.prototype.play = function (st) { this.state = st; this.t = 0; this.dur = st === 'stand' ? 2.6 : (st === 'wave' ? 2.2 : (st === 'hop' ? 1.0 : 2.4)); };
  Show.prototype.tick = function (t, dt) {
    var r = this.rig, ph = this.ph, y = 0, s;
    this.t += dt;
    r.legL.rotation.x = 0; r.legR.rotation.x = 0; r.armL.rotation.set(0, 0, 0); r.armR.rotation.set(0, 0, 0);
    r.body.rotation.set(0, 0, 0); r.head.rotation.set(0, 0, 0); r.body.scale.y = 1;
    if (this.state === 'wave') {
      var up = Math.min(1, this.t / 0.3) * Math.min(1, Math.max(0, (this.dur - this.t) / 0.3));
      r.armR.rotation.z = up * (2.25 + Math.sin(t * 10 + ph) * 0.25);
      r.armL.rotation.z = -up * 0.15;
      r.head.rotation.z = -up * 0.14; r.head.rotation.y = Math.sin(t * 2.4) * 0.16; r.head.rotation.x = -up * 0.06;
      r.body.rotation.z = up * Math.sin(t * 10 + ph) * 0.03;
      y = Math.abs(Math.sin(t * 5)) * 0.02 * up;
      if (r.joints) {
        r.joints.elbowR.rotation.set(0, 0, up * (0.55 + Math.sin(t * 10 + ph) * 0.45));
        r.joints.elbowL.rotation.set(-0.35, 0, 0);
        r.joints.kneeL.rotation.x = 0.05; r.joints.kneeR.rotation.x = 0.05;
      }
    } else if (this.state === 'step') {
      s = Math.sin(this.t * 7.2);
      r.legL.rotation.x = s * 0.55; r.legR.rotation.x = -s * 0.55;
      r.armL.rotation.x = -s * 0.45; r.armR.rotation.x = s * 0.45;
      r.body.rotation.z = s * 0.03; y = Math.abs(s) * 0.05;
      r.head.rotation.y = Math.sin(t * 1.8) * 0.1; r.head.rotation.x = -0.04;
      if (r.joints) {
        r.joints.kneeL.rotation.x = Math.max(0, -s) * 0.85;
        r.joints.kneeR.rotation.x = Math.max(0, s) * 0.85;
        r.joints.elbowL.rotation.set(-0.35 - Math.max(0, s) * 0.35, 0, 0);
        r.joints.elbowR.rotation.set(-0.35 - Math.max(0, -s) * 0.35, 0, 0);
      }
    } else if (this.state === 'hop') {
      var k = Math.min(1, this.t / this.dur);
      y = Math.abs(Math.sin(k * Math.PI * 2)) * 0.2;
      r.armL.rotation.z = -1.7 * Math.sin(k * Math.PI); r.armR.rotation.z = 1.7 * Math.sin(k * Math.PI);
      r.legL.rotation.x = -0.25; r.legR.rotation.x = -0.25;
      r.head.rotation.x = -0.14 * Math.sin(k * Math.PI);
      if (r.joints) {
        var bend = Math.sin(k * Math.PI);
        r.joints.kneeL.rotation.x = 0.65 * bend; r.joints.kneeR.rotation.x = 0.65 * bend;
        r.joints.elbowL.rotation.set(0, 0, -0.45 * bend); r.joints.elbowR.rotation.set(0, 0, 0.45 * bend);
      }
    } else {
      r.armL.rotation.x = Math.sin(t * 1.3 + ph) * 0.06; r.armR.rotation.x = -Math.sin(t * 1.3 + ph) * 0.06;
      r.head.rotation.y = Math.sin(t * 0.7 + ph) * 0.4; r.head.rotation.x = Math.sin(t * 1.1) * 0.05;
      r.body.scale.y = 1 + Math.sin(t * 1.8 + ph) * 0.02; y = Math.sin(t * 1.8 + ph) * 0.012;
      if (r.joints) {
        r.joints.elbowL.rotation.set(-0.32 + Math.sin(t * 1.4 + ph) * 0.06, 0, 0);
        r.joints.elbowR.rotation.set(-0.22 - Math.sin(t * 1.4 + ph) * 0.06, 0, 0);
        r.joints.kneeL.rotation.x = 0.04; r.joints.kneeR.rotation.x = 0.04;
      }
    }
    if (r.cape) r.cape.rotation.x = 0.06 + Math.sin(t * 2.2 + ph) * 0.05 + (this.state === 'step' ? 0.1 : 0);
    r._showManaged = true;
    fxTick(r, t);
    r._showManaged = false;
    r.group.position.y = (r.baseY || 0) + y;
    if (this.t >= this.dur) { this.qi = (this.qi + 1) % this.queue.length; this.play(this.queue[this.qi]); }
  };
  /* 속성 연출 움직임 — 하늘섬 resTick 쪽에서도 부른다 */
  function fxTick(r, t) {
    if (r && r.puppet) puppetSync(r, t);
    if (r && r.joints && !r._showManaged) {
      var j = r.joints, ll = r.legL.rotation.x || 0, lr = r.legR.rotation.x || 0;
      var al = r.armL.rotation.x || 0, ar = r.armR.rotation.x || 0, arz = r.armR.rotation.z || 0;
      /* 무릎: 걷기·점프 시 자연스럽게 뒤로 굽힘 */
      j.kneeL.rotation.x = ll < -0.15 ? Math.min(0.9, -ll * 1.2) : 0.04;
      j.kneeR.rotation.x = lr < -0.15 ? Math.min(0.9, -lr * 1.2) : 0.04;
      /* 팔꿈치: 인사할 때 팔꿈치로 흔들기 + 걸을 때 팔꿈치 굽힘 */
      if (arz > 1.2) {
        j.elbowR.rotation.set(0, 0, 0.55 + Math.sin(t * 9.5) * 0.42);
        j.elbowL.rotation.set(-0.35, 0, 0);
      } else {
        j.elbowL.rotation.set(-0.32 - Math.max(0, -al) * 0.7, 0, 0);
        j.elbowR.rotation.set(-0.24 - Math.max(0, -ar) * 0.7, 0, 0);
      }
    }
    if (r && r.glbBones) {
      var b = r.glbBones;
      if (b.body) { b.body.rotation.copy(r.body.rotation); b.body.scale.y = r.body.scale.y || 1; }
      if (b.head) b.head.rotation.copy(r.head.rotation);
      if (b.armL) b.armL.rotation.copy(r.armL.rotation);
      if (b.armR) b.armR.rotation.copy(r.armR.rotation);
      if (b.legL) b.legL.rotation.copy(r.legL.rotation);
      if (b.legR) b.legR.rotation.copy(r.legR.rotation);
      if (r.joints) {
        if (b.elbowL) b.elbowL.rotation.copy(r.joints.elbowL.rotation);
        if (b.elbowR) b.elbowR.rotation.copy(r.joints.elbowR.rotation);
        if (b.kneeL) b.kneeL.rotation.copy(r.joints.kneeL.rotation);
        if (b.kneeR) b.kneeR.rotation.copy(r.joints.kneeR.rotation);
      }
    }
    if (r && r.stu && window.GNS_STU3D) window.GNS_STU3D.tick(r, t);
    var f = r && r.fx; if (!f) return;
    if (f.circle) f.circle.rotation.z = t * 0.35;
    if (f.aura) f.aura.material.opacity = 0.3 + Math.sin(t * 2.0) * 0.08;
    if (f.halo) f.halo.rotation.z = t * 0.5;
    if (f.haloSp) { f.haloSp.material.rotation = t * 0.25; f.haloSp.material.opacity = 0.75 + Math.sin(t * 2.2) * 0.15; }
    if (f.sparks) { var p = f.sparks.geometry.attributes.position; for (var i = 0; i < p.count; i++) { var yy = p.getY(i) + 0.006; p.setY(i, yy > 2.2 ? 0 : yy); } p.needsUpdate = true; }
  }
  /* 모델을 지울 때 — 병합 지오메트리와 얼굴 텍스처를 돌려준다(공용 재질·텍스처는 남김) */
  function dispose(rig) {
    var root = rig && (rig.group || rig); if (!root || !root.traverse) return;
    var keep = [M && M.toon, M && M.glow, M && M.line];
    root.traverse(function (o) {
      if (o.geometry && !(o.geometry.userData && o.geometry.userData.stuShared)) o.geometry.dispose();
      var m = o.material;
      if (m && keep.indexOf(m) < 0 && !(m.userData && m.userData.stuShared)) {
        if (m.map && m.map !== TX.circle && m.map !== TX.glow && m.map !== TX.halo) m.map.dispose();   /* 그림 인형은 복제 텍스처만 지워지고 원본 그림은 공용으로 남는다 */
        m.dispose();
      }
    });
  }

  /* =====================================================================
     🧊 3D 학생 뷰어 — 피팅룸 · 춤 미리보기 · 캐릭터 고르기 화면이 함께 쓴다
     studentViewer(canvas, { av:()=>아바타, sid:()=>학생id, dance:()=>춤id, dist, ty, spin, gold })
     · 화면에 보일 때만 그린다(30fps) · 끌면 돌아간다 · 옷만 바뀌면 다시 불러오지 않고 갈아입힌다
     ===================================================================== */
  /* 2026-12-25 v20 — 밝고 산뜻한 캐릭터 쇼케이스 조명: 하늘빛 반구광 + 정면 3/4 따뜻한 키 + 은은한 림 */
  function studioLights(scene) {
    var THREE = three();
    scene.add(new THREE.HemisphereLight(0xffffff, 0xc6d8ee, 0.95));
    scene.add(new THREE.AmbientLight(0xfff6ee, 0.22));
    var dl = new THREE.DirectionalLight(0xfff2df, 0.95); dl.position.set(1.7, 3.2, 3.8); scene.add(dl);
    var df = new THREE.DirectionalLight(0xbfe0ff, 0.42); df.position.set(-2.2, 2.4, -2.8); scene.add(df);
  }
  function studioRenderer(R) {
    var THREE = three();
    try {
      if (THREE.sRGBEncoding) R.outputEncoding = THREE.sRGBEncoding;
      if (THREE.ACESFilmicToneMapping) { R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.08; }
      else { R.toneMappingExposure = 1.08; }
    } catch (e) { }
  }
  function studentViewer(cv, o) {
    var THREE = three(); o = o || {};
    if (!THREE || !cv) return null;
    var R;
    try { R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true }); } catch (e) { return null; }
    R.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
    studioRenderer(R);
    var scene = new THREE.Scene();
    studioLights(scene);
    var floor = new THREE.Mesh(new THREE.CircleGeometry(1.25, 40), new THREE.MeshBasicMaterial({ color: 0x8FD3FF, transparent: true, opacity: 0.14 }));
    floor.rotation.x = -Math.PI / 2; floor.position.y = 0.005; scene.add(floor);
    var cam = new THREE.PerspectiveCamera(30, 1, 0.05, 60);
    var v = { rig: null, key: '', raf: 0, t0: performance.now(), yaw: o.yaw == null ? 0.35 : o.yaw, drag: null, last: 0, dead: false };
    cv.style.touchAction = 'pan-y'; cv.style.cursor = 'grab';
    cv.addEventListener('pointerdown', function (e) { v.drag = { x: e.clientX, y0: v.yaw }; try { cv.setPointerCapture(e.pointerId); } catch (er) { } });
    cv.addEventListener('pointermove', function (e) { if (v.drag) v.yaw = v.drag.y0 - (e.clientX - v.drag.x) * 0.012; });
    var up = function () { v.drag = null; }; cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    function avNow() { try { return o.av ? o.av() : {}; } catch (e) { return {}; } }
    function sync() {
      var av = avNow(), sid = o.sid ? o.sid() : '', key = String(sid) + '|' + JSON.stringify(av);
      if (key === v.key && v.rig) return;
      var mk = studentModelKey(av, sid);
      v.key = key;
      if (v.rig && v.rig.model === mk && v.rig.ready && v.rig.dress) { v.rig.dress(av); return; }
      if (v.rig) { scene.remove(v.rig.group); try { dispose(v.rig); } catch (e) { } v.rig = null; }
      var rig = buildStudent(av, sid, { onFail: function () { v.dead = true; if (o.onFail) o.onFail(); }, onLoad: function (r) { if (o.gold && window.GNS_STU3D) setTimeout(function () { window.GNS_STU3D.setGold(r, true); }, 0); } });
      if (rig && !rig.failed) { v.rig = rig; scene.add(rig.group); }
    }
    function loop(now) {
      v.raf = requestAnimationFrame(loop);
      if (now - v.last < 32) return; v.last = now;
      var r = cv.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight || !r.width) return;
      var w = Math.round(r.width), h = Math.round(r.height), pr = R.getPixelRatio();
      if (cv.width !== Math.round(w * pr) || cv.height !== Math.round(h * pr)) { R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
      sync();
      var t = (now - v.t0) / 1000, rig = v.rig;
      if (rig && rig.ready && rig.modelObj && window.GNS_STU3D) {
        window.GNS_STU3D.dance(rig, (o.dance && o.dance()) || 'idle', t);
        var off = rig.stuOffset || { x: 0, y: 0 }; rig.group.position.set(off.x, off.y, 0);
        rig._showManaged = true; fxTick(rig, t); rig._showManaged = false;
      }
      if (!v.drag && o.spin !== false) v.yaw += 0.0025;
      var d = o.dist || 7.6, ty = o.ty == null ? 1.2 : o.ty;
      cam.position.set(Math.sin(v.yaw) * d, ty + 0.55, Math.cos(v.yaw) * d); cam.lookAt(0, ty, 0);
      R.render(scene, cam);
    }
    v.raf = requestAnimationFrame(loop);
    return {
      refresh: function () { v.key = ''; },
      stop: function () { if (v.raf) cancelAnimationFrame(v.raf); v.raf = 0; },
      start: function () { if (!v.raf) v.raf = requestAnimationFrame(loop); },
      get failed() { return v.dead; }
    };
  }
  /* 📸 3D 학생 한 장 사진 — 작은 자리(산 야영지 등)에 쓸 정지 그림. 렌더러 하나를 나눠 쓰고 결과는 캐시 */
  var SNAP = { R: null, cache: {}, q: [] };
  function studentSnapshot(av, sid, w, h, cb, opt) {
    var THREE = three(); opt = opt || {};
    var key = String(sid) + '|' + JSON.stringify(av) + '|' + w + 'x' + h + '|' + (opt.pose || 'idle');
    if (SNAP.cache[key]) return cb(SNAP.cache[key]);
    if (!THREE) return cb(null);
    try {
      if (!SNAP.R) { SNAP.cv = document.createElement('canvas'); SNAP.R = new THREE.WebGLRenderer({ canvas: SNAP.cv, antialias: true, alpha: true, preserveDrawingBuffer: true }); studioRenderer(SNAP.R); }
    } catch (e) { return cb(null); }
    var scene = new THREE.Scene();
    studioLights(scene);
    var done = false;
    var rig = buildStudent(av, sid, { onFail: function () { if (!done) { done = true; cb(null); } } });
    if (!rig || rig.failed) return cb(null);
    scene.add(rig.group);
    var tries = 0;
    (function wait() {
      if (done) return;
      if (!(rig.ready && rig.modelObj && window.GNS_STU3D && rig.stu)) { if (++tries > 200) { done = true; return cb(null); } return setTimeout(wait, 60); }
      setTimeout(function () {
        window.GNS_STU3D.dance(rig, opt.pose || 'idle', opt.t || 0.6);
        rig._showManaged = true; fxTick(rig, 0); rig._showManaged = false;
        SNAP.R.setPixelRatio(1); SNAP.R.setSize(w, h, false);
        var cam = new THREE.PerspectiveCamera(30, w / h, 0.05, 60);
        cam.position.set(Math.sin(0.35) * 6.6, 1.7, Math.cos(0.35) * 6.6); cam.lookAt(0, 1.15, 0);
        SNAP.R.setClearColor(0x000000, 0); SNAP.R.render(scene, cam);
        var url = null; try { url = SNAP.cv.toDataURL('image/png'); } catch (e) { }
        try { dispose(rig); } catch (e) { }
        done = true; if (url) SNAP.cache[key] = url; cb(url);
      }, 120);
    })();
  }
  window.GNS_HERO3D = { build: build, heroById: heroById, Show: Show, fxTick: fxTick, dispose: dispose, version: 22, studentViewer: studentViewer, studentSnapshot: studentSnapshot, buildStudent: buildStudent, studentModelKey: studentModelKey, GLB_STUDENT: GLB_STUDENT };
})();
