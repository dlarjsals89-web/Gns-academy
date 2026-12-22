#!/usr/bin/env python3
"""확통-01 여러 가지 순열 (p-perm) — ③ 응용·심화 학교 시험형 20회 (2층 확통팀, 2026-12-22).
범위(2022 개정 확률과 통계): 중복순열 ₙΠᵣ, 같은 것이 있는 순열(최단 경로·순서가 정해진 나열 포함). 원순열·중복조합은 내지 않는다.
모든 정답은 전수 조사(itertools)로 세고, 공식으로 한 번 더 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pst_lib import *
from itertools import permutations, product, combinations
from collections import Counter
from functools import lru_cache

META = dict(unit="p-perm", tag="확통-01", title="여러 가지 순열", grade="확률과 통계")
WORDS = ["BANANA", "COFFEE", "LETTER", "SUCCESS", "PEPPER", "HAPPY", "APPLE", "BUBBLE", "SCHOOL", "COOKIE", "TOMATO", "MIRROR",
         "BALLOON", "CLASSIC", "INTERNET", "FOOTBALL", "SUMMER", "BUTTER", "POTATO", "PUPPY", "GOOGLE", "ELEVEN"]
VOW = set("AEIOU")


@lru_cache(None)
def arrs(s):
    """문자열 s 의 문자를 모두 나열한 서로 다른 배열 전체"""
    return frozenset(permutations(s))


def multi(s):
    """같은 것이 있는 순열 공식 n!/(p!q!…)"""
    v = factorial(len(s))
    for c in Counter(s).values():
        v //= factorial(c)
    return v


def spell(s):
    return ", ".join(s)


def cnt_txt(s):
    c = Counter(s)
    rep = ["%s %d개" % (jo(k, "이", "가"), v) for k, v in sorted(c.items()) if v > 1]
    return ", ".join(rep)


def fdiv(s):
    c = [v for _, v in sorted(Counter(s).items()) if v > 1]
    return "[[%d!/%s]]" % (len(s), " × ".join("%d!" % v for v in c)) if c else "%d!" % len(s)


# ------------------------------------------------------------------ 격자 그림
def grid_svg(m, n, pts=(), cell=26):
    W, Hh = m * cell + 50, n * cell + 40
    ox, oy = 24, n * cell + 20
    X = lambda x: ox + x * cell
    Y = lambda y: oy - y * cell
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11">' % (W, Hh, W, Hh),
         '<g stroke="#000" stroke-width="1" fill="none">']
    for i in range(m + 1):
        s.append('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (X(i), Y(0), X(i), Y(n)))
    for k in range(n + 1):
        s.append('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (X(0), Y(k), X(m), Y(k)))
    s.append('</g>')
    s.append('<text x="%d" y="%d">A</text>' % (X(0) - 14, Y(0) + 12))
    s.append('<text x="%d" y="%d">B</text>' % (X(m) + 5, Y(n) - 3))
    for name, (px, py) in pts:
        s.append('<circle cx="%d" cy="%d" r="2.6" fill="#000"/>' % (X(px), Y(py)))
        s.append('<text x="%d" y="%d">%s</text>' % (X(px) + 4, Y(py) - 4, name))
    s.append('</svg>')
    return "".join(s)


@lru_cache(None)
def all_paths(m, n):
    """A(0,0) → B(m,n) 최단 경로 전체 (지나는 격자점의 집합)"""
    out = []
    for ups in combinations(range(m + n), n):
        x = y = 0
        nodes = [(0, 0)]
        for i in range(m + n):
            if i in ups:
                y += 1
            else:
                x += 1
            nodes.append((x, y))
        out.append(frozenset(nodes))
    assert len(out) == comb(m + n, m)
    return out


def via(m, n, p):
    return comb(p[0] + p[1], p[0]) * comb(m - p[0] + n - p[1], m - p[0])


def pick_pt(r, m, n):
    while True:
        p = (r.randint(0, m), r.randint(0, n))
        if p not in ((0, 0), (m, n)) and 0 < p[0] + p[1] < m + n and not (p[0] in (0, m) and p[1] in (0, n)):
            return p


# ------------------------------------------------------------------ 선택형
def q1(r):
    kind = r.choice(["값", "합", "n", "r"])
    if kind == "값":
        n, k = r.choice([(2, 5), (2, 6), (3, 3), (3, 4), (4, 3), (5, 3), (6, 2), (2, 7), (4, 4), (5, 2), (3, 5)])
        ans = len(list(product(range(n), repeat=k)))
        assert ans == n ** k
        prompt = "%s의 값은?" % nPi(n, k)
        wrong = [k ** n, n * k, comb(n + k - 1, k), factorial(max(n, k)) // factorial(abs(n - k)), n ** (k - 1), n ** (k + 1)]
        why = "%s = %d^%d = %d." % (nPi(n, k), n, k, ans)
    elif kind == "합":
        (a, b), (c, d) = r.sample([(2, 3), (2, 4), (3, 2), (3, 3), (4, 2), (2, 5), (5, 2), (4, 3), (3, 4)], 2)
        sign = r.choice(["+", "−"])
        if sign == "−" and a ** b < c ** d:
            (a, b), (c, d) = (c, d), (a, b)
        ans = a ** b + c ** d if sign == "+" else a ** b - c ** d
        if ans == 0:
            sign, ans = "+", a ** b + c ** d
        assert a ** b == len(list(product(range(a), repeat=b))) and c ** d == len(list(product(range(c), repeat=d)))
        prompt = "%s %s %s의 값은?" % (nPi(a, b), sign, nPi(c, d))
        wrong = [b ** a + d ** c, a * b + c * d, ans + a, ans - c, ans + c ** (d - 1), abs(b ** a - d ** c) or 1]
        why = "%s = %d^%d = %d, %s = %d^%d = %d이므로 %d." % (nPi(a, b), a, b, a ** b, nPi(c, d), c, d, c ** d, ans)
    elif kind == "n":
        n, k = r.choice([(4, 3), (5, 3), (6, 2), (7, 2), (8, 2), (9, 2), (3, 4), (5, 2), (6, 3), (2, 6), (3, 5)])
        sols = [x for x in range(1, 60) if x ** k == n ** k]
        assert sols == [n]
        ans = n
        prompt = "%s = %d일 때, 자연수 n의 값은?" % (nPi("n", k), n ** k)
        wrong = [n + 1, n - 1, n + 2, n - 2, k, n * 2]
        why = "%s = n^%d = %d이므로 n = %d." % (nPi("n", k), k, n ** k, n)
    else:
        n, k = r.choice([(2, 5), (2, 6), (2, 7), (2, 8), (3, 4), (3, 5), (3, 6), (4, 4), (5, 4), (5, 3), (4, 5)])
        sols = [x for x in range(1, 30) if n ** x == n ** k]
        assert sols == [k]
        ans = k
        prompt = "%s = %d일 때, 자연수 r의 값은?" % (nPi(n, "r"), n ** k)
        wrong = [k + 1, k - 1, k + 2, k - 2, n, k * 2]
        why = "%s = %d^r = %d이므로 r = %d." % (nPi(n, "r"), n, n ** k, k)
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="중복순열의 수", level="하")


def q2(r):
    kind = r.choice(["편지", "동아리", "문자", "신호", "식당"])
    if kind == "신호":
        k = r.randint(4, 8)
        ans = sum(1 for t in product((0, 1), repeat=k) if any(t))
        assert ans == 2 ** k - 1
        prompt = "%d개의 전구를 일렬로 놓고 각각 켜거나 꺼서 신호를 만들 때, 만들 수 있는 서로 다른 신호의 개수는? (단, 전구가 모두 꺼진 경우는 신호로 생각하지 않는다.)" % k
        wrong = [2 ** k, 2 * k, k * k, 2 ** k - 2, 2 ** (k - 1), factorial(k) if k < 6 else 2 ** (k + 1) - 1]
        why = "전구마다 2가지이므로 2^%d = %d, 모두 꺼진 1가지를 빼면 %d." % (k, 2 ** k, ans)
    else:
        while True:
            n, k = r.randint(2, 5), r.randint(3, 6)
            if n != k and n ** k <= 1300:
                break
        ans = len(list(product(range(n), repeat=k)))
        assert ans == n ** k
        prompt = {"편지": "서로 다른 편지 %d통을 서로 다른 우체통 %d개에 넣는 경우의 수는? (단, 편지를 넣지 않는 우체통이 있을 수 있다.)" % (k, n),
                  "동아리": "%d명의 학생이 각각 %d개의 동아리 중에서 하나씩 골라 가입하는 경우의 수는? (단, 같은 동아리에 여러 명이 가입할 수 있다.)" % (k, n),
                  "문자": "서로 다른 %d개의 문자 중에서 중복을 허락하여 %d개를 택해 일렬로 나열하는 경우의 수는?" % (n, k),
                  "식당": "%d명의 손님이 각각 %d가지 메뉴 중에서 하나씩 주문하는 경우의 수는? (단, 같은 메뉴를 여러 명이 주문할 수 있다.)" % (k, n)}[kind]
        wrong = [k ** n, n * k, factorial(max(n, k)) // factorial(max(n, k) - min(n, k)), comb(n + k - 1, k), n ** (k - 1), n ** (k + 1)]
        why = "%d개(명) 각각에 대하여 %d가지씩 고를 수 있으므로 %s = %d^%d = %d." % (k, n, nPi(n, k), n, k, ans)
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="중복순열의 활용", level="하")


def q3(r):
    if r.random() < 0.75:
        w = r.choice([x for x in WORDS if len(x) <= 7])
        s = "".join(sorted(w))
        ans = len(arrs(s))
        prompt = "%s의 %d개의 문자를 모두 일렬로 나열하는 경우의 수는?" % (spell(w), len(w))
    else:
        while True:
            cs = [r.randint(1, 3) for _ in range(3)]
            if 5 <= sum(cs) <= 7 and max(cs) > 1:
                break
        s = "".join(str(i + 1) * c for i, c in enumerate(cs))
        ans = len(arrs(s))
        prompt = "%d개의 숫자 %s 모두 일렬로 나열하여 만들 수 있는 %d자리 자연수의 개수는?" % (len(s), jo(spell(s), "을", "를"), len(s))
    assert ans == multi(s)
    n = len(s)
    wrong = [factorial(n), factorial(n) // max(Counter(s).values()), ans * 2, ans // 2, factorial(n) // factorial(max(Counter(s).values())),
             factorial(n - 1), factorial(n) // len(set(s))]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why="%d개 중 같은 것이 %s 있으므로 %s = %d." % (n, cnt_txt(s), fdiv(s), ans),
                topic="같은 것이 있는 순열", level="하")


def q4(r):
    while True:
        zero = r.random() < 0.6
        d = r.randint(3, 5) if zero else r.randint(3, 5)
        D = list(range(0, d)) if zero else list(range(1, d + 1))
        L = r.choice([3, 4])
        nums = [t for t in product(D, repeat=L) if t[0] != 0]
        val = lambda t: int("".join(map(str, t)))
        kind = r.choice(["전체", "짝수", "홀수", "5배수", "이상"])
        lead = len([x for x in D if x != 0])
        if kind == "전체":
            ans = len(nums); txt = "%s 자연수의 개수는?" % ("세 자리" if L == 3 else "네 자리")
            assert ans == lead * len(D) ** (L - 1)
            why = "맨 앞자리 %d가지, 나머지 %d자리는 각각 %d가지이므로 %d × %d^%d = %d." % (lead, L - 1, len(D), lead, len(D), L - 1, ans)
        elif kind in ("짝수", "홀수"):
            par = 0 if kind == "짝수" else 1
            ans = sum(1 for t in nums if t[-1] % 2 == par)
            e = len([x for x in D if x % 2 == par])
            assert ans == lead * len(D) ** (L - 2) * e
            txt = "%s 자연수 중 %s의 개수는?" % ("세 자리" if L == 3 else "네 자리", kind)
            why = "일의 자리 %d가지, 맨 앞자리 %d가지, 나머지 자리는 각각 %d가지이므로 %d." % (e, lead, len(D), ans)
        elif kind == "5배수":
            e = len([x for x in D if x % 5 == 0])
            if e == 0:
                continue
            ans = sum(1 for t in nums if val(t) % 5 == 0)
            assert ans == lead * len(D) ** (L - 2) * e
            txt = "%s 자연수 중 5의 배수의 개수는?" % ("세 자리" if L == 3 else "네 자리")
            why = "일의 자리 %d가지, 맨 앞자리 %d가지, 나머지 자리는 각각 %d가지이므로 %d." % (e, lead, len(D), ans)
        else:
            top = r.choice([x for x in D if x >= 2])
            th = top * 10 ** (L - 1)
            ans = sum(1 for t in nums if val(t) >= th)
            e = len([x for x in D if x >= top])
            assert ans == e * len(D) ** (L - 1)
            if e == lead:
                continue
            txt = "%s 자연수 중 %d 이상인 수의 개수는?" % ("세 자리" if L == 3 else "네 자리", th)
            why = "맨 앞자리가 %d 이상인 %d가지, 나머지 자리는 각각 %d가지이므로 %d." % (top, e, len(D), ans)
        if ans >= 6:
            break
    prompt = "%d개의 숫자 %s 중에서 중복을 허락하여 만들 수 있는 %s" % (len(D), spell(map(str, D)), txt)
    n = len(D)
    wrong = [n ** L, lead * n ** (L - 1), factorial(n) // factorial(n - L) if n >= L else n ** (L - 1), n ** (L - 1), ans + n, ans - lead, ans // 2 if ans % 2 == 0 else ans + 2 * n]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="중복순열(자연수의 개수)", level="중")


def q5(r):
    while True:
        w = r.choice([x for x in WORDS if len(x) <= 7])
        s = "".join(sorted(w))
        c = Counter(w)
        rep = [k for k, v in c.items() if v >= 2]
        kind = r.choice(["이웃", "양끝", "모음"])
        A = arrs(s)
        if kind == "이웃":
            x = r.choice(rep)
            ans = sum(1 for t in A if x * c[x] in "".join(t))
            rest = s.replace(x, "") + "#"
            assert ans == multi(rest)
            txt = "%d개의 %s 모두 이웃하도록 나열하는 경우의 수는?" % (c[x], jo(x, "이", "가"))
            why = "%s %d개를 한 묶음으로 보면 %d개를 나열하는 것이므로 %s." % (x, c[x], len(rest), ("%s = %d" % (fdiv(rest.replace("#", "#")), ans)) if max(Counter(rest).values()) > 1 else "%d! = %d" % (len(rest), ans))
        elif kind == "양끝":
            x = r.choice(rep)
            ans = sum(1 for t in A if t[0] == x and t[-1] == x)
            rest = s.replace(x, "", 2)
            assert ans == multi(rest)
            txt = "양 끝에 모두 %s 오도록 나열하는 경우의 수는?" % jo(x, "이", "가")
            why = "양 끝에 %s 놓고 나머지 %d개를 나열하면 %s." % (jo(x, "을", "를"), len(rest), ("%s = %d" % (fdiv(rest), ans)) if max(Counter(rest).values()) > 1 else "%d! = %d" % (len(rest), ans))
        else:
            vs = "".join(ch for ch in s if ch in VOW)
            co = "".join(ch for ch in s if ch not in VOW)
            if len(vs) < 2 or len(set(vs)) < 1:
                continue
            ans = 0
            for t in A:
                idx = [i for i, ch in enumerate(t) if ch in VOW]
                if idx[-1] - idx[0] == len(idx) - 1:
                    ans += 1
            assert ans == multi(co + "#") * multi(vs)
            txt = "모음(%s)이 모두 이웃하도록 나열하는 경우의 수는?" % spell(vs)
            why = "모음 %d개를 한 묶음으로 보고 나열하면 %d가지, 묶음 안에서 모음을 나열하면 %d가지이므로 %d × %d = %d." % (len(vs), multi(co + "#"), multi(vs), multi(co + "#"), multi(vs), ans)
        if 3 <= ans < len(A):
            break
    tot = len(A)
    wrong = [tot, tot - ans, ans * 2, ans // 2 if ans % 2 == 0 else ans * 3, factorial(len(s) - 1), ans + multi(s[1:]) if len(s) > 2 else ans + 1, tot // 2]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%s의 %d개의 문자를 모두 일렬로 나열할 때, %s" % (spell(w), len(w), txt), choices=ch, answer=an, why=why,
                topic="같은 것이 있는 순열(조건)", level="중")


def q6(r):
    while True:
        m, n = r.randint(3, 5), r.randint(2, 4)
        p = pick_pt(r, m, n)
        if m + n <= 8:
            break
    kind = r.choice(["전체", "경유", "경유", "안지남"])
    P_ = all_paths(m, n)
    tot = len(P_)
    v = sum(1 for path in P_ if p in path)
    assert v == via(m, n, p)
    if kind == "전체":
        ans = tot
        txt = "A지점에서 B지점까지 최단 거리로 가는 경우의 수는?"
        why = "오른쪽 %d칸, 위쪽 %d칸을 나열하는 것이므로 %s." % (m, n, wt(m, n))
        pts = ()
        wrong = [comb(m + n, m - 1), factorial(m + n) // factorial(m), m * n, comb(m + n + 1, m), (m + 1) * (n + 1), tot - 1, comb(m + n - 1, m)]
    elif kind == "경유":
        ans = v
        txt = "A지점에서 P지점을 거쳐 B지점까지 최단 거리로 가는 경우의 수는?"
        a1, a2 = comb(p[0] + p[1], p[0]), comb(m - p[0] + n - p[1], m - p[0])
        why = "A → P: %s가지, P → B: %s가지이므로 %d × %d = %d." % (wt(p[0], p[1]), wt(m - p[0], n - p[1]), a1, a2, ans)
        pts = (("P", p),)
        wrong = [a1 + a2, tot, tot - v, a1, a2, v + a1, v * 2]
    else:
        ans = tot - v
        txt = "A지점에서 B지점까지 최단 거리로 갈 때, P지점을 거치지 않고 가는 경우의 수는?"
        a1, a2 = comb(p[0] + p[1], p[0]), comb(m - p[0] + n - p[1], m - p[0])
        why = "전체 %s가지에서 P를 거치는 %d × %d = %d가지를 빼면 %d." % (wt(m, n), a1, a2, v, ans)
        pts = (("P", p),)
        wrong = [v, tot, tot - a1 - a2, tot - a1, tot - a2, a1 + a2, ans + 1]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="그림과 같이 바둑판 모양의 도로망이 있다. " + txt, figure=grid_svg(m, n, pts), choices=ch, answer=an, why=why,
                topic="최단 경로의 수", level="중")


def q7(r):
    n = r.randint(5, 7)
    kind = r.choice(["문자2", "문자3", "숫자홀", "숫자짝", "문자22"])
    if kind.startswith("문자"):
        L = "ABCDEFG"[:n]
        items = L
        if kind == "문자2":
            a, b = r.sample(L, 2)
            ok = lambda t: t.index(a) < t.index(b)
            txt = "%s %s보다 앞에 오도록" % (jo(a, "이", "가"), b); div = 2; note = "%s, %s 같은 문자로 보면" % (a, jo(b, "을", "를")); form = "[[%d!/2!]]" % n
        elif kind == "문자3":
            a, b, c = r.sample(L, 3)
            ok = lambda t: t.index(a) < t.index(b) < t.index(c)
            txt = "%s, %s, %s 이 순서대로 오도록" % (a, b, jo(c, "이", "가")); div = 6; note = "%s, %s, %s 같은 문자로 보면" % (a, b, jo(c, "을", "를")); form = "[[%d!/3!]]" % n
        else:
            a, b, c, d = r.sample(L, 4)
            ok = lambda t: t.index(a) < t.index(b) and t.index(c) < t.index(d)
            txt = "%s %s보다 앞에 오고, %s %s보다 앞에 오도록" % (jo(a, "이", "가"), b, jo(c, "이", "가"), d); div = 4; note = "%s, %s 같은 문자로, %s, %s 또 다른 같은 문자로 보면" % (a, jo(b, "을", "를"), c, jo(d, "을", "를")); form = "[[%d!/2! × 2!]]" % n
        head = "%d개의 문자 %s 모두 일렬로 나열할 때, " % (n, jo(spell(L), "을", "를"))
    else:
        items = "1234567"[:n]
        par = 1 if kind == "숫자홀" else 0
        sel = [ch for ch in items if int(ch) % 2 == par]
        ok = lambda t: [ch for ch in t if int(ch) % 2 == par] == sel
        txt = "%s끼리는 작은 수부터 차례로 오도록" % ("홀수" if par else "짝수")
        div = factorial(len(sel)); note = "%s %d개를 같은 것으로 보면" % ("홀수" if par else "짝수", len(sel)); form = "[[%d!/%d!]]" % (n, len(sel))
        head = "%d개의 숫자 %s 모두 일렬로 나열할 때, " % (n, jo(spell(items), "을", "를"))
    ans = sum(1 for t in permutations(items) if ok(t))
    assert ans == factorial(n) // div
    wrong = [factorial(n), factorial(n - 1), factorial(n) // (div * 2), factorial(n) // 2 if div != 2 else factorial(n) // 6, factorial(n - 2) * 2, ans + factorial(n - 2), factorial(n) // n]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=head + txt + " 나열하는 경우의 수는?", choices=ch, answer=an,
                why="순서가 정해진 것은 자리만 정하면 되므로 %s %s = %d." % (note, form, ans), topic="순서가 정해진 나열", level="중")


def q8(r):
    while True:
        k, n = r.randint(3, 4), r.randint(3, 5)
        X, Y = list(range(1, k + 1)), list(range(1, n + 1))
        fs_ = list(product(Y, repeat=k))
        kind = r.choice(["전체", "고정", "다름", "짝합", "이상", "곱홀"])
        if kind == "전체":
            ok = lambda f: True; txt = "X에서 Y로의 함수 f의 개수는?"; form = n ** k
            why = "X의 원소 %d개 각각에 Y의 원소 %d개 중 하나를 대응시키므로 %s = %d^%d." % (k, n, nPi(n, k), n, k)
        elif kind == "고정":
            a = r.choice(Y)
            ok = lambda f: f[0] == a; txt = "f(1) = %d인 함수 f의 개수는?" % a; form = n ** (k - 1)
            why = "f(1)은 정해졌고 나머지 %d개의 원소에 각각 %d가지이므로 %d^%d." % (k - 1, n, n, k - 1)
        elif kind == "다름":
            ok = lambda f: f[0] != f[1]; txt = "f(1) ≠ f(2)인 함수 f의 개수는?"; form = n * (n - 1) * n ** (k - 2)
            why = "f(1), f(2)를 서로 다르게 정하는 방법 %d × %d가지, 나머지는 각각 %d가지." % (n, n - 1, n)
        elif kind == "짝합":
            ok = lambda f: (f[0] + f[1]) % 2 == 0; txt = "f(1) + f(2)의 값이 짝수인 함수 f의 개수는?"
            ev, od = n // 2, n - n // 2
            form = (ev * ev + od * od) * n ** (k - 2)
            why = "f(1), f(2)가 모두 짝수(%d × %d) 또는 모두 홀수(%d × %d), 나머지는 각각 %d가지." % (ev, ev, od, od, n)
        elif kind == "이상":
            if n < k:
                continue
            ok = lambda f: all(f[i] >= i + 1 for i in range(k)); txt = "X의 모든 원소 x에 대하여 f(x) ≥ x인 함수 f의 개수는?"
            form = 1
            for i in range(k):
                form *= n - i
            why = "f(1)은 %d가지, f(2)는 %d가지, …처럼 f(x)는 (%d − x + 1)가지이므로 곱한다." % (n, n - 1, n)
        else:
            od = n - n // 2
            ok = lambda f: all(v % 2 for v in f); txt = "f(1) × f(2) × … × f(%d)의 값이 홀수인 함수 f의 개수는?" % k; form = od ** k
            why = "함숫값이 모두 홀수이어야 하므로 %s = %d^%d." % (nPi(od, k), od, k)
        ans = sum(1 for f in fs_ if ok(f))
        assert ans == form
        if ans >= 8:
            break
    wrong = [k ** n, n ** k, n ** (k - 1), factorial(n) // factorial(n - k) if n >= k else n * k, n * k, ans + n, ans - n, n ** k - ans]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="두 집합 X = {%s}, Y = {%s}에 대하여 %s" % (spell(map(str, X)), spell(map(str, Y)), txt), choices=ch, answer=an,
                why=why + " 따라서 %d." % ans, topic="함수의 개수(중복순열)", level="중")


def q9(r):
    while True:
        cs = [r.randint(1, 3) for _ in range(3)]
        zero = r.random() < 0.3
        L = r.choice([3, 4])
        if not (L + 1 <= sum(cs) <= 6 and max(cs) >= 2):
            continue
        base = "012" if zero else "123"
        cards = "".join(base[i] * c for i, c in enumerate(cs))
        nums = {t for t in permutations(cards, L) if t[0] != "0"}
        ans = len(nums)
        # 독립 검산: 사용하는 숫자 개수 조합마다 같은 것이 있는 순열을 더한다
        chk = 0
        for sub in set(combinations(sorted(cards), L)):
            a_ = multi("".join(sub))
            if "0" in sub:
                rest = list(sub); rest.remove("0")
                a_ -= multi("".join(rest))
            chk += a_
        assert chk == ans
        if ans >= 10:
            break
    prompt = "%d장의 숫자 카드 %s 중에서 %d장을 택해 일렬로 나열하여 만들 수 있는 %s 자연수의 개수는?" % (len(cards), spell(cards), L, "세 자리" if L == 3 else "네 자리")
    subs = sorted(set(combinations(sorted(cards), L)))
    def cnt_sub(sub):
        a_ = multi("".join(sub))
        if "0" in sub:
            rest = list(sub); rest.remove("0")
            a_ -= multi("".join(rest))
        return a_
    parts = ["{%s} → %d" % (spell(sub), cnt_sub(sub)) for sub in subs]
    assert sum(cnt_sub(sub) for sub in subs) == ans
    why = "택하는 %d장의 구성에 따라 나누어 같은 것이 있는 순열의 수를 더한다%s. %s. 합은 %d." % (L, " (0이 맨 앞에 오는 경우는 뺀다)" if zero else "", ", ".join(parts), ans)
    wrong = [multi(cards), factorial(len(cards)) // factorial(len(cards) - L), 3 ** L, ans + 3, ans - 3, ans + 6, ans - 6, comb(len(cards), L) * factorial(L)]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="같은 것이 있는 순열(일부를 택함)", level="중상")


def q10(r):
    while True:
        d, L = r.choice([(3, 4), (3, 5), (4, 4), (3, 6), (4, 5), (2, 6), (2, 7)])
        D = list(range(1, d + 1))
        T = list(product(D, repeat=L))
        kind = r.choice(["포함1", "둘다", "정확히", "모두", "정확히"] if d > 2 else ["포함1", "정확히", "모두"])
        x = r.choice(D)
        if kind == "포함1":
            ok = lambda t: x in t; form = d ** L - (d - 1) ** L
            txt = "숫자 %d%s 적어도 한 번 사용한 수의 개수는?" % (x, "을" if BAT[str(x)] else "를")
            why = "전체 %d^%d = %d에서 %d%s 쓰지 않은 %d^%d = %s 빼면 %d." % (d, L, d ** L, x, "을" if BAT[str(x)] else "를", d - 1, L, jo((d - 1) ** L, "을", "를"), form)
        elif kind == "둘다":
            y = r.choice([v for v in D if v != x])
            ok = lambda t: x in t and y in t; form = d ** L - 2 * (d - 1) ** L + (d - 2) ** L
            txt = "숫자 %d%s %d%s 모두 사용한 수의 개수는?" % (min(x, y), "과" if BAT[str(min(x, y))] else "와", max(x, y), "을" if BAT[str(max(x, y))] else "를")
            why = "전체 %d에서 한 숫자를 쓰지 않은 경우 %d × 2를 빼고, 둘 다 쓰지 않은 경우 %d%s 더하면 %d." % (d ** L, (d - 1) ** L, (d - 2) ** L, "을" if BAT[str((d - 2) ** L)[-1]] else "를", form)
        elif kind == "정확히":
            c = r.choice([2, 3]) if L >= 5 else 2
            ok = lambda t: t.count(x) == c; form = comb(L, c) * (d - 1) ** (L - c)
            txt = "숫자 %d%s 정확히 %d번 사용한 수의 개수는?" % (x, "을" if BAT[str(x)] else "를", c)
            why = "%d%s 놓일 자리 %s = %d가지, 나머지 %d자리는 각각 %d가지이므로 %d × %d^%d = %d." % (x, "이" if BAT[str(x)] else "가", nC(L, c), comb(L, c), L - c, d - 1, comb(L, c), d - 1, L - c, form)
        else:
            ok = lambda t: len(set(t)) == d
            form = sum((-1) ** i * comb(d, i) * (d - i) ** L for i in range(d + 1))
            txt = "%d개의 숫자를 모두 적어도 한 번씩 사용한 수의 개수는?" % d
            why = "전체 %d^%d = %d에서 쓰지 않는 숫자가 있는 경우를 빼면(겹치는 경우는 다시 더한다) %d." % (d, L, d ** L, form)
        ans = sum(1 for t in T if ok(t))
        assert ans == form
        if ans >= 10:
            break
    prompt = "%d개의 숫자 %s 중에서 중복을 허락하여 %d개를 택해 일렬로 나열하여 만든 %d자리 자연수 중에서 %s" % (d, spell(map(str, D)), L, L, txt)
    wrong = [d ** L, (d - 1) ** L, d ** L - ans, d ** (L - 1), comb(L, 2) * d ** (L - 2), ans + d, ans - d, L * (d - 1) ** (L - 1)]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an, why=why, topic="중복순열(여사건·조건)", level="상")


def two_pts(r, m, n):
    """P → Q 순서로 둘 다 지날 수 있는 두 격자점"""
    while True:
        p, q = pick_pt(r, m, n), pick_pt(r, m, n)
        if p != q and p[0] <= q[0] and p[1] <= q[1] and (q[0] - p[0]) + (q[1] - p[1]) >= 2 and 0 < p[0] and p[1] < n and q[0] < m and 0 < q[1]:
            return p, q


def q11(r):
    m, n = r.choice([(4, 3), (4, 4), (5, 3), (5, 4), (4, 3), (5, 3)])
    p, q = two_pts(r, m, n)
    P_ = all_paths(m, n)
    tot = len(P_)
    vp, vq = via(m, n, p), via(m, n, q)
    vpq = comb(p[0] + p[1], p[0]) * comb(q[0] - p[0] + q[1] - p[1], q[0] - p[0]) * comb(m - q[0] + n - q[1], m - q[0])
    assert vpq == sum(1 for t in P_ if p in t and q in t)
    kind = r.choice(["P만", "적어도", "둘다안", "Q만"])
    if kind == "P만":
        ans = sum(1 for t in P_ if p in t and q not in t); form = vp - vpq
        txt = "P지점은 거치고 Q지점은 거치지 않는 경우의 수는?"
        why = "P를 거치는 경우 %d가지에서 P, Q를 모두 거치는 %d가지를 빼면 %d." % (vp, vpq, form)
    elif kind == "Q만":
        ans = sum(1 for t in P_ if q in t and p not in t); form = vq - vpq
        txt = "Q지점은 거치고 P지점은 거치지 않는 경우의 수는?"
        why = "Q를 거치는 경우 %d가지에서 P, Q를 모두 거치는 %d가지를 빼면 %d." % (vq, vpq, form)
    elif kind == "적어도":
        ans = sum(1 for t in P_ if p in t or q in t); form = vp + vq - vpq
        txt = "P지점과 Q지점 중 적어도 한 곳을 거치는 경우의 수는?"
        why = "P를 거치는 %d가지, Q를 거치는 %d가지, 둘 다 거치는 %d가지이므로 %d + %d − %d = %d." % (vp, vq, vpq, vp, vq, vpq, form)
    else:
        ans = sum(1 for t in P_ if p not in t and q not in t); form = tot - vp - vq + vpq
        txt = "P지점과 Q지점을 모두 거치지 않는 경우의 수는?"
        why = "전체 %d가지에서 P 또는 Q를 거치는 %d + %d − %d = %d가지를 빼면 %d." % (tot, vp, vq, vpq, vp + vq - vpq, form)
    assert ans == form
    wrong = [vp, vq, vpq, vp + vq, tot - vp - vq, tot - vp, tot - vq, tot - vpq, vp + vq - vpq, vp - vpq, vq - vpq, tot]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="그림과 같은 바둑판 모양의 도로망에서 A지점에서 B지점까지 최단 거리로 갈 때, " + txt, figure=grid_svg(m, n, (("P", p), ("Q", q))),
                choices=ch, answer=an, why=why, topic="최단 경로의 수(수능형)", level="상")


def q12(r):
    while True:
        cs = r.choice([(2, 2, 2), (3, 2, 1), (3, 2, 2), (2, 2, 1, 1), (3, 3, 1), (3, 1, 1, 1), (4, 2, 1), (2, 2, 2, 1), (3, 2, 1, 1), (4, 1, 1, 1)])
        s = "".join("abcd"[i] * c for i, c in enumerate(cs))
        A = arrs(s)
        kind = r.choice(["a안이웃", "모두안이웃", "a안b이웃"])
        na = cs[0]
        adj = lambda t, x: any(t[i] == x and t[i + 1] == x for i in range(len(t) - 1))
        if kind == "a안이웃":
            ans = sum(1 for t in A if not adj(t, "a"))
            rest = s[na:]
            form = multi(rest) * comb(len(rest) + 1, na)
            txt = "a끼리는 어느 것도 서로 이웃하지 않도록 나열하는 경우의 수는?"
            why = "a를 뺀 %d개를 먼저 나열하면 %d가지, 그 사이사이와 양 끝 %d곳 중 %d곳에 a를 넣으면 %s = %d가지이므로 %d × %d = %d." % (
                len(rest), multi(rest), len(rest) + 1, na, nC(len(rest) + 1, na), comb(len(rest) + 1, na), multi(rest), comb(len(rest) + 1, na), form)
            assert ans == form
        elif kind == "모두안이웃":
            if max(cs) > 2 or cs.count(2) < 2:
                continue
            ans = sum(1 for t in A if not any(t[i] == t[i + 1] for i in range(len(t) - 1)))
            # 독립 검산: 포함배제 (같은 문자 2개를 묶는 집합마다)
            dbl = [ch for ch in set(s) if s.count(ch) == 2]
            form = 0
            for k in range(len(dbl) + 1):
                for sub in combinations(dbl, k):
                    t_ = s
                    for ch in sub:
                        t_ = t_.replace(ch, "", 1).replace(ch, ch.upper())
                    form += (-1) ** k * multi(t_)
            assert ans == form
            txt = "같은 문자끼리는 서로 이웃하지 않도록 나열하는 경우의 수는?"
            why = "전체 %d가지에서 같은 문자가 이웃하는 경우를 빼고 겹친 경우를 다시 더하면(포함과 배제) %d." % (len(A), ans)
        else:
            if cs[1] < 2:
                continue
            ans = sum(1 for t in A if not adj(t, "a") and ("b" * cs[1]) in "".join(t))
            rest = "B" + s[na + cs[1]:]
            form = multi(rest) * comb(len(rest) + 1, na)
            assert ans == form
            txt = "b끼리는 모두 이웃하고 a끼리는 어느 것도 서로 이웃하지 않도록 나열하는 경우의 수는?"
            why = "b %d개를 한 묶음으로 보고 a를 뺀 %d개를 나열하면 %d가지, 사이사이와 양 끝 %d곳 중 %d곳에 a를 넣으면 %d가지이므로 %d." % (
                cs[1], len(rest), multi(rest), len(rest) + 1, na, comb(len(rest) + 1, na), form)
        if 6 <= ans < len(A):
            break
    wrong = [len(A), len(A) - ans, multi(s[na:]) * factorial(na), ans * 2, ans // 2 if ans % 2 == 0 else ans + 12, multi(s[na:]) * comb(len(s) - na, na), ans + multi(s[na:]), multi(s[na:])]
    ch, an = mcq(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%d개의 문자 %s 모두 일렬로 나열할 때, %s" % (len(s), jo(spell(s), "을", "를"), txt), choices=ch, answer=an, why=why,
                topic="같은 것이 있는 순열(이웃하지 않음)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        cs = [r.randint(1, 3) for _ in range(3)]
        if sum(cs) != 6:
            continue
        base = r.choice(["123", "124", "235", "134", "245", "346", "125", "012", "013"])
        s = "".join(base[i] * c for i, c in enumerate(cs))
        nums = [t for t in arrs(s) if t[0] != "0"]
        kind = r.choice(["홀수", "짝수"])
        par = 1 if kind == "홀수" else 0
        ans = sum(1 for t in nums if int(t[-1]) % 2 == par)
        chk = 0
        for last in set(s):
            if int(last) % 2 != par:
                continue
            rest = s.replace(last, "", 1)
            chk += multi(rest)
            if "0" in rest:
                chk -= multi(rest.replace("0", "", 1))
        assert chk == ans
        if 5 <= ans < len(nums):
            break
    return dict(type="short", prompt="6개의 숫자 %s 모두 일렬로 나열하여 만들 수 있는 여섯 자리 자연수 중에서 %s의 개수를 구하시오." % (jo(spell(s), "을", "를"), kind),
                answer=str(ans), accept=[str(ans), "%d개" % ans, "%d가지" % ans], unit="개",
                why="일의 자리에 오는 %s 숫자별로 나머지 5개를 나열하는 같은 것이 있는 순열의 수를 더하면 %d%s." % (kind, ans, " (0이 맨 앞에 오는 경우는 뺀다)" if "0" in s else ""),
                topic="같은 것이 있는 순열(자연수)", level="중")


def s14(r):
    while True:
        w = r.choice(WORDS)
        s = "".join(sorted(w))
        vs = "".join(ch for ch in s if ch in VOW)
        co = "".join(ch for ch in s if ch not in VOW)
        if len(vs) < 2 or len(co) < 2 or len(s) > 7:
            continue
        kind = r.choice(["모음이웃", "양끝자음"])
        A = arrs(s)
        if kind == "모음이웃":
            ans = 0
            for t in A:
                idx = [i for i, ch in enumerate(t) if ch in VOW]
                ans += idx[-1] - idx[0] == len(idx) - 1
            a1, a2 = multi(co + "#"), multi(vs)
            assert ans == a1 * a2
            txt = "모음끼리 모두 이웃하도록 나열하는 경우의 수"
            model = ("모음 %s %d개를 한 묶음으로 생각하면 자음 %s %s 묶음 1개, 모두 %d개를 나열하는 경우의 수는 %d. "
                     "묶음 안에서 모음 %d개를 나열하는 경우의 수는 %d. 따라서 %d × %d = %d.") % (spell(vs), len(vs), spell(co), "와" , len(co) + 1, a1, len(vs), a2, a1, a2, ans)
            rub = [("모음을 한 묶음으로 보고 묶음과 자음을 나열하는 경우의 수 %d%s 구함" % (a1, "을" if BAT[str(a1)[-1]] else "를"), 3),
                   ("묶음 안에서 모음을 나열하는 경우의 수 %d%s 구함" % (a2, "을" if BAT[str(a2)[-1]] else "를"), 3), ("답 %d" % ans, 2)]
            kp = ["묶음과 자음 나열 %d가지" % a1, "모음 나열 %d가지" % a2, "%d" % ans]
        else:
            ans = sum(1 for t in A if t[0] not in VOW and t[-1] not in VOW)
            # 독립 검산: 양 끝에 오는 자음 쌍(순서 있음)마다 나머지를 나열
            chk = 0
            for a_, b_ in set(permutations(co, 2)):
                rest = s.replace(a_, "", 1).replace(b_, "", 1)
                chk += multi(rest)
            assert chk == ans
            ends = len(set(permutations(co, 2)))
            cases = ", ".join("%s○…○%s → %d가지" % (a_, b_, multi(s.replace(a_, "", 1).replace(b_, "", 1))) for a_, b_ in sorted(set(permutations(co, 2))))
            txt = "양 끝에 모두 자음이 오도록 나열하는 경우의 수"
            model = ("양 끝에 오는 자음을 정하는 방법은 (왼쪽, 오른쪽) 순서쌍으로 %d가지이다. 각 경우에 나머지 %d개의 문자를 가운데에 나열하는 경우의 수(같은 것이 있는 순열)를 구하면 %s. 모두 더하면 %d."
                     ) % (ends, len(s) - 2, cases, ans)
            rub = [("양 끝에 오는 자음의 경우를 나눔(%d가지)" % ends, 3), ("각 경우 가운데 %d개를 같은 것이 있는 순열로 나열하는 수를 구함" % (len(s) - 2), 3), ("답 %d" % ans, 2)]
            kp = ["양 끝 자음 %d가지 경우" % ends, "가운데 %d개 나열" % (len(s) - 2), "%d" % ans]
        if 4 <= ans < len(A):
            break
    return dict(type="essay", prompt="%s의 %d개의 문자를 모두 일렬로 나열할 때, %s를 구하시오. (풀이 과정을 쓰시오.)" % (spell(w), len(w), txt), h=48,
                answer=str(ans), model=model, keyPoints=kp, rubric=[{"text": t, "points": p} for t, p in rub], topic="같은 것이 있는 순열(조건)", level="중상")


def s15(r):
    while True:
        d = r.randint(3, 5)
        D = list(range(0, d + 1))
        L = r.choice([3, 4])
        nums = [t for t in product(D, repeat=L) if t[0] != 0]
        val = lambda t: int("".join(map(str, t)))
        tot = len(nums)
        assert tot == d * (d + 1) ** (L - 1)
        kind = r.choice(["짝수", "홀수", "미만", "포함"])
        if kind in ("짝수", "홀수"):
            par = 0 if kind == "짝수" else 1
            e = len([x for x in D if x % 2 == par])
            ans2 = sum(1 for t in nums if t[-1] % 2 == par); form = d * (d + 1) ** (L - 2) * e
            t2 = "(1)의 자연수 중에서 %s의 개수를 구하시오." % kind
            m2 = "일의 자리는 %s %d가지, 맨 앞자리는 0이 아닌 %d가지, 나머지 %d자리는 각각 %d가지이므로 %d × %s × %d = %d." % (kind, e, d, L - 2, d + 1, d, pw(d + 1, L - 2), e, form)
            r2 = "일의 자리 %d가지, 맨 앞자리 %d가지, 나머지 자리 %d가지씩임을 밝힘" % (e, d, d + 1)
        elif kind == "미만":
            top = r.randint(2, d)
            th = top * 10 ** (L - 1)
            ans2 = sum(1 for t in nums if val(t) < th); form = (top - 1) * (d + 1) ** (L - 1)
            t2 = "(1)의 자연수 중에서 %d보다 작은 수의 개수를 구하시오." % th
            m2 = "맨 앞자리는 1부터 %d까지 %d가지, 나머지 %d자리는 각각 %d가지이므로 %d × %d^%d = %d." % (top - 1, top - 1, L - 1, d + 1, top - 1, d + 1, L - 1, form)
            r2 = "맨 앞자리 %d가지, 나머지 자리 %d가지씩임을 밝힘" % (top - 1, d + 1)
        else:
            ans2 = sum(1 for t in nums if 0 in t); form = tot - d ** L
            t2 = "(1)의 자연수 중에서 숫자 0을 적어도 한 번 사용한 수의 개수를 구하시오."
            m2 = "0을 한 번도 쓰지 않은 수는 %d^%d = %d개이므로 %d − %d = %d." % (d, L, d ** L, tot, d ** L, form)
            r2 = "0을 쓰지 않은 수의 개수 %d^%d = %d%s 구함" % (d, L, d ** L, "을" if BAT[str(d ** L)[-1]] else "를")
        assert ans2 == form
        if 0 < ans2 < tot:
            break
    Lk = "세 자리" if L == 3 else "네 자리"
    prompt = ("%d개의 숫자 %s 중에서 중복을 허락하여 %d개를 택해 일렬로 나열하여 %s 자연수를 만들려고 한다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 만들 수 있는 %s 자연수의 개수를 구하시오.\n(2) %s") % (d + 1, spell(map(str, D)), L, Lk, Lk, t2)
    return dict(type="essay", prompt=prompt, h=60, answer="(1) %d (2) %d" % (tot, ans2),
                model="(1) 맨 앞자리에는 0이 올 수 없으므로 %d가지, 나머지 %d자리는 각각 %d가지이므로 %d × %s = %d × %d^%d = %d. (2) %s"
                      % (d, L - 1, d + 1, d, nPi(d + 1, L - 1), d, d + 1, L - 1, tot, m2),
                keyPoints=["맨 앞자리에 0이 올 수 없음", "(1) %d" % tot, "(2) %d" % ans2],
                rubric=[{"text": "(1) 맨 앞자리 %d가지, 나머지 자리는 중복순열 %d^%d임을 밝힘" % (d, d + 1, L - 1), "points": 3}, {"text": "(1) %d" % tot, "points": 2},
                        {"text": "(2) " + r2, "points": 3}, {"text": "(2) %d" % ans2, "points": 2}],
                topic="중복순열(자연수의 개수)", level="상")


def s16(r):
    m, n = r.choice([(4, 3), (4, 4), (5, 3), (5, 4)])
    p, q = two_pts(r, m, n)
    P_ = all_paths(m, n)
    tot = len(P_)
    vp, vq = via(m, n, p), via(m, n, q)
    a1, a2 = comb(p[0] + p[1], p[0]), comb(m - p[0] + n - p[1], m - p[0])
    mid, a3 = comb(q[0] - p[0] + q[1] - p[1], q[0] - p[0]), comb(m - q[0] + n - q[1], m - q[0])
    vpq = a1 * mid * a3
    assert vp == sum(1 for t in P_ if p in t) and vpq == sum(1 for t in P_ if p in t and q in t) and vq == sum(1 for t in P_ if q in t)
    kind = r.choice(["P만", "둘다안"])
    if kind == "P만":
        ans2 = sum(1 for t in P_ if p in t and q not in t)
        assert ans2 == vp - vpq
        t2 = "P지점은 거치고 Q지점은 거치지 않고 가는 경우의 수를 구하시오."
        m2 = "P, Q를 모두 거치는 경우의 수는 A → P → Q → B 순서로 %d × %d × %d = %d. 따라서 %d − %d = %d." % (a1, mid, a3, vpq, vp, vpq, ans2)
        rub2 = [("(2) P, Q를 모두 거치는 경우의 수 %d × %d × %d = %d" % (a1, mid, a3, vpq), 5), ("(2) %d − %d = %d" % (vp, vpq, ans2), 4)]
    else:
        ans2 = sum(1 for t in P_ if p not in t and q not in t)
        assert ans2 == tot - vp - vq + vpq
        t2 = "P지점과 Q지점을 모두 거치지 않고 가는 경우의 수를 구하시오."
        m2 = ("전체 경우의 수는 %s, Q를 거치는 경우의 수는 %d, P, Q를 모두 거치는 경우의 수는 %d × %d × %d = %d. "
              "P 또는 Q를 거치는 경우의 수는 %d + %d − %d = %d이므로 %d − %d = %d.") % (wt(m, n), vq, a1, mid, a3, vpq, vp, vq, vpq, vp + vq - vpq, tot, vp + vq - vpq, ans2)
        rub2 = [("(2) 전체 %d가지, Q를 거치는 %d가지를 구함" % (tot, vq), 3), ("(2) P, Q를 모두 거치는 경우의 수 %d" % vpq, 3),
                ("(2) %d − (%d + %d − %d) = %d" % (tot, vp, vq, vpq, ans2), 3)]
    prompt = ("그림과 같은 바둑판 모양의 도로망에서 A지점에서 B지점까지 최단 거리로 가려고 한다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) P지점을 거쳐 가는 경우의 수를 구하시오.\n(2) %s") % t2
    return dict(type="essay", prompt=prompt, figure=grid_svg(m, n, (("P", p), ("Q", q))), h=66, answer="(1) %d (2) %d" % (vp, ans2),
                model="(1) A → P는 %s가지, P → B는 %s가지이므로 %d × %d = %d. (2) %s"
                      % (wt(p[0], p[1]), wt(m - p[0], n - p[1]), a1, a2, vp, m2),
                keyPoints=["A → P %d가지, P → B %d가지" % (a1, a2), "(1) %d" % vp, "P, Q 모두 거치는 경우 %d" % vpq, "(2) %d" % ans2],
                rubric=[{"text": "(1) A → P %d가지, P → B %d가지를 같은 것이 있는 순열로 구함" % (a1, a2), "points": 3}, {"text": "(1) %d × %d = %d" % (a1, a2, vp), "points": 2}]
                       + [{"text": t, "points": pt} for t, pt in rub2],
                topic="최단 경로의 수(포함과 배제)", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, GEN)
