"""2층 초등팀(2026-12-22) 공용 도구 — e34-move(평면도형의 이동) · e56-est(수의 범위와 어림하기) · e56-cube(공간과 입체).
· 보기 번호 고르게(even), 수 보기 보충(mc2)
· 어림: 올림·버림·반올림을 Fraction 으로 계산 + 자릿수 문자열 방법으로 검산
· 도형의 이동: n×n 모눈 칸 집합의 8가지 이동(밀기 제외), 좌표 회전으로 검산, 디지털 숫자(7선분) 카드의 뒤집기·돌리기
· 쌓기나무: 높이 표(뒤→앞 줄, 왼→오른 칸) ↔ 3차원 칸 집합, 위·앞·옆 모양, 층별 모양, 겨냥 그림(등각), 그림만으로 높이가 하나로 정해지는지 전수 검사
"""
import itertools, math
from common import F, mc as _mc_common
from e56_util import svg, txt, ln, dec

GA = "가나다라마"
KO = "ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊ"


# ------------------------------------------------------------------ 보기
def mc2(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격'을 양쪽으로 보태 정답 자리가 한쪽에 몰리지 않게 한다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        lo = kw.get("lo")
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if lo is None or c > lo]
    return _mc_common(r, ans, wrong, **kw)


def make_even():
    pos = [0] * 5

    def even(f):
        def g(r):
            it = None
            for _try in range(200):
                it = f(r)
                if it.get("type") != "mc":
                    return it
                a = int(it["answer"]) - 1
                if pos[a] <= min(pos) + 1:
                    break
            pos[int(it["answer"]) - 1] += 1
            return it
        g.__name__ = f.__name__
        return g
    return even, pos


# ------------------------------------------------------------------ 어림 (e56-est)
MODES = ("올림", "버림", "반올림")
PLACE = {10: "십의 자리", 100: "백의 자리", 1000: "천의 자리", 10000: "만의 자리", F(1, 10): "소수 첫째 자리", F(1, 100): "소수 둘째 자리", 1: "일의 자리"}


def est(x, unit, mode):
    """x 를 mode(올림·버림·반올림)하여 unit 자리까지 나타낸 수 (Fraction). 양수만."""
    x, unit = F(x), F(unit)
    assert x >= 0
    q = x / unit
    fl = q.numerator // q.denominator
    if mode == "버림":
        k = fl
    elif mode == "올림":
        k = fl if q == fl else fl + 1
    else:
        k = (q + F(1, 2)).numerator // (q + F(1, 2)).denominator
    v = k * unit
    assert v == _est_digits(x, unit, mode), (x, unit, mode, v)
    return v


def _est_digits(x, unit, mode):
    """검산: 소수 6자리 문자열로 바꿔 자릿수 숫자로 직접 처리 (교과서 방법)."""
    n = F(x) * 10 ** 6
    assert n.denominator == 1
    s = str(n.numerator).rjust(14, "0")          # 정수부 8자리 + 소수부 6자리
    u = F(unit)
    # 남길 마지막 자리의 위치: 10^k 자리 → 정수부 끝에서 k번째 앞
    k = {F(10000): 4, F(1000): 3, F(100): 2, F(10): 1, F(1): 0, F(1, 10): -1, F(1, 100): -2}[u]
    cut = 8 - k                                   # s[:cut] 을 남긴다
    head, tail = s[:cut], s[cut:]
    base = int(head)
    if mode == "올림":
        base += 1 if int(tail) > 0 else 0
    elif mode == "반올림":
        base += 1 if tail[0] in "56789" else 0
    return F(base) * u


def nat_range(lo, lo_kind, hi, hi_kind, lim=100000):
    """lo 이상/초과, hi 이하/미만 인 자연수 목록 (전수)."""
    ok = lambda n: (n >= lo if lo_kind == "이상" else n > lo) and (n <= hi if hi_kind == "이하" else n < hi)
    return [n for n in range(1, int(hi) + 2) if ok(n)]


def in_range(x, lo, lo_kind, hi, hi_kind):
    return (x >= lo if lo_kind == "이상" else x > lo) and (x <= hi if hi_kind == "이하" else x < hi)


def numline_svg(lo, lo_kind, hi, hi_kind, ticks):
    """수직선: ticks(눈금 수 목록, 같은 간격) 위에 lo~hi 범위 표시. 이상·이하 ● / 초과·미만 ○. hi 가 None 이면 오른쪽으로, lo 가 None 이면 왼쪽으로 뻗는다."""
    W, x0, x1, y = 280, 22, 258, 42
    n = len(ticks)
    X = lambda v: x0 + (x1 - x0) * (ticks.index(v)) / (n - 1)
    b = ln(8, y, W - 8, y) + '<polygon points="%d,%d %d,%d %d,%d" fill="#000"/>' % (W - 8, y, W - 15, y - 3, W - 15, y + 3)
    b += '<polygon points="%d,%d %d,%d %d,%d" fill="#000"/>' % (8, y, 15, y - 3, 15, y + 3)
    for t in ticks:
        b += ln(X(t), y - 4, X(t), y + 4) + txt(X(t), y + 17, dec(t))
    yb = y - 18
    xl = X(lo) if lo is not None else 10
    xr = X(hi) if hi is not None else W - 10
    b += ln(xl, yb, xr, yb, w=2)
    for v, kind in ((lo, lo_kind), (hi, hi_kind)):
        if v is None:
            continue
        b += ln(X(v), yb, X(v), y, w=1)
        b += '<circle cx="%.1f" cy="%.1f" r="3.6" fill="%s" stroke="#000" stroke-width="1.3"/>' % (X(v), yb, "#000" if kind in ("이상", "이하") else "#fff")
    return svg(W, 66, b)


# ------------------------------------------------------------------ 도형의 이동 (e34-move)
# 칸 (r, c): r 은 위에서 아래로, c 는 왼쪽에서 오른쪽으로. n×n 모눈 전체를 움직인다.
OPS = {
    "I": lambda r, c, n: (r, c),
    "LR": lambda r, c, n: (r, n - 1 - c),          # 오른쪽(왼쪽)으로 뒤집기
    "UD": lambda r, c, n: (n - 1 - r, c),          # 위쪽(아래쪽)으로 뒤집기
    "R90": lambda r, c, n: (c, n - 1 - r),         # 시계 방향 90°
    "R180": lambda r, c, n: (n - 1 - r, n - 1 - c),
    "R270": lambda r, c, n: (n - 1 - c, r),        # 시계 방향 270° = 시계 반대 방향 90°
    "D1": lambda r, c, n: (c, r),                  # 대각선 뒤집기(문제에는 직접 안 나옴 · 오답용)
    "D2": lambda r, c, n: (n - 1 - c, n - 1 - r),
}
OPN = list(OPS)


def ap(cells, op, n):
    out = frozenset(OPS[op](r, c, n) for r, c in cells)
    assert out == _ap_xy(cells, op, n), op
    return out


def _ap_xy(cells, op, n):
    """검산: 칸 중심 좌표 (x 오른쪽 +, y 위쪽 +, 2배 해서 정수) 를 회전·대칭 식으로 옮긴다."""
    M = {"I": lambda x, y: (x, y), "LR": lambda x, y: (-x, y), "UD": lambda x, y: (x, -y), "R90": lambda x, y: (y, -x),
         "R180": lambda x, y: (-x, -y), "R270": lambda x, y: (-y, x), "D1": lambda x, y: (-y, -x), "D2": lambda x, y: (y, x)}[op]
    out = set()
    for r, c in cells:
        x, y = 2 * c - (n - 1), (n - 1) - 2 * r
        x2, y2 = M(x, y)
        out.add((((n - 1) - y2) // 2, (x2 + (n - 1)) // 2))
    return frozenset(out)


def seq(cells, ops, n):
    for o in ops:
        cells = ap(cells, o, n)
    return cells


def which(cells, res, n):
    """res 가 cells 에 어떤 한 번의 이동을 한 것과 같은지 (비대칭 도형이면 꼭 하나)."""
    hit = [o for o in OPN if ap(cells, o, n) == res]
    assert len(hit) == 1, hit
    return hit[0]


def norm(cells):
    mr = min(r for r, c in cells); mc_ = min(c for r, c in cells)
    return frozenset((r - mr, c - mc_) for r, c in cells)


def connected(cells):
    cells = set(cells)
    st = [next(iter(cells))]; seen = set(st)
    while st:
        r, c = st.pop()
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (r + d[0], c + d[1])
            if p in cells and p not in seen:
                seen.add(p); st.append(p)
    return len(seen) == len(cells)


def rand_shape(r, n=3, kmin=4, kmax=6):
    """n×n 모눈 안의 이어진 칸 모양 — 8가지 이동 결과가 (자리를 무시해도) 모두 다른 비대칭 모양만."""
    allc = [(i, j) for i in range(n) for j in range(n)]
    while True:
        k = r.randint(kmin, kmax)
        cells = frozenset(r.sample(allc, k))
        if not connected(cells):
            continue
        # 모눈의 네 변에 모두 닿게(자리가 한쪽으로 쏠려 '밀기'와 헷갈리지 않게)
        if not ({0, n - 1} <= {a for a, b in cells} and {0, n - 1} <= {b for a, b in cells}):
            continue
        if len({norm(ap(cells, o, n)) for o in OPN}) == 8:
            return cells


def shape_g(cells, n, x, y, s=15, label=None):
    b = ""
    for i in range(n):
        for j in range(n):
            b += '<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="%s" stroke="#888" stroke-width="0.6"/>' % (
                x + j * s, y + i * s, s, s, "#9a9a9a" if (i, j) in cells else "#fff")
    b += '<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="none" stroke="#000" stroke-width="1.1"/>' % (x, y, n * s, n * s)
    if label:
        b += txt(x + n * s / 2, y + n * s + 13, label)
    return b


def shapes_fig(first, cands, n, s=13, first_label="처음 도형"):
    """한 줄: 왼쪽에 처음 도형, 점선 오른쪽에 가~마 후보 5개. (두 줄로 쌓으면 한 쪽에 다 안 들어간다)"""
    gap = 9
    b = ""; x = 10
    if first is not None:
        b += shape_g(first, n, x, 4, s, first_label)
        x += n * s + 14
        b += '<line x1="%d" y1="2" x2="%d" y2="%d" stroke="#777" stroke-width="0.8" stroke-dasharray="3,2"/>' % (x, x, n * s + 18)
        x += 12
    for k, cs in enumerate(cands):
        b += shape_g(cs, n, x + k * (n * s + gap), 4, s, GA[k])
    return svg(x + 5 * (n * s + gap) - gap + 6, n * s + 22, b)


OP_KO = {"LR": "오른쪽으로 뒤집기", "UD": "위쪽으로 뒤집기", "R90": "시계 방향으로 90°만큼 돌리기", "R180": "시계 방향으로 180°만큼 돌리기",
         "R270": "시계 방향으로 270°만큼 돌리기", "I": "처음 모양 그대로"}

# 디지털 숫자(7선분): 한 글자는 너비 2 · 높이 4, 글자 사이 1
SEG = {"a": ((0, 0), (2, 0)), "b": ((2, 0), (2, 2)), "c": ((2, 2), (2, 4)), "d": ((0, 4), (2, 4)), "e": ((0, 2), (0, 4)), "f": ((0, 0), (0, 2)), "g": ((0, 2), (2, 2))}
DIG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd"}


def card_segs(num):
    out = set()
    for i, ch in enumerate(str(num)):
        for s in DIG[ch]:
            (x1, y1), (x2, y2) = SEG[s]
            out.add(frozenset(((x1 + 3 * i, y1), (x2 + 3 * i, y2))))
    return out


def card_move(num, op):
    """수 카드 전체를 뒤집거나(LR·UD) 180° 돌린(R180) 뒤 읽은 수. 숫자로 읽을 수 없으면 None."""
    k = len(str(num)); W, H = 3 * k - 1, 4
    P = {"LR": lambda x, y: (W - x, y), "UD": lambda x, y: (x, H - y), "R180": lambda x, y: (W - x, H - y)}[op]
    moved = {frozenset(P(x, y) for x, y in sg) for sg in card_segs(num)}
    res = ""
    for i in range(k):
        mine = {sg for sg in moved if all(3 * i <= x <= 3 * i + 2 for x, y in sg)}
        got = None
        for d, ss in DIG.items():
            want = {frozenset(((SEG[s][0][0] + 3 * i, SEG[s][0][1]), (SEG[s][1][0] + 3 * i, SEG[s][1][1]))) for s in ss}
            if want == mine:
                got = d
        if got is None:
            return None
        res += got
    assert sum(len(DIG[c]) for c in res) == len(moved)
    return res


def card_svg(nums, u=7, labels=None):
    """디지털 숫자 카드(들)를 그린다. nums: 문자열 목록."""
    b = ""; x = 6
    for idx, num in enumerate(nums):
        k = len(str(num)); w = (3 * k - 1) * u + 16
        b += '<rect x="%d" y="4" width="%d" height="%d" fill="#fff" stroke="#000" stroke-width="1" rx="3"/>' % (x, w, 4 * u + 16)
        for sg in card_segs(num):
            (x1, y1), (x2, y2) = sorted(sg)
            b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="3" stroke-linecap="round"/>' % (
                x + 8 + x1 * u, 12 + y1 * u, x + 8 + x2 * u, 12 + y2 * u)
        if labels:
            b += txt(x + w / 2, 4 * u + 34, labels[idx])
        x += w + 14
    return svg(x - 8, 4 * u + (40 if labels else 24), b)


def points_grid_svg(pts, p, q, s=18):
    """p줄 × q칸 모눈과 이름 붙은 점들. pts: {이름: (x칸, y칸)} — x 는 왼쪽에서, y 는 아래에서 센 모눈 선 번호."""
    W, H = q * s + 28, p * s + 28
    b = "".join('<line x1="14" y1="%d" x2="%d" y2="%d" stroke="#999" stroke-width="0.6"/>' % (14 + i * s, 14 + q * s, 14 + i * s) for i in range(p + 1))
    b += "".join('<line x1="%d" y1="14" x2="%d" y2="%d" stroke="#999" stroke-width="0.6"/>' % (14 + j * s, 14 + j * s, 14 + p * s) for j in range(q + 1))
    for name, (x, y) in pts.items():
        cx, cy = 14 + x * s, 14 + (p - y) * s
        b += '<circle cx="%d" cy="%d" r="2.6" fill="#000"/>' % (cx, cy) + txt(cx + 8, cy - 4, name)
    return svg(W, H, b)


# ------------------------------------------------------------------ 쌓기나무 (e56-cube)
# 높이 표 hm[i][j]: i = 줄(0 = 맨 뒤 … 마지막 = 맨 앞), j = 칸(0 = 맨 왼쪽). 값 0 = 쌓기나무 없음.
def cubes(hm):
    return {(i, j, z) for i, row in enumerate(hm) for j, h in enumerate(row) for z in range(h)}


def total(hm):
    t = sum(sum(row) for row in hm)
    assert t == len(cubes(hm))
    return t


def front(hm):
    """앞에서 본 모양: 왼쪽 칸부터 각 칸의 높이."""
    v = [max(row[j] for row in hm) for j in range(len(hm[0]))]
    C = cubes(hm)
    assert v == [len({z for (i, j2, z) in C if j2 == j}) for j in range(len(hm[0]))]      # 3차원 칸을 앞으로 눌러 본 것과 같다
    return v


def side(hm):
    """(오른쪽) 옆에서 본 모양: 보는 사람 왼쪽 = 앞줄. 앞줄부터 각 줄의 높이."""
    v = [max(hm[i]) for i in reversed(range(len(hm)))]
    C = cubes(hm)
    assert v == [len({z for (i2, j, z) in C if i2 == i}) for i in reversed(range(len(hm)))]
    return v


def layer(hm, k):
    """k층(1부터)에 놓인 자리 집합."""
    return frozenset((i, j) for (i, j, z) in cubes(hm) if z == k - 1)


def layer_counts(hm):
    H = max(max(row) for row in hm)
    return [len(layer(hm, k)) for k in range(1, H + 1)]


def trim(hm):
    """빈 줄·빈 칸을 잘라낸 높이 표."""
    rows = [i for i, row in enumerate(hm) if any(row)]
    cols = [j for j in range(len(hm[0])) if any(row[j] for row in hm)]
    return tuple(tuple(hm[i][j] for j in range(cols[0], cols[-1] + 1)) for i in range(rows[0], rows[-1] + 1))


def rand_hm(r, R=3, Cn=3, kmin=4, kmax=7, hmax=3, need3=False):
    """R줄 × Cn칸 안의 이어진 자리 kmin~kmax 곳에 1~hmax 층. 줄·칸을 꽉 채운다(빈 줄·칸 없음)."""
    allc = [(i, j) for i in range(R) for j in range(Cn)]
    while True:
        k = r.randint(min(kmin, R * Cn), min(kmax, R * Cn))
        fp = r.sample(allc, k)
        if not connected(fp):
            continue
        if {i for i, j in fp} != set(range(R)) or {j for i, j in fp} != set(range(Cn)):
            continue
        hm = [[0] * Cn for _ in range(R)]
        for i, j in fp:
            hm[i][j] = r.choice([1, 1, 2, 2, 3][:hmax + 2] if hmax >= 3 else [1, 2, 2])
        H = max(max(row) for row in hm)
        if H < 2 or (need3 and H < 3):
            continue
        return tuple(tuple(row) for row in hm)


def solve_views(fp, fr, sd, R, Cn):
    """위(자리 집합 fp) · 앞(fr) · 옆(sd, 앞줄부터) 에서 본 모양이 모두 맞는 높이 표를 전수 조사."""
    fp = sorted(fp)
    H = max(fr)
    out = []
    for hs in itertools.product(range(1, H + 1), repeat=len(fp)):
        hm = [[0] * Cn for _ in range(R)]
        for (i, j), h in zip(fp, hs):
            hm[i][j] = h
        if front(hm) == list(fr) and side(hm) == list(sd):
            out.append(tuple(tuple(row) for row in hm))
    return out


def _proj(Rr, Fd, Z):
    """등각 투영(모서리 길이 1): 화면 x 오른쪽 +, y 아래쪽 +. 정수 격자: (x/a, y/b) 로 표현 (a = √3/2, b = 1/2)."""
    return (Rr - Fd, Rr + Fd - 2 * Z)


def _faces(i, j, z):
    top = [(j, i, z + 1), (j + 1, i + 1, z + 1), (j + 1, i, z + 1), (j, i + 1, z + 1)]          # 앞 두 점이 짧은 대각선
    fr = [(j, i + 1, z), (j + 1, i + 1, z + 1), (j + 1, i + 1, z), (j, i + 1, z + 1)]
    rt = [(j + 1, i, z), (j + 1, i + 1, z + 1), (j + 1, i + 1, z), (j + 1, i, z + 1)]
    return {"T": top, "F": fr, "S": rt}


def iso_sig(hm):
    """그림 서명: 화면의 작은 삼각형마다 보이는 면(종류 + 면의 화면 자리). 서명이 같으면 그림이 똑같다."""
    sig, depth = {}, {}
    for (i, j, z) in cubes(hm):
        d = i + j + z
        for kind, pts in _faces(i, j, z).items():
            P = [_proj(*p) for p in pts]
            rh = (kind, sum(p[0] for p in P), sum(p[1] for p in P))
            for third in (P[2], P[3]):
                tri = (P[0][0] + P[1][0] + third[0], P[0][1] + P[1][1] + third[1])
                if tri not in depth or d > depth[tri]:
                    depth[tri] = d; sig[tri] = rh
    return sig


_UQ = {}


def iso_unique(hm, hmax=3):
    """위에서 본 모양(자리)이 주어졌을 때, 겨냥 그림이 똑같아지는 다른 높이 표가 없는지 전수 조사."""
    hm = tuple(tuple(row) for row in hm)
    if hm in _UQ:
        return _UQ[hm]
    fp = [(i, j) for i, row in enumerate(hm) for j, h in enumerate(row) if h]
    me = iso_sig(hm)
    H = max(hmax, max(max(row) for row in hm))
    ok = True
    for hs in itertools.product(range(1, H + 1), repeat=len(fp)):
        o = [[0] * len(hm[0]) for _ in hm]
        for (i, j), h in zip(fp, hs):
            o[i][j] = h
        o = tuple(tuple(row) for row in o)
        if o != hm and iso_sig(o) == me:
            ok = False
            break
    _UQ[hm] = ok
    return ok


def iso_g(hm, s=15, ox=0, oy=0):
    """겨냥 그림 조각과 (왼쪽, 위, 오른쪽, 아래) 범위. 뒤에서 앞으로(깊이 순) 덧칠."""
    a, b = s * math.sqrt(3) / 2, s / 2.0
    P = lambda Rr, Fd, Z: ((Rr - Fd) * a, (Rr + Fd) * b - Z * s)
    out = []; xs = []; ys = []
    fill = {"T": "#ffffff", "F": "#d9d9d9", "S": "#a8a8a8"}
    for (i, j, z) in sorted(cubes(hm), key=lambda c: (c[0] + c[1] + c[2], c)):
        for kind, pts in _faces(i, j, z).items():
            q = [P(*pts[k]) for k in (0, 2, 1, 3)]          # 둘레 순서
            xs += [p[0] for p in q]; ys += [p[1] for p in q]
            out.append((kind, q))
    x0, y0 = min(xs), min(ys)
    body = "".join('<polygon points="%s" fill="%s" stroke="#000" stroke-width="1" stroke-linejoin="round"/>' % (
        " ".join("%.1f,%.1f" % (x - x0 + ox, y - y0 + oy) for x, y in q), fill[kind]) for kind, q in out)
    return body, (max(xs) - x0, max(ys) - y0)


def grid_g(cellset, R, Cn, x, y, s=14, nums=None, label=None, mark=None):
    """자리 집합을 칸으로 그린다(없는 자리는 안 그림). nums: {(i,j): 글자}."""
    b = ""
    for (i, j) in sorted(cellset):
        b += '<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="#fff" stroke="#000" stroke-width="1"/>' % (x + j * s, y + i * s, s, s)
        if nums and (i, j) in nums:
            b += txt(x + j * s + s / 2, y + i * s + s / 2 + 4, str(nums[(i, j)]))
    if label:
        b += txt(x + Cn * s / 2, y + R * s + 13, label)
    return b


def cols_cells(hs):
    """본 모양(칸별 높이 목록) → 칸 집합 (아래 맞춤)."""
    H = max(hs)
    return frozenset((H - 1 - z, j) for j, h in enumerate(hs) for z in range(h)), H, len(hs)


def top_fig_g(hm, x, y, s=16, nums=False, unknown=None, dirs=True):
    """위에서 본 모양 (+수). unknown: {(i,j): '㉠'}. 아래에 '앞', 오른쪽에 '옆' 표시. 반환 (조각, 너비, 높이)"""
    R, Cn = len(hm), len(hm[0])
    fp = {(i, j) for i in range(R) for j in range(Cn) if hm[i][j]}
    nm = None
    if nums:
        nm = {(i, j): hm[i][j] for (i, j) in fp}
        if unknown:
            nm.update(unknown)
    b = grid_g(fp, R, Cn, x, y, s, nm)
    w, h = Cn * s, R * s
    if dirs:
        b += txt(x + w / 2, y + h + 12, "▲ 앞") + txt(x + w + 4, y + h / 2 + 4, "◀ 옆", "start")
        w += 30; h += 15
    return b, w, h


def iso_top_fig(hm, s=15, nums=False):
    """겨냥 그림 + 위에서 본 모양."""
    g, (w, h) = iso_g(hm, s, 30, 16)
    b = g
    b += txt(30 + w / 2, 11, "위 ▼")
    b += txt(8, 16 + h + 9, "앞 ↗", "start") + txt(30 + w + 22, 16 + h + 9, "↖ 옆", "end")
    X = 30 + w + 46
    R = len(hm)
    tg, tw, th = top_fig_g(hm, X, 16 + max(0, (h - R * 16) / 2 - 8), 16, nums)
    b += tg + txt(X + (len(hm[0]) * 16) / 2, 16 + max(0, (h - R * 16) / 2 - 8) - 5, "위에서 본 모양")
    return svg(int(X + max(tw, 70) + 6), int(max(16 + h + 14, 16 + max(0, (h - R * 16) / 2 - 8) + th + 4)), b)


def top_nums_fig(hm, unknown=None, s=18):
    g, w, h = top_fig_g(hm, 24, 6, s, True, unknown)
    return svg(int(w + 44), int(h + 12), g)


def views_fig(panels, s=13, gap=26):
    """panels: [(라벨, 칸 집합, 줄 수, 칸 수)] 를 나란히, 아래 맞춤."""
    Hm = max(p[2] for p in panels) * s
    x = 6; b = ""
    for lab, cs, R, Cn in panels:
        b += grid_g(cs, R, Cn, x, 4 + Hm - R * s, s) + txt(x + Cn * s / 2, 4 + Hm + 13, lab)
        x += max(Cn * s, 30) + gap
    return svg(int(x - gap + 8), int(Hm + 22), b)


def view_panel(lab, hs):
    cs, H, W = cols_cells(hs)
    return (lab, cs, H, W)


def top_panel(lab, hm):
    R, Cn = len(hm), len(hm[0])
    return (lab, frozenset((i, j) for i in range(R) for j in range(Cn) if hm[i][j]), R, Cn)


def polycubes(n):
    """쌓기나무 n개를 면끼리 붙여 만든 모양의 수 — 돌려서 같은 것은 한 가지(뒤집어야만 같은 것은 다른 모양). 전수 조사."""
    def rots():
        seen = []
        for perm in itertools.permutations(range(3)):
            for sg in itertools.product((1, -1), repeat=3):
                # 행렬식 +1 인 것만 (회전)
                par = sum(1 for a in range(3) for b2 in range(a + 1, 3) if perm[a] > perm[b2]) % 2
                det = (-1) ** par * sg[0] * sg[1] * sg[2]
                if det == 1:
                    seen.append((perm, sg))
        assert len(seen) == 24
        return seen
    RT = rots()

    def canon(cs):
        best = None
        for perm, sg in RT:
            t = [tuple(sg[k] * c[perm[k]] for k in range(3)) for c in cs]
            m = tuple(min(p[k] for p in t) for k in range(3))
            t = tuple(sorted(tuple(p[k] - m[k] for k in range(3)) for p in t))
            if best is None or t < best:
                best = t
        return best
    cur = {canon([(0, 0, 0)])}
    for _ in range(n - 1):
        nxt = set()
        for sh in cur:
            for c in sh:
                for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                    p = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
                    if p not in sh:
                        nxt.add(canon(list(sh) + [p]))
        cur = nxt
    return len(cur)


# ---- 쌓기나무 그림 보조 (한 줄 배치: 한 쪽 안에 들어가게 그림 높이를 낮춘다)
def tops_visible(hm):
    """겨냥 그림에서 모든 자리의 맨 위 쌓기나무 윗면이 가려지지 않고 다 보이는지 (작은 삼각형 2개 모두)."""
    sig = iso_sig(hm)
    for i, row in enumerate(hm):
        for j, h in enumerate(row):
            if h:
                P = [_proj(*p) for p in _faces(i, j, h - 1)["T"]]
                rh = ("T", sum(p[0] for p in P), sum(p[1] for p in P))
                if sum(1 for v in sig.values() if v == rh) != 2:
                    return False
    return True


def rand_iso_hm(r, **kw):
    """겨냥 그림으로 내도 되는 높이 표: 윗면이 모두 보이고, 위에서 본 모양과 함께 보면 높이가 하나로 정해진다(전수 검사)."""
    while True:
        hm = rand_hm(r, **kw)
        if tops_visible(hm) and iso_unique(hm):
            return hm


def shade_g(fp, cells, x, y, s=11, label=None, R=0, Cn=0):
    """자리(fp)는 흰 칸, cells 는 색칠한 칸."""
    b = ""
    for (i, j) in sorted(fp):
        b += '<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="%s" stroke="#000" stroke-width="0.9"/>' % (x + j * s, y + i * s, s, s, "#9a9a9a" if (i, j) in cells else "#fff")
    if label:
        b += txt(x + Cn * s / 2, y + R * s + 13, label)
    return b


def row_fig(left, lw, lh, panels, s=11, gap=12, shade=None):
    """왼쪽 조각(left: 너비 lw·높이 lh) | 점선 | 가~마 후보(panels: [(칸 집합, 줄 수, 칸 수)]). shade: 자리 집합이면 후보를 '자리 + 색칠'로 그린다."""
    Hm = max([lh - 14] + [p[1] * s for p in panels])
    b = ""; x = 4
    if left:
        b += left
        x = lw + 8
        b += '<line x1="%d" y1="2" x2="%d" y2="%d" stroke="#777" stroke-width="0.8" stroke-dasharray="3,2"/>' % (x, x, Hm + 18)
        x += 12
    for k, (cs, R, Cn) in enumerate(panels):
        w = max(Cn * s, 16)
        if shade is not None:
            b += shade_g(shade, cs, x + (w - Cn * s) / 2, 4 + Hm - R * s, s) + txt(x + w / 2, 4 + Hm + 13, GA[k])
        else:
            b += grid_g(cs, R, Cn, x + (w - Cn * s) / 2, 4 + Hm - R * s, s) + txt(x + w / 2, 4 + Hm + 13, GA[k])
        x += w + gap
    return svg(int(x - gap + 6), int(max(Hm + 22, lh + 4)), b)


def nums_left(hm, unknown=None, s=16):
    """왼쪽 조각용: 위에서 본 모양에 수를 쓴 그림. 반환 (조각, 너비, 높이)"""
    g, w, h = top_fig_g(hm, 6, 4, s, True, unknown)
    return g, w + 6, h + 4


def cand_views(lists):
    return [cols_cells(hs) for hs in lists]


def near_lists(r, hs, hmax=3, avoid=()):
    """hs 와 길이가 같고 조금 다른 높이 목록들(오답용), 가까운 것부터."""
    out = []
    for cand in itertools.product(range(1, hmax + 1), repeat=len(hs)):
        cand = list(cand)
        d = sum(abs(a - b) for a, b in zip(cand, hs))
        if 0 < d <= 2 and cand not in avoid:
            out.append((d, r.random(), cand))
    return [c for _, _, c in sorted(out)]
