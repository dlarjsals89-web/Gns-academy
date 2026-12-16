#!/usr/bin/env python3
"""중1-05 일차방정식의 활용 (m1-lineq-app) ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 6).
모든 답은 방정식 풀이(Fraction)와 후보 전수 조사 두 가지로 구해 서로 맞는지 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re as _re
_JO = {"을(를)": ("을", "를"), "이(가)": ("이", "가"), "은(는)": ("은", "는"), "과(와)": ("과", "와"), "(으)로": ("으로", "로"), "이다(다)": ("이다", "다")}


def _bat(s):
    """앞말의 받침: (받침 있음, ㄹ 받침)"""
    t = s.rstrip()
    if t.endswith(")"):                      # '조건(음수의 개수가 짝수)을'처럼 괄호 바로 앞이 한글이면 그 낱말의 받침을 따른다
        d = 0
        for i in range(len(t) - 1, -1, -1):
            d += {")": 1, "(": -1}.get(t[i], 0)
            if d == 0:
                break
        if d == 0 and i > 0 and "가" <= t[i - 1] <= "힣":
            s = t[:i]
    s = s.rstrip(" )")
    if _re.search(r"[\d ](cm|km|mm)(\^[23])?$", s) or s.endswith("%"):
        return (False, False)
    if _re.search(r"[\d ](g|kg)$", s):
        return (True, False)
    if _re.search(r"[\d ]m$", s):
        return (False, False)
    m = _re.search(r"\[\[([^/\]]*)/[^\]]*\]\]$", s)
    if m:
        s = m.group(1)
    if _re.search(r"\^\(?\w+\)?$", s):
        return (True, False)
    s = s.rstrip(" )]}")
    if not s:
        return (False, False)
    c = s[-1]
    if "가" <= c <= "힣":
        j = (ord(c) - 0xAC00) % 28
        return (j > 0, j == 8)
    if c.isdigit():
        return (c in "013678", c in "178")
    if c.lower() in "lmnr":
        return (True, c.lower() == "l")
    return (False, False)


def josa(s):
    out, last = [], 0
    for m in _re.finditer(r"을\(를\)|이\(가\)|은\(는\)|과\(와\)|\(으\)로", s):
        pre = s[:m.start()]
        b, rl = _bat(pre)
        a1, a2 = _JO[m.group(0)]
        if m.group(0) == "(으)로":
            w = "로" if (not b or rl) else "으로"
        else:
            w = a1 if b else a2
        out.append(s[last:m.start()] + w); last = m.end()
    out.append(s[last:])
    s = "".join(out)
    # 수·문자·괄호 바로 뒤에 붙여 쓴 조사(을/를, 은/는, 과/와)도 받침에 맞게 고친다
    def fix(m):
        b, _ = _bat(s[:m.start()])
        g = m.group(1)
        pair = {"을": "을를", "를": "을를", "은": "은는", "는": "은는", "과": "과와", "와": "과와"}[g]
        return pair[0] if b else pair[1]
    return _re.sub(r"(?<=[0-9A-Za-z)\]%])(을|를|은|는|과|와)(?=[\s,.)]|$)", fix, s)


def _flat(s):
    """교사용 풀이·채점기준에는 [[a/b]] 대신 a/b"""
    def f(m):
        a, b = m.group(1), m.group(2)
        a = "(%s)" % a if _re.search(r"[ +−-]", a.lstrip("-")) else a
        b = "(%s)" % b if _re.search(r"[ +−-]", b) else b
        return a + "/" + b
    return _re.sub(r"\[\[([^/\]]+)/([^\]]+)\]\]", f, s)


def _jfix(o, flat=False):
    if isinstance(o, str):
        o = josa(o)
        return _flat(o) if flat else o
    if isinstance(o, list):
        return [_jfix(x, flat) for x in o]
    if isinstance(o, dict):
        return {k: (v if k in ("figure", "accept") else _jfix(v, flat or k in ("why", "model", "keyPoints", "rubric", "answer"))) for k, v in o.items()}
    return o


def J(g):
    def w(r):
        return _jfix(g(r))
    w.__name__ = g.__name__
    return w


def nmc(r, ans, wrong, fmt=None, lo=None, hi=None, step=None):
    """수 보기: 정답 위치(①~⑤)가 회차마다 고르게 바뀌도록 정답보다 작은/큰 오답 수를 정해 고른다."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    given = []
    for w in wrong:
        if ok(w) and w not in given:
            given.append(w)
    r.shuffle(given)
    if step is None:
        step = F(1, F(ans).denominator) if F(ans).denominator > 1 else 1
    near = []
    for k in range(1, 12):
        for c in (ans + k * step, ans - k * step):
            if isinstance(ans, int) and F(c).denominator == 1:
                c = int(c)
            if ok(c) and c not in given and c not in near:
                near.append(c)
    pool = given + near
    below = [c for c in pool if c < ans]
    above = [c for c in pool if c > ans]
    ts = [t for t in range(5) if len(below) >= t and len(above) >= 4 - t]
    assert ts, ("보기를 만들 수 없음", ans, wrong)
    t = r.choice(ts)
    pick = below[:t] + above[:4 - t]
    return mc(r, ans, pick, fmt=fmt, lo=lo, hi=hi)

META = dict(unit="m1-lineq-app", tag="중1-05", title="일차방정식의 활용", grade="중1")


def kx(k, v="x"):
    """계수 붙인 항: 1 → x, -1 → -x"""
    return v if k == 1 else "-" + v if k == -1 else "%d%s" % (k, v)


def only(cands, cond):
    """조건을 만족하는 후보가 정확히 하나인지 전수 조사"""
    s = [c for c in cands if cond(c)]
    assert len(s) == 1, s
    return s[0]


def unit_mc(r, ans, wrong, u, lo=0):
    if F(ans).denominator == 1:                       # 답이 정수이면 오답도 정수만
        wrong = [int(w) for w in wrong if F(w).denominator == 1]
        st = 100 if ans >= 500 else 10 if ans >= 40 else 0
        if st:
            wrong = wrong + [ans + st, ans - st, ans + 2 * st, ans - 2 * st]
    ch, a = nmc(r, ans, wrong, lo=lo, step=st if F(ans).denominator == 1 and st else None)   # 보탤 오답도 같은 간격(7500원 → 7501원 같은 보기 방지)
    return [c + u for c in ch], a


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        x = r.randint(2, 30)
        a, d = r.choice([2, 3, 4, 5, 6]), r.choice([2, 3, 4])
        c = r.randint(1, 9)
        b = a * x - d * (x + c)
        if a != d and b > 0:
            break
    assert only(range(1, 200), lambda t: a * t - b == d * (t + c)) == x
    w = [F(b + d * c, a + d), F(b - c, a - d), x + 1, x - 1, F(b + c, a - d)]
    ch, an = unit_mc(r, x, w, "")
    return dict(type="mc", prompt="어떤 수의 %d배에서 %d을(를) 뺀 수는 어떤 수에 %d을(를) 더한 수의 %d배와 같다. 어떤 수는?" % (a, b, c, d), choices=ch, answer=an,
                why="어떤 수를 x라 하면 %dx - %d = %d(x + %d), %s = %d%s." % (a, b, d, c, kx(a - d), b + d * c, "" if a - d == 1 else ", x = %d" % x), topic="어떤 수 구하기", level="하")


def q2(r):
    kind = r.choice(["자연수", "짝수", "홀수"])
    step = 1 if kind == "자연수" else 2
    n = r.choice([3, 3, 4])
    while True:
        m = r.randint(5, 40)
        if kind == "짝수" and m % 2:
            continue
        if kind == "홀수" and m % 2 == 0:
            continue
        break
    S = sum(m + step * i for i in range(n))
    ask = r.choice(["가장 큰 수", "가장 작은 수"])
    ans = m + step * (n - 1) if ask == "가장 큰 수" else m
    cands = [t for t in range(1, 200) if (kind == "자연수" or t % 2 == (0 if kind == "짝수" else 1)) and sum(t + step * i for i in range(n)) == S]
    assert cands == [m]
    w = [m + step * (n - 2), S // n, ans + step, ans - step, m + step * (n - 1) if ask == "가장 작은 수" else m]
    ch, an = unit_mc(r, ans, w, "")
    nm = {3: "세", 4: "네"}[n]
    return dict(type="mc", prompt="연속하는 %s %s의 합이 %d일 때, 이 %s 수 중 %s는?" % (nm, kind, S, nm, ask), choices=ch, answer=an,
                why="가장 작은 수를 x라 하면 %s = %d, x = %d. %s는 %d." % (" + ".join("x" if i == 0 else "(x + %d)" % (step * i) for i in range(n)), S, m, ask, ans),
                topic="연속하는 수", level="하")


def q3(r):
    while True:
        B = r.randint(5, 16)
        k = r.choice([2, 3, 4])
        x = r.randint(2, 15)
        A = k * (B + x) - x
        if 28 <= A <= 50:
            break
    assert only(range(0, 100), lambda t: A + t == k * (B + t)) == x
    w = [F(A - k * B, k + 1), x + 1, x - 1, F(A, k) - B, x + 2]
    ch, an = unit_mc(r, x, w, "년 후")
    return dict(type="mc", prompt="현재 아버지의 나이는 %d세이고 아들의 나이는 %d세이다. 아버지의 나이가 아들의 나이의 %d배가 되는 것은 몇 년 후인가?" % (A, B, k),
                choices=ch, answer=an, why="x년 후라 하면 %d + x = %d(%d + x), %s = %d%s." % (A, k, B, kx(k - 1), A - k * B, "" if k == 2 else ", x = %d" % x), topic="나이에 대한 문제", level="하")


def q4(r):
    while True:
        a, b = r.sample([300, 400, 500, 600, 700, 800, 900, 1000, 1200], 2)
        n = r.randint(8, 20)
        x = r.randint(2, n - 2)
        T = a * x + b * (n - x)
        if a > b:
            break
    assert only(range(0, n + 1), lambda t: a * t + b * (n - t) == T) == x
    w = [n - x, x + 1, x - 1, x + 2, n - x + 1]
    ch, an = unit_mc(r, x, w, "개")
    return dict(type="mc", prompt="한 개에 %d원인 사과와 한 개에 %d원인 배를 합하여 %d개 사고 %d원을 냈다. 사과는 몇 개 샀는가?" % (a, b, n, T), choices=ch, answer=an,
                why="사과를 x개 사면 배는 (%d - x)개. %dx + %d(%d - x) = %d, x = %d." % (n, a, b, n, T, x), topic="개수와 가격", level="하")


def q5(r):
    while True:
        t, u = r.randint(1, 8), r.randint(2, 9)
        if u <= t:
            continue
        s = t + u
        D = (10 * u + t) - (10 * t + u)
        break
    N0 = 10 * t + u
    assert only(range(10, 100), lambda n: n // 10 + n % 10 == s and (n % 10) * 10 + n // 10 - n == D) == N0
    w = [10 * u + t, N0 + 9, N0 - 9, N0 + 1, 10 * (t + 1) + (u - 1), N0 + 18, N0 - 1]
    ch, an = unit_mc(r, N0, [v for v in w if 10 <= v <= 99], "", lo=9)
    return dict(type="mc", prompt="각 자리의 숫자의 합이 %d인 두 자리 자연수가 있다. 이 수의 십의 자리 숫자와 일의 자리 숫자를 바꾼 수는 처음 수보다 %d만큼 크다. 처음 수는?" % (s, D),
                choices=ch, answer=an,
                why="십의 자리 숫자를 x라 하면 일의 자리 숫자는 %d - x. 10(%d - x) + x = 10x + (%d - x) + %d, x = %d. 처음 수는 %d." % (s, s, s, D, t, N0),
                topic="자리의 숫자에 대한 문제", level="중")


def q6(r):
    while True:
        a, c = sorted(r.sample(range(3, 10), 2))
        x = r.randint(6, 25)
        b, d = r.randint(2, 15), r.randint(1, 12)
        if (c - a) * x == b + d:
            break
    N = a * x + b
    assert only(range(1, 100), lambda t: a * t + b == c * t - d) == x
    w = [x, a * x - b, c * x, N + a, N - c]
    ch, an = unit_mc(r, N, w, "개")
    return dict(type="mc", prompt="학생들에게 사탕을 나누어 주는데, 한 학생에게 %d개씩 나누어 주면 %d개가 남고, %d개씩 나누어 주면 %d개가 모자란다. 사탕은 모두 몇 개인가?" % (a, b, c, d),
                choices=ch, answer=an, why="학생 수를 x라 하면 %dx + %d = %dx - %d, x = %d. 사탕은 %d × %d + %d = %d(개)." % (a, b, c, d, x, a, x, b, N),
                topic="과부족에 대한 문제", level="중")


def q7(r):
    while True:
        a, b = r.sample([6, 8, 9, 10, 12, 15, 18, 20, 24], 2)
        k = r.randint(1, a - 1)
        x = (1 - F(k, a)) / (F(1, a) + F(1, b))
        if x.denominator == 1 and x > 0:
            break
    x = int(x)
    assert only(range(0, 60), lambda t: F(k, a) + t * (F(1, a) + F(1, b)) == 1) == x
    ask = r.choice(["함께", "전체"])
    ans = x if ask == "함께" else x + k
    w = [x + k if ask == "함께" else x, ans + 1, ans - 1, F(a * b, a + b), ans + 2]
    ch, an = unit_mc(r, ans, w, "일")
    q = "A와 B가 함께 일한 날은 며칠인가?" if ask == "함께" else "일을 시작하여 끝마칠 때까지 모두 며칠이 걸렸는가?"
    return dict(type="mc", prompt="어떤 일을 완성하는 데 A는 혼자서 %d일, B는 혼자서 %d일이 걸린다. 이 일을 A가 혼자서 %d일 동안 한 후, 나머지는 A와 B가 함께 하여 완성하였다. %s" % (a, b, k, q),
                choices=ch, answer=an,
                why="전체 일의 양을 1이라 하면 하루에 A는 1/%d, B는 1/%d. 함께 한 날을 x일이라 하면 %d/%d + (1/%d + 1/%d)x = 1, x = %d. %s" % (a, b, k, a, a, b, x, "" if ask == "함께" else "전체 %d + %d = %d일." % (k, x, x + k)),
                topic="일에 대한 문제", level="중")


def q8(r):
    kind = r.choice(["왕복", "다른 길"])
    while True:
        v1, v2 = r.sample([2, 3, 4, 5, 6, 8, 10, 12], 2)
        if kind == "왕복":
            x = r.randint(2, 30)
            t = F(x, v1) + F(x, v2)
            dd = 0
        else:
            x = r.randint(2, 24); dd = r.choice([1, 2, 3, 4, 6])
            t = F(x, v1) + F(x + dd, v2)
        if t.denominator in (1, 2, 4) and t <= 8:
            break
    assert only(range(1, 200), lambda s: F(s, v1) + F(s + dd, v2) == t) == x
    ts = "%d시간" % t if t.denominator == 1 else "%d시간 %d분" % (int(t), (t - int(t)) * 60) if int(t) else "%d분" % (t * 60)
    if kind == "왕복":
        pr = "등산을 하는데 올라갈 때는 시속 %d km로, 내려올 때는 같은 길을 시속 %d km로 걸어서 모두 %s이 걸렸다. 올라간 거리는 몇 km인가?" % (v1, v2, ts)
        w = [F(t * (v1 + v2), 2), x + 1, x - 1, F(t * v1 * v2, v1 + v2 + 1), x * 2]
        why = "올라간 거리를 x km라 하면 [[x/%d]] + [[x/%d]] = %s, x = %d." % (v1, v2, plain(t), x)
    else:
        pr = "등산을 하는데 올라갈 때는 시속 %d km로 걷고, 내려올 때는 올라갈 때보다 %d km 더 먼 길을 시속 %d km로 걸어서 모두 %s이 걸렸다. 올라간 거리는 몇 km인가?" % (v1, dd, v2, ts)
        w = [x + dd, x + 1, x - 1, F(t * v1 * v2, v1 + v2), x + 2]
        why = "올라간 거리를 x km라 하면 [[x/%d]] + [[x + %d/%d]] = %s, x = %d." % (v1, dd, v2, plain(t), x)
    ch, an = unit_mc(r, x, w, " km")
    return dict(type="mc", prompt=pr, choices=ch, answer=an, why=why, topic="거리·속력·시간", level="중")


def q9(r):
    kind = r.choice(["물", "증발", "소금"])
    while True:
        a = r.choice([4, 5, 6, 8, 10, 12, 15, 20])
        m = r.choice([100, 150, 200, 240, 300, 400, 500])
        if kind == "물":
            b = r.choice([k for k in range(2, a)])
            x = F(a * m, b) - m
        elif kind == "증발":
            b = r.choice([k for k in range(a + 1, 2 * a + 6)])
            x = m - F(a * m, b)
        else:
            b = r.choice([k for k in range(a + 2, a + 15)])
            x = F(m * (b - a), 100 - b)
        if x.denominator == 1 and 0 < x < 1000 and (a * m) % 100 == 0:
            break
    x = int(x)
    if kind == "물":
        cond = lambda t: F(a * m, 100) == F(b * (m + t), 100)
        pr = "%d%%의 소금물 %d g에 물을 더 넣어 %d%%의 소금물을 만들려고 한다. 몇 g의 물을 더 넣어야 하는가?" % (a, m, b)
        why = "소금의 양은 변하지 않는다: [[%d/100]] × %d = [[%d/100]] × (%d + x), x = %d." % (a, m, b, m, x)
    elif kind == "증발":
        cond = lambda t: F(a * m, 100) == F(b * (m - t), 100)
        pr = "%d%%의 소금물 %d g에서 물을 증발시켜 %d%%의 소금물을 만들려고 한다. 몇 g의 물을 증발시켜야 하는가?" % (a, m, b)
        why = "소금의 양은 변하지 않는다: [[%d/100]] × %d = [[%d/100]] × (%d - x), x = %d." % (a, m, b, m, x)
    else:
        cond = lambda t: F(a * m, 100) + t == F(b * (m + t), 100)
        pr = "%d%%의 소금물 %d g에 소금을 더 넣어 %d%%의 소금물을 만들려고 한다. 몇 g의 소금을 더 넣어야 하는가?" % (a, m, b)
        why = "[[%d/100]] × %d + x = [[%d/100]] × (%d + x), x = %d." % (a, m, b, m, x)
    assert only(range(0, 2000), cond) == x
    w = [x + 10, x - 10, F(m * (a - b), 100) if a > b else x + 20, abs(a - b) * m // max(a, b), x * 2]
    ch, an = unit_mc(r, x, w, " g")
    return dict(type="mc", prompt=pr, choices=ch, answer=an, why=why, topic="농도에 대한 문제", level="상")


def q10(r):
    while True:
        a = r.choice([20, 25, 30, 40, 50])
        c = r.choice([5, 8, 10, 12, 15, 20])
        b = r.choice([300, 400, 500, 600, 800, 900, 1000, 1200, 1500])
        if c >= a:
            continue
        x = F(100 * b, a - c)
        if x.denominator == 1 and x % 100 == 0 and (x * a) % 100 == 0 and (x * c) % 100 == 0:
            break
    x = int(x)
    assert only(range(100, 100001, 100), lambda t: F(t * (100 + a), 100) - b == F(t * (100 + c), 100)) == x
    w = [F(100 * b, a + c), F(100 * b, a), x + 1000, x - 1000, F(b * 100, c)]
    ch, an = unit_mc(r, x, w, "원")
    return dict(type="mc", prompt="어떤 상품의 원가에 %d%%의 이익을 붙여서 정가를 정하였다. 이 상품을 정가에서 %d원 할인하여 팔았더니 원가의 %d%%의 이익을 얻었다. 이 상품의 원가는?" % (a, b, c),
                choices=ch, answer=an,
                why="원가를 x원이라 하면 (1 + [[%d/100]])x - %d = (1 + [[%d/100]])x, [[%d/100]]x = %d, x = %d." % (a, b, c, a - c, b, x), topic="원가와 정가", level="상")


def q11(r):
    while True:
        v = r.choice([15, 18, 20, 24, 25, 30, 32, 36, 40])
        L = r.choice([100, 120, 150, 160, 180, 200, 240])
        a, b = r.sample(range(200, 1700, 20), 2)
        t1, t2 = F(L + a, v), F(L + b, v)
        if t1.denominator == 1 and t2.denominator == 1 and abs(a - b) >= 200:
            break
    t1, t2 = int(t1), int(t2)
    ask = r.choice(["길이", "속력"])
    assert only(range(10, 1000), lambda x: F(x + a, t1) == F(x + b, t2)) == L
    if ask == "길이":
        ans = L; u = " m"; w = [L + 20, L - 20, F(a, t1) * (t2 - t1), abs(b - a), L + 40]
    else:
        ans = v; u = " m"; w = [v + 2, v - 2, F(abs(b - a), abs(t2 - t1)) + 1, F(a, t1), F(b, t2)]
    ch, an = unit_mc(r, ans, w, " m" if ask == "길이" else "")
    q = "이 기차의 길이는?" if ask == "길이" else "이 기차의 속력은 초속 몇 m인가?"
    return dict(type="mc", prompt="일정한 속력으로 달리는 기차가 길이 %d m인 다리를 완전히 지나는 데 %d초가 걸리고, 길이 %d m인 터널을 완전히 지나는 데 %d초가 걸린다. %s" % (a, t1, b, t2, q),
                choices=ch, answer=an,
                why="기차의 길이를 x m라 하면 [[x + %d/%d]] = [[x + %d/%d]], x = %d. 속력은 초속 (%d + %d) ÷ %d = %d m." % (a, t1, b, t2, L, L, a, t1, v),
                topic="기차가 다리·터널을 지나는 문제", level="상")


def q12(r):
    while True:
        N = r.choice([500, 600, 700, 800, 900, 1000, 1200])
        a, b = r.choice([5, 10, 15, 20]), r.choice([5, 10, 15, 20])
        x = r.randrange(100, N - 100, 20)
        d = F(x * a, 100) - F((N - x) * b, 100)
        if (x * a) % 100 == 0 and ((N - x) * b) % 100 == 0 and d != 0:
            break
    d = int(d)
    assert only(range(0, N + 1), lambda t: F(t * a, 100) - F((N - t) * b, 100) == d) == x
    ask = r.choice(["올해 남학생", "작년 남학생"])
    ans = x * (100 + a) // 100 if ask == "올해 남학생" else x
    w = [x if ask == "올해 남학생" else x * (100 + a) // 100, (N - x) * (100 - b) // 100, ans + 10, ans - 10, N - x]
    ch, an = unit_mc(r, ans, w, "명")
    dtxt = "%d명 증가" % d if d > 0 else "%d명 감소" % -d
    return dict(type="mc", prompt="어느 중학교의 작년 전체 학생 수는 %d명이었다. 올해는 작년에 비하여 남학생이 %d%% 증가하고 여학생이 %d%% 감소하여 전체 학생 수가 %s하였다. %s 수는?" % (N, a, b, dtxt, ask),
                choices=ch, answer=an,
                why="작년 남학생을 x명이라 하면 [[%d/100]]x - [[%d/100]](%d - x) = %d, x = %d. %s" % (a, b, N, d, x, "올해 남학생은 %d명." % (x * (100 + a) // 100) if ask == "올해 남학생" else ""),
                topic="증가와 감소", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        a = r.randint(2, 9)
        h = r.randint(3, 15)
        P = 2 * (h + a + h)
        break
    assert only(range(1, 100), lambda t: 2 * (t + t + a) == P) == h
    area = h * (h + a)
    return dict(type="short", prompt="가로의 길이가 세로의 길이보다 %d cm 더 긴 직사각형의 둘레의 길이가 %d cm일 때, 이 직사각형의 넓이를 구하시오." % (a, P),
                answer=str(area), accept=[str(area), "%d cm^2" % area, "%dcm^2" % area], unit="cm²",
                why="세로를 x cm라 하면 2{x + (x + %d)} = %d, x = %d. 넓이는 %d × %d = %d." % (a, P, h, h + a, h, area), topic="도형에 대한 문제", level="중")


def s14(r):
    while True:
        a, b = r.sample([3, 4, 5, 6, 8, 10, 12, 15, 20], 2)
        if a > b:
            a, b = b, a                    # a 느림, b 빠름
        m = r.choice([10, 12, 15, 20, 24, 30, 40, 45])
        x = F(m, 60) / (F(1, a) - F(1, b))
        if x.denominator == 1 and 2 <= x <= 40:
            break
    x = int(x)
    assert only(range(1, 300), lambda t: F(t, a) - F(t, b) == F(m, 60)) == x
    prompt = "집에서 도서관까지 가는데 시속 %d km로 가면 시속 %d km로 갈 때보다 %d분 늦게 도착한다. 집에서 도서관까지의 거리는 몇 km인지 구하시오. (풀이 과정을 쓰시오.)" % (a, b, m)
    return dict(type="essay", prompt=prompt, answer="%d km" % x, h=48,
                model="거리를 x km라 하면 (걸린 시간의 차) = %d분 = [[%d/60]]시간이므로 [[x/%d]] - [[x/%d]] = [[%d/60]]. 양변에 %d을(를) 곱하여 풀면 x = %d. 따라서 %d km."
                      % (m, m, a, b, m, 60, x, x),
                keyPoints=["%d분 = %s시간으로 단위를 맞춤" % (m, plain(F(m, 60))), "x/%d - x/%d = %s" % (a, b, plain(F(m, 60))), "%d km" % x],
                rubric=[{"text": "%d분을 %s시간으로 바꿈" % (m, plain(F(m, 60))), "points": 2}, {"text": "방정식 x/%d - x/%d = %s을(를) 세움" % (a, b, plain(F(m, 60))), "points": 3},
                        {"text": "방정식을 풀어 %d km를 구함" % x, "points": 3}],
                topic="거리·속력·시간", level="중상")


def s15(r):
    while True:
        a, b = r.sample([3, 4, 5, 6, 8, 10, 12, 15], 2)
        if a > b:
            a, b = b, a
        M = r.choice([200, 300, 400, 500, 600])
        c = r.randint(a + 1, b - 1) if b - a >= 2 else None
        if c is None:
            continue
        x = F(M * (b - c), b - a)              # a% 소금물의 양
        if x.denominator != 1 or not (0 < x < M) or (M * c) % 100:
            continue
        d = r.choice([k for k in range(c + 1, c + 10)])
        y = M - F(c * M, d)
        if y.denominator == 1 and y > 0 and (int(x) * a) % 100 == 0:
            break
    x, y = int(x), int(y)
    assert only(range(0, M + 1), lambda t: F(a * t + b * (M - t), 100) == F(c * M, 100)) == x
    assert only(range(0, M + 1), lambda t: F(c * M, 100) == F(d * (M - t), 100)) == y
    prompt = ("%d%%의 소금물과 %d%%의 소금물을 섞어서 %d%%의 소금물 %d g을 만들었다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 섞은 %d%%의 소금물의 양을 구하시오.\n"
              "(2) 만든 %d%%의 소금물에서 물을 증발시켜 %d%%의 소금물을 만들려면 몇 g의 물을 증발시켜야 하는지 구하시오.") % (a, b, c, M, a, c, d)
    salt = c * M // 100
    return dict(type="essay", prompt=prompt, answer="(1) %d g (2) %d g" % (x, y), h=60,
                model="(1) %d%%의 소금물을 x g이라 하면 %d%%의 소금물은 (%d - x) g. [[%d/100]]x + [[%d/100]](%d - x) = [[%d/100]] × %d, x = %d. (2) 소금의 양은 %d g. 증발시킬 물을 y g이라 하면 %d = [[%d/100]](%d - y), y = %d."
                      % (a, b, M, a, b, M, c, M, x, salt, salt, d, M, y),
                keyPoints=["소금의 양으로 방정식", "(1) %d g" % x, "소금 %d g은 그대로" % salt, "(2) %d g" % y],
                rubric=[{"text": "소금의 양에 대한 방정식을 세움", "points": 3}, {"text": "(1) %d g" % x, "points": 2},
                        {"text": "증발 후에도 소금의 양 %d g이 같음을 이용해 방정식을 세움" % salt, "points": 3}, {"text": "(2) %d g" % y, "points": 2}],
                topic="농도에 대한 문제", level="상")


def s16(r):
    while True:
        a, b = r.sample([40, 50, 60, 70, 80, 90, 100, 120], 2)
        if a < b:
            a, b = b, a
        L = r.choice([600, 720, 800, 900, 1000, 1200, 1500, 1800, 2000])
        k2 = r.choice([1, 2])                      # 같은 방향: 처음 / 두 번째 만남
        t1 = F(L, a + b); t2 = F(k2 * L, a - b)
        if t1.denominator == 1 and t2.denominator == 1 and t2 <= 200:
            break
    t1, t2 = int(t1), int(t2)
    assert only(range(1, 500), lambda t: a * t + b * t == L) == t1
    meets = [t for t in range(1, 500) if (a * t - b * t) % L == 0]
    assert meets[k2 - 1] == t2
    nth = "처음으로" if k2 == 1 else "두 번째로"
    prompt = ("둘레의 길이가 %d m인 호수의 둘레를 A는 분속 %d m로, B는 분속 %d m로 걷는다. 두 사람이 같은 지점에서 동시에 출발할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 서로 반대 방향으로 걸을 때, 두 사람이 처음으로 만나는 것은 출발한 지 몇 분 후인지 구하시오.\n(2) 같은 방향으로 걸을 때, 두 사람이 %s 만나는 것은 출발한 지 몇 분 후인지 구하시오.") % (L, a, b, nth)
    return dict(type="essay", prompt=prompt, answer="(1) %d분 후 (2) %d분 후" % (t1, t2), h=72,
                model="(1) x분 후에 처음 만난다고 하면 두 사람이 걸은 거리의 합이 둘레와 같으므로 %dx + %dx = %d, x = %d. (2) 같은 방향이면 A가 B보다 한 바퀴 더 걸을 때마다 만나므로, %s 만날 때는 A가 %s(%d m) 더 걷는다. %dx - %dx = %d, x = %d."
                      % (a, b, L, t1, nth, "한 바퀴" if k2 == 1 else "두 바퀴", k2 * L, a, b, k2 * L, t2),
                keyPoints=["(걸은 거리의 합) = 둘레", "%d분 후" % t1, "(걸은 거리의 차) = 둘레%s" % ("" if k2 == 1 else "의 2배"), "%d분 후" % t2],
                rubric=[{"text": "반대 방향: 걸은 거리의 합 = %d m로 방정식을 세움" % L, "points": 4}, {"text": "(1) %d분 후" % t1, "points": 3},
                        {"text": "같은 방향 %s 만남: 거리의 차 = %d m로 방정식을 세움" % (nth.rstrip("로").rstrip("으"), k2 * L), "points": 4}, {"text": "(2) %d분 후" % t2, "points": 3}],
                topic="거리·속력·시간(호수 둘레)", level="최상")


if __name__ == "__main__":
    run(META, [J(g) for g in (q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16)])
