#!/usr/bin/env python3
"""기하미적2-03 공간도형과 공간좌표 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 18).
직선·평면의 위치 관계, 삼수선의 정리, 정사영, 공간좌표(거리·내분점·무게중심 — 외분점은 2022 개정에서 빠짐), 구의 방정식.
정답은 Fraction/정확한 무리수(S)로 계산하고, 좌표·외적·전수 조사로 다시 확인해 assert 한다. (공간벡터는 교육과정 밖이라 풀이에 쓰지 않는다.)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


# ---------------------------------------------------------------- 정답 번호 고르게 (검수 I팀, 12/15)
# 한 회차의 선택형 12문항에 정답 자리 ①~⑤를 2~3번씩 나눠 준다(문항 내용의 난수 순서는 건드리지 않는다).
# 오답은 주어진 후보(학생 실수 유형)를 먼저 쓰고, 정답보다 작은/큰 쪽이 모자랄 때만 '정답 ± 같은 간격' 값으로 채운다.
import random as _rnd
_mc_common = mc
_CNT = [0, 0, 0, 0, 0]          # 지금까지 정답이 놓인 번호별 횟수


def _slot(r):
    if not getattr(r, "_slots", None):
        rr = _rnd.Random(repr(r.getstate()[1][:6]))
        L = [0, 1, 2, 3, 4] * 3
        rr.shuffle(L)
        r._slots = L
    # 보기 후보가 모자라 원하는 자리에 못 놓은 문항이 있으면(예: ㄱㄴㄷ 조합, 실수 유형 오답만 쓰는 문항) 한쪽 번호가 모자라게 된다.
    # 그래서 이 회차에 남은 자리 가운데 지금까지(1회차부터 차례로 만든 누적) 가장 적게 나온 번호를 먼저 쓴다. run() 이 늘 1→20회 순서로 만들므로 결과는 매번 같다.
    t = min(r._slots, key=lambda x: (_CNT[x], x))
    r._slots.remove(t)
    return t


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
    out = _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=fmt, lo=lo, hi=hi)
    _CNT[int(out[1]) - 1] += 1
    return out


def bogi_opts(r, key, sets=("ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ")):
    """<보기> ㄱㄴㄷ 선택지 5개: 정답 조합이 놓일 자리를 고르게"""
    sets = list(sets)
    ki = sets.index(key)
    lows, highs = sets[:ki], sets[ki + 1:]
    t = _slot(r)
    t = max(min(t, len(lows)), 4 - len(highs))
    opts = sorted([key] + r.sample(lows, t) + r.sample(highs, 4 - t), key=sets.index)
    _CNT[opts.index(key)] += 1
    return opts, str(opts.index(key) + 1)
# ----------------------------------------------------------------

META = dict(unit="g-space", tag="기하미적2-03", title="공간도형과 공간좌표", grade="기하·미적분2")

# ---------------------------------------------------------------- 공통 보조 (기하 출제팀 18)
import math


def ov(t):
    """선분 표기: bar{AB} — 인쇄기가 윗줄을 긋는다(결합 문자 A̅B̅ 는 글꼴에 따라 줄이 어긋나서 쓰지 않는다)"""
    return "bar{%s}" % t


def sqfree(n):
    """n = k^2 m (m 제곱인수 없음) → (k, m)"""
    assert n >= 0
    if n == 0:
        return 0, 1
    k, m = 1, n
    d = 2
    while d * d <= m:
        while m % (d * d) == 0:
            m //= d * d
            k *= d
        d += 1
    return k, m


class S:
    """k√m (k 유리수, m 제곱인수 없는 자연수) — 무리수 답을 정확히 다룬다"""
    __slots__ = ("k", "m")

    def __init__(self, k, m=1):
        k = F(k)
        a, b = sqfree(m)
        self.k, self.m = k * a, b
        if self.k == 0:
            self.m = 1

    @staticmethod
    def sqrt(x):
        x = F(x)
        assert x >= 0, x
        a, b = sqfree(x.numerator * x.denominator)
        return S(F(a, x.denominator), b)

    def val(self):
        return float(self.k) * math.sqrt(self.m)

    def sq(self):
        return self.k * self.k * self.m

    def __mul__(self, o):
        o = o if isinstance(o, S) else S(o)
        return S(self.k * o.k, self.m * o.m)
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, S) else S(o)
        return S(self.k / (o.k * o.m), self.m * o.m)

    def __eq__(self, o):
        o = o if isinstance(o, S) else S(o)
        return (self.k, self.m) == (o.k, o.m)

    def __hash__(self):
        return hash((self.k, self.m))

    def __lt__(self, o):
        return self.val() < (o if isinstance(o, S) else S(o)).val()

    def rat(self):
        return self.m == 1

    def __str__(self):
        if self.m == 1:
            return fs(self.k)
        n, d = self.k.numerator, self.k.denominator
        body = ("" if abs(n) == 1 else str(abs(n))) + "√{%d}" % self.m
        sg = "-" if n < 0 else ""
        return sg + (body if d == 1 else "[[%s/%d]]" % (body, d))

    def txt(self):
        if self.m == 1:
            return plain(self.k)
        n, d = self.k.numerator, self.k.denominator
        body = ("" if abs(n) == 1 else str(abs(n))) + "√%d" % self.m
        return ("-" if n < 0 else "") + (body if d == 1 else "%s/%d" % (body, d))

    def acc(self):
        """서답·서술 정답 표기 여러 가지"""
        a = {self.txt(), str(self)}
        if self.m != 1:
            a.add(self.txt().replace("√%d" % self.m, "√(%d)" % self.m))
        return sorted(a)


def mcs(r, ans, wrong, pos=True, hi=None):
    """무리수(S) 보기 — 오답이 모자라면 정답의 유리수배로 채운다 (hi: 이 값 이상인 보기는 뺌, 예: cos 값이면 1).
    common.mc 처럼 정답 자리(①~⑤)가 한쪽에 몰리지 않게 정답보다 작은 오답·큰 오답 개수를 먼저 정한다."""
    ans = ans if isinstance(ans, S) else S(ans)
    ok = lambda w: w != ans and w not in ws and (not pos or w.val() > 0) and (hi is None or w.val() < hi)
    ws = []
    for w in wrong:
        w = w if isinstance(w, S) else S(w)
        if ok(w):
            ws.append(w)
    for f in (F(1, 2), 2, F(3, 2), F(2, 3), 3, F(1, 3), F(3, 4), F(4, 3), F(1, 4), F(2, 5), 4, F(5, 2)):
        w = ans * f
        if ok(w):
            ws.append(w)
    lows = [w for w in ws if w.val() < ans.val()]
    highs = [w for w in ws if w.val() > ans.val()]
    t = _slot(r)
    if len(highs) < 4 - t:
        t = 4 - len(highs)
    if len(lows) < t:
        t = len(lows)
    pick = lows[:t] + highs[:4 - t]
    pick += [w for w in ws if w not in pick][:4 - len(pick)]
    out = _mc_common(r, ans, pick, fmt=str)
    _CNT[int(out[1]) - 1] += 1
    return out


def mcn(r, ans, wrong, **kw):
    """수 보기 — 실수형 오답 뒤에 정답 양쪽 이웃 값을 덧붙여 common.mc 가 정답 자리를 ①~⑤에 고르게 놓을 수 있게 한다"""
    step = F(1, ans.denominator) if isinstance(ans, F) and ans.denominator > 1 else 1
    ext = list(wrong)
    if "lo" not in kw and ans > 0 and all(w >= 0 for w in wrong):       # 길이·넓이처럼 양수인 값이면 0 이하 보기는 빼기
        kw["lo"] = 0
    for k in range(1, 7):
        ext += [ans + k * step, ans - k * step]
    if isinstance(ans, int):
        ext = [int(x) if isinstance(x, F) and x.denominator == 1 else x for x in ext]
    return mc(r, ans, ext, **kw)


def term(c, v, first):
    """다항식 항 하나: (3, 'x', False) → ' + 3x'"""
    c = F(c)
    if c == 0:
        return ""
    sg = "−" if c < 0 else "+"
    a = abs(c)
    if v == "":
        body = fs(a)
    else:
        body = ("" if a == 1 else fs(a)) + v
    if first:
        return ("−" if c < 0 else "") + body
    return " %s %s" % (sg, body)


def poly(ts):
    """[(계수, '문자')...] → '3x^2 − 2y + 1' (0인 항은 뺌)"""
    out, first = "", True
    for c, v in ts:
        t = term(c, v, first)
        if t:
            out += t
            first = False
    return out or "0"


def pt(*c):
    return "(" + ", ".join(fs(x) for x in c) + ")"


def shift(v, s):
    """(x − 2)^2 꼴 — s=2 → 'x − 2', s=−3 → 'x + 3', 0 → 'x'"""
    s = F(s)
    if s == 0:
        return v
    return "%s %s %s" % (v, "−" if s > 0 else "+", fs(abs(s)))


def sqr(v, s):
    return v + "^2" if s == 0 else "(" + shift(v, s) + ")^2"


def _jong(x):
    """받침 있음? — 수(마지막 자리 0 영, 1 일, 3 삼, 6 육, 7 칠, 8 팔) 또는 영문자(L, M, N, R)"""
    if isinstance(x, str):
        return x[-1] in "LMNR"
    return str(abs(int(x)))[-1] in "013678"


def ro(x):
    return "으로" if _jong(x) and not (not isinstance(x, str) and str(abs(int(x)))[-1] in "178") and not (isinstance(x, str) and x[-1] in "LR") else "로"


def eul(x):
    return "을" if _jong(x) else "를"


def wa(x):
    return "과" if _jong(x) else "와"


def ga(x):
    return "이" if _jong(x) else "가"
# ---------------------------------------------------------------- 


def sub(u, v):
    return tuple(a - b for a, b in zip(u, v))


def dot3(u, v):
    return sum(a * b for a, b in zip(u, v))


def cross(u, v):
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def n2(u):
    return dot3(u, u)


QUAD = [(1, 2, 2, 3), (2, 3, 6, 7), (1, 4, 8, 9), (4, 4, 7, 9), (2, 6, 9, 11), (6, 6, 7, 11), (3, 4, 12, 13), (2, 10, 11, 15), (2, 4, 4, 6), (2, 5, 14, 15), (1, 12, 12, 17), (8, 9, 12, 17)]


def quad_vec(r):
    a, b, c, d = r.choice(QUAD)
    v = [a, b, c]
    r.shuffle(v)
    return tuple(x * r.choice([1, -1]) for x in v), d


def sph(c, R2):
    return "%s + %s + %s = %s" % (sqr("x", c[0]), sqr("y", c[1]), sqr("z", c[2]), fs(R2))


# ------------------------------------------------------------------ 그림: 직육면체 ABCD-EFGH (윗면 ABCD, A 아래가 E)
def box_svg(p, q, rr, extra=None):
    # 겨냥도는 모양만 보여 주면 된다: 아주 납작하거나 길쭉한 치수는 그대로 그리면 꼭짓점 글자가 겹치므로 가장 긴 모서리의 45 % 아래로는 줄이지 않는다
    _m = max(p, q, rr)
    p, q, rr = (max(x, 0.45 * _m) for x in (p, q, rr))
    k = min(110 / (p + 0.5 * q), 85 / (rr + 0.4 * q))
    cx, cy = 0.5 * 0.82, 0.5 * 0.57

    def P(x, y, z):
        return (20 + k * (x + cx * y), 18 + k * (rr + cy * q) - k * (z + cy * y))
    V = {"E": (0, 0, 0), "F": (p, 0, 0), "G": (p, q, 0), "H": (0, q, 0), "A": (0, 0, rr), "B": (p, 0, rr), "C": (p, q, rr), "D": (0, q, rr)}
    S2 = {c: P(*v) for c, v in V.items()}
    edges = ["AB", "BC", "CD", "DA", "EF", "FG", "AE", "BF", "CG"]
    hidden = ["GH", "HE", "DH"]
    out = ""
    for e in edges:
        (x1, y1), (x2, y2) = S2[e[0]], S2[e[1]]
        out += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (x1, y1, x2, y2)
    for e in hidden:
        (x1, y1), (x2, y2) = S2[e[0]], S2[e[1]]
        out += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-dasharray="3,2"/>' % (x1, y1, x2, y2)
    for e in (extra or []):
        (x1, y1), (x2, y2) = S2[e[0]] if isinstance(e[0], str) else P(*e[0]), S2[e[1]] if isinstance(e[1], str) else P(*e[1])
        out += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-width="0.8"/>' % (x1, y1, x2, y2)
    off = {"A": (-11, -2), "B": (4, 13), "C": (3, -3), "D": (-11, -3), "E": (-11, 11), "F": (3, 11), "G": (4, 6), "H": (-13, -2)}
    lab = "".join('<text x="%.1f" y="%.1f" font-size="11">%s</text>' % (S2[c][0] + off[c][0], S2[c][1] + off[c][1], c) for c in "ABCDEFGH")
    W = 20 + k * (p + cx * q) + 22
    Hh = 18 + k * (rr + cy * q) + 16
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><g stroke="#000" stroke-width="1" fill="none">%s</g>%s</svg>'
            % (W, Hh, W, Hh, out, lab))


# ------------------------------------------------------------------ 선택형
def q1(r):
    A = tuple(r.randint(-4, 4) for _ in range(3))
    v, d = quad_vec(r)
    B = tuple(a + b for a, b in zip(A, v))
    assert n2(sub(B, A)) == d * d
    ch, k = mcn(r, d, [sum(abs(x) for x in v), d * d, d + 1, d - 1, isqrt(n2(sub(B, A)) + 9)], lo=0)
    return dict(type="mc", prompt="좌표공간의 두 점 A%s, B%s 사이의 거리는?" % (pt(*A), pt(*B)), choices=ch, answer=k,
                why="√(%s^2 + %s^2 + %s^2) = √%d = %d." % tuple([fs(x) if x >= 0 else "(%s)" % fs(x) for x in v] + [d * d, d]),
                topic="두 점 사이의 거리", level="하")


def q2(r):
    """(12/20 현행) 외분점은 2022 개정에서 빠졌다 → 내분점 또는 삼각형의 무게중심"""
    if r.random() < 0.55:
        while True:
            m, n = r.randint(1, 4), r.randint(1, 4)
            if gcd(m, n) == 1 and m != n:
                break
        A = tuple(r.randint(-5, 5) for _ in range(3))
        u = tuple(r.randint(-2, 2) for _ in range(3))
        if u == (0, 0, 0):
            u = (1, -1, 2)
        B = tuple(a + (m + n) * x for a, x in zip(A, u))
        P = tuple(F(m * b + n * a, m + n) for a, b in zip(A, B))
        assert P == tuple(a + m * x for a, x in zip(A, u))
        ans = sum(P)
        Pw = tuple(F(n * b + m * a, m + n) for a, b in zip(A, B))           # m, n 바꿔 씀
        Mid = sum(F(a + b, 2) for a, b in zip(A, B))                          # 중점
        Pd = sum(F(m * b + n * a, m * n) for a, b in zip(A, B))               # (m+n) 대신 mn 으로 나눔
        ch, k = mcn(r, ans, [sum(Pw), Mid, Pd, ans + 1, ans - 1, sum(A) + sum(B)])
        prompt = "좌표공간의 두 점 A%s, B%s에 대하여 선분 AB를 %d : %d%s 내분하는 점의 좌표를 (a, b, c)라 할 때, a + b + c의 값은?" % (pt(*A), pt(*B), m, n, ro(n))
        return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                    why="내분점의 x좌표 (m·x₂ + n·x₁)/(m + n), y, z좌표도 같은 방법: %s. a + b + c = %s." % (pt(*P).replace("[[", "").replace("]]", ""), plain(ans)),
                    topic="선분의 내분점", level="하")
    while True:
        A, B, C = (tuple(r.randint(-6, 6) for _ in range(3)) for _ in range(3))
        G = tuple(F(a + b + c, 3) for a, b, c in zip(A, B, C))
        if len({A, B, C}) == 3 and all(g.denominator == 1 for g in G) and cross(sub(B, A), sub(C, A)) != (0, 0, 0):
            break
    ans = int(sum(G))
    tot = sum(A) + sum(B) + sum(C)
    assert 3 * ans == tot
    wrong = [tot, F(tot, 2), sum(F(a + b, 2) for a, b in zip(A, B)), ans + 1, ans - 1, ans + 2]
    ch, k = mcn(r, ans, wrong)
    prompt = "좌표공간의 세 점 A%s, B%s, C%s에 대하여 삼각형 ABC의 무게중심의 좌표를 (a, b, c)라 할 때, a + b + c의 값은?" % (pt(*A), pt(*B), pt(*C))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="무게중심의 좌표는 세 꼭짓점 좌표의 평균: G%s. a + b + c = %d." % (pt(*G), ans), topic="삼각형의 무게중심", level="하")


REFL = {"xy평면": (1, 1, -1), "yz평면": (-1, 1, 1), "zx평면": (1, -1, 1), "x축": (1, -1, -1), "y축": (-1, 1, -1), "z축": (-1, -1, 1), "원점": (-1, -1, -1)}


def q3(r):
    P = tuple(r.choice([x for x in range(-5, 6) if x]) for _ in range(3))
    o1, o2 = r.sample(list(REFL), 2)
    Q = tuple(a * s for a, s in zip(P, REFL[o1]))
    R = tuple(a * s for a, s in zip(P, REFL[o2]))
    ans = S.sqrt(n2(sub(Q, R)))
    wrong = []
    for x, y in itertools.combinations(REFL, 2):
        if {x, y} != {o1, o2}:
            Q2 = tuple(a * s for a, s in zip(P, REFL[x])); R2 = tuple(a * s for a, s in zip(P, REFL[y]))
            wrong.append(S.sqrt(n2(sub(Q2, R2))))
    wrong = sorted(set(w for w in wrong if w != ans), key=lambda w: abs(w.val() - ans.val()))
    ch, k = mcs(r, ans, wrong[:4] + [S.sqrt(n2(P))])
    prompt = "좌표공간의 점 P%s%s %s에 대하여 대칭이동한 점을 Q, %s에 대하여 대칭이동한 점을 R이라 할 때, 선분 QR의 길이는?" % (pt(*P), eul(P[2]), o1, o2)
    return dict(type="mc", prompt=prompt, choices=ch, answer=k, why="Q%s, R%s이므로 QR = %s." % (pt(*Q), pt(*R), ans.txt()), topic="대칭이동한 점과 거리", level="하")


def q4(r):
    c = tuple(r.randint(-4, 4) for _ in range(3))
    s = r.randint(1, 6)
    D = n2(c) - s * s
    eq = poly([(1, "x^2"), (1, "y^2"), (1, "z^2"), (-2 * c[0], "x"), (-2 * c[1], "y"), (-2 * c[2], "z"), (D, "")]) + " = 0"
    ans = sum(c) + s
    # 검산: 중심에서 s만큼 떨어진 점은 방정식을 만족
    for e in ((s, 0, 0), (0, -s, 0), (0, 0, s)):
        x, y, z = (c[i] + e[i] for i in range(3))
        assert x * x + y * y + z * z - 2 * c[0] * x - 2 * c[1] * y - 2 * c[2] * z + D == 0
    ch, k = mcn(r, ans, [-sum(c) + s, sum(c) + s * s, sum(c) - s, 2 * sum(c) + s, ans + 1])
    prompt = "구 %s의 중심의 좌표를 (a, b, c), 반지름의 길이를 r라 할 때, a + b + c + r의 값은?" % eq
    return dict(type="mc", prompt=prompt, choices=ch, answer=k, why="%s 꼴로 바꾸면 중심 %s, 반지름 %d. 답 %d." % (sph(c, s * s), pt(*c), s, ans), topic="구의 방정식", level="중")


def piform(v):
    v = F(v)
    return "π" if v == 1 else fs(v) + "π"


def q5(r):
    while True:
        c = tuple(r.randint(-5, 5) for _ in range(3))
        R = r.randint(2, 7)
        pl = r.choice(["xy평면", "yz평면", "zx평면"])
        h = abs(c[{"xy평면": 2, "yz평면": 0, "zx평면": 1}[pl]])
        if 0 < h < R:
            break
    ans = R * R - h * h
    ch, k = mcn(r, ans, [R * R, h * h, R * R + h * h, (R - h) ** 2, ans + 1], fmt=piform, lo=0)
    prompt = "구 %s%s %s과 만나서 생기는 원의 넓이는?" % (sph(c, R * R), ga(R * R), pl)
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="중심에서 %s까지의 거리 %d, 원의 반지름의 제곱 %d − %d = %d. 넓이 %dπ." % (pl, h, R * R, h * h, ans, ans), topic="구와 좌표평면", level="중")


COSD = {30: S(F(1, 2), 3), 45: S(F(1, 2), 2), 60: S(F(1, 2))}


def q6(r):
    th = r.choice([30, 45, 60])
    shape = r.choice(["정삼각형", "정사각형", "직사각형"])
    s = r.choice([2, 4, 6, 8])
    if shape == "정삼각형":
        A0 = S(F(s * s, 4), 3); desc = "한 변의 길이가 %d인 정삼각형" % s
    elif shape == "정사각형":
        A0 = S(s * s); desc = "한 변의 길이가 %d인 정사각형" % s
    else:
        t = r.choice([x for x in (3, 5, 7) if x != s]); A0 = S(s * t); desc = "가로, 세로의 길이가 각각 %d, %d인 직사각형" % (s, t)
    ans = A0 * COSD[th]
    sin = {30: S(F(1, 2)), 45: S(F(1, 2), 2), 60: S(F(1, 2), 3)}[th]
    ch, k = mcs(r, ans, [A0, A0 * sin, A0 * F(1, 2) if th != 60 else A0 * F(1, 4), ans * 2, A0 * COSD[th] * COSD[th]])
    prompt = "이루는 각의 크기가 %d°인 두 평면 α, β가 있다. 평면 α 위의 %s의 평면 β 위로의 정사영의 넓이는?" % (th, desc)
    return dict(type="mc", prompt=prompt, choices=ch, answer=k, why="정사영의 넓이 = (원래 넓이) × cos %d° = %s × %s = %s." % (th, A0.txt(), COSD[th].txt(), ans.txt()),
                topic="정사영의 넓이", level="중")


B_T = ["l ⊥ α이고 m ⊥ α이면 l ∥ m이다.", "l ⊥ α이고 l ⊥ β이면 α ∥ β이다.", "α ∥ β이고 l ⊥ α이면 l ⊥ β이다.",
       "l ∥ m이고 l ⊥ α이면 m ⊥ α이다.", "l ⊥ α이고 직선 m이 평면 α 위에 있으면 l ⊥ m이다."]
B_F = ["l ∥ α이고 m ∥ α이면 l ∥ m이다.", "l ⊥ m이고 m ⊥ α이면 l ∥ α이다.", "l ∥ α이고 l ∥ β이면 α ∥ β이다.",
       "α ⊥ β이고 직선 l이 평면 α 위에 있으면 l ⊥ β이다.", "두 직선 l, m이 만나지 않으면 l ∥ m이다."]
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q7(r):
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    tp, fp = r.sample(B_T, 3), r.sample(B_F, 3)
    lines = [(tp if t else fp)[i] for i, t in enumerate(truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, opt_no = bogi_opts(r, key)
    return dict(type="mc", prompt="공간에서 서로 다른 두 직선 l, m과 서로 다른 두 평면 α, β에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=opt_no,
                why="거짓인 문장은 직육면체의 모서리·면으로 반례를 찾는다(예: 밑면에 평행한 두 직선은 꼬인 위치일 수 있다).", topic="직선과 평면의 위치 관계", level="중")


def solids():
    cube = dict(name="정육면체 ABCDEFGH", V={"E": (0, 0, 0), "F": (1, 0, 0), "G": (1, 1, 0), "H": (0, 1, 0), "A": (0, 0, 1), "B": (1, 0, 1), "C": (1, 1, 1), "D": (0, 1, 1)},
                E=["AB", "BC", "CD", "DA", "EF", "FG", "GH", "HE", "AE", "BF", "CG", "DH"], fig=True, note="")
    tri = dict(name="삼각기둥 ABC-DEF", V={"A": (0, 0, 2), "B": (2, 0, 2), "C": (1, 2, 2), "D": (0, 0, 0), "E": (2, 0, 0), "F": (1, 2, 0)},
               E=["AB", "BC", "CA", "DE", "EF", "FD", "AD", "BE", "CF"], fig=False, note="(단, AD, BE, CF는 옆모서리이다.)")
    pyr = dict(name="정사각뿔 O-ABCD", V={"O": (1, 1, 2), "A": (0, 0, 0), "B": (2, 0, 0), "C": (2, 2, 0), "D": (0, 2, 0)},
               E=["OA", "OB", "OC", "OD", "AB", "BC", "CD", "DA"], fig=False, note="(단, 밑면은 정사각형 ABCD이다.)")
    hx = {}
    for i, ch in enumerate("ABCDEF"):
        x, y = HEX6[i]
        hx[ch] = (x, y, 1)
        hx["GHIJKL"[i]] = (x, y, 0)
    hexp = dict(name="정육각기둥 ABCDEF-GHIJKL", V=hx,
                E=["AB", "BC", "CD", "DE", "EF", "FA", "GH", "HI", "IJ", "JK", "KL", "LG", "AG", "BH", "CI", "DJ", "EK", "FL"], fig=False,
                note="(단, 두 밑면은 정육각형 ABCDEF, GHIJKL이고 AG, BH, CI, DJ, EK, FL은 옆모서리이다.)")
    return [cube, tri, pyr, hexp]


HEX6 = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]     # 정육각형의 아핀 상 (평행·만남·꼬인 위치는 그대로 유지)


def rel(P1, d1, P2, d2):
    c = cross(d1, d2)
    if c == (0, 0, 0):
        return "same" if cross(sub(P2, P1), d1) == (0, 0, 0) else "par"
    return "meet" if dot3(sub(P2, P1), c) == 0 else "skew"


def q8(r):
    while True:
        sd = r.choice(solids())
        X, Y = r.sample(list(sd["V"]), 2)
        V = sd["V"]
        d1 = sub(V[Y], V[X])
        cnt = {"par": 0, "meet": 0, "skew": 0, "same": 0}
        for e in sd["E"]:
            cnt[rel(V[X], d1, V[e[0]], sub(V[e[1]], V[e[0]]))] += 1
        ask = r.choice(["skew", "par"])
        if cnt[ask] >= 1 and cnt["same"] <= 1:
            break
    ans = cnt[ask]
    word = {"skew": "꼬인 위치에 있는", "par": "평행한"}[ask]
    other = cnt["par"] if ask == "skew" else cnt["skew"]
    ch, k = mcn(r, ans, [other, cnt["meet"], ans + 1, ans - 1, ans + 2], lo=-1)
    if sd["name"].startswith("정육면체"):
        nm = "그림과 같은 정육면체 ABCD-EFGH"
    else:
        nm = sd["name"]
    prompt = "%s의 모서리 중에서 직선 %s%s %s 모서리의 개수는? %s" % (nm, X + Y, wa(Y), word, sd["note"])
    out = dict(type="mc", prompt=prompt.strip(), choices=ch, answer=k,
               why="모서리 %d개를 직선 %s와 비교: 평행 %d개, 만남 %d개, 꼬인 위치 %d개%s." % (len(sd["E"]), X + Y, cnt["par"], cnt["meet"], cnt["skew"], ", 직선 위 %d개" % cnt["same"] if cnt["same"] else ""),
               topic="두 직선의 위치 관계", level="중")
    if sd["fig"]:
        out["figure"] = box_svg(2, 2, 2)
    return out


CHAIN = []
for _a in range(1, 30):
    for _b in range(_a, 30):
        _e2 = _a * _a + _b * _b
        _e = isqrt(_e2)
        if _e * _e != _e2:
            continue
        for _c in range(1, 30):
            _f2 = _e2 + _c * _c
            if isqrt(_f2) ** 2 == _f2 and isqrt(_f2) <= 40:
                CHAIN.append((_a, _b, _e, _c, isqrt(_f2)))


def q9(r):
    a, b, e, c, f = r.choice(CHAIN)
    if r.random() < 0.5:
        a, b = b, a
    # 좌표로 검산: α: z = 0, l: y = b(x축과 평행), H = 원점, P(0, 0, a), Q(0, b, 0), R(c, b, 0)
    P, H, Q, R = (0, 0, a), (0, 0, 0), (0, b, 0), (c, b, 0)
    assert dot3(sub(P, Q), (1, 0, 0)) == 0 and n2(sub(P, R)) == f * f
    ch, k = mcn(r, f, [e, isqrt(a * a + c * c) if isqrt(a * a + c * c) ** 2 == a * a + c * c else a + c, a + b + c, f + 1, f - 1, c + e], lo=0)
    prompt = ("평면 α 위에 있지 않은 점 P에서 평면 α에 내린 수선의 발을 H, 점 H에서 평면 α 위의 직선 l에 내린 수선의 발을 Q라 하자. 직선 l 위의 점 R에 대하여 "
              "%s = %d, %s = %d, %s = %d일 때, 선분 PR의 길이는? (단, 점 R은 점 Q와 다르다.)" % (ov("PH"), a, ov("HQ"), b, ov("QR"), c))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="삼수선의 정리에서 PQ ⊥ l. PQ = √(%d + %d) = %d, PR = √(%d + %d) = %d." % (a * a, b * b, e, e * e, c * c, f),
                topic="삼수선의 정리", level="중")


def q10(r):
    a, b, c, d = r.choice(QUAD)
    p, q, h = r.sample([a, b, c], 3)
    face = r.choice(["EFGH", "ABFE", "AEHD"])
    A, G = (0, 0, h), (p, q, 0)
    dvec = sub(G, A)
    nrm = {"EFGH": (0, 0, 1), "ABFE": (0, 1, 0), "AEHD": (1, 0, 0)}[face]
    sin2 = F(dot3(dvec, nrm) ** 2, n2(dvec))
    ans = S.sqrt(1 - sin2)
    proj = {"EFGH": ("EG", p * p + q * q), "ABFE": ("AF", p * p + h * h), "AEHD": ("AH", q * q + h * h)}[face]
    assert ans == S.sqrt(proj[1]) / d
    sinv = S.sqrt(sin2)
    ch, k = mcs(r, ans, [sinv, S.sqrt(proj[1]) / S(d * d), S(d) / S.sqrt(proj[1]), S.sqrt(F(proj[1] + 1, d * d)) if proj[1] + 1 < d * d else S(F(1, 2)), S.sqrt(F(proj[1] - 1, d * d))], hi=1)
    prompt = ("그림과 같이 %s = %d, %s = %d, %s = %d인 직육면체 ABCD-EFGH에서 선분 AG와 평면 %s가 이루는 각의 크기를 θ라 할 때, cos θ의 값은?"
              % (ov("AB"), p, ov("AD"), q, ov("AE"), h, face))
    return dict(type="mc", prompt=prompt, figure=box_svg(p, q, h, extra=[("A", "G")]), choices=ch, answer=k,
                why="선분 AG의 평면 %s 위로의 정사영은 선분 %s. AG = %d, %s = √%d이므로 cos θ = %s." % (face, proj[0], d, proj[0], proj[1], ans.txt()),
                topic="직선과 평면이 이루는 각 (정사영)", level="상")


TRI3 = [(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (6, 8, 10), (8, 6, 10), (8, 15, 17), (15, 8, 17), (9, 12, 15), (12, 9, 15)]
VEC_OF = {}
for _x in range(-17, 18):
    for _y in range(-17, 18):
        for _z in range(-17, 18):
            _n = _x * _x + _y * _y + _z * _z
            if _n in (25, 100, 169, 225, 289):
                VEC_OF.setdefault(isqrt(_n), []).append((_x, _y, _z))


def q11(r):
    R, t, d = r.choice(TRI3)
    C = tuple(r.randint(-3, 3) for _ in range(3))
    v = r.choice(VEC_OF[d])
    P = tuple(a + b for a, b in zip(C, v))
    assert n2(sub(P, C)) == d * d
    rho = F(R * t, d)
    assert rho * rho == R * R - F(R * R, d) ** 2          # 접점들은 중심에서 R^2/d 떨어진 평면 위의 원
    ch, k = mcn(r, rho, [F(t), F(R * R, d), F(t * t, d), F(d - R), rho * 2, F(R * t, d + R)], lo=0)
    prompt = "구 %s 밖의 점 P%s에서 이 구에 그은 접선의 접점들이 나타내는 원의 반지름의 길이는?" % (sph(C, R * R), pt(*P))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="중심 C%s, CP = %d, 반지름 %d, 접선의 길이 √(%d − %d) = %d. 원의 반지름 = (%d × %d) ÷ %d = %s." % (pt(*C), d, R, d * d, R * R, t, R, t, d, plain(rho)),
                topic="구의 접선 (모의고사 변형)", level="상")


def q12(r):
    a, b, c = (r.randint(1, 6) for _ in range(3))
    A, B, C = (a, 0, 0), (0, b, 0), (0, 0, c)
    cr = cross(sub(B, A), sub(C, A))
    N = a * a * b * b + b * b * c * c + c * c * a * a
    assert n2(cr) == N
    area = S.sqrt(N) * F(1, 2)
    ask = r.choice(["area", "cos"])
    if ask == "area":
        ans = area
        wrong = [S.sqrt(N), S(F(a * b + b * c + c * a, 2)), S.sqrt(a * a + b * b + c * c) * F(1, 2), S(F(a * b * c, 2)), S.sqrt(N + 1) * F(1, 2) if isqrt(N + 1) ** 2 != N + 1 else S(3)]
        txt = "삼각형 ABC의 넓이는?"
        why = "삼각형 ABC의 xy평면, yz평면, zx평면 위로의 정사영의 넓이는 %s, %s, %s이고 S^2 = S₁^2 + S₂^2 + S₃^2에서 S = %s." % (plain(F(a * b, 2)), plain(F(b * c, 2)), plain(F(c * a, 2)), area.txt())
    else:
        ans = S(a * b) / S.sqrt(N)
        assert abs(ans.val() - abs(cr[2]) / math.sqrt(N)) < 1e-12
        wrong = [S(c * a) / S.sqrt(N), S(b * c) / S.sqrt(N), S(a * b) / S.sqrt(a * a + b * b + c * c), S(c) / S.sqrt(a * a + b * b + c * c), ans * F(1, 2)]
        txt = "평면 ABC와 xy평면이 이루는 각의 크기를 θ라 할 때, cos θ의 값은?"
        wrong = [w for w in wrong if w.val() < 1]
        why = "삼각형 OAB(넓이 %s)는 삼각형 ABC(넓이 %s)의 xy평면 위로의 정사영이므로 cos θ = %s." % (plain(F(a * b, 2)), area.txt(), ans.txt())
    ch, k = mcs(r, ans, wrong, hi=1 if ask == "cos" else None)
    prompt = "좌표공간의 세 점 A%s, B%s, C%s에 대하여 %s" % (pt(*A), pt(*B), pt(*C), txt)
    return dict(type="mc", prompt=prompt, choices=ch, answer=k, why=why, topic="정사영의 넓이와 공간좌표", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    v, d = quad_vec(r)
    a, b, c = v
    ctr = (F(a, 2), F(b, 2), F(c, 2))
    rad = F(d, 2)
    for P in ((0, 0, 0), (a, 0, 0), (0, b, 0), (0, 0, c)):
        assert sum((P[i] - ctr[i]) ** 2 for i in range(3)) == rad * rad
    return dict(type="short", prompt="좌표공간의 네 점 O(0, 0, 0), A(%d, 0, 0), B(0, %d, 0), C(0, 0, %d)%s 지나는 구의 반지름의 길이를 구하시오." % (a, b, c, eul(c)),
                answer=plain(rad), accept=sorted({plain(rad), fs(rad), "%g" % float(rad)}),
                why="x^2 + y^2 + z^2 + Ax + By + Cz = 0에 대입하면 중심 %s, 반지름 √(%s) = %s." % (pt(*ctr).replace("[[", "").replace("]]", ""), plain(rad * rad), plain(rad)),
                topic="네 점을 지나는 구의 방정식", level="중")


def par(x):
    """곱셈·나눗셈 속 음수는 괄호: −3 → (−3)"""
    return "(−%d)" % -x if x < 0 else str(x)


def s14(r):
    """(12/20 현행) 외분점 제거 → 내분점이 좌표평면 위에 있을 조건 / 무게중심이 좌표축 위에 있을 조건"""
    if r.random() < 0.5:
        while True:
            m, n = r.randint(1, 3), r.randint(1, 3)
            p, q = r.randint(1, 4), r.randint(1, 4)
            if gcd(m, n) == 1 and gcd(p, q) == 1 and (m, n) != (p, q) and m != n and p != q:
                break
        z2 = n * r.choice([x for x in range(-3, 4) if x])
        x1 = p * r.choice([x for x in range(-3, 4) if x])
        y1, y2 = r.randint(-4, 4), r.randint(-4, 4)
        a, b = F(-m * z2, n), F(-q * x1, p)
        assert a.denominator == 1 and b.denominator == 1
        a, b = int(a), int(b)
        A, B = (x1, y1, a), (b, y2, z2)
        P1 = tuple(F(m * B[i] + n * A[i], m + n) for i in range(3))
        P2 = tuple(F(p * B[i] + q * A[i], p + q) for i in range(3))
        assert P1[2] == 0 and P2[0] == 0
        L = S.sqrt(n2(sub(B, A)))
        prompt = ("좌표공간의 두 점 A(%d, %d, a), B(b, %d, %d)에 대하여 선분 AB를 %d : %d%s 내분하는 점이 xy평면 위에 있고, 선분 AB를 %d : %d%s 내분하는 점이 yz평면 위에 있다. "
                  "선분 AB의 길이를 구하시오. (풀이 과정을 쓰시오.)" % (x1, y1, y2, z2, m, n, ro(n), p, q, ro(q)))
        model = ("xy평면 위의 점은 z좌표가 0이므로 (%d × %s + %d × a) ÷ %d = 0에서 a = %d. yz평면 위의 점은 x좌표가 0이므로 (%d × b + %d × %s) ÷ %d = 0에서 b = %d. A%s, B%s이므로 AB = %s."
                 % (m, par(z2), n, m + n, a, p, q, par(x1), p + q, b, pt(*A), pt(*B), ("√%d" % n2(sub(B, A))) if ("√%d" % n2(sub(B, A))) == L.txt() else ("√%d = %s" % (n2(sub(B, A)), L.txt()))))
        rub = [{"text": "xy평면 위의 점은 z좌표가 0임을 이용해 a = %d" % a, "points": 3}, {"text": "yz평면 위의 점은 x좌표가 0임을 이용해 b = %d" % b, "points": 3},
               {"text": "선분 AB의 길이 %s" % L.txt(), "points": 2}]
        topic = "내분점이 좌표평면 위에 있을 조건"
    else:
        ax = r.choice(["x", "y", "z"])
        i0 = "xyz".index(ax)
        j, k = [t for t in range(3) if t != i0]          # 무게중심의 j, k 좌표가 0
        while True:
            A = [r.randint(-5, 5) for _ in range(3)]
            B = [r.randint(-5, 5) for _ in range(3)]
            C = [r.randint(-5, 5) for _ in range(3)]
            a, b = -(B[j] + C[j]), -(A[k] + C[k])
            A[j], B[k] = a, b
            G = tuple(F(A[t] + B[t] + C[t], 3) for t in range(3))
            if G[j] == 0 and G[k] == 0 and G[i0] != 0 and a != 0 and b != 0 and n2(sub(B, A)) > 0 and \
                    cross(sub(tuple(B), tuple(A)), sub(tuple(C), tuple(A))) != (0, 0, 0):
                break
        A, B, C = tuple(A), tuple(B), tuple(C)
        sA = ["a" if t == j else str(A[t]) for t in range(3)]
        sB = ["b" if t == k else str(B[t]) for t in range(3)]
        L = S.sqrt(n2(sub(B, A)))
        nm = "xyz"
        prompt = ("좌표공간의 세 점 A(%s), B(%s), C%s%s 꼭짓점으로 하는 삼각형 ABC의 무게중심이 %s축 위에 있을 때, 선분 AB의 길이를 구하시오. (풀이 과정을 쓰시오.)"
                  % (", ".join(sA), ", ".join(sB), pt(*C), eul(C[2]), ax))
        model = ("무게중심 G의 좌표는 ((x₁ + x₂ + x₃)/3, (y₁ + y₂ + y₃)/3, (z₁ + z₂ + z₃)/3). %s축 위의 점은 %s좌표와 %s좌표가 0이므로 "
                 "(%s) ÷ 3 = 0에서 a = %d, (%s) ÷ 3 = 0에서 b = %d. A%s, B%s이므로 AB = %s."
                 % (ax, nm[j], nm[k], " + ".join(["a"] + [par(v) for v in (B[j], C[j]) if v]), a, " + ".join([par(A[k]), "b", par(C[k])] if A[k] and C[k] else
                    ([par(A[k]), "b"] if A[k] else (["b", par(C[k])] if C[k] else ["b"]))), b, pt(*A), pt(*B),
                    ("√%d" % n2(sub(B, A))) if ("√%d" % n2(sub(B, A))) == L.txt() else ("√%d = %s" % (n2(sub(B, A)), L.txt()))))
        rub = [{"text": "무게중심의 %s좌표가 0임을 이용해 a = %d" % (nm[j], a), "points": 3}, {"text": "무게중심의 %s좌표가 0임을 이용해 b = %d" % (nm[k], b), "points": 3},
               {"text": "선분 AB의 길이 %s" % L.txt(), "points": 2}]
        topic = "무게중심이 좌표축 위에 있을 조건"
    return dict(type="essay", prompt=prompt, answer="%s (a = %d, b = %d)" % (L.txt(), a, b), h=48, model=model,
                keyPoints=["a = %d" % a, "b = %d" % b, "AB = %s" % L.txt()], rubric=rub, topic=topic, level="중상")


PYTH2 = [(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13), (9, 12, 15), (12, 9, 15), (8, 15, 17), (15, 8, 17), (12, 16, 20), (16, 12, 20), (15, 20, 25), (20, 15, 25)]


def s15(r):
    # 수선의 발 이름은 P (H 는 직육면체의 꼭짓점 이름이라 겹치면 안 된다)
    p, q, bd = r.choice(PYTH2)
    AH = F(p * q, bd)
    nice = [x for x in range(1, 13) if S.sqrt(AH * AH + x * x).rat()]
    h = r.choice(nice) if nice and r.random() < 0.5 else r.randint(2, 9)
    EH = S.sqrt(AH * AH + h * h)
    area = EH * F(bd, 2)
    # 좌표 검산: A(0,0,h) 위, E(0,0,0)... 여기서는 윗면 ABCD 가 z = h, E = (0,0,0) — 선분 BD 위의 H 를 직접 구함
    A3, B3, D3, E3 = (0, 0, h), (p, 0, h), (0, q, h), (0, 0, 0)
    u = sub(D3, B3)
    t = F(dot3(sub(E3, B3), u), n2(u))
    H3 = tuple(B3[i] + t * u[i] for i in range(3))
    assert n2(sub(H3, A3)) == AH * AH and n2(sub(H3, E3)) == EH.sq() and dot3(sub(H3, E3), u) == 0
    cr = cross(sub(B3, E3), sub(D3, E3))
    assert F(n2(cr), 4) == area.sq()
    prompt = ("그림과 같이 %s = %d, %s = %d, %s = %d인 직육면체 ABCD-EFGH에서 점 E에서 선분 BD에 내린 수선의 발을 P라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 선분 AP의 길이를 구하시오.\n(2) 삼각형 EBD의 넓이를 구하시오." % (ov("AB"), p, ov("AD"), q, ov("AE"), h))
    return dict(type="essay", prompt=prompt, figure=box_svg(p, q, h, extra=[("E", "B"), ("E", "D"), ("B", "D")]), answer="(1) %s (2) %s" % (plain(AH), area.txt()), h=50,
                model="(1) BD = √(%d + %d) = %d. 삼각형 ABD의 넓이에서 AP × %d = %d × %d이므로 AP = %s. (2) EA ⊥ 평면 ABCD, EP ⊥ BD이므로 삼수선의 정리에서 AP ⊥ BD. "
                      "EP = √(AP^2 + AE^2) = √(%s + %d) = %s. 넓이 ½ × %d × %s = %s."
                      % (p * p, q * q, bd, bd, p, q, plain(AH), plain(AH * AH), h * h, EH.txt(), bd, EH.txt(), area.txt()),
                keyPoints=["BD = %d" % bd, "AP = %s" % plain(AH), "삼수선의 정리", "EP = %s" % EH.txt(), "넓이 %s" % area.txt()],
                rubric=[{"text": "BD = %d" % bd, "points": 2}, {"text": "(1) AP = %s" % plain(AH), "points": 3},
                        {"text": "삼수선의 정리로 AP ⊥ BD (또는 EP ⊥ BD 이용)를 설명", "points": 2},
                        {"text": "EP = %s" % EH.txt(), "points": 2}, {"text": "(2) 넓이 %s" % area.txt(), "points": 1}],
                topic="삼수선의 정리 활용", level="상")


SP16 = []
for _w in range(1, 25):
    for _rho in range(1, 13):
        for _d in range(1, 21):
            if _d == _rho:
                continue
            _m1, _m2 = _w * _w + (_d + _rho) ** 2, _w * _w + (_d - _rho) ** 2
            SP16.append((_w, _rho, _d, _m1, _m2, isqrt(_m1) ** 2 == _m1 and isqrt(_m2) ** 2 == _m2))
SP16_NICE = [x for x in SP16 if x[5] and x[2] > 0]
SP16_PLAIN = [x for x in SP16 if 2 <= x[0] <= 8 and 2 <= x[1] <= 6 and x[2] <= 8]
PLANE2 = [(x, y) for x in range(-20, 21) for y in range(-20, 21) if isqrt(x * x + y * y) ** 2 == x * x + y * y]


def rt(n_, v):
    """√n 표기: 정리한 값과 같으면 한 번만 (√74 = √74 방지)"""
    a = "√%d" % n_
    return a if a == v.txt() else "%s = %s" % (a, v.txt())


def s16(r):
    w, rho, d, m1, m2, _ = r.choice(SP16_NICE if r.random() < 0.35 else SP16_PLAIN)       # 답이 정수인 경우와 무리수인 경우를 섞음
    c0 = r.choice([x for x in range(1, 7)]) * r.choice([1, -1])
    R2 = rho * rho + c0 * c0
    a0, b0 = r.randint(-3, 3), r.randint(-3, 3)
    off = r.choice([v for v in PLANE2 if v[0] * v[0] + v[1] * v[1] == d * d])
    u, v = a0 + off[0], b0 + off[1]
    wz = w * r.choice([1, -1])
    Ctr, A = (a0, b0, c0), (u, v, wz)
    mx, mn = S.sqrt(m1), S.sqrt(m2)
    vals = []
    for i in range(3600):
        th = 2 * math.pi * i / 3600
        P = (a0 + rho * math.cos(th), b0 + rho * math.sin(th), 0)
        assert abs((P[0] - a0) ** 2 + (P[1] - b0) ** 2 + c0 * c0 - R2) < 1e-9
        vals.append(math.sqrt(sum((A[k] - P[k]) ** 2 for k in range(3))))
    assert abs(max(vals) - mx.val()) < 1e-4 and abs(min(vals) - mn.val()) < 1e-4
    prompt = ("구 %s%s xy평면이 만나서 생기는 원을 C라 하자. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 원 C의 중심의 좌표와 반지름의 길이를 구하시오.\n(2) 원 C 위의 점 P와 점 A%s에 대하여 선분 AP의 길이의 최댓값과 최솟값을 구하시오." % (sph(Ctr, R2), wa(R2), pt(*A)))
    return dict(type="essay", prompt=prompt, answer="(1) 중심 (%d, %d, 0), 반지름 %d (2) 최댓값 %s, 최솟값 %s" % (a0, b0, rho, mx.txt(), mn.txt()), h=70,
                model="(1) z = 0을 대입하면 %s + %s = %d − %d = %d이므로 중심 (%d, %d, 0), 반지름 %d. (2) 점 A의 xy평면 위로의 정사영 A′(%d, %d, 0)과 원의 중심 사이 거리는 %d. "
                      "A′P의 최댓값 %d, 최솟값 %d. AP^2 = %d + A′P^2이므로 최댓값 %s, 최솟값 %s."
                      % (sqr("x", a0), sqr("y", b0), R2, c0 * c0, rho * rho, a0, b0, rho, u, v, d, d + rho, abs(d - rho), w * w, rt(m1, mx), rt(m2, mn)),
                keyPoints=["중심 (%d, %d, 0)" % (a0, b0), "반지름 %d" % rho, "A′과 중심 사이 거리 %d" % d, "최댓값 %s, 최솟값 %s" % (mx.txt(), mn.txt())],
                rubric=[{"text": "(1) 원 C의 중심 (%d, %d, 0)" % (a0, b0), "points": 2}, {"text": "(1) 반지름 %d" % rho, "points": 3},
                        {"text": "(2) 점 A의 정사영 A′과 원의 중심 사이 거리 %d" % d, "points": 2},
                        {"text": "(2) A′P의 범위 %d ≤ A′P ≤ %d%s AP^2 = %d + A′P^2" % (abs(d - rho), d + rho, wa(d + rho), w * w), "points": 3},
                        {"text": "(2) 최댓값 %s" % mx.txt(), "points": 2}, {"text": "(2) 최솟값 %s" % mn.txt(), "points": 2}],
                topic="구와 평면이 만나서 생기는 원 (최대·최소)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
