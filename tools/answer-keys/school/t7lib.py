"""출제팀 7 공용 도우미(중1 도형·통계 단원) — 보기 섞기, ㄱㄴㄷ 보기, SVG 그림 도구.
모든 그림은 좌표에서 계산해 그린다(숫자와 그림이 어긋나지 않게)."""
import math
from fractions import Fraction as F

SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
CIRC = "①②③④⑤"


def pick(r, ans, wrong):
    """문장 보기: 정답 1 + 오답 4를 섞는다 → (보기, 정답 번호)"""
    w = [x for x in dict.fromkeys(wrong) if x != ans][:4]
    assert len(w) == 4, ("오답이 4개가 안 됨", ans, wrong)
    opts = [ans] + w
    r.shuffle(opts)
    assert len(set(opts)) == 5 and opts.count(ans) == 1
    return opts, str(opts.index(ans) + 1)


def odd_one(r, trues, falses, want_false=True):
    """'옳지 않은 것' (want_false) : 참 4 + 거짓 1, '옳은 것' : 거짓 4 + 참 1"""
    if want_false:
        return pick(r, r.choice(falses), r.sample(trues, 4))
    return pick(r, r.choice(trues), r.sample(falses, 4))


def bogi(r, tpool, fpool, truth=None):
    """<보기> ㄱㄴㄷ 문항 — tpool 참 문장, fpool 거짓 문장 (모두 확실한 수학 사실). → box, choices, answer"""
    if truth is None:
        truth = r.choice([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)])
    tp, fp = r.sample(tpool, 3), r.sample(fpool, 3)
    lines = [(tp if t else fp)[i] for i, t in enumerate(truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    assert opts.count(key) == 1 and len(set(opts)) == 5
    return {"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]}, opts, str(opts.index(key) + 1), key


def ndiv(n):
    n = abs(n)
    return sum(1 for d in range(1, n + 1) if n % d == 0)


def pi_s(c):
    """계수 c(정수/분수)에 π를 붙인 표기: 1 → π, 3/2 → [[3/2]]π"""
    c = F(c)
    if c == 1:
        return "π"
    if c.denominator == 1:
        return "%dπ" % c.numerator
    return "[[%d/%d]]π" % (c.numerator, c.denominator)


def pi_p(c):
    """정답표용: 3/2π → 3/2π"""
    c = F(c)
    if c == 1:
        return "π"
    return ("%d" % c.numerator if c.denominator == 1 else "%d/%d" % (c.numerator, c.denominator)) + "π"


# ------------------------------------------------------------------ SVG
def svg(w, h, body, minx=0, miny=0):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="%g %g %g %g" font-family="serif" font-size="11">%s</svg>'
            % (round(w), round(h), minx, miny, w, h, body))


def ln(a, b, dash=False, w=1.0):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="%g"%s/>' % (
        a[0], a[1], b[0], b[1], w, ' stroke-dasharray="3,2"' if dash else "")


def poly(pts, fill="none", dash=False, w=1.0, close=True):
    tag = "polygon" if close else "polyline"
    return '<%s points="%s" fill="%s" stroke="#000" stroke-width="%g"%s/>' % (
        tag, " ".join("%.1f,%.1f" % p for p in pts), fill, w, ' stroke-dasharray="3,2"' if dash else "")


def tx(p, s, size=11, anchor="middle", italic=False):
    return '<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s"%s>%s</text>' % (
        p[0], p[1] + size * 0.35, size, anchor, ' font-style="italic"' if italic else "", s)


def dot(p, r=2.2):
    return '<circle cx="%.1f" cy="%.1f" r="%g" fill="#000"/>' % (p[0], p[1], r)


def circ(c, r, dash=False, fill="none"):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="#000" stroke-width="1"%s/>' % (
        c[0], c[1], r, fill, ' stroke-dasharray="3,2"' if dash else "")


def deg(v):
    return math.degrees(math.atan2(-v[1], v[0])) % 360     # 화면 좌표(y 아래) → 수학 각


def angle_at(V, A, B):
    """∠AVB (작은 쪽, 도)"""
    a1 = math.atan2(A[1] - V[1], A[0] - V[0])
    a2 = math.atan2(B[1] - V[1], B[0] - V[0])
    d = abs(math.degrees(a1 - a2)) % 360
    return min(d, 360 - d)


def arc_mark(V, A, B, rad=12, label=None, lrad=None, size=10):
    """∠AVB 를 호로 표시하고 이등분선 방향에 라벨"""
    a1 = math.atan2(A[1] - V[1], A[0] - V[0])
    a2 = math.atan2(B[1] - V[1], B[0] - V[0])
    d = (a2 - a1) % (2 * math.pi)
    if d > math.pi:
        a1, a2 = a2, a1
        d = 2 * math.pi - d
    p1 = (V[0] + rad * math.cos(a1), V[1] + rad * math.sin(a1))
    p2 = (V[0] + rad * math.cos(a2), V[1] + rad * math.sin(a2))
    s = '<path d="M%.1f,%.1f A%g,%g 0 0,1 %.1f,%.1f" fill="none" stroke="#000" stroke-width="0.8"/>' % (p1[0], p1[1], rad, rad, p2[0], p2[1])
    if label:
        m = a1 + d / 2
        lr = lrad or rad + 9
        s += tx((V[0] + lr * math.cos(m), V[1] + lr * math.sin(m)), label, size)
    return s


def right_mark(V, A, B, s=7):
    ua = unit((A[0] - V[0], A[1] - V[1])); ub = unit((B[0] - V[0], B[1] - V[1]))
    p1 = (V[0] + ua[0] * s, V[1] + ua[1] * s); p3 = (V[0] + ub[0] * s, V[1] + ub[1] * s)
    p2 = (p1[0] + ub[0] * s, p1[1] + ub[1] * s)
    return poly([p1, p2, p3], close=False, w=0.8)


def unit(v):
    n = math.hypot(*v)
    return (v[0] / n, v[1] / n)


def pol(c, r, a):
    """중심 c, 반지름 r, 수학 각 a(도) → 화면 좌표"""
    return (c[0] + r * math.cos(math.radians(a)), c[1] - r * math.sin(math.radians(a)))


def inter(p1, d1, p2, d2):
    """두 직선 p1 + t d1, p2 + s d2 의 교점"""
    den = d1[0] * d2[1] - d1[1] * d2[0]
    t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])


def lab(P, C, s, off=9, size=11):
    """점 P 의 이름을 도형 중심 C 에서 바깥쪽으로 off 만큼"""
    u = unit((P[0] - C[0], P[1] - C[1]))
    return tx((P[0] + u[0] * off, P[1] + u[1] * off), s, size)


def fit(elems_pts, body, pad=14, maxw=230, maxh=140):
    """그림 좌표 범위에 맞춰 viewBox 를 잡는다(글자 여백 pad). 표시 크기는 maxw×maxh 안."""
    xs = [p[0] for p in elems_pts]; ys = [p[1] for p in elems_pts]
    x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
    w, h = x1 - x0, y1 - y0
    k = min(1.0, maxw / w, maxh / h)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="%.1f %.1f %.1f %.1f" font-family="serif" font-size="11">%s</svg>'
            % (round(w * k), round(h * k), x0, y0, w, h, body))


def histogram(classes, freqs, xlabel, ylabel="(명)", hide=(), maxw=230, maxh=135, poly_line=False, bars=True):
    """히스토그램: classes = [경계값...] (len = len(freqs)+1), hide = 가릴 막대 번호(잉크 얼룩)"""
    n = len(freqs)
    top = max(freqs) + 1
    bw = min(26, 170 / n)
    uh = min(14, 100 / top)
    ox, oy = 30, 10 + top * uh
    b = []
    for k in range(1, top + 1):
        y = oy - k * uh
        b.append('<line x1="%d" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#bbb" stroke-width="0.6"/>' % (ox, y, ox + bw * (n + 1), y))
        if top <= 12 or k % 2 == 0:
            b.append(tx((ox - 8, y), str(k), 9))
    if bars:
        for i, f in enumerate(freqs):
            x = ox + bw * (i + 0.5)
            if i in hide:
                continue
            b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#eee" stroke="#000" stroke-width="0.9"/>' % (x, oy - f * uh, bw, f * uh))
    if poly_line:
        pts = [(ox, oy)] + [(ox + bw * (i + 1), oy - f * uh) for i, f in enumerate(freqs)] + [(ox + bw * (n + 1), oy)]
        b.append(poly(pts, close=False, w=1.1))
        b += [dot(p, 1.8) for p in pts[1:-1]]
    for i in hide:
        x = ox + bw * (i + 0.5)
        b.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#555"/>' % (x + bw / 2, oy - top * uh * 0.45, bw * 0.9, top * uh * 0.42))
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
