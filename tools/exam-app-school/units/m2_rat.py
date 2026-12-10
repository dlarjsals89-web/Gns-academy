# -*- coding: utf-8 -*-
"""중2-01 유리수와 순환소수 — ③ 응용·심화 (학교 시험형).
규칙: 수치는 모두 식으로 계산하고, 문항마다 assert 로 한 번 더 다른 방법(긴 나눗셈 전개·전수 조사)으로 확인한다.
순환소수 표기: 점 표기를 그릴 수 없어 '0.2727…', '0.2333…' 꼴(소수점 아래 4자리 이하)만 쓴다 — rep()."""
from fractions import Fraction as F
from math import gcd
from gx import *

META = dict(unit="m2-rat", tag="중2-01", title="유리수와 순환소수", grade="중2")


# ───────── 도우미
def expand(x):
    """양의 유리수 → (정수 부분, 순환하지 않는 부분, 순환마디) 를 긴 나눗셈으로 구한다. 유한소수면 순환마디 ''."""
    x = F(x); ip = x.numerator // x.denominator; rem = x.numerator % x.denominator; d = x.denominator
    digs = []; seen = {}
    while rem and rem not in seen:
        seen[rem] = len(digs); rem *= 10; digs.append(str(rem // d)); rem %= d
    if not rem: return ip, "".join(digs), ""
    s = seen[rem]; return ip, "".join(digs[:s]), "".join(digs[s:])


def is_fin(x):
    d = F(x).denominator
    for p in (2, 5):
        while d % p == 0: d //= p
    assert (d == 1) == (expand(x)[2] == "")          # 소인수 조건 ↔ 나눗셈이 끝남
    return d == 1


def mk(ip, non, per):
    """(정수 부분, 순환하지 않는 부분, 순환마디) → 분수. 공식으로 만든 뒤 나눗셈 전개로 되돌려 확인한다."""
    v = ip + F(int(non + per) - int(non or 0), 10 ** len(non) * (10 ** len(per) - 1))
    return v


def rep(x):
    """순환소수 표기 '0.2727…'. 표기할 수 없는 꼴이면 None."""
    ip, non, per = expand(x)
    if not per: return None
    if len(per) == 1 and len(non) <= 2: k = 3 if len(non) <= 1 else 2
    elif len(per) == 2 and len(non) == 0: k = 2
    else: return None
    return "%d.%s%s…" % (ip, non, per * k)


def rnd_rep(r, kinds=("p1", "m1", "p2"), ip=(0,)):
    """표기할 수 있는 순환소수를 하나 뽑는다 → (분수, 표기, 순환하지 않는 부분, 순환마디)."""
    while True:
        k = r.choice(kinds); i = r.choice(ip)
        if k == "p1": non, per = "", str(r.randint(1, 8))
        elif k == "m1": non, per = str(r.randint(0, 9)), str(r.randint(1, 8))
        elif k == "m2": non, per = "%d%d" % (r.randint(0, 9), r.randint(0, 9)), str(r.randint(1, 8))
        else: per = "%d%d" % (r.randint(0, 9), r.randint(0, 9)); non = ""
        v = mk(i, non, per)
        if expand(v) == (i, non, per) and rep(v): return v, rep(v), non, per


def fr(x):   # 기약분수 표기
    return num(F(x))


def raw(n, d): return "[[%d/%d]]" % (n, d)


# ───────── 선택형
def q1(r):   # 하 · 유한소수 판별
    dens_bad = [12, 14, 15, 18, 24, 28, 30, 35, 36, 42, 45, 48, 56, 60, 66, 70, 75, 84, 90, 110, 120, 150]
    fin, non = [], []
    while len(fin) < 6 or len(non) < 6:
        d = r.choice(dens_bad + [16, 25, 40, 125, 80]); n = r.randint(1, d - 1)
        if n % d == 0 or F(n, d).denominator == 1 or F(n, d).denominator <= 2: continue
        s = raw(n, d)
        (fin if is_fin(F(n, d)) else non).append(s) if s not in fin + non else None
    # 약분해야 유한소수임이 드러나는 것을 한 개는 넣는다
    trap = [s for s in fin if int(s[2:-2].split("/")[1]) in dens_bad]
    if r.random() < .5:
        right = (trap or fin)[0]
        return mcfix(r, 4, "하", "유한소수의 판별", "다음 분수 중 유한소수로 나타낼 수 있는 것은?", right, non[:4], "기약분수로 고친 뒤 분모의 소인수가 2나 5뿐인지 확인한다.")
    others = ([trap[0]] if trap else []) + [s for s in fin if not trap or s != trap[0]]
    return mcfix(r, 4, "하", "유한소수의 판별", "다음 분수 중 유한소수로 나타낼 수 없는 것은?", non[0], others[:4], "기약분수로 고친 뒤 분모에 2나 5 이외의 소인수가 있는지 확인한다.")


def q2(r):   # 하 · 순환마디
    def one(truth):
        while True:
            v, s, non, per = rnd_rep(r, ("p1", "m1", "p2", "p2", "m2"), ip=(0, 0, 1, 2, 3))
            ip = expand(v)[0]
            if truth: return "%s → %s" % (s, per), s
            cands = {non + per, per * 2, per[::-1], (str(ip) + per)[:len(per)] if ip else per[::-1], (non + per)[:2]} - {per, ""}
            cands = [c for c in cands if c != per]
            if cands: return "%s → %s" % (s, r.choice(sorted(cands))), s
    while True:
        t = one(True); ws = [one(False) for _ in range(4)]
        if len({x[1] for x in [t] + ws}) == 5: break
    return mcfix(r, 4, "하", "순환마디", "다음 중 순환소수와 그 순환마디를 옳게 짝 지은 것은?", t[0], [w[0] for w in ws], "순환마디는 소수점 아래에서 처음으로 되풀이되는 한 부분이다.")


def q3(r):   # 하 · 순환소수를 분수로 (옳은 것 / 옳지 않은 것)
    def one(truth):
        while True:
            v, s, non, per = rnd_rep(r, ("p1", "m1", "p2", "m1"), ip=(0, 0, 0, 1))
            ip = expand(v)[0]
            if truth: return "%s = %s" % (s, fr(v)), s
            whole = int("%d%s%s" % (ip, non, per)); L = 10 ** len(non) * (10 ** len(per) - 1)
            bad = [F(whole, L), F(whole - int(str(ip) + non if (ip or non) else "0"), 10 ** (len(non) + len(per))), F(int(per), 10 ** len(non) * (10 ** len(per) - 1)) if (ip or non) else F(int(per), 10 ** len(per))]
            bad = [b for b in bad if b != v and b.denominator > 1]
            if bad: return "%s = %s" % (s, fr(r.choice(bad))), s
    neg = r.random() < .55
    while True:
        main = one(not neg); rest = [one(neg) for _ in range(4)]
        if len({x[1] for x in [main] + rest}) == 5: break
    return mcfix(r, 5, "하", "순환소수를 분수로 나타내기", "다음 중 순환소수를 분수로 나타낸 것으로 옳%s 것은?" % ("지 않은" if neg else "은"), main[0], [x[0] for x in rest],
                 "분모는 순환마디의 숫자의 개수만큼 9를, 그 뒤에 순환하지 않는 숫자의 개수만큼 0을 쓴다. 분자는 (전체의 수) - (순환하지 않는 부분의 수).")


def q4(r):   # 중 · 분모를 10의 거듭제곱으로
    while True:
        p, q = r.choice([(3, 0), (4, 0), (2, 1), (0, 2), (3, 1), (1, 2), (4, 1), (0, 3), (1, 3), (3, 2), (2, 3)]); d = 2 ** p * 5 ** q
        a = r.randint(1, min(d - 1, 23))
        if gcd(a, d) == 1 and a > 1: break
    n = max(p, q); m = 10 ** n // d; A = a * m
    assert F(A, 10 ** n) == F(a, d) and all((F(a, d) * 10 ** k).denominator != 1 for k in range(n))      # n 이 가장 작다
    if r.random() < .5:
        return mc(r, 5, "중", "분모를 10의 거듭제곱으로 고치기", "분수 %s을(를) [[a/10^n]] 꼴로 고쳐 유한소수로 나타내려고 한다. 자연수 a, n에 대하여 a + n의 값 중 가장 작은 것은?" % raw(a, d), A + n,
                  [A * 10 + n + 1, A, a + n, A + n + 1, m + n, A + p + q if p + q != n else A + n + 2, A + n - 1, A + n + 3, A + d, A + n + 5, A + n - 2], "%s = [[%d/10^%d]]이므로 a = %d, n = %d." % (raw(a, d), A, n, A, n))
    return mc(r, 5, "중", "분모를 10의 거듭제곱으로 고치기", "분수 %s의 분모와 분자에 가장 작은 자연수 a를 곱하여 분모를 10의 거듭제곱 꼴로 고쳤더니 [[b/10^n]]이 되었다. a + b + n의 값은? (단, n은 자연수)" % raw(a, d), m + A + n,
              [A + n, m + A, m + n, m + A + n + 1, m + A + n - 1, a + m + n, m + A + n + 2, m + A + n + 4, m + A + n - 3, m + A + n + 10], "%d = 2^%d × 5^%d이므로 a = %d, b = %d, n = %d." % (d, p, q, m, A, n))


def q5(r):   # 중 · 분수로 고칠 때 편리한 식
    kind = r.choice(["p1", "m1", "p2", "m2"])
    v, s, non, per = rnd_rep(r, (kind,), ip=(0, 0, 1, 2))
    a, b = 10 ** (len(non) + len(per)), 10 ** len(non)
    form = "%dx - %s" % (a, "x" if b == 1 else "%dx" % b)
    assert (a * v - b * v).denominator == 1 and (a - b) * v == a * v - b * v
    ch = ["10x - x", "100x - x", "100x - 10x", "1000x - 10x", "1000x - 100x"]; assert form in ch
    it = mcfix(r, 5, "중", "순환소수를 분수로 고치는 식", "순환소수 x = %s을(를) 분수로 나타낼 때, 다음 중 가장 편리한 식은?" % s, form, [c for c in ch if c != form],
               "소수점 아래의 부분이 같은 두 수 %dx와 %s의 차는 정수 %d이다." % (a, "x" if b == 1 else "%dx" % b, a * v - b * v), shuffle=False)
    it["choices"] = ch; it["answer"] = str(ch.index(form) + 1); it["fixed"] = True
    return it


def q6(r):   # 중 · a × 0.0111… 꼴
    while True:
        kind = r.choice(["m1", "p2", "p1i"])
        if kind == "m1": v, s, non, per = rnd_rep(r, ("m1",)); u = F(1, 90)
        elif kind == "p2": v, s, non, per = rnd_rep(r, ("p2",)); u = F(1, 99)
        else: v, s, non, per = rnd_rep(r, ("p1",), ip=(1, 2, 3)); u = F(1, 9)
        a = v / u
        if a.denominator == 1 and a > 1 and non != "0": break
    a = int(a); ip = expand(v)[0]; assert a * u == v
    digits = int(("%d" % ip if ip else "") + non + per)
    return mc(r, 5, "중", "순환소수의 표현", "%s = a × %s일 때, 자연수 a의 값은?" % (s, rep(u)), a,
              [digits, v.numerator, v.denominator, a + 1, a - 1, a + 9, a + 2, a - 3 if a > 4 else a + 5, a + 10, a * 2], "%s = %s, %s = %s이므로 a = %d." % (s, raw(a, u.denominator), rep(u), fr(u), a))


def q7(r):   # 중 · 유한소수가 되게 하는 자연수
    if r.random() < .5:
        while True:
            m1, m2 = r.sample([3, 7, 9, 11, 13], 2); d1 = m1 * r.choice([2, 4, 5, 10, 20, 8]); d2 = m2 * r.choice([2, 4, 5, 10, 25, 16])
            L = m1 * m2 // gcd(m1, m2)
            if L <= 99 and d1 != d2: break
        ans = next(a for a in range(1, 2000) if is_fin(F(a, d1)) and is_fin(F(a, d2))); assert ans == L
        return mc(r, 5, "중", "유한소수가 되게 하는 수", "두 분수 [[a/%d]], [[a/%d]]를 소수로 나타내면 모두 유한소수가 될 때, 가장 작은 자연수 a의 값은?" % (d1, d2), ans,
                  [m1, m2, m1 + m2, d1 * d2 // gcd(d1, d2) if d1 * d2 // gcd(d1, d2) < 500 else ans + 6, ans * 2, ans + 3, ans - 2, ans + 10, ans - 6], "%d = %s, %d = %s이므로 a는 %d과 %d의 공배수이다." % (d1, fact(d1), d2, fact(d2), m1, m2))
    while True:
        m = r.choice([3, 7, 9, 11, 13, 21]); d = m * r.choice([2, 4, 5, 8, 10, 20, 25, 40]); lo, hi = r.choice([(10, 50), (20, 60), (10, 99), (30, 80), (1, 40), (50, 99)])
        if d > hi: break
    cnt = sum(1 for a in range(lo, hi + 1) if is_fin(F(a, d))); assert cnt == hi // m - (lo - 1) // m
    return mc(r, 5, "중", "유한소수가 되게 하는 수", "분수 [[a/%d]]를 소수로 나타내면 유한소수가 될 때, %d 이상 %d 이하인 자연수 a의 개수는?" % (d, lo, hi), cnt,
              [cnt + 1, cnt - 1, hi // m, (hi - lo) // m + 2, cnt + 2, cnt - 2 if cnt > 2 else cnt + 4, cnt + 3, cnt + 5], "%d = %s이므로 a는 %d의 배수이다. %d 이상 %d 이하의 %d의 배수는 %d개." % (d, fact(d), m, lo, hi, m, cnt))


def fact(n):
    out = []; p = 2
    while n > 1:
        e = 0
        while n % p == 0: n //= p; e += 1
        if e: out.append("%d" % p if e == 1 else "%d^%d" % (p, e))
        p += 1
    return " × ".join(out)


def q8(r):   # 중 · 보기 합답형: 유리수와 소수의 관계
    fixed = [("모든 순환소수는 유리수이다.", True), ("모든 무한소수는 유리수가 아니다.", False), ("유한소수는 모두 유리수이다.", True),
             ("순환소수가 아닌 무한소수는 유리수가 아니다.", True), ("정수가 아닌 유리수는 모두 유한소수로 나타낼 수 있다.", False),
             ("무한소수 중에는 유리수인 것도 있다.", True), ("모든 유리수는 유한소수로 나타낼 수 있다.", False),
             ("순환소수 중에는 분수로 나타낼 수 없는 것도 있다.", False), ("분모의 소인수가 2뿐인 기약분수는 유한소수로 나타낼 수 있다.", True),
             ("정수가 아닌 유리수는 유한소수 또는 순환소수로 나타낼 수 있다.", True), ("분모가 3의 배수인 분수는 모두 유한소수로 나타낼 수 없다.", False),
             ("모든 유한소수는 분모가 10의 거듭제곱인 분수로 나타낼 수 있다.", True)]
    # 계산으로 참·거짓이 정해지는 문장
    d = r.choice([12, 15, 24, 30, 60, 75, 150]); n = r.choice([k for k in range(2, 30) if k < d and gcd(k, d) in (1, 3)]); x = F(n, d)
    calc = [("분수 %s은(는) 유한소수로 나타낼 수 있다." % raw(n, d), is_fin(x))]
    v, s, non, per = rnd_rep(r, ("p1", "m1"))
    w = v if r.random() < .5 else F(int(non + per), 10 ** (len(non) + 1)) if F(int(non + per), 10 ** (len(non) + 1)) != v else v
    calc.append(("순환소수 %s을(를) 기약분수로 나타내면 %s이다." % (s, fr(w)), w == v))
    while True:
        st = r.sample(fixed, 3) + [r.choice(calc)]; r.shuffle(st)
        if 1 <= sum(t for _, t in st) <= 3 and len({a[:6] for a, _ in st}) == 4: break
    return bogi(r, 5, "중", "유리수와 소수의 관계", "다음 <보기>에서 옳은 것만을 있는 대로 고른 것은?", st, "유한소수와 순환소수는 유리수이고, 순환소수가 아닌 무한소수는 유리수가 아니다. 분수는 기약분수로 고쳐서 판단한다.")


def q9(r):   # 중상 · 순환소수가 있는 방정식 / 부등식
    if r.random() < .5:
        pool = [F(1, 3), F(2, 3), F(1, 9), F(2, 9), F(4, 9), F(1, 6), F(5, 6), F(5, 9), F(7, 9), F(1, 18), F(1, 15), F(2, 15), F(4, 15), F(7, 15), F(1, 30), F(7, 30), F(11, 30)]
        while True:
            c1, c2 = r.choice(pool[:7]), r.choice(pool); x0 = r.choice([2, 3, 4, 5, 6, 7, 8, 9, 12]); c3 = c1 * x0 + c2
            if rep(c3) and rep(c1) and rep(c2) and c1 != c2 and c3 < 10: break
        assert c1 * x0 + c2 == c3 and (c3 - c2) / c1 == x0
        return mc(r, 6, "중상", "순환소수가 있는 일차방정식", "x에 대한 일차방정식 %sx + %s = %s의 해는?" % (rep(c1), rep(c2), rep(c3)), x0,
                  [x0 + 1, x0 - 1, x0 + 2, F(x0 * 9, 10) if (F(x0 * 9, 10)).denominator == 1 else x0 + 3, x0 * 2, x0 - 2 if x0 > 2 else x0 + 4, x0 + 5, x0 + 6],
                  "분수로 고치면 %sx + %s = %s. 따라서 x = %d." % (fr(c1), fr(c2), fr(c3), x0))
    while True:
        lo = F(r.randint(1, 4), r.choice([3, 4, 5, 6, 7])); hi = F(r.randint(1, 6), r.choice([2, 3, 4, 5, 6, 7]))
        sol = [a for a in range(1, 10) if lo < F(a, 9) < hi]
        if 0 < lo < hi < 1 and 2 <= len(sol) <= 6 and all(F(a, 9) not in (lo, hi) for a in range(1, 10)) and lo.denominator > 1 and hi.denominator > 1: break
    assert sol == [a for a in range(1, 10) if lo * 9 < a < hi * 9]
    kind = r.choice(["개수", "합"]); ans = len(sol) if kind == "개수" else sum(sol)
    return mc(r, 6, "중상", "순환소수의 대소 관계", "한 자리의 자연수 a에 대하여 0.aaa…는 a가 한없이 되풀이되는 순환소수이다. %s < 0.aaa… < %s을(를) 만족시키는 모든 a의 %s은(는)?" % (fr(lo), fr(hi), "개수" if kind == "개수" else "값의 합"), ans,
              ([len(sol) + 1, len(sol) - 1] if kind == "개수" else [sum(sol) + sol[-1] + 1, sum(sol) - sol[0], len(sol)]) + [ans + 2, ans + 3, ans - 2 if ans > 2 else ans + 4, ans + 5, ans + 6, ans + 7],
              "0.aaa… = [[a/9]]이므로 %s < a < %s. a = %s." % (num(lo * 9), num(hi * 9), ", ".join(map(str, sol))))


def q10(r):  # 중상 · 조건을 모두 만족시키는 x
    while True:
        m = r.choice([3, 7, 9, 11, 13]); base = r.choice([4, 8, 10, 20, 16, 40, 50, 25]); N = m * base
        x = m * r.randint(2, 99 // m)
        if not (10 <= x <= 99) or x >= N: continue
        c, b = F(x, N).numerator, F(x, N).denominator
        sols = [t for t in range(10, 100) if is_fin(F(t, N)) and F(t, N).numerator == c]
        if sols == [x] and c > 1 and b > 1: break
    assert F(x, N) == F(c, b) and x % m == 0
    return mc(r, 6, "중상", "유한소수와 기약분수", "다음 조건을 모두 만족시키는 자연수 x, y에 대하여 x + y의 값은?", x + b,
              [c + b, x - b if x - b > 0 else x + b + 5, x + N, x + b + m, x + b - m if x + b - m > 0 else x + b + 2 * m, x, x + b + 1, x + b - 2, x + b + 10, x + c],
              "(가)에서 x는 %d의 배수. [[x/%d]] = %s에서 x = %d, y = %d." % (m, N, raw(c, b), x, b),
              box={"title": "조건", "lines": ["(가) 분수 [[x/%d]]는 유한소수로 나타낼 수 있다." % N, "(나) [[x/%d]]를 기약분수로 나타내면 [[%d/y]]이다." % (N, c), "(다) x는 두 자리의 자연수이다."]})


def q11(r):  # 상 · 잘못 곱한 계산
    while True:
        a = r.choice([2, 3, 4, 5, 6, 7, 8]); ip = r.choice([0, 0, 1, 2]); fin = F(ip * 10 + a, 10); rp = ip + F(a, 9); diff = rp - fin
        n = r.choice([9, 15, 18, 27, 30, 36, 45, 54, 60, 72, 90, 135, 180]); k = n * diff
        if (k * 10).denominator == 1 and (n * rp).denominator == 1 and (n * fin * 10).denominator == 1: break
    assert n * rp - n * fin == k and rep(rp)
    kk = num(float(k)) if k.denominator != 1 else num(k)
    if r.random() < .5:
        return mc(r, 6, "상", "순환소수의 계산 (잘못 계산한 식)", "어떤 자연수에 %s을(를) 곱해야 할 것을 잘못하여 %s을(를) 곱했더니 바르게 계산한 값보다 %s만큼 커졌다. 어떤 자연수는?" % (num(float(fin)), rep(rp), kk), n,
                  [int(k * 90) if int(k * 90) != n else n + 9, int(k * 9) if k * 9 == int(k * 9) else n + 6, int(k * 10) if int(k * 10) > 0 else n + 4, n + 9, n - 3, n * 2, n + 15, n - 6 if n > 9 else n + 21, n + 5],
                  "%s - %s = %s이므로 (어떤 수) × %s = %s." % (rep(rp), num(float(fin)), fr(diff), fr(diff), kk))
    right = n * rp
    return mc(r, 6, "상", "순환소수의 계산 (잘못 계산한 식)", "어떤 자연수에 %s을(를) 곱해야 할 것을 잘못하여 %s을(를) 곱했더니 바르게 계산한 값보다 %s만큼 작아졌다. 바르게 계산한 값은?" % (rep(rp), num(float(fin)), kk), right,
              [float(n * fin), n, right + 1, right - 1, right + 2, right * 2, right + 5, right - 3 if right > 4 else right + 7, right + 10],
              "%s - %s = %s이므로 어떤 수는 %d. 바른 값은 %d × %s = %d." % (rep(rp), num(float(fin)), fr(diff), n, n, fr(rp), right))


def q12(r):  # 상 · 유한소수 / 순환소수의 개수
    kind = r.choice(["fin", "rep", "num"])
    if kind in ("fin", "rep"):
        N = r.choice([20, 25, 30, 40, 50, 60, 70, 80, 100, 35, 45, 64])
        fins = [n for n in range(2, N + 1) if is_fin(F(1, n))]
        byform = sorted({2 ** i * 5 ** j for i in range(8) for j in range(4) if 1 < 2 ** i * 5 ** j <= N}); assert fins == byform
        tot = N - 1; ans = len(fins) if kind == "fin" else tot - len(fins)
        return mc(r, 6, "상", "유한소수·순환소수의 개수", "%d개의 분수 [[1/2]], [[1/3]], [[1/4]], …, [[1/%d]] 중에서 %s 것의 개수는?" % (tot, N, "유한소수로 나타낼 수 있는" if kind == "fin" else "순환소수로만 나타낼 수 있는"), ans,
                  [tot - ans, ans + 1, ans - 1, ans + 2, ans - 2, N // 2 + N // 5 - N // 10, ans + 3, ans + 4, ans - 3],
                  "분모가 2^m × 5^n 꼴(소인수가 2나 5뿐)인 것은 %s의 %d개이다." % (", ".join(map(str, fins)), len(fins)))
    while True:
        m = r.choice([3, 7, 9, 11, 21, 13]); N = m * r.choice([4, 5, 8, 10, 20, 25, 16])
        if 40 <= N <= 260: break
    tot = N - 1; fins = [k for k in range(1, N) if is_fin(F(k, N))]; assert len(fins) == (N - 1) // m
    ans = tot - len(fins)
    return mc(r, 6, "상", "유한소수·순환소수의 개수", "%d개의 분수 [[1/%d]], [[2/%d]], [[3/%d]], …, [[%d/%d]] 중에서 유한소수로 나타낼 수 없는 것의 개수는?" % (tot, N, N, N, N - 1, N), ans,
              [len(fins), ans + 1, ans - 1, N - N // m, ans - m, ans + 2, ans - 2, ans - 5, ans + 3],
              "%d = %s이므로 분자가 %d의 배수인 %d개만 유한소수가 된다. %d - %d = %d." % (N, fact(N), m, len(fins), tot, len(fins), ans))


# ───────── 서답형·서술형
def s1(r):   # 중 · 단답
    while True:
        v, s, non, per = rnd_rep(r, ("p1", "m1", "p2")); y = F(r.randint(1, 9), 10) if r.random() < .6 else F(r.randint(1, 5))
        q = y / v; b, a = q.numerator, q.denominator
        if 1 < a <= 30 and 1 < b <= 30 and q != 1: break
    assert v * F(b, a) == y and gcd(a, b) == 1
    return short(6, "중", "순환소수의 계산", "서로소인 두 자연수 a, b에 대하여 %s × [[b/a]] = %s일 때, a + b의 값을 구하시오." % (s, num(float(y)) if y.denominator != 1 else num(y)), a + b,
                 "%s = %s이므로 [[b/a]] = %s ÷ %s = %s." % (s, fr(v), fr(y), fr(v), raw(b, a)))


def s2(r):   # 중상 · 서술: 분수로 고치고 유한소수가 되게 하기
    while True:
        v, s, non, per = rnd_rep(r, ("m1", "m1", "p2", "m2"))
        d = v.denominator; rest = d
        for p in (2, 5):
            while rest % p == 0: rest //= p
        if rest > 1 and d != rest and non not in ("0", "00") or (rest > 1 and len(per) == 2): break
    a = next(k for k in range(1, 500) if is_fin(v * k)); assert a == rest
    A, B = 10 ** (len(non) + len(per)), 10 ** len(non); diff = A * v - B * v; assert diff.denominator == 1
    bx = "x" if B == 1 else "%dx" % B
    return essay(8, "중상", "순환소수를 분수로 나타내기",
                 "순환소수 x = %s에 대하여 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) x를 기약분수로 나타내시오.\n(2) x × a가 유한소수가 되도록 하는 가장 작은 자연수 a의 값을 구하시오." % s,
                 "(1) %s  (2) a = %d" % (fr(v), a),
                 [("%dx - %s = %d 과 같이 소수 부분이 같은 두 식의 차를 만듦" % (A, bx, diff), 3), ("x = %s (기약분수)" % fr(v), 2), ("분모 %d = %s에서 a = %d" % (d, fact(d), a), 3)],
                 "%dx - %s = %d이므로 %dx = %d, x = %s.\n분모 %d = %s이므로 x × a가 유한소수가 되려면 a는 %d의 배수이어야 한다.\n따라서 가장 작은 자연수 a = %d." % (A, bx, diff, A - B, diff, fr(v), d, fact(d), a, a), lines=40)


def s3(r):   # 상 · 서술: 분모·분자를 잘못 본 기약분수
    while True:
        va, sa, _, _ = rnd_rep(r, ("p1", "m1", "p2", "m1")); vb, sb, _, _ = rnd_rep(r, ("p1", "m1", "p2", "p2"))
        p, q = va.numerator, vb.denominator; o = F(p, q)
        if gcd(p, q) == 1 and p > 1 and p < q and o not in (va, vb) and rep(o) and va.denominator != q and vb.numerator != p and q > 3: break
    assert o.numerator == p and o.denominator == q
    return essay(10, "상", "잘못 보고 나타낸 순환소수",
                 "어떤 기약분수를 소수로 나타내는데, 민서는 분모를 잘못 보아 %s(으)로 나타내었고, 준호는 분자를 잘못 보아 %s(으)로 나타내었다. 두 사람이 잘못 본 분수도 모두 기약분수일 때, 처음 기약분수를 구하고 이를 순환소수로 나타내시오. (풀이 과정을 쓰시오.)" % (sa, sb),
                 "%s = %s" % (raw(p, q), rep(o)),
                 [("%s = %s (민서는 분자를 바르게 봄 → 분자 %d)" % (sa, fr(va), p), 3), ("%s = %s (준호는 분모를 바르게 봄 → 분모 %d)" % (sb, fr(vb), q), 3), ("처음 기약분수 %s" % raw(p, q), 2), ("순환소수 %s" % rep(o), 2)],
                 "%s = %s이고 민서는 분자를 바르게 보았으므로 처음 분수의 분자는 %d.\n%s = %s이고 준호는 분모를 바르게 보았으므로 처음 분수의 분모는 %d.\n따라서 처음 기약분수는 %s = %s." % (sa, fr(va), p, sb, fr(vb), q, raw(p, q), rep(o)), lines=44)


def s4(r):   # 최상 · 서술: 소수점 아래 숫자의 합 (규칙 찾기)
    while True:
        d = r.choice([7, 7, 13, 13, 37, 27, 41]); a = r.randint(1, d - 1) if d != 13 else r.randint(1, 12); x = F(a, d)
        ip, non, per = expand(x); L = len(per); S = sum(map(int, per)); T = r.randint(8, 30) * 10 + r.choice([0, 5])
        if ip or non or gcd(a, d) != 1 or L < 3: continue
        # 전수 조사: 합이 처음으로 T 보다 커지는 n
        tot = 0; n = 0
        while tot <= T: tot += int(per[n % L]); n += 1
        qn, rem = divmod(T, S)
        if n % L in (0, 1) or rem == 0: continue      # 순환마디의 중간에서 넘어가야 생각할 거리가 있다
        break
    # 다른 방법: 몫과 나머지로
    part = 0; j = 0
    while part <= rem: part += int(per[j]); j += 1
    assert n == qn * L + j and tot == qn * S + part and tot - int(per[(n - 1) % L]) <= T < tot
    return essay(14, "최상", "소수점 아래 숫자의 합",
                 "분수 %s을(를) 소수로 나타낼 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 순환마디를 구하고, 순환마디를 이루는 모든 숫자의 합을 구하시오.\n(2) 소수점 아래 첫째 자리의 숫자부터 소수점 아래 n번째 자리의 숫자까지의 합이 처음으로 %d보다 커지게 되는 자연수 n의 값을 구하시오." % (raw(a, d), T),
                 "(1) 순환마디 %s, 합 %d  (2) n = %d" % (per, S, n),
                 [("순환마디 %s" % per, 3), ("순환마디의 숫자의 합 %d" % S, 2), ("%d = %d × %d + %d 이므로 순환마디가 %d번 되풀이된 뒤 합이 %d보다 커져야 함" % (T, S, qn, rem, qn, rem), 5), ("n = %d × %d + %d = %d" % (L, qn, j, n), 4)],
                 "나눗셈을 하면 순환마디는 %s(숫자 %d개)이고 그 합은 %d이다.\n%d = %d × %d + %d이므로 순환마디가 %d번 되풀이될 때까지의 합은 %d이다.\n그 뒤 순환마디의 앞에서부터 숫자 %s를 차례로 더하면 %d이 되어 처음으로 %d보다 커진다(숫자 %d개).\n따라서 n = %d × %d + %d = %d." % (per, L, S, T, S, qn, rem, qn, qn * S, ", ".join(per[:j]), part, rem, j, L, qn, j, n), lines=50)


def build(r, ver):
    items = [q1(r), q2(r), q3(r), q4(r), q5(r), q6(r), q7(r), q8(r), q9(r), q10(r), q11(r), q12(r), s1(r), s2(r), s3(r), s4(r)]
    return spread_answers(r, items)
