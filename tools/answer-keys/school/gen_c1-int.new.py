#!/usr/bin/env python3
"""미적1-08 「정적분」(c1-int, 2차 — 새 범위) ③ 응용·심화 — 학교 시험형 20회분 생성기 (2층 문제 검수팀 미적1-2팀, 2026-12-22).
범위: 정적분의 뜻·성질, 미적분의 기본정리, 정적분으로 정의된 함수. 부정적분 자체(c1-indef)·넓이 활용(c1-intapp)은 넣지 않는다.
옛 gen_c1-int.py 에서 부정적분 문항(1·3·14번)을 빼고 정적분의 성질·구간별 함수의 정적분 문항으로 바꿨다. 나머지는 범위 안이라 그대로 쓴다.
정답은 다항식 적분(Fraction)으로 구하고, 정적분 값은 심프슨 수치적분·실제 함수 대입으로 한 번 더 확인한다.
표기: 정적분 ∫_{0}^{2} f(x)dx (인쇄기가 아래끝·위끝을 ∫ 옆에 쌓아 그린다)."""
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

META = dict(unit="c1-int", tag="미적1-08", title="정적분", grade="미적분1")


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
def mnum(v):
    """문장 속 수: 음수는 − 기호"""
    return fs(v).replace("-", "−")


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
    """정적분 기호: ∫_{아래끝}^{위끝}"""
    return "∫_{%s}^{%s}" % (str(a).replace("-", "−"), str(b).replace("-", "−"))      # 인쇄기가 아래끝·위끝을 ∫ 옆에 쌓아 그린다


def at(s):
    """정답 칸·모범답안용: [[1/2]]x → (1/2)x, [[5/2]] → 5/2"""
    import re
    s = re.sub(r"\[\[(\d+)/(\d+)\]\](?=[a-z(])", r"(\1/\2)", s)
    return re.sub(r"\[\[(\d+)/(\d+)\]\]", r"\1/\2", s)


def LX(a, v="x"):
    return "lim_{%s→%s}" % (v, str(a).replace("-", "−"))


def defint(c, a, b):
    G = itg(c)
    return ev(G, b) - ev(G, a)


def itg(c): return [F(0)] + [F(c[i]) / (i + 1) for i in range(len(c))]


def simpson(fn, a, b, n=600):
    a, b = float(a), float(b)
    h = (b - a) / n
    s = fn(a) + fn(b) + sum((4 if i % 2 else 2) * fn(a + i * h) for i in range(1, n))
    return s * h / 3


def fl(c):
    return lambda x: sum(float(k) * x ** i for i, k in enumerate(c))


def solve(A, b):
    A = [list(map(F, row)) + [F(v)] for row, v in zip(A, b)]
    n = len(A)
    for i in range(n):
        piv = next(j for j in range(i, n) if A[j][i] != 0)
        A[i], A[piv] = A[piv], A[i]
        for j in range(n):
            if j != i and A[j][i] != 0:
                k = A[j][i] / A[i][i]
                A[j] = [x - k * y for x, y in zip(A[j], A[i])]
    return [A[i][n] / A[i][i] for i in range(n)]


# ---------------------------------------------------------------- 선택형
def q2(r):
    while True:
        g = P(r.randint(-4, 4), r.randint(-4, 4), r.choice([-3, -1, 1, 2, 3]))
        a, b = sorted(r.sample(range(-2, 4), 2))
        ans = defint(g, a, b)
        if ans != 0:
            break
    assert abs(simpson(fl(g), a, b) - float(ans)) < 1e-6
    G = itg(g)
    ch, an = mc(r, ans, [ev(G, b) + ev(G, a), -ans, ev(g, b) - ev(g, a), ev(G, b), ans + 1])
    return dict(type="mc", prompt="%s (%s)dx의 값은?" % (I(a, b), pstr(g)), choices=ch, answer=an,
                why="[%s]를 %d부터 %d까지: %s − (%s) = %s." % (pstr(G), a, b, plain(ev(G, b)), plain(ev(G, a)), plain(ans)), topic="정적분의 계산", level="하")


def q4(r):
    if r.random() < 0.5:
        while True:
            g = P(r.randint(-3, 3), r.randint(-4, 4), r.choice([-3, 3, 6]))
            a, m, b = sorted(r.sample(range(-2, 5), 3))
            ans = defint(g, a, b)
            if ans != 0:
                break
        assert defint(g, a, m) + defint(g, m, b) == ans
        prompt = "%s (%s)dx + %s (%s)dx의 값은?" % (I(a, m), pstr(g), I(m, b), pstr(g))
        why = "적분 구간을 합치면 %s (%s)dx = %s." % (I(a, b), pstr(g), plain(ans))
        wrong = [defint(g, a, m) - defint(g, m, b), defint(g, a, m), -ans, defint(g, m, b), ans + 2]
    else:
        while True:
            big = P(r.randint(-3, 3), 0, r.randint(-3, 3), r.choice([4, -4, 8]))
            d = P(r.randint(-3, 3), r.choice([-2, 2, 4, 6]))
            a, b = sorted(r.sample(range(-1, 4), 2))
            f1 = add(big, d)
            ans = defint(d, a, b)
            if ans != 0:
                break
        assert defint(f1, a, b) - defint(big, a, b) == ans
        prompt = "%s (%s)dx − %s (%s)dx의 값은?" % (I(a, b), pstr(f1), I(a, b), pstr(big))
        why = "같은 구간이므로 한 번에: %s (%s)dx = %s." % (I(a, b), pstr(d), plain(ans))
        wrong = [defint(f1, a, b) + defint(big, a, b), -ans, ans + defint(big, a, b), ev(itg(d), b), ans + 1]
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="정적분의 성질", level="하")


def q5(r):
    kind = r.choice(["x2-cx", "x-c", "x2-c2"])
    if kind == "x2-cx":
        c = r.choice([1, 2, 3, 4]); a, b = r.choice([0, 0, -1]), r.choice([c + 1, c + 2])
        g = P(0, -c, 1); txt = "|x^2 − %sx|" % ("" if c == 1 else c)
    elif kind == "x-c":
        c = r.choice([1, 2, 3]); a, b = r.choice([-2, -1, 0]), r.choice([c + 1, c + 2, c + 3])
        g = P(-c, 1); txt = "|x − %d|" % c
    else:
        c = r.choice([1, 2]); a, b = 0, r.choice([c + 1, c + 2])
        g = P(-c * c, 0, 1); txt = "|x^2 − %d|" % (c * c)
    pts = sorted({F(a), F(c), F(b)} | {x for x in (F(0), F(-c)) if a < x < b and ev(g, x) == 0})      # 부호가 바뀌는 점마다 나눈다
    ans = sum(abs(defint(g, pts[i], pts[i + 1])) for i in range(len(pts) - 1))
    assert abs(simpson(lambda x: abs(fl(g)(x)), a, b, 3000) - float(ans)) < 1e-4
    ch, an = mc(r, ans, [abs(defint(g, a, b)), defint(g, a, b), defint(g, c, b) - defint(g, a, c) + 1, 2 * ans, ans - 1], lo=0)
    return dict(type="mc", prompt="%s %sdx의 값은?" % (I(a, b), txt), choices=ch, answer=an,
                why="x = %s에서 구간을 나누어 절댓값을 풀면 %s = %s." % (", ".join(plain(x) for x in pts[1:-1]), " + ".join(plain(abs(defint(g, pts[i], pts[i + 1]))) for i in range(len(pts) - 1)), plain(ans)), topic="절댓값이 있는 함수의 정적분", level="중")


def q6(r):
    while True:
        g = P(r.randint(-4, 4), r.randint(-5, 5), r.choice([-3, 3, 6, 9]), r.choice([-4, -2, 2, 4]), r.choice([0, 5, -5]))
        a = r.choice([1, 2])
        ans = defint(g, -a, a)
        ev_part = [g[i] if i % 2 == 0 else F(0) for i in range(len(g))]
        if ans != 0:
            break
    assert ans == 2 * defint(ev_part, 0, a) and abs(simpson(fl(g), -a, a) - float(ans)) < 1e-6
    ch, an = mc(r, ans, [defint(ev_part, 0, a), 2 * defint(g, 0, a), 2 * defint([g[i] if i % 2 else F(0) for i in range(len(g))], 0, a), F(0) if ans else F(1), -ans])
    return dict(type="mc", prompt="%s (%s)dx의 값은?" % (I(-a, a), pstr(g)), choices=ch, answer=an,
                why="홀수 차수 항은 −%d부터 %d까지의 적분이 0이므로 2%s (%s)dx = %s." % (a, a, I(0, a), pstr(ev_part), plain(ans)), topic="우함수·기함수의 정적분", level="중")


def q7(r):
    while True:
        p = r.choice([1, 2, -1, -2])
        B = p * r.randint(-3, 3)
        a = -p - F(B, p)
        G = P(0, B, a, 1)
        c = r.choice([0, 1, 2, -1, 3])
        if ev(G, p) == 0 and a != 0 and a.denominator == 1:
            f = der(G)
            ans = ev(f, c)
            if ans not in (0,):
                break
    ch, an = mc(r, ans, [ev(der(P(0, B, 0, 1)), c), ev(G, c), -ans, ev(der(P(0, B, -a, 1)), c), ans + 2])
    Bs = lc((1, "x^3"), (1, "ax^2"), (B, "x"))[len("x^3 + ax^2"):]
    return dict(type="mc", prompt="다항함수 f(x)가 모든 실수 x에 대하여 %s f(t)dt = x^3 + ax^2%s일 때, f(%d)의 값은? (단, a는 상수이다.)" % (I(p, "x"), Bs, c),
                choices=ch, answer=an,
                why="x = %d일 때 좌변은 0이므로 0 = %s에서 a = %s. 양변을 미분하면 f(x) = %s, f(%d) = %s." % (p, lc((ev(P(0, B, 0, 1), p), ""), (p * p, "a")), plain(a), pstr(f), c, plain(ans)),
                topic="정적분으로 정의된 함수", level="중")


def q8(r):
    while True:
        kind = r.choice(["상수", "x"])
        p, q = r.choice([-3, -2, -1, 1, 2, 3]), r.randint(-4, 4)
        m = r.choice([1, 2, 3])
        if kind == "상수":
            if m == 1:
                continue
            # f(x) = px^2 + qx + k, k = ∫0^m f
            k = (F(p * m ** 3, 3) + F(q * m * m, 2)) / (1 - m)
            f = P(k, q, p)
            assert defint(f, 0, m) == k
            txt = "f(x) = %s + %s f(t)dt" % (pstr(P(0, q, p)), I(0, m))
            eqk = "k = %s (%s)dt = %s" % (I(0, m), lc((p, "t^2"), (q, "t"), (1, "k")), lc((F(p * m ** 3, 3) + F(q * m * m, 2), ""), (m, "k")))
            fk = lc((p, "x^2"), (q, "x"), (1, "k"))
        else:
            # f(x) = px^2 + q + x·k, k = ∫0^m f(t)dt
            if F(m * m, 2) == 1:
                continue
            k = (F(p * m ** 3, 3) + q * m) / (1 - F(m * m, 2))
            f = P(q, k, p)
            assert defint(f, 0, m) == k
            txt = "f(x) = %s + x%s f(t)dt" % (pstr(P(q, 0, p)), I(0, m))
            eqk = "k = %s (%s)dt = %s" % (I(0, m), lc((p, "t^2"), (1, "kt"), (q, "")), lc((F(p * m ** 3, 3) + q * m, ""), (F(m * m, 2), "k")))
            fk = lc((p, "x^2"), (1, "kx"), (q, ""))
        t = r.choice([1, 2, -1])
        ans = ev(f, t)
        if k != 0 and ans != 0 and k.denominator <= 3:
            break
    wrongk = [ev(P(0, q, p) if kind == "상수" else P(q, 0, p), t), ans + k, ans - 2 * k, -ans, k]
    ch, an = mc(r, ans, wrongk)
    return dict(type="mc", prompt="다항함수 f(x)가 모든 실수 x에 대하여 %s일 때, f(%d)의 값은?" % (txt, t), choices=ch, answer=an,
                why="%s f(t)dt = k로 놓으면 f(x) = %s, %s에서 k = %s. f(%d) = %s." % (I(0, m), fk, eqk, plain(k), t, plain(ans)),
                topic="정적분을 포함한 등식", level="중")


def q9(r):
    a, b = r.choice([(1, 2), (1, 3), (2, 3), (1, 4), (2, 4)])
    kind = r.choice(["우", "기"])
    A0b = r.choice([x for x in range(-6, 9) if x])     # ∫0^b f
    A0a = r.choice([x for x in range(-5, 7) if x and x != A0b])
    if kind == "우":
        # ∫_{-a}^{b} f = ∫0^a f + ∫0^b f
        given = A0a + A0b
        ans = 2 * A0a
        prompt = ("다항함수 f(x)가 모든 실수 x에 대하여 f(−x) = f(x)를 만족시키고 %s f(x)dx = %d, %s f(x)dx = %d일 때, %s f(x)dx의 값은?"
                  % (I(0, b), A0b, I(-a, b), given, I(-a, a)))
        wrong = [A0a, given - A0b + A0b, 0, -2 * A0a, 2 * given]
        why = "%s = %s + %s = %s + %s이므로 %s f(x)dx = %d, 구하는 값은 2 × %s = %d." % (I(-a, b), I(-a, 0), I(0, b), I(0, a), I(0, b), I(0, a), A0a, num(A0a), ans)
    else:
        given = -A0a + A0b
        ans = A0a
        prompt = ("다항함수 f(x)가 모든 실수 x에 대하여 f(−x) = −f(x)를 만족시키고 %s f(x)dx = %d, %s f(x)dx = %d일 때, %s f(x)dx의 값은?"
                  % (I(0, b), A0b, I(-a, b), given, I(0, a)))
        wrong = [-A0a, given, 2 * A0a, A0b - given + 1, 0]
        why = "기함수이므로 %s f(x)dx = −%s f(x)dx. %s f(x)dx = k로 놓으면 %d = %s에서 k = %d." % (I(-a, 0), I(0, a), I(0, a), given, lc((-1, "k"), (A0b, "")), ans)
    # 검산: 실제 함수로 확인 (우: c0 + c2 x^2 + c4 x^4, 기: c1 x + c3 x^3 + c5 x^5 로 두 조건 맞추기)
    basis = [0, 2, 4] if kind == "우" else [1, 3, 5]
    cs = solve([[F(a) ** (k + 1) / (k + 1) for k in basis[:2]] + [0], [F(b) ** (k + 1) / (k + 1) for k in basis[:2]] + [0], [0, 0, 1]], [A0a, A0b, 0])
    f = [F(0)] * 6
    for k, cc in zip(basis, cs):
        f[k] = cc
    assert defint(f, 0, b) == A0b and defint(f, -a, b) == given
    assert defint(f, -a, a) == ans if kind == "우" else defint(f, 0, a) == ans
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="우함수·기함수의 정적분", level="상")


def q10(r):
    f = P(r.randint(-4, 4), r.randint(-4, 4), r.choice([-2, -1, 1, 2, 3]))
    a = r.choice([1, 2, -1, 3])
    kind = r.choice(["x-a", "x2", "h"])
    G = itg(f)
    if kind == "x-a":
        ans = ev(f, a)
        expr = "%s [[1/%s]]%s f(t)dt" % (LX(a), lin("x", a), I(a, "x"))
        x = a + F(1, 10 ** 5); val = (ev(G, x) - ev(G, a)) / (x - a)
        wrong = [2 * ans, ev(G, a), ev(der(f), a), -ans, ans + 1]
        why = "f(x)의 한 부정적분을 F(x)라 하면 [[F(x) − F(%d)/%s]] → F'(%d) = f(%d) = %s." % (a, lin("x", a), a, a, plain(ans))
    elif kind == "x2":
        if a == 0:
            a = 1
        ans = ev(f, a) / (2 * a)
        expr = "%s [[1/x^2 − %d]]%s f(t)dt" % (LX(a), a * a, I(a, "x"))
        x = a + F(1, 10 ** 5); val = (ev(G, x) - ev(G, a)) / (x * x - a * a)
        wrong = [ev(f, a), 2 * a * ev(f, a), ev(f, a) / a, -ans, ev(der(f), a) / (2 * a)]
        why = "[[F(x) − F(%d)/%s]] × [[1/%s]] → f(%d) ÷ (%d) = %s." % (a, lin("x", a), lin("x", -a), a, 2 * a, plain(ans))
    else:
        cc = r.choice([2, 3])
        ans = cc * ev(f, a)
        expr = "lim_{h→0} [[1/h]]%s f(x)dx" % I(a, "%d + %dh" % (a, cc))
        h = F(1, 10 ** 5); val = (ev(G, a + cc * h) - ev(G, a)) / h
        wrong = [ev(f, a), F(ev(f, a), cc), 2 * cc * ev(f, a), -ans, ev(f, a) + cc]
        why = "[[F(%d + %dh) − F(%d)/h]] → %d × F'(%d) = %d × f(%d) = %s." % (a, cc, a, cc, a, cc, a, plain(ans))
    assert abs(float(val) - float(ans)) < 1e-3
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 %s의 값은?" % (pstr(f), expr), choices=ch, answer=an, why=why,
                topic="정적분으로 정의된 함수의 극한", level="상")


def q11(r):
    """g(x) = ∫_0^x f(t)dt 의 성질 — <보기> ㄱㄴㄷ (극대·극소, 증가·감소, g(x) = 0 의 실근 개수)"""
    while True:
        p, q = sorted(r.sample(range(-2, 4), 2))
        s = r.choice([1, -1])
        f = sc(mul(P(-p, 1), P(-q, 1)), s)
        g = itg(f)                       # g(x) = ∫0^x f(t)dt
        xmax, xmin = (p, q) if s > 0 else (q, p)
        M, m = ev(g, xmax), ev(g, xmin)
        if M != 0 and m != 0:
            break
    assert M > m and abs(simpson(fl(f), 0, xmax) - float(M)) < 1e-6
    for x0, kind in ((xmax, 1), (xmin, -1)):          # 극대·극소: g' = f 의 부호가 바뀌는 방향
        assert (ev(f, x0 - F(1, 4)) > 0) == (kind == 1) and (ev(f, x0 + F(1, 4)) < 0) == (kind == 1)
    # g(x) = 0 의 서로 다른 실근: g(x) = (s/6)·x·(2x^2 − 3(p + q)x + 6pq)
    assert sc(mul(P(0, 1), P(6 * p * q, -3 * (p + q), 2)), F(s, 6)) == g
    D = 9 * (p + q) ** 2 - 48 * p * q
    nroot = 1 if D < 0 else 2 if (D == 0 or p * q == 0) else 3
    grid = [ev(g, F(i, 16)) for i in range(-16 * 12, 16 * 12 + 1)]
    cross = sum(1 for i in range(len(grid) - 1) if grid[i] * grid[i + 1] < 0) + sum(1 for i in range(1, len(grid) - 1) if grid[i] == 0)
    assert cross == nroot, (p, q, s, cross, nroot)
    c = r.choice([x for x in range(-2, 5) if x not in (p, q, 0)])
    A = [("g'(%d) = %s" % (c, fs(ev(f, c))), True), ("g'(%d) = %s" % (c, fs(ev(g, c) if ev(g, c) != ev(f, c) else ev(f, c) + 1)), False)]
    B = [("함수 g(x)는 x = %d에서 극댓값을 갖는다." % xmax, True), ("함수 g(x)는 x = %d에서 극솟값을 갖는다." % xmin, True),
         ("함수 g(x)는 x = %d에서 극댓값을 갖는다." % xmin, False), ("함수 g(x)는 x = %d에서 극솟값을 갖는다." % xmax, False),
         ("함수 g(x)의 극댓값은 %s이다." % fs(M), True), ("함수 g(x)의 극솟값은 %s이다." % fs(m), True), ("함수 g(x)의 극댓값은 %s이다." % fs(m), False)]
    C = [("방정식 g(x) = 0의 서로 다른 실근의 개수는 %d이다." % nroot, True), ("방정식 g(x) = 0의 서로 다른 실근의 개수는 %d이다." % (nroot % 3 + 1), False),
         ("닫힌구간 [%d, %d]에서 함수 g(x)는 %s한다." % (p, q, "감소" if s > 0 else "증가"), True),
         ("닫힌구간 [%d, %d]에서 함수 g(x)는 %s한다." % (p, q, "증가" if s > 0 else "감소"), False)]
    while True:
        pick = [r.choice(A), r.choice(B), r.choice(C)]
        truth = tuple(int(t) for _, t in pick)
        if truth != (0, 0, 0):
            break
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, opt_no = bogi_opts(r, key)
    fs_ = ("(%s)(%s)" % (lin("t", p), lin("t", q)) if s > 0 else "(%s)(%s)" % (lin("t", p), lc((q, ""), (-1, "t")))).replace("(t)", "t")
    assert all(ev(f, F(x)) == eval(fs_.replace("t", "(%s)" % x).replace("−", "-").replace(")(", ")*(").replace(")(", ")*(")) for x in (-3, 1, 2, 5)) if not fs_.startswith("t") else True
    return dict(type="mc", prompt="함수 g(x) = %s %sdt에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % (I(0, "x"), fs_),
                box={"title": "보기", "lines": ["ㄱ. " + pick[0][0], "ㄴ. " + pick[1][0], "ㄷ. " + pick[2][0]]},
                choices=opts, answer=opt_no,
                why="g'(x) = %s이므로 x = %d에서 극대(극댓값 %s), x = %d에서 극소(극솟값 %s). g(x) = %s이고 g(x) = 0의 서로 다른 실근은 %d개."
                    % (fs_.replace("t", "x"), xmax, plain(M), xmin, plain(m), pstr(g), nroot),
                topic="정적분으로 정의된 함수의 성질", level="상")


def q12(r):
    while True:
        a, b, c = r.choice([-3, -2, -1, 1, 2, 3]), r.randint(-4, 4), r.randint(-3, 4)
        f = P(c, b, a)
        u, v = r.choice([(-1, 1), (0, 1), (0, 2), (-1, 2)]), r.choice([(0, 2), (0, 3), (1, 2), (-2, 0)])
        if u == v:
            continue
        I1, I2 = defint(f, *u), defint(f, *v)
        k = r.choice([3, -2, 2, -1])
        ans = ev(f, k)
        if ans == 0:
            continue
        # f(x) = Ax^2 + Bx + c 의 A, B 가 두 정적분으로 하나로 정해져야 한다 (두 식이 비례하면 답이 여러 개 — 예: 구간 [−1, 2] 와 [0, 3])
        m11, m12, m21, m22 = defint(P(0, 0, 1), *u), defint(P(0, 1), *u), defint(P(0, 0, 1), *v), defint(P(0, 1), *v)
        det = m11 * m22 - m12 * m21
        if det == 0:
            continue
        r1, r2 = I1 - c * (u[1] - u[0]), I2 - c * (v[1] - v[0])
        A_, B_ = (r1 * m22 - m12 * r2) / det, (m11 * r2 - r1 * m21) / det
        assert (A_, B_) == (a, b)
        break
    ch, an = mc(r, ans, [ev(P(c, -b, a), k), ev(P(c, b, -a), k), -ans, ans + a, ev(P(c, b, a), -k)])
    return dict(type="mc", prompt="이차함수 f(x)에 대하여 f(0) = %d, %s f(x)dx = %s, %s f(x)dx = %s일 때, f(%d)의 값은?" % (c, I(*u), fs(I1), I(*v), fs(I2), k),
                choices=ch, answer=an,
                why="f(x) = %s 놓고 두 정적분을 계산해 연립하면 a = %d, b = %d. f(%d) = %s." % (jo(lc((1, "ax^2"), (1, "bx"), (c, "")), "로", "으로"), a, b, k, plain(ans)),
                topic="정적분을 이용한 함수의 결정", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    while True:
        k = r.choice([2, 3, 4, 5, 6])
        b = r.choice([-4, -3, -2, -1, 0, 1, 2, 3, 4])
        c = k ** 3 + b * k * k
        if c > 0:
            break
    g = P(0, 2 * b, 3)
    assert defint(g, 0, k) == c and all(x == 0 for x in pdiv(P(-c, 0, b, 1), P(-k, 1))[1])
    # 양수 해가 하나뿐: k^3 + bk^2 − c 는 k=0 에서 음수, 이후 부호가 한 번만 바뀜
    vals = [ev(P(-c, 0, b, 1), F(i, 20)) for i in range(1, 20 * 10)]
    sg = [v > 0 for v in vals if v != 0]
    changes = sum(1 for i in range(len(sg) - 1) if sg[i] != sg[i + 1])
    assert changes == 1
    return dict(type="short", prompt="양수 k에 대하여 %s (%s)dx = %d일 때, k의 값을 구하시오." % (I(0, "k"), pstr(g), c),
                answer=str(k), accept=[str(k)], why="%s = %d에서 (k − %d)(%s) = 0이고 뒤의 이차식은 양수 근이 없으므로 k = %d." % (pstr(P(0, 0, b, 1), "k"), c, k, pstr(pdiv(P(-c, 0, b, 1), P(-k, 1))[0], "k"), k), topic="정적분의 계산", level="중")


def s15(r):
    while True:
        p = r.choice([-4, -2, 2, 4])
        q, rr = r.randint(-3, 3), r.randint(-5, 5)
        C = rr - F(p, 2) - q
        f = P(C, 2 * q, F(3 * p, 2))
        k = r.choice([2, -1, 3, 0])
        ans = ev(f, k)
        if C != 0 and ans != 0:
            break
    lhs = add(mul(P(0, 1), f), sc(add(itg(f), P(-ev(itg(f), 1))), -1))      # x f(x) − ∫_1^x f(t)dt
    assert lhs == P(rr, 0, q, p) + [F(0)] * (len(lhs) - 4) or lhs[:4] == P(rr, 0, q, p)
    rhs = pstr(P(rr, 0, q, p))
    prompt = ("다항함수 f(x)가 모든 실수 x에 대하여 xf(x) − %s f(t)dt = %s를 만족시킬 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) f(1)의 값을 구하시오.\n(2) f(x)를 구하고, f(%d)의 값을 구하시오.") % (I(1, "x"), rhs, k)
    prompt = prompt.replace("%s를 만족시킬 때," % rhs, "%s일 때," % rhs)
    f1 = ev(f, 1)
    model = ("(1) 양변에 x = 1을 넣으면 f(1) − 0 = %s이므로 f(1) = %s.\n"
             "(2) 양변을 미분하면 f(x) + xf'(x) − f(x) = %s, 즉 xf'(x) = %s이므로 f'(x) = %s.\n"
             "f(x) = %s + C이고 f(1) = %s에서 C = %s. 따라서 f(x) = %s, f(%d) = %s."
             % (plain(f1), plain(f1), pstr(der(P(rr, 0, q, p))), pstr(der(P(rr, 0, q, p))), pstr(der(f)), pstr(P(0, 2 * q, F(3 * p, 2))), plain(f1), plain(C), pstr(f), k, plain(ans)))
    return dict(type="essay", prompt=prompt, answer=at("(1) %s (2) f(x) = %s, f(%d) = %s" % (plain(f1), pstr(f), k, plain(ans))), model=model, h=60,
                keyPoints=["f(1) = %s" % plain(f1), "f'(x) = %s" % pstr(der(f)), "f(x) = %s" % pstr(f), "f(%d) = %s" % (k, plain(ans))],
                rubric=[{"text": "(1) x = 1을 넣어 f(1) = %s" % plain(f1), "points": 3}, {"text": "양변을 미분하여 f'(x) = %s" % pstr(der(f)), "points": 3},
                        {"text": "적분상수를 f(1)로 정해 f(x) = %s" % pstr(f), "points": 2}, {"text": "f(%d) = %s" % (k, plain(ans)), "points": 2}],
                topic="정적분으로 정의된 함수", level="상")


def s16(r):
    a, b = r.choice([(a, a + d) for a in (-4, -3, -2, -1, 0, 1, 2) for d in (2, 3, 4, 5, 6)])
    # a ≤ x ≤ b: g(x) = ∫a^x (x − t)dt + ∫x^b (t − x)dt = (x − a)^2/2 + (b − x)^2/2
    gx = add(sc(mul(P(-a, 1), P(-a, 1)), F(1, 2)), sc(mul(P(b, -1), P(b, -1)), F(1, 2)))
    for x in (F(a), F(a + b, 2), F(b), F(2 * a + b, 3)):
        num_ = simpson(lambda t: abs(t - float(x)), a, float(x), 200) + simpson(lambda t: abs(t - float(x)), float(x), b, 200)
        assert abs(num_ - float(ev(gx, x))) < 1e-6
    xm = F(a + b, 2)
    mn = ev(gx, xm)
    assert mn == F((b - a) ** 2, 4) and ev(der(gx), xm) == 0
    p1 = sc(mul(P(-a, 1), P(-a, 1)), F(1, 2))
    p2 = sc(mul(P(b, -1), P(b, -1)), F(1, 2))
    prompt = ("함수 g(x) = %s |t − x|dt에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) %d ≤ x ≤ %d일 때, g(x)를 x에 대한 식으로 나타내시오.\n(2) %d ≤ x ≤ %d에서 함수 g(x)의 최솟값과 그때의 x의 값을 구하시오.") % (I(a, b), a, b, a, b)
    model = ("(1) %d ≤ t ≤ x에서 |t − x| = x − t, x ≤ t ≤ %d에서 |t − x| = t − x이므로\n"
             "g(x) = %s (x − t)dt + %s (t − x)dt = %s + %s = %s.\n"
             "(2) g'(x) = %s = 0에서 x = %s. 이 점의 좌우에서 g'(x)의 부호가 −에서 +로 바뀌므로 최솟값은 g(%s) = %s."
             % (a, b, I(a, "x"), I("x", b), pstr(p1), pstr(p2), pstr(gx), pstr(der(gx)), plain(xm), plain(xm), plain(mn)))
    return dict(type="essay", prompt=prompt, answer=at("(1) g(x) = %s (2) x = %s일 때 최솟값 %s" % (pstr(gx), plain(xm), plain(mn))), model=model, h=72,
                keyPoints=["t = x를 경계로 나눔", "g(x) = %s" % pstr(gx), "x = %s" % plain(xm), "최솟값 %s" % plain(mn)],
                rubric=[{"text": "(1) t = x를 경계로 적분 구간을 나누고 절댓값을 풂", "points": 3},
                        {"text": "%s (x − t)dt = %s" % (I(a, "x"), pstr(p1)), "points": 2},
                        {"text": "%s (t − x)dt = %s" % (I("x", b), pstr(p2)), "points": 2},
                        {"text": "g(x) = %s" % pstr(gx), "points": 2},
                        {"text": "(2) g'(x) = 0에서 x = %s" % plain(xm), "points": 2}, {"text": "최솟값 %s" % plain(mn), "points": 3}],
                topic="절댓값을 포함한 정적분으로 정의된 함수", level="최상")


# ---------------------------------------------------------------- 새 범위(정적분만)용 새 문항 — 부정적분 문항(옛 q1·q3·s14) 대신
def q1(r):
    """정적분의 성질(실수배·합): ∫f = A, ∫g = B → ∫(pf + qg)"""
    while True:
        a, b = sorted(r.sample(range(-2, 6), 2))
        A, B = r.choice([x for x in range(-6, 9) if x]), r.choice([x for x in range(-6, 9) if x])
        p, q = r.choice([2, 3, 4, -2]), r.choice([-3, -2, -1, 2, 3])
        ans = p * A + q * B
        if ans != 0 and A != B and abs(p) != abs(q):
            break
    # 검산: 실제 함수 f = A/(b − a), g = B/(b − a) (상수함수)로 정적분을 직접 계산
    f0, g0 = P(F(A, b - a)), P(F(B, b - a))
    assert defint(add(sc(f0, p), sc(g0, q)), a, b) == ans
    body = "{%s}" % lc((p, "f(x)"), (q, "g(x)"))
    ch, an = mc(r, ans, [p * A - q * B, A + B, q * A + p * B, p * A + B, -ans, (p + q) * (A + B)])
    return dict(type="mc", prompt="두 함수 f(x), g(x)에 대하여 %s f(x)dx = %s, %s g(x)dx = %s일 때, %s %sdx의 값은?" % (I(a, b), mnum(A), I(a, b), mnum(B), I(a, b), body),
                choices=ch, answer=an,
                why="정적분의 성질로 %s × %s %s %s × %s = %d." % (num(p), num(A), "+" if q > 0 else "−", abs(q), num(B), ans),
                topic="정적분의 성질", level="하")


def q3(r):
    """위끝·아래끝 바꾸기와 구간 나누기: ∫_a^c f = A, ∫_b^c f = B → ∫_a^b f = A − B (또는 ∫_b^a)"""
    while True:
        a, b, c = sorted(r.sample(range(-3, 7), 3))
        if r.random() < 0.4:
            a, b, c = c, b, a          # 공통 끝이 아래쪽 수인 꼴: ∫_c^a, ∫_b^a (위끝 < 아래끝)도 섞는다
        A, B = r.choice([x for x in range(-7, 10) if x]), r.choice([x for x in range(-7, 10) if x])
        rev = r.random() < 0.5
        ans = (B - A) if rev else (A - B)
        if ans != 0 and A != B and A != -B:
            break
    # 검산: ∫_a^c f = A, ∫_b^c f = B 인 일차함수 f = mx + n 을 실제로 구해 계산
    m_, n_ = solve([[F(c * c - a * a, 2), c - a], [F(c * c - b * b, 2), c - b]], [A, B])
    f0 = P(n_, m_)
    assert defint(f0, a, c) == A and defint(f0, b, c) == B
    assert (defint(f0, b, a) if rev else defint(f0, a, b)) == ans
    tgt = I(b, a) if rev else I(a, b)
    ch, an = mc(r, ans, [-ans, A + B, -(A + B), A, B, ans + 1])
    return dict(type="mc", prompt="함수 f(x)에 대하여 %s f(x)dx = %s, %s f(x)dx = %s일 때, %s f(x)dx의 값은?" % (I(a, c), mnum(A), I(b, c), mnum(B), tgt),
                choices=ch, answer=an,
                why="%s f(x)dx = %s f(x)dx + %s f(x)dx = %s f(x)dx − %s f(x)dx = %s − %s = %d%s." % (
                    I(a, b), I(a, c), I(c, b), I(a, c), I(b, c), num(A), num(B), A - B,
                    (". 위끝과 아래끝을 바꾸면 부호가 바뀌므로 %s f(x)dx = %d" % (I(b, a), ans)) if rev else ""),
                topic="정적분의 성질", level="하")


def s14(r):
    """구간에 따라 다르게 정의된 함수의 정적분"""
    while True:
        c = r.choice([-1, 0, 1, 2])
        a, b = c - r.choice([1, 2, 3]), c + r.choice([1, 2, 3])
        m, n = r.choice([-4, -2, 2, 4, 6]), r.randint(-4, 5)
        p = r.choice([3, -3, 6])
        v = m * c + n                       # x = c 에서 이어지게(연속) 이차식의 상수항을 맞춘다
        q = v - p * c * c
        f1, f2 = P(n, m), P(q, 0, p)
        I1, I2 = defint(f1, a, c), defint(f2, c, b)
        ans = I1 + I2
        if ans != 0 and I1 != 0 and I2 != 0 and abs(q) <= 20 and ans.denominator == 1:
            break
    assert ev(f1, c) == ev(f2, c)
    fn = lambda x: fl(f1)(x) if x < c else fl(f2)(x)
    assert abs(simpson(fn, a, c, 400) + simpson(fn, c, b, 400) - float(ans)) < 1e-6
    box = {"title": "f(x)", "lines": ["%s (x < %s)" % (pstr(f1), mnum(c)), "%s (x ≥ %s)" % (pstr(f2), mnum(c))]}
    prompt = "아래와 같이 정의된 함수 f(x)에 대하여 %s f(x)dx의 값을 구하시오. (풀이 과정을 쓰시오.)" % I(a, b)
    model = ("%s 경계로 적분 구간을 나누면\n%s f(x)dx = %s (%s)dx + %s (%s)dx.\n%s (%s)dx = %s, %s (%s)dx = %s이므로 구하는 값은 %s."
             % (jo("x = %s" % mnum(c), "를", "을"), I(a, b), I(a, c), pstr(f1), I(c, b), pstr(f2), I(a, c), pstr(f1), plain(I1), I(c, b), pstr(f2), plain(I2), plain(ans)))
    return dict(type="essay", prompt=prompt, box=box, answer=plain(ans), model=model, h=48,
                keyPoints=["x = %s에서 구간을 나눔" % mnum(c), "%s (%s)dx = %s" % (I(a, c), pstr(f1), plain(I1)), "%s (%s)dx = %s" % (I(c, b), pstr(f2), plain(I2)), "답 %s" % plain(ans)],
                rubric=[{"text": "x = %s에서 적분 구간을 둘로 나누어 식을 세움" % mnum(c), "points": 2},
                        {"text": "%s (%s)dx = %s" % (I(a, c), pstr(f1), plain(I1)), "points": 2},
                        {"text": "%s (%s)dx = %s" % (I(c, b), pstr(f2), plain(I2)), "points": 2},
                        {"text": "두 값을 더해 %s" % plain(ans), "points": 2}],
                topic="구간별로 정의된 함수의 정적분", level="중상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
