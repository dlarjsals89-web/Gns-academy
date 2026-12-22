#!/usr/bin/env python3
"""공통수학2 「유리함수」(h2-ratfn, 3차 — 좁아진 범위) · 「무리함수」(h2-irrfn, 새 단원) 생성기 공통 도구 (2층 문제 검수팀 공통2-함수팀, 2026-12-23).
gen_h2-ratfn.py(옛 '유리함수와 무리함수')의 도구(정답 번호 고르게 놓는 mc · 식 표기 pf/xp/rat/kfr · 사분면 판정 · 조사 고침 J)를 그대로 옮기고,
fresh(한 장에 같은 문제 두 번 금지) · acc(정답 표기 여러 가지) · 근호 표기(sq) · 다항식 표기(pstr)를 더했다."""
import math
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

_mc_common = mc


def _zpos(r):
    """정답 자리(0~4): 회차마다 0~4를 섞은 묶음에서 차례로 꺼낸다 → 한 회차 안에서도, 20회 전체로도 ①~⑤가 고르게 나온다."""
    deck = getattr(r, "_zdeck", None)
    if not deck:
        deck = [0, 1, 2, 3, 4]
        r.shuffle(deck)
        r._zdeck = deck
    return deck.pop()


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None, pad=True, padok=None, step=None):
    isnum = lambda v: isinstance(v, (int, F)) and not isinstance(v, bool)
    wrong = list(wrong)
    if not isnum(ans) or keep_order:
        return _mc_common(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
    rng = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    given = list(dict.fromkeys(w for w in wrong if isnum(w) and w != ans and rng(w)))
    lows, highs = [w for w in given if w < ans], [w for w in given if w > ans]
    if pad:
        allint = all(F(w).denominator == 1 for w in given + [ans])
        allpos = ans > 0 and all(w > 0 for w in given)
        nonneg = ans >= 0 and all(w >= 0 for w in given)
        if step is None:
            step = min([abs(w - ans) for w in given] or [1])
            if allint:
                step = max(1, int(step))
        for k in range(1, 9):
            for c in (ans - step * k, ans + step * k):
                if allint:
                    c = int(c)
                if c in lows or c in highs or not rng(c):
                    continue
                if padok is not None:
                    if not padok(c):
                        continue
                elif (allpos and c <= 0) or (nonneg and c < 0):
                    continue
                (lows if c < ans else highs).append(c)
    t = _zpos(r)
    t = max(4 - len(highs), min(t, len(lows)))
    assert 0 <= t <= len(lows) and 4 - t <= len(highs), ("오답 후보 부족", ans, wrong)
    return _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=fmt, lo=lo, hi=hi)


def mc_pos(r, ans, wrong, fmt=str):
    """문자열(식·문장) 보기: 정답을 r 로 고른 자리에 둔다. 오답은 준 순서대로 4개."""
    opts = []
    for w in wrong:
        if w != ans and w not in opts and len(opts) < 4:
            opts.append(w)
    assert len(opts) == 4, ("보기 부족", ans, wrong)
    opts.insert(_zpos(r), ans)
    shown = [fmt(o) for o in opts]
    assert len(set(shown)) == 5
    return shown, str(opts.index(ans) + 1)


def pick_sets(r, key, allsets):
    """<보기> 조합 보기(ㄱ / ㄴ / ㄱ, ㄴ …): 순서는 관례대로 두되, 정답 자리가 고르게 되도록 함께 실을 오답 4개를 고른다."""
    i = allsets.index(key)
    before, after = allsets[:i], allsets[i + 1:]
    t = _zpos(r)
    t = max(4 - len(after), min(t, len(before)))
    opts = sorted(r.sample(before, t) + [key] + r.sample(after, 4 - t), key=allsets.index)
    return opts, str(opts.index(key) + 1)


M = "−"


def pf(terms):
    out = ""
    for c, m in terms:
        c = F(c)
        if c == 0:
            continue
        a = abs(c)
        body = fs(a) if m == "" else ("" if a == 1 else fs(a)) + m
        if not out:
            out = (M if c < 0 else "") + body
        else:
            out += (" %s " % M if c < 0 else " + ") + body
    return out or "0"


def num(x):
    x = F(x)
    return (M + plain(-x)) if x < 0 else plain(x)


def nfs(x):
    x = F(x)
    return (M + fs(-x)) if x < 0 else fs(x)


def xp(p):
    """x − p 꼴"""
    return pf([(1, "x"), (-p, "")])


def rat(a, b, c):
    """(ax + b)/(x + c) 표기"""
    return "[[%s/%s]]" % (pf([(a, "x"), (b, "")]), pf([(1, "x"), (c, "")]))


def kfr(K, den):
    """K/den 분수 표기 — 음수면 앞에 −"""
    return "[[%d/%s]]" % (K, den) if K > 0 else "%s[[%d/%s]]" % (M, -K, den)


def plus(v):
    v = F(v)
    return "" if v == 0 else (" + %s" % fs(v) if v > 0 else " %s %s" % (M, fs(-v)))


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def quadrants(a, b, c):
    """y = (ax+b)/(x+c) 가 지나는 사분면 — 부호가 바뀌는 점(0, 점근선, x절편) 사이마다 대표점으로 정확히 판정"""
    crit = {F(0), F(-c)}
    if a != 0:
        crit.add(F(-b, a))
    cs = sorted(crit)
    tests = [cs[0] - 1, cs[-1] + 1] + [(cs[i] + cs[i + 1]) / 2 for i in range(len(cs) - 1)]
    out = set()
    for x in tests:
        if x == -c:
            continue
        y = (a * x + b) / (x + c)
        if x == 0 or y == 0:
            continue
        out.add(1 if x > 0 and y > 0 else 2 if x < 0 < y else 3 if x < 0 and y < 0 else 4)
    return out


import re as _re
_BAT = set("013678")           # 받침이 있는 숫자 읽기(영·일·삼·육·칠·팔)
_RIEUL = set("178")            # ㄹ 받침(일·칠·팔) → '으로'가 아니라 '로'
_COND = _re.compile(r"[≥≤≠<>]")


def _tail(s):
    """s 끝을 소리 내어 읽을 때의 (받침 있음, ㄹ받침) — 모르면 None.
    분수 [[a/b]]·a/b 는 분자, 괄호·집합은 안의 마지막, 지수 ^2 는 '제곱', (x ≥ 0) 같은 조건 괄호는 건너뛴다."""
    s = s.rstrip()
    if not s:
        return None
    if s.endswith("]]"):
        m = _re.search(r"\[\[([^\]]*?)/([^\]]*)\]\]$", s)
        if m:
            return _tail(m.group(1))
    if _re.search(r"\^(\([^()]*\)|−?-?\d+|[a-z])$", s):
        return (True, False)
    c = s[-1]
    if c in ")}":
        depth = 0
        for i in range(len(s) - 1, -1, -1):
            if s[i] in ")}":
                depth += 1
            elif s[i] in "({":
                depth -= 1
                if depth == 0:
                    inner = s[i + 1:-1]
                    if c == ")" and i > 0 and s[i - 1] == " " and _COND.search(inner):
                        return _tail(s[:i])          # 'x = t (t ≥ 0)로' → t 로 읽음
                    return _tail(inner) if inner.strip() else None
        return None
    m = _re.search(r"(\d+)/(\d+)$", s)
    if m:
        return _tail(m.group(1))
    if c.isdigit():
        return (c in _BAT, c in _RIEUL)
    if c == "∅":
        return (True, False)
    return None


_JP = _re.compile(r"(?<=[0-9\)\}\]∅])(으로|을|를|은|는|과|와|가|로)(?=[\s,.)]|$)")


def _josa(s):
    out, last = [], 0
    for m in _JP.finditer(s):
        t = _tail(s[:m.start()])
        if t is None:
            continue
        bat, rie = t
        j = m.group(1)
        if j in ("으로", "로"):
            new = "로" if (not bat or rie) else "으로"
        elif j == "가":
            new = "이" if bat else "가"       # '이'는 서술격(이다·이면)과 겹치므로 '가'만 고친다
        else:
            pair = {"을": "을를", "를": "을를", "은": "은는", "는": "은는", "과": "과와", "와": "과와"}[j]
            new = pair[0] if bat else pair[1]
        out.append(s[last:m.start()]); out.append(new); last = m.end()
    out.append(s[last:])
    return "".join(out)


def _fix(o):
    if isinstance(o, str):
        return _josa(o)
    if isinstance(o, list):
        return [_fix(x) for x in o]
    if isinstance(o, dict):
        return {k: (_fix(v) if k != "figure" else v) for k, v in o.items()}
    return o


def J(g):
    return lambda r: _fix(g(r))



# ---------------------------------------------------------------- ①② 용 추가 도구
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


def acc(x):
    """수 정답의 인정 표기: 3/8, [[3/8]], −3/8, -3/8 …"""
    x = F(x)
    p = plain(x)
    out = [p, fs(x), p.replace("-", "−"), fs(x).replace("-", "−")]
    return list(dict.fromkeys(out))


def out(label, v):
    """수 하나가 정답인 연산 문항"""
    return dict(label=label, answer=num(v), accept=acc(v))


def variants(*ss):
    """식·범위 정답의 인정 표기: 띄어쓰기 없는 꼴, − 대신 -, [[a/b]] 대신 a/b"""
    res = []
    for s in ss:
        wrap = lambda t: t if _re.fullmatch(r"[−-]?[0-9a-z^√{}]+", t) else "(%s)" % t
        flat = _re.sub(r"\[\[([^\]]*?)/([^\]]*)\]\]", lambda m: "%s/%s" % (wrap(m.group(1)), wrap(m.group(2))), s)
        for t in (s, s.replace(" ", ""), flat, flat.replace(" ", ""), flat.replace("−", "-"), flat.replace("−", "-").replace(" ", "")):
            if t not in res:
                res.append(t)
    return res


def pstr(c, v="x"):
    """다항식 표기 — 계수는 낮은 차수 → 높은 차수"""
    return pf([(c[i], "" if i == 0 else v if i == 1 else "%s^%d" % (v, i)) for i in range(len(c) - 1, -1, -1)])


def pev(c, x):
    s = F(0)
    for a in reversed(c):
        s = s * x + a
    return s


def pmul(a, b):
    res = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            res[i + j] += x * y
    return res


def sq(inner):
    return "√{%s}" % inner


def sqax(a, b, v="x"):
    """√{ax + b}"""
    return sq(pf([(a, v), (b, "")]))


def sgn(v):
    """식 뒤에 붙는 ' + 3' / ' − 3' / ''"""
    return plus(v)


def quad_of(x, y):
    return 1 if x > 0 and y > 0 else 2 if x < 0 < y else 3 if x < 0 and y < 0 else 4 if x > 0 > y else 0


def jo(s, a, b):
    """수식 뒤 조사 한 개 고르기: jo('x = 3', '를', '을') — J 가 못 고치는 자리(문자 뒤 등)에만 쓴다"""
    t = _tail(s)
    return s + (b if (t and t[0]) else a)


def has_root(A, B, C, lo, hi):
    """A t^2 + B t + C = 0 이 lo ≤ t ≤ hi 에서 실근을 갖는가 (Fraction 정확 계산)"""
    A, B, C, lo, hi = F(A), F(B), F(C), F(lo), F(hi)
    g = lambda t: A * t * t + B * t + C
    if g(lo) == 0 or g(hi) == 0 or (g(lo) > 0) != (g(hi) > 0):
        return True
    if A == 0:
        return False
    tv = -B / (2 * A)
    if lo < tv < hi and (g(tv) == 0 or (g(tv) > 0) != (g(lo) > 0)):
        return True
    return False
