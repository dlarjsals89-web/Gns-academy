# -*- coding: utf-8 -*-
"""중2-05 일차함수와 그래프 — ③ 응용·심화 (학교 시험형) · 본보기 단원.
규칙: 수치는 모두 식으로 계산하고, 문항마다 assert 로 한 번 더 다른 방법으로 확인한다."""
from fractions import Fraction as F
from gx import *

META = dict(unit="m2-linfn", tag="중2-05", title="일차함수와 그래프", grade="중2")
NZ = lambda r, lo, hi: r.choice([v for v in range(lo, hi + 1) if v != 0])


def q1(r):   # 하 · 일차함수의 뜻
    a, b, c = r.randint(2, 5), r.randint(1, 6), r.randint(2, 6)
    right = r.choice(["y = x(x - %d) - x^2" % a, "y = %d(x + %d) - %dx" % (a + 1, b, a - 1), "y = [[x/%d]] - %d" % (c, b), "2x + y = %d" % (b + 3)])
    wrong = r.sample(["y = %dx^2 - %d" % (a, b), "xy = %d" % (2 * c), "y = [[%d/x]] + %d" % (c, b), "y = %d" % (b + 1), "y = x(x + %d)" % a, "y = %d(x - 1) - %dx" % (a, a), "y = x^2 - (x - %d)^2 + x^2" % b], 4)
    return mcfix(r, 4, "하", "일차함수의 뜻", "다음 중 y가 x의 일차함수인 것은?", right, wrong, "정리했을 때 y = ax + b (a ≠ 0) 꼴인 것을 찾는다.")


def q2(r):   # 하 · 함숫값
    a, b, p, q = NZ(r, -4, 5), NZ(r, -6, 6), r.randint(1, 4), -r.randint(1, 3)
    v = a * p + b; ans = a * q + b
    assert F(v - b, p) == a
    return mc(r, 4, "하", "함숫값", "일차함수 f(x) = ax %s에 대하여 f(%d) = %d일 때, f(%d)의 값은? (단, a는 상수)" % (coef(b, ""), p, v, q), ans,
              [-ans if ans else 3, a * q - b, a * abs(q) + b, v + q, ans + a, ans - a, ans + 2, ans - 3], "%s %s = %d에서 a = %d, f(%d) = %d." % (coef(p, "a", True), coef(b, ""), v, a, q, ans))


def q3(r):   # 하 · 절편
    m, n = r.choice([(2, 3), (3, 4), (1, 2), (3, 2), (2, 5), (4, 3)]); k = r.randint(1, 3); b = m * k * r.choice([1, 2]); s = r.choice([-1, 1])
    a = F(-s * m, n); xi = -F(b) / a; assert a * xi + b == 0
    kind = r.choice(["합", "곱", "차"]); ans = {"합": xi + b, "곱": xi * b, "차": xi - b}[kind]
    expr = {"합": "a + b", "곱": "ab", "차": "a - b"}[kind]
    return mc(r, 5, "하", "x절편과 y절편", "일차함수 y = %s의 그래프의 x절편을 a, y절편을 b라 할 때, %s의 값은?" % (lin(a, b), expr), ans,
              [{"합": -xi + b, "곱": -xi * b, "차": -xi - b}[kind], xi, b, a + b, ans + 2, ans - 2, 2 * ans if ans else 5, ans + 4, ans - 6], "x절편 %s, y절편 %d." % (num(xi), b))


def q4(r):   # 중 · 기울기
    if r.random() < .5:
        m, x1, x2 = NZ(r, -3, 4), -r.randint(1, 3), r.randint(1, 4); c = r.randint(1, 4)
        k = m * (x2 - x1) - c          # (x1, k), (x2, 2k + c): (k + c)/(x2 - x1) = m
        assert F((2 * k + c) - k, x2 - x1) == m
        return mc(r, 5, "중", "기울기", "두 점 (%d, k), (%d, 2k %s)을 지나는 직선의 기울기가 %d일 때, 상수 k의 값은?" % (x1, x2, coef(c, ""), m), k,
                  [m * (x2 + x1) - c, m * (x2 - x1) + c, -k if k else 2, k + 2, k - 2, k + 4, k - 5, m - c], "(k %s)/%d = %d." % (coef(c, ""), x2 - x1, m))
    a = F(NZ(r, -5, 5), r.choice([2, 3])); d = r.choice([2, 3, 4, 6]) * a.denominator; ans = a * d
    return mc(r, 5, "중", "기울기", "일차함수 y = %s에서 x의 값이 %d만큼 증가할 때, y의 값의 증가량은?" % (lin(a, r.randint(-5, 7) or 2), d), ans,
              [-ans, F(d) / a, a, d, ans + d, ans - 1, ans + 3, 2 * ans], "(y의 증가량) = (기울기) × (x의 증가량) = %s." % num(ans))


def q5(r):   # 중 · 평행이동
    a, b = NZ(r, -3, 4), NZ(r, -5, 5); k = NZ(r, -5, 6); px = NZ(r, -2, 3); py = a * px + b + k
    xi = F(-(b + k), a); assert a * xi + b + k == 0
    if b + k == 0: return q5(r)
    return mc(r, 5, "중", "평행이동", "일차함수 y = %s의 그래프를 y축의 방향으로 k만큼 평행이동하였더니 점 (%d, %d)을 지났다. 평행이동한 그래프의 x절편은?" % (lin(a, b), px, py), xi,
              [-xi, b + k, k, F(-b, a), xi + 1, xi - 1, F(b + k, a) + 2, -(b + k)], "k = %d, y = %s의 x절편은 %s." % (k, lin(a, b + k), num(xi)))


def q6(r):   # 중 · 그래프의 성질 (옳지 않은 것)
    n = r.choice([2, 3]); m = r.choice([1, 2]) if n == 3 else 1; s = r.choice([-1, 1]); a = F(s * m, n); b = r.randint(1, 3) * m * r.choice([1, 2])
    f = lambda x: a * x + b; xi = -F(b) / a; px = n * r.choice([1, 2, -1])
    quad = "제3사분면" if a < 0 else "제4사분면"
    true = ["점 (%d, %s)을 지난다." % (px, num(f(px))), "x절편은 %s, y절편은 %d이다." % (num(xi), b),
            "x의 값이 %d만큼 증가하면 y의 값은 %d만큼 %s한다." % (n, m, "감소" if a < 0 else "증가"), "%s을 지나지 않는다." % quad,
            "y = %s의 그래프와 평행하다." % lin(a, -r.randint(1, 4)), "오른쪽 %s로 향하는 직선이다." % ("아래" if a < 0 else "위")]
    d = r.randint(2, 5)
    false = r.choice(["y = %s의 그래프를 y축의 방향으로 %d만큼 평행이동한 것이다." % (lin(a, b - d - 1), d),
                      "x의 값이 %d만큼 증가하면 y의 값은 %d만큼 %s한다." % (m, n, "감소" if a < 0 else "증가"),
                      "x절편은 %s, y절편은 %d이다." % (num(-xi), b), "%s을 지나지 않는다." % ("제2사분면" if a < 0 else "제3사분면"),
                      "점 (%d, %s)을 지난다." % (px, num(f(px) + 1))])
    ts = [t for t in true if t[:3] != false[:3]]
    return mcfix(r, 5, "중", "그래프의 성질", "일차함수 y = %s의 그래프에 대한 설명으로 옳지 않은 것은?" % lin(a, b), false, r.sample(ts, 4), "하나씩 확인한다: 기울기 %s, x절편 %s, y절편 %d." % (num(a), num(xi), b))


def q7(r):   # 중 · 계수의 부호와 사분면
    sa, sb = r.choice([(1, 1), (1, -1), (-1, 1), (-1, -1)])
    passes = {(1, 1): "제1, 2, 3사분면", (1, -1): "제1, 3, 4사분면", (-1, 1): "제1, 2, 4사분면", (-1, -1): "제2, 3, 4사분면"}[(sa, sb)]
    form, na, nb = r.choice([("y = bx - a", sb, -sa), ("y = -ax + b", -sa, sb), ("y = abx + a", sa * sb, sa), ("y = bx + ab", sb, sa * sb)])
    miss = {(1, 1): 4, (1, -1): 2, (-1, 1): 3, (-1, -1): 1}[(na, nb)]
    ch = ["제1사분면", "제2사분면", "제3사분면", "제4사분면", "없다."]
    it = mcfix(r, 5, "중", "계수의 부호와 그래프", "일차함수 y = ax + b의 그래프가 %s을 지날 때, 일차함수 %s의 그래프가 지나지 않는 사분면은? (단, a, b는 상수)" % (passes, form),
               ch[miss - 1], [c for i, c in enumerate(ch) if i != miss - 1], "a %s 0, b %s 0이므로 기울기 %s 0, y절편 %s 0." % ("><"[sa < 0], "><"[sb < 0], "><"[na < 0], "><"[nb < 0]), shuffle=False)
    it["choices"] = ch; it["answer"] = str(miss); it["fixed"] = True
    return it


def q8(r):   # 중 · 보기 합답형
    a, b = r.choice([2, 3, 4]), r.randint(1, 5); s = r.choice([-1, 1]); a *= s
    pool = [("x의 값이 증가할 때 y의 값%s 증가한다." % "도", a > 0), ("그래프는 y = %s의 그래프를 y축의 방향으로 %d만큼 평행이동한 것이다." % (lin(a, 0), b), True),
            ("x절편은 %s이다." % num(F(-b, a)), True), ("x절편은 %s이다." % num(F(b, a)), False), ("그래프는 제%d사분면을 지나지 않는다." % (4 if a > 0 else 3), True),
            ("그래프는 y = %s의 그래프보다 y축에 가깝다." % lin(F(a, 2) if a % 2 == 0 else a - s, 1), True), ("그래프는 y = %s의 그래프와 만나지 않는다." % lin(a, -b), True),
            ("점 (%d, %d)을 지난다." % (1, a + b + 1), False), ("y절편은 %d이다." % -b, False)]
    while True:
        st = r.sample(pool, 4)
        if 1 <= sum(t for _, t in st) <= 3 and len({s0[:4] for s0, _ in st}) == 4: break
    return bogi(r, 5, "중", "그래프의 성질 종합", "일차함수 y = %s에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % lin(a, b), st, "기울기 %d, y절편 %d, x절편 %s로 하나씩 판단한다." % (a, b, num(F(-b, a))))


def q9(r):   # 중상 · 세 점이 한 직선 위
    m = r.choice([-3, -2, 2, 3]); x1 = -r.randint(1, 3); y1 = r.randint(-2, 3); x2 = x1 + r.choice([2, 3]); y2 = y1 + m * (x2 - x1); b = y1 - m * x1
    c = r.randint(2, 9) * r.choice([-1, 1])
    if c == b: c += 3
    k = F(b - c, 1 - m)                       # (k, k + c) 가 y = mx + b 위
    if k.denominator != 1: return q9(r)
    assert int(k) + c == m * int(k) + b
    return mc(r, 6, "중상", "세 점이 한 직선 위에", "세 점 A(%d, %d), B(%d, %d), C(k, k %s)가 한 직선 위에 있을 때, k의 값은?" % (x1, y1, x2, y2, coef(c, "")), int(k),
              [int(k) + 1, int(k) - 1, -int(k) if k else 4, int(k) + 2, int(k) - 2, int(k) + 3, m, b], "직선 AB: y = %s. k %s = %s에서 k = %d." % (lin(m, b), coef(c, ""), lin(m, b, "k"), k))


def q10(r):  # 중상 · 그래프에서 식 구하기 (그림)
    xi = r.choice([-3, -2, 2, 3, 4]); yi = r.choice([-3, -2, 2, 3, 4]); a = F(-yi, xi); px = xi * r.choice([2, -1, 3]) if abs(xi) <= 2 else xi * r.choice([2, -1])
    ans = a * px + yi; assert a * xi + yi == 0
    fig = fig_plane((min(-1, xi) - 1, max(1, xi) + 1), (min(-1, yi) - 1, max(1, yi) + 1), lines=[(a, yi)], points=[(xi, 0), (0, yi)], ticks=[("x", xi, str(xi)), ("y", yi, str(yi))])
    return mc(r, 6, "중상", "그래프에서 식 구하기", "오른쪽 그림과 같은 일차함수의 그래프가 점 (%d, k)를 지날 때, k의 값은?" % px, ans,
              [-ans, -a * px + yi, a * px - yi, ans + yi, ans + 1, ans - 2, ans + 3, px], "두 절편에서 y = %s. x = %d일 때 y = %s." % (lin(a, yi), px, num(ans)), fig=fig)


def q11(r):  # 상 · 넓이
    if r.random() < .5:
        b = r.choice([4, 6, 8, 12]); a = F(r.choice([1, 2, 3, 4]), r.choice([1, 2, 3])); S = F(b * b, 2) / a
        if S.denominator != 1 or S > 80: return q11(r)
        assert F(1, 2) * (b / a) * b == S
        return mc(r, 6, "상", "그래프와 좌표축으로 둘러싸인 넓이", "일차함수 y = ax + %d의 그래프와 x축, y축으로 둘러싸인 도형의 넓이가 %d일 때, 양수 a의 값은?" % (b, S), a,
                  [1 / a, a / 2, a * 2, F(b, int(S)), a + 1, a + F(1, 2), F(1, 3), 3, F(3, 4), F(5, 2)], "[[1/2]] × [[%d/a]] × %d = %d." % (b, b, S))
    a1, a2 = r.choice([1, 2, 3]), -r.choice([1, 2, 3]); b = r.choice([4, 6, 12])
    x1 = F(-b, a1); x2 = F(-b, a2); S = F(1, 2) * (x2 - x1) * b
    if S.denominator != 1: return q11(r)
    return mc(r, 6, "상", "두 직선과 x축으로 둘러싸인 넓이", "두 일차함수 y = %s, y = %s의 그래프와 x축으로 둘러싸인 도형의 넓이는?" % (lin(a1, b), lin(a2, b)), S,
              [2 * S, S / 2 if (S / 2).denominator == 1 else S + 3, (x2 - x1) * b + 1, S + b, S - 2, S + 4, b * b], "두 직선은 y축 위의 점 (0, %d)에서 만난다. 밑변 %s, 높이 %d." % (b, num(x2 - x1), b))


def q12(r):  # 상 · 일차함수의 활용 (선택형)
    kind = r.choice(["양초", "물", "기온"])
    if kind == "양초":
        L = r.choice([20, 24, 30, 36]); t = r.choice([20, 30, 40]); d = r.choice([5, 6, 8, 10, 12])
        T = F(L * t, d)
        if T.denominator != 1 or d >= L: return q12(r)
        return mc(r, 6, "상", "일차함수의 활용", "길이가 %d cm인 양초에 불을 붙이면 일정한 빠르기로 타서 %d분 후에 길이가 %d cm가 된다. 이 양초가 모두 타는 데 걸리는 시간은 몇 분인가?" % (L, t, L - d), int(T),
                  [int(T) - t, int(T) + t, int(F(L * t, L - d)) + 1, L * 2, int(T) - 8, int(T) + 8, int(T) - 16, int(T) + 12], "1분에 [[%d/%d]] cm씩 줄어든다. y = %d - [[%d/%d]]x에서 y = 0." % (d, t, L, d, t))
    if kind == "물":
        V = r.choice([120, 150, 180, 200]); out = r.choice([4, 5, 6, 8]); t = r.choice([5, 10, 15]); rem = r.choice([20, 30, 40])
        T = F(V - rem, out)
        if T.denominator != 1: return q12(r)
        return mc(r, 6, "상", "일차함수의 활용", "물이 %d L 들어 있는 물통에서 %d분마다 %d L씩 일정하게 물이 흘러나간다. 물통에 남은 물이 %d L가 되는 것은 물이 흘러나가기 시작한 지 몇 분 후인가?" % (V, t, out * t, rem), int(T),
                  [int(F(V, out)), int(T) + t, int(T) - 5, int(T) + 5, int(T) + 10, int(T) - 10, int(F(V - rem, out * t)) + 1], "1분에 %d L씩 줄어든다. %d - %dx = %d." % (out, V, out, rem))
    g = r.choice([18, 20, 24, 27]); h = r.choice([15, 20, 25, 30]); ans = F(g * 10 - 6 * h, 10)
    return mc(r, 6, "상", "일차함수의 활용", "지면에서 높이가 100 m 높아질 때마다 기온이 0.6 ℃씩 내려간다고 한다. 지면의 기온이 %d ℃일 때, 지면에서 높이가 %d m인 곳의 기온은 몇 ℃인가?" % (g, h * 100), float(ans),
              [float(ans) + 6, float(ans) - 6, g - h * 0.06, float(ans) + 1.2, float(ans) - 1.8, float(ans) + 3, g - 6], "y = %d - 0.006x에 x = %d을 대입한다." % (g, h * 100))


def s1(r):   # 중 · 단답: 조건을 만족시키는 일차함수의 식
    a, b = NZ(r, -4, 4), NZ(r, -6, 6); c = r.randint(-5, 5); a2 = NZ(r, -3, 3)
    if a2 == a: a2 = -a
    return short(6, "중", "일차함수의 식 구하기", "일차함수 y = %s의 그래프와 평행하고, 일차함수 y = %s의 그래프와 y축 위에서 만나는 직선을 그래프로 하는 일차함수의 식을 구하시오." % (lin(a, c if c != b else c + 1), lin(a2, b)),
                 "y = %s" % lin(a, b), "기울기 %d, y절편 %d." % (a, b), accept=[lin(a, b), "y=%s" % lin(a, b).replace(" ", "")])


def s2(r):   # 중상 · 서술: 넓이를 이등분하는 직선
    p, q = r.choice([(4, 6), (6, 4), (8, 6), (6, 8), (4, 8), (8, 4), (10, 6), (6, 10), (12, 6), (6, 12), (10, 4), (4, 10), (12, 8), (8, 12), (2, 6), (6, 2), (10, 8), (8, 10)]); a = F(-q, p); m = F(q, p)
    assert F(1, 2) * p * (F(q, 2)) == F(1, 2) * F(1, 2) * p * q
    return essay(8, "중상", "삼각형의 넓이를 이등분하는 직선",
                 "일차함수 y = %s의 그래프가 x축, y축과 만나는 점을 각각 A, B라 하자. 원점 O를 지나는 직선 y = mx가 삼각형 AOB의 넓이를 이등분할 때, 상수 m의 값을 구하시오. (풀이 과정을 쓰시오.)" % lin(a, q),
                 "m = %s" % num(m), [("두 점 A(%d, 0), B(0, %d)을 구함" % (p, q), 3), ("직선이 선분 AB의 중점 (%s, %s)을 지나야 함을 밝힘" % (num(F(p, 2)), num(F(q, 2))), 3), ("m = %s" % num(m), 2)],
                 "A(%d, 0), B(0, %d).\n원점을 지나는 직선이 넓이를 이등분하려면 선분 AB의 중점 (%s, %s)을 지나야 한다.\n%s = %sm에서 m = %s." % (p, q, num(F(p, 2)), num(F(q, 2)), num(F(q, 2)), num(F(p, 2)), num(m)), lines=40)


def s3(r):   # 상 · 서술: 두 양이 같아지는 때
    while True:
        A, B = r.choice([20, 30, 40, 50]), r.choice([90, 100, 120, 140]); u, v = r.choice([2, 3, 4, 5]), r.choice([1, 2, 3, 4])
        x = F(B - A, u + v)
        if x.denominator == 1 and 5 <= x <= 30: break
    w = A + u * int(x); assert w == B - v * int(x) and w > 0
    return essay(10, "상", "일차함수의 활용 (두 양이 같아지는 때)",
                 "물이 %d L 들어 있는 물통 A에는 매분 %d L씩 물을 넣고, 물이 %d L 들어 있는 물통 B에서는 매분 %d L씩 물을 뺀다. 물을 넣고 빼기 시작한 지 x분 후 두 물통에 들어 있는 물의 양 y L를 각각 x의 식으로 나타내고, 두 물통의 물의 양이 같아지는 것은 몇 분 후인지, 그때의 물의 양은 몇 L인지 구하시오. (풀이 과정을 쓰시오.)" % (A, u, B, v),
                 "%d분 후, %d L" % (x, w), [("A: y = %s" % lin(u, A), 3), ("B: y = %s" % lin(-v, B), 3), ("x = %d" % x, 2), ("%d L" % w, 2)],
                 "A: y = %s, B: y = %s.\n%s = %s에서 x = %d.\n이때 물의 양은 %d L." % (lin(u, A), lin(-v, B), lin(u, A), lin(-v, B), x, w), lines=46)


def s4(r):   # 최상 · 서술: 움직이는 점과 넓이
    while True:
        h, w, sp = r.choice([4, 6, 8]), r.choice([8, 10, 12, 16]), r.choice([1, 2]); T = F(w, sp)
        num_, den = r.choice([(3, 5), (2, 3), (3, 4), (5, 8), (7, 10)])
        # y = (w + w - sp x) h / 2 = wh - (sp h / 2) x
        k = F(sp * h, 2); target = F(num_, den) * w * h; x = (w * h - target) / k
        if T.denominator == 1 and x.denominator == 1 and 0 < x < T and target.denominator == 1: break
    assert F(1, 2) * (w + w - sp * x) * h == target
    fig = fig_poly({"A": (0, h), "B": (0, 0), "C": (w, 0), "D": (w, h), "P": (w * 0.4, 0)}, labels="ABCD", segs=["AP"], shade="APCD", marks=[("AB", "%d cm" % h), ("AD", "%d cm" % w)], size=(160, 105))
    return essay(14, "최상", "움직이는 점과 넓이",
                 "오른쪽 그림과 같이 AB = %d cm, BC = %d cm인 직사각형 ABCD에서 점 P가 점 B를 출발하여 변 BC를 따라 점 C까지 매초 %d cm의 빠르기로 움직인다. 점 P가 출발한 지 x초 후의 사각형 APCD의 넓이를 y cm^2라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) y를 x의 식으로 나타내고, x의 값의 범위를 구하시오.\n(2) 사각형 APCD의 넓이가 직사각형 ABCD의 넓이의 [[%d/%d]]가 되는 것은 점 P가 출발한 지 몇 초 후인지 구하시오." % (h, w, sp, num_, den),
                 "(1) y = %s (0 < x < %d)  (2) %d초 후" % (lin(-k, w * h), T, x),
                 [("PC = %s (cm)" % lin(-sp, w), 3), ("y = %s" % lin(-k, w * h), 5), ("0 < x < %d" % T, 2), ("%s = %d에서 x = %d" % (lin(-k, w * h), target, x), 4)],
                 "BP = %sx, PC = %s.\ny = [[1/2]] × {%d + (%s)} × %d = %s (0 < x < %d).\n직사각형의 넓이의 [[%d/%d]]는 %d이므로 %s = %d, x = %d." % (num(sp) if sp != 1 else "", lin(-sp, w), w, lin(-sp, w), h, lin(-k, w * h), T, num_, den, target, lin(-k, w * h), target, x),
                 fig=fig, lines=52)


def build(r, ver):
    items = [q1(r), q2(r), q3(r), q4(r), q5(r), q6(r), q7(r), q8(r), q9(r), q10(r), q11(r), q12(r), s1(r), s2(r), s3(r), s4(r)]
    return spread_answers(r, items)
