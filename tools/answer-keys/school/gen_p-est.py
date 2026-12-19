#!/usr/bin/env python3
"""확통-04 통계적 추정 — ③ 응용·심화 학교 시험형 생성기 (선택형 12 + 서답 1 + 서술 3 = 100점).
범위: 모집단과 표본, 표본평균 bar{X}의 평균·분산·표준편차와 분포, 모평균의 추정(신뢰구간과 그 길이), 표본비율의 분포와 모비율의 추정(2022 개정, 12/20 추가: 4·9번)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


# ---------------------------------------------------------------- 정답 번호 고르게 (검수 I팀, 12/15)
# 한 회차의 선택형 12문항에 정답 자리 ①~⑤를 2~3번씩 나눠 준다(문항 내용의 난수 순서는 건드리지 않는다).
# 오답은 주어진 후보(학생 실수 유형)를 먼저 쓰고, 정답보다 작은/큰 쪽이 모자랄 때만 '정답 ± 같은 간격' 값으로 채운다.
import random as _rnd
_mc_common = mc
_CNT = [0, 0, 0, 0, 0]          # 지금까지 정답이 놓인 번호별 횟수


def _slot(r):
    if not getattr(r, "_slots", None):
        rr = _rnd.Random(repr(r.getstate()[1][:6]))
        L = [0, 1, 2, 3, 4] * 3
        rr.shuffle(L)
        r._slots = L
    # 보기 후보가 모자라 원하는 자리에 못 놓은 문항이 있으면(예: ㄱㄴㄷ 조합, 실수 유형 오답만 쓰는 문항) 한쪽 번호가 모자라게 된다.
    # 그래서 이 회차에 남은 자리 가운데 지금까지(1회차부터 차례로 만든 누적) 가장 적게 나온 번호를 먼저 쓴다. run() 이 늘 1→20회 순서로 만들므로 결과는 매번 같다.
    t = min(r._slots, key=lambda x: (_CNT[x], x))
    r._slots.remove(t)
    return t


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
    out = _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=fmt, lo=lo, hi=hi)
    _CNT[int(out[1]) - 1] += 1
    return out


def bogi_opts(r, key, sets=("ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ")):
    """<보기> ㄱㄴㄷ 선택지 5개: 정답 조합이 놓일 자리를 고르게"""
    sets = list(sets)
    ki = sets.index(key)
    lows, highs = sets[:ki], sets[ki + 1:]
    t = _slot(r)
    t = max(min(t, len(lows)), 4 - len(highs))
    opts = sorted([key] + r.sample(lows, t) + r.sample(highs, 4 - t), key=sets.index)
    _CNT[opts.index(key)] += 1
    return opts, str(opts.index(key) + 1)
# ----------------------------------------------------------------

META = dict(unit="p-est", tag="확통-04", title="통계적 추정", grade="확률과 통계")
XB = "bar{X}"   # 인쇄 화면이 윗줄로 그린다 (결합 문자 X̅ 대신)
XL = "bar{x}"   # 표본평균의 값
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
TB = {F(1, 2): 1915, F(1): 3413, F(3, 2): 4332, F(2): 4772, F(5, 2): 4938, F(3): 4987}
ZS = [F(1), F(3, 2), F(2), F(5, 2)]
INF = F(99)
Z95, Z99 = F(196, 100), F(258, 100)
NOTE95 = "(단, Z가 표준정규분포를 따르는 확률변수일 때, P(|Z| ≤ 1.96) = 0.95로 계산한다.)"
NOTE99 = "(단, Z가 표준정규분포를 따르는 확률변수일 때, P(|Z| ≤ 2.58) = 0.99로 계산한다.)"
NOTEB = "(단, Z가 표준정규분포를 따르는 확률변수일 때, P(|Z| ≤ 1.96) = 0.95, P(|Z| ≤ 2.58) = 0.99로 계산한다.)"


def dec(x):
    """유한소수 Fraction → '12.34' (정확히)"""
    x = F(x)
    d = x.denominator
    k = 0
    while d % 2 == 0 or d % 5 == 0:
        d //= 2 if d % 2 == 0 else 5
    assert d == 1, ("유한소수가 아님", x)
    for nd in range(0, 7):
        if (x * 10 ** nd).denominator == 1:
            v = x * 10 ** nd
            sgn = "-" if v < 0 else ""
            v = abs(int(v))
            s = str(v).rjust(nd + 1, "0")
            return sgn + (s[:-nd] + "." + s[-nd:] if nd else s)
    raise AssertionError(x)


def _bat(w):
    """수식 끝을 읽는 소리의 받침: 0 없음 / 1 받침 / 2 ㄹ받침 (분수 a/b 는 'b분의 a' 로 읽으니 분자 끝 숫자)"""
    w = str(w).strip()
    if "/" in w:
        w = w.split("/")[0]
    d = [c for c in w if c.isdigit()][-1]
    return 2 if d in "178" else 1 if d in "036" else 0


def ro(w):
    return str(w) + ("으로" if _bat(w) == 1 else "로")


def gwa(w):
    return str(w) + ("과" if _bat(w) else "와")


def term(x):
    """유한소수(소수 넷째 자리 안쪽)인가"""
    return (F(x) * 10000).denominator == 1


def g(z):
    if z == 0:
        return 0
    if abs(z) == INF:
        return 5000 if z > 0 else -5000
    return TB[abs(z)] if z > 0 else -TB[abs(z)]


def pz(z1, z2):
    v = g(z2) - g(z1)
    assert 0 < v < 10000
    return v


def d4(v):
    assert 0 < v < 10000
    return "0.%04d" % v


def zs(z):
    return "%.1f" % float(z)


def ztable(need):
    need = {abs(z) for z in need if z != 0 and abs(z) != INF}
    cols = sorted(set(need) | set(ZS))
    while len(cols) > 5:
        extra = [c for c in cols if c not in need]
        cols.remove(extra[-1])
    return {"head": ["z"] + [zs(z) for z in cols], "rows": [["P(0 ≤ Z ≤ z)"] + [d4(TB[z]) for z in cols]]}


def zwrong(z1, z2, ans):
    out = []
    t1, t2 = abs(g(z1)), abs(g(z2))
    def tryp(a, b):
        try:
            if a < b:
                out.append(pz(a, b))
        except (AssertionError, KeyError):
            pass
    for a, b in [(-z2, -z1), (z1, -z2) if z2 != INF else (-z1, INF), (-z1, z2) if z1 != -INF else (-INF, -z2)]:
        tryp(a, b)
    for z in (z1, z2):
        if z not in (INF, -INF, 0):
            out += [abs(g(z)), 5000 - abs(g(z))]
    out += [t1 + t2, abs(t1 - t2), 10000 - ans]
    nb = sorted(TB)
    for z in (z1, z2):
        if z not in (INF, -INF, 0):
            i = nb.index(abs(z))
            for j in (i - 1, i + 1):
                if 0 <= j < len(nb):
                    zz = nb[j] if z > 0 else -nb[j]
                    tryp(*((zz, z2) if z is z1 else (z1, zz)))
    seen, res = {ans}, []
    for w in out:
        if 0 < w < 10000 and w not in seen:
            seen.add(w); res.append(w)
    return res


def jo(w, a, b):
    """받침 있으면 a, 없으면 b (을/를, 이/가, 은/는, 과/와)"""
    c = w.strip()[-1]
    if "가" <= c <= "힣":
        return w + (a if (ord(c) - 0xAC00) % 28 else b)
    return w + a


def dist_stats(xs, ps):
    assert sum(ps) == 1 and all(p > 0 for p in ps)
    e = sum(x * p for x, p in zip(xs, ps))
    e2 = sum(x * x * p for x, p in zip(xs, ps))
    return e, e2, e2 - e * e


def xbar_brute(xs, ps, n):
    """크기 n 복원추출 표본평균의 분포를 전수 조사"""
    dist = {}
    for t in itertools.product(range(len(xs)), repeat=n):
        w = F(1)
        for i in t:
            w *= ps[i]
        m = F(sum(xs[i] for i in t), n)
        dist[m] = dist.get(m, 0) + w
    return dist


def pop_cards(r, k=3):
    while True:
        vals = sorted(r.sample(range(0, 9), k))
        cnt = [r.randint(1, 4) for _ in range(k)]
        if len(set(cnt)) > 1:
            return vals, cnt


def josa(v):
    # 숫자 끝소리에 맞는 '이/가' (0 영, 1 일, 3 삼, 6 육, 7 칠, 8 팔 → 이 / 2 이, 4 사, 5 오, 9 구 → 가)
    return "이" if v % 10 in (0, 1, 3, 6, 7, 8) else "가"


def cards_desc(vals, cnt):
    return ", ".join("%d%s 적힌 카드 %d장" % (v, josa(v), c) for v, c in zip(vals, cnt))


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
    _CNT[t] += 1
    return {"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], s) for i, (s, _) in enumerate(cands)]}, opts, str(opts.index(key) + 1)


# ------------------------------------------------------------------ 선택형
def q1(r):
    vals, cnt = pop_cards(r)
    T = sum(cnt)
    ps = [F(c, T) for c in cnt]
    n = r.randint(2, 10)
    m, e2, v = dist_stats(vals, ps)
    ans = m
    wrong = [m * n, m / n, F(sum(vals), 3), v, v / n, e2]
    ch, an = mc(r, ans, wrong)
    prompt = ("주머니에 %s이 들어 있다. 이 주머니에서 임의로 한 장의 카드를 꺼내어 수를 확인하고 다시 넣는 시행을 %d번 반복할 때, 꺼낸 카드에 적힌 수의 평균을 %s라 하자. "
              "E(%s)의 값은?") % (cards_desc(vals, cnt), n, XB, XB)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why="모평균 m = %s이고 E(%s) = m = %s." % (plain(m), XB, plain(ans)),
                topic="표본평균의 평균", level="하")


def q2(r):
    m = r.choice([20, 30, 50, 60, 100])
    k = r.randint(2, 6)
    n = k * k
    s = k * r.randint(1, 5)
    if r.random() < .5:
        q, ans = "σ(%s)" % XB, F(s, k)
        wrong = [F(s, n), F(s * s, n), F(s), F(s * s, k), F(s, 2 * k)]
    else:
        q, ans = "V(%s)" % XB, F(s * s, n)
        wrong = [F(s, k), F(s * s, k), F(s * s), F(s, n), F(s * s, n * n)]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="정규분포 N(%d, %d^2)을 따르는 모집단에서 크기가 %d인 표본을 임의추출할 때, 표본평균 %s에 대하여 %s의 값은?" % (m, s, n, XB, q),
                choices=ch, answer=an, why="V(%s) = σ^2/n = %d/%d, σ(%s) = σ/√{n} = %d/%d." % (XB, s * s, n, XB, s, k), topic="표본평균의 분산·표준편차", level="하")


def q3(r):
    while True:
        xs = sorted(r.sample(range(0, 9), 3))
        d = r.choice([4, 5, 6, 8, 10])
        a = r.randint(1, d - 2); b = r.randint(1, d - a - 1); c = d - a - b
        ps = [F(a, d), F(b, d), F(c, d)]
        n = r.randint(2, 8)
        m, e2, v = dist_stats(xs, ps)
        if v.denominator <= 400:
            break
    ans = v / n
    if n <= 4:
        dist = xbar_brute(xs, ps, n)
        em = sum(k * w for k, w in dist.items())
        assert em == m and sum(k * k * w for k, w in dist.items()) - em * em == ans
    wrong = [v, v / (n * n), e2 / n, v * n, m / n]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="모집단의 확률분포를 표로 나타내면 다음과 같다. 이 모집단에서 크기가 %d인 표본을 임의추출할 때, 표본평균 %s에 대하여 V(%s)의 값은?" % (n, XB, XB),
                table={"head": ["X"] + [str(x) for x in xs] + ["합계"], "rows": [["P(X = x)"] + [fs(p) for p in ps] + ["1"]]},
                choices=ch, answer=an, why="모평균 %s, 모분산 %s이므로 V(%s) = %s ÷ %d = %s." % (plain(m), plain(v), XB, plain(v), n, plain(ans)),
                topic="표본평균의 분산", level="하")


PH = "p̂"   # 표본비율 (사이트 퀴즈와 같은 표기: p + 결합 기호)
# √(pq)가 유한소수가 되는 모비율(표본비율): pq = 0.09, 0.16, 0.25, 0.2304
PNICE = [F(1, 10), F(9, 10), F(1, 5), F(4, 5), F(1, 2), F(9, 25), F(16, 25)]
CTX_P = [("어느 지역 고등학생", "안경을 쓴 학생", "명"), ("어느 도시 유권자", "정책 A에 찬성하는 사람", "명"),
         ("어느 공장에서 생산한 제품", "불량품", "개"), ("어느 회사 직원", "대중교통으로 출근하는 직원", "명"),
         ("어느 지역 가구", "반려동물을 키우는 가구", "가구"), ("어느 학교 학생", "아침 식사를 거르는 학생", "명")]
OK6 = lambda x: (F(x) * 10 ** 6).denominator == 1


def sqrt_f(x):
    """유리수의 제곱근이 유리수일 때만"""
    x = F(x)
    a, b = isqrt(x.numerator), isqrt(x.denominator)
    assert a * a == x.numerator and b * b == x.denominator, x
    return F(a, b)


def q4(r):
    """(12/20 현행) 2022 개정에서 다시 들어온 표본비율 — 표본비율의 평균·분산·표준편차"""
    c0 = r.choice(CTX_P)
    ctx = "%s 중에서 %s" % c0[:2]
    kind = r.choice(["V", "sd", "E2", "n"])
    while True:
        p = r.choice(PNICE)
        q = 1 - p
        nn = r.choice([50, 100, 200, 250, 400, 500])
        if OK6(p * q / nn) and OK6(p * q / nn + p * p):
            break
    if kind == "V":
        ans = p * q / nn
        wrong = [p * q, p / nn, sqrt_f(p * q) / nn, p * q / (nn * nn), p * q * nn]
        ask = "V(%s)" % PH
        why = "V(%s) = [[pq/n]] = %s × %s ÷ %d = %s." % (PH, dec(p), dec(q), nn, dec(ans))
    elif kind == "sd":
        while True:
            k = r.choice([4, 5, 8, 10, 20, 25])
            if OK6(sqrt_f(p * q) / k):
                break
        nn = k * k
        ans = sqrt_f(p * q) / k
        wrong = [p * q / k, p * q / nn, sqrt_f(p * q) / nn, sqrt_f(p * q), p / k]
        ask = "σ(%s)" % PH
        why = "σ(%s) = √{[[pq/n]]} = √{%s × %s} ÷ √{%d} = %s ÷ %d = %s." % (PH, dec(p), dec(q), nn, dec(sqrt_f(p * q)), k, dec(ans))
    elif kind == "E2":
        ans = p * q / nn + p * p
        wrong = [p * p, p * q / nn, p * q / nn + p, p * q + p * p, p * p - p * q / nn]
        ask = "E(%s^2)" % PH
        why = "E(%s) = %s, V(%s) = %s이므로 E(%s^2) = V(%s) + {E(%s)}^2 = %s + %s = %s." % (PH, dec(p), PH, dec(p * q / nn), PH, PH, PH, dec(p * q / nn), dec(p * p), dec(ans))
    else:
        while True:
            k = r.choice([4, 5, 8, 10, 20, 25])
            if OK6((sqrt_f(p * q) / k) ** 2):
                break
        nn = k * k
        sd = sqrt_f(p * q) / k
        assert [m for m in range(1, 5000) if p * q / m == sd * sd] == [nn]
        ans = nn
        wrong = [k, nn * 2, F(nn, 2), int(p * q / sd) if (p * q / sd).denominator == 1 else nn + k, (k + 1) ** 2, (k - 1) ** 2]
        wrong = [int(w) for w in wrong if F(w).denominator == 1]
        ch, an = mc(r, ans, wrong, lo=0)
        prompt = "%s의 비율이 %s인 모집단에서 크기가 n인 표본을 임의추출할 때, 표본비율 %s의 표준편차가 %s이다. n의 값은?" % (ctx, dec(p), PH, dec(sd))
        return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                    why="σ(%s) = √{[[pq/n]]} = √{%s/n} = %s에서 %s/n = %s, n = %d." % (PH, dec(p * q), dec(sd), dec(p * q), dec(sd * sd), nn),
                    topic="표본비율의 표준편차", level="중")
    wrong = list(dict.fromkeys(w for w in wrong if w > 0 and w != ans and term(w)))
    ch, an = mc(r, ans, wrong, fmt=dec, lo=0)
    prompt = "%s의 비율이 %s인 모집단에서 크기가 %d인 표본을 임의추출할 때, 표본비율 %s에 대하여 %s의 값은?" % (ctx, dec(p), nn, PH, ask)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="표본비율의 평균과 분산", level="중")


def q5(r):
    while True:
        m = r.choice([50, 60, 80, 100, 120, 200])
        k = r.choice([2, 3, 4, 5])
        n = k * k
        s = k * r.choice([1, 2, 3, 4])
        s0 = F(s, k)
        kind = r.randrange(3)
        zz = [F(x, 2) for x in (-5, -4, -3, -2, 2, 3, 4, 5)]
        if kind == 0:
            z1, z2 = sorted(r.sample(zz, 2))
            txt = "P(%s ≤ %s ≤ %s)" % (dec(m + z1 * s0), XB, dec(m + z2 * s0))
            vals = [m + z1 * s0, m + z2 * s0]
        elif kind == 1:
            z1, z2 = r.choice(zz), INF
            txt = "P(%s ≥ %s)" % (XB, dec(m + z1 * s0)); vals = [m + z1 * s0]
        else:
            z1, z2 = -INF, r.choice(zz)
            txt = "P(%s ≤ %s)" % (XB, dec(m + z2 * s0)); vals = [m + z2 * s0]
        if all(v.denominator == 1 for v in vals):
            break
    ans = pz(z1, z2)
    wrong = zwrong(z1, z2, ans)
    ch, an = mc(r, ans, wrong, fmt=d4, lo=0, hi=9999)
    return dict(type="mc", prompt="정규분포 N(%d, %d^2)을 따르는 모집단에서 크기가 %d인 표본을 임의추출하여 구한 표본평균을 %s라 할 때, 아래 표준정규분포표를 이용하여 구한 %s의 값은?" % (m, s, n, XB, txt),
                table=ztable([z1, z2]), choices=ch, answer=an,
                why="%s ~ N(%d, %s^2)이므로 Z = (%s − %d) ÷ %s 표준화: %s." % (XB, m, plain(s0), XB, m, ro(plain(s0)), d4(ans)), topic="표본평균의 분포", level="중")


def nice_s0(r):
    """σ/√n 이 깔끔한 (σ, k) — n = k^2"""
    while True:
        k = r.choice([4, 5, 6, 8, 10])
        s = r.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20])
        s0 = F(s, k)
        if (s0 * 100).denominator == 1:
            return s, k, s0


def q6(r):
    s, k, s0 = nice_s0(r)
    n = k * k
    xb = r.choice([50, 60, 72, 80, 100, 150, 200, 250, 300]) + r.choice([F(0), F(1, 2), F(2, 10)])
    conf = r.choice([95, 99])
    z = Z95 if conf == 95 else Z99
    a, b = xb - z * s0, xb + z * s0
    ask = r.choice(["b", "a", "b − a"])
    ans = {"b": b, "a": a, "b − a": b - a}[ask]
    zw = Z99 if conf == 95 else Z95
    if ask == "b":
        # 학생 실수: 아래 끝을 답함, 신뢰도 상수 혼동(1.96↔2.58), σ/√n 대신 σ, σ/n, 길이 전체를 더함, 둘을 섞음
        wrong = [a, xb + zw * s0, xb + z * s, xb + z * F(s, n), xb + 2 * z * s0, xb - zw * s0, xb + zw * s, xb + 2 * zw * s0]
    elif ask == "a":
        wrong = [b, xb - zw * s0, xb - z * s, xb - z * F(s, n), xb - 2 * z * s0, xb + zw * s0, xb - zw * s, xb - 2 * zw * s0]
    else:
        # 학생 실수: 반만 구함, 신뢰도 상수 혼동, σ/√n 대신 σ·σ/n, 두 배를 또 함
        wrong = [z * s0, 2 * zw * s0, 2 * z * s, 2 * z * F(s, n), 4 * z * s0, zw * s0, 2 * z * F(s * s, n)]
    wrong = list(dict.fromkeys(w for w in wrong if w > 0 and w != ans and term(w)))
    assert len(wrong) >= 4, ("q6 오답 부족", wrong)
    ch, an = _mc(r, ans, wrong, fmt=dec, fill=False)   # 보조(±0.01 따위) 오답 없이 실수 값만
    prompt = ("어느 모집단의 확률변수 X는 표준편차가 %d인 정규분포를 따른다. 이 모집단에서 크기가 %d인 표본을 임의추출하여 구한 표본평균이 %s일 때, "
              "모평균 m에 대한 신뢰도 %d %%의 신뢰구간이 a ≤ m ≤ b이다. %s의 값은? %s") % (s, n, dec(xb), conf, ask, NOTE95 if conf == 95 else NOTE99)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%s − %s × %d/√{%d} ≤ m ≤ %s + %s × %d/√{%d}, 즉 %s ≤ m ≤ %s." % (dec(xb), dec(z), s, n, dec(xb), dec(z), s, n, dec(a), dec(b)),
                topic="모평균의 신뢰구간", level="중")


def q7(r):
    for _ in range(300):
        s, k, s0 = nice_s0(r)
        n = k * k
        def tA():
            kk = r.choice([4, 9, 16, 2])
            claim = r.choice([F(1, 2), F(1, 3), F(1, 4)])
            truth = F(1) / claim == {4: 2, 9: 3, 16: 4, 2: None}[kk] if kk != 2 else False
            return "표본의 크기를 %d배로 하면 같은 신뢰도의 신뢰구간의 길이는 %s배가 된다." % (kk, fs(claim)), truth
        def tB():
            w = r.choice(["길다", "짧다"])
            return "같은 표본에서 신뢰도 99 %%의 신뢰구간의 길이는 신뢰도 95 %%의 신뢰구간의 길이보다 %s." % w, w == "길다"
        def tC():
            ok = r.random() < .5
            L = 2 * Z95 * s0 if ok else r.choice([Z95 * s0, 2 * Z95 * s0 * 2, 2 * Z99 * s0])
            return "신뢰도 95 %%의 신뢰구간의 길이는 %s이다." % dec(L), L == 2 * Z95 * s0
        def tD():
            ok = r.random() < .5
            v = F(s * s, n) if ok else r.choice([F(s, n), F(s * s, k), F(s, k) if F(s, k) != F(s * s, n) else F(s * s, k)])
            return "V(%s) = %s이다." % (XB, fs(v)), v == F(s * s, n)
        cands = [f() for f in r.sample([tA, tB, tC, tD], 3)]
        if any(t for _, t in cands):
            break
    box, opts, an = bogi_pick(r, cands)
    prompt = ("정규분포 N(m, %d^2)을 따르는 모집단에서 크기가 %d인 표본을 임의추출하여 구한 표본평균을 %s라 할 때, 이를 이용하여 모평균 m을 추정하려고 한다. "
              "옳은 것만을 <보기>에서 있는 대로 고른 것은? %s") % (s, n, XB, NOTEB)
    return dict(type="mc", prompt=prompt, box=box, choices=opts, answer=an,
                why="신뢰구간의 길이 = 2 × k × σ/√{n} (95 %: k = 1.96, 99 %: k = 2.58). 길이는 1/√{n}에 비례한다.", topic="신뢰구간의 성질", level="중")


def q8(r):
    while True:
        conf = r.choice([95, 99])
        z = Z95 if conf == 95 else Z99
        s = r.choice([2, 4, 5, 6, 8, 10, 12, 20])
        k = r.choice([4, 5, 6, 7, 8, 10, 12, 14, 16, 20])
        L = 2 * z * F(s, k)
        if (L * 1000).denominator == 1:
            break
    n = k * k
    sols = [nn for nn in range(1, 2000) if 2 * z * s / F(isqrt(nn)) == L and isqrt(nn) ** 2 == nn]
    assert sols == [n]
    zw = Z99 if conf == 95 else Z95
    # 학생 실수: √n 을 답함, 2를 빠뜨림(n/4), 2를 두 번(4n), √n 을 n/2 로 착각(2√n), 제곱 대신 2배(n/2, 2n), σ 대신 σ^2(nσ^2), 다른 신뢰도 상수
    wrong = [k, F(n, 4), 4 * n, 2 * k, 2 * n, F(n, 2), n * s * s, (2 * zw * s / L) ** 2]
    wrong = list(dict.fromkeys(int(w) for w in wrong if F(w).denominator == 1 and w > 0 and w != n))
    assert len(wrong) >= 4, ("q8 오답 부족", wrong)
    ch, an = _mc(r, n, wrong, lo=0, fill=False)
    prompt = ("표준편차가 %d인 정규분포를 따르는 모집단에서 크기가 n인 표본을 임의추출하여 모평균을 추정하려고 한다. 신뢰도 %d %%로 추정한 모평균의 신뢰구간의 길이가 %s일 때, "
              "n의 값은? %s") % (s, conf, dec(L), NOTE95 if conf == 95 else NOTE99)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why="2 × %s × %d/√{n} = %s에서 √{n} = %d, n = %d." % (dec(z), s, dec(L), k, n),
                topic="신뢰구간의 길이와 표본의 크기", level="중상")


def q9(r):
    """(12/20 현행) 모비율의 신뢰구간 — p̂ − z√(p̂q̂/n) ≤ p ≤ p̂ + z√(p̂q̂/n)"""
    for _ in range(500):
        pre, who, unit = r.choice(CTX_P)
        ph = r.choice(PNICE)
        k = r.choice([10, 20, 25, 40, 50])
        nn = k * k
        x = ph * nn
        conf = r.choice([95, 99])
        z = Z95 if conf == 95 else Z99
        zw = Z99 if conf == 95 else Z95
        sdv = sqrt_f(ph * (1 - ph)) / k
        half = z * sdv
        a, b = ph - half, ph + half
        if x.denominator == 1 and a > 0 and b < 1 and term(half):
            break
    x = int(x)
    ask = r.choice(["b", "a", "b − a"])
    ans = {"b": b, "a": a, "b − a": b - a}[ask]
    pq = ph * (1 - ph)
    if ask == "b":
        # 학생 실수: 아래 끝, 신뢰도 상수 혼동, √ 빠뜨림(pq/n), √n 대신 n, 길이 전체를 더함
        wrong = [a, ph + zw * sdv, ph + z * pq / k, ph + z * sqrt_f(pq) / nn, ph + 2 * half, ph + z * pq, ph - zw * sdv, (1 - ph) + half, ph + half / 2]
    elif ask == "a":
        wrong = [b, ph - zw * sdv, ph - z * pq / k, ph - z * sqrt_f(pq) / nn, ph - 2 * half, ph + zw * sdv, (1 - ph) - half, ph - half / 2]
    else:
        wrong = [half, 2 * zw * sdv, 2 * z * pq / k, 2 * z * sqrt_f(pq) / nn, 4 * half, zw * sdv, 2 * z * pq]
    wrong = list(dict.fromkeys(w for w in wrong if 0 < w < 1 and w != ans and OK6(w)))
    assert len(wrong) >= 4, ("q9 오답 부족", wrong)
    ch, an = _mc(r, ans, wrong, fmt=dec, fill=False)
    obj = {"명": "명을", "개": "개를", "가구": "가구를"}[unit]
    sbj = {"명": "명이", "개": "개가", "가구": "가구가"}[unit]
    cop = "이었다" if (ord(who[-1]) - 0xAC00) % 28 else "였다"
    prompt = ("%s 중에서 %d%s 임의추출하여 조사하였더니 %d%s %s%s. 이 결과를 이용하여 %s 전체에서 %s의 비율 p를 신뢰도 %d %%로 추정한 신뢰구간이 a ≤ p ≤ b일 때, %s의 값은? %s"
              % (pre, nn, obj, x, sbj, who, cop, pre.replace("어느 ", "이 ", 1), who, conf, ask, NOTE95 if conf == 95 else NOTE99))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="%s = %d/%d = %s, √{[[%sq̂/n]]} = √{%s × %s ÷ %d} = %s. %s − %s × %s ≤ p ≤ %s + %s × %s, 즉 %s ≤ p ≤ %s."
                    % (PH, x, nn, dec(ph), PH, dec(ph), dec(1 - ph), nn, dec(sdv), dec(ph), dec(z), dec(sdv), dec(ph), dec(z), dec(sdv), dec(a), dec(b)),
                topic="모비율의 신뢰구간", level="중상")


def q10(r):
    while True:
        m = r.choice([20, 30, 40, 50, 60, 80, 100])
        k = r.choice([2, 3, 4, 5])
        s = r.choice([4, 5, 6, 8, 10, 12])
        dlt = k * r.randint(1, 4)
        e = m - dlt if r.random() < .5 else m + dlt
        c = m + F(m - e, k)
        if c.denominator == 1 and e > 0:
            break
    n = k * k
    # 표준화 확인: P(X ≤ e) = P(Z ≤ (e−m)/σ),  P(Xbar ≥ c) = P(Z ≥ (c−m)/(σ/k))
    assert F(e - m, s) == -F(c - m, 1) / F(s, k)
    c = int(c)
    wrong = [m + (m - e) * k, m - (m - e) // k, 2 * m - e, m + (m - e) // n if (m - e) % n == 0 else m + (m - e) * n, e]
    ch, an = mc(r, c, wrong, lo=0)       # 음수 보기가 나오지 않게
    prompt = ("정규분포 N(%d, %d^2)을 따르는 모집단에서 크기가 %d인 표본을 임의추출하여 구한 표본평균을 %s라 하자. 이 모집단의 확률변수 X에 대하여 "
              "P(X ≤ %d) = P(%s ≥ c)일 때, 상수 c의 값은?") % (m, s, n, XB, e, XB)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="P(Z ≤ (%d − %d)/%d) = P(Z ≥ (c − %d)/%s)에서 (c − %d)/%s = (%d − %d)/%d, c = %d." % (e, m, s, m, plain(F(s, k)), m, plain(F(s, k)), m, e, s, c),
                topic="모집단과 표본평균의 분포 비교(수능형)", level="상")


def q11(r):
    while True:
        m = r.choice([50, 60, 100, 120, 200])
        s = r.choice([2, 4, 5, 6, 8, 10, 12])
        z = r.choice(ZS)
        k = r.choice([3, 4, 5, 6, 8, 10])
        a = m + z * F(s, k)
        if a.denominator == 1 or (a * 10).denominator == 1:
            break
    tail = 5000 - TB[z]
    n = k * k
    sols = [kk * kk for kk in range(1, 60) if m + z * F(s, kk) == a]
    assert sols == [n]
    nb = sorted(TB)
    wrong = [k, 2 * n, (k + 1) ** 2, (k - 1) ** 2, (2 * k) ** 2]
    for zz in nb:
        if zz != z:
            kk = zz * s / (a - m)
            if kk.denominator == 1:
                wrong.insert(0, int(kk * kk))
    ch, an = mc(r, n, wrong, lo=0)
    prompt = ("정규분포 N(%d, %d^2)을 따르는 모집단에서 크기가 n인 표본을 임의추출하여 구한 표본평균을 %s라 하자. P(%s ≥ %s) = %s일 때, 아래 표준정규분포표를 이용하여 구한 n의 값은?"
              % (m, s, XB, XB, dec(a), d4(tail)))
    return dict(type="mc", prompt=prompt, table=ztable([z]), choices=ch, answer=an,
                why="P(Z ≥ (%s − %d)√{n}/%d) = %s = 0.5 − %s이므로 (%s − %d)√{n}/%d = %s, √{n} = %d, n = %d." % (dec(a), m, s, d4(tail), d4(TB[z]), dec(a), m, s, zs(z), k, n),
                topic="표본평균의 분포(수능형)", level="상")


def q12(r):
    while True:
        xs = sorted(r.sample(range(0, 7), 3))
        d = r.choice([4, 6, 8, 10])
        cs = [r.randint(1, d - 2)]
        cs.append(r.randint(1, d - cs[0] - 1)); cs.append(d - sum(cs))
        ps = [F(c, d) for c in cs]
        ia, ib = 0, 1 if r.random() < .5 else 2
        if cs[ia] == cs[ib]:
            continue
        m, e2, v = dist_stats(xs, ps)
        dist = xbar_brute(xs, ps, 2)
        cand = [t for t in dist if sum(1 for i in range(3) for j in range(3) if F(xs[i] + xs[j], 2) == t) >= 2]
        if cand:
            t = r.choice(cand)
            break
    rest = [i for i in range(3) if i not in (ia, ib)][0]
    S = 1 - ps[rest]; Tm = m - xs[rest] * ps[rest]
    bb = (Tm - xs[ia] * S) / (xs[ib] - xs[ia]); aa = S - bb
    assert (aa, bb) == (ps[ia], ps[ib])
    ans = dist[t]
    pairs = [(i, j) for i in range(3) for j in range(3) if F(xs[i] + xs[j], 2) == t]
    one = sum(ps[i] * ps[j] for i, j in pairs if i <= j)
    wrong = [one, ans / 2, F(len(pairs), 9), ans + F(1, d * d), ans - F(1, d * d), 1 - ans]
    ch, an = mc(r, ans, wrong, lo=0, hi=1)
    row = ["P(X = x)"] + [("a" if i == ia else "b" if i == ib else fs(ps[i])) for i in range(3)] + ["1"]
    prompt = ("모집단의 확률분포를 표로 나타내면 다음과 같다. 이 모집단에서 크기가 2인 표본을 임의추출하여 구한 표본평균을 %s라 하자. E(%s) = %s일 때, "
              "P(%s = %s)의 값은? (단, a, b는 상수이다.)") % (XB, XB, fs(m), XB, fs(t))
    return dict(type="mc", prompt=prompt, table={"head": ["X"] + [str(x) for x in xs] + ["합계"], "rows": [row]}, choices=ch, answer=an,
                why="E(X) = E(%s) = %s, 확률의 합 = 1에서 a = %s, b = %s. %s = %s인 순서쌍 %s → %s." % (XB, plain(m), plain(aa), plain(bb), XB, plain(t),
                                                                                       ", ".join("(%d, %d)" % (xs[i], xs[j]) for i, j in pairs), plain(ans)),
                topic="표본평균의 확률분포(수능형)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        s = r.choice([3, 4, 5, 6, 7, 8, 10, 12, 15])
        kind = r.choice(["len", "dev"])
        if kind == "len":
            conf = r.choice([95, 99]); z = Z95 if conf == 95 else Z99
            L = r.choice([1, 2, 3, 4, F(1, 2), F(5, 2), F(3, 2)])
            bound = (2 * z * s / L) ** 2
        else:
            c = r.choice([1, 2, 3, F(1, 2), F(3, 2)])
            bound = (2 * F(s) / c) ** 2
        nmin = -(-bound.numerator // bound.denominator)   # 올림
        if 10 <= nmin <= 3000 and bound.denominator != 1:
            break
    # 전수 확인: n−1 은 안 되고 n 은 된다
    if kind == "len":
        ok = lambda nn: (2 * z * s) ** 2 <= L * L * nn          # 2z·σ/√n ≤ L
        prompt = ("표준편차가 %d인 정규분포를 따르는 모집단에서 크기가 n인 표본을 임의추출하여 신뢰도 %d %%로 모평균을 추정할 때, 신뢰구간의 길이가 %s 이하가 되도록 하는 "
                  "자연수 n의 최솟값을 구하시오. %s") % (s, conf, dec(L), NOTE95 if conf == 95 else NOTE99)
        why = "2 × %s × %d/√{n} ≤ %s에서 n ≥ %s이므로 최솟값 %d." % (dec(z), s, dec(L), dec(bound) if (bound * 10 ** 6).denominator == 1 else plain(bound), nmin)
    else:
        ok = lambda nn: (2 * s) ** 2 <= c * c * nn                # c√n/σ ≥ 2
        prompt = ("정규분포 N(m, %d^2)을 따르는 모집단에서 크기가 n인 표본을 임의추출하여 구한 표본평균을 %s라 할 때, P(|%s − m| ≤ %s) ≥ 0.9544가 되도록 하는 "
                  "자연수 n의 최솟값을 구하시오. (단, Z가 표준정규분포를 따르는 확률변수일 때, P(|Z| ≤ 2) = 0.9544로 계산한다.)") % (s, XB, XB, dec(c))
        why = "P(|Z| ≤ %s√{n}/%d) ≥ 0.9544에서 %s√{n}/%d ≥ 2, n ≥ %s이므로 최솟값 %d." % (dec(c), s, dec(c), s, plain(bound), nmin)
    assert ok(nmin) and not ok(nmin - 1)
    return dict(type="short", prompt=prompt, answer=str(nmin), accept=[], why=why, topic="표본의 크기 정하기", level="중")


def s14(r):
    while True:
        vals, cnt = pop_cards(r)
        T = sum(cnt)
        ps = [F(c, T) for c in cnt]
        n = r.randint(2, 6)
        m, e2, v = dist_stats(vals, ps)
        if v.denominator <= 64:
            break
    vx = v / n
    if n <= 4:
        dist = xbar_brute(vals, ps, n)
        em = sum(k * w for k, w in dist.items())
        assert em == m and sum(k * k * w for k, w in dist.items()) - em * em == vx
    prompt = ("주머니에 %s이 들어 있다. 이 주머니에서 임의로 한 장의 카드를 꺼내어 수를 확인하고 다시 넣는 시행을 %d번 반복할 때, 꺼낸 카드에 적힌 수의 평균을 %s라 하자. "
              "E(%s)와 V(%s)를 각각 구하시오. (풀이 과정을 쓰시오.)") % (cards_desc(vals, cnt), n, XB, XB, XB)
    dist_s = ", ".join("P(X=%d)=%s" % (x, plain(p)) for x, p in zip(vals, ps))
    return dict(type="essay", prompt=prompt, h=48, answer="E(%s) = %s, V(%s) = %s" % (XB, plain(m), XB, plain(vx)),
                model="카드에 적힌 수를 X라 하면 %s. 모평균 E(X) = %s, E(X^2) = %s, 모분산 V(X) = %s − (%s)^2 = %s. E(%s) = %s, V(%s) = %s ÷ %d = %s."
                      % (dist_s, plain(m), plain(e2), plain(e2), plain(m), plain(v), XB, plain(m), XB, plain(v), n, plain(vx)),
                keyPoints=["모집단의 확률분포", "모평균 %s" % plain(m), "모분산 %s" % plain(v), "E(%s) = %s, V(%s) = %s" % (XB, plain(m), XB, plain(vx))],
                rubric=[{"text": "모집단의 확률분포를 구함: %s" % dist_s, "points": 2}, {"text": "모평균 %s" % plain(m), "points": 2},
                        {"text": "모분산 %s" % plain(v), "points": 2}, {"text": "E(%s) = %s, V(%s) = %s" % (XB, plain(m), XB, plain(vx)), "points": 2}],
                topic="표본평균의 평균과 분산", level="중상")


def s15(r):
    ctx = r.choice([("어느 공장에서 생산하는 과자 한 봉지의 무게", "g", [100, 150, 200, 250]), ("어느 지역 고등학생의 하루 수면 시간", "분", [400, 420, 450, 480]),
                    ("어느 회사 직원의 출근 시간", "분", [40, 45, 50, 60]), ("어느 농장에서 수확한 귤 한 개의 무게", "g", [80, 90, 100, 120])])
    while True:
        m = r.choice(ctx[2])
        k = r.choice([4, 5, 6, 8, 10])
        s = k * r.choice([1, 2, 3])
        n = k * k
        s0 = F(s, k)
        z = r.choice([F(1), F(3, 2), F(2), F(-1), F(-2), F(1, 2)])
        a = m + z * s0
        xb = m + r.choice([-3, -2, -1, 1, 2, 3]) + r.choice([F(0), F(1, 2)])
        if a.denominator == 1:
            break
    ans1 = pz(z, INF)
    lo_, hi_ = xb - Z95 * s0, xb + Z95 * s0
    u = ctx[1]
    prompt = ("%s 표준편차가 %d %s인 정규분포를 따른다고 한다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 모평균이 %d %s일 때, 크기가 %d인 표본을 임의추출하여 구한 표본평균 %s가 %d %s 이상일 확률을 아래 표준정규분포표를 이용하여 구하시오.\n"
              "(2) 크기가 %d인 표본을 임의추출하여 구한 표본평균이 %s %s일 때, 모평균 m에 대한 신뢰도 95 %%의 신뢰구간을 구하시오. (단, P(|Z| ≤ 1.96) = 0.95로 계산한다.)") % (
        jo(ctx[0], "은", "는"), s, u, m, u, n, XB, a, u, n, dec(xb), u)
    return dict(type="essay", prompt=prompt, h=60, table=ztable([z]),
                answer="(1) %s (2) %s ≤ m ≤ %s" % (d4(ans1), dec(lo_), dec(hi_)),
                model="(1) %s ~ N(%d, %s^2)이므로 P(%s ≥ %d) = P(Z ≥ (%d − %d)/%s) = P(Z ≥ %s) = %s. (2) %s − 1.96 × %d/√{%d} ≤ m ≤ %s + 1.96 × %d/√{%d}, 즉 %s ≤ m ≤ %s."
                      % (XB, m, plain(s0), XB, a, a, m, plain(s0), zs(z), d4(ans1), dec(xb), s, n, dec(xb), s, n, dec(lo_), dec(hi_)),
                keyPoints=["%s ~ N(%d, %s^2)" % (XB, m, plain(s0)), "(1) %s" % d4(ans1), "1.96 × %d/%d = %s" % (s, k, dec(Z95 * s0)), "(2) %s ≤ m ≤ %s" % (dec(lo_), dec(hi_))],
                rubric=[{"text": "(1) %s가 정규분포 N(%d, %s^2)을 따름" % (XB, m, plain(s0)), "points": 2},
                        {"text": "(1) P(Z ≥ %s)로 표준화하고 %s" % (zs(z), d4(ans1)), "points": 3},
                        {"text": "(2) 신뢰구간 식 %s ± 1.96 × σ/√{n}을 세움" % XL, "points": 2},
                        {"text": "(2) %s ≤ m ≤ %s" % (dec(lo_), dec(hi_)), "points": 3}],
                topic="표본평균의 분포와 모평균의 추정", level="상")


def s16(r):
    while True:
        s = r.choice([4, 5, 6, 8, 10, 12, 15, 20])
        k = r.choice([4, 5, 6, 8, 10, 12, 16, 20])
        s0 = F(s, k)
        xb = r.choice([30, 45, 60, 75, 120, 150, 200]) + r.choice([F(0), F(1, 2), F(3, 10)])
        a, b = xb - Z95 * s0, xb + Z95 * s0
        c, d = xb - Z99 * s0, xb + Z99 * s0
        if all((t * 10000).denominator == 1 for t in (a, b, c, d)) and s0.denominator <= 10:
            break
    n = k * k
    # 거꾸로: xbar = (a+b)/2, √n = 2·1.96σ/(b−a)
    assert (a + b) / 2 == xb and 2 * Z95 * s / (b - a) == k
    prompt = ("어느 모집단의 확률변수는 표준편차가 %d인 정규분포를 따른다. 이 모집단에서 크기가 n인 표본을 임의추출하여 구한 표본평균을 이용하여 모평균 m을 신뢰도 95 %%로 추정한 "
              "신뢰구간이 %s ≤ m ≤ %s이었다. 다음 물음에 답하시오. %s (풀이 과정을 쓰시오.)\n(1) 표본평균의 값과 n의 값을 각각 구하시오.\n"
              "(2) 같은 표본을 이용하여 모평균 m을 신뢰도 99 %%로 추정한 신뢰구간을 구하시오.") % (s, dec(a), dec(b), NOTEB)
    return dict(type="essay", prompt=prompt, h=72, answer="(1) 표본평균 %s, n = %d (2) %s ≤ m ≤ %s" % (dec(xb), n, dec(c), dec(d)),
                model=("표본평균을 XL라 하면 신뢰구간은 XL − 1.96 × %d/√{n} ≤ m ≤ XL + 1.96 × %d/√{n}. (1) XL = (%s + %s) ÷ 2 = %s. 길이 2 × 1.96 × %d/√{n} = %s에서 √{n} = %d, n = %d. "
                      "(2) %s ± 2.58 × %d/%d = %s ± %s이므로 %s ≤ m ≤ %s."
                      % (s, s, dec(a), dec(b), dec(xb), s, dec(b - a), k, n, dec(xb), s, k, dec(xb), dec(Z99 * s0), dec(c), dec(d))).replace("XL", XL),
                keyPoints=["%s = %s" % (XL, dec(xb)), "2 × 1.96 × %d/√{n} = %s" % (s, dec(b - a)), "n = %d" % n, "(2) %s ≤ m ≤ %s" % (dec(c), dec(d))],
                rubric=[{"text": "(1) 표본평균 = 신뢰구간 양 끝의 평균 = %s" % dec(xb), "points": 3},
                        {"text": "(1) 신뢰구간의 길이로 식을 세움: 2 × 1.96 × %d/√{n} = %s" % (s, dec(b - a)), "points": 3},
                        {"text": "(1) n = %d" % n, "points": 3},
                        {"text": "(2) %s ≤ m ≤ %s" % (dec(c), dec(d)), "points": 5}],
                topic="모평균의 추정(신뢰도 비교)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
