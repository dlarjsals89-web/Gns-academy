#!/usr/bin/env python3
"""초6-02 소수의 나눗셈 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 5)."""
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


META = dict(unit="e56-decdiv", tag="초6-02", title="소수의 나눗셈", grade="초6")


def d1(r, lo, hi, places):
    """lo~hi 사이, 소수 places 자리(끝자리 0 아님)인 소수"""
    while True:
        x = F(r.randint(int(lo * 10 ** places), int(hi * 10 ** places)), 10 ** places)
        if (x * 10 ** (places - 1)).denominator != 1:
            return x


def p10(x):
    """0.1, 0.01, 1, 10 … 처럼 소수점만 옮기면 되는 수인지"""
    return any(F(x) == F(10) ** k for k in range(-4, 5))


def dc(r, ans, wrong, **kw):
    """소수 보기: 실수 오답(wrong)을 먼저 쓰고, 정답 번호가 ②·③에 몰리지 않게 작은 쪽·큰 쪽 후보를 넉넉히 덧붙인다. 보기는 소수 셋째 자리까지만."""
    ans = F(ans)
    u = F(1, 10 ** max(1, len(dec(ans).split(".")[1]) if "." in dec(ans) else 1))      # 정답의 끝자리 단위
    extra = [ans * 10, ans / 10, ans + u, ans - u, ans * 100, ans / 100, ans + 2 * u, ans - 2 * u, ans + 10 * u, ans - 10 * u, ans + 3 * u, ans - 3 * u]
    return _bmc(r, ans, [w for w in list(wrong) + extra if w > 0 and is_fin(w, 3)], fmt=dec, lo=0, **kw)


def q1(r):
    q = d1(r, 1, 9, r.choice([1, 2])); n = r.randint(3, 9)
    a = q * n
    ans = a / n
    assert ans == q and is_fin(a)
    ch, k = dc(r, ans, [ans * 10, ans / 10, ans + F(1, 10), ans - F(1, 10), ans + F(1, 100)])
    return dict(type="mc", prompt="다음을 계산한 값은?\n%s ÷ %d" % (dec(a), n), choices=ch, answer=k,
                why="%s ÷ %d = %s" % (dec(a), n, dec(ans)), topic="(소수)÷(자연수)", level="하")


def q2(r):
    while True:
        b = d1(r, F(1, 10), 3, r.choice([1, 2]))
        q = d1(r, 1, 30, 1) if r.random() < .6 else F(r.randint(2, 40))
        a = b * q
        if is_fin(a, 3) and dec(a).count(".") and len(dec(a)) <= 6 and not p10(b):
            break
    ans = a / b
    assert ans * b == a
    ch, k = dc(r, ans, [ans * 10, ans / 10, ans * 100, a * b, ans + 1])
    return dict(type="mc", prompt="다음을 계산한 값은?\n%s ÷ %s" % (dec(a), dec(b)), choices=ch, answer=k,
                why="나누는 수와 나누어지는 수의 소수점을 똑같이 옮겨 계산하면 %s" % dec(ans), topic="(소수)÷(소수)", level="하")


def q3(r):
    while True:
        b = d1(r, F(1, 10), 5, r.choice([1, 2]))
        q = F(r.randint(2, 80))
        a = b * q
        if a.denominator == 1 and a <= 200 and not p10(b):
            break
    a = int(a); ans = int(q)
    ch, k = mc(r, ans, [ans // 10 if ans % 10 == 0 else ans * 10, ans * 10, ans * 100 if ans < 20 else ans // 2, F(a) * b if is_fin(F(a) * b) else ans + 1, ans + 1], fmt=dec, lo=0)
    return dict(type="mc", prompt="%d ÷ %s의 몫은?" % (a, dec(b)), choices=ch, answer=k,
                why="%d ÷ %s = %d" % (a, dec(b), ans), topic="(자연수)÷(소수)", level="하")


def rnd(x, k):
    """소수 k째 자리까지 반올림(정확히)"""
    y = x * 10 ** k
    return F(int(y + F(1, 2)), 10 ** k)


def q4(r):
    k = r.choice([1, 2])
    while True:
        a = d1(r, 1, 20, 1); b = r.choice([3, 6, 7, 9, 11, 12])
        x = a / b
        if not is_fin(x, 4) and rnd(x, k) != F(int(x * 10 ** k), 10 ** k):  # 올림이 일어나는 경우만
            break
    ans = rnd(x, k)
    trunc = F(int(x * 10 ** k), 10 ** k)
    wrong = [trunc, rnd(x, k + 1), rnd(x, k - 1) if k > 1 else rnd(x, 0), ans + F(1, 10 ** k), trunc - F(1, 10 ** k)]
    ch, kk = dc(r, ans, wrong)
    pos = {1: "첫째", 2: "둘째"}[k]
    return dict(type="mc", prompt="%s ÷ %d의 몫을 반올림하여 소수 %s 자리까지 나타낸 것은?" % (dec(a), b, pos), choices=ch, answer=kk,
                why="%s ÷ %d = %s… 이므로 소수 %s 자리에서 반올림하면 %s" % (dec(a), b, dec(F(int(x * 10 ** (k + 2)), 10 ** (k + 2))), "%s" % {1: "둘째", 2: "셋째"}[k], dec(ans)),
                topic="몫을 반올림하여 나타내기", level="하")


def q5(r):
    item, unit, box = r.choice([("쌀", "kg", "봉지"), ("밀가루", "kg", "봉지"), ("주스", "L", "병"), ("물", "L", "병")])
    while True:
        tot = d1(r, 10, 60, 1); per = r.choice([2, 3, 4, 5, 6, 7])
        cnt = int(tot // per); rem = tot - cnt * per
        if rem.denominator > 1 and cnt >= 3:
            break
    assert 0 < rem < per and cnt * per + rem == tot
    ch, k = dc(r, rem, [rem / 10, rem * 10, rem - int(rem) if rem > 1 else rem + 1, per - rem, rem + 1])
    return dict(type="mc", prompt="%s %s 한 %s에 %d %s씩 나누어 담으려고 합니다. 담을 수 있는 만큼 %s에 가득 담고 남는 %s 몇 %s입니까?" % (item, jo(dec(tot) + " " + unit, "을", "를"), box, per, unit, box, jo(item, "은", "는"), unit),
                choices=ch, answer=k, why="%s ÷ %d = %d … %s 이므로 %d%s에 담고 %s 남는다." % (dec(tot), per, cnt, dec(rem), cnt, box, jo(dec(rem) + " " + unit, "이", "가")),
                topic="나누어 주고 남는 양", level="중")


def q6(r):
    while True:
        b = d1(r, F(1, 10), 4, r.choice([1, 2]))
        x = d1(r, 1, 30, r.choice([1, 2]))
        wrongv = x * b; ans = x / b
        if is_fin(ans, 2) and is_fin(wrongv, 2) and len(dec(wrongv)) <= 6 and not p10(b):
            break
    assert (wrongv / b) / b == ans
    ch, k = dc(r, ans, [x, wrongv / b * b, wrongv, wrongv * b, ans * 10, ans / 10])
    return dict(type="mc", prompt="어떤 수를 %s 나누어야 할 것을 잘못하여 곱했더니 %s 되었습니다. 바르게 계산한 몫은?" % (jo(dec(b), "으로", "로"), jo(dec(wrongv), "이", "가")), choices=ch, answer=k,
                why="어떤 수 = %s ÷ %s = %s, 바른 몫 = %s ÷ %s = %s" % (dec(wrongv), dec(b), dec(x), dec(x), dec(b), dec(ans)), topic="잘못 계산한 식", level="중")


def q7(r):
    while True:
        h = r.randint(1, 4); m = r.choice([6, 12, 18, 24, 30, 36, 42, 48, 54])
        T = h + F(m, 60)
        sp = r.choice(range(40, 100, 5))
        dist = sp * T
        if is_fin(dist, 1) and dist.denominator == 1:
            break
    ans = F(sp)
    wrong = [dist / (h + F(m, 100)), dist / h, dist / (h + 1), ans + 5, ans - 5, ans + 10, ans - 10, ans + 15, ans - 15, ans + 20, ans - 20]
    ch, k = _bmc(r, ans, [w for w in wrong if is_fin(w, 2)], fmt=dec, lo=0)
    return dict(type="mc", prompt="일정한 빠르기로 %d시간 %d분 동안 %d km를 달리는 자동차가 있습니다. 이 자동차는 1시간 동안 몇 km를 달립니까?" % (h, m, dist), choices=ch, answer=k,
                why="%d분 = %s시간이므로 %d ÷ %s = %d (km)" % (m, dec(F(m, 60)), dist, dec(T), sp), topic="시간을 소수로 나타내어 나누기", level="중")


def q8(r):
    shape = r.choice(["삼각형", "평행사변형"])
    while True:
        base = d1(r, 2, 15, r.choice([0, 1])) if False else F(r.randint(20, 150), 10)
        h = F(r.randint(15, 120), 10)
        S = base * h / 2 if shape == "삼각형" else base * h
        if is_fin(S, 2) and (S * 100).denominator == 1 and len(dec(S)) <= 6:
            break
    ans = (S * 2 if shape == "삼각형" else S) / base
    assert ans == h
    wrong = [S / base, S * 2 / base, ans * 10, ans / 2, ans + F(1, 2)]
    ch, k = dc(r, ans, wrong)
    return dict(type="mc", prompt="넓이가 %s cm^2이고 밑변의 길이가 %s cm인 %s의 높이는 몇 cm입니까?" % (dec(S), dec(base), shape), choices=ch, answer=k,
                why="높이 = %s ÷ %s = %s (cm)" % ("%s × 2" % dec(S) if shape == "삼각형" else dec(S), dec(base), dec(ans)), topic="도형과 소수의 나눗셈", level="중")


def q9(r):
    kind = r.choice(["큰", "작은"])
    form = r.choice(["소", "자"])                       # (□.□) ÷ (□.□) 또는 (□□) ÷ (□.□) — 회차마다 모양이 달라지게
    top = (lambda a, b: F(a * 10 + b, 10)) if form == "소" else (lambda a, b: F(a * 10 + b))
    for _ in range(500):
        cards = sorted(r.sample(range(1, 10), 4))
        res = []
        for a, b, c, d in itertools.permutations(cards, 4):
            res.append(((a, b, c, d), top(a, b) / (c + F(d, 10))))
        best = max(res, key=lambda t: t[1]) if kind == "큰" else min(res, key=lambda t: t[1])
        if is_fin(best[1], 3 if form == "소" else 2):
            break
    else:
        raise AssertionError("q9 후보 없음")
    (a, b, c, d), ans = best
    vals = sorted(set(v for _, v in res if is_fin(v, 3) and v != ans))
    wrong = [ans * 10, ans / 10] + (vals[-2:] if kind == "큰" else vals[:2])
    ch, k = dc(r, ans, wrong)
    prompt = ("수 카드 %s 4장을 한 번씩만 모두 사용하여 %s ÷ (□.□)의 나눗셈식을 만들려고 합니다. 몫이 가장 %s 때의 몫은?" % (", ".join(map(str, cards)), "(□.□)" if form == "소" else "(□□)", "클" if kind == "큰" else "작을"))
    return dict(type="mc", prompt=prompt, choices=ch, answer=k,
                why="몫이 가장 %s려면 나누어지는 수는 가장 %s게, 나누는 수는 가장 %s게: %s ÷ %d.%d = %s" % ("크" if kind == "큰" else "작으", "크" if kind == "큰" else "작", "작" if kind == "큰" else "크", dec(top(a, b)), c, d, dec(ans)),
                topic="수 카드로 나눗셈식 만들기", level="상")


def q10(r):
    while True:
        b = r.choice([3, 6, 7, 9, 11, 12, 13, 27, 33, 37])
        a = r.randint(1, 3 * b)
        x = F(a, b)
        if not is_fin(x, 10) and a % b:
            break
    n = r.randint(10, 40)
    frac = x - int(x)
    digit = int(frac * 10 ** n) % 10
    # 긴 나눗셈으로 한 번 더
    rem = a % b
    for _ in range(n):
        rem *= 10; dg = rem // b; rem %= b
    assert dg == digit
    digs = [int(frac * 10 ** i) % 10 for i in range(1, 13)]
    wrong = [dd for dd in digs if dd != digit] + [(digit + 1) % 10, (digit + 9) % 10, (digit + 2) % 10, (digit + 5) % 10]
    ch, k = mc(r, digit, wrong, fmt=str, lo=-1, hi=9)
    return dict(type="mc", prompt="%d ÷ %d의 몫을 소수로 나타낼 때, 소수 %d째 자리 숫자는?" % (a, b, n), choices=ch, answer=k,
                why="%d ÷ %d = %s… 처럼 숫자가 되풀이되므로 규칙을 찾으면 소수 %d째 자리 숫자는 %d" % (a, b, dec(F(int(x * 10 ** 8), 10 ** 8)), n, digit),
                topic="몫의 소수점 아래 규칙", level="상")


def q11(r):
    while True:
        dv = d1(r, F(11, 10), 9, 1); q = r.randint(3, 12)
        rem = d1(r, F(1, 10), dv - F(1, 10), 1)
        x = dv * q + rem
        e = d1(r, F(1, 10), 3, r.choice([1, 2]))
        ans = x / e
        if 0 < rem < dv and is_fin(ans, 2) and ans != int(ans) or (0 < rem < dv and ans.denominator == 1 and is_fin(ans)):
            if is_fin(ans, 2) and ans < 400 and not p10(e):
                break
    ch, k = dc(r, ans, [(dv * q) / e, (x + rem) / e if is_fin((x + rem) / e, 3) else ans + 1, ans * 10, ans / 10, x * e])
    return dict(type="mc", prompt="어떤 수를 %s 나누었더니 몫이 자연수 %d이고 나머지가 %s습니다. 어떤 수를 %s 나눈 몫은?" % (jo(dec(dv), "으로", "로"), q, jo(dec(rem), "이었", "였"), jo(dec(e), "으로", "로")),
                choices=ch, answer=k, why="어떤 수 = %s × %d + %s = %s, %s ÷ %s = %s" % (dec(dv), q, dec(rem), dec(x), dec(x), dec(e), dec(ans)),
                topic="나눗셈의 검산과 활용", level="상")


def q12(r):
    while True:
        L = r.randint(15, 40); t = d1(r, 1, 3, 1); b = d1(r, F(2, 10), F(15, 10), 1)
        left = r.randint(3, L - 5)
        rate = b / t
        ans = (L - left) / rate
        if is_fin(rate, 3) and is_fin(ans, 1) and ans < 200:
            break
    ch, k = dc(r, ans, [L / rate, left / rate, (L - left) * rate, ans + F(1, 2), (L - left) / b])
    return dict(type="mc", prompt="길이가 %d cm인 양초가 있습니다. 이 양초는 %s분에 %s cm씩 일정하게 탑니다. 양초에 불을 붙인 뒤 남은 길이가 %d cm가 될 때까지 걸리는 시간은 몇 분입니까?" % (L, dec(t), dec(b), left),
                choices=ch, answer=k, why="1분에 %s ÷ %s = %s (cm)씩 타고, 탄 길이는 %d − %d = %d (cm)이므로 %d ÷ %s = %s (분)" % (dec(b), dec(t), dec(rate), L, left, L - left, L - left, dec(rate), dec(ans)),
                topic="소수의 나눗셈 활용(두 단계)", level="상")


def s13(r):
    while True:
        n = r.randint(4, 15); per = d1(r, F(2, 10), 2, r.choice([1, 2])); box = d1(r, F(3, 10), 2, 1)
        W = per * n + box
        if is_fin(W, 2):
            break
    ans = (W - box) / n
    assert ans == per
    return dict(type="short", prompt="무게가 똑같은 책 %d권을 상자에 넣고 무게를 재었더니 %s kg이었습니다. 빈 상자의 무게가 %s kg일 때, 책 한 권의 무게는 몇 kg인지 구하시오." % (n, dec(W), dec(box)),
                answer=dec(ans), accept=[dec(ans), dec(ans) + " kg", dec(ans) + "kg"], unit="kg", why="(%s − %s) ÷ %d = %s (kg)" % (dec(W), dec(box), n, dec(ans)), topic="소수의 나눗셈 활용", level="중")


def s14(r):
    while True:
        A = d1(r, 1, 6, 1); P = d1(r, F(3, 10), 3, 1)
        per = A / P
        W = d1(r, 5, 40, 1)
        need = W / per
        if is_fin(per, 2) and is_fin(need, 2) and per != int(per) or (per.denominator == 1 and is_fin(need, 2)):
            if is_fin(per, 2) and is_fin(need, 2) and A != P:
                break
    prompt = "벽 %s m^2를 칠하는 데 페인트 %s L가 필요합니다. 같은 방법으로 벽 %s m^2를 칠하려면 페인트는 몇 L가 필요합니까?" % (dec(A), dec(P), dec(W))
    model = "페인트 1 L로 칠할 수 있는 벽은 %s ÷ %s = %s (m^2)입니다. 따라서 필요한 페인트는 %s ÷ %s = %s (L)입니다." % (dec(A), dec(P), dec(per), dec(W), dec(per), dec(need))
    return ess(prompt, dec(need) + " L", model,
               [("페인트 1 L로 칠할 수 있는 넓이를 구하는 식 %s ÷ %s" % (dec(A), dec(P)), 3), ("1 L로 칠하는 넓이 %s m^2" % dec(per), 2),
                ("필요한 페인트 %s ÷ %s = %s L (%s ÷ %s × %s 처럼 다른 순서로 바르게 구해도 인정)" % (dec(W), dec(per), dec(need), dec(W), dec(A), dec(P)), 3)], h=46, topic="소수의 나눗셈 활용(두 단계)", level="중상")


def s15(r):
    while True:
        tot = d1(r, 10, 50, 1); per = r.choice([F(3, 2), F(2), F(5, 2), F(3), F(6, 5), F(4)])
        cnt = int(tot // per); rem = tot - cnt * per
        people = r.choice([2, 3, 4, 5])
        each = rem / people
        if 0 < rem < per and is_fin(each, 3) and cnt >= 3:
            break
    head = "주스 %s L를 한 병에 %s L씩 나누어 담으려고 합니다. 다음 물음에 답하시오." % (dec(tot), dec(per))
    p1 = "주스를 몇 병까지 담을 수 있고, 남는 주스는 몇 L인지 구하시오."
    p2 = "남는 주스를 %d명이 똑같이 나누어 마시면 한 사람이 마시는 주스는 몇 L인지 구하시오." % people
    model = "(1) %s ÷ %s = %d … %s 이므로 %d병까지 담을 수 있고 %s L가 남는다. (검산: %s × %d + %s = %s) (2) %s ÷ %d = %s (L)" % (
        dec(tot), dec(per), cnt, dec(rem), cnt, dec(rem), dec(per), cnt, dec(rem), dec(tot), dec(rem), people, dec(each))
    return ess2(head, p1, p2, "(1) %d병, %s L (2) %s L" % (cnt, dec(rem), dec(each)), model,
                [("(1) 나눗셈식 %s ÷ %s 세움" % (dec(tot), jo(dec(per), "을", "를")), 2), ("(1) %d병" % cnt, 2), ("(1) 남는 주스 %s L" % dec(rem), 2),
                 ("(2) %s ÷ %d = %s L" % (dec(rem), people, dec(each)), 4)], h=58, topic="나누어 주고 남는 양", level="상")


def s16(r):
    while True:
        t = d1(r, F(15, 10), 4, 1); sp = d1(r, F(8, 10), F(25, 10), 2)
        D0 = sp * t
        Ltr = F(r.randint(10, 40), 100); Lb = d1(r, F(5, 10), 6, r.choice([1, 2]))
        tm = (Lb + Ltr) / sp
        if is_fin(D0, 2) and is_fin(tm, 2) and tm.denominator != 1 or (is_fin(D0, 2) and tm.denominator == 1):
            if is_fin(D0, 2) and is_fin(tm, 2) and len(dec(D0)) <= 5:
                break
    assert tm * sp == Lb + Ltr and D0 / t == sp
    head = "길이가 %s km인 기차가 일정한 빠르기로 %s분 동안 %s km를 달립니다. 다음 물음에 답하시오." % (dec(Ltr), dec(t), dec(D0))
    p1 = "이 기차가 1분 동안 달리는 거리는 몇 km인지 구하시오."
    p2 = "이 기차가 같은 빠르기로 길이가 %s km인 다리를 완전히 건너는 데 걸리는 시간은 몇 분인지 구하시오." % dec(Lb)
    model = ("(1) %s ÷ %s = %s (km). (2) 다리를 완전히 건너려면 기차의 맨 앞이 다리에 들어설 때부터 맨 뒤가 다리를 빠져나올 때까지 (다리 길이) + (기차 길이) = %s + %s = %s (km)를 달려야 한다. "
             "따라서 %s ÷ %s = %s (분)." % (dec(D0), dec(t), dec(sp), dec(Lb), dec(Ltr), dec(Lb + Ltr), dec(Lb + Ltr), dec(sp), dec(tm)))
    return ess2(head, p1, p2, "(1) %s km (2) %s분" % (dec(sp), dec(tm)), model,
                [("(1) 식 %s ÷ %s 세움" % (dec(D0), jo(dec(t), "을", "를")), 3), ("(1) %s km" % dec(sp), 3),
                 ("(2) 달려야 하는 거리를 (다리 길이) + (기차 길이) = %s km로 구함" % dec(Lb + Ltr), 4), ("(2) %s분" % dec(tm), 4)], h=72, topic="소수의 나눗셈 활용(기차와 다리)", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
