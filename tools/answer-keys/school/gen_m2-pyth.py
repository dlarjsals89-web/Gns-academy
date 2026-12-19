#!/usr/bin/env python3
"""중2-12 피타고라스 정리 ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 9).
[12/20] 좌표 거리·x축 대칭 최단거리(고1)는 빼고 예각·둔각 판별, 대각선 직교 사각형, 세 변 위 반원, 유클리드 설명 그림을 넣었다.
중2는 아직 제곱근을 배우지 않으므로 모든 길이는 자연수(또는 분수)가 되게 피타고라스 수를 전수 조사로 찾아 쓴다.
값은 코드로 계산하고 좌표로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

# ---------- 정답 번호 고르게: 보기를 작은 값부터 늘어놓으면 정답이 늘 같은 번호에 올 수 있어서,
#            정답보다 작은 오답 개수(t)를 회차마다 무작위로 정해 오답을 고른 뒤 common.mc 에 넘긴다.
_mc0 = mc


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    if keep_order or not isinstance(ans, (int, F)):
        return _mc0(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
    A = F(ans)
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    norm = lambda v: int(v) if isinstance(ans, int) and F(v).denominator == 1 else F(v)
    seen, mean_ = {A}, []
    for w in wrong:
        if isinstance(w, (int, F)) and F(w) not in seen and ok(F(w)):
            seen.add(F(w)); mean_.append(F(w))
    fill = []
    if A.denominator > 1:
        steps = [F(1, A.denominator)]
    else:
        a = abs(A)
        steps = [F(1 if a < 30 else 2 if a < 60 else 5 if a < 200 else 10)]
    for k in range(1, 60):
        for c in (A - k * steps[0], A + k * steps[0]):
            if c not in seen and ok(c) and (lo is not None or c > 0 or A <= 0):
                seen.add(c); fill.append(c)
    small = [w for w in mean_ if w < A] + sorted([w for w in fill if w < A], key=lambda v: A - v)
    large = [w for w in mean_ if w > A] + sorted([w for w in fill if w > A], key=lambda v: v - A)
    ts = [t for t in range(5) if t <= len(small) and 4 - t <= len(large)]
    t = r.choice(ts)
    chosen = [norm(v) for v in small[:t] + large[:4 - t]]
    return _mc0(r, ans, chosen, fmt=fmt, lo=lo, hi=hi)


META = dict(unit="m2-pyth", tag="중2-12", title="피타고라스 정리", grade="중2")

# ---------- 그림 도우미 (좌표로 계산해서 그린다) ----------
import math


def svgfig(P, segs, W=170, H=112, label=None, dashed=(), right=(), extra=None, off=None, texts=()):
    """P: 이름 → (x, y) 수학 좌표. segs: [(이름, 이름)]. right: [(꼭짓점, 이웃1, 이웃2)] 직각 표시.
    texts: [(x, y, 글자)] 수학 좌표에 적을 글자. label: 이름을 적을 점(기본 전부)."""
    xs = [p[0] for p in P.values()]; ys = [p[1] for p in P.values()]
    mx, my = 14, 14
    bw, bh = (max(xs) - min(xs)) or 1, (max(ys) - min(ys)) or 1
    s = min((W - 2 * mx) / bw, (H - 2 * my) / bh)
    w, h = bw * s + 2 * mx, bh * s + 2 * my
    T = lambda p: (mx + (p[0] - min(xs)) * s, my + (max(ys) - p[1]) * s)
    cx = sum(xs) / len(xs); cy = sum(ys) / len(ys)
    out = []
    for a, b in segs:
        (x1, y1), (x2, y2) = T(P[a]), T(P[b])
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"%s/>' % (x1, y1, x2, y2, ' stroke-dasharray="3,2"' if (a, b) in dashed or (b, a) in dashed else ""))
    for v, a, b in right:
        V, A, B = P[v], P[a], P[b]
        def u(Q):
            d = math.hypot(Q[0] - V[0], Q[1] - V[1]); return ((Q[0] - V[0]) / d, (Q[1] - V[1]) / d)
        ua, ub = u(A), u(B); k = 7 / s
        p1 = (V[0] + ua[0] * k, V[1] + ua[1] * k); p3 = (V[0] + ub[0] * k, V[1] + ub[1] * k); p2 = (p1[0] + ub[0] * k, p1[1] + ub[1] * k)
        out.append('<polyline fill="none" points="%s"/>' % " ".join("%.1f,%.1f" % T(q) for q in (p1, p2, p3)))
    lab = []
    for n in (label if label is not None else P.keys()):
        x, y = T(P[n])
        ox, oy = (off or {}).get(n, (None, None))
        if ox is None:
            dx, dy = P[n][0] - cx, P[n][1] - cy
            d = math.hypot(dx, dy) or 1
            ox, oy = dx / d * 9, -dy / d * 9
        lab.append('<text x="%.1f" y="%.1f" text-anchor="middle" dominant-baseline="middle">%s</text>' % (x + ox, y + oy, n))
    for x, y, t in texts:
        X, Y = T((x, y))
        lab.append('<text x="%.1f" y="%.1f" text-anchor="middle" dominant-baseline="middle" font-size="10">%s</text>' % (X, Y, t))
    if extra:
        out.append(extra(T, s))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><g stroke="#000" stroke-width="1" fill="none">%s</g>'
            '<g font-size="11" fill="#000">%s</g></svg>' % (w, h, w, h, "".join(out), "".join(lab)))


def circ_svg(T, s, c, rad):
    X, Y = T(c)
    return '<circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (X, Y, rad * s)


def inter(P1, P2, P3, P4):
    """두 직선 P1P2, P3P4의 교점"""
    x1, y1 = P1; x2, y2 = P2; x3, y3 = P3; x4, y4 = P4
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def tri_by_angles(B, C, angB, angC):
    """B, C(밑변)와 두 밑각(도)으로 A 위치"""
    tb, tc = math.radians(angB), math.radians(180 - angC)
    return inter(B, (B[0] + math.cos(tb), B[1] + math.sin(tb)), C, (C[0] + math.cos(tc), C[1] + math.sin(tc)))


def tri_by_sides(a, b, c):
    """BC = a, CA = b, AB = c → B(0,0), C(a,0), A"""
    x = (c * c - b * b + a * a) / (2 * a)
    return (x, math.sqrt(max(c * c - x * x, 0)))


def cm(ch, u="cm"):
    return [v + " " + u for v in ch]


def triples(maxc=60):
    out = []
    for c in range(5, maxc + 1):
        for a in range(3, c):
            b2 = c * c - a * a
            b = isqrt(b2)
            if b * b == b2 and a < b:
                out.append((a, b, c))
    return out


TR = triples()
LEG = {}
for a, b, c in TR:
    LEG.setdefault(a, []).append((b, c)); LEG.setdefault(b, []).append((a, c))


# ------------------------------------------------------------------ 1~4 (하)
def q1(r):
    a, b, c = r.choice([t for t in TR if t[2] <= 50])
    if r.random() < 0.5:
        ans = F(c); prompt = "직각을 낀 두 변의 길이가 각각 %d cm, %d cm인 직각삼각형의 빗변의 길이는?" % (a, b)
        wrong = [F(a + b), F(c + 1), F(c - 1), F(b + 1), F(a + b - 2)]
    else:
        ans = F(a + b + c); prompt = "빗변의 길이가 %d cm이고 다른 한 변의 길이가 %d cm인 직각삼각형의 둘레의 길이는?" % (c, b)
        wrong = [F(c + b + c - b + 1), F(2 * c + b), ans + 2, ans - 2, F(c + b + a + 1)]
    assert a * a + b * b == c * c
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=cm(ch), answer=an, why="피타고라스 정리: %d^2 + %d^2 = %d^2 (%d + %d = %d)." % (a, b, c, a * a, b * b, c * c),
                topic="피타고라스 정리", level="하")


def q2(r):
    a, b, c = r.choice([t for t in TR if t[2] <= 50])
    if r.random() < 0.5:
        a, b = b, a
    ans = F(a * b, 2)
    ch, an = mc(r, ans, [F(a * c, 2), F(a * b), F(b * c, 2), ans + a, F(a * (c - a), 2)], lo=0)
    return dict(type="mc", prompt="빗변의 길이가 %d cm이고 한 변의 길이가 %d cm인 직각삼각형의 넓이는?" % (c, a), choices=cm(ch, "cm^2"), answer=an,
                why="나머지 한 변의 길이는 %d^2 − %d^2 = %d^2에서 %d cm. 넓이 = [[1/2]] × %d × %d = %s cm^2." % (c, a, b, b, a, b, plain(ans)),
                topic="피타고라스 정리", level="하")


def q3(r):
    good = r.choice([t for t in TR if t[2] <= 30])
    isright = lambda t: sorted(t)[0] ** 2 + sorted(t)[1] ** 2 == sorted(t)[2] ** 2
    bads = set()
    while len(bads) < 4:
        base = r.choice([t for t in TR if t[2] <= 30])
        t = list(base); t[r.randrange(3)] += r.choice([-1, 1, 2])
        t = tuple(sorted(t))
        if t[0] + t[1] > t[2] and not isright(t) and t != good:
            bads.add(t)
    opts = [good] + list(bads)
    r.shuffle(opts)
    assert sum(isright(o) for o in opts) == 1
    if r.random() < 0.5:
        prompt = "세 변의 길이가 다음과 같은 삼각형 중에서 직각삼각형인 것은?"
        lines = ["%d cm, %d cm, %d cm" % o for o in opts]
        ans = opts.index(good)
    else:
        # 직각삼각형이 아닌 것 고르기: 직각삼각형 4개 + 아닌 것 1개
        goods = r.sample([t for t in TR if t[2] <= 30], 4)
        bad = r.choice(list(bads))
        opts = goods[:]
        pos = r.randrange(5); opts.insert(pos, bad)
        assert sum(not isright(o) for o in opts) == 1
        prompt = "세 변의 길이가 다음과 같은 삼각형 중에서 직각삼각형이 아닌 것은?"
        lines = ["%d cm, %d cm, %d cm" % o for o in opts]
        ans = pos
    return dict(type="mc", prompt=prompt, choices=lines, answer=str(ans + 1),
                why="가장 긴 변의 길이의 제곱이 나머지 두 변의 길이의 제곱의 합과 같은지 확인한다.", topic="직각삼각형이 되는 조건", level="하")


def q4(r):
    P, Q = r.sample(range(8, 90), 2)
    if r.random() < 0.5:
        ans = F(P + Q); prompt = "직각삼각형 ABC의 세 변을 각각 한 변으로 하는 정사각형을 그렸다. 직각을 낀 두 변 위의 정사각형의 넓이가 각각 %d cm^2, %d cm^2일 때, 빗변 위의 정사각형의 넓이는?" % (P, Q)
        wrong = [F(abs(P - Q)), F(P * Q), F(2 * (P + Q)), ans + 1, F((P + Q) // 2)]
    else:
        big, small = max(P, Q), min(P, Q)
        ans = F(big - small); prompt = "직각삼각형 ABC의 세 변을 각각 한 변으로 하는 정사각형을 그렸다. 빗변 위의 정사각형의 넓이가 %d cm^2, 직각을 낀 한 변 위의 정사각형의 넓이가 %d cm^2일 때, 나머지 한 변 위의 정사각형의 넓이는?" % (big, small)
        wrong = [F(big + small), F((big - small) // 2), ans + 2, ans - 2, F(big)]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=cm(ch, "cm^2"), answer=an,
                why="(빗변 위의 정사각형의 넓이) = (나머지 두 정사각형의 넓이의 합) → %s cm^2." % plain(ans), topic="피타고라스 정리와 넓이", level="하")


# ------------------------------------------------------------------ 5~8 (중)
def shared_leg():
    out = []
    for h, lst in LEG.items():
        for (p, c1), (q, c2) in itertools.permutations(lst, 2):
            if c1 <= 45 and c2 <= 45 and p + q <= 60:
                out.append((h, p, c1, q, c2))
    return out


SL = shared_leg()


def q5(r):
    h, p, c1, q, c2 = r.choice(SL)
    B, C, D, A = (0, 0), (p + q, 0), (p, 0), (p, h)
    P = {"A": A, "B": B, "C": C, "D": D}
    assert abs(math.dist(A, B) - c1) < 1e-9 and abs(math.dist(A, C) - c2) < 1e-9
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "A"), ("A", "D")], right=[("D", "A", "C")], W=160, H=85, off={"D": (0, 9)})
    ans = F(c2)
    ch, an = mc(r, ans, [F(h + q), F(c1 + q - p), ans + 1, ans - 1, F(h)], lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 △ABC의 꼭짓점 A에서 변 BC에 내린 수선의 발을 D라 하자. AB = %d cm, BD = %d cm, DC = %d cm일 때, AC의 길이는?" % (c1, p, q),
                figure=fig, choices=cm(ch), answer=an,
                why="△ABD에서 AD^2 = %d^2 − %d^2 = %d, AD = %d. △ADC에서 AC^2 = %d^2 + %d^2 = %d, AC = %d cm." % (c1, p, h * h, h, h, q, c2 * c2, c2),
                topic="피타고라스 정리의 활용", level="중")


def q6(r):
    """[12/20 교체] 6번(좌표 거리 = 고1) → 세 변의 길이로 예각·직각·둔각삼각형 판별"""
    def kind_of(t):
        a_, b_, c_ = sorted(t)
        return "직각" if c_ * c_ == a_ * a_ + b_ * b_ else "예각" if c_ * c_ < a_ * a_ + b_ * b_ else "둔각"
    mode = r.choice(["고르기", "고르기", "x개수"])
    if mode == "고르기":
        want = r.choice(["예각", "둔각"])
        pool = {"예각": set(), "직각": set(), "둔각": set()}
        while min(len(v) for v in pool.values()) < 4:
            t = tuple(sorted(r.randint(2, 15) for _ in range(3)))
            if t[0] + t[1] > t[2] and len(set(t)) == 3:
                pool[kind_of(t)].add(t)
        key = r.choice(sorted(pool[want]))
        others = [k for k in pool if k != want]
        wrong = r.sample(sorted(pool[others[0]]), 2) + r.sample(sorted(pool[others[1]]), 2)
        lines = ["%d cm, %d cm, %d cm" % t for t in [key] + wrong]
        ch, an = mcs(r, lines[0], lines[1:])
        k_ = sorted(key)
        return dict(type="mc", prompt="세 변의 길이가 다음과 같은 삼각형 중에서 %s삼각형인 것은?" % want, choices=ch, answer=an,
                    why="가장 긴 변의 길이를 c라 할 때 c^2 < a^2 + b^2이면 예각삼각형, c^2 = a^2 + b^2이면 직각삼각형, c^2 > a^2 + b^2이면 둔각삼각형. %d^2 = %d, %d^2 + %d^2 = %d이므로 %s삼각형." % (
                        k_[2], k_[2] ** 2, k_[0], k_[1], k_[0] ** 2 + k_[1] ** 2, want), topic="삼각형의 변의 길이와 각의 크기", level="중")
    while True:
        a_, b_ = sorted(r.sample(range(3, 13), 2))
        want = r.choice(["예각", "둔각"])
        # x가 가장 긴 변 (x > b): 삼각형 조건 x < a + b
        xs = [x for x in range(b_ + 1, a_ + b_) if (x * x < a_ * a_ + b_ * b_) == (want == "예각") and x * x != a_ * a_ + b_ * b_]
        if 2 <= len(xs) <= 9:
            break
    brute = [x for x in range(b_ + 1, 100) if x < a_ + b_ and kind_of((a_, b_, x)) == want]
    assert brute == xs
    ans = len(xs)
    wrong = [ans + 1, ans - 1, ans + 2, len([x for x in range(b_ + 1, a_ + b_)]), a_ - 1]
    ch, an = mc(r, ans, [w for w in wrong if w > 0 and w != ans], lo=0)
    cond = "x^2 < %d^2 + %d^2 = %d" % (a_, b_, a_ * a_ + b_ * b_) if want == "예각" else "x^2 > %d^2 + %d^2 = %d" % (a_, b_, a_ * a_ + b_ * b_)
    return dict(type="mc", prompt="세 변의 길이가 %d cm, %d cm, x cm인 삼각형이 %s삼각형이 되도록 하는 자연수 x의 개수는? (단, x > %d)" % (a_, b_, want, b_),
                choices=[c + "개" for c in ch], answer=an,
                why="x가 가장 긴 변이므로 삼각형이 되려면 %d < x < %d, %s삼각형이 되려면 %s. 따라서 x = %s의 %d개." % (b_, a_ + b_, want, cond, ", ".join(map(str, xs)), ans),
                topic="삼각형의 변의 길이와 각의 크기", level="중")


def q7(r):
    a, h, c = r.choice([(a, b, c) for a, b, c in TR if c <= 41] + [(b, a, c) for a, b, c in TR if c <= 41])
    ans = F(a * h)
    B, C, A = (-a, 0), (a, 0), (0, h)
    assert abs(math.dist(A, B) - c) < 1e-9
    ch, an = mc(r, ans, [F(2 * a * h), F(a * c), F(a * h, 2), ans + a, F(c * h, 2)], lo=0)
    return dict(type="mc", prompt="AB = AC = %d cm, BC = %d cm인 이등변삼각형 ABC의 넓이는?" % (c, 2 * a), choices=cm(ch, "cm^2"), answer=an,
                why="꼭짓점 A에서 BC에 내린 수선은 BC를 이등분하므로 높이^2 = %d^2 − %d^2 = %d, 높이 %d. 넓이 = [[1/2]] × %d × %d = %d cm^2." % (c, a, h * h, h, 2 * a, h, a * h),
                topic="이등변삼각형의 높이", level="중")


def q8(r):
    a, b = r.sample(range(3, 13), 2)
    a, b = min(a, b), max(a, b)
    ans = F(2 * b * b)
    sq = lambda x2: sorted([a * a, b * b, x2])
    sols = [x2 for x2 in range(1, 400) if sq(x2)[0] + sq(x2)[1] == sq(x2)[2]]
    assert sum(sols) == 2 * b * b and len(sols) == 2
    ch, an = mc(r, ans, [F(a * a + b * b), F(b * b - a * a), F(2 * a * a), F(a * a + 2 * b * b), F(2 * (a * a + b * b))], lo=0)
    return dict(type="mc", prompt="세 변의 길이가 %d, %d, x인 삼각형이 직각삼각형이 되도록 하는 x^2의 값을 모두 더하면?" % (a, b), choices=ch, answer=an,
                why="x가 빗변이면 x^2 = %d + %d = %d, 길이가 %d인 변이 빗변이면 x^2 = %d − %d = %d. 합 = %d." % (a * a, b * b, a * a + b * b, b, b * b, a * a, b * b - a * a, 2 * b * b),
                topic="직각삼각형이 되는 조건", level="중")


# ------------------------------------------------------------------ 9~12 (상)
def q9(r):
    a, b, c = r.choice([t for t in TR if t[2] <= 40])
    ad = F(a * b, c)
    if r.random() < 0.5:
        ans = ad; txt = "AD의 길이는?"; wrong = [F(a * b, 2 * c), F(a + b, 2), F(c, 2), ad + 1, F(a * c, b)]
        why = "BC^2 = %d^2 + %d^2에서 BC = %d. 넓이에서 [[1/2]] × %d × %d = [[1/2]] × %d × AD, AD = %s cm." % (a, b, c, a, b, c, plain(ad))
        ask = "AD"
    else:
        ans = F(a * a, c); txt = "BD의 길이는?"; wrong = [F(b * b, c), F(a * b, c), F(c, 2), ans + 1, F(a, 2)]
        why = "BC = %d, AD = %s. △ABD에서 BD^2 = %d^2 − AD^2 → BD = %s cm." % (c, plain(ad), a, plain(ans))
        assert ans * ans + ad * ad == a * a
    B, C = (0, 0), (c, 0)
    A = (a * a / c, a * b / c)
    D = (A[0], 0)
    P = {"A": A, "B": B, "C": C, "D": D}
    assert abs(math.dist(A, B) - a) < 1e-9 and abs(math.dist(A, C) - b) < 1e-9
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "A"), ("A", "D")], right=[("A", "B", "C"), ("D", "A", "C")], W=150, H=80, off={"D": (0, 9)})
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 ∠A = 90°인 직각삼각형 ABC에서 AB = %d cm, AC = %d cm이고, 꼭짓점 A에서 빗변 BC에 내린 수선의 발을 D라 할 때, %s" % (a, b, txt),
                figure=fig, choices=cm(ch), answer=an, why=why, topic="직각삼각형의 넓이와 수선", level="중상")


def q10(r):
    while True:
        p, q = r.sample(range(1, 10), 2)
        if p > q:
            break
    S, T = (p + q) ** 2, p * p + q * q
    A, B, C, D = (0, p + q), (0, 0), (p + q, 0), (p + q, p + q)
    E = (0, p + q - p)          # AE = p (AB 위)
    Fp = (p, 0)                 # BF = p
    G = (p + q, p)              # CG = p
    Hh = (q, p + q)             # DH = p
    for X, Y in ((E, Fp), (Fp, G), (G, Hh), (Hh, E)):
        assert abs(math.dist(X, Y) ** 2 - T) < 1e-9
    P = {"A": A, "B": B, "C": C, "D": D, "E": E, "F": Fp, "G": G, "H": Hh}
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("E", "F"), ("F", "G"), ("G", "H"), ("H", "E")], W=110, H=110)
    ask = r.choice(["EFGH", "넓이"])
    head = "오른쪽 그림과 같이 정사각형 ABCD의 네 변 위에 AE = BF = CG = DH가 되도록 네 점 E, F, G, H를 잡았다. "
    if ask == "EFGH":          # (AE의 길이를 거꾸로 구하는 꼴은 합·곱으로 두 수를 찾아야 해서 중2 범위를 넘는다 → 넓이를 구하는 꼴로)
        ans = F(T); u = "cm^2"; wrong = [F(S), F(S - T), F(p * q), F(p * p - q * q), F(T + p), F(T - q), F(2 * p * q)]
        prompt = head + "AE = %d cm, EB = %d cm일 때, 사각형 EFGH의 넓이는?" % (p, q)
        why = "△AEH에서 AH = EB = %d이므로 EH^2 = %d^2 + %d^2 = %d. 사각형 EFGH는 한 변의 길이가 EH인 정사각형이므로 넓이는 %d cm^2. (□ABCD − 4 × △AEH = %d − %d%s 구해도 된다.)" % (q, p, q, T, T, S, 2 * p * q, "으로" if str(2 * p * q)[-1] in "036" else "로")
    else:
        ans = F(p * q, 2); u = "cm^2"; wrong = [F(S - T), F(p * q), F(S - T, 2), F(T, 4), ans + 1]
        prompt = head + "□ABCD = %d cm^2, □EFGH = %d cm^2일 때, △AEH의 넓이는?" % (S, T)
        why = "합동인 네 직각삼각형의 넓이의 합 = %d − %d = %d이므로 △AEH = %s cm^2." % (S, T, S - T, plain(F(S - T, 4)))
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, figure=fig, choices=cm(ch, u), answer=an, why=why, topic="피타고라스 정리의 확인", level="상")


def q11(r):
    cands = []
    for a, b, c in TR:
        for h, be in ((a, b), (b, a)):
            w = c
            ec = w - be
            if ec > 0 and h <= 30 and w <= 34:
                x = F(h * h + ec * ec, 2 * h)
                if x.denominator <= 2 and x < h:
                    cands.append((h, w, be, ec, x))
    h, w, be, ec, x = r.choice(cands)
    fc = h - x
    A, B, C, D = (0, h), (0, 0), (w, 0), (w, h)
    E = (be, 0); Fp = (w, float(fc))
    P = {"A": A, "B": B, "C": C, "D": D, "E": E, "F": Fp}
    assert abs(math.dist(A, E) - w) < 1e-9 and abs(math.dist(E, Fp) - float(x)) < 1e-9 and abs(math.dist(D, Fp) - float(x)) < 1e-9
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "E"), ("E", "F"), ("A", "F")], dashed=[("A", "F")], W=150, H=100, off={"E": (0, 9)})
    ask = r.choice(["EF", "CF"])
    ans = x if ask == "EF" else fc
    ch, an = mc(r, ans, [fc if ask == "EF" else x, F(ec), F(be), ans + 1, F(h, 2)], lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같이 AB = %d cm, AD = %d cm인 직사각형 ABCD를 AF를 접는 선으로 하여 꼭짓점 D가 변 BC 위의 점 E에 오도록 접었다. %s의 길이는?" % (h, w, ask),
                figure=fig, choices=cm(ch), answer=an,
                why="AE = AD = %d이므로 BE^2 = %d^2 − %d^2, BE = %d, EC = %d. EF = DF = x라 하면 x^2 = (%d − x)^2 + %d^2, x = %s. CF = %s." % (w, w, h, be, ec, h, ec, plain(x), plain(fc)),
                topic="접은 도형과 피타고라스 정리", level="상", src="모의 변형")


# [12/20 교체] 12번(x축 대칭 최단거리 = 고1) → 대각선이 직교하는 사각형 / 직각삼각형의 세 변 위의 반원(히포크라테스)
def _chains():
    """OA = p, OB = q, OC = s, OD = t 에서 AB, BC, CD 가 모두 자연수인 (p, q, s, t)"""
    legs = {}
    for a_, b_, c_ in TR:
        if c_ <= 30:
            legs.setdefault(a_, []).append(b_); legs.setdefault(b_, []).append(a_)
    out = []
    for q in legs:
        for p in legs[q]:
            for s_ in legs[q]:
                for t in legs.get(s_, []):
                    if len({p, q, s_, t}) >= 3 and max(p, q, s_, t) <= 24:
                        out.append((p, q, s_, t))
    return out


CH = _chains()


def semi_svg(Bp, Cp, Ap, W=104, H=50):
    """∠A = 90°인 직각삼각형: AB, AC 위 반원(바깥쪽), BC 위 반원(A 쪽). 색칠: 두 초승달"""
    pts = [Bp, Cp, Ap]
    mids = [((Bp[0] + Ap[0]) / 2, (Bp[1] + Ap[1]) / 2), ((Cp[0] + Ap[0]) / 2, (Cp[1] + Ap[1]) / 2), ((Bp[0] + Cp[0]) / 2, (Bp[1] + Cp[1]) / 2)]
    rads = [math.dist(Bp, Ap) / 2, math.dist(Cp, Ap) / 2, math.dist(Bp, Cp) / 2]
    xs = [m[0] + k * rr for m, rr in zip(mids, rads) for k in (-1, 1)]
    ys = [m[1] + k * rr for m, rr in zip(mids, rads) for k in (-1, 1)]
    lo_y = min(Bp[1], Cp[1]) - 0.3
    x0, x1, y0, y1 = min(xs), max(xs), lo_y, max(ys)
    sc = min((W - 20) / (x1 - x0), (H - 20) / (y1 - y0))
    T = lambda P: (10 + (P[0] - x0) * sc, H - 10 - (P[1] - y0) * sc)
    def arc(P, Q, side_pt):
        (px, py), (qx, qy) = T(P), T(Q)
        rr = math.dist((px, py), (qx, qy)) / 2
        sx, sy = T(side_pt)
        cross = (qx - px) * (sy - py) - (qy - py) * (sx - px)
        sweep = 1 if cross < 0 else 0
        return "M %.1f %.1f A %.1f %.1f 0 0 %d %.1f %.1f" % (px, py, rr, rr, sweep, qx, qy)
    far = lambda P, Q, R: (2 * (P[0] + Q[0]) / 2 - R[0], 2 * (P[1] + Q[1]) / 2 - R[1])     # R 의 반대쪽
    b = []
    b.append('<path d="%s Z" fill="#ccc" stroke="#000"/>' % arc(Ap, Bp, far(Ap, Bp, Cp)))
    b.append('<path d="%s Z" fill="#ccc" stroke="#000"/>' % arc(Ap, Cp, far(Ap, Cp, Bp)))
    b.append('<path d="%s Z" fill="#fff" stroke="#000"/>' % arc(Bp, Cp, Ap))
    b.append('<polygon points="%s" fill="none" stroke="#000"/>' % " ".join("%.1f,%.1f" % T(P) for P in pts))
    for P, nm, dx, dy in ((Ap, "A", 0, -6), (Bp, "B", -8, 10), (Cp, "C", 8, 10)):
        X, Y = T(P)
        b.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="11">%s</text>' % (X + dx, Y + dy, nm))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H, W, H, "".join(b))


def q12(r):
    kind = r.choice(["직교", "직교", "반원"])
    if kind == "직교":
        p, q, s_, t = r.choice(CH)
        AB, BC, CD = isqrt(p * p + q * q), isqrt(q * q + s_ * s_), isqrt(s_ * s_ + t * t)
        AD2 = p * p + t * t
        assert AB * AB == p * p + q * q and BC * BC == q * q + s_ * s_ and CD * CD == s_ * s_ + t * t
        assert AB * AB + CD * CD == AD2 + BC * BC
        A, B, C, D, O = (0, p), (-q, 0), (0, -s_), (t, 0), (0, 0)
        P = {"A": A, "B": B, "C": C, "D": D, "O": O}
        fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C"), ("B", "D")], right=[("O", "A", "D")], W=110, H=58, off={"O": (-7, 8)})
        ask = "AD^2"          # (교차 검토 12/20) BC 조건이 쓰이도록 늘 AD^2 를 묻는다
        ans = F(AD2) if ask == "AD^2" else F(AB * AB + CD * CD)
        wrong = [F(AB * AB + BC * BC - CD * CD) if AB * AB + BC * BC - CD * CD > 0 else F(AB + CD), F(BC * BC + CD * CD - AB * AB) if BC * BC + CD * CD > AB * AB else F(AB * CD),
                 F((AB + CD - BC) ** 2), F(AB * AB + BC * BC + CD * CD), F(AB * AB + CD * CD) if ask == "AD^2" else F(AD2)]
        ch, an = mc(r, ans, wrong, lo=0)
        return dict(type="mc", prompt="□ABCD에서 두 대각선 AC, BD가 서로 수직으로 만나고 그 교점을 O라 하자. AB = %d, BC = %d, CD = %d일 때, %s의 값은?" % (AB, BC, CD, ask),
                    choices=ch, answer=an,          # (그림은 2쪽 왼쪽 단이 넘쳐서 넣지 않는다 — 조건은 글로 다 주어짐)
                    why="△OAB, △OBC, △OCD, △ODA가 모두 직각삼각형이므로 AB^2 + CD^2 = (OA^2 + OB^2) + (OC^2 + OD^2) = (OA^2 + OD^2) + (OB^2 + OC^2) = AD^2 + BC^2. "
                        "%d^2 + %d^2 = %d이므로 %s = %d." % (AB, CD, AB * AB + CD * CD, ask, int(ans)),
                    topic="대각선이 직교하는 사각형", level="상")
    a_, b_, c_ = r.choice([t for t in TR if t[2] <= 30])
    if r.random() < 0.5:
        a_, b_ = b_, a_
    Bp, Cp = (0.0, 0.0), (float(c_), 0.0)
    x = a_ * a_ / c_; Ap = (x, math.sqrt(a_ * a_ - x * x))         # AB = a_, AC = b_
    assert abs(math.dist(Ap, Cp) - b_) < 1e-9
    fig = semi_svg(Bp, Cp, Ap)
    sub = r.choice(["초승달", "초승달역", "반원"])
    if sub == "초승달":
        ans = F(a_ * b_, 2); u = "cm^2"
        pr = "오른쪽 그림은 ∠A = 90°인 직각삼각형 ABC의 세 변을 각각 지름으로 하는 반원을 그린 것이다. AB = %d cm, AC = %d cm일 때, 색칠한 부분의 넓이는?" % (a_, b_)
        wrong = [w for w in (F(a_ * b_), F(a_ * c_, 2), F(b_ * c_, 2), ans + a_, ans - a_, ans + b_, F(c_ * c_, 2)) if w.denominator == 1]   # 보기가 두 줄로 넘치지 않게 정수만
        why = "(AB 위 반원) + (AC 위 반원) = (BC 위 반원)이므로 색칠한 부분의 넓이는 △ABC의 넓이와 같다: [[1/2]] × %d × %d = %s cm^2." % (a_, b_, plain(ans))
        ch, an = mc(r, ans, wrong, lo=0)
        ch = cm(ch, u)
    elif sub == "초승달역":
        ans = F(a_ * b_, 2); u = "cm^2"
        pr = "오른쪽 그림은 ∠A = 90°인 직각삼각형 ABC의 세 변을 각각 지름으로 하는 반원을 그린 것이다. BC = %d cm, AB = %d cm일 때, 색칠한 부분의 넓이는?" % (c_, a_)
        wrong = [w for w in (F(a_ * c_, 2), F(a_ * b_), F((c_ - a_) * a_, 2), ans + b_, ans - a_, ans + a_, F(c_ * c_, 4)) if w.denominator == 1]
        why = "AC^2 = %d^2 − %d^2 = %d, AC = %d. 색칠한 부분의 넓이는 △ABC의 넓이와 같으므로 [[1/2]] × %d × %d = %s cm^2." % (c_, a_, b_ * b_, b_, a_, b_, plain(ans))
        ch, an = mc(r, ans, wrong, lo=0)
        ch = cm(ch, u)
    else:
        S1, S2 = F(r.randint(4, 40)), F(r.randint(4, 40))       # 넓이만 쓰는 문항이라 변의 길이가 자연수일 필요가 없다 → 정수 넓이(보기가 한 줄에 들어가게)
        while S1 == S2:
            S2 = F(r.randint(4, 40))
        ans = S1 + S2
        pr = "∠A = 90°인 직각삼각형 ABC에서 AB, AC를 각각 지름으로 하는 반원의 넓이가 %sπ cm^2, %sπ cm^2일 때, BC를 지름으로 하는 반원의 넓이는?" % (fs(S1), fs(S2))
        fig = None
        wrong = [w for w in (abs(S1 - S2), ans * 2, ans + 2, ans - 2, ans / 2, S1 * 2 + S2) if w.denominator == 1]
        why = "BC^2 = AB^2 + AC^2이고 반원의 넓이는 (지름)^2에 정비례하므로 (BC 위 반원) = %sπ + %sπ = %sπ cm^2." % (plain(S1), plain(S2), plain(ans))
        ch, an = mc(r, ans, [w for w in wrong if w > 0 and w != ans], lo=0)
        ch = [c + "π cm^2" for c in ch]
    it = dict(type="mc", prompt=pr, choices=ch, answer=an, why=why, topic="직각삼각형의 세 변 위의 반원", level="상")
    if fig:
        it["figure"] = fig
    return it


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    a, b, c = r.choice([t for t in TR if t[2] <= 50])
    d1, d2 = 2 * a, 2 * b
    if r.random() < 0.5:
        d1, d2 = d2, d1
    per = 4 * c
    assert (d1 // 2) ** 2 + (d2 // 2) ** 2 == c * c
    return dict(type="short", prompt="두 대각선의 길이가 각각 %d cm, %d cm인 마름모의 둘레의 길이를 구하시오." % (d1, d2),
                answer=str(per), accept=[str(per), "%dcm" % per], unit="cm",
                why="마름모의 두 대각선은 서로를 수직이등분하므로 한 변의 길이를 x cm라 하면 x^2 = %d^2 + %d^2 = %d, x = %d. 둘레 = 4 × %d = %d cm." % (d1 // 2, d2 // 2, c * c, c, c, per),
                topic="피타고라스 정리의 활용", level="중")


def s14(r):
    h, p, c1, q, c2 = r.choice([x for x in SL if x[1] != x[3]])
    a = p + q
    B, C, A, H = (0, 0), (a, 0), (p, h), (p, 0)
    P = {"A": A, "B": B, "C": C, "H": H}
    assert abs(math.dist(A, B) - c1) < 1e-9 and abs(math.dist(A, C) - c2) < 1e-9
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "A"), ("A", "H")], right=[("H", "A", "C")], W=150, H=85, off={"H": (0, 9)})
    S = F(a * h, 2)
    askS = r.random() < 0.5
    head = "오른쪽 그림과 같이 AB = %d cm, BC = %d cm, CA = %d cm인 △ABC의 꼭짓점 A에서 변 BC에 내린 수선의 발을 H라 할 때, " % (c1, a, c2)
    m0 = "BH = x라 하면 CH = %d − x. AH^2 = %d^2 − x^2 = %d^2 − (%d − x)^2에서 x = %d. AH^2 = %d − %d = %d, AH = %d" % (a, c1, c2, a, p, c1 * c1, p * p, h * h, h)
    r0 = {"text": "BH = x(또는 CH = x)로 놓고 AH^2 = %d^2 − x^2 = %d^2 − (%d − x)^2 꼴의 식을 세움" % (c1, c2, a), "points": 3}
    if askS:
        return dict(type="essay", prompt=head + "△ABC의 넓이를 구하시오. (풀이 과정을 쓰시오.)", figure=fig, answer="%s cm^2" % plain(S), h=38,
                    model=m0 + ". 넓이 = [[1/2]] × %d × %d = %s cm^2." % (a, h, plain(S)),
                    keyPoints=["AH^2을 두 가지로 나타냄", "BH = %d" % p, "AH = %d" % h, "넓이 %s" % plain(S)],
                    rubric=[r0, {"text": "BH = %d cm (CH = %d cm)" % (p, q), "points": 2}, {"text": "AH = %d cm" % h, "points": 1}, {"text": "넓이 %s cm^2" % plain(S), "points": 2}],
                    topic="피타고라스 정리의 활용", level="중상")
    return dict(type="essay", prompt=head + "AH의 길이를 구하시오. (풀이 과정을 쓰시오.)", figure=fig, answer="%d cm" % h, h=38,
                model=m0 + " cm.", keyPoints=["AH^2을 두 가지로 나타냄", "BH = %d" % p, "AH = %d" % h],
                rubric=[r0, {"text": "BH = %d cm (CH = %d cm)" % (p, q), "points": 2}, {"text": "AH^2 = %d에서 AH = %d cm" % (h * h, h), "points": 3}],
                topic="피타고라스 정리의 활용", level="중상")


def s15(r):
    cands = []
    for k, lst in LEG.items():          # k = 높이 h
        for (u, c) in lst:              # (b − a, h, c)
            for (b, ac) in lst:         # (h, b, AC)
                if b > u and b - u >= 2 and c <= 65 and ac <= 75 and b <= 5 * k and k <= 3 * b:
                    cands.append((k, u, c, b, ac))
    h, u, c, b, ac = r.choice(cands)
    a = b - u
    A, B, C, D = (0, h), (0, 0), (b, 0), (a, h)
    P = {"A": A, "B": B, "C": C, "D": D}
    assert abs(math.dist(D, C) - c) < 1e-9 and abs(math.dist(A, C) - ac) < 1e-9
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C")], right=[("B", "A", "C")], W=150, H=85)
    head = "오른쪽 그림과 같이 AD ∥ BC, ∠B = 90°인 사다리꼴 ABCD에서 AD = %d cm, BC = %d cm, CD = %d cm이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) AB의 길이를 구하시오.\n" % (a, b, c)
    m1 = "(1) 점 D에서 BC에 내린 수선의 발을 H라 하면 HC = %d − %d = %d. DH^2 = %d^2 − %d^2 = %d, AB = DH = %d cm. " % (b, a, u, c, u, h * h, h)
    r1 = [{"text": "(1) 수선을 그어 HC = %d cm인 직각삼각형을 만듦" % u, "points": 3}, {"text": "(1) AB = %d cm" % h, "points": 2}]
    if r.random() < 0.6:
        return dict(type="essay", prompt=head + "(2) 대각선 AC의 길이를 구하시오.", figure=fig, answer="(1) %d cm (2) %d cm" % (h, ac), h=40,
                    model=m1 + "(2) AC^2 = %d^2 + %d^2 = %d, AC = %d cm." % (h, b, ac * ac, ac),
                    keyPoints=["HC = %d" % u, "AB = %d" % h, "AC = %d" % ac],
                    rubric=r1 + [{"text": "(2) △ABC에서 AC^2 = AB^2 + BC^2 = %d^2 + %d^2 식을 세움" % (h, b), "points": 3}, {"text": "(2) AC = %d cm" % ac, "points": 2}],
                    topic="사다리꼴과 피타고라스 정리", level="상")
    area_ = F((a + b) * h, 2); per = a + b + c + h
    fig = svgfig(P, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")], right=[("B", "A", "C")], W=150, H=85)      # [U 2라운드] 둘레·넓이 유형엔 대각선 AC를 그리지 않음
    return dict(type="essay", prompt=head + "(2) 사다리꼴 ABCD의 둘레의 길이와 넓이를 각각 구하시오.", figure=fig, answer="(1) %d cm (2) 둘레 %d cm, 넓이 %s cm^2" % (h, per, plain(area_)), h=40,
                model=m1 + "(2) 둘레 = %d + %d + %d + %d = %d cm. 넓이 = [[1/2]] × (%d + %d) × %d = %s cm^2." % (a, b, c, h, per, a, b, h, plain(area_)),
                keyPoints=["HC = %d" % u, "AB = %d" % h, "둘레 %d" % per, "넓이 %s" % plain(area_)],
                rubric=r1 + [{"text": "(2) 둘레 %d cm" % per, "points": 2}, {"text": "(2) 넓이 [[1/2]] × (%d + %d) × %d = %s cm^2" % (a, b, h, plain(area_)), "points": 3}],
                topic="사다리꼴과 피타고라스 정리", level="상")


def euclid_svg(a_, b_, c_, side="B"):
    """∠A = 90°, BC 아래 정사각형 BFGC, AB 바깥 정사각형 ADEB, AC 바깥 정사각형 ACHI, A에서 BC에 내린 수선의 발 J, 연장선과 FG의 교점 K"""
    B, C = (0.0, 0.0), (float(c_), 0.0)
    x = a_ * a_ / c_; A = (x, math.sqrt(a_ * a_ - x * x))
    Fp, G = (0.0, -float(c_)), (float(c_), -float(c_))
    rotL = lambda P, O: (O[0] - (P[1] - O[1]), O[1] + (P[0] - O[0]))      # O 중심 +90°
    rotR = lambda P, O: (O[0] + (P[1] - O[1]), O[1] - (P[0] - O[0]))      # O 중심 −90°
    dot0 = lambda U, V: U[0] * V[0] + U[1] * V[1]
    D = next(Q for Q in (rotL(B, A), rotR(B, A)) if dot0((Q[0] - A[0], Q[1] - A[1]), (C[0] - A[0], C[1] - A[1])) < 0)    # 정사각형 ADEB: C 반대쪽
    E = (B[0] + D[0] - A[0], B[1] + D[1] - A[1])
    I = next(Q for Q in (rotL(C, A), rotR(C, A)) if dot0((Q[0] - A[0], Q[1] - A[1]), (B[0] - A[0], B[1] - A[1])) < 0)    # 정사각형 ACHI: B 반대쪽
    Hh = (C[0] + I[0] - A[0], C[1] + I[1] - A[1])
    assert abs(math.dist(D, E) - a_) < 1e-9 and abs(math.dist(Hh, I) - b_) < 1e-9
    assert (D[0] - A[0]) * (C[1] - A[1]) - (D[1] - A[1]) * (C[0] - A[0]) == 0 or abs((D[0] - A[0]) * (C[1] - A[1]) - (D[1] - A[1]) * (C[0] - A[0])) < 1e-9   # D, A, C 한 직선
    dot = lambda U, V: U[0] * V[0] + U[1] * V[1]
    sub = lambda U, V: (U[0] - V[0], U[1] - V[1])
    assert dot(sub(D, A), sub(C, A)) < 0 and dot(sub(I, A), sub(B, A)) < 0            # 정사각형이 삼각형 바깥쪽
    assert abs(E[0] - (B[0] + D[0] - A[0])) < 1e-9 and abs(Hh[0] - (C[0] + I[0] - A[0])) < 1e-9
    J, K = (x, 0.0), (x, -float(c_))
    P = {"A": A, "B": B, "C": C, "D": D, "E": E, "F": Fp, "G": G, "H": Hh, "I": I, "J": J, "K": K}
    cx = sum(v[0] for v in P.values()) / len(P); cy = sum(v[1] for v in P.values()) / len(P)
    segs = [("A", "B"), ("B", "C"), ("C", "A"), ("A", "D"), ("D", "E"), ("E", "B"), ("A", "I"), ("I", "H"), ("H", "C"),
            ("B", "F"), ("F", "G"), ("G", "C"), ("A", "K")]
    dsh = [("E", "C"), ("A", "F")] if side == "B" else [("H", "B"), ("A", "G")]      # 묻는 직사각형(□BFKJ / □JKGC)의 설명에 쓰는 점선
    segs += dsh
    return svgfig(P, segs, W=170, H=170, dashed=dsh, right=[("J", "A", "C")],
                  off={"J": (7, 8), "K": (0, 10), "A": (0, -8)}), A


def s16(r):
    """[12/20 교체] 16번(x축 위의 점·좌표 거리 = 고1) → 피타고라스 정리의 설명(유클리드의 방법)"""
    a_, b_, c_ = r.choice([t for t in TR if t[2] <= 30])
    if r.random() < 0.5:
        a_, b_ = b_, a_
    side = r.choice(["B", "C"])
    fig, A = euclid_svg(a_, b_, c_, side)
    BJ, CJ = F(a_ * a_, c_), F(b_ * b_, c_)
    assert BJ + CJ == c_ and abs(float(BJ) - A[0]) < 1e-9
    if side == "B":
        sq, rect, leg, seg, val, segv = "□ADEB", "□BFKJ", a_, "BJ", a_ * a_, BJ
        chain = "△EBA = △EBC (EB ∥ DC), △EBC ≡ △ABF (SAS 합동: EB = AB, BC = BF, ∠EBC = ∠ABF = 90° + ∠ABC), △ABF = △JBF (BF ∥ AK)"
        rel = "△EBA = △EBC = △ABF = △JBF"
        side_len = "BF"
    else:
        sq, rect, leg, seg, val, segv = "□ACHI", "□JKGC", b_, "CJ", b_ * b_, CJ
        chain = "△HCA = △HCB (HC ∥ BI), △HCB ≡ △ACG (SAS 합동: HC = AC, BC = GC, ∠HCB = ∠ACG = 90° + ∠ACB), △ACG = △JCG (CG ∥ AK)"
        rel = "△HCA = △HCB = △ACG = △JCG"
        side_len = "CG"
    prompt = ("오른쪽 그림은 ∠A = 90°인 직각삼각형 ABC의 세 변을 각각 한 변으로 하는 정사각형 ADEB, ACHI, BFGC를 그린 것이다. 점 A에서 BC에 내린 수선의 발을 J, "
              "AJ의 연장선이 FG와 만나는 점을 K라 하자. AB = %d cm, AC = %d cm일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 넓이가 같은 삼각형을 이용하여 %s의 넓이를 구하시오.\n(2) %s의 길이를 구하시오.") % (a_, b_, rect, seg)
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) %d cm^2 (2) %s cm" % (val, plain(segv)), h=60,
                model="(1) %s. 따라서 %s = 2 × %s = 2 × %s = %s = %d^2 = %d cm^2. (2) BC^2 = %d^2 + %d^2 = %d이므로 BC = %d. %s = %s × %s = %d × %s = %d이므로 %s = %s cm." % (
                    chain, rect, rel.split(" = ")[-1], rel.split(" = ")[0], sq, leg, val, a_, b_, c_ * c_, c_, rect, side_len, seg, c_, seg, val, seg, fs(segv)),
                keyPoints=[rel, "%s = %s = %d cm^2" % (rect, sq, val), "BC = %d" % c_, "%s = %s cm" % (seg, plain(segv))],
                rubric=[{"text": "(1) 평행선과 합동을 이용해 %s 임을 설명함 (일부만 맞으면 2점)" % rel, "points": 5},
                        {"text": "(1) %s = %s = %d cm^2" % (rect, sq, val), "points": 3},
                        {"text": "(2) BC의 길이 %d cm를 구하고 %s = %d × %s 식을 세움" % (c_, rect, c_, seg), "points": 3},
                        {"text": "(2) %s = %s cm" % (seg, plain(segv)), "points": 3}],
                topic="피타고라스 정리의 설명", level="최상")


# ======================================================================
# 정답 번호 고르게 (E팀, 2026-12-15) — 이 파일의 모든 선택형이 여기 mc / mcs / pick_sets 를 거친다.
# common.mc 는 정답보다 작은(큰) 오답 후보가 모자라면 정답을 가운데로 당겨 ②·③에 몰린다.
# 여기서는 20회 × 12문항 동안 번호별 사용 횟수(_CNT)를 세어, 덜 쓴 번호에 정답이 오게 오답을 고른다.
# 오답은 출제자가 준 후보(실수 유형)를 먼저 쓰고, 한쪽이 모자랄 때만 '정답 ± 같은 간격' 값을 보탠다(0·음수·범위 밖 값은 보태지 않는다).
import common as _cm
_CNT = [0] * 5


def _least(r, feas, cost=None):
    cost = cost or {}
    best = min(_CNT[t] + cost.get(t, 0) for t in feas)
    return r.choice([t for t in feas if _CNT[t] + cost.get(t, 0) == best])


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    isnum = isinstance(ans, (int, F)) and not isinstance(ans, bool)
    wrong = list(wrong)
    if keep_order or not isnum:
        ch, a = _cm.mc(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
        _CNT[int(a) - 1] += 1
        return ch, a
    if (fmt is not None and isinstance(ans, int) and len(wrong) == 4 and all(isinstance(w, int) for w in wrong)
            and set(wrong) | {ans} == set(range(5)) and not all(str(k) in str(fmt(k)) for k in range(5))):
        # 보기 번호(0~4)를 넘긴 경우(문장 보기): 정답 자리를 덜 쓴 번호로
        t = _least(r, range(5))
        rest = list(wrong); r.shuffle(rest)
        order = rest[:t] + [ans] + rest[t:]
        shown = [fmt(k) for k in order]
        assert len(set(shown)) == 5
        _CNT[t] += 1
        return shown, str(t + 1)
    A = F(ans)
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    given = []
    for w in wrong:
        if isinstance(w, (int, F)) and not isinstance(w, bool) and F(w) != A and ok(F(w)) and F(w) not in given:
            given.append(F(w))
    neg_ok = A <= 0 or any(g <= 0 for g in given)
    if A.denominator > 1:
        step = F(1, A.denominator)
    else:
        a = abs(A)
        step = F(1 if a < 30 else 2 if a < 60 else 5 if a < 200 else 10 if a < 1000 else 50)
        gaps = [abs(g - A) for g in given if g.denominator == 1]
        if gaps and min(gaps) > step and a >= 30:
            step = min(gaps) if min(gaps) <= a / 4 else step
    fills = []
    for k in range(1, 40):
        for c in (A - k * step, A + k * step):
            if c not in given and c not in fills and ok(c) and (neg_ok or c > 0):
                fills.append(c)
    sg, lg = [g for g in given if g < A], [g for g in given if g > A]
    sf = sorted([f for f in fills if f < A], key=lambda v: A - v)
    lf = sorted([f for f in fills if f > A], key=lambda v: v - A)
    feas, cost = [], {}
    for t in range(5):
        if t <= len(sg) + len(sf) and 4 - t <= len(lg) + len(lf):
            feas.append(t)
            cost[t] = 1.5 * (max(0, t - len(sg)) + max(0, 4 - t - len(lg)))
    assert feas, ("보기를 만들 수 없음", ans, wrong)
    t = _least(r, feas, cost)
    chosen = (sg + sf)[:t] + (lg + lf)[:4 - t]
    chosen = [int(c) if (isinstance(ans, int) and c.denominator == 1) else c for c in chosen]
    ch, a = _cm.mc(r, ans, chosen, fmt=fmt, lo=lo, hi=hi)
    assert int(a) - 1 == t, (ans, chosen, a, t)
    _CNT[t] += 1
    return ch, a


def mcs(r, ans, wrong):
    """문자열 보기 5개: 정답 자리를 덜 쓴 번호로, 오답은 섞는다."""
    opts = [w for w in dict.fromkeys(wrong) if w != ans][:4]
    assert len(opts) == 4, (ans, wrong)
    t = _least(r, range(5))
    r.shuffle(opts)
    order = opts[:t] + [ans] + opts[t:]
    _CNT[t] += 1
    return order, str(t + 1)


def pick_sets(r, key, SETS):
    """<보기> 고르기: SETS 순서(ㄱ, ㄴ, …)를 지키면서 정답 key 가 덜 쓴 번호에 오게 나머지 4개를 고른다."""
    i = SETS.index(key)
    before, after = SETS[:i], SETS[i + 1:]
    feas = [t for t in range(5) if t <= len(before) and 4 - t <= len(after)]
    t = _least(r, feas)
    opts = sorted(r.sample(before, t) + [key] + r.sample(after, 4 - t), key=SETS.index)
    _CNT[t] += 1
    return opts, str(t + 1)
# ======================================================================


# ======================================================================
# [12/20 현행 맞춤] 바꾸지 않은 문항이 이미 서버에 올라간 21~40회와 똑같이 나오게 하는 장치.
# 한 회차의 모든 문항이 난수 r 하나를 차례로 쓰므로, 바꾼 문항이 난수를 다르게 쓰면 뒤 문항이 모두 달라진다.
# 그래서 바꾼 자리에서는 옛 문항(_old_…)을 먼저 만들어 r 을 예전과 똑같이 쓰고(결과는 버림),
# 새 문항은 그 시점의 r 상태에서 갈라진 별도 난수 r2 로 만든다.
import random as _keep_rnd


def keep(old, new, name=None):
    def w(r):
        old(r)
        saved = list(_CNT) if "_CNT" in globals() else None          # 정답 번호 고르기 카운터도 예전 그대로 되돌린다
        r2 = _keep_rnd.Random("keep-%s-%r" % (name or new.__name__, r.getstate()[1][:8]))
        it = new(r2)
        if saved is not None:
            _CNT[:] = saved
        return it
    w.__name__ = name or getattr(new, "__name__", "new")
    return w


# ---- 옛 문항(난수 소비용, 12/20 이전 코드 그대로) ----
def _old_q6(r):
    a, b, c = r.choice([t for t in TR if t[2] <= 20])
    dx, dy = (a, b) if r.random() < 0.5 else (b, a)
    x1, y1 = r.randint(-6, 4), r.randint(-6, 4)
    x2, y2 = x1 + dx * r.choice([1, -1]), y1 + dy * r.choice([1, -1])
    assert (x2 - x1) ** 2 + (y2 - y1) ** 2 == c * c
    pt = lambda x, y: "(%d, %d)" % (x, y)
    ch, an = mc(r, F(c), [F(dx + dy), F(c + 1), F(c - 1), F(abs(x2) + abs(y2)), F(c + 2)], lo=0)
    return dict(type="mc", prompt="좌표평면 위의 두 점 A%s, B%s 사이의 거리는?" % (pt(x1, y1), pt(x2, y2)), choices=ch, answer=an,
                why="가로 %d, 세로 %d인 직각삼각형의 빗변: AB^2 = %d^2 + %d^2 = %d, AB = %d." % (dx, dy, dx, dy, c * c, c), topic="두 점 사이의 거리", level="중")


def _old_q12(r):
    while True:
        d, s, m = r.choice([t for t in TR if t[2] <= 30] + [(t[1], t[0], t[2]) for t in TR if t[2] <= 30])
        a = r.randint(1, s - 1); b = s - a
        if a != b:
            break
    ans = F(m)
    A, B = (0, a), (d, b)
    # P는 B의 대칭점 B'(d, −b)과 A를 이은 선분이 x축과 만나는 점
    px = d * a / (a + b)
    tot = math.dist(A, (px, 0)) + math.dist((px, 0), B)
    assert abs(tot - m) < 1e-9
    assert all(math.dist(A, (t / 10, 0)) + math.dist((t / 10, 0), B) >= m - 1e-9 for t in range(-50, 10 * d + 50))
    straight = math.dist(A, B)
    ch, an = mc(r, ans, [F(round(straight)) if round(straight) != m else F(m - 2), F(d + a + b), F(a + b), ans + 1, ans - 1], lo=0)
    return dict(type="mc", prompt="좌표평면 위의 두 점 A(0, %d), B(%d, %d)%s x축 위를 움직이는 점 P에 대하여 AP + PB의 최솟값은?" % (a, d, b, "과" if str(b)[-1] in "013678" else "와"),
                choices=ch, answer=an,
                why="점 B를 x축에 대하여 대칭이동한 점 B'(%d, −%d)에 대하여 AP + PB = AP + PB' ≥ AB'. AB'^2 = %d^2 + %d^2 = %d, 최솟값 %d." % (d, b, d, a + b, m * m, m),
                topic="최단 거리", level="상", src="모의 변형")


def _old_s16(r):
    reps = {}
    for a, b, c in TR:
        if c <= 30:
            reps.setdefault(c, set()).update({(a, b), (b, a)})
    for c in range(1, 31):
        reps.setdefault(c, set()).add((0, c))
    while True:
        d = r.choice([c for c in reps if len(reps[c]) >= 3])
        (u1, v1), (u2, v2) = r.sample(sorted(reps[d]), 2)
        p = r.randint(-4, 6)
        A = (p - u1, v1); B = (p + u2, v2)
        if v1 > 0 and v2 > 0 and u1 > 0 and u2 > 0 and A[0] != B[0] and (u1, v1) != (u2, v2):
            break
    xs = [F(x) for x in range(-60, 61) if (x - A[0]) ** 2 + A[1] ** 2 == (x - B[0]) ** 2 + B[1] ** 2]
    # 일차방정식의 해 = p (유일)
    k1 = 2 * (B[0] - A[0]); k0 = A[0] ** 2 + A[1] ** 2 - B[0] ** 2 - B[1] ** 2
    assert F(-k0, k1) == p and xs == [p]
    pt = lambda X: "(%d, %d)" % X
    prompt = ("좌표평면 위의 두 점 A%s, B%s에서 같은 거리에 있는 x축 위의 점 P에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 점 P의 좌표를 구하시오.\n(2) 선분 PA의 길이를 구하시오.") % (pt(A), pt(B))
    pa2 = lambda x: "(%s)^2 + %d^2" % ("x" if A[0] == 0 else ("x − %d" % A[0] if A[0] > 0 else "x + %d" % -A[0]), A[1])
    pb2 = "(%s)^2 + %d^2" % ("x" if B[0] == 0 else ("x − %d" % B[0] if B[0] > 0 else "x + %d" % -B[0]), B[1])
    return dict(type="essay", prompt=prompt, answer="(1) P(%d, 0) (2) %d" % (p, d), h=46,
                model="(1) P(x, 0)이라 하면 PA^2 = %s, PB^2 = %s. PA^2 = PB^2에서 %dx = %d, x = %d. 따라서 P(%d, 0). (2) PA^2 = %d^2 + %d^2 = %d이므로 PA = %d."
                      % (pa2(0), pb2, k1, -k0, p, p, abs(p - A[0]), A[1], d * d, d),
                keyPoints=["PA^2 = %s" % pa2(0), "PB^2 = %s" % pb2, "P(%d, 0)" % p, "PA = %d" % d],
                rubric=[{"text": "(1) PA^2, PB^2을 x에 대한 식으로 나타냄", "points": 4}, {"text": "(1) PA^2 = PB^2을 풀어 P(%d, 0)" % p, "points": 4},
                        {"text": "(2) PA^2 = %d^2 + %d^2 = %d (좌표평면에 직각삼각형을 그려 구해도 인정)" % (abs(p - A[0]), A[1], d * d), "points": 3}, {"text": "(2) PA = %d" % d, "points": 3}],
                topic="두 점 사이의 거리", level="최상")



if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, keep(_old_q6, q6), q7, q8, q9, q10, q11, keep(_old_q12, q12), s13, s14, s15, keep(_old_s16, s16)])
