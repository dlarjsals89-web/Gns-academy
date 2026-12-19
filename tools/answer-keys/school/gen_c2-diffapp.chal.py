#!/usr/bin/env python3
"""미적2-04 「도함수의 활용」(c2-diffapp) ④ 도전·킬러 20회 (2층 문제 담당, 2026-12-20).
1~4번 5지선다, 5~10번 단답형(0~999 자연수). 수능 미적분 준킬러·킬러형:
닫힌구간에서 삼각함수가 섞인 함수의 최대·최소, 접선이 만드는 삼각형 넓이의 최대, 실근의 개수 함수의 불연속, 평면 운동,
곡선 밖의 점에서 그은 접선의 개수, 부등식이 항상 성립할 조건(자연수), 극값을 가질 조건, 속력의 최솟값, e^x = kx^n 실근의 개수, (가)(나) 조건 극값.
모든 정답은 sympy·전수 조사로 계산하고 수치로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import sympy as sp
from stage_common import run_chal
from c2app_lib import jo, X, T, E, R, PI, show, pl, val, near, N, co, poly, ex, mcS, ints, M

META = dict(unit="c2-diffapp", tag="기하미적2-07", title="도함수의 활용", grade="기하·미적분2")


def count_roots(fn, k, segs, steps=80000):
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


# 1. 닫힌구간에서 px + q·trig(x) 의 최댓값·최솟값
def q1(r):
    p, q, fn = r.choice([(1, 2, "cos"), (1, 2, "sin"), (sp.sqrt(3), 2, "cos"), (sp.sqrt(3), 2, "sin"), (sp.sqrt(2), 2, "cos"), (1, -2, "sin"), (1, -2, "cos")])
    L = r.choice([PI, 2 * PI])
    trig = sp.cos(X) if fn == "cos" else sp.sin(X)
    f = p * X + q * trig
    crit = sorted(sp.solveset(sp.diff(f, X), X, sp.Interval.open(0, L)), key=val)
    cands = [sp.Integer(0)] + list(crit) + [L]
    vals = [sp.nsimplify(sp.simplify(f.subs(X, c))) for c in cands]
    vals = [sp.simplify(f.subs(X, c)) for c in cands]
    Mx = max(vals, key=val); mn = min(vals, key=val)
    # 수치 확인
    g = sp.lambdify(X, f, "math")
    xs = [val(L) * i / 200000 for i in range(200001)]
    gv = [g(x) for x in xs]
    assert near(max(gv), val(Mx), 1e-6) and near(min(gv), val(mn), 1e-6)
    ask = r.choice(["M + m", "M − m"])
    ans = sp.simplify(Mx + mn if ask == "M + m" else Mx - mn)
    wrong = []
    for a in vals:
        for b in vals:
            if a is not b:
                wrong.append(sp.simplify(a + b) if ask == "M + m" else sp.simplify(a - b))
    wrong += [ans + 1, ans - 1, 2 * ans, sp.simplify(ans + sp.sqrt(3)), sp.simplify(ans - sp.sqrt(3)), sp.simplify(ans + PI / 3)]
    ch, an = mcS(r, ans, wrong, pad=False)
    ptxt = show(p) + "x" if p != 1 else "x"
    ftxt = "%s %s %scos x" % (ptxt, "+" if q > 0 else M, "" if abs(q) == 1 else abs(q)) if fn == "cos" else "%s %s %ssin x" % (ptxt, "+" if q > 0 else M, "" if abs(q) == 1 else abs(q))
    return dict(type="mc", prompt="닫힌구간 [0, %s]에서 함수 f(x) = %s의 최댓값을 M, 최솟값을 m이라 할 때, %s의 값은?" % (show(L), ftxt, ask),
                choices=ch, answer=an, topic="삼각함수가 섞인 함수의 최대·최소",
                why="f'(x) = 0인 x = %s와 양 끝 x = 0, %s에서의 함숫값 %s를 비교하면 M = %s, m = %s. %s = %s." % (
                    ", ".join(show(c) for c in crit), show(L), ", ".join(show(v) for v in vals), show(Mx), show(mn), ask, show(ans)))


# 2. 곡선 y = c e^(−x/k) 위의 점에서의 접선과 두 좌표축이 만드는 삼각형 넓이의 최댓값
def q2(r):
    c, k = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3, 4])
    t = sp.Symbol("t", positive=True)
    f = c * sp.exp(-X / k)
    m = sp.diff(f, X).subs(X, t)
    yb = sp.simplify(f.subs(X, t) - m * t)          # y절편
    xa = sp.simplify(t - f.subs(X, t) / m)          # x절편
    S = sp.simplify(xa * yb / 2)
    ts = sp.solve(sp.diff(S, t), t)
    assert ts == [k]
    ans = sp.simplify(S.subs(t, k))
    assert sp.simplify(ans - R(2 * k * c) / E) == 0
    g = sp.lambdify(t, S, "math")
    assert max(g(0.001 + i * 0.001) for i in range(40000)) <= val(ans) + 1e-9
    wrong = [ans / 2, 2 * ans, ans / E, ans * E, R(4 * k * c) / E ** 2, R(k * c, 2), sp.Integer(2 * k * c) / E ** 2, R(k * c) / E, R((k + 1) ** 2 * c, 2 * k) / E]
    ch, an = mcS(r, ans, wrong, lo=0, pad=False)
    ftxt = ("" if c == 1 else str(c)) + ("e^(−x)" if k == 1 else "e^(−[[x/%d]])" % k)
    et = "e^(−t)" if k == 1 else "e^(−[[t/%d]])" % k
    cc = "" if c == 1 else str(c)
    w2 = "P(t, %s%s)에서의 접선의 x절편은 t + %d, y절편은 %s(t + %d)%s이므로 S(t) = %s(t + %d)^2%s. S'(t) = 0에서 t = %d이고 이때 최대, 최댓값 %s." % (
        cc, et, k, show(R(c, k)) if R(c, k) != 1 else "", k, et, show(R(c, 2 * k)) if R(c, 2 * k) != 1 else "", k, et, k, show(ans))
    return dict(type="mc", prompt="곡선 y = %s (x ≥ 0) 위의 점 P에서의 접선이 x축, y축과 만나는 점을 각각 A, B라 하자. 삼각형 OAB의 넓이의 최댓값은? (단, O는 원점이고, 점 P의 x좌표는 양수이다.)" % ftxt,
                choices=ch, answer=an, topic="접선과 넓이의 최대",
                why=w2)


# 3. 실근의 개수 함수 g(t) — (x − a)^2 e^(±x) = t
def q3(r):
    a = r.choice([0, 1, 2, -1, -2])
    pos = r.random() < 0.5
    f = (X - a) ** 2 * sp.exp(X if pos else -X)
    cs = sorted(sp.solve(sp.diff(f, X), X), key=val)
    Mv = max((sp.simplify(f.subs(X, c)) for c in cs), key=val)
    fn = sp.lambdify(X, f, "math")
    seg = [(-60, 60)]
    g = lambda tt: count_roots(fn, tt, seg) + (1 if abs(tt) < 1e-15 else 0)   # t = 0 이면 x = a 하나(접함)
    assert g(val(Mv) / 2) == 3 and g(val(Mv) * 1.5) == 1 and g(-0.1) == 0
    # g(Mv) = 2 : 극대점에서 접하는 근 1개 + 반대쪽 1개
    assert count_roots(fn, val(Mv) * (1 - 1e-6), seg) == 3 and count_roots(fn, val(Mv) * (1 + 1e-6), seg) == 1
    ans = 3 + Mv          # g(α) + g(β) + β, α = 0 (g = 1), β = M (g = 2)
    wrong = [2 + Mv, 4 + Mv, 5 + Mv, 3 + 2 * Mv, 3 + Mv / 2, 3 + Mv * E, 3 + Mv / E, 1 + Mv, 6 + Mv]
    ch, an = mcS(r, ans, wrong, pad=False)
    txt = ("x^2" if a == 0 else "(%s)^2" % poly([(1, 1), (-a, 0)])) + ("e^x" if pos else "e^(−x)")
    return dict(type="mc", prompt="실수 t에 대하여 x에 대한 방정식 %s = t의 서로 다른 실근의 개수를 g(t)라 하자. 함수 g(t)가 불연속인 t의 값을 작은 것부터 차례로 α, β라 할 때, g(α) + g(β) + β의 값은?" % txt,
                choices=ch, answer=an, topic="실근의 개수 함수",
                why="f(x) = %s는 x = %s에서 극소 0, x = %s에서 극대 %s. g(t)는 t < 0에서 0, t = 0에서 1, 0 < t < %s에서 3, t = %s에서 2, t > %s에서 1. 불연속점 α = 0, β = %s. 1 + 2 + %s = %s." % (
                    txt, N(a), N([c for c in cs if c != a][0]), show(Mv), show(Mv), show(Mv), show(Mv), show(Mv), show(Mv), show(ans)))


# 4. 사이클로이드 위의 운동 — 속력이 주어진 값이 되는 처음 시각의 위치
def q4(r):
    a = r.choice([1, 2, 3, 4])
    s, t1 = r.choice([(1, PI / 3), (sp.sqrt(2), PI / 2), (sp.sqrt(3), 2 * PI / 3)])
    xs, ys = a * (T - sp.sin(T)), a * (1 - sp.cos(T))
    spd = sp.sqrt(sp.diff(xs, T) ** 2 + sp.diff(ys, T) ** 2)
    sols = sorted([u for u in sp.solveset(sp.Eq(sp.simplify(spd ** 2), (a * s) ** 2), T, sp.Interval.open(0, 2 * PI))], key=val)
    assert sp.simplify(sols[0] - t1) == 0
    X1, Y1 = sp.simplify(xs.subs(T, t1)), sp.simplify(ys.subs(T, t1))
    ans = sp.simplify(X1 + Y1)
    others = [sp.simplify((xs + ys).subs(T, u)) for u in (PI / 3, PI / 2, 2 * PI / 3, PI, PI / 6) if sp.simplify(u - t1) != 0]
    wrong = others + [sp.simplify(X1 - Y1), sp.simplify(Y1 - X1), sp.simplify(2 * X1 + Y1), ans + a, ans - a]
    ch, an = mcS(r, ans, wrong, pad=False)
    sx = "t − sin t" if a == 1 else "%d(t − sin t)" % a
    sy = "1 − cos t" if a == 1 else "%d(1 − cos t)" % a
    return dict(type="mc", prompt="좌표평면 위를 움직이는 점 P의 시각 t (t > 0)에서의 위치 (x, y)가 x = %s, y = %s이다. 점 P의 속력이 처음으로 %s%s 되는 순간 점 P의 위치를 (p, q)라 할 때, p + q의 값은?" % (sx, sy, show(a * s), jo(show(a * s), "이", "가")),
                choices=ch, answer=an, topic="평면 위의 운동",
                why="속력 = %s√{(1 − cos t)^2 + sin^2 t} = %s√{2 − 2cos t} = %s sin [[t/2]] (0 < t < 2π). %s sin [[t/2]] = %s에서 처음 t = %s. p = %s, q = %s, p + q = %s." % (
                    "" if a == 1 else a, "" if a == 1 else a, 2 * a, 2 * a, show(a * s), show(t1), show(X1), show(Y1), show(ans)))


# 5. 점 (a, 0)에서 곡선 y = (x + c)e^x 에 그을 수 있는 접선의 개수의 합
def q5(r):
    c = r.choice([0, 1, 2, -1, -2, 3, -3, 4, -4])
    L = r.choice([3, 4, 5, 6])
    a_, tt = sp.symbols("a t")
    ft = (tt + c) * sp.exp(tt)
    cond = sp.expand(sp.simplify((sp.diff(ft, tt) * (a_ - tt) + ft) * sp.exp(-tt)))
    total = 0
    detail = {}
    for a in range(-L, L + 1):
        poly_ = sp.Poly(cond.subs(a_, a), tt)
        assert poly_.degree() == 2
        D = poly_.discriminant()
        h = 2 if D > 0 else (1 if D == 0 else 0)
        # 수치 확인 (몇 개만)
        if a % 2 == 0:
            rts = [z for z in poly_.nroots() if abs(sp.im(z)) < 1e-7]
            assert len(set(round(float(sp.re(z)), 5) for z in rts)) == h
        total += h
        detail[a] = h
    assert 0 < total <= 999
    zero = [a for a, h in detail.items() if h == 0]
    one = [a for a, h in detail.items() if h == 1]
    txt = ("(%s)e^x" % poly([(1, 1), (c, 0)])) if c else "xe^x"
    return dict(type="short", prompt="정수 a에 대하여 점 (a, 0)에서 곡선 y = %s에 그을 수 있는 접선의 개수를 h(a)라 할 때, %s h(a)의 값을 구하시오." % (txt, "∑_{a=%s}^{%d}" % (N(-L), L)),
                answer=str(total), accept=[], topic="접선의 개수",
                why=("접점 (t, (t %s)e^t)에서의 접선이 (a, 0)을 지날 조건은 t에 대한 이차방정식 t^2 − (a %s)t − (%s) = 0이고, 판별식 = (a %s)(a %s). 서로 다른 두 실근이면 2개, 중근이면 1개, 허근이면 0개. h(a) = 0인 a: %s, h(a) = 1인 a: %s. 합 %d." % (
                    ("+ %d" % c) if c > 0 else ("− %d" % -c) if c < 0 else "+ 0", ("− %d" % c) if c > 0 else ("+ %d" % -c) if c < 0 else "− 0", poly([(c + 1, 1), (c, 0)], "a"),
                    ("+ %d" % c) if c > 0 else ("− %d" % -c) if c < 0 else "+ 0", ("+ %d" % (c + 4)) if c + 4 > 0 else ("− %d" % -(c + 4)) if c + 4 < 0 else "+ 0",
                    ", ".join(N(z) for z in zero) or "없음", ", ".join(N(z) for z in one), total)).replace(" + 0", "").replace(" − 0", "").replace("(t)e^t", "te^t").replace("(a)(a", "a(a"))


# 6. 모든 양수 x에서 x^n ≥ k ln x 인 자연수 k의 최댓값 a_n 의 합
def q6(r):
    Nn = r.choice([4, 5, 6, 7, 8])
    st = r.choice([1, 2, 3])
    an = []
    for n in range(st, Nn + 1):
        k = math.floor(n * math.e)
        # 검산: k 는 성립, k + 1 은 성립하지 않음 (최솟값 = (k/n)(1 − ln(k/n)))
        mval = lambda kk: (kk / n) * (1 - math.log(kk / n))
        assert mval(k) >= 0 and mval(k + 1) < 0
        assert math.floor(n * 2.718) == math.floor(n * 2.719) == k      # 주어진 e 의 범위로 정해짐
        xs = [0.02 + i * 0.0004 for i in range(20000)]
        assert min(x ** n - k * math.log(x) for x in xs) >= -1e-9
        an.append(k)
    ans = sum(an)
    return dict(type="short", prompt="자연수 n에 대하여 모든 양수 x에 대하여 부등식 x^n ≥ k ln x가 성립하도록 하는 자연수 k의 최댓값을 a_{n}이라 할 때, %s a_{n}의 값을 구하시오. (단, 2.718 < e < 2.719)" % ("∑_{n=%d}^{%d}" % (st, Nn)),
                answer=str(ans), accept=[], topic="부등식이 항상 성립할 조건",
                why="f(x) = x^n − k ln x는 x^n = [[k/n]]일 때 최소이고 최솟값 [[k/n]](1 − ln [[k/n]]) ≥ 0 ⇔ k ≤ ne. a_{n} = [ne] → %s. 합 %d." % (", ".join(map(str, an)), ans))


# 7. f(x) = bx^2 − ax + c ln x 가 극값을 갖도록 하는 L 이하의 자연수 a의 개수
def q7(r):
    while True:
        b, c = r.choice([1, 2, 3]), r.choice([1, 2, 3, 4, 5, 6])
        L = r.choice([15, 20, 25, 30])
        if 8 * b * c < L * L:
            break
    good = []
    for a in range(1, L + 1):
        D = a * a - 8 * b * c          # 2bx^2 − ax + c = 0 의 판별식
        if D > 0:
            good.append(a)
            # 두 근 모두 양수 → 부호가 바뀜
            x1 = (a - math.sqrt(D)) / (4 * b); x2 = (a + math.sqrt(D)) / (4 * b)
            assert x1 > 0 and x2 > x1
    ans = len(good)
    lo = good[0]
    return dict(type="short", prompt="함수 f(x) = %s − ax + %s가 극값을 갖도록 하는 %d 이하의 자연수 a의 개수를 구하시오." % (co(b, "x^2"), "ln x" if c == 1 else "%d ln x" % c, L),
                answer=str(ans), accept=[], topic="극값을 가질 조건",
                why="f'(x) = [[%s/x]] (x > 0). 분자 = 0이 서로 다른 두 양수 근을 가져야(부호가 바뀌어야) 극값을 가지므로 a^2 − %d > 0, a ≥ %d. 개수 %d." % (
                    poly([(2 * b, 2), (-1, 1), (c, 0)]).replace("x", "x").replace(" − x", " − ax"), 8 * b * c, lo, ans))


# 8. 평면 운동 x = t^3/3 − pt, y = qt^2 의 속력의 최솟값의 제곱
def q8(r):
    while True:
        q, p = r.choice([1, 2, 3]), r.randint(3, 30)
        if p > 2 * q * q:
            break
    s2 = sp.expand((T ** 2 - p) ** 2 + (2 * q * T) ** 2)
    cands = [u for u in sp.solve(sp.diff(s2, T), T) if u.is_real and u >= 0] + [sp.Integer(0)]
    mval = min(sp.simplify(s2.subs(T, u)) for u in cands)
    assert mval == 4 * q * q * (p - q * q)
    g = sp.lambdify(T, s2, "math")
    assert abs(min(g(i * 0.0005) for i in range(40000)) - float(mval)) < 1e-3
    return dict(type="short", prompt="좌표평면 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 위치 (x, y)가 x = [[1/3]]t^3 − %s, y = %s이다. 점 P의 속력의 최솟값을 m이라 할 때, m^2의 값을 구하시오." % (co(p, "t"), co(q, "t^2")),
                answer=str(mval), accept=[], topic="평면 위의 운동(속력의 최솟값)",
                why="속력의 제곱 = (t^2 − %d)^2 + (%dt)^2 = t^4 − %dt^2 + %d. t^2 = %d일 때 최소이고 m^2 = %d." % (p, 2 * q, 2 * p - 4 * q * q, p * p, p - 2 * q * q, mval))


# 9. 방정식 e^x = (k/m) x^n 의 서로 다른 실근의 개수의 합
def q9(r):
    n = r.choice([2, 3, 4])
    Lk = r.choice([10, 12, 15, 20])
    thr = math.e ** n / n ** n            # x > 0 에서 e^x/x^n 의 최솟값
    m = r.choice([mm for mm in (1, 2, 4, 5, 10, 20, 25, 50) if 2 <= thr * mm <= Lk - 2])
    lo_t, hi_t = 2.718 ** n / n ** n, 2.719 ** n / n ** n
    assert all(not (lo_t - 1e-9 <= k / m <= hi_t + 1e-9) for k in range(1, Lk + 1))   # 주어진 e 의 범위로 판정 가능
    tot, cnts = 0, []
    for k in range(1, Lk + 1):
        kk = k / m
        assert abs(kk - thr) > 1e-9
        pos = 2 if kk > thr else 0
        neg = 1 if n % 2 == 0 else 0      # x < 0: n 짝수면 e^x/x^n 은 0 → ∞ 로 증가, 1개
        c = pos + neg
        # 수치 확인
        fn = lambda x: math.exp(x) - kk * x ** n
        got = count_roots(fn, 0, [(-40, -1e-9), (1e-9, 60)], steps=12000)
        assert got == c, (n, m, k, got, c)
        cnts.append(c); tot += c
    frac = "[[k/%d]]" % m if m > 1 else "k"
    return dict(type="short", prompt="자연수 k에 대하여 x에 대한 방정식 e^x = %sx^%d의 서로 다른 실근의 개수를 f(k)라 할 때, %s f(k)의 값을 구하시오. (단, 2.718 < e < 2.719)" % (frac, n, "∑_{k=1}^{%d}" % Lk),
                answer=str(tot), accept=[], topic="방정식의 실근의 개수",
                why="x > 0에서 g(x) = [[e^x/x^%d]]은 x = %d에서 최소 [[e^%d/%d]] (≈ %.3f)이므로 x > 0인 실근은 %s > [[e^%d/%d]]이면 2개, %s < [[e^%d/%d]]이면 0개. x < 0에서는 %s. f(k) = %s → 합 %d." % (
                    n, n, n, n ** n, thr, frac, n, n ** n, frac, n, n ** n, "[[e^x/x^%d]]이 0에서 ∞로 증가하므로 실근 1개" % n if n % 2 == 0 else "e^x > 0 > %sx^%d이므로 실근이 없다" % (frac, n),
                    ", ".join(map(str, cnts)), tot))


# 10. (가) x = p 에서 극대 (나) 극솟값 V — f(x) = (x^2 + ax + b)e^x
def q10(r):
    while True:
        p = r.randint(-4, 1)
        q = p + r.randint(3, 5)
        a = -(p + q) - 2
        b = p * q - a
        V = (p - q + 2) * sp.exp(q)
        if a * a + b * b > 0:
            break
    f = (X ** 2 + a * X + b) * sp.exp(X)
    cs = sorted(sp.solve(sp.diff(f, X), X), key=val)
    assert cs == [p, q] and sp.simplify(f.subs(X, q) - V) == 0 and val(sp.diff(f, X, 2).subs(X, p)) < 0
    # 유일성: x = p 에서 극대인 경우 극솟값은 h(Q) = (p − Q + 2)e^Q (Q > p) — V < 0 인 Q 는 하나뿐
    h = lambda Q: (p - Q + 2) * math.exp(Q)
    sols = [i for i in range(0, 40000) if (h(p + (i + 0.37) * 1e-3) - val(V)) * (h(p + (i + 1.37) * 1e-3) - val(V)) < 0]
    assert len(sols) == 1
    ans = a * a + b * b
    return dict(type="short", prompt="함수 f(x) = (x^2 + ax + b)e^x가 다음 조건을 만족시킨다.\n(가) 함수 f(x)는 x = %s에서 극댓값을 갖는다.\n(나) 함수 f(x)의 극솟값은 %s이다.\na^2 + b^2의 값을 구하시오. (단, a, b는 상수이다.)" % (N(p), show(V)),
                answer=str(ans), accept=[], topic="극값을 이용한 미정계수",
                why=("f'(x) = {x^2 + (a + 2)x + a + b}e^x의 두 근을 %s, Q (Q > %s)라 하면 a = −Q %s, b = %sQ − a. 극솟값 f(Q) = (Q^2 + aQ + b)e^Q = (−2Q − a)e^Q = (%s − Q)e^Q = %s. (%s − Q)e^Q는 Q > %s에서 음수가 되는 Q가 하나뿐이므로 Q = %d. a = %s, b = %s, a^2 + b^2 = %d." % (
                    N(p), N(p), ("− %d" % (p + 2)) if p + 2 > 0 else ("+ %d" % -(p + 2)) if p + 2 < 0 else "", (N(p) if p not in (1, -1) else ("" if p == 1 else "−")) if p != 0 else "0·", N(p + 2), show(V), N(p + 2), N(p + 2), q, N(a), N(b), ans)).replace("a = −Q ,", "a = −Q,").replace("b = 0·Q − a", "b = −a"))


if __name__ == "__main__":
    run_chal(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10])
