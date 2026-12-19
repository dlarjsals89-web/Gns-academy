"""꺾은선그래프 그림 도구 — 예전 gen_e56-line.py(초6 꺾은선그래프)에서 떼어 냄(2026-12-20).
2022 개정에서 꺾은선그래프는 초4(e34-graph 「막대그래프와 꺾은선그래프」)로 옮겨 갔고, e56-line 은 「여러 가지 그래프」가 되었다.
graph(): 값에서 바로 좌표를 계산해 그린다(물결선·두 줄 범례 지원)."""
from common import *
from e56_util import svg, txt, ln, dec

def graph(xl, series, y0, step, nl, every, yunit, xunit="", names=None, plot_h=None):
    """xl: 가로 눈금 이름, series: 값 목록들(None = 지워진 점), y0: 맨 아래 눈금 값, step: 눈금 한 칸, nl: 칸 수,
    every: 몇 칸마다 수를 적을지, y0 > 0 이면 물결선"""
    for vals in series:
        for v in vals:
            if v is not None:
                assert y0 <= v <= y0 + step * nl and ((F(v) - y0) / step).denominator == 1, ("눈금 위에 없는 값", v)
    if plot_h is None:
        # 한 칸이 4.4px 이상, 수를 적은 눈금 사이가 12.5px 이상(글자 겹침 방지)
        plot_h = int(min(100, max(44, nl * 4.2, (nl / every) * 12.5)))
    L, T = 34, 16
    wave = 9 if y0 > 0 else 0   # 물결선 자리: 0 눈금과 맨 아래 눈금 사이
    if xunit and all(str(s).endswith(xunit) for s in xl):
        xunit = ""               # '3월 … (월)' 처럼 단위가 두 번 나오지 않게
    W = 30 * len(xl) if len(xl) <= 5 else 25 * len(xl)
    ch = F(plot_h) / nl
    dx = W / len(xl)
    body = ""
    for i in range(nl + 1):
        y = T + float(plot_h - ch * i)
        body += '<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#999" stroke-width="%s"/>' % (L, y, L + W, y, "0.8" if i % every == 0 else "0.4")
        if i % every == 0:
            body += txt(L - 3, y + 3.5, dec(F(y0) + step * i), "end")
    for j in range(len(xl) + 1):
        x = L + dx * j
        body += '<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#bbb" stroke-width="0.4"/>' % (x, T, x, T + plot_h)
    base = T + plot_h + wave
    body += ln(L, T, L, base) + ln(L, base, L + W, base)
    if wave:  # 물결선: 0 과 맨 아래 눈금 사이를 가로질러 그린다
        yw = T + plot_h + wave / 2.0
        d = "M%d %.1f" % (L - 4, yw) + " q3 -3 6 0 t6 0" + " t6 0" * int((W + 8 - 12) // 6)
        body += '<path class="wave" d="%s" fill="none" stroke="#000" stroke-width="0.8"/>' % d
        body += '<text class="zero" x="%.1f" y="%.1f" text-anchor="end">0</text>' % (L - 6, base + 3.5)
    for j, s in enumerate(xl):
        body += txt(L + dx * (j + .5), base + 13, s)
    body += txt(L - 3, T - 8, "(%s)" % yunit, "end")
    if xunit:
        body += txt(L + W + 4, base + 13, "(%s)" % xunit, "start")
    marks = ["circle", "rect"]
    for si, vals in enumerate(series):
        pts = []
        for j, v in enumerate(vals):
            if v is None:
                pts.append(None); continue
            x = L + dx * (j + .5); y = T + float(plot_h - ch * ((F(v) - y0) / step))
            pts.append((x, y))
        for a, b in zip(pts, pts[1:]):
            if a and b:
                body += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1.4"%s/>' % (a[0], a[1], b[0], b[1], ' stroke-dasharray="4,2"' if si == 1 else "")
        for p in pts:
            if p:
                body += ('<circle cx="%.1f" cy="%.1f" r="2.6" fill="#000"/>' % p) if si == 0 else ('<rect x="%.1f" y="%.1f" width="5" height="5" fill="#fff" stroke="#000"/>' % (p[0] - 2.5, p[1] - 2.5))
    hgt = base + 15
    wid = L + W + 34
    if names:   # 범례는 그래프 오른쪽에(세로 공간을 아끼려고 — 2쪽이 넘치지 않게)
        lx, ly = L + W + (26 if xunit else 10), T + plot_h / 2.0 - 8
        body += ('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#000" stroke-width="1.4"/><circle class="lg" cx="%d" cy="%.1f" r="2.6"/>' % (lx, ly, lx + 18, ly, lx + 9, ly)
                 + txt(lx + 22, ly + 3.5, names[0], "start")
                 + '<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#000" stroke-width="1.4" stroke-dasharray="4,2"/><rect class="lg" x="%.1f" y="%.1f" width="5" height="5" fill="#fff" stroke="#000"/>' % (lx, ly + 16, lx + 18, ly + 16, lx + 6.5, ly + 13.5)
                 + txt(lx + 22, ly + 19.5, names[1], "start"))
        wid = lx + 22 + 10 * max(len(n) for n in names) + 6
    return svg(wid, int(hgt), body).replace('font-size="11"', 'font-size="10"')


HOURS = ["오전 9시", "오전 10시", "오전 11시", "낮 12시", "오후 1시", "오후 2시", "오후 3시"]
HX = ["9", "10", "11", "12", "1", "2", "3"]


def hours(r):
    s0 = r.choice([8, 9, 10])
    hs = list(range(s0, s0 + 6))
    ho = ["오전 %d시" % h if h < 12 else ("낮 12시" if h == 12 else "오후 %d시" % (h - 12)) for h in hs]
    return ho, [str(h if h <= 12 else h - 12) for h in hs], r.choice(["교실", "운동장", "거실", "온실", "도서관"])
MONTHS = ["%d월" % m for m in range(3, 10)]
DAYS = ["월", "화", "수", "목", "금"]


def walk(r, n, lo, hi, step, kmax=4, allow_flat=False):
    """lo~hi 사이, step의 배수로 움직이는 값 n개"""
    v = [lo + step * r.randint(0, int((hi - lo) / step))]
    while len(v) < n:
        d = step * r.randint(-kmax, kmax)
        if (d == 0 and not allow_flat):
            continue
        x = v[-1] + d
        if lo <= x <= hi:
            v.append(x)
    return v


def temp_graph(r, n=6):
    """기온 그래프: 눈금 한 칸 1도 또는 0.5도, 물결선"""
    step = r.choice([F(1), F(1), F(1, 2)])
    base = r.randint(8, 20)
    vals = walk(r, n, F(base), F(base) + 9 * step, step, 3)
    y0 = F(int(min(vals)) - r.randint(0, 1))
    nl = int((max(vals) - y0) / step) + 1
    every = 5 if step == 1 else 2
    nl = -(-nl // every) * every
    return vals, y0, step, nl, every


def two(r, n=5, lo=10, hi=22, step=F(1)):
    while True:
        a = walk(r, n, F(lo), F(hi), step, 3)
        b = walk(r, n, F(lo), F(hi), step, 3)
        d = [abs(x - y) for x, y in zip(a, b)]
        if d.count(max(d)) == 1 and max(d) > 0 and d.count(0) <= 1:   # 두 선이 여러 달 겹쳐 한 선이 가려지지 않게
            return a, b, d


def mm(r):
    m0 = r.randint(3, 7)
    return ["%d월" % (m0 + i) for i in range(5)]


