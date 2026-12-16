#!/usr/bin/env python3
"""중2-02 식의 계산 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 8)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

META = dict(unit="m2-poly", tag="중2-02", title="식의 계산", grade="중2")


# ---------------- 조사 자동 맞춤: 문장 속 {을} {이} {은} {와} {로} {과} 를 앞 글자(수식의 읽는 소리)에 맞게 바꾼다.
import re as _re
_JP = {"을": ("을", "를"), "이": ("이", "가"), "은": ("은", "는"), "와": ("과", "와"), "과": ("과", "와"), "로": ("으로", "로")}


def _bat(t):
    """(받침 있음, ㄹ받침) — 수식은 읽는 소리 기준(2 → 이, x^2 → 제곱, [[a/b]] → b분의 a)."""
    t = t.rstrip().replace("̇", "").replace("⁠", "")
    if _re.search(r"\^(\d+|\([^)]*\)|[a-zA-Z])$", t):
        return True, False
    if t.endswith("]]"):
        m = _re.findall(r"\[\[(.+?)/", t)
        return _bat(m[-1]) if m else (False, False)
    t = t.rstrip(")]}' ")
    if not t:
        return False, False
    _mf = _re.search(r"(\d+)/\d+$", t)          # 73/99 → 구십구분의 칠십삼: 분자로 읽는다  [U 2라운드]
    if _mf:
        t = _mf.group(1)
    ch = t[-1]
    if ch.isdigit():
        return ch in "013678", ch in "178"
    if "가" <= ch <= "힣":
        k = (ord(ch) - 0xAC00) % 28
        return k != 0, k == 8
    if ch in "mnMN":
        return True, False
    if ch in "lL":
        return True, True
    return False, False


def J(s):
    if not isinstance(s, str) or "{" not in s:
        return s
    out, i = "", 0
    for m in _re.finditer(r"\{(을|이|은|와|과|로)\}", s):
        out += s[i:m.start()]
        b, rl = _bat(out)
        a1, a2 = _JP[m.group(1)]
        out += (a2 if (rl and m.group(1) == "로") else (a1 if b else a2))
        i = m.end()
    return out + s[i:]


def fin(o):
    if isinstance(o, dict):
        return {k: fin(v) for k, v in o.items()}
    if isinstance(o, list):
        return [fin(v) for v in o]
    return J(o)
M = "−"


def mcs(r, ans, wrong):
    opts = [ans] + [w for w in dict.fromkeys(wrong) if w != ans][:4]
    assert len(opts) == 5, (ans, wrong)
    order = list(range(5)); r.shuffle(order)
    disp = [None] * 5
    for i, p in enumerate(order):
        disp[p] = opts[i]
    return mc(r, order[0], order[1:], fmt=lambda k: disp[k])


# ---------------- 다항식 도구: {(지수들): 계수}
def P(*terms):
    out = {}
    for c, *e in terms:
        e = tuple(e)
        out[e] = out.get(e, F(0)) + F(c)
    return {k: v for k, v in out.items() if v != 0}


def add(p, q, s=1):
    out = dict(p)
    for k, v in q.items():
        out[k] = out.get(k, F(0)) + s * v
    return {k: v for k, v in out.items() if v != 0}


def mul(p, q):
    out = {}
    for k1, v1 in p.items():
        for k2, v2 in q.items():
            k = tuple(a + b for a, b in zip(k1, k2))
            out[k] = out.get(k, F(0)) + v1 * v2
    return {k: v for k, v in out.items() if v != 0}


def scal(p, c):
    return {k: v * c for k, v in p.items() if v * c != 0}


def div_mono(p, m):
    (mk, mv), = m.items()
    out = {}
    for k, v in p.items():
        e = tuple(a - b for a, b in zip(k, mk))
        assert min(e) >= 0, "나눗셈 결과가 다항식이 아님"
        out[e] = v / mv
    return out


def ev(p, vals):
    return sum(v * prod(F(x) ** e for x, e in zip(vals, k)) for k, v in p.items())


def prod(it):
    out = F(1)
    for x in it:
        out *= x
    return out


def body(k, vs):
    return "".join(v + ("^%d" % e if e > 1 else "") for v, e in zip(vs, k) if e > 0)


def pstr(p, vs=("x", "y")):
    if not p:
        return "0"
    keys = sorted(p, key=lambda k: (-sum(k), [-e for e in k]))
    out = ""
    for i, k in enumerate(keys):
        c = p[k]
        b = body(k, vs)
        cs = "" if (abs(c) == 1 and b) else fs(abs(c))
        if i == 0:
            out += (M if c < 0 else "") + cs + b
        else:
            out += (" " + M + " " if c < 0 else " + ") + cs + b
    return out


def mstr(c, k, vs=("x", "y"), paren=True):
    s = pstr({k: F(c)}, vs)
    return "(" + s + ")" if paren and F(c) < 0 else s


# ---------------- 선택형
def q1(r):
    while True:
        forms = r.sample(range(7), 5)
        want_true = r.random() < 0.5          # True: "옳은 것은?" (참 1개)
        odd = r.randrange(5)
        st = []
        okk = True
        for i, f in enumerate(forms):
            truth = (i == odd) if want_true else (i != odd)
            m, n = r.randint(2, 6), r.randint(2, 5)
            if f == 0:
                L, lv = "a^%d × a^%d" % (m, n), F(2) ** (m + n)
                R = "a^%d" % ((m + n) if truth else m * n)
            elif f == 1:
                L, lv = "(a^%d)^%d" % (m, n), F(2) ** (m * n)
                R = "a^%d" % ((m * n) if truth else m + n)
            elif f == 2:
                m = n * r.randint(2, 3)
                if m - n == m // n:
                    okk = False
                L, lv = "a^%d ÷ a^%d" % (m, n), F(2) ** (m - n)
                R = "a^%d" % ((m - n) if truth else m // n)
            elif f == 3:
                n = m + r.randint(1, 3)
                L, lv = "a^%d ÷ a^%d" % (m, n), F(1, 2 ** (n - m))
                d = n - m
                R = ("[[1/a^%d]]" % d if d > 1 else "[[1/a]]") if truth else ("a^%d" % d if d > 1 else "a")
            elif f == 4:
                n = r.randint(2, 4)
                L, lv = "(ab^%d)^%d" % (m, n), F(2) ** n * F(3) ** (m * n)
                R = "a^%db^%d" % (n, m * n) if truth else "a^%db^%d" % (n, m + n)
            elif f == 5:
                k, n = r.choice([2, 3, -2, -3]), r.choice([2, 3])
                L, lv = "(%s%da)^%d" % (M if k < 0 else "", abs(k), n), F(2 * k) ** n
                c = k ** n if truth else (k * n)
                R = "%s%da^%d" % (M if c < 0 else "", abs(c), n)
            else:
                L, lv = "a^%d ÷ a^%d" % (m, m), F(1)
                R = "1" if truth else "0"
            # 오른쪽 식의 값(a = 2, b = 3)으로 참·거짓 검산
            rv = evals(R)
            if (rv == lv) != truth:
                okk = False
            st.append("%s = %s" % (L, R))
        if okk and len(set(st)) == 5:
            break
    ch, a = mc(r, odd, [i for i in range(5) if i != odd], fmt=lambda k: st[k])
    return dict(type="mc", prompt="다음 중 옳은 것은?" if want_true else "다음 중 옳지 않은 것은?", choices=ch, answer=a,
                why="지수법칙: a^m × a^n = a^(m+n), (a^m)^n = a^(mn), a^m ÷ a^n = a^(m−n) (m > n). %s 것: %s." % ("옳은" if want_true else "옳지 않은", st[odd]),
                topic="지수법칙", level="하")


def evals(R):
    """보기 오른쪽 식을 a = 2, b = 3 으로 계산 (검산 전용, 간단한 꼴만)"""
    s = R.replace(M, "-")
    if s.startswith("[[1/"):
        inner = s[4:-2]
        return 1 / evals(inner)
    import re
    m = re.fullmatch(r"(-?\d*)((?:[ab](?:\^\d+)?)*)", s)
    assert m, R
    c = m.group(1)
    cv = F(int(c)) if c not in ("", "-") else F(-1 if c == "-" else 1)
    for v, e in re.findall(r"([ab])(?:\^(\d+))?", m.group(2)):
        cv *= F(2 if v == "a" else 3) ** int(e or 1)
    return cv


def q2(r):
    kind = r.choice(["pow", "sum", "sum", "prod"])
    if kind == "pow":
        m, x, n = r.randint(2, 4), r.randint(2, 5), r.randint(1, 6)
        T = m * x + n
        prompt = "(a^%d)^x × a^%d = a^%d일 때, 자연수 x의 값은?" % (m, n, T)
        ans = x
        assert [t for t in range(1, 30) if m * t + n == T] == [x]
        wrong = [T - n - m, (T - n) // m + 1 if (T - n) // m + 1 != x else x + 2, T - m - n, (T + n) // m, T // m]
        why = "(a^%d)^x × a^%d = a^(%dx + %d)이므로 %dx + %d = %d, x = %d." % (m, n, m, n, m, n, T, x)
    elif kind == "sum":
        b = r.choice([2, 3, 4, 5]); n = r.randint(3, 9)
        terms = " + ".join(["%d^%d" % (b, n)] * b)
        ans = n + 1
        assert F(b) ** n * b == F(b) ** ans
        prompt = "%s = %d^x일 때, 자연수 x의 값은?" % (terms, b)
        wrong = [n * b, n, n + b, n ** 2 if n ** 2 < 100 else n + 3, n + 2]
        why = "%d^%d이 %d개이므로 %d × %d^%d = %d^%d. x = %d." % (b, n, b, b, b, n, b, n + 1, n + 1)
    else:
        b = r.choice([2, 3, 5]); n = r.randint(2, 6); k = r.choice([3, 4])
        terms = " × ".join(["%d^%d" % (b, n)] * k)
        ans = n * k
        prompt = "%s = %d^x일 때, 자연수 x의 값은?" % (terms, b)
        wrong = [n + k, n ** k if n ** k < 100 else n * k + 1, n + 1, n * k - 1, n * (k + 1)]
        why = "같은 수를 곱하면 지수끼리 더한다: %d × %d = %d." % (n, k, ans)
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a, why=why, topic="지수법칙의 활용", level="하")


def q3(r):
    while True:
        c1 = r.choice([2, 3, -2, -1, -3]); p = r.choice([2, 3])
        e1 = (r.randint(1, 3), r.randint(1, 2))
        c2 = r.choice([2, 3, 4, 6, -2, -4, 5]); e2 = (r.randint(0, 3), r.randint(1, 3))
        c3 = r.choice([2, 3, 4, 6, 8, 12, -2, -3, -6]); e3 = (r.randint(1, 4), r.randint(1, 3))
        coef = F(c1) ** p * c2 / c3
        ex = tuple(a * p + b - c for a, b, c in zip(e1, e2, e3))
        if coef.denominator == 1 and min(ex) >= 0 and sum(ex) > 0 and abs(coef) < 200 and abs(coef) != 1:
            break
    A = mstr(c1, e1)
    prompt = "(%s)^%d × %s ÷ %s{을} 간단히 하면?" % (pstr(P((c1,) + e1)), p, mstr(c2, e2), mstr(c3, e3))
    ans = pstr({ex: coef})
    w = [pstr({ex: -coef}),
         pstr({ex: F(c1 * p) * c2 / c3}) if F(c1 * p) * c2 / c3 != coef else pstr({ex: coef * 2}),
         pstr({tuple(a + p + b - c for a, b, c in zip(e1, e2, e3)): coef}) if min(a + p + b - c for a, b, c in zip(e1, e2, e3)) >= 0 else pstr({ex: coef / 2}),
         pstr({tuple(a * p + b + c for a, b, c in zip(e1, e2, e3)): F(c1) ** p * c2 * c3}),
         pstr({ex: abs(coef) if coef < 0 else coef + 1}), pstr({tuple(e + 1 for e in ex): coef}),
         pstr({(ex[0] + 1, ex[1]): coef}), pstr({(ex[0], ex[1] + 1): -coef}), pstr({ex: coef * 2}), pstr({(ex[0] + 1, ex[1]): -coef}),
         pstr({(ex[0], ex[1] + 1): coef}), pstr({ex: coef * 3})]
    ch, a = mcs(r, ans, w)
    # 검산: x = 2, y = 3 대입
    lhs = (F(c1) * F(2) ** e1[0] * F(3) ** e1[1]) ** p * (c2 * F(2) ** e2[0] * F(3) ** e2[1]) / (c3 * F(2) ** e3[0] * F(3) ** e3[1])
    assert lhs == ev({ex: coef}, (2, 3))
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="거듭제곱을 먼저 계산하고 나눗셈은 역수의 곱으로 바꾼다. 계수 %s, 문자 %s → %s." % (plain(coef), body(ex, "xy"), ans), topic="단항식의 곱셈과 나눗셈", level="하")


def q4(r):
    while True:
        p, q = r.choice([1, 2, 3]), r.choice([1, 2, 3])
        A = P((r.choice([1, 2, 3, 4, -1]), 1, 0), (r.choice([-1, -2, -3, 2, 3]), 0, 1), (r.randint(-5, 5), 0, 0))
        B = P((r.choice([1, 2, 3, -1, -2]), 1, 0), (r.choice([-1, -2, -3, 2, 1]), 0, 1), (r.randint(-5, 5), 0, 0))
        R = add(scal(A, p), scal(B, q), -1)
        if len(A) == 3 and len(B) == 3 and (1, 0) in R and (0, 1) in R:
            break
    m, n = R[(1, 0)], R[(0, 1)]
    ans = m + n
    # 실수: 뒤 괄호의 첫째 항에만 −를 곱함
    W1 = add(scal(A, p), {k: (-v if k == (1, 0) else v) * q for k, v in B.items()})
    W2 = add(scal(A, p), scal(B, q))
    W3 = add(scal(A, p), scal(B, 1), -1)
    wrong = [W1.get((1, 0), 0) + W1.get((0, 1), 0), W2.get((1, 0), 0) + W2.get((0, 1), 0), W3.get((1, 0), 0) + W3.get((0, 1), 0), m - n, ans + 1]
    ch, a = mc(r, int(ans), [int(w) for w in wrong])
    ps = lambda c: "" if c == 1 else str(c)
    prompt = "%s(%s) − %s(%s){을} 간단히 하였을 때, x의 계수를 m, y의 계수를 n이라 하자. m + n의 값은?" % (ps(p), pstr(A), ps(q), pstr(B))
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="괄호를 풀면 %s. m = %s, n = %s이므로 m + n = %s." % (pstr(R), plain(m), plain(n), plain(ans)), topic="다항식의 덧셈과 뺄셈", level="하")


def q5(r):
    while True:
        d1, d2 = r.sample([2, 3, 4, 6], 2)
        A = P((r.choice([1, 2, 3, 5, -1]), 2), (r.choice([-1, -2, -3, 1, 4]), 1), (r.randint(-5, 5), 0))
        B = P((r.choice([1, 2, 3, -1, -2]), 2), (r.choice([-1, -2, 1, 3, 5]), 1), (r.randint(-5, 5), 0))
        R = add(scal(A, F(1, d1)), scal(B, F(1, d2)), -1)
        gA = gcd(gcd(*[abs(int(v)) for v in A.values()]), d1) if len(A) == 3 else 0
        gB = gcd(gcd(*[abs(int(v)) for v in B.values()]), d2) if len(B) == 3 else 0
        if len(A) == 3 and len(B) == 3 and gA == 1 and gB == 1 and (2,) in R and (0,) in R:
            break
    ans = R.get((2,), F(0)) + R.get((0,), F(0))
    W1 = add(scal(A, F(1, d1)), {k: (-v if k == (2,) else v) / d2 for k, v in B.items()})
    W2 = add(scal(A, F(1, d1)), scal(B, F(1, d2)))
    W3 = add(A, B, -1)
    wrong = [W.get((2,), F(0)) + W.get((0,), F(0)) for W in (W1, W2, W3)] + [R.get((2,), F(0)) - R.get((0,), F(0)), R.get((2,), F(0)) + R.get((1,), F(0))]
    ch, a = mc(r, ans, wrong)
    vs = ("x",)
    prompt = "[[%s/%d]] − [[%s/%d]]{을} 간단히 하였을 때, x^2의 계수와 상수항의 합은?" % (pstr(A, vs), d1, pstr(B, vs), d2)
    assert ev(R, (5,)) == ev(A, (5,)) / d1 - ev(B, (5,)) / d2
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="분모를 %d{로} 통분하여 계산하면 (%s)/%d. x^2의 계수 %s, 상수항 %s이므로 합은 %s." % (
                    d1 * d2 // gcd(d1, d2), pstr(scal(R, d1 * d2 // gcd(d1, d2)), vs), d1 * d2 // gcd(d1, d2), plain(R[(2,)]), plain(R[(0,)]), plain(ans)),
                topic="이차식의 덧셈과 뺄셈", level="중")


def q6(r):
    while True:
        C = r.choice([2, 3, 4, -2, -3])
        a1, b1 = r.choice([1, 2, 3, -1, -2]) * C, r.choice([1, 2, -1, -3, 3]) * C
        D, E = r.choice([2, 3, -2, 1]), r.choice([1, 2, 3, -1, -2])
        R = add(div_mono(P((a1, 2, 1), (b1, 1, 2)), P((C, 1, 1))), scal(P((1, 1, 0), (-E, 0, 1)), D), -1)
        if len(R) == 2:
            break
    tail = ("− " if D > 0 else "+ ") + ("" if abs(D) == 1 else str(abs(D))) + "(" + pstr(P((1, 1, 0), (-E, 0, 1))) + ")"
    prompt = "(%s) ÷ %s %s{을} 간단히 하면?" % (pstr(P((a1, 2, 1), (b1, 1, 2))), mstr(C, (1, 1)), tail)
    Q = div_mono(P((a1, 2, 1), (b1, 1, 2)), P((C, 1, 1)))
    T = scal(P((1, 1, 0), (-E, 0, 1)), D)
    wr = [add(Q, T), add(scal(Q, -1), T, -1), add(Q, {k: (v if k == (0, 1) else -v) for k, v in T.items()}),
          add(div_mono(P((a1, 2, 1), (b1 * C, 1, 2)), P((C, 1, 1))), T, -1), add(R, P((1, 1, 0))), add(R, P((-1, 0, 1)))]
    ch, a = mcs(r, pstr(R), [pstr(w) for w in wr])
    # 검산: 대입
    for xv, yv in ((2, 3), (-1, 5)):
        assert ev(P((a1, 2, 1), (b1, 1, 2)), (xv, yv)) / (C * xv * yv) - D * (xv - E * yv) == ev(R, (xv, yv))
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="나눗셈은 각 항을 %s로 나누고, 분배법칙으로 괄호를 푼다: %s." % (pstr(P((C, 1, 1))), pstr(R)), topic="(다항식) ÷ (단항식), (단항식) × (다항식)", level="중")


def q7(r):
    while True:
        xv, yv = r.choice([2, -2, 3, -1, 1, -3]), r.choice([2, -2, 3, -1, -3, 1])
        if abs(xv) == 1 and abs(yv) == 1:
            continue
        a, b, c = r.choice([2, 3, 4, -2]), r.choice([1, 2, 3, -1]), r.choice([1, 2, -1, 3])
        d = r.choice([1, 2, 3])
        # a x(x − b y) − c y(d x − y) 꼴
        R = add(mul(P((a, 1, 0)), P((1, 1, 0), (-b, 0, 1))), mul(P((c, 0, 1)), P((d, 1, 0), (-1, 0, 1))), -1)
        val = ev(R, (xv, yv))
        if val.denominator == 1 and abs(val) < 150:
            break
    direct = a * xv * (xv - b * yv) - c * yv * (d * xv - yv)
    assert direct == val
    ps = lambda k: (M if k < 0 else "") + ("" if abs(k) == 1 else str(abs(k)))
    expr = "%sx(x %s %sy) %s %sy(%sx %s y)" % (ps(a), "−" if b > 0 else "+", "" if abs(b) == 1 else abs(b), "−" if c > 0 else "+", "" if abs(c) == 1 else abs(c), "" if d == 1 else d, "−")
    wrong = [val + 2 * c * yv * yv, -val, ev(add(mul(P((a, 1, 0)), P((1, 1, 0), (-b, 0, 1))), mul(P((c, 0, 1)), P((d, 1, 0), (-1, 0, 1)))), (xv, yv)),
             val + 1, val - 2, ev(R, (yv, xv))]
    ch, a2 = mc(r, int(val), [int(w) for w in wrong])
    prompt = "x = %d, y = %d일 때, %s의 값은?" % (xv, yv, expr)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a2,
                why="식을 먼저 간단히 하면 %s. x = %d, y = %d{을} 대입하면 %d." % (pstr(R), xv, yv, val), topic="식의 값", level="중")


def q8(r):
    while True:
        quad = r.random() < 0.5
        if quad:
            A = P((r.choice([1, 2, 3, -1, -2]), 2), (r.choice([-1, -2, -3, 2, 4]), 1), (r.randint(-6, 6), 0)); vs = ("x",)
            B = P((r.choice([1, 2, 3, -1, 4]), 2), (r.choice([-1, -2, 1, 3, 5]), 1), (r.randint(-6, 6), 0))
        else:
            A = P((r.choice([1, 2, 3, -1, -2]), 1, 0), (r.choice([-1, -2, -3, 2, 4]), 0, 1), (r.randint(-6, 6), 0, 0)); vs = ("x", "y")
            B = P((r.choice([1, 2, 3, -1, 4]), 1, 0), (r.choice([-1, -2, 1, 3, 5]), 0, 1), (r.randint(-6, 6), 0, 0))
        R = add(B, scal(A, 2))
        if len(A) == 3 and len(B) >= 2 and len(R) == 3:
            break
    wr = [add(B, A), add(B, A, -1), add(B, scal(A, 2), -1), B, add(R, scal(A, 1))]
    ch, a = mcs(r, pstr(R, vs), [pstr(w, vs) for w in wr])
    prompt = "어떤 다항식에 %s{을} 더해야 할 것을 잘못하여 뺐더니 %s{이} 되었다. 바르게 계산한 식은?" % (pstr(A, vs), pstr(B, vs))
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="어떤 다항식 = (%s) + (%s) = %s. 바르게 계산하면 %s." % (pstr(B, vs), pstr(A, vs), pstr(add(B, A), vs), pstr(R, vs)), topic="바르게 계산한 식", level="중")


def q9(r):
    while True:
        b = r.choice([2, 3]); k = r.choice([1, 2, -1]); m = r.choice([2, 3]); j = r.choice([0, 1, 2, -1])
        if j == k:
            continue
        coef = F(b) ** (m * (j - k))
        if coef.numerator < 100 and coef.denominator < 100:
            break
    # 목표: (b^m)^(x + j) = coef × A^m, A = b^(x+k)
    def show(c, p):
        c = F(c)
        if c.denominator == 1:
            return ("%dA^%d" % (c.numerator, p)) if c != 1 else "A^%d" % p
        return "[[%sA^%d/%d]]" % ("" if c.numerator == 1 else str(c.numerator), p, c.denominator)
    for x in range(1, 5):
        A = F(b) ** (x + k)
        assert F(b ** m) ** (x + j) == coef * A ** m
    ans = show(coef, m)
    wr = [show(coef * b, m), show(1 / coef if coef != 1 else F(b), m), show(F(b) ** (j - k), m), show(coef, m + 1), show(coef * b ** m, m), show(coef / b, m)]
    ch, a = mcs(r, ans, wr)
    ex = lambda t: "x" if t == 0 else "x + %d" % t if t > 0 else "x − %d" % (-t)
    prompt = "A = %d^(%s)일 때, %d^(%s){을} A를 사용하여 나타내면?" % (b, ex(k), b ** m, ex(j))
    prompt = prompt.replace("^(x)", "^x")
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why=("A = %d^(%s)에서 %d^x = %s. %d^(%s) = (%d^x)^%d%s이므로 %d^x 자리에 넣어 정리하면 %s." % (
                    b, ex(k), b, ("A" if k == 0 else "A/%d" % (b ** k) if k > 0 else "%dA" % (b ** -k)), b ** m, ex(j), b, m,
                    ("" if j == 0 else " × %d" % (b ** (m * j)) if j > 0 else " ÷ %d" % (b ** (-m * j))), b, ans.replace("[[", "(").replace("]]", ")"))).replace("^(x)", "^x"),
                topic="지수법칙과 식의 대입", level="중상")


def q10(r):
    kind = r.choice(["AB", "AB", "y"])
    if kind == "AB":
        while True:
            A = P((r.choice([1, 2, 3, -1]), 1, 0), (r.choice([-1, -2, 1, 3]), 0, 1))
            B = P((r.choice([1, 2, -1, -3]), 1, 0), (r.choice([1, 2, 3, -2]), 0, 1))
            p, q, s = r.choice([3, 4, 5, 2]), r.choice([1, 2, 3]), r.choice([1, 2, 3])
            # p A − q (A − s B)
            R = add(scal(A, p), scal(add(A, scal(B, s), -1), q), -1)
            if len(R) == 2 and p != q:
                break
        expr = "%dA − %s(A − %sB)" % (p, "" if q == 1 else q, "" if s == 1 else s)
        wr = [add(scal(A, p), scal(add(A, scal(B, s)), q), -1), add(scal(A, p - q), scal(B, s)), add(scal(A, p + q), scal(B, q * s), -1),
              add(scal(A, p - q), scal(B, q * s), -1), add(R, P((1, 1, 0))), add(R, P((-1, 0, 1))), add(scal(A, p), scal(B, q * s)),
              add(R, P((1, 0, 1))), add(R, P((-1, 1, 0)))]
        prompt = "A = %s, B = %s일 때, %s{을} x, y의 식으로 나타내면?" % (pstr(A), pstr(B), expr)
        why = "먼저 A, B에 대하여 정리하면 %s, 대입하면 %s." % (pstr(P((p - q, 1, 0), (q * s, 0, 1)), ("A", "B")), pstr(R))
    else:
        while True:
            m, c = r.choice([2, 3, -2, 4]), r.choice([-3, -1, 2, 5, -4])
            a, b, d = r.choice([3, 2, 5, -1]), r.choice([2, -3, 1, 4]), r.randint(-5, 5)
            Y = P((m, 1), (c, 0))
            R = add(add(P((a, 1)), scal(Y, -b)), P((d, 0)))
            if len(R) == 2 and d != 0:
                break
        ps = lambda k: (M if k < 0 else "") + ("" if abs(k) == 1 else str(abs(k)))
        expr = "%sx %s %sy %s %d" % (ps(a), "−" if b > 0 else "+", "" if abs(b) == 1 else abs(b), "+" if d >= 0 else "−", abs(d))
        prompt = "y = %s일 때, %s{을} x의 식으로 나타내면?" % (pstr(Y, ("x",)), expr)
        wr = [add(add(P((a, 1)), scal(Y, b)), P((d, 0))), add(add(P((a, 1)), {(1,): -b * m, (0,): b * c}), P((d, 0))),
              add(add(P((a, 1)), scal(Y, -1)), P((d, 0))), add(R, P((1, 0))), add(R, P((-1, 1))), add(R, P((2, 0))), add(R, P((1, 1)))]
        R = R; vs = ("x",)
        ch, an = mcs(r, pstr(R, vs), [pstr(w, vs) for w in wr])
        for xv in (1, 2, 7):
            assert a * xv - b * ev(Y, (xv,)) + d == ev(R, (xv,))
        return dict(type="mc", prompt=prompt, choices=ch, answer=an, why="y 대신 (%s){을} 넣고 괄호를 푼다: %s." % (pstr(Y, vs), pstr(R, vs)), topic="식의 대입", level="중상")
    ch, an = mcs(r, pstr(R), [pstr(w) for w in wr])
    for xv, yv in ((1, 2), (3, -5)):
        Av, Bv = ev(A, (xv, yv)), ev(B, (xv, yv))
        assert p * Av - q * (Av - s * Bv) == ev(R, (xv, yv))
    return dict(type="mc", prompt=prompt.replace("1A", "A"), choices=ch, answer=an, why=why, topic="식의 대입", level="중상")


def q11(r):
    while True:
        L, W = (r.choice([2, 3, 4]), 1, 0), (r.choice([1, 2, 3]), 0, 1)       # 가로 L a, 세로 W b
        H = P((r.choice([1, 2, 3]), 1, 0), (r.choice([1, 2, 3, 4]), 0, 1))
        if L[0] != W[0] or True:
            break
    Lp, Wp = P(L), P(W)
    V = mul(mul(Lp, Wp), H)
    S = scal(add(add(mul(Lp, Wp), mul(Lp, H)), mul(Wp, H)), 2)
    lat = scal(add(mul(Lp, H), mul(Wp, H)), 2)
    wr = [scal(S, F(1, 2)), lat, add(S, mul(Lp, Wp), -1), add(mul(Lp, Wp), lat), add(S, mul(Lp, Wp)),
          add(S, scal(mul(Lp, Wp), 2)), add(lat, scal(mul(Lp, Wp), 3)), scal(S, 2)]
    vs = ("a", "b")
    ch, a = mcs(r, pstr(S, vs), [pstr(w, vs) for w in wr])
    assert div_mono(V, mul(Lp, Wp)) == H
    prompt = "밑면의 가로의 길이가 %s, 세로의 길이가 %s인 직육면체의 부피가 %s일 때, 이 직육면체의 겉넓이는?" % (pstr(Lp, vs), pstr(Wp, vs), pstr(V, vs))
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="높이 = (%s) ÷ %s = %s. 겉넓이 = 2(밑넓이 + 옆면 두 쌍) = %s." % (pstr(V, vs), pstr(mul(Lp, Wp), vs), pstr(H, vs), pstr(S, vs)), topic="도형에서 식의 계산", level="상")


def q12(r):
    while True:
        b = r.choice([2, 3, 2, 5])
        offs = sorted(r.sample([0, 1, 2, 3], r.choice([2, 3])), reverse=True)
        signs = [1] + [r.choice([1, -1]) for _ in offs[1:]]
        x = r.randint(1, 6 if b < 5 else 3)
        N = sum(s * b ** (x + o) for s, o in zip(signs, offs))
        sols = [t for t in range(0, 30) if sum(s * b ** (t + o) for s, o in zip(signs, offs)) == N]
        if N > 0 and sols == [x] and N < 5000:
            break
    def term(o):
        return "%d^x" % b if o == 0 else "%d^(x + %d)" % (b, o)
    expr = term(offs[0]) + "".join((" + " if s > 0 else " − ") + term(o) for s, o in zip(signs[1:], offs[1:]))
    k = sum(s * b ** o for s, o in zip(signs, offs))
    assert k * b ** x == N
    ch, a = mc(r, x, [x + 1, x - 1, x + 2, offs[0] + x, N // k], lo=0)
    return dict(type="mc", prompt="%s = %d일 때, 자연수 x의 값은?" % (expr, N), choices=ch, answer=a,
                why="%d^x로 묶으면 %d × %d^x = %d, %d^x = %d이므로 x = %d." % (b, k, b, N, b, N // k, x), topic="지수법칙을 이용한 방정식", level="상")


# ---------------- 서답·서술
def s13(r):
    k = r.choice([2, 3, -2, -3]); a = r.randint(2, 5); b = r.choice([2, 3, 4] if abs(k) == 2 else [2, 3]); m = r.randint(1, 4)
    K, Px, c = k ** b, a * b, m * b
    sols = [(aa, bb) for aa in range(1, 20) for bb in range(1, 10) if k ** bb == K and aa * bb == Px]
    assert sols == [(a, b)]
    ks = (M if k < 0 else "") + str(abs(k))
    prompt = "(%sx^ay^%d)^b = %s%dx^%dy^c일 때, 자연수 a, b, c에 대하여 a + b + c의 값을 구하시오." % (ks, m, M if K < 0 else "", abs(K), Px, )
    prompt = prompt.replace("y^1)", "y)")
    ans = a + b + c
    return dict(type="short", prompt=prompt, answer=str(ans), accept=[str(ans)],
                why="%s^b = %d에서 b = %d, ab = %d에서 a = %d, c = %d × %d = %d. 합 %d." % (ks if k > 0 else "(" + ks + ")", K, b, Px, a, m, b, c, ans), topic="지수법칙", level="중")


def s14(r):
    while True:
        A = (r.choice([2, 3, -2, -3, 4]), r.randint(1, 2), r.randint(0, 2))
        B = P((r.choice([2, 4, -6, 3, -1, 8]), r.randint(1, 3), r.randint(0, 2)), (r.choice([-2, 1, 5, -3, 6]), r.randint(0, 2), r.randint(1, 3)))
        if len(B) == 2 and sum(A[1:]) > 0:
            break
    Ap = P(A)
    X = mul(B, Ap)
    R = mul(X, Ap)
    for xv, yv in ((2, 3), (-1, 2)):
        assert ev(div_mono(X, Ap), (xv, yv)) == ev(B, (xv, yv))
    prompt = "어떤 다항식에 %s{을} 곱해야 할 것을 잘못하여 나누었더니 %s{이} 되었다. 바르게 계산한 식을 구하시오. (풀이 과정을 쓰시오.)" % (mstr(A[0], A[1:]), pstr(B))
    model = "어떤 다항식을 X라 하면 X ÷ %s = %s이므로 X = (%s) × %s = %s. 바르게 계산하면 (%s) × %s = %s." % (
        mstr(A[0], A[1:]), pstr(B), pstr(B), mstr(A[0], A[1:]), pstr(X), pstr(X), mstr(A[0], A[1:]), pstr(R))
    return dict(type="essay", prompt=prompt, answer=pstr(R), h=44, model=model,
                keyPoints=["어떤 다항식 %s" % pstr(X), "바르게 계산한 식 %s" % pstr(R)],
                rubric=[{"text": "어떤 다항식을 X로 놓고 X ÷ %s = %s (또는 X = (%s) × %s) 식을 세움" % (mstr(A[0], A[1:]), pstr(B), pstr(B), mstr(A[0], A[1:])), "points": 2},
                        {"text": "어떤 다항식 %s{을} 구함" % pstr(X), "points": 3},
                        {"text": "바르게 계산한 식 %s" % pstr(R), "points": 3}],
                topic="바르게 계산한 식", level="중상")


def rect_svg(w, e, m, n, labels):
    """A(왼쪽 위) B(왼쪽 아래) C(오른쪽 아래) D(오른쪽 위). BE = e, EC = w − e (가로), CF = m, FD = n (세로). 단위 길이 = a = b = 1."""
    W, H = w, m + n
    s = min(200 / W, 120 / H)
    ox, oy = 18, 14
    X = lambda u: ox + u * s
    Y = lambda v: oy + (H - v) * s
    A, B, C, D = (0, H), (0, 0), (W, 0), (W, H)
    E, Fp = (e, 0), (W, m)
    pts = lambda *ps: " ".join("%.1f,%.1f" % (X(p[0]), Y(p[1])) for p in ps)
    t = ['<polygon points="%s" fill="#d9d9d9" stroke="#000" stroke-width="1"/>' % pts(A, E, Fp),
         '<polygon points="%s" fill="none" stroke="#000" stroke-width="1"/>' % pts(A, B, C, D)]
    lab = [("A", A, -11, -3), ("B", B, -11, 11), ("C", C, 3, 11), ("D", D, 3, -3), ("E", E, -3, 12), ("F", Fp, 4, 4)]
    for name, p, dx, dy in lab:
        t.append('<text x="%.1f" y="%.1f" font-size="11">%s</text>' % (X(p[0]) + dx, Y(p[1]) + dy, name))
    be, ec, cf, fd = labels
    t.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle">%s</text>' % ((X(0) + X(e)) / 2, Y(0) + 24, be))
    t.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle">%s</text>' % ((X(e) + X(W)) / 2, Y(0) + 24, ec))
    t.append('<text x="%.1f" y="%.1f" font-size="11">%s</text>' % (X(W) + 6, (Y(0) + Y(m)) / 2 + 4, cf))
    t.append('<text x="%.1f" y="%.1f" font-size="11">%s</text>' % (X(W) + 6, (Y(m) + Y(H)) / 2 + 4, fd))
    wpx, hpx = X(W) + 40, Y(0) + 30
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (wpx, hpx, wpx, hpx, "".join(t))


def s15(r):
    vs = ("a", "b")
    while True:
        w = r.randint(3, 6); e = r.randint(1, w - 1); m = r.randint(1, 4); n = r.randint(1, 3)
        Wp = P((w, 1, 0)); BE = P((e, 1, 0)); EC = P((w - e, 1, 0)); CF = P((m, 0, 1)); FD = P((n, 1, 0))
        H = add(CF, FD)
        rect = mul(Wp, H)
        t1, t2, t3 = scal(mul(H, BE), F(1, 2)), scal(mul(EC, CF), F(1, 2)), scal(mul(FD, Wp), F(1, 2))
        S = add(add(add(rect, t1, -1), t2, -1), t3, -1)
        if all(v.denominator == 1 for v in S.values()) and all(v.denominator == 1 for t in (t1, t2, t3) for v in t.values()) and len(S) == 2 and all(v > 0 for v in S.values()):
            break
    av, bv = r.randint(2, 5), r.randint(2, 6)
    val = ev(S, (av, bv))
    # 좌표로 한 번 더: 신발끈 공식
    A_, E_, F_ = (0, n * av + m * bv), (e * av, 0), (w * av, m * bv)
    shoe = abs(A_[0] * (E_[1] - F_[1]) + E_[0] * (F_[1] - A_[1]) + F_[0] * (A_[1] - E_[1])) / F(2)
    assert shoe == val
    fig = rect_svg(w, e, m, n, [pstr(BE, vs), pstr(EC, vs), pstr(CF, vs), pstr(FD, vs)])
    prompt = ("오른쪽 그림과 같은 직사각형 ABCD에서 BE = %s, EC = %s, CF = %s, FD = %s일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 색칠한 삼각형 AEF의 넓이를 a, b를 사용한 식으로 나타내시오.\n(2) a = %d, b = %d일 때, 삼각형 AEF의 넓이를 구하시오.") % (
        pstr(BE, vs), pstr(EC, vs), pstr(CF, vs), pstr(FD, vs), av, bv)
    model = ("(1) 직사각형 ABCD = %s × (%s) = %s. 삼각형 ABE = %s, 삼각형 ECF = %s, 삼각형 FDA = %s. "
             "따라서 삼각형 AEF = %s. (2) a = %d, b = %d{을} 대입하면 %s.") % (
        pstr(Wp, vs), pstr(H, vs), pstr(rect, vs), pstr(t1, vs), pstr(t2, vs), pstr(t3, vs), pstr(S, vs), av, bv, plain(val))
    return dict(type="essay", prompt=prompt, figure=fig, answer="(1) %s (2) %s" % (pstr(S, vs), plain(val)), h=52, model=model,
                keyPoints=["직사각형 %s" % pstr(rect, vs), "세 삼각형 %s, %s, %s" % (pstr(t1, vs), pstr(t2, vs), pstr(t3, vs)), "(1) %s" % pstr(S, vs), "(2) %s" % plain(val)],
                rubric=[{"text": "직사각형 ABCD의 넓이 %s" % pstr(rect, vs), "points": 2},
                        {"text": "세 직각삼각형의 넓이 %s, %s, %s" % (pstr(t1, vs), pstr(t2, vs), pstr(t3, vs)), "points": 3},
                        {"text": "(1) 삼각형 AEF의 넓이 %s" % pstr(S, vs), "points": 3}, {"text": "(2) %s" % plain(val), "points": 2}],
                topic="도형에서 식의 계산", level="상")


def s16(r):
    while True:
        p, q = r.randint(1, 6), r.randint(1, 6)
        k = r.choice([1, 3, 7, 9, 11, 3])
        if p == q:
            continue
        Mv = (2 ** (p - q) if p > q else 5 ** (q - p)) * k
        if Mv % 10 == 0 or Mv > 2000:
            continue
        x = r.randint(3, 9)
        n = len(str(Mv)) + x + min(p, q)
        sols = [t for t in range(1, 40) if len(str(2 ** (t + p) * 5 ** (t + q) * k)) == n]
        if sols == [x]:
            break
    val = 2 ** (x + p) * 5 ** (x + q) * k
    assert val == Mv * 10 ** (x + min(p, q))
    dsum = sum(map(int, str(val)))
    assert dsum == sum(map(int, str(Mv)))
    ks = "" if k == 1 else " × %d" % k
    mn = min(p, q)
    big = "2^%d" % (p - q) if p > q else "5^%d" % (q - p)
    prompt = ("2^(x + %d) × 5^(x + %d)%s{이} %d자리 자연수일 때, 다음 물음에 답하시오. (단, x는 자연수) (풀이 과정을 쓰시오.)\n"
              "(1) 2^(x + %d) × 5^(x + %d)%s{을} a × 10^(n) 꼴로 나타내시오. (단, a는 일의 자리 숫자가 0이 아닌 자연수, n은 x를 사용한 식)\n"
              "(2) x의 값과, 이 수의 각 자리의 숫자의 합을 구하시오.") % (p, q, ks, n, p, q, ks)
    model = ("(1) 2^(x + %d) × 5^(x + %d)%s = %s%s × (2 × 5)^(x + %d) = %d × 10^(x + %d). "
             "(2) %d{은} %d자리 수이므로 전체 자릿수는 %d + x + %d = %d, x = %d. 각 자리의 숫자의 합은 %d의 각 자리 숫자의 합과 같으므로 %d.") % (
        p, q, ks, big, ks, mn, Mv, mn, Mv, len(str(Mv)), len(str(Mv)), mn, n, x, Mv, dsum)
    return dict(type="essay", prompt=prompt, answer="(1) %d × 10^(x+%d) (2) x = %d, 합 %d" % (Mv, mn, x, dsum), h=66, model=model,
                keyPoints=["2와 5를 짝지어 10의 거듭제곱", "%d × 10^(x+%d)" % (Mv, mn), "%d + x + %d = %d" % (len(str(Mv)), mn, n), "x = %d" % x, "숫자의 합 %d" % dsum],
                rubric=[{"text": "2와 5를 짝지어 (2 × 5)^(x + %d)으로 묶음" % mn, "points": 4},
                        {"text": "(1) %d × 10^(x + %d)" % (Mv, mn), "points": 3},
                        {"text": "자릿수에 대한 식 %d + x + %d = %d" % (len(str(Mv)), mn, n), "points": 3},
                        {"text": "x = %d" % x, "points": 2}, {"text": "각 자리의 숫자의 합 %d" % dsum, "points": 2}],
                topic="지수법칙과 자릿수", level="최상")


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


if __name__ == "__main__":
    run(META, [(lambda r, g=g: fin(g(r))) for g in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]])
