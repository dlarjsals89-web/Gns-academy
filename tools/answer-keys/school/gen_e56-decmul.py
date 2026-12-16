#!/usr/bin/env python3
"""초5-06 소수의 곱셈 — ③ 응용·심화 학교 시험형 20회 (출제팀 3)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t3_e5util import *
from t3_e5util import _final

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


META = dict(unit="e56-decmul", tag="초5-06", title="소수의 곱셈", grade="초5")


def d1(r, lo, hi):
    """소수 한 자리 (lo~hi, 10배 정수 범위), 자연수는 피함"""
    while True:
        v = F(r.randint(lo, hi), 10)
        if v.denominator > 1:
            return v


def d2(r, lo, hi):
    while True:
        v = F(r.randint(lo, hi), 100)
        if v.denominator in (4, 20, 25, 50, 100):
            return v


def shift(v):
    return [v * 10, v / 10, v * 100, v / 100]


def dmc(r, ans, wrong, unit=""):
    ans = F(ans)
    u = F(1, 10 ** (len(dec(ans).split(".")[1]) if "." in dec(ans) else 0))          # 정답의 끝자리 단위
    # 실수 오답(wrong)을 먼저 쓰고, 정답 번호가 ②·③에 몰리지 않게 작은 쪽·큰 쪽 후보를 덧붙인다
    extra = [ans * 10, ans / 10, ans + u, ans - u, ans * 100, ans / 100, ans + 10 * u, ans - 10 * u, ans + 2 * u, ans - 2 * u, ans + 3 * u, ans - 3 * u]
    wrong = [w for w in list(wrong) + extra if w > 0 and w != ans and (F(w) * 10 ** 4).denominator == 1]
    ch, an = _bmc(r, ans, wrong, fmt=dec, lo=0)
    return [c + unit for c in ch], an


def q1(r):
    a = r.choice([d1(r, 2, 99), d2(r, 101, 499)]); n = r.randint(3, 9)
    ans = a * n
    ch, an = dmc(r, ans, shift(ans) + [ans + F(1, 10), ans - F(1, 10)])
    return dict(type="mc", prompt="다음을 계산하면?\n%s × %d" % (dec(a), n), choices=ch, answer=an,
                why="%s × %d = %s (소수점 아래 자리 수만큼 소수점을 찍는다)." % (dec(a), n, dec(ans)), topic="(소수) × (자연수)", level="하")


def q2(r):
    n = r.randint(4, 36); a = r.choice([d1(r, 11, 59), d2(r, 101, 399)])
    ans = n * a
    ch, an = dmc(r, ans, shift(ans) + [ans + 1, ans - 1])
    return dict(type="mc", prompt="다음을 계산하면?\n%d × %s" % (n, dec(a)), choices=ch, answer=an,
                why="%d × %s = %s." % (n, dec(a), dec(ans)), topic="(자연수) × (소수)", level="하")


def q3(r):
    while True:
        a, b = d1(r, 11, 99), r.choice([d1(r, 2, 9), d2(r, 11, 99)])
        ans = a * b
        if ans.denominator >= 10:
            break
    ch, an = dmc(r, ans, shift(ans) + [ans + F(1, 100)])
    return dict(type="mc", prompt="다음을 계산하면?\n%s × %s" % (dec(a), dec(b)), choices=ch, answer=an,
                why="자연수처럼 곱한 뒤, 두 수의 소수점 아래 자리 수의 합만큼 소수점을 찍는다: %s." % dec(ans), topic="(소수) × (소수)", level="하")


def q4(r):
    """a × b = c 를 이용 — 계산 결과가 c ÷ 10^s 인 식"""
    while True:
        a, b = r.randint(12, 89), r.randint(12, 89)
        if a % 10 and b % 10 and (a * b) % 10 and a != b:
            break
    c = a * b
    s = r.choice([2, 3])
    combos = [(i, j) for i in range(0, 4) for j in range(0, 4) if (i, j) != (0, 0)]
    good = [(i, j) for i, j in combos if i + j == s]
    bad = [(i, j) for i, j in combos if i + j != s]
    gi = r.choice(good)
    r.shuffle(bad)
    f = lambda ij: "%s × %s" % (dec(F(a, 10 ** ij[0])), dec(F(b, 10 ** ij[1])))
    target = F(c, 10 ** s)
    ch, an = shuffled(r, f(gi), [f(x) for x in bad])
    assert sum(1 for x in [gi] + bad[:4] if F(a, 10 ** x[0]) * F(b, 10 ** x[1]) == target) == 1
    return dict(type="mc", prompt="%d × %d = %d입니다. 다음 중 계산 결과가 %s인 것은?" % (a, b, c, dec(target)), choices=ch, answer=an,
                why="소수점 아래 자리 수의 합이 %d이어야 한다: %s = %s." % (s, f(gi), dec(target)), topic="곱의 소수점 위치", level="하")


def q5(r):
    while True:
        es = []
        for _ in range(5):
            a = r.choice([d1(r, 2, 99), d2(r, 11, 199)])
            b = r.choice([r.randint(2, 9), d1(r, 2, 19)])
            es.append(("%s × %s" % (dec(a), dec(F(b))), a * b))
        if len(set(v for _, v in es)) == 5:
            break
    kind = r.choice(["큰", "작은"])
    t = (max if kind == "큰" else min)(es, key=lambda e: e[1])
    ch, an = shuffled(r, t[0], [e for e, _ in es if e != t[0]])
    return dict(type="mc", prompt="다음 중 계산 결과가 가장 %s 것은?" % kind, choices=ch, answer=an,
                why=" / ".join("%s = %s" % (e, dec(v)) for e, v in es) + ".", topic="계산 결과 비교", level="중")


def q6(r):
    w = r.choice([d1(r, 11, 49), d2(r, 105, 395)]); L = d1(r, 12, 69)
    ans = w * L
    ch, an = dmc(r, ans, shift(ans) + [w + L, ans + F(1, 10)], " kg")
    return dict(type="mc", prompt="1 m의 무게가 %s kg인 철근이 있습니다. 이 철근 %s m의 무게는 몇 kg입니까?" % (dec(w), dec(L)), choices=ch, answer=an,
                why="%s × %s = %s (kg)." % (dec(w), dec(L), dec(ans)), topic="소수의 곱셈 활용", level="중")


def q7(r):
    a = r.choice([d1(r, 11, 99), d2(r, 101, 999)])
    k = r.choice([F(1, 100), F(1, 10), 10, 100, 1000])
    if r.random() < 0.5:
        prompt = "%s × □ = %s" % (dec(a), dec(a * k))
        ans = F(k)
    else:
        prompt = "□ × %s = %s" % (dec(F(k)), dec(a * k))
        ans = a
    opts = [F(1, 1000), F(1, 100), F(1, 10), 10, 100, 1000] if ans == F(k) and r.random() < 2 and "□ ×" not in prompt else shift(ans) + [ans * 1000, ans / 1000]
    ch, an = dmc(r, ans, [o for o in opts if o != ans])
    return dict(type="mc", prompt="□ 안에 알맞은 수는?\n" + prompt, choices=ch, answer=an,
                why="10, 100, 1000을 곱하면 소수점이 오른쪽으로, 0.1, 0.01을 곱하면 왼쪽으로 옮겨진다. □ = %s." % dec(ans), topic="곱의 소수점 위치", level="중")


def q8(r):
    a, b = d1(r, 21, 99), d1(r, 11, 59)
    ans = a * b
    ch, an = dmc(r, ans, shift(ans) + [2 * (a + b), a + b], " m^2")
    return dict(type="mc", prompt="가로가 %s m, 세로가 %s m인 직사각형 모양 텃밭의 넓이는 몇 m^2입니까?" % (dec(a), dec(b)), choices=ch, answer=an,
                why="%s × %s = %s (m^2)." % (dec(a), dec(b), dec(ans)), topic="소수의 곱셈 활용(넓이)", level="중")


def q9(r):
    while True:
        a, b = d1(r, 11, 99), r.choice([d1(r, 11, 99), d2(r, 101, 499)])
        v = a * b
        if v.denominator > 1 and v < 200:
            break
    kind = r.choice(["큰", "작은"])
    if kind == "큰":
        good = [x for x in range(1, 400) if x < v]; ans = max(good)
        prompt = "□ < %s × %s" % (dec(a), dec(b))
        txt = "가장 큰 수"
    else:
        good = [x for x in range(1, 400) if x > v]; ans = min(good)
        prompt = "%s × %s < □" % (dec(a), dec(b))
        txt = "가장 작은 수"
    ch, an = mc(r, ans, [ans + 1, ans - 1, ans + 2, ans - 2, ans * 10], lo=0)
    return dict(type="mc", prompt="□ 안에 들어갈 수 있는 자연수 중에서 %s는?\n%s" % (txt, prompt), choices=ch, answer=an,
                why="%s × %s = %s이므로 %s는 %d." % (dec(a), dec(b), dec(v), txt, ans), topic="소수의 곱셈과 수의 범위", level="상")


def q10(r):
    v = r.choice([d1(r, 405, 899), F(r.randint(40, 90))])
    m = r.choice([6, 12, 18, 24, 30, 36, 42, 48, 54, 15, 45])
    h = r.randint(1, 2)
    t = h + F(m, 60)
    ans = v * t
    wrong = [v * (h + F(m, 100)), v * h + m, ans + v / 10, v * h, ans - 1]
    ch, an = dmc(r, ans, wrong, " km")
    prompt = "한 시간에 %s km를 가는 빠르기로 %d시간 %d분 동안 달린 자동차가 간 거리는 몇 km입니까?" % (dec(v), h, m)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%d분 = %s시간이므로 %d시간 %d분 = %s시간. %s × %s = %s (km)." % (m, dec(F(m, 60)), h, m, dec(t), dec(v), dec(t), dec(ans)),
                topic="소수의 곱셈 활용(시간)", level="상")


def q11(r):
    while True:
        a = d1(r, 51, 129)
        b, c = d1(r, 11, 49), d1(r, 11, 49)
        if b < a and c < a:
            break
    ans = a * a - b * c
    ch, an = dmc(r, ans, [a * a, b * c, a * 4 - b * c if a * 4 > b * c else ans + 1, ans + F(1, 10), a * a - (b + c)], " m^2")
    prompt = "한 변의 길이가 %s m인 정사각형 모양의 땅에 가로 %s m, 세로 %s m인 직사각형 모양의 꽃밭을 만들었습니다. 꽃밭을 뺀 나머지 땅의 넓이는 몇 m^2입니까?" % (dec(a), dec(b), dec(c))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%s × %s − %s × %s = %s − %s = %s (m^2)." % (dec(a), dec(a), dec(b), dec(c), dec(a * a), dec(b * c), dec(ans)), topic="소수의 곱셈 활용(넓이)", level="상")


def q12(r):
    L = r.randint(8, 40)
    p, q = d1(r, 11, 19), d1(r, 11, 19)
    ans = L * p * q
    ch, an = dmc(r, ans, [L * p, L * (p + q), L * p + q, L * (p + q - 1), ans + 1], " cm")
    prompt = "길이가 %d cm인 고무줄을 처음 길이의 %s배가 되도록 늘인 다음, 늘어난 길이의 %s배가 되도록 다시 늘였습니다. 고무줄의 길이는 몇 cm가 되었습니까?" % (L, dec(p), dec(q))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%d × %s = %s, %s × %s = %s (cm)." % (L, dec(p), dec(L * p), dec(L * p), dec(q), dec(ans)), topic="소수의 곱셈 활용", level="상")


def s13(r):
    a, b, c = d1(r, 11, 59), d1(r, 2, 9), r.choice([d1(r, 11, 39), d2(r, 25, 95)])
    ans = a * b * c
    return dict(type="short", prompt="다음을 계산하시오.\n%s × %s × %s" % (dec(a), dec(b), dec(c)), answer=dec(ans), accept=[dec(ans)],
                why="%s × %s = %s, %s × %s = %s." % (dec(a), dec(b), dec(a * b), dec(a * b), dec(c), dec(ans)), topic="세 소수의 곱셈", level="중")


def s14(r):
    while True:
        P = r.randrange(8000, 30001, 100)
        w = r.choice([d1(r, 5, 39), d2(r, 25, 295)])
        cost = P * w
        if cost.denominator == 1 and w.denominator > 1:
            break
    cost = int(cost)
    item = r.choice(["돼지고기", "소고기", "닭고기", "딸기", "체리"])
    prompt = "%s 1 kg의 값이 %d원입니다. 이 %s %s kg의 값은 얼마인지 식을 쓰고 답을 구하시오. (풀이 과정을 쓰시오.)" % (item, P, item, dec(w))
    model = "(1 kg의 값) × (무게) = %d × %s = %d(원)." % (P, dec(w), cost)
    return dict(type="essay", prompt=prompt, answer="%d원" % cost, h=44, model=model,
                keyPoints=["식 %d × %s" % (P, dec(w)), "소수점 위치", "답 %d원" % cost],
                rubric=[{"text": "식을 세움: %d × %s" % (P, dec(w)), "points": 3},
                        {"text": "소수점의 위치를 바르게 하여 계산함", "points": 3}, {"text": "답 %d원" % cost, "points": 2}],
                topic="소수의 곱셈 활용", level="중상")


def s15(r):
    while True:
        a = r.choice([d1(r, 12, 59), d2(r, 105, 295)])
        x = d1(r, 11, 99)
        c = x + a
        if c.denominator > 1:
            break
    right = x * a
    prompt = ("어떤 수에 %s 곱해야 할 것을 잘못하여 더했더니 %s%s 되었습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 어떤 수를 구하시오.\n(2) 바르게 계산한 값을 구하시오.") % (jo(dec(a), "을"), dec(c), "이" if _final(dec(c)) else "가")
    model = "(1) 어떤 수를 □라 하면 □ + %s = %s, □ = %s − %s = %s. (2) %s × %s = %s." % (dec(a), dec(c), dec(c), dec(a), dec(x), dec(x), dec(a), dec(right))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (dec(x), dec(right)), h=52, model=model,
                keyPoints=["□ + %s = %s" % (dec(a), dec(c)), "어떤 수 %s" % dec(x), "%s × %s" % (dec(x), dec(a)), "답 %s" % dec(right)],
                rubric=[{"text": "잘못 계산한 식을 세움: □ + %s = %s" % (dec(a), dec(c)), "points": 3}, {"text": "(1) 어떤 수 %s" % dec(x), "points": 3},
                        {"text": "바른 식을 세움: %s × %s" % (dec(x), dec(a)), "points": 2}, {"text": "(2) %s" % dec(right), "points": 2}],
                topic="잘못 계산한 식", level="상")


def s16(r):
    while True:
        cards = sorted(r.sample(range(1, 10), 4))
        vals = {}
        for p in itertools.permutations(cards):
            x, y = F(p[0] * 10 + p[1], 10), F(p[2] * 10 + p[3], 10)
            vals.setdefault(x * y, []).append((x, y))
        mx_, mn_ = max(vals), min(vals)
        # 가장 큰(작은) 곱을 만드는 식이 순서만 바꾼 한 가지뿐일 때만 출제 (예: 1.2 × 6.3 = 2.1 × 3.6 처럼 다른 식이 같은 곱이면 답이 둘)
        if len({frozenset(t) for t in vals[mx_]}) == 1 and len({frozenset(t) for t in vals[mn_]}) == 1:
            break
    # 다른 방법으로 검산: 정수 곱으로 계산 후 100으로 나눈다
    ints = [(p[0] * 10 + p[1]) * (p[2] * 10 + p[3]) for p in itertools.permutations(cards)]
    assert F(max(ints), 100) == mx_ and F(min(ints), 100) == mn_
    bx, sx = vals[mx_][0], vals[mn_][0]
    bx, sx = tuple(sorted(bx, reverse=True)), tuple(sorted(sx, reverse=True))
    prompt = ("수 카드 %s 한 번씩 모두 사용하여 □.□ × □.□ 꼴의 곱셈식을 만들려고 합니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 곱이 가장 클 때의 곱셈식을 쓰고 곱을 구하시오.\n(2) 곱이 가장 작을 때의 곱셈식을 쓰고 곱을 구하시오.") % jo(", ".join(map(str, cards)), "를")
    model = ("(1) 큰 수 %d, %s 일의 자리에 놓고, 두 수의 차가 작도록 만든다: %s × %s = %s. "
             "(2) 작은 수 %d, %s 일의 자리에 놓고 나머지를 소수 첫째 자리에 놓아 비교한다: %s × %s = %s.") % (
        cards[3], jo(cards[2], "를"), dec(bx[0]), dec(bx[1]), dec(mx_), cards[0], jo(cards[1], "를"), dec(sx[0]), dec(sx[1]), dec(mn_))
    return dict(type="essay", prompt=prompt, answer="(1) %s × %s = %s (2) %s × %s = %s" % (dec(bx[0]), dec(bx[1]), dec(mx_), dec(sx[0]), dec(sx[1]), dec(mn_)), h=64,
                model=model + " (두 수의 순서를 바꾼 식도 정답)",
                keyPoints=["(1) %s × %s" % (dec(bx[0]), dec(bx[1])), "(1) %s" % dec(mx_), "(2) %s × %s" % (dec(sx[0]), dec(sx[1])), "(2) %s" % dec(mn_)],
                rubric=[{"text": "(1) 곱이 가장 큰 식 %s × %s (두 수의 순서를 바꾼 %s × %s 도 인정)" % (dec(bx[0]), dec(bx[1]), dec(bx[1]), dec(bx[0])), "points": 4}, {"text": "(1) 곱 %s" % dec(mx_), "points": 3},
                        {"text": "(2) 곱이 가장 작은 식 %s × %s (두 수의 순서를 바꾼 %s × %s 도 인정)" % (dec(sx[0]), dec(sx[1]), dec(sx[1]), dec(sx[0])), "points": 4}, {"text": "(2) 곱 %s" % dec(mn_), "points": 3}],
                topic="수 카드로 소수의 곱셈식 만들기", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
