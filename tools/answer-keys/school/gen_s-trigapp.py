#!/usr/bin/env python3
"""대수-04 「삼각함수의 활용」(s-trigapp) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 15).
삼각방정식·부등식, 사인법칙, 코사인법칙, 삼각형의 넓이."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math

META = dict(unit="s-trigapp", tag="대수-04", title="삼각함수의 활용", grade="대수")

M = "−"
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def num(x):
    return fs(x).replace("-", M)


def sqf(n):
    """n = k^2 × s (s는 제곱 인수 없음) → (k, s)"""
    k, s = 1, n
    d = 2
    while d * d <= s:
        while s % (d * d) == 0:
            s //= d * d; k *= d
        d += 1
    return k, s


class Rad:
    """c × √s (c 유리수, s 제곱 인수 없는 자연수)"""
    def __init__(self, c, s=1):
        c = F(c)
        if c == 0:
            s = 1
        else:
            if isinstance(s, F):
                # √(p/q) = √(pq)/q
                c, s = c / s.denominator, s.numerator * s.denominator
            k, s = sqf(int(s))
            c *= k
        self.c, self.s = c, s

    def __mul__(self, o):
        o = o if isinstance(o, Rad) else Rad(o)
        return Rad(self.c * o.c, self.s * o.s)
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, Rad) else Rad(o)
        return Rad(self.c / (o.c * o.s), self.s * o.s)

    def __neg__(self):
        return Rad(-self.c, self.s)

    def __eq__(self, o):
        o = o if isinstance(o, Rad) else Rad(o)
        return (self.c, self.s) == (o.c, o.s)

    def __hash__(self):
        return hash((self.c, self.s))

    def __lt__(self, o):
        return float(self) < float(o)

    def __float__(self):
        return float(self.c) * math.sqrt(self.s)

    def sq(self):
        return self.c * self.c * self.s

    def show(self):
        c, s = self.c, self.s
        if s == 1:
            return num(c)
        sg = M if c < 0 else ""
        c = abs(c)
        top = ("" if c.numerator == 1 else str(c.numerator)) + "√{%d}" % s
        return sg + (top if c.denominator == 1 else "[[%s/%d]]" % (top, c.denominator))

    def plain(self):
        c, s = self.c, self.s
        if s == 1:
            return plain(c)
        sg = "-" if c < 0 else ""
        c = abs(c)
        top = ("" if c.numerator == 1 else str(c.numerator)) + "√%d" % s
        return sg + (top if c.denominator == 1 else "%s/%d" % (top, c.denominator))


def sqrtR(n):
    """√n (n 유리수 ≥ 0)"""
    return Rad(1, F(n)) if F(n).denominator > 1 else Rad(1, int(n))


SIN = {30: Rad(F(1, 2)), 45: Rad(F(1, 2), 2), 60: Rad(F(1, 2), 3), 90: Rad(1), 120: Rad(F(1, 2), 3), 135: Rad(F(1, 2), 2), 150: Rad(F(1, 2))}
COS = {30: Rad(F(1, 2), 3), 45: Rad(F(1, 2), 2), 60: Rad(F(1, 2)), 90: Rad(0), 120: Rad(F(-1, 2)), 135: Rad(F(-1, 2), 2), 150: Rad(F(-1, 2), 3)}
for _d, _v in SIN.items():
    assert math.isclose(float(_v), math.sin(math.radians(_d)))
    assert math.isclose(float(COS[_d]), math.cos(math.radians(_d)), abs_tol=1e-12)


def pis(c):
    c = F(c)
    if c == 0:
        return "0"
    sg = M if c < 0 else ""
    c = abs(c)
    p, q = c.numerator, c.denominator
    top = ("π" if p == 1 else "%dπ" % p)
    return sg + (top if q == 1 else "[[%s/%d]]" % (top, q))


def pplain(c):
    c = F(c)
    p, q = abs(c.numerator), c.denominator
    top = "π" if p == 1 else "%dπ" % p
    return ("-" if c < 0 else "") + (top if q == 1 else "%s/%d" % (top, q))


def mcR(r, ans, wrong):
    """Rad 보기: 양수만, 서로 다른 5개"""
    seen, opts = {ans}, [ans]
    for w in wrong:
        if len(opts) == 5:
            break
        if w not in seen and float(w) > 0:
            seen.add(w); opts.append(w)
    k = 1
    while len(opts) < 5:
        for c in (Rad(ans.c + k, ans.s), Rad(ans.c * (k + 1), ans.s)):
            if len(opts) < 5 and c not in seen and float(c) > 0:
                seen.add(c); opts.append(c)
        k += 1
    opts.sort(key=float)
    shown = [o.show() for o in opts]
    assert len(set(shown)) == 5 and opts.count(ans) == 1
    return shown, str(opts.index(ans) + 1)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        A, B = r.sample([30, 45, 60, 120, 135], 2)
        if A + B >= 180:
            continue
        a = r.randint(2, 12)
        b = Rad(a) * SIN[B] / SIN[A]
        if b == Rad(a):
            continue
        wrong = [Rad(a) * SIN[A] / SIN[B], Rad(a) * SIN[B], Rad(a) / SIN[B], Rad(a) * SIN[A], Rad(2 * a) * SIN[B] / SIN[A], Rad(a) * SIN[B] / SIN[A] / 2]
        if len({x for x in wrong if x != b}) >= 4:
            break
    assert math.isclose(float(b), a * math.sin(math.radians(B)) / math.sin(math.radians(A)))
    ch, an = mcR(r, b, wrong)
    prompt = "삼각형 ABC에서 BC = %d, A = %d°, B = %d°일 때, 선분 CA의 길이는?" % (a, A, B)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="사인법칙 [[a/sin A]] = [[b/sin B]]에서 b = [[%d sin %d°/sin %d°]] = %s." % (a, B, A, b.plain()), topic="사인법칙", level="하")


def q2(r):
    while True:
        a, b = r.sample(range(2, 11), 2)
        C = r.choice([60, 120])
        c2 = a * a + b * b - 2 * a * b * COS[C].c
        c = sqrtR(c2)
        other = sqrtR(a * a + b * b + 2 * a * b * COS[C].c)
        wrong = [other, sqrtR(a * a + b * b), Rad(abs(a - b)) if C == 60 else Rad(a + b), sqrtR(a * a + b * b - a * b * COS[C].c), sqrtR(abs(a * a - b * b) + a * b) if a != b else Rad(a)]
        if len({x for x in wrong if x != c and float(x) > 0}) >= 4:
            break
    assert math.isclose(float(c) ** 2, a * a + b * b - 2 * a * b * math.cos(math.radians(C)))
    ch, an = mcR(r, c, wrong)
    prompt = "삼각형 ABC에서 BC = %d, CA = %d, C = %d°일 때, 선분 AB의 길이는?" % (a, b, C)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="코사인법칙 c^2 = a^2 + b^2 − 2ab cos C = %d + %d − 2 × %d × %d × (%s) = %s → c = %s." % (a * a, b * b, a, b, plain(COS[C].c), plain(c2), c.plain()),
                topic="코사인법칙", level="하")


VALS = [("[[1/2]]", 0.5), ("[[√{2}/2]]", math.sqrt(2) / 2), ("[[√{3}/2]]", math.sqrt(3) / 2), ("−[[1/2]]", -0.5), ("−[[√{2}/2]]", -math.sqrt(2) / 2), ("−[[√{3}/2]]", -math.sqrt(3) / 2)]
TVALS = [("1", 1.0), ("√{3}", math.sqrt(3)), ("[[√{3}/3]]", math.sqrt(3) / 3), ("−1", -1.0), ("−√{3}", -math.sqrt(3))]


def q3(r):
    fn = r.choice(["sin", "cos", "tan"])
    b = r.choice([1, 2])
    vs, vv = r.choice(TVALS if fn == "tan" else VALS)
    f = {"sin": math.sin, "cos": math.cos, "tan": math.tan}[fn]
    sols = []
    for k in range(48):     # x = kπ/24, 0 ≤ x < 2π : 모든 해가 이 격자 위에 있다
        x = k * math.pi / 24
        if fn == "tan" and abs(math.cos(b * x)) < 1e-9:
            continue
        if abs(f(b * x) - vv) < 1e-9:
            sols.append(F(k, 24))
    # 격자 밖에 해가 없는지: 촘촘한 표본에서 부호 변화 수와 비교
    N = 48000; cnt = 0
    g = lambda x: (math.sin(b * x) - vv * math.cos(b * x)) if fn == "tan" else f(b * x) - vv
    for i in range(N):
        x1, x2 = 2 * math.pi * i / N + 1e-7, 2 * math.pi * (i + 1) / N + 1e-7
        if g(x1) * g(x2) < 0:
            cnt += 1
    assert cnt == len(sols) and len(sols) >= 2, (fn, b, vs, sols, cnt)
    ans = sum(sols)
    half = sum(s for s in sols if s < 1)
    wrong = [half, ans + 1, ans - 1, 2 * ans, ans / 2, ans + F(1, 2)]
    ch, an = mc(r, ans, wrong, fmt=pis, lo=0)
    eq = "%s %s = %s" % (fn, "x" if b == 1 else "2x", vs)
    return dict(type="mc", prompt="0 ≤ x < 2π에서 방정식 %s의 모든 해의 합은?" % eq, choices=ch, answer=an,
                why="해는 x = %s이므로 합은 %s." % (", ".join(pplain(s) for s in sols), pplain(ans)), topic="삼각방정식", level="하")


def q4(r):
    while True:
        kind = r.choice(["sin>", "sin<", "cos<", "cos<"])
        vs, vv = r.choice(VALS)
        if kind == "sin>" and vv < 0 or kind == "sin<" and vv > 0:
            continue
        break
    if kind == "sin>":
        al = math.asin(vv); be = math.pi - al
        f = lambda x: math.sin(x) > vv; txt = "sin x > %s" % vs
    elif kind == "sin<":
        al = math.pi - math.asin(vv); be = 2 * math.pi + math.asin(vv)
        f = lambda x: math.sin(x) < vv; txt = "sin x < %s" % vs
    else:
        al = math.acos(vv); be = 2 * math.pi - al
        f = lambda x: math.cos(x) < vv; txt = "cos x < %s" % vs
    A = F(al / math.pi).limit_denominator(12); B = F(be / math.pi).limit_denominator(12)
    assert math.isclose(float(A) * math.pi, al) and math.isclose(float(B) * math.pi, be)
    for i in range(1, 2400):
        x = 2 * math.pi * i / 2400
        if min(abs(x - al), abs(x - be)) < 1e-6:
            continue
        assert f(x) == (al < x < be), (txt, x)
    ask = r.choice(["β − α", "α + β"])
    ans = B - A if ask == "β − α" else A + B
    other = A + B if ask == "β − α" else B - A
    wrong = [other, 2 - ans if 0 < 2 - ans else ans + F(1, 3), ans + F(1, 6), ans - F(1, 6), ans + F(1, 3), ans / 2]
    ch, an = mc(r, ans, wrong, fmt=pis, lo=0)
    prompt = "0 ≤ x < 2π에서 부등식 %s의 해가 α < x < β일 때, %s의 값은?" % (txt, ask)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="그래프와 직선 y = %s의 교점을 보면 α = %s, β = %s. %s = %s." % (vs.replace("[[", "").replace("]]", "").replace("{", "").replace("}", ""), pplain(A), pplain(B), ask, pplain(ans)),
                topic="삼각부등식", level="중")


def cyclic_ok(sides, R):
    """반지름 R인 원에 네 현을 차례로 이어 붙여 닫히는지(중심이 안/밖 두 경우)"""
    g = [2 * math.asin(min(1.0, x / (2 * R))) for x in sides]
    if math.isclose(sum(g), 2 * math.pi, rel_tol=1e-9):
        return True
    m = max(g)
    return math.isclose(sum(g) - m, m, rel_tol=1e-9)


def tri_ok(p, q, s):
    return p + q > s and q + s > p and s + p > q


def q5(r):
    while True:
        p, q, s = r.randint(2, 9), r.randint(2, 9), r.randint(2, 9)
        if not tri_ok(p, q, s) or len({p, q, s}) < 3 or math.gcd(math.gcd(p, q), s) != 1:
            continue
        which = r.choice("ABC")
        sides = {"A": p, "B": q, "C": s}
        o = [x for x in "ABC" if x != which]
        x, y, z = sides[o[0]], sides[o[1]], sides[which]
        ans = F(x * x + y * y - z * z, 2 * x * y)
        if ans == 0:
            continue
        wrong = [-ans, F(x * x + y * y - z * z, x * y), F(x * x + z * z - y * y, 2 * x * z), F(z * z - x * x - y * y, 2 * x * y) + F(1, 2 * x * y), F(x * x + y * y + z * z, 2 * x * y)]
        break
    ang = math.acos(float(ans))
    # 사인법칙 비로 검산: 변 p, q, s인 삼각형에서 각을 직접 계산
    assert math.isclose(math.cos(ang), (x * x + y * y - z * z) / (2 * x * y))
    ch, an = mc(r, ans, wrong, fmt=num, lo=-1, hi=1)
    prompt = "삼각형 ABC에서 sin A : sin B : sin C = %d : %d : %d일 때, cos %s의 값은?" % (p, q, s, which)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="사인법칙에서 a : b : c = %d : %d : %d. 세 변을 %dk, %dk, %dk로 놓고 코사인법칙: cos %s = [[%d + %d − %d/2 × %d × %d]] = %s." % (
                    p, q, s, p, q, s, which, x * x, y * y, z * z, x, y, plain(ans)), topic="사인법칙과 코사인법칙", level="중")


def q6(r):
    while True:
        shape = r.choice(["삼각형", "평행사변형"])
        th = r.choice([30, 45, 60, 120, 135, 150])
        a, b = r.randint(2, 12), r.randint(2, 12)
        if shape == "삼각형":
            S = Rad(F(a * b, 2)) * SIN[th]
            wrong = [Rad(a * b) * SIN[th], Rad(F(a * b, 2)) * Rad(abs(COS[th].c), COS[th].s), Rad(F(a * b, 4)) * SIN[th], Rad(F(a * b, 2)), Rad(a * b) * Rad(abs(COS[th].c), COS[th].s)]
            prompt = "삼각형 ABC에서 AB = %d, AC = %d, A = %d°일 때, 삼각형 ABC의 넓이는?" % (a, b, th)
            why = "넓이 = [[1/2]] × %d × %d × sin %d° = %s." % (a, b, th, S.plain())
        else:
            S = Rad(a * b) * SIN[th]
            wrong = [Rad(F(a * b, 2)) * SIN[th], Rad(a * b) * Rad(abs(COS[th].c), COS[th].s), Rad(2 * a * b) * SIN[th], Rad(a * b), Rad(F(a * b, 2)) * Rad(abs(COS[th].c), COS[th].s)]
            prompt = "평행사변형 ABCD에서 AB = %d, AD = %d, A = %d°일 때, 평행사변형 ABCD의 넓이는?" % (a, b, th)
            why = "넓이 = %d × %d × sin %d° = %s." % (a, b, th, S.plain())
        if len({w for w in wrong if w != S}) >= 4:
            break
    assert math.isclose(float(S), (0.5 if shape == "삼각형" else 1) * a * b * math.sin(math.radians(th)))
    ch, an = mcR(r, S, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="삼각형과 사각형의 넓이", level="중")


BOGI_T = ["a cos B = b cos A이면 a = b이다.", "sin^2 A = sin^2 B + sin^2 C이면 A = 90°이다.", "a = 2b cos C이면 b = c이다.",
          "sin A > sin B이면 A > B이다.", "a^2 > b^2 + c^2이면 A는 둔각이다.", "외접원의 반지름의 길이를 R라 하면 a = 2R sin A이다."]
BOGI_F = ["A = 2B이면 a = 2b이다.", "a cos A = b cos B이면 a = b이다.", "a^2 > b^2 + c^2이면 A는 예각이다.",
          "외접원의 반지름의 길이를 R라 하면 a = R sin A이다.", "sin A + sin B = sin C인 삼각형이 있다.", "a : b : c = A : B : C이다."]


def q7(r):
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    tp, fp = r.sample(BOGI_T, 3), r.sample(BOGI_F, 3)
    lines = [(tp if t else fp)[i] for i, t in enumerate(truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="삼각형 ABC에서 세 변 BC, CA, AB의 길이를 각각 a, b, c라 할 때, 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=str(opts.index(key) + 1),
                why="사인법칙(a = 2R sin A)과 코사인법칙으로 변의 관계로 바꾸어 확인한다(반례: 30°, 60°, 90°인 삼각형 등).", topic="사인법칙과 코사인법칙의 성질", level="중")


TRI60 = []
for _a in range(2, 17):
    for _b in range(_a + 1, 17):
        for _sg, _ang in ((-1, 60), (1, 120)):
            _c2 = _a * _a + _b * _b + _sg * _a * _b
            _c = math.isqrt(_c2)
            if _c * _c == _c2 and _c not in (_a, _b):
                TRI60.append((_a, _b, _c, _ang))


def q8(r):
    a, b, c, ang = r.choice(TRI60)
    S = Rad(F(a * b, 4), 3)
    # 헤론의 공식으로 다시 계산
    s = F(a + b + c, 2)
    assert S.sq() == s * (s - a) * (s - b) * (s - c)
    sides = [a, b, c]
    r.shuffle(sides)
    ch, an = mcR(r, S, [Rad(F(a * b, 2), 3), Rad(F(a * b, 4)), Rad(F(a * c, 4), 3), Rad(F(b * c, 4), 3), Rad(F(a * b, 2))])
    prompt = "세 변의 길이가 %d, %d, %d인 삼각형의 넓이는?" % tuple(sides)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="길이 %d인 변의 대각을 θ라 하면 cos θ = [[%d + %d − %d/2 × %d × %d]] = %s, θ = %d°. 넓이 = [[1/2]] × %d × %d × sin %d° = %s." % (
                    c, a * a, b * b, c * c, a, b, plain(F(a * a + b * b - c * c, 2 * a * b)), ang, a, b, ang, S.plain()),
                topic="코사인법칙과 삼각형의 넓이", level="중")


def q9(r):
    kind = r.choice(["sin", "cos"])
    a = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    # cos^2 x + a sin x + b = 0 → b = s^2 − a s − 1 (s = sin x, −1 ≤ s ≤ 1)
    g = lambda s: s * s - a * s - 1
    v = F(a, 2)
    lo = g(v) if abs(v) <= 1 else min(g(F(-1)), g(F(1)))
    hi = max(g(F(-1)), g(F(1)))
    ints = [b for b in range(-20, 21) if lo <= b <= hi]
    ans = len(ints)
    ss = [g(F(i, 1000)) for i in range(-1000, 1001)]
    assert min(ss) == lo and max(ss) == hi
    endp = [b for b in range(-20, 21) if min(g(F(-1)), g(F(1))) <= b <= hi]
    ch, an = mc(r, ans, [len(endp), ans + 1, ans - 1, ans + 2, len([b for b in range(-20, 21) if lo < b < hi])], fmt=str, lo=0)
    sq, lin = ("cos", "sin") if kind == "sin" else ("sin", "cos")
    prompt = "x에 대한 방정식 %s^2 x %s %s x + k = 0이 실근을 갖도록 하는 정수 k의 개수는?" % (sq, "+" if a > 0 else "−", (str(abs(a)) if abs(a) != 1 else "") + lin)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%s x = t (−1 ≤ t ≤ 1)로 놓으면 k = t^2 %s %st − 1. 이 함수의 범위는 %s ≤ k ≤ %s이므로 정수 k는 %d개." % (
                    lin, "−" if a > 0 else "+", str(abs(a)) if abs(a) != 1 else "", plain(lo), plain(hi), ans),
                topic="삼각방정식의 실근 조건", level="상")


CYC = []
for _p in range(2, 10):
    for _q in range(2, 10):
        for _r in range(2, 10):
            for _s in range(2, 10):
                cb = F(_p * _p + _q * _q - _r * _r - _s * _s, 2 * (_p * _q + _r * _s))
                if not (-1 < cb < 1) or cb == 0:
                    continue
                ac2 = _p * _p + _q * _q - 2 * _p * _q * cb
                if ac2.denominator != 1:
                    continue
                CYC.append((_p, _q, _r, _s, cb, ac2))


def q10(r):
    p, q, s_, t, cb, ac2 = r.choice(CYC)
    AC = sqrtR(ac2)
    # 다른 방법: 삼각형 ACD 쪽 코사인법칙(cos D = −cos B)
    assert s_ * s_ + t * t + 2 * s_ * t * cb == ac2
    # 좌표로 검산: 외접원 위에 실제로 놓아 본다
    B = math.acos(float(cb))
    R = math.sqrt(float(ac2)) / (2 * math.sin(B))
    assert cyclic_ok((p, q, s_, t), R), (p, q, s_, t)
    wrong = [sqrtR(p * p + q * q), sqrtR(s_ * s_ + t * t), sqrtR(p * p + q * q + 2 * p * q * cb) if p * p + q * q + 2 * p * q * cb > 0 else Rad(p + q), sqrtR(abs(p * p + q * q - s_ * s_ - t * t)) if p * p + q * q != s_ * s_ + t * t else Rad(p), Rad(p + q - 1)]
    ch, an = mcR(r, AC, wrong)
    prompt = "원에 내접하는 사각형 ABCD에서 AB = %d, BC = %d, CD = %d, DA = %d일 때, 선분 AC의 길이는?" % (p, q, s_, t)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="B + D = 180°이므로 cos D = −cos B. 삼각형 ABC, ACD에서 AC^2 = %d − %d cos B = %d + %d cos B → cos B = %s, AC^2 = %s, AC = %s." % (
                    p * p + q * q, 2 * p * q, s_ * s_ + t * t, 2 * s_ * t, plain(cb), plain(ac2), AC.plain()),
                topic="원에 내접하는 사각형과 코사인법칙(모의고사 변형)", level="상")


def q11(r):
    while True:
        b, c = r.sample(range(2, 11), 2)
        A = r.choice([60, 120])
        a2 = b * b + c * c - 2 * b * c * COS[A].c
        a = sqrtR(a2)
        R = a / (2 * SIN[A])
        a2w = b * b + c * c + 2 * b * c * COS[A].c
        wrong = [sqrtR(a2w) / (2 * SIN[A]), a / SIN[A], a, a / 2, sqrtR(b * b + c * c) / (2 * SIN[A])]
        if len({w for w in wrong if w != R}) >= 4:
            break
    assert math.isclose(float(R), math.sqrt(b * b + c * c - 2 * b * c * math.cos(math.radians(A))) / (2 * math.sin(math.radians(A))))
    ch, an = mcR(r, R, wrong)
    prompt = "삼각형 ABC에서 AB = %d, AC = %d, A = %d°일 때, 삼각형 ABC의 외접원의 반지름의 길이는?" % (c, b, A)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="BC^2 = %d + %d − 2 × %d × %d × cos %d° = %s, BC = %s. 사인법칙 [[BC/sin A]] = 2R에서 R = %s." % (b * b, c * c, b, c, A, plain(a2), a.plain(), R.plain()),
                topic="사인법칙과 코사인법칙", level="상")


SIN12 = {0: F(0), 1: F(1, 2), 3: F(1), 5: F(1, 2), 6: F(0), 7: F(-1, 2), 9: F(-1), 11: F(-1, 2)}
COS12 = {0: F(1), 2: F(1, 2), 3: F(0), 4: F(-1, 2), 6: F(-1), 8: F(-1, 2), 9: F(0), 10: F(1, 2)}


def q12(r):
    while True:
        kind = r.choice(["sin", "cos"])
        s1 = r.choice([F(-1), F(-1, 2), F(0), F(1, 2), F(1)])
        s2 = r.choice([F(-1), F(-1, 2), F(1, 2), F(1), F(2), F(-2), F(3, 2), F(3)])
        if s1 == s2:
            continue
        # A t^2 + B t + C = 0, 두 근 s1, s2 → 정수 계수
        den = s1.denominator * s2.denominator
        A_ = den; B_ = -(s1 + s2) * den; C_ = s1 * s2 * den
        if B_.denominator != 1 or C_.denominator != 1:
            continue
        A_, B_, C_ = int(A_), int(B_), int(C_)
        g = math.gcd(math.gcd(A_, abs(B_)), abs(C_))
        A_, B_, C_ = A_ // g, B_ // g, C_ // g
        break
    # sin 꼴이면 A sin^2 x = A − A cos^2 x 로 바꾸어 문제에 쓴다
    tbl = SIN12 if kind == "sin" else COS12
    sols = [F(k, 6) for k in range(12) if k in tbl and A_ * tbl[k] ** 2 + B_ * tbl[k] + C_ == 0]
    ans = sum(sols)
    assert sols
    other = "cos" if kind == "sin" else "sin"
    # 문제식: −A other^2 x + B kind x + (A + C) = 0
    a2, a1, a0 = -A_, B_, A_ + C_
    if a2 < 0:
        a2, a1, a0 = -a2, -a1, -a0
    f = lambda x: a2 * (math.cos(x) if kind == "sin" else math.sin(x)) ** 2 + a1 * (math.sin(x) if kind == "sin" else math.cos(x)) + a0
    # 수치 검산: 해 개수
    N = 72000; roots = 0
    xs = [2 * math.pi * i / N + 1e-7 for i in range(N + 1)]
    for x1, x2 in zip(xs, xs[1:]):
        if f(x1) * f(x2) < 0:
            roots += 1
    tangent = [s for s in sols if abs(tbl[int(s * 6)]) == 1]
    assert roots + len(tangent) == len(sols), (roots, sols)
    def term(c, body, first=False):
        if c == 0:
            return ""
        a = abs(c)
        t = ("" if a == 1 and body else str(a)) + body
        return ((M if c < 0 else "") + t) if first else ((" − " if c < 0 else " + ") + t)
    eq = term(a2, "%s^2 x" % other, True) + term(a1, "%s x" % kind) + term(a0, "") + " = 0"
    wrong = [ans + 1, ans - F(1, 2), ans / 2, ans + F(1, 2), 2 * ans, ans + 2]
    ch, an = mc(r, ans, wrong, fmt=pis, lo=0)
    return dict(type="mc", prompt="0 ≤ x < 2π에서 방정식 %s의 모든 해의 합은?" % eq, choices=ch, answer=an,
                why="%s^2 x = 1 − %s^2 x로 바꾸면 %s x에 대한 이차방정식이 되고, %s x = %s (−1 ≤ %s x ≤ 1인 것만). 해 x = %s, 합 %s." % (
                    other, kind, kind, kind, " 또는 ".join(plain(v) for v in (s1, s2) if -1 <= v <= 1), kind, ", ".join(pplain(s) for s in sols), pplain(ans)),
                topic="삼각함수가 포함된 이차방정식(모의고사 변형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a, b, c = r.randint(2, 12), r.randint(2, 12), r.randint(2, 12)
        if not tri_ok(a, b, c) or len({a, b, c}) < 2:
            continue
        p, q, s = a + b, b + c, c + a
        g = math.gcd(math.gcd(p, q), s)
        if (p + q + s) // g > 40:
            continue
        p, q, s = p // g, q // g, s // g
        L = max(a, b, c)
        others = sorted([a, b, c])[:2]
        ans = F(others[0] ** 2 + others[1] ** 2 - L * L, 2 * others[0] * others[1])
        break
    # 비만 주어졌을 때 다시 풀기: a+b+c = (p+q+s)/2 · k
    tot = F(p + q + s, 2)
    a2, b2, c2 = tot - q, tot - s, tot - p
    assert sorted([a2 / a, b2 / b, c2 / c]) == [a2 / a] * 3
    prompt = "삼각형 ABC에서 세 변 BC, CA, AB의 길이를 각각 a, b, c라 하자. (a + b) : (b + c) : (c + a) = %d : %d : %d일 때, 삼각형 ABC의 가장 큰 내각의 크기를 θ라 하자. cos θ의 값을 구하시오." % (p, q, s)
    return dict(type="short", prompt=prompt, answer=plain(ans), accept=[num(ans), plain(ans)],
                why="a + b = %dk, b + c = %dk, c + a = %dk에서 a + b + c = %sk → a : b : c = %s : %s : %s. 가장 긴 변의 대각이 θ: cos θ = %s." % (
                    p, q, s, plain(tot), plain(a2), plain(b2), plain(c2), plain(ans)),
                topic="사인법칙·코사인법칙", level="중")


HERON = []
for _a in range(3, 31):
    for _b in range(_a, 31):
        for _c in range(_b, 31):
            if _a + _b <= _c:
                continue
            _s = F(_a + _b + _c, 2)
            _S2 = _s * (_s - _a) * (_s - _b) * (_s - _c)
            if _S2.denominator == 1 and math.isqrt(int(_S2)) ** 2 == int(_S2) and _a * _a + _b * _b != _c * _c and len({_a, _b, _c}) == 3:
                HERON.append((_a, _b, _c))


def s14(r):
    sides = list(r.choice(HERON))
    r.shuffle(sides)
    a, b, c = sides
    cosA = F(b * b + c * c - a * a, 2 * b * c)
    sin2 = 1 - cosA * cosA
    sA = F(math.isqrt(sin2.numerator), math.isqrt(sin2.denominator))
    assert sA * sA == sin2 and sA > 0
    S = F(b * c, 2) * sA
    rin = 2 * S / (a + b + c)
    s_ = F(a + b + c, 2)
    assert S * S == s_ * (s_ - a) * (s_ - b) * (s_ - c)
    prompt = "삼각형 ABC에서 BC = %d, CA = %d, AB = %d일 때, 삼각형 ABC의 넓이 S와 내접원의 반지름의 길이 r를 구하시오. (풀이 과정을 쓰시오.)" % (a, b, c)
    model = ("코사인법칙에서 cos A = [[%d^2 + %d^2 − %d^2/2 × %d × %d]] = %s. sin A > 0이므로 sin A = √{1 − (%s)^2} = %s. "
             "S = [[1/2]] × %d × %d × %s = %s. 또 S = [[1/2]]r(a + b + c) = [[%d/2]]r이므로 r = %s.") % (b, c, a, b, c, plain(cosA), plain(cosA), plain(sA), b, c, plain(sA), plain(S), a + b + c, plain(rin))
    return dict(type="essay", prompt=prompt, answer="S = %s, r = %s" % (plain(S), plain(rin)), h=48, model=model,
                keyPoints=["cos A = %s" % plain(cosA), "sin A = %s" % plain(sA), "S = %s" % plain(S), "r = %s" % plain(rin)],
                rubric=[{"text": "코사인법칙으로 cos A = %s (다른 각도 가능)" % plain(cosA), "points": 2}, {"text": "sin A = %s" % plain(sA), "points": 2},
                        {"text": "넓이 S = %s" % plain(S), "points": 2}, {"text": "내접원의 반지름 r = %s" % plain(rin), "points": 2}],
                topic="코사인법칙과 삼각형의 넓이·내접원", level="중상")


def s15(r):
    while True:
        B = r.choice([60, 120])
        a, c = r.randint(2, 12), r.randint(2, 12)
        b2 = a * a + c * c - 2 * a * c * COS[B].c
        if b2.denominator != 1 or b2 <= a * a:
            continue
        b2 = int(b2)
        # c에 대한 이차방정식 c^2 − 2a cosB c + (a^2 − b^2) = 0 의 양의 근이 하나뿐인지
        k1 = -2 * a * COS[B].c
        D = k1 * k1 - 4 * (a * a - b2)
        rts = [(-k1 + sg * math.sqrt(D)) / 2 for sg in (1, -1)]
        pos = [x for x in rts if x > 1e-9]
        if len(pos) != 1 or not math.isclose(pos[0], c):
            continue
        break
    bR = sqrtR(b2)
    S = Rad(F(a * c, 4), 3)
    assert math.isclose(float(S), 0.5 * a * c * math.sin(math.radians(B)))
    sg = "−" if B == 60 else "+"
    prompt = ("삼각형 ABC에서 BC = %d, CA = %s, B = %d°일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 선분 AB의 길이를 구하시오.\n(2) 삼각형 ABC의 넓이를 구하시오.") % (a, bR.show(), B)
    model = ("(1) AB = x라 하면 코사인법칙에서 (%s)^2 = x^2 + %d^2 − 2 × x × %d × cos %d°, 즉 x^2 %s %dx %s %d = 0. "
             "x > 0이므로 x = %d. (2) 넓이 = [[1/2]] × %d × %d × sin %d° = %s.") % (
        bR.plain(), a, a, B, sg, a, "−" if a * a - b2 < 0 else "+", abs(a * a - b2), c, a, c, B, S.plain())
    return dict(type="essay", prompt=prompt, answer="(1) %d (2) %s" % (c, S.plain()), h=60, model=model,
                keyPoints=["x^2 %s %dx %s %d = 0" % (sg, a, "−" if a * a - b2 < 0 else "+", abs(a * a - b2)), "AB = %d" % c, "넓이 %s" % S.plain()],
                rubric=[{"text": "(1) 코사인법칙으로 AB에 대한 이차방정식을 세움", "points": 3},
                        {"text": "(1) 양수 조건으로 AB = %d" % c, "points": 3},
                        {"text": "(2) 넓이 공식 [[1/2]] × BC × AB × sin B 를 씀", "points": 2},
                        {"text": "(2) 넓이 %s" % S.plain(), "points": 2}],
                topic="코사인법칙과 삼각형의 넓이", level="상")


CYC2 = []
for _p in range(2, 10):
    for _q in range(2, 10):
        for _r in range(2, 10):
            for _s in range(2, 10):
                cb = F(_p * _p + _q * _q - _r * _r - _s * _s, 2 * (_p * _q + _r * _s))
                if not (-1 < cb < 1) or cb == 0:
                    continue
                ac2 = _p * _p + _q * _q - 2 * _p * _q * cb
                if ac2.denominator != 1:
                    continue
                s2 = 1 - cb * cb
                if math.isqrt(s2.numerator) ** 2 == s2.numerator and math.isqrt(s2.denominator) ** 2 == s2.denominator:
                    sB = Rad(F(math.isqrt(s2.numerator), math.isqrt(s2.denominator)))
                elif abs(cb) == F(1, 2):
                    sB = Rad(F(1, 2), 3)
                else:
                    continue
                CYC2.append((_p, _q, _r, _s, cb, int(ac2), sB))


def s16(r):
    p, q, s_, t, cb, ac2, sB = r.choice(CYC2)
    AC = sqrtR(ac2)
    R = AC / (2 * sB)
    area = Rad(F(p * q + s_ * t, 2)) * sB
    # 검산 1: 반지름 R인 원 위에 네 현을 이어 붙이면 한 바퀴(2π)가 된다
    Rf = float(R)
    ok = cyclic_ok((p, q, s_, t), Rf)
    assert ok, (p, q, s_, t)
    # 검산 2: 브라마굽타 공식
    sp = F(p + q + s_ + t, 2)
    assert math.isclose(float(area) ** 2, float((sp - p) * (sp - q) * (sp - s_) * (sp - t)), rel_tol=1e-9)
    assert math.isclose(float(sB) ** 2 + float(cb) ** 2, 1)
    prompt = ("원에 내접하는 사각형 ABCD에서 AB = %d, BC = %d, CD = %d, DA = %d이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) cos B의 값과 선분 AC의 길이를 구하시오.\n(2) 이 원의 반지름의 길이와 사각형 ABCD의 넓이를 구하시오.") % (p, q, s_, t)
    model = ("(1) 원에 내접하는 사각형이므로 B + D = 180°, cos D = −cos B. 삼각형 ABC에서 AC^2 = %d + %d − 2 × %d × %d cos B, 삼각형 ACD에서 AC^2 = %d + %d + 2 × %d × %d cos B. "
             "두 식에서 cos B = %s, AC^2 = %d이므로 AC = %s. (2) sin B = %s. 사인법칙에서 [[AC/sin B]] = 2R이므로 R = %s. "
             "넓이 = [[1/2]] × %d × %d × sin B + [[1/2]] × %d × %d × sin D (sin D = sin B) = %s.") % (
        p * p, q * q, p, q, s_ * s_, t * t, s_, t, plain(cb), ac2, AC.plain(), sB.plain(), R.plain(), p, q, s_, t, area.plain())
    return dict(type="essay", prompt=prompt, answer="(1) cos B = %s, AC = %s (2) 반지름 %s, 넓이 %s" % (plain(cb), AC.plain(), R.plain(), area.plain()), h=72, model=model,
                keyPoints=["cos D = −cos B", "cos B = %s" % plain(cb), "AC = %s" % AC.plain(), "sin B = %s" % sB.plain(), "R = %s" % R.plain(), "넓이 %s" % area.plain()],
                rubric=[{"text": "(1) B + D = 180° 에서 cos D = −cos B 를 이용", "points": 2},
                        {"text": "(1) 두 삼각형에서 코사인법칙으로 AC^2 을 두 가지로 나타냄", "points": 2},
                        {"text": "(1) cos B = %s" % plain(cb), "points": 2}, {"text": "(1) AC = %s" % AC.plain(), "points": 2},
                        {"text": "(2) sin B = %s 를 구함" % sB.plain(), "points": 2}, {"text": "(2) 외접원의 반지름 %s" % R.plain(), "points": 2},
                        {"text": "(2) 사각형의 넓이 %s" % area.plain(), "points": 2}],
                topic="원에 내접하는 사각형(사인법칙·코사인법칙)", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
