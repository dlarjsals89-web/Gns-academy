#!/usr/bin/env python3
"""중1-08 입체도형의 성질 (m1-solid) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 7)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t7lib import *

META = dict(unit="m1-solid", tag="중1-08", title="입체도형의 성질", grade="중1")

NM = {3: "삼", 4: "사", 5: "오", 6: "육", 7: "칠", 8: "팔", 9: "구", 10: "십"}
KIND = {"기둥": lambda n: (2 * n, 3 * n, n + 2), "뿔": lambda n: (n + 1, 2 * n, n + 1), "뿔대": lambda n: (2 * n, 3 * n, n + 2)}   # (꼭짓점, 모서리, 면)
REG = {  # 이름: (면의 모양, 한 꼭짓점에 모인 면, 면, 모서리, 꼭짓점)
    "정사면체": ("정삼각형", 3, 4, 6, 4), "정육면체": ("정사각형", 3, 6, 12, 8), "정팔면체": ("정삼각형", 4, 8, 12, 6),
    "정십이면체": ("정오각형", 3, 12, 30, 20), "정이십면체": ("정삼각형", 5, 20, 30, 12)}
DUAL = {"정사면체": "정사면체", "정육면체": "정팔면체", "정팔면체": "정육면체", "정십이면체": "정이십면체", "정이십면체": "정십이면체"}
for _n, (_s, _k, _f, _e, _v) in REG.items():
    assert _v - _e + _f == 2 and _f * int({"정삼각형": 3, "정사각형": 4, "정오각형": 5}[_s]) == 2 * _e == _v * _k
QN = ["꼭짓점", "모서리", "면"]


def solid(n, k):
    return NM[n] + "각" + k


def piw(c, extra=()):
    return [x for x in extra]


def pmc(r, ans, wrong):
    """π 계수 보기"""
    return mc(r, F(ans), [F(w) for w in wrong], fmt=pi_s, lo=0)


# ------------------------------------------------------------------ 선택형
def q1(r):
    k = r.choice(list(KIND)); n = r.randint(4, 9)
    i, j = r.sample(range(3), 2)
    vef = KIND[k](n)
    ans = vef[i] + vef[j]
    others = [KIND[k2](n) for k2 in KIND if k2 != k]
    wrong = [o[i] + o[j] for o in others] + [vef[i] + vef[3 - i - j], vef[j] + vef[3 - i - j], sum(vef), ans + 2, ans - 2]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%s의 %s의 개수와 %s의 개수의 합은?" % (solid(n, k), QN[i], QN[j]), choices=ch, answer=a,
                why="%s: 꼭짓점 %d개, 모서리 %d개, 면 %d개. %d + %d = %d." % (solid(n, k), vef[0], vef[1], vef[2], vef[i], vef[j], ans),
                topic="다면체의 구성 요소", level="하")


POLY = ["삼각기둥", "사각뿔", "정육면체", "오각뿔대", "정팔면체", "육각기둥", "삼각뿔대", "직육면체", "오각기둥"]
ROT = ["원기둥", "원뿔", "구", "원뿔대", "반구"]


def q2(r):
    if r.random() < 0.5:
        ans = r.choice(ROT); wrong = r.sample(POLY, 4)
        pr = "다음 입체도형 중 회전체인 것은?"
    else:
        ans = r.choice(ROT); wrong = r.sample(POLY, 4)
        pr = "다음 입체도형 중 다면체가 아닌 것은?"
    ch, a = pick(r, ans, wrong)
    return dict(type="mc", prompt=pr, choices=ch, answer=a, why="%s는 평면도형을 한 직선을 축으로 회전시켜 만든 회전체이고, 나머지는 다각형인 면으로만 둘러싸인 다면체이다." % ans,
                topic="다면체와 회전체", level="하")


def reg_statements(r):
    T, Fs = [], []
    for nm, (shape, k, f, e, v) in REG.items():
        T.append("%s의 면의 모양은 %s이다." % (nm, shape))
        Fs.append("%s의 면의 모양은 %s이다." % (nm, r.choice([s for s in ("정삼각형", "정사각형", "정오각형", "정육각형") if s != shape])))
        T.append("%s의 한 꼭짓점에 모인 면의 개수는 %d이다." % (nm, k))
        Fs.append("%s의 한 꼭짓점에 모인 면의 개수는 %d이다." % (nm, r.choice([x for x in (3, 4, 5, 6) if x != k])))
        T.append("%s의 모서리의 개수는 %d이다." % (nm, e))
        Fs.append("%s의 모서리의 개수는 %d이다." % (nm, r.choice([x for x in (6, 8, 12, 20, 24, 30) if x != e])))
        T.append("%s의 꼭짓점의 개수는 %d이다." % (nm, v))
        Fs.append("%s의 꼭짓점의 개수는 %d이다." % (nm, r.choice([x for x in (4, 6, 8, 12, 20) if x != v])))
    T += ["정다면체의 종류는 다섯 가지뿐이다.", "면의 모양이 정삼각형인 정다면체는 세 가지이다."]
    Fs += ["면의 모양이 정육각형인 정다면체가 있다.", "면의 모양이 정삼각형인 정다면체는 네 가지이다.", "정다면체의 종류는 여섯 가지이다."]
    return T, Fs


def q3(r):
    T, Fs = reg_statements(r)
    want_false = r.random() < 0.6
    ch, a = odd_one(r, T, Fs, want_false)
    return dict(type="mc", prompt="정다면체에 대한 설명으로 %s 것은?" % ("옳지 않은" if want_false else "옳은"), choices=ch, answer=a,
                why="정다면체 표(면의 모양, 한 꼭짓점에 모인 면의 개수, 면·모서리·꼭짓점의 개수)로 확인한다. 정답: %s" % ch[int(a) - 1],
                topic="정다면체", level="하")


def q4(r):
    rr, h = r.randint(2, 6), r.randint(3, 10)
    if r.random() < 0.5:
        ans = rr * rr * h; what = "부피"; un = "cm^3"
        wrong = [2 * rr * h, F(rr * rr * h, 3), 2 * rr * rr * h, rr * h * h, 2 * rr * rr + 2 * rr * h]
        why = "π × %d^2 × %d = %dπ" % (rr, h, ans)
    else:
        ans = 2 * rr * rr + 2 * rr * h; what = "겉넓이"; un = "cm^2"
        wrong = [rr * rr + 2 * rr * h, 2 * rr * h, 2 * rr * rr + rr * h, rr * rr * h, 2 * rr * rr + 2 * rr * h * 2]
        why = "2 × π × %d^2 + 2π × %d × %d = %dπ" % (rr, rr, h, ans)
    ch, a = pmc(r, ans, wrong)
    return dict(type="mc", prompt="밑면의 반지름의 길이가 %d cm, 높이가 %d cm인 원기둥의 %s은? (단위: %s)" % (rr, h, what, un),
                choices=ch, answer=a, why=why, topic="원기둥의 겉넓이와 부피", level="하")


def q5(r):
    rr = r.randint(2, 6); l = r.randint(rr + 2, rr + 8)
    ans = rr * rr + rr * l
    wrong = [rr * l, rr * rr + 2 * rr * l, 2 * rr * rr + rr * l, rr * rr + l * l, 2 * rr * l, rr * l * 2 + 2 * rr * rr]
    ch, a = pmc(r, ans, wrong)
    return dict(type="mc", prompt="밑면의 반지름의 길이가 %d cm, 모선의 길이가 %d cm인 원뿔의 겉넓이는? (단위: cm^2)" % (rr, l),
                choices=ch, answer=a, why="밑넓이 %dπ + 옆넓이 [[1/2]] × %d × (2π × %d) = %dπ + %dπ = %dπ" % (rr * rr, l, rr, rr * rr, rr * l, ans),
                topic="원뿔의 겉넓이", level="중")


def rot_fig(kind, a, b, c=0):
    """회전축(세로 점선) 왼쪽에 놓인 평면도형. kind: rect(가로 a, 세로 b) tri(밑변 a, 높이 b) trap(아랫변 a, 윗변 c, 높이 b) hollow(축에서 c 떨어진 가로 a, 세로 b)"""
    s = min(70 / max(a + c, 1), 80 / b)
    X = lambda x: x * s; Y = lambda y: -y * s
    if kind == "rect":
        P = [(0, 0), (X(a), 0), (X(a), Y(b)), (0, Y(b))]
    elif kind == "tri":
        P = [(0, 0), (X(a), 0), (0, Y(b))]
    elif kind == "trap":
        P = [(0, 0), (X(a), 0), (X(c), Y(b)), (0, Y(b))]
    else:
        P = [(X(c), 0), (X(c + a), 0), (X(c + a), Y(b)), (X(c), Y(b))]
    body = [poly(P, fill="#eee"), ln((0, 12), (0, Y(b) - 12), dash=True, w=0.9), tx((-8, 10), "l", 11, italic=True)]
    if kind == "hollow":
        body += [tx(((X(c) + X(c + a)) / 2, 10), "%d cm" % a, 10), tx((X(c) / 2, 10), "%d cm" % c, 10), ln((0, 4), (X(c), 4), w=0.5),
                 tx((X(c + a) + 20, Y(b) / 2), "%d cm" % b, 10)]
    else:
        body += [tx((X(a) / 2, 10), "%d cm" % a, 10), tx((X(a) + 20, Y(b) / 2), "%d cm" % b, 10) if kind == "rect" else tx((-24, Y(b) / 2), "%d cm" % b, 10)]
        if kind == "trap":
            body.append(tx((max(X(c) / 2, 16), Y(b) - 8), "%d cm" % c, 10))
        body.append(right_mark((0, 0), (10, 0), (0, -10), 6))
    return fit(P + [(-36, 0), (X(a + c) + 40, 0), (0, Y(b) - 22), (0, 18)], "".join(body), pad=6, maxw=170, maxh=110)


def q6(r):
    kind = r.choice(["rect", "tri"])
    a, b = r.sample(range(2, 10), 2)
    if kind == "rect":
        ans = 2 * a * b; wrong = [a * b, 4 * a * b, 2 * a * b + 2, a * a * b, 2 * a + 2 * b]; shp = "직사각형"; sec = "가로 %d cm, 세로 %d cm인 직사각형" % (2 * a, b)
    else:
        ans = a * b; wrong = [F(a * b, 2), 2 * a * b, a * b + a, a * a, 4 * a * b]; shp = "직각삼각형"; sec = "밑변 %d cm, 높이 %d cm인 이등변삼각형" % (2 * a, b)
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="오른쪽 그림과 같은 %s을 직선 l을 회전축으로 하여 1회전 시킬 때 생기는 회전체를 회전축을 포함하는 평면으로 자른 단면의 넓이는? (단위: cm^2)" % shp,
                figure=rot_fig(kind, a, b), choices=ch, answer=an, why="단면은 %s이므로 넓이는 %d." % (sec, ans), topic="회전체의 단면", level="중")


def q7(r):
    if r.random() < 0.5:
        rr = r.randint(2, 7)
        ans = 3 * rr * rr; wrong = [2 * rr * rr, 4 * rr * rr, rr * rr, 5 * rr * rr, F(2 * rr ** 3, 3)]
        pr = "반지름의 길이가 %d cm인 반구의 겉넓이는? (단위: cm^2)" % rr
        why = "곡면 [[1/2]] × 4π × %d^2 = %dπ, 밑면 %dπ. 합 %dπ." % (rr, 2 * rr * rr, rr * rr, ans)
    else:
        rr = r.choice([3, 6, 3, 6, 9, 2, 4])
        ans = F(4 * rr ** 3, 3); wrong = [F(4 * rr ** 3), F(4 * rr * rr), F(2 * rr ** 3, 3), F(rr ** 3), F(8 * rr ** 3, 3)]
        pr = "반지름의 길이가 %d cm인 구의 부피는? (단위: cm^3)" % rr
        why = "[[4/3]]π × %d^3 = %s" % (rr, pi_p(ans))
    ch, a = pmc(r, ans, wrong)
    return dict(type="mc", prompt=pr, choices=ch, answer=a, why=why, topic="구의 겉넓이와 부피", level="중")


def q8(r):
    while True:
        k = r.choice(list(KIND))
        n = r.randint(4, 10)
        i, j = r.sample(range(3), 2)
        op = r.choice(["+", "-"])
        vef = KIND[k](n)
        val = vef[i] + vef[j] if op == "+" else vef[i] - vef[j]
        sols = [m for m in range(3, 40) if (KIND[k](m)[i] + KIND[k](m)[j] if op == "+" else KIND[k](m)[i] - KIND[k](m)[j]) == val]
        t = 3 - i - j
        if sols == [n] and val > 0:
            break
    ans = vef[t]
    wrong = [vef[i], vef[j], ans + 1, ans - 1, ans + 2, n]
    ch, a = mc(r, ans, wrong, lo=0)
    cond = "%s의 개수와 %s의 개수의 %s이 %d" % (QN[i], QN[j], "합" if op == "+" else "차", val)
    return dict(type="mc", prompt="%s인 각%s의 %s의 개수는?" % (cond, k, QN[t]), choices=ch, answer=a,
                why="n각%s의 꼭짓점·모서리·면은 %s. 조건에서 n = %d, 따라서 %s의 개수는 %d." % (
                    k, {"기둥": "2n, 3n, n + 2", "뿔": "n + 1, 2n, n + 1", "뿔대": "2n, 3n, n + 2"}[k], n, QN[t], ans),
                topic="다면체의 구성 요소", level="중")


def q9(r):
    while True:
        l = r.randint(5, 18); rr = r.randint(1, l - 1)
        ang = F(360 * rr, l)
        if ang.denominator == 1 and 60 <= ang <= 300:
            break
    ans = int(ang)
    wrong = [180 * rr // l if (180 * rr) % l == 0 else ans // 2, 360 - ans, ans + 30, ans - 30, ans * 2 if ans * 2 < 360 else ans - 60]
    ch, a = mc(r, ans, wrong, fmt=lambda v: "%d°" % v, lo=0, hi=359)
    return dict(type="mc", prompt="밑면의 반지름의 길이가 %d cm, 모선의 길이가 %d cm인 원뿔의 전개도에서 옆면인 부채꼴의 중심각의 크기는?" % (rr, l),
                choices=ch, answer=a, why="부채꼴의 호의 길이 = 밑면의 둘레: 2π × %d × [[x/360]] = 2π × %d, x = %d°." % (l, rr, ans),
                topic="원뿔의 전개도", level="상")


def q10(r):
    rr, h = r.randint(2, 6), r.randint(3, 10)
    ans = rr * rr + 2 * rr * h + 2 * rr * rr
    wrong = [2 * rr * rr + 2 * rr * h + 2 * rr * rr, rr * rr + 2 * rr * h + 4 * rr * rr, 2 * rr * h + 2 * rr * rr, rr * rr + rr * h + 2 * rr * rr, rr * rr + 2 * rr * h + rr * rr]
    s = min(90 / (2 * rr), 70 / (h + rr))
    R, H = rr * s, h * s
    e = R * 0.28
    body = ['<path d="M%.1f,0 A%.1f,%.1f 0 0,0 %.1f,0" fill="none" stroke="#000"/>' % (-R, R, e, R),
            '<path d="M%.1f,0 A%.1f,%.1f 0 0,1 %.1f,0" fill="none" stroke="#000" stroke-dasharray="3,2"/>' % (-R, R, e, R),
            ln((-R, 0), (-R, -H)), ln((R, 0), (R, -H)),
            '<path d="M%.1f,%.1f A%.1f,%.1f 0 0,0 %.1f,%.1f" fill="none" stroke="#000"/>' % (-R, -H, R, e, R, -H),
            '<path d="M%.1f,%.1f A%.1f,%.1f 0 0,1 %.1f,%.1f" fill="none" stroke="#000" stroke-dasharray="3,2"/>' % (-R, -H, R, e, R, -H),
            '<path d="M%.1f,%.1f A%.1f,%.1f 0 0,1 %.1f,%.1f" fill="none" stroke="#000"/>' % (-R, -H, R, R, R, -H),
            ln((0, 0), (R, 0), dash=True, w=0.6), tx((R / 2, 8), "%d cm" % rr, 10), tx((R + 20, -H / 2), "%d cm" % h, 10)]
    fig = fit([(-R, 0), (R + 34, 0), (0, -H - R), (0, 12)], "".join(body), pad=6, maxw=150, maxh=120)
    ch, a = pmc(r, ans, wrong)
    return dict(type="mc", prompt="오른쪽 그림은 밑면의 반지름의 길이가 %d cm, 높이가 %d cm인 원기둥 위에 반지름의 길이가 %d cm인 반구를 붙여 만든 입체도형이다. 이 입체도형의 겉넓이는? (단위: cm^2)" % (rr, h, rr),
                figure=fig, choices=ch, answer=a,
                why="밑면 %dπ + 원기둥 옆면 2π × %d × %d = %dπ + 반구 곡면 2π × %d^2 = %dπ. 합 %dπ." % (rr * rr, rr, h, 2 * rr * h, rr, 2 * rr * rr, ans),
                topic="입체도형의 겉넓이", level="상")


def q11(r):
    if r.random() < 0.5:
        while True:
            a, c, h = r.randint(3, 8), r.randint(1, 6), r.randint(3, 9)
            if c < a:
                break
        # 원뿔대 = 큰 원뿔 − 작은 원뿔 (닮음 없이: 큰 원뿔 높이 H, H : (H − h) = a : c)
        H = F(a * h, a - c)
        ans = F(a * a, 3) * H - F(c * c, 3) * (H - h)
        assert ans == F(h * (a * a + a * c + c * c), 3)
        wrong = [F(a * a, 3) * H, F(h * (a * a + c * c), 2), F(h * (a * a + c * c), 3), a * a * h - c * c * h, F(h * (a * a + a * c + c * c))]
        fig = rot_fig("trap", a, h, c)
        pr = "오른쪽 그림과 같은 사다리꼴을 직선 l을 회전축으로 하여 1회전 시킬 때 생기는 회전체의 부피는? (단위: cm^3)"
        why = "원뿔대. 큰 원뿔(반지름 %d, 높이 %s)에서 작은 원뿔(반지름 %d, 높이 %s)을 빼면 %s." % (a, plain(H), c, plain(H - h), pi_p(ans))
    else:
        a, c, h = r.randint(2, 5), r.randint(1, 4), r.randint(3, 9)
        R = a + c
        ans = F(R * R * h - c * c * h)
        wrong = [F(a * a * h), F(R * R * h), F(R * R * h + c * c * h), F((R - c) * (R - c) * h * 2), F(R * R * h - c * h)]
        fig = rot_fig("hollow", a, h, c)
        pr = "오른쪽 그림과 같은 직사각형을 직선 l을 회전축으로 하여 1회전 시킬 때 생기는 회전체의 부피는? (단위: cm^3)"
        why = "반지름 %d인 원기둥에서 반지름 %d인 원기둥을 뺀다: π × %d^2 × %d − π × %d^2 × %d = %s." % (R, c, R, h, c, h, pi_p(ans))
    ch, an = pmc(r, ans, wrong)
    return dict(type="mc", prompt=pr, figure=fig, choices=ch, answer=an, why=why, topic="회전체의 부피", level="상")


def q12(r):
    nm = r.choice(list(REG))
    d = DUAL[nm]
    t = r.randrange(3)        # 0 면, 1 모서리, 2 꼭짓점 (만든 입체의)
    ans = REG[d][2 + t]
    q = ["면", "모서리", "꼭짓점"][t]
    # 확인: 만든 입체의 꼭짓점 = 원래 면의 개수, 면 = 원래 꼭짓점의 개수, 모서리 = 원래 모서리
    assert REG[d][4] == REG[nm][2] and REG[d][2] == REG[nm][4] and REG[d][3] == REG[nm][3]
    wrong = [REG[nm][2 + t], REG[nm][2 + (2 - t)] if t != 1 else REG[nm][3] * 2, ans + 2, ans * 2, ans - 2, REG[d][2 + (t + 1) % 3]]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%s의 각 면의 한가운데에 있는 점을 꼭짓점으로 하는 입체도형을 만들 때, 이 입체도형의 %s의 개수는?" % (nm, q),
                choices=ch, answer=a, why="%s의 면 %d개의 한가운데 점이 꼭짓점이 되어 %s가 만들어진다. %s의 %s의 개수는 %d." % (nm, REG[nm][2], d, d, q, ans),
                topic="정다면체", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    if r.random() < 0.5:
        rr = r.choice([3, 6, 9, 3, 6])
        ans = F(4 * rr ** 3, 3); pr = "반지름의 길이가 %d cm인 구의 부피를 구하시오." % rr; un = "cm^3"
        why = "[[4/3]]π × %d^3 = %s" % (rr, pi_p(ans))
    else:
        rr, h = r.randint(2, 7), r.choice([3, 6, 9, 12])
        ans = F(rr * rr * h, 3); pr = "밑면의 반지름의 길이가 %d cm, 높이가 %d cm인 원뿔의 부피를 구하시오." % (rr, h); un = "cm^3"
        why = "[[1/3]] × π × %d^2 × %d = %s" % (rr, h, pi_p(ans))
    return dict(type="short", prompt=pr, answer=pi_p(ans), accept=[pi_p(ans), pi_p(ans) + " cm^3"], unit="cm³", why=why, topic="구·원뿔의 부피", level="중")


def s14(r):
    while True:
        l = r.randint(6, 15); ang = r.choice([60, 72, 90, 120, 135, 144, 150, 180, 200, 216, 240, 270])
        rr = F(l * ang, 360)
        if rr.denominator == 1:
            rr = int(rr); break
    ans = rr * rr + rr * l
    pr = "모선의 길이가 %d cm인 원뿔의 전개도에서 옆면인 부채꼴의 중심각의 크기가 %d°일 때, 이 원뿔의 겉넓이를 구하시오. (풀이 과정을 쓰시오.)" % (l, ang)
    return dict(type="essay", prompt=pr, answer="%dπ cm^2" % ans, h=42,
                model="밑면의 반지름을 r라 하면 부채꼴의 호의 길이와 밑면의 둘레가 같으므로 2π × %d × [[%d/360]] = 2πr, r = %d. 겉넓이 = π × %d^2 + π × %d × %d = %dπ + %dπ = %dπ (cm^2)." % (
                    l, ang, rr, rr, rr, l, rr * rr, rr * l, ans),
                keyPoints=["호의 길이 = 밑면의 둘레", "r = %d" % rr, "%dπ" % ans],
                rubric=[{"text": "부채꼴의 호의 길이와 밑면의 둘레가 같음을 이용한 식", "points": 3}, {"text": "밑면의 반지름 %d cm" % rr, "points": 2},
                        {"text": "겉넓이 %dπ cm^2" % ans, "points": 3}],
                topic="원뿔의 전개도와 겉넓이", level="중상")


def s15(r):
    while True:
        a, b = r.randint(2, 9), r.randint(2, 9)
        if a != b and (a * a * b) % 3 == 0:
            break
    V1 = F(a * a * b, 3); V2 = F(b * b * a, 3)
    g = gcd(a, b)
    ra, rb = a // g, b // g
    assert V1 / V2 == F(ra, rb)
    pr = ("오른쪽 그림과 같이 ∠C = 90°이고 BC = %d cm, AC = %d cm인 직각삼각형 ABC가 있다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
          "(1) 변 AC를 회전축으로 하여 1회전 시킬 때 생기는 회전체의 부피를 구하시오.\n(2) (1)의 부피와, 변 BC를 회전축으로 하여 1회전 시킬 때 생기는 회전체의 부피의 비를 가장 간단한 자연수의 비로 나타내시오.") % (a, b)
    s = min(80 / a, 70 / b)
    C, B, A = (0, 0), (a * s, 0), (0, -b * s)
    fig = fit([C, B, A, (-22, 0)], poly([C, B, A], fill="#eee") + right_mark(C, B, A, 6) + lab(C, (B[0] / 2, A[1] / 2), "C") + lab(B, (B[0] / 3, A[1] / 3), "B") + lab(A, (B[0] / 3, A[1] / 3), "A")
              + tx((B[0] / 2, 10), "%d cm" % a, 10) + tx((-16, A[1] / 2), "%d cm" % b, 10), pad=22, maxw=160, maxh=100)
    return dict(type="essay", prompt=pr, figure=fig, answer="(1) %s cm^3 (2) %d : %d" % (pi_p(V1), ra, rb), h=50,
                model="(1) 밑면의 반지름 %d, 높이 %d인 원뿔: [[1/3]] × π × %d^2 × %d = %s. (2) BC를 축으로 하면 반지름 %d, 높이 %d인 원뿔: [[1/3]] × π × %d^2 × %d = %s. 부피의 비 %s : %s = %d : %d." % (
                    a, b, a, b, pi_p(V1), b, a, b, a, pi_p(V2), pi_p(V1), pi_p(V2), ra, rb),
                keyPoints=["원뿔(반지름 %d, 높이 %d)" % (a, b), pi_p(V1), pi_p(V2), "%d : %d" % (ra, rb)],
                rubric=[{"text": "(1) 회전체가 반지름 %d cm, 높이 %d cm인 원뿔임" % (a, b), "points": 2}, {"text": "(1) 부피 %s cm^3" % pi_p(V1), "points": 3},
                        {"text": "BC를 축으로 한 원뿔의 부피 %s cm^3" % pi_p(V2), "points": 3}, {"text": "(2) %d : %d" % (ra, rb), "points": 2}],
                topic="회전체의 부피", level="상")


S16C = [(R, H, rc, rho) for R in range(3, 13) for H in range(3, 16) for rc in range(3, 9) for rho in (1, 2, 3)
        if R != rc and rho < rc and F(R * R * H, 3 * rc * rc).denominator == 1 and F(4 * rho ** 3, 3 * rc * rc).denominator <= 9
        and F(R * R * H, 3 * rc * rc) + F(4 * rho ** 3, 3 * rc * rc) >= 2 * rho and F(R * R * H, 3 * rc * rc) <= 16]


def s16(r):
    R, H, rc, rho = r.choice(S16C)
    h1 = F(R * R * H, 3 * rc * rc)
    rise = F(4 * rho ** 3, 3 * rc * rc)
    top = h1 + rise
    C = int(top) + r.choice([3, 4, 5])
    assert top >= 2 * rho and top < C
    pr = ("밑면의 반지름의 길이가 %d cm, 높이가 %d cm인 원뿔 모양의 그릇에 물을 가득 채웠다. 이 물을 밑면의 반지름의 길이가 %d cm, 높이가 %d cm인 원기둥 모양의 빈 그릇에 모두 옮겨 부었다. 다음 물음에 답하시오. (단, 그릇의 두께는 생각하지 않는다.) (풀이 과정을 쓰시오.)\n"
          "(1) 원기둥 모양의 그릇에 담긴 물의 높이를 구하시오.\n(2) 이 원기둥 모양의 그릇에 반지름의 길이가 %d cm인 쇠구슬 1개를 넣어 완전히 잠기게 하였을 때, 물의 높이는 몇 cm 높아지는지 구하시오.") % (R, H, rc, C, rho)
    return dict(type="essay", prompt=pr, answer="(1) %s cm (2) %s cm" % (plain(h1), plain(rise)), h=66,
                model="(1) 물의 부피 = [[1/3]] × π × %d^2 × %d = %s. 물의 높이를 h라 하면 π × %d^2 × h = %s, h = %s (cm). (2) 쇠구슬의 부피 [[4/3]]π × %d^3 = %s만큼 물의 부피가 늘어난 것과 같으므로 높아진 높이를 x라 하면 π × %d^2 × x = %s, x = %s (cm). (물의 높이 %s cm는 구슬의 지름 %d cm보다 높아 구슬이 완전히 잠긴다.)" % (
                    R, H, pi_p(F(R * R * H, 3)), rc, pi_p(F(R * R * H, 3)), plain(h1), rho, pi_p(F(4 * rho ** 3, 3)), rc, pi_p(F(4 * rho ** 3, 3)), plain(rise), plain(top), 2 * rho),
                keyPoints=["물의 부피 %s" % pi_p(F(R * R * H, 3)), "(1) %s cm" % plain(h1), "쇠구슬의 부피 %s" % pi_p(F(4 * rho ** 3, 3)), "(2) %s cm" % plain(rise)],
                rubric=[{"text": "원뿔 그릇의 물의 부피 %s cm^3" % pi_p(F(R * R * H, 3)), "points": 3},
                        {"text": "원기둥에서 부피가 같다는 식을 세워 (1) %s cm" % plain(h1), "points": 3},
                        {"text": "쇠구슬의 부피 %s cm^3" % pi_p(F(4 * rho ** 3, 3)), "points": 3},
                        {"text": "늘어난 물의 부피 = 쇠구슬의 부피로 식을 세움", "points": 3}, {"text": "(2) %s cm" % plain(rise), "points": 2}],
                topic="입체도형의 부피 활용", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
