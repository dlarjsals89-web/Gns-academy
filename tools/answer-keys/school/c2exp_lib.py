"""지수함수와 로그함수의 미분(c2-expdiff) ①②③ 공용: 극한·도함수 문제 틀 — 미적2팀(2026-12-22).
범위 주의: 합성함수·몫의 미분법은 다음 단원(c2-diff)이므로 쓰지 않는다. 미분은 e^x, a^x, ln x, log_a x 와 실수배·합·차·곱의 미분법까지.
(e^(x+a) = e^a·e^x, ln ax = ln a + ln x, ln x^n = n ln x 처럼 지수·로그의 성질로 바꿀 수 있는 것만 낸다.)
극한은 sympy.limit 로 구하고 수치 대입으로 한 번 더 확인한다. 미분계수는 sympy.diff + 수치 미분."""
import sympy as sp
from c2sub_lib import *  # noqa: F401,F403
from c2sub_lib import X, E, R, M, N, co, poly, ex, show, pl, acc, val, chk_lim, chk_d, LIM0, LIMI


def ln1(a):
    """ln(1 + ax) 표기"""
    return "ln(1 %s %s)" % ("+" if a > 0 else M, co(abs(a)))


def lnc(m):
    """m ln x 표기"""
    return {1: "ln x", -1: M + "ln x"}.get(m, "%s ln x" % N(m))


def logb(a, arg="x"):
    return "log_{%d} %s" % (a, arg)


def fr_x(a, b):
    """[[a/bx]] 꼴 지수 표기용"""
    return "[[%s/%s]]" % (a, b)


def lim_e(r, kind=None):
    """e 의 정의를 쓰는 극한 → (식, 표기, x0, 답)"""
    kind = r.randrange(2) if kind is None else kind
    a = r.choice([1, 2, 3, -1, -2, 4, R(1, 2)])
    b = r.choice([1, 2, 3, -1, 2]) if a != R(1, 2) else r.choice([2, 4, 6, 1])
    if a * b == 0 or abs(a * b) > 8:
        a, b = 2, 3
    ans = sp.exp(a * b)
    if kind == 0:
        f = (1 + a * X) ** (b / X)
        base = "1 %s %s" % ("+" if a > 0 else M, co(abs(a)))
        expo = "%s[[%d/x]]" % (M if b < 0 else "", abs(b))
        txt = "%s(%s)^(%s)" % (LIM0, base, expo)
        x0 = 0
    else:
        f = (1 + a / X) ** (b * X)
        aa = sp.Rational(a)
        base = "1 %s [[%d/%sx]]" % ("+" if a > 0 else M, abs(aa.p), "" if aa.q == 1 else aa.q)
        txt = "%s(%s)^(%s)" % (LIMI, base, co(b))
        x0 = sp.oo
    assert sp.simplify(sp.limit(f, X, x0, "+") - ans) == 0
    chk_lim(f, x0, ans, side=1, eps=1e-4)
    return f, txt, x0, ans, (a, b)


def lim_basic(r, kind=None):
    """기본 극한 ln(1+x)/x, (e^x−1)/x, (a^x−1)/x, log_a(1+x)/x 꼴 → (표기, 답, 풀이 한 줄)"""
    kind = r.randrange(8) if kind is None else kind
    a, b = r.choice([1, 2, 3, 4, 5, 6, -1, -2, -3]), r.choice([1, 2, 3, 4, 5])
    if kind == 0:
        f, txt = sp.log(1 + a * X) / (b * X), "[[%s/%s]]" % (ln1(a), co(b))
        why = "ln(1 + t)/t → 1 (t → 0)에서 계수의 비 %s." % N(sp.Rational(a, b))
    elif kind == 1:
        f, txt = (sp.exp(a * X) - 1) / (b * X), "[[%s − 1/%s]]" % (ex(a), co(b))
        why = "(e^t − 1)/t → 1 (t → 0)에서 계수의 비 %s." % N(sp.Rational(a, b))
    elif kind == 2:
        c = r.choice([2, 3, 4, 5, 6, 7, 10])
        f, txt = (sp.Integer(c) ** X - 1) / (b * X), "[[%d^x − 1/%s]]" % (c, co(b))
        why = "(a^x − 1)/x → ln a."
    elif kind == 3:
        c = r.choice([2, 3, 5, 7])
        f, txt = sp.log(1 + a * X) / sp.log(c) / X, "[[%s/x]]" % ("log_{%d} (1 %s %s)" % (c, "+" if a > 0 else M, co(abs(a))))
        why = "log_{a}(1 + t)/t → 1/ln a."
    elif kind == 4:
        a2 = r.choice([x for x in (1, 2, 3, 4, 5, -1, -2) if x != a])
        f, txt = (sp.exp(a * X) - sp.exp(a2 * X)) / (b * X), "[[%s − %s/%s]]" % (ex(a), ex(a2), co(b))
        why = "분자에 1을 빼고 더해 (e^(ax) − 1) − (e^(bx) − 1)로 나눈다."
    elif kind == 5:
        a = abs(a)
        f, txt = (sp.exp(a * X) - 1) / sp.log(1 + b * X), "[[%s − 1/%s]]" % (ex(a), ln1(b))
        why = "분자·분모를 각각 x로 나누어 기본 극한을 쓴다."
    elif kind == 6:
        f, txt = sp.log(1 + a * X) / (sp.exp(b * X) - 1), "[[%s/%s − 1]]" % (ln1(a), ex(b))
        why = "분자·분모를 각각 x로 나누어 기본 극한을 쓴다."
    else:
        p, q = r.choice([(6, 2), (6, 3), (4, 2), (9, 3), (8, 2), (8, 4), (10, 2), (10, 5), (12, 4), (12, 3), (12, 2), (12, 6)])
        f, txt = (sp.Integer(p) ** X - sp.Integer(q) ** X) / X, "[[%d^x − %d^x/x]]" % (p, q)
        why = "(%d^x − 1) − (%d^x − 1)로 나누면 ln %d − ln %d = ln %d." % (p, q, p, q, p // q)
    ans = sp.limit(f, X, 0)
    ans = sp.nsimplify(sp.simplify(ans)) if not ans.has(sp.log) else sp.simplify(sp.logcombine(ans, force=True))
    chk_lim(f, 0, ans)
    return f, LIM0 + txt, ans, why


def P(cs):
    """[(계수, 차수)] → (sympy 식, 표기)"""
    return sum(sp.Rational(c) * X ** e for c, e in cs), poly(cs)


def d_fn(r, kind=None):
    """미분할 함수 → (식, 표기, 대입할 x 후보들)"""
    kind = r.randrange(6) if kind is None else kind
    a = r.choice([1, 2, 3, 4, -1, -2, -3, 5])
    b = r.choice([1, 2, 3, -1, -2, 4])
    c = r.choice([1, 2, 3, -1, -2, 5, -4])
    if kind == 0:      # ae^x + 다항식
        pe, pt = P(r.choice([[(b, 2), (c, 1)], [(b, 1)], [(b, 3)], [(b, 2)], [(b, 2), (c, 0)], [(b, 3), (c, 1)]]))
        return a * sp.exp(X) + pe, "%s%s" % (co(a, "e^x"), (" + " + pt) if not pt.startswith(M) else " %s %s" % (M, pt[1:])), [0, 1, -1]
    if kind == 1:      # a ln x + 다항식
        pe, pt = P(r.choice([[(b, 2), (c, 1)], [(b, 1)], [(b, 2)], [(b, 3)], [(b, 1), (c, 0)]]))
        return a * sp.log(X) + pe, "%s%s" % (lnc(a), (" + " + pt) if not pt.startswith(M) else " %s %s" % (M, pt[1:])), [1, 2, 3, R(1, 2)]
    if kind == 2:      # 다항식 × e^x
        cs = r.choice([[(1, 1), (b, 0)], [(1, 2), (b, 1), (c, 0)], [(a, 1)], [(1, 2)], [(a, 2), (b, 0)], [(1, 2), (b, 1)], [(a, 1), (b, 0)]])
        pe, pt = P(cs)
        single = len(cs) == 1
        return pe * sp.exp(X), (pt + "e^x") if single else "(%s)e^x" % pt, [0, 1, -1]
    if kind == 3:      # 다항식 × ln x, e^x ln x
        k = r.randrange(5)
        if k == 0:
            n = r.choice([1, 2, 3])
            aa = abs(a)
            return aa * X ** n * sp.log(X), "%s ln x" % poly([(aa, n)]), [1, E]
        if k == 1:
            return (X + b) * sp.log(X), "(%s) ln x" % poly([(1, 1), (b, 0)]), [1]
        if k == 2:
            return sp.exp(X) * sp.log(X), "e^x ln x", [1]
        if k == 3:
            return (X ** 2 + b * X) * sp.log(X), "(%s) ln x" % poly([(1, 2), (b, 1)]), [1, E]
        return X * sp.log(X) + c * X, "x ln x %s %s" % ("+" if c > 0 else M, co(abs(c))), [1, E, E ** 2]
    if kind == 4:      # a^x, log_a x
        k = r.randrange(4)
        base = r.choice([2, 3, 5])
        if k == 0:
            return sp.Integer(base) ** X, "%d^x" % base, [0, 1, 2]
        if k == 1:
            return sp.log(X) / sp.log(base), logb(base), [1, 2, 3, base]
        if k == 2:
            return sp.Integer(base) ** X + sp.log(X) / sp.log(base), "%d^x + %s" % (base, logb(base)), [1]
        return X * sp.Integer(base) ** X, "x × %d^x" % base, [0, 1]
    # 지수·로그의 성질로 바꾸어 미분
    k = r.randrange(5)
    aa = abs(a) + 1
    if k == 0:
        return sp.exp(X + b), ex(1, q=b), [0, 1, -b]
    if k == 1:
        return sp.log(aa * X), "ln %s" % co(aa), [1, 2, 3, R(1, 2)]
    if k == 2:
        n = r.choice([2, 3, 4, 5])
        return n * sp.log(X), "ln x^%d" % n, [1, 2, 3, R(1, 2)]
    if k == 3:
        base = r.choice([2, 3])
        return sp.Integer(base) ** (X + 1), "%d^(x+1)" % base, [0, 1]
    return sp.exp(X + b) + c * X, "%s %s %s" % (ex(1, q=b), "+" if c > 0 else M, co(abs(c))), [0, -b]


def d_at(r, kind=None):
    f, txt, xs = d_fn(r, kind)
    x0 = r.choice(xs)
    m = sp.simplify(sp.diff(f, X).subs(X, x0))
    m = sp.expand(sp.expand_log(m, force=True)) if m.has(sp.log) else sp.expand(m)
    chk_d(f, x0, m)
    try:
        show(m)
    except Exception:
        return d_at(r, kind)
    return f, txt, x0, m


def piece(r, quad_left=False):
    """x ≥ c 에서 g(x), x < c 에서 일차(또는 x^2 + ax + b)식 — 미분가능하도록 a, b 를 정한다."""
    m = r.choice([1, 2, 3, 4, -1, -2])
    k = r.randrange(6)
    if k == 0:
        g, gt, c = m * sp.log(X), lnc(m), sp.Integer(1)
    elif k == 1:
        g, gt, c = m * sp.exp(X), co(m, "e^x"), sp.Integer(0)
    elif k == 2:
        g, gt, c = m * X * sp.log(X), co(m, "x ln x"), sp.Integer(1)
    elif k == 3:
        g, gt, c = m * X * sp.exp(X), co(m, "xe^x"), sp.Integer(0)
    elif k == 4:
        n = r.choice([1, 2, 3, -1, -2])
        g, gt, c = sp.log(X) + n, "ln x %s %d" % ("+" if n > 0 else M, abs(n)), sp.Integer(1)
    else:
        n = r.choice([1, 2, 3, -1])
        g, gt, c = m * sp.exp(X) + n * X, "%s %s %s" % (co(m, "e^x"), "+" if n > 0 else M, co(abs(n))), sp.Integer(0)
    a, b = sp.symbols("a b")
    left = (X ** 2 if quad_left else 0) + a * X + b
    sol = sp.solve([left.subs(X, c) - g.subs(X, c), sp.diff(left, X).subs(X, c) - sp.diff(g, X).subs(X, c)], [a, b], dict=True)
    assert len(sol) == 1
    av, bv = sol[0][a], sol[0][b]
    L = left.subs({a: av, b: bv})
    # 수치 검산: 연속 + 좌우 미분계수
    h = sp.Rational(1, 10 ** 6)
    assert abs(val(L.subs(X, c)) - val(g.subs(X, c))) < 1e-12
    dl = val((L.subs(X, c) - L.subs(X, c - h)) / h)
    dr = val((g.subs(X, c + h) - g.subs(X, c)) / h)
    assert abs(dl - dr) < 1e-4, (dl, dr)
    lt = "x^2 + ax + b" if quad_left else "ax + b"
    return dict(g=g, gt=gt, c=c, a=av, b=bv, L=L, lt=lt, gc=g.subs(X, c), gd=sp.diff(g, X).subs(X, c), gdt=None)
