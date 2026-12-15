#!/usr/bin/env python3
"""초4-05 분수와 소수 — ③ 응용·심화 학교 시험형 20회분.
분수(부분과 전체, 단위분수, 진분수·가분수·대분수, 분수만큼은 얼마), 소수(소수 한·두 자리, 자릿값, 크기 비교, 10배·1/10).
분수는 Fraction, 소수는 0.001 단위 정수/Fraction 으로 계산해 실수 오차가 없다. 수 카드 문항은 전수 조사."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re


# ---- 정답 번호가 ③에 몰리지 않게 (common.mc 는 정답보다 작은/큰 오답 후보가 모자라면 자리를 가운데로 당긴다) ----
_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다. 앞의 후보(실수 유형 오답)가 먼저 쓰이고, 모자랄 때만 쓰인다."""
    pool = kw.pop("pool", None)   # (2라운드) 자리 재조정에 쓸 오답 후보를 문항이 직접 줄 때
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    ch, an = _mc_common(r, ans, wrong, **kw)
    # (2라운드) 정답 번호 고르게: 난수(r)는 더 쓰지 않고, 지금까지 덜 나온 자리에 정답이 오도록 정답보다 작은/큰 오답 개수만 다시 고른다.
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        fmt = kw.get("fmt") or fs; lo, hi = kw.get("lo"), kw.get("hi")
        okv = lambda v: isinstance(v, (int, F)) and not isinstance(v, bool) and (lo is None or v > lo) and (hi is None or v <= hi)
        cands = pool if pool is not None else wrong
        lows = list(dict.fromkeys(w for w in cands if okv(w) and w < ans))
        highs = list(dict.fromkeys(w for w in cands if okv(w) and w > ans))
        if isinstance(ans, int) and ans < 100:   # 작은 자연수 답: 작은 쪽 오답이 모자라면 1씩 작은 값으로 채움(0·음수 제외)
            st_ = 5 if ans % 5 == 0 and ans >= 10 else 1      # 15° 옆에 13°, 14°가 끼지 않게 5의 배수 답은 5씩
            lows += [ans - st_ * k for k in range(1, 5) if ans - st_ * k > 0 and okv(ans - st_ * k) and ans - st_ * k not in lows]
        feas = [t for t in range(5) if len(lows) >= t and len(highs) >= 4 - t]
        if feas:
            fr_, qn = sys._getframe(1), "?"          # 부른 문항 함수 이름(q1~q12) — 문항별로도 고르게
            while fr_ is not None and not re.fullmatch(r"q\d+", fr_.f_code.co_name):
                fr_ = fr_.f_back
            qn = fr_.f_code.co_name if fr_ is not None else "?"
            qt = _POS_Q.setdefault(qn, [0] * 5)
            t = min(feas, key=lambda t: (_POS_TALLY[t] + 3 * qt[t], abs(t - (int(an) - 1))))
            qt[t] += 1
            opts = sorted(lows[:t] + [ans] + highs[:4 - t])
            out = [fmt(o) for o in opts]
            if len(set(out)) == 5:
                _POS_TALLY[t] += 1
                return out, str(opts.index(ans) + 1)
        _POS_TALLY[int(an) - 1] += 1
    return ch, an


_POS_TALLY = [0] * 5
_POS_Q = {}

META = dict(unit="e34-frac", tag="초4-05", title="분수와 소수", grade="초4")


def J(x, pair):
    t = str(x)
    a, b = pair.split("/")
    c = t[-1]
    if "가" <= c <= "힣":
        jong = (ord(c) - 0xAC00) % 28
        bat, rieul = jong != 0, jong == 8
    else:
        m = re.search(r"\[\[(\d+)/\d+\]\]$", t)        # 분수는 분자를 마지막에 읽는다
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
    """Fraction → 소수 문자열 (0.001 단위까지, 끝의 0 없앰)"""
    x = F(x)
    v = x * 1000
    assert v.denominator == 1, x
    v = int(v)
    s = "%d.%03d" % (v // 1000, v % 1000)
    s = s.rstrip("0").rstrip(".")
    return s


def mx(x):
    """대분수 표기 2[[1/3]] (진분수면 [[1/3]], 자연수면 2)"""
    x = F(x)
    w, n = divmod(x.numerator, x.denominator)
    if n == 0:
        return str(w)
    return ("%d" % w if w else "") + "[[%d/%d]]" % (n, x.denominator)


def ok_mixed(t):
    """보기 문자열이 바른 대분수 꼴(자연수 + 진분수, 분자 1 이상)인지"""
    import re as _re
    m = _re.fullmatch(r"(\d+)\[\[(\d+)/(\d+)\]\]", t)
    return bool(m) and int(m.group(1)) >= 1 and 1 <= int(m.group(2)) < int(m.group(3))


def mxp(x):
    x = F(x)
    w, n = divmod(x.numerator, x.denominator)
    return ("%d " % w if w else "") + ("%d/%d" % (n, x.denominator) if n else "")


def imp(x):
    x = F(x)
    return "[[%d/%d]]" % (x.numerator, x.denominator)


def bar_svg(n, k):
    W = min(260, 22 * n + 20)
    w = (W - 10) / n
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="40" viewBox="0 0 %d 40">' % (W, W)
    for i in range(n):
        s += '<rect x="%.1f" y="6" width="%.1f" height="28" fill="%s" stroke="#000" stroke-width="1"/>' % (5 + i * w, w, "#bbb" if i < k else "#fff")
    return s + "</svg>"


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        n = r.randint(5, 12)
        k = r.randint(2, n - 1)
        if gcd(n, k) == 1:
            break
    ans = F(k, n)
    wrong = [F(n - k, n), F(k, n - k) if k < n - k else F(1, n), F(1, n), F(k, n + 1), F(k + 1, n)]
    pool = [F(n - k, n), F(1, n), F(k + 1, n), F(k - 1, n), F(k, n + 1), F(k, n - 1), F(k + 2, n), F(k - 2, n), F(n - 1, n), F(k + 1, n + 1)]
    ch, a = mc(r, ans, [w for w in wrong if w < 1], lo=0, hi=1, pool=[w for w in pool if 0 < w < 1 and w != ans])
    return dict(type="mc", prompt="전체를 똑같이 %s 나눈 것 중 색칠한 부분은 전체의 얼마입니까?" % J(n, "으로/로"), figure=bar_svg(n, k), choices=ch, answer=a,
                why="%d칸 중 %d칸이므로 %s입니다." % (n, k, plain(ans)), topic="부분과 전체", level="하")


def q2(r):
    while True:
        whole, d = r.randint(2, 6), r.randint(3, 9)
        n = r.randint(1, d - 1)
        if gcd(n, d) == 1:
            break
    x = F(whole * d + n, d)
    ans = mx(x)
    M = lambda w_, n_, d_: "%d[[%d/%d]]" % (w_, n_, d_)
    wrong = [M(whole + 1, n, d),                               # 몫을 하나 크게
             M(whole, n, x.numerator),                         # 분모 자리에 분자를 씀
             M(n, whole, d) if whole < d and n != whole else M(whole, n, d + 1),   # 몫과 나머지를 바꿈
             M(whole, d - n, d) if d - n != n else M(whole, n, d + 1),           # 분모 − 나머지
             M(whole - 1, n, d) if whole > 1 else M(whole + 2, n, d),
             M(whole, n + 1, d) if n + 1 < d else M(whole, n - 1, d), M(whole + 2, n, d)]
    wrong = [w for w in wrong if ok_mixed(w) and w != ans]
    ch, a = shuf(r, ans, wrong)
    return dict(type="mc", prompt="가분수 %s 대분수로 바르게 나타낸 것은 어느 것입니까?" % J(imp(x), "을/를"),
                choices=ch, answer=a, why="%d ÷ %d = %d … %d이므로 %s입니다." % (x.numerator, d, whole, n, mxp(x)), topic="가분수와 대분수", level="하")


def q3(r):
    a, b, c = r.randint(1, 9), r.randint(10, 19), r.randint(1, 9)
    tot = F(a) + F(b, 10) + F(c, 100)
    wrong = [F(a) + F(b % 10, 10) + F(c, 100), F(a) + F(b, 100) + F(c, 10) if b < 10 else F(a + 1) + F(b % 10, 100) + F(c, 1000),
             tot + 1, F(a) + F(b, 10) + F(c, 10), tot + F(1, 10)]
    ch, an = mc(r, tot, wrong, fmt=ds, lo=0)
    return dict(type="mc", prompt="1이 %d개, 0.1이 %d개, 0.01이 %d개인 수는 얼마입니까?" % (a, b, c), choices=ch, answer=an,
                why="0.1이 %d개이면 %s이므로 %d + %s + %s = %s입니다." % (b, ds(F(b, 10)), a, ds(F(b, 10)), ds(F(c, 100)), ds(tot)), topic="소수 두 자리 수", level="하")


def q4(r):
    while True:
        n = r.choice([3, 4, 5, 6, 7, 8, 9, 10])
        k = r.randint(2, n - 1)
        tot = n * r.randint(3, 9)
        if gcd(n, k) == 1 and tot <= 72:
            break
    ans = tot // n * k
    wrong = [tot // n, tot - ans, tot * k // 1 if tot * k < 300 else ans + 1, ans + tot // n, ans - tot // n]
    ch, a = mc(r, ans, wrong, lo=0)
    thing = r.choice(["구슬", "사탕", "색종이", "딱지"])
    return dict(type="mc", prompt="%s %d개의 %s 동생에게 주었습니다. 동생에게 준 %s 몇 개입니까?" % (thing, tot, J(fs(F(k, n)), "을/를"), J(thing, "은/는")),
                choices=[c + "개" for c in ch], answer=a, why="%d개를 똑같이 %d묶음으로 나누면 한 묶음은 %d개, %d묶음은 %d개입니다." % (tot, n, tot // n, k, ans),
                topic="분수만큼은 얼마인가", level="중")


def q5(r):
    a = r.randint(3, 12)
    b = a + r.randint(3, 9)
    ans = b - a - 1
    wrong = [b - a, b - a + 1, b - a - 2, b - 1, b - a + 2]
    ch, an = mc(r, ans, wrong, lo=0)
    sols = [m for m in range(1, 100) if F(1, b) < F(1, m) < F(1, a)]
    assert len(sols) == ans
    return dict(type="mc", prompt="□ 안에 들어갈 수 있는 자연수는 모두 몇 개입니까?\n[[1/%d]] < [[1/□]] < [[1/%d]]" % (b, a), choices=[c + "개" for c in ch], answer=an,
                why="단위분수는 분모가 작을수록 크므로 □는 %d보다 크고 %d보다 작습니다: %s." % (a, b, ", ".join(map(str, sols))), topic="단위분수의 크기 비교", level="중")


def q6(r):
    while True:
        d = r.randint(5, 9)
        vals = r.sample(range(d + 1, 4 * d), 5)
        if all(v % d for v in vals) and len({v // d for v in vals}) >= 2:
            break
    big = r.choice([True, False])
    t = max(vals) if big else min(vals)
    shown = []
    for v in vals:
        shown.append("%d[[%d/%d]]" % (v // d, v % d, d) if v > d and r.random() < .5 else "[[%d/%d]]" % (v, d))
    ans = shown[vals.index(t)]
    ch = shown
    return dict(type="mc", prompt="다음 중 가장 %s 수는 어느 것입니까?" % ("큰" if big else "작은"), choices=ch, answer=str(ch.index(ans) + 1),
                why="모두 가분수로 나타내면 분자가 %s이므로 가장 %s 수는 %s입니다." % (", ".join(map(str, vals)), "큰" if big else "작은", "%d/%d" % (t, d)),
                topic="분모가 같은 분수의 크기 비교", level="중")


def q7(r):
    while True:
        w = r.randint(1, 9)
        k = r.choice([1, 2])        # 빈칸: 소수 첫째(1) 또는 둘째(2) 자리
        L = [w, r.randint(0, 9), r.randint(0, 9)]
        R = list(L)
        R[k] = r.randint(1, 8)
        if k == 1:
            R[2] = r.randint(0, 9)
        sign = r.choice(["<", ">"])
        val = lambda D: D[0] * 100 + D[1] * 10 + D[2]
        good = []
        for x in range(10):
            T = list(L); T[k] = x
            if (val(T) < val(R)) if sign == "<" else (val(T) > val(R)):
                good.append(x)
        if 2 <= len(good) <= 8:
            break
    show = "%d.%s%s" % (L[0], "□" if k == 1 else L[1], "□" if k == 2 else L[2])
    ans = len(good)
    ch, a = mc(r, ans, [ans - 1, ans + 1, ans - 2, ans + 2, 10 - ans], lo=0, hi=10)
    return dict(type="mc", prompt="0부터 9까지의 숫자 중에서 □ 안에 들어갈 수 있는 숫자는 모두 몇 개입니까?\n%s %s %d.%d%d" % (show, sign, R[0], R[1], R[2]),
                choices=[c + "개" for c in ch], answer=a, why="□에 0부터 9까지 넣어 비교하면 %s → %d개." % (", ".join(map(str, good)), ans), topic="소수의 크기 비교", level="중")


def q8(r):
    while True:
        m = r.randint(11, 999)
        if m % 10:
            break
    base = F(m, 100)
    given = base / 10                     # 어떤 수의 1/10
    q = r.choice([("10배", F(10)), ("100배", F(100))])
    ans = base * q[1]
    wrong = [given * q[1], base / q[1] if (base / q[1] * 1000).denominator == 1 else ans * 10, base, ans * 10, ans / 10]
    pool = [ans * 10, ans / 10, ans * 100, ans / 100, ans * 1000, ans / 1000]      # 소수점 자리만 다른 값(27.45 같은 엉뚱한 보기 방지)
    ch, a = mc(r, ans, [w for w in wrong if (F(w) * 1000).denominator == 1], fmt=ds, lo=0, pool=[w for w in pool if (F(w) * 1000).denominator == 1])
    return dict(type="mc", prompt="어떤 수의 [[1/10]]은 %s입니다. 어떤 수의 %s 얼마입니까?" % (ds(given), J(q[0], "은/는")), choices=ch, answer=a,
                why="어떤 수는 %s의 10배인 %s이고, 그 %s %s입니다." % (ds(given), ds(base), J(q[0], "은/는"), ds(ans)), topic="소수의 10배, 1/10", level="중")


def q9(r):
    while True:
        cards = r.sample(range(1, 10), 4)
        forms = []
        for w, n, d in itertools.permutations(cards, 3):
            if n < d:
                forms.append((F(w * d + n, d), w, n, d))
        big = r.choice([True, False])
        forms.sort()
        target = forms[-1] if big else forms[0]
        if sum(1 for f in forms if f[0] == target[0]) == 1 and len({f[0] for f in forms}) >= 5:
            break
    sh = lambda f: "%d[[%d/%d]]" % f[1:]
    ans = sh(target)
    # 오답: 카드로 만들 수 있는 다른 대분수 중 정답에 가까운 것(자연수 부분이 같은 것 먼저)
    others = sorted((f for f in forms if f[0] != target[0]), key=lambda f: (f[1] != target[1], abs(f[0] - target[0])))
    wrong = []
    for f in others:
        if sh(f) not in wrong and len(wrong) < 4:
            wrong.append(sh(f))
    assert all(ok_mixed(w) for w in wrong + [ans])
    ch, a = shuf(r, ans, wrong)
    return dict(type="mc", prompt="숫자 카드 %s 중에서 3장을 골라 한 번씩만 사용하여 대분수를 만들려고 합니다. 만들 수 있는 가장 %s 대분수는 어느 것입니까?" % (", ".join(map(str, cards)), "큰" if big else "작은"),
                choices=ch, answer=a, why="자연수 부분에 가장 %s 카드를 놓고, 남은 카드로 가장 %s 진분수를 만들면 %d %d/%d (모든 경우 비교)." % ("큰" if big else "작은", "큰" if big else "작은", target[1], target[2], target[3]),
                topic="수 카드로 대분수 만들기", level="상")


def q10(r):
    while True:
        d = r.randint(3, 9)
        n = r.randint(d + 1, 6 * d)
        if gcd(n, d) == 1:
            break
    S, D = n + d, n - d
    ans = mx(F(n, d))
    q, rr = divmod(n, d)
    M = lambda w_, n_, d_: "%d[[%d/%d]]" % (w_, n_, d_)
    wrong = [M(rr, q, d) if 1 <= q < d and rr != q else "",       # 몫과 나머지를 바꿈
             M(q + 1, rr, d), M(q - 1, rr, d) if q > 1 else "", M(q, d - rr, d) if d - rr != rr else "",
             mx(F(n + 1, d - 1)) if d > 2 else "", mx(F(n - 1, d + 1)), M(q, rr + 1, d) if rr + 1 < d else "", M(q + 2, rr, d)]
    wrong = [w for w in dict.fromkeys(wrong) if w and ok_mixed(w) and w != ans]
    assert ok_mixed(ans)
    ch, a = shuf(r, ans, wrong)
    return dict(type="mc", prompt="분모와 분자의 합이 %d이고, 분자와 분모의 차가 %d인 가분수가 있습니다. 이 가분수를 대분수로 나타낸 것은 어느 것입니까?" % (S, D),
                choices=ch, answer=a, why="분자 = (%d + %d) ÷ 2 = %d, 분모 = (%d − %d) ÷ 2 = %d → [[%d/%d]] = %s." % (S, D, n, S, D, d, n, d, mxp(F(n, d))),
                topic="조건에 맞는 가분수", level="상")


def q11(r):
    while True:
        vals = set()
        while len(vals) < 5:
            kind = r.random()
            if kind < .3:
                v = r.randint(1, 29)
                if v % 10:
                    vals.add(("f10", v))
            elif kind < .55:
                v = r.randint(11, 299)
                if v % 100:                      # 2[[0/100]] 같은 꼴이 나오지 않게
                    vals.add(("f100", v))
            else:
                vals.add(("d", r.randint(11, 299)))
        vals = list(vals)
        num = lambda v: F(v[1], 10) if v[0] == "f10" else F(v[1], 100)
        nums = [num(v) for v in vals]
        if len(set(nums)) == 5 and max(nums) - min(nums) < 2:
            break
    def sh(v):
        if v[0] == "f10":
            return ("%d" % (v[1] // 10) if v[1] > 10 else "") + "[[%d/10]]" % (v[1] % 10)
        if v[0] == "f100":
            return ("%d" % (v[1] // 100) if v[1] > 100 else "") + "[[%d/100]]" % (v[1] % 100)
        return ds(F(v[1], 100))
    shown = [sh(v) for v in vals]
    order = sorted(range(5), key=lambda i: -nums[i])
    k = r.choice([2, 3])
    ans = shown[order[k - 1]]
    return dict(type="mc", prompt="다음 수를 큰 수부터 차례로 놓을 때, %d번째에 놓이는 수는 어느 것입니까?" % k, choices=shown, answer=str(shown.index(ans) + 1),
                why="모두 소수로 나타내면 %s이므로 큰 수부터 %s." % (", ".join(ds(x) for x in nums), ", ".join(ds(nums[i]) for i in order)), topic="분수와 소수의 크기 비교", level="상")


def q12(r):
    """사용하고 남은 양에서 처음 양 거꾸로 구하기 (14번 서술형과 겹치지 않는 유형)"""
    while True:
        d = r.choice([3, 4, 5, 6, 7, 8, 9]); n = r.randint(1, d - 1)
        unit = r.randint(3, 12)
        L = unit * d
        if gcd(n, d) == 1 and d - n >= 2 and L <= 96:
            break
    rest = unit * (d - n)
    ans = L
    assert F(n, d) * L + rest == L
    wrong = [rest // (d - n) * n, rest * d, rest + unit, rest * d // n if rest * d % n == 0 else L + unit, rest + n, L - unit, L + d]
    ch, a = mc(r, ans, [w for w in wrong if w != rest], lo=0)
    return dict(type="mc", prompt="리본 한 개의 %s만큼을 사용하였더니 %dcm가 남았습니다. 처음 리본의 길이는 몇 cm입니까?" % (fs(F(n, d)), rest),
                choices=[c + "cm" for c in ch], answer=a,
                why="남은 리본은 전체의 %d/%d이고 %d cm이므로 전체의 1/%d은 %d ÷ %d = %d(cm). 전체는 %d × %d = %d(cm)." % (d - n, d, rest, d, rest, d - n, unit, unit, d, L),
                topic="분수만큼에서 전체 구하기", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    a, b, c = r.randint(1, 8), r.randint(1, 9), r.randint(12, 39)
    tot = F(a) + F(b, 10) + F(c, 100)
    return dict(type="short", prompt="1이 %d개, 0.1이 %d개, 0.01이 %d개인 수를 소수로 쓰시오." % (a, b, c), answer=ds(tot), accept=["%.2f" % float(tot)] if "%.2f" % float(tot) != ds(tot) else [],
                why="0.01이 %d개는 %s → %d + %s + %s = %s." % (c, ds(F(c, 100)), a, ds(F(b, 10)), ds(F(c, 100)), ds(tot)), topic="소수 두 자리 수", level="중")


def s14(r):
    while True:
        d1, n1 = r.choice([3, 4, 5, 6, 7, 8]), None
        n1 = r.randint(1, d1 - 1)
        d2 = r.choice([2, 3, 4, 5])
        n2 = r.randint(1, d2 - 1)
        L = d1 * d2 * r.randint(1, 5)
        if gcd(n1, d1) == 1 and gcd(n2, d2) == 1 and 20 <= L <= 90:
            break
    a1 = L // d1 * n1
    left = L - a1
    if left % d2:
        return s14(r)
    a2 = left // d2 * n2
    ans = left - a2
    assert ans > 0 and a1 + a2 + ans == L
    thing = r.choice(["딸기", "쿠키", "사탕"])
    prompt = ("%s %d개 중에서 %s만큼은 언니가 먹고, 남은 %s %s만큼은 동생이 먹었습니다. 남은 %s 몇 개인지 구하시오. (풀이 과정을 쓰시오.)"
              % (thing, L, fs(F(n1, d1)), thing + "의", fs(F(n2, d2)), J(thing, "은/는")))
    return dict(type="essay", prompt=prompt, answer="%d개" % ans, h=40,
                model="%d의 %s → %d ÷ %d × %d = %d(개). 남은 것은 %d − %d = %d(개). %d의 %s → %d ÷ %d × %d = %d(개). 남은 것은 %d − %d = %d(개)." % (
                    L, mxp(F(n1, d1)), L, d1, n1, a1, L, a1, left, left, mxp(F(n2, d2)), left, d2, n2, a2, left, a2, ans),
                keyPoints=["언니 %d개" % a1, "남은 %d개" % left, "동생 %d개" % a2, "답 %d개" % ans],
                rubric=[{"text": "언니가 먹은 %d개를 구함" % a1, "points": 3}, {"text": "언니가 먹고 남은 %d개의 %s인 %d개를 구함" % (left, mxp(F(n2, d2)), a2), "points": 3},
                        {"text": "남은 %d개" % ans, "points": 2}],
                topic="분수만큼은 얼마인가", level="중상")


def s15(r):
    d = r.randint(5, 9)
    while True:
        w1, a1 = r.randint(1, 3), r.randint(1, d - 1)
        w2, a2 = w1 + r.randint(1, 2), r.randint(1, d - 1)
        lo_, hi_ = w1 * d + a1, w2 * d + a2
        if 4 <= hi_ - lo_ - 1 <= 15:
            break
    ans = hi_ - lo_ - 1
    sols = [m for m in range(1, 200) if F(lo_, d) < F(m, d) < F(hi_, d)]
    assert len(sols) == ans
    prompt = ("다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) %s %s 각각 가분수로 나타내시오.\n(2) □ 안에 들어갈 수 있는 자연수는 모두 몇 개인지 구하시오.\n%s < [[□/%d]] < %s"
              % (J("%d[[%d/%d]]" % (w1, a1, d), "과/와"), J("%d[[%d/%d]]" % (w2, a2, d), "을/를"), "%d[[%d/%d]]" % (w1, a1, d), d, "%d[[%d/%d]]" % (w2, a2, d)))
    return dict(type="essay", prompt=prompt, answer="(1) %d/%d, %d/%d (2) %d개" % (lo_, d, hi_, d, ans), h=46,
                model="(1) %d %d/%d = %d/%d, %d %d/%d = %d/%d. (2) %d/%d < □/%d < %d/%d 이므로 □는 %d보다 크고 %d보다 작은 자연수 %d, …, %d → %d개." % (
                    w1, a1, d, lo_, d, w2, a2, d, hi_, d, lo_, d, d, hi_, d, lo_, hi_, lo_ + 1, hi_ - 1, ans),
                keyPoints=["%d/%d" % (lo_, d), "%d/%d" % (hi_, d), "□는 %d보다 크고 %d보다 작음" % (lo_, hi_), "%d개" % ans],
                rubric=[{"text": "(1) %d[[%d/%d]] = [[%d/%d]]" % (w1, a1, d, lo_, d), "points": 2}, {"text": "(1) %d[[%d/%d]] = [[%d/%d]]" % (w2, a2, d, hi_, d), "points": 2},
                        {"text": "(2) □가 %d보다 크고 %d보다 작은 자연수임을 앎" % (lo_, hi_), "points": 3}, {"text": "(2) %d개" % ans, "points": 3}],
                topic="대분수와 가분수의 크기 비교", level="상")


def s16(r):
    for _ in range(500):
        cards = r.sample(range(1, 10), 4)      # 0이 없어야 4.90 같은 '소수 두 자리 수인가' 시비가 없다
        nums = {}
        for p in itertools.permutations(cards):
            v = F(p[0] * 100 + p[1] * 10 + p[2] * 1, 100)  # □.□□ 꼴(일의 자리 1개) — 4장 중 3장 사용
            nums.setdefault(v, p[:3])
        T = r.randint(2, 8)
        dist = sorted(nums, key=lambda v: (abs(v - T), v))
        if abs(dist[0] - T) != abs(dist[1] - T) and dist[0] != T and min(nums) < T < max(nums) and T not in cards:   # T가 카드에 없어야 아래·위를 모두 따져야 한다
            break
    else:
        raise AssertionError
    big = max(nums)
    near = dist[0]
    cs = ", ".join(map(str, cards[:3])) + ", " + J(cards[3], "이/가")
    prompt = ("숫자 카드 %s 있습니다. 이 중 3장을 골라 한 번씩만 사용하여 □.□□ 꼴의 소수 두 자리 수를 만들려고 합니다. 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 만들 수 있는 가장 큰 소수 두 자리 수를 구하시오.\n(2) 만들 수 있는 소수 두 자리 수 중에서 %d에 가장 가까운 수를 구하시오.") % (cs, T)
    below = max([v for v in nums if v < T], default=None)
    above = min([v for v in nums if v > T], default=None)
    cand = []
    if below is not None:
        cand.append("%d보다 작은 수 중 가장 큰 수 %s(차 %s)" % (T, ds(below), ds(T - below)))
    if above is not None:
        cand.append("%d보다 큰 수 중 가장 작은 수 %s(차 %s)" % (T, ds(above), ds(above - T)))
    assert near in (below, above)
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (ds(big), ds(near)), h=60,
                model="(1) 높은 자리부터 큰 숫자를 놓으면 %s. (2) %s. 이 중 %d에 더 가까운 수는 %s." % (ds(big), ", ".join(cand), T, ds(near)),
                keyPoints=["(1) %s" % ds(big)] + cand + ["(2) %s" % ds(near)],
                rubric=[{"text": "(1) 높은 자리부터 큰 숫자를 놓아야 함을 앎", "points": 3}, {"text": "(1) %s" % ds(big), "points": 3},
                        {"text": "(2) %d 바로 아래·바로 위의 수(%s)를 찾아 비교함" % (T, ", ".join(ds(v) for v in (below, above) if v is not None)), "points": 5},
                        {"text": "(2) %s" % ds(near), "points": 3}],
                topic="수 카드로 소수 만들기", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
