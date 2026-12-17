#!/usr/bin/env python3
"""대수-04 「삼각함수의 그래프」(s-trigfn) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 T팀, 2026-12-18).
범위: sin·cos·tan 그래프의 성질(주기·치역·대칭·점근선), y = a sin(bx + c) + d 꼴, 평행이동, 2nπ+θ·−θ·π±θ·π/2±θ, 주기함수, 교점 개수."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import sympy as sp
from stage_common import run_concept, F, plain
from trig_tlib import num, pis, pplain, pacc, jo, coef, TRIG, TRIGD, xshow, xplain, xacc, fval, fexpr, argx, period, M

META = dict(unit="s-trigfn", tag="대수-04", title="삼각함수의 그래프", grade="대수")
BS = [F(1), F(2), F(3), F(4), F(1, 2), F(1, 3), F(2, 3), F(3, 2)]
CS = [F(0), F(1, 6), F(-1, 6), F(1, 3), F(-1, 4), F(1, 2), F(-2, 3)]


def facc(v):
    v = F(v)
    a = [plain(v), num(v)]
    if v.denominator in (2, 4, 5, 8):
        a.append(str(float(v)))
    return list(dict.fromkeys(a))


def f1(r):
    fn = r.choice(["sin", "cos", "tan"])
    p = period(fn, 1)
    return dict(prompt="함수 y = %s x의 주기는 ( )이다." % fn, answer=pplain(p), accept=pacc(p), topic="기본주기")


RNG = [("함수 y = sin x의 최댓값은 ( )이다.", "1", []), ("함수 y = cos x의 최솟값은 ( )이다.", "-1", ["−1"]),
       ("함수 y = sin x의 치역은 {y | ( ) ≤ y ≤ 1}이다.", "-1", ["−1"]), ("함수 y = cos x의 치역은 {y | −1 ≤ y ≤ ( )}이다.", "1", []),
       ("함수 y = tan x의 치역은 ( ) 전체의 집합이다.", "실수", ["실수 전체"]),
       ("함수 y = tan x의 정의역은 x ≠ nπ + ( ) (n은 정수)인 실수 전체의 집합이다.", "π/2", ["[[π/2]]", "-π/2", "−[[π/2]]", "−π/2", "3π/2", "[[3π/2]]"])]


def f2(r):
    if r.random() < 0.3:
        return f1(r)
    p, a, acc = r.choice(RNG)
    return dict(prompt=p, answer=a, accept=acc, topic="치역정의역")


def f16(r):
    fn = r.choice(["sin", "cos"])
    a = r.randint(1, 5)
    b = r.choice([F(1), F(2), F(3), F(4), F(1, 2), F(1, 3)])
    c = r.randint(-3, 3)
    p = period(fn, b)
    ans = a + b + c
    return dict(prompt="함수 y = a %s bx + c (a > 0, b > 0)의 최댓값이 %s, 최솟값이 %s, 주기가 %s일 때, a + b + c = ( )이다." % (fn, num(a + c), num(c - a), pis(p)),
                answer=plain(ans), accept=facc(ans), topic="계수결정")


def f3(r):
    fn = r.choice(["sin", "cos", "tan"])
    ans = "y축" if fn == "cos" else "원점"
    why = {"sin": "sin(−x) = −sin x", "cos": "cos(−x) = cos x", "tan": "tan(−x) = −tan x"}[fn]
    if r.random() < 0.5:
        p = "함수 y = %s x의 그래프는 ( )에 대하여 대칭이다. (원점, x축, y축 중 하나)" % fn   # X r2: 직선 x = π/2 등 다른 대칭축도 맞는 답이 되지 않게
    else:
        p = "모든 실수 x에 대하여 %s이므로 함수 y = %s x의 그래프는 ( )에 대하여 대칭이다.%s" % (why, fn, "" if fn != "tan" else " (단, x ≠ nπ + [[π/2]])")
    return dict(prompt=p, answer=ans, accept=[], topic="대칭")


def f4(r):
    b = r.choice([F(1), F(2), F(3), F(4), F(5), F(6), F(1, 2), F(1, 3), F(1, 4), F(2, 3), F(3, 2)])
    off = F(1, 2) / b
    step = F(1) / b
    if step == 1:
        lead = "nπ"
    elif step.denominator == 1:
        lead = "%dnπ" % step.numerator
    elif step.numerator == 1:
        lead = "[[nπ/%d]]" % step.denominator
    else:
        lead = "[[%dnπ/%d]]" % (step.numerator, step.denominator)
    return dict(prompt="함수 y = tan%s의 그래프의 점근선은 직선 x = %s + ( ) (n은 정수)이다." % (argx(b), lead), answer=pplain(off), accept=pacc(off) + pacc(off - step) + pacc(off + step), topic="점근선")  # 점근선은 주기마다 있어 off ± step 도 정답


def f5(r):
    fn = r.choice(["sin", "cos"])
    a = r.choice([1, 2, 3, -2, -1, 4])
    b = r.choice(BS)
    c = r.choice(CS)
    d = r.randint(-3, 3)
    p = period(fn, b)
    return dict(prompt="함수 y = %s의 주기는 ( )이다." % fexpr(fn, a, b, c, d), answer=pplain(p), accept=pacc(p), topic="주기")


def f6(r):
    fn = r.choice(["sin", "cos"])
    a = r.choice([1, 2, 3, 4, 5, -2, -3, -1])
    b = r.choice(BS)
    c = r.choice(CS)
    d = r.randint(-4, 4)
    mx = r.random() < 0.5
    ans = abs(a) + d if mx else d - abs(a)
    return dict(prompt="함수 y = %s의 %s은 ( )이다." % (fexpr(fn, a, b, c, d), "최댓값" if mx else "최솟값"), answer=plain(ans), accept=facc(ans), topic="최대최소")


def f7(r):
    """최댓값·최솟값의 차 또는 합"""
    fn = r.choice(["sin", "cos"])
    a = r.choice([2, 3, 4, 5, -2, -3, -4, F(1, 2), F(3, 2)])
    b = r.choice(BS)
    d = r.randint(-4, 4)
    k = r.random() < 0.5
    ans = 2 * abs(F(a)) if k else 2 * d
    aa = num(a) if F(a).denominator == 1 else ("−" if a < 0 else "") + "[[%d/%d]]" % (abs(F(a)).numerator, F(a).denominator)
    expr = ("%s%s" % ("" if a == 1 else (M if a == -1 else aa), fn)) + argx(b) + (" + %d" % d if d > 0 else (" − %d" % -d if d < 0 else ""))
    return dict(prompt="함수 y = %s의 최댓값과 최솟값의 %s ( )이다." % (expr, "차는" if k else "합은"), answer=plain(ans), accept=facc(ans), topic="최대최소합차")


def f8(r):
    a = r.choice([1, 2, 3, -1, -2])
    b = r.choice(BS)
    c = r.choice(CS)
    d = r.randint(-3, 3)
    p = period("tan", b)
    return dict(prompt="함수 y = %s의 주기는 ( )이다." % fexpr("tan", a, b, c, d), answer=pplain(p), accept=pacc(p), topic="tan주기")


def f9(r):
    fn = r.choice(["sin", "cos", "tan"])
    b = r.choice([F(1), F(2), F(3), F(4), F(1, 2)])
    c = r.choice([F(1, 3), F(1, 2), F(2, 3), F(1, 4), F(1, 6), F(-1, 3), F(-1, 2), F(-1, 6)])
    sh = -c / b
    return dict(prompt="함수 y = %s의 그래프는 함수 y = %s의 그래프를 x축의 방향으로 ( )만큼 평행이동한 것이다." % (fexpr(fn, 1, b, c), fexpr(fn, 1, b)),
                answer=pplain(sh), accept=pacc(sh) + pacc(sh - period(fn, b)) + pacc(sh + period(fn, b)), topic="평행이동")  # 주기만큼 더 옮겨도 같은 그래프


P1 = [("sin(−θ)", "-sinθ"), ("cos(−θ)", "cosθ"), ("tan(−θ)", "-tanθ"), ("sin(2nπ + θ)", "sinθ"), ("cos(2nπ + θ)", "cosθ"), ("tan(nπ + θ)", "tanθ")]
P2 = [("sin(π + θ)", "-sinθ"), ("cos(π + θ)", "-cosθ"), ("tan(π + θ)", "tanθ"), ("sin(π − θ)", "sinθ"), ("cos(π − θ)", "-cosθ"), ("tan(π − θ)", "-tanθ")]
P3 = [("sin([[π/2]] + θ)", "cosθ"), ("cos([[π/2]] + θ)", "-sinθ"), ("sin([[π/2]] − θ)", "cosθ"), ("cos([[π/2]] − θ)", "sinθ"), ("tan([[π/2]] − θ)", "1/tanθ"), ("tan([[π/2]] + θ)", "-1/tanθ")]


def pfill(pool, topic):
    def g(r):
        e, a = r.choice(pool)
        acc = [a.replace("-", M), a.replace("θ", " θ")]
        if "/" in a:
            acc += ["[[1/tanθ]]" if a[0] != "-" else "−[[1/tanθ]]"]
        tail = " (단, n은 정수)" if "nπ" in e else ""
        return dict(prompt="%s = ( )%s" % (e, tail), answer=a, accept=list(dict.fromkeys(acc)), topic=topic)
    g.__name__ = topic
    return g


f10, f11, f12 = pfill(P1, "성질1"), pfill(P2, "성질2"), pfill(P3, "성질3")


def f13(r):
    while True:
        fn = r.choice(["sin", "cos", "tan"])
        al = r.choice([F(1, 6), F(1, 4), F(1, 3)])
        form = r.choice(["π + α", "π − α", "2π − α", "2π + α", "4π + α", "[[π/2]] + α", "−2π + α"])
        c = {"π + α": 1 + al, "π − α": 1 - al, "2π − α": 2 - al, "2π + α": 2 + al, "4π + α": 4 + al, "−2π + α": -2 + al, "[[π/2]] + α": F(1, 2) + al}[form]
        if fn == "tan" and (2 * c).denominator == 1:
            continue
        v = TRIG(fn, c)
        shown = form.replace("α", pis(al))
        return dict(prompt="%s %s = %s(%s) = ( )" % (fn, ang_(c), fn, shown), answer=xplain(v), accept=xacc(v), topic="성질값")


def ang_(c):
    s = pis(c)
    return "(%s)" % s if s.startswith(M) else s


def f14(r):
    k = r.random()
    if k < 0.3:
        return dict(prompt="함수 f(x)의 정의역에 속하는 모든 x에 대하여 f(x + p) = f(x)를 만족시키는 0이 아닌 상수 p가 존재할 때, 함수 f(x)를 ( )라 한다.",
                    answer="주기함수", accept=[], topic="주기함수")
    if k < 0.5:
        return dict(prompt="f(x + p) = f(x)를 만족시키는 0이 아닌 상수 p 중에서 최소인 양수 p를 함수 f(x)의 ( )라 한다.", answer="주기", accept=[], topic="주기정의")
    p = r.randint(2, 7)
    a = r.randint(1, p)
    n = r.randint(2, 6)
    vv = r.randint(-9, 9)
    x = a + n * p
    return dict(prompt="모든 실수 x에 대하여 f(x + %d) = f(x)이고 f(%d) = %s일 때, f(%d) = ( )이다." % (p, a, num(vv), x), answer=plain(vv), accept=facc(vv), topic="주기값")


KK = [F(1, 2), F(-1, 2), F(1, 3), F(-1, 3), F(2, 3), F(-2, 3), F(3, 4), F(-3, 4), F(1), F(-1)]


def count_sol(fn, b, k, L):
    """0 ≤ x < Lπ 에서 fn(bx) = k 의 해 개수 (정확: u = bx 의 해를 2π 주기 갈래로 센다)"""
    U = float(b * L) * math.pi
    if fn == "sin":
        al = math.asin(float(k))
        bases = {al % (2 * math.pi), (math.pi - al) % (2 * math.pi)}
    else:
        al = math.acos(float(k))
        bases = {al % (2 * math.pi), (2 * math.pi - al) % (2 * math.pi)}
    cnt = 0
    for u0 in bases:
        n = 0
        while u0 + 2 * n * math.pi < U - 1e-9:
            assert abs(u0 + 2 * n * math.pi - U) > 1e-7 and u0 + 2 * n * math.pi > -1e-12
            cnt += 1
            n += 1
    # 수치 검산
    f = (math.sin if fn == "sin" else math.cos)
    N = 99991
    xs = [U * (i + 0.5) / N for i in range(N)]
    if abs(k) < 1:
        num_ = sum(1 for i in range(N - 1) if (f(xs[i]) - float(k)) * (f(xs[i + 1]) - float(k)) < 0) + (1 if (f(0) - float(k)) * (f(xs[0]) - float(k)) < 0 else 0)
        assert num_ == cnt or abs(f(0) - float(k)) < 1e-12, (fn, b, k, L, num_, cnt)
    return cnt


def f15(r):
    while True:
        fn = r.choice(["sin", "cos"])
        b = r.choice([1, 2, 3, 4])
        k = r.choice(KK)
        L = r.choice([F(1), F(2), F(1, 2), F(3, 2)])
        if fn == "cos" and k == 1:      # x = 0 이 교점이 되는 경우는 뺀다
            continue
        cnt = count_sol(fn, b, k, L)
        if cnt:
            break
    return dict(prompt="0 ≤ x < %s에서 함수 y = %s의 그래프와 직선 y = %s의 교점의 개수는 ( )이다." % (pis(L), fexpr(fn, 1, b), num(k)), answer=str(cnt), accept=["%d개" % cnt], topic="교점개수")


# ------------------------------------------------------------------ 서술형
def e1(r):
    fn = r.choice(["sin", "cos"])
    a = r.choice([2, 3, 4, 5])
    b = r.choice([F(2), F(3), F(4), F(1, 2), F(1, 3)])
    c = r.choice([F(1, 6), F(-1, 3), F(1, 4), F(1, 2)])
    d = r.randint(-3, 3)
    p = period(fn, b)
    e = fexpr(fn, a, b, c, d)
    return dict(prompt="함수 y = %s의 주기, 최댓값, 최솟값을 구하고, 그렇게 되는 이유를 설명하시오." % e,
                model="%s의 주기는 2π이므로 %s의 값은 x가 2π ÷ %s = %s만큼 늘어날 때마다 반복된다. 따라서 주기 %s. −1 ≤ %s ≤ 1이므로 %d ≤ %s ≤ %d, 최댓값 %d, 최솟값 %d." % (
                    "y = " + fn + " x", fn + argx(b, c), num(b), pplain(p), pplain(p), fn + argx(b, c), d - a, e, d + a, d + a, d - a),
                keyPoints=["주기 %s" % pplain(p), "최댓값 %d" % (d + a), "최솟값 %d" % (d - a)],
                rubric=[{"text": "주기 %s (y = %s x의 주기 2π를 %s 나눔)" % (pplain(p), fn, jo(num(b), "으로")), "points": 2},
                        {"text": "−1 ≤ %s ≤ 1을 이용함(그래프로 설명해도 인정)" % (fn + argx(b, c)), "points": 1},
                        {"text": "최댓값 %d, 최솟값 %d" % (d + a, d - a), "points": 2}])


PROP = [("sin(π + θ) = −sinθ, cos(π + θ) = −cosθ", "원점", "(−cosθ, −sinθ)"),
        ("sin(π − θ) = sinθ, cos(π − θ) = −cosθ", "y축", "(−cosθ, sinθ)"),
        ("sin(−θ) = −sinθ, cos(−θ) = cosθ", "x축", "(cosθ, −sinθ)"),
        ("sin([[π/2]] − θ) = cosθ, cos([[π/2]] − θ) = sinθ", "직선 y = x", "(sinθ, cosθ)")]


def tailv(fn, ang, al, c, v):
    if ang == "−θ":
        return "%s(−%s) = %s%s %s = %s" % (fn, pis(al), M if fn == "sin" else "", fn, pis(al), xplain(v))
    return "%s %s = %s(%s) = %s" % (fn, ang_(c), fn, ang.replace("θ", pis(al)), xplain(v))


def e2(r):
    st, sym, q = r.choice(PROP)
    ang = st.split("(")[1].split(")")[0]
    fn = r.choice(["sin", "cos"])
    al = r.choice([F(1, 6), F(1, 4), F(1, 3)])
    c = {"π + θ": 1 + al, "π − θ": 1 - al, "−θ": -al, "[[π/2]] − θ": F(1, 2) - al}[ang]
    v = TRIG(fn, c)
    return dict(prompt="단위원을 이용하여 %s임을 설명하고, 이를 이용하여 %s %s의 값을 구하시오." % (st, fn, ang_(c)),
                model="단위원 위의 점 P(cosθ, sinθ)에 대하여 각 %s를 나타내는 동경과 단위원의 교점 Q는 점 P와 %s에 대하여 대칭이므로 Q%s. 따라서 %s. "
                      "%s." % (ang, sym, q, st, tailv(fn, ang, al, c, v)),
                keyPoints=["P(cosθ, sinθ)", "%s에 대하여 대칭 → Q%s" % (sym, q), "%s %s = %s" % (fn, ang_(c), xplain(v))],
                rubric=[{"text": "단위원 위의 점 P(cosθ, sinθ)를 잡음", "points": 1},
                        {"text": "각 %s의 동경과 단위원의 교점이 P와 %s에 대하여 대칭이고 좌표가 %s임을 보임" % (ang, sym, q), "points": 2},
                        {"text": "%s %s = %s" % (fn, ang_(c), xplain(v)), "points": 2}])


def acute(fn, d):
    d %= 360
    v = math.sin(math.radians(d)) if fn == "sin" else math.cos(math.radians(d))
    return (1 if v > 0 else -1), round(math.degrees(math.asin(abs(v))))


def e3(r):
    import itertools
    while True:
        ds = r.sample([x for x in range(95, 355, 5) if x % 90 and x % 45], 3)
        fns = [r.choice(["sin", "cos"]) for _ in range(3)]
        vals = [math.sin(math.radians(d)) if f == "sin" else math.cos(math.radians(d)) for f, d in zip(fns, ds)]
        if min(abs(x - y) for x, y in itertools.combinations(vals, 2)) > 0.04:
            break
    lab = "abc"
    order = sorted(range(3), key=lambda i: vals[i])
    ans = " < ".join(lab[i] for i in order)
    red = []
    for i in range(3):
        sg, e = acute(fns[i], ds[i])
        red.append("%s = %ssin %d°" % (lab[i], "" if sg > 0 else "−", e))
    defs = ", ".join("%s = %s %d°" % (lab[i], fns[i], ds[i]) for i in range(3))
    return dict(prompt="세 수 %s의 대소를 비교하고, 그 이유를 설명하시오." % defs,
                model="삼각함수의 성질을 이용하여 0°와 90° 사이의 사인값으로 나타내면 %s. 0° ≤ x ≤ 90°에서 y = sin x는 증가하므로 %s." % (", ".join(red), ans),
                keyPoints=red + [ans],
                rubric=[{"text": "세 수를 같은 함수(예각의 사인 또는 코사인)로 바르게 바꿈: %s" % ", ".join(red), "points": 2},
                        {"text": "그래프에서 증가·감소를 이용해 비교함(그래프를 그려 설명해도 인정)", "points": 1},
                        {"text": "%s" % ans, "points": 2}])


if __name__ == "__main__":
    run_concept(META, [f2, f3, f4, f5, f6, f7, f8, f16, f9, f10, f11, f12, f13, f14, f15], [e1, e2, e3])
