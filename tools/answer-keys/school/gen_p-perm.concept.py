#!/usr/bin/env python3
"""확통-01 여러 가지 순열 (p-perm) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 확통팀, 2026-12-22).
범위: 중복순열 ₙΠᵣ = n^r, 같은 것이 있는 순열 n!/(p!q!…), 최단 경로, 순서가 정해진 나열. 정답은 전수 조사로 센다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
from itertools import permutations, product
from math import factorial, comb
from stage_common import run_concept, F, fs, plain
from pst_lib import nPi, nP, nC, jo, wt, BAT

_spec = importlib.util.spec_from_file_location("pperm3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_p-perm.py"))
P3 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P3)
arrs, multi, spell, fdiv, all_paths, via, grid_svg, WORDS = P3.arrs, P3.multi, P3.spell, P3.fdiv, P3.all_paths, P3.via, P3.grid_svg, P3.WORDS

META = dict(unit="p-perm", tag="확통-01", title="여러 가지 순열", grade="확률과 통계")


def num(v):
    return dict(answer=str(v), accept=[str(v), "%d가지" % v, "%d개" % v])


def b1(r):
    p, a, ac = r.choice([
        ("서로 다른 n개에서 중복을 허락하여 r개를 택하는 순열을 ( )이라 한다.", "중복순열", ["중복 순열"]),
        ("n개에서 r개를 택하는 중복순열의 수를 기호로 ( )로 나타낸다.", "ₙΠᵣ", ["nΠr", "n∏r", "ₙ∏ᵣ"]),
        ("중복순열 ₙΠᵣ에서는 중복을 허락하므로 r이 n보다 ( ) 수도 있다.", "클", ["큰", "크다", "클 수"]),
        ("중복순열은 같은 것을 여러 번 택하는 것을 ( )한다.", "허락", ["허용"]),
        ("중복순열 ₙΠᵣ에서 각 자리에 올 수 있는 것은 ( )가지이다.", "n", []),
        ("중복순열의 수 ₙΠᵣ는 n을 ( )번 곱한 값과 같다.", "r", []),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="중복순열의 뜻")


def b2(r):
    if r.random() < 0.2:
        return dict(prompt="ₙΠᵣ = n^( )", answer="r", accept=[], topic="중복순열의 수 공식")
    n, k = r.choice([(n, k) for n in range(2, 8) for k in range(2, 7) if n != k])
    if r.random() < 0.5:
        return dict(prompt="%s = %d^( )" % (nPi(n, k), n), answer=str(k), accept=[], topic="중복순열의 수 공식", why="%s = %d^%d" % (nPi(n, k), n, k))
    return dict(prompt="%s = ( )^%d" % (nPi(n, k), k), answer=str(n), accept=[], topic="중복순열의 수 공식", why="%s = %d^%d" % (nPi(n, k), n, k))


def b3(r):
    n, k = r.choice([(n, k) for n in range(2, 10) for k in range(2, 8) if 8 <= n ** k <= 1024])
    v = len(list(product(range(n), repeat=k)))
    assert v == n ** k
    return dict(prompt="%s = ( )" % nPi(n, k), topic="중복순열의 수 계산", why="%d^%d = %d" % (n, k, v), answer=str(v), accept=[str(v)])


def b4(r):
    n, k = r.choice([(2, 3), (2, 4), (2, 5), (2, 6), (3, 3), (3, 4), (4, 3), (5, 3), (3, 5), (5, 4)])
    if r.random() < 0.5:
        return dict(prompt="%s = %d일 때, 자연수 r = ( )" % (nPi(n, "r"), n ** k), answer=str(k), accept=[], topic="중복순열의 수(지수 찾기)", why="%d^%d = %d" % (n, k, n ** k))
    return dict(prompt="%s = %d일 때, 자연수 n = ( )" % (nPi("n", k), n ** k), answer=str(n), accept=[], topic="중복순열의 수(밑 찾기)", why="%d^%d = %d" % (n, k, n ** k))


def b5(r):
    n, k = r.choice([(2, 3), (2, 4), (3, 3), (3, 4), (4, 3), (2, 5), (3, 2), (4, 2), (5, 2), (5, 3)])
    v = len(list(product(range(n), repeat=k)))
    p = r.choice(["서로 다른 편지 %d통을 서로 다른 우체통 %d개에 넣는 경우의 수는 ( )" % (k, n),
                  "%d명이 각각 %d가지 메뉴 중 하나씩 고르는 경우의 수는 ( )" % (k, n),
                  "%d명이 각각 %d개의 동아리 중 하나에 가입하는 경우의 수는 ( )" % (k, n)])
    return dict(prompt=p, topic="중복순열의 활용", why="%s = %d^%d = %d" % (nPi(n, k), n, k, v), **num(v))


def b6(r):
    d, L = r.choice([(d, L) for d in range(2, 7) for L in range(2, 6) if 8 <= d ** L <= 700])
    D = list(range(1, d + 1))
    v = len(list(product(D, repeat=L)))
    return dict(prompt="%s 중에서 중복을 허락하여 만드는 %d자리 자연수의 개수는 ( )" % (spell(map(str, D)), L), topic="중복순열(자연수의 개수)",
                why="%d^%d = %d" % (d, L, v), **num(v))


def b7(r):
    d, L = r.choice([(d, L) for d in range(1, 6) for L in range(2, 5) if 4 <= d * (d + 1) ** (L - 1) <= 700])
    D = list(range(0, d + 1))
    v = sum(1 for t in product(D, repeat=L) if t[0] != 0)
    assert v == d * (d + 1) ** (L - 1)
    return dict(prompt="%s 중에서 중복을 허락하여 만드는 %d자리 자연수의 개수는 ( )" % (spell(map(str, D)), L), topic="중복순열(0이 있는 경우)",
                why="맨 앞자리 %d가지 × %d^%d = %d" % (d, d + 1, L - 1, v), **num(v))


def b8(r):
    k, n = r.choice([(k, n) for k in range(2, 6) for n in range(2, 6) if 8 <= n ** k <= 700])
    v = len(list(product(range(n), repeat=k)))
    X, Y = "{%s}" % spell(map(str, range(1, k + 1))), "{%s}" % spell("abcde"[:n])
    return dict(prompt="X = %s에서 Y = %s%s의 함수의 개수는 ( )" % (X, Y, "로" if False else "로"), topic="함수의 개수", why="%s = %d^%d = %d" % (nPi(n, k), n, k, v), **num(v))


def b9(r):
    p, a, ac = r.choice([
        ("같은 것이 p개, q개 있는 n개를 일렬로 나열하는 경우의 수는 n! ÷ ( )", "p!q!", ["p!×q!", "p! × q!", "p! q!", "(p!q!)", "p!·q!", "q!p!"]),
        ("같은 것이 p개 있는 n개를 일렬로 나열하는 경우의 수는 n! ÷ ( )", "p!", []),
        ("같은 것끼리 자리를 바꾸어도 ( ) 배열이므로 그 수만큼 나눈다.", "같은", ["똑같은", "동일한", "같은 것"]),
        ("a, a, a, b, b를 일렬로 나열하는 경우의 수는 5! ÷ (3! × ( ))", "2!", ["2"]),
        ("a, a, b, c, c, c를 일렬로 나열하는 경우의 수는 ( )! ÷ (2! × 3!)", "6", []),
        ("순서가 정해진 k개는 ( ) 것으로 보고 n! ÷ k!로 센다.", "같은", ["동일한", "똑같은"]),
        ("오른쪽 a칸, 위쪽 b칸 가는 최단 경로의 수는 (a + b)! ÷ ( )", "a!b!", ["a!×b!", "a! × b!", "(a!b!)", "a! b!", "a!·b!", "b!a!"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="같은 것이 있는 순열의 수 공식")


def small_multi(r, lo, hi):
    while True:
        cs = [r.randint(1, 3) for _ in range(r.choice([2, 3]))]
        if lo <= sum(cs) <= hi and max(cs) > 1:
            return cs


def b10(r):
    cs = small_multi(r, 3, 5)
    s = "".join("abc"[i] * c for i, c in enumerate(cs))
    v = len(arrs(s))
    assert v == multi(s)
    return dict(prompt="%s 모두 일렬로 나열하는 경우의 수는 ( )" % jo(spell(s), "을", "를"), topic="같은 것이 있는 순열", why="%s = %d" % (fdiv(s), v), **num(v))


def b11(r):
    w = r.choice([x for x in WORDS if len(x) <= 6])
    s = "".join(sorted(w))
    v = len(arrs(s))
    assert v == multi(s)
    return dict(prompt="%s 모두 일렬로 나열하는 경우의 수는 ( )" % jo(spell(w), "을", "를"), topic="같은 것이 있는 순열(문자)", why="%s = %d" % (fdiv(s), v), **num(v))


def b12(r):
    cs = small_multi(r, 4, 6)
    s = "".join("123"[i] * c for i, c in enumerate(cs))
    v = len(arrs(s))
    assert v == multi(s)
    return dict(prompt="%s 모두 써서 만드는 %d자리 자연수의 개수는 ( )" % (jo(spell(s), "을", "를"), len(s)), topic="같은 것이 있는 순열(자연수)", why="%s = %d" % (fdiv(s), v), **num(v))


def b13(r):
    m, n = r.choice([(2, 2), (3, 2), (3, 3), (4, 2), (4, 3), (5, 2), (2, 3), (5, 3), (4, 4), (2, 4)])
    v = len(all_paths(m, n))
    return dict(prompt="오른쪽으로 %d칸, 위쪽으로 %d칸 가는 최단 경로의 수는 ( )" % (m, n), topic="최단 경로의 수",
                why="→ %d개, ↑ %d개를 나열: %s" % (m, n, wt(m, n)), **num(v))


def b14(r):
    n = r.choice([4, 5, 6])
    L = "ABCDEF"[:n]
    k = r.choice([2, 3]) if n > 4 else 2
    sel = r.sample(L, k)
    v = sum(1 for t in permutations(L) if [c for c in t if c in sel] == sel)
    assert v == factorial(n) // factorial(k)
    cond = "%s %s보다 앞에 오는" % (jo(sel[0], "이", "가"), sel[1]) if k == 2 else "%s, %s, %s 이 순서로 오는" % (sel[0], sel[1], jo(sel[2], "이", "가"))
    return dict(prompt="%s 나열할 때, %s 경우의 수는 ( )" % (jo(spell(L), "을", "를"), cond), topic="순서가 정해진 나열",
                why="순서가 정해진 %d개를 같은 것으로 보면 [[%d!/%d!]] = %d" % (k, n, k, v), **num(v))


def b15(r):
    while True:
        cs = small_multi(r, 4, 6)
        s = "".join("abc"[i] * c for i, c in enumerate(cs))
        if cs[0] >= 2:
            break
    A = arrs(s)
    if r.random() < 0.5:
        v = sum(1 for t in A if "a" * cs[0] in "".join(t))
        rest = s[cs[0]:] + "#"
        assert v == multi(rest)
        return dict(prompt="%s 나열할 때, a끼리 모두 이웃하는 경우의 수는 ( )" % jo(spell(s), "을", "를"),
                    topic="같은 것이 있는 순열(이웃)", why="a %d개를 한 묶음으로 보고 %d개를 나열" % (cs[0], len(rest)), **num(v))
    v = sum(1 for t in A if t[0] == "a" and t[-1] == "a")
    rest = s[2:]
    assert v == multi(rest)
    return dict(prompt="%s 나열할 때, 양 끝이 모두 a인 경우의 수는 ( )" % jo(spell(s), "을", "를"),
                topic="같은 것이 있는 순열(양 끝)", why="양 끝에 a를 놓고 나머지 %d개를 나열" % len(rest), **num(v))


# ------------------------------------------------------------------ 서술형
def e1(r):
    n, k = r.choice([(4, 2), (4, 3), (5, 2), (5, 3), (3, 2), (6, 2), (3, 3), (6, 3)])
    D = list(range(1, n + 1))
    p = sum(1 for t in permutations(D, k))
    q = len(list(product(D, repeat=k)))
    assert p == factorial(n) // factorial(n - k) and q == n ** k
    return dict(prompt="숫자 %s 중에서 %d개를 택해 일렬로 나열하여 %d자리 자연수를 만들 때, ㉠ 서로 다른 숫자만 사용하는 경우의 수와 ㉡ 같은 숫자를 여러 번 사용해도 되는 경우의 수를 각각 구하고, 두 값이 다른 이유를 쓰시오."
                       % (spell(map(str, D)), k, k),
                model="㉠ 순열 %s = %s = %d. ㉡ 중복순열 %s = %d^%d = %d. ㉠은 한 번 쓴 숫자를 다시 쓸 수 없어 자리마다 고를 수 있는 수가 하나씩 줄지만, ㉡은 중복을 허락하므로 모든 자리에서 %d가지를 고를 수 있기 때문이다."
                      % (nP(n, k), " × ".join(str(n - i) for i in range(k)), p, nPi(n, k), n, k, q, n),
                keyPoints=["㉠ %d" % p, "㉡ %d" % q, "중복 허락 여부"],
                rubric=[{"text": "㉠ %s = %d" % (nP(n, k), p), "points": 2}, {"text": "㉡ %s = %d" % (nPi(n, k), q), "points": 2},
                        {"text": "중복을 허락하면 자리마다 %d가지를 그대로 고를 수 있다는 이유를 씀" % n, "points": 1}], h=58)


def e2(r):
    while True:
        cs = small_multi(r, 4, 6)
        if len(cs) == 3 or r.random() < 0.4:
            break
    s = "".join("abc"[i] * c for i, c in enumerate(cs))
    v = len(arrs(s))
    assert v == multi(s)
    n = len(s)
    reps = [(ch, s.count(ch)) for ch in sorted(set(s)) if s.count(ch) > 1]
    rtxt = ", ".join("%s %d개" % (jo(ch, "이", "가"), c) for ch, c in reps)
    return dict(prompt="%d개의 문자 %s 모두 일렬로 나열하는 경우의 수를 구하시오. 또, %d!을 그대로 답으로 하면 안 되는 이유를 쓰시오." % (n, jo(spell(s), "을", "를"), n),
                model="%d개 중 같은 것이 %s 있으므로 %s = %d. %d!은 같은 문자를 서로 다른 것으로 보고 센 수인데, 같은 문자끼리 자리를 바꾸어도 같은 배열이어서 같은 배열이 %s가지씩 겹치므로 그만큼 나누어야 한다."
                      % (n, rtxt, fdiv(s), v, n, " × ".join("%d!" % c for _, c in reps)),
                keyPoints=["같은 것이 " + rtxt, "%s = %d" % (fdiv(s), v), "같은 문자끼리 바꾼 것은 같은 배열"],
                rubric=[{"text": "같은 것이 있는 순열의 식 %s 세움" % jo(fdiv(s), "을", "를"), "points": 2}, {"text": "답 %d" % v, "points": 1},
                        {"text": "같은 문자끼리 자리를 바꾼 배열은 같은 것이므로 그 수만큼 나눈다는 이유를 씀", "points": 2}], h=58)


def e3(r):
    while True:
        m, n = r.choice([(3, 2), (3, 3), (4, 2), (4, 3), (2, 3), (5, 3), (4, 4), (5, 2), (3, 4), (5, 4)])
        p = (r.randint(1, m - 1), r.randint(1, n - 1))
        if 0 < p[0] + p[1] < m + n:
            break
    v = sum(1 for t in all_paths(m, n) if p in t)
    a1, a2 = comb(p[0] + p[1], p[0]), comb(m - p[0] + n - p[1], m - p[0])
    assert v == a1 * a2 == via(m, n, p)
    return dict(prompt="바둑판 모양의 도로망에서 B지점은 A지점에서 오른쪽으로 %d칸, 위쪽으로 %d칸 떨어져 있고, P지점은 A지점에서 오른쪽으로 %d칸, 위쪽으로 %d칸 떨어져 있다. A지점에서 P지점을 거쳐 B지점까지 최단 거리로 가는 경우의 수를 구하시오."
                       % (m, n, p[0], p[1]),
                model="A → P는 오른쪽 %d칸, 위쪽 %d칸이므로 %s가지. P → B는 오른쪽 %d칸, 위쪽 %d칸이므로 %s가지. 따라서 %d × %d = %d."
                      % (p[0], p[1], wt(p[0], p[1]), m - p[0], n - p[1], wt(m - p[0], n - p[1]), a1, a2, v),
                keyPoints=["A → P %d가지" % a1, "P → B %d가지" % a2, "%d" % v],
                rubric=[{"text": "A → P의 경우의 수 %d%s 같은 것이 있는 순열로 구함" % (a1, "을" if BAT[str(a1)[-1]] else "를"), "points": 2},
                        {"text": "P → B의 경우의 수 %d%s 구함" % (a2, "을" if BAT[str(a2)[-1]] else "를"), "points": 2},
                        {"text": "곱의 법칙으로 %d × %d = %d" % (a1, a2, v), "points": 1}], h=50)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
