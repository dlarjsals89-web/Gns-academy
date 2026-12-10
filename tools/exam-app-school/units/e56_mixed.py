# -*- coding: utf-8 -*-
"""초5-01 자연수의 혼합 계산 — ③ 응용·심화 (학교 단원평가형).
규칙: 수치는 모두 식으로 계산하고, 문항마다 assert 로 한 번 더 다른 방법으로 확인한다. 괄호는 ( ) 만 쓴다."""
import re, math
from fractions import Fraction as F
from gx import *

META = dict(unit="e56-mixed", tag="초5-01", title="자연수의 혼합 계산", grade="초5")


# ───────── 단원 안 도우미
def ev(s):
    """'12 + 3 × (4 - 1)' 같은 식 문자열을 분수로 정확히 계산한다(검산용)."""
    t = re.sub(r"\d+", lambda m: "F(%s)" % m.group(0), s.replace("×", "*").replace("÷", "/"))
    return eval(t, {"F": F})


def nat(v):
    v = F(v); assert v.denominator == 1 and v > 0, v
    return int(v)


def W(ans, cands, step=1):
    """오답 후보: 실수에서 나오는 값(자연수만) 뒤에 정답 둘레의 값을 채운다."""
    out = []
    for c in list(cands) + [ans + k * step for k in (1, -1, 2, -2, 3, -3, 5, 4, -4, 6, -5, 7, 8)]:
        c = F(c)
        if c.denominator == 1 and c > 0 and c != ans and int(c) not in out: out.append(int(c))
    return out


def _bad(items):
    a = [it["answer"] for it in items if it["type"] == "mc"]
    return any(a.count(k) > 4 for k in "12345") or any(a[i] == a[i + 1] == a[i + 2] for i in range(len(a) - 2))


# ───────── 선택형
def q1(r):   # 하 · 계산 순서
    while True:
        a, b, c, d, e = r.randint(30, 90), r.randint(2, 6), r.randint(2, 9), r.randint(2, 9), r.randint(2, 6)
        k = r.choice("ABC")
        if k == "A":
            expr = "%d - %d × (%d + %d) ÷ %d" % (a, b, c, d, e); right = "%d + %d" % (c, d)
            wrong = ["%d - %d" % (a, b), "%d × (%d + %d)" % (b, c, d), "(%d + %d) ÷ %d" % (c, d, e), "%d ÷ %d" % (d, e)]
            ok = (b * (c + d)) % e == 0 and a > b * (c + d) // e
            why = "( )가 있으면 ( ) 안을 가장 먼저 계산합니다."
        elif k == "B":
            expr = "%d - %d + %d × %d ÷ %d" % (a, b, c, d, e); right = "%d × %d" % (c, d)
            wrong = ["%d - %d" % (a, b), "%d + %d" % (b, c), "%d ÷ %d" % (d, e), "%d - %d + %d" % (a, b, c)]
            ok = (c * d) % e == 0 and a > b and c != e
            why = "곱셈과 나눗셈을 덧셈과 뺄셈보다 먼저 계산하고, 곱셈과 나눗셈은 앞에서부터 차례로 계산합니다."
        else:
            p, q = c + d + 1, c
            expr = "%d ÷ (%d - %d) + %d × %d" % (a, p, q, b, e); right = "%d - %d" % (p, q)
            wrong = ["%d ÷ %d" % (a, p), "%d + %d" % (q, b), "%d × %d" % (b, e), "%d ÷ (%d - %d)" % (a, p, q)]
            ok = a % (p - q) == 0
            why = "( )가 있으면 ( ) 안을 가장 먼저 계산합니다."
        if ok and len({right, *wrong}) == 5: break
    assert right in expr and ev(expr).denominator == 1 and ev(expr) > 0
    return mcfix(r, 4, "하", "계산 순서", "다음 식을 계산할 때 가장 먼저 계산해야 하는 부분은 어느 것입니까?\n%s" % expr, right, wrong, why)


def q2(r):   # 하 · 혼합 계산
    while True:
        a, b, c, d, e = r.randint(12, 60), r.randint(3, 9), r.randint(3, 9), r.randint(4, 30), r.randint(2, 6)
        k = r.choice("ABC")
        if k == "A":
            expr = "%d + %d × %d - %d" % (a, b, c, d); ans = a + b * c - d; ws = [(a + b) * c - d, a + b * (c - d), (a + b) * (c - d), a + b * c + d]
            ok = ans > 0 and c != d
        elif k == "B":
            b2 = b * c
            expr = "%d - %d ÷ %d + %d" % (a + b2, b2, c, d); ans = a + b2 - b + d; ws = [F(a, c) + d, a + b2 - b - d, F(a + b2 - b2, 1) + d, a + b2 - F(b2, c + d)]
            ok = True
        else:
            d2 = d - d % e + e
            expr = "%d + %d × %d - %d ÷ %d" % (a, b, c, d2, e); ans = a + b * c - d2 // e; ws = [F((a + b) * c - d2, e), (a + b) * c - d2 // e, a + F(b * c - d2, e), a + b * c + d2 // e]
            ok = ans > 0
        if ok: break
    assert ev(expr) == ans
    return mc(r, 4, "하", "혼합 계산", "다음 식을 계산한 값은 얼마입니까?\n%s" % expr, ans, W(ans, ws), "곱셈과 나눗셈을 먼저 계산합니다. 계산한 값은 %d입니다." % ans)


def q3(r):   # 하 · 괄호가 있는 식과 없는 식
    while True:
        k = r.choice("ABCD"); a, b, c = r.randint(40, 95), r.randint(12, 30), r.randint(3, 9)
        if k == "A": e1, e2 = "%d - %d + %d" % (a, b, c), "%d - (%d + %d)" % (a, b, c); f = 2 * c
        elif k == "B":
            b = r.randint(2, 6); c = r.randint(2, 5); a = b * c * r.randint(2, 6)
            e1, e2 = "%d ÷ %d × %d" % (a, b, c), "%d ÷ (%d × %d)" % (a, b, c); f = a // b * c - a // (b * c)
        elif k == "C":
            a = r.randint(4, 9); b = r.randint(6, 15)
            e1, e2 = "%d × %d + %d" % (a, b, c), "%d × (%d + %d)" % (a, b, c); f = a * c - c
        else:
            a = r.randint(30, 60); b = r.randint(4, 9)
            e1, e2 = "%d - %d × %d" % (a, b, c), "(%d - %d) × %d" % (a, b, c); f = (a - b) * c - (a - b * c)
            if a - b * c <= 0: continue
        v1, v2 = ev(e1), ev(e2)
        if v1 > 0 and v2 > 0 and v1 != v2: break
    ans = nat(abs(v1 - v2)); assert ans == f
    return mc(r, 5, "하", "( )가 있는 식", "두 식 ㉠과 ㉡을 각각 계산하였을 때, 계산 결과의 차는 얼마입니까?", ans, W(ans, [v1, v2, v1 + v2, ans // 2 if ans % 2 == 0 else ans * 2, ans * 2]),
              "㉠ = %d, ㉡ = %d이므로 차는 %d입니다." % (v1, v2, ans), box={"title": None, "lines": ["㉠ " + e1, "㉡ " + e2]})


def q4(r):   # 중 · □ 구하기 (거꾸로 계산)
    k = r.choice("ABC"); x = r.randint(3, 15); a, b, c = r.randint(2, 9), r.randint(2, 8), r.randint(3, 20)
    if k == "A":
        d = (x + a) * b - c
        if d <= 0: return q4(r)
        tmpl = "(□ + %d) × %d - %d = %d" % (a, b, c, d); ws = [F(d - c, b) - a, F(d + c, b) + a, d + c - a * b, F(d + c - a, b)]
        how = "%d + %d = %d, %d ÷ %d = %d, %d - %d = %d" % (d, c, d + c, d + c, b, x + a, x + a, a, x)
    elif k == "B":
        x = x * b; c = r.randint(2, 6); d = a + x // b * c
        tmpl = "%d + □ ÷ %d × %d = %d" % (a, b, c, d); ws = [F((d - a) * c, b), F(d - a, b * c), F((d + a) * b, c), (d - a) * b * c]
        how = "%d - %d = %d, %d ÷ %d = %d, %d × %d = %d" % (d, a, d - a, d - a, c, x // b, x // b, b, x)
    else:
        a = r.randint(50, 99); c = r.randint(2, 6); x = b + r.randint(2, 9); d = a - (x - b) * c
        if d <= 0: return q4(r)
        tmpl = "%d - (□ - %d) × %d = %d" % (a, b, c, d); ws = [F(a - d, c) - b, F(a + d, c) + b, F(a - d, c), (a - d) * c + b]
        how = "%d - %d = %d, %d ÷ %d = %d, %d + %d = %d" % (a, d, a - d, a - d, c, x - b, x - b, b, x)
    lhs, rhs = tmpl.split(" = ")
    assert ev(lhs.replace("□", str(x))) == int(rhs)
    assert [t for t in range(1, 400) if ev(lhs.replace("□", str(t))) == int(rhs)] == [x]
    return mc(r, 5, "중", "□가 있는 혼합 계산", "□ 안에 알맞은 수는 얼마입니까?\n%s" % tmpl, x, W(x, ws), "계산 순서를 거꾸로 생각합니다. %s이므로 □ = %d입니다." % (how, x))


def q5(r):   # 중 · 하나의 식으로 나타내기
    k = r.choice("ABC")
    if k == "A":
        nm = r.choice(["지호", "서윤", "민재", "하린"]); (i1, u1), (i2, u2) = r.sample([("공책", "권"), ("지우개", "개"), ("연필", "자루"), ("색연필", "자루"), ("풀", "개")], 2)
        a, c = r.sample([300, 400, 500, 600, 700, 800, 900, 1200], 2); b, d = r.randint(2, 5), r.randint(2, 4); N = r.choice([10000, 8000, 9000])
        if b == d or a * b + c * d >= N: return q5(r)
        right = "%d - (%d × %d + %d × %d)" % (N, a, b, c, d); val = N - a * b - c * d
        wrong = ["%d - %d × %d + %d × %d" % (N, a, b, c, d), "(%d - %d) × %d + %d × %d" % (N, a, b, c, d), "%d - (%d + %d) × (%d + %d)" % (N, a, c, b, d), "%d - %d × (%d + %d) × %d" % (N, a, b, c, d)]
        p = "%s는 %d원을 가지고 한 %s에 %d원인 %s %d%s%s 한 %s에 %d원인 %s %d%s를 샀습니다. 남은 돈이 얼마인지 구하는 식으로 알맞은 것은 어느 것입니까?" % (
            nm, N, u1, a, i1, b, u1, "과" if (ord(u1[-1]) - 0xAC00) % 28 else "와", u2, c, i2, d, u2)
        why = "산 물건의 값 (%d × %d + %d × %d)을 %d에서 뺍니다. 남은 돈은 %d원입니다." % (a, b, c, d, N, val)
    elif k == "B":
        thing = r.choice(["사탕", "구슬", "색종이", "붙임딱지"]); b, c, d = r.randint(8, 15), r.randint(8, 15), r.randint(3, 8); A = (b + c) * d + r.randint(5, 30)
        if b == c: return q5(r)
        right = "%d - (%d + %d) × %d" % (A, b, c, d); val = A - (b + c) * d
        wrong = ["%d - %d + %d × %d" % (A, b, c, d), "(%d - %d + %d) × %d" % (A, b, c, d), "%d - %d × %d + %d" % (A, b, d, c), "%d - (%d + %d × %d)" % (A, b, c, d)]
        p = "%s %d개를 남학생 %d명과 여학생 %d명에게 한 명에 %d개씩 나누어 주었습니다. 남은 %s의 수를 구하는 식으로 알맞은 것은 어느 것입니까?" % (thing, A, b, c, d, thing)
        why = "학생 수 (%d + %d)에 %d를 곱한 값을 %d에서 뺍니다. 남은 %s은(는) %d개입니다." % (b, c, d, A, thing, val)
    else:
        fruit = r.choice(["귤", "방울토마토", "딸기", "밤"]); c = r.randint(4, 8); a = c * r.randint(2, 4); b = r.randint(3, 6); d = r.randint(2, 5)
        if c == d or a * b // c <= d or b % c == 0 or (a * b - d) % c == 0: return q5(r)
        right = "%d × %d ÷ %d - %d" % (a, b, c, d); val = a * b // c - d
        wrong = ["%d × %d ÷ (%d - %d)" % (a, b, c, d), "(%d × %d - %d) ÷ %d" % (a, b, d, c), "%d × %d - %d ÷ %d" % (a, b, d, c), "%d + %d ÷ %d - %d" % (a, b, c, d)]
        p = "한 상자에 %d개씩 들어 있는 %s %d상자를 %d명이 똑같이 나누어 가졌습니다. 그중에서 지아가 %d개를 먹었다면, 지아에게 남은 %s의 수를 구하는 식으로 알맞은 것은 어느 것입니까?" % (a, fruit, b, c, d, fruit)
        why = "전체 %d × %d를 %d로 나눈 뒤 %d를 뺍니다. 남은 %s은(는) %d개입니다." % (a, b, c, d, fruit, val)
    assert ev(right) == val and val > 0
    for w in wrong: assert ev(w) != val, (right, w)
    return mcfix(r, 5, "중", "하나의 식으로 나타내기", p, right, wrong, why)


def q6(r):   # 중 · ( )를 지워도 결과가 같은 식
    strip = lambda s: s.replace("(", "").replace(")", "")
    def gen(kind):
        for _ in range(500):
            a, b, c, d = r.randint(20, 60), r.randint(3, 9), r.randint(2, 6), r.randint(2, 9)
            s = {"R1": "%d + (%d × %d) - %d" % (a, b, c, d), "R2": "%d - (%d ÷ %d) + %d" % (a, b * c, c, d), "R3": "(%d + %d) - %d" % (a, b, d),
                 "R4": "(%d × %d) ÷ %d" % (b, c * d, c), "R5": "%d + (%d - %d)" % (a, b + d, d),
                 "W1": "(%d + %d) × %d" % (a, b, c), "W2": "%d - (%d + %d)" % (a, b, d), "W3": "%d × (%d - %d)" % (c, a, b), "W4": "%d ÷ (%d × %d)" % (b * c * d, b, c),
                 "W5": "%d - (%d - %d)" % (a, b + d, d), "W6": "(%d - %d) ÷ %d" % (a + (c - (a - b * c) % c) % c, b * c, c), "W7": "%d + (%d + %d) × %d" % (a, b, d, c)}[kind]
            v1, v2 = ev(s), ev(strip(s))
            if v1 > 0 and v2 > 0 and v1.denominator == 1 and v2.denominator == 1 and (v1 == v2) == (kind[0] == "R"): return s
        raise ValueError(kind)
    right = gen(r.choice(["R1", "R2", "R3", "R4", "R5"])); wrong = [gen(k) for k in r.sample(["W1", "W2", "W3", "W4", "W5", "W6", "W7"], 4)]
    assert ev(right) == ev(strip(right)) and all(ev(w) != ev(strip(w)) for w in wrong)
    return mcfix(r, 5, "중", "( )의 역할", "다음 중 ( )를 지우고 계산해도 계산 결과가 달라지지 않는 식은 어느 것입니까?", right, wrong,
                 "%s 은 ( )가 없어도 계산하는 순서(또는 결과)가 같습니다. 값은 %d입니다. 나머지는 ( )를 지우면 값이 달라집니다." % (right, ev(right)))


def q7(r):   # 중 · 보기 (계산이 옳은 것)
    def one(kind, true):
        for _ in range(500):
            a, b, c, d = r.randint(20, 60), r.randint(3, 9), r.randint(2, 6), r.randint(2, 9)
            if kind == 0: s = "%d - %d + %d" % (a, b, d); bad = a - (b + d)
            elif kind == 1: s = "%d ÷ %d × %d" % (b * c * d, b, c); bad = d
            elif kind == 2: s = "%d + %d × %d" % (a, b, c); bad = (a + b) * c
            elif kind == 3: s = "%d - %d ÷ %d" % (a + b * c, b * c, c); bad = F(a, c)
            elif kind == 4: s = "(%d + %d) × %d - %d" % (b, d, c, c); bad = (b + d) * (c - c) + b + d * c - c
            else: s = "%d × %d - %d × %d" % (b + 3, c + 2, c, d); bad = ((b + 3) * (c + 2) - c) * d
            v = ev(s); bad = F(bad)
            if v > 0 and v.denominator == 1 and bad > 0 and bad.denominator == 1 and bad != v: return ("%s = %d" % (s, v if true else bad), true)
        raise ValueError
    while True:
        st = [one(k, r.random() < .5) for k in r.sample(range(6), 4)]
        if 1 <= sum(t for _, t in st) <= 3: break
    for s, t in st:
        l, v = s.split(" = "); assert (ev(l) == int(v)) == t
    return bogi(r, 5, "중", "계산 순서 종합", "계산이 옳은 것만을 <보기>에서 있는 대로 고른 것은 어느 것입니까?", st,
                "바르게 계산하면 " + ", ".join("%s = %d" % (s.split(" = ")[0], ev(s.split(" = ")[0])) for s, _ in st) + "입니다.")


DEFS = [("가 × 나 - (가 + 나)", lambda p, q: p * q - (p + q)), ("(가 + 나) × 나 - 가", lambda p, q: (p + q) * q - p),
        ("(가 - 나) × 나 + 가", lambda p, q: (p - q) * q + p), ("가 + 가 × 나 - 나", lambda p, q: p + p * q - q), ("가 × 가 - 나 × (가 - 나)", lambda p, q: p * p - q * (p - q))]


def q8(r):   # 중 · 약속 셈
    sym = r.choice("★◎◆♣"); txt, f = r.choice(DEFS)
    while True:
        p, q, t = r.randint(5, 9), r.randint(2, 4), r.randint(2, 4)
        if q != t and p > q: break
    m = f(p, q); ans = f(m, t)
    sub = lambda a, b: ev(txt.replace("가", str(a)).replace("나", str(b)))
    assert sub(p, q) == m and sub(m, t) == ans and m > t and ans > 0
    return mc(r, 5, "중", "약속에 따라 계산하기", "기호 %s를 다음과 같이 약속할 때, (%d %s %d) %s %d의 값은 얼마입니까?\n가 %s 나 = %s" % (sym, p, sym, q, sym, t, sym, txt), ans,
              W(ans, [m, f(p, f(q, t)) if q > t else f(t, m), f(t, m) if m != t else m + 1, f(q, p) if f(q, p) > 0 else m + t, m * t, m + t]),
              "%d %s %d = %d이고, %d %s %d = %d입니다." % (p, sym, q, m, m, sym, t, ans))


def q9(r):   # 중상 · 잘못 계산한 식 바로잡기
    while True:
        a, b, x = r.randint(3, 9), r.randint(2, 8), r.randint(4, 15)
        if a != b: break
    if r.random() < .5:
        c = x * a + b; ans = (x + a) * b; assert F(c - b, a) == x
        p = "어떤 수에 %d%s 더한 다음 %d%s 곱해야 할 것을 잘못하여 어떤 수에 %d%s 곱한 다음 %d%s 더했더니 %d%s 되었습니다. 바르게 계산한 값은 얼마입니까?" % (
            a, jo(a, "을를"), b, jo(b, "을를"), a, jo(a, "을를"), b, jo(b, "을를"), c, jo(c, "이가"))
        ws = [x, x + a, x + a * b, (c + a) * b, x * a + b, x * b + a]
        why = "(어떤 수) × %d + %d = %d에서 어떤 수는 %d입니다. 바르게 계산하면 (%d + %d) × %d = %d입니다." % (a, b, c, x, x, a, b, ans)
    else:
        x = a * (b + r.randint(2, 9)); c = x * a + b; ans = x // a - b; assert F(c - b, a) == x and ans > 0
        p = "어떤 수를 %d%s 나눈 다음 %d%s 빼야 할 것을 잘못하여 어떤 수에 %d%s 곱한 다음 %d%s 더했더니 %d%s 되었습니다. 바르게 계산한 값은 얼마입니까?" % (
            a, jo(a, "으로"), b, jo(b, "을를"), a, jo(a, "을를"), b, jo(b, "을를"), c, jo(c, "이가"))
        ws = [x, x // a, F(c, a) - b, x // a + b, F(x - b, a), x - b]
        why = "(어떤 수) × %d + %d = %d에서 어떤 수는 %d입니다. 바르게 계산하면 %d ÷ %d - %d = %d입니다." % (a, b, c, x, x, a, b, ans)
    return mc(r, 6, "중상", "잘못 계산한 식 바로잡기", p, ans, W(ans, ws), why)


def jo(n, kind):
    """숫자 뒤 조사. 받침 있는 끝소리(0,1,3,6,7,8)와 없는 끝소리(2,4,5,9)를 가른다. '으로'는 1·7·8 뒤에서 '로'(ㄹ 받침)."""
    d = int(str(n)[-1]); bat = d in (0, 1, 3, 6, 7, 8)
    if kind == "을를": return "을" if bat else "를"
    if kind == "이가": return "이" if bat else "가"
    if kind == "은는": return "은" if bat else "는"
    if kind == "과와": return "과" if bat else "와"
    if kind == "으로": return "으로" if d in (0, 3, 6) else "로"
    raise KeyError(kind)


def q10(r):  # 중상 · 가격표 읽기 (표)
    goods = [("연필", "자루", 12, range(300, 601, 50)), ("공책", "권", 5, range(600, 1201, 100)), ("지우개", "개", 4, range(200, 501, 50)), ("풀", "개", 3, range(400, 901, 100)), ("색연필", "자루", 6, range(250, 501, 50))]
    while True:
        pick = r.sample(goods, 3); unit = [r.choice(list(g[3])) for g in pick]; cnt = [r.randint(2, min(5, g[2] - 1)) for g in pick]
        cost = sum(u * c for u, c in zip(unit, cnt)); N = 5000 if cost < 4500 else 10000
        if cost < 9500 and len(set(cnt)) >= 2 and len(set(unit)) == 3: break
    ans = N - cost
    expr = "%d - (%s)" % (N, " + ".join("%d ÷ %d × %d" % (u * g[2], g[2], c) for g, u, c in zip(pick, unit, cnt)))
    assert ev(expr) == ans and ans > 0
    packs = sum(u * g[2] for g, u in zip(pick, unit))
    ws = [cost, N - sum(u * g[2] * c for g, u, c in zip(pick, unit, cnt)), N - packs, N - sum(unit), ans + unit[0], ans - unit[1], ans + unit[2] * cnt[2], N - cost + 500, N - cost - 500]
    return mc(r, 6, "중상", "표를 보고 식 세우기", "어느 문구점의 가격표입니다. 낱개로 살 때에는 묶음의 값을 낱개의 수로 똑같이 나눈 값을 냅니다. %s을 사고 %d원을 냈다면 거스름돈은 몇 원입니까?" % (
        ", ".join("%s %d%s" % (g[0], c, g[1]) for g, c in zip(pick, cnt)), N), ans, W(ans, ws, 100),
              "%s = %d(원)" % (expr, ans), table={"head": ["물건", "묶음", "묶음의 값"], "rows": [[g[0], "%d%s" % (g[2], g[1]), "%d원" % (u * g[2])] for g, u in zip(pick, unit)]})


def q11(r):  # 상 · ( )를 한 번 넣어 가장 큰 값 만들기
    while True:
        ops = r.choice([("+", "×", "-"), ("-", "+", "×"), ("×", "-", "+"), ("+", "×", "+"), ("×", "+", "-")]); n = [r.randint(2, 9) for _ in range(4)]
        if len(set(n)) < 4: continue
        base = "%d %s %d %s %d %s %d" % (n[0], ops[0], n[1], ops[1], n[2], ops[2], n[3])
        if ev(base) <= 0: continue
        res = {}
        for i in range(4):
            for j in range(i + 1, 4):
                if (i, j) == (0, 3): continue
                t = [str(v) for v in n]; t[i] = "(" + t[i]; t[j] = t[j] + ")"
                s = "%s %s %s %s %s %s %s" % (t[0], ops[0], t[1], ops[1], t[2], ops[2], t[3]); v = ev(s)
                if v > 0: res[s] = int(v)
        best = max(res.values()); tops = [s for s, v in res.items() if v == best]
        if best > ev(base) and len(set(res.values())) >= 3: break
    others = sorted(set(res.values()) - {best}, reverse=True)
    assert all(v <= best for v in res.values()) and len(res) >= 3
    return mc(r, 6, "상", "( )를 넣어 가장 큰 값 만들기", "다음 식에 ( )를 한 번만 넣어 계산 결과가 가장 큰 자연수가 되게 하려고 합니다. 이때의 계산 결과는 얼마입니까?\n%s" % base, best,
              W(best, others + [int(ev(base))], 2), "%s = %d일 때 가장 큽니다. (( )가 없을 때의 값은 %d)" % (tops[0], best, ev(base)))


def q12(r):  # 상 · 실생활 (상자 무게 / 겹쳐 붙인 색 테이프)
    k = r.choice("ABC")
    if k == "A":
        thing = r.choice(["동화책", "공책", "통조림", "음료수 캔"]); w = r.choice(range(250, 601, 50)); box = r.choice(range(300, 901, 50)); a = r.randint(8, 15); b = r.randint(3, 6)
        Wt = box + w * a; V = box + w * (a - b)
        assert nat(ev("%d - (%d - %d) ÷ %d × %d" % (Wt, Wt, V, b, a))) == box
        return mc(r, 6, "상", "혼합 계산의 활용", "무게가 같은 %s %d개가 들어 있는 상자의 무게를 재었더니 %d g이었습니다. 이 상자에서 %s %d개를 꺼낸 뒤 다시 무게를 재었더니 %d g이었습니다. 빈 상자의 무게는 몇 g입니까?" % (thing, a, Wt, thing, b, V), box,
                  W(box, [w, V - w * b, Wt - (Wt - V) * a // b + w, Wt - w * b, V - w * a if V > w * a else w * 2, box + w], 50), "%s 한 개의 무게는 (%d - %d) ÷ %d = %d(g)이므로 빈 상자의 무게는 %d - %d × %d = %d(g)입니다." % (thing, Wt, V, b, w, Wt, w, a, box))
    L = r.choice([15, 18, 20, 24, 25, 30]); n = r.randint(6, 12); ov = r.randint(2, 5); T = L * n - ov * (n - 1)
    pos = 0
    for i in range(n): pos = L if i == 0 else pos + L - ov      # 한 장씩 붙여 보며 다시 센다
    assert pos == T
    if k == "B":
        return mc(r, 6, "상", "혼합 계산의 활용", "길이가 %d cm인 색 테이프 %d장을 %d cm씩 겹치게 한 줄로 길게 이어 붙였습니다. 이어 붙인 색 테이프의 전체 길이는 몇 cm입니까?" % (L, n, ov), T,
                  W(T, [L * n - ov * n, L * n, L * n - ov, (L - ov) * (n - 1), L * n + ov * (n - 1), T + L], 2), "겹친 부분은 (%d - 1)군데입니다. %d × %d - %d × (%d - 1) = %d(cm)" % (n, L, n, ov, n, T))
    return mc(r, 6, "상", "혼합 계산의 활용", "길이가 %d cm인 색 테이프 %d장을 같은 길이만큼씩 겹치게 한 줄로 길게 이어 붙였더니 전체 길이가 %d cm가 되었습니다. 색 테이프를 몇 cm씩 겹치게 붙였습니까?" % (L, n, T), ov,
              W(ov, [F(L * n - T, n), L * n - T, n - 1, ov + 1, ov - 1, ov + 2, ov + 3, ov + 4]), "겹친 부분은 (%d - 1)군데입니다. (%d × %d - %d) ÷ (%d - 1) = %d(cm)" % (n, L, n, T, n, ov))


# ───────── 서답형
def s1(r):   # 중 · 단답: □에 들어갈 수 있는 가장 큰 자연수
    while True:
        a, b, c, d, e = r.randint(5, 20), r.randint(2, 6), r.randint(6, 9), r.randint(6, 9), r.randint(2, 15)
        rhs = c * d - e; ok = [t for t in range(1, 200) if a + t * b < rhs]
        if len(ok) >= 3 and (rhs - a) % b != 1: break
    ans = max(ok); assert a + ans * b < rhs <= a + (ans + 1) * b
    return short(6, "중", "□에 들어갈 수 있는 수", "□ 안에 들어갈 수 있는 자연수 중에서 가장 큰 수를 구하시오.\n%d + □ × %d < %d × %d - %d" % (a, b, c, d, e), str(ans),
                 "오른쪽 식은 %d입니다. □ × %d가 %d보다 작아야 하므로 □ 안에 들어갈 수 있는 가장 큰 수는 %d입니다." % (rhs, b, rhs - a, ans))


def s2(r):   # 중상 · 서술: 잘못된 계산을 찾아 바르게 고치기
    nm = r.choice(["민수", "수아", "도윤", "예린", "준호"])
    while True:
        a, b, c, d, e = r.randint(30, 80), r.randint(2, 6), r.randint(2, 6), r.randint(2, 6), r.randint(2, 9); k = r.choice("ABC")
        if k == "A":
            if b == d or c == d: continue
            m = b * c * r.randint(1, 3); a = m + c * r.randint(3, 9)        # a - m ÷ c × d
            expr = "%d - %d ÷ %d × %d" % (a, m, c, d); wrong = [(a - m, "%d ÷ %d × %d" % (a - m, c, d)), ((a - m) // c, "%d × %d" % ((a - m) // c, d)), ((a - m) // c * d, None)]
            good = ["%d - %d × %d" % (a, m // c, d), "%d - %d" % (a, m // c * d)]; reason = "나눗셈과 곱셈을 뺄셈보다 먼저 계산해야 하는데 앞에서부터 차례로 계산했습니다."
        elif k == "B":
            if c <= d: continue
            m = e * r.randint(2, 5)                                          # a + b × (c - d) × m ÷ e  → 단순화: a + m × (c - d) ÷ e ... 대신 아래 꼴
            expr = "%d + %d × (%d - %d)" % (a, m, c + d, d); wrong = [(a + m, "%d × (%d - %d)" % (a + m, c + d, d)), (c, "%d × %d" % (a + m, c)), ((a + m) * c, None)]
            good = ["%d + %d × %d" % (a, m, c), "%d + %d" % (a, m * c)]; reason = "( ) 안을 먼저 계산한 다음 곱셈을 덧셈보다 먼저 계산해야 하는데 덧셈을 먼저 계산했습니다."
        else:
            a = b * r.randint(4, 9)                                          # a ÷ b + c × d - e
            if e >= c * d: continue
            expr = "%d ÷ %d + %d × %d - %d" % (a, b, c, d, e); q = a // b
            wrong = [(q, "%d + %d × %d - %d" % (q, c, d, e)), (q + c, "%d × %d - %d" % (q + c, d, e)), ((q + c) * d, "%d - %d" % ((q + c) * d, e)), ((q + c) * d - e, None)]
            good = ["%d + %d - %d" % (q, c * d, e), "%d - %d" % (q + c * d, e)]; reason = "곱셈을 덧셈보다 먼저 계산해야 하는데 덧셈을 먼저 계산했습니다."
        ans = ev(expr); bad = wrong[-1][0]
        if ans > 0 and ans.denominator == 1 and bad != ans and bad > 0: break
    ans = int(ans)
    for g in good: assert ev(g) == ans
    line = expr + "".join(" = %s" % (t if t else v) for v, t in wrong)
    return essay(8, "중상", "잘못된 계산 바르게 고치기", "%s는 다음과 같이 계산하였습니다. 계산이 잘못된 까닭을 쓰고, 바르게 계산한 값을 구하시오. (풀이 과정을 쓰시오.)" % nm,
                 "바르게 계산한 값: %d" % ans, [("잘못된 까닭(계산 순서)을 바르게 씀", 3), ("바른 순서로 계산하는 과정을 씀", 3), ("답 %d" % ans, 2)],
                 "%s\n바른 계산: %s = %s = %d" % (reason, expr, " = ".join(good), ans), box={"title": None, "lines": [line]}, lines=36)


def s3(r):   # 상 · 서술: 두 가게 비교
    thing, u = r.choice([("지우개", "개"), ("공책", "권"), ("연필", "자루"), ("머리끈", "개"), ("볼펜", "자루")])
    while True:
        a, b = r.sample([3, 4, 5, 6, 8], 2); u1, u2 = r.sample(range(300, 901, 50), 2); n = a * b // math.gcd(a, b) * r.choice([1, 2]); extra = r.choice([500, 1000, 1500]); kind = r.choice(["배달", "할인"])
        c1 = u1 * n - (extra if kind == "할인" else 0); c2 = u2 * n + (extra if kind == "배달" else 0)
        if 12 <= n <= 40 and c1 != c2 and abs(c1 - c2) <= 4000 and (u1 < u2) != (c1 < c2) and c1 > 0: break     # 낱개 값만 보면 답이 뒤집히는 경우만
    P, Q = u1 * a, u2 * b
    e1 = "%d ÷ %d × %d" % (P, a, n) + (" - %d" % extra if kind == "할인" else ""); e2 = "%d ÷ %d × %d" % (Q, b, n) + (" + %d" % extra if kind == "배달" else "")
    assert ev(e1) == c1 and ev(e2) == c2
    cheap = "가" if c1 < c2 else "나"; diff = abs(c1 - c2)
    cond = "가 가게에서는 산 값에서 %d원을 깎아 줍니다." % extra if kind == "할인" else "나 가게에서는 산 값에 배달비 %d원을 더 내야 합니다." % extra
    return essay(10, "상", "하나의 식으로 나타내어 비교하기",
                 "%s%s 가 가게에서는 %d%s에 %d원, 나 가게에서는 %d%s에 %d원에 팝니다. 그리고 %s %s %d%s를 사려고 할 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 가 가게와 나 가게에서 내야 하는 돈을 각각 하나의 식으로 나타내고 계산하시오.\n(2) 어느 가게에서 사는 것이 얼마나 더 쌉니까?" % (
                     thing, jo_k(thing, "을를"), a, u, P, b, u, Q, cond, thing, n, u),
                 "(1) 가: %d원, 나: %d원  (2) %s 가게가 %d원 더 쌉니다." % (c1, c2, cheap, diff),
                 [("가 가게: %s = %d" % (e1, c1), 3), ("나 가게: %s = %d" % (e2, c2), 3), ("두 값을 비교하여 %s 가게가 더 쌈을 밝힘" % cheap, 2), ("차 %d원" % diff, 2)],
                 "가 가게: %s = %d(원)\n나 가게: %s = %d(원)\n%d - %d = %d이므로 %s 가게가 %d원 더 쌉니다." % (e1, c1, e2, c2, max(c1, c2), min(c1, c2), diff, cheap, diff), lines=46)


def jo_k(word, kind):
    bat = (ord(word[-1]) - 0xAC00) % 28 != 0
    return {"을를": "을" if bat else "를", "은는": "은" if bat else "는", "이가": "이" if bat else "가"}[kind]


def chain_fig(shape):
    if shape == "정사각형":
        pts = {}
        for i in range(4): pts["_b%d" % i] = (i, 0); pts["_t%d" % i] = (i, 1)
        return fig_poly(pts, labels=[["_b0", "_b3", "_t3", "_t0"]], segs=[("_b1", "_t1"), ("_b2", "_t2")], size=(170, 76))
    if shape == "정삼각형":
        h = 3 ** .5 / 2; pts = {"_b0": (0, 0), "_b1": (1, 0), "_b2": (2, 0), "_t0": (.5, h), "_t1": (1.5, h)}
        return fig_poly(pts, labels=[["_b0", "_b2", "_t1", "_t0"]], segs=[("_t0", "_b1"), ("_b1", "_t1")], size=(150, 80))
    pts = {}; labs = []; s3_ = 3 ** .5
    for i in range(3):
        nm = []
        for j, ang in enumerate((30, 90, 150, 210, 270, 330)):
            key = "_h%d%d" % (i, j); pts[key] = (i * s3_ + math.cos(math.radians(ang)), math.sin(math.radians(ang))); nm.append(key)
        labs.append(nm)
    return fig_poly(pts, labels=labs, size=(170, 84))


def s4(r):   # 최상 · 서술: 규칙을 식으로 나타내기 (성냥개비)
    shape, first = r.choice([("정삼각형", 3), ("정사각형", 4), ("정육각형", 6)]); step = first - 1
    n1 = r.randint(8, 15)
    while True:
        M = r.randint(60, 150); k = (M - first) // step + 1; rem = (M - first) % step
        if rem >= 1 or r.random() < .2: break
    need = lambda n: first + step * (n - 1)
    cnt = 0; used = 0                                  # 하나씩 만들어 보며 다시 센다
    while used + (first if cnt == 0 else step) <= M: used += (first if cnt == 0 else step); cnt += 1
    assert cnt == k and M - used == rem and need(3) == {"정삼각형": 7, "정사각형": 10, "정육각형": 16}[shape]
    a1 = need(n1)
    return essay(14, "최상", "규칙을 찾아 하나의 식으로 나타내기",
                 "성냥개비로 다음 그림과 같이 %s을 옆으로 이어 붙여 만들고 있습니다. 그림은 %s 3개를 만든 것으로, 성냥개비를 %d개 사용했습니다. 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) %s %d개를 만드는 데 필요한 성냥개비의 수를 하나의 식으로 나타내고 구하시오.\n(2) 성냥개비 %d개로는 %s을 가장 많이 몇 개까지 만들 수 있고, 이때 성냥개비는 몇 개가 남습니까?" % (shape, shape, need(3), shape, n1, M, shape),
                 "(1) %d + %d × (%d - 1) = %d(개)  (2) %d개, 남는 성냥개비 %d개" % (first, step, n1, a1, k, rem),
                 [("첫 %s에 %d개, 하나 늘 때마다 %d개씩 더 필요함을 찾음" % (shape, first, step), 3), ("(1) 식 %d + %d × (%d - 1)" % (first, step, n1), 3), ("(1) 답 %d개" % a1, 2),
                  ("(2) (%d - %d) ÷ %d = %d … %d 를 이용함" % (M, first, step, (M - first) // step, rem), 4), ("(2) 답 %d개, %d개 남음" % (k, rem), 2)],
                 "첫 번째 %s에는 성냥개비가 %d개, 그다음부터는 하나를 만들 때마다 %d개씩 더 필요합니다.\n(1) %d + %d × (%d - 1) = %d(개)\n(2) 첫 번째에 %d개를 쓰면 %d개가 남고, %d ÷ %d = %d … %d입니다.\n따라서 1 + %d = %d(개)까지 만들 수 있고 성냥개비는 %d개 남습니다." % (
                     shape, first, step, first, step, n1, a1, first, M - first, M - first, step, (M - first) // step, rem, (M - first) // step, k, rem),
                 fig=chain_fig(shape), lines=50)


def build(r, ver):
    for _ in range(60):
        items = [q1(r), q2(r), q3(r), q4(r), q5(r), q6(r), q7(r), q8(r), q9(r), q10(r), q11(r), q12(r), s1(r), s2(r), s3(r), s4(r)]
        if not _bad(spread_answers(r, items)): break
    return spread_answers(r, items)
