"""미적분1 소단원(c1-cont · c1-tan · c1-incdec · c1-indef) 생성기 공통 도구 (2층 문제 검수팀 미적1팀, 2026-12-22).
gen_c1-diffapp.py 의 검증된 도구(정답 자리 고르게 mc, 다항식 Fraction 계산, 그래프, 조사)를 그대로 옮기고, sympy 검산 도구를 더했다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import sympy as sp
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

def fac2(u, w):
    """(x − u)^2(x − w) 표기 (근이 0이면 x, x^2 으로)"""
    if u == 0:
        return "x^2(%s)" % lin("x", w)
    if w == 0:
        return "x(%s)^2" % lin("x", u)
    return "(%s)^2(%s)" % (lin("x", u), lin("x", w))



# ---------------------------------------------------------------- 미적1팀 추가 도구
SX = sp.Symbol("x")


def sx(c):
    """계수 목록 → sympy 식 (독립 검산용)"""
    return sum(sp.Rational(F(a).numerator, F(a).denominator) * SX ** i for i, a in enumerate(c))


def fr(v):
    """sympy 유리수 → Fraction"""
    v = sp.nsimplify(v)
    assert v.is_Rational, v
    return F(int(v.p), int(v.q))


def integ(c, k=0):
    """부정적분(적분상수 k)"""
    return [F(k)] + [F(a) / (i + 1) for i, a in enumerate(c)]


def nn(x):
    """문장 속의 수: 음수는 − 기호"""
    return fs(x).replace("-", "−")


def pa(c, v="x"):
    """정답표용 다항식 표기(ASCII 빼기)"""
    return pstr(c, v).replace("−", "-")


def acc(x):
    """수 정답의 허용 표기"""
    x = F(x)
    out = [plain(x), fs(x), nn(x), plain(x).replace("-", "−")]
    return list(dict.fromkeys(out))[1:]


def pacc(c, tail=""):
    """다항식 정답의 허용 표기 (tail: ' + C' 등)"""
    a = pa(c) + tail
    return a, list(dict.fromkeys([a.replace(" ", ""), pstr(c) + tail, (pstr(c) + tail).replace(" ", "")]))


def line_s(m, n):
    return pstr(P(n, m))


def line_acc(m, n):
    s, s2 = pa(P(n, m)), pstr(P(n, m))
    return "y = " + s, list(dict.fromkeys(["y=" + s.replace(" ", ""), s, s.replace(" ", ""), "y = " + s2, s2]))


_SEEN = {"r": None, "labels": set()}


def fresh(g):
    """g(r) 이 이 회차(같은 r)에서 이미 나온 label 을 내면 다시 뽑는다"""
    def w(r):
        if _SEEN["r"] is not r:
            _SEEN["r"], _SEEN["labels"] = r, set()
        for _ in range(500):
            it = g(r)
            if it["label"] not in _SEEN["labels"]:
                _SEEN["labels"].add(it["label"])
                return it
        raise AssertionError("서로 다른 문제를 못 만듦: " + g.__name__)
    w.__name__ = g.__name__
    return w


def str_opts(r, ans, others):
    """문자열 보기 5개(주어진 순서 유지), 정답 자리 고르게: others 는 순서가 있는 전체 후보(정답 포함)"""
    i = others.index(ans)
    lows, highs = others[:i], others[i + 1:]
    t = _slot(r)
    t = max(min(t, len(lows)), 4 - len(highs))
    opts = lows[len(lows) - t:] + [ans] + highs[:4 - t]
    assert len(opts) == 5 and len(set(opts)) == 5
    return opts, str(opts.index(ans) + 1)


def tang(f, t):
    """곡선 y = f(x) 위의 x = t 인 점에서의 접선 y = mx + n → (m, n). f − (mx + n) 이 (x − t)^2 으로 나누어떨어지는지 검산"""
    t = F(t)
    m = ev(der(f), t); n = ev(f, t) - m * t
    d = add(f, sc(P(n, m), -1))
    if any(d):
        q, rem = pdiv(d, mul(P(-t, 1), P(-t, 1)))
        assert not any(rem), (f, t)
    assert sp.diff(sx(f), SX).subs(SX, sp.Rational(t.numerator, t.denominator)) == sp.Rational(m.numerator, m.denominator)
    return m, n


def mvt_list():
    """평균값 정리를 만족시키는 c 가 유리수로 딱 떨어지는 삼차함수 목록: (f, a, b, [c...])"""
    out = []
    for p in range(-3, 4):
        for q in (0, 1, -1, 2, -2, 3):
            f = P(0, q, p, 1)
            for a in range(-3, 4):
                for b in range(a + 1, a + 5):
                    S = (ev(f, b) - ev(f, a)) / (b - a)
                    g = add(der(f), P(-S))
                    rts = rat_roots(g)
                    disc = g[1] ** 2 - 4 * g[2] * g[0]
                    if disc < 0 or not rts:
                        continue
                    if len(rts) == 1 and disc != 0:
                        continue                      # 다른 근이 무리수
                    inside = [c for c in rts if a < c < b]
                    if inside:
                        out.append((f, a, b, inside))
    return out


def extrema(f):
    """다항함수 f 의 극값 목록 [(x, '극대'|'극소', 값)] — f' 의 근이 모두 유리수일 때만. 부호 변화로 판정하고 sympy 로 실근 개수를 확인"""
    d = der(f)
    rts = sorted(set(rat_roots(d)))
    assert len(set(sp.real_roots(sx(d)))) == len(rts), ("f' 에 무리수 근", f)
    out = []
    for i, x in enumerate(rts):
        lo = (rts[i - 1] + x) / 2 if i > 0 else x - 1
        hi = (x + rts[i + 1]) / 2 if i + 1 < len(rts) else x + 1
        a, b = ev(d, lo), ev(d, hi)
        if a > 0 > b:
            out.append((x, "극대", ev(f, x)))
        elif a < 0 < b:
            out.append((x, "극소", ev(f, x)))
    # 독립 검산: 극대이면 가까운 양옆 값이 더 작다
    for x, kind, v in out:
        e = F(1, 1000)
        assert (ev(f, x - e) < v and ev(f, x + e) < v) if kind == "극대" else (ev(f, x - e) > v and ev(f, x + e) > v)
    return out


def cub_pq(r, lo=-3, hi=4, cr=4):
    """f'(x) 의 두 근 p < q 가 정수인 삼차함수 (f, p, q, s): s > 0 이면 x = p 극대, x = q 극소"""
    while True:
        p, q = sorted(r.sample(range(lo, hi + 1), 2))
        s = r.choice([1, 1, -1])
        c = r.randint(-cr, cr)
        if (p + q) % 2 == 0 and r.random() < 0.6:
            f = sc(P(0, 3 * p * q, F(-3 * (p + q), 2), 1), s)       # s{x^3 − 3(p+q)/2 x^2 + 3pqx}
        else:
            f = cub(p, q, s, 0)                                      # s{2x^3 − 3(p+q)x^2 + 6pqx}
        f = add(f, P(c))
        if max(abs(x) for x in f) <= 40:
            ex = extrema(f)
            assert [(x, k) for x, k, v in ex] == ([(p, "극대"), (q, "극소")] if s > 0 else [(p, "극소"), (q, "극대")])
            return f, p, q, s


def rng(a, b):
    """a ≤ x ≤ b 정답 표기와 허용 표기"""
    s = "%s ≤ x ≤ %s" % (plain(a), plain(b))
    return s, list(dict.fromkeys([s.replace(" ", ""), "[%s, %s]" % (plain(a), plain(b)), "[%s,%s]" % (plain(a), plain(b)), "%s ≤ x ≤ %s" % (nn(a), nn(b)), "[%s, %s]" % (nn(a), nn(b)),
                                  "%s<=x<=%s" % (plain(a), plain(b))]))


def facs(lead, roots, v="x"):
    """lead·(x − r1)(x − r2)… 표기: 계수 1 은 생략, 근 0 은 x 로, 같은 근은 제곱으로"""
    lead = F(lead)
    out = "" if lead == 1 else "−" if lead == -1 else nn(lead)
    rs = sorted(roots)
    zero = rs.count(0)
    if zero:
        out += v if zero == 1 else "%s^%d" % (v, zero)
    done = set()
    for x in rs:
        if x == 0 or x in done:
            continue
        done.add(x)
        k = rs.count(x)
        out += "(%s)" % lin(v, x) + ("" if k == 1 else "^%d" % k)
    return out


def eqc(base, rhs, cval, sym="C"):
    """'base + C = rhs, C = cval' — base 가 0 이면 'C = cval' 만"""
    if F(base) == 0:
        assert F(rhs) == F(cval)
        return "%s = %s" % (sym, nn(cval))
    return "%s = %s, %s = %s" % (lc((base, ""), (1, sym)), nn(rhs), sym, nn(cval))
