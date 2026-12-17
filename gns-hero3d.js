/* =====================================================================
   GNS · 3D 위인 캐릭터 — gns-hero3d.js
   heroes-108.js 의 look(피부·머리·옷·망토·장신구·소품)으로 SD(머리 큰) 3D 캐릭터를 만든다.
   · 3D 하늘섬(math-3d.html) — 학생 캐릭터가 대표 위인 모습으로 걷고 · 서고 · 손 흔든다
   · 진도표(world.html) — 학생 카드에 대표 위인이 서서 숨 쉬고 · 팔 들어 인사한다
   부위(다리·몸·팔·머리)마다 조각을 한 덩어리로 병합해서 캐릭터 하나 = 드로우콜 7~9개.
   관절 이름·회전 방향은 하늘섬 거주 학생(resTick)과 같다: armR.rotation.z + 가 오른팔 들기.
   필요: window.THREE (r128). 선택: window.GNS_HEROES_108 · window.GNS_ELEM (heroes-108.js)
   ===================================================================== */
(function () {
  'use strict';
  var T = null;
  function three() { return T || (T = window.THREE); }

  var ELEM_COL = { fire: '#FF7A4C', water: '#4FB8FF', grass: '#37C98F', light: '#FFD76B', dark: '#A98BFF' };
  var DEF_LOOK = { skin: '#F7D8BC', hair: '#3A2A22', hairD: '#241812', eye: '#3A3A55', coat: '#2B4B7C', coat2: '#1A3256',
    trim: '#F2C868', pants: '#1E3557', boot: '#13243C', cape: '#7A2C36', cape2: '#4E1A22', style: 'swept', beard: 'none',
    acc: 'none', prop: 'book', blush: 0.2 };

  function heroById(id) {
    var L = window.GNS_HEROES_108;
    if (!L || !id) return null;
    for (var i = 0; i < L.length; i++) if (L[i].id === id) return L[i];
    return null;
  }
  function col(hex, fb) {
    var THREE = three();
    try { return new THREE.Color(hex || fb || '#888888'); } catch (e) { return new THREE.Color(fb || '#888888'); }
  }

  /* ---------- 병합 — 부위 하나의 조각들을 정점색 메시 1~2개로 ---------- */
  var MAT = null, GLOW = null, SMOOTH = null;
  function mats() {
    var THREE = three();
    if (!MAT) {
      MAT = new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, roughness: 0.72, metalness: 0.04, flatShading: true });
      SMOOTH = new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, roughness: 0.62, metalness: 0.0, emissive: 0x2a1c14, emissiveIntensity: 0.35 });
      GLOW = new THREE.MeshBasicMaterial({ color: 0xffffff, vertexColors: true });
    }
    return { std: MAT, glow: GLOW, smooth: SMOOTH };
  }
  /* smooth: 얼굴처럼 매끈하게 비출 부위 (머리) */
  function Part(smooth) { this.items = []; this.smooth = !!smooth; }
  /* geo: 지오메트리 · c: 색 · pos/rot/scl: 배열 · glow: 빛나는 조각 */
  Part.prototype.add = function (geo, c, pos, rot, scl, glow) {
    this.items.push({ g: geo, c: c, p: pos || [0, 0, 0], r: rot || [0, 0, 0], s: scl || [1, 1, 1], glow: !!glow });
    return this;
  };
  Part.prototype.bake = function () {
    var THREE = three(), M = mats();
    var buckets = { std: { p: [], n: [], c: [] }, glow: { p: [], n: [], c: [] } };
    var m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    this.items.forEach(function (it) {
      var g = it.g.index ? it.g.toNonIndexed() : it.g.clone();
      e.set(it.r[0], it.r[1], it.r[2]); q.setFromEuler(e);
      m4.compose(new THREE.Vector3(it.p[0], it.p[1], it.p[2]), q, new THREE.Vector3(it.s[0], it.s[1], it.s[2]));
      g.applyMatrix4(m4);
      if (!g.attributes.normal) g.computeVertexNormals();
      var p = g.attributes.position.array, n = g.attributes.normal.array, cnt = g.attributes.position.count;
      var bk = it.glow ? buckets.glow : buckets.std, cc = it.c;
      for (var i = 0; i < cnt; i++) {
        bk.p.push(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]);
        bk.n.push(n[i * 3], n[i * 3 + 1], n[i * 3 + 2]);
        bk.c.push(cc.r, cc.g, cc.b);
      }
      g.dispose();
    });
    var out = new THREE.Group();
    var self = this;
    ['std', 'glow'].forEach(function (k) {
      var bk = buckets[k]; if (!bk.p.length) return;
      var geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(bk.p, 3));
      geo.setAttribute('normal', new THREE.Float32BufferAttribute(bk.n, 3));
      geo.setAttribute('color', new THREE.Float32BufferAttribute(bk.c, 3));
      geo.computeBoundingSphere();
      out.add(new THREE.Mesh(geo, k === 'glow' ? M.glow : (self.smooth ? M.smooth : M.std)));
    });
    return out;
  };

  /* ---------- 공용 지오메트리 (한 번만 만든다) ---------- */
  var G = null;
  function geos() {
    if (G) return G;
    var THREE = three();
    G = {
      box: new THREE.BoxGeometry(1, 1, 1),
      sph: new THREE.SphereGeometry(1, 14, 10),
      sphLo: new THREE.SphereGeometry(1, 8, 6),
      cap: new THREE.SphereGeometry(1, 16, 10, 0, Math.PI * 2, 0, Math.PI * 0.56),
      capBob: new THREE.SphereGeometry(1, 16, 10, 0, Math.PI * 2, 0, Math.PI * 0.74),
      cone: new THREE.ConeGeometry(1, 1, 8),
      cone4: new THREE.ConeGeometry(1, 1, 4),
      cyl: new THREE.CylinderGeometry(1, 1, 1, 10),
      cylLo: new THREE.CylinderGeometry(1, 1, 1, 6),
      robe: new THREE.CylinderGeometry(0.8, 1, 1, 8),
      tor: new THREE.TorusGeometry(1, 0.16, 6, 18),
      torHalf: new THREE.TorusGeometry(1, 0.08, 5, 14, Math.PI),
      oct: new THREE.OctahedronGeometry(1, 0)
    };
    return G;
  }

  /* =====================================================================
     build(heroOrId, opts) → rig { group, body, head, armL, armR, legL, legR, cape, look, hero }
     opts.elem — 속성 색 덮어쓰기 · opts.glowFoot — 발밑 속성 고리(기본 true)
     ===================================================================== */
  function build(heroOrId, opts) {
    var THREE = three(); if (!THREE) return null;
    opts = opts || {};
    var hero = (typeof heroOrId === 'string') ? heroById(heroOrId) : heroOrId;
    var lk = Object.assign({}, DEF_LOOK, (hero && hero.look) || {});
    var elem = opts.elem || (hero && hero.elem) || 'light';
    var E = (window.GNS_ELEM && window.GNS_ELEM[elem]) || null;
    var EC = col((E && E.color) || ELEM_COL[elem] || '#FFD76B');
    var g = geos();
    var C = {
      skin: col(lk.skin), skinD: col(lk.skinD || lk.skin), hair: col(lk.hair), hairD: col(lk.hairD || lk.hair),
      eye: col(lk.eye), coat: col(lk.coat), coat2: col(lk.coat2 || lk.coat), trim: col(lk.trim), pants: col(lk.pants),
      boot: col(lk.boot), cape: col(lk.cape), cape2: col(lk.cape2 || lk.cape), white: col('#FFFFFF'), ink: col('#1E1A26'),
      blush: col('#FF9A9A'), gold: col('#F5C451'), metal: col('#B9C3D1'), wood: col('#8A5A34'), leaf: col('#4FAE5A'), elem: EC
    };

    var root = new THREE.Group();
    /* --- 다리 (관절 y=0.52, 아래로 매달림) --- */
    function leg(x) {
      var pv = new THREE.Group(); pv.position.set(x, 0.52, 0);
      var P = new Part();
      P.add(g.box, C.pants, [0, -0.2, 0], 0, [0.2, 0.42, 0.22]);
      P.add(g.box, C.boot, [0, -0.44, 0.04], 0, [0.24, 0.16, 0.32]);
      pv.add(P.bake()); root.add(pv); return pv;
    }
    var legL = leg(-0.13), legR = leg(0.13);

    /* --- 몸 (관절 y=0.52) --- */
    var body = new THREE.Group(); body.position.y = 0.52;
    var B = new Part();
    B.add(g.box, C.coat, [0, 0.27, 0], 0, [0.56, 0.52, 0.38]);                 // 상의
    B.add(g.robe, C.coat2, [0, 0.02, 0], 0, [0.36, 0.3, 0.26]);                // 옷자락(로브)
    B.add(g.box, C.trim, [0, 0.07, 0], 0, [0.6, 0.08, 0.41]);                  // 허리띠
    B.add(g.box, C.trim, [0, 0.33, 0.195], 0, [0.08, 0.42, 0.02]);             // 앞섶 장식
    B.add(g.box, C.coat2, [0, 0.52, 0], 0, [0.46, 0.08, 0.34]);                // 목둘레
    body.add(B.bake());

    /* 망토 — 몸에 붙어 같이 흔들린다 (cape 피벗은 어깨) */
    var cape = new THREE.Group(); cape.position.set(0, 0.5, -0.2);
    var CP = new Part();
    CP.add(g.box, C.cape, [0, -0.33, -0.02], [0.08, 0, 0], [0.58, 0.72, 0.04]);
    CP.add(g.box, C.cape2, [0, -0.33, 0.0], [0.08, 0, 0], [0.5, 0.64, 0.02]);
    CP.add(g.box, C.trim, [0, 0.02, 0.02], 0, [0.6, 0.06, 0.06]);
    cape.add(CP.bake()); body.add(cape);

    /* --- 팔 (어깨 관절, 아래로 매달림) — 왼손에 소품 --- */
    function arm(x, withProp) {
      var pv = new THREE.Group(); pv.position.set(x, 0.47, 0);
      var P = new Part();
      P.add(g.box, C.coat, [0, -0.16, 0], 0, [0.15, 0.34, 0.16]);
      P.add(g.box, C.trim, [0, -0.32, 0], 0, [0.17, 0.05, 0.18]);
      P.add(g.sphLo, C.skin, [0, -0.39, 0], 0, [0.085, 0.085, 0.085]);
      if (withProp) addProp(P, lk.prop, C, g);
      pv.add(P.bake()); body.add(pv); return pv;
    }
    var armL = arm(-0.36, true), armR = arm(0.36, false);

    /* --- 머리 (목 관절 y=0.56 · SD 비율로 크게) --- */
    var head = new THREE.Group(); head.position.y = 0.56;
    var H = new Part(true), HR = 0.42, hy = 0.4;
    H.add(g.sph, C.skin, [0, hy, 0], 0, [HR, HR * 0.96, HR * 0.94]);
    H.add(g.sphLo, C.skin, [-HR * 0.98, hy - 0.02, 0], 0, [0.06, 0.09, 0.06]);  // 귀
    H.add(g.sphLo, C.skin, [HR * 0.98, hy - 0.02, 0], 0, [0.06, 0.09, 0.06]);
    /* 눈 — 큰 SD 눈 + 반짝임 */
    var eyeW = lk.eyeStyle === 'narrow' || lk.eyeStyle === 'sleepy' ? 0.5 : (lk.eyeStyle === 'wide' || lk.eyeStyle === 'sparkle' ? 1.12 : 0.85);
    [-1, 1].forEach(function (sx) {
      H.add(g.sphLo, C.ink, [sx * 0.15, hy - 0.04, HR * 0.9], 0, [0.072, 0.085 * eyeW + 0.02, 0.03]);
      H.add(g.sphLo, C.eye, [sx * 0.15, hy - 0.06, HR * 0.92], 0, [0.05, 0.05 * eyeW + 0.012, 0.02]);
      H.add(g.sphLo, C.white, [sx * 0.15 + 0.022, hy - 0.01, HR * 0.94], 0, [0.022, 0.022, 0.01], true);
      if ((lk.blush || 0) > 0.05) H.add(g.sphLo, C.blush, [sx * 0.25, hy - 0.15, HR * 0.8], 0, [0.06, 0.03, 0.02]);
    });
    H.add(g.box, C.ink, [0, hy - 0.2, HR * 0.9], 0, [0.07, 0.018, 0.02]);       // 입
    addHair(H, lk, C, g, HR, hy);
    addBeard(H, lk.beard, C, g, HR, hy);
    addAcc(H, lk.acc, C, g, HR, hy);
    head.add(H.bake()); body.add(head);
    root.add(body);

    /* 발밑 속성 고리 */
    if (opts.glowFoot !== false) {
      var F = new Part();
      F.add(g.tor, C.elem, [0, 0.02, 0], [Math.PI / 2, 0, 0], [0.42, 0.42, 0.42], true);
      root.add(F.bake());
    }
    root.traverse(function (o) { if (o.isMesh) { o.castShadow = !!opts.shadow; } });
    return { group: root, body: body, head: head, armL: armL, armR: armR, legL: legL, legR: legR, cape: cape, look: lk, hero: hero, elem: elem };
  }

  /* ---------- 머리 모양 ---------- */
  function addHair(H, lk, C, g, R, hy) {
    var st = lk.style || 'swept', hc = C.hair, hd = C.hairD;
    if (st === 'bald') {
      H.add(g.sphLo, hd, [-R * 0.9, hy - 0.02, -0.08], 0, [0.09, 0.12, 0.14]);
      H.add(g.sphLo, hd, [R * 0.9, hy - 0.02, -0.08], 0, [0.09, 0.12, 0.14]);
      return;
    }
    var bob = (st === 'bob' || st === 'long' || st === 'twintail' || st === 'braid');
    H.add(bob ? g.capBob : g.cap, hc, [0, hy + 0.03, -0.02], [-0.18, 0, 0], [R * 1.07, R * 1.07, R * 1.07]);
    /* 앞머리 */
    H.add(g.sphLo, hc, [-0.13, hy + 0.27, R * 0.62], [0.4, 0, 0.3], [0.17, 0.09, 0.12]);
    H.add(g.sphLo, hc, [0.12, hy + 0.28, R * 0.62], [0.4, 0, -0.35], [0.19, 0.09, 0.12]);
    if (st === 'long' || st === 'wavy') {
      H.add(g.box, hc, [0, hy - 0.18, -R * 0.62], [0.12, 0, 0], [R * 1.75, 0.62, 0.2]);
      H.add(g.box, hd, [-R * 0.86, hy - 0.12, -0.05], 0, [0.14, 0.5, 0.42]);
      H.add(g.box, hd, [R * 0.86, hy - 0.12, -0.05], 0, [0.14, 0.5, 0.42]);
    }
    if (st === 'wavy' || st === 'curl' || st === 'messy') {
      var n = st === 'messy' ? 6 : 5;
      for (var i = 0; i < n; i++) {
        var a = (i / (n - 1) - 0.5) * 2.6;
        H.add(g.sphLo, i % 2 ? hd : hc, [Math.sin(a) * R * 0.92, hy + 0.18 + Math.cos(a) * 0.1, Math.cos(a) * -R * 0.45], 0, [0.12, 0.12, 0.12]);
      }
    }
    if (st === 'spiky') {
      for (var k = 0; k < 7; k++) {
        var b = (k / 6 - 0.5) * 2.4;
        H.add(g.cone, k % 2 ? hd : hc, [Math.sin(b) * R * 0.7, hy + R * 0.88, -0.05 + Math.cos(b) * -0.12], [-0.3, 0, -b * 0.55], [0.1, 0.26, 0.1]);
      }
    }
    if (st === 'swept') H.add(g.box, hc, [0.05, hy + R * 0.82, 0.08], [0.2, 0, -0.25], [0.5, 0.12, 0.36]);
    if (st === 'bun') H.add(g.sph, hc, [0, hy + R * 0.92, -R * 0.42], 0, [0.17, 0.16, 0.17]);
    if (st === 'ponytail') {
      H.add(g.sphLo, hd, [0, hy + 0.12, -R * 0.98], 0, [0.08, 0.08, 0.08]);
      H.add(g.cone, hc, [0, hy - 0.14, -R * 1.08], [0.2, 0, Math.PI], [0.12, 0.48, 0.12]);
    }
    if (st === 'twintail') {
      [-1, 1].forEach(function (sx) { H.add(g.cone, hc, [sx * R * 1.05, hy - 0.08, -0.08], [0, 0, Math.PI + sx * 0.25], [0.12, 0.5, 0.12]); });
    }
    if (st === 'braid') {
      for (var j = 0; j < 4; j++) H.add(g.sphLo, j % 2 ? hd : hc, [0, hy - 0.08 - j * 0.13, -R * 1.02], 0, [0.09, 0.08, 0.09]);
    }
  }
  function addBeard(H, kind, C, g, R, hy) {
    if (!kind || kind === 'none') return;
    var bc = C.hairD;
    if (kind === 'stache') { H.add(g.box, bc, [0, hy - 0.15, R * 0.92], [0, 0, 0], [0.2, 0.04, 0.04]); return; }
    if (kind === 'goatee') { H.add(g.cone, bc, [0, hy - 0.32, R * 0.78], [Math.PI, 0, 0], [0.06, 0.14, 0.06]); return; }
    H.add(g.box, bc, [0, hy - 0.15, R * 0.92], 0, [0.2, 0.04, 0.04]);
    if (kind === 'short') H.add(g.sphLo, bc, [0, hy - 0.27, R * 0.66], 0, [0.22, 0.12, 0.14]);
    if (kind === 'full') H.add(g.sphLo, bc, [0, hy - 0.24, R * 0.55], 0, [0.32, 0.18, 0.2]);
    if (kind === 'long') { H.add(g.sphLo, bc, [0, hy - 0.27, R * 0.66], 0, [0.22, 0.12, 0.14]); H.add(g.cone, bc, [0, hy - 0.48, R * 0.68], [Math.PI + 0.15, 0, 0], [0.15, 0.36, 0.1]); }
  }
  function addAcc(H, kind, C, g, R, hy) {
    var top = hy + R * 0.95;
    switch (kind) {
      case 'crown':
        H.add(g.cyl, C.gold, [0, top + 0.02, 0], 0, [0.24, 0.1, 0.24]);
        for (var i = 0; i < 5; i++) { var a = i / 5 * Math.PI * 2; H.add(g.cone4, C.gold, [Math.sin(a) * 0.2, top + 0.13, Math.cos(a) * 0.2], 0, [0.05, 0.12, 0.05]); }
        H.add(g.oct, C.elem, [0, top + 0.03, 0.24], 0, [0.04, 0.05, 0.03], true);
        break;
      case 'laurel':
        H.add(g.tor, C.leaf, [0, hy + R * 0.55, 0], [Math.PI / 2 - 0.25, 0, 0], [R * 0.98, R * 0.98, R * 0.98]);
        break;
      case 'turban':
        H.add(g.sph, C.coat2, [0, top - 0.04, -0.03], 0, [R * 1.0, R * 0.62, R * 1.0]);
        H.add(g.oct, C.elem, [0, top - 0.02, R * 0.92], 0, [0.045, 0.06, 0.03], true);
        break;
      case 'goggles':
        H.add(g.box, C.ink, [0, hy + 0.16, 0], 0, [R * 2.06, 0.06, R * 2.0]);
        [-1, 1].forEach(function (sx) { H.add(g.cyl, C.metal, [sx * 0.13, hy + 0.17, R * 0.98], [Math.PI / 2, 0, 0], [0.08, 0.05, 0.08]); });
        break;
      case 'beret':
        H.add(g.cyl, C.cape, [0.04, top - 0.02, -0.02], [-0.1, 0, -0.22], [R * 1.0, 0.07, R * 1.0]);
        break;
      case 'headband':
        H.add(g.cyl, C.elem, [0, hy + 0.2, 0], [-0.1, 0, 0], [R * 1.04, 0.06, R * 1.04]);
        break;
      case 'helmet':
        H.add(g.cap, C.metal, [0, hy + 0.05, -0.01], [-0.1, 0, 0], [R * 1.12, R * 1.12, R * 1.12]);
        H.add(g.box, C.gold, [0, top + 0.02, 0], 0, [0.05, 0.12, R * 1.6]);
        break;
      case 'wizard':
        H.add(g.cyl, C.cape, [0, top - 0.06, 0], 0, [R * 1.2, 0.04, R * 1.2]);
        H.add(g.cone, C.cape, [0, top + 0.24, -0.04], [-0.15, 0, 0.1], [R * 0.72, 0.6, R * 0.72]);
        H.add(g.oct, C.elem, [0.02, top + 0.1, R * 0.62], 0, [0.04, 0.05, 0.03], true);
        break;
      case 'horns':
        [-1, 1].forEach(function (sx) { H.add(g.cone, C.white, [sx * R * 0.6, top - 0.02, 0], [0, 0, -sx * 0.5], [0.06, 0.22, 0.06]); });
        break;
      case 'hood':
        H.add(g.capBob, C.cape, [0, hy + 0.02, -0.05], [-0.25, 0, 0], [R * 1.18, R * 1.18, R * 1.18]);
        break;
    }
  }
  /* ---------- 소품 (왼손, 손 위치 y≈-0.39) ---------- */
  function addProp(P, kind, C, g) {
    var hy = -0.4;
    switch (kind) {
      case 'staff': case 'spear': case 'scythe':
        P.add(g.cylLo, C.wood, [0, hy + 0.12, 0.06], 0, [0.025, 1.2, 0.025]);
        if (kind === 'staff') P.add(g.sph, C.elem, [0, hy + 0.76, 0.06], 0, [0.09, 0.09, 0.09], true);
        if (kind === 'spear') P.add(g.cone4, C.metal, [0, hy + 0.8, 0.06], 0, [0.05, 0.18, 0.05]);
        if (kind === 'scythe') P.add(g.box, C.metal, [0.12, hy + 0.7, 0.06], [0, 0, -0.5], [0.3, 0.05, 0.02]);
        break;
      case 'wand': case 'quill':
        P.add(g.cylLo, kind === 'quill' ? C.white : C.wood, [0, hy + 0.14, 0.08], [0.5, 0, 0], [0.018, 0.34, 0.018]);
        P.add(kind === 'quill' ? g.cone : g.oct, kind === 'quill' ? C.white : C.elem, [0, hy + 0.3, 0.18], [0.5, 0, 0], kind === 'quill' ? [0.05, 0.16, 0.02] : [0.04, 0.05, 0.04], kind !== 'quill');
        break;
      case 'orb':
        P.add(g.sph, C.elem, [0, hy - 0.02, 0.12], 0, [0.12, 0.12, 0.12], true);
        break;
      case 'sword': case 'axe': case 'hammer':
        P.add(g.cylLo, C.wood, [0, hy + 0.05, 0.06], 0, [0.022, 0.32, 0.022]);
        if (kind === 'sword') { P.add(g.box, C.metal, [0, hy + 0.42, 0.06], 0, [0.06, 0.5, 0.02]); P.add(g.box, C.gold, [0, hy + 0.17, 0.06], 0, [0.18, 0.04, 0.05]); }
        if (kind === 'axe') P.add(g.box, C.metal, [0.07, hy + 0.2, 0.06], 0, [0.14, 0.16, 0.03]);
        if (kind === 'hammer') P.add(g.box, C.metal, [0, hy + 0.22, 0.06], 0, [0.22, 0.12, 0.12]);
        break;
      case 'shield':
        P.add(g.cyl, C.trim, [-0.06, hy + 0.12, 0.02], [0, 0, Math.PI / 2], [0.2, 0.04, 0.2]);
        P.add(g.cyl, C.elem, [-0.085, hy + 0.12, 0.02], [0, 0, Math.PI / 2], [0.1, 0.02, 0.1], true);
        break;
      case 'bow':
        P.add(g.torHalf, C.wood, [0, hy + 0.05, 0.08], [0, Math.PI / 2, Math.PI / 2], [0.3, 0.3, 0.3]);
        P.add(g.cylLo, C.white, [0, hy + 0.05, 0.08], 0, [0.006, 0.6, 0.006]);
        break;
      case 'fan':
        P.add(g.cyl, C.trim, [0, hy + 0.12, 0.1], [Math.PI / 2, 0, 0], [0.2, 0.01, 0.2]);
        break;
      case 'compass':
        P.add(g.cone4, C.metal, [0, hy + 0.12, 0.08], [Math.PI, 0, 0], [0.08, 0.3, 0.02]);
        break;
      default: /* book 등 */
        P.add(g.box, C.cape, [0, hy - 0.02, 0.1], [0.2, 0, 0], [0.22, 0.28, 0.07]);
        P.add(g.box, C.white, [0, hy - 0.02, 0.1], [0.2, 0, 0], [0.2, 0.26, 0.05]);
    }
  }

  /* =====================================================================
     전시용 움직임 — 진도표 학생 카드 · 상점 미리보기 등 (하늘섬은 자체 resTick 사용)
     stand: 숨쉬기·두리번 · wave: 오른팔 들어 인사 · step: 제자리 걸음 · hop: 콩 뛰기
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
      r.armR.rotation.z = up * (2.3 + Math.sin(t * 10 + ph) * 0.35);
      r.armL.rotation.z = -up * 0.15;
      r.head.rotation.z = -up * 0.12; r.head.rotation.y = Math.sin(t * 2.4) * 0.12;
      r.body.rotation.z = up * Math.sin(t * 10 + ph) * 0.03;
      y = Math.abs(Math.sin(t * 5)) * 0.02 * up;
    } else if (this.state === 'step') {
      s = Math.sin(this.t * 7.2);
      r.legL.rotation.x = s * 0.5; r.legR.rotation.x = -s * 0.5;
      r.armL.rotation.x = -s * 0.45; r.armR.rotation.x = s * 0.45;
      r.body.rotation.z = s * 0.03; y = Math.abs(s) * 0.05;
    } else if (this.state === 'hop') {
      var k = Math.min(1, this.t / this.dur);
      y = Math.sin(k * Math.PI * 2 % Math.PI) * 0.22;
      r.armL.rotation.z = -1.7 * Math.sin(k * Math.PI); r.armR.rotation.z = 1.7 * Math.sin(k * Math.PI);
      r.legL.rotation.x = -0.2; r.legR.rotation.x = -0.2;
    } else { /* stand */
      r.armL.rotation.x = Math.sin(t * 1.3 + ph) * 0.06; r.armR.rotation.x = -Math.sin(t * 1.3 + ph) * 0.06;
      r.head.rotation.y = Math.sin(t * 0.7 + ph) * 0.4; r.head.rotation.x = Math.sin(t * 1.1) * 0.04;
      r.body.scale.y = 1 + Math.sin(t * 1.8 + ph) * 0.02; y = Math.sin(t * 1.8 + ph) * 0.012;
    }
    if (r.cape) r.cape.rotation.x = 0.06 + Math.sin(t * 2.2 + ph) * 0.05 + (this.state === 'step' ? 0.1 : 0);
    r.group.position.y = (r.baseY || 0) + y;
    if (this.t >= this.dur) { this.qi = (this.qi + 1) % this.queue.length; this.play(this.queue[this.qi]); }
  };

  window.GNS_HERO3D = { build: build, heroById: heroById, Show: Show, version: 1 };
})();
