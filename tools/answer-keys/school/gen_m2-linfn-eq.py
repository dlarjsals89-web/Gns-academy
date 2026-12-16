#!/usr/bin/env python3
"""중2-06 일차함수와 일차방정식(의 관계) — ③ 응용·심화 학교 시험형 20회분 생성기 (2층 문제 검수팀 E, 새로 만듦).
범위: 일차방정식 ax + by + c = 0의 그래프(기울기·절편), 좌표축에 평행한 직선 x = p, y = q, 연립방정식의 해와 두 그래프의 교점,
해의 개수와 두 직선의 위치 관계(평행·일치), 직선으로 둘러싸인 도형의 넓이, 실생활 활용. 모든 정답은 Fraction 으로 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

META = dict(unit="m2-linfn-eq", tag="중2-06", title="일차함수와 일차방정식", grade="중2")
M = "−"


def jo(t, a, b):
    """수·식 뒤 조사: 끝 숫자의 받침에 따라 a(이/을/은/과) 또는 b(가/를/는/와)"""
    import re as _re
    t = str(t).rstrip(")").replace("]]", "")
    m_ = _re.search(r"(\d+)/\d+$", t)          # 분수는 분자를 읽는다(3/2 → 이분의 삼 → 을)  [U 2라운드]
    return a if (m_.group(1) if m_ else t)[-1] in "013678" else b


def nz(r, lo, hi, ex=()):
    while True:
        v = r.randint(lo, hi)
        if v != 0 and v not in ex:
            return v


def expr(terms):
    """[(계수, 문자)] → '2x − 3y + 6' (계수 0은 건너뛰고 ±1은 숨긴다)"""
    out = ""
    for c, v in terms:
        c = F(c)
        if c == 0:
            continue
        mag = "" if (abs(c) == 1 and v) else fs(abs(c))
        if not out:
            out = (M if c < 0 else "") + mag + v
        else:
            out += (" %s " % M if c < 0 else " + ") + mag + v
    return out or "0"


def gen(a, b, c):
    """ax + by + c = 0"""
    return expr([(a, "x"), (b, "y"), (c, "")]) + " = 0"


def std(a, b, c):
    """ax + by = c"""
    return expr([(a, "x"), (b, "y")]) + " = " + fs(c).replace("-", M)


def yfx(m, k):
    return "y = " + expr([(m, "x"), (k, "")])


def num(x):
    """문장 속 수: 음수는 −"""
    return fs(x).replace("-", M)


def pl(t):
    """풀이·정답표용: [[3/2]]x → (3/2)x, [[3/2]] → 3/2"""
    import re
    t = re.sub(r"\[\[([^\[\]]+?)/([^\[\]]+?)\]\](?=[a-z])", r"(\1/\2)", t)
    return t.replace("[[", "").replace("]]", "")


def pn(x):
    """풀이·정답표용 수: 분수는 a/b, 음수는 −  [U 2라운드]"""
    return plain(x).replace("-", M)


def sb(x):
    """뺄셈 식 속 수: 음수만 괄호  [U 2라운드]"""
    return num(x) if x >= 0 else "(%s)" % num(x)


def pt(x, y):
    return "(%s, %s)" % (num(x), num(y))


def meet(l1, l2):
    """a1x + b1y = c1, a2x + b2y = c2 의 교점 (없으면 None)"""
    (a1, b1, c1), (a2, b2, c2) = l1, l2
    d = a1 * b2 - a2 * b1
    if d == 0:
        return None
    return F(c1 * b2 - c2 * b1, d), F(a1 * c2 - a2 * c1, d)


def quads(m, k):
    """y = mx + k 가 지나는 사분면"""
    m, k = F(m), F(k)
    xs = [F(10 ** 6), F(-10 ** 6), F(1, 10 ** 6), F(-1, 10 ** 6)]
    if m != 0:
        x0 = -k / m
        xs += [x0 + F(1, 10 ** 6), x0 - F(1, 10 ** 6)]
    out = set()
    for x in xs:
        y = m * x + k
        if x > 0 and y > 0: out.add(1)
        if x < 0 and y > 0: out.add(2)
        if x < 0 and y < 0: out.add(3)
        if x > 0 and y < 0: out.add(4)
    return out


def plane_svg(xr, yr, lines=(), pts=(), ticks=(), unit=22, names=()):
    """lines: [(a, b, c)] (ax + by = c). pts: [(x, y, 점선 여부)]. ticks: [('x'|'y', 값, 글자, 반대쪽 여부)]. names: [(x, y, 글자)]"""
    xr, yr = (F(xr[0]), F(xr[1])), (F(yr[0]), F(yr[1]))
    s, pad = unit, 14
    X = lambda x: pad + float(F(x) - xr[0]) * s
    Y = lambda y: pad + float(yr[1] - F(y)) * s
    W, H = X(xr[1]) + pad, Y(yr[0]) + pad
    t = ['<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1"/>' % (X(xr[0]), Y(0), X(xr[1]) + 6, Y(0)),
         '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1"/>' % (X(0), Y(yr[0]), X(0), Y(yr[1]) - 6),
         '<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#000"/>' % (X(xr[1]) + 8, Y(0), X(xr[1]) + 2, Y(0) - 3, X(xr[1]) + 2, Y(0) + 3),
         '<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#000"/>' % (X(0), Y(yr[1]) - 8, X(0) - 3, Y(yr[1]) - 2, X(0) + 3, Y(yr[1]) - 2),
         '<text x="%.1f" y="%.1f" font-size="11" font-style="italic">x</text>' % (X(xr[1]) + 2, Y(0) + 13),
         '<text x="%.1f" y="%.1f" font-size="11" font-style="italic">y</text>' % (X(0) + 5, Y(yr[1]) - 2),
         '<text x="%.1f" y="%.1f" font-size="11" font-style="italic">O</text>' % (X(0) - 11, Y(0) + 12)]
    for a, b, c in lines:
        ends = []
        if b != 0:
            for xx in xr:
                yy = F(c - a * xx, b)
                if yr[0] <= yy <= yr[1]:
                    ends.append((xx, yy))
        if a != 0:
            for yy in yr:
                xx = F(c - b * yy, a)
                if xr[0] <= xx <= xr[1]:
                    ends.append((xx, yy))
        ends = sorted(set(ends))
        if len(ends) >= 2:
            t.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1.4"/>' % (X(ends[0][0]), Y(ends[0][1]), X(ends[-1][0]), Y(ends[-1][1])))
    for x, y, dash in pts:
        if dash:
            t.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="0.7" stroke-dasharray="3,2"/>' % (X(x), Y(y), X(x), Y(0)))
            t.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="0.7" stroke-dasharray="3,2"/>' % (X(x), Y(y), X(0), Y(y)))
        t.append('<circle cx="%.1f" cy="%.1f" r="2.4" fill="#000"/>' % (X(x), Y(y)))
    for tk in ticks:
        ax, v, lab = tk[:3]
        flip = len(tk) > 3 and tk[3]
        dx, dy = tk[4] if len(tk) > 4 else (0, 0)          # 직선이 글자를 지나가지 않게 옆으로 비켜 쓴다
        if ax == "x":
            t.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle" data-tick="x">%s</text>' % (X(v) + dx, Y(0) + (-5 if flip else 13) + dy, lab.replace("-", M)))
        else:
            t.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="%s" data-tick="y">%s</text>' % (X(0) + (5 if flip else -4) + dx, Y(v) + 4 + dy, "start" if flip else "end", lab.replace("-", M)))
    for x, y, lab in names:
        t.append('<text x="%.1f" y="%.1f" font-size="11" font-style="italic" text-anchor="middle" data-name="1">%s</text>' % (X(x), Y(y) + 4, lab))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (W + 8, H, W + 8, H, "".join(t))


# ======================================================================
# 정답 번호 고르게 (E팀, 2026-12-15) — 이 파일의 모든 선택형이 여기 mc / mcs / pick_sets 를 거친다.
# common.mc 는 정답보다 작은(큰) 오답 후보가 모자라면 정답을 가운데로 당겨 ②·③에 몰린다.
# 여기서는 20회 × 12문항 동안 번호별 사용 횟수(_CNT)를 세어, 덜 쓴 번호에 정답이 오게 오답을 고른다.
# 오답은 출제자가 준 후보(실수 유형)를 먼저 쓰고, 한쪽이 모자랄 때만 '정답 ± 같은 간격' 값을 보탠다(0·음수·범위 밖 값은 보태지 않는다).
import common as _cm
_CNT = [0] * 5


def _least(r, feas, cost=None):
    cost = cost or {}
    best = min(_CNT[t] + cost.get(t, 0) for t in feas)
    return r.choice([t for t in feas if _CNT[t] + cost.get(t, 0) == best])


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    isnum = isinstance(ans, (int, F)) and not isinstance(ans, bool)
    wrong = list(wrong)
    if keep_order or not isnum:
        ch, a = _cm.mc(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
        _CNT[int(a) - 1] += 1
        return ch, a
    if (fmt is not None and isinstance(ans, int) and len(wrong) == 4 and all(isinstance(w, int) for w in wrong)
            and set(wrong) | {ans} == set(range(5)) and not all(str(k) in str(fmt(k)) for k in range(5))):
        # 보기 번호(0~4)를 넘긴 경우(문장 보기): 정답 자리를 덜 쓴 번호로
        t = _least(r, range(5))
        rest = list(wrong); r.shuffle(rest)
        order = rest[:t] + [ans] + rest[t:]
        shown = [fmt(k) for k in order]
        assert len(set(shown)) == 5
        _CNT[t] += 1
        return shown, str(t + 1)
    A = F(ans)
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    given = []
    for w in wrong:
        if isinstance(w, (int, F)) and not isinstance(w, bool) and F(w) != A and ok(F(w)) and F(w) not in given:
            given.append(F(w))
    neg_ok = A <= 0 or any(g <= 0 for g in given)
    if A.denominator > 1:
        step = F(1, A.denominator)
    else:
        a = abs(A)
        step = F(1 if a < 30 else 2 if a < 60 else 5 if a < 200 else 10 if a < 1000 else 50)
        gaps = [abs(g - A) for g in given if g.denominator == 1]
        if gaps and min(gaps) > step and a >= 30:
            step = min(gaps) if min(gaps) <= a / 4 else step
    fills = []
    for k in range(1, 40):
        for c in (A - k * step, A + k * step):
            if c not in given and c not in fills and ok(c) and (neg_ok or c > 0):
                fills.append(c)
    sg, lg = [g for g in given if g < A], [g for g in given if g > A]
    sf = sorted([f for f in fills if f < A], key=lambda v: A - v)
    lf = sorted([f for f in fills if f > A], key=lambda v: v - A)
    feas, cost = [], {}
    for t in range(5):
        if t <= len(sg) + len(sf) and 4 - t <= len(lg) + len(lf):
            feas.append(t)
            cost[t] = 1.5 * (max(0, t - len(sg)) + max(0, 4 - t - len(lg)))
    assert feas, ("보기를 만들 수 없음", ans, wrong)
    t = _least(r, feas, cost)
    chosen = (sg + sf)[:t] + (lg + lf)[:4 - t]
    chosen = [int(c) if (isinstance(ans, int) and c.denominator == 1) else c for c in chosen]
    ch, a = _cm.mc(r, ans, chosen, fmt=fmt, lo=lo, hi=hi)
    assert int(a) - 1 == t, (ans, chosen, a, t)
    _CNT[t] += 1
    return ch, a


def mcs(r, ans, wrong):
    """문자열 보기 5개: 정답 자리를 덜 쓴 번호로, 오답은 섞는다."""
    opts = [w for w in dict.fromkeys(wrong) if w != ans][:4]
    assert len(opts) == 4, (ans, wrong)
    t = _least(r, range(5))
    r.shuffle(opts)
    order = opts[:t] + [ans] + opts[t:]
    _CNT[t] += 1
    return order, str(t + 1)


def pick_sets(r, key, SETS):
    """<보기> 고르기: SETS 순서(ㄱ, ㄴ, …)를 지키면서 정답 key 가 덜 쓴 번호에 오게 나머지 4개를 고른다."""
    i = SETS.index(key)
    before, after = SETS[:i], SETS[i + 1:]
    feas = [t for t in range(5) if t <= len(before) and 4 - t <= len(after)]
    t = _least(r, feas)
    opts = sorted(r.sample(before, t) + [key] + r.sample(after, 4 - t), key=SETS.index)
    _CNT[t] += 1
    return opts, str(t + 1)
# ======================================================================


def tk_x(p, slope):
    """x절편 눈금: 직선은 절편 아래에서 기울기 > 0 이면 왼쪽으로, < 0 이면 오른쪽으로 지나간다 → 반대쪽에 쓴다"""
    return ("x", p, str(p), False, (9 if slope > 0 else -9, 0))


def tk_y(q, slope):
    """y절편 눈금(축 왼쪽): 기울기 > 0 이면 직선이 왼쪽 아래로 → 글자를 위로, < 0 이면 아래로"""
    return ("y", q, str(q), False, (0, -7 if slope > 0 else 7))


def clip_ends(line, xr, yr):
    a, b, c = line
    ends = []
    if b != 0:
        for xx in xr:
            yy = F(c - a * xx, b)
            if yr[0] <= yy <= yr[1]:
                ends.append((F(xx), yy))
    if a != 0:
        for yy in yr:
            xx = F(c - b * yy, a)
            if xr[0] <= xx <= xr[1]:
                ends.append((xx, F(yy)))
    return sorted(set(ends))


def line_name(line, other, xr, yr, lab):
    """직선 이름(l, m) 자리: 축·다른 직선에서 먼 쪽 끝 근처, 직선 옆으로 살짝 비켜서"""
    a, b, c = line
    ends = clip_ends(line, xr, yr)
    E1, E2 = ends[0], ends[-1]
    best = None
    for E, O in ((E1, E2), (E2, E1)):
        dxv, dyv = float(O[0] - E[0]), float(O[1] - E[1]); n = (dxv * dxv + dyv * dyv) ** 0.5
        px, py = float(E[0]) + dxv / n * 0.7, float(E[1]) + dyv / n * 0.7        # 끝에서 0.7칸 안쪽
        for sgn in (1, -1):
            qx, qy = px + sgn * (-dyv / n) * 0.55, py + sgn * (dxv / n) * 0.55   # 직선에서 수직으로 0.55칸
            oa, ob, oc = other
            d_other = abs(oa * qx + ob * qy - oc) / (oa * oa + ob * ob) ** 0.5
            score = min(abs(qx), abs(qy), d_other)
            inside = float(xr[0]) + 0.2 <= qx <= float(xr[1]) - 0.2 and float(yr[0]) + 0.2 <= qy <= float(yr[1]) - 0.4
            score = score if inside else score - 100
            if best is None or score > best[0]:
                best = (score, qx, qy)
    return (F(best[1]).limit_denominator(100), F(best[2]).limit_denominator(100), lab)


def fmc(r, ans, wrong, **kw):
    return mc(r, F(ans), [F(w) for w in wrong], **kw)


# ------------------------------------------------------------------ 1~4 (하)
def q1(r):
    while True:
        a, b, c = nz(r, -5, 6), nz(r, -5, 6), nz(r, -12, 12)
        m, k, xi = F(-a, b), F(-c, b), F(-c, a)
        if gcd(gcd(abs(a), abs(b)), abs(c)) == 1 and a > 0 and abs(b) != 1 and k.denominator <= 3 and xi.denominator <= 3:
            break
    kind = r.choice(["기울기+y절편", "x절편+y절편", "기울기×y절편"])
    if kind == "기울기+y절편":
        ans = m + k; txt = "기울기를 a, y절편을 b라 할 때, a + b의 값은?"; wrong = [-m + k, m - k, m + xi, F(a, b) + k, -ans, ans + 1]
    elif kind == "x절편+y절편":
        ans = xi + k; txt = "x절편을 a, y절편을 b라 할 때, a + b의 값은?"; wrong = [-xi + k, xi - k, m + k, -ans, ans + 1, xi + F(c, b)]
    else:
        ans = m * k; txt = "기울기를 a, y절편을 b라 할 때, ab의 값은?"; wrong = [-ans, m + k, m * xi, ans + 1, F(a, b) * F(c, b) + 1, m * F(c, b) if m * F(c, b) != ans else ans - 1]
    ch, a_ = fmc(r, ans, wrong)
    return dict(type="mc", prompt="일차방정식 %s의 그래프의 %s" % (gen(a, b, c), txt), choices=ch, answer=a_,
                why="y에 대하여 풀면 %s. 기울기 %s, y절편 %s, x절편 %s." % (pl(yfx(m, k)), pn(m), pn(k), pn(xi)), topic="일차방정식의 그래프", level="하")


def q2(r):
    while True:
        a, b = nz(r, -4, 5), nz(r, -4, 5)
        p, q = nz(r, -5, 5), nz(r, -5, 5)
        c = a * p + b * q
        if abs(c) <= 20 and c != 0 and abs(a) != abs(b):
            break
    if r.random() < 0.5:
        ans = q; prompt = "일차방정식 %s의 그래프가 점 (%s, k)를 지날 때, k의 값은?" % (std(a, b, c), num(p))
        wrong = [-q, F(c + a * p, b), F(c - b * p, a), q + 1, q - 1, p]
        why = "x = %s, y = k를 대입하면 %s, k = %s." % (num(p), std(0, b, c - a * p).replace("y", "k"), num(q))
    else:
        ans = p; prompt = "일차방정식 %s의 그래프가 점 (k, %s)%s 지날 때, k의 값은?" % (std(a, b, c), num(q), jo(q, "을", "를"))
        wrong = [-p, F(c + b * q, a), F(c - a * q, b), p + 1, p - 1, q]
        why = "x = k, y = %s%s 대입하면 %s, k = %s." % (num(q), jo(q, "을", "를"), std(a, 0, c - b * q).replace("x", "k"), num(p))
    ch, a_ = fmc(r, ans, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a_, why=why, topic="그래프 위의 점", level="하")


def q3(r):
    p, q = nz(r, -6, 6), nz(r, -6, 6)
    while abs(q) == abs(p):
        q = nz(r, -6, 6)
    kind = r.choice(["y축평행", "x축평행", "x축수직", "y축수직", "두점세로", "두점가로"])
    if kind in ("y축평행", "x축수직"):
        prompt = "점 (%s, %s)%s 지나고 %s 직선의 방정식은?" % (num(p), num(q), jo(q, "을", "를"), "y축에 평행한" if kind == "y축평행" else "x축에 수직인"); ans = "x = %s" % num(p)
        why = "y축에 평행한(x축에 수직인) 직선 위의 점은 x좌표가 모두 같다: %s." % ans
    elif kind in ("x축평행", "y축수직"):
        prompt = "점 (%s, %s)%s 지나고 %s 직선의 방정식은?" % (num(p), num(q), jo(q, "을", "를"), "x축에 평행한" if kind == "x축평행" else "y축에 수직인"); ans = "y = %s" % num(q)
        why = "x축에 평행한(y축에 수직인) 직선 위의 점은 y좌표가 모두 같다: %s." % ans
    elif kind == "두점세로":
        q2_ = nz(r, -6, 6, ex=(q,)); prompt = "두 점 (%s, %s), (%s, %s)%s 지나는 직선의 방정식은?" % (num(p), num(q), num(p), num(q2_), jo(q2_, "을", "를")); ans = "x = %s" % num(p)
        why = "두 점의 x좌표가 같으므로 y축에 평행한 직선 %s." % ans
    else:
        p2 = nz(r, -6, 6, ex=(p,)); prompt = "두 점 (%s, %s), (%s, %s)%s 지나는 직선의 방정식은?" % (num(p), num(q), num(p2), num(q), jo(q, "을", "를")); ans = "y = %s" % num(q)
        why = "두 점의 y좌표가 같으므로 x축에 평행한 직선 %s." % ans
    cand = ["x = %s" % num(p), "y = %s" % num(q), "x = %s" % num(q), "y = %s" % num(p), "x = %s" % num(-p), "y = %s" % num(-q), "y = %sx" % num(F(q, p))]
    ch, a_ = mcs(r, ans, cand)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a_, why=why, topic="좌표축에 평행한 직선", level="하")


def q4(r):
    while True:
        a, b, c = nz(r, -4, 5), nz(r, -4, 5), nz(r, -12, 12)
        m, k, xi = F(-a, b), F(-c, b), F(-c, a)
        if a > 0 and gcd(gcd(a, abs(b)), abs(c)) == 1 and k.denominator == 1 and xi.denominator <= 2 and m.denominator <= 3:
            break
    Q = quads(m, k)
    miss = (set([1, 2, 3, 4]) - Q).pop()

    def st(kind, truth):
        if kind == 0:
            return "기울기는 %s이다." % num(m if truth else -m)
        if kind == 1:
            return "x절편은 %s이다." % num(xi if truth else -xi)
        if kind == 2:
            return "y절편은 %s이다." % num(k if truth else (-k if r.random() < 0.5 else F(-c, a) if F(-c, a) != k else k + 1))
        if kind == 3:
            return "제%d사분면을 지나지 않는다." % (miss if truth else r.choice(sorted(Q)))
        if kind == 4:
            px = r.choice([x for x in range(-4, 5) if x != 0 and (m * x + k).denominator == 1] or [0]); py = m * px + k
            return "점 (%s, %s)%s 지난다." % (num(px), num(py if truth else py + r.choice([1, -1])), jo(py if truth else 0, "을", "를")) if True else ""
        if kind == 5:
            k2 = k + r.choice([1, 2, -1, -3])
            return "일차함수 %s의 그래프와 평행하다." % yfx(m if truth else -m, k2)
        d = m.denominator * r.choice([1, 2]); ch_ = m * d
        return "x의 값이 %d만큼 증가할 때, y의 값은 %s만큼 %s한다." % (d, num(abs(ch_)), ("증가" if ch_ > 0 else "감소") if truth else ("감소" if ch_ > 0 else "증가"))
    kinds = r.sample(range(7), 5)
    bad = r.randrange(5)
    lines = []
    for i, kd in enumerate(kinds):
        s_ = st(kd, i != bad)
        if kd == 4:   # 조사 다시 맞춤
            import re
            mm = re.match(r"점 \((.+), (.+)\)[을를] 지난다\.", s_); s_ = "점 (%s, %s)%s 지난다." % (mm.group(1), mm.group(2), jo(mm.group(2), "을", "를"))
        lines.append(s_)
    assert len(set(lines)) == 5
    ch, a_ = mc(r, bad, [i for i in range(5) if i != bad], fmt=lambda i: lines[i])
    return dict(type="mc", prompt="일차방정식 %s의 그래프에 대한 설명으로 옳지 않은 것은?" % gen(a, b, c), choices=ch, answer=a_,
                why="y에 대하여 풀면 %s. 기울기 %s, x절편 %s, y절편 %s. 옳지 않은 것: %s" % (pl(yfx(m, k)), pn(m), pn(xi), pn(k), pl(lines[bad])), topic="일차방정식의 그래프의 성질", level="하")


# ------------------------------------------------------------------ 5~8 (중)
def q5(r):
    while True:
        p, q = nz(r, -4, 5), nz(r, -4, 5)
        a, b = nz(r, -4, 5), nz(r, -4, 5)
        c1, c2 = a * p + q, p + b * q
        if abs(c1) <= 15 and abs(c2) <= 15 and a != 1 and b != 1 and a * b != 1 and abs(p) != abs(q):
            break
    ask = r.choice(["a + b", "ab", "a − b"])
    ans = {"a + b": a + b, "ab": a * b, "a − b": a - b}[ask]
    wrong = [a - b, a * b, a + b, -ans, ans + 1, ans - 1, b - a]
    ch, a_ = fmc(r, ans, wrong)
    return dict(type="mc", prompt="두 일차방정식 %s, %s의 그래프의 교점의 좌표가 %s일 때, 상수 a, b에 대하여 %s의 값은?" % (std(1, 1, c1).replace("x", "ax", 1), std(1, 1, c2).replace("y", "by", 1), pt(p, q), ask),
                choices=ch, answer=a_, why="교점의 좌표는 연립방정식의 해이므로 x = %s, y = %s%s 두 식에 대입하면 a = %s, b = %s." % (num(p), num(q), jo(q, "을", "를"), num(a), num(b)),
                topic="연립방정식의 해와 그래프", level="중")


def q6(r):
    while True:
        p, q = nz(r, -4, 4), nz(r, -4, 4)          # x절편 p, y절편 q → qx + py = pq
        if abs(p) != abs(q) and -1 not in (p, q):
            break
    g = gcd(abs(q), abs(p))
    A, B, C = q // g, p // g, -(p * q) // g       # Ax + By + C = 0
    if A < 0:
        A, B, C = -A, -B, -C
    assert A * p + C == 0 and B * q + C == 0
    ans = gen(A, B, C)
    trip = [(A, -B, C), (A, B, -C), (B, A, C), (A, -B, -C), (abs(B), abs(A), -C), (B, A, -C), (A, B, 2 * C), (B, -A, C)]
    same = lambda t: t[0] * B == t[1] * A and t[0] * C == t[2] * A          # 정답과 같은 직선인가
    cand = [gen(*(t if t[0] > 0 else tuple(-v for v in t))) for t in trip if not same(t)]
    ch, a_ = mcs(r, ans, cand)
    fig = plane_svg((min(p, 0) - 1.5, max(p, 0) + 1.5), (min(q, 0) - 1.5, max(q, 0) + 1.5), lines=[(q, p, p * q)], ticks=[tk_x(p, F(-q, p)), tk_y(q, F(-q, p))], unit=24)
    return dict(type="mc", prompt="오른쪽 그림과 같은 직선을 그래프로 하는 일차방정식은?", figure=fig, choices=ch, answer=a_,
                why="두 점 (%s, 0), (0, %s)%s 지나므로 기울기 %s, y절편 %s. %s%s 정리하면 %s." % (num(p), num(q), jo(q, "을", "를"), pn(F(-q, p)), num(q), pl(yfx(F(-q, p), q)), jo(abs(q), "을", "를"), ans),
                topic="그래프를 보고 일차방정식 구하기", level="중")


def q7(r):
    while True:
        a1, b1, c1 = nz(r, -4, 5), nz(r, -4, 5), nz(r, -8, 8)
        t = r.choice([2, 3, -2, -1, -3])
        if abs(a1 * t) <= 12 and abs(b1 * t) <= 12 and abs(c1 * t) <= 20:
            break
    kind = r.choice(["평행", "일치", "일치"])
    if kind == "평행":
        # a1x + b1y = c1,  (a1 t)x + k y = c2  → 해가 없다: k = b1 t, c2 ≠ c1 t
        c2 = c1 * t + r.choice([1, 2, -1, 3, -4])
        ans = b1 * t
        prompt = "두 일차방정식 %s, %s의 그래프가 서로 평행할 때, 상수 a의 값은?" % (std(a1, b1, c1), expr([(a1 * t, "x")]) + " + ay = " + num(c2))
        why = "평행하려면 기울기가 같고 y절편이 달라야 한다. x의 계수가 %s배이므로 a = %s × %s = %s (상수항은 %s ≠ %s)." % (num(t), num(b1), num(t) if t > 0 else "(%s)" % num(t), num(ans), num(c2), num(c1 * t))
        wrong = [-ans, b1, F(b1, t), ans + 1, a1 * t, c1 * t]
    else:
        # a1x + b1y = c1,  a x + (b1 t)y = b  → 일치: a = a1 t, b = c1 t
        A_, B_ = a1 * t, c1 * t
        ask = r.choice(["a + b", "a − b"])
        ans = A_ + B_ if ask == "a + b" else A_ - B_
        prompt = "연립방정식 %s, %s의 해가 무수히 많을 때, 상수 a, b에 대하여 %s의 값은?" % (std(a1, b1, c1), "ax " + ("+ " if b1 * t > 0 else M + " ") + expr([(abs(b1 * t), "y")]) + " = b", ask)
        why = "해가 무수히 많으면 두 그래프가 일치한다. y의 계수가 %s배이므로 a = %s, b = %s." % (num(t), num(A_), num(B_))
        wrong = [A_ - B_ if ask == "a + b" else A_ + B_, a1 + c1, -ans, ans + 1, A_, B_, ans - 2]
    ch, a_ = fmc(r, ans, wrong)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a_, why=why, topic="연립방정식의 해의 개수와 그래프", level="중")


def q8(r):
    while True:
        p, q = nz(r, -4, 4), nz(r, -4, 4)
        a1, b1 = nz(r, -3, 3), nz(r, -3, 3); a2, b2 = nz(r, -3, 3), nz(r, -3, 3)
        if a1 * b2 - a2 * b1 == 0:
            continue
        c1, c2 = a1 * p + b1 * q, a2 * p + b2 * q
        a3 = nz(r, -3, 4)
        k = F(-(a3 * p), q) if False else None
        # 셋째 직선: a3 x + k y = c3 (c3 주어짐) → k = (c3 − a3 p)/q
        c3 = r.randint(-9, 9)
        kk = F(c3 - a3 * p, q)
        if kk.denominator == 1 and kk != 0 and abs(c1) <= 12 and abs(c2) <= 12 and abs(kk) <= 9 and a3 * b1 - a1 * kk != 0 and a3 * b2 - a2 * kk != 0:
            break
    assert meet((a1, b1, c1), (a2, b2, c2)) == (p, q) and a3 * p + kk * q == c3
    third = expr([(a3, "x")]) + " + ky = " + num(c3)
    ch, a_ = fmc(r, kk, [-kk, F(c3 - a3 * q, p), kk + 1, kk - 1, F(c3 + a3 * p, q), kk + 2, kk - 2])
    return dict(type="mc", prompt="세 일차방정식 %s, %s, %s의 그래프가 한 점에서 만날 때, 상수 k의 값은?" % (std(a1, b1, c1), std(a2, b2, c2), third), choices=ch, answer=a_,
                why="앞의 두 방정식을 연립하여 풀면 교점은 %s. 이 점을 셋째 식에 대입하면 k = %s." % (pt(p, q), num(kk)), topic="세 직선이 한 점에서 만날 조건", level="중")


# ------------------------------------------------------------------ 9~12 (상)
def q9(r):
    kind = r.choice(["넓이", "k"])
    while True:
        p, q = sorted(r.sample(range(-6, 7), 2)); u, v = sorted(r.sample(range(-6, 7), 2))
        S = (q - p) * (v - u)
        if 8 <= S <= 60 and q - p != v - u:
            break
    if kind == "넓이":
        prompt = "네 직선 x = %s, x = %s, y = %s, y = %s%s 둘러싸인 도형의 넓이는?" % (num(p), num(q), num(u), num(v), "으로" if str(abs(v))[-1] in "036" else "로")
        ch, a_ = fmc(r, S, [(q + p) * (v + u) if (q + p) * (v + u) > 0 else S + 4, abs(p * q), 2 * (q - p + v - u), S // 2 if S % 2 == 0 else S + 2, q * v if q * v > 0 else S + 6, S + (q - p)], lo=0)
        why = "가로 %s − %s = %d, 세로 %s − %s = %d인 직사각형이므로 %d × %d = %d." % (num(q), sb(p), q - p, num(v), sb(u), v - u, q - p, v - u, S)
    else:
        w = q - p        # x = p, x = k(> p), y = u, y = v  넓이 S → k = q
        prompt = "네 직선 x = %s, x = k, y = %s, y = %s%s 둘러싸인 도형의 넓이가 %d일 때, 상수 k의 값은? (단, k > %s)" % (num(p), num(u), num(v), "으로" if str(abs(v))[-1] in "036" else "로", S, num(p))
        ch, a_ = fmc(r, q, [w, p - w, q + 1, q - 1, F(S, v - u) + 1 if False else q + 2, -q if -q != q else q + 3, q - 2])
        why = "세로의 길이가 %d이므로 가로의 길이는 %d ÷ %d = %d. k = %s + %d = %s." % (v - u, S, v - u, w, num(p), w, num(q))
    return dict(type="mc", prompt=prompt, choices=ch, answer=a_, why=why, topic="좌표축에 평행한 직선과 넓이", level="중상")


def q10(r):
    while True:
        x0, y0 = nz(r, -3, 4), r.randint(2, 6)
        m1, m2 = F(r.choice([1, 2, 3, F(1, 2), F(3, 2), F(2, 3)])), -F(r.choice([1, 2, 3, F(1, 2), F(2, 3)]))
        k1, k2 = y0 - m1 * x0, y0 - m2 * x0
        xa, xb = -k1 / m1, -k2 / m2
        base = abs(xa - xb); S = base * y0 / 2
        if k1.denominator == 1 and k2.denominator == 1 and xa.denominator == 1 and xb.denominator == 1 and S.denominator <= 2 and k1 != 0 and k2 != 0 and abs(k1) <= 12 and abs(k2) <= 12:
            break
    def g(m, k):
        d = m.denominator if isinstance(m, F) else 1
        a, b, c = int(m * d), -d, int(k * d)
        if a < 0:
            a, b, c = -a, -b, -c
        return gen(a, b, c)
    l1, l2 = g(F(m1), F(k1)), g(F(m2), F(k2))
    # 좌표로 넓이 검산(신발끈)
    P1, P2, P3 = (xa, F(0)), (xb, F(0)), (F(x0), F(y0))
    shoe = abs(P1[0] * (P2[1] - P3[1]) + P2[0] * (P3[1] - P1[1]) + P3[0] * (P1[1] - P2[1])) / 2
    assert shoe == S
    ch, a_ = fmc(r, S, [S * 2, base * y0 / 4 if False else S + y0, base, S - 1 if S > 1 else S + 3, S + 1, abs(k1 * k2) / 2 if abs(k1 * k2) / 2 != S else S + 2, S + 2], lo=0)
    return dict(type="mc", prompt="두 일차방정식 %s, %s의 그래프와 x축으로 둘러싸인 도형의 넓이는?" % (l1, l2), choices=ch, answer=a_,
                why="두 그래프의 교점은 %s, x절편은 각각 %s, %s. 밑변 %s, 높이 %d인 삼각형이므로 넓이는 %s." % (pt(x0, y0), num(xa), num(xb), plain(base), y0, plain(S)),
                topic="직선으로 둘러싸인 도형의 넓이", level="상")


CONDS = [("a > 0, b > 0, c > 0", 1, 1, 1), ("a > 0, b > 0, c < 0", 1, 1, -1), ("a > 0, b < 0, c > 0", 1, -1, 1), ("a > 0, b < 0, c < 0", 1, -1, -1),
         ("a < 0, b > 0, c > 0", -1, 1, 1), ("a < 0, b < 0, c > 0", -1, -1, 1), ("ab > 0, bc < 0", 1, 1, -1), ("ab < 0, bc > 0", 1, -1, -1), ("ab > 0, bc > 0", 1, 1, 1), ("ab < 0, bc < 0", 1, -1, 1)]
QN = {1: "제1사분면", 2: "제2사분면", 3: "제3사분면", 4: "제4사분면"}


def q11(r):
    cond, sa, sb, sc = r.choice(CONDS)
    form = r.choice(["ax + by + c = 0", "ax + by − c = 0", "ax − by + c = 0", "bx + ay + c = 0"])
    coef = {"ax + by + c = 0": lambda a, b, c: (a, b, c), "ax + by − c = 0": lambda a, b, c: (a, b, -c), "ax − by + c = 0": lambda a, b, c: (a, -b, c), "bx + ay + c = 0": lambda a, b, c: (b, a, c)}[form]
    misses = set()
    for A in (1, 3, F(1, 2)):
        for B in (2, 5, F(1, 3)):
            for C in (1, 4, F(2, 3)):
                for sg in ((1,) if "ab" not in cond else (1, -1)):       # ab, bc 조건은 a, b, c의 부호를 모두 뒤집어도 성립 → 두 경우 다 확인
                    a, b, c = sg * sa * F(A), sg * sb * F(B), sg * sc * F(C)
                    if "ab" in cond:
                        ok = {"ab > 0, bc < 0": a * b > 0 and b * c < 0, "ab < 0, bc > 0": a * b < 0 and b * c > 0, "ab > 0, bc > 0": a * b > 0 and b * c > 0, "ab < 0, bc < 0": a * b < 0 and b * c < 0}[cond]
                        assert ok
                    p_, q_, r_ = coef(a, b, c)
                    misses.add(frozenset({1, 2, 3, 4} - quads(-p_ / q_, -r_ / q_)))
    assert len(misses) == 1
    miss, = misses
    q, = miss
    opts = [QN[k] for k in (1, 2, 3, 4)] + ["제2사분면과 제4사분면"]
    ch, a_ = mc(r, q - 1, [k for k in range(5) if k != q - 1], fmt=lambda i: opts[i])
    return dict(type="mc", prompt="세 상수 a, b, c에 대하여 %s일 때, 일차방정식 %s의 그래프가 지나지 않는 사분면은?" % (cond, form), choices=ch, answer=a_,
                why="y에 대하여 풀어 기울기와 y절편의 부호를 조사한다. %s을 지나지 않는다." % QN[q], topic="계수의 부호와 그래프", level="상")


def q12(r):
    while True:
        p, q = nz(r, -8, 8), nz(r, -8, 8)        # x절편 p, y절편 q
        g = gcd(abs(p), abs(q))
        A, B, C = q // g, p // g, -(p * q) // g
        if A < 0:
            A, B, C = -A, -B, -C
        m = F(q, p)
        if abs(p) != abs(q) and max(abs(A), abs(B)) <= 6 and abs(C) <= 24 and abs(p) >= 2 and abs(q) >= 2:
            break
    # 삼각형 OAB(A(p, 0), B(0, q))의 넓이를 y = mx 가 이등분 ⇔ 변 AB의 중점 (p/2, q/2)를 지난다
    mid = (F(p, 2), F(q, 2))
    assert A * mid[0] + B * mid[1] + C == 0 and mid[1] == m * mid[0]
    half1 = abs(F(p) * mid[1]) / 2; whole = abs(F(p * q)) / 2
    assert half1 * 2 == whole
    ch, a_ = fmc(r, m, [-m, 1 / m, -1 / m, m * 2, m / 2, F(-q, p) + 1, m + 1])
    return dict(type="mc", prompt="일차방정식 %s의 그래프와 x축, y축으로 둘러싸인 도형의 넓이를 직선 y = mx가 이등분할 때, 상수 m의 값은?" % gen(A, B, C), choices=ch, answer=a_,
                why="그래프의 x절편은 %s, y절편은 %s. 원점을 지나는 직선이 삼각형의 넓이를 이등분하려면 두 절편을 이은 변의 중점 %s%s 지나야 하므로 m = %s." % (
                    num(p), num(q), pt(mid[0], mid[1]).replace("[[", "").replace("]]", ""), jo(plain(mid[1]), "을", "를"), pn(m)), topic="넓이를 이등분하는 직선", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        k = nz(r, -6, 7)
        a1, b1 = r.choice([1, 2, 3]), r.randint(-6, 6)
        a2 = r.choice([x for x in (1, 2, 3, 4, -1) if x != a1])
        b2 = (a1 - a2) * k + b1
        if abs(b2) <= 12 and b2 != b1:
            break
    axis = r.choice(["y축에 평행", "x축에 수직", "x축에 평행", "y축에 수직"])
    e1, e2 = expr([(a1, "k"), (b1, "")]), expr([(a2, "k"), (b2, "")])
    y1, y2 = nz(r, -5, 5), nz(r, -5, 5)
    while y2 == y1:
        y2 = nz(r, -5, 5)
    if axis in ("y축에 평행", "x축에 수직"):
        prompt = "두 점 (%s, %s), (%s, %s)%s 지나는 직선이 %s할 때, 상수 k의 값을 구하시오." % (e1, num(y1), e2, num(y2), jo(y2, "을", "를"), axis if "평행" in axis else "x축에 수직이 되게")
        why = "y축에 평행한 직선 위의 두 점은 x좌표가 같으므로 %s = %s, k = %s." % (e1, e2, num(k))
    else:
        prompt = "두 점 (%s, %s), (%s, %s)%s 지나는 직선이 %s할 때, 상수 k의 값을 구하시오." % (num(y1), e1, num(y2), e2, jo(b2, "을", "를"), axis if "평행" in axis else "y축에 수직이 되게")
        why = "x축에 평행한 직선 위의 두 점은 y좌표가 같으므로 %s = %s, k = %s." % (e1, e2, num(k))
    prompt = prompt.replace("x축에 수직이 되게할 때", "x축에 수직일 때").replace("y축에 수직이 되게할 때", "y축에 수직일 때")
    return dict(type="short", prompt=prompt, answer=str(k), accept=[str(k), "k = %d" % k], why=why, topic="좌표축에 평행한 직선", level="중")


def s14(r):
    while True:
        p1, q1 = nz(r, -4, 4), nz(r, -4, 4)        # 직선 l: x절편 p1, y절편 q1
        p2, q2 = nz(r, -4, 4), nz(r, -4, 4)        # 직선 m
        l1, l2 = (q1, p1, p1 * q1), (q2, p2, p2 * q2)
        P = meet(l1, l2)
        if P is None or abs(p1 - p2) < 2 or abs(q1 - q2) < 2 or -1 in (p1, p2, q1, q2):      # −1 눈금은 원점 O 글자와 겹친다
            continue
        m1, m2 = F(-q1, p1), F(-q2, p2)
        if (m1 > 0) == (m2 > 0):
            continue
        if P[0].denominator <= 5 and P[1].denominator <= 5 and abs(P[0]) <= 4 and abs(P[1]) <= 4 and P[0] != 0 and P[1] != 0 and min(abs(P[0] - p1), abs(P[0] - p2)) >= F(1, 2):
            break
    xs = [p1, p2, 0, P[0]]; ys = [q1, q2, 0, P[1]]
    xr = (min(xs) - 1, max(xs) + 1); yr = (min(ys) - 1, max(ys) + 1)
    fig = plane_svg(xr, yr, lines=[l1, l2], ticks=[tk_x(p1, m1), tk_y(q1, m1), tk_x(p2, m2), tk_y(q2, m2)],
                    names=[line_name(l1, l2, xr, yr, "l"), line_name(l2, l1, xr, yr, "m")], unit=20)
    e1, e2 = yfx(m1, q1), yfx(m2, q2)
    prompt = "오른쪽 그림의 두 직선 l, m의 교점의 좌표를 구하시오. (풀이 과정을 쓰시오.)"
    model = ("직선 l은 두 점 (%s, 0), (0, %s)%s 지나므로 기울기 %s, y절편 %s: %s. 직선 m은 두 점 (%s, 0), (0, %s)%s 지나므로 %s. 두 식을 연립하여 풀면 x = %s, y = %s이므로 교점의 좌표는 (%s, %s)."
             % (num(p1), num(q1), jo(q1, "을", "를"), pn(m1), num(q1), pl(e1), num(p2), num(q2), jo(q2, "을", "를"), pl(e2), pn(P[0]), pn(P[1]), pn(P[0]), pn(P[1])))
    return dict(type="essay", prompt=prompt, figure=fig, answer="(%s, %s)" % (pn(P[0]), pn(P[1])), h=46, model=model,
                keyPoints=["l: %s" % pl(e1), "m: %s" % pl(e2), "교점 (%s, %s)" % (pn(P[0]), pn(P[1]))],
                rubric=[{"text": "직선 l의 식 %s (같은 직선을 나타내는 일차방정식이면 인정)" % pl(e1), "points": 3}, {"text": "직선 m의 식 %s (같은 직선을 나타내는 일차방정식이면 인정)" % pl(e2), "points": 3},
                        {"text": "두 식을 연립하여 교점 (%s, %s)" % (pn(P[0]), pn(P[1])), "points": 2}],
                topic="두 직선의 교점", level="중상", _chk=(p1, q1, p2, q2))


def s15(r):
    kind = r.choice(["물통", "이동", "요금"])
    if kind == "물통":
        while True:
            A0, a = r.choice([10, 20, 30, 40]), r.choice([2, 3, 4, 5]); B0, b = r.choice([80, 100, 120, 150]), r.choice([2, 3, 4, 5, 6])
            t = F(B0 - A0, a + b)
            if t.denominator == 1 and 5 <= t <= 30 and B0 - b * t > 0:
                break
        y = A0 + a * t
        prompt = ("물이 %d L 들어 있는 물통 A에는 1분에 %d L씩 물을 넣고, 물이 %d L 들어 있는 물통 B에서는 1분에 %d L씩 물을 뺀다. x분 후 물통에 들어 있는 물의 양을 y L라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                  "(1) 두 물통 A, B에 대하여 y를 x의 식으로 각각 나타내시오.\n(2) 두 물통의 물의 양이 같아지는 것은 몇 분 후인지 구하고, 그때의 물의 양을 구하시오.") % (A0, a, B0, b)
        eA, eB = "y = %dx + %d" % (a, A0), "y = %sx + %d" % (M + str(b), B0)
        a2 = "%s분 후, %s L" % (plain(t), plain(y)); u1, u2 = "분 후", " L"
        ctx = "물의 양"
    elif kind == "이동":
        while True:
            d0 = r.choice([300, 400, 600, 800, 900, 1200]); v1, v2 = r.choice([50, 60, 70, 80]), r.choice([150, 180, 200, 240, 250])
            t = F(d0, v2 - v1)
            if t.denominator == 1 and 3 <= t <= 15:
                break
        y = v2 * t
        prompt = ("동생이 집에서 출발하여 분속 %d m로 걸어가고 있다. 동생이 집에서 %d m 떨어진 지점을 지날 때, 형이 집에서 출발하여 같은 길을 분속 %d m로 자전거를 타고 따라갔다. 형이 출발한 지 x분 후에 집에서 떨어진 거리를 y m라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                  "(1) 동생과 형에 대하여 y를 x의 식으로 각각 나타내시오.\n(2) 형이 동생을 만나는 것은 형이 출발한 지 몇 분 후인지 구하고, 그때 집에서 떨어진 거리를 구하시오.") % (v1, d0, v2)
        eA, eB = "y = %dx + %d" % (v1, d0), "y = %dx" % v2
        a2 = "%s분 후, %s m" % (plain(t), plain(y)); ctx = "거리"
    else:
        while True:
            A0, a = r.choice([8000, 10000, 12000, 15000]), r.choice([100, 120, 150, 200]); B0, b = r.choice([18000, 20000, 24000, 25000]), r.choice([40, 50, 60, 80])
            t = F(B0 - A0, a - b)
            if t.denominator == 1 and a > b and 50 <= t <= 200:
                break
        y = A0 + a * t
        prompt = ("어느 통신사의 A 요금제는 기본요금 %d원에 통화 1분당 %d원, B 요금제는 기본요금 %d원에 통화 1분당 %d원이다. 한 달에 x분 통화했을 때의 요금을 y원이라 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                  "(1) 두 요금제 A, B에 대하여 y를 x의 식으로 각각 나타내시오.\n(2) 두 요금제의 요금이 같아지는 통화 시간은 몇 분인지 구하고, 그때의 요금을 구하시오.") % (A0, a, B0, b)
        eA, eB = "y = %dx + %d" % (a, A0), "y = %dx + %d" % (b, B0)
        a2 = "%s분, %s원" % (plain(t), plain(y)); ctx = "요금"
    n1, n2 = ("A", "B") if kind != "이동" else ("동생", "형")
    model = "(1) %s: %s, %s: %s. (2) 두 식을 연립하여 풀면(두 그래프의 교점을 구하면) x = %s, y = %s. 따라서 %s." % (n1, eA, n2, eB, plain(t), plain(y), a2)
    return dict(type="essay", prompt=prompt, answer="(1) %s: %s, %s: %s (2) %s" % (n1, eA, n2, eB, a2), h=56, model=model,
                keyPoints=["%s: %s" % (n1, eA), "%s: %s" % (n2, eB), "x = %s" % plain(t), "y = %s" % plain(y)],
                rubric=[{"text": "(1) %s의 식 %s" % (n1, eA), "points": 2}, {"text": "(1) %s의 식 %s" % (n2, eB), "points": 2},
                        {"text": "(2) 두 식을 연립하여(또는 그래프를 그려 교점을 읽어) x = %s" % plain(t), "points": 3}, {"text": "(2) 그때의 %s y = %s (단위 포함)" % (ctx, plain(y)), "points": 3}],
                topic="일차함수와 일차방정식의 활용", level="상")


def s16(r):
    while True:
        p, q = nz(r, -3, 4), nz(r, -3, 4)                    # 두 직선의 교점
        m1, m2 = r.sample([1, 2, 3, -1, -2, -3], 2)
        k1, k2 = q - m1 * p, q - m2 * p
        c = nz(r, -6, 6)                                      # 셋째 직선 y = ax + c
        a3 = F(q - c, p)
        if k1 != 0 and k2 != 0 and abs(k1) <= 9 and abs(k2) <= 9 and a3.denominator == 1 and a3 not in (0, m1, m2) and c not in (k1, k2):
            break
    def g(m, k):       # mx − y + k = 0 (x의 계수가 음수이면 부호를 바꿔 x의 계수를 양수로)
        return gen(m, -1, k) if m > 0 else gen(-m, 1, -k)
    vals = sorted([F(m1), F(m2), a3])
    # 전수 조사: a를 1/2 간격으로 넓게 훑어 '삼각형이 만들어지지 않는' a 를 모두 찾는다
    bad = []
    for n in range(-40, 41):
        a = F(n, 2)
        L = [(m1, -1, -k1), (m2, -1, -k2), (a, -1, -c)]
        P12, P13, P23 = meet(L[0], L[1]), meet(L[0], L[2]), meet(L[1], L[2])
        if P13 is None or P23 is None or P12 == P13:
            bad.append(a)
    assert bad == vals, (bad, vals)
    third = "ax − y %s %d = 0" % ("+" if c > 0 else M, abs(c))
    prompt = ("세 직선 %s, %s, %s에 대하여 다음 물음에 답하시오. (단, a는 상수) (풀이 과정을 쓰시오.)\n"
              "(1) 두 직선 %s, %s의 교점의 좌표를 구하시오.\n(2) 세 직선으로 삼각형이 만들어지지 않도록 하는 a의 값을 모두 구하시오.") % (g(m1, k1), g(m2, k2), third, g(m1, k1), g(m2, k2))
    vs = ", ".join(num(v) for v in vals)
    model = ("(1) 두 식을 연립하여 풀면 x = %s, y = %s이므로 교점은 %s. (2) 삼각형이 만들어지지 않는 경우는 ㉠ 셋째 직선이 다른 한 직선과 평행할 때, ㉡ 세 직선이 한 점에서 만날 때이다. "
             "㉠ 세 직선의 기울기는 각각 %s, %s, a이므로 a = %s 또는 a = %s. ㉡ 셋째 직선이 점 %s%s 지나면 %s에서 a = %s. 따라서 a = %s.") % (
        num(p), num(q), pt(p, q), num(m1), num(m2), num(m1), num(m2), pt(p, q), jo(q, "을", "를"),
        "%s × a − %s %s %d = 0" % (num(p) if p > 0 else "(%s)" % num(p), num(q) if q > 0 else "(%s)" % num(q), "+" if c > 0 else M, abs(c)), num(a3), vs)
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) a = %s" % (pt(p, q), vs), h=70, model=model,
                keyPoints=["교점 %s" % pt(p, q), "평행: a = %s, %s" % (num(m1), num(m2)), "한 점: a = %s" % num(a3)],
                rubric=[{"text": "(1) 두 식을 연립하여 교점 %s" % pt(p, q), "points": 4},
                        {"text": "(2) 삼각형이 만들어지지 않는 경우가 '평행'과 '세 직선이 한 점에서 만남'임을 앎(그림으로 설명해도 인정)", "points": 2},
                        {"text": "(2) 평행한 경우 a = %s" % num(m1), "points": 2}, {"text": "(2) 평행한 경우 a = %s" % num(m2), "points": 2},
                        {"text": "(2) 한 점에서 만나는 경우 a = %s" % num(a3), "points": 3}, {"text": "(2) 세 값 %s%s 모두 답함" % (vs, jo(vals[-1].numerator, "을", "를")), "points": 1}],
                topic="세 직선의 위치 관계", level="최상")


def _strip(g):
    def f(r):
        it = g(r)
        it.pop("_chk", None)
        return it
    return f


if __name__ == "__main__":
    run(META, [_strip(g) for g in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]])
