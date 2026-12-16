#!/usr/bin/env python3
"""중2-04 연립일차방정식 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 8)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

META = dict(unit="m2-sys", tag="중2-04", title="연립일차방정식", grade="중2")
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




import re


# ---------------- 연립방정식 그림(중괄호) — 분수 [[a/b]] 도 그린다
_CW = {" ": 3.4, ".": 3.4, ",": 3.4, "(": 4.2, ")": 4.2, "+": 7.6, "=": 7.6, "−": 7.6, "-": 7.6}


def _tw(t, fz):
    return sum(_CW.get(ch, 6.9) for ch in t) * fz / 12.0


def _segs(line):
    out, i = [], 0
    for m in re.finditer(r"\[\[(.+?)/(.+?)\]\]", line):
        if m.start() > i:
            out.append(("t", line[i:m.start()]))
        out.append(("f", m.group(1), m.group(2)))
        i = m.end()
    if i < len(line):
        out.append(("t", line[i:]))
    return out


def _esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("-", "−")


def sys_svg(groups, gap=26):
    """groups: [[식1, 식2], [식3, 식4], ...] → 중괄호로 묶은 연립방정식들을 가로로 놓은 SVG"""
    fz, parts, x0 = 12, [], 4
    has_frac = any("[[" in l for g in groups for l in g)
    lh = 30 if has_frac else 20
    H = lh * 2 + 8
    for gi, g in enumerate(groups):
        y0, y1 = 4, H - 4
        mid = (y0 + y1) / 2
        bx = x0
        parts.append('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f L%.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1f L%.1f %.1f Q%.1f %.1f %.1f %.1f" fill="none" stroke="#000" stroke-width="1.1"/>' % (
            bx + 8, y0, bx + 4, y0, bx + 4, y0 + 6, bx + 4, mid - 5, bx + 4, mid, bx, mid, bx + 4, mid, bx + 4, mid + 5, bx + 4, y1 - 6, bx + 4, y1, bx + 8, y1))
        tx0 = bx + 13
        wmax = 0
        for li, line in enumerate(g):
            base = 4 + lh * li + lh / 2 + 4.5
            x = tx0
            for sg in _segs(line):
                if sg[0] == "t":
                    parts.append('<text x="%.1f" y="%.1f" font-size="%d" xml:space="preserve">%s</text>' % (x, base, fz, _esc(sg[1])))
                    x += _tw(sg[1], fz)
                else:
                    w = max(_tw(sg[1], 11), _tw(sg[2], 11)) + 4
                    parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="0.9"/>' % (x, base - 4, x + w, base - 4))
                    parts.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle" xml:space="preserve">%s</text>' % (x + w / 2, base - 7, _esc(sg[1])))
                    parts.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle" xml:space="preserve">%s</text>' % (x + w / 2, base + 7, _esc(sg[2])))
                    x += w + 2
            wmax = max(wmax, x - tx0)
        x0 = tx0 + wmax + gap
    W = x0 - gap + 6
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H, W, H, "".join(parts))



def eq(a, b, c, vs=("x", "y")):
    return "%s = %s" % (pstr(P((a, 1, 0), (b, 0, 1)), vs), fs(c).replace("-", M))


def solve2(a1, b1, c1, a2, b2, c2):
    D = F(a1) * b2 - F(a2) * b1
    if D == 0:
        return None
    return (F(c1) * b2 - F(c2) * b1) / D, (F(a1) * c2 - F(a2) * c1) / D


def pair(x, y):
    return "x = %s, y = %s" % (fs(x), fs(y))


def nz(r, lo, hi, ex=()):
    while True:
        v = r.randint(lo, hi)
        if v != 0 and v not in ex:
            return v


# ---------------- 선택형
def q1(r):
    def c_true():
        t = r.choice([0, 1, 2])
        a, b, c = nz(r, -4, 5), nz(r, -4, 5), r.randint(-6, 6)
        if t == 0:
            return eq(a, b, c), P((a, 1, 0), (b, 0, 1)), P((c, 0, 0)), True
        if t == 1:
            k = r.choice([2, 3]); a2 = nz(r, 1, 5, (k,))
            return "x + y = %d(x %s %d)" % (k, "+" if c >= 0 else M, abs(c) or 1), P((1, 1, 0), (1, 0, 1)), P((k, 1, 0), (k * (c or 1), 0, 0)), True
        return "%s = %s" % (pstr(P((a, 1, 0), (b, 0, 1), (c or 1, 0, 0))), L1(nz(r, 1, 4, (a,)))), None, None, True
    def L1(k):
        return pstr(P((k, 1, 0)))
    falses = [
        lambda: ("%s" % pstr(P((nz(r, 1, 5), 1, 0), (nz(r, -4, 4), 0, 1))), False),
        lambda: ("xy + %s = %d" % (pstr(P((nz(r, 1, 4), 1, 0))), r.randint(1, 9)), False),
        lambda: ("x^2 + %s = %d" % (pstr(P((nz(r, 1, 4), 0, 1))), r.randint(1, 9)), False),
        lambda: ("[[%d/x]] + y = %d" % (r.randint(1, 5), r.randint(1, 9)), False),
        lambda: (lambda k, e: ("%dx + y = %d(x + %d)" % (k, k, e), False))(r.choice([2, 3]), r.randint(1, 5)),
        lambda: ("%s = %d" % (pstr(P((nz(r, 2, 5), 1, 0), (r.randint(-6, -1), 0, 0))), r.randint(1, 9)), False),
    ]
    good = c_true()[0]
    bads = [f()[0] for f in r.sample(falses, 4)]
    # 검산(식의 꼴): 참인 식은 정리하면 x, y 의 일차항이 모두 남는다
    ch, an = mcs(r, good, bads)
    return dict(type="mc", prompt="다음 중 미지수가 2개인 일차방정식인 것은?", choices=ch, answer=an,
                why="모든 항을 좌변으로 옮겨 정리했을 때 ax + by + c = 0 (a ≠ 0, b ≠ 0) 꼴인 것: %s." % good, topic="미지수가 2개인 일차방정식", level="하")


def q2(r):
    while True:
        a, b = r.randint(1, 5), r.randint(1, 5)
        c = r.randint(10, 40)
        sols = [(x, y) for x in range(1, c) for y in range(1, c) if a * x + b * y == c]
        if 2 <= len(sols) <= 7 and a != b:
            break
    n = len(sols)
    whole = len([(x, y) for x in range(0, c + 1) for y in range(0, c + 1) if a * x + b * y == c])
    ch, an = mc(r, n, [n + 1, n - 1, whole if whole != n else n + 2, n + 3, c // (a + b)], lo=0)
    return dict(type="mc", prompt="x, y가 자연수일 때, 일차방정식 %s의 해의 개수는?" % eq(a, b, c), choices=ch, answer=an,
                why="해는 %s의 %d개." % (", ".join("(%d, %d)" % s for s in sols), n), topic="일차방정식의 자연수 해", level="하")


def q3(r):
    while True:
        p, q = nz(r, -4, 5), nz(r, -4, 4)
        b, a = nz(r, -5, 5), nz(r, -6, 6)
        c = a * p + b * q
        if abs(c) < 30:
            break
    assert (c - b * q) % p == 0 and (c - b * q) // p == a
    by = pstr(P((b, 0, 1)))
    by = (" + " + by) if b > 0 else (" " + M + " " + by[1:])
    prompt = "x = %d, y = %d가 일차방정식 ax%s = %d의 해일 때, 상수 a의 값은?" % (p, q, by, c)
    prompt = J(prompt.replace("%d가" % q, "%d{이}" % q))
    wr = [F(c + b * q, p), -a, a + 1, a - 1, F(c - b * q, -p) * 2]
    ch, an = mc(r, a, [w for w in wr if F(w).denominator == 1])
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="x = %d, y = %d{을} 대입하면 %s %s %d = %d, a = %d." % (p, q, pstr(P((p, 1)), ("a",)), "+" if b * q >= 0 else M, abs(b * q), c, a), topic="일차방정식의 해", level="하")


def q4(r):
    while True:
        x0, y0 = r.randint(-4, 6), r.randint(-4, 6)
        a1, b1, a2, b2 = nz(r, -3, 4), nz(r, -3, 4), nz(r, -3, 4), nz(r, -3, 4)
        if a1 * b2 - a2 * b1 == 0 or x0 == y0:
            continue
        c1, c2 = a1 * x0 + b1 * y0, a2 * x0 + b2 * y0
        if abs(c1) < 25 and abs(c2) < 25:
            break
    assert solve2(a1, b1, c1, a2, b2, c2) == (x0, y0)
    ans = pair(x0, y0)
    # 오답: 한 식만 만족하는 해, 자리 바꿈, 부호
    cand = [pair(y0, x0), pair(-x0, y0), pair(x0, -y0), pair(x0 + 1, y0), pair(x0, y0 + 1), pair(-x0, -y0), pair(x0 - 1, y0), pair(x0, y0 - 1)]
    for t in range(-6, 8):
        if b1 and (c1 - a1 * t) % b1 == 0 and (t, (c1 - a1 * t) // b1) != (x0, y0):
            cand.insert(0, pair(t, (c1 - a1 * t) // b1)); break
    ch, an = mcs(r, ans, cand)
    return dict(type="mc", prompt="다음 연립방정식의 해는?", figure=sys_svg([[eq(a1, b1, c1), eq(a2, b2, c2)]]), choices=ch, answer=an,
                why="가감법이나 대입법으로 풀면 %s." % ans, topic="연립방정식의 풀이", level="하")


def dec(x):
    x = F(x)
    s = ("%.2f" % float(abs(x))).rstrip("0").rstrip(".")
    assert F(s) == abs(x)
    return (M if x < 0 else "") + s


def q5(r):
    while True:
        x0, y0 = r.randint(-4, 8), r.randint(-4, 8)
        a1, b1 = F(nz(r, -9, 9), 10), F(nz(r, -9, 9), 10)
        m, n = r.sample([2, 3, 4, 5, 6], 2)
        s2 = r.choice([1, -1])
        c1 = a1 * x0 + b1 * y0
        c2 = F(x0, m) + s2 * F(y0, n)
        if c2.denominator != 1 or (x0, y0) in ((0, 0),) or x0 == y0:
            continue
        if solve2(a1, b1, c1, F(1, m), F(s2, n), c2) == (x0, y0):
            break
    ex1 = "%sx %s %sy = %s" % (dec(a1).replace("1x", "x") if False else dec(a1), "+" if b1 > 0 else M, dec(abs(b1)), dec(c1))
    ex2 = "[[x/%d]] %s [[y/%d]] = %s" % (m, "+" if s2 > 0 else M, n, fs(c2).replace("-", M))
    ask = r.choice(["합", "곱"])
    ans = x0 + y0 if ask == "합" else x0 * y0
    wr = [x0 - y0, x0 * y0 if ask == "합" else x0 + y0, ans + 1, ans - 1, -ans, y0 - x0]
    ch, an = mc(r, ans, wr)
    return dict(type="mc", prompt="다음 연립방정식의 해를 x = a, y = b라 할 때, %s의 값은?" % ("a + b" if ask == "합" else "ab"),
                figure=sys_svg([[ex1, ex2]]), choices=ch, answer=an,
                why="첫째 식 × 10, 둘째 식 × %d{로} 계수를 정수로 고쳐 풀면 x = %d, y = %d. 따라서 %d." % (m * n // gcd(m, n), x0, y0, ans), topic="계수가 소수·분수인 연립방정식", level="중")


def q6(r):
    while True:
        x0, y0 = r.randint(-3, 6), r.randint(-3, 6)
        if 0 in (x0, y0):
            continue
        a1, b1, a3, b3 = nz(r, -3, 4), nz(r, -3, 4), nz(r, -3, 4), nz(r, -3, 4)
        if a1 * b3 - a3 * b1 == 0:
            continue
        a, b = nz(r, -4, 5), nz(r, -4, 5)
        k2, k4 = nz(r, -3, 3), nz(r, -3, 3)       # 둘째 식 ax + k2 y = c2, 넷째 식 k4 x + by = c4
        c1, c3 = a1 * x0 + b1 * y0, a3 * x0 + b3 * y0
        c2, c4 = a * x0 + k2 * y0, k4 * x0 + b * y0
        if max(abs(c1), abs(c2), abs(c3), abs(c4)) < 30:
            break
    assert solve2(a1, b1, c1, a3, b3, c3) == (x0, y0)
    ky = pstr(P((k2, 0, 1))); ky = (" + " + ky) if k2 > 0 else (" " + M + " " + ky[1:])
    kx = pstr(P((k4, 1, 0)))
    e2 = "ax%s = %s" % (ky, fs(c2).replace("-", M))
    e4 = "%s + by = %s" % (kx, fs(c4).replace("-", M))
    fig = sys_svg([[eq(a1, b1, c1), e2], [e4, eq(a3, b3, c3)]])
    ask = r.choice(["a + b", "ab", "a − b"])
    ans = {"a + b": a + b, "ab": a * b, "a − b": a - b}[ask]
    wr = [a - b if ask != "a − b" else a + b, a * b if ask != "ab" else a + b, ans + 1, -ans, b - a, ans - 2]
    ch, an = mc(r, ans, wr)
    return dict(type="mc", prompt="다음 두 연립방정식의 해가 서로 같을 때, 상수 a, b에 대하여 %s의 값은?" % ask, figure=fig, choices=ch, answer=an,
                why="a, b가 없는 두 식 %s, %s{을} 연립하면 x = %d, y = %d. 대입하면 a = %d, b = %d." % (eq(a1, b1, c1), eq(a3, b3, c3), x0, y0, a, b),
                topic="해가 같은 두 연립방정식", level="중")


def q7(r):
    while True:
        x0, y0 = r.randint(-3, 6), r.randint(-3, 6)
        a1, b1, d1 = nz(r, -3, 4), nz(r, -3, 4), r.randint(-6, 6)
        a2, b2 = nz(r, -3, 4), nz(r, -3, 4)
        if a1 * b2 - a2 * b1 == 0 or x0 == y0:
            continue
        c = a1 * x0 + b1 * y0 + d1
        d2 = c - (a2 * x0 + b2 * y0)
        if abs(c) < 20 and abs(d2) < 15 and d2 != 0 and solve2(a1, b1, c - d1, a2, b2, c - d2) == (x0, y0):
            break
    e1 = pstr(P((a1, 1, 0), (b1, 0, 1), (d1, 0, 0)))
    e2 = pstr(P((a2, 1, 0), (b2, 0, 1), (d2, 0, 0)))
    ans = x0 * y0
    wr = [x0 + y0, x0 - y0, ans + 1, -ans, ans + 2, x0 * y0 * 2]
    ch, an = mc(r, ans, wr)
    return dict(type="mc", prompt="방정식 %s = %s = %d의 해를 x = a, y = b라 할 때, ab의 값은?" % (e1, e2, c), choices=ch, answer=an,
                why="%s = %d, %s = %d{을} 연립하면 x = %d, y = %d이므로 ab = %d." % (e1, c, e2, c, x0, y0, ans), topic="A = B = C 꼴의 방정식", level="중")


def q8(r):
    kind = r.choice(["many", "many", "none"])
    while True:
        p, q = nz(r, -4, 4), nz(r, -8, 8)
        a = nz(r, -4, 5)
        k = r.choice([2, 3, -2, -1, F(1, 2), -3])
        rr, b, s = k * a, k * p, k * q
        if all(F(v).denominator == 1 for v in (rr, b, s)):
            break
    if kind == "many":
        # ax + p y = q,  rr x + b y = s  (a, b 미지수)
        e1 = "ax %s %s = %d" % ("+" if p > 0 else M, pstr(P((abs(p), 0, 1))), q)
        e2 = "%s + by = %d" % (pstr(P((rr, 1, 0))), s)
        assert solve2(a, p, q, rr, b, s) is None and F(rr) / a == F(b) / p == F(s) / q
        ask = r.choice(["a + b", "ab"])
        ans = int(a + b) if ask == "a + b" else int(a * b)
        wr = [int(a - b), int(a * b) if ask == "a + b" else int(a + b), ans + 1, -ans, int(F(rr, 1) / k * 2 + b), ans - 1]
        ch, an = mc(r, ans, wr)
        prompt = "다음 연립방정식의 해가 무수히 많을 때, 상수 a, b에 대하여 %s의 값은?" % ask
        why = "두 일차방정식이 같아져야 하므로 첫째 식의 양변에 %s{을} 곱한 것이 둘째 식과 같다: a = %d, b = %d." % (fs(k), a, b)
    else:
        t = s + r.choice([1, 2, -1, 3, -2])
        e1 = "ax %s %s = %d" % ("+" if p > 0 else M, pstr(P((abs(p), 0, 1))), q)
        e2 = "%s %s %s = %d" % (pstr(P((rr, 1, 0))), "+" if b > 0 else M, pstr(P((abs(b), 0, 1))), t)
        assert solve2(a, p, q, rr, b, t) is None and F(q) / p != F(t) / b
        ans = int(a)
        wr = [int(-a), int(rr), int(a + 1), int(a - 1), int(b)]
        ch, an = mc(r, ans, wr)
        prompt = "다음 연립방정식의 해가 없을 때, 상수 a의 값은?"
        why = "x, y의 계수의 비는 같고 상수항의 비는 달라야 한다: [[a/%d]] = [[%d/%d]] ≠ [[%d/%d]]이므로 a = %d." % (rr, p, b, q, t, a)
    return dict(type="mc", prompt=prompt, figure=sys_svg([[e1, e2]]), choices=ch, answer=an, why=why.replace("[[", "").replace("]]", ""),
                topic="해가 무수히 많거나 없는 연립방정식", level="중")


def q9(r):
    while True:
        A = r.choice([5000, 6000, 7000, 8000, 4000]); B = r.choice([2000, 2500, 3000, 3500]); N = r.randint(10, 25)
        x = r.randint(2, N - 2)
        T = A * x + B * (N - x)
        sols = [t for t in range(0, N + 1) if A * t + B * (N - t) == T]
        if sols == [x] and A > B:
            break
    who = r.choice(["어른", "학생"])
    ans = x if who == "어른" else N - x
    ch, an = mc(r, ans, [N - ans, ans + 1, ans - 1, ans + 2, T // (A + B)], lo=0, hi=N - 1)      # 사람 수는 전체 N명보다 적게
    prompt = "어느 박물관의 입장료는 어른이 %d원, 학생이 %d원이다. 어른과 학생을 합하여 %d명이 입장하고 입장료로 모두 %d원을 냈을 때, 입장한 %s의 수는?" % (A, B, N, T, who)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="어른 x명, 학생 y명: x + y = %d, %dx + %dy = %d. x = %d, y = %d." % (N, A, B, T, x, N - x), topic="연립방정식의 활용(가격)", level="중상")


def q10(r):
    while True:
        v1, v2 = r.choice([2, 3, 4, 5]), r.choice([6, 8, 9, 10, 12])
        x, y = r.randint(1, 8), r.randint(1, 10)
        T = F(x, v1) + F(y, v2)
        mins = T * 60
        if mins.denominator == 1 and 30 <= mins <= 240 and mins % 60 != 0 and x + y >= 7:      # 보기 5개가 모두 전체 거리보다 짧게 나오도록
            break
    D = x + y
    h, m = divmod(int(mins), 60)
    ts = ("%d시간 %d분" % (h, m)) if h else "%d분" % m
    assert solve2(1, 1, D, F(1, v1), F(1, v2), T) == (x, y)
    ask = r.choice(["걸어간", "뛰어간"])
    ans = x if ask == "걸어간" else y
    ch, an = mc(r, ans, [D - ans, ans + 1, ans - 1, ans + 2, int(T * v1)], lo=0, hi=D - 1, fmt=lambda v: fs(v) + " km")      # 전체 거리보다 짧게
    prompt = "집에서 %d km 떨어진 도서관까지 가는데 처음에는 시속 %d km로 걷다가 도중에 시속 %d km로 뛰어갔더니 모두 %s{이} 걸렸다. %s 거리는?" % (D, v1, v2, ts, ask)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="걸은 거리 x km, 뛴 거리 y km: x + y = %d, [[x/%d]] + [[y/%d]] = %s. x = %d, y = %d." % (D, v1, v2, plain(T), x, y), topic="연립방정식의 활용(거리·속력·시간)", level="중상")


def q11(r):
    while True:
        a, b = nz(r, -4, 5), nz(r, -4, 5)
        p, q = nz(r, -4, 5), nz(r, -4, 5)
        if a * a == b * b or p * p == q * q:
            continue
        c1, c2 = b * p + a * q, a * p + b * q          # 바꾼 식: bx + ay = c1, ax + by = c2 의 해 (p, q)
        sol = solve2(a, b, c1, b, a, c2)
        if sol and all(v.denominator == 1 for v in sol) and abs(c1) < 30 and abs(c2) < 30 and sol != (p, q):
            break
    # a, b 를 다시 구해 확인
    assert solve2(q, p, c1, p, q, c2) == (a, b)
    x0, y0 = sol
    fig = sys_svg([["ax + by = %s" % fs(c1).replace("-", M), "bx + ay = %s" % fs(c2).replace("-", M)]])
    ans = pair(x0, y0)
    cand = [pair(p, q), pair(q, p), pair(y0, x0), pair(-x0, y0), pair(x0, -y0), pair(a, b), pair(-x0, -y0), pair(x0 + 1, y0), pair(x0, y0 - 1), pair(x0 - 1, y0 + 1)]
    ch, an = mcs(r, ans, cand)
    prompt = "연립방정식 [그림]에서 a와 b를 서로 바꾸어 놓고 풀었더니 해가 x = %d, y = %d이었다. 처음 연립방정식의 해는? (단, a, b는 상수)" % (p, q)
    prompt = prompt.replace("연립방정식 [그림]에서", "다음 연립방정식에서")
    return dict(type="mc", prompt=prompt, figure=fig, choices=ch, answer=an,
                why="바꾼 연립방정식 bx + ay = %d, ax + by = %d에 x = %d, y = %d{을} 대입하여 풀면 a = %d, b = %d. 처음 연립방정식의 해는 %s." % (c1, c2, p, q, a, b, ans),
                topic="잘못 보고 푼 연립방정식", level="상")


def q12(r):
    while True:
        N = r.choice([500, 600, 700, 800, 900, 1000, 1200])
        p, q = r.choice([4, 5, 6, 8, 10, 12, 15]), r.choice([2, 3, 4, 5, 6, 8, 10])
        x = r.randrange(100, N - 100, 10)
        y = N - x
        if (x * p) % 100 or (y * q) % 100:
            continue
        d = x * p // 100 - y * q // 100
        if d == 0:
            continue
        sols = [t for t in range(0, N + 1) if (t * p) % 100 == 0 and F(t * p, 100) - F((N - t) * q, 100) == d]
        if sols == [x]:
            break
    ans = x + x * p // 100
    wr = [x, y - y * q // 100, ans + d, x + d, N + d - ans]
    ch, an = mc(r, ans, wr, lo=0)
    prompt = ("어느 중학교의 작년 전체 학생 수는 %d명이었다. 올해는 작년에 비하여 남학생은 %d%% 늘고, 여학생은 %d%% 줄어서 전체 학생 수가 %d명 %s. 올해의 남학생 수는?") % (
        N, p, q, abs(d), "늘었다" if d > 0 else "줄었다")
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="작년 남학생 x명, 여학생 y명: x + y = %d, [[%d/100]]x − [[%d/100]]y = %d. x = %d, y = %d이므로 올해 남학생은 %d명." % (N, p, q, d, x, y, ans),
                topic="연립방정식의 활용(증가·감소)", level="상")


# ---------------- 서답·서술
def s13(r):
    while True:
        m = r.choice([2, 3, -1, -2]); y0 = nz(r, -4, 4); x0 = m * y0
        p, q = nz(r, -3, 4), nz(r, -3, 4)
        c = p * x0 + q * y0
        u, v = nz(r, -3, 4), nz(r, -3, 4)
        e = r.randint(-5, 5)
        k = u * x0 + v * y0 - e
        if p * m + q != 0 and abs(c) < 30 and abs(k) < 40 and u * q - v * p != 0:
            break
    rhs = "k" if e == 0 else ("k %s %d" % ("+" if e > 0 else M, abs(e)))
    fig = sys_svg([["%s = %s" % (pstr(P((u, 1, 0), (v, 0, 1))), rhs), eq(p, q, c)]])
    rel = "x의 값이 y의 값의 %d배" % m if m > 0 else ("x의 값과 y의 값의 합이 0" if m == -1 else "x의 값이 y의 값의 %d배" % m)
    prompt = "다음 연립방정식을 만족시키는 %s일 때, 상수 k의 값을 구하시오." % rel
    return dict(type="short", prompt=prompt, figure=fig, answer=str(k), accept=[str(k)],
                why="x = %s를 %s에 대입하면 y = %d, x = %d. 첫째 식에 대입하면 k = %d." % (pstr(P((m, 0, 1))), eq(p, q, c), y0, x0, k), topic="조건이 있는 연립방정식", level="중")


def s14(r):
    kind = r.choice(["diff", "mult"])
    while True:
        a, b = r.randint(1, 9), r.randint(1, 9)
        if a == b:
            continue
        n, rev = 10 * a + b, 10 * b + a
        if kind == "diff":
            s, d = a + b, rev - n
            sols = [(t, u) for t in range(1, 10) for u in range(0, 10) if t + u == s and (10 * u + t) - (10 * t + u) == d]
            cond = "이 수의 십의 자리 숫자와 일의 자리 숫자를 바꾼 수는 처음 수보다 %d만큼 %s" % (abs(d), "크다" if d > 0 else "작다")
            e2 = "(10y + x) − (10x + y) = %d" % d
        else:
            mlt = r.choice([2, 3]); e = rev - mlt * n
            if abs(e) > 30 or e == 0:
                continue
            s = a + b
            sols = [(t, u) for t in range(1, 10) for u in range(0, 10) if t + u == s and 10 * u + t == mlt * (10 * t + u) + e]
            cond = "십의 자리 숫자와 일의 자리 숫자를 바꾼 수는 처음 수의 %d배보다 %d만큼 %s" % (mlt, abs(e), "크다" if e > 0 else "작다")
            e2 = "10y + x = %d(10x + y) %s %d" % (mlt, "+" if e > 0 else M, abs(e))
        if sols == [(a, b)]:
            break
    prompt = "각 자리의 숫자의 합이 %d인 두 자리 자연수가 있다. %s. 처음 수를 구하시오. (풀이 과정을 쓰시오.)" % (s, cond)
    model = "처음 수의 십의 자리 숫자를 x, 일의 자리 숫자를 y라 하면 x + y = %d, %s. 연립하여 풀면 x = %d, y = %d이므로 처음 수는 %d." % (s, e2, a, b, n)
    return dict(type="essay", prompt=prompt, answer=str(n), h=44, model=model,
                keyPoints=["x + y = %d" % s, e2, "x = %d, y = %d" % (a, b), "%d" % n],
                rubric=[{"text": "연립방정식 x + y = %d, %s{을} 세움" % (s, e2), "points": 3},
                        {"text": "연립방정식을 풀어 x = %d, y = %d" % (a, b), "points": 3}, {"text": "처음 수 %d" % n, "points": 2}],
                topic="연립방정식의 활용(자리의 숫자)", level="중상")


def s15(r):
    pairs = [(10, 15), (12, 24), (6, 12), (20, 30), (12, 6), (10, 40), (20, 5), (30, 15), (18, 9), (24, 8), (12, 4), (36, 12), (28, 21), (15, 10), (40, 10), (9, 18), (14, 35), (21, 28)]
    while True:
        a, b = r.choice(pairs)
        T = F(a * b, a + b)
        m = r.randint(2, a - 1)
        n = b * (1 - F(m, a))
        if T.denominator == 1 and n.denominator == 1 and m != T and n != T and n > 1:        # 1일이면 식에 1y 가 생긴다
            break
    T, n = int(T), int(n)
    sol = solve2(T, T, 1, m, n, 1)
    assert sol == (F(1, a), F(1, b))
    who = r.choice(["A", "B"])
    ans = a if who == "A" else b
    prompt = ("어떤 일을 A와 B가 함께 하면 %d일 만에 끝낼 수 있고, A가 %d일 동안 일한 후 나머지를 B가 %d일 동안 일하여 끝낼 수도 있다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 전체 일의 양을 1, A와 B가 하루 동안 하는 일의 양을 각각 x, y라 할 때, 연립방정식을 세우시오.\n(2) 이 일을 %s가 혼자 하면 며칠 만에 끝낼 수 있는지 구하시오.") % (T, m, n, who)
    model = "(1) %dx + %dy = 1, %dx + %dy = 1. (2) 연립하여 풀면 x = 1/%d, y = 1/%d. 따라서 %s 혼자 하면 %d일." % (T, T, m, n, a, b, who, ans)
    return dict(type="essay", prompt=prompt, answer="(1) %dx + %dy = 1, %dx + %dy = 1 (2) %d일" % (T, T, m, n, ans), h=56, model=model,
                keyPoints=["%dx + %dy = 1" % (T, T), "%dx + %dy = 1" % (m, n), "x = 1/%d, y = 1/%d" % (a, b), "%d일" % ans],
                rubric=[{"text": "(1) %dx + %dy = 1" % (T, T), "points": 2}, {"text": "(1) %dx + %dy = 1" % (m, n), "points": 2},
                        {"text": "(2) 연립방정식을 풀어 x = 1/%d, y = 1/%d" % (a, b), "points": 3}, {"text": "(2) 답 %d일" % ans, "points": 3}],
                topic="연립방정식의 활용(일의 양)", level="상")


def s16(r):
    while True:
        y = r.choice([15, 18, 20, 24, 25, 30, 32, 35, 40]); x = r.choice(range(100, 301, 20))
        L1, L2, L3 = r.sample(range(200, 1801, 20), 3)
        t1, t2 = F(x + L1, y), F(x + L2, y)
        hid = F(L3 - x, y)
        if t1.denominator == 1 and t2.denominator == 1 and hid.denominator == 1 and L3 > x + 100 and abs(t1 - t2) >= 8:
            break
    assert solve2(1, -int(t1), -L1, 1, -int(t2), -L2) == (x, y)
    prompt = ("일정한 속력으로 달리는 기차가 길이 %d m인 터널을 완전히 통과하는 데 %d초가 걸리고, 같은 속력으로 길이 %d m인 다리를 완전히 건너는 데 %d초가 걸린다. "
              "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 기차의 길이를 x m, 기차의 속력을 초속 y m라 할 때, 연립방정식을 세우시오.\n"
              "(2) 기차의 길이와 속력을 구하고, 이 기차가 같은 속력으로 길이 %d m인 터널을 지날 때 기차가 터널 안에 완전히 가려져 보이지 않는 시간은 몇 초인지 구하시오.") % (L1, t1, L2, t2, L3)
    model = ("(1) 기차가 완전히 통과하려면 (터널의 길이 + 기차의 길이)만큼 달려야 하므로 x + %d = %dy, x + %d = %dy. "
             "(2) 두 식을 빼면 %dy = %d, y = %d, x = %d. 기차가 완전히 가려져 있는 동안 달리는 거리는 %d − %d = %d m이므로 %d ÷ %d = %d초.") % (
        L1, t1, L2, t2, abs(t1 - t2), abs(L1 - L2), y, x, L3, x, L3 - x, L3 - x, y, hid)
    return dict(type="essay", prompt=prompt, answer="(1) x + %d = %dy, x + %d = %dy (2) 길이 %d m, 초속 %d m, %d초" % (L1, t1, L2, t2, x, y, hid), h=74, model=model,
                keyPoints=["x + %d = %dy" % (L1, t1), "x + %d = %dy" % (L2, t2), "y = %d" % y, "x = %d" % x, "%d초" % hid],
                rubric=[{"text": "(1) x + %d = %dy" % (L1, t1), "points": 3}, {"text": "(1) x + %d = %dy" % (L2, t2), "points": 3},
                        {"text": "(2) 속력 초속 %d m" % y, "points": 2}, {"text": "(2) 기차의 길이 %d m" % x, "points": 3},
                        {"text": "(2) 가려져 보이지 않는 시간 (%d − %d) ÷ %d = %d초" % (L3, x, y, hid), "points": 3}],
                topic="연립방정식의 활용(기차와 터널)", level="최상")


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
