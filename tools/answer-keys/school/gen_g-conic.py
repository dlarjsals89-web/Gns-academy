#!/usr/bin/env python3
"""기하미적2-01 이차곡선 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 18).
포물선·타원·쌍곡선의 정의와 표준형, 평행이동, 이차곡선의 접선. 정답은 모두 Fraction/정확한 무리수(S)로 계산하고,
접선은 판별식, 정의 문제는 좌표로 다시 계산해 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
META = dict(unit="g-conic", tag="기하미적2-01", title="이차곡선", grade="기하·미적분2")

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
    t = r.randrange(5)
    if len(highs) < 4 - t:
        t = 4 - len(highs)
    if len(lows) < t:
        t = len(lows)
    pick = lows[:t] + highs[:4 - t]
    pick += [w for w in ws if w not in pick][:4 - len(pick)]
    return mc(r, ans, pick, fmt=str)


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


def _par(k, v, sh):
    """4p(x − h) 꼴 + 조사 '(으)로': 4(y − 1)로, −8x로, 12(x + 3)으로"""
    body = shift(v, sh)
    t = ("%d%s" % (k, body)) if sh == 0 else ("%d(%s)" % (k, body))
    last = body[-1]
    return t + ("으로" if last in "036" else "로")


def _co(c):
    """계수 표기: 1 → '', 그 밖 fs"""
    return "" if c == 1 else fs(c)


def eul(x):
    return "을" if _jong(x) else "를"


def wa(x):
    return "과" if _jong(x) else "와"


def ga(x):
    return "이" if _jong(x) else "가"
# ---------------------------------------------------------------- 

TRI = [(5, 4, 3), (5, 3, 4)]                      # (a, b, c) 정수 — x^2/25 + y^2/16 꼴 (분모 50 안쪽)
# (A, B, c): 타원 x^2/A + y^2/B = 1, A − B = c^2, 분모 2~50 (학교 시험 크기)
ELL_AC = [(A, A - c * c, c) for A in range(4, 51) for c in range(1, 7) if 2 <= A - c * c and A - c * c != A]
ELL_SQ = [(a, b) for a in range(2, 8) for b in range(2, 8) if a > b]         # 장축·단축 모두 정수 (A, B ≤ 49)
ELL_AC2 = [(a, c) for a in range(2, 8) for c in range(1, a) if a * a - c * c >= 2]   # a, c 정수 (A = a^2 ≤ 49)
HTRI = [(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13), (9, 12, 15), (12, 9, 15)]     # 점근선·초점 문제(분모 없음), c ≤ 15
# 쌍곡선 x^2/A − y^2/B = 1 에서 a 정수, c 정수, A·B ≤ 50 (b는 무리수여도 됨)
HYP_AC = [(a, c * c - a * a, c) for a in range(2, 8) for c in range(a + 1, 9) if 2 <= c * c - a * a <= 50]
HYP_SQ = [(a, b) for a in range(1, 8) for b in range(1, 8) if a != b and a * a >= 2 and b * b >= 2]
P_ = "′"


def ell(A, B):
    return "[[x^2/%d]] + [[y^2/%d]] = 1" % (A, B)


def hyp(A, B, rhs=1):
    return "[[x^2/%d]] − [[y^2/%d]] = %s" % (A, B, "1" if rhs == 1 else "−1")


def disc_tangent(conic, m, n):
    """직선 y = mx + n 을 대입한 x의 이차방정식의 판별식이 0인지 (conic = ('e'|'h', A, B))"""
    kind, A, B = conic
    m, n = F(m), F(n)
    sg = 1 if kind == "e" else -1
    # x^2/A + sg (mx+n)^2/B = 1  →  (1/A + sg m^2/B) x^2 + 2 sg m n/B x + sg n^2/B − 1 = 0
    a2 = F(1, A) + sg * m * m / B
    a1 = 2 * sg * m * n / B
    a0 = sg * n * n / B - 1
    return a2 != 0 and a1 * a1 - 4 * a2 * a0 == 0


# ------------------------------------------------------------------ 선택형
def q1(r):
    k = r.choice([x for x in range(-20, 21, 2) if x != 0])
    p = F(k, 4)
    vx = r.random() < 0.5
    if vx:
        eq, f, d = "y^2 = %sx" % (str(k) if k != 1 else ""), "(a, 0)", "x = b"
    else:
        eq, f, d = "x^2 = %sy" % str(k), "(0, a)", "y = b"
    ans = 2 * p
    ch, a = mcn(r, ans, [p, 4 * p, -2 * p, F(0), 2 * k, F(k, 2) + 1])
    prompt = "포물선 %s의 초점의 좌표를 %s, 준선의 방정식을 %s라 할 때, a − b의 값은?" % (eq, f, d)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="%s = 4 × (%s) × %s이므로 초점은 %s, 준선은 %s = %s. a − b = %s." % (eq.split(" = ")[0], plain(p), "x" if vx else "y",
                     "(%s, 0)" % plain(p) if vx else "(0, %s)" % plain(p), "x" if vx else "y", plain(-p), plain(ans)),
                topic="포물선의 초점과 준선", level="하")


def q2(r):
    ask = r.choice(["foci", "sum"])
    if ask == "foci":
        A, B, c = r.choice(ELL_AC)
        ans = 2 * c
        txt = "두 초점 사이의 거리는?"
        wrong = [c, 4 * c, 2 * c + 2, c * c, A - B + c, 2 * (c - 1)]
        why = "%d − %d = %d이므로 c = %d, 두 초점 사이의 거리는 2c = %d." % (A, B, c * c, c, ans)
    else:
        a, b = r.choice(ELL_SQ)
        A, B = a * a, b * b
        ans = 2 * a + 2 * b
        txt = "장축의 길이와 단축의 길이의 합은?"
        wrong = [a + b, A + B, 2 * a, 2 * b, 4 * a, 2 * a + 2 * b + 2, 2 * (a - b)]
        why = "장축의 길이 2 × %d = %d, 단축의 길이 2 × %d = %d이므로 합은 %d." % (a, 2 * a, b, 2 * b, ans)
    swap = r.random() < 0.5
    eq = ell(B, A) if swap else ell(A, B)
    ch, k = mcn(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="타원 %s의 %s" % (eq, txt), choices=ch, answer=k, why=why, topic="타원의 방정식", level="하")


def q3(r):
    a, b, c = r.choice(HTRI)
    yfocus = r.random() < 0.4
    m = F(b, a)
    if not yfocus:
        ans = 2 * a
        f = "(%d, 0)" % c
        why = "x^2/a^2 − y^2/b^2 = 1, b/a = %s, a^2 + b^2 = %d에서 a = %d, b = %d. 주축의 길이 2a = %d." % (plain(m), c * c, a, b, ans)
        wrong = [a, 2 * b, 2 * c, b, a + b, 2 * c - 2 * a]
    else:
        ans = 2 * b
        f = "(0, %d)" % c
        why = "초점이 y축 위에 있으므로 x^2/a^2 − y^2/b^2 = −1, b/a = %s, a^2 + b^2 = %d에서 a = %d, b = %d. 주축의 길이 2b = %d." % (plain(m), c * c, a, b, ans)
        wrong = [b, 2 * a, 2 * c, a, a + b, 2 * c - 2 * b]
    ch, k = mcn(r, ans, wrong)
    prompt = "두 점근선의 방정식이 y = %sx, y = −%sx이고 한 초점의 좌표가 %s인 쌍곡선의 주축의 길이는?" % (fs(m) if m != 1 else "", fs(m) if m != 1 else "", f)
    return dict(type="mc", prompt=prompt, choices=ch, answer=k, why=why, topic="쌍곡선의 점근선", level="하")


def q4(r):
    p = r.randint(1, 6)
    s = r.randint(1, 4)
    sg = r.choice([1, -1])
    x0, y0 = sg * p * s * s, 2 * p * s * r.choice([1, -1])
    k = 4 * p * sg
    assert y0 * y0 == k * x0
    ans = abs(x0) + p
    assert F(ans) ** 2 == (x0 - sg * p) ** 2 + y0 ** 2          # 초점 (sg·p, 0) 까지 거리 직접 계산
    ch, a = mcn(r, ans, [abs(x0), abs(x0) + 2 * p, abs(abs(x0) - p) or ans + 3, abs(y0), abs(x0) + k * sg])
    prompt = "포물선 y^2 = %dx 위의 점 P의 y좌표가 %d일 때, 포물선의 초점 F에 대하여 선분 PF의 길이는?" % (k, y0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="P(%d, %d), 초점 F(%d, 0), 준선 x = %d. PF는 P에서 준선까지의 거리와 같으므로 |%d − (%d)| = %d." % (x0, y0, sg * p, -sg * p, x0, -sg * p, ans),
                topic="포물선의 정의", level="중")


def q5(r):
    a, c = r.choice(ELL_AC2)
    A, B = a * a, a * a - c * c
    swap = r.random() < 0.5
    eq = ell(B, A) if swap else ell(A, B)
    ans = 2 * a + 2 * c
    ch, k = mcn(r, ans, [2 * a, 2 * a + c, a + 2 * c, 4 * a, 2 * c, 2 * a + 4 * c], lo=0)
    prompt = "타원 %s의 두 초점을 F, F%s이라 하자. 타원 위의 점 P에 대하여 삼각형 PFF%s의 둘레의 길이는? (단, 점 P는 %s축 위에 있지 않다.)" % (eq, P_, P_, "y" if swap else "x")
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="PF + PF′ = (장축의 길이) = %d, FF′ = 2c = %d (c^2 = %d − %d). 둘레 %d." % (2 * a, 2 * c, A, B, ans),
                topic="타원의 정의", level="중")


def q6(r):
    a, B, c = r.choice(HYP_AC)
    A = a * a
    d = r.randint(c - a + 1, c + a + 3)
    # P가 오른쪽 가지 위 → PF = (c/a)x − a, x = a(d + a)/c > a
    x = F(a * (d + a), c)
    assert x > a
    y2 = B * (x * x / A - 1)
    assert y2 > 0
    PF = (x - c) ** 2 + y2
    PF2 = (x + c) ** 2 + y2
    assert PF == d * d and PF2 == (d + 2 * a) ** 2
    ans = d + 2 * a
    ch, k = mcn(r, ans, [d - 2 * a if d > 2 * a else d + a + c, d + a, d + 2 * c, 2 * a, d + c, d + a + c], lo=0)
    prompt = ("쌍곡선 %s의 두 초점 중 x좌표가 양수인 것을 F, 음수인 것을 F%s이라 하자. 쌍곡선 위의 점 P가 제1사분면 위에 있고 %s = %d일 때, 선분 PF%s의 길이는?"
              % (hyp(A, B), P_, ov("PF"), d, P_))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="P는 F에 가까운 가지 위에 있으므로 PF′ − PF = 2a = %d. PF′ = %d + %d = %d." % (2 * a, d, 2 * a, ans),
                topic="쌍곡선의 정의", level="중")


def q7(r):
    while True:
        p = r.choice([-3, -2, -1, 1, 2, 3])
        h, q = r.randint(-4, 4), r.randint(-4, 4)
        if h != 0 or q != 0:
            break
    ytype = r.random() < 0.5          # (y−q)^2 = 4p(x−h)
    if ytype:
        eq = poly([(1, "y^2"), (-2 * q, "y"), (-4 * p, "x"), (q * q + 4 * p * h, "")]) + " = 0"
        fx, fy = h + p, q
        why = "%s = %s 바꾸면 꼭짓점 (%d, %d), 초점 (%d, %d)." % (sqr("y", q), _par(4 * p, "x", h), h, q, fx, fy)
        wrong = [h + q, h - p + q, h + 4 * p + q, -h + p - q, h + p - q, h + 2 * p + q]
    else:
        eq = poly([(1, "x^2"), (-2 * h, "x"), (-4 * p, "y"), (h * h + 4 * p * q, "")]) + " = 0"
        fx, fy = h, q + p
        why = "%s = %s 바꾸면 꼭짓점 (%d, %d), 초점 (%d, %d)." % (sqr("x", h), _par(4 * p, "y", q), h, q, fx, fy)
        wrong = [h + q, h + q - p, h + q + 4 * p, -h - q + p, -h + q + p, h + q + 2 * p]
    # 검산: 초점을 직접 — 포물선 위의 점들에서 (초점 거리) = (준선 거리)
    for t in range(-3, 4):
        if ytype:
            Y = q + t; X = h + F(t * t, 4 * p)
            assert (X - fx) ** 2 + (Y - fy) ** 2 == (X - (h - p)) ** 2
        else:
            X = h + t; Y = q + F(t * t, 4 * p)
            assert (X - fx) ** 2 + (Y - fy) ** 2 == (Y - (q - p)) ** 2
    ans = fx + fy
    ch, k = mcn(r, ans, wrong)
    prompt = "포물선 %s의 초점의 좌표가 (a, b)일 때, a + b의 값은?" % eq
    return dict(type="mc", prompt=prompt, choices=ch, answer=k, why=why + " a + b = %d." % ans, topic="포물선의 평행이동", level="중")


def q8(r):
    a, b = r.choice(HYP_SQ)
    A, B = a * a, b * b
    c = S.sqrt(A + B)
    yf = r.random() < 0.4
    eq = hyp(A, B, -1 if yf else 1)
    m = F(b, a)
    focT = "두 초점의 좌표는 %s이다." % ("(0, %s), (0, −%s)" % (c, c) if yf else "(%s, 0), (−%s, 0)" % (c, c))
    focF = "두 초점의 좌표는 %s이다." % ("(%s, 0), (−%s, 0)" % (c, c) if yf else "(0, %s), (0, −%s)" % (c, c))
    asT = "점근선의 방정식은 y = %sx, y = −%sx이다." % (((fs(m) if m != 1 else ""),) * 2)
    asF = "점근선의 방정식은 y = %sx, y = −%sx이다." % (((fs(1 / m) if m != 1 else ""),) * 2)
    ax = 2 * (b if yf else a)
    axw = 2 * (a if yf else b)
    axT = "주축의 길이는 %d이다." % ax
    axF = "주축의 길이는 %d이다." % axw
    assert ax != axw and m != 1
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    pairs = [(focT, focF), (asT, asF), (axT, axF)]
    lines = [p[0] if t else p[1] for p, t in zip(pairs, truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="쌍곡선 %s에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % eq,
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=str(opts.index(key) + 1),
                why="c^2 = %d + %d = %d. 초점은 %s축 위, 점근선 y = ±%sx, 주축의 길이 %d." % (A, B, A + B, "y" if yf else "x", plain(m), ax),
                topic="쌍곡선의 성질", level="중")


ELL_PTS = [(A, B, x, y) for A in range(2, 41) for B in range(2, 41) if A != B
           for x in range(1, 7) for y in range(1, 7) if x * x * B + y * y * A == A * B]


def q9(r):
    A, B, x1, y1 = r.choice(ELL_PTS)
    assert disc_tangent(("e", A, B), F(-B * x1, A * y1), F(B, y1))     # 접선 y = −(B x1)/(A y1) x + B/y1
    ans = F(A * B, 2 * x1 * y1)
    ch, k = mcn(r, ans, [F(A * B, x1 * y1), F(A, x1) + F(B, y1), F(A * B, 4 * x1 * y1), F(x1 * y1, 2), F(A + B, 2), ans + F(1, 2)])
    prompt = "타원 %s 위의 점 (%d, %d)에서의 접선이 x축, y축과 만나는 점을 각각 P, Q라 할 때, 삼각형 OPQ의 넓이는? (단, O는 원점이다.)" % (ell(A, B), x1, y1)
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="접선 [[%sx/%d]] + [[%sy/%d]] = 1 → P(%s, 0), Q(0, %s). 넓이 ½ × %s × %s = %s." % ("" if x1 == 1 else x1, A, "" if y1 == 1 else y1, B, plain(F(A, x1)), plain(F(B, y1)), plain(F(A, x1)), plain(F(B, y1)), plain(ans)),
                topic="타원의 접선", level="상")


SLOPE_CANDS = []
for _k in ("e", "h"):
    for _A in range(2, 37):
        for _B in range(2, 37):
            if _A == _B:
                continue
            for _m in (1, 2, 3, -1, -2, F(1, 2)):
                _v = _A * F(_m) ** 2 + (_B if _k == "e" else -_B)
                if _v > 0 and _v.denominator == 1 and isqrt(int(_v)) ** 2 == _v:
                    SLOPE_CANDS.append((_k, _A, _B, _m, isqrt(int(_v))))


def q10(r):
    kind, A, B, m, s = r.choice(SLOPE_CANDS)
    assert disc_tangent((kind, A, B), m, s) and disc_tangent((kind, A, B), m, -s)
    eq = ell(A, B) if kind == "e" else hyp(A, B)
    ans = 2 * s
    alt = A * F(m) ** 2 - B if kind == "e" else A * F(m) ** 2 + B
    wrong = [s, 4 * s, s * s, 2 * s + 2, 2 * s - 2]
    if alt > 0 and alt.denominator == 1 and isqrt(int(alt)) ** 2 == alt:
        wrong.insert(0, 2 * isqrt(int(alt)))
    ch, k = mcn(r, ans, wrong, lo=0)
    ms = fs(m) if m not in (1, -1) else ("" if m == 1 else "−")
    ms = {"-": "−"}.get(ms, ms)
    prompt = "%s %s에 접하고 기울기가 %s인 두 직선이 y축과 만나는 점을 각각 P, Q라 할 때, 선분 PQ의 길이는?" % ("타원" if kind == "e" else "쌍곡선", eq, fs(m))
    form = "y = mx ± √{%s}" % ("a^2m^2 + b^2" if kind == "e" else "a^2m^2 − b^2")
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="기울기가 m인 접선 %s에서 y = %sx ± %d. PQ = %d." % (form, ms, s, ans),
                topic="기울기가 주어진 접선", level="상")


def q11(r):
    a, c = r.choice([x for x in ELL_AC2 if x[1] >= 2])
    A = a * a
    P = r.randint(1, c * c - 1)
    Bh = c * c - P
    ask = r.choice(["mul", "sq"])
    # 교점 계산으로 검산 (실수 근사)
    X2 = F(A * P, c * c)            # 공초점 타원·쌍곡선의 교점 x^2 = a^2 p^2 / c^2
    Y2 = Bh * (X2 / P - 1)
    assert Y2 > 0
    x, y = math.sqrt(X2), math.sqrt(Y2)
    assert abs(x * x / A + y * y / (A - c * c) - 1) < 1e-9
    d1, d2 = math.hypot(x - c, y), math.hypot(x + c, y)
    if ask == "mul":
        ans = A - P
        assert abs(d1 * d2 - ans) < 1e-9
        txt = "PF × PF%s" % P_
        wrong = [A + P, c * c, 2 * (A - P), A - c * c + P, a * a - P + 1, Bh]
    else:
        ans = 2 * (A + P)
        assert abs(d1 * d1 + d2 * d2 - ans) < 1e-9
        txt = "PF^2 + PF%s^2" % P_
        wrong = [A + P, 4 * c * c, 2 * (A - P), 4 * A, 2 * A + P, 4 * (A + P)]
    ch, k = mcn(r, ans, wrong)
    prompt = ("타원 %s의 두 초점 F, F%s은 쌍곡선 [[x^2/%d]] − [[y^2/%d]] = 1의 두 초점과 같다. 타원과 쌍곡선이 제1사분면에서 만나는 점을 P라 할 때, %s의 값은? (단, 점 F의 x좌표는 양수이다.)"
              % (ell(A, a * a - c * c), P_, P, Bh, txt.replace("PF" + P_, "@@").replace("PF", ov("PF")).replace("@@", ov("PF" + P_))))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="PF + PF′ = 2√{%d}, PF′ − PF = 2√{%d} → PF′ = √{%d} + √{%d}, PF = √{%d} − √{%d}. 답 %d." % (A, P, A, P, A, P, ans),
                topic="타원과 쌍곡선의 정의 (모의고사 변형)", level="상")


def q12(r):
    while True:
        p = r.randint(1, 5)
        d = r.randint(p + 1, 5 * p + 2)
        if F(p * d, d - p).denominator <= 4:
            break
    bf = F(p * d, d - p)
    # 검산: A(x_A, y_A), F(p,0)를 지나는 직선과 포물선의 다른 교점 B
    xa = d - p
    ya = math.sqrt(4 * p * xa)
    if xa == p:                       # 수직선
        xb = p
    else:
        mm = ya / (xa - p)
        # y = m(x − p), y^2 = 4px → m^2 x^2 − (2pm^2 + 4p) x + m^2 p^2 = 0, xa·xb = p^2
        xb = p * p / xa
    assert abs((xb + p) - bf) < 1e-9
    ans = d + bf
    ch, k = mcn(r, ans, [2 * d, d + p, d + bf - p, 2 * bf, d + F(p * d, d + p), F(4 * p), ans + p])
    prompt = ("포물선 y^2 = %dx의 초점 F를 지나는 직선이 포물선과 서로 다른 두 점 A, B에서 만난다. %s = %d일 때, 선분 AB의 길이는?" % (4 * p, ov("AF"), d))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="A의 x좌표 %d − %d = %d. A, B의 x좌표의 곱은 p^2 = %d이므로 B의 x좌표 %s, BF = %s. AB = %s." % (d, p, xa, p * p, plain(F(p * p, xa)), plain(bf), plain(ans)),
                topic="포물선의 초점을 지나는 현 (모의고사 변형)", level="상")


# ------------------------------------------------------------------ 서답·서술
FOC_PTS = []          # (c, x, y, A): 타원 x^2/A + y^2/(A − c^2) = 1 위의 정수점 (x, y), 분모 50 안쪽
for _A in range(3, 51):
    for _c in range(1, 7):
        _B = _A - _c * _c
        if _B < 2:
            continue
        for _x in range(0, 8):
            for _y in range(1, 8):
                if _x * _x * _B + _y * _y * _A == _A * _B and _x != _c:
                    FOC_PTS.append((_c, _x, _y, _A))


def s13(r):
    c, x0, y0, A = r.choice(FOC_PTS)
    B = A - c * c
    assert B > 0 and F(x0 * x0, A) + F(y0 * y0, B) == 1
    # 다른 방법: b^2 = t 로 놓고 x0^2/(t + c^2) + y0^2/t = 1 → t^2 + (c^2 − x0^2 − y0^2)t − y0^2c^2 = 0 의 양의 근이 하나뿐
    kq, k0 = c * c - x0 * x0 - y0 * y0, -y0 * y0 * c * c
    roots = [t for t in range(1, 60) if t * t + kq * t + k0 == 0]
    assert roots == [B] and k0 < 0
    x0 *= r.choice([1, -1])
    y0 *= r.choice([1, -1])
    ans = A + B
    if r.random() < 0.5:
        foc = "F(%d, 0), F%s(−%d, 0)" % (c, P_, c); X, Y = x0, y0; m_, n_ = A, B
    else:                                  # 초점이 y축 위 — x, y를 바꾼 타원
        foc = "F(0, %d), F%s(0, −%d)" % (c, P_, c); X, Y = y0, x0; m_, n_ = B, A
        assert F(X * X, B) + F(Y * Y, A) == 1
    d1, d2 = (abs(x0) - c) ** 2 + y0 * y0, (abs(x0) + c) ** 2 + y0 * y0
    if isqrt(d1) ** 2 == d1 and isqrt(d2) ** 2 == d2:
        why = "점 (%d, %d)에서 두 초점까지의 거리는 %d, %d이므로 장축의 길이 %d, 긴 쪽 분모 %d, 짧은 쪽 분모 %d − %d = %d. m + n = %d." % (
            X, Y, isqrt(d1), isqrt(d2), isqrt(d1) + isqrt(d2), A, A, c * c, B, ans)
    else:
        why = "초점이 %s축 위에 있으므로 %s = %d. 점 (%d, %d)%s 대입해 풀면 m = %d, n = %d. m + n = %d." % (
            "x" if m_ == A else "y", "m − n" if m_ == A else "n − m", c * c, X, Y, eul(Y), m_, n_, ans)
    return dict(type="short", prompt="두 점 %s%s 초점으로 하고 점 (%d, %d)%s 지나는 타원의 방정식을 [[x^2/m]] + [[y^2/n]] = 1이라 할 때, m + n의 값을 구하시오." % (foc, eul(0 if foc.endswith(", 0)") else c), X, Y, eul(Y)),
                answer=str(ans), accept=[str(ans)], why=why, topic="타원의 정의와 방정식", level="중")


def s14(r):
    while True:
        p = r.randint(1, 6)
        d = r.randint(p + 1, 20)
        v = 4 * p * (d - p)
        if isqrt(v) ** 2 == v:
            break
    u, w = d - p, isqrt(4 * p * (d - p))        # 축 방향 좌표 u, 다른 좌표 w
    vert = r.random() < 0.4                     # x^2 = 4py 꼴
    if vert:
        P0, F0, H0 = (w, u), (0, p), (w, -p)
        eq, fo, dl, ax, ox = "x^2 = %dy" % (4 * p), "F(0, %d)" % p, "y = −%d" % p, "y", "x"
    else:
        P0, F0, H0 = (u, w), (p, 0), (-p, w)
        eq, fo, dl, ax, ox = "y^2 = %dx" % (4 * p), "F(%d, 0)" % p, "x = −%d" % p, "x", "y"
    assert (P0[0] - F0[0]) ** 2 + (P0[1] - F0[1]) ** 2 == d * d and abs(P0[0] - H0[0]) + abs(P0[1] - H0[1]) == d
    area = F(abs(P0[0] * (F0[1] - H0[1]) + F0[0] * (H0[1] - P0[1]) + H0[0] * (P0[1] - F0[1])), 2)     # 신발끈
    assert area == F(d * w, 2)
    ans = area
    prompt = ("포물선 %s의 초점을 F라 하자. 포물선 위의 점 P에서 준선에 내린 수선의 발을 H라 할 때, %s = %d이다. 삼각형 PFH의 넓이를 구하시오. (단, 점 P는 제1사분면 위에 있다.) (풀이 과정을 쓰시오.)"
              % (eq, ov("PF"), d))
    return dict(type="essay", prompt=prompt, answer=plain(ans), h=48,
                model="초점 %s, 준선 %s. 포물선의 정의에서 PH = PF = %d이므로 P의 %s좌표는 %d − %d = %d. %s^2 = %d × %d = %d에서 %s = %d. 삼각형 PFH는 밑변 PH = %d, 높이 %d이므로 넓이 ½ × %d × %d = %s."
                      % (fo, dl, d, ax, d, p, u, ox, 4 * p, u, w * w, ox, w, d, w, d, w, plain(ans)),
                keyPoints=["PH = PF = %d (포물선의 정의)" % d, "P(%d, %d)" % P0, "넓이 %s" % plain(ans)],
                rubric=[{"text": "포물선의 정의(PH = PF)로 점 P의 %s좌표(= %d)를 구함" % (ax, u), "points": 3},
                        {"text": "점 P의 %s좌표(= %d)를 구함" % (ox, w), "points": 2},
                        {"text": "삼각형 PFH의 넓이 %s" % plain(ans), "points": 3}],
                topic="포물선의 정의 활용", level="중상")


HT_CANDS = []
for _A in range(2, 51):
    for _B in range(2, 51):
        for _m in (1, 2, F(3, 4), F(4, 3), F(1, 2)):
            _v = _A * F(_m) ** 2 - _B
            if _v > 0:
                _n, _d = _v.numerator, _v.denominator
                if isqrt(_n) ** 2 == _n and isqrt(_d) ** 2 == _d and _v <= 64:
                    HT_CANDS.append((_A, _B, F(_m), F(isqrt(_n), isqrt(_d))))


def s15(r):
    A, B, m, s = r.choice(HT_CANDS)
    assert disc_tangent(("h", A, B), m, s) and disc_tangent(("h", A, B), m, -s)
    dist = S(2 * s) / S.sqrt(1 + m * m)
    # 검산: 두 평행선 y = mx + s, y = mx − s 사이 거리^2 = (2s)^2/(1+m^2)
    assert dist.sq() == (2 * s) ** 2 / (1 + m * m)
    ms = "" if m == 1 else fs(m)
    l1, l2 = "y = %sx + %s" % (ms, fs(s)), "y = %sx − %s" % (ms, fs(s))
    t1, t2 = l1.replace("[[", "(").replace("]]", ")"), l2.replace("[[", "(").replace("]]", ")")
    prompt = ("쌍곡선 %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 기울기가 %s인 접선의 방정식을 모두 구하시오.\n(2) (1)에서 구한 두 접선 사이의 거리를 구하시오." % (hyp(A, B), fs(m)))
    n2 = A * m * m - B
    return dict(type="essay", prompt=prompt, answer="(1) %s, %s (2) %s" % (t1, t2, dist.txt()), h=60,
                model="(1) 접선을 y = %sx + n이라 하고 쌍곡선의 식에 대입한 뒤 양변에 %d%s 곱하면 %dx^2 − %d(%sx + n)^2 = %d, 즉 %sx^2 + %snx + %d(n^2 + %d) = 0. "
                      "이 이차방정식이 중근을 가지므로 [[D/4]] = 0에서 n^2 = %d × %s − %d = %s, n = ±%s. 따라서 %s, %s. "
                      "(2) 직선 y = %sx + %s 위의 점 (0, %s)에서 다른 직선까지의 거리: %s ÷ √(1 + %s) = %s."
                      % (ms, A * B, eul(A * B), B, A, ms, A * B, _co(A * m * m - B), _co(2 * A * m), A, B,
                         A, plain(m * m), B, plain(n2), plain(s), t1, t2, ms, fs(s), fs(s), fs(2 * s), plain(m * m), dist.txt()),
                keyPoints=["n^2 = a^2m^2 − b^2 = %s" % plain(n2), t1, t2, "거리 %s" % dist.txt()],
                rubric=[{"text": "판별식 D = 0 (또는 접선 공식 y = mx ± √(a^2m^2 − b^2))에서 n^2 = %s" % plain(n2), "points": 3},
                        {"text": "(1) 두 접선 %s, %s" % (t1, t2), "points": 2},
                        {"text": "평행한 두 직선 사이의 거리를 점과 직선 사이의 거리로 세움", "points": 2},
                        {"text": "(2) 거리 %s" % dist.txt(), "points": 3}],
                topic="쌍곡선의 접선", level="상")


def s16(r):
    kind = r.choice(["e", "h"])
    while True:
        c = r.randint(2, 6)
        if kind == "e":
            B = r.randint(1, c * c - 1)
            A = B + c * c
        else:
            A = r.randint(1, c * c - 1)
            B = c * c - A
        if A != B and 1 < A <= 50 and 1 < B <= 50:
            break
    # 교점: x^2 + y^2 = c^2 과 곡선
    if kind == "e":
        X2 = F(A * (c * c - B), c * c)
    else:
        X2 = F(A * (c * c + B), c * c)
    Y2 = c * c - X2
    assert X2 > 0 and Y2 > 0 and Y2 == F(B * B, c * c)
    if kind == "e":
        assert X2 / A + Y2 / B == 1
    else:
        assert X2 / A - Y2 / B == 1
    x, y = math.sqrt(X2), math.sqrt(Y2)
    d1, d2 = math.hypot(x - c, y), math.hypot(x + c, y)
    assert abs((d1 * d2) / 2 - B) < 1e-9 and abs(d1 * d1 + d2 * d2 - 4 * c * c) < 1e-9
    s2a = S(2) * S.sqrt(A)
    area, yP = B, F(B, c)
    if kind == "e":
        assert abs(d1 + d2 - s2a.val()) < 1e-9
        name, eq, t1 = "타원", ell(A, B), "%s + %s" % (ov("PF"), ov("PF" + P_))
        rel = "PF + PF′ = 2a = %s" % s2a.txt()
        prod = "(PF + PF′)^2 − (PF^2 + PF′^2) = 2PF·PF′"
    else:
        assert abs(abs(d1 - d2) - s2a.val()) < 1e-9
        name, eq, t1 = "쌍곡선", hyp(A, B), "|%s − %s|" % (ov("PF"), ov("PF" + P_))
        rel = "|PF − PF′| = 2a = %s" % s2a.txt()
        prod = "(PF^2 + PF′^2) − (PF − PF′)^2 = 2PF·PF′"
    sq4 = 4 * c * c
    pf = 2 * B
    prompt = ("%s %s의 두 초점을 F, F%s이라 하자. 이 %s 위의 점 P에 대하여 ∠FPF%s = 90°일 때, 다음 물음에 답하시오. (단, 점 P는 제1사분면 위에 있다.) (풀이 과정을 쓰시오.)\n"
              "(1) %s의 값과 %s^2 + %s^2의 값을 구하시오.\n(2) 삼각형 PFF%s의 넓이와 점 P의 y좌표를 구하시오."
              % (name, eq, P_, name, P_, t1, ov("PF"), ov("PF" + P_), P_))
    return dict(type="essay", prompt=prompt, answer="(1) %s, %d (2) 넓이 %d, y좌표 %s" % (s2a.txt(), sq4, area, plain(yP)), h=72,
                model="c^2 = %d이므로 FF′ = %d. (1) %s의 정의에서 %s, 피타고라스 정리에서 PF^2 + PF′^2 = FF′^2 = %d. "
                      "(2) %s에서 PF·PF′ = %d이므로 넓이 ½PF·PF′ = %d. 넓이 = ½ × FF′ × (P의 y좌표)에서 y = %d ÷ %d = %s."
                      % (c * c, 2 * c, name, rel, sq4, prod, pf, area, 2 * area, 2 * c, plain(yP)),
                keyPoints=[rel, "PF^2 + PF′^2 = %d" % sq4, "PF·PF′ = %d" % pf, "넓이 %d" % area, "y좌표 %s" % plain(yP)],
                rubric=[{"text": "(1) %s" % rel, "points": 3},
                        {"text": "(1) 피타고라스 정리로 PF^2 + PF′^2 = %d" % sq4, "points": 3},
                        {"text": "두 식에서 PF·PF′ = %d" % pf, "points": 3},
                        {"text": "(2) 삼각형 PFF′의 넓이 %d" % area, "points": 2},
                        {"text": "(2) 점 P의 y좌표 %s" % plain(yP), "points": 3}],
                topic="이차곡선의 정의와 직각삼각형", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
