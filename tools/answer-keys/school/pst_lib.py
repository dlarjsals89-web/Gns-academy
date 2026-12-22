"""확통 소단원(p-perm · p-comb · p-binom · p-indep · p-normal) 생성기 공용 도구 (2층 확통팀, 2026-12-22).
· mcq(): 정답 번호가 ①~⑤에 고르게 놓이는 선택형 보기 (한 회차 12문항에 자리 0~4를 나눠 준다)
· bogi(): <보기> ㄱㄴㄷ 문항
· jo(): 한글·숫자 뒤 조사
· 표준정규분포표(TB) 도구: pz, ztable, d4, zs  — 값은 math.erf 로 다시 계산해 표와 맞는지 assert
"""
import math
import random as _rnd
from common import *          # noqa: F401,F403
from common import mc as _mc_common

SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
SUBT = str.maketrans("0123456789n+−-rk", "₀₁₂₃₄₅₆₇₈₉ₙ₊₋₋ᵣₖ")
BAT = {"0": 1, "1": 1, "2": 0, "3": 1, "4": 0, "5": 0, "6": 1, "7": 1, "8": 1, "9": 0}
RIEUL = set("178")


def sb(x):
    return str(x).translate(SUBT)


def nC(n, r):
    return "%sC%s" % (sb(n), sb(r))


def nP(n, r):
    return "%sP%s" % (sb(n), sb(r))


def nPi(n, r):
    return "%sΠ%s" % (sb(n), sb(r))


def nH(n, r):
    return "%sH%s" % (sb(n), sb(r))


def H(n, r):
    return comb(n + r - 1, r)


def jo(w, a, b):
    """받침 있으면 a, 없으면 b (을/를, 이/가, 은/는, 과/와). '으로/로' 는 ㄹ받침이면 '로'."""
    w = str(w)
    t = w.rstrip(")]} ")
    c = t[-1]
    if c.isdigit():
        if a == "으로":
            return w + ("로" if c in RIEUL or not BAT[c] else "으로")
        return w + (a if BAT[c] else b)
    if c.upper() in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" and c.isascii() and c.isalpha():
        bat, rl = c.upper() in "LMNR", c.upper() in "LR"
        if a == "으로":
            return w + ("로" if rl or not bat else "으로")
        return w + (a if bat else b)
    if "가" <= c <= "힣":
        k = (ord(c) - 0xAC00) % 28
        if a == "으로":
            return w + ("로" if k in (0, 8) else "으로")
        return w + (a if k else b)
    return w + a


def _slot(r):
    if not getattr(r, "_slots", None):
        rr = _rnd.Random(repr(r.getstate()[1][:6]))
        L = [0, 1, 2, 3, 4] * 3
        rr.shuffle(L)
        r._slots = L
    return r._slots.pop()


def mcq(r, ans, wrong, fmt=None, lo=None, hi=None, step=None):
    """수 보기: 실수형 오답(wrong)을 먼저 쓰고, 정답보다 작은/큰 쪽이 모자라면 '정답 ± 간격'으로 채운다."""
    f = fmt or fs
    if isinstance(ans, F) and ans.denominator == 1 and fmt is None:
        ans = int(ans)

    def ok(w):
        if isinstance(w, bool) or not isinstance(w, (int, F)) or w == ans:
            return False
        if (lo is not None and not w > lo) or (hi is not None and not w < hi):
            return False
        return f(w) != f(ans)
    cands = []
    for w in wrong:
        if isinstance(w, F) and w.denominator == 1 and isinstance(ans, int):
            w = int(w)
        if ok(w) and w not in cands:
            cands.append(w)
    lows, highs = [w for w in cands if w < ans], [w for w in cands if w > ans]
    mult = step is None          # 간격(step)을 준 문항(측정값·나머지 등)은 2배·절반 꼴로 채우지 않는다
    if step is None:
        if isinstance(ans, F) and ans.denominator > 1:
            step = F(1, ans.denominator)
        else:
            step = 1
            for s in (2, 3, 4, 5, 6, 10, 12, 20, 24, 30, 40, 60, 100, 120, 200, 300, 500, 1000):
                if abs(ans) >= 12 * s:
                    step = s
    if mult and isinstance(ans, int) and ans >= 12 and fmt is None:      # 큰 경우의 수: 2배·3배·절반처럼 '곱/나눗셈을 빠뜨린' 꼴로 먼저 채운다
        for c in (ans * 2, ans * 3 // 2 if ans % 2 == 0 else None, ans * 3, ans * 4, ans * 5 // 2 if ans % 2 == 0 else None, ans * 5, ans * 6):
            if c is not None and len(highs) < 4 and ok(c) and c not in highs:
                highs.append(c)
        for c in (ans // 2 if ans % 2 == 0 else None, ans * 2 // 3 if ans % 3 == 0 else None, ans // 3 if ans % 3 == 0 else None, ans // 4 if ans % 4 == 0 else None,
                  ans * 3 // 4 if ans % 4 == 0 else None):
            if c is not None and len(lows) < 4 and ok(c) and c not in lows:
                lows.append(c)
    if mult and isinstance(ans, int) and ans <= -8 and fmt is None:       # 음수 계수: 부호·2배·절반 실수 꼴
        for c in (ans * 2, ans * 3, ans // 2 if ans % 2 == 0 else None, -ans, -ans * 2, -ans // 2 if ans % 2 == 0 else None, ans * 3 // 2 if ans % 2 == 0 else None):
            if c is not None and ok(c) and c not in lows and c not in highs:
                (lows if c < ans else highs).append(c)
    k = 1
    while (len(lows) < 4 or len(highs) < 4) and k <= 400:
        for c, side in ((ans - step * k, lows), (ans + step * k, highs)):
            if isinstance(ans, int) and F(c).denominator == 1:
                c = int(c)
            if len(side) < 4 and ok(c) and c not in lows and c not in highs:
                side.append(c)
        k += 1
    if isinstance(ans, F) and len(lows) + len(highs) < 4:      # 범위(0~1)가 좁아 4개가 안 될 때만 분모를 2·3·4·6배로 잘게
        for dv in (2, 3, 4, 6, 12):
            for k in range(1, 60):
                for c, side in ((ans - step / dv * k, lows), (ans + step / dv * k, highs)):
                    if len(side) < 4 and ok(c) and c not in lows and c not in highs:
                        side.append(c)
            if len(lows) + len(highs) >= 8:
                break
    t = _slot(r)
    t = min(max(t, 4 - len(highs)), len(lows))
    assert len(lows[:t]) + len(highs[:4 - t]) == 4, ("오답 부족", ans, lows, highs)
    ch, an = _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=fmt, lo=None, hi=None)
    return ch, an


def bogi(r, cands):
    """cands = [(문장, 참/거짓)] 3개 → (box, choices, answer, key)"""
    assert len(cands) == 3 and any(t for _, t in cands)
    key = ", ".join("ㄱㄴㄷ"[i] for i, (_, t) in enumerate(cands) if t)
    ki = SETS.index(key)
    lows, highs = SETS[:ki], SETS[ki + 1:]
    t = _slot(r)
    t = max(min(t, len(lows)), 4 - len(highs))
    opts = sorted([key] + r.sample(lows, t) + r.sample(highs, 4 - t), key=SETS.index)
    assert len(set(opts)) == 5
    return {"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], s) for i, (s, _) in enumerate(cands)]}, opts, str(opts.index(key) + 1), key


def wt(a, b):
    """오른쪽 a칸·위쪽 b칸 최단 경로 수의 식 표기"""
    if a == 0 or b == 0:
        return "1"
    return "[[%d!/%d! × %d!]] = %d" % (a + b, a, b, comb(a + b, a))


def facc(x):
    """서답 정답의 여러 표기: 3/8, [[3/8]], 0.375(유한소수일 때)"""
    x = F(x)
    out = [plain(x), fs(x)]
    d = x.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d == 1 and x.denominator != 1:
        s = ("%.6f" % float(x)).rstrip("0")
        out.append(s)
        if s.startswith("0."):
            out.append(s[1:])
    return list(dict.fromkeys(out))


def pw(base, e):
    """풀이용 거듭제곱 표기: (1/2)^3, 2^3, 지수 1·0 정리"""
    b = plain(base).replace("-", "−")
    if "/" in b or b.startswith("−"):
        b = "(%s)" % b
    if e == 0:
        return "1"
    if e == 1:
        return b
    return "%s^%d" % (b, e)


# ------------------------------------------------------------------ 표준정규분포표
TB = {F(1, 2): 1915, F(1): 3413, F(3, 2): 4332, F(2): 4772, F(5, 2): 4938, F(3): 4987}
for _z, _v in TB.items():      # 표의 값이 참값(오차함수)과 맞는지
    assert round(0.5 * math.erf(float(_z) / math.sqrt(2)) * 10000) == _v, (_z, _v)
INF = F(99)
ZS4 = [F(1), F(3, 2), F(2), F(5, 2)]


def g(z):
    if z == 0:
        return 0
    if abs(z) == INF:
        return 5000 if z > 0 else -5000
    return TB[abs(z)] if z > 0 else -TB[abs(z)]


def pz(z1, z2):
    """P(z1 ≤ Z ≤ z2) 만분율"""
    v = g(z2) - g(z1)
    assert 0 < v < 10000
    return v


def pz_true(z1, z2):
    """오차함수로 직접 계산한 참값(검산용)"""
    cdf = lambda z: 1.0 if z == INF else 0.0 if z == -INF else 0.5 * (1 + math.erf(float(z) / math.sqrt(2)))
    return cdf(z2) - cdf(z1)


def check_pz(z1, z2, v):
    assert abs(pz_true(z1, z2) * 10000 - v) < 1.01, (z1, z2, v)


def d4(v):
    assert 0 < v < 10000
    return "0.%04d" % v


def zs(z):
    return "%.1f" % float(z)


def ztable(need=()):
    need = sorted({abs(z) for z in need if z != 0 and abs(z) != INF})
    cols = sorted(set(need) | set(ZS4))
    if len(cols) > 5:
        extra = [z for z in cols if z not in need]
        while len(cols) > 5 and extra:
            cols.remove(extra.pop())
    for z in need:
        assert z in cols
    return {"head": ["z"] + [zs(z) for z in cols], "rows": [["P(0 ≤ Z ≤ z)"] + [d4(TB[z]) for z in cols]]}


def zwrong(z1, z2, ans):
    """학생 실수형 오답(만분율): 부호 착각, 0.5 빠뜨림/더함, 여사건, 표의 이웃 값"""
    out = []
    t1, t2 = abs(g(z1)), abs(g(z2))

    def tryp(a, b):
        try:
            if a < b:
                out.append(pz(a, b))
        except (AssertionError, KeyError):
            pass
    tryp(-z2, -z1)
    if z2 != INF and z1 != -INF:
        tryp(min(z1, -z2), max(z1, -z2)); tryp(min(-z1, z2), max(-z1, z2))
    else:
        tryp(-INF, -z1 if z2 == INF else z2); tryp(z1 if z2 == INF else -z2, INF)
    for z in (z1, z2):
        if abs(z) not in (INF, 0):
            out += [abs(g(z)), 5000 - abs(g(z)), 5000 + abs(g(z))]
    out += [t1 + t2, abs(t1 - t2), 10000 - ans]
    nb = sorted(TB)
    for z in (z1, z2):
        if abs(z) not in (INF, 0):
            i = nb.index(abs(z))
            for jx in (i - 1, i + 1):
                if 0 <= jx < len(nb):
                    zz = nb[jx] if z > 0 else -nb[jx]
                    tryp(*((zz, z2) if z is z1 else (z1, zz)))
    seen, res = {ans}, []
    for w in out:
        if 0 < w < 10000 and w not in seen:
            seen.add(w); res.append(w)
    return res


def _zpool():
    ts = sorted(TB.values())
    pool = set()
    for t in ts:
        pool |= {t, 5000 - t, 5000 + t, 2 * t, 10000 - 2 * t}
        for u in ts:
            pool |= {t + u, abs(t - u), 10000 - t - u, 5000 - abs(t - u)}
    return sorted(v for v in pool if 0 < v < 10000)


ZPOOL = _zpool()


def mcz(r, ans, wrong):
    """만분율 확률 보기 (0.xxxx): 실수형 오답 먼저, 모자라면 표의 값으로 만들 수 있는 다른 확률 중 정답에 가까운 것으로 채운다"""
    ws = []
    for w in wrong:
        if 0 < w < 10000 and w != ans and w not in ws:
            ws.append(w)
    lows, highs = [w for w in ws if w < ans], [w for w in ws if w > ans]
    for c in sorted(ZPOOL, key=lambda v: abs(v - ans)):
        if c != ans and c not in ws and abs(c - ans) >= 50:
            side = lows if c < ans else highs
            if len(side) < 4:
                side.append(c)
    k = 1
    while (len(lows) < 4 or len(highs) < 4) and k < 60:
        for c, side in ((ans - 100 * k, lows), (ans + 100 * k, highs)):
            if len(side) < 4 and 0 < c < 10000 and c not in lows and c not in highs:
                side.append(c)
        k += 1
    t = _slot(r)
    t = min(max(t, 4 - len(highs)), len(lows))
    assert len(lows[:t]) + len(highs[:4 - t]) == 4
    return _mc_common(r, ans, lows[:t] + highs[:4 - t], fmt=d4)
