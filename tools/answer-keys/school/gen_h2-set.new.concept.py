#!/usr/bin/env python3
"""공수2-05 집합 (h2-set, 2026-12-23 분리 뒤 좁아진 범위) ① 개념 — 빈칸 15 + 서술형 3, 20회.
범위: 집합의 뜻과 표현, 부분집합, 집합의 연산과 연산 법칙, 유한집합의 원소의 개수. (명제는 h2-prop 으로 분리)
모든 계산 빈칸의 답은 코드로 구하고 전수 조사로 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept
from h2logic_lib import sset, subsets, _fix

META = dict(unit="h2-set", tag="공수2-05", title="집합", grade="공통수학2")


def isprime(x):
    return x > 1 and all(x % d for d in range(2, x))


def setans(S):
    S = sorted(S)
    if not S:
        return dict(answer="∅", accept=["∅", "{ }", "{}", "공집합"])
    a = sset(S)
    return dict(answer=a, accept=[a, a.replace(", ", ","), ", ".join(map(str, S)), ",".join(map(str, S))])


def numans(v, unit="개"):
    return dict(answer=str(v), accept=[str(v), "%d%s" % (v, unit)])


def cond_set(r, N=None):
    """조건제시법으로 쓴 집합 하나 (문장, 원소)"""
    kind = r.choice(["약수", "배수", "소수", "홀수", "이하"])
    if kind == "약수":
        m = r.choice([6, 8, 10, 12, 15, 18, 20])
        return "x는 %d의 약수" % m, [x for x in range(1, m + 1) if m % x == 0]
    if kind == "배수":
        k = r.choice([2, 3, 4, 5]); n = k * r.randint(3, 5)
        return "x는 %d 이하의 %d의 배수" % (n + r.randint(0, k - 1), k), [x for x in range(1, n + 1) if x % k == 0]
    if kind == "소수":
        n = r.choice([10, 12, 15, 20])
        return "x는 %d 이하의 소수" % n, [x for x in range(1, n + 1) if isprime(x)]
    if kind == "홀수":
        n = r.choice([7, 8, 9, 10, 11])
        return "x는 %d 이하의 홀수" % n, [x for x in range(1, n + 1) if x % 2]
    n = r.randint(3, 6)
    return "x는 %d보다 작은 자연수" % (n + 1), list(range(1, n + 1))


def two_sets(r, n=None):
    while True:
        n_ = n or r.choice([6, 7, 8, 9])
        U = list(range(1, n_ + 1))
        A = sorted(r.sample(U, r.randint(3, 4)))
        B = sorted(r.sample(U, r.randint(3, 4)))
        if set(A) & set(B) and set(A) - set(B) and set(B) - set(A) and len(set(A) | set(B)) < n_:
            return U, set(A), set(B)


# ------------------------------------------------------------------ 빈칸 15
def b1(r):
    p, a, ac = r.choice([
        ("기준이 분명하여 대상을 정할 수 있는 모임을 ( )이라 한다.", "집합", []),
        ("집합을 이루는 대상 하나하나를 그 집합의 ( )라 한다.", "원소", []),
        ("원소가 하나도 없는 집합을 ( )이라 하고 ∅로 나타낸다.", "공집합", []),
        ("원소의 개수가 유한개인 집합을 ( )이라 한다.", "유한집합", ["유한 집합"]),
        ("원소가 무수히 많은 집합을 ( )이라 한다.", "무한집합", ["무한 집합"]),
        ("집합 {x | x는 6의 약수}처럼 나타내는 방법을 ( )이라 한다.", "조건제시법", ["조건 제시법"]),
        ("집합 {1, 2, 3, 6}처럼 원소를 모두 써서 나타내는 방법을 ( )이라 한다.", "원소나열법", ["원소 나열법"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="집합의 뜻과 표현")


def b2(r):
    t, S = cond_set(r)
    x = r.choice(range(1, max(S) + 3))
    yes = x in S
    return dict(prompt="A = {x | %s}일 때, %d ( ) A (∈, ∉ 중 알맞은 것)" % (t, x), answer="∈" if yes else "∉",
                accept=["속한다", "원소이다"] if yes else ["속하지 않는다", "원소가 아니다"], topic="원소와 집합 사이의 관계",
                why="A = %s" % sset(S))


def b3(r):
    t, S = cond_set(r)
    return dict(prompt="{x | %s}를 원소나열법으로 나타내면 ( )" % t, topic="원소나열법", wide=True, **setans(S))


def b4(r):
    t, S = cond_set(r)
    if r.random() < 0.3:
        c = r.choice([1, 2, 3])
        return dict(prompt="A = {x | x는 %d보다 작은 자연수}일 때, n(A) = ( )" % c, topic="유한집합의 원소의 개수", why="A = %s" % sset(range(1, c)), **numans(c - 1))
    return dict(prompt="A = {x | %s}일 때, n(A) = ( )" % t, topic="유한집합의 원소의 개수", why="A = %s" % sset(S), **numans(len(S)))


def b5(r):
    p, a, ac = r.choice([
        ("A의 모든 원소가 B에 속할 때, A를 B의 ( )이라 한다.", "부분집합", ["부분 집합"]),
        ("A가 B의 부분집합일 때, 기호로 A ( ) B와 같이 나타낸다.", "⊂", ["⊆"]),
        ("A ⊂ B이고 B ⊂ A일 때, A ( ) B이다.", "=", ["같다", "＝"]),
        ("A ⊂ B이고 A ≠ B일 때, A를 B의 ( )이라 한다.", "진부분집합", ["진부분 집합"]),
        ("공집합은 모든 집합의 ( )이다.", "부분집합", ["부분 집합"]),
        ("모든 집합은 자기 자신의 ( )이다.", "부분집합", ["부분 집합"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="부분집합")


def b6(r):
    n = r.choice([3, 4, 5, 6])
    A = r.choice([list(range(1, n + 1)), list("abcdef"[:n]), [2 * i for i in range(1, n + 1)]])
    v = sum(1 for _ in subsets(A))
    assert v == 2 ** n
    return dict(prompt="집합 {%s}의 부분집합의 개수는 ( )" % ", ".join(map(str, A)), topic="부분집합의 개수", why="2^%d = %d" % (n, v), **numans(v))


def b7(r):
    n = r.choice([4, 5, 6])
    A = list(range(1, n + 1))
    kind = r.choice(["진", "포함", "제외", "포함제외"])
    if kind == "진":
        v = sum(1 for S in subsets(A) if len(S) < n)
        assert v == 2 ** n - 1
        return dict(prompt="집합 {%s}의 진부분집합의 개수는 ( )" % ", ".join(map(str, A)), topic="진부분집합의 개수", why="2^%d − 1 = %d" % (n, v), **numans(v))
    a, b = r.sample(A, 2)
    if kind == "포함":
        v = sum(1 for S in subsets(A) if a in S); t = "%d을(를) 원소로 갖는" % a; e = n - 1
    elif kind == "제외":
        v = sum(1 for S in subsets(A) if a not in S); t = "%d을(를) 원소로 갖지 않는" % a; e = n - 1
    else:
        v = sum(1 for S in subsets(A) if a in S and b not in S); t = "%d은(는) 갖고 %d은(는) 갖지 않는" % (a, b); e = n - 2
    assert v == 2 ** e
    for d in range(1, 7):
        bat = d in (1, 3, 6)
        t = t.replace("%d을(를)" % d, "%d%s" % (d, "을" if bat else "를")).replace("%d은(는)" % d, "%d%s" % (d, "은" if bat else "는"))
    return dict(prompt="{%s}의 부분집합 중 %s 것의 개수는 ( )" % (", ".join(map(str, A)), t), topic="조건이 있는 부분집합의 개수", why="2^%d = %d" % (e, v), **numans(v))


def b8(r):
    U, A, B = two_sets(r)
    return dict(prompt="A = %s, B = %s일 때, A ∪ B = ( )" % (sset(A), sset(B)), topic="합집합", wide=True, **setans(A | B))


def b9(r):
    U, A, B = two_sets(r)
    op, S = r.choice([("A ∩ B", A & B), ("A − B", A - B), ("B − A", B - A)])
    return dict(prompt="A = %s, B = %s일 때, %s = ( )" % (sset(A), sset(B), op), topic="교집합과 차집합", wide=True, **setans(S))


def b10(r):
    U, A, B = two_sets(r)
    U = set(U)
    return dict(prompt="U = %s, A = %s일 때, A^(C) = ( )" % (sset(U), sset(A)), topic="여집합", wide=True, **setans(U - A))


def b11(r):
    p, a, ac = r.choice([
        ("A ∩ B = ∅일 때, 두 집합 A와 B는 ( )라 한다.", "서로소", []),
        ("전체집합 U의 부분집합 A에 대하여 A ∪ A^(C) = ( )", "U", ["전체집합"]),
        ("전체집합 U의 부분집합 A에 대하여 A ∩ A^(C) = ( )", "∅", ["공집합", "{ }", "{}"]),
        ("전체집합 U의 부분집합 A에 대하여 (A^(C))^(C) = ( )", "A", []),
        ("전체집합 U의 두 부분집합 A, B에 대하여 A − B = A ∩ ( )", "B^(C)", ["B^C", "Bᶜ", "B의 여집합"]),
        ("전체집합 U에 대하여 U^(C) = ( )", "∅", ["공집합", "{ }", "{}"]),
        ("A ⊂ B일 때, A ∩ B = ( )", "A", []),
        ("A ⊂ B일 때, A ∪ B = ( )", "B", []),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="집합의 연산의 성질")


def b12(r):
    p, a, ac = r.choice([
        ("드모르간의 법칙: (A ∪ B)^(C) = A^(C) ( ) B^(C)", "∩", ["교집합"]),
        ("드모르간의 법칙: (A ∩ B)^(C) = A^(C) ( ) B^(C)", "∪", ["합집합"]),
        ("분배법칙: A ∩ (B ∪ C) = (A ∩ B) ( ) (A ∩ C)", "∪", ["합집합"]),
        ("분배법칙: A ∪ (B ∩ C) = (A ∪ B) ( ) (A ∪ C)", "∩", ["교집합"]),
        ("(A ∪ B)^(C) = A^(C) ∩ B^(C)를 ( )의 법칙이라 한다.", "드모르간", ["드 모르간", "드모르간의"]),
        ("A ∪ B = B ∪ A, A ∩ B = B ∩ A를 ( )법칙이라 한다.", "교환", ["교환법칙"]),
        ("(A ∪ B) ∪ C = A ∪ (B ∪ C)를 ( )법칙이라 한다.", "결합", ["결합법칙"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="집합의 연산 법칙")


def b13(r):
    a, b = r.randint(8, 20), r.randint(8, 20)
    t = r.randint(2, min(a, b) - 2)
    u = a + b - t
    if r.random() < 0.5:
        return dict(prompt="n(A) = %d, n(B) = %d, n(A ∩ B) = %d일 때, n(A ∪ B) = ( )" % (a, b, t), topic="합집합의 원소의 개수", why="%d + %d − %d = %d" % (a, b, t, u), **numans(u))
    return dict(prompt="n(A) = %d, n(B) = %d, n(A ∪ B) = %d일 때, n(A ∩ B) = ( )" % (a, b, u), topic="교집합의 원소의 개수", why="%d + %d − %d = %d" % (a, b, u, t), **numans(t))


def b14(r):
    a, b = r.randint(8, 20), r.randint(8, 20)
    t = r.randint(2, min(a, b) - 2)
    N = a + b - t + r.randint(2, 8)
    kind = r.choice(["여", "차", "차2"])
    if kind == "여":
        return dict(prompt="n(U) = %d, n(A) = %d일 때, n(A^(C)) = ( )" % (N, a), topic="여집합의 원소의 개수", why="%d − %d = %d" % (N, a, N - a), **numans(N - a))
    if kind == "차":
        return dict(prompt="n(A) = %d, n(A ∩ B) = %d일 때, n(A − B) = ( )" % (a, t, ), topic="차집합의 원소의 개수", why="%d − %d = %d" % (a, t, a - t), **numans(a - t))
    u = a + b - t
    return dict(prompt="n(A ∪ B) = %d, n(B) = %d일 때, n(A − B) = ( )" % (u, b), topic="차집합의 원소의 개수", why="%d − %d = %d" % (u, b, u - b), **numans(u - b))


def b15(r):
    a, b = r.randint(8, 20), r.randint(8, 20)
    t = r.randint(2, min(a, b) - 2)
    u = a + b - t
    N = u + r.randint(2, 8)
    if r.random() < 0.5:
        return dict(prompt="n(U) = %d, n(A ∪ B) = %d일 때, n(A^(C) ∩ B^(C)) = ( )" % (N, u), topic="드모르간의 법칙과 원소의 개수",
                    why="A^(C) ∩ B^(C) = (A ∪ B)^(C)이므로 %d − %d = %d" % (N, u, N - u), **numans(N - u))
    return dict(prompt="n(U) = %d, n(A ∩ B) = %d일 때, n(A^(C) ∪ B^(C)) = ( )" % (N, t), topic="드모르간의 법칙과 원소의 개수",
                why="A^(C) ∪ B^(C) = (A ∩ B)^(C)이므로 %d − %d = %d" % (N, t, N - t), **numans(N - t))


# ------------------------------------------------------------------ 서술형 3
def e1(r):
    U, A, B = two_sets(r)
    U = set(U)
    return dict(prompt="전체집합 U = %s의 두 부분집합 A = %s, B = %s에 대하여 A ∪ B, A ∩ B, A − B, A^(C)를 각각 구하시오." % (sset(U), sset(A), sset(B)),
                model="A ∪ B = %s, A ∩ B = %s, A − B = %s, A^(C) = %s" % (sset(A | B), sset(A & B), sset(A - B), sset(U - A)),
                keyPoints=["A ∪ B = %s" % sset(A | B), "A ∩ B = %s" % sset(A & B), "A − B = %s" % sset(A - B), "A^(C) = %s" % sset(U - A)],
                rubric=[{"text": "A ∪ B = %s" % sset(A | B), "points": 1}, {"text": "A ∩ B = %s" % sset(A & B), "points": 1},
                        {"text": "A − B = %s" % sset(A - B), "points": 1}, {"text": "A^(C) = %s" % sset(U - A), "points": 2}], h=50)


def e2(r):
    A = r.choice([[1, 2, 3], ["a", "b", "c"], [2, 4, 6], [1, 3, 5], [0, 1, 2], ["x", "y", "z"], [3, 6, 9], ["p", "q", "r"], [1, 2, 4], [5, 10, 15],
                  [2, 3, 5], [4, 5, 6], [7, 8, 9], [1, 4, 7], [2, 5, 8], [0, 2, 4], [1, 5, 9], [3, 5, 7]])
    subs = sorted(subsets(A), key=lambda S: (len(S), sorted(map(str, S))))
    txt = ", ".join("{" + ", ".join(map(str, sorted(S, key=str))) + "}" if S else "∅" for S in subs)
    assert len(subs) == 8
    return dict(prompt="집합 A = {%s}의 부분집합을 모두 구하고, 그 개수가 2^3과 같음을 확인하시오." % ", ".join(map(str, A)),
                model="부분집합은 %s의 8개이다. 2^3 = 8이므로 개수가 같다." % txt,
                keyPoints=["∅과 A 자신을 포함해 8개", "2^3 = 8"],
                rubric=[{"text": "원소가 1개, 2개인 부분집합 6개를 빠짐없이 씀", "points": 2}, {"text": "∅과 A 자신도 부분집합으로 씀", "points": 2},
                        {"text": "개수 8 = 2^3임을 확인함", "points": 1}], h=50)


def e3(r):
    U, A, B = two_sets(r)
    U = set(U)
    kind = r.choice(["합", "교"])
    if kind == "합":
        L1, R1 = "(A ∪ B)^(C)", "A^(C) ∩ B^(C)"
        mid = "A ∪ B = %s" % sset(A | B)
        S = U - (A | B)
        assert S == (U - A) & (U - B)
    else:
        L1, R1 = "(A ∩ B)^(C)", "A^(C) ∪ B^(C)"
        mid = "A ∩ B = %s" % sset(A & B)
        S = U - (A & B)
        assert S == (U - A) | (U - B)
    return dict(prompt="전체집합 U = %s의 두 부분집합 A = %s, B = %s에 대하여 %s와 %s를 각각 구하여 두 집합이 서로 같음을 확인하시오." % (sset(U), sset(A), sset(B), L1, R1),
                model="%s이므로 %s = %s. A^(C) = %s, B^(C) = %s이므로 %s = %s. 따라서 두 집합은 서로 같다(드모르간의 법칙)." % (
                    mid, L1, sset(S), sset(U - A), sset(U - B), R1, sset(S)),
                keyPoints=["%s = %s" % (L1, sset(S)), "A^(C) = %s, B^(C) = %s" % (sset(U - A), sset(U - B)), "%s = %s" % (R1, sset(S))],
                rubric=[{"text": "%s = %s" % (L1, sset(S)), "points": 2}, {"text": "A^(C) = %s, B^(C) = %s" % (sset(U - A), sset(U - B)), "points": 1},
                        {"text": "%s = %s" % (R1, sset(S)), "points": 1}, {"text": "두 집합이 같음을 확인함", "points": 1}], h=50)


def Jf(g):
    return lambda r: _fix(g(r))


if __name__ == "__main__":
    run_concept(META, [Jf(b) for b in [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15]], [Jf(e) for e in [e1, e2, e3]])
