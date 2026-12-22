#!/usr/bin/env python3
"""기하-05 「직선과 평면의 위치 관계」(g-space, 새 범위) ③ 응용·심화 학교 시험형 20회분 (2층 기하-2팀, 2026-12-22).
범위: 직선·평면의 위치 관계, 꼬인 위치의 두 직선이 이루는 각, 직선과 평면의 수직, 삼수선의 정리, 이면각, 정사영(길이·넓이).
공간좌표·구의 방정식은 다음 단원(g-coord)이라 문제에 쓰지 않는다. 좌표는 코드 안의 검산(외적·내적)에만 쓴다.
1·4·5·6·10번은 옛 생성기(gen_g-space.py)의 범위 안 문항을 그대로 가져왔다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
from common import run, F, fs, plain
from g2_lib import _load, G3, S, mc, mcs, mcn, ov, eul, wa, ga, ro, sub, dot3, cross, n2, num

OLD = _load("g2_space_concept_old2", "gen_g-space.concept.py")
META = dict(unit="g-space", tag="기하-05", title="직선과 평면의 위치 관계", grade="기하·미적분2")
COSD = G3.COSD
SIND = {30: S(F(1, 2)), 45: S(F(1, 2), 2), 60: S(F(1, 2), 3)}
TRI = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20), (7, 24, 25), (10, 24, 26), (15, 20, 25)]


def lvl(g, level, topic=None):
    def w(r):
        it = g(r)
        it["level"] = level
        if topic:
            it["topic"] = topic
        return it
    w.__name__ = g.__name__
    return w


def svg(w, h, solid, dashed, labels, thin=()):
    out = "".join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (a + b) for a, b in solid)
    out += "".join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-dasharray="3,2"/>' % (a + b) for a, b in dashed)
    out += "".join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-width="0.8"/>' % (a + b) for a, b in thin)
    lab = "".join('<text x="%.1f" y="%.1f" font-size="11">%s</text>' % (x, y, t) for t, (x, y) in labels)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><g stroke="#000" stroke-width="1" fill="none">%s</g>%s</svg>' % (w, h, w, h, out, lab))


def pyr_svg():
    A, B, C, D, O = (18, 98), (112, 98), (146, 70), (52, 70), (82, 14)
    Hc, M = (82, 84), (65, 98)
    return svg(165, 114, [(A, B), (B, C), (O, A), (O, B), (O, C)], [(A, D), (D, C), (O, D), (O, Hc), (Hc, M)],
               [("O", (78, 10)), ("A", (6, 108)), ("B", (114, 109)), ("C", (149, 72)), ("D", (40, 68)), ("H", (86, 84)), ("M", (60, 110))], thin=[(O, M)])


def tet_svg():
    O, A, B, C = (62, 84), (20, 108), (150, 84), (62, 14)
    Hh = (72, 98.4)                       # AB 위의 점 (겨냥도)
    return svg(168, 120, [(A, B), (B, C), (C, A)], [(O, A), (O, B), (O, C), (O, Hh)],
               [("O", (50, 80)), ("A", (8, 116)), ("B", (153, 88)), ("C", (58, 10)), ("H", (70, 111))], thin=[(C, Hh)])


# ------------------------------------------------------------------ 선택형
q1 = lvl(G3.q8, "하")


def q2(r):
    th = r.choice([30, 45, 60])
    L = r.choice([2, 4, 6, 8, 10, 12])
    if r.random() < 0.6:
        ans = COSD[th] * L
        assert abs(ans.val() - L * math.cos(math.radians(th))) < 1e-9
        ch, k = mcs(r, ans, [SIND[th] * L, S(L), S(L) / COSD[th], S(F(L, 2)) if th != 60 else S(F(L, 4))])
        return dict(type="mc", prompt="길이가 %d인 선분 AB와 평면 α가 이루는 각의 크기가 %d°일 때, 선분 AB의 평면 α 위로의 정사영의 길이는?" % (L, th), choices=ch, answer=k,
                    why="정사영의 길이 = %d × cos %d° = %s." % (L, th, ans.txt()), topic="정사영의 길이", level="하")
    ans = S(L) / COSD[th]
    assert abs(ans.val() * math.cos(math.radians(th)) - L) < 1e-9
    ch, k = mcs(r, ans, [S(L) / SIND[th], S(L), COSD[th] * L, SIND[th] * L])
    return dict(type="mc", prompt="선분 AB와 평면 α가 이루는 각의 크기가 %d°이고 선분 AB의 평면 α 위로의 정사영의 길이가 %d일 때, 선분 AB의 길이는?" % (th, L), choices=ch, answer=k,
                why="AB × cos %d° = %d이므로 AB = %s." % (th, L, ans.txt()), topic="정사영의 길이", level="하")


def q3(r):
    s1, s2, a = r.choice(OLD.ANG_PAIRS)
    if r.random() < 0.5:
        s1, s2 = s2, s1
    assert abs(OLD.line_angle(s1, s2) - a) < 1e-6
    opts = ["30°", "45°", "60°", "75°", "90°"]
    return dict(type="mc", prompt="그림과 같은 정육면체 ABCD-EFGH에서 두 직선 %s, %s가 이루는 각의 크기는?" % (s1, s2), figure=G3.box_svg(2, 2, 2),
                choices=opts, answer=str(opts.index("%d°" % a) + 1),
                why="꼬인 위치에 있는 두 직선이 이루는 각은 한 직선을 평행이동하여 만나게 한 뒤 잰다. 답 %d°." % a, topic="두 직선이 이루는 각", level="하")


q4 = lvl(G3.q6, "중")
q5 = lvl(G3.q9, "중")
q6 = lvl(G3.q7, "중")


def q7(r):
    a, b, c = r.choice(TRI)                    # PH = a, HQ = b, PQ = c
    if r.random() < 0.5:
        a, b = b, a
    P, H, Q = (0, 0, a), (0, 0, 0), (b, 0, 0)
    assert n2(sub(P, Q)) == c * c
    ask = r.choice(["sin", "cos", "tan"])
    val = {"sin": F(a, c), "cos": F(b, c), "tan": F(a, b)}[ask]
    # 검산: 직선 PQ 의 방향벡터와 평면의 법선 (0,0,1)
    d = sub(Q, P)
    sin2 = F(dot3(d, (0, 0, 1)) ** 2, n2(d))
    assert {"sin": val * val == sin2, "cos": val * val == 1 - sin2, "tan": val * val == sin2 / (1 - sin2)}[ask]
    give = r.choice([("PH", a, "PQ", c), ("PH", a, "HQ", b), ("HQ", b, "PQ", c)])
    ch, k = mcn(r, val, [F(a, c), F(b, c), F(a, b), F(b, a), F(c, a) if ask == "tan" else F(a, a + c), F(c, b) if ask == "tan" else F(b, b + c)], lo=0, **({} if ask == "tan" else {"hi": 1}))
    return dict(type="mc", prompt="평면 α 위에 있지 않은 점 P에서 평면 α에 내린 수선의 발을 H라 하자. 평면 α 위의 점 Q에 대하여 %s = %d, %s = %d일 때, 직선 PQ와 평면 α가 이루는 각의 크기 θ에 대하여 %s θ의 값은?"
                       % (ov(give[0]), give[1], ov(give[2]), give[3], ask), choices=ch, answer=k,
                why="직선 PQ의 평면 α 위로의 정사영은 직선 HQ이므로 θ = ∠PQH. PH = %d, HQ = %d, PQ = %d에서 %s θ = %s." % (a, b, c, ask, plain(val)),
                topic="직선과 평면이 이루는 각", level="중")


def q8(r):
    th = r.choice([30, 45, 60])
    d = r.choice([2, 4, 6, 8, 10, 12])
    # 좌표 검산: β: z = 0, 교선 l: x축, α 는 l 을 포함하고 β 와 θ 의 각. P = (0, d cos θ, d sin θ)
    Pz, Py = d * math.sin(math.radians(th)), d * math.cos(math.radians(th))
    if r.random() < 0.6:
        ans = SIND[th] * d
        assert abs(ans.val() - Pz) < 1e-9
        ch, k = mcs(r, ans, [COSD[th] * d, S(d), S(d) / SIND[th], S(F(d, 2)) if th != 30 else S(F(d, 4))])
        return dict(type="mc", prompt="두 평면 α, β가 이루는 각의 크기가 %d°이고 두 평면의 교선을 l이라 하자. 평면 α 위의 점 P에서 직선 l까지의 거리가 %d일 때, 점 P와 평면 β 사이의 거리는?" % (th, d),
                    choices=ch, answer=k,
                    why="P에서 l에 내린 수선의 발을 Q, β에 내린 수선의 발을 H라 하면 삼수선의 정리에서 HQ ⊥ l, ∠PQH = %d°. PH = %d × sin %d° = %s." % (th, d, th, ans.txt()),
                    topic="이면각과 점과 평면 사이의 거리", level="중")
    ans = COSD[th] * d
    assert abs(ans.val() - Py) < 1e-9
    ch, k = mcs(r, ans, [SIND[th] * d, S(d), S(d) / COSD[th], S(F(d, 2)) if th != 60 else S(F(d, 4))])
    return dict(type="mc", prompt="두 평면 α, β가 이루는 각의 크기가 %d°이고 두 평면의 교선을 l이라 하자. 평면 α 위의 점 P에서 직선 l까지의 거리가 %d이고 점 P에서 평면 β에 내린 수선의 발을 H라 할 때, 점 H와 직선 l 사이의 거리는?" % (th, d),
                choices=ch, answer=k,
                why="P에서 l에 내린 수선의 발을 Q라 하면 삼수선의 정리에서 HQ ⊥ l, ∠PQH = %d°. HQ = %d × cos %d° = %s." % (th, d, th, ans.txt()),
                topic="이면각과 삼수선의 정리", level="중")


def q9(r):
    w, dh, L = r.choice(TRI)                   # 정사영 길이 w, 높이 차 dh, AB = L
    if r.random() < 0.5:
        w, dh = dh, w
    h1 = r.randint(1, 6)
    h2 = h1 + dh
    A, B = (0, 0, h1), (w, 0, h2)
    assert n2(sub(A, B)) == L * L and n2(sub((0, 0, 0), (w, 0, 0))) == w * w
    wrongL = S.sqrt(w * w + (h1 + h2) ** 2)
    if r.random() < 0.6:
        ans = S(L)
        ch, k = mcs(r, ans, [wrongL, S(w), S(w + dh), S.sqrt(w * w + h2 * h2), S.sqrt(w * w + h1 * h1)])
        q, why_ = "선분 AB의 길이는?", "A를 지나고 A′B′에 평행한 직선을 그으면 직각삼각형이 생긴다. AB = √(%d^2 + %d^2) = %d." % (w, dh, L)
    else:
        ans = S(F(w, L))
        ch, k = mcs(r, ans, [S(F(dh, L)), S(w) / wrongL, S(F(w, dh)) if w < dh else S(F(dh, w)), S(F(w, w + dh))], hi=1)
        q, why_ = "직선 AB와 평면 α가 이루는 각의 크기를 θ라 할 때, cos θ의 값은?", "AB = √(%d^2 + %d^2) = %d이므로 cos θ = (정사영의 길이) ÷ AB = %s." % (w, dh, L, plain(F(w, L)))
    return dict(type="mc", prompt="평면 α에 대하여 같은 쪽에 있는 두 점 A, B에서 평면 α에 내린 수선의 발을 각각 A′, B′이라 하자. %s = %d, %s = %d, %s = %d일 때, %s"
                       % (ov("AA′"), h1, ov("BB′"), h2, ov("A′B′"), w, q), choices=ch, answer=k, why=why_, topic="정사영과 선분의 길이", level="중")


q10 = lvl(G3.q10, "상")


def q11(r):
    q, h, e = r.choice(TRI)
    if r.random() < 0.5:
        q, h = h, q
    p = r.choice([x for x in range(2, 13) if x not in (q, h)])
    # 직육면체 ABCD-EFGH: A(0,0,h) B(p,0,h) C(p,q,h) D(0,q,h) E(0,0,0) F(p,0,0) G(p,q,0) H(0,q,0)
    V = {"A": (0, 0, h), "B": (p, 0, h), "G": (p, q, 0), "H": (0, q, 0), "E": (0, 0, 0), "F": (p, 0, 0)}
    nrm = cross(sub(V["B"], V["A"]), sub(V["H"], V["A"]))            # 평면 ABGH 의 법선
    assert dot3(nrm, sub(V["G"], V["A"])) == 0                        # 네 점이 한 평면 위
    cos2 = F(dot3(nrm, (0, 0, 1)) ** 2, n2(nrm))
    ans = F(q, e)
    assert ans * ans == cos2
    area = S.sqrt(n2(nrm))                                            # 직사각형 ABGH 의 넓이 = |AB × AH|
    assert area == S(p * e) and F(p * q, p * e) == ans                # 정사영(EFGH)의 넓이 ÷ 원래 넓이
    ch, k = mcn(r, ans, [F(h, e), F(q, q + h), F(h, q) if h < q else F(q, h), F(p, e) if p < e else F(1, 2), F(q, e + 1)], lo=0, hi=1)
    return dict(type="mc", prompt="그림과 같이 %s = %d, %s = %d, %s = %d인 직육면체 ABCD-EFGH에서 평면 ABGH와 평면 EFGH가 이루는 각의 크기를 θ라 할 때, cos θ의 값은?"
                       % (ov("AB"), p, ov("AD"), q, ov("AE"), h), figure=G3.box_svg(p, q, h, extra=[("A", "H"), ("B", "G")]), choices=ch, answer=k,
                why="두 평면의 교선은 GH이고 AH ⊥ GH, EH ⊥ GH이므로 θ = ∠AHE. AH = √(%d^2 + %d^2) = %d, cos θ = EH ÷ AH = %s. (직사각형 ABGH의 넓이 %d, 정사영 EFGH의 넓이 %d의 비로 구해도 된다.)"
                    % (q, h, e, plain(ans), p * e, p * q),
                topic="이면각의 크기 (직육면체)", level="상")


CYL = [(3, 8, 10), (4, 6, 10), (4, 15, 17), (5, 24, 26), (6, 5, 13), (6, 16, 20), (8, 12, 20), (9, 24, 30), (10, 15, 25), (12, 7, 25), (12, 10, 26), (2, 3, 5), (3, 8, 10), (6, 9, 15), (8, 30, 34), (15, 16, 34)]
CYL = sorted({c for c in CYL if (2 * c[0]) ** 2 + c[1] ** 2 == c[2] ** 2})


def piform(v):
    v = F(v)
    return "π" if v == 1 else fs(v) + "π"


def q12(r):
    rad, d, major = r.choice(CYL)
    cos = F(2 * rad, major)
    ans = F(rad * rad) / cos
    assert ans == F(rad * major, 2)                                    # 타원(반지름 rad, major/2)의 넓이 계수
    assert abs(math.pi * rad * rad * math.sqrt(1 + (d / (2 * rad)) ** 2) - float(ans) * math.pi) < 1e-9
    ch, k = mcn(r, ans, [F(rad * rad), F(rad * rad) * cos, F(rad * major), F(rad * d, 2), F(major * major, 4)], fmt=piform, lo=0)
    return dict(type="mc", prompt="밑면의 반지름의 길이가 %d인 원기둥을 밑면과 평행하지 않은 평면으로 잘랐더니 단면의 둘레 위의 점 중 밑면에서 가장 높은 점과 가장 낮은 점의 높이의 차가 %d%s. 이 단면의 넓이는? (단, 이 평면은 원기둥의 두 밑면과 만나지 않는다.)"
                       % (rad, d, "이었다" if str(d)[-1] in "013678" else "였다"), choices=ch, answer=k,
                why="단면과 밑면이 이루는 각 θ에 대하여 밑면의 지름 %d, 높이의 차 %d에서 cos θ = %d ÷ √(%d^2 + %d^2) = %s. 단면의 밑면 위로의 정사영이 밑면(넓이 %dπ)이므로 단면의 넓이는 %dπ ÷ %s = %s."
                    % (2 * rad, d, 2 * rad, 2 * rad, d, plain(cos), rad * rad, rad * rad, plain(cos), piform(ans)),
                topic="정사영의 넓이 활용 (모의고사 변형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    a, b, e, c, f = r.choice(G3.CHAIN)
    if r.random() < 0.5:
        a, b = b, a
    P, Q, R = (0, 0, a), (0, b, 0), (c, b, 0)
    assert n2(sub(P, Q)) == e * e and n2(sub(P, R)) == f * f and dot3(sub(P, Q), sub(R, Q)) == 0
    head = ("평면 α 위에 있지 않은 점 P에서 평면 α에 내린 수선의 발을 H, 점 H에서 평면 α 위의 직선 l에 내린 수선의 발을 Q라 하자. 직선 l 위의 점 R에 대하여 ")
    if r.random() < 0.5:
        return dict(type="short", prompt=head + "%s = %d, %s = %d, %s = %d일 때, 선분 PH의 길이를 구하시오." % (ov("PR"), f, ov("QR"), c, ov("HQ"), b),
                    answer=str(a), accept=[str(a)],
                    why="삼수선의 정리에서 PQ ⊥ l이므로 PQ = √(%d − %d) = %d. PH ⊥ HQ이므로 PH = √(%d − %d) = %d." % (f * f, c * c, e, e * e, b * b, a),
                    topic="삼수선의 정리", level="중")
    return dict(type="short", prompt=head + "%s = %d, %s = %d, %s = %d일 때, 선분 HQ의 길이를 구하시오." % (ov("PR"), f, ov("QR"), c, ov("PH"), a),
                answer=str(b), accept=[str(b)],
                why="삼수선의 정리에서 PQ ⊥ l이므로 PQ = √(%d − %d) = %d. PH ⊥ HQ이므로 HQ = √(%d − %d) = %d." % (f * f, c * c, e, e * e, a * a, b),
                topic="삼수선의 정리", level="중")


def s14(r):
    th = r.choice([30, 45, 60])
    k = r.randint(1, 4)
    tri = r.random() < 0.5
    if tri:
        s = 4 * k                                   # 정삼각형: 높이 2k√3
        ht = S(2 * k, 3)
        area = S(F(s * s, 4), 3)
        shape = "한 변의 길이가 %d인 정삼각형 ABC" % s
        pre = "변 BC의 중점을 M이라 하면 AM ⊥ BC이고 AM = %s. AH ⊥ α, AM ⊥ BC이므로 삼수선의 정리에서 HM ⊥ BC. 따라서 θ = ∠AMH이고" % ht.txt()
        hname = "AM"
    else:
        s = 2 * k                                   # 정사각형: AB = 2k
        ht = S(s)
        area = S(s * s)
        shape = "한 변의 길이가 %d인 정사각형 ABCD" % s
        pre = "AB ⊥ BC이고 AB = %d. AH ⊥ α, AB ⊥ BC이므로 삼수선의 정리에서 HB ⊥ BC. 따라서 θ = ∠ABH이고" % s
        hname = "AB"
    dist = ht * SIND[th]                             # A 에서 α 까지의 거리
    proj = area * COSD[th]
    # 좌표 검산: α: z = 0, BC 는 x축 위, A 의 높이 = ht sin θ
    assert abs(dist.val() - ht.val() * math.sin(math.radians(th))) < 1e-9
    assert abs(proj.val() - area.val() * math.sqrt(1 - (dist.val() / ht.val()) ** 2)) < 1e-9
    return dict(type="essay", prompt="%s의 변 BC가 평면 α 위에 있고, 점 A와 평면 α 사이의 거리가 %s이다. 이 도형을 포함하는 평면과 평면 α가 이루는 각의 크기 θ (0° < θ < 90°)와 이 도형의 평면 α 위로의 정사영의 넓이를 구하시오. (풀이 과정을 쓰시오.)"
                       % (shape, dist),
                answer="θ = %d°, 넓이 %s" % (th, proj.txt()), h=50,
                model="점 A에서 평면 α에 내린 수선의 발을 H라 하자. %s sin θ = AH ÷ %s = %s ÷ %s = %s이므로 θ = %d°. 도형의 넓이는 %s이므로 정사영의 넓이는 %s × cos %d° = %s."
                      % (pre, hname, dist.txt(), ht.txt(), SIND[th].txt(), th, area.txt(), area.txt(), th, proj.txt()),
                keyPoints=["%s = %s" % (hname, ht.txt()), "sin θ = %s, θ = %d°" % (SIND[th].txt(), th), "넓이 %s" % area.txt(), "정사영의 넓이 %s" % proj.txt()],
                rubric=[{"text": "교선 BC에 수직인 선분 %s (길이 %s), 점 A와 평면 α 사이의 거리를 이용해 sin θ = %s 임을 구함 (삼수선의 정리)" % (hname, ht.txt(), SIND[th].txt()), "points": 3},
                        {"text": "θ = %d°" % th, "points": 2},
                        {"text": "정사영의 넓이 = %s × cos %d° = %s" % (area.txt(), th, proj.txt()), "points": 3}],
                topic="이면각과 정사영의 넓이", level="중상")


def s15(r):
    a, h, e = r.choice(TRI + [(20, 21, 29), (18, 24, 30), (21, 28, 35), (16, 30, 34)])       # 밑면 한 변 2a, 높이 h, OM = e
    if r.random() < 0.5 and h <= 16:
        a, h = h, a
    O, A, B, Hc = (0, 0, h), (-a, -a, 0), (a, -a, 0), (0, 0, 0)
    M = (0, -a, 0)
    assert n2(sub(O, M)) == e * e and dot3(sub(O, M), sub(B, A)) == 0 and dot3(sub(Hc, M), sub(B, A)) == 0
    nrm = cross(sub(A, O), sub(B, O))                # 옆면 OAB 의 법선
    cos2 = F(dot3(nrm, (0, 0, 1)) ** 2, n2(nrm))
    cos = F(a, e)
    assert cos * cos == cos2
    lat = F(2 * a * e, 2)                            # 옆면 OAB 의 넓이
    assert F(n2(nrm), 4) == lat * lat
    proj = lat * cos
    assert proj == a * a                             # 삼각형 HAB 의 넓이
    return dict(type="essay", prompt="그림과 같이 밑면이 한 변의 길이가 %d인 정사각형 ABCD이고 높이가 %d인 정사각뿔 O-ABCD가 있다. 꼭짓점 O에서 밑면에 내린 수선의 발 H는 정사각형 ABCD의 두 대각선의 교점이다. "
                                     "모서리 AB의 중점을 M이라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 선분 OM의 길이를 구하고, OM ⊥ AB임을 설명하시오.\n(2) 옆면 OAB와 밑면 ABCD가 이루는 각의 크기를 θ라 할 때, cos θ의 값과 삼각형 OAB의 밑면 위로의 정사영의 넓이를 구하시오."
                                     % (2 * a, h),
                figure=pyr_svg(), answer="(1) OM = %d (2) cos θ = %s, 넓이 %d" % (e, plain(cos), proj), h=58,
                model="(1) HM = %d이고 OH ⊥ (밑면)이므로 OH ⊥ HM, OM = √{%d + %d} = %d. OH ⊥ (밑면), HM ⊥ AB이므로 삼수선의 정리에서 OM ⊥ AB. "
                      "(2) 두 평면의 교선 AB에 대하여 OM ⊥ AB, HM ⊥ AB이므로 θ = ∠OMH이고 cos θ = HM ÷ OM = %s. 삼각형 OAB의 넓이는 ½ × %d × %d = %d이므로 정사영의 넓이는 %d × %s = %d. (정사영은 삼각형 HAB이므로 ½ × %d × %d = %d%s 구해도 된다.)"
                      % (a, h * h, a * a, e, plain(cos), 2 * a, e, lat, lat, plain(cos), proj, 2 * a, a, proj, ro(proj)),
                keyPoints=["HM = %d, OM = %d" % (a, e), "삼수선의 정리: OH ⊥ 밑면, HM ⊥ AB → OM ⊥ AB", "θ = ∠OMH, cos θ = %s" % plain(cos), "정사영의 넓이 %d" % proj],
                rubric=[{"text": "HM = %d, OM = %d" % (a, e), "points": 3},
                        {"text": "(1) 삼수선의 정리(OH ⊥ 밑면, HM ⊥ AB)로 OM ⊥ AB를 설명 (이등변삼각형 OAB의 중선으로 설명해도 인정)", "points": 2},
                        {"text": "(2) θ = ∠OMH임을 알고 cos θ = %s" % plain(cos), "points": 3},
                        {"text": "(2) 정사영의 넓이 %d" % proj, "points": 2}],
                topic="삼수선의 정리와 이면각 (정사각뿔)", level="상")


def s16(r):
    p, q, bd = r.choice(G3.PYTH2)
    OH = F(p * q, bd)
    nice = [x for x in range(1, 16) if S.sqrt(OH * OH + x * x).rat()]
    h = r.choice(nice) if nice and r.random() < 0.6 else r.randint(2, 9)
    CH = S.sqrt(OH * OH + h * h)
    area = CH * F(bd, 2)
    cos = S(OH) / CH
    # 좌표 검산: O 원점, A(p,0,0), B(0,q,0), C(0,0,h)
    O3, A3, B3, C3 = (0, 0, 0), (p, 0, 0), (0, q, 0), (0, 0, h)
    u = sub(B3, A3)
    t = F(dot3(sub(O3, A3), u), n2(u))
    H3 = tuple(A3[i] + t * u[i] for i in range(3))
    assert n2(sub(H3, O3)) == OH * OH and n2(sub(H3, C3)) == CH.sq() and dot3(sub(H3, C3), u) == 0
    cr = cross(sub(A3, C3), sub(B3, C3))
    assert F(n2(cr), 4) == area.sq()
    assert F(dot3(cr, (0, 0, 1)) ** 2, n2(cr)) == cos.sq()                 # 법선으로 구한 cos^2
    assert (S(F(p * q, 2)) / area) == cos                                   # 정사영(삼각형 OAB) 넓이 ÷ 삼각형 ABC 넓이
    return dict(type="essay", prompt="그림과 같이 세 모서리 OA, OB, OC가 서로 수직인 사면체 O-ABC에서 %s = %d, %s = %d, %s = %d이다. 점 O에서 선분 AB에 내린 수선의 발을 H라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                                     "(1) 선분 OH의 길이를 구하시오.\n(2) CH ⊥ AB임을 설명하고, 삼각형 ABC의 넓이를 구하시오.\n(3) 평면 ABC와 평면 OAB가 이루는 각의 크기를 θ라 할 때, cos θ의 값을 구하시오."
                                     % (ov("OA"), p, ov("OB"), q, ov("OC"), h),
                figure=tet_svg(), answer="(1) %s (2) %s (3) %s" % (plain(OH), area.txt(), cos.txt()), h=74,
                model="(1) AB = √{%d + %d} = %d. 직각삼각형 OAB의 넓이에서 ½ × %d × OH = ½ × %d × %d이므로 OH = %s. "
                      "(2) OC ⊥ OA, OC ⊥ OB이므로 OC ⊥ (평면 OAB). OH ⊥ AB이므로 삼수선의 정리에서 CH ⊥ AB. CH = √{OH^2 + OC^2} = √{%s + %d} = %s. 삼각형 ABC의 넓이는 ½ × %d × %s = %s. "
                      "(3) 교선 AB에 대하여 CH ⊥ AB, OH ⊥ AB이므로 θ = ∠CHO. cos θ = OH ÷ CH = %s. (삼각형 ABC의 평면 OAB 위로의 정사영이 삼각형 OAB이므로 넓이의 비 %s ÷ %s로 구해도 된다.)"
                      % (p * p, q * q, bd, bd, p, q, plain(OH), plain(OH * OH), h * h, CH.txt(), bd, CH.txt(), area.txt(), cos.txt(), plain(F(p * q, 2)), area.txt()),
                keyPoints=["AB = %d, OH = %s" % (bd, plain(OH)), "OC ⊥ 평면 OAB, OH ⊥ AB → CH ⊥ AB (삼수선의 정리)", "CH = %s" % CH.txt(), "넓이 %s" % area.txt(), "cos θ = %s" % cos.txt()],
                rubric=[{"text": "AB = %d" % bd, "points": 2}, {"text": "(1) OH = %s" % plain(OH), "points": 3},
                        {"text": "(2) OC ⊥ (평면 OAB), OH ⊥ AB이므로 삼수선의 정리에서 CH ⊥ AB임을 설명", "points": 2},
                        {"text": "(2) CH = %s" % CH.txt(), "points": 2}, {"text": "(2) 삼각형 ABC의 넓이 %s" % area.txt(), "points": 2},
                        {"text": "(3) cos θ = %s (θ = ∠CHO 또는 정사영의 넓이 이용)" % cos.txt(), "points": 3}],
                topic="삼수선의 정리·이면각·정사영 (사면체)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
