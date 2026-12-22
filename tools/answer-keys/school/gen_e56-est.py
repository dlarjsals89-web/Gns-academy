#!/usr/bin/env python3
"""초5-14 「수의 범위와 어림하기」(e56-est) ③ 응용·심화 — 학교 시험형 20회분 (2층 초등팀, 2026-12-22 새 소단원).
범위(2022 개정 초5-2): 이상·이하·초과·미만과 수의 범위(수직선), 올림·버림·반올림, 어림하기의 활용, 어림하기 전의 수의 범위.
모든 정답은 e_el_lib.est (Fraction + 자릿수 방법 검산) 과 전수 조사로 구한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from e56_util import dec, jo, smc, ess, ess2
from e_el_lib import mc2, make_even, est, PLACE, nat_range, in_range, numline_svg, MODES

META = dict(unit="e56-est", tag="초5-14", title="수의 범위와 어림하기", grade="초5")
LO, HI = ("이상", "초과"), ("이하", "미만")


def q1(r):
    n = r.randint(12, 88)
    k = r.choice(["이상", "초과", "이하", "미만"])
    hit = lambda x: {"이상": x >= n, "초과": x > n, "이하": x <= n, "미만": x < n}[k]
    pool = [F(n), F(n) + F(1, 2), F(n) - F(1, 2), F(n + 1), F(n - 1), F(n + 3), F(n - 4), F(10 * n + 1, 10), F(10 * n - 1, 10)]
    yes = [x for x in pool if hit(x)]; no = [x for x in pool if not hit(x)]
    if r.random() < .5:
        ans = r.choice(yes); others = r.sample(no, 4)
        if F(n) in no and F(n) not in others:
            others[0] = F(n)                       # 경곗값을 꼭 보기에 넣는다
        p = "다음 중 %d %s인 수는?" % (n, k)
    else:
        ans = F(n) if F(n) in no else r.choice(no)
        others = r.sample(yes, 4)
        if F(n) in yes and F(n) not in others:
            others[0] = F(n)
        p = "다음 중 %d %s인 수가 아닌 것은?" % (n, k)
    ch, a = smc(r, dec(ans), [dec(x) for x in others])
    # 검산: 보기 5개를 다시 판정
    flags = [hit(F(c)) for c in ch]
    assert (flags.count(True) == 1 and flags[int(a) - 1]) if "아닌" not in p else (flags.count(False) == 1 and not flags[int(a) - 1])
    return dict(type="mc", prompt=p, choices=ch, answer=a, why="%d %s인 수는 %s %s." % (n, k, jo(str(n), "을", "를"), "포함한다" if k in ("이상", "이하") else "포함하지 않는다"),
                topic="이상·이하·초과·미만의 뜻", level="하")


def q2(r):
    while True:
        a = r.randint(10, 60); b = a + r.randint(4, 12)
        k1, k2 = r.choice(LO), r.choice(HI)
        xs = [F(a), F(b), F(a - 1), F(b + 1), F(2 * a + 1, 2), F(2 * b - 1, 2), F(a + 2), F(10 * b + 3, 10), F(10 * a - 2, 10)]
        r.shuffle(xs); xs = xs[:8]
        if F(a) in xs and F(b) in xs:
            break
    ans = sum(1 for x in xs if in_range(x, a, k1, b, k2))
    ch, an = mc2(r, ans, [ans + 1, ans - 1, ans + 2, ans - 2], fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="다음 수 중에서 %d %s %d %s인 수는 모두 몇 개입니까?" % (a, k1, b, k2), box={"title": "", "lines": [",  ".join(dec(x) for x in xs)]}, choices=ch, answer=an,
                why="범위에 드는 수: %s → %d개." % (", ".join(dec(x) for x in xs if in_range(x, a, k1, b, k2)), ans), topic="수의 범위", level="하")


def q3(r):
    while True:
        u = r.choice([10, 100, 1000]); n = r.randint(1001, 9899)
        mode = r.choice(["올림", "버림"])
        vals = {int(est(n, uu, m)) for uu in (10, 100, 1000) for m in MODES}
        if len(vals) >= 5 and n % u:
            break
    ans = int(est(n, u, mode))
    ch, a = mc(r, ans, sorted(vals - {ans}, key=lambda v: abs(v - ans)))
    return dict(type="mc", prompt="%s %s하여 %s까지 나타낸 수는?" % (jo(str(n), "을", "를"), mode, PLACE[u]), choices=ch, answer=a,
                why="%s 아래 수를 %s → %d." % (PLACE[u], "올린다" if mode == "올림" else "버린다", ans), topic=mode, level="하")


def q4(r):
    while True:
        u = r.choice([F(1, 10), F(1, 100)]); x = F(r.randint(1001, 9998), 1000)
        mode = r.choice(MODES)
        vals = {est(x, uu, m) for uu in (F(1, 10), F(1, 100), 1) for m in MODES}
        ans = est(x, u, mode)
        if len(vals) >= 5 and (ans / u).numerator % 10 and (x * 1000).numerator % 10:
            break
    ch, a = mc(r, ans, sorted(vals - {ans}, key=lambda v: abs(v - ans)), fmt=dec)
    return dict(type="mc", prompt="%s %s하여 %s까지 나타낸 수는?" % (jo(dec(x), "을", "를"), mode, PLACE[u]), choices=ch, answer=a,
                why="%s 아래 수를 살펴 %s → %s." % (PLACE[u], mode, dec(ans)), topic="소수의 어림", level="중하")


def q5(r):
    a = r.randint(3, 70); b = a + r.randint(3, 6)
    k1, k2 = r.choice(LO), r.choice(HI)
    t0 = a - r.randint(1, 2)
    ticks = list(range(t0, t0 + 10))
    assert b in ticks
    say = lambda x1, x2: "%d %s %d %s인 수" % (a, x1, b, x2)
    ans = say(k1, k2)
    wrong = [say(x1, x2) for x1 in LO for x2 in HI if (x1, x2) != (k1, k2)] + ["%d %s %d %s인 수" % (a + 1, k1, b - 1, k2)]
    ch, an = smc(r, ans, wrong)
    return dict(type="mc", prompt="수직선에 나타낸 수의 범위를 바르게 쓴 것은?", figure=numline_svg(a, k1, b, k2, ticks), choices=ch, answer=an,
                why="%d: %s → %s, %d: %s → %s." % (a, "●" if k1 == "이상" else "○", k1, b, "●" if k2 == "이하" else "○", k2), topic="수의 범위를 수직선에 나타내기", level="중하")


def q6(r):
    a = r.randint(8, 60); b = a + r.randint(6, 25)
    k1, k2 = r.choice(LO), r.choice(HI)
    xs = nat_range(a, k1, b, k2)
    ans = len(xs)
    assert ans == b - a + 1 - (k1 == "초과") - (k2 == "미만")
    ch, an = mc2(r, ans, [b - a, b - a + 1, b - a - 1, b - a + 2, b - a - 2], fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="%d %s %d %s인 자연수는 모두 몇 개입니까?" % (a, k1, b, k2), choices=ch, answer=an,
                why="%d부터 %d까지의 자연수이므로 %d − %d + 1 = %d(개)." % (xs[0], xs[-1], xs[-1], xs[0], ans), topic="수의 범위에 드는 자연수", level="중")


def q7(r):
    while True:
        n = r.randint(1201, 9799)
        (m1, u1), (m2, u2) = r.sample([(m, u) for m in MODES for u in (10, 100, 1000)], 2)
        v1, v2 = int(est(n, u1, m1)), int(est(n, u2, m2))
        if v1 != v2 and n % 100 not in (0, 50) and n % 10 != 5 and n % 1000 != 500:
            break
    ans = abs(v1 - v2)
    ch, an = mc2(r, ans, [abs(v1 - n), abs(v2 - n), ans + 10, ans + 100, abs(ans - 100), abs(ans - 10)], lo=0)
    return dict(type="mc", prompt="%s %s하여 %s까지 나타낸 수와 %s하여 %s까지 나타낸 수의 차는?" % (jo(str(n), "을", "를"), m1, PLACE[u1], m2, PLACE[u2]), choices=ch, answer=an,
                why="%s: %d, %s: %d → 차 %d." % (m1, v1, m2, v2, ans), topic="올림·버림·반올림 비교", level="중")


def q8(r):
    kind = r.choice(["공책", "끈", "케이블카"])
    if kind == "공책":
        n = r.randint(23, 98); p = r.choice([4500, 5000, 5500, 6000, 7000, 8000])
        if n % 10 == 0:
            n += 3
        k = int(est(n, 10, "올림")) // 10
        assert (k - 1) * 10 < n <= k * 10
        ans = k * p
        ch, an = mc2(r, ans, [(k - 1) * p, (k + 1) * p, n * p // 10, k * 1000], fmt=lambda v: "%d원" % v, lo=0)
        return dict(type="mc", prompt="공책 %d권이 필요합니다. 문구점에서 공책을 10권씩 묶음으로만 팔고 한 묶음에 %d원일 때, 공책을 사는 데 필요한 돈은 최소 얼마입니까?" % (n, p),
                    choices=ch, answer=an, why="%s 올림하여 십의 자리까지 나타내면 %d → %d묶음, %d × %d = %d(원)." % (jo(str(n), "을", "를"), k * 10, k, p, k, ans), topic="올림의 활용", level="중")
    if kind == "끈":
        n = r.randint(230, 980); p = r.choice([700, 800, 900, 1200, 1500])
        if n % 100 == 0:
            n += 30
        k = int(est(n, 100, "올림")) // 100
        assert (k - 1) * 100 < n <= k * 100
        ans = k * p
        ch, an = mc2(r, ans, [(k - 1) * p, (k + 1) * p, k * 100, (k + 2) * p], fmt=lambda v: "%d원" % v, lo=0)
        return dict(type="mc", prompt="선물을 포장하는 데 끈 %d cm가 필요합니다. 끈을 1 m 단위로만 팔고 1 m에 %d원일 때, 끈을 사는 데 필요한 돈은 최소 얼마입니까?" % (n, p),
                    choices=ch, answer=an, why="%d cm를 올림하여 백의 자리까지 나타내면 %d cm = %d m, %d × %d = %d(원)." % (n, k * 100, k, p, k, ans), topic="올림의 활용", level="중")
    n = r.randint(123, 487)
    if n % 10 == 0:
        n += 7
    k = int(est(n, 10, "올림")) // 10
    assert (k - 1) * 10 < n <= k * 10
    ch, an = mc2(r, k, [k - 1, k + 1, n // 100 + 1, k + 2], fmt=lambda v: "%d번" % v, lo=0)
    return dict(type="mc", prompt="관광객 %d명이 케이블카를 타려고 합니다. 케이블카 한 대에 10명까지 탈 수 있을 때, 관광객이 모두 타려면 케이블카는 최소 몇 번 운행해야 합니까?" % n,
                choices=ch, answer=an, why="%d번 운행하면 %d명밖에 못 타므로 남는 사람까지 태우려면 올림 → %d번." % (k - 1, (k - 1) * 10, k), topic="올림의 활용", level="중")


def q9(r):
    kind = r.choice(["지폐", "상자", "리본"])
    if kind == "지폐":
        n = r.randint(12, 97) * 1000 + r.randint(1, 99) * 10
        ans = int(est(n, 1000, "버림"))
        assert ans <= n < ans + 1000
        ch, an = mc2(r, ans, [ans + 1000, ans - 1000, n - n % 100, ans + 2000], fmt=lambda v: "%d원" % v, lo=0)
        return dict(type="mc", prompt="저금통에 모은 동전을 세어 보니 %d원이었습니다. 이 돈을 1000원짜리 지폐로 바꾼다면 최대 얼마까지 바꿀 수 있습니까?" % n, choices=ch, answer=an,
                    why="1000원이 안 되는 돈은 바꿀 수 없으므로 버림 → %d원." % ans, topic="버림의 활용", level="중")
    if kind == "상자":
        n = r.randint(230, 980); p = r.choice([3000, 4000, 5000, 6000])
        if n % 10 == 0:
            n += 4
        k = int(est(n, 10, "버림")) // 10
        assert k * 10 <= n < (k + 1) * 10
        ans = k * p
        ch, an = mc2(r, ans, [(k + 1) * p, (k - 1) * p, (k + 2) * p, (k - 2) * p], fmt=lambda v: "%d원" % v, lo=0)
        return dict(type="mc", prompt="과수원에서 딴 복숭아 %d개를 한 상자에 10개씩 담아 한 상자에 %d원씩 받고 팔려고 합니다. 상자에 담은 복숭아만 팔 수 있을 때, 받을 수 있는 돈은 최대 얼마입니까?" % (n, p),
                    choices=ch, answer=an, why="%s 버림하여 십의 자리까지 나타내면 %d → %d상자, %d × %d = %d(원)." % (jo(str(n), "을", "를"), k * 10, k, p, k, ans), topic="버림의 활용", level="중")
    n = r.randint(230, 980)
    if n % 100 == 0:
        n += 40
    k = int(est(n, 100, "버림")) // 100
    assert k * 100 <= n < (k + 1) * 100
    ch, an = mc2(r, k, [k + 1, k - 1, k + 2, n // 10], fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt="리본 한 개를 만드는 데 끈이 1 m 필요합니다. 끈 %d cm로 리본을 최대 몇 개까지 만들 수 있습니까?" % n, choices=ch, answer=an,
                why="1 m가 안 되는 끈으로는 만들 수 없으므로 버림 → %d cm → %d개." % (k * 100, k), topic="버림의 활용", level="중")


def q10(r):
    u = r.choice([10, 100]); mode = r.choice(MODES)
    N = u * r.randint(12, 88)
    c = [m for m in range(N - 2 * u, N + 2 * u) if est(m, u, mode) == N]
    assert len(c) == u and c == list(range(c[0], c[-1] + 1))
    ask = r.choice(["합", "큰", "작은"])
    ans = {"합": c[0] + c[-1], "큰": c[-1], "작은": c[0]}[ask]
    wrong = [N + u - 1, N - u + 1, N + u // 2, N - u // 2, N + u // 2 - 1, N - u // 2 + 1, N] if ask != "합" else [2 * N, 2 * N - 1, 2 * N + u - 1, 2 * N - u + 1, 2 * N + 1, 2 * N - u, 2 * N + u]
    ch, an = mc2(r, ans, [w for w in wrong if w != ans], lo=0)
    p = "%s하여 %s까지 나타내면 %s 되는 자연수 중에서 " % (mode, PLACE[u], jo(str(N), "이", "가")) + ("가장 큰 수와 가장 작은 수의 합은?" if ask == "합" else "가장 %s 수는?" % ask)
    return dict(type="mc", prompt=p, choices=ch, answer=an, why="될 수 있는 수는 %d부터 %d까지 → %d." % (c[0], c[-1], ans), topic="어림하기 전의 수의 범위", level="중상")


def q11(r):
    while True:
        ds = r.sample(range(0, 10), 4)
        big = r.random() < .5
        perms = [int("".join(map(str, p))) for p in itertools.permutations(ds) if p[0] != 0]
        n = max(perms) if big else min(perms)
        u = r.choice([100, 1000]); mode = r.choice(MODES)
        vals = {int(est(n, uu, m)) for uu in (10, 100, 1000) for m in MODES}
        if len(vals) >= 5 and n % u:
            break
    # 검산: 큰 수는 큰 숫자부터, 작은 수는 0이 아닌 가장 작은 숫자를 맨 앞에
    s = sorted(ds, reverse=big)
    if not big and s[0] == 0:
        k = next(i for i, d in enumerate(s) if d)
        s = [s[k]] + s[:k] + s[k + 1:]
    assert n == int("".join(map(str, s)))
    ans = int(est(n, u, mode))
    ch, an = mc(r, ans, sorted(vals - {ans}, key=lambda v: abs(v - ans)))
    return dict(type="mc", prompt="수 카드 4장을 한 번씩 모두 사용하여 만들 수 있는 가장 %s 네 자리 수를 %s하여 %s까지 나타낸 수는?" % ("큰" if big else "작은", mode, PLACE[u]),
                box={"title": "", "lines": ["   ".join("[ %d ]" % d for d in ds)]}, choices=ch, answer=an,
                why="가장 %s 네 자리 수는 %d → %s하여 %s까지 %d." % ("큰" if big else "작은", n, mode, PLACE[u], ans), topic="수 카드와 어림", level="상")


def q12(r):
    u = r.choice([10, 100])
    m1, m2 = r.choice([("올림", "반올림"), ("버림", "반올림"), ("올림", "버림")])
    N = u * r.randint(12, 88)
    if (m1, m2) == ("올림", "버림"):
        # 올림하면 N+u, 버림하면 N 인 자연수
        c = [m for m in range(N - 2 * u, N + 3 * u) if est(m, u, "올림") == N + u and est(m, u, "버림") == N]
        assert c == list(range(N + 1, N + u))
        p = "어떤 자연수를 올림하여 %s까지 나타내면 %d이고, 버림하여 %s까지 나타내면 %d입니다. 어떤 자연수가 될 수 있는 수는 모두 몇 개입니까?" % (PLACE[u], N + u, PLACE[u], N)
    else:
        c = [m for m in range(N - 2 * u, N + 3 * u) if est(m, u, m1) == N and est(m, u, m2) == N]
        p = "어떤 자연수를 %s하여 %s까지 나타낸 수와 %s하여 %s까지 나타낸 수가 모두 %d입니다. 어떤 자연수가 될 수 있는 수는 모두 몇 개입니까?" % (m1, PLACE[u], m2, PLACE[u], N)
    assert c == list(range(c[0], c[-1] + 1))
    ans = len(c)
    ch, an = mc2(r, ans, [u, u // 2, u // 2 + 1, u - 1, u + 1, u // 2 - 1, ans + 2], fmt=lambda v: "%d개" % v, lo=0)
    return dict(type="mc", prompt=p, choices=ch, answer=an, why="두 조건을 모두 만족하는 수는 %d부터 %d까지 → %d개." % (c[0], c[-1], ans), topic="두 가지 어림 조건", level="상")


def s13(r):
    bounds = r.choice([(2, 5, 10, 20), (3, 5, 10, 25), (1, 3, 7, 15)])
    base = r.choice([2500, 3000, 3500])
    fees = [base, base + r.choice([500, 1000]), 0, 0]
    fees[2] = fees[1] + r.choice([1000, 1500]); fees[3] = fees[2] + r.choice([1500, 2000])
    rows = [["%d kg 이하" % bounds[0], "%d원" % fees[0]]] + [["%d kg 초과 %d kg 이하" % (bounds[i - 1], bounds[i]), "%d원" % fees[i]] for i in range(1, 4)]

    def fee(w):
        for b, f in zip(bounds, fees):
            if w <= b:
                return f
    while True:
        ws = [F(r.choice(bounds[:3])), F(r.randint(10 * bounds[0] + 1, 10 * bounds[3] - 1), 10), F(r.randint(5, 10 * bounds[2]), 10)]
        if len(set(ws)) == 3 and len({fee(w) for w in ws}) >= 2:
            break
    r.shuffle(ws)
    ans = sum(fee(w) for w in ws)
    # 검산: 구간 번호를 직접 세어 다시 계산
    chk = sum(fees[sum(1 for b in bounds if w > b)] for w in ws)
    assert ans == chk
    return dict(type="short", prompt="어느 택배 회사의 무게별 요금표입니다. 무게가 %s kg, %s kg, %s kg인 상자 3개를 각각 따로 보낼 때 내야 하는 요금은 모두 얼마입니까?" % tuple(dec(w) for w in ws),
                table={"head": ["무게", "요금"], "rows": rows}, answer=str(ans), accept=["%d원" % ans, "%d 원" % ans], unit="원",
                why=" + ".join("%d" % fee(w) for w in ws) + " = %d(원). 경곗값(이하)은 그 구간에 포함된다." % ans, topic="수의 범위의 활용", level="중상")


def s14(r):
    u = r.choice([100, 1000])
    N = u * r.randint(12, 88)
    c = [m for m in range(N - u, N + u) if est(m, u, "반올림") == N]
    lo, hi = c[0], c[-1]
    assert (lo, hi) == (N - u // 2, N + u // 2 - 1)
    what = r.choice(["어느 축구 경기장에 입장한 관중 수", "어느 도서관의 하루 방문자 수", "어느 마을의 인구"])
    below = {100: "십의 자리", 1000: "백의 자리"}[u]
    return ess("%s 반올림하여 %s까지 나타내었더니 %d명이었습니다. 실제 수가 가장 많을 때와 가장 적을 때는 각각 몇 명인지 구하시오." % (jo(what, "을", "를"), PLACE[u], N),
               "가장 많을 때 %d명, 가장 적을 때 %d명" % (hi, lo),
               "%s에서 올려서 %s 되는 수 중 가장 작은 수는 %d, 버려서 %s 되는 수 중 가장 큰 수는 %d이다. 따라서 가장 적을 때 %d명, 가장 많을 때 %d명." % (
                   below, jo(str(N), "이", "가"), lo, jo(str(N), "이", "가"), hi, lo, hi),
               [("반올림하여 %s 되는 수의 범위(%s 숫자가 5 이상이면 올림, 4 이하이면 버림)를 이용" % (jo(str(N), "이", "가"), below), 2), ("가장 적을 때 %d명" % lo, 3), ("가장 많을 때 %d명" % hi, 3)],
               h=44, topic="반올림하기 전의 수의 범위", level="중상")


def s15(r):
    while True:
        cls = r.randint(21, 34); each = r.choice([3, 4, 6, 7, 8]); n = cls * each
        if n % 10 and n > 100:
            break
    p = r.choice([800, 900, 1200, 1500])
    k = int(est(n, 10, "올림")) // 10
    assert (k - 1) * 10 < n <= k * 10
    left = k * 10 - n
    head = "학생 %d명에게 색종이를 %d장씩 나누어 주려고 합니다. 문구점에서 색종이를 10장씩 묶음으로만 팔고 한 묶음에 %d원일 때, 다음 물음에 답하시오." % (cls, each, p)
    return ess2(head, "색종이를 최소 몇 묶음 사야 하는지 구하시오.", "색종이를 사는 데 필요한 돈과 나누어 주고 남는 색종이의 수를 구하시오.",
                "(1) %d묶음 (2) %d원, %d장" % (k, k * p, left),
                "(1) 필요한 색종이는 %d × %d = %d(장). %s 올림하여 십의 자리까지 나타내면 %d이므로 %d묶음. (2) %d × %d = %d(원), 남는 색종이는 %d − %d = %d장." % (
                    cls, each, n, jo(str(n), "을", "를"), k * 10, k, p, k, k * p, k * 10, n, left),
                [("(1) 필요한 색종이 %d장" % n, 2), ("(1) 올림하여 %d묶음" % k, 3), ("(2) 필요한 돈 %d원" % (k * p), 3), ("(2) 남는 색종이 %d장" % left, 2)],
                h=58, topic="올림의 활용", level="상")


def s16(r):
    while True:
        A = 10 * r.randint(12, 97)
        mode1 = r.choice(["버림", "올림"])
        B = r.choice([A, A + 10, A - 10])
        c1 = [m for m in range(A - 30, A + 30) if est(m, 10, mode1) == A]
        c2 = [m for m in range(B - 30, B + 30) if est(m, 10, "반올림") == B]
        both = [m for m in c1 if m in c2]
        if 2 <= len(both) <= 5:
            break
    assert c1 == list(range(c1[0], c1[0] + 10)) and c2 == list(range(B - 5, B + 5))
    head = "어떤 자연수를 %s하여 십의 자리까지 나타내면 %d이고, 반올림하여 십의 자리까지 나타내면 %d입니다. 다음 물음에 답하시오." % (mode1, A, B)
    return ess2(head, "%s하여 십의 자리까지 나타내면 %s 되는 자연수의 범위를 이상과 이하를 써서 나타내시오." % (mode1, jo(str(A), "이", "가")),
                "어떤 자연수가 될 수 있는 수를 모두 구하시오.",
                "(1) %d 이상 %d 이하 (2) %s" % (c1[0], c1[-1], ", ".join(map(str, both))),
                "(1) %s하여 %s 되는 자연수는 %d 이상 %d 이하. (2) 반올림하여 %s 되는 자연수는 %d 이상 %d 이하. 두 범위에 모두 드는 수는 %s." % (
                    mode1, jo(str(A), "이", "가"), c1[0], c1[-1], jo(str(B), "이", "가"), c2[0], c2[-1], ", ".join(map(str, both))),
                [("(1) %d 이상 %d 이하" % (c1[0], c1[-1]), 5), ("(2) 반올림하여 %s 되는 범위 %d 이상 %d 이하" % (jo(str(B), "이", "가"), c2[0], c2[-1]), 4),
                 ("(2) 두 범위에 모두 드는 수 %s (모두 써야 함)" % ", ".join(map(str, both)), 5)],
                h=66, topic="두 가지 어림 조건", level="최상")


if __name__ == "__main__":
    even, _pos = make_even()
    run(META, [even(f) for f in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]])
    print("  정답 번호 분포 ①~⑤:", _pos)
