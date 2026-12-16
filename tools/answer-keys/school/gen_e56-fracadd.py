#!/usr/bin/env python3
"""초5-04 분수의 덧셈과 뺄셈 — ③ 응용·심화 학교 시험형 20회 (출제팀 3)."""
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


META = dict(unit="e56-fracadd", tag="초5-04", title="분수의 덧셈과 뺄셈", grade="초5")
DEN = [2, 3, 4, 5, 6, 8, 9, 10, 12, 15]
M = mixed


def lcm(a, b):
    return a * b // gcd(a, b)




def pf(r, dens=DEN):
    """기약 진분수"""
    while True:
        q = r.choice(dens); p = r.randint(1, q - 1)
        if gcd(p, q) == 1:
            return F(p, q)


def two_pf(r, cond=lambda a, b: True, dens=DEN):
    for _ in range(5000):
        a, b = pf(r, dens), pf(r, dens)
        if a.denominator != b.denominator and cond(a, b):
            return a, b
    raise RuntimeError("two_pf")


def mx(r, lo=1, hi=5, dens=DEN):
    return r.randint(lo, hi) + pf(r, dens)


def naive_add(a, b):
    return F(a.numerator + b.numerator, a.denominator + b.denominator)


def q1(r):
    a, b = two_pf(r, lambda a, b: lcm(a.denominator, b.denominator) <= 30)
    ans = a + b
    L = lcm(a.denominator, b.denominator)
    wrong = [naive_add(a, b), F(a.numerator + b.numerator, a.denominator * b.denominator), ans + F(1, L), ans - F(1, L), F(a.numerator + b.numerator, L)]
    ch, an = mc(r, ans, wrong, fmt=M, lo=0)
    return dict(type="mc", prompt="다음을 계산하면?\n%s + %s" % (M(a), M(b)), choices=ch, answer=an,
                why="분모 %s 통분: %d/%d + %d/%d = %s." % (jo(L, "로"), a * L, L, b * L, L, mplain(ans)), topic="진분수의 덧셈", level="하")


def q2(r):
    a, b = two_pf(r, lambda a, b: a > b and lcm(a.denominator, b.denominator) <= 36)
    ans = a - b
    L = lcm(a.denominator, b.denominator)
    w = [ans + F(1, L), ans - F(1, L), a + b, F(abs(a.numerator - b.numerator), L) if a.numerator != b.numerator else ans + F(2, L), ans + F(1, a.denominator)]
    if a.denominator > b.denominator and a.numerator >= b.numerator:
        w.insert(0, F(a.numerator - b.numerator, a.denominator - b.denominator))
    ch, an = mc(r, ans, w, fmt=M, lo=0)
    return dict(type="mc", prompt="다음을 계산하면?\n%s − %s" % (M(a), M(b)), choices=ch, answer=an,
                why="분모 %s 통분: %d/%d − %d/%d = %s." % (jo(L, "로"), a * L, L, b * L, L, mplain(ans)), topic="진분수의 뺄셈", level="하")


def q3(r):
    while True:
        x, y = mx(r), mx(r)
        fx, fy = x - int(x), y - int(y)
        if fx.denominator != fy.denominator and fx + fy > 1 and lcm(fx.denominator, fy.denominator) <= 30:
            break
    ans = x + y
    L = lcm(fx.denominator, fy.denominator)
    wrong = [ans - 1, ans + 1, int(x) + int(y) + naive_add(fx, fy), ans - F(1, L), int(x) + int(y) + fx + fy - 1 + F(1, L)]
    ch, an = mc(r, ans, wrong, fmt=M, lo=0)
    return dict(type="mc", prompt="다음을 계산하면?\n%s + %s" % (M(x), M(y)), choices=ch, answer=an,
                why="자연수끼리 %d, 분수끼리 통분하여 %s → 받아올림하여 %s." % (int(x) + int(y), mplain(fx + fy), mplain(ans)), topic="대분수의 덧셈", level="하")


def q4(r):
    while True:
        x, y = mx(r, 3, 8), mx(r, 1, 4)
        fx, fy = x - int(x), y - int(y)
        if fx.denominator != fy.denominator and fx < fy and x > y + 1 and lcm(fx.denominator, fy.denominator) <= 30:
            break
    ans = x - y
    L = lcm(fx.denominator, fy.denominator)
    wrong = [int(x) - int(y) + (fy - fx), ans + 1, ans - 1, ans + F(1, L), ans - F(1, L)]
    ch, an = mc(r, ans, wrong, fmt=M, lo=0)
    return dict(type="mc", prompt="다음을 계산하면?\n%s − %s" % (M(x), M(y)), choices=ch, answer=an,
                why="분수끼리 뺄 수 없으므로 자연수에서 1을 받아내림: %s − %s = %s." % (mplain(x), mplain(y), mplain(ans)), topic="대분수의 뺄셈(받아내림)", level="하")


def q5(r):
    """계산 결과가 가장 큰(작은) 것"""
    for _ in range(1000):
        es = []
        for _ in range(5):
            a, b = two_pf(r)
            if r.random() < 0.5:
                es.append(("%s + %s" % (M(a), M(b)), a + b))
            else:
                a, b = max(a, b), min(a, b)
                es.append(("%s − %s" % (M(a), M(b)), a - b))
        vals = [v for _, v in es]
        if len(set(vals)) == 5:
            break
    kind = r.choice(["큰", "작은"])
    t = (max if kind == "큰" else min)(es, key=lambda e: e[1])
    ch, an = shuffled(r, t[0], [e for e, _ in es if e != t[0]])
    return dict(type="mc", prompt="다음 중 계산 결과가 가장 %s 것은?" % kind, choices=ch, answer=an,
                why=" / ".join("%s = %s" % (e.replace("[[", "").replace("]]", ""), mplain(v)) for e, v in es) + ".", topic="계산 결과 비교", level="중")


def q6(r):
    while True:
        a = mx(r, 1, 3); b = mx(r, 3, 7)
        fa, fb = a - int(a), b - int(b)
        if fa.denominator != fb.denominator and b > a + 1:
            break
    kind = r.choice(["□ + %s = %s", "%s + □ = %s", "□ − %s = %s"])
    if kind.startswith("□ −"):
        ans = a + b
        prompt = kind % (M(a), M(b))
        wrong = [b - a, ans + 1, ans - 1, b - a + 1]
    else:
        ans = b - a
        prompt = kind % (M(a), M(b)) if kind.startswith("□") else kind % (M(a), M(b))
        wrong = [a + b, ans + 1, ans - 1, ans + F(1, lcm(fa.denominator, fb.denominator))]
    ch, an = mc(r, ans, wrong, fmt=M, lo=0)
    return dict(type="mc", prompt="□ 안에 알맞은 수는?\n" + prompt, choices=ch, answer=an,
                why="덧셈과 뺄셈의 관계를 이용하면 □ = %s." % mplain(ans), topic="□ 안의 수 구하기", level="중")


def q7(r):
    while True:
        A, B, C = mx(r, 2, 5), mx(r, 1, 2), mx(r, 0, 2)
        if lcm(lcm(A.denominator, B.denominator), C.denominator) > 60:      # 공통분모가 180처럼 커지는 계산은 뺀다
            continue
        if A > B and len({(A - int(A)).denominator, (B - int(B)).denominator, (C - int(C)).denominator}) >= 2 and C > 0:
            break
    ans = A - B + C
    ch, an = mc(r, ans, [A - B - C if A - B - C > 0 else A + B - C, A + B + C, ans + 1, ans - 1], fmt=M, lo=0)
    prompt = "물통에 물이 %s L 들어 있었습니다. 그중에서 %s L를 사용하고 %s L를 더 부었습니다. 지금 물통에 들어 있는 물은 몇 L입니까?" % (M(A), M(B), M(C))
    return dict(type="mc", prompt=prompt, choices=[c + " L" for c in ch], answer=an,
                why="%s − %s + %s = %s (L)." % (mplain(A), mplain(B), mplain(C), mplain(ans)), topic="분수의 덧셈과 뺄셈 활용", level="중")


def q8(r):
    while True:
        a, b, c = pf(r), pf(r), pf(r)
        if len({a.denominator, b.denominator, c.denominator}) == 3 and a + b - c > 0 and lcm(lcm(a.denominator, b.denominator), c.denominator) <= 40:
            break
    ans = a + b - c
    ch, an = mc(r, ans, [a + b + c, a - b + c if a - b + c > 0 else ans + 1, abs(a - b - c) if a - b - c != 0 else ans + 2, ans + F(1, lcm(a.denominator, b.denominator))], fmt=M, lo=0)
    return dict(type="mc", prompt="다음을 계산하면?\n%s + %s − %s" % (M(a), M(b), M(c)), choices=ch, answer=an,
                why="앞에서부터 차례로: %s + %s = %s, %s − %s = %s." % (mplain(a), mplain(b), mplain(a + b), mplain(a + b), mplain(c), mplain(ans)), topic="세 분수의 덧셈과 뺄셈", level="중")


def q9(r):
    while True:
        a, b = mx(r, 0, 2), mx(r, 0, 2)
        c = mx(r, 1, 3)
        if lcm(lcm(a.denominator, b.denominator), c.denominator) > 60:
            continue
        if a + b > c and c > max(a, b) and len({(a - int(a)).denominator, (b - int(b)).denominator, (c - int(c)).denominator}) == 3:
            break
    ans = a + b - c
    ch, an = mc(r, ans, [a + b, a + b + c, c - a if c > a else ans + 1, ans + 1, abs(c - b)], fmt=M, lo=0)
    prompt = ("집에서 학교까지는 %s km, 학교에서 도서관까지는 %s km입니다. 집에서 도서관까지 바로 가는 길은 %s km일 때, "
              "학교를 거쳐 도서관에 가는 길은 바로 가는 길보다 몇 km 더 멉니까?") % (M(a), M(b), M(c))
    return dict(type="mc", prompt=prompt, choices=[x + " km" for x in ch], answer=an,
                why="(%s + %s) − %s = %s (km)." % (mplain(a), mplain(b), mplain(c), mplain(ans)), topic="분수의 덧셈과 뺄셈 활용", level="상")


def q10(r):
    acts = ["잠을 자는 데", "학교에서 공부하는 데", "운동하는 데", "책을 읽는 데"]
    while True:
        a, b = two_pf(r, lambda a, b: a + b < 1, dens=[3, 4, 6, 8, 12, 24])
        rest = 1 - a - b
        if rest > F(1, 12) and len({a.denominator, b.denominator, rest.denominator}) >= 2:
            break
    x, y = r.sample(acts[:2], 2)
    ch, an = mc(r, rest, [1 - a + b if 1 - a + b < 1 else rest + F(1, 24), a + b, rest + F(1, 12), rest - F(1, 24), F(1, 2) if rest != F(1, 2) else F(1, 3)], fmt=M, lo=0, hi=1)
    # (검수 2라운드) '공부하는 데 하루의 2/3(16시간), 잠자는 데 1/8(3시간)'처럼 있을 수 없는 하루가 나와 상황을 밭으로 바꿈. 난수 소비는 그대로.
    c1, c2 = ("배추", "무") if x == acts[0] else ("무", "배추")
    prompt = "어느 밭 전체의 %s에는 %s를 심고, 밭 전체의 %s에는 %s를 심었습니다. 아무것도 심지 않은 부분은 밭 전체의 얼마입니까?" % (fs(a), c1, fs(b), c2)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="밭 전체를 1로 보면 1 − %s − %s = %s." % (plain(a), plain(b), plain(rest)), topic="분수의 뺄셈 활용", level="상")


def q11(r):
    while True:
        a, b, c = mx(r, 1, 3), mx(r, 1, 3), mx(r, 1, 3)
        d = pf(r, [3, 4, 5, 6, 8, 10])
        if len({(a - int(a)).denominator, (b - int(b)).denominator, d.denominator}) >= 3 and lcm(lcm((a - int(a)).denominator, (b - int(b)).denominator), lcm((c - int(c)).denominator, d.denominator)) <= 60:
            break
    ans = a + b + c - d - d
    ch, an = mc(r, ans, [a + b + c - d, a + b + c, ans + 1, ans - d, a + b + c - d - d - d], fmt=M, lo=0)
    prompt = ("길이가 %s m, %s m, %s m인 색 테이프 3장을 %s m씩 겹치게 한 줄로 이어 붙였습니다. 이어 붙인 색 테이프의 전체 길이는 몇 m입니까?"
              % (M(a), M(b), M(c), M(d)))
    return dict(type="mc", prompt=prompt, choices=[x + " m" for x in ch], answer=an,
                why="겹친 곳은 2군데이므로 %s + %s + %s − %s − %s = %s (m)." % (mplain(a), mplain(b), mplain(c), mplain(d), mplain(d), mplain(ans)),
                topic="분수의 덧셈과 뺄셈 활용", level="상")


def q12(r):
    while True:
        a = pf(r, [2, 3, 4, 5, 6])
        c = r.choice([4, 6, 8, 9, 10, 12])
        T = mx(r, 1, 2, [2, 3, 4, 5, 6, 8])
        if a.denominator == c or T <= a:
            continue
        good = [x for x in range(1, 20 * c) if a + F(x, c) < T]
        if 2 <= len(good) <= 12 and (T - a) * c != int((T - a) * c):
            break
    ans = len(good)
    ch, an = mc(r, ans, [ans + 1, ans - 1, ans + 2, ans - 2], lo=0)
    return dict(type="mc", prompt="□ 안에 들어갈 수 있는 자연수는 모두 몇 개입니까?\n%s + [[□/%d]] < %s" % (M(a), c, M(T)), choices=[x + "개" for x in ch], answer=an,
                why="[[□/%d]] < %s − %s = %s이므로 □ < %s. □ = 1 ~ %d → %d개." % (c, mplain(T), mplain(a), mplain(T - a), mplain((T - a) * c), max(good), ans),
                topic="분수의 덧셈과 뺄셈과 수의 범위", level="상")


def s13(r):
    while True:
        A, B, C = mx(r, 4, 7), mx(r, 1, 3), mx(r, 1, 3)
        ds = [(v - int(v)).denominator for v in (A, B, C)]
        if len(set(ds)) == 3 and lcm(lcm(ds[0], ds[1]), ds[2]) <= 36 and A - B > 0:
            break
    ans = A - B + C
    return dict(type="short", prompt="다음을 계산하시오.\n%s − %s + %s" % (M(A), M(B), M(C)), answer=mplain(ans), accept=accepts(ans),
                why="%s − %s = %s, %s + %s = %s." % (mplain(A), mplain(B), mplain(A - B), mplain(A - B), mplain(C), mplain(ans)), topic="대분수의 덧셈과 뺄셈", level="중")


def s14(r):
    while True:
        A, B, C = mx(r, 4, 9), mx(r, 1, 3), mx(r, 0, 2)
        ds = [(v - int(v)).denominator for v in (A, B, C)]
        if len(set(ds)) >= 2 and A - B - C > 0 and lcm(lcm(ds[0], ds[1]), ds[2]) <= 30 and C > 0:
            break
    ans = A - B - C
    thing = r.choice([("끈", "m", "상자를 묶는 데", "선물을 포장하는 데"), ("리본", "m", "머리핀을 만드는 데", "꽃을 묶는 데"), ("밀가루", "kg", "빵을 만드는 데", "과자를 만드는 데")])
    n, u, x, y = thing
    prompt = "%s %s %s 있었습니다. 그중에서 %s %s %s, %s %s %s 사용했습니다. 남은 %s 몇 %s인지 식을 쓰고 답을 구하시오. (풀이 과정을 쓰시오.)" % (
        n, M(A), u, x, M(B), u, y, M(C), u + ("을" if u == "kg" else "를"), jo(n, "은"), u)
    prompt = prompt.replace("%s %s %s 있었습니다" % (n, M(A), u), "%s %s %s 있었습니다" % (jo(n, "이"), M(A), u))
    model = "%s − %s − %s = %s − %s = %s (%s)." % (mplain(A), mplain(B), mplain(C), mplain(A - B), mplain(C), mplain(ans), u)
    return dict(type="essay", prompt=prompt, answer="%s %s" % (mplain(ans), u), h=48, model=model,
                keyPoints=["식 %s − %s − %s" % (mplain(A), mplain(B), mplain(C)), "통분하여 계산", "답 %s %s" % (mplain(ans), u)],
                rubric=[{"text": "식을 세움: %s − %s − %s" % (mplain(A), mplain(B), mplain(C)), "points": 3},
                        {"text": "통분하여 바르게 계산함 (%s − %s = %s)" % (mplain(A), mplain(B), mplain(A - B)), "points": 3},
                        {"text": "답 %s %s" % (mplain(ans), u), "points": 2}],
                topic="분수의 뺄셈 활용", level="중상")


def s15(r):
    while True:
        a, b = mx(r, 1, 3), mx(r, 1, 4)
        if (a - int(a)).denominator != (b - int(b)).denominator:
            break
    kind = r.choice(["더해야", "빼야"])
    if kind == "더해야":
        x = b + a; right = x + a
        p = "어떤 수에 %s 더해야 할 것을 잘못하여 뺐더니 %s%s 되었습니다." % (jo(M(a), "를"), M(b), "가" if not _has(M(b)) else "이")
        eq, eq2 = "□ − %s = %s" % (mplain(a), mplain(b)), "%s + %s" % (mplain(x), mplain(a))
    else:
        x = a + b; b2 = x + a          # 어떤 수 x (빼도 0보다 크게), 잘못 계산: x + a = b2
        p = "어떤 수에서 %s 빼야 할 것을 잘못하여 더했더니 %s%s 되었습니다." % (jo(M(a), "를"), M(b2), "가" if not _has(M(b2)) else "이")
        eq, eq2 = "□ + %s = %s" % (mplain(a), mplain(b2)), "%s − %s" % (mplain(x), mplain(a))
        right = x - a
    prompt = p + " 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 어떤 수를 구하시오.\n(2) 바르게 계산한 값을 구하시오."
    model = "(1) 어떤 수를 □라 하면 %s, □ = %s. (2) %s = %s." % (eq, mplain(x), eq2, mplain(right))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (mplain(x), mplain(right)), h=56, model=model,
                keyPoints=["잘못 계산한 식 " + eq, "어떤 수 %s" % mplain(x), "바른 식 " + eq2, "답 %s" % mplain(right)],
                rubric=[{"text": "잘못 계산한 식을 세움: %s" % eq, "points": 3}, {"text": "(1) 어떤 수 %s" % mplain(x), "points": 3},
                        {"text": "바른 식을 세움: %s" % eq2, "points": 2}, {"text": "(2) %s" % mplain(right), "points": 2}],
                topic="잘못 계산한 식", level="상")


def _has(s):
    from t3_e5util import _final
    return _final(s) != ""


def s16(r):
    while True:
        cards = sorted(r.sample(range(1, 10), 3))
        allm = []
        for w, p, q in itertools.permutations(cards):
            if p < q:
                allm.append((F(w) + F(p, q), (w, p, q)))
        big = max(allm); small = min(allm)
        # 카드로 만든 분수가 이미 기약분수여야 한다(4, 6, 8 → 8 4/6 인데 정답표에 8 2/3 으로 적히는 일을 막는다)
        if gcd(cards[0], cards[1]) != 1 or gcd(cards[1], cards[2]) != 1:
            continue
        if big[0].denominator != small[0].denominator and (big[0] - int(big[0])).denominator > 1 and (small[0] - int(small[0])).denominator > 1:
            break
    d = big[0] - small[0]
    # 다른 방법: 가장 큰 대분수 = 큰 카드가 자연수, 나머지로 진분수
    assert big[1] == (cards[2], cards[0], cards[1]) and small[1] == (cards[0], cards[1], cards[2])
    prompt = ("수 카드 %s 한 번씩 모두 사용하여 대분수를 만들려고 합니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 만들 수 있는 가장 큰 대분수와 가장 작은 대분수를 구하시오.\n(2) (1)에서 구한 두 대분수의 차를 구하시오.") % jo(", ".join(map(str, cards)), "을")
    model = ("(1) 자연수 부분이 클수록 크므로 가장 큰 카드 %s 자연수로, 나머지로 진분수 %s 만든다: %s. 가장 작은 대분수는 가장 작은 카드 %s 자연수로: %s. "
             "(2) %s − %s = %s.") % (jo(cards[2], "를"), pj(cards[0], cards[1], "를"), mplain(big[0]), jo(cards[0], "를"), mplain(small[0]), mplain(big[0]), mplain(small[0]), mplain(d))
    return dict(type="essay", prompt=prompt, answer="(1) 가장 큰 대분수 %s, 가장 작은 대분수 %s (2) %s" % (mplain(big[0]), mplain(small[0]), mplain(d)), h=64, model=model,
                keyPoints=["가장 큰 대분수 %s" % mplain(big[0]), "가장 작은 대분수 %s" % mplain(small[0]), "통분", "차 %s" % mplain(d)],
                rubric=[{"text": "가장 큰 대분수 %s" % mplain(big[0]), "points": 3}, {"text": "가장 작은 대분수 %s" % mplain(small[0]), "points": 3},
                        {"text": "두 대분수를 통분하여 뺄셈을 바르게 함", "points": 4}, {"text": "(2) 차 %s" % mplain(d), "points": 4}],
                topic="수 카드로 대분수 만들기", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
