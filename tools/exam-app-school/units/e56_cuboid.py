# -*- coding: utf-8 -*-
"""초5-08 직육면체 — ③ 응용·심화 (학교 단원평가형).
범위: 직육면체·정육면체의 면·모서리·꼭짓점, 면 사이의 평행·수직, 겨냥도, 전개도. (부피·겉넓이는 6학년 — 내지 않는다.)
규칙: 수치는 모두 식으로 계산하고, 문항마다 assert 로 한 번 더 다른 방법으로 확인한다."""
import itertools, math
from gx import *
import gx

META = dict(unit="e56-cuboid", tag="초5-08", title="직육면체", grade="초5")


def W(ans, cands, step=1):
    """오답 후보: 앞쪽은 흔한 실수 값, 뒤는 가까운 값으로 채운다(양수만)."""
    out = []
    for c in list(cands) + [ans + step * k for k in (1, -1, 2, -2, 3, -3, 4, 5, 6)]:
        if c > 0 and c != ans and c not in out: out.append(c)
    return out


# ───────────────────────── 직육면체 모형 (꼭짓점 8개 = (x, y, z), x 가로·y 세로(안쪽)·z 높이)
VS = list(itertools.product((0, 1), repeat=3))
ES = [(p, q) for p, q in itertools.combinations(VS, 2) if sum(a != b for a, b in zip(p, q)) == 1]
FS = [(ax, v) for ax in range(3) for v in (0, 1)]                       # 면 = (축, 값)
fverts = lambda f: [p for p in VS if p[f[0]] == f[1]]
NAME = {(0, 1, 1): "ㄱ", (0, 0, 1): "ㄴ", (1, 0, 1): "ㄷ", (1, 1, 1): "ㄹ", (0, 1, 0): "ㅁ", (0, 0, 0): "ㅂ", (1, 0, 0): "ㅅ", (1, 1, 0): "ㅇ"}
HID = (0, 1, 0)                                                         # 겨냥도에서 보이지 않는 꼭짓점
assert len(VS) == 8 and len(ES) == 12 and len(FS) == 6


def fname(f):
    """면의 이름: 꼭짓점을 둘레를 따라 도는 순서로."""
    vs = fverts(f); order = [vs[0]]
    while len(order) < 4:
        for p in vs:
            if p not in order and sum(a != b for a, b in zip(p, order[-1])) == 1: order.append(p); break
    k = min(range(4), key=lambda i: "ㄱㄴㄷㄹㅁㅂㅅㅇ".index(NAME[order[i]])); order = order[k:] + order[:k]
    return "".join(NAME[p] for p in order)


def frel(f, g):
    n = len(set(fverts(f)) & set(fverts(g)))
    return {4: "같음", 0: "평행", 2: "수직"}[n]


COUNT = dict(면=len(FS), 모서리=len(ES), 꼭짓점=len(VS),
             수직면=sum(frel(FS[0], g) == "수직" for g in FS), 평행면=sum(frel(FS[0], g) == "평행" for g in FS),
             평행쌍=sum(frel(f, g) == "평행" for f, g in itertools.combinations(FS, 2)),
             꼭짓점모서리=sum(VS[0] in e for e in ES), 꼭짓점면=sum(VS[0] in fverts(f) for f in FS),
             보이는모서리=sum(HID not in e for e in ES), 안보이는모서리=sum(HID in e for e in ES),
             보이는면=sum(HID not in fverts(f) for f in FS), 안보이는면=sum(HID in fverts(f) for f in FS),
             보이는꼭짓점=7, 안보이는꼭짓점=1, 같은길이=4)
assert (COUNT["수직면"], COUNT["평행쌍"], COUNT["보이는모서리"], COUNT["안보이는모서리"], COUNT["보이는면"]) == (4, 3, 9, 3, 3)


def fig_cuboid(a, b, c, names=False, dims=None, ribbon=False, parts=None):
    """겨냥도. dims = ('8 cm', '5 cm', '4 cm') (가로, 세로, 높이 글자). parts = ('x', n) 이면 가로로 n칸, ('z', n) 이면 위로 n층 나눈 선."""
    m = max(a, b, c); L = lambda d: 30 + 62 * d / m
    w, h, dp = L(a), L(c), L(b) * 0.55; dx, dy = dp * math.cos(math.radians(38)), dp * math.sin(math.radians(38))
    padl, padt = (46 if dims else 30), 16; Wd, Hd = w + dx + padl + 34, h + dy + padt + 26
    P = lambda p: (padl + p[0] * w + p[1] * dx, padt + dy + (1 - p[2]) * h - p[1] * dy)
    ln = lambda p, q, dash=False, sw=1.3: '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="%s"%s/>' % (P(p) + P(q) + (sw, ' stroke-dasharray="3 2"' if dash else ""))
    body = [ln(p, q, HID in (p, q), 1.0 if HID in (p, q) else 1.3) for p, q in ES]
    if ribbon:
        for p, q in [((.5, 0, 1), (.5, 1, 1)), ((0, .5, 1), (1, .5, 1)), ((.5, 0, 0), (.5, 0, 1)), ((1, .5, 0), (1, .5, 1))]:
            body.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#777" stroke-width="3"/>' % (P(p) + P(q)))
        cx, cy = P((.5, .5, 1)); body.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="#fff" stroke="#111"/>' % (cx, cy))
    if parts:
        ax, n = parts
        for i in range(1, n):
            t = i / n
            segs = [((t, 0, 0), (t, 0, 1)), ((t, 0, 1), (t, 1, 1))] if ax == "x" else [((0, 0, t), (1, 0, t)), ((1, 0, t), (1, 1, t))]
            body += [ln(p, q, False, 1.0) for p, q in segs]
    if names:
        off = {"ㄱ": (-5, -5), "ㄴ": (-9, 2), "ㄷ": (5, 12), "ㄹ": (8, -3), "ㅁ": (9, -4), "ㅂ": (-8, 9), "ㅅ": (0, 13), "ㅇ": (9, 6)}
        for p, nm in NAME.items():
            x, y = P(p); body.append('<text x="%.1f" y="%.1f" font-size="10.5" text-anchor="middle">%s</text>' % (x + off[nm][0], y + off[nm][1], nm))
    if dims:
        x, y = P((.5, 0, 0)); body.append('<text x="%.1f" y="%.1f" font-size="9.5" text-anchor="middle">%s</text>' % (x, y + 12, dims[0]))
        x, y = P((1, .5, 0)); body.append('<text x="%.1f" y="%.1f" font-size="9.5" text-anchor="start">%s</text>' % (x + 5, y + 8, dims[1]))
        x, y = P((0, 0, .5)); body.append('<text x="%.1f" y="%.1f" font-size="9.5" text-anchor="end">%s</text>' % (x - 4, y + 3, dims[2]))
    return gx._svg(int(Wd), int(Hd), "".join(body))


# ───────────────────────── 전개도 (정수 좌표의 직사각형들. y 는 아래로)
def net_edges(rects):
    """단위 선분마다 몇 개의 직사각형에 쓰였는지 센다 → {(x, y, 'h'|'v'): 횟수}."""
    cnt = {}
    for x, y, w, h in rects:
        for i in range(w):
            for yy in (y, y + h): cnt[(x + i, yy, "h")] = cnt.get((x + i, yy, "h"), 0) + 1
        for j in range(h):
            for xx in (x, x + w): cnt[(xx, y + j, "v")] = cnt.get((xx, y + j, "v"), 0) + 1
    return cnt


def net_perimeter(rects): return sum(1 for v in net_edges(rects).values() if v == 1)


def fig_net(rects, texts=(), marks=(), box=(200, 120)):
    """전개도 그림. 잘린 선은 실선, 접는 선은 점선. texts = [(x, y, 글자)] 면 가운데 글자, marks = [(x, y, 글자, anchor)] 길이 글자."""
    xs = [r[0] for r in rects] + [r[0] + r[2] for r in rects]; ys = [r[1] for r in rects] + [r[1] + r[3] for r in rects]
    s = min((box[0] - 50) / (max(xs) - min(xs)), (box[1] - 30) / (max(ys) - min(ys)))
    X = lambda x: 25 + (x - min(xs)) * s; Y = lambda y: 15 + (y - min(ys)) * s
    b = []
    for (x, y, d), c in sorted(net_edges(rects).items()):
        x2, y2 = (x + 1, y) if d == "h" else (x, y + 1)
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="%s" stroke-linecap="square"%s/>' % (X(x), Y(y), X(x2), Y(y2), 1.3 if c == 1 else 0.9, "" if c == 1 else ' stroke-dasharray="2.5 2"'))
    for x, y, t in texts: b.append('<text x="%.1f" y="%.1f" font-size="10.5" text-anchor="middle">%s</text>' % (X(x), Y(y) + 3.5, t))
    for x, y, t, anc in marks: b.append('<text x="%.1f" y="%.1f" font-size="9" text-anchor="%s">%s</text>' % (X(x), Y(y) + 3, anc, t))
    return gx._svg(int(X(max(xs)) + 25), int(Y(max(ys)) + 15), "".join(b))


ROLL = {(1, 0): lambda U, D, N, S, E, Wt: (Wt, E, N, S, U, D), (-1, 0): lambda U, D, N, S, E, Wt: (E, Wt, N, S, D, U),
        (0, 1): lambda U, D, N, S, E, Wt: (N, S, D, U, E, Wt), (0, -1): lambda U, D, N, S, E, Wt: (S, N, U, D, E, Wt)}


def fold(cells):
    """정육면체 전개도(칸 목록)를 접는다: 주사위를 칸 위로 굴려 각 칸에 닿는 면 번호를 구한다. 면 번호 f 의 맞은편은 f ^ 1."""
    face = {cells[0]: 1}; st = {cells[0]: (0, 1, 2, 3, 4, 5)}; todo = [cells[0]]
    while todo:
        c = todo.pop()
        for d, fn in ROLL.items():
            n = (c[0] + d[0], c[1] + d[1])
            if n in cells and n not in st: st[n] = fn(*st[c]); face[n] = st[n][1]; todo.append(n)
    return face


def cube_net(r):
    """정육면체 전개도 하나(칸 6개)와 마주 보는 칸 짝 3쌍."""
    kind = r.choice(["141", "141", "231", "222", "33"])
    if kind == "141": cells = [(i, 1) for i in range(4)] + [(r.randint(0, 3), 0), (r.randint(0, 3), 2)]
    elif kind == "231": cells = [(0, 0), (1, 0), (1, 1), (2, 1), (3, 1), (r.randint(1, 3), 2)]
    elif kind == "222": cells = [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 2)]
    else: cells = [(0, 0), (1, 0), (2, 0), (2, 1), (3, 1), (4, 1)]
    if r.random() < .5: mx = max(c[0] for c in cells); cells = [(mx - x, y) for x, y in cells]
    if r.random() < .5: my = max(c[1] for c in cells); cells = [(x, my - y) for x, y in cells]
    f = fold(cells); assert len(set(f.values())) == 6, "전개도가 아님"
    assert net_perimeter([(x, y, 1, 1) for x, y in cells]) == 14
    cells = sorted(cells, key=lambda c: (c[1], c[0]))
    opp = {c: next(d for d in cells if f[d] == f[c] ^ 1) for c in cells}
    if kind == "141":   # 다른 방법으로 확인: 한 줄로 놓인 4칸은 하나 건너 마주 보고, 위·아래 날개끼리 마주 본다
        row = sorted(c for c in cells if c[1] == 1); flaps = [c for c in cells if c[1] != 1]
        assert opp[row[0]] == row[2] and opp[row[1]] == row[3] and opp[flaps[0]] == flaps[1]
    return cells, opp


def q1(r):   # 하 · 직육면체의 뜻과 구성 요소
    C = COUNT
    S = [("면", "면은 %d개입니다.", C["면"], 8), ("모", "모서리는 %d개입니다.", C["모서리"], 8), ("꼭", "꼭짓점은 %d개입니다.", C["꼭짓점"], 12),
         ("수", "한 면과 수직인 면은 %d개입니다.", C["수직면"], 2), ("평", "서로 평행한 면은 모두 %d쌍입니다.", C["평행쌍"], 2),
         ("만", "한 꼭짓점에서 만나는 모서리는 %d개입니다.", C["꼭짓점모서리"], 4), ("길", "길이가 같은 모서리는 %d개씩 있습니다.", C["같은길이"], 3),
         ("겨", "겨냥도에서 보이지 않는 모서리는 %d개입니다.", C["안보이는모서리"], 4), ("꼭면", "한 꼭짓점에서 만나는 면은 %d개입니다.", C["꼭짓점면"], 2)]
    want_false = r.random() < .6
    picks = r.sample(S, 5); key = picks[0]
    stmts = [(t % (bad if (i == 0) == want_false else good), ((i == 0) != want_false)) for i, (_, t, good, bad) in enumerate(picks)]
    for (txt, truth), (_, t, good, bad) in zip(stmts, picks): assert truth == (txt == t % good)
    right = stmts[0][0]; wrongs = [s for s, _ in stmts[1:]]
    return mcfix(r, 4, "하", "직육면체의 구성 요소", "가로, 세로, 높이가 모두 다른 직육면체에 대한 설명으로 %s 것은 어느 것입니까?" % ("옳지 않은" if want_false else "옳은"), right, wrongs,
                 "직육면체: 면 6개, 모서리 12개, 꼭짓점 8개. 한 면과 수직인 면 4개, 평행한 면 3쌍, 길이가 같은 모서리 4개씩.")


def q2(r):   # 하 · 모서리의 길이의 합
    if r.random() < .5:
        a, b, c = r.sample(range(3, 13), 3); ans = sum({0: a, 1: b, 2: c}[[i for i in range(3) if p[i] != q[i]][0]] for p, q in ES)
        assert ans == 4 * (a + b + c)
        return mc(r, 4, "하", "모든 모서리의 길이의 합", "가로가 %d cm, 세로가 %d cm, 높이가 %d cm인 직육면체의 모든 모서리의 길이의 합은 몇 cm입니까?" % (a, b, c), ans,
                  W(ans, [a + b + c, 2 * (a + b + c), 3 * (a + b + c), 6 * (a + b + c), ans + 4, ans - 4, ans + 8], 2), "길이가 같은 모서리가 4개씩: (%d + %d + %d) × 4 = %d." % (a, b, c, ans))
    e = r.randint(4, 15); S = len(ES) * e; assert S // 12 == e
    return mc(r, 4, "하", "정육면체의 모서리", "모든 모서리의 길이의 합이 %d cm인 정육면체가 있습니다. 이 정육면체의 한 모서리의 길이는 몇 cm입니까?" % S, e,
              W(e, [S // 6 if S % 6 == 0 else e + 5, S // 8 if S % 8 == 0 else e + 3, S // 4 if S // 4 < 40 else e + 7, e + 1, e - 1, e + 2]), "정육면체의 모서리 12개는 길이가 모두 같다: %d ÷ 12 = %d." % (S, e))


def q3(r):   # 하 · 겨냥도에서 보이는 것, 보이지 않는 것
    C = COUNT
    items = r.sample([("보이는 모서리의 수", C["보이는모서리"]), ("보이지 않는 모서리의 수", C["안보이는모서리"]), ("보이는 면의 수", C["보이는면"]), ("보이지 않는 면의 수", C["안보이는면"]),
                      ("보이는 꼭짓점의 수", C["보이는꼭짓점"]), ("보이지 않는 꼭짓점의 수", C["안보이는꼭짓점"])], 3)
    (n1, v1), (n2, v2), (n3, v3) = items
    op = r.choice(["합", "차"])
    if op == "합": ans = v1 + v2 + v3; ask = "㉠, ㉡, ㉢의 합"; how = "%d + %d + %d = %d" % (v1, v2, v3, ans)
    else:
        if v1 + v2 <= v3: return q3(r)
        ans = v1 + v2 - v3; ask = "㉠과 ㉡의 합에서 ㉢을 뺀 수"; how = "%d + %d - %d = %d" % (v1, v2, v3, ans)
    return mc(r, 5, "하", "직육면체의 겨냥도", "직육면체의 겨냥도를 그렸습니다. %s는 얼마입니까?" % ask, ans,
              W(ans, [ans + 3, ans - 3, ans + 1, ans - 1, ans + 2, ans - 2, 12, 6]), "㉠ %d, ㉡ %d, ㉢ %d이므로 %s." % (v1, v2, v3, how),
              box={"title": None, "lines": ["㉠ %s" % n1, "㉡ %s" % n2, "㉢ %s" % n3]})


def q4(r):   # 중 · 면 사이의 관계 (겨냥도 그림)
    a, b, c = r.choice([(7, 4, 5), (6, 5, 4), (8, 4, 4), (6, 4, 6), (7, 5, 3)]); fig = fig_cuboid(a, b, c, names=True)
    f = r.choice(FS); par = [g for g in FS if frel(f, g) == "평행"]; perp = [g for g in FS if frel(f, g) == "수직"]
    assert len(par) == 1 and len(perp) == 4 and par[0] == (f[0], 1 - f[1])
    kind = r.choice(["수직아님", "평행", "꼭짓점"])
    if kind == "꼭짓점":
        v = r.choice([p for p in VS if p != HID]); meet = [g for g in FS if v in fverts(g)]; no = [g for g in FS if v not in fverts(g)]
        assert len(meet) == 3 and len(no) == 3
        right = "면 " + fname(r.choice(no)); wr_ = ["면 " + fname(g) for g in meet] + ["꼭짓점 %s에서 만나는 면은 3개입니다." % NAME[v]]
        it = mcfix(r, 5, "중", "꼭짓점에서 만나는 면", "다음 직육면체에서 꼭짓점 %s에서 만나는 면이 아닌 것은 어느 것입니까?" % NAME[v], right, ["면 " + fname(g) for g in meet] + ["면 " + fname(next(g for g in no if "면 " + fname(g) != right))][:0] + ["없습니다."],
                   "꼭짓점 %s을(를) 포함하는 면은 %s의 3개뿐이다." % (NAME[v], ", ".join("면 " + fname(g) for g in meet)), fig=fig)
        return it
    if kind == "평행":
        right = "면 " + fname(par[0])
        return mcfix(r, 5, "중", "평행한 면", "다음 직육면체에서 면 %s과 평행한 면은 어느 것입니까?" % fname(f), right, ["면 " + fname(g) for g in perp],
                     "면 %s과 마주 보는(만나지 않는) 면은 면 %s이다." % (fname(f), fname(par[0])), fig=fig)
    right = "면 " + fname(par[0])
    return mcfix(r, 5, "중", "수직인 면", "다음 직육면체에서 면 %s과 수직인 면이 아닌 것은 어느 것입니까?" % fname(f), right, ["면 " + fname(g) for g in perp],
                 "면 %s과 만나는 면 4개는 모두 수직이고, 마주 보는 면 %s은 평행하다." % (fname(f), fname(par[0])), fig=fig)


def q5(r):   # 중 · 모서리의 길이의 합에서 한 모서리 구하기
    a, b, c = r.sample(range(3, 14), 3); S = 4 * (a + b + c)
    if r.random() < .5:
        assert S // 4 - a - b == c
        return mc(r, 5, "중", "모서리의 길이 구하기", "모든 모서리의 길이의 합이 %d cm인 직육면체가 있습니다. 이 직육면체의 가로가 %d cm, 세로가 %d cm일 때, 높이는 몇 cm입니까?" % (S, a, b), c,
                  W(c, [S - 4 * a - 4 * b if S - 4 * a - 4 * b < 60 else c + 4, S // 4 - a, S // 4 - b, a + b, c + 2, c - 2, c + 1, c - 1]), "%d ÷ 4 = %d이 가로, 세로, 높이의 합이다. %d - %d - %d = %d." % (S, S // 4, S // 4, a, b, c))
    rest = r.choice([4, 6, 8, 10, 12]); L = S + rest; assert (L - rest) // 4 - a - c == b
    return mc(r, 5, "중", "모서리의 길이 구하기", "길이가 %d cm인 철사를 잘라 가로가 %d cm, 높이가 %d cm인 직육면체의 모서리를 모두 만들었더니 철사가 %d cm 남았습니다. 이 직육면체의 세로는 몇 cm입니까? (단, 철사를 겹치거나 이은 부분의 길이는 생각하지 않습니다.)" % (L, a, c, rest), b,
              W(b, [L // 4 - a - c if L % 4 == 0 else b + 3, S // 4 - a, S // 4 - c, b + rest // 2, b + 1, b - 1, b + 2, b - 2]), "쓴 철사는 %d cm. %d ÷ 4 = %d, %d - %d - %d = %d." % (S, S, S // 4, S // 4, a, c, b))


def q6(r):   # 중 · 정육면체의 전개도에서 마주 보는 면
    cells, opp = cube_net(r); names = list("가나다라마바"); lab = dict(zip(cells, names))
    target = r.choice(cells); ans = lab[opp[target]]
    fig = fig_net([(x, y, 1, 1) for x, y in cells], texts=[(x + .5, y + .5, lab[(x, y)]) for x, y in cells], box=(175, 120))
    perp = [lab[c] for c in cells if c not in (target, opp[target])]; assert len(perp) == 4
    stem = r.choice(["다음 전개도를 접어 정육면체를 만들었을 때, 면 %s와 평행한 면은 어느 것입니까?", "다음 전개도를 접어 정육면체를 만들었을 때, 면 %s와 수직인 면이 아닌 것은 어느 것입니까?"]) % lab[target]
    ch = ["면 " + n for n in names if n != lab[target]]
    it = mcfix(r, 5, "중", "전개도에서 마주 보는 면", stem, "면 " + ans, ["면 " + n for n in perp], "접으면 면 %s와 면 %s가 마주 본다. 나머지 네 면은 면 %s와 수직이다." % (lab[target], ans, lab[target]), shuffle=False, fig=fig)
    it["choices"] = ch; it["answer"] = str(ch.index("면 " + ans) + 1); it["fixed"] = True
    return it


def q7(r):   # 중 · 보기 합답형: 정육면체와 직육면체
    e = r.randint(3, 9); C = COUNT
    pool = [("관", "정육면체는 직육면체라고 할 수 있습니다.", True), ("관", "직육면체는 정육면체라고 할 수 있습니다.", False),
            ("수", "정육면체와 직육면체는 면, 모서리, 꼭짓점의 수가 각각 같습니다.", True), ("수", "정육면체는 직육면체보다 모서리의 수가 더 많습니다.", False),
            ("합", "한 모서리의 길이가 %d cm인 정육면체의 모든 모서리의 길이의 합은 %d cm입니다." % (e, C["모서리"] * e), True),
            ("합", "한 모서리의 길이가 %d cm인 정육면체의 모든 모서리의 길이의 합은 %d cm입니다." % (e, C["꼭짓점"] * e), False),
            ("면", "직육면체의 면은 6개가 모두 합동입니다.", False), ("면", "정육면체의 면은 6개가 모두 합동인 정사각형입니다.", True),
            ("직", "직육면체에서 서로 만나는 두 면은 수직입니다.", True), ("직", "직육면체에서 한 면과 수직인 면은 %d개입니다." % C["평행쌍"], C["평행쌍"] == C["수직면"]),
            ("겨", "직육면체의 겨냥도에서 보이지 않는 면은 %d개입니다." % C["안보이는면"], True), ("겨", "직육면체의 겨냥도에서 보이는 모서리는 %d개입니다." % (C["모서리"] - 4), C["모서리"] - 4 == C["보이는모서리"])]
    while True:
        st = r.sample(pool, 4)
        if len({k for k, _, _ in st}) == 4 and 1 <= sum(t for _, _, t in st) <= 3: break
    return bogi(r, 5, "중", "정육면체와 직육면체", "정육면체와 직육면체에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은 어느 것입니까?", [(s, t) for _, s, t in st],
                "정육면체는 직육면체이지만 직육면체가 모두 정육면체인 것은 아니다. 면 6, 모서리 12, 꼭짓점 8은 같다.")


def q8(r):   # 중 · 겨냥도에서 보이는 모서리의 길이
    a, b, c = r.sample(range(3, 12), 3); ln_ = lambda e: (a, b, c)[[i for i in range(3) if e[0][i] != e[1][i]][0]]
    vis = sum(ln_(e) for e in ES if HID not in e); hid = sum(ln_(e) for e in ES if HID in e)
    assert vis == 3 * (a + b + c) and hid == a + b + c
    kind = r.choice(["보이는", "차", "보이지않는"])
    if kind == "보이는": ans = vis; ask = "보이는 모서리의 길이의 합"; how = "보이는 모서리는 9개: (%d + %d + %d) × 3 = %d." % (a, b, c, ans)
    elif kind == "차": ans = vis - hid; ask = "보이는 모서리의 길이의 합과 보이지 않는 모서리의 길이의 합의 차"; how = "보이는 모서리의 합 %d, 보이지 않는 모서리의 합 %d, 차 %d." % (vis, hid, ans)
    else: ans = hid; ask = "점선으로 그린 모서리의 길이의 합"; how = "점선으로 그리는 모서리는 가로, 세로, 높이가 하나씩: %d + %d + %d = %d." % (a, b, c, ans)
    return mc(r, 5, "중", "겨냥도와 모서리의 길이", "다음은 직육면체의 겨냥도입니다. %s은 몇 cm입니까?" % ask, ans,
              W(ans, [x for x in (vis, hid, 2 * (a + b + c), 4 * (a + b + c)) if x != ans] + [ans + a, ans - a if ans > a else ans + c], 2), how, fig=fig_cuboid(a, b, c, dims=("%d cm" % a, "%d cm" % b, "%d cm" % c)))


def q9(r):   # 중상 · 주사위의 전개도
    cells, opp = cube_net(r)
    pairs = []
    for c in cells:
        if (opp[c], c) not in pairs: pairs.append((c, opp[c]))
    assert len(pairs) == 3
    nums = r.sample([(1, 6), (2, 5), (3, 4)], 3); val = {}; unk = []
    for (c1, c2), (n1, n2) in zip(pairs, nums):
        if r.random() < .5: n1, n2 = n2, n1
        if r.random() < .5: c1, c2 = c2, c1
        val[c1] = n1; val[c2] = n2; unk.append(c2)
    assert all(val[c] + val[opp[c]] == 7 for c in cells) and sorted(val.values()) == [1, 2, 3, 4, 5, 6]
    unk = sorted(unk, key=lambda c: (c[1], c[0])); sym = dict(zip(unk, "㉠㉡㉢"))
    fig = fig_net([(x, y, 1, 1) for x, y in cells], texts=[(x + .5, y + .5, sym.get((x, y), str(val[(x, y)]))) for x, y in cells], box=(175, 120))
    A, B, C_ = (val[u] for u in unk)
    kind = r.choice(["곱", "합차"])
    if kind == "곱": ans = A * C_; ask = "㉠과 ㉢에 알맞은 눈의 수의 곱"; alt = [A * B, B * C_, (7 - A) * (7 - C_), A + C_]
    else: ans = A * B + C_; ask = "㉠과 ㉡에 알맞은 눈의 수의 곱에 ㉢에 알맞은 눈의 수를 더한 값"; alt = [A * C_ + B, B * C_ + A, A + B + C_, (7 - A) * (7 - B) + (7 - C_)]
    return mc(r, 6, "중상", "주사위의 전개도", "다음은 주사위의 전개도입니다. 주사위에서 서로 마주 보는 두 면의 눈의 수의 합은 7입니다. %s은 얼마입니까?" % ask, ans,
              W(ans, alt), "마주 보는 면을 찾으면 ㉠ = %d, ㉡ = %d, ㉢ = %d." % (A, B, C_), fig=fig)


def q10(r):  # 중상 · 정육면체로 자르기 / 쌓기
    if r.random() < .5:
        while True:
            a, b, c = r.sample(range(5, 19), 3)
            if min(a, b, c) != a: break
        e = min(a, b, c); ans = 12 * e
        assert all(e <= d for d in (a, b, c)) and any(e + 1 > d for d in (a, b, c))
        return mc(r, 6, "중상", "가장 큰 정육면체", "가로가 %d cm, 세로가 %d cm, 높이가 %d cm인 직육면체 모양의 나무토막을 잘라 가장 큰 정육면체를 한 개 만들려고 합니다. 만든 정육면체의 모든 모서리의 길이의 합은 몇 cm입니까?" % (a, b, c), ans,
                  W(ans, [12 * max(a, b, c), 4 * (a + b + c), 12 * sorted((a, b, c))[1], 8 * e, 6 * e, 4 * e], 12), "정육면체의 한 모서리는 가장 짧은 모서리인 %d cm이다. %d × 12 = %d." % (e, e, ans))
    e = r.choice([2, 3, 4, 5]); p, q, s = r.sample(range(2, 7), 3); ans = 4 * e * (p + q + s)
    assert ans == sum(4 * d for d in (e * p, e * q, e * s))
    return mc(r, 6, "중상", "정육면체를 쌓아 만든 직육면체", "한 모서리의 길이가 %d cm인 정육면체 모양의 상자를 가로로 %d개, 세로로 %d개씩 놓고 %d층으로 빈틈없이 쌓아 직육면체를 만들었습니다. 만든 직육면체의 모든 모서리의 길이의 합은 몇 cm입니까?" % (e, p, q, s), ans,
              W(ans, [4 * (p + q + s), e * (p + q + s), 12 * e * p * q * s if p * q * s < 9 else ans + 4 * e, 12 * e, ans + 4 * e, ans - 4 * e, 2 * e * (p + q + s)], 4 * e),
              "가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체이다. (%d + %d + %d) × 4 = %d." % (e * p, e * q, e * s, e * p, e * q, e * s, ans))


def q11(r):  # 상 · 전개도의 둘레
    if r.random() < .55:
        while True:
            a, b, c = r.sample(range(2, 10), 3)
            if 2 * a + 2 * b <= 26 and max(a, b, c) <= 3 * min(a, b, c) + 1: break
        k = r.choice([0, 2])                                   # 날개(위·아래 면)를 붙이는 자리: 가로가 a 인 옆면
        xs = [0, a, a + b, 2 * a + b]; x0 = xs[k]
        rects = [(0, b, a, c), (a, b, b, c), (a + b, b, a, c), (2 * a + b, b, b, c), (x0, 0, a, b), (x0, b + c, a, b)]
        ans = net_perimeter(rects); assert ans == 4 * a + 8 * b + 2 * c
        marks = [(x0 + a / 2, -0.7, "%d cm" % a, "middle"), (x0 + a + 0.4, b / 2, "%d cm" % b, "start"), (2 * a + 2 * b + 0.4, b + c / 2, "%d cm" % c, "start")]
        return mc(r, 6, "상", "직육면체의 전개도의 둘레", "다음은 직육면체의 전개도입니다. 이 전개도의 둘레는 몇 cm입니까?", ans,
                  W(ans, [4 * (a + b + c), 4 * a + 4 * b + 2 * c, 4 * a + 8 * b + 4 * c, 2 * (2 * a + 2 * b) + 2 * (c + 2 * b), 8 * a + 4 * b + 2 * c, ans + 2 * b, ans - 2 * a if ans > 2 * a else ans + 5], 2),
                  "둘레에는 %d cm인 선분이 4개, %d cm인 선분이 8개, %d cm인 선분이 2개 있다. %d + %d + %d = %d." % (a, b, c, 4 * a, 8 * b, 2 * c, ans), fig=fig_net(rects, marks=marks, box=(215, 125)))
    cells, opp = cube_net(r); e = r.randint(3, 9); n = net_perimeter([(x, y, 1, 1) for x, y in cells]); P = n * e; ans = 12 * e
    assert n == 14 and 6 * 4 - 2 * 5 == n                      # 면 6개의 변 24개 중 맞붙은 곳 5군데(변 10개)를 뺀다
    return mc(r, 6, "상", "정육면체의 전개도의 둘레", "다음은 어떤 정육면체의 전개도입니다. 이 전개도의 둘레가 %d cm일 때, 정육면체의 모든 모서리의 길이의 합은 몇 cm입니까?" % P, ans,
              W(ans, [P, P - 2 * e, 6 * e, 14 * e + 12, 24 * e, 10 * e, ans + e, ans - e], e), "전개도의 둘레는 한 모서리의 14배이다. %d ÷ 14 = %d, %d × 12 = %d." % (P, e, e, ans),
              fig=fig_net([(x, y, 1, 1) for x, y in cells], box=(165, 112)))


def q12(r):  # 상 · 조건을 모두 만족하는 직육면체
    while True:
        b = r.randint(3, 9); m = r.choice([2, 3]); k = r.randint(1, 5); a = m * b; c = b + k; S = 4 * (a + b + c)
        if len({a, b, c}) == 3 and S <= 200: break
    sols = [(m * y, y, y + k) for y in range(1, 60) if 4 * (m * y + y + y + k) == S]; assert sols == [(a, b, c)]
    ask, ans = r.choice([("가로", a), ("높이", c), ("가장 긴 모서리의 길이와 가장 짧은 모서리의 길이의 차", max(a, b, c) - min(a, b, c))])
    return mc(r, 6, "상", "조건에 맞는 직육면체", "다음 조건을 모두 만족하는 직육면체가 있습니다. 이 직육면체의 %s는 몇 cm입니까?" % ask, ans,
              W(ans, [x for x in (a, b, c, S // 4, b + 1, a - b) if x != ans] + [ans + 2, ans - 2]),
              "가로, 세로, 높이의 합은 %d ÷ 4 = %d (cm). 높이에서 %d cm를 빼면 세로의 %d배가 %d cm이므로 세로 %d cm, 가로 %d cm, 높이 %d cm." % (S, S // 4, k, m + 2, S // 4 - k, b, a, c),
              box={"title": "조건", "lines": ["(가) 모든 모서리의 길이의 합은 %d cm입니다." % S, "(나) 가로는 세로의 %d배입니다." % m, "(다) 높이는 세로보다 %d cm 더 깁니다." % k]})


def s1(r):   # 중 · 단답: 두 면으로 직육면체 알아내기
    a, b, c = r.sample(range(3, 15), 3); ans = 4 * (a + b + c)
    boxes = {tuple(sorted(t)) for t in itertools.product(range(1, 20), repeat=3) if len(set(t)) == 3 and {a, b} <= set(t) and {a, c} <= set(t)}
    assert boxes == {tuple(sorted((a, b, c)))}
    return short(6, "중", "면의 모양으로 모서리 알기", "어떤 직육면체에는 가로가 %d cm, 세로가 %d cm인 직사각형 모양의 면과 가로가 %d cm, 세로가 %d cm인 직사각형 모양의 면이 있습니다. 이 직육면체의 모든 모서리의 길이의 합은 몇 cm인지 구하시오." % (a, b, a, c),
                 "%d cm" % ans, "세 모서리의 길이는 %d cm, %d cm, %d cm이다. (%d + %d + %d) × 4 = %d." % (a, b, c, a, b, c, ans), accept=[str(ans), "%dcm" % ans], unit="cm")


def s2(r):   # 중상 · 서술: 정육면체와 모서리의 길이의 합이 같은 직육면체
    while True:
        e = r.randint(5, 12); a, b = r.sample(range(3, 16), 2); c = 3 * e - a - b
        if c >= 2 and len({a, b, c}) == 3 and c <= 20: break
    assert 4 * (a + b + c) == 12 * e
    return essay(8, "중상", "모서리의 길이의 합이 같은 두 도형",
                 "한 모서리의 길이가 %d cm인 정육면체와 모든 모서리의 길이의 합이 같은 직육면체가 있습니다. 이 직육면체의 가로가 %d cm, 세로가 %d cm일 때, 높이는 몇 cm인지 풀이 과정을 쓰고 답을 구하시오." % (e, a, b),
                 "%d cm" % c, [("정육면체의 모든 모서리의 길이의 합 %d cm를 구함" % (12 * e), 3), ("직육면체의 가로, 세로, 높이의 합 %d cm를 구함" % (3 * e), 3), ("높이 %d cm" % c, 2)],
                 "정육면체의 모든 모서리의 길이의 합은 %d × 12 = %d (cm)입니다.\n직육면체는 길이가 같은 모서리가 4개씩이므로 가로, 세로, 높이의 합은 %d ÷ 4 = %d (cm)입니다.\n높이는 %d - %d - %d = %d (cm)입니다." % (e, 12 * e, 12 * e, 3 * e, 3 * e, a, b, c), lines=36)


def s3(r):   # 상 · 서술: 상자를 묶은 끈의 길이
    while True:
        a, b, c = r.sample(range(6, 31, 2), 3); d = r.choice([15, 20, 25, 30]); L = 2 * a + 2 * b + 4 * c + d
        if a > b and L <= 250: break
    loop1 = 2 * (a + c); loop2 = 2 * (b + c); assert loop1 + loop2 + d == L and (L - d - 2 * a - 2 * b) // 4 == c
    return essay(10, "상", "상자를 묶은 끈의 길이",
                 "그림과 같이 가로가 %d cm, 세로가 %d cm인 직육면체 모양의 상자를 끈으로 묶었습니다. 매듭을 묶는 데 사용한 끈이 %d cm이고, 사용한 끈의 길이가 모두 %d cm일 때, 상자의 높이는 몇 cm인지 풀이 과정을 쓰고 답을 구하시오. (단, 끈은 상자의 모서리와 평행하게 한 바퀴씩 둘렀습니다.)" % (a, b, d, L),
                 "%d cm" % c, [("끈이 지나간 자리는 가로 2번, 세로 2번, 높이 4번임을 앎", 4), ("높이 4번의 길이 %d cm를 구함" % (4 * c), 4), ("높이 %d cm" % c, 2)],
                 "끈은 길이가 %d cm인 부분을 2번, %d cm인 부분을 2번, 높이와 같은 부분을 4번 지나갑니다.\n매듭을 뺀 끈의 길이는 %d - %d = %d (cm)입니다.\n높이의 4배는 %d - %d - %d = %d (cm)이므로 높이는 %d ÷ 4 = %d (cm)입니다." % (a, b, L, d, L - d, L - d, 2 * a, 2 * b, 4 * c, 4 * c, c),
                 fig=fig_cuboid(a, b, c, dims=("%d cm" % a, "%d cm" % b, ""), ribbon=True), lines=38)


def s4(r):   # 최상 · 서술: 주사위를 이어 붙인 직육면체의 겉면
    n = r.randint(3, 6); row = r.random() < .5; big = r.random() < .5; total = sum(range(1, 7)); assert total == 21
    mid = total - 7
    if row:
        # 양 끝 주사위는 한 면씩(눈 h1, h2), 가운데 주사위는 마주 보는 두 면(합 7)이 가려진다
        alls = [total * n - 7 * (n - 2) - h1 - h2 for h1 in range(1, 7) for h2 in range(1, 7)]
        ans = max(alls) if big else min(alls); h = 1 if big else 6; assert ans == mid * (n - 2) + 2 * (total - h)
        fig = fig_cuboid(n, 1, 1, parts=("x", n))
        stem = "마주 보는 두 면의 눈의 수의 합이 7인 주사위 %d개를 그림과 같이 한 줄로 이어 붙여 직육면체 모양을 만들었습니다. 주사위끼리 맞닿은 면은 겉에서 보이지 않습니다." % n
        q1_ = "(1) 양 끝이 아닌 주사위 한 개에서, 맞닿지 않은 네 면의 눈의 수의 합을 구하시오."
        q2_ = "(2) 만든 직육면체의 겉면(바닥에 닿은 면도 포함)에 있는 눈의 수의 합이 가장 %s 때의 합을 구하시오." % ("클" if big else "작을")
        model = "(1) 주사위 한 개의 눈의 수의 합은 1 + 2 + 3 + 4 + 5 + 6 = 21입니다. 양 끝이 아닌 주사위는 마주 보는 두 면이 가려지므로 21 - 7 = 14입니다.\n(2) 양 끝이 아닌 주사위 %d개의 합은 14 × %d = %d로 정해져 있습니다.\n양 끝의 주사위는 한 면씩 가려지므로, 가려지는 면의 눈이 %d일 때 합이 가장 %s. 한 개의 합은 21 - %d = %d입니다.\n따라서 %d + %d × 2 = %d입니다." % (n - 2, n - 2, mid * (n - 2), h, "큽니다" if big else "작습니다", h, total - h, mid * (n - 2), total - h, ans)
        rub = [("주사위 한 개의 눈의 수의 합 21을 구함", 2), ("(1) 14", 3), ("양 끝 주사위에서 가려지는 눈이 %d이어야 함을 설명함" % h, 5), ("(2) %d" % ans, 4)]
    else:
        # 맨 위 주사위는 아랫면 하나(눈 h), 나머지는 윗면과 아랫면(합 7)이 가려진다
        alls = [total * n - 7 * (n - 1) - hb for hb in range(1, 7)]
        ans = max(alls) if big else min(alls); h = 1 if big else 6; assert ans == mid * (n - 1) + total - h
        fig = fig_cuboid(1, 1, n, parts=("z", n))
        stem = "마주 보는 두 면의 눈의 수의 합이 7인 주사위 %d개를 그림과 같이 바닥에서부터 위로 쌓아 직육면체 모양을 만들었습니다. 주사위끼리 맞닿은 면과 바닥에 닿은 면은 보이지 않습니다." % n
        q1_ = "(1) 맨 위의 주사위가 아닌 주사위 한 개에서, 보이는 네 면의 눈의 수의 합을 구하시오."
        q2_ = "(2) 보이는 모든 면의 눈의 수의 합이 가장 %s 때의 합을 구하시오." % ("클" if big else "작을")
        model = "(1) 주사위 한 개의 눈의 수의 합은 1 + 2 + 3 + 4 + 5 + 6 = 21입니다. 맨 위가 아닌 주사위는 마주 보는 윗면과 아랫면이 가려지므로 21 - 7 = 14입니다.\n(2) 맨 위가 아닌 주사위 %d개의 합은 14 × %d = %d로 정해져 있습니다.\n맨 위의 주사위는 아랫면만 가려지므로, 아랫면의 눈이 %d일 때 합이 가장 %s. 맨 위 주사위의 합은 21 - %d = %d입니다.\n따라서 %d + %d = %d입니다." % (n - 1, n - 1, mid * (n - 1), h, "큽니다" if big else "작습니다", h, total - h, mid * (n - 1), total - h, ans)
        rub = [("주사위 한 개의 눈의 수의 합 21을 구함", 2), ("(1) 14", 3), ("맨 위 주사위에서 가려지는 눈이 %d이어야 함을 설명함" % h, 5), ("(2) %d" % ans, 4)]
    return essay(14, "최상", "주사위를 이어 붙인 모양의 겉면", stem + " 물음에 답하시오. (풀이 과정을 쓰시오.)\n" + q1_ + "\n" + q2_, "(1) 14  (2) %d" % ans, rub, model, fig=fig, lines=50)


import re

FIG_K = 0.62   # 그림 크기 배율 — A4 한 쪽(1~9번 / 10~16번)에 들어가도록 줄인다
FIG_KX = {}   # 번호(0부터)별 따로 줄일 배율 — 넘침이 잦은 자리


def _shrink(items, k=None):
    k = FIG_K if k is None else k
    def sc(m): return '%s="%gmm"' % (m.group(1), round(float(m.group(2)) * k, 1))
    for i, it in enumerate(items):
        kk = FIG_KX.get(i, k)
        if not it.get("figure") or kk == 1: continue
        g = re.sub(r'(width|height)="([\d.]+)mm"', lambda m: '%s="%gmm"' % (m.group(1), round(float(m.group(2)) * kk, 1)), it["figure"], count=2)
        fk = min(1 / kk, 1.6) * 0.9   # 그림을 줄여도 글자는 인쇄 7.5pt 안팎으로 남긴다
        it["figure"] = re.sub(r'font-size="([\d.]+)"', lambda m: 'font-size="%g"' % round(float(m.group(1)) * fk, 1), g)
    return items


def build(r, ver):
    items = [q1(r), q2(r), q3(r), q4(r), q5(r), q6(r), q7(r), q8(r), q9(r), q10(r), q11(r), q12(r), s1(r), s2(r), s3(r), s4(r)]
    return spread_answers(r, _shrink(items))
