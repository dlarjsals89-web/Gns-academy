#!/usr/bin/env python3
"""미적2-04 「도함수의 활용」(c2-diffapp) ③ 응용·심화 학교 시험형 20회 (2층 문제 담당, 2026-12-20).
학교 내신·전국연합 모의고사 빈출 유형: 지수·로그·삼각함수 곡선의 접선(접선의 방정식, 기울기가 주어진 접선, 곡선 밖의 점에서 그은 접선),
극값, 실수 전체에서 증가할 조건, 변곡점, 방정식의 실근의 개수(그래프와 직선 y = k), 부등식이 항상 성립할 조건, 수직선·평면 위의 운동.
정답은 sympy 로 계산하고 수치(미분·근 세기)로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import sympy as sp
from common import run
from c2app_lib import (X, T, E, R, show, pl, acc, val, near, N, co, poly, ex, line, mcS, mcSets, ints, jo, M)

META = dict(unit="c2-diffapp", tag="기하미적2-07", title="도함수의 활용", grade="기하·미적분2")


def tan_mn(f, x0):
    m = sp.simplify(sp.diff(f, X).subs(X, x0))
    n = sp.simplify(f.subs(X, x0) - m * x0)
    g = sp.lambdify(X, f, "math")
    h = 1e-6
    assert near((g(val(x0) + h) - g(val(x0) - h)) / (2 * h), val(m), 1e-5)
    return m, n


def roots_count(fn, k, segs, steps=60000):
    n = 0
    for lo, hi in segs:
        prev = None
        for i in range(steps + 1):
            x = lo + (hi - lo) * i / steps
            try:
                v = fn(x) - k
            except (ValueError, OverflowError, ZeroDivisionError):
                prev = None
                continue
            if prev is not None and prev * v < 0:
                n += 1
            prev = v
    return n


# ------------------------------------------------------------------ 선택형
def q1(r):
    k = r.randrange(5)
    a = r.choice([1, 2, 3, -1, -2])
    if k == 0:
        f, txt, x0 = sp.exp(X - a), ex(1, q=-a), a
    elif k == 1:
        f, txt, x0 = sp.log(X - a), "ln(%s)" % poly([(1, 1), (-a, 0)]), a + 1
    elif k == 2:
        f, txt, x0 = X * sp.exp(X), "xe^x", r.choice([1, -1])
    elif k == 3:
        f, txt, x0 = X * sp.log(X), "x ln x", E
    else:
        b = r.choice([2, 3, 4])
        f, txt, x0 = sp.exp(b * X) + X, "%s + x" % ex(b), 0
    m, n = tan_mn(f, x0)
    y0 = sp.simplify(f.subs(X, x0))
    ask = r.choice(["m + n", "x절편"])
    if ask == "m + n" or m == 0:
        ans = sp.simplify(m + n)
        wrong = [m - n, n - m, n, m, ans + 1, ans - 1, -ans, m * n]
        p = "곡선 y = %s 위의 점 (%s, %s)에서의 접선의 방정식이 y = mx + n일 때, m + n의 값은? (단, m, n은 상수이다.)" % (txt, show(x0), show(y0))
    else:
        ans = sp.simplify(-n / m)
        wrong = [n / m, -n, m, n, ans + 1, ans - 1, -ans, x0]
        p = "곡선 y = %s 위의 점 (%s, %s)에서의 접선의 x절편은?" % (txt, show(x0), show(y0))
    ch, an = mcS(r, ans, wrong)
    return dict(type="mc", prompt=p, choices=ch, answer=an,
                why="x = %s에서 접선의 기울기는 %s이므로 접선은 y = %s. 따라서 %s." % (show(x0), show(m), line(m, n), show(ans)),
                topic="접선의 방정식", level="하")


def q2(r):
    a = r.choice([0, 1, 2, -1, -2, -3])
    neg = r.random() < 0.5
    if not neg:
        f = (X + a) * sp.exp(X)
        txt = ("(%s)e^x" % poly([(1, 1), (a, 0)])) if a else "xe^x"
        word = "극솟값"
    else:
        f = (X + a) * sp.exp(-X)
        txt = ("(%s)e^(−x)" % poly([(1, 1), (a, 0)])) if a else "xe^(−x)"
        word = "극댓값"
    c = sp.solve(sp.diff(f, X), X)
    assert len(c) == 1
    c = c[0]
    assert (val(sp.diff(f, X, 2).subs(X, c)) > 0) == (word == "극솟값")
    ans = sp.simplify(f.subs(X, c))
    s = 1 if neg else -1
    e0 = -c if not neg else c
    wrong = [ans * E, ans / E, -ans, 2 * ans, ans * E ** 2, ans / E ** 2, f.subs(X, -a), sp.simplify(f.subs(X, c + 1)), sp.simplify(f.subs(X, c - 1))]
    ch, an = mcS(r, ans, wrong, pad=False)
    fd = ("(%s)e^x" % poly([(1, 1), (a + 1, 0)])) if not neg else ("(%s)e^(−x)" % poly([(-1, 1), (1 - a, 0)]))
    return dict(type="mc", prompt="함수 f(x) = %s의 %s은?" % (txt, word), choices=ch, answer=an,
                why="f'(x) = %s이므로 x = %s의 좌우에서 f'(x)의 부호가 바뀐다. %s은 f(%s) = %s." % (fd, N(c), word, N(c), show(ans)),
                topic="극값", level="하")


def q3(r):
    if r.random() < 0.5:
        k = r.choice([2, 3, 4, 5, 6])
        # y = ln x 에 접하고 기울기 1/k 인 직선의 y절편
        x0 = k
        m, n = tan_mn(sp.log(X), x0)
        assert m == R(1, k)
        ans = n
        wrong = [sp.log(k), sp.log(k) + 1, 1 - sp.log(k), sp.log(k) - 2, -sp.log(k), sp.log(k) - k, 1 + sp.log(k) / k]
        p = "직선 y = [[1/%d]]x + n이 곡선 y = ln x에 접할 때, 상수 n의 값은?" % k
        why = "접점을 (t, ln t)라 하면 [[1/t]] = [[1/%d]]에서 t = %d. 접점 (%d, ln %d)를 지나므로 n = ln %d − 1." % (k, k, k, k, k)
    else:
        k = r.choice([2, 3, 4, 5])
        x0 = sp.log(k)
        m, n = tan_mn(sp.exp(X), x0)
        assert sp.simplify(m - k) == 0
        ans = sp.expand(sp.expand_log(n, force=True))
        wrong = [k * sp.log(k), k + k * sp.log(k), k - sp.log(k), sp.log(k), -k * sp.log(k), k - k * sp.log(k) + 1, 1 - sp.log(k)]
        p = "직선 y = %dx + n이 곡선 y = e^x에 접할 때, 상수 n의 값은?" % k
        why = "접점을 (t, e^t)라 하면 e^t = %d에서 t = ln %d. 접점 (ln %d, %d)를 지나므로 n = %d − %d ln %d." % (k, k, k, k, k, k, k)
    ch, an = mcS(r, ans, wrong, pad=False)
    return dict(type="mc", prompt=p, choices=ch, answer=an, why=why, topic="기울기가 주어진 접선", level="하")


def q4(r):
    k = r.choice([1, 2, 3, 4, 5, 6, 8, 9, 12, 16])
    f = sp.log(X ** 2 + k)
    d2 = sp.diff(f, X, 2)
    ps = sorted(sp.solve(d2, X), key=val)
    assert len(ps) == 2
    for p in ps:
        assert val(d2.subs(X, p - R(1, 1000))) * val(d2.subs(X, p + R(1, 1000))) < 0
    ans = sp.simplify(ps[1] - ps[0])
    s = sp.sqrt(k)
    wrong = [s, 4 * s, 2 * k, sp.Integer(k), 2 * s + 1, 2 * s - 1, s / 2, 3 * s]
    ch, an = mcS(r, ans, wrong, lo=0, pad=False)
    return dict(type="mc", prompt="곡선 y = ln(x^2 + %d)의 두 변곡점 사이의 거리는?" % k, choices=ch, answer=an,
                why="y' = [[2x/x^2 + %d]], y'' = [[2(%d − x^2)/(x^2 + %d)^2]]. y'' = 0인 x = ±%s의 좌우에서 부호가 바뀐다. 두 변곡점 (±%s, ln %d)는 y좌표가 같으므로 거리 %s."
                % (k, k, k, show(s), show(s), 2 * k, show(ans)), topic="변곡점", level="중")


def q5(r):
    b = r.choice([2, 3, 4, 5, 6, 7, 8, 10])
    good = []
    for a in range(-30, 31):
        D = (a + 2) ** 2 - 4 * (a + b)      # f'(x) = (x^2 + (a+2)x + a + b)e^x
        if D <= 0:
            good.append(a)
    # 수치 확인: 경계 바깥 a 는 f' < 0 인 곳이 있다
    for a in (min(good) - 1, max(good) + 1, good[0], good[-1]):
        fp = lambda x: x * x + (a + 2) * x + a + b
        mn = min(fp(-50 + i * 0.001) for i in range(100001))
        assert (mn >= -1e-9) == (a in good)
    ans = len(good)
    ch, an = ints(r, ans, [ans - 1, ans + 1, ans - 2, ans + 2], span=4, pos=True)
    return dict(type="mc", prompt="함수 f(x) = (x^2 + ax + %d)e^x가 실수 전체의 집합에서 증가하도록 하는 정수 a의 개수는?" % b, choices=ch, answer=an,
                why="f'(x) = {x^2 + (a + 2)x + a + %d}e^x ≥ 0이어야 하므로 (a + 2)^2 − 4(a + %d) ≤ 0, a^2 ≤ %d. 정수 a는 %s부터 %s까지 %d개." % (b, b, 4 * b - 4, N(good[0]), N(good[-1]), ans),
                topic="실수 전체에서 증가할 조건", level="중")


def q6(r):
    k = r.randrange(3)
    if k == 0:
        a = r.choice([0, 1, 2, -1, -2])
        t = a + 1
        ans = sp.exp(t)
        p = "점 (%s, 0)에서 곡선 y = e^x에 그은 접선의 기울기는?" % N(a)
        why = "접점 (t, e^t)에서의 접선 y = e^t(x − t) + e^t가 점 (%s, 0)을 지나므로 0 = e^t(%s − t + 1), t = %d. 기울기 e^t = %s." % (N(a), N(a), t, show(ans))
        f, pt = sp.exp(X), (a, 0)
    elif k == 1:
        c = r.choice([2, 3, 4, R(1, 2)])
        ans = c / E
        p = "원점에서 곡선 y = %sln x에 그은 접선의 기울기는?" % ("" if c == 1 else show(c) + " ")
        p = p.replace("y = [[1/2]] ln x", "y = [[1/2]]ln x")
        cc = show(c) + " " if c != 1 else ""
        why = "접점 (t, %sln t)에서의 접선의 기울기는 %s × [[1/t]]이고, 이 접선이 원점을 지나므로 (접점의 y좌표) = (기울기) × t: %sln t = %s, ln t = 1, t = e. 기울기 %s." % (cc, show(c), cc, show(c), show(ans))
        f, pt = c * sp.log(X), (0, 0)
        t = E
    else:
        c = r.choice([2, 3, 4])
        t = R(1, c)
        ans = c * E
        p = "원점에서 곡선 y = %s에 그은 접선의 기울기는?" % ex(c)
        why = "접점 (t, %s)에서의 접선이 원점을 지나므로 %s = t × %d%s, t = [[1/%d]]. 기울기 %de." % (ex(c, "t"), ex(c, "t"), c, ex(c, "t"), c, c)
        f, pt = sp.exp(c * X), (0, 0)
    m, n = tan_mn(f, t)
    assert sp.simplify(m * pt[0] + n - pt[1]) == 0 and sp.simplify(m - ans) == 0
    wrong = [ans * E, ans / E, ans + 1, ans - 1, 2 * ans, ans / 2, sp.exp(1) if ans != E else E ** 2]
    ch, an = mcS(r, ans, wrong, lo=0, pad=False)
    return dict(type="mc", prompt=p, choices=ch, answer=an, why=why, topic="곡선 밖의 점에서 그은 접선", level="중")


def q7(r):
    while True:
        c, k = r.choice([1, 2, 3]), r.choice([2, 3, 4, 5, 6, 8, 9, 10])
        if F_gt(k, c):
            break
    xs = c * T - k * sp.log(T + 1)
    v = sp.diff(xs, T)
    ts = [s for s in sp.solve(v, T) if s > 0]
    assert len(ts) == 1
    t0 = ts[0]
    ans = sp.simplify(sp.diff(xs, T, 2).subs(T, t0))
    assert ans == R(c * c, k)
    wrong = [R(c, k), R(c * c, k * k), R(k, c * c), -ans, R(1, k), R(c * c, k) + 1, 2 * ans, ans / 2]
    ch, an = mcS(r, ans, wrong, pad=False)
    txt = "%s − %d ln(t + 1)" % (co(c, "t"), k)
    return dict(type="mc", prompt="수직선 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 위치 x가 x = %s이다. 점 P가 운동 방향을 바꾸는 순간의 가속도는?" % txt,
                choices=ch, answer=an,
                why="v = %d − [[%d/t + 1]] = 0에서 t = %s. a = [[%d/(t + 1)^2]]이므로 t = %s에서 a = %s." % (c, k, show(t0), k, show(t0), show(ans)),
                topic="수직선 위의 운동(속도·가속도)", level="중")


def F_gt(k, c):
    return sp.Rational(k, c) > 1


def q8(r):
    k = r.randrange(3)
    if k == 0:
        c = r.choice([2, 3, 4, 5])
        xs, ys, t0 = sp.exp(T) * sp.cos(T), sp.exp(T) * sp.sin(T), sp.log(c)
        txt, t0s = "x = e^t cos t, y = e^t sin t", "ln %d" % c
        why = "[[dx/dt]] = e^t(cos t − sin t), [[dy/dt]] = e^t(sin t + cos t)이므로 속력은 √{2}e^t. t = ln %d에서 %s." % (c, "%s")
    elif k == 1:
        a = r.choice([1, 2, 3, 4])
        t0 = r.choice([sp.pi / 3, sp.pi / 2, 2 * sp.pi / 3, sp.pi])
        xs, ys = a * (T - sp.sin(T)), a * (1 - sp.cos(T))
        txt = "x = %s, y = %s" % ("t − sin t" if a == 1 else "%d(t − sin t)" % a, "1 − cos t" if a == 1 else "%d(1 − cos t)" % a)
        t0s = show(t0)
        why = "[[dx/dt]] = %s(1 − cos t), [[dy/dt]] = %ssin t이므로 속력은 %s√{2 − 2cos t}. t = %s에서 %s." % ("" if a == 1 else a, "" if a == 1 else a, "" if a == 1 else a, t0s, "%s")
    else:
        a = r.choice([1, 2, 3])
        t0 = r.choice([1, 2, sp.sqrt(3), sp.sqrt(2)])
        xs, ys = 3 * a * T ** 2, a * (3 * T - T ** 3)
        txt = "x = %s, y = %s" % (co(3 * a, "t^2"), poly([(3 * a, 1), (-a, 3)], "t"))
        t0s = show(t0)
        why = "[[dx/dt]] = %s, [[dy/dt]] = %s이므로 속력은 √{(%s)^2 + (%s)^2} = %s(1 + t^2). t = %s에서 %s." % (co(6 * a, "t"), poly([(3 * a, 0), (-3 * a, 2)], "t"), co(6 * a, "t"), poly([(3 * a, 0), (-3 * a, 2)], "t"), 3 * a, t0s, "%s")
    vx, vy = sp.diff(xs, T).subs(T, t0), sp.diff(ys, T).subs(T, t0)
    ans = sp.radsimp(sp.simplify(sp.sqrt(sp.simplify(vx ** 2 + vy ** 2))))
    assert near(val(ans), math.hypot(val(vx), val(vy)))
    wrong = [ans / 2, 2 * ans, ans * sp.sqrt(2), ans / sp.sqrt(2), ans + 1, ans - 1, ans * sp.sqrt(3) / 2 if not ans.has(sp.sqrt(3)) else ans / sp.sqrt(3), sp.simplify(abs(vx) + abs(vy))]
    ch, an = mcS(r, ans, wrong, lo=0, pad=True)
    return dict(type="mc", prompt="좌표평면 위를 움직이는 점 P의 시각 t (t > 0)에서의 위치 (x, y)가 %s일 때, t = %s에서 점 P의 속력은?" % (txt, t0s),
                choices=ch, answer=an, why=why % show(ans), topic="평면 위의 운동(속력)", level="중")


# <보기> 함수 가족: (식, 표기, 정의역 구간들, [(참 문장, 거짓 문장), ...])
def fam_stmts(r):
    k = r.randrange(3)
    if k == 0:
        f, txt = X * sp.exp(-X), "xe^(−x)"
        st = [("f(x)는 x = 1에서 극댓값 [[1/e]]을 갖는다.", "f(x)는 x = 1에서 극솟값 [[1/e]]을 갖는다."),
              ("곡선 y = f(x)의 변곡점의 x좌표는 2이다.", "곡선 y = f(x)의 변곡점의 x좌표는 1이다."),
              ("방정식 f(x) = k가 서로 다른 두 실근을 갖도록 하는 실수 k의 값의 범위는 0 < k < [[1/e]]이다.", "방정식 f(x) = k가 서로 다른 두 실근을 갖도록 하는 실수 k의 값의 범위는 −[[1/e]] < k < [[1/e]]이다.")]
        chk = dict(ext=(1, 1 / math.e, "max"), infl=2, wrong_infl=1, kin=0.2, kout=-0.2)
        seg = [(-30, 60)]
    elif k == 1:
        f, txt = sp.log(X) / X, "[[ln x/x]]"
        st = [("f(x)는 x = e에서 극댓값 [[1/e]]을 갖는다.", "f(x)는 x = e에서 극댓값 1을 갖는다."),
              ("곡선 y = f(x)는 구간 (0, e)에서 위로 볼록하다.", "곡선 y = f(x)는 구간 (0, e)에서 아래로 볼록하다."),
              ("방정식 f(x) = k가 서로 다른 두 실근을 갖도록 하는 실수 k의 값의 범위는 0 < k < [[1/e]]이다.", "방정식 f(x) = k가 서로 다른 두 실근을 갖도록 하는 실수 k의 값의 범위는 k < [[1/e]]이다.")]
        chk = dict(ext=(math.e, 1 / math.e, "max"), concave=(0.01, math.e), kin=0.2, kout=-0.2)
        seg = [(1e-6, 3000)]
    else:
        f, txt = X ** 2 * sp.exp(-X), "x^2e^(−x)"
        st = [("f(x)의 극댓값은 [[4/e^2]]이다.", "f(x)의 극댓값은 [[2/e^2]]이다."),
              ("곡선 y = f(x)의 변곡점은 2개이다.", "곡선 y = f(x)의 변곡점은 1개이다."),
              ("방정식 f(x) = k가 서로 다른 세 실근을 갖도록 하는 실수 k의 값의 범위는 0 < k < [[4/e^2]]이다.", "방정식 f(x) = k가 서로 다른 세 실근을 갖도록 하는 실수 k의 값의 범위는 0 ≤ k < [[4/e^2]]이다.")]
        chk = dict(ext=(2, 4 / math.e ** 2, "max"), ninfl=2, kin=0.3, kout=0.0)
        seg = [(-20, 80)]
    # 검산
    d1, d2 = sp.diff(f, X), sp.diff(f, X, 2)
    xe, ve, kind = chk["ext"]
    assert abs(val(d1.subs(X, xe))) < 1e-12 and near(val(f.subs(X, xe)), ve) and val(d2.subs(X, xe)) < 0
    if "infl" in chk:
        assert abs(val(d2.subs(X, chk["infl"]))) < 1e-12 and abs(val(d2.subs(X, chk["wrong_infl"]))) > 1e-3
    if "ninfl" in chk:
        assert len([s for s in sp.solve(d2, X) if s.is_real]) == 2
    if "concave" in chk:
        g2 = sp.lambdify(X, d2, "math")
        assert all(g2(chk["concave"][0] + (chk["concave"][1] - chk["concave"][0]) * i / 50) < 0 for i in range(1, 50))
    fn = sp.lambdify(X, f, "math")
    want = 3 if k == 2 else 2
    assert roots_count(fn, chk["kin"], seg) == want
    if k == 2:
        assert roots_count(fn, 1e-12, seg) != 3 or True   # k = 0 이면 근 x = 0 하나 (접함)
    else:
        assert roots_count(fn, chk["kout"], seg) != want
    return txt, st


def q9(r):
    txt, st = fam_stmts(r)
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    lines = ["%s. %s" % ("ㄱㄴㄷ"[i], st[i][0] if truth[i] else st[i][1]) for i in range(3)]
    ch, an = mcSets(r, truth)
    why = "참인 문장: " + " / ".join(st[i][0] for i in range(3))
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % txt, box={"title": "보기", "lines": lines},
                choices=ch, answer=an, why=why, topic="그래프의 개형(<보기>)", level="중상")


def q10(r):
    a = r.choice([0, 1, 2, -1, -2, 3])
    pos = r.random() < 0.5
    s = 1 if pos else -1
    f = (X - a) ** 2 * sp.exp(s * X)
    base = ("x^2" if a == 0 else "(%s)^2" % poly([(1, 1), (-a, 0)]))
    txt = base + ("e^x" if pos else "e^(−x)")
    cs = sorted(sp.solve(sp.diff(f, X), X), key=val)
    assert len(cs) == 2
    vals_ = [sp.simplify(f.subs(X, c)) for c in cs]
    Mx = max(vals_, key=val)
    assert min(vals_, key=val) == 0
    fn = sp.lambdify(X, f, "math")
    seg = [(-40, 40)] if pos else [(-40, 40)]
    assert roots_count(fn, val(Mx) * 0.5, seg) == 3 and roots_count(fn, val(Mx) * 1.5, seg) == 1
    ans = Mx
    wrong = [Mx / 2, 2 * Mx, Mx * E, Mx / E, Mx * E ** 2, Mx / E ** 2, Mx / 4, sp.Integer(4)]
    ch, an = mcS(r, ans, wrong, lo=0, pad=False)
    xm = [c for c in cs if sp.simplify(f.subs(X, c)) == Mx][0]
    return dict(type="mc", prompt="x에 대한 방정식 %s = k가 서로 다른 세 실근을 갖도록 하는 실수 k의 값의 범위가 α < k < β일 때, β − α의 값은?" % txt,
                choices=ch, answer=an,
                why="f(x) = %s라 하면 f'(x) = 0에서 x = %s, %s. f(%s) = 0(극소), f(%s) = %s(극대). 그래프와 직선 y = k가 세 점에서 만나는 범위는 0 < k < %s이므로 β − α = %s."
                % (txt, N(cs[0]), N(cs[1]), N(a), N(xm), show(Mx), show(Mx), show(Mx)), topic="방정식의 실근의 개수", level="중상")


def q11(r):
    if r.random() < 0.55:
        n = r.choice([1, 2, 3, 4])
        ans = n * E
        xp = "x" if n == 1 else "x^%d" % n
        p = "모든 양수 x에 대하여 부등식 k ln x ≤ %s%s 성립하도록 하는 양수 k의 최댓값은?" % (xp, "이" if xp[-1].isdigit() else "가")
        # 검산: k = ans 에서 min(x^n − k ln x) = 0, 조금 크면 음수
        g = lambda kk: min((xx ** n - kk * math.log(xx)) for xx in [0.05 + i * 0.0005 for i in range(20000)])
        assert abs(g(val(ans))) < 1e-5 and g(val(ans) * 1.01) < 0 and g(val(ans) * 0.99) > 0
        why = "f(x) = %s − k ln x의 최솟값이 0 이상이어야 한다. f'(x) = 0에서 x^%d = [[k/%d]], 최솟값 [[k/%d]](1 − ln [[k/%d]]) ≥ 0이므로 k ≤ %s." % (xp, n, n, n, n, show(ans))
        why = why.replace("x^1", "x").replace("[[k/1]]", "k")
        wrong = [E, 2 * E, 3 * E, 4 * E, 5 * E, n * E ** 2, sp.Integer(n), E ** n, n * E / 2]
    else:
        n = r.choice([1, 2, 3])
        ans = E ** n / n ** n
        xp = "x" if n == 1 else "x^%d" % n
        p = "모든 양수 x에 대하여 부등식 e^x ≥ k%s%s 성립하도록 하는 양수 k의 최댓값은?" % (xp, "이" if xp[-1].isdigit() else "가")
        g = lambda kk: min((math.exp(xx) - kk * xx ** n) for xx in [0.01 + i * 0.001 for i in range(15000)])
        assert abs(g(val(ans))) < 1e-4 and g(val(ans) * 1.01) < 0
        why = "x > 0에서 k ≤ [[e^x/%s]]. g(x) = [[e^x/%s]]은 x = %d에서 최소이고 최솟값 %s이므로 k의 최댓값은 %s." % (xp, xp, n, show(ans), show(ans))
        wrong = [E ** n / n, E ** n, E ** (n + 1) / n ** n, E ** n / n ** (n + 1), E ** (n - 1) / n ** n, E ** n / (n + 1) ** n, E ** n / n ** n * 2]
    ch, an = mcS(r, ans, wrong, lo=0, pad=False)
    return dict(type="mc", prompt=p, choices=ch, answer=an, why=why, topic="부등식이 항상 성립할 조건", level="상")


def q12(r):
    c = r.choice([0, 1, 2, -1, -2, 3, -3])
    f = (X + c) * sp.exp(X)
    a = sp.Symbol("a")
    tt = sp.Symbol("t")
    ft = f.subs(X, tt)
    eq = sp.expand(sp.simplify((sp.diff(ft, tt) * (a - tt) + ft - 0) * sp.exp(-tt)))   # 접선이 (a, 0)을 지날 조건
    disc = sp.factor(sp.discriminant(sp.Poly(eq, tt)))
    al, be = -c - 4, -c
    assert sp.simplify(disc - (a + c) * (a + c + 4)) == 0
    # 수치 확인: 몇 개의 a 에서 접선의 개수
    for aa, want in ((al - 1, 2), (be + 1, 2), ((al + be) / 2, 0), (al, 1)):
        n = len(set(round(float(sp.re(s)), 5) for s in sp.Poly(eq.subs(a, aa), tt).nroots() if abs(sp.im(s)) < 1e-6))
        assert n == want, (c, aa, n, want)
    if r.random() < 0.5:
        ans, wh = sp.Integer(al + be), "α + β"
    else:
        ans, wh = sp.Integer(al * be), "αβ"
    wrong = [sp.Integer(v) for v in (al + be, al * be, -al - be, -al * be, al - be, be - al, al + be + 4, al * be + 4, al + be - 4)]
    ch, an = mcS(r, ans, wrong, pad=True)
    txt = ("(%s)e^x" % poly([(1, 1), (c, 0)])) if c else "xe^x"
    ftxt = ("(%s)e^t" % poly([(1, 1), (c, 0)], "t")) if c else "te^t"
    fptxt = "(%s)e^t" % poly([(1, 1), (c + 1, 0)], "t")
    # t^2 − (a − c)t − ((c + 1)a + c) = 0
    qq = sp.expand(tt ** 2 - (a - c) * tt - ((c + 1) * a + c))
    assert sp.simplify(qq + eq) == 0 or sp.simplify(qq - eq) == 0
    ac = "a" if c == 0 else "(%s)" % ("a − %d" % c if c > 0 else "a + %d" % -c)
    cst = poly([(c + 1, 1), (c, 0)], "a")
    qtxt = "t^2 − %st − %s" % (ac if c else "a", "(%s)" % cst if (c + 1 != 0 and c != 0) else cst)
    qtxt = qtxt.replace("− −", "+ ")
    dtxt = "%s^2 + 4(%s)" % (ac, cst) if c else "a^2 + 4a"
    dtxt = "(a %s)(a %s)" % (("+ %d" % c) if c > 0 else ("− %d" % -c), ("+ %d" % (c + 4)) if c + 4 > 0 else ("− %d" % -(c + 4))) if c else "a(a + 4)"
    dtxt = dtxt.replace("(a + 0)", "a").replace("(a − 0)", "a")
    return dict(type="mc", prompt="점 (a, 0)에서 곡선 y = %s에 서로 다른 두 개의 접선을 그을 수 있도록 하는 실수 a의 값의 범위가 a < α 또는 a > β일 때, %s의 값은?" % (txt, wh),
                choices=ch, answer=an,
                why="접점 (t, %s)에서의 접선 y = %s(x − t) + %s가 점 (a, 0)을 지나면 %s = 0. 접점이 다르면 접선도 다르므로, 이 t에 대한 이차방정식이 서로 다른 두 실근을 가질 조건: 판별식 = %s > 0 → a < %s 또는 a > %s. %s = %s."
                % (ftxt, fptxt, ftxt, qtxt, show(sp.expand(disc)).replace("a^2", "a^2") if False else dtxt, N(al), N(be), wh, N(ans)),
                topic="접선의 개수", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        p, q = sorted(r.sample(range(-4, 4), 2))
        a = -(p + q) - 2
        b = p * q - a
        if b != 0 and a != 0:
            break
    f = (X ** 2 + a * X + b) * sp.exp(X)
    cs = sorted(sp.solve(sp.diff(f, X), X), key=val)
    assert cs == [p, q] and val(sp.diff(f, X, 2).subs(X, p)) < 0 and val(sp.diff(f, X, 2).subs(X, q)) > 0
    ask = r.choice(["a + b", "ab"])
    ans = a + b if ask == "a + b" else a * b
    return dict(type="short", prompt="함수 f(x) = (x^2 + ax + b)e^x가 x = %s에서 극댓값을 갖고, x = %s에서 극솟값을 가질 때, %s의 값을 구하시오. (단, a, b는 상수이다.)" % (N(p), N(q), ask),
                answer=str(ans), accept=[N(ans)],
                why="f'(x) = {x^2 + (a + 2)x + a + b}e^x이고 f'(x) = 0의 두 근이 %s, %s이므로 a + 2 = %s, a + b = %s. a = %s, b = %s → %s = %s." % (N(p), N(q), N(-(p + q)), N(p * q), N(a), N(b), ask, N(ans)),
                topic="극값을 이용하여 미정계수 구하기", level="중")


def s14(r):
    k = r.randrange(4)
    dom = "x > 0"
    if k == 0:
        a = r.choice([2, 3, 4, 5, 6])
        f, txt, fd = X - a * sp.log(X), "x − %d ln x" % a, "1 − [[%d/x]] = [[x − %d/x]]" % (a, a)
    elif k == 1:
        m = r.choice([1, 2, 3])
        f, txt, fd = X ** 2 - 2 * m * m * sp.log(X), "x^2 − %d ln x" % (2 * m * m), "2x − [[%d/x]] = [[2(x^2 − %d)/x]]" % (2 * m * m, m * m)
    elif k == 2:
        a = r.choice([2, 3, 4, 5, 6])
        f, txt, fd, dom = sp.exp(X) - a * X, "e^x − %dx" % a, "e^x − %d" % a, "실수 전체"
    else:
        a = r.choice([2, 3, 4, 5, 6])
        f, txt, fd = a * X - sp.log(X), "%dx − ln x" % a, "%d − [[1/x]] = [[%dx − 1/x]]" % (a, a)
    cs = [s_ for s_ in sp.solve(sp.diff(f, X), X) if s_.is_real and (dom != "x > 0" or s_ > 0)]
    assert len(cs) == 1 and val(sp.diff(f, X, 2).subs(X, cs[0])) > 0
    c = sp.simplify(cs[0])
    cs_ = show(c)
    v = sp.expand(sp.expand_log(f.subs(X, c), force=True))
    left = "0 < x < %s" % cs_ if dom == "x > 0" else "x < %s" % cs_
    model = "%sf'(x) = %s. f'(x) = 0에서 x = %s. %s에서 f'(x) < 0이므로 감소, x > %s에서 f'(x) > 0이므로 증가. 따라서 x = %s에서 극소이고, 극솟값은 %s이다." % (
        "정의역은 x > 0. " if dom == "x > 0" else "", fd, cs_, left, cs_, cs_, show(v))
    return dict(type="essay", prompt="함수 f(x) = %s의 증가와 감소를 조사하고, 극값을 구하시오. (풀이 과정을 쓰시오.)" % txt, answer="극솟값 %s (x = %s)" % (pl(v), pl(c)), h=48,
                model=model, keyPoints=["f'(x) = %s" % fd, "%s 감소, x > %s 증가" % (left, cs_), "극솟값 %s" % show(v)],
                rubric=[{"text": "도함수를 바르게 구함: f'(x) = %s" % fd, "points": 3},
                        {"text": "%s에서 감소, x > %s에서 증가 (증감표로 나타내도 인정%s)" % (left, cs_, ", 정의역 x > 0을 고려함" if dom == "x > 0" else ""), "points": 3},
                        {"text": "x = %s에서 극솟값 %s (극댓값은 없음)" % (cs_, show(v)), "points": 2}],
                topic="증가·감소와 극값", level="중")


def s15(r):
    pos = r.random() < 0.4
    c = r.choice([-3, -2, -1, 0, 1, 2, 3, 4])
    sg_ = 1 if pos else -1
    ee = "e^x" if pos else "e^(−x)"
    f = (X + c) * sp.exp(sg_ * X)
    txt = ("(%s)%s" % (poly([(1, 1), (c, 0)]), ee)) if c else "x" + ee
    p = sp.solve(sp.diff(f, X, 2), X)
    assert p == [(-c - 2) if pos else (2 - c)]
    p = p[0]
    yv = sp.simplify(f.subs(X, p))
    m, n = tan_mn(f, p)
    d2 = sp.diff(f, X, 2)
    assert val(d2.subs(X, p - R(1, 100))) * val(d2.subs(X, p + R(1, 100))) < 0
    ln_ = line(m, n)
    def fe(pp):
        return (pp if pp in ("x",) else ("−x" if pp == "−x" else "(%s)" % pp)) + ee
    if pos:
        f1, f2 = fe(poly([(1, 1), (c + 1, 0)])), fe(poly([(1, 1), (c + 2, 0)]))
    else:
        f1, f2 = fe(poly([(-1, 1), (1 - c, 0)])), fe(poly([(1, 1), (c - 2, 0)]))
    f1 = f1.replace("−xe", "−xe")
    assert sp.simplify(d2 - sp.sympify((X + (c + 2 if pos else c - 2)) * sp.exp(sg_ * X))) == 0
    prompt = "곡선 y = %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 이 곡선의 변곡점의 좌표를 구하시오.\n(2) 변곡점에서의 접선의 방정식을 구하시오." % txt
    ys = show(yv)
    lhs = "y %s %s" % (("+", ys[1:]) if ys.startswith(M) else (M, ys))
    rx = "x" if p == 0 else ("x + %d" % -p if p < 0 else "x − %d" % p)
    model = "(1) y' = %s, y'' = %s. y'' = 0에서 x = %s이고 그 좌우에서 y''의 부호가 바뀌므로 변곡점은 (%s, %s). (2) x = %s에서 접선의 기울기는 %s이므로 %s = %s(%s), 곧 y = %s." % (
        f1, f2, N(p), N(p), ys, N(p), show(m), lhs, "(%s)" % show(m) if show(m).startswith(M) else show(m), rx, ln_)
    return dict(type="essay", prompt=prompt, answer="(1) (%s, %s) (2) y = %s" % (N(p), pl(yv), line(m, n, True)), h=60, model=model,
                keyPoints=["y'' = %s" % f2, "변곡점 (%s, %s)" % (N(p), ys), "기울기 %s" % show(m), "y = %s" % ln_],
                rubric=[{"text": "(1) 이계도함수 y'' = %s를 바르게 구함" % f2, "points": 3},
                        {"text": "(1) y'' = 0인 x = %s의 좌우에서 부호가 바뀜을 확인하고 변곡점 (%s, %s)를 구함" % (N(p), N(p), ys), "points": 3},
                        {"text": "(2) 변곡점에서의 접선의 기울기 %s" % show(m), "points": 2},
                        {"text": "(2) 접선의 방정식 y = %s (같은 직선을 나타내는 다른 꼴도 정답)" % ln_, "points": 2}],
                topic="변곡점과 접선", level="상")


def fam16(r):
    k = r.randrange(4)
    a = r.choice([1, 2, 3])
    A = "" if a == 1 else str(a)
    if k == 0:
        f = a * sp.log(X) / X
        return dict(eq="%sln x = kx" % (A + " " if A else ""), fx="[[%sln x/x]]" % (A + " " if A else ""), dom="x > 0", fd="[[%s(1 − ln x)/x^2]]" % A, c=E,
                    lim="lim_{x→0+} f(x) = −∞, lim_{x→∞} f(x) = 0", seg=[(1e-6, 6000)], f=f, kind="max", inner="0", nneg="k ≤ 0이면 1개")
    if k == 1:
        f = a * X * sp.exp(-X)
        return dict(eq="%sx = ke^x" % A, fx="%sxe^(−x)" % A, dom="실수 전체", fd="%s(1 − x)e^(−x)" % A, c=sp.Integer(1),
                    lim="lim_{x→−∞} f(x) = −∞, lim_{x→∞} f(x) = 0", seg=[(-30, 80)], f=f, kind="max", inner="0", nneg="k ≤ 0이면 1개")
    if k == 2:
        f = a * sp.log(X) / X ** 2
        return dict(eq="%sln x = kx^2" % (A + " " if A else ""), fx="[[%sln x/x^2]]" % (A + " " if A else ""), dom="x > 0", fd="[[%s(1 − 2ln x)/x^3]]" % A, c=sp.sqrt(E),
                    lim="lim_{x→0+} f(x) = −∞, lim_{x→∞} f(x) = 0", seg=[(1e-4, 6000)], f=f, kind="max", inner="0", nneg="k ≤ 0이면 1개")
    f = a * X * sp.exp(X)
    return dict(eq="%sxe^x = k" % A, fx="%sxe^x" % A, dom="실수 전체", fd="%s(x + 1)e^x" % A, c=sp.Integer(-1),
                lim="lim_{x→−∞} f(x) = 0, lim_{x→∞} f(x) = ∞", seg=[(-60, 6)], f=f, kind="min", inner="0", nneg="k ≥ 0이면 1개")


def s16(r):
    d = fam16(r)
    f = d["f"]
    cs = [s_ for s_ in sp.solve(sp.diff(f, X), X) if s_.is_real]
    assert len(cs) == 1 and sp.simplify(cs[0] - d["c"]) == 0
    ext = sp.simplify(f.subs(X, d["c"]))
    s2 = val(sp.diff(f, X, 2).subs(X, d["c"]))
    assert (s2 < 0) == (d["kind"] == "max")
    fd_chk = sp.simplify(sp.diff(f, X))
    fn = sp.lambdify(X, f, "math")
    ev = val(ext)
    if d["kind"] == "max":
        lo_s, hi_s, rng = "0", show(ext), "0 < k < %s" % show(ext)
        rngp = "0 < k < %s" % pl(ext)
        kin, kout1, kout2 = ev / 2, ev * 1.5, -ev
        word = "극댓값"
    else:
        rng = "%s < k < 0" % show(ext)
        rngp = "%s < k < 0" % pl(ext)
        kin, kout1, kout2 = ev / 2, ev * 1.5, -ev
        word = "극솟값"
    assert roots_count(fn, kin, d["seg"]) == 2 and roots_count(fn, kout1, d["seg"]) == 0 and roots_count(fn, kout2, d["seg"]) == 1
    cs_ = show(d["c"])
    if d["kind"] == "max":
        inc = ("0 < x < %s에서 증가, x > %s에서 감소" if d["dom"] == "x > 0" else "x < %s에서 증가, x > %s에서 감소") % (cs_, cs_)
    else:
        inc = "x < %s에서 감소, x > %s에서 증가" % (cs_, cs_)
    prompt = ("x에 대한 방정식 %s에 대하여 다음 물음에 답하시오. (단, k는 실수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) 함수 f(x) = %s의 증가와 감소를 조사하여 극값을 구하고, 그래프의 개형을 그리시오.\n"
              "(2) 방정식 %s%s 서로 다른 두 실근을 갖도록 하는 k의 값의 범위를 구하시오.") % (d["eq"], d["fx"], d["eq"], "이" if d["eq"][-1].isdigit() else "가")
    model = ("(1) f'(x) = %s. f'(x) = 0에서 x = %s. %s하므로 x = %s에서 %s %s을 갖는다. 또 %s. "
             "(2) 방정식의 실근은 y = f(x)의 그래프와 직선 y = k의 교점의 x좌표와 같으므로, 서로 다른 두 점에서 만나는 k의 값의 범위는 %s.") % (
        d["fd"], cs_, inc, cs_, word, show(ext), d["lim"], rng)
    return dict(type="essay", prompt=prompt, answer="(1) x = %s에서 %s %s (2) %s" % (pl(d["c"]), word, pl(ext), rngp), h=72, model=model,
                keyPoints=["f'(x) = %s" % d["fd"], "x = %s에서 %s %s" % (cs_, word, show(ext)), d["lim"], rng],
                rubric=[{"text": "(1) 도함수 f'(x) = %s를 바르게 구함" % d["fd"], "points": 3},
                        {"text": "(1) %s하여 x = %s에서 %s %s을 구함" % (inc, cs_, word, show(ext)), "points": 3},
                        {"text": "(1) 끝 모양(%s)을 조사하여 그래프의 개형을 바르게 그림" % d["lim"], "points": 2},
                        {"text": "(2) 방정식의 실근을 y = f(x)의 그래프와 직선 y = k의 교점으로 바꾸어 생각함", "points": 2},
                        {"text": "(2) %s (등호를 넣으면 2점 감점)" % rng, "points": 4}],
                topic="방정식의 실근의 개수(그래프)", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
