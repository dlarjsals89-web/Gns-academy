#!/usr/bin/env python3
"""기하-08 벡터의 성분과 내적(g-dot) — ③ 응용 학교 시험형 20회분 (2층 기하팀, 2026-12-22).
범위(평면벡터): 위치벡터, 벡터의 성분과 크기, 내적(성분·각), 수직·평행 조건, 두 벡터가 이루는 각, 내적의 연산 법칙.
직선·원의 벡터방정식은 다음 단원(g-veceq)이므로 넣지 않는다. 벡터의 덧셈·뺄셈·실수배(g-vector)는 앞 단원이라 쓴다.
벡터는 vec{a}, vec{AB} 로 쓴다. 정답은 Fraction/정확한 무리수(S)로 계산하고 성분으로 다시 계산해 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo_lib import *
META = dict(unit="g-dot", tag="기하-08", title="벡터의 성분과 내적", grade="기하·미적분2")

a_, b_, c_ = "vec{a}", "vec{b}", "vec{c}"
PY = [(3, 4), (4, 3), (-3, 4), (3, -4), (-4, 3), (4, -3), (5, 12), (12, 5), (-5, 12), (6, 8), (8, 6), (-6, 8), (8, -6), (5, 0), (0, 5), (0, -5), (10, 0), (0, 13), (13, 0), (-4, -3), (-3, -4)]


def V(s):
    return "vec{%s}" % s


def vc(v):
    """성분 표기 (3, −4)"""
    return "(" + ", ".join(n(x) for x in v) + ")"


def lcv(x, y, p=a_, q=b_):
    return poly([(x, p), (y, q)])


def nrm2(v):
    return dot(v, v)


def nzv(r, lo=-5, hi=5, both=False):
    while True:
        v = (r.randint(lo, hi), r.randint(lo, hi))
        if v != (0, 0) and (not both or 0 not in v):
            return v


def Pn(p):
    return pt(*p).replace("-", "−")


# ------------------------------------------------------------------ 선택형
def q1(r):
    a, b = nzv(r), nzv(r)
    m, k = r.choice([(2, -3), (3, 2), (2, 1), (1, -2), (3, -1), (-2, 3), (2, -1), (3, -2)])
    Pv = add(tuple(F(m) * x for x in a), b, k)
    assert Pv == (m * a[0] + k * b[0], m * a[1] + k * b[1])
    ans = int(Pv[0] + Pv[1])
    Pw = add(tuple(F(m) * x for x in a), b, -k)
    ch, kk = mcn(r, ans, [int(Pw[0] + Pw[1]), int(Pv[0] - Pv[1]), ans + 2, ans - 2, (m + k) * (a[0] + a[1] + b[0] + b[1])], lo=-200)
    return dict(type="mc", prompt="두 벡터 %s = %s, %s = %s에 대하여 벡터 %s의 성분이 (p, q)일 때, p + q의 값은?" % (a_, vc(a), b_, vc(b), lcv(m, k)), choices=ch, answer=kk,
                why="%s = %s이므로 p + q = %s." % (lcv(m, k), vc(Pv), n(ans)), topic="벡터의 성분과 연산", level="하")


def q2(r):
    while True:
        A, d = nzv(r, -6, 6), r.choice(PY)
        B = (A[0] + d[0], A[1] + d[1])
        if 0 not in d and max(map(abs, B)) <= 14:
            break
    L = isqrt(int(nrm2(d)))
    assert L * L == (B[0] - A[0]) ** 2 + (B[1] - A[1]) ** 2
    ch, k = mcn(r, L, [abs(d[0]) + abs(d[1]), max(abs(d[0]), abs(d[1])), L + 1, L - 1, L + 2, isqrt(B[0] ** 2 + B[1] ** 2) or L + 3], lo=0)
    return dict(type="mc", prompt="두 점 A%s, B%s에 대하여 벡터 %s의 크기는?" % (Pn(A), Pn(B), V("AB")), choices=ch, answer=k,
                why="%s = %s − %s = %s이므로 크기는 √(%s^2 + %s^2) = %d." % (V("AB"), V("OB"), V("OA"), vc(d), par(d[0]), par(d[1]), L), topic="벡터의 성분과 크기", level="하")


def q3(r):
    a, b = nzv(r, -6, 6, True), nzv(r, -6, 6, True)
    ans = int(dot(a, b))
    assert ans == a[0] * b[0] + a[1] * b[1]
    ch, k = mcn(r, ans, [a[0] * b[1] + a[1] * b[0], a[0] * b[0] - a[1] * b[1], a[0] * b[1] - a[1] * b[0], (a[0] + a[1]) * (b[0] + b[1]), -ans if ans else 7, ans + 1], lo=-200)
    return dict(type="mc", prompt="두 벡터 %s = %s, %s = %s에 대하여 %s · %s의 값은?" % (a_, vc(a), b_, vc(b), a_, b_), choices=ch, answer=k,
                why="%s × %s + %s × %s = %s." % (par(a[0]), par(b[0]), par(a[1]), par(b[1]), n(ans)), topic="내적의 성분 표현", level="하")


def q4(r):
    while True:
        a = nzv(r, -6, 6, True); t = r.choice([-3, -2, 2, 3, F(1, 2), F(-1, 2), F(3, 2)])
        b = (a[0] * t, a[1] * t)
        if all(F(x).denominator == 1 and abs(x) <= 12 for x in b):
            break
    b = (int(b[0]), int(b[1]))
    assert a[0] * b[1] - a[1] * b[0] == 0
    hide = r.randrange(2)
    ans = b[hide]
    bs = "(k, %s)" % n(b[1]) if hide == 0 else "(%s, k)" % n(b[0])
    perp = F(-a[1 - hide] * b[1 - hide], a[hide])               # 수직으로 착각한 값
    ch, k = mcn(r, ans, [-ans, perp if perp.denominator == 1 else ans + 3, b[1 - hide], ans + 1, ans - 1, ans + 2], lo=-200)
    return dict(type="mc", prompt="두 벡터 %s = %s, %s = %s%s 서로 평행할 때, 실수 k의 값은?" % (a_, vc(a), b_, bs, "가" if hide == 1 else ga(b[1])), choices=ch, answer=k,
                why="%s = t%s인 실수 t가 있어야 하므로 성분을 비교하면 t = %s, k = %s." % (b_, a_, n(t), n(ans)), topic="벡터의 평행", level="중")


def q5(r):
    while True:
        a = nzv(r, -6, 6, True); b0 = r.randint(-8, 8)
        hide = r.randrange(2)
        # a·b = 0, b의 hide 성분이 k
        kv = F(-a[1 - hide] * b0, a[hide])
        if b0 != 0 and kv.denominator == 1 and kv != 0 and abs(kv) <= 12:
            break
    kv = int(kv)
    b = (kv, b0) if hide == 0 else (b0, kv)
    assert dot(a, b) == 0
    bs = "(k, %s)" % n(b0) if hide == 0 else "(%s, k)" % n(b0)
    par_k = F(a[hide] * b0, a[1 - hide])
    ch, k = mcn(r, kv, [-kv, par_k if par_k.denominator == 1 else kv + 3, b0, kv + 1, kv - 1, kv + 2], lo=-200)
    return dict(type="mc", prompt="두 벡터 %s = %s, %s = %s%s 서로 수직일 때, 실수 k의 값은?" % (a_, vc(a), b_, bs, "가" if hide == 1 else ga(b0)), choices=ch, answer=k,
                why="%s · %s = 0에서 %s = 0, k = %s." % (a_, b_, poly([(a[hide], "k"), (a[1 - hide] * b0, "")]), n(kv)), topic="벡터의 수직", level="중")


def q6(r):
    while True:
        a, b = r.sample(PY, 2)
        la, lb = isqrt(int(nrm2(a))), isqrt(int(nrm2(b)))
        cs = F(int(dot(a, b)), la * lb)
        if abs(cs) < 1 and cs != 0:
            break
    assert abs(float(cs) - math.cos(math.atan2(b[1], b[0]) - math.atan2(a[1], a[0]))) < 1e-9
    ch, k = mc(r, cs, [-cs, F(int(dot(a, b)), la * la), F(abs(a[0] * b[1] - a[1] * b[0]), la * lb), F(int(dot(a, b)), la + lb) if abs(F(int(dot(a, b)), la + lb)) < 1 else F(1, 2),
                       F(3, 5), F(-3, 5), F(4, 5), F(-4, 5), F(5, 13), F(12, 13), F(-5, 13), F(1, 2), F(-1, 2)], lo=-1, hi=F(99, 100))
    return dict(type="mc", prompt="두 벡터 %s = %s, %s = %s%s 이루는 각의 크기를 θ라 할 때, cos θ의 값은?" % (a_, vc(a), b_, vc(b), ga(b[1])), choices=ch, answer=k,
                why="%s · %s = %s, |%s| = %d, |%s| = %d이므로 cos θ = %s ÷ (%d × %d) = %s." % (a_, b_, n(dot(a, b)), a_, la, b_, lb, n(dot(a, b)), la, lb, n(cs)),
                topic="두 벡터가 이루는 각", level="중")


ANGC = {60: F(1, 2), 120: F(-1, 2), 90: F(0)}


def q7(r):
    while True:
        p, q = r.randint(1, 6), r.randint(1, 6); ang = r.choice([60, 120, 60, 120, 90]); m, k = r.choice([(1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1), (3, 1), (1, 3)])
        ab = p * q * ANGC[ang]
        v2 = m * m * p * p + 2 * m * k * ab + k * k * q * q
        if v2 > 0 and (p, q) != (1, 1):
            break
    ans = S.sqrt(v2)
    # 검산: 좌표로 a = (p, 0), b = q(cos, sin)
    bx, by = q * math.cos(math.radians(ang)), q * math.sin(math.radians(ang))
    assert abs(math.hypot(m * p + k * bx, k * by) - ans.val()) < 1e-9
    w2 = m * m * p * p + k * k * q * q
    ch, kk = mcs(r, ans, [S.sqrt(w2), S.sqrt(m * m * p * p - 2 * m * k * ab + k * k * q * q), S.sqrt(abs(m * m * p * p + m * k * ab + k * k * q * q)), S(abs(m * p + k * q) or 1), S(v2)])
    return dict(type="mc", prompt="두 벡터 %s, %s에 대하여 |%s| = %d, |%s| = %d이고 두 벡터가 이루는 각의 크기가 %d°일 때, |%s|의 값은?" % (a_, b_, a_, p, b_, q, ang, lcv(m, k)), choices=ch, answer=kk,
                why="%s · %s = %d × %d × cos %d° = %s. |%s|^2 = %s|%s|^2 %s %s(%s · %s) + %s|%s|^2 = %s이므로 구하는 값은 %s."
                    % (a_, b_, p, q, ang, n(ab), lcv(m, k), co(m * m), a_, "+" if m * k > 0 else "−", abs(2 * m * k), a_, b_, co(k * k), b_, n(v2), ans.txt()),
                topic="내적과 벡터의 크기", level="중")


def q8(r):
    while True:
        a, b = nzv(r, -5, 5), nzv(r, -5, 5); sg = r.choice([1, -1])
        s = add(a, b, sg)
        na, nb, ns = int(nrm2(a)), int(nrm2(b)), int(nrm2(s))
        if a[0] * b[1] - a[1] * b[0] != 0 and dot(a, b) != 0 and all(sqfree(x)[1] <= 15 for x in (na, nb, ns)):
            break
    ans = int(dot(a, b))
    assert F(sg * (ns - na - nb), 2) == ans
    ch, k = mcn(r, ans, [-ans, 2 * ans, sg * (ns - na - nb), ns - na - nb if sg < 0 else na + nb - ns, ans + 1, ans - 1, ans + 2], lo=-200)
    return dict(type="mc", prompt="두 벡터 %s, %s에 대하여 |%s| = %s, |%s| = %s, |%s| = %s일 때, %s · %s의 값은?"
                % (a_, b_, a_, S.sqrt(na), b_, S.sqrt(nb), lcv(1, sg), S.sqrt(ns), a_, b_), choices=ch, answer=k,
                why="|%s|^2 = |%s|^2 %s 2(%s · %s) + |%s|^2이므로 %d = %d %s 2(%s · %s) + %d. %s · %s = %s."
                    % (lcv(1, sg), a_, "+" if sg > 0 else "−", a_, b_, b_, ns, na, "+" if sg > 0 else "−", a_, b_, nb, a_, b_, n(ans)),
                topic="내적의 연산", level="중상")


def q9(r):
    while True:
        a, b = nzv(r, -4, 4), nzv(r, -4, 4); m = r.choice([1, 2, -1]); sg = r.choice([1, -1])
        w = add(a, b, sg)                                      # (a + k b) ⊥ (a ± b) … w = a + sg·b
        den = dot(b, w); num = -dot(a, w)
        if den != 0 and a[0] * b[1] - a[1] * b[0] != 0 and num != 0 and 0 not in w:
            kv = F(num, den)
            if kv.denominator in (1, 2, 3) and abs(kv) <= 9:
                break
    u = add(a, b, kv)
    assert dot(u, w) == 0
    ans = int(kv) if kv.denominator == 1 else kv
    ch, k = mcn(r, ans, [-kv, 1 / kv, F(-dot(a, a), dot(a, b)) if dot(a, b) else kv + 1, kv + 1, kv - 1, kv * 2], lo=-200)
    return dict(type="mc", prompt="두 벡터 %s = %s, %s = %s에 대하여 두 벡터 %s + k%s, %s가 서로 수직일 때, 실수 k의 값은?" % (a_, vc(a), b_, vc(b), a_, b_, lcv(1, sg)), choices=ch, answer=k,
                why="%s = %s이고 %s + k%s = (%s, %s). 내적이 0이므로 %s × (%s) + %s × (%s) = 0, 즉 %s = 0에서 k = %s."
                    % (lcv(1, sg), vc(w), a_, b_, poly([(a[0], ""), (b[0], "k")]), poly([(a[1], ""), (b[1], "k")]), par(w[0]), poly([(a[0], ""), (b[0], "k")]), par(w[1]), poly([(a[1], ""), (b[1], "k")]),
                       poly([(den, "k"), (-num, "")]), n(kv)), topic="수직 조건과 내적", level="중상")


def q10(r):
    while True:
        a, b = r.sample(PY, 2)
        det = a[0] * b[1] - a[1] * b[0]
        if det != 0 and dot(a, b) != 0:
            break
    la, lb, ab = isqrt(int(nrm2(a))), isqrt(int(nrm2(b))), int(dot(a, b))
    area = F(abs(det), 2)
    assert 4 * area * area == la * la * lb * lb - ab * ab                 # ½√(|a|²|b|² − (a·b)²)
    ans = int(area) if area.denominator == 1 else area
    ch, k = mcn(r, ans, [F(la * lb, 2), F(abs(ab), 2), 2 * area, F(la * lb - abs(ab), 2) if la * lb - abs(ab) != 2 * area else area + 1, area + 1, area - 1], lo=0)
    return dict(type="mc", prompt="%s = %s, %s = %s인 삼각형 OAB에서 |%s| = %d, |%s| = %d, %s · %s = %s일 때, 삼각형 OAB의 넓이는?" % (V("OA"), a_, V("OB"), b_, a_, la, b_, lb, a_, b_, n(ab)),
                choices=ch, answer=k,
                why="∠AOB = θ라 하면 cos θ = %s이므로 sin θ = %s. 넓이 ½ × %d × %d × sin θ = %s. (넓이 = ½√(|%s|^2|%s|^2 − (%s · %s)^2))"
                    % (n(F(ab, la * lb)), n(F(abs(det), la * lb)), la, lb, n(area), a_, b_, a_, b_), topic="내적과 삼각형의 넓이", level="상")


def q11(r):
    while True:
        a, b = nzv(r, -5, 5, True), nzv(r, -5, 5, True)
        ab = int(dot(a, b)); d = add(a, b, -1); L2 = int(nrm2(d))
        if ab != 0 and a[0] * b[1] - a[1] * b[0] != 0 and isqrt(L2) ** 2 == L2:
            break
    L = isqrt(L2)
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    s1 = "%s · %s = %s" % (a_, b_, n(ab if truth[0] else (a[0] * b[1] + a[1] * b[0] if a[0] * b[1] + a[1] * b[0] != ab else ab + 2)))
    s2 = "|%s| = %d" % (lcv(1, -1), L if truth[1] else L + r.choice([1, 2]))
    acute = ab > 0
    s3 = "두 벡터 %s, %s가 이루는 각은 %s이다." % (a_, b_, ("예각" if acute else "둔각") if truth[2] else ("둔각" if acute else "예각"))
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, ans = sets_mc(r, key)
    return dict(type="mc", prompt="두 벡터 %s = %s, %s = %s에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % (a_, vc(a), b_, vc(b)),
                box={"title": "보기", "lines": ["ㄱ. " + s1, "ㄴ. " + s2, "ㄷ. " + s3]}, choices=opts, answer=ans,
                why="%s · %s = %s, %s = %s이므로 |%s| = %d. 내적이 %s이므로 이루는 각은 %s이다." % (a_, b_, n(ab), lcv(1, -1), vc(d), lcv(1, -1), L, "양수" if acute else "음수", "예각" if acute else "둔각"),
                topic="내적의 성질", level="중상")


def q12(r):
    while True:
        A = r.choice([p for p in PY if 0 not in p and abs(p[0]) <= 8]); C = nzv(r, -5, 5); rad = r.randint(1, 5)
        if int(dot(A, C)) != 0:
            break
    la = isqrt(int(nrm2(A)))
    ask = r.choice(["max", "min"])
    ans = int(dot(A, C)) + (la * rad if ask == "max" else -la * rad)
    vals = [A[0] * (C[0] + rad * math.cos(t)) + A[1] * (C[1] + rad * math.sin(t)) for t in [i * math.pi / 3600 for i in range(7200)]]
    assert abs((max(vals) if ask == "max" else min(vals)) - ans) < 1e-3
    eq = "%s + %s = %d" % (sqr("x", C[0]), sqr("y", C[1]), rad * rad)
    ch, k = mcn(r, ans, [int(dot(A, C)), int(dot(A, C)) + (-la * rad if ask == "max" else la * rad), int(dot(A, C)) + rad, la * rad, int(dot(A, C)) + la, ans + 1, ans - 1], lo=-300)
    return dict(type="mc", prompt="좌표평면에서 점 A%s와 원 %s 위의 점 P에 대하여 %s · %s의 %s은? (단, O는 원점이다.)" % (Pn(A), eq, V("OA"), V("OP"), "최댓값" if ask == "max" else "최솟값")
                if str(abs(A[1]))[-1] not in "013678" else
                "좌표평면에서 점 A%s과 원 %s 위의 점 P에 대하여 %s · %s의 %s은? (단, O는 원점이다.)" % (Pn(A), eq, V("OA"), V("OP"), "최댓값" if ask == "max" else "최솟값"),
                choices=ch, answer=k,
                why="원의 중심을 C라 하면 %s = %s + %s이므로 %s · %s = %s · %s + %s · %s = %s + %s · %s. |%s| = %d, |%s| = %d이므로 %s · %s의 %s은 %s. 따라서 %s."
                    % (V("OP"), V("OC"), V("CP"), V("OA"), V("OP"), V("OA"), V("OC"), V("OA"), V("CP"), n(dot(A, C)), V("OA"), V("CP"), V("OA"), la, V("CP"), rad,
                       V("OA"), V("CP"), "최댓값" if ask == "max" else "최솟값", n(la * rad if ask == "max" else -la * rad), n(ans)),
                topic="내적의 최대·최소", level="상")


# ------------------------------------------------------------------ 서답형·서술형
def s13(r):
    while True:
        m, k = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)])
        A = nzv(r, -5, 5); t = nzv(r, -2, 2)
        B = (A[0] + (m + k) * t[0], A[1] + (m + k) * t[1])
        if max(map(abs, B)) <= 12:
            Pp = (F(m * B[0] + k * A[0], m + k), F(m * B[1] + k * A[1], m + k))
            AB = (B[0] - A[0], B[1] - A[1])
            if dot(Pp, AB) != 0 and 0 not in AB and 0 not in Pp:
                break
    assert all(k * (p - a) == m * (b - p) for a, b, p in zip(A, B, Pp))
    ans = int(dot(Pp, AB))
    return dict(type="short", prompt="두 점 A%s, B%s에 대하여 선분 AB를 %d : %d%s 내분하는 점을 P라 할 때, %s · %s의 값을 구하시오. (단, O는 원점이다.)" % (Pn(A), Pn(B), m, k, ro(k), V("OP"), V("AB")),
                answer=n(ans), accept=acc(ans),
                why="%s = [[%s/%d]] = %s, %s = %s이므로 내적은 %s × %s + %s × %s = %s." % (V("OP"), lcv(m, k, V("OB"), V("OA")), m + k, vc(Pp), V("AB"), vc(AB), par(Pp[0]), par(AB[0]), par(Pp[1]), par(AB[1]), n(ans)),
                topic="위치벡터와 내적", level="중상")


def s14(r):
    while True:
        a = nzv(r, -4, 4, True); ang = r.choice([45, 135]); sc = r.choice([1, 1, 2])
        if abs(a[0]) != abs(a[1]):
            break
    b = (a[0] - a[1], a[0] + a[1]) if ang == 45 else (-a[0] - a[1], a[0] - a[1])
    if r.random() < 0.5:                                        # 반대쪽으로 돌린 것
        b = (a[0] + a[1], -a[0] + a[1]) if ang == 45 else (-a[0] + a[1], -a[0] - a[1])
    b = (sc * b[0], sc * b[1])
    ab = int(dot(a, b)); na, nb = int(nrm2(a)), int(nrm2(b))
    th = math.degrees(math.acos(ab / math.sqrt(na * nb)))
    assert abs(th - ang) < 1e-9
    la, lb = S.sqrt(na), S.sqrt(nb)
    cs = "√2/2" if ang == 45 else "−√2/2"
    return dict(type="essay", prompt="두 벡터 %s = %s, %s = %s%s 이루는 각의 크기 θ를 구하시오. (단, 0° ≤ θ ≤ 180°) (풀이 과정을 쓰시오.)" % (a_, vc(a), b_, vc(b), ga(b[1])),
                answer="%d°" % ang, h=48,
                model="%s · %s = %s × %s + %s × %s = %s, |%s| = %s, |%s| = %s. cos θ = [[%s · %s/|%s||%s|]] = %s ÷ (%s × %s) = %s이므로 θ = %d°."
                      % (a_, b_, par(a[0]), par(b[0]), par(a[1]), par(b[1]), n(ab), a_, la.txt(), b_, lb.txt(), a_, b_, a_, b_, n(ab), la.txt(), lb.txt(), cs, ang),
                keyPoints=["내적 %s" % n(ab), "|a| = %s, |b| = %s" % (la.txt(), lb.txt()), "cos θ = %s" % cs, "θ = %d°" % ang],
                rubric=[{"text": "내적 %s · %s = %s" % (a_, b_, n(ab)), "points": 3},
                        {"text": "두 벡터의 크기 %s, %s" % (la.txt(), lb.txt()), "points": 2},
                        {"text": "cos θ = %s에서 θ = %d°" % (cs, ang), "points": 3}],
                topic="두 벡터가 이루는 각", level="중상")


def s15(r):
    while True:
        a, b = nzv(r, -4, 4), nzv(r, -4, 4); sg = r.choice([1, -1]); m, k = r.choice([(2, 1), (1, 2), (2, -1), (1, -2), (3, 1), (1, 3), (3, -1)])
        s = add(a, b, sg); u = add(tuple(F(m) * x for x in a), b, k)
        na, nb, ns, nu = int(nrm2(a)), int(nrm2(b)), int(nrm2(s)), int(nrm2(u))
        if a[0] * b[1] - a[1] * b[0] != 0 and dot(a, b) != 0 and all(sqfree(x)[1] <= 15 for x in (na, nb, ns)) and nu > 0 and (m, k) != (1, sg):
            break
    ab = int(dot(a, b))
    assert F(sg * (ns - na - nb), 2) == ab and nu == m * m * na + 2 * m * k * ab + k * k * nb
    ans2 = S.sqrt(nu)
    prompt = ("두 벡터 %s, %s에 대하여 |%s| = %s, |%s| = %s, |%s| = %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) %s · %s의 값을 구하시오.\n(2) |%s|의 값을 구하시오."
              % (a_, b_, a_, S.sqrt(na), b_, S.sqrt(nb), lcv(1, sg), S.sqrt(ns), a_, b_, lcv(m, k)))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (n(ab), ans2.txt()), h=60,
                model="(1) |%s|^2 = |%s|^2 %s 2(%s · %s) + |%s|^2이므로 %d = %d %s 2(%s · %s) + %d, %s · %s = %s. (2) |%s|^2 = %s|%s|^2 %s %d(%s · %s) + %s|%s|^2 = %d %s %d + %d = %d이므로 |%s| = %s."
                      % (lcv(1, sg), a_, "+" if sg > 0 else "−", a_, b_, b_, ns, na, "+" if sg > 0 else "−", a_, b_, nb, a_, b_, n(ab),
                         lcv(m, k), co(m * m), a_, "+" if m * k > 0 else "−", abs(2 * m * k), a_, b_, co(k * k), b_, m * m * na, "+" if 2 * m * k * ab > 0 else "−", abs(2 * m * k * ab), k * k * nb, nu, lcv(m, k), ans2.txt()),
                keyPoints=["|%s|^2 전개" % lcv(1, sg), "내적 %s" % n(ab), "|%s|^2 = %d" % (lcv(m, k), nu), ans2.txt()],
                rubric=[{"text": "|%s|^2을 내적으로 전개하여 식을 세움" % lcv(1, sg), "points": 3},
                        {"text": "(1) %s · %s = %s" % (a_, b_, n(ab)), "points": 2},
                        {"text": "(2) |%s|^2을 전개하여 %d를 구함" % (lcv(m, k), nu) if str(nu)[-1] not in "013678" else "(2) |%s|^2을 전개하여 %d을 구함" % (lcv(m, k), nu), "points": 3},
                        {"text": "(2) |%s| = %s" % (lcv(m, k), ans2.txt()), "points": 2}],
                topic="내적의 연산과 크기", level="상")


def s16(r):
    while True:
        d = r.choice([(1, 1), (1, -1), (2, 1), (1, 2), (2, -1), (1, -2), (3, 1), (1, 3), (1, 0), (0, 1)])
        dp = (-d[1], d[0])
        H = nzv(r, -3, 3); u, v, w = r.randint(1, 3), r.randint(1, 3), r.choice([1, 2, 3, -1, -2, -3])
        B = (H[0] + u * d[0], H[1] + u * d[1]); C = (H[0] - v * d[0], H[1] - v * d[1]); A = (H[0] + w * dp[0], H[1] + w * dp[1])
        if u != v and max(map(abs, A + B + C)) <= 9 and len({A, B, C}) == 3:
            break
    AB, AC, BC = (B[0] - A[0], B[1] - A[1]), (C[0] - A[0], C[1] - A[1]), (C[0] - B[0], C[1] - B[1])
    dp1 = int(dot(AB, AC))
    t = F(u, u + v)
    Hc = (B[0] + t * BC[0], B[1] + t * BC[1])
    assert Hc == H and dot((H[0] - A[0], H[1] - A[1]), BC) == 0
    BA = (A[0] - B[0], A[1] - B[1])
    assert t == F(int(dot(BA, BC)), int(nrm2(BC)))
    area = F(abs(AB[0] * AC[1] - AB[1] * AC[0]), 2)
    assert area == F((u + v) * abs(w) * int(nrm2(d)), 2)
    prompt = ("좌표평면 위의 세 점 A%s, B%s, C%s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) %s · %s의 값을 구하시오.\n(2) 선분 BC 위의 점 H에 대하여 %s = t%s이고 %s ⊥ %s일 때, 실수 t의 값과 점 H의 좌표, 삼각형 ABC의 넓이를 구하시오."
              % (Pn(A), Pn(B), Pn(C), V("AB"), V("AC"), V("BH"), V("BC"), V("AH"), V("BC")))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) t = %s, H%s, 넓이 %s" % (n(dp1), n(t), ptx(*H), n(area)), h=72,
                model="(1) %s = %s, %s = %s이므로 내적은 %s. (2) %s = %s, %s = %s + t%s = (%s, %s). %s · %s = 0에서 %s = 0, t = %s. 따라서 H%s. |%s| = %s, |%s| = %s이므로 넓이 ½ × %s × %s = %s."
                      % (V("AB"), vc(AB), V("AC"), vc(AC), n(dp1), V("BC"), vc(BC), V("AH"), V("AB"), V("BC"), poly([(AB[0], ""), (BC[0], "t")]), poly([(AB[1], ""), (BC[1], "t")]),
                         V("AH"), V("BC"), poly([(int(nrm2(BC)), "t"), (int(dot(AB, BC)), "")]), n(t), ptx(*H),
                         V("BC"), S.sqrt(nrm2(BC)).txt(), V("AH"), S.sqrt(nrm2((H[0] - A[0], H[1] - A[1]))).txt(), S.sqrt(nrm2(BC)).txt(), S.sqrt(nrm2((H[0] - A[0], H[1] - A[1]))).txt(), n(area)),
                keyPoints=["AB = %s, AC = %s" % (vc(AB), vc(AC)), "내적 %s" % n(dp1), "AH · BC = 0", "t = %s, H%s" % (n(t), ptx(*H)), "넓이 %s" % n(area)],
                rubric=[{"text": "(1) 두 벡터의 성분 %s, %s" % (vc(AB), vc(AC)), "points": 2},
                        {"text": "(1) 내적 %s" % n(dp1), "points": 3},
                        {"text": "(2) %s를 t로 나타내고 %s · %s = 0의 식을 세움" % (V("AH"), V("AH"), V("BC")), "points": 3},
                        {"text": "(2) t = %s, H%s" % (n(t), ptx(*H)), "points": 3},
                        {"text": "(2) 삼각형 ABC의 넓이 %s" % n(area), "points": 3}],
                topic="내적과 수선의 발", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
