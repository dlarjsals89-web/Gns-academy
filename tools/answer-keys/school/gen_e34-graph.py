#!/usr/bin/env python3
"""초4-16 막대그래프와 꺾은선그래프(e34-graph) ③ 응용·심화 — 학교 시험형 20회분.
2026-12-20 현행(2022 개정) 맞춤: 그림그래프는 초3 내용이라 빼고, 초4-1 막대그래프 + 초4-2 꺾은선그래프로 다시 짰다.
막대그래프 문항은 예전 이 단원의 문항을, 꺾은선그래프 문항은 예전 gen_e56-line.py(초6 꺾은선그래프)의 문항을 가져왔다.
범위: 막대그래프(눈금 한 칸의 크기) 읽기·비교·다시 그리기·빠진 값, 꺾은선그래프 읽기·변화·물결선·두 그래프 비교·지워진 값.
그래프 그림은 자료 값에서 바로 그린다(막대 길이 = 값 ÷ 눈금 한 칸, 꺾은선 = e_linegraph.graph)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re
import math
import e_linegraph as LG
from e56_util import dec, smc, ess, ess2
from e56_util import jo as ujo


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

META = dict(unit="e34-graph", tag="초4-16", title="막대그래프와 꺾은선그래프", grade="초4")

TOPICS = [("반", ["1반", "2반", "3반", "4반", "5반"], "학생 수", "명"),
          ("마을", ["가 마을", "나 마을", "다 마을", "라 마을", "마 마을"], "학생 수", "명"),
          ("과일", ["사과", "배", "귤", "포도", "감"], "좋아하는 학생 수", "명"),
          ("운동", ["축구", "야구", "농구", "배구", "피구"], "좋아하는 학생 수", "명")]


def jo(w, pair):
    """받침에 맞는 조사: jo("1반", "와과") → "1반과" """
    c = w[-1]
    has = "가" <= c <= "힣" and (ord(c) - 0xAC00) % 28 != 0
    return w + (pair[1] if has else pair[0])


def cnt_of(kind, nm):
    """'1반의 학생 수' / '사과를 좋아하는 학생 수'"""
    return "%s의 학생 수" % nm if kind in ("반", "마을") else "%s 좋아하는 학생 수" % jo(nm, "를을")


def who(kind, nm):
    """'1반의 학생' / '사과를 좋아하는 학생'"""
    return "%s의 학생" % nm if kind in ("반", "마을") else "%s 좋아하는 학생" % jo(nm, "를을")


def total_of(kind, n, T, unit):
    return ("%s %s의 학생 수의 합이 %d%s" % (n, kind, T, unit)) if kind in ("반", "마을") else ("조사한 학생이 모두 %d%s" % (T, unit))


def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" '
            'font-family="sans-serif" fill="none" stroke="#000" stroke-width="1.2">%s</svg>') % (w, h, w, h, body)


def ln(x1, y1, x2, y2, w=1.0, col="#000"):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-width="%s" stroke="%s"/>' % (x1, y1, x2, y2, w, col)


def tx(x, y, s, anchor="middle", size=None):
    return '<text x="%.1f" y="%.1f" text-anchor="%s" fill="#000" stroke="none"%s>%s</text>' % (x, y, anchor, ' font-size="%d"' % size if size else "", s)


def bar_svg(names, vals, k, unit, hide=(), vals2=None):
    """막대그래프: 눈금 한 칸 = k. 0, 5칸, 10칸 … 에 수를 적는다."""
    top = max(vals + (vals2 or []))
    n = 5 * math.ceil((top / k + 1) / 5)
    assert n <= 10, n          # 칸이 너무 잘아지지 않게 값은 9칸 이하로 뽑는다
    ch = 5.0
    H0 = 24 + n * ch
    lw = 34; bw = (196 - lw) / len(names)
    body = ""
    for c in range(n + 1):
        y = H0 - c * ch
        body += ln(lw, y, 232, y, 1.0 if c == 0 else 0.6 if c % 5 == 0 else 0.5, "#000" if c == 0 or c % 5 == 0 else "#777")
        if c % 5 == 0:
            body += tx(lw - 4, y + 4, str(c * k), "end")
    body += ln(lw, H0, lw, 24 - 4, 1.0) + tx(lw - 4, 11, "(%s)" % unit, "end", 9)
    for i, nm in enumerate(names):
        cx = lw + 10 + i * bw + bw / 2
        body += tx(cx, H0 + 12, nm.replace(" 마을", ""), size=10)
        if i in hide:
            body += tx(cx, H0 - 6, "?")
            continue
        if vals2 is None:
            v = vals[i]; assert v % k == 0
            body += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#bbb" stroke-width="1"/>' % (cx - bw * 0.28, H0 - v / k * ch, bw * 0.56, v / k * ch)
        else:
            for j, (v, col) in enumerate(((vals[i], "#bbb"), (vals2[i], "#555"))):
                assert v % k == 0
                body += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke-width="1"/>' % (cx - bw * 0.36 + j * bw * 0.36, H0 - v / k * ch, bw * 0.34, v / k * ch, col)
    extra = 0
    if vals2 is not None:
        body += '<rect x="120" y="%.1f" width="9" height="9" fill="#bbb" stroke-width="1"/>' % (H0 + 18) + tx(133, H0 + 26, "남학생", "start", 10)
        body += '<rect x="178" y="%.1f" width="9" height="9" fill="#555" stroke-width="1"/>' % (H0 + 18) + tx(191, H0 + 26, "여학생", "start", 10)
        extra = 16
    return svg(240, int(H0 + 16 + extra), body)


def pick(r, m=4):
    t = r.choice(TOPICS)
    return t[0], t[1][:m] if t[0] in ("반", "마을") else r.sample(t[1], m), t[2], t[3]


def distinct_vals(r, m, lo, hi, step=1):
    while True:
        v = [r.randrange(lo, hi + 1, step) for _ in range(m)]
        if len(set(v)) == m:
            return v


def mcn(r, ans, wrong, unit):
    return mc(r, ans, list(wrong) + [ans + 1, ans - 1, ans + 2, ans + 10, ans - 10], fmt=lambda v: "%d%s" % (v, unit), lo=0)


def mcn10(r, ans, wrong, unit, step):
    return mc(r, ans, list(wrong) + [ans + step, ans - step, ans + 2 * step, ans - 2 * step, ans + 3 * step], fmt=lambda v: "%d%s" % (v, unit), lo=0)


# 꺾은선그래프 문장 보기(예전 e56-line q4·q6)
LT = ["꺾은선그래프는 시간에 따라 변하는 양을 나타내기에 알맞습니다.", "선분이 많이 기울어질수록 변화가 큽니다.", "물결선을 사용하면 필요 없는 부분을 줄여 나타낼 수 있습니다.",
      "꺾은선그래프로 조사하지 않은 중간 값을 예상할 수 있습니다.", "선분이 오른쪽 아래로 내려가면 값이 줄어든 것입니다."]
LF = ["선분이 많이 기울어질수록 변화가 작습니다.", "꺾은선그래프에서는 중간 값을 전혀 예상할 수 없습니다.", "선분이 오른쪽 위로 올라가면 값이 줄어든 것입니다.",
      "꺾은선그래프는 종류별 수량을 비교하기에 가장 알맞습니다.", "물결선은 그래프의 맨 위쪽에만 넣을 수 있습니다."]
GOOD = ["하루 동안 운동장의 기온 변화", "월별 내 키의 변화", "연도별 우리 마을 인구의 변화", "일주일 동안 강아지 무게의 변화", "시간에 따른 물의 온도 변화"]
BAD = ["우리 반 학생들이 좋아하는 과일", "마을별 학생 수", "종류별 책의 수", "반별 안경 쓴 학생 수", "나라별 금메달 수"]


# ---------------------------------------------------------------- 선택형


def q1(r):
    kind, names, what, unit = pick(r)
    k = r.choice([2, 2, 5, 4])
    vals = distinct_vals(r, 4, k * 2, k * 9, k)
    i = r.randrange(4); v = vals[i]
    ch, an = mcn10(r, v, [v // k, v // k * (1 if k != 2 else 5), v + k, v - k], unit, k)
    return dict(type="mc", prompt="%s별 %s를 조사하여 나타낸 막대그래프입니다. %s 몇 %s입니까?" % (kind, what, jo(who(kind, names[i]), "는은"), unit),
                figure=bar_svg(names, vals, k, unit), choices=ch, answer=an,
                why="눈금 5칸이 %d%s이므로 한 칸은 %d%s. %s %d칸: %d%s." % (5 * k, unit, k, unit, jo(names[i], "는은"), v // k, v, unit), topic="막대그래프 읽기", level="하")


def q2(r):
    HOURS, HX, place = LG.hours(r)
    vals, y0, step, nl, every = LG.temp_graph(r)
    j = r.randrange(len(vals))
    ans = vals[j]
    ch, k = mc(r, ans, [ans + step, ans - step, ans + 2 * step, vals[j - 1] if j else ans + 3 * step, ans - 2 * step], fmt=dec, lo=y0 - step, hi=y0 + step * nl)   # 보기는 그래프 눈금 범위 안의 값만
    return dict(type="mc", prompt="다음은 어느 날 %s의 기온을 나타낸 꺾은선그래프입니다. %s의 기온은 몇 °C입니까?" % (place, HOURS[j]),
                figure=LG.graph(HX[:len(vals)], [vals], y0, step, nl, every, "°C", "시"), choices=ch, answer=k,
                why="세로 눈금 한 칸은 %s °C이므로 %s의 기온은 %s °C" % (dec(step), HOURS[j], dec(ans)), topic="꺾은선그래프 읽기", level="하")


def q3(r):
    kind, names, what, unit = pick(r, 5)
    k = r.choice([2, 5, 4])
    vals = distinct_vals(r, 5, k, k * 9, k)
    d = max(vals) - min(vals)
    ch, an = mcn10(r, d, [d // k, max(vals), max(vals) + min(vals), d + k, d - k], unit, k)
    return dict(type="mc", prompt="%s별 %s를 나타낸 막대그래프입니다. %s가 가장 많은 것과 가장 적은 것의 차는 몇 %s입니까?" % (kind, what, what, unit),
                figure=bar_svg(names, vals, k, unit), choices=ch, answer=an,
                why="한 칸 %d%s. 가장 많은 것 %d%s, 가장 적은 것 %d%s: 차 %d%s." % (k, unit, max(vals), unit, min(vals), unit, d, unit), topic="막대그래프 비교", level="하")


def q4(r):
    step = r.choice([F(1, 2), F(2), F(5), F(10), F(20), F(1, 5)])
    every = 5
    nl = 10
    y0 = step * r.randint(0, 6) * 5 if step >= 1 else F(r.randint(0, 6))
    n = 5
    vals = LG.walk(r, n, y0 + step, y0 + step * nl, step, 3)
    ans = step
    wrong = [step * 5, step * 2, step / 2, step * 10, F(1) if step != 1 else F(2)]
    ch, k = mc(r, ans, wrong, fmt=dec, lo=0)
    unit, what = r.choice([("cm", "식물의 키"), ("kg", "강아지의 무게"), ("mm", "강수량")]) if step < 5 else r.choice([("명", "도서관 방문자 수"), ("개", "빵 판매량")])
    sp = "" if unit in ("명", "개") else " "
    return dict(type="mc", prompt="다음은 %s 조사하여 나타낸 꺾은선그래프입니다. 세로 눈금 한 칸은 %s 나타냅니까?" % (ujo(what, "을", "를"), ujo("몇 " + unit, "을", "를")),
                figure=LG.graph(LG.MONTHS[:n], [vals], y0, step, nl, every, unit, "월"), choices=ch, answer=k,
                why="수가 적힌 눈금 사이 %s %d칸으로 나누었으므로 한 칸은 %s%s" % (ujo(dec(step * 5) + sp + unit, "을", "를"), every, dec(step) + sp + unit, ""), topic="세로 눈금 읽기", level="하")


def q5(r):
    bad = r.choice(LF)
    ch, k = smc(r, bad, r.sample(LT, 4))
    return dict(type="mc", prompt="꺾은선그래프에 대한 설명으로 옳지 않은 것은?", choices=ch, answer=k, why="옳지 않은 것: " + bad, topic="꺾은선그래프의 특징", level="하")


def q6(r):
    kind, names, what, unit = pick(r)
    while True:
        k = r.choice([2, 4, 5])
        vals = distinct_vals(r, 4, k, k * 9, k)
        if max(vals) % min(vals) == 0 and max(vals) // min(vals) >= 2:
            break
    ans = max(vals) // min(vals)
    ch, an = mc(r, ans, [ans + 1, ans - 1, ans * 2, max(vals) - min(vals), (max(vals) - min(vals)) // k], fmt=lambda v: "%d배" % v, lo=0)
    return dict(type="mc", prompt="%s별 %s를 나타낸 막대그래프입니다. %s가 가장 많은 것은 가장 적은 것의 몇 배입니까?" % (kind, what, what),
                figure=bar_svg(names, vals, k, unit), choices=ch, answer=an, why="%d ÷ %d = %d배." % (max(vals), min(vals), ans), topic="막대그래프 비교", level="중")


def q7(r):
    HOURS, HX, place = LG.hours(r)
    kind = r.choice(["오른", "내린"])
    while True:
        vals, y0, step, nl, every = LG.temp_graph(r)
        d = [vals[i + 1] - vals[i] for i in range(len(vals) - 1)]
        best = max(d) if kind == "오른" else min(d)
        if d.count(best) == 1 and (best > 0 if kind == "오른" else best < 0):
            break
    j = d.index(best)
    ans = "%s시~%s시" % (HX[j], HX[j + 1])
    opts = ["%s시~%s시" % (HX[i], HX[i + 1]) for i in range(len(d))]
    ch = opts[:]; k = str(opts.index(ans) + 1)
    return dict(type="mc", prompt="다음은 어느 날 %s의 기온을 나타낸 꺾은선그래프입니다. 기온이 가장 많이 %s 때는 언제입니까?" % (place, kind),
                figure=LG.graph(HX[:len(vals)], [vals], y0, step, nl, every, "°C", "시"), choices=ch, answer=k,
                why="선분이 가장 많이 기울어진 곳: %s (%s °C %s)" % (ans, dec(abs(best)), kind.replace("린", "림").replace("른", "름")), topic="변화가 가장 큰 때", level="하")


def q8(r):
    kind, names, what, unit = pick(r)
    while True:
        k = r.choice([2, 5, 4]); m = r.choice([10, 10, 1]) if k == 5 else r.choice([1, 4, 8]) if k == 2 else r.choice([2, 8])
        if m == k:
            continue
        vals = distinct_vals(r, 4, k * 2, k * 9, k)
        i = r.randrange(4)
        if all(v % m == 0 for v in vals) and vals[i] // m <= 30:
            break
    ans = vals[i] // m
    ch, an = mc(r, ans, [vals[i] // k, vals[i], ans + 1, ans * 2, ans - 1], fmt=lambda v: "%d칸" % v, lo=0)
    return dict(type="mc", prompt="%s별 %s를 나타낸 막대그래프입니다. 세로 눈금 한 칸의 크기를 %d%s으로 바꾸어 다시 그리면, %s의 막대는 몇 칸이 됩니까?" % (kind, what, m, unit, names[i]),
                figure=bar_svg(names, vals, k, unit), choices=ch, answer=an,
                why="지금 한 칸은 %d%s, %s %d%s. %d ÷ %d = %d칸." % (k, unit, jo(names[i], "는은"), vals[i], unit, vals[i], m, ans), topic="막대그래프 다시 그리기", level="중")


def q9(r):
    kind = r.choice(["알맞은", "알맞지 않은"])
    if kind == "알맞은":
        ans = r.choice(GOOD); wrong = r.sample(BAD, 4)
    else:
        ans = r.choice(BAD); wrong = r.sample(GOOD, 4)
    ch, k = smc(r, ans, wrong)
    pr = "막대그래프보다 꺾은선그래프로 나타내기에 더 알맞은 것은?" if kind == "알맞은" else "꺾은선그래프보다 막대그래프로 나타내기에 더 알맞은 것은?"
    return dict(type="mc", prompt=pr, choices=ch, answer=k,
                why="꺾은선그래프는 시간에 따라 변하는 양을, 막대그래프는 항목별 수량의 많고 적음을 비교하기에 알맞다. 답: " + ans, topic="막대그래프와 꺾은선그래프의 쓰임", level="중")


def q10(r):
    names = ["1반", "2반", "3반", "4반", "5반"]
    while True:
        boys = distinct_vals(r, 5, 4, 18, 2); girls = distinct_vals(r, 5, 4, 18, 2)
        diffs = [abs(a - b) for a, b in zip(boys, girls)]
        if diffs.count(max(diffs)) == 1 and max(diffs) >= 6:
            break
    big = r.random() < 0.6
    if not big and diffs.count(min(diffs)) > 1:
        big = True
    want = diffs.index(max(diffs) if big else min(diffs))
    fig = bar_svg(names, boys, 2, "명", vals2=girls)
    ch = list(names)
    return dict(type="mc", prompt="반별 남학생 수와 여학생 수를 나타낸 막대그래프입니다. 남학생 수와 여학생 수의 차가 가장 %s 반은 어느 반입니까?" % ("큰" if big else "작은"), figure=fig,
                choices=ch, answer=str(want + 1), why="차: %s." % ", ".join("%s %d명" % (n, d) for n, d in zip(names, diffs)), topic="두 가지를 나타낸 막대그래프", level="상")


def q11(r):
    while True:
        vals = LG.walk(r, 5, F(20), F(46), F(2), 4)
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
    return dict(type="mc", prompt="다음은 어느 도서관의 요일별 방문자 수를 나타낸 꺾은선그래프인데 %s요일 부분이 지워졌습니다. 5일 동안 방문자가 모두 %s명일 때, %s요일의 방문자는 몇 명입니까?" % (LG.DAYS[j], dec(S), LG.DAYS[j]),
                figure=LG.graph(LG.DAYS, [shown], y0, F(2), nl, 5, "명", "요일", plot_h=46), choices=ch, answer=k,
                why="나머지 요일의 합 %s, %s − %s = %s (명)" % (dec(S - ans), dec(S), dec(S - ans), dec(ans)), topic="지워진 값 구하기", level="상")


def q12(r):
    kind, names, what, unit = pick(r)
    while True:
        k = r.choice([2, 5]); t = r.choice([2, 3])
        a = r.randrange(k, k * 5, k); b = a * t
        others = distinct_vals(r, 2, k * 2, k * 9, k)
        vals = [a, b] + others
        if b <= k * 9 and len(set(vals)) == 4:
            break
    T = sum(vals)
    order = [0, 1, 2, 3]
    fig = bar_svg(names, vals, k, unit, hide={0, 1})
    ch, an = mcn10(r, b, [a, T - sum(others), (T - sum(others)) // 2, b + k, b - k], unit, k)
    return dict(type="mc", prompt="%s별 %s를 나타낸 막대그래프에서 %s %s의 막대가 지워졌습니다. %s이고, %s %s의 %d배입니다. %s 몇 %s입니까?" % (
        kind, what, jo(names[0], "와과"), names[1], total_of(kind, "네", T, unit), jo(cnt_of(kind, names[1]), "는은"), cnt_of(kind, names[0]), t, jo(who(kind, names[1]), "는은"), unit), figure=fig, choices=ch, answer=an,
                why="두 막대의 합 %d − %d − %d = %d%s. %s를 □라 하면 □ × %d = %d, □ = %d, %s = %d%s." % (T, others[0], others[1], a + b, unit, names[0], t + 1, a + b, a, names[1], b, unit),
                topic="막대그래프의 빠진 값", level="상")

# ---------------------------------------------------------------- 서답·서술


def s13(r):
    kind, names, what, unit = pick(r, 5)
    k = r.choice([2, 4, 5])
    vals = distinct_vals(r, 5, k, k * 14, k)
    hi, lo = max(vals), min(vals)
    ans = hi // k - lo // k
    tbl = {"head": [kind] + [nm.replace(" 마을", "") for nm in names], "rows": [["%s(%s)" % (what, unit)] + [str(v) for v in vals]]}
    return dict(type="short", prompt="%s별 %s를 조사하여 나타낸 표입니다. 이 표를 세로 눈금 한 칸이 %d%s인 막대그래프로 나타낼 때, 가장 긴 막대와 가장 짧은 막대의 칸 수의 차는 몇 칸입니까?" % (kind, what, k, unit),
                table=tbl, answer=str(ans), accept=["%d칸" % ans], unit="칸",
                why="가장 긴 막대 %d ÷ %d = %d칸, 가장 짧은 막대 %d ÷ %d = %d칸: 차 %d칸." % (hi, k, hi // k, lo, k, lo // k, ans), topic="막대그래프로 나타내기", level="중")


def s14(r):
    while True:
        vals = LG.walk(r, 5, F(100), F(300), F(10), 5)
        d = [vals[i + 1] - vals[i] for i in range(4)]
        up = r.choice([True, False])
        best = max(d) if up else min(d)
        if d.count(best) == 1 and (best > 0 if up else best < 0):
            break
    j = d.index(best)
    amt = abs(best)
    w1, w2 = ("위", "늘었") if up else ("아래", "줄었")
    MM = LG.mm(r)
    prod = r.choice(["자전거", "냉장고", "선풍기", "운동화"])
    u = "켤레" if prod == "운동화" else "대"
    seg = "%s %s 사이" % (ujo(MM[j], "과", "와"), MM[j + 1])
    data = ", ".join("%s %s%s" % (m_, dec(v_), u) for m_, v_ in zip(MM, vals))
    prompt = ("어느 공장의 월별 %s 생산량은 %s입니다. 이것을 꺾은선그래프로 나타낼 때 선분이 오른쪽 %s로 가장 많이 기울어진 곳은 몇 월과 몇 월 사이이고, "
              "그동안 생산량이 몇 %s %s는지 구하시오." % (prod, data, w1, u, w2))
    model = ("전달보다 늘어난(+)·줄어든(−) 양: " + ", ".join("%s %s%s" % (MM[i + 1], "+" if d[i] > 0 else "−", dec(abs(d[i]))) for i in range(4))
             + ". 가장 많이 %s 곳이 오른쪽 %s로 가장 많이 기울어지므로 %s이고 %s%s %s다." % ("늘어난" if up else "줄어든", w1, seg, dec(amt), u, w2))
    it = ess(prompt, "%s, %s%s" % (seg, dec(amt), u), model, [("달마다 전달과의 차(늘어난·줄어든 양)를 구함(표·그래프로 비교해도 인정)", 3), ("답: " + seg, 3), ("%s 양 %s%s" % ("늘어난" if up else "줄어든", dec(amt), u), 2)], h=30, topic="변화량 비교", level="중상")
    return it


def s15(r):
    kind, names, what, unit = pick(r, 5)
    while True:
        k = r.choice([2, 4]); m = 2 * k if r.random() < 0.5 else k // 2 if k == 4 else 1
        vals = distinct_vals(r, 5, k * 2, k * 9, k)
        i = r.randrange(5)
        if all(v % m == 0 for v in vals) and vals.index(max(vals)) != i and max(vals) // m <= 30:
            break
    T = sum(vals); top = max(vals); tn = names[vals.index(top)]
    prompt = ("%s별 %s를 나타낸 막대그래프에서 %s의 막대가 지워졌습니다. %s입니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) %s 몇 %s입니까?\n(2) 세로 눈금 한 칸의 크기를 %d%s으로 바꾸어 막대그래프를 다시 그리면, 가장 긴 막대는 몇 칸이 됩니까?") % (
        kind, what, names[i], total_of(kind, "다섯", T, unit), jo(who(kind, names[i]), "는은"), unit, m, unit)
    model = "(1) 눈금 한 칸은 %d%s. 나머지 네 %s: %s = %d%s, %d − %d = %d%s. (2) 가장 긴 막대는 %s %d%s, %d ÷ %d = %d칸." % (
        k, unit, kind, " + ".join(str(v) for j, v in enumerate(vals) if j != i), T - vals[i], unit, T, T - vals[i], vals[i], unit, tn, top, unit, top, m, top // m)
    return dict(type="essay", prompt=prompt, figure=bar_svg(names, vals, k, unit, hide={i}), answer="(1) %d%s (2) %d칸" % (vals[i], unit, top // m), h=36, model=model,
                keyPoints=["눈금 한 칸 %d%s" % (k, unit), "(1) %d%s" % (vals[i], unit), "가장 긴 막대 %s %d%s" % (tn, top, unit), "(2) %d칸" % (top // m)],
                rubric=[{"text": "눈금 한 칸의 크기가 %d%s임을 알고 나머지 네 %s의 합 %d%s을 구함" % (k, unit, kind, T - vals[i], unit), "points": 3},
                        {"text": "(1) %d%s" % (vals[i], unit), "points": 2}, {"text": "가장 많은 %s %d%s을 찾음" % (tn, top, unit), "points": 2},
                        {"text": "(2) %d칸" % (top // m), "points": 3}],
                topic="막대그래프의 빠진 값과 다시 그리기", level="상")


def s16(r):
    while True:
        a = LG.walk(r, 5, F(30), F(54), F(2), 4); b = LG.walk(r, 5, F(30), F(54), F(2), 4)
        d = [abs(x - y) for x, y in zip(a, b)]
        more = sum(1 for x, y in zip(a, b) if y > x)
        if d.count(max(d)) == 1 and sum(a) != sum(b) and 1 <= more <= 4 and d.count(0) <= 1:
            break
    j = d.index(max(d))
    MM = LG.mm(r)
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
    it["figure"] = LG.graph(MM, [a, b], y0, F(2), nl, 5, "상자", "월", names=["가 가게", "나 가게"])
    return it


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
