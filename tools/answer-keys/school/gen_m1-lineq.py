#!/usr/bin/env python3
"""중1-04 일차방정식 (m1-lineq) ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 6)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re as _re
_JO = {"을(를)": ("을", "를"), "이(가)": ("이", "가"), "은(는)": ("은", "는"), "과(와)": ("과", "와"), "(으)로": ("으로", "로"), "이다(다)": ("이다", "다")}


def _bat(s):
    """앞말의 받침: (받침 있음, ㄹ 받침)"""
    t = s.rstrip()
    if t.endswith(")"):                      # '조건(음수의 개수가 짝수)을'처럼 괄호 바로 앞이 한글이면 그 낱말의 받침을 따른다
        d = 0
        for i in range(len(t) - 1, -1, -1):
            d += {")": 1, "(": -1}.get(t[i], 0)
            if d == 0:
                break
        if d == 0 and i > 0 and "가" <= t[i - 1] <= "힣":
            s = t[:i]
    s = s.rstrip(" )")
    if _re.search(r"[\d ](cm|km|mm)(\^[23])?$", s) or s.endswith("%"):
        return (False, False)
    if _re.search(r"[\d ](g|kg)$", s):
        return (True, False)
    if _re.search(r"[\d ]m$", s):
        return (False, False)
    m = _re.search(r"\[\[([^/\]]*)/[^\]]*\]\]$", s)
    if m:
        s = m.group(1)
    if _re.search(r"\^\(?\w+\)?$", s):
        return (True, False)
    s = s.rstrip(" )]}")
    if not s:
        return (False, False)
    c = s[-1]
    if "가" <= c <= "힣":
        j = (ord(c) - 0xAC00) % 28
        return (j > 0, j == 8)
    if c.isdigit():
        return (c in "013678", c in "178")
    if c.lower() in "lmnr":
        return (True, c.lower() == "l")
    return (False, False)


def josa(s):
    out, last = [], 0
    for m in _re.finditer(r"을\(를\)|이\(가\)|은\(는\)|과\(와\)|\(으\)로", s):
        pre = s[:m.start()]
        b, rl = _bat(pre)
        a1, a2 = _JO[m.group(0)]
        if m.group(0) == "(으)로":
            w = "로" if (not b or rl) else "으로"
        else:
            w = a1 if b else a2
        out.append(s[last:m.start()] + w); last = m.end()
    out.append(s[last:])
    s = "".join(out)
    # 수·문자·괄호 바로 뒤에 붙여 쓴 조사(을/를, 은/는, 과/와)도 받침에 맞게 고친다
    def fix(m):
        b, _ = _bat(s[:m.start()])
        g = m.group(1)
        pair = {"을": "을를", "를": "을를", "은": "은는", "는": "은는", "과": "과와", "와": "과와"}[g]
        return pair[0] if b else pair[1]
    return _re.sub(r"(?<=[0-9A-Za-z)\]%])(을|를|은|는|과|와)(?=[\s,.)]|$)", fix, s)


def _flat(s):
    """교사용 풀이·채점기준에는 [[a/b]] 대신 a/b"""
    def f(m):
        a, b = m.group(1), m.group(2)
        a = "(%s)" % a if _re.search(r"[ +−-]", a.lstrip("-")) else a
        b = "(%s)" % b if _re.search(r"[ +−-]", b) else b
        return a + "/" + b
    return _re.sub(r"\[\[([^/\]]+)/([^\]]+)\]\]", f, s)


def _jfix(o, flat=False):
    if isinstance(o, str):
        o = josa(o)
        return _flat(o) if flat else o
    if isinstance(o, list):
        return [_jfix(x, flat) for x in o]
    if isinstance(o, dict):
        return {k: (v if k in ("figure", "accept") else _jfix(v, flat or k in ("why", "model", "keyPoints", "rubric", "answer"))) for k, v in o.items()}
    return o


def J(g):
    def w(r):
        return _jfix(g(r))
    w.__name__ = g.__name__
    return w


def nmc(r, ans, wrong, fmt=None, lo=None, hi=None):
    """수 보기: 정답 위치(①~⑤)가 회차마다 고르게 바뀌도록 정답보다 작은/큰 오답 수를 정해 고른다."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    given = []
    for w in wrong:
        if ok(w) and w not in given:
            given.append(w)
    r.shuffle(given)
    step = F(1, F(ans).denominator) if F(ans).denominator > 1 else 1
    near = []
    for k in range(1, 12):
        for c in (ans + k * step, ans - k * step):
            if isinstance(ans, int) and F(c).denominator == 1:
                c = int(c)
            if ok(c) and c not in given and c not in near:
                near.append(c)
    pool = given + near
    below = [c for c in pool if c < ans]
    above = [c for c in pool if c > ans]
    ts = [t for t in range(5) if len(below) >= t and len(above) >= 4 - t]
    assert ts, ("보기를 만들 수 없음", ans, wrong)
    t = r.choice(ts)
    pick = below[:t] + above[:4 - t]
    return mc(r, ans, pick, fmt=fmt, lo=lo, hi=hi)

META = dict(unit="m1-lineq", tag="중1-04", title="일차방정식", grade="중1")


def coef(a, v="x"):
    a = F(a)
    if a == 1:
        return v
    if a == -1:
        return "-" + v
    return fs(a) + v


def lin(a, b, v="x"):
    a, b = F(a), F(b)
    if a == 0:
        return fs(b)
    s = coef(a, v)
    if b > 0:
        s += " + " + fs(b)
    elif b < 0:
        s += " - " + fs(-b)
    return s


def dcoef(a, v="x"):
    """소수 계수: 0.3x, -1.2x"""
    a = F(a)
    if a.denominator == 1:
        return coef(a, v)
    return ("-" if a < 0 else "") + ("%.1f" % float(abs(a))) + v


def dnum(a):
    a = F(a)
    return str(a.numerator) if a.denominator == 1 else ("-" if a < 0 else "") + "%.1f" % float(abs(a))


def dlin(a, b, v="x"):
    a, b = F(a), F(b)
    s = dcoef(a, v)
    if b > 0:
        s += " + " + dnum(b)
    elif b < 0:
        s += " - " + dnum(-b)
    return s


def km(k, inner):
    """k(식) — k = 1이면 (식), -1이면 -(식)"""
    return "(%s)" % inner if k == 1 else "-(%s)" % inner if k == -1 else "%d(%s)" % (k, inner)


def sgn(n):
    return ("+ %s" % fs(n)) if n > 0 else ("- %s" % fs(-n))


def solve(L, R):
    """L = (a, b), R = (c, d) : ax + b = cx + d"""
    a, b = map(F, L); c, d = map(F, R)
    assert a != c
    return (d - b) / (a - c)


def shuffled(r, xs):
    xs = list(xs); r.shuffle(xs); return xs


def strmc(r, ans, wrong):
    w = []
    for x in wrong:
        if x != ans and x not in w:
            w.append(x)
    assert len(w) >= 4, (ans, wrong)
    opts = shuffled(r, [ans] + w[:4])
    assert len(set(opts)) == 5 and opts.count(ans) == 1
    return opts, str(opts.index(ans) + 1)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        eqs = []
        for i in range(5):
            k, m, n = r.choice([-3, -2, 2, 3, 4, 5]), r.choice([-4, -3, -2, -1, 1, 2, 3, 4]), r.choice([-5, -3, -1, 1, 2, 4])
            left = "%d(%s) %s" % (k, lin(1, m), sgn(n)) if k > 0 else "-%d(%s) %s" % (-k, lin(1, m), sgn(n))
            L = (k, k * m + n)
            if i == 0:
                R = L
            else:
                R = r.choice([(k, k * m + n + r.choice([-2, -1, 1, 2])), (k + r.choice([-1, 1]), k * m + n), (-k, k * m + n), (k, k * m - n)])
            if r.random() < 0.5:
                eqs.append(("%s = %s" % (left, lin(*R)), L == tuple(R)))
            else:
                eqs.append(("%s = %s" % (lin(*R), left), L == tuple(R)))
        if sum(t for _, t in eqs) == 1 and len({e for e, _ in eqs}) == 5:
            break
    ans = eqs[0][0]
    ch, a = strmc(r, ans, [e for e, _ in eqs[1:]])
    return dict(type="mc", prompt="다음 중 x에 대한 항등식인 것은?", choices=ch, answer=a,
                why="좌변을 정리했을 때 우변과 x의 계수, 상수항이 모두 같은 것: %s" % ans, topic="방정식과 항등식", level="하")


def q2(r):
    k, m = r.choice([2, 3, 4, 5]), r.choice([1, 2, 3, 4, 5, 6])
    p, q = r.sample([2, 3, 4, 5, 7], 2)
    T = ["a = b이면 a + %d = b + %d이다." % (m, m), "a = b이면 a - %d = b - %d이다." % (m, m), "a = b이면 %da - %d = %db - %d이다." % (k, m, k, m),
         "a = b이면 [[a/%d]] = [[b/%d]]이다." % (k, k), "[[a/%d]] = [[b/%d]]이면 %da = %db이다." % (p, q, q, p), "a + %d = b + %d이면 a = b이다." % (m, m),
         "-%da = -%db이면 a = b이다." % (k, k), "a = b이면 %d - a = %d - b이다." % (m, m)]
    Fl = ["a = b이면 a + %d = b - %d이다." % (m, m), "ac = bc이면 a = b이다.", "[[a/%d]] = [[b/%d]]이면 %da = %db이다." % (p, q, p, q),
          "a = %db이면 a - %d = %d(b - %d)이다." % (k, m, k, m), "a = b이면 %da + %d = %db - %d이다." % (k, m, k, m), "a = b이면 %d - a = b - %d이다." % (m, m)]
    kind = r.choice(["옳지 않은", "옳은"])
    if kind == "옳지 않은":
        ans, wrong = r.choice(Fl), r.sample(T, 4)
    else:
        ans, wrong = r.choice(T), r.sample(Fl, 4)
    ch, a = strmc(r, ans, wrong)
    return dict(type="mc", prompt="다음 중 등식의 성질을 이용한 것으로 %s 것은?" % kind, choices=ch, answer=a,
                why="양변에 같은 수를 더하거나 빼거나 곱하거나 0이 아닌 같은 수로 나누어도 등식은 성립한다. (c = 0이면 ac = bc라도 a = b가 아닐 수 있다.) 답: %s" % ans,
                topic="등식의 성질", level="하")


def q3(r):
    while True:
        x0 = r.randint(-6, 6)
        a, c = r.sample([-5, -4, -3, -2, 2, 3, 4, 5, 6, 7], 2)
        b = r.randint(-12, 12)
        d = (a - c) * x0 + b
        if x0 and b and d and abs(d) <= 30:
            break
    assert solve((a, b), (c, d)) == x0
    w = [-x0, F(d + b, a - c), F(d - b, a + c) if a + c else x0 + 3, F(b - d, a - c) * -1 + 1, x0 + 1]
    ch, an = nmc(r, F(x0), w)
    return dict(type="mc", prompt="일차방정식 %s = %s의 해는?" % (lin(a, b), lin(c, d)), choices=["x = " + c_ for c_ in ch], answer=an,
                why="x항은 좌변, 상수항은 우변으로 이항하면 %s = %d%s." % (coef(a - c), d - b, "" if a - c == 1 else ", x = %d" % x0), topic="일차방정식의 풀이", level="하")


def q4(r):
    while True:
        s = r.choice([-3, -2, -1, 1, 2, 3, 4])
        eqs = []
        for i in range(5):
            a, c = r.sample([-3, -2, -1, 1, 2, 3, 4, 5], 2)
            b = r.randint(-8, 8)
            if i == 0:
                d = (a - c) * s + b
            else:
                d = (a - c) * s + b + r.choice([-3, -2, -1, 1, 2, 3])
            kind = r.random()
            if kind < 0.35 and b % 1 == 0:
                k = r.choice([2, 3])
                text = "%d(%s) = %s" % (k, lin(a, b), lin(k * c, k * d))     # 양변 k배
                L, R = (k * a, k * b), (k * c, k * d)
            else:
                text = "%s = %s" % (lin(a, b), lin(c, d)); L, R = (a, b), (c, d)
            eqs.append((text, L[0] * s + L[1] == R[0] * s + R[1]))
        if [t for _, t in eqs] == [True, False, False, False, False] and len({e for e, _ in eqs}) == 5:
            break
    ch, an = strmc(r, eqs[0][0], [e for e, _ in eqs[1:]])
    return dict(type="mc", prompt="다음 방정식 중 해가 x = %d인 것은?" % s, choices=ch, answer=an,
                why="x = %d을(를) 대입하여 (좌변) = (우변)이 되는 것: %s" % (s, eqs[0][0]), topic="방정식의 해", level="하")


def q5(r):
    while True:
        x0 = r.randint(-5, 6)
        a, b, c, d, e = r.choice([2, 3, 4, 5]), r.randint(-5, 5), r.choice([2, 3, 4]), r.choice([1, 2, 3]), r.randint(-6, 6)
        f = a * (x0 - b) - c * (d * x0 + e)
        if a != c * d and x0 and b and e and f and abs(f) <= 40:
            break
    L = (a - c * d, -a * b - c * e)
    assert solve(L, (0, f)) == x0
    wrongL = (a - c * d, -a * b + c * e)                   # 괄호 앞 - 부호를 뒤에 안 곱한 실수
    w = [F(f - wrongL[1], wrongL[0]), -x0, F(f + L[1], L[0]), x0 + 2, x0 - 1]
    ch, an = nmc(r, F(x0), w)
    return dict(type="mc", prompt="일차방정식 %d(%s) - %d(%s) = %d의 해는?" % (a, lin(1, -b), c, lin(d, e), f), choices=["x = " + t for t in ch], answer=an,
                why="괄호를 풀면 %s = %d, 정리하면 %s = %d%s." % (lin(*L), f, coef(L[0]), f - L[1], "" if L[0] == 1 else ", x = %d" % x0), topic="괄호가 있는 일차방정식", level="중")


def q6(r):
    while True:
        x0 = r.randint(-8, 8)
        a, c = r.sample([F(k, 10) for k in (-7, -5, -4, -3, -2, 2, 3, 4, 5, 6, 8, 12, 15)], 2)
        b = F(r.randint(-25, 25), 10)
        d = (a - c) * x0 + b
        if x0 and b and d and (d * 10).denominator == 1 and abs(d) < 10 and (a.denominator > 1 or c.denominator > 1) and b.denominator > 1:
            break
    assert solve((a, b), (c, d)) == x0
    w = [F(d * 10 - b, (a - c) * 10), -x0, x0 * 10, F(d - b, (a - c) * 10), x0 + 1]
    ch, an = nmc(r, F(x0), w)
    return dict(type="mc", prompt="일차방정식 %s = %s의 해는?" % (dlin(a, b), dlin(c, d)), choices=["x = " + t for t in ch], answer=an,
                why="양변에 10을 곱하면 %s = %s, %s = %d%s." % (lin(a * 10, b * 10), lin(c * 10, d * 10), coef((a - c) * 10), (d - b) * 10, "" if (a - c) * 10 == 1 else ", x = %d" % x0),
                topic="계수가 소수인 일차방정식", level="중")


def q7(r):
    while True:
        x0 = r.randint(-6, 8)
        p, q = r.sample([2, 3, 4, 5, 6], 2)
        a1, b1, a2, b2 = r.choice([1, 2, 3]), r.randint(-5, 5), r.choice([1, 2, 3]), r.randint(-5, 5)
        sign = r.choice(["-", "+"])
        L1 = F(a1 * x0 + b1, p); L2 = F(a2 * x0 + b2, q)
        rhs = L1 - L2 if sign == "-" else L1 + L2
        coefx = F(a1, p) - F(a2, q) if sign == "-" else F(a1, p) + F(a2, q)
        if b1 and b2 and coefx != 0 and rhs.denominator == 1 and rhs != 0 and x0:
            break
    expr = "[[%s/%d]] %s [[%s/%d]] = %d" % (lin(a1, b1), p, sign, lin(a2, b2), q, rhs)
    m = p * q // gcd(p, q)
    # 실수: 분자에 괄호 없이 빼기 → 상수항 부호 안 바꿈
    if sign == "-":
        wl = F(a1, p) - F(a2, q); wc = F(b1, p) + F(b2, q)
        wx = (rhs - wc) / wl
    else:
        wx = F(m * rhs - (m // p) * b1 - (m // q) * b2, (m // p) * a1 + (m // q) * a2) + 1
    w = [wx, -x0, x0 + 2, x0 - 2, F(x0, 2) if x0 % 2 else x0 * 2]
    ch, an = nmc(r, F(x0), w)
    return dict(type="mc", prompt="일차방정식 %s의 해는?" % expr, choices=["x = " + t for t in ch], answer=an,
                why="양변에 %d을(를) 곱하면 %s %s %s = %d, 정리하면 x = %d." % (m, km(m // p, lin(a1, b1)), sign, km(m // q, lin(a2, b2)), m * rhs, x0),
                topic="계수가 분수인 일차방정식", level="중")


def q8(r):
    while True:
        a, k, n, m = r.randint(-5, 6), r.randint(-4, 5), r.choice([2, 3, 4, -2, -3]), r.choice([-6, -5, -3, 2, 4, 7])
        if a == 0 or k + n == 0 or k == 0:
            continue
        p = a * (k + n) - n * k + m
        if p != 0 and abs(p) <= 40:
            break
    # 방정식: ax + m = n(x - a) + p, x = k
    assert a * k + m == n * (k - a) + p
    sols = [t for t in range(-60, 61) if t * k + m == n * (k - t) + p]
    assert sols == [a]
    w = [-a, F(n * k + p - m, k - n) if k != n else a + 3, F(n * k + p + m, k + n), a + 1, a - 2]
    ch, an = nmc(r, F(a), w)
    nd = "%d(x - a)" % n if n > 0 else "-%d(x - a)" % -n
    return dict(type="mc", prompt="x에 대한 일차방정식 ax %s = %s %s의 해가 x = %d일 때, 상수 a의 값은?" % (sgn(m), nd, sgn(p), k), choices=ch, answer=an,
                why="x = %d을(를) 대입하면 %s %s = %s %s, 정리하면 %s = %d%s." % (k, coef(k, "a"), sgn(m), "%d(%d - a)" % (n, k), sgn(p), coef(k + n, "a"), (k + n) * a, "" if k + n == 1 else ", a = %d" % a),
                topic="해가 주어진 방정식", level="중")


def q9(r):
    while True:
        s = r.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5])
        p1, q1, r1 = r.choice([2, 3, 4]), r.randint(-4, 4), r.choice([-2, -1, 1, 5, 6])
        t1 = p1 * (s - q1) - r1 * s
        a, m, n = r.choice([-3, -2, 2, 3, 4, 5]), r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-2, -1, 1, 2, 3])
        p = a * (s - m) - n * s
        if p1 != r1 and q1 and t1 and s != m and p and a != n:
            break
    assert solve((p1, -p1 * q1), (r1, t1)) == s
    sols = [t for t in range(-60, 61) if t * (s - m) == n * s + p]
    assert sols == [a]
    w = [-a, a + 1, a - 1, F(n * s + p, s + m) if s + m else a + 2, 2 * a]
    ch, an = nmc(r, F(a), w)
    e1 = "%d(%s) = %s" % (p1, lin(1, -q1), lin(r1, t1))
    e2 = "a(%s) = %s" % (lin(1, -m), lin(n, p))
    return dict(type="mc", prompt="x에 대한 두 일차방정식\n%s,   %s\n의 해가 서로 같을 때, 상수 a의 값은?" % (e1, e2), choices=ch, answer=an,
                why="첫 번째 방정식의 해는 x = %d. 두 번째 식에 대입하면 a × (%d) = %d, a = %d." % (s, s - m, n * s + p, a), topic="해가 같은 두 방정식", level="상")


def q10(r):
    while True:
        c, N = r.choice([1, 2, 3, 4, 5]), r.choice([6, 8, 9, 10, 12, 15, 16, 18, 20, 24])
        good = [a for a in range(1, c * N + 1) if (c * N) % (a + c) == 0]
        for a in good:
            x = F(c * N, a + c)
            assert x.denominator == 1 and c * (N - x) == a * x
        if 2 <= len(good) <= 7:
            break
    kind = r.choice(["개수", "합"])
    ans = len(good) if kind == "개수" else sum(good)
    lhs = "%d - x" % N if c == 1 else "%d(%d - x)" % (c, N)
    if kind == "개수":
        w = [ans + 1, ans - 1, ans + 2, len([d for d in range(1, c * N + 1) if (c * N) % d == 0])]
        prompt = "x에 대한 일차방정식 %s = ax의 해가 자연수가 되도록 하는 자연수 a는 모두 몇 개인가?" % lhs
    else:
        w = [ans + c, ans - good[0], ans + 1, sum(d for d in range(1, c * N + 1) if (c * N) % d == 0 and d > c) ]
        prompt = "x에 대한 일차방정식 %s = ax의 해가 자연수가 되도록 하는 모든 자연수 a의 값의 합은?" % lhs
    ch, an = nmc(r, ans, w, lo=0)
    return dict(type="mc", prompt=prompt, choices=[t + "개" for t in ch] if kind == "개수" else ch, answer=an,
                why="(a + %d)x = %d, x = [[%d/a + %d]]. a + %d은(는) %d의 약수 중 %d보다 큰 수: a = %s." % (c, c * N, c * N, c, c, c * N, c, ", ".join(map(str, good))),
                topic="해의 조건", level="상")


def q11(r):
    while True:
        a, m, mw = r.choice([2, 3, 4, 5, 6, 7]), r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        p, q = r.randint(-9, 9), r.randint(-9, 9)
        if a in (m, mw) or m == mw or p == q:
            continue
        s = F(q - p, a - mw)                    # 잘못 본 방정식의 해
        x = F(q - p, a - m)
        if s.denominator == 1 and s != 0 and x.denominator == 1 and x != s and abs(x) <= 15:
            break
    # 원래: ax + p = mx + q,  우변 x의 계수 m 을 mw 로 잘못 봄
    # 문제: a 가 미지 → a = (mw s + q - p)/s
    assert F(mw * s + q - p, s) == a
    w = [-x, x + 1, x - 1, s, F(q + p, a - m)]
    ch, an = nmc(r, x, w)
    return dict(type="mc", prompt="x에 대한 일차방정식 ax %s = %s %s에서 우변의 x의 계수 %d을(를) %d(으)로 잘못 보고 풀었더니 해가 x = %d이었다. 처음 방정식의 해는? (단, a는 상수)"
                % (sgn(p), coef(m), sgn(q), m, mw, s), choices=["x = " + t for t in ch], answer=an,
                why="잘못 본 방정식 ax %s = %s %s에 x = %d을(를) 대입하면 a = %d. 처음 방정식 %s %s = %s %s를 풀면 x = %s." % (sgn(p), coef(mw), sgn(q), s, a, coef(a), sgn(p), coef(m), sgn(q), plain(x)),
                topic="잘못 보고 푼 방정식", level="상")


def q12(r):
    while True:
        s = r.choice([-4, -3, -2, 2, 3, 4, 5, 6])
        e1, e2 = r.choice([2, 3, 4, 5]), r.choice([1, 2, 3, 4, 5, 6, 7])
        f1 = r.choice([3, 4, 6, 7, 8]); f2 = r.randint(-9, 9)
        rhs = F(e1, 10) * (s - e2)                  # 0.e1(x - e2) = 0.f1 x + g
        g = rhs - F(f1, 10) * s
        if e1 == f1 or g == 0 or (g * 10).denominator != 1 or abs(g) >= 10:
            continue
        k = r.choice([2, 3, 2, -2])
        X = k * s
        p, q, a = r.choice([2, 3, 4, 5]), r.choice([1, 2, 3]), r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        if p == q:
            continue
        rr = p * X + a - q * (X - a)                  # px + a = q(x - a) + rr
        if rr != 0 and abs(rr) <= 60:
            break
    assert solve((F(e1, 10), -F(e1 * e2, 10)), (F(f1, 10), g)) == s
    sols = [t for t in range(-80, 81) if p * X + t == q * (X - t) + rr]
    assert sols == [a]
    e1s = "0.%d(%s) = %s" % (e1, lin(1, -e2), dlin(F(f1, 10), g))
    e2s = "%sx + a = %s %s" % ("" if p == 1 else p, "x - a" if q == 1 else "%d(x - a)" % q, sgn(rr))
    w = [-a, a + 1, a - 1, F(p * s - q * s - rr, -1 - q), 2 * a]
    ch, an = nmc(r, F(a), w)
    return dict(type="mc", prompt="x에 대한 일차방정식 %s의 해가 일차방정식 %s의 해의 %d배일 때, 상수 a의 값은?" % (e2s, e1s, k), choices=ch, answer=an,
                why="%s의 양변에 10을 곱해 풀면 x = %d. 따라서 첫 방정식의 해는 x = %d. 대입하면 %d + a = %s %s, a = %d." % (e1s, s, X, p * X, "%d - a" % X if q == 1 else "%d(%d - a)" % (q, X), sgn(rr), a),
                topic="해의 관계를 이용한 상수 구하기", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        x0 = r.randint(-5, 12)
        al, be, ga = r.choice([1, 2, 3]), r.randint(-5, 5), r.choice([1, 2, 3])
        m, n = r.sample([2, 3, 4, 5], 2)
        num = n * (al * x0 + be) - m * ga * x0
        if num % m:
            continue
        de = num // m
        if be and de and n * al != m * ga and x0 and al * x0 + be != 0 and ga * x0 + de != 0:
            break
    assert F(m * de - n * be, n * al - m * ga) == x0
    return dict(type="short", prompt="비례식 (%s) : %d = (%s) : %d를 만족시키는 x의 값을 구하시오." % (lin(al, be), m, lin(ga, de), n),
                answer=str(x0), accept=[str(x0), "x = %d" % x0, "x=%d" % x0],
                why="외항의 곱 = 내항의 곱: %d(%s) = %d(%s), x = %d." % (n, lin(al, be), m, lin(ga, de), x0), topic="비례식과 일차방정식", level="중")


def s14(r):
    while True:
        s = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7])
        p, q = r.sample([2, 3, 4, 6], 2)
        b1, b2 = r.randint(-5, 5), r.randint(-5, 5)
        rhs = F(s + b1, p) - F(s + b2, q)
        if not (b1 and b2 and rhs.denominator == 1 and rhs != 0 and F(1, p) != F(1, q)):
            continue
        a, n = r.choice([-3, -2, 2, 3, 4, 5]), r.choice([-2, -1, 1, 2, 3])
        if s + n == 0 or a == n:
            continue
        m = a * (s + n) - n * s                        # ax - m = n(x - a)
        if m != 0:
            break
    assert solve((F(1, p) - F(1, q), F(b1, p) - F(b2, q)), (0, rhs)) == s
    assert [t for t in range(-60, 61) if t * s - m == n * (s - t)] == [a]
    e1 = "[[%s/%d]] - [[%s/%d]] = %d" % (lin(1, b1), p, lin(1, b2), q, rhs)
    e2 = "ax %s = %s" % (sgn(-m), ("%d(x - a)" % n) if n not in (1, -1) else ("x - a" if n == 1 else "-(x - a)"))
    L = p * q // gcd(p, q)
    prompt = "x에 대한 두 일차방정식\n%s,   %s\n의 해가 서로 같을 때, 상수 a의 값을 구하시오. (풀이 과정을 쓰시오.)" % (e1, e2)
    return dict(type="essay", prompt=prompt, answer="a = %d" % a, h=48,
                model="첫 번째 방정식의 양변에 %d을(를) 곱하면 %s - %s = %d, 정리하면 x = %d. 두 번째 방정식에 x = %d을(를) 대입하면 %s %s = %s, %s = %d%s."
                      % (L, km(L // p, lin(1, b1)), km(L // q, lin(1, b2)), L * rhs, s, s, coef(s, "a"), sgn(-m), ("%d - a" % s if n == 1 else km(n, "%d - a" % s)), coef(s + n, "a"), n * s + m, "" if s + n == 1 else ", a = %d" % a),
                keyPoints=["분모의 최소공배수 %d을(를) 곱함" % L, "x = %d" % s, "a = %d" % a],
                rubric=[{"text": "첫 번째 방정식의 계수를 정수로 고쳐 정리함", "points": 2}, {"text": "해 x = %d을(를) 구함" % s, "points": 3},
                        {"text": "x = %d을(를) 대입하여 a = %d을(를) 구함" % (s, a), "points": 3}],
                topic="해가 같은 두 방정식", level="중상")


def s15(r):
    while True:
        s = r.randint(-6, 8)
        a, c = r.sample([F(k, 10) for k in (2, 3, 4, 5, 6, 7, 8, 12)], 2)
        e = r.choice([1, 2, 3, 4])
        b = -a * e                               # a(x - e)
        d = (a - c) * s + b
        if not (s and d and (d * 10).denominator == 1 and abs(d) < 10):
            continue
        dlt = r.choice([1, 2, 3, -2])
        t = s - dlt
        A, u = r.choice([-4, -3, -2, 2, 3, 4, 5]), r.randint(-8, 8)
        if t == 0 or u == 0:
            continue
        v = A * t + u + t                         # Ax + u = v - x
        if v != 0 and A != -1:
            break
    assert solve((a, b), (c, d)) == s
    assert [z for z in range(-80, 81) if z * t + u == v - t] == [A]
    e1 = "%s(%s) = %s" % (dnum(a), lin(1, -e), dlin(c, d))
    rel = "%d만큼 크다" % dlt if dlt > 0 else "%d만큼 작다" % -dlt
    prompt = ("다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 일차방정식 %s를 푸시오.\n(2) (1)의 해가 x에 대한 일차방정식 ax %s = %d - x의 해보다 %s. 상수 a의 값을 구하시오."
              % (e1, sgn(u), v, rel))
    return dict(type="essay", prompt=prompt, answer="(1) x = %d (2) a = %d" % (s, A), h=60,
                model="(1) 양변에 10을 곱하면 %d(%s) = %s, %s = %d%s. (2) 두 번째 방정식의 해는 %d %s %d = %d이므로 x = %d을(를) 대입하면 %s %s = %d - %s, %s = %d%s."
                      % (a * 10, lin(1, -e), lin(c * 10, d * 10), coef((a - c) * 10), (d - b) * 10, "" if (a - c) * 10 == 1 else ", x = %d" % s, s, "-" if dlt > 0 else "+", abs(dlt), t, t, coef(t, "a"), sgn(u), v, ("(%d)" % t if t < 0 else str(t)), coef(t, "a"), v - t - u, "" if t == 1 else ", a = %d" % A),
                keyPoints=["양변에 10을 곱함", "x = %d" % s, "두 번째 방정식의 해 x = %d" % t, "a = %d" % A],
                rubric=[{"text": "양변에 10을 곱하여 계수를 정수로 고침", "points": 2}, {"text": "(1) x = %d" % s, "points": 3},
                        {"text": "두 번째 방정식의 해가 x = %d임을 앎" % t, "points": 2}, {"text": "(2) a = %d" % A, "points": 3}],
                topic="계수가 소수인 방정식과 해의 관계", level="상")


def s16(r):
    while True:
        p, q = r.choice([1, 2, 3]), r.choice([-2, -1, 1, 2, 3])
        k, m, u, vv = r.choice([2, 3, 4, -2]), r.choice([2, 3, 4, 5]), r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-3, -2, -1, 1, 2, 4])
        op = lambda A, b: (A[0] * (b - p), A[1] * (b - p) + q * b)      # A ◇ b = Ab - pA + qb (A 일차식, b 수)
        Lf = op((k, 0), m)
        Rf = op((1, u), vv)
        if Lf[0] == Rf[0] or m == p or vv == p:
            continue
        x = F(Rf[1] - Lf[1], Lf[0] - Rf[0])
        if x.denominator == 1 and x != 0:
            break
    def opn(a, b):
        return a * b - p * a + q * b
    for t in range(-5, 6):                         # 식으로 정리한 것을 수로 한 번 더 확인
        assert opn(k * t, m) == Lf[0] * t + Lf[1] and opn(t + u, vv) == Rf[0] * t + Rf[1]
    assert opn(k * x, m) == opn(x + u, vv)
    rule = "a ◇ b = ab %s %s" % ("- a" if p == 1 else "- %da" % p, ("+ b" if q == 1 else "- b" if q == -1 else ("+ %db" % q if q > 0 else "- %db" % -q)))
    left = "%s ◇ %d" % ("%dx" % k if k > 0 else "(%dx)" % k, m)
    kx = "(%dx)" % k if k < 0 else "%dx" % k
    par = lambda n_: "(%d)" % n_ if n_ < 0 else str(n_)
    tb = lambda b_: ("+ " if q > 0 else "- ") + ("" if abs(q) == 1 else "%d × " % abs(q)) + par(b_)      # ± q × b
    right = "(%s) ◇ %s" % (lin(1, u), "(%d)" % vv if vv < 0 else str(vv))
    prompt = ("두 수 a, b에 대하여 %s라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) %s를 x에 대한 일차식으로 간단히 나타내시오.\n(2) %s = %s를 만족시키는 x의 값을 구하시오."
              % (rule, left, left, right))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) x = %d" % (lin(*Lf), x), h=72,
                model="(1) %s = %s × %d - %s%s %s = %s. (2) %s = (%s) × %s - %s %s = %s. %s = %s에서 %s = %d%s."
                      % (left, kx, m, "" if p == 1 else "%d × " % p, kx, tb(m), lin(*Lf), right, lin(1, u), par(vv), km(p, lin(1, u)), tb(vv), lin(*Rf), lin(*Lf), lin(*Rf), coef(Lf[0] - Rf[0]), Rf[1] - Lf[1], "" if Lf[0] - Rf[0] == 1 else ", x = %d" % x),
                keyPoints=["(1) %s" % lin(*Lf), "우변 %s" % lin(*Rf), "x = %d" % x],
                rubric=[{"text": "약속에 맞게 %s의 식을 세움" % left, "points": 3}, {"text": "(1) %s" % lin(*Lf), "points": 3},
                        {"text": "%s = %s" % (right, lin(*Rf)), "points": 3}, {"text": "일차방정식 %s = %s를 세워 풂" % (lin(*Lf), lin(*Rf)), "points": 3},
                        {"text": "(2) x = %d" % x, "points": 2}],
                topic="새로운 연산과 일차방정식", level="최상")


if __name__ == "__main__":
    run(META, [J(g) for g in (q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16)])
