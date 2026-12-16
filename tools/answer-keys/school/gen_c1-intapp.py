#!/usr/bin/env python3
"""미적1-05 「정적분의 활용」(c1-intapp) ③ 응용·심화 — 학교 시험형 20회분 생성기.
넓이·거리는 다항식 적분(Fraction)으로 구하고, 심프슨 수치적분과 공식(예: (β−α)^3/6)으로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


# ---------------------------------------------------------------- 정답 번호 고르게 (검수 I팀, 12/15)
# 한 회차의 선택형 12문항에 정답 자리 ①~⑤를 2~3번씩 나눠 준다(문항 내용의 난수 순서는 건드리지 않는다).
# 오답은 주어진 후보(학생 실수 유형)를 먼저 쓰고, 정답보다 작은/큰 쪽이 모자랄 때만 '정답 ± 같은 간격' 값으로 채운다.
import random as _rnd
_mc_common = mc


def _slot(r):
    if not getattr(r, "_slots", None):
        rr = _rnd.Random(repr(r.getstate()[1][:6]))
        L = [0, 1, 2, 3, 4] * 3
        rr.shuffle(L)
        r._slots = L
    return r._slots.pop()


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None, fill=True):
    if keep_order or not isinstance(ans, (int, F)) or isinstance(ans, bool):
        return _mc_common(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
    f = fmt or fs

    def ok(w):
        if not isinstance(w, (int, F)) or isinstance(w, bool) or w == ans:
            return False
        if (lo is not None and not w > lo) or (hi is not None and not w <= hi):
            return False
        try:
            return f(w) != f(ans)
        except Exception:
            return False
    cands = []
    for w in wrong:
        if isinstance(w, F) and w.denominator == 1 and isinstance(ans, int):
            w = int(w)
        if ok(w) and w not in cands:
            cands.append(w)
    pos_only = ans > 0 and all(w > 0 for w in cands)
    lows, highs = [w for w in cands if w < ans], [w for w in cands if w > ans]
    if fill:
        if isinstance(ans, F) and ans.denominator > 1:
            step = F(1, ans.denominator)
        else:
            gaps = [abs(w - ans) for w in cands if F(w).denominator == 1]
            step = int(min(gaps)) if gaps else 1
        k = 1
        while (len(lows) < 4 or len(highs) < 4) and k <= 40:
            for c, side in ((ans - step * k, lows), (ans + step * k, highs)):
                if len(side) < 4 and ok(c) and c not in lows and c not in highs and (c > 0 or not pos_only):
                    side.append(c)
            k += 1
        if len(lows) < 4 and ans > 0 and (F(ans).denominator > 1 or any(F(w).denominator > 1 for w in cands)):
            # 양수인 값(넓이·거리)에서 작은 쪽 보기가 모자라면 정답의 1/2, 2/3, 1/3 … 배(계수를 빠뜨린 실수 꼴)로 채운다
            for fct in (F(1, 2), F(2, 3), F(1, 3), F(3, 4), F(1, 4), F(5, 6), F(1, 6)):
                c = ans * fct
                if len(lows) < 4 and ok(c) and c not in lows:
                    lows.append(c)
    t = _slot(r)
    t = min(max(t, 4 - len(highs)), len(lows))
    return _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=fmt, lo=lo, hi=hi)


def bogi_opts(r, key, sets=("ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ")):
    """<보기> ㄱㄴㄷ 선택지 5개: 정답 조합이 놓일 자리를 고르게"""
    sets = list(sets)
    ki = sets.index(key)
    lows, highs = sets[:ki], sets[ki + 1:]
    t = _slot(r)
    t = max(min(t, len(lows)), 4 - len(highs))
    opts = sorted([key] + r.sample(lows, t) + r.sample(highs, 4 - t), key=sets.index)
    return opts, str(opts.index(key) + 1)
# ----------------------------------------------------------------

META = dict(unit="c1-intapp", tag="미적1-05", title="정적분의 활용", grade="미적분1")


# ---------------------------------------------------------------- 다항식 도구 (계수: 낮은 차수 → 높은 차수)
def P(*c): return [F(x) for x in c]
def ev(c, x):
    s = F(0)
    for a in reversed(c):
        s = s * x + a
    return s
def der(c): return [i * c[i] for i in range(1, len(c))] or [F(0)]
def add(a, b):
    n = max(len(a), len(b)); return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]
def sc(a, k): return [x * k for x in a]
def mul(a, b):
    r = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r
def pdiv(a, b):
    a = list(a); q = [F(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and any(a):
        k = a[-1] / b[-1]; d = len(a) - len(b); q[d] = k
        for i, y in enumerate(b):
            a[i + d] -= k * y
        a.pop()
    return q, (a or [F(0)])
def pstr(c, v="x"):
    out = []
    for i in range(len(c) - 1, -1, -1):
        a = F(c[i])
        if a == 0:
            continue
        m = "" if i == 0 else v if i == 1 else "%s^%d" % (v, i)
        k = abs(a)
        ks = fs(k) if (k != 1 or i == 0) else ""
        out.append(("−" if a < 0 else "+", ks + m))
    if not out:
        return "0"
    s = ("−" if out[0][0] == "−" else "") + out[0][1]
    for sg, t in out[1:]:
        s += " %s %s" % (sg, t)
    return s
def num(x):  # 식 안의 수: 음수면 괄호
    return "(" + fs(x).replace("-", "−") + ")" if F(x) < 0 else fs(x)
def lin(v, k):  # x − k 꼴
    k = F(k)
    return v if k == 0 else "%s − %s" % (v, fs(k)) if k > 0 else "%s + %s" % (v, fs(-k))
def near(a, b, tol=1e-4):
    return abs(float(a) - float(b)) < tol
H = F(1, 10 ** 7)
def lc(*terms):
    """lc((3, "a"), (-1, "b"), (5, "")) → "3a − b + 5" """
    out = []
    for k, v in terms:
        k = F(k)
        if k == 0:
            continue
        body = (fs(abs(k)) if (abs(k) != 1 or not v) else "") + v
        out.append(("−" if k < 0 else "+", body))
    if not out:
        return "0"
    s = ("−" if out[0][0] == "−" else "") + out[0][1]
    for sg, t in out[1:]:
        s += " %s %s" % (sg, t)
    return s
# ---------------------------------------------------------------- 그래프 그림 (좌표에서 직접 계산)
def graph_svg(curves, xr, yr, xt=(), yt=(), shade=None, W=230, Hh=150, dots=(), vlines=()):
    """curves: [(함수(float→float), 이름표, 이름표 x)], xr/yr: 보이는 범위, xt/yt: [(값, 글자)], shade: [(x, y), ...] 다각형, dots: [(x, y, 글자, dx, dy)], vlines: [(x, y)] 점선"""
    pad = 16
    sx = (W - 2 * pad) / float(xr[1] - xr[0]); sy = (Hh - 2 * pad) / float(yr[1] - yr[0])
    X = lambda x: pad + (float(x) - xr[0]) * sx
    Y = lambda y: Hh - pad - (float(y) - yr[0]) * sy
    o = []
    if shade:
        o.append('<polygon points="%s" fill="#d9d9d9" stroke="none"/>' % " ".join("%.1f,%.1f" % (X(x), Y(y)) for x, y in shade))
    ox, oy = X(0), Y(0)
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="0.9"/>' % (4, oy, W - 6, oy))
    o.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#000"/>' % (W - 2, oy, W - 8, oy - 3, W - 8, oy + 3))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="0.9"/>' % (ox, Hh - 4, ox, 6))
    o.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#000"/>' % (ox, 2, ox - 3, 8, ox + 3, 8))
    o.append('<text x="%.1f" y="%.1f" font-size="11" font-style="italic">x</text>' % (W - 10, oy + 13))
    o.append('<text x="%.1f" y="%.1f" font-size="11" font-style="italic">y</text>' % (ox + 5, 10))
    o.append('<text x="%.1f" y="%.1f" font-size="11">O</text>' % (ox - 11, oy + 12))
    for x, y in vlines:
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="0.7" stroke-dasharray="2,2"/>' % (X(x), oy, X(x), Y(y)))
    for item in xt:
        x, t = item[0], item[1]
        mode = item[2] if len(item) > 2 else "c"       # c: 바로 아래, l: 왼쪽 아래, r: 오른쪽 아래, up: 축 위 (선과 겹치지 않는 쪽)
        tx, ty, anc = {"c": (X(x), oy + 12, "middle"), "l": (X(x) - 4, oy + 12, "end"), "r": (X(x) + 4, oy + 12, "start"), "up": (X(x), oy - 5, "middle")}[mode]
        o.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="%s">%s</text>' % (tx, ty, anc, str(t).replace("-", "−")))
    for y, t in yt:
        o.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="end">%s</text>' % (ox - 3, Y(y) + 4, str(t).replace("-", "−")))
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="0.6" stroke-dasharray="2,2"/>' % (ox, Y(y), X(xr[1]) - 4, Y(y))) if False else None
    for f, lab, lx in curves:
        segs, cur = [], []
        n = 300
        for i in range(n + 1):
            x = xr[0] + (xr[1] - xr[0]) * i / n
            y = f(x)
            if yr[0] - 0.02 * (yr[1] - yr[0]) <= y <= yr[1] + 0.02 * (yr[1] - yr[0]):
                cur.append("%.1f,%.1f" % (X(x), Y(max(yr[0], min(yr[1], y)))))
            elif cur:
                segs.append(cur); cur = []
        if cur:
            segs.append(cur)
        for sg in segs:
            if len(sg) > 1:
                o.append('<polyline points="%s" fill="none" stroke="#000" stroke-width="1.3"/>' % " ".join(sg))
        if lab:
            ly = f(lx)
            o.append('<text x="%.1f" y="%.1f" font-size="11" font-style="italic">%s</text>' % (X(lx) + 4, max(12, min(Hh - 4, Y(ly) - 4)), lab))
    for x, y, t, dx, dy in dots:
        o.append('<circle cx="%.1f" cy="%.1f" r="2.2" fill="#000"/>' % (X(x), Y(y)))
        if t:
            o.append('<text x="%.1f" y="%.1f" font-size="10">%s</text>' % (X(x) + dx, Y(y) + dy, t))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, Hh, W, Hh, "".join(x for x in o if x))



def _fac2(u, w):
    """(x − u)^2(x − w) 표기 (근이 0이면 x^2, x 로)"""
    if u == 0:
        return "x^2(%s)" % lin("x", w)
    if w == 0:
        return "x(%s)^2" % lin("x", u)
    return "(%s)^2(%s)" % (lin("x", u), lin("x", w))


def jo(s, a, b):
    """수식 뒤 조사: 받침이 있으면 b, 없으면 a. 예) jo("x^2 + 3", "와", "과") → "x^2 + 3과" (ㄹ받침은 '로')"""
    import re
    t = str(s).rstrip()
    m = re.search(r"\[\[(\d+)/(\d+)\]\]$", t)
    if m:
        t = m.group(1)                      # 분수는 분자를 마지막에 읽음
    t = t.rstrip(")]} ")
    if re.search(r"\^\(?\d+$", str(s).rstrip(")")):
        last = "곱"                          # 제곱
    else:
        last = t[-1] if t else "가"
    if last.isdigit():
        mm = re.search(r"(\d+)$", t)
        n = mm.group(1).lstrip("0") or "0"
        if n == "0":
            last = "영"
        elif n[-1] == "0":
            last = "십"
        else:
            last = "영일이삼사오육칠팔구"[int(n[-1])]
    elif last.isalpha() and last.isascii():
        last = {"l": "엘", "m": "엠", "n": "엔", "r": "알"}.get(last.lower(), "이")
    code = ord(last) - 0xAC00
    jong = code % 28 if 0 <= code < 11172 else 0
    if a == "로" and jong == 8:              # ㄹ받침 + 로
        return s + "로"
    return s + (b if jong else a)


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
SUB = str.maketrans("0123456789-−xt", "₀₁₂₃₄₅₆₇₈₉₋₋ₓₜ")


def I(a, b):
    return "∫_{%s}^{%s}" % (str(a).replace("-", "−"), str(b).replace("-", "−"))      # 인쇄기가 아래끝·위끝을 ∫ 옆에 쌓아 그린다


def itg(c): return [F(0)] + [F(c[i]) / (i + 1) for i in range(len(c))]


def defint(c, a, b):
    G = itg(c)
    return ev(G, b) - ev(G, a)


def absint(c, pts):
    """|c| 를 pts[0]..pts[-1] 에서 적분 (pts 사이에서는 부호가 일정해야 함 → 심프슨으로 확인)"""
    tot = sum(abs(defint(c, pts[i], pts[i + 1])) for i in range(len(pts) - 1))
    assert abs(simpson(lambda x: abs(fl(c)(x)), pts[0], pts[-1], 4000) - float(tot)) < 1e-4 * max(1, float(tot))
    return tot


def simpson(fn, a, b, n=600):
    a, b = float(a), float(b)
    h = (b - a) / n
    s = fn(a) + fn(b) + sum((4 if i % 2 else 2) * fn(a + i * h) for i in range(1, n))
    return s * h / 3


def fl(c):
    return lambda x: sum(float(k) * x ** i for i, k in enumerate(c))


def at(s):
    import re
    s = re.sub(r"\[\[(\d+)/(\d+)\]\](?=[a-z(])", r"(\1/\2)", s)
    return re.sub(r"\[\[(\d+)/(\d+)\]\]", r"\1/\2", s)


def fromroots(k, *rts):
    c = P(k)
    for x in rts:
        c = mul(c, P(-x, 1))
    return c


# ---------------------------------------------------------------- 선택형
def q1(r):
    while True:
        p, q = sorted(r.sample(range(-2, 5), 2))
        s = r.choice([1, -1, 2, -2, 3])
        f = fromroots(s, p, q)
        if all(x.denominator == 1 for x in f):
            break
    ans = absint(f, [p, q])
    assert ans == F(abs(s) * (q - p) ** 3, 6)
    ch, an = mc(r, ans, [defint(f, p, q) if defint(f, p, q) != ans else -ans, F(abs(s) * (q - p) ** 3, 3), F(abs(s) * (q - p) ** 2, 6), ans + 1, 2 * ans], lo=0)
    return dict(type="mc", prompt="곡선 y = %s x축으로 둘러싸인 부분의 넓이는?" % jo(pstr(f), "와", "과"), choices=ch, answer=an,
                why="x축과 x = %d, %d에서 만나므로 %s |%s|dx = %s." % (p, q, I(p, q), pstr(f), plain(ans)), topic="곡선과 x축 사이의 넓이", level="하")


def q2(r):
    while True:
        al, be = sorted(r.sample(range(-2, 4), 2))
        s = r.choice([1, -1])
        m, n = r.randint(-3, 3), r.randint(-3, 3)
        line = P(n, m)
        f = add(line, fromroots(s, al, be))
        if (f[1] != 0 or f[0] != 0) and (m != 0 or n != 0):      # 직선이 y = 0(x축)이면 문장이 어색하다
            break
    ans = absint(add(f, sc(line, -1)), [al, be])
    assert ans == F((be - al) ** 3, 6)
    ch, an = mc(r, ans, [F((be - al) ** 3, 3), F((be - al) ** 2, 6), abs(defint(f, al, be)), ans + F(1, 2), 2 * ans], lo=0)
    return dict(type="mc", prompt="곡선 y = %s 직선 y = %s 둘러싸인 부분의 넓이는?" % (jo(pstr(f), "와", "과"), jo(pstr(line), "로", "으로")), choices=ch, answer=an,
                why="교점의 x좌표는 %s = %s에서 x = %d, %d. 넓이 %s |%s|dx = %s." % (pstr(f), pstr(line), al, be, I(al, be), pstr(fromroots(s, al, be)), plain(ans)),
                topic="곡선과 직선 사이의 넓이", level="하")


def q3(r):
    while True:
        v = P(r.randint(-3, 5), r.choice([-4, -2, 2, 4, 6]), r.choice([3, -3, 0]))
        x0 = r.randint(-5, 5)
        T = r.choice([1, 2, 3])
        ans = x0 + defint(v, 0, T)
        if ans != x0 and ans != 0:
            break
    ch, an = mc(r, ans, [defint(v, 0, T), ev(v, T), ev(v, T) + x0, -ans, ans + 2])
    return dict(type="mc", prompt="수직선 위를 움직이는 점 P의 시각 t에서의 속도가 v(t) = %s이고 시각 t = 0일 때 점 P의 위치가 %d이다. 시각 t = %d에서 점 P의 위치는?" % (pstr(v, "t"), x0, T),
                choices=ch, answer=an, why="%d + %s (%s)dt = %d + %s = %s." % (x0, I(0, T), pstr(v, "t"), x0, num(defint(v, 0, T)), plain(ans)),
                topic="속도와 위치", level="하")


def q4(r):
    rts = sorted(r.sample(range(-2, 4), 3))
    s = r.choice([1, -1])
    f = fromroots(s, *rts)
    ans = absint(f, rts)
    ch, an = mc(r, ans, [abs(defint(f, rts[0], rts[2])), abs(defint(f, rts[0], rts[1])), abs(defint(f, rts[1], rts[2])), 2 * ans, ans + 1], lo=0)
    return dict(type="mc", prompt="곡선 y = %s x축으로 둘러싸인 부분의 넓이는?" % jo(pstr(f), "와", "과"), choices=ch, answer=an,
                why="x축과 x = %s에서 만난다. 각 구간의 넓이 %s, %s의 합 %s." % (", ".join(map(str, rts)), plain(abs(defint(f, rts[0], rts[1]))), plain(abs(defint(f, rts[1], rts[2]))), plain(ans)),
                topic="곡선과 x축 사이의 넓이", level="중")


def q5(r):
    while True:
        p, q = sorted(r.sample(range(1, 5), 2))
        s = r.choice([1, -1, 3])
        v = fromroots(s, p, q)
        T = r.choice([q, q + 1])
        dist = absint(v, [0, p, q, T] if T > q else [0, p, q])
        disp = defint(v, 0, T)
        if dist != abs(disp) and all(x.denominator == 1 for x in v):
            break
    kind = r.choice(["거리", "위치"])
    ans = dist if kind == "거리" else disp
    wrong = [disp, abs(disp), dist + 1, -dist, dist - 2 * abs(defint(v, p, q))]
    ch, an = mc(r, ans, wrong)
    ask = "t = 0에서 t = %d까지 점 P가 움직인 거리는?" % T if kind == "거리" else "t = %d에서 점 P의 위치는?" % T
    return dict(type="mc", prompt="원점을 출발하여 수직선 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 속도가 v(t) = %s일 때, %s" % (pstr(v, "t"), ask),
                choices=ch, answer=an,
                why=("움직인 거리는 %s |v(t)|dt이고 t = %d, %d에서 방향이 바뀌므로 구간을 나누어 %s." % (I(0, T), p, q, plain(dist))) if kind == "거리" else
                ("위치는 %s v(t)dt = %s (위치는 부호를 그대로 더한다)." % (I(0, T), plain(disp))),
                topic="위치와 움직인 거리", level="중")


def q6(r):
    while True:
        al, be = sorted(r.sample(range(-2, 4), 2))
        f = P(r.randint(-3, 3), r.randint(-3, 3), 1)
        g = add(f, fromroots(-2, al, be))
        if g[1] != 0 and f[1] != g[1]:
            break
    ans = absint(add(g, sc(f, -1)), [al, be])
    assert ans == F((be - al) ** 3, 3)
    ch, an = mc(r, ans, [F((be - al) ** 3, 6), F(2 * (be - al) ** 3, 3), abs(defint(g, al, be)), ans + 1, ans - F(1, 3)], lo=0)
    return dict(type="mc", prompt="두 곡선 y = %s, y = %s 둘러싸인 부분의 넓이는?" % (pstr(f), jo(pstr(g), "로", "으로")), choices=ch, answer=an,
                why="두 식을 빼면 %s = 0에서 x = %d, %d. 넓이 %s (%s)dx = %s." % (pstr(add(g, sc(f, -1))), al, be, I(al, be), pstr(add(g, sc(f, -1))), plain(ans)),
                topic="두 곡선 사이의 넓이", level="중")


def pl_int(V, a, b, absval=False):
    """꺾은선 속도 V = [(t, v), ...] 를 a..b 에서 적분 (절댓값 옵션) — 영점에서 쪼개어 정확히"""
    tot = F(0)
    for (t0, v0), (t1, v1) in zip(V, V[1:]):
        lo, hi = max(F(t0), F(a)), min(F(t1), F(b))
        if lo >= hi:
            continue
        vf = lambda t: F(v0) + (F(v1) - v0) * (t - t0) / (t1 - t0)
        pts = [lo, hi]
        if v0 * v1 < 0:
            z = F(t0) + F(-v0) * (t1 - t0) / (v1 - v0)
            if lo < z < hi:
                pts = [lo, z, hi]
        for u, w in zip(pts, pts[1:]):
            piece = (vf(u) + vf(w)) / 2 * (w - u)
            tot += abs(piece) if absval else piece
    return tot


def q7(r):
    # 속도가 0이 되는 시각은 모두 정수(그래프에서 바로 읽힌다): 0인 꼭짓점 사이의 구간마다 부호가 하나.
    # 0인 꼭짓점에서 부호가 바뀌면 방향이 바뀌고, 부호가 그대로면(축에 닿기만 하면) 바뀌지 않는다.
    while True:
        n = r.choice([5, 6])
        zeros = sorted(r.sample(range(2, n - 1), r.choice([1, 2]))) if n - 3 >= 2 else [r.choice(range(2, n - 1))]
        if any(b - a < 2 for a, b in zip(zeros, zeros[1:])):
            continue
        bounds = [0] + zeros + [n]
        sg = [r.choice([1, -1])]
        for _ in zeros:
            sg.append(-sg[-1] if r.random() < 0.75 else sg[-1])
        if all(x == sg[0] for x in sg):
            continue
        vals = [0] * (n + 1)
        for (a, b), sgn_ in zip(zip(bounds, bounds[1:]), sg):
            for i in range(a + 1, b):
                vals[i] = sgn_ * r.choice([1, 2, 2, 3])
        if all(abs(vals[i] - vals[i + 1]) <= 3 for i in range(n)):
            break
    V = [(i, vals[i]) for i in range(n + 1)]
    assert all(v0 * v1 >= 0 for (_, v0), (_, v1) in zip(V, V[1:]))          # 구간 안에서 부호가 바뀌지 않는다
    vfn = lambda t: next((float(v0 + (v1 - v0) * (t - t0) / (t1 - t0)) for (t0, v0), (t1, v1) in zip(V, V[1:]) if t0 <= t <= t1), float("nan"))
    turn = [F(z) for z, (a, b) in zip(zeros, zip(sg, sg[1:])) if a != b]
    for z in zeros:                                                        # 좌우의 실제 부호로 한 번 더 확인
        assert (vals[z - 1] * vals[z + 1] < 0) == (F(z) in turn)
    stm = []
    for k in range(1, n):
        stm.append(("t = %d일 때 점 P의 운동 방향이 바뀐다." % k, F(k) in turn))
    for T in range(2, n + 1):
        pos = pl_int(V, 0, T)
        fake = pos + r.choice([1, -1, 2])
        stm.append(("t = %d일 때 점 P의 위치는 %s이다." % (T, fs(pos)), True))
        stm.append(("t = %d일 때 점 P의 위치는 %s이다." % (T, fs(fake)), False))
        dist = pl_int(V, 0, T, True)
        if dist != abs(pos):
            stm.append(("t = 0부터 t = %d까지 점 P가 움직인 거리는 %s이다." % (T, fs(abs(pos))), False))
        stm.append(("t = 0부터 t = %d까지 점 P가 움직인 거리는 %s이다." % (T, fs(dist)), True))
    stm = list(dict(stm).items())
    while True:
        pick = r.sample(stm, 3)
        truth = tuple(int(t) for _, t in pick)
        if truth != (0, 0, 0) and len({s for s, _ in pick}) == 3:
            break
    # 검산: 수치적분
    assert abs(simpson(vfn, 0, n, 1200) - float(pl_int(V, 0, n))) < 1e-3
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, opt_no = bogi_opts(r, key)
    ym = max(abs(v) for v in vals) + 0.6
    used = sorted({v for v in vals if v})
    def side(k):          # 눈금 숫자가 그래프·점선과 겹치지 않는 자리
        if vals[k]:
            return "up" if vals[k] < 0 else "c"
        lft, rgt = vals[k - 1], (vals[k + 1] if k < n else 0)
        if rgt == 0:
            return "r" if lft < 0 else "c"
        return "l" if (lft > 0 > rgt) else "r" if (lft < 0 < rgt) else "up" if lft < 0 else "c"
    fig = graph_svg([(vfn, "", 0)], (-0.6, n + 0.8), (-ym, ym), xt=[(k, str(k), side(k)) for k in range(1, n + 1)],
                    yt=[(v, str(v)) for v in used], W=240, Hh=140,
                    vlines=[(t, v) for t, v in V if v])
    fig = fig.replace(">x</text>", ">t</text>").replace(">y</text>", ">v(t)</text>")
    return dict(type="mc", prompt="원점을 출발하여 수직선 위를 움직이는 점 P의 시각 t (0 ≤ t ≤ %d)에서의 속도 v(t)의 그래프가 그림과 같을 때, 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % n,
                figure=fig, box={"title": "보기", "lines": ["ㄱ. " + pick[0][0], "ㄴ. " + pick[1][0], "ㄷ. " + pick[2][0]]},
                choices=opts, answer=opt_no,
                why="속도 그래프에서 위치는 넓이에 부호를 붙여 더하고, 움직인 거리는 넓이를 그대로 더한다. 꼭짓점 (t, v): %s." % ", ".join("(%d, %d)" % tv for tv in V),
                topic="속도 그래프와 위치·움직인 거리", level="중")


def q8(r):
    a, s = r.choice([(1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (4, 1), (F(1, 2), 2), (F(1, 2), 4), (F(1, 2), 6), (F(1, 3), 3), (F(1, 3), 6), (F(1, 4), 2), (F(1, 4), 4)])
    k = a * s * s
    ans = F(2, 3) * a * s ** 3
    assert ans == s * k - defint(P(0, 0, a), 0, s)
    ch, an = mc(r, ans, [defint(P(0, 0, a), 0, s), s * k, F(1, 3) * a * s ** 3 * 2 + 1, ans * 2, F(a * s ** 3, 2)], lo=0)
    return dict(type="mc", prompt="x ≥ 0에서 곡선 y = %s y축 및 직선 y = %s 둘러싸인 부분의 넓이는?" % (jo(pstr(P(0, 0, a)), "와", "과"), jo(fs(k), "로", "으로")), choices=ch, answer=an,
                why="곡선과 직선은 x = %d에서 만난다. %s (%s − %s)dx = %s." % (s, I(0, s), plain(k), pstr(P(0, 0, a)), plain(ans)),
                topic="곡선과 직선 사이의 넓이", level="중")


def q9(r):
    kind = r.choice(["2", "3"])
    c = r.choice([2, 3, 4, 5, 6, 8, 9, 12])
    if kind == "2":
        a = F(2 * c, 3)
        f = P(0, -a, 1)
        txt = "y = x^2 − ax"
    else:
        a = F(3 * c, 4)
        f = P(0, 0, -a, 1)
        txt = "y = x^3 − ax^2"
    A = absint(f, [0, a])
    B = absint(f, [a, c])
    assert A == B and 0 < a < c
    ch, an = mc(r, a, [F(c, 2), F(c, 3), F(3 * c, 4) if kind == "2" else F(2 * c, 3), F(c), F(c, 4) * 3 + 1], lo=0)
    return dict(type="mc", prompt="0 < a < %d인 상수 a에 대하여 곡선 %s x축으로 둘러싸인 부분의 넓이를 A, 이 곡선과 x축 및 직선 x = %s 둘러싸인 부분의 넓이를 B라 하자. A = B일 때, a의 값은?" % (c, jo(txt, "와", "과"), jo(str(c), "로", "으로")),
                choices=ch, answer=an,
                why="A = B이면 %s (%s)dx = 0이므로 %s에서 a = %s." % (I(0, c), txt[4:], lc((F(c ** 3, 3), ""), (F(-c * c, 2), "a")) + " = 0" if kind == "2" else lc((F(c ** 4, 4), ""), (F(-c ** 3, 3), "a")) + " = 0", plain(a)),
                topic="넓이가 같을 조건", level="상")


def q10(r):
    rr = r.choice([1, 2, 3, 4])
    m = r.choice([x for x in range(-3, 5) if x])          # m = 0 이면 직선이 x축(y = 0)이라 문장이 어색하다
    c = rr * rr - m
    f = P(0, -c, 0, 1)
    line = P(0, m)
    d = add(f, sc(line, -1))
    assert d == fromroots(1, -rr, 0, rr)
    ans = absint(d, [-rr, 0, rr])
    assert ans == F(rr ** 4, 2)
    ch, an = mc(r, ans, [abs(defint(d, -rr, rr)) if defint(d, -rr, rr) else F(rr ** 4, 4), F(rr ** 4, 4), F(rr ** 4, 1), ans + 2, F(rr ** 3, 2)], lo=0)
    return dict(type="mc", prompt="곡선 y = %s 직선 y = %s 둘러싸인 부분의 넓이는?" % (jo(pstr(f), "와", "과"), jo(pstr(line), "로", "으로")), choices=ch, answer=an,
                why="%s = 0에서 x = −%d, 0, %d. 대칭이므로 2%s (%s)dx = %s." % (pstr(d), rr, rr, I(0, rr), pstr(sc(d, -1)), plain(ans)),
                topic="곡선과 직선 사이의 넓이", level="상")


def q11(r):
    while True:
        b, c = r.randint(-4, 4), r.randint(-3, 4)
        f = P(c, b, 1)
        p = r.choice([-1, 0, 1, 2])
        d = r.choice([1, 2, 3])
        q0 = ev(f, p) - d * d
        # 접점 t: f(t) + f'(t)(p − t) = q0  →  −(t − p)^2 + f(p) = q0  → t = p ± d
        eq = add(add(f, mul(der(f), P(p, -1))), P(-q0))
        if all(ev(eq, p + e) == 0 for e in (d, -d)):
            break
    tl = lambda t: add(P(ev(f, t) - ev(der(f), t) * t), P(0, ev(der(f), t)))
    L1, L2 = tl(p - d), tl(p + d)
    ans = absint(add(f, sc(L1, -1)), [p - d, p]) + absint(add(f, sc(L2, -1)), [p, p + d])
    assert ans == F(2 * d ** 3, 3)
    ch, an = mc(r, ans, [F(d ** 3, 3), F(4 * d ** 3, 3), F(2 * d ** 2, 3), ans + 1, F(d ** 3, 1)], lo=0)
    return dict(type="mc", prompt="점 (%d, %s)에서 곡선 y = %s에 그은 두 접선과 이 곡선으로 둘러싸인 부분의 넓이는?" % (p, plain(q0), pstr(f)), choices=ch, answer=an,
                why="접점의 x좌표는 %d, %d이고 접선은 y = %s, y = %s. 넓이는 두 부분의 합 %s." % (p - d, p + d, pstr(L1), pstr(L2), plain(ans)),
                topic="접선과 곡선 사이의 넓이", level="상")


def q12(r):
    while True:
        T = r.choice([3, 6])
        c = r.choice([1, 2])
        al, be = r.choice([2, 4, 6]), r.choice([1, 2, 3])
        vQ = P(be, al)
        vP = add(vQ, P(0, -2 * T * c, 3 * c))
        D = add(itg(vP), sc(itg(vQ), -1))
        assert D == fromroots(c, 0, 0, T)
        tm = F(2 * T, 3)
        ans = abs(ev(D, tm))
        grid = max(abs(ev(D, T * F(i, 300))) for i in range(301))
        if grid <= ans:
            break
    assert ans == F(4 * c * T ** 3, 27)
    ch, an = mc(r, ans, [abs(ev(D, F(T, 2))), abs(ev(D, F(T, 3))), F(T), ans * 2, ans + 1], lo=0)
    return dict(type="mc", prompt="원점을 동시에 출발하여 수직선 위를 움직이는 두 점 P, Q의 시각 t (t ≥ 0)에서의 속도가 각각 v₁(t) = %s, v₂(t) = %s이다. 출발한 후 두 점 P, Q가 다시 만날 때까지 두 점 사이의 거리의 최댓값은?" % (pstr(vP, "t"), pstr(vQ, "t")),
                choices=ch, answer=an,
                why="두 점의 위치의 차 %s = %s이므로 t = %d에서 다시 만난다. 0 < t < %d에서 |%s|는 t = %s일 때 최대 %s." % (I(0, "t"), pstr(D, "t"), T, T, pstr(D, "t"), plain(tm), plain(ans)),
                topic="두 점의 위치와 거리", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    while True:
        p, q = sorted(r.sample(range(-1, 4), 2))
        s = r.choice([1, -1, 3])
        f = fromroots(s, p, q)
        a = r.choice([x for x in range(-2, 4) if x < q])
        b = r.choice([x for x in range(-1, 6) if x > max(a, p)])
        pts = sorted({F(a), F(b)} | {F(x) for x in (p, q) if a < x < b})
        if len(pts) >= 3 and all(x.denominator == 1 for x in f):
            break
    ans = absint(f, pts)
    return dict(type="short", prompt="곡선 y = %s x축 및 두 직선 x = %d, x = %s 둘러싸인 부분의 넓이를 구하시오." % (jo(pstr(f), "와", "과"), a, jo(str(b), "로", "으로")),
                answer=plain(ans), accept=[fs(ans)] + ([str(float(ans))] if ans.denominator in (2, 4, 5, 8, 10, 20, 25, 40, 50) and ans.denominator != 1 else []), why="x = %s에서 부호가 바뀌므로 구간을 나누어 넓이를 더하면 %s." % (", ".join(plain(x) for x in pts[1:-1]), plain(ans)),
                topic="곡선과 x축 사이의 넓이", level="중")


def s14(r):
    s = r.choice([1, -1, 2, -2, 3])
    a = r.choice([2, 3, 4, 5, 6])
    f = sc(P(0, -a, 1), s)               # s x(x − a)
    S = absint(f, [0, a])
    assert S == F(abs(s) * a ** 3, 6)
    ftxt = pstr(sc(P(0, 0, 1), s)) + " − %sax" % ("" if abs(s) == 1 else abs(s)) if s > 0 else pstr(sc(P(0, 0, 1), s)) + " + %sax" % ("" if abs(s) == 1 else abs(s))
    prompt = "양수 a에 대하여 곡선 y = %s x축으로 둘러싸인 부분의 넓이가 %s일 때, a의 값을 구하시오. (풀이 과정을 쓰시오.)" % (jo(ftxt, "와", "과"), fs(S))
    model = ("%s = 0에서 x = 0 또는 x = a.\n넓이는 %s |%s|dx = %s이므로 %s = %s, a^3 = %d.\n따라서 a = %d."
             % (ftxt, I(0, "a"), ftxt, ("[[%d/6]]a^3" % abs(s)) if abs(s) != 6 else "a^3", ("[[%d/6]]a^3" % abs(s)), fs(S), a ** 3, a)).replace("[[3/6]]", "[[1/2]]").replace("[[2/6]]", "[[1/3]]")
    return dict(type="essay", prompt=prompt, answer=str(a), model=model, h=48,
                keyPoints=["교점 x = 0, a", "넓이 = %s a^3" % plain(F(abs(s), 6)), "a = %d" % a],
                rubric=[{"text": "곡선과 x축의 교점 x = 0, x = a", "points": 2}, {"text": "넓이를 정적분 %s |%s|dx로 나타냄" % (I(0, "a"), ftxt), "points": 3},
                        {"text": "넓이 = %sa^3을 계산" % fs(F(abs(s), 6)), "points": 1}, {"text": "a = %d" % a, "points": 2}],
                topic="넓이를 이용한 미정계수", level="중상")


def s15(r):
    while True:
        p, q = sorted(r.sample(range(1, 6), 2))
        s = r.choice([3, 6, -3, -6])
        v = fromroots(s, p, q)
        T = r.choice([q + 1, q + 2, q])
        pts = [0, p, q] + ([T] if T > q else [])
        dist = absint(v, pts)
        if all(x.denominator == 1 for x in v):
            break
    pieces = [abs(defint(v, pts[i], pts[i + 1])) for i in range(len(pts) - 1)]
    prompt = ("수직선 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 속도가 v(t) = %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 점 P의 운동 방향이 바뀌는 시각을 모두 구하시오.\n(2) 시각 t = 0에서 t = %d까지 점 P가 움직인 거리를 구하시오.") % (pstr(v, "t"), T)
    model = ("(1) v(t) = %d(%s)(%s)이고 t = %d, t = %d의 좌우에서 v(t)의 부호가 바뀌므로 t = %d, %d.\n"
             "(2) 움직인 거리는 %s |v(t)|dt = %s = %s."
             % (s, lin("t", p), lin("t", q), p, q, p, q, I(0, T), " + ".join("|%s v(t)dt|" % I(pts[i], pts[i + 1]) for i in range(len(pts) - 1)), " + ".join(map(plain, pieces)) + " = " + plain(dist) if len(pieces) > 1 else plain(dist)))
    return dict(type="essay", prompt=prompt, answer="(1) t = %d, %d (2) %s" % (p, q, plain(dist)), model=model, h=60,
                keyPoints=["t = %d, %d" % (p, q), "구간을 나누어 |v| 적분", "움직인 거리 %s" % plain(dist)],
                rubric=[{"text": "(1) v(t) = 0에서 t = %d, %d이고 부호가 바뀜을 확인" % (p, q), "points": 3},
                        {"text": "(2) 움직인 거리를 구간을 나누어 %s로 나타냄" % " + ".join("|%s v(t)dt|" % I(pts[i], pts[i + 1]) for i in range(len(pts) - 1)), "points": 3},
                        {"text": "각 구간의 값 %s%s 계산" % (", ".join(map(plain, pieces)), "를" if plain(pieces[-1]).split("/")[0][-1] in "2459" else "을"), "points": 2}, {"text": "움직인 거리 %s" % plain(dist), "points": 2}],
                topic="속도와 움직인 거리", level="상")


def s16(r):
    while True:
        b, c, d = r.randint(-3, 3), r.randint(-3, 3), r.randint(-3, 3)
        t = r.choice([-1, 1, 2, 0])
        f = P(d, c, b, 1)
        s = -2 * t - b
        if s != t and abs(s - t) <= 4:
            break
    m = ev(der(f), t)
    tl = P(ev(f, t) - m * t, m)
    diff = add(f, sc(tl, -1))
    assert diff == fromroots(1, t, t, s)
    lo, hi = min(s, t), max(s, t)
    ans = absint(diff, [lo, hi])
    assert ans == F(abs(s - t) ** 4, 12)
    prompt = ("곡선 y = %s 위의 점 (%d, %s)에서의 접선을 l이라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 직선 l의 방정식을 구하고, 곡선과 직선 l이 만나는 점 중 접점이 아닌 점의 x좌표를 구하시오.\n(2) 곡선과 직선 l로 둘러싸인 부분의 넓이를 구하시오.") % (pstr(f), t, plain(ev(f, t)))
    model = ("(1) y' = %s이므로 접선의 기울기는 %s, l: y = %s.\n%s = %s에서 %s = 0, 즉 %s = 0이므로 x = %d.\n"
             "(2) 넓이는 %s |%s|dx = %s."
             % (pstr(der(f)), plain(m), pstr(tl), pstr(f), pstr(tl), pstr(diff), _fac2(t, s), s, I(lo, hi), pstr(diff), plain(ans))).replace("(x)^2", "x^2")
    return dict(type="essay", prompt=prompt, answer="(1) y = %s, x = %d (2) %s" % (pstr(tl), s, plain(ans)), model=model, h=72,
                keyPoints=["l: y = %s" % pstr(tl), "%s = 0" % _fac2(t, s), "x = %d" % s, "넓이 %s" % plain(ans)],
                rubric=[{"text": "(1) 접선 l: y = %s" % pstr(tl), "points": 3},
                        {"text": "연립하여 %s = 0으로 인수분해" % _fac2(t, s), "points": 2},
                        {"text": "다른 교점의 x좌표 %d" % s, "points": 2},
                        {"text": "(2) 넓이를 정적분 %s |%s|dx로 세움" % (I(lo, hi), pstr(diff)), "points": 3},
                        {"text": "넓이 %s" % plain(ans), "points": 4}],
                topic="곡선과 접선으로 둘러싸인 넓이", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
