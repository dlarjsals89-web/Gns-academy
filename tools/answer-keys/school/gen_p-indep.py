#!/usr/bin/env python3
"""확통-06 사건의 독립과 독립시행 (p-indep) — ③ 응용·심화 학교 시험형 20회 (2층 확통팀, 2026-12-22).
범위(2022 개정 확률과 통계): 사건의 독립과 종속(판정, 독립인 사건의 확률 계산), 독립시행의 확률 ₙCᵣ p^r (1 − p)^(n−r).
선수 단원(확률의 덧셈정리·여사건·조건부확률·곱셈정리)은 써도 된다. 이산확률분포(확률변수·이항분포·평균·분산)는 내지 않는다.
모든 정답은 표본공간 전수 조사(Fraction)로 구하고 공식으로 다시 assert."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pst_lib import *

META = dict(unit="p-indep", tag="확통-06", title="사건의 독립과 독립시행", grade="확률과 통계")
NICE = [F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(3, 5), F(4, 5)]
DIE_EV = [("3의 배수의 눈", {3, 6}), ("6의 약수의 눈", {1, 2, 3, 6}), ("4 이상의 눈", {4, 5, 6}), ("소수의 눈", {2, 3, 5}), ("5 이상의 눈", {5, 6}), ("1의 눈", {1}),
          ("짝수의 눈", {2, 4, 6}), ("2 이하의 눈", {1, 2})]


def trials(n, p, pred):
    """성공 확률 p 인 독립시행 n번의 성공(1)/실패(0) 열을 모두 세어 pred(열) 의 확률"""
    tot = F(0)
    for seq in itertools.product((0, 1), repeat=n):
        w = F(1)
        for s in seq:
            w *= p if s else 1 - p
        if pred(seq):
            tot += w
    return tot


def bp(n, p, k):
    return comb(n, k) * p ** k * (1 - p) ** (n - k)


def bform(n, p, k):
    """₅C₂ × (1/3)^2 × (2/3)^3"""
    parts = [nC(n, k)]
    if k:
        parts.append(pw(p, k))
    if n - k:
        parts.append(pw(1 - p, n - k))
    return " × ".join(parts)


def pmc(r, ans, wrong):
    return mcq(r, ans, wrong, lo=0, hi=1)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        a, b = r.sample(NICE, 2)
        kind = r.choice(["교", "합", "A만", "둘다아님"])
        if kind == "교":
            q, ans = "P(A∩B)", a * b; wrong = [a + b, a + b - a * b, a * (1 - b), abs(a - b), (1 - a) * (1 - b)]
            why = "독립이므로 P(A∩B) = P(A)P(B) = %s × %s = %s." % (plain(a), plain(b), plain(ans))
        elif kind == "합":
            q, ans = "P(A∪B)", a + b - a * b; wrong = [a + b, a * b, 1 - a * b, a + b - 2 * a * b, (1 - a) * (1 - b)]
            why = "P(A∩B) = %s × %s = %s이므로 P(A∪B) = %s + %s − %s = %s." % (plain(a), plain(b), plain(a * b), plain(a), plain(b), plain(a * b), plain(ans))
        elif kind == "A만":
            q, ans = "P(A∩B^(C))", a * (1 - b); wrong = [a * b, (1 - a) * b, abs(a - b), 1 - a * b, a + b - a * b]
            why = "A와 B^(C)도 서로 독립이므로 %s × %s = %s." % (plain(a), plain(1 - b), plain(ans))
        else:
            q, ans = "P(A^(C)∩B^(C))", (1 - a) * (1 - b); wrong = [1 - a * b, a * b, a + b - a * b, (1 - a) * b, a * (1 - b)]
            why = "A^(C)와 B^(C)도 서로 독립이므로 %s × %s = %s." % (plain(1 - a), plain(1 - b), plain(ans))
        if 0 < ans < 1:
            break
    ch, an = pmc(r, ans, wrong)
    return dict(type="mc", prompt="두 사건 A, B가 서로 독립이고 P(A) = %s, P(B) = %s일 때, %s의 값은?" % (fs(a), fs(b), q), choices=ch, answer=an, why=why,
                topic="독립인 사건의 확률", level="하")


def q2(r):
    while True:
        a, b = r.sample(NICE, 2)
        kind = r.choice(["A|B", "Ac|B", "B|Ac", "합여"])
        if kind == "A|B":
            q, ans = "P(A|B)", a; chk = (a * b) / b
            why = "독립이면 P(A|B) = P(A) = %s." % plain(a); wrong = [a * b, b, 1 - a, a / b if a < b else b / a, a + b - a * b]
        elif kind == "Ac|B":
            q, ans = "P(A^(C)|B)", 1 - a; chk = ((1 - a) * b) / b
            why = "A^(C)와 B도 독립이므로 P(A^(C)|B) = P(A^(C)) = 1 − %s = %s." % (plain(a), plain(ans)); wrong = [a, (1 - a) * b, 1 - b, b, 1 - a * b]
        elif kind == "B|Ac":
            q, ans = "P(B|A^(C))", b; chk = ((1 - a) * b) / (1 - a)
            why = "A^(C)와 B도 독립이므로 P(B|A^(C)) = P(B) = %s." % plain(b); wrong = [a, (1 - a) * b, 1 - b, 1 - a, a * b]
        else:
            q, ans = "P(A∪B^(C))", 1 - (1 - a) * b; chk = a + (1 - b) - a * (1 - b)
            why = "P(A∪B^(C)) = 1 − P(A^(C)∩B) = 1 − %s × %s = %s." % (plain(1 - a), plain(b), plain(ans)); wrong = [a + 1 - b, a * (1 - b), (1 - a) * b, a + b - a * b, 1 - a * b]
        assert chk == ans
        if 0 < ans < 1 and ans not in (a, b) or kind in ("A|B", "B|Ac"):
            break
    ch, an = pmc(r, ans, wrong)
    return dict(type="mc", prompt="두 사건 A, B가 서로 독립이고 P(A) = %s, P(B) = %s일 때, %s의 값은?" % (fs(a), fs(b), q), choices=ch, answer=an, why=why,
                topic="독립과 조건부확률", level="하")


def q3(r):
    n = r.randint(3, 6)
    k = r.randint(1, n - 1)
    p = F(1, 2)
    ans = F(sum(1 for t in itertools.product("HT", repeat=n) if t.count("H") == k), 2 ** n)
    assert ans == bp(n, p, k)
    side = r.choice(["앞면", "뒷면"])
    wrong = [F(k, n), F(1, 2 ** n), F(comb(n, k), 2 ** (n - 1)), F(comb(n, k - 1), 2 ** n), F(comb(n, k) + 1, 2 ** n), F(1, 2 ** k), F(comb(n - 1, k), 2 ** n)]
    ch, an = pmc(r, ans, wrong)
    return dict(type="mc", prompt="한 개의 동전을 %d번 던질 때, %s이 정확히 %d번 나올 확률은?" % (n, side, k), choices=ch, answer=an,
                why="%s = [[%d/%d]] = %s." % (bform(n, p, k), comb(n, k), 2 ** n, plain(ans)), topic="독립시행의 확률(동전)", level="하")


def q4(r):
    while True:
        name, ev = r.choice(DIE_EV)
        n = r.choice([3, 4, 5])
        k = r.randint(1, n - 1)
        p = F(len(ev), 6)
        if p != F(1, 2) and not (len(ev) == 1 and k > 2):
            break
    ans = F(sum(1 for t in itertools.product(range(1, 7), repeat=n) if sum(x in ev for x in t) == k), 6 ** n)
    assert ans == bp(n, p, k)
    wrong = [p ** k * (1 - p) ** (n - k), comb(n, k) * p ** k, bp(n, 1 - p, k), F(k, n), comb(n, k) * p ** k * (1 - p) ** (n - k + 1), bp(n, p, k - 1), bp(n, p, k + 1) if k + 1 <= n else p]
    ch, an = pmc(r, ans, wrong)
    return dict(type="mc", prompt="한 개의 주사위를 %d번 던질 때, %s이 정확히 %d번 나올 확률은?" % (n, name, k), choices=ch, answer=an,
                why="한 번 던질 때 %s이 나올 확률은 %s이므로 %s = %s." % (name, plain(p), bform(n, p, k), plain(ans)), topic="독립시행의 확률(주사위)", level="하")


def q5(r):
    for _ in range(2000):
        N = r.choice([6, 8, 10, 12, 20])
        k = r.randint(2, N - 2)
        defs = [("짝수", lambda x: x % 2 == 0), ("홀수", lambda x: x % 2 == 1), ("3의 배수", lambda x: x % 3 == 0), ("4의 배수", lambda x: x % 4 == 0),
                ("%d 이하의 수" % k, lambda x: x <= k), ("소수", lambda x: x in (2, 3, 5, 7, 11, 13, 17, 19)), ("%d의 약수" % N, lambda x: N % x == 0),
                ("5의 배수", lambda x: x % 5 == 0), ("%d 이상의 수" % k, lambda x: x >= k)]
        ch3 = r.sample(defs, 3)
        S = range(1, N + 1)
        sets = [{x for x in S if f(x)} for _, f in ch3]
        if any(len(s) in (0, N) for s in sets) or len({frozenset(s) for s in sets}) < 3:
            continue
        P = lambda s: F(len(s), N)
        ind = lambda s, t: P(s & t) == P(s) * P(t)
        nm_ = ["A", "B", "C"]
        cands = []
        for (i, j) in [(0, 1), (0, 2), (1, 2)]:
            word = r.choice(["독립", "종속"])
            cands.append(("%s %s는 서로 %s이다." % (jo(nm_[i], "과", "와"), nm_[j], word), ind(sets[i], sets[j]) == (word == "독립")))
        inds = sum(ind(sets[i], sets[j]) for i, j in [(0, 1), (0, 2), (1, 2)])
        if any(t for _, t in cands) and 1 <= inds <= 2:
            break
    else:
        raise AssertionError("q5")
    box, opts, an, key = bogi(r, cands)
    obj = r.choice(["카드", "공"])
    prompt = ("1부터 %d까지의 자연수가 하나씩 적힌 %d%s 중에서 임의로 하나를 뽑을 때, 뽑힌 %s에 적힌 수가 %s인 사건을 A, %s인 사건을 B, "
              "%s인 사건을 C라 하자. 옳은 것만을 <보기>에서 있는 대로 고른 것은?") % (N, N, "장의 카드" if obj == "카드" else "개의 공", obj, ch3[0][0], ch3[1][0], ch3[2][0])
    det = []
    for (i, j) in [(0, 1), (0, 2), (1, 2)]:
        s_, t_ = sets[i], sets[j]
        det.append("P(%s∩%s) = %s, P(%s)P(%s) = %s → %s" % (nm_[i], nm_[j], plain(P(s_ & t_)), nm_[i], nm_[j], plain(P(s_) * P(t_)), "독립" if ind(s_, t_) else "종속"))
    return dict(type="mc", prompt=prompt, box=box, choices=opts, answer=an, why="; ".join(det) + ". 옳은 것: %s." % key, topic="사건의 독립과 종속의 판정", level="중")


def q6(r):
    while True:
        a, b = r.sample(NICE, 2)
        kind = r.choice(["합", "둘다아님", "A만"])
        if kind == "합":
            g_, gv = "P(A∪B)", a + b - a * b
            sols = [x for x in NICE + [F(1, 6), F(5, 6), F(1, 8), F(3, 8), F(5, 8), F(7, 8)] if a + x - a * x == gv]
            why = "P(A∪B) = P(A) + P(B) − P(A)P(B)에서 %s = %s + %sP(B), P(B) = %s." % (plain(gv), plain(a), plain(1 - a), plain(b))
        elif kind == "둘다아님":
            g_, gv = "P(A^(C)∩B^(C))", (1 - a) * (1 - b)
            sols = [x for x in NICE + [F(1, 6), F(5, 6)] if (1 - a) * (1 - x) == gv]
            why = "A^(C), B^(C)도 독립이므로 %s × P(B^(C)) = %s, P(B^(C)) = %s, P(B) = %s." % (plain(1 - a), plain(gv), plain(1 - b), plain(b))
        else:
            g_, gv = "P(A∩B^(C))", a * (1 - b)
            sols = [x for x in NICE + [F(1, 6), F(5, 6)] if a * (1 - x) == gv]
            why = "A, B^(C)도 독립이므로 %s × P(B^(C)) = %s, P(B^(C)) = %s, P(B) = %s." % (plain(a), plain(gv), plain(1 - b), plain(b))
        if sols == [b] and 0 < gv < 1:
            break
    wrong = [1 - b, gv - a if gv > a else a - gv, gv / a if gv < a else a / gv, a * b, gv * a, F(1, 2) if b != F(1, 2) else F(1, 3)]
    ch, an = pmc(r, b, wrong)
    return dict(type="mc", prompt="두 사건 A, B가 서로 독립이고 P(A) = %s, %s = %s일 때, P(B)의 값은?" % (fs(a), g_, fs(gv)), choices=ch, answer=an, why=why,
                topic="독립 조건으로 확률 구하기", level="중")


def q7(r):
    k3 = r.random() < 0.6
    ps = r.sample(NICE, 3 if k3 else 2)
    n = len(ps)
    outs = list(itertools.product((0, 1), repeat=n))

    def w(o):
        v = F(1)
        for pi, oi in zip(ps, o):
            v *= pi if oi else 1 - pi
        return v
    ctx = r.choice([("표적을 맞힐", "표적을 향해 한 번씩 쏠", "표적을 맞힐", "맞히는"), ("어떤 시험에 합격할", "이 시험에 응시할", "합격할", "합격하는"), ("자유투를 성공할", "자유투를 한 번씩 던질", "성공할", "성공하는")])
    kinds = ["한명만", "적어도", "모두아님"] + (["두명만"] if k3 else [])
    kind = r.choice(kinds)
    cnt = {"한명만": lambda o: sum(o) == 1, "두명만": lambda o: sum(o) == 2, "적어도": lambda o: sum(o) >= 1, "모두아님": lambda o: sum(o) == 0}[kind]
    ans = sum(w(o) for o in outs if cnt(o))
    prod_all, none = w((1,) * n), w((0,) * n)
    if kind == "적어도":
        assert ans == 1 - none
        why = "아무도 %s 못할 확률 %s을(를) 1에서 빼면 %s." % (ctx[2].replace("할", "하지").replace("맞힐", "맞히지"), plain(none), plain(ans))
        why = "모두 실패할 확률은 %s = %s이므로 1 − %s = %s." % (" × ".join(plain(1 - p) for p in ps), plain(none), plain(none), plain(ans))
    elif kind == "모두아님":
        why = "각각 실패할 확률을 곱하면 %s = %s." % (" × ".join(plain(1 - p) for p in ps), plain(ans))
    else:
        terms = " + ".join(" × ".join(plain(pi if oi else 1 - pi) for pi, oi in zip(ps, o)) for o in outs if cnt(o))
        why = "%s 사람에 따라 경우를 나누어 독립인 사건의 확률을 곱해 더하면 %s = %s." % (ctx[3], terms, plain(ans))
    who = "세 사람 A, B, C" if k3 else "두 사람 A, B"
    txt = {"한명만": "한 사람만 %s 확률은?", "두명만": "두 사람만 %s 확률은?", "적어도": "적어도 한 사람이 %s 확률은?", "모두아님": "아무도 %s 수 없을 확률은?"}[kind]
    txt = txt % ctx[2] if kind != "모두아님" else {"표적을 맞힐": "아무도 표적을 맞히지 못할 확률은?", "합격할": "아무도 합격하지 못할 확률은?", "성공할": "아무도 성공하지 못할 확률은?"}[ctx[2]]
    wrong = [prod_all, none, 1 - prod_all, 1 - none, sum(ps) / n, sum(w(o) for o in outs if sum(o) == 1), sum(w(o) for o in outs if sum(o) >= 2), ps[0] * (1 - ps[1])]
    ch, an = pmc(r, ans, wrong)
    prompt = "%s가 %s 확률이 각각 %s이다. %s 각각 %s 때, %s (단, 각 사람이 %s 사건은 서로 독립이다.)" % (
        who, ctx[0], ", ".join(fs(p) for p in ps), "세 사람이" if k3 else "두 사람이", ctx[1], txt, ctx[3])
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="독립인 사건의 확률의 활용", level="중")


def q8(r):
    while True:
        p = r.choice([F(1, 2), F(1, 3), F(2, 3), F(3, 4), F(1, 4), F(4, 5), F(3, 5), F(2, 5)])
        n = r.randint(3, 5)
        kind = r.choice(["이상", "이하", "적어도1"])
        ctx = r.choice([("어느 농구 선수가 자유투를 한 번 던져 성공할 확률은 %s이다. 이 선수가 자유투를 %d번 던질 때,", "성공할"),
                        ("어느 양궁 선수가 화살을 한 번 쏘아 10점 과녁을 맞힐 확률은 %s이다. 이 선수가 화살을 %d번 쏠 때,", "10점 과녁을 맞힐"),
                        ("어느 씨앗 한 개를 심어 싹이 틀 확률은 %s이다. 이 씨앗 %d개를 심을 때,", "싹이 틀")])
        if kind == "이상":
            k = n - 1
            ans = trials(n, p, lambda s: sum(s) >= k); form = bp(n, p, n - 1) + bp(n, p, n)
            txt = "%d번 이상 %s 확률은?" % (k, ctx[1])
            why = "%d번: %s = %s, %d번: %s = %s. 합은 %s." % (k, bform(n, p, k), plain(bp(n, p, k)), n, pw(p, n), plain(bp(n, p, n)), plain(form))
        elif kind == "이하":
            ans = trials(n, p, lambda s: sum(s) <= 1); form = bp(n, p, 0) + bp(n, p, 1)
            txt = "%s 횟수가 1번 이하일 확률은?" % ctx[1].replace("할", "하는").replace("맞힐", "맞히는").replace("틀", "트는")
            why = "0번: %s = %s, 1번: %s = %s. 합은 %s." % (pw(1 - p, n), plain(bp(n, p, 0)), bform(n, p, 1), plain(bp(n, p, 1)), plain(form))
        else:
            ans = trials(n, p, lambda s: sum(s) >= 1); form = 1 - (1 - p) ** n
            txt = "적어도 한 번 %s 확률은?" % ctx[1]
            why = "한 번도 일어나지 않을 확률 %s = %s을 1에서 빼면 %s." % (pw(1 - p, n), plain((1 - p) ** n), plain(form))
            why = why.replace("%s을 1에서" % plain((1 - p) ** n), jo(plain((1 - p) ** n), "을", "를") + " 1에서")
        assert ans == form
        if 0 < ans < 1:
            break
    if "씨앗" in ctx[0]:
        txt = txt.replace("번 이상", "개 이상").replace("횟수가 1번 이하일", "씨앗이 1개 이하일").replace("적어도 한 번 싹이 틀", "적어도 한 개가 싹이 틀")
    wrong = [bp(n, p, n - 1), bp(n, p, n), 1 - ans, bp(n, p, 1), bp(n, p, 0), p ** (n - 1), 1 - p ** n, (1 - p) ** n, n * p * (1 - p) ** (n - 1) + p ** n]
    ch, an = pmc(r, ans, wrong)
    return dict(type="mc", prompt=(ctx[0] % (fs(p), n)) + " " + txt + " (단, 각 시행은 서로 독립이다.)", choices=ch, answer=an, why=why, topic="독립시행의 확률(~ 이상)", level="중")


def q9(r):
    while True:
        a, b, c = r.randint(4, 24), r.randint(4, 30), r.randint(4, 30)
        if (b * c) % a == 0 and 2 <= b * c // a <= 45 and len({a, b, c, b * c // a}) == 4:
            x = b * c // a
            break
    sols = [y for y in range(1, 300) if F(a, a + b + c + y) == F(a + b, a + b + c + y) * F(a + c, a + b + c + y)]
    assert sols == [x]
    ctx = r.choice([("안경 착용 여부", "착용", "미착용", "안경을 착용한 학생"), ("급식 만족도", "만족", "불만족", "급식에 만족하는 학생"), ("자전거 통학 여부", "자전거", "그 외", "자전거로 통학하는 학생"),
                    ("동아리 가입 여부", "가입", "미가입", "동아리에 가입한 학생")])
    prompt = ("어느 학교 학생들을 대상으로 %s를 조사한 결과가 다음과 같다. 이 학생 중에서 임의로 한 명을 택할 때, 택한 학생이 남학생인 사건과 %s인 사건이 서로 독립이다. x의 값은?"
              % (ctx[0], ctx[3]))
    wrong = [b * c // a + a, abs(b + c - a), (a * b) // c if (a * b) % c == 0 else b + c - a, (a * c) // b if (a * c) % b == 0 else a + c, x + 2, x - 2, x * 2, x + 5, max(1, x - 5)]
    ch, an = mcq(r, x, wrong, lo=0)
    return dict(type="mc", prompt=prompt, table={"head": ["(단위: 명)", ctx[1], ctx[2]], "rows": [["남학생", str(a), str(b)], ["여학생", str(c), "x"]]}, choices=ch, answer=an,
                why="독립이면 표의 행끼리 비가 같다: %d : %d = %d : x에서 x = %d. (P(남∩%s) = P(남)P(%s)로 확인: %d(%d + x) = %d × %d)" % (a, b, c, x, ctx[1], ctx[1], a, a + b + c, a + b, a + c),
                topic="표에서 독립 조건", level="중상")


def q10(r):
    while True:
        m, n = r.randint(2, 4), r.randint(2, 4)
        kind = r.choice(["동전", "주사위"])
        if kind == "동전":
            p = F(1, 2); what = "한 개의 동전을 A는 %d번, B는 %d번 던질 때, 두 사람이 던져서 나온 앞면의 횟수가 서로 같을 확률은?" % (m, n)
            if m == n and r.random() < 0.5:
                continue
        else:
            name, ev = r.choice(DIE_EV[:5])
            p = F(len(ev), 6)
            m, n = min(m, 3), min(n, 3)
            what = "한 개의 주사위를 A는 %d번, B는 %d번 던질 때, 두 사람이 던져서 %s이 나온 횟수가 서로 같을 확률은?" % (m, n, name)
        ans = trials(m + n, p, lambda s: sum(s[:m]) == sum(s[m:]))
        form = sum(bp(m, p, k) * bp(n, p, k) for k in range(min(m, n) + 1))
        assert ans == form
        if ans.denominator <= 1500:
            break
    parts = " + ".join("%s × %s" % (plain(bp(m, p, k)), plain(bp(n, p, k))) for k in range(min(m, n) + 1))
    wrong = [bp(m, p, 1) * bp(n, p, 1), sum(bp(m, p, k) for k in range(min(m, n) + 1)) / (min(m, n) + 1), 1 - ans, F(1, min(m, n) + 1), bp(m + n, p, min(m, n)), ans / 2, F(1, 2)]
    ch, an = pmc(r, ans, wrong)
    return dict(type="mc", prompt=what, choices=ch, answer=an, why="횟수가 0, 1, …로 같은 경우의 확률을 각각 곱해 더한다: %s = %s." % (parts, plain(ans)),
                topic="두 독립시행의 비교", level="중상")


def q11(r):
    t = r.choice([3, 3, 4])
    g_ = r.randint(t + 1, 2 * t - 1)
    p = r.choice([F(1, 2), F(1, 3), F(2, 3), F(2, 5), F(3, 5), F(1, 4), F(3, 4)])
    kind = r.choice(["A우승g", "g에끝", "A우승"])

    def outcome(seq):
        """(우승자, 끝난 경기 번호)"""
        a = b = 0
        for i, s in enumerate(seq):
            a += s; b += 1 - s
            if a == t:
                return "A", i + 1
            if b == t:
                return "B", i + 1
    q = 1 - p
    N = 2 * t - 1
    fA = lambda g: comb(g - 1, t - 1) * p ** t * q ** (g - t)
    fB = lambda g: comb(g - 1, t - 1) * q ** t * p ** (g - t)
    if kind == "A우승g":
        ans = trials(N, p, lambda s: outcome(s) == ("A", g_)); assert ans == fA(g_)
        txt = "%d번째 경기에서 A가 우승할 확률은?" % g_
        why = "%d번째 경기는 A가 이기고, 그 전 %d경기에서 A가 %d번 이겨야 한다: %s × %s × %s = %s." % (g_, g_ - 1, t - 1, nC(g_ - 1, t - 1), pw(p, t), pw(q, g_ - t), plain(ans))
    elif kind == "g에끝":
        ans = trials(N, p, lambda s: outcome(s)[1] == g_); assert ans == fA(g_) + fB(g_)
        txt = "%d번째 경기에서 우승자가 결정될 확률은?" % g_
        why = "A가 %d번째 경기에서 우승할 확률 %s, B가 %d번째 경기에서 우승할 확률 %s의 합 %s." % (g_, plain(fA(g_)), g_, plain(fB(g_)), plain(ans))
    else:
        ans = trials(N, p, lambda s: outcome(s)[0] == "A"); assert ans == sum(fA(g) for g in range(t, N + 1))
        txt = "A가 우승할 확률은?"
        why = "A가 %s번째 경기에서 우승할 확률은 차례로 %s이고, 합은 %s." % (", ".join(str(g) for g in range(t, N + 1)), ", ".join(plain(fA(g)) for g in range(t, N + 1)), plain(ans))
    if not 0 < ans < 1 or (kind == "A우승" and p == F(1, 2)) or ans.denominator > 3200:
        return q11(r)
    wrong = [comb(g_, t) * p ** t * q ** (g_ - t), comb(g_ - 1, t - 1) * p ** (t - 1) * q ** (g_ - t), p ** t * q ** (g_ - t), fA(g_), fB(g_), fA(g_) + fB(g_), p ** t, 1 - ans, p]
    ch, an = pmc(r, ans, wrong)
    prompt = ("A, B 두 사람이 경기를 하는데, 한 번의 경기에서 A가 이길 확률은 %s이고 비기는 경우는 없다. 먼저 %d번 이긴 사람이 우승하고 경기를 끝낼 때, "
              "%s (단, 각 경기의 결과는 서로 독립이다.)") % (fs(p), t, txt)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="독립시행의 확률(수능형)", level="상")


def q12(r):
    while True:
        cond = r.choice([("3의 배수", {3, 6}), ("4 이상", {4, 5, 6}), ("2 이하", {1, 2}), ("소수", {2, 3, 5}), ("6의 약수", {1, 2, 3, 6}), ("5 이상", {5, 6}), ("1", {1})])
        n1, n2 = r.sample([2, 3, 4, 5], 2)
        k = r.randint(1, min(n1, n2))
        pA = F(len(cond[1]), 6)
        half = F(1, 2)
        # 전수 조사: 주사위 눈 6가지 × 동전 열
        ans = F(0)
        for d in range(1, 7):
            n = n1 if d in cond[1] else n2
            ans += F(1, 6) * F(sum(1 for t in itertools.product((0, 1), repeat=n) if sum(t) == k), 2 ** n)
        form = pA * bp(n1, half, k) + (1 - pA) * bp(n2, half, k)
        assert ans == form
        if 0 < ans < 1 and ans.denominator <= 400:
            break
    wrong = [bp(n1, half, k) + bp(n2, half, k), (bp(n1, half, k) + bp(n2, half, k)) / 2, pA * bp(n1, half, k), (1 - pA) * bp(n2, half, k), (1 - pA) * bp(n1, half, k) + pA * bp(n2, half, k), bp(n1, half, k), bp(n2, half, k)]
    ch, an = pmc(r, ans, wrong)
    prompt = ("한 개의 주사위를 한 번 던져 %s의 눈이 나오면 한 개의 동전을 %d번 던지고, 그 외의 눈이 나오면 한 개의 동전을 %d번 던진다. 이 시행에서 동전의 앞면이 나온 횟수가 %d일 확률은?"
              % (cond[0], n1, n2, k))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%s × %s + %s × %s = %s × %s + %s × %s = %s." % (plain(pA), bform(n1, half, k), plain(1 - pA), bform(n2, half, k), plain(pA), plain(bp(n1, half, k)), plain(1 - pA), plain(bp(n2, half, k)), plain(ans)),
                topic="독립시행과 곱셈정리(수능형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a, b = r.sample(NICE, 2)
        x, y = a * b, a * (1 - b)
        if x != y:
            break
    assert x + y == a and x / (x + y) == b
    return dict(type="short", prompt="두 사건 A, B가 서로 독립이고 P(A∩B) = %s, P(A∩B^(C)) = %s일 때, P(B)의 값을 구하시오." % (fs(x), fs(y)),
                answer=plain(b), accept=facc(b),
                why="P(A) = P(A∩B) + P(A∩B^(C)) = %s. 독립이므로 P(A∩B) = P(A)P(B)에서 P(B) = %s ÷ %s = %s." % (plain(a), plain(x), plain(a), plain(b)),
                topic="독립인 사건의 확률", level="중")


def s14(r):
    T = [(i, j) for i in range(1, 7) for j in range(1, 7)]
    evs = [("두 눈의 수의 합이 7", lambda a, b: a + b == 7), ("두 눈의 수의 합이 짝수", lambda a, b: (a + b) % 2 == 0), ("첫 번째 눈의 수가 홀수", lambda a, b: a % 2 == 1),
           ("첫 번째 눈의 수가 3의 배수", lambda a, b: a % 3 == 0), ("두 번째 눈의 수가 4 이상", lambda a, b: b >= 4), ("두 눈의 수의 곱이 홀수", lambda a, b: a * b % 2 == 1),
           ("두 눈의 수가 서로 같음", lambda a, b: a == b), ("두 눈의 수의 합이 6", lambda a, b: a + b == 6), ("두 눈의 수의 합이 8 이상", lambda a, b: a + b >= 8),
           ("두 번째 눈의 수가 6", lambda a, b: b == 6), ("두 눈의 수의 차가 1", lambda a, b: abs(a - b) == 1), ("두 눈의 수의 곱이 짝수", lambda a, b: a * b % 2 == 0)]
    want = r.choice(["독립", "종속"])
    while True:
        (n1, f1), (n2, f2) = r.sample(evs, 2)
        A = {t for t in T if f1(*t)}; B = {t for t in T if f2(*t)}
        pa, pb, pab = F(len(A), 36), F(len(B), 36), F(len(A & B), 36)
        res = "독립" if pab == pa * pb else "종속"
        if res == want and 0 < len(A & B):
            break
    cop = lambda s: s + ("인" if not s.endswith("음") else "인")
    def ev_txt(s):
        return s[:-1] + "은" if s.endswith("같음") else s + "인"
    prompt = ("한 개의 주사위를 두 번 던질 때, %s 사건을 A, %s 사건을 B라 하자. 두 사건 A, B가 서로 독립인지 종속인지 판정하시오. (풀이 과정을 쓰시오.)"
              % (ev_txt(n1), ev_txt(n2)))
    sym = "=" if res == "독립" else "≠"
    return dict(type="essay", prompt=prompt, h=48, answer=res,
                model="전체 경우의 수는 36. A는 %d가지, B는 %d가지, A∩B는 %d가지이므로 P(A) = %s, P(B) = %s, P(A∩B) = %s. P(A)P(B) = %s이고 P(A∩B) %s P(A)P(B)이므로 두 사건은 서로 %s이다."
                      % (len(A), len(B), len(A & B), plain(pa), plain(pb), plain(pab), plain(pa * pb), sym, res),
                keyPoints=["P(A) = %s, P(B) = %s" % (plain(pa), plain(pb)), "P(A∩B) = %s" % plain(pab), "P(A∩B) %s P(A)P(B) → %s" % (sym, res)],
                rubric=[{"text": "P(A) = %s, P(B) = %s" % (plain(pa), plain(pb)), "points": 3}, {"text": "P(A∩B) = %s" % plain(pab), "points": 2},
                        {"text": "P(A∩B)와 P(A)P(B) = %s%s 비교하여 %s이라고 판정" % (plain(pa * pb), "을" if BAT[str(plain(pa * pb))[-1]] else "를", res), "points": 3}],
                topic="독립과 종속의 판정", level="중상")


def s15(r):
    while True:
        p = r.choice([F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(2, 5), F(3, 5), F(1, 5), F(4, 5), F(1, 2)])
        n = r.randint(4, 6)
        k = r.randint(1, n - 1)
        ctx = r.choice([("어느 야구 선수가 한 번의 타석에서 안타를 칠 확률은 %s이다. 이 선수가 %d번의 타석에 설 때,", "안타를", "칠"),
                        ("어느 행사에서 응모권 한 장이 당첨될 확률은 %s이다. 이 행사에 응모권 %d장을 응모할 때,", "불량품이", ""),
                        ("어떤 문제를 한 번 풀어 정답을 맞힐 확률이 %s인 학생이 있다. 이 학생이 이와 같은 문제 %d개를 풀 때,", "정답을", "맞힐"),
                        ("서브 성공률이 %s인 배구 선수가 서브를 %d번 넣을 때,", "서브를", "성공할")])
        a1 = trials(n, p, lambda s: sum(s) == k); assert a1 == bp(n, p, k)
        kind = r.choice(["적어도1", "이상"])
        if kind == "적어도1":
            a2 = trials(n, p, lambda s: sum(s) >= 1); assert a2 == 1 - (1 - p) ** n
            t2w = "적어도 한"
            m2 = "한 번도 일어나지 않을 확률은 %s = %s이므로 1 − %s = %s." % (pw(1 - p, n), plain((1 - p) ** n), plain((1 - p) ** n), plain(a2))
            r2 = [("(2) 여사건(한 번도 일어나지 않음)의 확률 %s = %s" % (pw(1 - p, n), plain((1 - p) ** n)), 3), ("(2) %s" % plain(a2), 2)]
        else:
            k2 = n - 1
            a2 = trials(n, p, lambda s: sum(s) >= k2); assert a2 == bp(n, p, n - 1) + bp(n, p, n)
            t2w = "%d" % k2
            m2 = "%d번: %s = %s, %d번: %s = %s이므로 합은 %s." % (k2, bform(n, p, k2), plain(bp(n, p, k2)), n, pw(p, n), plain(bp(n, p, n)), plain(a2))
            r2 = [("(2) %d번, %d번 일어날 확률 %s, %s%s 각각 구함" % (k2, n, plain(bp(n, p, k2)), plain(bp(n, p, n)), "을" if BAT[plain(bp(n, p, n))[-1]] else "를"), 3), ("(2) %s" % plain(a2), 2)]
        if a1.denominator <= 5000 and a2.denominator <= 5000 and a1 != a2:
            break
    if "불량품" in ctx[0]:
        q1t = "정확히 %d장이 당첨될 확률을 구하시오." % k
        q2t = "적어도 한 장이 당첨될 확률을 구하시오." if kind == "적어도1" else "%d장 이상이 당첨될 확률을 구하시오." % (n - 1)
    else:
        q1t = "%s 정확히 %d번 %s 확률을 구하시오." % (ctx[1], k, ctx[2])
        q2t = ("%s 적어도 한 번 %s 확률을 구하시오." % (ctx[1], ctx[2])) if kind == "적어도1" else ("%s %d번 이상 %s 확률을 구하시오." % (ctx[1], n - 1, ctx[2]))
    prompt = (ctx[0] % (fs(p), n)) + " 다음 물음에 답하시오. (단, 각 시행은 서로 독립이다.) (풀이 과정을 쓰시오.)\n(1) %s\n(2) %s" % (q1t, q2t)
    return dict(type="essay", prompt=prompt, h=60, answer="(1) %s (2) %s" % (plain(a1), plain(a2)),
                model="한 번의 시행에서 일어날 확률이 %s인 독립시행이다. (1) %s = %s. (2) %s" % (plain(p), bform(n, p, k), plain(a1), m2),
                keyPoints=["독립시행의 확률 %s" % bform(n, p, k), "(1) %s" % plain(a1), "(2) %s" % plain(a2)],
                rubric=[{"text": "(1) 독립시행의 확률의 식을 세움: %s" % bform(n, p, k), "points": 3}, {"text": "(1) %s" % plain(a1), "points": 2}] + [{"text": t, "points": pt} for t, pt in r2],
                topic="독립시행의 확률의 활용", level="상")


def s16(r):
    while True:
        name, ev = r.choice(DIE_EV)
        p = F(len(ev), 6)
        n = r.randint(4, 6)
        a, b = r.choice([(1, 1), (2, 1), (3, 1), (2, 2), (1, 2), (3, 2)])
        k = r.randint(1, n - 1)
        c = a * k - b * (n - k)
        pos = lambda seq: sum(a if s else -b for s in seq)
        ks = [j for j in range(n + 1) if a * j - b * (n - j) == c]
        assert ks == [k]
        ans1 = trials(n, p, lambda s: pos(s) == c); assert ans1 == bp(n, p, k)
        # (2) 좌표가 양수(또는 c 이상)일 확률
        th = r.choice([0, c])
        ks2 = [j for j in range(n + 1) if (a * j - b * (n - j) > 0 if th == 0 else a * j - b * (n - j) >= c)]
        ans2 = trials(n, p, lambda s: (pos(s) > 0) if th == 0 else (pos(s) >= c))
        assert ans2 == sum(bp(n, p, j) for j in ks2)
        if 2 <= len(ks2) <= 3 and ks2 != list(range(n + 1)) and ans2.denominator <= 8000 and p != F(1, 2) or (2 <= len(ks2) <= 3 and p == F(1, 2) and r.random() < 0.3):
            break
    t2 = "점 P의 좌표가 양수일 확률을 구하시오." if th == 0 else "점 P의 좌표가 %d 이상일 확률을 구하시오." % c
    ax = "x" if a == 1 else "%dx" % a
    bx_ = "(%d − x)" % n if b == 1 else "%d(%d − x)" % (b, n)
    prompt = ("수직선의 원점에 점 P가 있다. 한 개의 주사위를 던져 %s이 나오면 점 P를 양의 방향으로 %d만큼, 그 외의 눈이 나오면 음의 방향으로 %d만큼 이동시킨다. "
              "주사위를 %d번 던질 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 점 P의 좌표가 %d일 확률을 구하시오.\n(2) %s") % (name, a, b, n, c, t2)
    lst = ", ".join("x = %d일 때 %s = %s" % (j, bform(n, p, j), plain(bp(n, p, j))) for j in ks2)
    cond2 = "%s − %s > 0" % (ax, bx_) if th == 0 else "%s − %s ≥ %d" % (ax, bx_, c)
    return dict(type="essay", prompt=prompt, h=72, answer="(1) %s (2) %s" % (plain(ans1), plain(ans2)),
                model=("%s이 나오는 횟수를 x라 하면 점 P의 좌표는 %s − %s이다. 한 번 던질 때 %s이 나올 확률은 %s. (1) %s − %s = %d에서 x = %d이므로 %s = %s. "
                       "(2) %s에서 x = %s. %s. 합은 %s.") % (name, ax, bx_, name, plain(p), ax, bx_, c, k, bform(n, p, k), plain(ans1), cond2, ", ".join(map(str, ks2)), lst, plain(ans2)),
                keyPoints=["좌표 %s − %s" % (ax, bx_), "(1) x = %d, %s" % (k, plain(ans1)), "(2) x = %s, %s" % (", ".join(map(str, ks2)), plain(ans2))],
                rubric=[{"text": "%s이 나오는 횟수 x로 좌표를 %s − %s로 나타내고 x = %d%s 구함" % (name, ax, bx_, k, "을" if BAT[str(k)] else "를"), "points": 3},
                        {"text": "(1) 독립시행의 확률 %s = %s" % (bform(n, p, k), plain(ans1)), "points": 4},
                        {"text": "(2) 조건에 맞는 횟수 x = %s%s 찾음" % (", ".join(map(str, ks2)), "을" if BAT[str(ks2[-1])] else "를"), "points": 3},
                        {"text": "(2) 각 확률을 더해 %s" % plain(ans2), "points": 4}],
                topic="독립시행의 활용(점의 이동)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
