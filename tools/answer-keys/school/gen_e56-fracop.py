#!/usr/bin/env python3
"""초5-03 약분과 통분 — ③ 응용·심화 학교 시험형 20회 (출제팀 3)."""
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


META = dict(unit="e56-fracop", tag="초5-03", title="약분과 통분", grade="초5")


def fr(a, b):
    """약분하지 않은 그대로의 분수 표기"""
    return "[[%d/%d]]" % (a, b)


def fval(s):
    a, b = s.strip("[]").split("/")
    return F(int(a), int(b))


def fkey(s):
    a, b = s.strip("[]").split("/")
    return (int(b), int(a))


def lcm(a, b):
    return a * b // gcd(a, b)


def red_frac(r, qlo=3, qhi=12):
    while True:
        q = r.randint(qlo, qhi); p = r.randint(1, q - 1)
        if gcd(p, q) == 1:
            return p, q


def q1(r):
    p, q = red_frac(r, 3, 9)
    ks = r.sample(range(2, 9), 4)
    good = [fr(k * p, k * q) for k in ks]
    k = r.choice(ks)
    bad = r.choice([fr(k * p + 1, k * q), fr(p + k, q + k), fr(k * p, k * q + 1), fr(k * p - 1, k * q) if k * p > 1 else fr(p + 1, q + 1)])
    good3 = [g for g in good if g != fr(k * p, k * q)][:3] + [fr(k * p, k * q)]
    assert fval(bad) != F(p, q)
    ch, an = by_key(bad, good3, key=fkey)
    assert sum(1 for c in ch if fval(c) != F(p, q)) == 1
    return dict(type="mc", prompt="다음 중 %s 크기가 같은 분수가 아닌 것은?" % jo(fr(p, q), "와"), choices=ch, answer=an,
                why="분모와 분자에 0이 아닌 같은 수를 곱해야 크기가 같다. %s 그렇지 않다." % pj(fkey(bad)[1], fkey(bad)[0], "는"),
                topic="크기가 같은 분수", level="하")


def q2(r):
    while True:
        p, q = red_frac(r, 3, 11)
        k = r.choice([4, 6, 8, 9, 12])
        a, b = k * p, k * q
        if b <= 99:
            break
    part = [d for d in range(2, k) if k % d == 0]
    wrong = [fr(a // d, b // d) for d in part] + [fr(p + 1, q), fr(p, q + 1), fr(q - p, q), fr(p * 2, q * 2), fr(p + 1, q + 1), fr(p * 3, q * 3), fr(q, p)]
    wrong = [w for w in wrong if 0 < fval(w) < 1 and fkey(w)[0] > 1]      # 6/1, 5/4, 4/4 같은 어색한 오답은 뺀다
    ch, an = by_key(fr(p, q), wrong, key=fkey)
    return dict(type="mc", prompt="%s 기약분수로 나타내면?" % jo(fr(a, b), "를"), choices=ch, answer=an,
                why="%s %d의 최대공약수 %s 분모와 분자를 나누면 %d/%d." % (jo(a, "와"), b, jo(gcd(a, b), "로"), p, q), topic="기약분수", level="하")


def q3(r):
    g = r.choice([12, 16, 18, 20, 24, 30])
    while True:
        p, q = red_frac(r, 2, 7)
        a, b = g * p, g * q
        if b <= 210:
            break
    cds = [d for d in range(2, g + 1) if g % d == 0]
    non = [d for d in range(2, max(a, b)) if (a % d == 0 or b % d == 0) and not (a % d == 0 and b % d == 0)]
    non = [d for d in non if d < 40]
    bad = r.choice(non)
    ch, an = _bmc(r, bad, r.sample(cds, len(cds)))             # 공약수만 오답으로(덧붙이는 값 없음)
    assert sum(1 for c in ch if not (a % int(c) == 0 and b % int(c) == 0)) == 1
    return dict(type="mc", prompt="%s 약분하려고 합니다. 분모와 분자를 나눌 수 있는 수가 아닌 것은?" % jo(fr(a, b), "를"), choices=ch, answer=an,
                why="분모와 분자의 공약수(1 제외)로 나눌 수 있다. 공약수: %s. %s 공약수가 아니다." % (", ".join(map(str, cds)), jo(bad, "는")), topic="약분", level="하")


def q4(r):
    while True:
        p, b = red_frac(r, 3, 12)
        c, d = red_frac(r, 3, 12)
        L = lcm(b, d)
        if b != d and L != b * d and L <= 36 or (b != d and L <= 30):
            break
    mults = [L * k for k in range(1, 6)]
    only = [x for x in range(L + 1, 5 * L) if (x % b == 0) != (x % d == 0)]
    bad = r.choice(only)
    good = [L * k for k in range(1, 9)]; r.shuffle(good)       # 공배수만 오답으로(덧붙이는 값 없음)
    ch, an = _bmc(r, bad, good)
    assert sum(1 for x in ch if not (int(x) % b == 0 and int(x) % d == 0)) == 1
    return dict(type="mc", prompt="%s %s 통분할 때, 공통분모가 될 수 없는 수는?" % (jo(fr(p, b), "와"), jo(fr(c, d), "를")), choices=ch, answer=an,
                why="공통분모는 %d, %d의 공배수(최소공배수 %d의 배수)이다. %s 공배수가 아니다." % (b, d, L, jo(bad, "는")), topic="통분", level="하")


def frac_pool(r, n, dens=(3, 4, 5, 6, 7, 8, 9, 10, 12)):
    out = set()
    while len(out) < n:
        q = r.choice(dens); p = r.randint(1, q - 1)
        out.add(F(p, q))
    return list(out)


def q5(r):
    while True:
        vals = frac_pool(r, 5)
        if len(set(v.denominator for v in vals)) == 5:
            break
    kind = r.choice(["큰", "작은"])
    t = max(vals) if kind == "큰" else min(vals)
    strs = [fs(v) for v in vals]
    ch, an = shuffled(r, fs(t), [s for s in strs if s != fs(t)])
    L = 1
    for v in vals:
        L = lcm(L, v.denominator)
    return dict(type="mc", prompt="다음 중 가장 %s 분수는?" % kind, choices=ch, answer=an,
                why="분모 %s 통분하면 %s." % (jo(L, "로"), ", ".join("%s = %d/%d" % (plain(v), v * L, L) for v in vals)), topic="분수의 크기 비교", level="중")


def q6(r):
    while True:
        vals = list({F(r.randint(1, q - 1), q) for q in r.sample([2, 4, 5, 8, 10, 20, 25], 5)})
        if len(vals) < 5:
            continue
        isdec = r.sample(range(5), 2)
        kind = r.choice(["큰", "작은"])
        t = max(vals) if kind == "큰" else min(vals)
        break
    shows = [dec(v) if i in isdec else fs(v) for i, v in enumerate(vals)]
    ans = shows[vals.index(t)]
    ch, an = shuffled(r, ans, [s for s in shows if s != ans])
    return dict(type="mc", prompt="다음 중 가장 %s 수는?" % kind, choices=ch, answer=an,
                why="모두 소수로 나타내면 %s." % ", ".join("%s = %s" % (s.replace("[[", "").replace("]]", ""), dec(v)) for s, v in zip(shows, vals)),
                topic="분수와 소수의 크기 비교", level="중")


def q7(r):
    n = r.choice([12, 14, 15, 16, 18, 20, 21, 22, 24, 25, 26, 27, 28, 30, 32, 33, 35, 36, 40])
    red = [k for k in range(1, n) if gcd(k, n) == 1]
    kind = r.choice(["기약분수는", "약분할 수 있는 분수는"])
    cnt = len(red) if kind.startswith("기약") else n - 1 - len(red)
    other = n - 1 - cnt
    ch, an = mc(r, cnt, [n - 1, cnt + 1, cnt - 1, other, cnt + 2], lo=0)
    return dict(type="mc", prompt="분모가 %d인 진분수 중에서 %s 모두 몇 개입니까?" % (n, kind), choices=[c + "개" for c in ch], answer=an,
                why="분자 1~%d 중 %s 공약수가 1뿐인 수(기약분수): %s → %d개. 약분할 수 있는 분수는 %d − %d = %d개." % (
                    n - 1, jo(n, "와"), ", ".join(map(str, red)), len(red), n - 1, len(red), n - 1 - len(red)),
                topic="기약분수", level="중")


def q8(r):
    while True:
        a, b = red_frac(r, 2, 9)
        d, e = red_frac(r, 2, 9)
        c = r.choice([6, 8, 9, 10, 12, 15, 16, 18, 20, 24])
        if F(a, b) >= F(d, e):
            continue
        good = [x for x in range(1, 10 * c) if F(a, b) < F(x, c) < F(d, e)]
        incl = [x for x in range(1, 10 * c) if F(a, b) <= F(x, c) <= F(d, e)]
        if 2 <= len(good) <= 9 and len(incl) != len(good):
            break
    ans = len(good)
    ch, an = mc(r, ans, [len(incl), ans + 1, ans - 1, ans + 2], lo=0)
    return dict(type="mc", prompt="□ 안에 들어갈 수 있는 자연수는 모두 몇 개입니까?\n%s < [[□/%d]] < %s" % (fr(a, b), c, fr(d, e)), choices=[x + "개" for x in ch], answer=an,
                why="분모를 %s 통분해서 비교하면 □ = %s → %d개." % (jo(lcm(lcm(b, e), c), "로"), ", ".join(map(str, good)), ans), topic="통분과 크기 비교", level="중")


def q9(r):
    while True:
        p, q = red_frac(r, 3, 9)
        k = r.randint(2, 7)
        S = k * (p + q)
        if S <= 80:
            break
    ans = fr(k * p, k * q)
    others = [fr(j * p, j * q) for j in range(2, 9) if j != k]
    r.shuffle(others)
    tricky = [fr(k * p + t, k * q - t) for t in (1, 2, -1) if 0 < k * p + t < k * q - t]
    wrong = tricky[:2] + others
    ch, an = by_key(ans, wrong, key=fkey)
    assert sum(1 for c in ch if fval(c) == F(p, q) and sum(fkey(c)) == S) == 1
    return dict(type="mc", prompt="기약분수로 나타내면 %s이고, 분모와 분자의 합이 %d인 분수는?" % (fr(p, q), S), choices=ch, answer=an,
                why="분모와 분자에 같은 수 □를 곱하면 합은 (%d + %d) × □ = %d이므로 □ = %d. %d/%d." % (p, q, S, k, k * p, k * q), topic="크기가 같은 분수의 활용", level="상")


def q10(r):
    while True:
        b, a = red_frac(r, 3, 15)          # 처음 분수 b/a
        x = r.randint(2, 20)
        v = F(b + x, a + x)
        if v.denominator < (a + x) and v.denominator <= 12:
            break
    sols = [y for y in range(0, 300) if F(b + y, a + y) == v]
    assert sols == [x]
    wrong = [x + 1, x - 1, v.denominator - a if v.denominator - a > 0 else x + 2, v.numerator + v.denominator - a - b if v.numerator + v.denominator - a - b > 0 else x + 3, x * 2]
    ch, an = mc(r, x, wrong, lo=0)
    return dict(type="mc", prompt="%s의 분모와 분자에 같은 수를 더했더니 %s 크기가 같아졌습니다. 더한 수는?" % (fr(b, a), jo(fs(v), "와")), choices=ch, answer=an,
                why="분모와 분자의 차 %s 변하지 않는다. %s의 분모와 분자의 차가 %s 되도록 하면 %s이므로 더한 수는 %d." % (
                    jo(a - b, "는"), plain(v), jo(a - b, "가"), plain(F(b + x, a + x)) if False else "%d/%d" % (b + x, a + x), x),
                topic="크기가 같은 분수의 활용", level="상")


def q11(r):
    while True:
        n = r.choice([12, 14, 15, 18, 20, 21, 24, 30])
        a, b = red_frac(r, 2, 8)
        c, d = red_frac(r, 2, 8)
        if F(a, b) >= F(c, d):
            continue
        all_ = [k for k in range(1, n) if F(a, b) < F(k, n) < F(c, d)]
        good = [k for k in all_ if gcd(k, n) == 1]
        if 2 <= len(good) <= 7 and len(all_) > len(good):
            break
    ans = len(good)
    ch, an = mc(r, ans, [len(all_), ans + 1, ans - 1, ans + 2], lo=0)
    return dict(type="mc", prompt="분모가 %d인 분수 중에서 %s보다 크고 %s보다 작은 기약분수는 모두 몇 개입니까?" % (n, fr(a, b), fr(c, d)),
                choices=[x + "개" for x in ch], answer=an,
                why="사이에 있는 분수는 %s이고 그중 기약분수는 %s → %d개." % (", ".join("%d/%d" % (k, n) for k in all_), ", ".join("%d/%d" % (k, n) for k in good), ans),
                topic="기약분수와 크기 비교", level="상")


NAMES = ["지우", "민준", "서연", "하준", "도윤", "수아", "예린", "시우", "유나", "건우"]


def q12(r):
    while True:
        dens = r.sample([2, 4, 5, 8, 10, 20, 25], 5)
        vals = [F(r.randint(1, q - 1), q) for q in dens]
        if len(set(vals)) == 5 and all(v.denominator == q or True for v, q in zip(vals, dens)):
            break
    isdec = r.sample(range(5), 2)
    shows = [dec(v) + " L" if i in isdec else fs(v) + " L" for i, v in enumerate(vals)]
    names = r.sample(NAMES, 5)
    kind = r.choice(["많이", "적게"])
    t = vals.index(max(vals) if kind == "많이" else min(vals))
    k_ = _pick(r, range(5))                              # 정답인 사람의 자리를 고르게: t번째와 k_번째 칸을 맞바꾼다
    for lst in (vals, shows):
        lst[t], lst[k_] = lst[k_], lst[t]
    t = k_
    return dict(type="mc", prompt="다섯 사람이 오늘 마신 우유의 양을 나타낸 표입니다. 우유를 가장 %s 마신 사람은?" % kind,
                table={"head": ["이름"] + names, "rows": [["마신 양"] + shows]}, choices=names, answer=str(t + 1),
                why="소수로 나타내면 %s." % ", ".join("%s %s" % (n, dec(v)) for n, v in zip(names, vals)), topic="분수와 소수의 크기 비교", level="상")


def s13(r):
    while True:
        p, b = red_frac(r, 3, 15)
        c, d = red_frac(r, 3, 15)
        L = lcm(b, d)
        if b != d and L != b * d and 10 <= L <= 45:
            break
    cnt = sum(1 for x in range(1, 100) if x % b == 0 and x % d == 0)
    assert cnt == 99 // L
    return dict(type="short", prompt="%s %s 통분하려고 합니다. 공통분모가 될 수 있는 수 중에서 100보다 작은 수는 모두 몇 개인지 구하시오." % (jo(fr(p, b), "와"), jo(fr(c, d), "를")),
                answer=str(cnt), accept=[str(cnt), "%d개" % cnt, "%d 개" % cnt], unit="개",
                why="공통분모는 %d, %d의 최소공배수 %d의 배수: 99 ÷ %d = %d…이므로 %d개." % (b, d, L, L, 99 // L, cnt), topic="통분(공통분모)", level="중")


def s14(r):
    while True:
        p, q = red_frac(r, 3, 12)
        k = r.randint(3, 12)
        D = k * (q - p)
        if D <= 60:
            break
    sols = [(m * p, m * q) for m in range(1, 100) if m * q - m * p == D]
    assert sols == [(k * p, k * q)]
    prompt = "%s의 분모와 분자에 같은 자연수를 곱했더니 분모와 분자의 차가 %d인 분수가 되었습니다. 만든 분수를 구하시오. (풀이 과정을 쓰시오.)" % (fr(p, q), D)
    model = "곱한 수를 □라 하면 분모와 분자의 차는 (%d − %d) × □ = %d × □ = %d이므로 □ = %d. 만든 분수는 %d/%d." % (q, p, q - p, D, k, k * p, k * q)
    return dict(type="essay", prompt=prompt, answer="%d/%d" % (k * p, k * q), h=48, model=model,
                keyPoints=["(%d − %d) × □ = %d" % (q, p, D), "□ = %d" % k, "%d/%d" % (k * p, k * q)],
                rubric=[{"text": "분모와 분자의 차가 (%d − %d) × □ 임을 알고 식을 세움" % (q, p), "points": 3},
                        {"text": "곱한 수 %d" % k, "points": 3}, {"text": "답 %d/%d" % (k * p, k * q), "points": 2}],
                topic="크기가 같은 분수의 활용", level="중상")


def s15(r):
    while True:
        a, b = red_frac(r, 3, 12)
        c, d = red_frac(r, 3, 12)
        if b == d or F(a, b) >= F(c, d):
            continue
        L = lcm(b, d)
        if L == b * d and r.random() < 0.5:
            continue
        if L > 40:
            continue
        good = [k for k in range(1, L) if F(a, b) < F(k, L) < F(c, d) and gcd(k, L) == 1]
        if 1 <= len(good) <= 4:
            break
    A, C = a * L // b, c * L // d
    gl = ", ".join("%d/%d" % (k, L) for k in good)
    prompt = ("두 분수 %s %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 두 분수를 분모의 최소공배수를 공통분모로 하여 통분하시오.\n"
              "(2) 두 분수 사이에 있는 분수 중에서 분모가 %d인 기약분수를 모두 구하시오.") % (jo(fr(a, b), "와"), fr(c, d), L)
    model = "(1) %s %d의 최소공배수는 %d이므로 %d/%d = %d/%d, %d/%d = %d/%d. (2) %s %d/%d 사이의 분모가 %d인 분수는 %s이고, 이 중 기약분수는 %s." % (
        jo(b, "와"), d, L, a, b, A, L, c, d, C, L, pj(A, L, "와"), C, L, L, ", ".join("%d/%d" % (k, L) for k in range(A + 1, C)), gl)
    return dict(type="essay", prompt=prompt, answer="(1) %d/%d, %d/%d (2) %s" % (A, L, C, L, gl), h=56, model=model,
                keyPoints=["공통분모 %d" % L, "%d/%d, %d/%d" % (A, L, C, L), "기약분수 %s" % gl],
                rubric=[{"text": "공통분모 %s 구함" % jo(L, "를"), "points": 2}, {"text": "(1) %d/%d, %d/%d" % (A, L, C, L), "points": 3},
                        {"text": "두 분수 사이의 분모가 %d인 분수를 모두 찾음" % L, "points": 2}, {"text": "(2) 기약분수 %s" % gl, "points": 3}],
                topic="통분과 기약분수", level="상")


def s16(r):
    """분모에 a를 더하고 분자에서 b를 뺀 뒤 약분 → p/q, 처음 분모+분자 = S"""
    while True:
        p, q = red_frac(r, 2, 9)
        a, b = r.randint(1, 9), r.randint(1, 9)
        k = r.randint(2, 6)
        num, den = k * p + b, k * q - a        # 처음 분수 num/den
        if den <= num or den <= 0 or num + den > 90 or gcd(num, den) != 1 and r.random() < 0.7:
            continue
        S = num + den
        sols = [(n, S - n) for n in range(1, S) if S - n - 0 > 0 and n - b > 0 and F(n - b, S - n + a) == F(p, q)]
        if sols == [(num, den)]:
            break
    T = S - b + a
    prompt = ("어떤 분수의 분모에 %s 더하고, 분자에서 %s 뺀 다음 기약분수로 나타내었더니 %s%s 되었습니다. 처음 분수의 분모와 분자의 합이 %d일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 바꾼 분수(약분하기 전)의 분모와 분자의 합을 구하시오.\n(2) 처음 분수를 구하시오.") % (jo(a, "를"), jo(b, "를"), fr(p, q), "가" if _final(fr(p, q)) == "" else "이", S)
    model = ("(1) 분모는 %d 커지고 분자는 %d 작아지므로 합은 %d + %d − %d = %d. (2) 약분하기 전 분수는 %s 크기가 같고 분모와 분자의 합이 %d이므로 "
             "(%d + %d) × □ = %d, □ = %d → %d/%d. 처음 분수의 분자는 %d + %d = %d, 분모는 %d − %d = %d이므로 %d/%d.") % (
        a, b, S, a, b, T, pj(p, q, "와"), T, p, q, T, k, k * p, k * q, k * p, b, num, k * q, a, den, num, den)
    return dict(type="essay", prompt=prompt, answer="(1) %d (2) %d/%d" % (T, num, den), h=64, model=model,
                keyPoints=["합 %d" % T, "□ = %d" % k, "약분 전 %d/%d" % (k * p, k * q), "처음 분수 %d/%d" % (num, den)],
                rubric=[{"text": "(1) 바꾼 분수의 분모와 분자의 합 %d" % T, "points": 3},
                        {"text": "(%d + %d) × □ = %d 에서 □ = %s 구함" % (p, q, T, jo(k, "를")), "points": 4},
                        {"text": "약분하기 전 분수 %d/%d" % (k * p, k * q), "points": 3},
                        {"text": "(2) 처음 분수 %d/%d" % (num, den), "points": 4}],
                topic="분수의 변형과 약분", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
