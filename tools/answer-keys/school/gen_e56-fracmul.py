#!/usr/bin/env python3
"""초5-05 분수의 곱셈 — ③ 응용·심화 학교 시험형 20회 (출제팀 3)."""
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


META = dict(unit="e56-fracmul", tag="초5-05", title="분수의 곱셈", grade="초5")
M = mixed






def pf(r, dens=(2, 3, 4, 5, 6, 7, 8, 9, 10, 12)):
    while True:
        q = r.choice(dens); p = r.randint(1, q - 1)
        if gcd(p, q) == 1:
            return F(p, q)


def mx(r, lo=1, hi=3, dens=(2, 3, 4, 5, 6, 7, 8, 9, 10)):
    return r.randint(lo, hi) + pf(r, dens)


def ga(x):
    """'가/이' 받침"""
    return "이" if _final(x) else "가"


def q1(r):
    while True:
        a = pf(r); n = r.randint(2, 9)
        if (a * n).denominator > 1 and (a * n).denominator != a.denominator:
            break
    ans = a * n
    wrong = [F(a.numerator * n, a.denominator * n) if False else a, F(a.numerator, a.denominator * n), a + n, ans + F(1, a.denominator), ans - F(1, a.denominator)]
    ch, an = mc(r, ans, wrong, fmt=M, lo=0)
    return dict(type="mc", prompt="다음을 계산하면?\n%s × %d" % (M(a), n), choices=ch, answer=an,
                why="분자와 자연수를 곱한다: %d × %d / %d = %s." % (a.numerator, n, a.denominator, mplain(ans)), topic="(분수) × (자연수)", level="하")


def q2(r):
    while True:
        n = r.randint(2, 6); x = mx(r, 1, 4)
        if (x * n).denominator > 1:
            break
    ans = n * x
    w, f = int(x), x - int(x)
    wrong = [n * w + f, w + n * f, ans + 1, ans - 1, n * w + F(f.numerator * n, f.denominator * n) + F(1, f.denominator)]
    ch, an = mc(r, ans, wrong, fmt=M, lo=0)
    return dict(type="mc", prompt="다음을 계산하면?\n%d × %s" % (n, M(x)), choices=ch, answer=an,
                why="대분수를 가분수로: %d × %d/%d = %s." % (n, x.numerator, x.denominator, mplain(ans)), topic="(자연수) × (분수)", level="하")


def q3(r):
    while True:
        a, b = pf(r), pf(r)
        if a.denominator != b.denominator and (a * b).denominator != a.denominator * b.denominator:
            break
    ans = a * b
    wrong = [F(a.numerator * b.denominator, a.denominator * b.numerator) if a.numerator * b.denominator < a.denominator * b.numerator else ans * 2,
             F(a.numerator + b.numerator, a.denominator + b.denominator), F(a.numerator * b.numerator, a.denominator + b.denominator), a + b if a + b < 1 else ans + F(1, ans.denominator), ans * 2]
    ch, an = mc(r, ans, wrong, fmt=M, lo=0)
    return dict(type="mc", prompt="다음을 계산하면?\n%s × %s" % (M(a), M(b)), choices=ch, answer=an,
                why="분자끼리, 분모끼리 곱한다(약분 먼저 해도 된다): %s." % mplain(ans), topic="(진분수) × (진분수)", level="하")


def q4(r):
    a, b, c = sorted(r.sample(range(2, 10), 3))
    if r.random() < 0.5:
        ans = F(1, a * b * c)
        prompt = "[[1/%d]] × [[1/%d]] × [[1/%d]]" % (a, b, c)
        wrong = [F(1, a + b + c), F(3, a * b * c), F(1, a * b), F(1, b * c), F(1, a * c)]
    else:
        p = r.randint(1, a - 1) if a > 2 else 1
        ans = F(p, a) * F(1, b) * F(1, c)
        prompt = "%s × [[1/%d]] × [[1/%d]]" % (fs(F(p, a)), b, c)
        wrong = [F(p, a + b + c), F(p, a * b), F(1, a * b * c), F(p * 3, a * b * c), F(p, b * c)]
    ch, an = mc(r, ans, wrong, fmt=M, lo=0)
    return dict(type="mc", prompt="다음을 계산하면?\n" + prompt, choices=ch, answer=an,
                why=("분모끼리 곱한다: %s." if "[[1/" in prompt.split(" × ")[0] else "분자는 분자끼리, 분모는 분모끼리 곱하고 약분한다: %s.") % mplain(ans), topic="세 분수의 곱셈", level="하")


def q5(r):
    while True:
        x, y = mx(r, 1, 3, (2, 3, 4, 5, 6)), mx(r, 1, 3, (2, 3, 4, 5, 6))
        if (x - int(x)).denominator != (y - int(y)).denominator and (x * y).denominator > 1:
            break
    ans = x * y
    naive = int(x) * int(y) + (x - int(x)) * (y - int(y))
    wrong = [naive, int(x) * int(y) + (x - int(x)) + (y - int(y)), ans + 1, ans - 1, x + y]
    ch, an = mc(r, ans, wrong, fmt=M, lo=0)
    return dict(type="mc", prompt="다음을 계산하면?\n%s × %s" % (M(x), M(y)), choices=ch, answer=an,
                why="가분수로 바꾸어 곱한다: %d/%d × %d/%d = %s. (자연수끼리, 분수끼리 곱하면 틀린다.)" % (x.numerator, x.denominator, y.numerator, y.denominator, mplain(ans)),
                topic="(대분수) × (대분수)", level="중")


def q6(r):
    """계산 결과가 N보다 큰 것 / 작은 것"""
    N = r.randint(6, 30)
    kind = r.choice(["큰", "작은"])
    for _ in range(1000):
        fs_ = [pf(r) for _ in range(4)]
        ms = [mx(r, 1, 2) for _ in range(4)]
        if kind == "큰":
            ans = r.choice(ms); others = r.sample(fs_, 3) + [F(1)]
        else:
            ans = r.choice(fs_); others = r.sample(ms, 3) + [F(1)]
        allv = [ans] + others
        if len(set(allv)) == 5:
            break
    show = lambda v: "%d × %s" % (N, M(v)) if v != 1 else "%d × 1" % N
    ch, an = shuffled(r, show(ans), [show(v) for v in others])
    cmpf = (lambda v: N * v > N) if kind == "큰" else (lambda v: N * v < N)
    assert sum(1 for v in allv if cmpf(v)) == 1
    return dict(type="mc", prompt="다음 중 계산 결과가 %d보다 %s 것은?" % (N, kind), choices=ch, answer=an,
                why="1보다 큰 수를 곱하면 커지고, 1보다 작은 수를 곱하면 작아지며, 1을 곱하면 그대로이다.", topic="곱의 크기 어림", level="중")


def q7(r):
    while True:
        n = r.choice([24, 28, 30, 32, 35, 36, 40])
        a, c = pf(r, (2, 3, 4, 5, 6, 7, 8)), pf(r, (2, 3, 4, 5, 6))
        g = n * a
        h = g * c
        if g.denominator == 1 and h.denominator == 1 and h > 0 and 3 * g >= n and 3 * g <= 2 * n:      # 여학생이 반의 1/3 ~ 2/3
            break
    g, h = int(g), int(h)
    ch, an = mc(r, h, [g, n * c if (n * c).denominator == 1 else h + 2, g - h, h + 1, h - 1], lo=0)
    prompt = "어느 반 학생 %d명 중에서 %s 여학생이고, 여학생 중에서 %s 안경을 썼습니다. 안경을 쓴 여학생은 몇 명입니까?" % (n, jo(fs(a), "은"), jo(fs(c), "은"))
    return dict(type="mc", prompt=prompt, choices=[x + "명" for x in ch], answer=an,
                why="여학생 %d × %s = %d(명), 안경 쓴 여학생 %d × %s = %d(명)." % (n, plain(a), g, g, plain(c), h), topic="분수의 곱셈 활용", level="중")


def q8(r):
    while True:
        x, y = mx(r, 2, 5, (2, 3, 4, 5, 6, 8)), mx(r, 1, 4, (2, 3, 4, 5, 6, 8))
        if (x - int(x)).denominator != (y - int(y)).denominator:
            break
    ans = x * y
    wrong = [int(x) * int(y) + (x - int(x)) * (y - int(y)), 2 * (x + y), x + y, ans + 1, ans - 1]
    ch, an = mc(r, ans, wrong, fmt=M, lo=0)
    return dict(type="mc", prompt="가로가 %s m, 세로가 %s m인 직사각형 모양 꽃밭의 넓이는 몇 m^2입니까?" % (M(x), M(y)), choices=[c + " m^2" for c in ch], answer=an,
                why="%s × %s = %s (m^2)." % (mplain(x), mplain(y), mplain(ans)), topic="분수의 곱셈 활용(넓이)", level="중")


def q9(r):
    while True:
        a = pf(r, (2, 3, 4, 5, 6)); c = mx(r, 1, 4, (2, 3, 4, 5, 6, 8))
        x = c - a
        if x > 0 and (c - int(c)).denominator != a.denominator:
            break
    ans = x * a
    wrong = [c * a, x + a, (c + a) * a, ans + F(1, ans.denominator), ans * 2]
    ch, an = mc(r, ans, wrong, fmt=M, lo=0)
    prompt = "어떤 수에 %s 곱해야 할 것을 잘못하여 더했더니 %s%s 되었습니다. 바르게 계산한 값은?" % (jo(M(a), "를"), M(c), ga(M(c)))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="어떤 수 = %s − %s = %s, 바른 계산 %s × %s = %s." % (mplain(c), mplain(a), mplain(x), mplain(x), mplain(a), mplain(ans)), topic="잘못 계산한 식", level="상")


def q10(r):
    A = r.randint(3, 15)
    B = r.randint(1, 3)
    C = r.choice([10, 12, 15, 20, 24, 30, 36, 40, 45, 48])
    t = B + F(C, 60)
    ans = A * t
    wrong = [A * (B + F(C, 100)), A * B + C, A * B + F(C, 60), ans + 1, A * (B + F(1, C // 10 if C >= 20 else 2))]
    ch, an = mc(r, ans, [w for w in wrong if w != ans], fmt=M, lo=0)
    # 한 시간에 6 km가 넘으면 걷는 빠르기가 아니므로 자전거로
    prompt = ("한 시간에 %d km를 가는 빠르기로 %d시간 %d분 동안 걸었습니다. 걸은 거리는 몇 km입니까?" if A <= 5 else
              "자전거를 타고 한 시간에 %d km를 가는 빠르기로 %d시간 %d분 동안 달렸습니다. 달린 거리는 몇 km입니까?") % (A, B, C)
    return dict(type="mc", prompt=prompt, choices=[c + " km" for c in ch], answer=an,
                why="%d분 = %s시간이므로 %d시간 %d분 = %s시간. %d × %s = %s (km)." % (C, plain(F(C, 60)), B, C, mplain(t), A, mplain(t), mplain(ans)),
                topic="분수의 곱셈 활용(시간)", level="상")


def q11(r):
    while True:
        a, b = r.randint(2, 6), r.randint(2, 6)
        c = r.randint(3, 15)
        good = [x for x in range(1, 400) if F(1, a * b) < F(1, x) < F(1, c)]
        if 4 <= len(good) <= 30:
            break
    ans = len(good)
    assert ans == a * b - c - 1
    ch, an = mc(r, ans, [ans + 1, ans + 2, ans - 1, a * b - c + 1], lo=0)
    return dict(type="mc", prompt="□ 안에 들어갈 수 있는 자연수는 모두 몇 개입니까?\n[[1/%d]] × [[1/%d]] < [[1/□]] < [[1/%d]]" % (a, b, c),
                choices=[x + "개" for x in ch], answer=an,
                why="[[1/%d]] × [[1/%d]] = 1/%d. 단위분수는 분모가 작을수록 크므로 %d < □ < %d → %d개." % (a, b, a * b, c, a * b, ans), topic="단위분수의 곱셈과 크기", level="상")


def q12(r):
    while True:
        a, b = r.randint(6, 30), r.randint(6, 30)
        p, s = pf(r, (2, 3, 4, 5, 6)), pf(r, (2, 3, 4, 5, 6))
        na, nb = a * (1 + p), b * (1 - s)
        ar = na * nb
        if p.denominator != s.denominator and ar.denominator == 1 and na.denominator == 1 and nb.denominator == 1:
            break
    ans = int(ar)
    wrong = [a * b, int(a * p * b * s) if (a * p * b * s).denominator == 1 else ans + 6, int(a * (1 + p) * b * (1 + s)) if (a * (1 + p) * b * (1 + s)).denominator == 1 else ans - 6,
             int(a * p * b * (1 - s)) if (a * p * b * (1 - s)).denominator == 1 else ans + 12, ans + 2]
    ch, an = mc(r, ans, wrong, lo=0)
    prompt = ("가로가 %d cm, 세로가 %d cm인 직사각형이 있습니다. 가로는 처음 가로의 %s만큼 늘이고, 세로는 처음 세로의 %s만큼 줄여서 새 직사각형을 만들었습니다. "
              "새 직사각형의 넓이는 몇 cm^2입니까?") % (a, b, fs(p), fs(s))
    return dict(type="mc", prompt=prompt, choices=[c + " cm^2" for c in ch], answer=an,
                why="새 가로 %d × (1 + %s) = %s, 새 세로 %d × (1 − %s) = %s, 넓이 %s × %s = %d (cm^2)." % (a, plain(p), plain(na), b, plain(s), plain(nb), plain(na), plain(nb), ans),
                topic="분수의 곱셈 활용(넓이)", level="상")


def s13(r):
    while True:
        x = mx(r, 1, 3, (2, 3, 4, 5, 6)); a, b = pf(r), pf(r)
        ans = x * a * b
        if a.denominator != b.denominator and ans.denominator < x.denominator * a.denominator * b.denominator:
            break
    return dict(type="short", prompt="다음을 계산하시오.\n%s × %s × %s" % (M(x), M(a), M(b)), answer=mplain(ans), accept=accepts(ans),
                why="%d/%d × %d/%d × %d/%d에서 약분하여 계산하면 %s." % (x.numerator, x.denominator, a.numerator, a.denominator, b.numerator, b.denominator, mplain(ans)),
                topic="세 분수의 곱셈", level="중")


def s14(r):
    while True:
        L = r.choice([120, 144, 150, 160, 180, 200, 210, 240, 280, 300])
        a, c = pf(r, (3, 4, 5, 6, 7, 8)), pf(r, (2, 3, 4, 5, 6))
        d1 = L * a; rem1 = L - d1; d2 = rem1 * c; rem2 = rem1 - d2
        if all(v.denominator == 1 for v in (d1, d2)) and rem2 > 0 and a.denominator != c.denominator:
            break
    d1, rem1, d2, rem2 = int(d1), int(rem1), int(d2), int(rem2)
    assert rem2 == L * (1 - a) * (1 - c)
    prompt = ("%d쪽짜리 책을 첫날에는 전체의 %s 읽고, 둘째 날에는 나머지의 %s 읽었습니다. 남은 쪽수는 몇 쪽인지 구하시오. (풀이 과정을 쓰시오.)"
              % (L, jo(fs(a), "을"), jo(fs(c), "을")))
    model = "첫날 %d × %s = %d(쪽), 남은 쪽수 %d − %d = %d(쪽). 둘째 날 %d × %s = %d(쪽), 남은 쪽수 %d − %d = %d(쪽)." % (
        L, plain(a), d1, L, d1, rem1, rem1, plain(c), d2, rem1, d2, rem2)
    return dict(type="essay", prompt=prompt, answer="%d쪽" % rem2, h=48, model=model,
                keyPoints=["첫날 후 남은 쪽수 %d쪽" % rem1, "둘째 날 읽은 쪽수 %d쪽" % d2, "답 %d쪽" % rem2],
                rubric=[{"text": "첫날 읽고 남은 쪽수 %d쪽을 구함" % rem1, "points": 3},
                        {"text": "둘째 날 읽은 쪽수 %d쪽(나머지의 %s)을 구함" % (d2, plain(c)), "points": 3},
                        {"text": "답 %d쪽" % rem2, "points": 2}],
                topic="분수의 곱셈 활용", level="중상")


def s15(r):
    while True:
        w = mx(r, 1, 3, (2, 3, 4, 5, 6))          # 1 m 무게 kg
        L = mx(r, 1, 4, (2, 3, 4, 5, 6))          # 길이 m
        W = w * L
        if (w - int(w)).denominator != (L - int(L)).denominator and W.denominator > 1 and W.denominator <= 12:
            break
    P = W.denominator * r.choice([100, 200, 300, 500])
    price = W * P
    assert price.denominator == 1
    price = int(price)
    prompt = ("1 m의 무게가 %s kg인 철근이 있습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 이 철근 %s m의 무게는 몇 kg인지 구하시오.\n"
              "(2) 이 철근을 1 kg에 %d원씩 받고 판다면, %s m의 값은 얼마인지 구하시오.") % (M(w), M(L), P, M(L))
    model = "(1) %s × %s = %d/%d × %d/%d = %s (kg). (2) %d × %s = %d(원)." % (mplain(w), mplain(L), w.numerator, w.denominator, L.numerator, L.denominator, mplain(W), P, mplain(W), price)
    return dict(type="essay", prompt=prompt, answer="(1) %s kg (2) %d원" % (mplain(W), price), h=56, model=model,
                keyPoints=["식 %s × %s" % (mplain(w), mplain(L)), "무게 %s kg" % mplain(W), "값 %d원" % price],
                rubric=[{"text": "식을 세움: %s × %s" % (mplain(w), mplain(L)), "points": 2}, {"text": "(1) %s kg" % mplain(W), "points": 4},
                        {"text": "식을 세움: %d × %s" % (P, mplain(W)), "points": 2}, {"text": "(2) %d원" % price, "points": 2}],
                topic="분수의 곱셈 활용", level="상")


def s16(r):
    while True:
        a = pf(r, (2, 3, 4, 5))
        b = a.denominator
        H = b * b * r.randint(2, 12)
        h1, h2 = H * a, H * a * a
        if H <= 400 and h1.denominator == 1 and h2.denominator == 1:
            break
    h1, h2 = int(h1), int(h2)
    total = H + 2 * h1 + 2 * h2
    # 다른 방법(한 번씩 모의)
    pos, dist, hits, cur = H, 0, 0, F(H)
    while hits < 3:
        dist += cur; hits += 1
        cur = cur * a
        if hits < 3:
            dist += cur
    assert dist == total
    prompt = ("떨어진 높이의 %s만큼 튀어 오르는 공이 있습니다. 이 공을 %d cm 높이에서 떨어뜨렸을 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 공이 두 번째로 튀어 오른 높이는 몇 cm인지 구하시오.\n(2) 공이 땅에 세 번째로 닿을 때까지 움직인 거리는 모두 몇 cm인지 구하시오.") % (fs(a), H)
    model = ("(1) 첫 번째로 튀어 오른 높이 %d × %s = %d(cm), 두 번째 %d × %s = %d(cm). "
             "(2) 떨어진 거리 %d, 첫 번째 오르고 내린 거리 %d × 2, 두 번째 오르고 내린 거리 %d × 2이므로 %d + %d + %d = %d(cm).") % (
        H, plain(a), h1, h1, plain(a), h2, H, h1, h2, H, 2 * h1, 2 * h2, total)
    return dict(type="essay", prompt=prompt, answer="(1) %d cm (2) %d cm" % (h2, total), h=64, model=model,
                keyPoints=["첫 번째 %d cm" % h1, "두 번째 %d cm" % h2, "오르내린 거리를 두 번씩", "%d cm" % total],
                rubric=[{"text": "첫 번째로 튀어 오른 높이 %d cm" % h1, "points": 3}, {"text": "(1) 두 번째로 튀어 오른 높이 %d cm" % h2, "points": 3},
                        {"text": "움직인 거리를 %d + %d × 2 + %d × 2 로 세움" % (H, h1, h2), "points": 4}, {"text": "(2) %d cm" % total, "points": 4}],
                topic="분수의 곱셈 활용(튀어 오르는 공)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
