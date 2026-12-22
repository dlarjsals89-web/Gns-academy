#!/usr/bin/env python3
"""공수2-08 명제 (h2-prop, 2026-12-23 새 단원) ① 개념 — 빈칸 15 + 서술형 3, 20회.
범위: 명제와 조건, 진리집합, 부정, '모든'·'어떤', 역과 대우, 충분조건·필요조건, 대우를 이용한 증명·귀류법, 절대부등식(산술평균과 기하평균).
모든 계산 빈칸의 답은 코드로 구하고 격자·전수 조사로 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math import isqrt
from stage_common import run_concept
from common import F, fs, plain
from h2logic_lib import sset, num, pf, _fix, G1, G2, holds1, holds2

META = dict(unit="h2-prop", tag="공수2-08", title="명제", grade="공통수학2")


def isprime(x):
    return x > 1 and all(x % d for d in range(2, x))


def setans(S):
    S = sorted(S)
    if not S:
        return dict(answer="∅", accept=["∅", "{ }", "{}", "공집합"])
    a = sset(S)
    return dict(answer=a, accept=[a, a.replace(", ", ","), ", ".join(map(str, S)), ",".join(map(str, S))])


def numans(v, unit="개"):
    return dict(answer=str(v), accept=[str(v), "%d%s" % (v, unit)])


def cond(r, N):
    """전체집합 {1..N} 위의 조건 하나 (문장, 진리집합)"""
    U = range(1, N + 1)
    kind = r.choice(["약수", "배수", "소수", "홀수", "짝수", "이하", "이상"])
    if kind == "약수":
        m = r.choice([6, 8, 10, 12, 18, 20, 24])
        return "x는 %d의 약수" % m, {x for x in U if m % x == 0}
    if kind == "배수":
        k = r.choice([2, 3, 4])
        return "x는 %d의 배수" % k, {x for x in U if x % k == 0}
    if kind == "소수":
        return "x는 소수", {x for x in U if isprime(x)}
    if kind == "홀수":
        return "x는 홀수", {x for x in U if x % 2}
    if kind == "짝수":
        return "x는 짝수", {x for x in U if x % 2 == 0}
    c = r.randint(3, N - 2)
    if kind == "이하":
        return "x ≤ %d" % c, {x for x in U if x <= c}
    return "x ≥ %d" % c, {x for x in U if x >= c}


# ------------------------------------------------------------------ 빈칸 15
def b1(r):
    p, a, ac = r.choice([
        ("참, 거짓을 분명하게 판별할 수 있는 문장이나 식을 ( )라 한다.", "명제", []),
        ("변수의 값에 따라 참, 거짓이 정해지는 문장이나 식을 ( )이라 한다.", "조건", []),
        ("조건 p가 참이 되게 하는 모든 원소의 집합을 p의 ( )이라 한다.", "진리집합", ["진리 집합"]),
        ("조건 p에 대하여 ‘p가 아니다.’를 p의 ( )이라 하고 ∼p로 나타낸다.", "부정", []),
        ("용어의 뜻을 명확하게 정한 문장을 그 용어의 ( )라 한다.", "정의", []),
        ("참임이 증명된 명제 중 기본이 되는 것을 ( )라 한다.", "정리", []),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="명제와 조건의 뜻")


NEG = {">": "≤", "≥": "<", "<": "≥", "≤": ">", "=": "≠", "≠": "="}
OPS = {">": lambda a, b: a > b, "≥": lambda a, b: a >= b, "<": lambda a, b: a < b, "≤": lambda a, b: a <= b, "=": lambda a, b: a == b, "≠": lambda a, b: a != b}


def b2(r):
    kind = r.choice(["기호", "기호", "또는", "모든"])
    if kind == "기호":
        op = r.choice(list(NEG)); c = r.randint(-5, 9)
        assert all(OPS[NEG[op]](x, c) == (not OPS[op](x, c)) for x in G1)
        return dict(prompt="조건 ‘x %s %s’의 부정은 ‘x ( ) %s’이다." % (op, num(c), num(c)), answer=NEG[op],
                    accept={"≤": ["<=", "≦"], "≥": [">=", "≧"], "≠": ["!=", "같지 않다"], "=": ["＝"], "<": ["＜"], ">": ["＞"]}[NEG[op]], topic="조건의 부정")
    if kind == "또는":
        p, a, ac = r.choice([("조건 ‘p 또는 q’의 부정은 ‘∼p ( ) ∼q’이다.", "그리고", ["이고", "and"]),
                             ("조건 ‘p 그리고 q’의 부정은 ‘∼p ( ) ∼q’이다.", "또는", ["or"])])
        return dict(prompt=p, answer=a, accept=ac, topic="‘또는’·‘그리고’의 부정")
    p, a, ac = r.choice([("‘모든 x에 대하여 p이다.’의 부정은 ‘( ) x에 대하여 ∼p이다.’", "어떤", []),
                         ("‘어떤 x에 대하여 p이다.’의 부정은 ‘( ) x에 대하여 ∼p이다.’", "모든", [])])
    return dict(prompt=p, answer=a, accept=ac, topic="‘모든’·‘어떤’의 부정")


def b3(r):
    while True:
        N = r.choice([8, 9, 10, 12])
        t, P = cond(r, N)
        if 2 <= len(P) <= 6:
            break
    return dict(prompt="U = {x | x는 %d 이하의 자연수}일 때, 조건 ‘%s’의 진리집합은 ( )" % (N, t), topic="진리집합", wide=True, **setans(P))


def b4(r):
    while True:
        N = r.choice([8, 9, 10, 12])
        t, P = cond(r, N)
        if 2 <= len(P) <= N - 2:
            break
    U = set(range(1, N + 1))
    return dict(prompt="U = {x | x는 %d 이하의 자연수}, p: %s일 때, ∼p의 진리집합의 원소의 개수는 ( )" % (N, t), topic="부정의 진리집합",
                why="P = %s, P^(C) = %s" % (sset(P), sset(U - P)), **numans(len(U - P)))


def b5(r):
    p, a, ac = r.choice([
        ("명제 p → q에서 p를 ( ), q를 결론이라 한다.", "가정", []),
        ("명제 p → q에서 p를 가정, q를 ( )이라 한다.", "결론", []),
        ("두 조건 p, q의 진리집합이 P, Q일 때, p → q가 참이면 P ( ) Q이다.", "⊂", ["⊆", "부분집합"]),
        ("명제 p → q가 거짓임을 보이려고 드는 예를 ( )라 한다.", "반례", []),
        ("P ⊄ Q이면 명제 p → q는 ( )이다. (참, 거짓 중)", "거짓", []),
        ("P ⊂ Q이면 명제 p → q는 ( )이다. (참, 거짓 중)", "참", []),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="명제 p → q의 참과 거짓")


def b6(r):
    while True:
        a, b = r.sample([2, 3, 4, 5, 6, 8, 9, 10, 12], 2)
        ce = [x for x in range(1, 200) if x % a == 0 and x % b != 0]
        if ce and b % a == 0 or (ce and a % b != 0 and r.random() < 0.3):
            break
    return dict(prompt="명제 ‘x가 %d의 배수이면 x는 %d의 배수이다.’의 반례 중 가장 작은 자연수는 ( )" % (a, b), topic="반례", why="%d의 배수이지만 %d의 배수가 아닌 가장 작은 수" % (a, b),
                answer=str(ce[0]), accept=[str(ce[0])])


def b7(r):
    U = sorted(r.sample(range(-3, 6), 4))
    q = r.choice(["모든", "어떤"])
    op = r.choice(["<", "≤", ">", "≥"])
    lhs, f = r.choice([("x^2", lambda x: x * x), ("2x", lambda x: 2 * x), ("x + 3", lambda x: x + 3), ("|x|", lambda x: abs(x))])
    c = r.choice(sorted({f(x) for x in U}) + [r.randint(0, 10)])
    vals = [OPS[op](f(x), c) for x in U]
    tv = all(vals) if q == "모든" else any(vals)
    return dict(prompt="U = %s일 때, ‘%s x에 대하여 %s %s %s이다.’는 ( )인 명제이다." % (sset(U), q, lhs, op, num(c)), answer="참" if tv else "거짓", accept=[],
                topic="‘모든’·‘어떤’을 포함한 명제", why="조건을 만족시키는 원소: %s" % sset([x for x, v in zip(U, vals) if v]))


def b8(r):
    p, a, ac = r.choice([
        ("명제 p → q의 역은 ( )이다.", "q → p", ["q→p", "q -> p", "q이면 p이다"]),
        ("명제 p → q의 대우는 ( )이다.", "∼q → ∼p", ["~q → ~p", "∼q→∼p", "~q→~p", "~q -> ~p"]),
        ("명제 q → p의 대우는 ( )이다.", "∼p → ∼q", ["~p → ~q", "∼p→∼q", "~p→~q", "~p -> ~q"]),
        ("명제 ∼p → q의 대우는 ( )이다.", "∼q → p", ["~q → p", "∼q→p", "~q→p", "~q -> p"]),
        ("명제 p → ∼q의 대우는 ( )이다.", "q → ∼p", ["q → ~p", "q→∼p", "q→~p", "q -> ~p"]),
        ("명제 p → ∼q의 역은 ( )이다.", "∼q → p", ["~q → p", "∼q→p", "~q→p", "~q -> p"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="명제의 역과 대우", wide=True)


def b9(r):
    p, a, ac = r.choice([
        ("명제가 참이면 그 ( )도 반드시 참이다. (역, 대우 중)", "대우", []),
        ("명제가 거짓이면 그 ( )도 반드시 거짓이다. (역, 대우 중)", "대우", []),
        ("명제가 참이어도 그 ( )은 참이 아닐 수 있다. (역, 대우 중)", "역", []),
        ("p → q와 q → r가 모두 참이면 p → ( )도 참이다.", "r", []),
        ("p → q와 ∼r → ∼q가 모두 참이면 p → ( )도 참이다.", "r", []),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="대우의 성질과 삼단논법")


def b10(r):
    c = r.choice([1, 2, 3, 4, 5])
    a, b = sorted(r.sample(range(1, 9), 2))
    P = [("x = %d" % c, "x^2 = %d" % (c * c), lambda x: x == c, lambda x: x * x == c * c),
         ("x > %d" % b, "x > %d" % a, lambda x: x > b, lambda x: x > a),
         ("x < %d" % a, "x < %d" % b, lambda x: x < a, lambda x: x < b),
         ("x^2 = %d" % (c * c), "|x| = %d" % c, lambda x: x * x == c * c, lambda x: abs(x) == c),
         ("|x| < %d" % c, "x < %d" % c, lambda x: abs(x) < c, lambda x: x < c),
         ("x > %d" % c, "x^2 > %d" % (c * c), lambda x: x > c, lambda x: x * x > c * c)]
    pt, qt, pfn, qfn = r.choice(P)
    back = holds1(qfn, pfn)
    fwd = holds1(pfn, qfn)
    assert fwd
    if r.random() < 0.6:
        return dict(prompt="명제 ‘%s이면 %s이다.’의 역은 ( )이다. (참, 거짓 중)" % (pt, qt), answer="참" if back else "거짓", accept=[], topic="역의 참과 거짓",
                    why="역: %s이면 %s이다." % (qt, pt))
    return dict(prompt="명제 ‘%s이면 %s이다.’의 대우는 ( )이다. (참, 거짓 중)" % (pt, qt), answer="참", accept=[], topic="대우의 참과 거짓", why="명제가 참이므로 대우도 참")


def b11(r):
    p, a, ac = r.choice([
        ("p ⟹ q일 때, p는 q이기 위한 ( )조건이다.", "충분", ["충분조건"]),
        ("p ⟹ q일 때, q는 p이기 위한 ( )조건이다.", "필요", ["필요조건"]),
        ("p ⟹ q이고 q ⟹ p일 때, p는 q이기 위한 ( )조건이다.", "필요충분", ["필요충분조건"]),
        ("진리집합이 P ⊂ Q이면 p는 q이기 위한 ( )조건이다.", "충분", ["충분조건"]),
        ("진리집합이 P ⊂ Q이면 q는 p이기 위한 ( )조건이다.", "필요", ["필요조건"]),
        ("진리집합이 P = Q이면 p는 q이기 위한 ( )조건이다.", "필요충분", ["필요충분조건"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="충분조건과 필요조건의 뜻")


def b12(r):
    c = r.choice([1, 2, 3, 4, 5])
    a, b = sorted(r.sample(range(1, 9), 2))
    P = [("x = %d" % c, "x^2 = %d" % (c * c), lambda x: x == c, lambda x: x * x == c * c, 1),
         ("x^2 = %d" % (c * c), "x = %d" % c, lambda x: x * x == c * c, lambda x: x == c, 1),
         ("x > %d" % b, "x > %d" % a, lambda x: x > b, lambda x: x > a, 1),
         ("x > %d" % a, "x > %d" % b, lambda x: x > a, lambda x: x > b, 1),
         ("|x| = %d" % c, "x^2 = %d" % (c * c), lambda x: abs(x) == c, lambda x: x * x == c * c, 1),
         ("x = 0", "xy = 0", lambda x, y: x == 0, lambda x, y: x * y == 0, 2),
         ("xy = 0", "x = 0", lambda x, y: x * y == 0, lambda x, y: x == 0, 2),
         ("x = 0이고 y = 0", "x^2 + y^2 = 0", lambda x, y: x == 0 and y == 0, lambda x, y: x * x + y * y == 0, 2),
         ("%d < x < %d" % (a, b), "x > %d" % a, lambda x: a < x < b, lambda x: x > a, 1),
         ("x < %d" % b, "x < %d" % a, lambda x: x < b, lambda x: x < a, 1)]
    pt, qt, pfn, qfn, nv = r.choice(P)
    h = holds2 if nv == 2 else holds1
    fwd, back = h(pfn, qfn), h(qfn, pfn)
    assert fwd or back
    ans = "필요충분" if fwd and back else "충분" if fwd else "필요"
    return dict(prompt="‘%s’%s ‘%s’이기 위한 ( )조건이다. (충분, 필요, 필요충분 중)" % (pt, "은" if nv == 1 and pt[-1] in "013678" or pt.endswith("y = 0") or (nv == 2 and pt[-1] == "0") else "는", qt),
                answer=ans, accept=[ans + "조건"], topic="충분조건과 필요조건 판별",
                why="p ⟹ q: %s, q ⟹ p: %s" % ("참" if fwd else "거짓", "참" if back else "거짓"))


def b13(r):
    c = r.randint(-4, 8)
    kind = r.choice(["충분>", "필요>", "충분<", "필요<"])
    xs = range(-12, 15)
    if kind == "충분>":       # x > a ⟹ x > c  ⇔ a ≥ c → 최솟값 c
        ok = [a for a in xs if holds1(lambda x: x > a, lambda x: x > c)]
        ans = min(ok); assert ans == c
        p = "‘x > a’가 ‘x > %s’이기 위한 충분조건이 되는 a의 최솟값은 ( )" % num(c)
    elif kind == "필요>":     # x > c ⟹ x > a ⇔ a ≤ c → 최댓값 c
        ok = [a for a in xs if holds1(lambda x: x > c, lambda x: x > a)]
        ans = max(ok); assert ans == c
        p = "‘x > a’가 ‘x > %s’이기 위한 필요조건이 되는 a의 최댓값은 ( )" % num(c)
    elif kind == "충분<":     # x < a ⟹ x < c ⇔ a ≤ c → 최댓값 c
        ok = [a for a in xs if holds1(lambda x: x < a, lambda x: x < c)]
        ans = max(ok); assert ans == c
        p = "‘x < a’가 ‘x < %s’이기 위한 충분조건이 되는 a의 최댓값은 ( )" % num(c)
    else:
        ok = [a for a in xs if holds1(lambda x: x < c, lambda x: x < a)]
        ans = min(ok); assert ans == c
        p = "‘x < a’가 ‘x < %s’이기 위한 필요조건이 되는 a의 최솟값은 ( )" % num(c)
    return dict(prompt=p, answer=num(ans), accept=[str(ans)], topic="진리집합의 포함 관계와 충분·필요조건", why="진리집합의 포함 관계를 수직선에 나타낸다.")


def b14(r):
    p, a, ac = r.choice([
        ("결론을 부정하여 모순이 생김을 보이는 증명 방법을 ( )이라 한다.", "귀류법", []),
        ("명제 대신 그 ( )가 참임을 보여 증명할 수 있다.", "대우", []),
        ("문자에 어떤 실수를 넣어도 항상 성립하는 부등식을 ( )이라 한다.", "절대부등식", ["절대 부등식"]),
        ("실수 a, b에 대하여 a^2 + b^2 ≥ 2ab의 등호는 a ( ) b일 때 성립한다.", "=", ["＝", "같다"]),
        ("실수 a에 대하여 a^2 ( ) 0은 절대부등식이다. (≥, ≤ 중)", "≥", [">=", "≧"]),
        ("√{2}가 무리수임은 ‘√{2}가 ( )이다.’라고 가정하여 증명한다.", "유리수", []),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="증명 방법과 절대부등식")


def b15(r):
    kind = r.choice(["식", "등호", "값", "값", "값"])
    if kind == "식":
        return dict(prompt="a > 0, b > 0일 때, [[a + b/2]] ≥ ( ) (산술평균과 기하평균의 관계)", answer="√{ab}", accept=["√ab", "√(ab)", "루트ab"], topic="산술평균과 기하평균의 관계")
    if kind == "등호":
        return dict(prompt="a > 0, b > 0일 때, a + b ≥ 2√{ab}의 등호는 a ( ) b일 때 성립한다.", answer="=", accept=["＝", "같다"], topic="산술평균과 기하평균의 관계")
    s = r.randint(1, 6)
    c = r.choice([1, 1, 4, 9]) if s <= 3 else 1
    k = s * s // 1
    # x > 0 일 때 c·x + k'/x 의 최솟값 = 2√(c·k'),  c·k' = s^2 가 되게
    if (s * s) % c:
        c = 1
    kk = s * s // c
    f = lambda x: c * x + F(kk) / x
    ans = 2 * s
    x0 = F(s, c)
    assert f(x0) == ans and all(f(F(i, 12)) >= ans for i in range(1, 400))
    lhs = ("x" if c == 1 else "%dx" % c) + " + [[%d/x]]" % kk
    return dict(prompt="x > 0일 때, %s의 최솟값은 ( )" % lhs, answer=str(ans), accept=[str(ans)], topic="산술평균과 기하평균의 관계의 활용",
                why="%s ≥ 2√{%d} = %d (등호는 x = %s일 때)" % (lhs, c * kk, ans, plain(x0)))


# ------------------------------------------------------------------ 서술형 3
def e1(r):
    c = r.choice([1, 2, 3, 4, 5])
    a, b = sorted(r.sample(range(1, 9), 2))
    P = [("x = %d" % c, "x^2 = %d" % (c * c), lambda x: x == c, lambda x: x * x == c * c, "x = %s" % num(-c)),
         ("x > %d" % b, "x > %d" % a, lambda x: x > b, lambda x: x > a, "x = %s" % plain(F(a + b, 2))),
         ("x^2 = %d" % (c * c), "|x| = %d" % c, lambda x: x * x == c * c, lambda x: abs(x) == c, None),
         ("|x| < %d" % c, "x < %d" % c, lambda x: abs(x) < c, lambda x: x < c, "x = %s" % num(-c - 1)),
         ("x > %d" % c, "x^2 > %d" % (c * c), lambda x: x > c, lambda x: x * x > c * c, "x = %s" % num(-c - 1)),
         ("%d < x < %d" % (a, b), "x > %d" % a, lambda x: a < x < b, lambda x: x > a, "x = %d" % (b + 1))]
    pt, qt, pfn, qfn, ce = r.choice(P)
    npq = lambda t: _neg(t)
    fwd, back = holds1(pfn, qfn), holds1(qfn, pfn)
    assert fwd and (back == (ce is None))
    conv = "%s이면 %s이다." % (qt, pt)
    contra = "%s이면 %s이다." % (_neg(qt), _neg(pt))
    assert holds1(lambda x: not qfn(x), lambda x: not pfn(x))
    return dict(prompt="명제 ‘%s이면 %s이다.’의 역과 대우를 각각 쓰고, 그 참, 거짓을 판별하시오. (단, x는 실수이다.)" % (pt, qt),
                model="역: %s → %s%s. 대우: %s → 참(주어진 명제가 참이므로 대우도 참)." % (conv, "참" if back else "거짓", "" if back else "(반례: %s)" % ce, contra),
                keyPoints=["역: %s" % conv, "역은 %s" % ("참" if back else "거짓"), "대우: %s" % contra, "대우는 참"],
                rubric=[{"text": "역을 바르게 씀: %s" % conv, "points": 1}, {"text": "역이 %s임을 판별함%s" % ("참" if back else "거짓", "" if back else "(반례 예: %s)" % ce), "points": 1},
                        {"text": "대우를 바르게 씀: %s" % contra, "points": 2}, {"text": "대우가 참임을 판별함", "points": 1}], h=50)


def _neg(t):
    """간단한 조건 문장의 부정 (e1 에서 쓰는 꼴만)"""
    import re
    m = re.fullmatch(r"(−?\d+) < x < (−?\d+)", t)
    if m:
        return "x ≤ %s 또는 x ≥ %s" % (m.group(1), m.group(2))
    for op in ("≥", "≤", "=", ">", "<"):
        if " %s " % op in t:
            l, rr = t.split(" %s " % op)
            return "%s %s %s" % (l, NEG[op], rr)
    raise ValueError(t)


def e2(r):
    co = r.choice([3, 5, 7]); cst = r.randint(1, 9)
    par = cst % 2                 # n = 2k 일 때 co·n + cst 의 홀짝
    q0 = cst // 2
    assert all(co * 2 * k + cst == 2 * (co * k + q0) + par for k in range(1, 40))
    ex = "%dn + %d" % (co, cst)
    hyp, res = ("짝수", "홀수") if par else ("홀수", "짝수")
    iga = "이" if str(cst)[-1] in "013678" else "가"
    eun = "은" if str(cst)[-1] in "013678" else "는"
    inner = pf([(co, "k"), (q0, "")])
    return dict(prompt="자연수 n에 대하여 명제 ‘%s%s %s이면 n은 홀수이다.’가 참임을 대우를 이용하여 증명하시오." % (ex, iga, hyp),
                model="대우는 ‘n이 짝수이면 %s%s %s이다.’이다. n이 짝수이면 n = 2k (k는 자연수)로 나타낼 수 있고, %s = %d × 2k + %d = 2(%s)%s이므로 %s%s %s이다. 대우가 참이므로 주어진 명제도 참이다." % (
                    ex, eun, res, ex, co, cst, inner, " + 1" if par else "", ex, eun, res),
                keyPoints=["대우: n이 짝수이면 %s%s %s이다." % (ex, eun, res), "n = 2k", "%s = 2(%s)%s" % (ex, inner, " + 1" if par else ""), "대우가 참이므로 명제도 참"],
                rubric=[{"text": "대우를 바르게 씀: n이 짝수이면 %s%s %s이다." % (ex, eun, res), "points": 2}, {"text": "n = 2k (k는 자연수)로 놓음", "points": 1},
                        {"text": "%s = 2(%s)%s로 나타내어 %s임을 보임" % (ex, inner, " + 1" if par else "", res), "points": 1},
                        {"text": "대우가 참이므로 주어진 명제도 참이라고 결론을 씀", "points": 1}], h=50)


def e3(r):
    s = r.randint(1, 10)
    cs = [c for c in (1, 4, 9, 16, 25) if (s * s) % c == 0 and c < s * s] or [1]
    c = r.choice(cs)
    kk = s * s // c
    f = lambda x: c * x + F(kk) / x
    ans = 2 * s
    x0 = F(s, c)
    assert f(x0) == ans and all(f(F(i, 12)) >= ans for i in range(1, 400)) and c * x0 == F(kk) / x0
    cx = "x" if c == 1 else "%dx" % c
    lhs = cx + " + [[%d/x]]" % kk
    return dict(prompt="x > 0일 때, %s의 최솟값과 그때의 x의 값을 산술평균과 기하평균의 관계를 이용하여 구하시오." % lhs,
                model="x > 0이므로 %s[[%d/x]] > 0이다. 산술평균과 기하평균의 관계에서 %s ≥ 2√{%s × [[%d/x]]} = 2√{%d} = %d. 등호는 %s = [[%d/x]], 즉 x = %s일 때 성립한다. 따라서 최솟값은 %d." % (
                    "" if c == 1 else cx + " > 0, ", kk, lhs, cx, kk, c * kk, ans, cx, kk, fs(x0), ans),
                keyPoints=["두 항이 모두 양수", "%s ≥ 2√{%d} = %d" % (lhs, c * kk, ans), "등호: x = %s" % plain(x0), "최솟값 %d" % ans],
                rubric=[{"text": "산술평균과 기하평균의 관계를 적용함: %s ≥ 2√{%d}" % (lhs, c * kk), "points": 2}, {"text": "최솟값 %d" % ans, "points": 1},
                        {"text": "등호가 성립하는 x = %s을 구함" % plain(x0), "points": 2}], h=50)


def Jf(g):
    return lambda r: _fix(g(r))


if __name__ == "__main__":
    run_concept(META, [Jf(b) for b in [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15]], [Jf(e) for e in [e1, e2, e3]])
