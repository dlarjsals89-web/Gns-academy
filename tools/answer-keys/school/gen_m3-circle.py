#!/usr/bin/env python3
"""중3-06 원의 성질(원과 현, 접선, 원주각) — ③ 응용·심화 학교 시험형 20회 생성기 (검수 F팀이 새로 만듦, 2026-12-16).
그림은 실제 각도·길이 비율 그대로 좌표를 계산해 그린다(SVG). 정답은 정수 계산, 그림의 점은 각도로 정한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math

_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다(common.mc 는 한쪽 후보가 모자라면 정답을 가운데로 당긴다).
    앞의 후보(학생 실수 유형)가 먼저 쓰이고 모자랄 때만 쓰인다. 정답이 양수면 0 이하 값은 보태지 않는다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        if isinstance(ans, int) and F(step).denominator != 1:
            step = 1
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    return _mc_common(r, ans, wrong, **kw)


META = dict(unit="m3-circle", tag="중3-06", title="원의 성질", grade="중3")

TRI = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20), (7, 24, 25), (15, 20, 25), (10, 24, 26), (20, 21, 29)]


# ---------------------------------------------------------------- 그림 도우미 (화면 좌표: y 는 아래로)
def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" font-family="sans-serif">%s</svg>'
            % (w, h, w, h, body))


def onc(c, R, deg):
    """중심 c, 반지름 R 인 원 위의 점(수학 각도 deg, 반시계)"""
    return (c[0] + R * math.cos(math.radians(deg)), c[1] - R * math.sin(math.radians(deg)))


def circ(c, R):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#000" stroke-width="1.2"/>' % (c[0], c[1], R)


def ln(a, b, dash=False):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1.1"%s/>' % (a[0], a[1], b[0], b[1], ' stroke-dasharray="3 2"' if dash else "")


def dot(p):
    return '<circle cx="%.1f" cy="%.1f" r="1.8"/>' % p


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1
    return dx / n, dy / n


def lab(p, away, t, d=9):
    """점 p 의 글자: away 에서 멀어지는 쪽으로 d 만큼"""
    ux, uy = unit(away, p)
    return '<text x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (p[0] + ux * d, p[1] + uy * d + 4, t)


def txt(x, y, t):
    return '<text x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (x, y, t)


def ang(v, a, b, t, r=11):
    """꼭짓점 v, 두 변 va, vb 사이의 각 표시(작은 호) + 글자"""
    ua, ub = unit(v, a), unit(v, b)
    th = math.acos(max(-1, min(1, ua[0] * ub[0] + ua[1] * ub[1])))
    s, e = (v[0] + ua[0] * r, v[1] + ua[1] * r), (v[0] + ub[0] * r, v[1] + ub[1] * r)
    sweep = 1 if ua[0] * ub[1] - ua[1] * ub[0] > 0 else 0
    mx, my = ua[0] + ub[0], ua[1] + ub[1]
    n = math.hypot(mx, my) or 1
    d = max(r + 10, min(32, 8 / math.tan(max(th, 0.25) / 2) + 9))
    return ('<path d="M %.1f %.1f A %d %d 0 0 %d %.1f %.1f" fill="none" stroke="#000" stroke-width="0.8"/>' % (s[0], s[1], r, r, sweep, e[0], e[1])
            + txt(v[0] + mx / n * d, v[1] + my / n * d + 4, t))


def ang_pos(v, a, b, r=11):
    """ang() 이 글자를 놓는 자리(가운데)"""
    ua, ub = unit(v, a), unit(v, b)
    th = math.acos(max(-1, min(1, ua[0] * ub[0] + ua[1] * ub[1])))
    mx, my = ua[0] + ub[0], ua[1] + ub[1]
    n = math.hypot(mx, my) or 1
    d = max(r + 10, min(32, 8 / math.tan(max(th, 0.25) / 2) + 9))
    return (v[0] + mx / n * d, v[1] + my / n * d)


def ang_tan(v, a, b, t, side, r=11):
    """접선과 현이 이루는 각: 호 표시는 그대로, 글자는 접선 바로 위·원 바깥쪽(side = −1 왼쪽, +1 오른쪽)에 둔다"""
    ua, ub = unit(v, a), unit(v, b)
    s_, e_ = (v[0] + ua[0] * r, v[1] + ua[1] * r), (v[0] + ub[0] * r, v[1] + ub[1] * r)
    sweep = 1 if ua[0] * ub[1] - ua[1] * ub[0] > 0 else 0
    return ('<path d="M %.1f %.1f A %d %d 0 0 %d %.1f %.1f" fill="none" stroke="#000" stroke-width="0.8"/>' % (s_[0], s_[1], r, r, sweep, e_[0], e_[1])
            + txt(v[0] + side * 36, v[1] - 4, t))


def rmark(v, a, b, s=6):
    ua, ub = unit(v, a), unit(v, b)
    return '<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="#000" stroke-width="0.8"/>' % (
        v[0] + ua[0] * s, v[1] + ua[1] * s, v[0] + (ua[0] + ub[0]) * s, v[1] + (ua[1] + ub[1]) * s, v[0] + ub[0] * s, v[1] + ub[1] * s)


def deg(v):
    return "%d°" % v


def mcs(r, ans, wrongs):
    opts = [ans]
    for w in wrongs:
        if len(opts) == 5:
            break
        if w not in opts:
            opts.append(w)
    assert len(opts) == 5, (ans, wrongs)
    r.shuffle(opts)
    return opts, str(opts.index(ans) + 1)


def angle_at(v, a, b):
    """좌표로 다시 잰 각(도) — 그림과 문장이 맞는지 확인용"""
    ua, ub = unit(v, a), unit(v, b)
    return math.degrees(math.acos(max(-1, min(1, ua[0] * ub[0] + ua[1] * ub[1]))))


# ---------------------------------------------------------------- 선택형
def q1(r):
    h, d, rad = r.choice(TRI + [(b, a, c) for a, b, c in TRI])      # 현의 길이의 반, 중심에서 현까지의 거리, 반지름
    if d * 5 > rad * 4.6 or h * 5 > rad * 4.9:
        h, d = d, h
    kind = r.choice(["chord", "radius", "dist"])
    R = 42; c = (R + 16, R + 14); sc = R / rad
    M = (c[0], c[1] + d * sc); A = (c[0] - h * sc, M[1]); B = (c[0] + h * sc, M[1])
    assert abs(math.hypot(A[0] - c[0], A[1] - c[1]) - R) < 1e-6
    body = circ(c, R) + ln(A, B) + ln(c, M) + ln(c, A) + rmark(M, c, B) + dot(c)
    body += txt(c[0] + 8, c[1] - 4, "O") + lab(A, c, "A") + lab(B, c, "B") + (txt(M[0], M[1] + 15, "M") if R - d * sc >= 20 else txt(M[0] + 18, M[1] - 3, "M"))   # 현이 원 아래쪽에 붙으면 M 글자가 원과 겹치므로 현 위(직각 표시 오른쪽)로
    if kind == "chord":
        ans = 2 * h; given = "원 O의 반지름의 길이가 %d cm, OM = %d cm" % (rad, d); ask = "현 AB의 길이"
        wr = [h, rad + d, 2 * d, rad, 2 * rad - d, ans + 2, ans - 2]
        why = "AM = √(%d^2 − %d^2) = %d. 중심에서 현에 내린 수선은 현을 이등분하므로 AB = %d(cm)." % (rad, d, h, ans)
    elif kind == "radius":
        ans = rad; given = "AB = %d cm, OM = %d cm" % (2 * h, d); ask = "원 O의 반지름의 길이"
        wr = [h + d, 2 * h, isqrt(4 * h * h + d * d), h, ans + 1, ans - 1, ans + 2]
        why = "AM = %d이므로 OA = √(%d^2 + %d^2) = %d(cm)." % (h, h, d, rad)
    else:
        ans = d; given = "원 O의 반지름의 길이가 %d cm, AB = %d cm" % (rad, 2 * h); ask = "OM의 길이"
        wr = [rad - h, h, 2 * h - rad, rad - 1, ans + 1, ans - 1, ans + 2]
        why = "AM = %d이므로 OM = √(%d^2 − %d^2) = %d(cm)." % (h, rad, h, d)
    ch, a = mc(r, ans, [w for w in wr if w != ans and w > 0], lo=0)
    return dict(type="mc", prompt="그림과 같이 원 O의 중심에서 현 AB에 내린 수선의 발을 M이라 하자. %s일 때, %s는?" % (given, ask),
                figure=svg(int(2 * R + 32), int(2 * R + 30), body), choices=[c_ + " cm" for c_ in ch], answer=a, why=why, topic="현의 수직이등분선", level="하")


def q2(r):
    kind = r.choice(["c2i", "i2c", "oab"])
    if kind == "c2i":
        c = r.choice(range(60, 171, 10)); ans = c // 2
        prompt = "원 O에서 호 AB에 대한 중심각 ∠AOB의 크기가 %d°일 때, 호 AB에 대한 원주각의 크기는?" % c
        wr = [c, 180 - c, 2 * c if 2 * c < 360 else 90 - c // 2, 90 - c // 2, ans + 10, ans - 10, ans + 5, ans - 5]
        why = "원주각 = (중심각) × [[1/2]] = %d°." % ans
    elif kind == "i2c":
        i = r.choice(range(25, 81, 5)); ans = 2 * i
        prompt = "원 O에서 호 AB에 대한 원주각의 크기가 %d°일 때, 호 AB에 대한 중심각 ∠AOB의 크기는?" % i
        wr = [i, 180 - i, 180 - 2 * i if i < 85 else i + 10, 90 - i if i < 80 else i + 20, ans + 10, ans - 10, ans + 20, ans - 20]
        why = "중심각 = (원주각) × 2 = %d°." % ans
    else:
        t = r.choice(range(15, 71, 5)); ans = 90 - t
        prompt = "원 O 위의 세 점 A, B, P에 대하여 ∠OAB = %d°일 때, ∠APB의 크기는? (단, 점 P는 호 AB 중 긴 쪽 위에 있다.)" % t
        wr = [180 - 2 * t, t, 2 * t, 90 + t, ans + 5, ans - 5, ans + 10, ans - 10]
        why = "OA = OB이므로 ∠AOB = 180° − 2 × %d° = %d°. ∠APB = %d° × [[1/2]] = %d°." % (t, 180 - 2 * t, 180 - 2 * t, ans)
    ch, a = mc(r, ans, [w for w in wr if w != ans and 0 < w < 360], lo=0)
    return dict(type="mc", prompt=prompt, choices=[c_ + "°" for c_ in ch], answer=a, why=why, topic="원주각과 중심각", level="하")


def q3(r):
    rad, pa, op = r.choice(TRI + [(b, a, c) for a, b, c in TRI])
    kind = r.choice(["PA", "OP", "area"])
    head = "원 O 밖의 한 점 P에서 원 O에 그은 두 접선의 접점을 각각 A, B라 하자. "
    if kind == "PA":
        ans = pa; prompt = head + "원 O의 반지름의 길이가 %d cm, OP = %d cm일 때, PA의 길이는?" % (rad, op)
        wr = [op - rad, op + rad, rad, op, ans + 1, ans - 1, ans + 2, ans - 2]; u = " cm"
        why = "∠PAO = 90°이므로 PA = √(%d^2 − %d^2) = %d(cm)." % (op, rad, pa)
    elif kind == "OP":
        ans = op; prompt = head + "원 O의 반지름의 길이가 %d cm, PA = %d cm일 때, OP의 길이는?" % (rad, pa)
        wr = [pa + rad, abs(pa - rad) or 1, pa, 2 * rad, ans + 1, ans - 1, ans + 2, ans - 2]; u = " cm"
        why = "∠PAO = 90°이므로 OP = √(%d^2 + %d^2) = %d(cm)." % (pa, rad, op)
    else:
        ans = pa * rad; prompt = head + "원 O의 반지름의 길이가 %d cm, OP = %d cm일 때, 사각형 PAOB의 넓이는?" % (rad, op)
        wr = [pa * rad // 2 if pa * rad % 2 == 0 else pa * rad + rad, op * rad, 2 * pa * rad, pa * op, ans + rad, ans - rad, ans + 2 * rad]; u = " cm^2"
        why = "PA = PB = %d, △PAO = [[1/2]] × %d × %d이므로 사각형 PAOB = 2 × △PAO = %d(cm^2)." % (pa, pa, rad, ans)
    ch, a = mc(r, ans, [w for w in wr if w != ans and w > 0], lo=0)
    return dict(type="mc", prompt=prompt, choices=[c_ + u for c_ in ch], answer=a, why=why, topic="접선의 길이", level="하")


ST_T = ["원의 중심에서 현에 내린 수선은 그 현을 이등분한다.", "현의 수직이등분선은 그 원의 중심을 지난다.", "한 원에서 길이가 같은 두 현은 중심으로부터 같은 거리에 있다.",
        "원의 접선은 그 접점을 지나는 반지름과 수직이다.", "원 밖의 한 점에서 그 원에 그은 두 접선의 길이는 서로 같다.", "한 호에 대한 원주각의 크기는 중심각의 크기의 [[1/2]]이다.",
        "반원에 대한 원주각의 크기는 90°이다.", "원에 내접하는 사각형의 한 쌍의 대각의 크기의 합은 180°이다.", "한 원에서 길이가 같은 호에 대한 원주각의 크기는 서로 같다."]
ST_F = ["한 원에서 현의 길이는 중심각의 크기에 정비례한다.", "한 호에 대한 원주각의 크기는 중심각의 크기의 2배이다.",
        "원에 내접하는 사각형의 이웃한 두 각의 크기의 합은 180°이다.", "원 밖의 한 점에서 그 원에 그을 수 있는 접선은 1개뿐이다.",
        "한 원에서 원의 중심으로부터 멀리 있는 현일수록 길이가 길다.", "한 호에 대한 원주각은 1개뿐이다.", "원의 접선은 그 접점을 지나는 반지름과 평행하다.",
        "원의 중심에서 현에 내린 수선은 그 현을 2 : 1로 나눈다."]


def q4(r):
    if r.random() < 0.6:
        ans = r.choice(ST_F); ch, a = mcs(r, ans, r.sample(ST_T, 4)); w = "옳지 않은"
    else:
        ans = r.choice(ST_T); ch, a = mcs(r, ans, r.sample(ST_F, 4)); w = "옳은"
    return dict(type="mc", prompt="원에 대한 다음 설명 중 %s 것은?" % w, choices=ch, answer=a,
                why="현의 길이는 중심각의 크기에 정비례하지 않고, 원주각은 중심각의 [[1/2]], 내접사각형은 '대각'의 합이 180°이다. 답: %s" % ans, topic="원의 성질", level="하")


def q5(r):
    while True:
        al, be = r.choice(range(25, 61, 5)), r.choice(range(25, 61, 5))
        if al != be and 65 <= al + be <= 110:
            break
    R = 50; c = (R + 16, R + 16)
    A, B, C, D = onc(c, R, 90 + be), onc(c, R, 270 - al), onc(c, R, 270 + al), onc(c, R, 90 - be)
    # AC 와 BD 의 교점 P
    x1, y1, x2, y2, x3, y3, x4, y4 = A + C + B + D
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    P = (((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den, ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den)
    assert abs(angle_at(A, B, C) - al) < 1e-6 and abs(angle_at(C, A, D) - be) < 1e-6 and abs(angle_at(B, A, D) - be) < 1e-6 and abs(angle_at(D, B, C) - al) < 1e-6
    assert abs(angle_at(P, B, C) - (al + be)) < 1e-6
    kind = r.choice(["AC", "BD"])
    body = circ(c, R) + ln(A, B) + ln(A, C) + ln(B, D) + ln(C, D)
    body += lab(A, c, "A") + lab(B, c, "B") + lab(C, c, "C") + lab(D, c, "D") + txt(P[0], P[1] - 7, "P")
    if kind == "AC":
        body += ang(A, B, C, deg(al)) + ang(C, A, D, deg(be))
        given = "∠BAC = %d°, ∠ACD = %d°" % (al, be)
        why = "호 AD에 대한 원주각이므로 ∠ABD = ∠ACD = %d°. △ABP에서 ∠BPC = ∠BAP + ∠ABP = %d° + %d° = %d°." % (be, al, be, al + be)
    else:
        body += ang(B, A, D, deg(be)) + ang(D, B, C, deg(al))
        given = "∠ABD = %d°, ∠BDC = %d°" % (be, al)
        why = "호 BC에 대한 원주각이므로 ∠BAC = ∠BDC = %d°. △ABP에서 ∠BPC = ∠BAP + ∠ABP = %d° + %d° = %d°." % (al, al, be, al + be)
    body += ang(P, B, C, "x", 9)
    ans = al + be
    wr = [180 - al - be, abs(al - be), 2 * al, 2 * be, 180 - 2 * min(al, be), ans + 5, ans - 5, ans + 10, ans - 10]
    ch, a = mc(r, ans, [w for w in wr if w != ans and 0 < w < 180], lo=0)
    return dict(type="mc", prompt="그림과 같이 원 위의 네 점 A, B, C, D에 대하여 두 현 AC, BD가 점 P에서 만난다. %s일 때, ∠x의 크기는?" % given,
                figure=svg(2 * R + 32, 2 * R + 32, body), choices=[c_ + "°" for c_ in ch], answer=a, why=why, topic="한 호에 대한 원주각", level="중")


def q6(r):
    kind = r.choice(["ocb", "arc"])
    if kind == "ocb":
        t = r.choice(range(20, 71, 5)); ans = 90 - t
        prompt = "선분 AB가 원 O의 지름이고 원 위의 점 C에 대하여 ∠OCB = %d°일 때, ∠CAB의 크기는?" % t
        wr = [t, 180 - 2 * t, 2 * t, 90 + t, ans + 5, ans - 5, ans + 10, ans - 10]
        why = "OB = OC이므로 ∠OBC = %d°. 반원에 대한 원주각 ∠ACB = 90°이므로 ∠CAB = 90° − %d° = %d°." % (t, t, ans)
    else:
        m, n = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (1, 4), (4, 1), (1, 5), (5, 1), (2, 7), (7, 2), (4, 5), (5, 4), (1, 8), (7, 8)])
        ans = F(90 * n, m + n)
        assert ans.denominator == 1
        ans = int(ans)
        prompt = "선분 AB가 원 O의 지름이고 원 위의 점 C에 대하여 호 AC와 호 CB의 길이의 비가 %d : %d일 때, ∠CAB의 크기는?" % (m, n)
        wr = [90 * m // (m + n), 180 * n // (m + n), 180 * m // (m + n), 90 - ans + 10, ans + 5, ans - 5, ans + 10, ans - 10]
        why = "∠ACB = 90°이고 원주각의 크기는 호의 길이에 정비례하므로 ∠CAB : ∠CBA = (호 CB) : (호 AC) = %d : %d. ∠CAB = 90° × [[%d/%d]] = %d°." % (n, m, n, m + n, ans)
    ch, a = mc(r, ans, [w for w in wr if w != ans and 0 < w < 180], lo=0)
    return dict(type="mc", prompt=prompt, choices=[c_ + "°" for c_ in ch], answer=a, why=why, topic="반원에 대한 원주각", level="중")


def q7(r):
    while True:
        p, q = r.choice([(1, 2), (2, 3), (1, 3), (3, 5), (2, 7), (4, 5), (1, 5), (5, 7), (1, 4), (7, 8), (3, 7), (7, 11)])
        if r.random() < 0.5:
            p, q = q, p
        if 180 % (p + q) == 0:
            break
    A_, C_ = 180 * p // (p + q), 180 * q // (p + q)
    Bv = r.choice([v for v in range(55, 126, 5) if v != 90])
    Dv = 180 - Bv
    ask = r.choice(["C", "A+D", "C−D"]) if C_ > Dv else r.choice(["C", "A+D"])
    ans = C_ if ask == "C" else A_ + Dv if ask == "A+D" else C_ - Dv
    name = {"C": "∠C", "A+D": "∠A + ∠D", "C−D": "∠C − ∠D"}[ask]
    wr = [A_, 180 - ans if 0 < 180 - ans else ans + 15, A_ + Bv, C_ + Dv, 360 * q // (p + q) if ask == "C" else abs(A_ - Dv), ans + 5, ans - 5, ans + 10, ans - 10]
    ch, a = mc(r, ans, [w for w in wr if w != ans and 0 < w < 360], lo=0)
    return dict(type="mc", prompt="원에 내접하는 사각형 ABCD에서 ∠A : ∠C = %d : %d이고 ∠B = %d°일 때, %s의 크기는?" % (p, q, Bv, name), choices=[c_ + "°" for c_ in ch], answer=a,
                why="∠A + ∠C = 180°이므로 ∠A = %d°, ∠C = %d°. ∠B + ∠D = 180°이므로 ∠D = %d°. %s = %d°." % (A_, C_, Dv, name, ans), topic="원에 내접하는 사각형", level="중")


def q8(r):
    while True:
        al, be = r.choice(range(45, 71, 5)), r.choice(range(45, 71, 5))      # 45° 보다 작으면 B(또는 C)가 A 에 붙어 각 표시가 겹친다
        ga = 180 - al - be
        if ga >= 45 and al != be and len({al, be, ga}) == 3:
            break
    R = 42; c = (R + 22, R + 14)
    A = onc(c, R, 270); B = onc(c, R, 270 - 2 * al); C = onc(c, R, 270 + 2 * be)
    Pl = (c[0] - R - 20, A[1]); Pr = (c[0] + R + 20, A[1])
    assert abs(angle_at(A, Pl, B) - al) < 1e-6 and abs(angle_at(A, Pr, C) - be) < 1e-6 and abs(angle_at(B, A, C) - be) < 1e-6 and abs(angle_at(C, A, B) - al) < 1e-6
    assert abs(angle_at(A, B, C) - ga) < 1e-6
    kind = r.choice(["B", "C", "A"])
    body = circ(c, R) + ln(Pl, Pr) + ln(A, B) + ln(B, C) + ln(C, A)
    body += txt(A[0], A[1] + 13, "A") + lab(B, c, "B") + lab(C, c, "C") + txt(Pl[0] + 2, Pl[1] - 5, "P") + txt(Pr[0] - 2, Pr[1] - 5, "Q")
    if kind == "B":      # ∠BAP, ∠BAC 를 주고 ∠ABC
        body += ang_tan(A, Pl, B, deg(al), -1) + ang(A, B, C, deg(ga)) + ang(B, A, C, "x", 9)
        given = "∠BAP = %d°, ∠BAC = %d°" % (al, ga); ans = be
        why = "∠CAQ = 180° − %d° − %d° = %d°. 접선과 현이 이루는 각의 성질에서 ∠ABC = ∠CAQ = %d°." % (al, ga, be, be)
        wr = [al, ga, 180 - be, 90 - al if al < 90 else al + 5, 2 * al if 2 * al < 180 else al - 10]
    elif kind == "C":    # ∠CAQ, ∠BAC 를 주고 ∠ACB
        body += ang_tan(A, Pr, C, deg(be), 1) + ang(A, B, C, deg(ga)) + ang(C, A, B, "x", 9)
        given = "∠CAQ = %d°, ∠BAC = %d°" % (be, ga); ans = al
        why = "∠BAP = 180° − %d° − %d° = %d°. 접선과 현이 이루는 각의 성질에서 ∠ACB = ∠BAP = %d°." % (be, ga, al, al)
        wr = [be, ga, 180 - al, 90 - be, 2 * be if 2 * be < 180 else be - 10]
    else:                # ∠BAP, ∠ABC 를 주고 ∠BAC
        body += ang_tan(A, Pl, B, deg(al), -1) + ang(B, A, C, deg(be)) + ang(A, B, C, "x", 9)
        given = "∠BAP = %d°, ∠ABC = %d°" % (al, be); ans = ga
        why = "접선과 현이 이루는 각의 성질에서 ∠ACB = ∠BAP = %d°. △ABC에서 ∠BAC = 180° − %d° − %d° = %d°." % (al, al, be, ga)
        wr = [al + be, 180 - 2 * al if 180 - 2 * al > 0 else al + 5, 180 - 2 * be if 180 - 2 * be > 0 else be + 5, 90 - al if al < 90 else 15, abs(al - be)]
    wr += [ans + 5, ans - 5, ans + 10, ans - 10]
    ch, a = mc(r, ans, [w for w in wr if w != ans and 0 < w < 180], lo=0)
    return dict(type="mc", prompt="그림과 같이 직선 PQ는 원의 접선이고 점 A는 그 접점이다. 원 위의 두 점 B, C에 대하여 %s일 때, ∠x의 크기는?" % given,
                figure=svg(2 * R + 44, 2 * R + 34, body), choices=[c_ + "°" for c_ in ch], answer=a, why=why, topic="접선과 현이 이루는 각", level="중")


def q9(r):
    while True:
        a, b, c = r.randint(6, 16), r.randint(6, 16), r.randint(6, 16)      # BC, CA, AB
        if a + b > c + 1 and b + c > a + 1 and c + a > b + 1 and (a + b + c) % 2 == 0 and len({a, b, c}) == 3:
            break
    AD, BD, CE = (b + c - a) // 2, (a + c - b) // 2, (a + b - c) // 2
    assert AD + BD == c and BD + CE == a and CE + AD == b      # AD = AF, BD = BE, CE = CF
    which = r.choice(["AD", "BE", "CF"])
    ans = {"AD": AD, "BE": BD, "CF": CE}[which]
    wr = [x for x in (AD, BD, CE) if x != ans] + [F(a + b + c, 2) - ans if False else (a + b + c) // 2, abs(a - b) or 1, ans + 1, ans - 1, ans + 2, ans - 2]
    ch, k = mc(r, ans, [w for w in wr if w != ans and w > 0], lo=0)
    return dict(type="mc", prompt="△ABC의 내접원이 세 변 AB, BC, CA와 접하는 점을 각각 D, E, F라 하자. AB = %d cm, BC = %d cm, CA = %d cm일 때, %s의 길이는?" % (c, a, b, which),
                choices=[c_ + " cm" for c_ in ch], answer=k,
                why="AD = AF = x, BD = BE = y, CE = CF = z라 하면 x + y = %d, y + z = %d, z + x = %d. x = %d, y = %d, z = %d." % (c, a, b, AD, BD, CE), topic="삼각형의 내접원과 접선의 길이", level="중상")


CAP = [(4, 2, 5), (6, 2, 10), (8, 4, 10), (12, 8, 13), (3, 1, 5), (12, 6, 15), (15, 9, 17), (9, 3, 15), (12, 4, 20), (16, 8, 20), (20, 10, 25), (24, 12, 30), (18, 6, 30), (21, 9, 29), (15, 5, 25), (30, 18, 34)]      # CM 이 너무 짧거나 M 이 중심에 붙는 조합은 뺌(그림이 뭉개진다)


def q10(r):
    a, h, rad = r.choice(CAP)       # 현의 길이의 반, CM, 반지름
    assert (rad - h) ** 2 + a * a == rad * rad
    R = 42; c = (R + 16, R + 16); sc = R / rad
    Cp = (c[0], c[1] - R); M = (c[0], Cp[1] + h * sc); A = (c[0] - a * sc, M[1]); B = (c[0] + a * sc, M[1])
    assert abs(math.hypot(A[0] - c[0], A[1] - c[1]) - R) < 1e-6
    body = circ(c, R) + ln(A, B) + ln(Cp, M) + rmark(M, Cp, B, 5) + dot(c) + txt(c[0] + 9, c[1] + 4, "O")
    body += lab(A, c, "A") + lab(B, c, "B") + txt(Cp[0], Cp[1] - 5, "C") + txt(M[0] - 9, M[1] + 12, "M")
    kind = r.choice(["rad", "rad", "area"])
    if kind == "rad":
        ans = rad; ask = "원 O의 반지름의 길이는?"; u = " cm"
        wr = [a + h, isqrt(a * a + h * h) if isqrt(a * a + h * h) ** 2 == a * a + h * h else a, 2 * a - h, rad - h, ans + 1, ans - 1, ans + 2, ans - 2]
        why = "반지름을 r라 하면 OM = r − %d. r^2 = %d^2 + (r − %d)^2에서 %dr = %d, r = %d(cm)." % (h, a, h, 2 * h, a * a + h * h, rad)
    else:
        ans = a * (rad - h); ask = "△OAB의 넓이는?"; u = " cm^2"
        wr = [a * rad, 2 * a * (rad - h), a * h, a * (rad - h) // 2 if a * (rad - h) % 2 == 0 else a * (rad + h), ans + a, ans - a]
        why = "반지름을 r라 하면 r^2 = %d^2 + (r − %d)^2에서 r = %d, OM = %d. △OAB = [[1/2]] × %d × %d = %d(cm^2)." % (a, h, rad, rad - h, 2 * a, rad - h, ans)
    ch, k = mc(r, ans, [w for w in wr if w != ans and w > 0], lo=0)
    return dict(type="mc", prompt="그림과 같이 원 O에서 현 AB의 수직이등분선이 현 AB, 호 AB와 만나는 점을 각각 M, C라 하자. AB = %d cm, CM = %d cm일 때, %s" % (2 * a, h, ask),
                figure=svg(2 * R + 32, 2 * R + 32, body), choices=[c_ + u for c_ in ch], answer=k, why=why, topic="현의 수직이등분선과 반지름", level="중상")


def q11(r):
    a, b, c = r.choice(TRI)
    if r.random() < 0.5:
        a, b = b, a
    rad = (a + b - c) // 2
    assert (a + b - c) % 2 == 0 and F(a * b, 2) == F(rad * (a + b + c), 2)      # 넓이 = r × (둘레) ÷ 2 로 다시 확인
    give = r.choice(["legs", "hyp"])
    given = "AC = %d cm, BC = %d cm" % (b, a) if give == "legs" else "AB = %d cm, BC = %d cm" % (c, a)
    kind = r.choice(["r", "area", "len"])
    if kind == "r":
        ans = rad; ask = "반지름의 길이"; fm = lambda v: "%s cm" % v
        wr = [rad + 1, rad - 1, (a + b + c) // 2 - c + 1, c // 2, rad + 2, rad * 2, rad + 3]
    elif kind == "area":
        ans = rad * rad; ask = "넓이"; fm = lambda v: ("%sπ cm^2" % v) if v != "1" else "π cm^2"
        wr = [2 * rad, (rad + 1) ** 2, (rad - 1) ** 2, rad * rad * 4, (rad + 2) ** 2, rad * rad + 1, (rad + 3) ** 2, rad * rad * 2]
    else:
        ans = 2 * rad; ask = "둘레의 길이"; fm = lambda v: "%sπ cm" % v
        wr = [rad, rad * rad if rad * rad != 2 * rad else 3 * rad, 2 * rad + 2, 2 * rad - 2 if rad > 1 else 5, 4 * rad, 2 * rad + 4, 2 * rad + 6]
    ch, k = mc(r, ans, [w for w in wr if w != ans and w > 0], lo=0)
    return dict(type="mc", prompt="∠C = 90°인 직각삼각형 ABC에서 %s일 때, △ABC의 내접원의 %s는?" % (given, ask), choices=[fm(c_) for c_ in ch], answer=k,
                why="세 변의 길이는 %d, %d, %d. 내접원의 반지름을 r라 하면 접선의 길이에서 (%d − r) + (%d − r) = %d, r = %d." % (a, b, c, a, b, c, rad), topic="직각삼각형의 내접원", level="상")


def q12(r):
    while True:
        p, q, s = r.randint(1, 7), r.randint(1, 7), r.randint(1, 7)
        T = p + q + s
        if 180 % T == 0 and math.gcd(math.gcd(p, q), s) == 1 and len({p, q, s}) >= 2:
            break
    angC, angA, angB = 180 * p // T, 180 * q // T, 180 * s // T      # ∠C 는 호 AB, ∠A 는 호 BC, ∠B 는 호 CA 에 대한 원주각
    assert angA + angB + angC == 180
    kind = r.choice(["C", "A", "diff"]) if len({p, q, s}) == 3 else r.choice(["C", "A"])
    if kind == "C":
        ans, name = angC, "∠ACB의 크기"
    elif kind == "A":
        ans, name = angA, "∠BAC의 크기"
    else:
        ans, name = max(angA, angB, angC) - min(angA, angB, angC), "△ABC의 가장 큰 내각과 가장 작은 내각의 크기의 차"
    wr = [x for x in (angA, angB, angC, 2 * ans if 2 * ans < 360 else ans - 15, 360 * p // T if 360 * p // T != ans else ans + 15) if x != ans] + [ans + 10, ans - 10, ans + 20, ans - 20, ans + 5]
    ch, k = mc(r, ans, [w for w in wr if w != ans and 0 < w < 360], lo=0)
    return dict(type="mc", prompt="원 위의 세 점 A, B, C가 원의 둘레를 세 호 AB, BC, CA로 나누고, 그 길이의 비가 (호 AB) : (호 BC) : (호 CA) = %d : %d : %d일 때, %s는?" % (p, q, s, name),
                choices=[c_ + "°" for c_ in ch], answer=k,
                why="원주각의 크기는 호의 길이에 정비례하고 세 원주각의 합은 180°이다. ∠ACB = 180° × [[%d/%d]] = %d°, ∠BAC = %d°, ∠ABC = %d°." % (p, T, angC, angA, angB),
                topic="원주각의 크기와 호의 길이", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    p = r.choice(range(30, 111, 10) if False else [30, 40, 50, 60, 70, 80, 100, 110, 44, 56, 64, 72, 36, 48, 52, 68, 76])
    kind = r.choice(["OAB", "ACB"])
    head = "원 O 밖의 한 점 P에서 원 O에 그은 두 접선의 접점을 각각 A, B라 하자. ∠APB = %d°일 때, " % p
    if kind == "OAB":
        ans = p // 2
        prompt = head + "∠OAB의 크기를 구하시오."
        why = "∠PAO = ∠PBO = 90°이므로 ∠AOB = 180° − %d° = %d°. OA = OB이므로 ∠OAB = (180° − %d°) ÷ 2 = %d°." % (p, 180 - p, 180 - p, ans)
    else:
        ans = (180 - p) // 2
        prompt = head + "호 AB 중 긴 쪽 위의 점 C에 대하여 ∠ACB의 크기를 구하시오."
        why = "∠PAO = ∠PBO = 90°이므로 ∠AOB = 180° − %d° = %d°. ∠ACB = %d° ÷ 2 = %d°." % (p, 180 - p, 180 - p, ans)
    return dict(type="short", prompt=prompt, answer="%d°" % ans, accept=["%d°" % ans, str(ans), "%d도" % ans], unit="°", why=why, topic="접선과 각의 크기", level="중")


def s14(r):
    p, q, rad = r.choice(TRI)
    kind = r.choice(["사이", "같은"])
    if r.random() < 0.5:             # 어느 현이 더 긴지도 회차마다 바꾼다
        p, q = q, p
    L1, L2 = 2 * q, 2 * p            # AB(중심에서 p), CD(중심에서 q)
    ans = p + q if kind == "사이" else abs(q - p)
    pos = "원의 중심 O가 두 현 사이에 있을 때" if kind == "사이" else "두 현이 원의 중심 O에 대하여 같은 쪽에 있을 때"
    prompt = "반지름의 길이가 %d cm인 원 O에 서로 평행한 두 현 AB, CD가 있다. AB = %d cm, CD = %d cm이고 %s, 두 현 AB, CD 사이의 거리를 구하시오. (풀이 과정을 쓰시오.)" % (rad, L1, L2, pos)
    model = ("중심 O에서 두 현 AB, CD에 내린 수선의 발을 각각 M, N이라 하면 AM = %d, CN = %d. OM = √(%d^2 − %d^2) = %d, ON = √(%d^2 − %d^2) = %d. "
             "%s 두 현 사이의 거리는 %s = %d cm.") % (q, p, rad, q, p, rad, p, q, "중심이 두 현 사이에 있으므로" if kind == "사이" else "두 현이 중심의 같은 쪽에 있으므로",
                                         "OM + ON" if kind == "사이" else ("ON − OM" if q > p else "OM − ON"), ans)
    return dict(type="essay", prompt=prompt, answer="%d cm" % ans, h=42, model=model,
                keyPoints=["수선은 현을 이등분: AM = %d, CN = %d" % (q, p), "OM = %d" % p, "ON = %d" % q, "거리 %d cm" % ans],
                rubric=[{"text": "중심에서 현에 내린 수선이 현을 이등분함을 이용함: AM = %d, CN = %d (그림에 표시해도 인정)" % (q, p), "points": 2},
                        {"text": "피타고라스 정리로 OM = %d" % p, "points": 2}, {"text": "피타고라스 정리로 ON = %d" % q, "points": 2},
                        {"text": "두 현 사이의 거리 %d cm (두 거리의 %s)" % (ans, "합" if kind == "사이" else "차"), "points": 2}],
                topic="평행한 두 현", level="중상")


def s15(r):
    while True:
        al, be = r.choice(range(25, 66, 5)), r.choice(range(25, 66, 5))
        if al != be and al + be != 90:
            break
    R = 46; c = (R + 18, R + 16)
    A, B = onc(c, R, 180), onc(c, R, 0)
    C, D = onc(c, R, 2 * al), onc(c, R, 180 + 2 * be)
    assert abs(angle_at(A, B, C) - al) < 1e-6 and abs(angle_at(B, A, D) - be) < 1e-6
    a1, a2 = 90 - al, 90 - be
    assert abs(angle_at(B, A, C) - a1) < 1e-6 and abs(angle_at(C, B, D) - a2) < 1e-6 and abs(angle_at(C, A, B) - 90) < 1e-6
    body = circ(c, R) + ln(A, B) + ln(A, C) + ln(B, C) + ln(A, D) + ln(B, D) + ln(C, D) + dot(c)
    body += txt(A[0] - 8, A[1] + 4, "A") + txt(B[0] + 8, B[1] + 4, "B") + lab(C, c, "C") + lab(D, c, "D")
    def seg_d(p_, a_, b_):      # 점과 선분 사이의 거리
        vx, vy = b_[0] - a_[0], b_[1] - a_[1]
        t_ = max(0, min(1, ((p_[0] - a_[0]) * vx + (p_[1] - a_[1]) * vy) / (vx * vx + vy * vy)))
        return math.hypot(p_[0] - a_[0] - t_ * vx, p_[1] - a_[1] - t_ * vy)
    segs = [(A, C), (B, C), (A, D), (B, D), (C, D)]
    # 글자 O 는 중심 둘레 네 자리 가운데 다른 선분에서 가장 먼 곳에
    def ang_far(v, a, b, t, r=11):
        """ang() 과 같은 각 표시이되, 글자를 각의 이등분선 위에서 다른 선분(특히 CD)과 가장 먼 거리에 놓는다"""
        ua, ub = unit(v, a), unit(v, b)
        th = math.acos(max(-1, min(1, ua[0] * ub[0] + ua[1] * ub[1])))
        s_, e_ = (v[0] + ua[0] * r, v[1] + ua[1] * r), (v[0] + ub[0] * r, v[1] + ub[1] * r)
        sweep = 1 if ua[0] * ub[1] - ua[1] * ub[0] > 0 else 0
        mx, my = ua[0] + ub[0], ua[1] + ub[1]; n = math.hypot(mx, my) or 1
        d0 = max(r + 10, min(32, 8 / math.tan(max(th, 0.25) / 2) + 9))
        def clr(d_, inc):
            px, py = v[0] + mx / n * d_, v[1] + my / n * d_
            sg = [(a_, b_) for a_, b_ in segs + [(A, B)] if (v in (a_, b_)) == inc]
            return min(seg_d((px + dx, py + dy), a_, b_) for dx in (-9, 0, 9) for dy in (-4, 4) for a_, b_ in sg)
        # 기본 자리(ang 와 같음)가 꼭짓점에 붙지 않은 선분(CD 등)에 걸릴 때만 이등분선을 따라 조금 옮긴다
        d = next((d_ for d_ in (d0, d0 + 4, d0 - 4, d0 + 8, d0 - 8) if clr(d_, False) >= 5 and clr(d_, True) >= 2), d0)
        return ('<path d="M %.1f %.1f A %d %d 0 0 %d %.1f %.1f" fill="none" stroke="#000" stroke-width="0.8"/>' % (s_[0], s_[1], r, r, sweep, e_[0], e_[1])
                + txt(v[0] + mx / n * d, v[1] + my / n * d + 4, t)), (v[0] + mx / n * d, v[1] + my / n * d)
    (g1, p1), (g2, p2) = ang_far(A, B, C, deg(al)), ang_far(B, A, D, deg(be))
    body += g1 + g2
    labs_ = [p1, p2]      # 각도 글자 자리도 피한다(글자 너비만큼 여유)
    score = lambda o: min([seg_d((c[0] + o[0], c[1] + o[1]), a_, b_) for a_, b_ in segs] + [math.hypot(c[0] + o[0] - q_[0], c[1] + o[1] - q_[1]) - 14 for q_ in labs_])
    ox_, oy_ = max(((dx, dy) for dx in (-11, 11, -4, 4) for dy in (-9, 9)), key=score)
    body += txt(c[0] + ox_, c[1] + oy_ + 4, "O")
    prompt = ("그림과 같이 선분 AB는 원 O의 지름이고 두 점 C, D는 원 위의 점이다. ∠BAC = %d°, ∠ABD = %d°일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) ∠ABC의 크기를 구하시오.\n(2) ∠BCD의 크기를 구하시오.") % (al, be)
    model = ("(1) 반원에 대한 원주각이므로 ∠ACB = 90°. △ABC에서 ∠ABC = 180° − 90° − %d° = %d°. "
             "(2) ∠ADB = 90°이므로 ∠BAD = 90° − %d° = %d°. ∠BCD와 ∠BAD는 모두 호 BD에 대한 원주각이므로 ∠BCD = ∠BAD = %d°. "
             "(다른 풀이: ∠ACD = ∠ABD = %d°이므로 ∠BCD = 90° − %d° = %d°.)") % (al, a1, be, a2, a2, be, be, a2)
    return dict(type="essay", prompt=prompt, figure=svg(2 * R + 36, 2 * R + 34, body), answer="(1) %d° (2) %d°" % (a1, a2), h=46, model=model,
                keyPoints=["∠ACB = 90°", "(1) %d°" % a1, "∠ADB = 90° 또는 ∠ACD = ∠ABD", "(2) %d°" % a2],
                rubric=[{"text": "반원에 대한 원주각 ∠ACB = 90° 를 씀", "points": 2}, {"text": "(1) ∠ABC = %d°" % a1, "points": 3},
                        {"text": "한 호에 대한 원주각이 같음을 이용함(∠BCD = ∠BAD 또는 ∠ACD = ∠ABD = %d°)" % be, "points": 3},
                        {"text": "(2) ∠BCD = %d°" % a2, "points": 2}],
                topic="원주각의 성질 종합", level="상")


PAIRS = [(1, 4), (2, 8), (4, 9), (1, 9), (3, 12), (4, 16), (9, 16), (2, 18), (8, 18), (3, 27), (5, 20), (9, 25), (4, 25), (6, 24), (16, 25), (8, 32), (12, 27)]


def s16(r):
    a, b = r.choice(PAIRS)
    if r.random() < 0.5:
        a, b = b, a
    rad = isqrt(a * b)
    assert rad * rad == a * b
    AB = 2 * rad; CD = a + b; area = (a + b) * rad
    assert CD * CD == AB * AB + (b - a) ** 2 and F(area) == F((a + b) * AB, 2)
    sc = min(150 / AB, 104 / max(a, b))
    ox, oy = 22 + rad * sc, 18 + max(a, b) * sc
    X = lambda x, y: (ox + x * sc, oy - y * sc)
    A, B, C, D, O = X(-rad, 0), X(rad, 0), X(-rad, a), X(rad, b), X(0, 0)
    # 접점 T: O 에서 직선 CD 에 내린 수선의 발 (CT = CA = a 이므로 C 에서 D 쪽으로 a 만큼)
    T = X(-rad + 2 * rad * F(a, CD), a + (b - a) * F(a, CD))
    assert abs(math.hypot(T[0] - O[0], T[1] - O[1]) - rad * sc) < 1e-6
    body = '<path d="M %.1f %.1f A %.1f %.1f 0 0 1 %.1f %.1f" fill="none" stroke="#000" stroke-width="1.2"/>' % (A[0], A[1], rad * sc, rad * sc, B[0], B[1])
    body += ln(A, B) + ln(A, C) + ln(B, D) + ln(C, D) + dot(O) + dot(T)
    body += txt(A[0] - 7, A[1] + 12, "A") + txt(B[0] + 7, B[1] + 12, "B") + txt(C[0] - 8, C[1] + 2, "C") + txt(D[0] + 8, D[1] + 2, "D") + txt(O[0], O[1] + 13, "O") + lab(T, O, "T", 10)
    W, H = int(2 * rad * sc + 44), int(max(a, b) * sc + 36)
    prompt = ("그림과 같이 선분 AB를 지름으로 하는 반원 O가 있다. 두 점 A, B에서 그은 접선과 반원 위의 점 T에서 그은 접선이 만나는 점을 각각 C, D라 하자. "
              "AC = %d cm, BD = %d cm일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 선분 CD의 길이를 구하시오.\n(2) 선분 AB의 길이와 사각형 ABDC의 넓이를 구하시오.") % (a, b)
    lo_, hi_ = min(a, b), max(a, b)
    model = ("(1) 원 밖의 한 점에서 그은 두 접선의 길이는 같으므로 CT = CA = %d, DT = DB = %d. CD = %d + %d = %d(cm). "
             "(2) 점 %s에서 선분 %s에 내린 수선의 발을 H라 하면 %sH = %d − %d = %d, %sH = AB. 직각삼각형 CDH에서 AB = √(%d^2 − %d^2) = %d(cm). "
             "사각형 ABDC는 ∠A = ∠B = 90°인 사다리꼴이므로 넓이 = [[1/2]] × (%d + %d) × %d = %d(cm^2).") % (
        a, b, a, b, CD, "C" if a < b else "D", "BD" if a < b else "AC", "D" if a < b else "C", hi_, lo_, hi_ - lo_, "C" if a < b else "D", CD, hi_ - lo_, AB, a, b, AB, area)
    return dict(type="essay", prompt=prompt, figure=svg(W, H, body), answer="(1) %d cm (2) AB = %d cm, 넓이 %d cm^2" % (CD, AB, area), h=58, model=model,
                keyPoints=["CT = CA, DT = DB", "(1) %d cm" % CD, "수선을 그어 직각삼각형 만들기", "AB = %d cm" % AB, "넓이 %d cm^2" % area],
                rubric=[{"text": "접선의 길이가 같음(CT = CA = %d, DT = DB = %d)을 씀" % (a, b), "points": 3}, {"text": "(1) CD = %d cm" % CD, "points": 2},
                        {"text": "수선을 그어 빗변 %d, 한 변 %d 인 직각삼각형을 만듦(그림에 그려도 인정)" % (CD, hi_ - lo_), "points": 3},
                        {"text": "(2) AB = %d cm" % AB, "points": 3}, {"text": "(2) 사다리꼴 ABDC의 넓이 %d cm^2" % area, "points": 3}],
                topic="반원과 접선", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]

# ---- 정답 번호가 ②·③에 몰리지 않게 (12/15 추가 점검) ----
# 회차마다 '정답이 놓일 번호'를 먼저 고르게 뽑고, 그 번호에 정답이 오는 문제가 나올 때까지 같은 문항을 다시 만든다.
# 보기는 손대지 않으므로(억지 오답을 끼워 넣지 않음) 오답은 모두 원래의 '학생 실수' 유형 그대로다.
def balanced(g, tries=150):
    def w(r):
        want = str(r.randrange(5) + 1)
        first = None
        for _ in range(tries):
            try:
                it = g(r)
            except AssertionError:      # 보기 5개를 못 채운 드문 조합 — 다시 뽑는다
                continue
            if it.get("type") != "mc" or it.get("answer") == want:
                return it
            first = first or it
        return first
    return w


GEN = [balanced(g) for g in GEN]
if __name__ == "__main__":
    run(META, GEN)
