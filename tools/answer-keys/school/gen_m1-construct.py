#!/usr/bin/env python3
"""중1-10 작도와 합동 (m1-construct) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 7).
도형 그림은 좌표로 만들고, 문제에 적은 각의 크기를 그림에서 다시 재어 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t7lib import *


# ---- 정답 번호가 ②·③에 몰리지 않게: 정답 자리(①~⑤)를 먼저 고르고, 정답보다 작은/큰 오답을 그 수만큼 고른다 ----
# (common.mc 는 작은/큰 오답 후보가 모자라면 정답을 가운데로 당긴다. 여기서는 실수 유형 오답을 먼저 쓰고, 모자랄 때만 '정답 ± 같은 간격' 값을 보탠다.)
_mc_common = mc
POS_W = (1.00, 1.00, 1.00, 1.00, 1.00)          # 자리별 가중치(단원 전체가 15~25%에 들도록 조정)


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    num = lambda v: isinstance(v, (int, F)) and not isinstance(v, bool)
    if not num(ans) or keep_order:
        if keep_order:
            return _mc_common(r, ans, wrong, fmt=fmt, keep_order=True, lo=lo, hi=hi)
        opts = [ans]
        for w in wrong:
            if w not in opts and len(opts) < 5:
                opts.append(w)
        assert len(opts) == 5, ("보기가 5개가 안 됨", ans, wrong)
        r.shuffle(opts)
        f = fmt or str
        shown = [f(o) for o in opts]
        assert len(set(shown)) == 5
        return shown, str(opts.index(ans) + 1)
    ok = lambda v: num(v) and v != ans and (lo is None or v > lo) and (hi is None or v <= hi) and (v > 0 or ans <= 0)
    f = fmt or fs
    given, seen = [], {f(ans)}
    for w in wrong:
        if ok(w) and f(w) not in seen:
            seen.add(f(w)); given.append(w)
    step = min([abs(w - ans) for w in given] or [1])
    if isinstance(ans, int) and F(step).denominator != 1:
        step = 1
    fill = []
    for k in range(1, 9):
        for c in (ans - step * k, ans + step * k):
            if isinstance(ans, int) and F(c).denominator == 1:
                c = int(c)
            if ok(c) and f(c) not in seen:
                seen.add(f(c)); fill.append(c)
    pool = given + fill
    below = [c for c in pool if c < ans]; above = [c for c in pool if c > ans]
    ts = [t for t in range(5) if len(below) >= t and len(above) >= 4 - t]
    assert ts, ("보기를 만들 수 없음", ans, wrong)
    t = r.choices(ts, weights=[POS_W[x] for x in ts])[0]
    return _mc_common(r, ans, below[:t] + above[:4 - t], fmt=fmt, lo=lo, hi=hi)

META = dict(unit="m1-construct", tag="중1-10", title="작도와 합동", grade="중1")
D = lambda v: "%d°" % v


def near(a, b):
    return abs(a - b) < 1e-6


def tri_ok(a, b, c):
    return a + b > c and b + c > a and c + a > b


def rot(P, O, ang):
    """화면 좌표에서 O를 중심으로 수학 방향(반시계) ang 도 회전"""
    t = math.radians(ang)
    x, y = P[0] - O[0], -(P[1] - O[1])
    return (O[0] + x * math.cos(t) - y * math.sin(t), O[1] - (x * math.sin(t) + y * math.cos(t)))


def labels(pts, names, size=10):
    cx_ = sum(p[0] for p in pts) / len(pts); cy_ = sum(p[1] for p in pts) / len(pts)
    return "".join(lab(p, (cx_, cy_), n, 9, size) for p, n in zip(pts, names))


def wedge_label(O, a1, a2, text, size=10, rmin=18):
    """두 반직선(수학 각 a1 < a2, 도) 사이에 글자가 선에 닿지 않는 가장 가까운 자리를 찾아 적는다 → (svg, 글자 상자 꼭짓점들)"""
    m = (a1 + a2) / 2
    w = len(text) * size * 0.5 + 3; h = size * 0.95
    def clear(q):
        d = math.hypot(q[0] - O[0], q[1] - O[1])
        ang = math.degrees(math.atan2(-(q[1] - O[1]), q[0] - O[0]))
        da = (ang - m + 180) % 360 - 180
        half = (a2 - a1) / 2
        return abs(da) < half and d * math.sin(math.radians(half - abs(da))) >= 2.5
    for rho in range(rmin, 140, 2):
        c = pol(O, rho, m)
        cs = [(c[0] - w / 2, c[1] - h / 2), (c[0] + w / 2, c[1] - h / 2), (c[0] - w / 2, c[1] + h / 2), (c[0] + w / 2, c[1] + h / 2)]
        if all(clear(q) for q in cs):
            return tx(c, text, size), cs
    raise AssertionError("각 라벨 자리를 못 찾음")


def ang_label(V, P1, P2, text, size=9, rad=14):
    """∠P1 V P2 에 호와 크기(선에 닿지 않는 자리)를 표시"""
    d1, d2 = deg((P1[0] - V[0], P1[1] - V[1])), deg((P2[0] - V[0], P2[1] - V[1]))
    lo, hi = min(d1, d2), max(d1, d2)
    if hi - lo > 180:
        lo, hi = hi, lo + 360
    t, cs = wedge_label(V, lo, hi, text, size, rmin=rad + 6)
    return arc_mark(V, P1, P2, rad) + t


# ------------------------------------------------------------------ 선택형
TOOL_T = ["작도할 때에는 눈금 없는 자와 컴퍼스만을 사용한다.", "두 점을 잇는 선분은 눈금 없는 자로 긋는다.",
          "원을 그릴 때에는 컴퍼스를 사용한다.", "선분의 길이를 옮길 때에는 컴퍼스를 사용한다.",
          "선분을 연장할 때에는 눈금 없는 자를 사용한다."]
TOOL_F = ["작도에서 선분의 길이를 옮길 때에는 자의 눈금을 사용한다.", "작도에서 크기가 같은 각을 그릴 때에는 각도기를 사용한다.",
          "선분을 연장할 때에는 컴퍼스를 사용한다.", "작도에서 두 선분의 길이는 자의 눈금으로 비교한다.",
          "작도할 때에는 눈금 있는 자를 사용해도 된다."]


def q1(r):
    wf = r.random() < 0.6
    ch, a = odd_one(r, TOOL_T, TOOL_F, wf)
    return dict(type="mc", prompt="작도에 대한 설명으로 %s 것은?" % ("옳지 않은" if wf else "옳은"), choices=ch, answer=a,
                why="작도는 눈금 없는 자(선 긋기·연장)와 컴퍼스(원 그리기·길이 옮기기)만 쓴다. 정답: %s" % ch[int(a) - 1], topic="작도의 뜻", level="하")


def tri_s(t):
    return "%d cm, %d cm, %d cm" % t


def q2(r):
    want_bad = r.random() < 0.6
    goods, bads = set(), set()
    while len(goods) < 6 or len(bads) < 6:
        a, b = r.randint(2, 12), r.randint(2, 12)
        c = r.choice([a + b, a + b + r.randint(1, 3), abs(a - b), r.randint(abs(a - b) + 1, a + b - 1)])
        if c < 1:
            continue
        t = tuple(r.sample([a, b, c], 3))
        (goods if tri_ok(*t) else bads).add(t)
    goods, bads = list(goods), list(bads)
    r.shuffle(goods); r.shuffle(bads)
    if want_bad:
        ans = r.choice(bads); wrong = goods[:4]
    else:
        ans = r.choice(goods); wrong = bads[:4]
    ch, an = pick(r, tri_s(ans), [tri_s(t) for t in wrong])
    return dict(type="mc", prompt="다음 중 삼각형의 세 변의 길이가 될 수 %s 것은?" % ("없는" if want_bad else "있는"), choices=ch, answer=an,
                why="(가장 긴 변의 길이) < (나머지 두 변의 길이의 합)인지 확인한다. 정답: %s" % tri_s(ans), topic="삼각형의 세 변의 길이 사이의 관계", level="하")


def q3(r):
    while True:
        p, q = r.randint(4, 12), r.randint(4, 12)
        al, be = r.randint(35, 85), r.randint(35, 85)
        ga = 180 - al - be
        if p != q and len({al, be, ga}) == 3 and ga > 20:
            break
    T = ["DE = %d cm" % p, "EF = %d cm" % q, "∠D = %d°" % al, "∠E = %d°" % be, "∠F = %d°" % ga]
    Fl = ["DE = %d cm" % q, "EF = %d cm" % p, "∠D = %d°" % be, "∠E = %d°" % al, "∠F = %d°" % be, "∠F = %d°" % al]
    bad = r.randrange(5)
    fv = [f for f in Fl if f.split(" =")[0] == T[bad].split(" =")[0]]
    ch = list(T); ch[bad] = r.choice(fv)
    assert ch[bad] != T[bad] and len(set(ch)) == 5
    return dict(type="mc", prompt="△ABC ≡ △DEF이고 AB = %d cm, BC = %d cm, ∠A = %d°, ∠B = %d°일 때, 다음 중 옳지 않은 것은?" % (p, q, al, be),
                choices=ch, answer=str(bad + 1), why="대응변: AB ↔ DE, BC ↔ EF / 대응각: ∠A ↔ ∠D, ∠B ↔ ∠E, ∠C = 180° − %d° − %d° = %d° ↔ ∠F." % (al, be, ga),
                topic="합동인 도형의 성질", level="하")


def det_items(r):
    """(문장, 하나로 정해지는가)"""
    yes, no = [], []
    for _ in range(40):
        a, b = r.randint(3, 10), r.randint(3, 10)
        c = r.randint(abs(a - b) + 1, a + b - 1)
        yes.append(("AB = %d cm, BC = %d cm, CA = %d cm" % (a, b, c), True))
        cc = a + b + r.choice([0, 1, 2])
        no.append(("AB = %d cm, BC = %d cm, CA = %d cm" % (a, b, cc), False))
        th = r.choice([30, 40, 45, 50, 60, 70, 80, 100, 110, 120])
        yes.append(("AB = %d cm, BC = %d cm, ∠B = %d°" % (a, b, th), True))
        t1, t2 = r.randint(30, 80), r.randint(30, 80)
        yes.append(("BC = %d cm, ∠B = %d°, ∠C = %d°" % (a, t1, t2), True))
        t3 = r.randint(100, 140); t4 = 180 - t3 + r.choice([0, 5, 10])
        no.append(("BC = %d cm, ∠B = %d°, ∠C = %d°" % (a, t3, t4), False))
        t5, t6 = r.randint(40, 80), r.randint(40, 80)
        no.append(("∠A = %d°, ∠B = %d°, ∠C = %d°" % (t5, t6, 180 - t5 - t6), False))
        # 두 변과 끼인각이 아닌 각: 삼각형이 두 개 생기는 값만 (c·sin B < b < c, B는 예각)
        B = r.choice([30, 40, 45, 50, 60])
        cc2 = r.randint(6, 10)
        lo = cc2 * math.sin(math.radians(B))
        cand = [bb for bb in range(2, cc2) if lo + 0.2 < bb < cc2]
        if cand:
            bb = r.choice(cand)
            no.append(("AB = %d cm, CA = %d cm, ∠B = %d°" % (cc2, bb, B), False))
    return yes, no


def q4(r):
    yes, no = det_items(r)
    want = r.random() < 0.5
    ys = list(dict.fromkeys(y[0] for y in yes)); ns = list(dict.fromkeys(n[0] for n in no))
    if want:
        ans = r.choice(ys); wrong = r.sample(ns, 4)
    else:
        ans = r.choice(ns); wrong = r.sample(ys, 4)
    # 서로 다른 유형이 섞이게: 같은 유형(앞 두 글자)이 너무 많으면 다시
    ch, a = pick(r, ans, wrong)
    return dict(type="mc", prompt="다음 중 △ABC가 하나로 정해지%s 것은?" % ("는" if want else "지 않는"), choices=ch, answer=a,
                why="세 변(가장 긴 변 < 나머지 합), 두 변과 그 끼인각, 한 변과 그 양 끝 각(합 < 180°)이 주어지면 하나로 정해진다. 정답: %s" % ans,
                topic="삼각형이 하나로 정해지는 조건", level="중")


SIDES = {"AB": "DE", "BC": "EF", "CA": "FD"}
ANGS = {"A": "D", "B": "E", "C": "F"}
INCL = {frozenset(["AB", "BC"]): "B", frozenset(["BC", "CA"]): "C", frozenset(["CA", "AB"]): "A"}


def cong(conds):
    S = [c for c in conds if c in SIDES]; Ag = [c for c in conds if c in ANGS]
    if len(S) == 3:
        return True
    if len(S) >= 2 and any(INCL[frozenset(p)] in Ag for p in itertools.combinations(S, 2)):
        return True
    if len(Ag) >= 2 and len(S) >= 1:
        return True
    return False


def cond_s(cs):
    order = ["AB", "BC", "CA", "A", "B", "C"]
    return ", ".join(("%s = %s" % (c, SIDES[c])) if c in SIDES else ("∠%s = ∠%s" % (c, ANGS[c])) for c in sorted(cs, key=order.index))


def q5(r):
    allc = list(SIDES) + list(ANGS)
    trips = [t for t in itertools.combinations(allc, 3)]
    T_ = [t for t in trips if cong(t)]; F_ = [t for t in trips if not cong(t)]
    # 검산: 세 각만 같은 경우는 합동이 아니고, 세 변은 합동
    assert not cong(("A", "B", "C")) and cong(("AB", "BC", "CA")) and not cong(("AB", "CA", "B"))
    want_not = r.random() < 0.6
    if want_not:
        ans = cond_s(r.choice(F_)); wrong = [cond_s(t) for t in r.sample(T_, 4)]
    else:
        ans = cond_s(r.choice(T_)); wrong = [cond_s(t) for t in r.sample(F_, 4)]
    ch, a = pick(r, ans, wrong)
    return dict(type="mc", prompt="△ABC와 △DEF에서 다음 조건이 주어질 때, △ABC ≡ △DEF라 할 수 %s 것은?" % ("없는" if want_not else "있는"), choices=ch, answer=a,
                why="SSS, SAS(끼인각), ASA(한 변과 두 각이면 나머지 각도 같아 ASA)인지 확인한다. 정답: %s" % ans, topic="삼각형의 합동 조건", level="중")


def q6(r):
    while True:
        a, b = r.randint(25, 70), r.randint(25, 70)
        if 60 <= a + b <= 130 and a != b:
            break
    # 삼각형 ABD: B에서 각 a, D에서 각 b
    B, Dd = (0, 0), (110, 0)
    A = inter(B, (math.cos(math.radians(a)), -math.sin(math.radians(a))), Dd, (-math.cos(math.radians(b)), -math.sin(math.radians(b))))
    C = (B[0] + Dd[0] - A[0], B[1] + Dd[1] - A[1])
    assert near(angle_at(B, A, Dd), a) and near(angle_at(Dd, A, B), b)
    assert near(math.dist(A, B), math.dist(C, Dd)) and near(math.dist(A, Dd), math.dist(C, B))
    tgt = r.choice(["BCD", "ADC", "ABC"])
    val = {"BCD": angle_at(C, B, Dd), "ADC": angle_at(Dd, A, C), "ABC": angle_at(B, A, C)}[tgt]
    ans = round(val)
    assert ans == {"BCD": 180 - a - b, "ADC": a + b, "ABC": a + b}[tgt]
    body = poly([A, B, C, Dd]) + ln(B, Dd) + arc_mark(B, A, Dd, 14, D(a), 26, size=9) + arc_mark(Dd, A, B, 14, D(b), 26, size=9) + labels([A, B, C, Dd], "ABCD")
    fig = fit([A, B, C, Dd], body, pad=14, maxw=190, maxh=95)
    wrong = [180 - ans, a, b, abs(a - b), ans + 10, 180 - a - b if tgt != "BCD" else a + b]
    ch, an = mc(r, ans, wrong, fmt=D, lo=0, hi=179)
    return dict(type="mc", prompt="오른쪽 그림의 사각형 ABCD에서 AB = CD, AD = CB이고 ∠ABD = %d°, ∠ADB = %d°일 때, ∠%s의 크기는?" % (a, b, tgt),
                figure=fig, choices=ch, answer=an,
                why="△ABD ≡ △CDB (SSS 합동)이므로 ∠CDB = ∠ABD = %d°, ∠CBD = ∠ADB = %d°, ∠BCD = ∠BAD = %d°. ∠%s = %d°." % (a, b, 180 - a - b, tgt, ans),
                topic="SSS 합동의 활용", level="중")


def q7(r):
    a, b = r.sample(range(3, 15), 2)
    xs = [x for x in range(1, 100) if tri_ok(a, b, x)]
    ans = len(xs)
    assert ans == 2 * min(a, b) - 1
    wrong = [ans + 1, ans - 1, ans + 2, a + b - 1, max(a, b) - min(a, b) + 1, 2 * min(a, b)]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="세 변의 길이가 %d cm, %d cm, x cm인 삼각형이 만들어지도록 하는 자연수 x의 개수는?" % (a, b), choices=ch, answer=an,
                why="%d − %d < x < %d + %d이므로 x = %d, …, %d의 %d개." % (max(a, b), min(a, b), a, b, xs[0], xs[-1], ans), topic="삼각형의 세 변의 길이 사이의 관계", level="중")


def square_fig(a):
    s = 100
    A, B, C, Dd = (0, 0), (0, s), (s, s), (s, 0)
    E = (s * math.tan(math.radians(a)), s)
    Fp = (s, s - E[0])
    P = inter(A, (E[0] - A[0], E[1] - A[1]), B, (Fp[0] - B[0], Fp[1] - B[1]))
    return A, B, C, Dd, E, Fp, P


def q8(r):
    a = r.randint(20, 40)
    A, B, C, Dd, E, Fp, P = square_fig(a)
    assert near(math.dist(B, E), math.dist(C, Fp)) and near(angle_at(A, B, E), a)
    tgt = r.choice(["DFB", "BFC", "AEC", "APB"])
    val = {"DFB": angle_at(Fp, Dd, B), "BFC": angle_at(Fp, B, C), "AEC": angle_at(E, A, C), "APB": angle_at(P, A, B)}[tgt]
    ans = round(val)
    assert ans == {"DFB": 90 + a, "BFC": 90 - a, "AEC": 90 + a, "APB": 90}[tgt]
    body = poly([A, B, C, Dd]) + ln(A, E) + ln(B, Fp) + ang_label(A, B, E, D(a), 9, 16) + labels([A, B, C, Dd], "ABCD") \
        + tx((E[0], E[1] + 10), "E", 10) + tx((Fp[0] + 9, Fp[1]), "F", 10) + tx((P[0] - 10, P[1] + 1), "P", 10)
    fig = fit([A, B, C, Dd, (0, 112)], body, pad=12, maxw=150, maxh=110)
    wrong = [180 - ans, 90 - a if ans != 90 - a else 90 + a, a, 2 * a, ans + 10, 90]
    ch, an = mc(r, ans, wrong, fmt=D, lo=0, hi=179)
    return dict(type="mc", prompt="오른쪽 그림과 같은 정사각형 ABCD에서 두 점 E, F는 각각 변 BC, CD 위의 점이고 BE = CF이다. 선분 AE와 BF의 교점을 P라 하고 ∠BAE = %d°일 때, ∠%s의 크기는?" % (a, tgt),
                figure=fig, choices=ch, answer=an,
                why="△ABE ≡ △BCF (SAS 합동: AB = BC, ∠ABE = ∠BCF = 90°, BE = CF)이므로 ∠CBF = ∠BAE = %d°, ∠BFC = ∠AEB = %d°. ∠%s = %d°." % (a, 90 - a, tgt, ans),
                topic="SAS 합동의 활용", level="중")


def q12_perim(r):
    P = r.randint(9, 24)
    tris = {tuple(sorted(t)) for t in itertools.product(range(1, P), repeat=2) for t in [(t[0], t[1], P - t[0] - t[1])] if t[2] >= 1 and tri_ok(*t)}
    ans = len(tris)
    allt = {tuple(sorted((a, b, P - a - b))) for a in range(1, P) for b in range(1, P) if P - a - b >= 1}
    wrong = [ans + 1, ans - 1 if ans > 1 else ans + 3, ans + 2, len(allt), ans * 2, ans + 4]
    ch, an = mc(r, ans, wrong, lo=0)
    ex_ = sorted(tris)[:2]
    return dict(type="mc", prompt="세 변의 길이가 모두 자연수이고 둘레의 길이가 %d cm인 삼각형의 개수는? (단, 합동인 삼각형은 한 가지로 센다.)" % P, choices=ch, answer=an,
                why="가장 긴 변이 둘레의 절반 미만이어야 한다. (%s) 등 %d가지." % ("), (".join(", ".join(map(str, t)) for t in ex_), ans), topic="삼각형의 세 변의 길이 사이의 관계", level="상")


def eq_pair_D_on_BC(a, s=110):
    """정삼각형 ABC (A 위), 변 BC 위의 D (∠BAD = a), 정삼각형 ADE (E는 AC 오른쪽)"""
    B, C = (0, 0), (s, 0)
    A = (s / 2, -s * math.sqrt(3) / 2)
    BD = s * math.sin(math.radians(a)) / math.sin(math.radians(120 - a))
    Dd = (BD, 0)
    # B → C 로 보내는 A 중심 회전으로 D → E
    ang = None
    for g in (60, -60):
        if math.dist(rot(B, A, g), C) < 1e-6:
            ang = g
    E = rot(Dd, A, ang)
    return A, B, C, Dd, E


def q10(r):
    a = r.randint(12, 48)
    A, B, C, Dd, E = eq_pair_D_on_BC(a)
    assert near(angle_at(A, B, Dd), a) and near(math.dist(A, Dd), math.dist(A, E)) and near(angle_at(A, Dd, E), 60)
    tgt = r.choice(["AEC", "CDE", "CED", "ADC"])
    val = {"AEC": angle_at(E, A, C), "CDE": angle_at(Dd, C, E), "CED": angle_at(E, C, Dd), "ADC": angle_at(Dd, A, C)}[tgt]
    ans = round(val)
    assert near(val, ans) and ans == {"AEC": 120 - a, "CDE": a, "CED": 60 - a, "ADC": 60 + a}[tgt]
    body = poly([A, B, C]) + poly([A, Dd, E]) + ln(C, E) + ang_label(A, B, Dd, D(a), 9, 16) \
        + labels([A, B, C], "ABC") + tx((Dd[0], Dd[1] + 10), "D", 10) + tx((E[0] + 9, E[1]), "E", 10)
    fig = fit([A, B, C, Dd, E, (Dd[0], Dd[1] + 8), (E[0] + 8, E[1])], body, pad=12, maxw=175, maxh=118)
    wrong = [a, 60 - a, 120 - a, 60 + a, 180 - ans, ans + 10]
    ch, an = mc(r, ans, wrong, fmt=D, lo=0, hi=179)
    return dict(type="mc", prompt="오른쪽 그림과 같이 정삼각형 ABC의 변 BC 위에 점 D를 잡고, 선분 AD를 한 변으로 하는 정삼각형 ADE를 그렸다. ∠BAD = %d°일 때, ∠%s의 크기는?" % (a, tgt),
                figure=fig, choices=ch, answer=an,
                why="△ABD ≡ △ACE (SAS 합동: AB = AC, AD = AE, ∠BAD = ∠CAE = %d°). ∠AEC = ∠ADB = %d°, ∠ACE = ∠ABD = 60°. ∠%s = %d°." % (a, 120 - a, tgt, ans),
                topic="정삼각형과 합동", level="상")


def q11(r):
    a = r.randint(35, 85)
    s = 110
    A = (s / 2, -s * math.sqrt(3) / 2); B = (0, 0); C = (s, 0)
    t = s * math.sin(math.radians(120 - a)) / (math.sin(math.radians(a)) + math.sin(math.radians(120 - a)))
    P = lambda U, V, k: (U[0] + (V[0] - U[0]) * k / s, U[1] + (V[1] - U[1]) * k / s)
    Dd, E, Fp = P(A, B, t), P(B, C, t), P(C, A, t)
    assert near(angle_at(Dd, A, Fp), a) and near(math.dist(A, Dd), math.dist(B, E)) and near(math.dist(B, E), math.dist(C, Fp))
    tgt = r.choice(["BDE", "CEF", "DEC", "AFE"])
    val = {"BDE": angle_at(Dd, B, E), "CEF": angle_at(E, C, Fp), "DEC": angle_at(E, Dd, C), "AFE": angle_at(Fp, A, E)}[tgt]
    ans = round(val)
    assert near(val, ans) and ans == {"BDE": 120 - a, "CEF": 120 - a, "DEC": 180 - a, "AFE": 180 - a}[tgt]
    body = poly([A, B, C]) + poly([Dd, E, Fp]) + arc_mark(Dd, A, Fp, 13, D(a), 25, size=9) + labels([A, B, C], "ABC") \
        + lab(Dd, (s / 2, -s * 0.3), "D", 9) + lab(E, (s / 2, -s * 0.3), "E", 9) + lab(Fp, (s / 2, -s * 0.3), "F", 9)
    fig = fit([A, B, C], body, pad=14, maxw=150, maxh=110)
    wrong = [a, 120 - a if ans != 120 - a else 180 - a, 60 + a if 60 + a < 180 else a - 10, 180 - ans, ans + 10, 60]
    ch, an = mc(r, ans, wrong, fmt=D, lo=0, hi=179)
    return dict(type="mc", prompt="오른쪽 그림과 같이 정삼각형 ABC의 세 변 AB, BC, CA 위에 AD = BE = CF가 되도록 세 점 D, E, F를 잡았다. ∠ADF = %d°일 때, ∠%s의 크기는?" % (a, tgt),
                figure=fig, choices=ch, answer=an,
                why="△ADF ≡ △BED ≡ △CFE (SAS 합동)이므로 △DEF는 정삼각형이고 ∠BED = ∠CFE = %d°. ∠%s = %d°." % (a, tgt, ans),
                topic="정삼각형과 합동", level="상")


# [12/20 교체] 삼각형 세 변 관계가 다섯 문항(2·7·9·12·13)이라 하나를 작도 순서 문항으로 바꾼다.
# 2쪽 왼쪽 단에 긴 작도 과정이 들어가면 넘쳐서, 작도 문항은 1쪽 9번에 두고 옛 9번(둘레가 일정한 삼각형의 개수)을 12번으로 옮겼다.
# 옛 12번(x, kx, c — 7번과 같은 유형)은 뺐다.
# 각 작도: (제목, 단계 목록, 선행 관계 [(먼저, 나중)], 교과서 순서)
CONSTR = [("∠XOY와 크기가 같은 각을 반직선 PQ를 한 변으로 하여 작도하는 과정",
           ["점 O를 중심으로 하는 원을 그려 OX, OY와 만나는 점을 각각 A, B라 한다.",
            "점 P를 중심으로 하고 반지름의 길이가 OA인 원을 그려 PQ와 만나는 점을 C라 한다.",
            "컴퍼스로 AB의 길이를 잰다.",
            "점 C를 중심으로 하고 반지름의 길이가 AB인 원을 그려 앞에서 그린 원과 만나는 점을 D라 한다.",
            "두 점 P, D를 지나는 반직선 PD를 긋는다."],
           [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]),
          ("세 변의 길이 a, b, c가 주어질 때 △ABC를 작도하는 과정",
           ["직선 l을 긋고 그 위에 길이가 a인 선분 BC를 잡는다.",
            "점 B를 중심으로 하고 반지름의 길이가 c인 원을 그린다.",
            "점 C를 중심으로 하고 반지름의 길이가 b인 원을 그린다.",
            "두 원의 교점을 A라 하고 AB, AC를 긋는다."],
           [(0, 1), (0, 2), (1, 3), (2, 3)]),
          ("두 변의 길이 b, c와 그 끼인각 ∠A의 크기가 주어질 때 △ABC를 작도하는 과정",
           ["∠A와 크기가 같은 ∠XAY를 작도한다.",
            "점 A를 중심으로 하고 반지름의 길이가 c인 원을 그려 반직선 AX와 만나는 점을 B라 한다.",
            "점 A를 중심으로 하고 반지름의 길이가 b인 원을 그려 반직선 AY와 만나는 점을 C라 한다.",
            "두 점 B, C를 잇는다."],
           [(0, 1), (0, 2), (1, 3), (2, 3)]),
          ("한 변의 길이 a와 그 양 끝 각 ∠B, ∠C의 크기가 주어질 때 △ABC를 작도하는 과정",
           ["길이가 a인 선분 BC를 작도한다.",
            "∠B와 크기가 같은 ∠PBC를 작도한다.",
            "∠C와 크기가 같은 ∠QCB를 작도한다.",
            "반직선 BP와 반직선 CQ의 교점을 A라 한다."],
           [(0, 1), (0, 2), (1, 3), (2, 3)])]
SAME_T = ["OA = OB", "OA = PC", "OB = PD", "PC = PD", "AB = CD", "∠AOB = ∠CPD", "OB = PC"]
SAME_F = ["OA = AB", "OB = CD", "PC = CD", "AB = PD", "OA = PQ"]


def q9(r):
    kind = r.choice(["order", "order", "order", "fact"])
    if kind == "fact":
        title, steps, dep = CONSTR[0]
        wf = r.random() < 0.6
        ch, an = odd_one(r, SAME_T, SAME_F, wf)
        return dict(type="mc", prompt="다음은 %s이다. 이 작도에 대한 설명으로 %s 것은?" % (title, "옳지 않은" if wf else "옳은"),
                    box={"title": "", "lines": ["(%d) %s" % (i + 1, t) for i, t in enumerate(steps)]},
                    choices=ch, answer=an,
                    why="두 원의 반지름이 같으므로 OA = OB = PC = PD, 컴퍼스로 AB의 길이를 옮겼으므로 AB = CD. 따라서 △AOB ≡ △CPD (SSS 합동)이고 ∠AOB = ∠CPD. 정답: %s" % ch[int(an) - 1],
                    topic="크기가 같은 각의 작도", level="상")
    title, steps, dep = r.choice(CONSTR)
    n = len(steps)
    lab = "ㄱㄴㄷㄹㅁ"[:n]
    perm = list(range(n)); r.shuffle(perm)          # perm[k] = k번째 글자(ㄱ, ㄴ, …)에 적힌 단계 번호
    valid = lambda o: all(o.index(x) < o.index(y) for x, y in dep)
    orders = list(itertools.permutations(range(n)))
    goods = [o for o in orders if valid(o)]
    key = tuple(range(n))                              # 교과서 순서(첫째가 반드시 앞, 마지막이 반드시 끝)
    assert key in goods
    show = lambda o: " → ".join(lab[perm.index(st)] for st in o)
    bads = [o for o in orders if not valid(o)]
    r.shuffle(bads)
    # 오답: 처음 단계는 맞고 중간이 틀린 것 위주 + 처음부터 틀린 것
    bads.sort(key=lambda o: (o[0] != 0) + (o[-1] != n - 1) * 0.5 + r.random())
    wrong = [show(o) for o in bads[:4]]
    assert all(not valid(o) for o in bads[:4]) and len(set(wrong + [show(key)])) == 5
    ch, an = pick(r, show(key), wrong)
    others = [show(o) for o in goods if o != key]
    return dict(type="mc", prompt="다음은 %s을 순서 없이 나열한 것이다. 작도 순서를 바르게 나열한 것은?" % title,
                box={"title": "", "lines": ["%s. %s" % (lab[k], steps[perm[k]]) for k in range(n)]},
                choices=ch, answer=an,
                why="%s 순서로 작도한다.%s" % (show(key), (" (%s 순서도 가능하지만 보기에는 없다.)" % ", ".join(others)) if others else ""),
                topic="작도 순서", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        st = sorted(r.sample(range(2, 13), 5))
        ok = [t for t in itertools.combinations(st, 3) if tri_ok(*t)]
        if 2 <= len(ok) <= 8:
            break
    ans = len(ok)
    return dict(type="short", prompt="길이가 %s cm인 막대가 하나씩 있다. 이 중 세 개를 골라 삼각형을 만들 때, 만들 수 있는 서로 다른 삼각형의 개수를 구하시오." % ", ".join(map(str, st)),
                answer=str(ans), accept=[str(ans), "%d개" % ans], unit="개",
                why="세 막대를 고르는 경우를 모두 확인: %s (%d개)." % (" / ".join("(%s)" % ", ".join(map(str, t)) for t in ok), ans), topic="삼각형의 세 변의 길이 사이의 관계", level="중")


def s14(r):
    be = r.randint(40, 75); k = r.randint(3, 9)
    s = min(60, 85 / math.tan(math.radians(be)))
    B, C = (0, 0), (2 * s, 0)
    A = (s, -s * math.tan(math.radians(be)))
    Dd = (s, 0)
    assert near(angle_at(B, A, C), be) and near(angle_at(A, B, Dd), angle_at(A, C, Dd))
    bad = 90 - be
    body = poly([A, B, C]) + ln(A, Dd, dash=False) + arc_mark(B, A, C, 14, D(be), 26, size=9) + labels([A, B, C], "ABC") + tx((Dd[0], 10), "D", 10)
    fig = fit([A, B, C, (s, 14)], body, pad=12, maxw=150, maxh=100)
    pr = ("오른쪽 그림과 같이 AB = AC인 삼각형 ABC에서 ∠A의 이등분선이 변 BC와 만나는 점을 D라 하자. BC = %d cm, ∠B = %d°일 때, 합동인 두 삼각형을 찾아 합동 조건을 쓰고, BD의 길이와 ∠BAD의 크기를 구하시오. (풀이 과정을 쓰시오.)" % (2 * k, be))
    return dict(type="essay", prompt=pr, figure=fig, answer="BD = %d cm, ∠BAD = %d°" % (k, bad), h=46,
                model="△ABD와 △ACD에서 AB = AC, ∠BAD = ∠CAD, AD는 공통이므로 △ABD ≡ △ACD (SAS 합동). 따라서 BD = CD = [[%d/2]] = %d (cm), ∠C = ∠B = %d°. ∠BAC = 180° − 2 × %d° = %d°이므로 ∠BAD = %d°." % (
                    2 * k, k, be, be, 180 - 2 * be, bad),
                keyPoints=["△ABD ≡ △ACD (SAS)", "BD = %d cm" % k, "∠BAD = %d°" % bad],
                rubric=[{"text": "△ABD ≡ △ACD 와 SAS 합동(대응하는 변·각을 밝힘)", "points": 4}, {"text": "BD = %d cm" % k, "points": 2},
                        {"text": "∠BAD = %d°" % bad, "points": 2}], topic="SAS 합동의 활용", level="중상")


def s15(r):
    s = r.choice([6, 8, 10, 12, 14, 16])
    k = r.randint(1, s // 2 - 1) if r.random() < 0.5 else r.randint(s // 2 + 1, s - 1)
    S = 100.0 / s
    A, B, C, Dd = (0, 0), (0, s * S), (s * S, s * S), (s * S, 0)
    O = (s * S / 2, s * S / 2)
    H = (k * S, s * S)
    I = (s * S, s * S - k * S)
    assert near(angle_at(O, H, I), 90)
    L = 0.95 * s * S
    uh = unit((H[0] - O[0], H[1] - O[1])); ui = unit((I[0] - O[0], I[1] - O[1]))
    E = (O[0] + uh[0] * L, O[1] + uh[1] * L); G = (O[0] + ui[0] * L, O[1] + ui[1] * L)
    Fp = (E[0] + G[0] - O[0], E[1] + G[1] - O[1])
    area = abs(sum(P[0] * Q[1] - Q[0] * P[1] for P, Q in zip([O, H, C, I], [H, C, I, O]))) / 2 / S / S
    assert near(area, s * s / 4)
    body = (poly([A, B, C, Dd]) + poly([O, H, C, I], fill="#ddd", w=0.6) + poly([O, E, Fp, G]) + ln(A, C, dash=True, w=0.6) + ln(B, Dd, dash=True, w=0.6)
            + labels([A, B, C, Dd], "ABCD") + tx((O[0], O[1] - 9), "O", 10) + tx((H[0] - 4, H[1] + 10), "H", 10) + tx((I[0] + 9, I[1] - 4), "I", 10)
            + lab(E, O, "E", 9) + lab(G, O, "G", 9) + lab(Fp, O, "F", 9))
    fig = fit([A, B, C, Dd, E, Fp, G], body, pad=12, maxw=160, maxh=118)
    pr = ("오른쪽 그림과 같이 한 변의 길이가 %d cm인 정사각형 ABCD의 두 대각선의 교점 O 위에 정사각형 OEFG의 꼭짓점 O를 겹쳐 놓았다. 변 OE와 변 BC의 교점을 H, 변 OG와 변 CD의 교점을 I라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
          "(1) △OBH ≡ △OCI임을 합동 조건을 들어 설명하시오.\n(2) BH = %d cm일 때, CI의 길이와 사각형 OHCI의 넓이를 구하시오.") % (s, k)
    return dict(type="essay", prompt=pr, figure=fig, answer="(1) ASA 합동 (2) CI = %d cm, 넓이 %d cm^2" % (k, s * s // 4), h=54,
                model="(1) OB = OC, ∠OBH = ∠OCI = 45°, ∠BOH = 90° − ∠HOC = ∠COI이므로 △OBH ≡ △OCI (ASA 합동). (2) CI = BH = %d cm. "
                      "사각형 OHCI = △OHC + △OCI = △OHC + △OBH = △OBC = [[1/4]] × %d^2 = %d (cm^2)." % (k, s, s * s // 4),
                keyPoints=["OB = OC", "∠OBH = ∠OCI = 45°", "∠BOH = ∠COI", "ASA", "CI = %d" % k, "넓이 %d" % (s * s // 4)],
                rubric=[{"text": "OB = OC, ∠OBH = ∠OCI = 45°", "points": 2}, {"text": "∠BOH = ∠COI (= 90° − ∠HOC)", "points": 2},
                        {"text": "(1) ASA 합동", "points": 1}, {"text": "CI = %d cm" % k, "points": 2},
                        {"text": "(2) 넓이 = △OBC = %d cm^2" % (s * s // 4), "points": 3}], topic="ASA 합동의 활용", level="상")


def s16(r):
    a = r.randint(20, 38)
    given_e = r.random() < 0.5            # 주어지는 각: ∠CAD 또는 ∠CEB
    s1 = 70.0
    s2 = s1 * math.sin(math.radians(a)) / math.sin(math.radians(60 - a))
    if s2 > 160 or s2 < 25:
        return s16(r)
    B, C, Dd = (0, 0), (s1, 0), (s1 + s2, 0)
    A = (s1 / 2, -s1 * math.sqrt(3) / 2); E = (s1 + s2 / 2, -s2 * math.sqrt(3) / 2)
    P = inter(A, (Dd[0] - A[0], Dd[1] - A[1]), B, (E[0] - B[0], E[1] - B[1]))
    assert near(angle_at(A, C, Dd), a) and near(angle_at(B, C, E), a)
    bpd = round(angle_at(P, B, Dd)); assert bpd == 120 and near(angle_at(P, B, Dd), 120)
    body = poly([A, B, C]) + poly([E, C, Dd]) + ln(A, Dd) + ln(B, E) + labels([A, B, C], "ABC") + tx((Dd[0] + 6, Dd[1] + 8), "D", 10) \
        + tx((E[0] + 4, E[1] - 9), "E", 10) + tx((P[0], P[1] - 10), "P", 10) + dot(P, 1.6)
    fig = fit([A, B, Dd, E, (Dd[0] + 8, Dd[1] + 8), (E[0], E[1] - 8)], body, pad=12, maxw=200, maxh=110)
    assert near(angle_at(E, C, B), 60 - a) and near(angle_at(Dd, A, C), 60 - a)
    if given_e:
        pr = ("오른쪽 그림과 같이 선분 BD 위의 점 C에 대하여 선분 BC, CD를 각각 한 변으로 하는 정삼각형 ABC, ECD를 그렸다. 선분 AD와 BE의 교점을 P라 하고 ∠CEB = %d°일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) △ACD ≡ △BCE임을 합동 조건을 들어 설명하시오.\n(2) ∠ADC와 ∠BPD의 크기를 각각 구하시오.") % (60 - a)
        return dict(type="essay", prompt=pr, figure=fig, answer="(1) SAS 합동 (2) ∠ADC = %d°, ∠BPD = 120°" % (60 - a), h=62,
                    model="(1) AC = BC, CD = CE, ∠ACD = ∠BCE = 180° − 60° = 120°이므로 △ACD ≡ △BCE (SAS 합동). "
                          "(2) ∠ADC = ∠BEC = %d°. ∠CBE = 180° − 120° − %d° = %d°이므로 삼각형 PBD에서 ∠BPD = 180° − (%d° + %d°) = 120°." % (60 - a, 60 - a, a, a, 60 - a),
                    keyPoints=["AC = BC, CD = CE", "∠ACD = ∠BCE = 120°", "SAS", "∠ADC = %d°" % (60 - a), "∠BPD = 120°"],
                    rubric=[{"text": "AC = BC, CD = CE", "points": 2}, {"text": "∠ACD = ∠BCE = 120°", "points": 3}, {"text": "(1) SAS 합동", "points": 2},
                            {"text": "∠ADC = ∠BEC = %d°" % (60 - a), "points": 3}, {"text": "(2) ∠BPD = 120° (삼각형 PBD의 내각 이용)", "points": 4}],
                    topic="정삼각형과 합동", level="최상")
    pr = ("오른쪽 그림과 같이 선분 BD 위의 점 C에 대하여 선분 BC, CD를 각각 한 변으로 하는 정삼각형 ABC, ECD를 그렸다. 선분 AD와 BE의 교점을 P라 하고 ∠CAD = %d°일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
          "(1) △ACD ≡ △BCE임을 합동 조건을 들어 설명하시오.\n(2) ∠CBE와 ∠BPD의 크기를 각각 구하시오.") % a
    return dict(type="essay", prompt=pr, figure=fig, answer="(1) SAS 합동 (2) ∠CBE = %d°, ∠BPD = 120°" % a, h=62,
                model="(1) AC = BC, CD = CE, ∠ACD = ∠BCE = 180° − 60° = 120°이므로 △ACD ≡ △BCE (SAS 합동). "
                      "(2) ∠CBE = ∠CAD = %d°. ∠ADC = 180° − 120° − %d° = %d°이므로 삼각형 PBD에서 ∠BPD = 180° − (%d° + %d°) = 120°." % (a, a, 60 - a, a, 60 - a),
                keyPoints=["AC = BC, CD = CE", "∠ACD = ∠BCE = 120°", "SAS", "∠CBE = %d°" % a, "∠BPD = 120°"],
                rubric=[{"text": "AC = BC, CD = CE", "points": 2}, {"text": "∠ACD = ∠BCE = 120°", "points": 3}, {"text": "(1) SAS 합동", "points": 2},
                        {"text": "∠CBE = ∠CAD = %d°" % a, "points": 3}, {"text": "(2) ∠BPD = 120° (삼각형 PBD의 내각 이용)", "points": 4}],
                topic="정삼각형과 합동", level="최상")


# [12/20 교차 검토] 세 변 관계 문항이 2·7·12·13번 넷이라 13번(서답)을 '합동 조건을 만족시키는 나머지 조건 쓰기'로 바꾼다.
def s13_cong(r):
    V1, V2 = "ABC", "DEF"
    side = lambda i, j, V: V[min(i, j)] + V[max(i, j)] if (i, j) != (0, 2) and (i, j) != (2, 0) else V[2] + V[0]
    ang = lambda i, V: "∠" + V[i]
    kind = r.choice(["SSS", "SAS", "ASA"])
    i = r.randrange(3)                      # 기준 꼭짓점
    j, k = (i + 1) % 3, (i + 2) % 3
    sd = lambda a, b: (side(a, b, V1), side(a, b, V2))
    if kind == "SSS":
        given = [sd(i, j), sd(j, k)]; ask = sd(k, i); ans = "%s = %s" % ask
        why = "세 쌍의 대응변의 길이가 각각 같아야 하므로 %s = %s." % ask
    elif kind == "SAS":
        given = [sd(i, j), (ang(j, V1), ang(j, V2))]; ask = sd(j, k); ans = "%s = %s" % ask
        why = "∠%s를 끼인각으로 하는 두 변이 같아야 하므로 %s = %s." % (V1[j], ask[0], ask[1])
    else:
        given = [sd(i, j), (ang(i, V1), ang(i, V2))]; ask = (ang(j, V1), ang(j, V2)); ans = "%s = %s" % ask
        why = "변 %s의 양 끝 각이 같아야 하므로 %s = %s." % (given[0][0], ask[0], ask[1])
    r.shuffle(given)
    acc = [ans, "%s = %s" % (ask[1], ask[0]), ans.replace(" ", ""), ("%s=%s" % (ask[1], ask[0]))]
    if not ask[0].startswith("∠"):
        acc += ["%s = %s" % (ask[0][::-1], ask[1][::-1]), "%s = %s" % (ask[0], ask[1][::-1]), "%s = %s" % (ask[0][::-1], ask[1])]
    return dict(type="short", prompt="△ABC와 △DEF에서 %s, %s일 때, △ABC ≡ △DEF (%s 합동)이 되기 위해 더 필요한 조건 하나를 쓰시오."
                % ("%s = %s" % given[0], "%s = %s" % given[1], kind),
                answer=ans, accept=list(dict.fromkeys(acc)), unit="", why=why, topic="삼각형의 합동 조건", level="중")


# ======================================================================
# [12/20 현행 맞춤] 바꾸지 않은 문항이 이미 서버에 올라간 21~40회와 똑같이 나오게 하는 장치.
# 한 회차의 모든 문항이 난수 r 하나를 차례로 쓰므로, 바꾼 문항이 난수를 다르게 쓰면 뒤 문항이 모두 달라진다.
# 그래서 바꾼 자리에서는 옛 문항(_old_…)을 먼저 만들어 r 을 예전과 똑같이 쓰고(결과는 버림),
# 새 문항은 그 시점의 r 상태에서 갈라진 별도 난수 r2 로 만든다.
import random as _keep_rnd


def keep(old, new, name=None):
    def w(r):
        old(r)
        saved = list(_CNT) if "_CNT" in globals() else None          # 정답 번호 고르기 카운터도 예전 그대로 되돌린다
        r2 = _keep_rnd.Random("keep-%s-%r" % (name or new.__name__, r.getstate()[1][:8]))
        it = new(r2)
        if saved is not None:
            _CNT[:] = saved
        return it
    w.__name__ = name or getattr(new, "__name__", "new")
    return w


# ---- 옛 문항(난수 소비용, 12/20 이전 코드 그대로) ----
def _old_q9(r):
    P = r.randint(9, 24)
    tris = {tuple(sorted(t)) for t in itertools.product(range(1, P), repeat=2) for t in [(t[0], t[1], P - t[0] - t[1])] if t[2] >= 1 and tri_ok(*t)}
    ans = len(tris)
    allt = {tuple(sorted((a, b, P - a - b))) for a in range(1, P) for b in range(1, P) if P - a - b >= 1}
    wrong = [ans + 1, ans - 1 if ans > 1 else ans + 3, ans + 2, len(allt), ans * 2, ans + 4]
    ch, an = mc(r, ans, wrong, lo=0)
    ex_ = sorted(tris)[:2]
    return dict(type="mc", prompt="세 변의 길이가 모두 자연수이고 둘레의 길이가 %d cm인 삼각형의 개수는? (단, 합동인 삼각형은 한 가지로 센다.)" % P, choices=ch, answer=an,
                why="가장 긴 변이 둘레의 절반 미만이어야 한다. (%s) 등 %d가지." % ("), (".join(", ".join(map(str, t)) for t in ex_), ans), topic="삼각형의 세 변의 길이 사이의 관계", level="상")


def _old_q12(r):
    while True:
        k = r.choice([2, 3])
        c = r.randint(8, 30)
        xs = [x for x in range(1, 200) if tri_ok(x, k * x, c)]
        if 3 <= len(xs) <= 15:
            break
    ans = len(xs)
    lo_wrong = len([x for x in range(1, 200) if x + k * x > c])  # 한 조건만 본 경우(무한이 아니게 c 이하로 자름)
    wrong = [ans + 1, ans - 1, ans + 2, ans - 2, len([x for x in range(1, c) if x * (k + 1) >= c and (k - 1) * x <= c])]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="세 변의 길이가 x cm, %dx cm, %d cm인 삼각형이 만들어지도록 하는 자연수 x의 개수는?" % (k, c), choices=ch, answer=an,
                why="x + %dx > %d, x + %d > %dx를 모두 만족해야 한다. x = %d, …, %d의 %d개." % (k, c, c, k, xs[0], xs[-1], ans), topic="삼각형의 세 변의 길이 사이의 관계", level="상")



if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, keep(_old_q9, q9), q10, q11, keep(_old_q12, q12_perim), keep(s13, s13_cong), s14, s15, s16])
