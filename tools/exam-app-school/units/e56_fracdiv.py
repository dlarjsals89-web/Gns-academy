# -*- coding: utf-8 -*-
"""초6-01 분수의 나눗셈 — ③ 응용·심화 (학교 단원평가형).
규칙: 수치는 모두 Fraction 으로 계산하고, 문항마다 assert 로 다른 방법으로 한 번 더 확인한다.
초등 표기: 대분수 2[[1/3]], ÷ ×, □. 문자 x·방정식은 쓰지 않는다."""
import random, itertools
from math import gcd, floor, ceil
from fractions import Fraction as F
from gx import *

META = dict(unit="e56-fracdiv", tag="초6-01", title="분수의 나눗셈", grade="초6")


# ───────────────────────── 단원 안 도우미 (공통 라이브러리에 없는 것)
def fr(x):
    """초등 표기: 가분수는 대분수로. fr(F(7,3)) → '2[[1/3]]'."""
    x = F(x)
    if x.denominator == 1: return str(x.numerator)
    w, rem = divmod(x.numerator, x.denominator)
    return (str(w) if w else "") + "[[%d/%d]]" % (rem, x.denominator)


def raw(a, b): return "[[%d/%d]]" % (a, b)


def mcv(r, pt, lv, topic, prompt, correct, wrongs, why, fmt=fr, **kw):
    """값으로 만드는 5지선다. 선택지를 '실제 값' 크기순으로 놓는다(대분수는 gx.mc 가 크기를 잘못 읽으므로)."""
    c = F(correct); ws = []
    for w in wrongs:
        w = F(w)
        if w > 0 and w != c and w not in ws: ws.append(w)
    assert len(ws) >= 4, "오답 후보 부족: %s" % topic
    it = mcfix(r, pt, lv, topic, prompt, fmt(c), [fmt(w) for w in ws[:4]], why, shuffle=False, **kw)
    it["fixed"] = True; it["_mv"] = (c, ws, fmt)
    _place(it, ws[:4])
    return it


def _place(it, four):
    c, ws, fmt = it["_mv"]; ch = sorted([c] + list(four))
    it["choices"] = [fmt(v) for v in ch]; it["answer"] = str(ch.index(c) + 1)


def finish(r, items):
    """정답 번호가 몰리거나 3연속이면 값 선택지의 오답을 다시 고르거나 문장 선택지를 다시 섞는다."""
    mcs = [it for it in items if it["type"] == "mc"]
    def bad():
        ans = [it["answer"] for it in mcs]
        return any(ans.count(k) > 4 for k in "12345") or any(ans[i] == ans[i + 1] == ans[i + 2] for i in range(len(ans) - 2))
    mine = [it for it in mcs if "_mv" in it and len(it["_mv"][1]) > 4]
    free = [it for it in mcs if "_mv" not in it and not it.get("box") and not it.get("fixed")]
    for _ in range(800):
        if not bad() or not (mine + free): break
        it = r.choice(mine + free)
        if "_mv" in it:
            ws = it["_mv"][1]; _place(it, [ws[i] for i in r.sample(range(len(ws)), 4)])
        else:
            right = it["choices"][int(it["answer"]) - 1]; r.shuffle(it["choices"]); it["answer"] = str(it["choices"].index(right) + 1)
    for it in items: it.pop("_mv", None)
    return spread_answers(r, items)


def pfrac(r, dens=(2, 3, 4, 5, 6, 7, 8, 9)):
    """기약 진분수 (분자, 분모)."""
    while True:
        b = r.choice(dens); a = r.randint(1, b - 1)
        if gcd(a, b) == 1: return a, b


def _svg(w, h, body):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%smm" height="%smm" role="img" font-family="serif">%s</svg>' % (w, h, round(w * 0.3, 1), round(h * 0.3, 1), body)


def _flabel(cx, y, val, unit="", pre="", fs=9.5):
    """(cx, y) 를 가운데로 '넓이 2 1/4 m²' 처럼 대분수를 세로 분수 꼴로 그린다. val 이 문자열이면 그대로 쓴다."""
    cw = fs * 0.56; kw = fs * 1.0
    if isinstance(val, str): whole, rem, den = val, 0, 1
    else:
        val = F(val); w, rem = divmod(val.numerator, val.denominator); den = val.denominator
        whole = str(w) if (w or rem == 0) else ""
    pw = sum(kw if ord(ch) > 0x2000 else cw for ch in pre) + (3 if pre else 0)
    nw = sum(kw if ord(ch) > 0x2000 else cw for ch in whole)
    fw = (max(len(str(rem)), len(str(den))) * cw + 3) if rem else 0
    uw = (len(unit) * cw + 3) if unit else 0
    x = cx - (pw + nw + fw + uw) / 2; out = ""
    T = lambda xx, yy, s, anc="start", f=fs: '<text x="%.1f" y="%.1f" font-size="%s" text-anchor="%s">%s</text>' % (xx, yy, f, anc, s)
    if pre: out += T(x, y + 3.3, pre); x += pw
    if whole: out += T(x, y + 3.3, whole); x += nw
    if rem:
        out += T(x + fw / 2, y - 1.6, rem, "middle", fs - 1) + T(x + fw / 2, y + 8.2, den, "middle", fs - 1)
        out += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width=".7"/>' % (x + 1, y + 0.4, x + fw - 1, y + 0.4); x += fw
    if unit: out += T(x + 3, y + 3.3, unit)
    return out


def fig_area(kind, base, height_known, area):
    """넓이·밑변(가로)을 적고 세로(높이)를 □ 로 둔 그림. kind = 'rect' | 'para' | 'tri'. 긴 쪽이 길게 보이도록 비율을 맞춘다."""
    ratio = max(0.45, min(2.2, float(base / height_known)))
    H = 62 if ratio >= 1 else 78; W = max(48, min(150, H * ratio))
    x0, y0 = 46, 14; b = ""
    if kind == "rect":
        b += '<rect x="%d" y="%d" width="%.1f" height="%d" fill="#eee" stroke="#111" stroke-width="1.3"/>' % (x0, y0, W, H)
        b += _flabel(x0 + W / 2, y0 + H / 2, area, "m²", "넓이 ")
        b += _flabel(x0 - 20, y0 + H / 2, "□", "m")
    elif kind == "para":
        s = 20
        b += '<polygon points="%.1f,%d %.1f,%d %.1f,%d %d,%d" fill="#eee" stroke="#111" stroke-width="1.3"/>' % (x0 + s, y0, x0 + s + W, y0, x0 + W, y0 + H, x0, y0 + H)
        b += '<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#111" stroke-dasharray="3 2"/>' % (x0 + s, y0, x0 + s, y0 + H)
        b += '<polyline points="%.1f,%d %.1f,%d %.1f,%d" fill="none" stroke="#111" stroke-width=".8"/>' % (x0 + s, y0 + H - 6, x0 + s + 6, y0 + H - 6, x0 + s + 6, y0 + H)
        b += _flabel(x0 + s + W / 2 + 6, y0 + H / 2, area, "m²", "넓이 ")
        b += _flabel(x0 - 14, y0 + H / 2, "□", "m")
    else:
        ax = x0 + W * 0.38
        b += '<polygon points="%.1f,%d %d,%d %.1f,%d" fill="#eee" stroke="#111" stroke-width="1.3"/>' % (ax, y0, x0, y0 + H, x0 + W, y0 + H)
        b += '<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#111" stroke-dasharray="3 2"/>' % (ax, y0, ax, y0 + H)
        b += '<polyline points="%.1f,%d %.1f,%d %.1f,%d" fill="none" stroke="#111" stroke-width=".8"/>' % (ax, y0 + H - 6, ax + 6, y0 + H - 6, ax + 6, y0 + H)
        b += _flabel(x0 - 16, y0 + H / 2, "□", "m")
        b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width=".6"/>' % (x0 - 3, y0 + H / 2, ax - 2, y0 + H / 2 + 4)
        b += _flabel(x0 + W + 44, y0 + 14, area, "m²", "넓이 ")
    b += _flabel(x0 + (W / 2 if kind != "para" else W / 2), y0 + H + 13, base, "m")
    return _svg(int(x0 + W + (92 if kind == "tri" else 34)), y0 + H + 26, b)


# ───────────────────────── 선택형
def q1(r):   # 하 · 계산 원리 판별
    k = r.choice("ABC")
    if k == "A":
        while True:
            (a, b), (c, d) = pfrac(r), pfrac(r)
            if F(a, b) != F(c, d) and a * d != b * c and (a, b) != (c, d) and b != d: break
        v = F(a, b) / F(c, d)
        right = ("%s × %s" % (raw(a, b), raw(d, c)), F(a, b) * F(d, c))
        wr = [("%s × %s" % (raw(b, a), raw(c, d)), F(b, a) * F(c, d)), ("%s × %s" % (raw(a, b), raw(c, d)), F(a, b) * F(c, d)),
              ("%s × %s" % (raw(b, a), raw(d, c)), F(b, a) * F(d, c)), ("%s ÷ %s" % (raw(a, b), raw(d, c)), F(a, b) / F(d, c))]
        expr = "%s ÷ %s" % (raw(a, b), raw(c, d)); why = "나누는 분수의 분모와 분자를 바꾸어 곱합니다. %s = %s × %s = %s" % (expr, raw(a, b), raw(d, c), fr(v))
    elif k == "B":
        (a, b) = pfrac(r); n = r.randint(2, 7); v = F(a, b) / n
        right = ("%s × %s" % (raw(a, b), raw(1, n)), F(a, b) * F(1, n))
        wr = [("%s × %d" % (raw(a, b), n), F(a, b) * n), ("%s × %s" % (raw(b, a), raw(1, n)), F(b, a) * F(1, n)),
              ("%s × %d" % (raw(b, a), n), F(b, a) * n), ("%s ÷ %s" % (raw(a, b), raw(1, n)), F(a, b) / F(1, n))]
        expr = "%s ÷ %d" % (raw(a, b), n); why = "자연수 %d로 나누는 것은 %s을 곱하는 것과 같습니다. %s = %s" % (n, raw(1, n), expr, fr(v))
    else:
        (a, b) = pfrac(r, (3, 4, 5, 7, 8, 9)); n = r.randint(2, 7)
        if a == 1: a = 2 if b % 2 else 3
        v = F(n) / F(a, b)
        right = ("%d × %s" % (n, raw(b, a)), n * F(b, a))
        wr = [("%s × %s" % (raw(1, n), raw(a, b)), F(1, n) * F(a, b)), ("%d × %s" % (n, raw(a, b)), n * F(a, b)),
              ("%s × %s" % (raw(1, n), raw(b, a)), F(1, n) * F(b, a)), ("%d ÷ %s" % (n, raw(b, a)), n / F(b, a))]
        expr = "%d ÷ %s" % (n, raw(a, b)); why = "나누는 분수의 분모와 분자를 바꾸어 곱합니다. %s = %d × %s = %s" % (expr, n, raw(b, a), fr(v))
    assert right[1] == v and all(w[1] != v for w in wr)
    return mcfix(r, 4, "하", "분수의 나눗셈 계산 원리", "다음 중 %s와(과) 계산 결과가 같은 것은 어느 것입니까?" % expr, right[0], [w[0] for w in wr], why)


def q2(r):   # 하 · (대분수) ÷ (진분수)
    while True:
        w = r.randint(1, 3); (a, b), (c, d) = pfrac(r, (2, 3, 4, 5, 6)), pfrac(r, (3, 4, 5, 6, 8, 9))
        X = w + F(a, b); Y = F(c, d); ans = X / Y
        if ans.denominator <= 10 and b != d: break
    assert ans * Y == X and F(w * b + a, b) * F(d, c) == ans
    wrongs = [X * Y, Y / X, w + F(a, b) / Y, F(w * a, b) / Y, ans + F(1, ans.denominator) if ans.denominator > 1 else ans + F(1, 2), ans + 1, ans - F(1, 2), ans * 2, ans + F(3, 2)]
    return mcv(r, 4, "하", "(대분수) ÷ (분수)", "%s ÷ %s을(를) 계산한 값은 얼마입니까?" % (fr(X), raw(c, d)), ans, wrongs,
               "대분수를 가분수로 고친 뒤 곱셈으로 바꿉니다. %s × %s = %s" % (raw(w * b + a, b), raw(d, c), fr(ans)))


def _expr(r):
    t = r.choice("ABCD")
    if t == "A":
        (a, b) = pfrac(r); n = r.randint(2, 4); return t, "%s ÷ %d" % (raw(a, b), n), F(a, b) / n
    if t == "B":
        (a, b) = pfrac(r); n = r.randint(1, 3); return t, "%d ÷ %s" % (n, raw(a, b)), n / F(a, b)
    if t == "C":
        (a, b), (c, d) = pfrac(r), pfrac(r); return t, "%s ÷ %s" % (raw(a, b), raw(c, d)), F(a, b) / F(c, d)
    w = r.randint(1, 2); (a, b), (c, d) = pfrac(r, (2, 3, 4, 5)), pfrac(r); X = w + F(a, b)
    return t, "%s ÷ %s" % (fr(X), raw(c, d)), X / F(c, d)


def q3(r):   # 하 · 몫의 크기 비교
    big = r.random() < .6
    while True:
        ex = [_expr(r) for _ in range(5)]; vals = sorted(e[2] for e in ex)
        if len(set(vals)) < 5 or len({e[0] for e in ex}) < 3 or len({e[1] for e in ex}) < 5: continue
        if not all(F(1, 6) <= v <= 5 and v.denominator <= 24 for v in vals): continue
        gap = (vals[-1] - vals[-2]) if big else (vals[1] - vals[0])
        if gap <= F(3, 4): break            # 두 식이 비슷해서 계산을 해 봐야 알 수 있게
    pick = max(ex, key=lambda e: e[2]) if big else min(ex, key=lambda e: e[2])
    assert sum(1 for e in ex if (e[2] >= pick[2] if big else e[2] <= pick[2])) == 1
    others = [e for e in ex if e is not pick]
    return mcfix(r, 5, "하", "몫의 크기 비교", "다음 중 계산 결과가 가장 %s 것은 어느 것입니까?" % ("큰" if big else "작은"), pick[1], [e[1] for e in others],
                 "%s = %s(으)로 가장 %s. (나머지: %s)" % (pick[1], fr(pick[2]), "큽니다" if big else "작습니다", ", ".join(fr(e[2]) for e in others)))


def q4(r):   # 중 · □ 구하기
    while True:
        (a, b), (c, d) = pfrac(r), pfrac(r); w = r.randint(0, 2); R = w + F(c, d); A = F(a, b)
        if r.random() < .5:
            kind = 1; ans = R / A          # □ × A = R
        else:
            kind = 2; ans = A / F(c, d); R = F(c, d)   # A ÷ □ = R
        if ans != 1 and ans.denominator <= 12 and ans != A and ans != R and b != d: break
    if kind == 1:
        assert ans * A == R
        prompt = "□ 안에 알맞은 수는 얼마입니까?\n□ × %s = %s" % (raw(a, b), fr(R)); why = "□ = %s ÷ %s = %s" % (fr(R), raw(a, b), fr(ans))
        wrongs = [R * A, A / R, R - A if R > A else R + A, 1 / ans]
    else:
        assert A / ans == R
        prompt = "□ 안에 알맞은 수는 얼마입니까?\n%s ÷ □ = %s" % (raw(a, b), fr(R)); why = "□ = %s ÷ %s = %s" % (raw(a, b), fr(R), fr(ans))
        wrongs = [A * R, R / A, A + R, abs(A - R)]
    wrongs += [ans + F(1, 2), ans + 1, ans + F(1, 3), ans * 2, ans + F(1, 4), ans / 2]
    return mcv(r, 5, "중", "□ 구하기", prompt, ans, wrongs, why)


def q5(r):   # 중 · 실생활 (한 번 나누기)
    if r.random() < .5:
        while True:
            (a, b) = pfrac(r, (3, 4, 5, 6, 7, 8)); L = r.randint(2, 12); ans = F(L) / F(a, b)
            if a > 1 and ans.denominator == 1 and 6 <= ans <= 40: break
        thing = r.choice(["끈", "리본", "색 테이프", "철사"])
        assert int(ans) * F(a, b) == L
        wrongs = [w for w in [L * b, F(L * a, b), int(ans) + 1, int(ans) - 1, L * a, int(ans) + a, int(ans) + 2, int(ans) - 2, int(ans) + b, int(ans) + 4] if F(w).denominator == 1]
        return mcv(r, 5, "중", "(자연수) ÷ (분수)의 활용", "길이가 %d m인 %s을(를) 한 도막이 %s m가 되도록 남김없이 잘랐습니다. 자른 도막은 모두 몇 도막입니까?" % (L, thing, raw(a, b)), ans, wrongs,
                   "%d ÷ %s = %d × %s = %d(도막)" % (L, raw(a, b), L, raw(b, a), ans))
    while True:
        (a, b), (c, d) = pfrac(r, (3, 4, 5, 6, 8)), pfrac(r, (2, 3, 4, 5, 6, 8, 9)); w = r.randint(0, 2); Wt = w + F(c, d); ans = Wt / F(a, b)
        if ans.denominator <= 10 and ans != Wt and b != d: break
    thing = r.choice(["철근", "통나무", "쇠막대", "고무관"])
    assert ans * F(a, b) == Wt
    wrongs = [F(a, b) / Wt, Wt * F(a, b), Wt + F(a, b), ans + F(1, 2), ans + 1, ans + F(1, 4), ans * 2, ans + F(3, 4)]
    return mcv(r, 5, "중", "(분수) ÷ (분수)의 활용", "굵기가 일정한 %s %s m의 무게가 %s kg입니다. 이 %s 1 m의 무게는 몇 kg입니까?" % (thing, raw(a, b), fr(Wt), thing), ans, wrongs,
               "(1 m의 무게) = (무게) ÷ (길이) = %s ÷ %s = %s (kg)" % (fr(Wt), raw(a, b), fr(ans)))


def q6(r):   # 중 · <보기> 합답형
    (a, b) = pfrac(r, (5, 7, 8, 9)); c = r.choice([x for x in range(1, b) if x != a and gcd(x, b) == 1])
    (e, f) = pfrac(r, (3, 4, 5, 7)); n = r.randint(2, 5); (g, h) = pfrac(r, (3, 4, 5, 6)); m = r.randint(2, 6)
    w = r.randint(1, 2); (p, q) = pfrac(r, (2, 3, 4)); big = w + F(p, q); (s, t) = pfrac(r, (4, 5, 6, 7))
    while F(s, t) == F(e, f): (s, t) = pfrac(r, (4, 5, 6, 7))
    G = []
    G.append([("%s ÷ %s은(는) %d ÷ %d로 계산할 수 있습니다." % (raw(a, b), raw(c, b), a, c), F(a, b) / F(c, b) == F(a, c)),
              ("%s ÷ %s은(는) %d ÷ %d로 계산할 수 있습니다." % (raw(a, b), raw(c, b), c, a), F(a, b) / F(c, b) == F(c, a))])
    dv = r.choice([F(e, f), big])
    G.append([("%s ÷ %s의 몫은 %s보다 큽니다." % (raw(s, t), fr(dv), raw(s, t)), F(s, t) / dv > F(s, t)),
              ("%s ÷ %s의 몫은 %s보다 작습니다." % (raw(s, t), fr(dv), raw(s, t)), F(s, t) / dv < F(s, t))])
    v1 = F(n) / F(e, f); bad1 = F(e, f * n)
    G.append([("%d ÷ %s = %s" % (n, raw(e, f), fr(v1)), True), ("%d ÷ %s = %s" % (n, raw(e, f), fr(bad1)), bad1 == v1)])
    v2 = F(g, h) / m; bad2 = F(g * m, h)
    G.append([("%s ÷ %d = %s" % (raw(g, h), m, fr(v2)), True), ("%s ÷ %d = %s" % (raw(g, h), m, fr(bad2)), bad2 == v2)])
    G.append([("어떤 수를 %s(으)로 나눈 몫은 어떤 수에 %d을(를) 곱한 값과 같습니다." % (raw(1, m), m), True),
              ("어떤 수를 %d(으)로 나눈 몫은 어떤 수에 %d을(를) 곱한 값과 같습니다." % (m, m), False)])
    G.append([("%s ÷ %s와(과) %s ÷ %s의 몫은 서로 같습니다." % (raw(e, f), raw(s, t), raw(s, t), raw(e, f)), F(e, f) / F(s, t) == F(s, t) / F(e, f))])
    assert G[0][0][1] and not G[0][1][1] and not G[2][1][1] and not G[3][1][1] and not G[5][0][1]
    while True:
        st = [r.choice(g_) for g_ in r.sample(G, 4)]
        if 1 <= sum(1 for _, t_ in st if t_) <= 3: break
    return bogi(r, 5, "중", "분수의 나눗셈 종합", "분수의 나눗셈에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은 어느 것입니까?", [(s_, bool(t_)) for s_, t_ in st],
                "하나씩 계산해 봅니다. 1보다 작은 수로 나누면 몫은 나뉘는 수보다 커지고, 1보다 큰 수로 나누면 작아집니다.")


def q7(r):   # 중 · 그림: 넓이에서 길이 구하기
    kind = r.choice(["rect", "para", "tri"])
    while True:
        (a, b) = pfrac(r, (2, 3, 4, 5, 6)); w1 = r.randint(0, 2); base = w1 + F(a, b)
        (c, d) = pfrac(r, (2, 3, 4, 5, 6)); w2 = r.randint(0, 2); h = w2 + F(c, d)
        area = base * h / (2 if kind == "tri" else 1)
        if base != h and area.denominator <= 20 and area.denominator > 1 and F(1, 3) <= base / h <= 3 and base + h > 2: break
    name = {"rect": "직사각형", "para": "평행사변형", "tri": "삼각형"}[kind]; bn = {"rect": "가로", "para": "밑변의 길이", "tri": "밑변의 길이"}[kind]; hn = {"rect": "세로", "para": "높이", "tri": "높이"}[kind]
    if kind == "tri":
        assert area * 2 / base == h
        wrongs = [area / base, area * base, base / area, area / base / 2]; why = "(높이) = (넓이) × 2 ÷ (밑변의 길이) = %s × 2 ÷ %s = %s (m)" % (fr(area), fr(base), fr(h))
    else:
        assert area / base == h
        wrongs = [area * base, base / area, area - base if area > base else area + base, area / base / 2]; why = "(%s) = (넓이) ÷ (%s) = %s ÷ %s = %s (m)" % (hn, bn, fr(area), fr(base), fr(h))
    wrongs += [h + F(1, 2), h + 1, h + F(1, 4), h * 2, h + F(1, 3), h / 2]
    return mcv(r, 5, "중", "넓이와 분수의 나눗셈", "다음 그림과 같이 넓이가 %s m^2인 %s 모양의 꽃밭이 있습니다. %s이(가) %s m일 때, %s은(는) 몇 m입니까?" % (fr(area), name, bn, fr(base), hn),
               h, wrongs, why, fig=fig_area(kind, base, h, area))


def q8(r):   # 중 · 조건: □ 안에 들어갈 자연수의 개수
    while True:
        (a, b), (c, d) = pfrac(r), pfrac(r); n = r.randint(2, 6); (e, f) = pfrac(r, (3, 4, 5, 7, 8))
        w = r.randint(0, 2); L = w + F(a, b); lo = L / F(c, d); hi = n / F(e, f)
        cnt = sum(1 for k in range(1, 400) if lo < k < hi)
        if 2 <= cnt <= 6 and lo > 1 and b != d: break
    assert cnt == (ceil(hi) - 1) - floor(lo)
    wrongs = [cnt + 1, cnt - 1, cnt + 2, floor(hi), cnt - 2, cnt + 3, floor(hi) - 1, cnt + 4, 1]
    return mcv(r, 5, "중", "□ 안에 들어갈 수 있는 자연수", "□ 안에 들어갈 수 있는 자연수는 모두 몇 개입니까?", cnt, wrongs,
               "%s ÷ %s = %s, %d ÷ %s = %s이므로 □는 %d부터 %d까지 %d개입니다." % (fr(L), raw(c, d), fr(lo), n, raw(e, f), fr(hi), floor(lo) + 1, ceil(hi) - 1, cnt),
               box={"title": None, "lines": ["%s ÷ %s < □ < %d ÷ %s" % (fr(L), raw(c, d), n, raw(e, f))]})


def q9(r):   # 중상 · 잘못 계산한 식
    kind = r.random() < .6
    while True:
        (a, b) = pfrac(r, (2, 3, 4, 5, 6)); (c, d) = pfrac(r, (2, 3, 4, 5, 6, 8)); w = r.randint(0, 3); X = w + F(c, d); A = F(a, b)
        wrong_val = X * A if kind else X / A; ans = X / A if kind else X * A
        if ans.denominator <= 12 and wrong_val.denominator <= 20 and wrong_val != ans and X != ans: break
    if kind:
        assert (wrong_val / A) / A == ans
        prompt = "어떤 수를 %s(으)로 나누어야 할 것을 잘못하여 곱했더니 %s이(가) 되었습니다. 바르게 계산한 값은 얼마입니까?" % (raw(a, b), fr(wrong_val))
        why = "(어떤 수) = %s ÷ %s = %s, 바른 계산: %s ÷ %s = %s" % (fr(wrong_val), raw(a, b), fr(X), fr(X), raw(a, b), fr(ans))
    else:
        assert (wrong_val * A) * A == ans
        prompt = "어떤 수에 %s을(를) 곱해야 할 것을 잘못하여 나누었더니 %s이(가) 되었습니다. 바르게 계산한 값은 얼마입니까?" % (raw(a, b), fr(wrong_val))
        why = "(어떤 수) = %s × %s = %s, 바른 계산: %s × %s = %s" % (fr(wrong_val), raw(a, b), fr(X), fr(X), raw(a, b), fr(ans))
    wrongs = [X, wrong_val * A if not kind else wrong_val * A * A, wrong_val / A / A if not kind else wrong_val * A, ans + F(1, 2), ans + 1, ans * 2, ans + F(1, 4), ans + F(1, 3), ans / 2]
    return mcv(r, 6, "중상", "잘못 계산한 식 바로잡기", prompt, ans, wrongs, why)


def q10(r):  # 중상 · 수 카드로 만든 진분수
    while True:
        k = r.choice([3, 4, 4]); cards = sorted(r.sample(range(2, 10), k))
        vals = sorted({F(n, d) for n, d in itertools.permutations(cards, 2) if n < d})
        if len(vals) < 3: continue
        ans = vals[-1] / vals[0]
        if ans.denominator <= 12 and ans.denominator > 1: break
    # 전수 조사로 다시 확인
    best = max(F(n, d) / F(p, q) for n, d in itertools.permutations(cards, 2) if n < d for p, q in itertools.permutations(cards, 2) if p < q)
    assert best == ans
    mx = max(((n, d) for n, d in itertools.permutations(cards, 2) if n < d), key=lambda t: F(*t)); mn = min(((n, d) for n, d in itertools.permutations(cards, 2) if n < d), key=lambda t: F(*t))
    wrongs = [vals[-2] / vals[0], vals[-1] / vals[1], vals[0] / vals[-1], F(cards[-2], cards[-1]) / F(cards[0], cards[1]) , vals[-1] * vals[0], ans + F(1, 2), ans + 1, ans + F(1, 4), ans * 2, ans + F(1, 3)]
    return mcv(r, 6, "중상", "수 카드로 만든 분수의 나눗셈", "수 카드 %s 중에서 2장을 골라 한 번씩만 사용하여 진분수를 만들려고 합니다. 만들 수 있는 가장 큰 진분수를 가장 작은 진분수로 나눈 몫은 얼마입니까?" % ", ".join("[%d]" % c for c in cards),
               ans, wrongs, "가장 큰 진분수는 %s, 가장 작은 진분수는 %s입니다. %s ÷ %s = %s" % (raw(*mx), raw(*mn), raw(*mx), raw(*mn), fr(ans)))


def q11(r):  # 상 · 두 번 나누는 실생활
    kind = r.choice(["연료", "수도"])
    while True:
        m = r.choice([6, 8, 9, 10, 12, 15, 16, 18]); (a, b) = pfrac(r, (2, 3, 4, 5, 6)); f = F(a, b); amt = m * f
        den = r.choice([2, 3, 4, 5, 6]); g = F(r.randint(den + 1, 4 * den), den); K = m * g
        if g.denominator > 1 and K.denominator == 1 and amt.denominator <= 6 and g != f and K != amt: break
    assert K / (amt / f) == g and (amt / f) == m
    wrongs = [K / amt, K * f / amt * f, g * f, g / f, g + F(1, 2), g + 1, g - F(1, 2), g + F(1, 4), g * 2]
    if kind == "연료":
        return mcv(r, 6, "상", "두 번 나누는 활용", "휘발유 %s L로 %s km를 가는 자동차가 있습니다. 이 자동차가 같은 빠르기로 %d km를 가려면 휘발유는 몇 L 필요합니까?" % (raw(a, b), fr(amt), K), g, wrongs,
                   "휘발유 1 L로 가는 거리: %s ÷ %s = %d (km), 필요한 휘발유: %d ÷ %d = %s (L)" % (fr(amt), raw(a, b), m, K, m, fr(g)))
    return mcv(r, 6, "상", "두 번 나누는 활용", "%s분 동안 %s L의 물이 일정하게 나오는 수도가 있습니다. 이 수도로 들이가 %d L인 빈 물통을 가득 채우는 데 걸리는 시간은 몇 분입니까?" % (raw(a, b), fr(amt), K), g, wrongs,
               "1분 동안 나오는 물: %s ÷ %s = %d (L), 걸리는 시간: %d ÷ %d = %s (분)" % (fr(amt), raw(a, b), m, K, m, fr(g)))


def q12(r):  # 상 · 전체의 양 구하기
    if r.random() < .5:
        while True:
            b = r.choice([3, 4, 5, 6, 7, 8, 9]); a = r.randint(1, b - 1); k = r.randint(8, 40)
            if gcd(a, b) == 1 and 60 <= b * k <= 280 and a != b - a: break
        N = (b - a) * k; total = b * k
        assert total - total * F(a, b) == N and F(N) / (1 - F(a, b)) == total
        what, unit, verb = r.choice([("동화책", "쪽", "읽었더니"), ("문제집", "쪽", "풀었더니"), ("용돈", "백 원", "썼더니")])
        if unit == "백 원":
            prompt = "지우는 가지고 있던 용돈의 %s을(를) 썼더니 %d00원이 남았습니다. 지우가 처음에 가지고 있던 용돈은 몇 백 원입니까?" % (raw(a, b), N)
        else:
            prompt = "%s 전체의 %s을(를) %s %d쪽이 남았습니다. 이 %s의 전체 쪽수는 몇 쪽입니까?" % (what, raw(a, b), verb, N, what)
        cand = [F(N) / F(a, b), N * b, N + N * F(a, b), total - N, total + N, total + b, total - b, total + 10, total - 10, total + 2 * b, total + 20]
        return mcv(r, 6, "상", "전체의 양 구하기", prompt, total, [w for w in cand if F(w).denominator == 1 and w != N], "남은 양은 전체의 %s입니다. %d ÷ %s = %d" % (raw(b - a, b), N, raw(b - a, b), total))
    while True:
        (p, q) = pfrac(r, (3, 4, 5, 6)); (a, b) = pfrac(r, (2, 4, 5)); T = F(a, b); W = r.randint(2, 6) + F(r.randint(1, 9), 10) * r.choice([0, 1]); W = F(W)
        used = W * F(p, q); A = W + T; B = A - used
        if max(A.denominator, B.denominator, W.denominator) <= 20 and W.denominator <= 10 and used != T: break
    assert (A - B) / F(p, q) == W and A - W == T
    wrongs = [W, A - B, abs(B - (A - B)), A - (A - B) * F(p, q), T + F(1, 2), T + F(1, 4), T + 1, T * 2, T + F(3, 4)]
    return mcv(r, 6, "상", "전체의 양 구하기", "물이 가득 들어 있는 물통의 무게를 재었더니 %s kg이었습니다. 물통에 든 물의 %s을(를) 쓴 뒤 다시 무게를 재었더니 %s kg이었습니다. 빈 물통의 무게는 몇 kg입니까?" % (fr(A), raw(p, q), fr(B)),
               T, wrongs, "쓴 물: %s - %s = %s (kg), 물 전체: %s ÷ %s = %s (kg), 빈 물통: %s - %s = %s (kg)" % (fr(A), fr(B), fr(A - B), fr(A - B), raw(p, q), fr(W), fr(A), fr(W), fr(T)))


# ───────────────────────── 단답형·서술형
def s1(r):   # 중 · 단답
    while True:
        (a, b), (c, d), (e, f) = pfrac(r, (2, 3, 4, 5)), pfrac(r, (3, 4, 5, 6, 8)), pfrac(r, (2, 3, 4, 5, 6))
        X = r.randint(2, 4) + F(a, b); Y = F(c, d); Z = r.randint(1, 2) + F(e, f)
        ans = X / Y
        if len({X, Y, Z}) == 3 and Z < X and ans.denominator <= 12 and ans.denominator > 1 and len({b, d, f}) == 3: break
    nums = [X, Y, Z]; r.shuffle(nums)
    assert max(nums) / min(nums) == ans
    return short(6, "중", "가장 큰 수 ÷ 가장 작은 수", "다음 세 수 중에서 가장 큰 수를 가장 작은 수로 나눈 몫을 구하시오.", fr(ans),
                 "가장 큰 수 %s, 가장 작은 수 %s. %s ÷ %s = %s" % (fr(X), fr(Y), fr(X), fr(Y), fr(ans)), accept=[num(ans)],
                 box={"title": None, "lines": ["%s        %s        %s" % tuple(fr(v) for v in nums)]})


def e1(r):   # 중상 · 서술: 1 L로 칠하는 넓이 / 1 m^2에 필요한 양
    ctx = r.choice([("페인트", "L", "벽", "m^2", "칠했습니다", "칠할 수 있는 벽의 넓이", "칠하는 데 필요한 페인트의 양"),
                    ("비료", "kg", "밭", "m^2", "비료를 주었습니다", "비료를 줄 수 있는 밭의 넓이", "비료를 주는 데 필요한 비료의 양"),
                    ("물감", "L", "천", "m^2", "물들였습니다", "물들일 수 있는 천의 넓이", "물들이는 데 필요한 물감의 양")])
    while True:
        (a, b) = pfrac(r, (3, 4, 5, 6, 8)); (c, d) = pfrac(r, (2, 3, 4, 5, 6)); w = r.randint(1, 3); S = w + F(c, d); P = F(a, b)
        v1 = S / P; v2 = P / S
        if v1.denominator <= 12 and v2.denominator <= 30 and v1.denominator > 1 and b != d: break
    assert v1 * v2 == 1 and v1 * P == S
    n, u, tg, u2, verb, t1, t2 = ctx
    return essay(8, "중상", "단위량 구하기 (나누는 수와 나뉘는 수)",
                 "%s %s %s(으)로 %s %s %s을(를) %s. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) %s 1 %s(으)로 %s은(는) 몇 %s입니까?\n(2) %s 1 %s을(를) %s은(는) 몇 %s입니까?" % (n, raw(a, b), u, tg, fr(S), u2, verb, n, u, t1, u2, tg, u2, t2, u),
                 "(1) %s %s  (2) %s %s" % (fr(v1), u2, fr(v2), u),
                 [("(1) 식 %s ÷ %s을(를) 세움" % (fr(S), raw(a, b)), 2), ("(1) 답 %s %s" % (fr(v1), u2), 2), ("(2) 식 %s ÷ %s을(를) 세움" % (raw(a, b), fr(S)), 2), ("(2) 답 %s %s" % (fr(v2), u), 2)],
                 "(1) (넓이) ÷ (%s의 양) = %s ÷ %s = %s (%s)\n(2) (%s의 양) ÷ (넓이) = %s ÷ %s = %s (%s)" % (n, fr(S), raw(a, b), fr(v1), u2, n, raw(a, b), fr(S), fr(v2), u), lines=40)


def e2(r):   # 상 · 서술: 일정한 빠르기 (양초 / 욕조)
    if r.random() < .5:
        while True:
            R = r.choice([4, 5, 6, 8, 9, 10, 12]); (p, q) = pfrac(r, (3, 4, 5, 6)); A = r.choice([12, 15, 16, 18, 20, 24, 25, 27, 30])
            burnt = R * F(p, q); B = A - burnt; rest = F(B) / R; mins = rest * 60
            if B > 0 and mins.denominator == 1 and 20 <= mins <= 200 and B.denominator > 1: break
        # 다른 방법: 전체 타는 시간에서 지난 시간을 뺀다
        assert (F(A) / R - F(p, q)) * 60 == mins and (A - B) / F(p, q) == R
        return essay(10, "상", "일정한 빠르기로 타는 양초",
                     "길이가 %d cm인 양초에 불을 붙이고 %s시간이 지난 뒤 길이를 재었더니 %s cm였습니다. 양초가 일정한 빠르기로 탄다면, 남은 양초가 모두 타는 데 몇 분이 더 걸리는지 구하시오. (풀이 과정을 쓰시오.)" % (A, raw(p, q), fr(B)),
                     "%d분" % mins,
                     [("탄 길이 %s cm를 구함" % fr(burnt), 2), ("1시간 동안 타는 길이 %d cm를 구함" % R, 3), ("남은 양초가 타는 시간 %s시간을 구함" % fr(rest), 3), ("분으로 고쳐 %d분" % mins, 2)],
                     "탄 길이: %d - %s = %s (cm)\n1시간 동안 타는 길이: %s ÷ %s = %d (cm)\n남은 양초가 타는 시간: %s ÷ %d = %s (시간)\n%s시간 = %d분" % (A, fr(B), fr(burnt), fr(burnt), raw(p, q), R, fr(B), R, fr(rest), fr(rest), mins), lines=46)
    while True:
        R = r.choice([6, 8, 9, 10, 12, 15]); (p, q) = pfrac(r, (2, 3, 4, 5, 6)); V = r.choice([120, 150, 160, 180, 200, 240]); B = r.choice([20, 30, 40, 50, 60])
        w = R * F(p, q); t = F(V - B, R); secs = (t - floor(t)) * 60
        if w.denominator > 1 and t.denominator > 1 and secs.denominator == 1 and 8 <= t <= 30: break
    assert B + t * R == V and w / F(p, q) == R
    return essay(10, "상", "일정한 빠르기로 채우는 물",
                 "들이가 %d L인 욕조에 물이 %d L 들어 있습니다. %s분 동안 %s L의 물이 일정하게 나오는 수도로 이 욕조에 물을 가득 채우려고 합니다. 물을 가득 채우는 데 걸리는 시간은 몇 분 몇 초인지 구하시오. (풀이 과정을 쓰시오.)" % (V, B, raw(p, q), fr(w)),
                 "%d분 %d초" % (floor(t), secs),
                 [("더 넣어야 하는 물 %d L를 구함" % (V - B), 2), ("1분 동안 나오는 물 %d L를 구함" % R, 3), ("걸리는 시간 %s분을 구함" % fr(t), 3), ("%d분 %d초로 나타냄" % (floor(t), secs), 2)],
                 "더 넣어야 하는 물: %d - %d = %d (L)\n1분 동안 나오는 물: %s ÷ %s = %d (L)\n걸리는 시간: %d ÷ %d = %s (분)\n%s분 = %d분 %d초" % (V, B, V - B, fr(w), raw(p, q), R, V - B, R, fr(t), fr(t), floor(t), secs), lines=46)


def e3(r):   # 최상 · 서술: 전체 일의 양을 1로 보기
    cands = []
    for a in range(4, 31):
        for b in range(4, 31):
            if a == b: continue
            for c in range(1, a):
                t = (1 - F(c, a)) / (F(1, a) + F(1, b))
                if t.denominator == 1 and t >= 2 and (F(1, a) + F(1, b)).denominator <= 30: cands.append((a, b, c, int(t)))
    a, b, c, t = r.choice(cands)
    tog = F(1, a) + F(1, b); left = 1 - F(c, a)
    # 하루씩 실제로 해 보며 확인
    done = F(0)
    for _ in range(c): done += F(1, a)
    for _ in range(t): done += F(1, a) + F(1, b)
    assert done == 1 and left / tog == t
    kind = r.choice(["일", "일", "물"])
    if kind == "일":
        n1, n2 = r.choice([("민서", "도윤"), ("하준", "서아"), ("지호", "유나"), ("가 기계", "나 기계")]); job = r.choice(["담장을 칠하는 일", "밭을 가는 일", "벽화를 그리는 일", "책을 정리하는 일"])
        if "기계" in n1: job = r.choice(["물건을 포장하는 일", "부품을 만드는 일"])
        prompt = ("%s을(를) %s이(가) 혼자서 하면 %d일이 걸리고, %s이(가) 혼자서 하면 %d일이 걸립니다. 두 사람(기계)이 하루에 하는 일의 양은 각각 일정합니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                  "(1) 둘이 함께 하루 동안 하는 일의 양은 전체의 몇 분의 몇입니까?\n(2) %s이(가) 혼자서 %d일 동안 일한 뒤, 남은 일을 둘이 함께 하였습니다. 둘이 함께 일한 날은 며칠입니까?") % (job, n1, a, n2, b, n1, c)
        u = "일"; alone = "%s이(가) %d일 동안 한 일" % (n1, c)
    else:
        prompt = ("빈 물탱크에 물을 가득 채우는 데 가 수도만 틀면 %d시간이 걸리고, 나 수도만 틀면 %d시간이 걸립니다. 두 수도에서 나오는 물의 양은 각각 일정합니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
                  "(1) 두 수도를 함께 틀면 1시간 동안 채우는 물의 양은 물탱크 전체의 몇 분의 몇입니까?\n(2) 가 수도만 %d시간 동안 틀어 놓은 뒤, 두 수도를 함께 틀어 나머지를 채웠습니다. 두 수도를 함께 튼 시간은 몇 시간입니까?") % (a, b, c)
        u = "시간"; alone = "가 수도만 %d시간 동안 채운 양" % c
    return essay(14, "최상", "전체를 1로 보는 문제",
                 prompt, "(1) %s  (2) %d%s" % (fr(tog), t, u),
                 [("전체를 1로 보고 각각 %s, %s씩 함을 밝힘" % (raw(1, a), raw(1, b)), 3), ("(1) %s + %s = %s" % (raw(1, a), raw(1, b), fr(tog)), 3), ("남은 양 %s을(를) 구함" % fr(left), 3), ("식 %s ÷ %s을(를) 세움" % (fr(left), fr(tog)), 3), ("(2) 답 %d%s" % (t, u), 2)],
                 "전체의 양을 1이라 하면 1%s에 각각 %s, %s씩 합니다.\n(1) %s + %s = %s\n(2) %s: %s × %d = %s, 남은 양: 1 - %s = %s\n%s ÷ %s = %d (%s)" % (u, raw(1, a), raw(1, b), raw(1, a), raw(1, b), fr(tog), alone, raw(1, a), c, fr(F(c, a)), fr(F(c, a)), fr(left), fr(left), fr(tog), t, u), lines=50)


def build(r, ver):
    items = [q1(r), q2(r), q3(r), q4(r), q5(r), q6(r), q7(r), q8(r), q9(r), q10(r), q11(r), q12(r), s1(r), e1(r), e2(r), e3(r)]
    return finish(r, items)


def selfcheck():
    for s in range(300):
        its = build(random.Random("chk%d" % s), 0); p = check(META, 0, its)
        assert not p, p
