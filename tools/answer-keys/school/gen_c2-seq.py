#!/usr/bin/env python3
"""기하미적2-04 수열의 극한 — ③ 응용·심화 학교 시험형 20회 생성기 (출제팀 19).
표기: lim_{n→∞}, 급수 ∑_{n=1}^{∞}, 일반항 a_{n}. 모든 정답은 Fraction 으로 계산하고 큰 n 대입·부분합으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from decimal import Decimal, getcontext
from common import mc as _mc


def mc(r, ans, wrong, **kw):
    """common.mc 에 정답보다 작은 값·큰 값 예비 오답을 뒤에 덧붙인다 — 실제 실수 오답이 한쪽에만 있어 정답 번호가 몰리던 것을 막음 (2층 검수팀)"""
    if isinstance(ans, (int, F)) and not kw.get("keep_order"):
        a = F(ans)
        st = F(1) if a.denominator == 1 else F(1, a.denominator)
        pad = [2 * a, a / 2, -a, a - st, a + st, a - 2 * st, a + 2 * st, a - 1, a + 1, a - 3 * st, a + 3 * st, a + 4 * st]
        wrong = list(wrong) + [int(w) if isinstance(ans, int) and w.denominator == 1 else w for w in pad]
    return _mc(r, ans, wrong, **kw)

META = dict(unit="c2-seq", tag="기하미적2-04", title="수열의 극한", grade="기하·미적분2")
M = "−"
LIM = "lim_{n→∞} "
SUM = "∑_{n=1}^{∞} "


def poly(cs, v="n"):
    """[(계수, 차수), ...] → '3n^2 − 2n + 1'"""
    out = []
    for c, p in cs:
        c = F(c)
        if c == 0:
            continue
        a = abs(c)
        if p == 0:
            body = fs(a)
        else:
            body = ("" if a == 1 else fs(a)) + v + ("" if p == 1 else "^%d" % p)
        if not out:
            out.append((M if c < 0 else "") + body)
        else:
            out.append((" %s " % M if c < 0 else " + ") + body)
    return "".join(out) if out else "0"


def sgn(c, body):
    """c의 부호로 ' + body' / ' − body' (body 는 절댓값 쪽)"""
    return (" %s " % M if c < 0 else " + ") + body


def josa(x, a="을", b="를"):
    """숫자 x 뒤의 조사(을/를): 끝자리 0,1,3,6,7,8 → 받침 있음"""
    d = str(x)[-1]
    return a if d in "013678" else b


def cn(c, v):
    """계수 1 생략: cn(1,'n^2')='n^2', cn(3,'n')='3n'"""
    return ("" if c == 1 else str(c)) + v


def near(x, y, eps=1e-9):
    return abs(float(x) - float(y)) < eps


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        p, rr, t = r.randint(1, 4), r.randint(1, 4), r.randint(1, 5)
        q, s, u = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, -1, -3]), r.randint(1, 6)
        ans = F(p * rr, t)
        if ans not in (F(q * s, u), F(p + rr, t)):
            break
    n = 10 ** 9
    assert near(F((p * n + q) * (rr * n + s), t * n * n + u), ans, 1e-6)
    num = "(%s)(%s)" % (poly([(p, 1), (q, 0)]), poly([(rr, 1), (s, 0)]))
    ch, a = mc(r, ans, [F(q * s, u), F(p * rr, u), F(p + rr, t), F(p * rr), F(q * s, t), 0])
    return dict(type="mc", prompt="%s[[%s/%s]]의 값은?" % (LIM, num, poly([(t, 2), (u, 0)])), choices=ch, answer=a,
                why="분자·분모를 n^2으로 나누면 %d × %d ÷ %d = %s." % (p, rr, t, plain(ans)), topic="∞/∞ 꼴의 극한", level="하")


def q2(r):
    a, b = r.sample(range(0, 11), 2)
    if a < b:
        a, b = b, a
    ans = F(a - b, 2)
    getcontext().prec = 60
    n = Decimal(10) ** 12
    v = (n * n + a * n).sqrt() - (n * n + b * n).sqrt()
    assert abs(v - Decimal(ans.numerator) / Decimal(ans.denominator)) < Decimal("1e-9")
    t1 = "√{n^2 + %s}" % cn(a, "n")
    t2 = "n" if b == 0 else "√{n^2 + %s}" % cn(b, "n")
    ch, a2 = mc(r, ans, [F(a - b), F(a + b, 2), F(a - b, 4), 0, F(a - b, 2) + 1])
    return dict(type="mc", prompt="%s(%s %s %s)의 값은?" % (LIM, t1, M, t2), choices=ch, answer=a2,
                why="분모·분자에 켤레식을 곱하면 [[%s/%s + %s]] → %d ÷ 2 = %s." % (cn(a - b, "n"), t1, t2, a - b, plain(ans)),
                topic="∞−∞ 꼴의 극한", level="하")


def q3(r):
    p = r.choice([3, 4, 5, 6])
    q = r.choice([x for x in range(2, p)])
    c = r.choice([1, 2, 3])
    sgn_q = r.choice([1, -1])
    ans = F(c * p)
    n = 300
    qq = sgn_q * q
    val = F(c * p ** (n + 1) + qq ** n, p ** n + q ** (n + 1))
    assert abs(val - ans) < F(1, 10 ** 20)
    qs = "%d^n" % q if sgn_q > 0 else "(%s%d)^n" % (M, q)
    cs = "" if c == 1 else str(c) + "×"
    ch, a = mc(r, ans, [F(c), F(p), F(c * p, q), F(c * p * p), F(c * q), F(c, p)])
    return dict(type="mc", prompt="%s[[%s%d^(n+1) + %s/%d^n + %d^(n+1)]]의 값은?" % (LIM, cs, p, qs, p, q), choices=ch, answer=a,
                why="분자·분모를 %d^n으로 나누면 |%d/%d| < 1인 항은 0으로 간다. %s." % (p, q, p, plain(ans)), topic="등비수열의 극한", level="하")


def q4(r):
    c = r.choice([4, 5, 6, 7, 8])
    a, b = sorted(r.sample(range(2, c), 2))
    ans = F(a, c - a) + F(b, c - b)
    S = sum(F(a, c) ** k + F(b, c) ** k for k in range(1, 400))
    assert near(S, ans, 1e-12)
    ch, a2 = mc(r, ans, [F(c, c - a) + F(c, c - b), F(a + b, c), F(a, c - a) * F(b, c - b), F(a + b, c - a - b) if c > a + b else ans + 1,
                         F(c - a, a) + F(c - b, b)])
    return dict(type="mc", prompt="급수 %s[[%d^n + %d^n/%d^n]]의 합은?" % (SUM, a, b, c), choices=ch, answer=a2,
                why="두 등비급수로 나누면 [[%d/%d]]÷(1−[[%d/%d]]) + [[%d/%d]]÷(1−[[%d/%d]]) = %s." % (a, c, a, c, b, c, b, c, plain(ans)),
                topic="등비급수의 합", level="하")


def q5(r):
    a, b = r.randint(-3, 9), r.choice([3, 4, 5, 6, 7])
    while a % 2 == 0 and b % 2 == 0:  # (2x − 4)/6 처럼 약분되는 꼴은 다시 뽑는다
        a, b = r.randint(-3, 9), r.choice([3, 4, 5, 6, 7])
    xs = [x for x in range(-60, 61) if -1 < F(2 * x - a, b) <= 1]
    cnt = len(xs)
    alt = len([x for x in range(-60, 61) if -1 <= F(2 * x - a, b) <= 1])
    alt2 = len([x for x in range(-60, 61) if -1 < F(2 * x - a, b) < 1])
    ch, a2 = mc(r, cnt, [alt, alt2, cnt + 1, cnt - 1, cnt + 2, 2 * cnt])
    num = poly([(2, 1), (-a, 0)], "x")
    return dict(type="mc", prompt="수열 {([[%s/%d]])^n}이 수렴하도록 하는 정수 x의 개수는?" % (num, b), choices=ch, answer=a2,
                why="공비 r에 대해 −1 < r ≤ 1이어야 하므로 −%d < %s ≤ %d. 정수 x는 %s의 %d개." % (b, num, b, ", ".join(map(str, xs)), cnt),
                topic="등비수열의 수렴 조건", level="중")


def q6(r):
    while True:
        p, q, s, k = r.randint(1, 4), r.randint(-5, 6), r.choice([1, 2, 3, -1, -2]), r.randint(-3, 6)
        if k == p:
            continue
        L = F(q - k * s, k - p)
        if L + s == 0 or L == 0 or L == k:
            continue
        break
    Ln = L + F(1, 10 ** 12)
    assert near((p * Ln + q) / (Ln + s), k, 1e-6)
    ch, a = mc(r, L, [F(k), F(q + k * s, k - p), F(q - k * s, p - k), F(q, s), F(k * s - q, k + p) if k + p else L + 2])
    pa = ("" if p == 1 else str(p)) + "a_{n}"
    return dict(type="mc", prompt="수렴하는 수열 {a_{n}}이 %s[[%s/a_{n}%s]] = %d%s 만족시킬 때, %sa_{n}의 값은?"
                % (LIM, pa + sgn(q, str(abs(q))) if q else pa, sgn(s, str(abs(s))), k, josa(k), LIM),
                choices=ch, answer=a, why="lim a_{n} = α로 놓으면 [[%sα%s/α%s]] = %d에서 α = %s." % (cn(p, ""), sgn(q, str(abs(q))), sgn(s, str(abs(s))), k, plain(L)),
                topic="극한의 성질", level="중")


def q7(r):
    a, g, c = r.choice([0, 1, 2]), r.choice([1, 2, 3]), r.choice([1, 2, 3, 4, 6])
    ans = F(c, g) * sum(F(1, a + j) for j in range(1, g + 1))
    N = 40
    direct = sum(F(c, (n + a) * (n + a + g)) for n in range(1, N + 1))
    assert direct == F(c, g) * (sum(F(1, a + j) for j in range(1, g + 1)) - sum(F(1, N + a + j) for j in range(1, g + 1)))
    first = F(c, g) * F(1, a + 1)
    ch, a2 = mc(r, ans, [ans * g, first, F(c, g), ans / g if g > 1 else ans * 2, F(c, (a + 1) * (a + 1 + g))])
    d1 = "n" if a == 0 else "n + %d" % a
    den = "%s(n + %d)" % ("n" if a == 0 else "(%s)" % d1, a + g)
    return dict(type="mc", prompt="급수 %s[[%d/%s]]의 합은?" % (SUM, c, den), choices=ch, answer=a2,
                why="[[%d/%s]] = %s([[1/%s]] − [[1/n + %d]])로 나누어 소거하면 %s." % (c, den, "" if c == g else fs(F(c, g)), d1, a + g, plain(ans)),
                topic="급수의 합(부분분수)", level="중")


def q8(r):
    L, s = r.randint(2, 5), r.choice([1, 2, 3])
    p, t, u = L * s, r.randint(1, 5), r.randint(1, 4)
    V, c = r.randint(3, 9), r.choice([1, 2, 3, -1, -2])
    ans = F(L * L + c * L)
    wrong = [F(V * V + c * V), F(L * L), F(L), F(t * t, u * u) + c * F(t, u), F(L * L - c * L), 0]
    ch, a = mc(r, ans, wrong)
    frac = "[[%s/%s]]" % (poly([(p, 1), (t, 0)]), poly([(s, 1), (u, 0)]))
    return dict(type="mc", prompt="수열 {a_{n}}에 대하여 급수 %s(a_{n} %s %s)의 합이 %d일 때, %s(a_{n}^2 %s %sa_{n})의 값은?"
                % (SUM, M, frac, V, LIM, "+" if c > 0 else M, "" if abs(c) == 1 else abs(c)),
                choices=ch, answer=a, why="급수가 수렴하면 일반항 → 0이므로 lim a_{n} = lim %s = %d. %d^2%s × %d = %s." % (frac, L, L, sgn(c, str(abs(c))), L, plain(ans)),
                topic="급수와 일반항의 극한", level="중")


def q9(r):
    while True:
        a1 = r.randint(2, 9)
        rt = r.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(-1, 2), F(-1, 3), F(2, 5), F(-2, 3)])
        A, B = a1 / (1 - rt), F(a1 * a1) / (1 - rt * rt)
        if A.denominator <= 12 and B.denominator <= 30:
            break
    t = B / (A * A)
    rr = (1 - t) / (1 + t)
    assert rr == rt and A * (1 - rr) == a1
    ans = a1 * rt
    ch, a = mc(r, ans, [F(a1), rt, A * rt, B / A, -ans, F(a1) * rt * rt])
    return dict(type="mc", prompt="등비수열 {a_{n}}에 대하여 %sa_{n} = %s, %sa_{n}^2 = %s일 때, a_{2}의 값은?" % (SUM, fs(A), SUM, fs(B)),
                choices=ch, answer=a, why="첫째항 a, 공비 r: [[a/1 − r]] = %s, [[a^2/1 − r^2]] = %s. 나누면 [[a/1 + r]] = %s, r = %s, a = %d이므로 a_{2} = %s."
                % (plain(A), plain(B), plain(B / A), plain(rt), a1, plain(ans)), topic="등비급수의 활용", level="중상")


def sq_svg(k, steps=3):
    S, o = 120, 14
    pts = [(o, o + S), (o + S, o + S), (o + S, o), (o, o)]
    polys = []
    for st in range(steps + 1):
        polys.append(pts)
        nxt = []
        for i in range(4):
            x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % 4]
            nxt.append((x0 + (x1 - x0) / (k + 1), y0 + (y1 - y0) / (k + 1)))
        pts = nxt
    body = "".join('<polygon points="%s" fill="none" stroke="#000" stroke-width="1"/>' % " ".join("%.1f,%.1f" % p for p in pl)
                   for pl in polys)
    W = S + 2 * o
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, W, W, W, body)


def q10(r):
    k, s = r.choice([1, 2, 3]), r.choice([2, 3, 4, 5, 6])
    incl = r.random() < 0.3
    q = F(1 + k * k, (k + 1) ** 2)
    first = s * s * q
    ans = (F(s * s) if incl else first) / (1 - q)
    part = sum((F(s * s) if incl else first) * q ** j for j in range(300))
    assert near(part, ans, 1e-9)
    alt = first / (1 - q) if incl else F(s * s) / (1 - q)
    ch, a = mc(r, ans, [alt, first / q if q else ans + 1, F(s * s) * q / (1 + q), F(s * s), (F(s * s) if incl else first) / (1 + q), 2 * ans])
    ratio = "1 : %d" % k
    prompt = ("한 변의 길이가 %d인 정사각형의 각 변을 %s%s 내분하는 네 점을 이어 새 정사각형을 만들고, 새 정사각형에서 같은 방법을 한없이 되풀이한다(그림). "
              "%s 모든 정사각형의 넓이의 합은?") % (s, ratio, "으로" if k in (3, 6) else "로", "처음 정사각형을 포함한" if incl else "처음 정사각형을 제외하고 새로 만들어지는")
    return dict(type="mc", prompt=prompt, figure=sq_svg(k), choices=ch, answer=a,
                why="넓이의 비 = (1^2 + %d^2) ÷ (%d)^2 = %s. 첫째항 %s, 공비 %s인 등비급수: %s."
                % (k, k + 1, plain(q), plain(F(s * s) if incl else first), plain(q), plain(ans)), topic="등비급수와 도형", level="상")


def q11(r):
    p, a, b = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3, -1, -2, 4]), r.choice([0, 1, 2, -1, 3])
    u = r.choice([F(1, 2), F(-1, 2), F(1, 3), F(2, 3)])
    v = r.choice([2, 3, -2, -3])

    def f(x):
        x = F(x)
        if abs(x) < 1: return a * x + b
        if abs(x) > 1: return p * x
        return F(p * x + a * x + b, 2)
    for x in (u, v, 1):
        n = 150
        val = F(p * x ** (2 * n + 1) + a * x + b, x ** (2 * n) + 1)
        assert abs(val - f(x)) < F(1, 10 ** 15) or x == 1 and val == f(x)
    ans = f(u) + f(1) + f(v)
    wrong = [f(u) + p + f(v), f(u) + (a + b) + f(v), f(u) + f(v), a * u + b + f(1) + a * v + b, p * u + f(1) + p * v]
    ch, an = mc(r, ans, wrong)
    num = "%sx^(2n+1)%s%s" % ("" if p == 1 else (M if p == -1 else str(p).replace("-", M)), sgn(a, ("" if abs(a) == 1 else str(abs(a))) + "x"), sgn(b, str(abs(b))) if b else "")
    return dict(type="mc", prompt="함수 f(x) = %s[[%s/x^(2n) + 1]]에 대하여 f(%s) + f(1) + f(%d)의 값은?" % (LIM, num, fs(u), v),
                choices=ch, answer=an, why="|x| < 1이면 f(x) = %s, |x| > 1이면 f(x) = %s, f(1) = %s. 합 %s."
                % (poly([(a, 1), (b, 0)], "x"), poly([(p, 1)], "x"), plain(f(1)), plain(ans)), topic="x^n을 포함한 극한으로 정의된 함수", level="상")


def q12(r):
    while True:
        a, b, c = r.randint(1, 5), r.randint(1, 4), r.randint(-4, 4)
        if a * b - c != 0 and a + c != 0:
            break
    def S(n): return F(a * n + c, n + b)
    n = 10 ** 8
    an = S(n) - S(n - 1)
    assert an == F(a * b - c, (n + b) * (n + b - 1))
    ans = F(a * b - c)
    assert near(n * n * an, ans, 1e-4)
    ch, an2 = mc(r, ans, [F(a), F(a * b + c), F(a * b), F(c - a * b), F(a * b - c, 2), F(b)])
    return dict(type="mc", prompt="수열 {a_{n}}의 첫째항부터 제n항까지의 합 S_{n}이 S_{n} = [[%s/n + %d]]일 때, %sn^2a_{n}의 값은?" % (poly([(a, 1), (c, 0)]), b, LIM),
                choices=ch, answer=an2, why="n ≥ 2에서 a_{n} = S_{n} − S_{n−1} = [[%d/%s]]이므로 극한은 %d." % (a * b - c, ("n(n + 1)" if b == 1 else "(n + %d)(n + %d)" % (b, b - 1)), a * b - c),
                topic="부분합과 극한", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        rt = r.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(2, 5), F(3, 5), F(1, 5)])
        a = F(r.randint(2, 12))
        P, Q = a * (1 + rt), a / (1 - rt)
        if P.denominator == 1 and Q.denominator <= 4:
            break
    r2 = 1 - P / Q
    sols = [x for x in (F(k, d) for d in range(1, 40) for k in range(1, d)) if x * x == r2]
    assert sols and sols[0] == rt
    return dict(type="short", prompt="공비가 양수인 등비수열 {a_{n}}에 대하여 a_{1} + a_{2} = %s, %sa_{n} = %s일 때, a_{1}의 값을 구하시오." % (fs(P), SUM, fs(Q)),
                answer=plain(a), accept=[fs(a)], why="a(1 + r) = %s, [[a/1 − r]] = %s%s 나누면 1 − r^2 = %s, r = %s, a_{1} = %s."
                % (plain(P), plain(Q), josa(plain(Q)), plain(P / Q), plain(rt), plain(a)), topic="등비급수", level="중")


def s14(r):
    while True:
        p = r.randint(1, 4)
        lo, hi = r.randint(1, 5), r.randint(1, 5)
        c, d, e = r.randint(1, 4), r.choice([1, 2, 3, -1]), r.randint(1, 3)
        if p + e != 0 and c * p + d != 0:
            break
    ans = F(c * p + d, p + e)
    n = 10 ** 6
    xn = F(2 * p * n * n + n, 2 * n)  # 부등식 사이의 수열 하나로 확인
    assert F(p * n * n - lo, n) < xn < F(p * n * n + hi * n, n)
    assert near(F(c * xn + d * n, xn + e * n), ans, 1e-5)
    prompt = ("수열 {a_{n}}이 모든 자연수 n에 대하여 %s %s %d < na_{n} < %s + %s을 만족시킬 때, %s[[%sa_{n} %s/a_{n} + %sn]]의 값을 구하시오. (풀이 과정을 쓰시오.)"
              % (cn(p, "n^2"), M, lo, cn(p, "n^2"), cn(hi, "n"), LIM, "" if c == 1 else c, ("+ %sn" % ("" if d == 1 else d)) if d > 0 else "%s %sn" % (M, "" if d == -1 else -d), "" if e == 1 else e))
    model = ("각 변을 n^2으로 나누면 %d − [[%d/n^2]] < [[a_{n}/n]] < %d + [[%d/n]]이고 양 끝의 극한이 모두 %d이므로 b_{n} = [[a_{n}/n]]이라 하면 lim b_{n} = %d. "
             "분자·분모를 n으로 나누면 [[%s%s/b_{n} + %d]] → [[%d × %d%s/%d + %d]] = %s." % (p, lo, p, hi, p, p, cn(c, "b_{n}"), sgn(d, str(abs(d))), e, c, p, sgn(d, str(abs(d))), p, e, plain(ans)))
    return dict(type="essay", prompt=prompt, answer=plain(ans), h=48, model=model,
                keyPoints=["n^2으로 나누어 샌드위치", "lim a_{n}/n = %d" % p, "답 %s" % plain(ans)],
                rubric=[{"text": "각 변을 n^2으로 나누고 수열의 극한의 대소 관계로 lim a_{n}/n = %d%s 구함" % (p, josa(p)), "points": 4},
                        {"text": "구하는 식의 분자·분모를 n으로 나누어 a_{n}/n으로 나타냄", "points": 2}, {"text": "답 %s" % plain(ans), "points": 2}],
                topic="수열의 극한의 대소 관계", level="중상")


def s15(r):
    while True:
        p, q = r.randint(1, 4), r.randint(-3, 7)
        if p + q > 0:
            break
    d, a1 = 2 * p, p + q
    def a(n): return 2 * p * n + q - p
    for n in range(1, 30):
        assert a(n) == (p * n * n + q * n) - (p * (n - 1) ** 2 + q * (n - 1)) and a(n) > 0
    ans = F(1, d * a1)
    N = 30
    assert sum(F(1, a(n) * a(n + 1)) for n in range(1, N + 1)) == F(1, d) * (F(1, a1) - F(1, a(N + 1)))
    gen = poly([(2 * p, 1), (q - p, 0)])
    prompt = ("수열 {a_{n}}의 첫째항부터 제n항까지의 합 S_{n}이 S_{n} = %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 일반항 a_{n}을 구하시오.\n(2) 급수 %s[[1/a_{n}a_{n+1}]]의 합을 구하시오."
              % (poly([(p, 2), (q, 1)]), SUM))
    model = ("(1) a_{1} = S_{1} = %d, n ≥ 2일 때 a_{n} = S_{n} − S_{n−1} = %s이고 n = 1일 때도 성립하므로 a_{n} = %s. "
             "(2) a_{n+1} − a_{n} = %d이므로 [[1/a_{n}a_{n+1}]] = [[1/%d]]([[1/a_{n}]] − [[1/a_{n+1}]]). 부분합 [[1/%d]]([[1/%d]] − [[1/a_{n+1}]]) → %s." % (a1, gen, gen, d, d, d, a1, plain(ans)))
    return dict(type="essay", prompt=prompt, answer="(1) a_{n} = %s (2) %s" % (gen, plain(ans)), h=60, model=model,
                keyPoints=["a_{n} = S_{n} − S_{n−1}", "a_{n} = %s" % gen, "부분분수 소거", plain(ans)],
                rubric=[{"text": "(1) a_{n} = S_{n} − S_{n−1} (n ≥ 2)과 a_{1} = S_{1}을 확인하여 a_{n} = %s" % gen, "points": 4},
                        {"text": "(2) [[1/a_{n}a_{n+1}]] = [[1/%d]]([[1/a_{n}]] − [[1/a_{n+1}]])로 부분분수 변형" % d, "points": 3},
                        {"text": "부분합의 극한으로 합 %s" % plain(ans), "points": 3}],
                topic="부분합과 급수", level="상")


def s16(r):
    k, c = r.choice([1, 2, 3, -1, -2]), r.choice([1, 2, 3, -1, -2, -3])
    t1, t2 = r.choice([F(1, 2), F(-1, 2), F(1, 3)]), r.choice([2, -2, 3])
    a, b = -c, k

    def f(x):
        x = F(x)
        if abs(x) < 1: return a * x * x + b * x + c
        if abs(x) > 1: return k * x
        return F(k * x + a + b * x + c, 2)
    # 연속 조건 확인: x = ±1에서 양쪽 식의 값과 f(±1)이 같다
    for x in (1, -1):
        assert a * x * x + b * x + c == k * x == f(x)
    # 유일성: 연속이 되게 하는 (a, b)는 하나뿐 (전수 조사)
    assert [(A, B) for A in range(-10, 11) for B in range(-10, 11) if A + B + c == k and A - B + c == -k] == [(a, b)]
    for x in (t1, t2):
        n = 120
        assert abs(F(k * x ** (2 * n + 1) + a * x * x + b * x + c, x ** (2 * n) + 1) - f(x)) < F(1, 10 ** 12)
    val = f(t1) + f(t2)
    kx = "x^(2n+1)" if k == 1 else ("%sx^(2n+1)" % (M if k == -1 else str(k).replace("-", M)))
    prompt = ("함수 f(x) = %s[[%s + ax^2 + bx %s %d/x^(2n) + 1]]이 모든 실수 x에서 연속일 때, 다음 물음에 답하시오. (단, a, b는 상수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) |x| < 1, |x| > 1, x = 1, x = −1일 때 f(x)를 각각 a, b를 써서 나타내시오.\n(2) a, b의 값을 구하고, f(%s) + f(%d)의 값을 구하시오."
              % (LIM, kx, "+" if c > 0 else M, abs(c), fs(t1), t2))
    model = ("(1) |x| < 1: ax^2 + bx %s %d, |x| > 1: %s, f(1) = [[%d + a + b/2]], f(−1) = [[%d + a − b/2]]. "
             "(2) x = 1에서 연속: a + b %s %d = %d, x = −1에서 연속: a − b %s %d = %d. a = %d, b = %d. f(%s) + f(%d) = %s + %s = %s."
             % ("+" if c > 0 else M, abs(c), poly([(k, 1)], "x"), k + c, -k + c, "+" if c > 0 else M, abs(c), k, "+" if c > 0 else M, abs(c), -k,
                a, b, plain(t1), t2, plain(f(t1)), plain(f(t2)) if f(t2) >= 0 else "(%s)" % plain(f(t2)), plain(val)))
    return dict(type="essay", prompt=prompt, answer="a = %d, b = %d, f(%s) + f(%d) = %s" % (a, b, plain(t1), t2, plain(val)), h=72, model=model,
                keyPoints=["|x|<1: ax^2+bx%+d" % c, "|x|>1: %s" % poly([(k, 1)], "x"), "a + b + c = %d, a − b + c = %d" % (k, -k), "a = %d, b = %d" % (a, b), plain(val)],
                rubric=[{"text": "(1) |x| < 1일 때 ax^2 + bx %s %d, |x| > 1일 때 %s" % ("+" if c > 0 else M, abs(c), poly([(k, 1)], "x")), "points": 3},
                        {"text": "(1) f(1), f(−1)을 a, b로 바르게 나타냄", "points": 2},
                        {"text": "(2) x = 1, x = −1에서의 연속 조건으로 식 두 개를 세움", "points": 4},
                        {"text": "a = %d, b = %d" % (a, b), "points": 2}, {"text": "f(%s) + f(%d) = %s" % (plain(t1), t2, plain(val)), "points": 3}],
                topic="극한으로 정의된 함수의 연속", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
