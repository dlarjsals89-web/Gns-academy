"""기하 소단원(g-parab, g-ellipse, g-hyper, g-coord, g-dot, g-veceq) 생성기 공통 보조 — 2층 기하팀 (2026-12-22).
gen_g-vector.py 의 보조 도구(S, mcs, mcn, poly, pt, 조사 …)를 그대로 옮기고 개념 시험지용 정답 표기 도구를 더했다."""
from common import *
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


def eul(x):
    return "을" if _jong(x) else "를"


def wa(x):
    return "과" if _jong(x) else "와"


def ga(x):
    return "이" if _jong(x) else "가"
# ---------------------------------------------------------------- 


def par(x):
    """음수는 괄호: −3 → (−3)"""
    x = F(x)
    return "(%s)" % fs(x) if x < 0 else fs(x)


def sgn(x):
    """+ −7 대신 − 7"""
    x = F(x)
    return ("− " if x < 0 else "+ ") + fs(abs(x))


def vec(v):
    return "(" + ", ".join(fs(x) for x in v) + ")"


def dot(u, v):
    return sum(F(x) * y for x, y in zip(u, v))


def add(u, v, k=1):
    return tuple(F(x) + k * y for x, y in zip(u, v))


def lc(x, y, a="a", b="b"):
    return poly([(x, a), (y, b)])


def nz_vec(r, lo=-4, hi=4):
    while True:
        v = (r.randint(lo, hi), r.randint(lo, hi))
        if v != (0, 0):
            return v



P_ = "′"


def n(x):
    """정답·풀이 표기: 음수는 − 기호"""
    x = F(x)
    return ("−" + plain(-x)) if x < 0 else plain(x)


def acc(x):
    x = F(x)
    out = [plain(x), fs(x), n(x)]
    return list(dict.fromkeys(out))


def ptx(*c):
    return "(" + ", ".join(n(v) for v in c) + ")"


def ptacc(*c):
    a = "(%s)" % ", ".join(plain(F(v)) for v in c)
    return list(dict.fromkeys([a, a.replace(" ", ""), ptx(*c), ptx(*c).replace(" ", "")]))


def sacc(s):
    """S 값 정답 표기 여러 가지 (− 기호 포함)"""
    a = set(s.acc())
    a |= {t.replace("-", "−") for t in a}
    return sorted(a)


def ell(A, B):
    return "[[x^2/%s]] + [[y^2/%s]] = 1" % (A, B)


def hyp(A, B, rhs=1):
    return "[[x^2/%s]] − [[y^2/%s]] = %s" % (A, B, "1" if rhs == 1 else "−1")


def co(c):
    """계수 표기: 1 → '', −1 → '−'"""
    c = F(c)
    return "" if c == 1 else "−" if c == -1 else fs(c).replace("-", "−")


def sets_mc(r, key):
    """ㄱㄴㄷ 보기 고르기"""
    SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return opts, str(opts.index(key) + 1)
