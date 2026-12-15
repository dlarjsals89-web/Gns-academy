#!/usr/bin/env python3
"""초5-11 규칙과 대응 ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 4).
성냥개비(막대) 배열은 실제로 선분을 그려서 겹치는 것을 빼고 세어 규칙식과 맞는지 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


def mcp(r, ans, wrong, lo=0, hi=None, fmt=None, step=1):
    """mc() 와 같지만, 정답이 ①~⑤ 중 고르게 놓이도록 정답보다 작은/큰 오답 개수를 정해서 고른다(학생이 실제로 하는 실수 오답을 먼저 쓴다)."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    W = [w for w in dict.fromkeys(wrong) if ok(w)]
    below, above = [w for w in W if w < ans], [w for w in W if w > ans]
    fb = [ans - step * i for i in range(1, 40) if ok(ans - step * i) and ans - step * i not in W]
    fa = [ans + step * i for i in range(1, 40) if ok(ans + step * i) and ans + step * i not in W]
    ks = [k for k in range(5) if len(below) + len(fb) >= k and len(above) + len(fa) >= 4 - k]
    pref = [k for k in ks if k <= len(below) and 4 - k <= len(above)]
    k = r.choice(pref if pref and r.random() < .5 else ks)
    pick = (below + fb)[:k] + (above + fa)[:4 - k]
    ch, a = _mc_common(r, ans, pick, fmt=fmt, lo=lo, hi=hi)   # 아래에서 mc 를 감싸므로 원래 mc 를 부른다
    assert a == str(k + 1)
    return ch, a
import math

_K4 = None
META = dict(unit="e56-pattern", tag="초5-11", title="규칙과 대응", grade="초5")
ESS = " (풀이 과정을 쓰시오.)"
ORD = ["첫째", "둘째", "셋째", "넷째"]


# ------------------------------------------------------------------ 막대 배열 그림
def segs_of(kind, n):
    S = set()
    def add(p, q):
        p = (round(p[0], 4), round(p[1], 4)); q = (round(q[0], 4), round(q[1], 4))
        S.add(tuple(sorted([p, q])))
    if kind == "사각형":
        for i in range(n):
            add((i, 0), (i + 1, 0)); add((i, 1), (i + 1, 1)); add((i, 0), (i, 1)); add((i + 1, 0), (i + 1, 1))
    elif kind == "삼각형":
        h = math.sqrt(3) / 2
        for i in range(n):
            j = i // 2
            if i % 2 == 0:
                add((j, 0), (j + 1, 0)); add((j, 0), (j + .5, h)); add((j + 1, 0), (j + .5, h))
            else:
                add((j + .5, h), (j + 1.5, h)); add((j + .5, h), (j + 1, 0)); add((j + 1.5, h), (j + 1, 0))
    else:                                            # 육각형 (옆으로 한 변씩 맞닿게)
        w = math.sqrt(3)
        for i in range(n):
            cx = i * w
            vs = [(cx + math.cos(math.radians(30 + 60 * k)), math.sin(math.radians(30 + 60 * k))) for k in range(6)]
            for k in range(6):
                add(vs[k], vs[(k + 1) % 6])
    return S


RULE = {"사각형": (3, 1), "삼각형": (2, 1), "육각형": (5, 1)}
for _k, (_a, _b) in RULE.items():
    for _n in range(1, 9):
        assert len(segs_of(_k, _n)) == _a * _n + _b


def pattern_svg(kind, upto=3, sc=None):
    sc = sc or {"사각형": 19, "삼각형": 21, "육각형": 12}[kind]
    g, x = [], 4.0
    for n in range(1, upto + 1):
        S = segs_of(kind, n)
        xs = [p[0] for s in S for p in s]; ys = [p[1] for s in S for p in s]
        x0, y1 = min(xs), max(ys)
        for p, q in S:
            g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1.6"/>' % (x + (p[0] - x0) * sc, 6 + (y1 - p[1]) * sc, x + (q[0] - x0) * sc, 6 + (y1 - q[1]) * sc))
        wd = (max(xs) - x0) * sc
        g.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="middle">%s</text>' % (x + wd / 2, 6 + (y1 - min(ys)) * sc + 14, ORD[n - 1]))
        x += wd + 18
    H = 6 + (max(p[1] for s in segs_of(kind, 1) for p in s) - min(p[1] for s in segs_of(kind, 1) for p in s)) * sc + 20
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="sans-serif">%s</svg>' % (x, H, x, H, "".join(g))


def strip_svg(upto=4, sc=18):
    """정삼각형을 한 줄로 이어 붙인 모양(첫째: 1개, 둘째: 2개, …)."""
    g, x = [], 4.0
    h = math.sqrt(3) / 2
    for n in range(1, upto + 1):
        S = segs_of("삼각형", n)
        xs = [p[0] for s in S for p in s]
        for p, q in S:
            g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1"/>' % (x + p[0] * sc, 6 + (h - p[1]) * sc, x + q[0] * sc, 6 + (h - q[1]) * sc))
        wd = max(xs) * sc
        g.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="middle">%s</text>' % (x + wd / 2, 6 + h * sc + 14, ORD[n - 1]))
        x += wd + 14
    H = 6 + h * sc + 20
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="sans-serif">%s</svg>' % (x, H, x, H, "".join(g))


def strip_perim(n):
    """막대 그림에서 바깥 둘레를 직접 센다: 한 삼각형에만 속한 변의 수."""
    h = math.sqrt(3) / 2
    cnt = {}
    for i in range(n):
        j = i // 2
        if i % 2 == 0:
            es = [((j, 0), (j + 1, 0)), ((j, 0), (j + .5, h)), ((j + 1, 0), (j + .5, h))]
        else:
            es = [((j + .5, h), (j + 1.5, h)), ((j + .5, h), (j + 1, 0)), ((j + 1.5, h), (j + 1, 0))]
        for p, q in es:
            k = tuple(sorted([(round(p[0], 4), round(p[1], 4)), (round(q[0], 4), round(q[1], 4))]))
            cnt[k] = cnt.get(k, 0) + 1
    return sum(1 for v in cnt.values() if v == 1)


for _n in range(1, 12):
    assert strip_perim(_n) == _n + 2


def tbl(head0, head1, xs, ys):
    return {"head": [head0] + [str(x) for x in xs], "rows": [[head1] + [str(y) for y in ys]]}


def rule_txt(a, b):
    s = "△ = ○" + (" × %d" % a if a != 1 else "")
    if b > 0:
        s += " + %d" % b
    elif b < 0:
        s += " − %d" % (-b)
    return s


def hm(h):
    assert 1 <= h <= 23 and h != 12
    return "오전 %d시" % h if h < 12 else "오후 %d시" % (h - 12)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        kind = r.choice(["+", "×", "−"])
        k = r.randint(2, 9)
        s0 = r.randint(1, 8) if kind != "−" else r.randint(k + 1, k + 8)
        xs = [s0 + i for i in range(4)]
        f = {"+": lambda x: x + k, "×": lambda x: x * k, "−": lambda x: x - k}[kind]
        ys = [f(x) for x in xs]
        cands = {"△ = ○ + %d" % k: lambda x, y: y == x + k, "△ = ○ × %d" % k: lambda x, y: y == x * k, "△ = ○ − %d" % k: lambda x, y: y == x - k,
                 "○ = △ + %d" % k: lambda x, y: x == y + k, "○ = △ × %d" % k: lambda x, y: x == y * k, "△ = ○ + %d" % (k + 1): lambda x, y: y == x + k + 1,
                 "△ = ○ × %d" % (k + 1): lambda x, y: y == x * (k + 1), "△ = ○ − %d" % (k - 1): lambda x, y: y == x - k + 1}
        good = [c for c, t in cands.items() if all(t(x, y) for x, y in zip(xs, ys))]
        if len(good) == 1:
            break
    ans = good[0]
    bad = [c for c in cands if c != ans]
    r.shuffle(bad)
    opts = [ans] + bad[:4]
    r.shuffle(opts)
    return dict(type="mc", prompt="표를 보고 ○와 △ 사이의 대응 관계를 식으로 바르게 나타낸 것은?", table=tbl("○", "△", xs, ys), choices=opts, answer=str(opts.index(ans) + 1),
                why="표의 모든 칸이 식 %s에 맞는다." % ans, topic="대응 관계를 식으로 나타내기", level="하")


def q2(r):
    kind = r.choice(["+", "×", "−"])
    k = r.randint(2, 9)
    s0 = r.randint(1, 5) if kind != "−" else r.randint(k + 1, k + 5)
    xs = [s0 + i for i in range(4)]
    N = r.randint(12, 30)
    f = {"+": lambda x: x + k, "×": lambda x: x * k, "−": lambda x: x - k}[kind]
    ans = f(N)
    ys = [str(f(x)) for x in xs] + ["?"]
    wrong = [N + k, N * k, N - k, ans + 1, ans - 1, f(N - 1), f(N + 1)]
    ch, a = mcp(r, ans, [w for w in wrong if w != ans], lo=0)
    return dict(type="mc", prompt="○와 △ 사이의 대응 관계를 나타낸 표입니다. ○가 %d일 때 △는 얼마입니까?" % N,
                table={"head": ["○"] + [str(x) for x in xs] + [str(N)], "rows": [["△"] + ys]}, choices=ch, answer=a,
                why="△ = ○ %s %d이므로 %d %s %d = %d." % (kind, k, N, kind, k, ans), topic="대응 관계", level="하")


def q3(r):
    d = r.randint(2, 7)
    x = r.randint(10, 16); y = x - d
    z = r.randint(18, 45)
    ans = z - d
    nm = r.choice([("형은", "형", "형이"), ("언니는", "언니", "언니가"), ("누나는", "누나", "누나가"), ("오빠는", "오빠", "오빠가")])
    ch, a = mcp(r, ans, [z + d, z - d + 1, z - d - 1, z - y, x + z - y], lo=0)
    return dict(type="mc", prompt="올해 %s %d살이고 동생은 %d살입니다. %s의 나이를 ○, 동생의 나이를 △라 할 때, %s %d살이 되면 동생은 몇 살입니까?" % (nm[0], x, y, nm[1], nm[2], z),
                choices=ch, answer=a, why="두 사람의 나이 차는 항상 %d살이므로 △ = ○ − %d. %d − %d = %d (살)." % (d, d, z, d, ans), topic="생활 속 대응 관계", level="하")


def q4(r):
    global _K4
    kind = _K4 = r.choice(["삼각형", "육각형"])   # 사각형은 10번(정사각형 이어 붙이기)과 그림이 똑같아져서 뺐다
    a, b = RULE[kind]
    N = r.randint(8, 30)
    ans = a * N + b
    assert len(segs_of(kind, N)) == ans
    full = {"사각형": 4, "삼각형": 3, "육각형": 6}[kind]
    ch, an = mcp(r, ans, [full * N, a * N, a * N + b + a, (a + 1) * N, full * N - 1], lo=0)
    return dict(type="mc", prompt="다음 그림과 같이 막대로 %s을 이어 만들고 있습니다. 같은 규칙으로 %s을 %d개 만들 때 필요한 막대는 몇 개입니까?" % (kind, kind, N),
                figure=pattern_svg(kind), choices=ch, answer=an,
                why="%s이 1개씩 늘 때 막대는 %d개씩 늘어난다: (%s의 수) × %d + %d = %d × %d + %d = %d (개)." % (kind, a, kind, a, b, N, a, b, ans), topic="도형의 배열과 대응", level="중")


def q5(r):
    # 15번(서술형)이 탁자·의자 소재라서, 5번은 같은 표가 겹치지 않게 저금 소재로 한다(2라운드 교차 검토).
    a = r.choice([500, 1000, 1500, 2000])              # 매주 저금하는 돈
    b = r.choice([1000, 2000, 3000, 5000])             # 처음부터 있던 돈
    N = r.randint(8, 20)
    xs = [1, 2, 3, 4]; ys = [a * x + b for x in xs]
    ans = a * N + b
    ch, an = mcp(r, ans, [ys[0] * N, a * N, ans + a, ans - a, ans + b], lo=0, step=a, fmt=lambda v: "%d원" % v)
    return dict(type="mc", prompt="돈이 조금 들어 있는 저금통에 매주 같은 금액씩 저금하고 있습니다. 저금한 주 수와 저금통에 있는 돈 사이의 대응 관계가 다음 표와 같을 때, %d주 동안 저금하면 저금통에 있는 돈은 얼마가 됩니까?" % N,
                table=tbl("저금한 주 수(주)", "저금통의 돈(원)", xs, ys), choices=ch, answer=an,
                why="1주마다 %d원씩 늘어나고 처음에 %d원이 있었다: (저금통의 돈) = (주 수) × %d + %d. %d × %d + %d = %d (원)." % (a, b, a, b, N, a, b, ans), topic="생활 속 대응 관계", level="중")


def q6(r):
    a, b = r.randint(2, 6), r.randint(1, 9)
    if r.random() < .4:
        b = -r.randint(1, a - 1) if a > 1 else 1
    xs = [1, 2, 3, 4] if b > 0 else [2, 3, 4, 5]
    ys = [a * x + b for x in xs]
    n = r.randint(9, 30)
    T = a * n + b
    ch, an = mcp(r, n, [T // a, (T + b) // a if (T + b) % a == 0 else n + 1, n - 1, T - b, n + 2], lo=0)
    return dict(type="mc", prompt="○와 △ 사이의 대응 관계를 나타낸 표입니다. △가 %d일 때 ○는 얼마입니까?" % T, table=tbl("○", "△", xs, ys), choices=ch, answer=an,
                why="%s이므로 ○ × %d %s %d = %d, ○ = %d." % (rule_txt(a, b), a, "+" if b > 0 else "−", abs(b), T, n), topic="대응 관계를 식으로 나타내기", level="중")


def q7(r):
    while True:
        d = r.choice([-3, -2, -1, 1, 2, 3, 4, 5, 6, 7])
        X = r.randint(13, 21)
        Y = X + d
        if 13 <= Y <= 23 and Y != 12:
            break
    xs = [9, 10, 11]
    ys = [x + d for x in xs]
    if any(y < 1 or y > 23 or y == 12 for y in ys):
        xs = [13, 14, 15]; ys = [x + d for x in xs]
    assert all(1 <= y <= 23 and y != 12 for y in ys)
    wrong = [X - d, Y + 1, Y - 1, X, X + 2 * d, Y + 2, Y - 2, Y + 3, Y - 3]
    wrong = [w for w in dict.fromkeys(wrong) if 1 <= w <= 23 and w != 12 and w != Y]
    assert len(wrong) >= 4
    ch, an = mc(r, Y, wrong, fmt=hm, lo=0, hi=23)
    return dict(type="mc", prompt="서울의 시각과 ㉮ 도시의 시각 사이의 대응 관계를 나타낸 표입니다. 서울이 %s일 때 ㉮ 도시는 몇 시입니까?" % hm(X),
                table={"head": ["서울의 시각"] + [hm(x) for x in xs], "rows": [["㉮ 도시의 시각"] + [hm(y) for y in ys]]}, choices=ch, answer=an,
                why="㉮ 도시의 시각은 서울보다 %d시간 %s. %s → %s." % (abs(d), "빠르다" if d > 0 else "느리다", hm(X), hm(Y)), topic="생활 속 대응 관계", level="중")


def q8(r):
    P = r.randint(5, 15); m = r.randint(3, 9)
    obj = r.choice(["통나무를", "긴 철근을", "긴 나무 막대를"])
    ans = (P - 1) * m
    ch, an = mcp(r, ans, [P * m, (P + 1) * m, ans + 1, P + m, (P - 2) * m], lo=0)
    return dict(type="mc", prompt="%s 한 번 자르는 데 %d분이 걸립니다. 쉬지 않고 잘라서 %d도막을 만들려면 모두 몇 분이 걸립니까?" % (obj, m, P), choices=ch, answer=an,
                why="도막의 수 = 자른 횟수 + 1이므로 %d번 자른다: %d × %d = %d (분)." % (P - 1, P - 1, m, ans), topic="자른 횟수와 도막의 수", level="중")


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q9(r):
    a, b = r.randint(2, 6), r.randint(1, 8)
    f = lambda x: a * x + b
    xs = [1, 2, 3, 4]
    ys = [f(x) for x in xs]
    pool = []
    X = r.randint(7, 15)
    pool.append(("○가 %d일 때 △는 %d입니다." % (X, f(X)), True))
    pool.append(("○가 %d일 때 △는 %d입니다." % (X, a * (X + b)), a * (X + b) == f(X)))
    pool.append(("○가 1씩 커지면 △는 %d씩 커집니다." % a, True))
    pool.append(("○가 1씩 커지면 △는 %d씩 커집니다." % (a + b), a + b == a))
    pool.append(("두 양 사이의 대응 관계를 식으로 나타내면 %s입니다." % rule_txt(a, b), True))
    pool.append(("두 양 사이의 대응 관계를 식으로 나타내면 △ = ○ + %d입니다." % (ys[0] - 1), all(y == x + ys[0] - 1 for x, y in zip(xs, ys))))
    Y = f(r.randint(8, 16))
    pool.append(("△가 %d일 때 ○는 %d입니다." % (Y, (Y - b) // a), True))
    pool.append(("△가 %d일 때 ○는 %d입니다." % (Y, Y // a + (1 if Y % a == 0 else 0)), Y // a + (1 if Y % a == 0 else 0) == (Y - b) // a))
    # 같은 종류(0·1, 2·3, 4·5, 6·7) 중 하나씩, 세 종류 고르기
    grp = r.sample([0, 1, 2, 3], 3)
    lines, truth = [], []
    for gi in grp:
        s, t = pool[2 * gi + r.randrange(2)]
        lines.append(s); truth.append(t)
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    if not key:
        return q9(r)
    others = [s for s in SETS if s != key]; r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="○와 △ 사이의 대응 관계를 나타낸 표입니다. 옳은 것을 <보기>에서 모두 고른 것은?", table=tbl("○", "△", xs, ys),
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]}, choices=opts, answer=str(opts.index(key) + 1),
                why="대응 관계는 %s. 각 문장에 대입하여 확인한다." % rule_txt(a, b), topic="대응 관계의 이해", level="상")


def q10(r):
    s = r.randint(2, 9); n = r.randint(6, 25)
    P = 2 * s * (n + 1)
    sols = [m for m in range(1, 200) if 2 * s * (m + 1) == P]
    assert sols == [n]
    ch, an = mcp(r, n, [P // (4 * s) if P % (4 * s) == 0 else n + 2, P // (2 * s), n + 1, n - 1, P // s - 2], lo=0)
    return dict(type="mc", prompt="한 변이 %d cm인 정사각형을 다음 그림과 같이 한 줄로 겹치지 않게 이어 붙여 직사각형을 만들고 있습니다. 만든 직사각형의 둘레가 %d cm일 때, 이어 붙인 정사각형은 몇 개입니까?" % (s, P),
                figure=pattern_svg("사각형", 3, sc=17), choices=ch, answer=an,
                why="정사각형이 ○개이면 둘레는 (○ × %d + %d) × 2 = (○ + 1) × %d. (○ + 1) × %d = %d, ○ = %d." % (s, s, 2 * s, 2 * s, P, n), topic="도형의 배열과 대응", level="상")


def q11(r):
    kind = r.choice([k for k in ["육각형", "삼각형"] if k != _K4])   # 4번(막대)·10번(정사각형 그림)과 다른 모양
    a, b = RULE[kind]
    n = r.randint(10, 40)
    M = a * n + b
    assert len(segs_of(kind, n)) == M
    full = {"사각형": 4, "삼각형": 3, "육각형": 6}[kind]
    ch, an = mcp(r, n, [M // full if M % full == 0 else n + 1, M // a, n + 1, n - 1, (M + b) // a if (M + b) % a == 0 else n + 2], lo=0)
    return dict(type="mc", prompt="다음 그림과 같이 막대로 %s을 이어 만들고 있습니다. 막대 %d개를 모두 사용하여 같은 규칙으로 만들면 %s은 몇 개가 됩니까?" % (kind, M, kind),
                figure=pattern_svg(kind), choices=ch, answer=an,
                why="(막대의 수) = (%s의 수) × %d + %d. ○ × %d + %d = %d이므로 ○ = %d." % (kind, a, b, a, b, M, n), topic="도형의 배열과 대응", level="상")


def q12(r):
    while True:
        a = r.randint(3, 9); c = r.randint(1, a - 1); t = r.randint(4, 15)
        b = (a - c) * t
        if 6 <= b <= 80:
            break
    kind = r.choice(["분", "양"])
    ans = t if kind == "분" else a * t
    assert a * t == b + c * t
    q = "몇 분 후에 두 물통의 물의 양이 같아집니까?" if kind == "분" else "두 물통의 물의 양이 처음으로 같아질 때 물통 하나에 든 물은 몇 L입니까?"
    wrong = [b // a if b % a == 0 else t + 1, b // c if b % c == 0 else t + 2, t + 1, t - 1, b] if kind == "분" else [b, c * t, a * (t + 1), b + a * t, ans - a]
    ch, an = mcp(r, ans, wrong, lo=0, fmt=(lambda v: "%d분 후" % v) if kind == "분" else (lambda v: "%d L" % v))
    return dict(type="mc", prompt="빈 물통 ㉮에는 1분에 %d L씩, 물이 %d L 들어 있는 물통 ㉯에는 1분에 %d L씩 동시에 물을 넣기 시작했습니다. %s" % (a, b, c, q), choices=ch, answer=an,
                why="○분 후 ㉮: ○ × %d, ㉯: %d + ○ × %d. 1분마다 차이가 %d L씩 줄어 %d ÷ %d = %d분 후 같아진다(그때 %d L)." % (a, b, c, a - c, b, a - c, t, a * t),
                topic="두 양의 대응 관계 비교", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    a, b = r.randint(3, 9), r.randint(2, 15)
    n = r.randint(11, 40)
    T = a * n + b
    xs = [1, 2, 3, 4]
    return dict(type="short", prompt="○와 △ 사이의 대응 관계를 나타낸 표입니다. △가 %d일 때 ○는 얼마인지 구하시오." % T, table=tbl("○", "△", xs, [a * x + b for x in xs]),
                answer=str(n), accept=[str(n)], why="%s이므로 ○ × %d + %d = %d, ○ = %d." % (rule_txt(a, b), a, b, T, n), topic="대응 관계를 식으로 나타내기", level="중")


def s14(r):
    """색 테이프를 겹쳐 이어 붙이기 — 4·11번(막대 배열)과 겹치지 않는 유형"""
    L = r.choice([10, 12, 15, 18, 20, 24, 25, 30]); c = r.randint(2, 5); n = r.randint(12, 40)
    d = L - c
    T = d * n + c
    # 검산: 한 장씩 실제로 이어 붙여 본다
    tot, cnt = L, 1
    while tot < T:
        tot += L - c; cnt += 1
    assert tot == T and cnt == n and T == n * L - (n - 1) * c
    return dict(type="essay", prompt="길이가 %d cm인 색 테이프를 %d cm씩 겹치게 한 줄로 이어 붙이고 있습니다. 이어 붙인 전체 길이가 %d cm가 되었다면 색 테이프를 몇 장 이어 붙인 것인지 구하시오.%s" % (L, c, T, ESS),
                answer="%d장" % n, h=40,
                model="색 테이프가 1장일 때 %d cm, 2장일 때 %d cm, 3장일 때 %d cm로 1장 늘 때마다 %d − %d = %d (cm)씩 늘어난다. 색 테이프의 수를 ○, 전체 길이를 △ cm라 하면 △ = ○ × %d + %d. ○ × %d + %d = %d, ○ × %d = %d, ○ = %d (장)." % (L, 2 * L - c, 3 * L - 2 * c, L, c, d, d, c, d, c, T, d, T - c, n),
                keyPoints=["1장 늘 때 %d cm씩 늘어남" % d, "△ = ○ × %d + %d" % (d, c), "%d장" % n],
                rubric=[{"text": "색 테이프가 1장 늘 때 전체 길이가 %d cm씩 늘어남(또는 겹친 곳이 (장수 − 1)군데임)을 찾음 — 표나 그림으로 찾아도 인정" % d, "points": 3},
                        {"text": "대응 관계를 식 △ = ○ × %d + %d (또는 %d × ○ − %d × (○ − 1) 등 같은 뜻의 식)으로 나타내거나 %d cm가 될 때까지 바르게 계산함" % (d, c, L, c, T), "points": 3},
                        {"text": "답 %d장" % n, "points": 2}],
                topic="겹쳐 이어 붙이기와 대응", level="중상")


def s15(r):
    a, b = r.choice([(2, 2), (4, 2), (2, 4), (3, 2), (6, 2)])
    N = r.randint(9, 25)
    C = a * N + b
    xs = [1, 2, 3, 4]
    return dict(type="essay", prompt="탁자를 한 줄로 이어 붙이고 둘레에 의자를 놓았습니다. 탁자의 수와 의자의 수 사이의 대응 관계는 다음 표와 같습니다. 다음 물음에 답하시오.%s\n"
                "(1) 탁자의 수를 ○, 의자의 수를 △라 할 때, ○와 △ 사이의 대응 관계를 식으로 나타내시오.\n(2) 의자를 %d개 놓으려면 탁자를 몇 개 이어 붙여야 합니까?" % (ESS, C),
                table=tbl("탁자의 수(개)", "의자의 수(개)", xs, [a * x + b for x in xs]), answer="(1) △ = ○ × %d + %d (2) %d개" % (a, b, N), h=50,
                model="(1) 탁자가 1개 늘 때 의자는 %d개씩 늘고, 탁자가 1개일 때 %d개이므로 △ = ○ × %d + %d. (2) ○ × %d + %d = %d, ○ × %d = %d, ○ = %d (개)." % (a, a + b, a, b, a, b, C, a, C - b, N),
                keyPoints=["(1) △ = ○ × %d + %d" % (a, b), "○ × %d + %d = %d" % (a, b, C), "(2) %d개" % N],
                rubric=[{"text": "탁자가 1개 늘 때 의자가 %d개씩 늘어남을 찾음" % a, "points": 2}, {"text": "(1) △ = ○ × %d + %d (같은 뜻의 식 인정)" % (a, b), "points": 3},
                        {"text": "○ × %d + %d = %d 에 대입함" % (a, b, C), "points": 2}, {"text": "(2) %d개" % N, "points": 3}],
                topic="생활 속 대응 관계", level="상")


def s16(r):
    s = r.randint(2, 9); N1 = r.choice([10, 12, 15, 20]); n2 = r.choice([x for x in range(14, 41) if x != N1])
    P1, P2 = (N1 + 2) * s, (n2 + 2) * s
    assert strip_perim(N1) == N1 + 2 and strip_perim(n2) == n2 + 2
    return dict(type="essay", prompt="한 변이 %d cm인 정삼각형을 다음 그림과 같이 한 줄로 이어 붙이고 있습니다. 다음 물음에 답하시오.%s\n"
                "(1) 정삼각형의 수를 ○, 만든 도형의 둘레를 △ cm라 할 때, ○와 △ 사이의 대응 관계를 식으로 나타내고, 정삼각형을 %d개 이어 붙였을 때의 둘레를 구하시오.\n"
                "(2) 만든 도형의 둘레가 %d cm일 때, 이어 붙인 정삼각형은 몇 개입니까?" % (s, ESS, N1, P2),
                figure=strip_svg(4, 20), answer="(1) △ = (○ + 2) × %d, %d cm (2) %d개" % (s, P1, n2), h=60,
                model=("(1) 정삼각형이 1개일 때 둘레의 변은 3개, 2개일 때 4개, 3개일 때 5개로 (○ + 2)개이다. 따라서 △ = (○ + 2) × %d. ○ = %d이면 △ = (%d + 2) × %d = %d (cm).\n"
                       "(2) (○ + 2) × %d = %d, ○ + 2 = %d, ○ = %d (개).") % (s, N1, N1, s, P1, s, P2, P2 // s, n2),
                keyPoints=["둘레의 변은 (○ + 2)개", "△ = (○ + 2) × %d" % s, "(1) %d cm" % P1, "(2) %d개" % n2],
                rubric=[{"text": "둘레를 이루는 변의 수가 (정삼각형의 수 + 2)개임을 찾음", "points": 3},
                        {"text": "△ = (○ + 2) × %d (또는 △ = ○ × %d + %d)로 나타냄" % (s, s, 2 * s), "points": 3}, {"text": "(1) 둘레 %d cm" % P1, "points": 2},
                        {"text": "(○ + 2) × %d = %d 의 식을 세움" % (s, P2), "points": 3}, {"text": "(2) %d개" % n2, "points": 3}],
                topic="도형의 배열과 대응", level="최상")


# ---- 정답 번호 쏠림 막기 (2라운드 교차 검토에서 넣음; common.py 는 그대로) ----
# ① 수 보기: 오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 정답이 ①~⑤ 어디에나 놓일 수 있게 한다(앞의 실수 유형 오답이 먼저 쓰인다).
# ② 문항을 다시 뽑아(같은 r) 단원 전체에서 ①~⑤ 가 고르게 나오게 한다.
_mc_common = mc


def mc(r, ans, wrong, **kw):
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0]
    return _mc_common(r, ans, wrong, **kw)


mc = _mc_common   # 이 단원은 mcp()가 이미 양쪽 오답을 채우고, 7번(시각)은 12시를 보기로 쓸 수 없어 보태지 않는다
_POS = [0] * 5


def _even(f):
    def g(r):
        for _try in range(200):
            it = f(r)
            if it.get("type") != "mc":
                return it
            a = int(it["answer"]) - 1
            if _POS[a] <= min(_POS) + 1:
                break
        _POS[a] += 1
        return it
    g.__name__ = f.__name__
    return g


if __name__ == "__main__":
    run(META, [_even(f) for f in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]])
