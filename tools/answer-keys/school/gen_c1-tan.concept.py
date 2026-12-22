#!/usr/bin/env python3
"""미적1-04 「접선의 방정식과 평균값 정리」(c1-tan) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적1팀, 2026-12-22).
범위(2022 개정 미적분Ⅰ): 접선의 방정식(곡선 위의 점·기울기가 주어질 때·곡선 밖의 점), 롤의 정리, 평균값 정리. 증가·감소와 극값은 다음 단원이므로 쓰지 않는다.
정답은 Fraction 으로 계산하고 tang() 의 중근 검산·sympy 로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1sub_lib import *
from stage_common import run_concept

META = dict(unit="c1-tan", tag="미적1-04", title="접선의 방정식과 평균값 정리", grade="미적분1")
MVT = mvt_list()


def cubic(r, lead=(1, 1, -1, 2)):
    while True:
        f = P(r.randint(-4, 4), r.randint(-4, 4), r.choice([-3, -2, -1, 0, 1, 2, 3]), r.choice(lead))
        if sum(1 for c in f if c != 0) >= 2 and sum(1 for c in f if c != 0) <= 3:
            return f


def quadr(r):
    return P(r.randint(-4, 4), r.randint(-5, 5), r.choice([1, 1, -1, 2]))


def f1(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="곡선 y = f(x) 위의 점 (a, f(a))에서의 접선은 y − f(a) = ( )(x − a)이다.", answer="f'(a)", accept=["f '(a)", "f′(a)"], topic="접선의 방정식")
    if k == 1:
        return dict(prompt="곡선 y = f(x) 위의 점 (a, f(a))에서의 접선의 기울기는 ( )이다.", answer="f'(a)", accept=["f '(a)", "f′(a)"], topic="접선의 기울기")
    return dict(prompt="곡선 y = f(x) 위의 점 (a, f(a))에서의 접선에 수직인 직선의 기울기는 ( )이다.", answer="-1/f'(a)",
                accept=["−1/f'(a)", "−[[1/f'(a)]]", "-[[1/f'(a)]]", "-1/f′(a)"], topic="접선에 수직인 직선")


def f2(r):
    f = cubic(r); t = r.choice([-2, -1, 1, 2])
    m, n = tang(f, t)
    return dict(prompt="곡선 y = %s 위의 x = %s인 점에서의 접선의 기울기는 ( )이다." % (pstr(f), nn(t)), answer=plain(m), accept=acc(m), topic="접선의 기울기")


def f3(r):
    while True:
        f = quadr(r) if r.random() < 0.5 else cubic(r, (1,)); t = r.choice([-2, -1, 0, 1, 2])
        m, n = tang(f, t)
        if m != 0:
            break
    ans, ac = line_acc(m, n)
    return dict(prompt="곡선 y = %s 위의 x = %s인 점에서의 접선은 y = ( )이다." % (pstr(f), nn(t)), answer=ans[4:], accept=ac + [ans], topic="접선의 방정식", wide=True)


def f4(r):
    f = quadr(r)
    t = r.randint(-3, 3)
    m = ev(der(f), t)
    sol = sp.solve(sp.diff(sx(f), SX) - m, SX)
    assert sol == [t]
    return dict(prompt="곡선 y = %s에 접하고 기울기가 %s인 직선의 접점의 x좌표는 ( )이다." % (pstr(f), nn(m)), answer=plain(t), accept=acc(t), topic="기울기가 주어진 접선")


def f5(r):
    while True:
        f = cubic(r, (1, -1)); t = r.choice([-2, -1, 1, 2])
        m, n = tang(f, t)
        if n != f[0]:
            break
    return dict(prompt="곡선 y = %s 위의 x = %s인 점에서의 접선의 y절편은 ( )이다." % (pstr(f), nn(t)), answer=plain(n), accept=acc(n), topic="접선의 y절편")


def f6(r):
    k = r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9])
    f = P(k * k, 0, 1)
    m, n = tang(f, k)
    assert n == 0 and tang(f, -k)[1] == 0          # 접선이 원점을 지남
    assert [t for t in range(-12, 13) if tang(f, t)[1] == 0] == [-k, k]
    return dict(prompt="원점에서 곡선 y = x^2 + %d에 그은 접선의 접점의 x좌표 중 양수는 ( )이다." % (k * k), answer=str(k), accept=[], topic="곡선 밖의 점에서 그은 접선")


def f7(r):
    while True:
        f = quadr(r); t = r.choice([-2, -1, 1, 2, 3])
        m, n = tang(f, t)
        if m != 0:
            break
    ans = -1 / m
    assert ans * m == -1
    return dict(prompt="곡선 y = %s 위의 x = %s인 점에서의 접선에 수직인 직선의 기울기는 ( )이다." % (pstr(f), nn(t)), answer=plain(ans), accept=acc(ans), topic="접선에 수직인 직선")


def f8(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="롤의 정리: 미분가능한 f(x)에서 f(a) = f(b)이면 f'(c) = ( )인 c가 (a, b)에 존재한다.", answer="0", accept=[], topic="롤의 정리")
    if k == 1:
        return dict(prompt="롤의 정리의 조건: [a, b]에서 연속, (a, b)에서 ( )가능, f(a) = f(b)", answer="미분", accept=["미분가능"], topic="롤의 정리")
    return dict(prompt="f(a) = f(b)일 때 f'(c) = 0인 c가 있음을 말하는 정리는 ( )의 정리이다.", answer="롤", accept=["롤의", "Rolle"], topic="롤의 정리")


def f9(r):
    if r.random() < 0.6:
        p = r.randint(-3, 3); d = r.randint(1, 3); s = r.choice([1, -1, 2])
        f = sc(add(mul(P(-p, 1), P(-p, 1)), P(r.randint(-4, 4))), s)
        a, b, c = p - d, p + d, F(p)
    else:
        k = r.choice([1, 2, -1]); c0 = r.randint(-3, 3)
        f = P(c0, 0, -3 * k, 1)                     # x^2(x − 3k) + c0
        a, b = sorted([0, 3 * k]); c = F(2 * k)
    assert ev(f, a) == ev(f, b) and ev(der(f), c) == 0 and a < c < b
    assert [x for x in rat_roots(der(f)) if a < x < b] == [c]
    return dict(prompt="f(x) = %s에 대하여 [%s, %s]에서 롤의 정리를 만족시키는 c = ( )이다." % (pstr(f), nn(a), nn(b)), answer=plain(c), accept=acc(c), topic="롤의 정리의 c")


def f10(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="평균값 정리: 미분가능한 f(x)에서 [[f(b) − f(a)/b − a]] = ( )인 c가 (a, b)에 존재한다.", answer="f'(c)", accept=["f '(c)", "f′(c)"], topic="평균값 정리")
    if k == 1:
        return dict(prompt="평균값 정리의 조건: [a, b]에서 ( ), (a, b)에서 미분가능", answer="연속", accept=["연속이고"], topic="평균값 정리")
    return dict(prompt="[[f(b) − f(a)/b − a]] = f'(c)인 c가 (a, b)에 있음을 말하는 정리는 ( ) 정리이다.", answer="평균값", accept=["평균값 정리", "평균값의"], topic="평균값 정리")


def f11(r):
    f = quadr(r); a = r.randint(-3, 3); b = a + r.choice([1, 2, 3, 4])
    S = (ev(f, b) - ev(f, a)) / (b - a)
    c = F(a + b, 2)
    assert ev(der(f), c) == S and sp.solve(sp.diff(sx(f), SX) - sp.Rational(S.numerator, S.denominator), SX) == [sp.Rational(a + b, 2)]
    return dict(prompt="f(x) = %s에 대하여 [%s, %s]에서 평균값 정리를 만족시키는 c = ( )이다." % (pstr(f), nn(a), nn(b)), answer=plain(c), accept=acc(c), topic="평균값 정리의 c")


def f12(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="평균값 정리의 c에서의 접선은 두 점 (a, f(a)), (b, f(b))를 지나는 직선과 ( )하다.", answer="평행", accept=[], topic="평균값 정리의 뜻")
    if k == 1:
        return dict(prompt="롤의 정리의 c에서의 접선은 ( )축과 평행하다.", answer="x", accept=["X"], topic="롤의 정리의 뜻")
    return dict(prompt="평균값 정리에서 f(a) = f(b)인 특수한 경우가 ( )의 정리이다.", answer="롤", accept=["롤의", "Rolle"], topic="롤의 정리와 평균값 정리")


def f13(r):
    f, a, b, cs = r.choice(MVT)
    assert len(cs) == 1
    S = (ev(f, b) - ev(f, a)) / (b - a)
    assert ev(der(f), cs[0]) == S
    return dict(prompt="f(x) = %s에 대하여 [%s, %s]에서 평균값 정리를 만족시키는 c = ( )이다." % (pstr(f), nn(a), nn(b)), answer=plain(cs[0]), accept=acc(cs[0]), topic="평균값 정리의 c")


def f14(r):
    t = r.choice([-2, -1, 1, 2]); A = r.randint(-5, 5)
    f = P(0, A, 0, 1)
    m, n = tang(f, t)
    return dict(prompt="곡선 y = x^3 + ax 위의 x = %s인 점에서의 접선의 기울기가 %s이면 a = ( )이다." % (nn(t), nn(m)), answer=str(A), accept=acc(A), topic="접선과 미정계수")


def f15(r):
    while True:
        b = r.randint(-4, 4); t = r.randint(-3, 3)
        f = P(0, b, 1)
        m, n = tang(f, t)
        if n != 0 and m != 0:
            break
    K = sp.Symbol("k")
    assert sp.solve(sp.discriminant(sx(f) - int(m) * SX - K, SX), K) == [int(n)]
    return dict(prompt="직선 y = %s + k가 곡선 y = %s에 접하면 k = ( )이다." % (pstr(P(0, m)), pstr(f)), answer=plain(n), accept=acc(n), topic="접할 조건")


# ------------------------------------------------------------------ 서술형
def e1(r):
    while True:
        f = cubic(r, (1, 1, -1, 2)); t = r.choice([-2, -1, 1, 2])
        m, n = tang(f, t)
        if m != 0 and n != 0:
            break
    y0 = ev(f, t)
    prompt = "곡선 y = %s 위의 점 (%s, %s)에서의 접선의 방정식을 구하는 과정을 쓰시오." % (pstr(f), nn(t), nn(y0))
    model = "f(x) = %s 하면 f'(x) = %s.\n접선의 기울기는 f'(%s) = %s.\n접선의 방정식은 %s = %s, 즉 y = %s." % (
        jo(pstr(f), "라", "이라"), pstr(der(f)), nn(t), nn(m), lin("y", y0), ("%s(%s)" % ("" if m == 1 else "−" if m == -1 else nn(m), lin("x", t))), line_s(m, n))
    return dict(prompt=prompt, model=model, keyPoints=["f'(x) = %s" % pstr(der(f)), "기울기 %s" % nn(m), "y = %s" % line_s(m, n)],
                rubric=[{"text": "도함수 f'(x) = %s" % pstr(der(f)), "points": 2}, {"text": "접선의 기울기 f'(%s) = %s" % (nn(t), nn(m)), "points": 1},
                        {"text": "접선의 방정식 y = %s" % line_s(m, n), "points": 2}], h=50)


def e2(r):
    d = r.choice([1, 2, 3]); c = r.randint(-3, 5); q = c - d * d
    f = P(c, 0, 1)
    for t in (d, -d):
        m, n = tang(f, t)
        assert n == q
    assert [t for t in range(-12, 13) if tang(f, t)[1] == q] == [-d, d]
    curve = pstr(f)
    NEG = pstr(P(c, 0, -1), "t")              # −t^2 + c
    assert ev(P(c, 0, -1), d) == q
    prompt = "점 (0, %s)에서 곡선 y = %s에 그은 접선의 방정식을 모두 구하는 과정을 쓰시오." % (nn(q), curve)
    model = ("접점의 좌표를 (t, %s)이라 하면 y' = 2x이므로 접선의 방정식은 y = 2t(x − t) + %s, 즉 y = 2tx %s.\n"
             "이 직선이 점 (0, %s)을 지나므로 %s = %s, t^2 = %d에서 t = %d 또는 t = −%d.\n따라서 접선의 방정식은 y = %s, y = %s."
             % (pstr(P(c, 0, 1), "t"), pstr(P(c, 0, 1), "t"), "− " + NEG[1:], nn(q), nn(q),
                NEG, d * d, d, d, line_s(2 * d, q), line_s(-2 * d, q)))
    model = model.replace("(0, %s)을" % nn(q), "(0, %s)" % nn(q) + jo(nn(q), "를", "을")[len(nn(q)):])
    return dict(prompt=prompt, model=model, keyPoints=["접점 (t, t^2 + …)", "t = ±%d" % d, "y = %s, y = %s" % (line_s(2 * d, q), line_s(-2 * d, q))],
                rubric=[{"text": "접점의 x좌표를 t로 놓고 접선의 방정식을 세움", "points": 2}, {"text": "점 (0, %s)의 좌표를 대입하여 t = %d, −%d" % (nn(q), d, d), "points": 2},
                        {"text": "y = %s, y = %s" % (line_s(2 * d, q), line_s(-2 * d, q)), "points": 1}], h=54)


def e3(r):
    f, a, b, cs = r.choice(MVT)
    c = cs[0]
    S = (ev(f, b) - ev(f, a)) / (b - a)
    g = add(der(f), P(-S))
    others = [x for x in rat_roots(g) if x != c]
    prompt = "함수 f(x) = %s에 대하여 닫힌구간 [%s, %s]에서 평균값 정리를 만족시키는 실수 c의 값을 구하는 과정을 쓰시오." % (pstr(f), nn(a), nn(b))
    tail = ("c = %s 또는 c = %s. 이 중 %s < c < %s인 것은 c = %s." % (nn(min(c, others[0])), nn(max(c, others[0])), nn(a), nn(b), nn(c))) if others else "c = %s." % nn(c)
    top = "%s − %s" % (nn(ev(f, b)), num(ev(f, a))); bot = "%s − %s" % (nn(b), num(a))
    model = "평균변화율은 [[f(%s) − f(%s)/%s]] = [[%s/%s]] = %s.\nf'(x) = %s이므로 f'(c) = %s에서 %s = 0.\n%s" % (
        nn(b), nn(a), bot, top, bot, nn(S), pstr(der(f)), nn(S), pstr(g, "c"), tail)
    return dict(prompt=prompt, model=model, keyPoints=["평균변화율 %s" % nn(S), "f'(c) = %s" % nn(S), "c = %s" % nn(c)],
                rubric=[{"text": "평균변화율 [[f(%s) − f(%s)/%s]] = %s" % (nn(b), nn(a), nn(b - a), nn(S)), "points": 2}, {"text": "f'(c) = %s 세우고 풂" % jo(nn(S), "를", "을"), "points": 2},
                        {"text": "열린구간 (%s, %s)에 속하는 c = %s" % (nn(a), nn(b), nn(c)), "points": 1}], h=54)


if __name__ == "__main__":
    run_concept(META, [f1, f2, f3, f5, f4, f7, f14, f15, f6, f8, f9, f10, f11, f12, f13], [e1, e2, e3])
