#!/usr/bin/env python3
"""대수-06 「등차수열과 등비수열」(s-seq) ④ 도전·킬러 20회분 — 2층 킬러 출제 K2팀 (2026-12-18).
1~4번 5지선다, 5~10번 단답형(0~999 자연수). 모든 정답은 코드로 계산·전수 확인한다.
단원 범위: 등차·등비수열의 일반항·중항·합 (∑ 기호는 쓰지 않는다 — 다음 단원)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_chal, fs, plain, F
from math import gcd

META = dict(unit="s-seq", tag="대수-06", title="등차수열과 등비수열", grade="대수")
# ---- K2팀 ④ 도전 공용 조각 (생성기마다 복사 — 공용 모듈을 새로 만들지 않는다) ----
_SLOT = [0, 0, 0, 0, 0]


def mcx(r, ans, cands):
    """ans·cands = (값, 보기 글) 쌍. 값 순서로 보기 5개, 정답 자리(①~⑤)는 지금까지 덜 쓰인 자리부터."""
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


def N(x):
    """수 표기: 음수는 −"""
    return fs(x).replace("-", "−")


def ints(r, ans, extra=(), span=6):
    """정수 정답의 보기 후보: 계산 실수형(extra) + 정답 ± 1..span"""
    c = [(v, N(v)) for v in extra]
    c += [(ans + d, N(ans + d)) for d in range(-span, span + 1) if d]
    return mcx(r, (ans, N(ans)), c)


def jo(x, a, b):
    """숫자 뒤 조사: 받침 있으면 a(이·을·과·은), 없으면 b(가·를·와·는)"""
    return a if str(x)[-1] in "013678" else b


def ro(x):
    return "으로" if str(x)[-1] in "036" else "로"


def cf(c, v):
    """계수 c 와 문자 v: 1이면 생략"""
    return v if c == 1 else "%d%s" % (c, v)


def A(i):
    return "a_{%s}" % i


def S(i):
    return "S_{%s}" % i


# 1. 두 조건으로 정해지는 등차수열의 S_n 최솟값
def q1(r):
    while True:
        d = r.randint(2, 7); a1 = -r.randint(8, 45)
        i, j, k = r.sample(range(2, 13), 3)
        i, j = min(i, j), max(i, j)
        if i + j == 2 * k:
            continue
        a = lambda n: a1 + (n - 1) * d
        u, w = a(i) + a(j), a(k)
        Sn = [n * a1 + n * (n - 1) * d // 2 for n in range(0, 200)]
        nstar = min(range(1, 200), key=lambda n: Sn[n])
        ans = Sn[nstar]
        if ans < -400:
            continue
        break
    # 조건으로 a1, d 를 다시 풀어 확인
    det = 2 * (k - 1) - (i + j - 2)
    dd = F(2 * w - u, det); aa = w - (k - 1) * dd
    assert (aa, dd) == (a1, d)
    ex = [Sn[nstar - 1], Sn[nstar + 1], Sn[nstar + 2], Sn[nstar] - d, Sn[nstar] + d, Sn[max(1, nstar - 2)]]
    ch, an = ints(r, ans, ex, 5)
    return dict(type="mc", prompt="등차수열 {a_{n}}의 첫째항부터 제n항까지의 합을 S_{n}이라 하자. %s + %s = %s, %s = %s일 때, S_{n}의 최솟값은?" % (A(i), A(j), N(u), A(k), N(w)),
                choices=ch, answer=an, topic="등차수열의 합의 최솟값",
                why="첫째항 a, 공차 d로 두면 2a + %s = %s, a + %s = %s → a = %d, d = %d. a_{n} ≤ 0인 마지막 n = %d까지 더할 때 최소 → S_{%d} = %d" % (cf(i + j - 2, "d"), N(u), cf(k - 1, "d"), N(w), a1, d, nstar, nstar, ans))


# 2. 등비수열 S_m, S_3m → S_2m (m 짝수: 음의 근 제외)
def q2(r):
    m = r.choice([2, 4, 6]); t = r.randint(2, 5); A0 = r.randint(2, 12)
    t2 = -1 - t
    C = A0 * (1 + t + t * t)
    assert A0 * (1 + t2 + t2 * t2) == C and t2 < 0          # 다른 근 t2 = r^m < 0 은 m 짝수라 불가능
    kind = r.choice(["S2", "mid"])
    if kind == "S2":
        ans = A0 * (1 + t); ask = "S_{%d}" % (2 * m)
        ex = [A0 * (1 + t2), A0 * t, A0 * (1 + t) + A0, A0 * (2 + t), C - A0 * t * t, A0 * t * t]
    else:
        ans = A0 * t; ask = "a_{3} + a_{4}" if m == 2 else "a_{%d} + a_{%d} + ⋯ + a_{%d}" % (m + 1, m + 2, 2 * m)
        ex = [A0 * (1 + t), A0 * (t - 1), -A0 * t2, A0 * t * t, A0 * (t + 2)]
    ch, an = ints(r, ans, [e for e in ex if e > 0], 4)
    return dict(type="mc", prompt="모든 항이 실수인 등비수열 {a_{n}}의 첫째항부터 제n항까지의 합을 S_{n}이라 하자. S_{%d} = %d, S_{%d} = %d일 때, %s의 값은? (단, 공비는 1이 아니다.)" % (m, A0, 3 * m, C, ask),
                choices=ch, answer=an, topic="등비수열의 합",
                why="공비를 r, t = r^(%d)이라 하면 S_{%d} = S_{%d}(1 + t + t^2) → 1 + t + t^2 = %d → t = %d 또는 t = %d. %d%s 짝수이므로 t = r^(%d) > 0 → t = %d. 구하는 값 = %d" % (m, 3 * m, m, C // A0, t, t2, m, "은" if str(m)[-1] in "013678" else "는", m, t, ans))


# 3. |a_p| = |a_q| 와 한 항 → |a_1| + ⋯ + |a_N|
def q3(r):
    while True:
        p = r.randint(2, 6); q = p + r.randint(3, 9)
        two_c = p + q                       # a_n = d(n − (p+q)/2)
        d = r.choice([-1, 1]) * r.randint(1, 4) * (2 if two_c % 2 else 1)
        rr = r.randint(1, 14)
        if 2 * rr == two_c or rr in (p, q):
            continue
        a = lambda n: F(d * (2 * n - two_c), 2)
        w = a(rr)
        Nn = r.randint(q + 2, q + 8)
        assert abs(a(p)) == abs(a(q)) and a(p) != a(q) and all(a(n).denominator == 1 for n in range(1, 40))
        ans = int(sum(abs(a(n)) for n in range(1, Nn + 1)))
        if 20 <= ans <= 600:
            break
    ex = [int(abs(sum(a(n) for n in range(1, Nn + 1)))), int(sum(abs(a(n)) for n in range(1, Nn))), int(sum(abs(a(n)) for n in range(1, Nn + 2))), ans + abs(d), ans - abs(d)]
    ch, an = ints(r, ans, [e for e in ex if e > 0], 6)
    return dict(type="mc", prompt="공차가 0이 아닌 등차수열 {a_{n}}이 |%s| = |%s|, %s = %s%s 만족시킬 때, |a_{1}| + |a_{2}| + |a_{3}| + ⋯ + |a_{%d}|의 값은?" % (A(p), A(q), A(rr), N(w), jo(w, "을", "를"), Nn),
                choices=ch, answer=an, topic="등차수열과 절댓값",
                why="공차가 0이 아니므로 a_{%d} = −a_{%d} → a_{%d} + a_{%d} = 0 → a_{n} = %s × (2n − %d) (%s = %s에서 계수를 정함). 양수인 항과 음수인 항을 나누어 더하면 %d" % (p, q, p, q, N(F(d, 2)), two_c, A(rr), N(w), ans))


# 4. 첫째항 < M, 공비 자연수, M 을 항으로 갖는 등비수열의 개수
def q4(r):
    while True:
        x = r.randint(2, 7); y = r.randint(1, 4); z = r.choice([0, 0, 1])
        M = 2 ** x * 3 ** y * 5 ** z
        if M <= 3000:
            break
    def v(rr, M):
        j = 0
        while M % rr == 0:
            M //= rr; j += 1
        return j
    ans = sum(v(rr, M) for rr in range(2, M + 1))
    # 전수 확인: (a, rr) 로 직접 센다
    cnt = 0
    for rr in range(2, M + 1):
        if M % rr:
            continue
        a = M
        while a % rr == 0:
            a //= rr; cnt += 1
    assert cnt == ans
    ndiv = sum(1 for dd in range(2, M + 1) if M % dd == 0)
    ex = [ndiv, ans - x, ans + 1, ans - 1, ans + x, ans - y]
    ch, an = ints(r, ans, [e for e in ex if e > 0], 5)
    return dict(type="mc", prompt="첫째항이 %d보다 작은 자연수이고 공비가 자연수인 등비수열 중에서 %d%s 항으로 갖는 수열의 개수는?" % (M, M, jo(M, "을", "를")),
                choices=ch, answer=an, topic="등비수열(조건을 만족하는 수열의 개수)",
                why="공비 r ≥ 2 이고 %d = a × r^j (j ≥ 1) → r^j가 %d의 약수인 (r, j)마다 수열 하나. r마다 가능한 j의 개수를 더하면 %d" % (M, M, ans))


# 5. 정수 등차수열: a_1 = A, B·C 가 항, a_10 ≤ L → 가능한 a_2 의 합
def q5(r):
    while True:
        A0 = r.randint(-9, 9)
        g = r.choice([12, 18, 20, 24, 30, 36, 40, 42, 48, 60])
        B = A0 + g * r.randint(1, 3); C = A0 + g * r.randint(1, 4)
        if B == C:
            continue
        L = A0 + 9 * r.randint(4, 15)
        sols = [dd for dd in range(1, 400) if (B - A0) % dd == 0 and (C - A0) % dd == 0 and A0 + 9 * dd <= L]
        # 전수: 공차 −400..400 모두 검사(음수·0 은 B > A 이므로 불가)
        sols2 = [dd for dd in range(-400, 401) if dd and (B - A0) * dd > 0 and (B - A0) % dd == 0 and (C - A0) % dd == 0 and (C - A0) // dd > 0 and A0 + 9 * dd <= L]
        assert sols == sols2
        ans = sum(A0 + dd for dd in sols)
        if 3 <= len(sols) and 10 <= ans <= 999 and len(sols) < sum(1 for dd in range(1, g + 1) if g % dd == 0):
            break
    box = ["(가) a_{1} = %s" % N(A0), "(나) %d%s %d%s 모두 수열 {a_{n}}의 항이다." % (B, jo(B, "과", "와"), C, jo(C, "은", "는")), "(다) a_{10} ≤ %s" % N(L)]
    return dict(type="short", prompt="모든 항이 정수인 등차수열 {a_{n}}이 다음 조건을 만족시킬 때, 가능한 모든 a_{2}의 값의 합을 구하시오.",
                box={"title": "", "lines": box}, answer=str(ans), topic="등차수열(공차의 경우 세기)",
                why="공차 d는 양의 정수이고 %d − (%s) = %d, %d − (%s) = %d의 공약수 → %d의 양의 약수 중 a_{10} = %s + 9d ≤ %s인 d = %s → a_{2} = %s + d의 합 %d" % (B, N(A0), B - A0, C, N(A0), C - A0, gcd(B - A0, C - A0), N(A0), N(L), ", ".join(map(str, sols)), N(A0), ans))


# 6. 등차수열의 항으로 만든 등비수열: a_1, a_j, a_i, ... 의 제M항이 a_k
def kseq(j, i, M):
    t = F(i - 1 - 2 * (j - 1), (j - 1) ** 2)
    if t <= 0:
        return None
    rr = 1 + (j - 1) * t
    ks = [1 + (rr ** (m - 1) - 1) / t for m in range(1, M + 1)]
    if any(k.denominator != 1 for k in ks):
        return None
    return [int(k) for k in ks]


def q6(r):
    while True:
        j = r.choice([2, 2, 3, 4]); i = r.randint(2 * j, 20); M = r.randint(4, 6)
        ks = kseq(j, i, M)
        if ks and ks[1] == j and ks[2] == i and ks[-1] <= 999 and ks[-1] > i:
            break
    ans = ks[-1]
    # 확인: 실제 수열(a_1 = (j−1)^2, d = 분자) 로 등비 확인
    t = F(i - 1 - 2 * (j - 1), (j - 1) ** 2)
    a = lambda n: 1 + (n - 1) * t
    rr = a(j) / a(1)
    assert a(i) / a(j) == rr and all(a(ks[m]) == rr ** m for m in range(M))
    return dict(type="short", prompt="공차가 0이 아닌 등차수열 {a_{n}}에서 세 항 a_{1}, a_{%d}, a_{%d}%s 이 순서대로 등비수열을 이룬다. 이 세 항을 차례로 첫째항, 제2항, 제3항으로 하는 등비수열의 제%d항이 수열 {a_{n}}의 제k항과 같을 때, k의 값을 구하시오." % (j, i, jo(i, "이", "가"), M),
                answer=str(ans), topic="등차수열과 등비수열의 연결",
                why="a_{1} = a, 공차 d로 두면 (a + %s)^2 = a(a + %s) → d = %s, 공비 %s. a + (k − 1)d = a × (%s)^(%d) → k = %d" % (cf(j - 1, "d"), cf(i - 1, "d"), "a" if t == 1 else fs(t) + "a", fs(rr), fs(rr), M - 1, ans))


# 7. a < b < c 자연수 등비, a + b + c = Nn → 가능한 c 의 합 (공비가 분수인 경우 포함)
def q7(r):
    while True:
        Nn = r.randint(40, 320)
        sols = [(a, b, Nn - a - b) for a in range(1, Nn) for b in range(a + 1, Nn) if Nn - a - b > b and b * b == a * (Nn - a - b)]
        frac = [s for s in sols if s[1] % s[0]]
        ans = sum(c for _, _, c in sols)
        if 2 <= len(sols) <= 5 and frac and ans <= 999:
            break
    return dict(type="short", prompt="세 자연수 a, b, c (a < b < c)가 이 순서대로 등비수열을 이루고 a + b + c = %d일 때, 가능한 모든 c의 값의 합을 구하시오." % Nn,
                answer=str(ans), topic="등비중항(공비가 분수인 경우)",
                why="b^2 = ac. 공비가 [[q/p]] (서로소)이면 (a, b, c) = (kp^2, kpq, kq^2) → k(p^2 + pq + q^2) = %d. 가능한 것 %s → c의 합 %d" % (Nn, ", ".join("(%d, %d, %d)" % s for s in sols), ans))


# 8. 등차수열 a_n = pn + q 와 등비수열 b_n = s^n 의 공통항
def q8(r):
    while True:
        p = r.choice([3, 5, 7, 11]); qq = r.randint(-p + 1, p + 3); s = r.choice([2, 3])
        avals = lambda x: x >= p + qq and (x - qq) % p == 0
        common = [(m, s ** m) for m in range(1, 40) if avals(s ** m)]
        if len(common) < 5 or (s - 1) % p == 0 or s % p == 0:
            continue
        K = r.randint(3, 5)
        m, val = common[K - 1]
        kind = r.choice(["m", "l"])
        ans = m if kind == "m" else (val - qq) // p
        if 2 <= ans <= 999 and len({x for x in range(1, 13) if avals(s ** x)}) >= 2:
            break
    an_txt = "%dn%s" % (p, "" if qq == 0 else (" + %d" % qq if qq > 0 else " − %d" % -qq))
    if kind == "m":
        ask = "c_{%d} = b_{m}일 때, m의 값" % K
    else:
        ask = "c_{%d} = a_{l}일 때, l의 값" % K
    return dict(type="short", prompt="두 수열 {a_{n}}, {b_{n}}의 일반항이 a_{n} = %s, b_{n} = %d^n이다. 두 수열에 공통으로 들어 있는 수를 작은 것부터 차례로 c_{1}, c_{2}, c_{3}, ⋯이라 하자. %s을 구하시오." % (an_txt, s, ask),
                answer=str(ans), topic="등차수열과 등비수열의 공통항",
                why="%d^m을 %d%s 나눈 나머지는 주기적으로 되풀이된다. %d^m = %dn + (%s) 꼴(n ≥ 1)이 되는 m = %s, ⋯ → c_{%d} = %d^(%d) = %d → %d" % (s, p, ro(p), s, p, N(qq), ", ".join(str(mm) for mm, _ in common[:K + 1]), K, s, m, val, ans))


# 9. S_p = S_q 와 S_n 최댓값의 범위 → 가능한 a_1 의 합
def q9(r):
    while True:
        p = r.randint(3, 9); q = p + r.randint(2, 8)
        Lo = r.randint(20, 150); Hi = Lo + r.randint(60, 300)
        sols = []
        for d in range(-150, 151):
            num = -(p + q - 1) * d
            if num % 2:
                continue
            a1 = num // 2
            Sn = [n * a1 + n * (n - 1) * d // 2 for n in range(1, 300)]
            if Sn[p - 1] != Sn[q - 1]:
                continue
            if d > 0 or (d == 0 and a1 == 0):     # d > 0 이면 최댓값 없음, 모든 항 0 이면 최댓값 0
                if d == 0 and Lo <= 0 <= Hi:
                    sols.append(a1)
                continue
            mx = max(Sn)
            if Lo <= mx <= Hi:
                sols.append(a1)
        ans = sum(sols)
        if 2 <= len(sols) <= 6 and 10 <= ans <= 999:
            break
    return dict(type="short", prompt="모든 항이 정수인 등차수열 {a_{n}}의 첫째항부터 제n항까지의 합을 S_{n}이라 하자. 수열 {a_{n}}이 다음 조건을 만족시킬 때, 가능한 모든 a_{1}의 값의 합을 구하시오.",
                box={"title": "", "lines": ["(가) S_{%d} = S_{%d}" % (p, q), "(나) S_{n}의 최댓값은 %d 이상 %d 이하이다." % (Lo, Hi)]},
                answer=str(ans), topic="등차수열의 합(최댓값 조건)",
                why="(가)에서 a_{%d} + ⋯ + a_{%d} = 0 → a_{%d} + a_{%d} = 0 → 2a_{1} + %dd = 0. 최댓값이 있으려면 d < 0%s. (나)를 만족시키는 a_{1} = %s → 합 %d" % (p + 1, q, p + 1, q, p + q - 1, "(d는 짝수)" if (p + q - 1) % 2 else "", ", ".join(map(str, sols)), ans))


# 10. a_1 > 0, a_p × a_q < 0, |a_1| + ⋯ + |a_N| = T → 가능한 a_1 의 합
def q10(r):
    while True:
        Nn = r.randint(8, 14); p = r.randint(2, Nn // 2); q = r.randint(p + 2, Nn)
        T = r.randint(40, 400)
        sols = []
        for d in range(-T, 0):              # a_1 > 0 이고 부호가 바뀌려면 d < 0 (d > 0 이면 모든 항이 양수)
            for a1 in range(1, T + 1):
                if (a1 + (p - 1) * d) * (a1 + (q - 1) * d) >= 0:
                    continue
                a = [a1 + (n - 1) * d for n in range(1, Nn + 1)]
                if sum(abs(x) for x in a) == T:
                    sols.append((a1, d))
        ans = sum(a1 for a1, _ in sols)
        if 2 <= len(sols) <= 5 and 10 <= ans <= 999:
            break
    return dict(type="short", prompt="첫째항이 양수이고 모든 항이 정수인 등차수열 {a_{n}}이 다음 조건을 만족시킬 때, 가능한 모든 a_{1}의 값의 합을 구하시오.",
                box={"title": "", "lines": ["(가) a_{%d} × a_{%d} < 0" % (p, q), "(나) |a_{1}| + |a_{2}| + |a_{3}| + ⋯ + |a_{%d}| = %d" % (Nn, T)]},
                answer=str(ans), topic="등차수열과 절댓값(경우 세기)",
                why="a_{1} > 0이고 (가)에서 부호가 바뀌므로 공차 d < 0. 부호가 바뀌는 자리마다 (나)를 식으로 세워 정수해를 찾으면 (a_{1}, d) = %s → a_{1}의 합 %d" % (", ".join("(%d, %d)" % s for s in sols), ans))


if __name__ == "__main__":
    run_chal(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10])
