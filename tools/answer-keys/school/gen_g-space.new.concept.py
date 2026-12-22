#!/usr/bin/env python3
"""기하-05 「직선과 평면의 위치 관계」(g-space, 새 범위) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 기하-2팀, 2026-12-22).
범위: 평면의 결정 조건, 직선·평면의 위치 관계, 꼬인 위치의 두 직선이 이루는 각, 직선과 평면의 수직, 삼수선의 정리, 이면각, 정사영.
공간좌표(거리·내분점·구)는 다음 단원(g-coord)이라 문제에 쓰지 않는다. (코드 안의 검산에만 좌표를 쓴다.)
빈칸 1~8과 서술 1번은 옛 개념 생성기(gen_g-space.concept.py)의 범위 안 문항을 그대로 가져왔다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import itertools
import math
from stage_common import run_concept, F, fs, plain
from g2_lib import _load, G3, S, ov, eul, wa, ga, ro, sub, dot3, cross, n2, num, acc

OLD = _load("g2_space_concept_old", "gen_g-space.concept.py")
META = dict(unit="g-space", tag="기하-05", title="직선과 평면의 위치 관계", grade="기하·미적분2")

CUBE, EDGES, CUBE_NOTE = OLD.CUBE, OLD.EDGES, OLD.CUBE_NOTE
FACES = {"ABCD": (0, 0, 1), "EFGH": (0, 0, 1), "ABFE": (0, 1, 0), "DCGH": (0, 1, 0), "AEHD": (1, 0, 0), "BFGC": (1, 0, 0)}     # 면 → 법선
FDIAG = ["AC", "BD", "EG", "FH", "AF", "BE", "DG", "CH", "AH", "DE", "BG", "CF"]                                               # 면의 대각선
for _f in FACES:                                                    # 면의 네 꼭짓점이 정말 그 법선에 수직인 한 평면 위에 있는지
    assert len({dot3(CUBE[c], FACES[_f]) for c in _f}) == 1
COSV = {30: S(F(1, 2), 3), 45: S(F(1, 2), 2), 60: S(F(1, 2))}
TRI = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20), (7, 24, 25), (10, 24, 26), (15, 20, 25)]


def line_face(seg, face):
    """정육면체의 직선 seg 와 면 face: 'in'(포함) / 'par'(평행) / 'perp'(수직) / 'cut'(비스듬히 만남)"""
    d = sub(CUBE[seg[1]], CUBE[seg[0]])
    nrm = FACES[face]
    if dot3(d, nrm) == 0:
        return "in" if dot3(CUBE[seg[0]], nrm) == dot3(CUBE[face[0]], nrm) else "par"
    return "perp" if cross(d, nrm) == (0, 0, 0) else "cut"


# ------------------------------------------------------------------ 빈칸 (1~8: 옛 생성기에서 범위 안 문항)
b1, b2, b3, b4, b5, b6, b7, b8 = OLD.b1, OLD.b2, OLD.b3, OLD.b4, OLD.b5, OLD.b6, OLD.b7, OLD.b8


def b9(r):
    a, b, e, c, f = r.choice(G3.CHAIN)
    if r.random() < 0.5:
        a, b = b, a
    P, Q, R = (0, 0, a), (0, b, 0), (c, b, 0)                         # α: z = 0, l: y = b, H = 원점
    assert n2(sub(P, Q)) == e * e and n2(sub(P, R)) == f * f and dot3(sub(P, Q), sub(R, Q)) == 0
    head = "PH ⊥ α, HQ ⊥ l (l은 α 위의 직선, Q는 l 위의 점)이고 "
    if r.random() < 0.5:
        return dict(prompt=head + "%s = %d, %s = %d이면 %s = ( )이다." % (ov("PH"), a, ov("HQ"), b, ov("PQ")), answer=str(e), accept=[], topic="삼수선의 정리(길이)",
                    why="직각삼각형 PHQ에서 √(%d + %d) = %d" % (a * a, b * b, e))
    return dict(prompt="PH ⊥ α, HQ ⊥ l이고 l 위의 점 R에 대하여 %s = %d, %s = %d이면 %s = ( )이다." % (ov("PQ"), e, ov("QR"), c, ov("PR")), answer=str(f), accept=[],
                topic="삼수선의 정리(길이)", why="삼수선의 정리에서 PQ ⊥ l이므로 √(%d + %d) = %d" % (e * e, c * c, f))


DIH = [("직선 l을 공유하는 두 반평면 α, β로 이루어진 도형을 ( )이라 한다.", "이면각", []),
       ("두 평면이 이루는 각의 크기가 90°일 때, 두 평면은 서로 ( )이라 한다.", "수직", ["⊥"]),
       ("직선 l이 평면 α에 수직이고 평면 β가 직선 l을 포함하면 α ( ) β이다.", "⊥", ["수직"]),
       ("이면각의 크기는 각 반평면 위에서 교선에 ( )인 두 반직선이 이루는 각의 크기이다.", "수직", ["⊥"]),
       ("평면 α와 수직으로 만나는 직선을 평면 α의 ( )이라 한다.", "수선", []),
       ("점 P에서 평면 α에 내린 수선이 α와 만나는 점을 ( )이라 한다.", "수선의 발", ["수선의발"])]


def b10(r):
    p, a, ac = r.choice(DIH)
    return dict(prompt=p, answer=a, accept=ac, topic="이면각·수선 용어", wide=False)


def b11(r):
    while True:
        seg = r.choice(EDGES + FDIAG)
        ask = r.choice(["par", "perp", "in"])
        cnt = sum(1 for f in FACES if line_face(seg, f) == ask)
        if cnt >= 1:
            break
    word = {"par": "직선 %s%s 평행한 면" % (seg, wa(seg[1])), "perp": "직선 %s%s 수직인 면" % (seg, wa(seg[1])), "in": "직선 %s%s 포함하는 면" % (seg, eul(seg[1]))}[ask]
    tot = {k: sum(1 for f in FACES if line_face(seg, f) == k) for k in ("in", "par", "perp", "cut")}
    assert sum(tot.values()) == 6
    return dict(prompt="%s에서 %s은 ( )개이다." % (CUBE_NOTE, word), answer=str(cnt), accept=["%d개" % cnt], topic="직선과 면의 위치 관계",
                why="포함 %d, 평행 %d, 수직 %d, 그 밖에 만남 %d" % (tot["in"], tot["par"], tot["perp"], tot["cut"]))


def b12(r):
    th = r.choice([30, 45, 60])
    k = r.randint(1, 6)
    L = S(2 * k)
    Lp = L * COSV[th]
    assert abs(math.degrees(math.acos(Lp.val() / L.val())) - th) < 1e-9
    return dict(prompt="길이가 %s인 선분의 정사영의 길이가 %s이면 선분과 평면이 이루는 각은 ( )°이다." % (L, Lp), answer=str(th), accept=["%d°" % th],
                topic="정사영의 길이(각 구하기)", why="cos θ = %s ÷ %s = %s" % (Lp.txt(), L.txt(), COSV[th].txt()))


def b13(r):
    while True:
        seg = r.choice(EDGES + FDIAG)
        face = r.choice(list(FACES))
        kind = line_face(seg, face)
        if kind in ("perp", "cut"):
            break
    d = sub(CUBE[seg[1]], CUBE[seg[0]])
    sin2 = F(dot3(d, FACES[face]) ** 2, n2(d) * n2(FACES[face]))
    ang = {F(1): 90, F(1, 2): 45}[sin2]
    return dict(prompt="%s에서 직선 %s%s 평면 %s가 이루는 각의 크기는 ( )°이다." % (CUBE_NOTE, seg, wa(seg[1]), face), answer=str(ang), accept=["%d°" % ang],
                topic="직선과 평면이 이루는 각", why="직선의 평면 위로의 정사영과 이루는 각")


def b14(r):
    while True:
        s0 = r.choice([6, 8, 9, 10, 12, 15, 16, 18, 20, 24])
        s1 = r.randint(2, s0 - 1)
        c = F(s1, s0)
        if c.denominator <= 6:
            break
    return dict(prompt="넓이가 %d인 도형의 정사영의 넓이가 %d이면 두 평면이 이루는 각 θ에 대하여 cos θ = ( )" % (s0, s1),
                answer=plain(c), accept=acc(c), topic="정사영의 넓이(각 구하기)", why="S′ = S cos θ에서 cos θ = %d/%d" % (s1, s0))


def b15(r):
    a, b, c = r.choice(TRI)
    if r.random() < 0.5:
        a, b = b, a
    return dict(prompt="PH ⊥ α (H, Q는 α 위의 점)이고 %s = %d, %s = %d이면 %s = ( )이다." % (ov("PH"), a, ov("PQ"), c, ov("HQ")),
                answer=str(b), accept=[], topic="수선과 정사영", why="P에서 α에 내린 수선의 발 H에 대하여 HQ = √(%d − %d) = %d" % (c * c, a * a, b))


# ------------------------------------------------------------------ 서술형
def e1(r):
    it = OLD.e1(r)
    it["h"] = 55
    return it


def e2(r):
    a, b, e, c, f = r.choice(G3.CHAIN)
    if r.random() < 0.5:
        a, b = b, a
    P, Q, R = (0, 0, a), (0, b, 0), (c, b, 0)
    assert n2(sub(P, Q)) == e * e and n2(sub(P, R)) == f * f and dot3(sub(P, Q), sub(R, Q)) == 0
    return dict(prompt="삼수선의 정리를 쓰고, 다음에서 선분 PQ와 선분 PR의 길이를 구하시오.\n평면 α 밖의 점 P에서 α에 내린 수선의 발을 H, H에서 α 위의 직선 l에 내린 수선의 발을 Q, 직선 l 위의 점을 R이라 할 때 "
                       "%s = %d, %s = %d, %s = %d이다." % (ov("PH"), a, ov("HQ"), b, ov("QR"), c),
                model="삼수선의 정리: 평면 α 밖의 점 P, α 위의 직선 l, l 위의 점 Q, α 위의 점 H에 대하여 PH ⊥ α, HQ ⊥ l이면 PQ ⊥ l이다. "
                      "PH ⊥ α이므로 PH ⊥ HQ이고 PQ = √{%d + %d} = %d. 삼수선의 정리에서 PQ ⊥ l이므로 삼각형 PQR은 직각삼각형이고 PR = √{%d + %d} = %d."
                      % (a * a, b * b, e, e * e, c * c, f),
                keyPoints=["PH ⊥ α, HQ ⊥ l이면 PQ ⊥ l", "PQ = %d" % e, "PR = %d" % f],
                rubric=[{"text": "삼수선의 정리(PH ⊥ α, HQ ⊥ l이면 PQ ⊥ l)를 바르게 씀", "points": 2},
                        {"text": "PQ = %d" % e, "points": 1},
                        {"text": "PQ ⊥ l임을 이용하여 PR = %d" % f, "points": 2}], h=55)


def e3(r):
    th = r.choice([30, 45, 60])
    shape = r.choice(["정삼각형", "정사각형", "직사각형"])
    s = r.choice([2, 4, 6, 8])
    if shape == "정삼각형":
        A0 = S(F(s * s, 4), 3); desc = "한 변의 길이가 %d인 정삼각형" % s; how = "[[√{3}/4]] × %d^2" % s
    elif shape == "정사각형":
        A0 = S(s * s); desc = "한 변의 길이가 %d인 정사각형" % s; how = "%d^2" % s
    else:
        t = r.choice([x for x in (3, 5, 7) if x != s]); A0 = S(s * t); desc = "가로, 세로의 길이가 각각 %d, %d인 직사각형" % (s, t); how = "%d × %d" % (s, t)
    ans = A0 * COSV[th]
    assert abs(ans.val() - A0.val() * math.cos(math.radians(th))) < 1e-9
    return dict(prompt="정사영의 넓이에 대한 공식을 쓰고, 이루는 각의 크기가 %d°인 두 평면 α, β에 대하여 평면 α 위의 %s의 평면 β 위로의 정사영의 넓이를 구하시오." % (th, desc),
                model="평면 α 위의 넓이가 S인 도형의 평면 β 위로의 정사영의 넓이를 S′, 두 평면이 이루는 각의 크기를 θ라 하면 S′ = S cos θ이다. "
                      "도형의 넓이는 %s = %s이고 cos %d° = %s이므로 정사영의 넓이는 %s × %s = %s." % (how, A0, th, COSV[th], A0, COSV[th], ans),
                keyPoints=["S′ = S cos θ", "넓이 %s" % A0.txt(), "정사영의 넓이 %s" % ans.txt()],
                rubric=[{"text": "정사영의 넓이 S′ = S cos θ를 씀", "points": 2},
                        {"text": "처음 도형의 넓이 %s" % A0.txt(), "points": 1},
                        {"text": "cos %d° = %s를 곱하여 정사영의 넓이 %s" % (th, COSV[th].txt(), ans.txt()), "points": 2}], h=55)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
