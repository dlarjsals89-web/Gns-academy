#!/usr/bin/env python3
"""공수2-01 좌표평면 ③ 응용·심화 학교 시험형 (선택형 12 + 서답 1 + 서술 3). 출제팀 13.
범위: 두 점 사이의 거리, 선분의 내분점, 삼각형의 무게중심(내분점의 활용). 외분점은 2022 개정 교육과정 밖이라 내지 않는다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t13_h2util import *

# ---- (검수 2라운드) 정답 번호 쏠림 방지: 정답 자리 t(0~4)를 먼저 고르고, 정답보다 작은 오답 t개·큰 오답 4−t개만 넘긴다. ----
# 오답은 문항이 준 후보(실수 유형)를 먼저 쓰고, 모자랄 때만 '정답 ± 같은 간격' 값을 보탠다(pad=False 면 보태지 않음).
# 보탠 값은 padok(v) 를 통과해야 한다 — 기본: 후보가 모두 정수면 정수, 후보가 모두 양수면 양수(개수·길이에 0·음수 금지).
_mc_common = mc


def _zpos(r):
    """정답 자리(0~4): 회차마다 0~4를 섞은 묶음에서 차례로 꺼낸다 → 한 회차 안에서도, 20회 전체로도 ①~⑤가 고르게 나온다."""
    r = getattr(r, "_zsrc", r)          # 문항 안에서 따로 만든 난수(random.Random(...))는 회차의 난수 묶음을 같이 쓴다
    deck = getattr(r, "_zdeck", None)
    if not deck:
        deck = [0, 1, 2, 3, 4]
        r.shuffle(deck)
        r._zdeck = deck
    return deck.pop()


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None, pad=True, padok=None, step=None):
    isnum = lambda v: isinstance(v, (int, F)) and not isinstance(v, bool)
    wrong = list(wrong)
    if not isnum(ans) or keep_order:
        return _mc_common(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
    rng = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    given = list(dict.fromkeys(w for w in wrong if isnum(w) and w != ans and rng(w)))
    lows, highs = [w for w in given if w < ans], [w for w in given if w > ans]
    if pad:
        allint = all(F(w).denominator == 1 for w in given + [ans])
        allpos = ans > 0 and all(w > 0 for w in given)
        nonneg = ans >= 0 and all(w >= 0 for w in given)
        if step is None:
            step = min([abs(w - ans) for w in given] or [1])
            if allint:
                step = max(1, int(step))
        for k in range(1, 9):
            for c in (ans - step * k, ans + step * k):
                if allint:
                    c = int(c)
                if c in lows or c in highs or not rng(c):
                    continue
                if padok is not None:
                    if not padok(c):
                        continue
                elif (allpos and c <= 0) or (nonneg and c < 0):
                    continue
                (lows if c < ans else highs).append(c)
    t = _zpos(r)
    t = max(4 - len(highs), min(t, len(lows)))
    assert 0 <= t <= len(lows) and 4 - t <= len(highs), ("오답 후보 부족", ans, wrong)
    return _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=fmt, lo=lo, hi=hi)


def mc_pos(r, ans, wrong, fmt=str):
    """문자열(식·문장) 보기: 정답을 r 로 고른 자리에 둔다. 오답은 준 순서대로 4개."""
    opts = []
    for w in wrong:
        if w != ans and w not in opts and len(opts) < 4:
            opts.append(w)
    assert len(opts) == 4, ("보기 부족", ans, wrong)
    opts.insert(_zpos(r), ans)
    shown = [fmt(o) for o in opts]
    assert len(set(shown)) == 5
    return shown, str(opts.index(ans) + 1)


def pick_sets(r, key, allsets):
    """<보기> 조합 보기(ㄱ / ㄴ / ㄱ, ㄴ …): 순서는 관례대로 두되, 정답 자리가 고르게 되도록 함께 실을 오답 4개를 고른다."""
    i = allsets.index(key)
    before, after = allsets[:i], allsets[i + 1:]
    t = _zpos(r)
    t = max(4 - len(after), min(t, len(before)))
    opts = sorted(r.sample(before, t) + [key] + r.sample(after, 4 - t), key=allsets.index)
    return opts, str(opts.index(key) + 1)


_mcb_t13 = globals().get("mcb")


def mcb(r, ans, wrong, fmt=None, lo=None, hi=None):
    """t13_h2util.mcb 대신: 수 보기는 위 mc()(자리 묶음)로, 좌표 같은 보기는 원래 mcb 로."""
    if isinstance(ans, (int, F)) and not isinstance(ans, bool):
        return mc(r, ans, wrong, fmt=fmt, lo=lo, hi=hi)
    return _mcb_t13(r, ans, wrong, fmt=fmt, lo=lo, hi=hi)


META = dict(unit="h2-plane", tag="공수2-01", title="좌표평면", grade="공통수학2")
TUP = lambda t: pt(*t)


def ri(r, a, b, no0=False):
    while True:
        v = r.randint(a, b)
        if not (no0 and v == 0):
            return v


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        A = (ri(r, -5, 5, 1), ri(r, -5, 5, 1)); B = (ri(r, -5, 6, 1), ri(r, -5, 5, 1))
        dx, dy = B[0] - A[0], B[1] - A[1]
        if dx and dy and abs(dx) != abs(dy) and min(A + B) < 0:
            break
    s = dx * dx + dy * dy
    assert s == dist2(A, B)
    wr = [(A[0] + B[0]) ** 2 + (A[1] + B[1]) ** 2, (abs(dx) + abs(dy)) ** 2, abs(dx * dx - dy * dy), (A[0] - B[1]) ** 2 + (A[1] - B[0]) ** 2]
    ch, a = mcb(r, s, wr, fmt=sqf, lo=0)
    return dict(type="mc", prompt="두 점 %s, %s 사이의 거리는?" % (P("A", *A), P("B", *B)), choices=ch, answer=a,
                why="AB = √((%d)^2 + (%d)^2) = √%d = %s." % (dx, dy, s, sqp(s)), topic="두 점 사이의 거리", level="하")


def q2(r):
    m, n = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (3, 4), (1, 4)])
    while True:
        A = (r.randint(-5, 4), r.randint(-5, 4))
        u, w = r.randint(-2, 2), r.randint(-2, 2)
        if u and w:
            break
    B = (A[0] + (m + n) * u, A[1] + (m + n) * w)
    Pp = tuple(F(n * A[i] + m * B[i], m + n) for i in range(2))
    assert all(x.denominator == 1 for x in Pp)
    sw = tuple(F(m * A[i] + n * B[i], m + n) for i in range(2))
    mid = tuple(F(A[i] + B[i], 2) for i in range(2))
    wr = [sw, mid, (Pp[1], Pp[0]), (sw[0], Pp[1]), (Pp[0], sw[1]), (-Pp[0], Pp[1]), (Pp[0], -Pp[1])]
    if m != n:
        wr.insert(1, tuple(F(m * B[i] - n * A[i], m - n) for i in range(2)))
    ch, a = mcb(r, Pp, wr, fmt=TUP)
    return dict(type="mc", prompt="두 점 %s, %s에 대하여 선분 AB를 %d : %d로 내분하는 점의 좌표는?" % (P("A", *A), P("B", *B), m, n),
                choices=ch, answer=a, why="((%d×%d + %d×%d)/%d, (%d×%d + %d×%d)/%d) = %s." % (m, B[0], n, A[0], m + n, m, B[1], n, A[1], m + n, ptp(*Pp)),
                topic="선분의 내분점", level="하")


def q3(r):
    while True:
        A = (r.randint(-6, 6), r.randint(-6, 6)); B = (r.randint(-6, 6), r.randint(-6, 6)); G = (r.randint(-3, 3), r.randint(-3, 3))
        C = (3 * G[0] - A[0] - B[0], 3 * G[1] - A[1] - B[1])
        if area2(A, B, C) and max(map(abs, C)) <= 12 and A != B:
            break
    assert (A[0] + B[0] + C[0], A[1] + B[1] + C[1]) == (3 * G[0], 3 * G[1])
    ans = C[0] + C[1]
    sg, sa, sb = G[0] + G[1], A[0] + A[1], B[0] + B[1]
    wr = [sg - sa - sb, 3 * sg + sa + sb, 2 * sg - sa - sb, -ans, 3 * sg - sa + sb]
    ch, a = mcb(r, ans, wr)
    return dict(type="mc", prompt="세 점 %s, %s, C(a, b)를 꼭짓점으로 하는 삼각형 ABC의 무게중심의 좌표가 %s일 때, a + b의 값은?" % (P("A", *A), P("B", *B), pt(*G)),
                choices=ch, answer=a, why="(%d + %d + a)/3 = %d, (%d + %d + b)/3 = %d에서 a = %d, b = %d. a + b = %d." % (A[0], B[0], G[0], A[1], B[1], G[1], C[0], C[1], ans),
                topic="삼각형의 무게중심", level="하")


def q4(r):
    while True:
        A = (ri(r, -5, 5), ri(r, 1, 6) * r.choice([1, -1])); B = (ri(r, -5, 6), ri(r, -6, 6, 1))
        if A[0] == B[0] or A[1] == B[1]:
            continue
        p = F(B[0] ** 2 + B[1] ** 2 - A[0] ** 2 - A[1] ** 2, 2 * (B[0] - A[0]))
        if p.denominator == 1 and abs(p) <= 9 and p not in (A[0], B[0]):
            break
    p = int(p)
    assert dist2(A, (p, 0)) == dist2(B, (p, 0))
    qy = F(B[0] ** 2 + B[1] ** 2 - A[0] ** 2 - A[1] ** 2, 2 * (B[1] - A[1]))
    wr = [qy, -p, F(A[0] + B[0], 2), p + 1, p - 1]
    ch, a = mcb(r, p, wr)
    return dict(type="mc", prompt="두 점 %s, %s에서 같은 거리에 있는 x축 위의 점 P의 x좌표는?" % (P("A", *A), P("B", *B)), choices=ch, answer=a,
                why="P(p, 0)이라 하면 AP^2 = BP^2에서 (p − %d)^2 + %d = (p − %d)^2 + %d, p = %d." % (A[0], A[1] ** 2, B[0], B[1] ** 2, p),
                topic="두 점 사이의 거리", level="중")


def q5(r):
    while True:
        A, B, C = [(r.randint(-5, 5), r.randint(-5, 5)) for _ in range(3)]
        if area2(A, B, C) and len({A, B, C}) == 3:
            D = (A[0] + C[0] - B[0], A[1] + C[1] - B[1])
            if max(map(abs, D)) <= 10:
                break
    Dl = tuple(map(F, D))
    wr = [tuple(map(F, (A[0] + B[0] - C[0], A[1] + B[1] - C[1]))), tuple(map(F, (B[0] + C[0] - A[0], B[1] + C[1] - A[1]))),
          (F(A[0] + C[0], 2), F(A[1] + C[1], 2)), (Dl[1], Dl[0]), (-Dl[0], Dl[1]), (Dl[0], -Dl[1])]
    ch, a = mcb(r, Dl, wr, fmt=TUP)
    return dict(type="mc", prompt="평행사변형 ABCD의 세 꼭짓점이 %s, %s, %s일 때, 꼭짓점 D의 좌표는?" % (P("A", *A), P("B", *B), P("C", *C)),
                choices=ch, answer=a, why="두 대각선 AC, BD의 중점이 일치하므로 D = A + C − B = %s." % ptp(*D), topic="내분점(중점)의 활용", level="중")


def q6(r):
    while True:
        A = (r.randint(-5, 5), r.randint(-5, 5)); B = (r.randint(-5, 5), r.randint(-5, 5)); c = r.randint(-5, 6)
        if A[0] == B[0] or A[1] == B[1] or c == B[1]:
            continue
        a = B[0] - F((A[1] - B[1]) * (c - B[1]), A[0] - B[0])
        if a.denominator == 1 and abs(a) <= 12:
            break
    a = int(a); C = (a, c)
    assert dist2(A, C) == dist2(A, B) + dist2(B, C) and area2(A, B, C)
    wa = A[0] - F((B[1] - A[1]) * (c - A[1]), B[0] - A[0])
    wr = [wa, B[0] + F((A[1] - B[1]) * (c - B[1]), A[0] - B[0]), -a, a + 1, a - 2]
    ch, an = mcb(r, a, wr)
    return dict(type="mc", prompt="세 점 %s, %s, C(a, %d)를 꼭짓점으로 하는 삼각형 ABC가 ∠B = 90°인 직각삼각형일 때, a의 값은?" % (P("A", *A), P("B", *B), c),
                choices=ch, answer=an, why="AC^2 = AB^2 + BC^2: %d = %d + %d이 되는 a = %d." % (dist2(A, C), dist2(A, B), dist2(B, C), a),
                topic="두 점 사이의 거리와 직각삼각형", level="중")


def q7(r):
    for _ in range(500):
        A = (r.randint(-6, 6), r.randint(-6, 6)); B = (r.randint(-6, 6), r.randint(-6, 6))
        # x(t) = A0 + t(B0 - A0) < 0, y(t) = A1 + t(B1 - A1) > 0, 0 < t < 1
        lo, hi = F(0), F(1)
        ok = True
        for (a0, d, sgn) in ((A[0], B[0] - A[0], -1), (A[1], B[1] - A[1], 1)):
            # sgn*(a0 + t d) > 0
            if d == 0:
                ok = ok and sgn * a0 > 0
                continue
            t0 = F(-a0, d)
            if sgn * d > 0:
                lo = max(lo, t0)
            else:
                hi = min(hi, t0)
        if ok and 0 < lo < hi < 1:
            break
    else:
        raise AssertionError("q7")
    # 확인: 구간 안쪽/바깥쪽 몇 점
    for t in (lo + (hi - lo) / 3, (lo + hi) / 2):
        x, y = A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1]); assert x < 0 < y
    for t in (lo - F(1, 1000), hi + F(1, 1000)):
        x, y = A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1]); assert not (x < 0 < y)
    ans = (lo, hi)
    wr = [(1 - hi, 1 - lo), (F(0), hi), (lo, F(1)), (F(0), lo), (hi, F(1)), (lo / 2, hi / 2)]
    ch, a = mcb(r, ans, wr, fmt=lambda iv: "%s < t < %s" % (fs(iv[0]), fs(iv[1])))
    return dict(type="mc", prompt="두 점 %s, %s에 대하여 선분 AB를 t : (1 − t)로 내분하는 점이 제2사분면 위에 있도록 하는 실수 t의 값의 범위는? (단, 0 < t < 1)" % (P("A", *A), P("B", *B)),
                choices=ch, answer=a, why="내분점 ((1 − t)×%d + t×%d, (1 − t)×%d + t×%d)의 x좌표 < 0, y좌표 > 0을 풀면 %s < t < %s." % (A[0], B[0], A[1], B[1], plain(lo), plain(hi)),
                topic="선분의 내분점", level="중")


def q8_old(r):          # (거리가 주어진 두 점 — 모의고사형 보강으로 8번에서 빠짐. 4·6번이 같은 계열)
    while True:
        p, q = r.randint(-4, 5), r.randint(-4, 5)
        a1 = r.randint(-5, 6); a2 = p + q - a1
        N = p * p + q * q - 2 * a1 * a2
        if a1 != a2 and N > 0 and a1 * a2 != 0 and not isq(N) and N <= 80:
            break
    sols = [a for a in range(-60, 61) if (p - a) ** 2 + (a - q) ** 2 == N]
    assert sorted(sols) == sorted([a1, a2])
    ans = a1 * a2
    wr = [a1 + a2, 2 * ans, -ans, F(N, 2), p * q]
    ch, a = mcb(r, ans, wr)
    return dict(type="mc", prompt="두 점 A(%d, a), B(a, %d) 사이의 거리가 %s일 때, 모든 실수 a의 값의 곱은?" % (p, q, sqf(N)), choices=ch, answer=a,
                why="(a − %d)^2 + (%d − a)^2 = %d을 정리하면 2a^2 − %da + %d = 0, 두 근의 곱 %d." % (p, q, N, 2 * (p + q), p * p + q * q - N, ans),
                topic="두 점 사이의 거리", level="중")


def q9(r):
    while True:
        A = (r.randint(-5, 5), ri(r, -5, 5, 1)); B = (r.randint(-5, 6), ri(r, -5, 5, 1))
        if A[0] != B[0] and (A[0] + B[0]) % 2 != 0 or (A[0] != B[0] and r.random() < 0.4):
            break
    S = A[0] ** 2 + A[1] ** 2 + B[0] ** 2 + B[1] ** 2
    f = lambda p: dist2(A, (p, 0)) + dist2(B, (p, 0))
    p0 = F(A[0] + B[0], 2)
    ans = f(p0)
    assert ans == S - F((A[0] + B[0]) ** 2, 2) and all(f(p0 + d) > ans for d in (F(1, 100), F(-1, 100), 1, -1))
    wr = [S, (A[0] - B[0]) ** 2 + A[1] ** 2 + B[1] ** 2, A[1] ** 2 + B[1] ** 2, ans + F(1, 2), f(int(p0) if p0.denominator == 1 else int(p0 + F(1, 2)))]
    ch, a = mcb(r, ans, wr, lo=0)
    return dict(type="mc", prompt="두 점 %s, %s와 x축 위의 점 P에 대하여 AP^2 + BP^2의 최솟값은?" % (P("A", *A), P("B", *B)), choices=ch, answer=a,
                why="P(p, 0): AP^2 + BP^2 = 2p^2 − %dp + %d = 2(p − %s)^2 + %s. 최솟값 %s." % (2 * (A[0] + B[0]), S, plain(p0), plain(ans), plain(ans)),
                topic="거리의 제곱의 최솟값", level="중상")


def q10_old(r):         # (중선정리 — 모의고사형 보강으로 10번에서 빠짐)
    while True:
        a, b, c = r.randint(4, 12), r.randint(3, 10), r.randint(3, 10)
        if a < b + c and b < a + c and c < a + b and b != c and (2 * b * b + 2 * c * c - a * a) > 0:
            break
    am2 = F(2 * b * b + 2 * c * c - a * a, 4)
    x = F(c * c - b * b, 2 * a); y2 = c * c - (x + F(a, 2)) ** 2      # B(−a/2, 0), C(a/2, 0), M = 원점
    assert y2 > 0 and (x - F(a, 2)) ** 2 + y2 == b * b and x * x + y2 == am2
    wr = [F(2 * b * b + 2 * c * c - a * a, 2), F(b * b + c * c - a * a, 2), F(b * b + c * c, 2), F(b * b + c * c - a * a, 4), am2 + F(a * a, 4)]
    ch, an = mcb(r, am2, wr, fmt=sqf, lo=0)
    return dict(type="mc", prompt="삼각형 ABC에서 AB = %d, AC = %d, BC = %d이고 변 BC의 중점을 M이라 할 때, 선분 AM의 길이는?" % (c, b, a), choices=ch, answer=an,
                why="중선정리 AB^2 + AC^2 = 2(AM^2 + BM^2): %d + %d = 2(AM^2 + %s), AM^2 = %s, AM = %s." % (c * c, b * b, plain(F(a * a, 4)), plain(am2), sqp(am2)),
                topic="중선정리(파푸스의 정리)", level="중상")


def q11(r):
    while True:
        A = (r.randint(-4, 4), r.randint(-4, 4))
        u, v = r.sample(PYV, 2)
        if u[0] * v[1] - u[1] * v[0] == 0:
            continue
        lu, lv = isqrt(u[0] ** 2 + u[1] ** 2), isqrt(v[0] ** 2 + v[1] ** 2)
        if lu == lv:
            continue
        B = (A[0] + u[0], A[1] + u[1]); C = (A[0] + v[0], A[1] + v[1])
        D = tuple(F(lv * B[i] + lu * C[i], lu + lv) for i in range(2))
        if max(map(abs, B + C)) <= 14 and all(x.denominator in (1, 2, 3, 5) for x in D):
            break
    import math
    ang = lambda P1, P2: math.atan2(float(P2[1] - A[1]), float(P2[0] - A[0])) - math.atan2(float(P1[1] - A[1]), float(P1[0] - A[0]))
    t1, t2 = abs(ang(B, D)) % (2 * math.pi), abs(ang(D, C)) % (2 * math.pi)
    t1, t2 = min(t1, 2 * math.pi - t1), min(t2, 2 * math.pi - t2)
    assert abs(t1 - t2) < 1e-9
    ans = D[0] + D[1]
    sw = tuple(F(lu * B[i] + lv * C[i], lu + lv) for i in range(2))
    wr = [sw[0] + sw[1], F(B[0] + C[0] + B[1] + C[1], 2), ans + 1, ans - 1, -ans]
    ch, a = mcb(r, ans, wr)
    return dict(type="mc", prompt="세 점 %s, %s, %s를 꼭짓점으로 하는 삼각형 ABC에서 ∠A의 이등분선이 변 BC와 만나는 점을 D(p, q)라 할 때, p + q의 값은? (단, BD : DC = AB : AC이다.)"
                % (P("A", *A), P("B", *B), P("C", *C)), choices=ch, answer=a,
                why="AB = %d, AC = %d이므로 D는 선분 BC를 %d : %d로 내분하는 점 %s. p + q = %s." % (lu, lv, lu, lv, ptp(*D), plain(ans)),
                topic="내분점과 각의 이등분선", level="상")


def q12(r):
    m, n = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)])
    while True:
        A = (r.randint(-6, 6), r.randint(-6, 6)); B = (r.randint(-6, 6), r.randint(-6, 6)); G = (r.randint(-3, 3), r.randint(-3, 3))
        C = (3 * G[0] - A[0] - B[0], 3 * G[1] - A[1] - B[1])
        if area2(A, B, C) and max(map(abs, C)) <= 12:
            break
    ip = lambda X, Y: tuple(F(n * X[i] + m * Y[i], m + n) for i in range(2))
    D, E, Fp = ip(A, B), ip(B, C), ip(C, A)
    assert ((D[0] + E[0] + Fp[0]) / 3, (D[1] + E[1] + Fp[1]) / 3) == G
    ans = C[0] + C[1]
    sg, sa, sb = G[0] + G[1], A[0] + A[1], B[0] + B[1]
    wr = [sg - sa - sb, 3 * sg + sa + sb, F(3 * sg * (m + n), m) - sa - sb, 3 * sg - sa + sb, -ans]
    ch, a = mcb(r, ans, wr)
    return dict(type="mc", prompt="세 점 %s, %s, C(a, b)를 꼭짓점으로 하는 삼각형 ABC에서 세 변 AB, BC, CA를 각각 %d : %d로 내분하는 점을 D, E, F라 하자. 삼각형 DEF의 무게중심의 좌표가 %s일 때, a + b의 값은?"
                % (P("A", *A), P("B", *B), m, n, pt(*G)), choices=ch, answer=a,
                why="삼각형 DEF의 무게중심은 삼각형 ABC의 무게중심과 같다. (%d + %d + a)/3 = %d, (%d + %d + b)/3 = %d → a + b = %d." % (A[0], B[0], G[0], A[1], B[1], G[1], ans),
                topic="무게중심의 성질", level="상")



# ------------------------------------------------------------------ 모의고사형(검수 G팀 보강): <보기> ㄱㄴㄷ, (가)(나) 조건
SETS7 = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
PAT7 = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)]


def bogi3(r, sts):
    truth = [bool(t) for _, t in sts]
    assert len(sts) == 3 and any(truth)
    key = ", ".join("ㄱㄴㄷ"[i] for i in range(3) if truth[i])
    opts, an = pick_sets(r, key, SETS7)
    return {"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], t) for i, (t, _) in enumerate(sts)]}, opts, an, key


def q8(r):
    """<보기> ㄱㄴㄷ — 두 점 사이의 거리 / 직각삼각형 판정 / 무게중심"""
    _r0 = r
    r = random.Random("h2-plane-8|" + q8_old(r)["prompt"])       # 옛 8번과 같은 만큼 난수를 쓰고 따로 난수를 만든다(다른 문항이 서버본과 달라지지 않게)
    r._zsrc = _r0
    truth = r.choice(PAT7)
    for _ in range(200000):
        B = (r.randint(-5, 5), r.randint(-5, 5))
        u = (r.choice([-4, -3, -2, -1, 1, 2, 3, 4]), r.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        if truth[1]:
            t = r.choice([-3, -2, -1, 1, 2, 3]); v = (-u[1] * t, u[0] * t)          # BA ⊥ BC
        else:
            v = (r.randint(-6, 6), r.randint(-6, 6))
        A = (B[0] + u[0], B[1] + u[1]); C = (B[0] + v[0], B[1] + v[1])
        sx, sy = A[0] + B[0] + C[0], A[1] + B[1] + C[1]
        right_B = (u[0] * v[0] + u[1] * v[1] == 0)
        if area2(A, B, C) and right_B == bool(truth[1]) and max(map(abs, A + C)) <= 9 and sx != sy and abs(u[0]) != abs(u[1]):
            break
    else:
        raise AssertionError("q8")
    ab2 = dist2(A, B)
    assert right_B == (dist2(A, C) == dist2(A, B) + dist2(B, C))                    # 피타고라스로 한 번 더
    G = (F(sx, 3), F(sy, 3))                                                        # (∠B = 90°인 격자점 삼각형은 무게중심이 정수가 되지 않는 경우가 많아 분수 좌표를 허용)
    f_ab2 = r.choice([v_ for v_ in ((abs(u[0]) + abs(u[1])) ** 2, abs(u[0] ** 2 - u[1] ** 2), ab2 + 1, dist2(A, C)) if v_ != ab2 and v_ > 0])
    fG = r.choice([g for g in ((G[1], G[0]), (F(sx, 2), F(sy, 2)), (G[0] + 1, G[1])) if tuple(g) != G])
    s1 = "선분 AB의 길이는 %s이다." % sqf(ab2 if truth[0] else f_ab2)
    s2 = "삼각형 ABC는 ∠B = 90°인 직각삼각형이다."
    s3 = "삼각형 ABC의 무게중심의 좌표는 %s이다." % pt(*(G if truth[2] else fG))
    box, opts, an, key = bogi3(r, [(s1, truth[0]), (s2, right_B), (s3, truth[2])])
    return dict(type="mc", prompt="세 점 %s, %s, %s를 꼭짓점으로 하는 삼각형 ABC에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % (P("A", *A), P("B", *B), P("C", *C)),
                box=box, choices=opts, answer=an,
                why="ㄱ. AB = %s. ㄴ. AB^2 = %s, BC^2 = %s, CA^2 = %s이므로 AB^2 + BC^2 %s CA^2 (∠B %s 90°). ㄷ. 세 꼭짓점의 x좌표의 합 %d, y좌표의 합 %d를 각각 3으로 나누면 무게중심 %s. 옳은 것: %s."
                    % (sqp(ab2), plain(ab2), plain(dist2(B, C)), plain(dist2(A, C)), "=" if right_B else "≠", "=" if right_B else "≠", sx, sy, ptp(*G), key),
                topic="거리·직각삼각형·무게중심 · 모의고사형 <보기>", level="중")


def q10(r):
    """(가)(나) — 변의 중점과 무게중심이 주어진 삼각형"""
    _r0 = r
    r = random.Random("h2-plane-10|" + q10_old(r)["prompt"])     # (위 8번과 같은 이유)
    r._zsrc = _r0
    while True:
        A = (r.randint(-5, 5), r.randint(-5, 5)); M = (r.randint(-4, 4), r.randint(-4, 4)); G = (r.randint(-3, 3), r.randint(-3, 3))
        B = (2 * M[0] - A[0], 2 * M[1] - A[1]); C = (3 * G[0] - A[0] - B[0], 3 * G[1] - A[1] - B[1])
        bc2 = dist2(B, C)
        if area2(A, B, C) and max(map(abs, B + C)) <= 12 and M != A and M != G and bc2 <= 200 and B != C:
            break
    assert ((A[0] + B[0]) / F(2), (A[1] + B[1]) / F(2)) == M and ((A[0] + B[0] + C[0]) / F(3), (A[1] + B[1] + C[1]) / F(3)) == G
    # C = 3G − 2M 으로도 확인 (A + B = 2M)
    assert C == (3 * G[0] - 2 * M[0], 3 * G[1] - 2 * M[1])
    kind = r.choice(["BC", "AC"])
    ans = bc2 if kind == "BC" else dist2(A, C)
    Cw = (3 * G[0] - A[0] - M[0], 3 * G[1] - A[1] - M[1])                             # M을 B로 착각
    wr = [dist2(M, Cw), dist2(B, Cw), dist2(M, C), dist2(A, B), dist2(B, C) if kind == "AC" else dist2(A, C), 4 * dist2(M, G)]
    ch, an = mcb(r, ans, [w for w in wr if w > 0], fmt=sqf, lo=0)
    return dict(type="mc", prompt="점 %s를 한 꼭짓점으로 하는 삼각형 ABC가 다음 조건을 만족시킬 때, 선분 %s의 길이는?" % (P("A", *A), kind),
                box={"title": "", "lines": ["(가) 변 AB의 중점의 좌표는 %s이다." % pt(*M), "(나) 삼각형 ABC의 무게중심의 좌표는 %s이다." % pt(*G)]},
                choices=ch, answer=an,
                why="(가)에서 B(%d, %d). (나)에서 (%d + %d + c)/3 = %d, (%d + %d + d)/3 = %d이므로 C(%d, %d). %s = %s."
                    % (B[0], B[1], A[0], B[0], G[0], A[1], B[1], G[1], C[0], C[1], kind, sqp(ans)),
                topic="중점과 무게중심 · 모의고사형 (가)(나)", level="중상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    want = r.choice([x for x in range(-6, 7) if x])          # 답 P(t, t)가 회차마다 고르게 나오도록 t를 먼저 정함 (검수팀)
    for _ in range(200000):
        A = (r.randint(-6, 6), r.randint(-6, 6)); B = (r.randint(-6, 6), r.randint(-6, 6))
        den = 2 * (B[0] + B[1] - A[0] - A[1])
        if den == 0 or A == B:
            continue
        t = F(B[0] ** 2 + B[1] ** 2 - A[0] ** 2 - A[1] ** 2, den)
        if t == want:
            break
    else:
        raise AssertionError("s13")
    t = int(t)
    assert dist2(A, (t, t)) == dist2(B, (t, t))
    sols = [s for s in range(-50, 51) if dist2(A, (s, s)) == dist2(B, (s, s))]
    assert sols == [t]
    return dict(type="short", prompt="두 점 %s, %s에 대하여 다음 조건을 만족시키는 점 P의 좌표를 구하시오.\n(가) 점 P는 직선 y = x 위에 있다.\n(나) 점 P는 두 점 A, B에서 같은 거리에 있다." % (P("A", *A), P("B", *B)),
                answer="(%d, %d)" % (t, t), accept=["(%d,%d)" % (t, t), "P(%d, %d)" % (t, t)],
                why="P(a, a)라 하면 AP^2 = BP^2에서 a = %d." % t, topic="두 점 사이의 거리 · 모의고사형 (가)(나)", level="중")


def lat_pts(R2):
    return [(x, y) for x in range(-isqrt(R2), isqrt(R2) + 1) for y in range(-isqrt(R2), isqrt(R2) + 1) if x * x + y * y == R2]


def eq2(X, Y):
    """PX^2 = PY^2 → ax + by = c (정수, 약분)"""
    a, b, c = 2 * (Y[0] - X[0]), 2 * (Y[1] - X[1]), Y[0] ** 2 + Y[1] ** 2 - X[0] ** 2 - X[1] ** 2
    g = gcd(gcd(abs(a), abs(b)), abs(c)) or 1
    if a < 0 or (a == 0 and b < 0):
        g = -g
    return a // g, b // g, c // g


def s14(r):
    while True:
        O = (r.randint(-3, 3), r.randint(-3, 3)); R2 = r.choice([5, 10, 13, 25, 25, 50, 65])
        vs = r.sample(lat_pts(R2), 3)
        A, B, C = [(O[0] + v[0], O[1] + v[1]) for v in vs]
        if area2(A, B, C) and max(map(abs, A + B + C)) <= 11:
            break
    e1, e2 = eq2(A, B), eq2(B, C)
    det = e1[0] * e2[1] - e1[1] * e2[0]
    x = F(e1[2] * e2[1] - e1[1] * e2[2], det); y = F(e1[0] * e2[2] - e1[2] * e2[0], det)
    assert (x, y) == O and dist2(A, O) == dist2(B, O) == dist2(C, O) == R2
    E1 = lin([(e1[0], "x"), (e1[1], "y")], str(e1[2]), "p"); E2 = lin([(e2[0], "x"), (e2[1], "y")], str(e2[2]), "p")
    return dict(type="essay", prompt="세 점 %s, %s, %s를 꼭짓점으로 하는 삼각형 ABC의 외심의 좌표를 구하시오. (단, 외심은 세 꼭짓점에서 같은 거리에 있는 점이다.) (풀이 과정을 쓰시오.)"
                % (P("A", *A), P("B", *B), P("C", *C)), answer=ptp(*O), h=46,
                model="외심을 P(x, y)라 하면 PA^2 = PB^2에서 %s, PB^2 = PC^2에서 %s. 연립하면 x = %d, y = %d이므로 외심은 %s." % (E1, E2, O[0], O[1], ptp(*O)),
                keyPoints=["PA = PB → " + E1, "PB = PC → " + E2, "외심 " + ptp(*O)],
                rubric=[{"text": "PA^2 = PB^2에서 식 %s 을 세움" % E1, "points": 3}, {"text": "PB^2 = PC^2(또는 PA^2 = PC^2)에서 식 %s 을 세움" % E2, "points": 3},
                        {"text": "외심의 좌표 %s" % ptp(*O), "points": 2}],
                topic="두 점 사이의 거리의 활용", level="중상")


def s15(r):
    m, n = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (3, 4), (4, 3)])
    while True:
        A = (r.randint(-6, 6), r.randint(-6, 6))
        u, w = r.randint(-2, 2), r.randint(-2, 2)
        B = (A[0] + (m + n) * u, A[1] + (m + n) * w)
        if (u or w) and area2((0, 0), A, B) and max(map(abs, B)) <= 12:
            break
    Pp = tuple(F(n * A[i] + m * B[i], m + n) for i in range(2))
    assert all(x.denominator == 1 for x in Pp)
    assert area2((0, 0), A, Pp) * n == area2((0, 0), Pp, B) * m      # 넓이비 확인
    op2 = Pp[0] ** 2 + Pp[1] ** 2
    prompt = ("원점 O와 두 점 %s, %s에 대하여 선분 AB 위의 점 P가\n(삼각형 OAP의 넓이) : (삼각형 OPB의 넓이) = %d : %d\n일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) AP : PB를 구하시오.\n(2) 점 P의 좌표와 선분 OP의 길이를 구하시오.") % (P("A", *A), P("B", *B), m, n)
    return dict(type="essay", prompt=prompt, answer="(1) %d : %d (2) P%s, OP = %s" % (m, n, ptp(*Pp), sqp(op2)), h=52,
                model="(1) 두 삼각형은 밑변 AP, PB에 대한 높이(점 O와 직선 AB 사이의 거리)가 같으므로 AP : PB = %d : %d. "
                      "(2) P는 선분 AB를 %d : %d로 내분하는 점: ((%d×%d + %d×%d)/%d, (%d×%d + %d×%d)/%d) = %s, OP = %s."
                      % (m, n, m, n, m, B[0], n, A[0], m + n, m, B[1], n, A[1], m + n, ptp(*Pp), ("√%s = %s" % (plain(op2), sqp(op2))) if "√" + plain(op2) != sqp(op2) else sqp(op2)),
                keyPoints=["높이가 같으므로 넓이비 = 밑변의 비", "AP : PB = %d : %d" % (m, n), "P%s" % ptp(*Pp), "OP = %s" % sqp(op2)],
                rubric=[{"text": "(1) 높이가 같음을 이용하여 AP : PB = %d : %d" % (m, n), "points": 3},
                        {"text": "(2) 내분점 공식에 바르게 대입", "points": 3}, {"text": "점 P의 좌표 %s" % ptp(*Pp), "points": 2},
                        {"text": "OP = %s" % sqp(op2), "points": 2}],
                topic="내분점과 넓이의 비", level="상")


def s16(r):
    while True:
        pts = [(r.randint(-5, 6), r.randint(-5, 6)) for _ in range(3)]
        sx, sy = sum(p[0] for p in pts), sum(p[1] for p in pts)
        if area2(*pts) and sx % 3 == 0 and sy % 3 == 0 and sx != 0 and sy != 0:
            break
    A, B, C = pts
    S = sum(p[0] ** 2 + p[1] ** 2 for p in pts)
    f = lambda x, y: sum(dist2(p, (x, y)) for p in pts)
    x1 = F(sx, 3); m1 = f(x1, 0)
    assert m1 == S - F(sx * sx, 3) and all(f(x1 + d, 0) > m1 for d in (F(1, 50), F(-1, 50)))
    G = (F(sx, 3), F(sy, 3)); m2 = f(*G)
    assert m2 == S - F(sx * sx, 3) - F(sy * sy, 3)
    assert all(f(G[0] + dx, G[1] + dy) > m2 for dx in (-F(1, 50), 0, F(1, 50)) for dy in (-F(1, 50), 0, F(1, 50)) if dx or dy)
    prompt = ("세 점 %s, %s, %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 점 P가 x축 위를 움직일 때, PA^2 + PB^2 + PC^2의 최솟값을 구하시오.\n"
              "(2) 점 P가 좌표평면 위를 움직일 때, PA^2 + PB^2 + PC^2의 최솟값과 그때의 점 P의 좌표를 구하시오.") % (P("A", *A), P("B", *B), P("C", *C))
    ex1 = "3x^2 %s %dx + %d" % ("-" if sx > 0 else "+", abs(2 * sx), S)
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) 최솟값 %s, P%s" % (plain(m1), plain(m2), ptp(*G)), h=70,
                model="(1) P(x, 0): PA^2 + PB^2 + PC^2 = %s = 3(x %s %s)^2 + %s → 최솟값 %s. "
                      "(2) P(x, y): 3(x %s %s)^2 + 3(y %s %s)^2 + %s → x = %s, y = %s (삼각형 ABC의 무게중심)일 때 최솟값 %s."
                      % (ex1, "-" if G[0] > 0 else "+", plain(abs(G[0])), plain(m1), plain(m1),
                         "-" if G[0] > 0 else "+", plain(abs(G[0])), "-" if G[1] > 0 else "+", plain(abs(G[1])), plain(m2), plain(G[0]), plain(G[1]), plain(m2)),
                keyPoints=["(1) " + ex1, "(1) 최솟값 " + plain(m1), "(2) 무게중심 " + ptp(*G), "(2) 최솟값 " + plain(m2)],
                rubric=[{"text": "(1) PA^2 + PB^2 + PC^2 = %s로 나타냄" % ex1, "points": 3},
                        {"text": "(1) 완전제곱식으로 고쳐 최솟값 %s" % plain(m1), "points": 4},
                        {"text": "(2) x, y에 대한 식을 각각 완전제곱식으로 정리", "points": 3},
                        {"text": "(2) P%s (무게중심)" % ptp(*G), "points": 2}, {"text": "(2) 최솟값 %s" % plain(m2), "points": 2}],
                topic="거리의 제곱의 합의 최솟값", level="최상")


if __name__ == "__main__":
    run(META, josa_all([q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]))
