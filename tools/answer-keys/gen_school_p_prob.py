#!/usr/bin/env python3
"""확통-01 「확률의 뜻과 활용」(p-prob) ③ 응용·심화 — 학교 시험형(선택형 12 + 서답 1 + 서술 3 = 100점) 회차 생성기.

· 원장님이 고른 초안(p-prob-03-v03 PDF)과 같은 구성·난이도 흐름: 1~12 선택형(하→상), 서답형 1, 서술형 2~4(최상).
· 모든 정답은 코드가 직접 계산한다(분수는 Fraction, 경우의 수는 전수 조사로 한 번 더 확인).
· 보기 5개는 서로 다르고, 정답은 꼭 하나만 들어간다(assert).
· 기존 1~20회(예전 10문항 형식)는 이미 인쇄·채점에 쓰이고 있어서 건드리지 않고 21~40회로 만든다.

  python3 tools/answer-keys/gen_school_p_prob.py [출력폴더]
"""
import json, os, random, sys, itertools
from fractions import Fraction as F
from math import comb, factorial

UNIT, TAG, TITLE, GRADE = "p-prob", "확통-01", "확률의 뜻과 활용", "확률과 통계"
V0 = 20                      # 21회부터
HIDE = ["answer", "accept", "why", "model", "keyPoints", "rubric"]
PTS = [4, 4, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6]
CIRC = "①②③④⑤"


def fs(x):
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    s = "[[%d/%d]]" % (abs(x.numerator), x.denominator)
    return ("-" if x < 0 else "") + s


def plain(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def mc(r, ans, wrong, fmt=fs, keep_order=False):
    """정답 + 그럴듯한 오답 → 서로 다른 보기 5개(작은 값부터). 반환: (보기, 정답 번호)"""
    seen, opts = {ans}, [ans]
    for w in wrong:
        if w not in seen and (not isinstance(w, F) or 0 < w <= 1 or ans > 1):
            seen.add(w); opts.append(w)
        if len(opts) == 5:
            break
    if isinstance(ans, F):                  # 모자라면 정답 근처 분수로 채운다 (0과 1 사이)
        for d in (ans.denominator, ans.denominator * 2, 36, 60, 120):
            for k in range(1, d):
                for c in (ans + F(k, d), ans - F(k, d)):
                    if len(opts) < 5 and c not in seen and 0 < c < 1:
                        seen.add(c); opts.append(c)
            if len(opts) == 5:
                break
    else:
        k = 1
        while len(opts) < 5:
            for c in (ans + k, ans - k):
                if len(opts) < 5 and c not in seen and c > 0:
                    seen.add(c); opts.append(c)
            k += 1
    if not keep_order:
        opts.sort()
    assert len(set(opts)) == 5 and opts.count(ans) == 1
    return [fmt(o) for o in opts], str(opts.index(ans) + 1)


def Fr(*a):
    return F(*a)


# ------------------------------------------------------------------ 선택형
def q1(r):
    """사건·여사건·배반사건 — 옳지 않은 것"""
    while True:
        N = r.choice([8, 9, 10, 12])
        k = r.randint(N // 2 + 1, N - 2)
        m = r.choice([3, 4])
        S = set(range(1, N + 1))
        A = {x for x in S if x >= k}
        B = {x for x in S if x % 2 == 0}
        C = {x for x in S if x % m == 0}
        if A & C and len(A & C) <= 2:
            break
    st = [
        ("n(A∪B) = %d" % len(A | B), lambda: "n(A∪B) = %d" % (len(A | B) + 1)),
        ("P(A) = %s" % fs(F(len(A), N)), lambda: "P(A) = %s" % fs(F(len(A) + 1, N))),
        ("A의 여사건의 원소의 개수는 %d이다." % (N - len(A)), lambda: "A의 여사건의 원소의 개수는 %d이다." % (N - len(A) + 1)),
        ("A∩C = {%s}" % ", ".join(map(str, sorted(A & C))), lambda: "A∩C = {%s}" % ", ".join(map(str, sorted((A & C) | {min(A - C)})))),
    ]
    disj = not (B & C)
    st.append(("B와 C는 서로 배반사건이다." if disj else "B와 C는 서로 배반사건이 아니다.",
               lambda: "B와 C는 서로 배반사건이 아니다." if disj else "B와 C는 서로 배반사건이다."))
    bad = r.randrange(5)
    choices = [s[1]() if i == bad else s[0] for i, s in enumerate(st)]
    prompt = ("1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 임의로 한 장을 뽑는 시행에서 %d 이상의 수가 적힌 카드가 나오는 사건을 A, "
              "짝수가 적힌 카드가 나오는 사건을 B, %d의 배수가 적힌 카드가 나오는 사건을 C라 할 때, 다음 중 옳지 않은 것은?") % (N, N, k, m)
    why = "A = {%s}, B = {%s}, C = {%s}로 놓고 하나씩 확인한다." % tuple(", ".join(map(str, sorted(x))) for x in (A, B, C))
    return dict(type="mc", prompt=prompt, choices=choices, answer=str(bad + 1), why=why, topic="사건과 배반사건·여사건", level="하")


def q2(r):
    kind = r.choice(["차", "합"])
    pairs = list(itertools.product(range(1, 7), repeat=2))
    if kind == "차":
        d = r.choice([1, 2, 3, 4])
        cnt = sum(1 for a, b in pairs if abs(a - b) == d)
        txt = "나오는 두 눈의 수의 차가 %d일 확률은?" % d
        wrong = [F(6 - d, 36), F(cnt + 2, 36), F(cnt - 2, 36), F(1, 6), F(cnt + 1, 36)]
    else:
        s = r.choice([4, 5, 6, 8, 9, 10])
        cnt = sum(1 for a, b in pairs if a + b == s)
        txt = "나오는 두 눈의 수의 합이 %d일 확률은?" % s
        wrong = [F(cnt + 1, 36), F(cnt - 1, 36), F(cnt, 21), F(cnt + 2, 36), F(1, 6)]
    ans = F(cnt, 36)
    ch, a = mc(r, ans, wrong)
    return dict(type="mc", prompt="서로 다른 두 개의 주사위를 동시에 던질 때, " + txt, choices=ch, answer=a,
                why="조건을 만족시키는 순서쌍은 %d가지이므로 %s." % (cnt, plain(ans)), topic="수학적 확률", level="하")


def q3(r):
    T = r.choice([5, 8, 10])
    w = r.choice([x for x in range(1, T) if F(x, T) not in (F(1, 2),)])
    p = F(w, T)
    counts = []
    for n in (200, 500, 1000):
        c = round(n * p + r.choice([-1, 1]) * r.randint(max(1, n // 50), max(2, n // 25)))
        counts.append(max(1, min(n - 1, c)))
    counts.append(int(2000 * p))
    opts = sorted(set([w] + [x for x in range(1, T)]))
    wrong = [x for x in opts if x != w]
    r.shuffle(wrong)
    ch, a = mc(r, w, wrong, fmt=str)
    prompt = ("흰 공과 검은 공이 합하여 %d개 들어 있는 주머니에서 임의로 한 개의 공을 꺼내어 색을 확인하고 다시 넣는 시행을 반복하여 다음 표를 얻었다. "
              "시행 횟수가 커질수록 흰 공이 나온 상대도수가 일정한 값에 가까워진다고 할 때, 이 주머니에 들어 있는 흰 공의 개수로 가장 알맞은 것은?") % T
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                table={"head": ["시행 횟수", "200", "500", "1000", "2000"], "rows": [["흰 공이 나온 횟수"] + [str(c) for c in counts]]},
                why="상대도수는 %d ÷ 2000 = %s에 가까워진다. %d × %s = %d." % (counts[-1], plain(p), T, plain(p), w), topic="통계적 확률", level="하")


def q4(r):
    while True:
        qa, qb = r.choice([3, 4, 5]), r.choice([3, 4, 5, 6])
        a = F(r.randint(1, qa - 1), qa)
        b = F(r.randint(1, qb - 1), qb)
        den = qa * qb // __import__("math").gcd(qa, qb)
        if den < 4:
            continue
        x = F(r.randint(1, den - 1), den)               # P(A∩B)
        u = a + b - x
        if 0 < a < 1 and 0 < b < 1 and 0 < x < min(a, b) and u < 1 and x.denominator > 2 and u.denominator > 1:
            break
    c = 1 - x
    ch, an = mc(r, u, [a + b, 1 - u, a + b - c, x + F(1, den), u + F(1, den), c])
    prompt = "두 사건 A, B에 대하여 P(A) = %s, P(B) = %s, P(A^(C)∪B^(C)) = %s일 때, P(A∪B)의 값은?" % (fs(a), fs(b), fs(c))
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="A^(C)∪B^(C) = (A∩B)^(C)이므로 P(A∩B) = %s. P(A∪B) = %s + %s − %s = %s." % (plain(x), plain(a), plain(b), plain(x), plain(u)),
                topic="확률의 덧셈정리와 여사건", level="중")


def q5(r):
    n, k = r.choice([(n, k) for n in (5, 6, 7, 8) for k in (1, 2, 3) if k <= n - 3])
    names = "ABCDEFGH"[:n]
    fav = sum(1 for p in itertools.permutations(range(n)) if abs(p.index(0) - p.index(1)) == k + 1)
    ans = F(fav, factorial(n))
    assert ans == F(2 * (n - k - 1), n * (n - 1))
    ch, a = mc(r, ans, [F(n - k - 1, n * (n - 1)), F(2 * (n - k), n * (n - 1)), F(2 * (n - k - 2), n * (n - 1)), F(2, n), F(1, n)])
    prompt = "%s의 %d명이 임의로 일렬로 설 때, A와 B 사이에 %d명이 서게 될 확률은?" % (", ".join(names), n, k)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="A, B가 설 자리 쌍은 %d가지, A·B를 바꾸는 2가지, 나머지 %d명 %d!: %s." % (n - k - 1, n - 2, n - 2, plain(ans)),
                topic="순열을 이용한 확률", level="중")


def q6(r):
    n, k = r.choice([(n, k) for n in (7, 8, 9, 10) for k in (3, 4)] + [(6, 2), (7, 2)])
    ans = F(comb(n - 2, k - 1), comb(n, k))
    ch, a = mc(r, ans, [F(comb(n - 1, k - 1), comb(n, k)), F(comb(n - 2, k - 2), comb(n, k)), F(comb(n - 2, k), comb(n, k)), F(k, n), F(comb(n - 2, k - 1), comb(n - 1, k))])
    prompt = "A, B를 포함한 %d명의 학생 중에서 임의로 %d명의 대표를 뽑을 때, A는 뽑히고 B는 뽑히지 않을 확률은?" % (n, k)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="A를 뽑고 A, B를 뺀 %d명 중 %d명: %dC%d ÷ %dC%d = %s." % (n - 2, k - 1, n - 2, k - 1, n, k, plain(ans)),
                topic="조합을 이용한 확률", level="중")


BOGI_T = ["A ⊂ B이면 P(A) ≤ P(B)이다.", "P(A^(C)∪B^(C)) = 1 − P(A∩B)이다.", "P(A^(C)) = 1 − P(A)이다.",
          "A, B가 서로 배반사건이면 P(A∪B) = P(A) + P(B)이다.", "P(A∩B) ≤ P(A)이다."]
BOGI_F = ["P(A^(C)∪B^(C)) = 1 − P(A∪B)이다.", "P(A) + P(B) = 1이면 B는 A의 여사건이다.", "P(A∪B) = P(A) + P(B)이다.",
          "P(A∩B) = 0이면 A = ∅ 또는 B = ∅이다.", "P(A) = P(B)이면 A = B이다."]
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q7(r):
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0)])
    tp, fp = r.sample(BOGI_T, 3), r.sample(BOGI_F, 3)
    lines = [(tp if t else fp)[i] for i, t in enumerate(truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]
    r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="표본공간 S의 두 사건 A, B에 대하여 옳은 것만을 <보기>에서 있는 대로 고른 것은? (단, 표본공간의 각 근원사건이 일어날 가능성은 모두 같은 정도로 기대된다.)",
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=str(opts.index(key) + 1),
                why="거짓인 문장은 반례를 찾는다(예: 주사위 한 개를 던질 때 A = {1, 2, 3}, B = {4, 5, 6}).", topic="확률의 기본 성질", level="중")


def q8(r):
    N, d, k = r.choice([(N, d, k) for N in (8, 9, 10, 12, 15) for d in (2, 3) for k in (2, 3)])
    ans = 1 - F(comb(N - d, k), comb(N, k))
    ch, a = mc(r, ans, [F(comb(N - d, k), comb(N, k)), F(d * comb(N - d, k - 1), comb(N, k)), F(comb(d, k) if d >= k else 1, comb(N, k)), F(d, N), 1 - F(comb(N - d, k), comb(N, k)) + F(1, comb(N, k))])
    prompt = "%d개의 제품 중 %d개의 불량품이 섞여 있다. 이 중에서 임의로 %d개의 제품을 동시에 꺼낼 때, 불량품이 적어도 1개 포함될 확률은?" % (N, d, k)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="여사건: 모두 불량품이 아니다. 1 − %dC%d ÷ %dC%d = %s." % (N - d, k, N, k, plain(ans)), topic="여사건의 확률", level="중")


def q9(r):
    m, n, j = r.choice([(m, n, j) for m in (3, 4) for n in (3, 4, 5) for j in (2, 3) if j < n and j <= m and not (j == m == n)])
    funcs = list(itertools.product(range(n), repeat=m))
    fav = sum(1 for f in funcs if len(set(f)) == j)
    ans = F(fav, len(funcs))
    ch, a = mc(r, ans, [F(comb(n, j) * j ** m, n ** m), F(comb(n, j), n ** m), F(fav, n ** m) + F(comb(n, j), n ** m), F(j, n), 1 - ans])
    X = ", ".join(map(str, range(1, m + 1))); Y = ", ".join(map(str, range(1, n + 1)))
    prompt = "두 집합 X = {%s}, Y = {%s}에 대하여 X에서 Y로의 모든 함수 f 중에서 임의로 하나를 택할 때, 치역의 원소의 개수가 %d일 확률은?" % (X, Y, j)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="전체 %d^(%d) = %d개, 치역의 원소가 %d개인 함수 %d개: %s." % (n, m, n ** m, j, fav, plain(ans)), topic="함수의 개수와 확률", level="중상")


def grid_svg(a, b, p, q):
    W, H, s, o = 150, 110, min(130 // a, 90 // b), 10
    lines = []
    for i in range(a + 1):
        lines.append('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (o + i * s, o, o + i * s, o + b * s))
    for j in range(b + 1):
        lines.append('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (o, o + j * s, o + a * s, o + j * s))
    def pt(x, y, t, dx, dy):
        cx, cy = o + x * s, o + (b - y) * s
        return '<circle cx="%d" cy="%d" r="2.6" fill="#000"/><text x="%d" y="%d" font-size="11">%s</text>' % (cx, cy, cx + dx, cy + dy, t)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><g stroke="#000" stroke-width="1">%s</g>%s%s%s</svg>'
            % (o * 2 + a * s + 12, o * 2 + b * s + 6, o * 2 + a * s + 12, o * 2 + b * s + 6, "".join(lines), pt(0, 0, "A", -9, 12), pt(a, b, "B", 4, -3), pt(p, q, "P", 3, -3)))


def q10(r):
    a, b = r.choice([(4, 2), (4, 3), (5, 3), (3, 3), (5, 2), (6, 2), (6, 3), (4, 4)])
    p, q = r.randint(1, a - 1), r.randint(1, b - 1) if b > 1 else 0
    tot = comb(a + b, a)
    via = comb(p + q, p) * comb(a - p + b - q, a - p)
    ans = 1 - F(via, tot)
    ch, an = mc(r, ans, [F(via, tot), F(tot - via - 1, tot), F(tot - via + 1, tot), F(1, 2), 1 - F(via, tot + 1)])
    return dict(type="mc", prompt="오른쪽 그림과 같은 바둑판 모양의 도로망이 있다. A지점에서 B지점까지 최단 거리로 가는 경로 중에서 임의로 하나를 택할 때, 그 경로가 P지점을 지나지 않을 확률은?",
                figure=grid_svg(a, b, p, q), choices=ch, answer=an,
                why="전체 %d가지, P를 지나는 경로 %d × %d = %d가지이므로 1 − %s = %s." % (tot, comb(p + q, p), comb(a - p + b - q, a - p), via, plain(F(via, tot)), plain(ans)),
                topic="최단 경로와 확률", level="중상")


def q11(r):
    c = r.choice([1, 2, 3])
    t = r.choice([1, 1, 2])
    kind = r.choice(["허근", "실근"])
    pairs = list(itertools.product(range(1, 7), repeat=2))
    if kind == "허근":
        fav = sum(1 for a, b in pairs if t * t * a * a - 4 * c * b < 0); txt = "서로 다른 두 허근"
    else:
        fav = sum(1 for a, b in pairs if t * t * a * a - 4 * c * b > 0); txt = "서로 다른 두 실근"
    ans = F(fav, 36)
    ch, a = mc(r, ans, [1 - ans, F(fav + 1, 36), F(fav - 1, 36), F(fav + 3, 36), F(fav, 30)])
    cb = "b" if c == 1 else "%db" % c
    prompt = "한 개의 주사위를 두 번 던져서 나오는 눈의 수를 차례로 a, b라 할 때, x에 대한 이차방정식 x^2 + %sax + %s = 0이 %s을 가질 확률은?" % ("" if t == 1 else str(t), cb, txt)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="판별식 %sa^2 − %db %s 0을 만족시키는 (a, b)는 %d가지: %s." % ("" if t == 1 else str(t * t), 4 * c, "<" if kind == "허근" else ">", fav, plain(ans)),
                topic="이차방정식과 확률", level="상")


def q12(r):
    word = r.choice(["AABBCD", "AABBCC", "AAABCD", "AABBBC", "AABCDE", "AAABBC", "AABBC", "AAABB", "AABCD"])
    perms = set(itertools.permutations(word))
    fav = sum(1 for p in perms if p[0] == p[-1])
    ans = F(fav, len(perms))
    ch, a = mc(r, ans, [F(fav, len(perms)) * 2, F(fav + 6, len(perms)), 1 - ans, F(1, 5), F(fav, factorial(len(word)))])
    letters = ", ".join(word)
    return dict(type="mc", prompt="%d개의 문자 %s를 임의로 일렬로 나열할 때, 양 끝에 같은 문자가 올 확률은?" % (len(word), letters), choices=ch, answer=a,
                why="전체 %d가지, 양 끝이 같은 나열 %d가지이므로 %s." % (len(perms), fav, plain(ans)), topic="같은 것이 있는 순열과 확률", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    w, b, u = r.sample([3, 4, 5, 6], 3)
    T = w + b + u
    ans = F(comb(w, 3) + comb(b, 3) + comb(u, 3), comb(T, 3))
    return dict(type="short", prompt="흰 공 %d개, 검은 공 %d개, 파란 공 %d개가 들어 있는 주머니에서 임의로 3개의 공을 동시에 꺼낼 때, 꺼낸 공이 모두 같은 색일 확률을 구하시오." % (w, b, u),
                answer=plain(ans), accept=[fs(ans)], why="세 사건은 서로 배반: (%dC3 + %dC3 + %dC3) ÷ %dC3 = %s." % (w, b, u, T, plain(ans)),
                topic="배반사건의 확률의 덧셈", level="중")


def s14(r):
    n, k = r.choice([(5, 2), (5, 3), (6, 2), (6, 3), (6, 4), (4, 2)])
    kind = r.choice(["최솟값", "최댓값"])
    if kind == "최솟값":
        A, B = F(n - k + 1, n) ** 3, F(n - k, n) ** 3
        t1, t2 = "%d 이상" % k, "%d 이상" % (k + 1)
    else:
        A, B = F(k, n) ** 3, F(k - 1, n) ** 3
        t1, t2 = "%d 이하" % k, "%d 이하" % (k - 1)
    ans = A - B
    brute = F(sum(1 for t in itertools.product(range(1, n + 1), repeat=3) if (min(t) if kind == "최솟값" else max(t)) == k), n ** 3)
    assert brute == ans
    prompt = ("1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드가 들어 있는 상자에서 임의로 한 장의 카드를 꺼내어 수를 확인하고 다시 넣는 시행을 3번 반복할 때, "
              "꺼낸 카드에 적힌 수의 %s이 %d일 확률을 구하시오. (풀이 과정을 쓰시오.)") % (n, n, kind, k)
    return dict(type="essay", prompt=prompt, answer=plain(ans), h=48,
                model="%s이 %d이려면 세 수가 모두 %s이면서, 모두 %s인 경우는 아니어야 한다. %s − %s = %s." % (kind, k, t1, t2, plain(A), plain(B), plain(ans)),
                keyPoints=["세 수가 모두 %s일 확률 %s" % (t1, plain(A)), "모두 %s일 확률 %s" % (t2, plain(B)), "답 %s" % plain(ans)],
                rubric=[{"text": "세 수가 모두 %s일 확률 %s" % (t1, plain(A)), "points": 3}, {"text": "세 수가 모두 %s일 확률 %s" % (t2, plain(B)), "points": 3},
                        {"text": "두 확률의 차 %s" % plain(ans), "points": 2}],
                topic="최댓값·최솟값의 확률", level="중상")


def s15(r):
    while True:
        n, b = r.randint(3, 7), r.randint(2, 5)
        p2 = F(comb(n, 2), comb(n + b, 2))
        sols = [m for m in range(2, 60) if F(comb(m, 2), comb(m + b, 2)) == p2]
        if sols == [n] and p2.denominator > 2:
            break
    q = F(comb(n, 3) + comb(n, 2) * b, comb(n + b, 3))
    # n(n−1) / ((n+b)(n+b−1)) = p → p 분모·분자 정리한 이차방정식
    P, Q = p2.numerator, p2.denominator
    A2, A1, A0 = Q - P, -Q - P * (2 * b - 1), -P * b * (b - 1)
    g = abs(__import__("math").gcd(__import__("math").gcd(A2, A1), A0)) or 1
    A2, A1, A0 = A2 // g, A1 // g, A0 // g
    assert A2 * n * n + A1 * n + A0 == 0
    eq = "%dn^2 %s %dn %s %d = 0" % (A2, "−" if A1 < 0 else "+", abs(A1), "−" if A0 < 0 else "+", abs(A0))
    prompt = ("흰 공 n개와 검은 공 %d개가 들어 있는 주머니에서 임의로 2개의 공을 동시에 꺼낼 때, 꺼낸 2개의 공이 모두 흰 공일 확률이 %s이다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) n의 값을 구하시오.\n(2) 이 주머니에서 임의로 3개의 공을 동시에 꺼낼 때, 흰 공이 2개 이상 나올 확률을 구하시오.") % (b, fs(p2))
    return dict(type="essay", prompt=prompt, answer="(1) n = %d (2) %s" % (n, plain(q)), h=60,
                model="(1) nC2 ÷ (n+%d)C2 = %s에서 %s, n은 자연수이므로 n = %d. (2) (%dC3 + %dC2 × %d) ÷ %dC3 = %s." % (b, plain(p2), eq, n, n, n, b, n + b, plain(q)),
                keyPoints=["확률을 n에 대한 식으로", eq, "n = %d" % n, "(2) %s" % plain(q)],
                rubric=[{"text": "확률을 n에 대한 식 n(n−1) / ((n+%d)(n+%d)) 로 나타냄" % (b, b - 1), "points": 3},
                        {"text": "이차방정식 %s 을 세움" % eq, "points": 2}, {"text": "n = %d" % n, "points": 2},
                        {"text": "(2) %s" % plain(q), "points": 3}],
                topic="확률을 이용하여 미지수 구하기", level="상")


def s16(r):
    N, m = r.choice([(N, 3) for N in (8, 9, 10, 11, 12, 13)] + [(N, 4) for N in (9, 10, 11, 12)])
    if m == 3:
        cls = [sum(1 for x in range(1, N + 1) if x % 3 == t) for t in range(3)]
        fav = comb(cls[0], 3) + comb(cls[1], 3) + comb(cls[2], 3) + cls[0] * cls[1] * cls[2]
        combos = "(0, 0, 0), (0, 1, 2), (1, 1, 1), (2, 2, 2)"
        parts = "%dC3 + %d × %d × %d + %dC3 + %dC3" % (cls[0], cls[0], cls[1], cls[2], cls[1], cls[2])
    else:
        cls = [sum(1 for x in range(1, N + 1) if x % 4 == t) for t in range(4)]
        fav = sum(1 for c in itertools.combinations(range(1, N + 1), 3) if sum(c) % 4 == 0)
        combos = "(0, 0, 0), (0, 1, 3), (0, 2, 2), (1, 1, 2), (2, 3, 3)"
        parts = "%dC3 + %d×%d×%d + %d×%dC2 + %dC2×%d + %d×%dC2" % (cls[0], cls[0], cls[1], cls[3], cls[0], cls[2], cls[1], cls[2], cls[2], cls[3])
        assert fav == comb(cls[0], 3) + cls[0] * cls[1] * cls[3] + cls[0] * comb(cls[2], 2) + comb(cls[1], 2) * cls[2] + cls[2] * comb(cls[3], 2)
    brute = sum(1 for c in itertools.combinations(range(1, N + 1), 3) if sum(c) % m == 0)
    assert brute == fav
    tot = comb(N, 3)
    ans = F(fav, tot)
    cnt = ", ".join(map(str, cls))
    rem = ", ".join(map(str, range(m)))
    prompt = ("1부터 %d까지의 자연수가 하나씩 적힌 %d장의 카드 중에서 임의로 3장을 동시에 뽑을 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 1부터 %d까지의 자연수 중 %d로 나눈 나머지가 %s인 수의 개수를 차례로 구하시오.\n(2) 뽑은 카드에 적힌 세 수의 합이 %d의 배수일 확률을 구하시오.") % (N, N, N, m, rem, m)
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (cnt, plain(ans)), h=72,
                model="(1) %s개. (2) 나머지의 조합 %s일 때 합이 %d의 배수. 경우의 수 %s = %d, 전체 %dC3 = %d이므로 %s." % (cnt, combos, m, parts, fav, N, tot, plain(ans)),
                keyPoints=["(1) %s" % cnt, "나머지의 조합 %s" % combos, "경우의 수 %d" % fav, "답 %s" % plain(ans)],
                rubric=[{"text": "(1) 나머지가 %s인 수의 개수 %s" % (rem, cnt), "points": 3}, {"text": "세 수의 나머지의 조합 %s 을 모두 찾음" % combos, "points": 4},
                        {"text": "경우의 수 %d" % fav, "points": 4}, {"text": "확률 %s" % plain(ans), "points": 3}],
                topic="나머지로 분류하는 확률", level="최상")


GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
ESSAY_PTS = {13: 6, 14: 8, 15: 10, 16: 14}


def build(v):
    r = random.Random("p-prob-school-%d" % v)
    its = []
    for i, g in enumerate(GEN):
        it = g(r)
        it["no"] = i + 1
        it["points"] = PTS[i] if i < 12 else ESSAY_PTS[i + 1]
        if it["type"] == "essay":
            assert sum(x["points"] for x in it["rubric"]) == it["points"], (v, i + 1)
        its.append(it)
    assert sum(x["points"] for x in its) == 100
    code = "%s-03-v%02d" % (UNIT, V0 + v)
    return {"code": code, "unit": UNIT, "stage": "app", "version": V0 + v, "label": "③ 응용·심화", "points": 100, "minutes": 50,
            "format": "school-v2", "tag": TAG, "title": TITLE, "grade": GRADE,
            "pages": [{"label": "1쪽 · 선택형 1–9번", "parts": [{"id": "A", "kind": "app", "name": "선택형", "items": its[:9]}]},
                      {"label": "2쪽 · 선택형 10–12 · 서답형 · 서술형", "parts": [{"id": "A", "kind": "app", "name": "선택형·서답형·서술형", "items": its[9:]}]}]}


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in HIDE}
    if isinstance(o, list):
        return [strip(x) for x in o]
    return o


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    keys = [build(v) for v in range(1, 21)]
    # 회차끼리 똑같은 문항이 없는지
    for i in range(16):
        ps = [k["pages"][0 if i < 9 else 1]["parts"][0]["items"][i if i < 9 else i - 9]["prompt"] + str(k["pages"][0 if i < 9 else 1]["parts"][0]["items"][i if i < 9 else i - 9].get("choices")) for k in keys]
        print("문항 %2d: 서로 다른 회차 %d/20" % (i + 1, len(set(ps))))
    json.dump(keys, open(os.path.join(out, "p-prob-school-keys.json"), "w"), ensure_ascii=False)
    json.dump([strip(k) for k in keys], open(os.path.join(out, "p-prob-school-sheets.json"), "w"), ensure_ascii=False)
    print("ok", len(keys))
