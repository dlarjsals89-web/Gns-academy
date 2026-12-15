#!/usr/bin/env python3
"""초5-13 가능성 ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 4).
가능성은 표본(주사위 눈·카드·구슬·회전판 칸)을 하나하나 세어 분수로 계산하고, 말(불가능하다~확실하다)·수(0, 1/2, 1)로 바꾼다.
초5 범위: 가능성을 말로 나타내기, 0·[[1/2]]·1로 나타내기, 가능성 비교하기."""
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

META = dict(unit="e56-prob", tag="초5-13", title="가능성", grade="초5")
ESS = " (풀이 과정을 쓰시오.)"
WORDS = ["불가능하다", "~아닐 것 같다", "반반이다", "~일 것 같다", "확실하다"]
COL = {"빨": "빨간색", "파": "파란색", "노": "노란색", "초": "초록색"}


def word(p):
    p = F(p)
    assert 0 <= p <= 1
    if p == 0: return WORDS[0]
    if p == 1: return WORDS[4]
    if p == F(1, 2): return WORDS[2]
    return WORDS[1] if p < F(1, 2) else WORDS[3]


def prob(space, ev):
    space = list(space)
    return F(sum(1 for s in space if ev(s)), len(space))


def jo(w, a, b):
    c = str(w)[-1]
    if c.isdigit():
        bat = c in "013678"
    else:
        k = ord(c) - 0xAC00; bat = 0 <= k < 11172 and k % 28 != 0
    return str(w) + (a if bat else b)


# ------------------------------------------------------------------ 사건 모음 (문장, 가능성)
def events(r):
    """보기로 쓰기 좋게 짧은 문장(34자 안쪽)으로 만든다."""
    E = []
    D = range(1, 7)
    E += [("주사위를 던져 %d의 눈이 나올 가능성" % k, prob(D, lambda x, k=k: x == k)) for k in (7, 8)]
    E += [("주사위를 던져 %s의 눈이 나올 가능성" % t, prob(D, f)) for t, f in
          [("짝수", lambda x: x % 2 == 0), ("홀수", lambda x: x % 2 == 1), ("6 이하", lambda x: x <= 6), ("1 이상", lambda x: x >= 1),
           ("3 이하", lambda x: x <= 3), ("4 이상", lambda x: x >= 4), ("10 이상", lambda x: x >= 10), ("2 이상", lambda x: x >= 2), ("5 이상", lambda x: x >= 5)]]
    E += [("동전을 던져 %s 면이 나올 가능성" % t, F(1, 2)) for t in ("숫자", "그림")]
    N = r.choice([4, 6, 8, 10])
    C = range(1, N + 1)
    E += [("1부터 %d까지 수 카드에서 %s 뽑을 가능성" % (N, t), prob(C, f)) for t, f in
          [("짝수를", lambda x: x % 2 == 0), ("%d보다 큰 수를" % N, lambda x: x > N), ("%d 이하인 수를" % N, lambda x: x <= N), ("%d 이하인 수를" % (N // 2), lambda x: x <= N // 2),
           ("1을", lambda x: x == 1), ("0을", lambda x: x == 0)]]
    w, b = r.randint(2, 6), r.randint(2, 6)
    bag = ["흰"] * w + ["검"] * b
    E += [("흰 공 %d개, 검은 공 %d개 중 %s 꺼낼 가능성" % (w, b, t), prob(bag, f)) for t, f in
          [("흰 공을", lambda s: s == "흰"), ("빨간 공을", lambda s: False), ("흰 공이나 검은 공을", lambda s: True)]]
    k = r.randint(3, 6)
    E += [("흰 공만 %d개 든 주머니에서 %s 공을 꺼낼 가능성" % (k, t), F(1 if t == "흰" else 0)) for t in ("흰", "검은")]
    for t, p in E:
        assert len(t) <= 36, t
    return E


# ------------------------------------------------------------------ 회전판 그림
def spinner_svg(cells, R=52):
    n = len(cells)
    cx, cy = R + 8, R + 8
    g = ['<circle cx="%d" cy="%d" r="%d" fill="none" stroke="#000" stroke-width="1.2"/>' % (cx, cy, R)]
    for i in range(n):
        a = math.radians(-90 + 360.0 * i / n)
        g.append('<line x1="%d" y1="%d" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1"/>' % (cx, cy, cx + R * math.cos(a), cy + R * math.sin(a)))
        m = math.radians(-90 + 360.0 * (i + .5) / n)
        g.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle">%s</text>' % (cx + R * .74 * math.cos(m), cy + R * .74 * math.sin(m) + 4, cells[i]))
    # 화살은 칸의 경계선이 아니라 첫 칸의 한가운데를 가리키게 돌려 그린다
    g.append('<g transform="rotate(%.1f %d %d)">' % (180.0 / n, cx, cy))
    g.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#000" stroke-width="2"/>' % (cx, cy + 8, cx, cy - R * .36))
    g.append('<polygon points="%d,%.1f %d,%.1f %d,%.1f" fill="#000"/>' % (cx - 4, cy - R * .36 + 6, cx + 4, cy - R * .36 + 6, cx, cy - R * .36 - 3))
    g.append('</g>')
    g.append('<circle cx="%d" cy="%d" r="2.5" fill="#000"/>' % (cx, cy))
    W = 2 * R + 16
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="sans-serif">%s</svg>' % (W, W, W, W, "".join(g))


LEG = "(빨: 빨간색, 파: 파란색, 노: 노란색, 초: 초록색)"


# ------------------------------------------------------------------ 선택형
def q1(r):
    cat = r.randrange(5)
    while True:
        a, b = r.randint(1, 12), r.randint(1, 12)
        cA, cB = r.sample(["빨간", "파란", "노란", "초록"], 2)
        bag = [cA] * a + [cB] * b
        if cat == 0:
            t = [c for c in ["빨간", "파란", "노란", "초록"] if c not in (cA, cB)][0]
        elif cat == 4:
            bag = [cA] * a; t = cA; b = 0
        else:
            t = cA
        p = prob(bag, lambda s: s == t)
        if word(p) == WORDS[cat] and (cat in (0, 2, 4) or p <= F(1, 4) or p >= F(3, 4)):
            break
    desc = ("%s 구슬 %d개와 %s 구슬 %d개가 들어 있는" % (cA, a, cB, b)) if b else ("%s 구슬만 %d개 들어 있는" % (cA, a))
    return dict(type="mc", prompt="%s 주머니에서 구슬 한 개를 꺼낼 때, 꺼낸 구슬이 %s 구슬일 가능성을 가장 알맞게 말한 것은?" % (desc, t),
                choices=WORDS, answer=str(cat + 1), why="전체 %d개 중 %s 구슬은 %d개이므로 '%s'." % (len(bag), t, bag.count(t), WORDS[cat]), topic="가능성을 말로 나타내기", level="하")


def pick_events(r, target, k=4):
    for _ in range(200):
        E = events(r)
        good = [e for e in E if e[1] == target]
        bad = [e for e in E if e[1] != target]
        if good and len(bad) >= k:
            g = r.choice(good); bs = r.sample(bad, k)
            texts = [g[0]] + [x[0] for x in bs]
            if len(set(texts)) == k + 1:
                return g, bs
    raise AssertionError


def q2(r):
    target = r.choice([F(1), F(0)])
    g, bs = pick_events(r, target)
    opts = [g] + bs; r.shuffle(opts)
    return dict(type="mc", prompt="일이 일어날 가능성을 수로 나타내면 %s인 것은?" % fs(target), choices=[o[0] for o in opts], answer=str(opts.index(g) + 1),
                why="'%s'은 '%s'이므로 %s. 나머지는 %s." % (g[0], word(target), plain(target), ", ".join(plain(o[1]) for o in opts if o is not g)), topic="가능성을 수로 나타내기", level="하")


def q3(r):
    while True:
        n = r.choice([8, 8, 10, 12])
        cols = r.sample(["빨", "파", "노", "초"], r.choice([3, 3, 4]))
        cnt = [1] * len(cols)
        for _ in range(n - len(cols)):
            cnt[r.randrange(len(cols))] += 1
        if len(set(cnt)) == len(cnt):
            break
    cells = [c for c, k in zip(cols, cnt) for _ in range(k)]
    r.shuffle(cells)
    kind = r.choice(["높은", "낮은", "둘째로 높은"])
    rank = sorted(cols, key=lambda c: -cells.count(c))
    best = rank[0] if kind == "높은" else rank[-1] if kind == "낮은" else rank[1]
    names = [COL[c] for c in ["빨", "파", "노", "초"]] + ["보라색"]
    names = names[:5]
    return dict(type="mc", prompt="다음 회전판을 돌릴 때, 회전판에 칠한 색 중에서 화살이 멈출 가능성이 %s 색은 무엇입니까? %s" % ("가장 " + kind if kind != "둘째로 높은" else kind, LEG), figure=spinner_svg(cells),
                choices=names, answer=str(names.index(COL[best]) + 1),
                why="칸 수: %s. 칸이 많을수록 멈출 가능성이 높으므로 답은 %s." % (", ".join("%s %d칸" % (COL[c], cells.count(c)) for c in rank), COL[best]), topic="회전판과 가능성", level="하")


def q4(r):
    for _ in range(300):
        E = [e for e in events(r) if e[1] in (0, F(1, 2), 1)]
        if len(E) >= 5:
            break
    pick = r.sample(E, 5)
    if len({e[0] for e in pick}) < 5:
        return q4(r)
    bad = r.randrange(5)
    vals = []
    for i, (t, p) in enumerate(pick):
        if i == bad:
            v = r.choice([x for x in (F(0), F(1, 2), F(1)) if x != p])
        else:
            v = p
        vals.append(v)
    ch = ["%s → %s" % (t, fs(v)) for (t, p), v in zip(pick, vals)]
    assert sum(1 for (t, p), v in zip(pick, vals) if p != v) == 1
    return dict(type="mc", prompt="일이 일어날 가능성을 수로 나타낸 것으로 옳지 않은 것은?", choices=ch, answer=str(bad + 1),
                why="%s은 '%s'이므로 %s 나타내야 한다." % (pick[bad][0], word(pick[bad][1]), plain(pick[bad][1]) + ("으로" if pick[bad][1] == 0 else "로")), topic="가능성을 수로 나타내기", level="중")


def perm_str(p):
    return ", ".join(p)


def q5(r):
    for _ in range(300):
        E = events(r)
        pick = r.sample(E, 4)
        if len({word(e[1]) for e in pick}) == 4 and len({e[0] for e in pick}) == 4 and all(e[1] in (0, F(1, 2), 1) or e[1] <= F(1, 3) or e[1] >= F(2, 3) for e in pick):
            break
    labs = ["㉠", "㉡", "㉢", "㉣"]
    order = [labs[i] for i in sorted(range(4), key=lambda i: -pick[i][1])]
    import itertools
    allp = [list(p) for p in itertools.permutations(labs)]
    allp.remove(order)
    r.shuffle(allp)
    # 그럴듯한 오답: 맨 앞 둘 바꾸기, 뒤집기
    sw = order[:]; sw[1], sw[2] = sw[2], sw[1]
    opts = [order, order[::-1], sw] + [p for p in allp if p not in (order[::-1], sw)][:2]
    r.shuffle(opts)
    ch = [perm_str(o) for o in opts]
    assert len(set(ch)) == 5
    return dict(type="mc", prompt="일이 일어날 가능성이 높은 것부터 차례로 기호를 쓴 것은?",
                box={"title": "", "lines": ["%s %s" % (labs[i], pick[i][0]) for i in range(4)]}, choices=ch, answer=str(ch.index(perm_str(order)) + 1),
                why="가능성: %s." % ", ".join("%s %s(%s)" % (labs[i], word(pick[i][1]), plain(pick[i][1])) for i in range(4)), topic="가능성 비교하기", level="중")


CONDS = [
    ("빨간색에 멈출 가능성이 가장 높고, 파란색과 노란색에 멈출 가능성은 같습니다.", lambda R, B, Y: R > B and R > Y and B == Y),
    ("빨간색에 멈출 가능성은 '반반이다'이고, 파란색이 노란색보다 멈출 가능성이 높습니다.", lambda R, B, Y: 2 * R == R + B + Y and B > Y),
    ("노란색에 멈출 가능성은 '불가능하다'이고, 빨간색과 파란색에 멈출 가능성은 같습니다.", lambda R, B, Y: Y == 0 and R == B),
    ("파란색, 빨간색, 노란색의 순서로 멈출 가능성이 높고, 노란색에 멈출 가능성은 0이 아닙니다.", lambda R, B, Y: B > R > Y > 0),
    ("빨간색에 멈출 가능성은 '~아닐 것 같다'이고, 노란색에 멈출 가능성이 가장 높습니다.", lambda R, B, Y: 2 * R < R + B + Y and R > 0 and Y > R and Y > B),
]


def q6(r):
    txt, cond = r.choice(CONDS)
    allc = [(R, B, 8 - R - B) for R in range(9) for B in range(9 - R)]
    good = [c for c in allc if cond(*c)]; bad = [c for c in allc if not cond(*c)]
    # 오답은 조건 하나만 어긋나는 '비슷한' 회전판 위주로
    g = r.choice(good)
    bad.sort(key=lambda c: sum(abs(x - y) for x, y in zip(c, g)))
    bs = r.sample(bad[:10], 4)
    rows = [g] + bs; r.shuffle(rows)
    labs = ["가", "나", "다", "라", "마"]
    assert sum(1 for c in rows if cond(*c)) == 1
    return dict(type="mc", prompt="8칸으로 똑같이 나눈 회전판 가~마에서 각 색이 차지하는 칸 수를 나타낸 표입니다. 다음 설명에 알맞은 회전판은 어느 것입니까?\n%s" % txt,
                table={"head": ["회전판"] + labs, "rows": [["빨간색(칸)"] + [str(c[0]) for c in rows], ["파란색(칸)"] + [str(c[1]) for c in rows], ["노란색(칸)"] + [str(c[2]) for c in rows]]},
                choices=labs, answer=str(rows.index(g) + 1),
                why="칸 수가 많을수록 멈출 가능성이 높다. 조건을 모두 만족하는 것은 빨간색 %d칸, 파란색 %d칸, 노란색 %d칸인 회전판." % g, topic="조건에 맞는 회전판", level="중")


def q7(r):
    g, bs = pick_events(r, F(1, 2))
    opts = [g] + bs; r.shuffle(opts)
    return dict(type="mc", prompt="일이 일어날 가능성이 '반반이다'인 것은?", choices=[o[0] for o in opts], answer=str(opts.index(g) + 1),
                why="'%s'은 전체의 반이므로 반반이다." % g[0], topic="가능성을 말로 나타내기", level="중")


def q8(r):
    while True:
        rd, b, y = r.randint(1, 8), r.randint(2, 9), r.randint(1, 8)
        x = b + y - rd
        if x > 0:
            break
    bag = ["빨"] * (rd + x) + ["파"] * b + ["노"] * y
    assert prob(bag, lambda s: s == "빨") == F(1, 2)
    ch, a = mcp(r, x, [b + y, x + 1, x - 1, b - rd if b > rd else x + 2, rd + b + y], lo=0)
    return dict(type="mc", prompt="빨간 구슬 %d개, 파란 구슬 %d개, 노란 구슬 %d개가 들어 있는 주머니가 있습니다. 이 주머니에 빨간 구슬을 몇 개 더 넣어야 구슬 한 개를 꺼낼 때 빨간 구슬일 가능성이 '반반이다'가 됩니까?" % (rd, b, y),
                choices=[c + "개" for c in ch], answer=a,
                why="빨간 구슬의 수가 나머지 구슬의 수 %d + %d = %s 같아야 하므로 %d − %d = %d (개)." % (b, y, jo(b + y, "과", "와"), b + y, rd, x), topic="가능성이 반반이 되는 조건", level="중")


def q9(r):
    labs = ["가", "나", "다", "라", "마"]
    kind = r.choice(["높은", "낮은"])
    A, B, box, act = r.choice([("빨간 공", "흰 공", "주머니", "공 한 개를 꺼낼 때, 빨간 공이 나올"), ("당첨 제비", "꽝 제비", "상자", "제비 한 개를 뽑을 때, 당첨 제비가 나올"),
                               ("딸기 맛 사탕", "포도 맛 사탕", "봉지", "사탕 한 개를 꺼낼 때, 딸기 맛 사탕이 나올")])
    pickf = max if kind == "높은" else min
    while True:
        bags = [(r.randint(1, 9), r.randint(1, 9)) for _ in range(5)]
        ps = [F(a, a + b) for a, b in bags]
        best = pickf(ps)
        naive = pickf(a for a, b in bags)          # 개수만 보고 고르는 오답이 정답이 되지 않게
        if ps.count(best) == 1 and len(set(ps)) == 5 and bags[ps.index(best)][0] != naive and all(p != F(1, 2) for p in ps) \
                and math.lcm(*[p.denominator for p in ps]) <= 60:   # 9/17·7/13·5/9 처럼 통분이 지나치게 무거운 비교는 내지 않는다(공통분모 60 이하)
            break
    k = ps.index(best)
    return dict(type="mc", prompt="%s %s 들어 있는 %s 가~마가 있습니다. %s에서 %s 가능성이 가장 %s %s는 어느 것입니까?" % (jo(A, "과", "와"), jo(B, "이", "가"), box, box, act, kind, box),
                table={"head": [box] + labs, "rows": [["%s(개)" % A] + [str(a) for a, b in bags], ["%s(개)" % B] + [str(b) for a, b in bags]]},
                choices=labs, answer=str(k + 1),
                why="전체 중 %s 차지하는 부분: %s. 가장 %s 것은 %s." % (jo(A, "이", "가"), ", ".join("%s %s" % (l, plain(p)) for l, p in zip(labs, ps)), "큰" if kind == "높은" else "작은", labs[k]),
                topic="가능성 비교하기", level="상")


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q10(r):
    while True:
        rd, b, y = r.randint(1, 8), r.randint(1, 8), r.randint(1, 8)
        if len({rd, b, y}) >= 2:
            break
    bag = ["빨"] * rd + ["파"] * b + ["노"] * y
    P = lambda f: prob(bag, f)
    st = []
    st.append(("빨간 구슬이 나올 가능성은 '반반이다'입니다.", word(P(lambda s: s == "빨")) == "반반이다"))
    t = r.choice(["0", "1"])
    st.append(("초록 구슬이 나올 가능성을 수로 나타내면 %s입니다." % t, P(lambda s: s == "초") == int(t)))
    st.append(("파란 구슬이 나올 가능성이 노란 구슬이 나올 가능성보다 높습니다.", P(lambda s: s == "파") > P(lambda s: s == "노")))
    t2 = r.choice(["빨간 구슬 또는 파란 구슬", "빨간 구슬 또는 파란 구슬 또는 노란 구슬"])
    st.append(("%s이 나올 가능성은 '확실하다'입니다." % t2, P(lambda s: s in (("빨", "파") if t2.count("또는") == 1 else ("빨", "파", "노"))) == 1))
    st.append(("빨간 구슬이 나올 가능성은 '~일 것 같다'입니다.", word(P(lambda s: s == "빨")) == "~일 것 같다"))
    pick = r.sample(st, 3)
    key = ", ".join("ㄱㄴㄷ"[i] for i, (s, tr) in enumerate(pick) if tr)
    if not key:
        return q10(r)
    others = [s for s in SETS if s != key]; r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="빨간 구슬 %d개, 파란 구슬 %d개, 노란 구슬 %d개가 들어 있는 주머니에서 구슬 한 개를 꺼낼 때, 옳은 것을 <보기>에서 모두 고른 것은?" % (rd, b, y),
                box={"title": "보기", "lines": ["ㄱ. " + pick[0][0], "ㄴ. " + pick[1][0], "ㄷ. " + pick[2][0]]}, choices=opts, answer=str(opts.index(key) + 1),
                why="전체 %d개 중 빨간 %d개, 파란 %d개, 노란 %d개, 초록 0개로 확인한다." % (len(bag), rd, b, y), topic="가능성의 이해", level="상")


def q11(r):
    while True:
        N = r.choice([10, 12, 15, 16, 18, 20])
        S = range(1, N + 1)
        a = r.choice([2, 3, 4, 5, 6])
        base = sum(1 for x in S if x % a == 0)
        cands = []
        for m in (2, 3, 4, 5, 6, 7):
            if m != a:
                cands.append(("%d의 배수" % m, sum(1 for x in S if x % m == 0)))
        for k in range(2, N):
            cands.append(("%d보다 큰 수" % k, sum(1 for x in S if x > k)))
            cands.append(("%d 이하인 수" % k, sum(1 for x in S if x <= k)))
        cands.append(("홀수", sum(1 for x in S if x % 2)))
        good = [c for c in cands if c[1] == base]
        bad = [c for c in cands if c[1] != base]
        if good and base not in (0, N) and 2 * base != N:
            break
    g = r.choice(good)
    bad.sort(key=lambda c: abs(c[1] - base))
    bs = r.sample(bad[:8], 4)
    opts = [g] + bs; r.shuffle(opts)
    return dict(type="mc", prompt="1부터 %d까지의 수가 하나씩 적힌 %d칸짜리 회전판이 있습니다(칸의 크기는 모두 같습니다). 화살이 %d의 배수에 멈출 가능성과 같은 가능성으로 화살이 멈추는 경우는?" % (N, N, a),
                choices=["%s에 멈출 때" % c[0] for c in opts], answer=str(opts.index(g) + 1),
                why="%d의 배수는 %d칸. %s도 %d칸이다." % (a, base, g[0], base), topic="가능성 비교하기", level="상")


def q12(r):
    N = r.choice(range(10, 33, 2))
    kind = r.choice(["가짓수", "최소"])
    sols = [(N // 2, b, N - N // 2 - b) for b in range(0, N + 1) if 0 <= N - N // 2 - b and b > N - N // 2 - b and N - N // 2 - b >= 1]
    for R, B, Y in sols:
        bag = ["빨"] * R + ["파"] * B + ["노"] * Y
        assert prob(bag, lambda s: s == "빨") == F(1, 2) and B > Y > 0
    if kind == "가짓수":
        ans = len(sols)
        q = "파란 구슬의 수가 될 수 있는 것은 모두 몇 가지입니까?"
        ch, a = mcp(r, ans, [ans + 1, ans - 1, N // 2, N // 2 - 1, ans + 2], lo=0, fmt=lambda x: "%d가지" % x)
    else:
        ans = min(s[1] for s in sols)
        q = "파란 구슬은 적어도 몇 개 들어 있습니까?"
        ch, a = mcp(r, ans, [ans - 1, ans + 1, N // 2, N // 4, ans + 2], lo=0, fmt=lambda x: "%d개" % x)
    return dict(type="mc", prompt="빨간 구슬, 파란 구슬, 노란 구슬이 모두 %d개 들어 있는 주머니에서 구슬 한 개를 꺼냅니다. 빨간 구슬이 나올 가능성은 '반반이다'이고, 파란 구슬이 나올 가능성이 노란 구슬이 나올 가능성보다 높으며, 노란 구슬이 나올 가능성은 '불가능하다'가 아닙니다. %s" % (N, q),
                choices=ch, answer=a,
                why="빨간 구슬 %d개, 파란 구슬 + 노란 구슬 = %d개, 파란 구슬 > 노란 구슬 ≥ 1. (파란, 노란) = %s." % (N // 2, N - N // 2, ", ".join("(%d, %d)" % (s[1], s[2]) for s in sols)),
                topic="조건에 맞는 주머니", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        N = r.randint(12, 30); m = r.randint(2, 9)
        kind = r.choice(["짝수", "홀수"])
        rest = [x for x in range(1, N + 1) if x % m == 0]
        p = prob(rest, (lambda x: x % 2 == 0) if kind == "짝수" else (lambda x: x % 2 == 1))
        if len(rest) >= 2 and p in (0, F(1, 2), 1):
            break
    return dict(type="short", prompt="1부터 %d까지의 수 카드가 한 장씩 있습니다. 이 중 %d의 배수가 아닌 카드를 모두 빼고, 남은 카드 중에서 한 장을 뽑을 때 %s 카드가 나올 가능성을 수로 나타내시오." % (N, m, kind),
                answer=plain(p), accept=[plain(p), fs(p)] + (["0.5", "2/4"] if p == F(1, 2) else []),
                why="남은 카드 %s 중 %s는 %d장이므로 %s." % (", ".join(map(str, rest)), kind, sum(1 for x in rest if (x % 2 == 0) == (kind == "짝수")), plain(p)), topic="가능성을 수로 나타내기", level="중")


def s14(r):
    while True:
        n = r.choice([8, 10, 12])
        rd = r.randint(2, n // 2); b = r.randint(2, n - 2); y = n - rd - b
        x = rd - y
        if y >= 0 and 0 < x <= b and b - x >= 1:
            break
    cA, cB, cC = r.sample(["빨", "파", "노"], 3)        # cA: 그대로 두는 색, cB: 다시 칠할 색, cC: 늘어나는 색
    cells = [cA] * rd + [cB] * b + [cC] * y
    r.shuffle(cells)
    after = cells[:]
    k = 0
    for i, c in enumerate(after):
        if c == cB and k < x:
            after[i] = cC; k += 1
    assert after.count(cC) == after.count(cA) and k == x
    assert [t for t in range(0, b + 1) if y + t == rd] == [x]      # 칠하는 칸 수는 하나뿐
    nA, nB, nC = COL[cA], COL[cB], COL[cC]
    return dict(type="essay", prompt="다음은 %d칸으로 똑같이 나눈 회전판입니다. %s 칸 몇 칸을 %s으로 다시 칠하여, 화살이 %s에 멈출 가능성과 %s에 멈출 가능성이 같게 만들려고 합니다. %s 칸을 몇 칸 칠해야 하는지 구하시오. %s%s" % (n, nB, nC, nC, nA, nB, LEG, ESS),
                figure=spinner_svg(cells, R=44), answer="%d칸" % x, h=36,
                model="%s %d칸, %s %d칸, %s %d칸이다. 멈출 가능성이 같으려면 칸 수가 같아야 하므로 %s이 %d칸이 되어야 한다. %d − %d = %d (칸)." % (nA, rd, nB, b, nC, y, nC, rd, rd, y, x),
                keyPoints=["%s %d칸, %s %d칸" % (nA, rd, nC, y), "칸 수가 같아야 가능성이 같음", "%d칸" % x],
                rubric=[{"text": "%s %d칸, %s %d칸을 셈" % (nA, rd, nC, y), "points": 3}, {"text": "가능성이 같으려면 칸 수가 같아야 함을 씀(또는 %s이 %d칸이 되어야 함)" % (nC, rd), "points": 3},
                        {"text": "답 %d칸" % x, "points": 2}],
                topic="회전판과 가능성", level="중상")


def s15(r):
    while True:
        rd, b, y = r.randint(1, 30), r.randint(2, 9), r.randint(1, 6)
        o = b + y
        if rd == o:
            continue
        p = F(rd, rd + o)
        if not (p <= F(1, 4) or p >= F(3, 4)):
            continue
        if rd > o:
            x, what, cond = rd - o, "빨간", "빨간 구슬 %d − (뺀 개수) = %d" % (rd, o)
            break
        x = o - rd
        if x < b:
            what, cond = "파란", "%d − (뺀 개수) + %d = %d" % (b, y, rd)
            break
    w = word(p)
    return dict(type="essay", prompt="빨간 구슬 %d개, 파란 구슬 %d개, 노란 구슬 %d개가 들어 있는 주머니에서 구슬 한 개를 꺼냅니다. 다음 물음에 답하시오.%s\n"
                "(1) 꺼낸 구슬이 빨간 구슬일 가능성을 '불가능하다, ~아닐 것 같다, 반반이다, ~일 것 같다, 확실하다' 중에서 골라 쓰시오.\n"
                "(2) %s 구슬만 몇 개 빼서 빨간 구슬이 나올 가능성이 '반반이다'가 되게 하려고 합니다. %s 구슬을 몇 개 빼야 합니까?" % (rd, b, y, ESS, what, what),
                answer="(1) %s (2) %d개" % (w, x), h=50,
                model="(1) 전체 %d개 중 빨간 구슬이 %d개로 %s으므로 '%s'. (2) 빨간 구슬의 수와 나머지 구슬의 수가 같아야 한다. %s이므로 %d개를 뺀다." % (rd + o, rd, "절반보다 적" if rd < o else "절반보다 많", w, cond, x),
                keyPoints=["빨간 구슬 %d개, 나머지 %d개" % (rd, o), "(1) %s" % w, "빨간 구슬 수 = 나머지 구슬 수", "(2) %d개" % x],
                rubric=[{"text": "전체 %d개 중 빨간 구슬이 %d개임을 비교함" % (rd + o, rd), "points": 2}, {"text": "(1) %s" % w, "points": 3},
                        {"text": "'반반이다'가 되려면 빨간 구슬과 나머지 구슬의 수가 같아야 함", "points": 3}, {"text": "(2) %d개" % x, "points": 2}],
                topic="가능성을 말로 나타내기", level="상")


def s16(r):
    labs = ["가", "나", "다"]
    col = r.choice(["빨간색", "파란색", "노란색"]); hi = r.choice([True, False])
    while True:
        sp = []
        for _ in range(3):
            n = r.choice([6, 8, 10, 12]); sp.append((r.randint(1, n - 1), n))
        ps = [F(a, n) for a, n in sp]
        a0, n0 = sp[0]
        if len(set(ps)) == 3 and len({n for a, n in sp}) >= 2 and a0 * 2 < n0 and all(p != F(1, 2) for p in ps) and sorted(range(3), key=lambda i: -sp[i][0]) != sorted(range(3), key=lambda i: -ps[i]):
            break
    order = [labs[i] for i in sorted(range(3), key=lambda i: -ps[i] if hi else ps[i])]
    x = n0 // 2 - a0
    assert F(a0 + x, n0) == F(1, 2)
    it = dict(type="essay", prompt="칸의 크기가 각각 똑같은 회전판 가, 나, 다의 전체 칸 수와 빨간색 칸 수를 나타낸 표입니다. 다음 물음에 답하시오.%s\n"
                "(1) 화살이 빨간색에 멈출 가능성이 %s 회전판부터 차례로 쓰시오.\n(2) 회전판 가에서 빨간색이 아닌 칸 몇 칸을 빨간색으로 다시 칠하여 빨간색에 멈출 가능성이 '반반이다'가 되게 하려고 합니다. 몇 칸을 칠해야 합니까?" % (ESS, "높은" if hi else "낮은"),
                table={"head": ["회전판", "가", "나", "다"], "rows": [["전체 칸 수(칸)"] + [str(n) for a, n in sp], ["빨간색 칸 수(칸)"] + [str(a) for a, n in sp]]},
                answer="(1) %s (2) %d칸" % (", ".join(order), x), h=56,
                model=("(1) 전체 칸 중 빨간색 칸이 차지하는 부분은 가 %s, 나 %s, 다 %s이다. 통분하여 비교하면 가능성이 %s 것부터 %s의 순서이다.\n"
                       "(2) '반반이다'가 되려면 빨간색 칸이 전체 %d칸의 반인 %d칸이어야 하므로 %d − %d = %d (칸)을 칠한다.")
                % (plain(ps[0]), plain(ps[1]), plain(ps[2]), "높은" if hi else "낮은", ", ".join(order), n0, n0 // 2, n0 // 2, a0, x),
                keyPoints=["가 %s, 나 %s, 다 %s" % tuple(plain(p) for p in ps), "(1) %s" % ", ".join(order), "빨간색이 %d칸이어야 함" % (n0 // 2), "(2) %d칸" % x],
                rubric=[{"text": "각 회전판에서 빨간색이 차지하는 부분을 분수(가 %s, 나 %s, 다 %s)로 나타내어 비교함" % tuple(plain(p) for p in ps), "points": 4},
                        {"text": "(1) %s" % ", ".join(order), "points": 3}, {"text": "빨간색 칸이 전체의 반인 %d칸이어야 함을 앎" % (n0 // 2), "points": 4},
                        {"text": "(2) %d칸" % x, "points": 3}],
                topic="가능성 비교와 회전판", level="최상")
    if col != "빨간색":
        for kk in ("prompt", "answer", "model"):
            it[kk] = it[kk].replace("빨간색", col)
        it["table"]["rows"] = [[c.replace("빨간색", col) for c in row] for row in it["table"]["rows"]]
        it["keyPoints"] = [c.replace("빨간색", col) for c in it["keyPoints"]]
        for rb in it["rubric"]:
            rb["text"] = rb["text"].replace("빨간색", col)
    return it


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
