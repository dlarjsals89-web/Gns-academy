#!/usr/bin/env python3
"""확통-03 이항정리 (p-binom) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 확통팀, 2026-12-22).
범위: 이항정리·일반항·이항계수, 전개식의 계수, 파스칼의 삼각형, 이항계수의 성질. 계수는 다항식을 직접 전개해 구한다.
빈칸 문장은 한 줄에 들어가게 짧게 쓴다(1쪽 넘침 방지)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
from math import comb
from stage_common import run_concept
from pst_lib import nC, sb, jo, BAT, pw

_spec = importlib.util.spec_from_file_location("pbinom3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_p-binom.py"))
P3 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P3)
ppow, bx, coef, xe, nm, sg, mono = P3.ppow, P3.bx, P3.coef, P3.xe, P3.nm, P3.sg, P3.mono

META = dict(unit="p-binom", tag="확통-03", title="이항정리", grade="확률과 통계")


def one(s, a):
    """둘째 항의 계수가 1이면 풀이에서 '× 1^r', '× 1^4' 같은 군더더기를 지운다"""
    import re
    return re.sub(r" × 1\^\w+| × 1(?= =)", "", s) if a == 1 else s


def numa(v):
    return dict(answer=str(v), accept=list(dict.fromkeys([str(v), str(v).replace("-", "−")])))


def b1(r):
    p, a, ac = r.choice([
        ("(a + b)^n의 전개식을 나타내는 정리를 ( )라 한다.", "이항정리", ["이항 정리"]),
        ("(a + b)^n의 전개식에서 각 항의 계수 ₙCᵣ를 ( )라 한다.", "이항계수", ["이항 계수"]),
        ("(a + b)^n의 전개식에서 ₙCᵣ a^(n−r) b^r을 ( )이라 한다.", "일반항", ["일반 항"]),
        ("이항계수를 삼각형 모양으로 배열한 것을 ( )의 삼각형이라 한다.", "파스칼", ["Pascal"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="이항정리의 용어")


def b2(r):
    n = r.randint(4, 12)
    k = r.choice(["지수", "항수", "문자항수"])
    if k == "지수":
        return dict(prompt="(a + b)^n의 전개식의 일반항은 ₙCᵣ a^( ) b^r", answer="n−r", accept=["n-r", "n − r", "n - r", "(n−r)", "(n-r)"], topic="일반항")
    if k == "항수":
        return dict(prompt="(a + b)^%d의 전개식에서 서로 다른 항의 개수는 ( )" % n, answer=str(n + 1), accept=[str(n + 1), "%d개" % (n + 1)], topic="전개식의 항의 개수",
                    why="r = 0, 1, …, %d" % n)
    return dict(prompt="(a + b)^n의 전개식에서 서로 다른 항의 개수는 ( )", answer="n+1", accept=["n + 1", "(n+1)", "n+1개"], topic="전개식의 항의 개수")


def b3(r):
    n = r.randint(4, 9); k = r.randint(1, n - 1)
    v, _ = coef(n, (1, 1), (1, 0), k)
    assert v == comb(n, k)
    return dict(prompt="(x + 1)^%d의 전개식에서 %s는 ( )" % (n, xe(k)), topic="전개식의 계수", why="%s = %d" % (nC(n, k), v), **numa(v))


def b4(r):
    while True:
        n = r.randint(3, 6); a = r.choice([2, 3]); k = r.randint(1, n - 1)
        v, h = coef(n, (1, 1), (a, 0), k)
        if v <= 2000:
            break
    return dict(prompt="(x + %d)^%d의 전개식에서 %s는 ( )" % (a, n, xe(k)), topic="전개식의 계수", why="%s × %s = %d" % (nC(n, h[0]), pw(a, h[0]), v), **numa(v))


def b5(r):
    while True:
        n = r.randint(3, 6); a = r.choice([-1, -2, -3]); k = r.randint(1, n - 1)
        v, h = coef(n, (1, 1), (a, 0), k)
        if abs(v) <= 2000:
            break
    return dict(prompt="(x − %d)^%d의 전개식에서 %s는 ( )" % (-a, n, xe(k)), topic="전개식의 계수(음수 항)", why="%s × %s = %s" % (nC(n, h[0]), pw(a, h[0]), nm(v)), **numa(v))


def b6(r):
    while True:
        n = r.randint(3, 5); a = r.choice([2, 3]); b = r.choice([1, -1]); k = r.randint(1, n - 1)
        v, h = coef(n, (a, 1), (b, 0), k)
        if abs(v) <= 2000:
            break
    return dict(prompt="%s^%d의 전개식에서 %s는 ( )" % (bx((a, 1), (b, 0)), n, xe(k)), topic="전개식의 계수(계수가 있는 항)",
                why="%s × %s × %s = %s" % (nC(n, h[0]), pw(a, k), pw(b, h[0]), nm(v)), **numa(v))


def b7(r):
    while True:
        n = r.choice([4, 5, 6, 7, 8]); a = r.choice([1, 2, -1, 1]); t = r.choice([0, 0, 2, 1, -2])
        v, h = coef(n, (1, 1), (a, -1), t)
        if h and 0 < h[0] < n and abs(v) <= 2000:
            break
    q = "상수항은" if t == 0 else xe(t) + "는"
    return dict(prompt="%s^%d의 전개식에서 %s ( )" % (bx((1, 1), (a, -1)), n, q), topic="분수 꼴 항의 전개",
                why=one("x^(%d − 2r)에서 r = %d, %s × %s = %s" % (n, h[0], nC(n, h[0]), pw(a, h[0]), nm(v)), a), **numa(v))


def b8(r):
    n = r.randint(4, 8); a = r.choice([2, 3]); k = r.randint(2, n - 1)
    rr = n - k
    if r.random() < 0.5:
        return dict(prompt="(x + %d)^%d의 x^%d항은 %sC( ) × x^%d × %d^%d" % (a, n, k, sb(n), k, a, rr), answer=str(rr), accept=[str(k)] if k != rr else [],
                    topic="일반항으로 항 찾기", why="%s = %s" % (nC(n, rr), nC(n, k)))
    return dict(prompt="(x + %d)^%d의 x^%d항은 %s × x^%d × %d^( )" % (a, n, k, nC(n, rr), k, a), answer=str(rr), accept=[], topic="일반항으로 항 찾기", why="%d − %d = %d" % (n, k, rr))


def b9(r):
    n = r.randint(5, 10)
    v = sum(comb(n, k) for k in range(n + 1))
    assert v == 2 ** n
    lhs = "%s + %s + %s + … + %s" % (nC(n, 0), nC(n, 1), nC(n, 2), nC(n, n))
    return dict(prompt="%s = ( )" % lhs, topic="이항계수의 합", why="2^%d = %d" % (n, v), **numa(v))


def b10(r):
    p, a, ac = r.choice([
        ("ₙC₀ + ₙC₁ + ₙC₂ + … + ₙCₙ = 2^( )", "n", []),
        ("ₙC₀ − ₙC₁ + ₙC₂ − … + (−1)^n ₙCₙ = ( )", "0", []),
        ("ₙC₀ + ₙC₂ + ₙC₄ + … = 2^( )", "n−1", ["n-1", "n − 1", "n - 1", "(n−1)", "(n-1)"]),
        ("ₙC₁ + ₙC₃ + ₙC₅ + … = 2^( )", "n−1", ["n-1", "n − 1", "n - 1", "(n−1)", "(n-1)"]),
        ("(1 + x)^n의 전개식에 x = ( )을 대입하면 이항계수의 합 2^n을 얻는다.", "1", []),
        ("(1 + x)^n의 전개식에 x = ( )을 대입하면 ₙC₀ − ₙC₁ + ₙC₂ − … = 0을 얻는다.", "−1", ["-1"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="이항계수의 성질")


def b11(r):
    n = r.randint(4, 9)
    par = r.choice([0, 1])
    ks = list(range(par, n + 1, 2))
    v = sum(comb(n, k) for k in ks)
    assert v == 2 ** (n - 1)
    lhs = " + ".join(nC(n, k) for k in ks)
    return dict(prompt="%s = ( )" % lhs, topic="홀수·짝수 번째 이항계수의 합", why="2^%d = %d" % (n - 1, v), **numa(v))


def b12(r):
    n = r.randint(4, 11); k = r.randint(1, n - 1)
    assert comb(n, k - 1) + comb(n, k) == comb(n + 1, k)
    t = r.choice(["아래", "위", "값"])
    if t == "아래":
        return dict(prompt="%s + %s = %sC( )" % (nC(n, k - 1), nC(n, k), sb(n + 1)), answer=str(k), accept=[str(n + 1 - k)] if n + 1 - k != k else [], topic="파스칼의 삼각형",
                    why="ₙ₋₁Cᵣ₋₁ + ₙ₋₁Cᵣ = ₙCᵣ")
    if t == "위":
        return dict(prompt="%s + %s = ( )C%s" % (nC(n, k - 1), nC(n, k), sb(k)), answer=str(n + 1), accept=[], topic="파스칼의 삼각형", why="ₙ₋₁Cᵣ₋₁ + ₙ₋₁Cᵣ = ₙCᵣ")
    n = r.randint(3, 7); k = r.randint(1, n - 1)
    v = comb(n, k - 1) + comb(n, k)
    return dict(prompt="%s + %s = ( )" % (nC(n, k - 1), nC(n, k)), topic="파스칼의 삼각형", why="%s = %d" % (nC(n + 1, k), v), **numa(v))


def b13(r):
    n = r.randint(5, 12); k = r.randint(1, (n - 1) // 2)
    assert comb(n, k) == comb(n, n - k)
    if r.random() < 0.6:
        return dict(prompt="%s = %sC( ) (단, ( ) ≠ %d)" % (nC(n, k), sb(n), k) if False else "%s와 값이 같은 것은 %sC( ) (단, %d 제외)" % (nC(n, k), sb(n), k),
                    answer=str(n - k), accept=[], topic="이항계수의 대칭성", why="ₙCᵣ = ₙCₙ₋ᵣ")
    row = [comb(n if n <= 7 else 6, i) for i in range((n if n <= 7 else 6) + 1)]
    m = len(row) - 1
    i = r.randint(1, m - 1)
    shown = ", ".join("( )" if j == i else str(x) for j, x in enumerate(row))
    return dict(prompt="파스칼의 삼각형의 한 줄: %s" % shown, topic="파스칼의 삼각형의 줄", why="(a + b)^%d의 계수 %s" % (m, nC(m, i)), **numa(row[i]))


def b14(r):
    n = r.randint(4, 10)
    k = r.choice(["전체", "짝"])
    if k == "전체":
        return dict(prompt="ₙC₀ + ₙC₁ + … + ₙCₙ = %d일 때, n = ( )" % 2 ** n, answer=str(n), accept=[], topic="이항계수의 합으로 n 구하기", why="2^%d = %d" % (n, 2 ** n))
    return dict(prompt="ₙC₀ + ₙC₂ + ₙC₄ + … = %d일 때, n = ( )" % 2 ** (n - 1), answer=str(n), accept=[], topic="이항계수의 합으로 n 구하기", why="2^(n − 1) = %d = 2^%d" % (2 ** (n - 1), n - 1))


def b15(r):
    n = r.randint(3, 6); a = r.choice([2, 3])
    v = sum(comb(n, k) * a ** k for k in range(n + 1))
    assert v == (1 + a) ** n
    if n <= 4:
        lhs = " + ".join(("%s" % nC(n, k)) if k == 0 else ("%d × %s" % (a ** k, nC(n, k))) for k in range(n + 1))
    else:
        lhs = "%s + %d × %s + %d^2 × %s + … + %d^%d × %s" % (nC(n, 0), a, nC(n, 1), a, nC(n, 2), a, n, nC(n, n))
    return dict(prompt="%s = ( )" % lhs, topic="이항정리에 수 대입하기", why="(1 + %d)^%d = %d" % (a, n, v), **numa(v))


# ------------------------------------------------------------------ 서술형
def poly_txt(P):
    out = ""
    for e in sorted(P, reverse=True):
        c = P[e]
        t = mono(c, e)
        out += ((" − " if c < 0 else " + ") + t) if out else (("−" if c < 0 else "") + t)
    return out


def e1(r):
    n = r.choice([3, 4, 4, 5]); a = r.choice([1, 2, -1, -2, 3])
    P = ppow({1: 1, 0: a}, n)
    for k in range(n + 1):
        assert P.get(k, 0) == comb(n, n - k) * a ** (n - k)
    expr = bx((1, 1), (a, 0))
    terms = " + ".join("%s × x^%d × %s" % (nC(n, k), n - k, pw(a, k)) for k in range(n + 1)).replace("x^1 ", "x ").replace(" × x^0", "").replace(" × 1 +", " +")
    return dict(prompt="이항정리를 이용하여 %s^%d%s 전개하시오. (이항계수를 쓴 식을 먼저 쓰시오.)" % (expr, n, "을" if BAT[str(n)] else "를"),
                model="%s^%d = %s = %s." % (expr, n, terms, poly_txt(P)),
                keyPoints=["이항계수 %s" % ", ".join(str(comb(n, k)) for k in range(n + 1)), poly_txt(P)],
                rubric=[{"text": "이항계수 %s%s 써서 식을 세움" % (", ".join(nC(n, k) for k in range(n + 1)), "을" if BAT[str(n)] else "를"), "points": 2},
                        {"text": "각 항의 %s의 거듭제곱을 바르게 계산함" % sg(a), "points": 1},
                        {"text": "전개식 %s" % poly_txt(P), "points": 2}], h=58)


def e2(r):
    n = r.randint(5, 10)
    v = sum(comb(n, k) for k in range(n + 1))
    half = sum(comb(n, k) for k in range(0, n + 1, 2))
    assert v == 2 ** n and half == 2 ** (n - 1)
    return dict(prompt="(1 + x)^%d의 전개식을 이용하여 ㉠ %s + %s + … + %s의 값과 ㉡ %s + %s + %s + …(r이 짝수인 것의 합)의 값을 구하시오. (x에 대입한 값을 밝히시오.)"
                       % (n, nC(n, 0), nC(n, 1), nC(n, n), nC(n, 0), nC(n, 2), nC(n, 4)),
                model="(1 + x)^%d = %s + %s x + %s x^2 + … + %s x^%d. ㉠ x = 1을 대입하면 합은 2^%d = %d. ㉡ x = −1을 대입하면 %s − %s + %s − … = 0. 두 식을 더하면 2 × (짝수 번째 합) = %d이므로 %d."
                      % (n, nC(n, 0), nC(n, 1), nC(n, 2), nC(n, n), n, n, v, nC(n, 0), nC(n, 1), nC(n, 2), v, half),
                keyPoints=["x = 1 대입 → %d" % v, "x = −1 대입 → 0", "㉡ %d" % half],
                rubric=[{"text": "㉠ x = 1을 대입하여 2^%d = %d" % (n, v), "points": 2}, {"text": "㉡ x = −1을 대입하여 교대합이 0임을 보임", "points": 2},
                        {"text": "㉡ 두 식을 더해 %d" % half, "points": 1}], h=58)


def e3(r):
    while True:
        n = r.choice([4, 6, 8, 5, 7]); a = r.choice([1, 2, -1, -2, 3]); t = r.choice([0, 0, 1, 2, -1])
        v, h = coef(n, (1, 1), (a, -1), t)
        if h and 0 < h[0] < n and abs(v) <= 3000:
            break
    rr = h[0]
    q = "상수항" if t == 0 else xe(t)
    return dict(prompt="%s^%d의 전개식에서 %s%s 구하시오. (일반항을 먼저 쓰시오.)" % (bx((1, 1), (a, -1)), n, q, "을" if t == 0 else "를"),
                model=one("일반항은 %s × x^(%d − r) × (%s)^r = %s × %s^r × x^(%d − 2r). %d − 2r = %s에서 r = %d이므로 %s × %s = %s."
                      % (nC(n, "r"), n, ("−" if a < 0 else "") + mono(a, -1), nC(n, "r"), sg(a), n, n, nm(t), rr, nC(n, rr), pw(a, rr), nm(v)), a),
                keyPoints=[one("일반항 %s × %s^r × x^(%d − 2r)" % (nC(n, "r"), sg(a), n), a), "r = %d" % rr, nm(v)],
                rubric=[{"text": one("일반항 %s × %s^r × x^(%d − 2r)을 구함" % (nC(n, "r"), sg(a), n), a), "points": 2},
                        {"text": "%d − 2r = %s에서 r = %d" % (n, nm(t), rr), "points": 1}, {"text": "답 %s" % nm(v), "points": 2}], h=58)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
