#!/usr/bin/env python3
"""공수1-04 복소수(h1-complex) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 11)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from poly11 import *
import cmath

_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다(common.mc 는 한쪽 후보가 모자라면 정답을 가운데로 당긴다).
    앞의 후보(학생 실수 유형)가 먼저 쓰이고 모자랄 때만 쓰인다. 정답이 양수면 0 이하 값은 보태지 않는다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        if isinstance(ans, int) and F(step).denominator != 1:
            step = 1
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    return _mc_common(r, ans, wrong, **kw)


META = dict(unit="h1-complex", tag="공수1-04", title="복소수", grade="공통수학1")
NZ = [-4, -3, -2, -1, 1, 2, 3, 4]
ZB = "z̄"


def cp(z):
    """괄호 친 복소수 (항이 둘이면)"""
    s = cstr(z)
    return "(" + s + ")" if (z.re != 0 and z.im != 0) or s.startswith("−") else s


def rz(r, lo=-5, hi=5, nz=True):
    while True:
        z = Cx(r.randint(lo, hi), r.randint(lo, hi))
        if not nz or (z.re != 0 and z.im != 0):
            return z


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        a, b = rz(r, -4, 4), rz(r, -4, 4)
        kind = r.choice(["곱", "제곱"])
        w = a * b if kind == "곱" else a * a - b
        p, q = int(w.re), int(w.im)
        ans = p + q
        if kind == "곱":
            ex = "%s%s" % (cp(a), cp(b))
            wr = Cx(a.re * b.re + a.im * b.im, a.re * b.im + a.im * b.re)          # i^2 = 1로 착각
        else:
            ex = "%s^2 − %s" % (cp(a), cp(b))
            wr = Cx(a.re ** 2 + a.im ** 2, 2 * a.re * a.im) - b
        wrong = [int(wr.re + wr.im), p - q, -ans, int(w.re), int(w.im), ans + 2]
        if p and q and len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="%s = a + bi일 때, 실수 a, b에 대하여 a + b의 값은? (단, i = √{−1})" % ex, choices=ch, answer=an,
                why="i^2 = −1을 이용하여 계산하면 %s이므로 a = %d, b = %d." % (cstr(w), p, q), topic="복소수의 사칙연산", level="하")


def q2(r):
    X, Y = Poly.var(0, 2), Poly.var(1, 2)
    while True:
        x0, y0 = r.choice(NZ), r.choice(NZ)
        a, b, c, d = [r.choice([-3, -2, -1, 1, 2, 3]) for _ in range(4)]
        if a * d - b * c == 0:
            continue
        p, q = a * x0 + b * y0, c * x0 + d * y0
        u, v = F(p * d - q * b, a * d - b * c), F(a * q - c * p, a * d - b * c)
        assert (u, v) == (x0, y0)
        kind = r.choice(["합", "곱"])
        ans = x0 + y0 if kind == "합" else x0 * y0
        wrong = [x0 - y0, -ans, x0 * y0 + 1 if kind == "합" else x0 + y0, ans + 2, y0 - x0, ans - 1]
        if p and q and len({ans} | set(wrong)) >= 5:
            break
    L = "(%s) + (%s)i" % (pstr(X * a + Y * b, ("x", "y")), pstr(X * c + Y * d, ("x", "y")))
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="등식 %s = %s를 만족시키는 실수 x, y에 대하여 %s의 값은?" % (L, cstr(Cx(p, q)), "x + y" if kind == "합" else "xy"), choices=ch, answer=an,
                why="복소수가 서로 같을 조건에서 %s = %d, %s = %d. 연립하면 x = %d, y = %d." % (pstr(X * a + Y * b, ("x", "y")), p, pstr(X * c + Y * d, ("x", "y")), q, x0, y0),
                topic="복소수가 서로 같을 조건", level="하")


def q3(r):
    while True:
        w, d = rz(r, -4, 4), rz(r, -3, 3)
        n = w * d
        assert n / d == w
        ans = int(w.re + w.im)
        bad = n * d / d.n2()                    # 켤레를 곱하지 않고 그대로 곱함
        wrong = [int(w.re - w.im), -ans, int(n.re + n.im), ans + 1, ans - 2]
        if bad.re.denominator == 1 and bad.im.denominator == 1:
            wrong.insert(0, int(bad.re + bad.im))
        if n.re and n.im and len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="[[%s/%s]] = a + bi일 때, 실수 a, b에 대하여 a + b의 값은?" % (cstr(n), cstr(d)), choices=ch, answer=an,
                why="분모의 켤레복소수 %s를 분모, 분자에 곱하면 %s." % (cstr(d.conj()), cstr(w)), topic="복소수의 나눗셈", level="하")


POW_OPTS = ["−1", "0", "1", "i", "−i", "1 + i", "1 − i", "−1 + i", "−1 − i"]


def q4(r):
    kind = r.choice(["i", "1/i", "alt"])
    n = r.randint(10, 99)
    if kind == "i":
        S = sum((I ** k for k in range(1, n + 1)), Cx(0)); ex = "i + i^2 + i^3 + … + i^%d" % n
    elif kind == "1/i":
        S = sum((Cx(1) / I ** k for k in range(1, n + 1)), Cx(0)); ex = "[[1/i]] + [[1/i^2]] + [[1/i^3]] + … + [[1/i^%d]]" % n
    else:
        S = sum((I ** k * (-1) ** (k + 1) for k in range(1, n + 1)), Cx(0)); ex = "i − i^2 + i^3 − i^4 + … %s i^%d" % ("+" if n % 2 else "−", n)
    ans = cstr(S)
    assert ans in POW_OPTS
    wrong = [o for o in POW_OPTS if o != ans]
    r.shuffle(wrong)
    ch, an = mc(r, ans, wrong, keep_order=False)
    return dict(type="mc", prompt="%s를 간단히 하면?" % ex, choices=ch, answer=an,
                why="i의 거듭제곱은 i, −1, −i, 1이 반복되고 연속한 네 항의 합은 0이다. 따라서 %s." % ans, topic="i의 거듭제곱", level="하")


SQ_PAIRS = [(2, 8), (3, 12), (2, 18), (3, 27), (5, 20), (6, 24), (2, 32), (5, 45), (7, 28)]


def q5(r):
    p, q = r.choice(SQ_PAIRS); m = isqrt(p * q)
    c, d = r.choice(SQ_PAIRS)[::-1]; e = isqrt(c // d)
    if r.random() < .5:
        p, q = q, p
    t1 = r.choice(["--", "-+"])
    t2 = r.choice(["+-", "-+", "--"])
    s1 = "√{−%d}×√{%s%d}" % (p, "−" if t1 == "--" else "", q)
    v1 = Cx(-m) if t1 == "--" else Cx(0, m)
    s2 = "[[√{%s%d}/√{%s%d}]]" % ("" if t2 == "+-" else "−", c, "−" if t2 != "-+" else "", d)
    v2 = {"+-": Cx(0, -e), "-+": Cx(0, e), "--": Cx(e)}[t2]
    # 실제 주치(√{−a} = √{a}i)로 확인
    def sq(x): return cmath.sqrt(x)
    num1 = sq(-p) * sq(-q if t1 == "--" else q)
    num2 = sq(c if t2 == "+-" else -c) / sq(-d if t2 != "-+" else d)
    assert abs(num1 - complex(v1.re, v1.im)) < 1e-9 and abs(num2 - complex(v2.re, v2.im)) < 1e-9
    ans = v1 + v2
    w1 = Cx(m) if t1 == "--" else Cx(0, m)             # √a√b = √ab 로 착각
    w2 = {"+-": Cx(0, e), "-+": Cx(0, e), "--": Cx(e)}[t2]
    wrong = [cstr(x) for x in (w1 + v2, v1 - v2, w1 - v2, -ans, v1 + v2.conj(), w1 + v2.conj(), Cx(ans.im, ans.re), Cx(ans.re + 1, ans.im), Cx(ans.re, ans.im - 1))]
    ch, an = mc(r, cstr(ans), wrong)
    return dict(type="mc", prompt="%s + %s를 간단히 하면?" % (s1, s2), choices=ch, answer=an,
                why="√{−a} = √{a}i로 바꾸어 계산하면 %s = %s, %s = %s. 합은 %s." % (s1, cstr(v1), s2, cstr(v2), cstr(ans)), topic="음수의 제곱근", level="중")


def q6(r):
    while True:
        al, be = rz(r, -4, 4), rz(r, -4, 4)
        kind = r.choice(["+", "−"])
        if kind == "+":
            s = al + be
            ex = "αᾱ + ᾱβ + αβ̄ + ββ̄"
            val = al * al.conj() + al.conj() * be + al * be.conj() + be * be.conj()
        else:
            s = al - be
            ex = "αᾱ − ᾱβ − αβ̄ + ββ̄"
            val = al * al.conj() - al.conj() * be - al * be.conj() + be * be.conj()
        assert val == s * s.conj() and val.im == 0
        ans = int(val.re)
        wrong = [int(s.re ** 2 - s.im ** 2), int(al.n2() + be.n2()), int(s.re + s.im) ** 2, ans + 2, int((al * be).re), ans * 2]
        if s.re != 0 and s.im != 0 and len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong, lo=-1)
    return dict(type="mc", prompt="α = %s, β = %s일 때, %s의 값은? (단, ᾱ, β̄는 각각 α, β의 켤레복소수이다.)" % (cstr(al), cstr(be), ex), choices=ch, answer=an,
                why="주어진 식 = (α %s β)(ᾱ %s β̄)이고 α %s β = %s이므로 %s." % ("+" if kind == "+" else "−", "+" if kind == "+" else "−", "+" if kind == "+" else "−", cstr(s), ans),
                topic="켤레복소수의 성질", level="중")


def q7(r):
    while True:
        z = rz(r, -4, 4)
        p, q = rz(r, -3, 3, nz=False), rz(r, -3, 3, nz=False)
        if p == Cx(0) or q == Cx(0) or p.n2() == q.n2():
            continue
        w = p * z + q * z.conj()
        # a, b에 대한 연립방정식: a(p+q) + b·i(p−q) = w
        A, B = p + q, I * (p - q)
        a, b = F(w.re * B.im - w.im * B.re) / F(A.re * B.im - A.im * B.re), F(A.re * w.im - A.im * w.re) / F(A.re * B.im - A.im * B.re)
        assert Cx(a, b) == z
        ans = int(z.re + z.im)
        wrong = [int(z.re - z.im), -ans, int(z.re * z.im), ans + 1, ans - 2]
        if w.re and w.im and len({ans} | set(wrong)) >= 5:
            break
    def coef(c):
        s = cstr(c)
        return ("(" + s + ")") if (c.re and c.im) else ("" if s == "1" else ("−" if s == "−1" else s))
    lhs = "%sz + %s%s" % (coef(p), coef(q), ZB)
    lhs = lhs.replace("+ −", "− ")
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="복소수 z에 대하여 %s = %s일 때, z = a + bi(a, b는 실수)에서 a + b의 값은? (단, %s는 z의 켤레복소수이다.)" % (lhs, cstr(w), ZB),
                choices=ch, answer=an, why="z = a + bi, %s = a − bi를 대입하여 실수부분과 허수부분을 비교하면 a = %d, b = %d." % (ZB, z.re, z.im), topic="켤레복소수와 복소수의 상등", level="중")


def q8(r):
    while True:
        a, b = r.choice([-2, -1, 1, 2, 3]), r.choice([1, 2, 3])
        D = Poly.from_coeffs([1, -2 * a, a * a + b * b])
        Q = Poly.from_coeffs([1, r.choice([-2, -1, 1, 2, 3])])
        c, d = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-4, -2, 1, 3, 5])
        f = D * Q + lin(c, d)
        x = Cx(a, b)
        val = f(x)
        assert val == Cx(c) * x + d and D(x) == Cx(0)
        wrong = [cstr(f(x.conj())), cstr(Cx(d)), cstr(val + Cx(0, 2 * b * c) * 0 + Cx(2)), cstr(-val), cstr(Cx(val.re, -val.im + 1))]
        if len(f.t) == 4 and val.im != 0 and len(set(wrong) | {cstr(val)}) >= 5:
            break
    ch, an = mc(r, cstr(val), wrong)
    return dict(type="mc", prompt="x = %s일 때, %s의 값은?" % (cstr(x), pstr(f)), choices=ch, answer=an,
                why="%s = %si에서 양변을 제곱하면 %s = 0. %s = (%s)(%s) + (%s)이므로 값은 %s." % (linstr(1, -a), "" if b == 1 else b, pstr(D), pstr(f), pstr(D), pstr(Q), linstr(c, d), cstr(val)),
                topic="복소수를 대입한 식의 값", level="중")


ST_T = [("z + z̄는 실수이다.", lambda z: (z + z.conj()).im == 0),
        ("zz̄는 0 이상의 실수이다.", lambda z: (z * z.conj()).im == 0 and (z * z.conj()).re >= 0),
        ("z = z̄이면 z는 실수이다.", lambda z: z != z.conj() or z.im == 0),
        ("z^2 = (z̄)^2이면 z는 실수이거나 순허수이다.", lambda z: z * z != z.conj() * z.conj() or z.re == 0 or z.im == 0),
        ("z ≠ 0이면 [[z/z̄]] + [[z̄/z]]는 실수이다.", lambda z: z == Cx(0) or (z / z.conj() + z.conj() / z).im == 0)]
ST_F = [("z^2은 0 이상의 실수이다.", lambda z: (z * z).im == 0 and (z * z).re >= 0),
        ("z + z̄ = 0이면 z = 0이다.", lambda z: (z + z.conj()) != Cx(0) or z == Cx(0)),
        ("z^2이 실수이면 z는 실수이다.", lambda z: (z * z).im != 0 or z.im == 0),
        ("z^2 = (z̄)^2이면 z는 실수이다.", lambda z: z * z != z.conj() * z.conj() or z.im == 0),
        ("z − z̄는 순허수이다.", lambda z: (z - z.conj()).re == 0 and (z - z.conj()).im != 0)]
SAMP = [Cx(a, b) for a in range(-2, 3) for b in range(-2, 3)]
IDS = ["ㄱ", "ㄴ", "ㄷ"]
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q9(r):
    for s, f in ST_T:
        assert all(f(z) for z in SAMP), s
    for s, f in ST_F:
        assert not all(f(z) for z in SAMP), s
    truth = r.choice([(1, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 0, 1)])
    tp, fp = r.sample(ST_T, 3), r.sample(ST_F, 3)
    lines = [(tp if t else fp)[i][0] for i, t in enumerate(truth)]
    key = ", ".join(IDS[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="복소수 z에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은? (단, z̄는 z의 켤레복소수이다.)",
                box={"title": "보기", "lines": [IDS[i] + ". " + l for i, l in enumerate(lines)]}, choices=opts, answer=str(opts.index(key) + 1),
                why="z = a + bi로 놓고 확인한다. 거짓인 것은 z = i 또는 z = 1 같은 반례가 있다. 옳은 것: " + key, topic="켤레복소수의 성질", level="중상")


def q10(r):
    kind = r.choice(["A", "B", "C"])
    cond = r.choice(["음의 실수", "양의 실수", "실수", "순허수"])
    N = r.choice([20, 30, 40, 50, 60, 80, 100])
    if kind == "A":
        base, ex = Cx(1, 1) ** 2, "(1 + i)^(2n)"
    elif kind == "B":
        base, ex = Cx(1, -1) / Cx(1, 1), "([[1 − i/1 + i]])^n"
    else:
        base, ex = Cx(1, 1) / Cx(1, -1), "([[1 + i/1 − i]])^n"
    def ok(w):
        return {"음의 실수": w.im == 0 and w.re < 0, "양의 실수": w.im == 0 and w.re > 0, "실수": w.im == 0, "순허수": w.re == 0 and w.im != 0}[cond]
    ans = sum(1 for n in range(1, N + 1) if ok(base ** n))
    wrong = [N // 4, N // 2, N // 4 + 1, N // 4 - 1, N // 2 + 1, N // 2 - 1, ans + 1, ans - 1]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%d 이하의 자연수 n에 대하여 %s이 %s가 되도록 하는 n의 개수는?" % (N, ex, cond), choices=ch, answer=an,
                why="%s = %s이므로 n을 4로 나눈 나머지에 따라 값이 반복된다. 조건을 만족시키는 n은 %d개." % ("(1 + i)^2" if kind == "A" else "[[1 − i/1 + i]]" if kind == "B" else "[[1 + i/1 − i]]", cstr(base), ans),
                topic="i의 거듭제곱의 활용", level="상", src="모의 변형")


def q11(r):
    while True:
        a, b = r.randint(1, 5), r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        if a == abs(b):
            continue
        w = Cx(a, b) ** 2
        sols = [(x, y) for x in range(-12, 13) for y in range(-12, 13) if Cx(x, y) * Cx(x, y) == w and x > 0]
        assert sols == [(a, b)]
        kind = r.choice(["a + b", "a − b"])
        ans = a + b if kind == "a + b" else a - b
        wrong = [-ans, b - a if kind == "a + b" else a + b, a * b, a * a + b * b, ans + 1, ans - 2]
        if len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="복소수 z = a + bi(a, b는 실수, a > 0)에 대하여 z^2 = %s일 때, %s의 값은?" % (cstr(w), kind), choices=ch, answer=an,
                why="z^2 = a^2 − b^2 + 2abi에서 a^2 − b^2 = %d, ab = %d. a > 0이므로 a = %d, b = %d." % (w.re, w.im / 2, a, b), topic="복소수가 서로 같을 조건의 활용", level="상")


def q12(r):
    kind = r.choice(["B", "C", "D"])
    N = r.randint(10, 60)
    if kind == "B":
        base = Cx(1, 1) / Cx(1, -1); ex = "f(n) = ([[1 + i/1 − i]])^n + ([[1 − i/1 + i]])^n"
        f = lambda n: base ** n + base.conj() ** n
    elif kind == "C":
        base = Cx(1, 1) / Cx(1, -1); ex = "f(n) = ([[1 + i/1 − i]])^n − ([[1 − i/1 + i]])^n"
        f = lambda n: base ** n - base.conj() ** n
    else:
        base = Cx(1, 1) ** 2 / 2; ex = "f(n) = ([[(1 + i)^2/2]])^n + ([[(1 − i)^2/2]])^n"
        f = lambda n: base ** n + base.conj() ** n
    S = sum((f(n) for n in range(1, N + 1)), Cx(0))
    ans = cstr(S)
    cands = ["0", "−2", "2", "2i", "−2i", "−1", "1", "−2 + 2i", "4", "−4"]
    wrong = [c for c in cands if c != ans]
    r.shuffle(wrong)
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="자연수 n에 대하여 %s라 할 때, f(1) + f(2) + f(3) + … + f(%d)의 값은?" % (ex, N), choices=ch, answer=an,
                why="[[1 + i/1 − i]] = i, [[1 − i/1 + i]] = −i이므로 f(n)은 4개마다 같은 값이 반복된다. 합은 %s." % ans, topic="i의 거듭제곱의 활용", level="상", src="모의 변형")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    n = r.randint(10, 50)
    S = sum((I ** k * k for k in range(1, n + 1)), Cx(0))
    ans = int(S.re + S.im)
    return dict(type="short", prompt="i + 2i^2 + 3i^3 + … + %di^%d = a + bi일 때, 실수 a, b에 대하여 a + b의 값을 구하시오." % (n, n),
                answer=pnum(ans), accept=sorted({str(ans), pnum(ans)}), why="네 항씩 묶으면 (4k−3)i − (4k−2) − (4k−1)i + 4k = 2 − 2i. 계산하면 %s이므로 a + b = %d." % (cstr(S), ans),
                topic="i의 거듭제곱", level="중")


def s14(r):
    X, Y = Poly.var(0, 2), Poly.var(1, 2)
    while True:
        x0, y0 = r.choice(NZ), r.choice(NZ)
        p1, q1, p2, q2 = [r.choice([-3, -2, -1, 1, 2, 3]) for _ in range(4)]
        if p1 * q2 - p2 * q1 == 0:
            continue
        R, S = p1 * x0 + p2 * y0, q1 * x0 + q2 * y0
        if R and S:
            break
    c1, c2 = Cx(p1, q1), Cx(p2, q2)
    assert c1 * x0 + c2 * y0 == Cx(R, S)
    lhs = "%sx + %sy" % (cp(c1), cp(c2))
    e1, e2 = pstr(X * p1 + Y * p2, ("x", "y")), pstr(X * q1 + Y * q2, ("x", "y"))
    prompt = "등식 %s = %s를 만족시키는 실수 x, y의 값을 구하시오. (풀이 과정을 쓰시오.)" % (lhs, cstr(Cx(R, S)))
    return dict(type="essay", prompt=prompt, answer="x = %s, y = %s" % (num(x0), num(y0)), h=46,
                model="좌변을 정리하면 (%s) + (%s)i = %s. x, y가 실수이므로 %s = %d, %s = %d. 연립하여 풀면 x = %d, y = %d." % (e1, e2, cstr(Cx(R, S)), e1, R, e2, S, x0, y0),
                keyPoints=["실수부분·허수부분으로 정리", "%s = %d, %s = %d" % (e1, R, e2, S), "x = %d, y = %d" % (x0, y0)],
                rubric=[{"text": "좌변을 (%s) + (%s)i 로 정리" % (e1, e2), "points": 2}, {"text": "복소수가 서로 같을 조건으로 연립방정식 %s = %d, %s = %d 을 세움" % (e1, R, e2, S), "points": 3},
                        {"text": "x = %d, y = %d (하나만 맞으면 1점)" % (x0, y0), "points": 3}],
                topic="복소수가 서로 같을 조건", level="중상")


def s15(r):
    a, b = r.choice([-4, -3, -2, -1, 1, 2, 3, 4]), r.randint(1, 5)
    z = Cx(a, b)
    s, t = 2 * a, a * a + b * b
    val = z / z.conj() + z.conj() / z
    assert val.im == 0 and val.re == F(s * s - 2 * t, t)
    prompt = ("복소수 z에 대하여 z + %s = %d, z%s = %d이고 z의 허수부분이 양수일 때, 다음 물음에 답하시오. (단, %s는 z의 켤레복소수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) z를 구하시오.\n(2) [[z/%s]] + [[%s/z]]의 값을 구하시오.") % (ZB, s, ZB, t, ZB, ZB, ZB)
    v = val.re
    return dict(type="essay", prompt=prompt, answer="(1) z = %s (2) %s" % (cplain(z), pnum(v)), h=58,
                model="(1) z = a + bi로 놓으면 2a = %d, a^2 + b^2 = %d. b > 0이므로 a = %d, b = %d, z = %s. "
                      "(2) [[z/%s]] + [[%s/z]] = [[z^2 + (%s)^2/z%s]] = [[(z + %s)^2 − 2z%s/z%s]] = [[%d − %d/%d]] = %s." % (s, t, a, b, cstr(z), ZB, ZB, ZB, ZB, ZB, ZB, ZB, s * s, 2 * t, t, num(v)),
                keyPoints=["2a = %d, a^2 + b^2 = %d" % (s, t), "z = %s" % cstr(z), "(z + z̄)^2 − 2zz̄ 로 변형", "(2) %s" % num(v)],
                rubric=[{"text": "z = a + bi로 놓고 2a = %d, a^2 + b^2 = %d 을 세움" % (s, t), "points": 2}, {"text": "(1) z = %s" % cstr(z), "points": 2},
                        {"text": "통분하여 [[(z + z̄)^2 − 2zz̄/zz̄]] 로 변형 (또는 직접 계산)", "points": 3}, {"text": "(2) %s" % num(v), "points": 3}],
                topic="켤레복소수의 성질", level="상")


def s16(r):
    while True:
        al, be, de = r.sample(range(-4, 6), 3)
        Re = lin(1, -al) * lin(1, -be)
        Im = lin(1, -al) * lin(1, -de)
        if all(Re.coef(k) != 0 for k in (1, 0)) and all(Im.coef(k) != 0 for k in (1, 0)):
            break
    # 전수 확인 (근은 정수)
    pure = [x for x in range(-20, 21) if Re(x) == 0 and Im(x) != 0]
    real_sq = [x for x in range(-20, 21) if (Cx(Re(x), Im(x)) ** 2).im == 0]
    assert pure == [be] and sorted(real_sq) == sorted([al, be, de])
    tot = al + be + de
    zs = "z = (%s) + (%s)i" % (pstr(Re), pstr(Im))
    prompt = ("실수 x에 대하여 복소수 %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) z가 순허수가 되도록 하는 실수 x의 값을 구하시오.\n"
              "(2) z^2이 실수가 되도록 하는 모든 실수 x의 값의 합을 구하시오.") % zs
    return dict(type="essay", prompt=prompt, answer="(1) x = %d (2) %d" % (be, tot), h=72,
                model="(1) 순허수이려면 (실수부분) = 0, (허수부분) ≠ 0. %s = (%s)(%s) = 0에서 x = %d 또는 x = %d. x = %d이면 허수부분도 0이므로 x = %d. "
                      "(2) z = a + bi에 대하여 z^2 = a^2 − b^2 + 2abi가 실수이려면 ab = 0, 즉 실수부분 = 0 또는 허수부분 = 0. "
                      "(%s)(%s) = 0 또는 (%s)(%s) = 0에서 x = %d, %d, %d. 합은 %d." % (pstr(Re), xm(al), xm(be), al, be, al, be, xm(al), xm(be), xm(al), xm(de), al, be, de, tot),
                keyPoints=["순허수: 실수부분 0, 허수부분 ≠ 0", "x = %d 제외" % al, "(1) x = %d" % be, "z^2 실수 ⇔ (실수부분)(허수부분) = 0", "(2) %d" % tot],
                rubric=[{"text": "순허수 조건(실수부분 = 0, 허수부분 ≠ 0)을 씀", "points": 2}, {"text": "x = %d 는 허수부분도 0이 되어 제외함" % al, "points": 2},
                        {"text": "(1) x = %d" % be, "points": 2}, {"text": "z^2 = a^2 − b^2 + 2abi 에서 (실수부분)×(허수부분) = 0 조건을 세움", "points": 3},
                        {"text": "세 값 x = %d, %d, %d 모두 구함" % (al, be, de), "points": 3}, {"text": "(2) %d" % tot, "points": 2}],
                topic="복소수가 실수·순허수가 될 조건", level="최상")


def xm(k):
    return linstr(1, -k)



# ---- 정답 번호가 ②·③에 몰리지 않게 (12/15 추가 점검) ----
# 회차마다 '정답이 놓일 번호'를 먼저 고르게 뽑고, 그 번호에 정답이 오는 문제가 나올 때까지 같은 문항을 다시 만든다.
# 보기는 손대지 않으므로(억지 오답을 끼워 넣지 않음) 오답은 모두 원래의 '학생 실수' 유형 그대로다.
def balanced(g, tries=60):
    def w(r):
        want = str(r.randrange(5) + 1)
        first = None
        for _ in range(tries):
            it = g(r)
            if it.get("type") != "mc" or it.get("answer") == want:
                return it
            first = first or it
        return first
    return w


if __name__ == "__main__":
    run(META, [J(balanced(g)) for g in (q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16)])
