#!/usr/bin/env python3
"""초4-16 그림그래프와 막대그래프(e34-graph) ③ 응용·심화 — 학교 시험형 20회분.
범위: 그림그래프(큰 그림·작은 그림) 읽기와 나타내기, 막대그래프(눈금 한 칸의 크기) 읽기·비교·다시 그리기, 자료 정리(합계·빠진 값).
그래프 그림은 자료 값에서 바로 그린다(막대 길이 = 값 ÷ 눈금 한 칸, 그림 수 = 자릿값)."""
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

META = dict(unit="e34-graph", tag="초4-16", title="그림그래프와 막대그래프", grade="초4")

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


def icon(x, y, big):
    rr = 5.0 if big else 3.0
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke-width="1"/>' % (x, y, rr, "#bbb" if big else "#fff")


def pic_svg(names, vals, U, u, unit, hide=()):
    """그림그래프: 큰 그림 U, 작은 그림 u (U = 10u)"""
    rh = 15; lw = 52
    maxw = 0
    body = ""
    for i, (nm, v) in enumerate(zip(names, vals)):
        y = 8 + i * rh
        body += ln(4, y, 236, y, 0.6) + tx(lw / 2, y + 11.5, nm, size=10)
        if i in hide:
            body += tx(lw + 40, y + 11.5, "?")
            continue
        big, small = v // U, (v % U) // u
        assert big * U + small * u == v
        x = lw + 10
        for _ in range(big):
            body += icon(x, y + rh / 2, True); x += 12
        x += 2
        for _ in range(small):
            body += icon(x, y + rh / 2, False); x += 8
        maxw = max(maxw, x)
    yb = 8 + len(names) * rh
    body += ln(4, yb, 236, yb, 0.6) + ln(lw, 8, lw, yb, 0.6)
    body += icon(128, yb + 10, True) + tx(136, yb + 14, "%d%s" % (U, unit), "start", 10) + icon(190, yb + 10, False) + tx(196, yb + 14, "%d%s" % (u, unit), "start", 10)
    assert maxw < 236
    return svg(240, yb + 18, body)


def bar_svg(names, vals, k, unit, hide=(), vals2=None):
    """막대그래프: 눈금 한 칸 = k. 0, 5칸, 10칸 … 에 수를 적는다."""
    top = max(vals + (vals2 or []))
    n = 5 * math.ceil((top / k + 1) / 5)
    assert n <= 10, n          # 칸이 너무 잘아지지 않게 값은 9칸 이하로 뽑는다
    ch = 6.5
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


# ---------------------------------------------------------------- 선택형
def q1(r):
    kind, names, what, unit = pick(r)
    vals = distinct_vals(r, 4, 12, 48)
    i = r.randrange(4)
    v = vals[i]
    ch, an = mcn(r, v, [v // 10 + v % 10, (v % 10) * 10 + v // 10 if v % 10 else v + 5, v // 10 * 10, v + 10, v - 1], unit)
    return dict(type="mc", prompt="%s별 %s를 조사하여 나타낸 그림그래프입니다. %s 몇 %s입니까?" % (kind, what, jo(who(kind, names[i]), "는은"), unit),
                figure=pic_svg(names, vals, 10, 1, unit), choices=ch, answer=an,
                why="큰 그림 %d개(%d%s), 작은 그림 %d개(%d%s): %d%s." % (v // 10, v // 10 * 10, unit, v % 10, v % 10, unit, v, unit), topic="그림그래프 읽기", level="하")


def q2(r):
    kind, names, what, unit = pick(r)
    k = r.choice([2, 2, 5, 4])
    vals = distinct_vals(r, 4, k * 2, k * 9, k)
    i = r.randrange(4); v = vals[i]
    ch, an = mcn10(r, v, [v // k, v // k * (1 if k != 2 else 5), v + k, v - k], unit, k)
    return dict(type="mc", prompt="%s별 %s를 조사하여 나타낸 막대그래프입니다. %s 몇 %s입니까?" % (kind, what, jo(who(kind, names[i]), "는은"), unit),
                figure=bar_svg(names, vals, k, unit), choices=ch, answer=an,
                why="눈금 5칸이 %d%s이므로 한 칸은 %d%s. %s %d칸: %d%s." % (5 * k, unit, k, unit, jo(names[i], "는은"), v // k, v, unit), topic="막대그래프 읽기", level="하")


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
    U = r.choice([10, 100]); u = U // 10
    unit = r.choice(["명", "개"])
    while True:
        a, b = r.randint(2, 9), r.randint(1, 9)
        if a != b:
            break
    v = a * U + b * u
    ans = a + b
    ch, an = mc(r, ans, [a + b + 9, v // u, a * b, ans + 1, ans - 1, 10 * a + b if 10 * a + b != v // u else ans + 2], fmt=lambda x: "%d개" % x, lo=0)
    return dict(type="mc", prompt="큰 그림은 %d%s, 작은 그림은 %s 나타내는 그림그래프로 %s 나타내려고 합니다. 그림을 가장 적게 그리면 그림은 모두 몇 개입니까?" % (U, unit, jo("%d%s" % (u, unit), "를을"), jo("%d%s" % (v, unit), "를을")),
                choices=ch, answer=an, why="%d = %d × %d + %d × %d: 큰 그림 %d개, 작은 그림 %d개, 모두 %d개." % (v, U, a, u, b, a, b, ans), topic="그림그래프로 나타내기", level="하")


def q5(r):
    kind, names, what, unit = pick(r)
    vals = distinct_vals(r, 4, 11, 46)
    i = r.randrange(4); T = sum(vals)
    ch, an = mcn(r, vals[i], [T - sum(vals) + vals[i] + 10, vals[i] + 1, vals[i] - 10, T // 4, vals[i] + 2], unit)
    return dict(type="mc", prompt="%s별 %s를 나타낸 그림그래프의 일부가 지워졌습니다. %s일 때, %s 몇 %s입니까?" % (kind, what, total_of(kind, "네", T, unit), jo(who(kind, names[i]), "는은"), unit),
                figure=pic_svg(names, vals, 10, 1, unit, hide={i}), choices=ch, answer=an,
                why="나머지는 %s: %d − %d = %d%s." % (" + ".join(str(v) for j, v in enumerate(vals) if j != i), T, T - vals[i], vals[i], unit), topic="그림그래프와 합계", level="중")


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
    names = r.choice([["가 마을", "나 마을", "다 마을", "라 마을"], ["가 농장", "나 농장", "다 농장", "라 농장"]])
    vals = distinct_vals(r, 4, 12, 49)
    vals = [v * 10 for v in vals]
    T = sum(vals)
    ch, an = mcn10(r, T, [T // 10, T + 100, T - 10, T + 10, sum(v // 100 for v in vals) * 100], "상자", 10)
    return dict(type="mc", prompt="%s별 사과 생산량을 나타낸 그림그래프입니다. 네 곳의 사과 생산량은 모두 몇 상자입니까?" % names[0].split()[1],
                figure=pic_svg(names, vals, 100, 10, "상자"), choices=ch, answer=an,
                why="%s = %d상자." % (" + ".join(map(str, vals)), T), topic="그림그래프 읽기", level="중")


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


def q10(r):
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


def q11(r):
    fruits = r.sample(["사과", "배", "귤", "복숭아", "감"], 4)
    vals = distinct_vals(r, 4, 12, 45)
    price = r.choice([300, 400, 500, 600, 800])
    i = vals.index(max(vals))
    ans = vals[i] * price
    ch, an = mc(r, ans, [vals[i] * price // 10, min(vals) * price, (vals[i] + 1) * price, (vals[i] - 1) * price, sum(vals) * price], fmt=lambda v: "%d원" % v, lo=0)
    return dict(type="mc", prompt="어느 가게에서 하루 동안 팔린 과일의 수를 나타낸 그림그래프입니다. 과일은 종류에 상관없이 한 개에 %d원입니다. 가장 많이 팔린 과일의 판매 금액은 얼마입니까?" % price,
                figure=pic_svg(fruits, vals, 10, 1, "개"), choices=ch, answer=an,
                why="가장 많이 팔린 %s %d개: %d × %d = %d원." % (fruits[i], vals[i], vals[i], price, ans), topic="그림그래프 활용", level="상")


def q12(r):
    kind, names, what, unit = pick(r)
    while True:
        vals = distinct_vals(r, 4, 11, 58)
        d = max(vals) - min(vals)
        if d % 10 and d >= 11:
            break
    ans = d // 10 + d % 10
    ch, an = mc(r, ans, [d, d // 10, d % 10, ans + 1, ans - 1, ans + 2], fmt=lambda v: "%d개" % v, lo=0)
    tbl = {"head": [kind] + [nm.replace(" 마을", "") for nm in names], "rows": [["%s(%s)" % (what, unit)] + [str(v) for v in vals]]}
    return dict(type="mc", prompt="%s별 %s를 조사한 표입니다. %s가 가장 많은 %s 가장 적은 %s의 차를 큰 그림 10%s, 작은 그림 1%s으로 나타내는 그림그래프로 그리려고 합니다. 그림을 가장 적게 쓸 때, 그림은 모두 몇 개 필요합니까?" % (
        kind, what, what, jo(kind, "와과"), kind, unit, unit), table=tbl, choices=ch, answer=an,
                why="차 %d − %d = %d%s: 큰 그림 %d개 + 작은 그림 %d개 = %d개." % (max(vals), min(vals), d, unit, d // 10, d % 10, ans), topic="그림그래프로 나타내기", level="상")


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
    kind, names, what, unit = pick(r)
    vals = distinct_vals(r, 4, 11, 58)
    bigs = [v // 10 for v in vals]; smalls = [v % 10 for v in vals]
    B, S = sum(bigs), sum(smalls)
    tbl = {"head": [kind] + [nm.replace(" 마을", "") for nm in names], "rows": [["%s(%s)" % (what, unit)] + [str(v) for v in vals]]}
    data = ", ".join("%s %d%s" % (nm, v, unit) for nm, v in zip(names, vals))
    prompt = ("%s별 %s를 조사하였더니 " + data + "이었습니다. 이것을 큰 그림은 10%s, 작은 그림은 1%s으로 나타내는 그림그래프로 그리려고 합니다. "
              "그림을 가장 적게 그릴 때, 큰 그림과 작은 그림은 모두 몇 개 필요한지 구하시오. (풀이 과정을 쓰시오.)") % (kind, what, unit, unit if unit == "명" else unit[:-1])
    model = "큰 그림은 십의 자리 수만큼, 작은 그림은 일의 자리 수만큼: 큰 그림 %s = %d개, 작은 그림 %s = %d개. 모두 %d + %d = %d개." % (
        " + ".join(map(str, bigs)), B, " + ".join(str(x) for x in smalls if x) or "0", S, B, S, B + S)
    return dict(type="essay", prompt=prompt, answer="%d개" % (B + S), h=28, model=model,
                keyPoints=["큰 그림 %d개" % B, "작은 그림 %d개" % S, "모두 %d개" % (B + S)],
                rubric=[{"text": "큰 그림의 수 %d개를 구함" % B, "points": 3}, {"text": "작은 그림의 수 %d개를 구함" % S, "points": 3},
                        {"text": "모두 %d개" % (B + S), "points": 2}],
                topic="그림그래프로 나타내기", level="중상")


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
    fruits = r.sample(["사과", "배", "귤", "포도", "감"], 4)
    while True:
        vals = distinct_vals(r, 4, 12, 48)
        d = vals[1] - vals[2]
        if d > 0 and (vals[1] + vals[2] - d) % 2 == 0:
            break
    prices = r.sample([300, 400, 500, 600, 700, 800], 4)
    money = [v * p for v, p in zip(vals, prices)]
    if money.count(max(money)) > 1:
        return s16(r)
    S = vals[1] + vals[2]
    bi = money.index(max(money))
    tbl = {"head": ["과일"] + fruits, "rows": [["판매량(개)", str(vals[0]), "?", "?", str(vals[3])], ["한 개의 값(원)"] + [str(p) for p in prices]]}
    prompt = ("어느 가게에서 하루 동안 팔린 과일의 수와 값을 나타낸 표입니다. %s %s 모두 %d개 팔렸고, %s %s보다 %d개 더 많이 팔렸습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) %s %s 각각 몇 개 팔렸습니까?\n(2) 판매 금액이 가장 많은 과일은 무엇이고, 그 금액은 얼마입니까?") % (jo(fruits[1], "와과"), jo(fruits[2], "는은"), S, jo(fruits[1], "는은"), fruits[2], d, jo(fruits[1], "와과"), jo(fruits[2], "는은"))
    model = "(1) %s = (%d − %d) ÷ 2 = %d개, %s = %d + %d = %d개. (2) 판매 금액: %s. 가장 많은 것은 %s %d원." % (
        fruits[2], S, d, vals[2], fruits[1], vals[2], d, vals[1], ", ".join("%s %d × %d = %d원" % (f, v, p, m) for f, v, p, m in zip(fruits, vals, prices, money)), fruits[bi], money[bi])
    return dict(type="essay", prompt=prompt, table=tbl, answer="(1) %s %d개, %s %d개 (2) %s, %d원" % (fruits[1], vals[1], fruits[2], vals[2], fruits[bi], money[bi]), h=42, model=model,
                keyPoints=["(1) %s %d개, %s %d개" % (fruits[1], vals[1], fruits[2], vals[2]), "과일별 판매 금액", "(2) %s %d원" % (fruits[bi], money[bi])],
                rubric=[{"text": "%s의 판매량 %d개를 구함" % (fruits[2], vals[2]), "points": 3}, {"text": "%s의 판매량 %d개를 구함" % (fruits[1], vals[1]), "points": 3},
                        {"text": "네 과일의 판매 금액을 각각 구함", "points": 4}, {"text": "(2) %s, %d원" % (fruits[bi], money[bi]), "points": 4}],
                topic="자료를 정리하여 해석하기", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
