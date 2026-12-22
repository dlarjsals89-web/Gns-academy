#!/usr/bin/env python3
"""확통-05 조건부확률 (p-cond, 2022 개정 소단원 — 좁아진 새 범위) ① 개념 — 빈칸 15 + 서술형 3, 20회.
범위: 조건부확률의 뜻, 확률의 곱셈정리. 범위 밖(다음 단원): 사건의 독립·종속, 독립시행 — 쓰지 않는다.
정답은 모두 Fraction·전수 조사로 계산하고 다른 방법으로 한 번 더 assert 한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import itertools
from stage_common import run_concept, F, fs, plain

META = dict(unit="p-cond", tag="확통-05", title="조건부확률", grade="확률과 통계")


def dacc(x):
    """정답의 다른 표기: [[a/b]], 유한소수"""
    x = F(x)
    if x.denominator == 1:
        return []
    out = [fs(x)]
    dd = x.denominator
    while dd % 2 == 0:
        dd //= 2
    while dd % 5 == 0:
        dd //= 5
    if dd == 1:
        out.append(("%.6f" % float(x)).rstrip("0"))
    return out


def fr(x):
    return dict(answer=plain(x), accept=dacc(x))


def cells(r, need00=True):
    """두 사건 A, B의 네 칸(A∩B, A만, B만, 둘 다 아님) → (d, n11, n10, n01, n00)"""
    while True:
        d = r.choice([8, 10, 12, 15, 16, 18, 20])
        n11, n10, n01 = r.randint(1, d // 3), r.randint(1, d // 3), r.randint(1, d // 3)
        n00 = d - n11 - n10 - n01
        if n00 >= (1 if need00 else 0):
            return d, n11, n10, n01, n00


def jo(w, a, b):
    c = w.strip()[-1]
    return w + (a if (ord(c) - 0xAC00) % 28 else b)


# ------------------------------------------------------------------ 빈칸
TERM = [("사건 A가 일어났다는 조건 아래에서 사건 B가 일어날 확률을 ( )이라 한다.", "조건부확률", ["조건부 확률"]),
        ("사건 A가 일어났을 때의 사건 B의 조건부확률을 기호로 ( )와 같이 나타낸다.", "P(B|A)", ["P(B | A)", "P(B∣A)"]),
        ("사건 B가 일어났을 때의 사건 A의 조건부확률을 기호로 ( )와 같이 나타낸다.", "P(A|B)", ["P(A | B)", "P(A∣B)"]),
        ("P(A∩B) = P(A)P(B|A)를 확률의 ( )라 한다.", "곱셈정리", ["곱셈 정리"])]


def b1(r):
    p, a, ac = r.choice(TERM)
    return dict(prompt=p, answer=a, accept=ac, topic="조건부확률의 뜻과 기호")


FORM1 = [("P(B|A) = P(A∩B) ÷ ( ) (단, P(A) > 0)", "P(A)", []),
         ("P(A|B) = P(A∩B) ÷ ( ) (단, P(B) > 0)", "P(B)", []),
         ("P(B|A) = ( ) ÷ P(A) (단, P(A) > 0)", "P(A∩B)", ["P(B∩A)"]),
         ("P(A|B) = ( ) ÷ P(B) (단, P(B) > 0)", "P(A∩B)", ["P(B∩A)"])]


def b2(r):
    p, a, ac = r.choice(FORM1)
    return dict(prompt=p, answer=a, accept=ac, topic="조건부확률의 식")


FORM2 = [("P(A∩B) = P(A) × ( ) (단, P(A) > 0)", "P(B|A)", ["P(B | A)", "P(B∣A)"]),
         ("P(A∩B) = P(B) × ( ) (단, P(B) > 0)", "P(A|B)", ["P(A | B)", "P(A∣B)"]),
         ("P(A∩B) = ( ) × P(B|A) (단, P(A) > 0)", "P(A)", []),
         ("P(A∩B) = ( ) × P(A|B) (단, P(B) > 0)", "P(B)", [])]


def b3(r):
    p, a, ac = r.choice(FORM2)
    return dict(prompt=p, answer=a, accept=ac, topic="확률의 곱셈정리(식)")


def b4(r):
    d, n11, n10, n01, n00 = cells(r)
    pa, pb, px = F(n11 + n10, d), F(n11 + n01, d), F(n11, d)
    if r.random() < .5:
        ans = F(n11, n11 + n10)
        assert ans == px / pa
        return dict(prompt="P(A) = %s, P(A∩B) = %s일 때, P(B|A) = ( )" % (fs(pa), fs(px)), topic="조건부확률의 계산", why="%s ÷ %s" % (plain(px), plain(pa)), **fr(ans))
    ans = F(n11, n11 + n01)
    assert ans == px / pb
    return dict(prompt="P(B) = %s, P(A∩B) = %s일 때, P(A|B) = ( )" % (fs(pb), fs(px)), topic="조건부확률의 계산", why="%s ÷ %s" % (plain(px), plain(pb)), **fr(ans))


def b5(r):
    d, n11, n10, n01, n00 = cells(r)
    pa, c = F(n11 + n10, d), F(n11, n11 + n10)
    ans = F(n11, d)
    assert ans == pa * c
    return dict(prompt="P(A) = %s, P(B|A) = %s일 때, P(A∩B) = ( )" % (fs(pa), fs(c)), topic="곱셈정리의 계산", why="%s × %s" % (plain(pa), plain(c)), **fr(ans))


DIE = [("짝수의 눈", {2, 4, 6}), ("홀수의 눈", {1, 3, 5}), ("소수의 눈", {2, 3, 5}), ("3의 배수의 눈", {3, 6}), ("6의 약수의 눈", {1, 2, 3, 6}),
       ("4의 약수의 눈", {1, 2, 4}), ("4 이상의 눈", {4, 5, 6}), ("3 이하의 눈", {1, 2, 3}), ("5 이하의 눈", {1, 2, 3, 4, 5}), ("2 이상의 눈", {2, 3, 4, 5, 6})]


def b6(r):
    while True:
        (en, E), (fn, Fv) = r.sample(DIE, 2)
        both = E & Fv
        if both and both != E and len(E) >= 2:
            break
    ans = F(len(both), len(E))
    assert ans == F(len(both), 6) / F(len(E), 6)
    return dict(prompt="주사위를 던져 %s이 나왔을 때, 그 눈이 %s일 확률은 ( )이다." % (en, fn), topic="조건부확률(주사위)",
                why="%s %d가지 중 %s %d가지" % (en, len(E), fn, len(both)), **fr(ans))


def b7(r):
    """(이 문항만 두 줄: 상황 설명이 필요)"""
    while True:
        m, f = r.randint(10, 20), r.randint(10, 20)
        gm, gf = r.randint(2, m - 2), r.randint(2, f - 2)
        if len({m, f, gm, gf}) == 4:
            break
    what, did = r.choice([("안경을 쓴 학생", "안경을 썼을"), ("자전거로 통학하는 학생", "자전거로 통학할"), ("동아리에 가입한 학생", "동아리에 가입했을")])
    kind = r.randrange(3)
    base = "남학생 %d명, 여학생 %d명인 반에서 %s은 남학생 %d명, 여학생 %d명이다. 임의로 뽑은 한 명이 " % (m, f, what, gm, gf)
    if kind == 0:
        ans = F(gm, m)
        return dict(prompt=base + "남학생일 때, %s 확률은 ( )이다." % did, topic="조건부확률(표·수)", why="남학생 %d명 중 %d명" % (m, gm), **fr(ans))
    if kind == 1:
        ans = F(gf, gm + gf)
        return dict(prompt=base + "%s일 때, 여학생일 확률은 ( )이다." % what, topic="조건부확률(표·수)", why="%s %d명 중 여학생 %d명" % (what, gm + gf, gf), **fr(ans))
    ans = F(gf, f)
    return dict(prompt=base + "여학생일 때, %s 확률은 ( )이다." % did, topic="조건부확률(표·수)", why="여학생 %d명 중 %d명" % (f, gf), **fr(ans))


def b8(r):
    d, n11, n10, n01, n00 = cells(r)
    px, c = F(n11, d), F(n11, n11 + n10)
    ans = F(n11 + n10, d)
    assert ans == px / c
    return dict(prompt="P(A∩B) = %s, P(B|A) = %s일 때, P(A) = ( )" % (fs(px), fs(c)), topic="곱셈정리 거꾸로", why="%s ÷ %s" % (plain(px), plain(c)), **fr(ans))


def b9(r):
    den = r.randint(3, 12)
    num = r.randint(1, den - 1)
    c = F(num, den)
    ans = F(den - num, den)
    assert ans + c == 1
    if r.random() < .5:
        return dict(prompt="P(B|A) = %s일 때, P(B^(C)|A) = ( )" % fs(c), topic="조건부확률과 여사건", why="1 − %s" % plain(c), **fr(ans))
    return dict(prompt="P(A|B) = %s일 때, P(A^(C)|B) = ( )" % fs(c), topic="조건부확률과 여사건", why="1 − %s" % plain(c), **fr(ans))


def b10(r):
    w, b = r.randint(2, 6), r.randint(2, 6)
    T = w + b
    col = r.choice(["흰 공", "검은 공"])
    k = w if col == "흰 공" else b
    balls = ["흰 공"] * w + ["검은 공"] * b
    cnt = sum(1 for i, j in itertools.permutations(range(T), 2) if balls[i] == col and balls[j] == col)
    ans = F(cnt, T * (T - 1))
    assert ans == F(k, T) * F(k - 1, T - 1)
    return dict(prompt="흰 공 %d개, 검은 공 %d개 중 2개를 차례로(넣지 않고) 꺼낼 때, 모두 %s일 확률은 ( )" % (w, b, col),
                topic="곱셈정리(다시 넣지 않고 꺼내기)", why="%s × %s" % (plain(F(k, T)), plain(F(k - 1, T - 1))), **fr(ans))


def b11(r):
    n = r.randint(5, 12)
    k = r.randint(2, n - 2)
    W = lambda t: t < k
    pairs = list(itertools.permutations(range(n), 2))
    kind = r.randrange(3)
    if kind == 0:
        txt, pred, chk = "A만 당첨될", (lambda i, j: W(i) and not W(j)), F(k, n) * F(n - k, n - 1)
    elif kind == 1:
        txt, pred, chk = "B만 당첨될", (lambda i, j: (not W(i)) and W(j)), F(n - k, n) * F(k, n - 1)
    else:
        txt, pred, chk = "B가 당첨될", (lambda i, j: W(j)), F(k, n) * F(k - 1, n - 1) + F(n - k, n) * F(k, n - 1)
    ans = F(sum(1 for i, j in pairs if pred(i, j)), len(pairs))
    assert ans == chk
    return dict(prompt="당첨 제비 %d개가 든 제비 %d개를 A, B가 차례로(넣지 않고) 뽑을 때, %s 확률은 ( )" % (k, n, txt),
                topic="곱셈정리(제비뽑기)", **fr(ans))


def b12(r):
    d, n11, n10, n01, n00 = cells(r)
    pa, pb, c = F(n11 + n10, d), F(n11 + n01, d), F(n11, n11 + n01)
    ans = F(d - n00, d)
    assert ans == pa + pb - pb * c
    return dict(prompt="P(A) = %s, P(B) = %s, P(A|B) = %s일 때, P(A∪B) = ( )" % (fs(pa), fs(pb), fs(c)), topic="곱셈정리와 합사건",
                why="P(A∩B) = %s × %s = %s" % (plain(pb), plain(c), plain(pb * c)), **fr(ans))


def b13(r):
    d, n11, n10, n01, n00 = cells(r)
    pa, p, q = F(n11 + n10, d), F(n11, n11 + n10), F(n01, n01 + n00)
    ans = F(n11 + n01, d)
    assert ans == pa * p + (1 - pa) * q
    return dict(prompt="P(A) = %s, P(B|A) = %s, P(B|A^(C)) = %s일 때, P(B) = ( )" % (fs(pa), fs(p), fs(q)), topic="곱셈정리로 전체 확률 구하기",
                why="P(A∩B) + P(A^(C)∩B) = %s × %s + %s × %s" % (plain(pa), plain(p), plain(1 - pa), plain(q)), **fr(ans))


def b14(r):
    while True:
        d, n11, n10, n01, n00 = cells(r)
        if n11 != n01:
            break
    x, y = F(n11, d), F(n01, d)
    ans = F(n11, n11 + n01)
    assert ans == x / (x + y)
    return dict(prompt="P(A∩B) = %s, P(A^(C)∩B) = %s일 때, P(A|B) = ( )" % (fs(x), fs(y)), topic="거꾸로 조건부확률",
                why="P(B) = %s + %s = %s, %s ÷ %s" % (plain(x), plain(y), plain(x + y), plain(x), plain(x + y)), **fr(ans))


def b15(r):
    T = list(itertools.product(range(1, 7), repeat=2))
    while True:
        s = r.randint(4, 10)
        kind = r.randrange(5)
        C = [t for t in T if sum(t) == s]
        if kind == 0:
            k = r.randint(1, 6)
            E = [t for t in C if k in t]
            txt = "%d의 눈이 나왔을" % k
        elif kind == 1:
            E = [t for t in C if t[0] == t[1]]
            txt = "두 눈이 같을"
        elif kind == 2:
            E = [t for t in C if t[0] > t[1]]
            txt = "첫 번째 눈이 더 클"
        elif kind == 3:
            E = [t for t in C if t[0] * t[1] % 2 == 0]
            txt = "두 눈의 곱이 짝수일"
        else:
            E = [t for t in C if abs(t[0] - t[1]) == 2]
            txt = "두 눈의 차가 2일"
        if E and len(E) < len(C):
            break
    ans = F(len(E), len(C))
    assert ans == F(len(E), 36) / F(len(C), 36)
    return dict(prompt="주사위를 두 번 던져 두 눈의 합이 %d일 때, %s 확률은 ( )" % (s, txt), topic="조건부확률(주사위 두 번)",
                why="합이 %d인 %d가지 중 %d가지" % (s, len(C), len(E)), **fr(ans))


# ------------------------------------------------------------------ 서술형
def e1(r):
    while True:
        m, f = r.randint(12, 20), r.randint(12, 20)
        gm, gf = r.randint(3, m - 3), r.randint(3, f - 3)
        p1, p2 = F(gm, gm + gf), F(gm, m)
        if len({m, f, gm, gf}) == 4 and p1 != p2:
            break
    what = r.choice(["수학을 좋아하는 학생", "안경을 쓴 학생", "버스로 통학하는 학생"])
    A = what
    return dict(prompt=("어느 반 학생 %d명 중 남학생은 %d명, 여학생은 %d명이고, %s은 남학생 %d명, 여학생 %d명이다. 이 반에서 임의로 한 명을 뽑을 때, "
                        "① 뽑힌 학생이 %s일 때 그 학생이 남학생일 확률과 ② 뽑힌 학생이 남학생일 때 그 학생이 %s일 확률을 각각 구하고, 두 확률이 다른 이유를 쓰시오.")
                       % (m + f, m, f, A, gm, gf, A, A),
                model="① %s은 %d + %d = %d명, 그중 남학생은 %d명이므로 %s. ② 남학생 %d명 중 %s은 %d명이므로 %s. 조건이 되는 사건(줄어든 표본공간)이 ①은 '%s' %d명, ②는 '남학생' %d명으로 서로 다르기 때문에 두 확률은 다르다."
                      % (A, gm, gf, gm + gf, gm, plain(p1), m, A, gm, plain(p2), A, gm + gf, m),
                keyPoints=["① %s" % plain(p1), "② %s" % plain(p2), "조건이 되는 사건(분모)이 다름"],
                rubric=[{"text": "① %d/%d = %s" % (gm, gm + gf, plain(p1)), "points": 2}, {"text": "② %d/%d = %s" % (gm, m, plain(p2)), "points": 2},
                        {"text": "조건이 되는 사건(전체로 보는 집단)이 서로 달라서 다르다고 설명함", "points": 1}], h=50)


def e2(r):
    while True:
        w, b = r.randint(2, 6), r.randint(2, 6)
        if w != b:
            break
    T = w + b
    balls = ["W"] * w + ["K"] * b
    cnt = sum(1 for i, j in itertools.permutations(range(T), 2) if balls[j] == "W")
    ans = F(cnt, T * (T - 1))
    p1, p2 = F(w, T) * F(w - 1, T - 1), F(b, T) * F(w, T - 1)
    assert ans == p1 + p2 == F(w, T)
    return dict(prompt=("흰 공 %d개, 검은 공 %d개가 들어 있는 주머니에서 공을 한 개씩 두 번 꺼낸다. 꺼낸 공은 다시 넣지 않을 때, 두 번째에 꺼낸 공이 흰 공일 확률을 "
                        "첫 번째에 꺼낸 공의 색에 따라 경우를 나누고 확률의 곱셈정리를 이용하여 구하시오.") % (w, b),
                model="(i) 첫 번째 흰 공, 두 번째 흰 공: %s × %s = %s. (ii) 첫 번째 검은 공, 두 번째 흰 공: %s × %s = %s. 두 경우는 동시에 일어나지 않으므로 %s + %s = %s."
                      % (plain(F(w, T)), plain(F(w - 1, T - 1)), plain(p1), plain(F(b, T)), plain(F(w, T - 1)), plain(p2), plain(p1), plain(p2), plain(ans)),
                keyPoints=["흰·흰 %s" % plain(p1), "검·흰 %s" % plain(p2), "합 %s" % plain(ans)],
                rubric=[{"text": "첫 번째 흰 공이고 두 번째 흰 공일 확률 %s" % plain(p1), "points": 2},
                        {"text": "첫 번째 검은 공이고 두 번째 흰 공일 확률 %s" % plain(p2), "points": 2},
                        {"text": "두 확률을 더하여 %s" % plain(ans), "points": 1}], h=50)


def e3(r):
    while True:
        a = r.choice([20, 25, 30, 40, 60, 70, 75, 80])
        p, q = r.sample([1, 2, 3, 4, 5, 6], 2)
        A, B = F(a, 100) * F(p, 100), F(100 - a, 100) * F(q, 100)
        ans = A / (A + B)
        if ans.denominator > 2 and ans.denominator <= 60:
            break
    # 검산: 제품 10000개로 세어 보기
    na, nb = a * p, (100 - a) * q
    assert ans == F(na, na + nb)
    return dict(prompt=("어느 공장에서 생산하는 제품의 %d %%는 기계 A에서, 나머지 %d %%는 기계 B에서 생산되고, 기계 A, B에서 생산된 제품의 불량률은 각각 %d %%, %d %%이다. "
                        "이 공장의 제품 중에서 임의로 택한 한 개가 불량품일 때, 이 제품이 기계 A에서 생산된 것일 확률을 구하시오.") % (a, 100 - a, p, q),
                model="기계 A에서 생산된 불량품일 확률은 %s × %s = %s, 기계 B에서 생산된 불량품일 확률은 %s × %s = %s. 불량품일 확률은 %s + %s = %s이므로 구하는 확률은 %s ÷ %s = %s."
                      % (plain(F(a, 100)), plain(F(p, 100)), plain(A), plain(F(100 - a, 100)), plain(F(q, 100)), plain(B), plain(A), plain(B), plain(A + B), plain(A), plain(A + B), plain(ans)),
                keyPoints=["A 불량 %s, B 불량 %s" % (plain(A), plain(B)), "불량품일 확률 %s" % plain(A + B), plain(ans)],
                rubric=[{"text": "곱셈정리로 기계 A, B에서 생산된 불량품일 확률을 각각 구함: %s, %s" % (plain(A), plain(B)), "points": 2},
                        {"text": "불량품일 확률 %s" % plain(A + B), "points": 1},
                        {"text": "조건부확률 %s ÷ %s = %s" % (plain(A), plain(A + B), plain(ans)), "points": 2}], h=50)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
