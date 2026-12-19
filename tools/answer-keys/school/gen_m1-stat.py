#!/usr/bin/env python3
"""중1-12 자료의 정리와 해석 (m1-stat) ③ 응용·심화 — 학교 시험형 20회분 생성기 (검수 D팀이 새로 만듦).
범위: 대푯값(평균·중앙값·최빈값 — 2022 개정에서 중1로 옴), 줄기와 잎 그림, 도수분포표, 히스토그램, 도수분포다각형, 상대도수(두 집단 비교 포함).
계급값·도수분포표의 평균은 교육과정에서 빠졌으므로 다루지 않는다. 모든 도수·상대도수는 코드로 만들고 다시 세어 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t7lib import *


# ---- 정답 번호가 ②·③에 몰리지 않게: 정답 자리(①~⑤)를 먼저 고르고, 정답보다 작은/큰 오답을 그 수만큼 고른다 ----
# (common.mc 는 작은/큰 오답 후보가 모자라면 정답을 가운데로 당긴다. 여기서는 실수 유형 오답을 먼저 쓰고, 모자랄 때만 '정답 ± 같은 간격' 값을 보탠다.)
_mc_common = mc
POS_W = (1.02, 0.95, 0.88, 1.09, 1.21)          # 자리별 가중치(단원 전체가 15~25%에 들도록 조정)


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    num = lambda v: isinstance(v, (int, F)) and not isinstance(v, bool)
    if not num(ans) or keep_order:
        if keep_order:
            return _mc_common(r, ans, wrong, fmt=fmt, keep_order=True, lo=lo, hi=hi)
        opts = [ans]
        for w in wrong:
            if w not in opts and len(opts) < 5:
                opts.append(w)
        assert len(opts) == 5, ("보기가 5개가 안 됨", ans, wrong)
        r.shuffle(opts)
        f = fmt or str
        shown = [f(o) for o in opts]
        assert len(set(shown)) == 5
        return shown, str(opts.index(ans) + 1)
    ok = lambda v: num(v) and v != ans and (lo is None or v > lo) and (hi is None or v <= hi) and (v > 0 or ans <= 0)
    f = fmt or fs
    given, seen = [], {f(ans)}
    for w in wrong:
        if ok(w) and f(w) not in seen:
            seen.add(f(w)); given.append(w)
    step = min([abs(w - ans) for w in given] or [1])
    if isinstance(ans, int) and F(step).denominator != 1:
        step = 1
    fill = []
    for k in range(1, 9):
        for c in (ans - step * k, ans + step * k):
            if isinstance(ans, int) and F(c).denominator == 1:
                c = int(c)
            if ok(c) and f(c) not in seen:
                seen.add(f(c)); fill.append(c)
    pool = given + fill
    below = [c for c in pool if c < ans]; above = [c for c in pool if c > ans]
    ts = [t for t in range(5) if len(below) >= t and len(above) >= 4 - t]
    assert ts, ("보기를 만들 수 없음", ans, wrong)
    t = r.choices(ts, weights=[POS_W[x] for x in ts])[0]
    return _mc_common(r, ans, below[:t] + above[:4 - t], fmt=fmt, lo=lo, hi=hi)

META = dict(unit="m1-stat", tag="중1-12", title="자료의 정리와 해석", grade="중1")

# (이름, 을/를, 이/가, 단위, [(첫 계급의 시작, 계급의 크기)], 큰 쪽 말, 작은 쪽 말)
CTX = [("통학 시간", "을", "이", "분", [(0, 10), (5, 10), (0, 5)], "긴", "짧은"),
       ("수학 점수", "를", "가", "점", [(50, 10), (40, 10)], "높은", "낮은"),
       ("키", "를", "가", "cm", [(140, 5), (145, 5)], "큰", "작은"),
       ("몸무게", "를", "가", "kg", [(35, 5), (40, 5)], "무거운", "가벼운"),
       ("1분 동안의 줄넘기 횟수", "를", "가", "회", [(20, 10), (30, 10), (40, 20)], "많은", "적은"),
       ("하루 독서 시간", "을", "이", "분", [(0, 15), (10, 10), (0, 20)], "긴", "짧은"),
       ("일주일 동안의 운동 시간", "을", "이", "시간", [(0, 2), (1, 2), (2, 2)], "긴", "짧은"),
       ("한 달 동안 읽은 책의 수", "를", "가", "권", [(0, 2), (0, 3), (1, 2)], "많은", "적은")]


def dec(x):
    """유한소수 표기: 1/4 → 0.25, 3/10 → 0.3, 1 → 1"""
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    for k in range(1, 6):
        if (x * 10 ** k).denominator == 1:
            return ("%." + str(k) + "f") % float(x)
    raise AssertionError(("유한소수가 아님", x))


def sp_unit(un):
    """수 뒤에 붙일 단위: cm·kg 는 띄어 쓴다(5 cm), 분·점·회는 붙여 쓴다(5분)"""
    return " " + un if un in ("cm", "kg") else un


def ctx(r, n=None):
    nm, eul, iga, un, starts, big, small = r.choice(CTX)
    s, w = r.choice(starts)
    n = n or r.choice([5, 6])
    if un == "점" and s + w * n > 100:              # 점수는 100점을 넘지 않게(난수 소비는 그대로)
        s = 100 - w * n
    edges = [s + w * i for i in range(n + 1)]
    return dict(nm=nm, eul=eul, iga=iga, un=un, u=sp_unit(un), w=w, n=n, edges=edges, big=big, small=small)


def freqs_sum(r, n, total, lo=1, hi=None, mult=1):
    """합이 total 인 도수 n개(가운데가 큰 모양에 가깝게). mult: 모든 도수가 mult 의 배수"""
    hi = hi or max(4, total * 2 // 5)
    for _ in range(4000):
        fr = [mult * r.randint(max(1, lo // mult), max(1, hi // mult)) for _ in range(n - 1)]
        last = total - sum(fr)
        if lo <= last <= hi and last % mult == 0:
            fr.append(last)
            if len(set(fr)) < n - 2:
                continue
            # 실제 자료처럼 가운데가 높은 모양으로 놓는다: 큰 도수부터 봉우리 양옆으로
            fr.sort(reverse=True)
            peak = r.randint(1, n - 2)
            out = [None] * n; out[peak] = fr[0]
            L, R_ = peak - 1, peak + 1
            for v in fr[1:]:
                side = r.choice([s_ for s_ in ("L", "R") if (s_ == "L" and L >= 0) or (s_ == "R" and R_ < n)])
                if side == "L":
                    out[L] = v; L -= 1
                else:
                    out[R_] = v; R_ += 1
            assert sorted(out) == sorted(fr) and sum(out) == total
            return out
    raise AssertionError("도수 만들기 실패")


def cl(c, i, unit=True):
    """i번째 계급: '10분 이상 20분 미만'"""
    u = c["u"] if unit else ""
    return "%d%s 이상 %d%s 미만" % (c["edges"][i], u, c["edges"][i + 1], u)


def ftable(c, cells, total, extra=None):
    """도수분포표: cells = 도수 칸(숫자 또는 글자), total = 합계 칸. extra = (머리글, 칸들, 합계 칸) 상대도수 열"""
    head = ["%s(%s)" % (c["nm"], c["un"]), "도수(명)"] + ([extra[0]] if extra else [])
    rows = [["%d 이상 ~ %d 미만" % (c["edges"][i], c["edges"][i + 1]), str(cells[i])] + ([str(extra[1][i])] if extra else []) for i in range(c["n"])]
    rows.append(["합계", str(total)] + ([str(extra[2])] if extra else []))
    return {"head": head, "rows": rows}


def histogram(classes, freqs, xlabel, ylabel="(명)", hide=(), maxw=190, maxh=98, poly_line=False, bars=True):
    """t7lib.histogram 을 이 단원에 맞게 고친 것: 얼룩이 옆 막대를 가리지 않게 좁히고, 세로 눈금 숫자가 겹치지 않게 2칸마다 적는다."""
    n = len(freqs)
    top = max(freqs) + 1
    bw = min(26, 170 / n)
    uh = min(14, 100 / top)
    ox, oy = 30, 10 + top * uh
    b = []
    for k in range(1, top + 1):
        y = oy - k * uh
        b.append('<line x1="%d" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#bbb" stroke-width="0.6"/>' % (ox, y, ox + bw * (n + 1), y))
        if top <= 7 or k % 2 == 0:
            b.append(tx((ox - 8, y), str(k), 9))
    if bars:
        for i, f in enumerate(freqs):
            if i in hide:
                continue
            b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#eee" stroke="#000" stroke-width="0.9"/>' % (ox + bw * (i + 0.5), oy - f * uh, bw, f * uh))
    if poly_line:
        pts = [(ox, oy)] + [(ox + bw * (i + 1), oy - f * uh) for i, f in enumerate(freqs)] + [(ox + bw * (n + 1), oy)]
        b.append(poly(pts, close=False, w=1.1))
        b += [dot(p, 1.8) for p in pts[1:-1]]
    for i in hide:                                   # 얼룩: 그 계급의 칸만 덮는다(옆 막대의 윗변은 그대로 보인다)
        x = ox + bw * (i + 0.5)
        b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="#666"/>' % (x + 1.2, oy - top * uh + uh * 0.3, bw - 2.4, top * uh - uh * 0.3 - 1, bw * 0.3))
    b.append(ln((ox, oy), (ox + bw * (n + 1) + 6, oy)))
    b.append(ln((ox, oy), (ox, oy - top * uh - 6)))
    for i, c in enumerate(classes):
        b.append(tx((ox + bw * (i + 0.5), oy + 9), str(c), 9))
    b.append(tx((ox - 4, oy - top * uh - 10), ylabel, 9))
    b.append(tx((ox + bw * (n + 1) + 4, oy + 20), xlabel, 9, anchor="end"))
    W, H = ox + bw * (n + 1) + 12, oy + 26
    k = min(1.0, maxw / W, maxh / (H + 8))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 -8 %.1f %.1f" font-family="serif" font-size="11">%s</svg>'
            % (round(W * k), round((H + 8) * k), W, H + 8, "".join(b)))


def hist(c, fr, hide=(), poly=False):
    return histogram(c["edges"], fr, "(%s)" % c["un"], hide=hide, poly_line=poly, bars=not poly)


def intro(c, kind, who=None):
    """그림·표 소개 문장"""
    who = who or "어느 반 학생들"
    return "%s의 %s%s 조사하여 나타낸 %s이다." % (who, c["nm"], c["eul"], kind)


def cum_from(fr, i):
    return sum(fr[i:])


# ------------------------------------------------------------------ 선택형
STEM = [("1분 동안의 줄넘기 횟수", "를", "가", "회", [2, 3, 4, 5], "많은"), ("윗몸 일으키기 횟수", "를", "가", "회", [1, 2, 3, 4], "많은"),
        ("수학 점수", "를", "가", "점", [6, 7, 8, 9], "높은"), ("몸무게", "를", "가", "kg", [3, 4, 5, 6], "무거운"), ("통학 시간", "을", "이", "분", [0, 1, 2, 3], "긴")]


def stem_data(r):
    nm, eul, iga, un, stems, big = r.choice(STEM)
    while True:
        leaves = {s: sorted(r.randint(0, 9) for _ in range(r.randint(3, 7))) for s in stems}
        data = sorted(10 * s + l for s in stems for l in leaves[s])
        if data[0] > 0 and 15 <= len(data) <= 24 and len(set(data)) >= len(data) - 3:
            break
    table = {"head": ["줄기", "잎"], "rows": [[str(s), "  ".join(map(str, leaves[s]))] for s in stems]}
    s0 = stems[1]; l0 = leaves[s0][0]
    note = "(%d | %d : %d%s)" % (s0, l0, 10 * s0 + l0, sp_unit(un))
    return dict(nm=nm, eul=eul, iga=iga, un=sp_unit(un), big=big, stems=stems, leaves=leaves, data=data, table=table, note=note)


def q1(r):
    d = stem_data(r)
    data = d["data"]; n = len(data)
    kind = r.choice(["count", "kth", "ge", "diff"])
    head = "다음은 어느 반 학생들의 %s%s 조사하여 나타낸 줄기와 잎 그림이다. " % (d["nm"], d["eul"])
    if kind == "count":
        ans = n; q = "이 반의 전체 학생 수는?"; u = "명"
        wrong = [n - 1, n + 1, len(d["stems"]), n + 2, n - 2, len(set(data))]
        why = "잎의 개수를 모두 세면 %s = %d(명)." % (" + ".join(str(len(d["leaves"][s])) for s in d["stems"]), n)
    elif kind == "kth":
        k = r.randint(3, 8)
        ans = data[-k]; q = "%s%s %s 쪽에서 %d번째인 학생의 %s은(는)?" % (d["nm"], d["iga"], d["big"], k, d["nm"]); u = d["un"]
        q = q.replace("횟수은(는)", "횟수는").replace("점수은(는)", "점수는").replace("몸무게은(는)", "몸무게는").replace("시간은(는)", "시간은")
        wrong = [data[-k + 1], data[-k - 1], data[k - 1], data[-k] + 10, data[-k] - 10, data[-k - 2]]
        why = "큰 값부터 차례로 세면 %s, … 이므로 %d번째는 %d%s." % (", ".join(map(str, data[::-1][:k])), k, ans, u)
    elif kind == "ge":
        T = 10 * d["stems"][r.choice([1, 2])] + r.choice([0, 5])
        ans = sum(1 for x in data if x >= T); q = "%s%s %d%s 이상인 학생 수는?" % (d["nm"], d["iga"], T, d["un"]); u = "명"
        wrong = [sum(1 for x in data if x > T), n - ans, ans + 1, ans - 1, ans + 2, ans - 2]
        why = "%d%s 이상인 자료를 세면 %d명." % (T, d["un"], ans)
    else:
        ans = data[-1] - data[0]; q = "%s%s 가장 %s 학생과 가장 %s 학생의 %s의 차는?" % (d["nm"], d["iga"], d["big"], {"많은": "적은", "높은": "낮은", "무거운": "가벼운", "긴": "짧은"}[d["big"]], d["nm"]); u = d["un"]
        wrong = [data[-1] - data[1], ans + 10, ans - 10, data[-1] // 10 - data[0] // 10, ans + 1, ans - 1]
        why = "가장 큰 값 %d, 가장 작은 값 %d이므로 차는 %d%s." % (data[-1], data[0], ans, u)
    ch, a = mc(r, ans, [w for w in wrong if w > 0], lo=0)
    return dict(type="mc", prompt=head + q + " " + d["note"], table=d["table"], choices=[c + u for c in ch], answer=a, why=why, topic="줄기와 잎 그림", level="하")


TERM_T = ["계급의 크기는 계급의 양 끝 값의 차이다.", "도수는 각 계급에 속하는 자료의 개수이다.", "히스토그램에서 각 직사각형의 가로의 길이는 계급의 크기와 같다.",
          "히스토그램에서 각 직사각형의 넓이는 그 계급의 도수에 정비례한다.", "상대도수의 총합은 항상 1이다.",
          "도수분포다각형에서는 양 끝에 도수가 0인 계급을 하나씩 추가한다.",
          "줄기와 잎 그림에서는 자료 하나하나의 값을 알 수 있다.", "상대도수는 그 계급의 도수를 도수의 총합으로 나눈 값이다.",
          "도수의 총합이 다른 두 집단을 비교할 때에는 상대도수가 편리하다.", "한 도수분포표에서 각 계급의 상대도수는 그 계급의 도수에 정비례한다."]
TERM_F = ["도수분포표에서는 자료 하나하나의 값을 정확히 알 수 있다.", "히스토그램에서 각 직사각형의 세로의 길이는 계급의 크기와 같다.",
          "상대도수의 총합은 도수의 총합과 같다.", "변량을 일정한 간격으로 나눈 구간을 도수라 한다.", "상대도수는 도수의 총합을 그 계급의 도수로 나눈 값이다.",
          "한 계급의 상대도수는 1보다 클 수 있다.", "줄기와 잎 그림에서 같은 값의 자료가 여러 개이면 잎에 한 번만 쓴다.",
          "히스토그램에서 직사각형의 넓이가 가장 큰 계급의 도수가 가장 작다.", "도수의 총합이 다른 두 집단에서 도수가 같은 계급은 상대도수도 같다."]


def q2(r):
    """[2022 개정] 대푯값이 중1로 옴 — 줄기와 잎 그림에서 중앙값·최빈값 (12/20 교체)"""
    while True:
        d = stem_data(r)
        st3 = d["stems"][r.choice([0, 1])::][:3]               # 1쪽이 넘치지 않게 줄기 3개만 쓴다
        lv = {t: sorted(r.randint(0, 9) for _ in range(r.randint(4, 6))) for t in st3}
        data = sorted(10 * t + l for t in st3 for l in lv[t])
        if data[0] <= 0:
            continue
        d["stems"], d["leaves"], d["data"] = st3, lv, data
        d["table"] = {"head": ["줄기", "잎"], "rows": [[str(t), "  ".join(map(str, lv[t]))] for t in st3]}
        d["note"] = "(%d | %d : %d%s)" % (st3[1], lv[st3[1]][0], 10 * st3[1] + lv[st3[1]][0], d["un"])
        n = len(data)
        cnt = {x: data.count(x) for x in data}
        top = max(cnt.values())
        mo = [x for x in cnt if cnt[x] == top]
        if top >= 2 and len(mo) == 1:
            break
    mo = mo[0]
    md = F(data[n // 2]) if n % 2 else F(data[n // 2 - 1] + data[n // 2], 2)
    # 다시 세기: 중앙값 이하·이상인 자료가 각각 절반 이상, 최빈값은 하나뿐
    assert 2 * sum(1 for x in data if x <= md) >= n and 2 * sum(1 for x in data if x >= md) >= n
    assert sorted(data) == data and sum(1 for x in set(data) if data.count(x) == top) == 1
    kind = r.choice(["med", "mode", "sum", "diff"])
    if kind == "diff" and md == mo:
        kind = "sum"
    mdtxt = ("가운데 값인 %d번째 값 %d" % (n // 2 + 1, data[n // 2])) if n % 2 else ("가운데 두 값 %d, %d의 평균 %s" % (data[n // 2 - 1], data[n // 2], dec(md)))
    why = "자료가 %d개이므로 중앙값은 %s. 가장 많이 나타나는 값은 %d(%d번)이므로 최빈값은 %d." % (n, mdtxt, mo, top, mo)
    head = "다음은 어느 반 학생들의 %s에 대한 줄기와 잎 그림이다. " % d["nm"]
    near = [data[n // 2 - 1], data[n // 2], data[(n - 1) // 2 + 1] if (n - 1) // 2 + 1 < n else data[-1], data[n // 2 - 2]]
    if kind == "med":
        ans = md; q = "이 자료의 중앙값은?"; u = d["un"]
        wrong = [F(x) for x in near] + [F(mo), F(data[(n + 1) // 2])]
    elif kind == "mode":
        ans = F(mo); q = "이 자료의 최빈값은?"; u = d["un"]
        wrong = [md, F(data[-1]), F(data[0])] + [F(x) for x in set(data) if data.count(x) == top - 1 or data.count(x) == 2]
    elif kind == "sum":
        ans = md + mo; q = "중앙값을 a, 최빈값을 b라 할 때, a + b의 값은?"; u = ""
        wrong = [F(x) + mo for x in near] + [2 * md, F(2 * mo)]
    else:
        ans = abs(md - mo); q = "이 자료의 중앙값과 최빈값의 차는?"; u = d["un"]
        wrong = [abs(F(x) - mo) for x in near] + [md + mo, ans + 10]
    ch, a = mc(r, ans, [w for w in wrong if w != ans and w >= 0], fmt=dec, lo=-1)
    # 1쪽 왼쪽 단이 넘치지 않게 표 대신 줄기와 잎 그림을 상자 안에 줄로 적는다 (1번과 같은 그림이 두 번 크게 나오지 않게)
    box = {"title": "", "lines": ["%s | %s" % (row[0], row[1]) for row in d["table"]["rows"]]}
    return dict(type="mc", prompt=head + q + " " + d["note"], box=box, choices=[c + u for c in ch], answer=a, why=why,
                topic="줄기와 잎 그림과 대푯값", level="하")


def q3(r):
    c = ctx(r)
    N = r.choice([25, 30, 32, 35, 36, 40])
    fr = freqs_sum(r, c["n"], N)
    i = r.randrange(c["n"])
    cells = list(fr); cells[i] = "A"
    kind = r.choice(["A", "lt", "sum"])
    assert N - sum(f for j, f in enumerate(fr) if j != i) == fr[i]
    base = "A = %d - (%s) = %d." % (N, " + ".join(str(f) for j, f in enumerate(fr) if j != i), fr[i])
    if kind == "A":
        ans = fr[i]; q = "A의 값은?"; u = ""
        wrong = [ans + 1, ans - 1, ans + 2, ans - 2, N - ans]
        why = base
    elif kind == "lt":
        j = max(i + 1, r.randint(2, c["n"] - 1))
        if j < c["n"]:
            ans = sum(fr[:j]); q = "%s%s %d%s 미만인 학생 수는?" % (c["nm"], c["iga"], c["edges"][j], c["u"]); u = "명"
            wrong = [N - ans, ans - fr[i], sum(fr[:j - 1]), ans + 1, ans - 1, ans + 2]
            why = base + " %d%s 미만인 학생 수는 %s = %d(명)." % (c["edges"][j], c["u"], " + ".join(map(str, fr[:j])), ans)
        else:                                        # A 가 마지막 계급: '마지막 경계 미만'(= 전체)이 되지 않게 '이상'으로 묻는다
            j = c["n"] - 2
            ans = sum(fr[j:]); q = "%s%s %d%s 이상인 학생 수는?" % (c["nm"], c["iga"], c["edges"][j], c["u"]); u = "명"
            wrong = [N - ans, ans - fr[i], fr[j], ans + 1, ans - 1, ans + 2]
            why = base + " %d%s 이상인 학생 수는 %s = %d(명)." % (c["edges"][j], c["u"], " + ".join(map(str, fr[j:])), ans)
    else:
        ans = c["w"] + c["n"] + fr[i]; q = "계급의 크기를 a%s, 계급의 개수를 b라 할 때, a + b + A의 값은?" % c["u"]; u = ""
        wrong = [c["w"] + c["n"], c["n"] + fr[i], c["w"] + fr[i], ans + 1, ans - 1, c["edges"][-1] - c["edges"][0] + c["n"] + fr[i]]
        why = base + " 계급의 크기 a = %d, 계급의 개수 b = %d이므로 a + b + A = %d." % (c["w"], c["n"], ans)
    ch, a = mc(r, ans, [w for w in wrong if w > 0], lo=0)
    return dict(type="mc", prompt="다음은 " + intro(c, "도수분포표") + " " + q, table=ftable(c, cells, N), choices=[x + u for x in ch], answer=a, why=why,
                topic="도수분포표", level="하")


def q4(r):
    c = ctx(r)
    N = r.choice([24, 25, 28, 30, 32, 35, 36, 40])
    fr = freqs_sum(r, c["n"], N, hi=12)
    kind = r.choice(["N", "ge", "maxmin"])
    if kind == "N":
        ans = N; q = "전체 학생 수는?"; wrong = [N - 1, N + 1, N - fr[0], N + 2, max(fr) * c["n"], N - 2]
        why = "각 직사각형의 높이(도수)를 모두 더하면 %s = %d(명)." % (" + ".join(map(str, fr)), N)
    elif kind == "ge":
        j = r.randint(2, c["n"] - 1)
        ans = cum_from(fr, j); q = "%s%s %d%s 이상인 학생 수는?" % (c["nm"], c["iga"], c["edges"][j], c["u"])
        wrong = [N - ans, cum_from(fr, j - 1), cum_from(fr, j + 1) if j + 1 < c["n"] else ans + 3, fr[j], ans + 1, ans - 1]
        why = "%d%s 이상인 계급의 도수의 합: %s = %d(명)." % (c["edges"][j], c["u"], " + ".join(map(str, fr[j:])), ans)
    else:
        ans = max(fr) - min(fr); q = "도수가 가장 큰 계급의 도수와 도수가 가장 작은 계급의 도수의 차는?"
        wrong = [max(fr), max(fr) + min(fr), ans + 1, ans - 1, ans + 2, min(fr)]
        why = "가장 큰 도수 %d, 가장 작은 도수 %d이므로 차는 %d(명)." % (max(fr), min(fr), ans)
    ch, a = mc(r, ans, [w for w in wrong if w > 0], lo=0)
    return dict(type="mc", prompt="오른쪽 그림은 " + intro(c, "히스토그램") + " " + q, figure=hist(c, fr), choices=[x + "명" for x in ch], answer=a, why=why,
                topic="히스토그램 읽기", level="하")


def q5(r):
    c = ctx(r)
    N = r.choice([20, 25, 40, 50])
    f = r.randint(2, N // 2 - 1) * (2 if N == 40 else 1)
    f = min(f, N // 2)
    rf = F(f, N)
    i = r.randrange(c["n"])
    kind = r.choice(["rf", "f", "N"])
    if kind == "rf":
        pr = "어느 반 학생 %d명의 %s%s 조사하였더니 %s인 학생이 %d명이었다. 이 계급의 상대도수는?" % (N, c["nm"], c["eul"], cl(c, i), f)
        ch, a = mc(r, rf, [w for w in [F(f, 100), 1 - rf, rf / 2, rf * 2, rf + F(1, 10), rf - F(1, 20), rf + F(1, 20), F(N, 100)] if 0 < w < 1 and (w * 1000).denominator == 1], fmt=dec, lo=0, hi=1)
        why = "(상대도수) = (그 계급의 도수) ÷ (도수의 총합) = %d ÷ %d = %s." % (f, N, dec(rf))
    elif kind == "f":
        pr = "어느 반 학생 %d명의 %s%s 조사하여 만든 상대도수의 분포표에서 %s인 계급의 상대도수가 %s일 때, 이 계급의 도수는?" % (N, c["nm"], c["eul"], cl(c, i), dec(rf))
        ch, a = mc(r, f, [N - f, int(rf * 100), f + 1, f - 1, f + 2, f * 2, f - 2])
        ch = [x + "명" for x in ch]
        why = "(그 계급의 도수) = (도수의 총합) × (상대도수) = %d × %s = %d(명)." % (N, dec(rf), f)
    else:
        pr = "어느 반 학생들의 %s%s 조사하였더니 %s인 계급의 도수가 %d명이고 상대도수가 %s일 때, 이 반의 전체 학생 수는?" % (c["nm"], c["eul"], cl(c, i), f, dec(rf))
        ch, a = mc(r, N, [N + 5, N - 5, N + 10, f * 10, N * 2, N - 10, int(rf * 100)])
        ch = [x + "명" for x in ch]
        why = "(도수의 총합) = (그 계급의 도수) ÷ (상대도수) = %d ÷ %s = %d(명)." % (f, dec(rf), N)
    assert rf * N == f and (rf * 100).denominator == 1
    return dict(type="mc", prompt=pr, choices=ch, answer=a, why=why, topic="상대도수", level="중")


def q6(r):
    c = ctx(r, 5)
    N = r.choice([25, 28, 30, 32, 35, 36, 40])
    fr = freqs_sum(r, 5, N, hi=13)
    top = r.random() < 0.6
    k = r.randint(4, N // 2)
    if top:
        acc, idx = 0, None
        for j in range(4, -1, -1):
            acc += fr[j]
            if acc >= k:
                idx = j; break
        way = "%s 쪽" % c["big"]
        why = "%s 계급부터 도수를 더하면 %s이므로 %d번째 학생은 %s인 계급에 속한다." % (c["big"], " → ".join(str(sum(fr[j:])) for j in range(4, idx - 1, -1)), k, cl(c, idx))
    else:
        acc, idx = 0, None
        for j in range(5):
            acc += fr[j]
            if acc >= k:
                idx = j; break
        way = "%s 쪽" % c["small"]
        why = "%s 계급부터 도수를 더하면 %s이므로 %d번째 학생은 %s인 계급에 속한다." % (c["small"], " → ".join(str(sum(fr[:j + 1])) for j in range(idx + 1)), k, cl(c, idx))
    # 다시 세기: 학생을 한 줄로 세워 k번째가 속한 계급
    line = [j for j in range(5) for _ in range(fr[j])]
    assert (line[::-1][k - 1] if top else line[k - 1]) == idx
    ch = [cl(c, j) for j in range(5)]
    return dict(type="mc", prompt="오른쪽 그림은 " + intro(c, "도수분포다각형") + " %s%s %s에서 %d번째인 학생이 속하는 계급은?" % (c["nm"], c["iga"], way, k),
                figure=hist(c, fr, poly=True), choices=ch, answer=str(idx + 1), why=why, topic="도수분포다각형 읽기", level="중")


def q7(r):
    def one():
        N = r.choice([20, 25, 40, 50]); f = r.randint(1, N // 5 - 1) * 5 if N in (40, 50) and r.random() < 0.3 else r.randint(2, N // 2) * (2 if N == 40 else 1)
        f = max(2, min(f, N // 2))
        if N == 40 and f % 2:
            f += 1
        return N, f, F(f, N)
    G = []
    N, f, rf = one(); G.append(("도수의 총합이 %d이고 어떤 계급의 도수가 %d이면 그 계급의 상대도수는 %s이다." % (N, f, dec(rf)), "도수의 총합이 %d이고 어떤 계급의 도수가 %d이면 그 계급의 상대도수는 %s이다." % (N, f, dec(F(f, 100)))))
    N, f, rf = one(); G.append(("도수의 총합이 %d일 때, 상대도수가 %s인 계급의 도수는 %d이다." % (N, dec(rf), f), "도수의 총합이 %d일 때, 상대도수가 %s인 계급의 도수는 %d이다." % (N, dec(rf), int(rf * 100) if int(rf * 100) != f else f + 2)))
    N, f, rf = one(); G.append(("어떤 계급의 도수가 %d, 상대도수가 %s이면 도수의 총합은 %d이다." % (f, dec(rf), N), "어떤 계급의 도수가 %d, 상대도수가 %s이면 도수의 총합은 %d이다." % (f, dec(rf), N + 10)))
    N, f, rf = one(); G.append(("상대도수가 %s인 계급에 속하는 자료는 전체의 %d%%이다." % (dec(rf), rf * 100), "상대도수가 %s인 계급에 속하는 자료는 전체의 %d%%이다." % (dec(rf), 100 - rf * 100 if rf * 100 != 50 else 5)))
    f1, f2 = r.sample([2, 3, 4, 5, 6, 8, 9], 2)
    g = gcd(f1, f2)
    G.append(("한 도수분포표에서 두 계급의 도수가 각각 %d, %d이면 두 계급의 상대도수의 비는 %d : %d이다." % (f1, f2, f1 // g, f2 // g), "한 도수분포표에서 두 계급의 도수가 각각 %d, %d이면 두 계급의 상대도수의 비는 %d : %d이다." % (f1, f2, f2 // g, f1 // g)))
    truth = r.choice([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)])
    picks = r.sample(G, 3)
    assert all(p_[0] != p_[1] for p_ in G)
    lines = [(p_[0] if t else p_[1]).replace(" : ", "\u00a0:\u00a0") for p_, t in zip(picks, truth)]   # 비 '1 : 4' 가 줄 끝에서 갈라지지 않게
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [x for x in SETS if x != key]; r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="상대도수에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?",
                box={"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], l) for i, l in enumerate(lines)]}, choices=opts, answer=str(opts.index(key) + 1),
                why="(상대도수) = (도수) ÷ (도수의 총합), (도수) = (도수의 총합) × (상대도수), 백분율은 상대도수 × 100. 옳은 것: %s." % key, topic="상대도수의 계산", level="중")


def q8(r):
    c = ctx(r)
    N = r.choice([20, 25, 40, 50])
    fr = freqs_sum(r, c["n"], N, hi=N * 2 // 5, mult=2 if N == 40 else 1)
    poly = r.random() < 0.5
    ge = r.random() < 0.5
    j = r.randint(2, c["n"] - 2) if c["n"] > 4 else 2
    cnt = cum_from(fr, j) if ge else sum(fr[:j])
    pct = F(100 * cnt, N)
    assert pct.denominator == 1
    ans = int(pct)
    wrong = [100 - ans, cnt, ans + 5, ans - 5, ans + 10, ans - 10, int(F(100 * fr[j], N))]
    ch, a = mc(r, ans, [w for w in wrong if 0 < w < 100], lo=0, hi=100)
    return dict(type="mc", prompt="오른쪽 그림은 " + intro(c, "도수분포다각형" if poly else "히스토그램") + " %s%s %d%s %s인 학생은 전체의 몇 %%인가?" % (c["nm"], c["iga"], c["edges"][j], c["u"], "이상" if ge else "미만"),
                figure=hist(c, fr, poly=poly), choices=[x + "%" for x in ch], answer=a,
                why="전체 %d명 중 %d명이므로 [[%d/%d]] × 100 = %d(%%)." % (N, cnt, cnt, N, ans), topic="백분율로 나타내기", level="중")


def q9(r):
    c = ctx(r)
    while True:
        N = r.choice([20, 25, 30, 40, 50])
        fr = freqs_sum(r, c["n"], N, hi=14)
        i = r.randint(1, c["n"] - 2)
        p = F(100 * fr[i], N)
        if p.denominator == 1 and p % 5 == 0:
            break
    S = N - fr[i]
    sols = [h for h in range(1, 200) if F(100 * h, S + h) == p]
    assert sols == [fr[i]]
    kind = r.choice(["h", "N"])
    ans = fr[i] if kind == "h" else N
    wrong = [fr[i] + 1, fr[i] - 1, fr[i] + 2, int(S * p / 100) if (S * p) % 100 == 0 else fr[i] + 3, fr[i] - 2] if kind == "h" else [S, N + 5, N - 5, S + int(p), N + 10, N - 2]
    ch, a = mc(r, ans, [w for w in wrong if w > 0], lo=0)
    q = "%s인 계급의 도수는?" % cl(c, i) if kind == "h" else "전체 학생 수는?"
    return dict(type="mc", prompt="오른쪽 그림은 " + intro(c, "히스토그램") + " 그런데 일부가 얼룩져 보이지 않는다. %s인 학생이 전체의 %d%%일 때, %s" % (cl(c, i), p, q),
                figure=hist(c, fr, hide=(i,)), choices=[x + "명" for x in ch], answer=a,
                why="보이는 계급의 도수의 합은 %d명이고 이것이 전체의 %d%%이므로 전체는 %d ÷ [[%d/100]] = %d(명). 얼룩진 계급의 도수는 %d - %d = %d(명)." % (S, 100 - p, S, 100 - p, N, N, S, fr[i]),
                topic="일부가 보이지 않는 히스토그램", level="상")


def q10(r):
    c = ctx(r, 5)
    N = r.choice([20, 25, 40, 50])
    while True:
        fr = freqs_sum(r, 5, N, mult=2 if N == 40 else 1)
        i, j = r.sample(range(5), 2)
        if fr[i] != fr[j]:
            break
    kind = r.choice(["도수", "상대도수", "총합"])
    fc = [""] * 5; rc = [""] * 5
    fc[i] = fr[i]; rc[i] = dec(F(fr[i], N))
    if kind == "도수":
        fc[j] = "A"; rc[j] = dec(F(fr[j], N)); ans = fr[j]
        q = "A의 값은?"; wrong = [fr[j] + 1, fr[j] - 1, fr[i], N - fr[j], fr[j] + 2, fr[j] * 2]
        ch, a = mc(r, ans, [w for w in wrong if w > 0], lo=0)
        why = "도수의 총합은 %d ÷ %s = %d. A = %d × %s = %d." % (fr[i], dec(F(fr[i], N)), N, N, dec(F(fr[j], N)), ans)
    elif kind == "상대도수":
        fc[j] = fr[j]; rc[j] = "A"; ans = F(fr[j], N)
        q = "A의 값은?"; wrong = [F(fr[i], N), F(fr[j], 100), 1 - ans, ans + F(1, 10), ans - F(1, 20), ans + F(1, 20), F(fr[j], N * 2)]
        ch, a = mc(r, ans, [w for w in wrong if 0 < w < 1 and (w * 1000).denominator == 1], fmt=dec, lo=0, hi=1)
        why = "도수의 총합은 %d ÷ %s = %d. A = %d ÷ %d = %s." % (fr[i], dec(F(fr[i], N)), N, fr[j], N, dec(ans))
    else:
        ans = N; q = "도수의 총합은?"; wrong = [N + 5, N - 5, N + 10, fr[i] * 10, N * 2, N - 10]
        ch, a = mc(r, ans, [w for w in wrong if w > 0], lo=0)
        why = "(도수의 총합) = (그 계급의 도수) ÷ (상대도수) = %d ÷ %s = %d." % (fr[i], dec(F(fr[i], N)), N)
    assert F(fr[i], N) * N == fr[i]
    rows_ = sorted([i, j]) if kind != "총합" else [i]
    tb = {"head": ["%s(%s)" % (c["nm"], c["un"]), "도수(명)", "상대도수"],
          "rows": [["%d 이상 ~ %d 미만" % (c["edges"][t], c["edges"][t + 1]), str(fc[t]), str(rc[t])] for t in rows_]}
    return dict(type="mc", prompt="다음은 " + intro(c, "상대도수의 분포표")[:-3] + "의 일부이다. %s" % q, table=tb, choices=ch, answer=a, why=why,
                topic="상대도수와 도수의 총합", level="상")


def kv(k, v):
    return v if k == 1 else "%d%s" % (k, v)


def q11(r):
    """[2022 개정] 평균·중앙값이 주어질 때 미지수 (12/20 교체)"""
    kind = r.choice(["avg_med", "med_x", "med_avg"])
    if kind == "avg_med":                         # 평균 → x → 중앙값
        while True:
            n = r.choice([5, 6, 7])
            base = [r.randint(3, 20) for _ in range(n - 1)]
            m = r.randint(7, 15)
            x = m * n - sum(base)
            full = sorted(base + [x])
            md = F(full[n // 2]) if n % 2 else F(full[n // 2 - 1] + full[n // 2], 2)
            mdb = sorted(base)
            if 1 <= x <= 25 and x not in base and md != m and full.index(x) not in (0, n - 1):
                break
        sols = [t for t in range(0, 200) if F(sum(base) + t, n) == m]
        assert sols == [x]
        show = [str(v) for v in base]; show.insert(r.randrange(n), "x")
        ans = md
        wrong = [F(m), F(x), F(mdb[(n - 1) // 2]), md + 1, md - 1, md + F(1, 2), md - F(1, 2)]
        pr = "다음 자료의 평균이 %d일 때, 이 자료의 중앙값은?" % m
        box = {"title": "", "lines": [",  ".join(show)]}
        why = "자료의 합은 %d × %d = %d이므로 x = %d − %d = %d. 크기순으로 나열하면 %s이므로 중앙값은 %s." % (m, n, m * n, m * n, sum(base), x, ", ".join(map(str, full)), dec(md))
    elif kind == "med_x":                         # 크기순 자료의 중앙값 → x → 평균
        while True:
            v = sorted(r.sample(range(2, 30), 5))
            # 6개: v0 v1 x v2 v3 v4 (크기순) → 중앙값 = (x + v2)/2
            M2 = r.randint(2 * v[1] + 1, 2 * v[2] - 1) if 2 * v[2] - 2 * v[1] >= 2 else None
            if M2 is None:
                continue
            x2 = 2 * M2 - 2 * v[2]                 # 2x
            if x2 % 2 == 0 and v[1] <= x2 // 2 <= v[2]:
                x = x2 // 2
                M = F(M2, 2)
                vals = [v[0], v[1], x, v[2], v[3], v[4]]
                mean_ = F(sum(vals), 6)
                if (mean_ * 10).denominator == 1 and mean_ != M:
                    break
        sols = [t for t in range(v[1], v[2] + 1) if F(t + v[2], 2) == M]
        assert sols == [x]
        ask = r.choice(["x", "mean"])
        ans = F(x) if ask == "x" else mean_
        pr = "다음은 자료를 작은 값부터 크기순으로 나열한 것이다. 이 자료의 중앙값이 %s일 때, %s" % (dec(M), "x의 값은?" if ask == "x" else "이 자료의 평균은?")
        box = {"title": "", "lines": [",  ".join(map(str, [v[0], v[1], "x", v[2], v[3], v[4]]))]}
        wrong = ([F(2 * M - v[1]), M, M + 1, F(x + 1), F(x - 1), F(x + 2)] if ask == "x"
                 else [M, F(sum(vals) - x + v[2], 6) if (F(sum(vals) - x + v[2], 6) * 10).denominator == 1 else mean_ + 2, mean_ + 1, mean_ - 1, mean_ + F(1, 2), mean_ - F(1, 2)])
        why = "자료가 6개이므로 중앙값은 3번째와 4번째 값의 평균: [[x + %d/2]] = %s에서 x = %d." % (v[2], dec(M), x)
        why = why.replace("[[x + %d/2]]" % v[2], "(x + %d) ÷ 2" % v[2])
        if ask == "mean":
            why += " 평균은 (%s) ÷ 6 = %s." % (" + ".join(map(str, vals)), dec(mean_))
    else:                                         # 크기순 자료 a, b 두 미지수: 중앙값·평균 → b − a 등
        while True:
            v1, v2, v4 = sorted(r.sample(range(1, 25), 3))
            a_ = r.randint(v2, v4); b_ = r.randint(v4 + 1, v4 + 15)
            # 크기순: v1, v2, a, v4, b → 중앙값 = a
            vals = [v1, v2, a_, v4, b_]
            m = F(sum(vals), 5)
            if m.denominator == 1 and a_ != m:
                m = int(m); break
        sols = [(s_, t) for s_ in range(v2, v4 + 1) for t in range(v4, 100) if s_ == a_ and F(v1 + v2 + s_ + v4 + t, 5) == m]
        assert sols == [(a_, b_)]
        ask = r.choice(["b-a", "a+b"])
        ans = F(b_ - a_) if ask == "b-a" else F(a_ + b_)
        pr = "다음은 5개의 자료를 작은 값부터 크기순으로 나열한 것이다. 이 자료의 중앙값이 %d, 평균이 %d일 때, %s의 값은?" % (a_, m, "b − a" if ask == "b-a" else "a + b")
        box = {"title": "", "lines": [",  ".join(map(str, [v1, v2, "a", v4, "b"]))]}
        wrong = [F(m), F(b_), F(a_), ans + 1, ans - 1, ans + 2, F(5 * m - v1 - v2 - v4)] if ask == "b-a" else [F(b_), F(5 * m - v1 - v2 - v4 - a_ + m), ans + 1, ans - 1, ans + 2, ans - 2]
        why = "5개의 자료의 중앙값은 3번째 값이므로 a = %d. 합은 %d × 5 = %d이므로 b = %d − (%d + %d + %d + %d) = %d. 따라서 %s = %d." % (
            a_, m, 5 * m, 5 * m, v1, v2, a_, v4, b_, "b − a" if ask == "b-a" else "a + b", ans)
    ch, a = mc(r, ans, [w for w in wrong if w != ans and w > 0], fmt=dec, lo=0)
    return dict(type="mc", prompt=pr, box=box, choices=ch, answer=a, why=why, topic="평균·중앙값과 미지수", level="상")


def q12(r):
    c = ctx(r)
    while True:
        N = r.choice([30, 32, 35, 36, 40, 45])
        fr = freqs_sum(r, c["n"], N, hi=14)
        i = r.randint(1, c["n"] - 3)
        a_, b_ = fr[i], fr[i + 1]
        rel = r.choice(["배", "차"])
        if rel == "배" and b_ and a_ % b_ == 0 and a_ // b_ in (2, 3):
            k = a_ // b_; cond = "%s인 계급의 도수가 %s인 계급의 도수의 %d배" % (cl(c, i), cl(c, i + 1), k); break
        if rel == "배" and a_ and b_ % a_ == 0 and b_ // a_ in (2, 3):
            k = b_ // a_; cond = "%s인 계급의 도수가 %s인 계급의 도수의 %d배" % (cl(c, i + 1), cl(c, i), k); break
        if rel == "차" and abs(a_ - b_) >= 2:
            dd = abs(a_ - b_); cond = "%s인 계급의 도수가 %s인 계급의 도수보다 %d명 더 많을" % (((cl(c, i), cl(c, i + 1)) if a_ > b_ else (cl(c, i + 1), cl(c, i))) + (dd,)); break
    S = N - a_ - b_
    # 조건을 만족하는 (a, b)가 하나뿐인지 전수 조사
    if rel == "배":
        sols = [(x, y) for x in range(1, 60) for y in range(1, 60) if x + y == N - S and ((x == k * y) if a_ > b_ else (y == k * x))]
        cond += "일"
    else:
        sols = [(x, y) for x in range(1, 60) for y in range(1, 60) if x + y == N - S and ((x - y == dd) if a_ > b_ else (y - x == dd))]
    assert sols == [(a_, b_)], sols
    t = r.choice([i, i + 1])
    ans = fr[t]
    wrong = [fr[2 * i + 1 - t], a_ + b_, ans + 1, ans - 1, ans + 2, ans - 2, (a_ + b_) // 2]
    ch, a = mc(r, ans, [w for w in wrong if w > 0], lo=0)
    return dict(type="mc", prompt="오른쪽 그림은 학생 %d명의 %s%s 조사하여 나타낸 히스토그램인데 일부가 얼룩져 보이지 않는다. %s 때, %s인 계급의 도수는?" % (N, c["nm"], c["eul"], cond, cl(c, t)),
                figure=hist(c, fr, hide=(i, i + 1)), choices=[x + "명" for x in ch], answer=a,
                why="보이지 않는 두 계급의 도수의 합은 %d - %d = %d(명). 조건에서 두 도수는 %d명, %d명이므로 구하는 도수는 %d명." % (N, S, a_ + b_, a_, b_, ans),
                topic="일부가 보이지 않는 히스토그램", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    c = ctx(r)
    N = r.choice([20, 24, 25, 30, 32, 35, 36, 40, 45, 50])
    area = c["w"] * N
    kind = r.choice(["N", "N2", "w"])
    what = r.choice(["히스토그램에서 모든 직사각형의 넓이의 합", "도수분포다각형과 가로축으로 둘러싸인 부분의 넓이"])
    if kind == "w":
        pr = "학생 %d명의 %s%s 조사하여 그린 %s%s %d일 때, 계급의 크기를 구하시오. (단, 계급의 크기는 모두 같다.)" % (N, c["nm"], c["eul"], what, "이" if what.endswith("합") else "가", area)
        ans, un = c["w"], c["un"]
        why = "(넓이) = (계급의 크기) × (도수의 총합)이므로 (계급의 크기) = %d ÷ %d = %d(%s)." % (area, N, ans, un)
    else:
        pr = "어느 학교 학생들의 %s%s 조사하여 계급의 크기가 %d%s인 %s%s %d일 때, 조사한 전체 학생 수를 구하시오." % (
            c["nm"], c["eul"], c["w"], c["u"], what.replace("히스토그램에서", "히스토그램을 그렸다. 이 히스토그램에서").replace("도수분포다각형과", "도수분포다각형을 그렸다. 이 도수분포다각형과"), "이" if what.endswith("합") else "가", area)
        ans, un = N, "명"
        why = "(넓이) = (계급의 크기) × (도수의 총합)이므로 (도수의 총합) = %d ÷ %d = %d(명). 도수분포다각형과 가로축으로 둘러싸인 넓이는 히스토그램의 직사각형의 넓이의 합과 같다." % (area, c["w"], N)
    return dict(type="short", prompt=pr, answer=str(ans), accept=[str(ans), "%d%s" % (ans, un), "%d %s" % (ans, un)], unit=un, why=why, topic="히스토그램의 넓이", level="중")


def s14(r):
    c = ctx(r, 5)
    while True:
        N = r.choice([20, 25, 40, 50])
        fr = freqs_sum(r, c["n"], N, hi=N * 2 // 5)
        ia = r.randint(0, c["n"] - 3)
        ib = r.randint(ia + 1, c["n"] - 1)
        j = r.randint(ia + 1, ib)                 # j번째 계급부터 '이상' → B는 포함, A는 포함 안 됨
        up = cum_from(fr, j)
        p = F(100 * up, N)
        if p.denominator == 1 and fr[ia] != fr[ib] and j >= 1:
            break
    cells = list(fr); cells[ia] = "A"; cells[ib] = "B"
    known_up = up - fr[ib]
    rest = N - fr[ia] - fr[ib]
    # 전수 조사로 유일성 확인
    sols = [(x, y) for x in range(0, N + 1) for y in range(0, N + 1) if x + y + rest == N and F(100 * (known_up + y), N) == p]
    assert sols == [(fr[ia], fr[ib])]
    pr = ("다음은 " + intro(c, "도수분포표", "어느 반 학생 %d명" % N) + " %s%s %d%s 이상인 학생이 전체의 %d%%일 때, A, B의 값을 각각 구하시오. (풀이 과정을 쓰시오.)"
          % (c["nm"], c["iga"], c["edges"][j], c["u"], p))
    ks = " + ".join(str(f) for t, f in enumerate(fr) if t >= j and t != ib)
    return dict(type="essay", prompt=pr, table=ftable(c, cells, N), answer="A = %d, B = %d" % (fr[ia], fr[ib]), h=34,
                model="%d%s 이상인 학생 수는 %d × [[%d/100]] = %d(명)이므로 %sB = %d, B = %d. 도수의 총합이 %d이므로 A = %d - (%s) = %d."
                      % (c["edges"][j], c["u"], N, p, up, (ks + " + ") if ks else "", up, fr[ib], N, N, " + ".join(str(f) if t != ib else "%d" % fr[ib] for t, f in enumerate(fr) if t != ia), fr[ia]),
                keyPoints=["%d%s 이상인 학생 %d명" % (c["edges"][j], c["u"], up), "B = %d" % fr[ib], "A = %d" % fr[ia]],
                rubric=[{"text": "%d%s 이상인 학생 수가 %d명임을 구함 (%d × %d/100)" % (c["edges"][j], c["u"], up, N, p), "points": 3}, {"text": "B = %d" % fr[ib], "points": 2},
                        {"text": "도수의 총합을 이용해 A = %d" % fr[ia], "points": 3}],
                topic="도수분포표의 빈칸", level="중상")


def s15(r):
    c = ctx(r, 5)
    while True:
        N = r.choice([20, 25, 40, 50])
        fr = freqs_sum(r, 5, N, mult=2 if N == 40 else 1)
        o = r.sample(range(5), 5)                 # o[0]: 도수·상대도수 모두 보임, o[1]: 도수만(상대도수 A), o[2]: 상대도수만(도수 B), o[3]: 상대도수만, o[4]: 모두 빈칸(물음 (2))
        if len({fr[o[1]], fr[o[2]], fr[o[4]]}) == 3:
            break
    rf = [F(f, N) for f in fr]
    fc = [""] * 5; rc = [""] * 5
    fc[o[0]] = fr[o[0]]; rc[o[0]] = dec(rf[o[0]])
    fc[o[1]] = fr[o[1]]; rc[o[1]] = "A"
    fc[o[2]] = "B"; rc[o[2]] = dec(rf[o[2]])
    rc[o[3]] = dec(rf[o[3]])
    x = o[4]
    assert 1 - sum(rf[t] for t in range(5) if t != x) == rf[x] and rf[x] * N == fr[x]
    pr = ("다음은 " + intro(c, "상대도수의 분포표") + " 표의 일부가 지워져 보이지 않을 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
          "(1) 도수의 총합과 A, B의 값을 각각 구하시오.\n(2) %s인 학생 수를 구하시오.") % cl(c, x)
    return dict(type="essay", prompt=pr, table=ftable(c, fc, "", extra=("상대도수", rc, "1")),
                answer="(1) 도수의 총합 %d, A = %s, B = %d (2) %d명" % (N, dec(rf[o[1]]), fr[o[2]], fr[x]), h=42,
                model="(1) (도수의 총합) = %d ÷ %s = %d. A = %d ÷ %d = %s, B = %d × %s = %d. (2) 상대도수의 총합은 1이므로 %s인 계급의 상대도수는 1 - (%s) = %s. 따라서 %d × %s = %d(명). (또는 도수의 총합에서 나머지 도수를 빼서 구한다.)"
                      % (fr[o[0]], dec(rf[o[0]]), N, fr[o[1]], N, dec(rf[o[1]]), N, dec(rf[o[2]]), fr[o[2]], cl(c, x), " + ".join(dec(rf[t]) for t in range(5) if t != x), dec(rf[x]), N, dec(rf[x]), fr[x]),
                keyPoints=["도수의 총합 %d" % N, "A = %s" % dec(rf[o[1]]), "B = %d" % fr[o[2]], "%d명" % fr[x]],
                rubric=[{"text": "도수의 총합 %d (= %d ÷ %s)" % (N, fr[o[0]], dec(rf[o[0]])), "points": 3}, {"text": "A = %s" % dec(rf[o[1]]), "points": 2},
                        {"text": "B = %d" % fr[o[2]], "points": 2}, {"text": "(2) 상대도수의 총합이 1임(또는 도수의 총합)을 이용해 %d명" % fr[x], "points": 3}],
                topic="상대도수의 분포표", level="상")


def s16(r):
    c = ctx(r, 5)
    while True:
        N1, N2 = r.choice([(20, 30), (30, 20), (40, 60), (60, 40), (25, 75)])
        m1 = {20: 1, 30: 3, 40: 2, 60: 3, 25: 1, 75: 3}
        f1 = freqs_sum(r, 5, N1, mult=m1[N1], hi=N1 * 2 // 5 + m1[N1])
        f2 = freqs_sum(r, 5, N2, mult=m1[N2], hi=N2 * 2 // 5 + m1[N2])
        ia, ib = r.randrange(5), r.randrange(5)
        j = r.choice([2, 3])
        c1, c2 = cum_from(f1, j), cum_from(f2, j)
        if ia != ib and c1 != c2 and F(c1, N1) != F(c2, N2):
            break
    r1 = [F(f, N1) for f in f1]; r2 = [F(f, N2) for f in f2]
    assert sum(r1) == 1 and sum(r2) == 1 and all((x * 100).denominator == 1 for x in r1 + r2)
    col1 = [dec(x) for x in r1]; col2 = [dec(x) for x in r2]
    col1[ia] = "a"; col2[ib] = "b"
    tb = {"head": ["%s(%s)" % (c["nm"], c["un"]), "A 중학교의 상대도수", "B 중학교의 상대도수"],
          "rows": [["%d 이상 ~ %d 미만" % (c["edges"][t], c["edges"][t + 1]), col1[t], col2[t]] for t in range(5)] + [["합계", "1", "1"]]}
    pct = F(100 * (c1 + c2), N1 + N2)
    assert pct.denominator == 1
    T = c["edges"][j]
    pr = ("다음은 A 중학교 1학년 학생 %d명과 B 중학교 1학년 학생 %d명의 %s%s 조사하여 나타낸 상대도수의 분포표이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
          "(1) a, b의 값을 각각 구하시오.\n(2) %s%s %d%s 이상인 학생 수를 학교별로 각각 구하고, 두 학교 전체 학생 중에서 %s%s %d%s 이상인 학생은 몇 %%인지 구하시오.") % (
              N1, N2, c["nm"], c["eul"], c["nm"], c["iga"], T, c["u"], c["nm"], c["iga"], T, c["u"])
    s1 = " + ".join(dec(x) for x in r1[j:]); s2 = " + ".join(dec(x) for x in r2[j:])
    return dict(type="essay", prompt=pr, table=tb, answer="(1) a = %s, b = %s (2) A 중학교 %d명, B 중학교 %d명, %d%%" % (dec(r1[ia]), dec(r2[ib]), c1, c2, pct), h=50,
                model="(1) 상대도수의 총합은 1이므로 a = 1 - (%s) = %s, b = 1 - (%s) = %s. (2) A 중학교: %d × (%s) = %d × %s = %d(명), B 중학교: %d × (%s) = %d × %s = %d(명). "
                      "두 학교 전체 %d명 중 %d + %d = %d(명)이므로 [[%d/%d]] × 100 = %d(%%). (두 학교의 전체 학생 수가 다르므로 상대도수를 그대로 더하거나 평균하지 않고 학생 수를 구해 계산한다.)"
                      % (" + ".join(dec(x) for t, x in enumerate(r1) if t != ia), dec(r1[ia]), " + ".join(dec(x) for t, x in enumerate(r2) if t != ib), dec(r2[ib]),
                         N1, s1, N1, dec(sum(r1[j:])), c1, N2, s2, N2, dec(sum(r2[j:])), c2, N1 + N2, c1, c2, c1 + c2, c1 + c2, N1 + N2, pct),
                keyPoints=["상대도수의 총합 1", "a = %s, b = %s" % (dec(r1[ia]), dec(r2[ib])), "A 중학교 %d명, B 중학교 %d명" % (c1, c2), "%d%%" % pct],
                rubric=[{"text": "상대도수의 총합이 1임을 이용해 a = %s" % dec(r1[ia]), "points": 2}, {"text": "b = %s" % dec(r2[ib]), "points": 2},
                        {"text": "A 중학교에서 %d%s 이상인 학생 %d명 (도수의 총합 × 상대도수)" % (T, c["u"], c1), "points": 3},
                        {"text": "B 중학교에서 %d%s 이상인 학생 %d명" % (T, c["u"], c2), "points": 3},
                        {"text": "두 학교 전체 %d명 중 %d명 → %d%%" % (N1 + N2, c1 + c2, pct), "points": 4}],
                topic="두 집단의 상대도수 비교", level="최상")


# ======================================================================
# [12/20 현행 맞춤] 바꾸지 않은 문항이 이미 서버에 올라간 21~40회와 똑같이 나오게 하는 장치.
# 한 회차의 모든 문항이 난수 r 하나를 차례로 쓰므로, 바꾼 문항이 난수를 다르게 쓰면 뒤 문항이 모두 달라진다.
# 그래서 바꾼 자리에서는 옛 문항(_old_…)을 먼저 만들어 r 을 예전과 똑같이 쓰고(결과는 버림),
# 새 문항은 그 시점의 r 상태에서 갈라진 별도 난수 r2 로 만든다.
import random as _keep_rnd


def keep(old, new, name=None):
    def w(r):
        old(r)
        saved = list(_CNT) if "_CNT" in globals() else None          # 정답 번호 고르기 카운터도 예전 그대로 되돌린다
        r2 = _keep_rnd.Random("keep-%s-%r" % (name or new.__name__, r.getstate()[1][:8]))
        it = new(r2)
        if saved is not None:
            _CNT[:] = saved
        return it
    w.__name__ = name or getattr(new, "__name__", "new")
    return w


# ---- 옛 문항(난수 소비용, 12/20 이전 코드 그대로) ----
def _old_q2(r):
    wf = r.random() < 0.6
    ch, a = odd_one(r, TERM_T, TERM_F, wf)
    return dict(type="mc", prompt="자료의 정리에 대한 설명으로 %s 것은?" % ("옳지 않은" if wf else "옳은"), choices=ch, answer=a,
                why="계급: 변량을 나눈 구간, 도수: 계급에 속하는 자료의 수, 상대도수 = (계급의 도수) ÷ (도수의 총합), 상대도수의 총합은 1. 정답: %s" % ch[int(a) - 1],
                topic="용어의 뜻", level="하")


def _old_q11(r):
    while True:
        m, n = r.sample([2, 3, 4, 5], 2)
        p, q = r.sample([1, 2, 3, 4, 5, 6], 2)
        if gcd(m, n) == 1 and gcd(p, q) == 1:
            break
    kind = r.choice(["상대도수", "도수"])
    if kind == "상대도수":
        x, y = p * n, q * m                     # 상대도수의 비 = (p/m) : (q/n)
        pr = "A, B 두 반의 도수의 총합의 비가 %d : %d이고, 어떤 계급의 도수의 비가 %d : %d일 때, 이 계급의 상대도수의 비는?" % (m, n, p, q)
        why = "도수의 총합을 %s, %s, 그 계급의 도수를 %s, %s라 하면 상대도수의 비는 [[%s/%s]] : [[%s/%s]] = " % (kv(m, "a"), kv(n, "a"), kv(p, "b"), kv(q, "b"), kv(p, "b"), kv(m, "a"), kv(q, "b"), kv(n, "a"))
        w = [(p * m, q * n), (p, q), (m, n), (q * m, p * n), (p + m, q + n), (n, m)]
    else:
        x, y = p * m, q * n                     # 도수의 비 = (총합 × 상대도수)
        pr = "A, B 두 반의 도수의 총합의 비가 %d : %d이고, 어떤 계급의 상대도수의 비가 %d : %d일 때, 이 계급의 도수의 비는?" % (m, n, p, q)
        why = "도수의 총합을 %s, %s, 그 계급의 상대도수를 %s, %s라 하면 도수의 비는 (%s × %s) : (%s × %s) = " % (kv(m, "a"), kv(n, "a"), kv(p, "b"), kv(q, "b"), kv(m, "a"), kv(p, "b"), kv(n, "a"), kv(q, "b"))
        w = [(p * n, q * m), (p, q), (m, n), (q * n, p * m), (p + m, q + n), (n, m)]
    g = gcd(x, y); x, y = x // g, y // g
    # 실제 수로 확인
    NA, NB = m * 60, n * 60
    if kind == "상대도수":
        fa, fb = p * 6, q * 6
        assert F(fa, NA) / F(fb, NB) == F(x, y)
    else:
        ra, rb = F(p, 20), F(q, 20)
        assert (NA * ra) / (NB * rb) == F(x, y)
    fmt = lambda t: "%d : %d" % (t[0] // gcd(*t), t[1] // gcd(*t))
    ans = fmt((x, y))
    if x == y:
        return q11(r)
    ch, a = pick(r, ans, [fmt(t) for t in w if fmt(t) != ans])
    return dict(type="mc", prompt=pr, choices=ch, answer=a, why=why + ans + ".", topic="상대도수의 비", level="상")



if __name__ == "__main__":
    run(META, [q1, keep(_old_q2, q2), q3, q4, q5, q6, q7, q8, q9, q10, keep(_old_q11, q11), q12, s13, s14, s15, s16])
