#!/usr/bin/env python3
"""미적1-02 「함수의 연속」(c1-cont) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적1팀, 2026-12-22).
범위(2022 개정 미적분Ⅰ): 연속의 뜻(세 조건), 구간, 연속함수의 성질, 최대·최소 정리, 사잇값 정리. 미분은 쓰지 않는다.
정답은 Fraction 으로 계산하고 sympy 극한으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1sub_lib import *
from stage_common import run_concept

META = dict(unit="c1-cont", tag="미적1-02", title="함수의 연속", grade="미적분1")


def f1(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="f(x)가 x = a에서 연속이면 lim(x→a) f(x) = ( )이다.", answer="f(a)", accept=["f (a)"], topic="연속의 뜻")
    if k == 1:
        return dict(prompt="f(x)가 x = a에서 연속이 아닐 때, x = a에서 ( )이라 한다.", answer="불연속", accept=["불연속이다"], topic="연속의 뜻")
    return dict(prompt="x = a에서 연속이려면 극한값 lim(x→a) f(x)가 ( )해야 한다.",
                answer="존재", accept=["존재한다"], topic="연속의 뜻")


def f2(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="x = a에서 좌극한과 우극한이 다르면 f(x)는 x = a에서 ( )이다.",
                    answer="불연속", accept=[], topic="불연속")
    if k == 1:
        return dict(prompt="f(a)가 정의되지 않으면 f(x)는 x = a에서 ( )이다.", answer="불연속", accept=[], topic="불연속")
    return dict(prompt="lim(x→a) f(x) = f(a)이면 f(x)는 x = a에서 ( )이다.", answer="연속", accept=[], topic="연속의 뜻")


def f3(r):
    k = r.randrange(4)
    if k == 0:
        return dict(prompt="{x | a ≤ x ≤ b}를 ( )구간이라 하고 [a, b]로 나타낸다.", answer="닫힌", accept=["닫힌구간"], topic="구간")
    if k == 1:
        return dict(prompt="{x | a < x < b}를 ( )구간이라 하고 (a, b)로 나타낸다.", answer="열린", accept=["열린구간"], topic="구간")
    a = r.randint(-5, 3); b = a + r.randint(1, 6)
    if k == 2:
        return dict(prompt="{x | %s ≤ x < %s}를 구간의 기호로 나타내면 ( )이다." % (nn(a), nn(b)), answer="[%d, %d)" % (a, b), accept=["[%s, %s)" % (nn(a), nn(b)), "[%d,%d)" % (a, b)], topic="구간")
    return dict(prompt="{x | %s < x ≤ %s}를 구간의 기호로 나타내면 ( )이다." % (nn(a), nn(b)), answer="(%d, %d]" % (a, b), accept=["(%s, %s]" % (nn(a), nn(b)), "(%d,%d]" % (a, b)], topic="구간")


def f4(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="f(x), g(x)가 x = a에서 연속이면 f(x)g(x)도 x = a에서 ( )이다.", answer="연속", accept=[], topic="연속함수의 성질")
    if k == 1:
        return dict(prompt="f(x), g(x)가 x = a에서 연속이고 g(a) ( ) 0이면 [[f(x)/g(x)]]도 연속이다. (기호)",
                    answer="≠", accept=["=/=", "!=", "≠ 0"], topic="연속함수의 성질")
    return dict(prompt="구간의 모든 x에서 연속인 함수를 그 구간에서 ( )라 한다.", answer="연속함수", accept=["연속", "연속 함수"], topic="연속함수")


def f5(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="다항함수는 ( ) 실수 x에서 연속이다.", answer="모든", accept=["모든 실수", "임의의"], topic="다항함수의 연속")
    a = r.choice([x for x in range(-6, 7) if x != 0])
    c = r.choice([1, 2, 3, 5])
    eun = jo(str(c), "는", "은")[len(str(c)):]      # 분수는 분자를 마지막에 읽는다
    if k == 1:
        assert sp.limit(c / (SX - a), SX, a, "+") == sp.oo
        return dict(prompt="f(x) = [[%d/%s]]%s x = ( )에서 불연속이다." % (c, lin("x", a), eun), answer=str(a), accept=acc(a), topic="불연속인 점")
    return dict(prompt="f(x) = [[x + %d/%s]]%s x ≠ ( )인 모든 실수 x에서 연속이다." % (c, lin("x", a), eun), answer=str(a), accept=acc(a), topic="유리함수의 연속")


def f6(r):
    while True:
        p = r.randint(-2, 3)
        m, b = r.choice([1, 2, 3, -1, -2]), r.randint(-4, 4)
        g = P(r.randint(-4, 4), r.randint(-3, 3), 1)
        k = ev(g, p) - m * p
        if k != 0:
            break
    left = "%s + a" % pstr(P(0, m))
    assert sp.limit(sx(P(k, m)), SX, p, "-") == sx(g).subs(SX, p)
    return dict(prompt="f(x) = %s (x < %s), %s (x ≥ %s)가 연속이면 a = ( )이다." % (left, nn(p), pstr(g), nn(p)),
                answer=plain(k), accept=acc(k), topic="연속이 되도록 하는 상수")


def f7(r):
    p = r.choice([x for x in range(-5, 6) if x != 0])
    q = r.choice([x for x in range(-4, 5) if x != p])
    num = mul(P(-p, 1), P(-q, 1))
    k = p - q
    assert sp.limit(sx(num) / (SX - p), SX, p) == k
    return dict(prompt="f(x) = [[%s/%s]] (x ≠ %s), f(%s) = k가 연속이면 k = ( )이다." % (pstr(num), lin("x", p), nn(p), nn(p)),
                answer=plain(k), accept=acc(k), topic="연속이 되도록 하는 상수")


def f8(r):
    a = r.randint(-3, 4); v = r.choice([x for x in range(-5, 7) if x != 0])
    k = r.randrange(2)
    g = P(r.randint(-3, 3), r.choice([1, 2, 3] if k == 0 else [1, 2, 3, -1, -2]))
    if k == 0:
        ans = ev(g, a) + v
        p = "f(x)가 연속이고 f(%s) = %s일 때 lim(x→%s) {f(x) + %s} = ( )이다." % (nn(a), nn(v), nn(a), pstr(g))
    else:
        ans = ev(g, a) * v
        p = "f(x)가 연속이고 f(%s) = %s일 때 lim(x→%s) (%s)f(x) = ( )이다." % (nn(a), nn(v), nn(a), pstr(g))
    return dict(prompt=p, answer=plain(ans), accept=acc(ans), topic="연속함수의 극한")


def f9(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="닫힌구간에서 연속인 함수는 그 구간에서 반드시 ( )과 최솟값을 갖는다.", answer="최댓값", accept=["최대값", "최댓값"], topic="최대·최소 정리")
    if k == 1:
        return dict(prompt="( )구간 [a, b]에서 연속인 함수는 반드시 최댓값과 최솟값을 갖는다.", answer="닫힌", accept=["닫힌구간"], topic="최대·최소 정리")
    return dict(prompt="닫힌구간에서 연속인 함수가 최댓값·최솟값을 가짐을 말하는 정리는 ( ) 정리이다.", answer="최대·최소", accept=["최대 최소", "최대최소", "최대·최소 정리", "최대와 최소"], topic="최대·최소 정리")


def quad_ext(f, lo, hi):
    """이차함수의 닫힌구간 최댓값·최솟값 (끝점 + 꼭짓점) — 촘촘한 값으로 검산"""
    v = -f[1] / (2 * f[2])
    xs = [F(lo), F(hi)] + ([v] if lo < v < hi else [])
    vals = [ev(f, x) for x in xs]
    grid = [ev(f, F(lo) + (F(hi) - F(lo)) * F(i, 240)) for i in range(241)]
    assert max(grid) == max(vals) and min(grid) == min(vals)
    return max(vals), min(vals)


def f10(r):
    p = r.randint(-2, 3); s = r.choice([1, 1, -1])
    f = sc(add(mul(P(-p, 1), P(-p, 1)), P(r.randint(-4, 4))), s)
    lo = p - r.randint(0, 2); hi = p + r.randint(1, 3)
    if lo == p and r.random() < 0.5:
        lo, hi = p - 3, p - 1
    M, m = quad_ext(f, lo, hi)
    big = r.random() < 0.5
    return dict(prompt="닫힌구간 [%s, %s]에서 f(x) = %s의 %s은 ( )이다." % (nn(lo), nn(hi), pstr(f), "최댓값" if big else "최솟값"),
                answer=plain(M if big else m), accept=acc(M if big else m), topic="최댓값과 최솟값")


def f11(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="[a, b]에서 연속이고 f(a) ≠ f(b)이면 그 사이의 값 k에 대하여 f(c) = ( )인 c가 (a, b)에 있다.",
                    answer="k", accept=[], topic="사잇값 정리")
    if k == 1:
        return dict(prompt="f(a)와 f(b) 사이의 값 k에 대하여 f(c) = k인 c가 있음을 말하는 정리는 ( ) 정리이다.",
                    answer="사잇값", accept=["사이값", "사잇값 정리", "중간값"], topic="사잇값 정리")
    return dict(prompt="사잇값 정리는 f(x)가 닫힌구간 [a, b]에서 ( )일 때 성립한다.",
                answer="연속", accept=["연속함수"], topic="사잇값 정리")


def f12(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="[a, b]에서 연속이고 f(a)f(b) ( ) 0이면 f(x) = 0은 (a, b)에서 실근을 갖는다. (부등호)",
                    answer="<", accept=["＜", "< 0"], topic="사잇값 정리와 실근")
    if k == 1:
        return dict(prompt="[a, b]에서 연속이고 f(a), f(b)의 ( )가 다르면 f(x) = 0은 (a, b)에서 실근을 갖는다.",
                    answer="부호", accept=[], topic="사잇값 정리와 실근")
    return dict(prompt="[a, b]에서 연속이고 f(a)f(b) < 0이면 f(x) = 0은 (a, b)에서 적어도 ( )개의 실근을 갖는다.",
                answer="1", accept=["한", "하나"], topic="사잇값 정리와 실근")


def inc_cubic(r):
    """증가하는 삼차함수 x^3 + bx + c (b ≥ 1) — 실근이 하나뿐이고 정수가 아닌 것, 실근이 있는 구간 (n, n + 1)"""
    while True:
        b = r.randint(1, 4); c = r.randint(-30, 30)
        f = P(c, b, 0, 1)
        ns = [n for n in range(-6, 6) if ev(f, n) * ev(f, n + 1) < 0]
        if len(ns) == 1:
            n = ns[0]
            rt = sp.nsolve(sx(f), SX, n + 0.5)
            assert n < rt < n + 1 and len(sp.real_roots(sx(f))) == 1
            return f, n


def f13(r):
    f, n = inc_cubic(r)
    return dict(prompt="%s = 0의 실근이 구간 (n, n + 1)에 있을 때, 정수 n = ( )이다." % pstr(f), answer=str(n), accept=acc(n), topic="실근이 있는 구간")


def f14(r):
    while True:
        p, q = sorted(r.sample(range(-5, 6), 2))
        if p + q != 0:
            break
    den = mul(P(-p, 1), P(-q, 1))
    k = r.randrange(3)
    roots = sp.solve(sx(den), SX)
    assert sorted(roots) == [p, q]
    if k == 0:
        return dict(prompt="f(x) = [[1/%s]]이 불연속인 x의 값은 ( )개이다." % pstr(den), answer="2", accept=["두", "둘"], topic="불연속인 점")
    if k == 1:
        return dict(prompt="f(x) = [[x/%s]]가 불연속인 모든 x의 값의 합은 ( )이다." % pstr(den), answer=str(p + q), accept=acc(p + q), topic="불연속인 점")
    c = r.randint(1, 9)
    assert sp.solve(SX ** 2 + c, SX, domain=sp.S.Reals) == [] or all(not s.is_real for s in sp.solve(SX ** 2 + c, SX))
    return dict(prompt="f(x) = [[x/x^2 + %d]]가 불연속인 x의 값은 ( )개이다." % c, answer="0", accept=["없다", "0개"], topic="불연속인 점")


def f15(r):
    p = r.choice([x for x in range(-4, 5) if x != 0])
    q = r.choice([x for x in range(-5, 6) if x != p])
    g = mul(P(-p, 1), P(-q, 1))
    ans = p - q
    assert sp.limit(sx(g) / (SX - p), SX, p) == ans
    return dict(prompt="연속함수 f(x)가 (%s)f(x) = %s 만족시킬 때, f(%s) = ( )이다." % (lin("x", p), jo(pstr(g), "를", "을"), nn(p)), answer=plain(ans), accept=acc(ans), topic="연속함수의 함숫값")


# ------------------------------------------------------------------ 서술형
def e1(r):
    while True:
        p = r.randint(-2, 3)
        g1 = P(r.randint(-4, 4), r.choice([1, 2, 3, -1, -2]))
        g2 = P(r.randint(-4, 4), r.randint(-2, 2), r.choice([1, -1]))
        L, R = ev(g1, p), ev(g2, p)
        cont = r.random() < 0.4
        if cont:
            g1 = add(g1, P(R - L)); L = R
        if (L == R) == cont and g1[0] != 0:
            break
    assert sp.limit(sx(g1), SX, p, "-") == L and sp.limit(sx(g2), SX, p, "+") == R
    prompt = "x < %s일 때 f(x) = %s, x ≥ %s일 때 f(x) = %s인 함수 f(x)가 x = %s에서 연속인지 불연속인지 조사하고, 그 까닭을 쓰시오." % (nn(p), pstr(g1), nn(p), pstr(g2), nn(p))
    if cont:
        concl = "좌극한과 우극한이 같으므로 lim(x→%s) f(x) = %s이고, 이 값이 f(%s) = %s과 같다. 따라서 f(x)는 x = %s에서 연속이다." % (nn(p), nn(L), nn(p), nn(R), nn(p))
        concl = concl.replace("%s과 같다" % nn(R), jo(nn(R), "와", "과") + " 같다")
        last = "극한값과 함숫값이 같으므로 연속"
    else:
        concl = "좌극한과 우극한이 서로 다르므로 lim(x→%s) f(x)가 존재하지 않는다. 따라서 f(x)는 x = %s에서 불연속이다." % (nn(p), nn(p))
        last = "극한값이 존재하지 않으므로 불연속"
    model = "f(%s) = %s. lim(x→%s−) f(x) = %s, lim(x→%s+) f(x) = %s.\n%s" % (nn(p), nn(R), nn(p), nn(L), nn(p), nn(R), concl)
    return dict(prompt=prompt, model=model, keyPoints=["좌극한 %s" % nn(L), "우극한 %s" % nn(R), "연속" if cont else "불연속"],
                rubric=[{"text": "좌극한 %s" % nn(L), "points": 2}, {"text": "우극한(또는 함숫값) %s" % nn(R), "points": 1}, {"text": last, "points": 2}], h=52)


def e2(r):
    while True:
        p = r.choice([x for x in range(-3, 4) if x != 0])
        q = r.choice([x for x in range(-4, 5) if x != p and x != 0])
        if p + q != 0:
            break
    num = mul(P(-p, 1), P(-q, 1)); a, b = num[1], num[0]; k = p - q
    A, B = sp.symbols("a b")
    sol = sp.solve([p * p + A * p + B, 2 * p + A - k], [A, B])
    assert sol[A] == a and sol[B] == b and sp.limit(sx(num) / (SX - p), SX, p) == k
    prompt = "x ≠ %s일 때 f(x) = [[x^2 + ax + b/%s]], f(%s) = %s인 함수 f(x)가 x = %s에서 연속이 되도록 하는 상수 a, b의 값을 구하는 과정을 쓰시오." % (nn(p), lin("x", p), nn(p), nn(k), nn(p))
    model = ("x = %s에서 연속이므로 lim(x→%s) [[x^2 + ax + b/%s]] = %s.\nx → %s일 때 (분모) → 0이고 극한값이 존재하므로 (분자) → 0, 즉 %s = 0 … ①\n"
             "①에서 b를 소거하면 분자는 (%s)(%s)로 인수분해되므로 극한값은 %s = %s, a = %s. ①에서 b = %s."
             % (nn(p), nn(p), lin("x", p), nn(k), nn(p), lc((p * p, ""), (p, "a"), (1, "b")), lin("x", p), lc((1, "x"), (1, "a"), (p, "")), lc((2 * p, ""), (1, "a")), nn(k), nn(a), nn(b)))
    return dict(prompt=prompt, model=model, keyPoints=["(분자) → 0", "a = %s" % nn(a), "b = %s" % nn(b)],
                rubric=[{"text": "연속 조건: 극한값 = f(%s) = %s" % (nn(p), nn(k)), "points": 1}, {"text": "(분모) → 0이므로 (분자) → 0: %s = 0" % lc((p * p, ""), (p, "a"), (1, "b")), "points": 2},
                        {"text": "a = %s, b = %s" % (nn(a), nn(b)), "points": 2}], h=56)


def num_(x):
    return nn(x) if x >= 0 else "(%s)" % nn(x)


def e3(r):
    f, n = inc_cubic(r)
    a, b = ev(f, n), ev(f, n + 1)
    prompt = "방정식 %s = 0이 열린구간 (%s, %s)에서 적어도 하나의 실근을 가짐을 사잇값 정리를 이용하여 설명하시오." % (pstr(f), nn(n), nn(n + 1))
    model = ("f(x) = %s이라 하면 f(x)는 다항함수이므로 닫힌구간 [%s, %s]에서 연속이다.\nf(%s) = %s %s 0, f(%s) = %s %s 0이므로 f(%s)f(%s) < 0이다.\n"
             "따라서 사잇값 정리에 의하여 f(c) = 0인 c가 열린구간 (%s, %s)에 적어도 하나 존재한다."
             % (pstr(f), nn(n), nn(n + 1), nn(n), nn(a), "<" if a < 0 else ">", nn(n + 1), nn(b), "<" if b < 0 else ">", nn(n), nn(n + 1), nn(n), nn(n + 1)))
    return dict(prompt=prompt, model=model, keyPoints=["닫힌구간에서 연속", "f(%s) = %s, f(%s) = %s" % (nn(n), nn(a), nn(n + 1), nn(b)), "부호가 다름 → 사잇값 정리"],
                rubric=[{"text": "f(x)가 닫힌구간 [%s, %s]에서 연속임을 밝힘" % (nn(n), nn(n + 1)), "points": 1},
                        {"text": "f(%s) = %s, f(%s) = %s 계산" % (nn(n), nn(a), nn(n + 1), nn(b)), "points": 2},
                        {"text": "두 값의 부호가 다르므로 사잇값 정리에 의하여 실근이 존재", "points": 2}], h=52)


if __name__ == "__main__":
    run_concept(META, [f1, f3, f2, f4, f5, f7, f6, f8, f15, f14, f9, f10, f11, f12, f13], [e1, e2, e3])
