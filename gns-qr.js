/* =====================================================================
   GNS 10초 세팅 코드 QR (gns-qr.js)
   · 외부 라이브러리·인터넷 없이 태블릿에서 바로 그리는 작은 QR 인코더.
   · 용도: 원장님 설정 화면의 '세팅 코드'(Supabase URL·anon key·Gemini 키 묶음)를
     다른 태블릿 카메라로 찍어 옮기는 것. (code 는 항상 글자로도 함께 보여 준다)
   · 지원: 바이트 모드 · 오류정정 L · 버전 1~13 · 마스크 0
     (세팅 코드는 보통 200~700자 → 버전 10~13 안에 들어간다)
   ===================================================================== */
(function () {
  'use strict';
  if (window.GNS_QR) return;

  /* ---------- QR 규격 표 (오류정정 L) ----------
     [버전]: [블록당 ECC 코드워드, 그룹1 블록수, 그룹1 데이터코드워드, 그룹2 블록수, 그룹2 데이터코드워드] */
  var L = {
    1: [7, 1, 19, 0, 0], 2: [10, 1, 34, 0, 0], 3: [15, 1, 55, 0, 0],
    4: [20, 1, 80, 0, 0], 5: [26, 1, 108, 0, 0], 6: [18, 2, 68, 0, 0],
    7: [20, 2, 78, 0, 0], 8: [24, 2, 97, 0, 0], 9: [30, 2, 116, 0, 0],
    10: [18, 2, 68, 2, 69], 11: [20, 4, 81, 0, 0], 12: [24, 2, 92, 2, 93],
    13: [26, 4, 107, 0, 0]
  };
  var ALIGN = {
    1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34],
    7: [6, 22, 38], 8: [6, 24, 42], 9: [6, 26, 46], 10: [6, 28, 50],
    11: [6, 30, 54], 12: [6, 32, 58], 13: [6, 34, 62]
  };
  var VER_BITS = {
    7: 0x07C94, 8: 0x085BC, 9: 0x09A99, 10: 0x0A4D3,
    11: 0x0BBF6, 12: 0x0C762, 13: 0x0D847
  };

  /* ---------- GF(256) ---------- */
  var EXP = new Uint8Array(512), LOG = new Uint8Array(256);
  (function () {
    var x = 1;
    for (var i = 0; i < 255; i++) {
      EXP[i] = x; LOG[x] = i;
      x <<= 1;
      if (x & 0x100) x ^= 0x11D;
    }
    for (var j = 255; j < 512; j++) EXP[j] = EXP[j - 255];
  })();
  function gmul(a, b) {
    if (!a || !b) return 0;
    return EXP[LOG[a] + LOG[b]];
  }
  function rsPoly(n) {
    var p = [1];
    for (var i = 0; i < n; i++) {
      var q = [1, EXP[i]];
      var out = new Array(p.length + 1).fill(0);
      for (var a = 0; a < p.length; a++) {
        for (var b = 0; b < q.length; b++) out[a + b] ^= gmul(p[a], q[b]);
      }
      p = out;
    }
    return p;
  }
  function rsEncode(data, eccLen) {
    var gen = rsPoly(eccLen);
    var res = new Array(eccLen).fill(0);
    for (var i = 0; i < data.length; i++) {
      var factor = data[i] ^ res[0];
      res.shift();
      res.push(0);
      if (factor) {
        for (var j = 0; j < eccLen; j++) res[j] ^= gmul(gen[j + 1], factor);
      }
    }
    return res;
  }

  /* ---------- 비트 ---------- */
  function BitBuf() { this.bits = []; }
  BitBuf.prototype.put = function (val, len) {
    for (var i = len - 1; i >= 0; i--) this.bits.push((val >>> i) & 1);
  };
  BitBuf.prototype.bytes = function () {
    var out = [];
    for (var i = 0; i < this.bits.length; i += 8) {
      var b = 0;
      for (var j = 0; j < 8; j++) b = (b << 1) | (this.bits[i + j] || 0);
      out.push(b);
    }
    return out;
  };

  function utf8Bytes(str) {
    if (window.TextEncoder) return Array.prototype.slice.call(new TextEncoder().encode(String(str)));
    var s = unescape(encodeURIComponent(String(str))), out = [];
    for (var i = 0; i < s.length; i++) out.push(s.charCodeAt(i));
    return out;
  }

  function dataCapacity(v) {
    var t = L[v];
    return (t[1] * t[2]) + (t[3] * t[4]);
  }
  function pickVersion(byteLen) {
    for (var v = 1; v <= 13; v++) {
      var cc = v < 10 ? 8 : 16;
      var need = 4 + cc + byteLen * 8;
      if (need <= dataCapacity(v) * 8) return v;
    }
    return 0;
  }

  /* ---------- 코드워드 만들기 ---------- */
  function codewords(text, version) {
    var bytes = utf8Bytes(text);
    var cc = version < 10 ? 8 : 16;
    var bb = new BitBuf();
    bb.put(4, 4);                 /* 바이트 모드 */
    bb.put(bytes.length, cc);
    for (var i = 0; i < bytes.length; i++) bb.put(bytes[i], 8);
    var capBits = dataCapacity(version) * 8;
    var term = Math.min(4, capBits - bb.bits.length);
    if (term > 0) bb.put(0, term);
    while (bb.bits.length % 8) bb.bits.push(0);
    var data = bb.bytes();
    var pad = [0xEC, 0x11], pi = 0;
    while (data.length < dataCapacity(version)) data.push(pad[pi++ % 2]);

    /* 블록 나누기 + ECC */
    var t = L[version], eccLen = t[0], b1 = t[1], d1 = t[2], b2 = t[3], d2 = t[4];
    var blocks = [], pos = 0;
    for (var a = 0; a < b1; a++) { blocks.push(data.slice(pos, pos + d1)); pos += d1; }
    for (var b = 0; b < b2; b++) { blocks.push(data.slice(pos, pos + d2)); pos += d2; }
    var eccs = blocks.map(function (blk) { return rsEncode(blk, eccLen); });

    /* 인터리브 */
    var out = [];
    var maxD = Math.max(d1, d2 || 0);
    for (var k = 0; k < maxD; k++) {
      blocks.forEach(function (blk) { if (k < blk.length) out.push(blk[k]); });
    }
    for (var e = 0; e < eccLen; e++) {
      eccs.forEach(function (ec) { out.push(ec[e]); });
    }
    return out;
  }

  /* ---------- 행렬 ---------- */
  function build(text) {
    var bytes = utf8Bytes(text);
    var version = pickVersion(bytes.length);
    if (!version) return null;
    var size = 17 + version * 4;
    var mod = [], fn = [];
    for (var r = 0; r < size; r++) {
      mod.push(new Array(size).fill(false));
      fn.push(new Array(size).fill(false));
    }
    function set(r, c, dark, isFn) {
      if (r < 0 || c < 0 || r >= size || c >= size) return;
      mod[r][c] = !!dark;
      if (isFn !== false) fn[r][c] = true;
    }
    /* 파인더 + 구분선 */
    function finder(r0, c0) {
      for (var r = -1; r <= 7; r++) {
        for (var c = -1; c <= 7; c++) {
          var rr = r0 + r, cc = c0 + c;
          if (rr < 0 || cc < 0 || rr >= size || cc >= size) continue;
          var dark = (r >= 0 && r <= 6 && (c === 0 || c === 6)) ||
                     (c >= 0 && c <= 6 && (r === 0 || r === 6)) ||
                     (r >= 2 && r <= 4 && c >= 2 && c <= 4);
          set(rr, cc, dark, true);
        }
      }
    }
    finder(0, 0); finder(0, size - 7); finder(size - 7, 0);
    /* 타이밍 */
    for (var i = 8; i < size - 8; i++) {
      set(6, i, i % 2 === 0, true);
      set(i, 6, i % 2 === 0, true);
    }
    /* 정렬 패턴 */
    var ac = ALIGN[version] || [];
    for (var a = 0; a < ac.length; a++) {
      for (var b = 0; b < ac.length; b++) {
        var cr = ac[a], cc2 = ac[b];
        if ((cr === 6 && cc2 === 6) || (cr === 6 && cc2 === size - 7) || (cr === size - 7 && cc2 === 6)) continue;
        for (var dr = -2; dr <= 2; dr++) {
          for (var dc = -2; dc <= 2; dc++) {
            set(cr + dr, cc2 + dc, Math.max(Math.abs(dr), Math.abs(dc)) !== 1, true);
          }
        }
      }
    }
    /* 다크 모듈 — (행 size-8, 열 8) */
    set(size - 8, 8, true, true);
    /* 포맷 정보 자리 비우기 (마스크 0 · ECC L) */
    var fmt = formatBits(1, 0);   /* ECC L = 01 */
    for (var f = 0; f <= 5; f++) set(8, f, false, true);
    set(8, 7, false, true); set(8, 8, false, true); set(7, 8, false, true);
    for (var f2 = 9; f2 < 15; f2++) set(14 - f2, 8, false, true);
    for (var f3 = 0; f3 < 8; f3++) set(8, size - 1 - f3, false, true);
    for (var f4 = 8; f4 < 15; f4++) set(size - 15 + f4, 8, false, true);
    /* 버전 정보 (7 이상) */
    if (version >= 7) {
      var vb = VER_BITS[version];
      for (var k = 0; k < 18; k++) {
        var bit = ((vb >> k) & 1) === 1;
        var rr2 = Math.floor(k / 3), cc3 = k % 3;
        set(size - 11 + cc3, rr2, bit, true);
        set(rr2, size - 11 + cc3, bit, true);
      }
    }
    /* 데이터 배치 (마스크 0: (r+c)%2===0 이면 반전) */
    var data = codewords(text, version);
    var bitIdx = 0, byteIdx = 0, row = size - 1, inc = -1;
    for (var col = size - 1; col > 0; col -= 2) {
      if (col === 6) col--;
      for (;;) {
        for (var cch = 0; cch < 2; cch++) {
          var x = col - cch;
          if (!fn[row][x]) {
            var dark = false;
            if (byteIdx < data.length) dark = ((data[byteIdx] >>> (7 - bitIdx)) & 1) === 1;
            if (((row + x) % 2) === 0) dark = !dark;
            mod[row][x] = dark;
            bitIdx++;
            if (bitIdx === 8) { bitIdx = 0; byteIdx++; }
          }
        }
        row += inc;
        if (row < 0 || row >= size) { row -= inc; inc = -inc; break; }
      }
    }
    /* 포맷 정보 실제로 쓰기 (마스크 0) */
    for (var g = 0; g < 15; g++) {
      var d = ((fmt >> g) & 1) === 1;
      if (g < 6) set(8, g, d, true);
      else if (g === 6) set(8, 7, d, true);
      else if (g === 7) set(8, 8, d, true);
      else if (g === 8) set(7, 8, d, true);
      else set(14 - g, 8, d, true);
    }
    for (var g2 = 0; g2 < 8; g2++) set(8, size - 1 - g2, ((fmt >> g2) & 1) === 1, true);
    for (var g3 = 8; g3 < 15; g3++) set(size - 15 + g3, 8, ((fmt >> g3) & 1) === 1, true);
    set(size - 8, 8, true, true);
    return { size: size, version: version, mod: mod };
  }

  function bitLen(v) { var n = 0; while (v) { n++; v >>>= 1; } return n; }
  function formatBits(ecBits, mask) {
    var data = ((ecBits & 3) << 3) | (mask & 7);
    var d = data << 10;
    while (bitLen(d) - 1 >= 10) d ^= 0x537 << (bitLen(d) - 11);
    return ((data << 10) | d) ^ 0x5412;
  }

  function draw(canvas, text, opt) {
    if (!canvas) return false;
    opt = opt || {};
    var q = build(String(text || ''));
    if (!q) return false;
    var quiet = opt.quiet == null ? 4 : opt.quiet;
    var total = q.size + quiet * 2;
    var px = Math.max(1, Math.floor((opt.px || 240) / total));
    var side = total * px;
    canvas.width = side; canvas.height = side;
    var ctx = canvas.getContext('2d');
    if (!ctx) return false;
    ctx.fillStyle = opt.light || '#FFFFFF';
    ctx.fillRect(0, 0, side, side);
    ctx.fillStyle = opt.dark || '#101820';
    for (var r = 0; r < q.size; r++) {
      for (var c = 0; c < q.size; c++) {
        if (q.mod[r][c]) ctx.fillRect((c + quiet) * px, (r + quiet) * px, px, px);
      }
    }
    return true;
  }

  window.GNS_QR = {
    build: build, draw: draw,
    fits: function (text) { return pickVersion(utf8Bytes(text).length) > 0; },
    versionOf: function (text) { return pickVersion(utf8Bytes(text).length); }
  };
})();
