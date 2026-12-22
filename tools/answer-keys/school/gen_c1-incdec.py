#!/usr/bin/env python3
"""미적1-05 「함수의 증가·감소와 극대·극소」(c1-incdec) ③ 응용·심화 — 학교 시험형 20회분 (2층 문제 검수팀 미적1팀, 2026-12-22).
범위: 증가·감소의 판정, 극대·극소, 실수 전체(또는 구간)에서 증가·감소할 조건, 극값과 미정계수, 도함수의 그래프·식 해석.
그래프의 개형·닫힌구간의 최대최소·방정식과 부등식·속도는 다음 단원(c1-diffapp)이므로 쓰지 않는다.
정답은 Fraction 으로 계산하고 extrema() 의 양옆 값 비교, sympy, 전수 조사로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1sub_lib import *

META = dict(unit="c1-incdec", tag="미적1-05", title="함수의 증가·감소와 극대·극소", grade="미적분1")


def small_cub(r, lim=40):
    while True:
        f, p, q, s = cub_pq(r)
        if all(abs(v) <= lim for x, k, v in extrema(f)):
            return f, p, q, s


def q1(r):
    while True:
        f, p, q, s = small_cub(r)
        if p * q != 0 and p + q != 0 and p * q != p + q:
            break
    word = "감소" if s > 0 else "증가"
    assert sign_on(der(f), p, q) == {-s} and sign_on(der(f), q, q + 5) == {s} and sign_on(der(f), p - 5, p) == {s}
    prod = r.random() < 0.5
    ans = p * q if prod else p + q
    ch, a = mc(r, ans, [p + q if prod else p * q, -ans, q - p, -(p + q), ans + 1, ans - 2])
    return dict(type="mc", prompt="함수 f(x) = %s %s하는 x의 값의 범위가 α ≤ x ≤ β일 때, %s의 값은?" % (jo(pstr(f), "가", "이"), word, "αβ" if prod else "α + β"), choices=ch, answer=a,
                why="f'(x) = %s이므로 %s ≤ x ≤ %s에서 %s한다. %s = %s." % (facs(der(f)[2], [p, q]), nn(p), nn(q), word, "αβ" if prod else "α + β", nn(ans)), topic="함수의 증가와 감소", level="하")


def q2(r):
    f, p, q, s = small_cub(r, 30)
    ex = extrema(f)
    M = [e for e in ex if e[1] == "극대"][0]; m = [e for e in ex if e[1] == "극소"][0]
    kind = r.choice(["극댓값", "극솟값", "합"])
    ans = int(M[2] if kind == "극댓값" else m[2] if kind == "극솟값" else M[2] + m[2])
    ch, a = mc(r, ans, [int(m[2]), int(M[2]), int(M[2] + m[2]), int(M[2] - m[2]), int(ev(f, 0)), int(ev(f, -M[0]))])
    ask = {"극댓값": "극댓값은?", "극솟값": "극솟값은?", "합": "극댓값과 극솟값의 합은?"}[kind]
    return dict(type="mc", prompt="함수 f(x) = %s의 %s" % (pstr(f), ask), choices=ch, answer=a,
                why="f'(x) = %s이므로 x = %s에서 극대, x = %s에서 극소이다. 극댓값 f(%s) = %s, 극솟값 f(%s) = %s." % (facs(der(f)[2], [p, q]), nn(M[0]), nn(m[0]), nn(M[0]), nn(M[2]), nn(m[0]), nn(m[2])),
                topic="극댓값과 극솟값", level="하")


def mono_dec(a, b):
    """−x^3 + ax^2 − bx 가 실수 전체에서 감소하는가"""
    return all(-3 * F(x, 20) ** 2 + 2 * a * F(x, 20) - b <= 0 for x in range(-400, 401))


def q3(r):
    b = r.choice([3, 12, 27, 5, 7, 10, 14, 20])
    ok = [a for a in range(-20, 21) if mono_dec(a, b)]
    k = isqrt(3 * b)
    assert ok == list(range(-k, k + 1))
    cnt = r.random() < 0.5
    ans = len(ok) if cnt else k
    ch, a = mc(r, ans, [k if cnt else len(ok), 2 * k, k + 1, k - 1, 2 * k + 2, 2 * k - 1, 3 * b], lo=0)
    return dict(type="mc", prompt="함수 f(x) = −x^3 + ax^2 − %s 실수 전체의 집합에서 감소하도록 하는 정수 a의 %s?" % (jo(pstr(P(0, b)), "가", "이"), "개수는" if cnt else "최댓값은"), choices=ch, answer=a,
                why="f'(x) = −3x^2 + 2ax − %d ≤ 0이 모든 실수 x에서 성립해야 하므로 판별식 [[D/4]] = a^2 − %d ≤ 0. 정수 a는 −%d, …, %d의 %d개이고 최댓값은 %d." % (b, 3 * b, k, k, len(ok), k),
                topic="실수 전체에서 감소할 조건", level="중하")


def q4(r):
    a0 = r.choice([1, 2]); k = r.randint(-9, 9); given_min = r.random() < 0.5
    f = P(k, -3 * a0 * a0, 0, 1)
    ex = extrema(f)
    M = [e[2] for e in ex if e[1] == "극대"][0]; m = [e[2] for e in ex if e[1] == "극소"][0]
    assert M == k + 2 * a0 ** 3 and m == k - 2 * a0 ** 3
    given, ans = (m, M) if given_min else (M, m)
    ch, a = mc(r, int(ans), [int(k), int(given + 2 * a0 ** 3 * (1 if given_min else -1)), int(-ans), int(given), int(ans + 2), int(2 * k - ans), int(ans - 4)])
    return dict(type="mc", prompt="함수 f(x) = %s + k의 %s이 %s일 때, f(x)의 %s은? (단, k는 상수이다.)" % (pstr(P(0, -3 * a0 * a0, 0, 1)), "극솟값" if given_min else "극댓값", nn(given), "극댓값" if given_min else "극솟값"),
                choices=ch, answer=a, why="f'(x) = %s이므로 x = %s에서 극대, x = %s에서 극소이다. f(%s) = %s = %s에서 k = %s이고, 구하는 값은 f(%s) = %s." % (
                    facs(3, [-a0, a0]), nn(-a0), nn(a0), nn(a0 if given_min else -a0), lc((ev(f, a0 if given_min else -a0) - k, ""), (1, "k")), nn(given), nn(k), nn(-a0 if given_min else a0), nn(ans)),
                topic="극값과 미정계수", level="중하")


def q5(r):
    while True:
        p, q = sorted(r.sample(range(-4, 5), 2))
        if (p + q) % 2 == 0 and p * q != 0 and p + q != 0:
            A, B = -3 * (p + q) // 2, 3 * p * q
            if A + B != A * B and A != B:
                break
    c0 = r.randint(-5, 5)
    f = P(c0, B, A, 1)
    assert [e[0] for e in extrema(f)] == [p, q]
    a_, b_ = sp.symbols("a b")
    sol = sp.solve([3 * p * p + 2 * a_ * p + b_, 3 * q * q + 2 * a_ * q + b_], [a_, b_])
    assert sol[a_] == A and sol[b_] == B
    ans = A + B
    ch, a = mc(r, ans, [A - B, B - A, -ans, A, B, p + q + p * q, ans + 3])
    tail = "" if c0 == 0 else " %s %d" % ("+" if c0 > 0 else "−", abs(c0))
    return dict(type="mc", prompt="함수 f(x) = x^3 + ax^2 + bx%s x = %s에서 극대, x = %s에서 극소일 때, a + b의 값은? (단, a, b는 상수이다.)" % (jo(tail, "가", "이") if tail else "가", nn(p), nn(q)),
                choices=ch, answer=a, why="f'(x) = 3x^2 + 2ax + b = 0의 두 근이 %s, %s이므로 근과 계수의 관계에서 −[[2a/3]] = %s, [[b/3]] = %s. a = %s, b = %s이므로 a + b = %s." % (
                    nn(p), nn(q), nn(p + q), nn(p * q), nn(A), nn(B), nn(ans)), topic="극값과 미정계수", level="중")


def q6(r):
    while True:
        s = r.choice([1, -1]); dbl = r.random() < 0.4
        if dbl:
            a, c = sorted(r.sample(range(-3, 4), 2))
            if c - a not in (2, 3):
                continue
            b = a
            rts = r.choice([[a, a, c], [a, c, c]])
        else:
            gap = r.choice([1, 2, 2]); a = r.randint(-3, 3 - 2 * gap); b, c = a + gap, a + 2 * gap
            rts = [a, b, c]
        d = sc(mul(P(-rts[0], 1), mul(P(-rts[1], 1), P(-rts[2], 1))), s)
        ex = extrema(integ(d))
        kinds = sorted({e[1] for e in ex})
        kind = r.choice(kinds)
        xs = [e[0] for e in ex if e[1] == kind]
        ans = int(sum(xs))
        break
    lo, hi = min(rts), max(rts)
    top = max(abs(float(ev(d, F(lo) + F(hi - lo) * F(i, 200)))) for i in range(201))      # 근 사이의 봉우리 높이로 맞춘다
    fn = lambda x: float(ev(d, F(x).limit_denominator(1000))) / top * 0.8
    xt = [(x, str(x), "l" if x < 0 else "r") for x in sorted(set(rts)) if x != 0]
    fig = graph_svg([(fn, "", lo)], (min(lo, 0) - 0.9, max(hi, 0) + 0.9), (-1.35, 1.35), xt=xt, W=200, Hh=118)
    # 그림 검산: 그려진 곡선의 부호가 식과 같은지
    for x in set(rts):
        assert abs(fn(x)) < 1e-9
    many = len(xs) > 1
    ch, a_ = mc(r, ans, [int(sum(set(rts))), a, c, b, -ans, int(sum(set(rts)) - ans), ans + 1, ans - 1])
    roots_txt = ", ".join(nn(x) for x in sorted(set(rts)))
    return dict(type="mc", prompt="삼차함수 y = f'(x)의 그래프가 그림과 같다. 사차함수 f(x)가 %s가 되는 %sx의 값%s은? (단, y = f'(x)의 그래프가 x축과 만나는 점의 x좌표는 %s뿐이다.)" % (kind, "모든 " if many else "", "의 합" if many else "", roots_txt),
                figure=fig, choices=ch, answer=a_, why="f'(x)의 부호가 %s으로 바뀌는 x에서 %s이다. 그래프에서 그런 x는 %s이므로 %s%s. (x축에 접하는 곳에서는 부호가 바뀌지 않아 극값이 아니다.)" % (
                    "양에서 음" if kind == "극대" else "음에서 양", kind, ", ".join(nn(x) for x in xs), "합은 " if many else "x = ", nn(ans)), topic="도함수의 그래프와 극값", level="중")


def q7(r):
    while True:
        lo = r.choice([1, 2]); hi = lo + r.choice([1, 2]); b = r.randint(-12, 6)
        cands = [F(-(3 * x * x + b), 2 * x) for x in (lo, hi)]
        ans = min(cands)
        if ans.denominator <= 2 and abs(ans) <= 12 and ans != 0:
            break
    dec = lambda a: all(3 * x * x + 2 * a * x + b <= 0 for x in [F(lo) + F(hi - lo) * F(i, 200) for i in range(201)])
    assert dec(ans) and dec(ans - 1) and not dec(ans + F(1, 50))
    ch, a = mc(r, ans, [max(cands), -ans, ans + F(1, 2), ans - F(1, 2), ans + 1, ans - 1, F(-b, 3)])
    bt = "" if b == 0 else " %s %s" % ("+" if b > 0 else "−", pstr(P(0, abs(b))))
    return dict(type="mc", prompt="함수 f(x) = x^3 + ax^2%s 닫힌구간 [%d, %d]에서 감소하도록 하는 실수 a의 최댓값은?" % (jo(bt, "가", "이") if bt else "이", lo, hi), choices=ch, answer=a,
                why="f'(x) = 3x^2 + 2ax %s ≤ 0이 %d ≤ x ≤ %d에서 성립해야 한다. y = f'(x)의 그래프는 아래로 볼록하므로 f'(%d) = %s ≤ 0, f'(%d) = %s ≤ 0이면 된다. a ≤ %s, a ≤ %s에서 최댓값은 %s." % (
                    ("+ %d" % b if b > 0 else "− %d" % -b) if b else "", lo, hi, lo, lc((3 * lo * lo + b, ""), (2 * lo, "a")), hi, lc((3 * hi * hi + b, ""), (2 * hi, "a")), nn(cands[0]), nn(cands[1]), nn(ans)),
                topic="구간에서 감소할 조건", level="중상")


def quartic(r, lim=60):
    """f(x) = 3x^4 − 4(p + q)x^3 + 6pqx^2 + c, f'(x) = 12x(x − p)(x − q)"""
    while True:
        p, q = sorted(r.sample([-3, -2, -1, 1, 2, 3], 2)); c = r.randint(-5, 6)
        f = P(c, 0, 6 * p * q, -4 * (p + q), 3)
        ex = extrema(f)
        if len(ex) == 3 and all(abs(e[2]) <= lim for e in ex):
            assert der(f) == sc(mul(P(0, 1), mul(P(-p, 1), P(-q, 1))), 12)
            return f, p, q, ex


def q8(r):
    f, p, q, ex = quartic(r)
    M = [e for e in ex if e[1] == "극대"]; ms = [e for e in ex if e[1] == "극소"]
    assert len(M) == 1 and len(ms) == 2
    kind = r.choice(["극댓값", "극솟값의 합", "모든 극값의 합"])
    ans = int(M[0][2] if kind == "극댓값" else sum(e[2] for e in ms) if kind != "모든 극값의 합" else sum(e[2] for e in ex))
    ch, a = mc(r, ans, [int(M[0][2]), int(ms[0][2]), int(ms[1][2]), int(sum(e[2] for e in ms)), int(sum(e[2] for e in ex)), int(f[0]), -ans, ans + 3])
    return dict(type="mc", prompt="함수 f(x) = %s의 %s은?" % (pstr(f), kind), choices=ch, answer=a,
                why="f'(x) = %s이므로 x = %s에서 극소, x = %s에서 극대, x = %s에서 극소이다. f(%s) = %s, f(%s) = %s, f(%s) = %s이므로 구하는 값은 %s." % (
                    facs(12, [0, p, q]), nn(ex[0][0]), nn(ex[1][0]), nn(ex[2][0]), nn(ex[0][0]), nn(ex[0][2]), nn(ex[1][0]), nn(ex[1][2]), nn(ex[2][0]), nn(ex[2][2]), nn(ans)),
                topic="사차함수의 극값", level="중")


def q9(r):
    b = r.choice([2, 4, 5, 6, 7, 9, 10, 11, 13, 15, 17, 20, 22, 25])
    has = lambda a: 4 * a * a - 12 * b > 0
    ans = min(a for a in range(1, 30) if has(a))
    assert ans == isqrt(3 * b) + 1 and not has(ans - 1)
    f = P(0, b, ans, 1)
    assert len(sp.real_roots(sp.diff(sx(f), SX))) == 2 and len(set(sp.real_roots(sp.diff(sx(f), SX)))) == 2
    ch, a = mc(r, ans, [ans - 1, ans + 1, ans - 2, ans + 2, 3 * b, b], lo=0)
    return dict(type="mc", prompt="함수 f(x) = x^3 + ax^2 + %s 극값을 갖도록 하는 자연수 a의 최솟값은?" % jo(pstr(P(0, b)), "가", "이"), choices=ch, answer=a,
                why="f'(x) = 3x^2 + 2ax + %d = 0이 서로 다른 두 실근을 가져야 하므로 [[D/4]] = a^2 − %d > 0. a^2 > %d인 자연수 a의 최솟값은 %d." % (b, 3 * b, 3 * b, ans),
                topic="극값을 가질 조건", level="중")


def q10(r):
    while True:
        a, b, c = sorted(r.sample(range(-3, 5), 3))
        s = r.choice([1, -1])
        rts = r.choice([[a, b, b, c], [a, a, b, c], [a, b, c, c], [a, b, b], [a, a, c]])
        d = [F(s)]
        for x in rts:
            d = mul(d, P(-x, 1))
        ex = extrema(integ(d))
        if not ex:
            continue
        uniq = sorted(set(rts))
        # ㄱ: 어떤 근에서 극대/극소
        x0 = r.choice(uniq); k0 = r.choice(["극대", "극소"])
        t1 = any(e[0] == x0 and e[1] == k0 for e in ex)
        # ㄴ: 구간에서 증가/감소
        u = r.choice(uniq); v = r.choice([x for x in uniq + [max(uniq) + 2] if x > u])
        w = r.choice(["증가", "감소"])
        t2 = sign_on(d, u, v) == ({1} if w == "증가" else {-1})
        # ㄷ: 극값을 갖는 x 의 개수
        n = r.choice([len(ex), len(ex), len(uniq), len(ex) + 1])
        t3 = n == len(ex)
        key = ", ".join(nm for nm, t in zip("ㄱㄴㄷ", (t1, t2, t3)) if t)
        if key:
            break
    # 독립 검산: f 의 실제 값으로 증가·감소 확인
    f = integ(d)
    xs = [F(u) + F(v - u) * F(i, 60) for i in range(61)]
    inc = all(ev(f, xs[i]) < ev(f, xs[i + 1]) for i in range(60)); dec = all(ev(f, xs[i]) > ev(f, xs[i + 1]) for i in range(60))
    assert t2 == (inc if w == "증가" else dec)
    ch, ans = bogi_opts(r, key)
    lines = ["ㄱ. f(x)는 x = %s에서 %s이다." % (nn(x0), k0), "ㄴ. f(x)는 열린구간 (%s, %s)에서 %s한다." % (nn(u), nn(v), w), "ㄷ. f(x)가 극값을 갖는 x의 값은 %d개이다." % n]
    exs = ", ".join("x = %s에서 %s" % (nn(e[0]), e[1]) for e in ex)
    return dict(type="mc", prompt="함수 f(x)의 도함수가 f'(x) = %s일 때, <보기>에서 옳은 것만을 있는 대로 고른 것은?" % facs(s, rts), box={"title": "보기", "lines": lines}, choices=ch, answer=ans,
                why="f'(x)의 부호가 바뀌는 곳만 극값이다: %s (제곱인 인수의 근에서는 부호가 바뀌지 않는다). ㄱ %s, ㄴ %s, ㄷ %s." % (exs, "참" if t1 else "거짓", "참" if t2 else "거짓", "참" if t3 else "거짓"),
                topic="도함수의 부호와 증가·감소·극값", level="중상")


def q11(r):
    while True:
        a0 = r.choice([1, 2, 3]); b0 = r.randint(-9, 9)
        if b0 != 0 and a0 + b0 != 0:
            break
    f = P(b0, -3 * a0 * a0, 0, 1)
    ex = extrema(f)
    M = [e[2] for e in ex if e[1] == "극대"][0]; m = [e[2] for e in ex if e[1] == "극소"][0]
    found = [(a, b) for a in range(1, 8) for b in range(-80, 81) if b + 2 * a ** 3 == M and b - 2 * a ** 3 == m]
    assert found == [(a0, b0)]
    ans = a0 + b0
    ch, a = mc(r, ans, [a0 - b0, b0, a0 * b0, -ans, b0 - a0, ans + 2, int((M + m) // 2 + (M - m) // 4)])
    return dict(type="mc", prompt="함수 f(x) = x^3 − 3a^2x + b의 극댓값이 %s, 극솟값이 %s일 때, a + b의 값은? (단, a > 0이고 a, b는 상수이다.)" % (nn(M), nn(m)), choices=ch, answer=a,
                why="f'(x) = 3(x + a)(x − a)이므로 극댓값 f(−a) = 2a^3 + b = %s, 극솟값 f(a) = −2a^3 + b = %s. 두 식에서 b = %s, a^3 = %d이므로 a = %d. a + b = %s." % (nn(M), nn(m), nn(b0), a0 ** 3, a0, nn(ans)),
                topic="극값과 미정계수", level="중상")


def has_max(a, b):
    """3x^4 + 4ax^3 + 6bx^2 이 극댓값을 갖는가: f'(x) = 12x(x^2 + ax + b) 의 부호가 양→음으로 바뀌는 곳이 있는지 촘촘히 조사"""
    prev = None
    for i in range(-1500, 1501):
        x = F(i, 50)
        v = x * (x * x + a * x + b)
        sg = (v > 0) - (v < 0)
        if sg == 0:
            continue
        if prev == 1 and sg == -1:
            return True
        prev = sg
    return False


def q12(r):
    b = r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9]); c = r.randint(-4, 5)
    ok = [a for a in range(-12, 13) if not has_max(a, b)]
    k = isqrt(4 * b)
    assert ok == list(range(-k, k + 1)), (b, ok)
    ans = len(ok)
    ch, a = mc(r, ans, [k, 2 * k, 2 * k - 1, 2 * k + 2, 2 * k + 3, k + 1, 4 * b], lo=0)
    ct = "" if c == 0 else " %s %d" % ("+" if c > 0 else "−", abs(c))
    body = "3x^4 + 4ax^3 + %s%s" % (pstr(P(0, 0, 6 * b)), ct)
    return dict(type="mc", prompt="함수 f(x) = %s 극댓값을 갖지 않도록 하는 정수 a의 개수는?" % jo(body, "가", "이"), choices=ch, answer=a,
                why="f'(x) = 12x(x^2 + ax + %d). x^2 + ax + %d = 0이 서로 다른 두 실근을 가지면 그 근은 0이 아니므로 f'(x) = 0의 실근이 3개가 되어 극댓값이 생긴다. 따라서 D = a^2 − %d ≤ 0이어야 하고, 이때 f(x)는 x = 0에서만 극소이다. 정수 a는 −%d, …, %d의 %d개." % (b, b, 4 * b, k, k, ans),
                topic="사차함수가 극댓값을 갖지 않을 조건", level="상")


def s13(r):
    while True:
        p, q = sorted(r.sample(range(-3, 5), 2))
        M = r.randint(-6, 12)
        if (p + q) % 2 == 0:
            break
    f0 = P(0, 3 * p * q, F(-3 * (p + q), 2), 1)
    c = M - ev(f0, p)
    f = add(f0, P(c))
    ex = extrema(f)
    assert [(e[0], e[1]) for e in ex] == [(p, "극대"), (q, "극소")] and ex[0][2] == M
    ans = ex[1][2]
    assert ans == M - F((q - p) ** 3, 2)
    return dict(type="short", prompt="함수 f(x) = x^3 + ax^2 + bx + c가 x = %s에서 극댓값 %s 갖고, x = %s에서 극솟값을 가질 때, 극솟값을 구하시오. (단, a, b, c는 상수이다.)" % (nn(p), jo(nn(M), "를", "을"), nn(q)),
                answer=plain(ans), accept=acc(ans),
                why="f'(x) = 3(%s)(%s)에서 a = %s, b = %s. f(%s) = %s에서 c = %s. 극솟값은 f(%s) = %s." % (lin("x", p), lin("x", q), nn(f[2]), nn(f[1]), nn(p), nn(M), nn(c), nn(q), nn(ans)),
                topic="극값과 미정계수", level="중")


def s14(r):
    f, p, q, ex = quartic(r, 40)
    d = der(f)
    sg = ["−", "+", "−", "+"]
    xs = [e[0] for e in ex]
    prompt = "함수 f(x) = %s의 증가와 감소를 조사하여 극값을 모두 구하시오. (풀이 과정을 쓰시오.)" % pstr(f)
    model = ("f'(x) = %s = %s이므로 f'(x) = 0에서 x = %s, %s, %s.\nf'(x)의 부호는 x < %s에서 −, %s < x < %s에서 +, %s < x < %s에서 −, x > %s에서 +이다.\n"
             "따라서 x = %s에서 극솟값 %s, x = %s에서 극댓값 %s, x = %s에서 극솟값 %s 갖는다."
             % (pstr(d), facs(12, [0, p, q]), nn(xs[0]), nn(xs[1]), nn(xs[2]), nn(xs[0]), nn(xs[0]), nn(xs[1]), nn(xs[1]), nn(xs[2]), nn(xs[2]),
                nn(xs[0]), nn(ex[0][2]), nn(xs[1]), nn(ex[1][2]), nn(xs[2]), jo(nn(ex[2][2]), "를", "을")))
    assert sign_on(d, xs[0] - 3, xs[0]) == {-1} and sign_on(d, xs[0], xs[1]) == {1} and sign_on(d, xs[1], xs[2]) == {-1} and sign_on(d, xs[2], xs[2] + 3) == {1}
    return dict(type="essay", prompt=prompt, answer="극솟값 %s (x = %s), 극댓값 %s (x = %s), 극솟값 %s (x = %s)" % (plain(ex[0][2]), plain(xs[0]), plain(ex[1][2]), plain(xs[1]), plain(ex[2][2]), plain(xs[2])),
                model=model, h=48, keyPoints=["f'(x) = %s" % facs(12, [0, p, q]), "부호 변화 조사", "극댓값 %s" % nn(ex[1][2]), "극솟값 %s, %s" % (nn(ex[0][2]), nn(ex[2][2]))],
                rubric=[{"text": "f'(x) = %s, f'(x) = 0인 x = %s, %s, %s" % (facs(12, [0, p, q]), nn(xs[0]), nn(xs[1]), nn(xs[2])), "points": 2},
                        {"text": "f'(x)의 부호(증가·감소)를 조사", "points": 2},
                        {"text": "x = %s에서 극댓값 %s" % (nn(xs[1]), nn(ex[1][2])), "points": 2},
                        {"text": "x = %s에서 극솟값 %s, x = %s에서 극솟값 %s" % (nn(xs[0]), nn(ex[0][2]), nn(xs[2]), nn(ex[2][2])), "points": 2}],
                topic="사차함수의 증가·감소와 극값", level="중상")


def s15(r):
    while True:
        s0, t0 = sorted(r.sample(range(-4, 6), 2))
        if (s0 + t0 != 0 or s0 * t0 != 0) and t0 - s0 <= 5:
            break
    k1, k0 = s0 + t0, -3 * s0 * t0                     # f(x) = x^3 + ax^2 + (k1·a + k0)x
    inc = lambda a: all(3 * F(x, 20) ** 2 + 2 * a * F(x, 20) + k1 * a + k0 >= 0 for x in range(-900, 901))
    ok = [a for a in range(-30, 31) if inc(a)]
    assert ok == list(range(3 * s0, 3 * t0 + 1)) and not inc(3 * t0 + F(1, 10)) and not inc(3 * s0 - F(1, 10))
    cnt = len(ok)
    coef = lc((k1, "a"), (k0, ""))
    quad = pstr(mul(P(-3 * s0, 1), P(-3 * t0, 1)), "a")
    if k0 == 0:
        term = (" + " if k1 > 0 else " − ") + lc((abs(k1), "ax"))
    elif k1 == 0:
        term = (" + " if k0 > 0 else " − ") + lc((abs(k0), "x"))
    elif k1 > 0:
        term = " + (%s)x" % coef
    else:
        term = " − (%s)x" % lc((-k1, "a"), (-k0, ""))
    prompt = ("함수 f(x) = x^3 + ax^2%s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) f(x)가 실수 전체의 집합에서 증가하기 위한 조건을 f'(x)에 대한 부등식으로 나타내시오.\n"
              "(2) f(x)가 실수 전체의 집합에서 증가하도록 하는 실수 a의 값의 범위를 구하고, 이를 만족시키는 정수 a의 개수를 구하시오." % term)
    plus = (" + " + coef) if not coef.startswith("−") else (" − " + coef[1:])
    model = ("(1) f'(x) = 3x^2 + 2ax%s이고, 모든 실수 x에 대하여 f'(x) ≥ 0이어야 한다.\n"
             "(2) 이차방정식 f'(x) = 0의 판별식을 D라 하면 [[D/4]] = a^2 − 3 × (%s) = %s ≤ 0.\n(%s)(%s) ≤ 0에서 %s ≤ a ≤ %s. 정수 a는 %d개이다."
             % (plus, coef, quad, lin("a", 3 * s0), lin("a", 3 * t0), nn(3 * s0), nn(3 * t0), cnt))
    return dict(type="essay", prompt=prompt, answer="(1) 모든 실수 x에서 f'(x) ≥ 0 (2) %s ≤ a ≤ %s, %d개" % (plain(3 * s0), plain(3 * t0), cnt), model=model, h=54,
                keyPoints=["f'(x) ≥ 0", "[[D/4]] = %s ≤ 0" % quad, "%s ≤ a ≤ %s" % (nn(3 * s0), nn(3 * t0)), "%d개" % cnt],
                rubric=[{"text": "(1) f'(x) = 3x^2 + 2ax%s" % plus, "points": 2}, {"text": "(1) 모든 실수 x에서 f'(x) ≥ 0", "points": 2},
                        {"text": "(2) 판별식 [[D/4]] = %s ≤ 0" % quad, "points": 3}, {"text": "(2) %s ≤ a ≤ %s" % (nn(3 * s0), nn(3 * t0)), "points": 2},
                        {"text": "(2) 정수 a의 개수 %d" % cnt, "points": 1}],
                topic="실수 전체에서 증가할 조건", level="상")


def s16(r):
    while True:
        p = r.randint(-4, 2); q = p + r.choice([2, 4])
        A, B = F(-3 * (p + q), 2), 3 * p * q
        f0 = P(0, B, A, 1)
        S = r.choice([0, 0, 2, -2, 4, -4, 6, 8, -6, 10])
        c = (S - (ev(f0, p) + ev(f0, q))) / 2
        if c.denominator == 1 and c != 0 and B != 0 and A != 0:
            break
    f = add(f0, P(c))
    ex = extrema(f)
    assert [(e[0], e[1]) for e in ex] == [(p, "극대"), (q, "극소")] and ex[0][2] + ex[1][2] == S
    M = ex[0][2]
    assert M == F(S, 2) + F((q - p) ** 3, 4)
    a_, b_ = sp.symbols("a b")
    sol = sp.solve([3 * p * p + 2 * a_ * p + b_, 3 * q * q + 2 * a_ * q + b_], [a_, b_])
    assert sol[a_] == int(A) and sol[b_] == B
    prompt = ("함수 f(x) = x^3 + ax^2 + bx + c가 다음 조건을 만족시킨다. 물음에 답하시오. (풀이 과정을 쓰시오.)\n(가) f(x)는 x = %s에서 극대, x = %s에서 극소이다.\n(나) f(x)의 극댓값과 극솟값의 합은 %s이다.\n"
              "(1) 상수 a, b의 값을 구하시오.\n(2) 상수 c의 값과 f(x)의 극댓값을 구하시오." % (nn(p), nn(q), nn(S)))
    model = ("(1) f'(x) = 3x^2 + 2ax + b이고 f'(%s) = 0, f'(%s) = 0이므로 f'(x) = 3(%s)(%s) = %s. 따라서 a = %s, b = %s.\n"
             "(2) f(%s) = %s, f(%s) = %s이고 두 값의 합이 %s이므로 %s = %s, c = %s.\n극댓값은 f(%s) = %s."
             % (nn(p), nn(q), lin("x", p), lin("x", q), pstr(der(f0)), nn(A), nn(B), nn(p), lc((ev(f0, p), ""), (1, "c")), nn(q), lc((ev(f0, q), ""), (1, "c")),
                nn(S), lc((ev(f0, p) + ev(f0, q), ""), (2, "c")), nn(S), nn(c), nn(p), nn(M)))
    return dict(type="essay", prompt=prompt, answer="(1) a = %s, b = %s (2) c = %s, 극댓값 %s" % (plain(A), plain(B), plain(c), plain(M)), model=model, h=58,
                keyPoints=["f'(%s) = f'(%s) = 0" % (nn(p), nn(q)), "a = %s, b = %s" % (nn(A), nn(B)), "c = %s" % nn(c), "극댓값 %s" % nn(M)],
                rubric=[{"text": "(1) f'(%s) = 0, f'(%s) = 0 (또는 f'(x) = 3(%s)(%s))" % (nn(p), nn(q), lin("x", p), lin("x", q)), "points": 3},
                        {"text": "(1) a = %s, b = %s" % (nn(A), nn(B)), "points": 3},
                        {"text": "(2) f(%s) = %s, f(%s) = %s" % (nn(p), lc((ev(f0, p), ""), (1, "c")), nn(q), lc((ev(f0, q), ""), (1, "c"))), "points": 3},
                        {"text": "(2) 합이 %s임을 이용하여 c = %s" % (nn(S), nn(c)), "points": 3}, {"text": "(2) 극댓값 %s" % nn(M), "points": 2}],
                topic="극값의 조건으로 삼차함수 정하기", level="상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
