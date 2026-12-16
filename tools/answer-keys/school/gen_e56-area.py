#!/usr/bin/env python3
"""초5-10 다각형의 둘레와 넓이 ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 4).
그림은 좌표에서 그리고, 넓이·둘레는 공식과 좌표(신발끈 공식)로 두 번 계산해 맞춰 본다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


def mcp(r, ans, wrong, lo=0, hi=None, fmt=None, step=1):
    """수 보기: 학생이 실제로 하는 실수 오답(wrong)을 먼저 쓰고, 모자라는 쪽은 정답 ± step 으로 채운다. 정답 자리는 _bmc 가 고르게 정한다."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    W = [w for w in dict.fromkeys(wrong) if ok(w)]
    fill = [v for i in range(1, 40) for v in (ans - step * i, ans + step * i) if ok(v)]
    return _bmc(r, ans, W + fill, fmt=fmt, lo=lo, hi=hi)
import math

# ==== 정답 번호를 ①~⑤에 고르게 (B팀 · common.py 는 그대로 두고 이 단원 안에서 감싼다) ====
# 지금까지 가장 덜 나온 번호를 정답 자리로 정하고, 정답보다 작은 오답 k개 · 큰 오답 4−k개를 고른다(앞에 적힌 '실수 유형' 오답이 먼저 쓰인다).
_mc_common = mc
_POS = [0, 0, 0, 0, 0]


def _pick(r, feas):
    feas = list(feas)
    m = min(_POS[k] for k in feas)
    c = [k for k in feas if _POS[k] == m]
    k = r.choice(c) if r is not None else c[0]
    _POS[k] += 1
    return k


def note(an):
    """손으로 짠 보기의 정답 번호도 세어 두어 다른 문항이 균형을 맞추게 한다."""
    _POS[int(an) - 1] += 1
    return an


def bsorted(r, ans, cands, key=lambda v: v):
    """값(또는 key) 순서로 늘어놓는 보기: (보기 5개, 정답 번호)."""
    used, lows, highs = [ans], [], []
    for c in cands:
        if c in used or key(c) == key(ans):
            continue
        used.append(c)
        (lows if key(c) < key(ans) else highs).append(c)
    feas = [k for k in range(5) if k <= len(lows) and 4 - k <= len(highs)]
    assert feas, ("보기가 모자람", ans, cands)
    k = _pick(r, feas)
    return sorted(lows[:k] + highs[:4 - k] + [ans], key=key), str(k + 1)


def _bmc(r, ans, cands, fmt=None, lo=None, hi=None):
    if fmt is None:
        fmt = fs
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    opts, a = bsorted(r, ans, [c for c in cands if isinstance(c, (int, F)) and not isinstance(c, bool) and ok(c)])
    shown = [fmt(o) for o in opts]
    assert len(set(shown)) == 5 and opts.count(ans) == 1, ("보기 중복", shown)
    return shown, a


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    """common.mc 와 같은 모양. 수 보기는 모자라는 쪽에 '정답 ± 한 칸' 값을 덧붙인다(자연수 답이면 자연수만, 0·음수 없음)."""
    if keep_order or not isinstance(ans, (int, F)) or isinstance(ans, bool):
        ch, a = _mc_common(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
        note(a)
        return ch, a
    wrong = list(wrong)
    if isinstance(ans, int) or F(ans).denominator == 1 and all(F(w).denominator == 1 for w in wrong if isinstance(w, (int, F))):
        u = 1
    else:
        u = F(1, F(ans).denominator) if F(ans).denominator > 1 else F(1, 2)
    floor = 0 if (lo is None or lo >= 0) else lo
    extra = [e for k in range(1, 7) for e in (ans + u * k, ans - u * k) if e > floor]
    if u != 1:
        extra += [e for e in (ans + 1, ans - 1, ans + 2) if e > floor]
    return _bmc(r, ans, wrong + extra, fmt=fmt, lo=lo, hi=hi)


def shuffled(r, ans, wrongs):
    """문자열 보기: 오답은 섞고, 정답 자리는 덜 나온 번호로."""
    opts = [ans]
    for w in wrongs:
        if w not in opts:
            opts.append(w)
        if len(opts) == 5:
            break
    assert len(opts) == 5, ("보기 부족", ans, wrongs)
    rest = opts[1:]
    r.shuffle(rest)
    k = _pick(r, range(5))
    rest.insert(k, ans)
    return rest, str(k + 1)


smc = shuffled


def by_key(ans, wrongs, key):
    return bsorted(None, ans, wrongs, key)
# ==== (정답 번호 고르게 끝) ====


META = dict(unit="e56-area", tag="초5-10", title="다각형의 둘레와 넓이", grade="초5")
ESS = " (풀이 과정을 쓰시오.)"
TRIP2 = [(x, y, z) for x in range(1, 31) for y in range(1, 31) for z in range(1, 31) if x * x + y * y == z * z]
TRIP = [(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13), (9, 12, 15), (12, 9, 15), (8, 15, 17), (15, 8, 17)]


def shoelace(P):
    return abs(sum(F(P[i][0]) * F(P[(i + 1) % len(P)][1]) - F(P[(i + 1) % len(P)][0]) * F(P[i][1]) for i in range(len(P)))) / 2


def perim(P):
    return sum(math.dist(P[i], P[(i + 1) % len(P)]) for i in range(len(P)))


def com(n):
    return "{:,}".format(n)


class Fig:
    """수학 좌표(위가 +y)로 받아 SVG 로 그린다. 가로 mw, 세로 mh 안에 맞춘다."""
    def __init__(self, pts, mw=165.0, mh=70.0, pad=(32, 22)):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        self.x0, self.y1 = min(xs), max(ys)
        self.k = min(mw / ((max(xs) - min(xs)) or 1), mh / ((max(ys) - min(ys)) or 1))
        self.px, self.py = pad
        self.W = (max(xs) - min(xs)) * self.k + 2 * self.px
        self.H = (max(ys) - min(ys)) * self.k + 2 * self.py
        self.g = []
        self.segs = []      # 그린 선분(픽셀) — 글자 자리 고를 때 겹침 검사용
        self.boxes = []     # 쓴 글자 상자 (cx, cy, w, h)

    @staticmethod
    def tw(t):
        return sum(9 if c in "□ㄱㄴㄷㄹㅁㅂ" else 6.2 for c in str(t)) + 2

    def _gap(self, cx, cy, w, h):
        """상자와 가장 가까운 선분·글자 사이의 거리(픽셀). 겹치면 0."""
        def rd(px, py):
            dx = max(abs(px - cx) - w / 2, 0); dy = max(abs(py - cy) - h / 2, 0)
            return math.hypot(dx, dy)
        best = 1e9
        for (a, b) in self.segs:
            for i in range(41):
                s = i / 40.0
                best = min(best, rd(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s))
        for (x, y, w2, h2) in self.boxes:
            dx = max(abs(x - cx) - (w + w2) / 2, 0); dy = max(abs(y - cy) - (h + h2) / 2, 0)
            best = min(best, math.hypot(dx, dy))
        if cx - w / 2 < 1 or cx + w / 2 > self.W - 1 or cy - h / 2 < 1 or cy + h / 2 > self.H - 1:
            best = min(best, 0)
        return best

    def auto(self, cands, t, need=3.0):
        """cands: [(수학좌표 점, dx, dy), ...] 가운데 선·글자와 가장 덜 겹치는 자리에 글자를 쓴다(앞쪽 후보 우선)."""
        w, h = self.tw(t), 11
        best = None
        for (p, dx, dy) in cands:
            a = self.T(p)
            g = self._gap(a[0] + dx, a[1] + dy, w, h)
            if g >= need:
                best = (g, p, dx, dy); break
            if best is None or g > best[0]:
                best = (g, p, dx, dy)
        self.text(best[1], t, best[2], best[3])
        return best[0]

    def along(self, p, q, t, fracs=(.5, .35, .65), first=None):
        """선분 pq 옆(양쪽)에 글자: 선에서 4픽셀 떨어진 자리들 가운데 안 겹치는 곳. first(px 벡터)와 같은 쪽을 먼저."""
        a, b = self.T(p), self.T(q)
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l
        if first and nx * first[0] + ny * first[1] < 0:
            nx, ny = -nx, -ny
        d = 4 + self.tw(t) / 2 * abs(nx) + 5.5 * abs(ny)
        c = []
        for fr in fracs:
            pt = (p[0] + (q[0] - p[0]) * fr, p[1] + (q[1] - p[1]) * fr)
            c += [(pt, nx * d, ny * d), (pt, -nx * d, -ny * d)]
        return self.auto(c, t)

    def vlabel(self, top, bot, t, prefer=1):
        """세로 선분(top→bot) 옆에 글자: 오른쪽/왼쪽, 높이 여러 곳 가운데 안 겹치는 자리."""
        w = self.tw(t) / 2 + 4
        c = []
        for fr in (.5, .35, .65, .25, .75):
            pt = (top[0] + (bot[0] - top[0]) * fr, top[1] + (bot[1] - top[1]) * fr)
            c += [(pt, prefer * w, 0), (pt, -prefer * w, 0)]
        return self.auto(c, t)

    def T(self, p):
        return (self.px + (p[0] - self.x0) * self.k, self.py + (self.y1 - p[1]) * self.k)

    def poly(self, P, fill="none"):
        self.g.append('<polygon points="%s" fill="%s" stroke="#000" stroke-width="1"/>' % (" ".join("%.1f,%.1f" % self.T(p) for p in P), fill))
        for i in range(len(P)):
            self.segs.append((self.T(P[i]), self.T(P[(i + 1) % len(P)])))

    def line(self, p, q, dash=False, w=1):
        a, b = self.T(p), self.T(q)
        self.segs.append((a, b))
        self.g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="%s"%s/>' % (a + b + (w, ' stroke-dasharray="3,2"' if dash else "")))

    def text(self, p, t, dx=0, dy=0, anchor="middle"):
        a = self.T(p)
        if t:
            self.boxes.append((a[0] + dx, a[1] + dy, self.tw(t), 11))
        self.g.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="%s">%s</text>' % (a[0] + dx, a[1] + dy + 4, anchor, t))

    def side(self, p, q, away, t, d=12):
        """선분 pq 가운데에, 점 away 의 반대쪽으로 d 픽셀 떨어뜨려 글자를 쓴다."""
        a, b, c = self.T(p), self.T(q), self.T(away)
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        nx, ny = -(b[1] - a[1]), b[0] - a[0]
        l = math.hypot(nx, ny) or 1; nx, ny = nx / l, ny / l
        if (c[0] - m[0]) * nx + (c[1] - m[1]) * ny > 0:
            nx, ny = -nx, -ny
        self.boxes.append((m[0] + nx * d, m[1] + ny * d, self.tw(t), 11))
        self.g.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle">%s</text>' % (m[0] + nx * d, m[1] + ny * d + 4, t))

    def dim(self, p, q, t, ox, oy, lx=0, ly=0):
        """선분 pq 를 (ox, oy) 픽셀만큼 평행이동한 자리에 치수선을 긋고(양 끝 눈금), 그 옆 (lx, ly) 에 글자를 쓴다."""
        a, b = self.T(p), self.T(q)
        a, b = (a[0] + ox, a[1] + oy), (b[0] + ox, b[1] + oy)
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / l * 3, (b[0] - a[0]) / l * 3
        self.g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="0.6"/>' % (a + b))
        for e in (a, b):
            self.g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="0.6"/>' % (e[0] - nx, e[1] - ny, e[0] + nx, e[1] + ny))
        self.g.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle">%s</text>' % ((a[0] + b[0]) / 2 + lx, (a[1] + b[1]) / 2 + ly + 4, t))

    def mid(self, p, q, t, dx=0, dy=0, anchor="middle"):
        self.text(((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0), t, dx, dy, anchor)

    def right(self, foot, u, v, s=6):
        """foot 에서 단위벡터 u, v 방향으로 직각 표시(픽셀)."""
        a = self.T(foot)
        p1 = (a[0] + u[0] * s, a[1] - u[1] * s); p2 = (p1[0] + v[0] * s, p1[1] - v[1] * s); p3 = (a[0] + v[0] * s, a[1] - v[1] * s)
        self.g.append('<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="#000" stroke-width="0.8"/>' % (p1 + p2 + p3))

    def svg(self):
        W, H = math.ceil(self.W), math.ceil(self.H)
        return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H, W, H, "".join(self.g))


def unit(v):
    l = math.hypot(*v); return (v[0] / l, v[1] / l)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        a, b = r.randint(4, 25), r.randint(3, 20)
        if a != b:
            break
    kind = r.choice(["둘레", "정사각형"])
    if kind == "둘레":
        ans = 2 * (a + b)
        ch, an = mcp(r, ans, [a + b, a * b, 4 * (a + b), 2 * a + b, a + 2 * b], lo=0)
        return dict(type="mc", prompt="가로가 %d cm, 세로가 %d cm인 직사각형의 둘레는 몇 cm입니까?" % (a, b), choices=ch, answer=an,
                    why="(가로 + 세로) × 2 = (%d + %d) × 2 = %d (cm)." % (a, b, ans), topic="직사각형의 둘레", level="하")
    while (a + b) % 2:
        b += 1
        if b == a:
            b += 2
    s = (a + b) // 2
    ans = s * s
    ch, an = mcp(r, ans, [a * b, 4 * s, s * 2, (a + b) * (a + b), ans + s], lo=0, fmt=lambda x: "%d cm²" % x)
    return dict(type="mc", prompt="가로가 %d cm, 세로가 %d cm인 직사각형과 둘레가 같은 정사각형이 있습니다. 이 정사각형의 넓이는 몇 cm²입니까?" % (a, b), choices=ch, answer=an,
                why="둘레 (%d + %d) × 2 = %d (cm), 정사각형의 한 변 %d ÷ 4 = %d (cm), 넓이 %d × %d = %d (cm²)." % (a, b, 2 * (a + b), 2 * (a + b), s, s, s, ans),
                topic="둘레와 넓이", level="하")


def q2(r):
    kind = r.randrange(4)
    if kind == 0:
        x = r.choice([2, 3, 4, 5, 6, 7, 8, 9, 12, 15, 25]); ans = x * 10000
        p = "%d m²는 몇 cm²입니까?" % x; why = "1 m² = 10000 cm²이므로 %d m² = %s cm²." % (x, com(ans))
        wr = [x * 100, x * 1000, x * 100000, x * 1000000]; f = lambda v: com(v) + " cm²"
    elif kind == 1:
        x = r.choice([2, 3, 4, 5, 6, 7, 8, 9, 12, 15, 25]); ans = x * 1000000
        p = "%d km²는 몇 m²입니까?" % x; why = "1 km² = 1000000 m²이므로 %d km² = %s m²." % (x, com(ans))
        wr = [x * 1000, x * 10000, x * 100000, x * 10000000]; f = lambda v: com(v) + " m²"
    elif kind == 2:
        a, b = r.randint(2, 9), r.randint(2, 9); ans = a * b * 10000
        p = "가로가 %d m, 세로가 %d m인 직사각형의 넓이는 몇 cm²입니까?" % (a, b); why = "%d × %d = %d (m²) = %s cm²." % (a, b, a * b, com(ans))
        wr = [a * b * 100, a * b * 1000, a * b * 100000, a * b]; f = lambda v: com(v) + " cm²"
    else:
        a, b = r.randint(2, 9), r.randint(2, 9); ans = a * b
        p = "가로가 %d m, 세로가 %d m인 직사각형의 넓이는 몇 m²입니까?" % (a * 1000, b * 1000)
        p = "가로가 %d km, 세로가 %d km인 직사각형의 넓이는 몇 km²입니까?" % (a, b) if r.random() < 0 else "가로가 %s m, 세로가 %s m인 직사각형의 넓이는 몇 km²입니까?" % (com(a * 1000), com(b * 1000))
        why = "%s m = %d km, %s m = %d km이므로 %d × %d = %d (km²)." % (com(a * 1000), a, com(b * 1000), b, a, b, ans)
        wr = [a * b * 1000, a * b * 100, a * b * 1000000, a + b]; f = lambda v: com(v) + " km²"
    wr = list(dict.fromkeys([w for w in wr if w != ans] + [ans * 10, ans * 100, ans * 1000, ans * 10000]
                            + [ans // d for d in (10, 100, 1000, 10000) if ans % d == 0]))
    ch, an = _bmc(r, ans, wr, fmt=f, lo=0)
    return dict(type="mc", prompt=p, choices=ch, answer=an, why=why, topic="넓이의 단위", level="하")


def q3(r):
    o, h, l = r.choice(TRIP)
    b = r.randint(max(o + 2, 6), 20)
    P = [(0, 0), (b, 0), (b + o, h), (o, h)]
    ans = b * h
    assert shoelace(P) == ans
    f = Fig(P); f.poly(P); f.line((o, h), (o, 0), dash=True); f.right((o, 0), (1, 0), (0, 1))
    f.mid((0, 0), (b, 0), "%dcm" % b, dy=12)
    f.along((b, 0), (b + o, h), "%dcm" % l, first=(1, 0)); f.vlabel((o, h), (o, 0), "%dcm" % h)
    ch, an = mcp(r, ans, [b * l, b * h // 2 if b * h % 2 == 0 else ans + b, 2 * (b + l), b * l // 2 if b * l % 2 == 0 else ans - b, (b + h) * 2], lo=0, fmt=lambda x: "%d cm²" % x)
    return dict(type="mc", prompt="오른쪽 평행사변형은 밑변이 %d cm, 높이가 %d cm이고, 비스듬한 변의 길이가 %d cm입니다. 이 평행사변형의 넓이는 몇 cm²입니까?" % (b, h, l), figure=f.svg(), choices=ch, answer=an,
                why="(밑변) × (높이) = %d × %d = %d (cm²). 비스듬한 변 %d cm는 높이가 아니다." % (b, h, ans, l), topic="평행사변형의 넓이", level="하")


def q4(r):
    while True:
        b = r.randint(6, 20)
        x, h, l = r.choice(TRIP)
        if (b * h) % 2 == 0:
            break
    obt = x > b
    P = [(0, 0), (b, 0), (x, h)]
    ans = b * h // 2
    assert shoelace(P) == ans
    f = Fig(P + [(x, 0)]); f.poly(P); f.line((x, h), (x, 0), dash=True); f.right((x, 0), (-1, 0), (0, 1))
    if obt:
        f.line((b, 0), (x, 0), dash=True)
    f.mid((0, 0), (b, 0), "%dcm" % b, dy=12)
    f.mid((0, 0), (x, h), "%dcm" % l, dx=-16, dy=-4); f.vlabel((x, h), (x, 0), "%dcm" % h)
    ch, an = mcp(r, ans, [b * h, b * l // 2 if b * l % 2 == 0 else b * l, b * l, (b + h), ans + h], lo=0, fmt=lambda x: "%d cm²" % x)
    return dict(type="mc", prompt="오른쪽 삼각형은 밑변이 %d cm, 높이가 %d cm이고, 한 변의 길이가 %d cm입니다. 이 삼각형의 넓이는 몇 cm²입니까?" % (b, h, l), figure=f.svg(), choices=ch, answer=an,
                why="(밑변) × (높이) ÷ 2 = %d × %d ÷ 2 = %d (cm²)." % (b, h, ans), topic="삼각형의 넓이", level="하")


def q5(r):
    while True:
        p, q = r.randint(4, 24), r.randint(4, 24)
        if p != q and p * q % 2 == 0:
            break
    P = [(0, q / 2.0), (p / 2.0, 0), (p, q / 2.0), (p / 2.0, q)]
    ans = p * q // 2
    assert shoelace(P) == ans
    # 대각선 길이는 도형 바깥 치수선으로 적는다(대각선의 절반 자리에 적으면 절반의 길이로 읽힌다)
    def draw(lq):
        g = Fig(P, mw=110, mh=62, pad=(46, 26)); g.poly(P); g.line(P[0], P[2], dash=True); g.line(P[1], P[3], dash=True)
        g.dim((0, 0), (p, 0), "%dcm" % p, 0, 9, ly=11); g.dim((p, 0), (p, q), lq, 9, 0, lx=20)
        return g.svg()
    kind = r.choice(["마름모", "역"])
    if kind == "마름모":
        ch, an = mcp(r, ans, [p * q, p * q // 4 if p * q % 4 == 0 else ans + 1, p + q, 2 * (p + q)], lo=0, fmt=lambda x: "%d cm²" % x)
        return dict(type="mc", prompt="오른쪽 마름모의 두 대각선의 길이는 %d cm, %d cm입니다. 이 마름모의 넓이는 몇 cm²입니까?" % (p, q), figure=draw("%dcm" % q), choices=ch, answer=an,
                    why="(한 대각선) × (다른 대각선) ÷ 2 = %d × %d ÷ 2 = %d (cm²)." % (p, q, ans), topic="마름모의 넓이", level="중")
    ch, an = mcp(r, q, [2 * ans // p + 2, ans // p if ans % p == 0 else q - 1, ans - p, q * 2, q + 1], lo=0)
    return dict(type="mc", prompt="오른쪽 마름모의 넓이는 %d cm²이고, 두 대각선의 길이는 %d cm와 □ cm입니다. □ 안에 알맞은 수는 무엇입니까?" % (ans, p), figure=draw("□cm"), choices=ch, answer=an,
                why="%d × □ ÷ 2 = %d이므로 □ = %d × 2 ÷ %d = %d." % (p, ans, ans, p, q), topic="마름모의 넓이", level="중")


def q6(r):
    while True:
        a, b, h = r.randint(3, 15), r.randint(6, 24), r.randint(3, 14)
        o = r.randint(0, b - a) if b > a else -1
        if b > a + 1 and (a + b) * h % 2 == 0 and o >= 0:
            break
    P = [(0, 0), (b, 0), (o + a, h), (o, h)]
    ans = (a + b) * h // 2
    assert shoelace(P) == ans
    f = Fig(P); f.poly(P)
    hx = o if o > 0 else o + a / 2.0
    f.line((hx, h), (hx, 0), dash=True); f.right((hx, 0), (1, 0), (0, 1))
    f.mid((0, 0), (b, 0), "%dcm" % b, dy=12); f.mid((o, h), (o + a, h), "%dcm" % a, dy=-11); f.vlabel((hx, h), (hx, 0), "%dcm" % h)
    ch, an = mcp(r, ans, [(a + b) * h, a * b * h // 2 if a * b * h % 2 == 0 else a * b * h, b * h // 2 if b * h % 2 == 0 else b * h, (a + b + h) * 2, a * h + b], lo=0, fmt=lambda x: "%d cm²" % x)
    return dict(type="mc", prompt="오른쪽 사다리꼴은 윗변이 %d cm, 아랫변이 %d cm, 높이가 %d cm입니다. 이 사다리꼴의 넓이는 몇 cm²입니까?" % (a, b, h), figure=f.svg(), choices=ch, answer=an,
                why="(윗변 + 아랫변) × (높이) ÷ 2 = (%d + %d) × %d ÷ 2 = %d (cm²)." % (a, b, h, ans), topic="사다리꼴의 넓이", level="중")


def q7(r):
    while True:
        a, b = r.randint(5, 30), r.randint(3, 25)
        if a != b:
            break
    P = 2 * (a + b)
    ans = a * b
    ch, an = mcp(r, ans, [a * (P // 2), a * (P - a), (P // 4) ** 2 if P % 4 == 0 else ans + a, a * (P // 2 - a + 1), ans - a], lo=0, fmt=lambda x: "%d cm²" % x)
    return dict(type="mc", prompt="둘레가 %d cm인 직사각형이 있습니다. 이 직사각형의 가로가 %d cm일 때, 넓이는 몇 cm²입니까?" % (P, a), choices=ch, answer=an,
                why="세로는 %d ÷ 2 − %d = %d (cm), 넓이는 %d × %d = %d (cm²)." % (P, a, b, a, b, ans), topic="둘레와 넓이", level="중")


def foot(p, a, b):
    t = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / float((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)
    return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])), t


def q8(r):
    # a ≤ 2.2 × l : 다른 높이(점선)가 도형보다 지나치게 길어 그림이 납작해지는 경우를 뺀다
    cand = [(a, o, h, l) for (o, h, l) in TRIP for a in range(6, 31) if a * h % l == 0 and a != l and o < a and a <= 2.2 * l]
    cand = [c for c in cand if _q8fig(*c)[1] >= 2]
    assert len(cand) >= 10
    a, o, h, l = r.choice(cand)
    hb = a * h // l
    f = _q8fig(a, o, h, l)[0]
    ch, an = mcp(r, hb, [a * h // o if o and a * h % o == 0 else hb + 2, h, l, a * h // 2 // l if a * h // 2 % l == 0 else hb - 1, hb * 2], lo=0)
    return dict(type="mc", prompt="오른쪽 평행사변형에서 %d cm인 변을 밑변으로 하면 높이는 %d cm입니다. %d cm인 변을 밑변으로 할 때의 높이가 □ cm이면, □ 안에 알맞은 수는 무엇입니까?" % (a, h, l), figure=f.svg(), choices=ch, answer=an,
                why="넓이 %d × %d = %d (cm²). 밑변을 %d cm로 보면 %d × □ = %d, □ = %d." % (a, h, a * h, l, l, a * h, hb), topic="평행사변형의 높이", level="중")


def _q8fig(a, o, h, l):
    hb = a * h // l
    P = [(0, 0), (a, 0), (a + o, h), (o, h)]
    assert shoelace(P) == a * h == l * hb
    fo, t = foot((0, 0), (a, 0), (a + o, h))           # 꼭짓점 (0,0)에서 변 (a,0)-(a+o,h)에 내린 수선
    assert abs(math.dist((0, 0), fo) - hb) < 1e-9
    f = Fig(P + [fo], mw=175, mh=84); f.poly(P)
    f.line((o, h), (o, 0), dash=True); f.right((o, 0), (1, 0), (0, 1))
    if not (0 <= t <= 1):
        f.line((a, 0) if t < 0 else (a + o, h), fo, dash=True)
    f.line((0, 0), fo, dash=True)
    u1, u2 = unit((0 - fo[0], 0 - fo[1])), unit((a - fo[0], 0 - fo[1]))
    f.right(fo, u1, u2)
    # 밑변 길이는 윗변 위에 적는다(아래쪽은 점선 높이와 겹친다)
    f.mid((o, h), (a + o, h), "%dcm" % a, dy=-11)
    g1 = f.along((a, 0), (a + o, h), "%dcm" % l, first=(1, 0))
    g2 = f.vlabel((o, h), (o, 0), "%dcm" % h)
    g3 = f.along((0, 0), fo, "□cm", first=(-1, 0))      # 왼쪽 아래(도형 바깥)를 먼저
    return f, min(g1, g2, g3)


def q9(r):
    notch = r.random() < .6
    while True:
        W, H = r.randint(10, 30), r.randint(8, 24)
        xs = sorted(r.sample(range(2, W - 1), 2), reverse=True)
        ys = sorted(r.sample(range(2, H - 1), 2))
        e, w = r.randint(2, 6), r.randint(2, 4)
        if xs[1] <= w + 2:
            continue
        if not notch:
            break
        nx = r.randint(1, xs[1] - w - 1)
        kk = min(160.0 / W, 76.0 / H)                   # 그림 배율: 들어간 부분이 눈에 보이고 글자를 쓸 자리가 있어야 한다
        if e <= ys[0] - 2 and e * kk >= 16 and w * kk >= 12 and (W - nx - w) * kk >= 40:
            break
    x1, x2 = xs; y1, y2 = ys
    P = [(0, 0)]
    if notch:
        P += [(nx, 0), (nx, e), (nx + w, e), (nx + w, 0)]
    P += [(W, 0), (W, y1), (x1, y1), (x1, y2), (x2, y2), (x2, H), (0, H)]
    pr = round(perim(P))
    assert abs(perim(P) - pr) < 1e-9 and pr == 2 * (W + H) + (2 * e if notch else 0)
    f = Fig(P, mw=160, mh=76); f.poly(P)
    f.mid((0, 0), (0, H), "%dcm" % H, dx=-17); f.mid((0, H), (x2, H), "", dy=-10)
    f.text((W / 2.0, 0), "%dcm" % W, dy=14)
    if notch:
        f.line((nx, 0), (nx + w, 0), dash=True)
        f.mid((nx + w, 0), (nx + w, e), "%dcm" % e, dx=17)
    ans = pr
    wrong = [2 * (W + H), W + H + y1 + x1, W * H, 2 * (W + H) - 2 * e, ans + 2 * e, W + H + (y2 - y1) + (W - x2)]
    ch, an = mcp(r, ans, [x for x in wrong if x != ans], lo=0, fmt=lambda x: "%d cm" % x)
    txt = "모든 각이 직각인 도형" + ("이고, 아래쪽 변에는 안으로 %d cm만큼 들어간 부분이 있습니다" % e if notch else "입니다")
    return dict(type="mc", prompt="오른쪽은 %s. 이 도형의 둘레는 몇 cm입니까?" % txt, figure=f.svg(), choices=ch, answer=an,
                why="계단 부분의 가로·세로 변을 바깥쪽으로 옮기면 가로 %d cm, 세로 %d cm인 직사각형의 둘레 (%d + %d) × 2 = %d (cm)와 같다.%s" % (
                    W, H, W, H, 2 * (W + H), (" 들어간 부분의 세로 변 %d cm가 2개 더 있으므로 %d + %d × 2 = %d (cm)." % (e, 2 * (W + H), e, ans)) if notch else ""),
                topic="직각으로 이루어진 도형의 둘레", level="상")


def q10(r):
    cand = []
    for (x, h, l) in TRIP2:
        for a in range(x + 1, 36):
            if a * h % l == 0 and a * x < l * l and a != l and a * h // l != h and h <= a and a - x >= 3 and x >= 2:
                cand.append((a, x, h, l))
    while True:
        a, x, h, l = r.choice(cand)
        f, gap = _q10fig(a, x, h, l)
        if gap >= 1.8:                                  # 글자가 선·다른 글자와 겹치지 않는 삼각형만 쓴다
            break
    hb = a * h // l
    ch, an = mcp(r, hb, [hb + 1, h, a * h // 2 // l if (a * h // 2) % l == 0 else hb - 2, l - h, a - x], lo=0)
    return dict(type="mc", prompt="오른쪽 삼각형에서 %d cm인 변을 밑변으로 하면 높이는 %d cm입니다. %d cm인 변을 밑변으로 할 때의 높이가 □ cm이면, □ 안에 알맞은 수는 무엇입니까?" % (a, h, l), figure=f.svg(), choices=ch, answer=an,
                why="넓이 %d × %d ÷ 2 = %s (cm²). 밑변을 %d cm로 보면 %d × □ ÷ 2 = %s, □ = %d." % (a, h, plain(F(a * h, 2)), l, l, plain(F(a * h, 2)), hb),
                topic="삼각형의 높이", level="상")


def _q10fig(a, x, h, l):
    hb = a * h // l
    A, B, C = (0, 0), (a, 0), (x, h)
    fo, t = foot(B, A, C)
    assert 0 < t < 1 and abs(math.dist(B, fo) - hb) < 1e-9 and shoelace([A, B, C]) * 2 == a * h
    f = Fig([A, B, C], mw=185, mh=96); f.poly([A, B, C])
    f.line(C, (x, 0), dash=True); f.right((x, 0), (1, 0), (0, 1)); f.line(B, fo, dash=True)
    f.right(fo, unit((B[0] - fo[0], B[1] - fo[1])), unit((A[0] - fo[0], A[1] - fo[1])))
    f.mid(A, B, "%dcm" % a, dy=12); f.side(A, C, B, "%dcm" % l, d=14)
    g1 = f.along(B, fo, "□cm", fracs=(.3, .2, .4, .5, .12, .6, .7, .8), first=(0, 1))     # 점선 아래쪽을 먼저
    g2 = f.vlabel(C, (x, 0), "%dcm" % h, prefer=-1)
    return f, min(g1, g2)


def q11(r):
    while True:
        a, b, h = r.randint(3, 15), r.randint(8, 26), r.randint(4, 16)
        if a < b and (a + b) * h % 2 == 0:
            break
    S = (a + b) * h // 2
    sols = [x for x in range(1, 200) if F((x + b) * h, 2) == S]
    assert sols == [a]
    ch, an = mcp(r, a, [2 * S // h if 2 * S % h == 0 else a + 2, S // h - b if S % h == 0 and S // h > b else a + 1, b - a, a * 2, a + h], lo=0)
    return dict(type="mc", prompt="넓이가 %d cm²인 사다리꼴이 있습니다. 아랫변이 %d cm, 높이가 %d cm일 때, 윗변은 몇 cm입니까?" % (S, b, h), choices=ch, answer=an,
                why="(윗변 + %d) × %d ÷ 2 = %d이므로 윗변 + %d = %d, 윗변 = %d (cm)." % (b, h, S, b, 2 * S // h, a), topic="사다리꼴의 넓이", level="상")


def q12(r):
    W, H = r.randint(14, 40), r.randint(10, 30)
    w = r.randint(2, 4)
    sh = r.randint(2, 5)
    yb = r.randint(3, H - w - 3)
    xb = r.randint(3, W - w - sh - 3)
    ans = (W - w) * (H - w)
    # 넓이를 좌표 격자로 다시 계산: 길(가로 띠 ∪ 비스듬한 띠)을 뺀 부분. 비스듬한 띠는 각 높이에서 가로 길이가 w.
    road = W * w + H * w - w * w
    assert W * H - road == ans
    f = Fig([(0, 0), (W, H)], mw=165, mh=80, pad=(26, 22))
    f.poly([(0, 0), (W, 0), (W, H), (0, H)])
    f.poly([(0, yb), (W, yb), (W, yb + w), (0, yb + w)], fill="#d9d9d9")
    f.poly([(xb, 0), (xb + w, 0), (xb + w + sh, H), (xb + sh, H)], fill="#d9d9d9")
    f.mid((0, 0), (W, 0), "%dm" % W, dy=12); f.mid((0, 0), (0, H), "%dm" % H, dx=-14)
    f.text((W, yb + w / 2.0), "%dm" % w, dx=13); f.text((xb + sh + w / 2.0, H), "%dm" % w, dy=-10)
    ch, an = mcp(r, ans, [W * H - W * w - H * w, W * H - w * w, (W - w) * H, W * (H - w), W * H - 2 * w * (W + H) // 2 + w], lo=0, fmt=lambda x: "%d m²" % x)
    return dict(type="mc", prompt="가로 %d m, 세로 %d m인 직사각형 모양의 밭에 오른쪽과 같이 폭이 %d m로 일정한 길을 냈습니다. 길을 뺀 밭의 넓이는 몇 m²입니까? (단, 비스듬한 길도 가로로 잰 폭이 %d m입니다.)" % (W, H, w, w),
                figure=f.svg(), choices=ch, answer=an,
                why="길을 밭의 가장자리로 옮겨 붙이면 남은 밭은 가로 %d m, 세로 %d m인 직사각형: %d × %d = %d (m²)." % (W - w, H - w, W - w, H - w, ans),
                topic="길을 뺀 넓이", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        b, h, c = r.randint(4, 20), r.randint(3, 15), r.randint(4, 24)
        if 2 * b * h % c == 0 and c != b and 2 * b * h // c <= 30 and 2 * b * h // c not in (b, h, c):
            break
    ans = 2 * b * h // c
    return dict(type="short", prompt="밑변이 %d cm, 높이가 %d cm인 평행사변형과 넓이가 같은 삼각형이 있습니다. 이 삼각형의 밑변이 %d cm일 때, 높이는 몇 cm인지 구하시오." % (b, h, c),
                answer=str(ans), accept=[str(ans), "%dcm" % ans, "%d cm" % ans], unit="cm",
                why="평행사변형 넓이 %d × %d = %d (cm²). %d × (높이) ÷ 2 = %d, 높이 = %d (cm)." % (b, h, b * h, c, b * h, ans), topic="넓이가 같은 도형", level="중")


def s14(r):
    while True:
        b, d = r.randint(4, 20), r.randint(2, 12)
        a = b + d
        break
    P = 2 * (a + b)
    return dict(type="essay", prompt="가로가 세로보다 %d cm 더 긴 직사각형의 둘레가 %d cm입니다. 이 직사각형의 넓이는 몇 cm²인지 구하시오.%s" % (d, P, ESS),
                answer="%d cm²" % (a * b), h=40,
                model="가로 + 세로 = %d ÷ 2 = %d (cm). 세로를 □라 하면 □ + %d + □ = %d, □ × 2 = %d, □ = %d. 세로 %d cm, 가로 %d cm. 넓이 %d × %d = %d (cm²)." % (P, a + b, d, a + b, a + b - d, b, b, a, a, b, a * b),
                keyPoints=["가로 + 세로 = %d" % (a + b), "가로 %d cm, 세로 %d cm" % (a, b), "%d cm²" % (a * b)],
                rubric=[{"text": "가로 + 세로 = %d ÷ 2 = %d (cm)" % (P, a + b), "points": 3}, {"text": "가로 %d cm, 세로 %d cm를 구함" % (a, b), "points": 3},
                        {"text": "넓이 %d cm²" % (a * b), "points": 2}],
                topic="둘레와 넓이", level="중상")


def s15(r):
    while True:
        W, H = 2 * r.randint(3, 12), 2 * r.randint(3, 10)
        c = r.randint(4, 20)
        if W != H and (W * H // 2) % c == 0 and c not in (W, H):
            break
    R = W * H // 2
    hh = R // c
    P = [(0, H / 2.0), (W / 2.0, 0), (W, H / 2.0), (W / 2.0, H)]
    assert shoelace(P) == R
    f = Fig([(0, 0), (W, H)], mw=120, mh=75)
    f.poly([(0, 0), (W, 0), (W, H), (0, H)]); f.poly(P, fill="#e6e6e6")
    f.mid((0, 0), (W, 0), "%dcm" % W, dy=12); f.mid((W, 0), (W, H), "%dcm" % H, dx=16)
    return dict(type="essay", prompt=("오른쪽 그림은 가로 %d cm, 세로 %d cm인 직사각형의 네 변의 가운데 점을 이어 마름모를 그린 것입니다. 다음 물음에 답하시오.%s\n"
                                      "(1) 색칠한 마름모의 넓이는 몇 cm²입니까?\n(2) 이 마름모와 넓이가 같고 밑변이 %d cm인 평행사변형의 높이는 몇 cm입니까?") % (W, H, ESS, c),
                figure=f.svg(), answer="(1) %d cm² (2) %d cm" % (R, hh), h=50,
                model="(1) 마름모의 두 대각선의 길이는 직사각형의 가로, 세로와 같은 %d cm, %d cm이므로 넓이는 %d × %d ÷ 2 = %d (cm²). (2) %d × (높이) = %d, 높이 = %d (cm)." % (W, H, W, H, R, c, R, hh),
                keyPoints=["대각선 %d cm, %d cm" % (W, H), "(1) %d cm²" % R, "%d × (높이) = %d" % (c, R), "(2) %d cm" % hh],
                rubric=[{"text": "마름모의 두 대각선이 %d cm, %d cm임을 앎" % (W, H), "points": 3}, {"text": "(1) %d cm²" % R, "points": 3},
                        {"text": "%d × (높이) = %d 의 식을 세움" % (c, R), "points": 2}, {"text": "(2) %d cm" % hh, "points": 2}],
                topic="마름모와 평행사변형의 넓이", level="상")


def s16(r):
    while True:
        a, b, h = r.randint(4, 16), r.randint(8, 26), r.randint(4, 14)
        k = r.choice([1, 2, 3])
        if a < b and (a + b) % (k + 1) == 0 and (a + b) * h % 2 == 0:
            x = (a + b) // (k + 1)
            if 0 < x < b and x * h % 2 == 0:
                break
    T = (a + b) * h // 2
    tri = F(T, k + 1)
    assert tri.denominator == 1
    assert F(x * h, 2) == tri
    o = r.randint(0, max(0, b - a))
    A, B, C, D = (o, h), (0, 0), (b, 0), (o + a, h)
    E = (x, 0)
    assert shoelace([A, B, E]) * (k + 1) == shoelace([A, B, C, D]) == T and shoelace([A, E, C, D]) == k * shoelace([A, B, E])
    f = Fig([A, B, C, D], mw=165, mh=80)
    f.poly([A, B, C, D]); f.line(A, E)
    f.text(A, "ㄱ", dx=-4, dy=-10); f.text(B, "ㄴ", dx=-9); f.text(C, "ㄷ", dx=9); f.text(D, "ㄹ", dx=4, dy=-10); f.text(E, "ㅁ", dy=12)
    hx = o + a / 2.0
    f.line((hx, h), (hx, 0), dash=True)
    f.mid(A, D, "%dcm" % a, dy=-10); f.vlabel((hx, h), (hx, 0), "%dcm" % h)
    cond = "삼각형 ㄱㄴㅁ과 사각형 ㄱㅁㄷㄹ의 넓이가 같습니다" if k == 1 else "사각형 ㄱㅁㄷㄹ의 넓이가 삼각형 ㄱㄴㅁ의 넓이의 %d배입니다" % k
    return dict(type="essay", prompt=("오른쪽 사다리꼴 ㄱㄴㄷㄹ에서 변 ㄱㄹ은 %d cm, 변 ㄴㄷ은 %d cm, 높이는 %d cm입니다. 선분 ㄱㅁ을 그었더니 %s. 다음 물음에 답하시오.%s\n"
                                      "(1) 사다리꼴 ㄱㄴㄷㄹ의 넓이는 몇 cm²입니까?\n(2) 선분 ㄴㅁ의 길이는 몇 cm입니까?") % (a, b, h, cond, ESS),
                figure=f.svg(), answer="(1) %d cm² (2) %d cm" % (T, x), h=56,
                model=("(1) (%d + %d) × %d ÷ 2 = %d (cm²).\n(2) (삼각형 ㄱㄴㅁ) + (사각형 ㄱㅁㄷㄹ) = (사다리꼴)이고 %s, 삼각형 ㄱㄴㅁ의 넓이의 %d배가 %d cm²이다. 삼각형 ㄱㄴㅁ = %d ÷ %d = %s (cm²). "
                       "삼각형 ㄱㄴㅁ의 높이도 %d cm이므로 (선분 ㄴㅁ) × %d ÷ 2 = %s, 선분 ㄴㅁ = %d (cm).") % (a, b, h, T, "사각형 ㄱㅁㄷㄹ의 넓이는 삼각형 ㄱㄴㅁ의 넓이와 같으므로" if k == 1 else "사각형 ㄱㅁㄷㄹ의 넓이는 삼각형 ㄱㄴㅁ의 넓이의 %d배이므로" % k, k + 1, T, T, k + 1, plain(tri), h, h, plain(tri), x),
                keyPoints=["(1) %d cm²" % T, "삼각형 ㄱㄴㅁ = %s cm²" % plain(tri), "(선분 ㄴㅁ) × %d ÷ 2 = %s" % (h, plain(tri)), "(2) %d cm" % x],
                rubric=[{"text": "사다리꼴의 넓이를 구하는 식 (%d + %d) × %d ÷ 2" % (a, b, h), "points": 3}, {"text": "(1) %d cm²" % T, "points": 3},
                        {"text": "삼각형 ㄱㄴㅁ의 넓이 %s cm²를 구함" % plain(tri), "points": 3},
                        {"text": "(선분 ㄴㅁ) × %d ÷ 2 = %s 의 식을 세움" % (h, plain(tri)), "points": 2}, {"text": "(2) %d cm" % x, "points": 3}],
                topic="사다리꼴과 삼각형의 넓이", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
