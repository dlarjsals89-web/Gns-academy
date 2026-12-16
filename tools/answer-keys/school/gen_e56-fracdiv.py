#!/usr/bin/env python3
"""초6-01 분수의 나눗셈 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 5)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from e56_util import *

# ==== 정답 번호를 ①~⑤에 고르게 (B팀 · common.py 는 그대로 두고 이 단원 안에서 감싼다) ====
# 지금까지 가장 덜 나온 번호를 정답 자리로 정하고, 정답보다 작은 오답 k개 · 큰 오답 4−k개를 고른다(앞에 적힌 '실수 유형' 오답이 먼저 쓰인다).
_mc_common = mc
_POS = [0, 0, 0, 0, 0]


def _pick(r, feas):
    feas = list(feas)
    m = min(_POS[k] for k in feas)
    c = [k for k in feas if _POS[k] == m]
    k = r.choice(c) if r is not None else c[0]
    _POS[k] += 1
    return k


def note(an):
    """손으로 짠 보기의 정답 번호도 세어 두어 다른 문항이 균형을 맞추게 한다."""
    _POS[int(an) - 1] += 1
    return an


def bsorted(r, ans, cands, key=lambda v: v):
    """값(또는 key) 순서로 늘어놓는 보기: (보기 5개, 정답 번호)."""
    used, lows, highs = [ans], [], []
    for c in cands:
        if c in used or key(c) == key(ans):
            continue
        used.append(c)
        (lows if key(c) < key(ans) else highs).append(c)
    feas = [k for k in range(5) if k <= len(lows) and 4 - k <= len(highs)]
    assert feas, ("보기가 모자람", ans, cands)
    k = _pick(r, feas)
    return sorted(lows[:k] + highs[:4 - k] + [ans], key=key), str(k + 1)


def _bmc(r, ans, cands, fmt=None, lo=None, hi=None):
    if fmt is None:
        fmt = fs
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    opts, a = bsorted(r, ans, [c for c in cands if isinstance(c, (int, F)) and not isinstance(c, bool) and ok(c)])
    shown = [fmt(o) for o in opts]
    assert len(set(shown)) == 5 and opts.count(ans) == 1, ("보기 중복", shown)
    return shown, a


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    """common.mc 와 같은 모양. 수 보기는 모자라는 쪽에 '정답 ± 한 칸' 값을 덧붙인다(자연수 답이면 자연수만, 0·음수 없음)."""
    if keep_order or not isinstance(ans, (int, F)) or isinstance(ans, bool):
        ch, a = _mc_common(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
        note(a)
        return ch, a
    wrong = list(wrong)
    if isinstance(ans, int) or F(ans).denominator == 1 and all(F(w).denominator == 1 for w in wrong if isinstance(w, (int, F))):
        u = 1
    else:
        u = F(1, F(ans).denominator) if F(ans).denominator > 1 else F(1, 2)
    floor = 0 if (lo is None or lo >= 0) else lo
    extra = [e for k in range(1, 7) for e in (ans + u * k, ans - u * k) if e > floor]
    if u != 1:
        extra += [e for e in (ans + 1, ans - 1, ans + 2) if e > floor]
    return _bmc(r, ans, wrong + extra, fmt=fmt, lo=lo, hi=hi)


def shuffled(r, ans, wrongs):
    """문자열 보기: 오답은 섞고, 정답 자리는 덜 나온 번호로."""
    opts = [ans]
    for w in wrongs:
        if w not in opts:
            opts.append(w)
        if len(opts) == 5:
            break
    assert len(opts) == 5, ("보기 부족", ans, wrongs)
    rest = opts[1:]
    r.shuffle(rest)
    k = _pick(r, range(5))
    rest.insert(k, ans)
    return rest, str(k + 1)


smc = shuffled


def by_key(ans, wrongs, key):
    return bsorted(None, ans, wrongs, key)
# ==== (정답 번호 고르게 끝) ====


META = dict(unit="e56-fracdiv", tag="초6-01", title="분수의 나눗셈", grade="초6")




def jq(txt, x, a, b):
    """풀이·채점기준용 '3/4', '2 1/3' 뒤 조사 — 분수는 '4분의 3'으로 읽으므로 분자 기준(e56_util.jo 는 [[ ]] 표기일 때만 분자를 본다)."""
    return txt + jo(mx(x), a, b)[len(mx(x)):]


def proper(r, dens=(3, 4, 5, 6, 7, 8, 9)):
    while True:
        d = r.choice(dens); n = r.randint(1, d - 1)
        if gcd(n, d) == 1:
            return F(n, d)


def q1(r):
    a = proper(r); n = r.randint(2, 7)
    ans = a / n
    assert ans * n == a
    ch, k = mc(r, ans, [a * n, F(a.numerator, a.denominator + n), F(n, a.numerator * a.denominator) if a.numerator * a.denominator > n else F(a.numerator * n, a.denominator + 1), F(a.numerator, a.denominator * (n + 1))], fmt=mx, lo=0)
    return dict(type="mc", prompt="다음을 계산한 값은?\n%s ÷ %d" % (mx(a), n), choices=ch, answer=k,
                why="%s ÷ %d = %s × [[1/%d]] = %s" % (plain(a), n, plain(a), n, mxp(ans)), topic="(분수)÷(자연수)", level="하")


def q2(r):
    while True:
        m, n = r.randint(5, 30), r.randint(3, 9)
        if m % n:
            break
    ans = F(m, n)
    ch, k = mc(r, ans, [F(n, m), F(m // n) + F(n, m) if n < m else F(m + 1, n), F(m, n) + 1, F(m - 1, n), F(m, n + 1)], fmt=mx, lo=0)
    return dict(type="mc", prompt="리본 %d m를 %d명이 똑같이 나누어 가지려고 합니다. 한 사람이 가지는 리본은 몇 m입니까?" % (m, n),
                choices=ch, answer=k, why="%d ÷ %d = [[%d/%d]] = %s (m)" % (m, n, m, n, mxp(ans)), topic="(자연수)÷(자연수)의 몫을 분수로", level="하")


def q3(r):
    while True:
        a = F(r.randint(1, 3)) + proper(r, (2, 3, 4, 5, 6))
        b = proper(r, (2, 3, 4, 5, 6, 8, 9, 10, 12))
        ans = a / b
        if ans.denominator <= 12 and ans != int(a) + (a - int(a)) / b:
            break
    w = int(a); fr = a - w
    assert ans * b == a
    ch, k = mc(r, ans, [w + fr / b, a * b, b / a, F(w * b.denominator + fr.numerator, b.numerator * fr.denominator) if fr.denominator == b.denominator else ans + 1, ans - F(1, ans.denominator)], fmt=mx, lo=0)
    return dict(type="mc", prompt="다음을 계산한 값은?\n%s ÷ %s" % (mx(a), mx(b)), choices=ch, answer=k,
                why="대분수를 가분수로: %s × %s = %s" % (plain(a), plain(1 / b), mxp(ans)), topic="(대분수)÷(분수)", level="하")


def q4(r):
    while True:
        b = proper(r, (3, 4, 5, 6, 7, 8, 9, 10))
        cnt = r.randint(6, 40)
        tot = cnt * b
        if tot.denominator == 1 and 3 <= tot <= 30 and b.numerator > 1:
            break
    tot = int(tot)
    ans = cnt
    assert F(tot) / b == ans
    wrong = [int(tot * b) if (tot * b).denominator == 1 else tot * b.denominator, tot * b.denominator, tot * b.numerator, ans + 1, ans - 1]
    ch, k = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="물 %d L를 한 병에 %s L씩 나누어 담으려고 합니다. 필요한 병은 몇 개입니까?" % (tot, mx(b)), choices=ch, answer=k,
                why="%d ÷ %s = %d × [[%d/%d]] = %d (개)" % (tot, plain(b), tot, b.denominator, b.numerator, ans), topic="(자연수)÷(분수)", level="하")


def q5(r):
    kind = r.choice(["큰", "작은"])
    while True:
        exprs = []
        for _ in range(5):
            a = F(r.randint(1, 4)) + proper(r, (2, 3, 4, 5)) if r.random() < .5 else proper(r, (3, 4, 5, 6, 7, 8))
            b = proper(r, (2, 3, 4, 5, 6))
            exprs.append((a, b, a / b))
        vals = [e[2] for e in exprs]
        best = max(vals) if kind == "큰" else min(vals)
        if len(set(vals)) == 5 and vals.count(best) == 1:
            break
    strs = ["%s ÷ %s" % (mx(a), mx(b)) for a, b, _ in exprs]
    ans = strs[vals.index(best)]
    ch, k = smc(r, ans, [s for s in strs if s != ans])
    return dict(type="mc", prompt="계산 결과가 가장 %s 것은?" % kind, choices=ch, answer=k,
                why="계산 결과: " + ", ".join("%s ÷ %s → %s" % (mxp(a), plain(b), mxp(v)) for a, b, v in exprs), topic="분수의 나눗셈 크기 비교", level="중")


def q6(r):
    while True:
        a = F(r.randint(2, 6)) + proper(r, (2, 3, 4, 5, 6))
        b = proper(r, (3, 4, 5, 6, 7))
        q = a / b
        if q.denominator > 1 and 4 <= q <= 30:
            break
    cnt = sum(1 for x in range(1, 100) if x < q)
    assert cnt == q.numerator // q.denominator
    ch, k = mc(r, cnt, [cnt + 1, cnt - 1, cnt + 2, int(a * b) if a * b >= 1 else cnt - 2], lo=0)
    return dict(type="mc", prompt="□ 안에 들어갈 수 있는 자연수는 모두 몇 개입니까?\n□ < %s ÷ %s" % (mx(a), mx(b)), choices=ch, answer=k,
                why="%s ÷ %s = %s 이므로 □는 1부터 %d까지 %d개" % (plain(a), plain(b), mxp(q), cnt, cnt), topic="분수의 나눗셈과 수의 범위", level="중")


def q7(r):
    while True:
        L = proper(r, (3, 4, 5, 6, 7, 8))
        per = F(r.randint(1, 4)) + proper(r, (2, 3, 4, 5))
        W = L * per
        if W.denominator > 1 and W.denominator <= 20:
            break
    ans = W / L
    assert ans == per
    ch, k = mc(r, ans, [L / W, W * L, ans + F(1, ans.denominator), ans - F(1, ans.denominator), W + L], fmt=mx, lo=0)
    return dict(type="mc", prompt="굵기가 일정한 철근 %s m의 무게가 %s kg입니다. 이 철근 1 m의 무게는 몇 kg입니까?" % (mx(L), mx(W)), choices=ch, answer=k,
                why="%s ÷ %s = %s (kg)" % (mxp(W), plain(L), mxp(ans)), topic="분수의 나눗셈 활용", level="중")


def q8(r):
    while True:
        base = F(r.randint(2, 9)) + (proper(r, (2, 3, 4, 5)) if r.random() < .6 else 0)
        h = F(r.randint(2, 8)) + proper(r, (2, 3, 4, 5))
        S = base * h / 2
        if S.denominator > 1 and S.denominator <= 30:
            break
    ans = S * 2 / base
    assert ans == h and base * ans / 2 == S
    ch, k = mc(r, ans, [S / base, S * base, h * 2, h / 2], fmt=mx, lo=0)
    return dict(type="mc", prompt="넓이가 %s cm^2이고 밑변의 길이가 %s cm인 삼각형의 높이는 몇 cm입니까?" % (mx(S), mx(base)), choices=ch, answer=k,
                why="높이 = (넓이) × 2 ÷ (밑변) = %s × 2 ÷ %s = %s (cm)" % (mxp(S), mxp(base), mxp(ans)), topic="도형과 분수의 나눗셈", level="중")


def q9(r):
    while True:
        p = proper(r, (3, 4, 5))
        W = F(r.randint(2, 6)) + proper(r, (2, 3, 4, 5))
        C = proper(r, (3, 4, 5, 6, 8))
        A = W + C
        B = W * (1 - p) + C
        if (A - B).denominator <= 30 and B.denominator <= 30 and A.denominator <= 30:
            break
    Wc = (A - B) / p
    ans = A - Wc
    assert Wc == W and ans == C and ans > 0
    ch, k = mc(r, ans, [A - (A - B), Wc, A - B, A - B * p if A - B * p > 0 else ans + 1, ans + F(1, ans.denominator)], fmt=mx, lo=0)
    prompt = ("물이 가득 들어 있는 물통의 무게를 재었더니 %s kg이었습니다. 물의 %s만큼을 마신 뒤 다시 재었더니 %s kg이었습니다. 빈 물통의 무게는 몇 kg입니까?" % (mx(A), mx(p), mx(B)))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="마신 물 %s kg이 전체 물의 %s이므로 물 전체는 %s ÷ %s = %s (kg). 빈 물통은 %s − %s = %s (kg)" % (mxp(A - B), plain(p), mxp(A - B), plain(p), mxp(Wc), mxp(A), mxp(Wc), mxp(ans)),
                topic="분수의 나눗셈 활용(전체 구하기)", level="상")


def q10(r):
    kind = r.choice(["큰", "작은"])
    while True:
        cards = sorted(r.sample(range(1, 10), 3))
        dv = proper(r, (3, 4, 5, 7))
        mix, raw = [], {}
        for w, n, d in itertools.permutations(cards, 3):
            if n < d:
                mix.append(w + F(n, d)); raw[w + F(n, d)] = "%d %d/%d" % (w, n, d)
        v = max(mix) if kind == "큰" else min(mix)
        ans = v / dv
        if len(mix) >= 2 and ans.denominator > 1 and ans.denominator <= 40:
            break
    other = min(mix) if kind == "큰" else max(mix)
    wrong = [other / dv, v * dv, dv / v, sorted(mix)[1] / dv if len(mix) > 2 else ans + 1, ans + 1]
    ch, k = mc(r, ans, wrong, fmt=mx, lo=0)
    prompt = ("수 카드 %s 3장을 한 번씩만 모두 사용하여 가장 %s 대분수를 만들었습니다. 만든 대분수를 %s 나눈 몫은?" % (", ".join(map(str, cards)), kind, jo(mx(dv), "으로", "로")))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="가장 %s 대분수는 %s이고 %s ÷ %s = %s" % (kind, raw[v], raw[v], plain(dv), mxp(ans)), topic="수 카드와 분수의 나눗셈", level="상")


def q11(r):
    pairs = [(A, B) for A in range(3, 31) for B in range(A, 41) if (A * B) % (A + B) == 0 and A != B]
    while True:
        A, B = r.choice(pairs)
        dA = r.randint(2, A - 1); dB = r.randint(2, B - 1)
        if F(dA, A).denominator > 1 and F(dB, B).denominator > 1 and F(dA, A) != F(dB, B):
            break
    rateA = F(dA, A) / dA; rateB = F(dB, B) / dB
    assert rateA == F(1, A) and rateB == F(1, B)
    ans = 1 / (rateA + rateB)
    assert ans.denominator == 1
    ans = int(ans)
    ch, k = mc(r, ans, [(A + B) // 2, A + B, B - A, ans + 1, ans - 1], lo=0)
    prompt = ("어떤 일을 가는 전체의 %s 하는 데 %d일, 나는 전체의 %s 하는 데 %d일이 걸립니다. 두 사람이 매일 일정한 빠르기로 함께 일하면 이 일을 모두 끝내는 데 며칠이 걸립니까?"
              % (jo(mx(F(dA, A)), "을", "를"), dA, jo(mx(F(dB, B)), "을", "를"), dB))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="가는 하루에 %s ÷ %d = [[1/%d]], 나는 [[1/%d]]. 함께 하루에 [[1/%d]] + [[1/%d]] = %s이므로 1 ÷ %s = %d (일)" % (plain(F(dA, A)), dA, A, B, A, B, plain(rateA + rateB), plain(rateA + rateB), ans),
                topic="일의 양과 분수의 나눗셈", level="상")


def q12(r):
    while True:
        c = r.choice([6, 8, 9, 10, 12])
        b = r.choice([x for x in (2, 3, 4, 5, 6) if c % x == 0])
        a = r.randint(1, b * 3)
        if gcd(a, b) != 1 or a % b == 0:
            continue
        val = F(a, b)
        sols = [x for x in range(1, c) if (val / F(x, c)).denominator == 1]
        if 2 <= len(sols) <= 5:
            break
    ans = sum(sols)
    ch, k = mc(r, ans, [ans - sols[0], ans - sols[-1], ans + c, len(sols), ans + 1], lo=0)
    prompt = ("1부터 %d까지의 자연수 중에서 □ 안에 넣었을 때, %s ÷ [[□/%d]]의 몫이 자연수가 되게 하는 수를 모두 더하면 얼마입니까?" % (c - 1, mx(val), c))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="%s ÷ [[□/%d]] = %s ÷ □ 이므로 □는 %s의 약수이면서 %d보다 작은 수: %s → 합 %d" % (plain(val), c, plain(val * c), plain(val * c), c, ", ".join(map(str, sols)), ans),
                topic="몫이 자연수가 되는 조건", level="상")


def s13(r):
    while True:
        d = proper(r, (3, 4, 5, 6, 7, 8))
        x = F(r.randint(1, 5)) + proper(r, (2, 3, 4, 5, 6))
        wrongv = x * d
        ans = x / d
        if wrongv.denominator <= 40 and ans.denominator <= 40:
            break
    assert (wrongv / d) / d == ans
    return dict(type="short", prompt="어떤 수를 %s 나누어야 할 것을 잘못하여 곱했더니 %s 되었습니다. 바르게 계산한 값을 구하시오." % (jo(mx(d), "으로", "로"), jo(mx(wrongv), "이", "가")),
                answer=mxp(ans), accept=acc_fr(ans), why="어떤 수 = %s ÷ %s = %s, 바른 값 = %s ÷ %s = %s" % (mxp(wrongv), plain(d), mxp(x), mxp(x), plain(d), mxp(ans)),
                topic="잘못 계산한 식", level="중")


def s14(r):
    while True:
        Lg = proper(r, (3, 4, 5, 6))
        per = F(r.randint(6, 18)) + (proper(r, (2, 3, 4, 5)) if r.random() < .5 else 0)
        Wd = Lg * per
        Dd = r.randint(20, 120)
        need = Dd / per
        if Wd.denominator > 1 and Wd.denominator <= 30 and 1 < need.denominator <= 6:
            break
    assert need * per == Dd
    prompt = "휘발유 %s L로 %s km를 가는 자동차가 있습니다. 이 자동차가 같은 빠르기로 %d km를 가려면 휘발유는 몇 L가 필요합니까?" % (mx(Lg), mx(Wd), Dd)
    model = ("휘발유 1 L로 가는 거리는 %s ÷ %s = %s (km)입니다. 따라서 %d km를 가는 데 필요한 휘발유는 %d ÷ %s = %s (L)입니다."
             % (mxp(Wd), plain(Lg), mxp(per), Dd, Dd, mxp(per), mxp(need)))
    return ess(prompt, mxp(need) + " L", model,
               [("휘발유 1 L로 가는 거리를 구하는 식 %s ÷ %s 세움" % (mxp(Wd), jq(plain(Lg), Lg, "을", "를")), 3), ("1 L로 가는 거리 %s km" % mxp(per), 2),
                ("필요한 휘발유 %d ÷ %s = %s L" % (Dd, mxp(per), mxp(need)), 3)], h=46, topic="분수의 나눗셈 활용(두 단계)", level="중상")


def s15(r):
    while True:
        r1 = F(r.randint(1, 3)) + proper(r, (2, 3, 4, 5))
        r2 = proper(r, (2, 3, 4, 5, 6))
        t1 = r.randint(6, 24)
        Cap = r1 * t1
        net = r1 - r2
        if r2 < r1 and Cap.denominator == 1 and Cap <= 60 and net > 0:
            t2 = Cap / net
            if t2.denominator <= 6 and t2 != t1:
                break
    Cap = int(Cap)
    assert Cap / r1 == t1 and t2 * net == Cap
    head = "들이가 %d L인 빈 물통에 1분에 %s L씩 물이 나오는 수도로 물을 받으려고 합니다. 다음 물음에 답하시오." % (Cap, mx(r1))
    p1 = "물통을 가득 채우는 데 몇 분이 걸리는지 구하시오."
    p2 = "물통 바닥에 구멍이 나서 1분에 %s L씩 물이 샌다면, 물통을 가득 채우는 데 몇 분이 걸리는지 구하시오." % mx(r2)
    model = ("(1) %d ÷ %s = %d (분). (2) 1분 동안 실제로 차는 물은 %s − %s = %s (L)이므로 %d ÷ %s = %s (분)."
             % (Cap, mxp(r1), t1, mxp(r1), mxp(r2), mxp(net), Cap, mxp(net), mxp(t2)))
    return ess2(head, p1, p2, "(1) %d분 (2) %s분" % (t1, mxp(t2)), model,
                [("(1) 식 %d ÷ %s 세움" % (Cap, jq(mxp(r1), r1, "을", "를")), 2), ("(1) %d분" % t1, 2),
                 ("(2) 1분 동안 차는 물 %s L를 구함" % mxp(net), 3), ("(2) %s분" % mxp(t2), 3)], h=58, topic="분수의 나눗셈 활용(들이)", level="상")


def s16(r):
    nb = r.choice([2, 3, 3])
    opts = [(F(2, 3), k) for k in range(1, 10 if nb == 3 else 20)] + [(F(3, 4), k) for k in range(1, 4 if nb == 3 else 12)] + \
           [(F(3, 5), k) for k in (1, 2)] + [(F(4, 5), k) for k in (1, 2)] + [(F(2, 5), k) for k in (1, 2)] + [(F(1, 2), k) for k in range(3, 25)]
    p, k = r.choice(opts)
    H = k * p.denominator ** nb
    hs = [H * p ** i for i in range(1, nb + 1)]
    assert all(x.denominator == 1 for x in hs)
    hs = [int(x) for x in hs]
    back = F(hs[-1])
    for _ in range(nb):
        back = back / p
    assert back == H
    dist = H + 2 * sum(hs[:-1]) + hs[-1]
    nth = {2: "두", 3: "세"}[nb]
    head = ("어떤 공은 떨어진 높이의 %s만큼 튀어 오릅니다. 이 공을 어떤 높이에서 떨어뜨렸더니 %s 번째로 튀어 오른 높이가 %d cm였습니다. 다음 물음에 답하시오."
            % (mx(p), nth, hs[-1]))
    p1 = "공을 처음 떨어뜨린 높이는 몇 cm인지 구하시오."
    p2 = "공을 떨어뜨린 때부터 %s 번째로 튀어 올라 가장 높은 곳에 이를 때까지 공이 움직인 거리는 모두 몇 cm인지 구하시오." % nth
    chain = [hs[-1]] + hs[::-1][1:] + [H]
    steps = ", ".join("%d ÷ %s = %d" % (chain[i], plain(p), chain[i + 1]) for i in range(nb))
    downs = [H] + hs[:-1]
    model = ("(1) 튀어 오른 높이를 거꾸로 %s 나누면 %s이므로 처음 높이는 %d cm. "
             "(2) 내려간 거리 %s, 올라간 거리 %s 이므로 모두 %d (cm)."
             % (jq(plain(p), p, "으로", "로"), steps, H, " + ".join(map(str, downs)), " + ".join(map(str, hs)), dist))
    assert sum(downs) + sum(hs) == dist
    return ess2(head, p1, p2, "(1) %d cm (2) %d cm" % (H, dist), model,
                [("(1) 튀어 오른 높이를 거꾸로 %s 나누어 차례로 구함 (%s)" % (jq(plain(p), p, "으로", "로"), ", ".join(map(str, chain[1:-1] or [H]))), 4), ("(1) 처음 높이 %d cm" % H, 3),
                 ("(2) 내려간 거리와 올라간 거리를 빠짐없이 나열함", 4), ("(2) 움직인 거리 %d cm" % dist, 3)], h=72, topic="분수의 나눗셈 활용(거꾸로 생각하기)", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
