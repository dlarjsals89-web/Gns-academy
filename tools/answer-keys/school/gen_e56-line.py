#!/usr/bin/env python3
"""초6-08 꺾은선그래프 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 5). 그래프는 값에서 바로 좌표를 계산해 그린다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from e56_util import *

META = dict(unit="e56-line", tag="초6-08", title="꺾은선그래프", grade="초6")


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


def q1(r):
    HOURS, HX, place = hours(r)
    vals, y0, step, nl, every = temp_graph(r)
    j = r.randrange(len(vals))
    ans = vals[j]
    ch, k = mc(r, ans, [ans + step, ans - step, ans + 2 * step, vals[j - 1] if j else ans + 3 * step, ans - 2 * step], fmt=dec, lo=y0 - step, hi=y0 + step * nl)   # 보기는 그래프 눈금 범위 안의 값만
    return dict(type="mc", prompt="다음은 어느 날 %s의 기온을 나타낸 꺾은선그래프입니다. %s의 기온은 몇 °C입니까?" % (place, HOURS[j]),
                figure=graph(HX[:len(vals)], [vals], y0, step, nl, every, "°C", "시"), choices=ch, answer=k,
                why="세로 눈금 한 칸은 %s °C이므로 %s의 기온은 %s °C" % (dec(step), HOURS[j], dec(ans)), topic="꺾은선그래프 읽기", level="하")


def q2(r):
    HOURS, HX, place = hours(r)
    kind = r.choice(["오른", "내린"])
    while True:
        vals, y0, step, nl, every = temp_graph(r)
        d = [vals[i + 1] - vals[i] for i in range(len(vals) - 1)]
        best = max(d) if kind == "오른" else min(d)
        if d.count(best) == 1 and (best > 0 if kind == "오른" else best < 0):
            break
    j = d.index(best)
    ans = "%s시~%s시" % (HX[j], HX[j + 1])
    opts = ["%s시~%s시" % (HX[i], HX[i + 1]) for i in range(len(d))]
    ch = opts[:]; k = str(opts.index(ans) + 1)
    return dict(type="mc", prompt="다음은 어느 날 %s의 기온을 나타낸 꺾은선그래프입니다. 기온이 가장 많이 %s 때는 언제입니까?" % (place, kind),
                figure=graph(HX[:len(vals)], [vals], y0, step, nl, every, "°C", "시"), choices=ch, answer=k,
                why="선분이 가장 많이 기울어진 곳: %s (%s °C %s)" % (ans, dec(abs(best)), kind.replace("린", "림").replace("른", "름")), topic="변화가 가장 큰 때", level="하")


def q3(r):
    step = r.choice([F(1, 2), F(2), F(5), F(10), F(20), F(1, 5)])
    every = 5
    nl = 10
    y0 = step * r.randint(0, 6) * 5 if step >= 1 else F(r.randint(0, 6))
    n = 5
    vals = walk(r, n, y0 + step, y0 + step * nl, step, 3)
    ans = step
    wrong = [step * 5, step * 2, step / 2, step * 10, F(1) if step != 1 else F(2)]
    ch, k = mc(r, ans, wrong, fmt=dec, lo=0)
    unit, what = r.choice([("cm", "식물의 키"), ("kg", "강아지의 무게"), ("mm", "강수량")]) if step < 5 else r.choice([("명", "도서관 방문자 수"), ("개", "빵 판매량")])
    sp = "" if unit in ("명", "개") else " "
    return dict(type="mc", prompt="다음은 %s 조사하여 나타낸 꺾은선그래프입니다. 세로 눈금 한 칸은 %s 나타냅니까?" % (jo(what, "을", "를"), jo("몇 " + unit, "을", "를")),
                figure=graph(MONTHS[:n], [vals], y0, step, nl, every, unit, "월"), choices=ch, answer=k,
                why="수가 적힌 눈금 사이 %s %d칸으로 나누었으므로 한 칸은 %s%s" % (jo(dec(step * 5) + sp + unit, "을", "를"), every, dec(step) + sp + unit, ""), topic="세로 눈금 읽기", level="하")


LT = ["꺾은선그래프는 시간에 따라 변하는 양을 나타내기에 알맞습니다.", "선분이 많이 기울어질수록 변화가 큽니다.", "물결선을 사용하면 필요 없는 부분을 줄여 나타낼 수 있습니다.",
      "꺾은선그래프로 조사하지 않은 중간 값을 예상할 수 있습니다.", "선분이 오른쪽 아래로 내려가면 값이 줄어든 것입니다."]
LF = ["선분이 많이 기울어질수록 변화가 작습니다.", "꺾은선그래프에서는 중간 값을 전혀 예상할 수 없습니다.", "선분이 오른쪽 위로 올라가면 값이 줄어든 것입니다.",
      "꺾은선그래프는 종류별 수량을 비교하기에 가장 알맞습니다.", "물결선은 그래프의 맨 위쪽에만 넣을 수 있습니다."]


def q4(r):
    bad = r.choice(LF)
    ch, k = smc(r, bad, r.sample(LT, 4))
    return dict(type="mc", prompt="꺾은선그래프에 대한 설명으로 옳지 않은 것은?", choices=ch, answer=k, why="옳지 않은 것: " + bad, topic="꺾은선그래프의 특징", level="하")


def q5(r):
    HOURS, HX, place = hours(r)
    while True:
        vals, y0, step, nl, every = temp_graph(r)
        j = r.randrange(len(vals) - 1)
        if vals[j] != vals[j + 1]:
            break
    ans = (vals[j] + vals[j + 1]) / 2
    lab = HOURS[j] + " 30분"
    ch, k = mc(r, ans, [vals[j], vals[j + 1], ans + step, ans - step, vals[j] + vals[j + 1]], fmt=dec)
    return dict(type="mc", prompt="다음은 어느 날 " + place + "의 기온을 1시간마다 잰 표입니다. 이 표를 꺾은선그래프로 나타냈을 때, %s의 기온은 약 몇 °C였을까요?" % lab,
                table={"head": [], "rows": [["시각"] + [h + "시" for h in HX[:len(vals)]], ["기온(°C)"] + [dec(v) for v in vals]]}, choices=ch, answer=k,
                why="%s(%s °C)와 %s(%s °C)를 이은 선분의 가운데이므로 약 %s °C" % (HOURS[j], dec(vals[j]), HOURS[j + 1], dec(vals[j + 1]), dec(ans)), topic="그래프로 중간값 예상하기", level="중")


GOOD = ["하루 동안 운동장의 기온 변화", "월별 내 키의 변화", "연도별 우리 마을 인구의 변화", "일주일 동안 강아지 무게의 변화", "시간에 따른 물의 온도 변화"]
BAD = ["우리 반 학생들이 좋아하는 과일", "마을별 학생 수", "종류별 책의 수", "반별 안경 쓴 학생 수", "나라별 금메달 수"]


def q6(r):
    kind = r.choice(["알맞은", "알맞지 않은"])
    if kind == "알맞은":
        ans = r.choice(GOOD); wrong = r.sample(BAD, 4)
    else:
        ans = r.choice(BAD); wrong = r.sample(GOOD, 4)
    ch, k = smc(r, ans, wrong)
    return dict(type="mc", prompt="꺾은선그래프로 나타내기에 %s 것은?" % kind, choices=ch, answer=k,
                why="꺾은선그래프는 시간에 따라 변하는 양을 나타내기에 알맞다.", topic="꺾은선그래프의 쓰임", level="중")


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


def q7(r):
    a, b, d = two(r)
    j = d.index(max(d))
    pa, pb = ["%d반" % x for x in sorted(r.sample(range(1, 8), 2))]
    MM = mm(r)
    ans = MM[j]
    ch = MM[:]; k = str(j + 1)
    y0 = F(((int(min(a + b)) - 1) // 5) * 5)
    nl = int(max(a + b) - y0) + 1
    nl = -(-nl // 5) * 5
    return dict(type="mc", prompt="다음은 %s %s의 월별 도서 대출 수를 나타낸 꺾은선그래프입니다. 두 반의 대출 수의 차가 가장 큰 때는 언제입니까?" % (jo(pa, "과", "와"), pb),
                figure=graph(MM, [a, b], y0, F(1), nl, 5, "권", "월", names=[pa, pb]), choices=ch, answer=k,
                why="두 점 사이의 간격이 가장 넓은 때: %s (%s권)" % (ans, dec(max(d))), topic="두 꺾은선그래프 비교", level="중")


def q8(r):
    while True:
        n = 7
        vals = walk(r, n, F(30), F(54), F(2), 4)
        dec_cnt = sum(1 for i in range(n - 1) if vals[i + 1] < vals[i])
        if 1 <= dec_cnt <= 5:
            break
    y0 = F((int(min(vals)) // 10) * 10)
    nl = int((max(vals) - y0) / 2) + 1
    nl = -(-nl // 5) * 5
    days = ["1일", "2일", "3일", "4일", "5일", "6일", "7일"]
    kind = r.choice(["줄어든", "늘어난"])
    down = kind == "줄어든"
    hit = [i + 1 for i in range(n - 1) if (vals[i + 1] < vals[i]) == down]   # walk 는 같은 값이 이어지지 않는다
    assert all(vals[i + 1] != vals[i] for i in range(n - 1))
    cnt = len(hit)
    ch, k = mc(r, cnt, [n - 1 - cnt, cnt + 1, cnt - 1, n - cnt, cnt + 2], lo=0, hi=7, fmt=lambda v: "%d번" % v)
    it8 = r.choice(["빵", "김밥", "도넛", "샌드위치"])
    return dict(type="mc", prompt="다음은 어느 가게의 7일 동안 " + it8 + " 판매량을 나타낸 꺾은선그래프입니다. 판매량이 전날보다 %s 날은 모두 몇 번 있습니까?" % kind,
                figure=graph(["1", "2", "3", "4", "5", "6", "7"], [vals], y0, F(2), nl, 5, "개", "일"), choices=ch, answer=k,
                why="선분이 오른쪽 %s 곳: %s → %d번" % ("아래로 내려간" if down else "위로 올라간", ", ".join(days[i] for i in hit), cnt), topic="변화의 방향 읽기", level="중")


def q9(r):
    while True:
        vals = walk(r, 5, F(20), F(80), F(5), 3)
        if vals.count(max(vals)) == 1 and vals.count(min(vals)) == 1:
            break
    p = r.choice(range(500, 3001, 100))
    toy = r.choice(["인형", "필통", "모자", "장난감 자동차"])
    MM = mm(r)
    ans = int((max(vals) - min(vals)) * p)
    y0 = F((int(min(vals)) // 10) * 10 - 10) if min(vals) >= 30 else F(0)
    nl = int((max(vals) - y0) / 5) + 1
    nl = -(-nl // 2) * 2
    ch, k = mc(r, ans, [int(max(vals) * p), int(min(vals) * p), ans + p * 5, int((max(vals) - min(vals)) * 100), ans - p * 5], lo=0, fmt=lambda v: "%d원" % v)
    return dict(type="mc", prompt="다음은 어느 가게의 월별 %s 판매량을 나타낸 꺾은선그래프입니다. %s 한 개를 팔 때 %d원의 이익이 남는다면, 이익이 가장 많은 달과 가장 적은 달의 이익의 차는 얼마입니까?" % (toy, toy, p),
                figure=graph(MM, [vals], y0, F(5), nl, 2, "개", "월"), choices=ch, answer=k,
                why="판매량의 차 %s − %s = %s (개), %s × %d = %d (원)" % (dec(max(vals)), dec(min(vals)), dec(max(vals) - min(vals)), dec(max(vals) - min(vals)), p, ans), topic="그래프 값의 활용", level="상")


def q10(r):
    st = r.choice([F(1), F(2), F(1, 2)])
    g = st * r.randint(2, 4)
    a0 = st * r.randint(2, 10)
    vals = [a0 + g * i for i in range(5)]
    t = r.randint(7, 10)
    ans = a0 + g * (t - 1)
    what = r.choice(["강낭콩", "해바라기", "옥수수", "토마토"])
    ch, k = mc(r, ans, [ans - g, ans + g, a0 + g * t, ans + st, vals[-1] + g], fmt=dec, lo=0)
    return dict(type="mc", prompt="다음은 %s의 키를 1주마다 잰 표입니다. 이 표를 꺾은선그래프로 나타내면 선분들이 한 직선 위에 놓입니다. 키가 같은 빠르기로 계속 자란다면 %d주째의 키는 몇 cm가 될까요?" % (what, t),
                table={"head": [], "rows": [["주"] + ["%d주" % i for i in range(1, 6)], ["키(cm)"] + [dec(v) for v in vals]]}, choices=ch, answer=k,
                why="1주마다 %s cm씩 자라므로 %d주째: %s + %s × %d = %s (cm)" % (dec(g), t, dec(a0), dec(g), t - 1, dec(ans)), topic="꺾은선그래프로 예상하기", level="상")


def q11(r):
    while True:
        vals = walk(r, 5, F(20), F(46), F(2), 4)
        j = r.randrange(1, 5)
        S = sum(vals)
        if vals[j] not in (vals[j - 1],):
            break
    shown = [None if i == j else v for i, v in enumerate(vals)]
    ans = vals[j]
    y0 = F((int(min(vals)) // 10) * 10)
    nl = int((max(vals) - y0) / 2) + 1
    nl = -(-nl // 5) * 5
    ch, k = mc(r, ans, [ans + 2, ans - 2, S - ans, ans + 4, vals[j - 1]], fmt=dec, lo=0)
    return dict(type="mc", prompt="다음은 어느 도서관의 요일별 방문자 수를 나타낸 꺾은선그래프인데 %s요일 부분이 지워졌습니다. 5일 동안 방문자가 모두 %s명일 때, %s요일의 방문자는 몇 명입니까?" % (DAYS[j], dec(S), DAYS[j]),
                figure=graph(DAYS, [shown], y0, F(2), nl, 5, "명", "요일"), choices=ch, answer=k,
                why="나머지 요일의 합 %s, %s − %s = %s (명)" % (dec(S - ans), dec(S), dec(S - ans), dec(ans)), topic="지워진 값 구하기", level="상")


def q12(r):
    while True:
        a, b, d = two(r)
        kind = r.choice(["커진", "작아진"])
        cnt = sum(1 for i in range(1, 5) if (d[i] > d[i - 1] if kind == "커진" else d[i] < d[i - 1]))
        if 1 <= cnt <= 3:
            break
    pa, pb = ["%s 마을" % x for x in sorted(r.sample("가나다라마", 2), key="가나다라마".index)]
    MM = mm(r)
    y0 = F((int(min(a + b)) // 5) * 5)
    nl = max(5, -(-int(max(a + b) - y0) // 5) * 5)
    ch, k = mc(r, cnt, [4 - cnt, cnt + 1, cnt - 1, 5, 4, 3, 2, 1], lo=0, hi=5, fmt=lambda v: "%d개월" % v)
    return dict(type="mc", prompt="다음은 %s %s의 월평균 기온을 나타낸 꺾은선그래프입니다. 두 마을의 기온의 차가 전달보다 %s 달은 모두 몇 개월입니까?" % (jo(pa, "과", "와"), pb, kind),
                figure=graph(MM, [a, b], y0, F(1), nl, 5, "°C", "월", names=[pa, pb]), choices=ch, answer=k,
                why="달마다 기온의 차: %s → 전달보다 %s 달 %d개월" % (", ".join("%s %s °C" % (m, dec(x)) for m, x in zip(MM, d)), kind, cnt), topic="두 그래프의 차 비교", level="상")


def s13(r):
    step = r.choice([F(1, 2), F(2), F(5)])
    while True:
        vals = walk(r, 5, step * 2, step * 20, step, 4)
        if max(vals) != min(vals):
            break
    ans = int((max(vals) - min(vals)) / step)
    unit, what = (("L", "우유 판매량") if step < 1 else (("kg", "쌀 판매량") if step == 2 else ("명", "박물관 관람객 수")))   # 오르내려도 어색하지 않은 양(식물의 키·송아지 무게는 줄어들면 어색)
    m0 = r.randint(3, 6)
    return dict(type="short", prompt="다음 표를 세로 눈금 한 칸이 %s인 꺾은선그래프로 나타낼 때, 가장 높은 점과 가장 낮은 점은 세로 눈금 몇 칸만큼 차이가 나는지 구하시오." % (dec(step) + ("" if unit == "명" else " ") + unit),
                table={"head": [], "rows": [["월"] + ["%d월" % (m0 + i) for i in range(5)], ["%s(%s)" % (what.replace("박물관 ", ""), unit)] + [dec(v) for v in vals]]},
                answer=str(ans), accept=["%d칸" % ans], unit="칸",
                why="가장 큰 값 %s, 가장 작은 값 %s, 차 %s ÷ %s = %d (칸)" % (dec(max(vals)), dec(min(vals)), dec(max(vals) - min(vals)), dec(step), ans), topic="눈금의 칸 수", level="중")


def s14(r):
    while True:
        vals = walk(r, 5, F(100), F(300), F(10), 5)
        d = [vals[i + 1] - vals[i] for i in range(4)]
        up = r.choice([True, False])
        best = max(d) if up else min(d)
        if d.count(best) == 1 and (best > 0 if up else best < 0):
            break
    j = d.index(best)
    amt = abs(best)
    w1, w2 = ("위", "늘었") if up else ("아래", "줄었")
    MM = mm(r)
    prod = r.choice(["자전거", "냉장고", "선풍기", "운동화"])
    u = "켤레" if prod == "운동화" else "대"
    seg = "%s %s 사이" % (jo(MM[j], "과", "와"), MM[j + 1])
    prompt = ("다음은 어느 공장의 월별 %s 생산량을 나타낸 표입니다. 이 표를 꺾은선그래프로 나타낼 때 선분이 오른쪽 %s로 가장 많이 기울어진 곳은 몇 월과 몇 월 사이이고, "
              "그동안 생산량이 몇 %s %s는지 구하시오." % (prod, w1, u, w2))
    model = ("전달보다 늘어난(+)·줄어든(−) 양: " + ", ".join("%s %s%s" % (MM[i + 1], "+" if d[i] > 0 else "−", dec(abs(d[i]))) for i in range(4))
             + ". 가장 많이 %s 곳이 오른쪽 %s로 가장 많이 기울어지므로 %s이고 %s%s %s다." % ("늘어난" if up else "줄어든", w1, seg, dec(amt), u, w2))
    it = ess(prompt, "%s, %s%s" % (seg, dec(amt), u), model, [("달마다 전달과의 차(늘어난·줄어든 양)를 구함(표·그래프로 비교해도 인정)", 3), ("답: " + seg, 3), ("%s 양 %s%s" % ("늘어난" if up else "줄어든", dec(amt), u), 2)], h=30, topic="변화량 비교", level="중상")
    it["table"] = {"head": [], "rows": [["월"] + MM, ["생산량(%s)" % u] + [dec(v) for v in vals]]}
    return it


def s15(r):
    while True:
        st = F(5)
        g = st * r.randint(1, 3)
        a0 = st * r.randint(2, 6)
        vals = [a0 + g * i for i in range(5)]
        T = r.choice([60, 70, 80, 90, 100])
        if (T - a0) % g == 0 and (T - a0) // g > 5 and vals[-1] < T:
            break
    tmin = int((T - a0) / g) * 10
    j = r.randrange(4)
    mid = (vals[j] + vals[j + 1]) / 2
    nl = int(vals[-1] / st) + 1
    nl = -(-nl // 5) * 5
    head = "다음은 물을 데우면서 10분마다 물의 온도를 재어 나타낸 꺾은선그래프입니다. 다음 물음에 답하시오."
    p1 = "%d분일 때 물의 온도는 약 몇 °C였을지 구하시오." % (j * 10 + 5)
    p2 = "물의 온도가 같은 빠르기로 계속 오른다면, 물의 온도가 %d °C가 되는 때는 데우기 시작한 지 몇 분 후인지 구하시오." % T
    model = ("(1) %d분(%s °C)과 %d분(%s °C)의 중간이므로 약 %s °C. (2) 10분마다 %s °C씩 오르므로 %s °C에서 %d °C까지 %s °C 오르려면 10 × (%s ÷ %s) = %d (분) 후."
             % (j * 10, dec(vals[j]), j * 10 + 10, dec(vals[j + 1]), dec(mid), dec(g), dec(a0), T, dec(T - a0), dec(T - a0), dec(g), tmin))
    it = ess2(head, p1, p2, "(1) 약 %s °C (2) %d분 후" % (dec(mid), tmin), model,
              [("(1) 두 점의 중간값으로 예상", 2), ("(1) 약 %s °C" % dec(mid), 2), ("(2) 10분마다 %s °C씩 오름" % dec(g), 3), ("(2) %d분 후" % tmin, 3)], h=48, topic="꺾은선그래프로 예상하기", level="상")
    it["figure"] = graph(["0", "10", "20", "30", "40"], [vals], F(0), st, nl, 5, "°C", "분")
    return it


def s16(r):
    while True:
        a = walk(r, 5, F(30), F(54), F(2), 4); b = walk(r, 5, F(30), F(54), F(2), 4)
        d = [abs(x - y) for x, y in zip(a, b)]
        more = sum(1 for x, y in zip(a, b) if y > x)
        if d.count(max(d)) == 1 and sum(a) != sum(b) and 1 <= more <= 4 and d.count(0) <= 1:
            break
    j = d.index(max(d))
    MM = mm(r)
    food = r.choice(["아이스크림", "주스", "핫도그", "붕어빵"])
    Sa, Sb = sum(a), sum(b)
    y0 = F((int(min(a + b)) // 10) * 10)
    nl = int((max(a + b) - y0) / 2) + 1
    nl = -(-nl // 5) * 5
    head = "다음은 가 가게와 나 가게의 월별 %s 판매량을 나타낸 꺾은선그래프입니다(세로 눈금 한 칸은 2상자). 다음 물음에 답하시오." % food
    p1 = "두 가게의 판매량의 차가 가장 큰 달과 그때의 차를 구하시오."
    p2 = "%s부터 %s까지 두 가게의 전체 판매량은 각각 몇 상자이고, 어느 가게가 몇 상자 더 많이 팔았는지 구하시오." % (MM[0], MM[-1])
    big = "가" if Sa > Sb else "나"
    model = ("(1) 두 점 사이가 가장 멀리 떨어진 달은 %s이고, 가 %s상자, 나 %s상자이므로 차는 %s상자. (2) 가: %s = %s (상자), 나: %s = %s (상자). %s 가게가 %s상자 더 많이 팔았다."
             % (MM[j], dec(a[j]), dec(b[j]), dec(d[j]), " + ".join(map(dec, a)), dec(Sa), " + ".join(map(dec, b)), dec(Sb), big, dec(abs(Sa - Sb))))
    it = ess2(head, p1, p2, "(1) %s, %s상자 (2) 가 %s상자, 나 %s상자, %s 가게가 %s상자 더 많음" % (MM[j], dec(d[j]), dec(Sa), dec(Sb), big, dec(abs(Sa - Sb))), model,
              [("(1) %s" % MM[j], 2), ("(1) 차 %s상자" % dec(d[j]), 3), ("(2) 가 가게 %s상자" % dec(Sa), 3), ("(2) 나 가게 %s상자" % dec(Sb), 3),
               ("(2) %s 가게가 %s상자 더 많음" % (big, dec(abs(Sa - Sb))), 3)], h=50, topic="두 꺾은선그래프 해석", level="최상")
    it["figure"] = graph(MM, [a, b], y0, F(2), nl, 5, "상자", "월", names=["가 가게", "나 가게"])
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
