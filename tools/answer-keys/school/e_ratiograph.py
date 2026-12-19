"""여러 가지 그래프(초6-1 e56-line) 그림 도구 — 띠그래프·원그래프·그림그래프 SVG 와 비율 자료 뽑기 (2026-12-20).
값(백분율)에서 바로 좌표를 계산해 그린다. 백분율은 5의 배수, 원그래프 조각은 10% 이상(글자가 들어가게)."""
import math
from common import F
from e56_util import svg, txt, ln

NICE_N = [40, 60, 80, 100, 120, 160, 200, 240, 300, 400, 500, 600]


def parts(r, m, lo=10, step=5, distinct=True):
    """합이 100인 백분율 m개(각 lo 이상, step 배수), 큰 것부터"""
    while True:
        units = 100 // step
        cuts = sorted(r.sample(range(1, units), m - 1))
        p = [b - a for a, b in zip([0] + cuts, cuts + [units])]
        p = sorted((x * step for x in p), reverse=True)
        if min(p) >= lo and (not distinct or len(set(p)) == m):
            return p


def _lab(x, y, name, pct, hide, w):
    s = ""
    pc = "(?%)" if hide else "(%d%%)" % pct
    if w >= 25:
        s += '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="%d">%s</text>' % (x, y - 2, 10 if w >= 34 or len(name) <= 2 else 9, name)
        s += '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="9">%s</text>' % (x, y + 10, pc)
    else:
        s += '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="8">%s</text>' % (x, y + 4, pc)
    return s


def band_svg(rows, W=290):
    """rows: [(왼쪽 이름 또는 "", names, pcts, hide_set)] — 띠그래프(위에 0~100 눈금)"""
    lw = 6
    x0, x1 = lw, W - 8
    bw = x1 - x0
    body = ""
    scale = not any(rw[3] for rw in rows)   # 지워진 칸이 있으면 눈금을 그리지 않는다(눈금으로 답을 읽지 못하게)
    if scale:
        for t in range(0, 101, 10):
            x = x0 + bw * t / 100
            body += ln(x, 14, x, 19, w=0.8) + '<text x="%.1f" y="11" text-anchor="middle" font-size="8">%d</text>' % (x, t)
        body += ln(x0, 19, x1, 19, w=0.8)
    y = 24 if scale else 6
    for label, names, pcts, hide in rows:
        assert sum(pcts) == 100
        if label:
            body += '<text x="%d" y="%d" font-size="10" font-weight="bold">%s</text>' % (lw, y + 9, label)
            y += 13
        # 지워진 칸이 둘 이상이면 그 칸들의 폭을 똑같이 나눠 그린다(폭의 비로 답을 읽지 못하게)
        hs = [i for i in range(len(pcts)) if i in hide]
        wd = list(pcts)
        if len(hs) >= 2:
            tot = sum(pcts[i] for i in hs)
            for i in hs:
                wd[i] = F(tot, len(hs))
        acc = 0
        for i, (nm, p) in enumerate(zip(names, pcts)):
            xa = x0 + bw * float(acc) / 100; xb = x0 + bw * float(acc + wd[i]) / 100
            body += '<rect x="%.1f" y="%d" width="%.1f" height="30" fill="#fff" stroke="#000" stroke-width="1"/>' % (xa, y, xb - xa)
            body += _lab((xa + xb) / 2, y + 15, nm, p, i in hide, xb - xa)
            acc += wd[i]
        y += 38
    if scale:
        body += '<text x="%d" y="11" text-anchor="start" font-size="8">(%%)</text>' % (x1 + 9)
    return svg(W + 22, y - 4, body)


def pie_svg(names, pcts, hide=(), R=66, title=None):
    assert sum(pcts) == 100 and min(pcts) >= 10
    cx, cy = 92, R + 20 + (14 if title else 0)
    body = ""
    if title:
        body += txt(cx, 12, title)
    body += '<circle cx="%d" cy="%d" r="%d" fill="#fff" stroke="#000" stroke-width="1"/>' % (cx, cy, R)
    for t in range(20):                     # 5%마다 눈금
        th = math.radians(-90 + 18 * t)
        a, b = R, R + (6 if t % 5 == 0 else 3)
        body += ln(cx + a * math.cos(th), cy + a * math.sin(th), cx + b * math.cos(th), cy + b * math.sin(th), w=0.8)
        if t % 5 == 0:
            body += '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="8">%d</text>' % (cx + (R + 13) * math.cos(th), cy + (R + 13) * math.sin(th) + 3, t * 5)
    acc = 0
    for i, (nm, p) in enumerate(zip(names, pcts)):
        th = math.radians(-90 + 3.6 * acc)
        body += ln(cx, cy, cx + R * math.cos(th), cy + R * math.sin(th))
        mid = math.radians(-90 + 3.6 * (acc + p / 2))
        rr = R * (0.55 if p >= 20 else 0.66)
        body += _lab(cx + rr * math.cos(mid), cy + rr * math.sin(mid), nm, p, i in hide, 40)
        acc += p
    return svg(190, cy + R + 20, body)


def pic_svg(names, vals, U, u, unit, hide=()):
    """그림그래프: 큰 그림 U, 작은 그림 u (U = 10u). 값은 u 의 배수"""
    rh = 17; lw = 46
    body = ""
    for i, (nm, v) in enumerate(zip(names, vals)):
        y = 6 + i * rh
        body += ln(4, y, 276, y, w=0.6) + '<text x="%d" y="%.1f" text-anchor="middle" font-size="10">%s</text>' % (lw // 2, y + 12.5, nm)
        if i in hide:
            body += txt(lw + 30, y + 12.5, "?")
            continue
        big, small = v // U, (v % U) // u
        assert big * U + small * u == v
        x = lw + 10
        for _ in range(big):
            body += '<circle cx="%.1f" cy="%.1f" r="5.5" fill="#999" stroke="#000"/>' % (x, y + rh / 2); x += 13
        x += 2
        for _ in range(small):
            body += '<circle cx="%.1f" cy="%.1f" r="3" fill="#fff" stroke="#000"/>' % (x, y + rh / 2); x += 8
        assert x < 276, (v, U, u)
    yb = 6 + len(names) * rh
    body += ln(4, yb, 276, yb, w=0.6) + ln(lw, 6, lw, yb, w=0.6)
    body += '<circle cx="150" cy="%d" r="5.5" fill="#999" stroke="#000"/>' % (yb + 11) + '<text x="159" y="%d" font-size="10">%s %s</text>' % (yb + 15, _n(U), unit)
    body += '<circle cx="216" cy="%d" r="3" fill="#fff" stroke="#000"/>' % (yb + 11) + '<text x="223" y="%d" font-size="10">%s %s</text>' % (yb + 15, _n(u), unit)
    return svg(280, yb + 20, body)


def _n(v):
    return str(v)
