#!/usr/bin/env python3
"""대수-04 「삼각함수의 그래프」(s-trigfn) ④ 도전·킬러 20회분 — 2층 킬러 출제 K1팀 (2026-12-18).
범위: 사인·코사인·탄젠트 그래프, 주기·최대·최소, a sin(bx + c) + d, 평행이동·대칭, π/2 ± θ 등의 성질, 교점 개수.
1~4번 5지선다, 5~10번 단답형(0~999 자연수). 모든 정답은 코드로 계산·전수 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_chal, fs, plain, F
import math
import sympy as sp

META = dict(unit="s-trigfn", tag="대수-04", title="삼각함수의 그래프", grade="대수")
# ---- K1팀 ④ 도전 공용 조각 (각 생성기에 복사해 둔다 — 공용 모듈을 새로 만들지 않기 위해) ----
_SLOT = [0, 0, 0, 0, 0]


def mcx(r, ans, cands):
    """ans·cands = (값, 보기 글) 쌍. 값 순서로 보기 5개를 늘어놓고, 정답 자리(①~⑤)는 지금까지 덜 쓰인 자리부터."""
    v0 = float(ans[0])
    seen = {ans[1]}
    lows, highs = [], []
    for v, s in cands:
        if s in seen or abs(float(v) - v0) < 1e-9 or any(abs(float(v) - float(w)) < 1e-9 for w, _ in lows + highs):
            continue
        seen.add(s)
        (lows if float(v) < v0 else highs).append((v, s))
    lows.sort(key=lambda x: -float(x[0])); highs.sort(key=lambda x: float(x[0]))
    feas = [t for t in range(5) if len(lows) >= t and len(highs) >= 4 - t]
    assert feas, ("보기 후보 부족", ans, cands)
    m = min(_SLOT[t] for t in feas)
    t = r.choice([t for t in feas if _SLOT[t] == m])
    _SLOT[t] += 1
    pick = r.sample(lows[:t + 1], t) + r.sample(highs[:5 - t], 4 - t)
    opts = sorted(pick + [ans], key=lambda x: float(x[0]))
    return [s for _, s in opts], str(opts.index(ans) + 1)


def jo(n, a, b):
    return a if str(n)[-1] in "013678" else b


def sfr(v):
    v = F(v)
    return ("−" + fs(-v)) if v < 0 else fs(v)


def pi_str(fr):
    fr = F(fr)
    if fr == 1:
        return "π"
    if fr.denominator == 1:
        return "%dπ" % fr.numerator
    return "[[%sπ/%d]]" % ("" if fr.numerator == 1 else fr.numerator, fr.denominator)


def sym_str(e):
    """sympy 값 → 시험지 표기 (정수·분수·a + b√c 꼴)"""
    e = sp.nsimplify(sp.simplify(e))
    if e.is_Rational:
        return sfr(F(int(e.p), int(e.q)))
    num, den = sp.fraction(sp.together(e))
    num = sp.expand(num)
    rat = num.as_coeff_add()[0]
    rest = num - rat
    c, s = rest.as_coeff_Mul()
    assert s.is_Pow and s.exp == sp.Rational(1, 2), e
    rad = int(s.base)
    c = int(c); rat = int(rat); den = int(den)
    if den < 0:
        c, rat, den = -c, -rat, -den
    rpart = ("" if abs(c) == 1 else str(abs(c))) + "√{%d}" % rad
    if rat == 0:
        top = rpart; sg = "−" if c < 0 else ""
        return sg + (top if den == 1 else "[[%s/%d]]" % (top, den))
    top = "%d %s %s" % (rat, "+" if c > 0 else "−", rpart)
    return top if den == 1 else "[[%s/%d]]" % (top, den)


def crossings(f, lo, hi, n=400000):
    """[lo, hi] 에서 f 의 근(부호 바뀜) 수 — 접하는 근이 없는지(극값 |f| > 1e-4)도 확인"""
    xs = [lo + (hi - lo) * i / n for i in range(n + 1)]
    ys = [f(x) for x in xs]
    cnt = 0
    for i in range(n):
        if ys[i] == 0:
            cnt += 1
        elif ys[i] * ys[i + 1] < 0:
            cnt += 1
        if 0 < i and abs(ys[i]) < abs(ys[i - 1]) and abs(ys[i]) < abs(ys[i + 1]) and ys[i - 1] * ys[i + 1] > 0 and ys[i] * ys[i - 1] > 0:
            assert abs(ys[i]) > 1e-4, ("접할 뻔함", xs[i])
    if ys[n] == 0:
        cnt += 1
    return cnt


# 1. 최대·최소·주기로 정한 a sin bx + c 의 값
SPEC = [(F(1, 6)), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(5, 6), F(1), F(7, 6), F(5, 4), F(4, 3), F(3, 2), F(5, 3), F(7, 4), F(11, 6)]


def q1(r):
    while True:
        A = r.randint(1, 5); c = r.randint(-3, 5); b = r.randint(2, 6); neg = r.random() < 0.5
        a = -A if neg else A
        fn = r.choice(["sin", "cos"])
        # 묻는 점 x0 = (π/b)·u, b x0 = uπ 가 특수각이 되게
        u = r.choice(SPEC)
        x0 = F(u, b)
        val = sp.nsimplify(a * (sp.sin if fn == "sin" else sp.cos)(sp.pi * sp.Rational(u.numerator, u.denominator)) + c)
        if not (sp.nsimplify(val).is_Rational or len(sp.Add.make_args(sp.expand(val))) <= 2):
            continue
        if sp.simplify(val - c) == 0:
            continue
        break
    M, m = A + c, -A + c
    per = F(2, b)
    pr = "함수 f(x) = a %s bx + c의 최댓값이 %s, 최솟값이 %s이고 주기가 %s이다. %s일 때, f(%s)의 값은? (단, a, b, c는 상수이고 b > 0이다.)" % (fn, sfr(M), sfr(m), pi_str(per), "a < 0" if neg else "a > 0", pi_str(x0))
    ans = (float(val), sym_str(val))
    alts = []
    for aa in (a, -a):
        for cc in (c, -c, c + 1):
            for f2 in (sp.sin, sp.cos):
                v = sp.nsimplify(aa * f2(sp.pi * sp.Rational(u.numerator, u.denominator)) + cc)
                try:
                    alts.append((float(v), sym_str(v)))
                except AssertionError:
                    pass
    alts += [(float(val) + d, sym_str(val + d)) for d in (-2, -1, 1, 2, 3, -3)]
    ch, aa_ = mcx(r, ans, alts)
    return dict(type="mc", prompt=pr, choices=ch, answer=aa_, topic="y = a sin bx + c 꼴의 최대·최소·주기",
                why="|a| = [[%s − (%s)/2]] = %d, c = %d, [[2π/b]] = %s → b = %d, a = %s → f(%s) = %s" % (sfr(M), sfr(m), A, c, pi_str(per), b, sfr(a), pi_str(x0), ans[1]))


# 2. 도(°) 단위 제곱합 + 로그탄젠트 합
def q2(r):
    d = r.choice([1, 2, 3, 5, 6, 9, 10, 15, 18])
    n = 90 // d          # 항: d°, 2d°, …, (n−1)d°
    fn = r.choice(["sin", "cos"]); to90 = r.random() < 0.4; withlog = r.random() < 0.6
    last = (n if to90 else n - 1) * d
    kk = n if to90 else n - 1
    # 짝짓기 공식: (n − 1)개 항의 합 = (n − 1)/2, 90° 항(sin² 90° = 1, cos² 90° = 0)을 더한다
    ans = F(n - 1, 2) + (0 if not to90 else (1 if fn == "sin" else 0))
    fl = sum(((math.sin if fn == "sin" else math.cos)(math.pi * k * d / 180)) ** 2 for k in range(1, kk + 1))
    if withlog:
        fl += sum(math.log10(math.tan(math.pi * k * d / 180)) for k in range(1, n))
    assert abs(fl - float(ans)) < 1e-9
    seq = "%s^2 %d° + %s^2 %d° + ⋯ + %s^2 %d°" % (fn, d, fn, 2 * d, fn, last)
    if withlog:
        seq2 = " + log(tan %d°) + log(tan %d°) + ⋯ + log(tan %d°)" % (d, 2 * d, 90 - d)
    else:
        seq2 = ""
    pr = "%s%s의 값은?" % (seq, seq2)
    k = (n if to90 else n - 1)
    cands = [(F(k, 2) + F(j, 2), fs(F(k, 2) + F(j, 2))) for j in range(-6, 7) if j and F(k, 2) + F(j, 2) > 0] + [(F(k), fs(F(k)))]
    ch, a = mcx(r, (ans, fs(ans)), cands)
    return dict(type="mc", prompt=pr, choices=ch, answer=a, topic="π/2 − θ 의 삼각함수",
                why="%s(90° − θ) = %s θ 로 양 끝을 짝지으면 %s^2 θ + %s^2(90° − θ) = 1%s → 합 %s" % ("sin" if fn == "cos" else "cos", fn, fn, fn, (", tan θ × tan(90° − θ) = 1 이라 로그 합은 0" if withlog else ""), fs(ans)))


# 3. y = sin πx (또는 cos πx) 와 직선 y = x/N 의 교점
def q3(r):
    N = r.randint(4, 14); fn = r.choice(["sin", "sin", "cos"]); k = r.choice([1, 1, 2])
    f = (lambda x: math.sin(math.pi * x) - x / (k * N)) if fn == "sin" else (lambda x: math.cos(math.pi * x) - x / (k * N))
    cnt = crossings(f, -k * N - 1, k * N + 1, 200000 * k)
    line = "[[x/%d]]" % (k * N)
    pr = "곡선 y = %s πx와 직선 y = %s의 교점의 개수는?" % (fn, line)
    ch, a = mcx(r, (cnt, str(cnt)), [(cnt + d, str(cnt + d)) for d in (-4, -3, -2, -1, 1, 2, 3, 4) if cnt + d > 0])
    return dict(type="mc", prompt=pr, choices=ch, answer=a, topic="그래프의 교점 개수",
                why="직선은 −%d ≤ x ≤ %d에서만 −1 이상 1 이하 → 주기 2마다 산·골에서 교점을 세면 %d" % (k * N, k * N, cnt))


# 4. sin(πx/a) = t (또는 cos) 의 실근의 합 (대칭)
TV = [F(1, 3), F(2, 5), F(1, 4), F(3, 5), F(-1, 3), F(-2, 5), F(-1, 4), F(2, 3)]


def q4(r):
    a = r.choice([1, 2, 3, 4, 6]); m = r.randint(2, 4); t = r.choice(TV); fn = r.choice(["sin", "cos"])
    L = 2 * a * m
    g = (lambda x: math.sin(math.pi * x / a) - float(t)) if fn == "sin" else (lambda x: math.cos(math.pi * x / a) - float(t))
    # 수치로 근을 찾아 합
    n = 200000; xs = [L * i / n for i in range(n + 1)]
    roots = []
    for i in range(n):
        if g(xs[i]) * g(xs[i + 1]) < 0:
            lo, hi = xs[i], xs[i + 1]
            for _ in range(60):
                mid = (lo + hi) / 2
                if g(lo) * g(mid) <= 0:
                    hi = mid
                else:
                    lo = mid
            roots.append((lo + hi) / 2)
    tot = sum(roots)
    ans = round(tot)
    assert abs(tot - ans) < 1e-6 and len(roots) == 2 * m
    # 대칭으로 다시: sin 은 꼭짓점 a/2 + 2aj (t>0) 또는 3a/2 + 2aj (t<0), cos 은 전체가 x = am 대칭
    if fn == "sin":
        assert ans == sum((a if t > 0 else 3 * a) + 4 * a * j for j in range(m))
    else:
        assert ans == 2 * m * a * m
    arg = "[[πx/%d]]" % a if a > 1 else "πx"
    pr = "0 ≤ x ≤ %d에서 방정식 %s %s = %s의 모든 실근의 합은?" % (L, fn, arg, sfr(t))
    ch, aa = mcx(r, (ans, str(ans)), [(ans + d * a, str(ans + d * a)) for d in (-4, -3, -2, -1, 1, 2, 3, 4) if ans + d * a > 0] + [(ans // 2, str(ans // 2)), (2 * ans, str(2 * ans))])
    return dict(type="mc", prompt=pr, choices=ch, answer=aa, topic="그래프의 대칭과 실근의 합",
                why="주기 %d, 실근 %d개. 그래프의 대칭축을 기준으로 두 근씩 짝지어 더하면 %d" % (2 * a, 2 * m, ans))


# 5. y = a cos bx 와 y = k 의 교점 개수가 n 인 (a, b)
def q5(r):
    while True:
        k = r.randint(1, 4); A = r.randint(6, 10); B = r.randint(5, 10); n = r.randint(4, 12)
        cnt = 0
        for a in range(1, A + 1):
            for b in range(1, B + 1):
                c = 2 * b if a > k else (b + 1 if a == k else 0)
                cnt += c == n
        if cnt >= 2:
            break
    pr = "%d 이하의 자연수 a와 %d 이하의 자연수 b에 대하여 0 ≤ x ≤ 2π에서 곡선 y = a cos bx와 직선 y = %d의 교점의 개수가 %d%s 되도록 하는 순서쌍 (a, b)의 개수를 구하시오." % (A, B, k, n, jo(n, "이", "가"))
    return dict(type="short", prompt=pr, answer=str(cnt), topic="그래프의 교점 개수",
                why="a > %d이면 한 주기에 2개씩 2b개, a = %d이면 최댓값에서만 b + 1개(양 끝 포함), a < %d이면 0개 → 개수 %d인 (a, b) = %d개" % (k, k, k, n, cnt))


# 6. sin²x + p cos x + q 꼴의 최대·최소 (치환)
XR = [("0 ≤ x ≤ [[π/2]]", 0, 1), ("[[π/2]] ≤ x ≤ π", -1, 0), ("0 ≤ x ≤ 2π", -1, 1), ("[[π/2]] ≤ x ≤ [[3π/2]]", -1, 0), ("0 ≤ x ≤ π", -1, 1)]
XRS = [("0 ≤ x ≤ [[π/2]]", 0, 1), ("π ≤ x ≤ 2π", -1, 0), ("0 ≤ x ≤ 2π", -1, 1), ("[[π/2]] ≤ x ≤ π", 0, 1), ("[[3π/2]] ≤ x ≤ 2π", -1, 0)]


def q6(r):
    while True:
        kind = r.choice(["c", "s"])
        rg, t1, t2 = r.choice(XR if kind == "c" else XRS)
        p = r.choice([-6, -4, -2, 2, 4, 6, 8]); q = r.randint(-3, 8)
        # kind c: y = sin²x + p cos x + q = −t² + p t + 1 + q (t = cos x)   kind s: y = cos²x + p sin x + q (t = sin x)
        g = lambda t: -t * t + p * t + 1 + q
        vals = [g(t1), g(t2)] + ([g(F(p, 2))] if t1 <= F(p, 2) <= t2 else [])
        M, mn = max(vals), min(vals)
        if M + mn > 0 and M != mn and t1 <= F(p, 2) <= t2 or (M + mn > 0 and M != mn and r.random() < 0.4):
            break
    tr = "sin^2 x" if kind == "c" else "cos^2 x"
    lin = ("cos x" if kind == "c" else "sin x")
    pt = ("+ %d%s" % (p, lin)) if p > 0 else ("− %d%s" % (-p, lin))
    qt = ("+ %d" % q) if q > 0 else ("− %d" % -q) if q < 0 else ""
    pr = "%s에서 함수 y = %s %s %s의 최댓값을 M, 최솟값을 m이라 할 때, M + m의 값을 구하시오." % (rg, tr, pt, qt)
    pr = pr.replace("  ", " ").replace(" 의", "의")
    ans = M + mn
    assert F(ans).denominator == 1
    return dict(type="short", prompt=pr, answer=str(int(ans)), topic="삼각함수의 최대·최소(치환)",
                why="%s = t (%s ≤ t ≤ %s) → y = −t^2 %st %s = −(t %s)^2 + %s → M = %s, m = %s → %s" % (lin, sfr(t1), sfr(t2), ("+ %d" % p) if p > 0 else ("− %d" % -p), (("+ %d" % (1 + q)) if 1 + q >= 0 else ("− %d" % -(1 + q))), ("− %s" % fs(F(p, 2))) if p > 0 else ("+ %s" % fs(F(-p, 2))), sfr(F(p * p, 4) + 1 + q), sfr(M), sfr(mn), int(ans)))


# 7. 탄젠트 그래프와 두 직선 — 삼각형·사각형의 넓이
def q7(r):
    a = r.choice([2, 3, 4, 5, 6, 8]); m = r.randint(1, 9); kind = r.choice(["tri", "quad"])
    x0 = a / math.pi * math.atan(m)
    A, B, C, D = (x0, m), (x0 + a, m), (a - x0, -m), (2 * a - x0, -m)
    # 범위 0 < x < 2a 에서 정말 그 점들만 나오는지 수치 확인
    xs_p = [x for x in (x0, x0 + a) if 0 < x < 2 * a]; xs_m = [x for x in (a - x0, 2 * a - x0) if 0 < x < 2 * a]
    assert len(xs_p) == 2 and len(xs_m) == 2 and all(abs(math.tan(math.pi * x / a) - m) < 1e-9 for x in xs_p)
    sh = lambda P: abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2
    if kind == "tri":
        ans = sh([A, B, C])
        pr = "0 < x < %d에서 곡선 y = tan[[πx/%d]]가 직선 y = %d와 만나는 두 점을 A, B, 직선 y = −%d와 만나는 두 점 중 x좌표가 작은 점을 C라 할 때, 삼각형 ABC의 넓이를 구하시오." % (2 * a, a, m, m)
    else:
        ans = sh([A, B, D, C])
        pr = "0 < x < %d에서 곡선 y = tan[[πx/%d]]가 직선 y = %d와 만나는 두 점을 A, B, 직선 y = −%d와 만나는 두 점을 C, D라 할 때, 네 점 A, B, C, D를 꼭짓점으로 하는 사각형의 넓이를 구하시오." % (2 * a, a, m, m)
    pr = pr.replace("직선 y = %d와" % m, "직선 y = %d%s" % (m, jo(m, "과", "와"))).replace("직선 y = −%d와" % m, "직선 y = −%d%s" % (m, jo(m, "과", "와")))
    assert abs(ans - round(ans)) < 1e-9
    ans = round(ans)
    return dict(type="short", prompt=pr, answer=str(ans), topic="y = tan x 의 그래프(주기·대칭)",
                why="주기 %d → AB = %d, 높이 %d (두 직선 y = %d, y = −%d 사이). %s → %d" % (a, a, 2 * m, m, m, "삼각형 [[1/2]]×%d×%d" % (a, 2 * m) if kind == "tri" else "평행사변형 %d×%d" % (a, 2 * m), ans))


# 8. |sin bx| = t 의 실근의 합
def q8(r):
    while True:
        b = r.randint(1, 4); L = r.randint(2, 6); t = r.choice([F(1, 3), F(2, 5), F(1, 4), F(3, 5), F(2, 3), F(1, 5)]); fn = r.choice(["sin", "cos"])
        k = b * L * L
        if k <= 999:
            break
    g = (lambda x: abs(math.sin(b * x)) - float(t)) if fn == "sin" else (lambda x: abs(math.cos(b * x)) - float(t))
    n = 100000 * b * L; hi = L * math.pi
    roots = []
    prev = g(0)
    for i in range(1, n + 1):
        x = hi * i / n; cur = g(x)
        if prev * cur < 0:
            roots.append(x)
        prev = cur
    assert len(roots) == 2 * b * L
    assert abs(sum(roots) / math.pi - k) < 1e-3
    bx = "%dx" % b if b > 1 else "x"
    eq = "|%s %s| = %s" % (fn, bx, fs(t))
    if r.random() < 0.5:
        eq = "%d|%s %s| − %d = 0" % (t.denominator, fn, bx, t.numerator)
    rg = "0 ≤ x ≤ %dπ" % L
    pr = "%s에서 방정식 %s의 모든 실근의 합이 kπ일 때, k의 값을 구하시오." % (rg, eq)
    return dict(type="short", prompt=pr, answer=str(k), topic="그래프의 대칭과 실근의 합",
                why="y = |%s %s|의 주기는 %s, 한 주기에 근 2개(대칭) → 근 %d개, 짝지어 더하면 %dπ" % (fn, bx, pi_str(F(1, b)), 2 * b * L, k))


# 9. 주기를 이용한 합
def q9(r):
    while True:
        k1 = r.choice([3, 4, 6]); c1 = 4 * r.choice([1, 2, 3])
        f2, k2 = r.choice([("sin", 2), ("cos", 2), ("cos", 3)]); c2 = 2 * r.choice([1, 2, 3, -1, -2])
        N = r.randint(20, 80)
        S2 = {0: F(0), 1: F(1, 4), 2: F(1, 2), 3: F(3, 4), 4: F(1)}   # sin² 값(정확)
        def sin2(n, k):   # sin²(nπ/k) — 도(°)로 바꿔 표에서
            deg = (180 * n // k) % 180
            return {0: F(0), 30: F(1, 4), 45: F(1, 2), 60: F(3, 4), 90: F(1), 120: F(3, 4), 135: F(1, 2), 150: F(1, 4)}[deg]
        def tv(n):
            if f2 == "sin":
                return [F(0), F(1), F(0), F(-1)][n % 4]
            if k2 == 2:
                return [F(1), F(0), F(-1), F(0)][n % 4]
            return [F(1), F(1, 2), F(-1, 2), F(-1), F(-1, 2), F(1, 2)][n % 6]
        tot = sum(c1 * sin2(n, k1) + c2 * tv(n) for n in range(1, N + 1))
        fl = sum(c1 * math.sin(math.pi * n / k1) ** 2 + c2 * (math.sin if f2 == "sin" else math.cos)(math.pi * n / k2) for n in range(1, N + 1))
        assert abs(fl - float(tot)) < 1e-7, (fl, tot)
        if tot.denominator == 1 and 0 < tot <= 999:
            break
    t2 = ("+ %d" % c2) if c2 > 0 else ("− %d" % -c2)
    pr = "자연수 n에 대하여 a_{n} = %dsin^2[[nπ/%d]] %s%s[[nπ/%d]]일 때, a_{1} + a_{2} + a_{3} + ⋯ + a_{%d}의 값을 구하시오." % (c1, k1, t2, f2, k2, N)
    return dict(type="short", prompt=pr, answer=str(int(tot)), topic="삼각함수의 주기",
                why="sin^2[[nπ/%d]] 는 주기 %d, %s[[nπ/%d]] 는 주기 %d → 한 주기씩 묶어 더하고 남은 항을 더하면 %d" % (k1, k1, f2, k2, 2 * k2, int(tot)))


# 10. sin px = cos qx 의 해의 개수
def q10(r):
    while True:
        p, q = r.sample(range(1, 7), 2); L = r.choice([1, 2])
        xs = set()
        for m in (p + q, p - q):
            for kk in range(-100, 100):
                x = F(1 + 4 * kk, 2 * m)
                if 0 <= x <= L:
                    xs.add(x)
        cnt = len(xs)
        if 4 <= cnt <= 40:
            break
    px = "%dx" % p if p > 1 else "x"; qx = "%dx" % q if q > 1 else "x"
    pr = "0 ≤ x ≤ %s에서 두 곡선 y = sin %s, y = cos %s의 교점의 개수를 구하시오." % ("π" if L == 1 else "2π", px, qx)
    return dict(type="short", prompt=pr, answer=str(cnt), topic="π/2 − θ 의 성질과 교점",
                why="cos %s = sin([[π/2]] − %s) → %s = [[π/2]] − %s + 2nπ 또는 %s = [[π/2]] + %s + 2nπ → x = [[(4n + 1)π/%d]], x = [[(4n %s 1)π/%d]] 꼴 → 겹치는 것을 빼고 세면 %d" % (qx, qx, px, qx, px, qx, 2 * (p + q), "+" if p > q else "−", 2 * abs(p - q), cnt))



def _uminus(g):
    """Y r2: 학생이 보는 글(prompt·choices·why)의 ASCII '-' (숫자·문자 앞) → '−'. 난수 소비 그대로."""
    import re as _re
    fx = lambda t: _re.sub(r"(?<![A-Za-z])-(?=[\d(a-z\[√])", "−", t) if isinstance(t, str) else t
    def w(r):
        it = g(r)
        for key in ("prompt", "why"):
            if key in it: it[key] = fx(it[key])
        if it.get("choices"): it["choices"] = [fx(c) for c in it["choices"]]
        return it
    return w


if __name__ == "__main__":
    run_chal(META, [_uminus(g) for g in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10]])
