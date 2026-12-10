# -*- coding: utf-8 -*-
"""확통-01 확률의 뜻과 활용 — ③ 응용·심화 (학교 시험형).
범위: 시행과 사건, 수학적·통계적 확률, 확률의 기본 성질, 덧셈정리, 여사건 (조건부확률·독립은 다음 단원이므로 쓰지 않는다).
규칙: 답은 모두 식으로 계산하고, 전수 조사(itertools)와 공식 두 가지로 서로 확인한다."""
from fractions import Fraction as F
from itertools import product, permutations, combinations
from math import comb, factorial
from gx import *

META = dict(unit="p-prob", tag="확통-01", title="확률의 뜻과 활용", grade="확률과 통계")
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
C_ = lambda n, k: "%sC%s" % (str(n).translate(SUB), str(k).translate(SUB))
H_ = lambda n, k: "%sH%s" % (str(n).translate(SUB), str(k).translate(SUB))
sset = lambda s: "{%s}" % ", ".join(str(x) for x in sorted(s)) if s else "∅"
PRIMES = {2, 3, 5, 7, 11, 13}


def near(p, extra=()):
    """확률 p 의 오답 후보: extra(흔한 실수 값) 뒤에 가까운 분수들을 채운다. 모두 0과 1 사이."""
    out = [w for w in extra if isinstance(w, F) and 0 < w < 1 and w != p]
    d = p.denominator
    st = F(1, 6 * d) if d <= 3 else (F(1, d) if d <= 60 else F(max(1, round(d / 36)), d))
    for k in (1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8, 9):
        w = p + k * st
        if 0 < w < 1: out.append(w)
    for k in (1, -1, 3, -3, 5, -5):      # 후보가 모자라면(분모가 작을 때) 반 칸씩 더 채운다
        w = p + k * st / 2
        if 0 < w < 1: out.append(w)
    return out


def fig_grid(w, h, pts):
    """격자 도로망. pts = {'A': (0, 0), 'B': (w, h), 'P': (x, y)}"""
    u = 26; W = w * u + 44; H = h * u + 40
    X = lambda x: 22 + x * u; Y = lambda y: 20 + (h - y) * u
    b = []
    for i in range(w + 1): b.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#111" stroke-width="1.2"/>' % (X(i), Y(0), X(i), Y(h)))
    for j in range(h + 1): b.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#111" stroke-width="1.2"/>' % (X(0), Y(j), X(w), Y(j)))
    for n, (x, y) in pts.items():
        b.append('<circle cx="%d" cy="%d" r="2.6" fill="#111"/>' % (X(x), Y(y)))
        if n == "A": tx, ty, an = X(x) - 6, Y(y) + 13, "end"
        elif n == "B": tx, ty, an = X(x) + 6, Y(y) - 5, "start"
        else: tx, ty, an = X(x) + 5, Y(y) - 5, "start"
        b.append('<text x="%d" y="%d" font-size="10.5" text-anchor="%s">%s</text>' % (tx, ty, an, n))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%smm" height="%smm" role="img" font-family="serif">%s</svg>') % (W, H, round(W * .3, 1), round(H * .3, 1), "".join(b))


# ───────────────────────── 선택형
def q1(r):   # 하 · 사건, 배반사건, 여사건 (옳지 않은 것)
    while True:
        N = r.choice([8, 9, 10, 12]); S = set(range(1, N + 1))
        pool = [("홀수", {x for x in S if x % 2}), ("짝수", {x for x in S if x % 2 == 0}), ("소수", S & PRIMES), ("3의 배수", {x for x in S if x % 3 == 0}),
                ("4의 배수", {x for x in S if x % 4 == 0}), ("%d의 약수" % N, {x for x in S if N % x == 0}), ("5의 배수", {x for x in S if x % 5 == 0}), ("6 이상의 수", {x for x in S if x >= 6})]
        (na, A), (nb, B), (nc, Cc) = r.sample(pool, 3)
        E = {"A": A, "B": B, "C": Cc}
        if min(len(A), len(B), len(Cc)) < 2 or {na, nb} == {"홀수", "짝수"}: continue
        kinds = {}
        for x, y in ("AB", "AC", "BC"):
            t = not (E[x] & E[y]); kinds["배반" + x + y] = ("%s와 %s는 서로 배반사건이다." % (x, y), t)
        x, y = r.choice(["AB", "AC", "BC"]); I = E[x] & E[y]
        bad = (I | {min(E[x] - I)}) if (E[x] - I) else (I - {max(I)})
        kinds["교"] = [("%s∩%s = %s" % (x, y, sset(I)), True), ("%s∩%s = %s" % (x, y, sset(bad)), False)]
        x, y = r.choice(["AB", "AC", "BC"]); U = E[x] | E[y]
        kinds["합"] = [("n(%s∪%s) = %d" % (x, y, len(U)), True), ("n(%s∪%s) = %d" % (x, y, len(E[x]) + len(E[y]) if (E[x] & E[y]) else len(U) + 1), False)]
        x = r.choice("ABC"); cp = S - E[x]
        kinds["여"] = [("%s의 여사건의 원소의 개수는 %d이다." % (x, len(cp)), True), ("%s의 여사건의 원소의 개수는 %d이다." % (x, len(E[x])), False)] if len(cp) != len(E[x]) else None
        x = r.choice("ABC")
        kinds["확"] = [("P(%s) = %s" % (x, num(F(len(E[x]), N))), True), ("P(%s) = %s" % (x, num(F(len(E[x]) + 1, N))), False)]
        tr, fa = [], []
        for k, v in kinds.items():
            if v is None: continue
            if isinstance(v, tuple): (tr if v[1] else fa).append((k, v[0]))
            else: tr.append((k, v[0][0])); fa.append((k, v[1][0]))
        if not fa: continue
        fk, ft = r.choice(fa); ts = [(k, t) for k, t in tr if k != fk]
        if len(ts) < 4: continue
        ts = r.sample(ts, 4)
        if sum(k.startswith("배반") for k, _ in ts + [(fk, ft)]) > 2: continue
        break
    # 다시 확인: 고른 문장의 참·거짓을 집합으로 한 번 더 계산
    def truth(s):
        if "배반" in s: return not (E[s[0]] & E[s[3]])
        if "∩" in s: return sset(E[s[0]] & E[s[2]]) == s.split(" = ")[1]
        if "∪" in s: return len(E[s[2]] | E[s[4]]) == int(s.split(" = ")[1])
        if "여사건" in s: return N - len(E[s[0]]) == int(s.split("개수는 ")[1].split("이다")[0])
        return num(F(len(E[s[2]]), N)) == s.split(" = ")[1]
    assert all(truth(t) for _, t in ts) and not truth(ft)
    return mcfix(r, 4, "하", "사건과 배반사건·여사건",
                 "1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 임의로 한 장을 뽑는 시행에서 %s가 적힌 카드가 나오는 사건을 A, %s가 적힌 카드가 나오는 사건을 B, %s가 적힌 카드가 나오는 사건을 C라 할 때, 다음 중 옳지 않은 것은?" % (N, N, na, nb, nc),
                 ft, [t for _, t in ts], "A = %s, B = %s, C = %s로 놓고 하나씩 확인한다." % (sset(A), sset(B), sset(Cc)))


def q2(r):   # 하 · 수학적 확률 (주사위 두 개)
    kind = r.choice(["합이하", "합배수", "차", "곱"])
    pairs = list(product(range(1, 7), repeat=2))
    if kind == "합이하":
        k = r.choice([4, 5, 6]); txt = "합이 %d 이하일" % k; f = lambda a, b: a + b <= k
        alt = sum(6 - abs(s - 7) for s in range(2, k + 1)); why = "합이 2, 3, …, %d인 경우의 수를 더하면 %d가지." % (k, alt)
    elif kind == "합배수":
        k = r.choice([3, 4, 5]); txt = "합이 %d의 배수일" % k; f = lambda a, b: (a + b) % k == 0
        alt = sum(6 - abs(s - 7) for s in range(2, 13) if s % k == 0); why = "합이 %s인 경우의 수를 더하면 %d가지." % (", ".join(str(s) for s in range(2, 13) if s % k == 0), alt)
    elif kind == "차":
        k = r.choice([1, 2, 3, 4]); txt = "차가 %d일" % k; f = lambda a, b: abs(a - b) == k
        alt = 2 * (6 - k); why = "(1, %d), (2, %d), …처럼 차가 %d인 순서쌍은 %d × 2 = %d가지." % (1 + k, 2 + k, k, 6 - k, alt)
    else:
        k = r.choice([4, 6, 12]); txt = "곱이 %d일" % k; f = lambda a, b: a * b == k
        alt = sum(1 for a in range(1, 7) if k % a == 0 and k // a <= 6); why = "곱이 %d인 순서쌍은 %d가지." % (k, alt)
    cnt = sum(1 for a, b in pairs if f(a, b)); assert cnt == alt
    p = F(cnt, 36); half = sum(1 for a, b in pairs if a <= b and f(a, b))
    return mc(r, 4, "하", "수학적 확률", "서로 다른 두 개의 주사위를 동시에 던질 때, 나오는 두 눈의 수의 %s 확률은?" % txt, p,
              near(p, [F(half, 36), F(half, 21), F(cnt + 1, 36), F(cnt - 1, 36) if cnt > 1 else F(1, 4)]), why + " 따라서 %s." % num(p))


def q3(r):   # 하 · 통계적 확률 (표)
    if r.random() < .45:
        N = r.choice([8, 10]); w = r.choice([x for x in range(2, N - 1) if 2 * x != N]); p = F(w, N)
        ns = [200, 500, 1000, 2000]; e = r.choice([[5, -6, 4, 0], [-6, 7, -3, 0], [4, 6, -5, 0], [-5, -4, 3, 0]])
        cs = [int(n * p) + d for n, d in zip(ns, e)]
        assert F(cs[-1], ns[-1]) == p and round(N * F(cs[-1], ns[-1])) == w
        return mc(r, 5, "하", "통계적 확률", "흰 공과 검은 공이 합하여 %d개 들어 있는 주머니에서 임의로 한 개의 공을 꺼내어 색을 확인하고 다시 넣는 시행을 반복하여 다음 표를 얻었다. 시행 횟수가 커질수록 흰 공이 나온 상대도수가 일정한 값에 가까워진다고 할 때, 이 주머니에 들어 있는 흰 공의 개수로 가장 알맞은 것은?" % N, w,
                  [N - w] + r.sample([x for x in range(1, N) if x not in (w, N - w)], N - 3), "상대도수는 %d ÷ %d = %s에 가까워진다. %d × %s = %d." % (cs[-1], ns[-1], num(p), N, num(p), w),
                  table={"head": ["시행 횟수"] + [str(n) for n in ns], "rows": [["흰 공이 나온 횟수"] + [str(c) for c in cs]]})
    ctx = r.choice(["불량", "자유투", "발아"])
    ns = [500, 1000, 2000, 5000] if ctx != "자유투" else [100, 200, 500, 1000]
    pc = {"불량": r.choice([2, 3, 4, 6]), "자유투": r.choice([65, 70, 75, 80, 85]), "발아": r.choice([84, 88, 92, 94, 96])}[ctx]; p = F(pc, 100)
    K = {"불량": r.choice([1500, 2500, 3000, 4500]), "자유투": r.choice([40, 60, 80, 120]), "발아": r.choice([150, 250, 350, 450])}[ctx]
    e = r.choice([[3, -4, 2, 0], [-2, 3, -3, 0], [2, 3, -2, 0]]); cs = [int(n * p) + d for n, d in zip(ns, e)]
    ans = K * p; assert ans.denominator == 1 and F(cs[-1], ns[-1]) == p
    if ctx == "불량": pr, row, head = "어느 공장에서 생산한 제품을 임의로 골라 검사하여 다음 표를 얻었다. 검사한 제품 수가 커질수록 불량품의 상대도수가 일정한 값에 가까워진다고 할 때, 이 공장에서 생산한 제품 %d개 중 불량품의 개수로 가장 알맞은 것은?" % K, "불량품 수", "검사한 제품 수"
    elif ctx == "자유투": pr, row, head = "어느 농구 선수의 자유투 기록을 정리하여 다음 표를 얻었다. 던진 횟수가 커질수록 성공한 상대도수가 일정한 값에 가까워진다고 할 때, 이 선수가 자유투를 %d번 던질 때 성공하는 횟수로 가장 알맞은 것은?" % K, "성공한 횟수", "던진 횟수"
    else: pr, row, head = "어느 식물의 씨앗을 심어 싹이 트는지 조사하여 다음 표를 얻었다. 심은 씨앗 수가 커질수록 싹이 튼 상대도수가 일정한 값에 가까워진다고 할 때, 이 씨앗 %d개를 심을 때 싹이 트는 씨앗의 개수로 가장 알맞은 것은?" % K, "싹이 튼 씨앗 수", "심은 씨앗 수"
    step = max(1, int(K * F(1, 100)))
    ws = [K * F(cs[0], ns[0]), int(ans) + step, int(ans) - step, int(ans) + 2 * step, int(ans) - 2 * step, int(ans) + 3 * step, int(ans) - 3 * step, int(ans) + 4 * step]
    ws = [int(x) for x in ws if F(x).denominator == 1 and 0 < x < K]
    return mc(r, 5, "하", "통계적 확률", pr, int(ans), ws, "상대도수는 %d ÷ %d = %s에 가까워진다. %d × %s = %d." % (cs[-1], ns[-1], num(float(p)), K, num(float(p)), ans),
              table={"head": [head] + [str(n) for n in ns], "rows": [[row] + [str(c) for c in cs]]})


def q4(r):   # 중 · 덧셈정리와 여사건
    while True:
        d = r.choice([10, 12, 15, 20]); a, b, c = r.randint(1, 6), r.randint(1, 5), r.randint(1, 6); n = d - a - b - c
        if n >= 1 and a != c: break
    PA, PB, PAB, PU = F(a + b, d), F(b + c, d), F(b, d), F(a + b + c, d)
    v = r.choice([1, 2, 3, 4])
    if v == 1:
        pr = "두 사건 A, B에 대하여 P(A∩B^(C)) = %s, P(A^(C)∩B) = %s, P(A^(C)∩B^(C)) = %s일 때, P(A∩B)의 값은?" % (num(F(a, d)), num(F(c, d)), num(F(n, d)))
        ans = 1 - F(a, d) - F(c, d) - F(n, d); assert ans == PAB; ws = [F(a + c, d), F(n, d), 1 - F(a + c, d), F(a, d) * F(c, d)]
        why = "네 사건은 서로 배반이고 합사건이 표본공간이므로 1 - (%s + %s + %s) = %s." % (num(F(a, d)), num(F(c, d)), num(F(n, d)), num(ans))
    elif v == 2:
        pr = "두 사건 A, B에 대하여 P(A) = %s, P(B) = %s, P(A^(C)∪B^(C)) = %s일 때, P(A∪B)의 값은?" % (num(PA), num(PB), num(1 - PAB))
        ans = PA + PB - (1 - (1 - PAB)); assert ans == PU; ws = [PA + PB, PA + PB - (1 - PAB), 1 - PAB, PAB]
        why = "A^(C)∪B^(C) = (A∩B)^(C)이므로 P(A∩B) = %s. P(A∪B) = %s + %s - %s = %s." % (num(PAB), num(PA), num(PB), num(PAB), num(ans))
    elif v == 3:
        pr = "두 사건 A, B에 대하여 P(A∪B) = %s, P(A∩B^(C)) = %s, P(A∩B) = %s일 때, P(B^(C))의 값은?" % (num(PU), num(F(a, d)), num(PAB))
        ans = 1 - (PU - F(a, d)); assert ans == 1 - PB; ws = [PU - F(a, d), 1 - PU, F(a, d) + PAB, 1 - PU + PAB]
        why = "P(B) = P(A∪B) - P(A∩B^(C)) = %s이므로 P(B^(C)) = %s." % (num(PB), num(ans))
    else:
        pr = "두 사건 A, B에 대하여 P(A^(C)) = %s, P(B) = %s, P(A^(C)∩B^(C)) = %s일 때, P(A∩B^(C))의 값은?" % (num(1 - PA), num(PB), num(F(n, d)))
        ans = (1 - F(n, d)) - PB; assert ans == F(a, d); ws = [PAB, PA, 1 - F(n, d), PA - PB if PA > PB else PB - PA]
        why = "P(A∪B) = 1 - %s = %s. P(A∩B^(C)) = P(A∪B) - P(B) = %s." % (num(F(n, d)), num(PU), num(ans))
    return mc(r, 5, "중", "확률의 덧셈정리와 여사건", pr, ans, near(ans, ws), why)


def q5(r):   # 중 · 순열을 이용한 확률
    v = r.choice(["사이", "이웃않", "양끝"])
    if v == "사이":
        n = r.choice([5, 6, 7]); k = r.choice([1, 2] if n > 5 else [1, 2, 3]); nm = "ABCDEFG"[:n]
        cnt = sum(1 for p in permutations(range(n)) if abs(p.index(0) - p.index(1)) == k + 1)
        p = F(cnt, factorial(n)); assert p == F(2 * (n - k - 1) * factorial(n - 2), factorial(n)) == F(2 * (n - k - 1), n * (n - 1))
        return mc(r, 5, "중", "순열을 이용한 확률", "%s의 %d명이 임의로 일렬로 설 때, A와 B 사이에 %d명이 서게 될 확률은?" % (", ".join(nm), n, k), p,
                  near(p, [p / 2, F(2, n), F(k, n), F(n - k - 1, n * (n - 1) // 2) / 2]), "A, B가 설 자리는 (1, %d), (2, %d), …의 %d쌍이고 A, B를 바꾸는 2가지: %s." % (k + 2, k + 3, n - k - 1, num(p)))
    m, w = r.choice([(3, 2), (4, 2), (3, 3), (4, 3), (5, 2), (4, 4) if v == "양끝" else (5, 2)]); n = m + w
    seq = ["M"] * m + ["W"] * w
    if v == "이웃않":
        cnt = sum(1 for p in permutations(range(n)) if all(not (seq[p[i]] == "W" and seq[p[i + 1]] == "W") for i in range(n - 1)))
        p = F(cnt, factorial(n)); assert cnt == factorial(m) * factorial(m + 1) // factorial(m + 1 - w)
        return mc(r, 5, "중", "순열을 이용한 확률", "남학생 %d명과 여학생 %d명이 임의로 일렬로 설 때, 여학생끼리는 서로 이웃하지 않게 설 확률은?" % (m, w), p,
                  near(p, [1 - p, F(factorial(m) * factorial(w), factorial(n)), F(factorial(w) * factorial(m + 1), factorial(n))]), "남학생 %d명을 먼저 세우고(%d!), 그 사이사이와 양 끝 %d곳 중 %d곳에 여학생을 세운다: %s." % (m, m, m + 1, w, num(p)))
    both = r.random() < .5
    if both:
        cnt = sum(1 for p in permutations(range(n)) if seq[p[0]] == "M" and seq[p[-1]] == "M"); p = F(cnt, factorial(n)); assert p == F(m * (m - 1), n * (n - 1))
        return mc(r, 5, "중", "순열을 이용한 확률", "남학생 %d명과 여학생 %d명이 임의로 일렬로 설 때, 양 끝에 모두 남학생이 서게 될 확률은?" % (m, w), p,
                  near(p, [F(m, n) ** 2, F(m, n), F(w * (w - 1), n * (n - 1)), 2 * p if 2 * p < 1 else p / 2]), "양 끝에 남학생 2명을 세우는 방법 %d × %d가지, 나머지 %d!가지: %s." % (m, m - 1, n - 2, num(p)))
    cnt = sum(1 for p in permutations(range(n)) if seq[p[0]] != seq[p[-1]]); p = F(cnt, factorial(n)); assert p == F(2 * m * w, n * (n - 1))
    return mc(r, 5, "중", "순열을 이용한 확률", "남학생 %d명과 여학생 %d명이 임의로 일렬로 설 때, 양 끝에 서는 두 학생의 성별이 서로 다를 확률은?" % (m, w), p,
              near(p, [p / 2, 1 - p, F(m * w, n * n)]), "양 끝이 (남, 여) 또는 (여, 남): 2 × %d × %d × %d!가지이므로 %s." % (m, w, n - 2, num(p)))


def q6(r):   # 중 · 조합을 이용한 확률
    v = r.choice(["같은수", "많이", "포함"])
    while True:
        m, w = r.randint(3, 5), r.randint(3, 5)
        if m != w or v == "포함": break
    n = m + w; people = ["M"] * m + ["W"] * w
    if v == "같은수":
        k = 4; cnt = sum(1 for c in combinations(range(n), k) if sum(people[i] == "M" for i in c) == 2); p = F(cnt, comb(n, k)); assert cnt == comb(m, 2) * comb(w, 2)
        return mc(r, 5, "중", "조합을 이용한 확률", "남학생 %d명과 여학생 %d명 중에서 임의로 4명의 대표를 뽑을 때, 남학생과 여학생이 같은 수만큼 뽑힐 확률은?" % (m, w), p,
                  near(p, [F(comb(m, 2) + comb(w, 2), comb(n, 4)), F(m * w, comb(n, 4)), 1 - p]), "%s × %s ÷ %s = %s." % (C_(m, 2), C_(w, 2), C_(n, 4), num(p)))
    if v == "많이":
        k = 3; cnt = sum(1 for c in combinations(range(n), k) if sum(people[i] == "M" for i in c) >= 2); p = F(cnt, comb(n, k)); assert cnt == comb(m, 3) + comb(m, 2) * w
        return mc(r, 5, "중", "조합을 이용한 확률", "남학생 %d명과 여학생 %d명 중에서 임의로 3명의 대표를 뽑을 때, 남학생이 여학생보다 많이 뽑힐 확률은?" % (m, w), p,
                  near(p, [F(comb(m, 2) * w, comb(n, 3)), F(comb(m, 3), comb(n, 3)), 1 - p, F(m, n)]), "남 3명 또는 남 2명·여 1명: (%s + %s × %d) ÷ %s = %s." % (C_(m, 3), C_(m, 2), w, C_(n, 3), num(p)))
    n = r.choice([7, 8, 9, 10]); k = r.choice([3, 4])
    cnt = sum(1 for c in combinations(range(n), k) if 0 in c and 1 not in c); p = F(cnt, comb(n, k)); assert cnt == comb(n - 2, k - 1)
    return mc(r, 5, "중", "조합을 이용한 확률", "A, B를 포함한 %d명의 학생 중에서 임의로 %d명의 대표를 뽑을 때, A는 뽑히고 B는 뽑히지 않을 확률은?" % (n, k), p,
              near(p, [F(comb(n - 1, k - 1), comb(n, k)), F(comb(n - 2, k), comb(n, k)), F(comb(n - 2, k - 2), comb(n, k)), F(1, n)]), "A를 뽑고 A, B를 뺀 %d명 중 %d명: %s ÷ %s = %s." % (n - 2, k - 1, C_(n - 2, k - 1), C_(n, k), num(p)))


_SUBS = [frozenset(c) for k in range(6) for c in combinations(range(5), k)]
_P = lambda A: F(len(A), 5)
_ALL = frozenset(range(5))
_GEN = [  # (문장, 모든 사건 A, B 에 대해 성립하는지 검사하는 함수, 참·거짓)
    ("P(A∪B) ≤ P(A) + P(B)이다.", lambda A, B: _P(A | B) <= _P(A) + _P(B), True),
    ("A ⊂ B이면 P(A) ≤ P(B)이다.", lambda A, B: (not A <= B) or _P(A) <= _P(B), True),
    ("P(A) + P(B) = 1이면 B는 A의 여사건이다.", lambda A, B: _P(A) + _P(B) != 1 or B == _ALL - A, False),
    ("A와 B가 서로 배반사건이면 P(A) + P(B) = 1이다.", lambda A, B: bool(A & B) or _P(A) + _P(B) == 1, False),
    ("A와 B가 서로 배반사건이면 P(A) + P(B) ≤ 1이다.", lambda A, B: bool(A & B) or _P(A) + _P(B) <= 1, True),
    ("P(A∪B) = 1이면 A와 B는 서로 여사건이다.", lambda A, B: _P(A | B) != 1 or B == _ALL - A, False),
    ("P(A^(C)∩B^(C)) = 1 - P(A∪B)이다.", lambda A, B: _P((_ALL - A) & (_ALL - B)) == 1 - _P(A | B), True),
    ("P(A^(C)∪B^(C)) = 1 - P(A∪B)이다.", lambda A, B: _P((_ALL - A) | (_ALL - B)) == 1 - _P(A | B), False),
    ("P(A) ≤ P(B)이면 A ⊂ B이다.", lambda A, B: _P(A) > _P(B) or A <= B, False),
    ("P(A∩B) ≤ P(A) ≤ P(A∪B)이다.", lambda A, B: _P(A & B) <= _P(A) <= _P(A | B), True),
    ("A와 B가 서로 여사건이면 A와 B는 서로 배반사건이다.", lambda A, B: B != _ALL - A or not (A & B), True),
    ("P(A) + P(B) > 1이면 A와 B는 서로 배반사건이 아니다.", lambda A, B: _P(A) + _P(B) <= 1 or bool(A & B), True),
    ("P(A∪B) = P(A) + P(B)이면 P(A∩B) = 0이다.", lambda A, B: _P(A | B) != _P(A) + _P(B) or _P(A & B) == 0, True),
    ("P(A∩B) = P(A)이면 A = B이다.", lambda A, B: _P(A & B) != _P(A) or A == B, False),
]
for _s, _f, _t in _GEN: assert all(_f(A, B) for A in _SUBS for B in _SUBS) == _t, _s   # 원소 5개인 표본공간의 모든 사건 쌍으로 전수 확인


def q7(r):   # 중 · 보기 합답형 (확률의 기본 성질)
    while True:
        st = r.sample(_GEN, 3)
        if 1 <= sum(t for _, _, t in st) <= 2: break
    return bogi(r, 5, "중", "확률의 기본 성질", "표본공간 S의 두 사건 A, B에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은? (단, 표본공간의 각 근원사건이 일어날 가능성은 모두 같은 정도로 기대된다.)", [(s, t) for s, _, t in st],
                "거짓인 문장은 반례를 찾는다. 예: 주사위 한 개를 던질 때 A = {1, 2, 3}, B = {1, 2, 4} 또는 A = {1}, B = {2}.")


def q8(r):   # 중 · 여사건 (적어도)
    v = r.choice(["주사위", "카드", "불량"])
    if v == "주사위":
        k = r.choice(["짝수", "3의 배수", "5의 배수"]); n = r.choice([2, 3]) if k != "짝수" else 3
        good = {"짝수": lambda x: x % 2 == 0, "3의 배수": lambda x: x % 3 == 0, "5의 배수": lambda x: x % 5 == 0}[k]
        def prod(t):
            q = 1
            for x in t: q *= x
            return q
        cnt = sum(1 for t in product(range(1, 7), repeat=n) if good(prod(t))); p = F(cnt, 6 ** n)
        bad = sum(1 for x in range(1, 7) if not good(x)); assert p == 1 - F(bad, 6) ** n
        return mc(r, 5, "중", "여사건의 확률", "한 개의 주사위를 %d번 던질 때, 나오는 눈의 수의 곱이 %s일 확률은?" % (n, k), p,
                  near(p, [1 - p, 1 - F(6 - bad, 6) ** n, F(6 - bad, 6), F(6 - bad, 6) ** n]), "여사건: %d번 모두 %s가 아닌 눈이 나온다. 1 - (%s)^%d = %s." % (n, {"짝수": "짝수", "3의 배수": "3의 배수", "5의 배수": "5"}[k], num(F(bad, 6)), n, num(p)))
    if v == "카드":
        N = r.choice([7, 8, 9, 10]); k = r.choice(["곱짝", "최소"])
        if k == "곱짝":
            cnt = sum(1 for c in combinations(range(1, N + 1), 3) if (c[0] * c[1] * c[2]) % 2 == 0); p = F(cnt, comb(N, 3)); odd = (N + 1) // 2; assert p == 1 - F(comb(odd, 3), comb(N, 3))
            return mc(r, 5, "중", "여사건의 확률", "1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 임의로 3장을 동시에 뽑을 때, 뽑은 카드에 적힌 세 수의 곱이 짝수일 확률은?" % (N, N), p,
                      near(p, [1 - p, 1 - F(comb(N - odd, 3), comb(N, 3)), F(N - odd, N)]), "여사건: 세 수가 모두 홀수. 1 - %s ÷ %s = %s." % (C_(odd, 3), C_(N, 3), num(p)))
        t = r.choice([2, 3]); cnt = sum(1 for c in combinations(range(1, N + 1), 3) if min(c) <= t); p = F(cnt, comb(N, 3)); assert p == 1 - F(comb(N - t, 3), comb(N, 3))
        return mc(r, 5, "중", "여사건의 확률", "1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 임의로 3장을 동시에 뽑을 때, 뽑은 카드에 적힌 수 중 가장 작은 수가 %d 이하일 확률은?" % (N, N, t), p,
                  near(p, [1 - p, F(t, N), 1 - F(comb(N - t - 1, 3), comb(N, 3)), F(comb(t, 1) * comb(N - t, 2), comb(N, 3))]), "여사건: 세 수가 모두 %d 이상. 1 - %s ÷ %s = %s." % (t + 1, C_(N - t, 3), C_(N, 3), num(p)))
    N = r.choice([8, 9, 10, 12]); d = r.choice([2, 3]); k = r.choice([2, 3])
    cnt = sum(1 for c in combinations(range(N), k) if min(c) < d); p = F(cnt, comb(N, k)); assert p == 1 - F(comb(N - d, k), comb(N, k))
    return mc(r, 5, "중", "여사건의 확률", "%d개의 제품 중 %d개의 불량품이 섞여 있다. 이 중에서 임의로 %d개의 제품을 동시에 꺼낼 때, 불량품이 적어도 1개 포함될 확률은?" % (N, d, k), p,
              near(p, [1 - p, F(d * comb(N - d, k - 1), comb(N, k)), F(d, N), F(comb(d, 2), comb(N, 2))]), "여사건: 모두 불량품이 아니다. 1 - %s ÷ %s = %s." % (C_(N - d, k), C_(N, k), num(p)))


def q9(r):   # 중상 · 함수의 개수와 확률
    v = r.choice(["증가", "비감소", "치역2", "일대일아님"])
    k = 3 if v != "치역2" else r.choice([3, 4]); m = r.choice([4, 5, 6]) if v != "치역2" else r.choice([3, 4])
    fs = list(product(range(1, m + 1), repeat=k)); X = "{%s}" % ", ".join(str(i) for i in range(1, k + 1)); Y = "{%s}" % ", ".join(str(i) for i in range(1, m + 1))
    head = "두 집합 X = %s, Y = %s에 대하여 X에서 Y로의 모든 함수 f 중에서 임의로 하나를 택할 때, " % (X, Y)
    if v == "증가":
        cnt = sum(1 for f in fs if f[0] < f[1] < f[2]); assert cnt == comb(m, 3); p = F(cnt, m ** 3)
        return mc(r, 6, "중상", "함수의 개수와 확률", head + "f(1) < f(2) < f(3)을 만족시킬 확률은?", p, near(p, [F(comb(m + 2, 3), m ** 3), F(m * (m - 1) * (m - 2), m ** 3), F(comb(m, 3), comb(m + 2, 3))]),
                  "전체 %d^3 = %d개. Y에서 서로 다른 3개를 골라 작은 것부터 대응시키면 되므로 %s = %d개: %s." % (m, m ** 3, C_(m, 3), cnt, num(p)))
    if v == "비감소":
        cnt = sum(1 for f in fs if f[0] <= f[1] <= f[2]); assert cnt == comb(m + 2, 3); p = F(cnt, m ** 3)
        return mc(r, 6, "중상", "함수의 개수와 확률", head + "f(1) ≤ f(2) ≤ f(3)을 만족시킬 확률은?", p, near(p, [F(comb(m, 3), m ** 3), F(m * (m - 1) * (m - 2), m ** 3), F(comb(m, 3) + m, m ** 3)]),
                  "전체 %d^3 = %d개. Y에서 중복을 허용하여 3개를 고르면 되므로 %s = %s = %d개: %s." % (m, m ** 3, H_(m, 3), C_(m + 2, 3), cnt, num(p)))
    if v == "치역2":
        cnt = sum(1 for f in fs if len(set(f)) == 2); assert cnt == comb(m, 2) * (2 ** k - 2); p = F(cnt, m ** k)
        return mc(r, 6, "중상", "함수의 개수와 확률", head + "치역의 원소의 개수가 2일 확률은?", p, near(p, [F(comb(m, 2) * 2 ** k, m ** k) if comb(m, 2) * 2 ** k < m ** k else F(1, 3), F(comb(m, 2), m ** k), F(m * (m - 1), m ** k), 1 - p]),
                  "전체 %d^%d = %d개. 치역이 될 2개를 고르고(%s), 두 값이 모두 쓰이게 대응: %d × (2^%d - 2) = %d개: %s." % (m, k, m ** k, C_(m, 2), comb(m, 2), k, cnt, num(p)))
    cnt = sum(1 for f in fs if len(set(f)) < 3); assert cnt == m ** 3 - m * (m - 1) * (m - 2); p = F(cnt, m ** 3)
    return mc(r, 6, "중상", "함수의 개수와 확률", head + "f가 일대일함수가 아닐 확률은?", p, near(p, [1 - p, 1 - F(comb(m, 3), m ** 3), F(m, m ** 3)]),
              "전체 %d^3 = %d개, 일대일함수는 %d × %d × %d = %d개이므로 1 - %s = %s." % (m, m ** 3, m, m - 1, m - 2, m * (m - 1) * (m - 2), num(1 - p), num(p)))


def _paths(a, b): return comb(abs(b[0] - a[0]) + abs(b[1] - a[1]), abs(b[0] - a[0]))


def q10(r):  # 중상 · 최단 경로와 확률 (그림)
    while True:
        w, h = r.choice([(4, 3), (4, 2), (3, 3), (5, 2), (5, 3), (4, 4)]); P = (r.randint(1, w - 1), r.randint(1, h - 1)); v = r.choice(["지남", "안지남", "둘다"])
        Q = (r.randint(P[0], w), r.randint(P[1], h))
        if v == "둘다" and (Q == P or Q == (w, h) or Q[0] + Q[1] - P[0] - P[1] < 2): continue
        break
    A, B = (0, 0), (w, h)
    # 전수 조사: 오른쪽 w번, 위쪽 h번의 모든 배열
    tot = 0; viaP = 0; viaPQ = 0
    for ups in combinations(range(w + h), h):
        x = y = 0; seen = {(0, 0)}
        for i in range(w + h):
            if i in ups: y += 1
            else: x += 1
            seen.add((x, y))
        tot += 1; viaP += P in seen; viaPQ += (P in seen and Q in seen)
    assert tot == _paths(A, B) and viaP == _paths(A, P) * _paths(P, B) and viaPQ == _paths(A, P) * _paths(P, Q) * _paths(Q, B)
    pts = {"A": A, "B": B, "P": P}
    if v == "둘다": pts["Q"] = Q
    fig = fig_grid(w, h, pts)
    head = "오른쪽 그림과 같은 바둑판 모양의 도로망이 있다. A지점에서 B지점까지 최단 거리로 가는 경로 중에서 임의로 하나를 택할 때, "
    if v == "지남":
        p = F(viaP, tot); return mc(r, 6, "중상", "최단 경로와 확률", head + "그 경로가 P지점을 지날 확률은?", p, near(p, [1 - p, F(_paths(A, P) + _paths(P, B), tot), F(_paths(A, P), tot)]),
                                    "전체 %d가지, A→P %d가지, P→B %d가지: %d × %d ÷ %d = %s." % (tot, _paths(A, P), _paths(P, B), _paths(A, P), _paths(P, B), tot, num(p)), fig=fig)
    if v == "안지남":
        p = 1 - F(viaP, tot); return mc(r, 6, "중상", "최단 경로와 확률", head + "그 경로가 P지점을 지나지 않을 확률은?", p, near(p, [1 - p, 1 - F(_paths(A, P) + _paths(P, B), tot), F(_paths(P, B), tot)]),
                                      "전체 %d가지, P를 지나는 경로 %d × %d = %d가지이므로 1 - %s = %s." % (tot, _paths(A, P), _paths(P, B), viaP, num(1 - p), num(p)), fig=fig)
    p = F(viaPQ, tot)
    return mc(r, 6, "중상", "최단 경로와 확률", head + "그 경로가 두 지점 P, Q를 모두 지날 확률은?", p, near(p, [F(viaP, tot), F(_paths(A, Q) * _paths(Q, B), tot), F(_paths(A, P) + _paths(P, Q) + _paths(Q, B), tot)]),
              "전체 %d가지, A→P→Q→B: %d × %d × %d = %d가지이므로 %s." % (tot, _paths(A, P), _paths(P, Q), _paths(Q, B), viaPQ, num(p)), fig=fig)


def q11(r):  # 상 · 방정식·부등식과 확률
    if r.random() < .5:
        form, cond, alt = r.choice([("x^2 + ax + b = 0", lambda a, b: a * a - 4 * b, "a^2 - 4b"), ("x^2 + 2ax + b = 0", lambda a, b: a * a - b, "a^2 - b"),
                                    ("x^2 + ax + 2b = 0", lambda a, b: a * a - 8 * b, "a^2 - 8b"), ("x^2 - 2ax + 3b = 0", lambda a, b: a * a - 3 * b, "a^2 - 3b"), ("bx^2 + ax + 1 = 0", lambda a, b: a * a - 4 * b, "a^2 - 4b")])
        kind = r.choice(["실근", "서로 다른 두 실근", "허근"])
        ok = {"실근": lambda D: D >= 0, "서로 다른 두 실근": lambda D: D > 0, "허근": lambda D: D < 0}[kind]
        cnt = sum(1 for a, b in product(range(1, 7), repeat=2) if ok(cond(a, b)))
        byA = [sum(1 for b in range(1, 7) if ok(cond(a, b))) for a in range(1, 7)]; assert sum(byA) == cnt
        if not 3 <= cnt <= 33: return q11(r)
        p = F(cnt, 36); eq = sum(1 for a, b in product(range(1, 7), repeat=2) if cond(a, b) == 0)
        txt = {"실근": "실근을 가질", "서로 다른 두 실근": "서로 다른 두 실근을 가질", "허근": "서로 다른 두 허근을 가질"}[kind]
        return mc(r, 6, "상", "이차방정식과 확률", "한 개의 주사위를 두 번 던져서 나오는 눈의 수를 차례로 a, b라 할 때, x에 대한 이차방정식 %s이 %s 확률은?" % (form, txt), p,
                  near(p, [1 - p, F(cnt + eq, 36), F(cnt - eq, 36) if cnt > eq else F(1, 36), F(cnt + 1, 36)]),
                  "판별식에서 %s %s 0. a = 1, 2, …, 6일 때 b의 개수는 차례로 %s이므로 %d가지: %s." % (alt, {"실근": "≥", "서로 다른 두 실근": ">", "허근": "<"}[kind], ", ".join(map(str, byA)), cnt, num(p)))
    txt, f, alt, why = r.choice([
        ("a ≤ b < c", lambda a, b, c: a <= b < c, sum(b * (6 - b) for b in range(1, 7)), "b의 값마다 a는 b가지, c는 (6 - b)가지: 5 + 8 + 9 + 8 + 5 = 35"),
        ("a < b ≤ c", lambda a, b, c: a < b <= c, sum((b - 1) * (7 - b) for b in range(1, 7)), "b의 값마다 a는 (b - 1)가지, c는 (7 - b)가지: 5 + 8 + 9 + 8 + 5 = 35"),
        ("(a - b)(b - c) = 0", lambda a, b, c: (a - b) * (b - c) == 0, 36 + 36 - 6, "a = b인 경우 36, b = c인 경우 36, a = b = c인 경우 6: 36 + 36 - 6 = 66"),
        ("a + b = c", lambda a, b, c: a + b == c, sum(c - 1 for c in range(2, 7)), "c = 2, 3, …, 6일 때 (a, b)는 각각 1, 2, 3, 4, 5가지: 15"),
        ("a + b < c", lambda a, b, c: a + b < c, sum(comb(c - 1, 2) for c in range(3, 7)), "c = 3, 4, 5, 6일 때 (a, b)는 각각 1, 3, 6, 10가지: 20"),
        ("(a - b)(b - c)(c - a) ≠ 0", lambda a, b, c: (a - b) * (b - c) * (c - a) != 0, 120, "a, b, c가 모두 달라야 하므로 6 × 5 × 4 = 120"),
        ("a × b = c", lambda a, b, c: a * b == c, sum(sum(1 for a in range(1, 7) if c % a == 0) for c in range(1, 7)), "c의 약수의 개수만큼: 1 + 2 + 2 + 3 + 2 + 4 = 14")])
    cnt = sum(1 for t in product(range(1, 7), repeat=3) if f(*t)); assert cnt == alt; p = F(cnt, 216)
    return mc(r, 6, "상", "조건을 만족시키는 순서쌍과 확률", "한 개의 주사위를 세 번 던져서 나오는 눈의 수를 차례로 a, b, c라 할 때, %s일 확률은?" % txt, p,
              near(p, [F(cnt + 6, 216), F(cnt - 6, 216) if cnt > 6 else F(1, 216), F(cnt, 216) * 2 if cnt < 100 else 1 - p, F(comb(6, 3), 216), F(1, 6)]), why + "가지. %d ÷ 216 = %s." % (cnt, num(p)))


def q12(r):  # 상 · 같은 것이 있는 순열과 확률
    while True:
        word = r.choice(["AABBC", "AABBCC", "AABBCD", "AAABBC", "AAABCD", "AABCD"]); v = r.choice(["이웃않", "양끝같", "양끝다름", "붙음"])
        n = len(word); arr = sorted(set(permutations(word)))
        tot = len(arr); den = 1
        for ch in set(word): den *= factorial(word.count(ch))
        assert tot == factorial(n) // den
        f = {"이웃않": lambda s: all(s[i] != s[i + 1] for i in range(n - 1)), "양끝같": lambda s: s[0] == s[-1], "양끝다름": lambda s: s[0] != s[-1],
             "붙음": lambda s: all("".join(s).count(ch * word.count(ch)) == 1 for ch in set(word) if word.count(ch) > 1)}[v]
        cnt = sum(1 for s in arr if f(s))
        lab = sum(1 for s in permutations(range(n)) if f(tuple(word[i] for i in s)))       # 같은 문자도 구별한 n! 가지로 다시 센다
        assert F(cnt, tot) == F(lab, factorial(n))
        p = F(cnt, tot)
        if 0 < p < 1 and p.denominator <= 60 and not (v == "양끝다름" and word in ("AABCD",)): break
    txt = {"이웃않": "같은 문자끼리는 서로 이웃하지 않을", "양끝같": "양 끝에 같은 문자가 올", "양끝다름": "양 끝에 서로 다른 문자가 올", "붙음": "같은 문자끼리는 모두 이웃할"}[v]
    return mc(r, 6, "상", "같은 것이 있는 순열과 확률", "%d개의 문자 %s를 임의로 일렬로 나열할 때, %s 확률은?" % (n, ", ".join(word), txt), p,
              near(p, [1 - p, F(cnt, factorial(n) // 2) if F(cnt, factorial(n) // 2) < 1 else p / 2, p / 2, F(cnt + 2, tot) if cnt + 2 < tot else p / 3]),
              "전체 %d!%s = %d가지, 조건을 만족시키는 나열은 %d가지이므로 %s." % (n, " ÷ (" + " × ".join("%d!" % word.count(ch) for ch in sorted(set(word)) if word.count(ch) > 1) + ")", tot, cnt, num(p)))


# ───────────────────────── 서답형
def s1(r):   # 중 · 단답: 배반사건의 덧셈
    if r.random() < .5:
        while True:
            a, b, c = r.randint(2, 5), r.randint(2, 5), r.randint(2, 4)
            if max(a, b, c) >= 3 and len({a, b, c}) >= 2: break
        n = a + b + c; col = ["흰"] * a + ["검"] * b + ["파"] * c
        cnt = sum(1 for t in combinations(range(n), 3) if len({col[i] for i in t}) == 1); p = F(cnt, comb(n, 3)); assert cnt == comb(a, 3) + comb(b, 3) + comb(c, 3)
        return short(6, "중", "배반사건의 확률의 덧셈", "흰 공 %d개, 검은 공 %d개, 파란 공 %d개가 들어 있는 주머니에서 임의로 3개의 공을 동시에 꺼낼 때, 꺼낸 공이 모두 같은 색일 확률을 구하시오." % (a, b, c),
                     num(p), "세 사건은 서로 배반: (%s + %s + %s) ÷ %s = %s." % (C_(a, 3), C_(b, 3), C_(c, 3), C_(n, 3), num(p)), accept=["%d/%d" % (p.numerator, p.denominator)])
    N = r.choice([7, 8, 9, 10, 11]); k = r.choice(["짝수", "홀수", "3의 배수"])
    f = {"짝수": lambda s: s % 2 == 0, "홀수": lambda s: s % 2 == 1, "3의 배수": lambda s: s % 3 == 0}[k]
    cnt = sum(1 for x, y in combinations(range(1, N + 1), 2) if f(x + y)); p = F(cnt, comb(N, 2))
    od, ev = (N + 1) // 2, N // 2; r0, r1, r2 = N // 3, (N + 2) // 3, (N + 1) // 3
    alt = {"짝수": comb(od, 2) + comb(ev, 2), "홀수": od * ev, "3의 배수": comb(r0, 2) + r1 * r2}[k]; assert cnt == alt
    why = {"짝수": "(홀, 홀) 또는 (짝, 짝): (%s + %s) ÷ %s" % (C_(od, 2), C_(ev, 2), C_(N, 2)), "홀수": "(홀, 짝): %d × %d ÷ %s" % (od, ev, C_(N, 2)),
           "3의 배수": "3으로 나눈 나머지가 (0, 0) 또는 (1, 2): (%s + %d × %d) ÷ %s" % (C_(r0, 2), r1, r2, C_(N, 2))}[k]
    return short(6, "중", "배반사건의 확률의 덧셈", "1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 임의로 2장을 동시에 뽑을 때, 뽑은 카드에 적힌 두 수의 합이 %s일 확률을 구하시오." % (N, N, k),
                 num(p), why + " = %s." % num(p), accept=["%d/%d" % (p.numerator, p.denominator)])


def s2(r):   # 중상 · 서술: 최댓값·최솟값의 확률
    kind = r.choice(["최댓값", "최솟값"]); dice = r.random() < .6
    N = 6 if dice else r.choice([5, 7, 8]); k = r.randint(3, N - 1) if kind == "최댓값" else r.randint(2, N - 2)
    cnt = sum(1 for t in product(range(1, N + 1), repeat=3) if (max(t) if kind == "최댓값" else min(t)) == k)
    hi, lo = (k, k - 1) if kind == "최댓값" else (N - k + 1, N - k); assert cnt == hi ** 3 - lo ** 3; p = F(cnt, N ** 3)
    setup = "한 개의 주사위를 3번 던질 때, 나오는 눈의 수" if dice else "1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드가 들어 있는 상자에서 임의로 한 장의 카드를 꺼내어 수를 확인하고 다시 넣는 시행을 3번 반복할 때, 꺼낸 카드에 적힌 수" % (N, N)
    w1 = "%d 이하" % k if kind == "최댓값" else "%d 이상" % k; w2 = "%d 이하" % (k - 1) if kind == "최댓값" else "%d 이상" % (k + 1)
    return essay(8, "중상", "최댓값·최솟값의 확률", "%s의 %s이 %d일 확률을 구하시오. (풀이 과정을 쓰시오.)" % (setup, kind, k), num(p),
                 [("세 수가 모두 %s일 확률 %s" % (w1, num(F(hi, N) ** 3)), 3), ("세 수가 모두 %s일 확률 %s" % (w2, num(F(lo, N) ** 3)), 3), ("두 확률의 차 %s" % num(p), 2)],
                 "%s이 %d이려면 세 수가 모두 %s이면서, 모두 %s인 경우는 아니어야 한다.\n세 수가 모두 %s일 확률은 (%s)^3 = %s, 모두 %s일 확률은 (%s)^3 = %s.\n따라서 구하는 확률은 %s - %s = %s." % (kind, k, w1, w2, w1, num(F(hi, N)), num(F(hi, N) ** 3), w2, num(F(lo, N)), num(F(lo, N) ** 3), num(F(hi, N) ** 3), num(F(lo, N) ** 3), num(p)), lines=30)


def s3(r):   # 상 · 서술: 확률이 주어졌을 때 공의 개수
    while True:
        m = r.randint(2, 5); n = r.randint(2, 7); v = r.choice(["다른색", "모두흰"])
        if n <= m or n + m < 5: continue
        T = n + m
        P2 = lambda x: F(2 * x * m, (x + m) * (x + m - 1)) if v == "다른색" else F(x * (x - 1), (x + m) * (x + m - 1))
        p = P2(n); sols = [x for x in range(1, 200) if P2(x) == p]
        if p.denominator > 40: continue
        extra = v == "다른색" and len(sols) > 1
        if extra and [x for x in sols if x > m] != [n]: continue
        if not extra and sols != [n]: continue
        break
    col = ["W"] * n + ["B"] * m
    chk = F(sum(1 for t in combinations(range(T), 2) if (col[t[0]] != col[t[1]] if v == "다른색" else col[t[0]] == col[t[1]] == "W")), comb(T, 2)); assert chk == p
    q = F(sum(1 for t in combinations(range(T), 3) if sum(col[i] == "W" for i in t) >= 2), comb(T, 3)); assert q == F(comb(n, 3) + comb(n, 2) * m, comb(T, 3))
    cond = "꺼낸 2개의 공의 색이 서로 다를" if v == "다른색" else "꺼낸 2개의 공이 모두 흰 공일"
    more = " (단, 흰 공이 검은 공보다 많다.)" if v == "다른색" else ""
    expr = "[[%s/(n + %d)(n + %d)]]" % ("%dn" % (2 * m) if v == "다른색" else "n(n - 1)", m, m - 1)
    # 이차방정식: 다른색 p(n+m)(n+m-1) = 2mn / 모두흰 p(n+m)(n+m-1) = n(n-1)
    a2, b2, c2 = (p.numerator, p.numerator * (2 * m - 1) - 2 * m * p.denominator, p.numerator * m * (m - 1)) if v == "다른색" else (p.numerator - p.denominator, p.numerator * (2 * m - 1) + p.denominator, p.numerator * m * (m - 1))
    assert a2 * n * n + b2 * n + c2 == 0
    g = math.gcd(math.gcd(abs(a2), abs(b2)), abs(c2)); a2, b2, c2 = [x // g * (1 if a2 > 0 else -1) for x in (a2, b2, c2)]
    other = "" if not extra else " 흰 공이 검은 공보다 많으므로 n > %d." % m
    return essay(10, "상", "확률을 이용하여 미지수 구하기",
                 "흰 공 n개와 검은 공 %d개가 들어 있는 주머니에서 임의로 2개의 공을 동시에 꺼낼 때, %s 확률이 %s이다. 다음 물음에 답하시오.%s (풀이 과정을 쓰시오.)\n(1) n의 값을 구하시오.\n(2) 이 주머니에서 임의로 3개의 공을 동시에 꺼낼 때, 흰 공이 2개 이상 나올 확률을 구하시오." % (m, cond, num(p), more),
                 "(1) n = %d  (2) %s" % (n, num(q)),
                 [("확률을 n에 대한 식 %s로 나타냄" % expr, 3), ("이차방정식 %s = 0을 세움" % poly([a2, b2, c2], "n"), 2), ("n = %d" % n, 2), ("(2) %s" % num(q), 3)],
                 "(1) 전체 경우의 수는 %s = [[(n + %d)(n + %d)/2]]이므로 확률은 %s = %s.\n정리하면 %s = 0이고 n은 자연수이므로%s n = %d.\n(2) 흰 공 %d개, 검은 공 %d개에서 흰 공 3개 또는 흰 공 2개·검은 공 1개: (%s + %s × %d) ÷ %s = %s." % (
                     "n + %d" % m + "개에서 2개를 뽑는 조합의 수", m, m - 1, expr, num(p), poly([a2, b2, c2], "n"), other, n, n, m, C_(n, 3), C_(n, 2), m, C_(T, 3), num(q)), lines=34)


def s4(r):   # 최상 · 서술: 나머지로 분류하여 경우 나누기
    N = r.choice([8, 9, 10, 11, 12]); nums = range(1, N + 1); tot = comb(N, 3)
    if r.random() < .7:
        t = r.choice([0, 0, 1, 2]); rc = [sum(1 for x in nums if x % 3 == i) for i in range(3)]
        cnt = sum(1 for c in combinations(nums, 3) if sum(c) % 3 == t)
        cases = [(i, j, k) for i in range(3) for j in range(i, 3) for k in range(j, 3) if (i + j + k) % 3 == t]
        def ways(cs):
            w = 1
            for i in range(3): w *= comb(rc[i], cs.count(i))
            return w
        def wtxt(cs):
            return " × ".join((C_(rc[i], cs.count(i)) if cs.count(i) > 1 else str(rc[i])) for i in range(3) if cs.count(i))
        assert sum(ways(cs) for cs in cases) == cnt; p = F(cnt, tot)
        goal = "3의 배수일" if t == 0 else "3으로 나눈 나머지가 %d일" % t
        return essay(14, "최상", "나머지로 분류하는 확률",
                     "1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 임의로 3장을 동시에 뽑을 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 1부터 %d까지의 자연수 중 3으로 나눈 나머지가 0, 1, 2인 수의 개수를 차례로 구하시오.\n(2) 뽑은 카드에 적힌 세 수의 합이 %s 확률을 구하시오." % (N, N, N, goal),
                     "(1) %d, %d, %d  (2) %s" % (rc[0], rc[1], rc[2], num(p)),
                     [("(1) 나머지가 0, 1, 2인 수의 개수 %d, %d, %d" % tuple(rc), 3), ("세 수의 나머지의 조합 %s을 모두 찾음" % ", ".join("(%d, %d, %d)" % cs for cs in cases), 4),
                      ("경우의 수 %s = %d" % (" + ".join(str(ways(cs)) for cs in cases), cnt), 4), ("확률 %s" % num(p), 3)],
                     "(1) 나머지가 0, 1, 2인 수는 차례로 %d개, %d개, %d개.\n(2) 세 수를 3으로 나눈 나머지의 조합이 %s일 때 합이 조건을 만족시킨다.\n%s\n경우의 수는 %s = %d, 전체는 %s = %d이므로 확률은 %s." % (
                         rc[0], rc[1], rc[2], ", ".join("(%d, %d, %d)" % cs for cs in cases), ", ".join("(%d, %d, %d): %s = %d" % (cs + (wtxt(cs), ways(cs))) for cs in cases), " + ".join(str(ways(cs)) for cs in cases), cnt, C_(N, 3), tot, num(p)), lines=44)
    od = sum(1 for x in nums if x % 2); e2 = sum(1 for x in nums if x % 4 == 2); e4 = N // 4
    cnt = sum(1 for c in combinations(nums, 3) if (c[0] * c[1] * c[2]) % 4 == 0); bad = comb(od, 3) + comb(od, 2) * e2; assert cnt == tot - bad; p = F(cnt, tot)
    return essay(14, "최상", "여사건과 경우 나누기",
                 "1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 임의로 3장을 동시에 뽑을 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 1부터 %d까지의 자연수 중 홀수, 4의 배수가 아닌 짝수, 4의 배수의 개수를 차례로 구하시오.\n(2) 뽑은 카드에 적힌 세 수의 곱이 4의 배수일 확률을 구하시오." % (N, N, N),
                 "(1) %d, %d, %d  (2) %s" % (od, e2, e4, num(p)),
                 [("(1) 개수 %d, %d, %d" % (od, e2, e4), 3), ("곱이 4의 배수가 아닌 경우: 모두 홀수이거나, 홀수 2개와 4의 배수가 아닌 짝수 1개임을 밝힘", 4),
                  ("여사건의 경우의 수 %d + %d = %d" % (comb(od, 3), comb(od, 2) * e2, bad), 4), ("확률 %s" % num(p), 3)],
                 "(1) 홀수 %d개, 4의 배수가 아닌 짝수 %d개, 4의 배수 %d개.\n(2) 곱이 4의 배수가 아닌 경우는 세 수가 모두 홀수이거나(%s = %d), 홀수 2개와 4의 배수가 아닌 짝수 1개인 경우(%s × %d = %d)이다.\n여사건의 확률은 [[%d/%d]]이므로 구하는 확률은 1 - %s = %s." % (
                     od, e2, e4, C_(od, 3), comb(od, 3), C_(od, 2), e2, comb(od, 2) * e2, bad, tot, num(F(bad, tot)), num(p)), lines=44)


QS = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s1, s2, s3, s4]


def build(r, ver):
    return spread_answers(r, [f(r) for f in QS])


def selfcheck():
    import random
    for f in QS:
        for i in range(300): f(random.Random("chk|%s|%d" % (f.__name__, i)))
