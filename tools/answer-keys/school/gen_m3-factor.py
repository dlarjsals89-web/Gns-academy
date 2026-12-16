#!/usr/bin/env python3
"""중3-02 인수분해(곱셈 공식 포함) — ③ 응용·심화 학교 시험형 20회 생성기 (출제팀 10)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import cmath, math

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


META = dict(unit="m3-factor", tag="중3-02", title="인수분해", grade="중3")


# ---------------------------------------------------------------- 다항식 도우미 (x, y 두 문자)
def P(d):
    return {k: F(v) for k, v in d.items() if v != 0}


def L(a, b=0, c=0):
    """ax + by + c"""
    return P({(1, 0): a, (0, 1): b, (0, 0): c})


def C(c):
    return P({(0, 0): c})


def mul(*ps):
    out = {(0, 0): F(1)}
    for p in ps:
        n = {}
        for (i, j), a in out.items():
            for (k, l), b in p.items():
                n[(i + k, j + l)] = n.get((i + k, j + l), 0) + a * b
        out = P(n)
    return out


def add(*ps):
    n = {}
    for p in ps:
        for k, v in p.items():
            n[k] = n.get(k, 0) + v
    return P(n)


def sc(c, p):
    return P({k: c * v for k, v in p.items()})


def ev(p, x, y=0):
    return sum(complex(v) * x ** i * y ** j for (i, j), v in p.items())


def mono(i, j):
    s = ("x" if i else "") + ("^%d" % i if i > 1 else "") + ("y" if j else "") + ("^%d" % j if j > 1 else "")
    return s


def fmt(p):
    if not p:
        return "0"
    ks = sorted(p, key=lambda k: (-(k[0] + k[1]), -k[0]))
    out = ""
    for n, k in enumerate(ks):
        c = p[k]; m = mono(*k)
        a = abs(c)
        cs = (fs(a) if (a != 1 or not m) else "")
        t = cs + m
        if n == 0:
            out = ("−" if c < 0 else "") + t
        else:
            out += (" − " if c < 0 else " + ") + t
    return out


def par(p):
    return "(" + fmt(p) + ")"


def mcs(r, ans, wrongs):
    opts = [ans]
    for w in wrongs:
        if len(opts) == 5:
            break
        if w not in opts:
            opts.append(w)
    assert len(opts) == 5, (ans, wrongs)
    r.shuffle(opts)
    return opts, str(opts.index(ans) + 1)


def kp(s):
    import re
    s = re.sub(r"√\{(.+?)\}", r"√\1", s)
    return re.sub(r"\[\[(.+?)/(.+?)\]\]", r"\1/\2", s)


def nz(lo, hi, r, ex=()):
    while True:
        v = r.randint(lo, hi)
        if v != 0 and v not in ex:
            return v


# ---------------------------------------------------------------- 선택형
def q1(r):
    """인수가 아닌 것: 보기를 '기약인수의 묶음'으로 만들고, 다항식의 인수분해(기약인수 묶음)에 포함되는지로 판정"""
    from collections import Counter
    kind = r.choice(["xy", "sq"])
    if kind == "xy":
        k = r.choice([2, 3, 4, 5]); m = nz(-6, 6, r)
        base = {"x": L(1), "y": L(0, 1), "g": L(1, 0, -m), "h": L(1, 0, m), "u": L(1, 0, -k * m)}
        have = Counter({"x": 1, "y": 1, "g": 1})
        cands = [("x",), ("y",), ("x", "y"), ("g",), ("x", "g"), ("y", "g"), ("x", "y", "g"),
                 ("h",), ("x", "x"), ("y", "y"), ("x", "h"), ("u",), ("g", "g")]
    else:
        k = r.choice([2, 3, 5]); q = r.randint(2, 7)
        base = {"a": L(1, 0, q), "b": L(1, 0, -q), "c": L(1, 0, -q * q), "d": L(1, 0, q * q), "e": L(k, 0, -q)}
        have = Counter({"a": 1, "b": 1})
        cands = [("a",), ("b",), ("a", "b"), ("b", "b"), ("c",), ("d",), ("e",), ("a", "a")]
    poly = mul(C(k), *[base[n] for n in have.elements()])

    def show(c, kk=1):
        ps = [base[n] for n in c]
        if len(c) == 1:
            t = fmt(ps[0])
            return t if kk == 1 else "%d%s" % (kk, t if len(ps[0]) == 1 else par(ps[0]))
        if all(len(p_) == 1 for p_ in ps):     # 단항식들의 곱
            return (str(kk) if kk > 1 else "") + fmt(mul(*ps))
        mon = [p_ for p_ in ps if len(p_) == 1]
        rest = [p_ for p_ in ps if len(p_) > 1]
        if len(rest) == 2 and rest[0] == rest[1]:
            return (str(kk) if kk > 1 else "") + fmt(mul(*mon)) + par(rest[0]) + "^2" if mon else (str(kk) if kk > 1 else "") + par(rest[0]) + "^2"
        return (str(kk) if kk > 1 else "") + (fmt(mul(*mon)) if mon else "") + "".join(par(p_) for p_ in rest)
    good, bad = [], []
    for c in cands:
        ok = not (Counter(c) - have)
        if ok:
            good += [show(c, 1), show(c, k)]
        else:
            bad.append(show(c, 1))
    good, bad = list(dict.fromkeys(good)), [b for b in dict.fromkeys(bad) if b not in good]
    ans = r.choice(bad)
    ch, a = mcs(r, ans, r.sample(good, min(4, len(good))))
    fac = str(k) + show(tuple(have.elements()))
    return dict(type="mc", prompt="다음 중 다항식 %s의 인수가 아닌 것은?" % fmt(poly), choices=ch, answer=a,
                why="%s = %s이므로 %s는 인수가 아니다." % (fmt(poly), fac, kp(ans)), topic="인수와 공통인수", level="하")


def q2(r):
    p, q = r.choice([1, 2, 3, 4, 5]), r.randint(1, 7)
    sgn = r.choice([1, -1])
    sq = mul(L(p, 0, sgn * q), L(p, 0, sgn * q))
    form = r.choice(["mid", "const", "lead"]) if p > 1 else r.choice(["mid", "const"])
    a2, a1, a0 = sq.get((2, 0), 0), sq.get((1, 0), 0), sq.get((0, 0), 0)
    if form == "mid":
        txt = "%s %s Ax + %s" % (fmt(C(a2)) if a2 != 1 else "", "", "")
        expr = ("%sx^2 + Ax + %d" % ("" if a2 == 1 else int(a2), a0))
        ans = int(abs(a1)); wr = [p * q, 2 * q, q * q, ans * 2, ans + 2, 4 * p * q]
        why = "(%s)^2 꼴이므로 A = 2 × %d × %d = %d." % (fmt(L(p, 0, q)), p, q, ans)
    elif form == "const":
        expr = "%sx^2 %s %dx + A" % ("" if a2 == 1 else int(a2), "+" if a1 > 0 else "−", abs(a1))
        ans = int(a0); wr = [q, 2 * q, (q + 1) ** 2, int(abs(a1)) // 2 if abs(a1) // 2 != q * q else q * q + 1, 4 * q * q, q * q * p]
        why = "(%s)^2 = %s이므로 A = %d." % (fmt(L(p, 0, sgn * q)), fmt(sq), ans)
    else:
        expr = "Ax^2 %s %dx + %d" % ("+" if a1 > 0 else "−", abs(a1), a0)
        ans = int(a2); wr = [p, 2 * p, (p + 1) ** 2, p * q, 4 * p * p]
        why = "(%s)^2 = %s이므로 A = %d." % (fmt(L(p, 0, sgn * q)), fmt(sq), ans)
    ch, a = mc(r, ans, wr, lo=0)
    return dict(type="mc", prompt="다항식 %s가 완전제곱식이 되도록 하는 양수 A의 값은?" % expr, choices=ch, answer=a, why=why,
                topic="완전제곱식이 될 조건", level="하")


def q3(r):
    def one(kind):
        if kind == "common":
            k, a, b = r.choice([2, 3, 4, 5]), r.randint(1, 4), nz(-5, 5, r)
            fs_ = [C(k), L(1), L(a, 0, b)]
            if math.gcd(a, abs(b)) != 1:
                return None
            show = "%dx%s" % (k, par(L(a, 0, b)))
        elif kind == "diff":
            a, b = r.randint(1, 5), r.randint(1, 6)
            if math.gcd(a, b) != 1:
                return None
            yy = r.random() < 0.5
            fs_ = [L(a, b if yy else 0, 0 if yy else b), L(a, -b if yy else 0, 0 if yy else -b)]
            show = par(fs_[0]) + par(fs_[1])
        elif kind == "sq":
            a, b = r.randint(1, 4), nz(-6, 6, r)
            if math.gcd(a, abs(b)) != 1:     # (2x + 6)^2 처럼 덜 묶인 꼴은 '옳은 인수분해'로 내지 않는다
                return None
            yy = r.random() < 0.4
            g = L(a, b if yy else 0, 0 if yy else b)
            fs_ = [g, g]
            show = par(g) + "^2"
        else:
            a, b, c, d = r.choice([1, 1, 2, 3]), nz(-6, 6, r), r.choice([1, 1, 2]), nz(-6, 6, r)
            if math.gcd(a, abs(b)) != 1 or math.gcd(c, abs(d)) != 1 or (a, b) == (c, d):
                return None
            fs_ = [L(a, 0, b), L(c, 0, d)]
            show = par(fs_[0]) + par(fs_[1])
        return fs_, show
    while True:
        res = _q3(r, one)
        if len(set(res[0])) == 5:
            return res[1]


def _q3(r, one):
    kinds = r.sample(["common", "diff", "sq", "tri", "tri"], 5)
    sts = []
    bad_i = r.randrange(5)
    for i, kd in enumerate(kinds):
        while True:
            o = one(kd)
            if o:
                break
        fs_, show = o
        poly = mul(*fs_)
        if i == bad_i:   # 한 인수의 부호(상수항 또는 y의 계수)를 바꾼 잘못된 인수분해
            j = len(fs_) - 1
            g = fs_[j]
            key = (0, 0) if (0, 0) in g else (0, 1)
            g2 = dict(g); g2[key] = -g2[key]
            fs2 = fs_[:j] + [P(g2)]
            if kd == "sq":
                show = par(fs_[0]) + par(P(g2))
            elif kd == "common":
                show = "%dx%s" % (int(fs_[0][(0, 0)]), par(P(g2)))
            else:
                show = par(fs_[0]) + par(P(g2))
            assert mul(*fs2) != poly
        else:
            assert mul(*fs_) == poly
        sts.append("%s = %s" % (fmt(poly), show))
    return sts, dict(type="mc", prompt="다음 중 인수분해가 옳지 않은 것은?", choices=sts, answer=str(bad_i + 1),
                why="전개하여 확인하면 다음 등식은 성립하지 않는다: %s" % sts[bad_i], topic="인수분해 공식", level="하")


def q4(r):
    while True:
        q = r.choice([1, 1, 2, 3]); p = nz(-6, 6, r); b = nz(-7, 7, r)
        Cc = p * b; a = b + p * q
        if a != 0 and math.gcd(q, abs(b)) == 1:
            break
    lhs = "%sx^2 + ax %s %d" % ("" if q == 1 else q, "+" if Cc > 0 else "−", abs(Cc))
    rhs = "%s(%sx + b)" % (par(L(1, 0, p)), "" if q == 1 else q)
    assert mul(L(1, 0, p), L(q, 0, b)) == P({(2, 0): q, (1, 0): a, (0, 0): Cc})
    ask = r.choice(["a + b", "a − b", "ab"])
    ans = a + b if ask == "a + b" else a - b if ask == "a − b" else a * b
    wr = [a - b, a + b, a * b, -ans, ans + 2, ans - 2, b - a]
    ch, an = mc(r, ans, [w for w in wr if w != ans])
    return dict(type="mc", prompt="다항식 %s가 %s로 인수분해될 때, 상수 a, b에 대하여 %s의 값은?" % (lhs, rhs, ask), choices=ch, answer=an,
                why="상수항: %d × b = %d에서 b = %d, x의 계수: a = %d. %s = %d." % (p, Cc, b, a, ask, ans), topic="인수분해와 계수", level="하")


def q5(r):
    while True:
        rr, s, t = nz(-6, 6, r), nz(-6, 6, r), nz(-6, 6, r)
        if len({rr, s, t, -rr}) == 4 and s != -t:
            break
    kind = r.choice(["tt", "dt"])
    p1 = mul(L(1, 0, rr), L(1, 0, s))
    p2 = mul(L(1, 0, rr), L(1, 0, -rr)) if kind == "dt" else mul(L(1, 0, rr), L(1, 0, t))
    other2 = -rr if kind == "dt" else t
    # 공통인수가 x + rr 하나뿐인지: 두 식의 근 집합의 교집합
    assert {-rr, -s} & {-rr, -other2} == {-rr}
    ans = fmt(L(1, 0, rr))
    wr = [fmt(L(1, 0, s)), fmt(L(1, 0, other2)), fmt(L(1, 0, -rr)), fmt(L(1, 0, -s)), fmt(L(1, 0, -other2)), fmt(L(1, 0, rr + s)), fmt(L(1, 0, rr + 1)), fmt(L(1, 0, rr - 1)), fmt(L(1, 0, 2 * rr))]
    wr = [w for w in wr if w != ans]
    ch, a = mcs(r, ans, wr)
    return dict(type="mc", prompt="두 다항식 %s, %s의 공통인수는?" % (fmt(p1), fmt(p2)), choices=ch, answer=a,
                why="%s = %s%s, %s = %s%s" % (fmt(p1), par(L(1, 0, rr)), par(L(1, 0, s)), fmt(p2), par(L(1, 0, rr)), par(L(1, 0, other2))),
                topic="공통인수 찾기", level="중")


def q6(r):
    while True:
        a, q = r.randint(1, 4), r.randint(1, 4); p, b = nz(-6, 6, r), nz(-6, 6, r)
        A, c, Cc = a * q, a * b + p * q, p * b
        if c != 0 and A > 1:
            break
    assert mul(L(a, 0, p), L(q, 0, b)) == P({(2, 0): A, (1, 0): c, (0, 0): Cc})
    ans = a + b + c
    lhs = "(ax %s %d)(%sx + b)" % ("+" if p > 0 else "−", abs(p), "" if q == 1 else q)
    rhs = "%dx^2 + cx %s %d" % (A, "+" if Cc > 0 else "−", abs(Cc))
    wr = [a + b - c, ans + p * q, a * b + c, ans - 2 * b, ans + 1, ans - 1, a + b]
    ch, an = mc(r, ans, wr)
    return dict(type="mc", prompt="%s = %s일 때, 상수 a, b, c에 대하여 a + b + c의 값은?" % (lhs, rhs), choices=ch, answer=an,
                why="x^2의 계수 %d에서 a = %d, 상수항 %d에서 b = %d, c = %d × %d + %d × %d = %d." % (A, a, Cc, b, a, b, p, q, c),
                topic="곱셈 공식", level="중")


def q7(r):
    kind = r.choice(["diff", "sq", "frac"])
    if kind == "diff":
        S = r.choice([100, 200, 1000]); d = r.randint(1, 9)
        A = S // 2 + d; B = S // 2 - d
        e = "%d^2 − %d^2" % (A, B); ans = A * A - B * B
        assert ans == (A + B) * (A - B)
        why = "(%d + %d)(%d − %d) = %d × %d = %d." % (A, B, A, B, A + B, A - B, ans)
        wr = [(A - B) ** 2, ans // 2, ans + 100, ans * 2, S * d]
    elif kind == "sq":
        k = r.randint(2, 7); x = r.choice([100, 1000]) + k
        sg = r.choice([1, -1])
        e = "x = %d일 때, x^2 %s %dx + %d" % (x, "−" if sg > 0 else "+", 2 * k, k * k)
        ans = (x - sg * k) ** 2
        assert ans == x * x - sg * 2 * k * x + k * k
        why = "(x %s %d)^2 = %d^2 = %d." % ("−" if sg > 0 else "+", k, x - sg * k, ans)
        wr = [x * x, ans + 1, (x + sg * k) ** 2, ans - 100, ans + 2 * k]
    else:
        A = r.choice([51, 52, 53, 101, 102, 49, 48, 98, 99]); B = r.randint(1, 4)
        e = "[[%d^2 − %d^2/%d]]" % (A, B, A - B)
        ans = (A * A - B * B) // (A - B)
        assert (A * A - B * B) % (A - B) == 0 and ans == A + B
        why = "[[(%d + %d)(%d − %d)/%d − %d]] = %d." % (A, B, A, B, A, B, ans)
        why = "분자를 (%d + %d)(%d − %d)로 인수분해하면 %d." % (A, B, A, B, ans)
        wr = [A - B, ans + 1, ans - 1, A * A - B * B, ans + 2]
    ch, a = mc(r, ans, wr)
    return dict(type="mc", prompt="인수분해 공식을 이용하여 다음을 계산하면?  %s" % e if kind != "sq" else "%s의 값은?" % e,
                choices=ch, answer=a, why=why, topic="인수분해를 이용한 수의 계산", level="중")


def q8(r):
    while True:
        k = nz(-5, 5, r); r1, r2 = nz(-6, 6, r), nz(-6, 6, r)
        S, Pp = r1 + r2, r1 * r2
        if S != 0 and r1 != r2 and k - r1 != 0 and k - r2 != 0:
            break
    t = L(1, 0, k)
    poly = add(mul(t, t), sc(-S, t), C(Pp))
    m, n = k - r1, k - r2
    assert poly == mul(L(1, 0, m), L(1, 0, n))
    disp = "%s^2 %s %s %s" % (par(t), "−" if S > 0 else "+", ("%d%s" % (abs(S), par(t))) if abs(S) != 1 else par(t), ("+ %d" % Pp) if Pp > 0 else "− %d" % -Pp)
    ask = r.choice(["m + n", "mn"])
    ans = m + n if ask == "m + n" else m * n
    wr = [r1 + r2, r1 * r2, -ans, m * n if ask == "m + n" else m + n, ans + 2 * k, ans - 1, ans + 1]
    ch, a = mc(r, ans, wr)
    return dict(type="mc", prompt="%s를 인수분해하였더니 (x + m)(x + n)이 되었다. 상수 m, n에 대하여 %s의 값은?" % (disp, ask), choices=ch, answer=a,
                why="%s = A로 놓으면 %s = (A %s %d)(A %s %d) = %s%s." % (
                    fmt(t), fmt(P({(2, 0): 1, (1, 0): -S, (0, 0): Pp})).replace("x", "A"),
                    "−" if r1 > 0 else "+", abs(r1), "−" if r2 > 0 else "+", abs(r2), par(L(1, 0, m)), par(L(1, 0, n))),
                topic="치환을 이용한 인수분해", level="중")


def q9(r):
    while True:
        p, q, rr, s = r.randint(1, 3), r.randint(1, 5), r.randint(1, 3), r.randint(1, 5)
        a, b, c = p * rr, p * s + q * rr, q * s
        if a == 1 and b < 4:
            continue
        if a > 6 or b > 14 or c > 15:
            continue
        facs = [(pp, qq, r2, s2) for pp in range(1, a + 1) for r2 in range(1, a + 1) if pp * r2 == a
                for qq in range(1, c + 1) for s2 in range(1, c + 1) if qq * s2 == c and pp * s2 + qq * r2 == b]
        pers = {(pp + r2, qq + s2) for pp, qq, r2, s2 in facs}
        if len(pers) == 1:
            break
    (cx, c0), = pers
    ans = "%s" % fmt(L(2 * cx, 0, 2 * c0))
    wr = [fmt(L(cx, 0, c0)), fmt(L(2 * a, 0, 2 * c)), fmt(L(2 * cx, 0, 2 * c0 + 2)), fmt(L(2 * cx + 2, 0, 2 * c0)), fmt(L(4 * cx, 0, 4 * c0)), fmt(L(a + b, 0, c))]
    ch, an = mcs(r, ans, wr)
    return dict(type="mc", prompt=("넓이가 x^2인 정사각형 %d장, 넓이가 x인 직사각형 %d장, 넓이가 1인 정사각형 %d장을 모두 겹치지 않게 빈틈없이 붙여 하나의 직사각형을 만들었다. "
                                   "이 직사각형의 둘레의 길이는? (단, x > 1)") % (a, b, c), choices=ch, answer=an,
                why="넓이 %s = %s%s이므로 둘레는 2{%s + %s} = %s." % (fmt(P({(2, 0): a, (1, 0): b, (0, 0): c})), par(L(p, 0, q)), par(L(rr, 0, s)), fmt(L(p, 0, q)), fmt(L(rr, 0, s)), ans),
                topic="인수분해와 도형의 넓이", level="중상")


def q10(r):
    while True:
        k, n, j = nz(-5, 5, r), r.randint(1, 3), r.randint(-4, 4)
        if abs(k) != abs(j):
            break
    A, B = L(1, 0, k), L(0, n, j)
    poly = add(mul(A, A), sc(-1, mul(B, B)))
    a, b, c, d = n, k + j, -n, k - j
    f1, f2 = L(1, a, b), L(1, c, d)
    assert mul(f1, f2) == poly
    # (x + ay + b)(x + cy + d) 꼴은 두 인수의 순서만 다를 뿐 하나로 정해진다: 모든 정수 (a,b,c,d) 탐색으로 확인
    sols = {(a_, b_, c_, d_) for a_ in range(-4, 5) for c_ in range(-4, 5) for b_ in range(-10, 11) for d_ in range(-10, 11)
            if a_ * c_ == -n * n and a_ + c_ == 0 and b_ + d_ == 2 * k and a_ * d_ + b_ * c_ == -2 * n * j and b_ * d_ == k * k - j * j}
    assert sols == {(a, b, c, d), (c, d, a, b)}
    ans = a * c + b * d
    wr = [-a * c + b * d, a * c - b * d, a + b + c + d, b * d, ans + 1, ans - 1, ans + n * n]
    ch, an = mc(r, ans, [w for w in wr if w != ans])
    return dict(type="mc", prompt="다항식 %s를 인수분해하면 (x + ay + b)(x + cy + d)일 때, 상수 a, b, c, d에 대하여 ac + bd의 값은?" % fmt(poly),
                choices=ch, answer=an, why="%s^2 − %s^2 = %s%s이므로 ac + bd = %d + %d = %d." % (par(A), par(B), par(f1), par(f2), a * c, b * d, ans),
                topic="복잡한 식의 인수분해", level="중상")


def q11(r):
    kind = r.choice(["ab", "xy", "sqrt"])
    if kind == "ab":
        while True:
            s, p = r.randint(2, 7), r.randint(-4, 6)
            if p != 0 and s * s > 4 * p:      # a, b가 실수로 존재해야 한다(중3)
                break
        ans = p * (s * s - 2 * p)
        roots = [(s + cmath.sqrt(s * s - 4 * p)) / 2, (s - cmath.sqrt(s * s - 4 * p)) / 2]
        a_, b_ = roots
        assert abs(a_ ** 3 * b_ + a_ * b_ ** 3 - ans) < 1e-6
        txt = "a + b = %d, ab = %d일 때, a^3b + ab^3의 값은?" % (s, p)
        wr = [p * s * s, p * (s * s + 2 * p), s * s - 2 * p, ans + 2 * p, p * (s * s - p)]
        why = "a^3b + ab^3 = ab(a^2 + b^2) = ab{(a + b)^2 − 2ab} = %d × %d = %d." % (p, s * s - 2 * p, ans)
    elif kind == "xy":
        s, d, k = r.randint(2, 9), r.randint(1, 6), r.choice([2, 3, 4])
        ans = s * (d + k)
        x, y = (s + d) / 2, (s - d) / 2
        assert abs(x * x - y * y + k * x + k * y - ans) < 1e-9
        txt = "x + y = %d, x − y = %d일 때, x^2 − y^2 + %dx + %dy의 값은?" % (s, d, k, k)
        wr = [s * d, s * d + k, s * (d + 2 * k), s * d + k * s * 2, ans + k]
        why = "(x + y)(x − y) + %d(x + y) = (x + y)(x − y + %d) = %d × %d = %d." % (k, k, s, d + k, ans)
    else:
        a, m = r.randint(1, 4), r.choice([2, 3, 5, 6, 7])
        if a * a == m:
            a += 1
        ans = (a * a - m) * 2 * a
        x, y = a + math.sqrt(m), a - math.sqrt(m)
        assert abs(x * x * y + x * y * y - ans) < 1e-9
        txt = "x = %d + √{%d}, y = %d − √{%d}일 때, x^2y + xy^2의 값은?" % (a, m, a, m)
        wr = [a * a - m, (a * a + m) * 2 * a, 2 * a, ans + 2 * a, -ans]
        why = "x + y = %d, xy = %d이므로 xy(x + y) = %d." % (2 * a, a * a - m, ans)
    ch, an = mc(r, ans, wr)
    return dict(type="mc", prompt=txt, choices=ch, answer=an, why=kp(why), topic="인수분해를 이용한 식의 값", level="상")


def q12(r):
    kind = r.choice(["k_mid", "k_const"])
    if kind == "k_mid":
        Cc = r.choice([-12, -18, -20, -24, -30, -36, 12, 18, 20, 24, 30, 36])
        ks = sorted({a + Cc // a for a in range(-abs(Cc), abs(Cc) + 1) if a != 0 and Cc % a == 0})
        ask = r.choice(["개수", "최댓값"])
        ans = len(ks) if ask == "개수" else max(ks)
        txt = "x^2 + kx %s %d이 (x + a)(x + b) (a, b는 정수) 꼴로 인수분해되도록 하는 정수 k의 %s?" % ("+" if Cc > 0 else "−", abs(Cc), "개수는" if ask == "개수" else "최댓값은")
        why = "ab = %d인 정수 a, b에 대하여 k = a + b: %s." % (Cc, ", ".join(map(str, ks)))
        wr = [len(ks) * 2, len(ks) // 2, len(ks) + 1, len(ks) - 1, len(ks) + 2] if ask == "개수" else [max(ks) - 2, abs(Cc), max(ks) + 1, -max(ks), abs(Cc) - 1]
    else:
        S = r.randint(7, 14) * r.choice([1, -1])
        ks = sorted({a * (abs(S) - a) for a in range(1, abs(S))})
        ask = r.choice(["개수", "최댓값"])
        ans = len(ks) if ask == "개수" else max(ks)
        # 검산: 자연수 k 에 대해 판별식으로 직접 확인
        chk = [k for k in range(1, S * S // 4 + 1) if isqrt(S * S - 4 * k) ** 2 == S * S - 4 * k and (abs(S) - isqrt(S * S - 4 * k)) % 2 == 0]
        assert chk == ks
        txt = "x^2 %s %dx + k가 (x + a)(x + b) (a, b는 정수) 꼴로 인수분해되도록 하는 자연수 k의 %s?" % ("+" if S > 0 else "−", abs(S), "개수는" if ask == "개수" else "최댓값은")
        why = "a + b = %d, ab = k > 0이므로 a, b는 같은 부호: k = %s." % (S, ", ".join(map(str, ks)))
        wr = [len(ks) * 2, abs(S) - 1, len(ks) + 1, len(ks) - 1, len(ks) + 2] if ask == "개수" else [max(ks) - 1, S * S // 2, max(ks) + 1, S * S, max(ks) - 2]
    ch, an = mc(r, ans, wr, lo=-1000)
    return dict(type="mc", prompt=txt, choices=ch, answer=an, why=why, topic="인수분해가 되도록 하는 조건", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    while True:
        a = r.randint(-4, 3)
        b, c = sorted(r.sample(range(a + 1, a + 9), 2))
        d = b + c - a
        if d <= c or 0 in (a, b, c, d) or (a * d - b * c) % 2 or a + d == 0:
            continue
        k = ((a * d - b * c) // 2) ** 2
        if k == 0:
            continue
        break
    prod = mul(L(1, 0, a), L(1, 0, b), L(1, 0, c), L(1, 0, d))
    sq = P({(2, 0): 1, (1, 0): a + d, (0, 0): F(a * d + b * c, 2)})
    assert add(prod, C(k)) == mul(sq, sq)
    e = "".join(par(L(1, 0, t)) for t in (a, b, c, d))
    return dict(type="short", prompt="%s + k가 x에 대한 완전제곱식이 되도록 하는 상수 k의 값을 구하시오." % e, answer=str(k), accept=[str(k)],
                why="%s = A로 놓으면 (A + %d)(A + %d) + k = %s + k. (A + %s)^2 이 되려면 k = %d."
                    % (fmt(P({(2, 0): 1, (1, 0): a + d})), a * d, b * c, fmt(P({(2, 0): 1, (1, 0): a * d + b * c, (0, 0): a * d * b * c})).replace("x", "A"),
                       plain(F(a * d + b * c, 2)), k),
                topic="치환을 이용한 완전제곱식", level="상")


def s14(r):
    while True:
        m, n = nz(-7, 7, r), nz(-7, 7, r)
        a, b = m + n, m * n
        pq = [(p, b // p) for p in range(1, abs(b) + 1) if b % p == 0] + [(-p, -b // p) for p in range(1, abs(b) + 1) if b % p == 0]
        pq = [x for x in pq if x[0] + x[1] != a and x[0] <= x[1]]
        rs = [(x, a - x) for x in range(-8, 9) if x * (a - x) != b and x <= a - x and 0 not in (x, a - x)]
        if m <= n and a != 0 and pq and rs:
            break
    p, q = r.choice(pq); s1, s2 = r.choice(rs)
    f = lambda u, v: par(L(1, 0, u)) + ("^2" if u == v else par(L(1, 0, v)))
    assert mul(L(1, 0, p), L(1, 0, q))[(0, 0)] == b and mul(L(1, 0, s1), L(1, 0, s2)).get((1, 0), 0) == a
    assert mul(L(1, 0, m), L(1, 0, n)) == P({(2, 0): 1, (1, 0): a, (0, 0): b})
    ans = f(m, n)
    prompt = ("x^2의 계수가 1인 어떤 이차식을 인수분해하는데, 민수는 x의 계수를 잘못 보아 %s로 인수분해하였고, "
              "지우는 상수항을 잘못 보아 %s로 인수분해하였다. 처음 이차식을 바르게 인수분해하시오. (풀이 과정을 쓰시오.)") % (f(p, q), f(s1, s2))
    poly = fmt(P({(2, 0): 1, (1, 0): a, (0, 0): b}))
    model = "민수는 상수항을 바르게 보았으므로 상수항은 %d × %d = %d. 지우는 x의 계수를 바르게 보았으므로 x의 계수는 %d + %d = %d. 처음 이차식은 %s = %s." % (
        p, q, b, s1, s2, a, poly, ans)
    return dict(type="essay", prompt=prompt, answer=ans, h=42, model=model, keyPoints=["상수항 %d" % b, "x의 계수 %d" % a, ans],
                rubric=[{"text": "민수의 식에서 상수항 %d 을 구함" % b, "points": 3}, {"text": "지우의 식에서 x의 계수 %d 를 구함" % a, "points": 3},
                        {"text": "처음 이차식 %s 을 %s 로 바르게 인수분해함" % (poly, ans), "points": 2}],
                topic="잘못 본 인수분해", level="중상")


def s15(r):
    while True:
        p, q, rr, s = r.randint(1, 3), r.randint(1, 6), r.randint(1, 3), r.randint(1, 6)
        if (p, q) == (rr, s) or math.gcd(p, q) != 1 or math.gcd(rr, s) != 1:
            continue
        x = r.randint(2, 6)
        per = 2 * ((p + rr) * x + q + s)
        area = (p * x + q) * (rr * x + s)
        break
    A = mul(L(p, 0, q), L(rr, 0, s))
    prompt = ("넓이가 %s인 직사각형의 가로의 길이가 %s일 때, 다음 물음에 답하시오. (단, x > 0) (풀이 과정을 쓰시오.)\n"
              "(1) 이 직사각형의 세로의 길이를 x에 대한 식으로 나타내시오.\n(2) 이 직사각형의 둘레의 길이가 %d일 때, 직사각형의 넓이를 구하시오.") % (fmt(A), fmt(L(p, 0, q)), per)
    model = "(1) %s = %s%s이므로 세로는 %s. (2) 2{%s + %s} = %s = %d에서 x = %d. 넓이 = %d × %d = %d." % (
        fmt(A), par(L(p, 0, q)), par(L(rr, 0, s)), fmt(L(rr, 0, s)), fmt(L(p, 0, q)), fmt(L(rr, 0, s)), fmt(L(2 * (p + rr), 0, 2 * (q + s))), per, x,
        p * x + q, rr * x + s, area)
    assert 2 * ((p + rr) * x + q + s) == per and (per - 2 * (q + s)) % (2 * (p + rr)) == 0
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %d" % (fmt(L(rr, 0, s)), area), h=54, model=model,
                keyPoints=["%s = %s%s" % (fmt(A), par(L(p, 0, q)), par(L(rr, 0, s))), "(1) %s" % fmt(L(rr, 0, s)), "x = %d" % x, "(2) %d" % area],
                rubric=[{"text": "넓이의 식을 %s%s 로 인수분해함" % (par(L(p, 0, q)), par(L(rr, 0, s))), "points": 3},
                        {"text": "(1) 세로의 길이 %s" % fmt(L(rr, 0, s)), "points": 2},
                        {"text": "둘레의 식 %s = %d 을 세움" % (fmt(L(2 * (p + rr), 0, 2 * (q + s))), per), "points": 2},
                        {"text": "x = %d" % x, "points": 1}, {"text": "(2) 넓이 %d" % area, "points": 2}],
                topic="인수분해의 활용(도형)", level="상")


def s16(r):
    if r.random() < 0.5:
        while True:
            M, N = r.randint(1, 12), r.randint(15, 40)
            if (N - M) % 2 == 1 and N - M >= 9:
                break
        terms = list(range(N, M - 1, -1))
        tot = sum((1 if i % 2 == 0 else -1) * t * t for i, t in enumerate(terms))
        assert tot == (N + M) * (N - M + 1) // 2
        e = "%d^2 − %d^2 + %d^2 − %d^2 + … + %d^2 − %d^2" % (N, N - 1, N - 2, N - 3, M + 1, M)
        prompt = ("다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 자연수 k에 대하여 (k + 1)^2 − k^2을 인수분해를 이용하여 간단히 하시오.\n"
                  "(2) A = %s일 때, A의 값을 구하시오.") % e
        model = "(1) (k + 1)^2 − k^2 = (k + 1 + k)(k + 1 − k) = 2k + 1. (2) 두 항씩 묶으면 A = (%d + %d) + (%d + %d) + … + (%d + %d) = %d + %d + … + %d = %d." % (
            N, N - 1, N - 2, N - 3, M + 1, M, 2 * N - 1, 2 * N - 5, 2 * M + 1, tot)
        ans = "(1) 2k + 1 (2) %d" % tot
        kps = ["(1) 2k + 1", "두 항씩 묶기", "(2) %d" % tot]
        rub = [{"text": "(1) (k + 1 + k)(k + 1 − k) = 2k + 1", "points": 4},
               {"text": "두 항씩 묶어 A = (%d + %d) + (%d + %d) + … + (%d + %d) 로 나타냄" % (N, N - 1, N - 2, N - 3, M + 1, M), "points": 4},
               {"text": "합을 계산하여 A = %d" % tot, "points": 6}]
    else:
        m, n = r.randint(2, 6), r.randint(10, 30)
        tot = F(1)
        for k in range(m, n + 1):
            tot *= 1 - F(1, k * k)
        assert tot == F((m - 1) * (n + 1), m * n)
        e = "(1 − [[1/%d^2]])(1 − [[1/%d^2]])(1 − [[1/%d^2]]) × … × (1 − [[1/%d^2]])" % (m, m + 1, m + 2, n)
        prompt = ("다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 1 − [[1/k^2]]을 인수분해하여 두 분수의 곱으로 나타내시오. (단, k ≥ 2인 자연수)\n"
                  "(2) %s의 값을 구하시오.") % e
        model = "(1) 1 − 1/k^2 = (1 − 1/k)(1 + 1/k) = (k − 1)/k × (k + 1)/k. (2) 각 항을 바꾸면 (%d/%d × %d/%d)(%d/%d × %d/%d) × … × (%d/%d × %d/%d)이고, 이웃한 분수끼리 약분되어 %d/%d × %d/%d = %s." % (
            m - 1, m, m + 1, m, m, m + 1, m + 2, m + 1, n - 1, n, n + 1, n, m - 1, m, n + 1, n, plain(tot))
        ans = "(1) (k − 1)/k × (k + 1)/k (2) %s" % plain(tot)
        kps = ["(1) (1 − 1/k)(1 + 1/k)", "이웃한 분수의 약분", "(2) %s" % plain(tot)]
        rub = [{"text": "(1) 1 − 1/k^2 = (1 − 1/k)(1 + 1/k) = (k − 1)/k × (k + 1)/k", "points": 4},
               {"text": "곱을 분수로 나열하고 이웃한 분자·분모가 약분됨을 보임", "points": 5},
               {"text": "남는 수 %d/%d × %d/%d 를 찾음" % (m - 1, m, n + 1, n), "points": 2},
               {"text": "(2) %s" % plain(tot), "points": 3}]
    return dict(type="essay", prompt=prompt, answer=ans, h=64, model=model, keyPoints=kps, rubric=rub, topic="인수분해를 이용한 수의 계산(규칙)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]


# ---------------------------------------------------------------- 표기 다듬기(조사·부호) — 모든 글에 적용
import re as _re
_BAT = set("013678")          # 영 일 삼 육 칠 팔 → 받침 있음
_RIEUL = set("178")           # 일 칠 팔 → ㄹ 받침
_LET_BAT = set("lmnrLMNR")    # 엘 엠 엔 알
_LET_RIEUL = set("lrLR")


def _tail(s):
    """조사 앞 수식의 마지막 소리: (받침 있음, ㄹ 받침)"""
    s = s.rstrip()
    if _re.search(r"\^\(?[\w+−-]+\)?$", s):           # x^2 → 제곱
        return True, False
    if _re.search(r"(?:\d|\bx|\))\s?m$", s) or s.endswith("cm") or s.endswith("km"):   # 단위 m, cm, km (미터) — "x m로"
        return False, False
    while s.endswith("}") and s[:-1].rstrip().endswith("]]"):     # √{[[90/x]]} → 분수 [[90/x]] 의 분자(구십)로 판정
        s = s[:-1].rstrip()
    if s.endswith("]]"):
        m = _re.search(r"\[\[([^\[\]]*?)/[^\[\]]*\]\]$", s)
        if m:
            return _tail(m.group(1))
    while s and s[-1] in ")}]":
        s = s[:-1].rstrip()
    if not s:
        return False, False
    if _re.search(r"\^\(?[\w+−-]+\)?$", s):           # √{(a + 2)^2} → 제곱
        return True, False
    c = s[-1]
    if c.isdigit():
        return c in _BAT, c in _RIEUL
    if c in _LET_BAT:
        return True, c in _LET_RIEUL
    return False, False


_PAIR = {"이": ("이", "가"), "가": ("이", "가"), "을": ("을", "를"), "를": ("을", "를"), "은": ("은", "는"), "는": ("은", "는"),
         "과": ("과", "와"), "와": ("과", "와")}


def fix_josa(t):
    def rep(m):
        body, sp, j = m.group(1), m.group(2), m.group(3)
        if sp and (j == "이" or _re.search(r"\(\d+\)$", m.string[:m.end(1)])):   # "(1) 이 직사각형", "x = 2 이 때" — 지시어 '이'·소문항 번호는 조사가 아니다
            return m.group(0)
        bat, rieul = _tail(m.string[:m.end(1)])
        if j in ("으로", "로"):
            jj = "로" if (not bat or rieul) else "으로"
        else:
            jj = _PAIR[j][0] if bat else _PAIR[j][1]
        return body + jj
    return _re.sub(r"((?:\[\[[^\[\]]*\]\]|[0-9A-Za-z)}°\]π^]+))(\s?)(으로|로|이|가|을|를|은|는|과|와)(?=[\s,.)?]|$)", rep, t)


def fix_sign(t):
    t = _re.sub(r"\+ [-−](?=[\d\[(√a-z])", "− ", t)
    t = _re.sub(r"[−-] [-−](?=[\d\[(√a-z])", "+ ", t)
    t = _re.sub(r"([×÷]) [-−](\d+(?:/\d+)?)", r"\1 (−\2)", t)
    t = _re.sub(r"(?<![\d.\w/])1(?=[a-z](?![a-z]))", "", t)
    t = _re.sub(r" \+ 0(?![\w./(^])", "", t)
    return t


def _pol(t, sign=True):
    if not isinstance(t, str) or t.startswith("<svg"):
        return t
    t = fix_sign(t) if sign else t
    return fix_josa(t)


def polish(g):
    def w(r):
        it = g(r)
        for k in ("prompt", "why", "model", "answer"):
            if k in it:
                it[k] = _pol(it[k])
        if "choices" in it:
            it["choices"] = [_pol(c, sign=False) for c in it["choices"]]
        if "keyPoints" in it:
            it["keyPoints"] = [_pol(x) for x in it["keyPoints"]]
        if "rubric" in it:
            it["rubric"] = [dict(x, text=_pol(x["text"])) for x in it["rubric"]]
        if it.get("box"):
            it["box"] = dict(it["box"], lines=[_pol(x, sign=False) for x in it["box"]["lines"]])
        return it
    return w



# ---- 정답 번호가 ②·③에 몰리지 않게 (12/15 추가 점검) ----
# 회차마다 '정답이 놓일 번호'를 먼저 고르게 뽑고, 그 번호에 정답이 오는 문제가 나올 때까지 같은 문항을 다시 만든다.
# 보기는 손대지 않으므로(억지 오답을 끼워 넣지 않음) 오답은 모두 원래의 '학생 실수' 유형 그대로다.
def balanced(g, tries=150):
    def w(r):
        want = str(r.randrange(5) + 1)
        first = None
        for _ in range(tries):
            try:
                it = g(r)
            except AssertionError:      # 보기 5개를 못 채운 드문 조합 — 다시 뽑는다
                continue
            if it.get("type") != "mc" or it.get("answer") == want:
                return it
            first = first or it
        return first
    return w


GEN = [polish(balanced(g)) for g in GEN]
if __name__ == "__main__":
    run(META, GEN)
