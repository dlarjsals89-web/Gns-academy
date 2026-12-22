#!/usr/bin/env python3
"""미적1-01 「함수의 극한」(c1-limit, 2차 — 새 범위) ③ 응용·심화 학교 시험형 20회분 생성기 (2층 문제 검수팀 미적1-2팀, 2026-12-22).
범위: 극한의 뜻, 좌·우극한, 극한의 성질, 0/0 · ∞/∞ · ∞ − ∞ 꼴, 무리식, 미정계수, 극한의 대소 관계. 함수의 연속·사잇값 정리(c1-cont)는 넣지 않는다.
옛 gen_c1-limit.py 에서 연속 문항(7·8·15번)을 빼고 좌극한 = 우극한 · 극한의 대소 관계 · 극한의 성질 서술형으로 바꿨다. 나머지는 범위 안이라 그대로 쓴다.
표기: 극한은 lim_{x→2} f(x) (인쇄 화면이 x→2 를 lim 아래에 쌓아 그림), 한쪽 극한 x→2+ / x→2−, 분수 [[a/b]], 루트 √{ }."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


def mcb(r, ans, wrong, fmt=None, lo=None, hi=None, keep_order=False):
    """mc() 앞에서 정답 위치가 한쪽(늘 ②, 늘 ④ 등)으로 몰리지 않게 정답보다 작은/큰 오답 수를 고르게 맞춘다.
    오답은 주어진 후보(학생 실수)를 먼저 쓰고, 모자라면 정답 근처 값으로 채운다. 최종 검사는 common.mc() 가 한다."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    cands = []
    for w in wrong:
        if isinstance(w, (int, F)) and ok(w) and w not in cands:
            cands.append(int(w) if isinstance(w, F) and w.denominator == 1 else w)
    step = F(1, F(ans).denominator) if isinstance(ans, F) and F(ans).denominator > 1 else 1
    pos = r.randint(1, 5)
    for _ in range(5):
        below = [w for w in cands if w < ans][:pos - 1]
        above = [w for w in cands if w > ans][:5 - pos]
        k = 1
        while len(below) < pos - 1 and k < 60:
            c = ans - k * step
            if ok(c) and c not in below and c not in cands:
                below.append(c)
            k += 1
        k = 1
        while len(above) < 5 - pos and k < 60:
            c = ans + k * step
            if ok(c) and c not in above and c not in cands:
                above.append(c)
            k += 1
        if len(below) == pos - 1 and len(above) == 5 - pos:
            return mc(r, ans, below + above, fmt=fmt, lo=lo, hi=hi)
        pos = pos + 1 if len(below) < pos - 1 else pos - 1
    return mc(r, ans, wrong, fmt=fmt, lo=lo, hi=hi)

META = dict(unit="c1-limit", tag="미적1-01", title="함수의 극한", grade="미적분1")


def L(a):
    """lim_{x→a}"""
    return "lim_{x→%s}" % a


def num(v):
    return ("−%d" % -v) if v < 0 else str(v)


def sgn(c):
    return ("− " if c < 0 else "+ ") + str(abs(c))


def lin(a, b, x="x"):
    """ax + b 표기"""
    s = ("" if a == 1 else "−" if a == -1 else num(a)) + x if a else ""
    if b:
        s = (s + " " + sgn(b)) if s else num(b)
    return s or "0"


def quad(a, b, c, x="x"):
    s = ("" if a == 1 else "−" if a == -1 else num(a)) + x + "^2"
    if b:
        s += " " + ("− " if b < 0 else "+ ") + ("" if abs(b) == 1 else str(abs(b))) + x
    if c:
        s += " " + sgn(c)
    return s


def P(v):
    """곱셈 속 음수는 괄호: −1 → (−1)"""
    return "(−%d)" % -v if v < 0 else str(v)


def x2term(p):
    """x^2 항: + 3x^2 / − x^2 / (p = 0 이면 없음)"""
    return "" if p == 0 else " " + ("− " if p < 0 else "+ ") + ("" if abs(p) == 1 else str(abs(p))) + "x^2"


def xm(a):
    """x − a 표기"""
    return "x" if a == 0 else ("x − %d" % a if a > 0 else "x + %d" % -a)


# ------------------------------------------------------------------ 그래프 함수 (구간 [−2, 2], 정수 점에서만 끊김)
KN = [-2, -1, 0, 1, 2]


def rand_graph(r, vals=(-1, 0, 1, 2), jumps=2):
    while True:
        Lm = {k: r.choice(vals) for k in KN[1:]}
        Rm = {k: r.choice(vals) for k in KN[:-1]}
        V = {}
        for k in KN:
            if k == -2:
                V[k] = Rm[k]
            elif k == 2:
                V[k] = Lm[k]
            else:
                V[k] = r.choice([Lm[k], Rm[k], r.choice(vals)])
        njump = sum(1 for k in (-1, 0, 1) if Lm[k] != Rm[k])
        if njump >= jumps:
            return Lm, Rm, V


def f_eval(G, x):
    Lm, Rm, V = G
    for k in KN:
        if abs(x - k) < 1e-12:
            return V[k]
    k = max(t for t in KN if t < x)
    y0, y1 = Rm[k], Lm[k + 1]
    return y0 + (y1 - y0) * (x - k)


def graph_svg(G):
    Lm, Rm, V = G
    s, ox, oy = 34, 95, 100     # 1칸 34px, 원점 화면 위치
    X = lambda x: ox + x * s
    Y = lambda y: oy - y * s
    out = ['<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000" stroke-width="0.8"/>' % (X(-2.6), Y(0), X(2.7), Y(0)),
           '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000" stroke-width="0.8"/>' % (X(0), Y(-1.6), X(0), Y(2.7)),
           '<text x="%d" y="%d" font-size="11">x</text>' % (X(2.7) + 2, Y(0) + 4),
           '<text x="%d" y="%d" font-size="11">y</text>' % (X(0) + 4, Y(2.7) + 2),
           '<text x="%d" y="%d" font-size="11">O</text>' % (X(0) - 11, Y(0) + 12)]
    for k in KN:
        if k:
            out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000" stroke-width="0.8"/>' % (X(k), Y(0) - 2, X(k), Y(0) + 2))
            out.append('<text x="%d" y="%d" font-size="11" text-anchor="middle">%s</text>' % (X(k), Y(0) + 13, num(k)))
    for y in (-1, 1, 2):
        out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000" stroke-width="0.8"/>' % (X(0) - 2, Y(y), X(0) + 2, Y(y)))
        out.append('<text x="%d" y="%d" font-size="11" text-anchor="end">%s</text>' % (X(0) - 4, Y(y) + 4, num(y)))
    # 보조 점선 (y 값 높이)
    for k in KN[:-1]:
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1.6"/>' % (X(k), Y(Rm[k]), X(k + 1), Y(Lm[k + 1])))
    dots = []
    for k in KN:
        ends = []
        if k in Lm:
            ends.append(Lm[k])
        if k in Rm:
            ends.append(Rm[k])
        for e in set(ends):
            if e != V[k]:
                dots.append('<circle cx="%.1f" cy="%.1f" r="2.8" fill="#fff" stroke="#000" stroke-width="1"/>' % (X(k), Y(e)))
        dots.append('<circle cx="%.1f" cy="%.1f" r="2.8" fill="#000"/>' % (X(k), Y(V[k])))
        if k and V[k] not in ends:
            pass
    W, H = X(2.7) + 12, Y(-1.6) + 4
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s%s</svg>' % (W, H, W, H, "".join(out), "".join(dots))


def side_lim(G, a, side):
    Lm, Rm, V = G
    return Lm[a] if side == "−" else Rm[a]


def comp_lim(G, a, side):
    """lim(x→a±) f(f(x)) 을 그래프 자료로 계산 → (값, 설명)"""
    Lm, Rm, V = G
    if side == "+":
        t = Rm[a]; slope = Lm[a + 1] - Rm[a]
        d = "+" if slope > 0 else "−" if slope < 0 else "0"
    else:
        t = Lm[a]; slope = Lm[a] - Rm[a - 1]
        d = "−" if slope > 0 else "+" if slope < 0 else "0"
    if d == "0":
        return V[t], "f(x) = %s (일정)이므로 f(%s) = %s" % (num(t), num(t), num(V[t]))
    if (d == "+" and t == 2) or (d == "−" and t == -2):
        return None, ""
    val = Rm[t] if d == "+" else Lm[t]
    return val, "f(x) → %s%s이므로 %s" % (num(t), d, num(val))


# ------------------------------------------------------------------ 선택형
def q1(r):
    a, b = r.sample([x for x in range(-5, 7) if x], 2)
    k = r.choice([1, 1, 2])
    # 분자 k(x − a)(x − b), 분모 x − a  → k(a − b)
    B, C = -k * (a + b), k * a * b
    ans = k * (a - b)
    num_s = quad(k, B, C)
    ch, an = mcb(r, ans, [k * (a + b), k * (b - a), -k * b, 2 * k * a + B, ans + k])
    return dict(type="mc", prompt="%s [[%s/%s]]의 값은?" % (L(num(a)), num_s, xm(a)), choices=ch, answer=an,
                why="분자 = %s(%s)(%s)이므로 약분하면 %s × (%s − (%s)) = %d." % ("" if k == 1 else k, xm(a), xm(b), k, num(a), num(b), ans),
                topic="0/0 꼴의 극한", level="하")


def q2(r):
    deg = r.choice([2, 2, 3])
    p, s = r.randint(1, 6), r.randint(1, 6)
    if F(p, s).denominator == 1 and r.random() < 0.6:
        s = s + 1
    q, t, u = r.randint(-6, 6), r.randint(-6, 6), r.randint(-9, 9)
    top = ("%dx^%d" % (p, deg) if p > 1 else "x^%d" % deg) + " " + sgn(q) + "x" + " " + sgn(u)
    bot = ("%dx^%d" % (s, deg) if s > 1 else "x^%d" % deg) + " " + sgn(t)
    top = top.replace("+ 0x ", "").replace("− 0x ", "").replace(" + 0", "").replace(" − 0", "")
    top = top.replace("+ 1x", "+ x").replace("− 1x", "− x")
    bot = bot.replace(" + 0", "").replace(" − 0", "")
    ans = F(p, s)
    # 큰 x 에서 수치로 확인
    xx = 10 ** 6
    assert abs((p * xx ** deg + q * xx + u) / (s * xx ** deg + t) - p / s) < 1e-4
    ch, an = mcb(r, ans, [F(s, p), F(p + q, s + t) if s + t else F(p, s) + 1, F(u, t) if t else ans + 1, 0, F(p, s) * 2])
    return dict(type="mc", prompt="%s [[%s/%s]]의 값은?" % (L("∞"), top, bot), choices=ch, answer=an,
                why="분모의 최고차항 x^(%d)으로 분자, 분모를 나누면 [[%d/%d]] = %s." % (deg, p, s, plain(ans)), topic="∞/∞ 꼴의 극한", level="하")


def q3(r):
    while True:
        G = rand_graph(r)
        a, b = r.sample([-1, 0, 1], 2)
        sa, sb = r.choice("+−"), r.choice("+−")
        if side_lim(G, a, sa) != side_lim(G, a, "+" if sa == "−" else "−") or side_lim(G, b, sb) != side_lim(G, b, "+" if sb == "−" else "−"):
            break
    A, B = side_lim(G, a, sa), side_lim(G, b, sb)
    ans = A + B
    # 수치로 한 번 더
    e = 1e-7
    nA = f_eval(G, a + e if sa == "+" else a - e); nB = f_eval(G, b + e if sb == "+" else b - e)
    assert abs(nA - A) < 1e-5 and abs(nB - B) < 1e-5
    other = lambda x, s: side_lim(G, x, "+" if s == "−" else "−")
    ch, an = mcb(r, ans, [other(a, sa) + B, A + other(b, sb), G[2][a] + G[2][b], other(a, sa) + other(b, sb), ans + 1])
    return dict(type="mc", prompt="−2 ≤ x ≤ 2에서 정의된 함수 y = f(x)의 그래프가 오른쪽 그림과 같을 때, %s f(x) + %s f(x)의 값은?" % (L(num(a) + sa), L(num(b) + sb)),
                figure=graph_svg(G), choices=ch, answer=an,
                why="그래프에서 %s f(x) = %s, %s f(x) = %s이므로 %d." % (L(num(a) + sa), num(A), L(num(b) + sb), num(B), ans), topic="그래프와 우극한·좌극한", level="하")


def q4(r):
    a = r.randint(-3, 4)
    while True:
        s, t = r.randint(-8, 10), r.randint(-8, 10)
        if (s + t) % 2 == 0 and s != t and s + t != 0:
            break
    fa, ga = (s + t) // 2, (s - t) // 2
    ans = fa * ga
    ch, an = mcb(r, ans, [s * t, s + t, fa + ga, -ans, F(s * s - t * t, 2)])
    return dict(type="mc", prompt="두 함수 f(x), g(x)에 대하여 %s {f(x) + g(x)} = %d, %s {f(x) − g(x)} = %d일 때, %s f(x)g(x)의 값은?" % (L(num(a)), s, L(num(a)), t, L(num(a))),
                choices=ch, answer=an,
                why="극한의 성질로 %s f(x) = [[%d + (%d)/2]] = %d, %s g(x) = %d. 곱 %d." % (L(num(a)), s, t, fa, L(num(a)), ga, ans), topic="함수의 극한에 대한 성질", level="하")


def q5(r):
    c = r.choice([2, 3, 4, 5, 6])
    a = r.choice([x for x in range(-4, 8) if x != 0 and c * c - x > 0])
    b = c * c - a
    up = r.random() < 0.6
    ans = F(1, 2 * c) if up else F(2 * c)
    e = 1e-7
    val = ((a + e + b) ** .5 - c) / e
    assert abs((val if up else 1 / val) - float(ans)) < 1e-4
    if up:
        ch, an = mcb(r, ans, [F(1, c), F(2, c), F(c, 2), F(1, 4 * c), 2 * c])
        txt = "[[√{x %s} − %d/%s]]" % (sgn(b), c, xm(a))
        why = "분자를 유리화하면 [[1/√{x %s} + %d]] → [[1/%d + %d]] = %s." % (sgn(b), c, c, c, plain(ans))
    else:
        ch, an = mcb(r, ans, [c, 4 * c, F(1, 2 * c), c * c, 2 * c + 1])
        txt = "[[%s/√{x %s} − %d]]" % (xm(a), sgn(b), c)
        why = "분모를 유리화하면 √{x %s} + %d → %d + %d = %s." % (sgn(b), c, c, c, plain(ans))
    return dict(type="mc", prompt="%s %s의 값은?" % (L(num(a)), txt), choices=ch, answer=an, why=why, topic="무리식의 극한", level="중")


def q6(r):
    a, Lv = r.choice([x for x in range(-4, 5) if x]), r.choice([x for x in range(-6, 8) if x])
    rr = a - Lv
    p, q = -(a + rr), a * rr
    # 확인: 분자 x^2 + px + q 가 x = a에서 0, 극한 L
    assert a * a + p * a + q == 0 and a - rr == Lv
    kind = r.choice(["합", "곱"])
    ans = p + q if kind == "합" else p * q
    wrong = [p - q, -p + q, q - p, ans + 1, p * q if kind == "합" else p + q, -(ans)]
    ch, an = mcb(r, ans, wrong)
    return dict(type="mc", prompt="두 상수 a, b에 대하여 %s [[x^2 + ax + b/%s]] = %d일 때, %s의 값은?" % (L(num(a)), xm(a), Lv, "a + b" if kind == "합" else "ab"),
                choices=ch, answer=an,
                why="분모 → 0이므로 분자 → 0: x^2 + ax + b = (%s)(x − k) 꼴. 극한 %s − k = %d에서 k = %d. a = %d, b = %d이므로 %s = %d." % (xm(a), num(a), Lv, rr, p, q, "a + b" if kind == "합" else "ab", ans),
                topic="미정계수의 결정", level="중")


def q9(r):
    kind = r.choice(["+", "-", "two"])
    a = r.choice([x for x in range(-8, 9) if x])
    if kind == "+":
        b = r.randint(-5, 5)
        expr = "√{%s} − x" % quad(1, a, b); ans = F(a, 2); at = "∞"
        f = lambda x: (x * x + a * x + b) ** .5 - x; xx = 1e6
    elif kind == "-":
        b = r.randint(-5, 5)
        expr = "√{%s} + x" % quad(1, a, b); ans = F(-a, 2); at = "−∞"
        f = lambda x: (x * x + a * x + b) ** .5 + x; xx = -1e6
    else:
        c = r.choice([x for x in range(-8, 9) if x != a])
        expr = "√{%s} − √{%s}" % (quad(1, a, 0), quad(1, c, 0)); ans = F(a - c, 2); at = "∞"
        f = lambda x: (x * x + a * x) ** .5 - (x * x + c * x) ** .5; xx = 1e6
    assert abs(f(xx) - float(ans)) < 1e-3
    ch, an = mcb(r, ans, [-ans, ans * 2, ans / 2, ans + 1, 0])
    return dict(type="mc", prompt="%s (%s)의 값은?" % (L(at), expr), choices=ch, answer=an,
                why="분자를 유리화한 뒤 분모, 분자를 |x|로 나누면 %s." % plain(ans), topic="∞ − ∞ 꼴의 극한", level="상")


def q10(r):
    p, a = r.randint(1, 3), r.choice([x for x in range(-3, 4) if x])
    qv = r.choice([x for x in range(-6, 9) if x])
    s = qv - p * a
    b = r.choice([x for x in range(-3, 5) if x != a])
    f = lambda x: (x - a) * (p * x + s)
    ans = f(b)
    e = 1e-6
    assert abs(f(a + e) / e - qv) < 1e-3 and abs(f(1e5) / 1e10 - p) < 1e-3
    ch, an = mcb(r, ans, [(b - a) * (p * b + qv), (b + a) * (p * b + s), (b - a) * (p * b - s), -ans, ans + p])
    return dict(type="mc", prompt="다항함수 f(x)가 %s [[f(x)/x^2]] = %d, %s [[f(x)/%s]] = %d일 때, f(%s)의 값은?" % (L("∞"), p, L(num(a)), xm(a), qv, num(b)),
                choices=ch, answer=an,
                why="f(x)는 최고차항 계수 %d인 이차식이고 f(%s) = 0이므로 f(x) = (%s)(%sx + k). 극한 %d × %s + k = %d에서 k = %d. f(%s) = %d." % (p, num(a), xm(a), "" if p == 1 else p, p, P(a), qv, s, num(b), ans),
                topic="극한으로 다항함수 결정", level="상")


def q11(r):
    for _ in range(500):
        G = rand_graph(r, jumps=2)
        a, b = r.sample([-1, 0, 1], 2)
        sa, sb = r.choice("+−"), r.choice("+−")
        A, wa = comp_lim(G, a, sa)
        B, wb = comp_lim(G, b, sb)
        if A is None or B is None:
            continue
        # 수치 확인
        e = 1e-7
        nA = f_eval(G, f_eval(G, a + e if sa == "+" else a - e))
        nB = f_eval(G, f_eval(G, b + e if sb == "+" else b - e))
        if abs(nA - A) > 1e-4 or abs(nB - B) > 1e-4:
            raise AssertionError("합성 극한 계산 불일치")
        naive = G[2][side_lim(G, a, sa)] + G[2][side_lim(G, b, sb)]
        if naive != A + B:      # 'f(극한값)'을 그대로 넣으면 틀리게
            break
    else:
        raise AssertionError("q11 조건 맞는 그래프 못 찾음")
    ans = A + B
    ch, an = mcb(r, ans, [naive, side_lim(G, a, sa) + side_lim(G, b, sb), ans + 1, ans - 1, -ans])
    return dict(type="mc", prompt="−2 ≤ x ≤ 2에서 정의된 함수 y = f(x)의 그래프가 오른쪽 그림과 같을 때, %s f(f(x)) + %s f(f(x))의 값은?" % (L(num(a) + sa), L(num(b) + sb)),
                figure=graph_svg(G), choices=ch, answer=an,
                why="x → %s%s일 때 %s. x → %s%s일 때 %s. 합 %d." % (num(a), sa, wa, num(b), sb, wb, ans), topic="합성함수의 극한", level="상")


def q12(r):
    a, p, q = r.choice([1, 2]), r.randint(-4, 4), r.choice([x for x in range(-6, 7) if x])
    c = r.choice([x for x in (-2, -1, 1, 2, 3)])
    f = lambda x: a * x ** 3 + p * x * x + q * x
    ans = f(c)
    assert abs((f(1e5) - a * 1e15) / 1e10 - p) < 1e-3 and abs(f(1e-7) / 1e-7 - q) < 1e-4
    ch, an = mcb(r, ans, [ans + 1, a * c ** 3 + p * c * c + q, a * c ** 3 + q * c * c + p * c, ans - q * c, -ans])
    lead = "x^3" if a == 1 else "%dx^3" % a
    return dict(type="mc", prompt="다항함수 f(x)가 %s [[f(x) − %s/x^2]] = %d, %s [[f(x)/x]] = %d일 때, f(%s)의 값은?" % (L("∞"), lead, p, L("0"), q, num(c)),
                choices=ch, answer=an,
                why="첫 조건에서 f(x) = %s%s + mx + n 꼴, 둘째 조건에서 n = 0, m = %d. f(%s) = %d." % (lead, x2term(p), q, num(c), ans),
                topic="극한으로 다항함수 결정", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    c = r.choice([2, 3, 4, 5])
    a = r.choice([x for x in range(-4, 7) if x and c * c - x > 0])
    b = c * c - a
    ans = 4 * a * c
    e = 1e-7
    x = a + e
    assert abs((x * x - a * a) / ((x + b) ** .5 - c) - ans) < 1e-3
    return dict(type="short", prompt="%s [[x^2 − %d/√{x %s} − %d]]의 값을 구하시오." % (L(num(a)), a * a, sgn(b), c),
                answer=str(ans), accept=[str(ans)],
                why="분모를 유리화하면 (%s)(√{x %s} + %d) → %s × %d = %d." % (xm(-a), sgn(b), c, P(2 * a), 2 * c, ans), topic="무리식의 극한", level="중")


def s14(r):
    k = r.choice([2, 3, 4, 5, 6])
    a = r.choice([x for x in range(-4, 9) if x and k * k - x != 0])
    b = k * k - a
    Lv = F(1, 2 * k)
    sols = [(bb, kk) for bb in range(-60, 61) for kk in range(1, 30) if a + bb >= 0 and kk * kk == a + bb and F(1, 2 * kk) == Lv]
    assert sols == [(b, k)]
    ans = b + k
    prompt = "두 상수 a, b에 대하여 %s [[√{x + a} − b/%s]] = %s일 때, a + b의 값을 구하시오. (단, b > 0) (풀이 과정을 쓰시오.)" % (L(num(a)), xm(a), fs(Lv))
    return dict(type="essay", prompt=prompt, answer=str(ans), h=48,
                model="분모 → 0이므로 분자 → 0: √{%s + a} = b. 유리화하면 극한은 [[1/√{%s + a} + b]] = [[1/2b]] = %s이므로 b = %d, a = %d. a + b = %d." % (num(a), num(a), plain(Lv), k, b, ans),
                keyPoints=["분자 → 0 조건 √{%s + a} = b" % num(a), "유리화하여 극한 [[1/2b]]", "a = %d, b = %d" % (b, k), "답 %d" % ans],
                rubric=[{"text": "분모 → 0 이므로 분자 → 0, √{%s + a} = b 를 세움" % num(a), "points": 3},
                        {"text": "분자를 유리화하여 극한값을 [[1/2b]] 로 나타내고 a, b의 값을 구함 (b = %d, a = %d)" % (k, b), "points": 3},
                        {"text": "a + b = %d" % ans, "points": 2}],
                topic="미정계수의 결정", level="중상")


def s16(r):
    a, p = r.choice([1, 2]), r.randint(-4, 4)
    qv = r.choice([x for x in range(-8, 11) if x])
    # f(x) = a x^3 + p x^2 + m x + n, f(1) = 0, lim f/(x−1) = q
    # f(x) = (x − 1)(a x^2 + (a + p)x + (a + p + m)) → 극한 3a + 2p + m = q
    m = qv - 3 * a - 2 * p
    n = -(a + p + m)
    f = lambda x: a * x ** 3 + p * x * x + m * x + n
    assert f(1) == 0
    e = 1e-7
    assert abs(f(1 + e) / e - qv) < 1e-3 and abs((f(1e5) - a * 1e15) / 1e10 - p) < 1e-3
    c = r.choice([-1, 2, 3])
    ans = f(c)
    lead = "x^3" if a == 1 else "%dx^3" % a
    cond1 = ("f(x) − %s는 x^2의 계수가 %s인 이차식" % (lead, num(p))) if p else ("f(x) − %s는 일차 이하의 다항식" % lead)
    fstr = lead + " " + sgn(p) + "x^2" * 1 + (" " + sgn(m) + "x" if m else "") + (" " + sgn(n) if n else "")
    fstr = fstr.replace(" + 0x^2", "").replace(" − 0x^2", "").replace("+ 1x", "+ x").replace("− 1x", "− x")
    prompt = ("다항함수 f(x)가 다음 두 조건을 만족시킨다.\n(가) %s [[f(x) − %s/x^2]] = %d\n(나) %s [[f(x)/x − 1]] = %d\n"
              "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) f(x)를 구하시오.\n(2) f(%s)의 값을 구하시오.") % (L("∞"), lead, p, L("1"), qv, num(c))
    return dict(type="essay", prompt=prompt, answer="(1) f(x) = %s (2) %d" % (fstr, ans), h=64,
                model="(가)에서 %s이므로 f(x) = %s%s + mx + n. (나)에서 분모 → 0이므로 f(1) = 0, f(x) = (x − 1)(%s) 꼴로 인수분해하면 극한값 %d + m = %d. m = %d, n = %d. f(%s) = %d." % (
                    cond1, lead, x2term(p), quad(a, a + p, a + p + m), 3 * a + 2 * p, qv, m, n, num(c), ans),
                keyPoints=["f(x) = %s%s + mx + n 꼴" % (lead, x2term(p)), "f(1) = 0", "m = %d, n = %d" % (m, n), "f(%s) = %d" % (num(c), ans)],
                rubric=[{"text": "(가)에서 f(x) = %s%s + mx + n 꼴임을 앎" % (lead, x2term(p)), "points": 3},
                        {"text": "(나)에서 분모 → 0 이므로 f(1) = 0 (m + n = %d)" % (-(a + p)), "points": 3},
                        {"text": "인수분해(또는 약분) 후 극한값으로 m = %d, n = %d" % (m, n), "points": 4},
                        {"text": "(1) f(x) = %s" % fstr, "points": 2},
                        {"text": "(2) f(%s) = %d" % (num(c), ans), "points": 2}],
                topic="극한으로 다항함수 결정", level="최상")


# ---------------------------------------------------------------- 새 범위(함수의 극한만)용 새 문항 — 연속·사잇값 정리 문항(옛 q7·q8·s15) 대신
def lcx(*terms):
    """lcx((1, "x^2"), (1, "ax"), (-3, "")) → "x^2 + ax − 3" (계수 1 생략, 0 항 생략)"""
    out = []
    for k, v in terms:
        if k == 0:
            continue
        body = (str(abs(k)) if (abs(k) != 1 or not v) else "") + v
        out.append(("−" if k < 0 else "+", body))
    if not out:
        return "0"
    s = ("−" if out[0][0] == "−" else "") + out[0][1]
    for sg, t in out[1:]:
        s += " %s %s" % (sg, t)
    return s


def fsm(v):
    """수 표기: 분수 [[a/b]], 음수는 −"""
    return fs(v).replace("-", "−")


def fsp(v):
    """곱셈 속 수: 음수는 괄호"""
    return "(%s)" % fsm(v) if v < 0 else fsm(v)


def q7(r):
    """좌극한 = 우극한 (극한값이 존재할 조건)"""
    while True:
        t = r.choice([-2, -1, 2, 3])
        a = r.choice([x for x in range(-4, 5) if x])
        c1 = r.randint(-4, 4)
        b = r.choice([-3, -2, 2, 3])
        Lv = t * t + a * t + c1                   # 좌극한
        c2 = Lv - b * t - a                        # 우극한 bt + a + c2 가 좌극한과 같도록
        if abs(c2) <= 12 and Lv != 0 and Lv != a:
            break
    # 전수 검산: 좌극한 = 우극한 이 되는 a 는 하나뿐
    sols = [aa for aa in range(-60, 61) if t * t + aa * t + c1 == b * t + aa + c2]
    assert sols == [a]
    e = 1e-7
    fl_ = lambda x: x * x + a * x + c1 if x < t else b * x + a + c2
    assert abs(fl_(t - e) - Lv) < 1e-4 and abs(fl_(t + e) - Lv) < 1e-4
    box = {"title": "f(x)", "lines": ["%s (x < %s)" % (lcx((1, "x^2"), (1, "ax"), (c1, "")), num(t)), "%s (x ≥ %s)" % (lcx((b, "x"), (1, "a"), (c2, "")), num(t))]}
    ch, an = mcb(r, Lv, [a, t * t + c1, b * t + c2, Lv + a, -Lv, Lv + 1])
    return dict(type="mc", prompt="함수 f(x)가 아래와 같다. %s f(x)의 값이 존재할 때, 그 극한값은? (단, a는 상수이다.)" % L(num(t)), box=box, choices=ch, answer=an,
                why="좌극한 %s, 우극한 %s가 같아야 하므로 a = %d. 극한값은 %d." % (lcx((t * t + c1, ""), (t, "a")), lcx((b * t + c2, ""), (1, "a")), a, Lv),
                topic="극한값이 존재할 조건(좌극한 = 우극한)", level="중")


def q8(r):
    """함수의 극한의 대소 관계"""
    while True:
        p, q = r.choice([1, 2, 3, 4, 5, 6]), r.choice([1, 2, 3, 4, 5, 6])
        if p != q and gcd(p, q) == 1 or r.random() < 0.15 and p != q:
            break
    kind = r.choice(["2", "2", "1"])
    m = r.randint(-6, 3); n = m + r.randint(2, 7)
    c = r.choice([x for x in range(-5, 8) if x])
    ans = F(p, q)
    if kind == "2":
        lo, hi = lcx((p, "x^2"), (m, "")), lcx((p, "x^2"), (n, ""))
        den = lcx((q, "x^2"), (c, ""))
        g = lambda x, k: (p * x * x + k) / (q * x * x + c)
        how = "x^2"
    else:
        lo, hi = lcx((p, "x"), (m, "")), lcx((p, "x"), (n, ""))
        den = lcx((q, "x"), (c, ""))
        g = lambda x, k: (p * x + k) / (q * x + c)
        how = "x"
    # 검산: 아래·위 함수를 분모로 나눈 것의 극한이 모두 p/q (큰 x 에서 수치 확인) → 사이에 낀 f(x)/분모도 p/q
    for xx in (1e7, 1e8):
        assert abs(g(xx, m) - float(ans)) < 1e-4 and abs(g(xx, n) - float(ans)) < 1e-4
    ch, an = mcb(r, ans, [F(q, p), F(p), F(p + m, q + c) if q + c else F(p + 1, q), F(0), F(2 * p, q), F(p + n, q + c) if q + c else F(p, q + 1)])
    return dict(type="mc", prompt="함수 f(x)가 모든 양의 실수 x에 대하여 부등식 %s < f(x) < %s%s 만족시킬 때, %s [[f(x)/%s]]의 값은?" % (lo, hi, "를" if str(abs(n))[-1] in "2459" else "을", L("∞"), den),
                choices=ch, answer=an,
                why="x가 충분히 클 때 %s > 0이므로 각 변을 이 식으로 나누면 [[%s/%s]] < [[f(x)/%s]] < [[%s/%s]]. 양쪽 극한이 모두 %s이므로 구하는 극한값도 %s." % (den, lo, den, den, hi, den, plain(ans), plain(ans)),
                topic="함수의 극한의 대소 관계", level="중")


def s15(r):
    """극한의 성질: lim (f(x) − p)/(x − a) = L → lim f(x), lim ({f(x)}^2 − p^2)/(x^2 − a^2)"""
    while True:
        a = r.choice([-3, -2, -1, 1, 2, 3, 4])
        p = r.choice([x for x in range(-6, 9) if x])
        Lv = r.choice([x for x in range(-6, 9) if x])
        ans = F(Lv * p, a)
        if ans.denominator in (1, 2, 3) and abs(ans) != 1:
            break
    # 검산: 조건을 만족시키는 실제 함수 f(x) = p + L(x − a) + (x − a)^2 로 두 극한을 정확한 분수 계산으로 확인
    f = lambda x: p + Lv * (x - a) + (x - a) ** 2
    for h in (F(1, 10 ** 6), F(-1, 10 ** 6)):
        x = a + h
        assert abs((f(x) - p) / (x - a) - Lv) < F(1, 10 ** 5)
        assert abs((f(x) ** 2 - p * p) / (x * x - a * a) - ans) < F(1, 10 ** 3)
    assert f(F(a)) == p
    top = "f(x) %s" % sgn(-p)
    sq = "{f(x)}^2 − %d" % (p * p)
    den2 = "x^2 − %d" % (a * a)
    prompt = ("함수 f(x)가 %s [[%s/%s]] = %s을 만족시킬 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) %s f(x)의 값을 구하시오.\n(2) %s [[%s/%s]]의 값을 구하시오.") % (L(num(a)), top, xm(a), num(Lv), L(num(a)), L(num(a)), sq, den2)
    prompt = prompt.replace("= %s을 만족시킬 때" % num(Lv), "= %s일 때" % num(Lv))
    model = ("(1) %s (%s) = %s {[[%s/%s]] × (%s)} = %s × 0 = 0이므로 %s f(x) = %s.\n"
             "(2) [[%s/%s]] = [[%s/%s]] × [[f(x) %s/%s]]이고, x → %s일 때 f(x) %s → %s, %s → %s이므로 %s [[f(x) %s/%s]] = %s.\n따라서 구하는 값은 %s × %s = %s."
             % (L(num(a)), top, L(num(a)), top, xm(a), xm(a), P(Lv), L(num(a)), num(p),
                sq, den2, top, xm(a), sgn(p), xm(-a), num(a), sgn(p), num(2 * p), xm(-a), num(2 * a), L(num(a)), sgn(p), xm(-a), fsm(F(p, a)), P(Lv), fsp(F(p, a)), fsm(ans)))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (num(p), fsm(ans)), model=model, h=56,
                keyPoints=["분모 → 0이고 극한값이 존재하므로 분자 → 0", "%s f(x) = %s" % (L(num(a)), num(p)), "분자·분모를 인수분해하여 주어진 극한을 이용", "답 %s" % fsm(ans)],
                rubric=[{"text": "(1) x → %s일 때 분모 → 0이고 극한값이 존재하므로 분자 → 0임을 밝힘(극한의 성질로 보여도 됨)" % num(a), "points": 2},
                        {"text": "(1) %s f(x) = %s" % (L(num(a)), num(p)), "points": 2},
                        {"text": "(2) 분자를 (f(x) %s)(f(x) %s), 분모를 (%s)(%s)로 인수분해" % (sgn(-p), sgn(p), xm(a), xm(-a)), "points": 2},
                        {"text": "(2) %s [[f(x) %s/%s]] = %s 임을 구함" % (L(num(a)), sgn(p), xm(-a), fsm(F(p, a))), "points": 2},
                        {"text": "(2) 답 %s" % fsm(ans), "points": 2}],
                topic="함수의 극한에 대한 성질", level="상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
