#!/usr/bin/env python3
"""초4-03 곱셈과 나눗셈 — ③ 응용·심화 학교 시험형 20회분.
(세 자리 수)×(두 자리 수), (세 자리 수)÷(두 자리 수), 몫과 나머지, 검산. 정답은 모두 코드로 계산하고 수 카드 문항은 전수 조사."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re


# ---- 정답 번호가 ③에 몰리지 않게 (common.mc 는 정답보다 작은/큰 오답 후보가 모자라면 자리를 가운데로 당긴다) ----
_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다. 앞의 후보(실수 유형 오답)가 먼저 쓰이고, 모자랄 때만 쓰인다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    return _mc_common(r, ans, wrong, **kw)

META = dict(unit="e34-mul", tag="초4-03", title="곱셈과 나눗셈", grade="초4")


def J(x, pair):
    """조사 붙이기: J(24, "으로/로") → "24로", J("사과", "이/가") → "사과가"."""
    t = str(x)
    a, b = pair.split("/")
    c = t[-1]
    if "가" <= c <= "힣":
        jong = (ord(c) - 0xAC00) % 28
        bat, rieul = jong != 0, jong == 8
    else:
        n = int(re.sub(r"[^0-9]", "", t) or 0)
        bat = n % 10 == 0 or n % 10 in (1, 3, 6, 7, 8)
        rieul = n % 10 != 0 and n % 10 in (1, 7, 8)
    if a == "으로":
        return t + ("로" if (not bat or rieul) else "으로")
    return t + (a if bat else b)


def jo(n, a, b):
    return J(n, a + "/" + b)


def shuf(r, ans, wrong):
    opts = [ans]
    for w in wrong:
        if w not in opts and len(opts) < 5:
            opts.append(w)
    assert len(opts) == 5, (ans, wrong)
    r.shuffle(opts)
    return [str(o) for o in opts], str(opts.index(ans) + 1)


def qr(a, b):
    return "몫 %d, 나머지 %d" % (a, b)


# ------------------------------------------------------------------ 선택형
def q1(r):
    a = r.randint(120, 980)
    b = r.choice([20, 30, 40, 50, 60, 70, 80, 90])
    ans = a * b
    wrong = [a * (b // 10), a * b * 10, a * (b // 10) * 100, ans + a, ans - a * 10]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%d × %d의 값은 얼마입니까?" % (a, b), choices=ch, answer=an,
                why="%d × %d = %d이고 0을 하나 붙이면 %d입니다." % (a, b // 10, a * (b // 10), ans), topic="(세 자리 수)×(몇십)", level="하")


def q2(r):
    while True:
        a, b = r.randint(105, 899), r.randint(13, 69)
        if b % 10 and a % 10:
            break
    t, o = b // 10, b % 10
    ans = a * b
    wrong = [a * t + a * o, a * o + a * t * 100, ans + 100, ans - 10 * a, ans + 10 * a]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%d × %d의 값은 얼마입니까?" % (a, b), choices=ch, answer=an,
                why="%d × %d = %d, %d × %d = %d이므로 %d + %d = %d입니다." % (a, o, a * o, a, 10 * t, a * 10 * t, a * o, a * 10 * t, ans),
                topic="(세 자리 수)×(두 자리 수)", level="하")


def q3(r):
    while True:
        d = r.randint(13, 48)
        q = r.randint(3, 9)
        rem = r.randint(1, d - 1)
        n = d * q + rem
        if 100 <= n <= 999 and rem >= 3:
            break
    ans = qr(q, rem)
    wrong = [qr(q - 1, rem + d), qr(q + 1, rem - 1), qr(q, rem - 1), qr(q, d - rem), qr(rem, q), qr(q - 1, rem)]
    ch, a = shuf(r, ans, [w for w in wrong if w != ans])
    return dict(type="mc", prompt="%d ÷ %d의 몫과 나머지를 바르게 구한 것은 어느 것입니까?" % (n, d), choices=ch, answer=a,
                why="%d × %d = %d, %d − %d = %d(< %d)." % (d, q, d * q, n, d * q, rem, d), topic="나머지가 있는 나눗셈", level="하")


def q4(r):
    while True:
        d, q = r.randint(12, 39), r.randint(11, 29)
        rem = r.randint(1, d - 1)
        n = d * q + rem
        if n <= 999 and q < rem:      # 나머지가 몫보다 커야 '나누는 수·몫을 바꾼 식'이 틀린 식이 된다(정답 하나)
            break
    eq = "%d × %d + %d = %d" % (d, q, rem, n)
    ans = "%d ÷ %d = %d … %d" % (n, d, q, rem)
    assert not rem < q and rem < d
    wrong = ["%d ÷ %d = %d … %d" % (n, q, d, rem),
             "%d ÷ %d = %d … %d" % (d * q, d, q, rem), "%d ÷ %d = %d … %d" % (n, d, rem, q),
             "%d ÷ %d = %d … %d" % (n + rem, d, q, rem), "%d ÷ %d = %d" % (n, d, q)]
    ch, a = shuf(r, ans, wrong)
    return dict(type="mc", prompt="어떤 나눗셈을 하고 계산이 맞았는지 확인한 식이 다음과 같습니다. 이 나눗셈식으로 알맞은 것은 어느 것입니까?\n%s" % eq,
                choices=ch, answer=a, why="나누는 수 × 몫 + 나머지 = 나누어지는 수이고, 나머지 %s 나누는 수 %d보다 작아야 합니다. (%s 나머지 %s %d보다 커서 틀린 식)" % (J(rem, "은/는"), d, J("%d ÷ %d" % (n, q), "은/는"), J(rem, "이/가"), q),
                topic="나눗셈의 검산", level="하")


def q5(r):
    a, b, c = r.randint(15, 36), r.randint(105, 480), r.randint(5, 30)
    thing, box = r.choice([("사과", "상자"), ("연필", "묶음"), ("귤", "상자"), ("구슬", "봉지")])
    ans = a * b + c
    wrong = [a * b, a * b - c, a * (b + c), (a + c) * b, ans + a]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%s 한 %s에 %d개씩 %d%s 있고, 낱개로 %d개가 더 있습니다. %s 모두 몇 개입니까?" % (J(thing, "이/가"), box, a, b, box, c, J(thing, "은/는")),
                choices=[x + "개" for x in ch], answer=an, why="%d × %d + %d = %d" % (a, b, c, ans), topic="곱셈의 활용", level="중")


def q6(r):
    while True:
        d = r.randint(12, 35)
        n = r.randint(150, 900)
        q, rem = divmod(n, d)
        if rem > 0 and q >= 5:
            break
    ans = q + 1
    wrong = [q, q + 2, q - 1, rem, d]
    ch, a = mc(r, ans, wrong, lo=0)
    kind = r.choice(["버스", "상자", "봉지"])
    if kind == "버스":
        prompt = "학생 %d명이 버스를 타려고 합니다. 버스 한 대에 %d명씩 탈 수 있다면, 학생이 모두 타려면 버스는 적어도 몇 대 필요합니까?" % (n, d)
        cnt, T = "대", ("학생", "명", "타야")
    elif kind == "상자":
        prompt = "공책 %d권을 상자 한 개에 %d권씩 담으려고 합니다. 공책을 빠짐없이 모두 담으려면 상자는 적어도 몇 개 필요합니까?" % (n, d)
        cnt, T = "개", ("공책", "권", "담아야")
    else:
        prompt = "쿠키 %d개를 봉지 한 개에 %d개씩 담으려고 합니다. 쿠키를 빠짐없이 모두 담으려면 봉지는 적어도 몇 개 필요합니까?" % (n, d)
        cnt, T = "개", ("쿠키", "개", "담아야")
    return dict(type="mc", prompt=prompt, choices=[c + cnt for c in ch], answer=a,
                why="%d ÷ %d = %d … %d. 남은 %d%s도 %s 하므로 %d + 1 = %d%s." % (n, d, q, rem, rem, T[1], T[2], q, ans, cnt), topic="나눗셈의 활용(올림)", level="중")


def q7(r):
    while True:
        d = r.randint(14, 58)
        lim = r.randint(400, 990)
        if lim % d:
            break
    kind = r.choice(["곱", "곱2"])
    ans = (lim - 1) // d
    assert ans * d < lim <= (ans + 1) * d
    wrong = [ans + 1, ans - 1, lim // 10, ans + 2, ans - 2]
    ch, a = mc(r, ans, wrong, lo=0)
    expr = "□ × %d < %d" % (d, lim) if kind == "곱" else "%d × □ < %d" % (d, lim)
    return dict(type="mc", prompt="□ 안에 들어갈 수 있는 자연수 중에서 가장 큰 수는 얼마입니까?\n%s" % expr, choices=ch, answer=a,
                why="%d ÷ %d = %d … %d이므로 %d × %d = %d < %d, %d × %d = %d ≥ %d." % (lim, d, lim // d, lim % d, d, ans, d * ans, lim, d, ans + 1, d * (ans + 1), lim),
                topic="곱셈과 어림", level="중")


def q8(r):
    while True:
        d = r.randint(12, 29)
        q = r.randint(11, 39)
        rem = r.randint(1, d - 1)
        x = d * q + rem
        if x <= 999:
            break
    ans = x * d
    wrong = [q * d, (q + rem) * d, x * d - d, x + d, (d * q) * d]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="어떤 수에 %s 곱해야 할 것을 잘못하여 %s 나누었더니 몫이 %d, 나머지가 %s습니다. 바르게 계산한 값은 얼마입니까?" % (J(d, "을/를"), J(d, "으로/로"), q, J(rem, "이었/였")),
                choices=ch, answer=a, why="어떤 수 = %d × %d + %d = %d. 바르게 계산하면 %d × %d = %d." % (d, q, rem, x, x, d, ans), topic="잘못 계산한 식", level="중")


def q9(r):
    d = r.randint(13, 49)
    big = r.choice([True, False])
    sols = [n for n in range(100, 1000) if n % d == d - 1]
    ans = max(sols) if big else min(sols)
    alt = [n for n in range(100, 1000) if n % d == 0]
    wrong = ([max(alt), sols[-2], max(alt) - 1, 999] if big else [min(alt), sols[1], min(alt) + 1, 100]) + [ans + 1, ans - 1]
    ch, a = mc(r, ans, wrong, lo=99, hi=999)
    return dict(type="mc", prompt="세 자리 수를 %s 나누었을 때 나머지가 될 수 있는 수 중 가장 큰 수가 나왔습니다. 나누어지는 세 자리 수가 될 수 있는 수 중에서 가장 %s 수는 얼마입니까?" % (J(d, "으로/로"), "큰" if big else "작은"),
                choices=ch, answer=a, why="나머지는 %d. %s 나눈 나머지가 %d인 세 자리 수 중 가장 %s 수는 %d." % (d - 1, J(d, "으로/로"), d - 1, "큰" if big else "작은", ans),
                topic="나머지의 성질", level="상")


def q10(r):
    while True:
        cards = r.sample(range(1, 10), 5)
        best, arr = 0, None
        for p in itertools.permutations(cards):
            v = (100 * p[0] + 10 * p[1] + p[2]) * (10 * p[3] + p[4])
            if v > best:
                best, arr = v, p
        s = sorted(cards, reverse=True)
        naive = (100 * s[0] + 10 * s[1] + s[2]) * (10 * s[3] + s[4])
        if naive != best:
            break
    ans = best
    s2 = (100 * s[0] + 10 * s[2] + s[4]) * (10 * s[1] + s[3])
    s3 = (100 * s[1] + 10 * s[2] + s[3]) * (10 * s[0] + s[4])
    wrong = [naive, s2, s3, best - 10, best + 90]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="숫자 카드 %s 한 번씩 모두 사용하여 (세 자리 수) × (두 자리 수)의 곱셈식을 만들려고 합니다. 곱이 가장 클 때의 곱은 얼마입니까?" % (", ".join(map(str, cards[:-1])) + ", " + jo(cards[-1], "을", "를")),
                choices=ch, answer=a, why="큰 숫자를 세 자리 수의 백의 자리와 두 자리 수의 십의 자리에 놓고 비교하면 %d%d%d × %d%d = %d (모든 경우를 따져 확인)." % (arr + (best,)),
                topic="곱이 가장 큰 곱셈식", level="상")


def q11(r):
    d, q = r.randint(13, 39), r.randint(12, 30)
    big, small = d * q + d - 1, d * q + 1
    assert big <= 9999
    ans = big + small
    wrong = [big + d * q, d * q * 2, big + small - 1, big + small + d - 1, (d * q + d) + d * q]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="어떤 수를 %s 나누었더니 몫이 %d이고 나머지가 있었습니다. 어떤 수가 될 수 있는 수 중에서 가장 큰 수와 가장 작은 수의 합은 얼마입니까?" % (J(d, "으로/로"), q),
                choices=ch, answer=a, why="나머지는 1부터 %d까지. 가장 큰 수 %d × %d + %d = %d, 가장 작은 수 %d × %d + 1 = %d. 합 %d." % (d - 1, d, q, d - 1, big, d, q, small, ans),
                topic="몫과 나머지로 나누어지는 수 찾기", level="상")


def q12(r):
    while True:
        x, a = r.choice(range(450, 990, 10)), r.randint(12, 28)
        y, b = r.choice(range(250, 700, 50)), r.randint(11, 25)
        tot = x * a + y * b
        pay = (tot // 10000 + 1) * 10000
        if tot < 50000 and pay - tot >= 500:
            break
    ans = pay - tot
    wrong = [pay - x * a, pay - (x + y) * (a + b) if pay > (x + y) * (a + b) else ans + 1000, ans + 1000, ans - 100, pay - x * b - y * a]
    ch, an = mc(r, ans, [w for w in wrong if w > 0], lo=0)
    return dict(type="mc", prompt="한 권에 %d원인 공책 %d권과 한 자루에 %d원인 연필 %d자루를 사고 %d원을 냈습니다. 거스름돈으로 얼마를 받아야 합니까?" % (x, a, y, b, pay),
                choices=[c + "원" for c in ch], answer=an, why="%d × %d = %d, %d × %d = %d, 합 %d. %d − %d = %d." % (x, a, x * a, y, b, y * b, tot, pay, tot, ans),
                topic="곱셈의 활용(여러 단계)", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        d1, q1_ = r.randint(21, 45), r.randint(11, 25)
        r1 = r.randint(1, d1 - 1)
        x = d1 * q1_ + r1
        d2 = r.randint(13, 35)
        if x <= 999 and d2 != d1 and x % d2:
            break
    q2_, r2 = divmod(x, d2)
    ans = q2_ + r2
    return dict(type="short", prompt="어떤 수를 %s 나누었더니 몫이 %d, 나머지가 %s습니다. 어떤 수를 %s 나누었을 때의 몫과 나머지의 합을 구하시오." % (J(d1, "으로/로"), q1_, J(r1, "이었/였"), J(d2, "으로/로")),
                answer=str(ans), accept=[], why="어떤 수 = %d × %d + %d = %d. %d ÷ %d = %d … %d → %d + %d = %d." % (d1, q1_, r1, x, x, d2, q2_, r2, q2_, r2, ans),
                topic="검산식으로 어떤 수 구하기", level="중상")


def s14(r):
    while True:
        d = r.randint(14, 36)
        n = r.randint(300, 990)
        q, rem = divmod(n, d)
        if rem > 0:
            break
    need = d - rem
    thing = r.choice(["귤", "사탕", "딸기", "감자"])
    prompt = "%s %d개를 한 상자에 %d개씩 담아서 팔려고 합니다. 남는 것 없이 모두 상자에 가득 담으려면 %s 적어도 몇 개 더 있어야 하는지 구하시오. (풀이 과정을 쓰시오.)" % (thing, n, d, J(thing, "은/는"))
    return dict(type="essay", prompt=prompt, answer="%d개" % need, h=40,
                model="%d ÷ %d = %d … %d. %d상자에 담고 %d개가 남는다. 남은 %d개로 한 상자를 가득 채우려면 %d − %d = %d(개)가 더 있어야 한다." % (n, d, q, rem, q, rem, rem, d, rem, need),
                keyPoints=["%d ÷ %d = %d … %d" % (n, d, q, rem), "%d상자, %d개 남음" % (q, rem), "답 %d개" % need],
                rubric=[{"text": "나눗셈 %d ÷ %d = %d … %s 바르게 계산함" % (n, d, q, J(rem, "을/를")), "points": 4},
                        {"text": "%d상자에 담고 %d개가 남는다는 것을 앎" % (q, rem), "points": 2}, {"text": "더 있어야 하는 수 %d개" % need, "points": 2}],
                topic="나머지가 있는 나눗셈의 활용", level="중상")


def s15(r):
    # (1)의 나눗셈이 4학년 범위 (세 자리 수) ÷ (두 자리 수) 안에 들게: 잘못 곱한 결과가 세 자리 수
    while True:
        b = r.randint(12, 49)                      # 잘못 곱한 수
        a = (b % 10) * 10 + b // 10                # 바르게 곱해야 할 수(자리를 바꾼 수)
        n = r.randint(12, 79)
        if b % 10 and a != b and 100 <= n * b <= 999 and n not in (a, b) and n % 10:
            break
    wrongv = n * b
    ans = n * a
    prompt = ("어떤 수에 %s 곱해야 할 것을 잘못하여 두 숫자의 자리를 바꾼 %s 곱했더니 %s 되었습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 어떤 수를 구하시오.\n(2) 바르게 계산한 값을 구하시오.") % (jo(a, "을", "를"), jo(b, "을", "를"), jo(wrongv, "이", "가"))
    return dict(type="essay", prompt=prompt, answer="(1) %d (2) %d" % (n, ans), h=46,
                model="(1) 어떤 수 × %d = %d이므로 어떤 수 = %d ÷ %d = %d. (2) %d × %d = %d." % (b, wrongv, wrongv, b, n, n, a, ans),
                keyPoints=["어떤 수 × %d = %d" % (b, wrongv), "(1) %d" % n, "(2) %d" % ans],
                rubric=[{"text": "잘못 계산한 식 (어떤 수) × %d = %s 세움" % (b, J(wrongv, "을/를")), "points": 2}, {"text": "(1) 나눗셈으로 어떤 수 %s 구함" % J(n, "을/를"), "points": 4},
                        {"text": "(2) %d × %d = %d" % (n, a, ans), "points": 4}],
                topic="잘못 계산한 곱셈", level="상")


def s16(r):
    for _ in range(400):
        cards = r.sample(range(1, 10), 5)
        res = []
        for p in itertools.permutations(cards):
            n, d = 100 * p[0] + 10 * p[1] + p[2], 10 * p[3] + p[4]
            res.append((n // d, n, d))
        mq = max(x[0] for x in res)
        top = [x for x in res if x[0] == mq]
        s = sorted(cards, reverse=True)
        N = 100 * s[0] + 10 * s[1] + s[2]
        D = 10 * s[4] + s[3]
        if len(top) == 1 and top[0][1:] == (N, D) and N % D:
            break
    else:
        raise AssertionError
    q, rem = divmod(N, D)
    assert D * q + rem == N and 0 < rem < D
    cs = ", ".join(map(str, cards[:-1])) + ", " + jo(cards[-1], "을", "를")
    prompt = ("숫자 카드 %s 한 번씩 모두 사용하여 (세 자리 수) ÷ (두 자리 수)의 나눗셈식을 만들려고 합니다. 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 몫이 가장 크게 되는 나눗셈식을 만들려면 나누어지는 수와 나누는 수를 각각 어떻게 만들어야 하는지 쓰고, 그 나눗셈식을 쓰시오.\n"
              "(2) (1)의 나눗셈식의 몫과 나머지를 구하고, 계산이 맞았는지 확인하는 식을 쓰시오.") % cs
    return dict(type="essay", prompt=prompt, answer="(1) %d ÷ %d (2) 몫 %d, 나머지 %d, %d × %d + %d = %d" % (N, D, q, rem, D, q, rem, N), h=62,
                model=("(1) 나누어지는 수는 가장 크게, 나누는 수는 가장 작게 만든다. 가장 큰 세 자리 수 %d, 남은 %d, %s 만든 가장 작은 두 자리 수 %d → %d ÷ %d. " % (N, s[3], J(s[4], "으로/로"), D, N, D))
                      + "(2) %d ÷ %d = %d … %d. 확인: %d × %d = %d, %d + %d = %d." % (N, D, q, rem, D, q, D * q, D * q, rem, N),
                keyPoints=["나누어지는 수 가장 크게 %d" % N, "나누는 수 가장 작게 %d" % D, "몫 %d 나머지 %d" % (q, rem), "검산 %d × %d + %d = %d" % (D, q, rem, N)],
                rubric=[{"text": "나누어지는 수는 가장 큰 세 자리 수 %s 만듦" % J(N, "으로/로"), "points": 3}, {"text": "나누는 수는 남은 카드로 가장 작은 두 자리 수 %s 만듦" % J(D, "으로/로"), "points": 3},
                        {"text": "(2) 몫 %s 구함" % J(q, "을/를"), "points": 3}, {"text": "(2) 나머지 %s 구함" % J(rem, "을/를"), "points": 2},
                        {"text": "(2) 확인하는 식 %d × %d + %d = %d" % (D, q, rem, N), "points": 3}],
                topic="몫이 가장 큰 나눗셈식", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
