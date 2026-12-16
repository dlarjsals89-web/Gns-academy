#!/usr/bin/env python3
"""중1-03 문자의 사용과 식의 계산 (m1-expr) ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 6)."""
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

META = dict(unit="m1-expr", tag="중1-03", title="문자의 사용과 식의 계산", grade="중1")


def coef(a, v):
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


def plin(a, b, v="x"):
    s = lin(a, b, v)
    return s.replace("[[", "").replace("]]", "")


def P(x):
    x = F(x)
    return "(%s)" % fs(x) if x < 0 else fs(x)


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


def linmc(r, ans, wrongs):
    """ans, wrongs: (a, b) 일차식 → 보기 문자열"""
    s = lin(*ans)
    return strmc(r, s, [lin(*w) for w in wrongs if tuple(w) != tuple(ans)])


# ------------------------------------------------------------------ 선택형
def q1(r):
    p, q, c = r.choice([("a", "b", "c"), ("x", "y", "z"), ("a", "b", "c"), ("p", "q", "r")])
    k = r.choice([2, 3, 4, 5])
    T = ["%s × %s × (-1) = -%s%s" % (p, q, p, q), "%s × %s × %s = %s^2%s" % (p, q, p, p, q), "%s ÷ %s ÷ %s = [[%s/%s%s]]" % (p, q, c, p, q, c),
         "%s ÷ (%s × %s) = [[%s/%s%s]]" % (p, q, c, p, q, c), "(%s + %s) ÷ %d = [[%s + %s/%d]]" % (p, q, k, p, q, k), "%s × 0.1 × %s = 0.1%s%s" % (p, q, p, q),
         "%s × %d - %s ÷ %d = %d%s - [[%s/%d]]" % (p, k, q, k, k, p, q, k), "%s ÷ [[1/%d]] = %d%s" % (p, k, k, p), "%s ÷ %s × %s = [[%s%s/%s]]" % (p, q, c, p, c, q)]
    Fl = ["%s × %s × (-1) = -1%s%s" % (p, q, p, q), "%s × 0.1 = 0.%s" % (p, p), "%s ÷ %s × %s = [[%s/%s%s]]" % (p, q, c, p, q, c), "%s ÷ [[1/%d]] = [[%s/%d]]" % (p, k, p, k),
          "%s × %s × %s = %s%s%s" % (p, q, p, p, q, p), "(%s + %s) ÷ %d = %s + [[%s/%d]]" % (p, q, k, p, q, k), "%s × 1 = 1%s" % (p, p),
          "%s ÷ %s ÷ %s = [[%s%s/%s]]" % (p, q, c, p, c, q), "%s × (-%d) × %s = %s%s - %d" % (p, k, q, p, q, k)]
    kind = r.choice(["옳은", "옳지 않은"])
    if kind == "옳은":
        ans = r.choice(T); wrong = r.sample(Fl, 4)
    else:
        ans = r.choice(Fl); wrong = r.sample(T, 4)
    ch, a = strmc(r, ans, wrong)
    return dict(type="mc", prompt="다음 중 곱셈 기호 ×와 나눗셈 기호 ÷를 생략하여 나타낸 것으로 %s 것은?" % kind, choices=ch, answer=a,
                why="1, -1과 문자의 곱은 1을 생략하고, 나눗셈은 역수의 곱셈으로 바꾸어 생략한다. 답: %s" % ans, topic="곱셈·나눗셈 기호의 생략", level="하")


def q2(r):
    while True:
        A, B, C = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-5, -4, -3, -2, 2, 3, 4, 5]), r.randint(-6, 6)
        s = r.choice([-3, -2, -1, 2, 3])
        val = A * s * s + B * s + C
        if s < 0 and A != 0:
            break
    expr = "%s^2" % ("x" if A == 1 else "-x" if A == -1 else "%dx" % A) + (" + %dx" % B if B > 0 else " - %dx" % -B) + ("" if C == 0 else (" + %d" % C if C > 0 else " - %d" % -C))
    w = [-A * s * s + B * s + C, A * s * s - B * s + C, A * s * s * (-1 if A > 0 else 1) - B * s + C, val + 2 * C if C else val + 4, A * 2 * s + B * s + C]
    ch, a = nmc(r, val, w)
    return dict(type="mc", prompt="x = %d일 때, %s의 값은?" % (s, expr), choices=ch, answer=a,
                why="x 대신 (%d)를 넣는다: %d × (%d)^2 + (%d) × (%d) + (%d) = %d." % (s, A, s, B, s, C, val), topic="식의 값", level="하")


def q3(r):
    while True:
        c2 = r.choice([-5, -4, -3, -2, 2, 3, 4, 5])
        c1 = F(r.choice([-1, 1]) * r.randint(1, 5), r.choice([1, 2, 3, 4]))
        c0 = r.choice([-7, -6, -5, -4, -3, 3, 4, 5, 6, 7])
        if c1 not in (1, -1) and abs(c1) != abs(c2):
            break
    def t1(c):
        if c.denominator > 1:
            return ("-" if c < 0 else "") + "[[%dx/%d]]" % (abs(c.numerator), c.denominator) if abs(c.numerator) != 1 else ("-" if c < 0 else "") + "[[x/%d]]" % c.denominator
        return "%dx" % c
    terms = [("x^2", "%dx^2" % c2), ("x", t1(c1)), ("c", str(c0))]
    r.shuffle(terms)
    s = terms[0][1]
    for _, t in terms[1:]:
        s += (" - " + t[1:]) if t.startswith("-") else (" + " + t)
    st = [("항은 3개이다.", "항은 2개이다."), ("x^2의 계수는 %d이다." % c2, "x^2의 계수는 %d이다." % (-c2)), ("x의 계수는 %s이다." % fs(c1), "x의 계수는 %s이다." % fs(-c1)),
          ("상수항은 %d이다." % c0, "상수항은 %d이다." % (-c0)), ("다항식의 차수는 2이다.", "x에 대한 일차식이다.")]
    bad = r.randrange(5)
    ch = [x[1] if i == bad else x[0] for i, x in enumerate(st)]
    return dict(type="mc", prompt="다항식 %s에 대한 설명으로 옳지 않은 것은?" % s, choices=ch, answer=str(bad + 1),
                why="항 %s, x^2의 계수 %d, x의 계수 %s, 상수항 %d, 차수 2." % (s.replace("[[", "").replace("]]", ""), c2, plain(c1), c0), topic="다항식의 용어", level="하")


def q4(r):
    k = r.choice([2, 3, 4, 5])
    T = ["2x - 1", "-[[x/%d]]" % k, "0.5x + %d" % k, "[[x + 1/%d]]" % k, "%d - x" % k, "[[1/%d]]x" % k, "-x + [[1/%d]]" % k, "%dy" % k]
    Fl = ["x^2 + %d" % k, "[[%d/x]] + 1" % k, str(k), "0 × x + %d" % k, "2x^2 - 3x", "x^2 - x", "[[1/x]]"]
    nt = r.randint(2, 4)
    items = r.sample(T, nt) + r.sample(Fl, 6 - nt)
    r.shuffle(items)
    cnt = sum(1 for it in items if it in T)
    ch, a = nmc(r, cnt, [cnt + 1, cnt - 1, cnt + 2], lo=0)
    return dict(type="mc", prompt="다음 중 일차식은 모두 몇 개인가?\n%s" % ",   ".join(items), choices=[c + "개" for c in ch], answer=a,
                why="차수가 1인 다항식: %s → %d개. 분모에 문자가 있는 식, 상수항만 남는 식은 일차식이 아니다." % (", ".join(items[i] for i in range(6) if items[i] in T), cnt),
                topic="일차식", level="하")


def q5(r):
    while True:
        p, q = r.choice([2, 3, 4, 5]), r.choice([-4, -3, -2, 2, 3, 4])
        a, b, c, d = r.randint(-5, 5), r.randint(-6, 6), r.randint(-5, 5), r.randint(-6, 6)
        if 0 in (a, b, c, d):
            continue
        ans = (p * a - q * c, p * b - q * d)
        if ans[0] != 0 and ans[1] != 0:
            break
    sq = "-" if q > 0 else "+"
    expr = "%d(%s) %s %d(%s)" % (p, lin(a, b), sq, abs(q), lin(c, d))
    w = [(p * a - q * c, p * b + q * d), (p * a - q * c, p * b - d * (1 if q > 0 else -1)), (p * a + q * c, p * b + q * d), (p * a - q * c, b - q * d),
         (p * a - q * c + 1, p * b - q * d), (-(p * a - q * c), p * b - q * d)]
    ch, an = linmc(r, ans, w)
    return dict(type="mc", prompt="다음을 간단히 하면?\n%s" % expr, choices=ch, answer=an,
                why="분배법칙으로 괄호를 풀고 동류항끼리 계산: %s." % plin(*ans), topic="일차식의 덧셈과 뺄셈", level="중")


def q6(r):
    while True:
        p, q = r.sample([2, 3, 4, 5, 6], 2)
        a, b, c, d = r.randint(1, 5), r.randint(-6, 6), r.randint(1, 5), r.randint(-6, 6)
        sign = r.choice(["-", "+"])
        A = F(a, p) + (F(-c, q) if sign == "-" else F(c, q))
        B = F(b, p) + (F(-d, q) if sign == "-" else F(d, q))
        if b and d and A != 0 and B != 0 and (A.denominator > 1 or B.denominator > 1):
            break
    def fr(a, b, p):
        return "[[%s/%d]]" % (lin(a, b), p)
    expr = "%s %s %s" % (fr(a, b, p), sign, fr(c, d, q))
    ans = A + B
    wB = F(b, p) + (F(d, q) if sign == "-" else F(-d, q))
    w = [A + wB, F(a - c if sign == "-" else a + c, p * q) + F(b - d if sign == "-" else b + d, p * q), -ans, A - B, ans + 1]
    ch, an = nmc(r, ans, w)
    return dict(type="mc", prompt="%s을(를) 간단히 하면 ax + b일 때, a + b의 값은? (단, a, b는 상수)" % expr, choices=ch, answer=an,
                why="통분하면 %s이므로 a = %s, b = %s, a + b = %s." % (plin(A, B), plain(A), plain(B), plain(ans)), topic="분수 꼴 일차식의 계산", level="중")


def q7(r):
    while True:
        k1, k2, k3 = r.randint(1, 6), r.randint(1, 6), r.randint(1, 6)
        m, n = r.choice([2, 3, 4]), r.choice([-3, -2, -1, 1, 2, 3])
        inner = (k3 - m, m * n)                   # k3x - m(x - n)
        mid = (k2 - inner[0], -inner[1])          # k2x - {inner}
        tot = (k1 - mid[0], -mid[1])              # k1x - [mid]
        if tot[0] != 0 and tot[1] != 0 and len({k1, k2, k3}) == 3:
            break
    expr = "%s - [%s - {%s - %d(%s)}]" % (coef(k1, "x"), coef(k2, "x"), coef(k3, "x"), m, lin(1, -n))
    kind = r.choice(["a + b", "a - b", "ab"])
    f = {"a + b": lambda a, b: a + b, "a - b": lambda a, b: a - b, "ab": lambda a, b: a * b}[kind]
    ans = f(*tot)
    wrong_in = (k3 - m, -m * n)
    wm = (k2 - wrong_in[0], -wrong_in[1]); wt = (k1 - wm[0], -wm[1])
    w = [f(*wt), f(k1 - k2 + k3 - m, m * n), f(tot[0], -tot[1]), f(-tot[0], tot[1]), ans + 1]
    ch, an = nmc(r, ans, w)
    return dict(type="mc", prompt="%s을(를) 간단히 하였더니 ax + b가 되었다. 이때 %s의 값은? (단, a, b는 상수)" % (expr, kind),
                choices=ch, answer=an, why="소괄호 → 중괄호 → 대괄호 순으로 풀면 %s이므로 a = %d, b = %d, %s = %d." % (plin(*tot), tot[0], tot[1], kind, ans),
                topic="괄호가 있는 일차식의 계산", level="중")


def q8(r):
    while True:
        p, q = r.choice([2, 3, 4, 5]), r.choice([2, 3, 4, 5])
        a, b = r.choice([1, 2, 3, 4]), r.choice([1, 2, 3, 4])
        sign = r.choice(["+", "-"])
        x, y = F(1, p), F(-1, q)
        val = F(a) / x + (F(b) / y if sign == "+" else -F(b) / y)
        if p != q and val != 0:
            break
    w = [F(a) / x + (F(b) * q if sign == "+" else -F(b) * q), F(a, p) + (F(b, -q) if sign == "+" else -F(b, -q)), -val, F(a) / x, a * p + b * q + 1]
    ch, an = nmc(r, val, w)
    sx = "[[%d/x]]" % a; sy = "[[%d/y]]" % b
    return dict(type="mc", prompt="x = [[1/%d]], y = -[[1/%d]]일 때, %s %s %s의 값은?" % (p, q, sx, sign, sy), choices=ch, answer=an,
                why="[[%d/x]] = %d ÷ x = %d × %d = %d, [[%d/y]] = %d ÷ (-1/%d) = %d이므로 %s." % (a, a, a, p, a * p, b, b, q, -b * q, plain(val)),
                topic="분수를 대입한 식의 값", level="중")


def stick_svg(rows):
    s, o, cell = 15, 8, 70
    out, x0 = [], o
    for n in (1, 2, 3):
        bx = x0 + (cell - n * s) / 2
        for i in range(n + 1):
            out.append('<line x1="%g" y1="%d" x2="%g" y2="%d"/>' % (bx + i * s, o, bx + i * s, o + rows * s))
        for j in range(rows + 1):
            out.append('<line x1="%g" y1="%d" x2="%g" y2="%d"/>' % (bx, o + j * s, bx + n * s, o + j * s))
        out.append('<text x="%g" y="%d" font-size="11" stroke="none" fill="#000" text-anchor="middle">[%d단계]</text>' % (x0 + cell / 2, o + rows * s + 16, n))
        x0 += cell
    W, H = x0, o + rows * s + 22
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><g stroke="#000" stroke-width="2">%s</g></svg>' % (W, H, W, H, "".join(out))


def q9(r):
    rows = r.choice([1, 2])
    k = r.randint(12, 40)
    f = (lambda n: 3 * n + 1) if rows == 1 else (lambda n: 5 * n + 2)
    brute = lambda n: (rows + 1) * n + rows * (n + 1)      # 가로 + 세로 성냥개비
    assert all(f(n) == brute(n) for n in range(1, 50))
    ans = f(k)
    w = [4 * k * rows, 3 * k * rows + 1, f(k - 1), f(k + 1), ans - 1, (3 * k + 1) * rows]
    ch, an = nmc(r, ans, w, lo=0)
    shape = "한 줄로" if rows == 1 else "두 줄로"
    return dict(type="mc", prompt="다음 그림과 같이 성냥개비로 정사각형을 %s 이어 붙여 [1단계], [2단계], [3단계], …의 모양을 만들고 있다. [%d단계]의 모양을 만드는 데 필요한 성냥개비는 모두 몇 개인가?" % (shape, k),
                figure=stick_svg(rows), choices=[c + "개" for c in ch], answer=an,
                why="[n단계]에 필요한 성냥개비는 %s개이므로 n = %d을(를) 대입하면 %d개." % ("3n + 1" if rows == 1 else "5n + 2", k, ans), topic="문자를 사용한 식(규칙)", level="상")


def q10(r):
    while True:
        a, b, c, d = r.randint(-6, 6), r.randint(-7, 7), r.randint(-6, 6), r.randint(-7, 7)
        if 0 in (a, b, c, d):
            continue
        kind = r.choice(["더해야", "빼야"])
        if kind == "더해야":
            A = (c + a, d + b); ans = (A[0] + a, A[1] + b)
        else:
            A = (c - a, d - b); ans = (A[0] - a, A[1] - b)
        if ans[0] != 0 and ans[1] != 0 and A[0] != 0 and A[1] != 0:
            break
    w = [A, (c, d), (ans[0], A[1]), (A[0], ans[1]), (-ans[0], -ans[1]), (ans[0] + 1, ans[1])]
    ch, an = linmc(r, ans, w)
    return dict(type="mc", prompt="어떤 다항식에 %s을(를) %s 할 것을 잘못하여 %s 결과가 %s이(가) 되었다. 바르게 계산한 식은?" % (lin(a, b), kind, "뺐더니" if kind == "더해야" else "더했더니", lin(c, d)),
                choices=ch, answer=an, why="어떤 다항식은 %s. 바르게 계산하면 %s." % (plin(*A), plin(*ans)), topic="바르게 계산한 식", level="상")


def q11(r):
    while True:
        A = (r.choice([-4, -3, -2, 2, 3, 4]), r.randint(-6, 6))
        B = (r.choice([-4, -3, -2, -1, 1, 2, 3, 4]), r.randint(-6, 6))
        p, q = r.choice([2, 3, 4]), r.choice([2, 3])
        # p A - { B - q(A - B) } = (p + q)A - (1 + q)B
        ca, cb = p + q, -(1 + q)
        ans = (ca * A[0] + cb * B[0], ca * A[1] + cb * B[1])
        if A[1] and B[1] and ans[0] and ans[1]:
            break
    wca, wcb = p - q, q - 1
    w = [(wca * A[0] + wcb * B[0], wca * A[1] + wcb * B[1]), ((p + q) * A[0] + (q - 1) * B[0], (p + q) * A[1] + (q - 1) * B[1]),
         (ca * A[0] - cb * B[0], ca * A[1] - cb * B[1]), (ans[0], -ans[1]), (ans[0] + 1, ans[1] - 1)]
    ch, an = linmc(r, ans, w)
    return dict(type="mc", prompt="A = %s, B = %s일 때, %dA - {B - %d(A - B)}를 x에 대한 식으로 간단히 하면?" % (lin(*A), lin(*B), p, q), choices=ch, answer=an,
                why="먼저 정리하면 %dA - {B - %dA + %dB} = %dA - %dB. 대입하면 %s." % (p, q, q, p + q, 1 + q, plin(*ans)), topic="식의 대입", level="상")


def rect_svg(kind):
    W, H, o = 170, 90, 14
    bx = 70
    A, B, C, D = (o, o), (o, o + H), (o + W, o + H), (o + W, o)
    Pp = (o + bx, o + H)
    if kind == "APCD":
        poly = [A, Pp, C, D]
    else:
        poly = [A, Pp, C]
    sh = '<polygon points="%s" fill="#d9d9d9" stroke="none"/>' % " ".join("%d,%d" % p for p in poly)
    lines = '<g stroke="#000" stroke-width="1.2" fill="none"><rect x="%d" y="%d" width="%d" height="%d"/><line x1="%d" y1="%d" x2="%d" y2="%d"/>%s</g>' % (
        o, o, W, H, A[0], A[1], Pp[0], Pp[1], '<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (A[0], A[1], C[0], C[1]) if kind == "APC" else "")
    t = lambda x, y, s: '<text x="%d" y="%d" font-size="11">%s</text>' % (x, y, s)
    txt = t(A[0] - 12, A[1] + 2, "A") + t(B[0] - 12, B[1] + 10, "B") + t(C[0] + 3, C[1] + 10, "C") + t(D[0] + 3, D[1] + 2, "D") + t(Pp[0] - 3, Pp[1] + 12, "P")
    txt += t(o + bx / 2 - 12, o + H + 24, "x cm")
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s%s%s</svg>' % (W + 2 * o + 14, H + o + 30, W + 2 * o + 14, H + o + 30, sh, lines, txt)


def q12(r):
    w = r.choice([8, 10, 12, 14, 16, 20])
    h = r.choice([4, 6, 8, 10])
    kind = r.choice(["APCD", "APC"])
    if kind == "APCD":
        ans = (F(-h, 2), F(w * h)); name = "사각형 APCD"
    else:
        ans = (F(-h, 2), F(w * h, 2)); name = "삼각형 APC"
    for x in range(0, w + 1):                       # 넓이 공식을 좌표로 한 번 더 확인
        pts = [(0, h), (x, 0), (w, 0), (w, h)] if kind == "APCD" else [(0, h), (x, 0), (w, 0)]
        area = abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / F(2)
        assert area == ans[0] * x + ans[1]
    wr = [(F(-h), F(w * h)), (F(h, 2), F(w * h)), (F(-h, 2), F(w * h, 2)) if kind == "APCD" else (F(-h, 2), F(w * h)), (F(h, 2), F(w * h, 2)), (F(-h), F(w * h, 2))]
    ch, an = linmc(r, ans, wr)
    return dict(type="mc", prompt="다음 그림과 같이 가로의 길이가 %d cm, 세로의 길이가 %d cm인 직사각형 ABCD에서 점 P는 변 BC 위의 점이고 BP = x cm이다. 색칠한 %s의 넓이를 x를 사용한 식으로 나타내면? (단, 0 < x < %d)" % (w, h, name, w),
                figure=rect_svg(kind), choices=ch, answer=an,
                why="삼각형 ABP의 넓이는 1/2 × x × %d = %s이고, %s = %s − (삼각형 ABP)이므로 %s." % (h, plin(F(h, 2), 0), name, "직사각형 ABCD" if kind == "APCD" else "삼각형 ABC", plin(*ans)), topic="도형과 문자식", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        x = F(r.choice([-1, 1]), r.choice([2, 3]))
        y = F(r.choice([-1, 1]) * r.choice([1, 2]), r.choice([3, 5, 2]))
        a, b, c = r.choice([2, 4, 6, 8, 9]), r.choice([-6, -4, -3, 3, 4, 6]), r.choice([-5, -3, 2, 3, 5])
        val = a * x * x + b * x * y + c * y
        if x.denominator != y.denominator or abs(y) != abs(x):
            break
    expr = "%dx^2 %s %dxy %s %dy" % (a, "+" if b > 0 else "-", abs(b), "+" if c > 0 else "-", abs(c))
    return dict(type="short", prompt="x = %s, y = %s일 때, %s의 값을 구하시오." % (fs(x), fs(y), expr), answer=plain(val), accept=[plain(val), fs(val)],
                why="%d × (%s)^2 + (%d) × (%s) × (%s) + (%d) × (%s) = %s." % (a, plain(x), b, plain(x), plain(y), c, plain(y), plain(val)), topic="식의 값", level="중")


def s14(r):
    while True:
        A = (F(r.choice([-5, -3, -2, 2, 3, 5])), F(r.randint(-8, 8)))
        B = (F(r.choice([-4, -3, -1, 1, 3, 4])), F(r.randint(-8, 8)))
        p, q = r.choice([3, 4, 5]), r.choice([2, 3])
        if p == q or A[1] == 0 or B[1] == 0:
            continue
        ca, cb = p - q, q                                   # pA - q(A - B)
        ans = (ca * A[0] + cb * B[0], ca * A[1] + cb * B[1])
        if ans[0] != 0 and ans[1] != 0:
            break
    sA = "%s" % ("A" if ca == 1 else "%dA" % ca)
    prompt = "A = %s, B = %s일 때, %dA - %d(A - B)를 x에 대한 일차식으로 간단히 나타내시오. (풀이 과정을 쓰시오.)" % (lin(*A), lin(*B), p, q)
    return dict(type="essay", prompt=prompt, answer=plin(*ans), h=48,
                model="%dA - %d(A - B) = %dA - %dA + %dB = %s + %dB. A, B를 대입하면 %s(%s) + %d(%s) = %s."
                      % (p, q, p, q, q, sA, q, "" if ca == 1 else str(ca), plin(*A), q, plin(*B), plin(*ans)),
                keyPoints=["식을 먼저 정리: %s + %dB" % (sA, q), "대입", plin(*ans)],
                rubric=[{"text": "주어진 식을 %s + %dB로 정리함" % (sA, q), "points": 3}, {"text": "A, B를 대입하여 괄호를 풂", "points": 2},
                        {"text": "답 %s" % plin(*ans), "points": 3}],
                topic="식의 대입과 계산", level="중상")


def dot_svg(shape):
    out, o, s = [], 10, 16
    if shape == "정사각형":
        n = 4
        for i in range(n):
            for j in range(n):
                if i in (0, n - 1) or j in (0, n - 1):
                    out.append('<circle cx="%d" cy="%d" r="5" fill="#000"/>' % (o + i * s + 5, o + j * s + 5))
        W, H = o * 2 + (n - 1) * s + 10, o * 2 + (n - 1) * s + 10
    else:
        n = 4
        for row in range(n):
            for k in range(row + 1):
                if row == n - 1 or k in (0, row):
                    out.append('<circle cx="%d" cy="%d" r="5" fill="#000"/>' % (o + 5 + (n - 1 - row) * s / 2 + k * s, o + 5 + row * s * 0.87))
        W, H = o * 2 + (n - 1) * s + 10, int(o * 2 + (n - 1) * s * 0.87 + 10)
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H, W, H, "".join(out))


def s15(r):
    shape = r.choice(["정사각형", "정삼각형"])
    m = 4 if shape == "정사각형" else 3
    k = r.randint(15, 60)
    def brute(n):
        if m == 4:
            return sum(1 for i in range(n) for j in range(n) if i in (0, n - 1) or j in (0, n - 1))
        return sum(1 for row in range(n) for kk in range(row + 1) if row == n - 1 or kk in (0, row))
    assert all(brute(n) == m * n - m for n in range(2, 30))
    ans = m * k - m
    prompt = ("다음 그림은 한 변에 바둑돌을 4개씩 놓아 %s 모양을 만든 것이다. 이와 같이 한 변에 바둑돌을 n개씩 놓아 %s 모양을 만들 때, 다음 물음에 답하시오. (단, n ≥ 2이고, 꼭짓점에도 바둑돌을 놓는다.) (풀이 과정을 쓰시오.)\n"
              "(1) 필요한 바둑돌의 개수를 n을 사용한 식으로 나타내시오.\n(2) 한 변에 바둑돌을 %d개씩 놓을 때, 필요한 바둑돌의 개수를 구하시오.") % (shape, shape, k)
    return dict(type="essay", prompt=prompt, figure=dot_svg(shape), answer="(1) %dn - %d (2) %d개" % (m, m, ans), h=56,
                model="(1) 한 변에 n개씩 %d변이면 %dn개이지만, 꼭짓점 %d개의 바둑돌은 두 번씩 세었으므로 (%dn - %d)개. (2) n = %d을(를) 대입하면 %d × %d - %d = %d(개)."
                      % (m, m, m, m, m, k, m, k, m, ans),
                keyPoints=["꼭짓점의 바둑돌은 두 번 셈", "%dn - %d" % (m, m), "%d개" % ans],
                rubric=[{"text": "꼭짓점의 바둑돌이 두 번 세어짐을 설명", "points": 3}, {"text": "(1) %dn - %d" % (m, m), "points": 3},
                        {"text": "n = %d을(를) 대입함" % k, "points": 2}, {"text": "(2) %d개" % ans, "points": 2}],
                topic="규칙을 문자로 나타내기", level="상")


def s16(r):
    while True:
        a = r.choice([10, 12, 15, 16, 18, 20, 24, 25])
        b = r.choice([2, 3, 4, 5])
        c = r.choice([5, 6, 8, 10])
        k = r.randint(6, 20)
        if b < a // 3:
            break
    L = lambda n: a * n - b * (n - 1)
    def brute(n):                              # 실제로 종이를 붙인 구간의 합집합 길이
        segs = [(i * (a - b), i * (a - b) + a) for i in range(n)]
        return max(e for _, e in segs) - min(s for s, _ in segs)
    assert all(brute(n) == L(n) for n in range(1, 30))
    coefL = (a - b, b)
    area = c * L(k)
    prompt = ("가로의 길이가 %d cm, 세로의 길이가 %d cm인 직사각형 모양의 종이 n장을 오른쪽으로 %d cm씩 겹치도록 한 줄로 이어 붙여 직사각형을 만들려고 한다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 만든 직사각형의 가로의 길이를 n을 사용한 식으로 간단히 나타내시오.\n(2) 만든 직사각형의 넓이를 n을 사용한 식으로 간단히 나타내고, n = %d일 때의 넓이를 구하시오.") % (a, c, b, k)
    return dict(type="essay", prompt=prompt, answer="(1) (%s) cm (2) (%s) cm^2, %d cm^2" % (plin(*coefL, v="n"), plin(c * coefL[0], c * coefL[1], v="n"), area), h=70,
                model="(1) 종이 n장의 가로 길이의 합은 %dn cm이고, 겹친 부분은 (n - 1)군데이므로 %dn - %d(n - 1) = %s (cm). (2) 넓이는 %d(%s) = %s (cm^2). n = %d을(를) 대입하면 %d × %d + %d = %d (cm^2)."
                      % (a, a, b, plin(*coefL, v="n"), c, plin(*coefL, v="n"), plin(c * coefL[0], c * coefL[1], v="n"), k, c * coefL[0], k, c * coefL[1], area),
                keyPoints=["겹친 부분 (n - 1)군데", plin(*coefL, v="n"), plin(c * coefL[0], c * coefL[1], v="n"), "%d cm^2" % area],
                rubric=[{"text": "겹친 부분이 (n - 1)군데임을 앎", "points": 3}, {"text": "(1) 가로의 길이 (%s) cm" % plin(*coefL, v="n"), "points": 4},
                        {"text": "넓이 (%s) cm^2" % plin(c * coefL[0], c * coefL[1], v="n"), "points": 4}, {"text": "n = %d일 때 넓이 %d cm^2" % (k, area), "points": 3}],
                topic="문자를 사용한 식의 활용", level="최상")


if __name__ == "__main__":
    run(META, [J(g) for g in (q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16)])
