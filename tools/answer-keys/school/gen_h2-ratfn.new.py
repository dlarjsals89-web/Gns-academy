#!/usr/bin/env python3
"""공수2-07 「유리함수」(h2-ratfn, 3차 — 좁아진 범위) ③ 응용·심화 학교 시험형 — 선택형 12 + 서답 1 + 서술 3 = 100점, 20회분
(2층 문제 검수팀 공통2-함수팀, 2026-12-23).
범위: 유리식의 계산(통분·부분분수), 유리함수의 그래프·점근선·평행이동·대칭·최대·최소·역함수, 그래프와 직선. 무리식·무리함수는 넣지 않는다(h2-irrfn).
옛 gen_h2-ratfn.py 의 유리함수 문항(q1·q2·q4·q5·q7·q9·q10·q12·s14·s16)을 그대로 옮기고, 무리함수 문항 자리를 새 유리함수 문항으로 채웠다.
모든 정답은 코드로 계산하고, 대입·전수 조사(격자점, 교점 개수, 사분면 부호표)로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h2fn_lib import *

META = dict(unit="h2-ratfn", tag="공수2-07", title="유리함수", grade="공통수학2")


# ------------------------------------------------------------------ 옛 생성기에서 옮긴 문항
def q1(r):
    m = r.choice([2, 3, 4]); d = r.choice([1, 2, 3, 4])
    terms = []
    for i in range(m):
        A = "x" if i == 0 else "(%s)" % pf([(1, "x"), (i * d, "")])
        terms.append("[[1/%s(%s)]]" % (A, pf([(1, "x"), ((i + 1) * d, "")])))
    a, b = m, m * d
    for x in (F(7), F(11, 3), F(-5, 2)):
        lhs = sum(1 / ((x + i * d) * (x + (i + 1) * d)) for i in range(m))
        assert lhs == F(a) / (x * (x + b))
    kind = r.choice(["a + b", "ab"])
    ans = a + b if kind == "a + b" else a * b
    wrong = ([1 + b, a * d + b, m + d, b + b] if kind == "a + b" else [b, d * b, m * d * d, a * (b + d)]) + [ans + 1, ans - 1]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%s = [[a/x(x + b)]]일 때, %s의 값은? (단, a, b는 상수이다.)" % (" + ".join(terms), kind), choices=ch, answer=an,
                why="부분분수로 변형하여 더하면 [[1/%d]]([[1/x]] − [[1/x + %d]]) = [[%d/x(x + %d)]]. a = %d, b = %d." % (d, b, a, b, a, b),
                topic="유리식의 계산(부분분수)", level="하")



def q2(r):
    while True:
        p = r.choice([x for x in range(-4, 5) if x != 0]); q = r.choice([x for x in range(-4, 5) if x != 0])
        c = r.choice([x for x in range(-6, 7) if x != 0])
        a, b = q, -p
        if c != a * b:
            break
    # y = (ax + c)/(x + b) = a + (c − ab)/(x + b) 의 점근선 x = −b, y = a
    assert -b == p and a == q
    kind = r.choice(["a + b", "ab", "a − b"])
    val = lambda A, B: {"a + b": A + B, "ab": A * B, "a − b": A - B}[kind]
    ans = val(a, b)
    wrong = [val(q, p), val(p, -q), val(-q, p), val(p, q), ans + 1, ans - 1]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="유리함수 y = [[ax %s %d/x + b]]의 그래프의 점근선의 방정식이 x = %s, y = %s일 때, %s의 값은? (단, a, b는 상수이다.)" % ("+" if c > 0 else M, abs(c), num(p), num(q), kind),
                choices=ch, answer=an, why="y = a + [[%d − ab/x + b]] 꼴이므로 점근선은 x = −b, y = a. b = %d, a = %d." % (c, b, a),
                topic="유리함수의 점근선", level="하")



def q4(r):
    while True:
        k = r.choice([x for x in range(-6, 7) if x != 0]); p = r.choice([x for x in range(-4, 5) if x != 0]); q = r.randint(-4, 4)
        a, b, c = q, k - p * q, -p
        if q != 0:
            break
    for x in (F(10), F(-7, 3)):
        assert F(k) / (x - p) + q == (a * x + b) / (x + c)
    ans = a + b + c
    ch, an = mc(r, ans, [q + (k + p * q) + p, q + k - p * q + p, -q + k + p * q - p, ans + 1, ans - 1, k + p + q])
    return dict(type="mc", prompt="유리함수 y = [[%d/x]]의 그래프를 x축의 방향으로 %s만큼, y축의 방향으로 %s만큼 평행이동한 그래프가 함수 y = [[ax + b/x + c]]의 그래프와 일치할 때, a + b + c의 값은? (단, a, b, c는 상수이다.)" % (k, num(p), num(q)) if k > 0 else
                "유리함수 y = −[[%d/x]]의 그래프를 x축의 방향으로 %s만큼, y축의 방향으로 %s만큼 평행이동한 그래프가 함수 y = [[ax + b/x + c]]의 그래프와 일치할 때, a + b + c의 값은? (단, a, b, c는 상수이다.)" % (-k, num(p), num(q)),
                choices=ch, answer=an, why="y = %s%s = [[%s/%s]]. a = %d, b = %d, c = %d." % (kfr(k, xp(p)), plus(q), pf([(a, "x"), (b, "")]), xp(p), a, b, c),
                topic="유리함수의 평행이동", level="하")



def q5(r):
    while True:
        p = r.randint(-3, 3); a = r.choice([x for x in range(-3, 4) if x != 0])
        K = r.choice([x for x in range(-12, 13) if x != 0])
        divs = [d for d in range(1, 13) if K % d == 0]
        if len(divs) < 2:
            continue
        d1, d2 = sorted(r.sample(divs, 2))
        m, n = p + d1, p + d2
        b = K - a * p     # y = (ax + b)/(x − p) = a + K/(x − p)
        break
    f = lambda x: (a * x + b) / F(x - p)
    vals = [f(F(m) + F(i, 50) * (n - m)) for i in range(51)]
    Mx, mn = max(vals), min(vals)
    assert Mx == max(f(m), f(n)) and mn == min(f(m), f(n))
    kind = r.choice(["최댓값", "최솟값", "합"])
    ans = Mx if kind == "최댓값" else mn if kind == "최솟값" else Mx + mn
    oth = mn if kind == "최댓값" else Mx
    wrong = [oth, a, Mx - mn, f(m) + f(n) - a, ans + 1, ans - 1] if kind != "합" else [Mx - mn, Mx + mn - a, 2 * Mx, 2 * mn, ans + 1, ans + a]
    ch, an = mc(r, ans, wrong)
    q = "최댓값은?" if kind == "최댓값" else "최솟값은?" if kind == "최솟값" else "최댓값과 최솟값의 합은?"
    return dict(type="mc", prompt="%s ≤ x ≤ %s에서 함수 y = %s의 %s" % (num(m), num(n), "[[%s/%s]]" % (pf([(a, "x"), (b, "")]), xp(p)), q),
                choices=ch, answer=an, why="y = %s%s이고 이 구간에서 %s하므로 x = %s일 때 %s, x = %s일 때 %s." % (kfr(K, xp(p)), plus(a), "감소" if K > 0 else "증가", num(m), num(f(m)), num(n), num(f(n))),
                topic="유리함수의 최대·최소", level="중")



def q7(r):
    while True:
        a = r.choice([x for x in range(-3, 4) if x != 0]); c = r.choice([x for x in range(-3, 4) if x != 0]); b = r.randint(-6, 6)
        K = b - a * c
        if K != 0 and b != 0:
            break
    Q = quadrants(a, b, c)
    # 넓게 점검
    Q2 = set()
    for i in range(-4000, 4001):
        x = F(i, 100)
        if x == -c or x == 0:
            continue
        y = (a * x + b) / (x + c)
        if y != 0:
            Q2.add(1 if x > 0 and y > 0 else 2 if x < 0 < y else 3 if x < 0 and y < 0 else 4)
    assert Q == Q2
    st = []
    st.append(("점근선의 방정식은 x = %s, y = %s이다." % (num(-c), num(a)), True))
    st.append(("점근선의 방정식은 x = %s, y = %s이다." % (num(c), num(a)), False))
    st.append(("그래프는 점 (%s, %s)에 대하여 대칭이다." % (num(-c), num(a)), True))
    st.append(("그래프는 점 (%s, %s)에 대하여 대칭이다." % (num(a), num(-c)), a == -c))
    st.append(("x > %s에서 x의 값이 증가하면 y의 값은 감소한다." % num(-c), K > 0))
    st.append(("그래프를 평행이동하면 y = %s의 그래프와 겹쳐진다." % ("[[%d/x]]" % K if K > 0 else "−[[%d/x]]" % -K), True))
    st.append(("그래프를 평행이동하면 y = %s의 그래프와 겹쳐진다." % ("[[%d/x]]" % -K if K < 0 else "−[[%d/x]]" % K), False))
    for qd in (1, 2, 3, 4):
        st.append(("그래프는 제%d사분면을 지나지 않는다." % qd, qd not in Q))
    st.append(("치역은 {y | y ≠ %s인 실수}이다." % num(a), True))
    st.append(("정의역은 {x | x ≠ %s인 실수}이다." % num(c), False))
    for _ in range(2000):
        pick = r.sample(st, 3)
        truth = tuple(v for _, v in pick)
        if any(truth) and len({t for t, _ in pick}) == 3 and sum(1 for t, _ in pick if "사분면" in t) == 1 and sum(1 for t, _ in pick if "점근선" in t) <= 1 \
                and sum(1 for t, _ in pick if "겹쳐진다" in t) <= 1 and sum(1 for t, _ in pick if "대칭" in t) <= 1:
            break
    else:
        raise AssertionError("q7 보기 고르기 실패")
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, an7 = pick_sets(r, key, SETS)
    return dict(type="mc", prompt="유리함수 y = %s에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % rat(a, b, c),
                box={"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], t) for i, (t, _) in enumerate(pick)]},
                choices=opts, answer=an7,
                why="y = %s%s이므로 점근선은 x = %s, y = %s이고 그래프는 점 (%s, %s)에 대하여 대칭이며, y = %s의 그래프를 평행이동한 것이다(x > %s에서 %s). 지나는 사분면은 %s. 따라서 %s 옳은 것은 %s." % (
                    kfr(K, pf([(1, "x"), (c, "")])), plus(a), num(-c), num(a), num(-c), num(a), ("[[%d/x]]" % K if K > 0 else "−[[%d/x]]" % -K), num(-c), "감소" if K > 0 else "증가",
                    ", ".join("제%d" % x for x in sorted(Q)) + "사분면", ", ".join("%s은 %s" % ("ㄱㄴㄷ"[i], "옳고" if t else "옳지 않고") for i, t in enumerate(truth)) + ",", key),
                topic="유리함수의 그래프의 성질", level="중")



def q9(r):
    while True:
        m = r.choice([x for x in range(-4, 5) if x != 0]); n = r.choice([x for x in range(-4, 5) if x != 0])
        a, c = m, -n
        u = r.randint(-3, 4); v = r.randint(-5, 6)
        if u + c == 0:
            continue
        b = v * (u + c) - a * u
        if b != a * c and b != 0:
            break
    f = lambda x: F(a * x + b, x + c)
    finv = lambda y: F(-c * y + b, y - a)
    assert f(u) == v and all(finv(f(F(t))) == t for t in range(-6, 7) if t != -c and f(F(t)) != a)
    # 역함수의 점근선: x = a, y = −c
    ans = a + b + c
    ch, an = mc(r, ans, [n + b - m, -a + b - c, a + b - c, a - b + c, ans + 1, ans - 1])
    return dict(type="mc", prompt="함수 y = [[ax + b/x + c]]의 그래프가 점 (%s, %s)를 지나고, 이 함수의 역함수의 그래프의 점근선의 방정식이 x = %s, y = %s일 때, a + b + c의 값은? (단, a, b, c는 상수이다.)" % (num(u), num(v), num(m), num(n)),
                choices=ch, answer=an, why="역함수의 점근선은 원래 점근선 x = −c, y = a를 바꾼 것이므로 a = %d, −c = %d. 점 대입으로 b = %d." % (a, n, b),
                topic="유리함수의 역함수", level="중상")



def q10(r):
    w = r.choice([1, 2, 3, 4, 5])
    K = w * w
    p = r.randint(-3, 3); q = r.choice([x for x in range(-3, 4) if x != 0])
    b = K - q * p       # y = (qx + b)/(x − p) = q + K/(x − p)
    f = lambda t: t + F(K) / t      # 두 점근선까지 거리의 합 (t = x − p > 0)
    ans = 2 * w
    assert f(F(w)) == ans and all(f(F(i, 13)) >= ans for i in range(1, 300))
    ch, an = mc(r, ans, [w, 4 * w, K, 2 * K, K + 1], lo=0)
    return dict(type="mc", prompt="함수 y = %s (x > %s)의 그래프 위의 점 P에서 이 그래프의 두 점근선에 이르는 거리의 합의 최솟값은?" % ("[[%s/%s]]" % (pf([(q, "x"), (b, "")]), xp(p)), num(p)),
                choices=ch, answer=an, why="y = [[%d/%s]]%s, P(t%s, [[%d/t]]%s) (t > 0)로 놓으면 거리의 합 t + [[%d/t]] ≥ 2√{%d} = %d." % (K, xp(p), plus(q), plus(p), K, plus(q), K, K, ans),
                topic="유리함수와 산술·기하평균 · 모의고사 변형", level="중상")



def q12(r):
    while True:
        K = r.choice([6, 8, 10, 12, 15, 16, 18, 20, -6, -8, -12, -18])
        p = r.randint(-3, 3); a = r.choice([x for x in range(-3, 4) if x != 0])
        b = K - a * p     # y = (ax + b)/(x − p) = a + K/(x − p)
        if b != 0:
            break
    pts = [(x, F(a * x + b, x - p)) for x in range(p - abs(K) - 2, p + abs(K) + 3) if x != p]
    ans = sum(1 for x, y in pts if y.denominator == 1)
    dK = sum(1 for d in range(1, abs(K) + 1) if K % d == 0)
    assert ans == 2 * dK
    ch, an = mc(r, ans, [dK, 2 * dK - 2, 2 * dK + 2, dK + 1, 2 * dK - 1], lo=0)
    return dict(type="mc", prompt="함수 y = %s의 그래프 위의 점 중에서 x좌표와 y좌표가 모두 정수인 점의 개수는?" % ("[[%s/%s]]" % (pf([(a, "x"), (b, "")]), xp(p))),
                choices=ch, answer=an, why="y = %s%s이므로 %s가 %d의 약수(음수 포함)이어야 한다. %d의 양의 약수 %d개 × 2 = %d." % (kfr(K, xp(p)), plus(a), xp(p), abs(K), abs(K), dK, ans),
                topic="유리함수의 그래프 위의 격자점 · 모의고사 변형", level="상")



def s14(r):
    while True:
        p = r.choice([x for x in range(-4, 5) if x != 0]); q = r.choice([x for x in range(-4, 5) if x != 0])
        u = r.choice([x for x in range(-3, 6) if x != p]); v = r.randint(-5, 6)
        a, c = q, -p
        b = v * (u - p) - q * u
        if b != a * c and v != q:
            break
    f = lambda x: F(a * x + b, x + c)
    assert f(u) == v
    # 대칭 확인: f(p + t) + f(p − t) = 2q
    assert all(f(p + t) + f(p - t) == 2 * q for t in (1, 2, F(1, 3), 5))
    K = b - a * c
    prompt = "유리함수 y = [[ax + b/x + c]]의 그래프가 점 (%s, %s)에 대하여 대칭이고 점 (%s, %s)를 지날 때, 상수 a, b, c의 값을 각각 구하시오. (풀이 과정을 쓰시오.)" % (num(p), num(q), num(u), num(v))
    model = ("y = [[ax + b/x + c]] = [[b − ac/x + c]] + a의 그래프는 두 점근선 x = −c, y = a의 교점에 대하여 대칭이다. 대칭점이 (%s, %s)이므로 c = %s, a = %s. "
             "y = [[%s/%s]]에 x = %s, y = %s를 대입하면 %s = [[%s + b/%s]], b = %s.") % (
        num(p), num(q), num(c), num(a), pf([(a, "x"), (1, "b")]), xp(p), num(u), num(v), num(v), num(a * u), num(u - p), num(b))
    return dict(type="essay", prompt=prompt, answer="a = %s, b = %s, c = %s" % (num(a), num(b), num(c)), h=46, model=model,
                keyPoints=["대칭점 = 점근선의 교점", "c = %d, a = %d" % (c, a), "b = %d" % b],
                rubric=[{"text": "그래프가 두 점근선의 교점 (−c, a)에 대하여 대칭임을 앎", "points": 2},
                        {"text": "a = %s, c = %s" % (num(a), num(c)), "points": 3},
                        {"text": "점 (%s, %s)를 대입하여 b = %s를 구함" % (num(u), num(v), num(b)), "points": 3}],
                topic="유리함수의 그래프의 대칭", level="중상")



def s16(r):
    n = r.choice([1, 2, 3]); w = r.choice([1, 2, 3])
    K = n * w * w
    p = r.randint(-3, 3); q = r.randint(-3, 3)
    s = n * w
    c0 = n * p + q
    lo_, hi_ = c0 - 2 * s, c0 + 2 * s
    # (1) 만나지 않는 c 의 범위 — 교점 개수를 직접 센다
    def cnt(c):
        # K/(x − p) + q = −n x + c,  t = x − p:  n t^2 − (c − np − q) t + K = 0
        B = c - n * p - q
        D = B * B - 4 * n * K
        if D < 0:
            return 0
        return 1 if D == 0 else 2
    for i in range(-80, 81):
        c = F(i, 4) + c0
        assert (cnt(c) == 0) == (lo_ < c < hi_)
        # 수치 점검: 점근선 양쪽 가지에서 따로 부호 변화·근접을 본다
        if (i % 9) == 0:
            g = lambda x: K / (x - p) + q - (-n * x + float(c))
            hit = False
            for side in (1, -1):
                xs = [p + side * j / 200 for j in range(1, 8000)]
                vs = [g(x) for x in xs]
                if any(abs(v) < 1e-9 for v in vs) or any((vs[j] > 0) != (vs[j + 1] > 0) for j in range(len(vs) - 1)):
                    hit = True
            assert hit == (cnt(c) > 0) or cnt(c) == 1, (c, hit)
    tx, ty = p + w, q + K // w
    assert F(K, tx - p) + q == ty and -n * tx + hi_ == ty
    prompt = ("함수 y = [[%d/%s]]%s의 그래프와 직선 y = %s에 대하여 다음 물음에 답하시오. (단, c는 상수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) 그래프와 직선이 만나지 않도록 하는 c의 값의 범위를 구하시오.\n"
              "(2) 그래프와 직선이 한 점에서 만나도록 하는 c의 값 중 큰 값과 그때의 접점의 좌표를 구하시오.") % (K, xp(p), plus(q), pf([(-n, "x"), (1, "c")]))
    cm = ("c − %d" % c0) if c0 > 0 else ("c + %d" % -c0) if c0 < 0 else "c"
    eq = ("%st^2 − (%s)t + %d = 0" % ("" if n == 1 else n, cm, K)) if c0 != 0 else "%st^2 − ct + %d = 0" % ("" if n == 1 else n, K)
    model = ("%s = t (t ≠ 0)로 놓고 [[%d/t]]%s = %s를 정리하면 %s. "
             "(1) 만나지 않으려면 판별식 < 0: %s^2 − %d < 0, %s < c < %s. "
             "(2) 판별식 = 0에서 c = %s 또는 %s, 큰 값 c = %s. 이때 t = %d, 접점 (%s, %s).") % (
        xp(p), K, plus(q), pf([(-n, "t"), (1, "c"), (-n * p, "")]), eq, "(%s)" % cm if c0 != 0 else "c", 4 * n * K, num(lo_), num(hi_), num(lo_), num(hi_), num(hi_), w, num(tx), num(ty))
    return dict(type="essay", prompt=prompt, answer="(1) %s < c < %s (2) c = %s, 접점 (%s, %s)" % (num(lo_), num(hi_), num(hi_), num(tx), num(ty)), h=70, model=model,
                keyPoints=["이차방정식으로 정리", "판별식 < 0", "(1) %s < c < %s" % (num(lo_), num(hi_)), "(2) c = %s, (%s, %s)" % (num(hi_), num(tx), num(ty))],
                rubric=[{"text": "두 식을 같게 놓고 이차방정식 %s로 정리" % eq, "points": 3},
                        {"text": "만나지 않을 조건을 판별식 < 0으로 세움", "points": 3},
                        {"text": "(1) %s < c < %s" % (num(lo_), num(hi_)), "points": 3},
                        {"text": "(2) 판별식 = 0에서 큰 값 c = %s" % num(hi_), "points": 2},
                        {"text": "(2) 접점 (%s, %s)" % (num(tx), num(ty)), "points": 3}],
                topic="유리함수의 그래프와 직선의 위치 관계", level="최상")



# ------------------------------------------------------------------ 새 문항 (3차)
def n_pfrac(r):
    """부분분수로 나누기(항등식): (cx + d)/((x − p)(x − q)) = a/(x − p) + b/(x − q)"""
    while True:
        p, q = r.sample([x for x in range(-4, 5) if x != 0], 2)
        A = r.choice([x for x in range(-5, 6) if x != 0]); B = r.choice([x for x in range(-5, 6) if x != 0])
        c, d = A + B, -A * q - B * p
        kind = r.choice(["ab", "a − b", "a + 2b"])
        val = lambda a, b: {"ab": a * b, "a − b": a - b, "a + 2b": a + 2 * b}[kind]
        if A != B and val(A, B) != val(B, A):
            break
    for x in (F(7), F(11, 3), F(-9, 2), F(13, 5)):
        assert F(c * x + d) / ((x - p) * (x - q)) == F(A) / (x - p) + F(B) / (x - q)
    # 독립 검산: 계수 비교 연립방정식 a + b = c, −qa − pb = d 의 해가 하나뿐인지 전수 조사
    sols = [(a, b) for a in range(-12, 13) for b in range(-12, 13) if a + b == c and -q * a - p * b == d]
    assert sols == [(A, B)]
    ans = val(A, B)
    ch, an = mc(r, ans, [val(B, A), val(-A, B), val(A, -B), val(A + 1, B), ans + 1, ans - 1, ans + 2])
    den = "(%s)(%s)" % (xp(p), xp(q))
    return dict(type="mc", prompt="등식 [[%s/%s]] = [[a/%s]] + [[b/%s]]가 x에 대한 항등식일 때, %s의 값은? (단, a, b는 상수이다.)" % (pf([(c, "x"), (d, "")]), den, xp(p), xp(q), kind),
                choices=ch, answer=an,
                why="우변을 통분하면 분자는 a(%s) + b(%s)이다. 좌변의 분자와 x의 계수, 상수항을 각각 비교하면 a + b = %s, %s = %s이므로 a = %s, b = %s." % (
                    xp(q), xp(p), num(c), pf([(-q, "a"), (-p, "b")]), num(d), num(A), num(B)),
                topic="유리식의 계산(통분과 항등식)", level="하")


def n_sym(r):
    """그래프가 두 직선 y = x + m, y = −x + n 에 대하여 대칭 — 두 직선은 점근선의 교점 (−c, a)를 지난다"""
    while True:
        a = r.choice([x for x in range(-4, 5) if x != 0]); c = r.choice([x for x in range(-4, 5) if x != 0]); b = r.randint(-6, 6)
        K = b - a * c
        m, n = a + c, a - c
        kind = r.choice(["mn", "m − n", "m + 2n"])
        val = lambda m_, n_: {"mn": m_ * n_, "m − n": m_ - n_, "m + 2n": m_ + 2 * n_}[kind]
        if K != 0 and b != 0 and m != 0 and n != 0 and val(m, n) != val(n, m):
            break
    f = lambda x: F(a * x + b) / (x + c)
    for x in (F(5), F(-7, 2), F(9, 4), F(-11)):
        y = f(x)
        x1, y1 = y - m, x + m          # 직선 y = x + m 에 대한 대칭점
        x2, y2 = n - y, n - x          # 직선 y = −x + n 에 대한 대칭점
        assert f(x1) == y1 and f(x2) == y2
    # 다른 m, n 으로는 대칭이 되지 않음을 확인
    for mm in range(-9, 10):
        ok1 = all(f(f(x) - mm) == x + mm for x in (F(5), F(-7, 2)) if f(x) - mm != -c)
        assert ok1 == (mm == m)
    ans = val(m, n)
    ch, an = mc(r, ans, [val(n, m), val(a - c, a + c), val(c - a, a + c), val(-a - c, a - c), val(a, -c), ans + 1, ans - 1])
    return dict(type="mc", prompt="유리함수 y = %s의 그래프가 두 직선 y = x + m, y = −x + n에 대하여 각각 대칭일 때, %s의 값은? (단, m, n은 상수이다.)" % (rat(a, b, c), kind),
                choices=ch, answer=an,
                why="y = %s%s의 그래프는 두 점근선의 교점 (%s, %s)를 지나고 기울기가 1, −1인 두 직선에 대하여 대칭이다. %s = %s + m에서 m = %s, %s = %s + n에서 n = %s." % (
                    kfr(K, pf([(1, "x"), (c, "")])), plus(a), num(-c), num(a), num(a), num(-c), num(m), num(a), num(c), num(n)),
                topic="유리함수의 그래프의 대칭", level="중")


def n_overlap(r):
    """평행이동하여 y = K/x 와 겹쳐지는 함수 고르기 — y = (ax + b)/(x + c) 에서 b − ac = K 인 것"""
    K = r.choice([x for x in range(-6, 7) if x not in (0, 1, -1)])

    def make(Kv):
        for _ in range(500):
            a = r.choice([x for x in range(-3, 4) if x != 0]); c = r.choice([x for x in range(-4, 5) if x != 0])
            b = Kv + a * c
            if b != 0:
                return (a, b, c)
        raise AssertionError
    wrongK = [-K]
    for cand in r.sample([x for x in range(-8, 9) if x not in (0, K, -K)], 3):
        wrongK.append(cand)
    good = make(K)
    bad = []
    # 흔한 실수: 분자의 상수항 b 가 K 인 것(b = K 이지만 b − ac ≠ K), ac − b = K 인 것
    while True:
        a = r.choice([x for x in range(-3, 4) if x != 0]); c = r.choice([x for x in range(-4, 5) if x != 0])
        if K - a * c not in (0, K):
            bad.append((a, K, c))
            break
    for Kv in wrongK:
        bad.append(make(Kv))
    fn = [good] + bad[:4]
    assert len(set(fn)) == 5
    for (a, b, c) in fn:
        Kv = b - a * c
        for x in (F(9), F(-13, 3)):
            assert F(a * x + b) / (x + c) - a == F(Kv) / (x + c)
    assert [f[1] - f[0] * f[2] == K for f in fn] == [True, False, False, False, False]
    ch, an = mc_pos(r, "y = " + rat(*good), ["y = " + rat(*f) for f in bad[:4]])
    a, b, c = good
    return dict(type="mc", prompt="다음 함수 중 그 그래프를 평행이동하여 함수 y = %s의 그래프와 겹쳐지게 할 수 있는 것은?" % kfr(K, "x"),
                choices=ch, answer=an,
                why="y = [[ax + b/x + c]] = [[b − ac/x + c]] + a이므로 b − ac = %s인 함수를 찾는다. y = %s = %s%s." % (num(K), rat(a, b, c), kfr(K, pf([(1, "x"), (c, "")])), plus(a)),
                topic="유리함수의 그래프의 평행이동", level="중")


def n_slope(r):
    """제한된 범위의 유리함수 그래프와 정점을 지나는 직선 y = kx + c0 이 만나도록 하는 k 의 최댓값·최솟값"""
    while True:
        p = r.choice([-2, -1, 0, 1, 2]); a = r.choice([-2, -1, 1, 2, 3])
        K = r.choice([2, 3, 4, 6, 8, -2, -3, -4, -6])
        divs = [d for d in range(1, 9) if K % d == 0]
        d1, d2 = sorted(r.sample(divs, 2))
        x1, x2 = p + d1, p + d2
        c0 = r.choice([x for x in range(-3, 4) if x != 0])
        b = K - a * p
        if x1 <= 0 or b == 0:
            continue
        f = lambda x: a + F(K) / (x - p)
        s = lambda x: (f(x) - c0) / x
        grid = [F(x1) + F(i, 240) * (x2 - x1) for i in range(241)]
        vals = [s(x) for x in grid]
        inc = all(vals[i] < vals[i + 1] for i in range(240)); dec = all(vals[i] > vals[i + 1] for i in range(240))
        if not (inc or dec):
            continue
        lo_, hi_ = min(s(x1), s(x2)), max(s(x1), s(x2))
        if lo_ == hi_ or f(x1) == c0 or f(x2) == c0:
            continue
        kind = r.choice(["합", "곱"])
        ans = lo_ + hi_ if kind == "합" else lo_ * hi_
        if ans.denominator > 12:
            continue
        break
    # 독립 검산: k 를 촘촘히 바꿔 가며 kx + c0 = a + K/(x − p) ⇔ kx^2 + (c0 − a − kp)x − (c0 − a)p − K = 0 이 x1 ≤ x ≤ x2 에서 근을 갖는지 직접 확인
    for i in range(-400, 401):
        k = F(i, 48)
        got = has_root(k, c0 - a - k * p, -(c0 - a) * p - K, x1, x2)
        assert got == (lo_ <= k <= hi_), (k, lo_, hi_)
    for k in (lo_, hi_, (lo_ + hi_) / 2, lo_ - F(1, 97), hi_ + F(1, 97)):
        assert has_root(k, c0 - a - k * p, -(c0 - a) * p - K, x1, x2) == (lo_ <= k <= hi_)
    wrong = [lo_, hi_, hi_ - lo_, (lo_ + hi_) / 2, -ans, ans + F(1, 2), ans - F(1, 2), ans + 1, ans - 1] if kind == "합" else [lo_ + hi_, lo_, hi_, -ans, ans + F(1, 2), ans - F(1, 2), ans + 1, ans - 1]
    ch, an = mc(r, ans, [w for w in wrong if w != ans], pad=False)
    A_, B_ = (x1, f(x1)), (x2, f(x2))
    return dict(type="mc", prompt="%s ≤ x ≤ %s에서 함수 y = %s의 그래프와 직선 y = %s가 만나도록 하는 실수 k의 최댓값과 최솟값의 %s은?" % (
                    num(x1), num(x2), "[[%s/%s]]" % (pf([(a, "x"), (b, "")]), xp(p)), pf([(1, "kx"), (c0, "")]), kind),
                choices=ch, answer=an,
                why="직선 y = %s는 k의 값에 관계없이 점 (0, %s)를 지난다. 그래프의 양 끝 점은 (%s, %s), (%s, %s)이고, 직선이 이 두 점을 지날 때 k = %s, %s. 직선이 그 사이에 있을 때 만나므로 최솟값 %s, 최댓값 %s, %s은 %s." % (
                    pf([(1, "kx"), (c0, "")]), num(c0), num(A_[0]), nfs(A_[1]), num(B_[0]), nfs(B_[1]), nfs(s(x1)), nfs(s(x2)), nfs(lo_), nfs(hi_), kind, nfs(ans)),
                topic="유리함수의 그래프와 직선 · 모의고사 변형", level="상")


def n_selfinv(r):
    """f = f^(−1) 인 유리함수: f(x) = (ax + b)/(x − p) 에서 a = p"""
    while True:
        p = r.choice([x for x in range(-4, 5) if x != 0])
        u = r.choice([x for x in range(-5, 6) if x != p]); v = r.choice([x for x in range(-6, 7) if x != p])
        K = (v - p) * (u - p)          # f(x) = p + K/(x − p)
        b = K - p * p
        ds = [d for d in range(-abs(K), abs(K) + 1) if d != 0 and K % d == 0 and p + d != u and abs(d) <= 6]
        if not ds or b == 0 or abs(K) > 30:
            continue
        w = p + r.choice(ds)
        break
    a = p
    f = lambda x: F(a * x + b) / (x - p)
    assert f(u) == v and all(f(f(F(t))) == t for t in range(-9, 10) if t != p)
    # a 가 p 가 아니면 f(f(x)) = x 가 성립하지 않음을 전수 확인
    for aa in range(-9, 10):
        bb = v * (u - p) - aa * u
        g = lambda x: F(aa * x + bb) / (x - p)
        ok = True
        for t in (F(7), F(-8), F(11, 2)):
            if t == p or g(t) == p:
                continue
            if g(g(t)) != t:
                ok = False
        if bb != -aa * p:
            assert ok == (aa == a), (aa, a)
    ans = f(w)
    assert ans.denominator == 1
    return dict(type="short", prompt="함수 f(x) = [[ax + b/%s]]의 역함수를 f^(−1)(x)라 하자. 정의역의 모든 x에 대하여 f^(−1)(x) = f(x)이고 f(%s) = %s일 때, f(%s)의 값을 구하시오. (단, a, b는 상수이다.)" % (xp(p), num(u), num(v), num(w)),
                answer=num(ans), accept=acc(ans),
                why="y = [[ax + b/%s]]의 역함수는 y = [[%s/x − a]]이므로 f^(−1) = f이려면 a = %s. f(%s) = %s에서 b = %s. f(x) = %s이므로 f(%s) = %s." % (
                    xp(p), pf([(p, "x"), (1, "b")]), num(p), num(u), num(v), num(b), "[[%s/%s]]" % (pf([(a, "x"), (b, "")]), xp(p)), num(w), num(ans)),
                topic="유리함수의 역함수", level="중상")


def n_quad(r):
    """표준형 변형 → 점근선·절편 → 지나지 않는 사분면"""
    while True:
        a = r.choice([x for x in range(-3, 4) if x != 0]); c = r.choice([x for x in range(-4, 5) if x != 0]); b = r.choice([x for x in range(-8, 9) if x != 0])
        K = b - a * c
        if K == 0:
            continue
        Q = quadrants(a, b, c)
        if len(Q) == 3:
            break
    Q2 = set()
    for i in range(-6000, 6001):
        x = F(i, 120)
        if x == -c or x == 0:
            continue
        y = (a * x + b) / (x + c)
        if y != 0:
            Q2.add(quad_of(x, y))
    assert Q == Q2
    miss = ({1, 2, 3, 4} - Q).pop()
    xi, yi = F(-b, a), F(b, c)
    assert (a * xi + b) == 0 and F(a * 0 + b) / (0 + c) == yi
    fn = rat(a, b, c)
    std = "%s%s" % (kfr(K, pf([(1, "x"), (c, "")])), plus(a))
    prompt = ("함수 y = %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 이 함수의 그래프의 점근선의 방정식을 구하시오.\n(2) 그래프의 x절편과 y절편을 구하고, 그래프가 지나지 않는 사분면을 구하시오.") % fn
    model = ("(1) y = %s = [[%s/%s]] = %s이므로 점근선의 방정식은 x = %s, y = %s. "
             "(2) y = 0에서 x절편은 %s, x = 0에서 y절편은 %s. 점근선과 두 절편을 이용하여 그래프를 그리면 제%s사분면을 지나고 제%d사분면은 지나지 않는다.") % (
        fn, "%s(%s) %s" % ("" if a == 1 else M if a == -1 else num(a), pf([(1, "x"), (c, "")]), ("+ %d" % K) if K > 0 else "%s %d" % (M, -K)), pf([(1, "x"), (c, "")]), std,
        num(-c), num(a), nfs(xi), nfs(yi), ", ".join(str(x) for x in sorted(Q)), miss)
    return dict(type="essay", prompt=prompt, answer="(1) x = %s, y = %s (2) x절편 %s, y절편 %s, 제%d사분면" % (num(-c), num(a), num(xi), num(yi), miss), h=62, model=model,
                keyPoints=["y = %s" % std, "점근선 x = %s, y = %s" % (num(-c), num(a)), "x절편 %s, y절편 %s" % (num(xi), num(yi)), "제%d사분면을 지나지 않음" % miss],
                rubric=[{"text": "y = %s 꼴로 변형" % std, "points": 2},
                        {"text": "(1) 점근선의 방정식 x = %s, y = %s" % (num(-c), num(a)), "points": 3},
                        {"text": "(2) x절편 %s, y절편 %s" % (num(xi), num(yi)), "points": 2},
                        {"text": "(2) 그래프의 개형을 근거로 제%d사분면을 지나지 않음을 구함" % miss, "points": 3}],
                topic="유리함수의 그래프와 사분면", level="상")


GEN = [q1, n_pfrac, q2, q4, n_sym, q5, n_overlap, q7, q9, q10, n_slope, q12, n_selfinv, s14, n_quad, s16]
if __name__ == "__main__":
    run(META, [J(g) for g in GEN])
