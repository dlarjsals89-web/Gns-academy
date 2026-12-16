#!/usr/bin/env python3
"""초5-02 약수와 배수 — ③ 응용·심화 학교 시험형 20회 (출제팀 3)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t3_e5util import *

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


META = dict(unit="e56-div", tag="초5-02", title="약수와 배수", grade="초5")


def divs(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def lcm(a, b):
    return a * b // gcd(a, b)


def gcd_brute(a, b):
    return max(d for d in range(1, min(a, b) + 1) if a % d == 0 and b % d == 0)


def lcm_brute(a, b):
    return next(m for m in range(max(a, b), a * b + 1) if m % a == 0 and m % b == 0)


def nmc(r, ans, wrong, lo=0, steps=(1,), keep=None):
    """mc() 앞에 한 겹: 실수 오답(wrong)을 먼저 쓰고, 정답 번호가 ②·③에 몰리지 않게 정답보다 작은·큰 후보(steps 간격)를 덧붙인다."""
    extra = []
    for k in (1, 2, 3, 4):
        for s in steps:
            extra += [ans + s * k, ans - s * k]
    cand = [w for w in list(wrong) + extra if w > lo and (keep is None or keep(w))]
    return _bmc(r, ans, cand, lo=lo)


def q1(r):
    n = r.choice([24, 28, 30, 32, 36, 40, 42, 44, 45, 48, 50, 54, 56, 60, 63, 64, 70, 72, 75, 80, 84, 90, 96])
    ds = divs(n)
    non = [x for x in range(2, n) if n % x and x not in ds]
    bad = r.choice([x for x in non if x < n // 2 + 3])
    pick = [d for d in ds if 1 < d < n]; r.shuffle(pick)       # 약수만 오답으로(덧붙이는 값 없음 — 약수가 아닌 수가 둘이 되면 안 된다)
    ch, a = _bmc(r, bad, pick)
    return dict(type="mc", prompt="다음 중 %d의 약수가 아닌 것은?" % n, choices=ch, answer=a,
                why="%d의 약수: %s. %d ÷ %s 나누어떨어지지 않는다." % (n, ", ".join(map(str, ds)), n, jo(bad, "는")), topic="약수", level="하")


def q2(r):
    while True:
        a = r.randint(3, 13)
        lo, hi = r.randint(10, 60), r.randint(80, 200)
        cnt = sum(1 for x in range(lo + 1, hi) if x % a == 0)
        if 4 <= cnt <= 30:
            break
    incl = sum(1 for x in range(lo, hi + 1) if x % a == 0)
    ch, an = nmc(r, cnt, [hi // a, incl, cnt + 1, cnt - 1, hi // a - lo // a + 1], lo=0)
    return dict(type="mc", prompt="%d보다 크고 %d보다 작은 수 중에서 %d의 배수는 모두 몇 개입니까?" % (lo, hi, a), choices=[str(c) + "개" for c in ch], answer=an,
                why="%d보다 큰 첫 배수 %d부터 %d보다 작은 마지막 배수 %d까지 %d개." % (lo, next(x for x in range(lo + 1, hi) if x % a == 0), hi,
                                                                 max(x for x in range(lo + 1, hi) if x % a == 0), cnt), topic="배수", level="하")


def q3(r):
    """약수와 배수의 관계인 두 수"""
    while True:
        a = r.randint(3, 15); k = r.randint(2, 8)
        good = (a, a * k)
        bads = set()
        for _ in range(200):
            x, y = r.randint(3, 20), r.randint(12, 99)
            if x < y and y % x and (x, y) != good:
                bads.add((x, y))
        bads = sorted(bads)
        r.shuffle(bads)
        if len(bads) >= 4:
            break
    f = lambda p: "(%d, %d)" % p
    ch, an = shuffled(r, f(good), [f(b) for b in bads[:4]])
    assert sum(1 for c in ch if (lambda x, y: y % x == 0)(*map(int, c.strip("()").split(", ")))) == 1
    return dict(type="mc", prompt="다음 중 두 수가 약수와 배수의 관계인 것은?", choices=ch, answer=an,
                why="%d = %d × %d이므로 %s %d의 배수이고 %s %d의 약수이다." % (good[1], good[0], k, jo(good[1], "는"), good[0], jo(good[0], "는"), good[1]), topic="약수와 배수의 관계", level="하")


def pair(r, glo=2, ghi=12, mlo=2, mhi=9, maxv=120):
    while True:
        g = r.randint(glo, ghi)
        p, q = r.randint(mlo, mhi), r.randint(mlo, mhi)
        if p < q and gcd(p, q) == 1 and g * q <= maxv and p * q > 1:
            a, b = g * p, g * q
            assert gcd_brute(a, b) == g
            return a, b, g


def q4(r):
    a, b, g = pair(r)
    ch, an = nmc(r, g, [g * 2 if a % (2 * g) == 0 else g * 2, a * b // g, min(a, b) // 2 if min(a, b) // 2 != g else g + 1, g // 2 if g > 3 else g + 2, g + g // 2], lo=0)
    return dict(type="mc", prompt="%s %d의 최대공약수는?" % (jo(a, "와"), b), choices=ch, answer=an,
                why="%d의 약수와 %d의 약수 중 공통인 가장 큰 수: %d." % (a, b, g), topic="최대공약수", level="하")


def q5(r):
    a, b, g = pair(r, 2, 10, 2, 9, 90)
    L = lcm(a, b)
    assert L == lcm_brute(a, b)
    ch, an = nmc(r, L, [a * b, g, L * 2, L // 2 if L % 2 == 0 and L // 2 >= b else L + b, a * b // 2 if a * b // 2 != L else L - a], lo=0, steps=(a, b))
    return dict(type="mc", prompt="%s %d의 최소공배수는?" % (jo(a, "와"), b), choices=ch, answer=an,
                why="%d = %d × %d, %d = %d × %d이므로 최소공배수는 %d × %d × %d = %d." % (a, g, a // g, b, g, b // g, g, a // g, b // g, L), topic="최소공배수", level="중")


def q6(r):
    """두 수의 공약수의 개수"""
    while True:
        a, b, g = pair(r, 6, 36, 2, 9, 200)
        if len(divs(g)) >= 4:
            break
    cnt = sum(1 for d in range(1, min(a, b) + 1) if a % d == 0 and b % d == 0)
    assert cnt == len(divs(g))
    ch, an = nmc(r, cnt, [cnt - 1, cnt + 1, len(divs(a)), len(divs(b)), cnt + 2], lo=0)
    return dict(type="mc", prompt="%s %d의 공약수는 모두 몇 개입니까?" % (jo(a, "와"), b), choices=[str(c) + "개" for c in ch], answer=an,
                why="공약수는 최대공약수 %d의 약수 %s이므로 %d개." % (g, ", ".join(map(str, divs(g))), cnt), topic="공약수", level="중")


def q7(r):
    """공배수 중 가장 작은 세 자리 수 / 가장 큰 두 자리 수"""
    while True:
        a, b, g = pair(r, 2, 6, 2, 7, 40)             # 한 수가 다른 수의 배수인 쌍(6과 30 등)은 뺀다
        L = lcm(a, b)
        if 12 <= L <= 45:
            break
    kind = r.choice(["세 자리 수 중 가장 작은 수", "두 자리 수 중 가장 큰 수"])
    if kind.startswith("세"):
        ans = next(x for x in range(100, 1000) if x % a == 0 and x % b == 0)
        wrong = [ans + L, ans - L, next(x for x in range(100, 1000) if x % (a * b) == 0), 100 + a, ans + a]
    else:
        ans = max(x for x in range(10, 100) if x % a == 0 and x % b == 0)
        wrong = [ans - L, ans + L, max(x for x in range(10, 100) if x % (a * b) == 0) if a * b < 100 else 99 - b, 99 - (99 % a), ans - a]
    ch, an = nmc(r, ans, wrong, lo=0, steps=(a, b), keep=(lambda w: 100 <= w <= 999) if kind.startswith("세") else (lambda w: 10 <= w <= 99))
    return dict(type="mc", prompt="%s %d의 공배수 중에서 %s는?" % (jo(a, "와"), b, kind), choices=ch, answer=an,
                why="공배수는 최소공배수 %d의 배수이다. %s: %d." % (L, kind, ans), topic="공배수", level="중")


ITEMS = [("연필", "자루"), ("지우개", "개"), ("공책", "권"), ("사탕", "개"), ("초콜릿", "개"), ("귤", "개")]


def q8(r):
    (n1, u1), (n2, u2) = r.sample(ITEMS, 2)
    a, b, g = pair(r, 4, 16, 2, 7, 100)
    if r.random() < 0.5:
        a, b = b, a
    ch, an = nmc(r, g, [lcm(a, b), g // 2 if g % 2 == 0 else g + 2, g * 2, abs(a - b) if abs(a - b) != g else g + 1, g - 1], lo=1)
    prompt = "%s %s %s %s 될 수 있는 대로 많은 학생에게 남김없이 똑같이 나누어 주려고 합니다. 최대 몇 명에게 나누어 줄 수 있습니까?" % (n1, jo("%d%s" % (a, u1), "와"), n2, jo("%d%s" % (b, u2), "를"))
    return dict(type="mc", prompt=prompt, choices=[str(c) + "명" for c in ch], answer=an,
                why="%d, %d의 최대공약수 %d명." % (a, b, g), topic="최대공약수의 활용", level="중")


def hm(t):
    h, m = divmod(t, 60)
    ap = "오전" if h < 12 else "오후"
    hh = h if h <= 12 else h - 12
    return "%s %d시 %d분" % (ap, hh, m) if m else "%s %d시" % (ap, hh)


def q9(r):
    while True:
        a, b = r.choice([(6, 8), (8, 12), (10, 15), (12, 18), (9, 12), (15, 20), (12, 16), (6, 9), (10, 12), (14, 21), (16, 24), (20, 30), (8, 10)])
        start = r.choice([7 * 60, 7 * 60 + 30, 8 * 60, 9 * 60, 10 * 60 + 30, 6 * 60 + 40])
        L = lcm(a, b)
        k = r.choice([1, 2])
        if start + L * k < 12 * 60 + 60:
            break
    # 전수 조사: 두 버스가 함께 출발하는 시각
    both = [t for t in range(start + 1, start + 400) if (t - start) % a == 0 and (t - start) % b == 0]
    ans_t = both[k - 1]
    assert ans_t == start + L * k
    nth = "다음 번에" if k == 1 else "두 번째로 다시"
    wrong_t = [start + a * b * k if a * b * k != L * k else start + L * k + a, start + gcd(a, b) * k, start + L * k + 10 if k == 1 else start + L, start + (a + b) * k, start + L * (k + 1)]
    wrong_t = [t for t in wrong_t if t != ans_t and t < 22 * 60]
    wrong_t += [ans_t + 10, ans_t - 10, ans_t + 20, ans_t + 30]
    wrong = [hm(t) for t in wrong_t]
    ch, an = by_key(hm(ans_t), wrong, key=lambda s: [x for x in wrong_t + [ans_t] if hm(x) == s][0])
    prompt = ("어느 버스 정류장에서 ㉮ 버스는 %d분마다, ㉯ 버스는 %d분마다 출발합니다. 두 버스가 %s에 동시에 출발했다면, %s 동시에 출발하는 시각은?"
              % (a, b, hm(start), nth))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%d, %d의 최소공배수 %d분마다 동시에 출발한다. %s + %d분 × %d = %s." % (a, b, L, hm(start), L, k, hm(ans_t)), topic="최소공배수의 활용", level="상")


def q10(r):
    """어떤 수로 a를 나누면 r1, b를 나누면 r2가 남는다 — 가장 큰 수"""
    while True:
        g = r.randint(5, 18)
        p, q = r.randint(2, 7), r.randint(2, 9)
        r1, r2 = r.randint(1, g - 1), r.randint(1, g - 1)
        a, b = g * p + r1, g * q + r2
        if p == q or gcd(p, q) != 1 or a > 150 or b > 150:
            continue
        sols = [d for d in range(1, max(a, b) + 1) if a % d == r1 and b % d == r2]
        if sols and max(sols) == g:
            break
    ch, an = nmc(r, g, [gcd(a, b) if gcd(a, b) != g else g + 1, gcd(a + r1, b + r2) if gcd(a + r1, b + r2) not in (g,) else g * 2, g * 2, g // 2 if g // 2 > 1 else g + 3, max(r1, r2)], lo=1)
    prompt = "어떤 수로 %s 나누면 나머지가 %d이고, %s 나누면 나머지가 %d입니다. 어떤 수 중에서 가장 큰 수는?" % (jo(a, "를"), r1, jo(b, "를"), r2)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="어떤 수는 %d − %d = %d, %d − %d = %d의 공약수이고 나머지 %d, %d보다 커야 한다. 최대공약수 %d." % (a, r1, a - r1, b, r2, b - r2, r1, r2, g),
                topic="최대공약수의 활용(나머지)", level="상")


def q11(r):
    """a로 나누어도 b로 나누어도 나머지가 c인 수"""
    while True:
        a, b = r.sample(range(3, 13), 2)
        c = r.randint(1, min(a, b) - 1)
        L = lcm(a, b)
        if L in (a, b):                                # 8과 4처럼 한 수가 다른 수의 배수이면 너무 쉽다
            continue
        if L < 60 and L != a * b or (L < 60 and r.random() < 0.3):
            break
    kind = r.choice(["가장 작은 세 자리 수", "가장 큰 두 자리 수"])
    cand = [x for x in (range(100, 1000) if kind.startswith("가장 작은") else range(10, 100)) if x % a == c and x % b == c]
    ans = cand[0] if kind.startswith("가장 작은") else cand[-1]
    wrong = [ans - c, ans + L, ans - L, ans + c, ans - c + 1]
    ch, an = nmc(r, ans, wrong, lo=0, steps=(a, b, 1), keep=(lambda w: 100 <= w <= 999) if kind.startswith("가장 작은") else (lambda w: 10 <= w <= 99))
    prompt = "%s 나누어도 %s 나누어도 나머지가 %d인 수 중에서 %s는?" % (jo(a, "로"), jo(b, "로"), c, kind)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="(%d, %d의 공배수) + %d 꼴이다. 최소공배수 %d이므로 %d × %d + %d = %d." % (a, b, c, L, L, (ans - c) // L, c, ans),
                topic="최소공배수의 활용(나머지)", level="상")


def q12(r):
    """직사각형 타일로 가장 작은 정사각형"""
    while True:
        a, b = r.sample([4, 5, 6, 8, 9, 10, 12, 14, 15, 16, 18, 20], 2)
        L = lcm(a, b)
        if L <= 90 and gcd(a, b) > 1 and L not in (a, b):
            break
    side = next(s for s in range(1, 1000) if s % a == 0 and s % b == 0)
    assert side == L
    n = (L // a) * (L // b)
    wrong = [(a * b) // (gcd(a, b) ** 2) if (a * b) // (gcd(a, b) ** 2) != n else n + 1, (a * b // a) * (a * b // b), L // a + L // b, n * 2, n + L // a]
    ch, an = nmc(r, n, wrong, lo=0)
    prompt = ("가로가 %d cm, 세로가 %d cm인 직사각형 모양의 타일을 같은 방향으로 겹치지 않게 빈틈없이 늘어놓아 가장 작은 정사각형을 만들려고 합니다. "
              "타일은 모두 몇 장 필요합니까?") % (a, b)
    return dict(type="mc", prompt=prompt, choices=[str(c) + "장" for c in ch], answer=an,
                why="정사각형의 한 변은 %d, %d의 최소공배수 %d cm. 가로 %d장, 세로 %d장이므로 %d장." % (a, b, L, L // a, L // b, n), topic="최소공배수의 활용", level="상")


def s13(r):
    while True:
        a, b = r.sample(range(3, 16), 2)
        L = lcm(a, b)
        N = r.choice([100, 150, 200, 300])
        cnt = sum(1 for x in range(1, N + 1) if x % a == 0 and x % b == 0)
        if L != a * b and L not in (a, b) and 3 <= cnt <= 20:
            break
    return dict(type="short", prompt="1부터 %d까지의 자연수 중에서 %d의 배수도 되고 %d의 배수도 되는 수는 모두 몇 개인지 구하시오." % (N, a, b),
                answer=str(cnt), accept=[str(cnt), "%d개" % cnt, "%d 개" % cnt], unit="개",
                why="%d, %d의 공배수는 최소공배수 %d의 배수: %d ÷ %d = %d…이므로 %d개." % (a, b, L, N, L, N // L, cnt), topic="공배수", level="중")


def s14(r):
    (n1, u1), (n2, u2) = r.sample(ITEMS, 2)
    a, b, g = pair(r, 6, 18, 2, 7, 120)
    pa, pb = a // g, b // g
    prompt = ("%s %s %s %s 될 수 있는 대로 많은 봉지에 남김없이 똑같이 나누어 담으려고 합니다. 봉지는 몇 개 필요하고, 한 봉지에 %s %s 각각 %s 담아야 하는지 구하시오. (풀이 과정을 쓰시오.)"
              % (n1, jo("%d%s" % (a, u1), "와"), n2, jo("%d%s" % (b, u2), "를"), jo(n1, "와"), jo(n2, "를"), ("몇 %s씩" % u1) if u1 == u2 else ("몇 %s, 몇 %s씩" % (u1, u2))))
    model = "봉지 수는 %d, %d의 최대공약수이다. %d의 약수 %s, %d의 약수 %s 중 공통인 가장 큰 수는 %d이므로 봉지 %d개. 한 봉지에 %s %d ÷ %d = %d%s, %s %d ÷ %d = %d%s." % (
        a, b, a, ", ".join(map(str, divs(a))), b, ", ".join(map(str, divs(b))), g, g, n1, a, g, pa, u1, n2, b, g, pb, u2)
    return dict(type="essay", prompt=prompt, answer="봉지 %d개, %s %d%s, %s %d%s" % (g, n1, pa, u1, n2, pb, u2), h=48, model=model,
                keyPoints=["최대공약수 %d" % g, "봉지 %d개" % g, "%s %d%s, %s %d%s" % (n1, pa, u1, n2, pb, u2)],
                rubric=[{"text": "봉지 수가 %d, %d의 최대공약수임을 알고 %s 구함" % (a, b, jo(g, "를")), "points": 4},
                        {"text": "봉지 %d개" % g, "points": 2},
                        {"text": "한 봉지에 %s %d%s, %s %d%s" % (n1, pa, u1, n2, pb, u2), "points": 2}],
                topic="최대공약수의 활용", level="중상")


def s15(r):
    """직사각형 종이 → 가장 큰 정사각형"""
    a, b, g = pair(r, 4, 15, 2, 7, 120)
    n = (a // g) * (b // g)
    # 전수: 남김없이 자를 수 있는 정사각형 한 변 중 가장 큰 것
    assert max(s for s in range(1, min(a, b) + 1) if a % s == 0 and b % s == 0) == g
    prompt = ("가로가 %d cm, 세로가 %d cm인 직사각형 모양의 종이를 남는 부분 없이 크기가 같은 정사각형 여러 개로 자르려고 합니다. "
              "정사각형을 될 수 있는 대로 크게 자를 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 정사각형의 한 변의 길이는 몇 cm인지 구하시오.\n(2) 정사각형은 모두 몇 개 만들어지는지 구하시오.") % (b, a)
    model = "(1) 한 변의 길이는 %d, %d의 최대공약수이므로 %d cm. (2) 가로로 %d ÷ %d = %d개, 세로로 %d ÷ %d = %d개이므로 %d × %d = %d개." % (
        b, a, g, b, g, b // g, a, g, a // g, b // g, a // g, n)
    return dict(type="essay", prompt=prompt, answer="(1) %d cm (2) %d개" % (g, n), h=56, model=model,
                keyPoints=["최대공약수 %d" % g, "가로 %d개, 세로 %d개" % (b // g, a // g), "%d개" % n],
                rubric=[{"text": "한 변의 길이가 두 수의 최대공약수임을 앎", "points": 3}, {"text": "(1) %d cm" % g, "points": 2},
                        {"text": "가로 %d개, 세로 %d개를 구함" % (b // g, a // g), "points": 3}, {"text": "(2) %d개" % n, "points": 2}],
                topic="최대공약수의 활용", level="상")


def s16(r):
    """톱니바퀴"""
    while True:
        a, b = r.sample(range(12, 49), 2)
        L = lcm(a, b)
        if gcd(a, b) >= 3 and L <= 300 and L != a * b and L not in (a, b):     # 한쪽이 1바퀴만 도는 경우(배수 관계)는 뺀다
            break
    ra, rb = L // a, L // b
    while True:
        K = r.randint(ra * 2 + 1, ra * 6)
        if K % ra:                                      # 마지막 바퀴가 끝나는 순간에 딱 맞물리는 경우(세는지 애매함)는 피한다
            break
    # 전수 모의: 처음 맞물린 톱니 쌍이 다시 맞물리는 때 = 지나간 톱니 수가 a와 b의 공배수
    meets = [t for t in range(1, K * a + 1) if t % a == 0 and t % b == 0]
    assert meets[0] == L
    cnt = len(meets)
    assert cnt == K * a // L
    prompt = ("톱니 수가 %d개인 톱니바퀴 ㉮와 %d개인 톱니바퀴 ㉯가 서로 맞물려 돌아가고 있습니다. 처음에 맞물렸던 두 톱니가 다시 맞물리는 것에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 처음에 맞물렸던 두 톱니가 처음으로 다시 맞물릴 때까지 ㉮와 ㉯는 각각 몇 바퀴 도는지 구하시오.\n"
              "(2) ㉮가 %d바퀴 도는 동안 처음에 맞물렸던 두 톱니는 몇 번 다시 맞물리는지 구하시오.") % (a, b, K)
    model = ("(1) 두 톱니가 다시 맞물리려면 맞물려 지나간 톱니 수가 %d, %d의 공배수여야 하므로 처음은 최소공배수 %d개. ㉮는 %d ÷ %d = %d바퀴, ㉯는 %d ÷ %d = %d바퀴. "
             "(2) ㉮가 %d바퀴 돌면 톱니 %d × %d = %d개가 지나가고, %d의 배수는 %d ÷ %d = %d…이므로 %d번.") % (
        a, b, L, L, a, ra, L, b, rb, K, a, K, K * a, L, K * a, L, K * a // L, cnt)
    return dict(type="essay", prompt=prompt, answer="(1) ㉮ %d바퀴, ㉯ %d바퀴 (2) %d번" % (ra, rb, cnt), h=64, model=model,
                keyPoints=["최소공배수 %d" % L, "㉮ %d바퀴, ㉯ %d바퀴" % (ra, rb), "지나간 톱니 %d개" % (K * a), "%d번" % cnt],
                rubric=[{"text": "다시 맞물릴 때 지나간 톱니 수가 %d, %d의 최소공배수 %d임을 구함" % (a, b, L), "points": 4},
                        {"text": "(1) ㉮ %d바퀴, ㉯ %d바퀴" % (ra, rb), "points": 3},
                        {"text": "㉮가 %d바퀴 도는 동안 지나간 톱니 수 %d개를 구함" % (K, K * a), "points": 3},
                        {"text": "(2) %d번" % cnt, "points": 4}],
                topic="최소공배수의 활용(톱니바퀴)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
