"""출제팀 3(초5 단원) 공통 작은 도구 — 대분수·소수 표기, 문자열 보기 섞기, 혼합 계산기, 간단한 SVG."""
import math
from fractions import Fraction as F


def mixed(x):
    """보기·문제 표기: 대분수 2[[1/3]], 진분수 [[1/3]], 자연수 2"""
    x = F(x)
    assert x >= 0
    w, rem = divmod(x.numerator, x.denominator)
    if rem == 0:
        return str(w)
    fr = "[[%d/%d]]" % (rem, x.denominator)
    return (str(w) if w else "") + fr


def mplain(x):
    """정답표·풀이: 2 1/3 (대분수), 1/3, 2"""
    x = F(x)
    w, rem = divmod(x.numerator, x.denominator)
    if rem == 0:
        return str(w)
    return ("%d %d/%d" % (w, rem, x.denominator)) if w else "%d/%d" % (rem, x.denominator)


def accepts(x):
    """서답형 accept: 대분수·가분수 모두"""
    x = F(x)
    out = [mixed(x), mplain(x), "%d/%d" % (x.numerator, x.denominator)]
    return list(dict.fromkeys(out))


def dec(x):
    """유한소수 Fraction → '3.25' (끝자리 0 없음)"""
    x = F(x)
    d = x.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    assert d == 1, ("유한소수가 아님", x)
    k = 0
    while (x * 10 ** k).denominator != 1:
        k += 1
    n = int(x * 10 ** k)
    neg = n < 0
    s = str(abs(n)).rjust(k + 1, "0")
    out = s if k == 0 else s[:-k] + "." + s[-k:]
    return ("-" if neg else "") + out


def D(s):
    """'3.25' → Fraction"""
    return F(s)


def shuffled(r, ans, wrongs):
    """문자열 보기: 정답 + 오답(중복 제거) 5개를 섞는다 → (보기, 정답 번호)"""
    opts = [ans]
    for w in wrongs:
        if w not in opts:
            opts.append(w)
        if len(opts) == 5:
            break
    assert len(opts) == 5, ("보기 부족", ans, wrongs)
    r.shuffle(opts)
    assert opts.count(ans) == 1
    return opts, str(opts.index(ans) + 1)


def by_key(ans, wrongs, key):
    """문자열 보기를 key(값) 순으로 — 정답 하나, 5개 다름"""
    opts = [ans]
    for w in wrongs:
        if w not in opts:
            opts.append(w)
        if len(opts) == 5:
            break
    assert len(opts) == 5, ("보기 부족", ans, wrongs)
    opts.sort(key=key)
    return opts, str(opts.index(ans) + 1)


# ------------------------------------------------------------ 자연수 혼합 계산기 (초등: 음수·나누어떨어지지 않음 금지)
class Bad(Exception):
    pass


def tokens(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c.isdigit():
            j = i
            while j < len(s) and s[j].isdigit():
                j += 1
            out.append(int(s[i:j])); i = j
        elif c in "+−×÷()":
            out.append(c); i += 1
        elif c == " ":
            i += 1
        else:
            raise ValueError("모르는 글자 %r in %r" % (c, s))
    return out


def _ap(a, op, b):
    if op == "+":
        return a + b
    if op == "−":
        if a - b < 0:
            raise Bad()
        return a - b
    if op == "×":
        return a * b
    if b == 0 or a % b:
        raise Bad()
    return a // b


def ev(s, mode="std"):
    """mode std: 괄호 → ×÷ → +− / lr: 괄호만 지키고 앞에서부터 차례로. 결과가 안 되면 None"""
    t = tokens(s) if isinstance(s, str) else s
    pos = [0]

    def peek():
        return t[pos[0]] if pos[0] < len(t) else None

    def nxt():
        pos[0] += 1
        return t[pos[0] - 1]

    def factor():
        c = nxt()
        if c == "(":
            v = expr()
            assert nxt() == ")"
            return v
        assert isinstance(c, int), (s, c)
        return c

    def term():
        v = factor()
        while peek() in ("×", "÷"):
            op = nxt(); v = _ap(v, op, factor())
        return v

    def expr():
        if mode == "lr":
            v = factor()
            while peek() in ("+", "−", "×", "÷"):
                op = nxt(); v = _ap(v, op, factor())
            return v
        v = term()
        while peek() in ("+", "−"):
            op = nxt(); v = _ap(v, op, term())
        return v
    try:
        v = expr()
        assert pos[0] == len(t), s
        return v
    except Bad:
        return None


def ev_np(s):
    """괄호를 무시하고 계산(학생 실수)"""
    return ev(s.replace("(", "").replace(")", ""))


# ------------------------------------------------------------ SVG
def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
            '<g fill="none" stroke="#000" stroke-width="1">%s</g></svg>') % (w, h, w, h, body)


def txt(x, y, s, anchor="middle", size=11):
    return '<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s" fill="#000" stroke="none">%s</text>' % (x, y, size, anchor, s)


def poly(pts, closed=True, extra=""):
    p = " ".join("%.1f,%.1f" % q for q in pts)
    return '<%s points="%s"%s/>' % ("polygon" if closed else "polyline", p, extra)


def line(a, b, extra=""):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"%s/>' % (a[0], a[1], b[0], b[1], extra)


def fit(pts, W, H, pad=18):
    """수학 좌표(y 위로) 점들 → 화면 좌표, 가로세로 같은 비율"""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    sx = (W - 2 * pad) / max(1e-9, max(xs) - min(xs)); sy = (H - 2 * pad) / max(1e-9, max(ys) - min(ys))
    s = min(sx, sy)
    ox = (W - s * (max(xs) - min(xs))) / 2; oy = (H - s * (max(ys) - min(ys))) / 2
    return [(ox + (x - min(xs)) * s, H - (oy + (y - min(ys)) * s)) for x, y in pts]


def out_label(p, c, d=10):
    """점 p 의 꼭짓점 이름 위치: 도형 중심 c 에서 바깥쪽으로 d 만큼"""
    vx, vy = p[0] - c[0], p[1] - c[1]
    n = math.hypot(vx, vy) or 1
    return p[0] + vx / n * d, p[1] + vy / n * d + 4


def mid_label(a, b, c, d=9):
    """변 ab 의 길이 글자 위치: 변 가운데에서 도형 중심 c 반대쪽으로"""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    nx, ny = -(b[1] - a[1]), b[0] - a[0]
    n = math.hypot(nx, ny) or 1
    nx, ny = nx / n, ny / n
    if (mx - c[0]) * nx + (my - c[1]) * ny < 0:
        nx, ny = -nx, -ny
    return mx + nx * d, my + ny * d + 4


# ------------------------------------------------------------ 조사 (받침에 따라 와/과, 을/를, 이/가, 은/는, 로/으로)
_DIG = {"0": None, "1": "ㄹ", "2": "", "3": "ㅁ", "4": "", "5": "", "6": "ㄱ", "7": "ㄹ", "8": "ㄹ", "9": ""}


def _final(s):
    """마지막 글자의 받침: '' 없음, 'ㄹ', 그 밖의 받침이면 'O' (분수 [[a/b]] 는 'b분의 a' 로 읽으므로 분자 a)"""
    s = str(s)
    if s.endswith("]]") and "[[" in s:
        s = s[s.rindex("[[") + 2:].split("/")[0]
    s = s.rstrip(" )]")
    if s.endswith("cm") or s.endswith("km") or s.endswith("m") or s.endswith("L") or s.endswith("kg") or s.endswith("g"):
        return "" if not s.endswith("L") else "ㄹ"          # 센티미터·킬로미터·미터·킬로그램·그램 / 리터(받침 없음)
    c = s[-1]
    if c.isdigit():
        t = s.rstrip("0")
        if "." in s and not s.endswith("0") or t == s:
            return _DIG[c] or "" if _DIG[c] != "" else ""
        zeros = len(s) - len(t)                         # 10 십, 100 백, 1000 천, 10000 만
        return {1: "O", 2: "O", 3: "O", 4: "O"}.get(zeros % 4 if zeros % 4 else 4, "O")
    if "가" <= c <= "힣":
        j = (ord(c) - 0xAC00) % 28
        return "" if j == 0 else ("ㄹ" if j == 8 else "O")
    if c in "㉠㉡㉢㉣㉤㉮㉯㉰㉱":
        return ""
    return ""


def jo(x, p):
    f = _final(x)
    if f == "L":
        f = "ㄹ"
    has = f != ""
    if p in ("와", "과"):
        return "%s%s" % (x, "과" if has else "와")
    if p in ("을", "를"):
        return "%s%s" % (x, "을" if has else "를")
    if p in ("이", "가"):
        return "%s%s" % (x, "이" if has else "가")
    if p in ("은", "는"):
        return "%s%s" % (x, "은" if has else "는")
    if p in ("로", "으로"):
        return "%s%s" % (x, "으로" if has and f != "ㄹ" else "로")
    raise ValueError(p)


def pj(a, b, p):
    """풀이용 분수 'a/b' + 조사 (b분의 a 로 읽으므로 분자 a 기준)"""
    return "%d/%d" % (a, b) + jo("[[%d/%d]]" % (a, b), p)[len("[[%d/%d]]" % (a, b)):]
