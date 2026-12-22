#!/usr/bin/env python3
"""확통-05 조건부확률 (p-cond, 2022 개정 소단원 — 좁아진 새 범위) ③ 응용·심화 학교 시험형 (선택형 12 + 서답 1 + 서술 3 = 100점).
범위: 조건부확률의 뜻, 확률의 곱셈정리 (전체 확률 나누기·거꾸로 조건부확률 포함).
범위 밖(다음 단원 p-indep): 사건의 독립·종속, 독립시행 — 문제·풀이 어디에도 쓰지 않는다. '독립'이라는 말도 쓰지 않는다.
(옛 gen_p-cond.py 에서 범위 안 문항 q1·q2·q5·q6·q9·q10·q12·s15 를 가져오고, 독립·독립시행 문항 7개는 새 문항으로 바꿨다.)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

META = dict(unit="p-cond", tag="확통-05", title="조건부확률", grade="확률과 통계")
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


# ---------------------------------------------------------------- 정답 번호 고르게 (검수 I팀, 12/15)
# 한 회차의 선택형 12문항에 정답 자리 ①~⑤를 2~3번씩 나눠 준다(문항 내용의 난수 순서는 건드리지 않는다).
# 오답은 주어진 후보(학생 실수 유형)를 먼저 쓰고, 정답보다 작은/큰 쪽이 모자랄 때만 '정답 ± 같은 간격' 값으로 채운다.
import random as _rnd
_mc_common = mc


def _slot(r):
    if not getattr(r, "_slots", None):
        rr = _rnd.Random(repr(r.getstate()[1][:6]))
        L = [0, 1, 2, 3, 4] * 3
        rr.shuffle(L)
        r._slots = L
    return r._slots.pop()


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None, fill=True):
    if keep_order or not isinstance(ans, (int, F)) or isinstance(ans, bool):
        return _mc_common(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
    f = fmt or fs

    def ok(w):
        if not isinstance(w, (int, F)) or isinstance(w, bool) or w == ans:
            return False
        if (lo is not None and not w > lo) or (hi is not None and not w <= hi):
            return False
        try:
            return f(w) != f(ans)
        except Exception:
            return False
    cands = []
    for w in wrong:
        if isinstance(w, F) and w.denominator == 1 and isinstance(ans, int):
            w = int(w)
        if ok(w) and w not in cands:
            cands.append(w)
    pos_only = ans > 0 and all(w > 0 for w in cands)
    lows, highs = [w for w in cands if w < ans], [w for w in cands if w > ans]
    if fill:
        if isinstance(ans, F) and ans.denominator > 1:
            step = F(1, ans.denominator)
        else:
            gaps = [abs(w - ans) for w in cands if F(w).denominator == 1]
            step = int(min(gaps)) if gaps else 1
        k = 1
        while (len(lows) < 4 or len(highs) < 4) and k <= 40:
            for c, side in ((ans - step * k, lows), (ans + step * k, highs)):
                if len(side) < 4 and ok(c) and c not in lows and c not in highs and (c > 0 or not pos_only):
                    side.append(c)
            k += 1
        if len(lows) < 4 and ans > 0 and (F(ans).denominator > 1 or any(F(w).denominator > 1 for w in cands)):
            # 양수인 값(넓이·거리)에서 작은 쪽 보기가 모자라면 정답의 1/2, 2/3, 1/3 … 배(계수를 빠뜨린 실수 꼴)로 채운다
            for fct in (F(1, 2), F(2, 3), F(1, 3), F(3, 4), F(1, 4), F(5, 6), F(1, 6)):
                c = ans * fct
                if len(lows) < 4 and ok(c) and c not in lows:
                    lows.append(c)
    t = _slot(r)
    t = min(max(t, 4 - len(highs)), len(lows))
    return _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=fmt, lo=lo, hi=hi)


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
    t = _slot(r)
    t = max(min(t, len(lows)), 4 - len(highs))
    pick = r.sample(lows, t) + r.sample(highs, 4 - t)
    opts = sorted([key] + pick, key=SETS.index)
    assert len(set(opts)) == 5 and opts.index(key) == t
    return {"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], s) for i, (s, _) in enumerate(cands)]}, opts, str(opts.index(key) + 1)


# ------------------------------------------------------------------ 옛 생성기에서 가져온 범위 안 문항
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


# ------------------------------------------------------------------ 새 문항 (독립·독립시행 문항을 대신함)
def cells(r, ds=(8, 10, 12, 15, 16, 18, 20, 24), need00=True):
    """두 사건 A, B 의 네 칸(A∩B, A만, B만, 둘 다 아님) 개수를 정한다 → (d, n11, n10, n01, n00)"""
    while True:
        d = r.choice(ds)
        n11, n10, n01 = r.randint(1, d // 3), r.randint(1, d // 3), r.randint(1, d // 3)
        n00 = d - n11 - n10 - n01
        if n00 >= (1 if need00 else 0) and n10 != n01:
            return d, n11, n10, n01, n00


def dacc(x):
    """서답형 정답의 다른 표기(분수 [[a/b]], 유한소수)"""
    x = F(x)
    out = [fs(x)]
    dd = x.denominator
    while dd % 2 == 0:
        dd //= 2
    while dd % 5 == 0:
        dd //= 5
    if dd == 1 and x.denominator != 1:
        out.append(("%.6f" % float(x)).rstrip("0"))
    return out


def q3(r):
    d, n11, n10, n01, n00 = cells(r)
    a, b, c = F(n11 + n10, d), F(n11 + n01, d), F(n11, n11 + n10)
    kind = r.randrange(3)
    if kind == 0:
        ans = F(n11, d)
        assert ans == a * c
        prompt = "두 사건 A, B에 대하여 P(A) = %s, P(B|A) = %s일 때, P(A∩B)의 값은?" % (fs(a), fs(c))
        wrong = [c / a if c / a <= 1 else a + c - a * c, a + c - a * c, abs(a - c) or F(1, 2 * d), 1 - a * c, a * (1 - c)]
        why = "곱셈정리: P(A∩B) = P(A)P(B|A) = %s × %s = %s." % (plain(a), plain(c), plain(ans))
    elif kind == 1:
        ans = F(n11 + n10 + n01, d)
        assert ans == a + b - a * c
        prompt = "두 사건 A, B에 대하여 P(A) = %s, P(B) = %s, P(B|A) = %s일 때, P(A∪B)의 값은?" % (fs(a), fs(b), fs(c))
        wrong = [a + b - c, a + b - b * c, a + b, a * c, a + b - a * b]
        why = "P(A∩B) = P(A)P(B|A) = %s이므로 P(A∪B) = %s + %s − %s = %s." % (plain(a * c), plain(a), plain(b), plain(a * c), plain(ans))
    else:
        ans = F(n10, d)
        assert ans == a * (1 - c) == a - a * c
        prompt = "두 사건 A, B에 대하여 P(A) = %s, P(B|A) = %s일 때, P(A∩B^(C))의 값은?" % (fs(a), fs(c))
        wrong = [a * c, 1 - a * c, 1 - c, (1 - a) * c, (1 - a) * (1 - c)]
        why = "P(A∩B) = P(A)P(B|A) = %s이므로 P(A∩B^(C)) = P(A) − P(A∩B) = %s − %s = %s." % (plain(a * c), plain(a), plain(a * c), plain(ans))
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="확률의 곱셈정리", level="하")


PRIMES = {2, 3, 5, 7, 11, 13, 17, 19, 23}


def q4(r):
    for _ in range(2000):
        N = r.choice([10, 12, 15, 16, 18, 20])
        k1, k2 = r.randint(4, N - 3), r.randint(4, N - 3)
        defs = [("짝수", lambda x: x % 2 == 0), ("홀수", lambda x: x % 2 == 1), ("3의 배수", lambda x: x % 3 == 0), ("4의 배수", lambda x: x % 4 == 0),
                ("소수", lambda x: x in PRIMES), ("%d의 약수" % N, lambda x: N % x == 0), ("%d 이하의 수" % k1, lambda x: x <= k1),
                ("%d 이상의 수" % k2, lambda x: x >= k2), ("5의 배수", lambda x: x % 5 == 0)]
        (en, ef), (fn_, ff) = r.sample(defs, 2)
        E = {x for x in range(1, N + 1) if ef(x)}
        Fs = {x for x in range(1, N + 1) if ff(x)}
        both = E & Fs
        if len(E) < 3 or not both or both == E or both == Fs:
            continue
        ans = F(len(both), len(E))
        if ans == F(len(Fs), N):
            continue
        break
    else:
        raise AssertionError("q4")
    # 검산: 조건부확률의 정의 P(E∩F) ÷ P(E)
    assert ans == F(len(both), N) / F(len(E), N)
    wrong = [F(len(both), len(Fs)), F(len(Fs), N), F(len(both), N), F(len(E), N), 1 - ans]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    prompt = "1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 임의로 한 장을 뽑았다. 뽑은 카드에 적힌 수가 %s일 때, 그 수가 %s일 확률은?" % (N, N, en, fn_)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="뽑은 수가 %s인 경우는 %d가지, 그중 %s인 경우는 %s의 %d가지이므로 %s." % (en, len(E), fn_, ", ".join(map(str, sorted(both))), len(both), plain(ans)),
                topic="조건부확률의 계산", level="하")


def q7(r):
    while True:
        d, n11, n10, n01, n00 = cells(r)
        pa, pb, px = F(n11 + n10, d), F(n11 + n01, d), F(n11, d)
        t1, t2 = px / pb, px / pa                     # P(A|B), P(B|A)
        # ㄱ
        if r.random() < .5:
            s1 = ("P(A|B) = %s" % fs(t1), True)
        else:
            s1 = ("P(A|B) = %s" % fs(t2), False)
        # ㄴ
        tb = F(n10, n11 + n10)                        # P(B^C|A)
        assert tb == 1 - t2
        wb = r.choice([1 - t1, 1 - pb, pa - px])
        s2 = ("P(B^(C)|A) = %s" % fs(tb), True) if r.random() < .5 else ("P(B^(C)|A) = %s" % fs(wb), False)
        # ㄷ
        if r.random() < .5:
            tc = F(n10, n10 + n00)                    # P(A|B^C)
            assert tc == (pa - px) / (1 - pb)
            wc = r.choice([1 - t1, pa - px, (pa - px) / (1 - pa)])
            lab = "P(A|B^(C))"
        else:
            tc = F(n01, n01 + n00)                    # P(B|A^C)
            assert tc == (pb - px) / (1 - pa)
            wc = r.choice([1 - t2, pb - px, (pb - px) / (1 - pb)])
            lab = "P(B|A^(C))"
        s3 = ("%s = %s" % (lab, fs(tc)), True) if r.random() < .5 else ("%s = %s" % (lab, fs(wc)), False)
        if t1 == t2 or wb == tb or wc == tc or not (0 < wb < 1) or not (0 < wc < 1):
            continue
        cands = [s1, s2, s3]
        if any(t for _, t in cands):
            break
    box, opts, an = bogi_pick(r, cands)
    why = ("P(A|B) = %s ÷ %s = %s, P(B^(C)|A) = 1 − P(B|A) = 1 − %s = %s, %s = %s." %
           (plain(px), plain(pb), plain(t1), plain(t2), plain(tb), lab, plain(tc)))
    return dict(type="mc", prompt="두 사건 A, B에 대하여 P(A) = %s, P(B) = %s, P(A∩B) = %s일 때, 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % (fs(pa), fs(pb), fs(px)),
                box=box, choices=opts, answer=an, why=why, topic="조건부확률의 성질", level="중")


def q8(r):
    while True:
        d, n11, n10, n01, n00 = cells(r)
        pa, pb, pu = F(n11 + n10, d), F(n11 + n01, d), F(d - n00, d)
        px = pa + pb - pu
        kind = r.randrange(3)
        if kind == 0:
            q, ans = "P(A^(C)|B^(C))", F(n00, n10 + n00)
            assert ans == (1 - pu) / (1 - pb)
            wrong = [(1 - pu) / (1 - pa), 1 - pu, (1 - pa) * (1 - pb), 1 - px / pb, (pa - px) / (1 - pb)]
            why = "P(A^(C)∩B^(C)) = 1 − P(A∪B) = %s, P(B^(C)) = %s이므로 %s ÷ %s = %s." % (plain(1 - pu), plain(1 - pb), plain(1 - pu), plain(1 - pb), plain(ans))
        elif kind == 1:
            q, ans = "P(B|A^(C))", F(n01, n01 + n00)
            assert ans == (pu - pa) / (1 - pa)
            wrong = [(pu - pb) / (1 - pa), pu - pa, px / pa, (pu - pa) / (1 - pb), (1 - pu) / (1 - pa)]
            why = "P(A^(C)∩B) = P(A∪B) − P(A) = %s, P(A^(C)) = %s이므로 %s ÷ %s = %s." % (plain(pu - pa), plain(1 - pa), plain(pu - pa), plain(1 - pa), plain(ans))
        else:
            q, ans = "P(A|B^(C))", F(n10, n10 + n00)
            assert ans == (pu - pb) / (1 - pb)
            wrong = [(pu - pa) / (1 - pb), pu - pb, px / pb, (pu - pb) / (1 - pa), (1 - pu) / (1 - pb)]
            why = "P(A∩B^(C)) = P(A∪B) − P(B) = %s, P(B^(C)) = %s이므로 %s ÷ %s = %s." % (plain(pu - pb), plain(1 - pb), plain(pu - pb), plain(1 - pb), plain(ans))
        if 0 < ans < 1 and ans.denominator > 2:
            break
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    return dict(type="mc", prompt="두 사건 A, B에 대하여 P(A) = %s, P(B) = %s, P(A∪B) = %s일 때, %s의 값은?" % (fs(pa), fs(pb), fs(pu), q),
                choices=ch, answer=an, why=why, topic="여사건과 조건부확률", level="중")


def q11(r):
    while True:
        n = r.randint(6, 10)
        k = r.randint(2, n - 3)
        kind = r.randrange(4)
        W = lambda t: t < k
        T = list(itertools.permutations(range(n), 3))          # (A, B, C)가 뽑은 제비
        if kind == 0:
            cf, ef = (lambda a, b, c: W(c)), (lambda a, b, c: W(a))
            txt = "C가 당첨 제비를 뽑았을 때, A도 당첨 제비를 뽑았을 확률은?"
            chk = F(k - 1, n - 1)
            wrong = [F(k, n), F(k, n - 1), F(k - 1, n), F(k * (k - 1), n * (n - 1)), F(k - 1, n - 2)]
        elif kind == 1:
            cf, ef = (lambda a, b, c: not W(b)), (lambda a, b, c: W(a))
            txt = "B가 당첨 제비를 뽑지 못했을 때, A가 당첨 제비를 뽑았을 확률은?"
            chk = F(k, n - 1)
            wrong = [F(k, n), F(k - 1, n - 1), F(k * (n - k), n * (n - 1)), F(k, n - 2), F(n - k, n)]
        elif kind == 2:
            cf, ef = (lambda a, b, c: W(a) or W(b) or W(c)), (lambda a, b, c: W(a))
            txt = "세 사람 중 적어도 한 사람이 당첨 제비를 뽑았을 때, A가 당첨 제비를 뽑았을 확률은?"
            chk = F(k, n) / (1 - F(comb(n - k, 3), comb(n, 3)))
            wrong = [F(k, n), F(1, 3), 1 - F(comb(n - k, 3), comb(n, 3)), F(k, n) / (1 - F(n - k, n) ** 3), F(k, n - 1)]
        else:
            cf, ef = (lambda a, b, c: W(a) or W(b)), (lambda a, b, c: W(c))
            txt = "A, B 중 적어도 한 사람이 당첨 제비를 뽑았을 때, C도 당첨 제비를 뽑았을 확률은?"
            pc = 1 - F((n - k) * (n - k - 1), n * (n - 1))
            chk = (F(k, n) - F((n - k) * (n - k - 1) * k, n * (n - 1) * (n - 2))) / pc
            wrong = [F(k, n), F(k - 1, n - 2), F(k - 1, n - 1), F(k, n) - F((n - k) * (n - k - 1) * k, n * (n - 1) * (n - 2)), F(k, n) / pc if F(k, n) / pc <= 1 else F(1, 2)]
        C = [t for t in T if cf(*t)]
        E = [t for t in C if ef(*t)]
        ans = F(len(E), len(C))
        assert ans == chk, (kind, n, k, ans, chk)
        if 0 < ans < 1 and ans.denominator > 2:
            break
    pC, pE = F(len(C), len(T)), F(len(E), len(T))
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    prompt = ("당첨 제비 %d개를 포함한 %d개의 제비가 들어 있는 상자에서 A, B, C 세 사람이 이 순서로 제비를 한 개씩 임의로 뽑는다. %s "
              "(단, 뽑은 제비는 다시 넣지 않는다.)") % (k, n, txt)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="조건이 되는 사건의 확률은 %s, 두 사건이 함께 일어날 확률은 %s이므로 %s ÷ %s = %s." % (plain(pC), plain(pE), plain(pE), plain(pC), plain(ans)),
                topic="곱셈정리와 조건부확률(수능형)", level="상")


# ------------------------------------------------------------------ 서답·서술 (새 문항)
def ct(c, v):
    """계수 × 문자: 1t → t, 3t, [[3/2]]t"""
    c = F(c)
    return v if c == 1 else fs(c) + v


def s13(r):
    while True:
        d, n11, n10, n01, n00 = cells(r, need00=False)
        x, y, u = F(n11, n11 + n01), F(n11, n11 + n10), F(d - n00, d)
        ans = F(n11, d)
        if ans.denominator > 1 and u < 1:
            break
    t = u / (1 / x + 1 / y - 1)        # 거꾸로 풀어 하나뿐인지: P(B) = t/x, P(A) = t/y, t/x + t/y − t = u
    assert t == ans
    return dict(type="short", prompt="두 사건 A, B에 대하여 P(A|B) = %s, P(B|A) = %s, P(A∪B) = %s일 때, P(A∩B)의 값을 구하시오." % (fs(x), fs(y), fs(u)),
                answer=plain(ans), accept=dacc(ans),
                why="P(A∩B) = t라 하면 P(B) = t ÷ %s = %s, P(A) = t ÷ %s = %s. P(A∪B) = P(A) + P(B) − t = %s = %s에서 t = %s."
                    % (plain(x), ct(1 / x, "t"), plain(y), ct(1 / y, "t"), ct(1 / x + 1 / y - 1, "t"), plain(u), plain(ans)),
                topic="조건부확률과 곱셈정리", level="중")


def s14(r):
    ctx = r.choice([("체험 학습 장소", "박물관", "과학관"), ("수학여행 지역", "제주", "경주"), ("진로 계열", "이공계", "인문계"), ("급식 메뉴", "한식", "양식")])
    while True:
        a, b, x, dd = r.randint(4, 30), r.randint(4, 30), r.randint(4, 30), r.randint(4, 30)
        kind = r.randrange(2)
        p = F(x, a + x) if kind == 0 else F(x, x + dd)
        if len({a, b, x, dd}) == 4 and p.denominator <= 9 and p.denominator > 1:
            break
    # 거꾸로 풀어 하나뿐인지 전수 확인
    if kind == 0:
        sols = [t for t in range(1, 400) if F(t, a + t) == p]
        cond = "%s 선호하는 학생일 때, 이 학생이 여학생일 확률" % jo(ctx[1], "을", "를")
        eq = "x/(%d + x) = %s" % (a, plain(p))
        setup = "%s 선호하는 학생은 (%d + x)명, 그중 여학생은 x명" % (jo(ctx[1], "을", "를"), a)
        solve = "%dx = %s, %s = %d" % (p.denominator, ct(p.numerator, "(%d + x)" % a), ct(p.denominator - p.numerator, "x"), p.numerator * a)
    else:
        sols = [t for t in range(1, 400) if F(t, t + dd) == p]
        cond = "여학생일 때, 이 학생이 %s 선호하는 학생일 확률" % jo(ctx[1], "을", "를")
        eq = "x/(x + %d) = %s" % (dd, plain(p))
        setup = "여학생은 (x + %d)명, 그중 %s 선호하는 학생은 x명" % (dd, jo(ctx[1], "을", "를"))
        solve = "%dx = %s, %s = %d" % (p.denominator, ct(p.numerator, "(x + %d)" % dd), ct(p.denominator - p.numerator, "x"), p.numerator * dd)
    assert sols == [x]
    prompt = ("어느 학교 학생들을 대상으로 두 가지 중 선호하는 %s 조사한 결과가 다음과 같다. 이 학생 중에서 임의로 택한 한 명이 %s이 %s이다. "
              "x의 값을 구하시오. (풀이 과정을 쓰시오.)") % (jo(ctx[0], "을", "를"), cond, fs(p))
    return dict(type="essay", prompt=prompt, h=48,
                table={"head": ["(단위: 명)", ctx[1], ctx[2]], "rows": [["남학생", str(a), str(b)], ["여학생", "x", str(dd)]]},
                answer=str(x),
                model="%s이므로 구하는 조건부확률은 %s. 따라서 %s에서 x = %d." % (setup, eq, solve, x),
                keyPoints=[setup, eq, "x = %d" % x],
                rubric=[{"text": "조건이 되는 학생 수와 그중 해당하는 학생 수를 x로 나타냄: %s" % setup, "points": 3},
                        {"text": "조건부확률의 식을 세움: %s" % eq, "points": 3},
                        {"text": "x = %d" % x, "points": 2}],
                topic="표에서 조건부확률로 미지수 구하기", level="중상")


def s16(r):
    while True:
        wa, ba, wb, bb = r.randint(2, 4), r.randint(2, 4), r.randint(2, 3), r.randint(1, 3)
        TA, TB = wa + ba, wb + bb + 2
        # 공에 번호를 붙여 전수 조사: A에서 2개(조합) → B에 넣고 → B에서 2개(조합)
        A = ["W"] * wa + ["K"] * ba
        num = den = F(0)
        for ca in itertools.combinations(range(TA), 2):
            moved = [A[i] for i in ca]
            B = ["W"] * wb + ["K"] * bb + moved
            for cb in itertools.combinations(range(TB), 2):
                pr = F(1, comb(TA, 2) * comb(TB, 2))
                if B[cb[0]] == "W" and B[cb[1]] == "W":
                    den += pr
                    if moved == ["W", "W"]:
                        num += pr
        pj = [F(comb(wa, j) * comb(ba, 2 - j), comb(TA, 2)) for j in range(3)]          # A에서 흰 공 j개
        ej = [F(comb(wb + j, 2), comb(TB, 2)) for j in range(3)]
        assert sum(pj) == 1 and den == sum(p * e for p, e in zip(pj, ej)) and num == pj[2] * ej[2]
        ans1, ans2 = den, num / den
        if ans1.denominator <= 400 and ans2.denominator > 2:
            break
    parts = [pj[j] * ej[j] for j in range(3)]
    prompt = ("주머니 A에는 흰 공 %d개와 검은 공 %d개, 주머니 B에는 흰 공 %d개와 검은 공 %d개가 들어 있다. 주머니 A에서 임의로 2개의 공을 동시에 꺼내어 주머니 B에 넣은 다음, "
              "주머니 B에서 임의로 2개의 공을 동시에 꺼낸다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 주머니 B에서 꺼낸 2개의 공이 모두 흰 공일 확률을 구하시오.\n"
              "(2) 주머니 B에서 꺼낸 2개의 공이 모두 흰 공일 때, 주머니 A에서 꺼낸 2개의 공이 모두 흰 공이었을 확률을 구하시오.") % (wa, ba, wb, bb)
    return dict(type="essay", prompt=prompt, h=72, answer="(1) %s (2) %s" % (plain(ans1), plain(ans2)),
                model=("주머니 A에서 꺼낸 흰 공의 개수가 2, 1, 0일 확률은 차례로 %s, %s, %s. 각 경우 주머니 B에는 흰 공이 %d, %d, %d개(전체 %d개)이므로 B에서 흰 공 2개를 꺼낼 확률은 차례로 %s, %s, %s. "
                       "(1) 곱셈정리로 %s × %s + %s × %s + %s × %s = %s. (2) %s ÷ %s = %s.")
                      % (plain(pj[2]), plain(pj[1]), plain(pj[0]), wb + 2, wb + 1, wb, TB, plain(ej[2]), plain(ej[1]), plain(ej[0]),
                         plain(pj[2]), plain(ej[2]), plain(pj[1]), plain(ej[1]), plain(pj[0]), plain(ej[0]), plain(ans1), plain(parts[2]), plain(ans1), plain(ans2)),
                keyPoints=["A에서 흰 공 2, 1, 0개일 확률 %s, %s, %s" % (plain(pj[2]), plain(pj[1]), plain(pj[0])), "(1) %s" % plain(ans1),
                           "A에서 흰 공 2개이고 B에서 흰 공 2개일 확률 %s" % plain(parts[2]), "(2) %s" % plain(ans2)],
                rubric=[{"text": "주머니 A에서 꺼낸 흰 공이 2, 1, 0개일 확률을 구함: %s, %s, %s" % (plain(pj[2]), plain(pj[1]), plain(pj[0])), "points": 3},
                        {"text": "각 경우 주머니 B에서 흰 공 2개를 꺼낼 확률을 구함: %s, %s, %s" % (plain(ej[2]), plain(ej[1]), plain(ej[0])), "points": 4},
                        {"text": "(1) 곱셈정리로 더하여 %s" % plain(ans1), "points": 3},
                        {"text": "(2) 조건부확률 %s ÷ %s = %s" % (plain(parts[2]), plain(ans1), plain(ans2)), "points": 4}],
                topic="곱셈정리와 조건부확률(주머니 옮기기)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
