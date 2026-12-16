#!/usr/bin/env python3
"""공수1-06 이차방정식과 이차함수 — ③ 응용·심화 학교 시험형 20회 생성기 (출제팀 12)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re

META = dict(unit="h1-quadfn", tag="공수1-06", title="이차방정식과 이차함수", grade="공통수학1")
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def poly(cs, v="x"):
    """계수(높은 차수부터) → 'x^2 − 3x + 2'"""
    n, out = len(cs) - 1, []
    for i, c in enumerate(cs):
        e, c = n - i, F(c)
        if c == 0:
            continue
        mono = "" if e == 0 else (v if e == 1 else "%s^%d" % (v, e))
        a = abs(c)
        coef = ("" if a == 1 and e > 0 else fs(a))
        body = coef + mono
        if not out:
            out.append(("−" if c < 0 else "") + body)
        else:
            out.append((" − " if c < 0 else " + ") + body)
    return "".join(out) if out else "0"


BAT = {"0": 1, "1": 1, "2": 0, "3": 1, "4": 0, "5": 0, "6": 1, "7": 1, "8": 1, "9": 0, "m": 1, "n": 1, "l": 1}


def j(w, pair):
    """조사: j('x + 3', '이가') → 'x + 3이'  (수·문자 읽는 소리의 받침으로 고른다)"""
    w = str(w)
    t = w.rstrip(")]} ")
    if "^" in t[-4:] and t[-1].isdigit():
        bat = 1                      # x^2 → '제곱'
    else:
        bat = BAT.get(t[-1].lower(), 0) if t else 0
    return w + (pair[0] if bat else pair[1])


def sqform(s, p, c, v="x"):
    """s(v − p)^2 + c 를 보기 좋게"""
    p, c = F(p), F(c)
    lead = "" if s == 1 else ("−" if s == -1 else fs(s))
    inner = v if p == 0 else "(%s %s %s)" % (v, "−" if p > 0 else "+", fs(abs(p)))
    body = lead + inner + "^2"
    return body + ("" if c == 0 else (" + %s" % fs(c) if c > 0 else " − %s" % fs(-c)))


def sq(n):
    return n >= 0 and isqrt(n) ** 2 == n


def minmax(f, l, u, extra=()):
    pts = [F(l), F(u)] + [F(x) for x in extra if l <= x <= u]
    vals = [f(x) for x in pts]
    return max(vals), min(vals)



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
    p, q = sorted(r.sample([x for x in range(-6, 7) if x != 0], 2))
    a, b = -(p + q), p * q
    kind = r.choice(["a + b", "a − b", "ab"])
    val = {"a + b": lambda A, B: A + B, "a − b": lambda A, B: A - B, "ab": lambda A, B: A * B}[kind]
    ans = val(a, b)
    # 확인: x^2 + ax + b 에 p, q 대입하면 0
    assert p * p + a * p + b == 0 and q * q + a * q + b == 0
    wrong = [val(-a, b), val(a, -b), val(-a, -b), -ans, val(p + q, b + 1)]
    ch, k = mcb(r, ans, wrong)
    return dict(type="mc", prompt="이차함수 y = x^2 + ax + b의 그래프가 x축과 두 점 (%d, 0), (%d, 0)에서 만날 때, 상수 a, b에 대하여 %s의 값은?" % (p, q, kind),
                choices=ch, answer=k, why="이차방정식 x^2 + ax + b = 0의 두 근이 %d, %d이므로 a = %d, b = %d. %s = %d." % (p, q, a, b, kind, ans),
                topic="이차함수의 그래프와 x축의 교점", level="하")


def q2(r):
    while True:
        c = r.choice([1, 2, 3, 4])
        b = r.choice([4, 5, 6, 7, 8, 10, 12, 14])
        mode = r.choice(["두 점", "안 만남"])
        if mode == "두 점":
            cnt = sum(1 for k in range(1, 200) if b * b - 4 * c * k > 0)
            N = None
        else:
            N = r.choice([20, 25, 30, 40, 50])
            cnt = sum(1 for k in range(1, N + 1) if b * b - 4 * c * k < 0)
        if 2 <= cnt <= 30:
            break
    eq = "y = %s + k" % poly([c, b, 0])
    lim = F(b * b, 4 * c)
    if mode == "두 점":
        prompt = "이차함수 %s의 그래프가 x축과 서로 다른 두 점에서 만나도록 하는 자연수 k의 개수는?" % eq
        why = "판별식 %d − %dk > 0에서 k < %s. 자연수 k는 %d개." % (b * b, 4 * c, plain(lim), cnt)
        eqc = sum(1 for k in range(1, 200) if b * b - 4 * c * k >= 0)
    else:
        prompt = "이차함수 %s의 그래프가 x축과 만나지 않도록 하는 %d 이하의 자연수 k의 개수는?" % (eq, N)
        why = "판별식 %d − %dk < 0에서 k > %s. %d 이하의 자연수 k는 %d개." % (b * b, 4 * c, plain(lim), N, cnt)
        eqc = sum(1 for k in range(1, N + 1) if b * b - 4 * c * k <= 0)
    ch, a = mcb(r, cnt, [eqc, cnt + 1, cnt - 1, cnt + 2, cnt - 2], lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a, why=why, topic="이차함수의 그래프와 x축의 위치 관계", level="하")


def q3(r):
    while True:
        s = r.choice([1, -1])
        p = r.randint(-2, 3)
        t = r.randint(-5, 6)
        l = r.randint(-3, 2)
        u = l + r.randint(2, 5)
        f = lambda x: s * (x - p) ** 2 + t
        M, m = minmax(f, l, u, [p])
        if f(l) != f(u):
            break
    ans = M + m
    cs = [s, -2 * s * p, s * p * p + t]
    wrong = [f(l) + f(u), f(p) + max(f(l), f(u)), f(p) + min(f(l), f(u)), M - m, -ans]
    ch, a = mcb(r, ans, wrong)
    inside = l <= p <= u
    why = "y = %s%s. 최댓값 %d, 최솟값 %d이므로 합 %d." % (sqform(s, p, t),
          (", 꼭짓점의 x좌표 %s 범위 안에 있다" % j(p, "이가")) if inside else (", 꼭짓점의 x좌표 %s 범위 밖에 있어 양 끝에서 최대·최소" % j(p, "이가")), M, m, ans)
    return dict(type="mc", prompt="%d ≤ x ≤ %d에서 이차함수 y = %s의 최댓값을 M, 최솟값을 m이라 할 때, M + m의 값은?" % (l, u, poly(cs)),
                choices=ch, answer=a, why=why, topic="제한된 범위에서 이차함수의 최대·최소", level="하")


def q4(r):
    while True:
        a, b, m = r.randint(-6, 6), r.randint(-5, 8), r.choice([-3, -2, -1, 1, 2, 3, 4])
        if (a - m) % 2 == 0 and a != m:
            break
    h = (a - m) // 2
    k = b - h * h
    # 확인: x^2 + (a − m)x + (b − k) = 0 의 판별식 0
    assert (a - m) ** 2 - 4 * (b - k) == 0
    wrong = [b + h * h, b - ((a + m) // 2) ** 2 if (a + m) % 2 == 0 else b - (a + m) ** 2, b - (a - m) ** 2, -k, k + 1]
    ch, an = mcb(r, k, wrong)
    return dict(type="mc", prompt="이차함수 y = %s의 그래프와 직선 y = %s가 접할 때, 상수 k의 값은?" % (poly([1, a, b]), poly([m, 0]) + " + k"),
                choices=ch, answer=an, why="%s − k = 0의 판별식이 0: %d − 4(%d − k) = 0에서 k = %d." % (poly([1, a - m, b]), (a - m) ** 2, b, k),
                topic="이차함수의 그래프와 직선의 위치 관계", level="하")


def q5(r):
    while True:
        p, q = sorted(r.sample(range(-4, 6), 2))
        m, c = r.choice([-3, -2, -1, 1, 2, 3]), r.randint(-4, 5)
        a, b = m - (p + q), c + p * q
        if a != 0 and b != 0:
            break
    ans = a + b
    for x in (p, q):
        assert x * x + a * x + b == m * x + c
    wrong = [-(p + q) + p * q, (m + p + q) + c + p * q, m - (p + q) + p * q - c, -ans, a - b]
    ch, k = mcb(r, ans, wrong)
    line = poly([m, c])
    return dict(type="mc", prompt="이차함수 y = x^2 + ax + b의 그래프와 직선 y = %s 만나는 두 점의 x좌표가 %d, %d일 때, 상수 a, b에 대하여 a + b의 값은?" % (j(line, "이가"), p, q),
                choices=ch, answer=k, why="x^2 + ax + b = %s에서 x^2 + (a − (%d))x + b − (%d) = 0의 두 근이 %d, %d이므로 a = %d, b = %d. a + b = %d." % (line, m, c, p, q, a, b, ans),
                topic="이차함수의 그래프와 직선의 교점", level="중")


def q6(r):
    p = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
    L = r.choice([2, 4, 6, 8, 10])
    a, b = -2 * p, p * p - (L // 2) ** 2
    ask = r.choice(["a + b", "b − a"])
    ans = a + b if ask == "a + b" else b - a
    x1, x2 = p - L // 2, p + L // 2
    assert x1 * x1 + a * x1 + b == 0 and x2 * x2 + a * x2 + b == 0 and x2 - x1 == L
    bw = p * p - L * L
    wrong = [(a + bw) if ask == "a + b" else (bw - a), (-a + b) if ask == "a + b" else (b + a), (a + p * p) if ask == "a + b" else (p * p - a), -ans, ans + 2]
    ch, k = mcb(r, ans, wrong)
    return dict(type="mc", prompt="이차함수 y = x^2 + ax + b의 그래프의 축이 직선 x = %d이고, 그래프가 x축과 만나는 두 점 사이의 거리가 %d일 때, 상수 a, b에 대하여 %s의 값은?" % (p, L, ask),
                choices=ch, answer=k, why="두 교점의 x좌표는 %d ± %d, 즉 %d, %d이므로 a = %d, b = %d. %s = %d." % (p, L // 2, x1, x2, a, b, ask, ans),
                topic="이차함수의 그래프와 x축의 교점", level="중")


def rel_x(D):
    return "x축과 서로 다른 두 점에서 만난다" if D > 0 else ("x축에 접한다" if D == 0 else "x축과 만나지 않는다")


def q7(r):
    while True:
        p, q = r.randint(-3, 3), r.randint(-4, 9)
        m, n = r.choice([-2, -1, 1, 2, 3]), r.randint(-5, 5)
        l, u = r.randint(-2, 1), r.randint(2, 4)
        D1 = p * p - q
        D2 = (2 * p + m) ** 2 - 4 * (q - n)
        if p == m * 0 or D1 == D2:
            pass
        break
    f = lambda x: x * x - 2 * p * x + q
    _, mn = minmax(f, l, u, [p])
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    # ㄱ: x축과의 위치 관계
    opts1 = ["x축과 서로 다른 두 점에서 만난다", "x축에 접한다", "x축과 만나지 않는다"]
    s1 = rel_x(D1) if truth[0] else r.choice([o for o in opts1 if o != rel_x(D1)])
    opts2 = ["2이다", "1이다", "0이다"]
    t2 = "2이다" if D2 > 0 else ("1이다" if D2 == 0 else "0이다")
    s2 = t2 if truth[1] else r.choice([o for o in opts2 if o != t2])
    if truth[2]:
        v = mn
    else:
        cand = [f(p), f(l), f(u), mn + 1, mn - 1]
        v = r.choice([c for c in cand if c != mn])
    # 판정 다시: 문장마다 참/거짓을 코드로
    chk = [rel_x(D1) == s1, t2 == s2, v == mn]
    assert tuple(int(x) for x in chk) == truth
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    lines = ["ㄱ. y = f(x)의 그래프는 %s." % s1, "ㄴ. y = f(x)의 그래프와 직선 y = %s의 교점의 개수는 %s." % (poly([m, n]), s2),
             "ㄷ. %d ≤ x ≤ %d에서 f(x)의 최솟값은 %s이다." % (l, u, fs(v))]
    return dict(type="mc", prompt="이차함수 f(x) = %s에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % poly([1, -2 * p, q]),
                box={"title": "보기", "lines": lines}, choices=opts, answer=str(opts.index(key) + 1),
                why="ㄱ. f(x) = 0의 판별식 D/4 = %d이므로 그래프는 %s. ㄴ. f(x) = %s에서 %s = 0의 판별식이 %d이므로 교점은 %s개. ㄷ. f(x) = %s이고 꼭짓점의 x좌표 %d%s 최솟값은 %s. 따라서 옳은 것은 %s." % (
                    D1, rel_x(D1), poly([m, n]), poly([1, -(2 * p + m), q - n]), D2, t2[0], sqform(1, p, q - p * p), p,
                    "이(가) 범위 안에 있으므로" if l <= p <= u else "이(가) 범위 밖에 있으므로 범위의 끝에서", plain(mn), key),
                topic="이차함수의 그래프의 성질", level="중")


def q8(r):
    while True:
        a, b, k = r.randint(1, 6), r.randint(1, 6), r.randint(2, 12)
        ans = F(a * b * k * k, a + b)
        if a != b and ans.denominator == 1:
            break
    f = lambda x: a * x * x + b * (k - x) ** 2
    x0 = F(b * k, a + b)
    assert f(x0) == ans and all(f(x0 + F(d, 7)) > ans for d in (-3, -1, 1, 3))
    ans = int(ans)
    half = f(F(k, 2))
    wrong = [half, F(a * b * k * k, a + b + 1), F((a + b) * k * k, 4), a * k * k, b * k * k, F(k * k, 2)]
    ch, an = mcb(r, ans, [w for w in wrong if w > 0])
    sa = "" if a == 1 else str(a)
    sb = "" if b == 1 else str(b)
    return dict(type="mc", prompt="실수 x, y가 x + y = %s 만족시킬 때, %sx^2 + %sy^2의 최솟값은?" % (j(k, "을를"), sa, sb),
                choices=ch, answer=an, why="y = %d − x를 대입하면 %s. x = %s일 때 최솟값 %d." % (k, poly([a + b, -2 * b * k, b * k * k]), plain(x0), ans),
                topic="이차함수의 최대·최소의 활용", level="중")


def q9(r):
    while True:
        w = r.choice([2, 3, 4])
        s = r.randint(1, 6)
        c = r.randint(1, 12)
        m = c - s * s
        if s != w:
            break
    # 경우 나누기로 a 를 모두 구하고, 하나뿐인지 확인
    def minf(a):
        f = lambda x: x * x - 2 * a * x + c
        return minmax(f, 0, w, [a])[1]
    sols = set()
    for cand in (F(s), F(-s), F(w * w + c - m, 2 * w)):
        if minf(cand) == m:
            sols.add(cand)
    if c == m:
        raise AssertionError
    assert len(sols) == 1
    ans = sols.pop()
    trap = F(w * w + c - m, 2 * w) if ans == s else F(s)
    wrong = [trap, F(-s), F(s * s), F(w, 2), ans + 1, ans - 1]
    ch, k = mcb(r, ans, wrong)
    why = ("꼭짓점 x = a가 0 ≤ a ≤ %d이면 최솟값 %d − a^2 = %d에서 a = %d (조건 만족)." % (w, c, m, s) if ans == s else
           "0 ≤ a ≤ %d이면 a = %d이어야 하므로 모순. a > %d이면 최솟값 f(%d) = %d − %da = %d에서 a = %s." % (w, s, w, w, w * w + c, 2 * w, m, plain(ans)))
    return dict(type="mc", prompt="0 ≤ x ≤ %d에서 이차함수 f(x) = x^2 − 2ax + %d의 최솟값이 %d일 때, 상수 a의 값은?" % (w, c, m),
                choices=ch, answer=k, why=why, topic="최솟값이 주어진 이차함수(꼭짓점 위치 나누기)", level="상", src="모의고사 변형")


def q10(r):
    while True:
        m = r.randint(-6, 6)
        d = r.randint(abs(m) + 1, 10)
        if (d * d - m * m) % 4 == 0 and d * d > m * m:
            n = (d * d - m * m) // 4
            break
    al, be = F(m - d, 2), F(m + d, 2)
    assert al * al == m * al + n and be * be == m * be + n
    # 넓이: 원점과 두 점 (α, α^2), (β, β^2) — 신발끈 공식으로 한 번 더
    area = abs(al * be * be - be * al * al) / 2
    ans = F(n * d, 2)
    assert area == ans
    wrong = [F(n * d), F(n * abs(m), 2) if m else F(n, 2), F(d, 2), F(n * d, 4), F(n * n * d, 2)]
    ch, k = mcb(r, ans, wrong)
    return dict(type="mc", prompt="이차함수 y = x^2의 그래프와 직선 y = %s 만나는 두 점을 A, B라 할 때, 삼각형 OAB의 넓이는? (단, O는 원점이다.)" % j(poly([m, n]), "이가"),
                choices=ch, answer=k, why="%s = 0의 두 근 α, β에서 (β − α)^2 = (α + β)^2 − 4αβ = %d, β − α = %d. 직선의 y절편이 %d이므로 넓이 [[1/2]] × %d × %d = %s." % (
                    poly([1, -m, -n]), d * d, d, n, n, d, plain(ans)), topic="이차함수의 그래프와 직선(근과 계수의 관계)", level="상", src="모의고사 변형")


def q11(r):
    while True:
        a, b = r.choice([1, 2, 3]), r.choice([1, 2, 3])
        q = r.randint(-6, 2)
        p = q + r.randint(2, 12)
        m2 = F(4 * a * b * (p - q), a + b)
        n = F(a * p + b * q, a + b)
        if m2.denominator == 1 and n.denominator == 1:
            break
    # 확인: 두 이차방정식의 판별식이 모두 0
    assert m2 - 4 * a * (p - n) == 0 and m2 - 4 * b * (n - q) == 0
    ans = int(m2)
    wrong = [4 * (p - q), int(m2) // 2 if ans % 2 == 0 else ans + 3, 4 * a * b * (p - q), (p - q), ans * 2]
    ch, k = mcb(r, ans, wrong)
    return dict(type="mc", prompt="직선 y = mx + n이 두 이차함수 y = %s, y = %s의 그래프에 모두 접할 때, m^2의 값은? (단, m, n은 상수이다.)" % (poly([a, 0, p]), poly([-b, 0, q])),
                choices=ch, answer=k, why="%s = mx + n, %s = mx + n의 판별식이 모두 0: m^2 = %d(%d − n) = %d(n − (%d))에서 n = %d, m^2 = %d." % (
                    poly([a, 0, p]), poly([-b, 0, q]), 4 * a, p, 4 * b, q, int(n), ans), topic="두 그래프에 동시에 접하는 직선", level="상")


def q12(r):
    while True:
        h = r.choice([1, 2])
        l = r.randint(-2, h)
        u = r.randint(h + 1, h + 3)
        p = r.choice([-4, -2, 0, 2, 4, 6])
        c = r.randint(-3, 6)
        tf = lambda x: x * x - 2 * h * x
        tl, tu = -h * h, max(tf(l), tf(u))
        g = lambda t: t * t + p * t + c
        M, m = minmax(g, tl, tu, [F(-p, 2)])
        if tu > tl and M != m:
            break
    # 확인: x 를 촘촘히 잡아 t 범위, t 를 촘촘히 잡아 g 의 최대·최소
    xs = [F(l) + F(i, 60) * (u - l) for i in range(61)] + [F(h)]
    ts = [tf(x) for x in xs]
    assert min(ts) == tl and max(ts) == tu
    gs = [g(tl + F(i, 240) * (tu - tl)) for i in range(241)] + [g(F(-p, 2))] if tl <= F(-p, 2) <= tu else [g(tl + F(i, 240) * (tu - tl)) for i in range(241)]
    assert max(gs) == M and min(gs) == m
    ans = M + m
    gfree = g(F(-p, 2))
    wrong = [g(tf(l)) + g(tf(u)), M + gfree, M - m, max(g(tf(l)), g(tf(u))) + min(g(tf(l)), g(tf(u))) + 1, -ans]
    ch, k = mcb(r, ans, wrong)
    inner = poly([1, -2 * h, 0])
    pt = "" if p == 0 else (" + %d(%s)" % (p, inner) if p > 0 else " − %d(%s)" % (-p, inner))
    ct = "" if c == 0 else (" + %d" % c if c > 0 else " − %d" % -c)
    return dict(type="mc", prompt="%d ≤ x ≤ %d에서 함수 y = (%s)^2%s%s의 최댓값을 M, 최솟값을 m이라 할 때, M + m의 값은?" % (l, u, inner, pt, ct),
                choices=ch, answer=k, why="t = %s로 놓으면 %d ≤ t ≤ %d. y = %s의 이 범위에서 최댓값 %d, 최솟값 %d이므로 %d." % (inner, tl, tu, poly([1, p, c], "t"), M, m, ans),
                topic="치환을 이용한 최대·최소", level="상", src="모의고사 변형")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a, k, n = r.randint(-5, 5), r.randint(-3, 8), r.randint(-6, 4)
        if k - n > 0 and a * a - 4 * (k - n) != 0:
            break
    ans = a * a - 4 * (k - n)
    # 확인: m = a ± 2√(k−n) 의 곱 (정수가 아닐 수도 있으니 (a)^2 − (2√(k−n))^2 로)
    assert a * a - 4 * (k - n) == ans
    line = "mx" + ("" if n == 0 else (" + %d" % n if n > 0 else " − %d" % -n))
    return dict(type="short", prompt="이차함수 y = %s의 그래프와 직선 y = %s 접하도록 하는 모든 실수 m의 값의 곱을 구하시오." % (poly([1, a, k]), j(line, "이가")),
                answer=str(ans), accept=[str(ans).replace("-", "−")],
                why="x^2 + (%d − m)x + %d = 0의 판별식 0: %s = 0. 이 식의 판별식 > 0이므로 서로 다른 두 실수 m, 곱 %d." % (a, k - n, poly([1, -2 * a, ans], "m"), ans),
                topic="접선 조건과 근과 계수의 관계", level="중")


def s14(r):
    while True:
        s = r.choice([1, -1])
        p = r.randint(-1, 3)
        l, u = p - r.randint(1, 3), p + r.randint(1, 4)
        k = r.randint(-6, 8)
        if (p - l) != (u - p):
            break
    f = lambda x: s * x * x + 2 * s * (-p) * x + k
    e = l if p - l > u - p else u
    M, m = minmax(f, l, u, [p])
    if s == 1:
        given, gname, want, wname = M, "최댓값", m, "최솟값"
        assert M == f(e) and m == f(p)
    else:
        given, gname, want, wname = m, "최솟값", M, "최댓값"
        assert m == f(e) and M == f(p)
    cs = [s, -2 * s * p, 0]
    head = poly(cs)
    vt = k - p * p if s == 1 else k + p * p
    prompt = "%d ≤ x ≤ %d에서 이차함수 f(x) = %s + k의 %s이 %d일 때, f(x)의 %s을 구하시오. (단, k는 상수이다.) (풀이 과정을 쓰시오.)" % (l, u, head, gname, given, wname)
    std = "f(x) = " + sqform(s, p, 0) + " + k" + ("" if p == 0 else (" − %d" % (p * p) if s == 1 else " + %d" % (p * p)))
    model = "%s. 꼭짓점의 x좌표 %s 범위 안에 있고, x = %s 꼭짓점에서 더 멀어서 x = %d일 때 %s을 갖는다. f(%d) = %d + k = %d에서 k = %d. %s은 f(%d) = %d." % (
        std, j(p, "은는"), j(e, "이가"), e, gname, e, f(e) - k, given, k, wname, p, want)
    return dict(type="essay", prompt=prompt, answer="%s %d" % (wname, want), h=48, model=model,
                keyPoints=[std, "k = %d" % k, "%s %d" % (wname, want)],
                rubric=[{"text": "f(x)를 %s 꼴로 바꾸고 꼭짓점이 범위 안에 있음을 앎" % std, "points": 2},
                        {"text": "x = %d에서 %s을 가짐을 이용해 k = %d" % (e, gname, k), "points": 3},
                        {"text": "%s f(%d) = %d" % (wname, p, want), "points": 3}],
                topic="제한된 범위에서 최대·최소와 미정계수", level="중상")


def s15(r):
    while True:
        p, q = sorted(r.sample(range(-4, 6), 2))
        m = r.choice([-4, -2, -1, 1, 2, 3, 4])
        a, b = -(p + q), p * q
        if (a - m) % 2 == 0 and a != m:
            break
    k = b - ((a - m) // 2) ** 2
    x0 = F(m - a, 2)
    assert (a - m) ** 2 - 4 * (b - k) == 0 and x0 * x0 + a * x0 + b == m * x0 + k
    prompt = ("이차함수 y = x^2 + ax + b의 그래프가 x축과 두 점 (%d, 0), (%d, 0)에서 만난다. 다음 물음에 답하시오. (단, a, b는 상수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) a, b의 값을 구하시오.\n(2) 이 이차함수의 그래프와 직선 y = %s + k가 접할 때, 상수 k의 값을 구하시오.") % (p, q, poly([m, 0]))
    return dict(type="essay", prompt=prompt, answer="(1) a = %d, b = %d (2) k = %d" % (a, b, k), h=60,
                model="(1) 두 근이 %d, %d이므로 근과 계수의 관계에서 a = −(%d + (%d)) = %d, b = %d × (%d) = %d. (2) %s = %s + k에서 %s − k = 0, 판별식 (%d)^2 − 4(%d − k) = 0이므로 k = %d." % (
                    p, q, p, q, a, p, q, b, poly([1, a, b]), poly([m, 0]), poly([1, a - m, b]), a - m, b, k),
                keyPoints=["a = %d" % a, "b = %d" % b, "판별식 = 0", "k = %d" % k],
                rubric=[{"text": "(1) 근과 계수의 관계(또는 인수분해)로 a = %d" % a, "points": 2}, {"text": "(1) b = %d" % b, "points": 2},
                        {"text": "(2) 두 식을 연립한 이차방정식의 판별식 D = 0을 세움", "points": 3}, {"text": "(2) k = %d" % k, "points": 3}],
                topic="이차함수의 그래프와 직선의 위치 관계", level="상")


def s16(r):
    while True:
        P = r.choice([2, 3])
        q = 2 * (P - 1) * r.randint(-3, 3)
        d = r.randint(-5, 6)
        v = F(-q, 2 * (P - 1))
        l, u = int(v) - r.randint(1, 3), int(v) + r.randint(1, 4)
        if (v - l) != (u - v):
            break
    g = lambda a: (P - 1) * a * a + q * a + d
    # 확인: 여러 a 에 대해 f 의 최솟값 = g(a)  (f(x) = (x − a)^2 + g(a))
    for a in range(-4, 5):
        fmin = min((x * x - 2 * a * x + P * a * a + q * a + d) for x in [F(a)] + [F(a) + F(i, 3) for i in (-3, -1, 1, 3)])
        assert fmin == g(a)
    M, m = minmax(g, l, u, [v])
    assert m == g(v)
    fexpr = "x^2 − 2ax + %s" % poly([P, q, d], "a")
    gexpr = poly([P - 1, q, d], "a")
    prompt = ("x에 대한 이차함수 f(x) = %s의 최솟값을 g(a)라 하자. 다음 물음에 답하시오. (단, a는 실수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) g(a)를 a에 대한 식으로 나타내시오.\n(2) %d ≤ a ≤ %d일 때, g(a)의 최댓값과 최솟값을 구하시오.") % (fexpr, l, u)
    far = l if v - l > u - v else u
    model = ("(1) f(x) = (x − a)^2 + %s이므로 x = a일 때 최솟값 g(a) = %s. (2) g(a) = %s이고 꼭짓점의 a좌표 %s 범위 안에 있다. "
             "최솟값은 a = %s일 때 %s, 최댓값은 꼭짓점에서 더 먼 a = %d일 때 %s.") % (
        gexpr, gexpr, sqform(P - 1, v, m, "a"), j(plain(v), "은는"), plain(v), plain(m), far, plain(M))
    return dict(type="essay", prompt=prompt, answer="(1) g(a) = %s (2) 최댓값 %s, 최솟값 %s" % (gexpr, plain(M), plain(m)), h=72, model=model,
                keyPoints=["f(x) = (x − a)^2 + g(a)", "g(a) = %s" % gexpr, "최솟값 %s" % plain(m), "최댓값 %s" % plain(M)],
                rubric=[{"text": "(1) f(x)를 (x − a)^2 + …꼴로 완전제곱식으로 변형", "points": 3}, {"text": "(1) g(a) = %s" % gexpr, "points": 3},
                        {"text": "(2) g(a)의 꼭짓점(a = %s)이 범위 안에 있음을 확인" % plain(v), "points": 2},
                        {"text": "(2) 최솟값 %s" % plain(m), "points": 3}, {"text": "(2) 최댓값 %s (a = %d)" % (plain(M), far), "points": 3}],
                topic="최솟값을 나타내는 함수의 최대·최소", level="최상")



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
