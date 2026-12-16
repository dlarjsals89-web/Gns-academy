#!/usr/bin/env python3
"""확통-02 조건부확률 — ③ 응용·심화 학교 시험형 생성기 (선택형 12 + 서답 1 + 서술 3 = 100점).
범위: 조건부확률, 확률의 곱셈정리, 사건의 독립과 종속, 독립시행의 확률."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

META = dict(unit="p-cond", tag="확통-02", title="조건부확률", grade="확률과 통계")
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
NICE = [F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(3, 5), F(4, 5)]
DIE_EV = [("3의 배수의 눈", {3, 6}), ("6의 약수의 눈", {1, 2, 3, 6}), ("4 이상의 눈", {4, 5, 6}), ("소수의 눈", {2, 3, 5}),
          ("5 이상의 눈", {5, 6}), ("1의 눈", {1})]


def jo(w, a, b):
    """받침 있으면 a, 없으면 b (을/를, 이/가, 은/는, 과/와)"""
    c = w.strip()[-1]
    if "가" <= c <= "힣":
        return w + (a if (ord(c) - 0xAC00) % 28 else b)
    return w + a


def binom_brute(n, p, pred):
    """성공 확률 p 인 독립시행 n번 — 성공/실패 열을 모두 세어 pred(열) 의 확률"""
    tot = F(0)
    for seq in itertools.product((0, 1), repeat=n):
        w = F(1)
        for s in seq:
            w *= p if s else 1 - p
        if pred(seq):
            tot += w
    return tot


_mc = mc


def mc(r, ans, wrong, **kw):
    """common.mc 에 정답 근처 보조 오답(2배·절반·한 칸 차이)을 뒤에 붙여, 정답 번호가 ①~⑤에 고르게 놓이게 한다.
    (그럴듯한 오답이 앞에 있으므로 먼저 쓰이고, 보조 오답은 한쪽이 모자랄 때만 쓰인다.)"""
    w = list(wrong)
    f = kw.get("fmt")
    if f is None or getattr(f, "__name__", "") == "dec":
        if isinstance(ans, int) and f is None:
            w += [ans * 2, ans // 2 if ans % 2 == 0 else ans + 3, ans + 1, ans - 1, ans + 2, ans - 2]
        elif isinstance(ans, F):
            if f is None:
                dd = ans.denominator
                w += [ans * 2, ans / 2, ans + F(1, dd), ans - F(1, dd), ans + F(2, dd), ans - F(2, dd)]
            else:
                w += [ans + F(1, 10), ans - F(1, 10), ans + F(1, 100), ans - F(1, 100), ans * 2, ans / 2]
    return _mc(r, ans, w, **kw)


def bogi_pick(r, cands):
    """ㄱㄴㄷ 보기: 정답 조합이 ①~⑤ 중 고르게 놓이도록 앞뒤 조합 수를 정해 고른다"""
    key = ", ".join("ㄱㄴㄷ"[i] for i, (_, t) in enumerate(cands) if t)
    assert key
    ki = SETS.index(key)
    lows, highs = SETS[:ki], SETS[ki + 1:]
    t = r.randrange(5)
    t = max(min(t, len(lows)), 4 - len(highs))
    pick = r.sample(lows, t) + r.sample(highs, 4 - t)
    opts = sorted([key] + pick, key=SETS.index)
    assert len(set(opts)) == 5 and opts.index(key) == t
    return {"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], s) for i, (s, _) in enumerate(cands)]}, opts, str(opts.index(key) + 1)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        d = r.choice([6, 8, 10, 12, 15, 20])
        a, b = r.randint(2, d - 2), r.randint(2, d - 2)
        x = r.randint(1, min(a, b) - 1)
        if a + b - x < d and F(x, a) != F(x, b):
            break
    pa, pb, px = F(a, d), F(b, d), F(x, d)
    if r.random() < .5:
        ans, q, cond = px / pa, "P(B|A)", "P(A)"
        wrong = [px / pb, px, pa * pb, pb, px / (pa + pb - px)]
    else:
        ans, q, cond = px / pb, "P(A|B)", "P(B)"
        wrong = [px / pa, px, pa * pb, pa, px / (pa + pb - px)]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    return dict(type="mc", prompt="두 사건 A, B에 대하여 P(A) = %s, P(B) = %s, P(A∩B) = %s일 때, %s의 값은?" % (fs(pa), fs(pb), fs(px), q),
                choices=ch, answer=an, why="%s = P(A∩B) ÷ %s = %s." % (q, cond, plain(ans)), topic="조건부확률의 뜻", level="하")


def q2(r):
    while True:
        m1, m2, f1, f2 = [r.randint(4, 30) for _ in range(4)]
        if len({m1, m2, f1, f2}) == 4:
            break
    ctx = r.choice([("통학 방법", "버스", "도보"), ("동아리", "과학반", "독서반"), ("방과후 수업", "수학", "영어")])
    col = r.choice([0, 1])
    tgt = r.choice(["여학생", "남학생"])
    cm, cf = (m1, f1) if col == 0 else (m2, f2)
    num = cf if tgt == "여학생" else cm
    ans = F(num, cm + cf)
    N = m1 + m2 + f1 + f2
    tot_t = (f1 + f2) if tgt == "여학생" else (m1 + m2)
    wrong = [F(num, N), F(num, tot_t), F(cm + cf - num, cm + cf), F(tot_t, N), F(cm + cf, N)]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    prompt = ("다음은 어느 학교 학생 %d명을 대상으로 %s을 조사한 결과이다. 이 학생 중에서 임의로 택한 한 명이 %s을 택한 학생일 때, "
              "이 학생이 %s일 확률은?") % (N, ctx[0], ctx[1 + col], tgt)
    prompt = prompt.replace(ctx[1 + col] + "을 택한", jo(ctx[1 + col], "을", "를") + " 택한").replace(ctx[0] + "을 조사", jo(ctx[0], "을", "를") + " 조사")
    return dict(type="mc", prompt=prompt, table={"head": ["(단위: 명)", ctx[1], ctx[2], "합계"],
                                                 "rows": [["남학생", str(m1), str(m2), str(m1 + m2)], ["여학생", str(f1), str(f2), str(f1 + f2)],
                                                          ["합계", str(m1 + f1), str(m2 + f2), str(N)]]},
                choices=ch, answer=an, why="%s 택한 학생 %d명 중 %s은 %d명이므로 %s." % (jo(ctx[1 + col], "을", "를"), cm + cf, tgt, num, plain(ans)),
                topic="표에서의 조건부확률", level="하")


def q3(r):
    a, b = r.sample(NICE, 2)
    kind = r.randrange(3)
    if kind == 0:
        q, ans = "P(A∪B)", a + b - a * b
        wrong = [a + b, a * b, 1 - a * b, a + b - 2 * a * b, (1 - a) * (1 - b)]
        why = "P(A∩B) = P(A)P(B) = %s이므로 P(A∪B) = %s + %s − %s = %s." % (plain(a * b), plain(a), plain(b), plain(a * b), plain(ans))
    elif kind == 1:
        q, ans = "P(A∩B^(C))", a * (1 - b)
        wrong = [a - b, a * b, (1 - a) * b, 1 - a * b, a + b - a * b]
        why = "A와 B^(C)도 서로 독립이므로 %s × %s = %s." % (plain(a), plain(1 - b), plain(ans))
    else:
        q, ans = "P(A^(C)∩B^(C))", (1 - a) * (1 - b)
        wrong = [1 - a * b, a * b, 1 - a - b + 2 * a * b, a + b - a * b, (1 - a) * b]
        why = "A^(C)와 B^(C)도 서로 독립이므로 %s × %s = %s." % (plain(1 - a), plain(1 - b), plain(ans))
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    return dict(type="mc", prompt="두 사건 A, B가 서로 독립이고 P(A) = %s, P(B) = %s일 때, %s의 값은?" % (fs(a), fs(b), q),
                choices=ch, answer=an, why=why, topic="독립인 사건의 확률", level="하")


def q4(r):
    while True:
        name, ev = r.choice(DIE_EV)
        n = r.choice([3, 4, 5])
        k = r.randint(1, n - 1)
        p = F(len(ev), 6)
        if not (len(ev) == 1 and k > 2):
            break
    ans = comb(n, k) * p ** k * (1 - p) ** (n - k)
    brute = F(sum(1 for t in itertools.product(range(1, 7), repeat=n) if sum(x in ev for x in t) == k), 6 ** n)
    assert brute == ans
    wrong = [p ** k * (1 - p) ** (n - k), comb(n, k) * p ** k, comb(n, k) * p ** (n - k) * (1 - p) ** k, F(k, n), comb(n, k) * p ** k * (1 - p) ** (n - k + 1)]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    return dict(type="mc", prompt="한 개의 주사위를 %d번 던질 때, %s이 정확히 %d번 나올 확률은?" % (n, name, k), choices=ch, answer=an,
                why="한 번 던질 때 %s이 나올 확률은 %s이므로 %dC%d × (%s)^%d × (%s)^%d = %s." % (name, plain(p), n, k, plain(p), k, plain(1 - p), n - k, plain(ans)),
                topic="독립시행의 확률", level="하")


def q5(r):
    n = r.randint(6, 12)
    k = r.randint(2, n - 3)
    kind = r.randrange(3)
    pairs = [(i, j) for i in range(n) for j in range(n) if i != j]       # 0..k-1 이 당첨
    W = lambda t: t < k
    if kind == 0:
        pred, txt = (lambda i, j: W(j)), "B가 당첨 제비를 뽑을 확률은?"
        wrong = [F(k - 1, n - 1), F(k, n - 1), F(k, n) ** 2, F(k * (k - 1), n * (n - 1)), F(n - k, n)]
    elif kind == 1:
        pred, txt = (lambda i, j: W(i) and W(j)), "A와 B가 모두 당첨 제비를 뽑을 확률은?"
        wrong = [F(k, n) ** 2, F(k - 1, n - 1), F(k * (k - 1), n * n), F(k, n) * F(k - 1, n), F(k, n)]
    else:
        pred, txt = (lambda i, j: (not W(i)) and W(j)), "A는 당첨 제비를 뽑지 못하고 B만 당첨 제비를 뽑을 확률은?"
        wrong = [F(n - k, n) * F(k, n), F(n - k, n) * F(k - 1, n - 1), F(k, n - 1), F(k * (n - k), n * n) * 2, F(k, n)]
    ans = F(sum(1 for i, j in pairs if pred(i, j)), len(pairs))
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    prompt = "당첨 제비 %d개를 포함한 %d개의 제비 중에서 A가 먼저 임의로 한 개를 뽑고, 뽑은 제비는 다시 넣지 않고 B가 임의로 한 개를 뽑을 때, %s" % (k, n, txt)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why="확률의 곱셈정리로 A가 뽑는 경우를 나누어 계산하면 %s." % plain(ans),
                topic="확률의 곱셈정리", level="중")


def q6(r):
    while True:
        a = r.choice([30, 40, 60, 70, 75, 25, 80, 20])
        p, q = r.sample([1, 2, 3, 4, 5, 6], 2)
        ans = F(a * p, a * p + (100 - a) * q)
        if ans.denominator > 2:
            break
    wrong = [F(p, p + q), F(a, 100), F(a * p, 10000), F((100 - a) * q, a * p + (100 - a) * q), F(a * p + (100 - a) * q, 10000)]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    prompt = ("어느 공장에서 생산하는 제품의 %d %%는 기계 A에서, 나머지는 기계 B에서 생산되고, 기계 A, B에서 생산된 제품의 불량률은 각각 %d %%, %d %%이다. "
              "이 공장에서 생산된 제품 중 임의로 택한 한 개가 불량품일 때, 이 제품이 기계 A에서 생산된 것일 확률은?") % (a, p, q)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="P(불량) = %s × %s + %s × %s, 구하는 확률 = (%s × %s) ÷ P(불량) = %s." % (plain(F(a, 100)), plain(F(p, 100)), plain(F(100 - a, 100)), plain(F(q, 100)),
                                                                                plain(F(a, 100)), plain(F(p, 100)), plain(ans)),
                topic="조건부확률의 활용", level="중")


def q7(r):
    for _ in range(500):
        N = r.choice([6, 8, 10, 12])
        k = r.randint(2, N - 2)
        defs = [("짝수", lambda x: x % 2 == 0), ("홀수", lambda x: x % 2 == 1), ("3의 배수", lambda x: x % 3 == 0), ("4의 배수", lambda x: x % 4 == 0),
                ("%d 이하의 수" % k, lambda x: x <= k), ("소수", lambda x: x in (2, 3, 5, 7, 11)), ("%d의 약수" % N, lambda x: N % x == 0)]
        ch3 = r.sample(defs, 3)
        S = range(1, N + 1)
        sets = [{x for x in S if f(x)} for _, f in ch3]
        if any(len(s) in (0, N) for s in sets) or len({frozenset(s) for s in sets}) < 3:
            continue
        P = lambda s: F(len(s), N)
        ind = lambda s, t: P(s & t) == P(s) * P(t)
        full = set(S)
        cands = []
        for (i, j) in [(0, 1), (0, 2), (1, 2)]:
            s, t = sets[i], sets[j]
            nm = ["A", "B", "C"]
            comp = r.random() < .3
            if comp:
                s = full - s
                left = nm[i] + "^(C)"
            else:
                left = nm[i]
            word = r.choice(["독립", "종속"])
            truth = ind(s, t) if word == "독립" else not ind(s, t)
            cands.append(("%s와 %s는 서로 %s이다." % (left, nm[j], word), truth))
        if not any(t for _, t in cands):
            continue
        if not any(ind(sets[i], sets[j]) for i, j in [(0, 1), (0, 2), (1, 2)]):
            continue
        break
    else:
        raise AssertionError("q7")
    box, opts, an = bogi_pick(r, cands)
    prompt = ("1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 임의로 한 장을 뽑을 때, 뽑은 카드에 적힌 수가 %s인 사건을 A, %s인 사건을 B, "
              "%s인 사건을 C라 하자. 옳은 것만을 <보기>에서 있는 대로 고른 것은?") % (N, N, ch3[0][0], ch3[1][0], ch3[2][0])
    why = "A = {%s}, B = {%s}, C = {%s}. 두 사건 X, Y는 P(X∩Y) = P(X)P(Y)일 때 독립이다." % tuple(", ".join(map(str, sorted(s))) for s in sets)
    return dict(type="mc", prompt=prompt, box=box, choices=opts, answer=an, why=why, topic="사건의 독립과 종속", level="중")


def q8(r):
    ps = r.sample(NICE, 3)
    kind = r.randrange(3)
    outs = list(itertools.product((0, 1), repeat=3))
    w = lambda o: ps[0] ** o[0] * (1 - ps[0]) ** (1 - o[0]) * ps[1] ** o[1] * (1 - ps[1]) ** (1 - o[1]) * ps[2] ** o[2] * (1 - ps[2]) ** (1 - o[2])
    a, b, c = ps
    if kind == 0:
        txt, ans = "두 사람만 표적을 맞힐 확률은?", sum(w(o) for o in outs if sum(o) == 2)
        wrong = [a * b + b * c + c * a, a * b * c, 1 - a * b * c, a * b * (1 - c), sum(w(o) for o in outs if sum(o) >= 2)]
    elif kind == 1:
        txt, ans = "적어도 한 사람이 표적을 맞힐 확률은?", sum(w(o) for o in outs if sum(o) >= 1)
        wrong = [1 - a * b * c, (1 - a) * (1 - b) * (1 - c), a * b * c, sum(w(o) for o in outs if sum(o) == 1), a + b + c - a * b * c]
    else:
        txt, ans = "한 사람만 표적을 맞힐 확률은?", sum(w(o) for o in outs if sum(o) == 1)
        wrong = [a * (1 - b) * (1 - c), a + b + c - 2 * (a * b + b * c + c * a), 1 - (1 - a) * (1 - b) * (1 - c), a * b * c, (1 - a) * (1 - b) * (1 - c)]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    prompt = ("세 사람 A, B, C가 어떤 표적을 맞힐 확률이 각각 %s, %s, %s이다. 세 사람이 각각 한 번씩 이 표적을 향해 쏠 때, %s "
              "(단, 세 사람이 표적을 맞히는 사건은 서로 독립이다.)") % (fs(a), fs(b), fs(c), txt)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why="맞히는 사람에 따라 경우를 나누어 독립인 사건의 확률을 곱해 더하면 %s." % plain(ans),
                topic="독립인 사건의 확률의 활용", level="중")


def q9(r):
    while True:
        w, b, c = r.randint(2, 6), r.randint(2, 6), r.randint(1, 3)
        if w != b:
            break
    balls = ["W"] * w + ["B"] * b
    num = den = F(0)
    ask = r.choice(["W", "B"])
    for x in balls:
        p1 = F(1, len(balls))
        bag = balls + [x] * c
        p2 = F(bag.count("W"), len(bag))
        den += p1 * p2
        if x == ask:
            num += p1 * p2
    ans = num / den
    T = w + b + c
    if ask == "W":
        assert ans == F(w + c, T)
        txt = "흰 공"
        wrong = [F(w, w + b), F(w, T), F(w + c, w + b), F(w + c, w + b + 2 * c), F(b, T)]
    else:
        assert ans == F(b, T)
        txt = "검은 공"
        wrong = [F(b, w + b), F(b + c, T), F(w + c, T), F(b, w + b + 2 * c), F(w, T)]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    prompt = ("흰 공 %d개와 검은 공 %d개가 들어 있는 주머니에서 임의로 한 개의 공을 꺼내어 색을 확인한 후, 꺼낸 공을 다시 넣고 꺼낸 공과 같은 색의 공 %d개를 더 넣는다. "
              "다시 이 주머니에서 임의로 한 개의 공을 꺼낼 때, 두 번째로 꺼낸 공이 흰 공이었다. 이때 첫 번째로 꺼낸 공이 %s이었을 확률은?") % (w, b, c, txt)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="P(두 번째 흰 공) = %s, 그중 첫 번째가 %s인 경우 %s → %s." % (plain(den), txt, plain(num), plain(ans)), topic="곱셈정리와 조건부확률", level="중상")


def q10(r):
    while True:
        cond = r.choice([("3의 배수", {3, 6}), ("4 이상", {4, 5, 6}), ("2 이하", {1, 2}), ("소수", {2, 3, 5}), ("6의 약수", {1, 2, 3, 6})])
        wa, ba, wb, bb = r.randint(2, 5), r.randint(1, 4), r.randint(2, 5), r.randint(1, 4)
        if (wa, ba) == (wb, bb):
            continue
        pA = F(len(cond[1]), 6)
        ea = F(comb(wa, 2), comb(wa + ba, 2)); eb = F(comb(wb, 2), comb(wb + bb, 2))
        # 전수 조사: 주사위 눈 × 두 공 조합
        num = den = F(0)
        for d in range(1, 7):
            bag = ["W"] * wa + ["B"] * ba if d in cond[1] else ["W"] * wb + ["B"] * bb
            for c2 in itertools.combinations(range(len(bag)), 2):
                pr = F(1, 6) * F(1, comb(len(bag), 2))
                if all(bag[i] == "W" for i in c2):
                    den += pr
                    if d in cond[1]:
                        num += pr
        ans = num / den
        assert ans == pA * ea / (pA * ea + (1 - pA) * eb)
        if 0 < ans < 1 and ans.denominator > 2 and ans != pA:
            break
    wrong = [ea / (ea + eb), pA * ea, pA, den, pA * ea / (ea + eb)]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    prompt = ("주머니 A에는 흰 공 %d개와 검은 공 %d개, 주머니 B에는 흰 공 %d개와 검은 공 %d개가 들어 있다. 한 개의 주사위를 던져 %s의 눈이 나오면 주머니 A에서, "
              "그 외의 눈이 나오면 주머니 B에서 임의로 2개의 공을 동시에 꺼낸다. 꺼낸 2개의 공이 모두 흰 공일 때, 이 공이 주머니 A에서 꺼낸 것일 확률은?") % (wa, ba, wb, bb, cond[0])
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="P(모두 흰 공) = %s × %s + %s × %s = %s, 구하는 확률 = %s ÷ %s = %s." % (plain(pA), plain(ea), plain(1 - pA), plain(eb), plain(den), plain(num), plain(den), plain(ans)),
                topic="조건부확률(수능형)", level="상")


def q11(r):
    t = r.choice([3, 3, 4])
    g = r.randint(t + 1, 2 * t - 1)
    p = r.choice([F(1, 2), F(1, 3), F(2, 3), F(2, 5), F(3, 5), F(1, 4), F(3, 4)])
    # 전수 조사: 2t-1 경기를 모두 한다고 보고, A가 t승에 처음 도달한 경기 번호
    def pred(seq):
        c = 0
        for i, s in enumerate(seq):
            c += s
            if c == t:
                return i + 1 == g and (i + 1 - c) < t
            if i + 1 - c == t:
                return False
        return False
    ans = binom_brute(2 * t - 1, p, pred)
    q = 1 - p
    assert ans == comb(g - 1, t - 1) * p ** t * q ** (g - t)
    wrong = [comb(g, t) * p ** t * q ** (g - t), comb(g - 1, t - 1) * p ** (t - 1) * q ** (g - t), p ** t * q ** (g - t), comb(g - 1, t) * p ** t * q ** (g - t),
             comb(g, t) * p ** t * q ** (g - t) * 2]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    prompt = ("A, B 두 사람이 경기를 하는데, 한 번의 경기에서 A가 이길 확률은 %s이고 비기는 경우는 없다. 먼저 %d번 이긴 사람이 우승하고 경기를 끝낼 때, "
              "%d번째 경기에서 A가 우승할 확률은? (단, 각 경기의 결과는 서로 독립이다.)") % (fs(p), t, g)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%d번째 경기는 A가 이기고, 그 전 %d경기에서 A가 %d번 이겨야 한다: %dC%d × (%s)^%d × (%s)^%d = %s." % (g, g - 1, t - 1, g - 1, t - 1, plain(p), t, plain(q), g - t, plain(ans)),
                topic="독립시행의 확률(수능형)", level="상")


def q12(r):
    conds = [("a × b × c가 짝수", lambda a, b, c: a * b * c % 2 == 0), ("a + b + c가 짝수", lambda a, b, c: (a + b + c) % 2 == 0),
             ("a < b < c", lambda a, b, c: a < b < c), ("a + b + c = 10", lambda a, b, c: a + b + c == 10), ("a + b + c = 8", lambda a, b, c: a + b + c == 8),
             ("a + b + c = 12", lambda a, b, c: a + b + c == 12), ("a, b, c가 모두 서로 다른 수", lambda a, b, c: len({a, b, c}) == 3),
             ("a × b × c가 3의 배수", lambda a, b, c: a * b * c % 3 == 0)]
    evs = [("a가 홀수", lambda a, b, c: a % 2 == 1), ("a = 1", lambda a, b, c: a == 1), ("c = 6", lambda a, b, c: c == 6), ("a + b = 7", lambda a, b, c: a + b == 7),
           ("a, b, c 중 6이 있는 것", lambda a, b, c: 6 in (a, b, c)), ("a = b", lambda a, b, c: a == b), ("a < c", lambda a, b, c: a < c)]
    T = list(itertools.product(range(1, 7), repeat=3))
    while True:
        cn, cf = r.choice(conds)
        en, ef = r.choice(evs)
        C = [t for t in T if cf(*t)]
        E = [t for t in C if ef(*t)]
        if not C or not E or len(E) == len(C):
            continue
        ans = F(len(E), len(C))
        pE = F(sum(1 for t in T if ef(*t)), 216)
        if ans == pE or ans.denominator <= 2:
            continue
        break
    wrong = [pE, F(len(E), 216), F(len(C) - len(E), len(C)), F(len(E), len(C) + 6), F(len(E) + 1, len(C)), F(len(C), 216)]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    tail = "때" if en.endswith("을") else "일 때"
    prompt = ("한 개의 주사위를 세 번 던질 때 나오는 눈의 수를 차례로 a, b, c라 하자. %s일 때, %s %s확률은?") % (cn, en, "" if False else "")
    prompt = "한 개의 주사위를 세 번 던질 때 나오는 눈의 수를 차례로 a, b, c라 하자. %s일 때, %s 확률은?" % (cn, en.replace("있는 것", "있을") if en.endswith("것") else en + "일")
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%s인 (a, b, c)는 %d가지, 그중 %s %d가지이므로 %s." % (cn, len(C), en + ("은" if en.endswith("것") else "인 것은"), len(E), plain(ans)), topic="조건부확률(수능형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a, b = r.sample(NICE, 2)
        u, v = a + b - a * b, a * (1 - b)
        if u < 1:
            break
    assert u - v == b and v / (1 - (u - v)) == a
    return dict(type="short", prompt="두 사건 A, B가 서로 독립이고 P(A∪B) = %s, P(A∩B^(C)) = %s일 때, P(A)의 값을 구하시오." % (fs(u), fs(v)),
                answer=plain(a), accept=[fs(a)] + ([("%g" % float(a))] if a.denominator in (2, 4, 5) else []), why="P(B) = P(A∪B) − P(A∩B^(C)) = %s, P(A∩B^(C)) = P(A)(1 − P(B))에서 P(A) = %s." % (plain(b), plain(a)),
                topic="독립인 사건의 확률", level="중")


def s14(r):
    while True:
        a, b, c = r.randint(4, 20), r.randint(4, 30), r.randint(4, 30)
        if (b * c) % a == 0 and 2 <= b * c // a <= 40 and a != b and b != c:
            x = b * c // a
            break
    sols = []
    for y in range(1, 200):
        N = a + b + c + y
        if F(a, N) == F(a + b, N) * F(a + c, N):
            sols.append(y)
    assert sols == [x]
    ctx = r.choice([("체험 학습 장소", "박물관", "과학관"), ("수학여행 지역", "제주", "경주"), ("진로 희망", "이공계", "인문계")])
    prompt = ("어느 학교 학생들을 대상으로 %s 선호도를 조사한 결과가 다음과 같다. 이 학생 중에서 임의로 한 명을 택할 때, 남학생인 사건과 %s을 선호하는 학생인 사건이 "
              "서로 독립이다. x의 값을 구하시오. (풀이 과정을 쓰시오.)") % (ctx[0], ctx[1])
    prompt = prompt.replace(ctx[1] + "을 선호", jo(ctx[1], "을", "를") + " 선호")
    N = "%d + x" % (a + b + c)
    return dict(type="essay", prompt=prompt, h=48,
                table={"head": ["(단위: 명)", ctx[1], ctx[2]], "rows": [["남학생", str(a), str(b)], ["여학생", str(c), "x"]]},
                answer=str(x),
                model="전체 학생 수는 %s. P(남) = %d/(%s), P(%s) = %d/(%s), P(남∩%s) = %d/(%s). 독립이므로 P(남∩%s) = P(남)P(%s)에서 %d(%s) = %d × %d, %dx = %d, x = %d."
                      % (N, a + b, N, ctx[1], a + c, N, ctx[1], a, N, ctx[1], ctx[1], a, N, a + b, a + c, a, b * c, x),
                keyPoints=["P(남), P(%s), P(남∩%s)를 x로 나타냄" % (ctx[1], ctx[1]), "%d(%s) = %d × %d" % (a, N, a + b, a + c), "x = %d" % x],
                rubric=[{"text": "P(남), P(%s), P(남∩%s)%s x에 대한 식으로 나타냄" % (ctx[1], ctx[1], "을" if ctx[1] == "박물관" else "를"), "points": 3},
                        {"text": "독립 조건 P(남∩%s) = P(남)P(%s)에서 식을 세움: %d(%s) = %d × %d" % (ctx[1], ctx[1], a, N, a + b, a + c), "points": 3},
                        {"text": "x = %d" % x, "points": 2}],
                topic="독립의 조건으로 미지수 구하기", level="중상")


def s15(r):
    while True:
        d, p, q = r.choice([5, 10, 20, 25, 4, 2]), r.choice([80, 90, 95, 96, 98]), r.choice([2, 4, 5, 10, 20])
        A = F(d, 100) * F(p, 100)
        B = F(100 - d, 100) * F(q, 100)
        pos = A + B
        ans2 = A / pos
        if ans2.denominator > 2 and pos.denominator <= 2000:
            break
    prompt = ("어느 질병에 대한 검사법이 있다. 이 질병에 걸린 사람이 검사를 받으면 %d %%의 확률로 양성 판정을 받고, 이 질병에 걸리지 않은 사람이 검사를 받으면 %d %%의 확률로 양성 판정을 받는다. "
              "어느 지역 사람의 %d %%가 이 질병에 걸려 있을 때, 이 지역 사람 중에서 임의로 택한 한 명이 검사를 받는다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 이 사람이 양성 판정을 받을 확률을 구하시오.\n(2) 이 사람이 양성 판정을 받았을 때, 실제로 이 질병에 걸려 있을 확률을 구하시오.") % (p, q, d)
    return dict(type="essay", prompt=prompt, h=60, answer="(1) %s (2) %s" % (plain(pos), plain(ans2)),
                model="질병에 걸린 사건을 D, 양성 판정 사건을 E라 하자. (1) P(E) = P(D∩E) + P(D^(C)∩E) = %s × %s + %s × %s = %s + %s = %s. (2) P(D|E) = %s ÷ %s = %s."
                      % (plain(F(d, 100)), plain(F(p, 100)), plain(F(100 - d, 100)), plain(F(q, 100)), plain(A), plain(B), plain(pos), plain(A), plain(pos), plain(ans2)),
                keyPoints=["P(D∩E) = %s, P(D^(C)∩E) = %s" % (plain(A), plain(B)), "(1) %s" % plain(pos), "(2) %s" % plain(ans2)],
                rubric=[{"text": "곱셈정리로 구함: P(D∩E) = %s, P(D^(C)∩E) = %s" % (plain(A), plain(B)), "points": 3},
                        {"text": "(1) P(E) = %s" % plain(pos), "points": 2},
                        {"text": "(2) P(D|E) = P(D∩E) ÷ P(E) 로 식을 세움", "points": 2},
                        {"text": "(2) %s" % plain(ans2), "points": 3}],
                topic="조건부확률의 활용(검사)", level="상")


def s16(r):
    while True:
        name, ev = r.choice(DIE_EV[:5])
        p = F(len(ev), 6)
        n = r.randint(4, 6)
        a = r.randint(1, 3)
        k = r.randint(1, n - 1)
        c = a * k - (n - k)
        if c != 0:
            break
    ks = [j for j in range(n + 1) if a * j - (n - j) == c]
    assert ks == [k]
    pos = lambda seq: sum(a if s else -1 for s in seq)
    P1 = binom_brute(n, p, lambda s: pos(s) == c)
    both = binom_brute(n, p, lambda s: pos(s) == c and s[0] == 1)
    ans1, ans2 = P1, both / P1
    assert ans1 == comb(n, k) * p ** k * (1 - p) ** (n - k) and ans2 == F(k, n)
    prompt = ("수직선의 원점에 점 P가 있다. 한 개의 주사위를 던져 %s이 나오면 점 P를 양의 방향으로 %d만큼, 그 외의 눈이 나오면 음의 방향으로 1만큼 이동시킨다. "
              "주사위를 %d번 던질 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 점 P의 좌표가 %d일 확률을 구하시오.\n"
              "(2) 점 P의 좌표가 %d일 때, 첫 번째 던진 주사위에서 %s이 나왔을 확률을 구하시오.") % (name, a, n, c, c, name)
    first = p * comb(n - 1, k - 1) * p ** (k - 1) * (1 - p) ** (n - k)
    assert first == both
    return dict(type="essay", prompt=prompt, h=72, answer="(1) %s (2) %s" % (plain(ans1), plain(ans2)),
                model=("%s이 나오는 횟수를 x라 하면 %s − (%d − x) = %d에서 x = %d. (1) %dC%d × (%s)^%d × (%s)^%d = %s. "
                       "(2) 첫 번째에 %s이 나오고 좌표가 %d일 확률은 %s × %dC%d × (%s)^%d × (%s)^%d = %s이므로 구하는 확률은 %s ÷ %s = %s.")
                      % (name, "x" if a == 1 else "%dx" % a, n, c, k, n, k, plain(p), k, plain(1 - p), n - k, plain(ans1), name, c, plain(p), n - 1, k - 1, plain(p), k - 1, plain(1 - p), n - k,
                         plain(first), plain(first), plain(ans1), plain(ans2)),
                keyPoints=["%s이 나오는 횟수 %d번" % (name, k), "(1) %s" % plain(ans1), "첫 번째에 나오고 좌표가 %d일 확률 %s" % (c, plain(first)), "(2) %s" % plain(ans2)],
                rubric=[{"text": "%s이 나오는 횟수 x에 대한 식을 세워 x = %d" % (name, k), "points": 3},
                        {"text": "(1) 독립시행의 확률로 %s" % plain(ans1), "points": 4},
                        {"text": "(2) 첫 번째에 %s이 나오고 좌표가 %d일 확률 %s" % (name, c, plain(first)), "points": 4},
                        {"text": "(2) 조건부확률 %s" % plain(ans2), "points": 3}],
                topic="독립시행과 조건부확률", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
