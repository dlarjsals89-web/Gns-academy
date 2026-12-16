#!/usr/bin/env python3
"""미적1-03 「도함수의 활용」(c1-diffapp) ③ 응용·심화 — 학교 시험형 20회분 생성기.
정답은 다항식 계산(Fraction)으로 구하고, 극값·최대최소·실근 개수는 부호 판정/촘촘한 계산으로 한 번 더 확인한다."""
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

META = dict(unit="c1-diffapp", tag="미적1-03", title="도함수의 활용", grade="미적분1")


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
        mode = item[2] if len(item) > 2 else "c"       # c: 바로 아래, l: 왼쪽 아래, r: 오른쪽 아래, up: 축 위 (곡선과 겹치지 않는 쪽)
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


def cub(p, q, s=1, c=0):
    """f'(x) = 6s(x − p)(x − q) 인 f(x) = s{2x^3 − 3(p + q)x^2 + 6pqx} + c"""
    return P(c, 6 * s * p * q, -3 * s * (p + q), 2 * s)


def crit_vals(f, lo, hi):
    """닫힌구간 [lo, hi]에서 f의 후보값 (끝점 + 유리수 임계점)"""
    d = der(f)
    pts = {F(lo), F(hi)}
    for x in rat_roots(d):
        if lo < x < hi:
            pts.add(x)
    return {x: ev(f, x) for x in pts}


def rat_roots(c):
    """정수 계수 다항식(분수 허용)의 유리근 전부 (중복 없이)"""
    c = list(c)
    while len(c) > 1 and c[-1] == 0:
        c.pop()
    if len(c) <= 1:
        return []
    from math import lcm
    L = 1
    for x in c:
        L = lcm(L, F(x).denominator)
    ci = [int(x * L) for x in c]
    k = 0
    roots = set()
    while ci[k] == 0:
        roots.add(F(0)); k += 1
    ci = ci[k:]
    if len(ci) == 1:
        return sorted(roots)
    a0, an = abs(ci[0]), abs(ci[-1])
    divs = lambda n: [d for d in range(1, n + 1) if n % d == 0]
    for pp in divs(a0):
        for qq in divs(an):
            for sg in (1, -1):
                x = F(sg * pp, qq)
                if ev(ci, x) == 0:
                    roots.add(x)
    return sorted(roots)


def sign_on(d, lo, hi):
    """구간 (lo, hi)에서 다항식 d의 부호 집합 (근 사이 가운데 점으로 정확히 판정)"""
    rts = [x for x in rat_roots(d) if lo < x < hi]
    pts = [F(lo)] + rts + [F(hi)]
    sg = lambda v: (v > 0) - (v < 0)
    out = {sg(ev(d, (pts[i] + pts[i + 1]) / 2)) for i in range(len(pts) - 1)}
    grid = {sg(ev(d, F(lo) + (F(hi) - F(lo)) * F(i, 401))) for i in range(1, 401)} - {0}
    assert grid <= out, "유리수가 아닌 근이 있음"
    return out


# ---------------------------------------------------------------- 선택형
def q1(r):
    while True:
        f = P(r.randint(-4, 4), r.randint(-4, 4), r.choice([-2, -1, 0, 1, 2]), 1)
        k = r.choice([-2, -1, 1, 2])
        m, fk = ev(der(f), k), ev(f, k)
        n = fk - m * k
        if m != 0 and n != 0 and m + n != 0:
            break
    ans = int(m + n)
    for x in (k, k + 1, k - 3):       # 접선이 정말 기울기 m, (k, f(k)) 를 지남
        assert m * x + n == fk + m * (x - k)
    ch, a = mc(r, ans, [int(m - n), int(m + fk + m * k), int(m + fk), int(fk - m * k + ev(f, 0)), -ans])
    return dict(type="mc", prompt="곡선 y = %s 위의 점 (%d, %s)에서의 접선의 방정식을 y = mx + n이라 할 때, m + n의 값은? (단, m, n은 상수이다.)" % (pstr(f), k, plain(fk)),
                choices=ch, answer=a, why="y' = %s이므로 m = %s. %s = %s에서 n = %s. m + n = %d." % (pstr(der(f)), plain(m), lin("y", fk), lc((m, "(%s)" % lin("x", k))), plain(n), ans),
                topic="접선의 방정식", level="하")


def q2(r):
    while True:
        p, q = sorted(r.sample(range(-3, 5), 2))
        s = r.choice([1, -1])
        f = cub(p, q, s, r.randint(-3, 3))
        if p * q != 0:
            break
    word = "감소" if s > 0 else "증가"
    assert sign_on(der(f), p, q) == {-s} and sign_on(der(f), q, q + 5) == {s} and sign_on(der(f), p - 5, p) == {s}
    ans = p * q
    ch, a = mc(r, ans, [-ans, p + q, 6 * p * q, -(p + q), ans + 1, ans - 2])
    return dict(type="mc", prompt="함수 f(x) = %s %s하는 x의 값의 범위가 α ≤ x ≤ β일 때, αβ의 값은?" % (jo(pstr(f), "가", "이"), word), choices=ch, answer=a,
                why="f'(x) = %d(%s)(%s)이므로 %d ≤ x ≤ %d에서 %s한다. αβ = %d." % (6 * s, lin("x", p), lin("x", q), p, q, word, ans), topic="함수의 증가와 감소", level="하")


def q3(r):
    p, q = sorted(r.sample(range(-2, 4), 2))
    s = r.choice([1, -1])
    c = r.randint(-5, 5)
    f = cub(p, q, s, c)
    xmax, xmin = (p, q) if s > 0 else (q, p)
    assert sign_on(der(f), xmax - 1, xmax) == {1} and sign_on(der(f), xmax, xmax + F(1, 2)) == {-1}
    kind = r.choice(["극댓값", "극솟값", "합"])
    M, m = ev(f, xmax), ev(f, xmin)
    ans = int(M if kind == "극댓값" else m if kind == "극솟값" else M + m)
    ch, a = mc(r, ans, [int(m), int(M), int(M + m), int(M - m), int(ev(f, -xmax)), int(ev(f, 0))])
    ask = "극댓값은?" if kind != "합" else "극댓값과 극솟값의 합은?"
    if kind == "극솟값":
        ask = "극솟값은?"
    return dict(type="mc", prompt="함수 f(x) = %s의 %s" % (pstr(f), ask), choices=ch, answer=a,
                why="f'(x) = %d(%s)(%s)이므로 x = %d에서 극대(극댓값 %s), x = %d에서 극소(극솟값 %s)." % (6 * s, lin("x", p), lin("x", q), xmax, plain(M), xmin, plain(m)),
                topic="함수의 극대와 극소", level="하")


def q4(r):
    b = r.choice([2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 27])
    s = r.choice([1, -1])
    cnt = sum(1 for a in range(-60, 61) if 4 * a * a - 12 * b <= 0)
    strict = sum(1 for a in range(-60, 61) if 4 * a * a - 12 * b < 0)
    # 검산: 각 a 마다 f'(x) 의 부호를 판정
    for a in range(-12, 13):
        d = P(s * b, 2 * s * a, 3 * s)
        ok = s * ev(d, F(-a, 3)) >= 0          # 꼭짓점에서의 값
        assert ok == (4 * a * a - 12 * b <= 0)
    c0 = r.randint(-5, 5)
    f_txt = (("x^3 + ax^2 + %dx" % b) if s > 0 else ("−x^3 + ax^2 − %dx" % b)) + ("" if c0 == 0 else " %s %d" % ("+" if c0 > 0 else "−", abs(c0)))
    word = "증가" if s > 0 else "감소"
    ch, an = mc(r, cnt, [strict, cnt + 2, cnt - 2, cnt + 1, (cnt - 1) // 2, cnt * 2])
    return dict(type="mc", prompt="함수 f(x) = %s 실수 전체의 집합에서 %s하도록 하는 정수 a의 개수는?" % (jo(f_txt, "가", "이"), word), choices=ch, answer=an,
                why="모든 x에 대하여 f'(x) = %s3x^2 + 2ax %s %d %s 0이어야 하므로 판별식 4a^2 − %d ≤ 0, a^2 ≤ %d. 정수 a는 %d개." % ("" if s > 0 else "−", "+" if s > 0 else "−", b, "≥" if s > 0 else "≤", 12 * b, 3 * b, cnt),
                topic="실수 전체에서 증가·감소할 조건", level="중")


MVT = []
for p_ in range(-3, 4):
    for q_ in range(p_ + 1, 5):
        for a_ in range(-3, 4):
            # 3c^2 + 2ac − (p^2 + pq + q^2) − a(p + q) = 0
            cs = [x for x in rat_roots(P(-(p_ * p_ + p_ * q_ + q_ * q_) - a_ * (p_ + q_), 2 * a_, 3)) if p_ < x < q_]
            if cs and (q_ - p_) >= 2:
                MVT.append((p_, q_, a_, cs))


def q5(r):
    p, q, a, cs = r.choice(MVT)
    b = r.randint(-4, 4)
    f = P(0, b, a, 1)
    M = (ev(f, q) - ev(f, p)) / (q - p)
    for c in cs:
        assert ev(der(f), c) == M
    ans = sum(cs, F(0))
    allr = rat_roots(add(der(f), P(-M)))
    ch, an = mc(r, ans, [sum(allr, F(0)), F(p + q, 2), -ans, ans + 1, F(q - p, 2), M])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 닫힌구간 [%d, %d]에서 평균값 정리를 만족시키는 모든 실수 c의 값의 합은?" % (pstr(f), p, q), choices=ch, answer=an,
                why="[[f(%d) − f(%d)/%d − (%d)]] = %s = f'(c) = %s에서 c = %s 중 %d < c < %d인 것은 %s." % (q, p, q, p, plain(M), pstr(der(f), "c"), ", ".join(map(plain, allr)), p, q, ", ".join(map(plain, cs))),
                topic="평균값 정리", level="중")


def q6(r):
    while True:
        p, q = sorted(r.sample(range(-2, 4), 2))
        if (p + q) % 2:
            continue
        lo, hi = sorted(r.sample(range(-3, 6), 2))
        f0 = P(0, 3 * p * q, F(-3 * (p + q), 2), 1)
        cv = crit_vals(f0, lo, hi)
        if len(cv) < 3:
            continue
        c = r.randint(-5, 5)
        M = max(cv.values()) + c
        mn = min(cv.values()) + c
        if M != 0 and mn != 0 and len(set(cv.values())) >= 3:
            break
    f_txt = pstr(f0) + " + a"
    # 검산: 촘촘히 계산한 최대·최소
    grid = [ev(f0, lo + (hi - lo) * F(i, 600)) for i in range(601)]
    assert max(grid) <= M - c and min(grid) >= mn - c
    ans = int(mn)
    vals = sorted(set(cv.values()))
    ch, an = mc(r, ans, [int(v + c) for v in vals if v + c != mn] + [int(mn - c), int(M - mn), -ans])
    return dict(type="mc", prompt="닫힌구간 [%d, %d]에서 함수 f(x) = %s의 최댓값이 %d일 때, 최솟값은? (단, a는 상수이다.)" % (lo, hi, f_txt, M), choices=ch, answer=an,
                why="f'(x) = 3(%s)(%s). 끝점과 극값 후보: %s. 최댓값에서 a = %d, 최솟값 %d." % (lin("x", p), lin("x", q), ", ".join("f(%s) = %s + a" % (plain(x), plain(v)) for x, v in sorted(cv.items())), c, ans),
                topic="닫힌구간에서의 최대·최소", level="중")


def q7(r):
    while True:
        kind = r.choice(["3", "3", "2+1", "2"])
        s = r.choice([1, -1])
        if kind == "3":
            rt = sorted(r.sample(range(-2, 4), 3)); d = sc(mul(mul(P(-rt[0], 1), P(-rt[1], 1)), P(-rt[2], 1)), s)
        elif kind == "2+1":
            rt = r.sample(range(-2, 4), 2); d = sc(mul(mul(P(-rt[0], 1), P(-rt[0], 1)), P(-rt[1], 1)), s); rt = sorted(rt)
        else:
            rt = sorted(r.sample(range(-2, 4), 2)); d = sc(mul(P(-rt[0], 1), P(-rt[1], 1)), s)
        if 0 not in rt:
            break
    # 극대·극소 판정 (부호 변화)
    ext = {}
    for x in rt:
        L, R = sign_on(d, x - F(1, 2), x), sign_on(d, x, x + F(1, 2))
        ext[x] = "max" if (L, R) == ({1}, {-1}) else "min" if (L, R) == ({-1}, {1}) else None
    stm = []
    for x in rt:
        stm.append(("함수 f(x)는 x = %d에서 극대이다." % x, ext[x] == "max"))
        stm.append(("함수 f(x)는 x = %d에서 극소이다." % x, ext[x] == "min"))
    lo = min(rt) - 2
    for u, v in [(rt[0], rt[-1]), (lo, rt[0]), (rt[0], rt[1]), (rt[-2], rt[-1] + 1)]:
        if u < v:
            sg = sign_on(d, u, v)
            stm.append(("함수 f(x)는 닫힌구간 [%d, %d]에서 증가한다." % (u, v), sg == {1}))
            stm.append(("함수 f(x)는 닫힌구간 [%d, %d]에서 감소한다." % (u, v), sg == {-1}))
    ne = sum(1 for x in rt if ext[x])
    k = r.choice([ne, ne, ne + 1, max(1, ne - 1)])
    stm.append(("함수 f(x)가 극값을 갖는 x의 값은 %d개이다." % k, k == ne))
    stm = list(dict(stm).items())
    while True:
        pick = r.sample(stm, 3)
        truth = tuple(int(t) for _, t in pick)
        if truth != (0, 0, 0):
            break
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, opt_no = bogi_opts(r, key)
    fd = lambda x: float(ev(d, F(x).limit_denominator(10 ** 6)))
    xs = [min(min(rt) - 1.3, -0.7), max(max(rt) + 1.3, 0.7)]      # y축(원점)이 항상 그림 안에 들어오게
    ymax = max(abs(fd(xs[0] + (xs[1] - xs[0]) * i / 100)) for i in range(101))
    ycap = max(abs(fd((rt[i] + rt[i + 1]) / 2)) for i in range(len(rt) - 1)) * 1.6 + 1
    yl = min(ymax, ycap)
    # 눈금 글자는 곡선이 지나가지 않는 쪽에: 곡선이 올라가며 축을 지나면 오른쪽 아래, 내려가며 지나면 왼쪽 아래, 아래에서 접하면 축 위
    d1, d2 = der(d), der(der(d))
    def side(x):
        m = ev(d1, x)
        return "r" if m > 0 else "l" if m < 0 else ("up" if ev(d2, x) < 0 else "c")
    fig = graph_svg([(lambda x: float(sum(float(cc) * x ** i for i, cc in enumerate(d))), "", xs[1] - 0.9)],
                    (xs[0], xs[1]), (-yl, yl), xt=[(x, str(x), side(x)) for x in rt], W=230, Hh=140)
    # 이름표 y = f'(x) 는 곡선 오른쪽 끝의 반대쪽 빈 곳에 (곡선과 겹치지 않게)
    lab_y = 132 if fd(xs[1]) > 0 else 16
    fig = fig.replace("</svg>", '<text x="222" y="%d" font-size="11" font-style="italic" text-anchor="end">y = f\'(x)</text></svg>' % lab_y)
    return dict(type="mc", prompt="다항함수 f(x)의 도함수 y = f'(x)의 그래프가 그림과 같을 때, 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                figure=fig, box={"title": "보기", "lines": ["ㄱ. " + pick[0][0], "ㄴ. " + pick[1][0], "ㄷ. " + pick[2][0]]},
                choices=opts, answer=opt_no,
                why="f'(x) = %s. f'(x)의 부호가 +에서 −로 바뀌면 극대, −에서 +로 바뀌면 극소(부호가 안 바뀌는 근은 극값이 아님)." % pstr(d),
                topic="도함수의 그래프와 함수의 성질", level="중")


def q8(r):
    p, q = sorted(r.sample(range(-2, 3), 2))
    while q - p > 3:
        p, q = sorted(r.sample(range(-2, 3), 2))
    s = 1
    f = cub(p, q, 1, r.randint(-4, 4))
    M, m = ev(f, p), ev(f, q)
    assert M - m == (q - p) ** 3
    if r.random() < 0.6 and q - p >= 2:
        ans = int(M - m - 1)
        brute = sum(1 for k in range(int(m) - 3, int(M) + 4) if m < k < M)
        assert brute == ans
        ch, a = mc(r, ans, [ans + 1, ans + 2, ans - 1, int(M - m), int(M + m)], lo=0)
        prompt = "x에 대한 방정식 %s − k = 0이 서로 다른 세 실근을 갖도록 하는 정수 k의 개수는?" % pstr(f)
        why = "y = %s의 극댓값 %s, 극솟값 %s 사이에 k가 있어야 하므로 %s < k < %s, 정수 %d개." % (pstr(f), plain(M), plain(m), plain(m), plain(M), ans)
    else:
        ans = int(M + m)
        ch, a = mc(r, ans, [int(M), int(m), int(M - m), -ans, int(M + m + 1)])
        prompt = "x에 대한 방정식 %s = k가 서로 다른 두 실근을 갖도록 하는 모든 실수 k의 값의 합은?" % pstr(f)
        why = "직선 y = k가 극대점 또는 극소점을 지날 때, 즉 k = %s 또는 k = %s일 때 두 실근. 합 %d." % (plain(M), plain(m), ans)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a, why=why, topic="방정식의 실근의 개수", level="중")


def q9(r):
    p, q = sorted(r.sample(range(1, 6), 2))
    x = cub(p, q, 1, r.choice([0, 0, 1, 2, 3, 4, 5]))
    v, acc = der(x), der(der(x))
    assert sign_on(v, 0, p) == {1} and sign_on(v, p, q) == {-1} and sign_on(v, q, q + 4) == {1}
    kd = r.choice([0, 1, 2])
    if kd == 2:
        tm = F(p + q, 2)
        assert ev(acc, tm) == 0
        ans = ev(v, tm)
        ch, a = mc(r, ans, [-ans, ev(x, tm), ev(v, p + q), ans * 2, F(0)])
        ask = "점 P의 가속도가 0인 순간 점 P의 속도는?"
        why = "a(t) = %s = 0에서 t = %s. v(%s) = %s." % (pstr(acc, "t"), plain(tm), plain(tm), plain(ans))
    elif kd == 0:
        ans = int(ev(acc, q))
        ch, a = mc(r, ans, [int(ev(acc, p)), -ans, int(ev(v, q)), int(ev(acc, p + q)), ans // 2])
        ask = "점 P의 운동 방향이 두 번째로 바뀌는 순간의 가속도는?"
        why = "v(t) = %s = 6(t − %d)(t − %d), 방향은 t = %d, %d에서 바뀐다. a(t) = %s, a(%d) = %d." % (pstr(v, "t"), p, q, p, q, pstr(acc, "t"), q, ans)
    else:
        ans = int(ev(x, p))
        ch, a = mc(r, ans, [int(ev(x, q)), int(ev(v, p)), int(ev(x, p + 1)), -ans, int(ev(x, q) + ev(x, p))])
        ask = "점 P의 운동 방향이 처음으로 바뀌는 순간 점 P의 위치는?"
        why = "v(t) = 6(t − %d)(t − %d)이므로 t = %d에서 처음 바뀐다. x(%d) = %d." % (p, q, p, p, ans)
    return dict(type="mc", prompt="수직선 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 위치 x가 x = %s일 때, %s" % (pstr(x, "t"), ask), choices=ch, answer=a,
                why=why, topic="속도와 가속도", level="상")


def q10(r):
    p, q = r.choice([-3, -2, -1]), r.choice([1, 2, 3, 4])
    h0 = cub(p, q)          # h0(0) = 0, x ≥ 0 에서는 x = q 에서 극소(최소)
    assert ev(h0, q) < 0
    m = r.choice([1, 2, 3, -1])
    g = P(0, m)                       # g(x) = mx  →  f(x) = h0(x) + g(x) + k
    fpart = add(h0, g)
    need = -min(ev(h0, 0), ev(h0, q))
    # 검산: k = need 이면 x ≥ 0 에서 h0 + k ≥ 0, k 가 조금만 작아도 깨짐
    grid = [ev(h0, F(i, 50)) for i in range(0, 50 * (q + 3))]
    assert min(grid) + need >= 0 and min(grid) + need - F(1, 100) < 0
    ans = int(need)
    ch, a = mc(r, ans, [int(-ev(h0, p)), int(ev(h0, p)), -ans, int(-ev(h0, q) - ev(h0, p)), ans + 1])
    prompt = ("두 함수 f(x) = %s + k, g(x) = %s에 대하여 x ≥ 0인 모든 실수 x에서 부등식 f(x) ≥ g(x)가 성립하도록 하는 실수 k의 최솟값은?"
              % (pstr(fpart), pstr(g)))
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="h(x) = f(x) − g(x) = %s + k. h'(x) = 6(x + %d)(x − %d)이므로 x ≥ 0에서 최솟값은 h(%d) = %s + k ≥ 0. k ≥ %d." % (pstr(h0), -p, q, q, plain(ev(h0, q)), ans),
                topic="부등식에의 활용", level="상")


def q11(r):
    a = r.choice([1, 2, 3])
    b = r.randint(-5, 30)
    f = P(b, 0, -3 * a, 1)
    D, mn = 4 * a ** 3, b - 4 * a ** 3
    assert ev(f, 0) - ev(f, 2 * a) == D and ev(f, 2 * a) == mn
    t = r.choice([1, -1, 3])
    ans = int(ev(f, t))
    ch, an = mc(r, ans, [int(ev(f, t)) + D, int(ev(P(mn, 0, -3 * a, 1), t)), int(ev(P(b, 0, 3 * a, 1), t)), -ans, ans + 2 * a])
    return dict(type="mc", prompt="함수 f(x) = x^3 − 3ax^2 + b의 극댓값과 극솟값의 차가 %d이고 극솟값이 %d일 때, f(%d)의 값은? (단, a > 0, a, b는 상수이다.)" % (D, mn, t),
                choices=ch, answer=an,
                why="f'(x) = 3x(x − 2a)이므로 극댓값 f(0) = b, 극솟값 f(2a) = b − 4a^3. 4a^3 = %d에서 a = %d, b = %d. f(%d) = %d." % (D, a, b, t, ans),
                topic="극값을 이용한 미정계수", level="상")


TAN = []
for t1 in range(-3, 4):
    for t2 in range(t1, 4):
        for t3 in range(t2, 4):
            if t1 == t3:
                continue
            for p_ in range(-2, 4):
                s1, s2, s3 = t1 + t2 + t3, t1 * t2 + t2 * t3 + t1 * t3, t1 * t2 * t3
                b_ = 3 * p_ - 2 * s1
                if s2 == -b_ * p_ and abs(b_) <= 4:
                    TAN.append((sorted({t1, t2, t3}), (t1, t2, t3), p_, b_, s3))


def q12(r):
    while True:
        ts, mult, p, b, s3 = r.choice(TAN)
        c, d = r.randint(-3, 3), r.randint(-3, 3)
        f = P(d, c, b, 1)
        q0 = c * p + d - 2 * s3
        if ev(f, p) != q0:
            break
    eqn = add(add(f, mul(der(f), P(p, -1))), P(-q0))       # f(t) + f'(t)(p − t) − q0
    assert eqn == sc(mul(mul(P(-mult[0], 1), P(-mult[1], 1)), P(-mult[2], 1)), -2)
    slopes = [ev(der(f), t) for t in ts]
    for t, m in zip(ts, slopes):
        assert ev(f, t) + m * (p - t) == q0
    ans = int(sum(slopes))
    ch, an = mc(r, ans, [int(sum(ev(der(f), t) for t in mult)), -ans, int(slopes[0]), int(sum(slopes) - slopes[-1]), ans + 3])
    return dict(type="mc", prompt="점 (%d, %d)에서 곡선 y = %s에 그은 모든 접선의 기울기의 합은?" % (p, q0, pstr(f)), choices=ch, answer=an,
                why="접점 (t, f(t))의 접선 y = f'(t)(x − t) + f(t)에서 x = %d일 때 y = %d이므로 %s = 0, t = %s. 기울기 %s의 합 %d."
                % (p, q0, pstr(eqn, "t"), ", ".join(map(str, ts)), ", ".join(map(plain, slopes)), ans),
                topic="곡선 밖의 점에서 그은 접선", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    while True:
        p, q = sorted(r.sample(range(-3, 4), 2))
        M = r.randint(-6, 12)
        f0 = cub(p, q)
        c = M - ev(f0, p)
        f = add(f0, P(c))
        ans = ev(f, q)
        if ans != 0 and f[2] != 0 and f[1] != 0:
            break
    assert ans == M - (q - p) ** 3
    return dict(type="short", prompt="함수 f(x) = 2x^3 + ax^2 + bx + c가 x = %d, x = %d에서 극값을 갖고 극댓값이 %d일 때, 극솟값을 구하시오. (단, a, b, c는 상수이다.)" % (p, q, M),
                answer=plain(ans), accept=[fs(ans)],
                why="f'(x) = 6(%s)(%s)에서 a = %s, b = %s. 극댓값 f(%d) = %d에서 c = %s, 극솟값 f(%d) = %s." % (lin("x", p), lin("x", q), plain(f[2]), plain(f[1]), p, M, plain(c), q, plain(ans)),
                topic="극값과 미정계수", level="중")


def s14(r):
    while True:
        b, c, d = r.randint(-3, 3), r.randint(-4, 4), r.randint(-4, 4)
        t = r.choice([-2, -1, 1, 2])
        f = P(d, c, b, 1)
        s = -2 * t - b
        if s != t:
            break
    m = ev(der(f), t)
    n = ev(f, t) - m * t
    tl = P(n, m)
    diff = add(f, sc(tl, -1))
    assert diff == mul(mul(P(-t, 1), P(-t, 1)), P(-s, 1))
    B = (s, ev(f, s))
    assert ev(tl, s) == B[1]
    prompt = "곡선 y = %s 위의 점 A(%d, %s)에서의 접선이 이 곡선과 만나는 점 중 A가 아닌 점을 B라 할 때, 점 B의 좌표를 구하시오. (풀이 과정을 쓰시오.)" % (pstr(f), t, plain(ev(f, t)))
    model = ("y' = %s이므로 점 A에서의 접선의 기울기는 %s이고, 접선의 방정식은 y = %s.\n"
             "%s = %s에서 %s = 0, 즉 %s = 0. 따라서 x = %d이고 B(%d, %s)."
             % (pstr(der(f)), plain(m), pstr(tl), pstr(f), pstr(tl), pstr(diff), fac2(t, s), s, s, plain(B[1])))
    return dict(type="essay", prompt=prompt, answer="B(%d, %s)" % (s, plain(B[1])), model=model, h=48,
                keyPoints=["기울기 %s" % plain(m), "접선 y = %s" % pstr(tl), "%s = 0" % fac2(t, s), "B(%d, %s)" % (s, plain(B[1]))],
                rubric=[{"text": "접선의 기울기 f'(%d) = %s" % (t, plain(m)), "points": 2}, {"text": "접선의 방정식 y = %s" % pstr(tl), "points": 2},
                        {"text": "곡선과 접선의 식을 연립하여 %s = 0으로 정리" % fac2(t, s), "points": 2},
                        {"text": "B(%d, %s)" % (s, plain(B[1])), "points": 2}],
                topic="접선과 곡선의 교점", level="중상")


BOX = []
for a_ in range(6, 41):
    for b_ in range(a_, 41):
        D = a_ * a_ - a_ * b_ + b_ * b_
        if isqrt(D) ** 2 == D and (a_ != b_ or a_ % 6 == 0):
            x_ = F(a_ + b_ - isqrt(D), 6)
            if 0 < x_ < F(a_, 2):
                BOX.append((a_, b_, x_))


def s15(r):
    a, b, x0 = r.choice([t for t in BOX if (t[0] == t[1]) == (r.random() < 0.35)] or BOX)
    V = mul(mul(P(0, 1), P(a, -2)), P(b, -2))
    dV = der(V)
    assert ev(dV, x0) == 0
    Vmax = ev(V, x0)
    grid = max(ev(V, F(a, 2) * F(i, 1000)) for i in range(1, 1000))
    assert grid <= Vmax
    other = [x for x in rat_roots(dV) if x != x0]
    dVs = pstr(dV)
    shape = "정사각형" if a == b else "직사각형"
    size = ("한 변의 길이가 %d인 정사각형" % a) if a == b else ("가로의 길이가 %d, 세로의 길이가 %d인 직사각형" % (b, a))
    prompt = ("%s 모양의 종이의 네 귀퉁이에서 한 변의 길이가 x인 정사각형을 잘라 내고, 남은 부분을 접어서 뚜껑이 없는 상자를 만들려고 한다. "
              "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 상자의 부피를 V(x)라 할 때, V(x)를 x에 대한 식으로 나타내고 x의 값의 범위를 구하시오.\n"
              "(2) 상자의 부피의 최댓값을 구하시오.") % size
    Vs = "x(%d − 2x)^2" % a if a == b else "x(%d − 2x)(%d − 2x)" % (b, a)
    model = ("(1) V(x) = %s, 0 < x < %s.\n(2) V'(x) = %s = %s이므로 0 < x < %s에서 V'(x) = 0인 x는 %s이다. x = %s의 좌우에서 V'(x)의 부호가 +에서 −로 바뀌므로 극대이면서 최대이다.\n"
             "최댓값은 V(%s) = %s."
             % (Vs, plain(F(a, 2)), dVs, "4(%s)(%s)" % (lin("3x", 3 * x0) if (3 * x0).denominator == 1 else lin("x", x0), lin("x", other[0]) if other else "?"),
                plain(F(a, 2)), plain(x0), plain(x0), plain(x0), plain(Vmax)))
    # 인수 표기 검산
    if (3 * x0).denominator == 1 and x0.denominator != 1:
        assert sc(mul(P(-3 * x0, 3), P(-other[0], 1)), 4) == dV
        fac = "4(%s)(%s)" % (lin("3x", 3 * x0), lin("x", other[0]))
    else:
        fac = "12(%s)(%s)" % (lin("x", x0), lin("x", other[0]))
        assert sc(mul(P(-x0, 1), P(-other[0], 1)), 12) == dV
    model = model.replace("4(%s)(%s)" % (lin("3x", 3 * x0), lin("x", other[0])) if (3 * x0).denominator == 1 else "4(%s)(%s)" % (lin("x", x0), lin("x", other[0])), fac)
    return dict(type="essay", prompt=prompt, answer="(1) V(x) = %s (0 < x < %s) (2) %s" % (Vs, plain(F(a, 2)), plain(Vmax)), model=model, h=60,
                keyPoints=["V(x) = %s" % Vs, "0 < x < %s" % plain(F(a, 2)), "V'(x) = %s" % fac, "x = %s에서 최대" % plain(x0), "최댓값 %s" % plain(Vmax)],
                rubric=[{"text": "(1) V(x) = %s" % Vs, "points": 2}, {"text": "x의 값의 범위 0 < x < %s" % plain(F(a, 2)), "points": 1},
                        {"text": "(2) V'(x) = %s%s 구함(전개한 식 %s도 인정)" % (fac, _eul_end(fac), dVs), "points": 2},
                        {"text": "x = %s에서 극대이면서 최대임을 보임(증감표 또는 그래프)" % plain(x0), "points": 3},
                        {"text": "최댓값 %s" % plain(Vmax), "points": 2}],
                topic="최대·최소의 활용", level="상")


def _eul_end(t):
    """'…(x − 15)' / '…(x − [[35/3]])' 뒤 을/를 (분수는 분자 끝 숫자로 읽는다)"""
    import re as _re
    m = _re.search(r"(\d+)/\d+\]\]\)$", t) or _re.search(r"(\d+)\)$", t)
    return "를" if m and m.group(1)[-1] in "2459" else "을"

def fac2(u, w):
    """(x − u)^2(x − w) 표기 (근이 0이면 x, x^2 으로)"""
    if u == 0:
        return "x^2(%s)" % lin("x", w)
    if w == 0:
        return "x(%s)^2" % lin("x", u)
    return "(%s)^2(%s)" % (lin("x", u), lin("x", w))


def s16(r):
    """(가)(나) 조건을 만족시키는 삼차함수 모두 찾기 — x축에 접하는 자리(중근)를 경우로 나눈다"""
    p, rr = r.choice([(p, q) for p in range(-3, 4) for q in range(-4, 5) if p != q and (p - q) % 2 == 0 and abs(p - q) <= 4])
    # f(x) = (x − u)^2(x − w) (u ≠ w), f'(x) = (x − u)(3x − 2w − u) → 극값을 갖는 x 는 u, (2w + u)/3
    A = (F(p), F(rr))                       # ① x = p 에서 x축에 접함: 중근 p, 다른 근 rr
    B = (F(rr), F(3 * p - rr, 2))           # ② x = rr 에서 x축에 접함: 중근 rr, 다른 근 w 는 (2w + rr)/3 = p
    C = (F(3 * p - 2 * rr), F(rr))          # ③ rr 가 중근이 아닌 근: 중근 u 는 (2rr + u)/3 = p
    funcs = [A, B, C]
    poly = lambda t: mul(mul(P(-t[0], 1), P(-t[0], 1)), P(-t[1], 1))
    # 전수 검산: 중근 u, 다른 근 w 를 1/2 간격으로 모두 넣어 보아 조건 (가)(나)에 맞는 것이 이 셋뿐인지
    found = set()
    for u2 in range(-40, 41):
        for w2 in range(-40, 41):
            u, w = F(u2, 2), F(w2, 2)
            if u != w and rr in (u, w) and ev(der(poly((u, w))), p) == 0:
                found.add((u, w))
    assert found == set(funcs) and len(found) == 3, (p, rr, found)
    assert all(x.denominator == 1 for t in funcs for x in t)
    for t in funcs:
        f = poly(t); assert f[3] == 1 and ev(f, rr) == 0 and ev(der(f), p) == 0 and len(set(rat_roots(f))) == 2
    # (2) 극솟값(또는 극댓값)이 0인 함수는 ②뿐: 중근이 다른 근보다 크면 중근에서 극소(값 0)
    zero_min = [t for t in funcs if t[0] > t[1]]; zero_max = [t for t in funcs if t[0] < t[1]]
    if rr > p:
        assert zero_min == [B]; w0, w1 = "극솟값", "극댓값"
    else:
        assert zero_max == [B]; w0, w1 = "극댓값", "극솟값"
    fB = poly(B)
    ans = ev(fB, p)
    assert ans == F((rr - p) ** 3, 2) and ans.denominator == 1 and (ans > 0) == (w1 == "극댓값")
    cv = sorted(rat_roots(der(fB)))
    assert cv == sorted([F(p), F(rr)])
    ans = int(ans)
    names = [fac2(*t) for t in funcs]
    prompt = ("최고차항의 계수가 1인 삼차함수 f(x)가 다음 조건을 만족시킨다.\n(가) f'(%d) = 0, f(%d) = 0\n(나) 방정식 f(x) = 0의 서로 다른 실근의 개수는 2이다.\n"
              "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 조건을 만족시키는 함수 f(x)를 모두 구하시오. (인수분해된 꼴로 써도 된다.)\n"
              "(2) (1)에서 구한 함수 중 %s이 0인 함수의 %s을 구하시오.") % (p, rr, w0, w1)
    model = ("(1) (나)에서 f(x) = 0은 중근을 가지므로 f(x) = (x − α)^2(x − β) (α ≠ β)로 놓을 수 있고, 이때 y = f(x)의 그래프는 x = α에서 x축에 접한다. "
             "f'(x) = (x − α)(3x − α − 2β)이므로 f'(x) = 0인 x는 α, [[α + 2β/3]]이다.\n"
             "① α = %d인 경우: f(%d) = 0에서 β = %d, f(x) = %s.\n"
             "② α = %d이고 [[α + 2β/3]] = %d인 경우: β = %s, f(x) = %s.\n"
             "③ β = %d이고 [[α + 2β/3]] = %d인 경우: α = %s, f(x) = %s.\n"
             "(2) 최고차항의 계수가 양수이므로 α > β일 때 x = α에서 극솟값 0, α < β일 때 x = α에서 극댓값 0을 갖는다. %s이 0인 것은 ② f(x) = %s뿐이고, "
             "이 함수는 x = %d에서 %s을 가지므로 f(%d) = %d."
             % (p, rr, rr, names[0], rr, p, plain(B[1]), names[1], rr, p, plain(C[0]), names[2], w0, names[1], p, w1, p, ans))
    return dict(type="essay", prompt=prompt, answer="(1) f(x) = %s, f(x) = %s, f(x) = %s (2) %d" % (names[0], names[1], names[2], ans), model=model, h=72,
                keyPoints=["중근을 가짐: f(x) = (x − α)^2(x − β)", names[0], names[1], names[2], "%s %d" % (w1, ans)],
                rubric=[{"text": "(나)에서 f(x) = 0이 중근을 가짐(그래프가 x축에 접함)을 알고 f(x) = (x − α)^2(x − β) 꼴로 놓음", "points": 2},
                        {"text": "경우 ① x = %d에서 x축에 접할 때 f(x) = %s (전개한 식도 인정)" % (p, names[0]), "points": 3},
                        {"text": "경우 ② x = %d에서 x축에 접할 때 f(x) = %s (전개한 식도 인정)" % (rr, names[1]), "points": 3},
                        {"text": "경우 ③ x = %d에서 x축과 접하지 않고 만날 때 f(x) = %s (전개한 식도 인정)" % (rr, names[2]), "points": 3},
                        {"text": "(2) %s이 0인 함수를 골라 %s %d%s 구함" % (w0, w1, ans, "를" if abs(ans) % 10 in (2, 4, 5, 9) else "을"), "points": 3}],
                topic="조건을 만족시키는 삼차함수(경우 나누기)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
