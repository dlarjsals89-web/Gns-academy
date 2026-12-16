#!/usr/bin/env python3
"""중2-13 자료의 정리와 해석 ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 9).
대푯값(평균·중앙값·최빈값), 도수분포표의 평균, 편차·분산·표준편차, 산점도와 상관관계.
중2는 제곱근을 배우기 전이므로 표준편차를 묻는 문항은 분산이 제곱수가 되는 자료만 쓴다. 모든 값은 코드로 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

# ---------- 정답 번호 고르게: 보기를 작은 값부터 늘어놓으면 정답이 늘 같은 번호에 올 수 있어서,
#            정답보다 작은 오답 개수(t)를 회차마다 무작위로 정해 오답을 고른 뒤 common.mc 에 넘긴다.
_mc0 = mc


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    if keep_order or not isinstance(ans, (int, F)):
        return _mc0(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
    A = F(ans)
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    norm = lambda v: int(v) if isinstance(ans, int) and F(v).denominator == 1 else F(v)
    seen, mean_ = {A}, []
    for w in wrong:
        if isinstance(w, (int, F)) and F(w) not in seen and ok(F(w)):
            seen.add(F(w)); mean_.append(F(w))
    fill = []
    if A.denominator > 1:
        steps = [F(1, A.denominator)]
    else:
        a = abs(A)
        steps = [F(1 if a < 30 else 2 if a < 60 else 5 if a < 200 else 10)]
    for k in range(1, 60):
        for c in (A - k * steps[0], A + k * steps[0]):
            if c not in seen and ok(c) and (lo is not None or c > 0 or A <= 0):
                seen.add(c); fill.append(c)
    small = [w for w in mean_ if w < A] + sorted([w for w in fill if w < A], key=lambda v: A - v)
    large = [w for w in mean_ if w > A] + sorted([w for w in fill if w > A], key=lambda v: v - A)
    ts = [t for t in range(5) if t <= len(small) and 4 - t <= len(large)]
    t = r.choice(ts)
    chosen = [norm(v) for v in small[:t] + large[:4 - t]]
    return _mc0(r, ans, chosen, fmt=fmt, lo=lo, hi=hi)


META = dict(unit="m2-stat", tag="중2-13", title="자료의 정리와 해석", grade="중2")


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
    return sorted(x for x in c if c[x] == mx), mx


def is_sq(v):
    v = F(v)
    return v.denominator == 1 and isqrt(v.numerator) ** 2 == v.numerator


def L(xs):
    return ", ".join(map(str, xs))


# ------------------------------------------------------------------ 1~4 (하)
def q1(r):
    while True:
        n = r.choice([7, 8, 9, 10])
        xs = [r.randint(1, 12) for _ in range(n)]
        md, cnt = modes(xs)
        if len(md) == 1 and cnt >= 2 and median(xs) != md[0]:
            break
    a, b = median(xs), F(md[0])
    kind = r.choice(["합", "평균"])
    if kind == "합" or mean(xs).denominator > 2:
        ans = a + b; prompt = "다음 자료의 중앙값을 a, 최빈값을 b라 할 때, a + b의 값은?"
        wrong = [F(xs[n // 2]) + b, mean(xs) + b if mean(xs).denominator == 1 else a + b + 1, a + b + 1, a + b - 1, F(sorted(xs)[n // 2]) + b + 1]
    else:
        ans = mean(xs) + a; prompt = "다음 자료의 평균을 a, 중앙값을 b라 할 때, a + b의 값은?"
        wrong = [mean(xs) + b, mean(xs) + F(xs[n // 2]), ans + 1, ans - 1, a + b]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, box={"title": "", "lines": [L(xs)]}, choices=ch, answer=an,
                why="크기순: %s. 중앙값 %s, 최빈값 %s, 평균 %s." % (L(sorted(xs)), plain(a), plain(b), plain(mean(xs))), topic="대푯값", level="하")


def q2(r):
    names = "ABCDE"
    while True:
        dv = [r.randint(-6, 6) for _ in range(4)]
        x = -sum(dv)
        if -8 <= x <= 8 and x != 0:
            break
    pos = r.randrange(5)
    devs = dv[:pos] + [x] + dv[pos:]
    m = r.choice(range(60, 91, 2))
    kind = r.choice(["x", "점수"])
    row = [("x" if i == pos else str(d)) for i, d in enumerate(devs)]
    if kind == "x":
        ans = F(x); prompt = "다음 표는 학생 5명의 수학 점수의 편차를 나타낸 것이다. x의 값은?"
        wrong = [F(-x), F(x + 1), F(x - 1), F(x + 2), F(0) if x != 0 else F(3)]
    else:
        ans = F(m + x); prompt = "다음 표는 학생 5명의 수학 점수의 편차를 나타낸 것이다. 5명의 평균이 %d점일 때, 학생 %s의 점수는?" % (m, names[pos])
        wrong = [F(m - x), F(m), F(m + x + 1), F(m + x - 1), F(m + 2 * x)]
    ch, an = mc(r, ans, wrong, fmt=lambda v: plain(v) if kind == "x" else plain(v) + "점")
    return dict(type="mc", prompt=prompt, table={"head": ["학생"] + list(names), "rows": [["편차(점)"] + row]}, choices=ch, answer=an,
                why=("편차의 합은 0이므로 x = %d." % x) if kind == "x" else ("편차의 합은 0이므로 x = %d. 점수 = 평균 + 편차 = %d + (%d) = %d점." % (x, m, x, m + x)), topic="편차", level="하")


POS = ["여름철 기온과 아이스크림 판매량", "공부 시간과 시험 점수", "키와 몸무게", "자동차의 주행 거리와 사용한 연료의 양", "운동 시간과 소모한 열량"]
NEG = ["산의 높이와 기온", "겨울철 기온과 난방비", "같은 거리를 갈 때의 속력과 걸린 시간", "물건의 가격과 살 수 있는 물건의 개수(같은 금액)", "자동차의 사용 기간과 중고 가격"]
NON = ["키와 수학 점수", "발의 크기와 시력", "몸무게와 영어 점수", "머리카락의 길이와 달리기 기록", "태어난 달과 키"]


def q3(r):
    kind = r.choice(["양", "음", "없음"])
    pool = {"양": POS, "음": NEG, "없음": NON}
    good = r.choice(pool[kind])
    others = [x for k, v in pool.items() if k != kind for x in v]
    lines = r.sample(others, 4)
    pos = r.randrange(5)
    lines.insert(pos, good)
    txt = {"양": "양의 상관관계", "음": "음의 상관관계", "없음": "상관관계가 없는 것"}[kind]
    prompt = "다음 중 두 변량 사이에 %s%s은?" % (txt, "가 있는 것" if kind != "없음" else "")
    prompt = prompt.replace("상관관계가 없는 것은?", "상관관계가 없는 것은?")
    return dict(type="mc", prompt=prompt.replace("없는 것가 있는 것", "없는 것"), choices=lines, answer=str(pos + 1),
                why="%s: %s." % (txt, good), topic="상관관계", level="하")


def q4(r):
    if r.random() < 0.5:
        n = r.choice([3, 4, 5])
        m = r.randint(4, 15); p, q = r.randint(2, 5), r.randint(-6, 9)
        while q == 0:
            q = r.randint(-6, 9)
        vs = "abcde"[:n]
        ans = F(p * m + q)
        expr = lambda v: "%d%s %s %d" % (p, v, "+" if q > 0 else "−", abs(q))
        prompt = "변량 %s의 평균이 %d일 때, 변량 %s의 평균은?" % (", ".join(vs), m, ", ".join(expr(v) for v in vs))
        wrong = [F(p * m), F(m + q), F(p * (m + q)), ans + p, F(p * m + q * n)]
        why = "평균도 똑같이 %d배 한 다음 %d%s %s: %d × %d %s %d = %d." % (p, abs(q), "을" if str(abs(q))[-1] in "013678" else "를", "더한다" if q > 0 else "뺀다", p, m, "+" if q > 0 else "−", abs(q), p * m + q)
    else:
        n = r.choice([4, 5, 6, 9]); m = r.randint(60, 85); x = r.randint(m - 20, m + 25)
        while (n * m + x) % (n + 1) or x == m:
            x += 1
        if x > 100:                      # 점수는 100점을 넘지 않게
            x -= (n + 1) * ((x - 100 + n) // (n + 1))
        assert 0 < x <= 100 and x != m and (n * m + x) % (n + 1) == 0
        ans = F(n * m + x, n + 1)
        prompt = "학생 %d명의 수학 점수의 평균이 %d점이다. 이 모둠에 수학 점수가 %d점인 학생 한 명이 들어왔을 때, %d명의 수학 점수의 평균은?" % (n, m, x, n + 1)
        wrong = [F(m + x, 2), F(m), ans + 1, ans - 1, F(n * m + x, n)]
        why = "점수의 합 = %d × %d + %d = %d, 평균 = %d ÷ %d = %s점." % (n, m, x, n * m + x, n * m + x, n + 1, plain(ans))
    ch, an = mc(r, ans, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="평균", level="하")


# ------------------------------------------------------------------ 5~8 (중)
def q5(r):
    while True:
        n = r.choice([5, 6])
        xs = [r.randint(2, 15) for _ in range(n)]
        if mean(xs).denominator == 1 and var(xs).denominator <= 5 and var(xs) > 0 and len(set(xs)) >= 3:
            break
    v = var(xs); ss = v * n
    ch, an = mc(r, v, [ss, ss / (n - 1), sum(abs(F(x) - mean(xs)) for x in xs) / n, v + 1, v * 2], lo=0)
    return dict(type="mc", prompt="다음 자료의 분산은?", box={"title": "", "lines": [L(xs)]}, choices=ch, answer=an,
                why="평균 %s, 편차 %s, (편차)^2의 합 %s → 분산 %s ÷ %d = %s." % (plain(mean(xs)), L([x - mean(xs) for x in xs]), plain(ss), plain(ss), n, plain(v)),
                topic="분산", level="중")


def q6(r):
    lo0 = r.choice([40, 50, 60])
    w = 10
    k = (100 - lo0) // w
    while True:
        fq = [r.randint(1, 9) for _ in range(k)]
        N = sum(fq)
        mids = [lo0 + w * i + w // 2 for i in range(k)]
        tot = sum(f * m for f, m in zip(fq, mids))
        if tot % N == 0 and 15 <= N <= 35:
            break
    ans = F(tot, N)
    head = ["점수(점)", "도수(명)"]
    rows = [["%d 이상 ~ %d 미만" % (lo0 + w * i, lo0 + w * (i + 1)), str(f)] for i, f in enumerate(fq)]
    rows.append(["합계", str(N)])
    ch, an = mc(r, ans, [F(sum(f * (lo0 + w * i) for i, f in enumerate(fq)), N), F(sum(mids), k), ans + 5, ans - 2, ans + 2])
    return dict(type="mc", prompt="다음은 어느 반 학생들의 수학 점수를 조사하여 나타낸 도수분포표이다. 이 자료의 평균은?",
                table={"head": head, "rows": rows}, choices=[plain(c) + "점" if "[[" not in c else c + "점" for c in ch], answer=an,
                why="(계급값 × 도수)의 합 = %d, 평균 = %d ÷ %d = %s점." % (tot, tot, N, plain(ans)), topic="도수분포표에서의 평균", level="중")


def scatter_svg(pts, vals):
    n = len(vals)
    W, H, ox, oy, st = 170, 160, 30, 136, 22
    g = []
    for i, v in enumerate(vals):
        x = ox + st * (i + 1); y = oy - st * (i + 1)
        g.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#bbb" stroke-width=".6"/>' % (x, oy, x, oy - st * (n + 0.4)))
        g.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#bbb" stroke-width=".6"/>' % (ox, y, ox + st * (n + 0.4), y))
        g.append('<text x="%d" y="%d" font-size="9" text-anchor="middle">%d</text>' % (x, oy + 11, v))
        g.append('<text x="%d" y="%d" font-size="9" text-anchor="end">%d</text>' % (ox - 3, y + 3, v))
    g.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000"/>' % (ox, oy, ox + st * (n + 0.5), oy))
    g.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000"/>' % (ox, oy, ox, oy - st * (n + 0.5)))
    g.append('<text x="%d" y="%d" font-size="9" text-anchor="end">수학(점)</text>' % (ox + st * (n + 0.5), oy + 22))
    g.append('<text x="%d" y="%d" font-size="9">영어(점)</text>' % (ox - 26, oy - st * (n + 0.5) - 4))
    for a, b in pts:
        i, j = vals.index(a), vals.index(b)
        g.append('<circle cx="%d" cy="%d" r="3.2" fill="#000"/>' % (ox + st * (i + 1), oy - st * (j + 1)))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W + 10, H + 8, W + 10, H + 8, "".join(g))


def q7(r):
    vals = [50, 60, 70, 80, 90]
    cells = [(a, b) for a in vals for b in vals]
    while True:
        n = r.randint(11, 15)
        pts = r.sample(cells, n)
        kind = r.choice(["수학높음", "같음", "합", "둘다"])
        if kind == "수학높음":
            cnt = sum(1 for a, b in pts if a > b); txt = "수학 점수가 영어 점수보다 높은 학생"
        elif kind == "같음":
            cnt = sum(1 for a, b in pts if a == b); txt = "수학 점수와 영어 점수가 같은 학생"
        elif kind == "합":
            t = r.choice([150, 160, 170]); cnt = sum(1 for a, b in pts if a + b >= t); txt = "두 과목 점수의 합이 %d점 이상인 학생" % t
        else:
            t = r.choice([70, 80]); cnt = sum(1 for a, b in pts if a >= t and b >= t); txt = "두 과목 점수가 모두 %d점 이상인 학생" % t
        if 2 <= cnt <= n - 2:
            break
    pct = r.random() < 0.4 and (cnt * 100) % n == 0
    if pct:
        ans = F(cnt * 100, n); prompt = "오른쪽 산점도는 학생 %d명의 수학 점수와 영어 점수를 나타낸 것이다. %s은 전체의 몇 %%인가?" % (n, txt)
        fmt = lambda v: plain(v) + "%"
    else:
        ans = F(cnt); prompt = "오른쪽 산점도는 학생 %d명의 수학 점수와 영어 점수를 나타낸 것이다. %s은 몇 명인가?" % (n, txt)
        fmt = lambda v: plain(v) + "명"
    ch, an = mc(r, ans, [ans + 1, ans - 1, ans + 2, ans - 2, ans + 3], fmt=fmt, lo=0, hi=100 if pct else n)      # 학생 수·백분율 범위 안에서만
    return dict(type="mc", prompt=prompt, figure=scatter_svg(pts, vals), choices=ch, answer=an,
                why="산점도에서 조건에 맞는 점을 센다: %d명." % cnt, topic="산점도", level="중")


def q8(r):
    while True:
        n = r.choice([5, 6, 7, 8])
        xs = [r.randint(3, 20) for _ in range(n - 1)]
        m = r.randint(5, 16)
        x = n * m - sum(xs)
        if 1 <= x <= 25 and x not in xs:
            break
    full = xs + [x]
    assert mean(full) == m
    ans = median(full)
    ch, an = mc(r, ans, [median(xs), F(m), F(x), ans + 1, ans - 1, median(xs + [m])], lo=0)
    shown = xs[:]
    pos = r.randrange(n)
    shown.insert(pos, "x")
    return dict(type="mc", prompt="다음 자료의 평균이 %d일 때, 이 자료의 중앙값은?" % m, box={"title": "", "lines": [", ".join(map(str, shown))]},
                choices=ch, answer=an, why="합 = %d × %d = %d이므로 x = %d. 크기순 %s → 중앙값 %s." % (n, m, n * m, x, L(sorted(full)), plain(ans)),
                topic="평균과 중앙값", level="중")


# ------------------------------------------------------------------ 9~12 (상)
def q9(r):
    names = ["1반", "2반", "3반", "4반", "5반"]
    while True:
        ms = [r.randint(62, 80) for _ in range(5)]
        sds = [r.randint(4, 15) for _ in range(5)]
        if len(set(ms)) == 5 and len(set(sds)) == 5:
            break
    best = names[sds.index(min(sds))]; worst = names[sds.index(max(sds))]; top = names[ms.index(max(ms))]
    T = ["%s의 성적이 가장 고르다." % best, "평균이 가장 높은 반은 %s이다." % top, "%s의 성적의 분산이 가장 크다." % worst]
    wrong_best = r.choice([x for x in names if x != best])
    Fl = ["%s의 성적이 가장 고르다." % wrong_best, "평균이 가장 높은 반은 %s이다." % r.choice([x for x in names if x != top]),
          "%s의 성적의 분산이 가장 크다." % r.choice([x for x in names if x != worst]), "점수가 가장 높은 학생은 %s에 있다." % top,
          "%s의 성적이 가장 고르다." % worst]
    truth = r.choice([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)])
    idx = r.sample(range(3), 3)
    lines = []
    for i, t in enumerate(truth):
        lines.append(T[idx[i]] if t else Fl[idx[i]] if r.random() < 0.6 else Fl[3 if idx[i] == 1 else idx[i]])
    # 참·거짓 판정을 다시 계산으로 확인
    def judge(s):
        if "가장 고르다" in s:
            return s.startswith(best)
        if "평균이 가장 높은" in s:
            return top in s
        if "분산이 가장 크다" in s:
            return s.startswith(worst)
        return False                     # 가장 높은 학생은 평균·표준편차로 알 수 없다
    tr = tuple(int(judge(s)) for s in lines)
    SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
    if sum(tr) == 0:
        lines[0] = T[idx[0]]; tr = tuple(int(judge(s)) for s in lines)
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(tr) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="다음 표는 어느 학교 2학년 다섯 반의 수학 성적의 평균과 표준편차를 나타낸 것이다. 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                table={"head": ["반"] + names, "rows": [["평균(점)"] + list(map(str, ms)), ["표준편차(점)"] + list(map(str, sds))]},
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=str(opts.index(key) + 1),
                why="표준편차가 가장 작은 %s이 가장 고르고, 가장 큰 %s의 분산이 가장 크다. 평균이 가장 높은 반은 %s. 가장 높은 점수의 학생은 알 수 없다." % (best, worst, top),
                topic="산포도의 비교", level="중상")


def q10(r):
    while True:
        n = r.choice([4, 5])
        known = [r.randint(1, 12) for _ in range(n - 2)]
        x, y = r.randint(1, 14), r.randint(1, 14)
        full = known + [x, y]
        m = mean(full)
        if m.denominator == 1 and var(full).denominator == 1 and x != y:
            break
    v = var(full)
    ans = F(x * x + y * y)
    # 평균과 분산만으로 x^2 + y^2 이 하나로 정해지는지 확인 (전수 조사)
    cand = {a * a + b * b for a in range(-30, 60) for b in range(-30, 60) if mean(known + [a, b]) == m and var(known + [a, b]) == v}
    assert cand == {x * x + y * y}
    ch, an = mc(r, ans, [F(x * y), F((x + y) ** 2), ans + 2 * m, ans - int(v), F((x + y) ** 2) - ans + 1], lo=0)
    return dict(type="mc", prompt="%d개의 변량 %s, x, y의 평균이 %d이고 분산이 %d일 때, x^2 + y^2의 값은?" % (n, L(known), m, v), choices=ch, answer=an,
                why="x + y = %d. (편차)^2의 합 = %d × %d = %d에서 (x − %d)^2 + (y − %d)^2 = %d. 전개하여 x^2 + y^2 = %d." % (
                    n * m - sum(known), n, v, n * v, m, m, n * v - sum((k - m) ** 2 for k in known), x * x + y * y),
                topic="평균과 분산의 활용", level="상", src="모의 변형")


def q11(r):
    while True:
        n1, n2 = r.randint(8, 25), r.randint(8, 25)
        v1, v2 = r.randint(2, 30), r.randint(2, 30)
        tot = F(n1 * v1 + n2 * v2, n1 + n2)
        if n1 != n2 and v1 != v2 and tot.denominator <= 5:
            break
    m = r.randint(60, 80)
    # 실제 자료를 만들어 확인: 각 반을 평균 m, (편차)^2 합 n·v 로 보고 합친 (편차)^2 의 합 / 전체 수
    assert tot == (n1 * v1 + n2 * v2) / F(n1 + n2)
    ch, an = mc(r, tot, [F(v1 + v2, 2), F(v1 + v2), F(n1 * v1 + n2 * v2), tot + 1, F(v1 * n2 + v2 * n1, n1 + n2)], lo=0)
    return dict(type="mc", prompt="A반 학생 %d명과 B반 학생 %d명의 수학 점수의 평균은 모두 %d점이고, 분산은 각각 %d, %d이다. 두 반 전체 학생 %d명의 수학 점수의 분산은?" % (n1, n2, m, v1, v2, n1 + n2),
                choices=ch, answer=an,
                why="평균이 같으므로 (편차)^2의 합은 %d × %d + %d × %d = %d. 분산 = %d ÷ %d = %s." % (n1, v1, n2, v2, n1 * v1 + n2 * v2, n1 * v1 + n2 * v2, n1 + n2, plain(tot)),
                topic="두 집단을 합친 분산", level="상", src="모의 변형")


def q12(r):
    m = r.randint(5, 20); s = r.randint(2, 6)
    p = r.randint(2, 4); q = r.randint(-5, 8)
    while q == 0:
        q = r.randint(-5, 8)
    M, S = p * m + q, p * s
    # 실제 자료로 확인: 평균 m, 표준편차 s인 자료 (m − s, m + s, …)
    xs = [m - s, m + s] * 2
    ys = [p * x + q for x in xs]
    assert mean(ys) == M and var(ys) == S * S
    kind = r.choice(["합", "분산"])
    expr = lambda v: "%d%s %s %d" % (p, v, "+" if q > 0 else "−", abs(q))
    vs = "abcd"
    if kind == "합":
        ans = F(M + S); txt = "평균과 표준편차의 합은?"; wrong = [F(M + S + q), F(M + s), F(M + p * p * s * s), F(m + s), F(M + S * S)]
    else:
        ans = F(S * S); txt = "분산은?"; wrong = [F(p * s * s), F(p * s * s + q), F(s * s), F(S), F((p * s + q) ** 2) if p * s + q > 0 else F(S * S + 1)]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="변량 %s의 평균이 %d이고 표준편차가 %d일 때, 변량 %s의 %s" % (", ".join(vs), m, s, ", ".join(expr(v) for v in vs), txt),
                choices=ch, answer=an,
                why="평균은 %d × %d %s %d = %d, 표준편차는 %d × %d = %d(더한 수는 흩어진 정도에 영향이 없다), 분산은 %d." % (p, m, "+" if q > 0 else "−", abs(q), M, p, s, S, S * S),
                topic="변량의 변화와 산포도", level="상", src="모의 변형")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        n = r.choice([4, 5, 6])
        xs = [r.randint(1, 20) for _ in range(n)]
        if mean(xs).denominator == 1 and is_sq(var(xs)) and var(xs) > 0:
            break
    sd = isqrt(int(var(xs)))
    return dict(type="short", prompt="다음 자료의 표준편차를 구하시오.\n%s" % L(xs), answer=str(sd), accept=[str(sd)],
                why="평균 %s, (편차)^2의 합 %s, 분산 %s, 표준편차 %d." % (plain(mean(xs)), plain(var(xs) * n), plain(var(xs)), sd), topic="표준편차", level="중")


def s14(r):
    lo0 = r.choice([40, 50, 60]); w = 10; k = (100 - lo0) // w
    while True:
        fq = [r.randint(1, 9) for _ in range(k)]
        N = sum(fq)
        mids = [lo0 + w * i + w // 2 for i in range(k)]
        tot = sum(f * m for f, m in zip(fq, mids))
        if tot % N == 0 and 15 <= N <= 35:
            break
    hide = r.randrange(k)
    rows = [["%d 이상 ~ %d 미만" % (lo0 + w * i, lo0 + w * (i + 1)), "A" if i == hide else str(f)] for i, f in enumerate(fq)]
    rows.append(["합계", str(N)])
    ans = F(tot, N)
    return dict(type="essay", prompt="다음은 어느 반 학생 %d명의 수학 점수를 조사하여 나타낸 도수분포표이다. A의 값을 구하고, 이 자료의 평균을 구하시오. (풀이 과정을 쓰시오.)" % N,
                table={"head": ["점수(점)", "도수(명)"], "rows": rows}, answer="A = %d, 평균 %s점" % (fq[hide], plain(ans)), h=36,
                model="A = %d − %d = %d. (계급값 × 도수)의 합은 %s = %d이므로 평균은 %d ÷ %d = %s점."
                      % (N, N - fq[hide], fq[hide], " + ".join("%d × %d" % (m, f) for m, f in zip(mids, fq)), tot, tot, N, plain(ans)),
                keyPoints=["A = %d" % fq[hide], "(계급값 × 도수)의 합 %d" % tot, "평균 %s점" % plain(ans)],
                rubric=[{"text": "A = %d" % fq[hide], "points": 2}, {"text": "(계급값 × 도수)의 합 %d" % tot, "points": 3},
                        {"text": "평균 %s점" % plain(ans), "points": 3}],
                topic="도수분포표에서의 평균", level="중상")


def s15(r):
    while True:
        n = r.choice([5, 6])
        xs = [r.randint(2, 18) for _ in range(n - 1)]
        m = r.randint(6, 14)
        x = n * m - sum(xs)
        full = xs + [x]
        if 1 <= x <= 25 and var(full).denominator <= 5 and var(full) > 0:
            break
    v = var(full)
    shown = xs[:]; pos = r.randrange(n); shown.insert(pos, "x")
    devs = [y - m for y in (shown[i] if shown[i] != "x" else x for i in range(n))]
    prompt = ("다음 자료의 평균이 %d일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n%s\n"
              "(1) x의 값을 구하시오.\n(2) 이 자료의 분산을 구하시오.") % (m, ", ".join(map(str, shown)))
    return dict(type="essay", prompt=prompt, answer="(1) %d (2) %s" % (x, plain(v)), h=52,
                model="(1) (%s) ÷ %d = %d에서 x = %d. (2) 편차는 %s이고 (편차)^2의 합은 %s이므로 분산은 %s ÷ %d = %s."
                      % (" + ".join(map(str, shown)), n, m, x, L(devs), plain(v * n), plain(v * n), n, plain(v)),
                keyPoints=["x = %d" % x, "편차 %s" % L(devs), "(편차)^2의 합 %s" % plain(v * n), "분산 %s" % plain(v)],
                rubric=[{"text": "(1) 평균으로 식을 세움", "points": 2}, {"text": "(1) x = %d" % x, "points": 2},
                        {"text": "(2) 편차를 구하고 (편차)^2의 합 %s%s 구함" % (plain(v * n), "을" if plain(v * n)[-1] in "013678" else "를"), "points": 3}, {"text": "(2) 분산 %s" % plain(v), "points": 3}],
                topic="평균과 분산", level="상")


def s16(r):
    while True:
        n = 5
        A = [r.randint(50, 100) for _ in range(n)]
        B = [r.randint(50, 100) for _ in range(n)]
        if mean(A) == mean(B) and mean(A).denominator == 1 and var(A).denominator == 1 and var(B).denominator == 1 and var(A) != var(B) and len(set(A)) >= 3 and len(set(B)) >= 3:
            break
    m = mean(A); va, vb = var(A), var(B)
    tot = var(A + B)
    assert tot == (va + vb) / 2
    better = "A" if va < vb else "B"
    prompt = ("다음은 A 모둠과 B 모둠 학생 5명씩의 수행평가 점수이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "A 모둠: %s\nB 모둠: %s\n(1) 두 모둠의 평균과 분산을 각각 구하고, 어느 모둠의 점수가 더 고른지 말하시오.\n(2) 두 모둠 학생 10명 전체의 점수의 분산을 구하시오.") % (L(A), L(B))
    return dict(type="essay", prompt=prompt, answer="(1) 평균은 모두 %s, 분산 A %s, B %s, %s 모둠 (2) %s" % (plain(m), plain(va), plain(vb), better, plain(tot)), h=66,
                model="(1) A: 평균 %s, 편차 %s, 분산 %s ÷ 5 = %s. B: 평균 %s, 편차 %s, 분산 %s ÷ 5 = %s. 분산이 더 작은 %s 모둠이 더 고르다. "
                      "(2) 두 모둠의 평균이 %s점으로 같으므로 (편차)^2의 합은 %s + %s = %s, 분산은 %s ÷ 10 = %s."
                      % (plain(m), L([a - m for a in A]), plain(va * 5), plain(va), plain(m), L([b - m for b in B]), plain(vb * 5), plain(vb), better,
                         plain(m), plain(va * 5), plain(vb * 5), plain((va + vb) * 5), plain((va + vb) * 5), plain(tot)),
                keyPoints=["평균 %s" % plain(m), "A 분산 %s" % plain(va), "B 분산 %s" % plain(vb), "%s 모둠이 고르다" % better, "전체 분산 %s" % plain(tot)],
                rubric=[{"text": "(1) 두 모둠의 평균 %s" % plain(m), "points": 2}, {"text": "(1) A 모둠의 분산 %s" % plain(va), "points": 3},
                        {"text": "(1) B 모둠의 분산 %s" % plain(vb), "points": 3}, {"text": "(1) 분산이 작은 %s 모둠이 더 고르다고 판단" % better, "points": 2},
                        {"text": "(2) 전체 분산 %s" % plain(tot), "points": 4}],
                topic="분산과 자료의 비교", level="최상")


# ======================================================================
# 정답 번호 고르게 (E팀, 2026-12-15) — 이 파일의 모든 선택형이 여기 mc / mcs / pick_sets 를 거친다.
# common.mc 는 정답보다 작은(큰) 오답 후보가 모자라면 정답을 가운데로 당겨 ②·③에 몰린다.
# 여기서는 20회 × 12문항 동안 번호별 사용 횟수(_CNT)를 세어, 덜 쓴 번호에 정답이 오게 오답을 고른다.
# 오답은 출제자가 준 후보(실수 유형)를 먼저 쓰고, 한쪽이 모자랄 때만 '정답 ± 같은 간격' 값을 보탠다(0·음수·범위 밖 값은 보태지 않는다).
import common as _cm
_CNT = [0] * 5


def _least(r, feas, cost=None):
    cost = cost or {}
    best = min(_CNT[t] + cost.get(t, 0) for t in feas)
    return r.choice([t for t in feas if _CNT[t] + cost.get(t, 0) == best])


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    isnum = isinstance(ans, (int, F)) and not isinstance(ans, bool)
    wrong = list(wrong)
    if keep_order or not isnum:
        ch, a = _cm.mc(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
        _CNT[int(a) - 1] += 1
        return ch, a
    if (fmt is not None and isinstance(ans, int) and len(wrong) == 4 and all(isinstance(w, int) for w in wrong)
            and set(wrong) | {ans} == set(range(5)) and not all(str(k) in str(fmt(k)) for k in range(5))):
        # 보기 번호(0~4)를 넘긴 경우(문장 보기): 정답 자리를 덜 쓴 번호로
        t = _least(r, range(5))
        rest = list(wrong); r.shuffle(rest)
        order = rest[:t] + [ans] + rest[t:]
        shown = [fmt(k) for k in order]
        assert len(set(shown)) == 5
        _CNT[t] += 1
        return shown, str(t + 1)
    A = F(ans)
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    given = []
    for w in wrong:
        if isinstance(w, (int, F)) and not isinstance(w, bool) and F(w) != A and ok(F(w)) and F(w) not in given:
            given.append(F(w))
    neg_ok = A <= 0 or any(g <= 0 for g in given)
    if A.denominator > 1:
        step = F(1, A.denominator)
    else:
        a = abs(A)
        step = F(1 if a < 30 else 2 if a < 60 else 5 if a < 200 else 10 if a < 1000 else 50)
        gaps = [abs(g - A) for g in given if g.denominator == 1]
        if gaps and min(gaps) > step and a >= 30:
            step = min(gaps) if min(gaps) <= a / 4 else step
    fills = []
    for k in range(1, 40):
        for c in (A - k * step, A + k * step):
            if c not in given and c not in fills and ok(c) and (neg_ok or c > 0):
                fills.append(c)
    sg, lg = [g for g in given if g < A], [g for g in given if g > A]
    sf = sorted([f for f in fills if f < A], key=lambda v: A - v)
    lf = sorted([f for f in fills if f > A], key=lambda v: v - A)
    feas, cost = [], {}
    for t in range(5):
        if t <= len(sg) + len(sf) and 4 - t <= len(lg) + len(lf):
            feas.append(t)
            cost[t] = 1.5 * (max(0, t - len(sg)) + max(0, 4 - t - len(lg)))
    assert feas, ("보기를 만들 수 없음", ans, wrong)
    t = _least(r, feas, cost)
    chosen = (sg + sf)[:t] + (lg + lf)[:4 - t]
    chosen = [int(c) if (isinstance(ans, int) and c.denominator == 1) else c for c in chosen]
    ch, a = _cm.mc(r, ans, chosen, fmt=fmt, lo=lo, hi=hi)
    assert int(a) - 1 == t, (ans, chosen, a, t)
    _CNT[t] += 1
    return ch, a


def mcs(r, ans, wrong):
    """문자열 보기 5개: 정답 자리를 덜 쓴 번호로, 오답은 섞는다."""
    opts = [w for w in dict.fromkeys(wrong) if w != ans][:4]
    assert len(opts) == 4, (ans, wrong)
    t = _least(r, range(5))
    r.shuffle(opts)
    order = opts[:t] + [ans] + opts[t:]
    _CNT[t] += 1
    return order, str(t + 1)


def pick_sets(r, key, SETS):
    """<보기> 고르기: SETS 순서(ㄱ, ㄴ, …)를 지키면서 정답 key 가 덜 쓴 번호에 오게 나머지 4개를 고른다."""
    i = SETS.index(key)
    before, after = SETS[:i], SETS[i + 1:]
    feas = [t for t in range(5) if t <= len(before) and 4 - t <= len(after)]
    t = _least(r, feas)
    opts = sorted(r.sample(before, t) + [key] + r.sample(after, 4 - t), key=SETS.index)
    _CNT[t] += 1
    return opts, str(t + 1)
# ======================================================================


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
