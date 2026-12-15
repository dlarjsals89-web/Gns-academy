#!/usr/bin/env python3
"""초4-14 원(e34-circle) ③ 응용·심화 — 학교 시험형 20회분.
범위: 원의 중심·반지름·지름, 지름 = 반지름 × 2, 컴퍼스, 원을 이어 붙이거나 겹쳐 그린 모양에서 길이 구하기.
그림은 문제의 길이를 비율대로 줄여 좌표로 그린다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re
import math


# ---- 정답 번호가 ③에 몰리지 않게 (common.mc 는 정답보다 작은/큰 오답 후보가 모자라면 자리를 가운데로 당긴다) ----
_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다. 앞의 후보(실수 유형 오답)가 먼저 쓰이고, 모자랄 때만 쓰인다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    ch, an = _mc_common(r, ans, wrong, **kw)
    # (2라운드) 정답 번호 고르게: 난수(r)는 더 쓰지 않고, 지금까지 덜 나온 자리에 정답이 오도록 정답보다 작은/큰 오답 개수만 다시 고른다.
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        fmt = kw.get("fmt") or fs; lo, hi = kw.get("lo"), kw.get("hi")
        okv = lambda v: isinstance(v, (int, F)) and not isinstance(v, bool) and (lo is None or v > lo) and (hi is None or v <= hi)
        lows = list(dict.fromkeys(w for w in wrong if okv(w) and w < ans))
        highs = list(dict.fromkeys(w for w in wrong if okv(w) and w > ans))
        if isinstance(ans, int) and ans < 100:   # 작은 자연수 답: 작은 쪽 오답이 모자라면 1씩 작은 값으로 채움(0·음수 제외)
            st_ = 5 if ans % 5 == 0 and ans >= 10 else 1      # 15° 옆에 13°, 14°가 끼지 않게 5의 배수 답은 5씩
            lows += [ans - st_ * k for k in range(1, 5) if ans - st_ * k > 0 and okv(ans - st_ * k) and ans - st_ * k not in lows]
        feas = [t for t in range(5) if len(lows) >= t and len(highs) >= 4 - t]
        if feas:
            fr_, qn = sys._getframe(1), "?"          # 부른 문항 함수 이름(q1~q12) — 문항별로도 고르게
            while fr_ is not None and not re.fullmatch(r"q\d+", fr_.f_code.co_name):
                fr_ = fr_.f_back
            qn = fr_.f_code.co_name if fr_ is not None else "?"
            qt = _POS_Q.setdefault(qn, [0] * 5)
            t = min(feas, key=lambda t: (_POS_TALLY[t] + 3 * qt[t], abs(t - (int(an) - 1))))
            qt[t] += 1
            opts = sorted(lows[:t] + [ans] + highs[:4 - t])
            out = [fmt(o) for o in opts]
            if len(set(out)) == 5:
                _POS_TALLY[t] += 1
                return out, str(opts.index(ans) + 1)
        _POS_TALLY[int(an) - 1] += 1
    return ch, an


_POS_TALLY = [0] * 5
_POS_Q = {}

META = dict(unit="e34-circle", tag="초4-14", title="원", grade="초4")
CM = lambda v: "%d cm" % v


def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" '
            'font-family="sans-serif" fill="none" stroke="#000" stroke-width="1.2">%s</svg>') % (w, h, w, h, body)


def ln(a, b, w=1.2, dash=False):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-width="%s"%s/>' % (a[0], a[1], b[0], b[1], w, ' stroke-dasharray="3 2"' if dash else "")


def tx(p, s, anchor="middle"):
    return '<text x="%.1f" y="%.1f" text-anchor="%s" fill="#000" stroke="none">%s</text>' % (p[0], p[1] + 4, anchor, s)


def dot(p):
    return '<circle cx="%.1f" cy="%.1f" r="1.8" fill="#000"/>' % p


def cir(c, R, w=1.2):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" stroke-width="%s"/>' % (c[0], c[1], R, w)


def mclen(r, ans, wrong, **kw):
    wrong = list(wrong) + [ans + 2, ans - 2, ans * 2, ans + 4, ans - 4]
    return mc(r, ans, wrong, fmt=CM, lo=0, **kw)


# ---------------------------------------------------------------- 선택형
TRUE1 = ["한 원에서 반지름은 모두 길이가 같습니다.", "한 원에서 지름은 반지름의 2배입니다.", "지름은 원을 똑같이 둘로 나눕니다.",
         "한 원에서 원의 중심은 1개뿐입니다.", "지름은 원 안에 그을 수 있는 가장 긴 선분입니다.", "컴퍼스를 벌린 길이가 원의 반지름이 됩니다.",
         "한 원에서 지름은 셀 수 없이 많이 그을 수 있습니다.", "지름은 원의 중심을 지납니다."]
FALSE1 = ["한 원에서 반지름은 지름의 2배입니다.", "한 원에서 원의 중심은 2개입니다.", "한 원에서 지름은 1개만 그을 수 있습니다.",
          "컴퍼스를 벌린 길이가 원의 지름이 됩니다.", "원 안에 그을 수 있는 가장 긴 선분은 반지름입니다.", "한 원에서 반지름의 길이는 모두 다릅니다."]


def q1(r):
    tr = r.sample(TRUE1, 4); fa = r.choice(FALSE1)
    ch = tr + [fa]; r.shuffle(ch)
    return dict(type="mc", prompt="원에 대한 설명으로 옳지 않은 것은?", choices=ch, answer=str(ch.index(fa) + 1), why="옳지 않은 문장: " + fa,
                topic="원의 중심·반지름·지름", level="하")


def q2(r):
    if r.random() < 0.5:
        rr = r.randint(4, 19)
        ch, an = mclen(r, 2 * rr, [rr, 4 * rr, rr + 2, rr * 3])
        return dict(type="mc", prompt="컴퍼스를 %d cm만큼 벌려서 그린 원의 지름은 몇 cm입니까?" % rr, choices=ch, answer=an,
                    why="컴퍼스를 벌린 길이가 반지름: 지름 = %d × 2 = %d cm." % (rr, 2 * rr), topic="반지름과 지름", level="하")
    d = 2 * r.randint(4, 19)
    ch, an = mclen(r, d // 2, [d, 2 * d, d - 2, d // 2 + 1])
    return dict(type="mc", prompt="지름이 %d cm인 원을 그리려고 합니다. 컴퍼스를 몇 cm만큼 벌려야 합니까?" % d, choices=ch, answer=an,
                why="컴퍼스를 벌린 길이는 반지름: %d ÷ 2 = %d cm." % (d, d // 2), topic="반지름과 지름", level="하")


def q3(r):
    while True:
        items = []
        for _ in range(5):
            k = r.choice(["반", "지", "컴"])
            if k == "반":
                v = r.randint(3, 12); items.append(("반지름이 %d cm인 원" % v, 2 * v))
            elif k == "지":
                v = r.randint(5, 25); items.append(("지름이 %d cm인 원" % v, v))
            else:
                v = r.randint(3, 12); items.append(("컴퍼스를 %d cm 벌려 그린 원" % v, 2 * v))
        ds = [d for _, d in items]
        big = r.random() < 0.6
        tgt = max(ds) if big else min(ds)
        if ds.count(tgt) == 1 and len(set(s for s, _ in items)) == 5 and len(set(ds)) >= 4:
            break
    ans = [s for s, d in items if d == tgt][0]
    ch = [s for s, _ in items]
    return dict(type="mc", prompt="다음 중 %s 원은 어느 것입니까?" % ("가장 큰" if big else "가장 작은"), choices=ch, answer=str(ch.index(ans) + 1),
                why="지름으로 바꾸어 비교: %s." % ", ".join("%d cm" % d for d in ds), topic="원의 크기 비교", level="하")


def row_svg(k, rpx, box=False, labels=None):
    W = 2 * rpx * k + 30; H = 2 * rpx + 22
    cy = 10 + rpx
    body = "".join(cir((15 + rpx + 2 * rpx * i, cy), rpx) + dot((15 + rpx + 2 * rpx * i, cy)) for i in range(k))
    if box:
        body += '<rect x="15" y="10" width="%d" height="%d"/>' % (2 * rpx * k, 2 * rpx)
    if labels:
        body += labels(15, cy, rpx)
    return svg(W, H, body)


def q4(r):
    k = r.randint(3, 6); rr = r.randint(2, 9)
    ans = 2 * rr * k
    rpx = min(18, 120 // k)
    def lab(x0, cy, rp):
        return ln((x0, cy + rp + 6), (x0 + 2 * rp * k, cy + rp + 6), w=0.8) + tx((x0 + rp * k, cy + rp + 4), "") + ln((x0, cy + rp + 2), (x0, cy + rp + 10), w=0.8) + ln((x0 + 2 * rp * k, cy + rp + 2), (x0 + 2 * rp * k, cy + rp + 10), w=0.8)
    fig = row_svg(k, rpx)
    ch, an = mclen(r, ans, [rr * k, 2 * rr * (k - 1), rr * (k + 1), 4 * rr * k])
    return dict(type="mc", prompt="반지름이 %d cm인 원 %d개를 그림과 같이 한 줄로 맞닿게 놓았습니다. 양 끝 사이의 길이는 몇 cm입니까?" % (rr, k), figure=fig,
                choices=ch, answer=an, why="지름 %d cm가 %d개: %d × %d = %d cm." % (2 * rr, k, 2 * rr, k, ans), topic="원을 이어 놓은 길이", level="하")


def q5(r):
    k = r.randint(2, 5); rr = r.randint(2, 8)
    a, b = 2 * rr * k, 2 * rr
    ans = 2 * (a + b)
    fig = row_svg(k, min(16, 110 // k), box=True)
    ch, an = mclen(r, ans, [a + b, 2 * (rr * k + rr), 2 * a, 4 * a, 2 * (a + rr)])
    return dict(type="mc", prompt="그림과 같이 직사각형 안에 반지름이 %d cm인 원 %d개를 꼭 맞게 그렸습니다. 직사각형의 네 변의 길이의 합은 몇 cm입니까?" % (rr, k), figure=fig,
                choices=ch, answer=an, why="가로 = 지름 %d개 = %d cm, 세로 = 지름 = %d cm. (%d + %d) × 2 = %d cm." % (k, a, b, a, b, ans), topic="직사각형 안의 원", level="중")


def two_in_big_svg(R, r1, scale):
    r2 = R - r1
    c = (15 + R * scale, 10 + R * scale)
    body = cir(c, R * scale) + dot(c)
    c1 = (c[0] - R * scale + r1 * scale, c[1]); c2 = (c[0] + R * scale - r2 * scale, c[1])
    body += cir(c1, r1 * scale) + cir(c2, r2 * scale) + dot(c1) + dot(c2) + ln((c[0] - R * scale, c[1]), (c[0] + R * scale, c[1]), w=0.6, dash=True)
    return svg(int(2 * R * scale + 30), int(2 * R * scale + 20), body)


def q6(r):
    while True:
        R = r.randint(6, 15); r1 = r.randint(2, R - 2)
        if r1 != R - r1:
            break
    ans = R - r1
    fig = two_in_big_svg(R, r1, 45 / R)
    ch, an = mclen(r, ans, [2 * R - r1, R - 2 * r1 if R - 2 * r1 > 0 else R + r1, 2 * (R - r1), R, 2 * R - 2 * r1 - 1])
    return dict(type="mc", prompt="그림과 같이 큰 원 안에 크기가 다른 작은 원 2개를 큰 원의 지름 위에 맞닿게 그렸습니다. 큰 원의 반지름이 %d cm, 작은 원 하나의 반지름이 %d cm일 때, 다른 작은 원의 반지름은 몇 cm입니까?" % (R, r1),
                figure=fig, choices=ch, answer=an,
                why="두 작은 원의 지름의 합 = 큰 원의 지름 %d cm. 다른 원의 지름 %d − %d = %d cm, 반지름 %d cm." % (2 * R, 2 * R, 2 * r1, 2 * R - 2 * r1, ans),
                topic="큰 원 안의 작은 원", level="중")


def three_touch_svg(a, b, c, names=("가", "나", "다"), W=200, H=120):
    # 중심 A(가), B(나), C(다): AB = a+b, BC = b+c, CA = c+a
    AB, BC, CA = a + b, b + c, c + a
    A = (0.0, 0.0); B = (float(AB), 0.0)
    x = (CA ** 2 - BC ** 2 + AB ** 2) / (2 * AB); y = math.sqrt(max(CA ** 2 - x * x, 0))
    C = (x, y)
    xs = [A[0] - a, B[0] + b, C[0] - c, C[0] + c]; ys = [A[1] - a, C[1] + c, B[1] - b]
    s = min((W - 36) / (max(xs) - min(xs)), (H - 36) / (max(ys) - min(ys)))
    T = lambda p: (18 + (p[0] - min(xs)) * s, H - 18 - (p[1] - min(ys)) * s)
    body = ""
    G = T(((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3))
    for P, rr, nm in ((A, a, names[0]), (B, b, names[1]), (C, c, names[2])):
        p = T(P); u = (p[0] - G[0], p[1] - G[1]); n = math.hypot(*u) or 1
        dd = 11 if rr * s >= 19 else rr * s + 9      # 작은 원은 이름을 원 밖에
        body += cir(p, rr * s) + dot(p) + tx((p[0] + dd * u[0] / n, p[1] + dd * u[1] / n), nm)
    body += '<polygon points="%s" stroke-width="0.9" stroke-dasharray="3 2"/>' % " ".join("%.1f,%.1f" % T(P) for P in (A, B, C))
    # 맞닿는지 확인(중심 사이 거리 = 반지름의 합)
    d = lambda P, Q: math.hypot(P[0] - Q[0], P[1] - Q[1])
    assert abs(d(A, B) - (a + b)) < 1e-9 and abs(d(B, C) - (b + c)) < 1e-9 and abs(d(C, A) - (c + a)) < 1e-6
    return svg(W, H, body)


def q7(r):
    a, b, c = r.sample(range(2, 10), 3)
    ans = 2 * (a + b + c)
    fig = three_touch_svg(a, b, c, W=220, H=140)
    ch, an = mclen(r, ans, [a + b + c, 4 * (a + b + c), 2 * (a + b + c) - min(a, b, c), 3 * (a + b + c)])
    return dict(type="mc", prompt="반지름이 각각 %d cm, %d cm, %d cm인 원 가, 나, 다가 그림과 같이 서로 맞닿아 있습니다. 세 원의 중심을 이은 삼각형의 세 변의 길이의 합은 몇 cm입니까?" % (a, b, c),
                figure=fig, choices=ch, answer=an,
                why="변은 (%d + %d) + (%d + %d) + (%d + %d) = %d cm: 반지름마다 두 번씩 들어간다." % (a, b, b, c, c, a, ans), topic="맞닿은 원의 중심", level="중")


def q8(r):
    while True:
        m, n = r.choice([(2, 2), (2, 3), (2, 4), (3, 3), (2, 5), (3, 4)])
        rr = r.randint(2, 7)
        P = 4 * rr * (m + n)
        if P < 200:
            break
    rp = min(12, 90 // n)
    body = "".join(cir((15 + rp + 2 * rp * j, 10 + rp + 2 * rp * i), rp) for i in range(m) for j in range(n))
    body += '<rect x="15" y="10" width="%d" height="%d"/>' % (2 * rp * n, 2 * rp * m)
    fig = svg(2 * rp * n + 30, 2 * rp * m + 20, body)
    ch, an = mclen(r, rr, [2 * rr, P // (2 * (m + n)), rr + 1, rr - 1 if rr > 1 else rr + 3, P // (m * n) if P % (m * n) == 0 else rr * 3])
    return dict(type="mc", prompt="그림과 같이 직사각형 안에 크기가 같은 원 %d개를 가로로 %d개, 세로로 %d개씩 꼭 맞게 그렸습니다. 직사각형의 네 변의 길이의 합이 %d cm일 때, 원의 반지름은 몇 cm입니까?" % (m * n, n, m, P),
                figure=fig, choices=ch, answer=an,
                why="네 변의 합은 지름 (%d + %d) × 2 = %d개: 지름 %d ÷ %d = %d cm, 반지름 %d cm." % (n, m, 2 * (m + n), P, 2 * (m + n), 2 * rr, rr), topic="직사각형 안의 원", level="중")


def chain_svg(k, rp, box=False):
    W = rp * (k + 1) + 30; H = 2 * rp + 20
    cy = 10 + rp
    body = "".join(cir((15 + rp + rp * i, cy), rp) + dot((15 + rp + rp * i, cy)) for i in range(k))
    if box:
        body += '<rect x="15" y="10" width="%d" height="%d"/>' % (rp * (k + 1), 2 * rp)
    return svg(W, H, body)


def q9(r):
    k = r.randint(3, 7); rr = r.randint(2, 9)
    ans = rr * (k + 1)
    ch, an = mclen(r, ans, [2 * rr * k, rr * k, 2 * rr * (k - 1), rr * (k + 2), rr * (k - 1)])
    return dict(type="mc", prompt="반지름이 %d cm인 원 %d개를 그림과 같이 원의 중심이 이웃한 원 위에 오도록 한 줄로 겹쳐 그렸습니다. 양 끝 사이의 길이는 몇 cm입니까?" % (rr, k),
                figure=chain_svg(k, min(20, 160 // (k + 1))), choices=ch, answer=an,
                why=                "양 끝 길이는 반지름 %d개: %d × %d = %d cm." % (k + 1, rr, k + 1, ans), topic="겹쳐 그린 원", level="상")


def q10(r):
    while True:
        r1, r2, r3 = r.randint(2, 6), r.randint(3, 9), r.randint(2, 6)
        if len({r1, r2, r3}) == 3:
            break
    ans = r1 + 2 * r2 + r3
    s = min(200 / (2 * (r1 + r2 + r3)), 32 / max(r1, r2, r3))
    cy = 16 + max(r1, r2, r3) * s
    x1 = 10 + r1 * s; x2 = x1 + (r1 + r2) * s; x3 = x2 + (r2 + r3) * s
    body = cir((x1, cy), r1 * s) + cir((x2, cy), r2 * s) + cir((x3, cy), r3 * s) + ln((x1, cy), (x3, cy), w=0.9)
    up = lambda rad: 10 if rad * s >= 19 else rad * s + 8       # 작은 원은 이름을 원 위쪽 밖에
    body += dot((x1, cy)) + dot((x3, cy)) + dot((x2, cy)) + tx((x1, cy - up(r1)), "ㄱ") + tx((x3, cy - up(r3)), "ㄷ") + tx((x2, cy - up(r2)), "ㄴ")
    fig = svg(int(2 * (r1 + r2 + r3) * s + 20), int(2 * max(r1, r2, r3) * s + 28), body)
    ch, an = mclen(r, ans, [r1 + r2 + r3, 2 * (r1 + r2 + r3), r1 + r2 + r3 + r2 + 1, 2 * (r1 + r3) + r2, r2 * 2])
    return dict(type="mc", prompt="반지름이 %d cm, %d cm, %d cm인 세 원의 중심 ㄱ, ㄴ, ㄷ이 한 직선 위에 있고, 이웃한 두 원은 맞닿아 있습니다. 선분 ㄱㄷ의 길이는 몇 cm입니까?" % (r1, r2, r3),
                figure=fig, choices=ch, answer=an, why="ㄱㄴ = %d + %d, ㄴㄷ = %d + %d: 합 %d cm (가운데 원은 지름이 들어간다)." % (r1, r2, r2, r3, ans),
                topic="맞닿은 원의 중심 사이", level="상")


def q11(r):
    m = r.choice([3, 4]); rr = r.randint(2, 8)
    ans = 3 * 2 * rr * (m - 1)
    rp = 11 if m == 4 else 14
    cs = []
    for row in range(m):
        for j in range(row + 1):
            cs.append((15 + rp * (m - 1 - row) + rp + 2 * rp * j, 10 + rp + row * rp * math.sqrt(3)))
    body = "".join(cir(c, rp) for c in cs)
    corners = [cs[0], cs[-m], cs[-1]]
    body += '<polygon points="%s" stroke-width="0.9" stroke-dasharray="3 2"/>' % " ".join("%.1f,%.1f" % c for c in corners) + "".join(dot(c) for c in corners)
    fig = svg(int(2 * rp * m + 30), int(2 * rp + (m - 1) * rp * math.sqrt(3) + 20), body)
    n = m * (m + 1) // 2
    ch, an = mclen(r, ans, [3 * 2 * rr * m, 3 * rr * (m - 1), 2 * rr * n, 3 * 2 * rr * (m - 1) + 2 * rr, 6 * rr])
    return dict(type="mc", prompt="반지름이 %d cm인 원 %d개를 그림과 같이 서로 맞닿게 삼각형 모양으로 쌓았습니다. 세 꼭짓점에 있는 원의 중심을 이은 삼각형의 세 변의 길이의 합은 몇 cm입니까?" % (rr, n),
                figure=fig, choices=ch, answer=an,
                why="한 변에 원 %d개가 놓여 중심 사이가 지름 %d개 = %d cm. 세 변: %d × 3 = %d cm." % (m, m - 1, 2 * rr * (m - 1), 2 * rr * (m - 1), ans),
                topic="쌓은 원의 중심", level="상")


def q12(r):
    while True:
        R = r.randint(5, 12); rr = r.randint(3, R - 1); w = r.randint(2, 2 * rr - 2)
        if w < 2 * rr:
            break
    ans = 2 * R + 2 * rr - w
    s = min(200 / ans, 34 / R)
    c1 = (16 + R * s, 10 + R * s); c2 = (16 + (2 * R - w + rr) * s, 10 + R * s)
    body = cir(c1, R * s) + cir(c2, rr * s) + dot(c1) + dot(c2) + ln((16, c1[1]), (16 + ans * s, c1[1]), w=0.8)
    body += tx((9, c1[1] - 2), "ㄱ") + tx((24 + ans * s, c1[1] - 2), "ㄴ")
    fig = svg(int(ans * s + 34), int(2 * R * s + 20), body)
    ch, an = mclen(r, ans, [2 * R + 2 * rr, R + rr - w, 2 * R + 2 * rr + w, R + rr + w, 2 * R + rr - w])
    return dict(type="mc", prompt="반지름이 %d cm인 원과 반지름이 %d cm인 원을 그림과 같이 두 원의 중심이 선분 ㄱㄴ 위에 오도록 겹쳐 그렸습니다. 두 원이 겹친 부분의 선분 ㄱㄴ 위의 길이가 %d cm일 때, 선분 ㄱㄴ의 길이는 몇 cm입니까?" % (R, rr, w),
                figure=fig, choices=ch, answer=an, why="두 원의 지름의 합 %d + %d에서 겹친 %d cm를 한 번 뺀다: %d cm." % (2 * R, 2 * rr, w, ans),
                topic="겹쳐 그린 원", level="상")


# ---------------------------------------------------------------- 서답·서술
def s13(r):
    k = r.randint(3, 6); rr = r.randint(2, 9)
    L = 2 * rr * k
    return dict(type="short", prompt="가로가 %d cm인 직사각형 안에 크기가 같은 원 %d개를 가로로 한 줄로 꼭 맞게 그렸습니다. 원의 반지름은 몇 cm입니까?" % (L, k),
                answer=str(rr), accept=["%dcm" % rr, "%d cm" % rr], unit="cm", why="지름 = %d ÷ %d = %d cm, 반지름 %d cm." % (L, k, 2 * rr, rr),
                topic="직사각형 안의 원", level="중")


def s14(r):
    n = r.choice([2, 3, 4, 5, 6]); rr = r.randint(2, 9)
    R = n * rr
    prompt = "반지름이 %d cm인 큰 원 안에 크기가 같은 작은 원 %d개를 큰 원의 지름 위에 한 줄로 꼭 맞게 그렸습니다. 작은 원의 반지름은 몇 cm인지 구하시오. (풀이 과정을 쓰시오.)" % (R, n)
    model = "큰 원의 지름은 %d × 2 = %d cm. 작은 원 %d개의 지름의 합이 %d cm이므로 작은 원의 지름은 %d ÷ %d = %d cm, 반지름은 %d ÷ 2 = %d cm." % (R, 2 * R, n, 2 * R, 2 * R, n, 2 * rr, 2 * rr, rr)
    return dict(type="essay", prompt=prompt, answer="%d cm" % rr, h=36, model=model,
                keyPoints=["큰 원의 지름 %d cm" % (2 * R), "작은 원의 지름 %d cm" % (2 * rr), "반지름 %d cm" % rr],
                rubric=[{"text": "큰 원의 지름 %d cm를 구함" % (2 * R), "points": 3}, {"text": "작은 원의 지름 %d ÷ %d = %d cm를 구함" % (2 * R, n, 2 * rr), "points": 3},
                        {"text": "작은 원의 반지름 %d cm" % rr, "points": 2}],
                topic="큰 원 안의 작은 원", level="중상")


def s15(r):
    while True:
        a, b, c = r.randint(2, 8), r.randint(2, 8), r.randint(2, 9)
        if len({a, b, c}) == 3:
            break
    P = 2 * (a + b + c)
    prompt = ("세 원 가, 나, 다가 그림과 같이 서로 맞닿아 있습니다. 원 가의 반지름은 %d cm, 원 나의 지름은 %d cm이고, 세 원의 중심을 이은 삼각형의 세 변의 길이의 합은 %d cm입니다. "
              "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 원 가와 원 나의 중심 사이의 거리는 몇 cm입니까?\n(2) 원 다의 반지름은 몇 cm입니까?") % (a, 2 * b, P)
    model = "(1) 원 나의 반지름은 %d ÷ 2 = %d cm. 중심 사이의 거리 = %d + %d = %d cm. (2) 세 변의 합은 각 반지름을 두 번씩 더한 것: (%d + %d + 다의 반지름) × 2 = %d, %d + %d + 다의 반지름 = %d, 다의 반지름 = %d cm." % (
        2 * b, b, a, b, a + b, a, b, P, a, b, P // 2, c)
    return dict(type="essay", prompt=prompt, figure=three_touch_svg(a, b, c, W=230, H=145), answer="(1) %d cm (2) %d cm" % (a + b, c), h=36, model=model,
                keyPoints=["나의 반지름 %d cm" % b, "(1) %d cm" % (a + b), "세 변의 합 = 반지름의 합 × 2", "(2) %d cm" % c],
                rubric=[{"text": "원 나의 반지름 %d cm를 구함" % b, "points": 2}, {"text": "(1) %d cm" % (a + b), "points": 2},
                        {"text": "세 변의 합이 세 반지름의 합의 2배임을 이용함(%d ÷ 2 = %d)" % (P, P // 2), "points": 3}, {"text": "(2) %d cm" % c, "points": 3}],
                topic="맞닿은 원의 중심", level="상")


def s16(r):
    k = r.randint(4, 11); rr = r.randint(2, 8)
    W, H = rr * (k + 1), 2 * rr
    P = 2 * (W + H)
    prompt = ("반지름이 %d cm인 원 여러 개를 그림과 같은 규칙으로 원의 중심이 이웃한 원 위에 오도록 한 줄로 겹쳐 그리고, 원들을 둘러싸도록 꼭 맞게 직사각형을 그렸습니다. "
              "직사각형의 네 변의 길이의 합이 %d cm일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 직사각형의 세로와 가로는 각각 몇 cm입니까?\n(2) 그린 원은 모두 몇 개입니까?") % (rr, P)
    model = ("(1) 세로는 원의 지름 %d cm. 가로 + 세로 = %d ÷ 2 = %d cm이므로 가로 = %d − %d = %d cm. "
             "(2) 원이 1개 늘 때마다 가로는 반지름 %d cm씩 늘고, 원이 n개이면 가로는 반지름 (n + 1)개. %d ÷ %d = %d이므로 n + 1 = %d, 원은 %d개.") % (
        H, P, P // 2, P // 2, H, W, rr, W, rr, k + 1, k + 1, k)
    # 그림: 앞의 원 3개와 마지막 원만 그리고 가운데는 '…' (원의 수가 드러나지 않게)
    rp = 16
    xs = [14 + rp, 14 + 2 * rp, 14 + 3 * rp, 14 + 7 * rp]
    body = "".join(cir((x, 10 + rp), rp) + dot((x, 10 + rp)) for x in xs)
    body += '<rect x="14" y="10" width="%d" height="%d"/>' % (8 * rp, 2 * rp) + tx((14 + 5 * rp, 10 + rp), "…")
    fig = svg(8 * rp + 28, 2 * rp + 20, body)
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) 세로 %d cm, 가로 %d cm (2) %d개" % (H, W, k), h=46, model=model,
                keyPoints=["세로 = 지름 %d cm" % H, "가로 %d cm" % W, "가로 = 반지름 × (원의 수 + 1)", "(2) %d개" % k],
                rubric=[{"text": "세로가 원의 지름 %d cm임을 구함" % H, "points": 3}, {"text": "가로 %d cm를 구함" % W, "points": 4},
                        {"text": "가로가 반지름의 (원의 수 + 1)배임을 찾음", "points": 4}, {"text": "(2) %d개" % k, "points": 3}],
                topic="겹쳐 그린 원과 직사각형", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
