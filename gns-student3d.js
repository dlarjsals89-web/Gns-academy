/* =====================================================================
   🧑‍🎓 GNS 학생 3D 꾸미기 · 표정 · 춤 — gns-student3d.js (v11 · 2026-12-25)
   · gns-hero3d.js 의 buildStudent 가 student-boy1·boy2·girl1·girl2.glb 를 불러오면
     이 파일의 GNS_STU3D.dress(rig, avatar) 가 3D 모델에 표정·옷 색·소품·의상을 입힌다.
   · 모델은 3D 생성 도구(TRELLIS.2-4B · TRELLIS · Stable Fast 3D)로 뽑은 텍스처 스킨 메시 1개(StuBody)
     — 얼굴·옷·머리카락·안경이 모두 모델 자체의 3D 얼굴과 2048 텍스처에 들어 있다(별도 얼굴 판 없음).
   · 표정 데칼(StuFaceOverlay): 2026-12-25 v11 — 새 모델(v3)은 얼굴이 텍스처에 정면 투영돼 있어
     데칼을 덧씌우지 않는다(FACE_OVERLAY_ON = false). 얼굴 위에 떠던 윙크·눈 패치 제거.
   · 옷 색(avatar.color): 겉옷 꼭짓점(TEXCOORD_1.x = 1 표시)만 고른 색으로 물들인다
     — 셰이더 틴트(명도 유지)로 원본 옷 주름·음영 톤을 살린다
   · 소품(avatar.acc) · 코인 상점 의상(avatar.cos, 6부위): 3D 소품을 뼈에 붙인다
   · GNS_STU3D.dance(rig, 춤id, t): 코인 상점 춤 13종 + 기본 동작을 10관절 3D 로 춘다
   ===================================================================== */
(function () {
  'use strict';
  /* 표정 데칼(StuFaceOverlay) 범위 — 모델 좌표(키 1.0 · 앞 +Z)와 1:1 */
  var FUV = { HW: 0.105, TOP: 0.852, BOT: 0.715 };
  /* 모델별 얼굴·머리·옷 정보
     cov: 원본 얼굴 텍스처의 눈·눈썹·입을 살색으로 덮는 반경 [rx, ry] (모델 단위) */
  var MODELS = {
    boy1:  { skin: '#F2C2A2', brow: '#26262F', lash: '#17171F', eye: ['#17306B', '#3C76D6', '#9DC9FF'], rim: '#0F1F45',
             eyeStyle: 'boy', mouth: 'smile', browW: 0.0042, tintMean: '#D9C3A0', glasses: true,
             cov: { eye: [0.042, 0.046], brow: [0.042, 0.014], mouth: [0.034, 0.020] } },
    boy2:  { skin: '#F2C6A6', brow: '#33241A', lash: '#1E140D', eye: ['#3A2210', '#7E4B20', '#D69C52'], rim: '#2A180C',
             eyeStyle: 'boy', mouth: 'open', browW: 0.0042, tintMean: '#7FC6B6', glasses: false,
             cov: { eye: [0.042, 0.046], brow: [0.042, 0.014], mouth: [0.036, 0.022] } },
    girl1: { skin: '#F6C8A8', brow: '#2C2838', lash: '#191824', eye: ['#2A2A7A', '#5E5ED4', '#BCBCFF'], rim: '#191950',
             eyeStyle: 'girl', mouth: 'smile', browW: 0.0034, tintMean: '#BBA5CF', glasses: false,
             cov: { eye: [0.042, 0.046], brow: [0.042, 0.014], mouth: [0.034, 0.020] } },
    girl2: { skin: '#F8C9A6', brow: '#482C18', lash: '#291A0E', eye: ['#4A2A10', '#A45E22', '#ECB464'], rim: '#2E1A08',
             eyeStyle: 'girl', mouth: 'open', browW: 0.0034, tintMean: '#EFE3C8', glasses: false,
             cov: { eye: [0.042, 0.046], brow: [0.042, 0.014], mouth: [0.036, 0.022] } }
  };
  var FACE_OVERLAY_ON = false;   /* v11(2026-12-25): 모델 v3 얼굴은 텍스처에 직접 투영 — 가짜 표정 데칼 미사용 */
  var FACE_IDS = ['sparkle', 'wink', 'happy', 'cool', 'cat', 'blush', 'star', 'focus', 'surprise', 'sulk', 'heart', 'sleepy', 'smirk', 'teary', 'wink2', 'grin'];

  function T() { return window.THREE; }
  function sm(x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }
  function hexNum(h) { h = String(h || '').replace('#', ''); if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2]; var n = parseInt(h, 16); return isFinite(n) ? n : 0x34518F; }
  function rgba(h, a) { var n = hexNum(h); return 'rgba(' + ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')'; }
  function mixHex(a, b, t) {
    var na = hexNum(a), nb = hexNum(b), r = Math.round(((na >> 16) & 255) * (1 - t) + ((nb >> 16) & 255) * t),
      g = Math.round(((na >> 8) & 255) * (1 - t) + ((nb >> 8) & 255) * t), bl = Math.round((na & 255) * (1 - t) + (nb & 255) * t);
    return 'rgb(' + r + ',' + g + ',' + bl + ')';
  }

  /* =====================================================================
     😊 표정 16종 — 512×512 캔버스에 그려 얼굴 판 텍스처로 올린다
     · 좌표는 모델 단위(x 오른쪽 · y 위쪽). 눈 한가운데 (EYE_X, EYE_Y)
     ===================================================================== */
  var EYE_X = 0.0520, EYE_Y = 0.8110, EW = 0.0330, EH = 0.0400, BROW_Y = 0.8550, MOUTH_Y = 0.7520, NOSE_Y = 0.7790;
  var FACE_TEX = {};
  function faceCanvas(id, model) {
    var M = MODELS[model] || MODELS.boy1;
    var S = 512;
    var c = document.createElement('canvas'); c.width = c.height = S;
    var x = c.getContext('2d');
    var KX = S / (2 * FUV.HW), KY = S / (FUV.TOP - FUV.BOT);
    x.setTransform(KX, 0, 0, -KY, FUV.HW * KX, FUV.TOP * KY);
    x.lineCap = 'round'; x.lineJoin = 'round';
    var SKIN = M.skin;

    /* ---------- 투명 바탕 (얇은 표정 데칼) ----------
       모델 원본 얼굴의 눈·눈썹·입 자리만 살색으로 부드럽게 덮고 그 위에 새 표정을 그린다 */
    (function () {
      var CV = M.cov || { eye: [0.032, 0.042], brow: [0.031, 0.012], mouth: [0.026, 0.017] };
      function patch(cx, cy, rx, ry) {
        x.save(); x.translate(cx, cy); x.scale(1, ry / rx);
        var g = x.createRadialGradient(0, 0, rx * 0.60, 0, 0, rx);
        g.addColorStop(0, rgba(SKIN, 1)); g.addColorStop(0.82, rgba(SKIN, 0.96)); g.addColorStop(1, rgba(SKIN, 0));
        x.fillStyle = g; x.beginPath(); x.arc(0, 0, rx, 0, 7); x.fill(); x.restore();
      }
      patch(-EYE_X, EYE_Y, CV.eye[0], CV.eye[1]); patch(EYE_X, EYE_Y, CV.eye[0], CV.eye[1]);
      patch(-(EYE_X + 0.001), BROW_Y + 0.001, CV.brow[0], CV.brow[1]); patch(EYE_X + 0.001, BROW_Y + 0.001, CV.brow[0], CV.brow[1]);
      patch(0, MOUTH_Y, CV.mouth[0], CV.mouth[1]);
    })();

    var INK = M.lash;
    function star(cx, cy, r, col, inner) {
      x.fillStyle = col; x.beginPath();
      for (var i = 0; i < 10; i++) { var a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * (inner || 0.46) : r; var px = cx + Math.cos(a) * rr, py = cy + Math.sin(a) * rr; if (i) x.lineTo(px, py); else x.moveTo(px, py); }
      x.closePath(); x.fill();
    }
    function heart(cx, cy, s, col) {
      x.fillStyle = col; x.beginPath(); x.moveTo(cx, cy - s);
      x.bezierCurveTo(cx + s * 0.35, cy - s * 0.4, cx + s * 1.25, cy + s * 0.1, cx, cy + s * 1.05);
      x.bezierCurveTo(cx - s * 1.25, cy + s * 0.1, cx - s * 0.35, cy - s * 0.4, cx, cy - s); x.fill();
    }
    function blush(alpha, lines) {
      var a = alpha == null ? 1 : alpha;
      [-1, 1].forEach(function (s) {
        var bx = s * 0.0715, by = 0.7625;
        x.save(); x.translate(bx, by); x.scale(1, 0.48);
        var g = x.createRadialGradient(0, 0, 0, 0, 0, 0.021);
        g.addColorStop(0, 'rgba(255,118,128,' + (0.34 * a) + ')'); g.addColorStop(0.55, 'rgba(255,118,128,' + (0.20 * a) + ')'); g.addColorStop(1, 'rgba(255,118,128,0)');
        x.fillStyle = g; x.beginPath(); x.arc(0, 0, 0.021, 0, 7); x.fill(); x.restore();
        if (lines) { x.strokeStyle = 'rgba(220,96,104,' + (0.5 * a) + ')'; x.lineWidth = 0.0016; for (var i = -1; i <= 1; i++) { x.beginPath(); x.moveTo(bx + i * 0.0075 + 0.002, by - 0.006); x.lineTo(bx + i * 0.0075 - 0.002, by + 0.006); x.stroke(); } }
      });
    }
    function nose() { /* 모델 원본 3D 코를 그대로 둔다 (데칼은 눈·입만) */ }

    /* ---------- 눈 하나 ---------- */
    /* o: { mode:'open'|'happy'|'down', lid:0..1, iris:'normal'|'star'|'heart', wide:bool, lookX, lookY, tear:bool } */
    function eye(sgn, o) {
      o = o || {};
      var cx = sgn * EYE_X, cy = EYE_Y;
      var tilt = sgn * 0.055;
      var mode = o.mode || 'open';
      if (mode === 'happy' || mode === 'down') {
        var up = mode === 'happy';
        x.save(); x.translate(cx, cy + (up ? -0.002 : 0.003)); x.rotate(tilt);
        x.strokeStyle = INK; x.lineWidth = up ? 0.0056 : 0.0046; x.beginPath();
        if (up) { x.moveTo(-EW * 0.95, -EH * 0.05); x.quadraticCurveTo(0, EH * 0.78, EW * 0.98, -EH * 0.12); }
        else { x.moveTo(-EW * 0.95, EH * 0.18); x.quadraticCurveTo(0, -EH * 0.42, EW * 0.98, EH * 0.12); }
        x.stroke();
        if (up && M.eyeStyle === 'girl') { x.lineWidth = 0.0028; x.beginPath(); x.moveTo(sgn * EW * 0.86, -EH * 0.02); x.lineTo(sgn * (EW + 0.0065), 0.0042 + (sgn > 0 ? 0.001 : 0.0015)); x.stroke(); }
        x.restore(); return;
      }
      var wide = !!o.wide;
      var rx = EW * (wide ? 1.06 : 1), ry = EH * (wide ? 1.04 : 1);
      x.save(); x.translate(cx, cy); x.rotate(tilt);
      /* 눈 흰자 */
      x.save();
      x.beginPath(); x.ellipse(0, 0, rx, ry, 0, 0, 7); x.clip();
      var gs = x.createLinearGradient(0, ry, 0, -ry);
      gs.addColorStop(0, '#DAD2CC'); gs.addColorStop(0.32, '#F7F3EE'); gs.addColorStop(1, '#FFFFFF');
      x.fillStyle = gs; x.fillRect(-rx - 0.01, -ry - 0.01, 2 * rx + 0.02, 2 * ry + 0.02);
      /* 홍채 */
      var irx = rx * (wide ? 0.62 : 0.82), iry = ry * (wide ? 0.62 : 0.90);
      var ix = (o.lookX || 0) * rx * 0.25, iy = (o.lookY || 0) * ry * 0.22 + 0.0008;
      if (o.iris === 'star') {
        star(ix, iy, iry * 1.02, '#FFD24A', 0.5); star(ix, iy, iry * 0.62, '#FFF2A8', 0.5);
      } else if (o.iris === 'heart') {
        heart(ix, iy + 0.002, iry * 0.86, '#FF4F8B'); heart(ix - 0.002, iy - 0.001, iry * 0.34, 'rgba(255,255,255,.75)');
      } else {
        var gi = x.createLinearGradient(0, iy - iry, 0, iy + iry);
        gi.addColorStop(0, M.eye[0]); gi.addColorStop(0.42, M.eye[1]); gi.addColorStop(1, M.eye[2]);
        x.fillStyle = gi; x.beginPath(); x.ellipse(ix, iy, irx, iry, 0, 0, 7); x.fill();
        /* 아래쪽 둥근 빛 (홍채 반사) */
        x.save(); x.beginPath(); x.ellipse(ix, iy, irx, iry, 0, 0, 7); x.clip();
        var gl = x.createRadialGradient(ix, iy + iry * 0.55, 0, ix, iy + iry * 0.55, irx * 0.95);
        gl.addColorStop(0, rgba(mixHex(M.eye[2], '#FFFFFF', 0.45), 0.75)); gl.addColorStop(1, rgba(M.eye[2], 0));
        x.fillStyle = gl; x.beginPath(); x.ellipse(ix, iy + iry * 0.45, irx * 0.85, iry * 0.55, 0, 0, 7); x.fill();
        x.restore();
        /* 테두리 */
        x.strokeStyle = M.rim; x.lineWidth = 0.0024; x.beginPath(); x.ellipse(ix, iy, irx - 0.0004, iry - 0.0004, 0, 0, 7); x.stroke();
        /* 동공 */
        x.fillStyle = 'rgba(18,12,10,.9)'; x.beginPath(); x.ellipse(ix, iy - iry * 0.02, irx * 0.43, iry * 0.46, 0, 0, 7); x.fill();
        /* 반짝이 — 큰 것 하나(위쪽 왼쪽)와 작은 것 하나(아래 오른쪽) */
        x.fillStyle = '#FFFFFF'; x.beginPath(); x.ellipse(ix - irx * 0.38, iy - iry * 0.42, irx * 0.42, iry * 0.36, -0.35, 0, 7); x.fill();
        x.fillStyle = 'rgba(255,255,255,.92)'; x.beginPath(); x.arc(ix + irx * 0.42, iy + iry * 0.36, irx * 0.19, 0, 7); x.fill();
        x.fillStyle = 'rgba(255,255,255,.6)'; x.beginPath(); x.arc(ix - irx * 0.05, iy + iry * 0.58, irx * 0.11, 0, 7); x.fill();
      }
      /* 윗눈꺼풀 그늘 */
      var sh = x.createLinearGradient(0, ry + 0.001, 0, ry - 0.010);
      sh.addColorStop(0, 'rgba(60,36,34,.34)'); sh.addColorStop(1, 'rgba(60,36,34,0)');
      x.fillStyle = sh; x.fillRect(-rx - 0.005, ry - 0.011, 2 * rx + 0.01, 0.012);
      /* 눈꺼풀이 내려오면(졸림·쿨·집중) 윗부분을 살색으로 덮는다 */
      var lid = o.lid || 0;
      if (lid > 0) {
        var cut = -ry + 2 * ry * (1 - lid * 0.62);
        x.fillStyle = SKIN; x.fillRect(-rx - 0.01, cut, 2 * rx + 0.02, ry - cut + 0.01);
        x.strokeStyle = INK; x.lineWidth = 0.0046; x.beginPath(); x.moveTo(-rx * 0.98, cut); x.quadraticCurveTo(0, cut - 0.0028, rx * 0.98, cut - 0.0005); x.stroke();
      }
      if (o.tear) {
        x.fillStyle = 'rgba(140,200,255,.9)'; x.beginPath(); x.moveTo(irx * 0.2, -iry * 0.92); x.quadraticCurveTo(irx * 0.52, -iry * 0.4, irx * 0.2, -iry * 0.18 - 0.002); x.quadraticCurveTo(irx * -0.1, -iry * 0.4, irx * 0.2, -iry * 0.92); x.fill();
        x.fillStyle = 'rgba(255,255,255,.85)'; x.beginPath(); x.arc(irx * 0.17, -iry * 0.52, 0.0016, 0, 7); x.fill();
      }
      x.restore();   /* clip 해제 */
      /* 위 속눈썹 — 두껍고 또렷하게 */
      if (!lid) {
        x.strokeStyle = INK; x.lineWidth = M.eyeStyle === 'girl' ? 0.0070 : 0.0064;
        x.beginPath(); x.ellipse(0, 0.0008, rx + 0.0006, ry + 0.0006, 0, Math.PI * 1.08, Math.PI * 1.93); x.stroke();
        /* 바깥쪽 끝 점점 가늘게 */
        x.beginPath(); x.moveTo(Math.cos(Math.PI * 1.93) * (rx + 0.0008), Math.sin(Math.PI * 1.93) * (ry + 0.0008));
        x.lineTo(sgn * (rx + (M.eyeStyle === 'girl' ? 0.0085 : 0.0058)), ry * 0.60 + 0.0030); x.lineWidth = 0.0034; x.stroke();
      } else {
        x.strokeStyle = INK; x.lineWidth = 0.0050; x.beginPath(); x.ellipse(0, 0.0008, rx + 0.0006, ry + 0.0006, 0, Math.PI * 1.1, Math.PI * 1.9); x.stroke();
      }
      /* 아래 속눈썹(옅게) */
      x.strokeStyle = 'rgba(70,46,38,.42)'; x.lineWidth = 0.0014;
      x.beginPath(); x.ellipse(0, 0, rx - 0.0004, ry - 0.0002, 0, Math.PI * 0.12, Math.PI * 0.52); x.stroke();
      if (M.eyeStyle === 'girl') { x.lineWidth = 0.0018; x.beginPath(); x.moveTo(rx * 0.86, -ry * 0.52); x.lineTo(rx + 0.0046, -ry * 0.60); x.moveTo(rx * 0.93, -ry * 0.34); x.lineTo(rx + 0.0056, -ry * 0.36); x.stroke(); }
      /* 쌍꺼풀 선 */
      x.strokeStyle = 'rgba(130,76,60,.42)'; x.lineWidth = 0.0016;
      x.beginPath(); x.ellipse(0, 0.0012, rx * 0.96, ry * 1.0 + 0.0075, 0, Math.PI * 1.22, Math.PI * 1.78); x.stroke();
      x.restore();
    }
    /* ---------- 눈썹 ---------- */
    function brows(opt) {
      opt = opt || {};
      var lift = opt.lift || 0, tilt = opt.tilt || 0, asym = opt.asym || 0;
      [-1, 1].forEach(function (s) {
        var cx = s * (EYE_X + 0.001), by = BROW_Y + lift + (asym && s > 0 ? asym : 0);
        var inner = by + tilt * -0.004, outer = by - tilt * 0.004 + 0.0005;
        x.strokeStyle = M.brow; x.lineWidth = M.browW; x.lineCap = 'round';
        x.beginPath(); x.moveTo(cx - s * 0.0165, inner + (s > 0 ? 0 : 0)); x.quadraticCurveTo(cx - s * 0.002, by + 0.0060, cx + s * 0.0170, outer); x.stroke();
      });
    }
    /* ---------- 입 ---------- */
    function mouth(kind) {
      var cx = 0, cy = MOUTH_Y, w = 0.0172;
      x.lineCap = 'round'; x.lineJoin = 'round';
      var LINE = 'rgba(124,58,48,.95)';
      if (kind === 'open' || kind === 'grin') {
        var ww = kind === 'grin' ? 0.0195 : w;
        var top = cy + 0.0040, bot = cy - (kind === 'grin' ? 0.0155 : 0.0125);
        x.beginPath(); x.moveTo(cx - ww, top); x.quadraticCurveTo(cx, top - 0.0012, cx + ww, top);
        x.quadraticCurveTo(cx + ww * 0.72, bot, cx, bot); x.quadraticCurveTo(cx - ww * 0.72, bot, cx - ww, top); x.closePath();
        x.fillStyle = '#6E2A2A'; x.fill();
        x.save(); x.clip();
        x.fillStyle = '#E87B84'; x.beginPath(); x.ellipse(cx, bot + 0.0018, ww * 0.56, 0.0052, 0, 0, 7); x.fill();
        x.fillStyle = '#FFF9F2'; x.fillRect(cx - ww, top - 0.0005, ww * 2, 0.0030);
        x.restore();
        x.strokeStyle = LINE; x.lineWidth = 0.0016; x.stroke();
      } else if (kind === 'smile') {
        x.strokeStyle = LINE; x.lineWidth = 0.0024;
        x.beginPath(); x.moveTo(cx - 0.0125, cy + 0.0012); x.quadraticCurveTo(cx, cy - 0.0048, cx + 0.0125, cy + 0.0012); x.stroke();
        x.lineWidth = 0.0018; x.beginPath(); x.moveTo(cx - 0.0125, cy + 0.0012); x.lineTo(cx - 0.0142, cy + 0.0035); x.moveTo(cx + 0.0125, cy + 0.0012); x.lineTo(cx + 0.0142, cy + 0.0035); x.stroke();
      } else if (kind === 'small') {
        x.strokeStyle = LINE; x.lineWidth = 0.0022;
        x.beginPath(); x.moveTo(cx - 0.0055, cy); x.quadraticCurveTo(cx, cy - 0.0022, cx + 0.0055, cy); x.stroke();
      } else if (kind === 'o') {
        x.fillStyle = '#7A3230'; x.beginPath(); x.ellipse(cx, cy - 0.002, 0.0058, 0.0072, 0, 0, 7); x.fill();
        x.strokeStyle = LINE; x.lineWidth = 0.0016; x.stroke();
      } else if (kind === 'frown') {
        x.strokeStyle = LINE; x.lineWidth = 0.0022;
        x.beginPath(); x.moveTo(cx - 0.0105, cy - 0.0035); x.quadraticCurveTo(cx, cy + 0.0015, cx + 0.0105, cy - 0.0035); x.stroke();
      } else if (kind === 'cat') {
        x.strokeStyle = LINE; x.lineWidth = 0.0022;
        x.beginPath(); x.moveTo(cx - 0.0125, cy + 0.0005); x.quadraticCurveTo(cx - 0.006, cy - 0.0050, cx, cy - 0.0005); x.quadraticCurveTo(cx + 0.006, cy - 0.0050, cx + 0.0125, cy + 0.0005); x.stroke();
      } else if (kind === 'smirk') {
        x.strokeStyle = LINE; x.lineWidth = 0.0024;
        x.beginPath(); x.moveTo(cx - 0.0095, cy - 0.0015); x.quadraticCurveTo(cx + 0.004, cy - 0.0015, cx + 0.0135, cy + 0.0050); x.stroke();
        x.beginPath(); x.moveTo(cx + 0.0135, cy + 0.0050); x.lineTo(cx + 0.0118, cy + 0.0024); x.stroke();
      } else if (kind === 'tongue') {
        x.strokeStyle = LINE; x.lineWidth = 0.0024;
        x.beginPath(); x.moveTo(cx - 0.0125, cy + 0.0012); x.quadraticCurveTo(cx, cy - 0.0048, cx + 0.0125, cy + 0.0012); x.stroke();
        x.fillStyle = '#E8737C'; x.beginPath(); x.ellipse(cx + 0.003, cy - 0.0078, 0.0058, 0.0068, 0.1, 0, 7); x.fill();
        x.strokeStyle = LINE; x.lineWidth = 0.0014; x.stroke();
      }
    }
    /* 깜빡임(윙크)에는 눈 두 개 중 하나를 감는다 */

    /* ---------- 표정별 조합 ---------- */
    switch (id) {
      case 'wink': eye(-1); eye(1, { mode: 'happy' }); brows(); mouth(M.mouth); blush(1); break;
      case 'happy': eye(-1, { mode: 'happy' }); eye(1, { mode: 'happy' }); brows({ lift: 0.002 }); mouth('open'); blush(1.15); break;
      case 'cool': brows({ lift: -0.0005, tilt: 0.6 }); eye(-1, { lid: 0.62, lookX: 0.2 }); eye(1, { lid: 0.62, lookX: 0.2 }); mouth('smirk'); nose(); blush(0.25); break;
      case 'cat': eye(-1); eye(1); brows(); nose(); mouth('cat'); blush(1);
        x.strokeStyle = 'rgba(120,76,58,.42)'; x.lineWidth = 0.0016;
        [-1, 1].forEach(function (s) { var bx = s * 0.052, by = 0.758; x.beginPath(); x.moveTo(bx, by); x.lineTo(bx + s * 0.016, by + 0.004); x.moveTo(bx, by - 0.006); x.lineTo(bx + s * 0.016, by - 0.007); x.stroke(); });
        break;
      case 'blush': brows({ tilt: -0.4 }); eye(-1); eye(1); nose(); mouth('small'); blush(1.9, true); break;
      case 'star': eye(-1, { iris: 'star' }); eye(1, { iris: 'star' }); brows({ lift: 0.002 }); nose(); mouth('open'); blush(1); break;
      case 'focus': brows({ lift: -0.0022, tilt: -1.3 }); eye(-1, { lid: 0.3 }); eye(1, { lid: 0.3 }); nose(); mouth('small'); break;
      case 'surprise': brows({ lift: 0.0042 }); eye(-1, { wide: true }); eye(1, { wide: true }); nose(); mouth('o'); blush(0.7); break;
      case 'sulk': brows({ lift: -0.001, tilt: 1.5 }); eye(-1, { lid: 0.18 }); eye(1, { lid: 0.18 }); nose(); mouth('frown'); break;
      case 'heart': eye(-1, { iris: 'heart' }); eye(1, { iris: 'heart' }); brows({ lift: 0.002 }); mouth('open'); blush(1.4); break;
      case 'sleepy': eye(-1, { mode: 'down' }); eye(1, { mode: 'down' }); brows({ lift: -0.0015 }); mouth('small'); blush(0.7);
        x.fillStyle = 'rgba(110,150,225,.92)'; x.font = '700 0.020px sans-serif';
        var zz = [[0.070, 0.858, 0.017], [0.084, 0.882, 0.012], [0.094, 0.900, 0.0085]];
        zz.forEach(function (q) { var zx = q[0], zy = q[1], zs = q[2]; x.lineWidth = zs * 0.22; x.strokeStyle = 'rgba(110,150,225,.92)'; x.beginPath(); x.moveTo(zx - zs * 0.5, zy + zs * 0.5); x.lineTo(zx + zs * 0.5, zy + zs * 0.5); x.lineTo(zx - zs * 0.5, zy - zs * 0.5); x.lineTo(zx + zs * 0.5, zy - zs * 0.5); x.stroke(); });
        break;
      case 'smirk': brows({ asym: 0.0042, tilt: -0.6, lift: -0.0005 }); eye(-1, { lid: 0.38 }); eye(1); nose(); mouth('smirk'); blush(0.45); break;
      case 'teary': brows({ lift: -0.0005, tilt: 1.6 }); eye(-1, { tear: true }); eye(1, { tear: true }); nose(); mouth('frown'); blush(0.9); break;
      case 'wink2': eye(-1, { mode: 'happy' }); eye(1); brows(); nose(); mouth('tongue'); blush(1.1); break;
      case 'grin': eye(-1, { mode: 'happy' }); eye(1, { mode: 'happy' }); brows({ lift: 0.003 }); mouth('grin'); blush(1.15); break;
      default:   /* sparkle */
        eye(-1); eye(1); brows({ lift: 0.0012 }); nose(); mouth(M.mouth); blush(1);
        x.fillStyle = 'rgba(255,255,255,.9)';
        star(-EYE_X - 0.0165, EYE_Y + 0.0225, 0.0048, 'rgba(255,255,255,.95)', 0.36);
        star(EYE_X + 0.019, EYE_Y + 0.0185, 0.0034, 'rgba(255,255,255,.9)', 0.36);
        break;
    }
    return c;
  }
  function faceTex(id, model) {
    id = (FACE_IDS.indexOf(id) >= 0) ? id : 'sparkle';
    var k = model + '|' + id;
    if (FACE_TEX[k]) return FACE_TEX[k];
    var t = new (T().CanvasTexture)(faceCanvas(id, model));
    t.anisotropy = 4; t.minFilter = T().LinearFilter; t.magFilter = T().LinearFilter; t.generateMipmaps = false;
    t.flipY = true;   /* 캔버스 위 = 모델 위 (PlaneGeometry uv 와 그대로 맞춘다) */
    t.userData = { stuShared: 1 };
    FACE_TEX[k] = t;
    MODELS[model]._faceTex = MODELS[model]._faceTex || {};
    MODELS[model]._faceTex[id] = t;
    return t;
  }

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


  function attach(rig, bone, obj, posM) {
    var b = rig.glbRawBones && rig.glbRawBones[bone], a = rig.stu.a;
    if (!b) return;
    var bp = a.bone[bone];
    obj.position.set(posM.x - bp.x, posM.y - bp.y, posM.z - bp.z);
    b.add(obj); rig.stu.parts.push(obj);
  }
  function V(x, y, z) { return new (T().Vector3)(x, y, z); }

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
    hood: function () { var sh = M(geo('hoodShell', function () { return new (T().SphereGeometry)(1.12, 18, 12, Math.PI * 0.62, Math.PI * 1.76, 0, Math.PI * 0.62); }), sideMat('#26355A'), [0, -0.02, -0.10], [-0.15, 0, 0], [1.18, 1.08, 1.26]); var rim = M(G.tor(1.02, 0.065, 6, 26, Math.PI * 1.15), glowMat('#38E4FF', 0.95), [0, 0.04, 0.36], [0.20, 0, -Math.PI * 0.075]); return grp(sh, rim); },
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
     📐 앵커 — 새 로우폴리 모델에서 머리·몸통·손·등 위치를 정점에서 잰다
     ===================================================================== */
  var ANCH = {};
  var FACE_ANCHOR = { c: [0, 0.810, -0.012], r: 0.128 };
  function anchors(rig) {
    var THREE = T(), key = rig.model, model = rig.modelObj;
    var s = rig.stu, mesh = s.bodyMesh;
    if (!mesh) return null;
    if (ANCH[key]) { var o = Object.create(ANCH[key]); o.mesh = mesh; o.bone = ANCH[key].bone; return o; }
    model.updateMatrixWorld(true);
    var bonePos = {};
    var bones = mesh.skeleton ? mesh.skeleton.bones : [];
    bones.forEach(function (b) { var v = new THREE.Vector3().setFromMatrixPosition(b.matrixWorld); model.worldToLocal(v); bonePos[b.name] = v; });
    if (rig.glbRawBones) Object.keys(rig.glbRawBones).forEach(function (n) { if (!bonePos[n]) { var v = new THREE.Vector3().setFromMatrixPosition(rig.glbRawBones[n].matrixWorld); model.worldToLocal(v); bonePos[n] = v; } });
    var g = mesh.geometry, P = g.attributes.position, SI = g.attributes.skinIndex, SW = g.attributes.skinWeight;
    var names = bones.length ? bones.map(function (b) { return b.name; }) : ORDER_NAMES;
    var n = P.count, headY = bonePos.head ? bonePos.head.y : 0.70, hipY = bonePos.body ? bonePos.body.y : 0.43;
    var hb = { x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9, z0: 1e9, z1: -1e9 }, chestZ = -1e9, backZ = 1e9, minY = 1e9;
    var hands = { elbowL: [], elbowR: [] };
    for (var i = 0; i < n; i++) {
      var x = P.getX(i), y = P.getY(i), z = P.getZ(i);
      if (y < minY) minY = y;
      if (y > headY + 0.02) { if (x < hb.x0) hb.x0 = x; if (x > hb.x1) hb.x1 = x; if (y < hb.y0) hb.y0 = y; if (y > hb.y1) hb.y1 = y; if (z < hb.z0) hb.z0 = z; if (z > hb.z1) hb.z1 = z; }
      if (y > hipY + 0.05 && y < headY - 0.02 && Math.abs(x) < 0.06) { if (z > chestZ) chestZ = z; if (z < backZ) backZ = z; }
      var bi = 0, bw = -1;
      for (var q = 0; q < 4; q++) { var w = SW.getComponent ? SW.getComponent(i, q) : SW.array[i * 4 + q]; if (w > bw) { bw = w; bi = SI.getComponent ? SI.getComponent(i, q) : SI.array[i * 4 + q]; } }
      var nm = names[bi];
      if (nm === 'elbowL' || nm === 'elbowR') hands[nm].push([x, y, z]);
    }
    function handPos(list, fb) {
      if (!list.length) return V(fb[0], fb[1], fb[2]);
      list.sort(function (a, b) { return a[1] - b[1]; });
      var k = Math.max(1, Math.floor(list.length * 0.08)), sx = 0, sy = 0, sz = 0;
      for (var j = 0; j < k; j++) { sx += list[j][0]; sy += list[j][1]; sz += list[j][2]; }
      return V(sx / k, sy / k + 0.03, sz / k);
    }
    var a = {
      bone: bonePos,
      head: { c: V((hb.x0 + hb.x1) / 2, (hb.y0 + hb.y1) / 2, (hb.z0 + hb.z1) / 2), rx: (hb.x1 - hb.x0) / 2, ry: (hb.y1 - hb.y0) / 2, rz: (hb.z1 - hb.z0) / 2, top: hb.y1, y0: hb.y0 },
      face: { c: V(FACE_ANCHOR.c[0], FACE_ANCHOR.c[1], FACE_ANCHOR.c[2]), r: FACE_ANCHOR.r, skin: (MODELS[key] || MODELS.boy1).skin },
      chestZ: chestZ, backZ: backZ, hipY: hipY, neckY: headY, footY: minY,
      shoulderW: bonePos.armR && bonePos.armL ? (bonePos.armR.x - bonePos.armL.x) : 0.24,
      handL: handPos(hands.elbowL, [-0.25, 0.43, 0.02]), handR: handPos(hands.elbowR, [0.25, 0.43, 0.02]),
      mesh: mesh, names: names
    };
    a.headR = 0.118;
    var shY = a.neckY - (a.neckY - a.hipY) * 0.24, bz = 1e9;
    for (var j = 0; j < n; j++) { var yy = P.getY(j); if (Math.abs(yy - shY) < 0.03 && Math.abs(P.getX(j)) < 0.05 && P.getZ(j) < bz) bz = P.getZ(j); }
    a.backPt = V(0, shY, bz < 1e8 ? bz : a.backZ);
    a.kneeY = bonePos.kneeL ? bonePos.kneeL.y : 0.215;
    /* 팔이 쉴 때의 벌어진 각 — 춤은 '팔을 곧게 내린 자세' 기준 */
    var bL = a.bone.armL, bR = a.bone.armR;
    a.restL = bL ? Math.atan2(Math.abs(a.handL.x - bL.x), Math.max(0.01, bL.y - a.handL.y)) : 0;
    a.restR = bR ? Math.atan2(Math.abs(a.handR.x - bR.x), Math.max(0.01, bR.y - a.handR.y)) : 0;
    ANCH[key] = a;
    var o3 = Object.create(a); o3.mesh = mesh; return o3;
  }
  var ORDER_NAMES = ['body', 'head', 'armL', 'elbowL', 'armR', 'elbowR', 'legL', 'kneeL', 'legR', 'kneeR'];

  /* =====================================================================
     🎨 옷 색 — 겉옷 꼭짓점(TEXCOORD_1.x = 1)만 고른 색으로 물들인다
     ===================================================================== */
  var DEF_COLOR = '#34518F';
  function luma(r, g, b) { return 0.3 * r + 0.59 * g + 0.11 * b; }
  function tint(rig, hex) {
    var s = rig.stu, mesh = s.bodyMesh; if (!mesh) return;
    var g = mesh.geometry, C = g.attributes.color, UV2 = g.attributes.uv2;
    if (mesh.material && mesh.material.userData && mesh.material.userData.tintU) {
      var U = mesh.material.userData.tintU;
      if (hex) { U.uTintCol.value.set(hexNum(hex)); U.uTintAmt.value = 1; } else { U.uTintAmt.value = 0; }
      return;
    }
    if (!C) return;
    if (!s.origColor) { s.origColor = C.array.slice(0); s.origIC = C.itemSize || 3; }
    var O = s.origColor, A = C.array, ic = s.origIC, n = C.count || (O.length / ic);
    for (var i = 0; i < O.length; i++) A[i] = O[i];
    if (hex && UV2) {
      var tn = hexNum(hex), tr = ((tn >> 16) & 255) / 255, tg = ((tn >> 8) & 255) / 255, tb = (tn & 255) / 255;
      var mm = MODELS[rig.model] || MODELS.boy1, mn = hexNum(mm.tintMean);
      var meanL = luma(((mn >> 16) & 255) / 255, ((mn >> 8) & 255) / 255, (mn & 255) / 255) || 0.6;
      for (var v = 0; v < n; v++) {
        if ((UV2.getComponent ? UV2.getComponent(v, 0) : UV2.array[v * UV2.itemSize]) < 0.5) continue;
        var r = O[v * ic] / (O instanceof Uint8Array ? 255 : (O instanceof Uint16Array ? 65535 : 1));
        var gg = O[v * ic + (ic >= 3 ? 1 : 0)] / (O instanceof Uint8Array ? 255 : (O instanceof Uint16Array ? 65535 : 1));
        var b = O[v * ic + (ic >= 3 ? 2 : 0)] / (O instanceof Uint8Array ? 255 : (O instanceof Uint16Array ? 65535 : 1));
        if (O instanceof Uint8Array || O instanceof Uint16Array) { A[v * ic] = tr * 255 * 1; }
        var k = Math.max(0.55, Math.min(1.25, luma(r, gg, b) / meanL));
        A[v * ic] = Math.min(1, tr * k); if (ic >= 3) { A[v * ic + 1] = Math.min(1, tg * k); A[v * ic + 2] = Math.min(1, tb * k); }
      }
    }
    C.needsUpdate = true;
  }

  /* =====================================================================
     👕 입히기 — 표정 · 옷 색 · 소품 · 코인 상점 의상
     ===================================================================== */
  function undress(rig) {
    var s = rig.stu; if (!s) return;
    (s.parts || []).forEach(function (o) { if (o.parent) o.parent.remove(o); o.traverse(function (q) { if (q.material && !q.material.userData.stuShared) { if (q.material.map && !(q.material.map.userData && q.material.map.userData.stuShared)) q.material.map.dispose(); q.material.dispose(); } }); });
    s.parts = []; s.tick = [];
  }
  /* =====================================================================
     🎨 텍스처 모델(v8) 지원 — 메시 찾기 · 겉옷 셰이더 틴트 · 피부색 샘플 · 표정 데칼
     ===================================================================== */
  function findMeshes(rig) {
    var s = rig.stu, out = { bodyMesh: null, faceMesh: null, extraMesh: null, texMesh: null, skinMesh: null };
    rig.modelObj.traverse(function (o) {
      if (!o.isMesh && !o.isSkinnedMesh) return;
      var g = o.geometry;
      if (o.name === 'StuFaceOverlay') return;
      if (o.material && o.material.name === 'StuFace') { out.faceMesh = o; return; }
      if (o.material && o.material.name === 'StuSkin') { out.skinMesh = o; return; }   /* v4: 전용 1024 얼굴 프리미티브 */
      if (g.attributes.color && o.name && o.name.indexOf('Extra') >= 0) { out.extraMesh = o; return; }
      if (g.attributes.uv2) { if (!out.texMesh) { out.texMesh = o; out.bodyMesh = o; } return; }
      if (g.attributes.color) { if (!out.bodyMesh) out.bodyMesh = o; else if (!out.extraMesh) out.extraMesh = o; }
    });
    if (!out.bodyMesh) rig.modelObj.traverse(function (o) { if ((o.isMesh || o.isSkinnedMesh) && o.name !== 'StuFaceOverlay' && o.geometry && o.material && o.material.map && !out.bodyMesh) out.bodyMesh = o; });
    return out;
  }
  /* 겉옷 틴트 — TEXCOORD_1.x(uv2.x) 마스크 자리에만, 명도를 살려 고른 색으로 물들인다 */
  function ensureTintMat(m) {
    if (!m || m.userData.tintU) return;
    var THREE = T();
    var U = { uTintCol: { value: new THREE.Color(0x34518F) }, uTintAmt: { value: 0 } };
    m.userData.tintU = U;
    m.onBeforeCompile = function (sh) {
      sh.uniforms.uTintCol = U.uTintCol; sh.uniforms.uTintAmt = U.uTintAmt;
      sh.vertexShader = 'attribute vec2 uv2;\nvarying float vTintMask;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n  vTintMask = uv2.x;');
      sh.fragmentShader = 'varying float vTintMask;\nuniform vec3 uTintCol;\nuniform float uTintAmt;\n' + sh.fragmentShader.replace('#include <map_fragment>',
        '#include <map_fragment>\n  if (uTintAmt > 0.001) { float mk = smoothstep(0.35, 0.65, vTintMask) * uTintAmt; float lum = dot(diffuseColor.rgb, vec3(0.299, 0.587, 0.114)); vec3 tc = uTintCol * (0.34 + 0.96 * lum); diffuseColor.rgb = mix(diffuseColor.rgb, tc, mk); }');
    };
    m.customProgramCacheKey = function () { return 'gnsStuTint'; };
    m.needsUpdate = true;
  }
  /* 모델 텍스처에서 얼굴 피부색을 한 번만 샘플 (데칼 가리기 색을 원본과 맞춘다) */
  function sampleSkin(rig) {
    var s = rig.stu, M = MODELS[rig.model]; if (!M || M._skinSampled) return;
    var mesh = s.bodyMesh; if (!mesh || !mesh.material || !mesh.material.map) return;
    var g = mesh.geometry, P = g.attributes.position, UV = g.attributes.uv;
    if (!P || !UV) return;
    try {
      var img = mesh.material.map.image; if (!img) return;
      var cv = document.createElement('canvas'); cv.width = cv.height = 256;
      var cx = cv.getContext('2d'); cx.drawImage(img, 0, 0, 256, 256);
      var data = cx.getImageData(0, 0, 256, 256).data;
      var rs = [], gs = [], bs = [];
      for (var i = 0; i < P.count; i += 2) {
        var x = P.getX(i), y = P.getY(i), z = P.getZ(i), ax = Math.abs(x);
        if (ax < 0.05 || ax > 0.09 || y < 0.758 || y > 0.795 || z < 0.02) continue;
        var u = UV.getX(i) % 1, v = UV.getY(i) % 1; if (u < 0) u += 1; if (v < 0) v += 1;
        var px = Math.max(1, Math.min(254, Math.round(u * 255))), py = Math.max(1, Math.min(254, Math.round(v * 255)));
        var k = (py * 256 + px) * 4, r = data[k], gg = data[k + 1], b = data[k + 2];
        if (!(r > 150 && r > b * 1.15)) continue;   /* 그림자·눈·입·머리카락 제외 */
        rs.push(r); gs.push(gg); bs.push(b);
      }
      if (rs.length < 8) return;
      rs.sort(function (a, b) { return a - b; }); gs.sort(function (a, b) { return a - b; }); bs.sort(function (a, b) { return a - b; });
      var mid = rs.length >> 1;
      var h = function (q) { var t = Math.round(q).toString(16); return t.length < 2 ? '0' + t : t; };
      M.skin = '#' + (h(rs[mid]) + h(gs[mid]) + h(bs[mid])).toUpperCase();
    } catch (e) { }
    M._skinSampled = 1;
  }
  /* 얼굴 앞에 붙일 얇은 표정 데칼 지오메트리 — 몸 메시 앞면 표면 z 를 격자로 샘플해 곡면을 따라간다 */
  var FACE_GEO = {};
  function faceOverlayGeo(model, bodyGeo) {
    if (FACE_GEO[model]) return FACE_GEO[model];
    var THREE = T(), NX = 7, NY = 6;
    var x0 = -FUV.HW, x1 = FUV.HW, y0 = FUV.BOT, y1 = FUV.TOP;
    var P = bodyGeo.attributes.position, n = P.count;
    var pa = P.array, stride = P.itemSize || 3;
    var g = new THREE.PlaneGeometry(x1 - x0, y1 - y0, NX, NY);
    var pos = g.attributes.position, uv = g.attributes.uv;
    var ym = (y0 + y1) / 2, xm = (x0 + x1) / 2;
    var r2 = 0.012 * 0.012;
    for (var i = 0; i < pos.count; i++) {
      var lx = pos.getX(i), ly = pos.getY(i);
      var wx = xm + lx, wy = ym + ly;
      var bestZ = -1e9, bestD = 1e9;
      for (var j = 0; j < n; j++) {
        var vx = pa[j * stride], vy = pa[j * stride + 1];
        var dx = vx - wx, dy = vy - wy; var d2 = dx * dx + dy * dy;
        if (d2 < r2 && pa[j * stride + 2] > bestZ) bestZ = pa[j * stride + 2];
        if (d2 < bestD) { bestD = d2; }
      }
      var z = bestZ > -1e8 ? bestZ : 0.11;
      pos.setX(i, wx); pos.setY(i, wy); pos.setZ(i, z + 0.0045);
      uv.setXY(i, (wx - x0) / (x1 - x0), (wy - y0) / (y1 - y0));
    }
    pos.needsUpdate = true; uv.needsUpdate = true;
    g.computeVertexNormals();
    g.userData = g.userData || {}; g.userData.stuShared = 1;
    return (FACE_GEO[model] = g);
  }
  function buildFaceOverlay(rig, s) {
    var THREE = T(), model = rig.model, mesh = s.bodyMesh;
    if (!mesh || !rig.glbRawBones || !rig.glbRawBones.head) return;
    var geo = faceOverlayGeo(model, mesh.geometry);
    var mat = new THREE.MeshStandardMaterial({ map: faceTex('sparkle', model), transparent: true, alphaTest: 0.03, roughness: 0.95, metalness: 0.0, side: THREE.DoubleSide, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
    mat.userData = { stuShared: 1 };
    var o = new THREE.Mesh(geo, mat);
    o.name = 'StuFaceOverlay'; o.renderOrder = 3; o.frustumCulled = false; o.visible = false;
    var bp = s.a.bone.head;
    o.position.set(-bp.x, -bp.y, -bp.z);
    rig.glbRawBones.head.add(o);
    s.faceOverlay = o; s.faceMat = mat;
  }
  function setFace(rig, id) {
    var s = rig.stu; if (!s || !s.faceMat) return;
    id = (FACE_IDS.indexOf(id) >= 0) ? id : 'sparkle';
    if (s.curFace === id) return;
    s.curFace = id;
    s.faceMat.map = faceTex(id, rig.model);
    s.faceMat.color.setRGB(1, 1, 1);
    s.faceMat.needsUpdate = true;
    if (s.faceOverlay) s.faceOverlay.visible = (id !== 'sparkle') && !rig.stuGold;   /* 황금 동상에는 색 있는 눈을 덧그리지 않는다 */
  }
  function fxInit(rig) {
    var THREE = T(), s = rig.stu; if (s.fx) return;
    var g = new THREE.Group(); g.visible = false;
    var ringM = new THREE.MeshBasicMaterial({ color: 0xFFE29A, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    var ring = new THREE.Mesh(new THREE.RingGeometry(0.62, 0.78, 40), ringM); ring.rotation.x = -Math.PI / 2; ring.position.y = 0.02; g.add(ring);
    var sp = [], sm = new THREE.MeshBasicMaterial({ color: 0xFFE9A8, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false });
    var sg = new THREE.OctahedronGeometry(0.055, 0);
    for (var i = 0; i < 12; i++) { var m = new THREE.Mesh(sg, sm); m.userData.ph = i / 12; m.userData.a = i * 2.1; sp.push(m); g.add(m); }
    rig.group.add(g);
    s.fx = { g: g, ring: ring, ringM: ringM, sp: sp, spM: sm, e: 0, on: false };
  }
  function dress(rig, av) {
    if (!rig || !rig.modelObj || !T()) return;
    av = av || {};
    if (window.GNS_AVATAR && window.GNS_AVATAR.norm) { try { av = window.GNS_AVATAR.norm(av); } catch (e) { } }
    if (!rig.stu) rig.stu = { parts: [], tick: [] };
    var s = rig.stu;
    if (!s.meshes) {
      s.meshes = findMeshes(rig);
      s.bodyMesh = s.meshes.bodyMesh; s.faceMesh = s.meshes.faceMesh; s.extraMesh = s.meshes.extraMesh;
      if (s.bodyMesh) {
        var bm = s.bodyMesh.material;
        if (bm) { bm.roughness = 0.92; bm.metalness = 0.02; if (bm.map) bm.map.anisotropy = 4; ensureTintMat(bm); bm.needsUpdate = true; }
      }
      if (s.faceMesh) { s.faceMat = s.faceMesh.material; s.faceMat.roughness = 0.95; s.faceMat.metalness = 0.0; s.faceMat.side = T().DoubleSide; s.faceMesh.renderOrder = 1; s.faceMesh.frustumCulled = false; }
      if (s.meshes.skinMesh) {
        s.skinMesh = s.meshes.skinMesh;
        var fm = s.skinMesh.material;
        if (fm) { fm.roughness = 0.72; fm.metalness = 0.0; fm.side = T().DoubleSide; if (fm.map) { fm.map.anisotropy = 8; fm.map.needsUpdate = true; } fm.needsUpdate = true; }
        s.skinMesh.frustumCulled = false; s.skinMesh.renderOrder = 1;
      }
    }
    undress(rig);
    var a = s.a || (s.a = anchors(rig));
    if (!a) return;
    if (FACE_OVERLAY_ON && !s.meshes.faceMesh) {
      if (!s._skinTried) { s._skinTried = 1; sampleSkin(rig); }
      if (!s.faceOverlay) buildFaceOverlay(rig, s);
    }
    var cos = av.cos || [], tk = s.tick, ctx = { hair: '#4A3229' };
    var w = { head: wornOf(cos, 'head'), eye: wornOf(cos, 'eye'), body: wornOf(cos, 'body'), back: wornOf(cos, 'back'), hand: wornOf(cos, 'hand'), aura: wornOf(cos, 'aura') };
    var acc = av.acc || 'none';
    if (acc === 'glasses' && !w.eye) w.eye = 'glasses';
    else if (acc === 'scarf') w.scarf = 1;
    else if (acc !== 'none' && HEAD[acc] && !w.head) w.head = acc;
    /* 옷 색 · 의상 색 */
    var col = w.body && OUTFIT_COLOR[w.body] ? OUTFIT_COLOR[w.body] : (av.color && String(av.color).toUpperCase() !== DEF_COLOR ? av.color : '');
    tint(rig, col);
    /* 표정 */
    s.userFace = av.face || 'sparkle';
    s.curFace = null;
    setFace(rig, s.userFace);
    if (s.extraMesh) s.extraMesh.visible = !w.eye;
    fxInit(rig);
    var hc = a.head.c, hr = a.headR;
    /* 머리 — 머리 가운데 · 머리 반지름 단위 */
    if (w.head && HEAD[w.head]) { var h = HEAD[w.head](ctx, tk); h.scale.set(a.head.rx * 0.98, a.head.ry * 0.95, a.head.rz * 0.98); h.position.y = 0; attach(rig, 'head', h, V(hc.x, hc.y - a.head.ry * 0.03, hc.z)); }
    /* 눈 — 얼굴 구 단위 */
    if (w.eye && EYE[w.eye]) { var e = EYE[w.eye](ctx, tk); e.scale.setScalar(a.face.r); attach(rig, 'head', e, a.face.c); }
    /* 몸 — 몸통 가운데 · 어깨 반폭 단위 */
    var sw = a.shoulderW / 2, tc = V(0, (a.hipY + a.neckY) / 2, (a.chestZ + a.backZ) / 2), tz = Math.max(0.05, (a.chestZ - a.backZ) / 2) / sw;
    function bodyAt(o) { o.scale.set(sw, (a.neckY - a.hipY) / 2, sw * Math.max(0.55, tz * 1.6)); attach(rig, 'body', o, tc); }
    if (w.scarf) bodyAt(BODYX.scarf(ctx, tk));
    if (w.body && BODYX[w.body]) bodyAt(BODYX[w.body](ctx, tk));
    if (w.back && BACK[w.back]) {
      var bk = BACK[w.back](ctx, tk);
      if (bk.userData.cape) {
        var capeH = a.neckY - a.kneeY; bk.scale.set(sw * 1.3, capeH, Math.max(0.6, tz) * sw * 1.25); attach(rig, 'body', bk, V(0, a.neckY - 0.01, tc.z));
      } else { bk.scale.setScalar(sw * 2.1); attach(rig, 'body', bk, V(0, a.backPt.y - 0.005, a.backPt.z - 0.012)); }
    }
    /* 손 — 오른손(armR 쪽)에 든다 */
    if (w.hand && HAND[w.hand]) { var hd = HAND[w.hand](ctx, tk); hd.scale.setScalar(hr * 1.2); attach(rig, 'elbowR', hd, V(a.handR.x, a.handR.y - 0.025, a.handR.z + 0.03)); var rr0 = Math.atan2(Math.abs(a.handR.x - a.bone.armR.x), Math.max(0.01, a.bone.armR.y - a.handR.y)); hd.rotation.set(0.12, 0, rr0 - 0.18); }
    /* 오라 — 학생 뿌리(무대) 기준 */
    if (w.aura && AURA[w.aura]) { var au = AURA[w.aura](ctx, tk); rig.group.add(au); s.parts.push(au); }
    s.worn = w;
  }
  function tick(rig, t) {
    var s = rig && rig.stu; if (!s) return;
    if (s.tick) for (var i = 0; i < s.tick.length; i++) { try { s.tick[i](t); } catch (e) { } }
    var f = s.fx; if (!f) return;
    var target = (f.on && !rig.stuGold) ? 1 : 0;
    f.e += (target - f.e) * 0.06;
    f.g.visible = f.e > 0.03;
    if (!f.g.visible) return;
    var e = f.e, beat = (t * 2) % 1;
    f.ringM.opacity = e * (0.28 + 0.18 * (1 - beat));
    var sc = 0.92 + 0.10 * (1 - beat); f.ring.scale.set(sc, sc, 1); f.ring.rotation.z = t * 0.5;
    for (var k = 0; k < f.sp.length; k++) {
      var o = f.sp[k], ph = (t * 0.55 + o.userData.ph) % 1, a = o.userData.a + t * 1.1;
      var rad = 0.55 + 0.25 * Math.sin(o.userData.a);
      o.position.set(Math.cos(a) * rad, 0.15 + ph * 2.3, Math.sin(a) * rad);
      var s2 = e * Math.min(1, ph * 5, (1 - ph) * 5) * (0.7 + 0.5 * Math.abs(Math.sin(t * 5 + k)));
      o.scale.setScalar(Math.max(0.001, s2)); o.rotation.y = t * 3 + k;
    }
  }

  /* 🎭 춤에 맞는 표정 — 기본 표정('반짝')일 때만 바꿔 준다 */
  var DANCE_FACE = { groove: 'sparkle', parapara: 'wink', catdance: 'cat', heart: 'heart', shuffle: 'grin', robot: 'focus', armwave: 'happy', floss: 'cool', cheer: 'happy', gise: 'star', spin: 'grin', jump: 'surprise', hop: 'surprise', victory: 'happy', proud: 'sparkle', idol: 'wink', wave: 'happy', walk: 'sparkle', idle: 'sparkle' };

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
  /* 🏛️ 내 건물 자랑(원장님 2026-12-23) — 오른쪽(+x)의 건물을 두 손으로 소개 → 허리에 손 얹고 뿌듯하게 끄덕 → 건물 높이를 쓸어 올리며 '이만큼!' → 엄지로 나를 가리킴 */
  DANCE.proud = (function () {
    var K = [
      { aRz: 1.12, aRx: -0.45, eRx: -0.3, eRz: 0.2, aLz: -0.55, aLx: -1.05, aLy: 0.5, eLx: -0.55, hy: 0.55, hx: -0.05, by: 0.22, bz: -0.05, bx: -0.03 },
      { aRz: 0.95, aRx: 0.35, eRz: -1.75, eRx: -0.3, aLz: -0.95, aLx: 0.35, eLz: 1.75, eLx: -0.3, bx: -0.12, hx: -0.1, hy: 0, by: 0 },
      { aRz: 0.95, aRx: -0.4, eRx: -0.1, aLz: -0.95, aLx: 0.35, eLz: 1.75, eLx: -0.3, hy: 0.5, hx: 0.05, by: 0.15, bz: -0.04 },
      { aRz: 1.75, aRx: -0.45, eRx: -0.05, eRz: 0.35, aLz: -0.95, aLx: 0.35, eLz: 1.75, eLx: -0.3, hy: 0.45, hx: -0.28, by: 0.15, bx: -0.08, y: 0.05 },
      { aRz: 1.1, aRx: -0.4, eRx: -0.2, eRz: 0.15, aLz: -0.3, aLx: -0.75, eLx: -2.05, eLz: 0.35, hy: -0.05, hz: -0.1, bx: -0.1, by: 0.05 }
    ], D = [2.2, 1.8, 0.7, 1.5, 1.8], TT = 8;
    return function (t) {
      var u = ((t % TT) + TT) % TT, i = 0; while (u > D[i]) { u -= D[i]; i++; }
      var A = K[(i + K.length - 1) % K.length], B = K[i], f = sm(Math.min(1, u / 0.55)), p = P0(), b = Math.sin(t * 3.2);
      for (var k in p) { var va = A[k] == null ? p[k] : A[k], vb = B[k] == null ? p[k] : B[k]; p[k] = va + (vb - va) * f; }
      p.sy *= 1 + b * 0.008; p.y += Math.abs(Math.sin(t * 3.2)) * 0.015;
      if (i === 0) { p.aRz += Math.sin(u * 5) * 0.07 * f; p.aLx += Math.sin(u * 5) * 0.06 * f; }
      if (i === 1) p.hx += Math.max(0, Math.sin(u * 7)) * 0.16 * f;   /* 끄덕끄덕 */
      if (i === 4) p.y += Math.max(0, Math.sin(u * 6)) * 0.05;
      return p;
    };
  })();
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



  /* =====================================================================
     🕺 3D 춤 동작 실행 — 관절 회전 + 표정 연동 + 무대 반짝이
     ===================================================================== */
  function dance(rig, id, t) {
    if (!rig || !rig.body) return null;
    var s = rig.stu;
    var f = DANCE[id] || DANCE.groove, p;
    try { p = f(t) || P0(); } catch (e) { p = P0(); }
    rig.body.rotation.set(p.bx, p.by, p.bz); rig.body.scale.set(1, p.sy, 1);
    rig.head.rotation.set(p.hx, p.hy, p.hz);
    /* 모델의 기본 자세는 팔을 비스듬히 벌린 A자 — 춤 값은 '팔을 곧게 내린 자세' 기준이라 그 각도만큼 안쪽으로 돌려 준다 */
    var an = s && s.a, rl = 0, rr = 0;
    if (an) {
      rl = an.restL || 0; rr = an.restR || 0;
    }
    rig.armL.rotation.set(p.aLx, p.aLy, p.aLz + rl); rig.armR.rotation.set(p.aRx, p.aRy, p.aRz - rr);
    rig.legL.rotation.set(p.lLx, 0, p.lLz); rig.legR.rotation.set(p.lRx, 0, p.lRz);
    var j = rig.joints;
    if (j) { j.elbowL.rotation.set(p.eLx, 0, p.eLz); j.elbowR.rotation.set(p.eRx, 0, p.eRz); j.kneeL.rotation.set(p.kL, 0, 0); j.kneeR.rotation.set(p.kR, 0, 0); }
    /* 무릎을 굽히면 몸이 내려간다(발이 무대를 뚫지 않게) */
    var dip = (1 - Math.cos(Math.min(p.kL, p.kR))) * 0.55;
    if (rig.modelObj) { rig.modelObj.rotation.y = p.spin || 0; }
    rig.stuOffset = { x: p.x || 0, y: (p.y || 0) - dip };
    if (s) {
      if (s.faceMat && s.userFace === 'sparkle') { var want = DANCE_FACE[id] || 'sparkle'; if (s.curFace !== want) setFace(rig, want); }
      if (s.fx) s.fx.on = !!(id && DANCE[id] && id !== 'idle' && id !== 'walk' && id !== 'wave');
    }
    return p;
  }

  /* 🏆 황금 동상 — 같은 3D 학생(소품까지)을 금빛 재질로 바꾼다. off 면 원래 재질로 */
  var GOLD = null;
  /* 동상 색 — 도전 점수로 정한다(gns-chal.js medal): 동 40 · 은 60 · 금 80 · 빛나는 금 100 (원장님 2026-12-24) */
  var METAL = { bronze: [0xB4703A, 0x3A1A06, 0.3], silver: [0xCBD3DC, 0x3A424C, 0.32], gold: [0xE3B341, 0x4A3000, 0.35], light: [0xFFD25A, 0x8A5A00, 0.6] };
  function goldMats(kind) {
    kind = METAL[kind] ? kind : 'gold'; GOLD = GOLD || {};
    if (GOLD[kind]) return GOLD[kind];
    var THREE = T(), mk = METAL[kind], p = { color: mk[0], roughness: 0.34, metalness: 0.3, emissive: mk[1], emissiveIntensity: mk[2], flatShading: false };
    var a = new THREE.MeshStandardMaterial(p), b = new THREE.MeshStandardMaterial(p); b.skinning = true;
    a.userData.stuShared = 1; b.userData.stuShared = 1;
    return (GOLD[kind] = { mesh: a, skin: b });
  }
  function setGold(rig, on, kind) {
    if (!rig || !rig.group) return;
    var g = goldMats(kind), s = rig.stu;
    rig.group.traverse(function (o) {
      if (!o.isMesh && !o.isSkinnedMesh) return;
      if (o.userData && o.userData.gnsFx) { o.visible = !on; return; }
      if (on) {
        if (!o.userData.origMat) o.userData.origMat = o.material;
        var om = o.userData.origMat;
        if (om && om.blending === 2) { o.visible = false; return; }          /* 빛 효과(더하기 섞기)는 동상에서 감춘다 */
        if (om && om.map && om.transparent && o.renderOrder === 2) { o.visible = false; return; }
        if (o.name === 'StuFaceOverlay') { o.visible = false; return; }   /* 표정 데칼은 동상에서 감춘다 */
        o.material = o.isSkinnedMesh ? g.skin : g.mesh;
      } else if (o.name === 'StuFaceOverlay') {
        if (s && s.faceOverlay) s.faceOverlay.visible = (s.curFace && s.curFace !== 'sparkle');
      } else if (o.userData.origMat) { o.material = o.userData.origMat; o.visible = true; o.userData.origMat = null; }
    });
    if (s && s.fx) { s.fx.on = false; s.fx.g.visible = false; }
    rig.stuGold = on ? (METAL[kind] ? kind : 'gold') : false;
  }
  window.GNS_STU3D = {
    version: 12, setGold: setGold, dress: dress, undress: undress, tick: tick, dance: dance,
    DANCES: Object.keys(DANCE), FACE: FACE_IDS, faceCanvas: faceCanvas, faceTex: faceTex, MODELS: MODELS, FUV: FUV,
    ITEMS: { head: Object.keys(HEAD), eye: Object.keys(EYE), body: Object.keys(BODYX), back: Object.keys(BACK), hand: Object.keys(HAND), aura: Object.keys(AURA) }
  };
})();
