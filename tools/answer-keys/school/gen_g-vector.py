#!/usr/bin/env python3
"""기하미적2-02 평면벡터 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 18).
벡터의 연산·성분·내적·위치벡터. 벡터는 vec{a}, vec{AB} 로 쓴다(인쇄 화면이 글자 위 화살표로 그림) — 문장은 낱말로 짓고 맨 끝 vecfix()가 바꾼다.
정답은 Fraction/정확한 무리수(S)로 계산하고, 좌표를 직접 잡아 다시 계산(또는 촘촘히 훑어 최댓값·최솟값 확인)해 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
META = dict(unit="g-vector", tag="기하미적2-02", title="평면벡터", grade="기하·미적분2")

# ---------------------------------------------------------------- 공통 보조 (기하 출제팀 18)
import math


def ov(t):
    """선분 표기: bar{AB} — 인쇄기가 윗줄을 긋는다(결합 문자 A̅B̅ 는 글꼴에 따라 줄이 어긋나서 쓰지 않는다)"""
    return "bar{%s}" % t


def sqfree(n):
    """n = k^2 m (m 제곱인수 없음) → (k, m)"""
    assert n >= 0
    if n == 0:
        return 0, 1
    k, m = 1, n
    d = 2
    while d * d <= m:
        while m % (d * d) == 0:
            m //= d * d
            k *= d
        d += 1
    return k, m


class S:
    """k√m (k 유리수, m 제곱인수 없는 자연수) — 무리수 답을 정확히 다룬다"""
    __slots__ = ("k", "m")

    def __init__(self, k, m=1):
        k = F(k)
        a, b = sqfree(m)
        self.k, self.m = k * a, b
        if self.k == 0:
            self.m = 1

    @staticmethod
    def sqrt(x):
        x = F(x)
        assert x >= 0, x
        a, b = sqfree(x.numerator * x.denominator)
        return S(F(a, x.denominator), b)

    def val(self):
        return float(self.k) * math.sqrt(self.m)

    def sq(self):
        return self.k * self.k * self.m

    def __mul__(self, o):
        o = o if isinstance(o, S) else S(o)
        return S(self.k * o.k, self.m * o.m)
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, S) else S(o)
        return S(self.k / (o.k * o.m), self.m * o.m)

    def __eq__(self, o):
        o = o if isinstance(o, S) else S(o)
        return (self.k, self.m) == (o.k, o.m)

    def __hash__(self):
        return hash((self.k, self.m))

    def __lt__(self, o):
        return self.val() < (o if isinstance(o, S) else S(o)).val()

    def rat(self):
        return self.m == 1

    def __str__(self):
        if self.m == 1:
            return fs(self.k)
        n, d = self.k.numerator, self.k.denominator
        body = ("" if abs(n) == 1 else str(abs(n))) + "√{%d}" % self.m
        sg = "-" if n < 0 else ""
        return sg + (body if d == 1 else "[[%s/%d]]" % (body, d))

    def txt(self):
        if self.m == 1:
            return plain(self.k)
        n, d = self.k.numerator, self.k.denominator
        body = ("" if abs(n) == 1 else str(abs(n))) + "√%d" % self.m
        return ("-" if n < 0 else "") + (body if d == 1 else "%s/%d" % (body, d))

    def acc(self):
        """서답·서술 정답 표기 여러 가지"""
        a = {self.txt(), str(self)}
        if self.m != 1:
            a.add(self.txt().replace("√%d" % self.m, "√(%d)" % self.m))
        return sorted(a)


def mcs(r, ans, wrong, pos=True, hi=None):
    """무리수(S) 보기 — 오답이 모자라면 정답의 유리수배로 채운다 (hi: 이 값 이상인 보기는 뺌, 예: cos 값이면 1).
    common.mc 처럼 정답 자리(①~⑤)가 한쪽에 몰리지 않게 정답보다 작은 오답·큰 오답 개수를 먼저 정한다."""
    ans = ans if isinstance(ans, S) else S(ans)
    ok = lambda w: w != ans and w not in ws and (not pos or w.val() > 0) and (hi is None or w.val() < hi)
    ws = []
    for w in wrong:
        w = w if isinstance(w, S) else S(w)
        if ok(w):
            ws.append(w)
    for f in (F(1, 2), 2, F(3, 2), F(2, 3), 3, F(1, 3), F(3, 4), F(4, 3), F(1, 4), F(2, 5), 4, F(5, 2)):
        w = ans * f
        if ok(w):
            ws.append(w)
    lows = [w for w in ws if w.val() < ans.val()]
    highs = [w for w in ws if w.val() > ans.val()]
    t = r.randrange(5)
    if len(highs) < 4 - t:
        t = 4 - len(highs)
    if len(lows) < t:
        t = len(lows)
    pick = lows[:t] + highs[:4 - t]
    pick += [w for w in ws if w not in pick][:4 - len(pick)]
    return mc(r, ans, pick, fmt=str)


def mcn(r, ans, wrong, **kw):
    """수 보기 — 실수형 오답 뒤에 정답 양쪽 이웃 값을 덧붙여 common.mc 가 정답 자리를 ①~⑤에 고르게 놓을 수 있게 한다"""
    step = F(1, ans.denominator) if isinstance(ans, F) and ans.denominator > 1 else 1
    ext = list(wrong)
    if "lo" not in kw and ans > 0 and all(w >= 0 for w in wrong):       # 길이·넓이처럼 양수인 값이면 0 이하 보기는 빼기
        kw["lo"] = 0
    for k in range(1, 7):
        ext += [ans + k * step, ans - k * step]
    if isinstance(ans, int):
        ext = [int(x) if isinstance(x, F) and x.denominator == 1 else x for x in ext]
    return mc(r, ans, ext, **kw)


def term(c, v, first):
    """다항식 항 하나: (3, 'x', False) → ' + 3x'"""
    c = F(c)
    if c == 0:
        return ""
    sg = "−" if c < 0 else "+"
    a = abs(c)
    if v == "":
        body = fs(a)
    else:
        body = ("" if a == 1 else fs(a)) + v
    if first:
        return ("−" if c < 0 else "") + body
    return " %s %s" % (sg, body)


def poly(ts):
    """[(계수, '문자')...] → '3x^2 − 2y + 1' (0인 항은 뺌)"""
    out, first = "", True
    for c, v in ts:
        t = term(c, v, first)
        if t:
            out += t
            first = False
    return out or "0"


def pt(*c):
    return "(" + ", ".join(fs(x) for x in c) + ")"


def shift(v, s):
    """(x − 2)^2 꼴 — s=2 → 'x − 2', s=−3 → 'x + 3', 0 → 'x'"""
    s = F(s)
    if s == 0:
        return v
    return "%s %s %s" % (v, "−" if s > 0 else "+", fs(abs(s)))


def sqr(v, s):
    return v + "^2" if s == 0 else "(" + shift(v, s) + ")^2"


def _jong(x):
    """받침 있음? — 수(마지막 자리 0 영, 1 일, 3 삼, 6 육, 7 칠, 8 팔) 또는 영문자(L, M, N, R)"""
    if isinstance(x, str):
        return x[-1] in "LMNR"
    return str(abs(int(x)))[-1] in "013678"


def ro(x):
    return "으로" if _jong(x) and not (not isinstance(x, str) and str(abs(int(x)))[-1] in "178") and not (isinstance(x, str) and x[-1] in "LR") else "로"


def eul(x):
    return "을" if _jong(x) else "를"


def wa(x):
    return "과" if _jong(x) else "와"


def ga(x):
    return "이" if _jong(x) else "가"
# ---------------------------------------------------------------- 


def par(x):
    """음수는 괄호: −3 → (−3)"""
    x = F(x)
    return "(%s)" % fs(x) if x < 0 else fs(x)


def sgn(x):
    """+ −7 대신 − 7"""
    x = F(x)
    return ("− " if x < 0 else "+ ") + fs(abs(x))


def vec(v):
    return "(" + ", ".join(fs(x) for x in v) + ")"


def dot(u, v):
    return sum(F(x) * y for x, y in zip(u, v))


def add(u, v, k=1):
    return tuple(F(x) + k * y for x, y in zip(u, v))


def lc(x, y, a="a", b="b"):
    return poly([(x, a), (y, b)])


def nz_vec(r, lo=-4, hi=4):
    while True:
        v = (r.randint(lo, hi), r.randint(lo, hi))
        if v != (0, 0):
            return v


COS = {60: F(1, 2), 90: F(0), 120: F(-1, 2)}
RT = math.sqrt(3) / 2
SIN = {60: RT, 90: 1.0, 120: RT}


# ------------------------------------------------------------------ 그림
HEX = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]      # 60°씩, 기저 u=(1,0), v=(½, √3/2) 좌표


def hex_xy(l):
    return (l[0] + 0.5 * l[1], RT * l[1])


def hex_svg():
    s, cx, cy = 52, 80, 66
    P = {}
    for i, ch in enumerate("ABCDEF"):
        x, y = hex_xy(HEX[(3 + i) % 6])
        P[ch] = (cx + s * x, cy - s * y)
    P["O"] = (cx, cy)
    poly_ = " ".join("%.1f,%.1f" % P[c] for c in "ABCDEF")
    lab = ""
    for c in "ABCDEF":
        x, y = P[c]
        dx, dy = (x - cx) / s * 13, (y - cy) / s * 13
        lab += '<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle">%s</text>' % (x + dx, y + dy + 4, c)
    lab += '<circle cx="%d" cy="%d" r="2.2" fill="#000"/><text x="%d" y="%d" font-size="11">O</text>' % (cx, cy, cx + 4, cy - 4)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="160" height="132" viewBox="0 0 160 132"><polygon points="%s" fill="none" stroke="#000" stroke-width="1"/>%s</svg>' % (poly_, lab))


def rect_svg(w, h):
    h = max(h, 0.4 * w)                 # 겨냥 그림: 너무 납작하게 그리지 않는다(길이는 문장에 주어짐)
    w = max(w, 0.6 * h)
    k = min(150 / w, 70 / h)
    W, H = w * k, h * k
    ox, oy = 18, 20 + H                 # 위쪽 여백: 점 P 글자가 잘리지 않게
    px = ox + W * 0.62
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><g stroke="#000" stroke-width="1" fill="none">'
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/></g>'
            '<circle cx="%.1f" cy="%.1f" r="2.2"/>'
            '<text x="%.1f" y="%.1f" font-size="11">A</text><text x="%.1f" y="%.1f" font-size="11">B</text><text x="%.1f" y="%.1f" font-size="11">C</text>'
            '<text x="%.1f" y="%.1f" font-size="11">D</text><text x="%.1f" y="%.1f" font-size="11">P</text></svg>'
            % (W + 40, H + 38, W + 40, H + 38, ox, oy - H, W, H, px, oy - H, ox, oy, px, oy - H, ox + W, oy, px, oy - H,
               ox - 12, oy + 12, ox + W + 3, oy + 12, ox + W + 3, oy - H - 2, ox - 12, oy - H - 2, px - 3, oy - H - 5))


# ------------------------------------------------------------------ 선택형
def q1(r):
    a, b = nz_vec(r), nz_vec(r)
    m, n = r.choice([(2, -3), (3, 2), (2, 1), (1, -2), (3, -1), (-2, 3), (2, -1), (3, -2)])
    P = add(tuple(F(m) * x for x in a), b, n)
    ans = P[0] + P[1]
    Pw = add(tuple(F(m) * x for x in a), b, -n)
    ch, k = mcn(r, ans, [Pw[0] + Pw[1], P[0] - P[1], ans + 2, ans - 2, (m + n) * (a[0] + a[1] + b[0] + b[1])])
    prompt = "두 벡터 a = %s, b = %s에 대하여 벡터 %s의 성분이 (p, q)일 때, p + q의 값은?" % (vec(a), vec(b), lc(m, n))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k, why="%s = %s이므로 p + q = %s." % (lc(m, n), vec(P), plain(ans)), topic="벡터의 성분과 연산", level="하")


MAG = []
for _a in itertools.product(range(-5, 6), repeat=2):
    for _b in itertools.product(range(-4, 5), repeat=2):
        if _a == (0, 0) or _b == (0, 0):
            continue
        for _k in (1, -1, 2, -2, 3):
            _v = (_a[0] + _k * _b[0], _a[1] + _k * _b[1])
            _n = _v[0] ** 2 + _v[1] ** 2
            if _n and isqrt(_n) ** 2 == _n and _v[0] and _v[1]:
                MAG.append((_a, _b, _k, isqrt(_n)))


def q2(r):
    a, b, k, L = r.choice(MAG)
    na, nb = a[0] ** 2 + a[1] ** 2, b[0] ** 2 + b[1] ** 2
    v = add(a, b, k)
    ch, kk = mcs(r, S(L), [S.sqrt(na + k * k * nb), S(abs(v[0]) + abs(v[1])), S(L * L), S.sqrt(abs(v[0] - v[1]) ** 2 + 1), S(L + 1)])
    prompt = "두 벡터 a = %s, b = %s에 대하여 |%s|의 값은?" % (vec(a), vec(b), lc(1, k))
    return dict(type="mc", prompt=prompt, choices=ch, answer=kk, why="%s = %s이므로 크기는 √(%s^2 + %s^2) = %d." % (lc(1, k), vec(v), par(v[0]), par(v[1]), L),
                topic="벡터의 크기", level="하")


def q3(r):
    names = "ABCDEF"
    L = {c: HEX[(3 + i) % 6] for i, c in enumerate(names)}
    L["O"] = (0, 0)
    base = r.choice([("A", "B", "A", "F"), ("O", "A", "O", "B"), ("A", "B", "B", "C"), ("O", "B", "O", "C")])
    ba = (L[base[1]][0] - L[base[0]][0], L[base[1]][1] - L[base[0]][1])
    bb = (L[base[3]][0] - L[base[2]][0], L[base[3]][1] - L[base[2]][1])
    det = ba[0] * bb[1] - ba[1] * bb[0]
    assert det != 0
    while True:
        X, Y = r.sample("ABCDEFO", 2)
        t = (L[Y][0] - L[X][0], L[Y][1] - L[X][1])
        x = F(t[0] * bb[1] - t[1] * bb[0], det)
        y = F(ba[0] * t[1] - ba[1] * t[0], det)
        if x.denominator == 1 and y.denominator == 1 and x != 0 and y != 0 and (X + Y) not in (base[0] + base[1], base[2] + base[3]):
            break
    x, y = int(x), int(y)
    assert (x * ba[0] + y * bb[0], x * ba[1] + y * bb[1]) == t
    cand = [(x, y), (y, x), (-x, -y), (x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1), (x + 1, y + 1)]
    seen = []
    for c in cand:
        if c not in seen and c != (0, 0) and (c == (x, y) or len(seen) < 5):
            seen.append(c)
    opts = sorted(seen[:5], key=lambda c: (-c[0], -c[1]))
    shown = [lc(*c) for c in opts]
    assert len(set(shown)) == 5 and opts.count((x, y)) == 1
    prompt = "그림과 같이 정육각형 ABCDEF의 중심을 O라 하자. 벡터 %s = a, 벡터 %s = b라 할 때, 벡터 %s를 a, b로 나타낸 것은?" % (base[0] + base[1], base[2] + base[3], X + Y)
    return dict(type="mc", prompt=prompt, figure=hex_svg(), choices=shown, answer=str(opts.index((x, y)) + 1),
                why="정육각형은 정삼각형 6개로 나뉘므로 같은 방향·같은 크기의 벡터를 찾아 더한다. 벡터 %s = %s." % (X + Y, lc(x, y)),
                topic="벡터의 덧셈과 실수배", level="하")


def q4(r):
    while True:
        a, b, c = nz_vec(r), nz_vec(r), nz_vec(r)
        den = b[0] * c[1] - b[1] * c[0]
        if den == 0:
            continue
        t = F(a[1] * c[0] - a[0] * c[1], den)
        if t == 0 or t.denominator > 3 or abs(t) > 6:
            continue
        v = add(a, b, t)
        if v == (0, 0):
            continue
        break
    assert v[0] * c[1] - v[1] * c[0] == 0
    ch, k = mcn(r, t, [-t, 1 / t, t + 1, t - 1, 2 * t])
    prompt = "세 벡터 a = %s, b = %s, c = %s에 대하여 벡터 a + tb가 벡터 c와 평행할 때, 실수 t의 값은?" % (vec(a), vec(b), vec(c))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="a + tb = (%s, %s)이고 이 벡터가 c의 실수배이므로 (%s) × %s − (%s) × %s = 0에서 t = %s." % (poly([(a[0], ""), (b[0], "t")]), poly([(a[1], ""), (b[1], "t")]),
                     poly([(a[0], ""), (b[0], "t")]), par(c[1]), poly([(a[1], ""), (b[1], "t")]), par(c[0]), plain(t)),
                topic="벡터의 평행", level="중")


def q5(r):
    a, b = nz_vec(r), nz_vec(r)
    p, q, s, t = r.choice([(1, 1, 1, -2), (2, -1, 1, 1), (1, -1, 2, 1), (1, 2, 1, -1), (2, 1, 1, -1), (1, 1, 2, -1)])
    u, v = add(tuple(F(p) * x for x in a), b, q), add(tuple(F(s) * x for x in a), b, t)
    ans = dot(u, v)
    aa, bb, ab = dot(a, a), dot(b, b), dot(a, b)
    assert ans == p * s * aa + (p * t + q * s) * ab + q * t * bb
    ch, k = mcn(r, ans, [p * s * aa + q * t * bb, ans + 2 * ab, ans - 2 * ab, u[0] * v[1] + u[1] * v[0], ans + 1])
    prompt = "두 벡터 a = %s, b = %s에 대하여 (%s)·(%s)의 값은?" % (vec(a), vec(b), lc(p, q), lc(s, t))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="%s = %s, %s = %s이므로 내적은 %s × %s %s %s × %s = %s." % (lc(p, q), vec(u), lc(s, t), vec(v), par(u[0]), par(v[0]), "−" if u[1] < 0 else "+", fs(abs(u[1])), par(v[1]), plain(ans)),
                topic="성분으로 나타낸 내적", level="중")


def q6(r):
    while True:
        p, q, rr = r.randint(1, 6), r.randint(1, 6), r.randint(1, 8)
        x, y = r.choice([(1, 1), (2, 1), (1, 2), (2, -1), (1, -2), (3, 1)])
        ab = F(p * p + q * q - rr * rr, 2)
        N = x * x * p * p + y * y * q * q + 2 * x * y * ab
        if abs(p - q) < rr < p + q and 0 < N <= 80:          # 답이 학교 시험 크기(√80 안쪽)
            break
    assert N > 0
    # 좌표로 검산: a = (p, 0), b = (q cosθ, q sinθ)
    cs = float(ab) / (p * q)
    bx, by = q * cs, q * math.sqrt(1 - cs * cs)
    assert abs(math.hypot(p - bx, by) - rr) < 1e-9 and abs(math.hypot(x * p + y * bx, y * by) - math.sqrt(N)) < 1e-9
    ans = S.sqrt(N)
    ch, k = mcs(r, ans, [S.sqrt(x * x * p * p + y * y * q * q), S.sqrt(abs(x * x * p * p + y * y * q * q - 2 * x * y * ab) or 1), S.sqrt(N + 2 * abs(x * y)),
                         S.sqrt(abs(N - 2 * abs(x * y)) or 3), S(N) if N.denominator == 1 else S(N + 1)])
    prompt = "두 벡터 a, b에 대하여 |a| = %d, |b| = %d, |a − b| = %d일 때, |%s|의 값은?" % (p, q, rr, lc(x, y))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="|a − b|^2 = %d + %d − 2a·b = %d에서 a·b = %s. |%s|^2 = %d·%d + %d·%d %s·(%s) = %s." % (p * p, q * q, rr * rr, plain(ab), lc(x, y), x * x, p * p, y * y, q * q, sgn(2 * x * y), plain(ab), plain(N)),
                topic="내적과 벡터의 크기", level="중")


def q7(r):
    while True:
        p, q = r.randint(1, 5), r.randint(1, 5)
        th = r.choice([60, 120])
        u, w = r.choice([(1, -1), (1, 1), (2, -1), (1, -2), (2, 1)])
        ab = p * q * COS[th]
        den = u * ab + w * q * q
        if den == 0:
            continue
        t = -(u * p * p + w * ab) / den
        if t != 0 and t.denominator <= 6:
            break
    a = (p, 0.0); b = (q * float(COS[th]), q * SIN[th])
    X = (a[0] + float(t) * b[0], a[1] + float(t) * b[1]); Y = (u * a[0] + w * b[0], u * a[1] + w * b[1])
    assert abs(X[0] * Y[0] + X[1] * Y[1]) < 1e-9
    ch, k = mcn(r, t, [-t, 1 / t, t + 1, -(u * p * p - w * ab) / (u * ab + w * q * q) if (u * ab + w * q * q) else t + 2, t - 1, 2 * t])
    prompt = ("두 벡터 a, b에 대하여 |a| = %d, |b| = %d이고 두 벡터 a, b가 이루는 각의 크기가 %d°이다. 두 벡터 a + tb와 %s가 서로 수직일 때, 실수 t의 값은?" % (p, q, th, lc(u, w)))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="a·b = %d × %d × cos %d° = %s. (a + tb)·(%s) = %s = 0에서 t = %s." % (p, q, th, plain(ab), lc(u, w),
                     poly([(u * p * p + w * ab, ""), (u * ab + w * q * q, "t")]), plain(t)),
                topic="벡터의 수직 조건", level="중")


def q8(r):
    while True:
        m, n = r.randint(1, 4), r.randint(1, 4)
        s, t = r.randint(1, 4), r.randint(1, 4)
        if m != n and gcd(m, n) == 1 and gcd(s, t) == 1:
            break
    x = F(s * n, (s + t) * (m + n))
    y = F(s * m, (s + t) * (m + n))
    # 좌표 검산: A(0,0), B(7,1), C(2,5)
    A, B, C = (F(0), F(0)), (F(7), F(1)), (F(2), F(5))
    P = tuple((n * B[i] + m * C[i]) / (m + n) for i in range(2))
    Q = tuple((t * A[i] + s * P[i]) / (s + t) for i in range(2))
    assert all(Q[i] == x * B[i] + y * C[i] for i in range(2))
    ask = r.choice(["x − y", "x + 2y", "2x + y"])
    ans = {"x − y": x - y, "x + 2y": x + 2 * y, "2x + y": 2 * x + y}[ask]
    alt = {"x − y": y - x, "x + 2y": y + 2 * x, "2x + y": 2 * y + x}[ask]
    x2, y2 = F(s * n, t * (m + n)), F(s * m, t * (m + n))
    alt2 = {"x − y": x2 - y2, "x + 2y": x2 + 2 * y2, "2x + y": 2 * x2 + y2}[ask]
    ch, k = mcn(r, ans, [alt, alt2, F(s, s + t), ans + F(1, s + t), ans - F(1, (s + t) * (m + n))])
    prompt = ("삼각형 ABC에서 변 BC를 %d : %d%s 내분하는 점을 P, 선분 AP를 %d : %d%s 내분하는 점을 Q라 하자. 벡터 AQ = x벡터 AB + y벡터 AC일 때, %s의 값은?" % (m, n, ro(n), s, t, ro(t), ask))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="벡터 AP = [[%d/%d]]벡터 AB + [[%d/%d]]벡터 AC, 벡터 AQ = [[%d/%d]]벡터 AP이므로 x = %s, y = %s. %s = %s." % (n, m + n, m, m + n, s, s + t, plain(x), plain(y), ask, plain(ans)),
                topic="위치벡터와 내분점", level="중")


def q9(r):
    w = r.choice([2, 4, 6, 8])
    h = r.randint(1, 6)
    if w == 2 * h:
        h += 1
    ask = r.choice(["min", "sum"])
    mn = F(h * h) - F(w * w, 4)
    mx = F(h * h)
    # 훑어서 확인: P(x, h), 0 ≤ x ≤ w
    vals = [F(i * w, 400) ** 2 - w * F(i * w, 400) + h * h for i in range(401)]
    assert min(vals) == mn and max(vals) == mx
    if ask == "min":
        ans, txt = mn, "최솟값은?"
        wrong = [mx, F(h * h) - F(w * w, 2), -F(w * w, 4), F(h * h) + F(w * w, 4), mn - 1]
    else:
        ans, txt = mn + mx, "최댓값과 최솟값의 합은?"
        wrong = [mx, mn, 2 * mx, mn + mx + F(w * w, 4), F(2 * h * h) - F(w * w, 2)]
    ch, k = mcn(r, ans, wrong)
    prompt = "그림과 같이 %s = %d, %s = %d인 직사각형 ABCD의 변 CD 위를 움직이는 점 P에 대하여 벡터 PA · 벡터 PB의 %s" % (ov("AB"), w, ov("AD"), h, txt)
    return dict(type="mc", prompt=prompt, figure=rect_svg(w, h), choices=ch, answer=k,
                why="A(0, 0), B(%d, 0), P(x, %d) (0 ≤ x ≤ %d)로 놓으면 벡터 PA · 벡터 PB = x^2 − %dx + %d = (x − %d)^2 %s. 최솟값 %s, 최댓값 %s." % (w, h, w, w, h * h, w // 2, sgn(mn), plain(mn), plain(mx)),
                topic="내적의 최대·최소", level="상")


MID = [(x, y) for x in range(-8, 9) for y in range(-8, 9) if (x, y) != (0, 0) and isqrt(x * x + y * y) ** 2 == x * x + y * y and x * x + y * y <= 100]


def mid_pts(r):
    M = r.choice(MID)
    w = nz_vec(r, -3, 3)
    A, B = (M[0] + w[0], M[1] + w[1]), (M[0] - w[0], M[1] - w[1])
    if r.random() < 0.5:
        A, B = B, A
    return M, isqrt(M[0] ** 2 + M[1] ** 2), A, B, w[0] ** 2 + w[1] ** 2


def q10(r):
    M, m, A, B, _ = mid_pts(r)
    rad = r.choice([x for x in range(1, 9) if x != m])
    mx, mn = 2 * (m + rad), 2 * abs(m - rad)
    vals = []
    for i in range(3600):
        th = 2 * math.pi * i / 3600
        P = (rad * math.cos(th), rad * math.sin(th))
        vals.append(math.hypot(A[0] + B[0] - 2 * P[0], A[1] + B[1] - 2 * P[1]))
    assert abs(max(vals) - mx) < 1e-3 and abs(min(vals) - mn) < 1e-3
    ask = r.choice(["max", "sum"])
    if ask == "max":
        ans, txt = mx, "최댓값은?"
        wrong = [m + rad, mn, 2 * m + rad, mx + 2, 2 * rad]
    else:
        ans, txt = mx + mn, "최댓값과 최솟값의 합은?"
        wrong = [mx, (m + rad) + abs(m - rad), mx - mn, 4 * m, 2 * mx]
    ch, k = mcn(r, ans, wrong, lo=0)
    prompt = "좌표평면 위의 두 점 A%s, B%s%s 원 x^2 + y^2 = %d 위를 움직이는 점 P에 대하여 |벡터 PA + 벡터 PB|의 %s" % (pt(*A), pt(*B), wa(B[1]), rad * rad, txt)
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="선분 AB의 중점 M%s에 대하여 벡터 PA + 벡터 PB = 2벡터 PM. OM = %d, 반지름 %d이므로 PM의 최댓값 %d, 최솟값 %d. 답 %d." % (pt(*M), m, rad, m + rad, abs(m - rad), ans),
                topic="벡터의 크기의 최대·최소 (모의고사 변형)", level="상")


def piform(v):
    v = F(v)
    return "π" if v == 1 else fs(v) + "π"


def q11(r):
    while True:
        M, m, A, B, w2 = mid_pts(r)
        rho = r.randint(1, 6)
        k = rho * rho - w2
        if k != 0:
            break
    # 검산: 원 위의 점 몇 개에서 PA·PB = k
    for i in range(8):
        th = 2 * math.pi * i / 8
        P = (M[0] + rho * math.cos(th), M[1] + rho * math.sin(th))
        assert abs((A[0] - P[0]) * (B[0] - P[0]) + (A[1] - P[1]) * (B[1] - P[1]) - k) < 1e-9
    ans = rho * rho
    ch, kk = mcn(r, ans, [abs(k), k + 4 * w2, w2, ans + w2, 4 * ans, ans + 2 * w2], fmt=piform, lo=0)
    prompt = "좌표평면 위의 두 점 A%s, B%s에 대하여 벡터 PA · 벡터 PB = %d%s 만족시키는 점 P가 나타내는 도형의 넓이는?" % (pt(*A), pt(*B), k, eul(k))
    return dict(type="mc", prompt=prompt, choices=ch, answer=kk,
                why="중점 M%s에 대하여 벡터 PA · 벡터 PB = |벡터 PM|^2 − |벡터 MA|^2 = |벡터 PM|^2 − %d = %d이므로 PM = %d인 원. 넓이 %s." % (pt(*M), w2, k, rho, piform(ans)),
                topic="벡터를 이용한 자취 (원)", level="상")


def q12(r):
    while True:
        p, q, s = r.randint(2, 5), r.randint(2, 5), r.randint(2, 7)
        if abs(p - q) < s < p + q and (p, q) != (s, s) and S.sqrt(p * p * q * q - F(s * s - p * p - q * q, 2) ** 2).m <= 60:
            break
    ab = F(s * s - p * p - q * q, 2)
    inner = p * p * q * q - ab * ab
    assert inner > 0
    area = S.sqrt(inner) * F(1, 2)
    # 헤론 공식으로 다시: 변 p, q, |a − b|
    c2 = p * p + q * q - 2 * ab
    assert 16 * area.sq() == 4 * p * p * q * q - (p * p + q * q - c2) ** 2
    ch, k = mcs(r, area, [S.sqrt(inner), S(abs(ab) / 2), S.sqrt(p * p * q * q + ab * ab) * F(1, 2), S(F(p * q, 2)), S.sqrt(inner) * F(1, 4)])
    prompt = "두 벡터 a = 벡터 OA, b = 벡터 OB에 대하여 |a| = %d, |b| = %d, |a + b| = %d일 때, 삼각형 OAB의 넓이는?" % (p, q, s)
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="a·b = (%d − %d − %d) ÷ 2 = %s. 넓이 = ½√(|a|^2|b|^2 − (a·b)^2) = ½√(%s) = %s." % (s * s, p * p, q * q, plain(ab), plain(inner), area.txt()),
                topic="내적과 삼각형의 넓이", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a, b = nz_vec(r, -3, 3), nz_vec(r, -3, 3)
        if a[0] * b[1] - a[1] * b[0] != 0:
            break
    m, n = r.choice([x for x in range(-3, 4) if x]), r.choice([x for x in range(-3, 4) if x])
    c = (m * a[0] + n * b[0], m * a[1] + n * b[1])
    det = a[0] * b[1] - a[1] * b[0]
    mm, nn = F(c[0] * b[1] - c[1] * b[0], det), F(a[0] * c[1] - a[1] * c[0], det)
    assert (mm, nn) == (m, n)
    ans = m + n
    return dict(type="short", prompt="세 벡터 a = %s, b = %s, c = %s에 대하여 c = ma + nb를 만족시키는 실수 m, n에 대하여 m + n의 값을 구하시오." % (vec(a), vec(b), vec(c)),
                answer=str(ans), accept=[str(ans)], why="성분을 비교하면 %s = %d, %s = %d → m = %d, n = %d. m + n = %d." % (poly([(a[0], "m"), (b[0], "n")]), c[0], poly([(a[1], "m"), (b[1], "n")]), c[1], m, n, ans),
                topic="벡터의 성분과 서로 같을 조건", level="중")


def s14(r):
    while True:
        p, q = r.randint(1, 6), r.randint(1, 6)
        th = r.choice([60, 90, 120])
        x, y = r.choice([(1, 1), (1, -1), (2, -1), (1, -2), (2, 1), (1, 2)])
        ab = p * q * COS[th]
        N = x * x * p * p + y * y * q * q + 2 * x * y * ab
        if N > 0 and N.denominator == 1:
            break
    N = int(N)
    L = S.sqrt(N)
    # 역으로 θ 계산 → 유일
    ab2 = F(N - x * x * p * p - y * y * q * q, 2 * x * y)
    assert ab2 == ab and ab2 / (p * q) == COS[th]
    prompt = ("두 벡터 a, b에 대하여 |a| = %d, |b| = %d, |%s| = %s일 때, 두 벡터 a, b가 이루는 각의 크기 θ를 구하시오. (단, 0° ≤ θ ≤ 180°) (풀이 과정을 쓰시오.)" % (p, q, lc(x, y), str(L)))
    return dict(type="essay", prompt=prompt, answer="θ = %d°" % th, accept=["%d°" % th, str(th)], h=48,
                model="|%s|^2 = %s|a|^2 %s %d a·b + %s|b|^2 = %d %s %d a·b + %d = %d에서 a·b = %s. cos θ = a·b ÷ (|a||b|) = %s ÷ %d = %s이므로 θ = %d°."
                      % (lc(x, y), "" if x * x == 1 else x * x, "+" if 2 * x * y > 0 else "−", abs(2 * x * y), "" if y * y == 1 else y * y, x * x * p * p, "+" if 2 * x * y > 0 else "−", abs(2 * x * y), y * y * q * q, N, plain(ab), plain(ab), p * q, plain(COS[th]), th),
                keyPoints=["|%s|^2 전개" % lc(x, y), "a·b = %s" % plain(ab), "cos θ = %s" % plain(COS[th]), "θ = %d°" % th],
                rubric=[{"text": "|%s|^2을 전개하여 식을 세움" % lc(x, y), "points": 3}, {"text": "a·b = %s" % plain(ab), "points": 3},
                        {"text": "cos θ = %s에서 θ = %d°" % (plain(COS[th]), th), "points": 2}],
                topic="내적과 두 벡터가 이루는 각", level="중상")


def s15(r):
    while True:
        p, q = r.randint(2, 6), r.randint(2, 6)
        th = r.choice([60, 90, 120])
        m, n = r.randint(1, 3), r.randint(1, 3)
        if m != n and gcd(m, n) == 1 and S.sqrt(n * n * p * p + m * m * q * q + 2 * m * n * p * q * COS[th]).m <= 60:
            break
    ab = p * q * COS[th]
    N = n * n * p * p + m * m * q * q + 2 * m * n * ab
    L = S.sqrt(F(N, (m + n) ** 2))
    # 좌표 검산
    A = (p, 0.0); B = (q * float(COS[th]), q * SIN[th])
    P = ((n * A[0] + m * B[0]) / (m + n), (n * A[1] + m * B[1]) / (m + n))
    assert abs(math.hypot(*P) - L.val()) < 1e-9
    cx, cy = F(n, m + n), F(m, m + n)
    rep = "벡터 OP = %s벡터 OA + %s벡터 OB" % (fs(cx), fs(cy))
    rep_t = "벡터 OP = %s벡터 OA + %s벡터 OB" % (fs(cx), fs(cy))
    prompt = ("삼각형 OAB에서 %s = %d, %s = %d, ∠AOB = %d°이다. 선분 AB를 %d : %d%s 내분하는 점을 P라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 벡터 OP를 벡터 OA, 벡터 OB로 나타내시오.\n(2) |벡터 OP|를 구하시오." % (ov("OA"), p, ov("OB"), q, th, m, n, ro(n)))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (rep_t, L.txt()), h=60,
                model="(1) 내분점의 위치벡터: %s. (2) 벡터 OA·벡터 OB = %d × %d × cos %d° = %s. |벡터 OP|^2 = [%d^2 × %d + %d^2 × %d + 2 × %d × %d × (%s)] ÷ %d = %s이므로 |벡터 OP| = %s."
                      % (rep_t, p, q, th, plain(ab), n, p * p, m, q * q, m, n, plain(ab), (m + n) ** 2, plain(F(N, (m + n) ** 2)), L.txt()),
                keyPoints=[rep_t, "벡터 OA·벡터 OB = %s" % plain(ab), "|벡터 OP|^2 = %s" % plain(F(N, (m + n) ** 2)), "|벡터 OP| = %s" % L.txt()],
                rubric=[{"text": "(1) %s" % rep_t, "points": 4}, {"text": "벡터 OA·벡터 OB = %s" % plain(ab), "points": 2},
                        {"text": "|벡터 OP|^2 = %s" % plain(F(N, (m + n) ** 2)), "points": 2}, {"text": "(2) |벡터 OP| = %s" % L.txt(), "points": 2}],
                topic="내분점의 위치벡터와 크기", level="상")


def s16(r):
    while True:
        M, m, A, B, w2 = mid_pts(r)
        rad = r.randint(1, 7)
        if rad != m:
            break
    mx, mn = (m + rad) ** 2 - w2, (m - rad) ** 2 - w2
    a, b = A, B
    ab = a[0] * b[0] + a[1] * b[1]
    s2 = math.hypot(a[0] + b[0], a[1] + b[1])
    assert abs(rad * rad + ab + rad * s2 - mx) < 1e-9 and abs(rad * rad + ab - rad * s2 - mn) < 1e-9     # 다른 방법: r^2 + a·b ± r|a + b|
    vals = []
    for i in range(3600):
        th = 2 * math.pi * i / 3600
        P = (rad * math.cos(th), rad * math.sin(th))
        vals.append((A[0] - P[0]) * (B[0] - P[0]) + (A[1] - P[1]) * (B[1] - P[1]))
    assert abs(max(vals) - mx) < 1e-3 and abs(min(vals) - mn) < 1e-3
    prompt = ("좌표평면 위의 두 점 A%s, B%s%s 원 x^2 + y^2 = %d 위를 움직이는 점 P가 있다. 선분 AB의 중점을 M이라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 벡터 PA · 벡터 PB를 |벡터 PM|과 |벡터 MA|를 이용하여 나타내시오.\n(2) 벡터 PA · 벡터 PB의 최댓값과 최솟값을 구하시오." % (pt(*A), pt(*B), wa(B[1]), rad * rad))
    return dict(type="essay", prompt=prompt, answer="(1) 벡터 PA·벡터 PB = |벡터 PM|^2 − |벡터 MA|^2 (2) 최댓값 %d, 최솟값 %d" % (mx, mn), h=72,
                model="(1) 벡터 PA = 벡터 PM + 벡터 MA, 벡터 PB = 벡터 PM + 벡터 MB = 벡터 PM − 벡터 MA이므로 벡터 PA · 벡터 PB = |벡터 PM|^2 − |벡터 MA|^2. "
                      "(2) M%s, |벡터 MA|^2 = %d. OM = %d, 반지름 %d이므로 %d ≤ PM ≤ %d. 최댓값 %d^2 − %d = %d, 최솟값 %d^2 − %d = %d."
                      % (pt(*M), w2, m, rad, abs(m - rad), m + rad, m + rad, w2, mx, abs(m - rad), w2, mn),
                keyPoints=["벡터 PA·벡터 PB = |벡터 PM|^2 − |벡터 MA|^2", "M%s, |벡터 MA|^2 = %d" % (pt(*M), w2), "%d ≤ PM ≤ %d" % (abs(m - rad), m + rad), "최댓값 %d, 최솟값 %d" % (mx, mn)],
                rubric=[{"text": "(1) 벡터 PB = 벡터 PM − 벡터 MA 로 바꿈", "points": 2},
                        {"text": "(1) 벡터 PA · 벡터 PB = |벡터 PM|^2 − |벡터 MA|^2", "points": 3},
                        {"text": "(2) 중점 M%s과 |벡터 MA|^2 = %d" % (pt(*M), w2), "points": 2},
                        {"text": "(2) PM의 범위 %d ≤ PM ≤ %d (OM = %d)" % (abs(m - rad), m + rad, m), "points": 3},
                        {"text": "(2) 최댓값 %d" % mx, "points": 2}, {"text": "(2) 최솟값 %d" % mn, "points": 2}],
                topic="내적의 최대·최소 (원 위의 점)", level="최상")



import re as _re
_VW = _re.compile(r"벡터 ([A-Z][A-Z′]?)(?![A-Za-z])")
_VL = _re.compile(r"(?:(?<=[\s(|·,=+−\-\d\]tmnxyk])|^)([abc])(?![A-Za-z{}′])")


def vectxt(s):
    """'벡터 AB' → vec{AB}, 벡터 문자 a, b, c → vec{a} (학교 시험지처럼 글자 위 화살표)"""
    s = _VW.sub(lambda m: "vec{%s}" % m.group(1), s)
    return _VL.sub(lambda m: "vec{%s}" % m.group(1), s)


def vecfix(g):
    def w(r):
        it = g(r)
        for k in ("prompt", "why", "model", "answer"):
            if isinstance(it.get(k), str):
                it[k] = vectxt(it[k])
        for k in ("choices", "keyPoints"):
            if k in it:
                it[k] = [vectxt(x) for x in it[k]]
        for x in it.get("rubric", []):
            x["text"] = vectxt(x["text"])
        return it
    w.__name__ = g.__name__
    return w


GEN = [vecfix(g) for g in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]]
if __name__ == "__main__":
    run(META, GEN)
