#!/usr/bin/env python3
"""대수-03 「삼각함수」(s-trig) ④ 도전·킬러 20회분 — 2층 킬러 출제 K1팀 (2026-12-18).
범위: 일반각·호도법, 부채꼴, 삼각함수의 정의(동경·단위원), 부호, 삼각함수 사이의 관계. 그래프는 넣지 않는다.
1~4번 5지선다, 5~10번 단답형(0~999 자연수). 모든 정답은 코드로 계산·전수 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_chal, fs, plain, F
import math

META = dict(unit="s-trig", tag="대수-03", title="삼각함수", grade="대수")
TRI = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29)]
# ---- K1팀 ④ 도전 공용 조각 (각 생성기에 복사해 둔다 — 공용 모듈을 새로 만들지 않기 위해) ----
_SLOT = [0, 0, 0, 0, 0]


def mcx(r, ans, cands):
    """ans·cands = (값, 보기 글) 쌍. 값 순서로 보기 5개를 늘어놓고, 정답 자리(①~⑤)는 지금까지 덜 쓰인 자리부터."""
    v0 = float(ans[0])
    seen = {ans[1]}
    lows, highs = [], []
    for v, s in cands:
        if s in seen or abs(float(v) - v0) < 1e-9 or any(abs(float(v) - float(w)) < 1e-9 for w, _ in lows + highs):
            continue
        seen.add(s)
        (lows if float(v) < v0 else highs).append((v, s))
    lows.sort(key=lambda x: -float(x[0])); highs.sort(key=lambda x: float(x[0]))
    feas = [t for t in range(5) if len(lows) >= t and len(highs) >= 4 - t]
    assert feas, ("보기 후보 부족", ans, cands)
    m = min(_SLOT[t] for t in feas)
    t = r.choice([t for t in feas if _SLOT[t] == m])
    _SLOT[t] += 1
    pick = r.sample(lows[:t + 1], t) + r.sample(highs[:5 - t], 4 - t)
    opts = sorted(pick + [ans], key=lambda x: float(x[0]))
    return [s for _, s in opts], str(opts.index(ans) + 1)


def jo(n, a, b):
    return a if str(n)[-1] in "013678" else b


def sqf(m):
    """√m = c√s (s 제곱 인수 없음)"""
    c, s = 1, m
    d = 2
    while d * d <= s:
        while s % (d * d) == 0:
            s //= d * d; c *= d
        d += 1
    return c, s


def rad(coef, m):
    """coef·√m 을 글로 (coef: Fraction, m: 자연수) → (값, 글)"""
    c, s = sqf(m)
    coef = F(coef) * c
    val = float(coef) * math.sqrt(s)
    if s == 1:
        return val, ("−" if coef < 0 else "") + fs(abs(coef))
    a = abs(coef); sg = "−" if coef < 0 else ""
    if a.denominator == 1:
        return val, sg + ("" if a == 1 else str(a.numerator)) + "√{%d}" % s
    return val, sg + "[[%s√{%d}/%d]]" % ("" if a.numerator == 1 else a.numerator, s, a.denominator)


def pi_str(fr):
    """fr·π 를 글로"""
    fr = F(fr)
    if fr == 1:
        return "π"
    if fr.denominator == 1:
        return "%dπ" % fr.numerator
    return "[[%sπ/%d]]" % ("" if fr.numerator == 1 else fr.numerator, fr.denominator)


def sfr(v):
    v = F(v)
    return ("−" + fs(-v)) if v < 0 else fs(v)


# 1. 둘레가 일정한 부채꼴의 넓이 최대 (중심각 범위 제한)
def q1(r):
    while True:
        L = r.choice([6, 8, 10, 12, 14, 16, 18, 20, 24])
        al, be = sorted(r.sample([F(1, 2), F(1), F(3, 2), F(5, 2), F(3), F(4), F(5)], 2))
        Sf = lambda t: F(L * L) * t / (2 * (2 + t) ** 2)
        if al <= 2 <= be:
            ans = F(L * L, 16); tt = F(2)
        elif be < 2:
            ans = Sf(be); tt = be
        else:
            ans = Sf(al); tt = al
        if ans.denominator <= 50:
            break
    cands = [(Sf(t), fs(Sf(t))) for t in (F(1, 2), F(1), F(3, 2), F(2), F(5, 2), F(3), F(4), F(5), al, be)] + [(ans + d, fs(ans + d)) for d in (-2, -1, 1, 2, F(1, 2), F(-1, 2))]
    cands = [(v, s) for v, s in cands if v > 0]
    ch, a = mcx(r, (ans, fs(ans)), cands)
    pr = "둘레의 길이가 %d인 부채꼴의 중심각의 크기를 θ(라디안)라 하자. %s ≤ θ ≤ %s일 때, 이 부채꼴의 넓이의 최댓값은?" % (L, fs(al), fs(be))
    return dict(type="mc", prompt=pr, choices=ch, answer=a, topic="부채꼴의 넓이",
                why="반지름 r이면 호 = rθ, 2r + rθ = %d → r = [[%d/2 + θ]], 넓이 [[1/2]]r^2θ = [[%dθ/2(2 + θ)^2]] → θ < 2에서 증가, θ > 2에서 감소 → θ = %s에서 최대 %s" % (L, L, L * L, fs(tt), fs(ans)))


# 2. 둘레·넓이가 주어진 부채꼴의 중심각
RR = [(2, 5), (3, 7), (2, 6), (3, 8), (4, 9), (4, 10), (5, 11), (5, 12), (5, 14), (6, 13), (6, 15), (3, 9), (4, 11), (7, 15)]


def q2(r):
    r1, r2 = r.choice(RR)
    assert 2 < F(r2, r1) < math.pi
    L, S = 2 * (r1 + r2), r1 * r2
    t1, t2 = F(2 * r2, r1), F(2 * r1, r2)   # 반지름 r1 → 중심각 t1(>2), r2 → t2(<1)
    long_ = r.random() < 0.5
    ans = t1 if long_ else t2
    assert t1 > 1 > t2 and t1 < 2 * math.pi
    pr = "둘레의 길이가 %d이고 넓이가 %d인 부채꼴이 있다. 이 부채꼴의 호의 길이가 반지름의 길이보다 %s 때, 중심각의 크기(라디안)는?" % (L, S, "길" if long_ else "짧을")
    pr = pr.replace("보다 길 때", "보다 길 때")
    cands = [(t, fs(t)) for t in {t1, t2, F(2 * S, r1 * r1), F(2 * S, r2 * r2), F(L, r1), F(L, r2), F(r2, r1), F(r1, r2), t1 + 1, t2 + F(1, 2), F(1, 2) * t2, 2 * t1} if t > 0]
    ch, a = mcx(r, (ans, fs(ans)), cands)
    return dict(type="mc", prompt=pr, choices=ch, answer=a, topic="부채꼴의 호·넓이",
                why="반지름 r, 호 l: 2r + l = %d, [[1/2]]rl = %d → r = %d(l = %d) 또는 r = %d(l = %d) → 조건에 맞는 것: θ = [[l/r]] = %s" % (L, S, r1, 2 * r2, r2, 2 * r1, fs(ans)))


# 3. sinθ + cosθ = k 와 tanθ − 1/tanθ
KS = [F(1, 2), F(1, 3), F(-1, 2), F(-1, 3), F(1, 4), F(-1, 4), F(2, 3), F(-2, 3), F(1, 5), F(3, 5), F(-1, 5)]


def q3(r):
    k = r.choice(KS); quad = r.choice([2, 4])
    p, q = k.numerator, k.denominator
    sg = 1 if quad == 2 else -1          # sinθ − cosθ 의 부호
    m = 2 * q * q - p * p
    ask = r.choice(["tm", "sm"])
    if ask == "tm":   # tanθ − 1/tanθ = (s−c)(s+c)/(sc) = ±2p√m/(p²−q²)
        coef = F(sg * 2 * p, p * p - q * q)
        expr = "tanθ − [[1/tanθ]]"
        wr = [rad(-coef, m), rad(coef / 2, m), rad(-coef / 2, m), rad(coef * 2, m), rad(-coef * 2, m), rad(coef, m + 1 if sqf(m + 1)[1] > 1 else m + 2)]
    else:            # sinθ − cosθ = ±√(2 − k²) = ±√m / q
        coef = F(sg, q)
        expr = "sinθ − cosθ"
        wr = [rad(-coef, m), rad(coef, m + q * q * 0 + 2 * p * p) if sqf(m + 2 * p * p)[1] > 1 else rad(coef * 2, m), rad(coef / 2, m), rad(-coef / 2, m), rad(coef * 2, m), rad(-coef * 2, m)]
    ans = rad(coef, m)
    rng = "[[π/2]] < θ < π" if quad == 2 else "[[3π/2]] < θ < 2π"
    ch, a = mcx(r, ans, wr)
    pr = "%s인 θ에 대하여 sinθ + cosθ = %s일 때, %s의 값은?" % (rng, sfr(k), expr)
    return dict(type="mc", prompt=pr, choices=ch, answer=a, topic="삼각함수 사이의 관계",
                why="양변 제곱 → sinθcosθ = %s, (sinθ − cosθ)^2 = %s, 제%s사분면이라 sinθ − cosθ %s 0 → %s" % (sfr(F(p * p - q * q, 2 * q * q)), sfr(F(m, q * q)), "2" if quad == 2 else "4", ">" if sg > 0 else "<", ans[1]))


# 4. 제곱근 조건으로 사분면 → 값
CONDS = [("√{sinθ}√{cosθ} = −√{sinθcosθ}", 3), ("[[√{sinθ}/√{cosθ}]] = −√{[[sinθ/cosθ]]}", 2),
         ("[[√{cosθ}/√{sinθ}]] = −√{[[cosθ/sinθ]]}", 4), ("√{tanθ}√{cosθ} = −√{tanθcosθ}", 2), ("√{tanθ}√{sinθ} = −√{tanθsinθ}", 4)]


def q4(r):
    cond, quad = r.choice(CONDS)
    a, b, h = r.choice(TRI[:4])
    if r.random() < 0.5:
        a, b = b, a
    ss = {1: (1, 1), 2: (1, -1), 3: (-1, -1), 4: (-1, 1)}[quad]
    s, c = F(ss[0] * a, h), F(ss[1] * b, h)
    ask = r.choice(["s+c", "s-c", "t+1/c"])
    if ask == "s+c":
        ans = s + c; ex = "sinθ + cosθ"
    elif ask == "s-c":
        ans = s - c; ex = "sinθ − cosθ"
    else:
        ans = s / c + 1 / c; ex = "tanθ + [[1/cosθ]]"
    alts = set()
    for x in (1, -1):
        for y in (1, -1):
            for (u, w) in ((F(a, h), F(b, h)), (F(b, h), F(a, h))):
                S_, C_ = x * u, y * w
                alts.add(S_ + C_ if ask == "s+c" else S_ - C_ if ask == "s-c" else S_ / C_ + 1 / C_)
    cands = [(v, sfr(v)) for v in alts if v != ans] + [(ans + d, sfr(ans + d)) for d in (F(1, h), F(-1, h), F(2, h), F(-2, h))]
    ch, aa = mcx(r, (ans, sfr(ans)), cands)
    pr = "sinθcosθ ≠ 0인 θ에 대하여 %s이고 tan^2θ = %s일 때, %s의 값은?" % (cond, fs(F(a * a, b * b)), ex)
    return dict(type="mc", prompt=pr, choices=ch, answer=aa, topic="삼각함수의 부호·관계",
                why="√{x}√{y} = −√{xy} 는 x < 0, y < 0, [[√{x}/√{y}]] = −√{[[x/y]]} 는 x ≥ 0, y < 0 일 때 → θ는 제%d사분면 → sinθ = %s, cosθ = %s → %s" % (quad, sfr(s), sfr(c), sfr(ans)))


# 5. θ = nπ/k 의 부호 조건을 만족시키는 n 의 개수
SIGNC = [("sinθcosθ < 0", lambda s, c: s * c < 0), ("sinθtanθ > 0", lambda s, c: c != 0 and s != 0 and s * s / c > 0),
         ("cosθtanθ < 0", lambda s, c: c != 0 and s < 0), ("sinθ > 0이고 tanθ < 0", lambda s, c: c != 0 and s > 0 and s / c < 0),
         ("cosθ < 0이고 tanθ > 0", lambda s, c: c < 0 and s / c > 0)]


def sc_sign(n, k):
    """θ = nπ/k 에서 (sin 부호, cos 부호)  (0 은 0)"""
    j = n % (2 * k)
    s = 0 if j in (0, k) else (1 if j < k else -1)
    c2 = (2 * j) % (4 * k)  # 2j 를 2k(=π) 단위로
    c = 0 if 2 * j in (k, 3 * k) else (1 if (2 * j < k or 2 * j > 3 * k) else -1)
    return s, c


def q5(r):
    k = r.choice([3, 4, 6, 6, 12]); N = r.randint(30, 100)
    nm, f = r.choice(SIGNC)
    cnt = 0
    for n in range(1, N + 1):
        s, c = sc_sign(n, k)
        cnt += bool(f(s, c)) if c != 0 or "tan" not in nm else False
    pr = "자연수 n에 대하여 θ = [[nπ/%d]]일 때, %s를 만족시키는 %d 이하의 자연수 n의 개수를 구하시오." % (k, nm, N)
    pr = pr.replace("< 0를", "< 0을").replace("> 0를", "> 0을")
    return dict(type="short", prompt=pr, answer=str(cnt), topic="사분면별 삼각함수의 부호",
                why="θ의 동경은 n이 %d씩 늘 때마다 한 바퀴. 한 바퀴(n = 1 ~ %d)에서 조건을 만족시키는 동경의 사분면을 세고(축 위의 동경 제외) %d까지 더하면 %d" % (2 * k, 2 * k, N, cnt))


# 6. sinθ ± cosθ = d 에서 세제곱·네제곱
DS = [F(1, 2), F(1, 3), F(2, 3), F(3, 4), F(1, 5), F(2, 5), F(3, 5), F(4, 5), F(1, 4), F(5, 6), F(1, 6), F(3, 7)]


def q6(r):
    while True:
        d = r.choice(DS); kind = r.choice(["m3", "p3", "m4"])
        if kind == "m3":     # sinθ − cosθ = d → sin³ − cos³ = d(1 + sc), sc = (1 − d²)/2
            sc = (1 - d * d) / 2; v = d * (1 + sc); g = "sinθ − cosθ"; ex = "sin^3θ − cos^3θ"
        elif kind == "p3":   # sinθ + cosθ = d → sin³ + cos³ = d(1 − sc), sc = (d² − 1)/2
            sc = (d * d - 1) / 2; v = d * (1 - sc); g = "sinθ + cosθ"; ex = "sin^3θ + cos^3θ"
        else:                # sinθ + cosθ = d → sin⁴ + cos⁴ = 1 − 2sc²
            sc = (d * d - 1) / 2; v = 1 - 2 * sc * sc; g = "sinθ + cosθ"; ex = "sin^4θ + cos^4θ"
        if v > 0 and v.numerator + v.denominator <= 999 and v.denominator > 1:
            break
    pr = "%s = %s일 때, %s = [[q/p]]이다. p + q의 값을 구하시오. (단, p와 q는 서로소인 자연수이다.)" % (g, fs(d), ex)
    return dict(type="short", prompt=pr, answer=str(v.numerator + v.denominator), topic="삼각함수 사이의 관계",
                why="양변 제곱 → sinθcosθ = %s → %s = %s → p + q = %d" % (sfr(sc), ex, fs(v), v.numerator + v.denominator))


# 7. 두 이차방정식(근 sinθ, cosθ / 1/sinθ, 1/cosθ)
def q7(r):
    while True:
        a, b, h = r.choice(TRI[:4])
        neg = r.random() < 0.4
        s, c = F(a, h), F(-b if neg else b, h)
        if r.random() < 0.5:
            s, c = F(b, h), F(-a if neg else a, h)
        P = h * h * r.choice([1, 1, 2, 3])
        sm = s + c
        if sm <= 0:
            s, c = -c, -s
            sm = s + c
        k = P * s * c
        assert k.denominator == 1 and (P * sm).denominator == 1 and sm * sm == 1 + 2 * k / P
        A = -k * sm / (s * c); B = k / (s * c)
        ans = k + B - A
        if ans.denominator == 1 and 0 < ans <= 999:
            break
    pr = "x에 대한 이차방정식 %dx^2 − %dx + k = 0의 두 근이 sinθ, cosθ이고, x에 대한 이차방정식 kx^2 + ax + b = 0의 두 근이 [[1/sinθ]], [[1/cosθ]]이다. k + b − a의 값을 구하시오. (단, k, a, b는 상수이다.)" % (P, P * sm)
    return dict(type="short", prompt=pr, answer=str(int(ans)), topic="삼각함수 사이의 관계(근과 계수)",
                why="sinθ + cosθ = %s, sinθcosθ = [[k/%d]] → (sinθ + cosθ)^2 = 1 + 2sinθcosθ 에서 k = %s. 두 근의 합 [[sinθ + cosθ/sinθcosθ]] = −[[a/k]], 곱 [[1/sinθcosθ]] = [[b/k]] → a = %s, b = %s → k + b − a = %d" % (fs(sm), P, sfr(k), sfr(A), sfr(B), ans))


# 8. 단위원과 직선 x = 1 — 삼각형 APT 의 넓이
def q8(r):
    while True:
        a, b, h = r.choice(TRI)
        if r.random() < 0.5:
            a, b = b, a
        quad = r.choice([2, 3, 4])
        ss = {2: (1, -1), 3: (-1, -1), 4: (-1, 1)}[quad]
        s, c = F(ss[0] * a, h), F(ss[1] * b, h)
        t = s / c
        area = abs(t) * (1 - c) / 2
        if area.numerator + area.denominator <= 999:
            break
    give = r.choice(["sin", "cos", "tan"])
    gv = {"sin": ("sinθ", s), "cos": ("cosθ", c), "tan": ("tanθ", t)}[give]
    rng = {2: "[[π/2]] < θ < π", 3: "π < θ < [[3π/2]]", 4: "[[3π/2]] < θ < 2π"}[quad]
    ans = area.numerator + area.denominator
    pr = "원점 O를 중심으로 하는 단위원 위의 점 P에 대하여 동경 OP가 나타내는 각의 크기를 θ라 하자. 점 A(1, 0)을 지나고 x축에 수직인 직선이 직선 OP와 만나는 점을 T라 하자. %s이고 %s = %s일 때, 삼각형 APT의 넓이는 [[q/p]]이다. p + q의 값을 구하시오. (단, p와 q는 서로소인 자연수이다.)" % (rng, gv[0], sfr(gv[1]))
    assert ans <= 999
    return dict(type="short", prompt=pr, answer=str(ans), topic="삼각함수의 정의(단위원)",
                why="P(cosθ, sinθ) = (%s, %s), T(1, tanθ) = (1, %s) → 밑변 AT = %s, 높이 1 − cosθ = %s → 넓이 %s → %d" % (sfr(c), sfr(s), sfr(t), fs(abs(t)), fs(1 - c), fs(area), ans))


# 9. 두 동경의 위치 관계 + 부호 조건 → θ 의 합
REL = [("일치한다", "diff", 0), ("원점에 대하여 대칭이다", "diff", 1), ("x축에 대하여 대칭이다", "sum", 0),
       ("y축에 대하여 대칭이다", "sum", 1), ("직선 y = x에 대하여 대칭이다", "sum", F(1, 2))]


def sols(al, be, rel, lo, hi):
    """θ/π ∈ (lo, hi) 에서 관계를 만족시키는 θ/π 목록"""
    nm, kind, off = rel
    m = (be - al) if kind == "diff" else (be + al)
    out = []
    for n in range(-50, 200):
        x = F(off + 2 * n, m)
        if lo < x < hi:
            out.append(x)
    return sorted(set(out))


def sgn_ok(x, cond):
    """x = θ/π. cond 은 부호 조건 이름"""
    th = float(x) * math.pi
    s, c = math.sin(th), math.cos(th)
    s = 0 if abs(s) < 1e-12 else s; c = 0 if abs(c) < 1e-12 else c
    return {"sinθ > 0": s > 0, "cosθ < 0": c < 0, "tanθ > 0": c != 0 and s / c > 0, "sinθcosθ < 0": s * c < 0, "cosθ > 0": c > 0}[cond]


def q9(r):
    while True:
        al = r.choice([1, 2]); be = r.randint(al + 2, 9); rel = r.choice(REL); cond = r.choice(["sinθ > 0", "cosθ < 0", "tanθ > 0", "sinθcosθ < 0", "cosθ > 0"])
        xs = [x for x in sols(al, be, rel, 0, 2) if sgn_ok(x, cond)]
        if len(xs) >= 2:
            tot = sum(xs)
            ans = tot.numerator + tot.denominator
            if ans <= 999:
                break
    a1 = "θ" if al == 1 else "%dθ" % al
    pr = "0 < θ < 2π일 때, 각 %s를 나타내는 동경과 각 %dθ를 나타내는 동경이 %s. %s인 모든 θ의 값의 합이 [[q/p]]π일 때, p + q의 값을 구하시오. (단, p와 q는 서로소인 자연수이다.)" % (a1, be, rel[0], cond)
    return dict(type="short", prompt=pr, answer=str(ans), topic="일반각과 동경의 위치",
                why="%s → θ = %s 중 %s 인 것: %s → 합 %sπ → %d" % ({"diff": "%dθ − %s = " % (be, a1), "sum": "%dθ + %s = " % (be, a1)}[rel[1]] + {0: "2nπ", 1: "(2n + 1)π", F(1, 2): "2nπ + [[π/2]]"}[rel[2]] if rel[2] in (0, 1) else ("%dθ + %s = 2nπ + [[π/2]]" % (be, a1)),
                                                                     ", ".join(pi_str(x) for x in sols(al, be, rel, 0, 2)[:6]) + (" …" if len(sols(al, be, rel, 0, 2)) > 6 else ""), cond, ", ".join(pi_str(x) for x in xs), fs(tot), ans))


# 10. f(n) = (θ 와 nθ 의 동경 관계를 만족시키는 θ 의 개수) 의 합
def q10(r):
    while True:
        rel = r.choice(REL); U = r.choice([F(1), F(1, 2), F(2)]); N = r.randint(6, 15)
        fs_ = [len(sols(1, n, rel, 0, U)) for n in range(2, N + 1)]
        tot = sum(fs_)
        if 10 <= tot <= 999 and len(set(fs_)) > 2:
            break
    rng = "0 < θ < %s" % pi_str(U)
    rw = rel[0].replace("일치한다", "일치하도록").replace("대칭이다", "대칭이 되도록")
    pr = "2 이상의 자연수 n에 대하여 %s에서 각 θ를 나타내는 동경과 각 nθ를 나타내는 동경이 %s 하는 θ의 개수를 f(n)이라 하자. f(2) + f(3) + ⋯ + f(%d)의 값을 구하시오." % (rng, rw, N)
    return dict(type="short", prompt=pr, answer=str(tot), topic="일반각과 동경의 위치",
                why="관계식에서 θ = [[(정수)π/(n ± 1)]] 꼴 → %s 범위에 드는 개수 f(2), …, f(%d) = %s → 합 %d" % (rng, N, ", ".join(map(str, fs_)), tot))



def _uminus(g):
    """Y r2: 학생이 보는 글(prompt·choices·why)의 ASCII '-' (숫자·문자 앞) → '−'. 난수 소비 그대로."""
    import re as _re
    fx = lambda t: _re.sub(r"(?<![A-Za-z])-(?=[\d(a-z\[√])", "−", t) if isinstance(t, str) else t
    def w(r):
        it = g(r)
        for key in ("prompt", "why"):
            if key in it: it[key] = fx(it[key])
        if it.get("choices"): it["choices"] = [fx(c) for c in it["choices"]]
        return it
    return w


if __name__ == "__main__":
    run_chal(META, [_uminus(g) for g in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10]])
