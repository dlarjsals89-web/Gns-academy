#!/usr/bin/env python3
"""대수-03 「삼각함수」(s-trig) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 T팀, 2026-12-18).
범위: 일반각·호도법, 부채꼴의 호·넓이, 삼각함수의 정의(동경·단위원), 사분면별 부호, sin²+cos²=1·tan=sin/cos. 그래프는 넣지 않는다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import sympy as sp
from stage_common import run_concept, F, fs, plain
from trig_tlib import num, pis, pplain, pacc, jo, QN, TRIG, TRIGD, xshow, xplain, xacc, fval

META = dict(unit="s-trig", tag="대수-03", title="삼각함수", grade="대수")
TRIP = [(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17), (7, 24, 25), (24, 7, 25)]
SG = {1: (1, 1, 1), 2: (1, -1, -1), 3: (-1, -1, 1), 4: (-1, 1, -1)}
RANGE = {1: "0 < θ < [[π/2]]", 2: "[[π/2]] < θ < π", 3: "π < θ < [[3π/2]]", 4: "[[3π/2]] < θ < 2π"}


def quad(d):
    d %= 360
    assert d % 90
    return int(d // 90) + 1


def par(n):
    return "(%s)" % num(n) if n < 0 else num(n)


def b1(r):
    while True:
        d = r.choice([x for x in range(-1080, 1500, 10) if x % 90 and abs(x) > 360])
        n, a = divmod(d, 360)
        if a:
            break
    assert d == 360 * n + a and 0 <= a < 360
    if r.random() < 0.6:
        return dict(prompt="%s°를 360° × n + α° (n은 정수, 0° ≤ α < 360°) 꼴로 나타내면 α = ( )이다." % num(d), answer=str(a), accept=["%d°" % a],
                    topic="일반각α", why="%s° = 360° × %s + %d°" % (num(d), par(n), a))
    return dict(prompt="%s° = 360° × ( ) + %d°이다." % (num(d), a), answer=plain(n), accept=[num(n)] if n < 0 else [], topic="일반각n",
                why="%s° = 360° × %s + %d°" % (num(d), par(n), a))


def b2(r):
    d = r.choice([x for x in range(-1000, 1500, 5) if x % 90 and abs(x) > 90])
    q = quad(d)
    return dict(prompt="%s°는 제( )사분면의 각이다." % num(d), answer=str(q), accept=["제%d사분면" % q], topic="사분면",
                why="%s° = 360° × n + %d°" % (num(d), d % 360))


DEF = [("반지름의 길이가 r인 원에서 길이가 r인 호에 대한 중심각의 크기를 각의 단위로 정한 것을 ( )이라 한다.", "1라디안", ["1 라디안", "1rad", "1 rad"]),
       ("각의 크기를 라디안을 단위로 하여 나타내는 방법을 ( )이라 한다.", "호도법", []),
       ("1라디안 = ( )°", "180/π", ["[[180/π]]", "180°/π", "약 57°"]),
       ("1° = ( )라디안", "π/180", ["[[π/180]]"]),
       ("180° = ( )라디안", "π", ["π라디안"]),
       ("360° = ( )라디안", "2π", []),
       ("각의 크기를 도(°)를 단위로 하여 나타내는 방법을 ( )이라 한다.", "육십분법", ["60분법"])]


def b3(r):
    p, a, acc = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=acc, topic="호도법정의")


def b4(r):
    d = r.choice([x for x in range(-360, 721, 15) if x and x % 180])
    c = F(d, 180)
    return dict(prompt="%s° = ( )라디안" % num(d), answer=pplain(c), accept=pacc(c), topic="도→라디안")


def b5(r):
    c = r.choice([F(k, 12) for k in range(-24, 49) if k and k % 12])
    return dict(prompt="%s = ( )°" % pis(c), answer=plain(c * 180), accept=list(dict.fromkeys([num(c * 180), plain(c * 180) + "°", num(c * 180) + "°"])), topic="라디안→도")


def b6(r):
    if r.random() < 0.25:
        return dict(prompt="반지름의 길이가 r, 중심각의 크기가 θ(라디안)인 부채꼴의 호의 길이를 l이라 하면 l = ( )이다.", answer="rθ", accept=["θr", "r×θ"], topic="호공식")
    rr = r.randint(2, 12)
    c = r.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(5, 6), F(5, 4), F(4, 3), F(3, 2)])
    l = rr * c
    return dict(prompt="반지름의 길이가 %d, 중심각의 크기가 %s인 부채꼴의 호의 길이는 ( )이다." % (rr, pis(c)), answer=pplain(l), accept=pacc(l), topic="호값")


def b7(r):
    if r.random() < 0.25:
        return dict(prompt="반지름의 길이가 r, 호의 길이가 l인 부채꼴의 넓이 S는 S = [[1/2]]( )이다.", answer="rl", accept=["lr", "r×l"], topic="넓이공식")
    rr = r.randint(2, 12)
    if r.random() < 0.5:
        c = r.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(5, 6), F(4, 3), F(3, 2)])
        S = rr * rr * c / 2
        return dict(prompt="반지름의 길이가 %d, 중심각의 크기가 %s인 부채꼴의 넓이는 ( )이다." % (rr, pis(c)), answer=pplain(S), accept=pacc(S), topic="넓이값θ")
    l = r.choice([F(k, 1) for k in range(2, 13)] + [F(k, 2) for k in (1, 3, 5)])
    S = rr * l / 2
    return dict(prompt="반지름의 길이가 %d, 호의 길이가 %sπ인 부채꼴의 넓이는 ( )이다." % (rr, "" if l == 1 else ("[[%d/%d]]" % (l.numerator, l.denominator) if l.denominator > 1 else str(l.numerator))),
                answer=pplain(S), accept=pacc(S), topic="넓이값l")


def b8(r):
    fn = r.choice(["sinθ", "cosθ", "tanθ"])
    if r.random() < 0.4:
        ans = {"sinθ": "y", "cosθ": "x", "tanθ": "y/x"}[fn]
        return dict(prompt="단위원 위의 점 P(x, y)에 대하여 동경 OP가 나타내는 각의 크기를 θ라 하면 %s = ( )이다.%s" % (fn, " (단, x ≠ 0)" if fn == "tanθ" else ""),
                    answer=ans, accept=["[[y/x]]"] if fn == "tanθ" else [], topic="정의공식단위원")
    ans = {"sinθ": "y/r", "cosθ": "x/r", "tanθ": "y/x"}[fn]
    p = "원점 O를 중심으로 하고 반지름의 길이가 r인 원 위의 점 P(x, y)에 대하여 동경 OP가 나타내는 각의 크기를 θ라 하면 %s = ( )이다.%s" % (
        fn, " (단, x ≠ 0)" if fn == "tanθ" else "")
    return dict(prompt=p, answer=ans, accept=["[[%s]]" % ans], topic="정의공식")


def b9(r):
    a, b, h = r.choice(TRIP)
    k = r.choice([1, 1, 2])
    a *= r.choice([1, -1]) * k; b *= r.choice([1, -1]) * k
    fn = r.choice(["sinθ", "cosθ", "tanθ"])
    v = {"sinθ": F(b, h * k), "cosθ": F(a, h * k), "tanθ": F(b, a)}[fn]
    return dict(prompt="원점 O와 점 P(%s, %s)에 대하여 동경 OP가 나타내는 각의 크기를 θ라 하면 %s = ( )이다." % (num(a), num(b), fn),
                answer=plain(v), accept=[num(v)] + ([str(float(v))] if v.denominator in (2, 4, 5, 8, 10, 20, 25) else []), topic="정의값")


UANG = [F(k, 6) for k in range(1, 12) if k % 3] + [F(k, 4) for k in (1, 3, 5, 7)]


def b10(r):
    c = r.choice(UANG)
    sv, cv = TRIG("sin", c), TRIG("cos", c)
    if r.random() < 0.5:
        return dict(prompt="단위원과 각 %s를 나타내는 동경의 교점 P의 좌표는 (%s, ( ))이다." % (pis(c), xshow(cv)), answer=xplain(sv), accept=xacc(sv), topic="단위원y")
    return dict(prompt="단위원과 각 %s를 나타내는 동경의 교점 P의 좌표는 (( ), %s)이다." % (pis(c), xshow(sv)), answer=xplain(cv), accept=xacc(cv), topic="단위원x")


EXP = {"sinθ": lambda s, c, t: s, "cosθ": lambda s, c, t: c, "tanθ": lambda s, c, t: t, "sinθ cosθ": lambda s, c, t: s * c,
       "sinθ tanθ": lambda s, c, t: s * t, "cosθ tanθ": lambda s, c, t: c * t}


def b11(r):
    q = r.randint(1, 4)
    e = r.choice(list(EXP))
    sg = EXP[e](*SG[q])
    return dict(prompt="θ가 제%d사분면의 각일 때, %s ( ) 0이다. (부등호 >, < 중 하나)" % (q, e), answer=">" if sg > 0 else "<", accept=[], topic="부호")


def b12(r):
    while True:
        q = r.randint(1, 4)
        e1, e2 = r.sample(list(EXP), 2)
        s1, s2 = EXP[e1](*SG[q]), EXP[e2](*SG[q])
        if [x for x in range(1, 5) if EXP[e1](*SG[x]) == s1 and EXP[e2](*SG[x]) == s2] == [q]:
            break
    return dict(prompt="%s %s 0, %s %s 0인 θ는 제( )사분면의 각이다." % (e1, ">" if s1 > 0 else "<", e2, ">" if s2 > 0 else "<"), answer=str(q),
                accept=["제%d사분면" % q], topic="부호→사분면")


REL = [("sin^2 θ + cos^2 θ = ( )", "1", []),
       ("sin^2 θ = 1 − ( )", "cos^2 θ", ["cos²θ", "cos^2θ"]),
       ("cos^2 θ = 1 − ( )", "sin^2 θ", ["sin²θ", "sin^2θ"]),
       ("(sinθ + cosθ)^2 = 1 + ( )", "2sinθ cosθ", ["2sinθcosθ", "2 sinθ cosθ", "2cosθ sinθ"]),
       ("(sinθ − cosθ)^2 = 1 − ( )", "2sinθ cosθ", ["2sinθcosθ", "2 sinθ cosθ", "2cosθ sinθ"]),
       ("tanθ = [[sinθ/cosθ]]이므로 sinθ = ( ) × cosθ", "tanθ", []),
       ("tanθ = [[sinθ/cosθ]]이므로 sinθ = tanθ × ( )", "cosθ", [])]


def b13(r):
    p, a, acc = r.choice(REL)
    return dict(prompt=p + "이다. (단, 분모는 0이 아니다.)" if "[[" in p else p + "이다.", answer=a, accept=acc, topic="관계공식")


def b14(r):
    q = r.randint(1, 4)
    kind = r.choice(["sin", "cos", "tan"])
    while True:
        if kind == "tan":
            a, b, h = r.choice(TRIP)
            v = F(b, a)
        else:
            v = r.choice([F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(2, 5), F(3, 5), F(4, 5), F(5, 13), F(12, 13), F(8, 17)])
        break
    s, c, t = SG[q]
    if kind == "sin":
        sv = s * v
        cv = c * sp.sqrt(1 - sp.Rational(v.numerator, v.denominator) ** 2)
        given, ask, ans = "sinθ = %s" % num(sv), "cosθ", cv
    elif kind == "cos":
        cv = c * v
        sv_ = s * sp.sqrt(1 - sp.Rational(v.numerator, v.denominator) ** 2)
        given, ask, ans = "cosθ = %s" % num(cv), r.choice(["sinθ", "tanθ"]), None
        ans = sv_ if ask == "sinθ" else sp.nsimplify(sv_ / sp.Rational(cv.numerator, cv.denominator))
    else:
        tv = t * v
        cos_ = c / sp.sqrt(1 + sp.Rational(v.numerator, v.denominator) ** 2)
        given, ask = "tanθ = %s" % num(tv), r.choice(["sinθ", "cosθ"])
        ans = sp.nsimplify(cos_ * sp.Rational(tv.numerator, tv.denominator)) if ask == "sinθ" else sp.nsimplify(cos_)
    return dict(prompt="θ가 제%d사분면의 각이고 %s일 때, %s = ( )이다." % (q, given, ask), answer=xplain(ans), accept=xacc(ans), topic="관계값")


def b15(r):
    if r.random() < 0.6:
        k = r.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(-1, 2), F(-1, 3), F(4, 3), F(5, 4), F(-2, 3), F(6, 5), F(1, 5)])
        sc = (k * k - 1) / 2
        return dict(prompt="sinθ + cosθ = %s일 때, sinθ cosθ = ( )이다." % num(k), answer=plain(sc), accept=[num(sc)], topic="합→곱")
    k = r.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(-1, 2), F(-1, 3), F(-1, 4), F(-2, 5)])
    sc = (1 - k * k) / 2
    return dict(prompt="sinθ − cosθ = %s일 때, sinθ cosθ = ( )이다." % num(k), answer=plain(sc), accept=[num(sc)], topic="차→곱")


# ------------------------------------------------------------------ 서술형
def e1(r):
    if r.random() < 0.5:
        d = r.choice([x for x in range(-330, 721, 15) if x and x % 90])
        c = F(d, 180)
        return dict(prompt="1라디안의 뜻을 쓰고, %s°를 호도법으로 나타내시오." % num(d),
                    model="반지름의 길이가 r인 원에서 길이가 r인 호에 대한 중심각의 크기가 1라디안이다. 180° = π(라디안)이므로 %s° = %s × [[π/180]] = %s." % (num(d), num(d), pplain(c)),
                    keyPoints=["반지름과 같은 길이의 호에 대한 중심각", "%s° = %s" % (num(d), pplain(c))],
                    rubric=[{"text": "1라디안: 반지름의 길이와 같은 길이의 호에 대한 중심각의 크기라고 씀 (그림으로 설명해도 인정)", "points": 3},
                            {"text": "%s° = %s" % (num(d), pplain(c)), "points": 2}])
    d = r.choice([x for x in range(-1000, 1500, 5) if x % 90 and abs(x) > 360])
    n, a = divmod(d, 360)
    q = quad(d)
    return dict(prompt="%s°를 나타내는 동경의 일반각을 360° × n + α° (n은 정수, 0° ≤ α < 360°) 꼴로 쓰고, 이 동경은 제몇사분면에 있는지 이유와 함께 쓰시오." % num(d),
                model="%s° = 360° × %s + %d°이므로 일반각은 360° × n + %d° (n은 정수). %d°는 %d°와 %d° 사이의 각이므로 제%d사분면." % (
                    num(d), par(n), a, a, a, 90 * (q - 1), 90 * q, q),
                keyPoints=["360° × n + %d°" % a, "제%d사분면" % q],
                rubric=[{"text": "일반각 360° × n + %d° (n은 정수)" % a, "points": 3}, {"text": "%d°가 %d°와 %d° 사이에 있으므로 제%d사분면" % (a, 90 * (q - 1), 90 * q, q), "points": 2}])


def e2(r):
    rr = r.randint(2, 12)
    c = r.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(5, 6), F(4, 3), F(3, 2)])
    S, l = rr * rr * c / 2, rr * c
    return dict(prompt="반지름의 길이가 r, 중심각의 크기가 θ(라디안)인 부채꼴의 넓이가 S = [[1/2]]r^2θ임을 설명하고, r = %d, θ = %s일 때 이 부채꼴의 호의 길이와 넓이를 구하시오." % (rr, pis(c)),
                model="부채꼴의 넓이는 중심각의 크기에 정비례하므로 S : πr^2 = θ : 2π, 즉 S = [[1/2]]r^2θ. 호의 길이 l = rθ = %s, 넓이 S = [[1/2]] × %d^2 × %s = %s." % (
                    pplain(l), rr, pis(c), pplain(S)),
                keyPoints=["S : πr^2 = θ : 2π", "l = %s" % pplain(l), "S = %s" % pplain(S)],
                rubric=[{"text": "넓이가 중심각에 정비례함(S : πr^2 = θ : 2π)을 이용해 S = [[1/2]]r^2θ를 설명함", "points": 2},
                        {"text": "호의 길이 %s" % pplain(l), "points": 1}, {"text": "넓이 %s" % pplain(S), "points": 2}])


def e3(r):
    a, b, h = r.choice(TRIP)
    q = r.randint(1, 4)
    s, c, t = SG[q]
    sv, cv = s * F(b, h), c * F(a, h)
    if r.random() < 0.5:
        given, ask, ans = "sinθ = %s" % num(sv), "cosθ", cv
    else:
        given, ask, ans = "cosθ = %s" % num(cv), "sinθ", sv
    return dict(prompt="삼각함수의 정의를 이용하여 sin^2 θ + cos^2 θ = 1임을 보이고, θ가 제%d사분면의 각이고 %s일 때 %s의 값을 구하시오." % (q, given, ask),
                model="원 x^2 + y^2 = r^2 위의 점 P(x, y)에 대하여 sinθ = [[y/r]], cosθ = [[x/r]]이므로 sin^2 θ + cos^2 θ = [[x^2 + y^2/r^2]] = [[r^2/r^2]] = 1. "
                      "%s = 1 − %s = %s이고 제%d사분면에서 %s %s 0이므로 %s = %s." % (
                          ask.replace("θ", "^2 θ"), plain((sv if ask == "cosθ" else cv) ** 2), plain(ans * ans), q, ask, ">" if ans > 0 else "<", ask, plain(ans)),
                keyPoints=["x^2 + y^2 = r^2", "%s = %s" % (ask.replace("θ", "^2 θ"), plain(ans * ans)), "%s = %s" % (ask, plain(ans))],
                rubric=[{"text": "sinθ = [[y/r]], cosθ = [[x/r]]와 x^2 + y^2 = r^2을 이용해 sin^2 θ + cos^2 θ = 1을 보임", "points": 2},
                        {"text": "%s = %s" % (ask.replace("θ", "^2 θ"), plain(ans * ans)), "points": 1},
                        {"text": "제%d사분면에서 부호를 판단하여 %s = %s" % (q, ask, plain(ans)), "points": 2}])


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
