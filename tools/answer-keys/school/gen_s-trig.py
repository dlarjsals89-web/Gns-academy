#!/usr/bin/env python3
"""대수-03 「삼각함수」(s-trig) ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 15 → 12/18 2층 T팀 개편).
12/18 대수 8단원 재구성: 이 단원은 일반각·호도법·부채꼴·삼각함수의 정의·부호·삼각함수 사이의 관계만 다룬다.
그래프·주기·최대최소·성질(2nπ+θ, −θ, π±θ, π/2±θ) 문항은 s-trigfn(대수-04 삼각함수의 그래프)으로 옮겼다(옛 판: work/alg/T/orig)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math
from trig_tlib import mc, mc_str, kset, _mc_common, num, pis, pplain, jo, cst, coef, M, SETS, QN

META = dict(unit="s-trig", tag="대수-03", title="삼각함수", grade="대수")

# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        al = r.choice([x for x in range(20, 350, 10) if x % 90])
        ns = r.sample([-2, -1, 1, 2, 3], 4)
        trues = [al + 360 * n for n in ns]
        bad = r.choice([360 * r.choice([-1, 1, 2]) - al, al + 180 + 360 * r.choice([-2, -1, 1])])
        opts = trues + [bad]
        if len(set(opts)) == 5 and (bad - al) % 360 != 0 and all((t - al) % 360 == 0 for t in trues):
            break
    # 오답 4개가 모두 '동경이 일치하는 각'이어야 하므로 채움값을 쓰는 mc() 대신 common.mc 를 그대로 쓴다
    ch, an = _mc_common(r, bad, trues, fmt=lambda v: num(v) + "°")
    return dict(type="mc", prompt="다음 중 %d°와 동경이 일치하지 않는 각은?" % al, choices=ch, answer=an,
                why="%d° + 360° × n (n은 정수) 꼴이 아닌 것: %s°." % (al, num(bad)), topic="일반각", level="하")


def q2(r):
    while True:
        rr = r.randint(2, 12)
        c = r.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(5, 6), F(5, 4), F(4, 3), F(3, 2)])
        S = rr * rr * c / 2
        l = rr * c
        if S.denominator > 4:
            continue
        break
    assert math.isclose(math.sqrt(2 * float(S) * math.pi / (float(c) * math.pi)), rr)
    ch, an = mc(r, l, [l / 2, rr * rr * c, 2 * l, S, l + c], fmt=pis, lo=0)
    prompt = "중심각의 크기가 %s이고 넓이가 %s인 부채꼴의 호의 길이는?" % (pis(c), pis(S))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="[[1/2]]r^2 × %s = %s에서 r = %d. 호의 길이 l = rθ = %s." % (pis(c), pis(S), rr, pplain(l)), topic="부채꼴의 호의 길이와 넓이", level="하")


TRI = [(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17), (6, 8, 10)]


def q3(r):
    a, b, h = r.choice(TRI)
    a *= r.choice([1, -1]); b *= r.choice([1, -1])
    s, c, t = F(b, h), F(a, h), F(b, a)
    exprs = {"sinθ + cosθ": (s + c, [s - c, c - s, -s - c, F(abs(b) + abs(a), h)]),
             "sinθ − cosθ": (s - c, [s + c, c - s, -s - c, F(abs(b) - abs(a), h)]),
             "sinθ × tanθ": (s * t, [-s * t, c * t, s / t, F(b * b, abs(a) * h)]),
             "cosθ + tanθ": (c + t, [-c + t, c - t, s + t, F(abs(a), h) + F(abs(b), abs(a))])}
    e = r.choice(list(exprs))
    ans, wrong = exprs[e]
    assert math.isclose(float(s), b / math.hypot(a, b)) and math.isclose(float(c), a / math.hypot(a, b))
    ch, an = mc(r, ans, wrong, fmt=num)
    prompt = "원점 O와 점 P(%s, %s)에 대하여 동경 OP가 나타내는 각의 크기를 θ라 할 때, %s의 값은?" % (num(a), num(b), e)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="OP = %d이므로 sinθ = %s, cosθ = %s, tanθ = %s. %s = %s." % (h, plain(s), plain(c), plain(t), e, plain(ans)), topic="삼각함수의 정의", level="하")


SG = {1: (1, 1, 1), 2: (1, -1, -1), 3: (-1, -1, 1), 4: (-1, 1, -1)}
EX = {"sinθ cosθ": lambda s, c, t: s * c, "sinθ tanθ": lambda s, c, t: s * t, "cosθ tanθ": lambda s, c, t: c * t,
      "sinθ": lambda s, c, t: s, "cosθ": lambda s, c, t: c, "tanθ": lambda s, c, t: t}


def q4(r):
    while True:
        qd = r.randint(1, 4)
        e1, e2 = r.sample(list(EX), 2)
        s1 = EX[e1](*SG[qd]); s2 = EX[e2](*SG[qd])
        hits = [q for q in range(1, 5) if EX[e1](*SG[q]) == s1 and EX[e2](*SG[q]) == s2]
        if hits == [qd]:
            break
    # 실제 각으로 검산
    th = math.radians(90 * (qd - 1) + 37)
    s, c = math.sin(th), math.cos(th)
    assert (EX[e1](s, c, s / c) > 0) == (s1 > 0) and (EX[e2](s, c, s / c) > 0) == (s2 > 0)
    opts = [QN[1], QN[2], QN[3], QN[4], "제1사분면 또는 제3사분면" if qd in (2, 4) else "제2사분면 또는 제4사분면"]
    prompt = "%s %s 0, %s %s 0을 동시에 만족시키는 θ는 제몇사분면의 각인가?" % (e1, ">" if s1 > 0 else "<", e2, ">" if s2 > 0 else "<")
    return dict(type="mc", prompt=prompt, choices=opts, answer=str(qd),
                why="사분면별 부호(sin, cos, tan): 제1사분면(+, +, +), 제2사분면(+, −, −), 제3사분면(−, −, +), 제4사분면(−, +, −). 두 조건을 모두 만족시키는 것은 %s." % QN[qd],
                topic="삼각함수의 부호", level="하")


def q5(r):
    k = r.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(-1, 2), F(-1, 3), F(4, 3), F(5, 4), F(-2, 3), F(6, 5)])
    sc = (k * k - 1) / 2
    what = r.choice(["sinθ cosθ", "sin^3 θ + cos^3 θ", "tanθ + [[1/tanθ]]", "(sinθ − cosθ)^2"])
    vals = {"sinθ cosθ": (sc, [(k * k + 1) / 2, k * k - 1, (1 - k * k) / 2, k * k / 2]),
            "sin^3 θ + cos^3 θ": (k ** 3 - 3 * sc * k, [k ** 3, k * (1 + sc), k ** 3 + 3 * sc * k, k * (1 - 2 * sc)]),
            "tanθ + [[1/tanθ]]": (1 / sc, [sc, -1 / sc, 2 / sc, 1 / (k * k)]),
            "(sinθ − cosθ)^2": (1 - 2 * sc, [1 + 2 * sc, k * k, 2 + k * k, 1 - sc])}
    ans, wrong = vals[what]
    # 실제 θ로 검산: sinθ+cosθ = √2 sin(θ+π/4) = k
    th = math.asin(float(k) / math.sqrt(2)) - math.pi / 4
    s, c = math.sin(th), math.cos(th)
    real = {"sinθ cosθ": s * c, "sin^3 θ + cos^3 θ": s ** 3 + c ** 3, "tanθ + [[1/tanθ]]": s / c + c / s, "(sinθ − cosθ)^2": (s - c) ** 2}[what]
    assert math.isclose(real, float(ans), rel_tol=1e-9, abs_tol=1e-12)
    ch, an = mc(r, ans, wrong, fmt=num)
    prompt = "sinθ + cosθ = %s일 때, %s의 값은?" % (num(k), what)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="양변을 제곱하면 1 + 2sinθ cosθ = %s → sinθ cosθ = %s. %s = %s." % (plain(k * k), plain(sc), what.replace("[[1/tanθ]]", "1/tanθ"), plain(ans)),
                topic="삼각함수 사이의 관계", level="중")



# ------------------------------------------------------------------ 서답·서술
def s13(r):
    t = r.choice([F(1, 2), F(1), F(2), F(3), F(3, 4), F(4, 3), F(1, 3), F(2, 3), F(3, 2)])
    qd = r.randint(1, 4)
    c = 2 * (1 + t * t)
    tan = t if qd in (1, 3) else -t
    rng = {1: "0 < θ < [[π/2]]", 2: "[[π/2]] < θ < π", 3: "π < θ < [[3π/2]]", 4: "[[3π/2]] < θ < 2π"}[qd]
    th = math.atan(float(t))
    th = {1: th, 2: math.pi - th, 3: math.pi + th, 4: 2 * math.pi - th}[qd]
    assert math.isclose(1 / (1 + math.sin(th)) + 1 / (1 - math.sin(th)), float(c)) and math.isclose(math.tan(th), float(tan))
    prompt = "%s인 θ에 대하여 [[1/1 + sinθ]] + [[1/1 − sinθ]] = %s일 때, tanθ의 값을 구하시오." % (rng, fs(c))
    return dict(type="short", prompt=prompt, answer=plain(tan), accept=[num(tan), plain(tan)] + ([str(float(tan)), str(float(tan)).replace("-", M)] if F(tan).denominator in (2, 4) else []),
                why="통분하면 [[2/cos^2 θ]] = %s → cos^2 θ = %s, tan^2 θ = [[1/cos^2 θ]] − 1 = %s. %s이므로 tanθ = %s." % (plain(c), plain(2 / c), plain(t * t), QN[qd], plain(tan)),
                topic="삼각함수 사이의 관계", level="중")


def s14(r):
    L = r.randint(6, 40)
    rr = F(L, 4)
    S = F(L * L, 16)
    th = 2
    # 표본 검산
    best = max((x * (L - 2 * x) / 2, x) for x in [L * i / 4000 for i in range(1, 2000)])
    assert math.isclose(best[0], float(S), rel_tol=1e-6) and math.isclose(best[1], float(rr), rel_tol=1e-3)
    prompt = "둘레의 길이가 %d인 부채꼴의 넓이가 최대일 때, 이 부채꼴의 반지름의 길이, 넓이의 최댓값, 중심각의 크기를 차례로 구하시오. (풀이 과정을 쓰시오.)" % L
    model = ("반지름의 길이를 r, 호의 길이를 l이라 하면 2r + l = %d에서 l = %d − 2r (0 < r < %s). 넓이 S = [[1/2]]rl = [[1/2]]r(%d − 2r) = −(r − %s)^2 + %s. "
             "따라서 r = %s일 때 최댓값 %s, 이때 l = %s이고 중심각 θ = [[l/r]] = 2(라디안).") % (L, L, plain(F(L, 2)), L, plain(rr), plain(S), plain(rr), plain(S), plain(L - 2 * rr))
    return dict(type="essay", prompt=prompt, answer="반지름 %s, 넓이의 최댓값 %s, 중심각 2(라디안)" % (plain(rr), plain(S)), h=48, model=model,
                keyPoints=["S = [[1/2]]r(%d − 2r)" % L, "r = %s, 최댓값 %s" % (plain(rr), plain(S)), "θ = 2"],
                rubric=[{"text": "넓이를 r에 대한 식 S = [[1/2]]r(%d − 2r) 로 나타냄" % L, "points": 3},
                        {"text": "완전제곱식으로 r = %s 일 때 최댓값 %s" % (plain(rr), plain(S)), "points": 3},
                        {"text": "중심각 2(라디안)", "points": 2}],
                topic="부채꼴의 넓이의 최대", level="중상")


def s15(r):
    a, b, h = r.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17), (7, 24, 25), (24, 7, 25), (9, 40, 41), (40, 9, 41), (20, 21, 29), (21, 20, 29)])
    qd = r.choice([2, 4])
    s, c = (F(b, h), F(-a, h)) if qd == 2 else (F(-b, h), F(a, h))
    k = s + c
    sc = (k * k - 1) / 2
    assert sc == s * c
    dif = s - c
    # 유일성: z^2 − kz + sc = 0의 두 근 중 사분면 조건에 맞는 배정은 하나
    roots = {s, c}
    cands = [(x, y) for x in roots for y in roots if x != y and ((x > 0 and y < 0) if qd == 2 else (x < 0 and y > 0))]
    assert cands == [(s, c)]
    rng = "[[π/2]] < θ < π" if qd == 2 else "[[3π/2]] < θ < 2π"
    prompt = ("%s인 θ에 대하여 sinθ + cosθ = %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) sinθ cosθ의 값을 구하시오.\n(2) sinθ − cosθ의 값을 구하시오." % (rng, num(k)))
    model = ("(1) 양변을 제곱하면 1 + 2sinθ cosθ = %s이므로 sinθ cosθ = %s. (2) (sinθ − cosθ)^2 = 1 − 2sinθ cosθ = %s. "
             "%s에서 sinθ %s 0, cosθ %s 0이므로 sinθ − cosθ %s 0. 따라서 sinθ − cosθ = %s.") % (
        plain(k * k), plain(sc), plain(dif * dif), rng.replace("[[", "").replace("]]", ""), ">" if qd == 2 else "<", "<" if qd == 2 else ">", ">" if qd == 2 else "<", plain(dif))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (plain(sc), plain(dif)), h=60, model=model,
                keyPoints=["제곱: 1 + 2sinθcosθ = %s" % plain(k * k), "(1) %s" % plain(sc), "(sinθ − cosθ)^2 = %s" % plain(dif * dif), "부호 판단", "(2) %s" % plain(dif)],
                rubric=[{"text": "(1) 양변을 제곱하여 sin^2θ + cos^2θ = 1 을 이용함", "points": 2}, {"text": "(1) sinθ cosθ = %s" % plain(sc), "points": 2},
                        {"text": "(2) (sinθ − cosθ)^2 = %s" % plain(dif * dif), "points": 2},
                        {"text": "(2) θ의 범위에서 sinθ − cosθ의 부호를 판단함", "points": 2}, {"text": "(2) sinθ − cosθ = %s" % plain(dif), "points": 2}],
                topic="삼각함수 사이의 관계와 부호", level="상")




# ------------------------------------------------------------------ 12/18 새 문항
def q2b(r):
    """호도법: 옳지 않은 것"""
    while True:
        ds = r.sample([d for d in range(15, 721, 15) if d % 90] + [-30, -45, -60, -120, -135, -150, -210, -240, -315], 5)
        bad = r.randrange(5)
        st = []
        for i, d in enumerate(ds):
            c = F(d, 180)
            if i == bad:
                w = r.choice([F(d, 360), F(180, d), c + F(1, 6), c - F(1, 12), F(d, 90)])
                if w == c or w == 0:
                    break
                c = w
            st.append((d, c))
        else:
            if all((F(d, 180) == c) == (i != bad) for i, (d, c) in enumerate(st)):
                break
    form = [r.random() < 0.5 for _ in st]
    show = lambda d, c, f: ("%s° = %s" % (num(d), pis(c))) if f else ("%s = %s°" % (pis(c), num(d)))
    ans = show(*st[bad], form[bad])
    wrong = [show(d, c, f) for i, ((d, c), f) in enumerate(zip(st, form)) if i != bad]
    ch, an = mc_str(r, ans, wrong)
    return dict(type="mc", prompt="다음 중 옳지 않은 것은?", choices=ch, answer=an,
                why="180° = π(라디안)이므로 d° = [[dπ/180]]. 옳지 않은 것: %s (바르게: %s° = %s)." % (ans, num(st[bad][0]), pplain(F(st[bad][0], 180))),
                topic="호도법", level="하")


def quad_of_deg(x):
    x = x % 360
    assert x % 90
    return int(x // 90) + 1


def qset(S):
    return "제" + ", ".join(str(q) for q in sorted(S)) + "사분면"


def q6n(r):
    """θ/n 의 사분면"""
    q = r.randint(1, 4)
    n = r.choice([2, 3])
    S = set()
    for m in range(-6, 7):
        lo, hi = 90 * (q - 1) + 360 * m, 90 * q + 360 * m
        a, b = F(lo, n), F(hi, n)
        mid = (a + b) / 2
        # 구간 (a, b) 가 한 사분면 안에 있는지 확인
        assert quad_of_deg(float(a) + 1e-6) == quad_of_deg(float(b) - 1e-6) == quad_of_deg(float(mid))
        S.add(quad_of_deg(float(mid)))
    assert len(S) == n
    import itertools
    pool = [set(c) for k in (n - 1, n, n + 1) for c in itertools.combinations(range(1, 5), k) if set(c) != S and 0 < k < 5]
    r.shuffle(pool)
    ch, an = mc_str(r, qset(S), [qset(x) for x in pool])
    frac = "[[θ/%d]]" % n
    return dict(type="mc", prompt="θ가 제%d사분면의 각일 때, 각 %s를 나타내는 동경이 있을 수 있는 사분면을 모두 고른 것은?" % (q, frac), choices=ch, answer=an,
                why="360° × k%s < θ < 360° × k + %d°에서 %s 나누면 %s의 범위는 k를 %s 나눈 나머지에 따라 %s." % (
                    (" + %d°" % (90 * (q - 1))) if q > 1 else "", 90 * q, jo(n, "으로"), frac, jo(n, "으로"), qset(S)), topic="일반각과 사분면", level="중")


RANGE = {1: "0 < θ < [[π/2]]", 2: "[[π/2]] < θ < π", 3: "π < θ < [[3π/2]]", 4: "[[3π/2]] < θ < 2π"}
SGN = {1: {"s": 1, "c": 1, "t": 1}, 2: {"s": 1, "c": -1, "t": -1}, 3: {"s": -1, "c": -1, "t": 1}, 4: {"s": -1, "c": 1, "t": -1}}
NAME = {"s": "sinθ", "c": "cosθ", "t": "tanθ"}


def lin(v):
    """(sin, cos, tan) 계수 → '2sinθ − tanθ'"""
    out = ""
    for k, c in zip("sct", v):
        if c == 0:
            continue
        body = ("" if abs(c) == 1 else str(abs(c))) + NAME[k]
        if not out:
            out = (M if c < 0 else "") + body
        else:
            out += (" − " if c < 0 else " + ") + body
    return out or "0"


def q7n(r):
    """부호와 절댓값: 식 간단히"""
    q = r.choice([2, 3, 4])
    X, Y = r.sample("sct", 2)
    Z = "s-c" if q in (2, 4) else "s+c"
    sgn = SGN[q]
    zs = (sgn["s"] if q == 2 else -1) if Z == "s-c" else -1     # Q2: sin−cos>0, Q4: <0, Q3: sin+cos<0
    e1, e2 = r.choice([1, -1]), r.choice([1, -1])
    vec = {"s": 0, "c": 0, "t": 0}
    vec[X] += sgn[X]
    vec[Y] += e1 * sgn[Y]
    zt = {"s": 1, "c": (-1 if Z == "s-c" else 1)}
    for k in "sc":
        vec[k] += e2 * zs * zt[k]
    ans = tuple(vec[k] for k in "sct")
    # 수치 검산
    for d in (7, 33, 61, 83):
        th = math.radians(90 * (q - 1) + d)
        s, c, t = math.sin(th), math.cos(th), math.tan(th)
        val = {"s": s, "c": c, "t": t}
        z = s - c if Z == "s-c" else s + c
        lhs = abs(val[X]) + e1 * abs(val[Y]) + e2 * abs(z)
        assert math.isclose(lhs, ans[0] * s + ans[1] * c + ans[2] * t, abs_tol=1e-12)
    wrong = []
    for f1 in (1, -1):
        for f2 in (1, -1):
            for f3 in (1, -1):
                v = {"s": 0, "c": 0, "t": 0}
                v[X] += f1 * sgn[X]; v[Y] += f2 * e1 * sgn[Y]
                for k in "sc":
                    v[k] += f3 * e2 * zs * zt[k]
                w = tuple(v[k] for k in "sct")
                if w != ans and w not in wrong:
                    wrong.append(w)
    r.shuffle(wrong)
    ch, an = mc_str(r, lin(ans), [lin(w) for w in wrong])
    zstr = "sinθ − cosθ" if Z == "s-c" else "sinθ + cosθ"
    expr = "√{%s^2 θ} %s |%s| %s |%s|" % (NAME[X][:3], "+" if e1 > 0 else "−", NAME[Y], "+" if e2 > 0 else "−", zstr)
    return dict(type="mc", prompt="%s일 때, %s를 간단히 하면?" % (RANGE[q], expr), choices=ch, answer=an,
                why="%s에서 sinθ %s 0, cosθ %s 0, tanθ %s 0, %s %s 0이므로 정리하면 %s." % (
                    QN[q], *[">" if sgn[k] > 0 else "<" for k in "sct"], zstr, ">" if zs > 0 else "<", lin(ans)),
                topic="삼각함수의 부호", level="중")


IDT = [("(1 − sin^2 θ)(1 + tan^2 θ) = 1", lambda s, c, t: (1 - s * s) * (1 + t * t), lambda s, c, t: 1),
       ("[[1/cosθ]] − cosθ = sinθ tanθ", lambda s, c, t: 1 / c - c, lambda s, c, t: s * t),
       ("tan^2 θ − sin^2 θ = tan^2 θ sin^2 θ", lambda s, c, t: t * t - s * s, lambda s, c, t: t * t * s * s),
       ("(sinθ + cosθ)^2 + (sinθ − cosθ)^2 = 2", lambda s, c, t: (s + c) ** 2 + (s - c) ** 2, lambda s, c, t: 2),
       ("[[cosθ/1 − sinθ]] − [[cosθ/1 + sinθ]] = 2tanθ", lambda s, c, t: c / (1 - s) - c / (1 + s), lambda s, c, t: 2 * t),
       ("sin^4 θ − cos^4 θ = 2sin^2 θ − 1", lambda s, c, t: s ** 4 - c ** 4, lambda s, c, t: 2 * s * s - 1),
       ("[[1/1 + sinθ]] + [[1/1 − sinθ]] = [[2/cos^2 θ]]", lambda s, c, t: 1 / (1 + s) + 1 / (1 - s), lambda s, c, t: 2 / (c * c)),
       ("tanθ + [[1/tanθ]] = [[1/sinθ cosθ]]", lambda s, c, t: t + 1 / t, lambda s, c, t: 1 / (s * c)),
       # 성립하지 않는 것
       ("(sinθ + cosθ)^2 = 1", lambda s, c, t: (s + c) ** 2, lambda s, c, t: 1),
       ("[[1/cosθ]] − cosθ = cosθ tanθ", lambda s, c, t: 1 / c - c, lambda s, c, t: c * t),
       ("sin^4 θ + cos^4 θ = 1", lambda s, c, t: s ** 4 + c ** 4, lambda s, c, t: 1),
       ("tan^2 θ − sin^2 θ = tan^2 θ cos^2 θ", lambda s, c, t: t * t - s * s, lambda s, c, t: t * t * c * c),
       ("(1 − cos^2 θ)(1 + tan^2 θ) = 1", lambda s, c, t: (1 - c * c) * (1 + t * t), lambda s, c, t: 1),
       ("[[1/1 + sinθ]] + [[1/1 − sinθ]] = [[2/sin^2 θ]]", lambda s, c, t: 1 / (1 + s) + 1 / (1 - s), lambda s, c, t: 2 / (s * s)),
       ("tanθ + [[1/tanθ]] = sinθ cosθ", lambda s, c, t: t + 1 / t, lambda s, c, t: s * c),
       ("[[cosθ/1 − sinθ]] − [[cosθ/1 + sinθ]] = 2sinθ", lambda s, c, t: c / (1 - s) - c / (1 + s), lambda s, c, t: 2 * s)]


def ident_true(i):
    res = []
    for d in (0.3, 1.1, 2.0, 2.9, 4.0, 5.5):
        s, c = math.sin(d), math.cos(d)
        L, R = IDT[i][1](s, c, s / c), IDT[i][2](s, c, s / c)
        res.append(math.isclose(L, R, rel_tol=1e-9, abs_tol=1e-12))
    assert all(res) or not any(res[:3]), IDT[i][0]
    return all(res)


def q9n(r):
    while True:
        idx = r.sample(range(len(IDT)), 3)
        truth = [ident_true(i) for i in idx]
        if any(truth):
            break
    ch, an = kset(r, truth)
    lines = ["%s. %s" % ("ㄱㄴㄷ"[j], IDT[i][0]) for j, i in enumerate(idx)]
    return dict(type="mc", prompt="<보기>의 등식 중 항상 성립하는 것만을 있는 대로 고른 것은? (단, 각 식의 분모는 0이 아니다.)",
                box={"title": "보기", "lines": lines}, choices=ch, answer=an,
                why="sin^2 θ + cos^2 θ = 1, tanθ = [[sinθ/cosθ]]를 이용해 좌변을 정리하면 성립하는 것은 %s." % ch[int(an) - 1],
                topic="삼각함수 사이의 관계(모의고사 변형)", level="중상")


def q10n(r):
    while True:
        a = r.choice([2, 3, 4, 5, 6, 8, 9])
        b = r.choice([x for x in range(-a + 1, a) if x != 0])
        s = F(b, a)
        p = (s * s - 1) / 2
        ask = r.choice(["k", "sin^3 θ + cos^3 θ", "tanθ + [[1/tanθ]]"])
        if ask == "k":
            ans = a * p
            wrong = [a * (s * s + 1) / 2, a * (1 - s * s) / 2, p, a * (s * s - 1), -a * p - 1]
        elif ask == "sin^3 θ + cos^3 θ":
            ans = s ** 3 - 3 * p * s
            wrong = [s ** 3, s * (1 + p), s ** 3 + 3 * p * s, -ans, s * (1 - 2 * p)]
        else:
            ans = 1 / p
            wrong = [p, -1 / p, 2 / p, 1 / (s * s), a * p]
        if ans.denominator <= 64 and abs(ans.numerator) <= 200:
            break
    # 실제 θ로 검산: sinθ + cosθ = s
    th = math.asin(float(s) / math.sqrt(2)) - math.pi / 4
    sn, cs = math.sin(th), math.cos(th)
    k = a * sn * cs
    assert math.isclose(a * sn * sn - b * sn + k, 0, abs_tol=1e-12) and math.isclose(a * cs * cs - b * cs + k, 0, abs_tol=1e-12)
    real = {"k": k, "sin^3 θ + cos^3 θ": sn ** 3 + cs ** 3, "tanθ + [[1/tanθ]]": sn / cs + cs / sn}[ask]
    assert math.isclose(real, float(ans), rel_tol=1e-9)
    ch, an = mc(r, ans, wrong, fmt=num)
    eq = "%dx^2 %s %sx + k = 0" % (a, "−" if b > 0 else "+", "" if abs(b) == 1 else str(abs(b)))
    tail = " (단, k는 상수이다.)" if ask != "k" else ""
    return dict(type="mc", prompt="x에 대한 이차방정식 %s의 두 근이 sinθ, cosθ일 때, %s의 값은?%s" % (eq, "상수 k" if ask == "k" else ask, tail),
                choices=ch, answer=an,
                why="근과 계수의 관계에서 sinθ + cosθ = %s, sinθ cosθ = [[k/%d]]. 첫 식을 제곱하면 1 + 2sinθ cosθ = %s → sinθ cosθ = %s. 구하는 값 %s." % (
                    plain(s), a, plain(s * s), plain(p), plain(ans)), topic="삼각함수 사이의 관계(근과 계수)", level="중상")


TRIP = [(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17), (7, 24, 25), (24, 7, 25)]
COND = {"sinθ cosθ < 0": lambda s, c: s * c < 0, "sinθ cosθ > 0": lambda s, c: s * c > 0,
        "sinθ tanθ < 0": lambda s, c: s * s / c < 0, "sinθ tanθ > 0": lambda s, c: s * s / c > 0}


def q11n(r):
    """(가) 부호 조건 (나) 분수식 = k"""
    a, b, h = r.choice(TRIP)
    kind = r.choice(["sin", "cos"])
    sg = r.choice([1, -1])
    v = F(sg * b, h)                       # sinθ 또는 cosθ
    k = 2 / v
    cond = r.choice(list(COND))
    # 조건을 만족하는 (sinθ, cosθ) 후보
    sols = []
    for o in (1, -1):
        w = F(o * a, h)
        s, c = (v, w) if kind == "sin" else (w, v)
        if COND[cond](s, c):
            sols.append((s, c))
    if len(sols) != 1:
        return q11n(r)
    s, c = sols[0]
    ask = r.choice(["tanθ", "sinθ + cosθ", "sinθ − cosθ" if kind == "cos" else "cosθ"])
    vals = {"tanθ": s / c, "sinθ + cosθ": s + c, "sinθ − cosθ": s - c, "cosθ": c}
    ans = vals[ask]
    wrong = [-ans, 1 / ans if ans else F(7), s + c, s - c, c - s, -s - c, c / s, -c / s]
    th = math.atan2(float(s), float(c))
    f = (math.sin(th) / (1 + math.cos(th)) + (1 + math.cos(th)) / math.sin(th)) if kind == "sin" else (math.cos(th) / (1 + math.sin(th)) + (1 + math.sin(th)) / math.cos(th))
    assert math.isclose(f, float(k), rel_tol=1e-9)
    ch, an = mc(r, ans, wrong, fmt=num)
    na = "[[sinθ/1 + cosθ]] + [[1 + cosθ/sinθ]]" if kind == "sin" else "[[cosθ/1 + sinθ]] + [[1 + sinθ/cosθ]]"
    prompt = "다음 조건을 만족시키는 θ에 대하여 %s의 값은?\n(가) %s\n(나) %s = %s" % (ask, cond, na, num(k))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="(나)를 통분하면 분자가 %s^2 θ + (1 + %sθ)^2 = 2(1 + %sθ)이므로 (나)의 좌변 = [[2/%sθ]] = %s → %sθ = %s. "
                    "(가)에서 %s, 따라서 sinθ = %s, cosθ = %s, 구하는 값 %s." % (
                        kind, "cos" if kind == "sin" else "sin", "cos" if kind == "sin" else "sin", kind, plain(k), kind, plain(v),
                        "/".join(QN[q] for q in range(1, 5) if (SGN[q]["s"] > 0) == (s > 0) and (SGN[q]["c"] > 0) == (c > 0)), plain(s), plain(c), plain(ans)),
                topic="삼각함수 사이의 관계(모의고사 변형)", level="상")


KQ = [F(5, 4), F(4, 3), F(7, 5), F(6, 5), F(7, 6), F(9, 7), F(11, 8), F(8, 7), F(10, 9), F(11, 9), F(13, 10)]


def q12n(r):
    """단위원 위 점 P의 접선과 좌표축이 만드는 삼각형"""
    q = r.randint(1, 4)
    root = r.choice(KQ)
    k = 1 / (root * root - 1)               # 넓이 = 1/(2|sinθ cosθ|),  (s±c)^2 = 1 + 1/k
    sc = SGN[q]["s"] * SGN[q]["c"] * F(1, 2) / k
    if q in (1, 3):
        e, val = "sinθ + cosθ", (1 if q == 1 else -1) * root
    else:
        e, val = "sinθ − cosθ", (1 if q == 2 else -1) * root
    ask = r.choice([e, "tanθ + [[1/tanθ]]"])
    ans = val if ask == e else 1 / sc
    # 수치 검산: 사분면 안에서 넓이 조건을 만족하는 θ를 찾아 값 확인
    found = []
    for i in range(1, 20000):
        th = math.pi / 2 * (q - 1 + i / 20000)
        area = 0.5 * abs(1 / math.cos(th)) * abs(1 / math.sin(th))
        found.append((abs(area - float(k)), th))
    th = min(found)[1]
    sn, cs = math.sin(th), math.cos(th)
    realv = (sn + cs if e.endswith("+ cosθ") else sn - cs) if ask == e else sn / cs + cs / sn
    assert math.isclose(realv, float(ans), rel_tol=1e-3), (realv, ans)
    wrong = [-ans, ans * ans, 1 / ans, ans + 1 if ans > 0 else ans - 1, 2 * ans, ans / 2, (root * root) * (1 if ans > 0 else -1)]
    ch, an = mc(r, ans, wrong, fmt=num)
    prompt = ("좌표평면에서 원 x^2 + y^2 = 1 위의 점 P에 대하여 동경 OP가 나타내는 각의 크기를 θ(%s)라 하자. 점 P에서의 접선이 x축, y축과 만나는 점을 각각 Q, R라 할 때, "
              "삼각형 OQR의 넓이가 %s이다. %s의 값은? (단, O는 원점이다.)") % (RANGE[q], num(k), ask)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="P(cosθ, sinθ)에서의 접선 x cosθ + y sinθ = 1 → Q([[1/cosθ]], 0), R(0, [[1/sinθ]]). 넓이 [[1/2|sinθ cosθ|]] = %s → sinθ cosθ = %s(%s). 구하는 값 %s." % (
                    plain(k), plain(sc), QN[q], plain(ans)), topic="삼각함수의 정의와 관계(모의고사 변형)", level="상")


AX = {"x축": "x", "y축": "y", "원점": "o"}
SCOND = {"sinθ cosθ > 0": (1, 3), "sinθ cosθ < 0": (2, 4), "cosθ tanθ > 0": (1, 2), "cosθ tanθ < 0": (3, 4), "sinθ tanθ > 0": (1, 4), "sinθ tanθ < 0": (2, 3)}


def s16n(r):
    while True:
        k = r.randint(3, 8)
        axis = r.choice(list(AX))
        if axis == "x축":
            cand = [F(2 * n, k + 1) for n in range(0, 2 * k + 4)]
            eqs = "%dθ = −θ + 2nπ" % k
            form = ("θ = [[2nπ/%d]]" % (k + 1)) if (k + 1) % 2 else ("θ = [[nπ/%d]]" % ((k + 1) // 2) if (k + 1) > 2 else "θ = nπ")   # X r2: 약분
        elif axis == "y축":
            cand = [F(2 * n + 1, k + 1) for n in range(0, 2 * k + 4)]
            eqs = "%dθ = π − θ + 2nπ" % k
            form = "θ = [[(2n + 1)π/%d]]" % (k + 1)
        else:
            cand = [F(2 * n + 1, k - 1) for n in range(0, 2 * k + 4)]
            eqs = "%dθ = θ + π + 2nπ" % k
            form = "θ = [[(2n + 1)π/%d]]" % (k - 1)
        th = sorted({c for c in cand if 0 < c < 2 and (2 * c).denominator != 1})
        # 수치 검산: 두 동경의 대칭
        for c in th:
            x = float(c) * math.pi
            p, q2 = (math.cos(x), math.sin(x)), (math.cos(k * x), math.sin(k * x))
            want = {"x축": (p[0], -p[1]), "y축": (-p[0], p[1]), "원점": (-p[0], -p[1])}[axis]
            assert math.isclose(q2[0], want[0], abs_tol=1e-9) and math.isclose(q2[1], want[1], abs_tol=1e-9)
        cond = r.choice(list(SCOND))
        sel = [c for c in th if (int(c * 2) % 4) + 1 in SCOND[cond]]
        if 3 <= len(th) <= 12 and sel and len(sel) < len(th):
            break
    for c in sel:
        x = float(c) * math.pi
        s, co, t = math.sin(x), math.cos(x), math.tan(x)
        v = {"sinθ cosθ": s * co, "cosθ tanθ": co * t, "sinθ tanθ": s * t}[cond[:-4]]
        assert (v > 0) == (cond.endswith("> 0"))
    tot = sum(sel)
    prompt = ("0 < θ < 2π인 θ에 대하여 각 θ를 나타내는 동경과 각 %dθ를 나타내는 동경이 %s에 대하여 대칭이다. 다음 물음에 답하시오. "
              "(단, 각 θ를 나타내는 동경은 좌표축 위에 있지 않다.) (풀이 과정을 쓰시오.)\n(1) 가능한 θ의 개수를 구하시오.\n"
              "(2) (1)의 θ 중에서 %s 만족시키는 모든 θ의 값의 합을 구하시오.") % (k, axis, jo(cond, "을"))
    lst = ", ".join(pplain(c) for c in th)
    sl = ", ".join(pplain(c) for c in sel)
    model = ("(1) 두 동경이 %s에 대하여 대칭이므로 %s (n은 정수), 즉 %s. 0 < θ < 2π이고 동경이 좌표축 위에 있지 않은 것은 %s %d개. "
             "(2) %s이면 θ는 %s의 각이므로 %s. 합은 %s.") % (
        axis, eqs, form, jo(lst, "으로"), len(th), cond, " 또는 ".join(QN[q] for q in SCOND[cond]), sl, pplain(tot))
    return dict(type="essay", prompt=prompt, answer="(1) %d (2) %s" % (len(th), pplain(tot)), h=80, model=model,
                keyPoints=["대칭 조건 %s" % eqs, "θ = %s" % lst, "(1) %d개" % len(th), "%s → %s" % (cond, " 또는 ".join(QN[q] for q in SCOND[cond])), "(2) %s" % pplain(tot)],
                rubric=[{"text": "(1) 대칭 조건을 식으로 나타냄 (%s, n은 정수) — 그림으로 설명해도 인정" % eqs, "points": 3},
                        {"text": "(1) 0 < θ < 2π에서 좌표축 위의 각을 빼고 θ를 모두 구함 (%s)" % lst, "points": 3},
                        {"text": "(1) 개수 %d" % len(th), "points": 2},
                        {"text": "(2) %s 만족시키는 θ가 %s의 각임을 밝힘" % (jo(cond, "을"), " 또는 ".join(QN[q] for q in SCOND[cond])), "points": 3},
                        {"text": "(2) 해당하는 θ (%s)를 고르고 합 %s" % (sl, pplain(tot)), "points": 3}],
                topic="일반각과 동경의 대칭, 삼각함수의 부호", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2b, q2, q3, q4, q6n, q5, q7n, q9n, q10n, q11n, q12n, s13, s14, s15, s16n])
