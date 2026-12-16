#!/usr/bin/env python3
"""공수1-09 행렬 — ③ 응용·심화 학교 시험형 20회 생성기 (출제팀 12).
공통수학1 범위만: 행렬의 뜻, 덧셈·뺄셈·실수배, 곱셈(교환법칙 불성립), 단위행렬, 거듭제곱. 역행렬·행렬식은 내지 않음."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re

META = dict(unit="h1-matrix", tag="공수1-09", title="행렬", grade="공통수학1")
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
BAT = {"0": 1, "1": 1, "2": 0, "3": 1, "4": 0, "5": 0, "6": 1, "7": 1, "8": 1, "9": 0}


def j(w, pair):
    w = str(w)
    t = w.rstrip(")]} ")
    return w + (pair[0] if BAT.get(t[-1], 0) else pair[1])


# ---------- 행렬 계산 (정수, 리스트의 리스트)
def mmul(A, B):
    assert len(A[0]) == len(B)
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def madd(A, B, a=1, b=1):
    return [[a * x + b * y for x, y in zip(ra, rb)] for ra, rb in zip(A, B)]


def msc(A, k):
    return [[k * x for x in row] for row in A]


def E2():
    return [[1, 0], [0, 1]]


def mpow(A, n):
    R = E2()
    for _ in range(n):
        R = mmul(R, A)
    return R


def tot(A):
    return sum(sum(r) for r in A)


def rnd(r, lo=-4, hi=5, rows=2, cols=2):
    return [[r.randint(lo, hi) for _ in range(cols)] for _ in range(rows)]


# ---------- 그림: 행렬을 괄호로 묶어 그린다
def esc(s):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"(^|[^\w])-(?=\d)", "\\1−", s)
    return re.sub(r"\^(\d+|[a-z])", r'<tspan dy="-5" font-size="9">\1</tspan><tspan dy="5"> </tspan>', s)


def tw(s):
    s = re.sub(r"\^(\d+|[a-z])", "x", str(s))
    return sum(7.6 if ord(ch) < 128 else 12 for ch in s)


def mats_svg(parts):
    """parts: 문자열(예: 'A =', '+', '=') 또는 행렬(2차원 리스트, 성분은 수나 문자열)"""
    rows = max((len(p) for p in parts if isinstance(p, list)), default=1)
    H = rows * 17 + 6
    mid = H / 2
    out, x = [], 2
    for p in parts:
        if isinstance(p, str):
            if p.startswith(" "):
                x += 10
                p = p.strip()
            out.append('<text x="%.1f" y="%.1f" font-size="13">%s</text>' % (x, mid + 4.5, esc(p)))
            x += tw(p) + 6
            continue
        nr, nc = len(p), len(p[0])
        cw = [max(tw(p[i][c]) for i in range(nr)) + 12 for c in range(nc)]
        top, bot = mid - nr * 17 / 2, mid + nr * 17 / 2
        out.append('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="#000" stroke-width="1.1"/>' % (x + 5, top, x - 1, mid, x + 5, bot))
        cx = x + 6
        for c in range(nc):
            for i in range(nr):
                out.append('<text x="%.1f" y="%.1f" font-size="12.5" text-anchor="middle">%s</text>' % (cx + cw[c] / 2, top + 17 * i + 13, esc(p[i][c])))
            cx += cw[c]
        out.append('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="#000" stroke-width="1.1"/>' % (cx, top, cx + 6, mid, cx, bot))
        x = cx + 12
    W = int(x + 2)
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H, W, H, "".join(out))


def mtxt(A):
    """풀이용 글자: (1, 2; 3, 4)"""
    return "(" + "; ".join(", ".join(str(x) for x in row) for row in A) + ")"


def mcb(r, ans, wrong, fmt=None, lo=None, hi=None):
    """정답 번호가 ①~⑤에 고루 가도록 오답 4개를 정답보다 작은 것·큰 것 개수에 맞춰 고른다(실수형 오답 우선, 모자라면 근처 값)."""
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    ws = []
    for w in wrong:
        if w != ans and w not in ws and ok(w):
            ws.append(w)
    if F(ans).denominator > 1:
        step = F(1, F(ans).denominator)
    else:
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
    return mc(r, ans, below[:nb] + above[:na], fmt=fmt, lo=lo, hi=hi)


def lc(terms, const=0):
    """일차식: lc([(2, 'x'), (-1, 'y')], 3) → '2x − y + 3'"""
    out = []
    for k, v in terms:
        if k == 0:
            continue
        body = (v if abs(k) == 1 else "%d%s" % (abs(k), v))
        out.append(("−" if k < 0 else "") + body if not out else (" − " if k < 0 else " + ") + body)
    if const or not out:
        out.append(str(const) if not out else (" − %d" % -const if const < 0 else " + %d" % const))
    return "".join(out)


def coef(k, v):
    return v if k == 1 else ("−" + v if k == -1 else "%d%s" % (k, v))


def lin2(a, b, u="x", v="y"):
    s = coef(a, u) if a else ""
    if b:
        t = coef(abs(b), v)
        s = (s + (" + " if b > 0 else " − ") + t) if s else (t if b > 0 else "−" + t)
    return s or "0"


# ------------------------------------------------------------------ 선택형
def q1(r):
    shape = r.choice([(2, 3), (3, 2), (2, 2), (3, 3)])
    form = r.choice(["pi + qj", "pi − qj", "i^2 − j", "ij + c", "i + j (i ≥ j), i − j (i < j)"])
    p, q, c = r.randint(1, 3), r.randint(1, 3), r.randint(-3, 3)
    if form == "pi + qj":
        f = lambda i, jj: p * i + q * jj; ftxt = "%s + %s" % (coef(p, "i"), coef(q, "j"))
    elif form == "pi − qj":
        f = lambda i, jj: p * i - q * jj; ftxt = "%s − %s" % (coef(p, "i"), coef(q, "j"))
    elif form == "i^2 − j":
        f = lambda i, jj: i * i - q * jj; ftxt = "i^2 − %s" % coef(q, "j")
    elif form == "ij + c":
        c = c or 2
        f = lambda i, jj: i * jj + c; ftxt = "ij %s %d" % ("+" if c > 0 else "−", abs(c))
    else:
        f = lambda i, jj: i + jj if i >= jj else i - jj; ftxt = None
    m, n = shape
    A = [[f(i, jj) for jj in range(1, n + 1)] for i in range(1, m + 1)]
    ans = tot(A)
    At = [[f(jj, i) for jj in range(1, m + 1)] for i in range(1, n + 1)]   # i, j 를 바꿔 쓴 실수
    wrong = [tot(At), sum(A[0]), ans + A[0][0], ans - A[-1][-1], sum(A[i][i] for i in range(min(m, n)))]
    ch, a = mcb(r, ans, wrong)
    cond = ("(i, j) 성분 aᵢⱼ가 aᵢⱼ = %s" % ftxt) if ftxt else "(i, j) 성분 aᵢⱼ가 i ≥ j일 때 aᵢⱼ = i + j, i < j일 때 aᵢⱼ = i − j"
    return dict(type="mc", prompt="%d × %d 행렬 A의 %s일 때, 행렬 A의 모든 성분의 합은? (단, i = %s, j = %s)" % (
        m, n, cond, ", ".join(map(str, range(1, m + 1))), ", ".join(map(str, range(1, n + 1)))),
                choices=ch, answer=a, why="A = %s이므로 모든 성분의 합은 %d." % (mtxt(A), ans), topic="행렬의 뜻과 성분", level="하")


def q2(r):
    while True:
        x, y = r.randint(-5, 6), r.randint(-5, 6)
        a1, b1, a2, b2 = r.choice([1, 2]), r.choice([1, 2, -1]), r.choice([1, 2, 3]), r.choice([-1, -2, 1])
        if a1 * b2 - a2 * b1 != 0 and x != y and x * y != 0:
            break
    k1, k2 = r.randint(-3, 5), r.randint(-3, 5)
    L = [[lin2(a1, b1), str(k1)], [str(k2), lin2(a2, b2)]]
    R = [[str(a1 * x + b1 * y), str(k1)], [str(k2), str(a2 * x + b2 * y)]]
    sols = [(u, v) for u in range(-30, 31) for v in range(-30, 31) if a1 * u + b1 * v == a1 * x + b1 * y and a2 * u + b2 * v == a2 * x + b2 * y]
    assert sols == [(x, y)]
    ask = r.choice(["xy", "x − y", "x^2 + y^2"])
    val = {"xy": lambda u, v: u * v, "x − y": lambda u, v: u - v, "x^2 + y^2": lambda u, v: u * u + v * v}[ask]
    ans = val(x, y)
    wrong = [val(y, x), val(-x, y), val(x, -y), ans + 2, ans - 2, x + y]
    ch, a = mcb(r, ans, wrong, lo=0 if ask == "x^2 + y^2" else None)
    return dict(type="mc", prompt="두 행렬이 서로 같을 때, 실수 x, y에 대하여 %s의 값은?" % ask, figure=mats_svg([L, "=", R]), choices=ch, answer=a,
                why="대응하는 성분이 같으므로 %s = %d, %s = %d. 연립하면 x = %d, y = %d. %s = %d." % (lin2(a1, b1), a1 * x + b1 * y, lin2(a2, b2), a2 * x + b2 * y, x, y, ask, ans),
                topic="서로 같은 행렬", level="하")


def q3(r):
    A, B = rnd(r), rnd(r)
    k, l = r.choice([2, 3, -1, -2]), r.choice([1, 2, -1, 3])
    C = madd(A, B, k, l)
    ask = r.choice(["합", "성분"])
    if ask == "합":
        ans = tot(C); txt = "모든 성분의 합은?"
        wrong = [tot(madd(A, B, k, -l)), tot(madd(A, B, l, k)), tot(madd(A, B, 1, 1)), tot(madd(A, B, k, l)) + k, tot(madd(A, B, -k, l))]
    else:
        i, jj = r.randint(0, 1), r.randint(0, 1)
        ans = C[i][jj]; txt = "(%d, %d) 성분은?" % (i + 1, jj + 1)
        wrong = [madd(A, B, k, -l)[i][jj], madd(A, B, l, k)[i][jj], C[jj][i], C[1 - i][jj], k * A[i][jj] - l * B[i][jj] + 1]
    ch, a = mcb(r, ans, wrong)
    expr = "%sA %s %sB" % ("" if k == 1 else ("−" if k == -1 else str(k).replace("-", "−")), "+" if l > 0 else "−", "" if abs(l) == 1 else str(abs(l)))
    return dict(type="mc", prompt="두 행렬 A, B에 대하여 행렬 %s의 %s" % (expr, txt), figure=mats_svg(["A =", A, "  B =", B]), choices=ch, answer=a,
                why="%s = %s." % (expr, mtxt(C)), topic="행렬의 덧셈·뺄셈과 실수배", level="하")


def q4(r):
    while True:
        a, b = r.choice([2, 3, 4]), r.choice([1, -1, 2])
        if a != b:
            break
    X, A = rnd(r, -3, 4), rnd(r, -3, 4)
    B = madd(X, A, a - b, -a)            # a(X − A) = bX + B  ⇔  B = (a − b)X − aA
    # 확인: 식에 X 를 넣으면 성립하고, 해는 하나뿐(a ≠ b)
    assert madd(X, A, a, -a) == madd(X, B, b, 1)
    ask = r.choice(["합", "성분"])
    if ask == "합":
        ans = tot(X); txt = "행렬 X의 모든 성분의 합은?"
        wrong = [tot(madd(B, A, 1, -a)) // (a - b) if tot(madd(B, A, 1, -a)) % (a - b) == 0 else ans + 3, tot(madd(B, A, 1, a)), tot(B) + tot(A), -ans, ans + 1]
    else:
        i, jj = r.randint(0, 1), r.randint(0, 1)
        ans = X[i][jj]; txt = "행렬 X의 (%d, %d) 성분은?" % (i + 1, jj + 1)
        wrong = [X[jj][i], B[i][jj] + a * A[i][jj], B[i][jj] - a * A[i][jj], -ans, ans + 1]
    ch, an = mcb(r, ans, wrong)
    bb = "X" if b == 1 else ("−X" if b == -1 else "%dX" % b)
    return dict(type="mc", prompt="두 행렬 A, B에 대하여 등식 %d(X − A) = %s + B를 만족시키는 %s" % (a, bb, txt), figure=mats_svg(["A =", A, "  B =", B]), choices=ch, answer=an,
                why="%dX − %dA = %s + B에서 %sX = %dA + B, X = %s." % (a, a, bb, "" if a - b == 1 else str(a - b), a, mtxt(X)), topic="행렬의 연산(행렬에 대한 등식)", level="하")


def q5(r):
    shape = r.choice(["22", "23"])
    if shape == "22":
        A, B = rnd(r, -3, 4), rnd(r, -3, 4)
    else:
        A, B = rnd(r, -2, 3, 2, 3), rnd(r, -2, 3, 3, 2)
    C = mmul(A, B)
    ask = r.choice(["합", "성분"])
    if ask == "합":
        ans = tot(C); txt = "행렬 AB의 모든 성분의 합은?"
        D = mmul(B, A)
        wrong = [tot(D), sum(A[i][k] * B[i][k] for i in range(2) for k in range(len(B[0]))) if shape == "22" else tot(A) * tot(B) // 4, tot(A) * tot(B), ans + 2, ans - 2]
    else:
        i, jj = r.randint(0, 1), r.randint(0, 1)
        ans = C[i][jj]; txt = "행렬 AB의 (%d, %d) 성분은?" % (i + 1, jj + 1)
        wrong = [C[jj][i], C[1 - i][jj], sum(A[i][k] * B[jj][k] for k in range(len(B))) if shape == "22" else ans + 3, A[i][jj] * B[i][jj], ans + 1]
    ch, a = mcb(r, ans, wrong)
    return dict(type="mc", prompt="두 행렬 A, B에 대하여 %s" % txt, figure=mats_svg(["A =", A, "  B =", B]), choices=ch, answer=a,
                why="AB = %s." % mtxt(C), topic="행렬의 곱셈", level="중")


def defined(expr, dims):
    cur = None
    for ch in expr:
        if ch == "²":
            if cur[0] != cur[1]:
                return False
            continue
        d = dims[ch]
        if cur is None:
            cur = d
        elif cur[1] == d[0]:
            cur = (cur[0], d[1])
        else:
            return False
    return True


def q6(r):
    exprs = ["AB", "BA", "AC", "CA", "BC", "CB", "A²", "B²", "C²", "ABC", "CBA", "BAC", "ACB"]
    while True:
        sizes = [(a, b) for a in (1, 2, 3) for b in (1, 2, 3) if (a, b) != (1, 1)]
        dims = {"A": r.choice(sizes), "B": r.choice(sizes), "C": r.choice(sizes)}
        mode = r.choice(["정의됨", "정의 안 됨"])
        good = [e for e in exprs if defined(e, dims) == (mode == "정의됨")]
        bad = [e for e in exprs if defined(e, dims) != (mode == "정의됨")]
        if good and len(bad) >= 4 and len(set(dims.values())) == 3:
            break
    key = r.choice(good)
    opts = [key] + r.sample(bad, 4)
    opts.sort(key=exprs.index)
    # 확인: 실제 크기의 행렬을 만들어 곱해 보아 정의 여부가 맞는지
    for e in opts:
        try:
            Ms = {k: [[1] * d[1] for _ in range(d[0])] for k, d in dims.items()}
            cur = None
            for ch in e:
                if ch == "²":
                    cur = mmul(cur, cur); continue
                cur = Ms[ch] if cur is None else mmul(cur, Ms[ch])
            ok = True
        except (AssertionError, IndexError):
            ok = False
        assert ok == defined(e, dims)
    show = [o.replace("²", "^2") for o in opts]
    desc = ", ".join("%s는 %d × %d 행렬" % (k, *dims[k]) for k in "ABC")
    return dict(type="mc", prompt="세 행렬 A, B, C에 대하여 %s일 때, 다음 중 %s 것은?" % (desc, "곱이 정의되는" if mode == "정의됨" else "곱이 정의되지 않는"),
                choices=show, answer=str(opts.index(key) + 1), why="앞 행렬의 열의 개수와 뒤 행렬의 행의 개수가 같아야 곱이 정의된다(X^2은 X가 정사각행렬일 때만). 보기 가운데 %s만 %s." % (
                    key.replace("²", "^2"), "곱이 정의된다" if mode == "정의됨" else "곱이 정의되지 않는다"), topic="행렬의 곱이 정의될 조건", level="하")


def q7(r):
    kind = r.choice(["위", "아래", "대각"])
    if kind == "위":
        k = r.choice([1, 2, 3, -1, -2]); A = [[1, k], [0, 1]]
    elif kind == "아래":
        k = r.choice([1, 2, 3, -1, -2]); A = [[1, 0], [k, 1]]
    else:
        p, q = r.choice([(1, 2), (-1, 2), (2, -1), (1, -2), (-1, 3), (3, 1)])
        A = [[p, 0], [0, q]]
    n = r.randint(5, 20) if kind != "대각" else r.randint(4, 8)
    An = mpow(A, n)
    ans = tot(An)
    if kind == "대각":
        wrong = [p * n + q * n, p ** (n - 1) + q ** (n - 1), p ** (n + 1) + q ** (n + 1), (p + q) ** n, ans + 2]
        rule = "A^n = (%s^%d, 0; 0, %s^%d)" % (p if p > 0 else "(%d)" % p, n, q if q > 0 else "(%d)" % q, n)
    else:
        wrong = [2 + k * (n - 1), 2 + k * (n + 1), 2 * n + k, n * k, 2 + 2 * n * k]
        rule = "A^2, A^3, …을 계산하면 A^n = %s" % mtxt([[1, n * k], [0, 1]] if kind == "위" else [[1, 0], [n * k, 1]])
    ch, a = mcb(r, ans, wrong)
    return dict(type="mc", prompt="행렬 A에 대하여 행렬 A^%d의 모든 성분의 합은?" % n, figure=mats_svg(["A =", A]), choices=ch, answer=a,
                why="%s이므로 모든 성분의 합은 %d." % (rule, ans), topic="행렬의 거듭제곱", level="중")


def q8(r):
    while True:
        A, B = rnd(r, -3, 4), rnd(r, -3, 4)
        x, y = r.randint(-4, 5), r.randint(-4, 5)
        vA = [A[0][0], A[0][1], A[1][0], A[1][1]]
        vB = [B[0][0], B[0][1], B[1][0], B[1][1]]
        indep = any(vA[i] * vB[jj] - vA[jj] * vB[i] != 0 for i in range(4) for jj in range(4))
        if indep and x * y != 0 and x != y:
            break
    C = madd(A, B, x, y)
    sols = [(u, v) for u in range(-30, 31) for v in range(-30, 31) if madd(A, B, u, v) == C]
    assert sols == [(x, y)]
    ask = r.choice(["x + y", "xy"])
    ans = x + y if ask == "x + y" else x * y
    wrong = [x - y if ask == "x + y" else -ans, y - x, ans + 1, ans - 1, (x * y if ask == "x + y" else x + y)]
    ch, a = mcb(r, ans, wrong)
    return dict(type="mc", prompt="세 행렬 A, B, C에 대하여 xA + yB = C를 만족시키는 실수 x, y가 있을 때, %s의 값은?" % ask,
                figure=mats_svg(["A =", A, " B =", B, " C =", C]), choices=ch, answer=a,
                why="성분을 비교하여 x, y에 대한 연립방정식을 풀면 x = %d, y = %d. %s = %d." % (x, y, ask, ans), topic="행렬의 실수배와 연립방정식", level="중")


COMM = [("(A + B)^2 = A^2 + 2AB + B^2", lambda A, B: mpow(madd(A, B), 2) == madd(madd(mmul(A, A), mmul(A, B), 1, 2), mmul(B, B))),
        ("(A − B)^2 = A^2 − 2AB + B^2", lambda A, B: mpow(madd(A, B, 1, -1), 2) == madd(madd(mmul(A, A), mmul(A, B), 1, -2), mmul(B, B))),
        ("(A + B)(A − B) = A^2 − B^2", lambda A, B: mmul(madd(A, B), madd(A, B, 1, -1)) == madd(mmul(A, A), mmul(B, B), 1, -1)),
        ("AB = BA", lambda A, B: mmul(A, B) == mmul(B, A))]


def q9(r):
    while True:
        A = rnd(r, -2, 3)
        if A[0][1] == 0 and A[1][0] == 0:
            continue
        if r.random() < 0.5:
            al, be = r.choice([1, -1, 2]), r.randint(-2, 2)
            B = madd(A, E2(), al, be)
        else:
            B = rnd(r, -2, 3)
        if A == B or B == madd(E2(), E2(), 0, 0):
            continue
        s1 = r.choice(["합", "성분"])
        if s1 == "합":
            v = tot(mmul(A, B)); t1 = "행렬 AB의 모든 성분의 합은 %s이다." % str(v).replace("-", "−")
            f1 = "행렬 AB의 모든 성분의 합은 %s이다." % str(tot(mmul(B, A)) if tot(mmul(B, A)) != v else v + 1).replace("-", "−")
        else:
            v = mmul(A, A)[0][1]; t1 = "행렬 A^2의 (1, 2) 성분은 %s이다." % str(v).replace("-", "−")
            f1 = "행렬 A^2의 (1, 2) 성분은 %s이다." % str(v + A[0][1] if A[0][1] else v + 1).replace("-", "−")
        s2, test2 = r.choice(COMM)
        tr, dt = A[0][0] + A[1][1], A[0][0] * A[1][1] - A[0][1] * A[1][0]
        lhs = mmul(A, A)
        cands = [(tr, -dt), (tr, dt), (-tr, -dt), (tr + 1, -dt)]
        truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
        st1 = t1 if truth[0] else f1
        pq = cands[0] if truth[2] else r.choice([c for c in cands[1:] if madd(A, E2(), c[0], c[1]) != lhs] or [cands[3]])
        st3 = "A^2 = %s" % ("%sA" % ("" if pq[0] == 1 else ("−" if pq[0] == -1 else str(pq[0]).replace("-", "−"))) if pq[0] else "") + \
              ("" if pq[1] == 0 else ((" + " if pq[1] > 0 else " − ") if pq[0] else ("" if pq[1] > 0 else "−")) + ("" if abs(pq[1]) == 1 else str(abs(pq[1]))) + "E")
        if st3 == "A^2 = ":
            continue
        real = [st1 == t1, test2(A, B), madd(A, E2(), pq[0], pq[1]) == lhs]
        if tuple(int(x) for x in real) == truth:
            break
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="두 행렬 A, B에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은? (단, E는 단위행렬이다.)", figure=mats_svg(["A =", A, "  B =", B]),
                box={"title": "보기", "lines": ["ㄱ. " + st1, "ㄴ. " + s2, "ㄷ. " + st3]}, choices=opts, answer=str(opts.index(key) + 1),
                why="AB = %s, BA = %s, A^2 = %s. ㄱ. %s ㄴ. %s ㄷ. %s 따라서 옳은 것은 %s." % (
                    mtxt(mmul(A, B)), mtxt(mmul(B, A)), mtxt(lhs), "옳다." if truth[0] else "옳지 않다(계산한 값과 다르다).",
                    "AB = BA이므로 성립한다." if truth[1] else "AB ≠ BA이므로 성립하지 않는다(곱셈의 교환법칙이 성립해야 하는 등식).",
                    "성분을 비교하면 성립한다." if truth[2] else "우변을 계산하면 %s이 되어 A^2과 다르다." % mtxt(madd(A, E2(), pq[0], pq[1])), key),
                topic="행렬의 곱셈의 성질", level="상")


def q10(r):
    shops = r.choice([("가", "나"), ("A", "B")])
    goods = r.choice([("사과", "배"), ("연필", "공책"), ("빵", "우유")])
    Pm = [[r.randint(2, 9) * 10 for _ in range(2)] for _ in range(2)]
    pr = [r.choice([5, 6, 7, 8, 9, 10, 12, 15]) * 100 for _ in range(2)]
    while pr[0] == pr[1]:
        pr[1] = r.choice([5, 6, 7, 8, 9, 10, 12, 15]) * 100
    Q = [[pr[0]], [pr[1]]]
    PQ = mmul(Pm, Q)
    i = r.randint(0, 1)
    ans = PQ[i][0]
    wrong = [Pm[i][0] * pr[1] + Pm[i][1] * pr[0], PQ[1 - i][0], Pm[0][i] * pr[0] + Pm[1][i] * pr[1], (Pm[i][0] + Pm[i][1]) * (pr[0] + pr[1]) // 2, PQ[0][0] + PQ[1][0]]
    ch, a = mcb(r, ans, wrong)
    return dict(type="mc", prompt="다음 표는 두 가게 %s, %s에서 하루 동안 판매한 %s, %s의 개수이다. %s 1개의 가격은 %d원, %s 1개의 가격은 %d원이고, 표를 나타내는 2 × 2 행렬을 P, "
                "%s, %s의 가격을 차례로 성분으로 하는 2 × 1 행렬을 Q라 할 때, 행렬 PQ의 (%d, 1) 성분은? (단, P의 1행은 가게 %s, 1열은 %s이다.)" % (
                    shops[0], shops[1], goods[0], goods[1], goods[0], pr[0], goods[1], pr[1], goods[0], goods[1], i + 1, shops[0], goods[0]),
                table={"head": ["가게", goods[0], goods[1]], "rows": [[shops[0], str(Pm[0][0]), str(Pm[0][1])], [shops[1], str(Pm[1][0]), str(Pm[1][1])]]},
                choices=ch, answer=a, why="(%d, 1) 성분은 가게 %s의 하루 판매 금액: %d × %d + %d × %d = %d." % (i + 1, shops[i], Pm[i][0], pr[0], Pm[i][1], pr[1], ans),
                topic="행렬의 곱셈의 활용", level="중상")


def q11(r):
    while True:
        p, q = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, -1, -3, 4])
        s = r.randint(1, 4)
        c = s * s + p * q
        if c != 0 and c != s * s:
            break
    ask = r.choice(["ab", "a^2 + b^2"])
    ans = -s * s if ask == "ab" else 2 * s * s
    sols = [(a, b) for a in range(-12, 13) for b in range(-12, 13) if mpow([[a, p], [q, b]], 2) == [[c, 0], [0, c]]]
    assert sols and all((a * b if ask == "ab" else a * a + b * b) == ans for a, b in sols)
    wrong = [s * s, c, -c, p * q, -p * q, 2 * c, ans - 1]
    ch, k = mcb(r, ans, wrong, lo=0 if ask == "a^2 + b^2" else None)
    return dict(type="mc", prompt="행렬 A가 A^2 = %sE를 만족시킬 때, 실수 a, b에 대하여 %s의 값은? (단, E는 단위행렬이다.)" % ("" if c == 1 else ("−" if c == -1 else str(c).replace("-", "−")), ask),
                figure=mats_svg(["A =", [["a", p], [q, "b"]]]), choices=ch, answer=k,
                why="A^2 = (%s, %s(a + b); %s(a + b), %s). (1, 2) 성분에서 a + b = 0, (1, 1) 성분에서 a^2 = %d. b = −a이므로 %s = %d." % (
                    lc([(1, "a^2")], p * q), "" if p == 1 else ("−" if p == -1 else str(p)), "" if q == 1 else ("−" if q == -1 else str(q)), lc([(1, "b^2")], p * q), s * s, ask, ans),
                topic="행렬의 거듭제곱과 미정계수", level="상")


POOL = []
for a in range(-2, 3):
    for b in range(-2, 3):
        for c in range(-2, 3):
            for d in range(-2, 3):
                A = [[a, b], [c, d]]
                if b == 0 and c == 0:
                    continue
                M, per = A, None
                for k in range(1, 13):
                    if M == E2():
                        per = k; break
                    M = mmul(M, A)
                if per in (3, 4, 6):
                    POOL.append((A, per))


def q12(r):
    A, per = r.choice(POOL)
    kind = r.choice(["개수", "합"])
    if kind == "개수":
        N = r.choice([50, 60, 80, 100, 120])
        good = [n for n in range(1, N + 1) if mpow(A, n) == E2()]
        assert all(n % per == 0 for n in good)
        ans = len(good)
        neg = [n for n in range(1, N + 1) if mpow(A, n) == msc(E2(), -1)]
        wrong = [N // (per // 2) if per % 2 == 0 else N // per + 1, ans + 1, ans - 1, len(neg) + ans, N // (per + 1)]
        txt = "A^n = E를 만족시키는 %d 이하의 자연수 n의 개수는?" % N
        why = "A^2, A^3, …을 계산하면 A^%d = E가 처음 나온다. %d 이하의 %d의 배수는 %d개." % (per, N, per, ans)
    else:
        n = r.choice([2025, 2026, 2027, 2028, 2030, 2031, 100, 101, 50])
        An = mpow(A, n)
        ans = tot(An)
        wrong = [tot(mpow(A, n % per + 1)), tot(mpow(A, (n - 1) % per)), -ans, ans + 2, tot(A) * n % 7]
        txt = "행렬 A^%d의 모든 성분의 합은?" % n
        why = "A^2, A^3, …을 계산하면 A^%d = E(단위행렬)이므로 %d = %d × %d%s에서 A^%d = %s = %s. 모든 성분의 합 %d." % (per, n, per, n // per, " + %d" % (n % per) if n % per else "", n, "A^%d" % (n % per) if n % per else "E", mtxt(An), ans)
    ch, k = mcb(r, ans, wrong, lo=0 if kind == "개수" else None)
    return dict(type="mc", prompt="행렬 A에 대하여 %s%s" % (txt, " (단, E는 단위행렬이다.)" if kind == "개수" else ""), figure=mats_svg(["A =", A]), choices=ch, answer=k, why=why,
                topic="행렬의 거듭제곱(주기)", level="상", src="모의고사 변형")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        M = rnd(r, -3, 4)
        x, y = r.randint(-5, 5), r.randint(-5, 5)
        if M[0][0] * M[1][1] - M[0][1] * M[1][0] != 0 and x * y != 0:
            break
    v = mmul(M, [[x], [y]])
    sols = [(u, w) for u in range(-30, 31) for w in range(-30, 31) if mmul(M, [[u], [w]]) == v]
    assert sols == [(x, y)]
    ask = r.choice(["x + y", "xy", "x − y"])
    ans = {"x + y": x + y, "xy": x * y, "x − y": x - y}[ask]
    return dict(type="short", prompt="등식을 만족시키는 실수 x, y에 대하여 %s의 값을 구하시오." % ask, figure=mats_svg([M, [["x"], ["y"]], "=", v]),
                answer=str(ans), accept=[str(ans).replace("-", "−")],
                why="%s = %d, %s = %d를 연립하면 x = %d, y = %d. %s = %d." % (lin2(M[0][0], M[0][1]), v[0][0], lin2(M[1][0], M[1][1]), v[1][0], x, y, ask, ans),
                topic="행렬의 곱셈과 연립방정식", level="중")


def s14(r):
    A, B = rnd(r, -3, 4), rnd(r, -3, 4)
    S, D = madd(A, B), madd(A, B, 1, -1)
    assert madd(S, D) == msc(A, 2) and madd(S, D, 1, -1) == msc(B, 2)
    AB = mmul(A, B)
    ask = r.choice(["AB", "BA"])
    M = AB if ask == "AB" else mmul(B, A)
    ans = tot(M)
    return dict(type="essay", prompt="두 행렬 A, B가 다음을 만족시킬 때, 행렬 %s의 모든 성분의 합을 구하시오. (풀이 과정을 쓰시오.)" % ask,
                figure=mats_svg(["A + B =", S, "  A − B =", D]), answer=str(ans), h=44,
                model="두 식을 더하면 2A = %s, A = %s. 빼면 2B = %s, B = %s. %s = %s이므로 모든 성분의 합은 %d." % (mtxt(madd(S, D)), mtxt(A), mtxt(madd(S, D, 1, -1)), mtxt(B), ask, mtxt(M), ans),
                keyPoints=["A = %s" % mtxt(A), "B = %s" % mtxt(B), "%s = %s" % (ask, mtxt(M)), "합 %d" % ans],
                rubric=[{"text": "A = %s" % mtxt(A), "points": 2}, {"text": "B = %s" % mtxt(B), "points": 2},
                        {"text": "%s = %s 계산" % (ask, mtxt(M)), "points": 2}, {"text": "모든 성분의 합 %d" % ans, "points": 2}],
                topic="행렬의 연산", level="중상")


def s15(r):
    while True:
        a, b = r.choice([2, 3, -2]), r.choice([1, 2, 3])
        n = r.randint(4, 7)
        V = n * a ** (n - 1) * b
        hits = [m for m in range(1, 40) if mpow([[a, b], [0, a]], m)[0][1] == V]
        if hits == [n]:
            break
    A = [[a, b], [0, a]]
    A2, A3 = mpow(A, 2), mpow(A, 3)
    for m in range(1, 10):
        assert mpow(A, m) == [[a ** m, m * a ** (m - 1) * b], [0, a ** m]]
    prompt = ("행렬 A에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) A^2, A^3을 구하시오.\n(2) 행렬 A^n의 (1, 2) 성분이 %d일 때, 자연수 n의 값을 구하시오.") % V
    pa = str(a) if a > 0 else "(%d)" % a
    return dict(type="essay", prompt=prompt, figure=mats_svg(["A =", A]), answer="(1) A^2 = %s, A^3 = %s (2) n = %d" % (mtxt(A2), mtxt(A3), n), h=60,
                model="(1) A^2 = %s, A^3 = %s. (2) 규칙에서 A^n = (%s^n, %d × n × %s^(n−1); 0, %s^n). n × %s^(n−1) × %d = %d를 만족시키는 자연수는 n = %d." % (
                    mtxt(A2), mtxt(A3), pa, b, pa, pa, pa, b, V, n),
                keyPoints=["A^2 = %s" % mtxt(A2), "A^3 = %s" % mtxt(A3), "A^n의 (1, 2) 성분 %d × n × %s^(n−1)" % (b, pa), "n = %d" % n],
                rubric=[{"text": "(1) A^2 = %s" % mtxt(A2), "points": 2}, {"text": "(1) A^3 = %s" % mtxt(A3), "points": 2},
                        {"text": "(2) A^n의 (1, 2) 성분이 %d × n × %s^(n−1)임을 규칙으로 찾음" % (b, pa), "points": 3}, {"text": "(2) n = %d" % n, "points": 3}],
                topic="행렬의 거듭제곱의 규칙", level="상")


def s16(r):
    """최상: A^2 − σA + E = O (σ = ±1) 를 만족시키는 정수 성분 찾기(경우 나누기) → A^3 = ∓E → 거듭제곱의 합(주기로 묶기)"""
    while True:
        sg = r.choice([1, -1])
        x = r.choice([1, 2, 3, 4] if sg == 1 else [0, 1, 2, 3])
        y = sg - x
        pq = x * y - 1
        p = r.choice([d for d in range(-13, 14) if d != 0 and pq % d == 0])
        q = pq // p
        if abs(p) != 1 or abs(q) <= 3 or r.random() < 0.3:
            break
    A = [[x, p], [q, y]]
    O = [[0, 0], [0, 0]]
    assert madd(madd(mmul(A, A), A, 1, -sg), E2()) == O
    # 확인: x > y 인 정수 해는 하나뿐
    sols = [(X, Y) for X in range(-40, 41) for Y in range(-40, 41) if X > Y and madd(madd(mmul([[X, p], [q, Y]], [[X, p], [q, Y]]), [[X, p], [q, Y]], 1, -sg), E2()) == O]
    assert sols == [(x, y)], sols
    A3 = mpow(A, 3)
    assert A3 == msc(E2(), -sg)
    per = 6 if sg == 1 else 3
    assert mpow(A, per) == E2()
    blk = O
    for m in range(1, per + 1):
        blk = madd(blk, mpow(A, m))
    assert blk == O
    rem = r.choice([1, 2, 4] if sg == 1 else [1, 2])
    N = per * r.randint(4, 15) + rem
    S = O
    for m in range(1, N + 1):
        S = madd(S, mpow(A, m))
    Sr = O
    for m in range(1, rem + 1):
        Sr = madd(Sr, mpow(A, m))
    assert S == Sr
    ans = tot(S)
    eq = "A^2 − A + E = O" if sg == 1 else "A^2 + A + E = O"
    prompt = ("행렬 A가 %s를 만족시킨다. 다음 물음에 답하시오. (단, x, y는 x > y인 정수이고, E는 단위행렬, O는 영행렬이다.) (풀이 과정을 쓰시오.)\n"
              "(1) x, y의 값을 구하시오.\n(2) 행렬 A^3을 구하고, 행렬 A + A^2 + A^3 + ⋯ + A^%d의 모든 성분의 합을 구하시오.") % (eq, N)
    sm = lambda v: str(v).replace("-", "−")
    quad = "x^2 %s x %s = 0" % ("−" if sg == 1 else "+", ("+ %d" % (pq + 1)) if pq + 1 > 0 else "− %d" % -(pq + 1)) if pq + 1 else "x^2 %s x = 0" % ("−" if sg == 1 else "+")
    a3 = "−E" if sg == 1 else "E"
    if sg == 1:
        how3 = "A^2 = A − E이므로 A^3 = A^2·A = A^2 − A = (A − E) − A = −E"
        cyc = "A^4 = −A, A^5 = −A^2, A^6 = E이므로 A + A^2 + ⋯ + A^6 = O이고, 여섯 개씩 묶으면 합이 O이다"
    else:
        how3 = "A^2 = −A − E이므로 A^3 = A^2·A = −A^2 − A = (A + E) − A = E"
        cyc = "A + A^2 + A^3 = A + (−A − E) + E = O이므로 세 개씩 묶으면 합이 O이다"
    left = " + ".join(["A", "A^2", "A^3", "A^4"][:rem])
    cf = lambda k: "" if k == 1 else ("−" if k == -1 else sm(k))
    c0 = ("+ %d" % pq) if pq > 0 else "− %d" % -pq
    model = ("(1) A^2 = (x^2 %s, %s(x + y); %s(x + y), y^2 %s)이다. %s의 (1, 2) 성분은 %s(x + y) %s = 0이므로 x + y = %s. "
             "(1, 1) 성분에서 %s, 곧 x = %s 또는 x = %s. y = %s − x이고 x > y이므로 x = %s, y = %s. "
             "(2) %s. %s. %d = %d × %d + %d이므로 구하는 행렬은 %s = %s이고, 모든 성분의 합은 %s.") % (
        c0, cf(p), cf(q), c0, eq, cf(p), ("− " if sg * p > 0 else "+ ") + sm(abs(p)), sm(sg), quad, sm(x), sm(y), "1" if sg == 1 else "−1", sm(x), sm(y),
        how3, cyc, N, per, N // per, rem, left, mtxt(S).replace("-", "−"), sm(ans))
    return dict(type="essay", prompt=prompt, figure=mats_svg(["A =", [["x", p], [q, "y"]]]),
                answer="(1) x = %s, y = %s (2) A^3 = %s, 모든 성분의 합 %s" % (sm(x), sm(y), a3, sm(ans)), h=72, model=model,
                keyPoints=["x + y = %s" % sm(sg), "x = %s, y = %s" % (sm(x), sm(y)), "A^3 = %s" % a3, "%d개씩 묶으면 합이 O" % per, "합 %s" % sm(ans)],
                rubric=[{"text": "(1) A^2을 계산해 %s의 성분을 비교하고 x + y의 값(%s)을 얻음" % (eq, sm(sg)), "points": 3},
                        {"text": "(1) x에 대한 이차방정식을 풀고 x > y 조건으로 x = %s, y = %s (x, y를 직접 대입해 찾아도 인정)" % (sm(x), sm(y)), "points": 3},
                        {"text": "(2) A^3 = %s (주어진 식을 이용하거나 직접 곱해서 구함)" % a3, "points": 3},
                        {"text": "(2) 거듭제곱이 되풀이됨을 이용해 %d개씩 묶으면 합이 영행렬임을 보임(또는 A^n을 차례로 구해 규칙을 씀)" % per, "points": 3},
                        {"text": "(2) 모든 성분의 합 %s" % sm(ans), "points": 2}],
                topic="행렬의 거듭제곱(관계식·주기)", level="최상", src="모의고사 변형")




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
