#!/usr/bin/env python3
"""중3-01 제곱근과 실수 — ③ 응용·심화 학교 시험형 20회 생성기 (출제팀 10)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math, re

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


META = dict(unit="m3-sqrt", tag="중3-01", title="제곱근과 실수", grade="중3")
SQF = [2, 3, 5, 6, 7, 10, 11, 13, 14, 15]


# ---------------------------------------------------------------- 도우미
def kp(s):
    """화면 표기 → 정답표(채점용) 표기: √{12} → √12, [[a/b]] → a/b"""
    s = re.sub(r"√\{([0-9a-z]+)\}", r"√\1", s)
    s = re.sub(r"√\{(.+?)\}", r"√(\1)", s)
    s = re.sub(r"\[\[(.+?)/(.+?)\]\]", lambda m: (m.group(1) if re.fullmatch(r"[0-9a-z√]+", m.group(1)) else "(" + m.group(1) + ")") + "/" + m.group(2), s)
    return s


def mcv(r, ans, wrongs, sort=True):
    """보기 = (표기, 값) 쌍. 표기·값 모두 서로 다른 5개, 값 순(또는 섞기). 반환 (보기, 정답번호)"""
    cand = []
    for w in wrongs:
        if all(w[0] != o[0] and abs(float(w[1]) - float(o[1])) > 1e-9 for o in [ans] + cand):
            cand.append(w)
    if sort:      # 정답 자리(①~⑤)를 먼저 고르게 뽑고, 정답보다 작은 오답 t개 + 큰 오답 4 − t개를 앞에서부터 고른다
        lows = [w for w in cand if float(w[1]) < float(ans[1])]; highs = [w for w in cand if float(w[1]) > float(ans[1])]
        t = r.randrange(5)
        t = max(min(t, len(lows)), 4 - len(highs))
        opts = [ans] + lows[:t] + highs[:4 - t]
    else:
        opts = [ans] + cand[:4]
    assert len(opts) == 5, (ans, wrongs)
    if sort:
        opts.sort(key=lambda o: float(o[1]))
    else:
        r.shuffle(opts)
    sh = [o[0] for o in opts]
    assert len(set(sh)) == 5
    return sh, str(opts.index(ans) + 1)


def mcs(r, ans, wrongs):
    """문자열 보기(섞음)"""
    opts = [ans]
    for w in wrongs:
        if len(opts) == 5:
            break
        if w not in opts:
            opts.append(w)
    assert len(opts) == 5, (ans, wrongs)
    r.shuffle(opts)
    return opts, str(opts.index(ans) + 1)


def simp(N):
    """√N = k√m (m 제곱인수 없음)"""
    k, m = 1, N
    for p in range(2, isqrt(N) + 1):
        while m % (p * p) == 0:
            m //= p * p; k *= p
    return k, m


def is_sq(x):
    x = F(x)
    return x >= 0 and isqrt(x.numerator) ** 2 == x.numerator and isqrt(x.denominator) ** 2 == x.denominator


def surd(b, m):
    """b√m 표기(b 는 정수/분수)"""
    b = F(b)
    if b == 0:
        return "0"
    if m == 1:
        return fs(b)
    n, d = abs(b.numerator), b.denominator
    core = "√{%d}" % m if n == 1 else "%d√{%d}" % (n, m)
    s = core if d == 1 else "[[%s/%d]]" % (core, d)
    return ("−" if b < 0 else "") + s


def rt(N, c=1):
    """c√N 을 간단히 한 (표기, 값)"""
    k, m = simp(N)
    return (surd(F(c) * k, m), float(c) * math.sqrt(N))


def lin(a, b, m):
    """a + b√m 표기"""
    a, b = F(a), F(b)
    if b == 0:
        return fs(a)
    if a == 0:
        return surd(b, m)
    return fs(a) + (" + " if b > 0 else " − ") + surd(abs(b), m)


def dec(x):
    """분모가 10의 거듭제곱인 분수를 소수로"""
    x = F(x)
    k = 0
    while (x * 10 ** k).denominator != 1:
        k += 1
        assert k < 12
    n = int(x * 10 ** k)
    s = str(abs(n)).rjust(k + 1, "0")
    s = s if k == 0 else s[:-k] + "." + s[-k:]
    return ("−" if n < 0 else "") + s


def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" font-family="sans-serif">%s</svg>'
            % (w, h, w, h, body))


def linexpr(c1, c0, v="a"):
    """c1·v + c0 표기"""
    s = ""
    if c1:
        s = (v if c1 == 1 else "−" + v if c1 == -1 else "%d%s" % (c1, v) if c1 > 0 else "−%d%s" % (-c1, v))
    if c0:
        s = (s + (" + " if c0 > 0 else " − ") + str(abs(c0))) if s else ("−%d" % -c0 if c0 < 0 else str(c0))
    return s or "0"


def term(p, v="a"):
    """(v − p) 표기"""
    return "%s %s %d" % (v, "−" if p > 0 else "+", abs(p)) if p else v


# ---------------------------------------------------------------- 선택형
def q1(r):
    k = r.choice([2, 3, 5, 6, 7, 8]); s = k * k
    n = r.choice([2, 3, 5, 6, 7, 10, 11])
    T = ["%d의 제곱근은 ±%d이다." % (s, k), "√{%d}의 제곱근은 ±√{%d}이다." % (s, k), "제곱근 %d는 √{%d}이다." % (n, n),
         "0의 제곱근은 0뿐이다.", "√{(−%d)^2} = %d이다." % (k, k), "−√{%d}는 %d의 음의 제곱근이다." % (n, n)]
    Fl = ["%d의 제곱근은 %d이다." % (s, k), "−%d의 제곱근은 ±%d이다." % (s, k), "√{%d}의 제곱근은 ±%d이다." % (s, k),
          "제곱근 %d는 ±%d이다." % (s, k), "√{(−%d)^2} = −%d이다." % (k, k), "%d의 제곱근은 √{%d}뿐이다." % (n, n),
          "음수의 제곱근은 1개이다.", "√{%d}는 ±%d이다." % (s, k)]
    ans = r.choice(T)
    ch, a = mcs(r, ans, r.sample(Fl, 4))
    return dict(type="mc", prompt="다음 중 옳은 것은?", choices=ch, answer=a,
                why=kp("옳은 것은 '%s'. (양수의 제곱근은 2개, 음수의 제곱근은 없고, √{%d} = %d이므로 그 제곱근은 ±√{%d}.)" % (ans, s, k, k)),
                topic="제곱근의 뜻과 성질", level="하")


def q2(r):
    while True:
        items = []
        kinds = r.sample(["sq", "sq", "fr", "dec", "pi", "pm", "sq2"], 6)
        for t in kinds:
            if t == "sq":
                n = r.randint(2, 50); items.append(("√{%d}" % n, is_sq(n)))
            elif t == "sq2":
                n = r.choice([4, 9, 16, 25, 36, 49, 64, 81, 12, 18, 20, 27]); items.append(("−√{%d}" % n, is_sq(n)))
            elif t == "fr":
                p, q = r.choice([(1, 4), (4, 9), (9, 16), (1, 9), (2, 9), (3, 4), (1, 8), (16, 25), (5, 9), (8, 18)])
                items.append(("√{[[%d/%d]]}" % (p, q), is_sq(F(p, q))))
            elif t == "dec":
                x = r.choice([F(9, 100), F(4, 10), F(16, 100), F(9, 10), F(49, 100), F(25, 10), F(36, 10), F(1, 100), F(81, 100), F(2, 10)])
                items.append(("√{%s}" % dec(x), is_sq(x)))
            elif t == "pi":
                items.append(("π", False))
            else:
                c, n = r.randint(1, 5), r.choice([2, 3, 4, 5, 9, 7])
                items.append(("%d − √{%d}" % (c, n), is_sq(n)))
        if len(set(x[0] for x in items)) < 6:
            continue
        cnt = sum(1 for x in items if not x[1])
        if 1 <= cnt <= 5:
            break
    ch, a = mc(r, cnt, [cnt - 1, cnt + 1, 6 - cnt, cnt + 2, cnt - 2], lo=-1, hi=6)      # 수가 6개뿐이므로 보기도 0~6개
    ch = ["%s개" % c for c in ch]
    irr = [kp(x[0]) for x in items if not x[1]]
    return dict(type="mc", prompt="다음 수 중에서 무리수의 개수는?", box={"title": "", "lines": [",   ".join(x[0] for x in items)]},
                choices=ch, answer=a, why="근호를 없앨 수 없는 수와 π가 무리수: %s → %d개." % (", ".join(irr), cnt), topic="무리수 찾기", level="하")


def q3(r):
    kind = r.choice(["mul", "div", "add"])
    while True:
        if kind == "add":
            n = r.randint(20, 150)
            if is_sq(n):
                continue
            x = next(x for x in range(1, 500) if is_sq(n + x))
            txt = "√{%d + x}가 자연수가 되도록 하는 가장 작은 자연수 x의 값은?" % n
            wrong = [x + 1, x - 1, isqrt(n + x) ** 2, x + 2 * isqrt(n + x) + 1, (isqrt(n) ) ** 2 - n + 2 * isqrt(n) + 1 + 2]
            why = "%d보다 큰 제곱수 중 가장 작은 것은 %d이므로 x = %d." % (n, n + x, x)
        else:
            k = r.randint(1, 4); f = r.choice([2, 3, 5, 6, 7, 10, 14, 15, 21, 30]); n = k * k * f * r.choice([1, 1, 4, 9]) if f < 20 else k * k * f
            if n > 400 or n < 20:
                continue
            if kind == "mul":
                x = next(x for x in range(1, 1000) if is_sq(n * x))
                txt = "√{%dx}가 자연수가 되도록 하는 가장 작은 자연수 x의 값은?" % n
            else:
                x = next(x for x in range(1, n + 1) if n % x == 0 and is_sq(F(n, x)))
                txt = "√{[[%d/x]]}가 자연수가 되도록 하는 가장 작은 자연수 x의 값은?" % n
            if x == 1:
                continue
            wrong = [x * 4, max(2, x // 2), n // x if n // x != x else x + 1, x * 2, x + 1]
            why = "%d = %s이므로 지수가 홀수인 소인수를 곱해 주어야(나누어야) 한다: x = %d." % (n, "×".join(str(p) for p in factor(n)), x)
        break
    wrong = [w for w in wrong if w > 0]
    ch, a = mc(r, x, wrong, lo=0)
    return dict(type="mc", prompt=txt, choices=ch, answer=a, why=why, topic="제곱근이 자연수가 될 조건", level="하")


def factor(n):
    out, p = [], 2
    while n > 1:
        while n % p == 0:
            out.append(p); n //= p
        p += 1
    return out


def q4(r):
    while True:
        c = r.choice([1, 1, 2, 3])
        a, b = r.randint(2, 30), r.randint(2, 30)
        cs = [d for d in range(2, 31) if (a * b) % d == 0 and d not in (a, b)]
        if not cs or is_sq(a) or is_sq(b):
            continue
        d = r.choice(cs)
        N = c * c * a * b // d
        if is_sq(d) or is_sq(N) or N > 600:
            continue
        k, m = simp(N)
        if k >= 2 and m > 1:
            break
    val = k * math.sqrt(m)
    assert abs(val - c * math.sqrt(a) * math.sqrt(b) / math.sqrt(d)) < 1e-9
    e = ("%d√{%d}" % (c, a) if c > 1 else "√{%d}" % a) + " × √{%d} ÷ √{%d}" % (b, d)
    ans = (surd(k, m), val)
    wr = [rt(c * c * a * b, 1), rt(N, 2), (surd(k + 1, m), (k + 1) * math.sqrt(m)), (surd(k - 1, m), (k - 1) * math.sqrt(m)),
          rt(c * c * a * b * d, 1), rt(N * 2, 1), rt(N, F(1, 2))]
    wr += [(surd(k + d_, m), (k + d_) * math.sqrt(m)) for d_ in (-2, 2, -3, 3, -4, 4) if k + d_ > 0]      # 정답 양쪽으로 고르게
    ch, an = mcv(r, ans, [w for w in wr if w[1] > 0])
    return dict(type="mc", prompt="%s 를 간단히 하면?" % e, choices=ch, answer=an,
                why=kp("√{%d} = %s." % (N, surd(k, m))), topic="근호를 포함한 식의 곱셈·나눗셈", level="하")


def q5(r):
    def stmt():
        t = r.choice(["sa", "ss", "cs", "neg"])
        if t == "sa":
            n = r.choice([x for x in range(2, 60) if not is_sq(x)]); b = r.choice([isqrt(n), isqrt(n) + 1])
            L, R, lv, rv = "√{%d}" % n, str(b), math.sqrt(n), b
        elif t == "ss":
            while True:
                a, b, c, d = r.randint(2, 5), r.choice([2, 3, 5, 6, 7]), r.randint(2, 6), r.choice([2, 3, 5, 6, 7])
                if a * a * b != c * c * d and b != d and abs(a * a * b - c * c * d) <= 12:
                    break
            L, R, lv, rv = "%d√{%d}" % (a, b), "%d√{%d}" % (c, d), a * math.sqrt(b), c * math.sqrt(d)
        elif t == "cs":
            n = r.choice([2, 3, 5, 6, 7, 8, 10, 11]); c = r.randint(1, 4); d = c + r.choice([1, 2, 3])
            L, R, lv, rv = "%d + √{%d}" % (c, n), str(d), c + math.sqrt(n), d
        else:
            n = r.choice([x for x in range(2, 40) if not is_sq(x)]); b = r.choice([isqrt(n), isqrt(n) + 1])
            L, R, lv, rv = "−√{%d}" % n, "−%d" % b, -math.sqrt(n), -b
        assert abs(lv - rv) > 1e-6
        return L, R, lv < rv
    seen, sts = set(), []
    while len(sts) < 5:
        L, R, less = stmt()
        if L in seen:
            continue
        seen.add(L)
        want_true = len(sts) == 0
        rel = ("<" if less else ">") if want_true else (">" if less else "<")
        sts.append((L + " " + rel + " " + R, want_true))
    def ev(z):
        z = z.replace("√{", "math.sqrt(").replace("}", ")").replace("−", "-").replace(" ", "")
        return eval(re.sub(r"(\d)math", r"\1*math", z))
    for s, t in sts:   # 문장만 보고 다시 판정
        L, rel, R = re.split(r" ([<>]) ", s)
        assert ((ev(L) < ev(R)) == (rel == "<")) == t, s
    ans = sts[0][0]
    ch, a = mcs(r, ans, [s for s, _ in sts[1:]])
    return dict(type="mc", prompt="다음 중 두 수의 대소 관계가 옳은 것은?", choices=ch, answer=a,
                why=kp("양수끼리는 제곱하여 비교한다. 옳은 것: %s" % ans), topic="실수의 대소 비교", level="중")


def q6(r):
    while True:
        p = r.randint(-5, 4); q = p + r.randint(2, 7)
        if q != 0 and p != 0:
            break
    op = r.choice(["+", "−"])
    sg = 1 if op == "+" else -1
    # a−p > 0, a−q < 0
    # (a−p) + sg·(q−a)
    c1, c0 = 1 - sg, -p + sg * q
    for aval in (F(2 * p + q, 3), F(p + 2 * q, 3)):
        assert abs(aval - p) + sg * abs(aval - q) == c1 * aval + c0
    ans = linexpr(c1, c0)
    cand = set()
    for s1 in (1, -1):
        for s2 in (1, -1):
            cand.add((s1 + sg * s2, -s1 * p - sg * s2 * q))
    cand.discard((c1, c0))
    wr = [linexpr(*x) for x in cand] + [linexpr(c1, -c0), linexpr(2, -c0), linexpr(-2, c0 + 1)]
    ch, a = mcs(r, ans, wr)
    prompt = "%d < a < %d일 때, √{(%s)^2} %s √{(%s)^2}을 간단히 하면?" % (p, q, term(p), op, term(q))
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="%s > 0, %s < 0이므로 (%s) %s {−(%s)} = %s." % (term(p), term(q), term(p), op, term(q), ans),
                topic="√(a²)의 성질", level="중")


def q7(r):
    m = r.choice([2, 3, 5, 6, 7])
    while True:
        u, v, w = r.randint(1, 5), r.randint(2, 4), r.randint(1, 3)
        s2, s3 = r.choice([1, -1]), r.choice([1, -1])
        C = u + s2 * v + s3 * w
        if C != 0 and v != w:
            break
    t1 = "[[%d/√{%d}]]" % (m * u, m)
    t2 = "√{%d}" % (v * v * m)
    t3 = "%d√{%d}" % (w, m) if w > 1 else "√{%d}" % m
    e = "%s %s %s %s %s" % (t1, "+" if s2 > 0 else "−", t2, "+" if s3 > 0 else "−", t3)
    val = m * u / math.sqrt(m) + s2 * math.sqrt(v * v * m) + s3 * w * math.sqrt(m)
    assert abs(val - C * math.sqrt(m)) < 1e-9
    ans = (surd(C, m), C * math.sqrt(m))
    alt = [m * u + s2 * v + s3 * w, u - s2 * v + s3 * w, u + s2 * v - s3 * w, C + 1, C - 1, -C, C + 2, C - 2, C + 3, C - 3, C - 4, C + 4]
    wr = [(surd(x, m), x * math.sqrt(m)) for x in alt if x != 0]
    ch, a = mcv(r, ans, wr)
    return dict(type="mc", prompt="%s 를 간단히 하면?" % e, choices=ch, answer=a,
                why=kp("%s = %s, %s = %s이므로 %s." % (t1, surd(u, m), t2, surd(v, m), surd(C, m))), topic="분모의 유리화와 덧셈·뺄셈", level="중")


def q8(r):
    k = r.choice([1, 2, 3])
    while True:
        A = r.randint(2, 6); B = A + r.randint(2, 4)
        xs = [x for x in range(1, 400) if A * A < k * x < B * B]
        if k == 1:
            ask = "무리수"
            cnt = sum(1 for x in xs if not is_sq(x))
        else:
            ask = None
            cnt = len(xs)
        if 3 <= cnt <= 60:
            break
    kx = "x" if k == 1 else "%dx" % k
    if k == 1:
        txt = "부등식 %d < √{x} < %d를 만족시키는 자연수 x 중에서 √{x}가 무리수인 것의 개수는?" % (A, B)
        why = "%d < x < %d인 자연수 %d개 중 제곱수 %d개를 뺀다: %d." % (A * A, B * B, len(xs), len(xs) - cnt, cnt)
        wrong = [len(xs), cnt + 1, cnt - 1, len(xs) + 2, cnt + 2]
    else:
        txt = "부등식 %d < √{%s} < %d를 만족시키는 자연수 x의 개수는?" % (A, kx, B)
        why = "%d < %dx < %d이므로 %s < x < %s, 자연수 x는 %d개." % (A * A, k, B * B, plain(F(A * A, k)), plain(F(B * B, k)), cnt)
        wrong = [B * B - A * A - 1, cnt + 1, cnt - 1, (B - A) * k, cnt + 2]
    ch, a = mc(r, cnt, wrong, lo=0)
    return dict(type="mc", prompt=txt, choices=ch, answer=a, why=why, topic="제곱근의 대소와 자연수의 개수", level="중")


def numline_fig(a, u, v):
    s = math.sqrt(u * u + v * v)
    lo, hi = math.floor(a - s) - 1, math.ceil(a + s) + 1
    U = 26
    ox = 14 - lo * U
    H = (u + v) * U + 40
    base = H - 22
    X = lambda x: ox + x * U
    Y = lambda y: base - y * U
    b = ['<g stroke="#bbb" stroke-width="0.7">']
    for gx in range(lo, hi + 1):
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (X(gx), Y(0), X(gx), Y(u + v)))
    for gy in range(0, u + v + 1):
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (X(lo), Y(gy), X(hi), Y(gy)))
    b.append("</g>")
    b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1.2"/>' % (X(lo) - 6, Y(0), X(hi) + 6, Y(0)))
    for gx in range(lo, hi + 1):
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000"/><text x="%.1f" y="%.1f" text-anchor="middle">%d</text>'
                 % (X(gx), Y(0) - 3, X(gx), Y(0) + 3, X(gx), Y(0) + 15, gx))
    P = [(a, 0), (a + u, v), (a + u - v, v + u), (a - v, u)]
    b.append('<polygon points="%s" fill="none" stroke="#000" stroke-width="1.3"/>' % " ".join("%.1f,%.1f" % (X(x), Y(y)) for x, y in P))
    nb = math.hypot(u - v, u + v)      # 글자 A는 정사각형 안쪽(대각선 AC 방향)으로 — 변 AD·눈금 숫자와 겹치지 않게
    for nm, (x, y), dx, dy in zip("ABCD", P, (13 * (u - v) / nb - 4, 4, 3, -12), (-13 * (u + v) / nb + 4, 4, -3, 4)):
        b.append('<text x="%.1f" y="%.1f">%s</text>' % (X(x) + dx, Y(y) + dy, nm))
    R = s * U
    b.append('<path d="M %.1f %.1f A %.1f %.1f 0 0 1 %.1f %.1f" fill="none" stroke="#000" stroke-dasharray="3 2"/>' % (X(a + u), Y(v), R, R, X(a + s), Y(0)))
    b.append('<path d="M %.1f %.1f A %.1f %.1f 0 0 0 %.1f %.1f" fill="none" stroke="#000" stroke-dasharray="3 2"/>' % (X(a - v), Y(u), R, R, X(a - s), Y(0)))
    for nm, x in (("P", a + s), ("Q", a - s)):
        b.append('<circle cx="%.1f" cy="%.1f" r="2.4"/><text x="%.1f" y="%.1f">%s</text>' % (X(x), Y(0), X(x) + (4 if nm == "P" else -12), Y(0) - 4, nm))
    W = int(X(hi) + 14)
    assert W <= 310, W
    return svg(W, H, "".join(b))


def q9(r):
    a = r.randint(-2, 3)
    u, v = r.choice([(1, 1), (1, 2), (2, 1), (2, 2), (1, 3), (3, 1)])
    N = u * u + v * v
    k, m = simp(N)
    which = r.choice(["P", "Q", "합", "차"])
    sv = surd(k, m)
    L = lambda x, y, mm=m: (lin(x, y, mm), x + y * math.sqrt(mm))
    if which == "P":
        ans = L(a, k); txt = "점 P에 대응하는 수는?"
        wr = [L(a, -k), L(a + 1, k), L(a - 1, k), L(-a, k), L(a + 1, -k), L(a + 2, k)]
    elif which == "Q":
        ans = L(a, -k); txt = "점 Q에 대응하는 수는?"
        wr = [L(a, k), L(-a, -k), L(a - 1, -k), L(a + 1, -k), L(-a, k), L(a - 2, -k)]
    elif which == "합":
        ans = (str(2 * a), 2 * a); txt = "두 점 P, Q에 대응하는 두 수의 합은?"
        wr = [L(0, 2 * k), (str(a), a), (str(2 * a + 2), 2 * a + 2), (str(2 * a - 2), 2 * a - 2), L(2 * a, 2 * k), (str(2 * a + 1), 2 * a + 1)]
    else:
        ans = L(0, 2 * k); txt = "두 점 P, Q 사이의 거리는?"
        wr = [L(0, k), L(0, 4 * k), L(2, 2 * k), L(1, 2 * k), L(0, 2 * k + 1), (str(2 * N), 2 * N)]
    if which in ("P", "Q"):
        sg_ = k if which == "P" else -k
        wr += [L(a + d_, sg_) for d_ in (-2, 2, -3, 3, -4, 4)]
    elif which == "합":
        wr += [(str(2 * a + d_), 2 * a + d_) for d_ in (-1, -3, 3, -4, 4)]
    else:
        wr += [L(0, kk_) for kk_ in (3 * k, 2 * k + 2, 2 * k - 1)] + [L(-1, 2 * k), L(-2, 2 * k)]
    ch, an = mcv(r, ans, wr)
    prompt = ("그림은 한 칸의 가로·세로의 길이가 1인 모눈 위에 정사각형 ABCD를 그린 것이다. 점 A는 수직선 위의 %d에 대응하고, "
              "AB = AP, AD = AQ가 되도록 수직선 위에 두 점 P, Q를 잡을 때, %s") % (a, txt)
    return dict(type="mc", prompt=prompt, figure=numline_fig(a, u, v), choices=ch, answer=an,
                why=kp("AB = √{%d^2 + %d^2} = %s이므로 P는 %s, Q는 %s." % (u, v, sv, lin(a, k, m), lin(a, -k, m))), topic="무리수를 수직선 위에 나타내기", level="중상")


def q10(r):
    a = r.choice([2, 3, 5, 6, 7])
    x1, x2 = F(round(math.sqrt(a) * 1000), 1000), F(round(math.sqrt(10 * a) * 1000), 1000)
    pool = []
    for base, bv in ((a, x1), (10 * a, x2)):
        for k in (-2, -1, 1, 2):
            rad = F(base) * F(10) ** (2 * k)
            pool.append((rad, bv * F(10) ** k))
    r.shuffle(pool)
    good = pool[:4]
    # 틀린 것: 다른 바탕값을 쓴 것
    while True:
        base, bv, obv = r.choice([(a, x1, x2), (10 * a, x2, x1)])
        k = r.choice([-2, -1, 1, 2])
        rad = F(base) * F(10) ** (2 * k)
        j = r.choice([k, k - 1] if base == a else [k, k + 1])
        claim = obv * F(10) ** j
        if rad not in [g[0] for g in good]:
            break
    for rad_, val in good:
        assert abs(float(val) - math.sqrt(rad_)) / math.sqrt(rad_) < 0.001
    assert abs(float(claim) - math.sqrt(rad)) / math.sqrt(rad) > 0.5
    ans = "√{%s} = %s" % (dec(rad), dec(claim))
    ch, an = mcs(r, ans, ["√{%s} = %s" % (dec(g[0]), dec(g[1])) for g in good])
    return dict(type="mc", prompt="√{%d} = %s, √{%d} = %s일 때, 다음 중 옳지 않은 것은?" % (a, dec(x1), 10 * a, dec(x2)), choices=ch, answer=an,
                why="근호 안의 소수점을 두 자리씩 옮기면 값의 소수점은 한 자리씩 옮겨진다. √%s ≈ %s." % (dec(rad), dec(round(F(math.sqrt(rad)) * 10000) / F(10000))),
                topic="제곱근표와 근삿값", level="상")


def q11(r):
    while True:
        m = r.choice([2, 3, 5, 6, 7]); p = r.randint(1, 4); u = r.randint(1, 5); rr = r.randint(1, 3)
        aa = u - rr
        if aa != 0:
            break
    E = p * m
    t3 = ("√{%d}" % (rr * rr * m))
    expr = "√{%d}(%s − a) + [[%d/√{%d}]] − %s" % (m, surd(p, m), m * u, m, t3)
    # 검산: a = aa 를 넣으면 유리수 E
    val = math.sqrt(m) * (p * math.sqrt(m) - aa) + m * u / math.sqrt(m) - rr * math.sqrt(m)
    assert abs(val - E) < 1e-9
    ans = aa + E
    ch, a = mc(r, ans, [E, aa, E - aa, u + rr + E, ans + m, ans - 1])
    return dict(type="mc", prompt="%s 가 유리수가 되도록 하는 유리수 a의 값을 k, 그때의 식의 값을 l이라 할 때, k + l의 값은?" % expr,
                choices=ch, answer=a, why=kp("식 = %d + (%d − a − %d)√{%d}. √{%d}의 계수가 0이어야 하므로 a = %d, 식의 값 %d → %d." % (E, u, rr, m, m, aa, E, ans)),
                topic="유리수가 될 조건", level="상")


def squares_fig(ks, m):
    sc = 70 / (max(ks) * math.sqrt(m))
    x = 10; base = 10 + max(ks) * math.sqrt(m) * sc
    b = []
    for i, k in enumerate(ks):
        s = k * math.sqrt(m) * sc
        b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#000" stroke-width="1.2"/>' % (x, base - s, s, s))
        b.append('<text x="%.1f" y="%.1f" text-anchor="middle">%d</text>' % (x + s / 2, base - s / 2 + 4, k * k * m))
        x += s
    return svg(int(x + 10), int(base + 8), "".join(b))


def q12(r):
    m = r.choice([2, 3, 5])
    ks = r.sample([1, 2, 3, 4], 3)
    S = sum(ks)
    shared = sum(min(ks[i], ks[i + 1]) for i in range(2))
    P = 4 * S - 2 * shared
    # 다른 방법: 둘레 = 밑변·윗변(가로 합 ×2) + 세로 변(왼쪽, 오른쪽, 사이 높이 차)
    P2 = 2 * S + ks[0] + ks[-1] + abs(ks[0] - ks[1]) + abs(ks[1] - ks[2])
    assert P == P2
    ans = (surd(P, m), P * math.sqrt(m))
    wr = [(surd(x, m), x * math.sqrt(m)) for x in (4 * S, 2 * S + 2 * max(ks) if 2 * S + 2 * max(ks) != P else 4 * S - 2, P + 2, P - 2, 2 * S, P + 4, P - 4, P - 6, P + 6, P - 8)]
    ch, a = mcv(r, ans, wr)
    areas = ", ".join(str(k * k * m) for k in ks)
    return dict(type="mc", prompt="그림과 같이 넓이가 각각 %s인 세 정사각형을 이어 붙여 하나의 도형을 만들었다. 이 도형의 둘레의 길이는?" % areas,
                figure=squares_fig(ks, m), choices=ch, answer=a,
                why=kp("한 변의 길이는 %s. 둘레 = 네 둘레의 합 − 겹친 변 ×2 = %s." % (", ".join(surd(k, m) for k in ks), surd(P, m))),
                topic="제곱근의 활용(도형)", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    kind = r.choice(["sub", "div"])
    while True:
        if kind == "sub":
            A = r.randint(30, 160)
            xs = [x for x in range(1, A) if is_sq(A - x)]
            txt = "√{%d − x}가 자연수가 되도록 하는 자연수 x의 개수를 구하시오." % A
            why = "%d − x가 %d보다 작은 제곱수 1, 4, 9, …이어야 한다." % (A, A)
        else:
            A = r.choice([72, 96, 108, 144, 180, 200, 240, 288, 300, 360, 432, 450, 576, 720])
            xs = [x for x in range(1, A + 1) if A % x == 0 and is_sq(F(A, x))]
            txt = "√{[[%d/x]]}가 자연수가 되도록 하는 자연수 x의 개수를 구하시오." % A
            why = "%d = %s, [[%d/x]]가 제곱수가 되는 x를 모두 찾는다." % (A, "×".join(map(str, factor(A))), A)
            why = kp(why)
        if 3 <= len(xs) <= 12:
            break
    n = len(xs)
    return dict(type="short", prompt=txt, answer=str(n), accept=[str(n)], unit="개", why=why + " x = " + ", ".join(map(str, xs)),
                topic="제곱근이 자연수가 될 조건", level="중")


def s14(r):
    while True:
        m = r.choice([2, 3, 5, 6, 7]); a, b = r.sample(range(1, 6), 2); c, d = r.randint(-3, 5), r.randint(-3, 5)
        k, t = a - b, c - d
        if t != 0 and (k > 0) != (t > 0) and k * k * m != t * t and abs(k * k * m - t * t) <= 30:
            break
    A, B = a * math.sqrt(m) + c, b * math.sqrt(m) + d
    big = "A > B" if A > B else "A < B"
    assert (k * math.sqrt(m) + t > 0) == (A > B)
    Bs = ("√{%d}" % (b * b * m)) if b > 1 and r.random() < 0.6 else surd(b, m)
    As = lin(c, a, m) if r.random() < 0.5 else (surd(a, m) + ((" + %d" % c) if c > 0 else (" − %d" % -c) if c < 0 else ""))
    Bs = (Bs + ((" + %d" % d) if d > 0 else (" − %d" % -d) if d < 0 else ""))
    diff = lin(t, k, m)
    kv, tv = surd(abs(k), m), abs(t)
    cmp = "%s = √{%d}, %d = √{%d}" % (kv, k * k * m, tv, t * t)
    prompt = "두 수 A = %s, B = %s의 대소를 비교하시오. (풀이 과정을 쓰시오.)" % (As, Bs)
    sign = "> 0" if A > B else "< 0"
    model = kp("A − B = %s. %s이므로 A − B %s. 따라서 %s." % (diff, cmp, sign, big))
    return dict(type="essay", prompt=prompt, answer=big, h=40, model=model,
                keyPoints=[kp("A − B = %s" % diff), kp(cmp), big],
                rubric=[{"text": kp("A − B = %s 를 구함" % diff), "points": 3},
                        {"text": kp("%s 와 %d 의 크기를 제곱하여(또는 근삿값 등 올바른 방법으로) 비교함" % (kv, tv)), "points": 3},
                        {"text": "%s 라고 결론지음" % big, "points": 2}],
                topic="실수의 대소 비교", level="중")


def s15(r):
    while True:
        n = r.randint(5, 90)
        if is_sq(n):
            continue
        a0 = isqrt(n)
        kind = r.choice(["+", "−"])
        c = r.randint(1, 5) if kind == "+" else r.randint(a0 + 1, a0 + 5)
        break
    if kind == "+":
        x = c + math.sqrt(n); a = c + a0; bs = lin(-a0, 1, n); K = a0; ex = "b^2 + %db" % (2 * K); val = n - a0 * a0
        bval = math.sqrt(n) - a0; ev = bval * bval + 2 * K * bval
        xs = "%d + √{%d}" % (c, n)
    else:
        x = c - math.sqrt(n); a = c - a0 - 1; bs = lin(a0 + 1, -1, n); K = a0 + 1; ex = "b^2 − %db" % (2 * K); val = n - K * K
        bval = K - math.sqrt(n); ev = bval * bval - 2 * K * bval
        xs = "%d − √{%d}" % (c, n)
    assert a == math.floor(x) and abs((x - a) - bval) < 1e-9 and 0 < bval < 1 and abs(ev - val) < 1e-9
    prompt = ("%s의 정수 부분을 a, 소수 부분을 b라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) a, b의 값을 각각 구하시오.\n(2) %s의 값을 구하시오.") % (xs, ex)
    model = kp("(1) %d < √{%d} < %d이므로 %d < %s < %d. a = %d, b = %s − %d = %s. (2) %s = b(b %s %d) = (%s)(%s) = %d."
               % (a0, n, a0 + 1, a, xs, a + 1, a, xs, a, bs, ex, "+" if kind == "+" else "−", 2 * K, bs,
                  lin(a0, 1, n) if kind == "+" else lin(-(a0 + 1), -1, n), val))
    return dict(type="essay", prompt=prompt, answer=kp("(1) a = %d, b = %s (2) %d" % (a, bs, val)), h=50, model=model,
                keyPoints=[kp("%d < √{%d} < %d" % (a0, n, a0 + 1)), "a = %d" % a, kp("b = %s" % bs), "(2) %d" % val],
                rubric=[{"text": kp("√{%d} 의 범위 %d < √{%d} < %d 를 이용해 a = %d 를 구함" % (n, a0, n, a0 + 1, a)), "points": 3},
                        {"text": kp("b = %s 를 구함" % bs), "points": 3},
                        {"text": "(2) b를 대입하여 식의 값 %d 를 구함" % val, "points": 4}],
                topic="무리수의 정수 부분과 소수 부분", level="상")


def s16(r):
    k = r.randint(3, 7)
    while True:
        N = r.randint(30, 90)
        if not is_sq(N + 1):
            break
    f = lambda n: isqrt(n)
    cnt = sum(1 for n in range(1, 500) if f(n) == k)
    tot = sum(f(n) for n in range(1, N + 1))
    # 다른 방법: 묶어서 더하기
    M = isqrt(N)
    tot2 = sum(j * (2 * j + 1) for j in range(1, M)) + M * (N - M * M + 1)
    assert tot == tot2 and cnt == 2 * k + 1
    groups = " + ".join("%d×%d" % (j, 2 * j + 1) for j in range(1, M)) + " + %d×%d" % (M, N - M * M + 1)
    prompt = ("자연수 n에 대하여 √{n} 이하의 가장 큰 정수를 f(n)이라 하자. 예를 들어 f(5) = 2이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) f(n) = %d를 만족시키는 자연수 n의 개수를 구하시오.\n(2) f(1) + f(2) + f(3) + … + f(%d)의 값을 구하시오.") % (k, N)
    model = ("(1) f(n) = %d ⇔ %d ≤ √n < %d ⇔ %d ≤ n < %d이므로 %d개. (2) f(n) = j인 n은 j^2 ≤ n < (j+1)^2 으로 2j+1개(마지막 %d는 %d부터 %d까지 %d개). "
             "합 = %s = %d.") % (k, k, k + 1, k * k, (k + 1) ** 2, cnt, M, M * M, N, N - M * M + 1, groups, tot)
    return dict(type="essay", prompt=prompt, answer="(1) %d (2) %d" % (cnt, tot), h=66, model=model,
                keyPoints=["%d ≤ n < %d" % (k * k, (k + 1) ** 2), "(1) %d개" % cnt, "같은 값끼리 묶기: %s" % groups, "(2) %d" % tot],
                rubric=[{"text": "f(n) = %d 인 n의 범위 %d ≤ n < %d 를 구함" % (k, k * k, (k + 1) ** 2), "points": 3},
                        {"text": "(1) 개수 %d 를 구함" % cnt, "points": 3},
                        {"text": "f(n) 의 값이 같은 n끼리 묶어 각 값의 개수를 바르게 구함(마지막 %d 의 개수 %d 포함)" % (M, N - M * M + 1), "points": 5},
                        {"text": "(2) 합 %d 를 구함" % tot, "points": 3}],
                topic="제곱근의 정수 부분", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]


# ---------------------------------------------------------------- 표기 다듬기(조사·부호) — 모든 글에 적용
import re as _re
_BAT = set("013678")          # 영 일 삼 육 칠 팔 → 받침 있음
_RIEUL = set("178")           # 일 칠 팔 → ㄹ 받침
_LET_BAT = set("lmnrLMNR")    # 엘 엠 엔 알
_LET_RIEUL = set("lrLR")


def _tail(s):
    """조사 앞 수식의 마지막 소리: (받침 있음, ㄹ 받침)"""
    s = s.rstrip()
    if _re.search(r"\^\(?[\w+−-]+\)?$", s):           # x^2 → 제곱
        return True, False
    if _re.search(r"(?:\d|\bx|\))\s?m$", s) or s.endswith("cm") or s.endswith("km"):   # 단위 m, cm, km (미터) — "x m로"
        return False, False
    while s.endswith("}") and s[:-1].rstrip().endswith("]]"):     # √{[[90/x]]} → 분수 [[90/x]] 의 분자(구십)로 판정
        s = s[:-1].rstrip()
    if s.endswith("]]"):
        m = _re.search(r"\[\[([^\[\]]*?)/[^\[\]]*\]\]$", s)
        if m:
            return _tail(m.group(1))
    while s and s[-1] in ")}]":
        s = s[:-1].rstrip()
    if not s:
        return False, False
    if _re.search(r"\^\(?[\w+−-]+\)?$", s):           # √{(a + 2)^2} → 제곱
        return True, False
    c = s[-1]
    if c.isdigit():
        return c in _BAT, c in _RIEUL
    if c in _LET_BAT:
        return True, c in _LET_RIEUL
    return False, False


_PAIR = {"이": ("이", "가"), "가": ("이", "가"), "을": ("을", "를"), "를": ("을", "를"), "은": ("은", "는"), "는": ("은", "는"),
         "과": ("과", "와"), "와": ("과", "와")}


def fix_josa(t):
    def rep(m):
        body, sp, j = m.group(1), m.group(2), m.group(3)
        if sp and (j == "이" or _re.search(r"\(\d+\)$", m.string[:m.end(1)])):   # "(1) 이 직사각형", "x = 2 이 때" — 지시어 '이'·소문항 번호는 조사가 아니다
            return m.group(0)
        bat, rieul = _tail(m.string[:m.end(1)])
        if j in ("으로", "로"):
            jj = "로" if (not bat or rieul) else "으로"
        else:
            jj = _PAIR[j][0] if bat else _PAIR[j][1]
        return body + jj
    return _re.sub(r"((?:\[\[[^\[\]]*\]\]|[0-9A-Za-z)}°\]π^]+))(\s?)(으로|로|이|가|을|를|은|는|과|와)(?=[\s,.)?]|$)", rep, t)


def fix_sign(t):
    t = _re.sub(r"\+ [-−](?=[\d\[(√a-z])", "− ", t)
    t = _re.sub(r"[−-] [-−](?=[\d\[(√a-z])", "+ ", t)
    t = _re.sub(r"([×÷]) [-−](\d+(?:/\d+)?)", r"\1 (−\2)", t)
    t = _re.sub(r"(?<![\d.\w/])1(?=[a-z](?![a-z]))", "", t)
    t = _re.sub(r" \+ 0(?![\w./(^])", "", t)
    return t


def _pol(t, sign=True):
    if not isinstance(t, str) or t.startswith("<svg"):
        return t
    t = fix_sign(t) if sign else t
    return fix_josa(t)


def polish(g):
    def w(r):
        it = g(r)
        for k in ("prompt", "why", "model", "answer"):
            if k in it:
                it[k] = _pol(it[k])
        if "choices" in it:
            it["choices"] = [_pol(c, sign=False) for c in it["choices"]]
        if "keyPoints" in it:
            it["keyPoints"] = [_pol(x) for x in it["keyPoints"]]
        if "rubric" in it:
            it["rubric"] = [dict(x, text=_pol(x["text"])) for x in it["rubric"]]
        if it.get("box"):
            it["box"] = dict(it["box"], lines=[_pol(x, sign=False) for x in it["box"]["lines"]])
        return it
    return w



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


GEN = [polish(balanced(g)) for g in GEN]
if __name__ == "__main__":
    run(META, GEN)
