# -*- coding: utf-8 -*-
"""초4-14 원 — ③ 응용·심화 (학교 단원평가형).
규칙: 수치는 모두 식으로 계산하고, 문항마다 assert 로 한 번 더 다른 방법으로 확인한다. 초등 말투, 문자 x 없음."""
import math
import gx
from gx import *

META = dict(unit="e34-circle", tag="초4-14", title="원", grade="초4")


# ───────────────────────── 도우미
def wr(ans, first, step=1, lo=1):
    """오답 후보: 흔한 실수 값(first)을 앞에 두고, 뒤는 정답 근처 값으로 넉넉히 채운다."""
    out = []
    for v in list(first) + [ans + step * k for k in (1, -1, 2, -2, 3, -3, 4, 5, 6, 7)]:
        if v != ans and v >= lo and v not in out: out.append(v)
    return out


_OFF = {"u": (0, -5), "d": (0, 12), "l": (-8, 4), "r": (8, 4), "ul": (-7, -4), "ur": (7, -4), "dl": (-7, 11), "dr": (7, 11), "c": (0, 3.5)}


def draw(sh, size=(150, 90), pad=13):
    """작은 그림 도우미(수학 좌표 → SVG). ("c",x,y,r[,fill]) 원 · ("l",x1,y1,x2,y2) 선분 · ("d",…) 점선 · ("r",x1,y1,x2,y2) 직사각형
    ("p",x,y,글자,방향) 점과 이름 · ("t",x,y,글자[,방향]) 글자."""
    xs, ys = [], []
    for s in sh:
        k = s[0]
        if k == "c": xs += [s[1] - s[3], s[1] + s[3]]; ys += [s[2] - s[3], s[2] + s[3]]
        elif k in ("l", "d", "r"): xs += [s[1], s[3]]; ys += [s[2], s[4]]
        elif k in ("p", "t"): xs.append(s[1]); ys.append(s[2])
    W, H = size; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    sc = min((W - 2 * pad) / max(1e-9, x1 - x0), (H - 2 * pad) / max(1e-9, y1 - y0))
    ox = (W - sc * (x1 - x0)) / 2; oy = (H - sc * (y1 - y0)) / 2
    X = lambda x: ox + (x - x0) * sc; Y = lambda y: H - oy - (y - y0) * sc
    b = []
    for s in sh:
        k = s[0]
        if k == "c": b.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="#111" stroke-width="1.2"/>' % (X(s[1]), Y(s[2]), s[3] * sc, s[4] if len(s) > 4 else "none"))
        elif k == "l": b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="1.1"/>' % (X(s[1]), Y(s[2]), X(s[3]), Y(s[4])))
        elif k == "d": b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width=".9" stroke-dasharray="3 2"/>' % (X(s[1]), Y(s[2]), X(s[3]), Y(s[4])))
        elif k == "r": b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#111" stroke-width="1.2"/>' % (X(min(s[1], s[3])), Y(max(s[2], s[4])), abs(s[3] - s[1]) * sc, abs(s[4] - s[2]) * sc))
    for s in sh:
        if s[0] == "p":
            dx, dy = _OFF[s[4]]
            b.append('<circle cx="%.1f" cy="%.1f" r="1.8" fill="#111"/>' % (X(s[1]), Y(s[2])))
            if s[3]: b.append('<text x="%.1f" y="%.1f" font-size="10" text-anchor="middle">%s</text>' % (X(s[1]) + dx, Y(s[2]) + dy, s[3]))
        elif s[0] == "t":
            dx, dy = _OFF[s[4] if len(s) > 4 else "c"]
            b.append('<text x="%.1f" y="%.1f" font-size="9.5" text-anchor="middle">%s</text>' % (X(s[1]) + dx, Y(s[2]) + dy, s[3]))
    return gx._svg(W, H, "".join(b))


# ───────────────────────── 선택형
def q1(r):   # 하 · 원의 성질 판별
    a = r.randint(3, 9); d = 2 * r.randint(3, 9); n = r.randint(2, 4)
    st = lambda fmt, base, val, true: (fmt % (base, val), val == true)
    pool = [("한 원에서 반지름은 길이가 모두 같습니다.", True), ("지름은 원을 똑같이 둘로 나눕니다.", True), ("지름은 원 안에 그을 수 있는 가장 긴 선분입니다.", True),
            ("한 원에서 지름은 반지름의 2배입니다.", True), ("한 원에 지름은 셀 수 없이 많이 그을 수 있습니다.", True), ("원의 중심은 한 원에 1개뿐입니다.", True),
            ("한 원에서 반지름은 지름의 2배입니다.", False), ("한 원에 그을 수 있는 반지름은 1개뿐입니다.", False), ("원 위의 두 점을 이은 선분은 모두 지름입니다.", False),
            ("한 원에서 지름의 길이는 긋는 방향에 따라 다릅니다.", False), ("원의 중심은 한 원에 2개 있습니다.", False),
            st("반지름이 %d cm인 원의 지름은 %d cm입니다.", a, 2 * a, 2 * a), st("반지름이 %d cm인 원의 지름은 %d cm입니다.", a, a + 2, 2 * a),
            st("지름이 %d cm인 원의 반지름은 %d cm입니다.", d, d // 2, d // 2), st("지름이 %d cm인 원의 반지름은 %d cm입니다.", d, 2 * d, d // 2),
            st("컴퍼스를 %d cm만큼 벌려 그린 원의 지름은 %d cm입니다.", a + 1, 2 * a + 2, 2 * (a + 1)), st("컴퍼스를 %d cm만큼 벌려 그린 원의 지름은 %d cm입니다.", a + 1, a + 1, 2 * (a + 1))]
    assert all(isinstance(t, bool) for _, t in pool) and sum(t for _, t in pool) == 9
    want_false = r.random() < .6
    while True:
        one = r.choice([p for p in pool if p[1] != want_false]); rest = r.sample([p for p in pool if p[1] == want_false], 4)
        ks = [s[:9] for s, _ in [one] + rest]
        if len(set(ks)) == 5: break
    return mcfix(r, 4, "하", "원의 성질", "원에 대한 설명으로 %s 것은 어느 것입니까?" % ("옳지 않은" if want_false else "옳은"), one[0], [s for s, _ in rest],
                 "지름은 원의 중심을 지나는 선분이고, 한 원에서 지름은 반지름의 2배이다.")


def q2(r):   # 하 · 컴퍼스와 반지름
    if r.random() < .5:
        d = 2 * r.randint(3, 9); k = r.randint(2, 5); ans = d // 2 + k
        assert 2 * ans - 2 * k == d
        return mc(r, 4, "하", "컴퍼스로 원 그리기", "지름이 %d cm인 원보다 반지름이 %d cm 더 긴 원을 그리려고 합니다. 컴퍼스를 몇 cm만큼 벌려야 합니까?" % (d, k), ans,
                  wr(ans, [d + k, d // 2, d + 2 * k, 2 * k]), "지름이 %d cm인 원의 반지름은 %d cm. 컴퍼스를 벌린 길이는 반지름이므로 %d + %d = %d (cm)." % (d, d // 2, d // 2, k, ans))
    a = r.randint(3, 8); k = r.randint(2, 5); ans = 2 * (a + k)
    assert ans // 2 - k == a
    return mc(r, 4, "하", "컴퍼스로 원 그리기", "컴퍼스를 %d cm만큼 벌려 원을 그린 다음, 컴퍼스를 %d cm 더 벌려 원을 하나 더 그렸습니다. 나중에 그린 원의 지름은 몇 cm입니까?" % (a, k), ans,
              wr(ans, [a + k, 2 * a + k, 2 * a, a + 2 * k]), "나중에 그린 원의 반지름은 %d + %d = %d (cm), 지름은 %d × 2 = %d (cm)." % (a, k, a + k, a + k, ans))


def q3(r):   # 하 · 원의 크기 비교
    while True:
        ds = r.sample(range(9, 25), 5)
        if sum(d % 2 == 1 for d in ds) <= 2: break
    ch = []
    for d in ds:
        form = "지름" if d % 2 else r.choice(["반지름", "지름", "컴퍼스"])
        ch.append({"지름": "지름이 %d cm인 원" % d, "반지름": "반지름이 %d cm인 원" % (d // 2), "컴퍼스": "컴퍼스를 %d cm만큼 벌려 그린 원" % (d // 2)}[form])
    if not any("반지름" in c or "컴퍼스" in c for c in ch): return q3(r)
    big = r.random() < .5; target = max(ds) if big else min(ds); i = ds.index(target)
    assert sorted(ds)[-1 if big else 0] == target and ds.count(target) == 1
    return mcfix(r, 5, "하", "원의 크기 비교", "다음 중 크기가 가장 %s 원은 어느 것입니까?" % ("큰" if big else "작은"), ch[i], [c for j, c in enumerate(ch) if j != i],
                 "모두 지름으로 바꾸어 비교한다. 가장 %s 원의 지름은 %d cm." % ("큰" if big else "작은", target))


def q4(r):   # 중 · 큰 원 안의 작은 원 (그림)
    n = r.choice([2, 3]); s = r.randint(2, 6); D = 2 * s * n
    sh = [("c", s * n, 0, s * n)] + [("c", s + 2 * s * i, 0, s) for i in range(n)] + [("d", 0, 0, D, 0)]
    fig = draw(sh, (96, 96), 8)
    base = "그림과 같이 큰 원 안에 크기가 같은 작은 원 %d개를 맞닿게 그렸습니다. 작은 원의 중심은 모두 큰 원의 지름 위에 있습니다. " % n
    assert sum(2 * s for _ in range(n)) == D
    if r.random() < .5:
        return mc(r, 5, "중", "큰 원 안의 작은 원", base + "큰 원의 지름이 %d cm일 때, 작은 원의 반지름은 몇 cm입니까?" % D, s,
                  wr(s, [2 * s, D // 2, D // n + 1, 4 * s]), "작은 원의 지름은 %d ÷ %d = %d (cm), 반지름은 %d cm." % (D, n, 2 * s, s), fig=fig)
    return mc(r, 5, "중", "큰 원 안의 작은 원", base + "작은 원의 반지름이 %d cm일 때, 큰 원의 반지름은 몇 cm입니까?" % s, s * n,
              wr(s * n, [D, 2 * s, s * n + s, s * (n + 2)]), "큰 원의 지름은 작은 원의 지름 %d개와 같으므로 %d × %d = %d (cm), 반지름은 %d cm." % (n, 2 * s, n, D, s * n), fig=fig)


def q5(r):   # 중 · 원과 정사각형·직사각형
    R = r.randint(3, 9); k = r.choice(["정사각형→반지름", "반지름→정사각형", "직사각형"])
    if k == "정사각형→반지름":
        P = 8 * R; assert P // 4 // 2 == R
        return mc(r, 5, "중", "정사각형 안의 원", "정사각형 안에 원을 꼭 맞게 그렸습니다. 정사각형의 네 변의 길이의 합이 %d cm일 때, 원의 반지름은 몇 cm입니까?" % P, R,
                  wr(R, [2 * R, 4 * R, R + 2, 3 * R]), "정사각형의 한 변은 %d ÷ 4 = %d (cm)이고 이것이 원의 지름이므로 반지름은 %d cm." % (P, 2 * R, R))
    if k == "반지름→정사각형":
        P = 8 * R; assert P == 4 * (R + R)
        return mc(r, 5, "중", "원을 둘러싼 정사각형", "반지름이 %d cm인 원을 꼭 맞게 둘러싸는 정사각형을 그렸습니다. 이 정사각형의 네 변의 길이의 합은 몇 cm입니까?" % R, P,
                  wr(P, [4 * R, 2 * R, 16 * R, 6 * R], step=2), "정사각형의 한 변은 원의 지름과 같은 %d cm이므로 %d × 4 = %d (cm)." % (2 * R, 2 * R, P))
    P = 12 * R; assert P == 2 * (4 * R + 2 * R)
    return mc(r, 5, "중", "원을 둘러싼 직사각형", "크기가 같은 원 2개를 맞닿게 그리고, 두 원을 꼭 맞게 둘러싸는 직사각형을 그렸습니다. 직사각형의 네 변의 길이의 합이 %d cm일 때, 원의 반지름은 몇 cm입니까?" % P, R,
              wr(R, [2 * R, 3 * R, P // 8 if P % 8 == 0 else R + 2, 4 * R]), "직사각형의 가로는 반지름의 4배, 세로는 반지름의 2배이므로 네 변의 길이의 합은 반지름의 12배이다. %d ÷ 12 = %d (cm)." % (P, R))


def q6(r):   # 중 · 컴퍼스의 침을 꽂는 곳 (그림)
    m = r.choice([3, 4, 5]); inner = sorted(r.sample(range(m), r.randint(1, 2))); big = r.random() < .6
    circles = [(2 * i, 0, 1) for i in range(m)] + [(2 * i, 0, .5) for i in inner] + ([(m - 1, 0, m)] if big else [])
    centers = {(x, y) for x, y, _ in circles}; ans = len(centers)
    assert ans == m + (1 if (big and m % 2 == 0) else 0)
    fig = draw([("c", x, y, rad) for x, y, rad in circles], (130, 104) if big else (130, 50), 7)
    return mc(r, 5, "중", "원의 중심 찾기", "컴퍼스를 이용하여 그림과 같은 모양을 그리려고 합니다. 컴퍼스의 침을 꽂아야 하는 곳은 모두 몇 군데입니까?", ans,
              wr(ans, [len(circles), m + len(inner), len(circles) - 1, ans + 1]), "원이 %d개이지만 중심이 같은 원이 있으므로, 서로 다른 중심의 수를 센다: %d군데." % (len(circles), ans), fig=fig)


def q7(r):   # 중 · 보기 합답형
    a = r.randint(3, 8); n = r.choice([3, 4, 5]); intro = r.choice(["컴퍼스를 %d cm만큼 벌려 그린 원" % a, "반지름이 %d cm인 원" % a])
    def one(kind, ok):
        if kind == 0: v = 2 * a if ok else r.choice([a, 4 * a]); return ("지름은 %d cm입니다." % v, v == 2 * a)
        if kind == 1: L = 2 * a - 1 if ok else 2 * a + 1; return ("이 원 안에 길이가 %d cm인 선분을 그을 수 있습니다." % L, L <= 2 * a)
        if kind == 2: v = 2 * a * n if ok else a * n; return ("이 원 %d개를 맞닿게 한 줄로 이어 그리면 전체 길이는 %d cm입니다." % (n, v), v == 2 * a * n)
        if kind == 3: d2 = 2 * a - 2 if ok else 2 * a + 2; return ("지름이 %d cm인 원보다 큽니다." % d2, 2 * a > d2)
        v = 2 * a if ok else a; return ("이 원을 꼭 맞게 둘러싸는 정사각형의 한 변은 %d cm입니다." % v, v == 2 * a)
    while True:
        kinds = r.sample(range(5), 4); st = [one(k, r.random() < .5) for k in kinds]
        if 1 <= sum(t for _, t in st) <= 3: break
    return bogi(r, 5, "중", "원의 성질 종합", "%s에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은 어느 것입니까?" % intro, st,
                "반지름 %d cm, 지름 %d cm. 원 안에 그을 수 있는 가장 긴 선분은 지름이다." % (a, 2 * a))


def tri_fig(a, b, c):
    A = (0.0, 0.0); B = (a + b, 0.0); p, q, d = a + c, b + c, a + b
    x = (p * p - q * q + d * d) / (2 * d); y = math.sqrt(max(0, p * p - x * x)); C = (x, y)
    assert abs(math.hypot(C[0] - B[0], C[1] - B[1]) - q) < 1e-6
    sh = [("c", A[0], A[1], a), ("c", B[0], B[1], b), ("c", C[0], C[1], c), ("l", A[0], A[1], B[0], B[1]), ("l", B[0], B[1], C[0], C[1]), ("l", C[0], C[1], A[0], A[1]),
          ("p", A[0], A[1], "ㄱ", "dl"), ("p", B[0], B[1], "ㄴ", "dr"), ("p", C[0], C[1], "ㄷ", "u")]
    return draw(sh, (120, 112), 6)


def q8(r):   # 중 · 세 원의 중심을 이은 삼각형 (그림)
    while True:
        a, b, c = [r.randint(2, 6) for _ in range(3)]
        if max(a, b, c) <= 2 * min(a, b, c) and len({a, b, c}) >= 2: break
    P = 2 * (a + b + c); assert P == (a + b) + (b + c) + (c + a)
    base = "그림과 같이 점 ㄱ, ㄴ, ㄷ을 중심으로 하는 세 원이 서로 맞닿아 있습니다. "
    if r.random() < .55:
        return mc(r, 5, "중", "원의 중심을 이은 삼각형", base + "세 원의 반지름이 차례로 %d cm, %d cm, %d cm일 때, 삼각형 ㄱㄴㄷ의 세 변의 길이의 합은 몇 cm입니까?" % (a, b, c), P,
                  wr(P, [a + b + c, 3 * (a + b + c), P - c, P + a, 4 * (a + b + c)]), "변 ㄱㄴ = %d, 변 ㄴㄷ = %d, 변 ㄷㄱ = %d이므로 합은 %d cm." % (a + b, b + c, c + a, P), fig=tri_fig(a, b, c))
    return mc(r, 5, "중", "원의 중심을 이은 삼각형", base + "점 ㄱ, ㄴ을 중심으로 하는 원의 반지름이 각각 %d cm, %d cm이고 삼각형 ㄱㄴㄷ의 세 변의 길이의 합이 %d cm일 때, 점 ㄷ을 중심으로 하는 원의 반지름은 몇 cm입니까?" % (a, b, P), c,
              wr(c, [P - a - b, 2 * c, P // 2, P - 2 * (a + b) + 1, c + a]), "세 변의 길이의 합은 세 반지름의 합의 2배이므로 세 반지름의 합은 %d cm. %d - %d - %d = %d (cm)." % (P // 2, P // 2, a, b, c), fig=tri_fig(a, b, c))


def q9(r):   # 중상 · 점점 커지는 원 (그림)
    kind = r.choice(["더하기", "더하기", "2배"])
    if kind == "더하기":
        a = r.randint(2, 5); k = r.randint(1, 3); rs = [a, a + k, a + 2 * k]; how = "반지름이 %d cm인 원부터 반지름을 %d cm씩 늘려 가며" % (a, k)
    else:
        a = r.randint(1, 3); rs = [a, 2 * a, 4 * a]; how = "반지름이 %d cm인 원부터 반지름을 2배씩 늘려 가며" % a
    xs = [rs[0], 2 * rs[0] + rs[1], 2 * rs[0] + 2 * rs[1] + rs[2]]; total = 2 * sum(rs); mid = xs[2] - xs[0]
    assert mid == rs[0] + 2 * rs[1] + rs[2] and total == xs[2] + rs[2]
    sh = [("c", xs[i], 0, rs[i]) for i in range(3)] + [("d", 0, 0, total, 0)]
    if r.random() < .6:
        sh += [("p", xs[0], 0, "ㄱ", "u"), ("p", xs[2], 0, "ㄴ", "u")]
        q = "가장 작은 원의 중심 ㄱ에서 가장 큰 원의 중심 ㄴ까지의 거리는 몇 cm입니까?"; ans = mid
        ws = [sum(rs), total, mid - rs[0], rs[0] + rs[1] + 2 * rs[2], mid + rs[2]]; why = "%d + %d × 2 + %d = %d (cm)." % (rs[0], rs[1], rs[2], mid)
    else:
        sh += [("p", 0, 0, "ㄱ", "ul"), ("p", total, 0, "ㄴ", "ur")]
        q = "선분 ㄱㄴ의 길이는 몇 cm입니까?"; ans = total
        ws = [sum(rs), mid, total - rs[0], total + rs[2], 3 * rs[2] * 2]; why = "세 원의 지름의 합이므로 (%d + %d + %d) × 2 = %d (cm)." % (rs[0], rs[1], rs[2], total)
    return mc(r, 6, "중상", "크기가 다른 원 이어 그리기", "그림과 같이 %s 원 3개를 맞닿게 그렸습니다. 세 원의 중심은 한 직선 위에 있습니다. %s" % (how, q), ans, wr(ans, ws), why,
              fig=draw(sh, (150, 78), 9))


def q10(r):  # 중상 · 조건을 엮어 구하기
    while True:
        d = 2 * r.randint(3, 8); k = r.randint(1, 5); m = r.choice([2, 3, 4, 6]); up = r.random() < .5
        rb = d // 2 + k if up else d // 2 - k                     # 원 ㉯의 반지름
        if rb >= 2 and (m * rb) % 2 == 0: break
    kind = r.choice(["배", "같다"])
    if kind == "배": l3 = "원 ㉰의 지름은 원 ㉯의 반지름의 %d배입니다." % m; dc = m * rb
    else: l3 = "원 ㉰의 반지름은 원 ㉯의 지름과 같습니다."; dc = 4 * rb
    ask_r = r.random() < .6; ans = dc // 2 if ask_r else dc
    assert dc % 2 == 0 and (ans * (2 if ask_r else 1)) == dc
    lines = ["(가) 원 ㉮의 지름은 %d cm입니다." % d, "(나) 원 ㉯의 반지름은 원 ㉮의 반지름보다 %d cm %s." % (k, "깁니다" if up else "짧습니다"), "(다) " + l3]
    d_wrong = (d + k if up else d - k)                              # 지름에 그대로 더하거나 뺀 실수
    ws = [dc if ask_r else dc // 2, (m if kind == "배" else 4) * d_wrong // (2 if ask_r else 1), rb, 2 * rb, 2 * dc, d_wrong]
    return mc(r, 6, "중상", "조건에 맞는 원", "세 원 ㉮, ㉯, ㉰가 다음 조건을 모두 만족합니다. 원 ㉰의 %s은 몇 cm입니까?" % ("반지름" if ask_r else "지름"), ans, wr(ans, ws),
              "원 ㉮의 반지름 %d cm → 원 ㉯의 반지름 %d cm → 원 ㉰의 지름 %d cm." % (d // 2, rb, dc), box={"title": "조건", "lines": lines})


def q11(r):  # 상 · 직사각형 안에 꼭 맞게 그린 원 (그림)
    rows, cols = r.choice([(2, 2), (2, 3), (3, 3), (2, 4), (3, 4)]); R = r.randint(2, 5)
    P = 2 * (2 * R * cols + 2 * R * rows); ans = 2 * (2 * R * (cols - 1) + 2 * R * (rows - 1))
    assert P == 4 * R * (rows + cols) and ans == P - 8 * R
    sh = [("r", 0, 0, 2 * cols, 2 * rows)] + [("c", 1 + 2 * i, 1 + 2 * j, 1) for i in range(cols) for j in range(rows)]
    who = "네 원의 중심" if (rows, cols) == (2, 2) else "네 모퉁이에 있는 원의 중심"
    return mc(r, 6, "상", "직사각형 안의 원", "그림과 같이 %s 안에 크기가 같은 원 %d개를 꼭 맞게 그렸습니다. %s의 네 변의 길이의 합이 %d cm일 때, %s 4개를 이어 만든 사각형의 네 변의 길이의 합은 몇 cm입니까?"
              % ("정사각형" if rows == cols else "직사각형", rows * cols, "정사각형" if rows == cols else "직사각형", P, who), ans,
              wr(ans, [P // 2, P - 4 * R, P - 8 * R, ans // 2, P - 2 * R, 2 * R * (rows + cols)], step=2),
              "원의 반지름은 %d ÷ %d = %d (cm). 중심을 이은 사각형의 가로는 %d cm, 세로는 %d cm이므로 (%d + %d) × 2 = %d (cm)." % (P, 4 * (rows + cols), R, 2 * R * (cols - 1), 2 * R * (rows - 1), 2 * R * (cols - 1), 2 * R * (rows - 1), ans),
              fig=draw(sh, (26 * cols + 12, 26 * rows + 12), 6))


def q12(r):  # 상 · 직사각형 안에서 굴리는 원
    while True:
        R = r.randint(2, 6); A = r.randint(14, 40); B = r.randint(10, 30); sq = r.random() < .35
        if sq: B = A
        if A >= B and B >= 2 * R + 4: break
    ans = 2 * ((A - 2 * R) + (B - 2 * R)); assert ans == 2 * (A + B) - 8 * R
    where = "한 변의 길이가 %d cm인 정사각형" % A if sq else "가로가 %d cm, 세로가 %d cm인 직사각형" % (A, B)
    return mc(r, 6, "상", "원의 중심이 움직인 길이", "%s 모양의 틀 안에 반지름이 %d cm인 원 모양의 동전을 넣고, 동전이 틀의 변에 항상 닿도록 틀의 안쪽을 따라 한 바퀴 돌렸습니다. 동전의 중심이 움직인 길이는 몇 cm입니까?" % (where, R), ans,
              wr(ans, [2 * (A + B), 2 * (A + B) - 4 * R, 2 * (A + B) - 2 * R, 2 * (A + B) - 16 * R, (A - R + B - R) * 2 + 1], step=2),
              "동전의 중심은 변에서 %d cm 떨어져 움직이므로 가로 %d cm, 세로 %d cm인 사각형을 그린다. (%d + %d) × 2 = %d (cm)." % (R, A - 2 * R, B - 2 * R, A - 2 * R, B - 2 * R, ans))


# ───────────────────────── 단답형·서술형
def s1(r):   # 중 · 단답
    n = r.randint(4, 8); R = r.randint(2, 7); L = 2 * R * (n - 1)
    assert sum(2 * R for _ in range(n - 1)) == L
    return short(6, "중", "이어 그린 원의 반지름", "크기가 같은 원 %d개를 맞닿게 한 줄로 그렸습니다. 원의 중심은 모두 한 직선 위에 있습니다. 첫째 원의 중심에서 마지막 원의 중심까지의 거리가 %d cm일 때, 원 한 개의 반지름은 몇 cm입니까?" % (n, L),
                 str(R), "중심 사이의 간격은 %d군데이고 한 간격은 지름과 같다. %d ÷ %d = %d (cm)가 지름, 반지름은 %d cm." % (n - 1, L, n - 1, 2 * R, R), accept=["%d cm" % R, "%dcm" % R], unit="cm")


def s2(r):   # 중상 · 서술: 중심이 같은 원(과녁)
    a = r.randint(2, 5); k = r.randint(2, 4); n = r.randint(5, 9); big = a + k * (n - 1)
    rs = [a]
    for _ in range(n - 1): rs.append(rs[-1] + k)
    assert rs[-1] == big and len(rs) == n
    if r.random() < .5:
        ans = 2 * big
        return essay(8, "중상", "중심이 같은 원의 규칙", "한 점을 중심으로 하여 반지름이 %d cm인 원부터 반지름을 %d cm씩 늘려 가며 원을 %d개 그려 과녁을 만들었습니다. 가장 큰 원의 지름은 몇 cm인지 풀이 과정을 쓰고 답을 구하시오." % (a, k, n),
                     "%d cm" % ans, [("반지름이 %d cm씩 %d번 늘어남을 앎" % (k, n - 1), 3), ("가장 큰 원의 반지름 %d cm" % big, 3), ("지름 %d cm" % ans, 2)],
                     "원이 %d개이므로 반지름은 %d번 늘어납니다.\n가장 큰 원의 반지름: %d + %d × %d = %d (cm)\n가장 큰 원의 지름: %d × 2 = %d (cm)" % (n, n - 1, a, k, n - 1, big, big, ans), lines=34)
    ans = 2 * big - 2 * a; assert ans == 2 * k * (n - 1)
    return essay(8, "중상", "중심이 같은 원의 규칙", "한 점을 중심으로 하여 반지름이 %d cm인 원부터 반지름을 %d cm씩 늘려 가며 원을 %d개 그려 과녁을 만들었습니다. 가장 큰 원의 지름은 가장 작은 원의 지름보다 몇 cm 더 긴지 풀이 과정을 쓰고 답을 구하시오." % (a, k, n),
                 "%d cm" % ans, [("가장 큰 원의 반지름 %d cm" % big, 3), ("두 원의 지름 %d cm, %d cm" % (2 * big, 2 * a), 3), ("차 %d cm" % ans, 2)],
                 "가장 큰 원의 반지름: %d + %d × %d = %d (cm)\n가장 큰 원의 지름은 %d cm, 가장 작은 원의 지름은 %d cm입니다.\n%d - %d = %d (cm)" % (a, k, n - 1, big, 2 * big, 2 * a, 2 * big, 2 * a, ans), lines=34)


def s3(r):   # 상 · 서술: 중심을 지나는 두 원 (그림)
    while True:
        b = r.randint(3, 8); a = r.randint(b + 1, 2 * b - 1)
        if a - b >= 1 and 2 * b - a >= 2: break
    T = a + 2 * b                                         # ㄱ = -a, ㄴ = 0, ㄷ = b, ㄹ = 2b
    assert (2 * b) - (-a) == T and -a < 0 < b < a < 2 * b
    sh = [("c", 0, 0, a), ("c", b, 0, b), ("l", -a, 0, 2 * b, 0), ("p", -a, 0, "ㄱ", "ul"), ("p", 0, 0, "ㄴ", "u"), ("p", b, 0, "ㄷ", "u"), ("p", 2 * b, 0, "ㄹ", "ur")]
    fig = draw(sh, (150, 100), 12)
    base = "그림에서 점 ㄴ은 큰 원의 중심, 점 ㄷ은 작은 원의 중심이고, 작은 원은 점 ㄴ을 지납니다. 네 점 ㄱ, ㄴ, ㄷ, ㄹ은 한 직선 위에 있습니다. "
    if r.random() < .5:
        return essay(10, "상", "겹쳐진 두 원", base + "큰 원의 반지름이 %d cm, 작은 원의 반지름이 %d cm일 때, 선분 ㄱㄹ의 길이는 몇 cm인지 풀이 과정을 쓰고 답을 구하시오." % (a, b),
                     "%d cm" % T, [("선분 ㄱㄴ = %d cm (큰 원의 반지름)" % a, 3), ("선분 ㄴㄹ = %d cm (작은 원의 지름)" % (2 * b), 4), ("선분 ㄱㄹ = %d cm" % T, 3)],
                     "선분 ㄱㄴ은 큰 원의 반지름이므로 %d cm입니다.\n작은 원이 점 ㄴ을 지나므로 선분 ㄴㄹ은 작은 원의 지름이고 %d × 2 = %d (cm)입니다.\n선분 ㄱㄹ: %d + %d = %d (cm)" % (a, b, 2 * b, a, 2 * b, T), fig=fig, lines=40)
    return essay(10, "상", "겹쳐진 두 원", base + "큰 원의 반지름이 %d cm이고 선분 ㄱㄹ의 길이가 %d cm일 때, 작은 원의 반지름은 몇 cm인지 풀이 과정을 쓰고 답을 구하시오." % (a, T),
                 "%d cm" % b, [("선분 ㄱㄴ = %d cm (큰 원의 반지름)" % a, 3), ("선분 ㄴㄹ = %d cm이고 작은 원의 지름임을 앎" % (2 * b), 4), ("작은 원의 반지름 %d cm" % b, 3)],
                 "선분 ㄱㄴ은 큰 원의 반지름이므로 %d cm입니다.\n선분 ㄴㄹ: %d - %d = %d (cm)\n작은 원이 점 ㄴ을 지나므로 선분 ㄴㄹ은 작은 원의 지름입니다.\n작은 원의 반지름: %d ÷ 2 = %d (cm)" % (a, T, a, 2 * b, 2 * b, b), fig=fig, lines=40)


def s4(r):   # 최상 · 서술: 겹쳐 그린 원의 규칙과 가장 많이 그릴 수 있는 수 (그림)
    while True:
        R = r.randint(3, 9); m = r.randint(5, 8); A = r.randint(60, 150)
        if A % R != 0 and A // R - 1 > m + 2: break
    L = lambda n: 2 * R + R * (n - 1)                      # 원 n개의 전체 길이
    assert L(1) == 2 * R and L(m) == R * (m + 1)
    best = max(n for n in range(1, 200) if L(n) <= A); left = A - L(best)
    assert best == A // R - 1 and left == A % R and L(best + 1) > A and 0 < left < R
    sh = [("c", i, 0, 1) for i in range(4)] + [("d", -1, 0, 4, 0)] + [("p", i, 0, "", "u") for i in range(4)]
    fig = draw(sh, (150, 66), 8)
    return essay(14, "최상", "겹쳐 그린 원의 규칙",
                 "그림과 같이 반지름이 %d cm인 원을, 바로 앞에 그린 원의 중심을 지나도록 겹쳐서 한 줄로 그려 나갑니다. 원의 중심은 모두 한 직선 위에 있습니다. 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 원을 %d개 그렸을 때, 왼쪽 끝에서 오른쪽 끝까지의 길이는 몇 cm입니까?\n(2) 길이가 %d cm인 종이띠 위에 띠를 벗어나지 않게 이 방법으로 원을 그리려고 합니다. 원을 가장 많이 그리면 몇 개까지 그릴 수 있고, 이때 종이띠는 몇 cm가 남습니까?" % (R, m, A),
                 "(1) %d cm  (2) %d개, %d cm" % (L(m), best, left),
                 [("원이 1개 늘 때마다 길이가 %d cm씩 늘어나는 규칙을 찾음" % R, 3), ("(1) %d cm" % L(m), 3), ("(2) 원 □개의 길이가 %d cm를 넘지 않아야 함을 식이나 표로 나타냄" % A, 4), ("가장 많이 %d개" % best, 2), ("남는 길이 %d cm" % left, 2)],
                 "원 1개의 길이는 %d cm이고, 원이 1개 늘 때마다 %d cm씩 늘어납니다.\n(1) %d + %d × %d = %d (cm)\n(2) 원 %d개: %d + %d × %d = %d (cm), 원 %d개: %d cm이므로 %d cm를 넘습니다.\n따라서 %d개까지 그릴 수 있고, 남는 길이는 %d - %d = %d (cm)입니다." % (2 * R, R, 2 * R, R, m - 1, L(m), best, 2 * R, R, best - 1, L(best), best + 1, L(best + 1), A, best, A, L(best), left),
                 fig=fig, lines=58)


import re

FIG_K = 0.7   # 그림 크기 배율 — A4 한 쪽(1~9번 / 10~16번)에 들어가도록 줄인다
FIG_KX = {5: 0.4, 7: 0.65, 8: 0.7}   # 번호(0부터)별 따로 줄일 배율 — 넘침이 잦은 자리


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
