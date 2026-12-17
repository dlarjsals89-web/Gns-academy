#!/usr/bin/env python3
"""대수-05 「삼각함수의 활용」(s-trigapp) ④ 도전·킬러 20회분 — 2층 킬러 출제 K1팀 (2026-12-18).
범위: 삼각방정식·부등식, 사인법칙, 코사인법칙, 삼각형의 넓이.
1~4번 5지선다, 5~10번 단답형(0~999 자연수). 모든 정답은 코드로 계산·전수 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_chal, fs, plain, F
import math
from math import gcd, isqrt
import sympy as sp

META = dict(unit="s-trigapp", tag="대수-05", title="삼각함수의 활용", grade="대수")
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


def sfr(v):
    v = F(v)
    return ("−" + fs(-v)) if v < 0 else fs(v)


def pi_str(fr):
    fr = F(fr)
    if fr == 0:
        return "0"
    if fr == 1:
        return "π"
    if fr.denominator == 1:
        return "%dπ" % fr.numerator
    return "[[%sπ/%d]]" % ("" if fr.numerator == 1 else fr.numerator, fr.denominator)


def ro(n):
    return "으로" if str(n)[-1] in "036" else "로"


def tm(t):
    """(t − a) 를 부호 맞춰 글로"""
    t = F(t)
    return "t" if t == 0 else ("t − %s" % fs(t)) if t > 0 else ("t + %s" % fs(-t))


def sqf(m):
    c, s, d = 1, m, 2
    while d * d <= s:
        while s % (d * d) == 0:
            s //= d * d; c *= d
        d += 1
    return c, s


def rad(coef, m):
    """coef·√m → (값, 글)"""
    c, s = sqf(m)
    coef = F(coef) * c
    v = float(coef) * math.sqrt(s)
    if s == 1:
        return v, sfr(coef)
    a = abs(coef); sg = "−" if coef < 0 else ""
    if a.denominator == 1:
        return v, sg + ("" if a == 1 else str(a.numerator)) + "√{%d}" % s
    return v, sg + "[[%s√{%d}/%d]]" % ("" if a.numerator == 1 else a.numerator, s, a.denominator)


def is_sq(fr):
    fr = F(fr)
    return fr >= 0 and isqrt(fr.numerator) ** 2 == fr.numerator and isqrt(fr.denominator) ** 2 == fr.denominator


def fsqrt(fr):
    fr = F(fr)
    return F(isqrt(fr.numerator), isqrt(fr.denominator))


# 특수각의 해 (0 ≤ x < 2π, 단위 π)
SOL_SIN = {F(1, 2): [F(1, 6), F(5, 6)], F(-1, 2): [F(7, 6), F(11, 6)], F(0): [F(0), F(1)], F(1): [F(1, 2)], F(-1): [F(3, 2)]}
SOL_COS = {F(1, 2): [F(1, 3), F(5, 3)], F(-1, 2): [F(2, 3), F(4, 3)], F(0): [F(1, 2), F(3, 2)], F(1): [F(0)], F(-1): [F(1)]}


def quad_str(A, B, C, sq, ln):
    """A·sq^2 x + B·ln x + C (A > 0) 글로"""
    s = ("%d%s^2 x" % (A, sq)) if A != 1 else ("%s^2 x" % sq)
    if B:
        s += (" + " if B > 0 else " − ") + ("" if abs(B) == 1 else str(abs(B))) + ln + " x"
    if C:
        s += (" + %d" % C) if C > 0 else (" − %d" % -C)
    return s


# 1. 삼각방정식의 모든 해의 합
def q1(r):
    while True:
        fn = r.choice(["sin", "cos"])
        t1 = r.choice([F(1, 2), F(-1, 2), F(0), F(1), F(-1)])
        t2 = r.choice([F(1, 2), F(-1, 2), F(0), F(1), F(-1), F(2), F(-2), F(3, 2), F(-3, 2), F(3)])
        if t1 == t2:
            continue
        # 2(1 − t²)?  — 방정식 2·(다른 함수)^2 + B t + C = 0, (다른 함수)^2 = 1 − t^2
        # 2(1 − t²) + Bt + C = 0  ⇔  2t² − Bt − (2 + C) = 0  = 2(t − t1)(t − t2)
        B = 2 * (t1 + t2); C = -2 - 2 * t1 * t2
        if B.denominator != 1 or C.denominator != 1 or B == 0:
            continue
        B, C = int(B), int(C)
        tab = SOL_SIN if fn == "sin" else SOL_COS
        xs = sorted(set(x for t in (t1, t2) if t in tab for x in tab[t]))
        if len(xs) >= 2:
            break
    other = "cos" if fn == "sin" else "sin"
    eq = quad_str(2, B, C, other, fn) + " = 0"
    ans = sum(xs)
    cands = [(F(k, 6), pi_str(F(k, 6))) for k in range(1, 40) if F(k, 6) != ans] + [(ans + 2, pi_str(ans + 2))]
    ch, a = mcx(r, (ans, pi_str(ans)), [(v, s) for v, s in cands if abs(float(v) - float(ans)) <= 2])
    return dict(type="mc", prompt="0 ≤ x < 2π일 때, 방정식 %s의 모든 해의 합은?" % eq, choices=ch, answer=a, topic="삼각방정식",
                why="%s^2 x = 1 − %s^2 x 로 바꾸면 2%s^2 x %s %s x %s = 0 → %s x = %s → x = %s → 합 %s" % (other, fn, fn, "−" if B > 0 else "+", ("" if abs(B) == 1 else str(abs(B))) + fn if B else fn, ("− %d" % (2 + C)) if 2 + C > 0 else ("+ %d" % -(2 + C)) if 2 + C < 0 else "", fn,
                                                                             " 또는 ".join(sfr(t) for t in (t1, t2)), ", ".join(pi_str(x) for x in xs), pi_str(ans)))


# 2. 삼각부등식의 해 α ≤ x ≤ β
def q2(r):
    while True:
        fn = r.choice(["sin", "cos"])
        t1 = r.choice([F(1, 2)]) if fn == "sin" else r.choice([F(1, 2), F(-1, 2), F(0)])
        t2 = r.choice([F(2), F(-2), F(3, 2), F(-3, 2), F(3), F(-3), F(5, 2), F(-5, 2)])
        A = r.choice([2, 4])
        # A(1 − t²) + Bt + C  vs 0 :  −A(t − t1)(t − t2) = A(1 − t²) + Bt + C → B = A(t1 + t2), C = −A − A t1 t2
        B = A * (t1 + t2); C = -A - A * t1 * t2
        if B.denominator != 1 or C.denominator != 1 or B == 0:
            continue
        B, C = int(B), int(C)
        # 원하는 해:  sin x ≥ t1 (구간 [α, β]),  cos x ≤ t1 (구간 [α, β])
        # −A(t − t1)(t − t2) ≥ 0 ⇔ (t − t1)(t − t2) ≤ 0
        want = "ge" if fn == "sin" else "le"
        # t ∈ [−1, 1] 에서 (t − t1)(t − t2) ≤ 0 가 t ≥ t1 인지 t ≤ t1 인지는 t2 의 위치로 정해진다
        side = "ge" if t2 > 1 else "le"
        sign = "≥" if side == want else "≤"
        break
    other = "cos" if fn == "sin" else "sin"
    expr = quad_str(A, B, C, other, fn)
    tab = SOL_SIN if fn == "sin" else SOL_COS
    al, be = tab[t1][0], tab[t1][1]
    ask = r.choice(["diff", "sum2"])
    ans = be - al if ask == "diff" else 2 * al + be
    pr = "0 ≤ x < 2π일 때, 부등식 %s %s 0의 해가 α ≤ x ≤ β이다. %s의 값은?" % (expr, sign, "β − α" if ask == "diff" else "2α + β")
    cands = [(F(k, 6), pi_str(F(k, 6))) for k in range(1, 48) if F(k, 6) != ans]
    ch, a = mcx(r, (ans, pi_str(ans)), [(v, s) for v, s in cands if abs(float(v) - float(ans)) <= 2])
    return dict(type="mc", prompt=pr, choices=ch, answer=a, topic="삼각부등식",
                why="%s^2 x = 1 − %s^2 x → %s x = t: %s(%s)(%s) %s 0, −1 ≤ t ≤ 1 → %s x %s %s → %s ≤ x ≤ %s → %s" % (other, fn, fn, "−%d" % A, tm(t1), tm(t2), sign, fn, "≥" if fn == "sin" else "≤", sfr(t1), pi_str(al), pi_str(be), pi_str(ans)))


# 3. 사인 비와 둘레 → 넓이 또는 외접원 반지름 (60°·120° 삼각형)
def special_tris():
    out = []
    for x in range(2, 16):
        for y in range(x, 16):
            for z in range(y, 16):
                if z < x + y and gcd(gcd(x, y), z) == 1:
                    for (p, q, s) in ((x, y, z), (x, z, y), (y, z, x)):
                        cs = F(p * p + q * q - s * s, 2 * p * q)
                        if cs in (F(1, 2), F(-1, 2)) and not (x == y == z):
                            out.append(((x, y, z), (p, q, s), cs))
    return out


SPT = special_tris()


def q3(r):
    (x, y, z), (p, q, s), cs = r.choice(SPT)
    k = r.randint(1, 3) if z <= 8 else 1
    per = k * (x + y + z)
    ask = r.choice(["area", "R"])
    if ask == "area":
        ans = rad(F(k * k * p * q, 4), 3)          # [1/2]·kp·kq·(√3/2)
        alts = [rad(F(k * k * p * q, 4) * m_, 3) for m_ in (F(1, 2), F(3, 2), 2, F(1, 3), F(2, 3), F(4, 3), F(3, 4))] + [rad(F(k * k * p * q, 2), 1), rad(F(k * k * p * q, 4) + 1, 3), rad(F(k * k * p * q, 4) - 1, 3)]
        what = "삼각형 ABC의 넓이"
    else:
        ans = rad(F(k * s, 3), 3)                    # ks / (2 sin θ) = ks/√3
        alts = [rad(F(k * s, 3) * m_, 3) for m_ in (F(1, 2), F(3, 2), 2, F(2, 3), F(4, 3))] + [rad(F(k * s, 2), 1), rad(F(k * s), 1), rad(F(k * s, 3) + 1, 3)]
        what = "삼각형 ABC의 외접원의 반지름의 길이"
    alts = [a_ for a_ in alts if a_[0] > 0]
    pr = "삼각형 ABC에서 sin A : sin B : sin C = %d : %d : %d이고, 삼각형 ABC의 둘레의 길이가 %d일 때, %s는?" % (x, y, z, per, what)
    ch, a = mcx(r, ans, alts)
    return dict(type="mc", prompt=pr, choices=ch, answer=a, topic="사인법칙·코사인법칙",
                why="사인법칙으로 세 변의 비 %d : %d : %d → 변 %d, %d, %d. 코사인법칙으로 길이 %d인 변의 대각 cos = %s → %s° → %s = %s" % (x, y, z, k * x, k * y, k * z, k * s, sfr(cs), 60 if cs > 0 else 120, what.replace("삼각형 ABC의 ", ""), ans[1]))


# 4. 원에 내접하는 사각형 — 대각선 제곱 또는 넓이
def cyc_quads():
    out = []
    for a in range(2, 10):
        for b in range(2, 10):
            for c in range(2, 10):
                for d in range(2, 10):
                    sides = (a, b, c, d)
                    if max(sides) * 2 >= sum(sides) or len(set(sides)) < 3:
                        continue
                    cosB = F(a * a + b * b - c * c - d * d, 2 * (a * b + c * d))
                    if not -1 < cosB < 1:
                        continue
                    AC2 = a * a + b * b - 2 * a * b * cosB
                    s2 = 1 - cosB * cosB
                    out.append((sides, cosB, AC2, s2))
    return out


CQ = cyc_quads()


def q4(r):
    ask = r.choice(["ac", "area"])
    while True:
        (a, b, c, d), cosB, AC2, s2 = r.choice(CQ)
        if ask == "ac" and AC2.denominator <= 7 and cosB.denominator <= 30:
            ans = (AC2, fs(AC2))
            alts = [(AC2 + j, fs(AC2 + j)) for j in (-4, -3, -2, -1, 1, 2, 3, 4)] + [(F(a * a + b * b), fs(F(a * a + b * b))), (F(c * c + d * d), fs(F(c * c + d * d)))]
            break
        if ask == "area":
            ar2 = F((a * b + c * d) ** 2, 4) * s2     # 넓이^2
            n, dd = ar2.numerator, ar2.denominator
            if isqrt(dd) ** 2 != dd:
                continue
            co, m = sqf(n)
            if m > 30:
                continue
            ans = rad(F(co, isqrt(dd)), m)
            alts = [rad(F(co, isqrt(dd)) * f, m) for f in (F(1, 2), F(3, 2), 2, F(3, 4), F(5, 4), F(2, 3))] + [rad(F(co, isqrt(dd)), m + 1 if sqf(m + 1)[1] > 1 else m + 2)]
            break
    pr = "원에 내접하는 사각형 ABCD에서 AB = %d, BC = %d, CD = %d, DA = %d일 때, %s" % (a, b, c, d, "AC^2의 값은?" if ask == "ac" else "사각형 ABCD의 넓이는?")
    ch, aa = mcx(r, ans, [x for x in alts if x[0] > 0])
    return dict(type="mc", prompt=pr, choices=ch, answer=aa, topic="코사인법칙·넓이(원에 내접하는 사각형)",
                why="B + D = π 이므로 cos D = −cos B. 코사인법칙 AC^2 = %d + %d − %dcos B = %d + %d + %dcos B → cos B = %s → %s" % (a * a, b * b, 2 * a * b, c * c, d * d, 2 * c * d, sfr(cosB), ("AC^2 = " + fs(AC2)) if ask == "ac" else ("넓이 [[1/2]](%d + %d)sin B = %s" % (a * b, c * d, ans[1]))))


# 5. 각의 이등분선의 길이
def q5(r):
    while True:
        ang = r.choice(["120", "60", "90"]); b = r.randint(2, 15); c = r.randint(2, 15)
        if b == c:
            continue
        if ang == "120":
            v = F(b * c, b + c); ok = v.denominator == 1
        elif ang == "60":
            v = F(3 * b * b * c * c, (b + c) ** 2); ok = v.denominator == 1
        else:
            v = F(2 * b * b * c * c, (b + c) ** 2); ok = v.denominator == 1
        if ok and 1 < v <= 999:
            break
    A = {"120": "[[2π/3]]", "60": "[[π/3]]", "90": "[[π/2]]"}[ang]
    what = "선분 AD의 길이" if ang == "120" else "AD^2의 값"
    pr = "삼각형 ABC에서 AB = %d, AC = %d, ∠BAC = %s이다. ∠BAC의 이등분선이 변 BC와 만나는 점을 D라 할 때, %s을 구하시오." % (c, b, A, what)
    pr = pr.replace("길이을", "길이를")
    return dict(type="short", prompt=pr, answer=str(int(v)), topic="삼각형의 넓이(이등분선)",
                why="AD = x 라 하면 넓이: [[1/2]]·%d·%d·sin A = [[1/2]]·%d·x·sin[[A/2]] + [[1/2]]·%d·x·sin[[A/2]] → x = %s → %s = %d" % (c, b, c, b, fs(F(b * c, b + c)) if ang == "120" else rad(F(b * c, b + c), 3 if ang == "60" else 2)[1], "AD" if ang == "120" else "AD^2", v))


# 6. 고정된 현 BC 와 원 위의 점 A — 넓이 최대
SA = [(F(4, 5), F(3, 5)), (F(3, 5), F(4, 5)), (F(12, 13), F(5, 13)), (F(5, 13), F(12, 13)), (F(8, 17), F(15, 17)), (F(15, 17), F(8, 17)),
      (F(20, 29), F(21, 29)), (F(21, 29), F(20, 29)), (F(7, 25), F(24, 25)), (F(24, 25), F(7, 25))]


def q6(r):
    while True:
        if r.random() < 0.2:
            R = r.choice([2, 4]); s, c = None, None
            BC = rad(R, 3)          # sin A = √3/2
            ans = F(27 * R ** 4, 16)
            if ans.denominator == 1 and ans <= 999:
                pr = "반지름의 길이가 %d인 원 위의 세 점 A, B, C에 대하여 BC = %s이고 ∠BAC는 예각이다. 삼각형 ABC의 넓이의 최댓값을 S라 할 때, S^2의 값을 구하시오." % (R, BC[1])
                why = "사인법칙 [[BC/sin A]] = %d → sin A = [[√{3}/2]], A = [[π/3]]. 넓이 최대는 A가 호 BC의 중점일 때, 높이 %d + %d cos A → S = [[3√{3}/4]]×%d → S^2 = %d" % (2 * R, R, R, R * R, ans)
                break
            continue
        s, c = r.choice(SA)
        den = s.denominator
        R = den * r.randint(1, 4) if r.random() < 0.7 else F(den, 2) * r.choice([1, 3, 5])
        BC = 2 * R * s
        ans = R * R * s * (1 + c)
        if ans.denominator == 1 and ans <= 999 and BC.denominator == 1:
            pr = "반지름의 길이가 %s인 원 위의 세 점 A, B, C에 대하여 BC = %s이고 ∠BAC는 예각이다. 삼각형 ABC의 넓이의 최댓값을 구하시오." % (fs(R), fs(BC))
            why = "사인법칙 [[BC/sin A]] = %s → sin A = %s, 예각이라 cos A = %s. 넓이 최대는 A가 호 BC(큰 쪽)의 중점일 때, 높이 = R + R cos A = %s → [[1/2]]×%s×%s = %s" % (fs(2 * R), fs(s), fs(c), fs(R * (1 + c)), fs(BC), fs(R * (1 + c)), fs(ans))
            break
    return dict(type="short", prompt=pr, answer=str(int(ans)), topic="사인법칙과 넓이의 최대", why=why)


# 7. 실근의 개수 f(k) 의 합
def nsol_t(t):
    return 0 if t < -1 or t > 1 else (1 if t in (-1, 1) else 2)


def q7(r):
    while True:
        fn = r.choice(["sin", "cos"]); a = r.choice([2, 4]); b = r.choice([-4, -2, 2, 4]); c0 = r.randint(-3, 3)
        # 방정식: a·(other)^2 + b·fn x + c0 + k = 0?  — 정리: other^2 = 1 − t^2 → −a t^2 + b t + a + c0 = −k
        tt = sp.Symbol("t")
        g = -a * tt ** 2 + b * tt + a + c0       # = −k 가 되는 t 의 개수
        vals = [g.subs(tt, -1), g.subs(tt, 1), g.subs(tt, sp.Rational(b, 2 * a))]
        lo, hi = int(sp.floor(min(vals))), int(sp.ceiling(max(vals)))
        tot = 0; per = []
        for K in range(lo - 1, hi + 2):        # g(t) = K
            roots = set(sp.real_roots(sp.Poly(g - K, tt)))
            cnt = sum(nsol_t(sp.nsimplify(z)) if z.is_Rational else (2 if -1 < z < 1 else 0) for z in roots)
            per.append((K, cnt)); tot += cnt
        if 6 <= tot <= 999 and len({c for _, c in per if c}) >= 2:
            break
    other = "cos" if fn == "sin" else "sin"
    lhs = quad_str(a, b, c0, other, fn) if c0 or True else ""
    # k 는 −K
    Ks = [K for K, c in per]
    kmin, kmax = -max(Ks), -min(Ks)
    pr = "실수 k에 대하여 0 ≤ x < 2π에서 방정식 %s = k의 서로 다른 실근의 개수를 f(k)라 하자. f(%s) + f(%s) + ⋯ + f(%s)의 값을 구하시오." % (quad_str(a, b, c0, other, fn), sfr(min(Ks)), sfr(min(Ks) + 1), sfr(max(Ks)))
    # 위 식은 a·other^2 + b·fn + c0 = k  ⇔  a(1 − t²) + bt + c0 = k  ⇔ g(t) = k  (g = −a t² + b t + a + c0)
    return dict(type="short", prompt=pr, answer=str(tot), topic="삼각방정식의 실근의 개수",
                why="%s x = t (−1 ≤ t ≤ 1)로 두면 y = %s 의 그래프와 직선 y = k 의 교점마다 t ∈ (−1, 1)이면 x 2개, t = ±1이면 1개 → %s → 합 %d" % (fn, str(sp.expand(g)).replace("**", "^").replace("*", "").replace("-", "−"), ", ".join("f(%s) = %d" % (sfr(K), c) for K, c in per), tot))


# 8. 두 변과 끼인각이 아닌 정보 → 코사인법칙 두 번 (중선·내분점)
def q8(r):
    while True:
        a = r.randint(4, 14); b = r.randint(3, 14); c = r.randint(3, 14)
        if not (a < b + c and b < a + c and c < a + b) or len({a, b, c}) < 3:
            continue
        m = r.randint(1, 3); n = r.randint(1, 3)
        if gcd(m, n) != 1:
            continue
        BD = F(a * m, m + n)
        cosB = F(a * a + c * c - b * b, 2 * a * c)
        AD2 = c * c + BD * BD - 2 * c * BD * cosB
        if AD2.denominator == 1 and 0 < AD2 <= 999 and m != n:
            break
    pr = "삼각형 ABC에서 AB = %d, BC = %d, CA = %d이다. 변 BC를 %d : %d%s 내분하는 점을 D라 할 때, AD^2의 값을 구하시오." % (c, a, b, m, n, ro(n))
    return dict(type="short", prompt=pr, answer=str(int(AD2)), topic="코사인법칙",
                why="삼각형 ABC에서 cos B = [[%d^2 + %d^2 − %d^2/2×%d×%d]] = %s, BD = %s → AD^2 = %d^2 + (%s)^2 − 2×%d×%s×cos B = %d" % (c, a, b, c, a, sfr(cosB), fs(BD), c, fs(BD), c, fs(BD), AD2))


# 9. 각의 이등분선과 외접원의 교점 D — BD^2
def q9(r):
    while True:
        b = r.randint(3, 12); c = r.randint(3, 12); a = r.randint(3, 15)
        if not (a < b + c and b < a + c and c < a + b) or b == c:
            continue
        cosA = F(b * b + c * c - a * a, 2 * b * c)
        BD2 = F(a * a) / (2 * (1 + cosA))
        ans = BD2.numerator + BD2.denominator
        if ans <= 999 and BD2.denominator > 1:
            break
    pr = "삼각형 ABC에서 AB = %d, BC = %d, CA = %d이다. ∠BAC의 이등분선이 삼각형 ABC의 외접원과 만나는 점 중 A가 아닌 점을 D라 할 때, BD^2 = [[q/p]]이다. p + q의 값을 구하시오. (단, p와 q는 서로소인 자연수이다.)" % (c, a, b)
    return dict(type="short", prompt=pr, answer=str(ans), topic="사인법칙·코사인법칙(외접원)",
                why="cos A = %s. 원주각이 같아 BD = CD, ∠BDC = π − A → 삼각형 BDC에서 BC^2 = 2BD^2(1 + cos A) → BD^2 = %s → %d" % (sfr(cosA), fs(BD2), ans))


# 10. 원에 내접하는 사각형의 대각선 교점 E — 삼각형 ABE 의 넓이
def q10(r):
    while True:
        (a, b, c, d), cosB, AC2, s2 = r.choice(CQ)
        if not is_sq(s2):
            continue
        sB = fsqrt(s2)
        ABC = F(a * b, 2) * sB                # 삼각형 ABC 넓이
        ratio = F(a * d, b * c)               # AE : EC = AB·AD : CB·CD
        ABE = ABC * ratio / (1 + ratio)
        ans = ABE.numerator + ABE.denominator
        if ans <= 999:
            break
    pr = "원에 내접하는 사각형 ABCD에서 AB = %d, BC = %d, CD = %d, DA = %d이다. 두 대각선 AC, BD의 교점을 E라 할 때, 삼각형 ABE의 넓이는 [[q/p]]이다. p + q의 값을 구하시오. (단, p와 q는 서로소인 자연수이다.)" % (a, b, c, d)
    return dict(type="short", prompt=pr, answer=str(ans), topic="사인법칙·코사인법칙·넓이 종합",
                why="cos B = %s, sin B = %s → 삼각형 ABC 넓이 %s. 삼각형 ABD와 CBD의 넓이 비 = AB·AD : CB·CD = %s → AE : EC = %d : %d → 삼각형 ABE 넓이 %s → %d" % (sfr(cosB), fs(sB), fs(ABC), fs(ratio), ratio.numerator, ratio.denominator, fs(ABE), ans))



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
