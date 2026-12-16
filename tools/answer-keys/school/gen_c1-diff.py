#!/usr/bin/env python3
"""미적1-02 「미분계수와 도함수」(c1-diff) ③ 응용·심화 — 학교 시험형 20회분 생성기.
정답은 모두 다항식 계산(Fraction)으로 구하고, 극한값은 아주 작은 h(유리수)로 한 번 더 확인한다."""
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

META = dict(unit="c1-diff", tag="미적1-02", title="미분계수와 도함수", grade="미적분1")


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
def LX(a, v="x"):
    """lim_{x→a} (음수는 −)"""
    return "lim_{%s→%s}" % (v, str(a).replace("-", "−"))
def eul(n):
    """수 뒤 조사 을/를: 2(이)·4(사)·5(오)·9(구)는 '를'"""
    return "를" if abs(int(n)) % 10 in (2, 4, 5, 9) else "을"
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
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def rand_cubic(r, lead=(1, 2, -1)):
    return P(r.randint(-5, 5), r.choice([x for x in range(-6, 7) if x]), r.choice([x for x in range(-4, 5) if x]), r.choice(lead))


# ---------------------------------------------------------------- 선택형
def q1(r):
    while True:
        f = P(r.randint(-4, 4), r.randint(-5, 5), r.choice([-3, -2, -1, 1, 2, 3]), 1)
        p, q = sorted(r.sample(range(-2, 5), 2))
        ans = (ev(f, q) - ev(f, p)) / (q - p)
        if ans.denominator == 1 and ans != 0:
            break
    ans = int(ans)
    fp = der(f)
    wrong = [int(ev(fp, p)), int(ev(fp, q)), int(ev(f, q) - ev(f, p)), -ans, int((ev(f, q) + ev(f, p)) / (q - p)) if (ev(f, q) + ev(f, p)) % (q - p) == 0 else ans + 3]
    ch, a = mc(r, ans, wrong)
    return dict(type="mc", prompt="함수 f(x) = %s에서 x의 값이 %d에서 %d까지 변할 때의 평균변화율은?" % (pstr(f), p, q), choices=ch, answer=a,
                why="{f(%d) − f(%d)} ÷ (%d − %s) = (%s − %s) ÷ %d = %d." % (q, p, q, num(p), plain(ev(f, q)), num(ev(f, p)), q - p, ans),
                topic="평균변화율", level="하")


def q2(r):
    f = P(r.randint(-5, 5), r.choice([x for x in range(-6, 7) if x]), r.choice([x for x in range(-4, 5) if x]), r.choice([1, 2, -1]), r.choice([0, 0, 1]))
    k = r.choice([-2, -1, 2, 3])
    fp = der(f)
    ans = int(ev(fp, k))
    bad1 = sum(i * f[i] * F(k) ** i for i in range(len(f)))          # 지수를 안 내림
    bad2 = sum(i * f[i] * F(k) ** (i - 1) for i in range(1, len(f))) + f[0]  # 상수항을 남김
    ch, a = mc(r, ans, [int(ev(f, k)), int(bad1), int(bad2), -ans, ans + 2 * k])
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 f'(%d)의 값은?" % (pstr(f), k), choices=ch, answer=a,
                why="f'(x) = %s이므로 f'(%d) = %d." % (pstr(fp), k, ans), topic="도함수 구하기", level="하")


def q3(r):
    f = rand_cubic(r)
    a, p = r.choice([-1, 1, 2]), r.choice([2, 3, 4, -2, -3])
    m = ev(der(f), a)
    ans = int(p * m)
    assert near((ev(f, a + p * H) - ev(f, a)) / H, ans)
    ch, an = mc(r, ans, [int(m), -ans, 2 * ans, int(m) + p, int(ev(f, a))])
    pa = "%d %s %dh" % (a, "+" if p > 0 else "−", abs(p))
    return dict(type="mc", prompt="함수 f(x) = %s에 대하여 lim_{h→0} [[f(%s) − f(%d)/h]]의 값은?" % (pstr(f), pa, a), choices=ch, answer=an,
                why="극한값은 %s × f'(%d)이고 f'(%d) = %s이므로 %d." % (num(p), a, a, plain(m), ans), topic="미분계수의 정의", level="하")


def q4(r):
    while True:
        A = P(r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-2, -1, 1, 2, 3]), 1)
        B = P(r.choice([-3, -2, -1, 1, 2]), r.choice([2, 3, -2]))
        k = r.choice([-1, 1, 2])
        f = mul(A, B)
        ans = int(ev(der(f), k))
        if ans != 0:
            break
    chk = ev(der(A), k) * ev(B, k) + ev(A, k) * ev(der(B), k)
    assert chk == ans
    ch, a = mc(r, ans, [int(ev(der(A), k) * ev(der(B), k)), int(ev(der(A), k) * ev(B, k)), int(ev(A, k) * ev(der(B), k)), int(ev(f, k)), -ans])
    return dict(type="mc", prompt="함수 f(x) = (%s)(%s)에 대하여 f'(%d)의 값은?" % (pstr(A), pstr(B), k), choices=ch, answer=a,
                why="f'(x) = (%s)(%s) + (%s)(%s)이므로 f'(%d) = %d." % (pstr(der(A)), pstr(B), pstr(A), pstr(der(B)), k, ans),
                topic="곱의 미분법", level="하")


def q5(r):
    a = r.choice([1, 2, 3, -1])
    m = r.choice([-4, -3, -2, 2, 3, 4, 5])
    p, q = r.sample([1, 2, 3, 4], 2)
    ans = (p + q) * m
    f = add(P(r.randint(-3, 3)), add(sc(P(-a, 1), m), mul(P(-a, 1), P(-a, 1))))   # f(a)=?, f'(a)=m 인 보기 함수로 검산
    assert ev(der(f), a) == m and near((ev(f, a + p * H) - ev(f, a - q * H)) / H, ans)
    ch, an = mc(r, ans, [(p - q) * m, (q - p) * m, m, p * q * m, -ans])
    return dict(type="mc", prompt=("다항함수 f(x)에 대하여 f'(%d) = %d일 때, lim_{h→0} [[f(%d + %dh) − f(%d − %dh)/h]]의 값은?" % (a, m, a, p, a, q)).replace("+ 1h", "+ h").replace("− 1h", "− h"),
                choices=ch, answer=an,
                why="분자를 {f(%d + %s) − f(%d)} − {f(%d − %s) − f(%d)}%s 나누어 생각하면 %d × f'(%d) + %d × f'(%d) = %d." % (a, lc((p, "h")), a, a, lc((q, "h")), a, "으로" if str(abs(a))[-1] in "036" else "로", p, a, q, a, ans), topic="미분계수의 정의 변형", level="중")


def q6(r):
    a = r.choice([1, 2, 3, -1, -2])
    fa, m = r.choice([x for x in range(-4, 6) if x]), r.choice([x for x in range(-5, 6) if x])
    f = add(P(fa), add(sc(P(-a, 1), m), mul(P(-a, 1), P(-a, 1))))
    assert ev(f, a) == fa and ev(der(f), a) == m
    if r.random() < 0.5:
        ans = F(m, 2 * a)
        val = (ev(f, a + H) - ev(f, a)) / ((a + H) ** 2 - a * a)
        expr = "[[f(x) − f(%d)/x^2 − %d]]" % (a, a * a)
        wrong = [F(m), F(m, a), F(2 * a * m), F(m, 2), -ans, F(fa, 2 * a)]
        why = "[[f(x) − f(%d)/%s]] × [[1/%s]] → f'(%d) ÷ (%d) = %s." % (a, lin("x", a), lin("x", -a), a, 2 * a, plain(ans))
    else:
        ans = F(fa + a * m)
        val = ((a + H) * ev(f, a + H) - a * ev(f, a)) / H
        ct = ("− %sf(%d)" % ("" if a == 1 else a, a)) if a > 0 else ("+ %sf(%d)" % ("" if a == -1 else -a, a))
        expr = "[[xf(x) %s/%s]]" % (ct, lin("x", a))
        wrong = [F(a * m), F(fa), F(fa * a + m), F(fa - a * m), F(m)]
        why = "xf(x) %s = x{f(x) − f(%d)} + f(%d)(%s)%s 나누면 %s × %s + %s = %s." % (ct, a, a, lin("x", a), "으로" if str(abs(a))[-1] in "036" else "로", num(a), num(m), num(fa), plain(ans))
    assert near(val, ans)
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt="다항함수 f(x)에 대하여 f(%d) = %d, f'(%d) = %d일 때, %s %s의 값은?" % (a, fa, a, m, LX(a), expr),
                choices=ch, answer=an, why=why, topic="미분계수를 이용한 극한", level="중")


def q7(r):
    a = r.choice([1, 2, 3, 4, 5, 6])
    xa = "x − %d" % a
    T = ["함수 f(x) = |%s|는 x = %d에서 연속이다." % (xa, a),
         "함수 f(x) = (%s)|%s|는 x = %d에서 미분가능하다." % (xa, xa, a),
         "함수 f(x)가 x = %d에서 미분가능하면 f(x)는 x = %d에서 연속이다." % (a, a),
         "함수 f(x) = x^2|x|는 x = 0에서 미분가능하다.",
         "함수 f(x) = x|%s|는 x = 0에서 미분가능하다." % xa]
    Fl = ["함수 f(x) = |%s|는 x = %d에서 미분가능하다." % (xa, a),
          "함수 f(x)가 x = %d에서 연속이면 f(x)는 x = %d에서 미분가능하다." % (a, a),
          "함수 f(x) = |x^2 − %d|는 x = %d에서 미분가능하다." % (a * a, a),
          "lim_{h→0} [[f(%d + h) − f(%d − h)/h]]의 값이 존재하면 함수 f(x)는 x = %d에서 미분가능하다." % (a, a, a),
         "함수 f(x) = x|%s|는 x = %d에서 미분가능하다." % (xa, a),
         "함수 f(x)가 x = %d에서 미분가능하지 않으면 f(x)는 x = %d에서 연속이 아니다." % (a, a)]
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    tp, fp = r.sample(T, 3), r.sample(Fl, 3)
    lines = [(tp if t else fp)[i] for i, t in enumerate(truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    opts, opt_no = bogi_opts(r, key)
    return dict(type="mc", prompt="옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=opt_no,
                why="미분가능하면 연속이지만 그 역은 성립하지 않는다(반례 f(x) = |%s|, x = %d에서 좌미분계수 −1, 우미분계수 1)." % (xa, a),
                topic="미분가능성과 연속성", level="중")


def q8(r):
    while True:
        A, B, C = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([x for x in range(-5, 6) if x]), r.randint(-3, 3)
        p1, p2 = r.sample([-2, -1, 1, 2, 3], 2)
        f = P(C, B, A, 1)
        v1, v2 = ev(der(f), p1), ev(der(f), p2)
        # 다시 풀기: 3p^2 + 2Ap + B = v
        a_ = ((v1 - 3 * p1 * p1) - (v2 - 3 * p2 * p2)) / (2 * (p1 - p2))
        b_ = v1 - 3 * p1 * p1 - 2 * a_ * p1
        assert (a_, b_) == (A, B)
        kind = r.choice(["합", "곱"])
        ans = A + B if kind == "합" else A * B
        if ans != 0:
            break
    ch, an = mc(r, ans, [A - B, -ans, A * B if kind == "합" else A + B, 2 * A + B, A + 2 * B])
    return dict(type="mc", prompt="함수 f(x) = x^3 + ax^2 + bx%s에 대하여 f'(%d) = %d, f'(%d) = %d일 때, %s의 값은? (단, a, b는 상수이다.)"
                % ("" if C == 0 else (" + %d" % C if C > 0 else " − %d" % -C), p1, v1, p2, v2, "a + b" if kind == "합" else "ab"),
                choices=ch, answer=an, why="f'(x) = 3x^2 + 2ax + b에 대입하여 연립하면 a = %d, b = %d." % (A, B), topic="도함수와 미정계수", level="중")


def q9(r):
    while True:
        k = r.choice([1, 2, -1])
        b = r.choice([x for x in range(-3, 5) if x])
        s = r.randint(-3, 3)
        t = b * k * k - 2 * k ** 3 + s
        a = 2 * b * k - 3 * k * k
        L, R = P(s, a, 0, 1), P(t, 0, b)
        assert ev(L, k) == ev(R, k) and ev(der(L), k) == ev(der(R), k)
        kind = r.choice(["a + b", "ab"])
        ans = a + b if kind == "a + b" else a * b
        if ans != 0 and a != 0:
            break
    # 흔한 실수: 미분 조건에서 3k^2 + a = 2b (k 빼먹음)
    wrong = [a - b if kind == "a + b" else a + b, -ans, ans + k, ans - 2, b - a]
    ch, an = mc(r, ans, wrong)
    Ls = "x^3 + ax" + ("" if s == 0 else (" + %d" % s if s > 0 else " − %d" % -s))
    Rs = "bx^2" + ("" if t == 0 else (" + %d" % t if t > 0 else " − %d" % -t))
    prompt = ("함수 f(x)가 x < %d일 때 f(x) = %s, x ≥ %d일 때 f(x) = %s이다. 함수 f(x)가 실수 전체의 집합에서 미분가능할 때, %s의 값은? (단, a, b는 상수이다.)"
              % (k, Ls, k, Rs, kind))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="x = %d에서 연속이므로 %s = %s, 미분계수가 같으므로 %s. 연립하면 a = %d, b = %d." % (k, lc((k ** 3 + s, ""), (k, "a")), lc((k * k, "b"), (t, "")), "%d + a = %s" % (3 * k * k, lc((2 * k, "b"))), a, b),
                topic="미분가능성과 미정계수", level="상")


def q10(r):
    if r.random() < 0.5:
        n, c = r.choice([(3, 1), (4, 1), (5, 1), (6, 1), (7, 1), (3, -1), (4, -1), (5, -1), (6, -1), (3, 2), (4, 2), (3, -2), (4, -2)])
        a = -n * c ** (n - 1)
        b = -(c ** n) - a * c
        f = [F(0)] * (n + 1); f[n] = F(1); f[1] = F(a); f[0] += b
        q, rem = pdiv(f, mul(P(-c, 1), P(-c, 1)))
        assert all(x == 0 for x in rem)
        wq = r.choice(["a + b", "b − a"])
        ans = a + b if wq == "a + b" else b - a
        ch, an = mc(r, ans, [b - a if wq == "a + b" else a + b, -ans, n + b, n * c ** (n - 1) + b, ans + n])
        prompt = "다항식 x^%d + ax + b가 (%s)^2으로 나누어떨어질 때, %s의 값은? (단, a, b는 상수이다.)" % (n, lin("x", c), wq)
        why = "f(x) = x^%d + ax + b라 하면 f(%d) = 0, f'(%d) = 0이므로 a = %d, b = %d." % (n, c, c, a, b)
    else:
        n, d = r.choice([(n, d) for n in (5, 6, 7, 8, 9, 10) for d in (1, -1)])
        k = r.choice([2, 3, -2])
        if k == d:
            k = 3
        f = [F(0)] * (n + 1); f[n] = F(1)
        q, rem = pdiv(f, mul(P(-d, 1), P(-d, 1)))
        R = rem + [F(0)] * (2 - len(rem))
        assert R[1] == ev(der(f), d) and R[0] + R[1] * d == ev(f, d)
        ans = int(ev(R, k))
        ch, an = mc(r, ans, [int(ev(der(f), d) * k), int(ev(der(f), d) * (k - d)), int(ev(f, d)), -ans, ans + 2])
        prompt = "다항식 x^%d%s (%s)^2으로 나누었을 때의 나머지를 R(x)라 할 때, R(%d)의 값은?" % (n, eul(n), lin("x", d), k)
        why = "x^%d = (%s)^2Q(x) + ax + b에서 x = %d일 때와, 양변을 미분한 식에서 x = %d일 때를 이용하면 a = %s, b = %s. R(%d) = %d." % (n, lin("x", d), d, d, plain(R[1]), plain(R[0]), k, ans)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="미분을 이용한 다항식의 나눗셈", level="상")


def q11(r):
    while True:
        a = r.choice([1, 2, -1, 3])
        p, q = r.choice([x for x in range(-4, 6) if x]), r.choice([x for x in range(-4, 5) if x])
        m = r.choice([1, 2, 3, -1])
        ans = 2 * a * p + (a * a + m) * q
        if ans not in (0, 2 * a * p, (a * a + m) * q):
            break
    f = add(P(p), add(sc(P(-a, 1), q), mul(P(-a, 1), P(-a, 1))))
    g = mul(P(m, 0, 1), f)
    assert ev(der(g), a) == ans
    ch, an = mc(r, ans, [2 * a * p, (a * a + m) * q, 2 * a * q + (a * a + m) * p, 2 * a * q, (a * a + m) * p + q])
    return dict(type="mc", prompt="다항함수 f(x)가 %s [[%s/%s]] = %d%s 만족시킨다. 함수 g(x) = (%s)f(x)에 대하여 g'(%d)의 값은?" % (LX(a), lin("f(x)", p), lin("x", a), q, eul(q), lc((1, "x^2"), (m, "")), a),
                choices=ch, answer=an,
                why="분모 → 0이므로 f(%d) = %d, f'(%d) = %d. g'(x) = 2xf(x) + (%s)f'(x)에서 g'(%d) = %d." % (a, p, a, q, lc((1, "x^2"), (m, "")), a, ans),
                topic="미분계수와 곱의 미분법", level="상")


def solve3(A, b):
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


def q12(r):
    while True:
        a, b = r.sample([-2, -1, 0, 1, 2, 3], 2)
        rr = r.choice([x for x in range(-3, 5) if x not in (a, b)])
        c = r.choice([x for x in range(-2, 5) if x not in (a, b, rr)])
        p = (a - b) * (a - rr)
        f = mul(mul(P(-a, 1), P(-b, 1)), P(-rr, 1))
        # 다시 풀기: f(x) = x^3 + ux^2 + vx + w, f(a)=0, f'(a)=p, f(b)=0
        u, v, w = solve3([[a * a, a, 1], [2 * a, 1, 0], [b * b, b, 1]], [-a ** 3, p - 3 * a * a, -b ** 3])
        assert P(w, v, u, 1) == f
        ans = int(ev(f, c))
        if p != 0 and ans != 0:
            break
    ch, an = mc(r, ans, [int(ev(mul(mul(P(-a, 1), P(-b, 1)), P(rr, 1)), c)), -ans, ans + p, int(ev(mul(P(-a, 1), P(-b, 1)), c)) * p, ans - 2 * (c - a)])
    prompt = ("최고차항의 계수가 1인 삼차함수 f(x)가 다음 조건을 만족시킬 때, f(%d)의 값은?\n(가) %s [[f(x)/%s]] = %d\n(나) f(%d) = 0"
              % (c, LX(a), lin("x", a), p, b))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="(가)에서 f(%d) = 0, f'(%d) = %d. f(x) = (%s)(%s)(x − k)로 놓으면 f'(%d) = (%s)(%s) = %d에서 k = %d. f(%d) = %d."
                % (a, a, p, lin("x", a), lin("x", b), a, "%d − %s" % (a, num(b)), "%d − k" % a, p, rr, c, ans),
                topic="미분계수와 삼차함수의 결정", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    while True:
        sp = r.choice([1, 1, 2])
        p, q = r.choice([x for x in range(-6, 7) if x]), r.choice([-4, -3, -2, -1, 2, 3, 4, 5])
        m = F(3 * sp * sp + 2 * p * sp, 1 - q)
        if m.denominator == 1 and m != 0:
            break
    f = P(0, q * m, p, 1)
    assert ev(der(f), sp) == m
    ans = ev(f, 2) if sp == 1 else ev(f, 1)
    at = 2 if sp == 1 else 1
    rhs = lc((1, "x^3"), (p, "x^2"), (q, "xf'(%d)" % sp))
    return dict(type="short", prompt="다항함수 f(x)가 모든 실수 x에 대하여 f(x) = %s일 때, f(%d)의 값을 구하시오." % (rhs, at),
                answer=plain(ans), accept=[fs(ans)],
                why="f'(%d) = k로 놓으면 f'(x) = %s, k = %s에서 k = %s. f(%d) = %s." % (sp, lc((3, "x^2"), (2 * p, "x"), (q, "k")), lc((3 * sp * sp + 2 * p * sp, ""), (q, "k")), plain(m), at, plain(ans)),
                topic="미분계수를 상수로 놓기", level="중")


def s14(r):
    while True:
        a = r.choice([1, 2, 3, -1, -2])
        p, q = r.choice([x for x in range(-4, 6) if x]), r.choice([x for x in range(-5, 6) if x])
        ans = a * a * q + 2 * a * p
        if ans not in (0, a * a * q, 2 * a * p):
            break
    f = add(P(p), add(sc(P(-a, 1), q), mul(P(-a, 1), P(-a, 1))))
    assert near(((a + H) ** 2 * ev(f, a + H) - a * a * p) / H, ans)
    c = a * a * p
    prompt = ("다항함수 f(x)가 %s [[%s/%s]] = %d%s 만족시킬 때, %s [[%s/%s]]의 값을 구하시오. (풀이 과정을 쓰시오.)"
              % (LX(a), lin("f(x)", p), lin("x", a), q, eul(q), LX(a), lin("x^2f(x)", c), lin("x", a)))
    model = ("x → %d일 때 (분모) → 0이고 극한값이 존재하므로 (분자) → 0, 즉 f(%d) = %d이다. 따라서 f'(%d) = %d.\n"
             "%s = x^2{f(x) − f(%d)} + f(%d)(x^2 − %d)이므로 구하는 극한값은 %d × f'(%d) + f(%d) × %s = %s + %s = %d."
             % (a, a, p, a, q, lin("x^2f(x)", c), a, a, a * a, a * a, a, a, num(2 * a), plain(a * a * q), num(2 * a * p), ans))
    return dict(type="essay", prompt=prompt, answer=str(ans), model=model, h=48,
                keyPoints=["f(%d) = %d" % (a, p), "f'(%d) = %d" % (a, q), "식을 미분계수 꼴로 나눔", "답 %d" % ans],
                rubric=[{"text": "(분모) → 0이므로 f(%d) = %d임을 보임" % (a, p), "points": 2}, {"text": "f'(%d) = %d" % (a, q), "points": 2},
                        {"text": "x^2{f(x) − f(%d)} + f(%d)(x^2 − %d)로 식을 나눔" % (a, a, a * a), "points": 2}, {"text": "극한값 %d" % ans, "points": 2}],
                topic="미분계수를 이용한 극한", level="중상")


def s15(r):
    while True:
        p = r.choice([1, 2, -1, -2, 3])
        rr = r.choice([x for x in range(-3, 4) if x not in (p, 0)])
        q = r.choice([x for x in (-1, 0, 1, 2, 3) if x != p])
        f = mul(mul(P(-p, 1), P(-p, 1)), P(-rr, 1))
        c = f[0]
        a_, b_ = f[2], f[1]
        # 다시 풀기: f(p) = 0, f'(p) = 0 (c 는 알려줌)
        A2, B2 = solve3([[p * p, p, 0], [2 * p, 1, 0], [0, 0, 1]], [-p ** 3 - c, -3 * p * p, 0])[:2]
        assert (A2, B2) == (a_, b_)
        u, v = ev(der(f), q), ev(f, q) - ev(der(f), q) * q
        _, rem = pdiv(f, mul(P(-q, 1), P(-q, 1)))
        rem = rem + [F(0)] * (2 - len(rem))
        assert rem[1] == u and rem[0] == v
        if u != 0 and v != 0:
            break
    Rs = pstr(P(v, u))
    cs = (" + %d" % c if c > 0 else " − %d" % -c)
    prompt = ("다항식 f(x) = x^3 + ax^2 + bx%s에 대하여 f(x)가 (%s)^2으로 나누어떨어질 때, 다음 물음에 답하시오. (단, a, b는 상수이다.) (풀이 과정을 쓰시오.)\n"
              "(1) a, b의 값을 구하시오.\n(2) f(x)를 (%s)^2으로 나누었을 때의 나머지를 구하시오.") % (cs, lin("x", p), lin("x", q))
    prompt = prompt.replace("(x)^2", "x^2")
    e2 = lc((q, "p"), (1, "q"))
    model = ("(1) f(x) = (%s)^2Q(x)로 놓으면 f(%d) = 0, f'(%d) = 0이다. %s = 0, %s = 0을 연립하면 a = %s, b = %s.\n"
             "(2) f(x) = (%s)^2Q(x) + px + q로 놓고 양변을 미분하면 f'(x) = 2(%s)Q(x) + (%s)^2Q'(x) + p이다. %s일 때 p = f'(%d) = %s, %s = f(%d) = %s에서 q = %s. 나머지는 %s."
             % (lin("x", p), p, p, lc((p * p, "a"), (p, "b"), (p ** 3 + c, "")), lc((2 * p, "a"), (1, "b"), (3 * p * p, "")), plain(a_), plain(b_),
                lin("x", q), lin("x", q), lin("x", q), "x = %d" % q, q, plain(u), e2, q, plain(ev(f, q)), plain(v), Rs)).replace("(x)^2", "x^2").replace("2(x)Q", "2xQ")
    return dict(type="essay", prompt=prompt, answer="(1) a = %s, b = %s (2) %s" % (plain(a_), plain(b_), Rs), model=model, h=60,
                keyPoints=["f(%d) = 0, f'(%d) = 0" % (p, p), "a = %s, b = %s" % (plain(a_), plain(b_)), "f'(%d) = %s, f(%d) = %s" % (q, plain(u), q, plain(ev(f, q))), Rs],
                rubric=[{"text": "f(%d) = 0, f'(%d) = 0을 세움" % (p, p), "points": 3}, {"text": "a = %s, b = %s" % (plain(a_), plain(b_)), "points": 2},
                        {"text": "(2) 나머지를 px + q로 놓고 양변을 미분하여 p = f'(%d), %s = f(%d)%s 세움" % (q, e2, q, eul(q)), "points": 3},
                        {"text": "나머지 %s" % Rs, "points": 2}],
                topic="미분을 이용한 다항식의 나눗셈", level="상")


def s16(r):
    kind = r.choice(["xy", "xy(x+y)"])
    p = r.choice([x for x in range(-3, 5) if x])
    qc = r.choice([x for x in range(-4, 5)])          # f(x+y) = f(x) + f(y) + (항) + qc  →  f(0) = −qc
    b0 = r.choice([x for x in range(-4, 5) if x])      # f'(0)
    c = r.choice([2, 3, -1, -2])
    if kind == "xy":
        f, fp, term, hterm = P(-qc, b0, F(p, 2)), P(b0, p), "xy", "xh"
        T = lambda x, y: p * x * y
    else:
        f, fp, term, hterm = P(-qc, b0, 0, F(p, 3)), P(b0, 0, p), "xy(x + y)", "xh(x + h)"
        T = lambda x, y: p * x * y * (x + y)
    for x, y in [(1, 2), (-3, 5), (F(1, 2), 7), (0, 0), (2, -2)]:
        assert ev(f, x + y) == ev(f, x) + ev(f, y) + T(x, y) + qc
    assert der(f) == fp
    one = ev(fp, 1)
    ans = ev(fp, c)
    eq = "f(x + y) = " + lc((1, "f(x)"), (1, "f(y)"), (p, term), (qc, ""))
    pterm = pstr([F(0)] + fp[1:])
    fpx = lc((1, "f'(0)"), (p, "x" if kind == "xy" else "x^2"))
    prompt = ("미분가능한 함수 f(x)가 다음 조건을 만족시킨다.\n(가) 모든 실수 x, y에 대하여 %s\n(나) f'(1) = %s\n다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) f(0)의 값을 구하시오.\n(2) 도함수의 정의를 이용하여 f'(x)를 구하고, f'(%d)의 값을 구하시오.") % (eq, plain(one), c)
    model = ("(1) x = 0, y = 0을 넣으면 f(0) = %s에서 f(0) = %d.\n"
             "(2) f(x + h) − f(x) = %s = %s이므로 f'(x)는 h → 0일 때 [[f(x + h) − f(x)/h]]의 극한값 %s이다.\n"
             "f'(1) = %s = %s이므로 f'(0) = %d. 따라서 f'(x) = %s이고 f'(%d) = %s."
             % (lc((2, "f(0)"), (qc, "")), -qc, lc((1, "f(h)"), (p, hterm), (qc, "")), lc((1, "{f(h) − f(0)}"), (p, hterm)), fpx, lc((1, "f'(0)"), (p, "")), plain(one), b0, pstr(fp), c, plain(ans)))
    return dict(type="essay", prompt=prompt, answer="(1) f(0) = %d (2) f'(x) = %s, f'(%d) = %s" % (-qc, pstr(fp), c, plain(ans)),
                model=model, h=72,
                keyPoints=["f(0) = %d" % -qc, "f'(x) = %s" % fpx, "f'(0) = %d" % b0, "f'(%d) = %s" % (c, plain(ans))],
                rubric=[{"text": "(1) x = y = 0을 넣어 f(0) = %d" % -qc, "points": 3},
                        {"text": "f(x + h) − f(x) = %s로 정리함" % lc((1, "{f(h) − f(0)}"), (p, hterm)), "points": 3},
                        {"text": "f'(x) = %s%s 얻음" % (fpx, "을" if fpx.endswith(("^2", "^3")) else eul(fpx[-1]) if fpx[-1].isdigit() else "를"), "points": 3},
                        {"text": "f'(1) = %s에서 f'(0) = %d" % (plain(one), b0), "points": 2},
                        {"text": "f'(%d) = %s" % (c, plain(ans)), "points": 3}],
                topic="도함수의 정의와 함수방정식", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
