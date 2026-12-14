"""출제팀 11(공통수학1 h1-poly·h1-rem·h1-factor·h1-complex·h1-quadeq) 공용 도구 — 다항식·복소수 계산과 표기.
여러 변수 다항식: Poly({(지수튜플): 계수}), 변수 이름은 표기할 때 준다. 모든 계수는 Fraction.
"""
from fractions import Fraction as F
from common import fs, plain

MINUS = "−"


class Poly:
    def __init__(self, terms=None, nv=1):
        self.nv = nv
        self.t = {}
        for e, c in (terms or {}).items():
            c = F(c)
            if c:
                self.t[tuple(e)] = self.t.get(tuple(e), 0) + c
        self.t = {e: c for e, c in self.t.items() if c}

    @staticmethod
    def const(c, nv=1):
        return Poly({(0,) * nv: c}, nv)

    @staticmethod
    def var(i, nv=1):
        e = [0] * nv; e[i] = 1
        return Poly({tuple(e): 1}, nv)

    @staticmethod
    def from_coeffs(cs):
        """[a_n, ..., a_0] (내림차순) → 한 변수 다항식"""
        n = len(cs) - 1
        return Poly({(n - i,): c for i, c in enumerate(cs)}, 1)

    def _co(self, o):
        return o if isinstance(o, Poly) else Poly.const(o, self.nv)

    def __add__(self, o):
        o = self._co(o); d = dict(self.t)
        for e, c in o.t.items():
            d[e] = d.get(e, 0) + c
        return Poly(d, self.nv)
    __radd__ = __add__

    def __neg__(self):
        return Poly({e: -c for e, c in self.t.items()}, self.nv)

    def __sub__(self, o):
        return self + (-self._co(o))

    def __rsub__(self, o):
        return self._co(o) - self

    def __mul__(self, o):
        o = self._co(o); d = {}
        for e1, c1 in self.t.items():
            for e2, c2 in o.t.items():
                e = tuple(a + b for a, b in zip(e1, e2))
                d[e] = d.get(e, 0) + c1 * c2
        return Poly(d, self.nv)
    __rmul__ = __mul__

    def __pow__(self, n):
        r = Poly.const(1, self.nv)
        for _ in range(n):
            r = r * self
        return r

    def __eq__(self, o):
        return isinstance(o, Poly) and self.t == o.t or (not isinstance(o, Poly) and self.t == Poly.const(o, self.nv).t)

    def __hash__(self):
        return hash(tuple(sorted(self.t.items())))

    def deg(self):
        return max((sum(e) for e in self.t), default=-1)

    def coef(self, *e):
        return self.t.get(tuple(e), F(0))

    def coeffs(self):
        """한 변수: [a_n, ..., a_0]"""
        n = self.deg()
        return [self.t.get((k,), F(0)) for k in range(n, -1, -1)]

    def __call__(self, *vals):
        s = 0
        for e, c in self.t.items():
            v = c
            for x, k in zip(vals, e):
                v = v * x ** k
            s = s + v
        return s

    def compose(self, q):
        """한 변수 f(q(x))"""
        r = Poly.const(0, q.nv)
        for (k,), c in self.t.items():
            r = r + q ** k * c
        return r

    def divmod(self, d):
        """한 변수 나눗셈 → (몫, 나머지)"""
        assert self.nv == 1 and d.nv == 1 and d.t
        r = Poly(dict(self.t)); q = Poly()
        dd, lc = d.deg(), d.t[(d.deg(),)]
        while r.t and r.deg() >= dd:
            k = r.deg(); c = r.t[(k,)] / lc
            m = Poly({(k - dd,): c})
            q = q + m; r = r - m * d
        assert q * d + r == self
        return q, r


X = Poly.var(0)


def lin(a, b):
    """ax + b (한 변수)"""
    return Poly({(1,): a, (0,): b})


def mono(c, e, names, first):
    s = "".join(n + ("" if k == 1 else "^%d" % k) for n, k in zip(names, e) if k)
    neg = c < 0
    a = abs(c)
    if s:
        cs = "" if a == 1 else fs(a)
    else:
        cs = fs(a)
    body = cs + s
    if first:
        return (MINUS if neg else "") + body
    return (" " + MINUS + " " if neg else " + ") + body


def pstr(P, names=("x",), order=None):
    """다항식 표기 — 차수가 높은 것부터(같은 차수는 앞 문자 지수가 큰 것부터). 0이면 '0'."""
    if not P.t:
        return "0"
    keys = sorted(P.t, key=order or (lambda e: (-sum(e),) + tuple(-k for k in e)))
    return "".join(mono(P.t[e], e, names, i == 0) for i, e in enumerate(keys))


def pstr_desc1(P, names):
    """첫 문자에 대한 내림차순(같으면 둘째 문자 내림차순)"""
    return pstr(P, names, order=lambda e: tuple(-k for k in e))


def sgn(c, first=False):
    """+ 3 / − 3 꼴 (계수 붙이기용)"""
    c = F(c)
    if first:
        return (MINUS if c < 0 else "") + fs(abs(c))
    return (" " + MINUS + " " if c < 0 else " + ") + fs(abs(c))


def plus(P, names=("x",)):
    """식 뒤에 더해 붙이기: ' + 3x − 2' / ' − 3x − 2' (부호 겹침 '+ −3' 막기). P 는 Poly 또는 수. 0이면 ''."""
    if not isinstance(P, Poly):
        P = F(P)
        return "" if P == 0 else sgn(P)
    if not P.t:
        return ""
    s = pstr(P, names)
    return " " + MINUS + " " + s[1:] if s.startswith(MINUS) else " + " + s


def par(c):
    """음수만 괄호: 3 / (−3)"""
    c = F(c)
    return "(" + num(c) + ")" if c < 0 else num(c)


def linstr(a, b, v="x"):
    """ax + b"""
    return pstr(Poly({(1,): a, (0,): b}), (v,))


def num(c):
    """수 표기 − 부호"""
    c = F(c)
    return (MINUS if c < 0 else "") + fs(abs(c))


def pnum(c):
    """정답표용: −3, 3/4"""
    c = F(c)
    return (MINUS if c < 0 else "") + plain(abs(c))


# ---------------------------------------------------------------- 복소수 (분수 계수)
class Cx:
    __slots__ = ("re", "im")

    def __init__(self, re=0, im=0):
        self.re, self.im = F(re), F(im)

    def _c(self, o):
        return o if isinstance(o, Cx) else Cx(o, 0)

    def __add__(self, o):
        o = self._c(o); return Cx(self.re + o.re, self.im + o.im)
    __radd__ = __add__

    def __sub__(self, o):
        o = self._c(o); return Cx(self.re - o.re, self.im - o.im)

    def __rsub__(self, o):
        return self._c(o) - self

    def __neg__(self):
        return Cx(-self.re, -self.im)

    def __mul__(self, o):
        o = self._c(o); return Cx(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)
    __rmul__ = __mul__

    def conj(self):
        return Cx(self.re, -self.im)

    def n2(self):
        return self.re ** 2 + self.im ** 2

    def __truediv__(self, o):
        o = self._c(o); d = o.n2(); assert d
        p = self * o.conj()
        return Cx(p.re / d, p.im / d)

    def __rtruediv__(self, o):
        return self._c(o) / self

    def __pow__(self, n):
        r = Cx(1)
        b = self if n >= 0 else Cx(1) / self
        for _ in range(abs(n)):
            r = r * b
        return r

    def __eq__(self, o):
        o = self._c(o); return self.re == o.re and self.im == o.im

    def __hash__(self):
        return hash((self.re, self.im))

    def __lt__(self, o):
        return (self.re, self.im) < (o.re, o.im)


I = Cx(0, 1)


def cstr(z, frac=fs):
    """a + bi 표기 (a, b 분수 가능)"""
    a, b = z.re, z.im
    def f(v):
        return frac(abs(v))
    if b == 0:
        return (MINUS if a < 0 else "") + f(a)
    bs = ("" if abs(b) == 1 else f(b)) + "i"
    if a == 0:
        return (MINUS if b < 0 else "") + bs
    return (MINUS if a < 0 else "") + f(a) + (" − " if b < 0 else " + ") + bs


def cplain(z):
    return cstr(z, frac=plain)


def rad(n):
    """√n 을 k√{m} 꼴로 (n ≥ 0 정수)"""
    from math import isqrt
    assert n >= 0
    k, m = 1, n
    for d in range(2, isqrt(n) + 1):
        while m % (d * d) == 0:
            m //= d * d; k *= d
    if m == 1:
        return str(k)
    return ("" if k == 1 else str(k)) + "√{%d}" % m


# ---------------------------------------------------------------- 조사(을/를, 이/가 …) 맞추기
import re as _re
_SUBD = {c: str(i) for i, c in enumerate("₀₁₂₃₄₅₆₇₈₉")}
_PAIRS = {"을": ("을", "를"), "를": ("을", "를"), "은": ("은", "는"), "는": ("은", "는"), "이": ("이", "가"), "가": ("이", "가"),
          "과": ("과", "와"), "와": ("과", "와"), "으로": ("으로", "로"), "로": ("으로", "로")}


def _sound(s):
    """식의 마지막 읽는 소리: 'none'(받침 없음), 'l'(ㄹ 받침), 'other'(그 밖의 받침)"""
    s = s.rstrip()
    if not s:
        return "none"
    if s.endswith("]]"):
        i = s.rfind("[[")
        inner = s[i + 2:-2]
        return _sound(inner.split("/")[0])          # b분의 a → a로 끝남
    if _re.search(r"\^(\(.*\)|-?\d+|[a-z])$", s):
        return "other"                              # 제곱
    if s[-1] in ")}":
        return _sound(s[:-1])
    c = _SUBD.get(s[-1], s[-1])
    if c.isdigit():
        m = _re.search(r"(\d+)$", s.translate(str.maketrans(_SUBD)))
        d = m.group(1)
        if len(d) > 1 and d.endswith("0"):
            return "other"                          # 십, 백, 천, 만
        return {"0": "other", "1": "l", "3": "other", "6": "other", "7": "l", "8": "l"}.get(d[-1], "none")
    if c in "lrLR":
        return "l"
    if c in "mnMN":
        return "other"
    return "none"


def fix_josa(t):
    def rep(m):
        pre, j = m.group(1), m.group(2)
        snd = _sound(t[:m.start(2)])
        a, b = _PAIRS[j]
        if j in ("으로", "로"):
            return pre + (a if snd == "other" else b)
        return pre + (a if snd != "none" else b)
    t = _re.sub(r"([0-9A-Za-z)\]}₀-₉])(으로|을|를|은|는|과|와|로|이|가)(?=[\s,.?!:]|$)", rep, t)

    def rep2(m):
        snd = _sound(t2[:m.start(2)])
        return m.group(1) + ("이라" if snd != "none" else "라")
    t2 = t
    return _re.sub(r"([0-9A-Za-z)\]}₀-₉])(이라|라)(?=\s)", rep2, t2)


def J(g):
    """생성기 감싸기: 문장 속 조사를 식에 맞게 고친다(정답 칸은 그대로)."""
    def walk(o, key=None):
        if key in ("answer", "accept"):
            return o
        if isinstance(o, str):
            return fix_josa(o)
        if isinstance(o, list):
            return [walk(x) for x in o]
        if isinstance(o, dict):
            return {k: walk(v, k) for k, v in o.items()}
        return o

    def w(r):
        return walk(g(r))
    w.__name__ = g.__name__
    return w
