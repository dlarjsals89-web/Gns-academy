#!/usr/bin/env python3
"""대수-02 「지수함수와 로그함수」(s-expfn) ④ 도전·킬러 20회분 — 2층 킬러 출제 K1팀 (2026-12-18).
1~4번 5지선다, 5~10번 단답형(0~999 자연수). 모든 정답은 코드로 계산·전수 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_chal, fs, plain, F
import math

META = dict(unit="s-expfn", tag="대수-02", title="지수함수와 로그함수", grade="대수")
SUB = {2: "₂", 3: "₃", 4: "₄", 8: "₈", 9: "₉"}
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


def ro(n):
    return "으로" if str(n)[-1] in "036" else "로"


def sn(v):
    """음수는 − 기호로"""
    return ("−%s" % fs(-F(v))) if v < 0 else fs(F(v))


def lg2(x):
    """정확한 log₂ 비교용: x>0 Fraction 의 floor(log2 x)"""
    x = F(x); e = 0
    while x >= 2:
        x /= 2; e += 1
    while x < 1:
        x *= 2; e -= 1
    return e


def numc(ans, ds, fmt=None, pos=True):
    f = fmt or fs
    return [(F(ans) + d, f(F(ans) + d)) for d in ds if (not pos or F(ans) + d > 0)]


# 1. 직선 x + y = c 와 y = b^x, y = log_b x — 대칭
def q1(r):
    b, a = r.choice([(2, 1), (2, 2), (2, 3), (2, 4), (3, 1), (3, 2)])
    c = a + b ** a
    ask = r.choice(["area", "len"])
    lb = "log%sx" % SUB[b]
    if ask == "area":
        ans = F(b ** (2 * a) - a * a, 2)
        cands = numc(ans, [F(k, 2) for k in range(-8, 9) if k], pos=True) + [(F(b ** (2 * a) + a * a, 2), fs(F(b ** (2 * a) + a * a, 2))), (F(b ** (2 * a) - a * a), fs(F(b ** (2 * a) - a * a)))]
        pr = "직선 x + y = %d%s 두 곡선 y = %d^x, y = %s와 만나는 점을 각각 A, B라 할 때, 삼각형 OAB의 넓이는? (단, O는 원점이다.)" % (c, jo(c, "이", "가"), b, lb)
        ch, aa = mcx(r, (ans, fs(ans)), cands)
        why = "두 곡선은 y = x에 대칭, 직선도 y = x에 수직 → A(%d, %d), B(%d, %d) → 넓이 [[1/2]]|%d×%d − %d×%d| = %s" % (a, b ** a, b ** a, a, b ** a, b ** a, a, a, fs(ans))
    else:
        k = b ** a - a
        ans = (k * math.sqrt(2), "%s√{2}" % ("" if k == 1 else k))
        cands = [(j * math.sqrt(2), "%s√{2}" % ("" if j == 1 else j)) for j in range(max(1, k - 4), k + 5) if j != k] + [(math.sqrt(2 * k * k + 2), "√{%d}" % (2 * k * k + 2))]
        pr = "직선 x + y = %d%s 두 곡선 y = %d^x, y = %s와 만나는 점을 각각 A, B라 할 때, 선분 AB의 길이는?" % (c, jo(c, "이", "가"), b, lb)
        ch, aa = mcx(r, ans, cands)
        why = "A(%d, %d), B(%d, %d) (y = x 대칭) → AB = √{2}×%d" % (a, b ** a, b ** a, a, k)
    return dict(type="mc", prompt=pr, choices=ch, answer=aa, topic="지수·로그함수의 대칭", why=why)


# 2. 치환 최대·최소
def q2(r):
    while True:
        b = r.choice([2, 2, 3]); p = r.choice([0, 1]) if b == 2 else 0; q = p + r.choice([2, 3]) if b == 2 else r.choice([2, 3])
        lo, hi = b ** p, b ** q
        a = r.randint(lo + 1, hi - 1)
        m = r.randint(-12, 6)
        B = m + a * a
        g = lambda t: t * t - 2 * a * t + B
        M = max(g(lo), g(hi))
        if M <= 400 and 2 * a % b == 0 if b == 2 else True:
            break
    if b == 2:
        mid = ("2^(x+1)" if a == 1 else "%d×2^(x+1)" % a)
        f = "4^x − %s" % mid
    else:
        f = "9^x − %d×3^x" % (2 * a)
    pr = "%d ≤ x ≤ %d에서 함수 f(x) = %s + k의 최솟값이 %s일 때, f(x)의 최댓값은? (단, k는 상수이다.)" % (p, q, f, sn(m))
    cands = numc(M, [-30, -20, -12, -8, -6, -4, -3, -2, -1, 1, 2, 3, 4, 6, 8, 12, 20], pos=False) + [(F(g(lo)), str(g(lo))), (F(g(hi)), str(g(hi)))]
    ch, aa = mcx(r, (F(M), str(M)), cands)
    return dict(type="mc", prompt=pr, choices=ch, answer=aa, topic="지수함수의 최대·최소(치환)",
                why="%d^x = t (%d ≤ t ≤ %d) → (t − %d)^2 + k − %d → 최솟값 k − %d = %s, k = %d → 최댓값 t = %d에서 %d" % (b, lo, hi, a, a * a, a * a, sn(m), B, lo if g(lo) >= g(hi) else hi, M))


# 3. 지수부등식의 정수해 개수가 n 이 되는 자연수 k 의 개수
def q3(r):
    while True:
        b = r.choice([2, 3]); s = r.randint(2, 4 if b == 2 else 3); n = r.randint(2, 4)
        cnt = 0
        for k in range(1, b ** (s + n + 2)):
            # x < 0 이면 b^x < 1 ≤ k, b^x < b^s 라 곱이 양수 → x ≥ 0 만 보면 된다
            xs = [x for x in range(0, 25) if (b ** x - b ** s) * (b ** x - k) <= 0]
            cnt += len(xs) == n
        if cnt <= 300:
            break
    pr = "x에 대한 부등식 (%d^x − %d)(%d^x − k) ≤ 0을 만족시키는 정수 x의 개수가 %d가 되도록 하는 자연수 k의 개수는?" % (b, b ** s, b, n)
    pr = pr.replace("%d가 되도록" % n, "%d%s 되도록" % (n, jo(n, "이", "가")))
    ch, aa = mcx(r, (cnt, str(cnt)), numc(cnt, [-b ** (s + n - 1) // 2, -4, -2, -1, 1, 2, 4, b ** (s + n - 1) // 2, b ** (s + n - 1), cnt]))
    return dict(type="mc", prompt=pr, choices=ch, answer=aa, topic="지수부등식",
                why="%d^x의 값이 %d 이상 k 이하 또는 k 이상 %d 이하여야 한다. k ≥ %d인 경우와 k < %d인 경우로 나누어 정수 x가 %d개인 k를 세면 %d" % (b, b ** s, b ** s, b ** s, b ** s, n, cnt))


# 4. 밑이 다른 로그부등식의 정수해
def q4(r):
    while True:
        base = r.choice([("[[1/2]]", "[[1/4]]", -1), ("2", "4", 1), ("[[1/3]]", "[[1/9]]", -1), ("3", "9", 1)])
        a = r.randint(-3, 5); b = a + r.randint(6, 30); ge = r.choice([True, False])
        # log_u(x−a) ≥ log_{u²}(b−x)  ⇔  sgn·[(x−a)^2 − (b−x)] ≥ 0  (u>1 이면 sgn=+1)
        xs = []
        for x in range(a + 1, b):
            d = (x - a) ** 2 - (b - x)
            ok = (d >= 0) if (base[2] == 1) == ge else (d <= 0)
            if ok:
                xs.append(x)
        if 2 <= len(xs) <= 25:
            break
    sym = "≥" if ge else "≤"
    pr = "부등식 log_{%s}(x %s %d) %s log_{%s}(%d − x)를 만족시키는 정수 x의 개수는?" % (base[0], "−" if a >= 0 else "+", abs(a), sym, base[1], b)
    if a == 0:
        pr = pr.replace("(x − 0)", " x")
    ans = len(xs)
    ch, aa = mcx(r, (ans, str(ans)), numc(ans, [-4, -3, -2, -1, 1, 2, 3, 4]))
    return dict(type="mc", prompt=pr, choices=ch, answer=aa, topic="로그부등식",
                why="진수 조건 %s < x < %d, 밑을 %s의 거듭제곱으로 맞추면 (x %s %d)^2 %s %d − x → x = %s → %d개" % (sn(a), b, base[0], "−" if a >= 0 else "+", abs(a), "≥" if ((base[2] == 1) == ge) else "≤", b, (", ".join(map(str, xs)) if len(xs) <= 8 else "%d, %d, …, %d" % (xs[0], xs[1], xs[-1])), ans))


# 5. |b^x − q| = k 의 두 근의 합
QK = {2: [(5, 3, 4), (6, 2, 5), (9, 7, 5), (10, 6, 6), (12, 4, 7), (18, 14, 7), (20, 12, 8), (17, 15, 6)], 3: [(5, 4, 2), (6, 3, 3), (15, 12, 4), (10, 8, 3)]}


def q5(r):
    b = r.choice([2, 2, 3]); q, k, c = r.choice(QK[b]); sh = r.choice([0, 0, 1, 2, 3])
    assert q * q - k * k == b ** c and 0 < k < q
    ex = "%d^x" % b if sh == 0 else "%d^(x − %d)" % (b, sh)
    pr = "x에 대한 방정식 |%s − %d| = k의 서로 다른 두 실근을 α, β라 하자. α + β = %d일 때, 양수 k의 값을 구하시오." % (ex, q, c + 2 * sh)
    return dict(type="short", prompt=pr, answer=str(k), topic="지수방정식(절댓값)",
                why="%s = %d − k, %s = %d + k (0 < k < %d) → 두 식을 곱하면 %d^(%d) = %d − k^2 → k^2 = %d → k = %d" % (
                    ("%d^α" % b) if sh == 0 else "%d^(α − %d)" % (b, sh), q, ("%d^β" % b) if sh == 0 else "%d^(β − %d)" % (b, sh), q, q, b, c, q * q, k * k, k))


# 6. 기울기 −1 직선과 y = b^x, y = log_b x
def q6(r):
    b, a = r.choice([(2, 3), (2, 4), (2, 5), (2, 6), (3, 2), (3, 3), (3, 4), (2, 2), (2, 1), (3, 1)])
    k = b ** a - a
    # x > 0 에서 b^x − x = k 의 해가 a 하나뿐인지 수치로 확인
    sols = [t / 1000 for t in range(1, 8000) if (b ** (t / 1000) - t / 1000 - k) * (b ** ((t + 1) / 1000) - (t + 1) / 1000 - k) <= 0]
    sols = [x for i, x in enumerate(sols) if i == 0 or x - sols[i - 1] > 0.01]
    assert len(sols) == 1 and abs(sols[0] - a) < 0.01, (b, a, sols)
    c = a + b ** a
    kind = r.choice(["icpt", "area"])   # (l^2 묻기는 1번과 겹쳐 뺐다)
    if kind == "area" and b ** (2 * a) - a * a > 999:
        kind = "len2"
    if kind == "len2":
        ans = 2 * k * k
        if ans > 999:
            kind = "icpt"
    if kind == "len2":
        pr = "직선 x + y = %d%s 두 곡선 y = %d^x, y = log%sx와 만나는 점을 각각 A, B라 할 때, 선분 AB의 길이를 l이라 하자. l^2의 값을 구하시오." % (c, jo(c, "이", "가"), b, SUB[b])
        why = "곡선과 직선이 모두 y = x에 대칭 → A(%d, %d), B(%d, %d) → l^2 = 2×%d^2 = %d" % (a, b ** a, b ** a, a, k, ans)
    elif kind == "icpt":
        ans = c
        pr = "기울기가 −1인 직선이 두 곡선 y = %d^x, y = log%sx와 만나는 점을 각각 A, B라 하자. 점 A의 x좌표가 양수이고 선분 AB의 길이가 %s√{2}일 때, 이 직선의 y절편을 구하시오." % (b, SUB[b], "" if k == 1 else k)
        why = "A(t, %d^t)이면 대칭으로 B(%d^t, t), AB = √{2}(%d^t − t) = %s√{2} → t = %d → y절편 t + %d^t = %d" % (b, b, b, "" if k == 1 else k, a, b, ans)
    else:
        ans = b ** (2 * a) - a * a
        pr = "직선 x + y = %d%s 두 곡선 y = %d^x, y = log%sx와 만나는 점을 각각 A, B라 하자. 두 점 A, B에서 x축에 내린 수선의 발을 각각 C, D라 할 때, 사각형 ACDB의 넓이를 S라 하자. 2S의 값을 구하시오." % (c, jo(c, "이", "가"), b, SUB[b])
        why = "A(%d, %d), B(%d, %d) (y = x 대칭) → 사다리꼴 넓이 S = [[1/2]](%d + %d)(%d − %d) → 2S = %d" % (a, b ** a, b ** a, a, b ** a, a, b ** a, a, ans)
        assert F(b ** a + a) * (b ** a - a) == ans
    return dict(type="short", prompt=pr, answer=str(ans), topic="지수·로그함수의 대칭", why=why)


# 7. (log x 의 일차식)(log x 의 일차식) 의 최댓값 − 최솟값
def q7(r):
    while True:
        b = r.choice([2, 3]); P = r.randint(0, 3); Q = r.randint(2, 6)
        if (Q - P) % 2:
            continue
        v = (Q - P) // 2
        lo = r.randint(-3, v - 1); hi = r.randint(v + 1, v + 4)
        g = lambda t: (P + t) * (Q - t)
        M = g(v); m = min(g(lo), g(hi))
        if 1 <= M - m <= 99 and g(lo) != g(hi):
            break
    s = SUB[b]
    t1 = "log%s x" % s if P == 0 else "log%s %dx" % (s, b ** P)
    xl = fs(F(b) ** lo) if lo != 0 else "1"
    pr = "%s ≤ x ≤ %d에서 함수 f(x) = (%s)(log%s [[%d/x]])의 최댓값을 M, 최솟값을 m이라 할 때, M − m의 값을 구하시오." % (xl, b ** hi, t1, s, b ** Q)
    return dict(type="short", prompt=pr, answer=str(M - m), topic="로그함수의 최대·최소(치환)",
                why="log%s x = t (%s ≤ t ≤ %d) → f = %s(%d − t) → t = %d에서 최대 %d, t = %s에서 최소 %s → %d" % (s, sn(lo), hi, "t" if P == 0 else "(t + %d)" % P, Q, v, M, sn(lo if g(lo) < g(hi) else hi), sn(m), M - m))


# 8. log x + log(k − x) ≥ m 의 정수해 개수 f(k) 의 합
def q8(r):
    while True:
        b = r.choice([2, 3]); m = r.randint(3, 6) if b == 2 else r.randint(2, 3)
        T = b ** m
        K = math.isqrt(4 * T) + r.randint(2, 6)
        fk = [sum(1 for x in range(1, k) if x * (k - x) >= T) for k in range(1, K + 1)]
        tot = sum(fk)
        if 5 <= tot <= 999 and fk.count(0) >= 3:
            break
    s = SUB[b]
    pr = "자연수 k에 대하여 x에 대한 부등식 log%s x + log%s(k − x) ≥ %d%s 만족시키는 정수 x의 개수를 f(k)라 할 때, f(1) + f(2) + ⋯ + f(%d)의 값을 구하시오." % (s, s, m, jo(m, "을", "를"), K)
    nz = [(k, c) for k, c in zip(range(1, K + 1), fk) if c]
    return dict(type="short", prompt=pr, answer=str(tot), topic="로그부등식(정수해 개수)",
                why="0 < x < k 이고 x(k − x) ≥ %d. f(k) ≠ 0 인 k: %s → 합 %d" % (T, ", ".join("f(%d) = %d" % kc for kc in nz), tot))


# 9. 선분과 만나는 평행이동 곡선의 (a, b) 개수
def q9(r):
    kind = r.choice(["log", "exp"])
    while True:
        if kind == "log":
            s = r.randint(5, 12); c1 = r.randint(0, 2); c2 = c1 + r.randint(2, 4)
            cnt = 0
            for a in range(1, s):
                for b in range(1, 40):
                    if F(2) ** (c1 - b) <= s - a <= F(2) ** (c2 - b):
                        cnt += 1
            pr = "두 점 A(%d, %d), B(%d, %d)를 이은 선분 AB와 곡선 y = log₂(x − a) + b가 만나도록 하는 두 자연수 a, b의 순서쌍 (a, b)의 개수를 구하시오." % (s, c1, s, c2)
            why = "x = %d에서 y = log₂(%d − a) + b 가 %d 이상 %d 이하 ⇔ 2^(%d − b) ≤ %d − a ≤ 2^(%d − b) → a, b 를 세면 %d" % (s, s, c1, c2, c1, s, c2, cnt)
        else:
            c = r.randint(5, 12); p = r.randint(0, 2); q = p + r.randint(2, 4)
            cnt = 0
            for a in range(1, 40):
                for b in range(1, c):
                    # 2^(x−a) + b = c 의 해 x = a + log2(c − b) 가 [p, q] 에 → 2^(p−a) ≤ c − b ≤ 2^(q−a)
                    if F(2) ** (p - a) <= c - b <= F(2) ** (q - a):
                        cnt += 1
            pr = "두 점 A(%d, %d), B(%d, %d)를 이은 선분 AB와 곡선 y = 2^(x − a) + b가 만나도록 하는 두 자연수 a, b의 순서쌍 (a, b)의 개수를 구하시오." % (p, c, q, c)
            why = "y = %d 일 때 x = a + log₂(%d − b) (b < %d) 가 %d 이상 %d 이하 ⇔ 2^(%d − a) ≤ %d − b ≤ 2^(%d − a) → %d" % (c, c, c, p, q, p, c, q, cnt)
        if 4 <= cnt <= 60:
            break
    return dict(type="short", prompt=pr, answer=str(cnt), topic="평행이동한 그래프와 선분", why=why)


# 10. 두 로그곡선 사이의 격자점
def q10(r):
    while True:
        b, e = r.choice([(2, 2), (2, 3), (3, 2)])
        M = r.randint(b ** 3 + 1, 80 if b == 2 else 90)
        tot = 0
        for x in range(1, M + 1):
            hi = lg2(x) if b == 2 else max(y for y in range(0, 10) if 3 ** y <= x)
            lo = min(y for y in range(0, 10) if (b ** e) ** y >= x)
            if hi >= lo:
                tot += hi - lo + 1
        if 20 <= tot <= 400:
            break
    B = b ** e
    pr = "두 곡선 y = log%sx, y = log%sx와 직선 x = %d%s 둘러싸인 부분의 내부 또는 그 경계 위의 점 중 x좌표와 y좌표가 모두 정수인 점의 개수를 구하시오." % (SUB[b], SUB[B], M, ro(M))
    return dict(type="short", prompt=pr, answer=str(tot), topic="로그함수의 그래프와 격자점",
                why="1 ≤ x ≤ %d 인 정수 x마다 log%sx ≤ y ≤ log%sx 인 정수 y 를 센다 (%d^y ≤ x ≤ %d^y) → 합 %d" % (M, SUB[B], SUB[b], b, B, tot))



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
