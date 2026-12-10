# -*- coding: utf-8 -*-
"""GNS ③ 응용·심화(단원 통과 시험) 생성 공통 라이브러리.

표기 규칙 (사이트 인쇄 화면의 rich() 가 그대로 그린다 — HTML 을 쓰지 않는다)
  분수  [[3/4]]  (음수는 -[[3/4]])      거듭제곱  x^2, 2^(n+1)      제곱근  √{3}, 2√{5}
  빼기·음수는 그냥 '-' (화면이 − 로 바꾼다)      줄바꿈 '\\n'      곱셈 ×, 나눗셈 ÷, 각 ∠, 삼각형 △, 도 °
문항은 dict 하나. mc()/mcfix()/bogi()/short()/essay() 로만 만든다.
"""
import random, re, json, math
from fractions import Fraction as F

CIRC = "①②③④⑤"
LEVELS = ("하", "중", "중상", "상", "최상")
HIDE = ("answer", "accept", "why", "model", "rubric", "keyPoints", "level")
DROP = ("_c", "_ws", "fixed")   # 내부용 — 출력에서 뺀다


# ───────────────────────── 수 → 문자열
def num(x, sign=False):
    """정수·분수·소수 → 화면 표기. 분수는 [[a/b]], 음수 분수는 -[[a/b]]."""
    if isinstance(x, float):
        if abs(x - round(x)) < 1e-9: x = int(round(x))
        else:
            s = ("%.6f" % x).rstrip("0").rstrip(".")
            return ("+" + s) if (sign and x > 0) else s
    if isinstance(x, F) and x.denominator == 1: x = x.numerator
    if isinstance(x, F):
        s = "[[%d/%d]]" % (abs(x.numerator), x.denominator)
        return ("-" if x < 0 else ("+" if sign else "")) + s
    return ("+%d" % x) if (sign and x > 0) else str(x)


def coef(c, var, first=False):
    """항 하나: coef(-1,'x') → '- x', coef(3,'x',True) → '3x', coef(F(1,2),'x') → '+ [[1/2]]x'. 0 이면 ''."""
    if c == 0: return ""
    a = abs(c); body = (num(a) if (a != 1 or not var) else "") + var
    if first: return ("-" if c < 0 else "") + body
    return ("- " if c < 0 else "+ ") + body


def poly(coefs, var="x"):
    """[a_n, ..., a_1, a_0] → 'x^2 - 3x + 2'. 모든 계수가 0이면 '0'."""
    n = len(coefs) - 1; out = []
    for i, c in enumerate(coefs):
        d = n - i
        v = "" if d == 0 else (var if d == 1 else "%s^%d" % (var, d))
        t = coef(c, v, first=not out)
        if t: out.append(t)
    return " ".join(out) if out else "0"


def lin(a, b, var="x"): return poly([a, b], var)


def sqrt_str(n, k=1):
    """k√n 을 간단히 한 꼴로: sqrt_str(12) → '2√{3}', sqrt_str(9) → '3'."""
    s = 1; m = n
    d = 2
    while d * d <= m:
        while m % (d * d) == 0: m //= d * d; s *= d
        d += 1
    k = k * s
    if m == 1: return num(k)
    return ("" if k == 1 else ("-" if k == -1 else num(k))) + "√{%d}" % m


# ───────────────────────── 문항 만들기
def _base(type_, pt, lv, topic, prompt, why, fig=None, box=None, table=None, src=None):
    assert lv in LEVELS, lv
    it = dict(type=type_, level=lv, topic=topic, points=pt, prompt=prompt.strip(), why=why)
    if fig: it["figure"] = fig
    if box: it["box"] = box            # {"title": "보기"|"조건"|None, "lines": [..]}
    if table: it["table"] = table      # {"head": [..], "rows": [[..], ..]}
    it["src"] = src or {"하": "교과서·학교 시험", "중": "학교 시험", "중상": "학교 시험", "상": "학교 시험 고난도", "최상": "학교 시험 고난도"}[lv]
    return it


def _numkey(s):
    m = re.fullmatch(r"\s*(-?)\s*(\d+)?\[\[(\d+)/(\d+)\]\]\s*", s)   # 대분수 2[[1/3]] 은 2 + 1/3 (21/3 으로 읽지 않게)
    if m:
        v = F(int(m.group(2) or 0)) + F(int(m.group(3)), int(m.group(4)))
        return -v if m.group(1) else v
    t = s.replace("[[", "").replace("]]", "")
    m = re.fullmatch(r"\s*(-?)\s*(\d+(?:\.\d+)?)(?:/(\d+))?\s*", t)
    if not m: return None
    v = F(m.group(2)) / (F(m.group(3)) if m.group(3) else 1)
    return -v if m.group(1) else v


def mc(r, pt, lv, topic, prompt, correct, wrongs, why, **kw):
    """5지선다. correct 와 wrongs(오답 후보, 넉넉히)를 문자열(또는 수)로 준다.
    · 오답은 '흔한 실수로 나오는 값'을 앞쪽에 둔다(앞에서부터 4개를 쓴다. 정답·서로와 겹치면 건너뛴다).
    · 선택지가 모두 수이면 크기순으로 놓는다(학교 시험 관례). 아니면 섞는다."""
    c = correct if isinstance(correct, str) else num(correct)
    ws = []
    for w in wrongs:
        w = w if isinstance(w, str) else num(w)
        if w != c and w not in ws and (_numkey(w) is None or _numkey(c) is None or _numkey(w) != _numkey(c)): ws.append(w)
    if len(ws) < 4: raise ValueError("오답 후보가 4개 미만: %s / 정답 %s / %s" % (topic, c, ws))
    ch = [c] + ws[:4]
    keys = [_numkey(x) for x in ch]
    if all(k is not None for k in keys): ch = [x for _, x in sorted(zip(keys, ch), key=lambda t: t[0])]
    else: r.shuffle(ch)
    it = _base("mc", pt, lv, topic, prompt, why, **kw)
    it["choices"] = ch; it["answer"] = str(ch.index(c) + 1)
    it["_c"] = c; it["_ws"] = ws
    return it


def mcfix(r, pt, lv, topic, prompt, right, wrongs, why, shuffle=True, **kw):
    """문장형 선택지(옳은 것/옳지 않은 것 고르기 등). right = 정답 선택지 1개, wrongs = 나머지 4개."""
    assert len(wrongs) == 4, "wrongs 는 꼭 4개"
    ch = [right] + list(wrongs)
    assert len(set(ch)) == 5, "선택지가 겹침: %s" % topic
    if shuffle: r.shuffle(ch)
    it = _base("mc", pt, lv, topic, prompt, why, **kw)
    it["choices"] = ch; it["answer"] = str(ch.index(right) + 1)
    return it


def bogi(r, pt, lv, topic, stem, stmts, why, title="보기", **kw):
    """<보기> ㄱㄴㄷ(ㄹ) 합답형. stmts = [(문장, 참/거짓), ...] 3~4개. '옳은 것만을 있는 대로 고른 것은?' 을 stem 끝에 직접 쓴다."""
    n = len(stmts); assert n in (3, 4)
    L = "ㄱㄴㄷㄹ"[:n]
    truth = tuple(i for i, (_, t) in enumerate(stmts) if t)
    assert truth, "참인 보기가 하나는 있어야 함"
    name = lambda idx: ", ".join(L[i] for i in idx)
    pool = []
    for k in range(1, n + 1):
        import itertools
        for comb in itertools.combinations(range(n), k): pool.append(comb)
    cand = [c for c in pool if c != truth]
    cand.sort(key=lambda c: (len(set(c) ^ set(truth)), r.random()))      # 정답과 한두 개만 다른 조합을 먼저
    ch = sorted([truth] + cand[:4], key=lambda c: (len(c), c))
    it = _base("mc", pt, lv, topic, stem, why, box={"title": title, "lines": ["%s. %s" % (L[i], s) for i, (s, _) in enumerate(stmts)]}, **kw)
    it["choices"] = [name(c) for c in ch]; it["answer"] = str(ch.index(truth) + 1)
    return it


def short(pt, lv, topic, prompt, answer, why, accept=(), unit="", **kw):
    """단답형(답만 쓴다). answer 는 화면 표기 문자열 또는 수. accept = 같은 답으로 인정할 다른 표기들."""
    it = _base("short", pt, lv, topic, prompt, why, src="서답형", **kw)
    it["answer"] = answer if isinstance(answer, str) else num(answer); it["accept"] = [a if isinstance(a, str) else num(a) for a in accept]; it["unit"] = unit
    return it


def essay(pt, lv, topic, prompt, answer, rubric, model, why="", lines=44, **kw):
    """서술형(풀이 과정 채점). rubric = [(채점 요소, 점수), ...] 합이 pt. model = 모범 풀이(2~6줄, '\\n' 으로 줄바꿈). lines = 답 쓰는 칸 높이(mm)."""
    assert sum(p for _, p in rubric) == pt, "채점 기준 합(%s) ≠ 배점(%s): %s" % (sum(p for _, p in rubric), pt, topic)
    assert len(rubric) >= 2
    it = _base("essay", pt, lv, topic, prompt, why or model.split("\n")[-1], src="서술형", **kw)
    it["answer"] = answer if isinstance(answer, str) else num(answer); it["model"] = model
    it["rubric"] = [dict(text=t, points=p) for t, p in rubric]; it["h"] = lines
    return it


# ───────────────────────── 그림 (SVG 문자열)
def _svg(w, h, body, mm=None):
    mm = mm or (round(w * 0.3, 1), round(h * 0.3, 1))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%smm" height="%smm" role="img" font-family="serif">'
            '<defs><marker id="ar" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0L6,3L0,6z" fill="#111"/></marker></defs>%s</svg>') % (w, h, mm[0], mm[1], body)


def fig_plane(xr=(-4, 4), yr=(-4, 4), lines=(), points=(), curves=(), ticks=(), grid=False, unit=14, shade=None):
    """좌표평면. lines = [(a, b)] 는 y = ax + b, ('v', c) 는 x = c.  points = [(x, y, 'A')]  (라벨은 '' 가능)
    curves = [함수 f] (포물선 등, x 범위 안에서 그린다)   ticks = [('x', -2, '-2'), ('y', 3, '3')] 축 위 눈금 라벨
    shade = [(x, y), ...] 색칠할 다각형.  unit = 1칸의 픽셀."""
    x0, x1 = xr; y0, y1 = yr; W = (x1 - x0) * unit + 30; H = (y1 - y0) * unit + 30
    X = lambda x: 15 + (x - x0) * unit; Y = lambda y: 15 + (y1 - y) * unit
    b = []
    if grid:
        for i in range(math.ceil(x0), math.floor(x1) + 1): b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ccc" stroke-width=".5"/>' % (X(i), Y(y0), X(i), Y(y1)))
        for j in range(math.ceil(y0), math.floor(y1) + 1): b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ccc" stroke-width=".5"/>' % (X(x0), Y(j), X(x1), Y(j)))
    if shade: b.append('<polygon points="%s" fill="#ddd" stroke="none"/>' % " ".join("%.1f,%.1f" % (X(px), Y(py)) for px, py in shade))
    b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="1" marker-end="url(#ar)"/>' % (X(x0) - 8, Y(0), X(x1) + 9, Y(0)))
    b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="1" marker-end="url(#ar)"/>' % (X(0), Y(y0) + 8, X(0), Y(y1) - 9))
    b.append('<text x="%.1f" y="%.1f" font-size="10" font-style="italic">x</text><text x="%.1f" y="%.1f" font-size="10" font-style="italic">y</text><text x="%.1f" y="%.1f" font-size="9" font-style="italic">O</text>' % (X(x1) + 6, Y(0) + 12, X(0) - 11, Y(y1) - 5, X(0) - 10, Y(0) + 11))
    clip = '<clipPath id="cp"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></clipPath>' % (X(x0) - 4, Y(y1) - 4, (x1 - x0) * unit + 8, (y1 - y0) * unit + 8)
    g = []
    for ln in lines:
        if ln[0] == "v": g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="1.5"/>' % (X(ln[1]), Y(y0), X(ln[1]), Y(y1)))
        else:
            a, c = float(ln[0]), float(ln[1]); xa, xb = x0 - 1, x1 + 1
            g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="1.5"/>' % (X(xa), Y(a * xa + c), X(xb), Y(a * xb + c)))
    for f in curves:
        pts = []; n = 60
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            try: y = float(f(x))
            except Exception: continue
            if y0 - 3 <= y <= y1 + 3: pts.append("%.1f,%.1f" % (X(x), Y(y)))
        g.append('<polyline points="%s" fill="none" stroke="#111" stroke-width="1.5"/>' % " ".join(pts))
    b.append(clip + '<g clip-path="url(#cp)">' + "".join(g) + "</g>")
    for ax, v, lab in ticks:
        if ax == "x": b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111"/><text x="%.1f" y="%.1f" font-size="9" text-anchor="middle">%s</text>' % (X(v), Y(0) - 2, X(v), Y(0) + 2, X(v), Y(0) + 12, lab))
        else: b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111"/><text x="%.1f" y="%.1f" font-size="9" text-anchor="end">%s</text>' % (X(0) - 2, Y(v), X(0) + 2, Y(v), X(0) - 4, Y(v) + 3, lab))
    for p in points:
        px, py, lab = p[0], p[1], (p[2] if len(p) > 2 else "")
        b.append('<circle cx="%.1f" cy="%.1f" r="2" fill="#111"/>' % (X(px), Y(py)))
        if lab: b.append('<text x="%.1f" y="%.1f" font-size="9.5">%s</text>' % (X(px) + 4, Y(py) - 4, lab))
    return _svg(W, H, "".join(b))


def fig_poly(pts, labels=(), marks=(), segs=(), dashed=(), shade=None, circle=None, size=(150, 110), right=()):
    """자유 도형. pts = {'A': (x, y), ...} (수학 좌표, 자동으로 맞춰 그린다)
    labels = 다각형 변을 잇는 꼭짓점 이름 순서 'ABCD' (닫힌 도형 하나) 또는 그 리스트
    segs = ['AC', 'BD'] 추가 선분, dashed = 점선 선분, marks = [('AB', '6 cm')] 변 가운데 글자, ('@A', '40°') 는 점 A 옆 글자
    shade = 색칠할 다각형 꼭짓점 이름 'APCD', circle = [(중심 이름, 반지름)] , right = ['ABC'] 직각 표시(꼭짓점 B)."""
    xs = [p[0] for p in pts.values()]; ys = [p[1] for p in pts.values()]
    for c in (circle or []): cx, cy = pts[c[0]]; xs += [cx - c[1], cx + c[1]]; ys += [cy - c[1], cy + c[1]]
    W, H = size; pad = 20
    sx = (W - 2 * pad) / max(1e-9, max(xs) - min(xs)); sy = (H - 2 * pad) / max(1e-9, max(ys) - min(ys)); s = min(sx, sy)
    ox = pad + ((W - 2 * pad) - s * (max(xs) - min(xs))) / 2; oy = pad + ((H - 2 * pad) - s * (max(ys) - min(ys))) / 2
    P = lambda n: (ox + (pts[n][0] - min(xs)) * s, H - oy - (pts[n][1] - min(ys)) * s)
    gx = sum(P(n)[0] for n in pts) / len(pts); gy = sum(P(n)[1] for n in pts) / len(pts)
    b = []
    if shade: b.append('<polygon points="%s" fill="#ddd"/>' % " ".join("%.1f,%.1f" % P(n) for n in shade))
    for c in (circle or []): b.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#111" stroke-width="1.3"/>' % (P(c[0])[0], P(c[0])[1], c[1] * s))
    for lab in ([labels] if isinstance(labels, str) else labels):
        if lab: b.append('<polygon points="%s" fill="none" stroke="#111" stroke-width="1.3" stroke-linejoin="round"/>' % " ".join("%.1f,%.1f" % P(n) for n in lab))
    for sg in segs: b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="1.1"/>' % (P(sg[0]) + P(sg[1])))
    for sg in dashed: b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#111" stroke-width="1" stroke-dasharray="3 2"/>' % (P(sg[0]) + P(sg[1])))
    for tri in right:
        a, v, c = P(tri[0]), P(tri[1]), P(tri[2]); u = lambda p: ((p[0] - v[0]) / max(1e-9, math.hypot(p[0] - v[0], p[1] - v[1])), (p[1] - v[1]) / max(1e-9, math.hypot(p[0] - v[0], p[1] - v[1])))
        ua, uc = u(a), u(c); k = 7
        b.append('<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="#111" stroke-width=".8"/>' % (v[0] + ua[0] * k, v[1] + ua[1] * k, v[0] + (ua[0] + uc[0]) * k, v[1] + (ua[1] + uc[1]) * k, v[0] + uc[0] * k, v[1] + uc[1] * k))
    for n in pts:
        if n.startswith("_"): continue
        x, y = P(n); dx, dy = x - gx, y - gy; d = max(1e-9, math.hypot(dx, dy))
        b.append('<text x="%.1f" y="%.1f" font-size="10.5" text-anchor="middle">%s</text>' % (x + dx / d * 10, y + dy / d * 10 + 3.5, n))
    for where, txt in marks:
        if where.startswith("@"):
            x, y = P(where[1:]); dx, dy = gx - x, gy - y; d = max(1e-9, math.hypot(dx, dy))
            b.append('<text x="%.1f" y="%.1f" font-size="9" text-anchor="middle">%s</text>' % (x + dx / d * 17, y + dy / d * 17 + 3, txt))
        else:
            (xa, ya), (xb, yb) = P(where[0]), P(where[1]); mx, my = (xa + xb) / 2, (ya + yb) / 2; dx, dy = mx - gx, my - gy; d = max(1e-9, math.hypot(dx, dy))
            b.append('<text x="%.1f" y="%.1f" font-size="9" text-anchor="middle">%s</text>' % (mx + dx / d * 10, my + dy / d * 10 + 3, txt))
    return _svg(W, H, "".join(b))


def fig_bar(labels, values, ymax=None, step=1, unit_label="", size=(170, 120)):
    """막대그래프(히스토그램으로도 쓴다). labels = 가로축 글자, values = 높이."""
    W, H = size; n = len(values); ymax = ymax or (max(values) + step); x0, y0 = 26, H - 22; pw = (W - x0 - 8) / n; ph = (y0 - 10) / ymax
    b = ['<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#111"/><line x1="%d" y1="%d" x2="%d" y2="8" stroke="#111"/>' % (x0, y0, W - 4, y0, x0, y0, x0)]
    v = 0
    while v <= ymax:
        y = y0 - v * ph
        b.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#ccc" stroke-width=".5"/><text x="%d" y="%.1f" font-size="8" text-anchor="end">%s</text>' % (x0, y, W - 4, y, x0 - 3, y + 3, v)); v += step
    for i, val in enumerate(values):
        b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#ddd" stroke="#111" stroke-width=".9"/>' % (x0 + i * pw + pw * .12, y0 - val * ph, pw * .76, val * ph))
        b.append('<text x="%.1f" y="%d" font-size="8" text-anchor="middle">%s</text>' % (x0 + i * pw + pw / 2, y0 + 10, labels[i]))
    if unit_label: b.append('<text x="2" y="8" font-size="8">%s</text>' % unit_label)
    return _svg(W, H, "".join(b))



def spread_answers(r, items):
    """선택형 정답 번호가 한쪽으로 몰리거나 3연속이면, 문장형·기호형 선택지의 순서를 다시 섞어 고르게 편다.
    (수로만 된 선택지는 크기순을 지키므로 건드리지 않는다. 그래도 안 풀리면 check() 가 알려 준다.)"""
    def bad(ans):
        if any(ans.count(k) > 4 for k in "12345"): return True
        return any(ans[i] == ans[i + 1] == ans[i + 2] for i in range(len(ans) - 2))
    mcs = [it for it in items if it["type"] == "mc"]
    free = [it for it in mcs if any(_numkey(c) is None for c in it["choices"]) and not it.get("box") and not it.get("fixed")]
    numeric = [it for it in mcs if it.get("_ws") and len(it["_ws"]) > 4 and all(_numkey(x) is not None for x in [it["_c"]] + it["_ws"])]
    for _ in range(600):
        if not bad([it["answer"] for it in mcs]): break
        if not free and not numeric: break
        it = r.choice(free + numeric)
        if it in free:
            right = it["choices"][int(it["answer"]) - 1]
            r.shuffle(it["choices"]); it["answer"] = str(it["choices"].index(right) + 1)
        else:   # 오답 4개를 다시 골라(앞쪽 후보를 더 자주) 정답 자리를 옮긴다 — 크기순은 그대로
            ws = it["_ws"]; pick = sorted(r.sample(range(len(ws)), 4), key=lambda i: i)
            ch = sorted([it["_c"]] + [ws[i] for i in pick], key=_numkey)
            it["choices"] = ch; it["answer"] = str(ch.index(it["_c"]) + 1)
    return items


# ───────────────────────── 시험지 조립·검사
META = {}   # units/<unit>.py 가 채운다: META = dict(unit=, tag=, title=, grade=)
SPLIT = 9   # 1쪽: 1~9번, 2쪽: 10~16번
PLAN = dict(n_mc=12, n_short=1, n_essay=3, total=100)


def assemble(meta, ver, items):
    """문항 16개(선택형 12 → 단답형 1 → 서술형 3 순서) → (정답표, 인쇄용) 한 쌍."""
    problems = check(meta, ver, items)
    if problems: raise AssertionError("%s v%02d: " % (meta["unit"], ver) + " / ".join(problems))
    its = []
    for i, it in enumerate(items):
        d = dict(no=i + 1); d.update({k: v for k, v in it.items() if k not in DROP}); its.append(d)
    mins = {"초": 40, "중": 45}.get(meta["grade"][0], 50)
    code = "%s-03-v%02d" % (meta["unit"], ver)
    common = dict(code=code, unit=meta["unit"], stage="app", version=ver, label="③ 응용·심화 · 단원 통과 시험", points=100, minutes=mins, pass_=80)
    pages = lambda arr: [dict(label="1쪽 · ③ 1–%d번" % SPLIT, parts=[dict(id="A", kind="app", name="학교 시험형", restart=False, items=arr[:SPLIT])]),
                         dict(label="2쪽 · ③ %d–%d번" % (SPLIT + 1, len(arr)), parts=[dict(id="A", kind="app", name="학교 시험형", restart=False, items=arr[SPLIT:])])]
    key = dict(common, pages=pages(its))
    pub = [{k: v for k, v in it.items() if k not in HIDE} for it in its]
    sheet = dict(common, tag=meta["tag"], grade=meta["grade"], title=meta["title"], pages=pages(pub))
    for d in (key, sheet): d["pass"] = d.pop("pass_")
    return key, sheet


_BAD = [(r"\+ -", "'+ -'"), (r"- -\d", "'- -'"), (r"(?<![\d.])1[a-zA-Zα-ω]\b(?!\^)", None), (r"\b0[a-z]\b", "'0x'"), (r"[+\-] 0\b(?!\.)", "'± 0'"), (r"<[a-zA-Z/]", "HTML 태그"), (r"\bNone\b|\bnan\b|Fraction\(", "파이썬 값이 그대로 찍힘"), (r"\d\.\d{5,}", "소수 자릿수 과다"), (r"\{\}|\[\[/|\/\]\]", "빈 분수/근호")]


def check(meta, ver, items):
    """한 회차의 형식 검사. 문제 목록을 돌려준다(빈 리스트면 통과)."""
    p = []
    types = [it["type"] for it in items]
    if len(items) != 16: p.append("문항 수 %d ≠ 16" % len(items))
    if types != ["mc"] * 12 + ["short"] + ["essay"] * 3: p.append("순서는 선택형 12 → 단답형 1 → 서술형 3: %s" % types)
    if sum(it["points"] for it in items) != 100: p.append("배점 합 %s ≠ 100" % sum(it["points"] for it in items))
    lv = {}
    for it in items: lv[it["level"]] = lv.get(it["level"], 0) + it["points"]
    easy = lv.get("하", 0) + lv.get("중", 0); hard = lv.get("상", 0) + lv.get("최상", 0)
    if not (40 <= easy <= 56): p.append("하+중 배점 %d (40~56이어야: 쉬운 문항만으로는 통과 못 하게)" % easy)
    if not (28 <= hard <= 42): p.append("상+최상 배점 %d (28~42)" % hard)
    if lv.get("최상", 0) < 10: p.append("최상 문항(10점 이상)이 없음")
    ans = [it["answer"] for it in items if it["type"] == "mc"]
    for k in "12345":
        if ans.count(k) > 4: p.append("정답 %s번이 %d개 (최대 4)" % (k, ans.count(k)))
    for i in range(len(ans) - 2):
        if ans[i] == ans[i + 1] == ans[i + 2]: p.append("같은 정답 번호가 3연속 (%d~%d번)" % (i + 1, i + 3)); break
    seen = set()
    for i, it in enumerate(items):
        n = i + 1; txt = it["prompt"] + " " + " ".join(it.get("choices", [])) + " " + " ".join((it.get("box") or {}).get("lines", []))
        txt += " ¶ " + str(it.get("answer", "")) + " ¶ " + str(it.get("why", "")) + " ¶ " + str(it.get("model", "")) + " ¶ " + " ".join(x["text"] for x in it.get("rubric", [])) + " ¶ " + " ".join(sum((t.get("head", []) and [list(map(str, t["head"]))] or []) + [list(map(str, row)) for row in t["rows"]], []) if (t := it.get("table")) else [])
        if it["prompt"] in seen: p.append("%d번: 같은 발문이 한 시험지에 두 번" % n)
        seen.add(it["prompt"])
        for pat, name in _BAD:
            m = re.search(pat, txt)
            if m and name: p.append("%d번: 표기 오류 %s → …%s…" % (n, name, txt[max(0, m.start() - 12):m.end() + 12]))
            elif m and not name: p.append("%d번: 계수 1 표기 → …%s…" % (n, txt[max(0, m.start() - 12):m.end() + 12]))
        if it["type"] == "mc":
            if len(it["choices"]) != 5 or len(set(it["choices"])) != 5: p.append("%d번: 선택지 5개가 서로 달라야" % n)
            ks = [_numkey(c) for c in it["choices"]]
            if all(k is not None for k in ks) and len(set(ks)) != 5: p.append("%d번: 값이 같은 선택지" % n)
            if not (3 <= it["points"] <= 7): p.append("%d번: 선택형 배점 3~7" % n)
        if it["type"] == "essay" and not it.get("model"): p.append("%d번: 모범 풀이 없음" % n)
        if len(it["prompt"]) < 12: p.append("%d번: 발문이 너무 짧음" % n)
        if not it.get("why"): p.append("%d번: 풀이 요점(why) 없음" % n)
    return p


def build_unit(mod, versions=range(1, 21)):
    """units/<unit>.py 모듈 → 20회차 (keys, sheets). 회차 사이 다양성도 검사한다."""
    keys, sheets, prompts = [], [], {}
    for v in versions:
        r = random.Random("%s|%d" % (mod.META["unit"], v))
        items = mod.build(r, v)
        k, s = assemble(mod.META, v, items)
        keys.append(k); sheets.append(s)
        for i, it in enumerate(items): prompts.setdefault(i, set()).add(it["prompt"] + "|" + "|".join((it.get("box") or {}).get("lines", [])) + "|" + json.dumps(it.get("table"), ensure_ascii=False) + "|" + "|".join(sorted(it.get("choices", []))) + "|" + (str(it.get("answer")) if it["type"] != "mc" else ""))
    weak = [i + 1 for i, s in prompts.items() if len(s) < min(8, len(list(versions)))]
    return keys, sheets, weak
