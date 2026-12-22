#!/usr/bin/env python3
"""확통-02 중복조합 (p-comb) — ③ 응용·심화 학교 시험형 20회 (2층 확통팀, 2026-12-22).
범위(2022 개정 확률과 통계): 중복조합 ₙHᵣ = ₙ₊ᵣ₋₁Cᵣ, 방정식의 정수해의 개수, 같은 물건 나누어 주기, 전개식의 항의 개수, 함수의 개수(f(a) ≤ f(b)).
선수 단원(순열·조합·중복순열)은 써도 되고, 이항정리는 내지 않는다. 모든 정답은 전수 조사로 세고 공식으로 다시 assert."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pst_lib import *
from itertools import product, combinations_with_replacement
from functools import lru_cache

META = dict(unit="p-comb", tag="확통-02", title="중복조합", grade="확률과 통계")
VARS = "xyzw"


@lru_cache(None)
def sols(k, n, lo=0):
    """x1 + … + xk = n, 각 xi ≥ lo 인 정수해 전체"""
    return tuple(t for t in product(range(lo, n + 1), repeat=k) if sum(t) == n)


def hbrute(n, r):
    v = sum(1 for _ in combinations_with_replacement(range(n), r))
    assert v == H(n, r)
    return v


def eq(k):
    return " + ".join(VARS[:k])


def vlist(k):
    return ", ".join(VARS[:k])


def hc(n, r):
    """₃H₅ = ₇C₅ = 21"""
    return "%s = %s = %d" % (nH(n, r), nC(n + r - 1, r), H(n, r))


# ------------------------------------------------------------------ 선택형
def q1(r):
    kind = r.choice(["값", "값", "합", "변환"])
    if kind == "값":
        n, k = r.choice([(n, k) for n in range(2, 7) for k in range(2, 7) if 6 <= H(n, k) <= 130])
        ans = hbrute(n, k)
        prompt = "%s의 값은?" % nH(n, k)
        wrong = [comb(n, k) if n >= k else comb(k, n), n ** k, comb(n + k, k), comb(n + k - 1, k - 1), H(k, n), comb(n + k - 2, k)]
        why = hc(n, k) + "."
    elif kind == "합":
        (a, b), (c, d) = r.sample([(n, k) for n in range(2, 6) for k in range(2, 6) if H(n, k) <= 60], 2)
        ans = hbrute(a, b) + hbrute(c, d)
        prompt = "%s + %s의 값은?" % (nH(a, b), nH(c, d))
        wrong = [comb(a + b, b) + comb(c + d, d), H(b, a) + H(d, c), a ** b + c ** d, ans + a, ans - c, H(a, b) * H(c, d)]
        why = "%s, %s이므로 %d." % (hc(a, b), hc(c, d), ans)
    else:
        n, k = r.choice([(n, k) for n in range(3, 8) for k in range(2, 5)])
        ans = n + k - 1
        assert [m for m in range(k, 40) if comb(m, k) == hbrute(n, k)] == [ans]
        prompt = "%s = %s일 때, 자연수 n의 값은?" % (nH(n, k), nC("n", k))
        wrong = [n + k, n, n + k - 2, n + k + 1, n - 1, n * k]
        why = "%s = %s이므로 n = %d." % (nH(n, k), nC(n + k - 1, k), ans)
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="중복조합의 수", level="하")


def q2(r):
    n, k = r.choice([(n, k) for n in range(3, 6) for k in range(3, 9) if 15 <= H(n, k) <= 220 and n != k])
    ans = hbrute(n, k)
    FR = ["사과", "배", "감", "귤", "복숭아"]
    IC = ["바닐라", "초코", "딸기", "녹차", "민트"]
    kind = r.choice(["과일", "아이스", "투표", "숫자", "꽃"])
    prompt = {
        "과일": "%s %d종류의 과일 중에서 %d개를 사는 경우의 수는? (단, 각 과일은 %d개 이상씩 있고, 사지 않는 과일이 있을 수 있다.)" % (", ".join(FR[:n]), n, k, k),
        "아이스": "%s %d가지 맛의 아이스크림 중에서 %d개를 고르는 경우의 수는? (단, 같은 맛을 여러 개 골라도 되고, 고르지 않는 맛이 있을 수 있다.)" % (", ".join(IC[:n]), n, k),
        "투표": "%d명의 후보가 출마한 선거에서 %d명의 유권자가 각각 한 명의 후보에게 무기명으로 투표할 때, 개표 결과로 나올 수 있는 경우의 수는? (단, 기권이나 무효표는 없다.)" % (n, k),
        "숫자": "%d개의 숫자 %s 중에서 중복을 허락하여 %d개를 택하는 경우의 수는? (단, 택하는 순서는 생각하지 않는다.)" % (n, ", ".join(map(str, range(1, n + 1))), k),
        "꽃": "장미, 튤립, 백합%s %d종류의 꽃 중에서 %d송이를 골라 꽃다발을 만드는 경우의 수는? (단, 각 종류의 꽃은 충분히 많고, 고르지 않는 종류가 있을 수 있다.)" % ({3: "", 4: ", 국화", 5: ", 국화, 수국"}[n], n, k),
    }[kind]
    wrong = [n ** k, comb(n + k, k), H(k, n), comb(max(n, k), min(n, k)), comb(n + k - 1, k - 1) if comb(n + k - 1, k - 1) != ans else ans + n, k ** n, comb(n + k - 2, k)]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why="서로 다른 %d개에서 중복을 허락하여 %d개를 택하는 중복조합이므로 %s." % (n, k, hc(n, k)),
                topic="중복조합의 활용", level="하")


def q3(r):
    k, n = r.choice([(3, n) for n in range(4, 11)] + [(4, n) for n in range(3, 8)])
    ans = len(sols(k, n))
    assert ans == H(k, n)
    wrong = [comb(n - 1, k - 1), comb(n + k, k), H(n, k), k ** 2 * n, comb(n + k - 1, k), comb(n + k - 2, k - 1), comb(n + k, k - 1)]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="방정식 %s = %s 만족시키는 음이 아닌 정수 %s의 순서쌍 (%s)의 개수는?" % (eq(k), jo(n, "을", "를"), vlist(k), vlist(k)),
                choices=ch, answer=an, why="%d개의 문자 %s에서 중복을 허락하여 %d개를 택하는 것과 같으므로 %s." % (k, vlist(k), n, hc(k, n)),
                topic="방정식의 음이 아닌 정수해", level="하")


def q4(r):
    k, n = r.choice([(3, n) for n in range(6, 13)] + [(4, n) for n in range(6, 11)])
    ans = len(sols(k, n, 1))
    assert ans == H(k, n - k) == comb(n - 1, k - 1)
    wrong = [H(k, n), H(k, n - 1), H(k, n - k + 1), comb(n, k), H(k - 1, n - k), comb(n - 2, k - 1), H(k, n - k - 1)]
    ch, an = mcq(r, ans, wrong, lo=0)
    subs = ", ".join("%s = %s′ + 1" % (v, v) for v in VARS[:k])
    return dict(type="mc", prompt="방정식 %s = %s 만족시키는 자연수 %s의 순서쌍 (%s)의 개수는?" % (eq(k), jo(n, "을", "를"), vlist(k), vlist(k)),
                choices=ch, answer=an, why="%s로 놓으면 %s = %d의 음이 아닌 정수해의 개수와 같으므로 %s." % (subs, " + ".join(v + "′" for v in VARS[:k]), n - k, hc(k, n - k)),
                topic="방정식의 자연수해", level="중")


def q5(r):
    while True:
        k, n = r.choice([3, 4]), r.randint(6, 12)
        kind = r.choice(["허용", "하나씩", "둘씩", "특정"])
        thing = r.choice([("사탕", "개"), ("연필", "자루"), ("공책", "권"), ("초콜릿", "개")])
        if kind == "허용":
            ans = len(sols(k, n)); form = H(k, n); cond = "(단, %s 받지 못하는 학생이 있을 수 있다.)" % jo(thing[0], "을", "를")
            why = "%d명에서 중복을 허락하여 %d번 택하는 것과 같으므로 %s." % (k, n, hc(k, n))
        elif kind == "하나씩":
            ans = len(sols(k, n, 1)); form = H(k, n - k); cond = "(단, 각 학생은 적어도 1%s씩 받는다.)" % thing[1]
            why = "먼저 1%s씩 나누어 주고 남은 %d%s를 나누면 %s." % (thing[1], n - k, thing[1], hc(k, n - k))
        elif kind == "둘씩":
            if n - 2 * k < 1:
                continue
            ans = len(sols(k, n, 2)); form = H(k, n - 2 * k); cond = "(단, 각 학생은 적어도 2%s씩 받는다.)" % thing[1]
            why = "먼저 2%s씩 나누어 주고 남은 %d%s를 나누면 %s." % (thing[1], n - 2 * k, thing[1], hc(k, n - 2 * k))
        else:
            c = r.randint(2, 4)
            if n - c < 2:
                continue
            ans = sum(1 for t in sols(k, n) if t[0] >= c); form = H(k, n - c)
            cond = "(단, 학생 A는 %d%s 이상 받고, %s 받지 못하는 학생이 있을 수 있다.)" % (c, thing[1], jo(thing[0], "을", "를"))
            why = "A에게 먼저 %d%s를 주고 남은 %d%s를 %d명에게 나누면 %s." % (c, thing[1], n - c, thing[1], k, hc(k, n - c))
        assert ans == form
        if ans >= 6:
            break
    who = "3명의 학생 A, B, C" if k == 3 else "4명의 학생 A, B, C, D"
    wrong = [H(k, n), H(k, n - k), k ** min(n, 5), H(n, k), comb(n, k), H(k, n - 1), H(k, n - k + 1), comb(n + k, k)]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="같은 종류의 %s %d%s를 %s에게 남김없이 나누어 주는 경우의 수는? %s" % (thing[0], n, thing[1], who, cond), choices=ch, answer=an, why=why,
                topic="같은 물건 나누어 주기", level="중")


def q6(r):
    import sympy as sp
    kind = r.choice(["3", "3", "4", "곱", "곱"])
    a, b, c, d, x, y, z = sp.symbols("a b c d x y z")
    if kind == "3":
        n = r.randint(4, 9)
        ans = H(3, n)
        if n <= 6:
            assert len(sp.expand((a + b + c) ** n).as_ordered_terms()) == ans
        assert ans == len(sols(3, n))
        prompt = "(a + b + c)^%d의 전개식에서 서로 다른 항의 개수는?" % n
        wrong = [3 ** n if 3 ** n < 500 else H(n, 3), comb(n + 3, 3), n + 1, H(3, n - 1), H(3, n + 1), 3 * n, comb(n + 2, 3)]
        why = "각 항은 a^p b^q c^r (p + q + r = %d) 꼴이므로 %s." % (n, hc(3, n))
    elif kind == "4":
        n = r.randint(3, 6)
        ans = H(4, n)
        if n <= 4:
            assert len(sp.expand((a + b + c + d) ** n).as_ordered_terms()) == ans
        assert ans == len(sols(4, n))
        prompt = "(a + b + c + d)^%d의 전개식에서 서로 다른 항의 개수는?" % n
        wrong = [H(3, n), comb(n + 4, 4), H(n, 4), 4 * n, H(4, n - 1), H(4, n + 1), 4 ** n if n < 5 else comb(n + 2, 3)]
        why = "각 항은 a^p b^q c^r d^s (p + q + r + s = %d) 꼴이므로 %s." % (n, hc(4, n))
    else:
        m, n = r.randint(2, 5), r.randint(3, 6)
        ans = (m + 1) * H(3, n)
        if m + n <= 8:
            assert len(sp.expand((a + b) ** m * (x + y + z) ** n).as_ordered_terms()) == ans
        prompt = "(a + b)^%d (x + y + z)^%d의 전개식에서 서로 다른 항의 개수는?" % (m, n)
        wrong = [H(2, m) + H(3, n), H(3, n), H(5, m + n), m * H(3, n), (m + 1) * H(3, n - 1), (m + 1) * comb(n + 3, 3), (m + 2) * H(3, n)]
        why = "(a + b)^%d의 항은 %s = %d개, (x + y + z)^%d의 항은 %s개이고 문자가 서로 다르므로 %d × %d = %d." % (m, nH(2, m), m + 1, n, hc(3, n), m + 1, H(3, n), ans)
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="전개식의 항의 개수", level="중")


def q7(r):
    while True:
        a, b = r.randint(3, 7), r.randint(2, 6)
        if a == b:
            continue
        t1, t2 = r.choice([("사탕", "초콜릿"), ("빨간 공", "파란 공"), ("연필", "지우개"), ("사과", "배")])
        kind = r.choice(["허용", "첫째하나씩"])
        if kind == "허용":
            ans = len(sols(3, a)) * len(sols(3, b)); form = H(3, a) * H(3, b)
            cond = "(단, 아무것도 받지 못하는 학생이 있을 수 있다.)"
            why = "%s: %s, %s: %s. 곱의 법칙으로 %d × %d = %d." % (t1, hc(3, a), t2, hc(3, b), H(3, a), H(3, b), form)
        else:
            if a < 4:
                continue
            ans = len(sols(3, a, 1)) * len(sols(3, b)); form = H(3, a - 3) * H(3, b)
            cond = "(단, 각 학생은 %s 적어도 1개씩 받고, %s 받지 못하는 학생은 있을 수 있다.)" % (jo(t1, "을", "를"), jo(t2, "을", "를"))
            why = "%s: 1개씩 먼저 주고 %s, %s: %s. 곱의 법칙으로 %d × %d = %d." % (t1, hc(3, a - 3), t2, hc(3, b), H(3, a - 3), H(3, b), form)
        assert ans == form
        break
    wrong = [H(3, a) + H(3, b), H(3, a + b), H(3, a) * H(3, b), H(3, a - 3) * H(3, b) if a > 3 else H(3, a), H(a, 3) * H(b, 3), comb(a + 3, 3) * comb(b + 3, 3), 3 ** a if a < 6 else H(6, a)]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="같은 종류의 %s %d개와 같은 종류의 %s %d개를 3명의 학생에게 남김없이 나누어 주는 경우의 수는? %s" % (t1, a, t2, b, cond), choices=ch, answer=an,
                why=why, topic="두 종류의 물건 나누어 주기", level="중")


def q8(r):
    while True:
        k, n = r.choice([(3, 4), (3, 5), (3, 6), (4, 4), (4, 5), (4, 6), (3, 7), (4, 3)])
        Y = range(1, n + 1)
        fsx = list(product(Y, repeat=k))
        kind = r.choice(["비감소", "비감소", "혼합", "비증가"])
        if kind == "비감소":
            ok = lambda f: all(f[i] <= f[i + 1] for i in range(k - 1)); form = H(n, k)
            cond = " ≤ ".join("f(%d)" % i for i in range(1, k + 1))
            why = "Y의 원소 %d개에서 중복을 허락하여 %d개를 택해 작은 것부터 차례로 대응시키면 되므로 %s." % (n, k, hc(n, k))
        elif kind == "비증가":
            ok = lambda f: all(f[i] >= f[i + 1] for i in range(k - 1)); form = H(n, k)
            cond = " ≥ ".join("f(%d)" % i for i in range(1, k + 1))
            why = "Y의 원소 %d개에서 중복을 허락하여 %d개를 택해 큰 것부터 차례로 대응시키면 되므로 %s." % (n, k, hc(n, k))
        else:
            # f(1) ≤ f(2) < f(3) (k = 3) 또는 f(1) ≤ f(2) ≤ f(3) < f(4)
            ok = lambda f: all(f[i] <= f[i + 1] for i in range(k - 2)) and f[k - 2] < f[k - 1]
            cond = " ≤ ".join("f(%d)" % i for i in range(1, k)) + " < f(%d)" % k
            form = H(n, k) - H(n, k - 1)
            assert form == sum(H(c - 1, k - 1) for c in range(2, n + 1))
            why = "%s인 함수는 %s(개), 그중 f(%d) = f(%d)인 함수는 %s(개)이므로 %d − %d = %d." % (
                " ≤ ".join("f(%d)" % i for i in range(1, k + 1)), hc(n, k), k - 1, k, hc(n, k - 1), H(n, k), H(n, k - 1), form)
        ans = sum(1 for f in fsx if ok(f))
        assert ans == form
        if ans >= 6:
            break
    wrong = [n ** k if n ** k < 1000 else comb(n + k, k), comb(n, k) if n >= k else H(k, n), H(n, k), H(k, n), comb(n + k, k), H(n, k - 1), H(n - 1, k), ans + n]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="두 집합 X = {%s}, Y = {%s}에 대하여 %s%s 만족시키는 X에서 Y로의 함수 f의 개수는?"
                       % (", ".join(map(str, range(1, k + 1))), ", ".join(map(str, Y)), cond, "를" if cond[-2] in "2459" else "을"), choices=ch, answer=an, why=why,
                topic="함수의 개수(중복조합)", level="중")


def q9(r):
    while True:
        k = r.choice([2, 3, 3])
        n = r.randint(4, 8)
        kind = r.choice(["비음", "자연수"])
        lo = 0 if kind == "비음" else 1
        ans = sum(len(sols(k, m, lo)) for m in range(0, n + 1))
        form = H(k + 1, n) if lo == 0 else H(k + 1, n - k)
        assert ans == form
        if ans >= 10:
            break
    extra = VARS[k]
    if lo == 0:
        why = "%s + %s = %d (%s ≥ 0)의 음이 아닌 정수해의 개수와 같으므로 %s." % (eq(k), extra, n, extra, hc(k + 1, n))
    else:
        why = "%s + %s = %d (%s는 자연수, %s ≥ 0)의 해의 개수와 같다. 자연수인 문자에서 1씩 빼면 %s." % (eq(k), extra, n, vlist(k), extra, hc(k + 1, n - k))
    wrong = [H(k, n), H(k + 1, n - 1), H(k + 1, n + 1), H(k, n - k) if n > k else H(k, n) + 1, H(k + 1, n) if lo else H(k + 1, n - k), comb(n + k, k - 1), ans + n, H(k, n) + H(k, n - 1)]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="부등식 %s ≤ %s 만족시키는 %s %s의 순서쌍 (%s)의 개수는?" % (eq(k), jo(n, "을", "를"), "음이 아닌 정수" if lo == 0 else "자연수", vlist(k), vlist(k)),
                choices=ch, answer=an, why=why, topic="부등식의 정수해", level="중상")


def q10(r):
    while True:
        k = 3
        kind = r.choice(["홀", "짝", "x홀"])
        if kind == "홀":
            n = r.choice([9, 11, 13, 15, 17])
            ans = sum(1 for t in sols(k, n, 1) if all(v % 2 for v in t)); m = (n - 3) // 2; form = H(3, m)
            cond = "홀수인 자연수 x, y, z의 순서쌍 (x, y, z)의 개수는?"
            why = "x = 2a + 1, y = 2b + 1, z = 2c + 1 (a, b, c는 음이 아닌 정수)로 놓으면 a + b + c = %d이므로 %s." % (m, hc(3, m))
        elif kind == "짝":
            n = r.choice([10, 12, 14, 16, 18])
            ans = sum(1 for t in sols(k, n, 1) if all(v % 2 == 0 for v in t)); m = (n - 6) // 2; form = H(3, m)
            cond = "짝수인 자연수 x, y, z의 순서쌍 (x, y, z)의 개수는?"
            why = "x = 2a + 2, y = 2b + 2, z = 2c + 2 (a, b, c는 음이 아닌 정수)로 놓으면 a + b + c = %d이므로 %s." % (m, hc(3, m))
        elif kind == "하한":
            n = r.randint(9, 14)
            lo3 = [r.randint(0, 3) for _ in range(3)]
            if sum(lo3) < 3 or n - sum(lo3) < 3:
                continue
            ans = sum(1 for t in sols(k, n) if all(t[i] >= lo3[i] for i in range(3))); m = n - sum(lo3); form = H(3, m)
            cond = "정수 x, y, z의 순서쌍 (x, y, z) 중에서 x ≥ %d, y ≥ %d, z ≥ %d인 것의 개수는?" % tuple(lo3)
            why = "x = a + %d, y = b + %d, z = c + %d (a, b, c는 음이 아닌 정수)로 놓으면 a + b + c = %d이므로 %s." % (lo3[0], lo3[1], lo3[2], m, hc(3, m))
            why = why.replace(" + 0", "")
        else:
            n = r.randint(7, 12)
            ans = sum(1 for t in sols(k, n) if t[0] % 2 == 1)
            form = sum(H(2, n - x) for x in range(1, n + 1, 2))
            cond = "음이 아닌 정수 x, y, z의 순서쌍 (x, y, z) 중에서 x가 홀수인 것의 개수는?"
            why = "x = 1, 3, 5, …일 때 y + z = %d − x의 음이 아닌 정수해는 (%d − x + 1)개이므로 %s = %d." % (n, n, " + ".join(str(n - x + 1) for x in range(1, n + 1, 2)), form)
        assert ans == form
        if ans >= 6:
            break
    wrong = [H(3, n), H(3, n - 3), H(3, n // 2), H(3, m + 1) if kind != "x홀" else H(3, n) // 2, H(3, m - 1) if kind != "x홀" and m > 1 else ans + 3, comb(n - 1, 2), ans + k, ans * 2]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="방정식 x + y + z = %s 만족시키는 %s" % (jo(n, "을", "를"), cond),
                choices=ch, answer=an, why=why, topic="조건이 있는 정수해", level="상")


def q11(r):
    while True:
        N = r.randint(5, 9)
        kind = r.choice(["abcd", "abc_mix", "abcd_mix", "abc"])
        if kind == "abc":
            k = 3; ok = lambda t: t[0] <= t[1] <= t[2]; cond = "a ≤ b ≤ c"; form = H(N, 3)
            why = "1부터 %d까지에서 중복을 허락하여 3개를 택해 크기순으로 a, b, c에 대응시키면 되므로 %s." % (N, hc(N, 3))
        elif kind == "abcd":
            k = 4; ok = lambda t: t[0] <= t[1] <= t[2] <= t[3]; cond = "a ≤ b ≤ c ≤ d"; form = H(N, 4)
            why = "1부터 %d까지에서 중복을 허락하여 4개를 택해 크기순으로 대응시키면 되므로 %s." % (N, hc(N, 4))
        elif kind == "abc_mix":
            k = 3; ok = lambda t: t[0] < t[1] <= t[2]; cond = "a < b ≤ c"; form = H(N, 3) - H(N, 2)
            why = "a ≤ b ≤ c인 경우 %s에서 a = b ≤ c인 경우 %s을(를) 빼면 %d." % (hc(N, 3), hc(N, 2), form)
        else:
            k = 4; ok = lambda t: t[0] <= t[1] < t[2] <= t[3]; cond = "a ≤ b < c ≤ d"; form = H(N, 4) - H(N, 3)
            why = "a ≤ b ≤ c ≤ d인 경우 %s에서 b = c인 경우(a ≤ b ≤ d) %s을(를) 빼면 %d." % (hc(N, 4), hc(N, 3), form)
        ans = sum(1 for t in product(range(1, N + 1), repeat=k) if ok(t))
        assert ans == form
        break
    why = why.replace("을(를)", "을" if BAT[str(H(N, k - 1))[-1]] else "를")
    names = "a, b, c" if k == 3 else "a, b, c, d"
    wrong = [comb(N, k), H(N, k), H(N, k - 1), H(N, k) - H(N, k - 1), N ** 2, H(k, N), comb(N + k, k), H(N - 1, k)]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%d 이하의 자연수 %s에 대하여 %s를 만족시키는 순서쌍 (%s)의 개수는?" % (N, names, cond, names),
                choices=ch, answer=an, why=why, topic="대소 조건이 있는 순서쌍", level="상")


def q12(r):
    while True:
        k = r.choice([3, 3, 4])
        n = r.randint(7, 12)
        cap = r.randint(3, 6)
        if not (cap < n <= k * cap - 1):
            continue
        ans = sum(1 for t in sols(k, n) if max(t) <= cap)
        form = sum((-1) ** i * comb(k, i) * H(k, n - i * (cap + 1)) for i in range(k + 1) if n - i * (cap + 1) >= 0)
        assert ans == form
        over1 = H(k, n - cap - 1)
        if 6 <= ans < H(k, n) and n - 2 * (cap + 1) < 0:      # 두 변수가 동시에 넘치지 않는 경우만(풀이가 깔끔)
            break
    ctx = r.choice(["식", "공"])
    if ctx == "식":
        prompt = "방정식 %s = %s 만족시키는 음이 아닌 정수 %s의 순서쌍 (%s) 중에서 %s가 모두 %d 이하인 것의 개수는?" % (eq(k), jo(n, "을", "를"), vlist(k), vlist(k), vlist(k), cap)
    else:
        prompt = "같은 종류의 공 %d개를 서로 다른 %d개의 상자에 남김없이 나누어 넣을 때, 각 상자에 들어가는 공이 %d개 이하가 되도록 넣는 경우의 수는? (단, 빈 상자가 있을 수 있다.)" % (n, k, cap)
    why = "전체 %s. 어느 하나가 %d 이상인 경우는 그 문자에서 %d%s 빼면 %s가지씩 %d개의 문자에 대하여 있고, 두 문자가 동시에 %d 이상일 수는 없으므로 %d − %d × %d = %d." % (
        hc(k, n), cap + 1, cap + 1, "을" if BAT[str(cap + 1)[-1]] else "를", hc(k, n - cap - 1), k, cap + 1, H(k, n), k, over1, ans)
    wrong = [H(k, n), H(k, n) - over1, k * over1, H(k, n - cap), H(k, n) - k * H(k, n - cap), ans + k, ans - k, H(k, cap)]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="상한 조건이 있는 중복조합(수능형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        p, q = r.randint(2, 5), r.randint(1, 4)
        b1, b2 = r.choice([(2, 3), (2, 5), (3, 5), (2, 7)])
        N = b1 ** p * b2 ** q
        if N <= 2500 and p != q:
            break
    divs = [d for d in range(1, N + 1) if N % d == 0]
    ans = sum(1 for a in divs for b in divs if (N // a) % b == 0)
    assert ans == H(3, p) * H(3, q)
    return dict(type="short", prompt="abc = %s 만족시키는 자연수 a, b, c의 순서쌍 (a, b, c)의 개수를 구하시오." % jo(N, "을", "를"),
                answer=str(ans), accept=[str(ans), "%d개" % ans], unit="개",
                why="%d = %s × %s. %d의 지수 %d%s a, b, c에 나누는 방법 %s, %d의 지수 %d%s 나누는 방법 %s이므로 %d × %d = %d."
                    % (N, pw(b1, p), pw(b2, q), b1, p, "을" if BAT[str(p)] else "를", hc(3, p), b2, q, "을" if BAT[str(q)] else "를", hc(3, q), H(3, p), H(3, q), ans),
                topic="중복조합의 활용(소인수 나누기)", level="중상")


def s14(r):
    while True:
        n = r.randint(10, 16)
        los = [r.randint(0, 4) for _ in range(3)]
        if sum(1 for v in los if v > 0) >= 2 and 3 <= n - sum(los) <= 9 and len(set(los)) >= 2:
            break
    ans = sum(1 for t in sols(3, n) if all(t[i] >= los[i] for i in range(3)))
    m = n - sum(los)
    assert ans == H(3, m)
    sub = ", ".join("%s = %s′%s" % (v, v, " + %d" % l if l else "") for v, l in zip("xyz", los))
    return dict(type="essay", prompt="방정식 x + y + z = %s 만족시키는 정수 x, y, z의 순서쌍 (x, y, z) 중에서 x ≥ %d, y ≥ %d, z ≥ %d인 것의 개수를 구하시오. (풀이 과정을 쓰시오.)"
                       % (jo(n, "을", "를"), los[0], los[1], los[2]), h=48, answer=str(ans),
                model="%s (x′, y′, z′은 음이 아닌 정수)로 놓으면 x′ + y′ + z′ = %d − %d = %d. 이 방정식의 음이 아닌 정수해의 개수는 %s."
                      % (sub, n, sum(los), m, hc(3, m)),
                keyPoints=["치환하여 x′ + y′ + z′ = %d" % m, nH(3, m), "%d" % ans],
                rubric=[{"text": "%s 치환(또는 먼저 %d개를 나누어 줌)하여 x′ + y′ + z′ = %d%s 얻음" % (jo(sub, "으로", "로"), sum(los), m, "을" if BAT[str(m)[-1]] else "를"), "points": 4},
                        {"text": "중복조합 %s = %s로 나타냄" % (nH(3, m), nC(m + 2, m)), "points": 2}, {"text": "답 %d" % ans, "points": 2}],
                topic="조건이 있는 정수해", level="중상")


def s15(r):
    while True:
        k, n = r.choice([3, 4]), r.randint(6, 11)
        thing = r.choice([("구슬", "개"), ("사탕", "개"), ("공", "개"), ("연필", "자루")])
        tot = len(sols(k, n))
        assert tot == H(k, n)
        kind = r.choice(["없음", "정확히1", "A이상"])
        if kind == "없음":
            ans2 = len(sols(k, n, 1)); form = H(k, n - k)
            t2 = "빈 상자가 없도록 넣는 경우의 수를 구하시오."
            m2 = "각 상자에 먼저 1%s씩 넣고 남은 %d%s를 %d개의 상자에 넣으면 되므로 %s." % (thing[1], n - k, thing[1], k, hc(k, n - k))
            r2 = "먼저 1%s씩 넣고 남은 %d%s를 나누는 것으로 바꿈(%s)" % (thing[1], n - k, thing[1], nH(k, n - k))
        elif kind == "정확히1":
            ans2 = sum(1 for t in sols(k, n) if t.count(0) == 1); form = k * H(k - 1, n - (k - 1))
            t2 = "빈 상자가 정확히 1개가 되도록 넣는 경우의 수를 구하시오."
            m2 = "빈 상자를 정하는 방법 %d가지. 나머지 %d개의 상자에 빈 상자 없이 넣는 방법은 먼저 1%s씩 넣고 남은 %d%s를 나누어 %s. 따라서 %d × %d = %d." % (
                k, k - 1, thing[1], n - k + 1, thing[1], hc(k - 1, n - k + 1), k, H(k - 1, n - k + 1), form)
            r2 = "빈 상자를 정하는 %d가지와 나머지 상자에 빈 상자 없이 넣는 %s = %d가지를 구함" % (k, nH(k - 1, n - k + 1), H(k - 1, n - k + 1))
        else:
            c = r.randint(2, 4)
            if n - c < 2:
                continue
            ans2 = sum(1 for t in sols(k, n) if t[0] >= c); form = H(k, n - c)
            t2 = "상자 A에 %d%s 이상 들어가도록 넣는 경우의 수를 구하시오." % (c, thing[1])
            m2 = "상자 A에 먼저 %d%s를 넣고 남은 %d%s를 %d개의 상자에 넣으면 되므로 %s." % (c, thing[1], n - c, thing[1], k, hc(k, n - c))
            r2 = "A에 먼저 %d%s를 넣고 남은 %d%s를 나누는 것으로 바꿈(%s)" % (c, thing[1], n - c, thing[1], nH(k, n - c))
        assert ans2 == form
        if 3 <= ans2 < tot:
            break
    boxes = "서로 다른 3개의 상자 A, B, C" if k == 3 else "서로 다른 4개의 상자 A, B, C, D"
    prompt = ("같은 종류의 %s %d%s를 %s에 남김없이 나누어 넣으려고 한다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 빈 상자가 있어도 될 때, 넣는 경우의 수를 구하시오.\n(2) %s") % (thing[0], n, thing[1], boxes, t2)
    return dict(type="essay", prompt=prompt, h=60, answer="(1) %d (2) %d" % (tot, ans2),
                model="(1) %d개의 상자에서 중복을 허락하여 %d번 택하는 것과 같으므로 %s. (2) %s" % (k, n, hc(k, n), m2),
                keyPoints=["(1) %s = %d" % (nH(k, n), tot), "(2) %d" % ans2],
                rubric=[{"text": "(1) 중복조합 %s로 나타냄" % nH(k, n), "points": 3}, {"text": "(1) %d" % tot, "points": 2},
                        {"text": "(2) " + r2, "points": 3}, {"text": "(2) %d" % ans2, "points": 2}],
                topic="같은 물건 나누어 넣기", level="상")


def s16(r):
    while True:
        n = r.randint(4, 7)
        Y = range(1, n + 1)
        F4 = [f for f in product(Y, repeat=4) if f[0] <= f[1] <= f[2] <= f[3]]
        tot = len(F4)
        assert tot == H(n, 4)
        kind = r.choice(["f2", "f3", "strict1", "f4"])
        c = r.randint(2, n - 1)
        if kind == "f2":
            ans2 = sum(1 for f in F4 if f[1] == c); form = c * H(n - c + 1, 2)
            t2 = "(1)의 함수 중에서 f(2) = %d인 함수 f의 개수를 구하시오." % c
            m2 = "f(1)은 1부터 %d까지 %d가지. f(3), f(4)는 %d부터 %d까지 %d개의 수에서 중복을 허락하여 2개를 택하면 되므로 %s. 따라서 %d × %d = %d." % (
                c, c, c, n, n - c + 1, hc(n - c + 1, 2), c, H(n - c + 1, 2), form)
            rub = [("(2) f(1)의 값을 정하는 방법 %d가지" % c, 3), ("(2) f(3), f(4)를 정하는 방법 %s = %d가지" % (nH(n - c + 1, 2), H(n - c + 1, 2)), 4), ("(2) %d" % form, 2)]
        elif kind == "f3":
            ans2 = sum(1 for f in F4 if f[2] == c); form = H(c, 2) * (n - c + 1)
            t2 = "(1)의 함수 중에서 f(3) = %d인 함수 f의 개수를 구하시오." % c
            m2 = "f(1), f(2)는 1부터 %d까지 %d개의 수에서 중복을 허락하여 2개를 택하면 되므로 %s. f(4)는 %d부터 %d까지 %d가지. 따라서 %d × %d = %d." % (
                c, c, hc(c, 2), c, n, n - c + 1, H(c, 2), n - c + 1, form)
            rub = [("(2) f(1), f(2)를 정하는 방법 %s = %d가지" % (nH(c, 2), H(c, 2)), 4), ("(2) f(4)의 값을 정하는 방법 %d가지" % (n - c + 1), 3), ("(2) %d" % form, 2)]
        elif kind == "f4":
            ans2 = sum(1 for f in F4 if f[3] == c); form = H(c, 3)
            t2 = "(1)의 함수 중에서 f(4) = %d인 함수 f의 개수를 구하시오." % c
            m2 = "f(1), f(2), f(3)은 1부터 %d까지 %d개의 수에서 중복을 허락하여 3개를 택하면 되므로 %s." % (c, c, hc(c, 3))
            rub = [("(2) f(1), f(2), f(3)이 %d 이하에서 중복을 허락하여 정해짐을 밝힘" % c, 4), ("(2) %s로 나타냄" % nH(c, 3), 3), ("(2) %d" % form, 2)]
        else:
            ans2 = sum(1 for f in F4 if f[0] < f[1]); form = H(n, 4) - H(n, 3)
            t2 = "(1)의 함수 중에서 f(1) < f(2)인 함수 f의 개수를 구하시오."
            m2 = "(1)의 함수 중 f(1) = f(2)인 것은 f(2) ≤ f(3) ≤ f(4)만 정하면 되므로 %s. 따라서 %d − %d = %d." % (hc(n, 3), tot, H(n, 3), form)
            rub = [("(2) f(1) = f(2)인 경우를 %s = %d가지로 구함" % (nH(n, 3), H(n, 3)), 5), ("(2) 전체에서 빼서 %d − %d" % (tot, H(n, 3)), 2), ("(2) %d" % form, 2)]
        assert ans2 == form
        if 3 <= ans2 < tot:
            break
    prompt = ("두 집합 X = {1, 2, 3, 4}, Y = {%s}에 대하여 X에서 Y로의 함수 f가 f(1) ≤ f(2) ≤ f(3) ≤ f(4)를 만족시킨다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 함수 f의 개수를 구하시오.\n(2) %s") % (", ".join(map(str, Y)), t2)
    return dict(type="essay", prompt=prompt, h=66, answer="(1) %d (2) %d" % (tot, ans2),
                model="(1) Y의 원소 %d개에서 중복을 허락하여 4개를 택해 작은 수부터 차례로 f(1), f(2), f(3), f(4)에 대응시키면 되므로 %s. (2) %s" % (n, hc(n, 4), m2),
                keyPoints=["(1) %s = %d" % (nH(n, 4), tot), "(2) %d" % ans2],
                rubric=[{"text": "(1) 중복을 허락하여 4개를 택하는 중복조합 %s임을 밝힘" % nH(n, 4), "points": 3}, {"text": "(1) %d" % tot, "points": 2}]
                       + [{"text": t, "points": p} for t, p in rub],
                topic="함수의 개수(중복조합)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
