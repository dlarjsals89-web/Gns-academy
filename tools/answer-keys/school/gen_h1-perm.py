#!/usr/bin/env python3
"""공수1-08 순열과 조합 — ③ 응용·심화 학교 시험형 20회 생성기 (출제팀 12).
공통수학1 범위만: 합·곱의 법칙, 순열 nPr, 조합 nCr (원순열·중복순열·같은 것이 있는 순열·함수의 개수는 내지 않음)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re
from itertools import permutations, combinations, product

META = dict(unit="h1-perm", tag="공수1-08", title="순열과 조합", grade="공통수학1")
BAT = {"0": 1, "1": 1, "2": 0, "3": 1, "4": 0, "5": 0, "6": 1, "7": 1, "8": 1, "9": 0}
SUBT = str.maketrans("0123456789n+−-r", "₀₁₂₃₄₅₆₇₈₉ₙ₊₋₋ᵣ")


def j(w, pair):
    w = str(w)
    t = w.rstrip(")]} ")
    return w + (pair[0] if BAT.get(t[-1], 0) else pair[1])


def P(n, r):
    return factorial(n) // factorial(n - r) if 0 <= r <= n else 0


def sb(x):
    return str(x).translate(SUBT)


def nP(n, r):
    return "%sP%s" % (sb(n), sb(r))


def nC(n, r):
    return "%sC%s" % (sb(n), sb(r))


def mcb(r, ans, wrong, fmt=None, lo=None, hi=None):
    """정답 번호가 ①~⑤에 고루 가도록 오답 4개를 정답보다 작은 것·큰 것 개수에 맞춰 고른다(실수형 오답 우선, 모자라면 근처 값)."""
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    ws = []
    for w in wrong:
        if w != ans and w not in ws and ok(w):
            ws.append(w)
    if F(ans).denominator > 1:
        step = F(1, F(ans).denominator)
    else:                                   # 큰 수면 1씩 붙은 보기(480, 481, 482…)가 되지 않게 보기 간격을 넓힌다
        step = 1
        for s in (2, 3, 4, 5, 6, 10, 12, 20, 24, 30, 40, 60, 100, 120):
            if abs(ans) >= 12 * s:
                step = s
    below = [w for w in ws if w < ans]
    above = [w for w in ws if w > ans]
    def fill(side, need, sign):
        k = 1
        while len(side) < need and k < 400:
            c = ans + sign * k * step
            if isinstance(ans, int) and F(c).denominator == 1:
                c = int(c)
            if ok(c) and c not in side and c != ans:
                side.append(c)
            k += 1
    pos = r.randrange(5)
    fill(below, pos, -1)
    fill(above, 4 - pos, 1)
    nb = min(pos, len(below))
    na = 4 - nb
    if na > len(above):
        na = len(above); nb = 4 - na
    return mc(r, ans, below[:nb] + above[:na], fmt=fmt, lo=lo, hi=hi)


# ------------------------------------------------------------------ 선택형
def q1(r):
    pairs = list(product(range(1, 7), repeat=2))
    kind = r.choice(["또는", "배수", "차"])
    if kind == "또는":
        s1, s2 = sorted(r.sample(range(3, 12), 2))
        cnt = sum(1 for a, b in pairs if a + b in (s1, s2))
        c1, c2 = sum(1 for a, b in pairs if a + b == s1), sum(1 for a, b in pairs if a + b == s2)
        assert cnt == c1 + c2
        txt = "나오는 눈의 수의 합이 %d 또는 %d인 경우의 수는?" % (s1, s2)
        wrong = [c1 * c2, c1, c2, cnt + 1, cnt - 1]
        why = "합이 %d인 경우 %d가지, %d인 경우 %d가지. 동시에 일어나지 않으므로 %d + %d = %d." % (s1, c1, s2, c2, c1, c2, cnt)
    elif kind == "배수":
        m = r.choice([3, 4, 5])
        cnt = sum(1 for a, b in pairs if (a + b) % m == 0)
        txt = "나오는 눈의 수의 합이 %d의 배수인 경우의 수는?" % m
        wrong = [cnt + 1, cnt - 1, cnt + 2, 12 // m, cnt * 2]
        parts = [(s, sum(1 for a, b in pairs if a + b == s)) for s in range(m, 13, m)]
        why = "합이 " + ", ".join("%d인 경우 %d가지" % p for p in parts) + ". 모두 더하면 %d." % cnt
    else:
        d1, d2 = sorted(r.sample(range(0, 6), 2))
        cnt = sum(1 for a, b in pairs if abs(a - b) in (d1, d2))
        c1, c2 = sum(1 for a, b in pairs if abs(a - b) == d1), sum(1 for a, b in pairs if abs(a - b) == d2)
        txt = "나오는 눈의 수의 차가 %d 또는 %d인 경우의 수는?" % (d1, d2)
        wrong = [c1 * c2, c1, c2, (c1 + c2) // 2 if d1 else cnt + 1, cnt - 1]
        why = "차가 %d인 경우 %d가지, %d인 경우 %d가지. 합의 법칙으로 %d." % (d1, c1, d2, c2, cnt)
    ch, a = mcb(r, cnt, wrong, lo=0)
    return dict(type="mc", prompt="서로 다른 두 개의 주사위를 동시에 던질 때, " + txt, choices=ch, answer=a, why=why, topic="합의 법칙", level="하")


def q2(r):
    while True:
        ps = r.sample([2, 3, 5, 7], 2)
        es = [r.randint(1, 4), r.randint(1, 3)]
        N = ps[0] ** es[0] * ps[1] ** es[1]
        if 30 <= N <= 1500:
            break
    divs = [d for d in range(1, N + 1) if N % d == 0]
    kind = r.choice(["전체", "짝수" if 2 in ps else "전체", "배수"])
    if kind == "전체":
        cnt = len(divs); txt = "%d의 양의 약수의 개수는?" % N
        assert cnt == (es[0] + 1) * (es[1] + 1)
        wrong = [es[0] * es[1], (es[0] + 1) * es[1], es[0] * (es[1] + 1), es[0] + es[1] + 2, cnt + 2]
        why = "%d = %d^%d × %d^%d이므로 (%d + 1)(%d + 1) = %d." % (N, ps[0], es[0], ps[1], es[1], es[0], es[1], cnt)
    elif kind == "짝수":
        cnt = sum(1 for d in divs if d % 2 == 0); txt = "%d의 양의 약수 중 짝수의 개수는?" % N
        e2 = es[ps.index(2)]; eo = es[1 - ps.index(2)]
        assert cnt == e2 * (eo + 1)
        wrong = [len(divs), len(divs) - cnt, (e2 + 1) * eo, cnt + 1, cnt - 1]
        why = "짝수인 약수는 2를 적어도 하나 가지므로 %d × %d = %d." % (e2, eo + 1, cnt)
    else:
        k = ps[0] * ps[1]
        cnt = sum(1 for d in divs if d % k == 0); txt = "%d의 양의 약수 중 %d의 배수의 개수는?" % (N, k)
        assert cnt == es[0] * es[1]
        wrong = [len(divs), (es[0] + 1) * es[1], es[0] * (es[1] + 1), cnt + 1, cnt - 1]
        why = "%d × (%d^%d × %d^%d의 약수) 꼴이므로 %d × %d = %d." % (k, ps[0], es[0] - 1, ps[1], es[1] - 1, es[0], es[1], cnt)
    ch, a = mcb(r, cnt, wrong, lo=0)
    return dict(type="mc", prompt=txt, choices=ch, answer=a, why=why, topic="곱의 법칙(약수의 개수)", level="하")


def q3_old(r):          # (ₙC₂ = 66 꼴 방정식 — 모의고사형 <보기> 문항으로 바꿈)
    kind = r.choice(["P2", "C2", "P3C2", "C3"])
    n = r.randint(5, 12)
    if kind == "P2":
        A = P(n, 2); lhs, rhs = nP("n", 2), str(A); f = lambda m: P(m, 2) == A
        why = "n(n − 1) = %d = %d × %d이므로 n = %d." % (A, n, n - 1, n)
    elif kind == "C2":
        A = comb(n, 2); lhs, rhs = nC("n", 2), str(A); f = lambda m: comb(m, 2) == A
        why = "[[n(n − 1)/2]] = %d, n(n − 1) = %d이므로 n = %d." % (A, 2 * A, n)
    elif kind == "P3C2":
        k = 2 * (n - 2); lhs, rhs = nP("n", 3), "%d × %s" % (k, nC("n", 2))
        f = lambda m: m >= 3 and P(m, 3) == k * comb(m, 2)
        why = "n(n − 1)(n − 2) = %d × [[n(n − 1)/2]]에서 n − 2 = %d, n = %d." % (k, k // 2, n)
    else:
        A = comb(n, 3); lhs, rhs = nC("n", 3), str(A); f = lambda m: comb(m, 3) == A
        why = "[[n(n − 1)(n − 2)/6]] = %d이므로 n = %d." % (A, n)
    rj = j(rhs, "을를") if rhs[-1].isdigit() else rhs + "를"
    sols = [m for m in range(1, 60) if f(m)]
    assert sols == [n]
    ch, a = mcb(r, n, [n - 1, n + 1, n - 2, n + 2], lo=0)
    return dict(type="mc", prompt="등식 %s = %s 만족시키는 자연수 n의 값은?" % (lhs, rj), choices=ch, answer=a, why=why, topic="순열과 조합의 수", level="하")


def q4(r):
    a, b, c = r.randint(2, 4), r.randint(2, 4), r.randint(1, 3)
    roads = [("A", "B", i) for i in range(a)] + [("B", "C", i) for i in range(b)] + [("A", "C", i) for i in range(c)]
    paths = [frozenset([x, y]) for x in roads[:a] for y in roads[a:a + b]] + [frozenset([z]) for z in roads[a + b:]]
    assert len(paths) == a * b + c
    kind = r.choice(["편도", "왕복"])
    if kind == "왕복" and c == 1:
        c += 1
        roads = [("A", "B", i) for i in range(a)] + [("B", "C", i) for i in range(b)] + [("A", "C", i) for i in range(c)]
        paths = [frozenset([x, y]) for x in roads[:a] for y in roads[a:a + b]] + [frozenset([z]) for z in roads[a + b:]]
    if kind == "편도":
        ans = a * b + c
        txt = "A지점에서 C지점으로 가는 방법의 수는? (단, 같은 지점을 두 번 지나지 않는다.)"
        wrong = [a * b * c, a + b + c, a * b, (a + c) * b, ans + 1]
        why = "B를 거쳐 가는 방법 %d × %d = %d, 바로 가는 방법 %d. 합하면 %d." % (a, b, a * b, c, ans)
    else:
        ans = sum(1 for p in paths for q in paths if not (p & q))
        assert ans == a * b * ((a - 1) * (b - 1) + c) + c * (a * b + c - 1)
        txt = "A지점에서 C지점으로 갔다가 다시 A지점으로 돌아오는 방법의 수는? (단, 가는 동안과 돌아오는 동안 각각 같은 지점을 두 번 지나지 않고, 갈 때 지난 길은 돌아올 때 다시 지나지 않는다. B지점은 갈 때와 돌아올 때 모두 거쳐도 된다.)"
        tot = a * b + c
        wrong = [tot * tot, tot * (tot - 1), a * b * (a - 1) * (b - 1) + c * (c - 1), ans + a * b, ans - c]
        why = "갈 때 B를 거치면(%d가지) 돌아올 때 %d × %d + %d = %d가지, 갈 때 바로 가면(%d가지) 돌아올 때 %d + %d = %d가지. %d × %d + %d × %d = %d." % (
            a * b, a - 1, b - 1, c, (a - 1) * (b - 1) + c, c, a * b, c - 1, a * b + c - 1, a * b, (a - 1) * (b - 1) + c, c, a * b + c - 1, ans)
    ch, k = mcb(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="A, B, C 세 지점 사이에 A와 B를 잇는 길이 %d개, B와 C를 잇는 길이 %d개, A와 C를 바로 잇는 길이 %d개 있다. %s" % (a, b, c, txt),
                choices=ch, answer=k, why=why, topic="합의 법칙과 곱의 법칙", level="하" if kind == "편도" else "중")


def q5(r):
    m, w = r.choice([(m, w) for m in (2, 3, 4) for w in (2, 3) if m + w <= 7])
    people = ["B%d" % i for i in range(m)] + ["G%d" % i for i in range(w)]
    kind = r.choice(["여끼리", "각각"])
    def gblock(p):
        idx = [i for i, x in enumerate(p) if x[0] == "G"]
        return max(idx) - min(idx) == w - 1
    if kind == "여끼리":
        cnt = sum(1 for p in permutations(people) if gblock(p))
        assert cnt == factorial(m + 1) * factorial(w)
        txt = "여학생끼리 서로 이웃하도록 서는 방법의 수는?"
        why = "여학생 %d명을 한 묶음으로 보면 %d!, 묶음 안에서 %d!. %d × %d = %d." % (w, m + 1, w, factorial(m + 1), factorial(w), cnt)
        wrong = [factorial(m + 1), factorial(m) * factorial(w), factorial(m + 1) * factorial(w) * 2, factorial(m + w) - cnt, cnt // 2]
    else:
        bidx = lambda p: [i for i, x in enumerate(p) if x[0] == "B"]
        cnt = sum(1 for p in permutations(people) if gblock(p) and max(bidx(p)) - min(bidx(p)) == m - 1)
        assert cnt == 2 * factorial(m) * factorial(w)
        txt = "남학생은 남학생끼리, 여학생은 여학생끼리 서로 이웃하도록 서는 방법의 수는?"
        why = "두 묶음의 순서 2!, 묶음 안에서 %d!, %d!. 2 × %d × %d = %d." % (m, w, factorial(m), factorial(w), cnt)
        wrong = [factorial(m) * factorial(w), 4 * factorial(m) * factorial(w), factorial(m + 1) * factorial(w), cnt + 2, cnt - 2]
    ch, a = mcb(r, cnt, wrong, lo=0)
    return dict(type="mc", prompt="남학생 %d명과 여학생 %d명이 일렬로 설 때, %s" % (m, w, txt), choices=ch, answer=a, why=why, topic="이웃하는 순열", level="중")


def q6(r):
    kind = r.choice(["안 이웃", "교대"])
    if kind == "안 이웃":
        m, w = r.choice([(3, 2), (3, 3), (4, 2), (4, 3), (2, 2), (5, 2)])
    else:
        m, w = r.choice([(2, 2), (3, 3), (3, 2), (4, 3)])
    people = ["B%d" % i for i in range(m)] + ["G%d" % i for i in range(w)]
    if kind == "안 이웃":
        cnt = sum(1 for p in permutations(people) if all(not (p[i][0] == "G" and p[i + 1][0] == "G") for i in range(len(p) - 1)))
        assert cnt == factorial(m) * P(m + 1, w)
        txt = "여학생끼리 서로 이웃하지 않도록 서는 방법의 수는?"
        why = "남학생 %d명을 먼저 세우고(%d!), 양 끝과 사이 %d곳 중 %d곳에 여학생을 세운다(%s). %d × %d = %d." % (m, m, m + 1, w, nP(m + 1, w), factorial(m), P(m + 1, w), cnt)
        wrong = [factorial(m) * comb(m + 1, w), factorial(m + w) - factorial(m + 1) * factorial(w), factorial(m) * P(m - 1, w) if m - 1 >= w else cnt + 6, cnt * 2, cnt // 2]
    else:
        cnt = sum(1 for p in permutations(people) if all(p[i][0] != p[i + 1][0] for i in range(len(p) - 1)))
        assert cnt == (2 if m == w else 1) * factorial(m) * factorial(w)
        txt = "남학생과 여학생이 교대로 서는 방법의 수는?"
        why = ("남학생이 맨 앞인 경우와 여학생이 맨 앞인 경우 각각 %d! × %d!이므로 2 × %d × %d = %d." % (m, w, factorial(m), factorial(w), cnt) if m == w else
               "남학생이 양 끝에 서야 하므로 %d! × %d! = %d." % (m, w, cnt))
        wrong = [factorial(m) * factorial(w) * (1 if m == w else 2), factorial(m + w) // 2, cnt * 2 if m == w else cnt * 3, cnt + 4, cnt // 2]
    ch, a = mcb(r, cnt, wrong, lo=0)
    return dict(type="mc", prompt="남학생 %d명과 여학생 %d명이 일렬로 설 때, %s" % (m, w, txt), choices=ch, answer=a, why=why, topic="이웃하지 않는 순열", level="중")


def q7(r):
    m, w, k = r.choice([(m, w, k) for m in (4, 5, 6) for w in (3, 4, 5) for k in (3, 4)])
    n = m + w
    people = ["B%d" % i for i in range(m)] + ["G%d" % i for i in range(w)]
    kind = r.choice(["적어도", "포함제외"])
    if kind == "적어도":
        cnt = sum(1 for c in combinations(people, k) if any(x[0] == "G" for x in c))
        assert cnt == comb(n, k) - comb(m, k)
        txt = "남학생 %d명과 여학생 %d명 중에서 %d명의 대표를 뽑을 때, 여학생이 적어도 한 명 포함되도록 뽑는 방법의 수는?" % (m, w, k)
        why = "전체 %s = %d에서 남학생만 뽑는 %s = %d를 빼면 %d." % (nC(n, k), comb(n, k), nC(m, k), comb(m, k), cnt)
        wrong = [comb(n, k), w * comb(n - 1, k - 1), comb(n, k) - comb(w, k), comb(w, 1) * comb(m, k - 1), cnt + 1]
    else:
        people = ["S%d" % i for i in range(n)]
        cnt = sum(1 for c in combinations(people, k) if "S0" in c and "S1" not in c)
        assert cnt == comb(n - 2, k - 1)
        txt = "A, B를 포함한 %d명의 학생 중에서 %d명을 뽑을 때, A는 뽑고 B는 뽑지 않는 방법의 수는?" % (n, k)
        why = "A를 먼저 뽑고, A와 B를 뺀 %d명 중 %d명: %s = %d." % (n - 2, k - 1, nC(n - 2, k - 1), cnt)
        wrong = [comb(n - 1, k - 1), comb(n - 2, k - 2), comb(n - 2, k), comb(n - 1, k), comb(n, k) - comb(n - 2, k - 2)]
    ch, a = mcb(r, cnt, wrong, lo=0)
    return dict(type="mc", prompt=txt, choices=ch, answer=a, why=why, topic="조합(적어도·특정 원소)", level="중")


def q8(r):
    kind = r.choice(["원삼각형", "원사각형", "대각선", "평행사변형", "두평행선"])
    if kind in ("원삼각형", "원사각형", "대각선"):
        n = r.randint(6, 12)
        pts = range(n)
        if kind == "대각선":
            cnt = sum(1 for a, b in combinations(pts, 2) if (b - a) % n not in (1, n - 1))
            assert cnt == n * (n - 3) // 2
            txt = "%s각형의 대각선의 개수는?" % {6: "육", 7: "칠", 8: "팔", 9: "구", 10: "십", 11: "십일", 12: "십이"}[n]
            wrong = [comb(n, 2), n * (n - 3), n * (n - 2) // 2, cnt + n, cnt - 1]
            why = "꼭짓점 2개를 잇는 선분 %s = %d에서 변 %d개를 빼면 %d." % (nC(n, 2), comb(n, 2), n, cnt)
        else:
            kk = 3 if kind == "원삼각형" else 4
            cnt = sum(1 for _ in combinations(pts, kk))
            assert cnt == comb(n, kk)
            txt = "원 위에 서로 다른 %d개의 점이 있다. 이 중 %d개의 점을 꼭짓점으로 하는 %s의 개수는?" % (n, kk, "삼각형" if kk == 3 else "사각형")
            wrong = [P(n, kk), comb(n, kk - 1), comb(n - 1, kk), comb(n, kk) + n, comb(n, kk) - n]
            why = "어느 세 점도 한 직선 위에 있지 않으므로 %s = %d." % (nC(n, kk), cnt)
    elif kind == "평행사변형":
        m, n = r.randint(3, 6), r.randint(3, 6)
        L1, L2 = ["a%d" % i for i in range(m)], ["b%d" % i for i in range(n)]
        cnt = sum(1 for _ in combinations(L1, 2) for _ in combinations(L2, 2))
        assert cnt == comb(m, 2) * comb(n, 2)
        txt = "평행한 직선 %d개와 이 직선들과 만나는 다른 평행한 직선 %d개가 있다. 이 직선들로 만들어지는 평행사변형의 개수는?" % (m, n)
        wrong = [comb(m, 2) + comb(n, 2), m * n, comb(m + n, 4), comb(m, 2) * n, cnt + 1]
        why = "각 방향에서 2개씩 고른다: %s × %s = %d." % (nC(m, 2), nC(n, 2), cnt)
    else:
        a, b = r.randint(3, 6), r.randint(3, 6)
        pts = [("p", i) for i in range(a)] + [("q", i) for i in range(b)]
        cnt = sum(1 for t in combinations(pts, 3) if len({x[0] for x in t}) == 2)
        assert cnt == comb(a + b, 3) - comb(a, 3) - comb(b, 3)
        txt = "평행한 두 직선 l, m 위에 각각 %d개, %d개의 점이 있다. 이 %d개의 점 중 3개를 꼭짓점으로 하는 삼각형의 개수는?" % (a, b, a + b)
        wrong = [comb(a + b, 3), comb(a, 2) * b, a * comb(b, 2), comb(a + b, 3) - comb(a, 3), cnt + 1]
        why = "%s − %s − %s = %d (한 직선 위의 세 점은 삼각형을 만들지 않음)." % (nC(a + b, 3), nC(a, 3), nC(b, 3), cnt)
    ch, k = mcb(r, cnt, wrong, lo=0)
    return dict(type="mc", prompt=txt, choices=ch, answer=k, why=why, topic="조합과 도형", level="중")


def q9(r):
    top = r.randint(4, 6)
    digs = list(range(0, top + 1))
    kind = r.choice(["짝수", "홀수", "5의 배수" if top >= 5 else "짝수", "3의 배수", "이상"])
    nums = [100 * a + 10 * b + c for a, b, c in permutations(digs, 3) if a != 0]
    if kind == "짝수":
        good = [x for x in nums if x % 2 == 0]; t = "짝수"
    elif kind == "홀수":
        good = [x for x in nums if x % 2 == 1]; t = "홀수"
    elif kind == "5의 배수":
        good = [x for x in nums if x % 5 == 0]; t = "5의 배수"
    elif kind == "3의 배수":
        good = [x for x in nums if x % 3 == 0]; t = "3의 배수"
    else:
        th = r.choice([210, 230, 300, 320, 340, 400])
        good = [x for x in nums if x >= th]; t = "%d 이상인 수" % th
    cnt = len(good)
    naive = len([x for x in [100 * a + 10 * b + c for a, b, c in permutations(digs, 3)] if (x % 2 == 0 if kind == "짝수" else True)]) if kind == "짝수" else len(nums)
    wrong = [naive, cnt + top, cnt - top, P(top + 1, 3) // 2, cnt + 2]
    if kind == "3의 배수":
        sets = [c for c in combinations(digs, 3) if sum(c) % 3 == 0]
        z, nz = [c for c in sets if 0 in c], [c for c in sets if 0 not in c]
        assert cnt == 4 * len(z) + 6 * len(nz)
        how = "각 자리 숫자의 합이 3의 배수가 되는 세 숫자의 묶음을 찾는다. 0이 들어 있는 묶음 %s은 묶음마다 2 × 2 × 1 = 4개(백의 자리에 0이 올 수 없음), 0이 없는 묶음 %s은 묶음마다 3! = 6개. 4 × %d + 6 × %d = %d개." % (
            ", ".join("{%s}" % ", ".join(map(str, c)) for c in z), ", ".join("{%s}" % ", ".join(map(str, c)) for c in nz), len(z), len(nz), cnt)
    elif kind == "이상":
        hs = sorted({x // 100 for x in good})
        parts = ["백의 자리가 %d인 수 %d개" % (h_, sum(1 for x in good if x // 100 == h_)) for h_ in hs]
        h0 = th // 100
        how = "백의 자리가 %d보다 크면 십·일의 자리는 남은 %d장 중 2장을 차례로 놓아 %d개씩이고, 백의 자리가 %d이면 십의 자리부터 %d 이상이 되는 것만 센다. %s. 모두 %d개." % (
            h0, top, top * (top - 1), h0, th, ", ".join(parts), cnt)
    else:
        ends = sorted({x % 10 for x in good})
        parts = ["일의 자리가 %d인 수 %d개" % (e_, sum(1 for x in good if x % 10 == e_)) for e_ in ends]
        how = "일의 자리 숫자로 경우를 나눈다. 일의 자리가 0이면 백·십의 자리는 %d × %d = %d개, 0이 아니면 백의 자리에 0이 올 수 없으므로 %d × %d = %d개. %s. 모두 %d개." % (
            top, top - 1, top * (top - 1), top - 1, top - 1, (top - 1) ** 2, ", ".join(parts), cnt)
    ch, a = mcb(r, cnt, wrong, lo=0)
    return dict(type="mc", prompt="%d부터 %d까지의 정수가 하나씩 적힌 %d장의 카드 중에서 서로 다른 3장을 뽑아 세 자리의 자연수를 만들 때, %s의 개수는?" % (0, top, top + 1, t),
                choices=ch, answer=a, why=how, topic="자연수 만들기", level="상")


def q10(r):
    m, w, k = r.choice([(m, w, k) for m in (3, 4, 5) for w in (2, 3, 4) for k in (3, 4) if m + w <= 8 and k <= min(m, w)])
    n = m + w
    people = ["B%d" % i for i in range(m)] + ["G%d" % i for i in range(w)]
    cnt = sum(1 for p in permutations(people, k) if {x[0] for x in p} == {"B", "G"})
    sel = comb(n, k) - comb(m, k) - comb(w, k)
    assert cnt == sel * factorial(k)
    wrong = [sel, comb(n, k) * factorial(k), (comb(n, k) - comb(m, k)) * factorial(k), m * w * P(n - 2, k - 2), cnt + factorial(k)]
    ch, a = mcb(r, cnt, wrong, lo=0)
    return dict(type="mc", prompt="남학생 %d명과 여학생 %d명 중에서 %d명을 뽑아 일렬로 세우려고 한다. 남학생과 여학생이 각각 적어도 한 명씩 포함되도록 하는 방법의 수는?" % (m, w, k),
                choices=ch, answer=a, why="뽑는 방법 %s − %s − %s = %d, 일렬로 세우는 방법 %d!. %d × %d = %d." % (nC(n, k), nC(m, k), nC(w, k), sel, k, sel, factorial(k), cnt),
                topic="조합과 순열의 활용", level="상", src="모의고사 변형")


def q11(r):
    kind = r.choice(["몇째", "수"])
    if kind == "몇째":
        word = "".join(sorted(r.sample("abcdefgh", 5)))
        perms = sorted("".join(p) for p in permutations(word))
        tgt = "".join(r.sample(word, 5))
        while perms.index(tgt) < 20:
            tgt = "".join(r.sample(word, 5))
        ans = perms.index(tgt) + 1
        wrong = [ans - 1, ans + 1, ans - 24, ans + 24, ans - 6, ans + 6]
        rest, parts, tot_ = list(word), [], 0
        for i_, ch_ in enumerate(tgt[:4]):
            sm_ = sum(1 for x in rest if x < ch_)
            if sm_:
                parts.append("%s%s 자리에 %s보다 앞선 글자가 오는 것 %d × %d! = %d개" % ("앞의 %d글자가 %s이고 " % (i_, tgt[:i_]) if i_ else "", ["첫째", "둘째", "셋째", "넷째"][i_], ch_, sm_, 4 - i_, sm_ * factorial(4 - i_)))
                tot_ += sm_ * factorial(4 - i_)
            rest.remove(ch_)
        assert tot_ + 1 == ans
        how = "%s보다 앞에 오는 것을 센다. %s. 모두 %d개가 앞에 있으므로 %d번째." % (tgt, ", ".join(parts), tot_, ans)
        ch, a = mcb(r, ans, wrong, lo=0)
        return dict(type="mc", prompt="%s의 5개의 문자를 모두 한 번씩 사용하여 일렬로 나열할 때, 사전식으로 배열하면 %s는 몇 번째에 오는가?" % (", ".join(word), tgt),
                    choices=ch, answer=a, why=how, topic="사전식 배열", level="상")
    digs = sorted(r.sample(range(1, 10), 5))
    nums = sorted(int("".join(map(str, p))) for p in permutations(digs))
    k = r.randint(30, 100)
    ans = nums[k - 1]
    wrong = nums[max(0, k - 7):k - 1] + nums[k:k + 6]
    wrong = [nums[k - 2], nums[k], nums[k - 7] if k >= 7 else nums[k + 6], nums[k + 5]] + wrong
    rest, kk, parts, pre = list(digs), k, [], ""
    for i_ in range(4):
        f_ = factorial(4 - i_)
        idx = (kk - 1) // f_
        parts.append("%s%s 자리가 %s인 수는 각각 %d개씩이므로 %d번째는 %s 자리가 %d" % ("앞이 %s일 때 " % pre if pre else "", ["만의", "천의", "백의", "십의"][i_], ", ".join(map(str, rest[:idx + 1])), f_, kk, ["만의", "천의", "백의", "십의"][i_], rest[idx]))
        kk -= idx * f_
        pre += str(rest.pop(idx))
        if i_ < 3:
            parts[-1] += " (그 안에서 %d번째)" % kk
    assert int(pre + str(rest[0])) == ans
    how = ". ".join(parts) + ". 따라서 %d번째 수는 %d." % (k, ans)
    ch, a = mcb(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%s의 5개의 숫자를 모두 한 번씩 사용하여 만든 다섯 자리의 자연수를 작은 수부터 차례로 나열할 때, %d번째 수는?" % (", ".join(map(str, digs)), k),
                choices=ch, answer=a, why=how, topic="사전식 배열", level="상")


def q12(r):
    n = r.randint(7, 12)
    kind = r.choice(["연속안함", "적어도연속"])
    nc = sum(1 for c in combinations(range(1, n + 1), 3) if c[1] - c[0] > 1 and c[2] - c[1] > 1)
    assert nc == comb(n - 2, 3)
    if kind == "연속안함":
        ans = nc
        txt = "어느 두 수도 연속하지 않도록 택하는 방법의 수는?"
        wrong = [comb(n - 1, 3), comb(n - 3, 3), comb(n, 3) - (n - 2), comb(n - 2, 2), ans + 1]
        why = "택하지 않는 %d개의 수를 한 줄로 놓고, 그 사이와 양 끝 %d곳 중 서로 다른 3곳에 택하는 수를 하나씩 넣으면 어느 두 수도 연속하지 않는다. %s = %d." % (n - 3, n - 2, nC(n - 2, 3), ans)
    else:
        ans = comb(n, 3) - nc
        txt = "연속한 두 수가 적어도 한 쌍 포함되도록 택하는 방법의 수는?"
        wrong = [n - 1, (n - 1) * (n - 2), comb(n, 3) - comb(n - 1, 3), (n - 2) + (n - 1) * (n - 3), ans + 1]
        why = "전체 %s = %d에서 어느 두 수도 연속하지 않는 경우를 뺀다. 택하지 않는 %d개의 수 사이와 양 끝 %d곳 중 3곳에 택하는 수를 넣으면 되므로 %s = %d. %d − %d = %d." % (nC(n, 3), comb(n, 3), n - 3, n - 2, nC(n - 2, 3), nc, comb(n, 3), nc, ans)
    ch, a = mcb(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="1부터 %d까지의 자연수 중에서 서로 다른 세 수를 택할 때, %s" % (n, txt), choices=ch, answer=a, why=why,
                topic="조합의 활용(연속하지 않는 수)", level="상", src="모의고사 변형")



# ------------------------------------------------------------------ 모의고사형(검수 G팀 보강): <보기> ㄱㄴㄷ
SETS7 = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
PAT7 = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)]


def bogi3(r, sts):
    truth = [bool(t) for _, t in sts]
    assert len(sts) == 3 and any(truth)
    key = ", ".join("ㄱㄴㄷ"[i] for i in range(3) if truth[i])
    others = [s for s in SETS7 if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS7.index)
    return {"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], t) for i, (t, _) in enumerate(sts)]}, opts, str(opts.index(key) + 1), key


def q3(r):
    """<보기> ㄱㄴㄷ — 순열·조합의 수의 계산과 성질 (참·거짓은 모두 값을 직접 계산해 판정)"""
    truth = r.choice(PAT7)
    # ㄱ: ₙPᵣ 과 ₙCᵣ 의 관계
    n1, r1 = r.randint(5, 9), r.choice([2, 3])
    k1 = factorial(r1) if truth[0] else r.choice([r1, factorial(r1) * 2, r1 + 1] if r1 == 3 else [r1 + 1, 2 * r1, r1 + 2])
    s1 = "%s = %d × %s" % (nP(n1, r1), k1, nC(n1, r1))
    t1 = (P(n1, r1) == k1 * comb(n1, r1))
    # ㄴ: ₙCᵣ = ₙCₙ₋ᵣ
    n2 = r.randint(6, 11); r2 = r.randint(2, n2 // 2 - 1) if n2 // 2 - 1 >= 2 else 2
    other = n2 - r2 if truth[1] else r.choice([x for x in (r2 + 1, n2 - r2 - 1, n2 - r2 + 1) if 0 < x < n2 and comb(n2, x) != comb(n2, r2)])
    s2 = "%s = %s" % (nC(n2, r2), nC(n2, other))
    t2 = (comb(n2, r2) == comb(n2, other))
    # ㄷ: ₙCᵣ₋₁ + ₙCᵣ = ₙ₊₁Cᵣ
    n3 = r.randint(5, 9); r3 = r.randint(2, n3 - 2)
    if truth[2]:
        rhs = (n3 + 1, r3)
    else:
        rhs = r.choice([c for c in ((n3 + 1, r3 - 1), (n3 + 1, r3 + 1), (n3 + 2, r3), (n3, r3 + 1)) if comb(*c) != comb(n3, r3 - 1) + comb(n3, r3)])
    s3 = "%s + %s = %s" % (nC(n3, r3 - 1), nC(n3, r3), nC(*rhs))
    t3 = (comb(n3, r3 - 1) + comb(n3, r3) == comb(*rhs))
    assert (t1, t2, t3) == tuple(bool(x) for x in truth)
    box, opts, an, key = bogi3(r, [(s1, t1), (s2, t2), (s3, t3)])
    return dict(type="mc", prompt="옳은 것만을 <보기>에서 있는 대로 고른 것은?", box=box, choices=opts, answer=an,
                why="ㄱ. %s = %d, %s = %d이므로 %s = %d × %s. ㄴ. %s = %d, %s = %d. ㄷ. %s + %s = %d + %d = %d, %s = %d. 옳은 것: %s." % (
                    nP(n1, r1), P(n1, r1), nC(n1, r1), comb(n1, r1), nP(n1, r1), factorial(r1), nC(n1, r1),
                    nC(n2, r2), comb(n2, r2), nC(n2, other), comb(n2, other),
                    nC(n3, r3 - 1), nC(n3, r3), comb(n3, r3 - 1), comb(n3, r3), comb(n3, r3 - 1) + comb(n3, r3), nC(*rhs), comb(*rhs), key),
                topic="순열과 조합의 수의 성질 · 모의고사형 <보기>", level="중")


_SEQ = {}


def cycle(name, variants):
    """회차마다 서로 다른 변형이 나오도록 차례로 돌린다(생성기는 21~40회를 차례로 만든다). 변형 순서는 고정된 난수로 섞는다."""
    lst = list(variants)
    random.Random("h1-perm-" + name).shuffle(lst)
    i = _SEQ.get(name, 0)
    _SEQ[name] = i + 1
    return lst[i % len(lst)]


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    n, k = r.choice([(n, k) for n in (5, 6, 7, 8) for k in (3, 4, 5) if k < n])
    kind = r.choice(["이웃", "안이웃", "맨앞"])
    people = ["A", "B"] + ["S%d" % i for i in range(n - 2)]
    both = lambda p: "A" in p and "B" in p
    if kind == "이웃":
        cnt = sum(1 for p in permutations(people, k) if both(p) and abs(p.index("A") - p.index("B")) == 1)
        assert cnt == comb(n - 2, k - 2) * factorial(k - 1) * 2
        cond = "A, B가 모두 뽑히고 A와 B가 서로 이웃하도록"
        why = "나머지 %d명 중 %d명: %s = %d. A, B를 한 묶음으로 %d!, 묶음 안 2!. %d × %d × 2 = %d." % (n - 2, k - 2, nC(n - 2, k - 2), comb(n - 2, k - 2), k - 1, comb(n - 2, k - 2), factorial(k - 1), cnt)
    elif kind == "안이웃":
        cnt = sum(1 for p in permutations(people, k) if both(p) and abs(p.index("A") - p.index("B")) > 1)
        assert cnt == comb(n - 2, k - 2) * (factorial(k) - 2 * factorial(k - 1))
        cond = "A, B가 모두 뽑히고 A와 B가 서로 이웃하지 않도록"
        why = "나머지 %d명 중 %d명: %s = %d. %d명을 세우는 %d!에서 A, B가 이웃하는 %d! × 2를 빼면 %d. %d × %d = %d." % (
            n - 2, k - 2, nC(n - 2, k - 2), comb(n - 2, k - 2), k, k, k - 1, factorial(k) - 2 * factorial(k - 1), comb(n - 2, k - 2), factorial(k) - 2 * factorial(k - 1), cnt)
    else:
        cnt = sum(1 for p in permutations(people, k) if p[0] == "A" and "B" not in p)
        assert cnt == P(n - 2, k - 1)
        cond = "A가 맨 앞에 서고 B는 뽑히지 않도록"
        why = "A를 맨 앞에 세우고, A, B를 뺀 %d명 중 %d명을 뒤에 세운다: %s = %d." % (n - 2, k - 1, nP(n - 2, k - 1), cnt)
    return dict(type="short", prompt="A, B를 포함한 %d명의 학생 중에서 %d명을 뽑아 일렬로 세울 때, %s 세우는 방법의 수를 구하시오." % (n, k, cond),
                answer=str(cnt), accept=[str(cnt)], why=why, topic="조건이 있는 순열", level="중")


def s14(r):
    r.randint(3, 5); r.choice(["양끝", "이웃", "양끝안", "이웃안"])          # (난수 소비량 유지)
    kind, c = cycle("s14", [(k_, c_) for k_ in ("양끝", "이웃", "양끝안", "이웃안", "사이2") for c_ in (3, 4, 5, 6)])
    people = ["부", "모", "X", "Y"] + ["k%d" % i for i in range(c - 2)]
    adj = lambda p, a, b: abs(p.index(a) - p.index(b)) == 1
    if kind == "양끝":
        cnt = sum(1 for p in permutations(people) if {p[0], p[-1]} == {"부", "모"} and adj(p, "X", "Y"))
        assert cnt == 2 * 2 * factorial(c - 1)
        cond = "부모가 양 끝에 서고, 자녀 중 X와 Y가 서로 이웃하도록"
        steps = [("부모를 양 끝에 세우는 방법 2가지", 3), ("가운데 자녀 %d명 중 X, Y를 한 묶음으로 보고 %d! × 2! = %d가지" % (c, c - 1, 2 * factorial(c - 1)), 3),
                 ("곱의 법칙으로 %d" % cnt, 2)]
        model = "부모를 양 끝에 세우는 방법 2가지. 가운데 %d자리에 자녀 %d명을 세우되 X, Y를 한 묶음으로 보면 %d!, 묶음 안 2!이므로 %d가지. 2 × %d = %d." % (c, c, c - 1, 2 * factorial(c - 1), 2 * factorial(c - 1), cnt)
    elif kind == "양끝안":
        mid = factorial(c) - 2 * factorial(c - 1)
        cnt = sum(1 for p in permutations(people) if {p[0], p[-1]} == {"부", "모"} and not adj(p, "X", "Y"))
        assert cnt == 2 * mid
        cond = "부모가 양 끝에 서고, 자녀 중 X와 Y가 서로 이웃하지 않도록"
        steps = [("부모를 양 끝에 세우는 방법 2가지", 3), ("가운데 자녀 %d명: %d! − %d! × 2! = %d가지 (이웃하는 경우를 뺌)" % (c, c, c - 1, mid), 3), ("답 %d" % cnt, 2)]
        model = "부모를 양 끝에 세우는 방법 2가지. 가운데 자녀 %d명을 세우는 %d! = %d가지 중 X, Y가 이웃하는 %d! × 2 = %d가지를 빼면 %d가지. 2 × %d = %d." % (
            c, c, factorial(c), c - 1, 2 * factorial(c - 1), mid, mid, cnt)
    elif kind == "사이2":
        cnt = sum(1 for p in permutations(people) if abs(p.index("부") - p.index("모")) == 3)
        assert cnt == 2 * P(c, 2) * factorial(c - 1)
        cond = "부모 사이에 자녀가 정확히 2명 서도록"
        steps = [("부모 사이에 설 자녀 2명을 뽑아 세우는 방법 %s = %d가지" % (nP(c, 2), P(c, 2)), 3), ("부모의 자리를 바꾸는 방법 2가지, (부·자녀 2명·모) 묶음과 나머지 자녀 %d명을 나열하는 방법 %d! = %d가지" % (c - 2, c - 1, factorial(c - 1)), 3),
                 ("곱의 법칙으로 %d × 2 × %d = %d" % (P(c, 2), factorial(c - 1), cnt), 2)]
        model = "부모 사이에 설 자녀 2명을 뽑아 차례로 세우는 방법 %s = %d가지, 부모가 자리를 바꾸는 방법 2가지. 이 4명을 한 묶음으로 보고 나머지 자녀 %d명과 함께 나열하면 %d! = %d가지. %d × 2 × %d = %d." % (
            nP(c, 2), P(c, 2), c - 2, c - 1, factorial(c - 1), P(c, 2), factorial(c - 1), cnt)
    elif kind == "이웃":
        cnt = sum(1 for p in permutations(people) if adj(p, "부", "모") and adj(p, "X", "Y"))
        assert cnt == 2 * 2 * factorial(c)
        cond = "부모가 서로 이웃하고, 자녀 중 X와 Y도 서로 이웃하도록"
        steps = [("부모를 한 묶음, X와 Y를 한 묶음으로 보고 묶음 2개와 나머지 %d명, 모두 %d개를 나열: %d! = %d" % (c - 2, c, c, factorial(c)), 3),
                 ("묶음 안에서 각각 2!이므로 2 × 2 = 4를 곱함", 3), ("답 %d" % cnt, 2)]
        model = "부모, X·Y를 각각 한 묶음으로 보면 나열할 것은 %d개이므로 %d! = %d. 묶음 안에서 각각 2!. %d × 2 × 2 = %d." % (c, c, factorial(c), factorial(c), cnt)
    else:
        a1 = 2 * factorial(c + 1)
        a2 = 4 * factorial(c)
        cnt = sum(1 for p in permutations(people) if adj(p, "부", "모") and not adj(p, "X", "Y"))
        assert cnt == a1 - a2
        cond = "부모는 서로 이웃하고, 자녀 중 X와 Y는 서로 이웃하지 않도록"
        steps = [("부모가 이웃하는 경우 %d! × 2 = %d" % (c + 1, a1), 3), ("그중 X, Y도 이웃하는 경우 %d! × 2 × 2 = %d" % (c, a2), 3), ("%d − %d = %d" % (a1, a2, cnt), 2)]
        model = "부모를 한 묶음으로 보면 %d개를 나열하므로 %d! × 2 = %d. 이 중 X, Y도 이웃하는 경우는 %d! × 2 × 2 = %d. 따라서 %d − %d = %d." % (c + 1, c + 1, a1, c, a2, a1, a2, cnt)
    prompt = ("부모와 X, Y를 포함한 자녀 %d명, 모두 %d명이 일렬로 설 때, %s 서는 방법의 수를 구하시오. (풀이 과정을 쓰시오.)" % (c, c + 2, cond)) if kind != "사이2" else \
             ("부모와 자녀 %d명, 모두 %d명이 일렬로 설 때, %s 서는 방법의 수를 구하시오. (풀이 과정을 쓰시오.)" % (c, c + 2, cond))
    return dict(type="essay", prompt=prompt, answer=str(cnt), h=44, model=model, keyPoints=[t for t, _ in steps],
                rubric=[{"text": t, "points": p} for t, p in steps], topic="조건이 있는 순열", level="중상")


def s15(r):
    r.choice(range(15))                                                           # (난수 소비량 유지)
    m, w, k = cycle("s15", [(m_, w_, k_) for m_ in (4, 5, 6, 7) for w_ in (3, 4, 5) for k_ in (3, 4) if k_ <= w_])
    n = m + w
    people = ["B%d" % i for i in range(m)] + ["G%d" % i for i in range(w)]
    sels = [c for c in combinations(people, k) if {x[0] for x in c} == {"B", "G"}]
    a1 = len(sels)
    assert a1 == comb(n, k) - comb(m, k) - comb(w, k)
    a2 = sum(1 for c in sels for x, y in permutations(c, 2))
    assert a2 == a1 * k * (k - 1)
    prompt = ("남학생 %d명과 여학생 %d명 중에서 %d명의 대표를 뽑으려고 한다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 남학생과 여학생이 각각 적어도 한 명씩 포함되도록 대표를 뽑는 방법의 수를 구하시오.\n(2) (1)과 같이 대표를 뽑은 뒤, 뽑힌 %d명 중에서 회장 1명과 부회장 1명을 정하는 방법까지 생각할 때, 모든 경우의 수를 구하시오.") % (m, w, k, k)
    return dict(type="essay", prompt=prompt, answer="(1) %d (2) %d" % (a1, a2), h=60,
                model="(1) 전체 %s = %d에서 남학생만 %s = %d, 여학생만 %s = %d를 빼면 %d. (2) 회장·부회장을 정하는 방법 %s = %d이므로 %d × %d = %d." % (
                    nC(n, k), comb(n, k), nC(m, k), comb(m, k), nC(w, k), comb(w, k), a1, nP(k, 2), k * (k - 1), a1, k * (k - 1), a2),
                keyPoints=["전체 %s = %d" % (nC(n, k), comb(n, k)), "한 성별만 뽑는 경우 %d" % (comb(m, k) + comb(w, k)), "(1) %d" % a1, "%s = %d" % (nP(k, 2), k * (k - 1)), "(2) %d" % a2],
                rubric=[{"text": "(1) 전체 경우 %s = %d" % (nC(n, k), comb(n, k)), "points": 2}, {"text": "(1) 남학생만·여학생만 뽑는 경우 %d + %d를 뺌" % (comb(m, k), comb(w, k)), "points": 2},
                        {"text": "(1) 답 %d" % a1, "points": 2}, {"text": "(2) 회장·부회장 %s = %d" % (nP(k, 2), k * (k - 1)), "points": 2}, {"text": "(2) 답 %d" % a2, "points": 2}],
                topic="조합의 활용(여사건)", level="상")


def s16_side(n):
    sides = {frozenset((i, (i + 1) % n)) for i in range(n)}
    share = lambda t: sum(1 for e in combinations(t, 2) if frozenset(e) in sides)
    tris = list(combinations(range(n), 3))
    two = sum(1 for t in tris if share(t) == 2)
    one = sum(1 for t in tris if share(t) == 1)
    zero = sum(1 for t in tris if share(t) == 0)
    assert two == n and one == n * (n - 4) and zero == comb(n, 3) - n - n * (n - 4) and zero == n * (n - 4) * (n - 5) // 6
    prompt = ("정%d각형의 꼭짓점 중 3개를 꼭짓점으로 하는 삼각형에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 정%d각형과 두 변을 공유하는 삼각형의 개수와 한 변만 공유하는 삼각형의 개수를 각각 구하시오.\n(2) 정%d각형과 변을 공유하지 않는 삼각형의 개수를 구하시오.") % (n, n, n)
    return dict(type="essay", prompt=prompt, answer="(1) 두 변 공유 %d개, 한 변만 공유 %d개 (2) %d개" % (two, one, zero), h=72,
                model="(1) 두 변을 공유하는 삼각형은 이웃한 세 꼭짓점으로 만들어지므로 %d개. 한 변만 공유: 변 하나(%d가지)를 고르고, 그 양 끝과 이웃한 두 꼭짓점과 양 끝을 뺀 %d개 중 하나를 고르므로 %d × %d = %d개. "
                      "(2) 전체 %s = %d에서 빼면 %d − %d − %d = %d개." % (n, n, n - 4, n, n - 4, one, nC(n, 3), comb(n, 3), comb(n, 3), two, one, zero),
                keyPoints=["두 변 공유 %d" % two, "한 변만 공유 %d × %d = %d" % (n, n - 4, one), "전체 %s = %d" % (nC(n, 3), comb(n, 3)), "답 %d" % zero],
                rubric=[{"text": "(1) 두 변을 공유하는 삼각형 %d개" % two, "points": 3}, {"text": "(1) 한 변만 공유하는 삼각형 %d × %d = %d개(이웃한 꼭짓점 제외 이유 포함)" % (n, n - 4, one), "points": 4},
                        {"text": "(2) 전체 삼각형 %s = %d" % (nC(n, 3), comb(n, 3)), "points": 3}, {"text": "(2) %d − %d − %d = %d" % (comb(n, 3), two, one, zero), "points": 4}],
                topic="조합과 도형(변을 공유하지 않는 삼각형)", level="최상")



def _arcs(t, n):
    i, jj, k = sorted(t)
    return (jj - i, k - jj, n - (k - i))


def s16_angle(n):
    """정n각형(n 짝수)의 꼭짓점으로 만든 직각삼각형·둔각삼각형 — 호의 길이로 판정하고 좌표(내적)로 한 번 더 확인"""
    import math
    tris = list(combinations(range(n), 3))
    right = sum(1 for t in tris if max(_arcs(t, n)) * 2 == n)
    obt = sum(1 for t in tris if max(_arcs(t, n)) * 2 > n)
    pts = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    def kind(t):
        m = 1
        for a in range(3):
            p, q, s = pts[t[a]], pts[t[(a + 1) % 3]], pts[t[(a + 2) % 3]]
            dot = (q[0] - p[0]) * (s[0] - p[0]) + (q[1] - p[1]) * (s[1] - p[1])
            m = min(m, 0 if abs(dot) < 1e-9 else (1 if dot > 0 else -1))
        return m
    assert right == sum(1 for t in tris if kind(t) == 0) and obt == sum(1 for t in tris if kind(t) == -1)
    h = n // 2
    assert right == h * (n - 2) and obt == n * comb(h - 1, 2)
    prompt = ("정%d각형의 꼭짓점 중 3개를 꼭짓점으로 하는 삼각형에 대하여 다음 물음에 답하시오. (단, 정%d각형의 꼭짓점은 모두 한 원 위에 있고, 원에서 지름에 대한 원주각의 크기는 90°이다.) (풀이 과정을 쓰시오.)\n"
              "(1) 직각삼각형의 개수를 구하시오.\n(2) 둔각삼각형의 개수를 구하시오.") % (n, n)
    return dict(type="essay", prompt=prompt, answer="(1) %d개 (2) %d개" % (right, obt), h=72,
                model="(1) 직각삼각형은 원의 지름을 한 변으로 한다. 지름이 되는 대각선은 %d개이고, 각 지름마다 나머지 꼭짓점 %d개 중 하나를 고르므로 %d × %d = %d개. "
                      "(2) 둔각인 꼭짓점 P를 정하고(%d가지), P에서 한쪽으로 x칸, 반대쪽으로 y칸 떨어진 꼭짓점을 나머지 두 꼭짓점으로 잡으면 ∠P가 둔각일 조건은 x + y < %d (P의 맞은편 호가 반원보다 김). "
                      "x + y ≤ %d인 자연수의 순서쌍 (x, y)는 %s = %d개. 둔각은 한 삼각형에 하나뿐이므로 %d × %d = %d개."
                      % (h, n - 2, h, n - 2, right, n, h, h - 1, nC(h - 1, 2), comb(h - 1, 2), n, comb(h - 1, 2), obt),
                keyPoints=["직각삼각형 ↔ 지름이 한 변", "(1) %d × %d = %d" % (h, n - 2, right), "둔각의 맞은편 호가 반원보다 김", "(2) %d × %d = %d" % (n, comb(h - 1, 2), obt)],
                rubric=[{"text": "(1) 직각삼각형은 지름(마주 보는 두 꼭짓점을 이은 대각선)을 한 변으로 함을 이용", "points": 3},
                        {"text": "(1) 지름 %d개 × 나머지 꼭짓점 %d개 = %d개" % (h, n - 2, right), "points": 3},
                        {"text": "(2) 둔각삼각형이 되는 조건(세 꼭짓점이 지름의 한쪽에 몰려 있음 / 둔각의 맞은편 호가 반원보다 김)을 찾음 — 그림이나 표로 직접 센 풀이도 인정", "points": 4},
                        {"text": "(2) 둔각삼각형 %d개 (전체 %s = %d에서 직각·예각삼각형을 빼서 구해도 인정)" % (obt, nC(n, 3), comb(n, 3)), "points": 4}],
                topic="조합과 도형(직각삼각형·둔각삼각형의 개수)", level="최상")


def s16_isos(n):
    """정n각형(n은 3의 배수)의 꼭짓점으로 만든 정삼각형·이등변삼각형"""
    tris = list(combinations(range(n), 3))
    ch = lambda a: min(a, n - a)                       # 현의 길이는 호의 칸 수(짧은 쪽)로 정해진다
    def lens(t):
        a, b, c = _arcs(t, n)
        return sorted([ch(a), ch(b), ch(c)])
    equi = sum(1 for t in tris if len(set(lens(t))) == 1)
    isos = sum(1 for t in tris if len(set(lens(t))) <= 2)
    half = (n - 1) // 2
    assert equi == n // 3 and isos == n * half - 2 * (n // 3)
    prompt = ("정%d각형의 꼭짓점 중 3개를 꼭짓점으로 하는 삼각형에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 정삼각형의 개수를 구하시오.\n(2) 이등변삼각형의 개수를 구하시오. (단, 정삼각형도 이등변삼각형으로 센다.)") % n
    return dict(type="essay", prompt=prompt, answer="(1) %d개 (2) %d개" % (equi, isos), h=72,
                model="(1) 정삼각형은 꼭짓점을 %d칸씩 건너뛰어 잡을 때 생기므로 %d ÷ 3 = %d개. "
                      "(2) 꼭지각의 꼭짓점 P를 정하면(%d가지) P에서 양쪽으로 같은 칸 수만큼 떨어진 두 꼭짓점을 고르는 방법이 %d가지이므로 %d × %d = %d. "
                      "이때 정삼각형은 세 꼭짓점에서 한 번씩 모두 3번 세어졌으므로 2번씩 빼면 %d − 2 × %d = %d개."
                      % (n // 3, n, equi, n, half, n, half, n * half, n * half, equi, isos),
                keyPoints=["(1) %d개" % equi, "꼭지각의 꼭짓점 %d가지 × %d가지 = %d" % (n, half, n * half), "정삼각형 중복 2 × %d 빼기" % equi, "(2) %d개" % isos],
                rubric=[{"text": "(1) 정삼각형 %d개 (꼭짓점을 %d칸씩 건너뜀)" % (equi, n // 3), "points": 3},
                        {"text": "(2) 꼭지각의 꼭짓점을 정하고 대칭인 두 꼭짓점을 고르는 방법 %d × %d = %d" % (n, half, n * half), "points": 4},
                        {"text": "(2) 정삼각형이 3번씩 세어짐을 알고 중복을 뺌 (2 × %d)" % equi, "points": 4},
                        {"text": "(2) 이등변삼각형 %d개 — 그림으로 빠짐없이 센 풀이도 답이 맞으면 인정" % isos, "points": 3}],
                topic="조합과 도형(정삼각형·이등변삼각형의 개수)", level="최상")


def s16(r):
    r.randint(7, 16)                                                              # (난수 소비량 유지)
    kind, n = cycle("s16", [("변", n_) for n_ in range(7, 17)] + [("각", n_) for n_ in (8, 10, 12, 14, 16)] + [("이등변", n_) for n_ in (6, 9, 12, 15, 18)])
    if kind == "각":
        return s16_angle(n)
    if kind == "이등변":
        return s16_isos(n)
    return s16_side(n)



_BAT = {"0": 1, "1": 1, "2": 0, "3": 1, "4": 0, "5": 0, "6": 1, "7": 1, "8": 1, "9": 0}


def _josa_text(s):
    """수 바로 뒤의 조사를 읽는 소리에 맞게 고친다(3를 → 3을, 2은 → 2는, 6가 되도록 → 6이 되도록). x^2 처럼 지수 뒤는 '제곱'으로 읽는다."""
    def rep(m):
        pre, d, jo = m.group(1), m.group(2), m.group(3)
        bat = 1 if pre.endswith("^") else _BAT[d]
        pair = {"을": "을를", "를": "을를", "은": "은는", "는": "은는", "과": "과와", "와": "과와"}.get(jo)
        if pair:
            return pre + d + (pair[0] if bat else pair[1])
        if jo == "가" and bat:
            return pre + d + "이"
        return m.group(0)
    return re.sub(r"((?:^|[^\d])(?:\d*?))(\d)(을|를|은|는|과|와|가(?!지))", rep, s)


def _josa(o):
    if isinstance(o, str):
        return _josa_text(o)
    if isinstance(o, list):
        return [_josa(x) for x in o]
    if isinstance(o, dict):
        return {k: (v if k in ("figure",) else _josa(v)) for k, v in o.items()}
    return o


def josa_fixed(g):
    def w(r):
        return _josa(g(r))
    w.__name__ = g.__name__
    return w


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
GEN = [josa_fixed(g) for g in GEN]
if __name__ == "__main__":
    run(META, GEN)
