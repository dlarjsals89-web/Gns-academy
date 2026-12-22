#!/usr/bin/env python3
"""기하-08 벡터의 성분과 내적(g-dot) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 기하팀, 2026-12-22).
범위(평면벡터): 위치벡터, 성분과 크기, 내적(성분·각), 수직·평행, 이루는 각. 직선·원의 벡터방정식은 넣지 않는다(g-veceq).
정답은 Fraction 으로 계산하고 성분으로 다시 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
from stage_common import run_concept
from geo_lib import *
_spec = importlib.util.spec_from_file_location("gdot3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_g-dot.py"))
G3 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(G3)
a_, b_, V, vc, lcv, nrm2, nzv, Pn, PY, ANGC = G3.a_, G3.b_, G3.V, G3.vc, G3.lcv, G3.nrm2, G3.nzv, G3.Pn, G3.PY, G3.ANGC
META = dict(unit="g-dot", tag="기하-08", title="벡터의 성분과 내적", grade="기하·미적분2")


def vacc(v):
    a = "(%s)" % ", ".join(plain(F(x)) for x in v)
    return list(dict.fromkeys([a, a.replace(" ", ""), vc(v), vc(v).replace(" ", "")]))


DEF = [("한 점 O를 시작점으로 하는 벡터 %s를 점 A의 ( )벡터라 한다." % V("OA"), "위치", ["위치벡터"]),
       ("두 벡터가 이루는 각이 θ일 때 %s · %s = |%s||%s| × ( )이다." % (a_, b_, a_, b_), "cos θ", ["cosθ", "코사인θ"]),
       ("영벡터가 아닌 두 벡터가 서로 수직이면 두 벡터의 내적은 ( )이다.", "0", []),
       ("%s · %s = |%s|^k일 때, k = ( )이다." % (a_, a_, a_), "2", []),
       ("%s · %s와 같이 두 벡터로 하나의 실수를 정하는 연산을 벡터의 ( )이라 한다." % (a_, b_), "내적", []),
       ("두 벡터의 방향이 같으면 이루는 각은 0°이고 %s · %s = |%s| × ( )이다." % (a_, b_, a_), "|vec{b}|", ["|b|", "b의 크기"])]


def b1(r):
    p, a, ac = r.choice(DEF[:5])
    return dict(prompt=p, answer=a, accept=ac, topic="용어와 정의")


FORM = [("%s = (a₁, a₂)일 때 |%s| = √{a₁^2 + ( )}이다." % (a_, a_), "a₂^2", ["a₂²", "a2^2", "a2²"]),
        ("%s = (a₁, a₂), %s = (b₁, b₂)일 때 %s · %s = a₁b₁ + ( )이다." % (a_, b_, a_, b_), "a₂b₂", ["a2b2", "b₂a₂"]),
        ("두 점 A, B에 대하여 %s = %s − ( )이다." % (V("AB"), V("OB")), "vec{OA}", ["OA", "벡터 OA"]),
        ("선분 AB를 m : n으로 내분하는 점 P에 대하여 %s = (m%s + n%s) ÷ ( )이다." % (V("OP"), V("OB"), V("OA")), "m + n", ["m+n", "(m + n)", "(m+n)"]),
        ("선분 AB의 중점 M에 대하여 %s = (%s + %s) ÷ ( )이다." % (V("OM"), V("OA"), V("OB")), "2", []),
        ("|%s + %s|^2 = |%s|^2 + ( )(%s · %s) + |%s|^2" % (a_, b_, a_, a_, b_, b_), "2", [])]


def b2(r):
    p, a, ac = r.choice(FORM)
    return dict(prompt=p, answer=a, accept=ac, topic="공식")


def b3(r):
    A, B = nzv(r, -7, 7), nzv(r, -7, 7)
    d = (B[0] - A[0], B[1] - A[1])
    assert (A[0] + d[0], A[1] + d[1]) == B
    return dict(prompt="두 점 A%s, B%s에 대하여 %s를 성분으로 나타내면 ( )이다." % (Pn(A), Pn(B), V("AB")), answer=vc(d), accept=vacc(d), topic="벡터의 성분")


def b4(r):
    a, b = nzv(r), nzv(r); m, k = r.choice([(2, -3), (3, 2), (2, 1), (1, -2), (3, -1), (2, -1)])
    v = (m * a[0] + k * b[0], m * a[1] + k * b[1])
    return dict(prompt="%s = %s, %s = %s일 때 %s를 성분으로 나타내면 ( )이다." % (a_, vc(a), b_, vc(b), lcv(m, k)), answer=vc(v), accept=vacc(v), topic="성분에 의한 연산")


def b5(r):
    a = r.choice([p for p in PY if 0 not in p])
    L = isqrt(int(nrm2(a))); assert L * L == a[0] ** 2 + a[1] ** 2
    return dict(prompt="%s = %s일 때 |%s| = ( )이다." % (a_, vc(a), a_), answer=str(L), topic="벡터의 크기")


def b6(r):
    a, b = nzv(r, -6, 6, True), nzv(r, -6, 6, True)
    v = a[0] * b[0] + a[1] * b[1]; assert v == dot(a, b)
    return dict(prompt="%s = %s, %s = %s일 때 %s · %s = ( )이다." % (a_, vc(a), b_, vc(b), a_, b_), answer=n(v), accept=acc(v), topic="내적의 성분 표현")


def b7(r):
    while True:
        a = nzv(r, -6, 6, True); b0 = r.randint(-8, 8)
        kv = F(-a[1] * b0, a[0])
        if b0 != 0 and kv.denominator == 1 and abs(kv) <= 12:
            break
    assert dot(a, (kv, b0)) == 0
    return dict(prompt="%s = %s, %s = (k, %s)%s 서로 수직이면 k = ( )이다." % (a_, vc(a), b_, n(b0), ga(b0)), answer=n(kv), accept=acc(kv), topic="수직 조건")


def b8(r):
    while True:
        a = nzv(r, -6, 6, True); t = r.choice([-3, -2, 2, 3, F(1, 2), F(-1, 2)])
        b = (a[0] * t, a[1] * t)
        if all(F(x).denominator == 1 for x in b):
            break
    assert a[0] * b[1] - a[1] * b[0] == 0
    return dict(prompt="%s = %s, %s = (k, %s)%s 서로 평행하면 k = ( )이다." % (a_, vc(a), b_, n(b[1]), ga(int(b[1]))), answer=n(b[0]), accept=acc(b[0]), topic="평행 조건")


def b9(r):
    while True:
        p, q = r.randint(1, 8), r.randint(1, 8); ang = r.choice([60, 120, 90, 0, 180])
        cs = {0: 1, 180: -1}.get(ang, ANGC.get(ang))
        v = F(p * q) * cs
        if v.denominator == 1:
            break
    assert abs(float(v) - p * q * math.cos(math.radians(ang))) < 1e-9
    return dict(prompt="|%s| = %d, |%s| = %d이고 두 벡터가 이루는 각이 %d°이면 %s · %s = ( )이다." % (a_, p, b_, q, ang, a_, b_), answer=n(v), accept=acc(v), topic="내적의 정의")


def b10(r):
    while True:
        p, q = r.randint(1, 8), r.randint(1, 8); ang = r.choice([60, 120, 90])
        v = F(p * q) * ANGC[ang]
        if v.denominator == 1:
            break
    assert abs(math.degrees(math.acos(float(v) / (p * q))) - ang) < 1e-9
    return dict(prompt="|%s| = %d, |%s| = %d, %s · %s = %s이면 두 벡터가 이루는 각은 ( )°이다." % (a_, p, b_, q, a_, b_, n(v)), answer=str(ang), accept=["%d°" % ang], topic="이루는 각")


def b11(r):
    a, b = nzv(r, -4, 4), nzv(r, -4, 4); sg = r.choice([1, -1])
    na, nb, ab = int(nrm2(a)), int(nrm2(b)), int(dot(a, b))
    v = na + 2 * sg * ab + nb
    assert v == nrm2(add(a, b, sg))
    return dict(prompt="|%s|^2 = %d, |%s|^2 = %d, %s · %s = %s이면 |%s|^2 = ( )이다." % (a_, na, b_, nb, a_, b_, n(ab), lcv(1, sg)), answer=str(v), topic="내적과 크기")


def b12(r):
    a, b = nzv(r, -5, 5), nzv(r, -5, 5)
    na, nb = int(nrm2(a)), int(nrm2(b))
    v = na - nb
    assert v == dot(add(a, b), add(a, b, -1))
    return dict(prompt="|%s| = %s, |%s| = %s이면 (%s + %s) · (%s − %s) = ( )이다." % (a_, S.sqrt(na), b_, S.sqrt(nb), a_, b_, a_, b_), answer=n(v), accept=acc(v), topic="내적의 연산 법칙")


def b13(r):
    while True:
        m, k = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)])
        A = nzv(r, -5, 5); t = nzv(r, -2, 2); B = (A[0] + (m + k) * t[0], A[1] + (m + k) * t[1])
        if max(map(abs, B)) <= 12:
            break
    Pp = (F(m * B[0] + k * A[0], m + k), F(m * B[1] + k * A[1], m + k))
    assert all(k * (p - a) == m * (b - p) for a, b, p in zip(A, B, Pp))
    return dict(prompt="A%s, B%s일 때 선분 AB를 %d : %d%s 내분하는 점의 위치벡터는 ( )이다." % (Pn(A), Pn(B), m, k, ro(k)), answer=vc(Pp), accept=vacc(Pp), topic="내분점의 위치벡터")


def b14(r):
    a = r.choice([p for p in PY if 0 not in p and abs(p[0]) <= 12])
    L = isqrt(int(nrm2(a))); u = (F(a[0], L), F(a[1], L))
    assert nrm2(u) == 1
    return dict(prompt="%s = %s와 방향이 같은 단위벡터를 성분으로 나타내면 ( )이다." % (a_, vc(a)) if str(abs(a[1]))[-1] not in "013678" else "%s = %s과 방향이 같은 단위벡터를 성분으로 나타내면 ( )이다." % (a_, vc(a)),
                answer=vc(u), accept=vacc(u), topic="단위벡터", why="|a| = %d" % L)


def b15(r):
    while True:
        a, b = r.sample(PY, 2)
        la, lb = isqrt(int(nrm2(a))), isqrt(int(nrm2(b)))
        cs = F(int(dot(a, b)), la * lb)
        if abs(cs) < 1 and 0 not in a and 0 not in b:
            break
    return dict(prompt="%s = %s, %s = %s%s 이루는 각을 θ라 하면 cos θ = ( )이다." % (a_, vc(a), b_, vc(b), ga(b[1])), answer=n(cs), accept=acc(cs), topic="이루는 각",
                why="%s ÷ (%d × %d)" % (n(dot(a, b)), la, lb))


# ------------------------------------------------------------------ 서술형
def e1(r):
    a, b = nzv(r, -6, 6, True), nzv(r, -6, 6, True)
    v = int(dot(a, b))
    return dict(prompt="두 벡터의 내적을 (i) 두 벡터의 크기와 이루는 각 θ로, (ii) 성분으로 나타내는 식을 각각 쓰고, %s = %s, %s = %s일 때 %s · %s의 값을 구하시오." % (a_, vc(a), b_, vc(b), a_, b_),
                model="(i) %s · %s = |%s||%s| cos θ. (ii) %s = (a₁, a₂), %s = (b₁, b₂)일 때 %s · %s = a₁b₁ + a₂b₂. 따라서 %s × %s + %s × %s = %s."
                      % (a_, b_, a_, b_, a_, b_, a_, b_, par(a[0]), par(b[0]), par(a[1]), par(b[1]), n(v)),
                keyPoints=["|a||b| cos θ", "a₁b₁ + a₂b₂", "내적 %s" % n(v)],
                rubric=[{"text": "%s · %s = |%s||%s| cos θ" % (a_, b_, a_, b_), "points": 2}, {"text": "성분 표현 a₁b₁ + a₂b₂", "points": 2}, {"text": "내적의 값 %s" % n(v), "points": 1}], h=56)


def e2(r):
    while True:
        a = nzv(r, -6, 6, True); b0 = r.randint(-8, 8)
        kv = F(-a[1] * b0, a[0])
        if b0 != 0 and kv.denominator == 1 and kv != 0 and abs(kv) <= 12:
            break
    assert dot(a, (kv, b0)) == 0
    return dict(prompt="영벡터가 아닌 두 벡터가 서로 수직일 조건을 내적으로 쓰고 그 까닭을 설명한 뒤, %s = %s, %s = (k, %s)%s 서로 수직일 때 k의 값을 구하시오." % (a_, vc(a), b_, n(b0), ga(b0)),
                model="두 벡터가 수직이면 이루는 각이 90°이고 cos 90° = 0이므로 %s · %s = |%s||%s| cos 90° = 0이다(역도 성립). %s = 0에서 k = %s."
                      % (a_, b_, a_, b_, poly([(a[0], "k"), (a[1] * b0, "")]), n(kv)),
                keyPoints=["수직 ⇔ 내적 = 0", "cos 90° = 0", "k = %s" % n(kv)],
                rubric=[{"text": "수직 조건 %s · %s = 0" % (a_, b_), "points": 2}, {"text": "cos 90° = 0임을 이용해 설명", "points": 1},
                        {"text": "식 %s = 0을 세워 k = %s" % (poly([(a[0], "k"), (a[1] * b0, "")]), n(kv)), "points": 2}], h=56)


def e3(r):
    it = G3.s14(r)
    return dict(prompt=it["prompt"].replace(" (풀이 과정을 쓰시오.)", ""), model=it["model"], keyPoints=it["keyPoints"],
                rubric=[{"text": it["rubric"][0]["text"], "points": 2}, {"text": it["rubric"][1]["text"], "points": 1}, {"text": it["rubric"][2]["text"], "points": 2}], h=56)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
