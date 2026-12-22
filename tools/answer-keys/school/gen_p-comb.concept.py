#!/usr/bin/env python3
"""확통-02 중복조합 (p-comb) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 확통팀, 2026-12-22).
범위: 중복조합의 뜻과 기호 ₙHᵣ = ₙ₊ᵣ₋₁Cᵣ, 방정식의 정수해, 같은 물건 나누기, 전개식의 항의 개수, f(a) ≤ f(b) 꼴 함수의 개수."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
from itertools import product, combinations_with_replacement, permutations, combinations
from math import comb, factorial
from stage_common import run_concept
from pst_lib import nH, nC, nP, nPi, H, jo, BAT, sb

_spec = importlib.util.spec_from_file_location("pcomb3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_p-comb.py"))
P3 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P3)
sols, hbrute, hc = P3.sols, P3.hbrute, P3.hc

META = dict(unit="p-comb", tag="확통-02", title="중복조합", grade="확률과 통계")


def num(v):
    return dict(answer=str(v), accept=[str(v), "%d가지" % v, "%d개" % v])


def b1(r):
    p, a, ac = r.choice([
        ("서로 다른 n개에서 중복을 허락하여 r개를 택하는 조합을 ( )이라 한다.", "중복조합", ["중복 조합"]),
        ("n개에서 r개를 택하는 중복조합의 수를 기호로 ( )로 나타낸다.", "ₙHᵣ", ["nHr"]),
        ("중복조합은 중복을 허락하고, 택하는 ( )는 생각하지 않는다.", "순서", []),
        ("중복조합 ₙHᵣ에서는 중복을 허락하므로 r이 n보다 ( ) 수도 있다.", "클", ["큰", "크다"]),
        ("중복을 허락하여 순서 없이 택하는 것은 중복순열과 중복조합 중 ( )이다.", "중복조합", ["중복 조합"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="중복조합의 뜻")


def b2(r):
    p, a, ac = r.choice([
        ("ₙHᵣ = ₙ₊ᵣ₋₁C( )", "r", []),
        ("ₙHᵣ = ( )Cᵣ", "n+r−1", ["n+r-1", "n + r − 1", "n + r - 1", "ₙ₊ᵣ₋₁", "(n+r−1)", "(n+r-1)", "r+n−1", "r+n-1"]),
        ("ₙHᵣ는 ○ r개와 칸막이 ( )개를 나열하는 경우의 수와 같다.", "n−1", ["n-1", "n − 1", "n - 1", "(n−1)", "(n-1)"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="중복조합의 수 공식")


def b3(r):
    n, k = r.choice([(n, k) for n in range(2, 8) for k in range(2, 8)])
    if r.random() < 0.5:
        return dict(prompt="%s = ( )C%s" % (nH(n, k), sb(k)), answer=str(n + k - 1), accept=[], topic="중복조합을 조합으로 바꾸기", why="%d + %d − 1 = %d" % (n, k, n + k - 1))
    return dict(prompt="%s = %sC( )" % (nH(n, k), sb(n + k - 1)), answer=str(k), accept=[str(n - 1)] if n - 1 != k else [], topic="중복조합을 조합으로 바꾸기",
                why="%s = %s (= %s)" % (nH(n, k), nC(n + k - 1, k), nC(n + k - 1, n - 1)))


def b4(r):
    n, k = r.choice([(n, k) for n in range(2, 7) for k in range(2, 7) if H(n, k) <= 130])
    v = hbrute(n, k)
    return dict(prompt="%s = ( )" % nH(n, k), answer=str(v), accept=[str(v)], topic="중복조합의 수 계산", why=hc(n, k))


def b5(r):
    n, k = r.choice([(n, k) for n in range(2, 6) for k in range(2, 7) if 4 <= H(n, k) <= 130])
    v = hbrute(n, k)
    p = r.choice(["%d종류의 과일 중에서 중복을 허락하여 %d개를 고르는 경우의 수는 ( )" % (n, k),
                  "%d가지 맛의 사탕 중에서 중복을 허락하여 %d개를 고르는 경우의 수는 ( )" % (n, k),
                  "후보 %d명에게 %d명이 무기명 투표할 때 개표 결과의 수는 ( )" % (n, k)])
    return dict(prompt=p, topic="중복조합의 활용", why=hc(n, k), **num(v))


def b6(r):
    k, n = r.choice([(2, n) for n in range(3, 10)] + [(3, n) for n in range(3, 10)] + [(4, n) for n in range(3, 8)])
    vs = " + ".join("xyzw"[:k])
    if r.random() < 0.5:
        return dict(prompt="%s = %d의 음이 아닌 정수해의 개수는 %sH( )" % (vs, n, sb(k)), answer=str(n), accept=[], topic="음이 아닌 정수해와 중복조합",
                    why="%d개의 문자에서 중복을 허락하여 %d개를 택한다" % (k, n))
    return dict(prompt="%s = %d의 음이 아닌 정수해의 개수는 ( )H%s" % (vs, n, sb(n)), answer=str(k), accept=[], topic="음이 아닌 정수해와 중복조합",
                why="%d개의 문자에서 중복을 허락하여 %d개를 택한다" % (k, n))


def b7(r):
    k, n = r.choice([(2, n) for n in range(3, 12)] + [(3, n) for n in range(2, 10)] + [(4, n) for n in range(2, 6)])
    v = len(sols(k, n))
    assert v == H(k, n)
    return dict(prompt="%s = %d의 음이 아닌 정수해의 개수는 ( )" % (" + ".join("xyzw"[:k]), n), topic="음이 아닌 정수해의 개수", why=hc(k, n), **num(v))


def b8(r):
    k, n = r.choice([(2, n) for n in range(4, 13)] + [(3, n) for n in range(5, 13)])
    vs = "xyzw"[:k]
    return dict(prompt="%s = %d의 자연수해의 개수는 %s = ( )의 음이 아닌 정수해의 개수와 같다." % (" + ".join(vs), n, " + ".join(v + "′" for v in vs)),
                answer=str(n - k), accept=[], topic="자연수해(치환)", why="각 문자에서 1씩 빼면 %d − %d = %d" % (n, k, n - k))


def b9(r):
    k, n = r.choice([(2, n) for n in range(4, 12)] + [(3, n) for n in range(4, 12)] + [(4, n) for n in range(5, 10)])
    v = len(sols(k, n, 1))
    assert v == H(k, n - k)
    return dict(prompt="%s = %d의 자연수해의 개수는 ( )" % (" + ".join("xyzw"[:k]), n), topic="자연수해의 개수", why=hc(k, n - k), **num(v))


def b10(r):
    k, n = r.choice([(2, n) for n in range(3, 10)] + [(3, n) for n in range(3, 10)] + [(4, n) for n in range(3, 7)])
    v = len(sols(k, n))
    th = r.choice([("사탕", "개"), ("연필", "자루"), ("공", "개")])
    return dict(prompt="같은 %s %d%s를 %d명에게 나누어 주는 경우의 수는 ( ) (0%s도 됨)" % (th[0], n, th[1], k, th[1]), topic="같은 물건 나누기", why=hc(k, n), **num(v))


def b11(r):
    k, n = r.choice([(2, n) for n in range(4, 10)] + [(3, n) for n in range(4, 11)] + [(4, n) for n in range(5, 9)])
    v = len(sols(k, n, 1))
    th = r.choice([("사탕", "개"), ("연필", "자루"), ("공", "개")])
    return dict(prompt="같은 %s %d%s를 %d명에게 1%s 이상씩 나누어 주는 경우의 수는 ( )" % (th[0], n, th[1], k, th[1]), topic="같은 물건 나누기(적어도 하나씩)",
                why="먼저 1%s씩 주고 남은 %d%s를 나누면 %s" % (th[1], n - k, th[1], hc(k, n - k)), **num(v))


def b12(r):
    k, n = r.choice([(2, n) for n in range(3, 10)] + [(3, n) for n in range(2, 9)] + [(4, n) for n in range(2, 6)])
    v = len(sols(k, n))
    return dict(prompt="(%s)^%d의 전개식에서 서로 다른 항의 개수는 ( )" % (" + ".join("abcd"[:k]), n), topic="전개식의 항의 개수", why=hc(k, n), **num(v))


def b13(r):
    k, n = r.choice([(2, n) for n in range(3, 8)] + [(3, n) for n in range(3, 7)])
    Y = range(1, n + 1)
    v = sum(1 for f in product(Y, repeat=k) if all(f[i] <= f[i + 1] for i in range(k - 1)))
    assert v == H(n, k)
    return dict(prompt="f: {%s} → {%s}이고 %s인 f의 개수는 ( )" % (", ".join(map(str, range(1, k + 1))), ", ".join(map(str, Y)), " ≤ ".join("f(%d)" % i for i in range(1, k + 1))),
                topic="함수의 개수(중복조합)", why=hc(n, k), **num(v))


def b14(r):
    n, k = r.choice([(3, 2), (4, 2), (5, 2), (4, 3), (5, 3), (3, 3), (6, 2)])
    kind = r.choice(["P", "Pi", "C", "H", "이름"])
    D = range(n)
    if kind == "이름":
        p, a, ac = r.choice([("순서를 생각하고 중복을 허락하여 택하면 ( )이다.", "중복순열", ["중복 순열"]),
                             ("순서를 생각하지 않고 중복을 허락하여 택하면 ( )이다.", "중복조합", ["중복 조합"]),
                             ("순서를 생각하지 않고 중복 없이 택하면 ( )이다.", "조합", []),
                             ("순서를 생각하고 중복 없이 택하면 ( )이다.", "순열", [])])
        return dict(prompt=p, answer=a, accept=ac, topic="순열·조합·중복순열·중복조합 구분")
    v = {"P": sum(1 for _ in permutations(D, k)), "Pi": sum(1 for _ in product(D, repeat=k)), "C": sum(1 for _ in combinations(D, k)),
         "H": sum(1 for _ in combinations_with_replacement(D, k))}[kind]
    txt = {"P": "순서 있게 중복 없이", "Pi": "순서 있게 중복을 허락하여", "C": "순서 없이 중복 없이", "H": "순서 없이 중복을 허락하여"}[kind]
    sym = {"P": nP, "Pi": nPi, "C": nC, "H": nH}[kind](n, k)
    return dict(prompt="서로 다른 %d개에서 %s %d개를 택하는 경우의 수는 ( )" % (n, txt, k), topic="순열·조합·중복순열·중복조합 구분", why="%s = %d" % (sym, v), **num(v))


def b15(r):
    N = r.randint(3, 7)
    if r.random() < 0.5:
        v = sum(1 for a in range(1, N + 1) for b in range(1, N + 1) if a <= b)
        assert v == H(N, 2)
        return dict(prompt="%d 이하의 자연수 a, b에서 a ≤ b인 (a, b)의 개수는 ( )" % N, topic="대소 조건과 중복조합", why=hc(N, 2), **num(v))
    v = sum(1 for t in product(range(1, N + 1), repeat=3) if t[0] <= t[1] <= t[2])
    assert v == H(N, 3)
    return dict(prompt="%d 이하의 자연수에서 a ≤ b ≤ c인 (a, b, c)의 개수는 ( )" % N, topic="대소 조건과 중복조합", why=hc(N, 3), **num(v))


# ------------------------------------------------------------------ 서술형
def e1(r):
    n, k = r.choice([(3, 2), (2, 3), (4, 2), (2, 4), (3, 3), (2, 5)])
    items = "1234"[:n] if r.random() < 0.5 else "abcd"[:n]
    lst = ["{%s}" % ", ".join(t) for t in combinations_with_replacement(items, k)]
    v = len(lst)
    assert v == H(n, k)
    return dict(prompt="%d개의 %s %s에서 중복을 허락하여 %d개를 택하는 경우를 모두 나열하고, 그 개수가 %s의 값과 같음을 확인하시오." % (n, "숫자" if items[0] == "1" else "문자", ", ".join(items), k, nH(n, k)),
                model="택하는 경우는 %s의 %d가지이다. %s이므로 나열한 개수와 같다." % (", ".join(lst), v, hc(n, k)),
                keyPoints=["%d가지를 빠짐없이 나열" % v, hc(n, k)],
                rubric=[{"text": "중복을 허락한 %d가지 경우를 빠짐없이, 겹치지 않게 나열함(순서만 다른 것은 같은 것으로 봄)" % v, "points": 3},
                        {"text": "%s 계산하여 개수가 같음을 확인함" % jo(hc(n, k), "을", "를"), "points": 2}], h=58)


def e2(r):
    k, n = r.choice([(3, n) for n in range(6, 12)] + [(4, n) for n in range(6, 10)])
    vs = "xyzw"[:k]
    v = len(sols(k, n, 1))
    assert v == H(k, n - k)
    sub = ", ".join("%s = %s′ + 1" % (c, c) for c in vs)
    return dict(prompt="방정식 %s = %s 만족시키는 자연수 %s의 순서쌍의 개수를 구하시오. (음이 아닌 정수해의 개수로 바꾸는 과정을 쓰시오.)" % (" + ".join(vs), jo(n, "을", "를"), ", ".join(vs)),
                model="%s (%s은 음이 아닌 정수)로 놓으면 %s = %d − %d = %d. 음이 아닌 정수해의 개수는 %s." % (sub, ", ".join(c + "′" for c in vs), " + ".join(c + "′" for c in vs), n, k, n - k, hc(k, n - k)),
                keyPoints=["각 문자에서 1씩 뺌", "%s = %d" % (" + ".join(c + "′" for c in vs), n - k), "%d" % v],
                rubric=[{"text": "각 문자에서 1씩 빼어(치환) %s = %d%s 얻음" % (" + ".join(c + "′" for c in vs), n - k, "을" if BAT[str(n - k)[-1]] else "를"), "points": 2},
                        {"text": "중복조합 %s로 나타냄" % nH(k, n - k), "points": 2}, {"text": "답 %d" % v, "points": 1}], h=58)


def e3(r):
    k, n = r.choice([(3, n) for n in range(5, 11)] + [(4, n) for n in range(5, 9)])
    th = r.choice([("사탕", "개"), ("연필", "자루"), ("구슬", "개")])
    a, b = len(sols(k, n)), len(sols(k, n, 1))
    assert a == H(k, n) and b == H(k, n - k)
    return dict(prompt="같은 종류의 %s %d%s를 %d명의 학생에게 남김없이 나누어 줄 때, ㉠ 받지 못하는 학생이 있어도 되는 경우의 수와 ㉡ 모든 학생이 적어도 1%s씩 받는 경우의 수를 각각 구하시오." % (th[0], n, th[1], k, th[1]),
                model="㉠ %d명에서 중복을 허락하여 %d번 택하는 것과 같으므로 %s. ㉡ 먼저 1%s씩 나누어 주고 남은 %d%s를 나누면 되므로 %s." % (k, n, hc(k, n), th[1], n - k, th[1], hc(k, n - k)),
                keyPoints=["㉠ %s = %d" % (nH(k, n), a), "㉡ %s = %d" % (nH(k, n - k), b)],
                rubric=[{"text": "㉠ 중복조합 %s로 나타냄" % nH(k, n), "points": 1}, {"text": "㉠ %d" % a, "points": 1},
                        {"text": "㉡ 먼저 1%s씩 주고 남은 %d%s를 나누는 것으로 바꿈(%s)" % (th[1], n - k, th[1], nH(k, n - k)), "points": 2}, {"text": "㉡ %d" % b, "points": 1}], h=58)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
