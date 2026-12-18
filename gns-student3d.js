/* =====================================================================
   🧑‍🎓 GNS 학생 3D 꾸미기 · 표정 · 춤 — gns-student3d.js (v1)
   · gns-hero3d.js 의 buildStudent 가 student-boy1·boy2·girl1·girl2.glb 를 불러오면
     이 파일의 GNS_STU3D.dress(rig, avatar) 가 학생 아바타(GNS_AVATAR)를 3D 로 입힌다.
       - 표정(avatar.face 16종) : 얼굴 앞에 그림 표정을 붙인다(흐린 원래 눈코입을 덮는다)
       - 옷 색(avatar.color)   : 윗옷 꼭짓점 색을 고른 색으로 물들인다(기본 네이비면 원래 옷 그대로)
       - 소품(avatar.acc 7종) · 코인 상점 의상(avatar.cos, 6부위 60종) : 3D 소품을 뼈에 붙인다
   · GNS_STU3D.dance(rig, 춤id, t) : 코인 상점 춤 12종 + 기본 동작을 10관절 3D 로 춘다
   · GNS_STU3D.tick(rig, t)        : 날개 펄럭임 · 오라 회전 같은 소품 움직임
   · 모든 소품은 로우폴리 · 공용 재질 · 작은 지오메트리라 패드에서도 가볍다
   ===================================================================== */
(function () {
  'use strict';
  /* 모델별 얼굴 구(球) — 모델 좌표(정규화 전) · 얼굴 피부색. tools 로 꼭짓점에서 맞춰 낸 값 */
  var FACE = {
    boy1:  { c: [-0.0001, 0.3093, 0.0955], r: 0.0944, skin: '#C49D85', L: [73, 119], R: [183, 119], M: [128, 208], ew: 21, eh: 16 },
    boy2:  { c: [-0.0011, 0.2699, 0.0394], r: 0.0905, skin: '#BC957F', L: [73, 102], R: [183, 102], M: [128, 184], ew: 21, eh: 15 },
    girl1: { c: [-0.0018, 0.3009, 0.0791], r: 0.0976, skin: '#C1957D', L: [72, 106], R: [184, 106], M: [128, 190], ew: 22, eh: 17 },
    girl2: { c: [-0.0018, 0.3042, 0.1110], r: 0.0897, skin: '#C19986', L: [75, 104], R: [181, 104], M: [128, 166], ew: 21, eh: 17 }
  };

  /* 모델별 겉옷 범위 — 허리선(모델 좌표 y) · 소매 포함 여부 · 흰 셔츠 밝기 기준 */
  var GARMENT = {
    boy1:  { waist: -0.105, arms: 1, white: 0.6 },
    boy2:  { waist: -0.075, arms: 0, white: 0.74, tie: 1, beige: 1 },
    girl1: { waist: -0.075, arms: 1, white: 0.66 },
    girl2: { waist: -0.065, arms: 1, white: 0.68, dark: 0.2 }
  };
  var DEF_COLOR = '#34518F';
  function T() { return window.THREE; }
  function sm(x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }
  function hexNum(h) { h = String(h || '').replace('#', ''); if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2]; var n = parseInt(h, 16); return isFinite(n) ? n : 0x34518F; }

  /* ---------- 공용 재질 · 도형 ---------- */
  var MC = {};
  function mat(hex, o) {
    var k = hex + '|' + (o ? JSON.stringify(o) : '');
    if (MC[k]) return MC[k];
    var THREE = T(), p = { color: hexNum(hex), roughness: 0.55, metalness: 0.08, flatShading: true };
    if (o) for (var q in o) p[q] = o[q];
    if (p.emissive != null && typeof p.emissive === 'string') p.emissive = hexNum(p.emissive);
    p.metalness = Math.min(p.metalness, 0.3); p.roughness = Math.max(p.roughness, 0.35);   /* 환경맵이 없는 무대라 금속은 낮춰야 어둡지 않다 */
    var m = new THREE.MeshStandardMaterial(p); m.userData.stuShared = 1;
    return (MC[k] = m);
  }
  function glowMat(hex, op) {
    var k = 'glow|' + hex + '|' + op;
    if (MC[k]) return MC[k];
    var THREE = T();
    var m = new THREE.MeshBasicMaterial({ color: hexNum(hex), transparent: true, opacity: op == null ? 0.6 : op, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    m.userData.stuShared = 1;
    return (MC[k] = m);
  }
  function sideMat(hex, o) { var x = { side: 2 }; if (o) for (var q in o) x[q] = o[q]; return mat(hex, x); }
  var GC = {};
  function geo(key, make) { if (GC[key]) return GC[key]; var g = make(); g.userData = g.userData || {}; g.userData.stuShared = 1; return (GC[key] = g); }
  var G = {
    box: function (w, h, d) { return geo('b' + w + h + d, function () { return new (T().BoxGeometry)(w, h, d); }); },
    sph: function (r, a, b) { return geo('s' + r + a + b, function () { return new (T().SphereGeometry)(r, a || 10, b || 8); }); },
    half: function (r, a) { return geo('h' + r + a, function () { return new (T().SphereGeometry)(r, a || 12, 6, 0, Math.PI * 2, 0, Math.PI / 2); }); },
    cyl: function (t, b, h, n, open) { return geo('c' + t + b + h + n + !!open, function () { return new (T().CylinderGeometry)(t, b, h, n || 8, 1, !!open); }); },
    cone: function (r, h, n) { return geo('o' + r + h + n, function () { return new (T().ConeGeometry)(r, h, n || 8); }); },
    tor: function (R, t, rs, ts, arc) { return geo('t' + R + t + rs + ts + arc, function () { return new (T().TorusGeometry)(R, t, rs || 6, ts || 16, arc || Math.PI * 2); }); },
    oct: function (r) { return geo('8' + r, function () { return new (T().OctahedronGeometry)(r, 0); }); },
    ico: function (r) { return geo('i' + r, function () { return new (T().IcosahedronGeometry)(r, 0); }); },
    plane: function (w, h) { return geo('p' + w + h, function () { return new (T().PlaneGeometry)(w, h); }); },
    ring: function (a, b, n) { return geo('r' + a + b + n, function () { return new (T().RingGeometry)(a, b, n || 24); }); },
    star: function (R, r, d) {
      return geo('*' + R + r + d, function () {
        var THREE = T(), s = new THREE.Shape();
        for (var i = 0; i < 10; i++) { var a = Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r : R; if (i) s.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); else s.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); }
        var g = new THREE.ExtrudeGeometry(s, { depth: d || 0.1, bevelEnabled: false }); g.translate(0, 0, -(d || 0.1) / 2); return g;
      });
    },
    heart: function (s, d) {
      return geo('♥' + s + d, function () {
        var THREE = T(), h = new THREE.Shape();
        h.moveTo(0, -0.9 * s); h.bezierCurveTo(-1.2 * s, -0.1 * s, -0.9 * s, 0.9 * s, 0, 0.45 * s); h.bezierCurveTo(0.9 * s, 0.9 * s, 1.2 * s, -0.1 * s, 0, -0.9 * s);
        var g = new THREE.ExtrudeGeometry(h, { depth: d || 0.08, bevelEnabled: false }); g.translate(0, 0, -(d || 0.08) / 2); return g;
      });
    },
    wing: function (pts, d) {
      var k = 'w' + JSON.stringify(pts) + d;
      return geo(k, function () {
        var THREE = T(), s = new THREE.Shape();
        s.moveTo(pts[0][0], pts[0][1]); for (var i = 1; i < pts.length; i++) s.lineTo(pts[i][0], pts[i][1]);
        var g = new THREE.ExtrudeGeometry(s, { depth: d || 0.04, bevelEnabled: false }); g.translate(0, 0, -(d || 0.04) / 2); return g;
      });
    }
  };
  /* M(도형, 재질, 위치, 회전, 크기) */
  function M(g, m, p, r, s) {
    var o = new (T().Mesh)(g, m);
    if (p) o.position.set(p[0], p[1], p[2]);
    if (r) o.rotation.set(r[0], r[1], r[2]);
    if (s != null) { if (typeof s === 'number') o.scale.setScalar(s); else o.scale.set(s[0], s[1], s[2]); }
    return o;
  }
  function grp() { var g = new (T().Group)(); for (var i = 0; i < arguments.length; i++) if (arguments[i]) g.add(arguments[i]); return g; }

  /* ---------- 모델 기준점(앵커) — 모델마다 한 번 계산 ---------- */
  var ANCH = {};
  function anchors(rig) {
    var key = rig.model, THREE = T();
    var mesh = null, model = rig.modelObj;
    model.traverse(function (o) { if (!mesh && o.isSkinnedMesh) mesh = o; });
    if (!mesh) return null;
    deinterleave(mesh.geometry);
    /* 잰 값은 모델마다 한 번만 · 고칠 꼭짓점 색(메시)은 학생(rig)마다 따로 */
    if (ANCH[key]) { var o2 = Object.create(ANCH[key]); o2.mesh = mesh; return o2; }
    model.updateMatrixWorld(true);
    var bonePos = {};
    mesh.skeleton.bones.forEach(function (b) { var v = new THREE.Vector3().setFromMatrixPosition(b.matrixWorld); model.worldToLocal(v); bonePos[b.name] = v; });
    var P = mesh.geometry.attributes.position, SI = mesh.geometry.attributes.skinIndex, SW = mesh.geometry.attributes.skinWeight;
    var names = mesh.skeleton.bones.map(function (b) { return b.name; });
    var n = P.count, headY = bonePos.head ? bonePos.head.y : 0.2, hipY = bonePos.body ? bonePos.body.y : -0.2;
    var hb = { x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9, z0: 1e9, z1: -1e9 }, chestZ = -1e9, backZ = 1e9, minY = 1e9;
    var hands = { elbowL: [], elbowR: [] };
    for (var i = 0; i < n; i++) {
      var x = P.getX(i), y = P.getY(i), z = P.getZ(i);
      if (y < minY) minY = y;
      if (y > headY + 0.02) { if (x < hb.x0) hb.x0 = x; if (x > hb.x1) hb.x1 = x; if (y < hb.y0) hb.y0 = y; if (y > hb.y1) hb.y1 = y; if (z < hb.z0) hb.z0 = z; if (z > hb.z1) hb.z1 = z; }
      if (y > hipY + 0.05 && y < headY - 0.02 && Math.abs(x) < 0.06) { if (z > chestZ) chestZ = z; if (z < backZ) backZ = z; }
      var bi = 0, bw = -1;
      for (var s = 0; s < 4; s++) { var w = SW.getComponent ? SW.getComponent(i, s) : SW.array[i * 4 + s]; if (w > bw) { bw = w; bi = SI.getComponent ? SI.getComponent(i, s) : SI.array[i * 4 + s]; } }
      var nm = names[bi];
      if (nm === 'elbowL' || nm === 'elbowR') hands[nm].push([x, y, z]);
    }
    function handPos(list, fallback) {
      if (!list.length) return fallback;
      list.sort(function (a, b) { return a[1] - b[1]; });
      var k = Math.max(1, Math.floor(list.length * 0.08)), sx = 0, sy = 0, sz = 0;
      for (var j = 0; j < k; j++) { sx += list[j][0]; sy += list[j][1]; sz += list[j][2]; }
      return new THREE.Vector3(sx / k, sy / k + 0.025, sz / k);
    }
    var f = FACE[key] || { c: [0, headY + 0.1, 0.08], r: 0.095, skin: '#C49D85' };
    var a = {
      bone: bonePos,
      head: { c: new THREE.Vector3((hb.x0 + hb.x1) / 2, (hb.y0 + hb.y1) / 2, (hb.z0 + hb.z1) / 2), rx: (hb.x1 - hb.x0) / 2, ry: (hb.y1 - hb.y0) / 2, rz: (hb.z1 - hb.z0) / 2, top: hb.y1 },
      face: { c: new THREE.Vector3(f.c[0], f.c[1], f.c[2]), r: f.r, skin: f.skin },
      chestZ: chestZ, backZ: backZ, hipY: hipY, neckY: headY, footY: minY,
      shoulderW: bonePos.armR && bonePos.armL ? (bonePos.armR.x - bonePos.armL.x) : 0.4,
      handL: handPos(hands.elbowL, new THREE.Vector3(-0.24, -0.12, 0)),
      handR: handPos(hands.elbowR, new THREE.Vector3(0.24, -0.12, 0)),
      mesh: mesh, names: names
    };
    a.headR = Math.max(a.head.rx, a.head.rz);
    /* 등 표면(날개 뿌리) · 어깨 높이 */
    var shY = a.neckY - (a.neckY - a.hipY) * 0.22, bz = 1e9, kneeY = bonePos.kneeL ? bonePos.kneeL.y : a.hipY - 0.15;
    for (var j = 0; j < n; j++) { var yy = P.getY(j); if (Math.abs(yy - shY) < 0.03 && Math.abs(P.getX(j)) < 0.05 && P.getZ(j) < bz) bz = P.getZ(j); }
    a.backPt = new THREE.Vector3(0, shY, bz < 1e8 ? bz : a.backZ); a.kneeY = kneeY;
    ANCH[key] = a; var o3 = Object.create(a); o3.mesh = mesh; return o3;
  }
  /* 꼭짓점 색을 고치려면 속성이 따로 떨어져 있어야 한다(최적화한 GLB 는 한 버퍼에 섞여 올 수 있다) */
  function deinterleave(g) {
    var THREE = T();
    Object.keys(g.attributes).forEach(function (k) {
      var at = g.attributes[k]; if (!at || !at.isInterleavedBufferAttribute) return;
      var n = at.count, sz = at.itemSize, src = at.data.array, st = at.data.stride, off = at.offset, out = new src.constructor(n * sz);
      for (var i = 0; i < n; i++) for (var c = 0; c < sz; c++) out[i * sz + c] = src[i * st + off + c];
      g.setAttribute(k, new THREE.BufferAttribute(out, sz, at.normalized));
    });
  }
  /* 뼈에 붙이기 — posM 은 모델 좌표 */
  function attach(rig, bone, obj, posM) {
    var b = rig.glbRawBones && rig.glbRawBones[bone], a = rig.stu.a;
    if (!b) return;
    var bp = a.bone[bone];
    obj.position.set(posM.x - bp.x, posM.y - bp.y, posM.z - bp.z);
    b.add(obj); rig.stu.parts.push(obj);
  }
  function V(x, y, z) { return new (T().Vector3)(x, y, z); }

  /* =====================================================================
     😊 표정 16종 — 얼굴 앞 구면 조각에 캔버스 그림
     ===================================================================== */
  var FACE_W = 256;
  /* 얼굴 그림 좌표 = 얼굴 구 조각 텍스처(256×256) · 모델마다 원래 눈·입 자리(FACE.L·R·M)에 그 크기로 그린다 */
  function faceCanvas(id, skin, lay) {
    lay = lay || FACE.girl2;
    var c = document.createElement('canvas'); c.width = c.height = FACE_W;
    var x = c.getContext('2d');
    x.lineCap = 'round'; x.lineJoin = 'round';
    var EL = lay.L, ER = lay.R, MO = lay.M, ew = lay.ew, eh = lay.eh, INK = 'rgba(46,28,22,.95)', BROW = 'rgba(80,52,40,.55)';
    var by = EL[1] - eh - 15;   /* 눈썹 높이 */
    /* 🧴 맨 밑에 매끈한 피부 한 겹 — 원래 모델의 울퉁불퉁한 눈두덩·얼룩을 덮는다(가장자리는 서서히 투명) */
    (function () {
      var cx = (EL[0] + ER[0]) / 2, top = EL[1] - eh * 1.25, bot = MO[1] + eh * 1.9, cy = (top + bot) / 2;
      var rx = (ER[0] - EL[0]) / 2 + ew * 2.1, ry = (bot - top) / 2;
      x.save(); x.translate(cx, cy); x.scale(rx / ry, 1);
      var g = x.createRadialGradient(0, 0, 0, 0, 0, ry);
      var sk = String(skin || '#C49D85');
      g.addColorStop(0, sk); g.addColorStop(0.72, sk); g.addColorStop(1, sk + '00');
      x.fillStyle = g; x.beginPath(); x.arc(0, 0, ry, 0, 7); x.fill(); x.restore();
    })();
    /* 코 — 아주 작은 그늘 점 하나 */
    (function () { var nx = (EL[0] + ER[0]) / 2, ny = (EL[1] + MO[1]) / 2 + 4; x.fillStyle = 'rgba(150,90,70,.35)'; x.beginPath(); x.ellipse(nx, ny, 2.6, 1.8, 0, 0, 7); x.fill(); })();
    function eye(p, o) {
      o = o || {};
      /* 귀여운 SD 눈 — 크고 동글, 흰자 없이 진한 갈색 + 큰 반짝이 두 개 */
      var rx = (o.rx || 1) * ew * 1.2, ry = (o.ry || 1) * eh * 1.72, cx = p[0], cy = p[1] + eh * 0.22;
      var gi = x.createLinearGradient(0, cy - ry, 0, cy + ry); gi.addColorStop(0, o.c0 || '#1A0F0C'); gi.addColorStop(0.6, o.c1 || '#3C2418'); gi.addColorStop(1, o.c2 || '#8A5A3A');
      x.fillStyle = gi; x.beginPath(); x.ellipse(cx, cy, rx, ry, 0, 0, 7); x.fill();
      x.fillStyle = 'rgba(10,5,4,.55)'; x.beginPath(); x.ellipse(cx, cy - ry * 0.05, rx * 0.5, ry * 0.55, 0, 0, 7); x.fill();
      x.fillStyle = '#FFFFFF'; x.beginPath(); x.ellipse(cx - rx * 0.3, cy - ry * 0.38, rx * 0.36, ry * 0.3, -0.3, 0, 7); x.fill();
      x.fillStyle = 'rgba(255,255,255,.85)'; x.beginPath(); x.arc(cx + rx * 0.35, cy + ry * 0.38, rx * 0.17, 0, 7); x.fill();
      /* 윗선 한 줄(두껍게) */
      x.strokeStyle = INK; x.lineWidth = 4; x.beginPath(); x.ellipse(cx, cy, rx + 1, ry + 1, 0, Math.PI * 1.12, Math.PI * 1.88); x.stroke();
    }
    function shut(p, up) { var w = ew * 1.15; p = [p[0], p[1] + eh * 0.2]; x.strokeStyle = INK; x.lineWidth = 4.6; x.beginPath(); if (up === false) { x.moveTo(p[0] - w, p[1] - 1); x.quadraticCurveTo(p[0], p[1] + eh * 0.55, p[0] + w, p[1] - 1); } else { x.moveTo(p[0] - w, p[1] + eh * 0.25); x.quadraticCurveTo(p[0], p[1] - eh * 0.75, p[0] + w, p[1] + eh * 0.25); } x.stroke(); }
    function brows(lift, tilt) {
      x.strokeStyle = BROW; x.lineWidth = 2.4; var y0 = by - 4 - (lift || 0), t = tilt || 0, w = ew * 0.8;
      x.beginPath(); x.moveTo(EL[0] - w, y0 + 2 + t); x.quadraticCurveTo(EL[0], y0 - 3, EL[0] + w * 0.9, y0 - t); x.stroke();
      x.beginPath(); x.moveTo(ER[0] - w * 0.9, y0 - t); x.quadraticCurveTo(ER[0], y0 - 3, ER[0] + w, y0 + 2 + t); x.stroke();
    }
    function blush(a) { a = Math.min(0.75, (a || 0.32) * 1.7); [[EL[0] - 8, EL[1] + eh * 2 + 12], [ER[0] + 8, ER[1] + eh * 2 + 12]].forEach(function (q) { x.save(); x.translate(q[0], q[1]); x.scale(1.5, 1); var b = x.createRadialGradient(0, 0, 1, 0, 0, ew * 0.85); b.addColorStop(0, 'rgba(255,105,120,' + a + ')'); b.addColorStop(0.6, 'rgba(255,105,120,' + a * 0.6 + ')'); b.addColorStop(1, 'rgba(255,105,120,0)'); x.fillStyle = b; x.beginPath(); x.arc(0, 0, ew * 0.85, 0, 7); x.fill(); x.restore(); }); }
    function mouth(kind) {
      var cx = MO[0], cy = MO[1] - 4, w = ew * (kind === 'open' || kind === 'grin' || kind === 'o' ? 0.72 : 0.55);
      x.strokeStyle = 'rgba(120,50,44,.9)'; x.fillStyle = 'rgba(150,56,48,.97)'; x.lineWidth = 3.4;
      if (kind === 'smile') { x.beginPath(); x.moveTo(cx - w, cy - 1); x.quadraticCurveTo(cx, cy + w * 0.7, cx + w, cy - 1); x.stroke(); }
      else if (kind === 'open') { x.beginPath(); x.moveTo(cx - w * 1.05, cy - 2); x.quadraticCurveTo(cx, cy + w * 1.4, cx + w * 1.05, cy - 2); x.closePath(); x.fill(); x.fillStyle = 'rgba(232,120,126,.95)'; x.beginPath(); x.ellipse(cx, cy + w * 0.5, w * 0.5, w * 0.25, 0, 0, 7); x.fill(); }
      else if (kind === 'grin') { x.beginPath(); x.moveTo(cx - w * 1.4, cy - 3); x.quadraticCurveTo(cx, cy + w * 1.8, cx + w * 1.4, cy - 3); x.closePath(); x.fill(); x.fillStyle = '#FFFFFF'; x.fillRect(cx - w * 1.1, cy - 3, w * 2.2, 3); }
      else if (kind === 'o') { x.beginPath(); x.ellipse(cx, cy + 2, w * 0.45, w * 0.6, 0, 0, 7); x.fill(); }
      else if (kind === 'frown') { x.beginPath(); x.moveTo(cx - w * 0.8, cy + 3); x.quadraticCurveTo(cx, cy - 3, cx + w * 0.8, cy + 3); x.stroke(); }
      else if (kind === 'cat') { x.beginPath(); x.moveTo(cx - w * 1.1, cy - 1); x.quadraticCurveTo(cx - w * 0.55, cy + w * 0.6, cx, cy); x.quadraticCurveTo(cx + w * 0.55, cy + w * 0.6, cx + w * 1.1, cy - 1); x.stroke(); }
      else if (kind === 'smirk') { x.beginPath(); x.moveTo(cx - w * 0.8, cy + 1); x.quadraticCurveTo(cx + w * 0.3, cy + 3, cx + w, cy - 3); x.stroke(); }
      else if (kind === 'tongue') { x.beginPath(); x.moveTo(cx - w, cy - 2); x.quadraticCurveTo(cx, cy + w * 0.7, cx + w, cy - 2); x.stroke(); x.fillStyle = 'rgba(232,120,126,.95)'; x.beginPath(); x.ellipse(cx + w * 0.25, cy + w * 0.5, w * 0.4, w * 0.5, 0, 0, 7); x.fill(); }
      else if (kind === 'small') { x.beginPath(); x.moveTo(cx - w * 0.45, cy); x.lineTo(cx + w * 0.45, cy); x.stroke(); }
    }
    function cut(p, h) { x.globalCompositeOperation = 'destination-out'; x.fillStyle = '#000'; x.fillRect(p[0] - ew * 1.2, p[1] - eh * 1.6, ew * 2.4, eh * h); x.globalCompositeOperation = 'source-over'; }
    function star(p, r, col) { x.fillStyle = col; x.beginPath(); for (var i = 0; i < 10; i++) { var a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; x.lineTo(p[0] + Math.cos(a) * rr, p[1] + Math.sin(a) * rr); } x.closePath(); x.fill(); }
    function heart(p, s, col) { x.fillStyle = col; x.beginPath(); x.moveTo(p[0], p[1] + s); x.bezierCurveTo(p[0] - s * 1.6, p[1] - s * 0.2, p[0] - s * 0.8, p[1] - s * 1.4, p[0], p[1] - s * 0.5); x.bezierCurveTo(p[0] + s * 0.8, p[1] - s * 1.4, p[0] + s * 1.6, p[1] - s * 0.2, p[0], p[1] + s); x.fill(); }
    switch (id) {
      case 'wink': brows(); eye(EL); shut(ER); mouth('smile'); blush(); break;
      case 'happy': brows(2); shut(EL); shut(ER); mouth('open'); blush(0.38); break;
      case 'cool': brows(-2, -2); eye(EL, { ry: 0.85 }); eye(ER, { ry: 0.85 }); cut(EL, 0.95); cut(ER, 0.95);
        x.strokeStyle = INK; x.lineWidth = 3.2; x.beginPath(); x.moveTo(EL[0] - ew * 0.85, EL[1] - eh * 0.55); x.lineTo(EL[0] + ew * 0.85, EL[1] - eh * 0.62); x.moveTo(ER[0] - ew * 0.85, ER[1] - eh * 0.62); x.lineTo(ER[0] + ew * 0.85, ER[1] - eh * 0.55); x.stroke(); mouth('smirk'); break;
      case 'cat': brows(); eye(EL); eye(ER); mouth('cat'); blush();
        x.strokeStyle = 'rgba(90,60,50,.4)'; x.lineWidth = 1.6; [-1, 1].forEach(function (s) { var bx = MO[0] + s * ew * 2.4; x.beginPath(); x.moveTo(bx, MO[1] - 4); x.lineTo(bx + s * 12, MO[1] - 7); x.moveTo(bx, MO[1] + 2); x.lineTo(bx + s * 12, MO[1] + 4); x.stroke(); }); break;
      case 'blush': brows(0, 2); eye(EL); eye(ER); mouth('small'); blush(0.6);
        x.strokeStyle = 'rgba(210,80,90,.45)'; x.lineWidth = 1.6; [-1, 1].forEach(function (s) { var q = s < 0 ? EL : ER; for (var i = 0; i < 3; i++) { var xx = q[0] + s * 4 + (i - 1) * 6; x.beginPath(); x.moveTo(xx, q[1] + eh + 9); x.lineTo(xx - 3, q[1] + eh + 16); x.stroke(); } }); break;
      case 'star': brows(3); eye(EL); eye(ER); star([EL[0], EL[1] + eh * 0.15], eh * 0.9, '#FFD54F'); star([ER[0], ER[1] + eh * 0.15], eh * 0.9, '#FFD54F'); mouth('open'); blush(); break;
      case 'focus': brows(-3, 4); eye(EL, { ry: 0.78 }); eye(ER, { ry: 0.78 }); mouth('small'); break;
      case 'surprise': brows(6); [EL, ER].forEach(function (q) { x.fillStyle = '#FAF7F3'; x.beginPath(); x.ellipse(q[0], q[1] + eh * 0.15, ew * 0.95, eh * 1.4, 0, 0, 7); x.fill(); x.strokeStyle = INK; x.lineWidth = 3; x.stroke(); x.fillStyle = INK; x.beginPath(); x.arc(q[0], q[1] + eh * 0.15, eh * 0.55, 0, 7); x.fill(); x.fillStyle = '#FFF'; x.beginPath(); x.arc(q[0] - 2, q[1] - 2, 1.8, 0, 7); x.fill(); }); mouth('o'); break;
      case 'sulk': brows(-1, -4); eye(EL, { ry: 0.85 }); eye(ER, { ry: 0.85 }); cut(EL, 0.85); cut(ER, 0.85); mouth('frown'); break;
      case 'heart': brows(3); heart([EL[0], EL[1] + eh * 0.2], eh * 1.15, '#FF4F8B'); heart([ER[0], ER[1] + eh * 0.2], eh * 1.15, '#FF4F8B'); x.fillStyle = 'rgba(255,255,255,.9)'; x.beginPath(); x.arc(EL[0] - 4, EL[1] - 4, 2.2, 0, 7); x.arc(ER[0] - 4, ER[1] - 4, 2.2, 0, 7); x.fill(); mouth('open'); blush(0.4); break;
      case 'sleepy': brows(-2); shut(EL, false); shut(ER, false); mouth('small'); blush(0.22);
        x.fillStyle = 'rgba(120,160,230,.9)'; x.font = '900 14px sans-serif'; x.fillText('z', ER[0] + ew + 4, ER[1] - eh - 6); x.font = '900 10px sans-serif'; x.fillText('z', ER[0] + ew + 14, ER[1] - eh - 16); break;
      case 'smirk': x.strokeStyle = BROW; x.lineWidth = 3; x.beginPath(); x.moveTo(EL[0] - ew * 0.8, by + 1); x.quadraticCurveTo(EL[0], by - 2, EL[0] + ew * 0.7, by + 2); x.moveTo(ER[0] - ew * 0.7, by - 2); x.quadraticCurveTo(ER[0], by - 9, ER[0] + ew * 0.8, by - 4); x.stroke();
        eye(EL, { ry: 0.8 }); eye(ER); mouth('smirk'); break;
      case 'teary': brows(-1, -4); eye(EL, { ry: 1.05 }); eye(ER, { ry: 1.05 }); mouth('frown');
        x.fillStyle = 'rgba(130,195,255,.85)'; [[EL[0] + ew * 0.5, EL[1] + eh + 4], [ER[0] - ew * 0.5, ER[1] + eh + 4]].forEach(function (q) { x.beginPath(); x.moveTo(q[0], q[1] - 4); x.quadraticCurveTo(q[0] + 4, q[1] + 4, q[0], q[1] + 6); x.quadraticCurveTo(q[0] - 4, q[1] + 4, q[0], q[1] - 4); x.fill(); }); break;
      case 'wink2': brows(); shut(EL); eye(ER); mouth('tongue'); blush(); break;
      case 'grin': brows(4); shut(EL); shut(ER); mouth('grin'); blush(0.38); break;
      default: brows(); eye(EL); eye(ER); mouth('smile'); blush(0.26);   /* sparkle(반짝) · 기본 */
        star([EL[0] + ew * 0.55, EL[1] - eh * 0.55], 2.6, 'rgba(255,255,255,.95)'); star([ER[0] + ew * 0.55, ER[1] - eh * 0.55], 2.6, 'rgba(255,255,255,.95)');
    }
    return c;
  }
  var FACE_TEX = {};
  function faceTex(id, skin, model) {
    var k = id + '|' + model;
    if (FACE_TEX[k]) return FACE_TEX[k];
    var t = new (T().CanvasTexture)(faceCanvas(id, skin, FACE[model])); t.anisotropy = 4; t.userData = { stuShared: 1 };
    return (FACE_TEX[k] = t);
  }
  /* 표정 조각을 실제 얼굴 표면에 감싼다 — 구 조각 꼭짓점마다, 그 방향의 얼굴 꼭짓점 중 가장 바깥 거리로 밀어 낸다 */
  function wrapFace(g, a) {
    var f = a.face, fc = f.c, P = a.mesh.geometry.attributes.position, n = P.count, pts = [];
    for (var i = 0; i < n; i++) {
      var dx = P.getX(i) - fc.x, dy = P.getY(i) - fc.y, dz = P.getZ(i) - fc.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz);
      if (dz <= 0 || d < f.r * 0.7 || d > f.r * 1.45) continue;
      pts.push(dx / d, dy / d, dz / d, d);
    }
    var G = g.attributes.position, cosT = Math.cos(0.085);
    for (var v = 0; v < G.count; v++) {
      var x = G.getX(v), y = G.getY(v), z = G.getZ(v), l = Math.sqrt(x * x + y * y + z * z), ux = x / l, uy = y / l, uz = z / l, best = 0, wsum = 0, acc = 0;
      for (var k = 0; k < pts.length; k += 4) {
        var c = ux * pts[k] + uy * pts[k + 1] + uz * pts[k + 2];
        if (c < cosT) continue;
        var w = (c - cosT) / (1 - cosT); w = w * w;
        if (pts[k + 3] > best) best = pts[k + 3];
        acc += pts[k + 3] * w; wsum += w;
      }
      /* 가까운 표면 거리의 부드러운 평균과 최댓값을 섞는다(뾰족한 머리카락 한 가닥에 끌려가지 않게) */
      var r = wsum > 0 ? Math.max(acc / wsum * 0.55 + best * 0.45, f.r * 0.95) : f.r * 1.03;
      r = Math.min(r, f.r * 1.4) + 0.0035;
      G.setXYZ(v, ux * r, uy * r, uz * r);
    }
    G.needsUpdate = true; g.computeVertexNormals();
    return g;
  }
  function addFace(rig, faceId) {
    var THREE = T(), a = rig.stu.a, f = a.face;
    var m = new THREE.MeshStandardMaterial({ map: faceTex(faceId || 'sparkle', f.skin, rig.model), transparent: true, roughness: 0.92, metalness: 0.02, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    var g = geo('face|' + rig.model, function () { return wrapFace(new THREE.SphereGeometry(f.r * 1.03, 32, 26, Math.PI / 2 - 1.05, 2.1, Math.PI / 2 - 0.95, 1.9), a); });
    var mesh = new THREE.Mesh(g, m); mesh.renderOrder = 2;
    attach(rig, 'head', mesh, f.c);
    rig.stu.faceMat = m;
  }

  /* =====================================================================
     🎨 옷 색 — 윗옷(몸통·팔) 꼭짓점 색만 물들인다
     ===================================================================== */
  function rgb2hsl(r, g, b) { var mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, h = 0, s = 0; if (mx !== mn) { var d = mx - mn; s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn); h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; h /= 6; } return [h, s, l]; }
  function hsl2rgb(h, s, l) { function f(p, q, t) { if (t < 0) t += 1; if (t > 1) t -= 1; if (t < 1 / 6) return p + (q - p) * 6 * t; if (t < 1 / 2) return q; if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6; return p; } if (!s) return [l, l, l]; var q = l < 0.5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q; return [f(p, q, h + 1 / 3), f(p, q, h), f(p, q, h - 1 / 3)]; }
  function c2(O, i, ic, nm) { return [O[i * ic] / nm, O[i * ic + 1] / nm, O[i * ic + 2] / nm]; }
  function dist3(a, b) { var x = a[0] - b[0], y = a[1] - b[1], z = a[2] - b[2]; return Math.sqrt(x * x + y * y + z * z); }
  /* 모델마다 한 번: 얼굴 지울 꼭짓점(무게) · 겉옷 꼭짓점 마스크 */
  function colorMasks(rig) {
    var a = rig.stu.a; if (a.masks) return a.masks; var proto = Object.getPrototypeOf(a) === Object.prototype ? a : Object.getPrototypeOf(a);
    var mesh = a.mesh, C = mesh.geometry.attributes.color, P = mesh.geometry.attributes.position, n = P.count;
    var O = rig.stu.origColor || C.array, ic = C.itemSize, nm = (O instanceof Uint8Array) ? 255 : (O instanceof Uint16Array ? 65535 : 1);
    var f = a.face, fc = f.c, sk = hexNum(f.skin), skin = [((sk >> 16) & 255) / 255, ((sk >> 8) & 255) / 255, (sk & 255) / 255];
    /* 얼굴: 원래 눈·입 자리만 피부색으로 지운다(얼굴 구 표면 가까이 · 앞머리는 바깥이라 빠진다) */
    var faceW = new Float32Array(n), skinSum = [], skinN = 0, lay = FACE[rig.model] || FACE.girl2;
    var spots = [[lay.L[0] - 3, lay.L[1] + 2, lay.ew * 2.35, lay.eh * 2.4], [lay.R[0] + 3, lay.R[1] + 2, lay.ew * 2.35, lay.eh * 2.4], [lay.M[0], lay.M[1] - 2, lay.ew * 2.5, lay.eh * 2.0]];
    for (var i = 0; i < n; i++) {
      var dx = P.getX(i) - fc.x, dy = P.getY(i) - fc.y, dz = P.getZ(i) - fc.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz);
      if (d < 1e-6 || dz <= 0 || d > f.r * 1.08 || d < f.r * 0.8) continue;
      var th = Math.acos(Math.max(-1, Math.min(1, dy / d))), ph = Math.atan2(dz, -dx);
      var u = (ph - (Math.PI / 2 - 1.05)) / 2.1 * FACE_W, v = (th - (Math.PI / 2 - 0.95)) / 1.9 * FACE_W, w = 0;
      for (var q = 0; q < spots.length; q++) { var e = Math.sqrt(Math.pow((u - spots[q][0]) / spots[q][2], 2) + Math.pow((v - spots[q][1]) / spots[q][3], 2)); w = Math.max(w, 1 - sm((e - 0.55) / 0.45)); }
      if (w <= 0) continue;
      faceW[i] = w;
    }
    /* 피부색은 눈·입 둘레(지우지 않는 얼굴)에서 */
    for (var i2 = 0; i2 < n; i2++) {
      if (faceW[i2] > 0) continue;
      var ex = P.getX(i2) - fc.x, ey = P.getY(i2) - fc.y, ez = P.getZ(i2) - fc.z, dd = Math.sqrt(ex * ex + ey * ey + ez * ez);
      if (ez <= 0 || dd > f.r * 1.08 || dd < f.r * 0.8 || ez / dd < 0.7 || ey / dd > 0.2) continue;
      var c = c2(O, i2, ic, nm); if (dist3(c, skin) < 0.2) { skinSum.push(c); }
    }
    /* 밝은 쪽 절반 평균 — 그늘진 꼭짓점까지 섞으면 지운 자리가 어둡게 뜬다 */
    skinSum.sort(function (p, q) { return (q[0] + q[1] + q[2]) - (p[0] + p[1] + p[2]); });
    var half = skinSum.slice(0, Math.max(1, Math.floor(skinSum.length * 0.5))); skinN = half.length;
    var sAcc = [0, 0, 0]; half.forEach(function (cc) { sAcc[0] += cc[0]; sAcc[1] += cc[1]; sAcc[2] += cc[2]; }); skinSum = sAcc;
    var skinC = skinN > 10 ? [skinSum[0] / skinN, skinSum[1] / skinN, skinSum[2] / skinN] : skin;
    /* 볼·턱·눈가의 거뭇한 얼룩도 피부색으로(정면 가까이 · 눈높이 아래만 → 앞머리·옆머리는 그대로) */
    (function () {
      var sl = skinC[0] * 0.3 + skinC[1] * 0.59 + skinC[2] * 0.11;
      for (var q = 0; q < n; q++) {
        if (faceW[q] >= 0.85) continue;
        var dx = P.getX(q) - fc.x, dy = P.getY(q) - fc.y, dz = P.getZ(q) - fc.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (dz <= 0 || d < f.r * 0.75 || d > f.r * 1.28) continue;
        var ang = Math.acos(Math.min(1, dz / d)), up = dy / f.r;
        if (ang > 0.85 || up > (ang < 0.6 ? 0.44 : 0.32) || up < -1.0) continue;
        var cc = c2(O, q, ic, nm), l = cc[0] * 0.3 + cc[1] * 0.59 + cc[2] * 0.11;
        var bad = Math.max(0, Math.min(1, (sl * 0.88 - l) / (sl * 0.25))) + Math.max(0, Math.min(1, (dist3(cc, skinC) - 0.14) / 0.12));
        bad = Math.min(1, bad) * Math.max(0, Math.min(1, (0.85 - ang) / 0.15)) * Math.max(0, Math.min(1, ((ang < 0.6 ? 0.44 : 0.32) - up) / 0.1));
        if (bad > faceW[q]) faceW[q] = Math.min(0.9, bad);
      }
    })();
    /* 겉옷: 모델마다 정해 둔 허리선 위 몸통(+소매) — 흰 셔츠 · 넥타이 · 피부는 남긴다 */
    var gc = GARMENT[rig.model] || { waist: a.hipY + 0.09, arms: 1, white: 0.66 }, sw = a.shoulderW / 2;
    var top = new Uint8Array(n), topAll = new Uint8Array(n), wristY = Math.max(a.handR.y, a.handL.y) + 0.035;
    for (var k = 0; k < n; k++) {
      var yy = P.getY(k), xx = Math.abs(P.getX(k)); if (faceW[k] > 0 || yy > a.neckY + 0.01) continue;
      var isArm = xx > sw * 0.62;
      if (isArm ? (!gc.arms && !gc.all) || yy < wristY : yy < gc.waist) continue;
      var c3 = c2(O, k, ic, nm), q3 = rgb2hsl(c3[0], c3[1], c3[2]);
      if (dist3(c3, skinC) < 0.12 && !(gc.beige && !isArm && yy < a.neckY - 0.035)) continue;   /* 베이지 조끼는 피부색과 비슷해 목 아래에선 피부로 보지 않는다 */
      topAll[k] = 1;
      if (q3[2] > gc.white && q3[1] < 0.14) continue;                                   /* 흰 셔츠 · 깃 */
      if (gc.tie && q3[0] > 0.5 && q3[0] < 0.72 && q3[1] > 0.12 && Math.abs(P.getX(k)) < 0.03) continue;   /* 넥타이 */
      if (gc.dark && q3[2] < gc.dark && xx < 0.05) continue;                              /* 가슴 리본 */
      top[k] = 1;
    }
    var G = null;
    return (proto.masks = { faceW: faceW, skin: skinC, top: top, topAll: topAll, garment: G, nm: nm, ic: ic });
  }
  /* 꼭짓점 색 잡티 다듬기 — 이웃 꼭짓점 중 색이 비슷한 것끼리만 섞는다(옷·머리 경계는 그대로) */
  var SMOOTH = {};
  function smoothColors(rig, O, ic) {
    if (SMOOTH[rig.model]) return SMOOTH[rig.model].slice(0);
    var g = rig.stu.a.mesh.geometry, idx = g.index ? g.index.array : null, n = g.attributes.position.count;
    if (!idx) return O;
    var nm = (O instanceof Uint8Array) ? 255 : (O instanceof Uint16Array ? 65535 : 1);
    var deg = new Uint16Array(n), i, k;
    for (i = 0; i < idx.length; i++) deg[idx[i]] += 2;
    var start = new Uint32Array(n + 1); for (i = 0; i < n; i++) start[i + 1] = start[i] + deg[i];
    var nb = new Uint32Array(start[n]), fill = new Uint32Array(n);
    for (i = 0; i < idx.length; i += 3) { var a = idx[i], b = idx[i + 1], c = idx[i + 2];
      nb[start[a] + fill[a]++] = b; nb[start[a] + fill[a]++] = c; nb[start[b] + fill[b]++] = a; nb[start[b] + fill[b]++] = c; nb[start[c] + fill[c]++] = a; nb[start[c] + fill[c]++] = b; }
    var cur = new Float32Array(n * 3); for (i = 0; i < n; i++) for (k = 0; k < 3; k++) cur[i * 3 + k] = O[i * ic + k] / nm;
    var nxt = new Float32Array(n * 3), TH = 0.16;
    for (var it = 0; it < 4; it++) {
      for (i = 0; i < n; i++) {
        var r0 = cur[i * 3], g0 = cur[i * 3 + 1], b0 = cur[i * 3 + 2], sr = r0, sg = g0, sb = b0, w = 1;
        for (var e = start[i]; e < start[i] + fill[i]; e++) { var j = nb[e], dr = cur[j * 3] - r0, dg = cur[j * 3 + 1] - g0, db = cur[j * 3 + 2] - b0, d2 = dr * dr + dg * dg + db * db;
          if (d2 > TH * TH) continue; var ww = 1 - Math.sqrt(d2) / TH; sr += cur[j * 3] * ww; sg += cur[j * 3 + 1] * ww; sb += cur[j * 3 + 2] * ww; w += ww; }
        nxt[i * 3] = sr / w; nxt[i * 3 + 1] = sg / w; nxt[i * 3 + 2] = sb / w;
      }
      var t = cur; cur = nxt; nxt = t;
    }
    var out = O.slice(0); for (i = 0; i < n; i++) for (k = 0; k < 3; k++) out[i * ic + k] = cur[i * 3 + k] * nm;
    SMOOTH[rig.model] = out;
    return out.slice(0);
  }
  /* 🙂 얼굴 살 매끈하게 — 눈·코·입 둘레의 울퉁불퉁한 꼭짓점을 이웃 평균으로 다듬는다(모델마다 한 번 계산, 앞머리·귀는 거의 안 건드림) */
  var SMOOTH_POS = {};
  function smoothFace(rig) {
    var a = rig.stu.a, g = a.mesh.geometry, P = g.attributes.position, n = P.count;
    if (g.userData.faceSmoothed) return;
    var hit = SMOOTH_POS[rig.model];
    if (!hit) {
      var idx = g.index ? g.index.array : null; if (!idx) return;
      var f = a.face, fc = f.c, wt = new Float32Array(n), i, k, any = 0;
      for (i = 0; i < n; i++) {
        var dx = P.getX(i) - fc.x, dy = P.getY(i) - fc.y, dz = P.getZ(i) - fc.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (dz <= -f.r * 0.25 || d > f.r * 1.35) continue;
        var ang = Math.acos(Math.max(-1, Math.min(1, dz / (d || 1))));      /* 앞에서 벗어난 각도 */
        var up = dy / f.r;                                                  /* 위쪽(앞머리)은 덜 */
        var w0 = Math.max(0, Math.min(1, (1.25 - ang) / 0.4)) * Math.max(0, Math.min(1, (0.75 - up) / 0.35)) * Math.max(0, Math.min(1, (1.3 - d / f.r) / 0.25));
        if (w0 > 0) { wt[i] = w0; any++; }
      }
      if (window.__dbgFace) console.log("smoothFace", rig.model, "verts", any, "of", n);
      if (!any) return;
      var deg = new Uint16Array(n);
      for (i = 0; i < idx.length; i++) if (wt[idx[i]]) deg[idx[i]] += 2;
      var start = new Uint32Array(n + 1); for (i = 0; i < n; i++) start[i + 1] = start[i] + deg[i];
      var nb = new Uint32Array(start[n]), fill = new Uint32Array(n);
      for (i = 0; i < idx.length; i += 3) { var t = [idx[i], idx[i + 1], idx[i + 2]];
        for (k = 0; k < 3; k++) { var v = t[k]; if (!wt[v]) continue; nb[start[v] + fill[v]++] = t[(k + 1) % 3]; nb[start[v] + fill[v]++] = t[(k + 2) % 3]; } }
      var cur = new Float32Array(n * 3), nxt; for (i = 0; i < n; i++) { cur[i * 3] = P.getX(i); cur[i * 3 + 1] = P.getY(i); cur[i * 3 + 2] = P.getZ(i); }
      nxt = cur.slice(0);
      for (var it = 0; it < 24; it++) {
        var lam = 0.6;
        for (i = 0; i < n; i++) {
          if (!wt[i] || !fill[i]) continue;
          var sx = 0, sy = 0, sz = 0, c = fill[i];
          for (var e = start[i]; e < start[i] + c; e++) { var j = nb[e]; sx += cur[j * 3]; sy += cur[j * 3 + 1]; sz += cur[j * 3 + 2]; }
          var l = lam * wt[i];
          nxt[i * 3] = cur[i * 3] + l * (sx / c - cur[i * 3]); nxt[i * 3 + 1] = cur[i * 3 + 1] + l * (sy / c - cur[i * 3 + 1]); nxt[i * 3 + 2] = cur[i * 3 + 2] + l * (sz / c - cur[i * 3 + 2]);
        }
        var sw = cur; cur = nxt; nxt = sw; nxt.set(cur);
      }
      hit = SMOOTH_POS[rig.model] = cur;
    }
    for (var q = 0; q < n; q++) P.setXYZ(q, hit[q * 3], hit[q * 3 + 1], hit[q * 3 + 2]);
    P.needsUpdate = true; g.computeVertexNormals(); g.userData.faceSmoothed = 1;
  }
  function tint(rig, hex, opt) {
    var a = rig.stu.a, mesh = a.mesh, C = mesh.geometry.attributes.color;
    if (!C) return;
    if (!rig.stu.origColor) rig.stu.origColor = smoothColors(rig, C.array.slice(0), C.itemSize);
    var O = rig.stu.origColor, A = C.array, mk = colorMasks(rig), nm = mk.nm, ic = mk.ic, n = mk.faceW.length;
    for (var i = 0; i < O.length; i++) A[i] = O[i];
    /* 원래 흐린 눈코입 → 피부색 */
    for (var v = 0; v < n; v++) { var w = mk.faceW[v]; if (!w) continue; for (var c = 0; c < 3; c++) A[v * ic + c] = O[v * ic + c] * (1 - w) + mk.skin[c] * nm * w; }
    if (hex) {
      var M2 = (opt && opt.all) ? mk.topAll : mk.top, tn = hexNum(hex);
      var th = rgb2hsl(((tn >> 16) & 255) / 255, ((tn >> 8) & 255) / 255, (tn & 255) / 255), sumL = 0, cnt = 0;
      for (var u = 0; u < n; u++) if (M2[u]) { var cc = c2(O, u, ic, nm); sumL += rgb2hsl(cc[0], cc[1], cc[2])[2]; cnt++; }
      var mean = cnt ? sumL / cnt : 0.5;
      for (var k = 0; k < n; k++) {
        if (!M2[k]) continue;
        var c0 = c2(O, k, ic, nm), l0 = rgb2hsl(c0[0], c0[1], c0[2])[2];
        var L = Math.max(0.05, Math.min(0.94, th[2] * (0.78 + 0.22 * Math.min(1.6, l0 / (mean || 0.5)))));
        var rgb = hsl2rgb(th[0], Math.min(1, th[1]), L);
        A[k * ic] = rgb[0] * nm; A[k * ic + 1] = rgb[1] * nm; A[k * ic + 2] = rgb[2] * nm;
      }
    }
    C.needsUpdate = true;
  }

  /* =====================================================================
     🎩 소품 — 머리 단위(머리 반지름 = 1) · 얼굴 단위 · 몸 단위로 그린다
     ===================================================================== */
  /* 머리 소품: 원점 = 머리 가운데, y=1 머리 꼭대기, z+ 앞 */
  var HEAD = {
    cap: function () { return grp(M(G.half(1.02, 14), mat('#D0473C'), [0, 0.18, 0], null, [1, 0.85, 1]), M(G.cyl(0.62, 0.62, 0.06, 16), mat('#D0473C'), [0, 0.2, 0.78], [0.12, 0, 0], [1, 1, 0.75]), M(G.sph(0.11, 8, 6), mat('#F6F1E6'), [0, 1.04, 0])); },
    bow: function () { var r = mat('#E3557E'); return grp(M(G.cone(0.3, 0.5, 4), r, [-0.26, 0.82, 0.1], [0, 0, Math.PI / 2]), M(G.cone(0.3, 0.5, 4), r, [0.26, 0.82, 0.1], [0, 0, -Math.PI / 2]), M(G.sph(0.13, 8, 6), mat('#C73C64'), [0, 0.82, 0.1])); },
    crown: function () { var gd = mat('#E8B730', { metalness: 0.55, roughness: 0.3 }), g = grp(M(G.cyl(0.62, 0.66, 0.3, 10, true), sideMat('#E8B730', { metalness: 0.55, roughness: 0.3 }), [0, 1.0, 0]));
      for (var i = 0; i < 5; i++) { var a = i / 5 * Math.PI * 2; g.add(M(G.cone(0.13, 0.32, 4), gd, [Math.sin(a) * 0.62, 1.3, Math.cos(a) * 0.62])); g.add(M(G.oct(0.08), mat(['#E0344B', '#3AA0E8', '#45C46B', '#B05CE6', '#F2F2F2'][i], { metalness: 0.2, roughness: 0.2 }), [Math.sin(a) * 0.66, 1.0, Math.cos(a) * 0.66])); }
      return g; },
    phones: function () { var d = mat('#2C2F3A'), p = mat('#E8496E'); return grp(M(G.tor(1.08, 0.07, 6, 20, Math.PI), d, [0, 0.15, -0.05]), M(G.cyl(0.32, 0.32, 0.22, 12), p, [-1.08, 0.12, 0], [0, 0, Math.PI / 2]), M(G.cyl(0.32, 0.32, 0.22, 12), p, [1.08, 0.12, 0], [0, 0, Math.PI / 2])); },
    wizard: function () { return HEAD.wizard_hat(); },
    visor: function () { return grp(M(G.star(0.26, 0.11, 0.08), mat('#FFD34D', { emissive: '#6B4F00', metalness: 0.4 }), [0.55, 0.72, 0.62], [0, 0.5, 0.2])); },
    cat_ears: function (c) { var h = mat(c.hair || '#4A3229'), pk = mat('#F3A1B4'); return grp(M(G.cone(0.3, 0.52, 4), h, [-0.55, 1.02, 0.05], [0, 0.4, 0.25]), M(G.cone(0.3, 0.52, 4), h, [0.55, 1.02, 0.05], [0, -0.4, -0.25]), M(G.cone(0.17, 0.32, 4), pk, [-0.53, 0.99, 0.15], [0, 0.4, 0.25]), M(G.cone(0.17, 0.32, 4), pk, [0.53, 0.99, 0.15], [0, -0.4, -0.25])); },
    hood: function () { var sh = M(geo('hoodShell', function () { return new (T().SphereGeometry)(1.12, 18, 12, Math.PI * 0.62, Math.PI * 1.76, 0, Math.PI * 0.62); }), sideMat('#1E2A44'), [0, 0.02, -0.05], [-0.15, 0, 0], [1.02, 1.04, 1.08]); var rim = M(G.tor(0.92, 0.06, 6, 24, Math.PI * 1.15), glowMat('#38E4FF', 0.9), [0, 0.18, 0.42], [0.35, 0, -Math.PI * 0.075]); return grp(sh, rim); },
    bunny_ears: function () { var w = mat('#F6F2EE'), pk = mat('#F3A1B4'); return grp(M(G.cyl(0.13, 0.16, 1.2, 8), w, [-0.32, 1.5, -0.05], [0, 0, 0.18], [1, 1, 0.55]), M(G.cyl(0.13, 0.16, 1.2, 8), w, [0.32, 1.5, -0.05], [0, 0, -0.18], [1, 1, 0.55]), M(G.cyl(0.07, 0.09, 1.0, 6), pk, [-0.31, 1.5, 0.01], [0, 0, 0.18], [1, 1, 0.4]), M(G.cyl(0.07, 0.09, 1.0, 6), pk, [0.31, 1.5, 0.01], [0, 0, -0.18], [1, 1, 0.4])); },
    wizard_hat: function () { var b = mat('#3A2B78'), g = grp(M(G.cyl(1.45, 1.45, 0.08, 18), b, [0, 0.72, 0]), M(G.cone(0.85, 1.7, 12), b, [0, 1.55, -0.05], [-0.12, 0, 0.08]), M(G.tor(0.84, 0.08, 5, 18), mat('#E8B730', { metalness: 0.5 }), [0, 0.8, 0], [Math.PI / 2, 0, 0]));
      g.add(M(G.star(0.18, 0.08, 0.06), mat('#FFD34D', { emissive: '#6B4F00' }), [0.3, 1.35, 0.62], [0, 0.3, 0])); g.add(M(G.star(0.12, 0.05, 0.05), mat('#FFF3B0', { emissive: '#6B5A00' }), [-0.25, 1.8, 0.42], [0, -0.3, 0])); return g; },
    dragon_horns: function () { var h = mat('#3B2A2A', { roughness: 0.4 }), e = glowMat('#FF7A2E', 0.85); return grp(M(G.cone(0.3, 1.0, 7), h, [-0.5, 1.12, -0.05], [-0.45, 0, 0.55]), M(G.cone(0.3, 1.0, 7), h, [0.5, 1.12, -0.05], [-0.45, 0, -0.55]), M(G.cone(0.13, 0.32, 6), e, [-0.85, 1.48, -0.25], [-0.45, 0, 0.55]), M(G.cone(0.13, 0.32, 6), e, [0.85, 1.48, -0.25], [-0.45, 0, -0.55])); },
    halo: function (c, tk) { var h = M(G.tor(0.6, 0.07, 6, 28), mat('#FFE07A', { emissive: '#B08A10', metalness: 0.3 }), [0, 1.62, -0.05], [Math.PI / 2 - 0.2, 0, 0]), gl = M(G.tor(0.6, 0.18, 6, 28), glowMat('#FFE9A0', 0.35), [0, 1.62, -0.05], [Math.PI / 2 - 0.2, 0, 0]); var g = grp(h, gl); tk.push(function (t) { g.position.y = Math.sin(t * 2) * 0.04; h.rotation.z = t * 0.6; }); return g; },
    hairpin_blossom: function () { var p = mat('#F7B6C8'), g = grp(); for (var i = 0; i < 5; i++) { var a = i / 5 * Math.PI * 2; g.add(M(G.sph(0.11, 6, 4), p, [Math.cos(a) * 0.12, Math.sin(a) * 0.12, 0], null, [1, 1, 0.45])); } g.add(M(G.sph(0.06, 6, 4), mat('#FFD34D'), [0, 0, 0.04])); g.position.set(0.62, 0.68, 0.6); g.rotation.y = 0.6; return grp(g); },
    santa_hat: function (c, tk) { var r = mat('#D3323A'), w = mat('#F7F4EF', { roughness: 0.9 }), cn = M(G.cone(0.95, 1.5, 12), r, [0.15, 1.35, -0.15], [-0.35, 0, -0.45]); return grp(M(G.tor(0.98, 0.2, 6, 20), w, [0, 0.72, 0], [Math.PI / 2, 0, 0]), cn, M(G.sph(0.2, 8, 6), w, [0.75, 1.75, -0.6])); },
    tiara: function () { var s = mat('#D8E2EE', { metalness: 0.7, roughness: 0.25 }), q = mat('#9FE6FF', { metalness: 0.1, roughness: 0.05, emissive: '#1E5A70' }), g = grp(M(G.tor(0.9, 0.04, 4, 20, Math.PI * 0.9), s, [0, 0.72, 0.05], [Math.PI / 2 + 0.25, 0, Math.PI * 0.05]));
      for (var i = -2; i <= 2; i++) g.add(M(G.oct(i === 0 ? 0.14 : 0.08), q, [Math.sin(i * 0.35) * 0.88, 0.9 - Math.abs(i) * 0.04, Math.cos(i * 0.35) * 0.75], null, [0.7, 1.6, 0.5])); return g; },
    unicorn_horn: function () { var g = grp(M(G.cone(0.17, 0.95, 8), mat('#F3E9FF', { emissive: '#3A2860', metalness: 0.2 }), [0, 1.25, 0.45], [0.4, 0, 0])); for (var i = 0; i < 4; i++) g.add(M(G.tor(0.15 - i * 0.03, 0.025, 4, 12), mat(['#FF9BC9', '#9BD7FF', '#FFE58A', '#B49BFF'][i]), [0, 0.9 + i * 0.2, 0.3 + i * 0.075], [Math.PI / 2 + 0.4, 0, 0])); return g; }
  };
  /* 눈 소품: 원점 = 얼굴 구 가운데, 단위 = 얼굴 구 반지름, z=1 얼굴 앞 */
  var EYE = {
    glasses: function () { return EYE.round_glasses(); },
    round_glasses: function () { var f = mat('#C9A040', { metalness: 0.6, roughness: 0.3 }), l = glowMat('#CFE8FF', 0.18); return grp(M(G.tor(0.3, 0.035, 5, 18), f, [-0.36, -0.05, 1.08]), M(G.tor(0.3, 0.035, 5, 18), f, [0.36, -0.05, 1.08]), M(G.cyl(0.025, 0.025, 0.14, 4), f, [0, 0.0, 1.12], [0, 0, Math.PI / 2]), M(G.ring(0, 0.3, 16), l, [-0.36, -0.05, 1.09]), M(G.ring(0, 0.3, 16), l, [0.36, -0.05, 1.09])); },
    star_shades: function () { var d = mat('#1C1A2A', { roughness: 0.2, metalness: 0.4 }), f = mat('#E8B730', { metalness: 0.6 }); return grp(M(G.star(0.34, 0.16, 0.06), f, [-0.38, -0.04, 1.06]), M(G.star(0.34, 0.16, 0.06), f, [0.38, -0.04, 1.06]), M(G.star(0.28, 0.13, 0.07), d, [-0.38, -0.04, 1.08]), M(G.star(0.28, 0.13, 0.07), d, [0.38, -0.04, 1.08]), M(G.box(0.2, 0.04, 0.04), f, [0, 0.02, 1.1])); },
    goggles: function (c, tk) { var b = mat('#2C3446'), l = glowMat('#32F2FF', 0.75), g = grp(M(G.box(1.25, 0.42, 0.14), b, [0, -0.02, 1.02]), M(G.box(0.48, 0.3, 0.05), l, [-0.32, -0.02, 1.1]), M(G.box(0.48, 0.3, 0.05), l, [0.32, -0.02, 1.1]), M(G.tor(1.0, 0.05, 4, 20, Math.PI), b, [0, -0.02, 0.2], [0, 0, 0], [1.05, 1, 1])); g.children[3].rotation.set(Math.PI / 2, 0, 0); var sc = M(G.box(1.1, 0.03, 0.02), glowMat('#FFFFFF', 0.8), [0, 0, 1.13]); g.add(sc); tk.push(function (t) { sc.position.y = -0.12 + ((t * 0.6) % 1) * 0.24; }); return g; },
    thief_mask: function () { var m = mat('#F2E8D6', { roughness: 0.6 }); return grp(M(G.box(1.5, 0.34, 0.08), m, [0, 0.0, 1.03], null), M(G.cone(0.14, 0.3, 4), m, [-0.78, 0.12, 0.95], [0, 0, 0.9]), M(G.cone(0.14, 0.3, 4), m, [0.78, 0.12, 0.95], [0, 0, -0.9]), M(G.sph(0.13, 8, 6), mat('#1A1420'), [-0.35, 0, 1.07], null, [1.3, 0.8, 0.4]), M(G.sph(0.13, 8, 6), mat('#1A1420'), [0.35, 0, 1.07], null, [1.3, 0.8, 0.4])); },
    red_awaken: function (c, tk) { var e = glowMat('#FF2B2B', 0.95), g = grp(M(G.sph(0.17, 8, 6), e, [-0.36, -0.05, 1.05], null, [1, 1.2, 0.3]), M(G.sph(0.17, 8, 6), e, [0.36, -0.05, 1.05], null, [1, 1.2, 0.3]), M(G.plane(0.9, 0.07), glowMat('#FF5A3A', 0.8), [-0.75, 0.0, 1.0], [0, -0.3, 0.1]), M(G.plane(0.9, 0.07), glowMat('#FF5A3A', 0.8), [0.75, 0.0, 1.0], [0, 0.3, -0.1])); tk.push(function (t) { var s = 0.85 + Math.sin(t * 6) * 0.15; g.children[2].scale.x = s; g.children[3].scale.x = s; }); return g; },
    galaxy_band: function () { var b = mat('#241A4A', { emissive: '#2A1060', roughness: 0.4 }), g = grp(M(G.cyl(1.04, 1.04, 0.3, 20, true), sideMat('#241A4A', { emissive: '#2A1060' }), [0, 0, 0.05], null, [1, 1, 1]));
      for (var i = 0; i < 7; i++) { var a = -0.9 + i * 0.3; g.add(M(G.oct(0.045), glowMat('#FFFFFF', 0.95), [Math.sin(a) * 1.07, (i % 3 - 1) * 0.07, Math.cos(a) * 1.07 + 0.05])); } return g; },
    heart_glasses: function () { var f = mat('#FF4F8B', { roughness: 0.3 }), l = glowMat('#FF9AC0', 0.45); return grp(M(G.heart(0.3, 0.06), f, [-0.37, -0.04, 1.06]), M(G.heart(0.3, 0.06), f, [0.37, -0.04, 1.06]), M(G.heart(0.24, 0.07), l, [-0.37, -0.04, 1.08]), M(G.heart(0.24, 0.07), l, [0.37, -0.04, 1.08]), M(G.box(0.18, 0.04, 0.04), f, [0, 0.02, 1.1])); },
    monocle: function () { var f = mat('#D7A93C', { metalness: 0.65, roughness: 0.25 }); return grp(M(G.tor(0.3, 0.04, 5, 18), f, [0.37, -0.05, 1.08]), M(G.ring(0, 0.3, 16), glowMat('#DFF2FF', 0.22), [0.37, -0.05, 1.09]), M(G.cyl(0.012, 0.012, 0.9, 4), f, [0.6, -0.5, 1.02], [0, 0, 0.3])); },
    frost_lens: function () { var l = glowMat('#9FE6FF', 0.6), g = grp(M(G.tor(0.3, 0.04, 5, 18), mat('#DDF4FF', { metalness: 0.5 }), [-0.36, -0.05, 1.08]), M(G.tor(0.3, 0.04, 5, 18), mat('#DDF4FF', { metalness: 0.5 }), [0.36, -0.05, 1.08]), M(G.ring(0, 0.3, 16), l, [-0.36, -0.05, 1.09]), M(G.ring(0, 0.3, 16), l, [0.36, -0.05, 1.09]));
      [-0.62, 0.62].forEach(function (x) { for (var i = 0; i < 3; i++) g.add(M(G.oct(0.07), mat('#E8FAFF', { emissive: '#3A7A90' }), [x + (x < 0 ? -0.05 : 0.05), 0.18 - i * 0.16, 1.05], null, [0.5, 1.4, 0.5])); }); return g; },
    void_eyes: function (c, tk) { var e = glowMat('#A35CFF', 0.95), g = grp(M(G.sph(0.19, 8, 6), e, [-0.36, -0.05, 1.04], null, [1, 1.25, 0.3]), M(G.sph(0.19, 8, 6), e, [0.36, -0.05, 1.04], null, [1, 1.25, 0.3]), M(G.sph(0.34, 8, 6), glowMat('#5A1FB0', 0.35), [-0.36, -0.05, 1.0], null, [1, 1.2, 0.2]), M(G.sph(0.34, 8, 6), glowMat('#5A1FB0', 0.35), [0.36, -0.05, 1.0], null, [1, 1.2, 0.2])); tk.push(function (t) { var s = 1 + Math.sin(t * 3) * 0.15; g.children[2].scale.set(s, s * 1.2, 0.2); g.children[3].scale.set(s, s * 1.2, 0.2); }); return g; }
  };
  /* 몸 소품: 원점 = 몸통 가운데(허리~목 중간), 단위 = 어깨 반폭, z+ 앞 */
  var BODYX = {
    scarf: function () { var r = mat('#D8443A', { roughness: 0.8 }); return grp(M(G.tor(0.48, 0.17, 6, 18), r, [0, 0.98, 0.02], [Math.PI / 2, 0, 0], [1, 0.85, 1]), M(G.box(0.24, 0.7, 0.1), r, [0.22, 0.55, 0.42], [0.15, 0, 0.12])); },
    jumper: function () { return grp(M(G.box(0.36, 0.2, 0.04), mat('#F2C94C', { metalness: 0.5, roughness: 0.3 }), [0.28, 0.45, 0.5])); },
    hoodie: function () { return grp(M(G.half(0.55, 12), sideMat('#7C8494'), [0, 1.0, -0.38], [-1.9, 0, 0], [1, 0.9, 0.8]), M(G.cyl(0.02, 0.02, 0.5, 4), mat('#F2F2F2'), [-0.12, 0.65, 0.5]), M(G.cyl(0.02, 0.02, 0.5, 4), mat('#F2F2F2'), [0.12, 0.65, 0.5])); },
    detective_coat: function () { var c = sideMat('#B08A55'); return grp(M(G.cyl(0.62, 0.92, 0.9, 10, true), c, [0, -0.75, -0.02]), M(G.cone(0.2, 0.45, 3), mat('#9A7646'), [-0.28, 0.85, 0.42], [0.3, 0, 0.6]), M(G.cone(0.2, 0.45, 3), mat('#9A7646'), [0.28, 0.85, 0.42], [0.3, 0, -0.6]), M(G.tor(0.6, 0.05, 4, 16), mat('#5A4330'), [0, -0.38, 0], [Math.PI / 2, 0, 0])); },
    archmage_robe: function () { var r = sideMat('#2A1F5A'), gd = mat('#E8B730', { metalness: 0.5 }); return grp(M(G.cyl(0.62, 1.05, 1.45, 12, true), r, [0, -1.0, 0]), M(G.tor(1.05, 0.04, 4, 24), gd, [0, -1.72, 0], [Math.PI / 2, 0, 0]), M(G.box(0.12, 1.4, 0.03), gd, [0, -1.0, 0.82], [-0.27, 0, 0]), M(G.tor(0.5, 0.06, 4, 16), gd, [0, 0.95, 0], [Math.PI / 2, 0, 0])); },
    paladin_armor: function () { var s = mat('#C9D2DE', { metalness: 0.75, roughness: 0.3 }), gd = mat('#E8B730', { metalness: 0.6, roughness: 0.3 }); return grp(M(G.half(0.38, 8), gd, [-1.0, 0.92, 0], [0, 0, 0.5], [1, 0.8, 1]), M(G.half(0.38, 8), gd, [1.0, 0.92, 0], [0, 0, -0.5], [1, 0.8, 1]), M(geo('plateFront', function () { return new (T().CylinderGeometry)(0.66, 0.7, 0.85, 12, 1, true, -Math.PI * 0.42, Math.PI * 0.84); }), sideMat('#C9D2DE', { metalness: 0.3, roughness: 0.4 }), [0, 0.35, 0.0]), M(G.oct(0.12), mat('#3AA0E8', { emissive: '#103A60' }), [0, 0.4, 0.56], null, [1, 1.3, 0.4]), M(G.tor(0.62, 0.06, 4, 16), gd, [0, -0.15, 0], [Math.PI / 2, 0, 0])); },
    astronaut_suit: function (c, tk) { var w = mat('#F2F4F7', { roughness: 0.5 }), g = grp(M(G.box(0.85, 0.9, 0.4), w, [0, 0.35, -0.72]), M(G.box(0.42, 0.3, 0.05), mat('#2C3446'), [0, 0.38, 0.62]));
      var bt = []; ['#FF4B4B', '#45D66B', '#3AA0E8'].forEach(function (cc, i) { var b = M(G.sph(0.05, 6, 4), glowMat(cc, 0.95), [-0.13 + i * 0.13, 0.38, 0.54]); bt.push(b); g.add(b); }); tk.push(function (t) { bt.forEach(function (b, i) { b.visible = ((t * 2 + i) | 0) % 3 !== 0; }); }); return g; },
    sailor: function () { var n = mat('#2A3A78'), r = mat('#D8343F'); return grp(M(G.box(1.1, 0.55, 0.05), n, [0, 0.75, -0.5], [-0.15, 0, 0]), M(G.box(0.8, 0.06, 0.06), mat('#F7F4EF'), [0, 0.52, -0.52]), M(G.cone(0.22, 0.5, 3), r, [0, 0.55, 0.5], [Math.PI, 0, 0], [1, 1, 0.3])); },
    padding_parka: function () { return grp(M(G.tor(0.5, 0.17, 6, 18), mat('#F7F2E6', { roughness: 1 }), [0, 0.98, -0.12], [Math.PI / 2 - 0.35, 0, 0], [1, 0.9, 1]), M(G.half(0.5, 10), sideMat('#EDE3CC', { roughness: 0.95 }), [0, 0.98, -0.5], [-1.9, 0, 0], [1, 0.85, 0.7])); },
    hanbok: function () { var pk = mat('#F07FA4'); return grp(M(G.box(0.1, 0.55, 0.04), pk, [0.12, 0.35, 0.52], [0, 0, 0.1]), M(G.box(0.1, 0.45, 0.04), pk, [0.24, 0.38, 0.5], [0, 0, -0.2]), M(G.sph(0.08, 6, 4), pk, [0.15, 0.62, 0.52]), M(G.box(0.6, 0.05, 0.05), mat('#F7F4EF'), [-0.05, 0.92, 0.42], [0, 0, -0.5])); },
    idol_stage: function (c, tk) { var gd = mat('#E8B730', { metalness: 0.6, roughness: 0.25 }), g = grp(M(G.box(0.5, 0.1, 0.4), gd, [-0.95, 0.95, 0]), M(G.box(0.5, 0.1, 0.4), gd, [0.95, 0.95, 0])); var sp = [];
      for (var i = 0; i < 8; i++) { var s = M(G.oct(0.05), glowMat('#FFF3B0', 0.95), [(i % 4 - 1.5) * 0.25, 0.1 + ((i / 4) | 0) * 0.45, 0.5]); sp.push(s); g.add(s); } tk.push(function (t) { sp.forEach(function (s, i) { s.scale.setScalar(0.6 + Math.abs(Math.sin(t * 4 + i)) * 0.8); }); }); return g; }
  };
  /* 의상별 윗옷 색 — 의상을 입으면 옷 색보다 먼저 쓴다 */
  var OUTFIT_COLOR = { jumper: '#1F3B78', hoodie: '#8A93A4', detective_coat: '#B08A55', archmage_robe: '#2A1F5A', paladin_armor: '#BFC8D6', astronaut_suit: '#EEF1F5', sailor: '#F2EFE8', padding_parka: '#E8DEC5', hanbok: '#5FC7B0', idol_stage: '#F4F0E6' };
  /* 등 소품: 원점 = 등 가운데(어깨 아래), 단위 = 어깨 반폭, z- 뒤 */
  function wingPair(shape, m, sc, tk, flap) {
    var L = new (T().Group)(), R = new (T().Group)();
    L.add(M(G.wing(shape, 0.05), m, [0, 0, 0], null, [-sc, sc, 1])); R.add(M(G.wing(shape, 0.05), m, [0, 0, 0], null, [sc, sc, 1]));
    L.position.set(-0.1, 0.05, -0.02); R.position.set(0.1, 0.05, -0.02);
    var g = grp(L, R);
    tk.push(function (t) { var a = Math.sin(t * (flap || 3)) * 0.28; L.rotation.y = 0.35 + a; R.rotation.y = -0.35 - a; });
    return g;
  }
  var FEATHER = [[0, 0], [0.5, 0.55], [1.15, 0.95], [1.6, 0.9], [1.45, 0.55], [1.55, 0.3], [1.25, 0.05], [1.35, -0.25], [0.9, -0.3], [0.85, -0.6], [0.4, -0.35]];
  var BAT = [[0, 0], [0.4, 0.6], [1.0, 1.0], [1.7, 0.85], [1.45, 0.3], [1.2, 0.45], [1.0, -0.05], [0.75, 0.2], [0.5, -0.3]];
  var BUTTER = [[0, 0], [0.4, 0.85], [1.1, 1.05], [1.3, 0.55], [0.8, 0.05], [1.05, -0.45], [0.6, -0.75], [0.2, -0.35]];
  var BACK = {
    cloak: function (c, tk) { var cl = M(geo('capeBack', function () { var g = new (T().CylinderGeometry)(0.95, 1.35, 1, 14, 1, true, Math.PI / 2 + 0.35, Math.PI - 0.7); g.translate(0, -0.5, 0); return g; }), sideMat(c.capeCol || '#5B3A9E'), [0, 0, 0]), col = M(G.tor(0.9, 0.08, 4, 18, Math.PI * 1.1), mat('#E8B730'), [0, -0.01, 0], [Math.PI / 2, 0, -Math.PI * 0.05 + Math.PI]); var g = grp(cl, col); g.userData.cape = 1; tk.push(function (t) { cl.rotation.x = -0.06 - Math.sin(t * 2.2) * 0.04; }); return g; },
    hero_cape: function (c, tk) { c.capeCol = '#C2283A'; var g = BACK.cloak(c, tk); c.capeCol = null; return g; },
    butterfly_wings: function (c, tk) { return wingPair(BUTTER, sideMat('#F59AD0', { emissive: '#5A1E48', transparent: true, opacity: 0.9 }), 0.95, tk, 4); },
    wings: function (c, tk) { return wingPair(FEATHER, sideMat('#FFFFFF', { emissive: '#4A4A3A', roughness: 0.8 }), 0.95, tk, 2.6); },
    demon_wings: function (c, tk) { return wingPair(BAT, sideMat('#5A1424', { emissive: '#2A0008' }), 0.95, tk, 3.2); },
    rainbow_wings: function (c, tk) { var g = wingPair(FEATHER, sideMat('#BFD9FF'), 0.85, tk, 2.8); var cols = ['#FFB3C6', '#FFE29A', '#B8F0C4', '#B3D4FF']; cols.forEach(function (cc, i) { [g.children[0], g.children[1]].forEach(function (side, k) { side.add(M(G.wing(FEATHER, 0.06), sideMat(cc), [0, -0.02 - i * 0.02, 0.01 + i * 0.01], null, [(k ? 1 : -1) * (0.75 - i * 0.12), 0.75 - i * 0.12, 1])); }); }); return g; },
    snow_wings: function (c, tk) { return wingPair(FEATHER, sideMat('#CFF3FF', { transparent: true, opacity: 0.75, emissive: '#2A5A70', roughness: 0.2 }), 0.95, tk, 2.4); },
    phoenix_wings: function (c, tk) { var g = wingPair(FEATHER, sideMat('#FF6A2A', { emissive: '#8A2000' }), 1.05, tk, 3.6); [g.children[0], g.children[1]].forEach(function (side, k) { side.add(M(G.wing(FEATHER, 0.06), glowMat('#FFD24A', 0.6), [0, 0, 0.03], null, [(k ? 1 : -1) * 0.7, 0.7, 1])); }); return g; },
    jetpack: function (c, tk) { var m = mat('#8E98A8', { metalness: 0.7, roughness: 0.35 }), f = [M(G.cone(0.14, 0.45, 8), glowMat('#FF9A2E', 0.85), [-0.25, -0.75, -0.2], [Math.PI, 0, 0]), M(G.cone(0.14, 0.45, 8), glowMat('#FF9A2E', 0.85), [0.25, -0.75, -0.2], [Math.PI, 0, 0])];
      var g = grp(M(G.cyl(0.2, 0.2, 0.9, 10), m, [-0.25, -0.05, -0.2]), M(G.cyl(0.2, 0.2, 0.9, 10), m, [0.25, -0.05, -0.2]), M(G.box(0.55, 0.7, 0.3), mat('#4A5468', { metalness: 0.3 }), [0, 0.0, 0.02]), f[0], f[1]); g.scale.setScalar(1.7); g.position.set(0, -0.35, 0.22); g = grp(g); tk.push(function (t) { var s = 0.8 + Math.random() * 0.4; f[0].scale.set(1, s, 1); f[1].scale.set(1, 1.2 - s + 0.8, 1); }); return g; },
    fox_tail: function (c, tk) { var g = new (T().Group)(), tails = []; for (var i = 0; i < 9; i++) { var a = (i - 4) * 0.14, tl = grp(M(G.cone(0.22, 1.3, 7), mat('#FF8A3A', { emissive: '#7A2A00' }), [0, 0.65, 0]), M(G.cone(0.12, 0.42, 7), glowMat('#FFE07A', 0.9), [0, 1.27, 0])); tl.position.set(0, -1.6, -0.1); tl.rotation.set(-0.55 - Math.abs(i - 4) * 0.06, 0, a); tl.scale.setScalar(1.45); tails.push(tl); g.add(tl); }
      tk.push(function (t) { tails.forEach(function (tl, i) { tl.rotation.z = (i - 4) * 0.14 + Math.sin(t * 2 + i) * 0.06; }); }); return g; }
  };
  /* 손 소품: 원점 = 손, 단위 = 머리 반지름, y+ 위로 세워 든다 */
  var HAND = {
    pencil_sword: function (c, tk) { var g = grp(M(G.cyl(0.13, 0.13, 1.9, 6), mat('#F2C94C'), [0, 0.9, 0]), M(G.cone(0.13, 0.35, 6), mat('#F1D2A6'), [0, 2.02, 0]), M(G.cone(0.05, 0.12, 6), mat('#2A2A2A'), [0, 2.16, 0]), M(G.cyl(0.14, 0.14, 0.22, 6), mat('#E28A9A'), [0, -0.12, 0]), M(G.cyl(0.6, 0.6, 1.9, 6), glowMat('#FFF6B0', 0.18), [0, 0.95, 0], null, [0.3, 1, 0.3])); return g; },
    math_wand: function (c, tk) { var s = M(G.star(0.32, 0.14, 0.1), mat('#FFD34D', { emissive: '#7A5A00', metalness: 0.4 }), [0, 1.55, 0]); var g = grp(M(G.cyl(0.05, 0.06, 1.4, 6), mat('#3A2B78'), [0, 0.7, 0]), s); tk.push(function (t) { s.rotation.y = t * 2; }); return g; },
    golden_calc: function () { var g = grp(M(G.box(0.75, 1.0, 0.14), mat('#E8B730', { metalness: 0.6, roughness: 0.3 }), [0, 0.45, 0.12]), M(G.box(0.55, 0.22, 0.03), glowMat('#B8FFD0', 0.9), [0, 0.72, 0.2])); for (var i = 0; i < 9; i++) g.add(M(G.box(0.13, 0.1, 0.03), mat('#FFF3C8'), [(i % 3 - 1) * 0.17, 0.42 - ((i / 3) | 0) * 0.15, 0.2])); return g; },
    grimoire: function (c, tk) { var b = grp(M(G.box(0.95, 0.12, 0.7), mat('#5A2A6E'), [0, 0, 0]), M(G.box(0.88, 0.1, 0.64), mat('#F4ECD8'), [0, 0.07, 0])); b.position.set(0, 0.9, 0.3); var rune = M(G.ring(0.45, 0.52, 20), glowMat('#C68CFF', 0.8), [0, 0.98, 0.3], [-Math.PI / 2, 0, 0]); var g = grp(b, rune); tk.push(function (t) { b.position.y = 0.9 + Math.sin(t * 2) * 0.12; b.rotation.y = Math.sin(t) * 0.3; rune.rotation.z = t; }); return g; },
    thunder_trident: function (c, tk) { var gd = mat('#E8B730', { metalness: 0.6, roughness: 0.3 }), g = grp(M(G.cyl(0.05, 0.05, 2.6, 6), gd, [0, 0.9, 0]), M(G.cone(0.08, 0.45, 4), gd, [0, 2.35, 0]), M(G.cone(0.07, 0.38, 4), gd, [-0.22, 2.2, 0], [0, 0, 0.25]), M(G.cone(0.07, 0.38, 4), gd, [0.22, 2.2, 0], [0, 0, -0.25]), M(G.box(0.55, 0.06, 0.06), gd, [0, 2.02, 0]));
      var bolt = M(G.cyl(0.03, 0.03, 0.9, 4), glowMat('#8FE8FF', 0.95), [0.15, 2.1, 0.1], [0, 0, 0.5]); g.add(bolt); tk.push(function (t) { bolt.visible = ((t * 8) | 0) % 3 === 0; bolt.rotation.z = Math.sin(t * 13) * 0.8; }); return g; },
    galaxy_staff: function (c, tk) { var orb = M(G.ico(0.28), mat('#3A1F7A', { emissive: '#5A2AB0', roughness: 0.2 }), [0, 2.25, 0]), rg = M(G.tor(0.42, 0.03, 4, 24), glowMat('#C8B4FF', 0.85), [0, 2.25, 0], [1.2, 0, 0]); var g = grp(M(G.cyl(0.05, 0.06, 2.2, 6), mat('#D8E2EE', { metalness: 0.7 }), [0, 1.0, 0]), orb, rg); tk.push(function (t) { rg.rotation.z = t * 1.5; orb.rotation.y = t; }); return g; },
    book: function () { return grp(M(G.box(0.75, 0.95, 0.22), mat('#2E6FD0'), [0, 0.35, 0.18]), M(G.box(0.7, 0.9, 0.18), mat('#F7F2E6'), [0.04, 0.35, 0.18]), M(G.box(0.5, 0.12, 0.02), mat('#F2C94C'), [0, 0.55, 0.3])); },
    bubble_tea: function () { return grp(M(G.cyl(0.3, 0.24, 0.8, 10), mat('#D9B48A', { transparent: true, opacity: 0.92 }), [0, 0.42, 0.15]), M(G.cyl(0.31, 0.31, 0.06, 10), mat('#F4F0E8'), [0, 0.84, 0.15]), M(G.cyl(0.04, 0.04, 0.6, 5), mat('#E85A7A'), [0.08, 1.05, 0.15], [0, 0, 0.12]), M(G.sph(0.06, 5, 4), mat('#2A1A12'), [-0.1, 0.12, 0.38]), M(G.sph(0.06, 5, 4), mat('#2A1A12'), [0.1, 0.15, 0.37])); },
    ruler_blade: function () { var g = grp(M(G.box(0.36, 2.4, 0.05), mat('#9FD6F5', { transparent: true, opacity: 0.85, roughness: 0.2 }), [0, 1.2, 0])); for (var i = 0; i < 10; i++) g.add(M(G.box(i % 5 ? 0.1 : 0.18, 0.02, 0.06), mat('#24324A'), [-0.12 + (i % 5 ? 0 : 0.04), 0.2 + i * 0.22, 0.01])); return g; },
    star_scepter: function (c, tk) { var s = M(G.star(0.42, 0.18, 0.12), mat('#FFE07A', { emissive: '#8A6A00', metalness: 0.4 }), [0, 1.9, 0]), gl = M(G.sph(0.55, 10, 8), glowMat('#FFF3B0', 0.25), [0, 1.9, 0]); var g = grp(M(G.cyl(0.06, 0.06, 1.8, 6), mat('#D8E2EE', { metalness: 0.7 }), [0, 0.85, 0]), s, gl); tk.push(function (t) { s.rotation.y = t * 1.2; gl.scale.setScalar(0.9 + Math.sin(t * 3) * 0.1); }); return g; }
  };
  /* 오라: 원점 = 발밑(무대 위), 월드 단위(학생 키 2.5) */
  function ringOf(n, R, make, g) { for (var i = 0; i < n; i++) { var a = i / n * Math.PI * 2, o = make(i, a); o.position.x += Math.cos(a) * R; o.position.z += Math.sin(a) * R; g.add(o); } return g; }
  function floaters(g, tk, n, R, H, make, speed) {
    var ps = [];
    for (var i = 0; i < n; i++) { var o = make(i); o.userData.ph = i / n; o.userData.a = i * 2.39; ps.push(o); g.add(o); }
    tk.push(function (t) { ps.forEach(function (o) { var k = (t * (speed || 0.25) + o.userData.ph) % 1, a = o.userData.a + t * 0.5; o.position.set(Math.cos(a) * R * (0.6 + 0.4 * Math.sin(o.userData.a)), k * H, Math.sin(a) * R * (0.6 + 0.4 * Math.sin(o.userData.a))); o.rotation.y = t * 2 + o.userData.a; var f = Math.min(1, k * 4, (1 - k) * 4); o.scale.setScalar(Math.max(0.01, f)); }); });
    return g;
  }
  var AURA = {
    clover: function () { var g = new (T().Group)(), l = mat('#45C46B'); for (var i = 0; i < 4; i++) { var a = i * Math.PI / 2; g.add(M(G.heart(0.16, 0.03), l, [Math.cos(a) * 0.17, 0.03, Math.sin(a) * 0.17], [-Math.PI / 2, 0, a - Math.PI / 2])); } g.position.set(0.55, 0, 0.35); return grp(g); },
    star_ring: function (c, tk) { var g = ringOf(10, 0.95, function (i) { return M(G.star(0.09, 0.04, 0.03), mat('#FFE07A', { emissive: '#8A6A00' }), [0, 0.06, 0], [-Math.PI / 2, 0, 0]); }, new (T().Group)()); g.add(M(G.ring(0.85, 1.05, 40), glowMat('#FFE9A0', 0.35), [0, 0.02, 0], [-Math.PI / 2, 0, 0])); tk.push(function (t) { g.rotation.y = t * 0.6; }); return g; },
    ice_crystal: function (c, tk) { var g = ringOf(7, 0.9, function (i) { return M(G.oct(0.16), mat('#CFF3FF', { emissive: '#2A5A70', transparent: true, opacity: 0.85, roughness: 0.1 }), [0, 0.22, 0], null, [0.6, 1.8 + (i % 3) * 0.5, 0.6]); }, new (T().Group)()); g.add(M(G.ring(0.2, 1.1, 32), glowMat('#BFEFFF', 0.3), [0, 0.02, 0], [-Math.PI / 2, 0, 0])); tk.push(function (t) { g.rotation.y = -t * 0.3; }); return g; },
    aura: function (c, tk) { var g = new (T().Group)(); var f = []; for (var i = 0; i < 9; i++) { var a = i / 9 * Math.PI * 2, o = M(G.cone(0.13, 0.6, 6), glowMat(i % 2 ? '#FFB02E' : '#FF5A1F', 0.5), [Math.cos(a) * 0.8, 0.3, Math.sin(a) * 0.8]); f.push(o); g.add(o); } tk.push(function (t) { f.forEach(function (o, i) { var s = 0.7 + Math.abs(Math.sin(t * 5 + i * 1.3)) * 0.6; o.scale.set(1, s, 1); o.position.y = 0.3 * s; }); g.rotation.y = t * 0.4; }); return g; },
    rainbow_aurora: function (c, tk) { var g = new (T().Group)(), cols = ['#FF7AA8', '#FFE07A', '#7AF0A0', '#7AC8FF']; cols.forEach(function (cc, i) { g.add(M(G.tor(0.8 + i * 0.04, 0.025, 4, 40), glowMat(cc, 0.45), [0, 0.35 + i * 0.32, 0], [Math.PI / 2 + Math.sin(i) * 0.25, 0, 0])); }); tk.push(function (t) { g.children.forEach(function (o, i) { o.rotation.z = t * (0.5 + i * 0.1); o.rotation.x = Math.PI / 2 + Math.sin(t + i) * 0.25; }); }); return g; },
    blackhole: function (c, tk) { var g = grp(M(G.ring(0.0, 0.45, 32), mat('#05030A', { roughness: 1 }), [0, 0.02, 0], [-Math.PI / 2, 0, 0]), M(G.ring(0.45, 1.15, 40), glowMat('#8A4BFF', 0.55), [0, 0.03, 0], [-Math.PI / 2, 0, 0]), M(G.ring(0.6, 0.75, 40), glowMat('#FFB07A', 0.6), [0, 0.04, 0], [-Math.PI / 2, 0, 0])); floaters(g, tk, 12, 1.0, 0.6, function () { return M(G.oct(0.04), glowMat('#FFFFFF', 0.9)); }, 0.5); tk.push(function (t) { g.children[1].rotation.z = t; g.children[2].rotation.z = -t * 1.5; }); return g; },
    petals: function (c, tk) { return floaters(new (T().Group)(), tk, 14, 1.0, 2.4, function () { return M(G.sph(0.07, 5, 3), sideMat('#F7B6C8'), null, null, [1, 0.3, 0.7]); }, 0.18); },
    snow_aura: function (c, tk) { var g = floaters(new (T().Group)(), tk, 16, 1.0, 2.6, function () { return M(G.oct(0.045), mat('#FFFFFF', { emissive: '#8AA0B0' })); }, 0.12); g.add(M(G.ring(0.3, 0.95, 28), glowMat('#EAF6FF', 0.28), [0, 0.02, 0], [-Math.PI / 2, 0, 0])); return g; },
    notes: function (c, tk) { return floaters(new (T().Group)(), tk, 8, 0.95, 2.4, function (i) { return grp(M(G.sph(0.08, 6, 4), mat(i % 2 ? '#7AC8FF' : '#FF7AA8', { emissive: i % 2 ? '#1A4A70' : '#701A40' }), [0, 0, 0], null, [1.2, 0.9, 0.6]), M(G.box(0.025, 0.28, 0.025), mat('#2A2A3A'), [0.08, 0.14, 0])); }, 0.2); },
    lightning: function (c, tk) { var g = new (T().Group)(), bs = []; for (var i = 0; i < 5; i++) { var a = i / 5 * Math.PI * 2, b = grp(M(G.cyl(0.03, 0.03, 0.7, 4), glowMat('#9FE8FF', 0.95), [0, 0.35, 0], [0, 0, 0.4]), M(G.cyl(0.03, 0.03, 0.7, 4), glowMat('#9FE8FF', 0.95), [0.14, 0.95, 0], [0, 0, -0.4]), M(G.cyl(0.03, 0.03, 0.6, 4), glowMat('#FFFFFF', 0.95), [0.02, 1.5, 0], [0, 0, 0.35])); b.position.set(Math.cos(a) * 0.85, 0, Math.sin(a) * 0.85); bs.push(b); g.add(b); }
      g.add(M(G.ring(0.7, 1.0, 32), glowMat('#7FD8FF', 0.35), [0, 0.02, 0], [-Math.PI / 2, 0, 0])); tk.push(function (t) { bs.forEach(function (b, i) { b.visible = ((t * 9 + i * 3) | 0) % 4 === 0; }); }); return g; }
  };
  var SLOT_OF = {};
  [['head', HEAD], ['eye', EYE], ['body', BODYX], ['back', BACK], ['hand', HAND], ['aura', AURA]].forEach(function (p) { for (var k in p[1]) if (!SLOT_OF[k]) SLOT_OF[k] = p[0]; });
  SLOT_OF.crown = 'head'; SLOT_OF.wings = 'back'; SLOT_OF.aura = 'aura'; SLOT_OF.glasses = 'eye';
  function wornOf(list, slot) {
    var A = window.GNS_AVATAR;
    if (A && A.wornOf) { try { return A.wornOf(list, slot) || ''; } catch (e) { } }
    list = list || []; for (var i = list.length - 1; i >= 0; i--) { var s = (A && A.slotOf) ? A.slotOf(list[i]) : SLOT_OF[list[i]]; if (s === slot) return list[i]; }
    return '';
  }

  /* =====================================================================
     👕 입히기
     ===================================================================== */
  function undress(rig) {
    var s = rig.stu; if (!s) return;
    s.parts.forEach(function (o) { if (o.parent) o.parent.remove(o); o.traverse(function (q) { if (q.material && !q.material.userData.stuShared) { if (q.material.map && !(q.material.map.userData && q.material.map.userData.stuShared)) q.material.map.dispose(); q.material.dispose(); } }); });
    s.parts = []; s.tick = [];
  }
  function dress(rig, av) {
    if (!rig || !rig.modelObj || !T()) return;
    av = av || {};
    if (window.GNS_AVATAR && window.GNS_AVATAR.norm) { try { av = window.GNS_AVATAR.norm(av); } catch (e) { } }
    if (!rig.stu) rig.stu = { parts: [], tick: [] };
    undress(rig);
    var a = rig.stu.a || (rig.stu.a = anchors(rig));
    if (!a) return;
    var cos = av.cos || [], tk = rig.stu.tick, ctx = { hair: '#4A3229' };
    var w = { head: wornOf(cos, 'head'), eye: wornOf(cos, 'eye'), body: wornOf(cos, 'body'), back: wornOf(cos, 'back'), hand: wornOf(cos, 'hand'), aura: wornOf(cos, 'aura') };
    /* 예전 소품(acc) — 같은 부위에 코인 상점 의상이 없을 때만 */
    var acc = av.acc || 'none';
    if (acc === 'glasses' && !w.eye) w.eye = 'glasses';
    else if (acc === 'scarf') w.scarf = 1;
    else if (acc !== 'none' && HEAD[acc] && !w.head) w.head = acc;
    /* 옷 색 · 의상 색 */
    var col = w.body && OUTFIT_COLOR[w.body] ? OUTFIT_COLOR[w.body] : (av.color && String(av.color).toUpperCase() !== DEF_COLOR ? av.color : '');
    tint(rig, col, { all: w.body === 'astronaut_suit' || w.body === 'paladin_armor' });
    /* 표정 */
    smoothFace(rig);
    addFace(rig, av.face);
    var hc = a.head.c, hr = a.headR;
    /* 머리 — 머리 가운데 · 머리 반지름 단위 */
    if (w.head && HEAD[w.head]) { var h = HEAD[w.head](ctx, tk); h.scale.set(a.head.rx * 1.0, a.head.ry * 0.98, a.head.rz * 1.0); attach(rig, 'head', h, V(hc.x, hc.y - a.head.ry * 0.05, hc.z)); }
    /* 눈 — 얼굴 구 단위 */
    if (w.eye && EYE[w.eye]) { var e = EYE[w.eye](ctx, tk); e.scale.setScalar(a.face.r); attach(rig, 'head', e, a.face.c); }
    /* 몸 — 몸통 가운데 · 어깨 반폭 단위 */
    var sw = a.shoulderW / 2, tc = V(0, (a.hipY + a.neckY) / 2, (a.chestZ + a.backZ) / 2), tz = Math.max(0.05, (a.chestZ - a.backZ) / 2) / sw;
    function bodyAt(o) { o.scale.set(sw, (a.neckY - a.hipY) / 2, sw * Math.max(0.55, tz * 1.6)); attach(rig, 'body', o, tc); }
    if (w.scarf) bodyAt(BODYX.scarf(ctx, tk));
    if (w.body && BODYX[w.body]) bodyAt(BODYX[w.body](ctx, tk));
    if (w.back && BACK[w.back]) {
      var bk = BACK[w.back](ctx, tk);
      if (bk.userData.cape) {   /* 망토: 목에서 무릎까지, 어깨 너비 */
        var capeH = a.neckY - a.kneeY; bk.scale.set(sw * 1.05, capeH, Math.max(0.6, tz) * sw * 1.15); attach(rig, 'body', bk, V(0, a.neckY - 0.01, tc.z));
      } else { bk.scale.setScalar(sw * 1.25); attach(rig, 'body', bk, V(0, a.backPt.y, a.backPt.z - 0.006)); }
    }
    /* 손 — 오른손(armR 쪽)에 든다 */
    if (w.hand && HAND[w.hand]) { var hd = HAND[w.hand](ctx, tk); hd.scale.setScalar(hr * 0.85); attach(rig, 'elbowR', hd, V(a.handR.x, a.handR.y - 0.025, a.handR.z + 0.03)); var rr0 = Math.atan2(Math.abs(a.handR.x - a.bone.armR.x), Math.max(0.01, a.bone.armR.y - a.handR.y)); hd.rotation.set(0.12, 0, rr0 - 0.12); }
    /* 오라 — 학생 뿌리(무대) 기준 */
    if (w.aura && AURA[w.aura]) { var au = AURA[w.aura](ctx, tk); rig.group.add(au); rig.stu.parts.push(au); }
    rig.stu.worn = w;
  }
  function tick(rig, t) {
    var s = rig && rig.stu; if (!s || !s.tick) return;
    for (var i = 0; i < s.tick.length; i++) { try { s.tick[i](t); } catch (e) { } }
  }

  /* =====================================================================
     🕺 3D 춤 — 코인 상점 춤 id 와 같다. 값: 라디안 · y 는 월드(학생 키 2.5)
     팔: z− = 왼팔(armL) 들기, z+ = 오른팔(armR) 들기, x− = 앞으로
     팔꿈치 x− = 앞으로 굽힘 · 무릎 x+ = 뒤로 굽힘 · 다리 x− = 앞으로
     ===================================================================== */
  function beat(t, bpm) { return t * (bpm || 120) / 60; }
  function P0() { return { y: 0, x: 0, spin: 0, bx: 0, by: 0, bz: 0, sy: 1, hx: 0, hy: 0, hz: 0, aLx: 0, aLy: 0, aLz: -0.1, aRx: 0, aRy: 0, aRz: 0.1, eLx: -0.15, eLz: 0, eRx: -0.15, eRz: 0, lLx: 0, lLz: 0, lRx: 0, lRz: 0, kL: 0.03, kR: 0.03 }; }
  var DANCE = {
    idle: function (t) { var p = P0(), b = Math.sin(t * 2); p.sy = 1 + b * 0.012; p.hy = Math.sin(t * 0.6) * 0.35; p.hx = Math.sin(t * 0.9) * 0.04; p.aLz = -0.12 - b * 0.03; p.aRz = 0.12 + b * 0.03; return p; },
    walk: function (t) { var p = P0(), s = Math.sin(t * 7); p.y = Math.abs(s) * 0.05; p.lLx = -s * 0.45; p.lRx = s * 0.45; p.kL = Math.max(0, s) * 0.7; p.kR = Math.max(0, -s) * 0.7; p.aLx = s * 0.5; p.aRx = -s * 0.5; p.eLx = p.eRx = -0.4; p.by = s * 0.08; return p; },
    wave: function (t) { var p = P0(), w = Math.sin(t * 9); p.aRz = 2.5; p.aRx = -0.15; p.eRz = 0.35 + w * 0.45; p.eRx = -0.1; p.hz = -0.12; p.bz = 0.04; p.y = Math.abs(Math.sin(t * 4.5)) * 0.04; return p; },
    jump: function (t) { var p = P0(), k = (t % 1.1) / 1.1, cr = k < 0.2 ? sm(k / 0.2) : (k > 0.85 ? sm((1 - k) / 0.15) * 0.6 : 0), up = (k >= 0.2 && k <= 0.85) ? Math.sin((k - 0.2) / 0.65 * Math.PI) : 0;
      p.y = up * 0.75 - cr * 0.12; p.lLx = p.lRx = -cr * 0.5 - up * 0.25; p.kL = p.kR = cr * 1.0 + up * 0.5; p.bx = cr * 0.2; p.aLz = -0.2 - up * 2.3; p.aRz = 0.2 + up * 2.3; p.aLx = p.aRx = cr * 0.4; p.hx = -up * 0.15; return p; },
    groove: function (t) { var p = P0(), b = beat(t, 110) * Math.PI * 2, s = Math.sin(b), d = Math.abs(Math.sin(b / 2));
      p.y = -d * 0.06; p.kL = p.kR = 0.15 + d * 0.35; p.lLx = p.lRx = -d * 0.18; p.bx = d * 0.06; p.bz = s * 0.06; p.hz = -s * 0.08; p.hx = d * 0.1;
      p.aLz = -0.3 - Math.max(0, s) * 0.25; p.aRz = 0.3 + Math.max(0, -s) * 0.25; p.eLx = p.eRx = -0.9; p.aLx = p.aRx = -0.25; return p; },
    parapara: function (t) { var p = P0(), b = beat(t, 128), k = b % 2, a = sm(k < 1 ? k * 3 : (k - 1) * 3), up = k < 1 ? a : 1 - a, st = Math.sin(b * Math.PI);
      p.aRz = 0.35 + up * 1.9; p.aLz = -0.35 - (1 - up) * 1.9; p.aRx = -up * 0.4; p.aLx = -(1 - up) * 0.4; p.eRx = -0.2; p.eLx = -0.2; p.hz = (0.5 - up) * 0.2; p.by = (up - 0.5) * 0.25; p.bz = (0.5 - up) * 0.06;
      p.y = Math.abs(st) * 0.04; p.kL = 0.1 + Math.max(0, st) * 0.3; p.kR = 0.1 + Math.max(0, -st) * 0.3; return p; },
    catdance: function (t) { var p = P0(), b = beat(t, 120) * Math.PI * 2, s = Math.sin(b), s2 = Math.sin(b * 2);
      p.aLz = -1.75; p.aRz = 1.75; p.aLx = p.aRx = -0.5; p.eLx = -1.25 + s2 * 0.15; p.eRx = -1.25 - s2 * 0.15; p.eLz = -0.3; p.eRz = 0.3; p.by = s * 0.18; p.hz = s * 0.14; p.hy = -s * 0.15; p.y = Math.abs(s) * 0.03; p.kL = p.kR = 0.15 + Math.abs(s) * 0.15; return p; },
    heart: function (t) { var p = P0(), b = beat(t, 100), k = b % 4, up = k < 2 ? sm(k) : 1 - sm(k - 2);
      p.aLz = -0.5 - up * 2.0; p.aRz = 0.5 + up * 2.0; p.aLx = p.aRx = -0.6 * (1 - up) - 0.15; p.eLx = p.eRx = -0.7 - up * 0.4; p.eLz = 0.5 * up; p.eRz = -0.5 * up; p.hz = Math.sin(b * Math.PI) * 0.1; p.hx = -up * 0.1; p.y = up * 0.03; p.bz = (up - 0.5) * 0.05; return p; },
    shuffle: function (t) { var p = P0(), b = beat(t, 130) * Math.PI * 2, s = Math.sin(b), c = Math.cos(b);
      p.lLx = -Math.max(0, s) * 0.6; p.lRx = Math.min(0, s) * 0.6; p.lLz = -Math.max(0, s) * 0.3; p.lRz = -Math.min(0, s) * 0.3; p.kL = Math.max(0, s) * 0.8; p.kR = Math.max(0, -s) * 0.8; p.x = c * 0.25; p.y = Math.abs(s) * 0.07; p.by = -s * 0.15;
      p.aLz = -0.4; p.aRz = 0.4; p.aLx = s * 0.6; p.aRx = -s * 0.6; p.eLx = p.eRx = -1.0; return p; },
    robot: function (t) { var p = P0(), q = Math.floor(t * 3) % 8, P = [[0.3, 0.3, 0, 0, -1.2, -1.2], [1.57, 0.3, 0.2, 0, 0, -1.2], [1.57, 1.57, 0.2, 0, 0, 0], [0.3, 1.57, -0.2, 0.3, -1.2, 0], [0.3, 0.3, 0, -0.3, -1.2, -1.2], [2.4, 2.4, 0, 0, 0, 0], [1.57, 1.57, -0.25, 0, -1.2, -1.2], [0.3, 0.3, 0.25, 0, 0, -1.2]][q];
      p.aLz = -P[0]; p.aRz = P[1]; p.hy = P[2]; p.by = P[3]; p.eLx = P[4]; p.eRx = P[5]; p.y = (q % 2) * 0.03; p.kL = p.kR = (q % 2) * 0.2; return p; },
    armwave: function (t) { var p = P0(), b = beat(t, 90) * Math.PI * 2;
      p.aLz = -1.45 - Math.sin(b) * 0.3; p.aRz = 1.45 + Math.sin(b - 1.6) * 0.3; p.eLz = -Math.sin(b + 0.8) * 0.6; p.eRz = Math.sin(b - 0.8) * 0.6; p.hz = Math.sin(b - 0.8) * 0.15; p.bz = Math.sin(b - 0.8) * 0.06; p.y = (Math.sin(b * 2) + 1) * 0.015; p.kL = p.kR = 0.1 + (Math.sin(b * 2) + 1) * 0.08; return p; },
    floss: function (t) { var p = P0(), b = beat(t, 140) * Math.PI * 2, s = Math.sin(b), c = Math.cos(b);
      p.aLz = -0.45 - s * 0.55; p.aRz = 0.45 - s * 0.55; p.aLx = c * 0.55; p.aRx = -c * 0.55; p.eLx = p.eRx = -0.1; p.bz = s * 0.12; p.x = -s * 0.18; p.by = -s * 0.1; p.hz = -s * 0.08; p.kL = 0.1 + Math.max(0, s) * 0.2; p.kR = 0.1 + Math.max(0, -s) * 0.2; return p; },
    cheer: function (t) { var p = P0(), k = t % 1, up = Math.max(0, Math.sin(k * Math.PI)), v = Math.floor(t) % 2;
      p.y = up * 0.55; p.aLz = v ? -2.5 : -1.2; p.aRz = v ? 2.5 : 1.2; p.aLx = p.aRx = v ? 0 : -0.3; p.eLx = p.eRx = -0.05; p.lLz = -up * 0.35; p.lRz = up * 0.35; p.kL = p.kR = up * 0.4 + (1 - up) * 0.15; p.hx = v ? -0.12 : 0.06; return p; },
    gise: function (t) { var p = P0(), b = beat(t, 150) * Math.PI * 2;
      p.aLz = -1.0 - Math.sin(b * 1.3) * 1.1; p.aRz = 1.0 + Math.sin(b * 0.9 + 2) * 1.1; p.aLx = Math.sin(b * 0.7) * 0.8; p.aRx = Math.sin(b * 1.1 + 1) * 0.8; p.eLx = -0.55 - Math.sin(b * 2) * 0.45; p.eRx = -0.55 - Math.sin(b * 2 + 1) * 0.45;
      p.lLx = -Math.max(0, Math.sin(b)) * 0.5; p.lRx = -Math.max(0, Math.sin(b + Math.PI)) * 0.5; p.kL = Math.max(0, Math.sin(b)) * 0.8; p.kR = Math.max(0, Math.sin(b + Math.PI)) * 0.8; p.bz = Math.sin(b * 0.5) * 0.14; p.by = Math.sin(b * 0.6) * 0.25; p.hz = Math.sin(b * 1.7) * 0.18; p.hx = Math.sin(b * 1.3) * 0.12; p.y = Math.abs(Math.sin(b)) * 0.12; return p; },
    spin: function (t) { var p = P0(), k = (t % 2.4) / 2.4, s = sm(Math.min(1, k * 1.6)), open = Math.sin(Math.min(1, k * 1.6) * Math.PI);
      p.spin = s * Math.PI * 2; p.aLz = -1.2 - open * 0.5; p.aRz = 1.2 + open * 0.5; p.eLx = p.eRx = -0.1; p.y = open * 0.2; p.lLz = -open * 0.1; p.kR = open * 0.6; p.lRx = -open * 0.3; p.hx = -open * 0.1; return p; },
    victory: function (t) { var p = P0(), k = t % 4;
      if (k < 1) { var u = Math.sin(k * Math.PI); p.y = u * 0.8; p.aLz = -0.2 - 2.4 * u; p.aRz = 0.2 + 2.4 * u; p.kL = p.kR = u * 0.5; p.lLx = p.lRx = -u * 0.2; return p; }
      if (k < 2) { var q = Math.sin((k - 1) * Math.PI * 4); p.aRz = 2.0 + q * 0.3; p.eRx = -1.1; p.aLz = -0.3; p.bz = 0.06; p.hx = -0.1; p.hz = -0.08; p.y = Math.abs(q) * 0.04; p.kL = p.kR = 0.2; return p; }
      if (k < 3.2) { p.spin = sm((k - 2) / 1.2) * Math.PI * 2; p.aLz = -1.4; p.aRz = 1.4; p.eLx = p.eRx = -0.1; p.y = Math.sin(((k - 2) / 1.2) * Math.PI) * 0.15; return p; }
      p.aRz = 2.6; p.eRz = 0.3; p.aLz = -0.25; p.hx = -0.15; p.hz = -0.1; p.bz = 0.05; return p; }
  };
  DANCE.hop = DANCE.jump;
  function dance(rig, id, t) {
    if (!rig || !rig.body) return null;
    var f = DANCE[id] || DANCE.groove, p;
    try { p = f(t) || P0(); } catch (e) { p = P0(); }
    rig.body.rotation.set(p.bx, p.by, p.bz); rig.body.scale.set(1, p.sy, 1);
    rig.head.rotation.set(p.hx, p.hy, p.hz);
    /* 모델의 기본 자세는 팔을 비스듬히 벌린 A자 — 춤 값은 '팔을 곧게 내린 자세' 기준이라 그 각도만큼 안쪽으로 돌려 준다 */
    var an = rig.stu && rig.stu.a, rl = 0, rr = 0;
    if (an) {
      if (an.restL == null) { var bL = an.bone.armL, bR = an.bone.armR; an.restL = bL ? Math.atan2(Math.abs(an.handL.x - bL.x), Math.max(0.01, bL.y - an.handL.y)) : 0; an.restR = bR ? Math.atan2(Math.abs(an.handR.x - bR.x), Math.max(0.01, bR.y - an.handR.y)) : 0; }
      rl = an.restL; rr = an.restR;
    }
    rig.armL.rotation.set(p.aLx, p.aLy, p.aLz + rl); rig.armR.rotation.set(p.aRx, p.aRy, p.aRz - rr);
    rig.legL.rotation.set(p.lLx, 0, p.lLz); rig.legR.rotation.set(p.lRx, 0, p.lRz);
    var j = rig.joints;
    if (j) { j.elbowL.rotation.set(p.eLx, 0, p.eLz); j.elbowR.rotation.set(p.eRx, 0, p.eRz); j.kneeL.rotation.set(p.kL, 0, 0); j.kneeR.rotation.set(p.kR, 0, 0); }
    /* 무릎을 굽히면 몸이 내려간다(발이 무대를 뚫지 않게) */
    var dip = (1 - Math.cos(Math.min(p.kL, p.kR))) * 0.55;
    if (rig.modelObj) { rig.modelObj.rotation.y = p.spin || 0; }
    rig.stuOffset = { x: p.x || 0, y: (p.y || 0) - dip };
    return p;
  }

  /* 🏆 황금 동상 — 같은 3D 학생(소품까지)을 금빛 재질로 바꾼다. off 면 원래 재질로 */
  var GOLD = null;
  function goldMats() {
    if (GOLD) return GOLD;
    var THREE = T(), p = { color: 0xE3B341, roughness: 0.34, metalness: 0.3, emissive: 0x4A3000, emissiveIntensity: 0.35, flatShading: false };
    var a = new THREE.MeshStandardMaterial(p), b = new THREE.MeshStandardMaterial(p); b.skinning = true;
    a.userData.stuShared = 1; b.userData.stuShared = 1;
    return (GOLD = { mesh: a, skin: b });
  }
  function setGold(rig, on) {
    if (!rig || !rig.group) return;
    var g = goldMats();
    rig.group.traverse(function (o) {
      if (!o.isMesh) return;
      if (on) {
        if (!o.userData.origMat) o.userData.origMat = o.material;
        var om = o.userData.origMat;
        if (om && om.blending === 2) { o.visible = false; return; }          /* 빛 효과(더하기 섞기)는 동상에서 감춘다 */
        if (om && om.map && om.transparent && o.renderOrder === 2) { o.visible = false; return; }   /* 얼굴 그림도 금상에선 감춘다 */
        o.material = o.isSkinnedMesh ? g.skin : g.mesh;
      } else if (o.userData.origMat) { o.material = o.userData.origMat; o.visible = true; o.userData.origMat = null; }
    });
    rig.stuGold = !!on;
  }
  window.GNS_STU3D = { version: 6, setGold: setGold, dress: dress, undress: undress, tick: tick, dance: dance, DANCES: Object.keys(DANCE), FACE: FACE, faceCanvas: faceCanvas, ITEMS: { head: Object.keys(HEAD), eye: Object.keys(EYE), body: Object.keys(BODYX), back: Object.keys(BACK), hand: Object.keys(HAND), aura: Object.keys(AURA) } };
})();
