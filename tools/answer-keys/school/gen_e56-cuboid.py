#!/usr/bin/env python3
"""초5-08 직육면체 ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 4).
정육면체 전개도는 코드로 실제로 '접어서'(3차원 좌표) 마주 보는 면·겹치는 선분을 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


def mcp(r, ans, wrong, lo=0, hi=None, fmt=None, step=1):
    """수 보기: 학생이 실제로 하는 실수 오답(wrong)을 먼저 쓰고, 모자라는 쪽은 정답 ± step 으로 채운다. 정답 자리는 _bmc 가 고르게 정한다."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    W = [w for w in dict.fromkeys(wrong) if ok(w)]
    fill = [v for i in range(1, 40) for v in (ans - step * i, ans + step * i) if ok(v)]
    return _bmc(r, ans, W + fill, fmt=fmt, lo=lo, hi=hi)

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


META = dict(unit="e56-cuboid", tag="초5-08", title="직육면체", grade="초5")
ESS = " (풀이 과정을 쓰시오.)"
HANG = "ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ"


# ------------------------------------------------------------------ 정육면체 전개도 엔진
def _add(p, q): return tuple(a + b for a, b in zip(p, q))
def _neg(p): return tuple(-a for a in p)


def fold(cells):
    """cells: {(i,j)} → {cell: (O,U,V,N)} 또는 None(정육면체가 안 됨). 점 (i+u, j+v) ↦ O + uU + vV, N = 바깥 방향."""
    cells = set(cells)
    st = min(cells)
    fr = {st: ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, -1))}
    todo = [st]
    while todo:
        c = todo.pop()
        O, U, V, N = fr[c]
        i, j = c
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d = (i + di, j + dj)
            if d not in cells or d in fr:
                continue
            if di == 1:
                fr[d] = (_add(O, U), _neg(N), V, U)
            elif di == -1:
                fr[d] = (_add(O, _neg(N)), N, V, _neg(U))
            elif dj == 1:
                fr[d] = (_add(O, V), U, _neg(N), V)
            else:
                fr[d] = (_add(O, _neg(N)), U, N, _neg(V))
            todo.append(d)
    if len(fr) != 6 or len({f[3] for f in fr.values()}) != 6:
        return None
    return fr


def pmap(fr, cell, u, v):
    O, U, V, N = fr[cell]
    return tuple(O[k] + u * U[k] + v * V[k] for k in range(3))


def _norm(cells):
    mi, mj = min(i for i, j in cells), min(j for i, j in cells)
    return frozenset((i - mi, j - mj) for i, j in cells)


def all_nets():
    seen, out = set(), []
    level = {frozenset([(0, 0)])}
    for _ in range(5):
        nxt = set()
        for s in level:
            for (i, j) in s:
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    c = (i + d[0], j + d[1])
                    if c not in s:
                        nxt.add(_norm(s | {c}))
        level = nxt
    for s in level:
        if fold(s) and s not in seen:
            seen.add(s); out.append(sorted(s))
    return sorted(out)


NETS = all_nets()
assert len(NETS) > 11      # 고정 방향 전개도(회전·뒤집기 포함)
ALLNETS = NETS
for _s in ALLNETS:                                    # 접은 각 면의 네 꼭짓점이 정육면체 꼭짓점이고, 면이 6개 모두 다르게 덮이는지
    _fr = fold(_s)
    assert len({frozenset(pmap(_fr, c, u, v) for u in (0, 1) for v in (0, 1)) for c in _s}) == 6
    for c in _s:
        assert all(0 <= x <= 1 for u in (0, 1) for v in (0, 1) for x in pmap(_fr, c, u, v))
FREE = set()
for s in ALLNETS:                                     # 서로 다른 모양 11가지인지 확인
    forms = []
    pts = list(s)
    for _ in range(4):
        pts = [(j, -i) for i, j in pts]
        forms.append(_norm(pts)); forms.append(_norm([(-i, j) for i, j in pts]))
    FREE.add(min(tuple(sorted(f)) for f in forms))
assert len(FREE) == 11, len(FREE)
# 인쇄 2쪽에 들어가도록 세로로 긴 방향은 빼고 가로로 긴 방향(세로 3칸 이하)만 쓴다 — 11가지 모양은 그대로 다 나온다
NETS = [s for s in ALLNETS if max(j for i, j in s) <= max(i for i, j in s)]
assert len({min(tuple(sorted(f)) for f in ([_norm([(j, -i) for i, j in s]), _norm(s), _norm([(-i, j) for i, j in s]), _norm([(i, -j) for i, j in s]), _norm([(j, i) for i, j in s]), _norm([(-j, i) for i, j in s]), _norm([(-i, -j) for i, j in s]), _norm([(-j, -i) for i, j in s])])) for s in NETS}) == 11


def boundary(cells):
    """바깥 둘레를 한 바퀴 도는 점 목록(14개)과 각 점의 바깥쪽 방향."""
    cells = set(cells)
    segs = []
    for (i, j) in cells:
        for (di, dj), (p, q) in (((1, 0), ((i + 1, j), (i + 1, j + 1))), ((-1, 0), ((i, j), (i, j + 1))),
                                 ((0, 1), ((i, j + 1), (i + 1, j + 1))), ((0, -1), ((i, j), (i + 1, j)))):
            if (i + di, j + dj) not in cells:
                segs.append((p, q, (i, j), (di, dj)))
    adj = {}
    for s in segs:
        adj.setdefault(s[0], []).append(s); adj.setdefault(s[1], []).append(s)
    assert all(len(v) == 2 for v in adj.values())
    start = min(adj)
    order, prev, cur = [start], None, start
    used = set()
    while True:
        s = [x for x in adj[cur] if id(x) not in used][0]
        used.add(id(s))
        nxt = s[1] if s[0] == cur else s[0]
        if nxt == start:
            break
        order.append(nxt); cur = nxt
    assert len(order) == len(segs) == 14
    out = {}
    for p in order:
        ox = sum(s[3][0] for s in adj[p]); oy = sum(s[3][1] for s in adj[p])
        out[p] = (ox, oy)
    seginfo = {frozenset((s[0], s[1])): s[2] for s in segs}
    return order, out, seginfo


def net_svg(cells, cs=26, labels=None, pts=None, edge=None):
    cells = list(cells)
    W = (max(i for i, j in cells) + 1) * cs; H = (max(j for i, j in cells) + 1) * cs
    m = 14
    g = []
    for (i, j) in cells:
        g.append('<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="#000" stroke-width="1"/>' % (m + i * cs, m + j * cs, cs, cs))
    if labels:
        for c, t in labels.items():
            g.append('<text x="%.1f" y="%.1f" font-size="12" text-anchor="middle">%s</text>' % (m + c[0] * cs + cs / 2, m + c[1] * cs + cs / 2 + 4, t))
    if pts:
        for p, (t, (ox, oy)) in pts.items():
            l = (ox * ox + oy * oy) ** .5 or 1
            g.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="middle">%s</text>' % (m + p[0] * cs + ox / l * 8, m + p[1] * cs + oy / l * 8 + 3.5, t))
    if edge:
        g.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="middle">%s</text>' % edge)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W + 2 * m, H + 2 * m, W + 2 * m, H + 2 * m, "".join(g)))


def opposite(fr, c):
    n = fr[c][3]
    return [d for d in fr if fr[d][3] == _neg(n)][0]


# ------------------------------------------------------------------ 직육면체 겨냥도
def cuboid_svg(a, b, c, lab=True, ribbon=False, knot=False, mw=150.0, mh=70.0):
    k = min(mw / (a + 0.45 * b), mh / (c + 0.3 * b), 14)
    dx, dy = 0.41 * k, 0.29 * k
    ox, oy = 36, 12 + b * dy + c * k
    P = lambda x, y, z: (ox + k * x + dx * y, oy - k * z - dy * y)
    L = lambda p, q, dash=False, w=1: '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="%s"%s/>' % (p + q + (w, ' stroke-dasharray="3,2"' if dash else ""))
    vis = [((0, 0, 0), (a, 0, 0)), ((a, 0, 0), (a, 0, c)), ((a, 0, c), (0, 0, c)), ((0, 0, c), (0, 0, 0)),
           ((0, 0, c), (0, b, c)), ((a, 0, c), (a, b, c)), ((a, 0, 0), (a, b, 0)), ((0, b, c), (a, b, c)), ((a, b, c), (a, b, 0))]
    hid = [((0, b, 0), (0, 0, 0)), ((0, b, 0), (a, b, 0)), ((0, b, 0), (0, b, c))]
    assert len(vis) == 9 and len(hid) == 3
    g = [L(P(*p), P(*q)) for p, q in vis] + [L(P(*p), P(*q), True) for p, q in hid]
    if ribbon:
        h = b / 2.0; m = a / 2.0
        for p, q in [((0, h, c), (a, h, c)), ((a, h, c), (a, h, 0)), ((m, 0, c), (m, b, c)), ((m, 0, c), (m, 0, 0))]:
            g.append(L(P(*p), P(*q), False, 2.2))
        if knot:
            X, Y = P(m, h, c)
            g.append('<ellipse cx="%.1f" cy="%.1f" rx="6" ry="3.2" fill="none" stroke="#000" stroke-width="1.4" transform="rotate(-25 %.1f %.1f)" />' % (X - 6, Y - 3, X - 6, Y - 3))
            g.append('<ellipse cx="%.1f" cy="%.1f" rx="6" ry="3.2" fill="none" stroke="#000" stroke-width="1.4" transform="rotate(25 %.1f %.1f)" />' % (X + 6, Y - 3, X + 6, Y - 3))
    t = []
    if lab:
        x1, y1 = P(a / 2.0, 0, 0); t.append((x1, y1 + 13, "%dcm" % a))
        x2, y2 = P(a, b / 2.0, 0); t.append((x2 + 16, y2 + 6, "%dcm" % b))
        x3, y3 = P(0, 0, c / 2.0); t.append((x3 - 17, y3 + 4, "%dcm" % c))
    g += ['<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle">%s</text>' % z for z in t]
    W, H = P(a, b, 0)[0] + 34, oy + 18
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H, W, H, "".join(g))


def dims(r, lo=2, hi=12):
    while True:
        a, b, c = r.randint(lo, hi), r.randint(lo, hi), r.randint(lo, hi)
        if len({a, b, c}) == 3 and a > b:
            return a, b, c


# ------------------------------------------------------------------ 선택형
def q1(r):
    cnt = {"면": 6, "모서리": 12, "꼭짓점": 8}
    x, y = r.sample(["면", "모서리", "꼭짓점"], 2)
    op = r.choice(["+", "×", "−"]) if cnt[x] > cnt[y] else r.choice(["+", "×"])
    f = {"+": lambda p, q: p + q, "×": lambda p, q: p * q, "−": lambda p, q: p - q}[op]
    solid = r.choice(["직육면체", "정육면체"])
    ans = f(cnt[x], cnt[y])
    wrong = []
    for cx in (6, 8, 12, 4):
        for cy in (6, 8, 12, 4):
            v = f(cx, cy)
            if v > 0:
                wrong.append(v)
    r.shuffle(wrong)
    ch, a = mcp(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%s의 %s의 수와 %s의 수를 각각 구하여 (%s의 수) %s (%s의 수)를 계산하면 얼마입니까?" % (solid, x, y, x, op, y),
                choices=ch, answer=a, why="면 6개, 모서리 12개, 꼭짓점 8개이므로 %d %s %d = %d." % (cnt[x], op, cnt[y], ans), topic="직육면체의 구성 요소", level="하")


TRUE_S = ["직육면체는 면이 6개입니다.", "정육면체는 직육면체라고 할 수 있습니다.", "직육면체에서 서로 평행한 면은 3쌍입니다.",
          "직육면체에서 한 면과 수직인 면은 4개입니다.", "직육면체의 한 꼭짓점에서 만나는 면은 3개입니다.", "정육면체는 모서리의 길이가 모두 같습니다.",
          "직육면체의 면은 모두 직사각형입니다.", "직육면체의 겨냥도에서 보이지 않는 모서리는 3개입니다.", "직육면체의 한 꼭짓점에서 만나는 모서리는 3개입니다.",
          "직육면체의 겨냥도에서 보이는 면은 3개입니다."]
FALSE_S = ["직육면체는 정육면체라고 할 수 있습니다.", "직육면체에서 서로 평행한 면은 4쌍입니다.", "직육면체에서 한 면과 수직인 면은 2개입니다.",
           "직육면체의 겨냥도에서 보이는 모서리는 8개입니다.", "직육면체의 꼭짓점은 6개입니다.", "직육면체의 한 꼭짓점에서 만나는 면은 4개입니다.",
           "직육면체의 겨냥도에서 보이지 않는 꼭짓점은 2개입니다.", "직육면체의 모서리는 8개입니다.", "직육면체에서 서로 평행한 두 면은 만납니다."]


def q2(r):
    ts = r.sample(TRUE_S, 4); f = r.choice(FALSE_S)
    pos = _pick(r, range(5))
    ch = ts[:pos] + [f] + ts[pos:]
    return dict(type="mc", prompt="직육면체와 정육면체에 대한 설명으로 옳지 않은 것은?", choices=ch, answer=str(pos + 1),
                why="면 6개·모서리 12개·꼭짓점 8개, 평행한 면 3쌍, 한 면과 수직인 면 4개, 겨냥도에서 보이는 모서리 9개·보이지 않는 모서리 3개·보이지 않는 꼭짓점 1개.",
                topic="직육면체와 정육면체의 성질", level="하")


def q3(r):
    a, b, c = dims(r, 3, 12)
    s = a + b + c
    ans = 4 * s
    ch, an = mcp(r, ans, [2 * s, 3 * s, s, 6 * s, 4 * s + 4], lo=0)
    return dict(type="mc", prompt="오른쪽과 같이 가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체의 모든 모서리의 길이의 합은 몇 cm입니까?" % (a, b, c), figure=cuboid_svg(a, b, c), choices=ch, answer=an,
                why="길이가 %d cm, %d cm, %d cm인 모서리가 4개씩: (%d + %d + %d) × 4 = %d (cm)." % (a, b, c, a, b, c, ans), topic="모서리의 길이의 합", level="하")


def q4(r):
    a, b, c = dims(r, 3, 12)
    s = a + b + c
    kind = r.choice(["보이는", "보이지 않는"])
    ans = 3 * s if kind == "보이는" else s
    ch, an = mcp(r, ans, [s, 3 * s, 4 * s, 2 * s, 3 * s - a, s + a, 4 * s - a - b], lo=0)
    return dict(type="mc", prompt="오른쪽은 가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체의 겨냥도입니다. 겨냥도에서 %s 모서리의 길이의 합은 몇 cm입니까?" % (a, b, c, kind), figure=cuboid_svg(a, b, c), choices=ch, answer=an,
                why="보이는 모서리 9개는 %d cm, %d cm, %d cm가 3개씩, 보이지 않는 모서리 3개는 하나씩이다. 답 %d cm." % (a, b, c, ans), topic="겨냥도", level="하")


FACE = "가나다라마바"


def q5(r):
    net = r.choice(NETS)
    fr = fold(net)
    cells = list(net); r.shuffle(cells)
    lab = {c: FACE[k] for k, c in enumerate(cells)}
    c0 = r.choice(cells)
    op = opposite(fr, c0)
    kind = r.choice(["평행한", "수직이 아닌"])
    others = sorted([lab[c] for c in cells if c != c0])
    # 수직인 면 = 마주 보는 면을 뺀 4개 → '평행한 면' = '수직이 아닌 면(자기 빼고)' = 마주 보는 면
    for c in cells:
        if c != c0:
            dot = sum(p * q for p, q in zip(fr[c][3], fr[c0][3]))
            assert (dot == 0) == (c != op)
    ch = ["면 " + x for x in others]
    ans = "면 " + lab[op]
    return dict(type="mc", prompt="오른쪽 전개도를 접어서 정육면체를 만들 때, 면 %s와 %s 면은 어느 것입니까?" % (lab[c0], kind),
                figure=net_svg(net, labels=lab), choices=ch, answer=note(str(ch.index(ans) + 1)),
                why="접었을 때 면 %s와 마주 보는 면은 면 %s이다. 나머지 4개의 면은 면 %s와 수직이다." % (lab[c0], lab[op], lab[c0]), topic="정육면체의 전개도", level="중")


def q6(r):
    s = r.randint(3, 15)
    L = 12 * s
    kind = r.choice(["한 면의 둘레", "한 꼭짓점에서 만나는 모서리의 길이의 합"])
    ans = 4 * s if kind == "한 면의 둘레" else 3 * s
    ch, an = mcp(r, ans, [s, 4 * s, 3 * s, 2 * s, 6 * s, L // 4 + 1], lo=0)
    return dict(type="mc", prompt="모든 모서리의 길이의 합이 %d cm인 정육면체가 있습니다. 이 정육면체의 %s%s 몇 cm입니까?" % (L, kind, "는" if kind.endswith("둘레") else "은"), choices=ch, answer=an,
                why="정육면체의 모서리는 12개이므로 한 모서리는 %d ÷ 12 = %d (cm). 답 %d cm." % (L, s, ans), topic="정육면체의 모서리", level="중")


def q7(r):
    a, b, c = dims(r, 8, 30)
    kn = r.choice([10, 15, 20, 25, 30])
    ans = 2 * a + 2 * b + 4 * c + kn
    ch, an = mcp(r, ans, [2 * a + 2 * b + 4 * c, 2 * a + 2 * b + 2 * c + kn, 4 * a + 4 * b + 4 * c + kn, 2 * a + 2 * b + 4 * c + 2 * kn, a + b + 2 * c + kn], lo=0)
    return dict(type="mc", prompt="오른쪽과 같이 가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체 모양의 상자를 끈으로 둘러 묶었습니다. 매듭을 짓는 데 %d cm를 사용했다면, 사용한 끈은 모두 몇 cm입니까?" % (a, b, c, kn),
                figure=cuboid_svg(a, b, c, lab=False, ribbon=True, knot=True), choices=ch, answer=an,
                why="끈은 가로 2번, 세로 2번, 높이 4번을 지난다: %d × 2 + %d × 2 + %d × 4 + %d = %d (cm)." % (a, b, c, kn, ans), topic="끈의 길이", level="중")


def net_perim(net):
    order, _, _ = boundary(net)
    return len(order)


def q8(r):
    net = r.choice(NETS)
    s = r.randint(3, 20)
    assert net_perim(net) == 14
    ans = 14 * s
    ch, an = mcp(r, ans, [12 * s, 24 * s, 10 * s, 16 * s, 6 * s], lo=0)
    return dict(type="mc", prompt="한 모서리의 길이가 %d cm인 정육면체의 전개도를 오른쪽과 같이 그렸습니다. 이 전개도의 둘레는 몇 cm입니까?" % s,
                figure=net_svg(net), choices=ch, answer=an,
                why="전개도의 둘레에는 길이가 %d cm인 선분이 14개 있다: %d × 14 = %d (cm)." % (s, s, ans), topic="정육면체 전개도의 둘레", level="중")


# 직육면체 전개도 (직사각형 6개)
def cuboid_net(r, a, b, c):
    """가운데 세로줄: 윗면(a×b) · 앞면(a×c) · 아랫면(a×b) · 뒷면(a×c). 옆면(b×c) 2개는 앞면/뒷면의 왼쪽·오른쪽에 붙인다."""
    col = [(0, 0, a, b), (0, b, a, c), (0, b + c, a, b), (0, 2 * b + c, a, c)]
    ys = {"앞": b, "뒤": 2 * b + c}
    lpos, rpos = r.choice([("앞", "앞"), ("앞", "뒤"), ("뒤", "앞"), ("뒤", "뒤")])
    rects = col + [(-b, ys[lpos], b, c), (a, ys[rpos], b, c)]
    return rects


def rect_perim(rects):
    tot = sum(2 * (w + h) for x, y, w, h in rects)
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            x1, y1, w1, h1 = rects[i]; x2, y2, w2, h2 = rects[j]
            if x1 + w1 == x2 or x2 + w2 == x1:
                tot -= 2 * max(0, min(y1 + h1, y2 + h2) - max(y1, y2))
            if y1 + h1 == y2 or y2 + h2 == y1:
                tot -= 2 * max(0, min(x1 + w1, x2 + w2) - max(x1, x2))
    return tot


def perim_brute(rects):
    """단위 격자로 다시 세기: 칸의 변 중 이웃이 없는 것의 개수."""
    cells = set()
    for x, y, w, h in rects:
        for i in range(x, x + w):
            for j in range(y, y + h):
                assert (i, j) not in cells
                cells.add((i, j))
    return sum(1 for (i, j) in cells for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + d[0], j + d[1]) not in cells)


def rects_svg(rects, labs):
    x0 = min(x for x, y, w, h in rects); y0 = min(y for x, y, w, h in rects)
    X1 = max(x + w for x, y, w, h in rects); Y1 = max(y + h for x, y, w, h in rects)
    k = min(190.0 / (X1 - x0), 112.0 / (Y1 - y0), 9)
    m, mt = 30, 16
    g = ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#000"/>' % (m + (x - x0) * k, mt + (y - y0) * k, w * k, h * k) for x, y, w, h in rects]
    for (x, y, t, anc) in labs:
        if anc == "top":                                  # 윗변 위 글자: 선에서 5픽셀 위(배율과 상관없이)
            g.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="middle">%s</text>' % (m + (x - x0) * k, mt + (y - y0) * k - 5, t))
            continue
        g.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="%s">%s</text>' % (m + (x - x0) * k + {"start": 3, "end": -3}.get(anc, 0), mt + (y - y0) * k + 3.5, anc, t))
    W, H = (X1 - x0) * k + 2 * m, (Y1 - y0) * k + mt + 6
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W, H, W, H, "".join(g))


def q9(r):
    a, b, c = dims(r, 3, 9)
    rects = cuboid_net(r, a, b, c)
    p = rect_perim(rects)
    assert p == perim_brute(rects)
    labs = [(a / 2.0, -2, "%dcm" % a, "middle"), (-1.2, b / 2.0 + 1, "%dcm" % b, "end"), (-1.2, b + c / 2.0 + 1, "", "end")]
    # 앞면 오른쪽 옆에 높이 표시
    # 높이(c)는 면 한가운데가 아니라 왼쪽 옆면의 바깥 세로 변 옆에 적는다(면 가운데 글자는 어느 변의 길이인지 알 수 없다)
    labs = [(a / 2.0, 0, "%dcm" % a, "top"), (a, b / 2.0, "%dcm" % b, "start"), (-b, rects[4][1] + c / 2.0, "%dcm" % c, "end")]
    assert p == 2 * a + 8 * b + 4 * c
    ch, an = mcp(r, p, [4 * (a + b + c), 2 * (a + b + c) * 2 + 2 * a, p - 2 * a, p + 2 * b, p - 2 * c, 2 * (a + 2 * b) + 2 * (2 * b + 2 * c)], lo=0)
    return dict(type="mc", prompt="가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체의 전개도를 오른쪽과 같이 그렸습니다. 이 전개도의 둘레는 몇 cm입니까?" % (a, b, c),
                figure=rects_svg(rects, labs), choices=ch, answer=an,
                why="전개도의 둘레에는 %d cm인 선분이 2개, %d cm인 선분이 8개, %d cm인 선분이 4개 있다: %d × 2 + %d × 8 + %d × 4 = %d (cm)." % (a, b, c, a, b, c, p),
                topic="직육면체 전개도의 둘레", level="중상")


def q10(r):
    while True:
        net = r.choice(NETS)
        fr = fold(net)
        cells = list(net)
        # 마주 보는 면의 합이 7이 되게 눈을 정한다
        pairs, used = [], set()
        for c in cells:
            if c not in used:
                o = opposite(fr, c); used |= {c, o}; pairs.append((c, o))
        vals = r.sample([(1, 6), (2, 5), (3, 4)], 3)
        num = {}
        for (c, o), (x, y) in zip(pairs, vals):
            if r.random() < .5:
                x, y = y, x
            num[c], num[o] = x, y
        u1, u2 = r.sample(cells, 2)
        if opposite(fr, u1) != u2:
            break
    assert all(num[c] + num[opposite(fr, c)] == 7 for c in cells)
    lab = {c: ("㉠" if c == u1 else "㉡" if c == u2 else str(num[c])) for c in cells}
    kind = r.choice(["합", "곱"])
    f = (lambda x, y: x + y) if kind == "합" else (lambda x, y: x * y)
    ans = f(num[u1], num[u2])
    # 실수: 마주 보는 면이 아닌 옆 면을 보고 7에서 뺀 경우
    wrong = []
    for c in cells:
        if c not in (u1, u2):
            wrong.append(f(7 - num[c], num[u2])); wrong.append(f(num[u1], 7 - num[c]))
    wrong += [f(7 - num[u1], 7 - num[u2])]
    r.shuffle(wrong)
    ch, an = mcp(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="오른쪽은 마주 보는 면의 눈의 수의 합이 7인 주사위의 전개도입니다. ㉠과 ㉡에 알맞은 눈의 수의 %s은 얼마입니까?" % kind,
                figure=net_svg(net, cs=22, labels=lab), choices=ch, answer=an,
                why="㉠과 마주 보는 면은 %d, ㉡과 마주 보는 면은 %d이므로 ㉠ = %d, ㉡ = %d. 답 %d." % (num[opposite(fr, u1)], num[opposite(fr, u2)], num[u1], num[u2], ans),
                topic="주사위의 전개도", level="상")


def q11(r):
    while True:
        a, b, c = dims(r, 3, 15)
        if c > 0:
            break
    L = 4 * (a + b + c)
    sd = sorted([a, b, c])
    ans = 2 * (sd[1] + sd[2])
    ch, an = mcp(r, ans, [2 * (a + b), 2 * (sd[0] + sd[1]), 2 * (sd[0] + sd[2]), sd[1] * sd[2], 4 * sd[2], ans + 4], lo=0)
    if 2 * (a + b) == ans:
        pass
    return dict(type="mc", prompt="가로가 %d cm, 세로가 %d cm인 직육면체의 모든 모서리의 길이의 합이 %d cm입니다. 이 직육면체에서 가장 넓은 면의 둘레는 몇 cm입니까?" % (a, b, L),
                choices=ch, answer=an,
                why="높이는 %d ÷ 4 − %d − %d = %d (cm). 가장 넓은 면은 %d cm × %d cm인 면이므로 둘레는 (%d + %d) × 2 = %d (cm)." % (L, a, b, c, sd[2], sd[1], sd[2], sd[1], ans),
                topic="모서리의 길이와 면", level="상")


def q12(r):
    while True:
        net = r.choice(NETS)
        fr = fold(net)
        order, outd, seginfo = boundary(net)
        st = r.randrange(14)
        order = order[st:] + order[:st]
        if r.random() < .5:
            order = [order[0]] + order[1:][::-1]
        name = {p: HANG[k] for k, p in enumerate(order)}
        segs = [(order[k], order[(k + 1) % 14]) for k in range(14)]

        def e3(s):
            cell = seginfo[frozenset(s)]
            return frozenset(pmap(fr, cell, p[0] - cell[0], p[1] - cell[1]) for p in s)
        k0 = r.randrange(14)
        s0 = segs[k0]
        mate = [s for s in segs if s != s0 and e3(s) == e3(s0)]
        assert len(mate) == 1
        mate = mate[0]
        # 바로 옆 선분과 겹치는 것(꺾인 곳)은 너무 쉬우므로 가끔만
        adjacent = abs(segs.index(mate) - k0) in (1, 13)
        if not adjacent or r.random() < .2:
            break
    for s in segs:                                         # 모든 선분이 꼭 하나와 겹치는지
        assert sum(1 for t in segs if t != s and e3(t) == e3(s)) == 1
    nm = lambda s: "선분 " + name[s[0]] + name[s[1]]
    others = [s for s in segs if s not in (s0, mate)]
    r.shuffle(others)
    # 그럴듯한 오답: 꼭짓점 하나를 공유하거나 가까운 선분
    near = sorted(others, key=lambda s: min(abs(segs.index(s) - segs.index(mate)), 14 - abs(segs.index(s) - segs.index(mate))))
    opts, _an = bsorted(r, mate, near, key=segs.index)
    ch = [nm(s) for s in opts]
    pts = {p: (name[p], outd[p]) for p in order}
    return dict(type="mc", prompt="오른쪽 정육면체의 전개도를 접었을 때, %s과 겹치는 선분은 어느 것입니까?" % nm(s0),
                figure=net_svg(net, cs=28, pts=pts), choices=ch, answer=str(opts.index(mate) + 1),
                why="전개도를 접으면 %s은 %s과 만나 한 모서리가 된다." % (nm(s0), nm(mate)), topic="전개도에서 겹치는 선분", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a, b, c = dims(r, 3, 20)
        if (a + b + c) % 3 == 0:
            break
    ans = (a + b + c) // 3
    return dict(type="short", prompt="가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체와 모든 모서리의 길이의 합이 같은 정육면체가 있습니다. 이 정육면체의 한 모서리의 길이는 몇 cm인지 구하시오." % (a, b, c),
                answer=str(ans), accept=[str(ans), "%dcm" % ans, "%d cm" % ans], unit="cm",
                why="직육면체: (%d + %d + %d) × 4 = %d (cm). 정육면체: %d ÷ 12 = %d (cm)." % (a, b, c, 4 * (a + b + c), 4 * (a + b + c), ans), topic="모서리의 길이의 합", level="중")


def s14(r):
    a, b, c = dims(r, 4, 20)
    P = 3 * (a + b + c)
    return dict(type="essay", prompt="오른쪽 직육면체의 겨냥도에서 보이는 모서리의 길이의 합은 %d cm입니다. 가로가 %d cm, 세로가 %d cm일 때, 높이는 몇 cm인지 구하시오.%s" % (P, a, b, ESS),
                figure=cuboid_svg(a, b, c, lab=False, mw=90, mh=50), answer="%d cm" % c, h=36,
                model="보이는 모서리 9개에는 가로, 세로, 높이와 길이가 같은 모서리가 3개씩 있다. (가로 + 세로 + 높이) × 3 = %d이므로 가로 + 세로 + 높이 = %d ÷ 3 = %d. 높이 = %d − %d − %d = %d (cm)." % (P, P, P // 3, P // 3, a, b, c),
                keyPoints=["보이는 모서리는 세 길이가 3개씩", "가로 + 세로 + 높이 = %d" % (P // 3), "높이 %d cm" % c],
                rubric=[{"text": "보이는 모서리 9개가 가로·세로·높이와 같은 길이로 3개씩임을 앎", "points": 3},
                        {"text": "가로 + 세로 + 높이 = %d ÷ 3 = %d" % (P, P // 3), "points": 3},
                        {"text": "높이 %d cm" % c, "points": 2}],
                topic="겨냥도와 모서리", level="중상")


def s15(r):
    net = r.choice(NETS)
    s = r.randint(4, 25)
    P = 14 * s
    return dict(type="essay", prompt="오른쪽은 어떤 정육면체의 전개도이고, 이 전개도의 둘레는 %d cm입니다. 다음 물음에 답하시오.%s\n(1) 정육면체의 한 모서리의 길이는 몇 cm입니까?\n(2) 이 정육면체의 모든 모서리의 길이의 합은 몇 cm입니까?" % (P, ESS),
                figure=net_svg(net, cs=18), answer="(1) %d cm (2) %d cm" % (s, 12 * s), h=48,
                model="(1) 전개도의 둘레에는 한 모서리와 길이가 같은 선분이 14개 있으므로 %d ÷ 14 = %d (cm). (2) 정육면체의 모서리는 12개이므로 %d × 12 = %d (cm)." % (P, s, s, 12 * s),
                keyPoints=["둘레의 선분 14개", "(1) %d cm" % s, "모서리 12개", "(2) %d cm" % (12 * s)],
                rubric=[{"text": "전개도의 둘레가 모서리 길이의 14배임을 앎", "points": 3}, {"text": "(1) %d cm" % s, "points": 3},
                        {"text": "정육면체의 모서리가 12개임을 이용함", "points": 2}, {"text": "(2) %d cm" % (12 * s), "points": 2}],
                topic="전개도의 둘레와 모서리", level="상")


def s16(r):
    a, b, c = dims(r, 10, 30)
    k1 = r.choice([10, 15, 20, 25])
    L1 = 2 * a + 2 * b + 4 * c + k1
    s = r.randint(8, 25); k2 = r.choice([12, 15, 18, 20, 24])
    M = 8 * s + k2
    return dict(type="essay", prompt=("가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체 모양의 상자를 오른쪽과 같이 끈으로 둘러 묶었습니다. 다음 물음에 답하시오.%s\n"
                                      "(1) 매듭을 짓는 데 %d cm를 사용했다면, 사용한 끈은 모두 몇 cm입니까?\n"
                                      "(2) 같은 방법으로 정육면체 모양의 상자를 묶었더니 끈이 %d cm 들었고, 매듭에 %d cm를 사용했습니다. 이 정육면체의 한 모서리의 길이는 몇 cm입니까?") % (a, b, c, ESS, k1, M, k2),
                figure=cuboid_svg(a, b, c, lab=False, ribbon=True, knot=True, mw=110, mh=60), answer="(1) %d cm (2) %d cm" % (L1, s), h=56,
                model=("(1) 끈은 가로를 2번, 세로를 2번, 높이를 4번 지나므로 %d × 2 + %d × 2 + %d × 4 + %d = %d (cm).\n"
                       "(2) 정육면체는 모서리의 길이가 모두 같으므로 끈은 한 모서리 길이의 2 + 2 + 4 = 8배와 매듭의 합이다. (한 모서리) × 8 + %d = %d, (한 모서리) × 8 = %d, 한 모서리 = %d (cm).") % (a, b, c, k1, L1, k2, M, M - k2, s),
                keyPoints=["가로 2번·세로 2번·높이 4번", "(1) %d cm" % L1, "한 모서리 × 8 + %d = %d" % (k2, M), "(2) %d cm" % s],
                rubric=[{"text": "끈이 가로 2번, 세로 2번, 높이 4번을 지남을 앎", "points": 4}, {"text": "(1) %d cm" % L1, "points": 3},
                        {"text": "(2) (한 모서리) × 8 + %d = %d 의 식을 세움" % (k2, M), "points": 4}, {"text": "(2) %d cm" % s, "points": 3}],
                topic="끈으로 묶은 상자", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
