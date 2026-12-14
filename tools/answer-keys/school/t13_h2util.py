"""출제팀 13 (공통수학2 도형의 방정식) 생성기들이 같이 쓰는 표기 도구. common.py 를 건드리지 않으려고 따로 둔다."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

PYV = [(3, 4), (4, 3), (5, 0), (0, 5), (-3, 4), (-4, 3), (3, -4), (4, -3), (-3, -4), (-4, -3), (-5, 0), (0, -5),
       (6, 8), (8, 6), (-6, 8), (8, -6), (5, 12), (12, 5), (-5, 12), (12, -5), (6, -8), (-8, 6)]


def isq(n):
    return n >= 0 and isqrt(n) ** 2 == n


def sqparts(n):
    """√n = a√b (n 양의 정수)"""
    a, b, k = 1, n, 2
    while k * k <= b:
        while b % (k * k) == 0:
            b //= k * k; a *= k
        k += 1
    return a, b


def _sq(s, style):
    s = F(s)
    assert s >= 0
    if s == 0:
        return "0"
    p, q = s.numerator, s.denominator
    a, b = sqparts(p * q)            # √(p/q) = √(pq)/q
    g = gcd(a, q); a //= g; den = q // g
    if b == 1:
        return fs(F(a, den)) if style == "fs" else plain(F(a, den))
    if style == "fs":
        num = ("" if a == 1 else str(a)) + "√{%d}" % b
        return num if den == 1 else "[[%s/%d]]" % (num, den)
    num = ("" if a == 1 else str(a)) + "√%d" % b
    return num if den == 1 else "%s/%d" % (num, den)


def sqf(s):
    """제곱값 s → √s 시험지 표기 (예: 8 → 2√{2})"""
    return _sq(s, "fs")


def sqp(s):
    """제곱값 s → √s 정답표 표기 (예: 8 → 2√2)"""
    return _sq(s, "plain")


def lin(terms, rhs="0", style="fs"):
    """[(계수, 문자)] → '2x - 3y + 1 = 0'. rhs=None 이면 등호 없이."""
    f = fs if style == "fs" else plain
    out = ""
    for c, v in terms:
        c = F(c)
        if c == 0:
            continue
        a = abs(c)
        cs = "" if (a == 1 and v) else f(a)
        if v and style != "fs" and a.denominator != 1:
            cs = "(" + cs + ")"                      # 정답표: (12/5)x
        body = cs + v
        if not out:
            out = ("-" if c < 0 else "") + body
        else:
            out += (" - " if c < 0 else " + ") + body
    out = out or "0"
    return out if rhs is None else out + " = " + rhs


def yeq(m, n, style="fs"):
    return "y = " + lin([(m, "x"), (n, "")], None, style)


def pt(x, y):
    return "(%s, %s)" % (fs(x), fs(y))


def ptp(x, y):
    return "(%s, %s)" % (plain(x), plain(y))


def P(name, x, y):
    return "%s(%s, %s)" % (name, fs(x), fs(y))


def circ_eq(h, k, rr, style="fs"):
    """(x - h)^2 + (y - k)^2 = rr"""
    f = fs if style == "fs" else plain
    def part(v, c):
        c = F(c)
        if c == 0:
            return v + "^2"
        return "(%s %s %s)^2" % (v, "-" if c > 0 else "+", f(abs(c)))
    return "%s + %s = %s" % (part("x", h), part("y", k), f(rr))


def gen_circ(h, k, rr, style="fs"):
    """(x-h)^2+(y-k)^2=rr 을 x^2 + y^2 + Ax + By + C = 0 꼴로"""
    A, B, C = -2 * F(h), -2 * F(k), F(h) ** 2 + F(k) ** 2 - F(rr)
    return "x^2 + y^2" + "".join((" - " if c < 0 else " + ") + ((plain if style != "fs" else fs)(abs(c)) if (abs(c) != 1 or not v) else "") + v
                                  for c, v in ((A, "x"), (B, "y"), (C, "")) if c != 0) + " = 0", (A, B, C)


def dist2(A, B):
    return (F(A[0]) - B[0]) ** 2 + (F(A[1]) - B[1]) ** 2


def lline(A, B):
    """두 점을 지나는 직선 ax + by + c = 0 (정수, 서로소, a>0 또는 a=0,b>0)"""
    a = B[1] - A[1]; b = A[0] - B[0]; c = -(a * A[0] + b * A[1])
    a, b, c = F(a), F(b), F(c)
    L = 1
    for t in (a, b, c):
        L = L * t.denominator // gcd(L, t.denominator)
    a, b, c = int(a * L), int(b * L), int(c * L)
    g = gcd(gcd(abs(a), abs(b)), abs(c)) or 1
    a, b, c = a // g, b // g, c // g
    if a < 0 or (a == 0 and b < 0):
        a, b, c = -a, -b, -c
    return a, b, c


def area2(A, B, C):
    """넓이의 2배 (부호 없음)"""
    return abs((F(B[0]) - A[0]) * (F(C[1]) - A[1]) - (F(C[0]) - A[0]) * (F(B[1]) - A[1]))


def svg_wrap(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" font-family="serif">%s</svg>'
            % (w, h, w, h, body))


# ------------------------------------------------------------------ 조사(이/가, 을/를 …) 자동 맞춤
import re as _re
_BAT = {"0": 1, "1": 2, "2": 0, "3": 1, "4": 0, "5": 0, "6": 1, "7": 2, "8": 2, "9": 0}   # 0 받침 없음, 1 받침, 2 ㄹ받침


def _batchim(s):
    """수식 끝을 읽었을 때 받침: 0 없음 / 1 있음 / 2 ㄹ"""
    s = s.rstrip()
    while s.endswith(")"):
        s = s[:-1].rstrip()
    if s.endswith("]]"):
        i = s.rfind("[[")
        inner = s[i + 2:-2]
        return _batchim(inner.split("/")[0])            # b분의 a → a 로 끝남
    if s.endswith("}"):
        i = s.rfind("{")
        return _batchim(s[i + 1:-1])
    if _re.search(r"\^\(?\d+\)?$", s):
        return 1                                         # 제곱
    m = _re.search(r"(\d+)$", s)
    if m:
        d = m.group(1)
        if d.endswith("0"):
            return 1                                     # 영·십·백·천
        return _BAT[d[-1]]
    if s.endswith("'"):
        return 1                                         # 프라임
    c = s[-1:]
    if c in "lr":
        return 2
    if c in "mnLMNR":
        return 1 if c not in "LR" else 2
    return 0


_PAIR = {"이": ("이", "가"), "가": ("이", "가"), "을": ("을", "를"), "를": ("을", "를"), "은": ("은", "는"), "는": ("은", "는"),
         "와": ("과", "와"), "과": ("과", "와"), "으로": ("으로", "로"), "로": ("으로", "로")}
_JRE = _re.compile(r"(?<=[0-9A-Za-z)\]}'αβ])(으로|이|가|을|를|은|는|와|과|로)(?=부터|[\s,.?]|$)")


def fix_josa(text):
    if not isinstance(text, str):
        return text
    out, last = [], 0
    for m in _JRE.finditer(text):
        b = _batchim(text[:m.start()])
        p = m.group(1)
        yes, no = _PAIR[p]
        if p in ("으로", "로"):
            new = "으로" if b == 1 else "로"
        else:
            new = yes if b else no
        out.append(text[last:m.start()]); out.append(new); last = m.end()
    out.append(text[last:])
    return "".join(out)


_SG = [(_re.compile(r"(?<=[\s(])[−-] -(?=\d)"), "+ "),        # x − -5 → x + 5
       (_re.compile(r"(?<=[\s(])\+ -(?=\d)"), "- "),          # + -12 → - 12
       (_re.compile(r"×-(\d+(?:/\d+)?)"), r"×(-\1)"),          # 2×-7 → 2×(-7)
       (_re.compile(r"([−-]) \((\d+(?:/\d+)?)\)"), r"\1 \2"),  # x − (3) → x − 3
       (_re.compile(r"(?<![\d/.])(?<=[\s(])1(?=[a-z]\b)"), ""),  # − 1k → − k
       (_re.compile(r"(?<=[(\s])1\((?=[xy] )"), "("),             # 1(x − 4) → (x − 4)
       (_re.compile(r" [+−-] 0(?=[a-z]\b)"), ""),                  # 2a^2 − 0a − 18 → 2a^2 − 18
       (_re.compile(r"\((\w) [+−-] 0\)"), r"\1"),                  # (k + 0)^2 → k^2
       (_re.compile(r"\|0 \+ "), "|"),                              # |0 + k| → |k|
       (_re.compile(r" \+ 0(?= [+−=-])"), "")]                      # (5 + 0 + a) → (5 + a), … + 0 = 0 → … = 0             # 1(x − 4) → (x − 4)


def tidy(text):
    """정답표·풀이(교사용) 수식의 '− -5', '+ -3', '2×-7' 같은 표기를 다듬는다. 학생 문제(prompt)에는 쓰지 않는다."""
    if not isinstance(text, str):
        return text
    for rx, rp in _SG:
        text = rx.sub(rp, text)
    return text


def fix_item(it):
    if "prompt" in it:
        it["prompt"] = fix_josa(it["prompt"])
    for k in ("why", "model"):
        if k in it:
            it[k] = fix_josa(tidy(it[k]))
    if "rubric" in it:
        for x in it["rubric"]:
            x["text"] = fix_josa(tidy(x["text"]))
    if "keyPoints" in it:
        it["keyPoints"] = [fix_josa(tidy(x)) for x in it["keyPoints"]]
    if "box" in it:
        it["box"]["lines"] = [fix_josa(x) for x in it["box"]["lines"]]
    return it


def josa_all(gens):
    def w(g):
        def h(r):
            return fix_item(g(r))
        h.__name__ = g.__name__
        return h
    return [w(g) for g in gens]


# ------------------------------------------------------------------ 정답 번호 고르게 (①~⑤)
def mcb(r, ans, wrong, fmt=None, lo=None, hi=None):
    """common.mc 앞단: 정답이 ①~⑤ 중 어느 자리에 올지 고르게 섞는다(보기는 작은 값부터 정렬되므로
    정답보다 작은 오답 k개, 큰 오답 4−k개를 고른다). 모자라면 정답 근처 값으로 채운다. 실제 검사·정렬은 mc()."""
    num = isinstance(ans, (int, F))
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi) if isinstance(v, (int, F)) else True
    fm = fmt or (fs if num else str)
    seen, cands = {ans}, []
    shown = {fm(ans)}
    for w in wrong:
        if w is None or w in seen or not ok(w):
            continue
        try:
            w < ans
        except TypeError:
            continue
        if fm(w) in shown:
            continue
        seen.add(w); shown.add(fm(w)); cands.append(w)
    below = [w for w in cands if w < ans]
    above = [w for w in cands if w > ans]
    if num:
        step = F(1, F(ans).denominator) if F(ans).denominator > 1 else 1
        for kk in range(1, 60):
            for c, lst in ((ans - kk * step, below), (ans + kk * step, above)):
                if isinstance(ans, int) and F(c).denominator == 1:
                    c = int(c)
                if c not in seen and ok(c) and fm(c) not in shown and len(lst) < 8:
                    seen.add(c); shown.add(fm(c)); lst.append(c)
    feas = [k for k in range(5) if k <= len(below) and 4 - k <= len(above)]
    assert feas, ("보기 부족", ans, wrong)
    k = r.choice(feas)
    picks = below[:k] + above[:4 - k]
    return mc(r, ans, picks, fmt=fmt, lo=lo, hi=hi)
