#!/usr/bin/env python3
"""초4-07 분수·소수의 덧셈과 뺄셈 — ③ 응용·심화 학교 시험형 20회분.
분모가 같은 분수(진분수·대분수·자연수)의 덧셈과 뺄셈, 소수 한·두 자리 수의 덧셈과 뺄셈.
모두 Fraction 으로 계산(소수도 Fraction)해 실수 오차가 없고, □·수 카드 문항은 전수 조사."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re


# ---- 정답 번호가 ③에 몰리지 않게 (common.mc 는 정답보다 작은/큰 오답 후보가 모자라면 자리를 가운데로 당긴다) ----
_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다. 앞의 후보(실수 유형 오답)가 먼저 쓰이고, 모자랄 때만 쓰인다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    return _mc_common(r, ans, wrong, **kw)

META = dict(unit="e34-add", tag="초4-07", title="분수·소수의 덧셈과 뺄셈", grade="초4")


def J(x, pair):
    t = str(x)
    a, b = pair.split("/")
    c = t[-1]
    if "가" <= c <= "힣":
        jong = (ord(c) - 0xAC00) % 28
        bat, rieul = jong != 0, jong == 8
    else:
        m = re.search(r"\[\[(\d+)/\d+\]\]$", t)
        n = int(m.group(1)) if m else int(re.sub(r"[^0-9]", "", t.split(".")[-1] if "." in t else t) or 0)
        bat = n % 10 == 0 or n % 10 in (1, 3, 6, 7, 8)
        rieul = n % 10 != 0 and n % 10 in (1, 7, 8)
    if a == "으로":
        return t + ("로" if (not bat or rieul) else "으로")
    return t + (a if bat else b)


def shuf(r, ans, wrong):
    opts = [ans]
    for w in wrong:
        if w not in opts and len(opts) < 5:
            opts.append(w)
    assert len(opts) == 5, (ans, wrong)
    r.shuffle(opts)
    return [str(o) for o in opts], str(opts.index(ans) + 1)


def ds(x):
    v = F(x) * 1000
    assert v.denominator == 1, x
    v = int(v)
    sg = "-" if v < 0 else ""
    v = abs(v)
    return (sg + "%d.%03d" % (v // 1000, v % 1000)).rstrip("0").rstrip(".")


def d2(x):
    """□.□□ 꼴 그대로(끝의 0도 씀): 6.50"""
    v = F(x) * 100
    assert v.denominator == 1
    v = int(v)
    return "%d.%02d" % (v // 100, v % 100)


def md(x, d):
    """분모를 d로 고정한 대분수 표기(약분하지 않음): 2[[3/7]], [[3/7]], 2"""
    x = F(x)
    n = x * d
    assert n.denominator == 1 and n >= 0
    n = int(n)
    w, k = divmod(n, d)
    if k == 0:
        return str(w)
    return ("%d" % w if w else "") + "[[%d/%d]]" % (k, d)


def mdp(x, d):
    return md(x, d).replace("[[", " ").replace("]]", "").strip()


def mcs(r, ans, wrong, d):
    """분수 값 보기(분모 d 고정 표기), 작은 값부터. 정답 자리는 ①~⑤에 고르게(문제 내용으로 정해 회차를 다시 만들어도 같음)."""
    import zlib
    cands = list(dict.fromkeys(w for w in wrong if w != ans and w > 0 and (w * d).denominator == 1))
    lows = [c for c in cands if c < ans] + [ans - F(k, d) for k in range(1, 9) if ans - F(k, d) > 0 and ans - F(k, d) not in cands]
    highs = [c for c in cands if c > ans] + [ans + F(k, d) for k in range(1, 9) if ans + F(k, d) not in cands]
    t = zlib.crc32(repr((str(ans), d, [str(w) for w in wrong])).encode()) % 5
    t = min(t, len(lows))
    opts = sorted(lows[:t] + [ans] + highs[:4 - t])
    sh = [md(o, d) for o in opts]
    assert len(set(sh)) == 5
    return sh, str(opts.index(ans) + 1)


def dec(r, lo, hi, places):
    while True:
        v = F(r.randint(int(lo * 10 ** places), int(hi * 10 ** places)), 10 ** places)
        if (v * 10 ** (places - 1)).denominator != 1:      # 마지막 자리가 0이 아니게
            return v


# ------------------------------------------------------------------ 선택형
def q1(r):
    d = r.randint(5, 12)
    a, b = r.randint(2, d - 1), r.randint(2, d - 1)
    if a + b <= d:
        a, b = d - 1, r.randint(2, d - 1)
    x, y = F(a, d), F(b, d)
    ans = x + y
    wrong = [F(a + b, 2 * d), F(a + b - d, d), ans + 1, F(a + b + 1, d), F(abs(a - b), d) if a != b else F(1, d)]
    ch, an = mcs(r, ans, wrong, d)
    return dict(type="mc", prompt="계산 결과는 얼마입니까?\n[[%d/%d]] + [[%d/%d]]" % (a, d, b, d), choices=ch, answer=an,
                why="분모는 그대로, 분자끼리 더하면 %d/%d = %s." % (a + b, d, mdp(ans, d)), topic="진분수의 덧셈", level="하")


def q2(r):
    x = dec(r, 1, 9, 2)
    y = dec(r, 0.5, 9, 1)
    ans = x + y
    wrong = [x + y / 10, x + y * 10 if x + y * 10 < 100 else ans + 1, ans + F(1, 10), ans - F(1, 10), ans + 1]
    ch, a = mc(r, ans, wrong, fmt=ds, lo=0)
    return dict(type="mc", prompt="계산 결과는 얼마입니까?\n%s + %s" % (ds(x), ds(y)), choices=ch, answer=a,
                why="소수점끼리 맞추어 같은 자리끼리 더하면 %s." % ds(ans), topic="소수의 덧셈", level="하")


def q3(r):
    while True:
        x = dec(r, 3, 9.9, 1)
        y = dec(r, 0.5, 2.99, 2)
        if x > y + 1:
            break
    ans = x - y
    # 받아내림 실수: 각 자리의 큰 수에서 작은 수를 뺌
    xi, yi = int(x * 100), int(y * 100)
    dg = [abs(int(c1) - int(c2)) for c1, c2 in zip("%04d" % xi, "%04d" % yi)]
    bad = F(int("".join(map(str, dg))), 100)
    wrong = [bad, ans + F(1, 10), ans - F(1, 10), x - y / 10, ans + 1]
    ch, a = mc(r, ans, wrong, fmt=ds, lo=0)
    return dict(type="mc", prompt="계산 결과는 얼마입니까?\n%s − %s" % (ds(x), ds(y)), choices=ch, answer=a,
                why="%s %s 생각하여 자리를 맞추어 빼면 %s." % (J(ds(x), "을/를"), J("%d.%02d" % (xi // 100, xi % 100), "으로/로"), ds(ans)), topic="소수의 뺄셈", level="하")


def q4(r):
    d = r.randint(4, 11)
    W = r.randint(3, 8)
    w, k = r.randint(1, W - 1), r.randint(1, d - 1)
    y = w + F(k, d)
    ans = W - y
    wrong = [F(W - w) + F(k, d), F(W - w), F(W - w - 1) + F(k, d), ans + 1, F(W - w - 1) + F(d - k, d + 0) + 1]
    ch, a = mcs(r, ans, [x for x in wrong if x > 0], d)
    return dict(type="mc", prompt="계산 결과는 얼마입니까?\n%d − %s" % (W, md(y, d)), choices=ch, answer=a,
                why="%d = %s 바꾸어 빼면 %s." % (W, J("%d[[%d/%d]]" % (W - 1, d, d), "으로/로"), mdp(ans, d)), topic="(자연수)−(분수)", level="하")


def q5(r):
    d = r.randint(5, 12)
    while True:
        w1, k1 = r.randint(3, 7), r.randint(1, d - 2)
        w2, k2 = r.randint(1, w1 - 1), r.randint(k1 + 1, d - 1)
        if w1 - w2 >= 2:
            break
    x, y = w1 + F(k1, d), w2 + F(k2, d)
    ans = x - y
    wrong = [F(w1 - w2) + F(k2 - k1, d), F(w1 - w2 - 1) + F(k2 - k1, d), ans + 1, F(w1 - w2) + F(d + k1 - k2, d), ans - F(1, d)]
    ch, a = mcs(r, ans, wrong, d)
    return dict(type="mc", prompt="계산 결과는 얼마입니까?\n%s − %s" % (md(x, d), md(y, d)), choices=ch, answer=a,
                why="분수끼리 뺄 수 없으므로 1을 받아내려 %d[[%d/%d]] − %s = %s." % (w1 - 1, d + k1, d, md(y, d), mdp(ans, d)), topic="받아내림이 있는 대분수의 뺄셈", level="중")


def q6(r):
    d = r.randint(5, 11)
    a = F(r.randint(1, d - 1), d) + r.randint(1, 2)
    res = F(r.randint(1, d - 1), d) + r.randint(1, 3)
    x = res + a
    ans = x + a
    wrong = [x, res, res + a + a + 1 if False else ans - 1, ans + F(1, d), x - a + 1]
    ch, an = mcs(r, ans, wrong, d)
    return dict(type="mc", prompt="어떤 수에 %s 더해야 할 것을 잘못하여 뺐더니 %s 되었습니다. 바르게 계산한 값은 얼마입니까?" % (J(md(a, d), "을/를"), J(md(res, d), "이/가")),
                choices=ch, answer=an, why="어떤 수 = %s + %s = %s. 바르게 계산하면 %s + %s = %s." % (mdp(res, d), mdp(a, d), mdp(x, d), mdp(x, d), mdp(a, d), mdp(ans, d)),
                topic="어떤 수 구하기(분수)", level="중")


def q7(r):
    while True:
        d = r.randint(6, 13)
        a = r.randint(2, d - 1)
        k = r.randint(1, d - 1)
        lim = 1 + F(k, d)
        sols = [m for m in range(1, 100) if F(a, d) + F(m, d) < lim]
        if 3 <= len(sols) <= 12:
            break
    ans = len(sols)
    ch, an = mc(r, ans, [ans + 1, ans - 1, ans + 2, d + k - 1, ans - 2], lo=0)
    return dict(type="mc", prompt="□ 안에 들어갈 수 있는 자연수는 모두 몇 개입니까?\n[[%d/%d]] + [[□/%d]] < %s" % (a, d, d, md(lim, d)),
                choices=[c + "개" for c in ch], answer=an, why="%s = %d/%d이므로 %d + □ < %d → □ = 1, …, %d." % (mdp(lim, d), d + k, d, a, d + k, sols[-1]),
                topic="분수의 덧셈과 크기 비교", level="중")


def q8(r):
    x = dec(r, 1.2, 4.9, 2)
    y = dec(r, 0.3, 1.1, 1)
    if y >= x:
        return q8(r)
    longer = r.choice([True, False])
    other = x + y if longer else x - y
    ans = x + other
    wrong = [x + y, x - y if not longer else x + x - y, ans + F(1, 10), ans - F(1, 10), 2 * x]
    ch, a = mc(r, ans, wrong, fmt=ds, lo=0)
    return dict(type="mc", prompt="빨간색 테이프는 %sm이고, 파란색 테이프는 빨간색 테이프보다 %sm 더 %s. 두 테이프의 길이의 합은 몇 m입니까?" % (ds(x), ds(y), "깁니다" if longer else "짧습니다"),
                choices=[c + "m" for c in ch], answer=a, why="파란색 테이프 %s %s %s = %s(m). 합 %s + %s = %s(m)." % (ds(x), "+" if longer else "−", ds(y), ds(other), ds(x), ds(other), ds(ans)),
                topic="소수의 덧셈과 뺄셈의 활용", level="중")


def q9(r):
    while True:
        cards = r.sample(range(0, 10), 3)
        nums = sorted({F(p[0] * 100 + p[1] * 10 + p[2], 100) for p in itertools.permutations(cards)})
        if len(nums) == 6 and 0 in cards:
            break
    op = r.choice(["합", "차"])
    big, small = nums[-1], nums[0]
    ans = big + small if op == "합" else big - small
    wrong = [nums[-2] + small if op == "합" else nums[-2] - small, big + nums[1] if op == "합" else big - nums[1], ans + F(1, 10), ans - F(1, 100), big]
    ch, a = mc(r, ans, wrong, fmt=ds, lo=0)
    return dict(type="mc", prompt="숫자 카드 %s □.□□의 □ 안에 한 번씩 모두 써넣어 소수를 만들려고 합니다. 만들 수 있는 가장 큰 수와 가장 작은 수의 %s 얼마입니까?" % (", ".join(map(str, cards[:2])) + ", " + J(cards[2], "을/를"), J(op, "은/는")),
                choices=ch, answer=a, why="가장 큰 수 %s, 가장 작은 수 %s → %s %s %s = %s." % (d2(big), d2(small), d2(big), "+" if op == "합" else "−", d2(small), ds(ans)),
                topic="수 카드로 만든 소수의 계산", level="상")


def q10(r):
    while True:
        d = r.randint(7, 15)
        n1, n2 = sorted(r.sample(range(1, d), 2), reverse=True)
        S, D = n1 + n2, n1 - n2
        if S > d:
            break
    big = r.choice([True, False])
    ans = F(n1 if big else n2, d)
    wrong = [F(n2 if big else n1, d), F(S, d) - 1 if S > d else F(1, d), F(D, d), F((S - D) // 2 + 1, d), F(n1 + 1, d)]
    ch, a = mcs(r, ans, [w for w in wrong if 0 < w < 1], d)
    return dict(type="mc", prompt="분모가 %d인 두 진분수가 있습니다. 두 분수의 합은 %s이고 차는 [[%d/%d]]입니다. 두 진분수 중 %s 분수는 어느 것입니까?" % (d, md(F(S, d), d), D, d, "큰" if big else "작은"),
                choices=ch, answer=a, why="분자의 합이 %d, 차가 %d이므로 두 분자는 %d, %d." % (S, D, n1, n2), topic="합과 차로 분수 찾기", level="상")


def q11(r):
    Ls = [dec(r, 1.5, 4.9, 2) for _ in range(3)]
    o = dec(r, 0.1, 0.49, 2)
    ans = sum(Ls) - 2 * o
    wrong = [sum(Ls), sum(Ls) - o, sum(Ls) - 3 * o, ans + F(1, 10), ans - F(1, 10)]
    ch, a = mc(r, ans, wrong, fmt=ds, lo=0)
    return dict(type="mc", prompt="길이가 %sm, %sm, %sm인 색 테이프 3장을 %sm씩 겹치게 한 줄로 이어 붙였습니다. 이어 붙인 색 테이프의 전체 길이는 몇 m입니까?" % (ds(Ls[0]), ds(Ls[1]), ds(Ls[2]), ds(o)),
                choices=[c + "m" for c in ch], answer=a, why="세 장의 합 %s m에서 겹친 2군데 %s m, %s m를 빼면 %s m." % (ds(sum(Ls)), ds(o), ds(o), ds(ans)),
                topic="이어 붙인 길이", level="상")


def q12(r):
    while True:
        d = r.randint(5, 9)
        vals = sorted(set(F(r.randint(d + 1, 5 * d), d) for _ in range(4)))
        if len(vals) == 4 and all((v * d) % d for v in vals):
            break
    kind = r.choice(["큰", "작은"])
    pairs = list(itertools.combinations(vals, 2))
    if kind == "큰":
        ans = vals[-1] - vals[0]
        wrong = [vals[-1] - vals[1], vals[-2] - vals[0], vals[-1] + vals[0]]
    else:
        ans = min(b - a for a, b in pairs)
        wrong = [vals[1] - vals[0], vals[-1] - vals[-2], vals[2] - vals[1], vals[-1] - vals[0]]
    ch, a = mcs(r, ans, [w for w in wrong if w != ans], d)
    shown = [md(v, d) if r.random() < .6 else "[[%d/%d]]" % (v * d, d) for v in vals]
    r.shuffle(shown)
    return dict(type="mc", prompt="다음 네 수 중에서 두 수를 골라 차를 구하려고 합니다. 차가 가장 %s 때의 차는 얼마입니까?\n%s" % (kind.replace("큰", "클").replace("작은", "작을"), ",   ".join(shown)),
                choices=ch, answer=a, why="크기 순서로 놓으면 %s. 가장 %s 차는 %s." % (", ".join(mdp(v, d) for v in vals), kind, mdp(ans, d)), topic="분수의 뺄셈의 활용", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    x = dec(r, 2, 8.9, 2)
    a = dec(r, 0.6, 3.9, 1)
    if x - a <= 0:
        return s13(r)
    res = x + a                # 빼야 할 것을 더한 결과
    ans = x - a
    return dict(type="short", prompt="어떤 수에서 %s 빼야 할 것을 잘못하여 더했더니 %s 되었습니다. 바르게 계산한 값을 구하시오." % (J(ds(a), "을/를"), J(ds(res), "이/가")),
                answer=ds(ans), accept=[], why="어떤 수 = %s − %s = %s. %s − %s = %s." % (ds(res), ds(a), ds(x), ds(x), ds(a), ds(ans)), topic="어떤 수 구하기(소수)", level="중상")


def s14(r):
    d = r.randint(5, 10)
    while True:
        L = r.randint(5, 9)
        a = r.randint(1, 2) + F(r.randint(1, d - 1), d)
        b = r.randint(1, 3) + F(r.randint(1, d - 1), d)
        ans = L - a - b
        if ans > 0 and ans.denominator != 1:
            break
    mid = L - a
    prompt = "길이가 %dm인 끈이 있습니다. 상자를 묶는 데 %sm를 사용하고, 리본을 만드는 데 %sm를 사용하였습니다. 남은 끈은 몇 m인지 구하시오. (풀이 과정을 쓰시오.)" % (L, md(a, d), md(b, d))
    return dict(type="essay", prompt=prompt, answer="%s m" % mdp(ans, d), h=40,
                model="%d − %s = %s(m), %s − %s = %s(m)." % (L, mdp(a, d), mdp(mid, d), mdp(mid, d), mdp(b, d), mdp(ans, d)),
                keyPoints=["%d − %s = %s" % (L, mdp(a, d), mdp(mid, d)), "답 %s m" % mdp(ans, d)],
                rubric=[{"text": "남은 끈의 길이를 구하는 식을 세움: %d − %s − %s" % (L, mdp(a, d), mdp(b, d)), "points": 2},
                        {"text": "중간 계산을 바르게 함: %d − %s = %s (또는 사용한 길이의 합 %s + %s = %s)" % (L, mdp(a, d), mdp(mid, d), mdp(a, d), mdp(b, d), mdp(a + b, d)), "points": 3}, {"text": "남은 끈 %s m" % mdp(ans, d), "points": 3}],
                topic="대분수의 뺄셈의 활용", level="중상")


def s15(r):
    while True:
        a, b, c = r.randint(1, 6), r.randint(11, 19), r.randint(3, 9)
        g = F(a) + F(b, 10) + F(c, 100)
        k = dec(r, 0.5, 2.9, 2)
        n = g - k
        if n > 0:
            break
    tot = g + n
    prompt = ("가는 1이 %d개, 0.1이 %d개, 0.01이 %d개인 수이고, 나는 가보다 %s 작은 수입니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 가와 나를 각각 구하시오.\n(2) 가와 나의 합을 구하시오." % (a, b, c, ds(k)))
    return dict(type="essay", prompt=prompt, answer="(1) 가 = %s, 나 = %s (2) %s" % (ds(g), ds(n), ds(tot)), h=46,
                model="(1) 0.1이 %d개는 %s이므로 가 = %d + %s + %s = %s. 나 = %s − %s = %s. (2) %s + %s = %s." % (b, ds(F(b, 10)), a, ds(F(b, 10)), ds(F(c, 100)), ds(g), ds(g), ds(k), ds(n), ds(g), ds(n), ds(tot)),
                keyPoints=["가 = %s" % ds(g), "나 = %s" % ds(n), "합 %s" % ds(tot)],
                rubric=[{"text": "(1) 가 = %s" % ds(g), "points": 3}, {"text": "(1) 나 = %s − %s = %s" % (ds(g), ds(k), ds(n)), "points": 3},
                        {"text": "(2) 합 %s" % ds(tot), "points": 4}],
                topic="소수의 덧셈과 뺄셈", level="상")


def s16(r):
    d = r.choice([7, 8, 9, 10, 11, 12])
    while True:
        cards = r.sample(range(1, min(d, 10)), 4)
        forms = sorted({(w + F(n, d), w, n) for w, n in itertools.permutations(cards, 2)})
        mx_, mn_ = forms[-1], forms[0]
        if mx_[2] + mn_[2] > d:        # 더할 때 받아올림이 생기게
            break
    ans = mx_[0] + mn_[0]
    s = sorted(cards)
    assert mx_[1:] == (s[-1], s[-2]) and mn_[1:] == (s[0], s[1])
    cs = ", ".join(map(str, cards[:3])) + ", " + J(cards[3], "이/가")
    prompt = ("숫자 카드 %s 있습니다. 이 중 2장을 골라 □[[□/%d]] 꼴의 분모가 %d인 대분수를 만들려고 합니다. 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 만들 수 있는 가장 큰 대분수와 가장 작은 대분수를 각각 구하시오.\n(2) (1)에서 구한 두 대분수의 합을 구하시오.") % (cs, d, d)
    big_s, small_s = mdp(mx_[0], d), mdp(mn_[0], d)
    return dict(type="essay", prompt=prompt, answer="(1) %s, %s (2) %s" % (big_s, small_s, mdp(ans, d)), h=60,
                model="(1) 자연수 부분이 클수록 크므로 가장 큰 대분수는 %s, 가장 작은 대분수는 %s. (2) 자연수끼리 %d + %d = %d, 분수끼리 %d/%d + %d/%d = %d/%d = 1 %d/%d이므로 합은 %s." % (
                    big_s, small_s, mx_[1], mn_[1], mx_[1] + mn_[1], mx_[2], d, mn_[2], d, mx_[2] + mn_[2], d, mx_[2] + mn_[2] - d, d, mdp(ans, d)),
                keyPoints=["가장 큰 대분수 %s" % big_s, "가장 작은 대분수 %s" % small_s, "받아올림", "합 %s" % mdp(ans, d)],
                rubric=[{"text": "(1) 가장 큰 대분수 %s" % big_s, "points": 3}, {"text": "(1) 가장 작은 대분수 %s" % small_s, "points": 3},
                        {"text": "(2) 분수 부분의 합 %s 1과 %s 받아올려 계산함" % (J("[[%d/%d]]" % (mx_[2] + mn_[2], d), "을/를"), J("[[%d/%d]]" % (mx_[2] + mn_[2] - d, d), "으로/로")), "points": 4},
                        {"text": "(2) 합 %s" % mdp(ans, d), "points": 4}],
                topic="수 카드로 만든 대분수의 덧셈", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
