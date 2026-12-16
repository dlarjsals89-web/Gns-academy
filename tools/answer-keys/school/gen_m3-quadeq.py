#!/usr/bin/env python3
"""중3-03 이차방정식 — ③ 응용·심화 학교 시험형 20회 생성기 (출제팀 10)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math, re

_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다(common.mc 는 한쪽 후보가 모자라면 정답을 가운데로 당긴다).
    앞의 후보(학생 실수 유형)가 먼저 쓰이고 모자랄 때만 쓰인다. 정답이 양수면 0 이하 값은 보태지 않는다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        if isinstance(ans, int) and F(step).denominator != 1:
            step = 1
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    return _mc_common(r, ans, wrong, **kw)


META = dict(unit="m3-quadeq", tag="중3-03", title="이차방정식", grade="중3")


# ---------------------------------------------------------------- 도우미 (x 한 문자 다항식: 계수 리스트 [상수, x, x^2, ...])
def pm(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return trim(out)


def pa(a, b, s=1):
    n = max(len(a), len(b))
    a, b = list(a) + [0] * (n - len(a)), list(b) + [0] * (n - len(b))
    return trim([F(x) + s * F(y) for x, y in zip(a, b)])


def trim(a):
    a = [F(x) for x in a]
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def deg(a):
    a = trim(a)
    return len(a) - 1 if a != [0] else -1


def pf(a, v="x"):
    """다항식 표기(높은 차수부터)"""
    a = trim(a)
    out = ""
    for i in range(len(a) - 1, -1, -1):
        c = a[i]
        if c == 0:
            continue
        m = "" if i == 0 else v if i == 1 else "%s^%d" % (v, i)
        t = (fs(abs(c)) if abs(c) != 1 or not m else "") + m
        out = (("−" if c < 0 else "") + t) if not out else out + (" − " if c < 0 else " + ") + t
    return out or "0"


def lf(c, v="x"):
    """(x + c) 표기"""
    return "(%s %s %s)" % (v, "+" if c > 0 else "−", fs(abs(c))) if c else v


def simp(N):
    k, m = 1, N
    for p in range(2, isqrt(N) + 1):
        while m % (p * p) == 0:
            m //= p * p; k *= p
    return k, m


def roots(a, b, c):
    a, b, c = F(a), F(b), F(c)
    D = b * b - 4 * a * c
    return D


def rootform(a, b, c, txt=True):
    """ax^2+bx+c=0 의 해 표기 (판별식 > 0, 정수 계수). 반환 (화면 표기, 정답표 표기)"""
    D = b * b - 4 * a * c
    assert D > 0
    if isqrt(D) ** 2 == D:
        r1, r2 = sorted([F(-b - isqrt(D), 2 * a), F(-b + isqrt(D), 2 * a)])
        return "x = %s 또는 x = %s" % (fs(r1), fs(r2)), "x = %s 또는 x = %s" % (plain(r1), plain(r2))
    s, d = simp(D)
    p, q, rr = -b, s, 2 * a
    if rr < 0:
        p, rr = -p, -rr
    g = math.gcd(math.gcd(abs(p), q), rr)
    p, q, rr = p // g, q // g, rr // g
    sq = ("√{%d}" % d) if q == 1 else "%d√{%d}" % (q, d)
    sqp = ("√%d" % d) if q == 1 else "%d√%d" % (q, d)
    core = ("± " + sq) if p == 0 else "%d ± %s" % (p, sq)
    corep = ("±" + sqp) if p == 0 else "%d ± %s" % (p, sqp)
    if rr == 1:
        return "x = " + core.replace("± ", "±"), "x = " + corep
    return "x = [[%s/%d]]" % (core.replace("-", "−"), rr), "x = (%s)/%d" % (corep, rr)


def eqs(a, b, c):
    return pf([c, b, a]) + " = 0"


def mcs(r, ans, wrongs):
    opts = [ans]
    for w in wrongs:
        if len(opts) == 5:
            break
        if w not in opts:
            opts.append(w)
    assert len(opts) == 5, (ans, wrongs)
    r.shuffle(opts)
    return opts, str(opts.index(ans) + 1)


def nz(lo, hi, r, ex=()):
    while True:
        v = r.randint(lo, hi)
        if v != 0 and v not in ex:
            return v


def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" font-family="sans-serif">%s</svg>'
            % (w, h, w, h, body))


# ---------------------------------------------------------------- 선택형
def q1(r):
    def mk(yes):
        while True:
            a, b, c = r.randint(1, 4), nz(-5, 5, r), nz(-6, 6, r)
            t = r.choice(["same2", "expand", "pure", "sq", "lin", "frac", "expr", "cube"]) if not yes else r.choice(["sq", "expand", "pure", "keep"])
            if t == "same2":       # x^2 이 지워짐
                L_, R_ = [c, b, a], [nz(-6, 6, r), nz(-5, 5, r, (b,)), a]
                s = "%s = %s" % (pf(L_), pf(R_))
            elif t == "expand":    # ax(x + b) = 이차식
                L_ = pm([0, a], [b, 1]); k = r.choice([a, a + 1]) if yes else a
                if yes and k == a:
                    k = a + 1
                R_ = [c, 0, k]
                s = "%sx(x %s %d) = %s" % ("" if a == 1 else a, "+" if b > 0 else "−", abs(b), pf(R_))
            elif t == "pure":
                L_, R_ = [c, 0, a], [0, b]
                s = "%s = %s" % (pf(L_), pf(R_))
            elif t == "sq":        # (x + b)^2 = ...
                L_ = pm([b, 1], [b, 1]); R_ = [c, nz(-5, 5, r)] if yes else [c, 2 * b, 1]
                s = "(x %s %d)^2 = %s" % ("+" if b > 0 else "−", abs(b), pf(R_))
            elif t == "keep":
                L_, R_ = [c, b, a], [nz(-6, 6, r), 0, a + r.choice([1, 2])]
                s = "%s = %s" % (pf(L_), pf(R_))
            elif t == "lin":
                L_, R_ = [c, b], [0]
                s = "%s = 0" % pf(L_)
            elif t == "cube":
                L_ = pm([0, 1], [b, 0, a]); R_ = [c, 0, 0, a]
                s = "x(%s) = %s" % (pf([b, 0, a]), pf(R_))
            elif t == "frac":
                return "[[1/x^2]] %s %d = 0" % ("+" if b > 0 else "−", abs(b)), False
            else:
                return pf([c, b, a]), False      # 등식이 아님
            d = deg(pa(L_, R_, -1))
            if (d == 2) == yes:
                return s, yes
    ans = mk(True)[0]
    wr = []
    while len(wr) < 8:
        w = mk(False)[0]
        if w not in wr and w != ans:
            wr.append(w)
    ch, a = mcs(r, ans, wr)
    return dict(type="mc", prompt="다음 중 x에 대한 이차방정식인 것은?", choices=ch, answer=a,
                why="모든 항을 좌변으로 옮겨 정리했을 때 (x에 대한 이차식) = 0 꼴이 되는 것: %s" % ans, topic="이차방정식의 뜻", level="하")


def q2(r):
    while True:
        rt = nz(-6, 6, r); o = nz(-8, 8, r, (rt,))
        c = rt * o; a = -(rt + o)
        if a != 0 and abs(c) <= 40:
            break
    assert rt * rt + a * rt + c == 0 and o * o + a * o + c == 0
    ask = r.choice(["other", "sum"])
    if ask == "other":
        ans, txt = o, "다른 한 근은?"
        wr = [-o, rt, -rt, o + 1, o - 1, a]
    else:
        ans, txt = a + o, "상수 a의 값과 다른 한 근의 합은?"
        wr = [a - o, a, o, a + rt, -ans, ans + 1]
    ch, an = mc(r, ans, wr)
    return dict(type="mc", prompt="이차방정식 x^2 + ax %s %d = 0의 한 근이 %d일 때, %s" % ("+" if c > 0 else "−", abs(c), rt, txt), choices=ch, answer=an,
                why="x = %d를 대입하면 a = %d. %s = %s%s = 0에서 다른 한 근은 %d." % (rt, a, pf([c, a, 1]), lf(-rt), lf(-o), o), topic="한 근이 주어진 이차방정식", level="하")


def q3(r):
    while True:
        r1, r2 = sorted(r.sample([x for x in range(-7, 8) if x], 2))
        u, v = nz(-5, 5, r), nz(-5, 5, r)
        L_ = pm([u, 1], [v, 1]); T = pm([-r1, 1], [-r2, 1])
        R_ = pa(L_, T, -1)
        if deg(R_) == 1 and R_[1] != 0 and R_[0] != 0:
            break
    eq = "%s%s = %s" % (lf(u), "^2" if u == v else lf(v), pf(R_))
    for x in (r1, r2):
        assert (x + u) * (x + v) == R_[0] + R_[1] * x
    ans = r2 - r1
    ch, a = mc(r, ans, [r1 + r2, abs(r1 + r2) + 1 if abs(r1 + r2) + 1 != ans else ans + 2, ans + 1, ans - 1, ans + 2, r1 * r2 if r1 * r2 > 0 else -r1 * r2], lo=0)
    return dict(type="mc", prompt="이차방정식 %s의 두 근 중 큰 근에서 작은 근을 뺀 값은?" % eq, choices=ch, answer=a,
                why="정리하면 %s = 0, %s%s = 0이므로 x = %d 또는 x = %d. %d − (%d) = %d." % (pf(T), lf(-r1), lf(-r2), r1, r2, r2, r1, ans),
                topic="인수분해를 이용한 풀이", level="하")


def q4(r):
    h = nz(-6, 6, r); t = r.randint(-9, 9)
    b = -2 * h
    k = h * h - t
    assert b * b - 4 * (k + t) == 0
    ans = k + h
    e = "x^2 %s %dx + k %s = 0" % ("+" if b > 0 else "−", abs(b), ("+ %d" % t) if t > 0 else ("− %d" % -t) if t < 0 else "")
    e = e.replace("k  = 0", "k = 0")
    ch, a = mc(r, ans, [k - h, k, h * h + h, k + 2 * h, ans + 1, -ans])
    return dict(type="mc", prompt="이차방정식 %s이 중근 x = m을 가질 때, k + m의 값은? (단, k는 상수)" % e, choices=ch, answer=a,
                why="(x %s %d)^2 = 0 꼴이어야 하므로 k %s = %d, k = %d, m = %d." % ("−" if h > 0 else "+", abs(h), ("+ %d" % t) if t > 0 else ("− %d" % -t) if t < 0 else "", h * h, k, h),
                topic="중근을 가질 조건", level="하")


def q5(r):
    while True:
        a, b, c = r.choice([1, 2, 3]), nz(-7, 7, r), nz(-5, 5, r)
        D = b * b - 4 * a * c
        if D > 0 and isqrt(D) ** 2 != D and math.gcd(math.gcd(a, abs(b)), abs(c)) == 1:
            break
    ans = rootform(a, b, c)[0]
    E2 = b * b + 4 * a * c
    wr = [(rootform(a, -b, c)[0], (b, D, 2 * a))]
    if E2 > 0 and isqrt(E2) ** 2 != E2:
        wr.append((rootform(a, b, -c)[0], (-b, E2, 2 * a)))
    s, d = simp(D)
    N = lambda v: ("−%d" % -v) if v < 0 else str(v)
    wr.append(("x = [[%s ± %s/%d]]" % (N(-b), "√{%d}" % D, a) if a > 1 else "x = %s ± √{%d}" % (N(-b), D), (-b, D, a)))
    wr.append(("x = [[%s ± %s/%d]]" % (N(b), "√{%d}" % D, 2 * a), (b, D, 2 * a)))
    wr.append(("x = [[%s ± %s/%d]]" % (N(-b), "√{%d}" % D, 4 * a), (-b, D, 4 * a)))
    wr.append(("x = [[%s ± %s/%d]]" % (N(-b), "√{%d}" % (E2 if E2 > 0 else D + 8), 2 * a), (-b, E2 if E2 > 0 else D + 8, 2 * a)))
    # 값이 같은 보기 빼기: (p ± √q)/r 의 값은 (p/r, q/r^2) 로 정해진다 (예: [[2 ± √{40}/6]] = [[1 ± √{10}/3]])
    vkey = lambda t: (F(t[0], t[2]), F(t[1], t[2] * t[2]))
    seen = {vkey((-b, D, 2 * a))}; wr2 = []
    for w, t in wr:
        if vkey(t) not in seen:
            seen.add(vkey(t)); wr2.append(w)
    wr = wr2
    ch, an = mcs(r, ans, wr)
    # 검산: 보기의 정답 표기를 수로 바꿔 대입
    rs = [(-b + sg * math.sqrt(D)) / (2 * a) for sg in (1, -1)]
    for x in rs:
        assert abs(a * x * x + b * x + c) < 1e-9
    return dict(type="mc", prompt="이차방정식 %s의 해는?" % eqs(a, b, c), choices=ch, answer=an,
                why="근의 공식: x = (%s ± √%d)/%d → %s" % (str(-b).replace("-", "−"), D, 2 * a, rootform(a, b, c)[1]), topic="근의 공식", level="중")


def q6(r):
    while True:
        es = []
        for _ in range(5):
            a, b, c = r.choice([1, 1, 2, 3]), r.randint(-6, 6), r.randint(-6, 6)
            if c == 0:
                c = 1
            es.append((a, b, c))
        if len(set(es)) < 5:
            continue
        signs = [b * b - 4 * a * c for a, b, c in es]
        cnt = sum(1 for d in signs if d > 0)
        if 1 <= cnt <= 4 and any(d == 0 for d in signs) + any(d < 0 for d in signs) >= 1:
            break
    lines = ["%s. %s" % ("ㄱㄴㄷㄹㅁ"[i], eqs(*e)) for i, e in enumerate(es)]
    ch, a = mc(r, cnt, [cnt + 1, cnt - 1, cnt + 2, cnt - 2, 5 - cnt], lo=-1, hi=5)
    ch = ["%s개" % x for x in ch]
    return dict(type="mc", prompt="다음 <보기>의 이차방정식 중에서 서로 다른 두 근을 갖는 것의 개수는?", box={"title": "보기", "lines": lines},
                choices=ch, answer=a, why="b^2 − 4ac의 값: " + ", ".join("%s %d" % ("ㄱㄴㄷㄹㅁ"[i], d) for i, d in enumerate(signs)) + " → 양수인 것 %d개." % cnt,
                topic="이차방정식의 근의 개수", level="중")


def q7(r):
    while True:
        r1, r2 = r.sample([x for x in range(-6, 7) if x], 2)
        k = r.choice([1, 2, 3])
        a, b = -k * (r1 + r2), k * r1 * r2
        if a != 0:
            break
    assert k * r1 * r1 + a * r1 + b == 0 and k * r2 * r2 + a * r2 + b == 0
    lead = "" if k == 1 else str(k)
    ans = a + b
    ch, an = mc(r, ans, [-a + b, a - b, (r1 + r2) + r1 * r2, -(a + b), ans + k, ans - k])
    return dict(type="mc", prompt="이차방정식 %sx^2 + ax + b = 0의 두 근이 %d, %d일 때, 상수 a, b에 대하여 a + b의 값은?" % (lead, r1, r2), choices=ch, answer=an,
                why="%s%s%s = %s이므로 a = %d, b = %d." % (lead, lf(-r1), lf(-r2), pf([b, a, k]), a, b), topic="두 근이 주어진 이차방정식", level="중")


def q8(r):
    while True:
        r1, r2 = r.sample(range(-6, 7), 2)
        R = max(r1, r2)
        cs = [c for c in range(-6, 7) if c != 0 and R + c != 0 and (R * R) % (R + c) == 0]
        if R != 0 and cs and r1 * r2 != 0:
            break
    c = r.choice(cs)
    a = -(R * R) // (R + c)
    assert R * R + a * R + c * a == 0
    if a == 0:
        return q8(r)
    e2 = "x^2 + ax %s %da = 0" % ("+" if c > 0 else "−", abs(c)) if abs(c) != 1 else "x^2 + ax %s a = 0" % ("+" if c > 0 else "−")
    ch, an = mc(r, a, [-a, a + 1, a - 1, -(min(r1, r2) ** 2) // (min(r1, r2) + c) if min(r1, r2) + c else a + 2, a * 2, a + 2])
    return dict(type="mc", prompt="이차방정식 %s의 두 근 중 큰 근이 이차방정식 %s의 한 근일 때, 상수 a의 값은?" % (eqs(1, -(r1 + r2), r1 * r2), e2),
                choices=ch, answer=an, why="큰 근은 %d. 대입하면 %d + %da %s %da = 0, a = %d." % (R, R * R, R, "+" if c > 0 else "−", abs(c), a),
                topic="이차방정식의 근의 활용", level="중")


def q9(r):
    kind = r.choice(["diag", "sum", "even", "odd"])
    if kind == "diag":
        n = r.randint(6, 20); D = n * (n - 3) // 2
        txt = "대각선의 개수가 %d인 다각형은 몇 각형인가? (n각형의 대각선의 개수는 [[n(n − 3)/2]]이다.)" % D
        ans = n; sols = [x for x in range(4, 100) if x * (x - 3) == 2 * D]
        wr = [n + 1, n - 1, n + 2, D // n + 3, n - 3]
        fm = lambda v: "%d각형" % v
        why = "n(n − 3) = %d, (n − %d)(n + %d) = 0, n = %d." % (2 * D, n, n - 3, n)
    elif kind == "sum":
        n = r.randint(8, 25); S = n * (n + 1) // 2
        txt = "1부터 n까지의 자연수의 합은 [[n(n + 1)/2]]이다. 합이 %d이 되려면 1부터 얼마까지 더해야 하는가?" % S
        ans = n; sols = [x for x in range(1, 100) if x * (x + 1) == 2 * S]
        wr = [n + 1, n - 1, n + 2, n - 2, 2 * n]
        fm = str
        why = "n(n + 1) = %d, (n − %d)(n + %d) = 0, n = %d." % (2 * S, n, n + 1, n)
    else:
        n = r.randint(4, 15) * 2 + (0 if kind == "even" else 1)
        Pp = n * (n + 2)
        txt = "연속하는 두 양의 %s의 곱이 %d일 때, 이 두 수의 합은?" % ("짝수" if kind == "even" else "홀수", Pp)   # '양의' 없으면 음수 쌍도 답이 된다
        ans = 2 * n + 2; sols = [x for x in range(1, 100) if x * (x + 2) == Pp and x % 2 == n % 2]
        wr = [ans + 2, ans - 2, ans + 4, n + 2, ans - 4]
        fm = str
        why = "작은 수를 x라 하면 x(x + 2) = %d, x = %d이므로 %d + %d = %d." % (Pp, n, n, n + 2, ans)
    assert len(sols) == 1 and (sols[0] == ans or kind in ("even", "odd"))
    ch, a = mc(r, ans, wr, lo=0)
    ch = [fm(int(c)) for c in ch]
    return dict(type="mc", prompt=txt, choices=ch, answer=a, why=why, topic="이차방정식의 활용(수)", level="중상")


def road_fig(W, H):
    sc = min(200 / W, 110 / H)
    w, h = W * sc, H * sc
    x0, y0 = 40, 18
    rw = max(10, 0.12 * min(w, h))
    vx = x0 + w * 0.42; hy = y0 + h * 0.55
    b = ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e8e8e8" stroke="#000"/>' % (x0, y0, w, h),
         '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff" stroke="#000"/>' % (vx, y0, rw, h),
         '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff" stroke="#000"/>' % (x0, hy, w, rw),
         '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff" stroke="none"/>' % (vx + 0.5, hy + 0.5, rw - 1, rw - 1),
         '<text x="%.1f" y="%.1f" text-anchor="middle">%d m</text>' % (x0 + w / 2, y0 + h + 14, W),
         '<text x="%.1f" y="%.1f" text-anchor="end">%d m</text>' % (x0 - 3, y0 + h / 2 + 4, H),
         '<text x="%.1f" y="%.1f" text-anchor="middle">x m</text>' % (vx + rw / 2, y0 - 2),
         '<text x="%.1f" y="%.1f">x m</text>' % (x0 + w + 3, hy + rw / 2 + 4)]
    return svg(int(x0 + w + 34), int(y0 + h + 22), "".join(b))


def q10(r):
    while True:
        W, H = r.randint(15, 40), r.randint(12, 30)
        x = r.randint(1, 7)
        if W != H and x < min(W, H) // 3:
            break
    A = (W - x) * (H - x)
    sols = [t for t in range(1, min(W, H)) if (W - t) * (H - t) == A]
    assert sols == [x] and (W + H - x) > min(W, H)
    ch, a = mc(r, x, [x + 1, x - 1 if x > 1 else x + 3, x * 2 if x * 2 != x + 2 else x + 4] + ([W + H - x] if r.random() < 0.5 else []) + [x + 2, x - 2, x - 3, x + 3, x - 4], lo=0)
    return dict(type="mc", prompt=("그림과 같이 가로의 길이가 %d m, 세로의 길이가 %d m인 직사각형 모양의 땅에 폭이 x m로 일정한 길을 가로, 세로로 내었다. "
                                   "길을 제외한 땅(색칠한 부분)의 넓이가 %d m^2일 때, x의 값은?") % (W, H, A),
                figure=road_fig(W, H), choices=ch, answer=a,
                why="길을 한쪽으로 모으면 (%d − x)(%d − x) = %d, x^2 − %dx + %d = 0, (x − %d)(x − %d) = 0. 0 < x < %d이므로 x = %d." % (
                    W, H, A, W + H, W * H - A, x, W + H - x, min(W, H), x),
                topic="이차방정식의 활용(도형)", level="중상")


def q11(r):
    while True:
        a, b = nz(-4, 4, r), r.randint(-9, 9)
        cond = r.choice(["두 근", "중근 아님 근 없음"])
        # D/4 = (k+a)^2 − (k^2 + b) = 2ak + a^2 − b
        if cond == "두 근":
            ks = [k for k in range(-60, 61) if (k + a) ** 2 - (k * k + b) > 0]
            txt = "서로 다른 두 근을 갖도록"
        else:
            ks = [k for k in range(-60, 61) if (k + a) ** 2 - (k * k + b) < 0]
            txt = "근을 갖지 않도록"
        if not ks:
            continue
        if min(ks) > -60:
            ask, ans = "가장 작은 정수 k", min(ks)
        else:
            ask, ans = "가장 큰 정수 k", max(ks)
        if abs(ans) <= 15:
            break
    e = "x^2 %s 2(k %s %d)x + k^2 %s = 0" % ("+", "+" if a > 0 else "−", abs(a), ("+ %d" % b) if b > 0 else ("− %d" % -b) if b < 0 else "")
    e = e.replace("k^2  = 0", "k^2 = 0")
    bound = F(b - a * a, 2 * a)
    ch, an = mc(r, ans, [ans + 1, ans - 1, ans + 2, ans - 2, -ans])
    return dict(type="mc", prompt="x에 대한 이차방정식 %s이 %s 하는 %s의 값은?" % (e, txt, ask), choices=ch, answer=an,
                why="(짝수 공식의 판별) (k %s %d)^2 − (k^2 %s) = %dk %s %d %s 0, k %s %s → %s = %d." % (
                    "+" if a > 0 else "−", abs(a), ("+ %d" % b) if b > 0 else ("− %d" % -b) if b < 0 else "+ 0", 2 * a,
                    "+" if a * a - b >= 0 else "−", abs(a * a - b), ">" if cond == "두 근" else "<",
                    (">" if (2 * a > 0) == (cond == "두 근") else "<"), plain(bound), ask, ans),
                topic="근의 개수와 판별식", level="상")


def q12(r):
    m = nz(-5, 5, r)
    kind = r.choice(["diff", "ratio"])
    if kind == "diff":
        d = r.randint(1, 6)
        avals = {m + d, m - d}
        txt = "두 근의 차가 %d일 때" % d
        why = "인수분해하면 (x − a)(x %s %d) = 0, 두 근 a, %d. |a − (%d)| = %d에서 a = %d 또는 a = %d." % ("−" if m > 0 else "+", abs(m), m, m, d, m + d, m - d)
    else:
        k = r.choice([2, 3])
        avals = {F(k * m), F(m, k)}
        txt = "한 근이 다른 근의 %d배일 때" % k
        why = "두 근 a, %d. a = %d × %d 또는 %d = %d × a에서 a = %s 또는 a = %s." % (m, k, m, m, k, plain(F(k * m)), plain(F(m, k)))
    # 검산: 각 a 값에 대해 방정식의 두 근을 직접 구해 조건 확인
    for av in avals:
        rs = sorted([F(av), F(m)])
        assert rs[0] != rs[1]
        if kind == "diff":
            assert rs[1] - rs[0] == d
    ans = sum(F(x) for x in avals)
    e = "x^2 − (a %s %d)x %s %da = 0" % ("+" if m > 0 else "−", abs(m), "+" if m > 0 else "−", abs(m)) if abs(m) != 1 else \
        "x^2 − (a %s 1)x %s a = 0" % ("+" if m > 0 else "−", "+" if m > 0 else "−")
    wr = [ans + 1, ans - 1, -ans, max(avals), min(avals), ans * 2 if ans else 3]
    ch, an = mc(r, ans, wr)
    return dict(type="mc", prompt="x에 대한 이차방정식 %s의 %s, 모든 상수 a의 값의 합은?" % (e, txt), choices=ch, answer=an, why=why,
                topic="인수분해를 이용한 근의 조건", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    while True:
        a, b = r.randint(4, 20), r.randint(2, 15)
        if a > b:
            break
    Pm, A = 2 * (a + b), a * b
    sols = [x for x in range(1, Pm) if x * (Pm // 2 - x) == A and x > Pm // 2 - x]
    assert sols == [a]
    return dict(type="short", prompt="둘레의 길이가 %d cm이고 넓이가 %d cm^2인 직사각형이 있다. 가로의 길이가 세로의 길이보다 길 때, 가로의 길이를 구하시오." % (Pm, A),
                answer=str(a), accept=[str(a), "%dcm" % a, "%d cm" % a], unit="cm",
                why="가로를 x cm라 하면 x(%d − x) = %d, x^2 − %dx + %d = 0, (x − %d)(x − %d) = 0. 가로 > 세로이므로 %d." % (Pm // 2, A, Pm // 2, A, a, b, a),
                topic="이차방정식의 활용(도형)", level="중")


def s14(r):
    while True:
        p, q, s = nz(-4, 4, r), nz(-4, 4, r), r.randint(-6, 6)
        rt = nz(-5, 5, r)
        if rt + q == 0 or (rt * rt + p * rt + s) % (rt + q):
            continue
        a = -(rt * rt + p * rt + s) // (rt + q)
        B, Cc = a + p, q * a + s
        o_num = Cc
        if rt == 0 or Cc % rt:
            continue
        o = Cc // rt
        if o != rt and a != 0 and rt * rt + B * rt + Cc == 0 and o * o + B * o + Cc == 0:
            break
    def coef(c, var):
        if c == 1:
            return var
        if c == -1:
            return "−" + var
        return "%d%s" % (c, var)
    e = "x^2 + (a %s %d)x %s %s %s = 0" % ("+" if p > 0 else "−", abs(p), "+" if q > 0 else "−", (str(abs(q)) + "a") if abs(q) != 1 else "a",
                                           (("+ %d" % s) if s > 0 else ("− %d" % -s)) if s else "")
    e = e.replace("a  = 0", "a = 0")
    prompt = "x에 대한 이차방정식 %s의 한 근이 %d일 때, 상수 a의 값과 다른 한 근을 구하시오. (풀이 과정을 쓰시오.)" % (e, rt)
    model = "x = %d를 대입하면 %d + %s(a %s %d) %s %s = 0에서 a = %d. 주어진 방정식은 %s = 0, %s%s = 0이므로 다른 한 근은 x = %d." % (
        rt, rt * rt, "" if rt == 1 else "−" if rt == -1 else "(−%d)" % -rt if rt < 0 else str(rt), "+" if p > 0 else "−", abs(p), ("+ %da" % q) if q > 0 else ("− %da" % -q), (("+ %d" % s) if s > 0 else ("− %d" % -s)) if s else "+ 0",
        a, pf([Cc, B, 1]), lf(-rt), lf(-o), o)
    return dict(type="essay", prompt=prompt, answer="a = %d, 다른 한 근 x = %d" % (a, o), h=42, model=model,
                keyPoints=["x = %d 대입" % rt, "a = %d" % a, "%s = 0" % pf([Cc, B, 1]), "다른 한 근 %d" % o],
                rubric=[{"text": "x = %d 을 대입하여 a = %d 를 구함" % (rt, a), "points": 4},
                        {"text": "방정식 %s = 0 을 풀어 다른 한 근 x = %d 를 구함" % (pf([Cc, B, 1]), o), "points": 4}],
                topic="한 근이 주어진 이차방정식", level="중상")


def s15(r):
    while True:
        A, B, Cc = r.randint(1, 5), nz(-8, 8, r), nz(-8, 8, r)
        D = B * B - 4 * A * Cc
        if D <= 0 or math.gcd(math.gcd(A, abs(B)), abs(Cc)) != 1:
            continue
        Lm = r.choice([6, 12, 4, 10, 10, 8])
        cs = [F(A, Lm), F(B, Lm), F(Cc, Lm)]
        if sum(1 for c in cs if c.denominator > 1) >= 2:
            break
    if Lm == 10:
        def d1(c):
            return ("%g" % float(c)).replace("-", "−")
        e = "%sx^2 %s %sx %s %s = 0" % (d1(cs[0]), "+" if B > 0 else "−", d1(abs(cs[1])), "+" if Cc > 0 else "−", d1(abs(cs[2])))
        for c in cs:
            assert (c * 10).denominator == 1
    else:
        e = pf([cs[2], cs[1], cs[0]]) + " = 0"
    ans_d, ans_p = rootform(A, B, Cc)
    eq_int = eqs(A, B, Cc)
    prompt = "이차방정식 %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 계수가 모두 정수가 되도록 양변에 알맞은 수를 곱하여 정리하시오.\n(2) 이차방정식의 해를 구하시오." % e
    model = "(1) 양변에 %d을 곱하면 %s. (2) 근의 공식에 a = %d, b = %d, c = %d를 대입하면 x = (−(%d) ± √%d)/%d이므로 %s." % (
        Lm, eq_int, A, B, Cc, B, D, 2 * A, ans_p)
    for sg in (1, -1):
        x = (-B + sg * math.sqrt(D)) / (2 * A)
        assert abs(float(cs[0]) * x * x + float(cs[1]) * x + float(cs[2])) < 1e-9
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (eq_int, ans_p), h=50, model=model,
                keyPoints=["양변 × %d" % Lm, eq_int, "b^2 − 4ac = %d" % D, ans_p],
                rubric=[{"text": "(1) 양변에 %d 을 곱하여 %s 로 정리함(양변에 같은 수를 더 곱한 식·항의 순서만 다른 식도 인정)" % (Lm, eq_int), "points": 4},
                        {"text": "근의 공식에 바르게 대입함 (b^2 − 4ac = %d)" % D, "points": 3},
                        {"text": "(2) 해 %s" % ans_p, "points": 3}],
                topic="계수가 분수·소수인 이차방정식", level="상")


def s16(r):
    while True:
        T, s = r.randint(3, 8), r.randint(0, 3)
        if T - s < 3:
            continue
        v, h0 = 5 * (T - s), 5 * T * s
        t1 = r.randint(1, (T - s - 1) // 2) if (T - s - 1) // 2 >= 1 else 0
        if t1 == 0:
            continue
        t2 = (T - s) - t1
        if t2 == t1:
            continue
        H = -5 * t1 * t1 + v * t1 + h0
        break
    h = lambda t: -5 * t * t + v * t + h0
    assert h(t1) == H and h(t2) == H and h(T) == 0 and (s == 0 or h(-s) == 0)
    hs = "%dt − 5t^2" % v if h0 == 0 else "%d + %dt − 5t^2" % (h0, v)
    where = "지면에서" if h0 == 0 else "지면으로부터 높이가 %d m인 건물 옥상에서" % h0
    prompt = ("%s 똑바로 위로 던진 공의 t초 후의 지면으로부터의 높이는 (%s) m이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 공의 높이가 %d m가 되는 것은 던진 지 몇 초 후인지 모두 구하시오.\n(2) 공이 지면에 떨어지는 것은 던진 지 몇 초 후인지 구하시오.") % (where, hs, H)
    q1c = H - h0
    model = ("(1) %s = %d에서 5t^2 − %dt %s %d = 0, t^2 − %dt + %d = 0, (t − %d)(t − %d) = 0이므로 %d초 후와 %d초 후. "
             "(2) %s = 0에서 t^2 − %dt %s %d = 0, (t − %d)(t %s %d) = 0. t > 0이므로 %d초 후.") % (
        hs, H, v, "+" if q1c > 0 else "−", abs(q1c), T - s, t1 * t2, t1, t2, t1, t2,
        hs, T - s, "−" if h0 > 0 else "−", T * s, T, "+" if s > 0 else "−", s, T)
    model = model.replace("t^2 − %dt − 0 = 0" % (T - s), "t^2 − %dt = 0" % (T - s)).replace("(t − %d)(t − 0)" % T, "t(t − %d)" % T)
    return dict(type="essay", prompt=prompt, answer="(1) %d초 후, %d초 후 (2) %d초 후" % (t1, t2, T), h=66, model=model,
                keyPoints=["%s = %d" % (hs, H), "t = %d, %d" % (t1, t2), "%s = 0" % hs, "t = %d (t > 0)" % T],
                rubric=[{"text": "(1) 이차방정식 %s = %d 을 세움" % (hs, H), "points": 3},
                        {"text": "(t − %d)(t − %d) = 0 으로 풀이함" % (t1, t2), "points": 3},
                        {"text": "%d초 후, %d초 후를 모두 구함(하나만 쓰면 2점)" % (t1, t2), "points": 3},
                        {"text": "(2) %s = 0 을 세워 풂" % hs, "points": 2},
                        {"text": "t > 0 인 해만 택하여 %d초 후" % T, "points": 3}],
                topic="이차방정식의 활용(높이)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]


# ---------------------------------------------------------------- 표기 다듬기(조사·부호) — 모든 글에 적용
import re as _re
_BAT = set("013678")          # 영 일 삼 육 칠 팔 → 받침 있음
_RIEUL = set("178")           # 일 칠 팔 → ㄹ 받침
_LET_BAT = set("lmnrLMNR")    # 엘 엠 엔 알
_LET_RIEUL = set("lrLR")


def _tail(s):
    """조사 앞 수식의 마지막 소리: (받침 있음, ㄹ 받침)"""
    s = s.rstrip()
    if _re.search(r"\^\(?[\w+−-]+\)?$", s):           # x^2 → 제곱
        return True, False
    if _re.search(r"(?:\d|\bx|\))\s?m$", s) or s.endswith("cm") or s.endswith("km"):   # 단위 m, cm, km (미터) — "x m로"
        return False, False
    while s.endswith("}") and s[:-1].rstrip().endswith("]]"):     # √{[[90/x]]} → 분수 [[90/x]] 의 분자(구십)로 판정
        s = s[:-1].rstrip()
    if s.endswith("]]"):
        m = _re.search(r"\[\[([^\[\]]*?)/[^\[\]]*\]\]$", s)
        if m:
            return _tail(m.group(1))
    while s and s[-1] in ")}]":
        s = s[:-1].rstrip()
    if not s:
        return False, False
    if _re.search(r"\^\(?[\w+−-]+\)?$", s):           # √{(a + 2)^2} → 제곱
        return True, False
    c = s[-1]
    if c.isdigit():
        return c in _BAT, c in _RIEUL
    if c in _LET_BAT:
        return True, c in _LET_RIEUL
    return False, False


_PAIR = {"이": ("이", "가"), "가": ("이", "가"), "을": ("을", "를"), "를": ("을", "를"), "은": ("은", "는"), "는": ("은", "는"),
         "과": ("과", "와"), "와": ("과", "와")}


def fix_josa(t):
    def rep(m):
        body, sp, j = m.group(1), m.group(2), m.group(3)
        if sp and (j == "이" or _re.search(r"\(\d+\)$", m.string[:m.end(1)])):   # "(1) 이 직사각형", "x = 2 이 때" — 지시어 '이'·소문항 번호는 조사가 아니다
            return m.group(0)
        bat, rieul = _tail(m.string[:m.end(1)])
        if j in ("으로", "로"):
            jj = "로" if (not bat or rieul) else "으로"
        else:
            jj = _PAIR[j][0] if bat else _PAIR[j][1]
        return body + jj
    return _re.sub(r"((?:\[\[[^\[\]]*\]\]|[0-9A-Za-z)}°\]π^]+))(\s?)(으로|로|이|가|을|를|은|는|과|와)(?=[\s,.)?]|$)", rep, t)


def fix_sign(t):
    t = _re.sub(r"\+ [-−](?=[\d\[(√a-z])", "− ", t)
    t = _re.sub(r"[−-] [-−](?=[\d\[(√a-z])", "+ ", t)
    t = _re.sub(r"([×÷]) [-−](\d+(?:/\d+)?)", r"\1 (−\2)", t)
    t = _re.sub(r"(?<![\d.\w/])1(?=[a-z](?![a-z]))", "", t)
    t = _re.sub(r" \+ 0(?![\w./(^])", "", t)
    return t


def _pol(t, sign=True):
    if not isinstance(t, str) or t.startswith("<svg"):
        return t
    t = fix_sign(t) if sign else t
    return fix_josa(t)


def polish(g):
    def w(r):
        it = g(r)
        for k in ("prompt", "why", "model", "answer"):
            if k in it:
                it[k] = _pol(it[k])
        if "choices" in it:
            it["choices"] = [_pol(c, sign=False) for c in it["choices"]]
        if "keyPoints" in it:
            it["keyPoints"] = [_pol(x) for x in it["keyPoints"]]
        if "rubric" in it:
            it["rubric"] = [dict(x, text=_pol(x["text"])) for x in it["rubric"]]
        if it.get("box"):
            it["box"] = dict(it["box"], lines=[_pol(x, sign=False) for x in it["box"]["lines"]])
        return it
    return w



# ---- 정답 번호가 ②·③에 몰리지 않게 (12/15 추가 점검) ----
# 회차마다 '정답이 놓일 번호'를 먼저 고르게 뽑고, 그 번호에 정답이 오는 문제가 나올 때까지 같은 문항을 다시 만든다.
# 보기는 손대지 않으므로(억지 오답을 끼워 넣지 않음) 오답은 모두 원래의 '학생 실수' 유형 그대로다.
def balanced(g, tries=150):
    def w(r):
        want = str(r.randrange(5) + 1)
        first = None
        for _ in range(tries):
            try:
                it = g(r)
            except AssertionError:      # 보기 5개를 못 채운 드문 조합 — 다시 뽑는다
                continue
            if it.get("type") != "mc" or it.get("answer") == want:
                return it
            first = first or it
        return first
    return w


GEN = [polish(balanced(g)) for g in GEN]
if __name__ == "__main__":
    run(META, GEN)
