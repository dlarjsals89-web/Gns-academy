#!/usr/bin/env python3
"""중2-01 유리수와 순환소수 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 8)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *

META = dict(unit="m2-rat", tag="중2-01", title="유리수와 순환소수", grade="중2")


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
DOT = "\u0307"
WJ = "\u2060"   # 순환소수 표기 중간에서 줄이 바뀌지 않게(word joiner)
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def mcs(r, ans, wrong):
    """문자열 보기: 정답 + 오답 4개를 섞어서 mc 로 (정답 위치가 고르게)."""
    opts = [ans] + [w for w in dict.fromkeys(wrong) if w != ans][:4]
    assert len(opts) == 5, (ans, wrong)
    order = list(range(5)); r.shuffle(order)
    disp = [None] * 5
    for i, p in enumerate(order):
        disp[p] = opts[i]
    return mc(r, order[0], order[1:], fmt=lambda k: disp[k])


# ---------------- 순환소수 도구
def expand(x):
    x = F(x); assert x >= 0
    ip, rem, d = x.numerator // x.denominator, x.numerator % x.denominator, x.denominator
    digs, seen = [], {}
    while rem and rem not in seen:
        seen[rem] = len(digs); rem *= 10; digs.append(rem // d); rem %= d
    if rem == 0:
        return ip, digs, []
    i = seen[rem]
    return ip, digs[:i], digs[i:]


def rep_str(x):
    ip, nr, rp = expand(x)
    s = str(ip)
    if not nr and not rp:
        return s
    s += "." + "".join(map(str, nr))
    if rp:
        if len(rp) == 1:
            s += str(rp[0]) + DOT
        else:
            s += str(rp[0]) + DOT + "".join(map(str, rp[1:-1])) + str(rp[-1]) + DOT
    return nobr(s)


def nobr(s):
    return s   # (word joiner 를 넣어도 인쇄 화면의 줄바꿈은 막히지 않아 쓰지 않는다)
    out = ""
    for ch in s:
        if out and ch != DOT:
            out += WJ
        out += ch
    return out


def long_str(x, n=7):
    ip, nr, rp = expand(x)
    ds = list(nr)
    while len(ds) < n and rp:
        ds += rp
    return str(ip) + "." + "".join(map(str, ds[:max(n, len(nr) + len(rp))])) + "…"


def parse_rep(s):
    s = s.replace(WJ, "")
    ip, frac = s.split(".") if "." in s else (s, "")
    digs, marks = [], []
    for ch in frac:
        if ch == DOT:
            marks.append(len(digs) - 1)
        else:
            digs.append(ch)
    if not marks:
        return F(int(ip + "".join(digs))) / 10 ** len(digs)
    i, j = marks[0], marks[-1]
    nr, rp = "".join(digs[:i]), "".join(digs[i:j + 1])
    assert len(digs) == j + 1
    num = int(nr + rp) - (int(nr) if nr else 0)
    den = (10 ** len(rp) - 1) * 10 ** len(nr)
    return int(ip) + F(num, den)


def digit_at(x, n):
    x = F(x); rem = x.numerator % x.denominator
    for _ in range(n):
        rem *= 10; d = rem // x.denominator; rem %= x.denominator
    return d


def finite(x):
    d = F(x).denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


def factors(n):
    out, p = [], 2
    while n > 1:
        while n % p == 0:
            out.append(p); n //= p
        p += 1
    return out


def fact_str(n):
    fs_ = factors(n)
    return "×".join(("%d^%d" % (p, fs_.count(p))) if fs_.count(p) > 1 else str(p) for p in sorted(set(fs_)))


def rand_rep(r, ipr=(0, 0), nrr=(0, 1), rpr=(1, 2)):
    """정규형 순환소수 표기를 하나 뽑는다 → (표기, 값)"""
    for _ in range(500):
        ip = r.randint(*ipr)
        nr = "".join(str(r.randint(0, 9)) for _ in range(r.randint(*nrr)))
        L = r.randint(*rpr)
        rp = "".join(str(r.randint(0, 9)) for _ in range(L))
        if set(rp) <= {"0"} or set(rp) == {"9"}:
            continue
        s = str(ip) + "." + nr + (rp[0] + DOT + rp[1:-1] + rp[-1] + DOT if L > 1 else rp + DOT)
        v = parse_rep(s)
        if rep_str(v).replace(WJ, "") == s:
            return nobr(s), v
    raise RuntimeError("rand_rep")


def frac_steps(s):
    """순환소수 표기 → (곱할 10의 거듭제곱 두 개, 차, 분자)"""
    ip, frac = s.split(".")
    digs = frac.replace(DOT, "")
    marks = [i for i, ch in enumerate(frac.replace(DOT, "#")) if ch == "#"]
    L1 = frac.index(DOT) - 1
    L2 = len(digs) - L1
    return L1, L2


# ---------------- 선택형
def q1(r):
    fmtd = r.random() < 0.5

    def show(n, d):
        return "[[%d/%s]]" % (n, fact_str(d) if fmtd else str(d))
    while True:
        p = r.choice([3, 7, 11])
        d = 2 ** r.randint(0, 3) * 5 ** r.randint(0, 2) * p
        if d < 12 or d > 400 or d // p < 2:
            continue
        k = r.randint(1, d // p - 1)
        val = {show(p * k, d): F(p * k, d)}
        for _ in range(300):
            q = r.choice([3, 7, 9, 11, 13, 3])
            dd = 2 ** r.randint(0, 3) * 5 ** r.randint(0, 1) * q
            if dd < 6 or dd > 400:
                continue
            nn = r.randint(1, dd - 1)
            if not finite(F(nn, dd)):
                val.setdefault(show(nn, dd), F(nn, dd))
            if len(val) >= 7:
                break
        if len(val) >= 5:
            break
    ans = show(p * k, d)
    ch, a = mcs(r, ans, [w for w in val if w != ans])
    assert [finite(val[c]) for c in ch].count(True) == 1 and finite(val[ch[int(a) - 1]])
    return dict(type="mc", prompt="다음 분수 중 유한소수로 나타낼 수 있는 것은?", choices=ch, answer=a,
                why="기약분수로 고친 뒤 분모의 소인수가 2나 5뿐인지 본다. %d/%d = %s." % (p * k, d, plain(F(p * k, d))),
                topic="유한소수로 나타낼 수 있는 분수", level="하")


def q2(r):
    D = lambda ds: "".join(map(str, ds))

    def wrongs(v):
        ip, nr, rp = expand(v)
        cands = []
        if nr:      # 순환하지 않는 부분까지 점을 찍음
            allds = nr + rp
            cands.append(str(ip) + "." + str(allds[0]) + DOT + D(allds[1:-1]) + str(allds[-1]) + DOT)
        if len(rp) >= 2:   # 점을 하나만 / 마디를 한 번 더 씀
            cands.append(str(ip) + "." + D(nr) + D(rp[:-1]) + str(rp[-1]) + DOT)
            cands.append(str(ip) + "." + D(nr) + str(rp[0]) + DOT + D(rp[1:]) + str(rp[0]) + DOT)
        return [c for c in cands if parse_rep(c) != v]
    good = r.randrange(5)
    vals, lines = set(), []
    while len(lines) < 5:
        s, v = rand_rep(r, (0, 2), (0, 1), (1, 2))
        if v in vals:
            continue
        if len(lines) == good:
            vals.add(v); lines.append("%s = %s" % (long_str(v), s)); continue
        w = wrongs(v)
        if not w:
            continue
        vals.add(v); lines.append("%s = %s" % (long_str(v), nobr(r.choice(w))))
    for i, ln in enumerate(lines):
        lhs, rhs = ln.split(" = ")
        v = parse_rep(rhs)
        assert (long_str(v) == lhs) == (i == good)
    ch, a = mc(r, good, [i for i in range(5) if i != good], fmt=lambda k: lines[k])
    return dict(type="mc", prompt="다음 중 순환소수의 표현이 옳은 것은?", choices=ch, answer=a,
                why="순환마디의 처음과 끝 숫자 위에만 점을 찍는다. 옳은 것: %s." % lines[good], topic="순환소수의 표현", level="하")


def q3(r):
    while True:
        d = r.choice([7, 13, 27, 37, 33, 22, 44, 54, 74, 12, 15, 55, 135, 41, 21, 26, 14, 28])
        n = r.randint(1, 2 * d)
        x = F(n, d)
        ip, nr, rp = expand(x)
        if x.denominator == d and 2 <= len(rp) <= 6:
            break
    D = lambda ds: "".join(map(str, ds))
    ans = D(rp)
    wrong = [D(rp[1:] + rp[:1]), D(nr + rp), D(rp[:-1]), D(rp + rp[:1]), D(rp[::-1]), D(rp[-1:] + rp[:-1]), D(rp * 2),
             D((nr + rp * 3)[1:len(rp) + 2]), D(rp[1:])]
    if nr:
        wrong.insert(0, D(nr + rp[:-1]))
    ch, a = mc(r, ans, [w for w in wrong if w and w != ans], fmt=str)
    return dict(type="mc", prompt="분수 %s{을} 소수로 나타낼 때, 순환마디는?" % fs(x), choices=ch, answer=a,
                why="%s = %s = %s 이므로 순환마디는 %s." % (plain(x), long_str(x, 9), rep_str(x), ans), topic="순환마디", level="하")


def q4(r):
    while True:
        s, v = rand_rep(r, (0, 3), (0, 2), (1, 2))
        ip, nr, rp = expand(v)
        if F(v).denominator > 1 and rp:
            break
    L1, L2 = len(nr), len(rp)
    i, j = L1 + L2, L1
    T = lambda p: "x" if p == 0 else "%dx" % 10 ** p
    pool = [(a, b) for a in range(1, 5) for b in range(0, a)]
    wrong = [p for p in pool if p != (i, j)]
    r.shuffle(wrong)
    near = [p for p in wrong if abs(p[0] - i) + abs(p[1] - j) <= 2]
    rest = [p for p in wrong if p not in near]
    wl = (near + rest)[:4]
    key = lambda p: p[0] * 10 + p[1]
    ch, a = mc(r, key((i, j)), [key(p) for p in wl], fmt=lambda k: "%s − %s" % (T(k // 10), T(k % 10)))
    # 검산: 그 식이 정수가 되는지
    assert (10 ** i * v - 10 ** j * v).denominator == 1
    return dict(type="mc", prompt="순환소수 x = %s{을} 분수로 나타낼 때, 가장 편리한 식은?" % s, choices=ch, answer=a,
                why="소수점 아래 순환하는 부분이 같아지도록: %s − %s = %s (정수)." % (T(i), T(j), plain(10 ** i * v - 10 ** j * v)), topic="순환소수를 분수로 나타내기", level="하")


def q5(r):
    while True:
        d = r.choice([7, 13, 27, 37, 33, 22, 44, 74, 12, 15, 55, 135, 41, 21, 26, 14, 111, 333])
        n = r.randint(1, d - 1)
        x = F(n, d)
        ip, nr, rp = expand(x)
        if x.denominator == d and 2 <= len(rp) <= 6:
            break
    N = r.randint(20, 80)
    ans = digit_at(x, N)
    pos = N - len(nr)
    assert pos > 0 and ans == rp[(pos - 1) % len(rp)]
    wrong = [digit_at(x, N - 1), digit_at(x, N + 1), rp[0], rp[-1], rp[pos % len(rp) - 2] if len(rp) > 2 else 9 - ans]
    ch, a = mc(r, ans, wrong, lo=-1, hi=9)
    return dict(type="mc", prompt="분수 %s{을} 소수로 나타낼 때, 소수점 아래 %d번째 자리의 숫자는?" % (fs(x), N), choices=ch, answer=a,
                why="%s = %s, 순환마디 %s (%d개)%s. %d번째 자리는 %d." % (plain(x), rep_str(x), "".join(map(str, rp)), len(rp),
                                                     (", 순환하지 않는 자리 %d개" % len(nr)) if nr else "", N, ans), topic="소수점 아래 n번째 자리의 숫자", level="중")


def q6(r):
    kind = r.choice(["count", "count", "min"])
    while True:
        P = r.choice([3, 7, 9, 11, 13, 21, 33, 3, 7])
        D = 2 ** r.randint(0, 3) * 5 ** r.randint(0, 2) * P
        if 30 <= D <= 600 and D != P:
            break
    if kind == "count":
        cnt = sum(1 for x in range(10, 100) if finite(F(x, D)))
        assert cnt == sum(1 for x in range(10, 100) if x % P == 0)
        wrong = [99 // P, cnt + 1, cnt - 1, 99 // P - 1, sum(1 for x in range(10, 100) if x % (2 * P) == 0), cnt + 2]
        ch, a = mc(r, cnt, wrong, lo=0)
        prompt = "분수 [[x/%d]]{을} 소수로 나타내면 유한소수가 될 때, x의 값이 될 수 있는 두 자리 자연수의 개수는?" % D
        why = "%d = %s이므로 x는 %d의 배수. 두 자리 자연수 중 %d의 배수는 %d개." % (D, fact_str(D), P, P, cnt)
        ans = cnt
    else:
        k = r.choice([x for x in range(1, D) if gcd(x, D) == 1 or (gcd(x, P) > 1 and gcd(x, P) < P)])
        ans = next(x for x in range(1, 1000) if finite(F(k, D) * x))
        wrong = [P, D, P * 2, ans * 2, ans + 1, D // P]
        ch, a = mc(r, ans, wrong, lo=0)
        prompt = "분수 [[%d/%d]]에 어떤 자연수 x를 곱하면 유한소수로 나타낼 수 있을 때, x의 값 중 가장 작은 수는?" % (k, D)
        why = "%d = %s. [[%d/%d]] × x가 유한소수가 되려면 기약분수로 만든 분모에 2, 5 이외의 소인수가 없어야 하므로 x는 %d의 배수." % (D, fact_str(D), k, D, ans)
        why = why.replace("[[", "").replace("]]", "")
    return dict(type="mc", prompt=prompt, choices=ch, answer=a, why=why, topic="유한소수가 되는 조건", level="중")


FACT_T = ["모든 유한소수는 유리수이다.", "모든 순환소수는 유리수이다.", "순환소수는 모두 분수로 나타낼 수 있다.",
          "정수가 아닌 유리수는 유한소수나 순환소수로 나타낼 수 있다.", "기약분수의 분모의 소인수가 2나 5뿐이면 유한소수로 나타낼 수 있다.",
          "0.9" + DOT + " = 1이다."]
FACT_F = ["순환소수 중에는 유리수가 아닌 것도 있다.", "분모가 3의 배수인 분수는 모두 유한소수로 나타낼 수 없다.", "0.9" + DOT + "는 1보다 작다.",
          "유한소수로 나타낼 수 없는 분수는 유리수가 아니다.", "기약분수의 분모가 7의 배수이어도 유한소수로 나타낼 수 있는 것이 있다."]


def num_stmt(r, want):
    while True:
        s, v = rand_rep(r, (0, 1), (0, 1), (1, 2))
        ip, nr, rp = expand(v)
        D = lambda ds: "".join(map(str, ds))
        allds = str(ip) + D(nr) + D(rp)
        sub = str(ip) + D(nr)
        den = int("9" * len(rp) + "0" * len(nr))
        good = (int(allds) - int(sub), den)
        bad = (int(allds), den) if nr or ip else (int(allds), int("9" * len(rp) + "0"))
        n, d = good if want else bad
        if F(n, d) == v and not want:
            continue
        assert (F(n, d) == v) == want
        return "%s = [[%d/%d]]" % (s, n, d)


def q7(r):
    truth = r.choice([(1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)])
    tp, fp = r.sample(FACT_T, 3), r.sample(FACT_F, 3)
    numpos = r.randrange(3)
    lines = []
    for i, t in enumerate(truth):
        if i == numpos:
            lines.append(num_stmt(r, bool(t)))
        else:
            lines.append((tp if t else fp)[i])
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]; r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="다음 <보기> 중 옳은 것을 있는 대로 고른 것은?",
                box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=str(opts.index(key) + 1),
                why="옳은 것: %s. (순환소수를 분수로 고칠 때 분자는 전체 수에서 순환하지 않는 부분을 뺀다.)" % key, topic="유리수와 소수의 관계", level="중")


def q8(r):
    while True:
        s, v = rand_rep(r, (0, 2), (0, 1), (1, 2))
        d = v.denominator
        if d > 2 and not finite(v):
            break
    ans = d if d >= 10 else d * ((10 + d - 1) // d)
    two = d < 10
    ip, nr, rp = expand(v)
    den9 = int("9" * len(rp) + "0" * len(nr))
    wrong = [den9, v.numerator, d * 2 if not two else ans + d, d * 3 if not two else d, 9, 99, ans + 1]
    ch, a = mc(r, ans, wrong, lo=0)
    prompt = "순환소수 %s에 어떤 자연수 a를 곱하면 자연수가 될 때, a의 값 중 가장 작은 %s자연수는?" % (s, "두 자리 " if two else "")
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="%s = %s이므로 a는 %d의 배수. 가장 작은 %s자연수는 %d." % (s, plain(v), d, "두 자리 " if two else "", ans), topic="순환소수의 분수 표현 활용", level="중")


def q9(r):
    while True:
        d = r.choice([7, 13, 27, 37, 22, 44, 74, 41, 21, 26, 14, 111, 333, 135, 54, 12])
        n = r.randint(1, d - 1)
        x = F(n, d)
        ip, nr, rp = expand(x)
        if x.denominator == d and 3 <= len(rp) <= 6:
            break
    N = r.randint(20, 50)
    ans = sum(digit_at(x, k) for k in range(1, N + 1))
    q, m = divmod(N - len(nr), len(rp))
    assert ans == sum(nr) + q * sum(rp) + sum(rp[:m])
    wrong = [ans - digit_at(x, N), ans + digit_at(x, N + 1), q * sum(rp), (q + 1) * sum(rp) + sum(nr), ans + 1, ans - 1]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="분수 %s{을} 소수로 나타낼 때, 소수점 아래 첫째 자리부터 %d번째 자리까지의 각 자리의 숫자의 합은?" % (fs(x), N),
                choices=ch, answer=a,
                why="%s = %s. %s순환마디 %s{이} %d번 반복되%s: 합 %d." % (plain(x), rep_str(x), ("앞의 %s 다음 " % "".join(map(str, nr))) if nr else "", "".join(map(str, rp)), q, ("고 %d자리가 더 남는다" % m) if m else "고 남는 자리가 없다", ans), topic="순환소수의 규칙", level="중상")


def q10(r):
    for _ in range(5000):
        D = r.choice([2, 4, 8, 5, 10, 20, 40]) * r.choice([3, 7, 9, 11, 21, 13, 3, 7])
        L = r.choice([1, 10, 20])
        U = L + r.choice([15, 20, 30])
        sol = [x for x in range(L, U + 1) if finite(F(x, D)) and F(x, D).numerator == 1]
        if len(sol) == 1 and D > 40:
            break
    else:
        raise RuntimeError
    x = sol[0]; y = F(x, D).denominator
    ans = x + y
    wrong = [x + D, y, x, D // x + y if x else 0, ans + x, ans - 1, x * y]
    ch, a = mc(r, ans, wrong, lo=0)
    prompt = "분수 [[x/%d]]{을} 소수로 나타내면 유한소수가 되고, 기약분수로 나타내면 [[1/y]]이다. x가 %d 이상 %d 이하인 자연수일 때, x + y의 값은?" % (D, L, U)
    return dict(type="mc", prompt=prompt, choices=ch, answer=a,
                why="%d = %s. 유한소수가 되려면 x는 %d의 배수, 그중 기약분수의 분자가 1이 되는 x는 %d뿐 → y = %d." % (D, fact_str(D), D // (2 ** factors(D).count(2) * 5 ** factors(D).count(5)), x, y),
                topic="유한소수가 되는 조건과 기약분수", level="중상")


SHORT_DEN = [3, 6, 9, 11, 12, 15, 18, 22, 30, 33, 36, 44, 45, 55, 66, 90, 99]


def q11(r):
    def ok(v):
        return len(expand(v)[2]) <= 2 and len(expand(v)[1]) <= 2
    while True:
        s = r.choice(SHORT_DEN); q2 = r.choice(SHORT_DEN)
        p = r.randint(1, 2 * s); rr = r.randint(1, 2 * s)
        if q2 == s or rr == p or gcd(p, s) != 1 or gcd(rr, s) != 1 or gcd(p, q2) != 1:
            continue
        A, B, X = F(p, q2), F(rr, s), F(p, s)
        if not (ok(A) and ok(B) and ok(X)) or finite(A) or finite(B):
            continue
        wrong = [v for v in [F(rr, q2), F(s, p), F(q2, rr), F(p + 1, s), F(p, s) + F(1, 9), F(p - 1, s), F(rr, s) + F(p, q2)] if v > 0 and ok(v)]
        if len(set(wrong) - {X}) >= 4:
            break
    ch, a = mc(r, X, wrong, fmt=rep_str)
    prompt = "어떤 기약분수를 소수로 나타내는데 지민이는 분모를 잘못 보고, 서준이는 분자를 잘못 보고 나타내어 다음과 같은 결과를 얻었다. 처음 기약분수를 소수로 바르게 나타낸 것은?"
    table = {"head": ["", "잘못 본 것", "나타낸 소수"], "rows": [["지민", "분모", rep_str(A)], ["서준", "분자", rep_str(B)]]}
    return dict(type="mc", prompt=prompt, choices=ch, answer=a, table=table,
                why="지민: %s = %s → 분자 %d. 서준: %s = %s → 분모 %d. 처음 분수 %s = %s." % (rep_str(A), plain(A), p, rep_str(B), plain(B), s, plain(X), rep_str(X)),
                topic="잘못 본 순환소수", level="상")


def q12(r):
    while True:
        A = r.choice([2, 4, 5, 8, 10, 20]) * r.choice([3, 7, 9, 11, 21, 13])
        B = r.choice([2, 4, 5, 8, 10, 20]) * r.choice([3, 7, 9, 11, 21, 13])
        N = r.choice([100, 150, 200])
        kind = r.choice(["both", "one"])
        if A == B:
            continue
        if kind == "both":
            cnt = sum(1 for n in range(1, N + 1) if finite(F(n, A)) and finite(F(n, B)))
            txt = "두 분수 [[n/%d]], [[n/%d]]{을} 소수로 나타내면 모두 유한소수가 된다" % (A, B)
        else:
            cnt = sum(1 for n in range(1, N + 1) if finite(F(n, A)) and not finite(F(n, B)))
            txt = "분수 [[n/%d]]{은} 유한소수로, 분수 [[n/%d]]{은} 순환소수로 나타내어진다" % (A, B)
        if 2 <= cnt <= 40:
            break
    one = sum(1 for n in range(1, N + 1) if finite(F(n, A)))
    two = sum(1 for n in range(1, N + 1) if finite(F(n, B)))
    wrong = [one, two, one + two - cnt if kind == "both" else one - cnt, cnt + 1, cnt - 1, cnt + 2]
    ch, a = mc(r, cnt, wrong, lo=0)
    return dict(type="mc", prompt="%d 이하의 자연수 n에 대하여 %s. 이를 만족시키는 n의 개수는?" % (N, txt), choices=ch, answer=a,
                why="%d = %s, %d = %s. 조건을 만족시키는 n은 %d개." % (A, fact_str(A), B, fact_str(B), cnt), topic="유한소수·순환소수가 되는 조건", level="상")


# ---------------- 서답·서술
def s13(r):
    while True:
        s1, v1 = rand_rep(r, (0, 1), (0, 1), (1, 2))
        s2, v2 = rand_rep(r, (0, 1), (0, 1), (1, 1))
        op = r.choice(["+", "−"])
        x = v1 + v2 if op == "+" else v1 - v2
        if x > 0 and x.denominator > 1 and v1 != v2 and x.denominator < 200:
            break
    ans = x.numerator + x.denominator
    return dict(type="short", prompt="%s %s %s{을} 계산하여 기약분수로 나타내면 [[b/a]]이다. 이때 a + b의 값을 구하시오." % (s1, op, s2),
                answer=str(ans), accept=[str(ans)], why="%s = %s, %s = %s이므로 %s %s %s = %s. a + b = %d." % (s1, plain(v1), s2, plain(v2), plain(v1), op, plain(v2), plain(x), ans),
                topic="순환소수의 계산", level="중")


def s14(r):
    while True:
        s, v = rand_rep(r, (1, 3), (1, 1), (1, 2))
        if gcd(v.numerator, v.denominator) == 1 and v.denominator not in (90, 990, 9, 99):
            break
    ip, nr, rp = expand(v)
    i, j = len(nr) + len(rp), len(nr)
    big, small = 10 ** i * v, 10 ** j * v
    assert (big - small).denominator == 1
    Bs, Ss = rep_str(big), rep_str(small)
    diff = 10 ** i - 10 ** j
    num = int(big - small)
    assert F(num, diff) == v
    T = lambda p: "x" if p == 0 else "%dx" % 10 ** p
    prompt = "순환소수 %s{을} 기약분수로 나타내시오. (풀이 과정을 쓰시오.)" % s
    model = "x = %s{로} 놓으면 %s = %s, %s = %s. 두 식을 빼면 %dx = %d이므로 x = [[%d/%d]] = %s." % (s, T(i), Bs, T(j), Ss, diff, num, num, diff, fs(v))
    return dict(type="essay", prompt=prompt, answer=plain(v), h=44, model=model.replace("[[", "").replace("]]", ""),
                keyPoints=["%s = %s, %s = %s" % (T(i), Bs, T(j), Ss), "%dx = %d" % (diff, num), "답 %s" % plain(v)],
                rubric=[{"text": "%s = %s, %s = %s 처럼 소수점 아래가 같은 두 식을 세움" % (T(i), Bs, T(j), Ss), "points": 3},
                        {"text": "두 식을 빼서 %dx = %d" % (diff, num), "points": 3},
                        {"text": "기약분수 %s" % plain(v), "points": 2}],
                topic="순환소수를 분수로 나타내기", level="중상")


def s15(r):
    for _ in range(5000):
        P1, P2 = r.sample([3, 7, 9, 11, 13, 21], 2)
        D1 = r.choice([4, 8, 10, 20, 40, 5, 2]) * P1 * r.choice([1, 3, 7])
        D2 = r.choice([4, 8, 10, 20, 40, 5, 2]) * P2 * r.choice([1, 3, 7])
        a1, a2 = r.randint(1, D1 - 1), r.randint(1, D2 - 1)
        k1 = next(n for n in range(1, 2000) if finite(F(a1, D1) * n))
        k2 = next(n for n in range(1, 2000) if finite(F(a2, D2) * n))
        L = k1 * k2 // gcd(k1, k2)
        if k1 > 2 and k2 > 2 and k1 != k2 and 10 <= L <= 60 and D1 < 500 and D2 < 500 and L not in (k1, k2):
            break
    else:
        raise RuntimeError
    ans = max(n for n in range(10, 100) if finite(F(a1, D1) * n) and finite(F(a2, D2) * n))
    assert ans == 99 // L * L
    prompt = ("두 분수 [[%d/%d]], [[%d/%d]]에 각각 자연수 n을 곱하면 모두 유한소수로 나타낼 수 있다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 각 분수에 n을 곱하여 유한소수가 되도록 하는 n의 조건을 각각 구하시오.\n(2) n의 값 중 가장 큰 두 자리 자연수를 구하시오.") % (a1, D1, a2, D2)
    r1, r2 = F(a1, D1), F(a2, D2)
    model = ("(1) [[%d/%d]] = %s, 분모 %s에서 n은 %d의 배수. [[%d/%d]] = %s, 분모 %s에서 n은 %d의 배수. "
             "(2) n은 %d, %d의 공배수, 즉 %d의 배수이므로 가장 큰 두 자리 자연수는 %d.") % (
        a1, D1, plain(r1), fact_str(r1.denominator), k1, a2, D2, plain(r2), fact_str(r2.denominator), k2, k1, k2, L, ans)
    return dict(type="essay", prompt=prompt, answer="(1) %d의 배수, %d의 배수 (2) %d" % (k1, k2, ans), h=58, model=model.replace("[[", "").replace("]]", ""),
                keyPoints=["%d의 배수" % k1, "%d의 배수" % k2, "%d의 배수" % L, "답 %d" % ans],
                rubric=[{"text": "(1) 첫째 분수: n은 %d의 배수" % k1, "points": 3}, {"text": "(1) 둘째 분수: n은 %d의 배수" % k2, "points": 3},
                        {"text": "(2) n은 %d의 배수임을 앎" % L, "points": 2}, {"text": "(2) 답 %d" % ans, "points": 2}],
                topic="유한소수가 되는 조건", level="상")


def s16(r):
    while True:
        a, b = r.randint(2, 9), r.randint(1, 8)
        if a > b and a + b != 9:
            break
    S, T = F(a + b, 9), F(a - b, 11)
    sols = [(p, q) for p in range(1, 10) for q in range(1, 10) if p > q and F(10 * p + q, 99) + F(10 * q + p, 99) == S and F(10 * p + q, 99) - F(10 * q + p, 99) == T]
    assert sols == [(a, b)]
    x = F(10 * a + b, 99)
    xs = nobr("0.%d%s%d%s" % (a, DOT, b, DOT))
    assert parse_rep(xs) == x
    prompt = ("한 자리 자연수 a, b (a > b)에 대하여 두 순환소수 x = 0.abab…, y = 0.baba…가 있다.\n    x + y = %s,  x − y = %s\n일 때, 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) x, y를 각각 a, b를 사용한 분수로 나타내시오.\n(2) a, b의 값을 구하고, x를 기약분수로 나타내시오.") % (rep_str(S), rep_str(T))
    model = ("(1) x = (10a + b)/99, y = (10b + a)/99. (2) x + y = 11(a + b)/99 = (a + b)/9 = %s이므로 a + b = %d. "
             "x − y = 9(a − b)/99 = (a − b)/11 = %s이므로 a − b = %d. 따라서 a = %d, b = %d이고 x = %s = %s.") % (
        plain(S), a + b, plain(T), a - b, a, b, xs, plain(x))
    return dict(type="essay", prompt=prompt, answer="(1) (10a+b)/99, (10b+a)/99 (2) a = %d, b = %d, %s" % (a, b, plain(x)), h=72,
                model=model,
                keyPoints=["(10a+b)/99, (10b+a)/99", "a + b = %d" % (a + b), "a − b = %d" % (a - b), "a = %d, b = %d" % (a, b), plain(x)],
                rubric=[{"text": "(1) x = (10a+b)/99, y = (10b+a)/99로 나타냄", "points": 3},
                        {"text": "x + y에서 a + b = %d" % (a + b), "points": 3}, {"text": "x − y에서 a − b = %d" % (a - b), "points": 3},
                        {"text": "a = %d, b = %d" % (a, b), "points": 2}, {"text": "x를 기약분수로 나타냄: %s" % plain(x), "points": 3}],
                topic="순환소수의 성질 활용", level="최상")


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
