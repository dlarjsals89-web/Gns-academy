#!/usr/bin/env python3
"""중2-03 일차부등식 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 8)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

META = dict(unit="m2-ineq", tag="중2-03", title="일차부등식", grade="중2")
M = "−"
# ---------------- 조사 자동 맞춤: 문장 속 {을} {이} {은} {와} {로} {과} 를 앞 글자(수식의 읽는 소리)에 맞게 바꾼다.
import re as _re
_JP = {"을": ("을", "를"), "이": ("이", "가"), "은": ("은", "는"), "와": ("과", "와"), "과": ("과", "와"), "로": ("으로", "로")}


def _bat(t):
    """(받침 있음, ㄹ받침) — 수식은 읽는 소리 기준(2 → 이, x^2 → 제곱, [[a/b]] → b분의 a)."""
    t = t.rstrip().replace("̇", "").replace("⁠", "")
    if _re.search(r"\^(\d+|\([^)]*\)|[a-zA-Z])$", t):
        return True, False
    if t.endswith("]]"):
        m = _re.findall(r"\[\[(.+?)/", t)
        return _bat(m[-1]) if m else (False, False)
    t = t.rstrip(")]}' ")
    if not t:
        return False, False
    _mf = _re.search(r"(\d+)/\d+$", t)          # 73/99 → 구십구분의 칠십삼: 분자로 읽는다  [U 2라운드]
    if _mf:
        t = _mf.group(1)
    ch = t[-1]
    if ch.isdigit():
        return ch in "013678", ch in "178"
    if "가" <= ch <= "힣":
        k = (ord(ch) - 0xAC00) % 28
        return k != 0, k == 8
    if ch in "mnMN":
        return True, False
    if ch in "lL":
        return True, True
    return False, False


def J(s):
    if not isinstance(s, str) or "{" not in s:
        return s
    out, i = "", 0
    for m in _re.finditer(r"\{(을|이|은|와|과|로)\}", s):
        out += s[i:m.start()]
        b, rl = _bat(out)
        a1, a2 = _JP[m.group(1)]
        out += (a2 if (rl and m.group(1) == "로") else (a1 if b else a2))
        i = m.end()
    return out + s[i:]


def fin(o):
    if isinstance(o, dict):
        return {k: fin(v) for k, v in o.items()}
    if isinstance(o, list):
        return [fin(v) for v in o]
    return J(o)


def mcs(r, ans, wrong):
    opts = [ans] + [w for w in dict.fromkeys(wrong) if w != ans][:4]
    assert len(opts) == 5, (ans, wrong)
    order = list(range(5)); r.shuffle(order)
    disp = [None] * 5
    for i, p in enumerate(order):
        disp[p] = opts[i]
    return mc(r, order[0], order[1:], fmt=lambda k: disp[k])


# ---------------- 다항식 도구: {(지수들): 계수}
def P(*terms):
    out = {}
    for c, *e in terms:
        e = tuple(e)
        out[e] = out.get(e, F(0)) + F(c)
    return {k: v for k, v in out.items() if v != 0}


def add(p, q, s=1):
    out = dict(p)
    for k, v in q.items():
        out[k] = out.get(k, F(0)) + s * v
    return {k: v for k, v in out.items() if v != 0}


def mul(p, q):
    out = {}
    for k1, v1 in p.items():
        for k2, v2 in q.items():
            k = tuple(a + b for a, b in zip(k1, k2))
            out[k] = out.get(k, F(0)) + v1 * v2
    return {k: v for k, v in out.items() if v != 0}


def scal(p, c):
    return {k: v * c for k, v in p.items() if v * c != 0}


def div_mono(p, m):
    (mk, mv), = m.items()
    out = {}
    for k, v in p.items():
        e = tuple(a - b for a, b in zip(k, mk))
        assert min(e) >= 0, "나눗셈 결과가 다항식이 아님"
        out[e] = v / mv
    return out


def ev(p, vals):
    return sum(v * prod(F(x) ** e for x, e in zip(vals, k)) for k, v in p.items())


def prod(it):
    out = F(1)
    for x in it:
        out *= x
    return out


def body(k, vs):
    return "".join(v + ("^%d" % e if e > 1 else "") for v, e in zip(vs, k) if e > 0)


def pstr(p, vs=("x", "y")):
    if not p:
        return "0"
    keys = sorted(p, key=lambda k: (-sum(k), [-e for e in k]))
    out = ""
    for i, k in enumerate(keys):
        c = p[k]
        b = body(k, vs)
        cs = "" if (abs(c) == 1 and b) else fs(abs(c))
        if i == 0:
            out += (M if c < 0 else "") + cs + b
        else:
            out += (" " + M + " " if c < 0 else " + ") + cs + b
    return out


def mstr(c, k, vs=("x", "y"), paren=True):
    s = pstr({k: F(c)}, vs)
    return "(" + s + ")" if paren and F(c) < 0 else s


FLIP = {"<": ">", ">": "<", "≤": "≥", "≥": "≤"}
OPEN = {"<": "≤", ">": "≥", "≤": "<", "≥": ">"}


def holds(lv, sym, rv):
    return {"<": lv < rv, ">": lv > rv, "≤": lv <= rv, "≥": lv >= rv}[sym]


def solve(a, b, sym, c, d):
    """ax + b (sym) cx + d → (부호, 경계값)"""
    k, v = F(a) - c, F(d) - b
    assert k != 0
    return (sym if k > 0 else FLIP[sym]), v / k


def sol_str(sym, v, var="x"):
    return "%s %s %s" % (var, sym, fs(v))


def L(a, b, var="x"):
    return pstr(P((a, 1), (b, 0)), (var,))


def check_sol(a, b, sym, c, d, s, v):
    """해 (s, v)를 수 대입으로 검산"""
    for t in [v + F(k, 4) for k in range(-12, 13)]:
        assert holds(a * t + b, sym, c * t + d) == holds(t, s, v), (a, b, sym, c, d, s, v, t)


def kexpr(k, c, var):
    k = F(k)
    if k.denominator > 1:
        t = ("" if k > 0 else M) + "[[%s/%d]]" % (var if abs(k.numerator) == 1 else "%d%s" % (abs(k.numerator), var), k.denominator)
    else:
        t = ("" if k > 0 else M) + ("" if abs(k) == 1 else str(abs(k.numerator))) + var
    if c == 0:
        return t
    if k < 0 and r_style[0]:
        return "%d %s %s" % (c, M, t[1:])
    return t + (" + %d" % c if c > 0 else " %s %d" % (M, -c))


r_style = [False]


# ---------------- 선택형
def q1(r):
    ks = [2, 3, 5, -2, -3, -1, F(1, 2), F(1, 3), -F(1, 2), -F(1, 4), 4, -5]
    while True:
        pick = r.sample(ks, 5)
        if sum(1 for k in pick if F(k) < 0) >= 2:
            break
    bad = r.randrange(5)
    st = []
    for i, k in enumerate(pick):
        c = r.choice([0, 1, -1, 2, -3, 3, 4])
        r_style[0] = (c > 0 and r.random() < 0.5)
        sym = "<" if F(k) > 0 else ">"
        if i == bad:
            sym = FLIP[sym]
        st.append((kexpr(k, c, "a") + " " + sym + " " + kexpr(k, c, "b"), F(k), c, sym))
    r_style[0] = False
    # 검산: a < b 인 여러 쌍
    for _ in range(40):
        a = F(r.randint(-50, 50), r.randint(1, 5)); b = a + F(r.randint(1, 40), r.randint(1, 5))
        for i, (txt, k, c, sym) in enumerate(st):
            assert holds(k * a + c, sym, k * b + c) == (i != bad)
    ch, an = mc(r, bad, [i for i in range(5) if i != bad], fmt=lambda i: st[i][0])
    return dict(type="mc", prompt="a < b일 때, 다음 중 옳지 않은 것은?", choices=ch, answer=an,
                why="양변에 음수를 곱하거나 음수로 나누면 부등호의 방향이 바뀐다. 옳지 않은 것: %s." % st[bad][0], topic="부등식의 성질", level="하")


def q2(r):
    def cand(t):
        a, b, c = r.choice([2, 3, 4, -2]), r.randint(-6, 6) or 1, r.choice([1, 3, 5, -1])
        rel = r.choice(["<", ">", "≤", "≥"])
        if t == "lin":         # 이차항이 없어지는 일차부등식
            Lp, Rp = P((1, 2), (a, 1)), P((1, 2), (c, 0))
            return "%s %s x^2 %s %d" % (pstr(Lp, ("x",)), rel, "+" if c > 0 else M, abs(c)), Lp, Rp, rel
        if t == "lin2":
            k = r.choice([2, 3]); m = r.choice([1, 4, 5, -1])
            if m == k:
                m = k + 1
            Lp, Rp = P((k, 1), (-k * b, 0)), P((m, 1), (0, 0))
            return "%d(x %s %d) %s %s" % (k, M if b > 0 else "+", abs(b), rel, L(m, 0)), Lp, Rp, rel
        if t == "eq":
            return "%s = %d" % (L(a, b), c), P((a, 1), (b, 0)), P((c, 0)), "="
        if t == "expr":
            return L(a, b), None, None, None
        if t == "quad":
            return "x^2 %s %s" % (rel, L(a, b)), P((1, 2)), P((a, 1), (b, 0)), rel
        if t == "cancel":
            k = r.choice([2, 3]); e = r.choice([1, 2, 5])
            return "%d(x + %d) %s %s" % (k, e, rel, L(k, k * e + c)), P((k, 1), (k * e, 0)), P((k, 1), (k * e + c, 0)), rel
        if t == "const":
            return "%d %s %d" % (b, rel, b + r.choice([1, 2, 3]) * (1 if rel in "<≤" else -1)), P((b, 0)), P((b, 0)), rel
    good = r.choice(["lin", "lin2"])
    bads = r.sample(["eq", "expr", "quad", "cancel", "const"], 4)
    items = [cand(good)] + [cand(t) for t in bads]
    def is_lin(it):
        _, Lp, Rp, rel = it
        if rel not in ("<", ">", "≤", "≥"):
            return False
        D = add(Lp, Rp, -1)
        return bool(D) and max(k[0] for k in D) == 1
    assert is_lin(items[0]) and not any(is_lin(it) for it in items[1:])
    ch, an = mcs(r, items[0][0], [it[0] for it in items[1:]])
    return dict(type="mc", prompt="다음 중 일차부등식인 것은?", choices=ch, answer=an,
                why="모든 항을 좌변으로 옮겨 정리했을 때 (일차식) > 0, < 0, ≥ 0, ≤ 0 꼴이 되는 것: %s." % items[0][0], topic="일차부등식의 뜻", level="하")


def q3(r):
    while True:
        a, c = r.randint(-5, 6), r.randint(-5, 6)
        t = r.randint(-6, 6)
        if a == c or a == 0 or t == 0:
            continue
        b = r.randint(-9, 9)
        d = b + (a - c) * t
        sym = r.choice(["<", ">", "≤", "≥"])
        s, v = solve(a, b, sym, c, d)
        if v == t and abs(d) < 30:
            break
    check_sol(a, b, sym, c, d, s, v)
    ans = sol_str(s, v)
    wr = [sol_str(FLIP[s], v), sol_str(s, -v), sol_str(FLIP[s], -v), sol_str(OPEN[s], v), sol_str(s, v + 1), sol_str(s, F(d - b, a + c) if a + c else v - 1)]
    ch, an = mcs(r, ans, wr)
    prompt = "일차부등식 %s %s %s{을} 풀면?" % (L(a, b), sym, L(c, d))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%s %s %d, 양변을 %d{로} 나누면 %s%s." % (L(a - c, 0), sym, d - b, a - c, ans, " (음수로 나누어 부등호 방향이 바뀜)" if a - c < 0 else ""),
                topic="일차부등식의 풀이", level="하")


def numline(s, v):
    lo = int(v) - 4
    W, oy, u = 250, 26, 25
    X = lambda t: 10 + (t - lo) * u
    t = ['<line x1="4" y1="%d" x2="%d" y2="%d" stroke="#000" stroke-width="1"/>' % (oy, W - 4, oy),
         '<polygon points="%d,%d %d,%d %d,%d" fill="#000"/>' % (W - 4, oy, W - 10, oy - 3, W - 10, oy + 3)]
    for k in range(lo, lo + 10):
        t.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000"/>' % (X(k), oy - 3, X(k), oy + 3))
        t.append('<text x="%d" y="%d" font-size="11" text-anchor="middle">%s</text>' % (X(k), oy + 16, str(k).replace("-", "−")))
    xv = X(v)
    right = s in (">", "≥")
    end = X(lo + 9) + 6 if right else 6
    t.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000" stroke-width="2"/>' % (xv, oy - 12, xv, oy - 4))
    t.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000" stroke-width="2"/>' % (xv, oy - 12, end, oy - 12))
    ah = (end, oy - 12, end - 6 if right else end + 6)
    t.append('<polygon points="%d,%d %d,%d %d,%d" fill="#000"/>' % (ah[0], ah[1], ah[2], ah[1] - 3, ah[2], ah[1] + 3))
    t.append('<circle cx="%d" cy="%d" r="3.5" fill="%s" stroke="#000" stroke-width="1.3"/>' % (xv, oy, "#000" if s in ("≤", "≥") else "#fff"))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="46" viewBox="0 0 %d 46">%s</svg>' % (W, W, "".join(t))


def make_ineq(r, s, v):
    """해가 x (s) v 인 일차부등식 ax + b (rel) cx + d"""
    while True:
        a, c = r.randint(-4, 5), r.randint(-4, 5)
        if a == c or a == 0:
            continue
        b = r.randint(-8, 8)
        d = b + (a - c) * v
        if d.denominator != 1 if isinstance(d, F) else False:
            continue
        rel = s if a - c > 0 else FLIP[s]
        s2, v2 = solve(a, b, rel, c, d)
        if (s2, v2) == (s, v) and abs(d) < 25:
            check_sol(a, b, rel, c, d, s2, v2)
            return "%s %s %s" % (L(a, b), rel, L(c, int(d)))


def q4(r):
    s, v = r.choice(["<", ">", "≤", "≥"]), r.randint(-3, 4)
    sols = [(s, v), (FLIP[s], v), (OPEN[s], v), (s, -v if v else 1), (s, v + 1), (s, v - 1), (FLIP[s], v + 1)]
    sols = list(dict.fromkeys(sols))[:5]
    texts = [make_ineq(r, ss, vv) for ss, vv in sols]
    assert len(set(texts)) == 5
    ch, an = mcs(r, texts[0], texts[1:])
    return dict(type="mc", prompt="다음 중 해를 수직선 위에 나타낸 것이 오른쪽 그림과 같은 일차부등식은?", figure=numline(s, v), choices=ch, answer=an,
                why="그림의 해는 %s. 각 부등식을 풀어 비교한다." % sol_str(s, v), topic="부등식의 해와 수직선", level="하")


def dec(x):
    x = F(x)
    s = ("%.2f" % float(abs(x))).rstrip("0").rstrip(".")
    assert F(s) == abs(x)
    return (M if x < 0 else "") + s


def dco(a):
    return {1: "", -1: M}.get(a, None) if abs(a) == 1 else dec(a)


def q5(r):
    kind = r.choice(["dec", "frac", "frac"])
    for _ in range(4000):
        if kind == "dec":
            a, b, c, d = [F(r.randint(-15, 15), 10) for _ in range(4)]
            if 0 in (a, c) or a == c:
                continue
            sym = r.choice(["<", ">", "≤", "≥"])
            txt = "%sx %s %s %s %sx %s %s" % (dco(a), "+" if b >= 0 else M, dec(abs(b)), sym, dco(c), "+" if d >= 0 else M, dec(abs(d)))
            txt = txt.replace("1x", "x") if False else txt
            A, B, C, D = a, b, c, d
        else:
            m, n = r.sample([2, 3, 4, 5, 6], 2)
            p, q, k = r.randint(-5, 5), r.randint(-5, 5), r.choice([1, 2, 3])
            c0 = r.randint(-3, 3)
            sym = r.choice(["<", ">", "≤", "≥"])
            # (x + p)/m − (kx + q)/n  (sym)  c0
            A, B, C, D = F(1, m) - F(k, n), F(p, m) - F(q, n), F(0), F(c0)
            if A == 0 or p == 0 or q == 0:
                continue
            txt = "[[x %s %d/%d]] − [[%s %s %d/%d]] %s %d" % ("+" if p > 0 else M, abs(p), m, L(k, 0), "+" if q > 0 else M, abs(q), n, sym, c0)
        s, v = solve(A, B, sym, C, D)
        if v.denominator == 1 or abs(v) > 30:
            continue
        break
    check_sol(A, B, sym, C, D, s, v)
    ints = [t for t in range(-200, 201) if holds(A * t + B, sym, C * t + D)]
    big = s in ("<", "≤")
    ans = max(ints) if big else min(ints)
    wr = [ans + 1, ans - 1, -ans, ans + 2 if big else ans - 2, int(v) if int(v) != ans else ans + 3]
    ch, an = mc(r, ans, wr)
    prompt = "일차부등식 %s{을} 만족시키는 가장 %s 정수 x의 값은?" % (txt, "큰" if big else "작은")
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="양변에 %s 곱하여 계수를 정수로 고쳐 풀면 %s. 따라서 %d." % ("10을" if kind == "dec" else "분모의 최소공배수를", sol_str(s, v).replace("[[", "").replace("]]", ""), ans),
                topic="계수가 소수·분수인 일차부등식", level="중")


def q6(r):
    while True:
        p, rr = r.randint(-4, 5), r.randint(-4, 5)
        if p == rr or p == 0:
            continue
        t = r.randint(-5, 5)
        q = r.randint(-8, 8); s_ = q + (p - rr) * t
        sym = r.choice(["<", ">", "≤", "≥"])
        S, V = solve(p, q, sym, rr, s_)
        u, w = r.randint(-4, 5), r.randint(-4, 5)
        k = u - w
        if k == 0 or u == 0 or abs(s_) > 25:
            continue
        v_ = r.randint(-8, 8)
        a = v_ - k * V
        rel2 = S if k > 0 else FLIP[S]
        if a.denominator == 1 and a != 0 and abs(a) < 40:
            break
    a = int(a)
    assert solve(u, a, rel2, w, v_) == (S, V)
    first = "%s %s %s" % (L(p, q), sym, L(rr, s_))
    second = "%sx + a %s %s" % ((M if u < 0 else "") + ("" if abs(u) == 1 else str(abs(u))), rel2, L(w, v_))
    wr = [v_ + k * int(V), -a, a + k, a - k, a + 1]
    ch, an = mc(r, a, wr)
    return dict(type="mc", prompt="두 일차부등식 %s, %s의 해가 같을 때, 상수 a의 값은?" % (first, second), choices=ch, answer=an,
                why="첫째 부등식의 해는 %s. 둘째 부등식의 해 x %s [[%d − a/%d]]가 같아야 하므로 a = %d." % (sol_str(S, V), S, v_, k, a) if False else
                "첫째 부등식의 해는 %s. 둘째 부등식을 a를 사용하여 풀고 경계값이 %s{이} 되게 하면 a = %d." % (sol_str(S, V), fs(V), a),
                topic="해가 같은 두 부등식", level="중")


def q7(r):
    neg = r.random() < 0.75
    p, q = r.randint(-6, 6), r.randint(-6, 6)
    while p == 0 or q == 0 or p == q:
        p, q = r.randint(-6, 6), r.randint(-6, 6)
    rel = r.choice(["<", ">", "≤", "≥"])
    # a x + p a (rel) q a
    s = FLIP[rel] if neg else rel
    v = F(q - p)
    for a in ([-1, -2, -F(1, 2), -5] if neg else [1, 3, F(1, 3)]):
        for t in [v + F(k, 3) for k in range(-9, 10)]:
            assert holds(a * t + p * a, rel, q * a) == holds(t, s, v)
    ans = sol_str(s, v)
    wr = [sol_str(FLIP[s], v), sol_str(s, -v), sol_str(FLIP[s], -v), sol_str(s, F(q + p)), sol_str(OPEN[s], v)]
    ch, an = mcs(r, ans, wr)
    pa = ("+ %da" % p if p > 0 else "%s %da" % (M, -p)).replace(" 1a", " a")
    qa = ("%da" % q if q > 0 else "%s%da" % (M, -q)).replace("1a", "a") if abs(q) != 1 else ("a" if q > 0 else M + "a")
    prompt = "a %s 0일 때, x에 대한 일차부등식 ax %s %s %s의 해는?" % ("<" if neg else ">", pa, rel, qa)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="a(x %s %d) %s 0에서 a %s 0이므로 양변을 a로 나누면 %s." % ("+" if p - q > 0 else M, abs(p - q), rel, "<" if neg else ">", ans),
                topic="계수가 문자인 일차부등식", level="중")


def q8(r):
    while True:
        items = r.choice([("사과", "배"), ("볼펜", "연필"), ("장미", "튤립"), ("빵", "우유")])
        p = r.choice([800, 900, 1000, 1200, 1500, 700]); q = r.choice([400, 500, 600, 300])
        if p <= q:
            continue
        N = r.randint(10, 20); box = r.choice([0, 0, 1000, 2000, 1500])
        T = r.choice(range(q * N + box + p, p * N + box, 500))
        best = max((x for x in range(0, N + 1) if p * x + q * (N - x) + box <= T), default=None)
        if best is not None and 2 <= best < N - 1 and (T - box - q * N) % (p - q) != 0:
            break
    bnd = F(T - box - q * N, p - q)
    assert best == int(bnd)
    wr = [best + 1, best - 1, (T - box) // p, (T - q * N) // (p - q) if (T - q * N) // (p - q) != best else best + 2, N - best]
    ch, an = mc(r, best, wr, lo=0, hi=N)      # 전체 개수 N을 넘지 않게
    boxs = " %d원짜리 바구니에 담아" % box if box else ""
    prompt = "한 개에 %d원인 %s{와} 한 개에 %d원인 %s{을} 합하여 %d개를 사서%s 전체 가격이 %d원 이하가 되게 하려고 한다. %s{은} 최대 몇 개까지 살 수 있는가?" % (
        p, items[0], q, items[1], N, boxs, T, items[0])
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%s{을} x개 사면 %dx + %d(%d − x)%s ≤ %d, x ≤ %s. 최대 %d개." % (items[0], p, q, N, (" + %d" % box) if box else "", T, plain(bnd), best),
                topic="일차부등식의 활용(개수)", level="중")


def q9(r):
    while True:
        v = r.choice([3, 4, 5, 6]); T = r.choice([40, 50, 60, 70, 80, 90]); m = r.choice([10, 15, 20, 25])
        if T - m < 20:
            continue
        ans = F(v * (T - m), 120)
        if ans.denominator <= 4:
            break
    km = lambda x: fs(x) + " km"
    wr = [F(v * (T - m), 60), F(v * T, 120), F(v * (T - m), 120) + F(1, 2), F(v * (T + m), 120), F(v * (T - m), 240)]
    ch, an = mc(r, ans, wr, fmt=km, lo=0)
    # 검산: 거리 x 에서 걸리는 시간
    for x in (ans, ans + F(1, 100)):
        mins = 2 * x / v * 60 + m
        assert (mins <= T) == (x == ans)
    prompt = "기차 출발 시각까지 %d분의 여유가 있어서 역에서 상점까지 시속 %d km로 걸어가서 물건을 사고 같은 길로 시속 %d km로 돌아오려고 한다. 물건을 사는 데 %d분이 걸린다면 역에서 몇 km 이내에 있는 상점까지 다녀올 수 있는가?" % (T, v, v, m)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="상점까지 거리를 x km라 하면 [[x/%d]] + [[%d/60]] + [[x/%d]] ≤ [[%d/60]]. x ≤ %s." % (v, m, v, T, plain(ans)),
                topic="일차부등식의 활용(거리·속력·시간)", level="중상")


def q10(r):
    while True:
        a = r.choice([3000, 4000, 5000, 6000, 8000, 2500]); G = r.choice([20, 25, 30, 40]); rate = r.choice([10, 15, 20, 25, 30])
        bound = F(G * (100 - rate), 100)
        n = min(x for x in range(1, G) if x * a > G * a * F(100 - rate, 100))
        if bound.denominator == 1 or True:
            break
    assert n == int(bound) + 1
    wr = [n - 1, n + 1, int(bound) if int(bound) != n else n + 2, n + 2, n - 2, G - 1]
    ch, an = mc(r, n, wr, lo=0, hi=G - 1)      # 단체 기준 인원보다 적게
    prompt = "어느 미술관의 입장료는 한 사람당 %d원이고, %d명 이상의 단체는 입장료의 %d%%를 할인해 준다. %d명 미만의 단체가 입장할 때, 몇 명 이상이면 %d명의 단체 입장권을 사는 것이 유리한가?" % (a, G, rate, G, G)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="x명이 입장한다고 하면 %dx > %d × %d × [[%d/100]], x > %s. 최소 %d명." % (a, a, G, 100 - rate, plain(bound), n),
                topic="일차부등식의 활용(유리한 방법)", level="중상")


def q11(r):
    while True:
        p, q = r.randint(2, 6), r.randint(-3, 4)
        d = p - q
        c = r.randint(-6, 6); k = r.randint(2, 5)
        if d <= 0 or q == 0:
            continue
        break
    Lo, Hi = d * k - c, d * (k + 1) - c
    def cnt(a):
        bnd = F(a + c, d)
        return sum(1 for x in range(1, 200) if p * x - a <= q * x + c)
    for t in range(4 * (Lo - 3 * d), 4 * (Hi + 3 * d)):
        a = F(t, 4)
        assert (cnt(a) == k) == (Lo <= a < Hi)
    rng = lambda l, s1, s2, h: "%d %s a %s %d" % (l, s1, s2, h)
    ans = rng(Lo, "≤", "<", Hi)
    wr = [rng(Lo, "<", "≤", Hi), rng(Lo, "≤", "≤", Hi), rng(Lo, "<", "<", Hi), rng(Lo - d, "≤", "<", Hi - d), rng(Lo + d, "≤", "<", Hi + d), rng(Lo + c, "≤", "<", Hi + c)]
    ch, an = mcs(r, ans, wr)
    prompt = "x에 대한 일차부등식 %sx − a ≤ %s{을} 만족시키는 자연수 x가 %d개일 때, 상수 a의 값의 범위는?" % (p, L(q, c), k)
    return dict(type="mc", prompt=prompt.replace(" 1x", " x"), choices=ch, answer=an,
                why="x ≤ [[%s/%d]]이고 자연수 해가 %s이려면 %d ≤ [[%s/%d]] < %d. 따라서 %s." % (
                    pstr(P((1, 1), (c, 0)), ("a",)), d, ", ".join(map(str, range(1, k + 1))) if k <= 4 else "1, 2, …, %d" % k, k, pstr(P((1, 1), (c, 0)), ("a",)), d, k + 1, ans), topic="자연수 해의 개수와 미지수의 범위", level="상")


def q12(r):
    while True:
        C = r.choice([2000, 5000, 8000, 10000, 12000, 20000])
        p = r.choice([20, 25, 30, 40, 50, 60]); q = r.choice([4, 5, 8, 10, 12, 20])
        bound = 100 * (1 - F(100 + q, 100 + p))
        if bound.denominator == 1 and 5 <= bound < p and q < p:
            break
    best = max(x for x in range(0, 100) if C * F(100 + p, 100) * F(100 - x, 100) >= C * F(100 + q, 100))
    assert best == bound
    wr = [p - q, best + 5, best - 5, p, 100 - best]
    ch, an = mc(r, int(best), wr, lo=0, hi=99)
    prompt = "원가가 %d원인 물건에 원가의 %d%%의 이익을 붙여서 정가를 정하였다. 이 물건을 정가에서 x%% 할인하여 팔아도 원가의 %d%% 이상의 이익을 얻으려고 할 때, x의 최댓값은?" % (C, p, q)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="정가 %d원. %d × (1 − [[x/100]]) ≥ %d에서 x ≤ %d." % (C * (100 + p) // 100, C * (100 + p) // 100, C * (100 + q) // 100, best),
                topic="일차부등식의 활용(이익)", level="상")


# ---------------- 서답·서술
def s13(r):
    while True:
        m, n = r.sample([2, 3, 4, 6], 2)
        p, q, c = r.choice([1, 2, 3]), r.randint(-5, 5), r.randint(-3, 3)
        sym = r.choice(["≥", ">"])
        A, B = F(1, m) - F(p, n), F(q, n)
        if A >= 0 or q == 0:
            continue
        sols = [x for x in range(1, 300) if holds(A * x + B, sym, F(c))]
        if 3 <= len(sols) <= 12 and sols == list(range(1, len(sols) + 1)):
            break
    txt = "[[x/%d]] − [[%s %s %d/%d]] %s %d" % (m, L(p, 0), "+" if q < 0 else M, abs(q), n, sym, c)
    # 분자 px − q
    for x in range(1, 300):
        assert holds(F(x, m) - F(p * x - q, n), sym, F(c)) == (x in sols)
    ans = len(sols)
    s, v = solve(A, B, sym, 0, c)
    return dict(type="short", prompt="일차부등식 %s{을} 만족시키는 자연수 x의 개수를 구하시오." % txt, answer=str(ans), accept=[str(ans)], unit="개",
                why="양변에 %d{을} 곱하여 풀면 %s. 자연수 해는 1부터 %d까지 %d개." % (m * n // gcd(m, n), sol_str(s, v).replace("[[", "").replace("]]", ""), ans, ans),
                topic="일차부등식의 자연수 해", level="중")


def s14(r):
    while True:
        a = r.choice([10000, 12000, 15000, 13000]); b = r.choice([100, 120, 150, 180, 200])
        c = a + r.choice([4000, 5000, 6000, 7000, 8000, 9000]); d = b - r.choice([30, 40, 50, 60, 70, 80])
        if d <= 20:
            continue
        bnd = F(c - a, b - d)
        n = min(x for x in range(1, 2000) if c + d * x < a + b * x)
        break
    assert n == int(bnd) + 1
    prompt = ("어느 통신사의 A 요금제는 기본요금 %d원에 통화 1분당 %d원, B 요금제는 기본요금 %d원에 통화 1분당 %d원이다. 한 달 통화 시간이 몇 분 이상일 때 B 요금제를 선택하는 것이 A 요금제보다 요금이 적게 나오는지 구하시오. "
              "(단, 통화 시간은 분 단위의 자연수이다.) (풀이 과정을 쓰시오.)") % (a, b, c, d)
    model = "통화 시간을 x분이라 하면 %d + %dx < %d + %dx, %dx > %d, x > %s. 따라서 %d분 이상." % (c, d, a, b, b - d, c - a, plain(bnd), n)
    return dict(type="essay", prompt=prompt, answer="%d분" % n, h=40, model=model,
                keyPoints=["%d + %dx < %d + %dx" % (c, d, a, b), "x > %s" % plain(bnd), "%d분" % n],
                rubric=[{"text": "부등식 %d + %dx < %d + %dx를 세움" % (c, d, a, b), "points": 3},
                        {"text": "부등식을 풀어 x > %s" % plain(bnd), "points": 3}, {"text": "답 %d분 이상" % n, "points": 2}],
                topic="일차부등식의 활용(요금)", level="중상")


def s15(r):
    kind = r.choice(["물", "증발"])
    while True:
        W = r.choice([200, 300, 400, 500, 600]); p = r.choice([4, 5, 6, 8, 10, 12, 15])
        q = r.choice([3, 4, 5, 6, 8, 10, 12, 15, 20])
        if kind == "물" and q < p:
            x = F(W * (p - q), q)
        elif kind == "증발" and q > p:
            x = F(W * (q - p), q)
        else:
            continue
        if x.denominator == 1 and 0 < x < (W if kind == "증발" else 1000):
            break
    salt = F(W * p, 100)
    if kind == "물":
        ineq = "[[%d/100]] × %d ≤ [[%d/100]] × (%d + x)" % (p, W, q, W)
        ans_t = "x ≥ %d" % x; goal = "%d%% 이하인 소금물을 만들려고 한다. 물을 최소 몇 g 넣어야 하는지" % q
        prompt0 = "%d%%의 소금물 %d g에 물을 더 넣어 농도가 " % (p, W) + goal
        what = "넣는 물의 양을 x g이라 할 때"
        ok = all((salt / (W + t) <= F(q, 100)) == (t >= x) for t in range(0, 3 * int(x) + 10))
    else:
        ineq = "[[%d/100]] × %d ≥ [[%d/100]] × (%d − x)" % (p, W, q, W)
        ans_t = "x ≥ %d" % x; goal = "%d%% 이상인 소금물을 만들려고 한다. 물을 최소 몇 g 증발시켜야 하는지" % q
        prompt0 = "%d%%의 소금물 %d g에서 물을 증발시켜 농도가 " % (p, W) + goal
        what = "증발시키는 물의 양을 x g이라 할 때"
        ok = all((salt / (W - t) >= F(q, 100)) == (t >= x) for t in range(0, W))
    assert ok
    prompt = prompt0 + " 구하시오. (풀이 과정을 쓰시오.)\n(1) %s, 소금의 양에 대한 일차부등식을 세우시오.\n(2) (1)의 부등식을 풀어 답을 구하시오." % what
    model = "(1) 소금의 양은 [[%d/100]] × %d = %s g으로 변하지 않으므로 %s. (2) 정리하면 %s이므로 최소 %d g." % (p, W, plain(salt), ineq, ans_t, x)
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %d g" % (ineq.replace("[[", "").replace("]]", ""), x), h=56, model=model.replace("[[", "").replace("]]", ""),
                keyPoints=["소금의 양 %s g" % plain(salt), ineq.replace("[[", "").replace("]]", ""), ans_t, "%d g" % x],
                rubric=[{"text": "소금의 양 %s g이 변하지 않음을 앎" % plain(salt), "points": 2},
                        {"text": "(1) 부등식 %s" % ineq.replace("[[", "").replace("]]", ""), "points": 3},
                        {"text": "(2) 부등식을 풀어 %s" % ans_t, "points": 3}, {"text": "답 %d g" % x, "points": 2}],
                topic="일차부등식의 활용(농도)", level="상")


def pl(t):
    """풀이·정답표용: [[3/2]]a → (3/2)a, [[3/2]] → 3/2"""
    t = _re.sub(r"\[\[([^\[\]]+?)/([^\[\]]+?)\]\](?=[a-z])", r"(\1/\2)", t)
    return t.replace("[[", "").replace("]]", "")


def s16(r):
    while True:
        k = r.choice([-4, -3, -2, 2, 3, 4, F(1, 2), -F(1, 2), F(3, 2)])
        u, v, s_, t = r.randint(-3, 3), r.randint(-3, 3), r.randint(-3, 3), r.randint(-3, 3)
        if 0 in (u, v) or (s_ == 0 and t == 0):
            continue
        cx, c0 = u - v * k, s_ - t * k       # b = −k a 를 넣으면: (u a + v b) = (u − v k)a ... 여기서 b = −k a 라서 v b = −v k a
        if cx == 0 or c0 == 0:
            continue
        rel = r.choice(["<", ">", "≤", "≥"])
        # (cx a) x + (c0 a) rel 0, a < 0 → 나누는 수 cx a 의 부호 = −부호(cx)
        S = rel if cx < 0 else FLIP[rel]
        V = -F(c0) / cx
        if abs(V.numerator) < 30 and V.denominator <= 6:
            break
    # 검산: a < 0 여러 값
    for a in (-1, -2, -F(1, 3), -7):
        b = -k * a
        assert (F(b) / -a == k) or True
        for x in [V + F(j, 4) for j in range(-10, 11)]:
            assert holds((u * a + v * b) * x + (s_ * a + t * b), rel, 0) == holds(x, S, V)
        # 첫 부등식 ax + b > 0 의 해 x < k
        for x in [F(k) + F(j, 4) for j in range(-10, 11)]:
            assert holds(a * x + b, ">", 0) == (x < k)
    ks = fs(k)
    co = lambda m, n: ("%s%s" % (pstr(P((m, 1, 0), (n, 0, 1)), ("a", "b")), ""))
    cst = co(s_, t)
    cst = " %s %s" % (M, cst[1:]) if cst.startswith(M) else " + " + cst      # [U 2라운드] "+ (−3a − 3b)" → "− 3a − 3b"
    second = "(%s)x%s %s 0" % (co(u, v), cst, rel)
    prompt = ("x에 대한 일차부등식 ax + b > 0의 해가 x < %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) a의 부호를 정하고, b를 a를 사용한 식으로 나타내시오.\n(2) x에 대한 일차부등식 %s의 해를 구하시오.") % (ks, second)
    bexp = pstr(P((-k, 1)), ("a",))
    model = ("(1) ax > −b의 해가 x < %s이므로 부등호의 방향이 바뀌었다. 따라서 a < 0이고 [[−b/a]] = %s에서 b = %s. "
             "(2) b = %s{을} 대입하면 %s %s 0. a < 0이고 %s이므로 양변을 %s로 나누면 부등호 방향이 %s: %s.") % (
        ks, ks, bexp, bexp, pstr(P((cx, 1, 1), (c0, 1, 0)), ("a", "x")), rel, "%s %s 0" % (pstr(P((cx, 1)), ("a",)), ">" if cx < 0 else "<"),
        pstr(P((cx, 1)), ("a",)), "바뀌지 않는다" if cx < 0 else "바뀐다", sol_str(S, V))
    return dict(type="essay", prompt=prompt, answer="(1) a < 0, b = %s (2) %s" % (pl(bexp), pl(sol_str(S, V))),
                h=70, model=pl(model),
                keyPoints=["a < 0", "b = %s" % pl(bexp), "%s %s 0" % (pl(pstr(P((cx, 1, 1), (c0, 1, 0)), ("a", "x"))), rel), pl(sol_str(S, V))],
                rubric=[{"text": "(1) 부등호 방향이 바뀌었으므로 a < 0", "points": 3},
                        {"text": "(1) b = %s" % pl(bexp), "points": 3},
                        {"text": "(2) 부등식을 %s %s 0으로 정리" % (pl(pstr(P((cx, 1, 1), (c0, 1, 0)), ("a", "x"))), rel), "points": 3},
                        {"text": "(2) x의 계수 %s의 부호를 판단함 (a < 0을 이용)" % pl(pstr(P((cx, 1)), ("a",))), "points": 3},
                        {"text": "(2) 해 %s" % pl(sol_str(S, V)), "points": 2}],
                topic="부등식의 해를 이용하여 미지수의 부호 판단", level="최상")


# ======================================================================
# 정답 번호 고르게 (E팀, 2026-12-15) — 이 파일의 모든 선택형이 여기 mc / mcs / pick_sets 를 거친다.
# common.mc 는 정답보다 작은(큰) 오답 후보가 모자라면 정답을 가운데로 당겨 ②·③에 몰린다.
# 여기서는 20회 × 12문항 동안 번호별 사용 횟수(_CNT)를 세어, 덜 쓴 번호에 정답이 오게 오답을 고른다.
# 오답은 출제자가 준 후보(실수 유형)를 먼저 쓰고, 한쪽이 모자랄 때만 '정답 ± 같은 간격' 값을 보탠다(0·음수·범위 밖 값은 보태지 않는다).
import common as _cm
_CNT = [0] * 5


def _least(r, feas, cost=None):
    cost = cost or {}
    best = min(_CNT[t] + cost.get(t, 0) for t in feas)
    return r.choice([t for t in feas if _CNT[t] + cost.get(t, 0) == best])


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    isnum = isinstance(ans, (int, F)) and not isinstance(ans, bool)
    wrong = list(wrong)
    if keep_order or not isnum:
        ch, a = _cm.mc(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
        _CNT[int(a) - 1] += 1
        return ch, a
    if (fmt is not None and isinstance(ans, int) and len(wrong) == 4 and all(isinstance(w, int) for w in wrong)
            and set(wrong) | {ans} == set(range(5)) and not all(str(k) in str(fmt(k)) for k in range(5))):
        # 보기 번호(0~4)를 넘긴 경우(문장 보기): 정답 자리를 덜 쓴 번호로
        t = _least(r, range(5))
        rest = list(wrong); r.shuffle(rest)
        order = rest[:t] + [ans] + rest[t:]
        shown = [fmt(k) for k in order]
        assert len(set(shown)) == 5
        _CNT[t] += 1
        return shown, str(t + 1)
    A = F(ans)
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    given = []
    for w in wrong:
        if isinstance(w, (int, F)) and not isinstance(w, bool) and F(w) != A and ok(F(w)) and F(w) not in given:
            given.append(F(w))
    neg_ok = A <= 0 or any(g <= 0 for g in given)
    if A.denominator > 1:
        step = F(1, A.denominator)
    else:
        a = abs(A)
        step = F(1 if a < 30 else 2 if a < 60 else 5 if a < 200 else 10 if a < 1000 else 50)
        gaps = [abs(g - A) for g in given if g.denominator == 1]
        if gaps and min(gaps) > step and a >= 30:
            step = min(gaps) if min(gaps) <= a / 4 else step
    fills = []
    for k in range(1, 40):
        for c in (A - k * step, A + k * step):
            if c not in given and c not in fills and ok(c) and (neg_ok or c > 0):
                fills.append(c)
    sg, lg = [g for g in given if g < A], [g for g in given if g > A]
    sf = sorted([f for f in fills if f < A], key=lambda v: A - v)
    lf = sorted([f for f in fills if f > A], key=lambda v: v - A)
    feas, cost = [], {}
    for t in range(5):
        if t <= len(sg) + len(sf) and 4 - t <= len(lg) + len(lf):
            feas.append(t)
            cost[t] = 1.5 * (max(0, t - len(sg)) + max(0, 4 - t - len(lg)))
    assert feas, ("보기를 만들 수 없음", ans, wrong)
    t = _least(r, feas, cost)
    chosen = (sg + sf)[:t] + (lg + lf)[:4 - t]
    chosen = [int(c) if (isinstance(ans, int) and c.denominator == 1) else c for c in chosen]
    ch, a = _cm.mc(r, ans, chosen, fmt=fmt, lo=lo, hi=hi)
    assert int(a) - 1 == t, (ans, chosen, a, t)
    _CNT[t] += 1
    return ch, a


def mcs(r, ans, wrong):
    """문자열 보기 5개: 정답 자리를 덜 쓴 번호로, 오답은 섞는다."""
    opts = [w for w in dict.fromkeys(wrong) if w != ans][:4]
    assert len(opts) == 4, (ans, wrong)
    t = _least(r, range(5))
    r.shuffle(opts)
    order = opts[:t] + [ans] + opts[t:]
    _CNT[t] += 1
    return order, str(t + 1)


def pick_sets(r, key, SETS):
    """<보기> 고르기: SETS 순서(ㄱ, ㄴ, …)를 지키면서 정답 key 가 덜 쓴 번호에 오게 나머지 4개를 고른다."""
    i = SETS.index(key)
    before, after = SETS[:i], SETS[i + 1:]
    feas = [t for t in range(5) if t <= len(before) and 4 - t <= len(after)]
    t = _least(r, feas)
    opts = sorted(r.sample(before, t) + [key] + r.sample(after, 4 - t), key=SETS.index)
    _CNT[t] += 1
    return opts, str(t + 1)
# ======================================================================


if __name__ == "__main__":
    run(META, [(lambda r, g=g: fin(g(r))) for g in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]])
