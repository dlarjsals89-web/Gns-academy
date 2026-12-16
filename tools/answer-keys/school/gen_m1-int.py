#!/usr/bin/env python3
"""중1-02 정수와 유리수 (m1-int) ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 6)."""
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
        a = "(%s)" % a if _re.search(r"[ +-]", a.lstrip("-")) else a
        b = "(%s)" % b if _re.search(r"[ +-]", b) else b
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

META = dict(unit="m1-int", tag="중1-02", title="정수와 유리수", grade="중1")
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def P(x):
    """괄호로 싼 부호 있는 수: (+3), (-[[2/3]])"""
    x = F(x)
    return "(%s%s)" % ("+" if x > 0 else "", fs(x)) if x != 0 else "0"


def N(x):
    """음수면 괄호: 3, (-2)"""
    x = F(x)
    return "(%s)" % fs(x) if x < 0 else fs(x)


def dec(x):
    x = F(x)
    assert (x * 10).denominator == 1
    s = "%.1f" % float(abs(x))
    return ("-" if x < 0 else "") + s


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


def bogi(r, cands):
    """cands: [(문장, 참거짓)] 3개 → ㄱㄴㄷ 보기 문항"""
    key = ", ".join("ㄱㄴㄷ"[i] for i, (_, t) in enumerate(cands) if t)
    assert key
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return opts, str(opts.index(key) + 1), {"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], c[0]) for i, c in enumerate(cands)]}


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        pool = []
        for _ in range(7):
            t = r.choice(["pi", "ni", "fi", "fr", "dc", "zero"])
            if t == "pi":
                v = r.randint(1, 9); pool.append(("+%d" % v if r.random() < 0.5 else str(v), F(v)))
            elif t == "ni":
                v = -r.randint(1, 9); pool.append((str(v), F(v)))
            elif t == "fi":
                q = r.choice([2, 3, 4]); k = r.choice([-3, -2, 2, 3]); pool.append((("-" if k < 0 else "") + "[[%d/%d]]" % (abs(k) * q, q), F(k)))
            elif t == "fr":
                v = F(r.choice([-1, 1]) * r.randint(1, 9), r.choice([2, 3, 4, 5, 7]))
                if v.denominator == 1:
                    continue
                pool.append((fs(v), v))
            elif t == "dc":
                v = F(r.choice([-1, 1]) * r.choice([3, 5, 12, 17, 25, 4]), 10); pool.append((dec(v), v))
            else:
                pool.append(("0", F(0)))
        if len(set(p[0] for p in pool)) == 7:
            break
    kind = r.choice(["정수가 아닌 유리수", "정수", "음의 정수", "자연수가 아닌 정수"])
    test = {"정수가 아닌 유리수": lambda v: v.denominator != 1, "정수": lambda v: v.denominator == 1,
            "음의 정수": lambda v: v.denominator == 1 and v < 0, "자연수가 아닌 정수": lambda v: v.denominator == 1 and v <= 0}[kind]
    cnt = sum(1 for _, v in pool if test(v))
    ch, a = nmc(r, cnt, [cnt + 1, cnt - 1, cnt + 2, cnt - 2, cnt + 3], lo=-1)
    return dict(type="mc", prompt="다음 수 중에서 %s의 개수는?\n%s" % (kind, ",   ".join(p[0] for p in pool)), choices=[c + "개" for c in ch], answer=a,
                why="%s: %s → %d개." % (kind, ", ".join(p[0] for p in pool if test(p[1])) or "없음", cnt), topic="정수와 유리수의 분류", level="하")


def q2(r):
    b = r.choice([F(r.randint(2, 6)), F(2 * r.randint(2, 6) + 1, 2), F(r.choice([23, 27, 31, 36, 42]), 10), F(r.choice([10, 11, 13, 14]), 3)])
    kind = r.choice(["이하", "미만"])
    cnt = sum(1 for x in range(-20, 21) if (abs(x) <= b if kind == "이하" else abs(x) < b))
    bs = dec(b) if (b * 10).denominator == 1 and b.denominator != 1 and r.random() < 0.5 else fs(b)
    ch, a = nmc(r, cnt, [cnt - 1, cnt + 1, cnt - 2, cnt + 2, cnt // 2], lo=0)
    return dict(type="mc", prompt="절댓값이 %s %s인 정수는 모두 몇 개인가?" % (bs, kind), choices=[c + "개" for c in ch], answer=a,
                why="절댓값이 %s %s인 정수는 0과 ±1, ±2, … 이므로 %d개." % (bs, kind, cnt), topic="절댓값", level="하")


def q3(r):
    vals = [F(-2, 3), F(-3, 4), F(-7, 10), F(1, 2), F(-3, 2), F(5, 4), F(-5, 3), F(2, 5), F(-1, 3), F(-4, 5), F(3, 7), F(-6, 5), F(-1, 1), F(-9, 4), F(7, 3)]
    def show(v):
        if (v * 10).denominator == 1 and v.denominator != 1 and r.random() < 0.4:
            return dec(v)
        return fs(v)
    while True:
        comps = []
        for _ in range(12):
            a, b = r.sample(vals, 2)
            kind = r.choice(["v", "v", "abs"])
            if kind == "v":
                true_s = "%s %s %s" % (show(a), "<" if a < b else ">", show(b))
                false_s = "%s %s %s" % (show(a), ">" if a < b else "<", show(b))
                if a == b:
                    continue
            else:
                if abs(a) == abs(b):
                    continue
                true_s = "|%s| %s |%s|" % (show(a), "<" if abs(a) < abs(b) else ">", show(b))
                false_s = "|%s| %s |%s|" % (show(a), ">" if abs(a) < abs(b) else "<", show(b))
            comps.append((true_s, false_s, kind == "abs" or a * b > 0))
        comps.sort(key=lambda c: not c[2])
        ts = [c[0] for c in comps]; fsx = [c[1] for c in comps]
        if comps[0][2] and len(set(fsx)) >= 5:
            break
    ans = ts[0]
    wrong = [f for f in fsx[1:] if f != comps[0][1]]
    ch, an = strmc(r, ans, wrong)
    return dict(type="mc", prompt="다음 중 두 수의 대소 관계가 옳은 것은?", choices=ch, answer=an,
                why="음수끼리는 절댓값이 큰 수가 작다. 분모를 통분하여 비교하면 '%s'만 옳다." % ans, topic="수의 대소 관계", level="하")


def q4(r):
    while True:
        ds = r.sample([2, 3, 4, 6, 5], 3)
        xs = [F(r.choice([-1, 1]) * r.randint(1, 7), d) for d in ds]
        ops = [r.choice(["+", "-"]) for _ in range(2)]
        if all(x.denominator > 1 for x in xs) and "-" in ops and any(x < 0 for x in xs[1:]):
            break
    v = xs[0]
    w1 = xs[0]
    for op, x in zip(ops, xs[1:]):
        v = v + x if op == "+" else v - x
        w1 = w1 + x if op == "+" else w1 - abs(x)           # 빼기에서 부호를 그대로 둔 실수
    expr = P(xs[0]) + "".join(" %s %s" % (op, P(x)) for op, x in zip(ops, xs[1:]))
    ch, a = nmc(r, v, [w1, -v, v + 1, v - 1, sum(xs)])
    return dict(type="mc", prompt="다음을 계산하면?\n%s" % expr, choices=ch, answer=a,
                why="빼기는 빼는 수의 부호를 바꾸어 더한다. 통분하여 계산하면 %s." % plain(v), topic="유리수의 덧셈과 뺄셈", level="하")


def q5(r):
    while True:
        a = r.choice([2, 3])
        n1 = r.choice([2, 3]) if a == 2 else 2
        b = F(r.choice([1, 2, 3]), r.choice([2, 3]))
        if b.denominator == 1:
            continue
        n2 = r.choice([2, 3])
        c = r.choice([2, 3, 4, 6])
        n3 = r.choice([2, 3])
        t1 = F(-(a ** n1))                     # -a^n
        t2 = (-b) ** n2
        t3 = F((-c) ** n3) if r.random() < 0.5 else F(-c)
        s3 = "(-%d)^%d" % (c, n3) if t3 != -c or c == 1 else "(-%d)" % c
        if t3 == -c:
            s3 = "(-%d)" % c
        val = t1 * t2 / t3
        if abs(val.numerator) <= 200 and val.denominator <= 30:
            break
    wrong_t1 = F((-a) ** n1)
    w = [wrong_t1 * t2 / t3, -val, t1 * (-t2) / t3, val * 2, val / 2]
    ch, an = nmc(r, val, w)
    expr = "-%d^%d × (-%s)^%d ÷ %s" % (a, n1, fs(b), n2, s3)
    return dict(type="mc", prompt="다음을 계산하면?\n%s" % expr, choices=ch, answer=an,
                why="-%d^%d = %d (괄호가 없으므로 %d^%d에만 거듭제곱), (-%s)^%d = %s, %s = %s. 계산하면 %s." % (a, n1, t1, a, n1, plain(b), n2, plain(t2), s3, plain(t3), plain(val)),
                topic="거듭제곱과 곱셈·나눗셈", level="중")


def q6(r):
    while True:
        A = r.randint(-9, 9)
        p = r.choice([2, 3]); n = 2 if p == 3 else r.choice([2, 3])
        B = (-p) ** n
        C, D = r.randint(-8, 8), r.randint(-8, 8)
        E = r.choice([-3, -2, 2, 3, 4])
        G = r.choice([-4, -3, -2, 2, 3, 4, 6])
        inner = B + (C - D) * E
        if A == 0 or C == 0 or D == 0 or inner == 0 or inner % G or C - D == 0:
            continue
        val = F(A) - F(inner, G)
        lr = F(A) - (B + (C - D)) * E / F(G)          # 곱셈을 먼저 안 한 실수
        if abs(val) <= 40:
            break
    expr = "%s - {%s + (%s - %s) × %s} ÷ %s" % (N(A), "(-%d)^%d" % (p, n), N(C), N(D), N(E), N(G))
    ch, an = nmc(r, val, [lr, -val, F(A) + F(inner, G), val + 2, val - 2])
    return dict(type="mc", prompt="다음을 계산하면?\n%s" % expr, choices=ch, answer=an,
                why="(-%d)^%d = %d, 소괄호 → 중괄호 순으로 계산: { } = %d, %d ÷ %s = %s, %s - (%s) = %s." % (p, n, B, inner, inner, N(G), plain(F(inner, G)), N(A), plain(F(inner, G)), plain(val)),
                topic="혼합 계산", level="중")


def q7(r):
    while True:
        a = F(r.choice([-1, 1]) * r.choice([15, 25, 12, 4, 6, 8]), 10)
        whole, num, den = r.randint(1, 3), r.randint(1, 4), r.choice([3, 4, 5])
        if gcd(num, den) != 1 or num >= den:
            continue
        b = F(r.choice([-1, 1])) * (whole + F(num, den))
        if a.denominator > 1 and a != b:
            break
    bs = ("-" if b < 0 else "") + "%d[[%d/%d]]" % (whole, num, den)
    A, B = 1 / a, 1 / b
    kind = r.choice(["A × B", "A ÷ B", "A + B"])
    val = {"A × B": A * B, "A ÷ B": A / B, "A + B": A + B}[kind]
    wa, wb = -A, -B
    wrong = [{"A × B": wa * B, "A ÷ B": wa / B, "A + B": wa + B}[kind], {"A × B": a * b, "A ÷ B": a / b, "A + B": a + b}[kind], -val,
             {"A × B": A * wb, "A ÷ B": A / wb, "A + B": A + wb}[kind], val + 1]
    ch, an = nmc(r, val, wrong)
    return dict(type="mc", prompt="%s의 역수를 A, %s의 역수를 B라 할 때, %s의 값은?" % (dec(a), bs, kind), choices=ch, answer=an,
                why="%s = %s이므로 A = %s, %s = %s이므로 B = %s. %s = %s." % (dec(a), plain(a), plain(A), bs.replace("[[", " ").replace("]]", ""), plain(b), plain(B), kind, plain(val)),
                topic="역수와 나눗셈", level="중")


def q8(r):
    while True:
        a = F(-r.randint(5, 25), r.choice([2, 3, 4]))
        b = F(r.randint(3, 25), r.choice([2, 3, 4, 5]))
        if a.denominator > 1 and b.denominator > 1:
            break
    ints = [x for x in range(-30, 31) if a < x < b]
    kind = r.choice(["개수", "개수", "합"])
    ans = len(ints) if kind == "개수" else sum(ints)
    if kind == "개수":
        w = [ans + 1, ans - 1, ans + 2, ans - 2, ans + 3]
        prompt = "수직선 위에서 %s과(와) %s을(를) 나타내는 두 점 사이에 있는 정수는 모두 몇 개인가?" % (fs(a), fs(b))
    else:
        w = [ans + ints[0] - 1, ans - ints[-1], ans + ints[-1] + 1, -ans, ans + 1]
        prompt = "수직선 위에서 %s과(와) %s을(를) 나타내는 두 점 사이에 있는 모든 정수의 합은?" % (fs(a), fs(b))
    ch, an = nmc(r, ans, w, lo=0 if kind == "개수" else None)
    return dict(type="mc", prompt=prompt, choices=[c + "개" for c in ch] if kind == "개수" else ch, answer=an,
                why="%s보다 크고 %s보다 작은 정수는 %d부터 %d까지 → %s %d." % (plain(a), plain(b), ints[0], ints[-1], kind, ans), topic="수직선과 정수", level="중")


def q9(r):
    conds = {"a × b < 0": lambda a, b: a * b < 0, "a × b > 0": lambda a, b: a * b > 0, "a < b": lambda a, b: a < b, "a > b": lambda a, b: a > b,
             "a + b < 0": lambda a, b: a + b < 0, "a + b > 0": lambda a, b: a + b > 0}
    while True:
        m, n = r.sample(range(2, 10), 2)
        cn = r.choice(list(conds))
        ask = r.choice(["a - b", "a + b", "b - a"])
        f = {"a - b": lambda a, b: a - b, "a + b": lambda a, b: a + b, "b - a": lambda a, b: b - a}[ask]
        pairs = [(a, b) for a in (m, -m) for b in (n, -n) if conds[cn](a, b)]
        vals = sorted(set(f(a, b) for a, b in pairs))
        if len(vals) >= 2:
            break
    kind = r.choice(["가장 큰 값", "가장 작은 값"])
    ans = vals[-1] if kind == "가장 큰 값" else vals[0]
    allv = sorted(set(f(a, b) for a in (m, -m) for b in (n, -n)))
    ch, an = nmc(r, ans, [v for v in allv if v != ans] + [-ans, m + n, m - n])
    return dict(type="mc", prompt="두 정수 a, b에 대하여 |a| = %d, |b| = %d이고 %s일 때, %s의 값 중 %s은?" % (m, n, cn, ask, kind), choices=ch, answer=an,
                why="a = ±%d, b = ±%d 중 %s를 만족시키는 경우: %s → %s의 값 %s 중 %s %d." % (m, n, cn, ", ".join("(%d, %d)" % p for p in pairs), ask, ", ".join(map(str, vals)), kind, ans),
                topic="절댓값과 부호", level="상")


def q10(r):
    samp = [F(x, 2) for x in range(-10, 11) if x]
    conds = [("a > 0, b < 0, |a| > |b|", lambda a, b: a > 0 > b and abs(a) > abs(b)), ("a > 0, b < 0, |a| < |b|", lambda a, b: a > 0 > b and abs(a) < abs(b)),
             ("a < 0, b > 0, |a| > |b|", lambda a, b: a < 0 < b and abs(a) > abs(b)), ("a < 0, b < 0, a < b", lambda a, b: a < b < 0)]
    stm = [("a + b > 0", lambda a, b: a + b > 0), ("a + b < 0", lambda a, b: a + b < 0), ("a - b > 0", lambda a, b: a - b > 0),
           ("a × b < 0", lambda a, b: a * b < 0), ("a × b > 0", lambda a, b: a * b > 0), ("a ÷ b < -1", lambda a, b: a / b < -1),
           ("a^2 > b^2", lambda a, b: a * a > b * b), ("-a < b", lambda a, b: -a < b), ("|a| - |b| < 0", lambda a, b: abs(a) - abs(b) < 0),
           ("b - a < 0", lambda a, b: b - a < 0), ("a ÷ b > 0", lambda a, b: a / b > 0)]
    while True:
        cs, cf = r.choice(conds)
        prs = [(a, b) for a in samp for b in samp if cf(a, b)]
        det = []
        for s, f in stm:
            t = {f(a, b) for a, b in prs}
            if len(t) == 1:
                det.append((s, t.pop()))
        pick = r.sample(det, 3)
        if any(t for _, t in pick) and not all(t for _, t in pick) or r.random() < 0.15 and all(t for _, t in pick):
            break
    opts, a, box = bogi(r, pick)
    return dict(type="mc", prompt="두 유리수 a, b에 대하여 %s일 때, 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % cs, box=box, choices=opts, answer=a,
                why="조건에 맞는 수(예: a = %s, b = %s)를 넣어 확인하고, 부호와 절댓값으로 판단한다. 옳은 것: %s." % (plain(prs[0][0]), plain(prs[0][1]), opts[int(a) - 1]),
                topic="부호와 절댓값의 판단", level="상")


OPS = [("a × b - (a - b)", lambda a, b: a * b - (a - b)), ("(a - b) × b", lambda a, b: (a - b) * b), ("a × b + a + b", lambda a, b: a * b + a + b),
       ("a^2 - a × b", lambda a, b: a * a - a * b), ("(a + b) × a - b", lambda a, b: (a + b) * a - b)]


def q11(r):
    while True:
        name, f = r.choice(OPS)
        x, y, z = r.randint(-4, 4), r.randint(-4, 4), r.randint(-3, 3)
        if 0 in (x, y, z):
            continue
        t = f(x, y); val = f(t, z)
        if abs(val) <= 60 and t != 0:
            break
    w = [f(x, f(y, z)), f(z, t), -val, val + 2, val - 2]
    ch, an = nmc(r, val, w)
    return dict(type="mc", prompt="두 수 a, b에 대하여 a ◎ b = %s라 할 때, (%s ◎ %s) ◎ %s의 값은?" % (name, N(x), N(y), N(z)), choices=ch, answer=an,
                why="%s ◎ %s = %d, %s ◎ %s = %d." % (N(x), N(y), t, N(t), N(z), val), topic="새로운 연산과 사칙계산", level="상")


def q12(r):
    pool = [("a × b < 0", lambda a, b, c: a * b < 0), ("a × b > 0", lambda a, b, c: a * b > 0), ("a - b > 0", lambda a, b, c: a - b > 0),
            ("a - b < 0", lambda a, b, c: a - b < 0), ("b ÷ c < 0", lambda a, b, c: F(b, c) < 0), ("b ÷ c > 0", lambda a, b, c: F(b, c) > 0),
            ("a + c < 0", lambda a, b, c: a + c < 0), ("a + c > 0", lambda a, b, c: a + c > 0), ("a × c > 0", lambda a, b, c: a * c > 0),
            ("b - c < 0", lambda a, b, c: b - c < 0)]
    mags = [1, 2, 3]
    signs = list(itertools.product([1, -1], repeat=3))
    while True:
        cs = r.sample(pool, 3)
        poss = [s for s in signs if any(all(f(s[0] * p, s[1] * q, s[2] * t) for _, f in cs) for p in mags for q in mags for t in mags)]
        if len(poss) == 1:
            break
    def txt(s):
        return "a %s 0, b %s 0, c %s 0" % tuple(">" if x > 0 else "<" for x in s)
    ans = txt(poss[0])
    ch, an = strmc(r, ans, [txt(s) for s in shuffled(r, signs) if s != poss[0]])
    return dict(type="mc", prompt="세 수 a, b, c에 대하여 %s일 때, 다음 중 옳은 것은?" % ", ".join(c[0] for c in cs), choices=ch, answer=an,
                why="곱·나눗셈의 부호로 같은 부호/다른 부호를 정하고, 덧셈·뺄셈 조건으로 부호를 정한다: %s." % ans, topic="수의 부호 추론", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a = F(-r.randint(3, 20), r.choice([2, 3, 4]))
        b = F(r.randint(1, 20), r.choice([2, 3, 4, 6]))
        m = (a + b) / 2
        if a.denominator > 1 and b.denominator > 1 and m != 0:
            break
    acc = [plain(m), fs(m)]
    if (m * 10).denominator == 1 and m.denominator > 1:
        acc.append(dec(m))
    return dict(type="short", prompt="수직선 위에서 두 수 %s, %s을(를) 나타내는 두 점으로부터 같은 거리에 있는 점이 나타내는 수를 구하시오." % (fs(a), fs(b)),
                answer=plain(m), accept=acc, why="두 점의 한가운데: (%s + %s) ÷ 2 = %s." % (plain(a), plain(b), plain(m)), topic="수직선 위의 거리", level="중")


def s14(r):
    while True:
        x = F(r.choice([-1, 1]) * r.randint(1, 9), r.choice([2, 3, 4]))
        y = F(r.choice([-1, 1]) * r.randint(1, 9), r.choice([2, 3, 6]))
        if x.denominator > 1 and y.denominator > 1 and x != y:
            break
    kind = r.choice(["빼야", "더해야"])
    if kind == "빼야":                               # 어떤 수 - x 를 □ + x 로 잘못 → y
        orig = y - x; right = orig - x; wrong_op = "더했더니"
    else:
        orig = y + x; right = orig + x; wrong_op = "뺐더니"
    prompt = "어떤 수에 %s을(를) %s 할 것을 잘못하여 %s %s이(가) 되었다. 바르게 계산한 답을 구하시오. (풀이 과정을 쓰시오.)" % (P(x), "빼야" if kind == "빼야" else "더해야", wrong_op, fs(y))
    prompt = prompt.replace("어떤 수에 %s을(를) 빼야" % P(x), "어떤 수에서 %s을(를) 빼야" % P(x))
    if kind == "빼야":
        m1 = "어떤 수를 □라 하면 □ + %s = %s, □ = %s - %s = %s." % (P(x), fs(y), fs(y), P(x), plain(orig))
        m2 = "바르게 계산하면 %s - %s = %s." % (N(orig), P(x), plain(right))
    else:
        m1 = "어떤 수를 □라 하면 □ - %s = %s, □ = %s + %s = %s." % (P(x), fs(y), fs(y), P(x), plain(orig))
        m2 = "바르게 계산하면 %s + %s = %s." % (N(orig), P(x), plain(right))
    return dict(type="essay", prompt=prompt, answer=plain(right), h=48, model=m1 + " " + m2,
                keyPoints=["어떤 수 %s" % plain(orig), "바른 계산 %s" % plain(right)],
                rubric=[{"text": "잘못 계산한 식을 세움", "points": 2}, {"text": "어떤 수 %s을(를) 구함" % plain(orig), "points": 3},
                        {"text": "바르게 계산한 답 %s" % plain(right), "points": 3}],
                topic="덧셈과 뺄셈의 관계", level="중상")


def s15(r):
    while True:
        a, b = r.randint(2, 5), r.randint(1, 4)
        n = r.randint(8, 15)
        w = r.randint(2, n - 2)
        base = r.choice([0, 10, 20])
        if a != b:
            break
    A = base + a * w - b * (n - w)
    B = base + a * (n - w) - b * w
    d = A - B
    prompt = ("A, B 두 사람이 가위바위보를 하여 이기면 %d점을 얻고, 지면 %d점을 잃는 놀이를 하였다. 두 사람 모두 %d점에서 시작하여 %d번 가위바위보를 하였고, "
              "비긴 경우는 없었으며 A가 %d번 이겼다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) A의 점수를 구하시오.\n(2) A의 점수에서 B의 점수를 뺀 값을 구하시오.") % (a, b, base, n, w)
    return dict(type="essay", prompt=prompt, answer="(1) %d점 (2) %d" % (A, d), h=60,
                model="(1) A는 %d번 이기고 %d번 졌으므로 %d + (+%d) × %d + (-%d) × %d = %d(점). (2) B는 %d번 이기고 %d번 졌으므로 %d + (+%d) × %d + (-%d) × %d = %d(점). %s - %s = %d."
                      % (w, n - w, base, a, w, b, n - w, A, n - w, w, base, a, n - w, b, w, B, N(A), N(B), d),
                keyPoints=["A: %d승 %d패" % (w, n - w), "A의 점수 %d" % A, "B의 점수 %d" % B, "차 %d" % d],
                rubric=[{"text": "A의 점수를 구하는 식 (+%d) × %d + (-%d) × %d" % (a, w, b, n - w), "points": 3}, {"text": "(1) A의 점수 %d점" % A, "points": 2},
                        {"text": "B의 점수 %d점" % B, "points": 3}, {"text": "(2) %d" % d, "points": 2}],
                topic="정수의 계산 활용", level="상")


def s16(r):
    while True:
        vals = [F(-r.randint(1, 5)), F(-r.randint(1, 7), r.choice([2, 3])), F(r.randint(1, 5), r.choice([2, 3, 4])), F(r.randint(2, 6)), F(-r.randint(1, 3), 4)]
        if len(set(vals)) < 5 or any(v == 0 for v in vals):
            continue
        prods = [(x * y * z, (x, y, z)) for x, y, z in itertools.combinations(vals, 3)]
        M = max(p for p, _ in prods); m = min(p for p, _ in prods)
        if sum(1 for p, _ in prods if p == M) == 1 and sum(1 for p, _ in prods if p == m) == 1 and M > 0 > m and abs(M).denominator <= 12 and abs(m.numerator) <= 200:
            break
    Mt = next(t for p, t in prods if p == M); mt = next(t for p, t in prods if p == m)
    q = M / m
    order = shuffled(r, vals)
    ss = ",   ".join(fs(v) for v in order)
    prompt = ("다음 다섯 개의 수 중에서 서로 다른 세 수를 뽑아 곱한 값 중 가장 큰 값을 M, 가장 작은 값을 m이라 할 때, 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "%s\n(1) M의 값을 구하시오.\n(2) M ÷ m의 값을 구하시오.") % ss
    neg = [v for v in vals if v < 0]
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (plain(M), plain(q)), h=72,
                model="(1) 곱이 가장 크려면 양수이고 절댓값이 커야 한다(음수 0개 또는 2개). %s의 곱 M = %s. (2) 곱이 가장 작으려면 음수이고 절댓값이 커야 한다(음수 1개 또는 3개). %s의 곱 m = %s. M ÷ m = %s ÷ %s = %s."
                      % (", ".join(N(v) for v in Mt), plain(M), ", ".join(N(v) for v in mt), plain(m), N(M), N(m), plain(q)),
                keyPoints=["양수가 되려면 음수가 짝수 개", "M = %s" % plain(M), "m = %s" % plain(m), "M ÷ m = %s" % plain(q)],
                rubric=[{"text": "곱이 양수가 되는 조건(음수의 개수가 짝수)을 이용", "points": 3}, {"text": "(1) M = %s" % plain(M), "points": 4},
                        {"text": "m = %s (세 수 %s)" % (plain(m), ", ".join(N(v) for v in mt)), "points": 4}, {"text": "(2) M ÷ m = %s" % plain(q), "points": 3}],
                topic="곱의 최대·최소", level="최상")


if __name__ == "__main__":
    run(META, [J(g) for g in (q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16)])
