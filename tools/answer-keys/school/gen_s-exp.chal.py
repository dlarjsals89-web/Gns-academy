#!/usr/bin/env python3
"""대수-01 「지수와 로그」(s-exp) ④ 도전·킬러 20회분 — 2층 킬러 출제 K1팀 (2026-12-18).
1~4번 5지선다, 5~10번 단답형(0~999 자연수). 모든 정답은 코드로 계산·전수 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_chal, fs, plain, F
import math
from math import gcd

META = dict(unit="s-exp", tag="대수-01", title="지수와 로그", grade="대수")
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
    """숫자 뒤 조사: 받침 있으면 a(이·을·과), 없으면 b(가·를·와). 으로/로 는 jo_ro."""
    return a if str(n)[-1] in "013678" else b


def poly_n(b, c, lead=1):
    """lead·n^2 + b n + c 를 글로 (lead = ±1)"""
    s = "n^2" if lead == 1 else "−n^2"
    if b:
        s += (" + %dn" % b) if b > 0 else (" − %dn" % -b)
    if c:
        s += (" + %d" % c) if c > 0 else (" − %d" % -c)
    return s


def nroots_real(v, n):
    """실수 v 의 n제곱근 중 실수인 것의 개수"""
    if v == 0:
        return 1
    if n % 2:
        return 1
    return 2 if v > 0 else 0


def iroot(x, n):
    """x ≥ 0 의 정수 n제곱근이면 그 값, 아니면 None"""
    y = round(x ** (1.0 / n))
    for z in (y - 1, y, y + 1):
        if z >= 0 and z ** n == x:
            return z
    return None


# 1. 거듭제곱근의 실수 개수의 합
def q1(r):
    while True:
        p = r.randint(2, 6); q = p + r.randint(2, 6); N = q + r.randint(1, 4); sg = r.choice([1, -1])
        if N <= 13:
            break
    vals = [sg * (n - p) * (n - q) for n in range(2, N + 1)]
    ans = sum(nroots_real(v, n) for n, v in zip(range(2, N + 1), vals))
    expr = poly_n(-sg * (p + q), sg * p * q, sg)
    ch, a = mcx(r, (ans, str(ans)), [(ans + d, str(ans + d)) for d in (-5, -4, -3, -2, -1, 1, 2, 3, 4, 5) if ans + d > 0])
    return dict(type="mc", prompt="2 이상 %d 이하의 자연수 n에 대하여 %s의 n제곱근 중 실수인 것의 개수를 f(n)이라 하자. f(2) + f(3) + ⋯ + f(%d)의 값은?" % (N, expr, N),
                choices=ch, answer=a, topic="거듭제곱근의 실수 개수",
                why="%s = %s(n − %d)(n − %d)의 부호를 n마다 보고, n이 홀수면 1개, 짝수면 양수 2개·0이면 1개·음수 0개 → 합 %d" % (expr, "" if sg == 1 else "−", p, q, ans))


# 2. ⁿ√{a^m} 이 자연수(정수)인 순서쌍 개수
BASES = [(4, 2, 2), (8, 2, 3), (9, 3, 2), (16, 2, 4), (27, 3, 3), (25, 5, 2), (32, 2, 5)]


def q2(r):
    a, p, e = r.choice(BASES); K = r.randint(6, 12); kind = r.choice(["pos", "pos", "neg"])
    cnt = 0
    for m in range(2, K + 1):
        for n in range(2, K + 1):
            if kind == "pos" and (e * m) % n == 0:
                cnt += 1
            if kind == "neg" and n % 2 == 1 and (e * m) % n == 0:
                cnt += 1
    if kind == "pos":
        pr = "m, n이 2 이상 %d 이하의 자연수일 때, ⁿ√{%d^m}의 값이 자연수가 되도록 하는 순서쌍 (m, n)의 개수는?" % (K, a)
        why = "%d^m = %d^(%dm) 이므로 n이 %dm의 약수일 때 자연수 → 세면 %d" % (a, p, e, e, cnt)
    else:
        pr = "m, n이 2 이상 %d 이하의 자연수일 때, −%d^m의 n제곱근 중 정수인 것이 존재하도록 하는 순서쌍 (m, n)의 개수는?" % (K, a)
        why = "음수의 n제곱근 중 실수는 n이 홀수일 때만 있고 −%d^(%dm/n) 이 정수 ⇔ n | %dm, n 홀수 → %d" % (p, e, e, cnt)
    ch, aa = mcx(r, (cnt, str(cnt)), [(cnt + d, str(cnt + d)) for d in (-6, -4, -3, -2, -1, 1, 2, 3, 4, 6) if cnt + d > 0])
    return dict(type="mc", prompt=pr, choices=ch, answer=aa, topic="거듭제곱근", why=why)


# 3. 지수 곱셈 공식
def q3(r):
    a = r.choice([2, 3, 5, 7]); kind = r.choice(["m", "p", "s"])
    if kind == "s":
        s = r.randint(3, 7)
        ans = F(s ** 3 - 3 * s)
        pr = "양수 x에 대하여 %d^x + %d^(−x) = %d일 때, %d^(3x) + %d^(−3x)의 값은?" % (a, a, s, a, a)
        why = "(%d^x + %d^(−x))^3 = %d^(3x) + %d^(−3x) + 3(%d^x + %d^(−x)) → %d^3 − 3×%d = %d" % (a, a, a, a, a, a, s, s, s ** 3 - 3 * s)
        wr = [s ** 3 - s, s ** 3, s ** 3 - 2 * s, s ** 3 + 3 * s, s ** 3 - 6 * s, s ** 3 - 3, s ** 3 - 4 * s, s ** 3 + 3 * s]
        cands = [(F(w), str(w)) for w in wr if w > 0]
    else:
        k = r.randint(2, 9)
        if kind == "m":
            ans = F(k * k + k + 1, k)
            pr = "실수 x에 대하여 %d^(2x) = %d일 때, [[%d^(3x) − %d^(−3x)/%d^x − %d^(−x)]]의 값은?" % (a, k, a, a, a, a)
            why = "분자 = (%d^x − %d^(−x))(%d^(2x) + 1 + %d^(−2x)) → %d + 1 + [[1/%d]] = %s" % (a, a, a, a, k, k, fs(ans))
        else:
            ans = F(k * k - k + 1, k)
            pr = "실수 x에 대하여 %d^(2x) = %d일 때, [[%d^(3x) + %d^(−3x)/%d^x + %d^(−x)]]의 값은?" % (a, k, a, a, a, a)
            why = "분자 = (%d^x + %d^(−x))(%d^(2x) − 1 + %d^(−2x)) → %d − 1 + [[1/%d]] = %s" % (a, a, a, a, k, k, fs(ans))
        wr = [F(k * k + 1, k), F(k * k + k + 1, k), F(k * k - k + 1, k), F(k + 1), F(k * k + 2 * k + 1, k), F(k * k - 2 * k + 1, k), F(k - 1), F(k * k + 3 * k + 1, k), F(k + 2)]
        cands = [(w, fs(w)) for w in wr if w > 0]
    ch, aa = mcx(r, (ans, fs(ans)), cands)
    return dict(type="mc", prompt=pr, choices=ch, answer=aa, topic="지수법칙", why=why)


# 4. a^x = b^y = c^z = k 와 가중 역수합
def q4(r):
    while True:
        k0 = r.randint(2, 6); t = r.choice([2, 3]); w = [r.randint(1, 3) for _ in range(3)]
        M = k0 ** t
        if M <= 250:
            break
    wt = ["", "2", "3"]
    cond = " + ".join("[[%d/%s]]" % (w[i], "xyz"[i]) for i in range(3))
    prod = "a" + ("" if w[0] == 1 else "^%d" % w[0]) + "b" + ("" if w[1] == 1 else "^%d" % w[1]) + "c" + ("" if w[2] == 1 else "^%d" % w[2])
    ans = k0
    pr = "1이 아닌 세 양수 a, b, c와 0이 아닌 세 실수 x, y, z가 a^x = b^y = c^z = k, %s = %d, %s = %d일 때, 양수 k의 값은? (단, k ≠ 1)" % (prod, M, cond, t)
    why = "x = log_{a} k 이므로 [[1/x]] = log_{k} a 등 → log_{k} %s = %d → k^%d = %d → k = %d" % (prod, t, t, M, k0)
    cands = [(v, str(v)) for v in {k0 - 1, k0 + 1, k0 + 2, k0 + 3, k0 * k0, M, M // 2, 2 * k0, k0 - 2} if v > 1 and v != k0] + [(F(M, t), fs(F(M, t)))] + [(F(M * t), str(M * t))]
    cands = [(v, s) for v, s in cands if v > 1]
    ch, aa = mcx(r, (ans, str(ans)), cands)
    return dict(type="mc", prompt=pr, choices=ch, answer=aa, topic="로그의 성질·밑변환", why=why)


# 5. 밑에 절댓값·식이 있는 로그가 정의되는 정수의 합
def q5(r):
    while True:
        r1 = r.randint(1, 4); r2 = r1 + r.randint(7, 12); p = r.randint(r1 + 2, r2 - 3); absb = r.choice([True, False])
        S, P = r1 + r2, r1 * r2
        xs = [x for x in range(r1 + 1, r2) if (abs(x - p) not in (0, 1) if absb else (x - p > 0 and x - p != 1))]
        if xs and sum(xs) <= 999:
            break
    base = ("|x − %d|" % p) if absb else ("x − %d" % p)
    arg = "−x^2 + %dx − %d" % (S, P)
    ans = sum(xs)
    return dict(type="short", prompt="log_{%s}(%s)의 값이 존재하도록 하는 모든 정수 x의 값의 합을 구하시오." % (base, arg), answer=str(ans), topic="로그의 정의(밑·진수 조건)",
                why="진수 조건 %d < x < %d, 밑 조건 %s > 0, %s ≠ 1 → x = %s → 합 %d" % (r1, r2, base, base, ", ".join(map(str, xs)), ans))


# 6. log x^p − log x^q 가 자연수가 되는 x 의 곱
def q6(r):
    while True:
        L = r.randint(0, 2); B = L + r.randint(1, 3); p = r.randint(3, 7); q = r.randint(1, p - 1); d = p - q
        js = [j for j in range(L * d, B * d) if j >= 1]
        s = F(sum(js), d)
        if s.denominator == 1 and 3 <= len(js) and s <= 999:
            break
    ans = int(s)
    lo = "1" if L == 0 else "10" if L == 1 else "10^%d" % L
    lq = "log x" if q == 1 else "log x^%d" % q
    return dict(type="short", prompt="%s ≤ x < 10^%d인 실수 x에 대하여 log x^%d − %s의 값이 자연수가 되도록 하는 모든 x의 값의 곱을 10^k이라 할 때, k의 값을 구하시오." % (lo, B, p, lq),
                answer=str(ans), topic="상용로그",
                why="log x^%d − %s = %d log x 가 자연수, %d ≤ log x < %d → log x = [[j/%d]] (j = %d, …, %d) → 합 %d" % (p, lq, d, L, B, d, js[0], js[-1], ans))


# 7. log_m n 이 자연수/유리수/정수가 아닌 유리수인 순서쌍
def pbase(x):
    for e in range(12, 1, -1):
        b = iroot(x, e)
        if b is not None and b > 1:
            return pbase(b)
    return x


def q7(r):
    N = r.randint(20, 60); kind = r.choice(["nat", "rat", "frac"])
    cnt = 0
    for m in range(2, N + 1):
        for n in range(2, N + 1):
            if kind == "nat":
                j, v = 0, 1
                while v < n:
                    v *= m; j += 1
                cnt += v == n
            else:
                rat = pbase(m) == pbase(n)
                if kind == "rat":
                    cnt += rat
                else:
                    cnt += rat and (math.log(n) / math.log(m)) % 1 > 1e-9 and abs((math.log(n) / math.log(m)) % 1 - 1) > 1e-9
    word = {"nat": "자연수", "rat": "유리수", "frac": "정수가 아닌 유리수"}[kind]
    return dict(type="short", prompt="2 이상 %d 이하의 두 자연수 m, n에 대하여 log_{m} n의 값이 %s가 되도록 하는 순서쌍 (m, n)의 개수를 구하시오." % (N, word),
                answer=str(cnt), topic="로그의 성질",
                why="log_{m} n 이 유리수 ⇔ m, n 이 같은 수의 거듭제곱 (자연수 ⇔ n = m^j) → 세면 %d" % cnt)


# 8. k 의 n제곱근 중 자연수(또는 −k 의 정수)가 있는 n 의 개수 합
def ndiv_ge2(e, odd=False):
    return sum(1 for d in range(2, e + 1) if e % d == 0 and (not odd or d % 2 == 1))


def q8(r):
    K = r.randint(60, 300); neg = r.random() < 0.4
    tot = 0
    for k in range(2, K + 1):
        b = pbase(k); e = round(math.log(k) / math.log(b))
        assert b ** e == k
        tot += ndiv_ge2(e, neg)
    if neg:
        pr = "2 이상의 자연수 k에 대하여 −k의 n제곱근 중 정수인 것이 존재하도록 하는 2 이상의 자연수 n의 개수를 f(k)라 하자. f(2) + f(3) + ⋯ + f(%d)의 값을 구하시오." % K
    else:
        pr = "2 이상의 자연수 k에 대하여 k의 n제곱근 중 자연수인 것이 존재하도록 하는 2 이상의 자연수 n의 개수를 f(k)라 하자. f(2) + f(3) + ⋯ + f(%d)의 값을 구하시오." % K
    return dict(type="short", prompt=pr, answer=str(tot), topic="거듭제곱근",
                why="k = b^e (b는 거듭제곱수가 아님)이면 f(k)는 e의 %s약수(2 이상) 개수 → 거듭제곱수만 더해 %d" % ("홀수 " if neg else "", tot))


# 9. 2^a 3^b 의 자릿수와 최고 자리 숫자
LOGT = {1: F(0), 2: F(3010, 10000), 3: F(4771, 10000), 4: F(6020, 10000), 5: F(6990, 10000), 6: F(7781, 10000), 8: F(9030, 10000), 9: F(9542, 10000), 10: F(1)}


def q9(r):
    while True:
        kind = r.choice(["23", "53", "23"])
        a = r.randint(10, 60); b = r.randint(5, 40)
        if kind == "23":
            L = a * LOGT[2] + b * LOGT[3]; X = 2 ** a * 3 ** b; nm = "2^(%d)×3^(%d)" % (a, b)
        else:
            L = a * (1 - LOGT[2]) + b * LOGT[3]; X = 5 ** a * 3 ** b; nm = "5^(%d)×3^(%d)" % (a, b)
        d = int(L) + 1; m = L - int(L)
        cs = [c for c in (1, 2, 3, 4, 5, 8, 9) if LOGT[c] + F(3, 1000) <= m and m + F(3, 1000) <= LOGT[c + 1 if c != 5 else 6]]
        if len(cs) != 1:
            continue
        c = cs[0]
        if c == 5 and not m < LOGT[6] - F(3, 1000):
            continue
        if not (len(str(X)) == d and int(str(X)[0]) == c):
            continue
        break
    ans = d + c
    return dict(type="short", prompt="log 2 = 0.3010, log 3 = 0.4771로 계산할 때, %s은 m자리의 수이고 최고 자리의 숫자는 n이다. m + n의 값을 구하시오." % nm,
                answer=str(ans), topic="상용로그(자릿수·최고 자리 숫자)",
                why="log(%s) = %s → %d자리, 소수 부분(%s)은 log %d 이상 log %d 미만 → 최고 자리 %d → %d" % (nm, "%.4f" % float(L), d, "%.4f" % float(m), c, c + 1, c, ans))


# 10. f(2) + ⋯ + f(N) = T 가 되는 모든 k 의 합
def S_of(a, k, N):
    return sum(nroots_real((n - a) * (n - k), n) for n in range(2, N + 1))


def q10(r):
    while True:
        a = r.randint(3, 6); N = r.randint(9, 13)
        lim = S_of(a, N + 50, N)
        table = {}
        for k in range(1, N + 51):
            table.setdefault(S_of(a, k, N), []).append(k)
        T = r.choice(sorted(table))
        ks = table[T]
        if T != lim and 2 <= len(ks) <= 6 and max(ks) <= N:
            break
    ans = sum(ks)
    return dict(type="short", prompt="자연수 k에 대하여 2 이상 %d 이하의 자연수 n에 대하여 (n − %d)(n − k)의 n제곱근 중 실수인 것의 개수를 f(n)이라 하자. f(2) + f(3) + ⋯ + f(%d) = %d%s 되도록 하는 모든 k의 값의 합을 구하시오." % (N, a, N, T, jo(T, "이", "가")),
                answer=str(ans), topic="거듭제곱근의 실수 개수(조건 만족 k)",
                why="k > %d 이면 합은 항상 %d. k = 1, …, %d 각각에 대해 합이 %d인 k = %s → %d" % (N, lim, N, T, ", ".join(map(str, ks)), ans))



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
