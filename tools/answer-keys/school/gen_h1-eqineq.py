#!/usr/bin/env python3
"""공수1-07 여러 가지 방정식과 부등식 — ③ 응용·심화 학교 시험형 20회 생성기 (출제팀 12)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re

META = dict(unit="h1-eqineq", tag="공수1-07", title="여러 가지 방정식과 부등식", grade="공통수학1")
BAT = {"0": 1, "1": 1, "2": 0, "3": 1, "4": 0, "5": 0, "6": 1, "7": 1, "8": 1, "9": 0, "m": 1, "n": 1, "l": 1}


def j(w, pair):
    w = str(w)
    t = w.rstrip(")]} ")
    bat = 1 if ("^" in t[-4:] and t[-1].isdigit()) else (BAT.get(t[-1].lower(), 0) if t else 0)
    return w + (pair[0] if bat else pair[1])


def poly(cs, v="x"):
    n, out = len(cs) - 1, []
    for i, c in enumerate(cs):
        e, c = n - i, F(c)
        if c == 0:
            continue
        mono = "" if e == 0 else (v if e == 1 else "%s^%d" % (v, e))
        a = abs(c)
        body = ("" if a == 1 and e > 0 else fs(a)) + mono
        out.append((("−" if c < 0 else "") if not out else (" − " if c < 0 else " + ")) + body)
    return "".join(out) if out else "0"


def tail(cs, v):
    """뒤에 붙는 다항식: ' + 2k − 3' / ' − k + 1' / ''"""
    p = poly(cs, v)
    if p == "0":
        return ""
    return " − " + p[1:] if p.startswith("−") else " + " + p


def sn(c):
    """상수항 붙이기: ' + 3' / ' − 3' / ''"""
    return "" if c == 0 else (" + %s" % fs(c) if c > 0 else " − %s" % fs(-c))


def svg_text(s, x, y, size=13):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"(^|[^\w])-(?=\d)", "\\1−", s)
    s = re.sub(r"\^(\d+|[a-z])", r'<tspan dy="-5" font-size="9">\1</tspan><tspan dy="5"> </tspan>', s)
    return '<text x="%d" y="%d" font-size="%d">%s</text>' % (x, y, size, s)


def sys_svg(lines):
    """연립 방정식·부등식: 왼쪽 중괄호 + 줄 여러 개"""
    n = len(lines)
    h = 22 * n + 6
    w = 26 + max(len(re.sub(r"\^(\d+|[a-z])", "x", l)) for l in lines) * 7 + 10
    top, bot, mid = 4, h - 4, h / 2
    br = '<path d="M16 %d Q10 %d 10 %d L10 %d Q10 %d 5 %d Q10 %d 10 %d L10 %d Q10 %d 16 %d" fill="none" stroke="#000" stroke-width="1.2"/>' % (
        top, top, top + 6, mid - 5, mid, mid, mid, mid + 5, bot - 6, bot, bot)
    body = "".join(svg_text(l, 22, 18 + 22 * i) for i, l in enumerate(lines))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s%s</svg>' % (w, h, w, h, br, body)


def lin_ineq(r, B, kind):
    """x kind B (kind: '>', '≥', '<', '≤') 와 같은 일차부등식 'ax + b ? cx + d' 를 만든다"""
    while True:
        k = r.choice([1, 2, 3, -1, -2, 3])
        c = r.randint(-3, 3)
        a = c + k
        b = r.randint(-6, 6)
        d = k * B + b
        if a != 0:
            break
    flip = {">": "<", "<": ">", "≥": "≤", "≤": "≥"}
    sym = kind if k > 0 else flip[kind]
    test = {">": lambda u, v: u > v, "<": lambda u, v: u < v, "≥": lambda u, v: u >= v, "≤": lambda u, v: u <= v}[sym]
    s = "%s %s %s" % (poly([a, b]), sym, poly([c, d]))
    return s, (lambda x: test(a * x + b, c * x + d))



def mcb(r, ans, wrong, fmt=None, lo=None, hi=None):
    """mc() 앞단: 정답 번호가 ①~⑤에 고루 가도록 오답 4개를 정답보다 작은 것·큰 것 개수에 맞춰 고른다.
    학생 실수에서 나온 오답(wrong)을 먼저 쓰고, 모자라면 정답 근처 값으로 채운다."""
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    ws = []
    for w in wrong:
        if w != ans and w not in ws and ok(w):
            ws.append(w)
    if F(ans).denominator > 1:
        step = F(1, F(ans).denominator)
    else:                                   # 큰 수면 1씩 붙은 보기(480, 481, 482…)가 되지 않게 보기 간격을 넓힌다
        step = 1
        for s in (2, 3, 4, 5, 6, 10, 12, 20, 24, 30, 40, 60, 100, 120):
            if abs(ans) >= 12 * s:
                step = s
    below = [w for w in ws if w < ans]
    above = [w for w in ws if w > ans]
    def fill(side, need, sign):
        k = 1
        while len(side) < need and k < 400:
            c = ans + sign * k * step
            if isinstance(ans, int) and F(c).denominator == 1:
                c = int(c)
            if ok(c) and c not in side and c != ans:
                side.append(c)
            k += 1
    pos = r.randrange(5)
    fill(below, pos, -1)
    fill(above, 4 - pos, 1)
    nb = min(pos, len(below))
    na = 4 - nb
    if na > len(above):
        na = len(above); nb = 4 - na
    pick = below[:nb] + above[:na]
    return mc(r, ans, pick, fmt=fmt, lo=lo, hi=hi)

# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        L = r.randint(-5, 2)
        U = L + r.randint(3, 7)
        k1, k2 = r.choice([">", "≥"]), r.choice(["<", "≤"])
        s1, f1 = lin_ineq(r, L, k1)
        s2, f2 = lin_ineq(r, U, k2)
        cnt = sum(1 for x in range(-40, 41) if f1(x) and f2(x))
        if cnt >= 2:
            break
    sol = [x for x in range(-40, 41) if f1(x) and f2(x)]
    allin = list(range(L, U + 1))      # 양 끝을 모두 넣어 잘못 센 경우
    ask = r.choice(["개수", "합", "최대최소"])
    if ask == "개수":
        ans, wrong, txt = cnt, [len(allin), cnt + 1, cnt - 1, cnt + 2, len(allin) - 2], "정수 x의 개수는?"
    elif ask == "합":
        ans, wrong, txt = sum(sol), [sum(allin), sum(sol) + L, sum(sol) - U, sum(sol) + 1, sum(sol) - 1], "모든 정수 x의 값의 합은?"
    else:
        ans, wrong, txt = max(sol) + min(sol), [L + U, max(sol) + L, min(sol) + U, max(sol) - min(sol), max(sol) + min(sol) + 1], "정수 x의 최댓값과 최솟값의 합은?"
    ch, a = mcb(r, ans, wrong, lo=0 if ask == "개수" else None)
    return dict(type="mc", prompt="다음 연립부등식을 만족시키는 " + txt, figure=sys_svg([s1, s2]), choices=ch, answer=a,
                why="첫째 부등식 x %s %d, 둘째 부등식 x %s %d. 공통 범위의 정수는 %s." % (k1, L, k2, U, ", ".join(map(str, sol))),
                topic="연립일차부등식", level="하")


def q2(r):
    if r.random() < 0.6:
        while True:
            rs = sorted(r.sample(range(-4, 6), 3))
            if any(abs(x) in (1, 2) for x in rs) and 0 not in rs:
                break
        cs = [1, -sum(rs), rs[0] * rs[1] + rs[0] * rs[2] + rs[1] * rs[2], -rs[0] * rs[1] * rs[2]]
        for x in rs:
            assert sum(c * x ** (3 - i) for i, c in enumerate(cs)) == 0
        ans = rs[2] - rs[0]
        wrong = [rs[2] + rs[0], sum(rs), rs[2] - rs[1], rs[1] - rs[0], abs(cs[3])]
        ch, a = mcb(r, ans, wrong)
        return dict(type="mc", prompt="삼차방정식 %s = 0의 세 근 중 가장 큰 근을 α, 가장 작은 근을 β라 할 때, α − β의 값은?" % poly(cs), choices=ch, answer=a,
                    why="인수정리로 x = %s 대입하면 0. 인수분해하면 (%s)(%s)(%s) = 0. α − β = %d." % (j(rs[1] if abs(rs[1]) <= 2 else (rs[0] if abs(rs[0]) <= 2 else rs[2]), "을를"), poly([1, -rs[0]]), poly([1, -rs[1]]), poly([1, -rs[2]]), ans),
                    topic="삼차방정식(인수정리)", level="하")
    while True:
        t = r.choice([-2, -1, 1, 2, 3])
        p, q = r.randint(-4, 4), r.randint(1, 9)
        if p * p - 4 * q < 0:
            break
    cs = [1, p - t, q - p * t, -q * t]
    assert sum(c * t ** (3 - i) for i, c in enumerate(cs)) == 0
    ask = r.choice(["합", "곱"])
    ans = -p if ask == "합" else q
    wrong = [p, -q, q * t, -q * t, p - t, t - p, ans + 1] if ask == "합" else [-q, q * t, -q * t, p, -p, ans + 1]
    ch, a = mcb(r, ans, wrong)
    return dict(type="mc", prompt="삼차방정식 %s = 0의 두 허근을 α, β라 할 때, α + β의 값은?".replace("α + β", "α + β" if ask == "합" else "αβ") % poly(cs), choices=ch, answer=a,
                why="x = %s 대입하면 0이므로 (%s)(%s) = 0. 두 허근은 %s = 0의 근이므로 %s = %d." % (j(t, "을를"), poly([1, -t]), poly([1, p, q]), poly([1, p, q]), "α + β" if ask == "합" else "αβ", ans),
                topic="삼차방정식(인수정리)", level="하")


def q3(r):
    while True:
        c = r.choice([1, 2, 3])
        p = r.randint(-5, 3)
        q = p + r.randint(2, 6)
        if (c * (p + q)) % 2 == 0 and (c * (q - p)) % 2 == 0 and p + q != 0:
            break
    a, b = c * (p + q) // 2, c * (q - p) // 2
    strict = r.random() < 0.5
    # 확인: |cx − a| (≤ or <) b 의 해가 정확히 [p, q] (또는 (p, q)) — 경계와 안팎 점으로 확인
    test = (lambda x: abs(c * x - a) < b) if strict else (lambda x: abs(c * x - a) <= b)
    for x, want in ((F(p), not strict), (F(q), not strict), (F(p) - F(1, 7), False), (F(q) + F(1, 7), False), (F(p + q, 2), True)):
        assert test(x) == want
    ask = r.choice(["a + b", "ab"])
    val = (lambda A, B: A + B) if ask == "a + b" else (lambda A, B: A * B)
    ans = val(a, b)
    wrong = [val(F(p + q, 2), F(q - p, 2)), val(c * (p + q), c * (q - p)), val(-a, b), val(a, -b), ans + c]
    ch, k = mcb(r, ans, wrong)
    cx = "x" if c == 1 else "%dx" % c
    sym, sym2 = ("<", "<") if strict else ("≤", "≤")
    return dict(type="mc", prompt="x에 대한 부등식 |%s − a| %s b의 해가 %d %s x %s %d일 때, 상수 a, b에 대하여 %s의 값은? (단, b > 0)" % (cx, sym, p, sym2, sym2, q, ask),
                choices=ch, answer=k, why="−b %s %s − a %s b에서 [[a − b/%d]] %s x %s [[a + b/%d]]. a − b = %d, a + b = %d이므로 a = %d, b = %d. %s = %s." % (
                    sym, cx, sym, c, sym, sym, c, c * p, c * q, a, b, ask, plain(ans)) if c > 1 else
                "−b %s x − a %s b에서 a − b %s x %s a + b. a − b = %d, a + b = %d이므로 a = %d, b = %d. %s = %s." % (sym, sym, sym, sym, p, q, a, b, ask, plain(ans)),
                topic="절댓값을 포함한 일차부등식", level="하")


def sol_str(A, B, C, op):
    """A x^2 + B x + C (op) 0 의 해(서로 다른 두 실근일 때) → (문자열, 판정 함수)"""
    D = B * B - 4 * A * C
    assert D > 0
    s = isqrt(D) if isqrt(D) ** 2 == D else None
    assert s is not None
    r1, r2 = sorted([F(-B - s, 2 * A), F(-B + s, 2 * A)])
    f = lambda x: A * x * x + B * x + C
    pos = op in (">", "≥")
    eq = op in ("≥", "≤")
    inside = (A < 0) == pos       # 두 근 사이에서 부등식이 성립하는가
    lt = "≤" if eq else "<"
    if inside:
        txt = "%s %s x %s %s" % (fs(r1), lt, lt, fs(r2))
    else:
        gt = "≥" if eq else ">"
        txt = "x %s %s 또는 x %s %s" % (lt, fs(r1), gt, fs(r2))
    return txt, (r1, r2, inside, eq), f


def q4(r):
    while True:
        p, q = sorted(r.sample([-4, -3, -2, -1, 1, 2, 3, 4, 5], 2))
        if p * q != 0 and abs(p) != abs(q):
            break
    a, b = -(p + q), p * q
    op = r.choice([">", "<"])
    txt, (r1, r2, inside, eq), f = sol_str(b, a, 1, op)
    # 확인: 여러 점에서 문자열의 뜻과 부등식이 일치
    for x in [r1 - 1, r1, (r1 + r2) / 2, r2, r2 + 1, r1 - F(1, 9), r2 + F(1, 9)]:
        holds = (f(x) > 0) if op == ">" else (f(x) < 0)
        mean = (r1 < x < r2) if inside else (x < r1 or x > r2)
        assert holds == mean
    def mk(lo, hi, ins, e):
        lt = "≤" if e else "<"; gt = "≥" if e else ">"
        return ("%s %s x %s %s" % (fs(lo), lt, lt, fs(hi))) if ins else ("x %s %s 또는 x %s %s" % (lt, fs(lo), gt, fs(hi)))
    wrong = [mk(r1, r2, not inside, False), mk(r1, r2, inside, True), mk(-r2, -r1, inside, False), mk(F(p), F(q), inside, False), mk(F(p), F(q), not inside, False)]
    opts = [txt] + [w for w in dict.fromkeys(wrong) if w != txt][:4]
    assert len(set(opts)) == 5
    r.shuffle(opts)
    return dict(type="mc", prompt="이차부등식 x^2 + ax + b ≤ 0의 해가 %d ≤ x ≤ %d일 때, 이차부등식 bx^2 + ax + 1 %s 0의 해는? (단, a, b는 상수이다.)" % (p, q, op),
                choices=opts, answer=str(opts.index(txt) + 1),
                why="a = %d, b = %d. %s %s 0, 즉 (%s)(%s) %s 0의 해는 %s." % (a, b, poly([b, a, 1]), op, poly([p, -1]), poly([q, -1]), op, txt),
                topic="이차부등식의 해와 계수", level="중")


def q5(r):
    while True:
        s = r.randint(1, 4)
        t1 = s * s if r.random() < 0.7 else r.choice([2, 3, 5, 6, 7])
        t2 = r.choice([-1, -2, -3, -4, -5, -6, -9]) if r.random() < 0.7 else r.choice([1, 4, 9, 16, 2, 3])
        if t1 != t2:
            break
    P, Q = -(t1 + t2), t1 * t2
    real = [t for t in (t1, t2) if t > 0]
    ans = 1
    for t in real:
        ans *= -t
    # 확인: 넘파이로 근을 구해 실근만 곱한다
    import numpy as np
    rts = np.roots([1, 0, P, 0, Q])
    rr = [x.real for x in rts if abs(x.imag) < 1e-9]
    pr = 1.0
    for x in rr:
        pr *= x
    assert len(rr) == 2 * len(real) and abs(pr - ans) < 1e-6
    wrong = [Q, -Q, t1, -t1, abs(ans) if ans < 0 else -ans, t1 * t1]
    ch, a = mcb(r, ans, wrong)
    return dict(type="mc", prompt="사차방정식 %s = 0의 모든 실근의 곱은?" % poly([1, 0, P, 0, Q]), choices=ch, answer=a,
                why="x^2 = t로 놓으면 %s = 0, t = %d 또는 t = %d. 실근은 x^2 = (양수)에서만 나오므로 실근의 곱 %d." % (poly([1, P, Q], "t"), t1, t2, ans),
                topic="사차방정식(복이차식)", level="중")


def q6(r):
    while True:
        m = r.choice([1, 2, 3, -1, -2])
        c = r.choice([0, 1, -1])
        k = r.randint(-5, 5)
        x1 = r.randint(-4, 4)
        A = 1 + c * m + m * m
        Bc = -(c * k + 2 * m * k)     # (1 + cm + m^2)x^2 − (ck + 2mk)x + k^2 − R = 0  (y = mx − k 대입)
        y1 = m * x1 - k
        R = x1 * x1 + c * x1 * y1 + y1 * y1
        S = F(-Bc, A)
        x2 = S - x1
        if x2.denominator == 1 and x2 != x1 and R > 0 and k != 0 and m != -1:     # m = −1 이면 x + y = (상수)라 α + β 가 늘 같아 '최댓값'이 뜻이 없다
            break
    x2 = int(x2)
    sols = [(x1, m * x1 - k), (x2, m * x2 - k)]
    for x, y in sols:
        assert y == m * x - k and x * x + c * x * y + y * y == R
    vals = sorted(x + y for x, y in sols)
    ans = vals[-1]
    wrong = [vals[0], vals[0] + vals[1], x1 + x2, max(x1, x2), max(m * x1 - k, m * x2 - k)]
    ch, a = mcb(r, ans, wrong)
    lin = "%s − y = %d" % ("x" if m == 1 else "%dx" % m, k) if m > 0 else "%s + y = %d" % ("x" if m == -1 else "%dx" % -m, -k)
    # y = mx − k  ⇔  mx − y = k
    con = "x^2%s + y^2 = %d" % ("" if c == 0 else (" + xy" if c == 1 else " − xy"), R)
    for x, y in sols:
        assert (m * x - y == k)
    return dict(type="mc", prompt="연립방정식의 해를 x = α, y = β라 할 때, α + β의 최댓값은?", figure=sys_svg([lin, con]), choices=ch, answer=a,
                why="y = %s를 대입해 정리하면 x = %d 또는 x = %d. 해 (%d, %d), (%d, %d)이므로 α + β의 최댓값 %d." % (poly([m, -k]), x1, x2, sols[0][0], sols[0][1], sols[1][0], sols[1][1], ans),
                topic="연립이차방정식", level="중")


def q7(r):
    while True:
        m, n = r.randint(-6, 6), r.randint(-4, 12)
        strict = r.random() < 0.6
        good = [k for k in range(-60, 61) if (k * k - m * k - n < 0 if strict else k * k - m * k - n <= 0)]
        other = [k for k in range(-60, 61) if (k * k - m * k - n <= 0 if strict else k * k - m * k - n < 0)]
        if 2 <= len(good) <= 10 and m * m + 4 * n > 0:
            break
    cnt = len(good)
    # 확인: 각 k 에 대해 x 를 촘촘히 넣어 부등식이 항상 성립하는지(꼭짓점 x = k 포함)
    for k in range(-15, 16):
        f = lambda x: x * x - 2 * k * x + m * k + n
        allok = all((f(F(x, 4)) > 0 if strict else f(F(x, 4)) >= 0) for x in range(-200, 201)) and (f(F(k)) > 0 if strict else f(F(k)) >= 0)
        assert allok == (k in good)
    wrong = [len(other), cnt + 1, cnt - 1, cnt + 2, cnt + 3]
    ch, a = mcb(r, cnt, wrong, lo=0)
    op = ">" if strict else "≥"
    return dict(type="mc", prompt="모든 실수 x에 대하여 이차부등식 x^2 − 2kx%s %s 0이 성립하도록 하는 정수 k의 개수는?" % (tail([m, n], "k"), op),
                choices=ch, answer=a, why="판별식 D/4 = k^2 − (%s) %s 0. 이를 만족시키는 정수 k는 %s이므로 %d개." % (poly([m, n], "k"), "<" if strict else "≤", ", ".join(map(str, good)), cnt),
                topic="모든 실수에 대하여 성립하는 이차부등식", level="중")


def q8(r):
    while True:
        p1 = r.randint(-5, 1); q1 = p1 + r.randint(3, 8)
        p2 = r.randint(-4, 4); q2 = p2 + r.randint(1, 5)
        o1 = r.choice(["≤", "<"]); o2 = r.choice([">", "≥"])
        f1 = lambda x: (x - p1) * (x - q1)
        f2 = lambda x: (x - p2) * (x - q2)
        t1 = (lambda x: f1(x) <= 0) if o1 == "≤" else (lambda x: f1(x) < 0)
        t2 = (lambda x: f2(x) > 0) if o2 == ">" else (lambda x: f2(x) >= 0)
        sol = [x for x in range(-40, 41) if t1(x) and t2(x)]
        if 2 <= len(sol) <= 8 and p1 < p2 and q2 < q1:
            break
    cnt = len(sol)
    ask = r.choice(["개수", "합"])
    ans = cnt if ask == "개수" else sum(sol)
    s1 = "%s %s 0" % (poly([1, -(p1 + q1), p1 * q1]), o1)
    s2 = "%s %s 0" % (poly([1, -(p2 + q2), p2 * q2]), o2)
    w1 = [x for x in range(-40, 41) if t1(x) and not t2(x)]
    w2 = [x for x in range(-40, 41) if f1(x) <= 0 and f2(x) >= 0]
    wrong = ([len(w1), len(w2), cnt + 1, cnt - 1, cnt + 2] if ask == "개수" else [sum(w1), sum(w2), ans + 1, ans - 1, ans + p2])
    ch, a = mcb(r, ans, wrong, lo=0 if ask == "개수" else None)
    return dict(type="mc", prompt="다음 연립부등식을 만족시키는 모든 정수 x의 %s?" % ("개수는" if ask == "개수" else "값의 합은"), figure=sys_svg([s1, s2]), choices=ch, answer=a,
                why="첫째: %d %s x %s %d, 둘째: x %s %d 또는 x %s %d. 정수 x는 %s." % (p1, o1, o1, q1, "<" if o2 == ">" else "≤", p2, o2, q2, ", ".join(map(str, sol))),
                topic="연립이차부등식", level="중")


def kterm(c, coefk=1):
    """(k + c) 꼴"""
    return "k" if c == 0 else ("(k %s %d)" % ("+" if c > 0 else "−", abs(c)))


def q9(r):
    while True:
        rr = r.choice([-3, -2, -1, 1, 2, 3])
        p = r.choice([-6, -4, -2, 2, 4, 6])
        k1 = F(p * p, 4)
        k2 = -rr * rr - p * rr
        if F(-p, 2) != rr and -p - rr != rr and k1 != k2:
            break
    # 확인: g(x) = (x − r)(x^2 + px + k) 가 k1, k2 에서 중근을 가짐
    for k, x0 in ((k1, F(-p, 2)), (F(k2), F(rr))):
        g = lambda x: (x - rr) * (x * x + p * x + k)
        dg = lambda x: (x * x + p * x + k) + (x - rr) * (2 * x + p)
        assert g(x0) == 0 and dg(x0) == 0
    ans = k1 + k2
    # 식: x^3 + (p − r)x^2 + (k − pr)x − rk = 0
    t2 = p - rr
    terms = "x^3" + ("" if t2 == 0 else (" + " if t2 > 0 else " − ") + ("" if abs(t2) == 1 else str(abs(t2))) + "x^2")
    terms += " + %sx" % kterm(-p * rr)
    terms += (" − %sk" % ("" if rr == 1 else str(rr))) if rr > 0 else (" + %sk" % ("" if rr == -1 else str(-rr)))
    wrong = [k1, F(k2), k1 - k2, -ans, ans + 1]
    ch, a = mcb(r, ans, wrong)
    return dict(type="mc", prompt="x에 대한 삼차방정식 %s = 0이 중근을 갖도록 하는 모든 실수 k의 값의 합은?" % terms, choices=ch, answer=a,
                why="(%s)(%s) = 0. 이차방정식이 중근을 가질 때 k = %s, x = %s 근으로 가질 때 k = %d. 합 %s." % (poly([1, -rr]), poly([1, p, 0]) + " + k", plain(k1), j(rr, "을를"), k2, plain(ans)),
                topic="삼차방정식의 근의 조건", level="상")


def q10(r):
    while True:
        L = r.randint(-4, 0)
        U = L + r.randint(5, 8)
        rr = r.randint(L + 1, L + 2)
        c = r.randint(2, 4)
        if rr + c + 1 <= U:
            break
    def count(a):
        return sum(1 for x in range(L, U + 1) if (x - rr) * (x - a) < 0)
    lo, hi = rr + c, rr + c + 1
    # 확인: a 를 1/4 간격으로 움직이며 개수가 c 인 a 의 범위가 (lo, hi] 와 같은지
    grid = [F(rr) + F(i, 4) for i in range(1, 4 * (U - rr + 3))]
    good = [a for a in grid if count(a) == c]
    assert good and min(good) == lo + F(1, 4) and max(good) == hi and count(F(lo)) == c - 1
    ans = "%d < a ≤ %d" % (lo, hi)
    wrong = ["%d ≤ a < %d" % (lo, hi), "%d < a < %d" % (lo, hi), "%d ≤ a ≤ %d" % (lo, hi), "%d < a ≤ %d" % (lo - 1, hi - 1), "%d < a ≤ %d" % (lo + 1, hi + 1)]
    opts = [ans] + wrong[:4] if r.random() < 0.5 else [ans] + wrong[:3] + wrong[4:]
    opts = sorted(set(opts), key=lambda s: (int(re.findall(r"-?\d+", s)[0]), s))
    assert len(opts) == 5
    s1 = "%s ≤ 0" % poly([1, -(L + U), L * U])
    s2 = "x^2 − (a %s %d)x %s %sa < 0" % ("+" if rr > 0 else "−", abs(rr), "+" if rr > 0 else "−", "" if abs(rr) == 1 else str(abs(rr))) if rr != 0 else "x^2 − ax < 0"
    return dict(type="mc", prompt="다음 연립부등식을 만족시키는 정수 x의 개수가 %s 되도록 하는 실수 a의 값의 범위는? (단, a > %d)" % (j(c, "이가"), rr),
                figure=sys_svg([s1, s2]), choices=opts, answer=str(opts.index(ans) + 1),
                why="첫째: %d ≤ x ≤ %d, 둘째: %d < x < a. 정수 %s만 들어가야 하므로 %s." % (L, U, rr, ", ".join(str(rr + i) for i in range(1, c + 1)), ans),
                topic="연립이차부등식의 정수해 조건", level="상", src="모의고사 변형")


def q11(r):
    while True:
        ts = r.sample([-7, -6, -5, -4, -3, -1, 0, 1, 3, 4, 5, 6, 7], 2)
        if any(abs(t) > 2 for t in ts):
            break
    t1, t2 = ts
    a = -(t1 + t2)
    b = t1 * t2 + 2
    ans = sum(t for t in ts if abs(t) > 2)
    import numpy as np
    rts = np.roots([1, a, b, a, 1])
    rr = [x.real for x in rts if abs(x.imag) < 1e-7]
    assert len(rr) == 2 * sum(1 for t in ts if abs(t) > 2) and abs(sum(rr) - ans) < 1e-6
    wrong = [-a, a, t2 if abs(t1) > 2 else t1, -ans, 2 * ans, b]
    ch, k = mcb(r, ans, wrong)
    return dict(type="mc", prompt="사차방정식 %s = 0의 모든 실근의 합은?" % poly([1, a, b, a, 1]), choices=ch, answer=k,
                why="양변을 x^2으로 나누고 x + [[1/x]] = t로 놓으면 %s = 0, t = %d 또는 t = %d. |t| > 2일 때만 실근이 생기고 그 두 실근의 합은 t이므로 %d." % (poly([1, a, b - 2], "t"), t1, t2, ans),
                topic="사차방정식(x + 1/x 치환)", level="상")


def q12(r):
    while True:
        c = r.randint(2, 6)
        k = r.randint(3, 9)
        sols = [n for n in range(1, 200) if sum(1 for x in range(-50, 250) if (x - c) * (x - n) <= 0) == k]
        if sols:
            break
    ans = sum(sols)
    assert set(sols) <= {c + k - 1, c - k + 1}
    wrong = [c + k - 1, c + k, 2 * c, c + k - 1 + c - k, c + k + (c - k + 2), ans + 1]
    ch, a = mcb(r, ans, [w for w in wrong if w != ans])
    s = "x^2 − (n + %d)x + %dn ≤ 0" % (c, c)
    return dict(type="mc", prompt="x에 대한 이차부등식 %s을 만족시키는 정수 x의 개수가 %s 되도록 하는 모든 자연수 n의 값의 합은?" % (s, j(k, "이가")),
                choices=ch, answer=a, why="(x − %d)(x − n) ≤ 0. n ≥ %d이면 %d ≤ x ≤ n에서 n − %d = %d, n < %d이면 n ≤ x ≤ %d에서 %d − n + 1 = %d. 자연수 n은 %s이므로 합 %d." % (
                    c, c, c, c - 1, k, c, c, c, k, ", ".join(map(str, sols)), ans), topic="이차부등식의 정수해", level="상", src="모의고사 변형")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        m, n = r.randint(1, 7), r.randint(1, 7)
        if m != n:
            break
    p, c = m - n, m * n
    sol = [x for x in range(-60, 61) if x * x - p * abs(x) - c < 0]
    assert len(sol) == 2 * m - 1
    ans = len(sol)
    mid = "" if p == 0 else (" − %s|x|" % ("" if abs(p) == 1 else str(abs(p))) if p > 0 else " + %s|x|" % ("" if abs(p) == 1 else str(abs(p))))
    return dict(type="short", prompt="부등식 x^2%s − %d < 0을 만족시키는 정수 x의 개수를 구하시오." % (mid, c), answer=str(ans), accept=[str(ans)],
                unit="개", why="x^2 = |x|^2이므로 (|x| − %d)(|x| + %d) < 0, |x| < %d. 정수 x는 %d개." % (m, n, m, ans), topic="절댓값을 포함한 이차부등식", level="중")


DIRS = {}
for u in range(-4, 5):
    for v in range(-4, 5):
        if (u, v) != (0, 0) and gcd(abs(u), abs(v)) == 1 and (u > 0 or (u == 0 and v > 0)):
            DIRS.setdefault(u * u + v * v, []).append((u, v))
DIRS = {N: ds for N, ds in DIRS.items() if len(ds) >= 2 and N <= 20}


def s14(r):
    while True:
        N = r.choice(sorted(DIRS))
        (u1, v1), (u2, v2) = r.sample(DIRS[N], 2)
        if v1 == 0 or v2 == 0:
            continue
        if v1 < 0: u1, v1 = -u1, -v1          # 인수의 x 계수가 양수가 되게
        if v2 < 0: u2, v2 = -u2, -v2
        kk = r.randint(1, 3)
        R = N * kk * kk
        # (v1 x − u1 y)(v2 x − u2 y) = 0
        A, B, C = v1 * v2, -(v1 * u2 + u1 * v2), u1 * u2
        ask = r.choice(["x + y", "x − y", "xy"])
        val = {"x + y": lambda x, y: x + y, "x − y": lambda x, y: x - y, "xy": lambda x, y: x * y}[ask]
        vs = [val(s * kk * u, s * kk * v) for (u, v) in ((u1, v1), (u2, v2)) for s in (1, -1)]
        if A > 0 and len(set(vs)) >= 3 and max(vs) > 0:
            break
    sols = [(s * kk * u, s * kk * v) for (u, v) in ((u1, v1), (u2, v2)) for s in (1, -1)]
    for x, y in sols:
        assert A * x * x + B * x * y + C * y * y == 0 and x * x + y * y == R
    # 전수 조사: 정수 범위에서 해가 정확히 4개(실수 해가 모두 정수임을 위 식으로 확인)
    brute = [(x, y) for x in range(-20, 21) for y in range(-20, 21) if A * x * x + B * x * y + C * y * y == 0 and x * x + y * y == R]
    assert sorted(brute) == sorted(sols)
    ans = max(val(x, y) for x, y in sols)
    e1 = poly([A, 0, 0]) + ("" if B == 0 else (" + " if B > 0 else " − ") + ("" if abs(B) == 1 else str(abs(B))) + "xy") + ("" if C == 0 else (" + " if C > 0 else " − ") + ("" if abs(C) == 1 else str(abs(C))) + "y^2")
    f1 = "(%s)(%s)" % (poly([v1, 0]) + ("" if u1 == 0 else (" − " if u1 > 0 else " + ") + ("" if abs(u1) == 1 else str(abs(u1))) + "y"),
                       poly([v2, 0]) + ("" if u2 == 0 else (" − " if u2 > 0 else " + ") + ("" if abs(u2) == 1 else str(abs(u2))) + "y"))
    f1 = f1.replace("(0 − ", "(−").replace("(0 + ", "(")
    def line(u, v):
        if u == 0: return "x = 0"
        if v == 0: return "y = 0"
        return "y = %sx" % (fs(F(v, u)) if F(v, u) not in (1, -1) else ("" if v * u > 0 else "−"))
    l1, l2 = line(u1, v1), line(u2, v2)
    sol_txt = ", ".join("(%d, %d)" % s for s in sols)
    prompt = "연립방정식을 만족시키는 실수 x, y에 대하여 %s의 최댓값을 구하시오. (풀이 과정을 쓰시오.)" % ask
    return dict(type="essay", prompt=prompt, figure=sys_svg([e1 + " = 0", "x^2 + y^2 = %d" % R]), answer=str(ans), h=48,
                model="첫째 식을 인수분해하면 %s = 0이므로 %s 또는 %s. %s 둘째 식에 대입하면 (%d, %d), (%d, %d). %s 대입하면 (%d, %d), (%d, %d). %s의 최댓값은 %d." % (
                    f1, l1, l2, j(l1, "을를"), *sols[0], *sols[1], j(l2, "을를"), *sols[2], *sols[3], ask, ans),
                keyPoints=["인수분해 %s = 0" % f1, sol_txt, "최댓값 %d" % ans],
                rubric=[{"text": "첫째 식을 %s = 0으로 인수분해" % f1, "points": 2}, {"text": "%s일 때 해 (%d, %d), (%d, %d)" % (l1, *sols[0], *sols[1]), "points": 2},
                        {"text": "%s일 때 해 (%d, %d), (%d, %d)" % (l2, *sols[2], *sols[3]), "points": 2}, {"text": "%s의 최댓값 %d" % (ask, ans), "points": 2}],
                topic="연립이차방정식(인수분해형)", level="중상")


def s15(r):
    while True:
        al = r.randint(-5, 1); be = al + r.randint(3, 7)
        m = r.randint(-3, 4); n = r.randint(1, 4)
        outside = r.random() < 0.45
        t1 = lambda x: (x - al) * (x - be) <= 0
        t2 = (lambda x: abs(x - m) >= n) if outside else (lambda x: abs(x - m) < n)
        sol = [x for x in range(-40, 41) if t1(x) and t2(x)]
        if 2 <= len(sol) <= 7 and len(sol) < len([x for x in range(-40, 41) if t1(x)]):
            break
    ans = sum(sol)
    q = poly([1, -(al + be), al * be])
    s2 = "|x %s %d| %s %d" % ("−" if m >= 0 else "+", abs(m), "≥" if outside else "<", n) if m != 0 else "|x| %s %d" % ("≥" if outside else "<", n)
    r2 = ("x ≤ %d 또는 x ≥ %d" % (m - n, m + n)) if outside else ("%d < x < %d" % (m - n, m + n))
    prompt = ("두 부등식 %s ≤ 0, %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 두 부등식의 해를 각각 구하시오.\n(2) 두 부등식을 동시에 만족시키는 모든 정수 x의 값의 합을 구하시오.") % (q, s2)
    return dict(type="essay", prompt=prompt, answer="(1) %d ≤ x ≤ %d, %s (2) %d" % (al, be, r2, ans), h=60,
                model="(1) (%s)(%s) ≤ 0에서 %d ≤ x ≤ %d. %s에서 %s. (2) 공통 범위의 정수는 %s이므로 합 %d." % (poly([1, -al]), poly([1, -be]), al, be, s2, r2, ", ".join(map(str, sol)), ans),
                keyPoints=["%d ≤ x ≤ %d" % (al, be), r2, "정수 %s" % ", ".join(map(str, sol)), "합 %d" % ans],
                rubric=[{"text": "(1) 이차부등식의 해 %d ≤ x ≤ %d" % (al, be), "points": 3}, {"text": "(1) 절댓값 부등식의 해 %s" % r2, "points": 3},
                        {"text": "(2) 공통 범위의 정수 %s를 모두 찾음" % ", ".join(map(str, sol)), "points": 2}, {"text": "(2) 합 %d" % ans, "points": 2}],
                topic="연립부등식(이차·절댓값)", level="상")


def k_set(a, b, c):
    """t^2 − (k + c)t + (ak + b) = 0 이 서로 다른 두 양의 실근 ⇔ D > 0, k + c > 0, ak + b > 0 — 구간들로"""
    conds = [lambda k: (k + c) ** 2 - 4 * (a * k + b) > 0, lambda k: k + c > 0, lambda k: a * k + b > 0]
    crit = {F(-c)}
    d = a * a - a * c + b              # D 를 k 에 대해 풀 때의 판별식/16
    if d > 0 and sq(d):
        s = isqrt(d)
        crit |= {F(2 * a - c - 2 * s), F(2 * a - c + 2 * s)}
    elif d >= 0:
        return None
    if a != 0:
        crit.add(F(-b, a))
    cs = sorted(crit)
    pts = [cs[0] - 1] + [(cs[i] + cs[i + 1]) / 2 for i in range(len(cs) - 1)] + [cs[-1] + 1]
    ok = [all(cd(p) for cd in conds) for p in pts]
    ivs = []
    for i, good in enumerate(ok):
        if not good:
            continue
        lo = None if i == 0 else cs[i - 1]
        hi = None if i == len(cs) else cs[i]
        if ivs and ivs[-1][1] == lo and all(cd(lo) for cd in conds):
            ivs[-1] = (ivs[-1][0], hi)
        else:
            ivs.append((lo, hi))
    return ivs


def sq(n):
    return n >= 0 and isqrt(n) ** 2 == n


S16 = []
for a in range(-2, 4):
    for c in range(-4, 5):
        for s1 in range(1, 4):
            for s2 in range(s1 + 1, 5):
                k0 = s1 * s1 + s2 * s2 - c
                b = s1 * s1 * s2 * s2 - a * k0
                if abs(b) > 90 or k0 == 0 or a == 0:
                    continue
                ivs = k_set(a, b, c)
                if ivs and len(ivs) == 1 and ivs[0][0] is not None and ivs[0][0].denominator == 1 and (ivs[0][1] is None or ivs[0][1].denominator == 1):
                    lo, hi = ivs[0]
                    if lo < k0 and (hi is None or k0 < hi):
                        S16.append((a, b, c, s1, s2, k0, ivs[0]))


def s16(r):
    a, b, c, s1, s2, k0, (lo, hi) = r.choice(S16)
    # 확인: k 를 1/4 간격으로 움직이며 넘파이로 서로 다른 실근 개수를 세어 범위와 비교
    import numpy as np
    for i in range(-4 * 30, 4 * 40):
        k = F(i, 4)
        if abs((k + c) ** 2 - 4 * (a * k + b)) < F(1, 50) or a * k + b == 0:
            continue
        rts = np.roots([1, 0, -float(k + c), 0, float(a * k + b)])
        real = sorted(x.real for x in rts if abs(x.imag) < 1e-9)
        distinct = len(real) == 4 and min(real[i + 1] - real[i] for i in range(3)) > 1e-6
        inside = lo < k and (hi is None or k < hi)
        assert distinct == inside, (a, b, c, k)
    sumk = poly([1, c], "k")
    mid = "kx^2" if c == 0 else "(%s)x^2" % sumk
    eq = "x^4 − %s%s = 0" % (mid, tail([a, b], "k"))
    pk = poly([a, b], "k")
    rng = ("k > %d" % lo) if hi is None else ("%d < k < %d" % (lo, hi))
    b0 = a * k0 + b
    prompt = ("x에 대한 사차방정식 %s에 대하여 다음 물음에 답하시오. (단, k는 실수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) k = %d일 때, 이 방정식의 실근을 모두 구하시오.\n(2) 이 방정식이 서로 다른 네 실근을 갖도록 하는 k의 값의 범위를 구하시오.") % (eq, k0)
    conds = "D = (%s)^2 − 4(%s) > 0, (두 근의 합) = %s > 0, (두 근의 곱) = %s > 0" % (sumk, pk, sumk, pk) if c else "D = k^2 − 4(%s) > 0, (두 근의 합) = k > 0, (두 근의 곱) = %s > 0" % (pk, pk)
    model = ("(1) x^2 = t로 놓으면 t^2 − %dt + %d = 0, (t − %d)(t − %d) = 0이므로 x^2 = %d 또는 x^2 = %d, x = ±%d, ±%d. "
             "(2) t^2 − (%s)t + %s = 0이 서로 다른 두 양의 실근을 가져야 한다. %s. 세 조건을 모두 만족시키는 범위는 %s.") % (
        k0 + c, b0, s1 * s1, s2 * s2, s1 * s1, s2 * s2, s1, s2, sumk, pk, conds, rng)
    return dict(type="essay", prompt=prompt, answer="(1) x = ±%d, ±%d (2) %s" % (s1, s2, rng), h=72, model=model,
                keyPoints=["t = x^2 치환", "x = ±%d, ±%d" % (s1, s2), "t의 방정식이 서로 다른 두 양의 실근", "판별식·합·곱 조건", rng],
                rubric=[{"text": "(1) x^2 = t로 치환해 t = %d, %d를 구함" % (s1 * s1, s2 * s2), "points": 2}, {"text": "(1) x = ±%d, ±%d" % (s1, s2), "points": 2},
                        {"text": "(2) t에 대한 이차방정식이 서로 다른 두 양의 실근을 가져야 함을 앎", "points": 2},
                        {"text": "(2) 판별식 조건을 세워 풂", "points": 3},
                        {"text": "(2) 두 근의 합 %s > 0, 두 근의 곱 %s > 0" % (sumk, pk), "points": 3}, {"text": "(2) 공통 범위 %s" % rng, "points": 2}],
                topic="사차방정식의 실근 조건", level="최상")



_BAT = {"0": 1, "1": 1, "2": 0, "3": 1, "4": 0, "5": 0, "6": 1, "7": 1, "8": 1, "9": 0}


def _josa_text(s):
    """수 바로 뒤의 조사를 읽는 소리에 맞게 고친다(3를 → 3을, 2은 → 2는, 6가 되도록 → 6이 되도록). x^2 처럼 지수 뒤는 '제곱'으로 읽는다."""
    def rep(m):
        pre, d, jo = m.group(1), m.group(2), m.group(3)
        bat = 1 if pre.endswith("^") else _BAT[d]
        pair = {"을": "을를", "를": "을를", "은": "은는", "는": "은는", "과": "과와", "와": "과와"}.get(jo)
        if pair:
            return pre + d + (pair[0] if bat else pair[1])
        if jo == "가" and bat:
            return pre + d + "이"
        return m.group(0)
    return re.sub(r"((?:^|[^\d])(?:\d*?))(\d)(을|를|은|는|과|와|가(?!지))", rep, s)


def _josa(o):
    if isinstance(o, str):
        return _josa_text(o)
    if isinstance(o, list):
        return [_josa(x) for x in o]
    if isinstance(o, dict):
        return {k: (v if k in ("figure",) else _josa(v)) for k, v in o.items()}
    return o


def josa_fixed(g):
    def w(r):
        return _josa(g(r))
    w.__name__ = g.__name__
    return w


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
GEN = [josa_fixed(g) for g in GEN]
if __name__ == "__main__":
    run(META, GEN)
