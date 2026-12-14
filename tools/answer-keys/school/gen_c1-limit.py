#!/usr/bin/env python3
"""미적1-01 함수의 극한과 연속 (c1-limit) ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 16).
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

META = dict(unit="c1-limit", tag="미적1-01", title="함수의 극한과 연속", grade="미적분1")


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


def q7(r):
    while True:
        t = r.choice([-1, 1, 2, -2])
        a, b = r.randint(-4, 4), r.choice([x for x in range(-4, 5) if x])
        c = t * t + a * t - b * t
        if abs(c) <= 12:
            break
    x0 = t + 1 if t + 1 != 0 else t + 2
    V = b * x0 + c
    f = lambda x: x * x + a * x if x < t else b * x + c
    # 연속 확인 + (a, b) 가 하나뿐인지 전수
    sols = [(aa, bb) for aa in range(-20, 21) for bb in range(-20, 21) if t * t + aa * t == bb * t + c and bb * x0 + c == V]
    assert sols == [(a, b)]
    ans = a + b
    ch, an = mcb(r, ans, [a - b, -a + b, ans + 1, ans - 1, b])
    prompt = "함수 f(x)가 <보기>와 같다. 함수 f(x)가 실수 전체의 집합에서 연속이고 f(%s) = %d일 때, 두 상수 a, b에 대하여 a + b의 값은?" % (num(x0), V)
    box = {"title": "f(x)", "lines": ["x^2 + ax (x < %s)" % num(t), ("bx %s (x ≥ %s)" % (sgn(c), num(t))).replace("bx + 0 ", "bx ").replace("bx − 0 ", "bx ")]}
    prompt = prompt.replace("<보기>와 같다", "아래와 같다")
    return dict(type="mc", prompt=prompt, box=box, choices=ch, answer=an,
                why="f(%s) = %d에서 b = %d. x = %s에서 연속이려면 %d %s %sa = %d %s이므로 a = %d. a + b = %d." % (
                    num(x0), V, b, num(t), t * t, "+" if t > 0 else "−", "" if abs(t) == 1 else abs(t), b * t, sgn(c), a, ans),
                topic="함수의 연속", level="중")


def q8(r):
    while True:
        p, q = r.randint(1, 5), r.randint(-12, 12)
        f = lambda x: x ** 3 + p * x + q
        ks = [k for k in range(-4, 4) if f(k) * f(k + 1) < 0]
        if len(ks) == 1 and all(f(k) != 0 for k in range(-6, 7)):
            break
    k0 = ks[0]
    lo = r.randint(k0 - 4, k0)
    lo = max(min(lo, k0), k0 - 4)
    opts = ["(%s, %s)" % (num(k), num(k + 1)) for k in range(lo, lo + 5)]
    # 단조증가(p > 0)라 실근은 하나뿐 → 부호가 바뀌는 구간만 답
    assert sum(1 for k in range(lo, lo + 5) if f(k) * f(k + 1) < 0) == 1
    key = "(%s, %s)" % (num(k0), num(k0 + 1))
    ch = opts
    an = str(opts.index(key) + 1)
    return dict(type="mc", prompt="방정식 x^3 %s %s = 0의 실근이 존재하는 구간을 사잇값 정리를 이용하여 찾을 때, 다음 중 이 방정식의 실근이 존재하는 열린구간은?" % (
        sgn(p).replace("+ 1", "+ ") + "x" if p == 1 else sgn(p) + "x", sgn(q)),
                choices=ch, answer=an,
                why="f(x) = x^3 + %sx %s에서 f(%s) = %d, f(%s) = %d이므로 f(%s)f(%s) < 0(x^3 + %sx는 증가하므로 실근은 하나)." % ("" if p == 1 else p, sgn(q), num(k0), f(k0), num(k0 + 1), f(k0 + 1), num(k0), num(k0 + 1), "" if p == 1 else p),
                topic="사잇값 정리", level="중")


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


def s15(r):
    """불연속 두 점 + 이차함수 곱이 연속"""
    while True:
        t1, t2 = sorted(r.sample([-2, -1, 1, 2, 3], 2))
        u, v, w = r.randint(-3, 3), r.randint(-3, 5), r.randint(-4, 3)
        f = lambda x: x + u if x < t1 else (-x + v if x < t2 else x + w)
        jl1, jr1 = t1 + u, -t1 + v
        jl2, jr2 = -t2 + v, t2 + w
        if jl1 != jr1 and jl2 != jr2:
            break
    c = r.choice([x for x in range(-3, 5) if x not in (t1, t2)])
    A, B = -(t1 + t2), t1 * t2
    g = lambda x: x * x + A * x + B
    # 전수: x^2 + ax + b 중 f(x)g(x)가 t1, t2에서 연속인 것
    ok = []
    for aa in range(-15, 16):
        for bb in range(-15, 16):
            gg = lambda x: x * x + aa * x + bb
            if all(jl * gg(t) == jr * gg(t) == f(t) * gg(t) for t, jl, jr in ((t1, jl1, jr1), (t2, jl2, jr2))):
                ok.append((aa, bb))
    assert ok == [(A, B)]
    assert f(t1) == jr1 and f(t2) == jr2
    ans = g(c)
    fx = "f(x)"
    box = {"title": "f(x)", "lines": ["%s (x < %s)" % (lin(1, u), num(t1)), "%s (%s ≤ x < %s)" % (lin(-1, v), num(t1), num(t2)), "%s (x ≥ %s)" % (lin(1, w), num(t2))]}
    prompt = ("아래 함수 %s와 최고차항의 계수가 1인 이차함수 g(x)에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) %s f(x), %s f(x), f(%s)의 값을 각각 구하고, 함수 f(x)가 x = %s에서 연속인지 판단하시오.\n"
              "(2) 함수 f(x)g(x)가 실수 전체의 집합에서 연속일 때, g(%s)의 값을 구하시오.") % (fx, L(num(t1) + "−"), L(num(t1) + "+"), num(t1), num(t1), num(c))
    return dict(type="essay", prompt=prompt, box=box, answer="(1) %d, %d, %d, 불연속 (2) %d" % (jl1, jr1, jr1, ans), h=54,
                model="(1) 좌극한 %d, 우극한 %d, f(%s) = %d. 좌극한 ≠ 우극한이므로 극한이 없어 불연속. (2) x = %s, %s에서 f(x)g(x)가 연속이려면 (좌극한 − 우극한) × g(t) = 0, 즉 g(%s) = g(%s) = 0. g(x) = (%s)(%s)이므로 g(%s) = %d." % (
                    jl1, jr1, num(t1), jr1, num(t1), num(t2), num(t1), num(t2), xm(t1), xm(t2), num(c), ans),
                keyPoints=["좌극한 %d, 우극한 %d, f(%s) = %d" % (jl1, jr1, num(t1), jr1), "불연속", "g(%s) = g(%s) = 0" % (num(t1), num(t2)), "답 %d" % ans],
                rubric=[{"text": "(1) 좌극한 %d, 우극한 %d, 함숫값 %d 을 구함" % (jl1, jr1, jr1), "points": 3},
                        {"text": "(1) 좌극한 ≠ 우극한 이므로 x = %s 에서 불연속" % num(t1), "points": 1},
                        {"text": "x = %s, %s 에서의 연속 조건으로 g(%s) = g(%s) = 0 을 이끌어 냄" % (num(t1), num(t2), num(t1), num(t2)), "points": 4},
                        {"text": "(2) g(%s) = %d" % (num(c), ans), "points": 2}],
                topic="곱의 연속", level="상")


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


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
