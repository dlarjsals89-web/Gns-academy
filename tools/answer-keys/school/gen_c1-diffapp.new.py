#!/usr/bin/env python3
"""미적1-06 「도함수의 활용」(c1-diffapp, 2차 — 새 범위) ③ 응용·심화 — 학교 시험형 20회분 생성기 (2층 문제 검수팀 미적1-2팀, 2026-12-22).
범위: 그래프 개형, 최대·최소, 방정식·부등식에의 활용, 속도·가속도. 접선·평균값 정리(c1-tan), 증가·감소·극값 자체(c1-incdec)는 넣지 않는다
(개형을 그리거나 최대·최소·실근 개수를 구하려고 극값을 쓰는 것은 된다).
옛 gen_c1-diffapp.py 에서 범위 밖 문항(1~5·7·11·12·13·14번)을 빼고 새 문항으로 바꿨다. 6·8·9·10·15·16번은 범위 안이라 그대로 쓴다.
정답은 다항식 계산(Fraction)으로 구하고, 최대최소는 촘촘한 격자 계산, 실근 개수는 sympy(스튀름) 전수 조사로 한 번 더 확인한다."""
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

META = dict(unit="c1-diffapp", tag="미적1-06", title="도함수의 활용", grade="미적분1")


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


# ---------------------------------------------------------------- 서답·서술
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


# ---------------------------------------------------------------- 새 범위(그래프 개형·최대최소·방정식과 부등식·속도와 가속도)용 새 문항
# 옛 1~5·7·11·12·13·14번(접선·증가감소·극값·평균값 정리)은 c1-tan · c1-incdec 범위라 뺐다.
import sympy as _sp
_X = _sp.Symbol("x", real=True)


def _sx(c):
    return sum(_sp.Rational(F(k).numerator, F(k).denominator) * _X ** i for i, k in enumerate(c))


def nroots(c, lo=None, hi=None):
    """다항식 c = 0 의 서로 다른 실근 개수 (sympy 스튀름 — 정확한 계산). lo/hi 를 주면 열린구간 (lo, hi) 안의 근만."""
    pl_ = _sp.Poly(_sx(c), _X)
    if lo is None and hi is None:
        return pl_.count_roots()
    n = pl_.count_roots(lo, hi)                       # 닫힌구간 [lo, hi]
    for e in (lo, hi):
        if e is not None and ev(c, F(e)) == 0:
            n -= 1
    return n


def mnum(v):
    return fs(v).replace("-", "−")


def fac6(k, p, q, v="x"):
    """k(x − p)(x − q) 표기 — 근이 0이면 (x) 대신 x"""
    a = v if p == 0 else "(%s)" % lin(v, p)
    b = v if q == 0 else "(%s)" % lin(v, q)
    return "%s%s%s" % (mnum(k), a, b)


def q1(r):
    """속도: v = dx/dt"""
    while True:
        a, b, c = r.randint(-4, 4), r.randint(-6, 6), r.choice([0, 0, 1, 2, 3, 5])
        k = r.choice([1, 2, 3, 4])
        x = P(c, b, a, 1)
        v = ev(der(x), k)
        if a != 0 and b != 0 and v != 0 and v != ev(x, k) and v != ev(der(der(x)), k):
            break
    h = F(1, 10 ** 6)
    assert abs((ev(x, k + h) - ev(x, k - h)) / (2 * h) - v) < F(1, 10 ** 4)       # 수치 미분으로 확인
    ch, an = mc(r, int(v), [int(ev(der(der(x)), k)), int(ev(x, k)), int(3 * k * k + a * k + b), int(v - b), int(v + 2 * a), -int(v)])
    return dict(type="mc", prompt="수직선 위를 움직이는 점 P의 시각 t에서의 위치 x가 x = %s일 때, 시각 t = %d에서의 점 P의 속도는?" % (pstr(x, "t"), k), choices=ch, answer=an,
                why="v = [[dx/dt]] = %s이므로 t = %d일 때 v = %d." % (pstr(der(x), "t"), k, v), topic="속도", level="하")


def q2(r):
    """닫힌구간에서의 최댓값·최솟값 (계수가 모두 주어진 삼차함수)"""
    while True:
        p, q = sorted(r.sample(range(-2, 4), 2))
        s = r.choice([1, -1])
        f = cub(p, q, s, r.randint(-5, 6))
        lo, hi = p - r.choice([1, 2]), q + r.choice([0, 1])
        if r.random() < 0.5:
            lo, hi = p - r.choice([0, 1]), q + r.choice([1, 2])
        cv = crit_vals(f, lo, hi)
        M, m = max(cv.values()), min(cv.values())
        if len(set(cv.values())) >= 3 and q - p <= 3 and abs(M) < 120 and abs(m) < 120:
            break
    grid = [ev(f, lo + (hi - lo) * F(i, 600)) for i in range(601)]
    assert max(grid) == M and min(grid) == m                                    # 촘촘히 계산한 값으로 확인(끝점·임계점이 격자에 들어 있다)
    kind = r.choice(["합", "차"])
    ans = int(M + m) if kind == "합" else int(M - m)
    vals = sorted(set(cv.values()))
    wrong = [int(a_ + b_) if kind == "합" else int(abs(a_ - b_)) for a_ in vals for b_ in vals if a_ != b_] + [int(M), int(m), int(M - m), int(M + m)]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="닫힌구간 [%s, %s]에서 함수 f(x) = %s의 최댓값을 M, 최솟값을 m이라 할 때, %s의 값은?" % (mnum(lo), mnum(hi), pstr(f), "M + m" if kind == "합" else "M − m"),
                choices=ch, answer=an,
                why="f'(x) = %s. 구간의 양 끝과 극값을 갖는 점의 함숫값: %s. M = %s, m = %s이므로 %s."
                % (fac6(6 * s, p, q), ", ".join("f(%s) = %s" % (mnum(x_), mnum(v_)) for x_, v_ in sorted(cv.items())), mnum(M), mnum(m), mnum(ans)),
                topic="닫힌구간에서의 최대·최소", level="하")


def q3(r):
    """속도가 V 인 순간의 가속도"""
    while True:
        t0, t1 = r.choice([1, 2, 3, 4]), r.choice([-1, -2, -3, -4])
        if (t0 + t1) % 2:
            continue
        a = F(-3 * (t0 + t1), 2)
        V = r.choice([x_ for x_ in range(-6, 13) if x_])
        b = V + 3 * t0 * t1
        x = P(0, b, a, 1)
        if b != 0:
            break
    v, ac = der(x), der(der(x))
    # 검산: t ≥ 0 에서 v(t) = V 인 시각은 t0 하나뿐
    rts = rat_roots(add(v, P(-V)))
    assert sorted(rts) == sorted([F(t0), F(t1)]) and [t for t in rts if t >= 0] == [F(t0)]
    ans = int(ev(ac, t0))
    assert ans == 3 * (t0 - t1)
    ch, an = mc(r, ans, [int(ev(ac, -t1)), int(ev(x, t0)), int(6 * t0) + 3, int(6 * t0 - 3), V, int(ev(ac, t0 + 1)), int(ev(ac, t0)) - 6])
    return dict(type="mc", prompt="수직선 위를 움직이는 점 P의 시각 t (t ≥ 0)에서의 위치 x가 x = %s이다. 점 P의 속도가 %s인 순간의 가속도는?" % (pstr(x, "t"), mnum(V)), choices=ch, answer=an,
                why="v = %s = %s에서 3(t − %d)(t + %d) = 0, t ≥ 0이므로 t = %d. a = %s이므로 t = %d일 때 가속도는 %d." % (pstr(v, "t"), mnum(V), t0, -t1, t0, pstr(ac, "t"), t0, ans),
                topic="속도와 가속도", level="하")


def q4(r):
    """삼차방정식의 서로 다른 실근의 개수 (극값의 부호)"""
    want = r.choice([1, 2, 3, 3, 1])
    while True:
        p, q = sorted(r.sample(range(-2, 4), 2))
        f0 = cub(p, q)
        M0, m0 = ev(f0, p), ev(f0, q)                 # 극댓값, 극솟값 (c = 0 일 때)
        if want == 2:
            c = -r.choice([M0, m0])
        elif want == 3:
            c = r.randint(int(-M0) + 1, int(-m0) - 1) if M0 - m0 >= 2 else None
        else:
            c = r.choice([int(-m0) + r.randint(1, 6), int(-M0) - r.randint(1, 6)])
        if c is None or abs(c) > 40 or c == 0:
            continue
        f = add(f0, P(c))
        M, m = ev(f, p), ev(f, q)
        n = 3 if M * m < 0 else 2 if M * m == 0 else 1
        if n == want:
            break
    assert nroots(f) == n                              # sympy 로 실근 개수를 다시 셈
    chs = r.choice([["0", "1", "2", "3", "4"], ["1", "2", "3", "4", "5"]])      # 정답 번호가 ②~④에만 몰리지 않게 보기 범위를 둘 중 하나로
    return dict(type="mc", prompt="방정식 %s = 0의 서로 다른 실근의 개수는?" % pstr(f), choices=chs, answer=str(chs.index(str(n)) + 1),
                why="f(x) = %s 하면 f'(x) = %s. 극댓값 f(%s) = %s, 극솟값 f(%s) = %s이고 (극댓값) × (극솟값) %s 0이므로 서로 다른 실근은 %d개."
                % (jo(pstr(f), "라", "이라"), fac6(6, p, q), mnum(p), mnum(M), mnum(q), mnum(m), "<" if n == 3 else "=" if n == 2 else ">", n),
                topic="방정식의 실근의 개수", level="중")


def q5(r):
    """두 점의 속도가 같아지는 순간"""
    while True:
        pp, qq = r.sample([1, 2, 3, 4], 2)
        a, b = r.randint(-8, 8), r.randint(-8, 8)
        t0 = F(b - a, 2 * (pp - qq))
        if t0 > 0 and t0.denominator == 1 and a != 0 and b != 0:
            xP, xQ = P(0, a, pp), P(0, b, qq)
            d = abs(ev(xP, t0) - ev(xQ, t0))
            if d != 0:
                break
    assert ev(der(xP), t0) == ev(der(xQ), t0) and [t for t in rat_roots(add(der(xP), sc(der(xQ), -1)))] == [t0]
    ans = int(d)
    t0 = int(t0)
    ch, an = mc(r, ans, [int(abs(ev(xP, t0) + ev(xQ, t0))), t0, int(abs(ev(der(xP), t0))), int(abs(ev(xP, t0))), int(abs(ev(xQ, t0))), ans + t0], lo=0)
    return dict(type="mc", prompt="수직선 위를 움직이는 두 점 P, Q의 시각 t (t ≥ 0)에서의 위치가 각각 x_{P} = %s, x_{Q} = %s이다. 두 점 P, Q의 속도가 같아지는 순간 두 점 P, Q 사이의 거리는?" % (pstr(xP, "t"), pstr(xQ, "t")),
                choices=ch, answer=an,
                why="두 점의 속도는 v_{P} = %s, v_{Q} = %s이고, 두 속도가 같아지는 시각은 t = %d. 이때 x_{P} = %s, x_{Q} = %s이므로 거리는 %d."
                % (pstr(der(xP), "t"), pstr(der(xQ), "t"), t0, mnum(ev(xP, t0)), mnum(ev(xQ, t0)), ans),
                topic="속도와 가속도", level="중")


def q7(r):
    """포물선과 x축 사이에 내접하는 직사각형의 넓이의 최댓값"""
    k, n = r.choice([1, 2, 3]), r.choice([1, 2, 3])
    top = 3 * k * n * n
    S = mul(P(0, 2), P(top, 0, -k))                   # S(t) = 2t(top − kt^2), 0 < t < √3·n
    dS = der(S)
    assert ev(dS, n) == 0 and ev(S, n) == 4 * k * n ** 3
    grid = max(ev(S, F(i, 400) * n * F(1732, 1000)) for i in range(1, 400))
    assert grid <= ev(S, n)
    kind = r.choice(["넓이", "넓이", "둘레"])
    if kind == "넓이":
        ans = 4 * k * n ** 3
        wrong = [2 * k * n ** 3, 2 * n * top, 8 * k * n ** 3, 4 * k * n * n, n * top, 6 * k * n ** 3]
        ask = "이 직사각형의 넓이의 최댓값은?"
        end = "최댓값은 S(%d) = %d." % (n, ans)
    else:
        ans = 4 * n + 4 * k * n * n
        wrong = [2 * n + 2 * k * n * n, 4 * k * n ** 3, 4 * n + 2 * k * n * n, 2 * n + 4 * k * n * n, ans + 4, 2 * ans]
        ask = "이 직사각형의 넓이가 최대일 때, 직사각형의 둘레의 길이는?"
        end = "넓이가 최대일 때 가로 %d, 세로 %d이므로 둘레의 길이는 %d." % (2 * n, 2 * k * n * n, ans)
    ch, an = mc(r, ans, wrong, lo=0)
    curve = pstr(P(top, 0, -k))
    return dict(type="mc", prompt="곡선 y = %s x축으로 둘러싸인 도형에 내접하고 한 변이 x축 위에 있는 직사각형이 있다. %s" % (jo(curve, "와", "과"), ask), choices=ch, answer=an,
                why="제1사분면의 꼭짓점을 (t, %s)이라 하면 넓이 S(t) = 2t(%s), S'(t) = %s = 0에서 t = %d (t > 0). t = %d의 좌우에서 S'(t)의 부호가 +에서 −로 바뀌므로 최대이다. %s"
                % (pstr(P(top, 0, -k), "t"), pstr(P(top, 0, -k), "t"), pstr(dS, "t"), n, n, end),
                topic="최대·최소의 활용", level="중")


def q11(r):
    """양의 실근·음의 실근의 개수 조건"""
    while True:
        kind = r.choice(["양2음1", "음2양1"])
        p, q = sorted(r.sample([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5], 2))
        c = r.randint(-6, 6)
        f = cub(p, q, 1, c)
        fp, fq, f0 = ev(f, p), ev(f, q), ev(f, 0)
        if kind == "양2음1":
            lo_, hi_ = fq, f0                         # 극솟값 < k < f(0)
            ok = q > 0 and fq < f0
        else:
            lo_, hi_ = f0, fp                         # f(0) < k < 극댓값
            ok = p < 0 and f0 < fp
        if ok and 2 <= hi_ - lo_ - 1 <= 30 and max(abs(x_) for x_ in f) <= 90:
            break
    ans = int(hi_ - lo_ - 1)
    # 전수 검산: 정수 k 를 하나씩 넣어 양의 실근·음의 실근 개수를 sympy 로 직접 셈
    cnt = 0
    for k in range(int(min(fp, fq, f0)) - 3, int(max(fp, fq, f0)) + 4):
        g = add(f, P(-k))
        pos, neg = nroots(g, 0, None), nroots(g, None, 0)
        if (pos, neg) == ((2, 1) if kind == "양2음1" else (1, 2)):
            cnt += 1
    assert cnt == ans, (p, q, c, kind, cnt, ans)
    ch, an = mc(r, ans, [ans + 1, ans + 2, ans - 1, int(fp - fq - 1), int(fp - fq), int(hi_ - lo_ + 1)], lo=0)
    want = "서로 다른 두 개의 양의 실근과 한 개의 음의 실근" if kind == "양2음1" else "서로 다른 두 개의 음의 실근과 한 개의 양의 실근"
    rng = "%s < k < %s" % (mnum(lo_), mnum(hi_))
    return dict(type="mc", prompt="x에 대한 방정식 %s = k가 %s을 갖도록 하는 정수 k의 개수는?" % (pstr(f), want), choices=ch, answer=an,
                why="f(x) = %s 하면 f'(x) = %s이고 극댓값 f(%s) = %s, 극솟값 f(%s) = %s, f(0) = %s. y = f(x)의 그래프와 직선 y = k의 교점의 x좌표의 부호를 따지면 %s. 정수 k는 %d개."
                % (jo(pstr(f), "라", "이라"), fac6(6, p, q), mnum(p), mnum(fp), mnum(q), mnum(fq), mnum(f0), rng, ans),
                topic="방정식의 실근의 부호", level="상")


def q12(r):
    """모든 실수에서 성립하는 사차 부등식"""
    if r.random() < 0.7:
        a, b = r.choice([-3, -2, -1]), r.choice([1, 2, 3])
        h = P(0, 0, 6 * a * b, -4 * (a + b), 3)       # h'(x) = 12x(x − a)(x − b)
        assert der(h) == sc(mul(mul(P(0, 1), P(-a, 1)), P(-b, 1)), 12)
        mn = min(ev(h, a), ev(h, b))
        dtxt = "h'(x) = 12x(%s)(%s)이므로 h(x)는 x = %s, x = %s에서 극소. h(%s) = %s, h(%s) = %s" % (lin("x", a), lin("x", b), mnum(a), mnum(b), mnum(a), mnum(ev(h, a)), mnum(b), mnum(ev(h, b)))
        wrong = [int(-max(ev(h, a), ev(h, b))), int(mn), int(-mn) + 1, int(-(ev(h, a) + ev(h, b))), int(-mn) // 2, int(-mn) - 1]
    else:
        c = r.choice([-3, -2, -1, 1, 2, 3])
        m_ = r.choice([1, 1, 2]) if abs(c) < 3 else 1
        h = P(0, -4 * m_ * c ** 3, 0, 0, m_)          # h'(x) = 4m(x^3 − c^3)
        mn = ev(h, c)
        assert mn == -3 * m_ * c ** 4 and ev(der(h), c) == 0
        dtxt = "h'(x) = %s = 0인 실수 x는 %s뿐이고 이때 극소이면서 최소. h(%s) = %s" % (pstr(der(h)), mnum(c), mnum(c), mnum(mn))
        wrong = [int(mn), int(-mn) + 1, int(m_ * c ** 4), int(4 * m_ * abs(c) ** 3), int(-mn) - 1, int(-mn) * 2]
    ans = int(-mn)
    grid = min(ev(h, F(i, 40)) for i in range(-40 * 7, 40 * 7 + 1))
    assert grid == mn and ev(h, 8) > 0 and ev(h, -8) > 0                         # 촘촘한 격자에서의 최솟값
    assert nroots(add(h, P(ans))) >= 1 and nroots(add(h, P(ans + 1))) == 0       # k = 답이면 0 이 되는 점이 있고, 더 크면 항상 양수
    assert _sp.Poly(_sx(add(h, P(ans - 1))), _X).count_roots() >= 2              # k 가 1 작으면 음수인 곳이 생김(부호가 바뀜)
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="모든 실수 x에 대하여 부등식 %s + k ≥ 0이 성립하도록 하는 실수 k의 최솟값은?" % pstr(h), choices=ch, answer=an,
                why="h(x) = %s 하면 %s. h(x)의 최솟값이 %s이므로 %s + k ≥ 0에서 k ≥ %d." % (jo(pstr(h), "라", "이라"), dtxt, mnum(mn), mnum(mn), ans),
                topic="부등식에의 활용", level="상")


# ---------------------------------------------------------------- 서답·서술 (새 문항)
def s13(r):
    """사차방정식이 서로 다른 네 실근을 가질 조건"""
    while True:
        a, b = r.choice([-3, -2, -1]), r.choice([1, 2, 3])
        c = r.randint(-6, 6)
        h = P(c, 0, 6 * a * b, -4 * (a + b), 3)
        top, low = ev(h, 0), max(ev(h, a), ev(h, b))
        ans = int(top - low - 1)
        if 2 <= ans <= 70:
            break
    cnt = sum(1 for k in range(int(min(ev(h, a), ev(h, b))) - 3, int(top) + 4) if nroots(add(h, P(-k))) == 4)      # 전수 검산
    assert cnt == ans, (a, b, c, cnt, ans)
    return dict(type="short", prompt="x에 대한 방정식 %s = k가 서로 다른 네 실근을 갖도록 하는 정수 k의 개수를 구하시오." % pstr(h), answer=str(ans), accept=[str(ans), "%d개" % ans], unit="개",
                why="f(x) = %s 하면 f'(x) = 12x(%s)(%s). 극솟값 f(%s) = %s, f(%s) = %s, 극댓값 f(0) = %s이므로 %s < k < %s. 정수 k는 %d개."
                % (jo(pstr(h), "라", "이라"), lin("x", a), lin("x", b), mnum(a), mnum(ev(h, a)), mnum(b), mnum(ev(h, b)), mnum(top), mnum(low), mnum(top), ans),
                topic="방정식의 실근의 개수(사차함수의 그래프)", level="중")


def s14(r):
    """속도의 활용 서술형: (가) 똑바로 위로 던진 물체 — 최고 높이와 지면에 닿는 순간의 속도 / (나) 브레이크를 밟은 자동차 — 멈출 때까지 걸린 시간과 움직인 거리"""
    if r.random() < 0.5:
        T, s = r.choice([(T, s) for T in range(2, 9) for s in range(0, 4) if T > s and (T + s) % 2 == 0])
        h0, v0 = 5 * T * s, 5 * (T - s)
        h = P(h0, v0, -5)
        v = der(h)
        tt = F(T - s, 2)
        hmax = ev(h, tt)
        vland = ev(v, T)
        assert ev(v, tt) == 0 and ev(h, T) == 0 and hmax == F(5 * (T + s) ** 2, 4) and vland == -5 * (T + s)
        assert all(ev(h, F(i, 50)) > 0 for i in range(1, 50 * T)) and max(ev(h, F(i, 100)) for i in range(0, 100 * T + 1)) == hmax
        start = "지면에서" if s == 0 else "지면으로부터 %d m 높이에서" % h0
        prompt = ("%s 초속 %d m로 똑바로 위로 던진 물체의 t초 후의 높이를 h m라 하면 h = %s이다. 이 물체가 최고 높이에 도달했을 때의 높이와 지면에 떨어지는 순간의 속도를 각각 구하시오. (풀이 과정을 쓰시오.)"
                  % (start, v0, pstr(h, "t")))
        model = ("t초 후의 속도는 v = [[dh/dt]] = %s (m/s).\n최고 높이에서는 v = 0이므로 t = %s. 이때의 높이는 %s (m).\n"
                 "지면에 떨어질 때 h = 0에서 −5(%s)(%s) = 0, t > 0이므로 t = %d. 이때의 속도는 %s (m/s)."
                 % (pstr(v, "t"), plain(tt), plain(hmax), lin("t", T), lin("t", -s), T, mnum(vland))).replace("(t)", "t")
        return dict(type="essay", prompt=prompt, answer="최고 높이 %s m, 속도 %s m/s" % (plain(hmax), mnum(vland)), model=model, h=48,
                    keyPoints=["v = %s" % pstr(v, "t"), "v = 0에서 t = %s, 최고 높이 %s m" % (plain(tt), plain(hmax)), "h = 0에서 t = %d" % T, "속도 %s m/s" % mnum(vland)],
                    rubric=[{"text": "속도 v = %s 구함" % pstr(v, "t"), "points": 2},
                            {"text": "v = 0에서 t = %s, 최고 높이 %s m" % (plain(tt), plain(hmax)), "points": 3},
                            {"text": "h = 0에서 지면에 떨어지는 시각 t = %d" % T, "points": 1},
                            {"text": "그때의 속도 %s m/s (부호 포함; '아래 방향으로 초속 %d m'도 인정)" % (mnum(vland), -vland), "points": 2}],
                    topic="속도와 가속도의 활용", level="중상")
    T, b = r.choice([2, 3, 4, 5, 6, 7, 8]), r.choice([1, 2, 3])
    a = 2 * b * T
    x = P(0, a, -b)                                    # 브레이크를 밟은 뒤 t초 동안 움직인 거리 x = at − bt^2
    v = der(x)
    dist = ev(x, T)
    assert ev(v, T) == 0 and dist == b * T * T and all(ev(v, F(i, 20)) > 0 for i in range(0, 20 * T))      # 멈추기 전까지는 계속 앞으로 감
    prompt = ("직선 도로를 달리던 자동차가 브레이크를 밟은 후 t초 동안 움직인 거리를 x m라 하면 x = %s이다. 브레이크를 밟은 후 자동차가 멈출 때까지 걸린 시간과 그동안 움직인 거리를 각각 구하시오. (풀이 과정을 쓰시오.)"
              % pstr(x, "t"))
    model = ("t초 후의 속도는 v = [[dx/dt]] = %s (m/s).\n자동차가 멈출 때 v = 0이므로 %s = 0에서 t = %d.\n이때까지 움직인 거리는 x = %s × %d − %s × %d^2 = %d (m)."
             % (pstr(v, "t"), pstr(v, "t"), T, a, T, b, T, dist)).replace(" − 1 × ", " − ")
    return dict(type="essay", prompt=prompt, answer="%d초, %d m" % (T, dist), model=model, h=48,
                keyPoints=["v = %s" % pstr(v, "t"), "v = 0에서 t = %d" % T, "움직인 거리 %d m" % dist],
                rubric=[{"text": "속도 v = %s 구함" % pstr(v, "t"), "points": 2},
                        {"text": "멈출 때 v = 0임을 이용", "points": 2},
                        {"text": "걸린 시간 %d초" % T, "points": 2},
                        {"text": "움직인 거리 %d m" % dist, "points": 2}],
                topic="속도와 가속도의 활용", level="중상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
