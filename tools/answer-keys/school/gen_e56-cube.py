#!/usr/bin/env python3
"""초6-12 「공간과 입체」(e56-cube) ③ 응용·심화 — 학교 시험형 20회분 (2층 초등팀, 2026-12-22 새 소단원).
범위(2022 개정 초6-2): 쌓기나무로 쌓은 모양과 위·앞·옆에서 본 모양, 쌓기나무의 개수, 위에서 본 모양에 수 쓰기, 층별로 나타낸 모양, 정육면체 모양 만들기.
그림은 높이 표(뒤→앞 줄, 왼→오른 칸)로 그리고, 정답은 같은 높이 표를 3차원 칸 집합으로 바꿔 전수 계산한다(e_el_lib).
· 겨냥 그림은 '윗면이 모두 보이고, 위에서 본 모양과 함께 보면 높이가 하나로 정해지는' 모양만 쓴다(같은 그림이 되는 다른 높이 표가 없는지 전수 검사).
· 위·앞·옆 모양으로 개수를 묻는 문항은 조건에 맞는 높이 표를 모두 찾아(solve_views) 답이 하나인지, 가장 많을 때·적을 때를 확인한다.
· '옆'은 오른쪽 옆(그림에 ◀ 옆 표시). 옆에서 본 모양 고르기에서는 좌우를 뒤집은 모양을 오답으로 넣지 않는다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from e56_util import jo, ess, ess2, svg, txt
from e_el_lib import (mc2, make_even, GA, cubes, total, front, side, layer, layer_counts, rand_hm, rand_iso_hm, solve_views, iso_g, top_fig_g, iso_top_fig,
                      top_nums_fig, views_fig, view_panel, top_panel, row_fig, nums_left, cand_views, near_lists, cols_cells, grid_g, shade_g)

META = dict(unit="e56-cube", tag="초6-12", title="공간과 입체", grade="초6")
NUMS = "쌓기나무로 쌓은 모양을 위에서 본 모양에 수를 쓴 것입니다. "


def fp_of(hm):
    return frozenset((i, j) for i, row in enumerate(hm) for j, h in enumerate(row) if h)


def dims(r):
    return r.choice([(2, 3), (3, 2), (3, 3), (3, 3), (2, 2)])


def hm_for(r, iso=False, **kw):
    R, Cn = dims(r)
    kw.setdefault("kmin", 3 if R * Cn == 4 else 4)
    return (rand_iso_hm if iso else rand_hm)(r, R=R, Cn=Cn, **kw)


def q1(r):
    hm = hm_for(r, iso=True)
    ans = total(hm)
    seen = sum(1 for row in hm for h in row if h)
    ch, an = mc2(r, ans, [ans - 1, ans + 1, ans + 2, ans - 2, seen], fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="쌓기나무로 쌓은 모양과 위에서 본 모양입니다. 똑같은 모양으로 쌓는 데 필요한 쌓기나무는 몇 개입니까?", figure=iso_top_fig(hm, s=13), choices=ch, answer=an,
                why="위에서 본 모양의 각 자리에 쌓인 개수: %s → 모두 %d개." % (" / ".join(" ".join(str(h) if h else "·" for h in row) for row in hm), ans), topic="쌓기나무의 개수", level="하")


def q2(r):
    hm = hm_for(r)
    ans = total(hm)
    ch, an = mc2(r, ans, [ans - 1, ans + 1, len(fp_of(hm)), ans + 2, ans - 2], fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt=NUMS + "쌓기나무는 모두 몇 개입니까?", figure=top_nums_fig(hm), choices=ch, answer=an,
                why="각 자리의 수를 모두 더한다: %s = %d." % (" + ".join(str(h) for row in hm for h in row if h), ans), topic="위에서 본 모양에 수 쓰기", level="하")


def layers_fig(hm, s=13):
    R, Cn = len(hm), len(hm[0])
    lc = layer_counts(hm)
    b = ""; x = 6
    for k in range(1, len(lc) + 1):
        b += shade_g(fp_of(hm), layer(hm, k), x, 4, s) + txt(x + Cn * s / 2, 4 + R * s + 13, "%d층" % k)   # 자리 전체 위에 그 층 자리만 색칠(자리가 어긋나 보이지 않게)
        x += Cn * s + 24
    return svg(int(x - 24 + 8), R * s + 22, b)


def q3(r):
    while True:
        hm = hm_for(r, need3=True)
        if len(layer(hm, 3)) >= 1 and len(layer(hm, 2)) > len(layer(hm, 3)):
            break
    lc = layer_counts(hm)
    ans = sum(lc)
    assert ans == total(hm) and all(layer(hm, k + 1) <= layer(hm, k) for k in range(1, len(lc)))
    ch, an = mc2(r, ans, [ans - 1, ans + 1, lc[0] * len(lc), ans + 2, ans - 2], fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="쌓기나무로 쌓은 모양을 층별로 나타낸 것입니다. 색칠한 칸이 쌓기나무가 놓인 자리일 때, 쌓기나무는 모두 몇 개입니까?", figure=layers_fig(hm), choices=ch, answer=an,
                why="층별 개수: %s → %d개." % (" + ".join(map(str, lc)), ans), topic="층별로 나타낸 모양", level="하")


def view_cands(r, hm, kind):
    """앞(또는 옆)에서 본 모양 정답 + 오답 4개 (높이 목록). 옆은 좌우 뒤집은 모양을 오답에서 뺀다."""
    good = front(hm) if kind == "앞" else side(hm)
    other = side(hm) if kind == "앞" else front(hm)
    only = [h for h in (hm[-1] if kind == "앞" else [row[-1] for row in reversed(hm)])]   # 맨 앞줄(오른쪽 칸)만 본 실수
    avoid = [good] + ([good[::-1]] if kind == "옆" else [])
    pool = []
    for c in [other, good[::-1] if kind == "앞" else None, only if all(only) else None] + near_lists(r, good, avoid=avoid):
        if c and c not in avoid and c not in pool and all(c):
            pool.append(c)
    assert len(pool) >= 4
    cands = [good] + pool[:4]
    r.shuffle(cands)
    return good, cands, str(cands.index(good) + 1)


def q4(r):
    while True:
        hm = hm_for(r)
        if len(set(front(hm))) >= 2:
            break
    good, cands, an = view_cands(r, hm, "앞")
    g, w, h = nums_left(hm)
    return dict(type="mc", prompt=NUMS + "앞에서 본 모양은?", figure=row_fig(g, w, h, cand_views(cands)), choices=list(GA), answer=an,
                why="앞에서 보면 세로줄마다 가장 큰 수만큼 보인다: 왼쪽부터 %s층." % ", ".join(map(str, good)), topic="앞에서 본 모양", level="중하")


def q5(r):
    while True:
        hm = hm_for(r)
        k = r.choice([2, 2, 3])
        if 1 <= len(layer(hm, k)) and len({len(layer(hm, 1)), len(layer(hm, 2)), len(layer(hm, 3))}) == 3:
            break
    ans = len(layer(hm, k))
    assert ans == sum(1 for row in hm for h in row if h >= k)
    exact = sum(1 for row in hm for h in row if h == k)
    ch, an = mc2(r, ans, [exact, len(layer(hm, 1)), ans + 1, ans - 1, ans + 2], fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt=NUMS + "%d층에 놓인 쌓기나무는 몇 개입니까?" % k, figure=top_nums_fig(hm), choices=ch, answer=an,
                why="%d 이상인 수가 쓰인 자리에 %d층 쌓기나무가 있다 → %d개." % (k, k, ans), topic="층별 쌓기나무의 수", level="중하")


def q6(r):
    kind = r.choice(["앞", "옆"])
    while True:
        hm = hm_for(r, iso=True)
        v = front(hm) if kind == "앞" else side(hm)
        if len(set(v)) >= 2:
            break
    good, cands, an = view_cands(r, hm, kind)
    s = 12
    g, (w, h) = iso_g(hm, s, 30, 16)
    b = g + txt(30 + w / 2, 11, "위 ▼") + txt(8, 16 + h + 9, "앞 ↗", "start") + txt(30 + w + 22, 16 + h + 9, "↖ 옆", "end")
    X = 30 + w + 46
    tg, tw, th = top_fig_g(hm, X, 22, 14, False)
    b += tg + txt(X + len(hm[0]) * 7, 15, "위에서 본 모양")
    top_h = max(16 + h + 13, 22 + th + 4)
    # 아래 줄: 가~마
    cs = 11; x = 10; y0 = top_h + 6
    for k, hs in enumerate(cands):
        cells, H, Wd = cols_cells(hs)
        b += grid_g(cells, H, Wd, x, y0 + (3 - H) * cs, cs) + txt(x + Wd * cs / 2, y0 + 3 * cs + 12, GA[k])
        x += 3 * cs + 16
    fig = svg(int(max(X + tw + 40, x)), int(y0 + 3 * cs + 16), b)
    return dict(type="mc", prompt="쌓기나무로 쌓은 모양과 위에서 본 모양입니다. %s에서 본 모양은?" % kind, figure=fig, choices=list(GA), answer=an,
                why="%s에서 보면 각 줄에서 가장 높은 층만큼 보인다: 왼쪽부터 %s층." % (kind, ", ".join(map(str, good))), topic="%s에서 본 모양" % kind, level="중")


def q7(r):
    while True:
        hm = hm_for(r)
        if len(set(side(hm))) >= 2 and len(hm) >= 2:
            break
    good, cands, an = view_cands(r, hm, "옆")
    g, w, h = nums_left(hm)
    return dict(type="mc", prompt=NUMS + "옆에서 본 모양은?", figure=row_fig(g, w, h, cand_views(cands)), choices=list(GA), answer=an,
                why="옆(오른쪽)에서 보면 왼쪽에 앞줄이 보이고, 가로줄마다 가장 큰 수만큼 보인다: 왼쪽부터 %s층." % ", ".join(map(str, good)), topic="옆에서 본 모양", level="중")


def q8(r):
    while True:
        hm = hm_for(r, kmin=5)
        R, Cn = len(hm), len(hm[0])
        fp = fp_of(hm)
        good = layer(hm, 2)
        exact = frozenset((i, j) for (i, j) in fp if hm[i][j] == 2)
        pool = [c for c in [exact, layer(hm, 3), frozenset(fp - good), frozenset((i, j) for (i, j) in fp if hm[i][j] == 1)] if c and c != good and c != fp]
        extra = [frozenset(c) for n in range(1, len(fp)) for c in itertools.combinations(sorted(fp), n) if abs(n - len(good)) <= 1 and frozenset(c) != good]
        r.shuffle(extra)
        for c in extra:
            if c not in pool:
                pool.append(c)
        pool = list(dict.fromkeys(pool))
        if 2 <= len(good) < len(fp) and len(pool) >= 4:
            break
    cands = [good] + pool[:4]
    r.shuffle(cands)
    assert len(set(cands)) == 5
    g, w, h = nums_left(hm)
    fig = row_fig(g, w, h, [(c, R, Cn) for c in cands], shade=fp)
    return dict(type="mc", prompt=NUMS + "2층에 쌓기나무가 놓인 자리를 색칠하여 나타낸 것은?", figure=fig, choices=list(GA), answer=str(cands.index(good) + 1),
                why="2 이상인 수가 쓰인 자리에 2층 쌓기나무가 있다(3이 쓰인 자리도 포함).", topic="층별로 나타낸 모양", level="중")


def q9(r):
    hmax = r.choice([2, 3, 3, 4])
    while True:
        R, Cn = (2, 2) if hmax == 2 else dims(r)
        hm = [list(row) for row in rand_hm(r, R=R, Cn=Cn, kmin=3 if R * Cn == 4 else 4, hmax=3)]
        if hmax == 2:
            hm = [[min(h, 2) for h in row] for row in hm]
        if hmax == 4:
            i, j = r.choice(sorted(fp_of(hm))); hm[i][j] = 4
        H = max(max(row) for row in hm)
        if H == hmax:
            break
    n = max(len(hm), len(hm[0]), H)
    ans = n ** 3 - total(hm)
    # 검산: n×n×n 칸 가운데 비어 있는 칸을 직접 센다
    C = cubes(hm)
    assert ans == sum(1 for i in range(n) for j in range(n) for z in range(n) if (i, j, z) not in C) and all(max(c) < n for c in C)
    ch, an = mc2(r, ans, [len(hm) * len(hm[0]) * H - total(hm), (n + 1) ** 3 - total(hm), n ** 3, ans + 1, ans - 1, ans + 2], fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt=NUMS + "여기에 쌓기나무를 더 쌓아 가장 작은 정육면체 모양을 만들려고 합니다. 더 필요한 쌓기나무는 몇 개입니까?", figure=top_nums_fig(hm), choices=ch, answer=an,
                why="가장 작은 정육면체는 한 모서리에 %d개 → %d개. 지금 %d개이므로 %d − %d = %d." % (n, n ** 3, total(hm), n ** 3, total(hm), ans), topic="정육면체 모양 만들기", level="중상")


def three(r, want):
    """위·앞·옆 모양 문제용: want(해 목록) 조건을 만족하는 높이 표와 모든 해."""
    while True:
        hm = hm_for(r)
        R, Cn = len(hm), len(hm[0])
        sols = solve_views(fp_of(hm), front(hm), side(hm), R, Cn)
        assert tuple(tuple(row) for row in hm) in sols
        if want(sols):
            # 검산: 가장 많을 때는 각 자리에 min(앞, 옆) 을 쌓은 모양
            sd = side(hm)
            mx = sum(min(front(hm)[j], sd[R - 1 - i]) for (i, j) in fp_of(hm))
            assert mx == max(total(s) for s in sols)
            return hm, sols


def three_fig(hm):
    return views_fig([top_panel("위", hm), view_panel("앞", front(hm)), view_panel("옆", side(hm))])


def q10(r):
    hm, sols = three(r, lambda s: len(s) == 1)
    ans = total(hm)
    ch, an = mc2(r, ans, [ans - 1, ans + 1, sum(front(hm)) + sum(side(hm)), ans + 2, ans - 2], fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="쌓기나무로 쌓은 모양을 위, 앞, 옆에서 본 모양입니다. 똑같은 모양으로 쌓는 데 필요한 쌓기나무는 몇 개입니까?", figure=three_fig(hm), choices=ch, answer=an,
                why="위에서 본 모양의 각 자리에 수를 쓰면 %s (하나로 정해진다) → %d개." % (" / ".join(" ".join(str(h) if h else "·" for h in row) for row in hm), ans), topic="위·앞·옆에서 본 모양과 개수", level="중상")


def q11(r):
    while True:
        hm = hm_for(r)
        R, Cn = len(hm), len(hm[0])
        fp = sorted(fp_of(hm))
        (ui, uj) = r.choice(fp)
        f, sd = front(hm), side(hm)
        H = max(f)
        vals = []
        for v in range(1, 4):
            t = [list(row) for row in hm]; t[ui][uj] = v
            if front(t) == f and side(t) == sd:
                vals.append(v)
        if len(vals) >= 2:
            break
    assert hm[ui][uj] in vals and vals == list(range(1, len(vals) + 1)) and vals[-1] == min(f[uj], sd[R - 1 - ui])
    ans = sum(vals)
    g, w, h = nums_left(hm, {(ui, uj): "㉠"})
    s = 12; x = w + 30
    cf, Hf, Wf = cols_cells(f); cs_, Hs, Ws = cols_cells(sd)
    Hm = max(Hf, Hs, R + 1) * s
    b = g + grid_g(cf, Hf, Wf, x, 4 + Hm - Hf * s, s) + txt(x + Wf * s / 2, 4 + Hm + 13, "앞")
    x2 = x + Wf * s + 26
    b += grid_g(cs_, Hs, Ws, x2, 4 + Hm - Hs * s, s) + txt(x2 + Ws * s / 2, 4 + Hm + 13, "옆")
    fig = svg(int(x2 + Ws * s + 10), int(max(h + 6, Hm + 22)), b)
    ch, an = mc2(r, ans, [vals[-1], len(vals), ans + 1, ans - 1, ans + 2, 6, 3, 1], lo=0)
    return dict(type="mc", prompt=NUMS + "이 모양을 앞과 옆에서 본 모양이 다음과 같을 때, ㉠에 들어갈 수 있는 수를 모두 더하면 얼마입니까?", figure=fig, choices=ch, answer=an,
                why="㉠에는 %s 들어갈 수 있다(%d보다 크면 앞이나 옆에서 본 모양이 달라진다) → 합 %d." % (jo(", ".join(map(str, vals)), "이", "가"), vals[-1], ans), topic="위·앞·옆에서 본 모양", level="상")


def q12(r):
    hm, sols = three(r, lambda s: len(s) >= 3 and max(map(total, s)) - min(map(total, s)) >= 2)
    tots = sorted(set(total(s) for s in sols))
    ask = r.choice(["가장 많을 때", "가장 적을 때"])
    ans = tots[-1] if ask == "가장 많을 때" else tots[0]
    ch, an = mc2(r, ans, [tots[0], tots[-1], total(hm), ans + 1, ans - 1, ans + 2, ans - 2], fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="쌓기나무로 쌓은 모양을 위, 앞, 옆에서 본 모양입니다. 쌓기나무가 %s의 개수는?" % ask, figure=three_fig(hm), choices=ch, answer=an,
                why="조건에 맞게 쌓는 방법을 모두 따져 보면 가장 적을 때 %d개, 가장 많을 때 %d개." % (tots[0], tots[-1]), topic="쌓기나무가 가장 많을 때·적을 때", level="상")


def s13(r):
    while True:
        hm = hm_for(r)
        fp = sorted(fp_of(hm))
        (ui, uj) = r.choice(fp)
        if hm[ui][uj] >= 2:
            break
    N = total(hm)
    ans = sum(front(hm))
    known = N - hm[ui][uj]
    assert ans == len({(j, z) for (i, j, z) in cubes(hm)})
    return dict(type="short", prompt="쌓기나무 %d개로 쌓은 모양을 위에서 본 모양에 수를 쓴 것입니다. 이 모양을 앞에서 본 모양을 그리면 정사각형은 모두 몇 개입니까?" % N,
                figure=top_nums_fig(hm, {(ui, uj): "㉠"}), answer=str(ans), accept=["%d개" % ans], unit="개",
                why="㉠ = %d − %d = %d. 앞에서 본 모양은 왼쪽부터 %s층 → %d개." % (N, known, hm[ui][uj], ", ".join(map(str, front(hm))), ans), topic="쌓기나무의 개수와 앞에서 본 모양", level="중상")


def s14(r):
    while True:
        hm = hm_for(r)
        if sum(front(hm)) != sum(side(hm)):
            break
    f, sd = front(hm), side(hm)
    it = ess(NUMS + "앞에서 본 모양과 옆에서 본 모양을 각각 그릴 때, 정사각형은 각각 몇 개씩 그려야 하는지 구하시오.",
             "앞 %d개, 옆 %d개" % (sum(f), sum(sd)),
             "앞에서 보면 세로줄마다 가장 큰 수만큼 보이므로 왼쪽부터 %s층 → %s = %d(개). 옆에서 보면 가로줄마다 가장 큰 수만큼 보이므로 %s층 → %s = %d(개)." % (
                 ", ".join(map(str, f)), " + ".join(map(str, f)), sum(f), ", ".join(map(str, sd)), " + ".join(map(str, sd)), sum(sd)),
             [("앞·옆에서 보면 각 줄에서 가장 큰 수만큼 보인다는 것을 이용", 2), ("앞에서 본 모양 %d개" % sum(f), 3), ("옆에서 본 모양 %d개" % sum(sd), 3)],
             h=30, topic="앞·옆에서 본 모양", level="중상")
    it["figure"] = top_nums_fig(hm, s=16)
    return it


def s15(r):
    while True:
        hm = hm_for(r, iso=True)
        if len(hm) == 3 or len(hm[0]) == 3 or max(max(row) for row in hm) == 3:
            break
    t = total(hm)
    n = max(len(hm), len(hm[0]), max(max(row) for row in hm))
    assert n == 3
    need = 27 - t
    it = ess2("쌓기나무로 쌓은 모양과 위에서 본 모양입니다. 다음 물음에 답하시오.", "쌓은 쌓기나무는 모두 몇 개인지 구하시오.",
              "이 모양에 쌓기나무를 더 쌓아 가장 작은 정육면체 모양을 만들려면 쌓기나무가 몇 개 더 필요한지 구하시오.",
              "(1) %d개 (2) %d개" % (t, need),
              "(1) 위에서 본 모양의 각 자리에 쌓인 개수를 쓰면 %s이므로 모두 %d개. (2) 가장 작은 정육면체는 한 모서리에 3개씩 → 3 × 3 × 3 = 27(개). 27 − %d = %d(개)." % (
                  " / ".join(" ".join(str(h) if h else "·" for h in row) for row in hm), t, t, need),
              [("(1) 각 자리에 쌓인 개수를 세어 더함", 2), ("(1) %d개" % t, 3), ("(2) 가장 작은 정육면체 27개", 2), ("(2) 더 필요한 개수 %d개" % need, 3)],
              h=50, topic="쌓기나무의 개수와 정육면체", level="상")
    it["figure"] = iso_top_fig(hm, s=12)
    return it


def s16(r):
    hm, sols = three(r, lambda s: len(s) >= 2 and max(map(total, s)) > min(map(total, s)))
    R = len(hm)
    f, sd = front(hm), side(hm)
    tots = sorted(set(total(s) for s in sols))
    mxs = [s for s in sols if total(s) == tots[-1]]
    assert len(mxs) == 1
    mx = mxs[0]
    assert all(mx[i][j] == min(f[j], sd[R - 1 - i]) for (i, j) in fp_of(hm))
    show = lambda m: " / ".join(" ".join(str(h) if h else "·" for h in row) for row in m)
    mn = min(sols, key=total)
    it = ess2("쌓기나무로 쌓은 모양을 위, 앞, 옆에서 본 모양입니다. 다음 물음에 답하시오.", "쌓기나무가 가장 많을 때의 개수를 구하시오.", "쌓기나무가 가장 적을 때의 개수를 구하시오.",
              "(1) %d개 (2) %d개" % (tots[-1], tots[0]),
              "(1) 위에서 본 모양의 각 자리에는 앞에서 본 높이와 옆에서 본 높이 중 작은 수까지 쌓을 수 있다. 가장 많이 쌓으면 (뒷줄부터) %s → %d개. "
              "(2) 앞과 옆에서 본 모양이 그대로 보이도록 꼭 필요한 자리만 높게 쌓고 나머지는 1개씩 쌓으면, 예를 들어 %s → %d개." % (show(mx), tots[-1], show(mn), tots[0]),
              [("(1) 각 자리에 쌓을 수 있는 가장 큰 수를 찾음(앞·옆 높이 중 작은 수)", 3), ("(1) 가장 많을 때 %d개" % tots[-1], 4),
               ("(2) 앞·옆 모양을 지키면서 나머지 자리는 1개씩만 쌓는다는 생각", 3), ("(2) 가장 적을 때 %d개" % tots[0], 4)],
              h=60, topic="쌓기나무가 가장 많을 때·적을 때", level="최상")
    it["figure"] = three_fig(hm)
    return it


if __name__ == "__main__":
    even, _pos = make_even()
    run(META, [even(f) for f in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]])
    print("  정답 번호 분포 ①~⑤:", _pos)
