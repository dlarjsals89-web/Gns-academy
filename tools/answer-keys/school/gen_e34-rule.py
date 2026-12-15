#!/usr/bin/env python3
"""초4-11 규칙 찾기 — ③ 응용·심화 학교 시험형 20회분.
수 배열·수 배열표, 도형 배열, 계산식 배열, 등호(=)가 있는 식, 달력과 생활 속 규칙.
수열·도형 개수는 규칙 함수로 만들고, 계산식은 직접 계산(eval 없이 파이썬 정수)으로 참인지 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re


# ---- 정답 번호가 ③에 몰리지 않게 (common.mc 는 정답보다 작은/큰 오답 후보가 모자라면 자리를 가운데로 당긴다) ----
_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다. 앞의 후보(실수 유형 오답)가 먼저 쓰이고, 모자랄 때만 쓰인다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    return _mc_common(r, ans, wrong, **kw)

META = dict(unit="e34-rule", tag="초4-11", title="규칙 찾기", grade="초4")
ORD = ["첫째", "둘째", "셋째", "넷째", "다섯째", "여섯째", "일곱째", "여덟째", "아홉째", "열째", "열한째", "열두째"]
DAYS = "일월화수목금토"


def J(x, pair):
    t = str(x)
    a, b = pair.split("/")
    c = t[-1]
    if "가" <= c <= "힣":
        jong = (ord(c) - 0xAC00) % 28
        bat, rieul = jong != 0, jong == 8
    else:
        n = int(re.sub(r"[^0-9]", "", t) or 0)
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


# ---- 도형 배열 (n째 모양의 칸 수) ----
SHAPES = {
    "square": (lambda n: n * n, lambda n: [(x, y) for x in range(n) for y in range(n)]),
    "L": (lambda n: 2 * n - 1, lambda n: [(0, y) for y in range(n)] + [(x, n - 1) for x in range(1, n)]),
    "stair": (lambda n: n * (n + 1) // 2, lambda n: [(x, y) for y in range(n) for x in range(y + 1)]),
    "rect": (lambda n: n * (n + 1), lambda n: [(x, y) for x in range(n + 1) for y in range(n)]),
    "cross": (lambda n: 4 * n - 3, lambda n: [(n - 1, n - 1)] + [p for k in range(1, n) for p in ((n - 1 + k, n - 1), (n - 1 - k, n - 1), (n - 1, n - 1 + k), (n - 1, n - 1 - k))]),
}


def shapes_svg(kind, upto=4):
    cells = SHAPES[kind][1]
    c = 7 if kind == "cross" else 8
    x0, out = 4, []
    H = 0
    boxes = []
    for n in range(1, upto + 1):
        pts = cells(n)
        assert len(pts) == SHAPES[kind][0](n) and len(set(pts)) == len(pts)
        w = (max(p[0] for p in pts) + 1) * c
        h = (max(p[1] for p in pts) + 1) * c
        slot = max(w, 26)                       # 작은 모양도 '첫째' 글자가 잘리지 않게 자리 폭을 확보
        boxes.append((x0 + (slot - w) // 2, pts, w, h, n))
        x0 += slot + 18
        H = max(H, h)
    svg = []
    for x, pts, w, h, n in boxes:
        for px, py in pts:
            svg.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#ddd" stroke="#000" stroke-width="1"/>' % (x + px * c, 4 + H - h + py * c, c, c))
        svg.append('<text x="%d" y="%d" font-size="11" text-anchor="middle">%s</text>' % (x + w / 2, H + 18, ORD[n - 1]))
    W = x0
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H + 22, W, H + 22, "".join(svg))


def sticks_svg(kind, upto=3):
    s, x0, out = 16, 4, []
    for n in range(1, upto + 1):
        if kind == "sq":
            for i in range(n + 1):
                out.append('<line x1="%d" y1="4" x2="%d" y2="%d"/>' % (x0 + i * s, x0 + i * s, 4 + s))
            out.append('<line x1="%d" y1="4" x2="%d" y2="4"/><line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (x0, x0 + n * s, x0, 4 + s, x0 + n * s, 4 + s))
            w = n * s
        else:   # 삼각형을 위아래 번갈아 이어 붙임
            pts = [(x0 + i * s / 2, 4 + s if i % 2 == 0 else 4) for i in range(n + 2)]
            for i in range(n + 1):
                out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d"/>' % (pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]))
            bot = [p for p in pts if p[1] == 4 + s]
            top = [p for p in pts if p[1] == 4]
            if len(bot) > 1:
                out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d"/>' % (bot[0][0], 4 + s, bot[-1][0], 4 + s))
            if len(top) > 1:
                out.append('<line x1="%.1f" y1="4" x2="%.1f" y2="4"/>' % (top[0][0], top[-1][0]))
            w = (n + 1) * s / 2
        out.append('<text x="%.1f" y="%d" font-size="11" text-anchor="middle" stroke="none">%s</text>' % (x0 + w / 2, s + 20, ORD[n - 1]))
        x0 += w + 20
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><g stroke="#000" stroke-width="1.5">%s</g></svg>' % (x0, s + 24, x0, s + 24, "".join(out))


def sticks(kind, n):
    return 3 * n + 1 if kind == "sq" else 2 * n + 1


# ------------------------------------------------------------------ 선택형
def q1(r):
    s = r.randint(1, 8) * 1000 + r.randint(0, 9) * 100 + r.randint(0, 9) * 10 + r.randint(0, 9)
    while True:
        d = r.choice([10, 100, 1000, -10, -100, 110, 101, -1000, -110])
        seq = [s + d * i for i in range(6)]
        if 1000 <= min(seq) and max(seq) <= 9999:        # 음수·다섯 자리 수가 나오지 않게
            break
    k = r.randint(2, 4)
    ans = seq[k]
    show = ", ".join("□" if i == k else str(v) for i, v in enumerate(seq))
    wrong = [ans + 10, ans - 10, ans + 100, ans - 100, seq[k - 1] + 2 * d]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="규칙에 따라 수를 늘어놓았습니다. □ 안에 알맞은 수는 얼마입니까?\n%s" % show, choices=ch, answer=a,
                why="%d씩 %s지는 규칙이므로 □ = %d." % (abs(d), "커" if d > 0 else "작아", ans), topic="수의 배열에서 규칙 찾기", level="하")


def q2(r):
    s = r.randint(1, 6) * 1000 + r.randint(0, 5) * 100 + r.randint(0, 5) * 10 + r.randint(0, 9)
    dx, dy = r.choice([(10, 100), (100, 10), (1, 100), (100, 1000), (10, 1000), (1, 10)])
    R, C = 4, 5
    tbl = [[s + dx * c + dy * rr for c in range(C)] for rr in range(R)]
    ri, ci = r.randint(1, R - 1), r.randint(1, C - 1)
    ans = tbl[ri][ci]
    rows = [[("★" if (i, j) == (ri, ci) else ("" if (i + j) % 3 == 2 and i > 0 and j > 0 else str(tbl[i][j]))) for j in range(C)] for i in range(1, R)]
    wrong = [ans + dx, ans - dx, ans + dy, ans - dy, ans + dx + dy]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="수 배열표의 규칙에 따라 ★에 알맞은 수는 얼마입니까?", table={"head": [str(v) for v in tbl[0]], "rows": rows},
                choices=ch, answer=a, why="오른쪽으로 %d씩, 아래로 %d씩 커집니다. ★ = %d." % (dx, dy, ans), topic="수 배열표", level="하")


def q3(r):
    k = r.choice([2, 3, 4, 5])
    a = r.randint(1, 7) if k > 2 else r.randint(3, 15)
    seq = [a * k ** i for i in range(6)]
    while seq[-1] > 99999:
        seq.pop()
    n = len(seq)
    show = ", ".join(map(str, seq[:4])) + ", □"
    ans = seq[4] if n > 4 else a * k ** 4
    wrong = [seq[3] + (seq[3] - seq[2]), seq[3] * (k + 1), seq[3] * (k - 1) if k > 2 else seq[3] + a, ans + seq[3], seq[3] + k]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="규칙에 따라 수를 늘어놓았습니다. □ 안에 알맞은 수는 얼마입니까?\n%s" % show, choices=ch, answer=an,
                why="앞의 수에 %s 곱하는 규칙이므로 %d × %d = %d." % (J(k, "을/를"), seq[3], k, ans), topic="곱하는 규칙", level="하")


def q4(r):
    kind = r.choice(["+", "−", "×"])
    if kind == "+":
        while True:
            a, b = r.randint(21, 79), r.randint(12, 49)
            c = (a // 10 + r.choice([1, 2, -1])) * 10
            ans = a + b - c
            if ans >= 2 and ans != b and c != b:           # □가 0·음수이거나 자리만 바꾼 식이 되지 않게
                break
        expr = "%d + %d = %d + □" % (a, b, c)
        wrong = [a + b + c - 2 * c + 2 * (a - c), c - a + b if c - a + b > 0 else ans + 10, a + b, ans + 2 * (c - a) if ans + 2 * (c - a) > 0 else ans + 1, ans + 1]
    elif kind == "−":
        a, b = r.randint(45, 99), r.randint(12, 39)
        c = a + r.choice([2, 3, 5, 10, -2, -5])
        ans = c - (a - b)
        expr = "%d − %d = %d − □" % (a, b, c)
        wrong = [b - (c - a), a - b, ans + 2 * (a - c) if ans + 2 * (a - c) > 0 else ans + 2, ans + 1, ans - 1]
    else:
        a, b = r.choice([(4, 6), (8, 6), (6, 4), (3, 8), (9, 4), (12, 3), (16, 2), (6, 9)])
        c = r.choice([x for x in (2, 3, 4, 6, 8, 12) if (a * b) % x == 0 and x not in (a, b)])
        ans = a * b // c
        expr = "%d × %d = %d × □" % (a, b, c)
        wrong = [a * b - c, b, a * b, ans + c, ans - 1]
    ch, an = mc(r, ans, [w for w in wrong if w > 0], lo=0)
    return dict(type="mc", prompt="□ 안에 알맞은 수는 얼마입니까?\n%s" % expr, choices=ch, answer=an,
                why="등호의 양쪽 값이 같아야 하므로 □ = %d." % ans, topic="등호가 있는 식", level="하")


STATE = {}        # 5번과 13번이 같은 모양이 되지 않게 기억


def q5(r):
    kind = r.choice(list(SHAPES))
    STATE["q5"] = kind
    k = r.randint(6, 9)
    f = SHAPES[kind][0]
    ans = f(k)
    wrong = [f(k - 1), f(k + 1), ans + 1, ans - 1, f(4) * 2]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="규칙에 따라 사각형을 늘어놓았습니다. %s 모양에 놓일 사각형은 몇 개입니까?" % ORD[k - 1], figure=shapes_svg(kind),
                choices=[c + "개" for c in ch], answer=a, why="사각형 수: %s, … → %s는 %d개." % (", ".join(str(f(n)) for n in range(1, 5)), ORD[k - 1], ans),
                topic="도형의 배열에서 규칙 찾기", level="중")


def eq_family(r):
    fam = r.choice(["nine", "ones", "rep", "nn", "rep2"])
    if fam == "nine":         # 1×9+2=11, 12×9+3=111
        def e(n):
            a = int("".join(str(i) for i in range(1, n + 1)))
            v = a * 9 + n + 1
            return "%d × 9 + %d = %d" % (a, n + 1, v), v
        nmax = 6
    elif fam == "ones":       # 11×11=121
        def e(n):
            a = int("1" * (n + 1))
            return "%d × %d = %d" % (a, a, a * a), a * a
        nmax = 5
    elif fam == "rep":        # 101×11=1111, 101×22=2222
        b = r.choice([101, 1001])
        def e(n):
            return "%d × %d = %d" % (b, 11 * n, b * 11 * n), b * 11 * n
        nmax = 8
    elif fam == "nn":         # 9×9=81, 99×99=9801
        def e(n):
            a = int("9" * n)
            return "%d × %d = %d" % (a, a, a * a), a * a
        nmax = 5
    elif fam == "rep2":       # 37×3=111, 37×6=222
        def e(n):
            return "37 × %d = %d" % (3 * n, 37 * 3 * n), 37 * 3 * n
        nmax = 9
    elif fam == "odd":        # 1+3=4, 1+3+5=9
        def e(n):
            terms = [2 * i + 1 for i in range(n + 1)]
            return " + ".join(map(str, terms)) + " = %d" % sum(terms), sum(terms)
        nmax = 6
    else:                     # 1+2+1=4, 1+2+3+2+1=9
        def e(n):
            m = n + 1
            terms = list(range(1, m + 1)) + list(range(m - 1, 0, -1))
            return " + ".join(map(str, terms)) + " = %d" % sum(terms), sum(terms)
        nmax = 5
    return fam, e, nmax


def q6(r):
    fam, e, nmax = eq_family(r)
    k = r.randint(4, nmax)
    shown = [e(n)[0] for n in range(1, 4)]
    eq, val = e(k)
    lhs = eq.rsplit(" = ", 1)[0]
    wrong = ["%s = %d" % (lhs, val + d) for d in (1, -1, 10, -10, 100)]
    wrong += ["%s = %d" % (e(k - 1)[0].rsplit(" = ", 1)[0], val)]
    ch, a = shuf(r, eq, [wrong[5], wrong[0], wrong[2], wrong[1]])
    return dict(type="mc", prompt="계산식의 배열에서 규칙을 찾아 %s 계산식으로 알맞은 것은 어느 것입니까?" % ORD[k - 1], box={"title": "계산식", "lines": shown + ["⋮"]},
                choices=ch, answer=a, why="규칙에 따라 %s 계산식은 %s." % (ORD[k - 1], eq), topic="계산식의 배열", level="중")


def seq_family(r):
    fam = r.choice(["incdiff", "x2p1", "alt", "fib"])
    if fam == "incdiff":
        a, d0, dd = r.randint(1, 9), r.randint(1, 4), r.choice([1, 2])
        seq = [a]
        for i in range(8):
            seq.append(seq[-1] + d0 + dd * i)
        rule = "더하는 수가 %d씩 커지는 규칙" % dd
    elif fam == "x2p1":
        a, m, p = r.randint(1, 4), r.choice([2, 3]), r.choice([1, -1, 2])
        seq = [a + 2]
        for i in range(8):
            seq.append(seq[-1] * m + p)
        rule = "앞의 수에 %s 곱하고 %s %s 규칙" % (J(m, "을/를"), J(abs(p), "을/를"), "더하는" if p > 0 else "빼는")
    elif fam == "alt":
        a, u, v = r.randint(10, 40), r.randint(5, 15), r.randint(2, 8)
        seq = [a]
        for i in range(8):
            seq.append(seq[-1] + (u if i % 2 == 0 else -v))
        rule = "%s 더하고 %s 빼는 것을 번갈아 하는 규칙" % (J(u, "을/를"), J(v, "을/를"))
    else:
        a, b = r.randint(1, 4), r.randint(2, 6)
        seq = [a, b]
        for i in range(7):
            seq.append(seq[-1] + seq[-2])
        rule = "앞의 두 수를 더하는 규칙"
    return fam, seq, rule


def q7(r):
    fam, seq, rule = seq_family(r)
    while seq[6] > 9999:
        fam, seq, rule = seq_family(r)
    ans = seq[6]
    lin = seq[4] + 2 * (seq[4] - seq[3])
    wrong = [lin, seq[5], ans + 1, ans - 1, ans + (seq[5] - seq[4])]
    ch, a = mc(r, ans, [w for w in wrong if w > 0], lo=0)
    return dict(type="mc", prompt="규칙에 따라 수를 늘어놓았습니다. 일곱째에 올 수는 얼마입니까?\n%s, …" % ", ".join(map(str, seq[:5])), choices=ch, answer=a,
                why="%s: 여섯째 %d, 일곱째 %d." % (rule, seq[5], seq[6]), topic="수의 배열에서 규칙 찾기", level="중")


def q8(r):
    month = r.choice([1, 3, 5, 7, 8, 10, 12, 4, 6, 9, 11])
    last = 30 if month in (4, 6, 9, 11) else 31
    d0 = r.randint(1, 9)
    w0 = r.randint(0, 6)
    tw = r.randint(0, 6)
    k = r.choice([3, 4, 5])
    # tw 요일인 첫 날짜
    first = [dd for dd in range(1, 8) if (w0 + dd - d0) % 7 == tw][0]
    ans = first + 7 * (k - 1)
    if ans > last:
        return q8(r)
    wrong = [ans - 7, ans + 7 if ans + 7 <= last else ans - 14, ans + 1, ans - 1, ans + 2]
    ch, a = mc(r, ans, [w for w in wrong if 1 <= w <= last], lo=0, hi=last)
    return dict(type="mc", prompt="어느 해 %d월 %d일은 %s요일입니다. 이 달의 %s %s요일은 며칠입니까?" % (month, d0, DAYS[w0], ORD[k - 1], DAYS[tw]),
                choices=[c + "일" for c in ch], answer=a, why="같은 요일은 7일마다 돌아옵니다. 첫째 %s요일은 %d일이므로 %s는 %d + 7 × %d = %d일." % (DAYS[tw], first, ORD[k - 1], first, k - 1, ans),
                topic="달력에서 규칙 찾기", level="중")


def q9(r):
    s = r.randint(1, 3) * 1000 + r.randint(0, 9) * 100 + r.randint(0, 9) * 10 + r.randint(0, 9)
    dx, dy = r.choice([(10, 100), (100, 10), (5, 100), (20, 200), (1, 50), (100, 1000)])
    R, C = 3, 4
    tbl = [[s + dx * c + dy * rr for c in range(C)] for rr in range(R)]
    tr, tc = r.randint(5, 8), r.randint(5, 8)
    ans = s + dx * (tc - 1) + dy * (tr - 1)
    wrong = [s + dx * tc + dy * tr, s + dx * (tr - 1) + dy * (tc - 1), ans + dx, ans - dy, s + (dx + dy) * (tr - 1)]
    ch, a = mc(r, ans, [w for w in wrong if w > 0], lo=0)
    return dict(type="mc", prompt="수 배열표의 일부입니다. 같은 규칙으로 수 배열표를 계속 만들 때, 위에서 %s 줄, 왼쪽에서 %s 칸에 들어갈 수는 얼마입니까?" % (ORD[tr - 1], ORD[tc - 1]),
                table={"head": [str(v) for v in tbl[0]], "rows": [[str(v) for v in row] for row in tbl[1:]]}, choices=ch, answer=a,
                why="오른쪽으로 %d씩, 아래로 %d씩 커지므로 %d + %d × %d + %d × %d = %d." % (dx, dy, s, dx, tc - 1, dy, tr - 1, ans), topic="수 배열표의 규칙", level="상")


def border_svg(kind, upto=3):
    """색칠한 사각형을 흰 사각형이 한 겹 둘러싼 모양 — kind 'sq': 안쪽 n×n, 'row': 안쪽 1×n"""
    c, x0, out, boxes, H = 8, 4, [], [], 0
    for n in range(1, upto + 1):
        w, h = n + 2, (n + 2 if kind == "sq" else 3)
        boxes.append((x0, w, h, n)); x0 += w * c + 20; H = max(H, h * c)
    for x, w, h, n in boxes:
        for i in range(w):
            for j in range(h):
                inner = 1 <= i <= w - 2 and 1 <= j <= h - 2
                out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" stroke="#000" stroke-width="1"/>' % (x + i * c, 4 + H - h * c + j * c, c, c, "#888" if inner else "#fff"))
        out.append('<text x="%d" y="%d" font-size="11" text-anchor="middle">%s</text>' % (x + w * c / 2, H + 18, ORD[n - 1]))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (x0, H + 22, x0, H + 22, "".join(out))


def border_counts(kind, n):
    """(색칠한 사각형 수, 흰 사각형 수) — 칸을 하나하나 세어 확인"""
    w, h = n + 2, (n + 2 if kind == "sq" else 3)
    inner = sum(1 for i in range(w) for j in range(h) if 1 <= i <= w - 2 and 1 <= j <= h - 2)
    return inner, w * h - inner


def q10(r):
    """색칠한 사각형과 흰 사각형, 두 가지 규칙을 함께 보는 문제 (15번 성냥개비와 다른 유형)"""
    kind = r.choice(["sq", "sq", "row"])
    if kind == "sq":
        k = r.randint(6, 10)
        ink, wh = border_counts(kind, k)
        assert ink == k * k and wh == 4 * k + 4
        ask = r.choice(["흰", "차"])
        if ask == "흰":
            ans = wh
            q = "%s 모양에서 흰 사각형은 몇 개입니까?" % ORD[k - 1]
            why = "흰 사각형은 8개, 12개, 16개, …로 4개씩 늘어난다: %s는 4 × %d + 4 = %d개." % (ORD[k - 1], k, wh)
            wrong = [4 * k, ink, (k + 2) * (k + 2), wh - 4, wh + 4, 4 * k + 8]
        else:
            ans = ink - wh
            q = "%s 모양에서 색칠한 사각형은 흰 사각형보다 몇 개 더 많습니까?" % ORD[k - 1]
            why = "색칠한 사각형 %d × %d = %d개, 흰 사각형 4 × %d + 4 = %d개: %d − %d = %d개." % (k, k, ink, k, wh, ink, wh, ans)
            wrong = [ink - 4 * k, ink, wh, ans + 4, ans - 4, ink - wh + 8]
        assert ans > 0
    else:
        k = r.randint(8, 15)
        ink, wh = border_counts(kind, k)
        assert ink == k and wh == 2 * k + 6
        ans = wh
        q = "%s 모양에서 흰 사각형은 몇 개입니까?" % (ORD[k - 1] if k <= 12 else "%d째" % k)
        why = "흰 사각형은 8개, 10개, 12개, …로 2개씩 늘어난다: 2 × %d + 6 = %d개." % (k, wh)
        wrong = [2 * k, 3 * (k + 2), 2 * k + 4, wh + 2, wh - 2, 2 * k + 8]
    ch, a = mc(r, ans, [w for w in wrong if w > 0 and w != ans], lo=0)
    return dict(type="mc", prompt="규칙에 따라 색칠한 사각형과 흰 사각형을 늘어놓았습니다. " + q, figure=border_svg(kind),
                choices=[c + "개" for c in ch], answer=a, why=why, topic="도형의 배열과 두 가지 규칙", level="상")


def q11(r):
    fam = r.choice(["odd", "even", "hill"])
    m = r.randint(8, 20)
    if fam == "odd":
        shown = ["1 + 3 = 4", "1 + 3 + 5 = 9", "1 + 3 + 5 + 7 = 16"]
        expr = "1 + 3 + 5 + … + %d" % (2 * m - 1)
        terms = list(range(1, 2 * m, 2))
        why = "1부터 연속한 홀수 □개의 합은 □ × □. 홀수가 %d개이므로 %d × %d." % (m, m, m)
        wrong = [(m - 1) ** 2, (m + 1) ** 2, m * (m + 1), (2 * m - 1) * m]
    elif fam == "even":
        shown = ["2 + 4 = 6 = 2 × 3", "2 + 4 + 6 = 12 = 3 × 4", "2 + 4 + 6 + 8 = 20 = 4 × 5"]
        expr = "2 + 4 + 6 + … + %d" % (2 * m)
        terms = list(range(2, 2 * m + 1, 2))
        why = "짝수 □개의 합은 □ × (□ + 1). 짝수가 %d개이므로 %d × %d." % (m, m, m + 1)
        wrong = [m * m, (m + 1) * (m + 2), (m - 1) * m, 2 * m * m]
    else:
        shown = ["1 + 2 + 1 = 4 = 2 × 2", "1 + 2 + 3 + 2 + 1 = 9 = 3 × 3", "1 + 2 + 3 + 4 + 3 + 2 + 1 = 16 = 4 × 4"]
        expr = "1 + 2 + 3 + … + %d + … + 3 + 2 + 1" % m
        terms = list(range(1, m + 1)) + list(range(m - 1, 0, -1))
        why = "가운데 수가 □이면 합은 □ × □ → %d × %d." % (m, m)
        wrong = [(m - 1) ** 2, (m + 1) ** 2, m * (m + 1), 2 * m * m]
    ans = sum(terms)
    ch, a = mc(r, ans, wrong + [ans + m, ans - m], lo=0)
    return dict(type="mc", prompt="계산식의 규칙을 이용하여 다음을 계산하면 얼마입니까?\n%s" % expr, box={"title": "계산식", "lines": shown + ["⋮"]},
                choices=ch, answer=a, why=why[:-1] + " = %d." % ans, topic="계산식의 규칙 활용", level="상")


def q12(r):
    per = r.choice([5, 6, 7, 8, 9, 12])
    N = r.randint(per * 3 + 1, per * 9)
    row, col = (N - 1) // per + 1, (N - 1) % per + 1
    ans = "%s 줄, %s 칸" % (ORD[row - 1] if row <= 12 else "%d째" % row, ORD[col - 1])
    def s(rw, cl):
        if not (1 <= cl <= per and rw >= 1):
            return None
        return "%s 줄, %s 칸" % (ORD[rw - 1] if rw <= 12 else "%d째" % rw, ORD[cl - 1])
    wrong = [s(N // per, N % per if N % per else per), s(row + 1, col), s(row - 1, col), s(row, col + 1), s(row, col - 1), s(row + 1, col + 1),
             s(row - 1, col - 1), s(row, col - 2), s(row - 1, col + 1), s(row + 1, col - 1), s(row + 1, 1), s(row, 1)]
    ch, a = shuf(r, ans, [w for w in wrong if w and w != ans])
    return dict(type="mc", prompt="사물함에 1번부터 차례로 번호를 붙였습니다. 한 줄에 %d칸씩 있고, 첫째 줄 왼쪽부터 1, 2, 3, …, %d, 둘째 줄 왼쪽부터 %d, %d, …의 규칙으로 번호를 붙였습니다. %d번 사물함은 위에서 몇째 줄, 왼쪽에서 몇째 칸입니까?" % (per, per, per + 1, per + 2, N),
                choices=ch, answer=a, why="%d ÷ %d = %d … %d이므로 %s." % (N - 1, per, (N - 1) // per, (N - 1) % per, ans) if True else "", topic="생활 속 규칙", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    kind = r.choice([k_ for k_ in SHAPES if k_ != STATE.get("q5")])      # 5번과 다른 모양
    f = SHAPES[kind][0]
    k = r.randint(7, 12)
    if r.random() < .25:                          # 5번이 '몇 개'를 묻으므로 여기서는 주로 '몇째 모양'(거꾸로)을 묻는다
        ans = f(k)
        prompt = "규칙에 따라 사각형을 늘어놓았습니다. %s 모양에 놓일 사각형은 몇 개인지 구하시오." % ORD[k - 1]
        return dict(type="short", prompt=prompt, figure=shapes_svg(kind), answer=str(ans), accept=["%d개" % ans], unit="개",
                    why="%s → %s는 %d개." % (", ".join(str(f(n)) for n in range(1, 6)), ORD[k - 1], ans), topic="도형의 배열", level="중상")
    N = f(k)
    assert [n for n in range(1, 40) if f(n) == N] == [k]
    prompt = "규칙에 따라 사각형을 늘어놓았습니다. 사각형이 %d개 놓이는 모양은 몇째 모양인지 구하시오." % N
    return dict(type="short", prompt=prompt, figure=shapes_svg(kind), answer=ORD[k - 1], accept=["%d" % k, "%d째" % k, "%d번째" % k, ORD[k - 1] + " 모양", ORD[k - 1][:-1] + " 번째"], unit="째",
                why="%s, … → 사각형이 %d개인 모양은 %s." % (", ".join(str(f(n)) for n in range(1, 6)), N, ORD[k - 1]), topic="도형의 배열", level="중상")


def s14(r):
    fam, seq, rule = seq_family(r)
    while seq[6] > 9999 or fam == "fib":
        fam, seq, rule = seq_family(r)
    k = r.randint(4, 5)
    show = ", ".join("□" if i == k else str(v) for i, v in enumerate(seq[:7]))
    ans = seq[k]
    prompt = "규칙에 따라 수를 늘어놓았습니다. 규칙을 쓰고, □ 안에 알맞은 수를 구하시오. (풀이 과정을 쓰시오.)\n%s" % show
    return dict(type="essay", prompt=prompt, answer=str(ans), h=40,
                model="규칙: %s. 따라서 □ = %d (□ 다음 수 %s도 규칙이 맞는다)." % (rule, ans, J(seq[k + 1], "과/와")),
                keyPoints=["규칙: %s" % rule, "□ = %d" % ans],
                rubric=[{"text": "규칙(%s)을 바르게 씀 — 같은 뜻의 다른 표현(예: 늘어나는 수의 변화를 쓴 것)도 수가 모두 맞으면 인정" % rule, "points": 4}, {"text": "□ = %d" % ans, "points": 4}],
                topic="수의 배열의 규칙", level="중상")


def s15(r):
    kind = r.choice(["sq", "tri"])
    name = "정사각형" if kind == "sq" else "삼각형"
    inc = 3 if kind == "sq" else 2
    k5 = r.randint(5, 8)
    target_n = r.randint(12, 30)
    T = sticks(kind, target_n)
    prompt = ("그림과 같이 성냥개비로 %s 이어 만들고 있습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) %s 모양을 만드는 데 필요한 성냥개비는 몇 개인지 구하시오.\n"
              "(2) 성냥개비 %d개를 모두 사용하여 만든 모양은 몇째 모양인지 구하시오.") % (J(name, "을/를"), ORD[k5 - 1], T)
    a1 = sticks(kind, k5)
    return dict(type="essay", prompt=prompt, figure=sticks_svg(kind), answer="(1) %d개 (2) %s 모양 (%d째)" % (a1, ORD[target_n - 1] if target_n <= 12 else "%d째" % target_n, target_n), h=44,
                model="성냥개비는 %d개, %d개, %d개, …로 %d개씩 늘어난다. □째 모양: 1 + %d × □(개). (1) 1 + %d × %d = %d(개). (2) 1 + %d × □ = %d → %d × □ = %d → □ = %d." % (
                    sticks(kind, 1), sticks(kind, 2), sticks(kind, 3), inc, inc, inc, k5, a1, inc, T, inc, T - 1, target_n),
                keyPoints=["%d개씩 늘어남" % inc, "(1) %d개" % a1, "(2) %d째" % target_n],
                rubric=[{"text": "성냥개비가 %d개씩 늘어나는 규칙(1 + %d × □)을 찾음" % (inc, inc), "points": 3}, {"text": "(1) %d개" % a1, "points": 3},
                        {"text": "(2) %d째 모양" % target_n, "points": 4}],
                topic="도형의 배열과 식", level="상")


def s16(r):
    while True:
        start_w = r.randint(0, 6)            # 1일의 요일
        last = r.choice([30, 31])
        c = r.randint(9, last - 8)
        col = (start_w + c - 1) % 7
        if 1 <= col <= 5:
            break
    shape = r.choice(["┼", "╳"])
    ask = r.choice(["늦은", "이른"])
    if shape == "┼":
        offs, names = [-7, 7, -1, 1], ["위", "아래", "왼쪽", "오른쪽"]
        desc = "어떤 날짜와 그 날짜의 바로 위, 아래, 왼쪽, 오른쪽에 있는 날짜를 ┼ 모양으로"
        rel = "위·아래는 7 차이, 왼쪽·오른쪽은 1 차이"
    else:
        offs, names = [-8, -6, 6, 8], ["왼쪽 위", "오른쪽 위", "왼쪽 아래", "오른쪽 아래"]
        desc = "어떤 날짜와 그 날짜의 대각선 방향으로 바로 붙어 있는 네 날짜(왼쪽 위, 오른쪽 위, 왼쪽 아래, 오른쪽 아래)를 ╳ 모양으로"
        rel = "왼쪽 위 −8, 오른쪽 위 −6, 왼쪽 아래 +6, 오른쪽 아래 +8"
    dates = [c] + [c + o for o in offs]
    assert min(dates) >= 1 and max(dates) <= last
    S = sum(dates)
    assert S == 5 * c
    tgt = max(dates) if ask == "늦은" else min(dates)
    exprs = ", ".join("%s □ %s %d" % (nm, "+" if o > 0 else "−", abs(o)) for nm, o in zip(names, offs))
    prompt = ("어느 달의 달력에서 %s 묶었더니, 묶은 다섯 날짜의 합이 %s습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 가운데 날짜를 □라 할 때, 나머지 네 날짜를 □를 사용한 식으로 나타내고, 다섯 날짜의 합과 □ 사이의 규칙을 쓰시오.\n(2) 가운데 날짜와 묶은 날짜 중 가장 %s 날짜를 각각 구하시오.") % (desc, J(S, "이었/였"), ask)
    return dict(type="essay", prompt=prompt, answer="(1) %s, 합 = □ × 5 (2) 가운데 %d일, 가장 %s 날짜 %d일" % (exprs, c, ask, tgt), h=62,
                model="(1) %s. 다섯 수를 더하면 더하고 빼는 수가 서로 없어져 합 = □ × 5. (2) □ × 5 = %d → □ = %d. 가장 %s 날짜는 %d일." % (exprs, S, c, ask, tgt),
                keyPoints=[rel, "합 = 가운데 × 5", "가운데 %d" % c, "가장 %s 날짜 %d" % (ask, tgt)],
                rubric=[{"text": "(1) 네 날짜를 □로 나타냄(%s)" % rel, "points": 4}, {"text": "(1) 다섯 날짜의 합 = 가운데 날짜 × 5", "points": 4},
                        {"text": "(2) 가운데 날짜 %d일" % c, "points": 3}, {"text": "(2) 가장 %s 날짜 %d일" % (ask, tgt), "points": 3}],
                topic="달력의 규칙", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
