#!/usr/bin/env python3
"""공수2-08 명제 (h2-prop, 2026-12-23 '집합과 명제'에서 분리한 새 단원) ③ 응용·심화 학교 시험형 — 선택형 12 + 서답 1 + 서술 3 = 100점, 20회분.
범위: 명제와 조건, 진리집합, 조건의 부정, '모든'·'어떤', 명제의 역과 대우, 충분조건·필요조건, 대우를 이용한 증명·귀류법, 절대부등식(산술평균과 기하평균).
집합 자체(부분집합의 개수, 집합의 연산, 원소의 개수)를 묻는 문항은 h2-set 으로 보냈다(진리집합의 포함 관계는 선수 지식으로 쓴다).
옛 문항(h2logic_lib 의 q5·q6·q7·q8·q10·q11·s14·s16)은 그대로 쓰고, 나머지 8문항은 새로 만들었다.
모든 정답은 코드로 계산하고 격자·전수 조사로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import run, F, fs, plain
from math import isqrt
import h2logic_lib as L
from h2logic_lib import mc, mc_pos, _zpos, sset, num, pf, J, M, G1, G2, holds1, holds2

META = dict(unit="h2-prop", tag="공수2-08", title="명제", grade="공통수학2")


def isprime(x):
    return x > 1 and all(x % d for d in range(2, x))


def eun(n):
    """숫자 뒤 조사 은/는 (영·일·삼·육·칠·팔은 받침이 있다)"""
    return "%s%s" % (n, "은" if str(n)[-1] in "013678" else "는")


def jz(expr, a, b):
    """식 뒤 조사: 받침 있으면 a(이·은·을), 없으면 b(가·는·를). 끝 글자가 숫자면 읽는 소리로, n(엔)은 받침 있음, k(케이)는 없음."""
    c = expr.rstrip()[-1]
    bat = c in "013678" if c.isdigit() else c in "nmlNML"
    return expr + (a if bat else b)


def ndiv(x):
    return sum(1 for d in range(1, x + 1) if x % d == 0)


# ------------------------------------------------------------------ 1. 명제인 것 / 아닌 것
def stmt_pool(r):
    """(문장, 종류) — 종류: True/False = 참/거짓인 명제, None = 명제가 아님(조건이거나 기준이 분명하지 않은 문장)"""
    out = []
    n = r.choice([2, 7, 9, 11, 15, 21, 27, 29, 33, 37, 39, 51, 57])
    out.append(("%s 소수이다." % eun(n), isprime(n)))
    m = r.choice([6, 8, 9, 10, 12, 16, 18])
    d = ndiv(m) + r.choice([0, 0, 1, -1])
    out.append(("%d의 양의 약수는 %d개이다." % (m, d), ndiv(m) == d))
    a, b = r.randint(2, 9), r.randint(2, 9)
    s = a + b + r.choice([0, 0, 1])
    out.append(("%d + %d = %d" % (a, b, s), a + b == s))
    c = r.choice([2, 3, 4, 5, 8, 9, 16])
    out.append(("√{%d}%s 유리수이다." % (c, eun(c)[-1]), isqrt(c) ** 2 == c))
    k, mm = r.choice([(3, 12), (4, 18), (6, 24), (5, 21), (7, 28), (4, 30), (9, 27)])
    out.append(("%s %d의 배수이다." % (eun(mm), k), mm % k == 0))
    u, v = r.sample(range(2, 10), 2)
    out.append(("%d × %d > %d" % (u, v, u + v + 10), u * v > u + v + 10))
    out += r.sample([("정삼각형은 이등변삼각형이다.", True), ("직사각형은 정사각형이다.", False), ("정사각형은 마름모이다.", True),
                     ("평행사변형은 사다리꼴이다.", True), ("모든 소수는 홀수이다.", False), ("6의 배수는 3의 배수이다.", True),
                     ("두 홀수의 합은 홀수이다.", False), ("두 짝수의 곱은 짝수이다.", True)], 3)
    p, q = r.randint(1, 6), r.randint(7, 15)
    non = [("x + %d = %d" % (p, q), None), ("x는 %d의 약수이다." % r.choice([8, 12, 18, 20]), None), ("x^2 − %d > 0" % r.choice([1, 4, 9]), None),
           ("%dx − %d < %d" % (r.choice([2, 3]), p, q), None), ("%s 큰 수이다." % eun(r.choice([100, 1000, 10000])), None), ("수학은 재미있는 과목이다.", None),
           ("x는 %d보다 작은 자연수이다." % q, None), ("0.001은 0에 가까운 수이다.", None), ("꽃은 아름답다.", None), ("x는 짝수이다.", None)]
    return out, non


def p1(r):
    props, non = stmt_pool(r)
    kind = r.choice(["아닌", "명제", "참", "거짓"])
    if kind == "아닌":
        key = r.choice(non)[0]; opts = [t for t, _ in r.sample(props, 4)]
        q = "다음 중 명제가 아닌 것은?"
        why = "명제가 아닌 것은 ‘%s’이다. 참, 거짓을 분명하게 판별할 수 없다(x의 값에 따라 달라지는 조건이거나 기준이 분명하지 않은 문장). 나머지는 참 또는 거짓이 정해지는 명제이다." % key
    elif kind == "명제":
        t, v = r.choice(props); key = t; opts = [x for x, _ in r.sample(non, 4)]
        q = "다음 중 명제인 것은?"
        why = "명제인 것은 ‘%s’이다(%s인 명제). 나머지는 x의 값에 따라 참, 거짓이 달라지거나 기준이 분명하지 않아 명제가 아니다." % (key, "참" if v else "거짓")
    else:
        want = kind == "참"
        good = [t for t, v in props if v is want]
        bad = [t for t, v in props if v is (not want)]
        if not good or len(bad) < 2:
            return p1(r)
        key = r.choice(good)
        nb = min(len(bad), r.choice([2, 3]))
        opts = r.sample(bad, nb) + [x for x, _ in r.sample(non, 4 - nb)]
        r.shuffle(opts)
        q = "다음 중 %s인 명제는?" % kind
        why = "%s인 명제는 ‘%s’이다. 나머지는 %s인 명제이거나 명제가 아니다." % (kind, key, "거짓" if want else "참")
    k = _zpos(r)
    opts.insert(k, key)
    assert len(set(opts)) == 5
    return dict(type="mc", prompt=q, choices=opts, answer=str(k + 1), why=why, topic="명제의 뜻", level="하")


# ------------------------------------------------------------------ 2. 조건·명제의 부정
OPS = {">": lambda a, b: a > b, "≥": lambda a, b: a >= b, "<": lambda a, b: a < b, "≤": lambda a, b: a <= b, "=": lambda a, b: a == b, "≠": lambda a, b: a != b}
NEG = {">": "≤", "≥": "<", "<": "≥", "≤": ">", "=": "≠", "≠": "="}
FLIP = {">": "<", "≥": "≤", "<": ">", "≤": "≥"}


def p2(r):
    a = r.randint(-3, 3)
    b = a + r.randint(2, 5)
    A, B = num(a), num(b)
    kind = r.choice(["구간", "바깥", "또는", "그리고", "모든", "어떤"])
    quant = None
    if kind == "구간":
        o1, o2 = r.choice(["<", "≤"]), r.choice(["<", "≤"])
        orig_t = "%s %s x %s %s" % (A, o1, o2, B)
        orig = lambda x: OPS[o1](a, x) and OPS[o2](x, b)
        opts = [("x %s %s 또는 x %s %s" % (u, A, v, B), None, (lambda x, u=u, v=v: OPS[u](x, a) or OPS[v](x, b))) for u in ("<", "≤") for v in (">", "≥")]
        n1, n2 = NEG[FLIP[o1]], NEG[o2]     # a < x 의 부정은 x ≤ a
        opts.append(("x %s %s 그리고 x %s %s" % (n1, A, n2, B), None, (lambda x: OPS[n1](x, a) and OPS[n2](x, b))))
        why = "‘%s x이고 x %s’의 부정은 ‘x %s %s 또는 x %s %s’이다." % ("%s %s" % (A, o1), "%s %s" % (o2, B), n1, A, n2, B)
    elif kind == "바깥":
        o1, o2 = r.choice(["<", "≤"]), r.choice([">", "≥"])
        orig_t = "x %s %s 또는 x %s %s" % (o1, A, o2, B)
        orig = lambda x: OPS[o1](x, a) or OPS[o2](x, b)
        opts = [("%s %s x %s %s" % (A, u, v, B), None, (lambda x, u=u, v=v: OPS[u](a, x) and OPS[v](x, b))) for u in ("<", "≤") for v in ("<", "≤")]
        opts.append(("x %s %s 또는 x %s %s" % (NEG[o1], A, NEG[o2], B), None, (lambda x: OPS[NEG[o1]](x, a) or OPS[NEG[o2]](x, b))))
        why = "‘또는’의 부정은 ‘그리고’이다: x %s %s 그리고 x %s %s, 즉 %s %s x %s %s." % (NEG[o1], A, NEG[o2], B, A, FLIP[NEG[o1]], NEG[o2], B)
    elif kind in ("또는", "그리고"):
        e1, e2 = ("=", "=") if kind == "또는" else ("≠", "≠")
        j, nj = ("또는", "그리고") if kind == "또는" else ("그리고", "또는")
        comb = {"또는": lambda p, q: p or q, "그리고": lambda p, q: p and q}
        mk = lambda u, v, jj: ("x %s %s %s x %s %s" % (u, A, jj, v, B), None, (lambda x: comb[jj](OPS[u](x, a), OPS[v](x, b))))
        orig_t = "x %s %s %s x %s %s" % (e1, A, j, e2, B)
        orig = lambda x: comb[j](OPS[e1](x, a), OPS[e2](x, b))
        opts = [mk(NEG[e1], NEG[e2], nj), mk(NEG[e1], NEG[e2], j), mk(e1, e2, nj), mk(NEG[e1], e2, nj), mk(e1, NEG[e2], j)]
        why = "‘p %s q’의 부정은 ‘∼p %s ∼q’이다." % (j, nj)
    else:
        quant = kind
        op = r.choice([">", "≥", "<", "≤"])
        c = r.choice([1, 4, 9])
        lhs, lf, rhs = r.choice([("x^2", lambda x: x * x, c), ("|x|", lambda x: abs(x), r.randint(1, 4)), ("x^2 %s %dx" % (r.choice(["+", M]), 2 * r.randint(1, 3)), None, r.randint(-3, 3))])
        if lf is None:
            sgn = 1 if "+" in lhs else -1
            co = int(lhs.split()[-1][:-1])
            lf = lambda x: x * x + sgn * co * x
        other = "어떤" if quant == "모든" else "모든"
        orig_t = "%s 실수 x에 대하여 %s %s %s이다." % (quant, lhs, op, num(rhs))
        orig = lambda x: OPS[op](lf(x), rhs)
        mk = lambda qq, oo: ("%s 실수 x에 대하여 %s %s %s이다." % (qq, lhs, oo, num(rhs)), qq, (lambda x: OPS[oo](lf(x), rhs)))
        opts = [mk(other, NEG[op]), mk(other, FLIP[op]), mk(quant, NEG[op]), mk(quant, FLIP[op]), mk(other, op)]
        why = "‘%s’을 ‘%s’으로 바꾸고, 조건 ‘%s’을 부정하여 ‘%s’으로 바꾼다." % (quant, other, op, NEG[op])

    def correct(o):
        if quant is not None and o[1] == quant:
            return False
        return all(o[2](x) == (not orig(x)) for x in G1)
    good = [o for o in opts if correct(o)]
    assert len(good) == 1 and len({o[0] for o in opts}) == 5, (orig_t, [o[0] for o in opts])
    key = good[0][0]
    texts = [o[0] for o in opts if o[0] != key]
    r.shuffle(texts)
    k = _zpos(r)
    texts.insert(k, key)
    head = "명제 ‘%s’의 부정은?" % orig_t if quant else "실수 x에 대한 조건 ‘%s’의 부정은?" % orig_t
    return dict(type="mc", prompt=head, choices=texts, answer=str(k + 1), why=why + " 답: ‘%s’" % key, topic="조건과 명제의 부정", level="하")


# ------------------------------------------------------------------ 4. 역·대우의 참 거짓
def pq_list(r):
    """(p, q, p⟹q 참?, q⟹p 참?) — 실수 격자 / 자연수 범위로 판정하고, 알고 있는 분류와 맞는지 assert"""
    c = r.choice([1, 2, 3, 4])
    a, b = sorted(r.sample([1, 2, 3, 4, 5, 6], 2))
    P = [("x = %d" % c, "x^2 = %d" % (c * c), lambda x: x == c, lambda x: x * x == c * c, 1, "suff"),
         ("x^2 = %d" % (c * c), "x = %s" % num(-c), lambda x: x * x == c * c, lambda x: x == -c, 1, "nec"),
         ("x > %d" % b, "x > %d" % a, lambda x: x > b, lambda x: x > a, 1, "suff"),
         ("x < %d" % b, "x < %d" % a, lambda x: x < b, lambda x: x < a, 1, "nec"),
         ("|x| < %d" % c, "x < %d" % c, lambda x: abs(x) < c, lambda x: x < c, 1, "suff"),
         ("|x| = %d" % c, "x^2 = %d" % (c * c), lambda x: abs(x) == c, lambda x: x * x == c * c, 1, "both"),
         ("x > %d" % c, "x^2 > %d" % (c * c), lambda x: x > c, lambda x: x * x > c * c, 1, "suff"),
         ("x^2 < %d" % (c * c), "x < %d" % c, lambda x: x * x < c * c, lambda x: x < c, 1, "suff"),
         ("xy = 0", "x = 0", lambda x, y: x * y == 0, lambda x, y: x == 0, 2, "nec"),
         ("x = 0이고 y = 0", "xy = 0", lambda x, y: x == 0 and y == 0, lambda x, y: x * y == 0, 2, "suff"),
         ("x^2 + y^2 = 0", "x = 0이고 y = 0", lambda x, y: x * x + y * y == 0, lambda x, y: x == 0 and y == 0, 2, "both"),
         ("x > 0이고 y > 0", "x + y > 0", lambda x, y: x > 0 and y > 0, lambda x, y: x + y > 0, 2, "suff"),
         ("x > 0이고 y > 0", "x + y > 0이고 xy > 0", lambda x, y: x > 0 and y > 0, lambda x, y: x + y > 0 and x * y > 0, 2, "both"),
         ("x = y", "x^2 = y^2", lambda x, y: x == y, lambda x, y: x * x == y * y, 2, "suff"),
         ("xy > 0", "x > 0", lambda x, y: x * y > 0, lambda x, y: x > 0, 2, "none"),
         ("x + y = 0", "xy = 0", lambda x, y: x + y == 0, lambda x, y: x * y == 0, 2, "none"),
         ("x + y > %d" % (2 * c), "x > %d 또는 y > %d" % (c, c), lambda x, y: x + y > 2 * c, lambda x, y: x > c or y > c, 2, "suff")]
    out = []
    for pt, qt, pfn, qfn, nv, k in P:
        h = holds2 if nv == 2 else holds1
        fwd, back = h(pfn, qfn), h(qfn, pfn)
        assert {(True, True): "both", (True, False): "suff", (False, True): "nec", (False, False): "none"}[(fwd, back)] == k, (pt, qt)
        out.append((pt, qt, fwd, back))
    m, n = r.choice([(2, 4), (2, 6), (3, 6), (3, 9), (4, 8), (3, 12), (4, 12), (5, 10)])   # m | n
    N = range(1, 400)
    for (u, v) in [(m, n), (n, m)]:
        fwd = all(x % v == 0 for x in N if x % u == 0); back = all(x % u == 0 for x in N if x % v == 0)
        assert fwd == (u % v == 0) and back == (v % u == 0)
        out.append(("x가 %d의 배수" % u, "x는 %d의 배수" % v, fwd, back))
        fwd = all(v % x == 0 for x in N if u % x == 0); back = all(u % x == 0 for x in N if v % x == 0)
        assert fwd == (v % u == 0) and back == (u % v == 0)
        out.append(("x가 %d의 약수" % u, "x는 %d의 약수" % v, fwd, back))
    return out


def sentence(pt, qt):
    return "%s이면 %s이다." % (pt, qt)


def p4(r):
    lst = pq_list(r)
    kind = r.choice(["역참", "역참", "역거짓", "대우거짓", "모두참"])
    f = {"역참": lambda x: x[3], "역거짓": lambda x: not x[3], "대우거짓": lambda x: not x[2], "모두참": lambda x: x[2] and x[3]}[kind]
    good = [x for x in lst if f(x)]
    bad = [x for x in lst if not f(x)]
    key = r.choice(good)
    opts = r.sample(bad, 4)
    k = _zpos(r)
    opts.insert(k, key)
    texts = [sentence(o[0], o[1]) for o in opts]
    assert len(set(texts)) == 5 and sum(1 for o in opts if f(o)) == 1
    q = {"역참": "다음 명제 중 그 역이 참인 것은?", "역거짓": "다음 명제 중 그 역이 거짓인 것은?", "대우거짓": "다음 명제 중 그 대우가 거짓인 것은?",
         "모두참": "다음 명제 중 그 역과 대우가 모두 참인 것은?"}[kind]
    ex = {"역참": "역 ‘%s’가 참이다" % sentence(key[1].replace("x는", "x가"), key[0].replace("x가", "x는")),
          "역거짓": "역 ‘%s’가 거짓이다(반례가 있음)" % sentence(key[1].replace("x는", "x가"), key[0].replace("x가", "x는")),
          "대우거짓": "명제 자체가 거짓(반례가 있음)이므로 대우도 거짓이다",
          "모두참": "명제가 참이므로 대우가 참이고, 역 ‘%s’도 참이다" % sentence(key[1].replace("x는", "x가"), key[0].replace("x가", "x는"))}[kind]
    return dict(type="mc", prompt=q + " (단, x, y는 실수이고, 약수와 배수에 대한 명제에서 x는 자연수이다.)", choices=texts, answer=str(k + 1),
                why="정답 ‘%s’ — %s. 대우의 참, 거짓은 원래 명제와 같고, 역은 가정과 결론을 바꾸어 따로 따진다." % (texts[k], ex), topic="명제의 역과 대우", level="중")


# ------------------------------------------------------------------ 8. p → q 가 참이 되는 정수 a 의 개수 (P ⊂ Q)
def p8(r):
    k = r.randint(1, 3)
    r1 = r.randint(-5, 0)
    r2 = r1 + 2 * k + r.randint(1, 5)
    form = r.choice(["p→q", "∼q→∼p", "충분"])
    xs = [F(i, 2) for i in range(-60, 61)]
    okf = lambda a: r1 <= a - k and a + k <= r2
    for a in range(-20, 21):
        assert all(r1 <= x <= r2 for x in xs if abs(x - a) <= k) == okf(a)
    cnt = sum(1 for a in range(-60, 61) if okf(a))
    assert cnt == (r2 - r1) - 2 * k + 1 and cnt >= 2
    ch, an = mc(r, cnt, [cnt + 2, cnt - 1, cnt + 1, r2 - r1 + 1, cnt - 2, r2 - r1 + 2 * k + 1, cnt + 3], lo=0)
    tail = {"p→q": "명제 p → q가 참이 되도록 하는", "∼q→∼p": "명제 ∼q → ∼p가 참이 되도록 하는", "충분": "p가 q이기 위한 충분조건이 되도록 하는"}[form]
    pre = {"p→q": "", "∼q→∼p": "∼q → ∼p가 참이면 그 대우 p → q도 참이다. ", "충분": ""}[form]
    return dict(type="mc", prompt="실수 x에 대한 두 조건 p: |x − a| ≤ %d, q: %s ≤ x ≤ %s에 대하여 %s 정수 a의 개수는?" % (k, num(r1), num(r2), tail),
                choices=ch, answer=an,
                why=pre + "p, q의 진리집합을 P, Q라 하면 P = {x | a − %d ≤ x ≤ a + %d}이고 P ⊂ Q이어야 하므로 %s ≤ a − %d, a + %d ≤ %s, 즉 %s ≤ a ≤ %s. 정수 %d개." % (
                    k, k, num(r1), k, k, num(r2), num(r1 + k), num(r2 - k), cnt),
                topic="명제의 참과 진리집합의 포함 관계", level="중상")


# ------------------------------------------------------------------ 9. 증명의 빈칸 (대우를 이용한 증명·귀류법)
def poly2(c2, c1, c0, v="k"):
    return pf([(c2, v + "^2"), (c1, v), (c0, "")])


def p9(r):
    kind = r.choice(["3", "3", "짝", "홀", "곱", "일차"])
    way = r.choice(["대우", "귀류"])
    a, b = r.randint(1, 5), r.randint(1, 5)
    if kind == "3":
        rep = r.choice(["자연수", "정수"])
        if rep == "자연수":   # n = 3k − 2, 3k − 1 (k 자연수)
            forms = [("3k − 2", lambda k: 3 * k - 2), ("3k − 1", lambda k: 3 * k - 1)]; kd = "k는 자연수"
        else:
            forms = [("3k + 1", lambda k: 3 * k + 1), ("3k + 2", lambda k: 3 * k + 2)]; kd = "k는 0 이상의 정수"
        f = lambda k: (forms[0][1](k) ** 2 - 1) // 3
        g = lambda k: (forms[1][1](k) ** 2 - 1) // 3
        for k in range(0, 30):
            assert forms[0][1](k) ** 2 == 3 * f(k) + 1 and forms[1][1](k) ** 2 == 3 * g(k) + 1
        stmt = "자연수 n에 대하여 n^2이 3의 배수이면 n은 3의 배수이다."
        if way == "대우":
            lines = ["주어진 명제의 대우 ‘n이 3의 배수가 아니면 n^2은 3의 배수가 아니다.’가 참임을 보인다.",
                     "n이 3의 배수가 아니면 n = %s 또는 n = %s (%s)로 나타낼 수 있다." % (forms[0][0], forms[1][0], kd)]
            end = "어느 경우에나 n^2은 3의 배수가 아니다. 대우가 참이므로 주어진 명제도 참이다."
        else:
            lines = ["n^2이 3의 배수일 때 n이 3의 배수가 아니라고 가정하면", "n = %s 또는 n = %s (%s)로 나타낼 수 있다." % (forms[0][0], forms[1][0], kd)]
            end = "어느 경우에나 n^2은 3의 배수가 아니므로 가정에 모순이다. 따라서 n은 3의 배수이다."
        lines += ["n = %s이면 n^2 = 3( (가) ) + 1," % forms[0][0], "n = %s이면 n^2 = 3( (나) ) + 1이므로" % forms[1][0], end]
        ans = f(a) + g(b)
        ask = "(가), (나)에 알맞은 식을 각각 f(k), g(k)라 할 때, f(%d) + g(%d)의 값은?" % (a, b)
        wrong = [f(a) + g(b) + 1, f(b) + g(a), f(a) + f(b), g(a) + g(b), 3 * f(a) + 3 * g(b), ans - 1, ans + 2]
        why = "(가) f(k) = %s, (나) g(k) = %s이므로 f(%d) + g(%d) = %d + %d = %d." % (
            poly2(3, (forms[0][1](1) ** 2 - forms[0][1](0) ** 2 - 9) // 3, (forms[0][1](0) ** 2 - 1) // 3),
            poly2(3, (forms[1][1](1) ** 2 - forms[1][1](0) ** 2 - 9) // 3, (forms[1][1](0) ** 2 - 1) // 3), a, b, f(a), g(b), ans)
        import re as _re
        # 식 검산: 풀이에 적은 다항식에 k 를 넣은 값이 f, g 와 같은지
        c1f = (forms[0][1](1) ** 2 - forms[0][1](0) ** 2 - 9) // 3; c0f = (forms[0][1](0) ** 2 - 1) // 3
        c1g = (forms[1][1](1) ** 2 - forms[1][1](0) ** 2 - 9) // 3; c0g = (forms[1][1](0) ** 2 - 1) // 3
        assert all(3 * k * k + c1f * k + c0f == f(k) and 3 * k * k + c1g * k + c0g == g(k) for k in range(0, 20))
    elif kind in ("짝", "홀"):
        if kind == "짝":   # n^2 짝수 → n 짝수.  부정: n 홀수 n = 2k − 1
            stmt = "자연수 n에 대하여 n^2이 짝수이면 n은 짝수이다."
            form, fn, kd = r.choice([("2k − 1", lambda k: 2 * k - 1, "k는 자연수"), ("2k + 1", lambda k: 2 * k + 1, "k는 0 이상의 정수")])
            f = lambda k: (fn(k) ** 2 - 1) // 2
            c1 = (fn(1) ** 2 - fn(0) ** 2 - 4) // 2
            assert all(fn(k) ** 2 == 2 * f(k) + 1 and f(k) == 2 * k * k + c1 * k for k in range(0, 30))
            ftxt = poly2(2, c1, 0)
            body = "n^2 = 2( (가) ) + 1"
            neg, res = "홀수", "홀수"
        else:
            stmt = "자연수 n에 대하여 n^2이 홀수이면 n은 홀수이다."
            c = r.choice([2, 4, 6])
            stmt = "자연수 n에 대하여 n^2 + %dn이 홀수이면 n은 홀수이다." % c
            form, fn, kd = "2k", (lambda k: 2 * k), "k는 자연수"
            f = lambda k: ((2 * k) ** 2 + c * 2 * k) // 2
            assert all((2 * k) ** 2 + c * 2 * k == 2 * f(k) and f(k) == 2 * k * k + c * k for k in range(0, 30))
            ftxt = poly2(2, c, 0)
            body = "n^2 + %dn = 2( (가) )" % c
            neg, res = "짝수", "짝수"
        tgt = stmt.split("에 대하여 ")[1].split("이 ")[0]
        concl = stmt.split("이면 ")[1].replace("이다.", "")
        if way == "대우":
            lines = ["주어진 명제의 대우 ‘n이 %s이면 %s은 %s이다.’가 참임을 보인다." % (neg, tgt, res),
                     "n이 %s이면 n = %s (%s)로 나타낼 수 있으므로" % (neg, form, kd), body + "이다.",
                     "따라서 %s은 %s이다. 대우가 참이므로 주어진 명제도 참이다." % (tgt, res)]
        else:
            lines = ["%s이 %s일 때 n이 %s라고 가정하면" % (tgt, "짝수" if kind == "짝" else "홀수", neg),
                     "n = %s (%s)로 나타낼 수 있으므로" % (form, kd), body + "이다.",
                     "즉 %s이 %s가 되어 가정에 모순이다. 따라서 %s이다." % (tgt, res, concl)]
        ans = f(a) + f(b) if a != b else f(a) + f(a + 1)
        b2 = b if a != b else a + 1
        ask = "(가)에 알맞은 식을 f(k)라 할 때, f(%d) + f(%d)의 값은?" % (a, b2)
        wrong = [2 * ans, ans + 1, ans - 1, 2 * ans + 1, ans + 2, ans // 2 if ans // 2 != ans - 1 else ans + 3]
        why = "(가) f(k) = %s이므로 f(%d) + f(%d) = %d + %d = %d." % (ftxt, a, b2, f(a), f(b2), ans)
    elif kind == "곱":
        stmt = "두 자연수 m, n에 대하여 mn이 짝수이면 m 또는 n이 짝수이다."
        f = lambda k, l: 2 * k * l - k - l
        assert all((2 * k - 1) * (2 * l - 1) == 2 * f(k, l) + 1 for k in range(1, 15) for l in range(1, 15))
        if way == "대우":
            lines = ["주어진 명제의 대우 ‘m, n이 모두 홀수이면 mn은 홀수이다.’가 참임을 보인다.",
                     "m, n이 모두 홀수이면 m = 2k − 1, n = 2l − 1 (k, l은 자연수)로 나타낼 수 있으므로", "mn = 2( (가) ) + 1이다.",
                     "따라서 mn은 홀수이다. 대우가 참이므로 주어진 명제도 참이다."]
        else:
            lines = ["mn이 짝수일 때 m, n이 모두 홀수라고 가정하면", "m = 2k − 1, n = 2l − 1 (k, l은 자연수)로 나타낼 수 있으므로", "mn = 2( (가) ) + 1이다.",
                     "즉 mn이 홀수가 되어 가정에 모순이다. 따라서 m 또는 n이 짝수이다."]
        a, b = a + 1, b + 1
        ans = f(a, b)
        ask = "(가)에 알맞은 식에 k = %d, l = %d를 대입한 값은?" % (a, b)
        wrong = [2 * a * b, 2 * a * b - a - b + 1, 4 * a * b - 2 * a - 2 * b, a * b, ans - 1, ans + 2, 2 * a * b + a + b]
        why = "(2k − 1)(2l − 1) = 4kl − 2k − 2l + 1 = 2(2kl − k − l) + 1이므로 (가)는 2kl − k − l. k = %d, l = %d일 때 %d." % (a, b, ans)
    else:
        co = r.choice([3, 5, 7])
        cst = r.randint(1, 8)
        even_res = cst % 2 == 0          # n 짝수일 때 co·n + cst 의 홀짝 = cst 의 홀짝
        # 명제: co·n + cst 가 (cst 홀짝의 반대)이면 n 은 홀수.  부정: n = 2k
        hyp = "홀수" if even_res else "짝수"
        res = "짝수" if even_res else "홀수"
        ex = "%dn + %d" % (co, cst)
        stmt = "자연수 n에 대하여 %s %s이면 n은 홀수이다." % (jz(ex, "이", "가"), hyp)
        f = lambda k: co * k + cst // 2
        assert all(co * 2 * k + cst == 2 * f(k) + (cst % 2) for k in range(1, 30))
        body = "%s = 2( (가) )%s" % (ex, "" if even_res else " + 1")
        if way == "대우":
            lines = ["주어진 명제의 대우 ‘n이 짝수이면 %s %s이다.’가 참임을 보인다." % (jz(ex, "은", "는"), res),
                     "n이 짝수이면 n = 2k (k는 자연수)로 나타낼 수 있으므로", body + "이다.", "따라서 %s %s이다. 대우가 참이므로 주어진 명제도 참이다." % (jz(ex, "은", "는"), res)]
        else:
            lines = ["%s %s일 때 n이 짝수라고 가정하면" % (jz(ex, "이", "가"), hyp), "n = 2k (k는 자연수)로 나타낼 수 있으므로", body + "이다.",
                     "즉 %s %s가 되어 가정에 모순이다. 따라서 n은 홀수이다." % (jz(ex, "이", "가"), res)]
        b2 = b if a != b else a + 1
        ans = f(a) + f(b2)
        ask = "(가)에 알맞은 식을 f(k)라 할 때, f(%d) + f(%d)의 값은?" % (a, b2)
        wrong = [ans + 1, ans - 1, 2 * co * (a + b2) + 2 * cst, co * (a + b2) + 2 * cst, co * (a + b2), ans + 2, ans - 2]
        why = "%d × 2k + %d = 2(%s)%s이므로 f(k) = %s. f(%d) + f(%d) = %d + %d = %d." % (
            co, cst, pf([(co, "k"), (cst // 2, "")]), "" if even_res else " + 1", pf([(co, "k"), (cst // 2, "")]), a, b2, f(a), f(b2), ans)
    ch, an = mc(r, ans, wrong, lo=0)
    title = "증명"
    head = "다음은 명제 ‘%s’를 %s 증명하는 과정이다. %s" % (stmt, "대우를 이용하여" if way == "대우" else "귀류법으로", ask)
    return dict(type="mc", prompt=head, box={"title": title, "lines": lines}, choices=ch, answer=an, why=why,
                topic="대우를 이용한 증명" if way == "대우" else "귀류법", level="중상")


# ------------------------------------------------------------------ 11. '모든'·'어떤'과 이차부등식
def p11(r):
    kind = r.choice(["모든참", "어떤거짓", "어떤참", "모든거짓"])
    m = r.choice([5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 17, 18, 20, 22, 24, 27, 30, 33, 35, 40, 45, 50])
    sg = r.choice(["−", "+"])
    quad = "x^2 %s 2kx + %d" % (sg, m)
    s = -1 if sg == "−" else 1
    xs = [F(i, 2) for i in range(-40, 41)]

    def allge(k):      # 모든 실수 x 에 대하여 x^2 ± 2kx + m ≥ 0  ⇔  최솟값 m − k^2 ≥ 0 (x = ∓k 에서 최소)
        return m - k * k >= 0
    for k in range(-9, 10):
        assert all(x * x + s * 2 * k * x + m >= 0 for x in xs) == allge(k)      # k 가 정수이면 꼭짓점 x = ∓k 가 격자에 있다
    if kind in ("모든참", "어떤거짓"):
        ans = sum(1 for k in range(-100, 101) if allge(k))
        assert ans == 2 * isqrt(m) + 1
        stmt = "‘모든 실수 x에 대하여 %s ≥ 0이다.’가 참" % quad if kind == "모든참" else "‘어떤 실수 x에 대하여 %s < 0이다.’가 거짓" % quad
        q = "명제 %s이 되도록 하는 정수 k의 개수는?" % stmt
        wrong = [2 * isqrt(m), isqrt(m), isqrt(m) + 1, 2 * isqrt(m) - 1, 2 * isqrt(m) + 3, 2 * isqrt(m) + 2]
        pre = "" if kind == "모든참" else "주어진 명제가 거짓이면 그 부정 ‘모든 실수 x에 대하여 %s ≥ 0이다.’가 참이다. " % quad
        why = pre + "%s = (x %s k)^2 + %d − k^2의 최솟값 %d − k^2이 0 이상이어야 하므로 k^2 ≤ %d. 정수 k는 %s, …, %d의 %d개." % (quad, sg, m, m, m, num(-isqrt(m)), isqrt(m), ans)
    else:
        ans = min(k for k in range(1, 100) if not allge(k))
        assert ans == isqrt(m) + 1 and isqrt(m) ** 2 != m
        stmt = "‘어떤 실수 x에 대하여 %s < 0이다.’가 참" % quad if kind == "어떤참" else "‘모든 실수 x에 대하여 %s ≥ 0이다.’가 거짓" % quad
        q = "명제 %s이 되도록 하는 자연수 k의 최솟값은?" % stmt
        wrong = [isqrt(m), ans + 1, ans - 2, ans + 2, ans + 3, 1]
        pre = "" if kind == "어떤참" else "주어진 명제가 거짓이면 그 부정 ‘어떤 실수 x에 대하여 %s < 0이다.’가 참이다. " % quad
        why = pre + "%s = (x %s k)^2 + %d − k^2의 최솟값 %d − k^2이 0보다 작아야 하므로 k^2 > %d. 자연수 k의 최솟값은 %d." % (quad, sg, m, m, m, ans)
    if kind in ("어떤참", "모든거짓") and isqrt(m) ** 2 == m:
        return p11(r)
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=q, choices=ch, answer=an, why=why, topic="‘모든’·‘어떤’을 포함한 명제와 그 부정 · 모의고사 변형", level="상")


# ------------------------------------------------------------------ 13. 서답: 반례
def s13(r):
    while True:
        N = r.choice([12, 15, 16, 18, 20, 24])
        U = range(1, N + 1)
        pk = r.choice(["약수", "배수", "소수", "홀수"])
        m = r.choice([12, 18, 20, 24, 30, 36]); k = r.choice([2, 3, 4])
        pt, P = {"약수": ("x는 %d의 약수" % m, {x for x in U if m % x == 0}), "배수": ("x는 %d의 배수" % k, {x for x in U if x % k == 0}),
                 "소수": ("x는 소수", {x for x in U if isprime(x)}), "홀수": ("x는 홀수", {x for x in U if x % 2})}[pk]
        qk = r.choice(["약수", "배수", "소수", "홀수", "이하", "짝수"])
        m2 = r.choice([12, 18, 20, 24, 30, 36]); k2 = r.choice([2, 3, 4, 6]); c = r.randint(5, N - 3)
        qt, Q = {"약수": ("x는 %d의 약수" % m2, {x for x in U if m2 % x == 0}), "배수": ("x는 %d의 배수" % k2, {x for x in U if x % k2 == 0}),
                 "소수": ("x는 소수", {x for x in U if isprime(x)}), "홀수": ("x는 홀수", {x for x in U if x % 2}),
                 "짝수": ("x는 짝수", {x for x in U if x % 2 == 0}), "이하": ("x ≤ %d" % c, {x for x in U if x <= c})}[qk]
        if pk == qk and pt == qt:
            continue
        ce = P - Q
        if 2 <= len(ce) <= 5 and len(P & Q) >= 1 and len(P) >= 4:
            break
    assert ce == {x for x in U if x in P and x not in Q}
    ans = sum(ce)
    return dict(type="short", prompt="전체집합 U = {x | x는 %d 이하의 자연수}에 대하여 두 조건 p, q가 p: %s, q: %s이다. 명제 p → q가 거짓임을 보이는 반례를 모두 구하여 그 합을 구하시오." % (N, pt, qt),
                answer=str(ans), accept=[str(ans)],
                why="p, q의 진리집합은 P = %s, Q = %s. 반례는 P에는 속하고 Q에는 속하지 않는 원소 %s이고, 그 합은 %d." % (sset(P), sset(Q), sset(ce), ans),
                topic="진리집합과 반례", level="중")


# ------------------------------------------------------------------ 15. 서술: 대우를 이용한 증명
def e15(r):
    kind = r.choice(["합"] * 6 + ["일차"] * 6 + ["짝", "홀", "3", "곱"])
    if kind == "합":
        c1, c2 = r.randint(1, 6), r.randint(1, 6)
        op, nop = r.choice([(">", "≤"), ("≥", "<"), ("<", "≥")])
        s = c1 + c2
        stmt = "두 실수 a, b에 대하여 a + b %s %d이면 a %s %d 또는 b %s %d이다." % (op, s, op, c1, op, c2)
        contra = "a %s %d이고 b %s %d이면 a + b %s %d이다." % (nop, c1, nop, c2, nop, s)
        f = {"≤": lambda x, y: x <= y, "<": lambda x, y: x < y, "≥": lambda x, y: x >= y}[nop]
        assert all(f(x + y, s) for x in G2 for y in G2 if f(x, c1) and f(y, c2))        # 대우가 참인지 격자 확인
        proof = "a %s %d, b %s %d의 양변을 각각 더하면 a + b %s %d + %d = %d이다. 따라서 대우가 참이므로 주어진 명제도 참이다." % (nop, c1, nop, c2, nop, c1, c2, s)
        steps = ["가정 a %s %d, b %s %d을 식으로 씀" % (nop, c1, nop, c2), "두 부등식을 변끼리 더하여 a + b %s %d을 이끌어 냄" % (nop, s)]
    elif kind == "일차":
        co = r.choice([3, 5, 7]); cst = r.randint(1, 9)
        concl_odd = r.choice([True, False])       # 결론: n 은 홀수 / 짝수
        if concl_odd:      # 부정: n = 2k → co·n + cst ≡ cst
            val = lambda k: co * 2 * k + cst
            par = cst % 2
            inner = pf([(co, "k"), (cst // 2, "")])
            nform, nname = "2k", "짝수"
            expand = "%d × 2k + %d" % (co, cst)
        else:              # 부정: n = 2k − 1 → co(2k − 1) + cst = 2·co·k + (cst − co)
            val = lambda k: co * (2 * k - 1) + cst
            par = (cst - co) % 2
            inner = pf([(co, "k"), ((cst - co - par) // 2, "")])
            nform, nname = "2k − 1", "홀수"
            expand = "%d(2k − 1) + %d" % (co, cst)
        q0 = (val(1) - par) // 2 - co          # inner = co·k + q0
        assert all(val(k) == 2 * (co * k + q0) + par for k in range(1, 40))
        assert inner == pf([(co, "k"), (q0, "")])
        ex = "%dn + %d" % (co, cst)
        hyp = "짝수" if par else "홀수"        # 부정했을 때 값의 홀짝(par)의 반대가 가정
        resn = "홀수" if par else "짝수"
        stmt = "자연수 n에 대하여 %s %s이면 n은 %s이다." % (jz(ex, "이", "가"), hyp, "홀수" if concl_odd else "짝수")
        contra = "n이 %s이면 %s %s이다." % (nname, jz(ex, "은", "는"), resn)
        proof = "n이 %s이면 n = %s (k는 자연수)로 나타낼 수 있다. 이때 %s = %s = 2(%s)%s이고 %s 정수이므로 %s %s이다. 따라서 대우가 참이므로 주어진 명제도 참이다." % (
            nname, nform, ex, expand, inner, " + 1" if par else "", jz(inner, "은", "는"), jz(ex, "은", "는"), resn)
        steps = ["n = %s (k는 자연수)로 놓음" % nform, "%s = 2(%s)%s로 나타내어 %s임을 보임" % (ex, inner, " + 1" if par else "", resn)]
    elif kind == "짝":
        stmt = "자연수 n에 대하여 n^2이 짝수이면 n은 짝수이다."
        contra = "n이 홀수이면 n^2은 홀수이다."
        assert all((2 * k - 1) ** 2 == 2 * (2 * k * k - 2 * k) + 1 for k in range(1, 40))
        proof = "n이 홀수이면 n = 2k − 1 (k는 자연수)로 나타낼 수 있다. 이때 n^2 = 4k^2 − 4k + 1 = 2(2k^2 − 2k) + 1이므로 n^2은 홀수이다. 따라서 대우가 참이므로 주어진 명제도 참이다."
        steps = ["n = 2k − 1 (k는 자연수)로 놓음", "n^2 = 2(2k^2 − 2k) + 1로 나타내어 홀수임을 보임"]
    elif kind == "홀":
        stmt = "자연수 n에 대하여 n^2이 홀수이면 n은 홀수이다."
        contra = "n이 짝수이면 n^2은 짝수이다."
        proof = "n이 짝수이면 n = 2k (k는 자연수)로 나타낼 수 있다. 이때 n^2 = 4k^2 = 2 × 2k^2이므로 n^2은 짝수이다. 따라서 대우가 참이므로 주어진 명제도 참이다."
        steps = ["n = 2k (k는 자연수)로 놓음", "n^2 = 2 × 2k^2으로 나타내어 짝수임을 보임"]
    elif kind == "3":
        stmt = "자연수 n에 대하여 n^2이 3의 배수이면 n은 3의 배수이다."
        contra = "n이 3의 배수가 아니면 n^2은 3의 배수가 아니다."
        assert all((3 * k - 2) ** 2 == 3 * (3 * k * k - 4 * k + 1) + 1 and (3 * k - 1) ** 2 == 3 * (3 * k * k - 2 * k) + 1 for k in range(1, 40))
        proof = ("n이 3의 배수가 아니면 n = 3k − 2 또는 n = 3k − 1 (k는 자연수)로 나타낼 수 있다. n = 3k − 2이면 n^2 = 3(3k^2 − 4k + 1) + 1, n = 3k − 1이면 n^2 = 3(3k^2 − 2k) + 1이므로 "
                 "어느 경우에나 n^2은 3의 배수가 아니다. 따라서 대우가 참이므로 주어진 명제도 참이다.")
        steps = ["n = 3k − 2 또는 n = 3k − 1 (k는 자연수)로 놓음", "두 경우 모두 n^2 = 3 × (정수) + 1 꼴임을 보임"]
    else:
        stmt = "두 자연수 m, n에 대하여 mn이 짝수이면 m 또는 n이 짝수이다."
        contra = "m, n이 모두 홀수이면 mn은 홀수이다."
        assert all((2 * k - 1) * (2 * l - 1) == 2 * (2 * k * l - k - l) + 1 for k in range(1, 15) for l in range(1, 15))
        proof = "m, n이 모두 홀수이면 m = 2k − 1, n = 2l − 1 (k, l은 자연수)로 나타낼 수 있다. 이때 mn = 4kl − 2k − 2l + 1 = 2(2kl − k − l) + 1이므로 mn은 홀수이다. 따라서 대우가 참이므로 주어진 명제도 참이다."
        steps = ["m = 2k − 1, n = 2l − 1 (k, l은 자연수)로 놓음", "mn = 2(2kl − k − l) + 1로 나타내어 홀수임을 보임"]
    prompt = ("명제 ‘%s’에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 이 명제의 대우를 쓰시오.\n(2) 대우를 이용하여 이 명제가 참임을 증명하시오.") % stmt
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) 증명 참조" % contra, h=58, model="(1) 대우: %s (2) %s" % (contra, proof),
                keyPoints=["대우: %s" % contra, steps[0], steps[1], "대우가 참이므로 원래 명제도 참"],
                rubric=[{"text": "(1) 대우를 바르게 씀: %s" % contra, "points": 3},
                        {"text": "(2) %s" % steps[0], "points": 2},
                        {"text": "(2) %s" % steps[1], "points": 3},
                        {"text": "(2) 대우가 참이므로 주어진 명제도 참이라고 결론을 씀", "points": 2}],
                topic="대우를 이용한 증명", level="상")


GEN = [p1, p2, L.q5, p4, L.q7, L.q6, L.q8, p8, p9, L.q10, p11, L.q11, s13, L.s14, e15, L.s16]
if __name__ == "__main__":
    run(META, [J(g) for g in GEN])
