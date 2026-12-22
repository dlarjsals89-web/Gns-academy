#!/usr/bin/env python3
"""미적1-07 「부정적분」(c1-indef) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 문제 검수팀 미적1팀, 2026-12-22).
범위(2022 개정 미적분Ⅰ): 부정적분의 뜻, 적분상수, 다항함수의 부정적분 공식과 성질(실수배·합·차), 미분과 적분의 관계, 조건으로 적분상수 정하기.
정적분은 다음 단원(c1-int)이므로 쓰지 않는다. 정답은 Fraction 으로 계산하고 '미분하면 원래 식'·sympy 적분으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1sub_lib import *
from stage_common import run_concept

META = dict(unit="c1-indef", tag="미적1-07", title="부정적분", grade="미적분1")
DX = "[[d/dx]]"


def chk(Fc, fc):
    """Fc 가 fc 의 부정적분인지: 미분 + sympy 적분 두 가지로 확인"""
    assert der(Fc) == [F(x) for x in fc] or (not any(fc) and not any(der(Fc)))
    assert sp.expand(sp.integrate(sx(fc), SX) + sx(Fc).subs(SX, 0) - sx(Fc)) == 0


def nice_F(r, deg=3):
    """정수 계수 다항식 F (상수항 0) — 미분한 것이 문제의 피적분함수"""
    while True:
        c = [0, r.randint(-5, 5), r.randint(-4, 4), r.choice([1, 1, 2, -1])][:deg + 1]
        if deg == 2:
            c = [0, r.randint(-5, 5), r.choice([1, 2, 3, -1, -2])]
        if sum(1 for x in c if x) >= 2:
            return P(*c)


def f1(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="F'(x) = f(x)일 때, F(x)를 f(x)의 ( )이라 한다.", answer="부정적분", accept=[], topic="부정적분의 뜻")
    if k == 1:
        return dict(prompt="∫ f(x) dx = F(x) + C에서 상수 C를 ( )라 한다.", answer="적분상수", accept=["적분 상수"], topic="적분상수")
    return dict(prompt="함수 f(x)의 부정적분을 구하는 것을 f(x)를 ( )한다고 한다.", answer="적분", accept=[], topic="적분")


def f2(r):
    n = r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9])
    chk(P(*([0] * (n + 1) + [F(1, n + 1)])), P(*([0] * n + [1])))
    return dict(prompt="∫ %s dx = [[1/( )]]x^%d + C" % ("x" if n == 1 else "x^%d" % n, n + 1), answer=str(n + 1), accept=[], topic="x^n의 부정적분")


def f3(r):
    k = r.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 12, -2, -3, -4, -5, -7])
    chk(P(0, k), P(k))
    a, ac = pacc(P(0, k))
    return dict(prompt="∫ %s dx = ( ) + C" % (nn(k) if k > 0 else "(%s)" % nn(k)), answer=a, accept=ac, topic="상수의 부정적분")


def f4(r):
    n = r.choice([1, 2, 3]); c = r.choice([1, 2, 3, -1, -2])
    Fc = P(*([0] * (n + 1) + [c])); fc = der(Fc)
    chk(Fc, fc)
    a, ac = pacc(Fc)
    return dict(prompt="∫ %s dx = ( ) + C" % (pstr(fc) if fc[-1] > 0 else "(%s)" % pstr(fc)), answer=a, accept=ac, topic="단항식의 부정적분")


def f5(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="%s∫ f(x) dx = ( )" % DX, answer="f(x)", accept=["f (x)"], topic="미분과 적분의 관계")
    if k == 1:
        return dict(prompt="∫ {%sf(x)} dx = f(x) + ( )" % DX, answer="C", accept=["적분상수", "c"], topic="미분과 적분의 관계")
    return dict(prompt="∫ f'(x) dx = ( ) + C", answer="f(x)", accept=["f (x)"], topic="미분과 적분의 관계")


def f6(r):
    k = r.randrange(3)
    if k == 0:
        return dict(prompt="k가 0이 아닌 상수일 때, ∫ kf(x) dx = ( )∫ f(x) dx", answer="k", accept=[], topic="부정적분의 성질")
    if k == 1:
        return dict(prompt="∫ {f(x) + g(x)} dx = ∫ f(x) dx + ( )", answer="∫ g(x) dx", accept=["∫g(x)dx", "∫ g(x)dx"], topic="부정적분의 성질")
    return dict(prompt="∫ {f(x) − g(x)} dx = ∫ f(x) dx ( ) ∫ g(x) dx (기호)", answer="−", accept=["-", "ㅡ"], topic="부정적분의 성질")


def f7(r):
    b = r.choice([x for x in range(-7, 8) if x != 0]); a = r.choice([2, 4, 6])
    Fc = P(0, b, a // 2); chk(Fc, P(b, a))
    ans, ac = pacc(P(0, b))
    lead = "x^2" if a == 2 else "%dx^2" % (a // 2)
    return dict(prompt="∫ (%s) dx = %s + ( ) + C" % (pstr(P(b, a)), lead), answer=ans, accept=ac + ["+ " + ans if b > 0 else ans], topic="일차식의 부정적분")


def f8(r):
    Fc = nice_F(r); fc = der(Fc)
    chk(Fc, fc)
    a, ac = pacc(Fc)
    return dict(prompt="∫ (%s) dx = ( ) + C" % pstr(fc), answer=a, accept=ac, topic="다항함수의 부정적분", wide=True)


def f9(r):
    b = r.randint(-5, 5); c = r.randint(-5, 6); t = r.choice([1, 2, -1, 3])
    Fc = P(c, b, 1); chk(Fc, P(b, 2))
    return dict(prompt="f'(x) = %s이고 f(0) = %s이면 f(%s) = ( )이다." % (pstr(P(b, 2)), nn(c), nn(t)), answer=plain(ev(Fc, t)), accept=acc(ev(Fc, t)), topic="적분상수 정하기")


def f10(r):
    Fc = P(0, 0, r.randint(-4, 4), r.choice([1, 2])); t = r.choice([1, 2, -1])
    while Fc[2] == 0:
        Fc = P(0, 0, r.randint(-4, 4), r.choice([1, 2]))
    f = der(Fc)
    chk(Fc, f)
    return dict(prompt="∫ f(x) dx = %s + C이면 f(%s) = ( )이다." % (pstr(Fc), nn(t)), answer=plain(ev(f, t)), accept=acc(ev(f, t)), topic="부정적분에서 함수 구하기")


def f11(r):
    a = r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9])
    fc = mul(P(a, 1), P(-a, 1)); Fc = integ(fc)
    chk(Fc, fc)
    assert Fc[1] == -a * a
    return dict(prompt="∫ (x + %d)(x − %d) dx = [[1/3]]x^3 − ( )x + C" % (a, a), answer=str(a * a), accept=[], topic="전개한 뒤 적분")


def f12(r):
    if r.random() < 0.5:
        return dict(prompt="F(x), G(x)가 모두 f(x)의 부정적분이면 F(x) − G(x)는 ( )이다.", answer="상수", accept=["상수함수", "상수 C", "C"], topic="부정적분과 상수")
    k = r.choice([1, 2, 3, 5]); c1, c2 = r.sample(range(-5, 8), 2)
    return dict(prompt="x^2 %s %d, x^2 %s %d는 모두 ( )의 부정적분이다." % ("+" if c1 > 0 else "−", abs(c1) or k, "+" if c2 > 0 else "−", abs(c2) or k + 1), answer="2x", accept=[], topic="부정적분의 뜻")


def f13(r):
    b = r.randint(-5, 5); t = r.choice([1, 2, 3, -1, -2])
    g = P(0, b, 1)
    while b == 0:
        b = r.randint(-5, 5); g = P(0, b, 1)
    assert sp.diff(sp.integrate(sx(g), SX), SX).subs(SX, t) == ev(g, t)
    return dict(prompt="f(x) = %s∫ (%s) dx이면 f(%s) = ( )이다." % (DX, pstr(g), nn(t)), answer=plain(ev(g, t)), accept=acc(ev(g, t)), topic="적분한 뒤 미분")


def f14(r):
    b = r.choice([x for x in range(-5, 6) if x != 0]); c = r.randint(-5, 6); t = r.choice([1, 2, -1])
    g = P(0, b, 1); f = add(g, P(c))
    assert der(f) == der(g) and ev(f, 0) == c
    return dict(prompt="f(x) = ∫ {%s(%s)} dx이고 f(0) = %s이면 f(%s) = ( )이다." % (DX, pstr(g), nn(c), nn(t)), answer=plain(ev(f, t)), accept=acc(ev(f, t)), topic="미분한 뒤 적분")


def f15(r):
    a = r.choice([1, 2, 3, 4, 5, 6, 7, -1, -2, -3, -4, -5, -6])
    assert sp.cancel((SX ** 2 - a * a) / (SX - a)) == SX + a
    chk(P(0, a, F(1, 2)), P(a, 1))
    den = lin("x", a)
    return dict(prompt="∫ [[x^2/%s]] dx − ∫ [[%d/%s]] dx = [[1/2]]x^2 + ( )x + C" % (den, a * a, den), answer=str(a), accept=acc(a), topic="분모가 같은 두 적분")


# ------------------------------------------------------------------ 서술형
def e1(r):
    b = r.choice([x for x in range(-5, 6) if x != 0]); a = r.choice([1, 1, 2, 3])
    g = P(0, b, a)
    prompt = "f(x) = %s일 때, %s∫ f(x) dx와 ∫ {%sf(x)} dx를 각각 구하고, 두 결과가 어떻게 다른지 설명하시오." % (pstr(g), DX, DX)
    Fc = integ(g)
    chk(Fc, g)
    model = ("∫ f(x) dx = %s + C이므로 %s∫ f(x) dx = %s.\n%sf(x) = %s이므로 ∫ {%sf(x)} dx = ∫ (%s) dx = %s + C.\n"
             "적분한 뒤 미분하면 원래 함수 f(x)가 되지만, 미분한 뒤 적분하면 적분상수 C가 붙어 f(x) + C가 된다."
             % (pstr(Fc), DX, pstr(g), DX, pstr(der(g)), DX, pstr(der(g)), pstr(g)))
    return dict(prompt=prompt, model=model, keyPoints=["%s∫ f(x) dx = %s" % (DX, pstr(g)), "∫ {%sf(x)} dx = %s + C" % (DX, pstr(g)), "적분상수의 차이"],
                rubric=[{"text": "%s∫ f(x) dx = %s" % (DX, pstr(g)), "points": 2}, {"text": "∫ {%sf(x)} dx = %s + C" % (DX, pstr(g)), "points": 2},
                        {"text": "미분한 뒤 적분하면 적분상수 C가 붙는다는 차이를 설명", "points": 1}], h=54)


def e2(r):
    while True:
        Fc = nice_F(r); k = r.choice([1, -1, 2]); v = r.randint(-6, 8)
        C = v - ev(Fc, k)
        if C != 0 and abs(C) <= 12:
            break
    fc = der(Fc); f = add(Fc, P(C))
    chk(Fc, fc)
    assert ev(f, k) == v and der(f) == fc
    prompt = "함수 f(x)에 대하여 f'(x) = %s이고 f(%s) = %s일 때, f(x)를 구하는 과정을 쓰시오." % (pstr(fc), nn(k), nn(v))
    model = "f(x) = ∫ (%s) dx = %s + C.\nf(%s) = %s이므로 %s.\n따라서 f(x) = %s." % (pstr(fc), pstr(Fc), nn(k), nn(v), eqc(ev(Fc, k), v, C), pstr(f))
    return dict(prompt=prompt, model=model, keyPoints=["f(x) = %s + C" % pstr(Fc), "C = %s" % nn(C), "f(x) = %s" % pstr(f)],
                rubric=[{"text": "f(x) = %s + C" % pstr(Fc), "points": 2}, {"text": "f(%s) = %s에서 C = %s" % (nn(k), nn(v), nn(C)), "points": 2}, {"text": "f(x) = %s" % pstr(f), "points": 1}], h=50)


def e3(r):
    while True:
        b = r.choice([x for x in range(-4, 5) if x != 0]); a = r.choice([1, 2])
        p0 = r.choice([1, -1, 2]); q0 = r.randint(-5, 7); t = r.choice([x for x in (0, 1, 2, 3, -1, -2) if x != p0])
        Fc = P(0, b, 0, a)                         # ax^3 + bx
        C = q0 - ev(Fc, p0)
        if C != 0:
            break
    fc = der(Fc); f = add(Fc, P(C))
    chk(Fc, fc)
    prompt = "곡선 y = f(x) 위의 임의의 점 (x, f(x))에서의 접선의 기울기가 %s이고, 이 곡선이 점 (%s, %s) 지날 때, f(%s)의 값을 구하는 과정을 쓰시오." % (
        pstr(fc), nn(p0), nn(q0) + ")" + jo(nn(q0), "를", "을")[len(nn(q0)):], nn(t))
    prompt = prompt.replace("(%s, %s) 지날" % (nn(p0), nn(q0) + ")" + jo(nn(q0), "를", "을")[len(nn(q0)):]), "(%s, %s 지날" % (nn(p0), nn(q0) + ")" + jo(nn(q0), "를", "을")[len(nn(q0)):]))
    model = "접선의 기울기가 f'(x)이므로 f'(x) = %s, f(x) = %s + C.\n곡선이 점 (%s, %s)을 지나므로 f(%s) = %s에서 %s.\n따라서 f(x) = %s이고 f(%s) = %s." % (
        pstr(fc), pstr(Fc), nn(p0), nn(q0), nn(p0), nn(q0), eqc(ev(Fc, p0), q0, C), pstr(f), nn(t), nn(ev(f, t)))
    model = model.replace("(%s, %s)을" % (nn(p0), nn(q0)), "(%s, %s)" % (nn(p0), nn(q0)) + jo(nn(q0), "를", "을")[len(nn(q0)):])
    return dict(prompt=prompt, model=model, keyPoints=["f'(x) = %s" % pstr(fc), "C = %s" % nn(C), "f(%s) = %s" % (nn(t), nn(ev(f, t)))],
                rubric=[{"text": "f'(x) = %s에서 f(x) = %s + C" % (pstr(fc), pstr(Fc)), "points": 2}, {"text": "지나는 점을 대입하여 C = %s" % nn(C), "points": 2},
                        {"text": "f(%s) = %s" % (nn(t), nn(ev(f, t))), "points": 1}], h=52)


if __name__ == "__main__":
    run_concept(META, [f1, f2, f3, f4, f6, f7, f8, f11, f5, f13, f14, f12, f10, f9, f15], [e1, e2, e3])
