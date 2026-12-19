#!/usr/bin/env python3
"""초4-17 다각형(e34-polygon) ③ 응용·심화 — 학교 시험형 20회분.
범위: 다각형·정다각형의 뜻, 변·꼭짓점, 대각선(뜻·개수·사각형 대각선의 성질), 정다각형의 둘레와 한 각(삼각형으로 나누기), 모양 조각으로 만든 도형·채우기.
대각선 수는 꼭짓점 쌍을 전수 조사로 한 번 더 센다."""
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

META = dict(unit="e34-polygon", tag="초4-17", title="다각형", grade="초4")
NAME = {3: "삼각형", 4: "사각형", 5: "오각형", 6: "육각형", 7: "칠각형", 8: "팔각형", 9: "구각형", 10: "십각형", 11: "십일각형", 12: "십이각형", 15: "십오각형", 18: "십팔각형", 20: "이십각형"}
DEG = lambda v: "%d°" % v
CM = lambda v: "%d cm" % v


def diag(n):
    c = sum(1 for i, j in itertools.combinations(range(n), 2) if (j - i) % n not in (1, n - 1))
    assert c == n * (n - 3) // 2
    return c


def interior(n):
    t = (n - 2) * 180
    assert t % n == 0
    return t // n


def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" '
            'font-family="sans-serif" fill="none" stroke="#000" stroke-width="1.2">%s</svg>') % (w, h, w, h, body)


def ln(a, b, w=1.2, dash=False):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke-width="%s"%s/>' % (a[0], a[1], b[0], b[1], w, ' stroke-dasharray="3 2"' if dash else "")


def tx(p, s, anchor="middle"):
    return '<text x="%.1f" y="%.1f" text-anchor="%s" fill="#000" stroke="none">%s</text>' % (p[0], p[1] + 4, anchor, s)


def pg(pts, w=1.2):
    return '<polygon points="%s" stroke-width="%s"/>' % (" ".join("%.1f,%.1f" % p for p in pts), w)


def reg(n, c, R, rot=None):
    rot = -math.pi / 2 - math.pi / n if rot is None else rot
    return [(c[0] + R * math.cos(rot + 2 * math.pi * k / n), c[1] + R * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def mcx(r, ans, wrong, fmt, step):
    return mc(r, ans, list(wrong) + [ans + step, ans - step, ans + 2 * step, ans - 2 * step, ans + 3 * step], fmt=fmt, lo=0)


# ---------------------------------------------------------------- 선택형
TRUE1 = ["선분으로만 둘러싸인 도형을 다각형이라고 합니다.", "삼각형에는 대각선을 그을 수 없습니다.", "원은 다각형이 아닙니다.",
         "정사각형의 두 대각선은 길이가 같습니다.", "칠각형의 변은 7개입니다.", "대각선은 이웃하지 않는 두 꼭짓점을 이은 선분입니다.",
         "정육각형은 여섯 변의 길이가 모두 같습니다.", "정다각형은 각의 크기가 모두 같습니다."]
FALSE1 = ["네 변의 길이가 같은 사각형은 모두 정사각형입니다.", "사각형의 대각선은 4개입니다.", "오각형의 꼭짓점은 6개입니다.", "원은 다각형입니다.",
          "변의 길이가 모두 같으면 반드시 정다각형입니다.", "삼각형의 대각선은 3개입니다.", "직사각형은 정다각형입니다."]


def q1(r):
    tr = r.sample(TRUE1, 4); fa = r.choice(FALSE1)
    ch = tr + [fa]; r.shuffle(ch)
    return dict(type="mc", prompt="다음 중 옳지 않은 것은?", choices=ch, answer=str(ch.index(fa) + 1), why="옳지 않은 문장: " + fa,
                topic="다각형·정다각형·대각선의 뜻", level="하")


def q2(r):
    n = r.choice([5, 6, 7, 8, 9, 10]); s = r.randint(3, 15)
    ch, an = mcx(r, n * s, [(n - 1) * s, (n + 1) * s, n + s, 4 * s, 2 * n * s], CM, s)
    return dict(type="mc", prompt="한 변의 길이가 %d cm인 정%s의 모든 변의 길이의 합은 몇 cm입니까?" % (s, NAME[n]), choices=ch, answer=an,
                why="정%s은 변 %d개의 길이가 모두 같다: %d × %d = %d cm." % (NAME[n], n, s, n, n * s), topic="정다각형의 둘레", level="하")


def q3(r):
    """(12/20 교차검토) 대각선 수는 직접 그어 셀 수 있는 사각형·오각형·육각형까지만 (공식 n(n−3)/2는 중1)"""
    n = r.choice([4, 5, 6])
    d = diag(n)
    ch, an = mcx(r, d, [n * (n - 3), n - 3, n * (n - 1) // 2, d + n, d - 1], lambda v: "%d개" % v, 1)
    fig = svg(110, 100, pg(reg(n, (55, 52), 40)))
    return dict(type="mc", prompt="그림과 같은 %s에 그을 수 있는 대각선은 모두 몇 개입니까?" % NAME[n], figure=fig, choices=ch, answer=an,
                why="이웃하지 않은 두 꼭짓점을 모두 이어 보면 %d개." % d, topic="대각선 긋기", level="하")


def q4(r):
    n = r.choice([5, 6, 7, 8, 9, 10, 12]); s = r.randint(3, 12)
    L = n * s
    ch, an = mcx(r, s, [L // (n - 1) if L % (n - 1) == 0 else s + 2, L - n, s * 2, (L // (n + 1)) if L % (n + 1) == 0 else s - 2], CM, 1)
    return dict(type="mc", prompt="길이가 %d cm인 철사를 남김없이 모두 사용하여 정%s을 1개 만들었습니다. 이 정%s의 한 변은 몇 cm입니까?" % (L, NAME[n], NAME[n]), choices=ch, answer=an,
                why="변이 %d개: %d ÷ %d = %d cm." % (n, L, n, s), topic="정다각형의 변", level="하")


Q5 = [("꼭짓점이 %d개이고, 변의 길이와 각의 크기가 모두 같은 도형", lambda n: "정" + NAME[n], lambda n: [NAME[n], "정" + NAME[n + 1], "정" + NAME[n - 1], NAME[n + 1], NAME[n - 1]]),
      ("변이 %d개인 다각형", lambda n: NAME[n], lambda n: [NAME[n + 1], NAME[n - 1], NAME[n + 2], "정" + NAME[n], NAME[n - 2] if n > 4 else NAME[n + 3]])]
Q5S = [("네 변의 길이가 모두 같고 네 각이 모두 직각인 사각형", "정사각형", ["직사각형", "마름모", "평행사변형", "사다리꼴"]),
       ("네 변의 길이는 모두 같지만 네 각의 크기가 모두 같지는 않은 사각형", "마름모", ["정사각형", "직사각형", "평행사변형", "사다리꼴"]),
       ("세 변의 길이가 모두 같은 삼각형", "정삼각형", ["이등변삼각형", "직각삼각형", "정사각형", "예각삼각형"]),
       ("네 각이 모두 직각이지만 네 변의 길이가 모두 같지는 않은 사각형", "직사각형", ["정사각형", "마름모", "평행사변형", "사다리꼴"])]


def q5(r):
    """(12/20 교차검토) 대각선 수 역산(중1형) → 다각형·정다각형의 이름 (변·꼭짓점 수, 변의 길이·각의 크기 조건)"""
    if r.random() < 0.35:
        desc, ans, wrong = r.choice(Q5S)
    else:
        n = r.choice([5, 6, 7, 8, 9, 10])
        fmt, fa, fw = r.choice(Q5)
        desc, ans, wrong = fmt % n, fa(n), fw(n)
    opts = [ans] + list(dict.fromkeys(w for w in wrong if w != ans))[:4]
    r.shuffle(opts)
    assert len(set(opts)) == 5
    return dict(type="mc", prompt="%s의 이름은 어느 것입니까?" % desc, choices=opts, answer=str(opts.index(ans) + 1),
                why="%s → %s." % (desc, ans), topic="다각형·정다각형의 이름", level="하")


_USED = {}   # (2라운드) 6·12번에 나온 다각형을 16번이 다시 쓰지 않게(6번 각의 합·12번 한 각이 16번 (2)의 답을 알려 주지 않도록)


Q6T = ["네 변의 길이가 모두 같고 네 각이 모두 직각인 사각형", "세 변의 길이가 모두 같은 삼각형", "여섯 변의 길이가 모두 같고 여섯 각의 크기가 모두 같은 육각형",
       "다섯 변의 길이가 모두 같고 다섯 각의 크기가 모두 같은 오각형", "여덟 변의 길이가 모두 같고 여덟 각의 크기가 모두 같은 팔각형"]
Q6F = ["네 변의 길이가 모두 같은 사각형(마름모)", "네 각이 모두 직각인 사각형(직사각형)", "여섯 변의 길이는 모두 같지만 각의 크기는 다른 육각형",
       "두 변의 길이가 같은 삼각형(이등변삼각형)", "원", "다섯 각의 크기는 모두 같지만 변의 길이는 다른 오각형"]


def q6(r):
    """(12/20 교차검토) 정다각형의 각 계산(중1 내각 공식형) → 정다각형인지 판별하기"""
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    tp, fp = r.sample(Q6T, 3), r.sample(Q6F, 3)
    lines = [(tp if t else fp)[i] for i, t in enumerate(truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    sets = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
    ki = sets.index(key)
    lows, highs = sets[:ki], sets[ki + 1:]
    t = min([x for x in range(5) if len(lows) >= x and len(highs) >= 4 - x], key=lambda x: (_POS_TALLY[x], x))
    opts = sorted([key] + r.sample(lows, t) + r.sample(highs, 4 - t), key=sets.index)
    _POS_TALLY[t] += 1
    return dict(type="mc", prompt="<보기>에서 정다각형을 모두 고른 것은?", box={"title": "보기", "lines": ["%s. %s" % ("ㄱㄴㄷ"[i], l) for i, l in enumerate(lines)]},
                choices=opts, answer=str(opts.index(key) + 1),
                why="정다각형은 변의 길이가 모두 같고 각의 크기도 모두 같은 다각형. → %s" % key, topic="정다각형 판별", level="중")


PROPS = {"정사각형": {"같", "수직", "반"}, "직사각형": {"같", "반"}, "마름모": {"수직", "반"}, "평행사변형": {"반"}}
STXT = {"같": "두 대각선의 길이가 같습니다.", "수직": "두 대각선이 서로 수직으로 만납니다.", "반": "한 대각선이 다른 대각선을 똑같이 둘로 나눕니다."}
SUBS = [("ㄱ",), ("ㄷ",), ("ㄱ", "ㄷ"), ("ㄴ", "ㄷ"), ("ㄱ", "ㄴ", "ㄷ")]


def q7(r):
    for _ in range(100):
        shape = r.choice(list(PROPS))
        keys = ["같", "수직", "반"]; r.shuffle(keys)
        lab = dict(zip("ㄱㄴㄷ", keys))
        true_set = tuple(l for l in "ㄱㄴㄷ" if lab[l] in PROPS[shape])
        subs = [("ㄱ",), ("ㄴ",), ("ㄷ",), ("ㄱ", "ㄴ"), ("ㄱ", "ㄷ"), ("ㄴ", "ㄷ"), ("ㄱ", "ㄴ", "ㄷ")]
        if true_set in subs:
            break
    others = [s for s in subs if s != true_set]
    opts = [true_set] + r.sample(others, 4)
    opts.sort(key=lambda t: (len(t), t))
    ch = [", ".join(t) for t in opts]
    return dict(type="mc", prompt="%s의 두 대각선에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?" % shape,
                box={"title": "보기", "lines": ["%s. %s" % (l, STXT[lab[l]]) for l in "ㄱㄴㄷ"]}, choices=ch, answer=str(opts.index(true_set) + 1),
                why="%s: %s" % (shape, " ".join(STXT[k] for k in ["같", "수직", "반"] if k in PROPS[shape])),
                topic="사각형의 대각선의 성질", level="중")


def tri_shape(k):
    """정삼각형 조각 k개로 만든 도형: (이름, 둘레의 변 수, 그림 꼭짓점들(삼각형 목록))"""
    h = math.sqrt(3) / 2
    up = lambda x, y: [(x, y), (x + 1, y), (x + 0.5, y + h)]
    dn = lambda x, y: [(x + 0.5, y + h), (x + 1.5, y + h), (x + 1, y)]
    if k == 2:
        return "평행사변형", 4, [up(0, 0), dn(0, 0)]
    if k == 3:
        return "사다리꼴", 5, [up(0, 0), dn(0, 0), up(1, 0)]
    if k == 4:
        return "정삼각형", 6, [up(0, 0), dn(0, 0), up(1, 0), up(0.5, h)]
    O = (0.5, h); V = [(0, 0), (1, 0), (1.5, h), (1, 2 * h), (0, 2 * h), (-0.5, h)]
    tris = [[O, V[i], V[(i + 1) % 6]] for i in range(6)]
    return "정육각형", 6, tris


def perim_edges(tris):
    """삼각형들의 바깥 변 수(공유 안 된 변)"""
    key = lambda p: (round(p[0] * 2), round(p[1] / (math.sqrt(3) / 2)))
    cnt = {}
    for t in tris:
        for i in range(3):
            e = frozenset((key(t[i]), key(t[(i + 1) % 3])))
            cnt[e] = cnt.get(e, 0) + 1
    return sum(1 for v in cnt.values() if v == 1)


def q8(r):
    k = r.choice([2, 3, 4, 6]); s = r.randint(3, 12)
    name, e, tris = tri_shape(k)
    assert perim_edges(tris) == e, (k, perim_edges(tris))
    ans = e * s
    xs = [p[0] for t in tris for p in t]; ys = [p[1] for t in tris for p in t]
    sc = 34
    T = lambda p: (12 + (p[0] - min(xs)) * sc, 10 + (max(ys) - p[1]) * sc)
    body = "".join(pg([T(p) for p in t], 1) for t in tris)
    fig = svg(int((max(xs) - min(xs)) * sc + 24), int((max(ys) - min(ys)) * sc + 20), body)
    ch, an = mcx(r, ans, [3 * k * s, (e + 1) * s, (e - 1) * s, 2 * k * s, k * s], CM, s)
    return dict(type="mc", prompt="한 변의 길이가 %d cm인 정삼각형 모양 조각 %d개를 변끼리 꼭 맞게 이어 붙여 그림과 같은 %s을 만들었습니다. 만든 %s의 둘레는 몇 cm입니까?" % (s, k, name, name),
                figure=fig, choices=ch, answer=an, why="둘레는 정삼각형의 변 %d개: %d × %d = %d cm." % (e, e, s, ans), topic="모양 조각으로 만든 다각형", level="중")


def q9(r):
    """(12/20 교차검토) 대각선 총수 공식(중1형) → 사각형의 대각선 성질로 길이·각 구하기"""
    kind = r.choice(["평행사변형", "직사각형", "마름모", "정사각형"])
    if kind == "평행사변형":
        a, b = r.sample(range(3, 13), 2)
        ans = 2 * a + 2 * b
        prompt = "평행사변형 ㄱㄴㄷㄹ에서 두 대각선이 만나는 점을 ㅇ이라 할 때, 선분 ㄱㅇ은 %d cm, 선분 ㄴㅇ은 %d cm입니다. 두 대각선의 길이의 합은 몇 cm입니까?" % (a, b)
        why = "한 대각선이 다른 대각선을 똑같이 둘로 나누므로 ㄱㄷ = %d × 2 = %d cm, ㄴㄹ = %d × 2 = %d cm. 합 %d cm." % (a, 2 * a, b, 2 * b, ans)
        wrong = [a + b, 2 * (a + b) + a, 4 * a, 4 * b, a + b + 2]
        fmt, step = CM, 2
    elif kind == "직사각형":
        D = r.choice(range(8, 31, 2))
        ans = D // 2
        prompt = "직사각형 ㄱㄴㄷㄹ에서 두 대각선이 만나는 점을 ㅇ이라 할 때, 대각선 ㄱㄷ의 길이가 %d cm입니다. 선분 ㄴㅇ은 몇 cm입니까?" % D
        why = "직사각형의 두 대각선은 길이가 같고(ㄴㄹ = %d cm) 서로를 똑같이 둘로 나누므로 ㄴㅇ = %d ÷ 2 = %d cm." % (D, D, ans)
        wrong = [D, D // 4 if D % 4 == 0 else ans + 2, 2 * D, ans + 1, ans - 1]
        fmt, step = CM, 1
    elif kind == "마름모":
        ans = 90
        x = r.randrange(25, 66, 5)
        prompt = "마름모 ㄱㄴㄷㄹ에서 두 대각선이 만나는 점을 ㅇ이라 할 때, 각 ㄴㄱㅇ은 %d°입니다. 각 ㄱㅇㄴ과 각 ㄱㄴㅇ의 크기의 합은 몇 도입니까?" % x
        ans = 90 + (90 - x)
        why = "마름모의 두 대각선은 서로 수직이므로 각 ㄱㅇㄴ = 90°. 삼각형 ㄱㄴㅇ에서 각 ㄱㄴㅇ = 180 − 90 − %d = %d°. 합 %d°." % (x, 90 - x, ans)
        wrong = [90, 180 - x, 90 + x, ans + 10, ans - 10]
        fmt, step = DEG, 5
    else:
        D = r.choice(range(6, 25, 2))
        ans = 2 * D
        prompt = "정사각형 ㄱㄴㄷㄹ에서 두 대각선이 만나는 점을 ㅇ이라 할 때, 선분 ㄱㅇ의 길이는 %d cm입니다. 두 대각선의 길이의 합은 몇 cm입니까?" % (D // 2)
        why = "정사각형의 두 대각선은 길이가 같고 서로를 똑같이 둘로 나누므로 각 대각선은 %d cm. 합 %d cm." % (D, ans)
        wrong = [D, D // 2 * 2 + D // 2, 4 * D, ans + 2, ans - 2]
        fmt, step = CM, 2
    ch, an = mcx(r, ans, wrong, fmt, step)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="사각형의 대각선의 성질 활용", level="상")


def q10(r):
    n, m = r.sample([3, 4, 5, 6], 2); s = r.randint(3, 10)
    ans = (n + m - 2) * s
    # 그림: 정n각형과 정m각형이 한 변을 공유
    P = (60.0, 70.0); Q = (90.0, 70.0)        # (2라운드) 인쇄 2쪽 넘침 방지: 변 40px → 30px
    def poly_on(P, Q, k, up):
        pts = [P, Q]; th = math.atan2(Q[1] - P[1], Q[0] - P[0])
        for _ in range(k - 2):
            th += (-1 if up else 1) * 2 * math.pi / k
            last = pts[-1]
            pts.append((last[0] + 30 * math.cos(th), last[1] + 30 * math.sin(th)))
        return pts
    A = poly_on(P, Q, n, True); B = poly_on(Q, P, m, True)
    allp = A + B
    mx, my = min(p[0] for p in allp), min(p[1] for p in allp)
    sh = lambda pts: [(p[0] - mx + 10, p[1] - my + 10) for p in pts]
    W = max(p[0] for p in allp) - mx + 20; H = max(p[1] for p in allp) - my + 20
    fig = svg(int(W), int(H), pg(sh(A)) + pg(sh(B)))
    ch, an = mcx(r, ans, [(n + m) * s, (n + m - 1) * s, (n + m - 4) * s, n * m * s], CM, s)
    return dict(type="mc", prompt="한 변의 길이가 %d cm인 정%s과 정%s을 그림과 같이 한 변끼리 꼭 맞게 이어 붙였습니다. 만든 도형의 둘레는 몇 cm입니까?" % (s, NAME[n], NAME[m]),
                figure=fig, choices=ch, answer=an, why="변 %d + %d개 중 붙인 변 2개를 빼면 %d개: %d × %d = %d cm." % (n, m, n + m - 2, n + m - 2, s, ans),
                topic="정다각형을 이어 붙인 도형", level="상")


SHAPES4 = ["사다리꼴", "평행사변형", "마름모", "직사각형", "정사각형"]
PROPS4 = {"사다리꼴": set(), "평행사변형": {"반"}, "마름모": {"수직", "반"}, "직사각형": {"같", "반"}, "정사각형": {"같", "수직", "반"}}
CONDS = [("같",), ("수직",), ("같", "수직"), ("같", "반"), ("수직", "반")]


def q11(r):
    """(12/20 현행) 대각선 수 역산(중1형) → 사각형의 대각선 성질 비교(사다리꼴·평행사변형·마름모·직사각형·정사각형)"""
    for _ in range(200):
        cond = r.choice(CONDS)
        order = SHAPES4[:]
        r.shuffle(order)
        lab = dict(zip("ㄱㄴㄷㄹㅁ", order))
        good = tuple(l for l in "ㄱㄴㄷㄹㅁ" if set(cond) <= PROPS4[lab[l]])
        if 1 <= len(good) <= 3:
            break
    assert good and all(set(cond) <= PROPS4[lab[l]] for l in good)
    # 그럴듯한 오답: 하나 빠뜨림 / 하나 더 넣음 / 조건 하나만 본 것
    cands = []
    others = [l for l in "ㄱㄴㄷㄹㅁ" if l not in good]
    for l in others:
        cands.append(tuple(sorted(good + (l,), key="ㄱㄴㄷㄹㅁ".index)))
    if len(good) > 1:
        for l in good:
            cands.append(tuple(x for x in good if x != l))
    for c1 in cond:
        cands.append(tuple(l for l in "ㄱㄴㄷㄹㅁ" if c1 in PROPS4[lab[l]]))
    cands = [c for c in dict.fromkeys(cands) if c and c != good]
    while len(cands) < 4:
        k = r.randint(1, 3)
        c = tuple(sorted(r.sample("ㄱㄴㄷㄹㅁ", k), key="ㄱㄴㄷㄹㅁ".index))
        if c != good and c not in cands:
            cands.append(c)
    wrong = r.sample(cands, 4)
    opts = sorted(wrong + [good], key=lambda t: (len(t), ["ㄱㄴㄷㄹㅁ".index(x) for x in t]))
    t = opts.index(good)
    # 정답 자리 고르게: 지금까지 덜 나온 자리에 오도록 오답 묶음을 다시 고른다(가능할 때만)
    want = min(range(5), key=lambda k: (_POS_TALLY[k], k))
    for _ in range(30):
        if t == want:
            break
        w2 = r.sample(cands, 4)
        o2 = sorted(w2 + [good], key=lambda t_: (len(t_), ["ㄱㄴㄷㄹㅁ".index(x) for x in t_]))
        if o2.index(good) == want:
            opts, t = o2, want
    _POS_TALLY[t] += 1
    ch = [", ".join(o) for o in opts]
    assert len(set(ch)) == 5 and ch.count(", ".join(good)) == 1
    MID = {"같": "두 대각선의 길이가 같고", "수직": "두 대각선이 서로 수직으로 만나고", "반": "한 대각선이 다른 대각선을 똑같이 둘로 나누고"}
    END = {"같": "두 대각선의 길이가 항상 같은", "수직": "두 대각선이 항상 서로 수직으로 만나는", "반": "한 대각선이 다른 대각선을 항상 똑같이 둘로 나누는"}
    if len(cond) == 1:
        phrase = END[cond[0]]
    else:
        phrase = "항상 " + MID[cond[0]] + ", " + END[cond[1]].replace("항상 ", "")
    prompt = "<보기>의 사각형 중에서 %s 사각형을 모두 고른 것은?" % phrase
    return dict(type="mc", prompt=prompt,
                box={"title": "보기", "lines": ["  ".join("%s. %s" % (l, lab[l]) for l in "ㄱㄴㄷㄹㅁ")]}, choices=ch, answer=str(t + 1),
                why="평행사변형: 한 대각선이 다른 대각선을 똑같이 둘로 나눔. 마름모: + 서로 수직. 직사각형: + 길이가 같음. 정사각형: 모두. 사다리꼴: 항상 성립하는 것은 없음. → %s" % ", ".join(
                    "%s(%s)" % (l, lab[l]) for l in good),
                topic="사각형의 대각선의 성질 비교", level="상")


def q12(r):
    """(12/20 교차검토) 정다각형 한 각(중1 내각 공식형) → 한 꼭짓점에서 대각선을 직접 그어 삼각형으로 나누기"""
    n = r.choice([5, 6, 7])
    c = (62, 52)
    pts = reg(n, c, 42)
    nd, nt = n - 3, n - 2
    # 검산: 한 꼭짓점에서 이웃하지 않은 꼭짓점 수 = 대각선 수, 삼각형 수 = 대각선 수 + 1
    assert sum(1 for j in range(n) if (j - 0) % n not in (0, 1, n - 1)) == nd and nt == nd + 1
    ask = r.choice(["tri", "sum"])
    body = pg(pts) + '<circle cx="%.1f" cy="%.1f" r="2.4" fill="#000"/>' % pts[0] + tx((pts[0][0], pts[0][1] - 9), "ㄱ")
    fig = svg(124, 110, body)
    if ask == "tri":
        ans = nt
        prompt = "그림의 %s의 꼭짓점 ㄱ에서 그을 수 있는 대각선을 모두 그으면 %s은 삼각형 몇 개로 나누어집니까?" % (NAME[n], NAME[n])
        wrong = [nd, n, n - 1, nt + 2, n + 1]
        why = "꼭짓점 ㄱ에서 대각선 %d개를 그으면 삼각형 %d개." % (nd, nt)
    else:
        ans = nd + nt
        prompt = "그림의 %s의 꼭짓점 ㄱ에서 그을 수 있는 대각선을 모두 그었습니다. 그은 대각선의 수와 나누어진 삼각형의 수의 합은 몇 개입니까?" % NAME[n]
        wrong = [2 * nd, 2 * nt, n + nd, nd + nt + 1, n]
        why = "대각선 %d개, 삼각형 %d개. 합 %d개." % (nd, nt, ans)
    ch, an = mcx(r, ans, wrong, lambda v: "%d개" % v, 1)
    return dict(type="mc", prompt=prompt, figure=fig, choices=ch, answer=an, why=why, topic="대각선으로 나누기", level="상")


# ---------------------------------------------------------------- 서답·서술
# ---------------------------------------------------------------- 모양 조각 채우기 (삼각형 격자 위에서 전수 조사)
# 칸: (i, j, 0) 위로 뾰족한 삼각형 = 꼭짓점 (i,j),(i+1,j),(i,j+1) / (i, j, 1) 아래로 뾰족한 삼각형 = (i+1,j),(i+1,j+1),(i,j+1)   (기저 a=(1,0), b=(1/2,√3/2))
def _verts(c):
    i, j, d = c
    return frozenset([(i, j), (i + 1, j), (i, j + 1)]) if d == 0 else frozenset([(i + 1, j), (i + 1, j + 1), (i, j + 1)])


def _cell(vs):
    vs = sorted(vs)
    xs = [v[0] for v in vs]; ys = [v[1] for v in vs]
    i, j = min(xs), min(ys)
    if _verts((i, j, 0)) == frozenset(vs):
        return (i, j, 0)
    i2, j2 = min(xs) - 1 if False else None, None
    for c in ((min(xs) - 1, min(ys), 1), (min(xs), min(ys), 1)):
        if _verts(c) == frozenset(vs):
            return c
    raise ValueError(vs)


def _rot(v):        # 60° 회전: x·a + y·b → x·b + y·(b − a)
    return (-v[1], v[0] + v[1])


def _refl(v):
    return (v[1], v[0])


PIECE = {"삼각형": [(0, 0, 0)], "마름모": [(0, 0, 0), (0, 0, 1)], "사다리꼴": [(0, 0, 0), (0, 0, 1), (1, 0, 0)],
         "육각형": [(1, 1, 0), (0, 1, 0), (1, 0, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1)]}
PIECE_FULL = {"삼각형": "정삼각형", "마름모": "마름모", "사다리꼴": "사다리꼴", "육각형": "정육각형"}


def _orients(cells):
    out = set()
    V = [list(_verts(c)) for c in cells]
    for refl in (False, True):
        cur = [[_refl(v) if refl else v for v in t] for t in V]
        for _ in range(6):
            cur = [[_rot(v) for v in t] for t in cur]
            cs = [_cell(t) for t in cur]
            mi, mj = min(c[0] for c in cs), min(c[1] for c in cs)
            out.add(frozenset((c[0] - mi, c[1] - mj, c[2]) for c in cs))
    return out


ORIENTS = {k: _orients(v) for k, v in PIECE.items()}


def region(kind):
    if kind[0] == "tri":
        k = kind[1]
        return {(i, j, 0) for i in range(k) for j in range(k) if i + j <= k - 1} | {(i, j, 1) for i in range(k) for j in range(k) if i + j <= k - 2}
    if kind[0] == "par":
        m, n = kind[1], kind[2]
        return {(i, j, d) for i in range(m) for j in range(n) for d in (0, 1)}
    if kind[0] == "trap":           # 큰 정삼각형(한 변 k)에서 위쪽 정삼각형(한 변 k − h)을 뗀 사다리꼴
        k, h = kind[1], kind[2]
        return {c for c in region(("tri", k)) if c[1] < h}
    if kind[0] == "hex":
        k = kind[1]
        C = (k, k)
        dist = lambda v: max(abs(v[0] - C[0]), abs(v[1] - C[1]), abs(v[0] - C[0] + v[1] - C[1]))
        return {(i, j, d) for i in range(2 * k + 1) for j in range(2 * k + 1) for d in (0, 1) if all(dist(v) <= k for v in _verts((i, j, d)))}
    raise ValueError(kind)


REGION_NAME = {("tri", 2): "한 변이 2칸인 정삼각형", ("tri", 3): "한 변이 3칸인 정삼각형", ("hex", 1): "정육각형", ("hex", 2): "한 변이 2칸인 정육각형",
               ("par", 2, 2): "평행사변형", ("par", 3, 2): "평행사변형", ("par", 2, 3): "평행사변형", ("par", 4, 2): "평행사변형", ("trap", 3, 2): "사다리꼴", ("trap", 4, 2): "사다리꼴"}


def tile_minmax(cells, pieces):
    """cells 를 pieces 조각으로 빈틈없이 겹치지 않게 채울 때 (최소 개수, 최대 개수). 못 채우면 None"""
    cells = sorted(cells)
    idx = {c: k for k, c in enumerate(cells)}
    places = [[] for _ in cells]
    for pn in pieces:
        for o in ORIENTS[pn]:
            for base in cells:
                for anchor in o:
                    if anchor[2] != base[2]:
                        continue
                    di, dj = base[0] - anchor[0], base[1] - anchor[1]
                    pl = [(c[0] + di, c[1] + dj, c[2]) for c in o]
                    if all(c in idx for c in pl):
                        m = 0
                        for c in pl:
                            m |= 1 << idx[c]
                        low = min(idx[c] for c in pl)
                        places[low].append(m)
    for L in places:
        L[:] = list(dict.fromkeys(L))
    full = (1 << len(cells)) - 1
    memo = {}

    def go(mask):
        if mask == full:
            return (0, 0)
        if mask in memo:
            return memo[mask]
        k = 0
        while mask >> k & 1:
            k += 1
        best = None
        for m in places[k]:
            if m & mask:
                continue
            sub_ = go(mask | m)
            if sub_ is None:
                continue
            cand = (sub_[0] + 1, sub_[1] + 1)
            best = cand if best is None else (min(best[0], cand[0]), max(best[1], cand[1]))
        memo[mask] = best
        return best
    return go(0)


SQ3 = math.sqrt(3) / 2


def _xy(v, sc, ox, oy):
    return (ox + (v[0] + 0.5 * v[1]) * sc, oy - v[1] * SQ3 * sc)


def tiles_fig(cells, pieces, sc=11):
    """왼쪽: 채울 도형(점선은 작은 정삼각형 칸), 오른쪽: 쓸 수 있는 조각(같은 크기로 그림) — 이름은 한 줄에 맞춘다"""
    allv = [v for c in cells for v in _verts(c)]
    minx = min(v[0] + 0.5 * v[1] for v in allv); maxx = max(v[0] + 0.5 * v[1] for v in allv)
    maxy = max(v[1] for v in allv)
    ox, oy = 6 - minx * sc, 6 + maxy * SQ3 * sc

    def edges_of(cs):
        es = {}
        for c in cs:
            vv = sorted(_verts(c))
            for e in ((vv[0], vv[1]), (vv[1], vv[2]), (vv[0], vv[2])):
                e = tuple(sorted(e)); es[e] = es.get(e, 0) + 1
        return es
    body = ""
    for (u, v), k in edges_of(cells).items():
        body += ln(_xy(u, sc, ox, oy), _xy(v, sc, ox, oy), w=1.4 if k == 1 else 0.5, dash=(k != 1))
    H0 = maxy * SQ3 * sc + 12
    x = 6 + (maxx - minx) * sc + 16
    ph = max(max(v[1] for c in PIECE[pn] for v in _verts(c)) for pn in pieces) * SQ3 * sc
    base = 6 + ph                 # 조각 밑변 높이를 맞춤
    for pn in pieces:
        cs = PIECE[pn]
        vs = [v for c in cs for v in _verts(c)]
        pminx = min(v[0] + 0.5 * v[1] for v in vs); pmaxx = max(v[0] + 0.5 * v[1] for v in vs)
        w = (pmaxx - pminx) * sc
        lw = max(w, len(PIECE_FULL[pn]) * 11)
        px = x + (lw - w) / 2 - pminx * sc
        for (u, v), k in edges_of(cs).items():
            if k == 1:
                body += ln(_xy(u, sc, px, base), _xy(v, sc, px, base), w=1.2)
        body += tx((x + lw / 2, base + 10), PIECE_FULL[pn])
        x += lw + 8
    H = int(max(H0, base + 20))
    return svg(int(x), H, body)


S13_CASES = [(("hex", 1), ["삼각형", "마름모", "사다리꼴"]), (("tri", 3), ["삼각형", "마름모", "사다리꼴"]), (("tri", 3), ["마름모", "사다리꼴", "삼각형"]),
             (("par", 2, 2), ["삼각형", "사다리꼴"]), (("par", 3, 2), ["마름모", "사다리꼴"]), (("trap", 4, 2), ["삼각형", "마름모", "사다리꼴"]),
             (("trap", 4, 2), ["마름모", "사다리꼴"]), (("hex", 2), ["삼각형", "마름모", "사다리꼴", "육각형"]), (("hex", 2), ["마름모", "사다리꼴", "육각형"]),
             (("trap", 3, 2), ["삼각형", "마름모"]), (("par", 2, 3), ["삼각형", "사다리꼴", "육각형"])]


def s13(r):
    """(12/20 현행) 대각선 수 역산(중1형) → 모양 조각으로 도형 채우기: 가장 적게 / 가장 많이 쓸 때 조각 수"""
    while True:
        reg, pcs = r.choice(S13_CASES)
        cells = region(reg)
        mm = tile_minmax(cells, pcs)
        ask = r.choice(["적게", "많이"])
        if ask == "많이" and "삼각형" in pcs:      # 정삼각형 조각이 있으면 '가장 많이' = 칸 수 그대로라 뻔함 → 적게만
            ask = "적게"
        if mm is not None and mm[0] != mm[1]:
            break
    pcs = sorted(pcs, key=["삼각형", "마름모", "사다리꼴", "육각형"].index)
    ans = mm[0] if ask == "적게" else mm[1]
    names = ", ".join(PIECE_FULL[p] for p in pcs)
    rn = REGION_NAME[reg]
    prompt = "오른쪽 조각으로 왼쪽 %s을 빈틈없이 채울 때, 조각을 가장 %s 쓰면 몇 개입니까? (같은 조각을 여러 번 써도 되고, 안 쓰는 조각이 있어도 됩니다.)" % (rn, ask)
    area = {"삼각형": 1, "마름모": 2, "사다리꼴": 3, "육각형": 6}
    why = "작은 정삼각형 칸 %d개. 조각의 칸 수: %s. 가장 %s 쓰면 %d개(전수 조사로 확인)." % (len(cells), ", ".join("%s %d칸" % (PIECE_FULL[p], area[p]) for p in pcs), ask, ans)
    return dict(type="short", prompt=prompt, figure=tiles_fig(cells, pcs), answer=str(ans), accept=["%d개" % ans], unit="개", why=why,
                topic="모양 조각으로 도형 채우기", level="중")


TRIPLES = [(6, 8, 10), (12, 16, 20), (10, 24, 26), (18, 24, 30), (16, 30, 34), (24, 32, 40), (30, 40, 50), (20, 48, 52)]


def s14(r):
    """직사각형의 두 대각선: 길이가 같고 서로를 똑같이 둘로 나눈다 → 삼각형의 세 변의 길이의 합"""
    a, b, D = r.choice(TRIPLES)                  # 세로 a, 가로 b, 대각선 D (그림도 이 비율로 그린다)
    if r.random() < 0.5:
        a, b = b, a
    assert a * a + b * b == D * D and D % 2 == 0
    use_bottom = r.random() < 0.5
    side, tri, sname = (b, "ㅇㄴㄷ", "ㄴㄷ") if use_bottom else (a, "ㅇㄱㄴ", "ㄱㄴ")
    ans = D + side
    sc = min(130 / b, 54 / a)                    # (2라운드) 그림 높이 84 → 70, (12/20) 13번에 그림이 생겨 → 54
    W, H = b * sc, a * sc
    x0, y0 = 22, 16
    A, B, C_, D_ = (x0, y0), (x0, y0 + H), (x0 + W, y0 + H), (x0 + W, y0)
    O = (x0 + W / 2, y0 + H / 2)
    body = pg([A, B, C_, D_]) + ln(A, C_) + ln(B, D_)
    body += tx((A[0] - 9, A[1] - 6), "ㄱ") + tx((B[0] - 9, B[1] + 7), "ㄴ") + tx((C_[0] + 9, C_[1] + 7), "ㄷ") + tx((D_[0] + 9, D_[1] - 6), "ㄹ") + tx((O[0], O[1] - 11) if W >= H else (O[0] + 8, O[1] + 1), "ㅇ")   # 세로로 긴 그림은 ㅇ을 오른쪽에(대각선과 겹침 방지)
    fig = svg(int(W + 44), int(H + 34), body)
    prompt = ("직사각형 ㄱㄴㄷㄹ에서 두 대각선이 만나는 점을 ㅇ이라고 합니다. 대각선 ㄱㄷ의 길이가 %d cm이고 변 %s의 길이가 %d cm일 때, 삼각형 %s의 세 변의 길이의 합은 몇 cm인지 구하시오. (풀이 과정을 쓰시오.)"
              % (D, sname, side, tri))
    model = ("직사각형의 두 대각선은 길이가 같으므로 대각선 ㄴㄹ도 %d cm. 한 대각선이 다른 대각선을 똑같이 둘로 나누므로 점 ㅇ에서 네 꼭짓점까지의 길이는 모두 %d ÷ 2 = %d cm. "
             "삼각형 %s의 세 변의 길이의 합은 %d + %d + %d = %d cm.") % (D, D, D // 2, tri, D // 2, D // 2, side, ans)
    return dict(type="essay", prompt=prompt, figure=fig, answer="%d cm" % ans, h=20, model=model,
                keyPoints=["두 대각선의 길이가 같다(ㄴㄹ = %d cm)" % D, "점 ㅇ에서 꼭짓점까지 %d cm" % (D // 2), "합 %d cm" % ans],
                rubric=[{"text": "직사각형의 두 대각선의 길이가 같음을 이용함(대각선 ㄴㄹ = %d cm)" % D, "points": 2},
                        {"text": "대각선이 서로를 똑같이 둘로 나눔을 이용하여 ㅇ에서 꼭짓점까지의 길이 %d cm를 구함" % (D // 2), "points": 3},
                        {"text": "세 변의 길이의 합 %d cm" % ans, "points": 3}],
                topic="직사각형의 대각선의 성질", level="중상")


def s15(r):
    while True:
        n, m = r.sample([3, 4, 5, 6, 8, 9, 10, 12], 2)
        P = r.choice(range(60, 241, 1))
        if P % n == 0 and P % m == 0 and P // n != P // m:
            break
    a, b = P // n, P // m
    prompt = ("길이가 %d cm인 철사를 남김없이 모두 사용하여 정%s을 1개 만들었습니다. 이 정%s을 다시 펴서, 같은 철사를 남김없이 모두 사용하여 정%s을 1개 만들었습니다. "
              "다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 정%s의 한 변은 몇 cm입니까?\n(2) 정%s의 한 변은 정%s의 한 변보다 몇 cm 더 깁니까?") % (
        P, NAME[n], NAME[n], NAME[m], NAME[n], NAME[n] if a > b else NAME[m], NAME[m] if a > b else NAME[n])
    big, small = max(a, b), min(a, b)
    model = "(1) 정%s은 변이 %d개: %d ÷ %d = %d cm. (2) 정%s의 한 변은 %d ÷ %d = %d cm. 차: %d − %d = %d cm." % (NAME[n], n, P, n, a, NAME[m], P, m, b, big, small, big - small)
    return dict(type="essay", prompt=prompt, answer="(1) %d cm (2) %d cm" % (a, big - small), h=36, model=model,
                keyPoints=["(1) %d cm" % a, "정%s의 한 변 %d cm" % (NAME[m], b), "(2) %d cm" % (big - small)],
                rubric=[{"text": "둘레를 변의 수(%d개)로 나누는 식을 세움" % n, "points": 2}, {"text": "(1) %d cm" % a, "points": 3},
                        {"text": "정%s의 한 변 %d cm를 구함" % (NAME[m], b), "points": 3}, {"text": "(2) %d cm" % (big - small), "points": 2}],
                topic="정다각형의 둘레와 한 변", level="상")


S16_REG = [("hex", 1), ("hex", 2), ("par", 2, 2), ("par", 3, 2), ("par", 2, 3), ("par", 4, 2)]


def region_fig(cells, sc=18):
    allv = [v for c in cells for v in _verts(c)]
    minx = min(v[0] + 0.5 * v[1] for v in allv); maxx = max(v[0] + 0.5 * v[1] for v in allv); maxy = max(v[1] for v in allv)
    ox, oy = 8 - minx * sc, 8 + maxy * SQ3 * sc
    es = {}
    for c in cells:
        vv = sorted(_verts(c))
        for e in ((vv[0], vv[1]), (vv[1], vv[2]), (vv[0], vv[2])):
            e = tuple(sorted(e)); es[e] = es.get(e, 0) + 1
    body = "".join(ln(_xy(u, sc, ox, oy), _xy(v, sc, ox, oy), w=1.4 if k == 1 else 0.6) for (u, v), k in es.items())
    return svg(int((maxx - minx) * sc + 16), int(maxy * SQ3 * sc + 16), body), sum(1 for k in es.values() if k == 1)


def s16(r):
    """(12/20 교차검토) 대각선 수 역산·정다각형 한 각(중1형) → 정삼각형 조각으로 만든 도형의 둘레와 마름모 조각으로 다시 채우기"""
    reg_ = r.choice(S16_REG)
    cells = region(reg_)
    s_ = r.randint(2, 9)
    fig, nb = region_fig(cells)
    mm = tile_minmax(cells, ["마름모"])
    assert mm is not None and mm[0] == mm[1] == len(cells) // 2
    k = len(cells)
    per = nb * s_
    nm = REGION_NAME[reg_].replace("한 변이 2칸인 ", "")
    prompt = ("한 변의 길이가 %d cm인 정삼각형 조각 %d개를 변끼리 꼭 맞게 이어 붙여 그림과 같은 %s을 만들었습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 만든 %s의 둘레는 몇 cm입니까?\n(2) 같은 크기의 %s을 정삼각형 조각 2개를 붙인 마름모 조각으로만 빈틈없이 채우려면 마름모 조각은 몇 개 필요합니까?") % (s_, k, nm, nm, nm)
    model = ("(1) 바깥 둘레에 있는 정삼각형의 변은 %d개이므로 둘레는 %d × %d = %d cm. (2) 정삼각형 조각이 %d개이고 마름모 조각 1개는 정삼각형 2개만큼이므로 %d ÷ 2 = %d개 (그림처럼 실제로 채울 수 있음)."
             % (nb, s_, nb, per, k, k, k // 2))
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) %d cm (2) %d개" % (per, k // 2), h=40, model=model,
                keyPoints=["바깥 변 %d개" % nb, "(1) %d cm" % per, "정삼각형 %d개 = 마름모 1개당 2개" % k, "(2) %d개" % (k // 2)],
                rubric=[{"text": "둘레에 있는 정삼각형의 변이 %d개임을 셈" % nb, "points": 4}, {"text": "(1) %d cm" % per, "points": 3},
                        {"text": "마름모 조각 1개 = 정삼각형 조각 2개임을 이용함" % (), "points": 4}, {"text": "(2) %d개" % (k // 2), "points": 3}],
                topic="모양 조각으로 만든 도형의 둘레와 채우기", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
