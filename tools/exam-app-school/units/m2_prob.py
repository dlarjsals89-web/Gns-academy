# -*- coding: utf-8 -*-
"""중2-08 확률 — ③ 응용·심화 (학교 시험형).
규칙: 답은 모두 식으로 계산하고, 문항마다 전수 조사(경우를 모두 늘어놓아 세기)로 한 번 더 확인한다."""
from fractions import Fraction as F
from itertools import product, permutations, combinations
from math import comb, factorial
from gx import *

META = dict(unit="m2-prob", tag="중2-08", title="확률", grade="중2")
DICE2 = list(product(range(1, 7), repeat=2))
PRIMES = lambda n: [k for k in range(2, n + 1) if all(k % d for d in range(2, k))]


def fw(ans, first=()):
    """확률 오답 후보: 흔한 실수(first) 뒤에 정답 근처의 분수를 넉넉히 붙인다. 0 초과 1 미만만."""
    D = ans.denominator * -(-8 // ans.denominator)
    out = [x for x in first] + [1 - ans] + [ans + F(k, D) for k in (1, -1, 2, -2, 3, -3, 4, -4, 5, -5)]
    res = []
    for x in out:
        x = F(x)
        if 0 < x < 1 and x != ans and x not in res: res.append(x)
    return res


def q1(r):   # 하 · 표를 읽고 확률 구하기
    ctx = r.choice([("혈액형", ["A형", "B형", "O형", "AB형"], "혈액형이 %s인 학생"), ("등교 방법", ["도보", "버스", "자전거", "지하철"], "%s로 등교하는 학생"),
                    ("좋아하는 운동", ["축구", "농구", "배드민턴", "수영"], "%s을 좋아하는 학생"), ("가고 싶은 체험 학습 장소", ["박물관", "과학관", "놀이공원", "수목원"], "%s에 가고 싶은 학생")])
    while True:
        N = r.choice([20, 24, 25, 30, 32, 36, 40]); cs = [r.randint(3, N // 2) for _ in range(3)]; cs.append(N - sum(cs))
        if cs[3] >= 3 and len(set(cs)) == 4: break
    i = r.randrange(4); name = ctx[1][i]
    if ctx[0] == "좋아하는 운동": who = "%s%s 좋아하는 학생" % (name, "을" if name != "수영" and name != "축구" and name != "농구" else ("을" if name == "수영" else "를"))
    elif ctx[0] == "등교 방법": who = "%s로 등교하는 학생" % name
    else: who = ctx[2] % name
    ans = F(cs[i], N); cnt = sum(1 for k in range(N) if sum(cs[:i]) <= k < sum(cs[:i + 1])); assert F(cnt, N) == ans
    return mc(r, 4, "하", "확률의 뜻 (표 읽기)", "다음 표는 어느 반 학생 %d명의 %s을 조사하여 나타낸 것이다. 이 반에서 학생 한 명을 임의로 뽑을 때, %s일 확률은?" % (N, ctx[0], who), ans,
              fw(ans, [F(cs[i], N - cs[i]), F(1, 4), F(cs[(i + 1) % 4], N), F(cs[i] + 1, N)]), "전체 %d명 중 %d명이므로 [[%d/%d]] = %s." % (N, cs[i], cs[i], N, num(ans)),
              table={"head": [ctx[0]] + ctx[1] + ["합계"], "rows": [["학생 수(명)"] + [str(c) for c in cs] + [str(N)]]})


def q2(r):   # 하 · 확률의 성질 (옳지 않은 것)
    a, b = r.choice([(1, 3), (2, 5), (3, 4), (2, 7), (3, 8), (5, 9), (4, 7)]); n = r.randint(3, 6); k7 = r.randint(7, 9)
    true = [("주사위 한 개를 던질 때, %d 이상의 눈이 나올 확률은 0이다." % k7, sum(1 for d in range(1, 7) if d >= k7) == 0),
            ("주사위 한 개를 던질 때, 6 이하의 눈이 나올 확률은 1이다.", sum(1 for d in range(1, 7) if d <= 6) == 6),
            ("사건 A가 일어날 확률이 %s이면 사건 A가 일어나지 않을 확률은 %s이다." % (num(F(a, b)), num(1 - F(a, b))), True),
            ("어떤 사건이 일어날 확률을 p라 하면 0 ≤ p ≤ 1이다.", True),
            ("반드시 일어나는 사건의 확률은 1이다.", True),
            ("흰 공만 %d개 들어 있는 주머니에서 공 한 개를 꺼낼 때, 검은 공이 나올 확률은 0이다." % n, True),
            ("동전 한 개를 던질 때, 앞면 또는 뒷면이 나올 확률은 1이다.", True),
            ("사건 A가 일어날 확률을 p, 일어나지 않을 확률을 q라 하면 p + q = 1이다.", True)]
    false = [("어떤 사건이 일어날 확률을 p라 하면 0 < p < 1이다.", False),
             ("사건 A가 일어날 확률이 %s이면 사건 A가 일어나지 않을 확률은 %s이다." % (num(F(a, b)), num(F(b - a + 1, b) if b - a + 1 < b else F(a, b + 1))), False),
             ("주사위 한 개를 던질 때, 1 이상의 눈이 나올 확률은 [[1/6]]이다.", F(sum(1 for d in range(1, 7) if d >= 1), 6) == F(1, 6)),
             ("일어날 확률이 0인 사건은 없다.", False),
             ("동전 한 개를 던질 때, 앞면과 뒷면이 동시에 나올 확률은 [[1/2]]이다.", False),
             ("흰 공만 %d개 들어 있는 주머니에서 공 한 개를 꺼낼 때, 흰 공이 나올 확률은 [[1/%d]]이다." % (n, n), F(n, n) == F(1, n)),
             ("사건 A가 일어날 확률을 p, 일어나지 않을 확률을 q라 하면 p = q이다.", False)]
    assert all(t for _, t in true) and not any(t for _, t in false)
    fs = r.choice(false)[0]
    ts = [t for t, _ in true if t[:8] != fs[:8]]
    return mcfix(r, 4, "하", "확률의 성질", "다음 중 옳지 않은 것은?", fs, r.sample(ts, 4), "확률 p는 0 ≤ p ≤ 1이고, 반드시 일어나는 사건의 확률은 1, 절대로 일어나지 않는 사건의 확률은 0, (일어나지 않을 확률) = 1 - p이다.")


def q3(r):   # 하 · 여사건 (적어도)
    kind = r.choice(["동전", "OX", "주사위"])
    if kind == "동전":
        n = r.choice([3, 4, 5]); face = r.choice(["앞면", "뒷면"]); ans = 1 - F(1, 2 ** n)
        cnt = sum(1 for o in product("HT", repeat=n) if "H" in o); assert F(cnt, 2 ** n) == ans
        return mc(r, 5, "하", "어떤 사건이 일어나지 않을 확률", "서로 다른 동전 %d개를 동시에 던질 때, 적어도 한 개는 %s이 나올 확률은?" % (n, face), ans,
                  fw(ans, [F(1, 2 ** n), F(1, 2), F(n, 2 ** n), 1 - F(1, 2 * n)]), "(적어도 한 개는 %s) = 1 - (모두 %s) = 1 - [[1/%d]]." % (face, "뒷면" if face == "앞면" else "앞면", 2 ** n))
    if kind == "OX":
        n = r.choice([3, 4, 5]); ans = 1 - F(1, 2 ** n)
        cnt = sum(1 for o in product([0, 1], repeat=n) if any(o)); assert F(cnt, 2 ** n) == ans
        return mc(r, 5, "하", "어떤 사건이 일어나지 않을 확률", "○, ×로 답하는 문제 %d개에 임의로 답할 때, 적어도 한 문제는 맞힐 확률은?" % n, ans,
                  fw(ans, [F(1, 2 ** n), F(1, 2), F(n, 2 ** n), F(1, n)]), "1 - (모두 틀릴 확률) = 1 - [[1/%d]]." % 2 ** n)
    nm, f = r.choice([("짝수", lambda d: d % 2 == 0), ("홀수", lambda d: d % 2 == 1), ("3의 배수", lambda d: d % 3 == 0), ("소수", lambda d: d in (2, 3, 5)), ("4 이상의 수", lambda d: d >= 4), ("6의 약수", lambda d: 6 % d == 0)])
    p1 = F(sum(1 for d in range(1, 7) if f(d)), 6); ans = 1 - (1 - p1) ** 2
    cnt = sum(1 for a, b in DICE2 if f(a) or f(b)); assert F(cnt, 36) == ans
    return mc(r, 5, "하", "어떤 사건이 일어나지 않을 확률", "서로 다른 주사위 2개를 동시에 던질 때, 적어도 한 개는 %s의 눈이 나올 확률은?" % nm, ans,
              fw(ans, [(1 - p1) ** 2, p1 ** 2, p1, 2 * p1 if 2 * p1 < 1 else p1 / 2]), "1 - (두 개 모두 %s가 아닐 확률) = 1 - %s × %s." % (nm, num(1 - p1), num(1 - p1)))


def q4(r):   # 중 · 두 주사위
    kind = r.choice(["차", "배수", "곱"])
    if kind == "차":
        d = r.choice([1, 2, 3, 4]); cnt = sum(1 for a, b in DICE2 if abs(a - b) == d); assert cnt == 2 * (6 - d)
        ans = F(cnt, 36)
        return mc(r, 5, "중", "두 주사위의 확률", "서로 다른 주사위 2개를 동시에 던질 때, 나오는 두 눈의 수의 차가 %d일 확률은?" % d, ans,
                  fw(ans, [F(6 - d, 36), F(cnt + 2, 36), F(d, 6), F(cnt, 12) if cnt < 12 else F(1, 12)]), "차가 %d인 경우는 %d가지이므로 [[%d/36]]." % (d, cnt, cnt))
    if kind == "배수":
        k = r.choice([3, 4, 5, 6]); cnt = sum(1 for a, b in DICE2 if (a + b) % k == 0)
        dist = {s: 6 - abs(s - 7) for s in range(2, 13)}; assert cnt == sum(v for s, v in dist.items() if s % k == 0)
        ans = F(cnt, 36)
        return mc(r, 5, "중", "두 주사위의 확률", "서로 다른 주사위 2개를 동시에 던질 때, 나오는 두 눈의 수의 합이 %d의 배수일 확률은?" % k, ans,
                  fw(ans, [F(dist[k], 36), F(1, k), F(cnt + 1, 36), F(len([s for s in range(2, 13) if s % k == 0]), 11)]), "합이 %s인 경우를 모두 세면 %d가지." % (", ".join(str(s) for s in range(2, 13) if s % k == 0), cnt))
    k = r.choice([15, 18, 20, 24, 25]); cnt = sum(1 for a, b in DICE2 if a * b >= k)
    assert cnt == sum(max(0, 6 - max(1, -(-k // a)) + 1) for a in range(1, 7))
    ans = F(cnt, 36)
    return mc(r, 5, "중", "두 주사위의 확률", "서로 다른 주사위 2개를 동시에 던질 때, 나오는 두 눈의 수의 곱이 %d 이상일 확률은?" % k, ans,
              fw(ans, [F(cnt - 1, 36), F(cnt + 2, 36), F(sum(1 for a, b in DICE2 if a * b > k), 36), F(sum(1 for a, b in DICE2 if a <= b and a * b >= k), 36)]), "곱이 %d 이상인 경우는 %d가지이므로 [[%d/36]]." % (k, cnt, cnt))


def q5(r):   # 중 · 사건 A 또는 사건 B
    if r.random() < .5:
        while True:
            a, b = r.choice([2, 3, 4, 5]), r.choice([8, 9, 10, 11])
            what = r.choice(["합", "차"])
            if what == "합": break
            a, b = r.choice([(1, 4), (2, 5), (3, 5), (0, 3), (2, 4), (0, 4)]); break
        f = (lambda x, y: x + y) if what == "합" else (lambda x, y: abs(x - y))
        ca = sum(1 for x, y in DICE2 if f(x, y) == a); cb = sum(1 for x, y in DICE2 if f(x, y) == b)
        both = sum(1 for x, y in DICE2 if f(x, y) in (a, b)); assert both == ca + cb
        ans = F(both, 36)
        return mc(r, 5, "중", "사건 A 또는 사건 B가 일어날 확률", "서로 다른 주사위 2개를 동시에 던질 때, 나오는 두 눈의 수의 %s이 %d 또는 %d일 확률은?" % (what, a, b), ans,
                  fw(ans, [F(ca, 36) * F(cb, 36), F(ca, 36), F(cb, 36), F(both + 1, 36), F(2, 11)]), "%s이 %d인 경우 %d가지, %d인 경우 %d가지 → [[%d/36]] + [[%d/36]]." % (what, a, ca, b, cb, ca, cb))
    N, a, b = r.choice([(20, 3, 5), (20, 4, 6), (30, 4, 6), (30, 6, 9), (24, 4, 6), (30, 3, 5), (20, 2, 5), (24, 3, 4), (30, 4, 10), (40, 6, 8)])
    A = [k for k in range(1, N + 1) if k % a == 0]; B = [k for k in range(1, N + 1) if k % b == 0]; U = sorted(set(A) | set(B)); AB = sorted(set(A) & set(B))
    assert len(U) == len(A) + len(B) - len(AB) and len(AB) >= 1
    ans = F(len(U), N)
    return mc(r, 5, "중", "사건 A 또는 사건 B가 일어날 확률", "1부터 %d까지의 자연수가 각각 하나씩 적힌 %d장의 카드 중에서 한 장을 임의로 뽑을 때, %d의 배수 또는 %d의 배수가 적힌 카드가 나올 확률은?" % (N, N, a, b), ans,
              fw(ans, [F(len(A) + len(B), N), F(len(A), N), F(len(A), N) * F(len(B), N), F(len(U) - len(AB), N)]),
              "%d의 배수 %d개, %d의 배수 %d개, 두 수의 공배수 %d개가 겹치므로 %d + %d - %d = %d(개)." % (a, len(A), b, len(B), len(AB), len(A), len(B), len(AB), len(U)))


def q6(r):   # 중 · 두 사건이 동시에 일어날 확률
    P = [F(1, 2), F(2, 3), F(3, 4), F(3, 5), F(4, 5), F(2, 5), F(1, 3), F(5, 6), F(1, 4)]
    p, q = r.sample(P, 2)
    n1, n2, verb, ok, ng = r.choice([("민준", "서연", "자유투를 한 번씩 던질 때 성공할 확률", "성공", "실패"), ("지호", "하은", "어떤 문제를 맞힐 확률", "맞히", "틀리"), ("도윤", "수아", "약속 시간에 늦지 않을 확률", "늦지 않", "늦")])
    kind = r.choice(["only", "one", "none"])
    grid = [(i < p.numerator, j < q.numerator) for i in range(p.denominator) for j in range(q.denominator)]
    if kind == "only":
        ans = p * (1 - q); cnt = sum(1 for x, y in grid if x and not y)
        ask = {"성공": "%s만 성공할" % n1, "맞히": "%s만 이 문제를 맞힐" % n1, "늦지 않": "%s만 약속 시간에 늦을" % n2}[ok]
        why = "%s × (1 - %s) = %s." % (num(p), num(q), num(ans))
    elif kind == "one":
        ans = p * (1 - q) + (1 - p) * q; cnt = sum(1 for x, y in grid if x != y)
        ask = {"성공": "두 사람 중 한 사람만 성공할", "맞히": "두 사람 중 한 사람만 이 문제를 맞힐", "늦지 않": "두 사람 중 한 사람만 약속 시간에 늦을"}[ok]
        why = "%s × %s + %s × %s = %s." % (num(p), num(1 - q), num(1 - p), num(q), num(ans))
    else:
        ans = (1 - p) * (1 - q); cnt = sum(1 for x, y in grid if not x and not y)
        ask = {"성공": "두 사람 모두 실패할", "맞히": "두 사람 모두 이 문제를 틀릴", "늦지 않": "두 사람 모두 약속 시간에 늦을"}[ok]
        why = "(1 - %s) × (1 - %s) = %s." % (num(p), num(q), num(ans))
    assert F(cnt, len(grid)) == ans
    return mc(r, 5, "중", "두 사건이 동시에 일어날 확률", "%s, %s 두 사람이 %s이 각각 %s, %s이다. 이때 %s 확률은? (단, 두 사람의 결과는 서로 영향을 주지 않는다.)" % (n1, n2, verb, num(p), num(q), ask), ans,
              fw(ans, [p * q, (1 - p) * (1 - q), p * (1 - q), (1 - p) * q, abs(p - q), 1 - p * q]), why)


def q7(r):   # 중 · 연속하여 뽑기 (다시 넣지 않음)
    if r.random() < .5:
        n = r.choice([7, 8, 9, 10, 12]); k = r.choice([2, 3, 4]); kind = r.choice(["Bonly", "both", "none"])
        T = list(permutations(range(n), 2)); win = lambda x: x < k
        if kind == "Bonly": ans = F(n - k, n) * F(k, n - 1); cnt = sum(1 for a, b in T if not win(a) and win(b)); ask = "A는 당첨되지 않고 B만 당첨될"; rep = F(n - k, n) * F(k, n)
        elif kind == "both": ans = F(k, n) * F(k - 1, n - 1); cnt = sum(1 for a, b in T if win(a) and win(b)); ask = "두 사람 모두 당첨될"; rep = F(k, n) ** 2
        else: ans = F(n - k, n) * F(n - k - 1, n - 1); cnt = sum(1 for a, b in T if not win(a) and not win(b)); ask = "두 사람 모두 당첨되지 않을"; rep = F(n - k, n) ** 2
        assert F(cnt, len(T)) == ans
        return mc(r, 5, "중", "연속하여 뽑는 경우의 확률", "%d개의 제비 중에 당첨 제비가 %d개 들어 있다. A가 먼저 한 개를 뽑고, 이어서 B가 한 개를 뽑을 때, %s 확률은? (단, 뽑은 제비는 다시 넣지 않는다.)" % (n, k, ask), ans,
                  fw(ans, [rep, F(k, n), F(k, n - 1) if k < n - 1 else F(1, n), F(k - 1, n - 1)]), "뽑은 제비를 다시 넣지 않으므로 두 번째에는 전체가 %d개이다. 답 %s." % (n - 1, num(ans)))
    a, b = r.choice([(3, 2), (4, 3), (5, 3), (4, 2), (3, 3), (5, 4), (6, 4), (5, 2), (6, 3)]); n = a + b; kind = r.choice(["same", "diff"])
    T = list(permutations(["R"] * a + ["B"] * b, 2)); T = list(permutations(range(n), 2)); col = lambda x: x < a
    if kind == "same": ans = F(a, n) * F(a - 1, n - 1) + F(b, n) * F(b - 1, n - 1); cnt = sum(1 for x, y in T if col(x) == col(y)); ask = "두 공의 색이 서로 같을"; rep = F(a * a + b * b, n * n)
    else: ans = F(a, n) * F(b, n - 1) + F(b, n) * F(a, n - 1); cnt = sum(1 for x, y in T if col(x) != col(y)); ask = "두 공의 색이 서로 다를"; rep = F(2 * a * b, n * n)
    assert F(cnt, len(T)) == ans
    return mc(r, 5, "중", "연속하여 뽑는 경우의 확률", "빨간 공 %d개, 파란 공 %d개가 들어 있는 주머니에서 공을 한 개씩 연속하여 두 번 꺼낼 때, %s 확률은? (단, 꺼낸 공은 다시 넣지 않는다.)" % (a, b, ask), ans,
              fw(ans, [rep, F(a, n) * F(b, n - 1), F(a, n) * F(a - 1, n - 1), F(1, 2)]), "(빨, %s) 또는 (파, %s)인 경우의 확률을 더한다. 두 번째에는 전체가 %d개이다." % ((("빨", "파") if kind == "same" else ("파", "빨")) + (n - 1,)))


def q8(r):   # 중 · 보기 합답형
    while True:
        a, b, c = r.randint(2, 5), r.randint(2, 5), r.randint(1, 4); n = a + b + c
        if n in (8, 9, 10, 12) and len({a, b, c}) == 3: break
    tf = lambda t, f: r.choice([(t, True), (f, False)])
    pool = [tf(F(a, n), F(a, b + c)) + ("빨간 공이 나올 확률은 %s이다.",), tf(F(b + c, n), F(b, n) * F(c, n)) + ("파란 공 또는 노란 공이 나올 확률은 %s이다.",),
            tf(F(a + b, n), F(c, n)) + ("노란 공이 나오지 않을 확률은 %s이다.",), tf(F(a, n) ** 2, F(a, n) * F(a - 1, n - 1)) + ("공 한 개를 꺼내 색을 확인하고 다시 넣은 뒤 한 개를 또 꺼낼 때, 두 번 모두 빨간 공이 나올 확률은 %s이다.",),
            tf(F(b, n), F(b, a + b)) + ("파란 공이 나올 확률은 %s이다.",)]
    while True:
        pk = r.sample(pool, 3)
        extra = r.choice([("흰 공이 나올 확률은 0이다.", True), ("빨간 공이 나올 확률과 빨간 공이 나오지 않을 확률의 합은 1이다.", True), ("빨간 공, 파란 공, 노란 공이 나올 확률은 모두 같다.", False)])
        st = [(s % num(v), t) for v, t, s in pk] + [extra]; r.shuffle(st)
        if 1 <= sum(t for _, t in st) <= 3 and len({s for s, _ in st}) == 4: break
    # 전수 조사로 참·거짓을 다시 확인
    balls = ["R"] * a + ["B"] * b + ["Y"] * c
    chk = {"빨간 공이 나올 확률은": F(balls.count("R"), n), "파란 공 또는 노란": F(sum(1 for x in balls if x in "BY"), n), "노란 공이 나오지 않을": F(sum(1 for x in balls if x != "Y"), n),
           "공 한 개를 꺼내 색을": F(sum(1 for x, y in product(balls, repeat=2) if x == y == "R"), n * n), "파란 공이 나올 확률은": F(balls.count("B"), n)}
    for s, t in st:
        for key, val in chk.items():
            if s.startswith(key): assert (s.endswith("%s이다." % num(val))) == t, s
    return bogi(r, 5, "중", "확률의 계산 종합", "빨간 공 %d개, 파란 공 %d개, 노란 공 %d개가 들어 있는 주머니에서 공 한 개를 꺼낼 때, 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % (a, b, c), st, "전체 %d개. 빨간 공 %s, 파란 공 %s, 노란 공 %s의 확률로 하나씩 판단한다." % (n, num(F(a, n)), num(F(b, n)), num(F(c, n))))


def q9(r):   # 중상 · 정수 만들기
    cards = r.choice([[0, 1, 2, 3, 4], [1, 2, 3, 4, 5], [0, 1, 2, 3, 4, 5], [0, 2, 3, 5, 7], [1, 3, 4, 6, 8]])
    nums = [10 * a + b for a, b in permutations(cards, 2) if a != 0]
    n = len(cards); assert len(nums) == (n - 1) * (n - 1) if 0 in cards else len(nums) == n * (n - 1)
    opts = [("짝수", lambda v: v % 2 == 0), ("홀수", lambda v: v % 2 == 1), ("3의 배수", lambda v: v % 3 == 0)]
    k = r.choice([x for x in (23, 30, 32, 34, 40, 42) if 3 < sum(1 for v in nums if v >= x) < len(nums) - 3])
    opts.append(("%d 이상" % k, lambda v: v >= k))
    if 0 in cards: opts.append(("5의 배수", lambda v: v % 5 == 0))
    nm, f = r.choice(opts); cnt = sum(1 for v in nums if f(v)); ans = F(cnt, len(nums))
    if not 0 < cnt < len(nums): return q9(r)
    wrong_total = n * (n - 1) if 0 in cards else n * n
    cs = ", ".join(str(c) for c in cards)
    return mc(r, 6, "중상", "정수를 만드는 경우의 확률", "%s의 숫자가 각각 하나씩 적힌 %d장의 카드 중에서 2장을 뽑아 두 자리 자연수를 만들 때, 그 수가 %s일 확률은?" % (cs, n, nm), ans,
              fw(ans, [F(cnt, wrong_total) if cnt < wrong_total else F(1, 2), F(cnt + 1, len(nums)), F(sum(1 for c in cards if f(c)), n) if 0 < sum(1 for c in cards if f(c)) < n else F(1, n), F(cnt - 1, len(nums))]),
              "만들 수 있는 두 자리 자연수는 모두 %d개, 그중 %s인 수는 %d개." % (len(nums), nm, cnt))


def q10(r):  # 중상 · 줄 세우기·대표 뽑기의 확률
    kind = r.choice(["이웃", "양끝", "대표"])
    if kind == "이웃":
        n = r.choice([4, 5, 6]); names = "ABCDEF"[:n]
        cnt = sum(1 for p in permutations(names) if abs(p.index("A") - p.index("B")) == 1); assert cnt == 2 * factorial(n - 1)
        ans = F(cnt, factorial(n))
        return mc(r, 6, "중상", "한 줄로 세우는 경우의 확률", "%s의 %d명을 한 줄로 세울 때, A와 B가 이웃하여 설 확률은?" % (", ".join(names), n), ans,
                  fw(ans, [F(1, n), F(factorial(n - 1), factorial(n)) / 2, F(2, n - 1), F(1, n - 1)]), "A, B를 한 묶음으로 보면 %d! × 2 = %d(가지), 전체는 %d가지." % (n - 1, cnt, factorial(n)))
    if kind == "양끝":
        n = r.choice([4, 5, 6]); who = "부모님과 자녀 %d명" % (n - 2)
        cnt = sum(1 for p in permutations(range(n)) if {p[0], p[-1]} == {0, 1}); assert cnt == 2 * factorial(n - 2)
        ans = F(cnt, factorial(n))
        return mc(r, 6, "중상", "한 줄로 세우는 경우의 확률", "아버지, 어머니와 자녀 %d명으로 이루어진 %d명의 가족이 한 줄로 서서 사진을 찍을 때, 아버지와 어머니가 양 끝에 설 확률은?" % (n - 2, n), ans,
                  fw(ans, [F(1, n * (n - 1)), F(2, n), F(factorial(n - 2), factorial(n)) * 4 if n > 4 else F(1, 3), F(1, n)]), "양 끝에 부모님이 서는 방법 2가지, 가운데 %d명을 세우는 방법 %d가지 → %d가지, 전체 %d가지." % (n - 2, factorial(n - 2), cnt, factorial(n)))
    m, f = r.choice([(3, 2), (4, 3), (3, 4), (5, 3), (4, 2), (2, 4), (5, 4), (3, 5)]); n = m + f; kind2 = r.choice(["mf", "ff", "mm"])
    C = list(combinations(range(n), 2)); male = lambda x: x < m; assert len(C) == n * (n - 1) // 2
    if kind2 == "mf": cnt = sum(1 for x, y in C if male(x) != male(y)); ask = "남학생 1명, 여학생 1명이 뽑힐"; alt = m * f
    elif kind2 == "ff": cnt = sum(1 for x, y in C if not male(x) and not male(y)); ask = "2명 모두 여학생이 뽑힐"; alt = f * (f - 1) // 2
    else: cnt = sum(1 for x, y in C if male(x) and male(y)); ask = "2명 모두 남학생이 뽑힐"; alt = m * (m - 1) // 2
    assert cnt == alt; ans = F(cnt, len(C))
    if not 0 < ans < 1: return q10(r)
    return mc(r, 6, "중상", "대표를 뽑는 경우의 확률", "남학생 %d명, 여학생 %d명 중에서 대표 2명을 뽑을 때, %s 확률은?" % (m, f, ask), ans,
              fw(ans, [F(cnt, n * (n - 1)), F(m * f, n * n), F(f, n) ** 2 if kind2 == "ff" else F(m, n) ** 2, F(1, 2)]), "전체 [[%d × %d/2]] = %d(가지), 조건에 맞는 경우 %d가지." % (n, n - 1, len(C), cnt))


def q11(r):  # 상 · 주사위와 방정식·일차함수
    if r.random() < .5:
        c = r.choice([0, 1, 2, 3, 4]); cnt = sum(1 for a, b in DICE2 if (b + c) % a == 0)
        assert cnt == sum(len([b for b in range(1, 7) if F(b + c, a).denominator == 1]) for a in range(1, 7))
        ans = F(cnt, 36); eq = "ax - b = %d" % c if c else "ax - b = 0"
        return mc(r, 6, "상", "방정식과 확률", "한 개의 주사위를 두 번 던져서 처음에 나온 눈의 수를 a, 두 번째에 나온 눈의 수를 b라 할 때, x에 대한 방정식 %s의 해가 정수일 확률은?" % eq, ans,
                  fw(ans, [F(cnt - 6, 36) if cnt > 6 else F(1, 9), F(cnt + 2, 36), F(sum(1 for a, b in DICE2 if (b + c) % a == 0 and a > 1), 36), F(1, 2), F(1, 3)]),
                  "x = [[b%s/a]]가 정수가 되는 (a, b)를 a의 값에 따라 세면 %d가지." % ((" + %d" % c) if c else "", cnt))
    k, word, f = r.choice([(F(1), "1보다 작을", lambda a, b: F(b, a) < 1), (F(1), "1보다 클", lambda a, b: F(b, a) > 1), (F(2), "2 이상일", lambda a, b: F(b, a) >= 2), (F(1, 2), "[[1/2]] 이하일", lambda a, b: F(b, a) <= F(1, 2)),
                       (F(2), "2보다 작을", lambda a, b: F(b, a) < 2), (F(3), "3 이상일", lambda a, b: F(b, a) >= 3)])
    cnt = sum(1 for a, b in DICE2 if f(a, b))
    xs = [(a, b) for a in range(1, 7) for b in range(1, 7) if f(a, b)]; assert all((a * F(b, a) - b) == 0 for a, b in xs) and len(xs) == cnt
    ans = F(cnt, 36)
    return mc(r, 6, "상", "일차함수와 확률", "한 개의 주사위를 두 번 던져서 처음에 나온 눈의 수를 a, 두 번째에 나온 눈의 수를 b라 할 때, 일차함수 y = ax - b의 그래프의 x절편이 %s 확률은?" % word, ans,
              fw(ans, [F(sum(1 for a, b in DICE2 if f(b, a)), 36), F(cnt + 3, 36), F(cnt - 2, 36) if cnt > 2 else F(1, 4), F(1, 2), F(cnt + 6, 36)]),
              "x절편은 [[b/a]]이다. 조건에 맞는 (a, b)를 a의 값에 따라 세면 %d가지." % cnt)


def q12(r):  # 상 · 실생활 (먼저 이기기 / 옮겨 넣기)
    if r.random() < .5:
        p = r.choice([F(2, 3), F(3, 5), F(1, 3), F(3, 4), F(2, 5), F(1, 4), F(3, 10), F(7, 10)]); q = 1 - p
        first = r.choice(["none", "Bwin"])
        seqs = list(product([1, 0], repeat=3)); wt = lambda s: p ** sum(s) * q ** (3 - sum(s))
        if first == "none":
            ans = p * p + 2 * p * p * q; chk = sum(wt(s) for s in seqs if sum(s) >= 2)
            stem = "먼저 2번 이기는 팀이 우승하는 경기에서 A팀이 우승할 확률은?"; why = "(A A) + (A B A) + (B A A) = %s + 2 × %s." % (num(p * p), num(p * p * q))
            wr = [p * p, p * p + p * p * q, p, 2 * p * q, 3 * p * p * q]
        else:
            ans = p * p; chk = sum(wt(s) for s in seqs if s[0] == 0 and sum(s) >= 2) / q
            stem = "먼저 2번 이기는 팀이 우승하는 경기에서 첫 번째 경기를 B팀이 이겼을 때, A팀이 우승할 확률은?"; why = "남은 두 경기를 A팀이 모두 이겨야 하므로 %s × %s." % (num(p), num(p))
            wr = [p * p * q, p, 2 * p * p, p * q, p * p + 2 * p * p * q]
        assert chk == ans
        return mc(r, 6, "상", "확률의 활용 (승부)", "A, B 두 팀이 경기를 할 때, 한 경기에서 A팀이 이길 확률은 %s이고 비기는 경우는 없다. %s" % (num(p), stem), ans, fw(ans, wr), why)
    while True:
        a, b, c, d = r.randint(1, 4), r.randint(1, 4), r.randint(1, 4), r.randint(1, 4)
        if a != b and (c + d + 1) in (4, 5, 6, 7, 8): break
    col = r.choice(["흰", "검은"])
    A = ["W"] * a + ["K"] * b; B = ["W"] * c + ["K"] * d; t = "W" if col == "흰" else "K"
    tot = 0; hit = 0
    for x in A:
        for y in B + [x]: tot += 1; hit += (y == t)
    ans = F(hit, tot)
    if col == "흰": ans2 = F(a, a + b) * F(c + 1, c + d + 1) + F(b, a + b) * F(c, c + d + 1)
    else: ans2 = F(a, a + b) * F(d, c + d + 1) + F(b, a + b) * F(d + 1, c + d + 1)
    assert ans == ans2
    base = F(c if col == "흰" else d, c + d)
    return mc(r, 6, "상", "확률의 활용 (옮겨 넣기)", "주머니 A에는 흰 공 %d개, 검은 공 %d개가 들어 있고, 주머니 B에는 흰 공 %d개, 검은 공 %d개가 들어 있다. 주머니 A에서 공 한 개를 꺼내 주머니 B에 넣은 다음 주머니 B에서 공 한 개를 꺼낼 때, 그 공이 %s 공일 확률은?" % (a, b, c, d, col), ans,
              fw(ans, [base, F((c if col == "흰" else d) + 1, c + d + 1), F(c if col == "흰" else d, c + d + 1), F(a if col == "흰" else b, a + b)]),
              "A에서 흰 공을 꺼낸 경우와 검은 공을 꺼낸 경우로 나누어 더한다. 답 %s." % num(ans))


def s1(r):   # 중 · 단답: 확률에서 개수 구하기
    while True:
        a, b, x = r.randint(2, 8), r.randint(2, 8), r.randint(2, 9); p = F(a, a + b + x)
        if p.numerator == 1 and p.denominator <= 5 and F(a, a + b).numerator != 1 or (p in (F(2, 5), F(2, 7), F(3, 8), F(2, 9), F(3, 10)) and a != p.numerator): break
    cands = [k for k in range(1, 60) if F(a, a + b + k) == p]; assert cands == [x]
    c1, c2 = r.choice([("흰", "검은"), ("빨간", "파란"), ("노란", "초록")])
    return short(6, "중", "확률이 주어질 때 개수 구하기", "%s 공 %d개, %s 공 %d개가 들어 있는 주머니에 %s 공 x개를 더 넣은 다음 공 한 개를 꺼낼 때, %s 공이 나올 확률이 %s이 되었다. x의 값을 구하시오." % (c1, a, c2, b, c2, c1, num(p)),
                 str(x), "[[%d/%d + x]] = %s에서 %d + x = %d, x = %d." % (a, a + b, num(p), a + b, a + b + x, x), accept=["%d개" % x, "x = %d" % x])


def s2(r):   # 중상 · 서술: 세 사람 중 두 사람만
    P = [F(1, 2), F(2, 3), F(3, 4), F(3, 5), F(2, 5), F(1, 3), F(1, 4), F(4, 5)]
    pa, pb, pc = r.sample(P, 3)
    ctx, v = r.choice([("어떤 시험에 합격할 확률", "합격"), ("활을 쏘아 과녁에 명중시킬 확률", "명중"), ("어떤 퀴즈의 정답을 맞힐 확률", "정답")])
    x1 = pa * pb * (1 - pc); x2 = pa * (1 - pb) * pc; x3 = (1 - pa) * pb * pc; ans = x1 + x2 + x3
    grid = product(range(pa.denominator), range(pb.denominator), range(pc.denominator)); cnt = tot = 0
    for i, j, k in grid:
        tot += 1; cnt += ((i < pa.numerator) + (j < pb.numerator) + (k < pc.numerator) == 2)
    assert F(cnt, tot) == ans
    do = {"합격": "합격할", "명중": "명중시킬", "정답": "정답을 맞힐"}[v]
    return essay(8, "중상", "세 사건의 확률 (두 사람만)",
                 "A, B, C 세 사람이 %s이 각각 %s, %s, %s이다. 세 사람 중 두 사람만 %s 확률을 구하시오. (단, 세 사람의 결과는 서로 영향을 주지 않는다. 풀이 과정을 쓰시오.)" % (ctx, num(pa), num(pb), num(pc), do),
                 num(ans), [("A, B만 %s 확률 %s" % (do, num(x1)), 2), ("A, C만 %s 확률 %s" % (do, num(x2)), 2), ("B, C만 %s 확률 %s" % (do, num(x3)), 2), ("세 확률을 더하여 %s" % num(ans), 2)],
                 "A, B만: %s × %s × %s = %s\nA, C만: %s × %s × %s = %s\nB, C만: %s × %s × %s = %s\n따라서 구하는 확률은 %s + %s + %s = %s." % (num(pa), num(pb), num(1 - pc), num(x1), num(pa), num(1 - pb), num(pc), num(x2), num(1 - pa), num(pb), num(pc), num(x3), num(x1), num(x2), num(x3), num(ans)), lines=40)


def s3(r):   # 상 · 서술: 수직선 위를 움직이는 점
    while True:
        a, b = r.choice([(2, 1), (3, 1), (1, 2), (3, 2), (2, 3), (1, 1), (4, 1)]); n = r.choice([4, 5, 6]); h = r.randint(1, n - 1); k = a * h - b * (n - h)
        if comb(n, h) <= 15 and k != 0 and comb(n, h) > 1: break
    cnt = sum(1 for o in product([1, 0], repeat=n) if sum(a if t else -b for t in o) == k); assert cnt == comb(n, h)
    hs = [t for t in range(n + 1) if a * t - b * (n - t) == k]; assert hs == [h]
    ans = F(cnt, 2 ** n)
    return essay(10, "상", "수직선 위를 움직이는 점과 확률",
                 "수직선 위의 원점에 점 P가 있다. 동전 한 개를 던져서 앞면이 나오면 점 P를 오른쪽으로 %d만큼, 뒷면이 나오면 왼쪽으로 %d만큼 움직인다. 동전을 %d번 던진 후 점 P가 %d을 나타내는 점에 있을 확률을 구하려고 한다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 앞면이 나온 횟수를 구하시오.\n(2) 구하는 확률을 구하시오." % (a, b, n, k),
                 "(1) %d번  (2) %s" % (h, num(ans)),
                 [("앞면이 x번 나온다고 하고 식 %sx - %s(%d - x) = %d을 세움" % ("" if a == 1 else a, "" if b == 1 else b, n, k), 3), ("x = %d" % h, 2), ("%d번 중 앞면이 %d번 나오는 경우의 수 %d" % (n, h, cnt), 3), ("확률 %s" % num(ans), 2)],
                 "앞면이 x번 나오면 뒷면은 (%d - x)번 나온다.\n%sx - %s(%d - x) = %d에서 x = %d.\n동전을 %d번 던질 때 모든 경우의 수는 %d, 앞면이 %d번 나오는 경우의 수는 %d.\n따라서 구하는 확률은 [[%d/%d]] = %s." % (n, "" if a == 1 else a, "" if b == 1 else b, n, k, h, n, 2 ** n, h, cnt, cnt, 2 ** n, num(ans)), lines=44)


def s4(r):   # 최상 · 서술: 정다각형의 꼭짓점 위를 움직이는 점
    import math as _m
    n = r.choice([4, 5, 5, 8, 7]); names = "ABCDEFGH"[:n]; poly = {4: "정사각형", 5: "정오각형", 7: "정칠각형", 8: "정팔각형"}[n]
    one = {v: sum(1 for d in range(1, 7) if d % n == i) for i, v in enumerate(names)}
    two = {v: sum(1 for a, b in DICE2 if (a + b) % n == i) for i, v in enumerate(names)}
    t1 = r.choice([v for v in names if one[v] >= 1 and v != "A"]) if n != 5 else r.choice("AB" if r.random() < .5 else "CDE")
    t2 = r.choice(names)
    sums = [s for s in range(2, 13) if s % n == names.index(t2)]
    dist = {s: 6 - abs(s - 7) for s in range(2, 13)}; assert two[t2] == sum(dist[s] for s in sums) and sum(two.values()) == 36
    a1 = F(one[t1], 6); a2 = F(two[t2], 36)
    pts = {v: (_m.cos(_m.pi / 2 + 2 * _m.pi * i / n + (_m.pi / n if n % 2 == 0 else 0)), _m.sin(_m.pi / 2 + 2 * _m.pi * i / n + (_m.pi / n if n % 2 == 0 else 0))) for i, v in enumerate(names)}
    fig = fig_poly(pts, labels=names, size=(120, 112))
    d1 = [d for d in range(1, 7) if d % n == names.index(t1)]
    return essay(14, "최상", "정다각형 위를 움직이는 점과 확률",
                 "다음 그림과 같은 %s %s의 꼭짓점 A에 점 P가 있다. 주사위 한 개를 던져서 나온 눈의 수만큼 점 P를 꼭짓점을 따라 A → B → C → … 의 방향으로 한 칸씩 움직인다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 주사위를 한 번 던졌을 때, 점 P가 꼭짓점 %s에 있을 확률을 구하시오.\n(2) 주사위를 두 번 던졌을 때, 점 P가 꼭짓점 %s에 있을 확률을 구하시오. (단, 두 번째에는 첫 번째에 도착한 꼭짓점에서 이어서 움직인다.)" % (poly, names, t1, t2),
                 "(1) %s  (2) %s" % (num(a1), num(a2)),
                 [("(1) 눈의 수가 %s일 때임을 찾고 확률 %s을 구함" % (", ".join(map(str, d1)), num(a1)), 4), ("(2) 두 눈의 수의 합이 %s이어야 함을 밝힘" % ", ".join(map(str, sums)), 4),
                  ("각 경우의 수를 구하여 모두 %d가지임을 보임" % two[t2], 4), ("확률 %s" % num(a2), 2)],
                 "(1) %d칸 움직이면 제자리로 돌아오므로 눈의 수가 %s일 때 꼭짓점 %s에 있다. 확률은 %s.\n(2) 두 눈의 수의 합만큼 움직이므로 합이 %s이어야 한다.\n%s\n따라서 모두 %d가지이고, 구하는 확률은 [[%d/36]]%s." % (n, ", ".join(map(str, d1)), t1, num(a1), ", ".join(map(str, sums)), ", ".join("합이 %d인 경우 %d가지" % (s, dist[s]) for s in sums), two[t2], two[t2], (" = " + num(a2)) if a2 != F(two[t2], 36) or a2.denominator != 36 else ""),
                 fig=fig, lines=46)


def _bad(items):
    ans = [it["answer"] for it in items if it["type"] == "mc"]
    return any(ans.count(k) > 4 for k in "12345") or any(ans[i] == ans[i + 1] == ans[i + 2] for i in range(len(ans) - 2))


def build(r, ver):
    for _ in range(40):
        items = [q1(r), q2(r), q3(r), q4(r), q5(r), q6(r), q7(r), q8(r), q9(r), q10(r), q11(r), q12(r), s1(r), s2(r), s3(r), s4(r)]
        items = spread_answers(r, items)
        if not _bad(items): break
    return spread_answers(r, items)
