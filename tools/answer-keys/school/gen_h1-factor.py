#!/usr/bin/env python3
"""공수1-03 인수분해(고등)(h1-factor) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 11)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math
from poly11 import *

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


META = dict(unit="h1-factor", tag="공수1-03", title="인수분해(고등)", grade="공통수학1")
XY = ("x", "y")
ABC = ("a", "b", "c")
x2, y2 = Poly.var(0, 2), Poly.var(1, 2)


def par(P, names=("x",), e=1):
    s = pstr(P, names)
    if len(P.t) > 1:
        s = "(" + s + ")"
    return s + ("" if e == 1 else "^%d" % e)


def fstr(fs_, names=("x",)):
    """[(Poly, 지수)] → 곱 표기"""
    return "".join(par(P, names, e) for P, e in fs_)


def fprod(fs_, nv=1):
    p = Poly.const(1, nv)
    for P, e in fs_:
        p = p * P ** e
    return p


def pabc(P):
    """a, b, c 식: 차수 → 한 문자 거듭제곱 먼저 → a, b, c 순"""
    return pstr(P, ABC, order=lambda e: (-sum(e), -max(e)) + tuple(-k for k in e))


def issq(n):
    return n >= 0 and isqrt(n) ** 2 == n


# ------------------------------------------------------------------ 선택형
def q1(r):
    def T(k):
        b = r.choice([1, 2, 3]); a = r.choice([2, 3])
        if k == 0:
            L = x2 ** 3 + (y2 * b) ** 3
            return L, [(x2 + y2 * b, 1), (x2 * x2 - x2 * y2 * b + y2 * y2 * (b * b), 1)], [(x2 + y2 * b, 1), (x2 * x2 + x2 * y2 * b + y2 * y2 * (b * b), 1)]
        if k == 1:
            L = x2 ** 3 - b ** 3
            return L, [(x2 - b, 1), (x2 * x2 + x2 * b + b * b, 1)], [(x2 - b, 1), (x2 * x2 - x2 * b + b * b, 1)]
        if k == 2:
            L = (x2 * a - y2) ** 3
            return L, [(x2 * a - y2, 3)], [(x2 * a + y2, 3)]
        if k == 3:
            L = (x2 + y2) ** 2 - b * b
            return L, [(x2 + y2 + b, 1), (x2 + y2 - b, 1)], [(x2 + y2 + b, 1), (x2 - y2 - b, 1)]
        if k == 4:
            L = x2 ** 4 - b ** 4
            return L, [(x2 - b, 1), (x2 + b, 1), (x2 * x2 + b * b, 1)], [(x2 - b, 1), (x2 + b, 1), (x2 * x2 - b * b, 1)]
        if k == 5:
            b = r.choice([v for v in (1, 2, 3, 4, 5) if gcd(a, v) == 1])
            L = (x2 * a - y2 * b) ** 2
            return L, [(x2 * a - y2 * b, 2)], [(x2 * a + y2 * b, 2)]
        L = x2 ** 4 + x2 ** 2 * (b * b) + b ** 4
        return L, [(x2 * x2 + x2 * b + b * b, 1), (x2 * x2 - x2 * b + b * b, 1)], [(x2 * x2 + b * b, 1), (x2 * x2 + x2 * b + b * b, 1)]

    kinds = r.sample(range(7), 5)
    good = r.randrange(5)
    lines = []
    for i, k in enumerate(kinds):
        L, ok, bad = T(k)
        use = ok if i == good else bad
        assert (fprod(use, 2) == L) == (i == good)
        lines.append("%s = %s" % (pstr(L, XY), fstr(use, XY)))
    return dict(type="mc", prompt="다음 중 인수분해한 것이 옳은 것은?", choices=lines, answer=str(good + 1),
                why="각 식의 우변을 전개하여 좌변과 비교한다. 옳은 것은 %d번." % (good + 1), topic="인수분해 공식", level="하")


def q2(r):
    while True:
        p, q = r.choice([1, 2, 3, 4]), r.choice([-3, -2, -1, 1, 2, 3, 5])
        L = lin(p, q) ** 3
        ans = p + q
        wrong = [p - q, -(p + q), p * q, p + q + 1, p * p + q, p + q - 2]
        if len({ans} | set(wrong)) >= 5 and (p, abs(q)) != (1, 1) and math.gcd(p, abs(q)) == 1:   # (2x + 2)^3 = 8(x + 1)^3 처럼 덜 묶인 꼴 제외
            break
    # 실수 a, b 유일: 최고차항 a^3 = p^3, 상수항 b^3 = q^3
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 %s를 인수분해하면 (ax + b)^3일 때, 상수 a, b에 대하여 a + b의 값은?" % pstr(L), choices=ch, answer=an,
                why="%s = (%s)^3이므로 a = %d, b = %d." % (pstr(L), linstr(p, q), p, q), topic="인수분해 공식(세제곱)", level="하")


def q3(r):
    while True:
        s = r.choice([-4, -3, -2, 2, 3, 4, 5])
        a, b = r.choice([(a, s - a) for a in range(-6, 7) if a != 0 and s - a != 0 and a <= s - a])
        r1 = -a * b                         # x^2 + sx − r1 = (x + a)(x + b)
        r2 = r.choice([v for v in range(-8, 9) if v != r1 and v != 0])
        if issq(s * s + 4 * r2):            # 둘째 이차식은 정수 계수로 더 인수분해되면 안 됨
            continue
        p, q = -(r1 + r2), r1 * r2
        if p == 0 or q == 0:
            continue
        t = Poly.from_coeffs([1, s, 0])
        L = t * t + t * p + q
        fac = [(lin(1, a), 1), (lin(1, b), 1), (Poly.from_coeffs([1, s, -r2]), 1)]
        assert fprod(fac) == L
        ans = a + b + s - r2
        wrong = [s - r2, a + b + s + r2, 2 * s - r1, a + b - r2, ans + 1, ans - 2]
        if len({ans} | set(wrong)) >= 5:
            break
    ts = "(%s)" % pstr(t)
    ex = "%s^2 %s%s %s" % (ts, "+ " if p > 0 else "− ", ("" if abs(p) == 1 else str(abs(p))) + ts, sgn(q)[1:])
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 %s를 인수분해하면 (x + a)(x + b)(x^2 + cx + d)일 때, 정수 a, b, c, d에 대하여 a + b + c + d의 값은?" % ex,
                choices=ch, answer=an, why="%s = t로 놓으면 (t %s)(t %s)이므로 %s." % (pstr(t), sgn(-r1)[1:], sgn(-r2)[1:], fstr(fac)), topic="공통부분이 있는 식의 인수분해", level="하")


def q4(r):
    while True:
        r1, r2, r3 = sorted(r.sample([-3, -2, -1, 1, 2, 3, 4], 3))
        f = lin(1, -r1) * lin(1, -r2) * lin(1, -r3)
        true_ = [lin(1, -r1), lin(1, -r2), lin(1, -r3), lin(1, -r1) * lin(1, -r2), lin(1, -r1) * lin(1, -r3), lin(1, -r2) * lin(1, -r3)]
        false_ = [lin(1, v) for v in (r1, r2, r3) if -v not in (r1, r2, r3)] + [lin(1, r1) * lin(1, -r2), lin(1, -r1) * lin(1, r3)]
        false_ = [p for p in false_ if f.divmod(p)[1] != Poly()]
        if false_:
            break
    opts = r.sample(true_, 4) + [r.choice(false_)]
    shown = [pstr(p) for p in opts]
    assert len(set(shown)) == 5
    ok = [f.divmod(p)[1] == Poly() for p in opts]
    assert ok.count(False) == 1
    ch, an = mc(r, shown[4], shown[:4])
    return dict(type="mc", prompt="다음 중 다항식 %s의 인수가 아닌 것은?" % pstr(f), choices=ch, answer=an,
                why="인수정리로 인수분해하면 %s." % fstr([(lin(1, -r1), 1), (lin(1, -r2), 1), (lin(1, -r3), 1)]), topic="인수정리를 이용한 인수분해", level="하")


def q5(r):
    while True:
        al, be = r.sample([-3, -2, -1, 1, 2, 3], 2)
        m, n = r.choice([-5, -3, -2, -1, 1, 2, 3, 4]), r.choice([-4, -3, -1, 1, 2, 3, 5])
        P = (x2 + y2 * al + m) * (x2 + y2 * be + n)
        ans = al + m + be + n
        wrong = [al + be, m + n, al + be - m - n, ans + 2, -ans, al * be + m * n]
        if len(P.t) == 6 and len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 %s를 인수분해하면 (x + ay + b)(x + cy + d)일 때, 정수 a, b, c, d에 대하여 a + b + c + d의 값은?" % pstr(P, XY),
                choices=ch, answer=an, why="x에 대하여 내림차순으로 정리하여 인수분해하면 (%s)(%s)." % (pstr(x2 + y2 * al + m, XY), pstr(x2 + y2 * be + n, XY)),
                topic="여러 문자를 포함한 식의 인수분해", level="중")


def q6(r):
    while True:
        q = r.randint(1, 9); m = r.randint(1, 5)
        p = 2 * q - m * m
        f = Poly({(4,): 1, (2,): p, (0,): q * q})
        good = Poly.from_coeffs([1, r.choice([m, -m]), q])
        cand = [Poly.from_coeffs([1, good.coef(1), -q]), Poly.from_coeffs([1, 0, q]), Poly.from_coeffs([1, 0, -q]), Poly.from_coeffs([1, good.coef(1) * 2, q]),
                Poly.from_coeffs([1, good.coef(1), q + 1]), Poly.from_coeffs([1, 2 * q, q]), Poly.from_coeffs([1, good.coef(1) + 1, q])]
        bad = [c for c in cand if f.divmod(c)[1] != Poly() and c != Poly.from_coeffs([1, -good.coef(1), q])]
        bad = list({pstr(c): c for c in bad}.values())
        if len(bad) >= 4 and p != 0:
            break
    assert f.divmod(good)[1] == Poly()
    ch, an = mc(r, pstr(good), [pstr(c) for c in r.sample(bad, 4)])
    return dict(type="mc", prompt="다음 중 다항식 %s의 인수인 것은?" % pstr(f), choices=ch, answer=an,
                why="%s = (x^2 + %d)^2 − %dx^2 = (x^2 + %dx + %d)(x^2 − %dx + %d)." % (pstr(f), q, m * m, m, q, m, q) if m > 1 else
                    "%s = (x^2 + %d)^2 − x^2 = (x^2 + x + %d)(x^2 − x + %d)." % (pstr(f), q, q, q),
                topic="복이차식의 인수분해(A^2 − B^2 꼴)", level="중")


def q7(r):
    kind = r.choice(["sq", "cube"])
    if kind == "sq":
        n = r.choice(range(5, 40, 2)) if r.random() < .5 else r.randint(10, 40)
        v = n * (n + 2) * (n + 4) * (n + 6) + 16
        ans = n * n + 6 * n + 4
        assert isqrt(v) ** 2 == v and isqrt(v) == ans
        prompt = "√{%d×%d×%d×%d + 16}의 값은?" % (n, n + 2, n + 4, n + 6)
        wrong = [ans + 2, ans - 2, ans + 4, n * n + 6 * n + 8, n * n + 6 * n]
        why = "n = %d이라 하면 n(n + 6)(n + 2)(n + 4) + 16 = (n^2 + 6n + 4)^2이므로 %d." % (n, ans)
    else:
        N = r.choice([r.randint(95, 105), r.randint(995, 1005), r.randint(2020, 2030)])
        sgn_ = r.choice([1, -1])
        if sgn_ == 1:
            num_, den = N ** 3 + 1, N * (N - 1) + 1; ans = N + 1
            prompt = "[[%d^3 + 1/%d×%d + 1]]의 값은?" % (N, N, N - 1)
        else:
            num_, den = N ** 3 - 1, N * (N + 1) + 1; ans = N - 1
            prompt = "[[%d^3 − 1/%d×%d + 1]]의 값은?" % (N, N, N + 1)
        assert F(num_, den) == ans
        wrong = [N, ans + 2 * sgn_, ans - 2 * sgn_, 2 * N, N + 2 * sgn_ if False else ans + 3]
        why = "a^3 %s 1 = (a %s 1)(a^2 %s a + 1)을 이용하면 %d." % ("+" if sgn_ == 1 else "−", "+" if sgn_ == 1 else "−", "−" if sgn_ == 1 else "+", ans)
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="인수분해를 이용하여 계산할 때, " + prompt, choices=ch, answer=an, why=why, topic="인수분해를 이용한 수의 계산", level="중")


SHAPES = {
    "a = b인 이등변삼각형": lambda a, b, c: a == b,
    "b = c인 이등변삼각형": lambda a, b, c: b == c,
    "c = a인 이등변삼각형": lambda a, b, c: c == a,
    "빗변의 길이가 a인 직각삼각형": lambda a, b, c: a * a == b * b + c * c,
    "빗변의 길이가 b인 직각삼각형": lambda a, b, c: b * b == c * c + a * a,
    "빗변의 길이가 c인 직각삼각형": lambda a, b, c: c * c == a * a + b * b,
    "정삼각형": lambda a, b, c: a == b == c,
}
SAMPLES = [(5, 5, 6), (6, 5, 5), (5, 6, 5), (5, 3, 4), (3, 5, 4), (3, 4, 5), (4, 4, 4), (7, 7, 3), (3, 7, 7), (7, 3, 7), (13, 5, 12), (12, 13, 5), (5, 12, 13), (4, 5, 6), (6, 6, 6)]


def q8(r):
    a, b, c = Poly.var(0, 3), Poly.var(1, 3), Poly.var(2, 3)
    conds = {"a = b인 이등변삼각형": a - b, "b = c인 이등변삼각형": b - c, "c = a인 이등변삼각형": c - a,
             "빗변의 길이가 a인 직각삼각형": a * a - b * b - c * c, "빗변의 길이가 b인 직각삼각형": b * b - c * c - a * a, "빗변의 길이가 c인 직각삼각형": c * c - a * a - b * b}
    key = r.choice([k_ for k_ in SHAPES if k_ != "정삼각형"])      # 정삼각형이 답이면 보기 'a = b인 이등변삼각형'도 틀린 말이 아니게 된다 → 답으로 내지 않는다
    if key == "정삼각형":
        L = r.choice([a ** 3 + b ** 3 + c ** 3 - a * b * c * 3, a * a + b * b + c * c - a * b - b * c - c * a])
    else:
        pos = r.choice([a + b + c, a + b, b + c, c + a, a * a + b * b + c * c, a * b + b * c + c * a] if "이등변" in key else [a + b + c, b + c, a, b])
        L = conds[key] * pos
        if r.random() < 0.5:
            L = -L
    others = [k for k in SHAPES if k != key and not ("이등변" in key and k == "정삼각형")]
    r.shuffle(others)
    opts = [key] + others[:4]
    # 판정: 정답 모양이면 식 = 0, 다른 보기는 그 모양이면서 식 ≠ 0인 삼각형이 있다
    for k in opts:
        tri = [t for t in SAMPLES if SHAPES[k](*t)]
        assert tri
        if k == key:
            assert all(L(*t) == 0 for t in tri)
        else:
            assert any(L(*t) != 0 for t in tri), k
    # 식 = 0 이면 정답 조건이 성립하는지 (작은 삼각형 전수)
    for t in itertools.product(range(1, 14), repeat=3):
        if t[0] < t[1] + t[2] and t[1] < t[2] + t[0] and t[2] < t[0] + t[1] and L(*t) == 0:
            assert SHAPES[key](*t), (key, t)
    ch, an = mc(r, key, others[:4])
    return dict(type="mc", prompt="세 변의 길이가 a, b, c인 삼각형에 대하여 등식 %s = 0이 성립할 때, 이 삼각형은 어떤 삼각형인가?" % pabc(L), choices=ch, answer=an,
                why="좌변을 인수분해하면 %s." % ("a^3 + b^3 + c^3 − 3abc = [[1/2]](a + b + c){(a − b)^2 + (b − c)^2 + (c − a)^2} 꼴이므로 a = b = c" if key == "정삼각형" else "(%s)×(양수)" % pabc(conds[key])),
                topic="인수분해와 삼각형의 모양", level="중")


def q9(r):
    while True:
        p, d1, d2 = r.randint(-3, 3), r.randint(1, 3), r.randint(1, 3)
        q = p + d1; rr = q + d2; s = rr + d1           # p + s = q + rr
        S = p + s
        A, B = p * s, q * rr
        u = r.randint(-12, 14)
        v = A + B - u
        k = u * v - A * B
        if k == 0 or S == 0:
            continue
        fu, fv = issq(S * S - 4 * u), issq(S * S - 4 * v)
        if fu == fv:
            continue
        if fv:
            u, v = v, u
        # x^2 + Sx + u = (x + a)(x + b),  x^2 + Sx + v 는 정수 계수로 인수분해되지 않음
        dd = isqrt(S * S - 4 * u)
        a_, b_ = (S - dd) // 2, (S + dd) // 2
        L = lin(1, p) * lin(1, q) * lin(1, rr) * lin(1, s) + k
        fac = [(lin(1, a_), 1), (lin(1, b_), 1), (Poly.from_coeffs([1, S, v]), 1)]
        if fprod(fac) != L:
            continue
        ans = a_ + b_ + S + v
        wrong = [S + v, 2 * S + u, a_ + b_ + S + u, ans + k, ans - 2, -ans]
        if len({ans} | set(wrong)) >= 5:
            break
    ex = fstr([(lin(1, t), 1) for t in (p, q, rr, s)]) + sgn(k)
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항식 %s를 인수분해하면 (x + a)(x + b)(x^2 + cx + d)일 때, 정수 a, b, c, d에 대하여 a + b + c + d의 값은?" % ex, choices=ch, answer=an,
                why="상수항의 합이 같도록 두 개씩 묶으면 (%s)(%s)%s, %s = t로 놓아 인수분해하면 %s." % (pstr(Poly.from_coeffs([1, S, A])), pstr(Poly.from_coeffs([1, S, B])), sgn(k), pstr(Poly.from_coeffs([1, S, 0])), fstr(fac)),
                topic="복잡한 식의 인수분해", level="중상")


def primes_of(n):
    ps, d = [], 2
    while d * d <= n:
        if n % d == 0:
            ps.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        ps.append(n)
    return ps


def q10(r):
    k, n = r.choice([(2, 12), (2, 10), (2, 8), (3, 6), (4, 6), (5, 4), (2, 16), (3, 8), (6, 4), (2, 18), (10, 4), (2, 14), (4, 8), (5, 6)])      # 3^4 − 1 = 80, 7^4 − 1 처럼 바로 보이는 수는 뺌
    N = k ** n - 1
    ps = primes_of(N)
    kind = r.choice(["합", "최대"])
    if kind == "합":
        ans = sum(ps)
        wrong = [ans - ps[0], ans + ps[0], ans - ps[-1], sum(ps[1:]) + 2 if ps[0] != 2 else ans + 3, ans + 2, max(ps)]
    else:
        ans = max(ps)
        wrong = list(ps[:-1]) + [k ** (n // 2) + 1, k ** (n // 2) - 1, ans + 2, ans - 2, k ** (n // 4) + 1 if n % 4 == 0 else ans + 4]
        isp = lambda v: v > 1 and all(v % d for d in range(2, isqrt(v) + 1))
        near = [v for d in range(1, 60) for v in (ans - d, ans + d) if isp(v)]      # 보기는 모두 소수로(합성수 보기는 바로 지워진다)
        wrong = [w for w in wrong if w > 0 and isp(w)] + near
    ch, an = mc(r, ans, wrong, lo=0)
    steps = "%d^%d − 1 = (%d^%d − 1)(%d^%d + 1)" % (k, n, k, n // 2, k, n // 2)
    return dict(type="mc", prompt="인수분해를 이용하여 %d^%d − 1을 소인수분해할 때, %s?" % (k, n, "서로 다른 모든 소인수의 합은" if kind == "합" else "가장 큰 소인수는"),
                choices=ch, answer=an, why="%s = … = %s. 서로 다른 소인수 %s." % (steps, N, ", ".join(map(str, ps))), topic="인수분해를 이용한 수의 계산", level="상", src="모의 변형")


def q11(r):
    while True:
        p, q = r.sample([-5, -4, -3, -1, 0, 1, 3, 4, 5], 2)
        A, B = p + q, p * q + 2
        f = Poly({(4,): 1, (3,): A, (2,): B, (1,): A, (0,): 1})
        assert Poly.from_coeffs([1, p, 1]) * Poly.from_coeffs([1, q, 1]) == f
        assert not issq(p * p - 4) and not issq(q * q - 4)
        ans = p * p + q * q
        wrong = [A * A, A * A - 2 * B, B * B, abs(p - q), ans + 2, A * A - 2 * (B + 2), B * 2]
        if A != 0 and B != 0 and len({ans} | set(wrong)) >= 5:
            break
    ch, an = mc(r, ans, [w for w in wrong if w > 0], lo=0)      # a^2 + b^2 은 음수가 될 수 없다
    return dict(type="mc", prompt="다항식 %s를 인수분해하면 (x^2 + ax + 1)(x^2 + bx + 1)일 때, 정수 a, b에 대하여 a^2 + b^2의 값은?" % pstr(f), choices=ch, answer=an,
                why="x^2으로 나누고 x + [[1/x]] = t로 놓으면 %s = (%s)(%s). a, b는 %d, %d이므로 %d." % (pstr(Poly.from_coeffs([1, A, B - 2]), ("t",)), linstr(1, p, "t"), linstr(1, q, "t"), p, q, ans),
                topic="복잡한 식의 인수분해(상반식)", level="상", src="모의 변형")


def q12(r):
    while True:
        al, be = r.sample([-3, -2, -1, 1, 2, 3], 2)
        m, n = r.sample([-4, -3, -2, -1, 1, 2, 3, 4, 5], 2)
        Pa = (x2 + y2 * al + m) * (x2 + y2 * be + n)
        Pb = (x2 + y2 * be + m) * (x2 + y2 * al + n)
        k1, k2 = Pa.coef(0, 1), Pb.coef(0, 1)
        # k 자리를 뺀 나머지는 같아야 한다
        base = Pa - Poly({(0, 1): k1}, 2)
        assert base == Pb - Poly({(0, 1): k2}, 2)
        if k1 == k2 or base.coef(1, 0) == 0 or base.coef(1, 1) == 0:
            continue
        # 전수 확인: k를 바꿔 가며 정수 계수 두 일차식의 곱이 되는 경우
        ks = set()
        for a1, c1 in ((al, be), (be, al)):
            for b1 in range(-10, 11):
                for d1 in range(-10, 11):
                    P = (x2 + y2 * a1 + b1) * (x2 + y2 * c1 + d1)
                    if P - Poly({(0, 1): P.coef(0, 1)}, 2) == base:
                        ks.add(P.coef(0, 1))
        assert ks == {k1, k2}
        ans = int(k1 + k2)
        wrong = [int(k1), int(k2), -ans, ans + 2, int(k1 - k2), (al + be) * (m - n)]
        if len({ans} | set(wrong)) >= 5:
            break
    terms = sorted(base.t, key=lambda e: (-sum(e), -e[0]))
    s = ""
    for i, e in enumerate(terms):
        if e == (0, 0):
            s += " + ky"
        s += mono(base.t[e], e, XY, i == 0)
    if (0, 0) not in base.t:
        s += " + ky"
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="x, y에 대한 이차식 %s가 x, y에 대한 두 일차식의 곱으로 인수분해되도록 하는 모든 상수 k의 값의 합은?" % s, choices=ch, answer=an,
                why="이차 부분이 (%s)(%s)이므로 (x %s + m)(x %s + n) 꼴이고 m + n, mn에서 {m, n} = {%d, %d}. 두 가지로 배치하면 k = %d 또는 %d, 합은 %d." % (
                    pstr(x2 + y2 * al, XY), pstr(x2 + y2 * be, XY), mono(F(al), (0, 1), XY, False).strip(), mono(F(be), (0, 1), XY, False).strip(), m, n, k1, k2, ans),
                topic="이차식이 일차식의 곱으로 인수분해될 조건", level="상", src="모의 변형")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a, b = r.sample(range(-5, 8), 2)
        s, p = a + b, a * b
        if s > 0 and p != 0:
            break
    kind = r.choice(["A", "B"])
    if kind == "A":
        ans = a ** 3 + a * a * b + a * b * b + b ** 3; ex = "a^3 + a^2b + ab^2 + b^3"
        assert ans == s * (s * s - 2 * p); why = "(a + b)(a^2 + b^2) = %d×%d = %d" % (s, s * s - 2 * p, ans)
    else:
        ans = a ** 3 * b + a * b ** 3; ex = "a^3b + ab^3"
        assert ans == p * (s * s - 2 * p); why = "ab(a^2 + b^2) = %s×%d = %s" % (num(p), s * s - 2 * p, num(ans))
    return dict(type="short", prompt="a + b = %d, ab = %s일 때, %s의 값을 구하시오." % (s, num(p), ex), answer=pnum(ans), accept=sorted({str(ans), pnum(ans)}),
                why="인수분해하면 " + why + ".", topic="인수분해를 이용한 식의 값", level="중")


def s14(r):
    while True:
        m = r.randint(1, 4)
        if r.random() < 0.5:
            n = r.choice([v for v in range(1, 5) if v != m]); v = n * n
        else:
            v = -r.randint(1, 9)
        u = m * m
        p, q = -(u + v), u * v
        f = Poly({(4,): 1, (2,): p, (0,): q})
        if p == 0:
            continue
        if v > 0:
            a, b = sorted([m, n])
            fac = [(lin(1, a), 1), (lin(1, -a), 1), (lin(1, b), 1), (lin(1, -b), 1)]
        else:
            fac = [(Poly.from_coeffs([1, 0, -v]), 1), (lin(1, m), 1), (lin(1, -m), 1)]
        assert fprod(fac) == f
        break
    X = Poly.from_coeffs([1, p, q])
    ans = fstr(fac)
    Xf = "(X %s)(X %s)" % (sgn(-u)[1:], sgn(-v)[1:])
    prompt = "다항식 %s를 계수가 정수인 범위에서 인수분해하시오. (풀이 과정을 쓰시오.)" % pstr(f)
    return dict(type="essay", prompt=prompt, answer=ans, h=44,
                model="x^2 = X로 놓으면 %s = %s. X = x^2을 대입하면 (x^2 %s)(x^2 %s) = %s." % (pstr(X, ("X",)), Xf, sgn(-u)[1:], sgn(-v)[1:], ans),
                keyPoints=["x^2 = X 치환", Xf, ans],
                rubric=[{"text": "x^2 = X로 놓아 X에 대한 이차식으로 나타냄: %s" % pstr(X, ("X",)), "points": 2},
                        {"text": "X에 대한 식을 인수분해함: %s" % Xf, "points": 3}, {"text": "최종 %s (인수의 순서는 상관없음, 더 인수분해할 수 있는 것을 남기면 1점 감점)" % ans, "points": 3}],
                topic="복이차식의 인수분해", level="중상")


def s15(r):
    while True:
        rt = r.choice([-3, -2, -1, 1, 2, 3])
        if r.random() < 0.6:
            s1, s2 = r.choice([-3, -2, -1, 1, 2, 3, 4]), r.choice([-4, -3, -1, 1, 2, 3])
            g = lin(1, -s1) * lin(1, -s2)
        else:
            g = Poly.from_coeffs([1, r.choice([-2, -1, 1, 2]), r.choice([2, 3, 5])])
            if issq(int(g.coef(1) ** 2 - 4 * g.coef(0))):
                continue
        f = lin(1, -rt) * g
        which = r.choice([2, 1])
        k = int(f.coef(which))
        if k == 0 or len(f.t) < 4:
            continue
        others = Poly({e: c for e, c in f.t.items() if e != (which,)})
        # k에 관한 식 f(rt) = 0 은 rt^which ≠ 0 이므로 k 하나
        assert rt ** which != 0 and F(-others(rt), rt ** which) == k
        break
    roots = sorted([rt] + ([s1, s2] if len(g.t) and issq(int(g.coef(1) ** 2 - 4 * g.coef(0))) else []))
    if len(roots) == 3:
        cnt = {t: roots.count(t) for t in roots}
        fac = [(lin(1, -t), e) for t, e in sorted(cnt.items())]
    else:
        fac = [(lin(1, -rt), 1), (g, 1)]
    assert fprod(fac) == f
    shown = "x^3" + ("" if which == 2 else mono(f.coef(2), (2,), ("x",), False)) + (" + kx^2" if which == 2 else "") + (" + kx" if which == 1 else mono(f.coef(1), (1,), ("x",), False)) + sgn(f.coef(0))
    q, _ = f.divmod(lin(1, -rt))
    ans = fstr(fac)
    prompt = ("다항식 f(x) = %s가 %s로 나누어떨어질 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 상수 k의 값을 구하시오.\n(2) f(x)를 계수가 정수인 범위에서 인수분해하시오.") % (shown, xm(rt))
    return dict(type="essay", prompt=prompt, answer="(1) k = %s (2) %s" % (num(k), ans), h=58,
                model="(1) 인수정리에 의해 f(%d) = 0이므로 k = %d. (2) f(x) = %s를 조립제법으로 %s로 나누면 몫이 %s이므로 f(x) = %s." % (rt, k, pstr(f), xm(rt), pstr(q), ans),
                keyPoints=["f(%d) = 0" % rt, "k = %d" % k, "몫 %s" % pstr(q), ans],
                rubric=[{"text": "인수정리로 f(%d) = 0 을 세움" % rt, "points": 2}, {"text": "(1) k = %d" % k, "points": 2},
                        {"text": "조립제법이나 직접 나눗셈으로 몫 %s 을 구함" % pstr(q), "points": 3}, {"text": "(2) %s" % ans, "points": 3}],
                topic="인수정리를 이용한 인수분해", level="상")


def xm(k):
    return linstr(1, -k)


def s16(r):
    a, b, c = Poly.var(0, 3), Poly.var(1, 3), Poly.var(2, 3)
    T = (a - b) * (b - c) * (c - a)
    forms = [("a^2(b − c) + b^2(c − a) + c^2(a − b)", a * a * (b - c) + b * b * (c - a) + c * c * (a - b)),
             ("ab(a − b) + bc(b − c) + ca(c − a)", a * b * (a - b) + b * c * (b - c) + c * a * (c - a)),
             ("a(b^2 − c^2) + b(c^2 − a^2) + c(a^2 − b^2)", a * (b * b - c * c) + b * (c * c - a * a) + c * (a * a - b * b)),
             ("a^2(c − b) + b^2(a − c) + c^2(b − a)", a * a * (c - b) + b * b * (a - c) + c * c * (b - a))]
    ex, E = r.choice(forms)
    sg = 1 if E == T else -1
    assert E == T * sg
    while True:
        p, q = r.choice([-4, -3, -2, -1, 1, 2, 3, 5]), r.choice([-3, -2, -1, 1, 2, 4])
        if p + q != 0:
            break
    ca = -(p + q)
    val = sg * p * q * ca
    # 실제 수로 확인
    A0 = 7; B0 = A0 - p; C0 = B0 - q
    assert E(A0, B0, C0) == val
    fac = ("(a − b)(b − c)(c − a)" if sg == 1 else "−(a − b)(b − c)(c − a)")
    prompt = ("다항식 %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 주어진 식을 인수분해하시오.\n(2) a − b = %d, b − c = %d일 때, 주어진 식의 값을 구하시오.") % (ex, p, q)
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (fac, pnum(val)), h=70,
                model="(1) a에 대한 내림차순으로 정리하면 %s = %s. (2) c − a = −{(a − b) + (b − c)} = %d이므로 값은 %s(%d)×(%d)×(%d) = %s." % (pabc(E), fac, ca, "" if sg == 1 else "−", p, q, ca, num(val)),
                keyPoints=["a에 대한 내림차순 정리", "(1) %s" % fac, "c − a = %d" % ca, "(2) %s" % num(val)],
                rubric=[{"text": "한 문자(a)에 대하여 내림차순으로 정리함", "points": 4}, {"text": "(1) %s (인수의 순서·부호만 다른 같은 식도 인정. 예: (a − b)(b − c)(c − a) = −(a − b)(b − c)(a − c))" % fac, "points": 4},
                        {"text": "c − a = %d 을 구함" % ca, "points": 3}, {"text": "(2) %s" % num(val), "points": 3}],
                topic="세 문자를 포함한 식의 인수분해", level="최상")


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


if __name__ == "__main__":
    run(META, [J(balanced(g)) for g in (q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16)])
