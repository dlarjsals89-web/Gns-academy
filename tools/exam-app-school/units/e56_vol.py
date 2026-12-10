# -*- coding: utf-8 -*-
"""초6-03 넓이와 부피 — ③ 응용·심화 (학교 단원평가형).
범위: 원주와 원의 넓이, 직육면체·정육면체의 겉넓이와 부피, 원기둥의 겉넓이와 부피, 부피·들이 단위.
규칙: 수치는 모두 Fraction 으로 계산하고, 문항마다 assert 로 다른 방법으로 한 번 더 확인한다."""
import math
from fractions import Fraction as F
from gx import *
from gx import _svg

META = dict(unit="e56-vol", tag="초6-03", title="넓이와 부피", grade="초6")
PI = {"3": F(3), "3.1": F(31, 10), "3.14": F(314, 100)}


def d(x):
    """Fraction → 소수 문자열(유한소수만)."""
    x = F(x)
    for k in range(0, 5):
        if (x * 10 ** k).denominator == 1:
            n = int(abs(x) * 10 ** k); s = str(n).rjust(k + 1, "0")
            return ("-" if x < 0 else "") + (s if k == 0 else s[:-k] + "." + s[-k:])
    raise AssertionError("유한소수가 아님: %s" % x)


def mcn(r, pt, lv, topic, prompt, ans, wrongs, why, **kw):
    """수 선택지 문항. 0 이하·무한소수 오답은 버리고, 모자라면 가까운 값으로 채운다."""
    ans = F(ans); ws = []
    for w in list(wrongs) + [ans * 2, ans / 2, ans + 10, ans * 3, ans + 20, ans * 4, ans + 5, ans * 10, ans + 1, ans + 2, ans + 3]:
        w = F(w)
        try: s = d(w)
        except AssertionError: continue
        if w > 0 and w != ans and s not in ws: ws.append(s)
    return mc(r, pt, lv, topic, prompt, d(ans), ws, why, **kw)


# ───────────────────────── 그림 도우미 (검은 선, 회색 채움, 글자 9pt)
def _t(x, y, s, anchor="middle", size=9):
    return '<text x="%.1f" y="%.1f" font-size="%s" text-anchor="%s">%s</text>' % (x, y, size, anchor, s)


def _pg(pts, fill="#fff", w=1.2, dash=False):
    return '<polygon points="%s" fill="%s" stroke="#111" stroke-width="%s" stroke-linejoin="round"%s/>' % (" ".join("%.1f,%.1f" % p for p in pts), fill, w, ' stroke-dasharray="3 2"' if dash else "")


def _ln(x1, y1, x2, y2, dash=False, w=1.1):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="%s"%s/>' % (x1, y1, x2, y2, w, ' stroke-dasharray="3 2"' if dash else "")


def fig_box(a, b, c, la, lb, lc):
    """직육면체 겨냥도. a = 가로, b = 세로(안쪽), c = 높이. la·lb·lc = 변에 붙일 글자."""
    k = 62.0 / max(a, b, c); w, h = a * k, c * k; dx, dy = b * k * 0.5, b * k * 0.32
    x0, y0 = 30, 14 + dy + h; W, H = x0 + w + dx + 44, y0 + 18
    b_ = [_ln(x0 + dx, y0 - dy, x0 + dx, y0 - dy - h, True, .9), _ln(x0 + dx, y0 - dy, x0 + w + dx, y0 - dy, True, .9), _ln(x0, y0, x0 + dx, y0 - dy, True, .9)]
    b_.append('<polygon points="%s" fill="none" stroke="#111" stroke-width="1.2" stroke-linejoin="round"/>' % " ".join("%.1f,%.1f" % p for p in [(x0, y0), (x0 + w, y0), (x0 + w + dx, y0 - dy), (x0 + w + dx, y0 - dy - h), (x0 + dx, y0 - dy - h), (x0, y0 - h)]))
    b_ += [_ln(x0, y0 - h, x0 + w, y0 - h), _ln(x0 + w, y0 - h, x0 + w, y0), _ln(x0 + w, y0 - h, x0 + w + dx, y0 - dy - h)]
    b_ += [_t(x0 + w / 2, y0 + 12, la), _t(x0 + w + dx / 2 + 5, y0 - dy / 2 + 9, lb, "start"), _t(x0 + w + dx + 4, y0 - dy - h / 2 + 3, lc, "start")]
    return _svg(int(W), int(H), "".join(b_))


def fig_net(top, side):
    """원기둥의 전개도. top = 옆면(직사각형)의 가로에 붙일 글자, side = 세로에 붙일 글자."""
    rr = 12; w = 2 * 3.14 * rr; h = 34; x0 = 18; y0 = 2 * rr + 6
    b_ = ['<circle cx="%.1f" cy="%.1f" r="%d" fill="#ddd" stroke="#111" stroke-width="1.2"/>' % (x0 + w * 0.3, y0 - rr, rr),
          '<circle cx="%.1f" cy="%.1f" r="%d" fill="#ddd" stroke="#111" stroke-width="1.2"/>' % (x0 + w * 0.3, y0 + h + rr, rr),
          _pg([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]),
          _t(x0 + w * 0.68, y0 - 4, top), _t(x0 + w + 4, y0 + h / 2 + 3, side, "start")]
    return _svg(int(x0 + w + 40), int(y0 + h + 2 * rr + 6), "".join(b_))


def fig_shade(kind, lab1, lab2=""):
    """색칠한 부분. kind = 'sq-circle'(정사각형 안의 원), 'ring'(큰 원 안의 작은 원), 'quarter'(정사각형 안의 원의 1/4)."""
    b_ = []
    if kind == "sq-circle":
        s = 70; x0, y0 = 14, 8
        b_.append(_pg([(x0, y0), (x0 + s, y0), (x0 + s, y0 + s), (x0, y0 + s)], "#ddd"))
        b_.append('<circle cx="%d" cy="%d" r="%d" fill="#fff" stroke="#111" stroke-width="1.2"/>' % (x0 + s / 2, y0 + s / 2, s / 2))
        b_.append(_t(x0 + s / 2, y0 + s + 12, lab1)); W, H = x0 + s + 14, y0 + s + 18
    elif kind == "ring":
        R, q = 36, float(lab2[1]); cx, cy = 44, 42
        b_.append('<circle cx="%d" cy="%d" r="%d" fill="#ddd" stroke="#111" stroke-width="1.2"/>' % (cx, cy, R))
        b_.append('<circle cx="%d" cy="%d" r="%.1f" fill="#fff" stroke="#111" stroke-width="1.2"/>' % (cx, cy, R * q))
        b_.append('<circle cx="%d" cy="%d" r="1.6" fill="#111"/>' % (cx, cy))
        b_.append(_ln(cx, cy, cx + R * q, cy, False, .9)); b_.append(_ln(cx, cy, cx - R * 0.707, cy + R * 0.707, False, .9))
        b_.append(_t(cx + R * q / 2, cy - 3, lab1, size=8)); b_.append(_t(cx - R * 0.707 - 2, cy + R * 0.707 + 11, lab2[0], size=8)); W, H = 2 * cx + 6, cy + R + 16
    else:
        s = 70; x0, y0 = 14, 8
        b_.append(_pg([(x0, y0), (x0 + s, y0), (x0 + s, y0 + s), (x0, y0 + s)], "#ddd"))
        b_.append('<path d="M%d,%d L%d,%d A%d,%d 0 0 1 %d,%d Z" fill="#fff" stroke="#111" stroke-width="1.2"/>' % (x0, y0 + s, x0, y0, s, s, x0 + s, y0 + s))
        b_.append(_t(x0 + s / 2, y0 + s + 12, lab1)); W, H = x0 + s + 14, y0 + s + 18
    return _svg(int(W), int(H), "".join(b_))


def fig_step(W_, H_, w_, h_, D_):
    """ㄴ자 모양 입체(계단 모양 기둥). 앞면: 가로 W_, 높이 H_ 인 직사각형의 오른쪽 위에서 가로 w_, 높이 h_ 를 잘라 낸 모양. D_ = 안쪽 길이."""
    k = 66.0 / max(W_, H_); dx, dy = D_ * k * 0.5, D_ * k * 0.32
    x0 = 46; y0 = 12 + dy + H_ * k
    P = lambda x, y, s=0: (x0 + x * k + s * dx, y0 - y * k - s * dy)
    faces = [[P(W_, 0), P(W_, 0, 1), P(W_, H_ - h_, 1), P(W_, H_ - h_)],
             [P(W_ - w_, H_ - h_), P(W_, H_ - h_), P(W_, H_ - h_, 1), P(W_ - w_, H_ - h_, 1)],
             [P(W_ - w_, H_ - h_), P(W_ - w_, H_), P(W_ - w_, H_, 1), P(W_ - w_, H_ - h_, 1)],
             [P(0, H_), P(W_ - w_, H_), P(W_ - w_, H_, 1), P(0, H_, 1)],
             [P(0, 0), P(W_, 0), P(W_, H_ - h_), P(W_ - w_, H_ - h_), P(W_ - w_, H_), P(0, H_)]]
    b_ = [_pg(f) for f in faces]
    b_.append(_t(P(W_ / 2.0, 0)[0], y0 + 12, "%d cm" % W_))
    b_.append(_t(x0 - 4, P(0, H_ / 2.0)[1] + 3, "%d cm" % H_, "end"))
    b_.append(_t(P(W_, 0, .5)[0] + 5, P(W_, 0, .5)[1] + 9, "%d cm" % D_, "start"))
    b_.append(_t(P(W_ - w_ / 2.0, H_ - h_)[0], P(0, H_ - h_)[1] + 11, "%d cm" % w_, size=8.5))
    b_.append(_t(P(W_ - w_, 0)[0] - 3, P(0, H_ - h_ / 2.0)[1] + 3, "%d cm" % h_, "end", 8.5))
    return _svg(int(x0 + W_ * k + dx + 40), int(y0 + 18), "".join(b_))


def fig_tank(h0, rod):
    """수조 앞에서 본 모양 두 개: (가) 막대를 넣기 전, (나) 막대를 세운 뒤."""
    b_ = []; w, H = 62, 64; lv0, lv1 = 26, 38
    for i, x0 in enumerate((14, 118)):
        y0 = 10; lv = (lv0, lv1)[i]
        b_.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#ddd" stroke="none"/>' % (x0, y0 + H - lv, w, lv))
        if i == 1: b_.append('<rect x="%d" y="%d" width="14" height="%d" fill="#fff" stroke="#111" stroke-width="1.1"/>' % (x0 + 24, y0 + 4, H - 4))
        b_.append('<polyline points="%d,%d %d,%d %d,%d %d,%d" fill="none" stroke="#111" stroke-width="1.4"/>' % (x0, y0, x0, y0 + H, x0 + w, y0 + H, x0 + w, y0))
        b_.append(_ln(x0, y0 + H - lv, x0 + w, y0 + H - lv, False, .8) if i == 0 else _ln(x0, y0 + H - lv, x0 + 24, y0 + H - lv, False, .8) + _ln(x0 + 38, y0 + H - lv, x0 + w, y0 + H - lv, False, .8))
        b_.append(_t(x0 + w + 3, y0 + H - lv / 2.0 + 3, (h0, "? cm")[i], "start", 8.5))
        b_.append(_t(x0 + w / 2.0, y0 + H + 12, ("넣기 전", "세운 뒤")[i], size=8.5))
        if i == 1: b_.append(_t(x0 + 31, y0 + 1, rod, size=8))
    return _svg(214, 92, "".join(b_))


# ───────────────────────── 문항
CM3 = {"m^3": 1000000, "cm^3": 1, "L": 1000, "mL": 1}


def q1(r):   # 하 · 부피와 들이의 단위 (옳은 것 / 옳지 않은 것)
    def stmt(true):
        u1, u2 = r.choice([("m^3", "cm^3"), ("m^3", "L"), ("L", "cm^3"), ("cm^3", "L"), ("L", "mL"), ("cm^3", "m^3"), ("mL", "L"), ("cm^3", "mL")])
        v1 = F(r.choice([2, 3, 4, 5, 7, 12, 25, 36, 48, 6, 9]), r.choice([1, 1, 10]))
        if CM3[u1] < CM3[u2]: v1 = v1 * r.choice([1000, 10000, 100000])
        v2 = v1 * CM3[u1] / CM3[u2]
        if not true: v2 = v2 * r.choice([10, F(1, 10), 100, F(1, 100), 1000, F(1, 1000)])
        if v2 >= 100000000 or (v2 * 1000).denominator != 1 or (v1 * 10).denominator != 1: return stmt(true)
        assert (v1 * CM3[u1] == v2 * CM3[u2]) == true
        return "%s %s = %s %s" % (d(v1), u1, d(v2), u2)
    want_true = r.random() < .5
    while True:
        right = stmt(want_true); others = [stmt(not want_true) for _ in range(4)]
        if len(set([right] + others)) == 5 and len({s.split(" = ")[0] for s in [right] + others}) == 5: break
    return mcfix(r, 4, "하", "부피와 들이의 단위", "다음 중 %s 것은 어느 것입니까?" % ("옳은" if want_true else "옳지 않은"), right, others,
                 "1 m^3 = 1000000 cm^3 = 1000 L, 1 L = 1000 cm^3 = 1000 mL, 1 cm^3 = 1 mL 임을 이용합니다.")


def q2(r):   # 하 · 원의 넓이
    pk = r.choice(["3.1", "3.14"]); p = PI[pk]
    rad = r.choice([2, 3, 4, 5, 6, 7, 8, 10] if pk == "3.1" else [2, 3, 4, 5, 6, 10, 20]); ans = p * rad * rad
    assert ans == sum(p * (2 * i - 1) for i in range(1, rad + 1))       # 1 + 3 + … + (2r - 1) = r × r
    if r.random() < .5:
        prompt = "지름이 %d cm인 원의 넓이는 몇 cm^2입니까? (원주율: %s)" % (2 * rad, pk)
        wr = [p * 4 * rad * rad, p * 2 * rad, p * rad, p * rad * rad * 2, p * rad * 4]
        why = "반지름은 %d cm이므로 %s × %d × %d = %s (cm^2)입니다." % (rad, pk, rad, rad, d(ans))
    else:
        prompt = "컴퍼스를 %d cm만큼 벌려서 원을 그렸습니다. 그린 원의 넓이는 몇 cm^2입니까? (원주율: %s)" % (rad, pk)
        wr = [p * 2 * rad, p * rad, p * rad * rad / 4 if rad % 2 == 0 else p * rad * 4, p * rad * rad * 2, p * 4 * rad * rad]
        why = "컴퍼스를 벌린 길이가 반지름입니다. %s × %d × %d = %s (cm^2)." % (pk, rad, rad, d(ans))
    return mcn(r, 4, "하", "원의 넓이", prompt, ans, wr, why)


def q3(r):   # 하 · 직육면체 (그림)
    while True:
        a, b, c = r.choice([5, 6, 7, 8, 9, 10, 12]), r.choice([3, 4, 5, 6, 7, 8]), r.choice([3, 4, 5, 6, 8, 9])
        if len({a, b, c}) == 3: break
    V = a * b * c; S = 2 * (a * b + b * c + c * a)
    assert S == sum([a * b, a * b, b * c, b * c, c * a, c * a])
    if r.random() < .5:
        fig = fig_box(a, b, c, "%d cm" % a, "%d cm" % b, "%d cm" % c)
        return mcn(r, 5, "하", "직육면체의 겉넓이", "오른쪽 직육면체의 겉넓이는 몇 cm^2입니까?", S,
                   [a * b + b * c + c * a, V, 2 * (a * b + b * c), 4 * (a + b + c), S + 2 * a * b, 2 * V, S - 2 * b * c, S + 10], "(%d × %d + %d × %d + %d × %d) × 2 = %d (cm^2)." % (a, b, b, c, c, a, S), fig=fig)
    fig = fig_box(a, b, c, "%d cm" % a, "%d cm" % b, "□ cm")
    assert F(V, a * b) == c
    return mcn(r, 5, "하", "직육면체의 부피", "오른쪽 직육면체의 부피가 %d cm^3일 때, □ 안에 알맞은 수는 얼마입니까?" % V, c,
               [F(V, a + b) if V % (a + b) == 0 else c + 2, F(V, a), F(V, b), c + 1, c - 1, c + 3, c * 2, a + b], "%d × %d × □ = %d에서 □ = %d ÷ %d = %d." % (a, b, V, V, a * b, c), fig=fig)


def q4(r):   # 중 · 원주 ↔ 원의 넓이
    pk = r.choice(["3", "3.1"]); p = PI[pk]; rad = r.choice([3, 4, 5, 6, 7, 8, 9, 10]); C = 2 * p * rad; A = p * rad * rad
    assert [x for x in range(1, 40) if p * x * x == A] == [rad] and C / p / 2 == rad
    if r.random() < .5:
        return mcn(r, 5, "중", "원주와 원의 넓이", "원주가 %s cm인 원이 있습니다. 이 원의 넓이는 몇 cm^2입니까? (원주율: %s)" % (d(C), pk), A,
                   [p * 4 * rad * rad, C * rad, p * rad * 2 * 2, p * rad, A / 2, C * 2, p * (rad + 1) * (rad + 1), p * (rad - 1) * (rad - 1)],
                   "지름: %s ÷ %s = %d (cm), 반지름: %d cm. 넓이: %s × %d × %d = %s (cm^2)." % (d(C), pk, 2 * rad, rad, pk, rad, rad, d(A)))
    return mcn(r, 5, "중", "원주와 원의 넓이", "넓이가 %s cm^2인 원이 있습니다. 이 원의 원주는 몇 cm입니까? (원주율: %s)" % (d(A), pk), C,
               [p * rad, C * 2, A / rad / 2 if (A / rad / 2) != C else C + 1, p * rad * rad * 2, 2 * rad, p * (2 * rad + 2), p * (2 * rad - 2), C + p],
               "%s ÷ %s = %d = %d × %d이므로 반지름은 %d cm. 원주: %d × %s = %s (cm)." % (d(A), pk, rad * rad, rad, rad, rad, 2 * rad, pk, d(C)))


def q5(r):   # 중 · 들이 (실생활)
    k = r.choice(["수조", "탱크", "채우기"])
    if k == "수조":
        a, b, h = r.choice([30, 40, 50, 60]), r.choice([20, 25, 30, 35]), r.choice([12, 15, 18, 24, 16]); V = F(a * b * h, 1000)
        assert V * 1000 == a * b * h
        return mcn(r, 5, "중", "부피와 들이", "안치수가 가로 %d cm, 세로 %d cm인 직육면체 모양의 수조에 물을 높이 %d cm까지 담았습니다. 담은 물은 몇 L입니까?" % (a, b, h), V,
                   [V * 10, V / 10, V * 1000, V * 100, F(a * b, 1000), F((a + b) * h, 100), V + 3, V + 6], "%d × %d × %d = %d (cm^3)이고 1000 cm^3 = 1 L이므로 %s L입니다." % (a, b, h, a * b * h, d(V)))
    if k == "탱크":
        a, b, h = F(r.choice([2, 3, 4, 5])), F(r.choice([12, 15, 18, 25]), 10), F(r.choice([8, 12, 15, 5]), 10); V = a * b * h; L = V * 1000
        assert L == (a * 100) * (b * 100) * (h * 100) / 1000
        return mcn(r, 5, "중", "부피와 들이", "안치수가 가로 %s m, 세로 %s m, 높이 %s m인 직육면체 모양의 물탱크가 있습니다. 이 물탱크에 물을 가득 채우면 물은 몇 L입니까?" % (d(a), d(b), d(h)), L,
                   [L / 10, L * 10, L / 100, L / 1000, L * 100, L + 500, L + 1000, L * 2], "%s × %s × %s = %s (m^3)이고 1 m^3 = 1000 L이므로 %s L입니다." % (d(a), d(b), d(h), d(V), d(L)))
    while True:
        a, b, h, q = r.choice([40, 50, 60, 80]), r.choice([30, 40, 50]), r.choice([20, 25, 30, 40]), r.choice([2, 3, 4, 5, 6, 8])
        T = F(a * b * h, 1000 * q)
        if T.denominator == 1 and 4 <= T <= 40: break
    assert T * q * 1000 == a * b * h
    return mcn(r, 5, "중", "부피와 들이", "안치수가 가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체 모양의 빈 수조에 1분에 %d L씩 나오는 수도로 물을 받으려고 합니다. 수조를 가득 채우는 데 몇 분이 걸립니까?" % (a, b, h, q), T,
               [T * q, T * 10, T / 10, T + q, T - 2, T + 4, T * 2, T + 5], "수조의 들이는 %d cm^3 = %s L이므로 %s ÷ %d = %d (분)입니다." % (a * b * h, d(F(a * b * h, 1000)), d(F(a * b * h, 1000)), q, T))


def q6(r):   # 중 · 원기둥의 전개도 (그림)
    pk = r.choice(["3", "3.1"]); p = PI[pk]; rad = r.choice([2, 3, 4, 5, 6] if pk == "3" else [2, 3, 5, 10]); h = r.choice([4, 5, 6, 7, 8, 9, 10]); C = 2 * p * rad
    fig = fig_net("%s cm" % d(C), "%d cm" % h); V = p * rad * rad * h; S = 2 * p * rad * rad + C * h
    assert S == C * (rad + h) and V == C * rad * h / 2
    head = "오른쪽 그림은 원기둥의 전개도입니다. 옆면의 가로가 %s cm, 세로가 %d cm일 때, " % (d(C), h)
    base = "옆면의 가로는 밑면의 둘레와 같으므로 지름은 %s ÷ %s = %d (cm), 반지름은 %d cm입니다. " % (d(C), pk, 2 * rad, rad)
    if r.random() < .5:
        return mcn(r, 5, "중", "원기둥의 전개도와 부피", head + "이 원기둥의 부피는 몇 cm^3입니까? (원주율: %s)" % pk, V,
                   [C * h, p * 4 * rad * rad * h, p * rad * rad, C * C * h / 4 if C * C * h / 4 != V else V + 7, S, V * 2, V / 2, p * rad * h],
                   base + "부피: %s × %d × %d × %d = %s (cm^3)." % (pk, rad, rad, h, d(V)), fig=fig)
    return mcn(r, 5, "중", "원기둥의 전개도와 겉넓이", head + "이 원기둥의 겉넓이는 몇 cm^2입니까? (원주율: %s)" % pk, S,
               [C * h, p * rad * rad + C * h, V if V != S else S + 9, 2 * p * rad * rad, S * 2, p * 4 * rad * rad * 2 + C * h, C * h * 2, S + p * rad],
               base + "한 밑면의 넓이는 %s cm^2, 옆넓이는 %s × %d = %s (cm^2)이므로 겉넓이는 %s × 2 + %s = %s (cm^2)." % (d(p * rad * rad), d(C), h, d(C * h), d(p * rad * rad), d(C * h), d(S)), fig=fig)


def q7(r):   # 중 · 색칠한 부분의 넓이 (그림)
    k = r.choice(["sq-circle", "ring", "quarter"])
    if k == "sq-circle":
        pk = r.choice(["3.1", "3.14"]); p = PI[pk]; rad = r.choice([2, 3, 4, 5, 6, 10]); s = 2 * rad; ans = s * s - p * rad * rad
        assert ans == (4 - p) * rad * rad
        return mcn(r, 5, "중", "색칠한 부분의 넓이", "오른쪽 그림은 한 변의 길이가 %d cm인 정사각형 안에 꼭 맞는 원을 그린 것입니다. 색칠한 부분의 넓이는 몇 cm^2입니까? (원주율: %s)" % (s, pk), ans,
                   [p * rad * rad, s * s - p * rad * 2, abs(p * s * s - s * s), s * s, s * s - p * rad, ans * 2, ans + rad, ans / 2],
                   "정사각형의 넓이 %d cm^2에서 반지름 %d cm인 원의 넓이 %s cm^2를 뺍니다. %d - %s = %s (cm^2)." % (s * s, rad, d(p * rad * rad), s * s, d(p * rad * rad), d(ans)), fig=fig_shade(k, "%d cm" % s))
    if k == "ring":
        pk = r.choice(["3", "3.1"]); p = PI[pk]; R, q = r.choice([(6, 2), (6, 4), (8, 4), (8, 6), (10, 5), (10, 6), (9, 6), (5, 3), (7, 3), (10, 8), (12, 8)]); ans = p * (R * R - q * q)
        assert ans == p * (R + q) * (R - q)
        return mcn(r, 5, "중", "색칠한 부분의 넓이", "오른쪽 그림과 같이 중심이 같고 반지름이 각각 %d cm, %d cm인 두 원이 있습니다. 색칠한 부분의 넓이는 몇 cm^2입니까? (원주율: %s)" % (R, q, pk), ans,
                   [p * (R - q) * (R - q), p * R * R, p * q * q, 2 * p * (R - q), p * (R * R + q * q), ans * 2, ans / 2, p * (R - q)],
                   "큰 원의 넓이 %s cm^2에서 작은 원의 넓이 %s cm^2를 뺍니다. %s - %s = %s (cm^2)." % (d(p * R * R), d(p * q * q), d(p * R * R), d(p * q * q), d(ans)), fig=fig_shade(k, "%d cm" % q, ("%d cm" % R, F(q, R))))
    pk = r.choice(["3", "3.1", "3.14"]); p = PI[pk]; s = r.choice([4, 6, 8, 10, 12, 20]); ans = s * s - p * s * s / 4
    assert ans * 4 == (4 - p) * s * s
    return mcn(r, 5, "중", "색칠한 부분의 넓이", "오른쪽 그림은 한 변의 길이가 %d cm인 정사각형 안에 정사각형의 한 변을 반지름으로 하는 원의 [[1/4]]을 그린 것입니다. 색칠한 부분의 넓이는 몇 cm^2입니까? (원주율: %s)" % (s, pk), ans,
               [p * s * s / 4, abs(s * s - p * s * s / 16), s * s - p * s / 2, abs(p * s * s - s * s), ans * 2, ans / 2, s * s, ans + s],
               "정사각형의 넓이 %d cm^2에서 반지름 %d cm인 원의 넓이의 [[1/4]]인 %s cm^2를 뺍니다. %d - %s = %s (cm^2)." % (s * s, s, d(p * s * s / 4), s * s, d(p * s * s / 4), d(ans)), fig=fig_shade(k, "%d cm" % s))


def q8(r):   # 중 · <보기> 원기둥의 크기 변화
    rad, h, m = r.choice([2, 3, 4, 5]), r.choice([3, 4, 5, 6, 7, 8]), r.choice([2, 3]); p = F(3)
    what = r.choice(["반지름", "높이"])
    r2, h2 = (rad * m, h) if what == "반지름" else (rad, h * m)
    base = lambda x, y: p * x * x; circ = lambda x, y: 2 * p * x; side = lambda x, y: 2 * p * x * y; vol = lambda x, y: p * x * x * y; sur = lambda x, y: 2 * p * x * x + 2 * p * x * y
    ratio = lambda f: f(r2, h2) / f(rad, h)
    cand = [("나의 한 밑면의 넓이는 가의 한 밑면의 넓이의 %d배입니다.", base, [m, m * m]), ("나의 밑면의 둘레는 가의 밑면의 둘레의 %d배입니다.", circ, [m, m * m]),
            ("나의 옆넓이는 가의 옆넓이의 %d배입니다.", side, [m, m * m]), ("나의 부피는 가의 부피의 %d배입니다.", vol, [m, m * m]), ("나의 겉넓이는 가의 겉넓이의 %d배입니다.", sur, [m, m * m])]
    if what == "높이": cand[0] = ("나와 가의 한 밑면의 넓이는 같습니다.", base, [1]); cand[1] = ("나의 밑면의 둘레는 가의 밑면의 둘레의 %d배입니다.", circ, [m])
    while True:
        st = []
        for txt, f, ks in r.sample(cand, 4):
            kk = r.choice(ks); st.append((txt % kk if "%d" in txt else txt, ratio(f) == kk))
        if 1 <= sum(t for _, t in st) <= 3: break
    return bogi(r, 5, "중", "원기둥의 크기 변화", "밑면의 반지름이 %d cm, 높이가 %d cm인 원기둥 가가 있습니다. 가의 %s만 %d배로 늘여 만든 원기둥을 나라고 할 때, 옳은 것만을 <보기>에서 있는 대로 고른 것은 어느 것입니까?" % (rad, h, "밑면의 반지름" if what == "반지름" else "높이", m), st,
                "나는 밑면의 반지름 %d cm, 높이 %d cm입니다. 밑넓이·둘레·옆넓이·부피·겉넓이를 각각 구해 비교합니다(겉넓이는 %s배)." % (r2, h2, num(ratio(sur))))


def q9(r):   # 중상 · 조건을 모두 만족하는 원기둥
    pk = r.choice(["3", "3.1"]); p = PI[pk]; rad = r.choice([2, 3, 4, 5, 6] if pk == "3" else [2, 5, 10, 3]); C = 2 * p * rad
    kind = r.choice([1, 2, 3])
    if kind == 1: h = 2 * rad; cond = "높이는 밑면의 지름과 같습니다."
    elif kind == 2: h = 4 * rad; cond = "높이는 밑면의 지름의 2배입니다."
    else: e = r.choice([2, 3, 4, 5]); h = rad + e; cond = "높이는 밑면의 반지름보다 %d cm 더 깁니다." % e
    V = p * rad * rad * h; assert V == C * rad * h / 2 and C / p == 2 * rad
    return mcn(r, 6, "중상", "조건을 만족하는 원기둥", "다음 조건을 모두 만족하는 원기둥의 부피는 몇 cm^3입니까? (원주율: %s)" % pk, V,
               [p * 4 * rad * rad * h, C * h, p * rad * rad * (2 * rad if kind == 3 else rad), p * rad * rad, V * 2, V / 2, C * rad * h, p * rad * h],
               "밑면의 지름: %s ÷ %s = %d (cm), 반지름 %d cm, 높이 %d cm. 부피: %s × %d × %d × %d = %s (cm^3)." % (d(C), pk, 2 * rad, rad, h, pk, rad, rad, h, d(V)),
               box={"title": "조건", "lines": ["(가) 밑면의 둘레는 %s cm입니다." % d(C), "(나) " + cond]})


def q10(r):  # 중상 · 쌓기와 채우기
    if r.random() < .5:
        while True:
            a, b, c = sorted(r.sample([2, 3, 4, 5, 6, 8, 9, 10, 12], 3), reverse=True)
            L = a * b // math.gcd(a, b); L = L * c // math.gcd(L, c); n = (L // a) * (L // b) * (L // c)
            if L <= 60 and 10 <= n <= 400 and L not in (a, b, c): break
        assert L == min(x for x in range(1, 1000) if x % a == 0 and x % b == 0 and x % c == 0) and n * a * b * c == L ** 3
        return mcn(r, 6, "중상", "직육면체로 정육면체 만들기", "가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체 모양의 나무토막을 같은 방향으로 빈틈없이 쌓아 가장 작은 정육면체를 만들려고 합니다. 나무토막은 모두 몇 개 필요합니까?" % (a, b, c), n,
                   [L, (L // a) + (L // b) + (L // c), a * b * c, F(L * L, a * b) if (L * L) % (a * b) == 0 else n + 6, n * 2, n + L, n // 2 if n % 2 == 0 else n + 12, L * 3],
                   "정육면체의 한 모서리는 %d, %d, %d의 최소공배수인 %d cm입니다. %d × %d × %d = %d (개)." % (a, b, c, L, L // a, L // b, L // c, n))
    while True:
        A, B, C, e = r.choice([20, 25, 30, 35, 40]), r.choice([14, 15, 18, 21, 22]), r.choice([10, 11, 13, 16, 17]), r.choice([3, 4, 6, 7])
        n = (A // e) * (B // e) * (C // e); naive = (A * B * C) // (e ** 3)
        if naive != n and (A % e or B % e or C % e) and n >= 6: break
    assert n == sum(1 for i in range(0, A - e + 1, e) for j in range(0, B - e + 1, e) for k in range(0, C - e + 1, e))
    return mcn(r, 6, "중상", "상자에 정육면체 넣기", "안치수가 가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체 모양의 상자에 한 모서리의 길이가 %d cm인 정육면체 모양의 주사위를 넣으려고 합니다. 주사위를 자르지 않고 가지런히 쌓아 넣을 때, 최대 몇 개까지 넣을 수 있습니까?" % (A, B, C, e), n,
               [naive, (A // e) * (B // e), (A // e) + (B // e) + (C // e), (A // e + 1) * (B // e) * (C // e), n + (A // e), n * 2, naive + 1, n - (B // e)],
               "가로로 %d개, 세로로 %d개, 높이로 %d층까지 넣을 수 있으므로 %d × %d × %d = %d (개)입니다. (부피끼리 나누면 안 됩니다.)" % (A // e, B // e, C // e, A // e, B // e, C // e, n))


def q11(r):  # 상 · 물에 잠긴 물체의 부피
    k = r.choice(["돌", "높이", "원기둥"])
    if k == "원기둥":
        rad = r.choice([4, 5, 6, 10]); h1 = r.choice([6, 8, 10, 12]); up = F(r.choice([3, 4, 5, 6, 8, 5, 3]), r.choice([1, 2])); V = 3 * rad * rad * up
        assert 3 * rad * rad * (h1 + up) - 3 * rad * rad * h1 == V
        return mcn(r, 6, "상", "물에 잠긴 물체의 부피", "밑면의 반지름이 %d cm인 원기둥 모양의 그릇에 물이 %d cm 높이만큼 들어 있습니다. 이 그릇에 돌을 완전히 잠기도록 넣었더니 물의 높이가 %s cm가 되었습니다. 돌의 부피는 몇 cm^3입니까? (원주율: 3, 물은 넘치지 않았습니다.)" % (rad, h1, d(h1 + up)), V,
                   [3 * rad * rad * (h1 + up), 3 * rad * rad * h1, 6 * rad * up, 3 * 4 * rad * rad * up, rad * rad * up, V * 2, V / 2, V + 3 * rad * rad],
                   "늘어난 물의 높이는 %s cm입니다. 돌의 부피는 높이 %s cm만큼의 물의 부피와 같으므로 3 × %d × %d × %s = %s (cm^3)." % (d(up), d(up), rad, rad, d(up), d(V)))
    a, b = r.choice([20, 25, 30, 40]), r.choice([12, 15, 16, 20]); h1 = r.choice([8, 10, 12, 14]); up = F(r.choice([3, 4, 5, 6, 7, 5, 3]), r.choice([1, 2])); V = a * b * up
    assert a * b * (h1 + up) - a * b * h1 == V
    if k == "돌":
        return mcn(r, 6, "상", "물에 잠긴 물체의 부피", "안치수가 가로 %d cm, 세로 %d cm인 직육면체 모양의 수조에 물이 %d cm 높이만큼 들어 있습니다. 이 수조에 돌을 완전히 잠기도록 넣었더니 물의 높이가 %s cm가 되었습니다. 돌의 부피는 몇 cm^3입니까? (물은 넘치지 않았습니다.)" % (a, b, h1, d(h1 + up)), V,
                   [a * b * (h1 + up), a * b * h1, (a + b) * up, a * b, V * 2, V / 2, V + a * b, a * up * 2],
                   "늘어난 물의 높이는 %s cm입니다. 돌의 부피는 높이 %s cm만큼의 물의 부피와 같으므로 %d × %d × %s = %s (cm^3)." % (d(up), d(up), a, b, d(up), d(V)))
    return mcn(r, 6, "상", "물에 잠긴 물체의 부피", "안치수가 가로 %d cm, 세로 %d cm인 직육면체 모양의 수조에 물이 %d cm 높이만큼 들어 있습니다. 이 수조에 부피가 %s cm^3인 쇠구슬을 완전히 잠기도록 넣으면 물의 높이는 몇 cm가 됩니까? (물은 넘치지 않습니다.)" % (a, b, h1, d(V)), h1 + up,
               [up, h1 + up * 2, h1 + up / 2, h1 + up + 1, h1 + up - 1, h1 + up + 2, h1 * 2, h1 + up + F(1, 2)],
               "수조의 밑넓이는 %d cm^2이므로 물의 높이는 %s ÷ %d = %s (cm)만큼 높아집니다. %d + %s = %s (cm)." % (a * b, d(V), a * b, d(up), h1, d(up), d(h1 + up)))


def q12(r):  # 상 · 계단 모양 입체 (그림)
    while True:
        W_, H_, w_, h_, D_ = r.choice([8, 9, 10, 12]), r.choice([6, 7, 8, 9, 10]), r.choice([3, 4, 5, 6]), r.choice([2, 3, 4, 5]), r.choice([4, 5, 6, 8])
        if W_ - w_ >= 3 and H_ - h_ >= 3 and len({W_, H_, D_}) == 3: break
    front = W_ * H_ - w_ * h_; V = front * D_; S = 2 * front + 2 * (W_ + H_) * D_
    assert V == (W_ - w_) * H_ * D_ + w_ * (H_ - h_) * D_
    assert S == 2 * front + sum([W_ * D_, H_ * D_, (W_ - w_) * D_, h_ * D_, w_ * D_, (H_ - h_) * D_])
    fig = fig_step(W_, H_, w_, h_, D_)
    if r.random() < .5:
        return mcn(r, 6, "상", "계단 모양 입체의 부피", "오른쪽 그림은 직육면체에서 작은 직육면체 한 개를 잘라 내고 남은 입체도형입니다. 이 입체도형의 부피는 몇 cm^3입니까?", V,
                   [W_ * H_ * D_, W_ * H_ * D_ - w_ * h_, w_ * h_ * D_, (W_ - w_) * (H_ - h_) * D_, (W_ * H_ + w_ * h_) * D_, front, V + D_ * 2, V - w_ * D_],
                   "처음 직육면체의 부피 %d × %d × %d = %d (cm^3)에서 잘라 낸 부분 %d × %d × %d = %d (cm^3)를 뺍니다. %d cm^3." % (W_, H_, D_, W_ * H_ * D_, w_, h_, D_, w_ * h_ * D_, V), fig=fig)
    S0 = 2 * (W_ * H_ + H_ * D_ + D_ * W_)
    return mcn(r, 6, "상", "계단 모양 입체의 겉넓이", "오른쪽 그림은 직육면체에서 작은 직육면체 한 개를 잘라 내고 남은 입체도형입니다. 이 입체도형의 겉넓이는 몇 cm^2입니까?", S,
               [S0, S0 - 2 * w_ * h_ - (w_ + h_) * D_, front + (W_ + H_) * D_, S - (w_ + h_) * D_, S0 - w_ * h_, 2 * front + (2 * W_ + 2 * H_ - w_ - h_) * D_, S + 2 * w_ * h_ + 6, V],
               "앞과 뒤의 넓이는 각각 %d × %d - %d × %d = %d (cm^2)입니다. 옆으로 둘러싼 면의 넓이의 합은 앞면의 둘레 (%d + %d) × 2 = %d (cm)에 %d cm를 곱한 %d cm^2입니다. %d × 2 + %d = %d (cm^2)." % (W_, H_, w_, h_, front, W_, H_, 2 * (W_ + H_), D_, 2 * (W_ + H_) * D_, front, 2 * (W_ + H_) * D_, S), fig=fig)


def s1(r):   # 중 · 단답: 높이 구하기
    if r.random() < .5:
        rad = r.choice([2, 3, 4, 5, 10]); h = r.choice([4, 5, 6, 7, 8, 9, 12]); V = PI["3.14"] * rad * rad * h
        assert V / (PI["3.14"] * rad * rad) == h
        return short(6, "중", "원기둥의 높이", "밑면의 반지름이 %d cm이고 부피가 %s cm^3인 원기둥이 있습니다. 이 원기둥의 높이는 몇 cm입니까? (원주율: 3.14)" % (rad, d(V)), "%d" % h,
                     "한 밑면의 넓이는 3.14 × %d × %d = %s (cm^2)이므로 높이는 %s ÷ %s = %d (cm)." % (rad, rad, d(PI["3.14"] * rad * rad), d(V), d(PI["3.14"] * rad * rad), h), accept=["%d cm" % h, "%dcm" % h], unit="cm")
    while True:
        a, b, h = r.choice([6, 8, 9, 10, 12]), r.choice([4, 5, 6, 7]), r.choice([3, 5, 7, 8, 11])
        if len({a, b, h}) == 3: break
    S = 2 * (a * b + b * h + h * a); assert F(S - 2 * a * b, 2 * (a + b)) == h
    return short(6, "중", "직육면체의 높이", "가로가 %d cm, 세로가 %d cm이고 겉넓이가 %d cm^2인 직육면체가 있습니다. 이 직육면체의 높이는 몇 cm입니까?" % (a, b, S), "%d" % h,
                 "두 밑면의 넓이의 합은 %d cm^2이므로 옆넓이는 %d cm^2입니다. 밑면의 둘레가 %d cm이므로 높이는 %d ÷ %d = %d (cm)." % (2 * a * b, S - 2 * a * b, 2 * (a + b), S - 2 * a * b, 2 * (a + b), h), accept=["%d cm" % h, "%dcm" % h], unit="cm")


def s2(r):   # 중상 · 서술: 롤러로 칠한 넓이
    pk = r.choice(["3.1", "3.14"]); p = PI[pk]; rad = r.choice([3, 4, 5]); w = r.choice([20, 25, 30]); n = r.choice([3, 4, 5, 6, 8]); one = 2 * p * rad * w; tot = one * n
    assert tot == (2 * rad * p) * n * w        # 굴러간 거리 × 폭
    if r.random() < .5:
        return essay(8, "중상", "원기둥의 옆넓이 활용",
                     "밑면의 반지름이 %d cm, 높이가 %d cm인 원기둥 모양의 롤러에 페인트를 묻혀 벽에 대고 한 방향으로 %d바퀴 굴렸습니다. 페인트가 칠해진 부분의 넓이는 몇 cm^2인지 풀이 과정을 쓰고 답을 구하시오. (원주율: %s)" % (rad, w, n, pk),
                     "%s cm^2" % d(tot), [("칠해진 넓이가 롤러의 옆넓이와 관계있음을 앎", 2), ("롤러의 옆넓이 %s cm^2를 구함" % d(one), 4), ("답 %s cm^2를 구함" % d(tot), 2)],
                     "롤러를 한 바퀴 굴리면 롤러의 옆넓이만큼 칠해집니다.\n옆넓이: %d × %s × %d = %s (cm^2)\n%d바퀴: %s × %d = %s (cm^2)" % (2 * rad, pk, w, d(one), n, d(one), n, d(tot)), lines=40)
    return essay(8, "중상", "원기둥의 옆넓이 활용",
                 "밑면의 반지름이 %d cm, 높이가 %d cm인 원기둥 모양의 롤러에 페인트를 묻혀 벽에 대고 한 방향으로 굴렸더니 페인트가 칠해진 부분의 넓이가 %s cm^2였습니다. 롤러를 몇 바퀴 굴렸는지 풀이 과정을 쓰고 답을 구하시오. (원주율: %s)" % (rad, w, d(tot), pk),
                 "%d바퀴" % n, [("한 바퀴 굴릴 때 칠해지는 넓이가 롤러의 옆넓이임을 앎", 2), ("롤러의 옆넓이 %s cm^2를 구함" % d(one), 4), ("답 %d바퀴를 구함" % n, 2)],
                 "롤러를 한 바퀴 굴리면 롤러의 옆넓이만큼 칠해집니다.\n옆넓이: %d × %s × %d = %s (cm^2)\n%s ÷ %s = %d (바퀴)" % (2 * rad, pk, w, d(one), d(tot), d(one), n), lines=40)


def s3(r):   # 상 · 서술: 물 옮겨 담기
    kind = r.choice(["원→직", "직→원"])
    while True:
        rad, a, b, h = r.choice([4, 5, 6, 8, 10]), r.choice([8, 10, 12, 15, 16, 20]), r.choice([5, 6, 8, 9, 10, 12]), r.choice([4, 5, 6, 8, 9, 10, 12, 15])
        if a <= b: continue
        V = 3 * rad * rad * h if kind == "원→직" else a * b * h
        h2 = F(V, a * b) if kind == "원→직" else F(V, 3 * rad * rad)
        if (h2 * 2).denominator == 1 and 3 <= h2 <= 30 and h2 != h: break
    if kind == "원→직":
        assert a * b * h2 == 3 * rad * rad * h
        return essay(10, "상", "물 옮겨 담기",
                     "밑면의 반지름이 %d cm인 원기둥 모양의 그릇 가에 물이 %d cm 높이만큼 들어 있습니다. 이 물을 안치수가 가로 %d cm, 세로 %d cm인 직육면체 모양의 빈 그릇 나에 모두 옮겨 담았습니다. 다음 물음에 답하시오. (원주율: 3, 풀이 과정을 쓰시오.)\n(1) 그릇 가에 들어 있던 물의 부피는 몇 cm^3입니까?\n(2) 그릇 나에 담긴 물의 높이는 몇 cm입니까? (물은 넘치지 않았습니다.)" % (rad, h, a, b),
                     "(1) %d cm^3  (2) %s cm" % (V, d(h2)), [("가의 밑넓이 %d cm^2를 구함" % (3 * rad * rad), 2), ("물의 부피 %d cm^3를 구함" % V, 3), ("나의 밑넓이 %d cm^2를 구함" % (a * b), 2), ("물의 높이 %s cm를 구함" % d(h2), 3)],
                     "(1) 3 × %d × %d × %d = %d (cm^3)\n(2) 물의 부피는 변하지 않습니다. 나의 밑넓이는 %d × %d = %d (cm^2)이므로\n물의 높이는 %d ÷ %d = %s (cm)" % (rad, rad, h, V, a, b, a * b, V, a * b, d(h2)), lines=46)
    assert 3 * rad * rad * h2 == a * b * h
    return essay(10, "상", "물 옮겨 담기",
                 "안치수가 가로 %d cm, 세로 %d cm인 직육면체 모양의 그릇 가에 물이 %d cm 높이만큼 들어 있습니다. 이 물을 밑면의 반지름이 %d cm인 원기둥 모양의 빈 그릇 나에 모두 옮겨 담았습니다. 다음 물음에 답하시오. (원주율: 3, 풀이 과정을 쓰시오.)\n(1) 그릇 가에 들어 있던 물의 부피는 몇 cm^3입니까?\n(2) 그릇 나에 담긴 물의 높이는 몇 cm입니까? (물은 넘치지 않았습니다.)" % (a, b, h, rad),
                 "(1) %d cm^3  (2) %s cm" % (V, d(h2)), [("물의 부피 %d cm^3를 구함" % V, 4), ("나의 밑넓이 %d cm^2를 구함" % (3 * rad * rad), 3), ("물의 높이 %s cm를 구함" % d(h2), 3)],
                 "(1) %d × %d × %d = %d (cm^3)\n(2) 물의 부피는 변하지 않습니다. 나의 밑넓이는 3 × %d × %d = %d (cm^2)이므로\n물의 높이는 %d ÷ %d = %s (cm)" % (a, b, h, V, rad, rad, 3 * rad * rad, V, 3 * rad * rad, d(h2)), lines=46)


def s4(r):   # 최상 · 서술: 수조에 막대를 세우기
    round_ = r.random() < .4
    while True:
        A, B, h = r.choice([20, 24, 25, 30, 36, 40]), r.choice([10, 12, 15, 16, 18, 20]), r.choice([6, 8, 9, 10, 12, 14, 15, 16])
        if round_: s = r.choice([2, 4, 5, 6]); base = 3 * s * s
        else: s = r.choice([4, 5, 6, 8, 10, 12]); base = s * s
        if A < B or (not round_ and s > B - 4) or (round_ and 2 * s > B - 4): continue
        V = A * B * h; rest = A * B - base; h2 = F(V, rest)
        if (h2 * 2).denominator == 1 and 1 <= h2 - h <= 8: break
    rod = int(h2 + 1) + r.choice([4, 5, 6, 8, 10])
    assert rest * h2 == V and h2 < rod and A * B * h2 - base * h2 == V      # 물 + 잠긴 막대 = 수조에서 물 높이까지의 부피
    shape = "밑면의 반지름이 %d cm인 원기둥" % s if round_ else "밑면이 한 변의 길이가 %d cm인 정사각형인 사각기둥" % s
    bexp = "3 × %d × %d = %d" % (s, s, base) if round_ else "%d × %d = %d" % (s, s, base)
    return essay(14, "최상", "수조에 막대 세우기",
                 "안치수가 가로 %d cm, 세로 %d cm인 직육면체 모양의 수조에 물이 %d cm 높이만큼 들어 있습니다. 이 수조에 %s 모양의 쇠막대(높이 %d cm)를 밑면이 수조의 바닥에 닿도록 똑바로 세웠더니, 물은 넘치지 않았고 막대의 윗부분이 물 위로 나왔습니다. 다음 물음에 답하시오. (%s풀이 과정을 쓰시오.)\n(1) 수조에 들어 있는 물의 부피는 몇 cm^3입니까?\n(2) 막대를 세운 뒤 물의 높이는 몇 cm가 됩니까?" % (A, B, h, shape, rod, "원주율: 3, " if round_ else ""),
                 "(1) %d cm^3  (2) %s cm" % (V, d(h2)),
                 [("물의 부피 %d cm^3를 구함" % V, 4), ("막대를 세우면 물이 있는 곳의 밑넓이가 %d - %d = %d (cm^2)가 됨을 설명함" % (A * B, base, rest), 6), ("물의 높이 %s cm를 구함" % d(h2), 4)],
                 "(1) %d × %d × %d = %d (cm^3)\n(2) 막대가 물 위로 나와 있으므로 물은 수조의 바닥에서 막대의 밑면을 뺀 부분 위에만 있습니다.\n막대의 밑넓이: %s (cm^2), 물이 있는 곳의 밑넓이: %d - %d = %d (cm^2)\n물의 부피는 변하지 않으므로 물의 높이는 %d ÷ %d = %s (cm)\n(%s cm는 막대의 높이 %d cm보다 낮으므로 알맞습니다.)" % (A, B, h, V, bexp, A * B, base, rest, V, rest, d(h2), d(h2), rod),
                 fig=fig_tank("%d cm" % h, "막대"), lines=50)


import re

FIG_K = 0.7   # 그림 크기 배율 — A4 한 쪽(1~9번 / 10~16번)에 들어가도록 줄인다
FIG_KX = {9: 0.6, 10: 0.6, 11: 0.6, 15: 0.9}   # 번호(0부터)별 따로 줄일 배율 — 넘침이 잦은 자리


def _shrink(items, k=None):
    k = FIG_K if k is None else k
    def sc(m): return '%s="%gmm"' % (m.group(1), round(float(m.group(2)) * k, 1))
    for i, it in enumerate(items):
        kk = FIG_KX.get(i, k)
        if not it.get("figure") or kk == 1: continue
        g = re.sub(r'(width|height)="([\d.]+)mm"', lambda m: '%s="%gmm"' % (m.group(1), round(float(m.group(2)) * kk, 1)), it["figure"], count=2)
        fk = min(1 / kk, 1.6) * 0.9   # 그림을 줄여도 글자는 인쇄 7.5pt 안팎으로 남긴다
        it["figure"] = re.sub(r'font-size="([\d.]+)"', lambda m: 'font-size="%g"' % round(float(m.group(1)) * fk, 1), g)
    return items


def build(r, ver):
    items = [q1(r), q2(r), q3(r), q4(r), q5(r), q6(r), q7(r), q8(r), q9(r), q10(r), q11(r), q12(r), s1(r), s2(r), s3(r), s4(r)]
    return spread_answers(r, _shrink(items))
