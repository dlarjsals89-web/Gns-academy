#!/usr/bin/env python3
"""대수-03 「삼각함수」(s-trig) ② 연산 — 48문항, 20회 (2층 T팀, 2026-12-18).
12유형 × 4문항, 쉬운 것 → 어려운 것: 호도법 ↔ 육십분법, 일반각, 사분면, 부채꼴, 정의, 특수각(0 ~ 2π), 삼각함수 사이의 관계. 그래프·성질(2nπ+θ 등)은 s-trigfn."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from stage_common import run_calc, F, plain
from trig_tlib import num, pis, pplain, pacc, xshow, xplain, xacc, TRIG, TRIGD, fresh

META = dict(unit="s-trig", tag="대수-03", title="삼각함수", grade="대수")
TRIP = [(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17), (7, 24, 25), (24, 7, 25)]
SG = {1: (1, 1, 1), 2: (1, -1, -1), 3: (-1, -1, 1), 4: (-1, 1, -1)}


def facc(v):
    v = F(v)
    a = [plain(v), num(v)]
    if v.denominator in (2, 4, 5, 8, 10, 20, 25):
        a.append(str(float(v)))
    return list(dict.fromkeys(a))


@fresh
def c1(r):
    d = r.choice([x for x in range(-360, 721, 15) if x and x % 180])
    c = F(d, 180)
    return dict(label="%s°를 호도법으로" % num(d), answer=pplain(c), accept=pacc(c))


@fresh
def c2(r):
    c = r.choice([F(k, 12) for k in range(-24, 49) if k and k % 12])
    d = c * 180
    return dict(label="%s를 육십분법으로" % pis(c), answer=plain(d) + "°", accept=list(dict.fromkeys([plain(d), num(d), num(d) + "°"])))


@fresh
def c3(r):
    d = r.choice([x for x in range(-1440, 2160, 10) if abs(x) > 360 and x % 360])
    return dict(label="%s° = 360° × n + α° (0° ≤ α < 360°)일 때 α" % num(d), answer=str(d % 360), accept=["%d°" % (d % 360)])


@fresh
def c4(r):
    if r.random() < 0.5:
        d = r.choice([x for x in range(-1000, 1500, 5) if x % 90 and abs(x) > 90])
        q = int((d % 360) // 90) + 1
        lab = "%s°는 제몇사분면의 각?" % num(d)
    else:
        c = r.choice([F(k, 12) for k in range(-48, 72) if k % 6 and abs(k) > 6])
        q = int((c % 2) // F(1, 2)) + 1
        lab = "%s는 제몇사분면의 각?" % pis(c)
    return dict(label=lab, answer="제%d사분면" % q, accept=[str(q), "%d사분면" % q])


@fresh
def c5(r):
    rr = r.randint(2, 12)
    c = r.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(5, 6), F(5, 4), F(4, 3), F(3, 2), F(7, 6)])
    if r.random() < 0.6:
        return dict(label="반지름 %d, 중심각 %s인 부채꼴의 호의 길이" % (rr, pis(c)), answer=pplain(rr * c), accept=pacc(rr * c))
    l = rr * c
    return dict(label="반지름 %d, 호의 길이 %s인 부채꼴의 중심각" % (rr, pis(l)), answer=pplain(c), accept=pacc(c))


@fresh
def c6(r):
    rr = r.randint(2, 12)
    c = r.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(5, 6), F(4, 3), F(3, 2)])
    k = r.random()
    if k < 0.5:
        S = rr * rr * c / 2
        return dict(label="반지름 %d, 중심각 %s인 부채꼴의 넓이" % (rr, pis(c)), answer=pplain(S), accept=pacc(S))
    l = rr * c
    S = rr * l / 2
    return dict(label="반지름 %d, 호의 길이 %s인 부채꼴의 넓이" % (rr, pis(l)), answer=pplain(S), accept=pacc(S))


@fresh
def c7(r):
    a, b, h = r.choice(TRIP)
    a *= r.choice([1, -1]); b *= r.choice([1, -1])
    fn = r.choice(["sinθ", "cosθ", "tanθ"])
    v = {"sinθ": F(b, h), "cosθ": F(a, h), "tanθ": F(b, a)}[fn]
    return dict(label="동경 OP가 나타내는 각 θ, P(%s, %s)일 때 %s" % (num(a), num(b), fn), answer=plain(v), accept=facc(v))


ANG = [F(k, 6) for k in range(0, 12)] + [F(k, 4) for k in (1, 3, 5, 7)]


@fresh
def c8(r):
    while True:
        fn = r.choice(["sin", "cos", "tan"])
        if r.random() < 0.6:
            c = r.choice(ANG)
            lab = "%s %s" % (fn, pis(c))
        else:
            d = r.choice([x for x in range(0, 360, 15) if x % 30 == 0 or x % 45 == 0])
            c = F(d, 180)
            lab = "%s %d°" % (fn, d)
        if fn == "tan" and c.denominator == 2:
            continue
        v = TRIG(fn, c)
        return dict(label=lab, answer=xplain(v), accept=xacc(v))


VALS = [F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(2, 5), F(3, 5), F(4, 5), F(5, 13), F(12, 13), F(8, 17), F(15, 17), F(1, 2)]


@fresh
def c9(r):
    q = r.randint(1, 4)
    s, c, t = SG[q]
    v = r.choice(VALS)
    R = lambda f: sp.Rational(f.numerator, f.denominator)
    if r.random() < 0.5:
        g, ask = "sinθ = %s" % num(s * v), r.choice(["cosθ", "tanθ"])
        cv = c * sp.sqrt(1 - R(v) ** 2)
        ans = cv if ask == "cosθ" else sp.nsimplify(R(s * v) / cv)
    else:
        g, ask = "cosθ = %s" % num(c * v), r.choice(["sinθ", "tanθ"])
        sv = s * sp.sqrt(1 - R(v) ** 2)
        ans = sv if ask == "sinθ" else sp.nsimplify(sv / R(c * v))
    return dict(label="θ는 제%d사분면의 각, %s일 때 %s" % (q, g, ask), answer=xplain(ans), accept=xacc(ans))


@fresh
def c10(r):
    q = r.randint(1, 4)
    s, c, t = SG[q]
    a, b, h = r.choice(TRIP)
    tv = t * F(b, a)
    ask = r.choice(["sinθ", "cosθ"])
    ans = s * F(b, h) if ask == "sinθ" else c * F(a, h)
    return dict(label="θ는 제%d사분면의 각, tanθ = %s일 때 %s" % (q, num(tv), ask), answer=plain(ans), accept=facc(ans))


KS = [F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(-1, 2), F(-1, 3), F(4, 3), F(5, 4), F(-2, 3), F(6, 5), F(1, 5), F(-1, 4), F(2, 5)]


@fresh
def c11(r):
    k = r.choice(KS)
    if r.random() < 0.6:
        return dict(label="sinθ + cosθ = %s일 때 sinθ cosθ" % num(k), answer=plain((k * k - 1) / 2), accept=facc((k * k - 1) / 2))
    return dict(label="sinθ − cosθ = %s일 때 sinθ cosθ" % num(k), answer=plain((1 - k * k) / 2), accept=facc((1 - k * k) / 2))


@fresh
def c12(r):
    m = r.choice([F(1, 3), F(1, 4), F(2, 5), F(1, 5), F(-1, 3), F(-1, 4), F(-2, 5), F(3, 8), F(-3, 8), F(1, 8), F(-1, 8), F(2, 9)])
    ask = r.choice(["tanθ + [[1/tanθ]]", "(sinθ + cosθ)^2", "(sinθ − cosθ)^2"])
    ans = {"tanθ + [[1/tanθ]]": 1 / m, "(sinθ + cosθ)^2": 1 + 2 * m, "(sinθ − cosθ)^2": 1 - 2 * m}[ask]
    return dict(label="sinθ cosθ = %s일 때 %s" % (num(m), ask), answer=plain(ans), accept=facc(ans))


GENS = [g for g in (c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12) for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
