#!/usr/bin/env python3
"""확통-03 이항정리 (p-binom) — ③ 응용·심화 학교 시험형 20회 (2층 확통팀, 2026-12-22).
범위(2022 개정 확률과 통계): 이항정리와 일반항, 전개식의 계수, 파스칼의 삼각형, 이항계수의 성질(합 2^n, 교대합 0, 홀·짝 번째 합 2^(n−1), ₙCᵣ = ₙ₋₁Cᵣ₋₁ + ₙ₋₁Cᵣ).
모든 정답은 다항식을 직접 곱해(전개) 얻은 계수로 구하고, 일반항 공식으로 다시 assert."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pst_lib import *

META = dict(unit="p-binom", tag="확통-03", title="이항정리", grade="확률과 통계")


# ------------------------------------------------------------------ 다항식(로랑) 도구: {지수: 계수}
def pmul(A, B):
    out = {}
    for ea, ca in A.items():
        for eb, cb in B.items():
            out[ea + eb] = out.get(ea + eb, 0) + ca * cb
    return {e: c for e, c in out.items() if c != 0}


def ppow(A, n):
    out = {0: 1}
    for _ in range(n):
        out = pmul(out, A)
    return out


def padd(A, B):
    out = dict(A)
    for e, c in B.items():
        out[e] = out.get(e, 0) + c
    return {e: c for e, c in out.items() if c != 0}


def mono(c, e, var="x"):
    """|c|·x^e 의 표기 (부호는 따로)"""
    c = abs(c)
    if e == 0:
        return str(c)
    if e < 0:
        assert e == -1
        return "[[%d/%s]]" % (c, var)
    v = var if e == 1 else "%s^%d" % (var, e)
    return v if c == 1 else "%d%s" % (c, v)


def bx(t1, t2, var="x"):
    """(c1 x^e1 ± c2 x^e2) 표기"""
    (c1, e1), (c2, e2) = t1, t2
    return "(%s%s %s %s)" % ("−" if c1 < 0 else "", mono(c1, e1, var), "−" if c2 < 0 else "+", mono(c2, e2, var))


def nm(v):
    """풀이용 수 표기: 음수는 − 기호"""
    return str(v).replace("-", "−")


def par(c, e):
    """일반항 안의 항 표기: x, 2, (2x), (−3), ([[2/x]])"""
    t = ("−" if c < 0 else "") + mono(c, e)
    return t if (c > 0 and (e == 0 or (c == 1 and e > 0))) else "(%s)" % t


def one(s, a):
    """둘째 항의 계수가 1이면 풀이에서 '× 1^r', '× 1^4' 같은 군더더기를 지운다"""
    import re
    return re.sub(r" × 1\^\w+| × 1(?= =)", "", s) if a == 1 else s


def sg(c):
    """풀이용: 음수는 괄호"""
    return "(−%d)" % -c if c < 0 else str(c)


def xe(e):
    return "상수항" if e == 0 else "x의 계수" if e == 1 else "[[1/x]]의 계수" if e == -1 else "x^%d의 계수" % e if e > 0 else "[[1/x^%d]]의 계수" % -e


def gen_term(n, t1, t2):
    """일반항 풀이 문장: ₙCᵣ (첫째항)^(n−r) (둘째항)^r"""
    (c1, e1), (c2, e2) = t1, t2
    return "일반항은 %s × %s^(%d − r) × %s^r" % (nC(n, "r"), par(c1, e1), n, par(c2, e2))


def coef_formula(n, t1, t2, target):
    """일반항으로 계수 구하기 (없으면 None) → (r, 값)"""
    (c1, e1), (c2, e2) = t1, t2
    hits = [(k, comb(n, k) * c1 ** (n - k) * c2 ** k) for k in range(n + 1) if e1 * (n - k) + e2 * k == target]
    assert len(hits) <= 1
    return hits[0] if hits else None


def coef(n, t1, t2, target):
    P = ppow({t1[1]: t1[0], t2[1]: t2[0]}, n)
    v = P.get(target, 0)
    h = coef_formula(n, t1, t2, target)
    assert v == (h[1] if h else 0)
    return v, h


def csum(n, ks, sign=None):
    """이항계수의 합 표기 ₙC₀ + ₙC₁ + …"""
    return " + ".join(nC(n, k) for k in ks)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        n = r.randint(4, 8)
        a = r.choice([1, 2, 3, -1, -2, 2, 3])
        k = r.randint(1, n - 1)
        v, h = coef(n, (1, 1), (a, 0), k)
        if abs(v) <= 3000 and not (a == 1 and r.random() < 0.6):
            break
    rr = h[0]
    wrong = [comb(n, k), comb(n, k) * a ** k, -v, comb(n, k) * abs(a) ** (n - k) if a < 0 else comb(n, k - 1) * a ** (n - k + 1), comb(n, rr) * a ** max(rr - 1, 0), abs(a) ** rr, v * 2, comb(n - 1, k) * a ** rr]
    ch, an = mcq(r, v, wrong)
    return dict(type="mc", prompt="%s^%d의 전개식에서 %s는?" % (bx((1, 1), (a, 0)), n, xe(k)), choices=ch, answer=an,
                why=("%s. x^%d이 되려면 r = %d이므로 %s × %s = %d." % (gen_term(n, (1, 1), (a, 0)), k, rr, nC(n, rr), pw(a, rr), v)).replace("x^1이", "x가").replace("= -", "= −"),
                topic="이항정리(전개식의 계수)", level="하")


def q2(r):
    while True:
        n = r.randint(4, 6)
        a = r.choice([2, 3, 2])
        b = r.choice([1, -1, 2, -2, 3, -3, -1])
        k = r.randint(1, n - 1)
        two = r.random() < 0.4
        v, h = coef(n, (a, 1), (b, 0), k)
        if abs(v) <= 6000 and gcd(a, abs(b)) == 1:
            break
    rr = h[0]
    if two:
        expr = "(%s %s %s)^%d" % (mono(a, 1), "−" if b < 0 else "+", mono(b, 1, "y"), n)
        tgt = ("x^%d" % k if k > 1 else "x") + ("y^%d" % (n - k) if n - k > 1 else "y")
        q = "%s의 전개식에서 %s의 계수는?" % (expr, tgt)
    else:
        q = "%s^%d의 전개식에서 %s는?" % (bx((a, 1), (b, 0)), n, xe(k))
    wrong = [comb(n, k), -v, comb(n, k) * a ** k, comb(n, k) * b ** rr, comb(n, k) * a ** rr * b ** k, a ** k * b ** rr, v // 2 if v % 2 == 0 else v * 2, comb(n, k) * abs(b) ** rr]
    ch, an = mcq(r, v, wrong)
    return dict(type="mc", prompt=q, choices=ch, answer=an,
                why="일반항 %s × (%dx)^(%d − r) × %s^r에서 r = %d이므로 %s × %s × %s = %s." % (nC(n, "r"), a, n, ("(%s)" % (("−" if b < 0 else "") + mono(b, 1 if two else 0, "y"))) if (two or b < 0) else str(b), rr, nC(n, rr), pw(a, k), pw(b, rr), nm(v)),
                topic="이항정리(계수가 있는 식)", level="하")


def q3(r):
    kind = r.choice(["전체", "n찾기", "1부터", "양끝뺌"])
    n = r.randint(5, 10)
    full = sum(comb(n, k) for k in range(n + 1))
    assert full == 2 ** n
    lhs = "%s + %s + %s + … + %s" % (nC(n, 0), nC(n, 1), nC(n, 2), nC(n, n))
    if kind == "전체":
        ans = full; prompt = "%s의 값은?" % lhs
        wrong = [2 ** n - 1, 2 ** (n - 1), 2 ** (n + 1), n * n, 2 * n, 2 ** n - 2, factorial(n) if n < 7 else 2 ** n + 2]
        why = "(1 + x)^%d의 전개식에 x = 1을 대입하면 2^%d = %d." % (n, n, full)
    elif kind == "n찾기":
        ans = n; prompt = "ₙC₀ + ₙC₁ + ₙC₂ + … + ₙCₙ = %d을 만족시키는 자연수 n의 값은?" % full
        prompt = prompt.replace("%d을" % full, jo(full, "을", "를"))
        assert [m for m in range(1, 30) if 2 ** m == full] == [n]
        wrong = [n - 1, n + 1, n - 2, n + 2, n + 3, n - 3]
        why = "ₙC₀ + ₙC₁ + … + ₙCₙ = 2^n = %d = 2^%d이므로 n = %d." % (full, n, n)
    elif kind == "1부터":
        ans = sum(comb(n, k) for k in range(1, n + 1)); assert ans == full - 1
        prompt = "%s + %s + %s + … + %s의 값은?" % (nC(n, 1), nC(n, 2), nC(n, 3), nC(n, n))
        wrong = [full, full - 2, 2 ** (n - 1), 2 ** (n - 1) - 1, full + 1, 2 ** (n + 1) - 1]
        why = "2^%d에서 %s = 1을 빼면 %d." % (n, nC(n, 0), ans)
    else:
        ans = sum(comb(n, k) for k in range(1, n)); assert ans == full - 2
        prompt = "%s + %s + %s + … + %s의 값은?" % (nC(n, 1), nC(n, 2), nC(n, 3), nC(n, n - 1))
        wrong = [full, full - 1, 2 ** (n - 1), 2 ** (n - 1) - 2, full + 2, 2 ** (n - 1) - 1]
        why = "2^%d에서 %s = 1과 %s = 1을 빼면 %d." % (n, nC(n, 0), nC(n, n), ans)
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="이항계수의 합", level="하")


def q4(r):
    while True:
        n = r.choice([4, 5, 6, 7, 8])
        a = r.choice([1, 2, 3, -1, -2, 2, -3])
        target = r.choice([0, 0, 2, -2, 1, -1, 4, 3])
        v, h = coef(n, (1, 1), (a, -1), target)
        if h and 0 < h[0] < n and abs(v) <= 3000 and not (a == 1 and r.random() < 0.5):
            break
    rr = h[0]
    wrong = [comb(n, rr), -v, comb(n, rr) * a ** (n - rr), comb(n, rr) * abs(a), a ** rr, comb(n, rr - 1) * a ** (rr - 1), v * 2, comb(n, rr + 1) * a ** (rr + 1) if rr + 1 <= n else v + 1]
    ch, an = mcq(r, v, wrong)
    return dict(type="mc", prompt="%s^%d의 전개식에서 %s%s?" % (bx((1, 1), (a, -1)), n, xe(target), "은" if target == 0 else "는"), choices=ch, answer=an,
                why=one("일반항은 %s × %s^r × x^(%d − 2r). %d − 2r = %s에서 r = %d이므로 %s × %s = %s." % (nC(n, "r"), sg(a), n, n, nm(target), rr, nC(n, rr), pw(a, rr), nm(v)), a),
                topic="이항정리(분수 꼴 항)", level="중")


def q5(r):
    while True:
        n = r.choice([4, 5, 6, 7])
        a = r.choice([1, 2, -1, -2, 3, 2])
        c1 = r.choice([1, 1, 2])
        v_all = ppow({2: c1, -1: a}, n)
        target = r.choice(sorted(v_all))
        v, h = coef(n, (c1, 2), (a, -1), target)
        if h and 0 < h[0] < n and abs(v) <= 4000 and -2 <= target <= 8 and not (a == 1 and c1 == 1 and r.random() < 0.6):
            break
    rr = h[0]
    wrong = [comb(n, rr), -v, comb(n, rr) * a ** rr if c1 != 1 else comb(n, rr) * abs(a) ** (n - rr), comb(n, rr) * c1 ** (n - rr), a ** rr * c1 ** (n - rr), comb(n, rr - 1) * c1 ** (n - rr + 1) * a ** (rr - 1), v * 2, comb(n, rr) * c1 ** rr * a ** (n - rr)]
    ch, an = mcq(r, v, wrong)
    return dict(type="mc", prompt="%s^%d의 전개식에서 %s%s?" % (bx((c1, 2), (a, -1)), n, xe(target), "은" if target == 0 else "는"), choices=ch, answer=an,
                why="일반항은 %s × %s%s^r × x^(%d − 3r). %d − 3r = %s에서 r = %d이므로 %s × %s%s = %s." % (
                    nC(n, "r"), "%d^(%d − r) × " % (c1, n) if c1 != 1 else "", sg(a), 2 * n, 2 * n, nm(target), rr, nC(n, rr), (pw(c1, n - rr) + " × ") if c1 != 1 else "", pw(a, rr), nm(v)),
                topic="이항정리(일반항)", level="중")


def q6(r):
    while True:
        n = r.randint(4, 7)
        a = r.randint(2, 5)
        k = r.randint(1, n - 1)
        form = r.choice(["x+a", "ax+1", "x+a/x"])
        if form == "x+a":
            f = lambda t: coef(n, (1, 1), (t, 0), k)[0]; expr = "(x + a)^%d" % n; tq = xe(k)
            why = "%s의 %s는 %s × a^%d = %%d이므로 a^%d = %d, a = %d." % (expr, tq, nC(n, n - k), n - k, n - k, a ** (n - k), a)
        elif form == "ax+1":
            f = lambda t: coef(n, (t, 1), (1, 0), k)[0]; expr = "(ax + 1)^%d" % n; tq = xe(k)
            why = "%s의 %s는 %s × a^%d = %%d이므로 a^%d = %d, a = %d." % (expr, tq, nC(n, k), k, k, a ** k, a)
        else:
            if (n - k) % 2:
                continue
            rr = (n - k) // 2
            if rr == 0:
                continue
            f = lambda t: coef(n, (1, 1), (t, -1), k)[0]; expr = "(x + [[a/x]])^%d" % n; tq = xe(k)
            why = "%s의 일반항은 %s a^r x^(%d − 2r). r = %d일 때 %s × a^%d = %%d이므로 a^%d = %d, a = %d." % (expr, nC(n, "r"), n, rr, nC(n, rr), rr, rr, a ** rr, a)
        c = f(a)
        sol = [t for t in range(1, 40) if f(t) == c]
        if sol == [a] and c <= 20000:
            break
    why = why % c
    wrong = [a + 1, a - 1, a + 2, a * 2, a * a, a - 2, a + 3]
    ch, an = mcq(r, a, wrong, lo=0)
    return dict(type="mc", prompt="%s의 전개식에서 %s가 %d일 때, 양수 a의 값은?" % (expr, tq, c), choices=ch, answer=an, why=why, topic="계수 조건으로 미지수 구하기", level="중")


def q7(r):
    while True:
        kind = r.choice(["일차곱", "두이항", "이차곱"])
        if kind == "일차곱":
            p, q, n = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, -1, -2]), r.randint(4, 6)
            if p == q:
                continue
            k = r.randint(2, n - 1)
            A, B = {1: 1, 0: p}, ppow({1: 1, 0: q}, n)
            expr = "%s%s^%d" % (bx((1, 1), (p, 0)), bx((1, 1), (q, 0)), n)
            c1, c2 = B.get(k - 1, 0), B.get(k, 0)
            assert c1 == comb(n, k - 1) * q ** (n - k + 1) and c2 == comb(n, k) * q ** (n - k)
            why = "%s^%d에서 x^%d의 계수 %s, x^%d의 계수 %s. x × (x^%d 항) + %s × (x^%d 항)이므로 %s + %s × %s = %%s." % (bx((1, 1), (q, 0)), n, k - 1, nm(c1), k, nm(c2), k - 1, sg(p), k, nm(c1), sg(p), sg(c2))
            wr = [c1, c2, c1 + c2, c1 - p * c2, p * c1 + c2, c2 * p]
        elif kind == "두이항":
            m, n, a = r.randint(2, 4), r.randint(3, 5), r.choice([2, -1, -2, 3])
            k = r.choice([2, 2, 3])
            A, B = ppow({1: 1, 0: 1}, m), ppow({1: a, 0: 1}, n)
            expr = "(1 + x)^%d%s^%d" % (m, bx((1, 0), (a, 1)), n)
            parts = [(i, k - i, A.get(i, 0), B.get(k - i, 0)) for i in range(k + 1)]
            why = "(1 + x)^%d의 x^i의 계수와 %s^%d의 x^(%d − i)의 계수를 곱해 더하면 %s = %%s." % (m, bx((1, 0), (a, 1)), n, k, " + ".join("%d × %s" % (x_, sg(y_)) for _, _, x_, y_ in parts))
            wr = [A.get(k, 0), B.get(k, 0), A.get(k, 0) + B.get(k, 0), A.get(k, 0) * B.get(k, 0), comb(m + n, k), comb(m + n, k) * a]
        else:
            p, q, n = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, -1, -2]), r.randint(4, 6)
            k = r.randint(2, n)
            A, B = {2: 1, 0: p}, ppow({1: 1, 0: q}, n)
            expr = "%s%s^%d" % (bx((1, 2), (p, 0)), bx((1, 1), (q, 0)), n)
            c1, c2 = B.get(k - 2, 0), B.get(k, 0)
            why = "%s^%d에서 x^%d의 계수 %s, x^%d의 계수 %s. x^2 × (x^%d 항) + %s × (x^%d 항)이므로 %s + %s × %s = %%s." % (bx((1, 1), (q, 0)), n, k - 2, nm(c1), k, nm(c2), k - 2, sg(p), k, nm(c1), sg(p), sg(c2))
            why = why.replace("x^0의 계수", "상수항").replace("(x^0 항)", "(상수항)").replace("x^1의", "x의").replace("(x^1 항)", "(x 항)")
            wr = [c1, c2, c1 + c2, c1 - p * c2, p * c1 + c2, c2 * p]
        v = pmul(A, B).get(k, 0)
        if v != 0 and abs(v) <= 3000:
            break
    why = (why % nm(v)).replace("x^1의", "x의").replace("(x^1 항)", "(x 항)")
    ch, an = mcq(r, v, wr + [-v, v * 2])
    return dict(type="mc", prompt="%s의 전개식에서 %s는?" % (expr, xe(k)), choices=ch, answer=an, why=why, topic="두 식의 곱의 전개식", level="중")


def q8(r):
    n = r.randint(5, 11)
    kind = r.choice(["짝", "홀", "교대", "반"])
    if kind == "짝":
        ks = list(range(0, n + 1, 2)); ans = sum(comb(n, k) for k in ks); assert ans == 2 ** (n - 1)
        prompt = "%s의 값은?" % ("%s + %s + %s + … + %s" % (nC(n, 0), nC(n, 2), nC(n, 4), nC(n, ks[-1])) if len(ks) > 4 else csum(n, ks))
        why = "짝수 번째(r이 짝수) 이항계수의 합은 2^(%d − 1) = %d." % (n, ans)
        wrong = [2 ** n, 2 ** (n - 1) - 1, 2 ** (n - 2), 2 ** n - 1, 2 ** (n - 1) + 1, 2 ** (n + 1)]
    elif kind == "홀":
        ks = list(range(1, n + 1, 2)); ans = sum(comb(n, k) for k in ks); assert ans == 2 ** (n - 1)
        prompt = "%s의 값은?" % ("%s + %s + %s + … + %s" % (nC(n, 1), nC(n, 3), nC(n, 5), nC(n, ks[-1])) if len(ks) > 4 else csum(n, ks))
        why = "r이 홀수인 이항계수의 합은 2^(%d − 1) = %d." % (n, ans)
        wrong = [2 ** n, 2 ** (n - 1) - 1, 2 ** (n - 2), 2 ** n - 1, 2 ** (n - 1) + 1, 2 ** (n + 1)]
    elif kind == "교대":
        # ₙC₀ − ₙC₁ + ₙC₂ − … 의 앞부분을 뺀 꼴: ₙC₁ − ₙC₂ + ₙC₃ − … + (−1)^(n−1) ₙCₙ = 1
        ans = sum((-1) ** (k - 1) * comb(n, k) for k in range(1, n + 1)); assert ans == 1
        last = "%s %s" % ("+" if n % 2 else "−", nC(n, n))
        prompt = "%s − %s + %s − … %s의 값은?" % (nC(n, 1), nC(n, 2), nC(n, 3), last)
        why = "%s − %s + %s − … = 0이므로 구하는 값은 %s = 1." % (nC(n, 0), nC(n, 1), nC(n, 2), nC(n, 0))
        wrong = [0, -1, 2, 2 ** (n - 1), n, -2, 3]
    else:
        m = 2 * r.randint(3, 5) + 1          # 홀수 n: 앞쪽 절반의 합 = 2^(n−1)
        n = m
        h = (m - 1) // 2
        ans = sum(comb(m, k) for k in range(0, h + 1)); assert ans == 2 ** (m - 1)
        prompt = "%s + %s + %s + … + %s의 값은?" % (nC(m, 0), nC(m, 1), nC(m, 2), nC(m, h))
        why = "%s = %s이므로 앞쪽 절반의 합은 전체 2^%d의 절반인 2^%d = %d." % (nC(m, "r"), nC(m, "%d−r" % m).replace("₋r", "₋ᵣ"), m, m - 1, ans)
        wrong = [2 ** m, 2 ** (m - 1) - 1, 2 ** (m - 2), 2 ** m - 1, 2 ** (m - 1) + comb(m, h), 2 ** (m - 1) - comb(m, h)]
    ch, an = mcq(r, ans, wrong, step=1 if kind == "교대" else None)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="이항계수의 성질", level="중")


def q9(r):
    kind = r.choice(["hockey2", "hockey3", "pascal", "diag"])
    if kind in ("hockey2", "hockey3"):
        j = 2 if kind == "hockey2" else 3
        n = r.randint(j + 3, j + 7)
        ans = sum(comb(m, j) for m in range(j, n + 1)); assert ans == comb(n + 1, j + 1)
        prompt = "%s + %s + %s + … + %s의 값은?" % (nC(j, j), nC(j + 1, j), nC(j + 2, j), nC(n, j))
        why = "%s = %s로 바꾸고 %s를 거듭 쓰면 합은 %s = %d." % (nC(j, j), nC(j + 1, j + 1), "ₙ₋₁Cᵣ₋₁ + ₙ₋₁Cᵣ = ₙCᵣ", nC(n + 1, j + 1), ans)
        wrong = [comb(n + 1, j), comb(n, j + 1), comb(n + 2, j + 1), comb(n, j), comb(n + 1, j + 1) - 1, comb(n + 1, j + 2)]
    elif kind == "diag":
        j = r.choice([2, 3])
        n = r.randint(3, 6)
        ans = sum(comb(j + i, i) for i in range(0, n + 1)); assert ans == comb(j + n + 1, n)
        prompt = "%s + %s + %s + … + %s의 값은?" % (nC(j, 0), nC(j + 1, 1), nC(j + 2, 2), nC(j + n, n))
        why = "%s = %s로 바꾸고 %s를 거듭 쓰면 합은 %s = %d." % (nC(j, 0), nC(j + 1, 0), "ₙ₋₁Cᵣ₋₁ + ₙ₋₁Cᵣ = ₙCᵣ", nC(j + n + 1, n), ans)
        wrong = [comb(j + n, n), comb(j + n + 1, n + 1), comb(j + n + 2, n), comb(j + n, n - 1), ans - 1, comb(j + n + 1, n - 1)]
    else:
        n, k = r.randint(6, 11), r.randint(2, 4)
        # ₙ₋₁Cₖ₋₁ + ₙ₋₁Cₖ = ₙCₖ 를 두 번 쓰는 꼴: ₙ₋₂Cₖ₋₂ + 2·ₙ₋₂Cₖ₋₁ + ₙ₋₂Cₖ = ₙCₖ
        ans = comb(n - 2, k - 2) + 2 * comb(n - 2, k - 1) + comb(n - 2, k); assert ans == comb(n, k)
        prompt = "%s + 2 × %s + %s의 값은?" % (nC(n - 2, k - 2), nC(n - 2, k - 1), nC(n - 2, k))
        why = "(%s + %s) + (%s + %s) = %s + %s = %s = %d." % (nC(n - 2, k - 2), nC(n - 2, k - 1), nC(n - 2, k - 1), nC(n - 2, k), nC(n - 1, k - 1), nC(n - 1, k), nC(n, k), ans)
        wrong = [comb(n - 1, k), comb(n - 1, k - 1), comb(n, k - 1), comb(n, k + 1), comb(n - 2, k - 2) + comb(n - 2, k - 1) + comb(n - 2, k), comb(n + 1, k)]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="파스칼의 삼각형의 성질", level="중상")


def q10(r):
    while True:
        j = r.choice([1, 2, 2, 3])
        s0 = r.choice([1, 1, j, 2])
        n = r.randint(max(j, s0) + 3, 9)
        S = {}
        for m in range(s0, n + 1):
            S = padd(S, ppow({0: 1, 1: 1}, m))
        ans = S.get(j, 0)
        form = comb(n + 1, j + 1) - comb(max(s0, j), j + 1)
        assert ans == form == sum(comb(m, j) for m in range(max(s0, j), n + 1))
        if ans >= 10:
            break
    terms = ["(1 + x)" if m == 1 else "(1 + x)^%d" % m for m in (s0, s0 + 1, s0 + 2)]
    prompt = "다항식 %s + %s + %s + … + (1 + x)^%d의 전개식에서 %s는?" % (terms[0], terms[1], terms[2], n, xe(j))
    lo_ = max(s0, j)
    why = "각 식의 x^%d의 계수를 더하면 %s + %s + … + %s = %s%s = %d." % (j, nC(lo_, j), nC(lo_ + 1, j), nC(n, j), nC(n + 1, j + 1), (" − %s" % nC(lo_, j + 1)) if comb(lo_, j + 1) else "", ans)
    why = why.replace("x^1의", "x의")
    wrong = [comb(n, j), comb(n + 1, j), comb(n, j + 1), comb(n + 1, j + 1), comb(n + 2, j + 1), ans + comb(n, j), ans - comb(n, j), ans - 1]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="이항계수의 합(수능형)", level="상")


def q11(r):
    while True:
        kind = r.choice(["값", "n찾기", "교대", "부등식"])
        a = r.choice([2, 3, 4, 2])
        n = r.randint(4, 8)
        if kind == "값":
            ans = sum(comb(n, k) * a ** k for k in range(n + 1)); assert ans == (1 + a) ** n
            prompt = "%s + %d × %s + %d^2 × %s + … + %d^%d × %s의 값은?" % (nC(n, 0), a, nC(n, 1), a, nC(n, 2), a, n, nC(n, n))
            why = "(1 + x)^%d의 전개식에 x = %d%s 대입하면 %d^%d = %d." % (n, a, "을" if BAT[str(a)] else "를", 1 + a, n, ans)
            wrong = [a ** n, 2 ** n, (1 + a) ** n - 1, (1 + a) ** (n - 1), (1 + a) ** (n + 1), n * a ** 2, a ** n + 1]
        elif kind == "n찾기":
            tot = sum(comb(n, k) * a ** k for k in range(n + 1))
            ans = n
            assert [m for m in range(1, 40) if (1 + a) ** m == tot] == [n]
            prompt = "ₙC₀ + %d × ₙC₁ + %d^2 × ₙC₂ + … + %d^n × ₙCₙ = %d을 만족시키는 자연수 n의 값은?" % (a, a, a, tot)
            prompt = prompt.replace("%d을 만족" % tot, jo(tot, "을", "를") + " 만족")
            why = "좌변은 (1 + %d)^n = %d^n이고 %d = %d^%d이므로 n = %d." % (a, 1 + a, tot, 1 + a, n, n)
            wrong = [n - 1, n + 1, n - 2, n + 2, n + 3, a]
        elif kind == "교대":
            ans = sum(comb(n, k) * (-a) ** k for k in range(n + 1)); assert ans == (1 - a) ** n
            if a == 2 and r.random() < 0.5:
                continue
            last = "%s %d^%d × %s" % ("+" if n % 2 == 0 else "−", a, n, nC(n, n))
            prompt = "%s − %d × %s + %d^2 × %s − … %s의 값은?" % (nC(n, 0), a, nC(n, 1), a, nC(n, 2), last)
            why = "(1 + x)^%d의 전개식에 x = −%d%s 대입하면 (−%d)^%d = %s." % (n, a, "을" if BAT[str(a)] else "를", a - 1, n, nm(ans))
            wrong = [-ans, (1 + a) ** n, 0, 1, -1, a ** n, -(a ** n), 2 ** n]
        else:
            lo_, hi_ = r.choice([(100, 300), (200, 600), (500, 1500), (1000, 3000), (50, 150), (300, 900)])
            sols_ = [m for m in range(1, 30) if lo_ < sum(comb(m, k) for k in range(1, m + 1)) < hi_]
            if len(sols_) != 1:
                continue
            ans = sols_[0]
            prompt = "부등식 %d < ₙC₁ + ₙC₂ + ₙC₃ + … + ₙCₙ < %d을 만족시키는 자연수 n의 값은?" % (lo_, hi_)
            prompt = prompt.replace("%d을 만족" % hi_, jo(hi_, "을", "를") + " 만족")
            why = "ₙC₁ + … + ₙCₙ = 2^n − 1이므로 %d < 2^n < %d. 2^%d = %d이므로 n = %d." % (lo_ + 1, hi_ + 1, ans, 2 ** ans, ans)
            wrong = [ans - 1, ans + 1, ans - 2, ans + 2, ans + 3]
        break
    ch, an = mcq(r, ans, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="이항정리의 활용(대입)", level="상")


def q12(r):
    while True:
        base, mod, t = r.choice([(11, 100, 10), (21, 400, 20), (31, 900, 30), (9, 100, 10), (19, 400, 20), (11, 1000, 10), (41, 1600, 40), (51, 2500, 50), (99, 10000, 100)])
        n = r.randint(6, 29)
        ans = pow(base, n, mod)
        sign = 1 if base > t else -1
        if mod == t * t:
            form = (sign ** n * (1 + sign * n * t)) % mod if sign == 1 else ((-1) ** n * (1 - n * t)) % mod
        else:   # 11^n mod 1000: 1 + 10n + 100·C(n,2)
            form = (1 + 10 * n + 100 * comb(n, 2)) % mod
        assert ans == form
        if ans not in (0, 1) and (n * t) % mod != 0:
            break
    if mod == t * t and sign == 1:
        why = "%d^%d = (1 + %d)^%d = 1 + %d × %d + (%d^2의 배수)이므로 1 + %d = %d을 %d으로 나눈 나머지 %d." % (base, n, t, n, n, t, t, n * t, 1 + n * t, mod, ans)
    elif mod == t * t:
        why = "%d^%d = (%d − 1)^%d에서 %d^2의 배수가 아닌 항은 끝의 두 항 %s뿐이다. %d을 %d으로 나눈 나머지는 %d." % (
            base, n, t, n, t, ("−%d × %d + 1" % (n, t)) if n % 2 == 0 else ("%d × %d − 1" % (n, t)), (1 - n * t) if n % 2 == 0 else (n * t - 1), mod, ans)
    else:
        why = "%d^%d = (1 + 10)^%d = 1 + %d × 10 + %s × 10^2 + (1000의 배수)이므로 1 + %d + %d = %d을 1000으로 나눈 나머지 %d." % (
            base, n, n, n, nC(n, 2), 10 * n, 100 * comb(n, 2), 1 + 10 * n + 100 * comb(n, 2), ans)
    wrong = [(n * t) % mod, (1 + n * t + t) % mod, (ans + t) % mod, (ans - t) % mod, (mod - ans) % mod, 1, (ans + 2 * t) % mod, (base * n) % mod, (ans + mod // 2) % mod]
    ch, an = mcq(r, ans, [w for w in wrong if 0 <= w < mod], lo=-1, hi=mod, step=t)
    return dict(type="mc", prompt="%d^%d을 %s 나눈 나머지는?" % (base, n, jo(mod, "으로", "로")), choices=ch, answer=an, why=why, topic="이항정리와 나머지(수능형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        n = r.choice([5, 6, 7, 8, 9])
        e1 = r.choice([1, 2, 2])
        a = r.choice([2, -2, 3, -1, -3, 2])
        c1 = r.choice([1, 1, 2]) if e1 == 2 else 1
        P = ppow({e1: c1, -1: a}, n)
        target = r.choice([0, 0, 0, 1, 2, 3, -1])
        v, h = coef(n, (c1, e1), (a, -1), target)
        if h and 0 < h[0] < n and abs(v) <= 6000:
            break
    rr = h[0]
    return dict(type="short", prompt=("%s^%d의 전개식에서 %s를 구하시오." % (bx((c1, e1), (a, -1)), n, xe(target))).replace("상수항를", "상수항을"),
                answer=str(v), accept=list(dict.fromkeys([str(v), str(v).replace("-", "−")])),
                why="일반항 %s × %s%s^r × x^(%d − %dr)에서 %d − %dr = %s, r = %d이므로 %s × %s%s = %s." % (
                    nC(n, "r"), ("%d^(%d − r) × " % (c1, n)) if c1 != 1 else "", sg(a), e1 * n, e1 + 1, e1 * n, e1 + 1, nm(target), rr, nC(n, rr), (pw(c1, n - rr) + " × ") if c1 != 1 else "", pw(a, rr), nm(v)),
                topic="이항정리(일반항)", level="중")


def s14(r):
    while True:
        n = r.randint(4, 12)
        j = r.randint(1, 4)
        if j + 1 > n - 1:
            continue
        a = F(j + 1, n - j)
        form = r.choice(["1+ax", "x+a"])
        if form == "1+ax":
            # (1 + ax)^n: x^j 의 계수 ₙCⱼ a^j = x^(j+1) 의 계수 ₙCⱼ₊₁ a^(j+1)
            assert comb(n, j) * a ** j == comb(n, j + 1) * a ** (j + 1)
            expr = "(1 + ax)^%d" % n
            l1, l2 = "%s × a^%d" % (nC(n, j), j), "%s × a^%d" % (nC(n, j + 1), j + 1)
            ja, jb = j, j + 1
        else:
            # (x + a)^n: x^(n−j) 의 계수 ₙCⱼ a^j = x^(n−j−1) 의 계수 ₙCⱼ₊₁ a^(j+1)
            expr = "(x + a)^%d" % n
            l1, l2 = "%s × a^%d" % (nC(n, j), j), "%s × a^%d" % (nC(n, j + 1), j + 1)
            ja, jb = n - j, n - j - 1
        if a.denominator <= 5 and a != 1 and jb >= 1:
            break
    l1, l2 = l1.replace("a^1", "a"), l2.replace("a^1", "a")
    c1, c2 = comb(n, j), comb(n, j + 1)
    return dict(type="essay", prompt="%s의 전개식에서 %s와 %s가 서로 같을 때, 양수 a의 값을 구하시오. (풀이 과정을 쓰시오.)" % (expr, xe(ja), xe(jb)), h=48,
                answer=plain(a),
                model=("%s는 %s = %da^%d, %s는 %s = %da^%d. 두 값이 같고 a > 0이므로 %d = %da, a = %s." % (xe(ja), l1, c1, j, xe(jb), l2, c2, j + 1, c1, c2, plain(a))).replace("a^1,", "a,").replace("a^1.", "a."),
                keyPoints=["%s: %s" % (xe(ja), l1), "%s: %s" % (xe(jb), l2), "a = %s" % plain(a)],
                rubric=[{"text": ("%s를 %s (= %da^%d)로 나타냄" % (xe(ja), l1, c1, j)).replace("a^1)", "a)"), "points": 3},
                        {"text": "%s를 %s (= %da^%d)로 나타냄" % (xe(jb), l2, c2, j + 1), "points": 3},
                        {"text": "a = %s" % plain(a), "points": 2}],
                topic="계수 조건으로 미지수 구하기", level="중상")


def s15(r):
    while True:
        p, q = r.choice([(2, 1), (3, 1), (1, 2), (2, -1), (3, -1), (1, -2), (3, 2), (2, 3), (1, 3), (3, -2), (4, 1), (4, -1)])
        n = r.randint(4, 8)
        P = ppow({1: p, 0: q}, n)          # (px + q)^n = a0 + a1 x + …
        a_ = [P.get(k, 0) for k in range(n + 1)]
        f1, fm1 = (p + q) ** n, (q - p) ** n
        assert sum(a_) == f1 and sum((-1) ** k * a_[k] for k in range(n + 1)) == fm1
        kind = r.choice(["짝", "홀", "a1부터"])
        if kind == "짝":
            ans2 = sum(a_[k] for k in range(0, n + 1, 2)); assert ans2 * 2 == f1 + fm1
            ks = list(range(0, n + 1, 2))
            t2 = "a₀ + a₂ + a₄ + … + a%s의 값을 구하시오." % sb(ks[-1])
            if len(ks) <= 3:
                t2 = "%s의 값을 구하시오." % " + ".join("a" + sb(k) for k in ks)
            m2 = "x = −1을 대입하면 a₀ − a₁ + a₂ − … = %s = %s. (1)의 식과 변끼리 더하면 2(a₀ + a₂ + a₄ + …) = %d + %s = %s이므로 %s." % (pw(q - p, n), nm(fm1), f1, sg(fm1), nm(f1 + fm1), nm(ans2))
            r2 = [("(2) x = −1을 대입하여 a₀ − a₁ + a₂ − … = %s%s 구함" % (nm(fm1), "을" if BAT[str(abs(fm1))[-1]] else "를"), 3), ("(2) 두 식을 더해 %s" % nm(ans2), 3)]
        elif kind == "홀":
            ans2 = sum(a_[k] for k in range(1, n + 1, 2)); assert ans2 * 2 == f1 - fm1
            ks = list(range(1, n + 1, 2))
            t2 = "a₁ + a₃ + a₅ + … + a%s의 값을 구하시오." % sb(ks[-1])
            if len(ks) <= 3:
                t2 = "%s의 값을 구하시오." % " + ".join("a" + sb(k) for k in ks)
            m2 = "x = −1을 대입하면 a₀ − a₁ + a₂ − … = %s = %s. (1)의 식에서 변끼리 빼면 2(a₁ + a₃ + a₅ + …) = %d − %s = %s이므로 %s." % (pw(q - p, n), nm(fm1), f1, sg(fm1), nm(f1 - fm1), nm(ans2))
            r2 = [("(2) x = −1을 대입하여 a₀ − a₁ + a₂ − … = %s%s 구함" % (nm(fm1), "을" if BAT[str(abs(fm1))[-1]] else "를"), 3), ("(2) 두 식을 빼서 %s" % nm(ans2), 3)]
        else:
            ans2 = sum(a_[1:]); a0 = a_[0]; assert a0 == q ** n and ans2 == f1 - a0
            t2 = "a₁ + a₂ + a₃ + … + a%s의 값을 구하시오." % sb(n)
            m2 = "x = 0을 대입하면 a₀ = %s = %s. 따라서 %d − %s = %s." % (pw(q, n), nm(a0), f1, sg(a0), nm(ans2))
            r2 = [("(2) x = 0을 대입하여 a₀ = %s%s 구함" % (nm(a0), "을" if BAT[str(abs(a0))[-1]] else "를"), 3), ("(2) %d − %s = %s" % (f1, sg(a0), nm(ans2)), 3)]
        if abs(f1) > 1 and abs(ans2) <= 5000 and abs(fm1) <= 5000 and f1 != ans2 and ans2 != 0:
            break
    expr = bx((p, 1), (q, 0))
    prompt = ("%s^%d = a₀ + a₁x + a₂x^2 + … + a%sx^%d이 x에 대한 항등식일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) a₀ + a₁ + a₂ + … + a%s의 값을 구하시오.\n(2) %s") % (expr, n, sb(n), n, sb(n), t2)
    return dict(type="essay", prompt=prompt, h=60, answer="(1) %d (2) %d" % (f1, ans2),
                model="(1) x = 1을 대입하면 a₀ + a₁ + … + a%s = %s = %d. (2) %s" % (sb(n), pw(p + q, n), f1, m2),
                keyPoints=["x = 1 대입", "(1) %d" % f1, "(2) %d" % ans2],
                rubric=[{"text": "(1) 양변에 x = 1을 대입함", "points": 2}, {"text": "(1) %d" % f1, "points": 2}] + [{"text": t, "points": pt} for t, pt in r2],
                topic="항등식과 계수의 합", level="상")


def s16(r):
    while True:
        n = r.choice([4, 5, 6, 7, 8])
        c = r.choice([1, 2, -1, -2, 3])
        d = r.choice([1, 2, 3, -1, -2, -3])
        t1 = r.choice([0, 1, 2, -1, -2, 3])
        B = ppow({1: 1, -1: c}, n)
        v1, h1 = coef(n, (1, 1), (c, -1), t1)
        t2 = r.choice([0, 0, 1, 2, 3])
        full = pmul({2: 1, 0: d}, B)
        v2 = full.get(t2, 0)
        ca, cb = B.get(t2 - 2, 0), B.get(t2, 0)        # x^2 × (x^(t2−2) 항) + d × (x^t2 항)
        assert v2 == ca + d * cb
        if h1 and 0 < h1[0] < n and ca != 0 and cb != 0 and v2 != 0 and abs(v2) < 20000 and t1 != t2 and not (abs(c) == 1 and r.random() < 0.6):
            break
    r1 = h1[0]
    ha, hb = coef_formula(n, (1, 1), (c, -1), t2 - 2), coef_formula(n, (1, 1), (c, -1), t2)
    B_ = bx((1, 1), (c, -1))
    xt = lambda e: "상수항" if e == 0 else ("x의 계수" if e == 1 else "[[1/x]]의 계수" if e == -1 else "x^%d의 계수" % e if e > 0 else "[[1/x^%d]]의 계수" % -e)
    xt2 = lambda e: ("[[1/x]] 항" if e == -1 else "[[1/x^%d]] 항" % -e) if e < 0 else ("상수항" if e == 0 else "x 항" if e == 1 else "x^%d 항" % e)
    tgt1 = xe(t1)
    prompt = ("다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) %s^%d의 전개식에서 %s를 구하시오.\n(2) %s%s^%d의 전개식에서 %s를 구하시오."
              % (B_, n, tgt1, bx((1, 2), (d, 0)), B_, n, xe(t2))).replace("상수항를", "상수항을")
    model = ("%s^%d의 일반항은 %s × %s^r × x^(%d − 2r). (1) %d − 2r = %s에서 r = %d이므로 %s × %s = %s. "
             "(2) x^2 × (%s)과 %s × (%s)의 합이다. %d − 2r = %s에서 r = %d, 계수 %s. %d − 2r = %s에서 r = %d, 계수 %s. 따라서 %s + %s × %s = %s.") % (
        B_, n, nC(n, "r"), sg(c), n, n, nm(t1), r1, nC(n, r1), pw(c, r1), nm(v1),
        xt2(t2 - 2), sg(d), xt2(t2), n, nm(t2 - 2), ha[0], nm(ca), n, nm(t2), hb[0], nm(cb), nm(ca), sg(d), sg(cb), nm(v2))
    fin = "%s + %s × %s = %s" % (nm(ca), sg(d), sg(cb), nm(v2))
    model = one(model, c)
    return dict(type="essay", prompt=prompt, h=66, answer="(1) %d (2) %d" % (v1, v2),
                model=model, keyPoints=[one("일반항 %s × %s^r × x^(%d − 2r)" % (nC(n, "r"), sg(c), n), c), "(1) %s" % nm(v1), "(2) " + fin],
                rubric=[{"text": one("일반항 %s × %s^r × x^(%d − 2r)을 구함" % (nC(n, "r"), sg(c), n), c), "points": 3},
                        {"text": "(1) r = %d, 답 %s" % (r1, nm(v1)), "points": 3},
                        {"text": ("(2) %s^%d의 전개식에서 %s의 계수 %s, %s의 계수 %s%s 구함" % (B_, n, xt2(t2 - 2), nm(ca), xt2(t2), nm(cb), "을" if BAT[str(abs(cb))[-1]] else "를")).replace("상수항의 계수", "상수항"), "points": 5},
                        {"text": "(2) " + fin, "points": 3}],
                topic="이항정리와 곱의 전개", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
