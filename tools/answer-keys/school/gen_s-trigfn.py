#!/usr/bin/env python3
"""대수-04 「삼각함수의 그래프」(s-trigfn) ③ 응용·심화 — 학교 시험형 20회분 생성기 (2층 T팀, 2026-12-18).
범위: sin·cos·tan 그래프, 주기·최댓값·최솟값, y = a sin(bx + c) + d 꼴, 평행이동·대칭, 2nπ+θ·−θ·π±θ·π/2±θ 의 삼각함수, 그래프로 크기 비교·교점 개수.
3·5·6·8·9·11·12·16번은 옛 s-trig(삼각함수 전체) ③의 그래프·성질 문항(검수 통과본)을 그대로 옮겼다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math
import sympy as sp
from trig_tlib import mc, mc_str, mc_sorted, kset, _mc_common, num, pis, pplain, pacc, ang, jo, cst, coef, M, SETS, QN, TRIG, TRIGD, parts, xshow, xplain

META = dict(unit="s-trigfn", tag="대수-04", title="삼각함수의 그래프", grade="대수")

SIN6 = {0: F(0), 1: F(1, 2), 3: F(1), 5: F(1, 2), 6: F(0), 7: F(-1, 2), 9: F(-1), 11: F(-1, 2)}      # sin(kπ/6), 유리수인 것만
COS6 = {0: F(1), 2: F(1, 2), 3: F(0), 4: F(-1, 2), 6: F(-1), 8: F(-1, 2), 9: F(0), 10: F(1, 2)}       # cos(kπ/6)


def sin6(k):
    return SIN6.get(k % 12)


def cos6(k):
    return COS6.get(k % 12)


def q6(r):
    while True:
        k1 = r.choice([k for k in list(range(7, 31)) + list(range(-23, -6)) if sin6(k) is not None and k % 6])
        k2 = r.choice([k for k in list(range(4, 20)) + list(range(-14, -3)) if k % 3])
        k3 = r.choice([k for k in list(range(5, 22)) + list(range(-17, -4)) if k % 2])
        v1, v2, v3 = sin6(k1), cos6(2 * k2), (F(1) if k3 % 4 == 1 else F(-1))
        ans = v1 + v2 + v3
        assert math.isclose(math.sin(k1 * math.pi / 6) + math.cos(k2 * math.pi / 3) + math.tan(k3 * math.pi / 4), float(ans), abs_tol=1e-9)
        wrong = [-v1 + v2 + v3, v1 - v2 + v3, v1 + v2 - v3, -v1 - v2 + v3, -ans]
        if len({ans, *wrong}) >= 5:
            break
    ch, an = mc(r, ans, wrong, fmt=num)
    def ang(c):
        s = pis(c)
        return "(%s)" % s if s.startswith(M) else s
    prompt = "sin %s + cos %s + tan %s의 값은?" % (ang(F(k1, 6)), ang(F(k2, 3)), ang(F(k3, 4)))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="주기를 이용해 작은 각으로 바꾸면 차례로 %s, %s, %s이므로 합은 %s." % (plain(v1), plain(v2), plain(v3), plain(ans)),
                topic="삼각함수의 성질(일반각)", level="중")


def q7(r):
    fn = r.choice(["sin", "cos"])
    a = r.choice([-3, -2, 2, 3, 4])
    b = r.choice([1, 2, 3, 4])
    d = r.randint(-3, 3)
    T = F(2, b)
    f_str = "f(x) = %s %s%s" % (coef(a, fn), "x" if b == 1 else "%dx" % b, cst(d))
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    wT = F(1, b) if (b == 1 or r.random() < 0.5) else F(2 * b)
    assert wT != T
    st1 = "함수 f(x)의 주기는 %s이다." % pis(T if truth[0] else wT)
    mn = d - abs(a)
    st2 = "함수 f(x)의 최솟값은 %s이다." % num(mn if truth[1] else d + abs(a))
    tbl = SIN6 if fn == "sin" else COS6
    k = r.choice([k for k in range(1, 12) if k % 12 in tbl])
    val = tbl[k % 12]
    x0 = F(k, 6 * b)
    v = a * val + d
    vf = (-a * val + d) if val != 0 else d + a
    assert vf != v
    st3 = "f(%s) = %s이다." % (pis(x0), num(v if truth[2] else vf))
    # 실제 계산 검산
    ff = (math.sin if fn == "sin" else math.cos)
    assert math.isclose(a * ff(b * float(x0) * math.pi) + d, float(v), abs_tol=1e-9)
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="함수 %s에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % f_str,
                box={"title": "보기", "lines": ["ㄱ. " + st1, "ㄴ. " + st2, "ㄷ. " + st3]}, choices=opts, answer=str(opts.index(key) + 1),
                why="주기 [[2π/%d]] = %s, 최솟값 %d − %d = %d, f(%s) = %s." % (b, pplain(T), d, abs(a), mn, pplain(x0), plain(v)),
                topic="삼각함수의 그래프와 성질", level="중")


def graph_svg(fn, a, b, c):
    T = 2 * math.pi / b
    Mv, mv = a + c, -a + c
    ylo, yhi = min(mv, 0) - 0.7, max(Mv, 0) + 0.7
    W, H = 230, 120
    x0, x1 = 22, 214
    sx = (x1 - x0) / (1.2 * T)
    sy = (H - 16) / (yhi - ylo)
    X = lambda x: x0 + x * sx
    Y = lambda y: 8 + (yhi - y) * sy
    f = (math.sin if fn == "sin" else math.cos)
    pts = " ".join("%.1f,%.1f" % (X(i * 1.2 * T / 160), Y(a * f(b * i * 1.2 * T / 160) + c)) for i in range(161))
    lab = lambda v: plain(v).replace("-", "−")
    Tc = F(2, b)
    tl = pplain(Tc).replace("-", "−")
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11">' % (W, H, W, H),
         '<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#000"/>' % (x0 - 6, Y(0), W - 4, Y(0)),
         '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000"/>' % (x0, H - 2, x0, 2),
         '<text x="%d" y="%.1f">x</text><text x="%d" y="10">y</text>' % (W - 10, Y(0) - 3, x0 + 4),
         '<text x="%d" y="%.1f">O</text>' % (x0 - 11, Y(0) + 11),
         '<polyline fill="none" stroke="#000" stroke-width="1.3" points="%s"/>' % pts]
    for v in (Mv, mv):
        s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#000" stroke-dasharray="3,3" stroke-width=".7"/>' % (x0, Y(v), x1, Y(v)))
        s.append('<text x="%d" y="%.1f" text-anchor="end">%s</text>' % (x0 - 3, Y(v) + 4, lab(v)))
    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-dasharray="3,3" stroke-width=".7"/>' % (X(T), Y(a * f(b * T) + c), X(T), Y(0)))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (X(T) + 2, Y(0) + (12 if Mv + mv >= 0 or Y(0) < H - 14 else -4), tl))
    s.append("</svg>")
    return "".join(s)


def q8(r):
    fn = r.choice(["sin", "cos"])
    a = r.randint(1, 4)
    b = r.randint(1, 4)
    c = r.choice([x for x in range(-3, 4) if abs(x) != a])
    Mv, mv = a + c, c - a
    ans = a + b + c
    # 그래프 표본으로 최대·최소·주기 검산
    f = (math.sin if fn == "sin" else math.cos)
    ys = [a * f(b * i * 2 * math.pi / 3600) + c for i in range(3601)]
    assert math.isclose(max(ys), Mv) and math.isclose(min(ys), mv)
    ch, an = mc(r, ans, [(Mv - mv) + b + c, a + F(1, b) + c, a + 2 * b + c, a + b - c, a + b + Mv], fmt=num)
    prompt = ("함수 y = a %s bx + c의 그래프가 그림과 같이 최댓값 %s, 최솟값 %s 갖고 주기가 %s일 때, 세 양수 또는 상수 a, b, c에 대하여 a + b + c의 값은? (단, a > 0, b > 0)" % (fn, num(Mv), jo(num(mv), "을"), pis(F(2, b))))
    prompt = prompt.replace("세 양수 또는 상수 a, b, c", "상수 a, b, c")
    return dict(type="mc", prompt=prompt, figure=graph_svg(fn, a, b, c), choices=ch, answer=an,
                why="a = [[%s − (%s)/2]] = %d, c = [[%s + (%s)/2]] = %s, 주기 [[2π/b]] = %s에서 b = %d. a + b + c = %d." % (
                    num(Mv), num(mv), a, num(Mv), num(mv), num(c), pplain(F(2, b)), b, ans),
                topic="그래프에서 삼각함수 결정", level="중")


def q9(r):
    kind = r.choice(["sin", "cos"])
    while True:
        a = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        b = r.randint(-3, 3)
        g = lambda t: -t * t + a * t + 1 + b
        tv = F(a, 2)
        Mx = g(tv) if abs(tv) <= 1 else max(g(F(1)), g(F(-1)))
        mn = min(g(F(1)), g(F(-1)))
        if Mx != mn:
            break
    # 실수 표본으로 검산
    other = "cos" if kind == "sin" else "sin"
    f = lambda x: (math.sin(x) ** 2 + a * math.cos(x) + b) if kind == "sin" else (math.cos(x) ** 2 + a * math.sin(x) + b)
    ys = [f(i * 2 * math.pi / 7200) for i in range(7201)]
    assert math.isclose(max(ys), float(Mx), abs_tol=1e-6) and math.isclose(min(ys), float(mn), abs_tol=1e-6)
    ch, an = mc(r, mn, [Mx - 2 * abs(a), mn + 1, mn - 1, g(-tv), -Mx, mn + 2], fmt=num)
    prompt = "함수 y = %s^2 x %s %s x + k의 최댓값이 %s일 때, 최솟값은? (단, k는 상수이다.)" % (kind, "+" if a > 0 else "−", (str(abs(a)) if abs(a) != 1 else "") + other, num(Mx))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%s x = t (−1 ≤ t ≤ 1)로 놓으면 y = −t^2 %s %st + %s. 최댓값에서 k = %d, 최솟값 %s." % (
                    other, "+" if a > 0 else "−", str(abs(a)) if abs(a) != 1 else "", "1 + k", b, plain(mn)),
                topic="삼각함수의 최대·최소(치환)", level="중상")


def q10(r):
    while True:
        b = r.choice([1, 2, 3, 4])
        a = r.choice([-3, -2, -1, 1, 2, 3])
        c = r.randint(-3, 4)
        v, w = a + c, -a + c
        break
    x0 = F(1, 4 * b)
    T = F(1, b)
    f = lambda x: a * math.tan(b * x) + c
    assert math.isclose(f(float(x0) * math.pi), v, abs_tol=1e-9) and math.isclose(f(-float(x0) * math.pi), w, abs_tol=1e-9)
    ans = a + b + c
    ch, an = mc(r, ans, [a + c + 2 * b, -a + b + c, a + F(1, b) + c, a + b, b + c], fmt=num)
    prompt = "함수 f(x) = a tan bx + c의 주기가 %s이고 f(%s) = %s, f(−%s) = %s일 때, a + b + c의 값은? (단, a, b, c는 상수이고 b > 0)" % (
        pis(T), pis(x0), num(v), pis(x0), num(w))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="주기 [[π/b]] = %s에서 b = %d. f(%s) = a + c = %d, f(−%s) = −a + c = %d → a = %d, c = %d. 합 %d." % (pplain(T), b, pplain(x0), v, pplain(x0), w, a, c, ans),
                topic="탄젠트함수의 그래프", level="중상")


def q11(r):
    fn = r.choice(["sin", "cos"])
    d = r.choice([1, 2, 3, 5, 6, 9, 10, 15])
    rng = r.choice(["in", "0to90", "dto90"])
    if rng == "in":
        ks = range(1, 90 // d)
    elif rng == "0to90":
        ks = range(0, 90 // d + 1)
    else:
        ks = range(1, 90 // d + 1)
    angles = [k * d for k in ks]
    # 짝짓기로 정확한 값: sin^2θ + sin^2(90°−θ) = 1
    def exact(angles):
        S = F(0); rest = sorted(angles)
        used = set()
        for t in rest:
            if t in used:
                continue
            u = 90 - t
            if u != t and u in rest:
                S += 1; used |= {t, u}
            elif u == t:
                S += F(1, 2); used.add(t)
            else:
                v = F(1) if (t == 90) == (fn == "sin") else F(0)
                if t not in (0, 90):
                    raise ValueError
                S += v; used.add(t)
        return S
    ans = exact(angles)
    real = sum((math.sin if fn == "sin" else math.cos)(math.radians(t)) ** 2 for t in angles)
    assert math.isclose(real, float(ans), abs_tol=1e-9)
    n = len(angles)
    ch, an = mc(r, ans, [F(n), F(n + 1, 2), F(n - 1, 2), ans + 1, ans - F(1, 2)], lo=0)
    seq = "%s^2 %d° + %s^2 %d° + %s^2 %d° + ⋯ + %s^2 %d°" % (fn, angles[0], fn, angles[1], fn, angles[2], fn, angles[-1])
    return dict(type="mc", prompt="%s의 값은?" % seq, choices=ch, answer=an,
                why="%s(90° − θ) = %s θ이므로 %s^2 θ + %s^2 (90° − θ) = 1을 이용해 짝을 지으면 %s." % (fn, "cos" if fn == "sin" else "sin", fn, fn, plain(ans)),
                topic="삼각함수의 성질(모의고사 변형)", level="상")


def q12(r):
    fn = r.choice(["sin", "cos"])
    b = r.choice([1, 2, 3])
    P = r.choice([1, 2]) if b == 1 else r.choice([1, 2, 3])
    sign = r.choice([1, -1])
    kv = r.choice([F(1, 3), F(2, 5), F(1, 4), F(3, 4), F(2, 3), F(3, 5)])
    k = sign * kv
    T = F(2, b)
    # 0 ≤ x < P·T 에서 f(bx) = k 의 해: 주기마다 대칭축
    if fn == "sin":
        ax = F(1, 2 * b) if sign > 0 else F(3, 2 * b)
    else:
        ax = F(1, b)
    ans = sum(2 * (ax + j * T) for j in range(P))
    # 수치 검산
    f = (math.sin if fn == "sin" else math.cos)
    xs = []
    N = 199993
    L = float(P * T) * math.pi
    prev = f(0) - float(k)
    for i in range(1, N + 1):
        x = L * i / N
        cur = f(b * x) - float(k)
        if prev == 0 or prev * cur < 0:
            # 이분법
            lo, hi = L * (i - 1) / N, x
            for _ in range(60):
                mid = (lo + hi) / 2
                if (f(b * lo) - float(k)) * (f(b * mid) - float(k)) <= 0:
                    hi = mid
                else:
                    lo = mid
            xs.append((lo + hi) / 2)
        prev = cur
    assert len(xs) == 2 * P and math.isclose(sum(xs) / math.pi, float(ans), abs_tol=1e-6), (xs, ans)
    end = P * T
    wrong = [ans / 2, ans + T, ans - T / 2, 2 * ans, sum(2 * (F(1, 2 * b) * (3 if sign > 0 else 1) + j * T) for j in range(P)) if fn == "sin" else ans + F(1, 2 * b)]
    ch, an = mc(r, ans, wrong, fmt=pis, lo=0)
    fx = "y = %s %s" % (fn, "x" if b == 1 else "%dx" % b)
    prompt = "0 ≤ x < %s에서 함수 %s의 그래프와 직선 y = %s 만나는 모든 점의 x좌표의 합은?" % (pis(end), fx, jo(num(k), "이"))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="한 주기 안의 두 교점은 직선 x = %s(+ 주기의 배수)에 대하여 대칭이므로 두 x좌표의 합은 2 × (대칭축). 모두 더하면 %s." % (pplain(ax), pplain(ans)),
                topic="삼각함수의 그래프의 대칭성(모의고사 변형)", level="상")


def s16(r):
    fn, T = r.choice([("cos", 3), ("cos", 4), ("cos", 6), ("sin", 4), ("cos", 6), ("cos", 3)])
    a = r.randint(1, 4)
    c = r.randint(-2, 4)
    N = r.randint(10, 30)
    b = F(2, T)
    Mv, mv = a + c, c - a
    if fn == "cos":
        tb = {3: [F(1), F(-1, 2), F(-1, 2)], 4: [F(1), F(0), F(-1), F(0)], 6: [F(1), F(1, 2), F(-1, 2), F(-1), F(-1, 2), F(1, 2)]}[T]
    else:
        tb = [F(0), F(1), F(0), F(-1)]
    vals = [a * tb[j % T] + c for j in range(1, N + 1)]
    ans = sum(vals)
    ff = math.cos if fn == "cos" else math.sin
    assert math.isclose(sum(a * ff(float(b) * math.pi * j) + c for j in range(1, N + 1)), float(ans), abs_tol=1e-9)
    assert sum(tb) == 0
    q, rem = divmod(N, T)
    part = sum(vals[:rem]) if rem else F(0)
    per = sum(vals[:T])
    assert per == T * c and ans == q * per + part
    par = lambda x: "(%s)" % num(x) if x < 0 else num(x)
    split = "%d = %d × %d" % (N, T, q) + ("" if rem == 0 else " + %d" % rem)
    calc = "%d × %s" % (q, par(per)) + ("" if rem == 0 or part == 0 else " + %s" % par(part))
    bpi = "[[%dπ/%d]]" % (b.numerator, b.denominator) if b.numerator > 1 else "[[π/%d]]" % b.denominator
    prompt = ("함수 f(x) = a %s bπx + c의 최댓값이 %s, 최솟값이 %s이고 주기가 %d이다. 다음 물음에 답하시오. (단, a > 0, b > 0) (풀이 과정을 쓰시오.)\n"
              "(1) 상수 a, b, c의 값을 구하시오.\n(2) f(1) + f(2) + f(3) + ⋯ + f(%d)의 값을 구하시오.") % (fn, num(Mv), num(mv), T, N)
    fstr = "%s %s %sx%s" % (str(a) if a > 1 else "", fn, bpi, cst(c))
    first = ", ".join("f(%d) = %s" % (j, plain(vals[j - 1])) for j in range(1, T + 1))
    model = ("(1) a = [[(%s) − (%s)/2]] = %d, c = [[(%s) + (%s)/2]] = %d, 주기 [[2π/bπ]] = %d에서 b = %s. f(x) = %s. "
             "(2) 주기가 %d이므로 %s이고 한 주기의 합은 %s. %s이므로 합은 %s = %s.") % (
        num(Mv), num(mv), a, num(Mv), num(mv), c, T, plain(b), fstr.strip(), T, first, num(per), split, calc, num(ans))
    return dict(type="essay", prompt=prompt, answer="(1) a = %d, b = %s, c = %d (2) %s" % (a, plain(b), c, plain(ans)), h=72, model=model,
                keyPoints=["a = %d, b = %s, c = %d" % (a, plain(b), c), "주기 %d마다 같은 값" % T, "한 주기 합 %s" % plain(per), "답 %s" % plain(ans)],
                rubric=[{"text": "(1) a = %d" % a, "points": 2}, {"text": "(1) b = %s" % plain(b), "points": 2}, {"text": "(1) c = %d" % c, "points": 2},
                        {"text": "(2) f(1)부터 f(%d)까지 한 주기의 값을 구하고 그 합이 %s임을 보임" % (T, num(per)), "points": 3},
                        {"text": "(2) 주기성을 이용함 (%s)" % split, "points": 3},
                        {"text": "(2) 답 %s" % plain(ans), "points": 2}],
                topic="삼각함수의 주기성과 함숫값의 합", level="최상")




# ------------------------------------------------------------------ 12/18 새 문항
def argx(b, c=F(0)):
    """bx + cπ → '3x', '[[x/2]]', '(2x − [[π/3]])'"""
    b, c = F(b), F(c)
    if b == 1:
        s = "x"
    elif b.denominator == 1:
        s = "%dx" % b.numerator
    elif b.numerator == 1:
        s = "[[x/%d]]" % b.denominator
    else:
        s = "[[%dx/%d]]" % (b.numerator, b.denominator)
    if c == 0:
        return " " + s
    return "(%s %s %s)" % (s, "+" if c > 0 else M, pis(abs(c)))


def fexpr(fn, a, b, c=F(0), d=0):
    return coef(a, fn) + argx(b, c) + cst(d)


def period(fn, b):
    return (F(1) if fn == "tan" else F(2)) / F(b)


def n1(r):
    """주기가 가장 큰(작은) 것"""
    while True:
        fs_ = []
        for _ in range(5):
            fn = r.choice(["sin", "cos", "tan"])
            b = r.choice([F(1), F(2), F(3), F(4), F(1, 2), F(1, 3), F(2, 3), F(3, 2)])
            a = r.choice([1, 2, 3, -1, -2])
            c = r.choice([F(0), F(0), F(1, 3), F(-1, 4), F(1, 6)])
            d = r.choice([0, 0, 1, -2, 3])
            fs_.append((fn, a, b, c, d))
        ps = [period(f[0], f[2]) for f in fs_]
        if len(set(ps)) == 5:
            break
    big = r.random() < 0.5
    tgt = max(ps) if big else min(ps)
    i = ps.index(tgt)
    shown = ["y = " + fexpr(*f) for f in fs_]
    ch, an = mc_str(r, shown[i], [s for j, s in enumerate(shown) if j != i])
    return dict(type="mc", prompt="다음 함수 중 주기가 가장 %s 것은?" % ("큰" if big else "작은"), choices=ch, answer=an,
                why="y = a sin(bx + c) + d, y = a cos(bx + c) + d의 주기는 [[2π/|b|]], y = a tan(bx + c) + d의 주기는 [[π/|b|]]. 주기: %s." % (
                    ", ".join(pplain(dict(zip(shown, ps))[c]) for c in ch)), topic="삼각함수의 주기", level="하")


SH = ["−θ", "π − θ", "π + θ", "[[π/2]] − θ", "[[π/2]] + θ", "2π − θ", "2π + θ"]
SHX = {"−θ": lambda t: -t, "π − θ": lambda t: sp.pi - t, "π + θ": lambda t: sp.pi + t, "[[π/2]] − θ": lambda t: sp.pi / 2 - t,
       "[[π/2]] + θ": lambda t: sp.pi / 2 + t, "2π − θ": lambda t: 2 * sp.pi - t, "2π + θ": lambda t: 2 * sp.pi + t}
NAME = {"s": "sinθ", "c": "cosθ"}


def lin2(v):
    out = ""
    for k, c in zip("sc", v):
        if c == 0:
            continue
        body = ("" if abs(c) == 1 else str(abs(c))) + NAME[k]
        out = (out + (" − " if c < 0 else " + ") + body) if out else ((M if c < 0 else "") + body)
    return out or "0"


def n2(r):
    th = sp.Symbol("θ")
    while True:
        terms = [(r.choice(["sin", "cos"]), sh, r.choice([1, -1]) if i else 1) for i, sh in enumerate(r.sample(SH[:6], 3))]
        tot = 0
        vecs = []
        for fn, sh, sg in terms:
            e = sp.expand(sp.expand_trig({"sin": sp.sin, "cos": sp.cos}[fn](SHX[sh](th))))
            v = (int(e.coeff(sp.sin(th))), int(e.coeff(sp.cos(th))))
            assert sp.simplify(e - v[0] * sp.sin(th) - v[1] * sp.cos(th)) == 0
            vecs.append(v)
            tot += sg * e
        ans = (sum(sg * v[0] for (_, _, sg), v in zip(terms, vecs)), sum(sg * v[1] for (_, _, sg), v in zip(terms, vecs)))
        wrong = []
        for flips in [(a, b, c) for a in (1, -1) for b in (1, -1) for c in (1, -1)]:
            w = (sum(f * sg * v[0] for f, (_, _, sg), v in zip(flips, terms, vecs)), sum(f * sg * v[1] for f, (_, _, sg), v in zip(flips, terms, vecs)))
            if w != ans and w not in wrong:
                wrong.append(w)
        if len(wrong) >= 4:
            break
    r.shuffle(wrong)
    expr = ""
    for fn, sh, sg in terms:
        t = "%s(%s)" % (fn, sh)
        expr = (expr + (" − " if sg < 0 else " + ") + t) if expr else t
    ch, an = mc_str(r, lin2(ans), [lin2(w) for w in wrong])
    return dict(type="mc", prompt="%s를 간단히 하면?" % expr, choices=ch, answer=an,
                why="각각 %s이므로 정리하면 %s." % (", ".join("%s(%s) = %s" % (fn, sh, lin2(v)) for (fn, sh, _), v in zip(terms, vecs)), lin2(ans)),
                topic="삼각함수의 성질", level="하")


RATS = {"sin": [F(k, 6) for k in (0, 1, 3, 5, 6, 7, 9, 11)], "cos": [F(k, 6) for k in (0, 2, 3, 4, 6, 8, 9, 10)]}


def ratval(e):
    c, s = parts(e)
    return c if s == 1 else None


def n3(r):
    """평행이동한 그래프 위의 점"""
    while True:
        fn = r.choice(["sin", "cos"])
        a = r.choice([1, 2, 3, 4, -2, -3])
        b = r.choice([1, 2, 3])
        p = r.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(-1, 6), F(-1, 3), F(2, 3)])
        n = r.choice([-3, -2, -1, 1, 2, 3])
        u = r.choice(RATS[fn])
        x0 = p + u / b
        if not (0 < x0 <= 2) or x0 == p:
            continue
        ans = a * ratval(TRIG(fn, u)) + n
        wrong = []
        for uu in (b * (x0 + p), b * x0 - p, b * x0, u + F(1, 2), u + 1):
            try:
                vv = ratval(TRIG(fn, uu))
            except AssertionError:
                vv = None
            if vv is not None:
                wrong.append(a * vv + n)
        wrong += [ans - 2 * n, -ans]
        break
    xx = float(x0) * math.pi
    ff = math.sin if fn == "sin" else math.cos
    assert math.isclose(a * ff(b * (xx - float(p) * math.pi)) + n, float(ans), abs_tol=1e-9)
    ch, an = mc(r, ans, wrong, fmt=num)
    dirx = pis(p) if p > 0 else pis(p)
    prompt = "함수 y = %s의 그래프를 x축의 방향으로 %s만큼, y축의 방향으로 %s만큼 평행이동한 그래프가 점 (%s, k)를 지날 때, k의 값은?" % (
        fexpr(fn, a, b), dirx, num(n), pis(x0))
    shifted = "%s(%s(x %s %s))" % (coef(a, fn), "" if b == 1 else str(b), M if p > 0 else "+", pis(abs(p))) if b != 1 else "%s(x %s %s)" % (coef(a, fn), M if p > 0 else "+", pis(abs(p)))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="평행이동한 그래프는 y = %s%s. x = %s 대입하면 k = %s %s(%s)%s = %s." % (shifted, cst(n), jo(pplain(x0), "을"), a, fn, pplain(u), cst(n), plain(ans)),
                topic="삼각함수의 그래프의 평행이동", level="중")


def acute_form(fn, d):
    """fn(d°) → (부호, 예각 e) : fn(d°) = 부호 × sin(e°)"""
    d %= 360
    v = math.sin(math.radians(d)) if fn == "sin" else math.cos(math.radians(d))
    e = math.degrees(math.asin(abs(v)))
    return (1 if v > 0 else -1), round(e)


def n4(r):
    while True:
        ds = r.sample([x for x in range(95, 355, 5) if x % 90 and x % 45], 3)
        fns = [r.choice(["sin", "cos"]) for _ in range(3)]
        vals = [math.sin(math.radians(d)) if f == "sin" else math.cos(math.radians(d)) for f, d in zip(fns, ds)]
        if min(abs(x - y) for x, y in itertools.combinations(vals, 2)) > 0.04:
            break
    order = sorted(range(3), key=lambda i: vals[i])
    lab = "abc"
    ans = " < ".join(lab[i] for i in order)
    perms = [" < ".join(p) for p in itertools.permutations(lab)]
    wrong = [p for p in perms if p != ans]
    r.shuffle(wrong)
    ch, an = mc_str(r, ans, wrong)
    defs = ", ".join("%s = %s %d°" % (lab[i], fns[i], ds[i]) for i in range(3))
    red = []
    for i in range(3):
        sg, e = acute_form(fns[i], ds[i])
        red.append("%s = %s%s %d°" % (lab[i], "" if sg > 0 else "−", "sin", e))
    return dict(type="mc", prompt="세 수 %s의 대소 관계로 옳은 것은?" % defs, choices=ch, answer=an,
                why="삼각함수의 성질로 0° ~ 90°의 사인값으로 바꾸면 %s. y = sin x는 0° ~ 90°에서 증가하므로 %s." % (", ".join(red), ans),
                topic="삼각함수의 그래프와 대소 비교", level="중")


import itertools


def f0(kind, b, x):
    """끝점에서 두 함수 값이 같은지 (정확한 값)"""
    X = sp.pi * sp.Rational(x.numerator, x.denominator)
    e = (sp.sin(b * X) - sp.cos(X)) if kind == "sc" else (sp.cos(b * X) - sp.sin(X))
    return sp.simplify(e) == 0


def n5(r):
    """y = sin bx 와 y = cos x (또는 y = cos bx 와 y = sin x) 의 교점 개수"""
    kind = r.choice(["sc", "cs"])
    b = r.choice([2, 3, 4, 5, 6])
    L = r.choice([F(1), F(2), F(3, 2)])
    if any(f0(kind, b, x) for x in (F(0), L)):       # 끝점이 교점이면 다시
        return n5(r)
    fams = (set(), set())
    for n in range(-30, 31):
        if kind == "sc":
            fam = [F(1, 2) + 2 * n]
            xs = [fam[0] / (b + 1), fam[0] / (b - 1)]
        else:
            xs = [(F(1, 2) + 2 * n) / (b + 1), (F(-1, 2) + 2 * n) / (b - 1)]
        for j, x in enumerate(xs):
            if 0 <= x <= L:
                fams[j].add(x)
    if fams[0] & fams[1]:       # 두 갈래가 겹치는 점 = 두 그래프가 접하는 점 → 피한다
        return n5(r)
    sols = fams[0] | fams[1]
    # 두 갈래가 겹치는(접하는) 점이 없는지 확인 + 수치 검산
    f = (lambda x: math.sin(b * x) - math.cos(x)) if kind == "sc" else (lambda x: math.cos(b * x) - math.sin(x))
    for x in sols:
        assert abs(f(float(x) * math.pi)) < 1e-9
    N = 199993
    cnt = sum(1 for i in range(N) if f(float(L) * math.pi * i / N) * f(float(L) * math.pi * (i + 1) / N) < 0)
    assert cnt == len(sols), (cnt, sols)
    ans = len(sols)
    ch, an = mc(r, ans, [ans - 1, ans + 1, ans - 2, ans + 2, 2 * b, b + 1], lo=0)
    g1, g2 = ("y = sin %dx" % b, "y = cos x") if kind == "sc" else ("y = cos %dx" % b, "y = sin x")
    return dict(type="mc", prompt="0 ≤ x ≤ %s에서 두 함수 %s, %s의 그래프의 교점의 개수는?" % (pis(L), g1, g2), choices=ch, answer=an,
                why="%s의 주기는 %s. 두 그래프를 그려 보면(또는 %s) 교점의 x좌표는 %s %d개." % (
                    g1[4:], pis(F(2, b)), "sin %dx = sin([[π/2]] − x)" % b if kind == "sc" else "cos %dx = cos([[π/2]] − x)" % b,
                    jo(", ".join(pplain(x) for x in sorted(sols)), "으로"), ans),
                topic="삼각함수의 그래프의 교점(모의고사 변형)", level="중상")


# ------------------------------------------------------------------ 서답·서술 (새)
def s13n(r):
    while True:
        fn = r.choice(["sin", "cos"])
        a = r.randint(1, 4)
        b = r.choice([1, 2, 3, 4])
        c = r.choice([F(1, 6), F(1, 3), F(1, 2), F(2, 3)])
        d = r.randint(-3, 3)
        u = r.choice([x for x in RATS[fn] if x])
        x0 = (u + c) / b
        if 0 < x0 < 2:
            break
    val = ratval(TRIG(fn, u))
    ans = a * val + d
    T = F(2, b)
    ff = math.sin if fn == "sin" else math.cos
    assert math.isclose(a * ff(b * float(x0) * math.pi - float(c) * math.pi) + d, float(ans), abs_tol=1e-9)
    prompt = "함수 f(x) = a %s(bx − %s) + d의 주기가 %s, 최댓값이 %s, 최솟값이 %s일 때, f(%s)의 값을 구하시오. (단, a > 0, b > 0이고 a, b, d는 상수이다.)" % (
        fn, pis(c), pis(T), num(a + d), num(d - a), pis(x0))
    return dict(type="short", prompt=prompt, answer=plain(ans), accept=list(dict.fromkeys([plain(ans), num(ans)] + ([str(float(ans))] if ans.denominator == 2 else []))),
                why="[[2π/b]] = %s에서 b = %d, a = [[(%s) − (%s)/2]] = %d, d = %d. f(%s) = %s(%s)%s = %s." % (
                    pplain(T), b, num(a + d), num(d - a), a, d, pplain(x0), coef(a, fn), pplain(u), cst(d), plain(ans)),
                topic="삼각함수의 주기와 최대·최소", level="중")


TI = [("−[[π/4]] ≤ x ≤ [[π/4]]", -1, 1), ("0 ≤ x ≤ [[π/4]]", 0, 1), ("−[[π/4]] ≤ x ≤ 0", -1, 0), ("−[[π/4]] ≤ x < [[π/2]]", None, None)]


def s14n(r):
    while True:
        I, lo, hi = r.choice(TI[:3])
        p = r.choice([-3, -2, -1, 1, 2, 3])
        Mx = r.randint(-2, 8)
        g = lambda t, k: t * t + p * t + k
        mx0 = max(g(F(lo), 0), g(F(hi), 0))
        k = Mx - mx0
        t0 = F(-p, 2)
        mn = g(t0, k) if lo <= t0 <= hi else min(g(F(lo), k), g(F(hi), k))
        if mn != Mx:
            break
    tmax = F(lo) if g(F(lo), 0) >= g(F(hi), 0) else F(hi)
    tmaxs = plain(tmax) if g(F(lo), 0) != g(F(hi), 0) else "%s 또는 t = %s" % (plain(F(lo)), plain(F(hi)))
    tmin = t0 if lo <= t0 <= hi else (F(lo) if g(F(lo), k) <= g(F(hi), k) else F(hi))
    xs = [(-math.pi / 4) + (math.pi / 2) * i / 4000 for i in range(4001)] if (lo, hi) == (-1, 1) else \
        ([(math.pi / 4) * i / 4000 for i in range(4001)] if lo == 0 else [-(math.pi / 4) * i / 4000 for i in range(4001)])
    ys = [math.tan(x) ** 2 + p * math.tan(x) + float(k) for x in xs]
    assert math.isclose(max(ys), float(Mx), abs_tol=1e-6) and math.isclose(min(ys), float(mn), abs_tol=1e-6)
    pt = ("+ %stan x" % ("" if p == 1 else p)) if p > 0 else ("− %stan x" % ("" if p == -1 else -p))
    prompt = "%s에서 함수 y = tan^2 x %s + k의 최댓값이 %s일 때, 최솟값을 구하시오. (단, k는 상수이다.) (풀이 과정을 쓰시오.)" % (I, pt, num(Mx))
    model = ("tan x = t로 놓으면 %s에서 %d ≤ t ≤ %d이고 y = t^2 %s + k (꼭짓점 t = %s). t = %s일 때 최댓값 %s + k = %s이므로 k = %s. "
             "최솟값은 t = %s일 때 %s.") % (I.replace("[[", "").replace("]]", ""), lo, hi, pt.replace("tan x", "t"), plain(t0),
                                         tmaxs, plain(g(tmax, 0)), plain(Mx), plain(k), plain(tmin), plain(mn))
    return dict(type="essay", prompt=prompt, answer=plain(mn), h=48, model=model,
                keyPoints=["t = tan x, %d ≤ t ≤ %d" % (lo, hi), "t = %s에서 최대 → k = %s" % (tmaxs, plain(k)), "최솟값 %s" % plain(mn)],
                rubric=[{"text": "tan x = t로 치환하고 t의 범위 %s 구함 (그래프로 구해도 인정)" % jo("%d ≤ t ≤ %d" % (lo, hi), "을"), "points": 3},
                        {"text": "t = %s일 때 최대임을 이용해 k = %s 구함" % (tmaxs, jo(plain(k), "을")), "points": 3},
                        {"text": "최솟값 %s" % plain(mn), "points": 2}],
                topic="삼각함수의 최대·최소(치환)", level="중상")


def s15n(r):
    while True:
        b = r.choice([1, 2, 3, 4])
        a = r.randint(1, 4)
        c = r.randint(-2, 3)
        t = r.choice([F(1, 2), F(-1, 2), F(1, 3), F(-1, 3), F(2, 3), F(-2, 3), F(1, 4), F(3, 4), F(-3, 4)])
        k = c + a * t
        L = r.choice([F(1), F(2), F(1, 2), F(3, 2)])
        # cos(bx) = t 의 해 개수 (0 ≤ x ≤ L)
        al = math.acos(float(t))
        U = float(b * L) * math.pi
        cnt = 0
        for n in range(0, 20):
            for u in (al + 2 * n * math.pi, 2 * math.pi - al + 2 * n * math.pi):
                if u <= U + 1e-12:
                    assert abs(u - U) > 1e-6
                    cnt += 1
        if 2 <= cnt <= 9:
            break
    T = F(2, b)
    Mv, mv = a + c, c - a
    f = lambda x: a * math.cos(b * x) + c - float(k)
    N = 99991; Lf = float(L) * math.pi
    num_ = sum(1 for i in range(N) if f(Lf * i / N) * f(Lf * (i + 1) / N) < 0)
    assert num_ == cnt
    prompt = ("함수 f(x) = a cos bx + c가 다음 조건을 만족시킨다. (단, a > 0, b > 0)\n(가) 모든 실수 x에 대하여 f(x + %s) = f(x)이고, %s는 이 식을 만족시키는 가장 작은 양수이다.\n"
              "(나) 함수 f(x)의 최댓값은 %s, 최솟값은 %s이다.\n다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 상수 a, b, c의 값을 구하시오.\n(2) 0 ≤ x ≤ %s에서 함수 y = f(x)의 그래프와 직선 y = %s의 교점의 개수를 구하시오.") % (
        pis(T), pis(T), num(Mv), num(mv), pis(L), num(k))
    fstr = "%s cos %s%s" % (a if a > 1 else "", "x" if b == 1 else "%dx" % b, cst(c))
    model = ("(1) 주기 [[2π/b]] = %s에서 b = %d. a = [[(%s) − (%s)/2]] = %d, c = [[(%s) + (%s)/2]] = %d. "
             "(2) f(x) = %s. f(x) = %s에서 cos %s = %s. 0 ≤ x ≤ %s에서 y = cos %s의 그래프와 직선 y = %s 그리면 교점은 %d개.") % (
        pplain(T), b, num(Mv), num(mv), a, num(Mv), num(mv), c, fstr.strip(), plain(k), "x" if b == 1 else "%dx" % b, plain(t), pplain(L), "x" if b == 1 else "%dx" % b, jo(plain(t), "을"), cnt)
    return dict(type="essay", prompt=prompt, answer="(1) a = %d, b = %d, c = %d (2) %d" % (a, b, c, cnt), h=64, model=model,
                keyPoints=["b = %d" % b, "a = %d, c = %d" % (a, c), "cos %s = %s" % ("x" if b == 1 else "%dx" % b, plain(t)), "(2) %d개" % cnt],
                rubric=[{"text": "(1) b = %d (주기 [[2π/b]] = %s)" % (b, pplain(T)), "points": 2}, {"text": "(1) a = %d" % a, "points": 2}, {"text": "(1) c = %d" % c, "points": 2},
                        {"text": "(2) y = f(x)의 그래프(또는 cos %s = %s의 해)를 0 ≤ x ≤ %s에서 그려 교점을 셈" % ("x" if b == 1 else "%dx" % b, plain(t), pplain(L)), "points": 2},
                        {"text": "(2) 교점 %d개" % cnt, "points": 2}],
                topic="삼각함수의 그래프와 교점", level="상")


if __name__ == "__main__":
    run(META, [n1, n2, q6, n3, q8, q10, n4, q7, q9, n5, q11, q12, s13n, s14n, s15n, s16])
