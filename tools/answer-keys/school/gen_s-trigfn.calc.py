#!/usr/bin/env python3
"""대수-04 「삼각함수의 그래프」(s-trigfn) ② 연산 — 48문항, 20회 (2층 T팀, 2026-12-18).
12유형 × 4문항(쉬운 것 → 어려운 것): 주기(sin·cos / tan), 최댓값·최솟값, 성질로 값 구하기(라디안·도·π±θ꼴), 짝 맞추기,
함숫값, 최대·최소가 되는 x, 치환 최대·최소, 교점 개수."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import sympy as sp
from stage_common import run_calc, F, plain
from trig_tlib import num, pis, pplain, pacc, xshow, xplain, xacc, TRIG, fresh, fexpr, argx, period, coef, cst, M, jo

META = dict(unit="s-trigfn", tag="대수-04", title="삼각함수의 그래프", grade="대수")
BS = [F(1), F(2), F(3), F(4), F(5), F(1, 2), F(1, 3), F(2, 3), F(3, 2), F(1, 4)]
CS = [F(0), F(0), F(1, 6), F(-1, 6), F(1, 3), F(-1, 4), F(1, 2), F(-2, 3)]


def facc(v):
    v = F(v)
    a = [plain(v), num(v)]
    if v.denominator in (2, 4, 5, 8):
        a.append(str(float(v)))
    return list(dict.fromkeys(a))


def ang(c):
    s = pis(c)
    return "(%s)" % s if s.startswith(M) else s


@fresh
def d1(r):
    fn = r.choice(["sin", "cos"])
    a = r.choice([1, 2, 3, -1, -2, 4])
    b, c, d = r.choice(BS), r.choice(CS), r.randint(-3, 3)
    p = period(fn, b)
    return dict(label="y = %s의 주기" % fexpr(fn, a, b, c, d), answer=pplain(p), accept=pacc(p))


@fresh
def d2(r):
    a = r.choice([1, 2, 3, -1, -2])
    b, c, d = r.choice(BS), r.choice(CS), r.randint(-3, 3)
    p = period("tan", b)
    return dict(label="y = %s의 주기" % fexpr("tan", a, b, c, d), answer=pplain(p), accept=pacc(p))


@fresh
def d3(r):
    fn = r.choice(["sin", "cos"])
    a = r.choice([1, 2, 3, 4, 5, -1, -2, -3])
    b, c, d = r.choice(BS), r.choice(CS), r.randint(-4, 4)
    mx = r.random() < 0.5
    ans = abs(a) + d if mx else d - abs(a)
    return dict(label="y = %s의 %s" % (fexpr(fn, a, b, c, d), "최댓값" if mx else "최솟값"), answer=plain(ans), accept=facc(ans))


@fresh
def d4(r):
    fn = r.choice(["sin", "cos"])
    a = r.choice([2, 3, 4, 5, -2, -3])
    b, c, d = r.choice(BS), r.choice(CS), r.randint(-4, 4)
    k = r.choice(["합", "곱", "차"])
    Mx, mn = abs(a) + d, d - abs(a)
    ans = {"합": Mx + mn, "곱": Mx * mn, "차": Mx - mn}[k]
    return dict(label="y = %s의 최댓값과 최솟값의 %s" % (fexpr(fn, a, b, c, d), k), answer=plain(ans), accept=facc(ans))


BASE = [F(1, 6), F(1, 4), F(1, 3), F(2, 3), F(3, 4), F(5, 6)]


@fresh
def d5(r):
    while True:
        fn = r.choice(["sin", "cos", "tan"])
        c = r.choice(BASE) + r.choice([2, 4, 6, -2, -4, 1, 3, -1, -3])
        if fn == "tan" and (2 * c).denominator == 1:
            continue
        v = TRIG(fn, c)
        return dict(label="%s %s" % (fn, ang(c)), answer=xplain(v), accept=xacc(v))


@fresh
def d6(r):
    while True:
        fn = r.choice(["sin", "cos", "tan"])
        dd = r.choice([30, 45, 60, 120, 135, 150, 210, 225, 240, 300, 315, 330]) + 360 * r.choice([1, 2, 3, -1, -2])
        if fn == "tan" and dd % 90 == 0:
            continue
        v = TRIG(fn, F(dd, 180))
        return dict(label=("%s(%s°)" % (fn, num(dd))) if dd < 0 else ("%s %s°" % (fn, num(dd))), answer=xplain(v), accept=xacc(v))


SHF = [("π + %s", 1, 1), ("π − %s", 1, -1), ("[[π/2]] + %s", F(1, 2), 1), ("[[π/2]] − %s", F(1, 2), -1), ("2π − %s", 2, -1), ("−%s", 0, -1)]


@fresh
def d7(r):
    while True:
        fn = r.choice(["sin", "cos", "tan"])
        form, base, sg = r.choice(SHF)
        al = r.choice([F(1, 6), F(1, 4), F(1, 3)])
        c = base + sg * al
        if fn == "tan" and (2 * c).denominator == 1:
            continue
        v = TRIG(fn, c)
        return dict(label="%s(%s)" % (fn, form % pis(al)), answer=xplain(v), accept=xacc(v))


@fresh
def d8(r):
    """짝 맞추기: 값이 0 또는 1"""
    t = r.choice([x for x in range(5, 86) if x % 15 and x % 45])
    k = r.randint(0, 6)
    if k == 0:
        lab, ans = "sin^2 %d° + sin^2 %d°" % (t, 90 - t), 1
    elif k == 1:
        lab, ans = "cos^2 %d° + cos^2 %d°" % (t, 90 - t), 1
    elif k == 2:
        lab, ans = "tan %d° × tan %d°" % (t, 90 - t), 1
    elif k == 3:
        lab, ans = "cos %d° + cos %d°" % (t, 180 - t), 0
    elif k == 4:
        lab, ans = "sin %d° − sin %d°" % (t, 180 - t), 0
    elif k == 5:
        lab, ans = "sin %d° − cos %d°" % (90 + t, t), 0
    else:
        lab, ans = "sin %d° + sin %d°" % (180 + t, t), 0
    return dict(label=lab, answer=str(ans), accept=[])


RATS = {"sin": [F(k, 6) for k in (0, 1, 3, 5, 6, 7, 9, 11)], "cos": [F(k, 6) for k in (0, 2, 3, 4, 6, 8, 9, 10)]}


@fresh
def d9(r):
    while True:
        fn = r.choice(["sin", "cos"])
        a = r.choice([1, 2, 3, 4, -2, -3])
        b = r.choice([1, 2, 3, 4])
        c = r.choice([F(0), F(1, 6), F(-1, 6), F(1, 3), F(-1, 3), F(1, 2)])
        d = r.randint(-3, 3)
        u = r.choice(RATS[fn])
        x0 = (u - c) / b
        if 0 < x0 <= 2:
            break
    v = TRIG(fn, u)
    ans = a * v + d
    return dict(label="f(x) = %s일 때 f(%s)" % (fexpr(fn, a, b, c, d), pis(x0)), answer=xplain(ans), accept=xacc(ans))


@fresh
def d10(r):
    """0 ≤ x < 2π 에서 y = a fn(x + c) + d 가 최대(최소)가 되는 x"""
    fn = r.choice(["sin", "cos"])
    a = r.choice([1, 2, 3, -1, -2])
    c = r.choice([F(1, 6), F(-1, 6), F(1, 3), F(-1, 3), F(1, 4), F(-1, 4), F(2, 3)])
    d = r.randint(-2, 2)
    mx = r.random() < 0.5
    # fn(u) 가 1 이 되는 u: sin → π/2, cos → 0 / −1: sin → 3π/2, cos → π
    want_top = (mx and a > 0) or (not mx and a < 0)
    u = {("sin", True): F(1, 2), ("sin", False): F(3, 2), ("cos", True): F(0), ("cos", False): F(1)}[(fn, want_top)]
    x = (u - c) % 2
    return dict(label="y = %s %s인 x (0 ≤ x < 2π)" % (jo(fexpr(fn, a, 1, c, d), "이"), "최대" if mx else "최소"), answer=pplain(x), accept=pacc(x))


@fresh
def d11(r):
    """y = sin^2 x + a cos x + b (또는 cos^2 x + a sin x + b) 의 최댓값/최솟값"""
    kind = r.choice(["sin", "cos"])
    a = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    b = r.randint(-3, 3)
    g = lambda t: -t * t + a * t + 1 + b
    tv = F(a, 2)
    Mx = g(tv) if abs(tv) <= 1 else max(g(F(1)), g(F(-1)))
    mn = min(g(F(1)), g(F(-1)))
    mx = r.random() < 0.5
    other = "cos" if kind == "sin" else "sin"
    lab = "y = %s^2 x %s %s%s x%s의 %s" % (kind, "+" if a > 0 else M, "" if abs(a) == 1 else str(abs(a)), other, cst(b), "최댓값" if mx else "최솟값")
    ans = Mx if mx else mn
    return dict(label=lab, answer=plain(ans), accept=facc(ans))


def count_sol(fn, b, k, L):
    U = float(b * L) * math.pi
    if fn == "sin":
        al = math.asin(float(k)); bases = {round(al % (2 * math.pi), 12), round((math.pi - al) % (2 * math.pi), 12)}
    else:
        al = math.acos(float(k)); bases = {round(al % (2 * math.pi), 12), round((2 * math.pi - al) % (2 * math.pi), 12)}
    cnt = 0
    for u0 in bases:
        n = 0
        while u0 + 2 * n * math.pi < U - 1e-9:
            assert abs(u0 + 2 * n * math.pi - U) > 1e-7
            cnt += 1; n += 1
    return cnt


@fresh
def d12(r):
    while True:
        fn = r.choice(["sin", "cos"])
        b = r.choice([1, 2, 3, 4])
        k = r.choice([F(1, 2), F(-1, 2), F(1, 3), F(-1, 3), F(2, 3), F(3, 4), F(-3, 4), F(1), F(-1)])
        L = r.choice([F(1), F(2), F(1, 2), F(3, 2)])
        if fn == "cos" and k == 1:
            continue
        cnt = count_sol(fn, b, k, L)
        if cnt:
            break
    return dict(label="0 ≤ x < %s에서 y = %s와 y = %s의 교점의 개수" % (pis(L), fexpr(fn, 1, b), num(k)), answer=str(cnt), accept=["%d개" % cnt])


GENS = [g for g in (d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12) for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, GENS)
