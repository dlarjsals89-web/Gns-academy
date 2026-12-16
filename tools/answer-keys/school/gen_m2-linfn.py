#!/usr/bin/env python3
"""중2-05 일차함수와 그래프 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 8)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

META = dict(unit="m2-linfn", tag="중2-05", title="일차함수와 그래프", grade="중2")
M = "−"
import re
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




# ---------------- 좌표평면 그림
def _clip(a, b, xr, yr, vertical=None):
    """y = ax + b (또는 x = vertical) 를 사각형 xr × yr 에 잘라 양 끝점"""
    if vertical is not None:
        return (F(vertical), F(yr[0])), (F(vertical), F(yr[1]))
    pts = []
    for X in xr:
        Y = a * F(X) + b
        if yr[0] <= Y <= yr[1]:
            pts.append((F(X), Y))
    if a != 0:
        for Y in yr:
            X = (F(Y) - b) / a
            if xr[0] <= X <= xr[1]:
                pts.append((X, F(Y)))
    pts = sorted(set(pts))
    return (pts[0], pts[-1]) if len(pts) >= 2 else None


def plane_svg(xr, yr, lines=(), pts=(), ticks=(), unit=None, size=170, grid=False, extra=""):
    """lines: [(a, b) 또는 ('v', c) 또는 ('h', c)], pts: [(x, y, 글자, dx, dy, 점선여부)], ticks: [('x'|'y', 값, 글자)]"""
    xr, yr = (F(xr[0]), F(xr[1])), (F(yr[0]), F(yr[1]))
    s = unit or min(size / float(xr[1] - xr[0]), size / float(yr[1] - yr[0]))
    pad = 14
    X = lambda x: pad + float(F(x) - xr[0]) * s
    Y = lambda y: pad + float(yr[1] - F(y)) * s
    W, H = X(xr[1]) + pad, Y(yr[0]) + pad
    t = []
    if grid:
        for gx in range(int(xr[0]), int(xr[1]) + 1):
            t.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#bbb" stroke-width="0.5"/>' % (X(gx), Y(yr[0]), X(gx), Y(yr[1])))
        for gy in range(int(yr[0]), int(yr[1]) + 1):
            t.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#bbb" stroke-width="0.5"/>' % (X(xr[0]), Y(gy), X(xr[1]), Y(gy)))
    t.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1"/>' % (X(xr[0]), Y(0), X(xr[1]) + 6, Y(0)))
    t.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1"/>' % (X(0), Y(yr[0]), X(0), Y(yr[1]) - 6))
    t.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#000"/>' % (X(xr[1]) + 8, Y(0), X(xr[1]) + 2, Y(0) - 3, X(xr[1]) + 2, Y(0) + 3))
    t.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#000"/>' % (X(0), Y(yr[1]) - 8, X(0) - 3, Y(yr[1]) - 2, X(0) + 3, Y(yr[1]) - 2))
    t.append('<text x="%.1f" y="%.1f" font-size="11" font-style="italic">x</text>' % (X(xr[1]) + 2, Y(0) + 13))
    t.append('<text x="%.1f" y="%.1f" font-size="11" font-style="italic">y</text>' % (X(0) + 5, Y(yr[1]) - 2))
    t.append('<text x="%.1f" y="%.1f" font-size="11" font-style="italic">O</text>' % (X(0) - 11, Y(0) + 12))
    for ln in lines:
        if ln[0] == "v":
            seg = _clip(None, None, xr, yr, vertical=ln[1])
        elif ln[0] == "h":
            seg = _clip(F(0), F(ln[1]), xr, yr)
        else:
            seg = _clip(F(ln[0]), F(ln[1]), xr, yr)
        if seg:
            (x1, y1), (x2, y2) = seg
            t.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1.4"/>' % (X(x1), Y(y1), X(x2), Y(y2)))
    for p in pts:
        x, y, lab, dx, dy, dash = p
        if dash:
            t.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="0.7" stroke-dasharray="3,2"/>' % (X(x), Y(y), X(x), Y(0)))
            t.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="0.7" stroke-dasharray="3,2"/>' % (X(x), Y(y), X(0), Y(y)))
        t.append('<circle cx="%.1f" cy="%.1f" r="2.4" fill="#000"/>' % (X(x), Y(y)))
        if lab:
            t.append('<text x="%.1f" y="%.1f" font-size="11">%s</text>' % (X(x) + dx, Y(y) + dy, lab.replace("-", "−")))
    for tk in ticks:
        ax, v, lab = tk[:3]
        flip = len(tk) > 3 and tk[3]      # 점선과 겹치지 않게 축의 반대쪽에 쓴다
        if ax == "x":
            dxl = 0
            if not flip:      # [U 2라운드] 축 아래 글자 자리를 직선이 지나가면 글자를 옆으로 비킨다
                for ln in lines:
                    if ln[0] not in ("v", "h") and ln[0] != 0 and F(ln[0]) * F(v) + F(ln[1]) == 0:
                        xl = X(F(v) - F(9.0 / s) / F(ln[0]))
                        if abs(xl - X(v)) < 9:
                            dxl = 7 if ln[0] > 0 else -7
            t.append('<text x="%.1f" y="%.1f" font-size="11" stroke="#fff" stroke-width="3" stroke-linejoin="round" paint-order="stroke" text-anchor="middle">%s</text>' % (X(v) + dxl, Y(0) + (-5 if flip else 13), lab.replace("-", "−")))
        else:
            dyl = 0
            if not flip:      # [U 2라운드] 축 왼쪽 글자 자리를 직선이 지나가면 글자를 위/아래로 비킨다
                for ln in lines:
                    if ln[0] not in ("v", "h") and ln[0] != 0:
                        yl = Y(F(ln[0]) * F(-8.0 / s) + F(ln[1]))
                        if abs(yl - Y(v)) < 7:
                            dyl = -5 if ln[0] > 0 else 6
            t.append('<text x="%.1f" y="%.1f" font-size="11" stroke="#fff" stroke-width="3" stroke-linejoin="round" paint-order="stroke" text-anchor="%s">%s</text>' % (X(0) + (5 if flip else -4), Y(v) + 4 + dyl, "start" if flip else "end", lab.replace("-", "−")))
    t.append(extra)
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W + 8, H, W + 8, H, "".join(t))


def quads(a, b):
    """y = ax + b 가 지나는 사분면 (x절편·y축 근처와 아주 먼 곳의 점으로 판정)"""
    a, b = F(a), F(b)
    xs = [F(10 ** 6), F(-10 ** 6), F(1, 10 ** 6), F(-1, 10 ** 6)]
    if a != 0:
        x0 = -b / a
        xs += [x0 + F(1, 10 ** 6), x0 - F(1, 10 ** 6)]
    out = set()
    for x in xs:
        y = a * x + b
        if x > 0 and y > 0: out.add(1)
        if x < 0 and y > 0: out.add(2)
        if x < 0 and y < 0: out.add(3)
        if x > 0 and y < 0: out.add(4)
    return out

QN = {1: "제1사분면", 2: "제2사분면", 3: "제3사분면", 4: "제4사분면"}


def yfx(a, b, var="x"):
    return "y = " + pstr(P((a, 1), (b, 0)), (var,))


def pn(x):
    """풀이용: 음수는 괄호로 (−5)"""
    t = fs(x).replace("-", M)
    return "(%s)" % t if F(x) < 0 else t


def nz(r, lo, hi, ex=()):
    while True:
        v = r.randint(lo, hi)
        if v != 0 and v not in ex:
            return v


def rfrac(r, nums=(1, 2, 3, 4, 5), dens=(1, 2, 3, 4)):
    while True:
        v = F(r.choice(nums) * r.choice([1, -1]), r.choice(dens))
        if v != 0:
            return v


def pl(t):
    """풀이·정답표용: [[3/2]]x → (3/2)x, [[3/2]] → 3/2"""
    t = re.sub(r"\[\[([^\[\]]+?)/([^\[\]]+?)\]\](?=[a-z])", r"(\1/\2)", t)
    return t.replace("[[", "").replace("]]", "")


def pt(x, y):
    return "(%s, %s)" % (fs(x), fs(y))


# ---------------- 선택형
def q1(r):
    def tr(k):
        if k == 0:
            a, b = rfrac(r), r.randint(-6, 6); return yfx(a, b)
        if k == 1:
            a, c = nz(r, -3, 4), r.randint(-5, 5); bb = nz(r, -3, 3)
            Q = add(mul(P((a, 1)), P((1, 1), (-bb, 0))), P((-a, 2), (c, 0)))
            assert max(k_[0] for k_ in Q) == 1
            return "y = %sx(x %s %d) %s %sx^2%s" % ("" if a == 1 else (M if a == -1 else str(a).replace("-", M)), M if bb > 0 else "+", abs(bb), M if a > 0 else "+", "" if abs(a) == 1 else abs(a), (" + %d" % c) if c > 0 else ((" %s %d" % (M, -c)) if c else ""))
        if k == 2:
            v = r.choice([40, 50, 60, 4, 3]); return "시속 %d km로 x시간 달린 거리 y km" % v if v > 10 else "시속 x km로 %d시간 걸은 거리 y km" % v
        if k == 3:
            return "한 권에 %d원인 공책 x권의 값 y원" % r.choice([500, 800, 1200, 900])
        if k == 4:
            return "둘레가 %d cm인 직사각형의 가로 x cm, 세로 y cm" % r.choice([20, 24, 30, 16])
        return "%d L의 물에서 1분에 %d L씩 뺄 때, x분 후 남은 물 y L" % (r.choice([20, 24, 30]), r.choice([2, 3]))

    def fa(k):
        if k == 0:
            return "y = [[%d/x]]" % r.choice([2, 3, 5, 6])
        if k == 1:
            return "y = x^2 %s %d" % (r.choice(["+", M]), r.randint(1, 5))
        if k == 2:
            return "y = %d" % nz(r, -5, 7)
        if k == 3:
            return "한 변이 x cm인 정사각형의 넓이 y cm^2"
        if k == 4:
            return "넓이가 %d cm^2인 직사각형의 가로 x cm, 세로 y cm" % r.choice([12, 20, 24, 30])
        if k == 5:
            c = r.choice([2, 3, 4]); e = r.randint(1, 5)
            return "y = %d(x + %d) %s %dx" % (c, e, M, c)
        return "xy = %d" % r.choice([4, 6, 8, 12])
    want = r.random() < 0.6
    # 보기 5개는 서로 다른 유형으로(같은 문장에 숫자만 다른 보기가 겹치지 않게)
    if want:
        good = tr(r.randint(0, 5)); others = [fa(k) for k in r.sample(range(7), 4)]
    else:
        good = fa(r.randint(0, 6)); others = [tr(k) for k in r.sample(range(6), 4)]
    ch, an = mcs(r, good, others)
    return dict(type="mc", prompt="다음 중 y가 x의 일차함수인 것은?" if want else "다음 중 y가 x의 일차함수가 아닌 것은?", choices=ch, answer=an,
                why="y = ax + b (a ≠ 0) 꼴로 나타낼 수 있는지 본다. %s: %s." % ("일차함수" if want else "일차함수가 아닌 것", good), topic="일차함수의 뜻", level="하")


def q2(r):
    while True:
        a, b = nz(r, -4, 5), nz(r, -6, 6)
        p, s = nz(r, -3, 4), nz(r, -4, 4)
        if p != s:
            break
    q = a * p + b
    ans = a * s + b
    ch, an = mc(r, ans, [-a * s + b, a * s - b, ans + a, ans - 1, a + b])
    bs = ("+ %d" % b) if b > 0 else ("%s %d" % (M, -b))
    return dict(type="mc", prompt="일차함수 f(x) = ax %s에 대하여 f(%d) = %d일 때, f(%d)의 값은? (단, a는 상수)" % (bs, p, q, s), choices=ch, answer=an,
                why="f(%d) = %d{을} 이용하면 a = %d. f(x) = %s이므로 f(%d) = %d." % (p, q, a, pstr(P((a, 1), (b, 0)), ("x",)), s, ans), topic="함숫값", level="하")


def q3(r):
    while True:
        a, b = nz(r, -4, 4), nz(r, -6, 6)
        ask = r.choice(["k", "m"])
        if ask == "k":
            p = nz(r, -4, 4); k = a * p + b
            ans = k; wr = [a * p - b, -k, k + 1, a * (p + b), k - 2]
            prompt = "일차함수 y = %s의 그래프를 y축의 방향으로 %d만큼 평행이동한 그래프가 점 (%d, k)를 지날 때, k의 값은?" % (pstr(P((a, 1)), ("x",)), b, p)
        else:
            m = nz(r, -4, 4); k = a * m + b
            ans = m; wr = [F(k + b, a), -m, m + 1, m - 1, F(k, a)]
            prompt = "일차함수 y = %s의 그래프를 y축의 방향으로 %d만큼 평행이동한 그래프가 점 (m, %d)를 지날 때, m의 값은?" % (pstr(P((a, 1)), ("x",)), b, k)
        if abs(k) < 25:
            break
    ch, an = mc(r, ans, wr)
    return dict(type="mc", prompt=J(prompt.replace("%d)를" % k if ask == "m" else "k)를", ("%d){을}" % k) if ask == "m" else "k){을}")), choices=ch, answer=an,
                why="평행이동한 그래프는 %s. 대입하면 %s." % (yfx(a, b), ("k = %d" % k) if ask == "k" else ("m = %d" % m)), topic="평행이동", level="하")


def q4(r):
    while True:
        a = rfrac(r, (1, 2, 3, 4, 5), (2, 3, 4, 5)); b = nz(r, -8, 8)
        xi = -F(b) / a
        if xi.denominator == 1 and a.denominator > 1:
            break
    ask = r.choice(["합", "곱", "차"])
    ans = {"합": xi + b, "곱": xi * b, "차": xi - b}[ask]
    wr = [{"합": -xi + b, "곱": -xi * b, "차": xi + b}[ask], {"합": xi - b, "곱": xi + b, "차": -xi - b}[ask], ans + 1, -ans, F(b) / a + b]
    ch, an = mc(r, ans, wr)
    q = {"합": "m + n", "곱": "mn", "차": "m − n"}[ask]
    return dict(type="mc", prompt="일차함수 %s의 그래프의 x절편을 m, y절편을 n이라 할 때, %s의 값은?" % (yfx(a, b), q), choices=ch, answer=an,
                why="y = 0일 때 x = %s이므로 m = %s, n = %d. %s = %s." % (plain(xi), plain(xi), b, q, plain(ans)), topic="x절편과 y절편", level="하")


def q5(r):
    while True:
        x1, x2, x3 = sorted(r.sample(range(-4, 6), 3))
        s = rfrac(r, (1, 2, 3), (1, 2))
        y1 = r.randint(-5, 5)
        y2, y3 = y1 + s * (x2 - x1), y1 + s * (x3 - x1)
        if y2.denominator == 1 and y3.denominator == 1 and abs(y3) < 15:
            break
    k = y2
    pos = r.choice([1, 2])
    if pos == 1:
        pts_ = "(%d, %d), (%d, k), (%d, %d)" % (x1, y1, x2, x3, y3)
    else:
        pts_ = "(%d, %d), (%d, %d), (%d, k)" % (x1, y1, x2, y2, x3); k = y3
    ch, an = mc(r, k, [k + 1, k - 1, -k, k + 2, y1 + y3 - k if pos == 1 else k - 2])
    return dict(type="mc", prompt="세 점 %s{이} 한 직선 위에 있을 때, k의 값은?" % pts_, choices=ch, answer=an,
                why="세 점 중 어느 두 점을 골라도 기울기가 %s{로} 같아야 하므로 k = %s." % (fs(s), fs(k)), topic="세 점이 한 직선 위에 있을 조건", level="중")


def stmt(r, a, b, kind, truth):
    xi = -F(b) / a
    if kind == "slope":
        return "기울기는 %s이다." % fs(a if truth else (-a if r.random() < 0.5 else 1 / a))
    if kind == "int":
        xv, yv = (xi, b) if truth else (r.choice([(F(b) / a, b), (xi, -F(b)), (-xi, -F(b))]))
        if not truth and (xv, yv) == (xi, b):
            xv = xi + 1
        return "x절편은 %s, y절편은 %s이다." % (fs(xv), fs(yv))
    if kind == "quad":
        miss = ({1, 2, 3, 4} - quads(a, b)).pop()
        q = miss if truth else r.choice([k for k in (1, 2, 3, 4) if k != miss])
        return "%s{을} 지나지 않는다." % QN[q]
    if kind == "inc":
        d = a.denominator * r.choice([1, 2])
        ch_ = a * d
        word = "증가" if ch_ > 0 else "감소"
        if not truth:
            word = "감소" if word == "증가" else "증가"
        return "x의 값이 %d만큼 증가할 때, y의 값은 %s만큼 %s한다." % (d, fs(abs(ch_)), word)
    if kind == "par":
        m = a if truth else -a
        return "그래프는 %s의 그래프와 평행하다." % yfx(m, r.choice([v_ for v_ in (1, -2, 3, 5) if v_ != b]))
    if kind == "dir":
        up = a > 0
        if not truth:
            up = not up
        return "오른쪽 %s로 향하는 직선이다." % ("위" if up else "아래")
    if kind == "pt":
        px = a.denominator * r.choice([1, -1, 2])
        py = a * px + b
        return "점 (%d, %s){을} 지난다." % (px, fs(py if truth else py + r.choice([1, -1, 2])))


def q6(r):
    while True:
        a = rfrac(r, (1, 2, 3, 4), (1, 2, 3)); b = nz(r, -6, 6)
        if (F(b) / a).denominator == 1:
            break
    kinds = r.sample(["slope", "int", "quad", "inc", "par", "dir", "pt"], 5)
    bad = r.randrange(5)
    sts = [J(stmt(r, a, b, k, i != bad)) for i, k in enumerate(kinds)]
    # 검산: 문장을 수식으로 다시 확인
    for i, (k, s) in enumerate(zip(kinds, sts)):
        truth = i != bad
        if k == "pt":
            m = re.search(r"점 \((-?\d+), (.+?)\)", s); px = int(m.group(1)); py = parse_fs(m.group(2))
            assert (a * px + b == py) == truth
        if k == "quad":
            q = int(re.search(r"제(\d)사분면", s).group(1)); assert (q not in quads(a, b)) == truth
    ch, an = mc(r, bad, [i for i in range(5) if i != bad], fmt=lambda i: sts[i])
    return dict(type="mc", prompt="일차함수 %s의 그래프에 대한 설명으로 옳지 않은 것은?" % yfx(a, b), choices=ch, answer=an,
                why="기울기 %s, x절편 %s, y절편 %d. 옳지 않은 것: %s" % (plain(a), plain(-F(b) / a), b, sts[bad]), topic="일차함수의 그래프의 성질", level="중")


def parse_fs(t):
    t = t.replace(M, "-")
    m = re.fullmatch(r"(-?)\[\[(\d+)/(\d+)\]\]", t)
    if m:
        return F(int(m.group(2)), int(m.group(3))) * (-1 if m.group(1) else 1)
    return F(int(t))


CONDS = [("ab < 0, a > b", 1, -1), ("ab < 0, a < b", -1, 1), ("ab > 0, a + b < 0", -1, -1), ("ab > 0, a + b > 0", 1, 1),
         ("a > 0, b < 0", 1, -1), ("a < 0, b > 0", -1, 1)]
LINES = [("bx − a", lambda a, b: (b, -a)), ("ax − b", lambda a, b: (a, -b)), ("−ax + b", lambda a, b: (-a, b)),
         ("abx + b", lambda a, b: (a * b, b)), ("[[b/a]]x + a", lambda a, b: (F(b) / a, a)), ("−bx − a", lambda a, b: (-b, -a)),
         ("ax + b", lambda a, b: (a, b)), ("bx + a", lambda a, b: (b, a)), ("−ax − b", lambda a, b: (-a, -b)), ("[[a/b]]x − b", lambda a, b: (F(a) / b, -b)),
         ("−abx + a", lambda a, b: (-a * b, a)), ("bx − ab", lambda a, b: (b, -a * b))]


def q7(r):
    while True:
        cond, sa, sb = r.choice(CONDS[:4])
        lt, fn = r.choice(LINES)
        misses = set()
        for A in (1, 2, 5, F(1, 3)):
            for B in (1, 3, F(1, 2), 7):
                aa, bb = sa * F(A), sb * F(B)
                # 조건 확인
                ok = {"ab < 0, a > b": aa * bb < 0 and aa > bb, "ab < 0, a < b": aa * bb < 0 and aa < bb, "ab > 0, a + b < 0": aa * bb > 0 and aa + bb < 0,
                      "ab > 0, a + b > 0": aa * bb > 0 and aa + bb > 0, "a > 0, b < 0": aa > 0 and bb < 0, "a < 0, b > 0": aa < 0 and bb > 0}[cond]
                assert ok
                m_, c_ = fn(aa, bb)
                misses.add(frozenset({1, 2, 3, 4} - quads(m_, c_)))
        if len(misses) == 1:
            break
    miss, = misses
    q, = miss
    opts = [QN[k] for k in (1, 2, 3, 4)] + ["제1사분면과 제3사분면"]
    ch, an = mc(r, q - 1, [k for k in range(5) if k != q - 1], fmt=lambda i: opts[i])
    return dict(type="mc", prompt="두 상수 a, b에 대하여 %s일 때, 일차함수 y = %s의 그래프가 지나지 않는 사분면은?" % (cond, lt), choices=ch, answer=an,
                why="조건에서 a %s 0, b %s 0. 기울기와 y절편의 부호를 보면 %s{을} 지나지 않는다." % (">" if sa > 0 else "<", ">" if sb > 0 else "<", QN[q]),
                topic="기울기와 y절편의 부호", level="중")


def q8(r):
    while True:
        x1, x2 = r.sample(range(-4, 6), 2)
        y1, y2 = r.randint(-6, 6), r.randint(-6, 6)
        if y1 == y2:
            continue
        a = F(y2 - y1, x2 - x1); b = y1 - a * x1
        if b != 0 and b.denominator == 1 and abs(a.numerator) <= 6:
            break
    xi = -b / a
    ask = r.choice(["x절편", "y절편"])
    ans = xi if ask == "x절편" else b
    wr = [b if ask == "x절편" else xi, -ans, ans + 1, b / a, a, ans - 1]
    ch, an = mc(r, ans, wr)
    return dict(type="mc", prompt="두 점 (%d, %d), (%d, %d){을} 지나는 일차함수의 그래프의 %s{은}?" % (x1, y1, x2, y2, ask), choices=ch, answer=an,
                why="기울기 = (y의 값의 증가량)/(x의 값의 증가량) = %s/%s = %s, 식 %s. %s{은} %s." % (pn(y2 - y1), pn(x2 - x1), plain(a), pl(yfx(a, b)), ask, plain(ans)), topic="일차함수의 식 구하기", level="중")


def q9(r):
    while True:
        p = nz(r, -4, 4); q = nz(r, -4, 4)          # x절편 p, y절편 q
        a = -F(q, p)
        sx, sy = nz(r, -4, 4), r.randint(-5, 5)
        b2 = sy - a * sx
        xi2 = -b2 / a
        if b2 != 0 and b2 != q and abs(b2) < 15 and abs(xi2) < 20:      # b2 = q 이면 그림의 직선과 같은 직선이 되어 '평행'이 아니다
            break
    fig = plane_svg((min(p, 0) - 1.5, max(p, 0) + 1.5), (min(q, 0) - 1.5, max(q, 0) + 1.5), lines=[(a, q)],
                    ticks=[("x", p, str(p)), ("y", q, str(q))], unit=26)
    ask = r.choice(["x절편", "y절편"])
    ans = xi2 if ask == "x절편" else b2
    wr = [b2 if ask == "x절편" else xi2, -ans, ans + 1, ans - 1, sy + a * sx]
    ch, an = mc(r, ans, wr)
    return dict(type="mc", prompt="오른쪽 그림과 같은 일차함수의 그래프와 평행하고, 점 (%d, %d){을} 지나는 직선의 %s{은}?" % (sx, sy, ask), figure=fig, choices=ch, answer=an,
                why="그림의 직선은 x절편 %d, y절편 %d이므로 기울기 %s. 평행한 직선 %s의 %s{은} %s." % (p, q, plain(a), pl(yfx(a, b2)), ask, plain(ans)), topic="평행한 직선의 식", level="중상")


def q10(r):
    while True:
        b = nz(r, -6, 6)
        m1, m2 = rfrac(r, (1, 2, 3, 4), (1, 2, 3)), rfrac(r, (1, 2, 3, 4), (1, 2, 3))
        x1, x2 = -F(b) / m1, -F(b) / m2
        if x1 != x2 and x1.denominator == 1 and x2.denominator == 1 and abs(x1 - x2) <= 14:
            break
    area = abs(x1 - x2) * abs(b) / 2
    # 신발끈 공식으로 한 번 더
    sh = abs(x1 * (0 - b) + x2 * (b - 0) + 0 * (0 - 0)) / F(2)
    assert sh == area
    wr = [area * 2, abs(x1 + x2) * abs(b) / 2 if x1 + x2 != 0 else area + 2, area + abs(b), abs(x1 - x2) * abs(b) / 4, area + 1]
    ch, an = mc(r, area, wr, lo=0)
    return dict(type="mc", prompt="두 일차함수 %s, %s의 그래프와 x축으로 둘러싸인 도형의 넓이는?" % (yfx(m1, b), yfx(m2, b)), choices=ch, answer=an,
                why="두 그래프는 y축 위의 점 (0, %d)에서 만나고, x절편은 %s, %s. 넓이 = [[1/2]] × %s × %d = %s." % (b, plain(x1), plain(x2), plain(abs(x1 - x2)), abs(b), plain(area)),
                topic="그래프와 축으로 둘러싸인 넓이", level="중상")


def q11(r):
    kind = r.choice(["temp", "candle", "tank"])
    while True:
        if kind == "temp":
            T0 = r.randint(18, 30); d = F(r.choice([6, 5]), 10); step = 100
            h = r.choice(range(500, 3001, 100))
            T = T0 - d * h / step
            if T.denominator == 1 or (T * 10).denominator == 1:
                ans = h
                prompt = "지면에서의 기온이 %d°C이고, 높이가 100 m씩 높아질 때마다 기온이 %s°C씩 내려간다고 한다. 기온이 %s°C인 곳의 지면으로부터의 높이는?" % (T0, dec(d), dec(T))
                wr = [ans + 100, ans - 100, int(T0 * 100 / d) if False else ans + 200, int((T0 + T) / d * 100) if ((T0 + T) / d * 100).denominator == 1 else ans + 300, ans // 2]
                fmt = lambda v: "%s m" % fs(v)
                why = "x m 높이의 기온 y°C: y = %d − %s × [[x/100]]. y = %s일 때 x = %d." % (T0, dec(d), dec(T), h)
                break
        elif kind == "candle":
            Lc = r.choice([20, 24, 25, 30, 36]); v = F(r.choice([1, 2, 3, 4, 5]), r.choice([2, 4, 5, 1]))
            t = r.randint(5, 40); rest = Lc - v * t
            if rest > 0 and rest.denominator <= 2 and (rest * 10).denominator == 1 and v * t != Lc:
                ans = t
                prompt = "길이가 %d cm인 양초에 불을 붙이면 1분에 %s cm씩 짧아진다고 한다. 양초의 길이가 %s cm가 되는 것은 불을 붙인 지 몇 분 후인가?" % (Lc, dec(v), dec(rest))
                wr = [t + 1, t - 1, int(rest / v) if (rest / v).denominator == 1 else t + 2, t * 2, t + 5]
                fmt = lambda u: "%s분" % fs(u)
                why = "x분 후 길이 y cm: y = %d − %s. y = %s일 때 x = %d." % (Lc, pl(pstr(P((v, 1)), ("x",))), dec(rest), t)
                break
        else:
            V0 = r.choice([20, 30, 40, 50]); v = r.choice([2, 3, 4, 5]); t = r.randint(5, 30); full = V0 + v * t
            ans = t
            prompt = "물이 %d L 들어 있는 물통에 1분에 %d L씩 물을 넣는다. 물통의 물의 양이 %d L가 되는 것은 물을 넣기 시작한 지 몇 분 후인가?" % (V0, v, full)
            wr = [t + 1, t - 1, full // v if full % v == 0 and full // v != t else t + 3, t + V0 // v, t * 2]
            fmt = lambda u: "%s분" % fs(u)
            why = "x분 후 물의 양 y L: y = %d + %dx. y = %d일 때 x = %d." % (V0, v, full, t)
            break
    ch, an = mc(r, ans, wr, fmt=fmt, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="일차함수의 활용", level="상")


def dec(x):
    x = F(x)
    s = ("%.2f" % float(abs(x))).rstrip("0").rstrip(".")
    assert F(s) == abs(x)
    return (M if x < 0 else "") + s


def q12(r):
    while True:
        a = nz(r, -4, 5); c = nz(r, -8, 8)            # 첫째 y = ax + c, 점 (p, q) 지남 → a 미지수
        p = nz(r, -3, 4); q = a * p + c
        m = rfrac(r, (1, 2, 3), (1, 2, 3))
        xi = -F(c) / a
        b = -m * xi
        if b != 0 and xi != 0 and abs(q) < 20 and b.denominator <= 3 and abs(b) < 20:
            break
    ans = b
    ms = pstr(P((m, 1)), ("x",))
    wr = [-ans, m * xi, ans + 1, F(c), xi]
    ch, an = mc(r, ans, wr)
    cs = ("+ %d" % c) if c > 0 else ("%s %d" % (M, -c))
    prompt = "두 일차함수 y = ax %s, y = %s + b의 그래프가 x축 위에서 만나고, 일차함수 y = ax %s의 그래프가 점 (%d, %d){을} 지날 때, 상수 b의 값은? (단, a는 상수)" % (cs, ms, cs, p, q)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="점 (%d, %d){을} 대입하면 a = %d. 두 그래프는 x절편 %s에서 만나므로 0 = %s × %s + b, b = %s." % (p, q, a, fs(xi), fs(m), pn(xi), fs(b)),
                topic="x절편이 같은 두 그래프", level="상")


# ---------------- 서답·서술
def s13(r):
    while True:
        a = nz(r, -4, 4); c1 = nz(r, -6, 6)          # 평행: y = a x + c1
        m2, c2 = nz(r, -4, 4), nz(r, -8, 8)          # x절편 공유: y = m2 x + c2
        xi = F(-c2, m2)
        b = -a * xi
        if xi.denominator == 1 and b.denominator == 1 and b != c1 and m2 != a:
            break
    ans = a + b
    prompt = "일차함수 y = ax + b의 그래프가 일차함수 %s의 그래프와 평행하고, 일차함수 %s의 그래프와 x축 위에서 만날 때, a + b의 값을 구하시오. (단, a, b는 상수)" % (yfx(a, c1), yfx(m2, c2))
    return dict(type="short", prompt=prompt, answer=plain(ans), accept=[plain(ans)],
                why="평행하므로 a = %d. %s의 x절편은 %s이므로 0 = %d × %s + b, b = %s. a + b = %s." % (a, yfx(m2, c2), fs(xi), a, pn(xi), fs(b), fs(ans)),
                topic="평행과 x절편", level="중")


def s14(r):
    while True:
        a = nz(r, -4, 4); c = nz(r, -6, 6)
        p = nz(r, -3, 3); q = r.randint(-6, 6)
        b = q - a * p
        mx = nz(r, -5, 5)
        k = -a * mx - b
        if b != c and b != 0 and k != 0 and abs(k) < 25:
            break
    assert a * mx + b + k == 0
    prompt = ("일차함수 y = ax + b의 그래프는 일차함수 %s의 그래프와 평행하고 점 (%d, %d)를 지난다. 이 그래프를 y축의 방향으로 k만큼 평행이동한 그래프의 x절편이 %d일 때, "
              "상수 k의 값을 구하시오. (단, a, b는 상수) (풀이 과정을 쓰시오.)") % (yfx(a, c), p, q, mx)
    model = "평행하므로 a = %d. 점 (%d, %d){을} 대입하면 %d = %d × %s + b, b = %d. 평행이동한 그래프 %s + k의 x절편이 %d이므로 0 = %d × %s %s %d + k, k = %d." % (
        a, p, q, q, a, pn(p), b, yfx(a, b), mx, a, pn(mx), "+" if b > 0 else M, abs(b), k)
    return dict(type="essay", prompt=J(prompt.replace("(%d, %d)를" % (p, q), "(%d, %d){을}" % (p, q))), answer=str(k), h=44, model=model.replace("+ -", M + " "),
                keyPoints=["a = %d" % a, "b = %d" % b, "k = %d" % k],
                rubric=[{"text": "평행 조건에서 a = %d" % a, "points": 2}, {"text": "점을 대입하여 b = %d" % b, "points": 3},
                        {"text": "x절편 조건에서 k = %d" % k, "points": 3}],
                topic="평행이동과 x절편", level="중상")


def s15(r):
    while True:
        x1, x2 = r.sample(range(-3, 4), 2)
        y1, y2 = r.randint(-3, 4), r.randint(-3, 4)
        if x1 > x2:
            x1, x2, y1, y2 = x2, x1, y2, y1
        if y1 == y2 or 0 in (x1, x2) or y1 == 0 or y2 == 0:
            continue
        a = F(y2 - y1, x2 - x1); b = y1 - a * x1
        if b == 0 or abs(a.numerator) > 4:
            continue
        px, py = nz(r, -4, 4), r.randint(-6, 8)
        k = py - (a * px + b)
        b2 = b + k
        if k == 0 or b2 == 0:
            continue
        xi = -b2 / a
        area = abs(b2 * xi) / 2
        if area.denominator <= 2 and abs(b2) <= 12 and abs(xi) <= 12:
            break
    fig = plane_svg((min(x1, 0) - 1, max(x2, 0) + 1), (min(y1, y2, 0) - 1, max(y1, y2, 0) + 1), lines=[(a, b)],
                    pts=[(x1, y1, "", 4, -4, True), (x2, y2, "", 4, -4, True)],
                    ticks=[("x", x1, str(x1), y1 < 0), ("x", x2, str(x2), y2 < 0), ("y", y1, str(y1), x1 < 0), ("y", y2, str(y2), x2 < 0)], unit=24, grid=False)
    prompt = ("오른쪽 그림과 같은 일차함수의 그래프에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 이 그래프가 나타내는 일차함수의 식을 구하시오.\n"
              "(2) 이 그래프를 y축의 방향으로 평행이동하였더니 점 (%d, %d)를 지났다. 평행이동한 그래프와 x축, y축으로 둘러싸인 도형의 넓이를 구하시오.") % (px, py)
    model = ("(1) 두 점 (%d, %d), (%d, %d){을} 지나므로 기울기 %s, y절편 %s: %s. (2) 평행이동한 그래프 y = %s + k에 (%d, %d){을} 대입하면 k = %s, %s. "
             "x절편 %s, y절편 %s이므로 넓이 = [[1/2]] × %s × %s = %s.") % (
        x1, y1, x2, y2, plain(a), plain(b), yfx(a, b), pstr(P((a, 1), (b, 0)), ("x",)), px, py, plain(k), yfx(a, b2), plain(xi), plain(b2), plain(abs(xi)), plain(abs(b2)), plain(area))
    return dict(type="essay", prompt=J(prompt.replace("(%d, %d)를" % (px, py), "(%d, %d){을}" % (px, py))), figure=fig,
                answer="(1) %s (2) %s" % (pl(yfx(a, b)), plain(area)), h=56, model=pl(model),
                keyPoints=["기울기 %s" % plain(a), "y절편 %s" % plain(b), pl(yfx(a, b2)), "넓이 %s" % plain(area)],
                rubric=[{"text": "(1) 기울기 %s" % plain(a), "points": 2}, {"text": "(1) y절편 %s, 식 %s" % (plain(b), pl(yfx(a, b))), "points": 2},
                        {"text": "(2) 평행이동한 식 %s" % pl(yfx(a, b2)), "points": 2},
                        {"text": "(2) x절편 %s, y절편 %s" % (plain(xi), plain(b2)), "points": 2}, {"text": "(2) 넓이 %s" % plain(area), "points": 2}],
                topic="그래프에서 식 구하기와 평행이동", level="상")


def rect_fig(w, h, ppos, trap=False):
    s = min(150 / w, 80 / h)
    ox, oy = 44, 14
    X = lambda u: ox + u * s
    Y = lambda v: oy + (h - v) * s
    A, B, C, D, Pp = (0, h), (0, 0), (w, 0), (w, h), (ppos, 0)
    pts = lambda *ps: " ".join("%.1f,%.1f" % (X(p[0]), Y(p[1])) for p in ps)
    if trap:
        t = ['<polygon points="%s" fill="#d9d9d9" stroke="#000"/>' % pts(A, Pp, C, D),
             '<polygon points="%s" fill="none" stroke="#000" stroke-width="1.1"/>' % pts(A, B, C, D)]
    else:
        t = ['<polygon points="%s" fill="#d9d9d9" stroke="#000"/>' % pts(A, B, Pp),
             '<polygon points="%s" fill="#efefef" stroke="#000"/>' % pts(D, Pp, C),
             '<polygon points="%s" fill="none" stroke="#000" stroke-width="1.1"/>' % pts(A, B, C, D)]
    for n, p, dx, dy in (("A", A, -11, -2), ("B", B, -11, 11), ("C", C, 3, 11), ("D", D, 3, -2), ("P", Pp, -3, 12)):
        t.append('<text x="%.1f" y="%.1f" font-size="11">%s</text>' % (X(p[0]) + dx, Y(p[1]) + dy, n))
    t.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle">%d cm</text>' % ((X(0) + X(w)) / 2, Y(h) - 4, w))
    t.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="end">%d cm</text>' % (X(0) - 3, (Y(0) + Y(h)) / 2 + 4, h))
    W, H = X(w) + 22, Y(0) + 18
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H, W, H, "".join(t))


def s16(r):
    kind = r.choice(["비", "사다리꼴"])
    while True:
        w, h, v = r.choice([12, 15, 16, 18, 20, 24, 30]), r.choice([6, 8, 9, 10, 12, 14]), r.choice([1, 2, 3])
        if w <= h or w % v:
            continue
        T = w // v
        c1 = F(h * v, 2)                    # 삼각형 ABP = c1 x
        if kind == "비":
            m = r.choice([2, 3, F(1, 2), F(1, 3), F(3, 2), F(2, 3)])
            x = F(m) * w / (v * (1 + F(m)))          # c1 x = m × h(w − v x)/2
        else:
            m = r.choice([2, 3, 4, 5, 7])
            x = F(w * h) / ((m + 1) * c1)            # w h − c1 x = m × c1 x
        if x.denominator == 1 and 0 < x < T:
            break
    vx = pstr(P((v, 1)), ("x",))
    head = "오른쪽 그림과 같이 가로의 길이가 %d cm, 세로의 길이가 %d cm인 직사각형 ABCD에서 점 P는 꼭짓점 B를 출발하여 변 BC를 따라 꼭짓점 C까지 매초 %d cm의 속력으로 움직인다. " % (w, h, v)
    for t in range(0, T + 1):               # 좌표(신발끈 공식)로 넓이 검산
        Pp = (v * t, 0)
        tri = abs(0 * (0 - 0) + 0 * (0 - h) + Pp[0] * (h - 0)) / F(2)
        assert tri == c1 * t
        trap_ = F(w + (w - v * t), 2) * h
        assert trap_ == w * h - c1 * t
    if kind == "비":
        assert c1 * x == F(m) * F(h, 2) * (w - v * x)
        ms = {2: "2배", 3: "3배", F(1, 2): "[[1/2]]배", F(1, 3): "[[1/3]]배", F(3, 2): "[[3/2]]배", F(2, 3): "[[2/3]]배"}[m]
        prompt = (head + "점 P가 출발한 지 x초 후의 삼각형 ABP의 넓이를 y cm^2라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                  "(1) y를 x에 대한 식으로 나타내고, x의 값의 범위를 구하시오.\n(2) 삼각형 ABP의 넓이가 삼각형 DPC의 넓이의 %s가 되는 것은 점 P가 출발한 지 몇 초 후인지 구하시오.") % ms
        zexpr = pstr(P((F(h * w, 2), 0), (-F(h * v, 2), 1)), ("x",))
        yx = "y = " + pstr(P((c1, 1)), ("x",))
        model = ("(1) BP = %s cm이므로 y = [[1/2]] × %s × %d = %s. 점 P가 C에 도착하는 데 %d초가 걸리므로 0 < x ≤ %d. "
                 "(2) PC = (%d − %s) cm, 삼각형 DPC의 넓이는 [[1/2]] × %d × (%d − %s) = %s. %s = %s × (%s)에서 x = %s.") % (
            vx, vx, h, pstr(P((c1, 1)), ("x",)), T, T, w, vx, h, w, vx, zexpr, pstr(P((c1, 1)), ("x",)), fs(m), zexpr, plain(x))
        rng = "0 < x ≤ %d" % T
        kp = [yx, rng, "삼각형 DPC = %s" % zexpr, "%s초 후" % plain(x)]
        rub = [{"text": "(1) %s" % yx, "points": 4}, {"text": "(1) x의 값의 범위 %s (등호를 넣고 빼는 차이는 감점하지 않음)" % rng, "points": 2},
               {"text": "(2) 삼각형 DPC의 넓이 %s" % zexpr, "points": 3},
               {"text": "(2) 방정식 %s = %s × (%s)%s 세움" % (pstr(P((c1, 1)), ("x",)), pl(fs(m)), zexpr, "{을}"), "points": 2},
               {"text": "(2) %s초 후" % plain(x), "points": 3}]
        fig = rect_fig(w, h, w * 0.4)
    else:
        assert w * h - c1 * x == m * c1 * x
        yexpr = pstr(P((w * h, 0), (-c1, 1)), ("x",))
        yx = "y = " + yexpr
        prompt = (head + "점 P가 출발한 지 x초 후의 사각형 APCD의 넓이를 y cm^2라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                  "(1) y를 x에 대한 식으로 나타내고, x의 값의 범위를 구하시오.\n(2) 사각형 APCD의 넓이가 삼각형 ABP의 넓이의 %d배가 되는 것은 점 P가 출발한 지 몇 초 후인지 구하시오.") % m
        model = ("(1) BP = %s cm이므로 삼각형 ABP의 넓이는 [[1/2]] × %s × %d = %s. 직사각형의 넓이 %d에서 빼면 y = %s. 점 P가 C에 도착하는 데 %d초가 걸리므로 0 < x < %d. "
                 "(2) %s = %d × %s에서 %s = %d, x = %s.") % (
            vx, vx, h, pstr(P((c1, 1)), ("x",)), w * h, yexpr, T, T, yexpr, m, pstr(P((c1, 1)), ("x",)), pstr(P(((m + 1) * c1, 1)), ("x",)), w * h, plain(x))
        rng = "0 < x < %d" % T
        kp = ["삼각형 ABP = %s" % pstr(P((c1, 1)), ("x",)), yx, rng, "%s초 후" % plain(x)]
        rub = [{"text": "(1) 삼각형 ABP의 넓이 %s (또는 PC = %d − %s)" % (pstr(P((c1, 1)), ("x",)), w, vx), "points": 2},
               {"text": "(1) %s (사다리꼴 넓이 공식으로 구해도 인정)" % yx, "points": 3},
               {"text": "(1) x의 값의 범위 %s (등호를 넣고 빼는 차이는 감점하지 않음)" % rng, "points": 2},
               {"text": "(2) 방정식 %s = %d × %s{을} 세움" % (yexpr, m, pstr(P((c1, 1)), ("x",))), "points": 3},
               {"text": "(2) %s초 후" % plain(x), "points": 4}]
        fig = rect_fig(w, h, w * 0.4, trap=True)
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) %s (%s) (2) %s초 후" % (yx, rng, plain(x)), h=54,
                model=pl(model), keyPoints=kp, rubric=rub, topic="일차함수의 활용(도형 위를 움직이는 점)", level="최상")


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
