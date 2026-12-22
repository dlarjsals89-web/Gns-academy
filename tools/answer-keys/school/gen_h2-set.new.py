#!/usr/bin/env python3
"""공수2-05 집합 (h2-set, 2026-12-23 분리 뒤 좁아진 범위) ③ 응용·심화 학교 시험형 — 선택형 12 + 서답 1 + 서술 3 = 100점, 20회분.
범위: 집합의 뜻과 표현, 포함 관계·부분집합, 집합의 연산(합·교·차·여집합)과 연산 법칙(드모르간), 유한집합의 원소의 개수.
명제·조건·진리집합·역/대우·필요충분조건·증명·절대부등식은 h2-prop(명제)으로 옮겼으므로 여기에는 넣지 않는다.
옛 문항(h2logic_lib 의 q1·q2·q3·q4·q9·q12·s13·s15)은 그대로 쓰고, 나머지 8문항은 새로 만들었다.
모든 정답은 코드로 계산하고 전수 조사(부분집합·격자)로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import run, F, fs, plain
from math import gcd
import h2logic_lib as L
from h2logic_lib import mc, mc_pos, pick_sets, _zpos, sset, num, pf, subsets, SETS, J, M

META = dict(unit="h2-set", tag="공수2-05", title="집합", grade="공통수학2")
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def sb(n):
    return str(n).translate(SUB)


def lcm(a, b):
    return a * b // gcd(a, b)


# ------------------------------------------------------------------ 새 선택형
def n2(r):
    """조건제시법으로 만든 집합 {x + y | x ∈ A, y ∈ A}"""
    while True:
        A = sorted(r.sample(range(-1, 7), 3))
        kind = r.choice(["합", "곱", "차", "두집합"])
        if kind == "두집합":
            C = sorted(r.sample(range(0, 5), 2))
            B = {x + y for x in A for y in C}
            desc = "두 집합 A = %s, B = %s에 대하여 집합 C = {x + y | x ∈ A, y ∈ B}" % (sset(A), sset(C))
            tot = len(A) * len(C)
        else:
            B = {{"합": x + y, "곱": x * y, "차": x - y}[kind] for x in A for y in A}
            desc = "집합 A = %s에 대하여 집합 B = {%s | x ∈ A, y ∈ A}" % (sset(A), {"합": "x + y", "곱": "xy", "차": "x − y"}[kind])
            tot = 9
        ask = "개수" if kind == "차" else r.choice(["개수", "합"])
        if len(B) < tot and 4 <= len(B) <= 8:
            break
    Bs = sorted(B)
    if ask == "개수":
        ans = len(B)
        ch, an = mc(r, ans, [tot, tot - 3 if tot == 9 else tot - 1, ans - 1, ans + 1, 3], lo=0)
        q = "의 원소의 개수는?"
        why = "가능한 값을 모두 구해 같은 것은 한 번만 쓰면 %s이므로 원소는 %d개이다." % (sset(Bs), ans)
    else:
        ans = sum(B)
        dup = sum(x + y for x in A for y in (C if kind == "두집합" else A)) if kind != "곱" else sum(x * y for x in A for y in A)
        ch, an = mc(r, ans, [dup, ans - max(Bs), ans - min(Bs) if min(Bs) else ans + 1, ans + 2, ans - 2, ans + max(Bs)])
        q = "의 모든 원소의 합은?"
        why = "가능한 값을 모두 구해 같은 것은 한 번만 쓰면 %s이고, 그 합은 %s이다." % (sset(Bs), num(ans))
    return dict(type="mc", prompt=desc + q, choices=ch, answer=an, why=why, topic="집합의 표현(조건제시법)", level="하")


IDS = [  # (식, 좌변, 우변, 항상 성립?)  — U 의 부분집합 A, B, C
    ("A − B = A ∩ B^(C)", lambda A, B, C, U: A - B, lambda A, B, C, U: A & (U - B), True),
    ("(A ∪ B)^(C) = A^(C) ∩ B^(C)", lambda A, B, C, U: U - (A | B), lambda A, B, C, U: (U - A) & (U - B), True),
    ("(A ∩ B)^(C) = A^(C) ∪ B^(C)", lambda A, B, C, U: U - (A & B), lambda A, B, C, U: (U - A) | (U - B), True),
    ("A ∩ (A ∪ B) = A", lambda A, B, C, U: A & (A | B), lambda A, B, C, U: A, True),
    ("A ∪ (A ∩ B) = A", lambda A, B, C, U: A | (A & B), lambda A, B, C, U: A, True),
    ("(A − B) ∪ (A ∩ B) = A", lambda A, B, C, U: (A - B) | (A & B), lambda A, B, C, U: A, True),
    ("A − (A − B) = A ∩ B", lambda A, B, C, U: A - (A - B), lambda A, B, C, U: A & B, True),
    ("(A − B) ∩ B = ∅", lambda A, B, C, U: (A - B) & B, lambda A, B, C, U: frozenset(), True),
    ("A ∪ (B ∩ C) = (A ∪ B) ∩ (A ∪ C)", lambda A, B, C, U: A | (B & C), lambda A, B, C, U: (A | B) & (A | C), True),
    ("A ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C)", lambda A, B, C, U: A & (B | C), lambda A, B, C, U: (A & B) | (A & C), True),
    ("A − (B ∪ C) = (A − B) ∩ (A − C)", lambda A, B, C, U: A - (B | C), lambda A, B, C, U: (A - B) & (A - C), True),
    ("(A − B) ∪ B = A ∪ B", lambda A, B, C, U: (A - B) | B, lambda A, B, C, U: A | B, True),
    ("(A ∩ B)^(C) = A^(C) ∩ B^(C)", lambda A, B, C, U: U - (A & B), lambda A, B, C, U: (U - A) & (U - B), False),
    ("(A ∪ B)^(C) = A^(C) ∪ B^(C)", lambda A, B, C, U: U - (A | B), lambda A, B, C, U: (U - A) | (U - B), False),
    ("A − (B ∪ C) = (A − B) ∪ (A − C)", lambda A, B, C, U: A - (B | C), lambda A, B, C, U: (A - B) | (A - C), False),
    ("A − (A − B) = B", lambda A, B, C, U: A - (A - B), lambda A, B, C, U: B, False),
    ("A ∪ (B ∩ C) = (A ∪ B) ∩ C", lambda A, B, C, U: A | (B & C), lambda A, B, C, U: (A | B) & C, False),
    ("(A − B) ∪ B = A", lambda A, B, C, U: (A - B) | B, lambda A, B, C, U: A, False),
    ("(A ∪ B) − B = A", lambda A, B, C, U: (A | B) - B, lambda A, B, C, U: A, False),
    ("A − B = B − A", lambda A, B, C, U: A - B, lambda A, B, C, U: B - A, False),
    ("A − B^(C) = A − B", lambda A, B, C, U: A - (U - B), lambda A, B, C, U: A - B, False),
]
_U3 = frozenset({1, 2, 3})
_SUB3 = list(subsets(_U3))
for _t, _l, _rr, _v in IDS:   # 전수 조사: U = {1, 2, 3} 의 모든 부분집합 A, B, C (원소 3개면 벤다이어그램의 8개 영역 중 반례가 되는 영역을 모두 만들 수 있다)
    assert all(_l(a, b, c, _U3) == _rr(a, b, c, _U3) for a in _SUB3 for b in _SUB3 for c in _SUB3) == _v, _t
_U8 = frozenset(range(8))   # 8개 영역을 모두 다른 원소로 채운 일반 위치 — 참인 식은 여기서도 성립해야 한다
_A8, _B8, _C8 = frozenset({1, 3, 5, 7}), frozenset({2, 3, 6, 7}), frozenset({4, 5, 6, 7})
for _t, _l, _rr, _v in IDS:
    assert (_l(_A8, _B8, _C8, _U8) == _rr(_A8, _B8, _C8, _U8)) == _v, _t


def n6(r):
    """<보기> 집합의 연산 법칙 — 항상 옳은 것"""
    # 정답 조합(ㄱ / ㄴ / … / ㄱ, ㄴ, ㄷ)을 먼저 고르고 거기에 맞게 참·거짓 식을 뽑는다 → '모두 옳다'에 몰리지 않는다
    want = r.choice(SETS)
    tv = [c in want for c in "ㄱㄴㄷ"]
    Ts = r.sample([p for p in IDS if p[3]], 3)
    Fs = r.sample([p for p in IDS if not p[3]], 3)
    pick = [Ts[i] if tv[i] else Fs[i] for i in range(3)]
    assert len({p[0] for p in pick}) == 3 and [p[3] for p in pick] == tv
    key = ", ".join("ㄱㄴㄷ"[i] for i in range(3) if tv[i])
    ch, an = pick_sets(r, key, SETS)
    three = any("C =" in p[0] or " C)" in p[0] or "∩ C" in p[0] or "∪ C" in p[0] for p in pick)
    lines = ["%s. %s" % ("ㄱㄴㄷ"[i], pick[i][0]) for i in range(3)]
    why = " ".join("%s은 %s." % ("ㄱㄴㄷ"[i], "항상 성립한다" if tv[i] else "성립하지 않는 경우가 있다(벤다이어그램으로 확인)") for i in range(3))
    return dict(type="mc", prompt="전체집합 U의 %s 부분집합 %s에 대하여 <보기>에서 항상 옳은 것만을 있는 대로 고른 것은?" % ("세" if three else "두", "A, B, C" if three else "A, B"),
                box={"title": "보기", "lines": lines}, choices=ch, answer=an, why=why, topic="집합의 연산 법칙", level="중")


RELS = {
    "A ⊂ B": (lambda A, B, U: A <= B, [
        ("A ∩ B = A", lambda A, B, U: A & B == A), ("A ∪ B = B", lambda A, B, U: A | B == B), ("A − B = ∅", lambda A, B, U: not (A - B)),
        ("B^(C) ⊂ A^(C)", lambda A, B, U: (U - B) <= (U - A)), ("A ∩ B^(C) = ∅", lambda A, B, U: not (A & (U - B))), ("A^(C) ∪ B = U", lambda A, B, U: (U - A) | B == U),
        ("A ∪ B = A", lambda A, B, U: A | B == A), ("A^(C) ⊂ B^(C)", lambda A, B, U: (U - A) <= (U - B)), ("B − A = ∅", lambda A, B, U: not (B - A)),
        ("A ∩ B = B", lambda A, B, U: A & B == B), ("A^(C) ∩ B = ∅", lambda A, B, U: not ((U - A) & B)), ("A ∪ B^(C) = U", lambda A, B, U: A | (U - B) == U)]),
    "A ∩ B = ∅": (lambda A, B, U: not (A & B), [
        ("A − B = A", lambda A, B, U: A - B == A), ("B − A = B", lambda A, B, U: B - A == B), ("A ⊂ B^(C)", lambda A, B, U: A <= (U - B)),
        ("B ⊂ A^(C)", lambda A, B, U: B <= (U - A)), ("A ∩ B^(C) = A", lambda A, B, U: A & (U - B) == A), ("A^(C) ∪ B^(C) = U", lambda A, B, U: (U - A) | (U - B) == U),
        ("A ∪ B = U", lambda A, B, U: A | B == U), ("A^(C) ∩ B^(C) = ∅", lambda A, B, U: not ((U - A) & (U - B))), ("A − B = ∅", lambda A, B, U: not (A - B)),
        ("A^(C) ⊂ B", lambda A, B, U: (U - A) <= B), ("A ∪ B^(C) = U", lambda A, B, U: A | (U - B) == U), ("A^(C) = B", lambda A, B, U: (U - A) == B)]),
    "A ∪ B = A": (lambda A, B, U: A | B == A, [
        ("B ⊂ A", lambda A, B, U: B <= A), ("A ∩ B = B", lambda A, B, U: A & B == B), ("B − A = ∅", lambda A, B, U: not (B - A)),
        ("A^(C) ⊂ B^(C)", lambda A, B, U: (U - A) <= (U - B)), ("A^(C) ∩ B = ∅", lambda A, B, U: not ((U - A) & B)), ("A ∪ B^(C) = U", lambda A, B, U: A | (U - B) == U),
        ("A ⊂ B", lambda A, B, U: A <= B), ("A ∩ B = A", lambda A, B, U: A & B == A), ("A − B = ∅", lambda A, B, U: not (A - B)),
        ("B^(C) ⊂ A^(C)", lambda A, B, U: (U - B) <= (U - A)), ("A^(C) ∪ B = U", lambda A, B, U: (U - A) | B == U), ("A ∩ B^(C) = ∅", lambda A, B, U: not (A & (U - B)))]),
}


def n7(r):
    """A ⊂ B (또는 서로소) 일 때 항상 성립하는 / 성립한다고 할 수 없는 것"""
    cond = r.choice(list(RELS))
    cf, sts = RELS[cond]
    pairs = [(A, B) for A in _SUB3 for B in _SUB3 if cf(A, B, _U3)]
    tv = {t: all(f(A, B, _U3) for A, B in pairs) for t, f in sts}
    T = [t for t in tv if tv[t]]
    Fa = [t for t in tv if not tv[t]]
    assert len(T) == 6 and len(Fa) == 6, (cond, T, Fa)
    want = r.choice([True, False])
    if want:
        key = r.choice(T); opts = r.sample(Fa, 4)
        q = "항상 옳은 것은?"
    else:
        key = r.choice(Fa); opts = r.sample(T, 4)
        q = "항상 옳다고 할 수 없는 것은?"
    k = _zpos(r)
    opts.insert(k, key)
    assert sum(1 for o in opts if tv[o] == want) == 1 and len(set(opts)) == 5
    ex = {"A ⊂ B": "A가 B 안에 들어 있는", "A ∩ B = ∅": "A와 B가 서로 만나지 않는", "A ∪ B = A": "B가 A 안에 들어 있는(B ⊂ A)"}[cond]
    return dict(type="mc", prompt="전체집합 U의 두 부분집합 A, B에 대하여 %s일 때, 다음 중 %s" % (cond, q), choices=opts, answer=str(k + 1),
                why="%s 벤다이어그램을 그려 확인한다. ‘%s’%s." % (ex, key, "만 항상 성립한다" if want else "는 성립하지 않는 경우가 있고, 나머지는 항상 성립한다"),
                topic="집합의 포함 관계와 연산", level="중")


def lin(e):
    return pf([(e[0], "a"), (e[1], "")])


def n8(r):
    """A ∩ B 가 주어질 때 상수 a 와 A ∪ B"""
    for _ in range(20000):
        a0 = r.choice([-3, -2, -1, 1, 2, 3, 4, 5])
        cs = r.sample(range(1, 10), 3)
        cs[:2] = sorted(cs[:2])
        es = []
        while len(es) < 3:
            e = (r.choice([1, 1, 1, 2, -1]), r.randint(-4, 5))
            if e not in es:
                es.append(e)
        val = lambda e, a: e[0] * a + e[1]
        A = lambda a: [cs[0], cs[1], val(es[0], a)]
        B = lambda a: [cs[2], val(es[1], a), val(es[2], a)]
        A0, B0 = A(a0), B(a0)
        if len(set(A0)) < 3 or len(set(B0)) < 3:
            continue
        T = set(A0) & set(B0)
        if len(T) != 2 or val(es[0], a0) not in T:
            continue
        # A ∩ B = T 가 되는 실수 a 는 '어떤 일차식 = T 의 원소' 꼴의 해 가운데 있다 → 후보를 모두 대입해 a0 하나뿐인지 확인
        cands = {F(t - e[1], e[0]) for e in es for t in T}
        good = [a for a in cands if set(A(a)) & set(B(a)) == T]
        if good != [a0]:
            continue
        U_ = set(A0) | set(B0)
        if all(abs(x) <= 15 for x in U_):
            break
    ask = r.choice(["합", "합", "a"])
    Ad = "{%d, %d, %s}" % (cs[0], cs[1], lin(es[0]))
    Bd = "{%d, %s, %s}" % (cs[2], lin(es[1]), lin(es[2]))
    others = [sum(set(A(a)) | set(B(a))) for a in cands if a != a0 and F(a).denominator == 1]
    if ask == "합":
        ans = sum(U_)
        ch, an = mc(r, ans, [sum(A0) + sum(B0), ans - sum(T), sum(A0), sum(B0)] + [int(o) for o in others] + [ans + 1, ans - 1])
        q = "집합 A ∪ B의 모든 원소의 합은?"
    else:
        ans = a0
        ch, an = mc(r, ans, [int(a) for a in cands if F(a).denominator == 1] + [-a0, a0 + 1, a0 - 1, a0 + 2])
        q = "상수 a의 값은?"
    return dict(type="mc", prompt="두 집합 A = %s, B = %s에 대하여 A ∩ B = %s일 때, %s" % (Ad, Bd, sset(T), q), choices=ch, answer=an,
                why="%s의 원소가 두 집합에 모두 속해야 한다. 가능한 a의 값을 하나씩 대입해 보면 a = %s일 때만 A = %s, B = %s가 되어 A ∩ B = %s이다. A ∪ B = %s." % (
                    sset(T), num(a0), sset(A0), sset(B0), sset(T), sset(U_)),
                topic="교집합 조건으로 미지수 구하기", level="중")


def n10(r):
    """배수의 집합 Aₖ — 교집합은 최소공배수, 포함은 약수"""
    pairs = [(4, 6), (6, 8), (6, 9), (8, 12), (9, 12), (6, 10), (10, 15), (12, 18), (4, 10), (12, 16), (8, 20), (6, 15), (9, 15)]
    R = range(1, 1500)
    mult = lambda k: {x for x in R if x % k == 0}
    kind = r.choice(["lcm", "gcd", "both", "both", "count"])
    base = "자연수 k에 대하여 집합 Aₖ를 Aₖ = {x | x는 k의 배수인 자연수}라 하자. "
    m, n = r.choice(pairs)
    l, g = lcm(m, n), gcd(m, n)
    assert mult(m) & mult(n) == mult(l) and [k for k in range(1, 200) if mult(m) & mult(n) == mult(k)] == [l]
    if kind == "lcm":
        ans = l
        ch, an = mc(r, ans, [m * n, g, m + n, l * 2, max(m, n)], lo=0)
        prompt = base + "A%s ∩ A%s = Aₖ를 만족시키는 자연수 k의 값은?" % (sb(m), sb(n))
        why = "%d의 배수이면서 %d의 배수인 수는 두 수의 최소공배수 %d의 배수이다. k = %d." % (m, n, l, l)
    elif kind == "gcd":
        ks = [k for k in range(1, 200) if (mult(m) | mult(n)) <= mult(k)]
        assert max(ks) == g and g > 1
        ans = g
        ch, an = mc(r, ans, [l, min(m, n), 1, g * 2, max(m, n), g + 1], lo=0)
        prompt = base + "(A%s ∪ A%s) ⊂ Aₖ를 만족시키는 자연수 k의 최댓값은?" % (sb(m), sb(n))
        why = "%d의 배수와 %d의 배수가 모두 k의 배수이려면 k는 %d과 %d의 공약수이어야 한다. 최댓값은 최대공약수 %d." % (m, n, m, n, g)
    elif kind == "both":
        while True:
            a, b = r.choice(pairs)
            if (a, b) != (m, n):
                break
        g2 = gcd(a, b)
        ks = [k for k in range(1, 200) if (mult(a) | mult(b)) <= mult(k)]
        assert max(ks) == g2
        ans = l + g2
        ch, an = mc(r, ans, [m * n + g2, l + lcm(a, b), g + g2, l + 1, l + g2 * 2, g + lcm(a, b)], lo=0)
        prompt = base + "A%s ∩ A%s = Aₖ를 만족시키는 자연수 k의 값을 p, (A%s ∪ A%s) ⊂ Aₖ를 만족시키는 자연수 k의 최댓값을 q라 할 때, p + q의 값은?" % (sb(m), sb(n), sb(a), sb(b))
        why = "p는 %d과 %d의 최소공배수 %d, q는 %d과 %d의 최대공약수 %d. p + q = %d." % (m, n, l, a, b, g2, ans)
    else:
        N = r.choice([50, 60, 80, 100])
        Uc = range(1, N + 1)
        ans = sum(1 for x in Uc if x % m == 0 or x % n == 0)
        assert ans == N // m + N // n - N // l
        ch, an = mc(r, ans, [N // m + N // n, N // m + N // n - N // (m * n), N // l, ans + 1, ans - 1, N - ans], lo=0)
        prompt = "전체집합 U = {x | x는 %d 이하의 자연수}의 부분집합 Aₖ를 Aₖ = {x | x는 k의 배수} (k는 자연수)라 할 때, n(A%s ∪ A%s)의 값은?" % (N, sb(m), sb(n))
        why = "n(A%s) = %d, n(A%s) = %d, A%s ∩ A%s = A%s이므로 n(A%s) = %d. %d + %d − %d = %d." % (
            sb(m), N // m, sb(n), N // n, sb(m), sb(n), sb(l), sb(l), N // l, N // m, N // n, N // l, ans)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="배수의 집합과 집합의 연산 · 모의고사 변형", level="중상")


def n11(r):
    """구간으로 주어진 두 집합 — A ∩ B ≠ ∅ / B ⊂ A 가 되는 정수 a 의 개수"""
    r1 = r.randint(-4, 1)
    r2 = r1 + r.randint(3, 6)
    kind = r.choice(["만남", "포함"])
    k = r.randint(1, 3) if kind == "만남" else r.randint((r2 - r1 + 1) // 2 + 1, (r2 - r1 + 1) // 2 + 3)
    xs = [F(i, 2) for i in range(-80, 81)]
    Bset = [x for x in xs if x * x - (r1 + r2) * x + r1 * r2 <= 0]
    assert min(Bset) == r1 and max(Bset) == r2
    if kind == "만남":
        okf = lambda a: max(a - k, r1) <= min(a + k, r2)
        for a in range(-20, 21):
            assert any(abs(x - a) <= k for x in Bset) == okf(a)
        cnt = sum(1 for a in range(-60, 61) if okf(a))
        assert cnt == r2 - r1 + 2 * k + 1
        wrong = [cnt - 2, r2 - r1 + 1, r2 - r1 + k + 1, cnt + 2, cnt - 1, 2 * k + 1]
        cond = "A ∩ B ≠ ∅"
        why = "A = {x | a − %d ≤ x ≤ a + %d}, B = {x | %s ≤ x ≤ %s}. 두 구간이 만나려면 a + %d ≥ %s이고 a − %d ≤ %s, 즉 %s ≤ a ≤ %s. 정수 %d개." % (
            k, k, num(r1), num(r2), k, num(r1), k, num(r2), num(r1 - k), num(r2 + k), cnt)
    else:
        okf = lambda a: a - k <= r1 and r2 <= a + k
        for a in range(-20, 21):
            assert all(abs(x - a) <= k for x in Bset) == okf(a)
        cnt = sum(1 for a in range(-60, 61) if okf(a))
        assert cnt == 2 * k - (r2 - r1) + 1 and cnt >= 2
        wrong = [cnt - 1, cnt + 1, cnt + 2, 2 * k + 1, r2 - r1 + 1, cnt - 2]
        cond = "B ⊂ A"
        why = "A = {x | a − %d ≤ x ≤ a + %d}, B = {x | %s ≤ x ≤ %s}. B ⊂ A이려면 a − %d ≤ %s이고 %s ≤ a + %d, 즉 %s ≤ a ≤ %s. 정수 %d개." % (
            k, k, num(r1), num(r2), k, num(r1), num(r2), k, num(r2 - k), num(r1 + k), cnt)
    ch, an = mc(r, cnt, wrong, lo=0)
    q = pf([(1, "x^2"), (-(r1 + r2), "x"), (r1 * r2, "")])
    return dict(type="mc", prompt="두 집합 A = {x | |x − a| ≤ %d}, B = {x | %s ≤ 0}에 대하여 %s 되도록 하는 정수 a의 개수는?" % (k, q, cond + ("이" if kind == "만남" else "가")),
                choices=ch, answer=an, why=why, topic="부등식으로 주어진 집합의 포함 관계 · 모의고사 변형", level="상")


# ------------------------------------------------------------------ 새 서술형
def isprime(x):
    return x > 1 and all(x % d for d in range(2, x))


def e14(r):
    """드모르간의 법칙·분배법칙으로 간단히 하고 원소 구하기"""
    exprs = [
        ("(A ∪ B) ∩ (A^(C) ∪ B^(C))", lambda A, B, U: (A | B) & ((U - A) | (U - B)), lambda A, B, U: (A | B) - (A & B), "(A ∪ B) − (A ∩ B)",
         "드모르간의 법칙에서 A^(C) ∪ B^(C) = (A ∩ B)^(C)이므로 (A ∪ B) ∩ (A ∩ B)^(C) = (A ∪ B) − (A ∩ B)"),
        ("(A^(C) ∪ B)^(C)", lambda A, B, U: U - ((U - A) | B), lambda A, B, U: A - B, "A − B",
         "드모르간의 법칙에서 (A^(C) ∪ B)^(C) = (A^(C))^(C) ∩ B^(C) = A ∩ B^(C) = A − B"),
        ("(A^(C) ∩ B^(C))^(C) ∩ A^(C)", lambda A, B, U: (U - ((U - A) & (U - B))) & (U - A), lambda A, B, U: B - A, "B − A",
         "드모르간의 법칙에서 (A^(C) ∩ B^(C))^(C) = A ∪ B이므로 (A ∪ B) ∩ A^(C) = (A ∩ A^(C)) ∪ (B ∩ A^(C)) = ∅ ∪ (B − A) = B − A"),
        ("A ∩ (A^(C) ∪ B)", lambda A, B, U: A & ((U - A) | B), lambda A, B, U: A & B, "A ∩ B",
         "분배법칙에서 A ∩ (A^(C) ∪ B) = (A ∩ A^(C)) ∪ (A ∩ B) = ∅ ∪ (A ∩ B) = A ∩ B"),
        ("(A ∪ B^(C))^(C)", lambda A, B, U: U - (A | (U - B)), lambda A, B, U: B - A, "B − A",
         "드모르간의 법칙에서 (A ∪ B^(C))^(C) = A^(C) ∩ (B^(C))^(C) = A^(C) ∩ B = B − A"),
    ]
    for t, f1, f2, _, _ in exprs:   # 간단히 한 식이 원래 식과 항상 같은지 전수 조사
        assert all(f1(a, b, _U3) == f2(a, b, _U3) for a in _SUB3 for b in _SUB3), t
    while True:
        N = r.choice([10, 12, 15, 16, 18, 20])
        U = frozenset(range(1, N + 1))
        m = r.choice([12, 16, 18, 20, 24, 30, 36])
        A = frozenset(x for x in U if m % x == 0)
        bk = r.choice(["소수", "홀수", "짝수", "3의 배수", "4의 배수"])
        B = frozenset(x for x in U if {"소수": isprime(x), "홀수": x % 2 == 1, "짝수": x % 2 == 0, "3의 배수": x % 3 == 0, "4의 배수": x % 4 == 0}[bk])
        t, f1, f2, simp, how = r.choice(exprs)
        S = f1(A, B, U)
        if A - B and B - A and A & B and 2 <= len(S) <= 6 and len(A) >= 4:
            break
    assert S == f2(A, B, U)
    ans = sum(S)
    prompt = ("전체집합 U = {x | x는 %d 이하의 자연수}의 두 부분집합 A = {x | x는 %d의 약수}, B = {x | x는 %s}에 대하여 집합 %s를 간단히 하고, 이 집합의 모든 원소의 합을 구하시오. (풀이 과정을 쓰시오.)"
              % (N, m, bk, t))
    model = "%s이다. A = %s, B = %s이므로 %s = %s. 따라서 모든 원소의 합은 %d." % (how, sset(A), sset(B), simp, sset(S), ans)
    return dict(type="essay", prompt=prompt, answer=str(ans), h=50, model=model,
                keyPoints=["%s = %s" % (t, simp), "A = %s" % sset(A), "B = %s" % sset(B), "%s" % sset(S), "합 %d" % ans],
                rubric=[{"text": "집합의 연산 법칙으로 %s로 간단히 함" % simp, "points": 3},
                        {"text": "A = %s, B = %s를 원소나열법으로 구함" % (sset(A), sset(B)), "points": 2},
                        {"text": "%s = %s를 구함" % (simp, sset(S)), "points": 2},
                        {"text": "모든 원소의 합 %d" % ans, "points": 1}],
                topic="집합의 연산 법칙(드모르간의 법칙)", level="중상")


def e16(r):
    """세 집합의 원소의 개수 — 포함배제로 n(A∩B∩C), 한 가지만"""
    # (종류, 세 이름, 조사 대상 문구, 집합 설명, 모두, 어느 것도, 한 가지만, 두 가지 이상)
    th = r.choice([
        (["수학", "영어", "과학"], "세 과목의 방과 후 수업 신청 여부", "수업을 신청한", "세 과목을 모두 신청한", "어느 과목도 신청하지 않은", "한 과목만 신청한", "두 과목 이상 신청한"),
        (["농구", "댄스", "독서"], "세 동아리의 가입 여부", "동아리에 가입한", "세 동아리에 모두 가입한", "어느 동아리에도 가입하지 않은", "한 동아리에만 가입한", "두 동아리 이상에 가입한"),
        (["등산", "수영", "요리"], "세 체험 활동의 신청 여부", "체험 활동을 신청한", "세 활동을 모두 신청한", "어느 활동도 신청하지 않은", "한 활동만 신청한", "두 활동 이상 신청한"),
        (["수학", "과학", "영어"], "세 경시대회의 참가 여부", "경시대회에 참가한", "세 대회에 모두 참가한", "어느 대회에도 참가하지 않은", "한 대회에만 참가한", "두 대회 이상에 참가한")])
    while True:
        oa, ob, oc = (r.randint(2, 8) for _ in range(3))
        ab, bc, ca = (r.randint(1, 5) for _ in range(3))
        t = r.randint(1, 4)
        none = r.randint(1, 6)
        N = oa + ob + oc + ab + bc + ca + t + none
        if N in (30, 32, 35, 36, 40, 45) and len({oa + ab + ca + t, ob + ab + bc + t, oc + bc + ca + t}) == 3:
            break
    nA, nB, nC = oa + ab + ca + t, ob + ab + bc + t, oc + bc + ca + t
    AB, BC, CA = ab + t, bc + t, ca + t
    S1, S2 = nA + nB + nC, AB + BC + CA
    uni = N - none
    assert uni == S1 - S2 + t and uni == oa + ob + oc + ab + bc + ca + t
    one = oa + ob + oc
    two_more = ab + bc + ca + t
    assert two_more == S2 - 2 * t and one == uni - two_more and one == S1 - 2 * S2 + 3 * t
    x, y, z = th[0]
    what, setd, all3, nonep, onep, twop = th[1:]
    wa = lambda w: w + ("과" if w in ("수학", "과학", "등산", "수영") else "와")
    prompt = ("어느 학급 학생 %d명을 대상으로 %s, %s, %s %s를 조사하였더니 다음과 같았다. 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "· %s %d명, %s %d명, %s %d명\n"
              "· %s %s 모두 %d명, %s %s 모두 %d명, %s %s 모두 %d명\n"
              "· %s 학생 %d명\n"
              "(1) %s 학생 수를 구하시오.\n"
              "(2) %s 학생 수를 구하시오.") % (
        N, x, y, z, what, x, nA, y, nB, z, nC, wa(x), y, AB, wa(y), z, BC, wa(z), x, CA, nonep[0].upper() + nonep[1:], none, all3, onep)
    model = ("%s, %s, %s %s 학생의 집합을 각각 A, B, C라 하자. (1) n(A ∪ B ∪ C) = %d − %d = %d. "
             "n(A ∪ B ∪ C) = n(A) + n(B) + n(C) − n(A ∩ B) − n(B ∩ C) − n(C ∩ A) + n(A ∩ B ∩ C)에서 %d = %d − %d + n(A ∩ B ∩ C), n(A ∩ B ∩ C) = %d. "
             "(2) %s 학생 수는 %d + %d + %d − 2 × %d = %d. 따라서 %s 학생 수는 %d − %d = %d.") % (
        x, y, z, setd, N, none, uni, uni, S1, S2, t, twop, AB, BC, CA, t, two_more, onep, uni, two_more, one)
    verb = twop
    return dict(type="essay", prompt=prompt, answer="(1) %d명 (2) %d명" % (t, one), h=66, model=model,
                keyPoints=["n(A ∪ B ∪ C) = %d" % uni, "세 집합의 합집합의 원소의 개수 공식", "(1) %d명" % t, "%s %d명" % (twop, two_more), "(2) %d명" % one],
                rubric=[{"text": "n(A ∪ B ∪ C) = %d − %d = %d을 구함" % (N, none, uni), "points": 3},
                        {"text": "세 집합의 합집합의 원소의 개수 식을 세움(또는 벤다이어그램에 미지수를 두고 식을 세움)", "points": 3},
                        {"text": "(1) %d명" % t, "points": 2},
                        {"text": "(2) %s 학생 수 %d명을 구함(또는 벤다이어그램의 각 영역의 수를 구함)" % (twop, two_more), "points": 4},
                        {"text": "(2) %d명" % one, "points": 2}],
                topic="세 집합의 원소의 개수 · 모의고사 변형", level="최상")


GEN = [L.q1, n2, L.q3, L.q2, L.q4, n6, n7, n8, L.q9, n10, n11, L.q12, L.s13, e14, L.s15, e16]
if __name__ == "__main__":
    run(META, [J(g) for g in GEN])
