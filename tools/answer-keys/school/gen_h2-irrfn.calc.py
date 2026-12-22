#!/usr/bin/env python3
"""공수2-09 「무리함수」(h2-irrfn, 3차 — 새 단원) ② 연산 — 48문항, 20회 (2층 문제 검수팀 공통2-함수팀, 2026-12-23).
12유형 × 4문항: 무리식이 실수가 될 조건(식 1개) · 실수가 될 조건(식 2개) · 분모의 유리화(수) · 분모의 유리화(문자) · 식의 값 ·
정의역 · 치역 · 함숫값 · 지나는 점으로 상수 구하기 · 제한된 범위의 최대·최소 · 역함수의 함숫값 · 직선과 접할 때의 k.
정답은 정수·분수로 계산하고, 실수 계산(대입)이나 전수 조사로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_calc
from h2fn_lib import *

META = dict(unit="h2-irrfn", tag="공수2-09", title="무리함수", grade="공통수학2")
NZ = lambda lo, hi: [x for x in range(lo, hi + 1) if x != 0]
G = {1: 1, 2: 2, 3: 3, 4: 2, 5: 5}


def fn(s, al, p, q):
    return "%s%s%s" % ("" if s > 0 else M, sqax(al, -al * p), plus(q))


def val(s, al, p, q, x):
    v = al * (x - p)
    assert v >= 0
    return q + s * math.sqrt(v)


def rng_out(label, s):
    """범위가 정답: 'x ≥ 3', '−2 ≤ x ≤ 5' — 좌우를 바꾼 꼴도 인정"""
    flip = {"≥": "≤", "≤": "≥", "<": ">", ">": "<"}
    parts = s.split(" ")
    if len(parts) == 3:
        alt = "%s %s %s" % (parts[2], flip[parts[1]], parts[0])
    else:
        alt = "%s %s %s %s %s" % (parts[4], flip[parts[3]], parts[2], flip[parts[1]], parts[0])
    return dict(label=label, answer=s, accept=variants(s, alt))


@fresh
def d1(r):
    a = r.choice([1, 2, 3, 4, -1, -2, -3]); p = r.choice(range(-6, 7))
    b = -a * p
    ok = lambda x: a * x + b >= 0
    ints = [x for x in range(-40, 41) if ok(x)]
    assert (ints[0] == p and ints[-1] == 40) if a > 0 else (ints[-1] == p and ints[0] == -40)
    return rng_out("%s 의 값이 실수가\n되는 x의 값의 범위" % sqax(a, b), "x %s %s" % ("≥" if a > 0 else "≤", num(p)))


@fresh
def d2(r):
    a = r.randint(-6, 4); b = a + r.randint(2, 8)
    k = r.randrange(3)
    L_, R_ = sq(xp(a)), sq(pf([(-1, "x"), (b, "")]))
    if k == 0:
        ints = [x for x in range(-40, 41) if x - a >= 0 and b - x >= 0]
        assert ints[0] == a and ints[-1] == b
        return rng_out("%s + %s 의 값이\n실수가 되는 x의 값의 범위" % (L_, R_), "%s ≤ x ≤ %s" % (num(a), num(b)))
    if k == 1:
        # 분모 √{b − x} 는 0 이 될 수 없다
        ints = [x for x in range(-40, 41) if x - a >= 0 and b - x > 0]
        assert ints[0] == a and ints[-1] == b - 1
        return rng_out("[[%s/%s]] 의 값이\n실수가 되는 x의 값의 범위" % (L_, R_), "%s ≤ x < %s" % (num(a), num(b)))
    ints = [x for x in range(-40, 41) if x - a > 0 and b - x >= 0]
    assert ints[0] == a + 1 and ints[-1] == b
    return rng_out("[[%s/%s]] 의 값이\n실수가 되는 x의 값의 범위" % (R_, L_), "%s < x ≤ %s" % (num(a), num(b)))


def rt(n):
    """√n 표기 — 제곱수면 정수"""
    m = isqrt(n)
    return str(m) if m * m == n else "√{%d}" % n


@fresh
def d3(r):
    while True:
        a = r.choice([2, 3, 5, 6, 7, 10, 11, 13]); b = r.choice([1, 2, 3, 4, 5, 6, 7, 9, 10])
        if a > b:
            break
    d = a - b
    plusden = r.random() < 0.5
    lhs = d / (math.sqrt(a) + math.sqrt(b)) if plusden else d / (math.sqrt(a) - math.sqrt(b))
    rhs = math.sqrt(a) - math.sqrt(b) if plusden else math.sqrt(a) + math.sqrt(b)
    assert abs(lhs - rhs) < 1e-9
    s = "%s %s %s" % (rt(a), M if plusden else "+", rt(b))
    flat = s.replace("{", "").replace("}", "")
    return dict(label="[[%d/%s %s %s]]\n의 분모를 유리화" % (d, rt(a), "+" if plusden else M, rt(b)), answer=s,
                accept=list(dict.fromkeys([s, flat, s.replace(" ", ""), flat.replace(" ", ""), flat.replace("−", "-")])))


@fresh
def d4(r):
    c = r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9]); plusden = r.random() < 0.5
    A_ = sq(pf([(1, "x"), (c, "")]))
    for x in (1.0, 5.5, 20.0):
        lhs = c / (math.sqrt(x + c) + math.sqrt(x)) if plusden else c / (math.sqrt(x + c) - math.sqrt(x))
        rhs = math.sqrt(x + c) - math.sqrt(x) if plusden else math.sqrt(x + c) + math.sqrt(x)
        assert abs(lhs - rhs) < 1e-9
    s = "%s %s √{x}" % (A_, M if plusden else "+")
    flat = s.replace("{", "(").replace("}", ")")
    return dict(label="[[%d/%s %s √{x}]]\n의 분모를 유리화" % (c, A_, "+" if plusden else M), answer=s,
                accept=list(dict.fromkeys([s, s.replace(" ", ""), flat, flat.replace(" ", ""), flat.replace("−", "-")])))


@fresh
def d5(r):
    """x = √n + c 일 때 x^2 − 2cx 의 값 = n − c^2"""
    n = r.choice([2, 3, 5, 6, 7, 10, 11]); c = r.choice(NZ(-4, 4)); e = r.choice([0, 0, 1, 2, 3, -1, -2])
    x = math.sqrt(n) + c
    v = n - c * c + e
    assert abs(x * x - 2 * c * x + e - v) < 1e-9
    return out("x = √{%d} %s %d 일 때\n%s 의 값" % (n, "+" if c > 0 else M, abs(c), pf([(1, "x^2"), (-2 * c, "x"), (e, "")])), v)


def irr(r):
    s = r.choice([1, 1, -1]); al = r.choice([1, 2, 3, 4, 5, -1, -2, -3, -4]); p = r.choice(NZ(-5, 5)); q = r.choice(NZ(-5, 5))
    return s, al, p, q


@fresh
def d6(r):
    s, al, p, q = irr(r)
    val(s, al, p, q, p)
    bad = F(p) - F(1, 7) * (1 if al > 0 else -1)
    assert al * (bad - p) < 0
    return rng_out("y = %s 의\n정의역" % fn(s, al, p, q), "x %s %s" % ("≥" if al > 0 else "≤", num(p)))


@fresh
def d7(r):
    s, al, p, q = irr(r)
    vals = [val(s, al, p, q, p + F(i, 3) / al) for i in range(0, 40)]
    assert (min(vals) if s > 0 else max(vals)) == q
    return rng_out("y = %s 의\n치역" % fn(s, al, p, q), "y %s %s" % ("≥" if s > 0 else "≤", num(q)))


def on_graph(r, lim=20):
    while True:
        s, al, p, q = irr(r)
        t = G[abs(al)] * r.choice([0, 1, 1, 2, 2, 3])
        u = p + t * t // al
        if abs(u) <= lim:
            return s, al, p, q, u, q + s * t, t


@fresh
def d8(r):
    s, al, p, q, u, v, t = on_graph(r)
    assert abs(val(s, al, p, q, u) - v) < 1e-9
    return out("f(x) = %s 일 때\nf(%s)의 값" % (fn(s, al, p, q), num(u)), v)


@fresh
def d9(r):
    """y = √{x + a} + q 가 점 (u, v) 를 지날 때 a"""
    q = r.choice(NZ(-5, 5)); t = r.choice([1, 2, 3, 4, 5]); u = r.choice(range(-6, 7))
    v = q + t
    a = t * t - u
    assert abs(math.sqrt(u + a) + q - v) < 1e-12
    assert [aa for aa in range(-60, 61) if u + aa >= 0 and isqrt(u + aa) ** 2 == u + aa and isqrt(u + aa) + q == v] == [a]
    return out("y = √{x + a}%s 의 그래프가\n점 (%s, %s)를 지날 때 a" % (plus(q), num(u), num(v)), a)


@fresh
def d10(r):
    while True:
        s, al, p, q = irr(r)
        j1, j2 = sorted(r.sample([0, 1, 2, 3], 2))
        t1, t2 = G[abs(al)] * j1, G[abs(al)] * j2
        xa, xb = p + t1 * t1 // al, p + t2 * t2 // al
        if max(abs(xa), abs(xb)) <= 20:
            break
    x1, x2 = min(xa, xb), max(xa, xb)
    vals = [val(s, al, p, q, x1 + (x2 - x1) * i / 300) for i in range(301)]
    hi_, lo_ = max(q + s * t1, q + s * t2), min(q + s * t1, q + s * t2)
    assert abs(max(vals) - hi_) < 1e-9 and abs(min(vals) - lo_) < 1e-9
    mx = r.random() < 0.5
    return out("%s ≤ x ≤ %s 에서\ny = %s 의 %s" % (num(x1), num(x2), fn(s, al, p, q), "최댓값" if mx else "최솟값"), hi_ if mx else lo_)


@fresh
def d11(r):
    s, al, p, q, u, v, t = on_graph(r)
    # f 는 일대일이므로 f(x) = v 인 x 는 u 하나뿐 — 정수 범위 전수 조사로 확인
    cands = [x for x in range(-80, 81) if al * (x - p) >= 0 and abs(val(s, al, p, q, x) - v) < 1e-9]
    assert cands == [u]
    return out("f(x) = %s 일 때\nf^(−1)(%s)의 값" % (fn(s, al, p, q), num(v)), u)


@fresh
def d12(r):
    """y = √{a(x − p)} 와 y = x + k 가 접할 때 k = a/4 − p"""
    a = r.choice([1, 2, 3, 4, 6, 8, 12]); p = r.choice(range(-5, 6))
    k = F(a, 4) - p
    b = -a * p
    # (x + k)^2 = ax + b 의 판별식 = 0, 접점에서 x + k ≥ 0
    assert (2 * k - a) ** 2 - 4 * (k * k - b) == 0
    xt = (a - 2 * k) / 2
    assert xt + k > 0 and (xt + k) ** 2 == a * xt + b
    # k 가 조금 크면 만나지 않고, 조금 작으면 두 점에서 만난다
    for dk, want in ((F(1, 50), 0), (-F(1, 50), 2)):
        kk = k + dk
        D = (2 * kk - a) ** 2 - 4 * (kk * kk - b)
        cnt = 0 if D < 0 else sum(1 for sg in (1, -1) if ((a - 2 * kk) + sg * math.sqrt(D)) / 2 + kk >= 0)
        assert cnt == want
    return out("y = %s 의 그래프와 직선\ny = x + k 가 접할 때 k" % sqax(a, b), k)


GENS = [g for g in (d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12) for _ in range(4)]

if __name__ == "__main__":
    run_calc(META, [J(g) for g in GENS])
