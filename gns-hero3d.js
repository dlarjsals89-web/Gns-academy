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
  Part.prototype.bake = function (lineW) {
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
    [['toon', MM.toon], ['glow', MM.glow], ['line', MM.line]].forEach(function (pr) {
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
      oct: new THREE.OctahedronGeometry(1, 0)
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
    var headSprite = null;
    if (hero && opts.photo !== false) {
      headSprite = pictureHead(hero.id, function () { head.remove(headSprite); headSprite = null; head.add(make3DHead(lk, C, g, MM, LW)); });
      head.add(headSprite);
    } else head.add(make3DHead(lk, C, g, MM, LW));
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
    return { group: root, body: body, head: head, headSprite: headSprite, armL: armL, armR: armR, legL: legL, legR: legR, cape: cape, fx: fx, look: lk, hero: hero, elem: elem, stage: stage, baseY: 0 };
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


  /* ---------- 그림 머리 — assets/heroes-head/<id>.png (상점 기본 그림에서 자동으로 잘라 낸 머리) ---------- */
  var HEAD_CUT = {"ada":0.649,"ahmose":0.774,"alhazen":0.968,"aljabr":0.986,"ampere":0.726,"anaximander":0.903,"angle":0.779,"apollodorus":0.889,"apollonius":0.89,"archimedes":0.755,"aristotle":0.983,"bayes":0.852,"bell":0.747,"bernoulli":0.825,"biruni":0.986,"bohr":0.789,"boyle":0.85,"briggs":0.769,"brunelleschi":0.699,"burgi":0.858,"cantor":0.816,"chance":0.614,"choiseokjeong":0.698,"circle":0.988,"copernicus":0.989,"ctesibius":0.983,"curie":0.988,"curve":0.888,"davinci":0.847,"demorgan":0.695,"desargues":0.988,"descartes":0.829,"dinostratus":0.691,"diophantus":0.728,"durer":0.799,"edison":0.85,"einstein":0.7,"equal":0.988,"escher":0.789,"euclid":0.776,"eudoxus":0.984,"euler":0.685,"eutocius":0.982,"faraday":0.731,"fermat":0.988,"fibonacci":0.77,"foucault":0.768,"fourier":0.84,"fractio":0.702,"galileo":0.877,"galois":0.64,"gauss":0.652,"guericke":0.989,"harriot":0.823,"heisenberg":0.908,"hipparchus":0.79,"hooke":0.64,"hypatia":0.924,"ictinus":0.683,"imhotep":0.833,"jangyeongsil":0.694,"joule":0.621,"kepler":0.921,"khayyam":0.989,"klein":0.881,"laplace":0.798,"lavoisier":0.931,"leibniz":0.816,"liuhui":0.899,"mahavira":0.983,"mendel":0.887,"menelaus":0.797,"mersenne":0.873,"mirror":0.988,"mobius":0.643,"monge":0.933,"napier":0.912,"newton":0.874,"noether":0.81,"oresme":0.984,"pappus":0.726,"pascal":0.906,"peano":0.653,"plato":0.989,"poincare":0.896,"polykleitos":0.988,"poncelet":0.667,"prime":0.909,"ptolemy":0.981,"pythagoras":0.862,"ramanujan":0.984,"ratio":0.838,"recorde":0.737,"riemann":0.986,"roentgen":0.706,"schrodinger":0.733,"shannon":0.849,"shenkuo":0.983,"stevin":0.904,"tartaglia":0.764,"tesla":0.808,"thales":0.849,"theodorus":0.686,"turing":0.907,"vitruvius":0.988,"watt":0.682,"zeno":0.735,"zhangheng":0.983};   /* 그림 속 턱 위치(위에서부터 비율) — 턱을 목에 맞춘다 */
  var HEAD_BASE = (function () { try { var s = document.currentScript && document.currentScript.src; return s ? s.replace(/[^\/]*$/, '') : ''; } catch (e) { return ''; } })();
  var HEAD_TEX = {};
  function pictureHead(id, onFail) {
    var THREE = three();
    var tex = HEAD_TEX[id];
    if (!tex) {
      tex = HEAD_TEX[id] = new THREE.TextureLoader().load(HEAD_BASE + 'assets/heroes-head/' + id + '.png', undefined, undefined, function () { delete HEAD_TEX[id]; if (onFail) onFail(); });
      tex.anisotropy = 4;
    }
    var mat = new THREE.SpriteMaterial({ map: tex, transparent: true, alphaTest: 0.08, depthWrite: true });
    var sp = new THREE.Sprite(mat);
    var size = 1.32, cut = HEAD_CUT[id] || 0.92;
    sp.center.set(0.5, Math.max(0, 1 - cut - 0.03));   /* 턱 = 목 */
    sp.scale.set(size, size, 1);
    sp.position.set(0, 0.02, 0.06);
    sp.userData.pictureHead = true;
    return sp;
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
      r.armR.rotation.z = up * (2.4 + Math.sin(t * 10 + ph) * 0.35);
      r.armL.rotation.z = -up * 0.15;
      r.head.rotation.z = -up * 0.14; r.head.rotation.y = Math.sin(t * 2.4) * 0.12;
      r.body.rotation.z = up * Math.sin(t * 10 + ph) * 0.03;
      y = Math.abs(Math.sin(t * 5)) * 0.02 * up;
    } else if (this.state === 'step') {
      s = Math.sin(this.t * 7.2);
      r.legL.rotation.x = s * 0.5; r.legR.rotation.x = -s * 0.5;
      r.armL.rotation.x = -s * 0.45; r.armR.rotation.x = s * 0.45;
      r.body.rotation.z = s * 0.03; y = Math.abs(s) * 0.05;
    } else if (this.state === 'hop') {
      var k = Math.min(1, this.t / this.dur);
      y = Math.abs(Math.sin(k * Math.PI * 2)) * 0.2;
      r.armL.rotation.z = -1.7 * Math.sin(k * Math.PI); r.armR.rotation.z = 1.7 * Math.sin(k * Math.PI);
      r.legL.rotation.x = -0.2; r.legR.rotation.x = -0.2;
    } else {
      r.armL.rotation.x = Math.sin(t * 1.3 + ph) * 0.06; r.armR.rotation.x = -Math.sin(t * 1.3 + ph) * 0.06;
      r.head.rotation.y = Math.sin(t * 0.7 + ph) * 0.4; r.head.rotation.x = Math.sin(t * 1.1) * 0.04;
      r.body.scale.y = 1 + Math.sin(t * 1.8 + ph) * 0.02; y = Math.sin(t * 1.8 + ph) * 0.012;
    }
    if (r.cape) r.cape.rotation.x = 0.06 + Math.sin(t * 2.2 + ph) * 0.05 + (this.state === 'step' ? 0.1 : 0);
    fxTick(r, t);
    r.group.position.y = (r.baseY || 0) + y;
    if (this.t >= this.dur) { this.qi = (this.qi + 1) % this.queue.length; this.play(this.queue[this.qi]); }
  };
  /* 속성 연출 움직임 — 하늘섬 resTick 쪽에서도 부른다 */
  function fxTick(r, t) {
    /* 그림 머리는 판이라 회전 대신 기울기로 — 고개 갸웃·끄덕임이 보이게 */
    if (r && r.headSprite && r.head) {
      r.headSprite.material.rotation = -r.head.rotation.z * 1.2 + r.head.rotation.y * 0.18;
      r.headSprite.position.y = 0.02 - Math.max(0, r.head.rotation.x) * 0.12;
    }
    var f = r && r.fx; if (!f) return;
    if (f.circle) f.circle.rotation.z = t * 0.35;
    if (f.aura) f.aura.material.opacity = 0.3 + Math.sin(t * 2.0) * 0.08;
    if (f.halo) f.halo.rotation.z = t * 0.5;
    if (f.sparks) { var p = f.sparks.geometry.attributes.position; for (var i = 0; i < p.count; i++) { var yy = p.getY(i) + 0.006; p.setY(i, yy > 1.9 ? 0 : yy); } p.needsUpdate = true; }
  }
  /* 모델을 지울 때 — 병합 지오메트리와 얼굴 텍스처를 돌려준다(공용 재질·텍스처는 남김) */
  function dispose(rig) {
    var root = rig && (rig.group || rig); if (!root || !root.traverse) return;
    var keep = [M && M.toon, M && M.glow, M && M.line];
    root.traverse(function (o) {
      if (o.geometry) o.geometry.dispose();
      var m = o.material;
      if (m && keep.indexOf(m) < 0) {
        if (m.map && m.map !== TX.circle && m.map !== TX.glow && !(o.userData && o.userData.pictureHead)) m.map.dispose();
        m.dispose();
      }
    });
  }

  window.GNS_HERO3D = { build: build, heroById: heroById, Show: Show, fxTick: fxTick, dispose: dispose, version: 4 };
})();
