#!/usr/bin/env python3
"""중3-07 통계(대푯값과 산포도·산점도와 상관관계) — ③ 응용·심화 학교 시험형 20회 생성기 (검수 F팀이 새로 만듦, 2026-12-16).
범위(2022 개정): 사분위수·상자그림, 편차·분산·표준편차, 산점도와 상관관계. 대푯값은 2022 개정에서 중1로 갔다.
[12/20] 1·2번(대푯값 단순 계산)을 상자그림 읽기·두 상자그림 비교로 바꿨다. 9번(평균과 중앙값·최빈값의 관계)은 산포도 단원의 복습 문항으로 남겼다.
모든 정답은 Fraction 으로 계산하고, 조건을 만족시키는 값이 하나뿐인지는 전수 조사로 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import math

_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다(common.mc 는 한쪽 후보가 모자라면 정답을 가운데로 당긴다).
    앞의 후보(학생 실수 유형)가 먼저 쓰이고 모자랄 때만 쓰인다. 정답이 양수면 0 이하 값은 보태지 않는다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        if isinstance(ans, int) and F(step).denominator != 1:
            step = 1
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    return _mc_common(r, ans, wrong, **kw)


META = dict(unit="m3-stat", tag="중3-07", title="통계적 문제해결", grade="중3")


# ---------------------------------------------------------------- 도우미
def mean(xs):
    return F(sum(xs), len(xs))


def var(xs):
    m = mean(xs)
    return sum((F(x) - m) ** 2 for x in xs) / len(xs)


def median(xs):
    s = sorted(xs); n = len(s)
    return F(s[n // 2]) if n % 2 else F(s[n // 2 - 1] + s[n // 2], 2)


def modes(xs):
    c = {x: xs.count(x) for x in xs}
    mx = max(c.values())
    return sorted(x for x in c if c[x] == mx)


def ds(x):
    """소수 표기(분모가 2·5의 거듭제곱인 수): 7.5, 12, -0.4"""
    x = F(x)
    k = 0
    while (x * 10 ** k).denominator != 1:
        k += 1
        assert k < 6, x
    n = int(abs(x) * 10 ** k)
    s = str(n).rjust(k + 1, "0")
    s = s if k == 0 else s[:-k] + "." + s[-k:]
    return ("-" if x < 0 else "") + s


def dec_ok(x, k=1):
    return (F(x) * 10 ** k).denominator == 1


def surd(N):
    """√N 을 간단히 한 표기"""
    k, m = 1, N
    for p in range(2, isqrt(N) + 1):
        while m % (p * p) == 0:
            m //= p * p; k *= p
    if m == 1:
        return str(k)
    return ("" if k == 1 else str(k)) + "√{%d}" % m


def _sg(v):
    return str(v).replace("-", "−")


def jo(n, pair):
    """숫자 뒤 조사: jo(3, '이가') → '3이'. 0·1·3·6·7·8 은 받침 있음"""
    s = str(n)
    last = s.rstrip(")")[-1]
    bat = last in "013678"
    if pair == "으로":
        return s + ("로" if (not bat or last in "178") else "으로")
    return s + (pair[0] if bat else pair[1])


def mcs(r, ans, wrongs):
    """문자열 보기(섞음)"""
    opts = [ans]
    for w in wrongs:
        if len(opts) == 5:
            break
        if w not in opts:
            opts.append(w)
    assert len(opts) == 5, (ans, wrongs)
    r.shuffle(opts)
    return opts, str(opts.index(ans) + 1)


def mc_surd(r, V, cands):
    """표준편차 보기: 근호 안의 수 V(정답)와 후보들 → 값 순으로 5개. 정답 자리를 먼저 고르게 뽑는다."""
    cands = [n for n in dict.fromkeys(cands) if n > 0 and n != V]
    lows = [n for n in cands if n < V]; highs = [n for n in cands if n > V]
    t = r.randrange(5)
    t = max(min(t, len(lows)), 4 - len(highs))
    opts = sorted([V] + lows[:t] + highs[:4 - t])
    assert len(opts) == 5, (V, cands)
    return [surd(n) for n in opts], str(opts.index(V) + 1)


def devs(r, n, lo=-4, hi=4, need=None):
    """합이 0인 편차 n개(모두 0은 아님). need(편차 제곱의 합) 조건을 만족시킬 때까지 뽑는다."""
    while True:
        d = [r.randint(lo, hi) for _ in range(n - 1)]
        d.append(-sum(d))
        if lo <= d[-1] <= hi and len(set(d)) >= 3 and (need is None or need(sum(x * x for x in d))):
            r.shuffle(d)
            return d


def scatter_svg(pts, lo, hi, xl, yl):
    """산점도: 모눈 한 칸 = 1점, 점은 격자점 위에. pts = [(x, y)]"""
    U = 20
    ox, oy = 34, 26     # 위쪽 여백: 세로축 이름(예: 영어(점))이 눈금 10 과 겹치지 않게
    n = hi - lo
    W, H = ox + n * U + 62, oy + n * U + 36
    X = lambda v: ox + (v - lo) * U
    Y = lambda v: oy + (hi - v) * U
    b = ['<g stroke="#bbb" stroke-width="0.7">']
    for i in range(n + 1):
        b.append('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (X(lo + i), Y(lo), X(lo + i), Y(hi)))
        b.append('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (X(lo), Y(lo + i), X(hi), Y(lo + i)))
    b.append('</g><g stroke="#000" stroke-width="1.2"><line x1="%d" y1="%d" x2="%d" y2="%d"/><line x1="%d" y1="%d" x2="%d" y2="%d"/></g>'
             % (X(lo), Y(lo), X(hi) + 8, Y(lo), X(lo), Y(lo), X(lo), Y(hi) - 8))
    for i in range(n + 1):
        b.append('<text x="%d" y="%d" text-anchor="middle">%d</text>' % (X(lo + i), Y(lo) + 14, lo + i))
        b.append('<text x="%d" y="%d" text-anchor="end">%d</text>' % (X(lo) - 5, Y(lo + i) + 4, lo + i))
    b.append('<text x="%d" y="%d">%s</text>' % (X(hi) + 10, Y(lo) + 14, xl))
    b.append('<text x="%d" y="%d" text-anchor="middle">%s</text>' % (X(lo), Y(hi) - 12 + 9, ""))
    b.append('<text x="%d" y="%d">%s</text>' % (2, 11, yl))
    for x, y in pts:
        b.append('<circle cx="%d" cy="%d" r="3"/>' % (X(x), Y(y)))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" font-family="sans-serif">%s</svg>'
            % (W, H, W, H, "".join(b)))


def scatter_pts(r, n, lo=4, hi=10):
    """양의 상관관계가 보이는 서로 다른 격자점 n개"""
    pts = set()
    while len(pts) < n:
        x = r.randint(lo, hi)
        y = x + r.choice([-2, -1, -1, 0, 0, 0, 1, 1, 2])
        if lo <= y <= hi:
            pts.add((x, y))
    return sorted(pts)


SUBJ = [("1차", "2차", "수행평가"), ("국어", "영어", "쪽지 시험"), ("수학", "과학", "쪽지 시험"), ("읽기", "쓰기", "수행평가")]
CONDS = [("%s 점수와 %s 점수가 같은", lambda x, y, k: x == y, None),
         ("%s 점수보다 %s 점수가 높은", lambda x, y, k: y > x, None),
         ("%s 점수보다 %s 점수가 낮은", lambda x, y, k: y < x, None),
         ("두 점수의 합이 %d점 이상인", lambda x, y, k: x + y >= k, "sum"),
         ("두 점수의 차가 2점 이상인", lambda x, y, k: abs(x - y) >= 2, None)]


# ---------------------------------------------------------------- 상자그림 (2022 개정 중3에 새로 들어옴)
def box_svg(rows, lo, hi, unit="점"):
    """rows = [(이름, (최솟값, Q1, 중앙값, Q3, 최댓값))]. 눈금 5마다, 숫자 10마다. 가로 300 안쪽"""
    W = 292; L, R = 40, 18
    X = lambda v: L + (v - lo) * (W - L - R) / (hi - lo)
    rowh = 38
    H = 16 + rowh * len(rows) + 30
    b = ['<g stroke="#000" stroke-width="1">']
    yax = 14 + rowh * len(rows)
    b.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d"/>' % (X(lo), yax, X(hi), yax))
    t = []
    for v in range(lo, hi + 1, 5):
        b.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d"/>' % (X(v), yax, X(v), yax + (5 if v % 10 == 0 else 3)))
        if v % 10 == 0:
            t.append('<text x="%.1f" y="%d" text-anchor="middle">%d</text>' % (X(v), yax + 16, v))
        b.append('<line x1="%.1f" y1="8" x2="%.1f" y2="%d" stroke="#ddd" stroke-width="0.6"/>' % (X(v), X(v), yax))
    t.append('<text x="%.1f" y="%d" text-anchor="end">(%s)</text>' % (X(hi) + 16, yax + 28, unit))
    for i, (nm, (mn, q1, md, q3, mx)) in enumerate(rows):
        yc = 14 + rowh * i + rowh / 2
        h = 10
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (X(mn), yc, X(q1), yc))
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (X(q3), yc, X(mx), yc))
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (X(mn), yc - 6, X(mn), yc + 6))
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (X(mx), yc - 6, X(mx), yc + 6))
        b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%d" fill="#fff"/>' % (X(q1), yc - h, X(q3) - X(q1), 2 * h))
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-width="1.8"/>' % (X(md), yc - h, X(md), yc + h))
        if nm:
            t.append('<text x="4" y="%.1f">%s</text>' % (yc + 4, nm))
    b.append('</g>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" font-family="sans-serif">%s%s</svg>'
            % (W, H, W, H, "".join(b), "".join(t)))


def five(r, lo=40, hi=100):
    """5의 배수로 된 서로 다른 다섯 수 (최솟값 < Q1 < 중앙값 < Q3 < 최댓값)"""
    while True:
        v = sorted(r.sample(range(lo, hi + 1, 5), 5))
        if v[3] - v[1] >= 10:
            return tuple(v)


def quartiles(xs):
    """중앙값을 기준으로 자료를 반으로 나누어 각 부분의 중앙값을 Q1, Q3 로 (짝수 개 자료만 쓴다 — 교과서마다 홀수 개의 처리가 달라서)"""
    s = sorted(xs); n = len(s)
    assert n % 2 == 0
    return median(s[:n // 2]), median(s), median(s[n // 2:])


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
SUBJ_BOX = [("수학 점수", "점"), ("영어 점수", "점"), ("과학 점수", "점")]


# ---------------------------------------------------------------- 선택형
def q1(r):
    """[12/20 교체: 대푯값은 중1로, 상자그림이 중3에 새로 들어옴] 상자그림 읽기"""
    nm, un = r.choice(SUBJ_BOX)
    if r.random() < 0.7:
        mn, q1, md, q3, mx = five(r)
        kind = r.choice(["IQR", "범위", "차", "Q"])
        if kind == "IQR":
            ans = q3 - q1; q = "이 자료의 사분위범위는?"
            wrong = [mx - mn, q3 - md, md - q1, md, q3, mx - q1]
            why = "사분위범위는 (제3사분위수) − (제1사분위수) = %d − %d = %d(%s)." % (q3, q1, ans, un)
        elif kind == "범위":
            ans = mx - mn; q = "이 자료의 범위는?"
            wrong = [q3 - q1, mx - q1, q3 - mn, mx - md, mx]
            why = "범위는 (최댓값) − (최솟값) = %d − %d = %d(%s)." % (mx, mn, ans, un)
        elif kind == "차":
            ans = (mx - mn) - (q3 - q1); q = "이 자료의 범위를 a, 사분위범위를 b라 할 때, a − b의 값은? (단, 단위는 생략한다.)"
            wrong = [mx - mn, q3 - q1, (mx - mn) + (q3 - q1), ans + 5, ans - 5 if ans > 5 else ans + 10]
            why = "a = %d − %d = %d, b = %d − %d = %d이므로 a − b = %d." % (mx, mn, mx - mn, q3, q1, q3 - q1, ans)
        else:
            which = r.choice(["제1사분위수", "제3사분위수", "중앙값"])
            ans = {"제1사분위수": q1, "제3사분위수": q3, "중앙값": md}[which]; q = "이 자료의 %s는?" % which if which != "중앙값" else "이 자료의 중앙값은?"
            wrong = [v for v in (mn, q1, md, q3, mx) if v != ans] + [ans + 5]
            why = "상자의 왼쪽 끝이 제1사분위수 %d, 상자 안의 선이 중앙값 %d, 상자의 오른쪽 끝이 제3사분위수 %d이다." % (q1, md, q3)
        ch, a = mc(r, ans, [w for w in wrong if w != ans and w > 0], lo=0)
        return dict(type="mc", prompt="다음은 어느 반 학생들의 %s를 조사하여 나타낸 상자그림이다. %s" % (nm, q), figure=box_svg([("", (mn, q1, md, q3, mx))], 40, 100, un),
                    choices=[c + ("" if kind == "차" else un) for c in ch], answer=a, why=why, topic="상자그림 읽기", level="하")
    while True:
        n = r.choice([8, 10])
        xs = sorted(r.sample(range(1, 31), n))
        Q1, M, Q3 = quartiles(xs)
        if (Q1 * 2).denominator == 1 and Q3 != Q1:
            break
    shown = xs[:]; r.shuffle(shown)
    ask = r.choice(["IQR", "Q1", "Q3"])
    ans = {"IQR": Q3 - Q1, "Q1": Q1, "Q3": Q3}[ask]
    q = {"IQR": "사분위범위는?", "Q1": "제1사분위수는?", "Q3": "제3사분위수는?"}[ask]
    lowh, uph = xs[:n // 2], xs[n // 2:]
    wrong = [M, F(xs[n // 4]), F(xs[3 * n // 4]), F(xs[-1] - xs[0]), Q3 - Q1 if ask != "IQR" else Q3, ans + F(1, 2), ans + 1, ans - 1]
    ch, a = mc(r, ans, [w for w in wrong if w != ans and w > 0], fmt=ds, lo=0)
    return dict(type="mc", prompt="다음 자료의 %s" % q, box={"title": "", "lines": [",  ".join(map(str, shown))]}, choices=ch, answer=a,
                why="크기순으로 나열하면 %s. 중앙값 %s을 기준으로 나눈 아래쪽 %s의 중앙값이 제1사분위수 %s, 위쪽 %s의 중앙값이 제3사분위수 %s.%s" % (
                    ", ".join(map(str, xs)), ds(M), ", ".join(map(str, lowh)), ds(Q1), ", ".join(map(str, uph)), ds(Q3),
                    " 사분위범위 = %s − %s = %s." % (ds(Q3), ds(Q1), ds(Q3 - Q1)) if ask == "IQR" else ""),
                topic="사분위수와 사분위범위", level="하")


def q2(r):
    """[12/20 교체] 두 상자그림 비교 — 옳은 것을 <보기>에서 고르기"""
    nm, un = r.choice(SUBJ_BOX)
    while True:
        A, B = five(r), five(r)
        if len({A[2], B[2]}) == 2 and (A[3] - A[1]) != (B[3] - B[1]) and (A[4] - A[0]) != (B[4] - B[0]):
            break
    names = ("1반", "2반")
    S = {names[0]: A, names[1]: B}
    iqr = {k: v[3] - v[1] for k, v in S.items()}; rng = {k: v[4] - v[0] for k, v in S.items()}
    X, Y = names
    cands = []
    for P, Q in ((X, Y), (Y, X)):
        cands.append(("%s의 중앙값이 %s의 중앙값보다 크다." % (P, Q), S[P][2] > S[Q][2]))
        cands.append(("%s의 사분위범위가 %s의 사분위범위보다 크다." % (P, Q), iqr[P] > iqr[Q]))
        cands.append(("%s의 범위가 %s의 범위보다 크다." % (P, Q), rng[P] > rng[Q]))
    for P in (X, Y):
        v = S[P]
        cands.append(("%s의 사분위범위는 %d%s이다." % (P, iqr[P], un), True))
        cands.append(("%s의 범위는 %d%s이다." % (P, iqr[P], un), iqr[P] == rng[P]))
        cands.append(("%s에서 %s가 %d%s 이상인 학생은 %s 학생의 50%% 이상이다." % (P, nm, v[2], un, P), True))
        cands.append(("%s에서 %s가 %d%s 이하인 학생은 %s 학생의 25%% 이상이다." % (P, nm, v[1], un, P), True))
        cands.append(("%s에서 %s가 %d%s 이상인 학생은 %s 학생의 75%% 이상이다." % (P, nm, v[3], un, P), False))
    cands.append(("두 반의 상자그림에서 상자의 가로 길이는 각 반의 사분위범위를 나타낸다.", True))
    cands.append(("두 반의 상자그림에서 상자 안의 세로선은 각 반의 평균을 나타낸다.", False))
    while True:
        pick = r.sample(cands, 3)
        if any(t for _, t in pick) and len({p[0] for p in pick}) == 3:
            break
    key = ", ".join("ㄱㄴㄷ"[k] for k in range(3) if pick[k][1])
    others = [x for x in SETS if x != key]; r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="다음은 어느 학교 1반과 2반 학생들의 %s를 조사하여 나타낸 상자그림이다. 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % nm,
                figure=box_svg([(names[0], A), (names[1], B)], 40, 100, un),
                box={"title": "보기", "lines": ["ㄱㄴㄷ"[k] + ". " + pick[k][0] for k in range(3)]}, choices=opts, answer=str(opts.index(key) + 1),
                why="1반: 최솟값 %d, Q1 %d, 중앙값 %d, Q3 %d, 최댓값 %d (사분위범위 %d, 범위 %d). 2반: 최솟값 %d, Q1 %d, 중앙값 %d, Q3 %d, 최댓값 %d (사분위범위 %d, 범위 %d). "
                    "중앙값 이상인 자료는 전체의 50%% 이상, 제1사분위수 이하인 자료는 전체의 25%% 이상이다. 옳은 것: %s" % (A + (iqr[X], rng[X]) + B + (iqr[Y], rng[Y]) + (key,)),
                topic="상자그림의 비교", level="하")


def q3(r):
    names = "ABCDE"
    d = devs(r, 5, -5, 5)
    hide = r.randrange(5)
    M = r.choice([62, 65, 68, 70, 72, 75, 78, 80, 84])
    who = names[hide]
    ans = M + d[hide]
    row = ["x" if i == hide else str(v) for i, v in enumerate(d)]
    wr = [M - d[hide], M, M + sum(abs(v) for i, v in enumerate(d) if i != hide), ans + 1, ans - 1, ans + 2, ans - 2, M + d[(hide + 1) % 5]]
    ch, a = mc(r, ans, [w for w in wr if w != ans], lo=0)
    ch = [c + "점" for c in ch]
    return dict(type="mc", prompt="다음 표는 학생 5명의 수학 점수의 편차를 나타낸 것이다. 5명의 평균이 %d점일 때, 학생 %s의 점수는?" % (M, who),
                table={"head": ["학생"] + list(names), "rows": [["편차(점)"] + row]}, choices=ch, answer=a,
                why="편차의 합은 0이므로 x = %d. (점수) = (평균) + (편차) = %d + (%d) = %d(점)." % (d[hide], M, d[hide], ans), topic="편차의 성질", level="하")


ST_T = ["편차의 총합은 항상 0이다.", "분산은 편차의 제곱의 평균이다.", "표준편차는 분산의 음이 아닌 제곱근이다.",
        "자료의 개수가 짝수이면 중앙값은 가운데 두 값의 평균이다.", "최빈값은 두 개 이상일 수도 있다.", "평균보다 큰 변량의 편차는 양수이다.",
        "표준편차가 작을수록 변량들이 평균 가까이에 모여 있다.", "극단적인 값이 있으면 평균보다 중앙값이 대푯값으로 알맞다.",
        "중앙값은 자료에 없는 값일 수도 있다.", "편차의 절댓값이 클수록 변량은 평균에서 멀다."]
ST_F = ["편차는 평균에서 변량을 뺀 값이다.", "분산이 클수록 변량들이 평균 가까이에 모여 있다.", "평균이 큰 자료일수록 표준편차도 크다.",
        "중앙값은 항상 자료에 있는 값이다.", "최빈값은 항상 한 개뿐이다.", "편차의 제곱의 총합을 분산이라고 한다.", "표준편차는 분산의 제곱이다.",
        "편차의 절댓값이 클수록 변량은 평균에 가깝다.", "대푯값에는 평균, 분산, 표준편차가 있다.", "편차의 평균을 분산이라고 한다."]


def q4(r):
    if r.random() < 0.5:
        ans = r.choice(ST_F); ch, a = mcs(r, ans, r.sample(ST_T, 4)); w = "옳지 않은"
    else:
        ans = r.choice(ST_T); ch, a = mcs(r, ans, r.sample(ST_F, 4)); w = "옳은"
    return dict(type="mc", prompt="대푯값과 산포도에 대한 다음 설명 중 %s 것은?" % w, choices=ch, answer=a,
                why="(편차) = (변량) − (평균), (분산) = (편차의 제곱의 평균), (표준편차) = √(분산). 산포도가 작을수록 자료가 평균 가까이에 모여 있다. 답: %s" % ans,
                topic="대푯값과 산포도의 뜻", level="하")


def q5(r):
    d = devs(r, 5, -4, 4, need=lambda ss: ss % 5 != 0 or ss // 5 >= 2)
    m = r.randint(6, 15)
    xs = [m + v for v in d]
    ss = sum(v * v for v in d)
    V = F(ss, 5)
    assert V == var(xs) and mean(xs) == m and min(xs) > 0
    wr = [F(ss), F(ss, 4), F(sum(abs(v) for v in d), 5), V + 1, V - 1, V + F(2, 5), V - F(2, 5), V + 2, V - 2, V + F(4, 5), V - F(4, 5)]
    ch, a = mc(r, V, [w for w in wr if w != V and w > 0], fmt=ds, lo=0)
    unit, what = r.choice([("회", "턱걸이 횟수"), ("권", "한 달 동안 읽은 책의 수"), ("시간", "일주일 동안의 운동 시간"), ("개", "자유투 성공 개수")])
    return dict(type="mc", prompt="다음은 학생 5명의 %s를 조사한 자료이다. 이 자료의 분산은? (단위: %s)" % (what, unit) if what[-1] in "수" else
                "다음은 학생 5명의 %s을 조사한 자료이다. 이 자료의 분산은? (단위: %s)" % (what, unit),
                box={"title": "", "lines": [",  ".join(map(str, xs))]}, choices=ch, answer=a,
                why="평균 %d, 편차 %s, (편차)^2의 합 %d. 분산 = %d ÷ 5 = %s." % (m, ", ".join(map(str, d)), ss, ss, ds(V)), topic="분산", level="중")


def q6(r):
    n = r.choice([5, 6])
    d = devs(r, n, -4, 4, need=lambda ss: ss % n == 0 and ss // n >= 2 and isqrt(ss // n) ** 2 != ss // n)
    hide = r.randrange(n)
    ss = sum(v * v for v in d); V = ss // n
    names = "ABCDEF"[:n]
    row = ["x" if i == hide else str(v) for i, v in enumerate(d)]
    part = sum(v * v for i, v in enumerate(d) if i != hide)
    cands = [ss, part, max(1, part // n), V + 1, V - 1, V + 2, V - 2, V + 3, V - 3, V * 2, V + 4, V + 5]
    ch, a = mc_surd(r, V, cands)
    what, unit = r.choice([("몸무게", "kg"), ("키", "cm"), ("통학 시간", "분"), ("수면 시간", "시간")])
    return dict(type="mc", prompt="다음 표는 학생 %d명의 %s의 편차를 나타낸 것이다. 이 자료의 표준편차는?" % (n, what),
                table={"head": ["학생"] + list(names), "rows": [["편차(%s)" % unit] + row]}, choices=[c + " " + unit for c in ch], answer=a,
                why="편차의 합이 0이므로 x = %d. (편차)^2의 합 %d, 분산 %d ÷ %d = %d, 표준편차 √%d = %s(%s)." % (d[hide], ss, ss, n, V, V, surd(V).replace("√{", "√").replace("}", ""), unit),
                topic="표준편차", level="중")


def q7(r):
    sa, sb, test = r.choice(SUBJ)
    while True:
        n = r.choice([12, 14, 15, 16])
        pts = scatter_pts(r, n)
        txt, f, kind = r.choice(CONDS)
        k = r.choice([14, 15, 16, 17]) if kind == "sum" else 0
        cnt = sum(1 for x, y in pts if f(x, y, k))
        if 3 <= cnt <= n - 3:
            break
    cond = (txt % k) if kind == "sum" else (txt % (sa, sb) if "%s" in txt else txt)
    alt = [sum(1 for x, y in pts if g(x, y, k)) for _, g, _ in CONDS] + [n - cnt, sum(1 for x, y in pts if x + y > k)]
    ch, a = mc(r, cnt, [w for w in alt if w != cnt and w > 0] + [cnt + 1, cnt - 1, cnt + 2, cnt - 2], lo=0)
    ch = [c + "명" for c in ch]
    return dict(type="mc", prompt="그림은 어느 반 학생 %d명의 %s %s 점수와 %s 점수를 나타낸 산점도이다. %s 학생은 몇 명인가?" % (n, test, sa, sb, cond),
                figure=scatter_svg(pts, 3, 10, sa + "(점)", sb + "(점)"), choices=ch, answer=a,
                why="조건에 맞는 점을 세면 %d개: %s." % (cnt, ", ".join("(%d, %d)" % p for p in pts if f(p[0], p[1], k))), topic="산점도 읽기", level="중")


COR_POS = ["여름철 하루 최고 기온과 아이스크림 판매량", "자동차가 달린 거리와 사용한 연료의 양", "통학 거리와 통학 시간", "사람의 키와 발의 길이", "도시의 인구수와 하루에 나오는 쓰레기의 양"]
COR_NEG = ["산의 높이와 그곳의 기온", "겨울철 하루 평균 기온과 난방비", "하루 중 낮의 길이와 밤의 길이", "일정한 거리를 달리는 자동차의 속력과 걸리는 시간", "물건의 가격과 그 물건의 판매량"]
COR_NONE = ["키와 수학 성적", "시력과 몸무게", "머리카락의 길이와 영어 성적", "발의 길이와 국어 성적", "몸무게와 한 달 용돈"]


def q8(r):
    kind = r.choice(["양", "음", "없"])
    if kind == "양":
        ans = r.choice(COR_POS); wr = r.sample(COR_NEG, 2) + r.sample(COR_NONE, 2); txt = "양의 상관관계가 있는"
    elif kind == "음":
        ans = r.choice(COR_NEG); wr = r.sample(COR_POS, 2) + r.sample(COR_NONE, 2); txt = "음의 상관관계가 있는"
    else:
        ans = r.choice(COR_NONE); wr = r.sample(COR_POS, 2) + r.sample(COR_NEG, 2); txt = "상관관계가 없다고 볼 수 있는"
    ch, a = mcs(r, ans, wr)
    return dict(type="mc", prompt="다음 중 두 변량 사이에 대체로 %s 것은?" % txt, choices=ch, answer=a,
                why="한 변량이 커질 때 다른 변량도 대체로 커지면 양의 상관관계, 대체로 작아지면 음의 상관관계이다. 답: %s" % ans, topic="상관관계", level="중")


def q9(r):
    kind = r.choice(["med", "mode"])
    if kind == "med":
        while True:
            a_, b_, c_, d_ = sorted(r.sample(range(2, 16), 4))
            x = 5 * c_ - (a_ + b_ + c_ + d_)
            if d_ < x <= 30:
                break
        sols = [F(t, 2) for t in range(2 * d_ + 1, 121) if mean([a_, b_, c_, d_, F(t, 2)]) == median([a_, b_, c_, d_, F(t, 2)])]
        assert sols == [F(x)]
        known = [a_, b_, c_, d_]; r.shuffle(known)
        prompt = "5개의 변량 %s, x의 평균과 중앙값이 서로 같을 때, x의 값은? (단, x > %d)" % (", ".join(map(str, known)), d_)
        why = "x가 가장 크므로 중앙값은 %d. 평균이 %d이려면 합이 %d이므로 x = %d." % (c_, c_, 5 * c_, x)
        wr = [c_, d_ + 1, x + 1, x - 1, 5 * c_, x + 2, x - 2, x + 3]
    else:
        while True:
            v, p, q = r.sample(range(3, 15), 3)
            x = 3 * v - p - q
            if 1 <= x <= 25 and x not in (p, q):
                break
        sols = [t for t in range(0, 61) if modes([v, v, p, q, t]) == [mean([v, v, p, q, t])]]
        assert sols == [x], (v, p, q, sols)
        known = [v, v, p, q]; r.shuffle(known)
        prompt = "5개의 변량 %s, x의 최빈값이 하나뿐이고 그 값이 평균과 같을 때, x의 값은?" % ", ".join(map(str, known))
        why = "최빈값은 %d이므로 평균도 %d. 합이 %d이므로 x = %d." % (v, v, 5 * v, x)
        wr = [v, p, q, x + 1, x - 1, 5 * v, x + 2, x - 2]
    ch, a = mc(r, x, [w for w in wr if w != x and w > 0], lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a, why=why, topic="대푯값 사이의 관계", level="중상")


def q10(r):
    names = ["A", "B", "C", "D"]
    while True:
        ms = [r.randint(66, 82) for _ in range(4)]
        sds = r.sample([F(12, 10), F(15, 10), F(2), F(25, 10), F(3), F(35, 10), F(4), F(45, 10)], 4)
        if len(set(ms)) == 4:
            break
    lo_sd = names[sds.index(min(sds))]; hi_sd = names[sds.index(max(sds))]; hi_m = names[ms.index(max(ms))]; lo_m = names[ms.index(min(ms))]
    i, j = r.sample(range(4), 2)
    cands = [("성적이 가장 고른 반은 %s반이다." % lo_sd, True), ("성적이 가장 고른 반은 %s반이다." % hi_sd, False),
             ("성적이 가장 고른 반은 %s반이다." % hi_m, hi_m == lo_sd),
             ("%s반의 성적이 %s반의 성적보다 평균 가까이에 모여 있다." % (names[i], names[j]), sds[i] < sds[j]),
             ("산포도가 가장 큰 반은 %s반이다." % hi_sd, True), ("산포도가 가장 큰 반은 %s반이다." % hi_m, hi_m == hi_sd),
             ("%s반의 분산은 %s이다." % (names[i], ds(sds[i] ** 2)), True), ("%s반의 분산은 %s이다." % (names[j], ds(sds[j] * 2)), sds[j] * 2 == sds[j] ** 2),
             ("편차의 총합이 가장 큰 반은 %s반이다." % hi_sd, False), ("점수가 가장 높은 학생은 %s반에 있다." % hi_m, False),
             ("%s반 학생의 점수는 모두 %s반 학생의 점수보다 높다." % (hi_m, lo_m), False)]
    while True:
        pick = r.sample(cands, 3)
        if len({p[0].split("은 ")[0][:6] for p in pick}) == 3 and any(t for _, t in pick):
            break
    key = ", ".join("ㄱㄴㄷ"[k] for k in range(3) if pick[k][1])
    others = [s for s in SETS if s != key]; r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="다음 표는 네 반의 수학 성적의 평균과 표준편차를 나타낸 것이다. 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                table={"head": ["반"] + names, "rows": [["평균(점)"] + list(map(str, ms)), ["표준편차(점)"] + [ds(s) for s in sds]]},
                box={"title": "보기", "lines": ["ㄱㄴㄷ"[k] + ". " + pick[k][0] for k in range(3)]}, choices=opts, answer=str(opts.index(key) + 1),
                why="표준편차가 작을수록 성적이 고르다(평균 가까이에 모여 있다). 분산 = (표준편차)^2. 편차의 총합은 어느 반이나 0이고, 평균·표준편차만으로는 한 학생의 점수를 알 수 없다. 옳은 것: %s" % key,
                topic="자료의 비교와 해석", level="중상")


def q11(r):
    n = r.choice([3, 4, 5])
    m = r.randint(3, 9)
    V = r.choice([2, 3, 4, 5, 6, 8, 9, 12])
    letters = ["a", "b", "c", "d", "e"][:n]
    ans = n * (V + m * m)
    sd_form = r.random() < 0.5 and isqrt(V) ** 2 != V
    given = "표준편차가 %s" % surd(V) if sd_form else "분산이 %d" % V
    ex = " + ".join("%s^2" % t for t in letters)
    wr = [n * V, n * m * m, V + m * m, n * (V + m), n * (m * m - V), n * (V * V + m * m) if sd_form else n * V + m * m, ans + n, ans - n, ans + 2 * n, ans - 2 * n]
    ch, a = mc(r, ans, [w for w in wr if w != ans and w > 0], lo=0)
    return dict(type="mc", prompt="%d개의 변량 %s의 평균이 %d이고 %s일 때, %s의 값은?" % (n, ", ".join(letters), m, given, ex), choices=ch, answer=a,
                why="분산 = {(a − %d)^2 + …} ÷ %d = (%s − 2 × %d × %d + %d × %d) ÷ %d = (%s) ÷ %d − %d = %d이므로 %s = %d × (%d + %d) = %d." % (
                    m, n, ex, m, n * m, n, m * m, n, ex, n, m * m, V, ex, n, V, m * m, ans), topic="분산과 제곱의 합", level="상")


def q12(r):
    while True:
        n1, n2 = r.choice([(10, 15), (12, 18), (15, 10), (20, 10), (10, 20), (16, 24), (20, 30), (12, 8), (15, 15), (18, 12)])
        v1, v2 = r.sample([2, 3, 4, 5, 6, 7, 8, 9, 10, 12], 2)
        tot = n1 * v1 + n2 * v2
        if tot % (n1 + n2) == 0:
            V = tot // (n1 + n2)
            if V not in (v1, v2):
                break
    m = r.choice([60, 65, 70, 72, 75, 80])
    ask_sd = isqrt(V) ** 2 != V and r.random() < 0.6
    if ask_sd:
        cands = [(v1 + v2) // 2 if (v1 + v2) % 2 == 0 else v1 + v2, v1 + v2, V + 1, V - 1, V + 2, V - 2, max(v1, v2), min(v1, v2), V + 3, V + 4]
        ch, a = mc_surd(r, V, cands)
        ch = [c + "점" for c in ch]; q = "표준편차는"
        tail = "표준편차 √%d = %s(점)" % (V, surd(V).replace("√{", "√").replace("}", ""))
    else:
        wr = [F(v1 + v2, 2) if (v1 + v2) % 2 == 0 else v1 + v2, v1 + v2, V + 1, V - 1, V + 2, V - 2, max(v1, v2), min(v1, v2)]
        ch, a = mc(r, V, [w for w in wr if w != V and w > 0], lo=0)
        q = "분산은"; tail = "분산 %d" % V
    return dict(type="mc", prompt="A반 %d명과 B반 %d명의 수학 점수의 평균은 %d점으로 같고, 분산은 각각 %d, %d이다. 두 반 전체 학생 %d명의 수학 점수의 %s?" % (n1, n2, m, v1, v2, n1 + n2, q),
                choices=ch, answer=a, why="평균이 같으므로 편차는 그대로이다. (편차)^2의 합은 %d × %d + %d × %d = %d, 전체 분산 = %d ÷ %d = %d. %s." % (n1, v1, n2, v2, tot, tot, n1 + n2, V, tail),
                topic="두 집단을 합친 자료의 분산", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    while True:
        x, y = r.sample(range(1, 13), 2)
        rest = [r.randint(2, 12) for _ in range(3)]
        xs = [x, y] + rest
        m, V = mean(xs), var(xs)
        if m.denominator == 1 and dec_ok(V) and V > 0:
            break
    m = int(m)
    S = 5 * m - sum(rest)
    Q = 5 * V + 5 * m * m - sum(v * v for v in rest)      # x^2 + y^2
    assert S == x + y and Q == x * x + y * y and (S * S - Q) % 2 == 0 and (S * S - Q) // 2 == x * y
    sols = {(u, w) for u in range(-40, 41) for w in range(-40, 41) if mean([u, w] + rest) == m and var([u, w] + rest) == V}
    assert {u * w for u, w in sols} == {x * y}
    ans = x * y
    return dict(type="short", prompt="5개의 변량 x, y, %s의 평균이 %d이고 분산이 %s일 때, xy의 값을 구하시오." % (", ".join(map(str, rest)), m, ds(V)), answer=str(ans), accept=[str(ans)],
                why="x + y = %d. (편차)^2의 합이 %s이므로 x^2 + y^2 = %d. xy = {(x + y)^2 − (x^2 + y^2)} ÷ 2 = (%d − %d) ÷ 2 = %d." % (S, ds(5 * V), Q, S * S, Q, ans),
                topic="평균·분산과 식의 값", level="상")


def s14(r):
    n = 6
    d = devs(r, n, -5, 5, need=lambda ss: ss % n == 0 and ss // n >= 2)
    m = r.choice([12, 15, 18, 20, 24, 30, 35])
    xs = [m + v for v in d]
    ss = sum(v * v for v in d); V = ss // n
    assert mean(xs) == m and var(xs) == V
    what, unit = r.choice([("줄넘기 2단 뛰기 횟수", "회"), ("윗몸 일으키기 횟수", "회"), ("일주일 동안의 독서 시간", "시간"), ("하루 동안 받은 문자 메시지의 수", "개")])
    sd = surd(V)
    sdp = sd.replace("√{", "√").replace("}", "")
    prompt = "다음은 학생 6명의 %s%s 조사한 자료이다. 이 자료의 평균, 분산, 표준편차를 각각 구하시오. (단위: %s) (풀이 과정을 쓰시오.)" % (what, "을" if what.endswith("시간") else "를", unit)
    model = "평균 = (%s) ÷ 6 = %d(%s). 편차는 차례로 %s이고 (편차)^2은 차례로 %s이므로 그 합은 %d. 분산 = %d ÷ 6 = %d, 표준편차 = √%d = %s(%s)." % (
        " + ".join(map(str, xs)), m, unit, ", ".join(map(str, d)), ", ".join(str(v * v) for v in d), ss, ss, V, V, sdp, unit)
    return dict(type="essay", prompt=prompt, box={"title": "", "lines": [",  ".join(map(str, xs))]}, answer="평균 %d%s, 분산 %d, 표준편차 %s%s" % (m, unit, V, sdp, unit), h=44, model=model,
                keyPoints=["평균 %d" % m, "편차 %s" % ", ".join(map(str, d)), "(편차)^2의 합 %d" % ss, "분산 %d" % V, "표준편차 %s" % sdp],
                rubric=[{"text": "평균: %d%s" % (m, unit), "points": 2},
                        {"text": "각 변량의 편차(%s)를 구하고 (편차)^2의 합 %s 구함(표로 정리해도 인정)" % (", ".join(map(_sg, d)), jo(str(ss), "을를")), "points": 3},
                        {"text": "분산 %d" % V, "points": 2}, {"text": "표준편차 %s%s" % (sdp, unit), "points": 1}],
                topic="평균·분산·표준편차 구하기", level="중")


def s15(r):
    sa, sb, test = r.choice(SUBJ)
    while True:
        n = 20
        pts = scatter_pts(r, n)
        up = [p for p in pts if p[1] > p[0]]
        k = r.choice([15, 16, 17])
        grp = [p for p in pts if p[0] + p[1] >= k]
        if not (4 <= len(up) <= 9 and 4 <= len(grp) <= 10):
            continue
        avg = mean([p[1] for p in grp])
        if dec_ok(avg):
            break
    pct = F(len(up) * 100, n)
    assert pct.denominator == 1
    prompt = ("그림은 어느 반 학생 20명의 %s %s 점수와 %s 점수를 나타낸 산점도이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) %s 점수가 %s 점수보다 높은 학생은 전체의 몇 %%인지 구하시오.\n(2) 두 점수의 합이 %d점 이상인 학생들의 %s 점수의 평균을 구하시오.") % (test, sa, sb, sb, sa, k, sb)
    ys = sorted(p[1] for p in grp)
    model = "(1) 대각선(두 점수가 같은 점을 이은 선)보다 위쪽에 있는 점은 %d개이므로 %d ÷ 20 × 100 = %d(%%). (2) 두 점수의 합이 %d점 이상인 점은 %d개이고 %s 점수는 %s. 평균 = %d ÷ %d = %s(점)." % (
        len(up), len(up), pct, k, len(grp), sb, ", ".join(map(str, ys)), sum(ys), len(grp), ds(avg))
    return dict(type="essay", prompt=prompt, figure=scatter_svg(pts, 3, 10, sa + "(점)", sb + "(점)"), answer="(1) %d%% (2) %s점" % (pct, ds(avg)), h=50, model=model,
                keyPoints=["%s > %s 인 학생 %d명" % (sb, sa, len(up)), "(1) %d%%" % pct, "합이 %d점 이상 %d명" % (k, len(grp)), "(2) %s점" % ds(avg)],
                rubric=[{"text": "%s 점수가 %s 점수보다 높은 학생 %d명을 찾음(산점도에 대각선을 긋거나 점에 표시해도 인정)" % (sb, sa, len(up)), "points": 3},
                        {"text": "(1) %d%%" % pct, "points": 2},
                        {"text": "두 점수의 합이 %d점 이상인 학생 %d명을 찾음" % (k, len(grp)), "points": 2},
                        {"text": "그 학생들의 %s 점수의 합 %s 구함" % (sb, jo(str(sum(ys)), "을를")), "points": 1},
                        {"text": "(2) 평균 %s점" % ds(avg), "points": 2}],
                topic="산점도의 해석", level="상")


def s16(r):
    while True:
        n = r.choice([5, 8, 10])
        m = r.choice([6, 7, 8, 70, 75, 80]) if n != 5 else r.choice([6, 7, 8, 9])
        a, b = r.sample(range(m - 4, m + 5), 2)          # 실제 점수
        e = r.choice([1, 2, 3]) * r.choice([1, -1])
        a2, b2 = a + e, b - e                             # 잘못 기록한 점수(합은 같다)
        if len({a, b, a2, b2}) < 4 or min(a, b, a2, b2) < 1:
            continue
        wrong_part = (a2 - m) ** 2 + (b2 - m) ** 2
        right_part = (a - m) ** 2 + (b - m) ** 2
        Vw = r.choice([F(v, 10) for v in range(20, 121, 2)])     # 잘못 구한 분산
        Vr = (n * Vw - wrong_part + right_part) / n
        rest_ss = n * Vw - wrong_part                      # 나머지 학생들의 (편차)^2의 합
        if dec_ok(Vw) and dec_ok(Vr) and Vr > 0 and rest_ss >= 2 and (n * Vw).denominator == 1 and Vr != Vw and rest_ss.denominator == 1:
            # 나머지 n − 2명의 편차(합 2m − a − b, 제곱의 합 rest_ss)가 실제로 존재하는지: 평균만큼 고르게 나눈 뒤 남는 제곱합이 0 이상
            s_rest = 2 * m - a - b
            if n > 2 and rest_ss - F(s_rest * s_rest, n - 2) >= 0 and (n - 2 >= 2 or rest_ss == s_rest * s_rest):
                break
    prompt = ("학생 %d명의 쪽지 시험 점수를 조사하여 평균 %d점, 분산 %s을 얻었다. 그런데 점수가 %d점, %d점인 두 학생의 점수를 각각 %d점, %d점으로 잘못 기록한 것을 나중에 알았다. "
              "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 바르게 고친 %d명의 점수의 평균을 구하시오.\n(2) 바르게 고친 %d명의 점수의 분산을 구하시오.") % (
        n, m, ds(Vw), a, b, a2, b2, n, n)
    prompt = prompt.replace("분산 %s을" % ds(Vw), "분산 " + jo(ds(Vw), "을를"))
    model = ("(1) %d + %d = %d + %d이므로 점수의 총합이 변하지 않는다. 따라서 평균은 그대로 %d점. "
             "(2) 잘못 기록한 자료의 (편차)^2의 합은 %d × %s = %s. 여기서 잘못된 두 값의 (편차)^2의 합 (%s)^2 + (%s)^2 = %s 빼고, 바른 두 값의 (편차)^2의 합 (%s)^2 + (%s)^2 = %s 더하면 %s. "
             "분산 = %s ÷ %d = %s.") % (a, b, a2, b2, m, n, ds(Vw), ds(n * Vw), _sg(a2 - m), _sg(b2 - m), jo(str(wrong_part), "을를"), _sg(a - m), _sg(b - m), jo(str(right_part), "을를"), ds(n * Vr), ds(n * Vr), n, ds(Vr))
    return dict(type="essay", prompt=prompt, answer="(1) %d점 (2) %s" % (m, ds(Vr)), h=64, model=model,
                keyPoints=["두 점수의 합이 같음 → 평균 %d점" % m, "(편차)^2의 합 %s" % ds(n * Vw), "−%d, +%d" % (wrong_part, right_part), "(2) %s" % ds(Vr)],
                rubric=[{"text": "잘못 기록한 두 점수의 합과 실제 두 점수의 합이 같음(%d = %d)을 보임" % (a + b, a2 + b2), "points": 2},
                        {"text": "(1) 평균 %d점" % m, "points": 2},
                        {"text": "잘못 기록한 자료의 (편차)^2의 합을 구함: %d × %s = %s" % (n, ds(Vw), ds(n * Vw)), "points": 3},
                        {"text": "잘못된 두 값의 (편차)^2의 합(%d)을 빼고 바른 두 값의 (편차)^2의 합(%d)을 더해 바른 (편차)^2의 합(%s)을 구함" % (wrong_part, right_part, ds(n * Vr)), "points": 4},
                        {"text": "(2) 분산 %s" % ds(Vr), "points": 3}],
                topic="잘못 기록한 자료의 평균과 분산", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]

# ---- 정답 번호가 ②·③에 몰리지 않게 (12/15 추가 점검) ----
# 회차마다 '정답이 놓일 번호'를 먼저 고르게 뽑고, 그 번호에 정답이 오는 문제가 나올 때까지 같은 문항을 다시 만든다.
# 보기는 손대지 않으므로(억지 오답을 끼워 넣지 않음) 오답은 모두 원래의 '학생 실수' 유형 그대로다.
def balanced(g, tries=150):
    def w(r):
        want = str(r.randrange(5) + 1)
        first = None
        for _ in range(tries):
            try:
                it = g(r)
            except AssertionError:      # 보기 5개를 못 채운 드문 조합 — 다시 뽑는다
                continue
            if it.get("type") != "mc" or it.get("answer") == want:
                return it
            first = first or it
        return first
    return w


GEN = [balanced(g) for g in GEN]
# ======================================================================
# [12/20 현행 맞춤] 바꾸지 않은 문항이 이미 서버에 올라간 21~40회와 똑같이 나오게 하는 장치.
# 한 회차의 모든 문항이 난수 r 하나를 차례로 쓰므로, 바꾼 문항이 난수를 다르게 쓰면 뒤 문항이 모두 달라진다.
# 그래서 바꾼 자리에서는 옛 문항(_old_…)을 먼저 만들어 r 을 예전과 똑같이 쓰고(결과는 버림),
# 새 문항은 그 시점의 r 상태에서 갈라진 별도 난수 r2 로 만든다.
import random as _keep_rnd


def keep(old, new, name=None):
    def w(r):
        old(r)
        saved = list(_CNT) if "_CNT" in globals() else None          # 정답 번호 고르기 카운터도 예전 그대로 되돌린다
        r2 = _keep_rnd.Random("keep-%s-%r" % (name or new.__name__, r.getstate()[1][:8]))
        it = new(r2)
        if saved is not None:
            _CNT[:] = saved
        return it
    w.__name__ = name or getattr(new, "__name__", "new")
    return w


# ---- 옛 문항(난수 소비용, 12/20 이전 코드 그대로) ----
def _old_q1(r):
    while True:
        n = r.choice([6, 7, 8, 9])
        xs = [r.randint(2, 20) for _ in range(n)]
        md = median(xs)
        mid_raw = F(xs[n // 2]) if n % 2 else F(xs[n // 2 - 1] + xs[n // 2], 2)     # 정렬하지 않고 가운데를 고른 실수
        if mid_raw != md and xs != sorted(xs) and len(set(xs)) >= n - 1:
            break
    s = sorted(xs)
    wr = [mid_raw, mean(xs) if dec_ok(mean(xs)) else md + 1, F(s[n // 2]), F(s[n // 2 - 1]), md + F(1, 2), md - F(1, 2), md + 1, md - 1, md + F(3, 2), md - F(3, 2), md + 2, md - 2]
    ch, a = mc(r, md, [w for w in wr if w != md and w > 0], fmt=ds, lo=0)
    return dict(type="mc", prompt="다음 자료의 중앙값은?", box={"title": "", "lines": [",  ".join(map(str, xs))]}, choices=ch, answer=a,
                why="크기순으로 나열하면 %s. %s → %s." % (", ".join(map(str, s)), "가운데 값" if n % 2 else "가운데 두 값 %d, %d의 평균" % (s[n // 2 - 1], s[n // 2]), ds(md)),
                topic="중앙값", level="하")


def _old_q2(r):
    while True:
        n = r.choice([6, 7])
        base = [r.randint(3, 12) for _ in range(n - 1)]
        m = r.randint(5, 10)
        x = m * n - sum(base)
        full = base + [x]
        mo = modes(full)
        if 1 <= x <= 15 and len(mo) == 1 and full.count(mo[0]) >= 2 and mo[0] != m:
            break
    ans = mo[0]
    pos = r.randrange(n)
    show = [str(v) for v in base]; show.insert(pos, "x")
    wr = [x, m, int(median(full)) if median(full).denominator == 1 else m + 1] + [v for v in sorted(set(full)) if v != ans]
    ch, a = mc(r, ans, [w for w in wr if w != ans], lo=0)
    return dict(type="mc", prompt="다음 자료의 평균이 %d일 때, 이 자료의 최빈값은?" % m, box={"title": "", "lines": [",  ".join(show)]}, choices=ch, answer=a,
                why="합이 %d × %d = %d이므로 x = %d. 가장 많이 나타나는 값은 %d(%d번)." % (m, n, m * n, x, ans, full.count(ans)), topic="평균과 최빈값", level="하")



GEN[0] = keep(balanced(_old_q1), balanced(q1), "q1")
GEN[1] = keep(balanced(_old_q2), balanced(q2), "q2")
if __name__ == "__main__":
    run(META, GEN)
