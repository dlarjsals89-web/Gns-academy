#!/usr/bin/env python3
"""초5-14 「수의 범위와 어림하기」(e56-est) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 초등팀, 2026-12-22 새 소단원).
범위(2022 개정 초5-2): 이상·이하·초과·미만의 뜻과 수의 범위, 올림·버림·반올림, 어림하기의 활용.
모든 수치 정답은 e_el_lib.est (Fraction 계산 + 자릿수 방법 검산) 과 전수 조사로 구한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept, F
from e56_util import dec, jo
from e_el_lib import est, PLACE, nat_range, in_range

META = dict(unit="e56-est", tag="초5-14", title="수의 범위와 어림하기", grade="초5")
KINDS_LO, KINDS_HI = ("이상", "초과"), ("이하", "미만")


def b1(r):
    n = r.randint(5, 90)
    p, a = r.choice([("%s 같거나 큰 수를 %d ( )인 수라고 합니다.", "이상"), ("%s 같거나 작은 수를 %d ( )인 수라고 합니다.", "이하"),
                     ("%s보다 큰 수를 %d ( )인 수라고 합니다.", "초과"), ("%s보다 작은 수를 %d ( )인 수라고 합니다.", "미만")])
    return dict(prompt=p % (jo(str(n), "과", "와") if "같거나" in p else str(n), n), answer=a, topic="이상·이하·초과·미만의 뜻")


def b2(r):
    n = r.randint(11, 98)
    k = r.choice(["이상", "초과", "이하", "미만"])
    big = k in ("이하", "미만")
    c = [m for m in range(1, 200) if in_range(m, n if not big else 0, k if not big else "이상", n if big else 199, k if big else "이하")]
    ans = max(c) if big else min(c)
    return dict(prompt="%d %s인 자연수 중에서 가장 %s 수는 ( )입니다." % (n, k, "큰" if big else "작은"), answer=str(ans), topic="경곗값이 들어가는지",
                why="%s %s %s." % (jo(k, "은", "는"), jo(str(n), "을", "를"), "포함한다" if k in ("이상", "이하") else "포함하지 않는다"))


def b3(r):
    a = r.randint(3, 60); b = a + r.randint(3, 15)
    k1, k2 = r.choice(KINDS_LO), r.choice(KINDS_HI)
    ans = len(nat_range(a, k1, b, k2))
    return dict(prompt="%d %s %d %s인 자연수는 모두 ( )개입니다." % (a, k1, b, k2), answer=str(ans), accept=["%d개" % ans], topic="수의 범위에 드는 자연수",
                why="%d %s %d %s: %s" % (a, k1, b, k2, ", ".join(map(str, nat_range(a, k1, b, k2))) if ans <= 8 else "%d ~ %d" % (nat_range(a, k1, b, k2)[0], nat_range(a, k1, b, k2)[-1])))


def b4(r):
    a = r.randint(10, 50); b = a + r.randint(2, 6)
    k1, k2 = r.choice(KINDS_LO), r.choice(KINDS_HI)
    xs = [F(a), F(b), F(2 * a + 1, 2), F(a - 1), F(b + 1), F(2 * b - 1, 2)]
    r.shuffle(xs)
    xs = xs[:5]
    ans = sum(1 for x in xs if in_range(x, a, k1, b, k2))
    return dict(prompt="%s 중에서 %d %s %d %s인 수는 모두 ( )개입니다." % (", ".join(dec(x) for x in xs), a, k1, b, k2), answer=str(ans), accept=["%d개" % ans],
                topic="수의 범위에 드는 수 찾기", why="범위에 드는 수: " + (", ".join(dec(x) for x in xs if in_range(x, a, k1, b, k2)) or "없음"))


def _int_item(r, mode, topic):
    while True:
        u = r.choice([10, 100, 1000])
        n = r.randint(u * 2, u * 90) if u < 1000 else r.randint(2000, 98000)
        if n % u:
            break
    v = est(n, u, mode)
    return dict(prompt="%s %s하여 %s까지 나타내면 ( )입니다." % (jo(str(n), "을", "를"), mode, PLACE[u]), answer=dec(v), topic=topic)


def b5(r): return _int_item(r, "올림", "올림")
def b6(r): return _int_item(r, "버림", "버림")
def b7(r): return _int_item(r, "반올림", "반올림")


def b8(r):
    u = r.choice([10, 100, 1000])
    below = {10: "일의 자리", 100: "십의 자리", 1000: "백의 자리"}[u]
    if r.random() < .3:
        return dict(prompt="반올림하여 %s까지 나타낼 때 %s 숫자가 ( ) 이상이면 올립니다." % (PLACE[u], below), answer="5", topic="반올림하는 방법",
                    why="바로 아래 자리의 숫자가 0, 1, 2, 3, 4이면 버리고 5, 6, 7, 8, 9이면 올린다.")
    while True:
        n = r.randint(1234, 9876)
        ds = str(n)
        if len(set(ds)) == 4:
            break
    d = n // (u // 10) % 10
    assert ds[{10: 3, 100: 2, 1000: 1}[u]] == str(d)
    return dict(prompt="%s 반올림하여 %s까지 나타낼 때 살펴보는 %s 숫자는 ( )입니다." % (jo(str(n), "을", "를"), PLACE[u], below), answer=str(d),
                topic="반올림하는 방법", why="구하려는 자리 바로 아래 자리(%s)의 숫자는 %d → %s." % (below, d, "올린다" if d >= 5 else "버린다"))


def _dec_item(r, mode):
    while True:
        u = r.choice([F(1, 10), F(1, 100)])
        x = F(r.randint(1001, 9998), 1000)
        v = est(x, u, mode)
        # 끝자리가 0 으로 끝나는 답(3.0, 2.40)은 쓰는 방법이 갈릴 수 있어 내지 않는다
        if (v / u).numerator % 10 != 0 and (x * 1000).numerator % 10 != 0 and v != x:
            return x, u, v


def b9(r):
    mode = r.choice(["올림", "버림"])
    x, u, v = _dec_item(r, mode)
    return dict(prompt="%s %s하여 %s까지 나타내면 ( )입니다." % (jo(dec(x), "을", "를"), mode, PLACE[u]), answer=dec(v), topic="소수의 올림·버림")


def b10(r):
    x, u, v = _dec_item(r, "반올림")
    return dict(prompt="%s 반올림하여 %s까지 나타내면 ( )입니다." % (jo(dec(x), "을", "를"), PLACE[u]), answer=dec(v), topic="소수의 반올림")


def b11(r):
    u = r.choice([10, 100, 1000])
    n = u * r.randint(11, 89)
    mode = r.choice(["올림", "버림", "반올림"])
    v = est(n, u, mode)
    assert v == n
    return dict(prompt="%s %s하여 %s까지 나타내면 ( )입니다." % (jo(str(n), "을", "를"), mode, PLACE[u]), answer=str(n), topic="아래 자리가 모두 0인 수",
                why="%s 아래 수가 모두 0이므로 그대로 %d." % (PLACE[u], n))


def b12(r):
    u = r.choice([10, 100]); mode = r.choice(["올림", "버림", "반올림"])
    N = u * r.randint(12, 88)
    c = [m for m in range(N - 2 * u, N + 2 * u) if est(m, u, mode) == N]
    big = r.random() < .5
    ans = max(c) if big else min(c)
    assert c == list(range(c[0], c[-1] + 1)) and len(c) == u
    return dict(prompt="%s하여 %s까지 나타내면 %s 되는 가장 %s 자연수는 ( )입니다." % (mode, PLACE[u], jo(str(N), "이", "가"), "큰" if big else "작은"), answer=str(ans),
                topic="어림하기 전의 수", why="%d부터 %d까지의 자연수." % (c[0], c[-1]))


SIT = [("학생 %d명이 10명씩 타는 보트에 모두 탈 때 필요한 보트 수를 구하려면", "올림"),
       ("귤 %d개를 10개씩 상자에 담아 팔 때 팔 수 있는 상자 수를 구하려면", "버림"),
       ("끈 %d cm를 100 cm씩 잘라 만들 수 있는 리본 수를 구하려면", "버림"),
       ("색종이 %d장이 필요한데 10장씩 묶음으로만 팔 때 사야 하는 묶음 수를 구하려면", "올림"),
       ("길이가 %d mm인 연필의 길이를 1 cm 단위로 가장 가깝게 나타내려면", "반올림"),
       ("동전 %d0원을 1000원짜리 지폐로 바꿀 때 바꿀 수 있는 지폐 수를 구하려면", "버림")]


def b13(r):
    p, a = r.choice(SIT)
    n = r.randint(113, 187) if "연필" in p else r.randint(213, 987)
    if n % 10 in (0, 5):
        n += 1
    return dict(prompt=(p % n) + " ( )을 해야 합니다. (올림, 버림, 반올림 중 하나)", answer=a, topic="알맞은 어림 방법 고르기")


def b14(r):
    cap = r.choice([10, 100])
    n = r.randint(13, 98) if cap == 10 else r.randint(130, 980)
    if n % cap == 0:
        n += 1
    ans = int(est(n, cap, "올림")) // cap
    assert (ans - 1) * cap < n <= ans * cap
    p = ("학생 %d명이 10명씩 타는 승합차에 모두 타려면 적어도 ( )번 운행해야 합니다." % n) if cap == 10 else (
        "쿠키 %d개를 100개씩 상자에 모두 담으려면 상자는 적어도 ( )개 필요합니다." % n)
    return dict(prompt=p, answer=str(ans), topic="올림의 활용", why="%s 올림하여 %s까지 나타내면 %d이므로 %d." % (jo(str(n), "을", "를"), PLACE[cap], ans * cap, ans))


def b15(r):
    cap = r.choice([10, 100])
    n = r.randint(13, 98) * (cap // 10) + r.randint(1, 9)
    if n % cap == 0:
        n += 1
    ans = int(est(n, cap, "버림"))
    assert ans <= n < ans + cap
    return dict(prompt="사과 %d개를 %d개씩 상자에 담아 팔 때 팔 수 있는 사과는 최대 ( )개입니다." % (n, cap), answer=str(ans), accept=["%d개" % ans],
                topic="버림의 활용", why="%s 버림하여 %s까지 나타내면 %d." % (jo(str(n), "을", "를"), PLACE[cap], ans))


# ---------------------------------------------------------------- 서술형 (5점)
def e1(r):
    n = r.randint(12, 88)
    return dict(prompt="'%d 이상인 수'와 '%d 초과인 수'의 다른 점을 설명하고, 각각에 알맞은 자연수를 작은 수부터 3개씩 쓰시오." % (n, n),
                model="%d 이상인 수는 %s 같거나 큰 수이므로 %s 포함되고, %d 초과인 수는 %d보다 큰 수이므로 %s 포함되지 않는다. %d 이상: %d, %d, %d / %d 초과: %d, %d, %d." % (
                    n, jo(str(n), "과", "와"), jo(str(n), "이", "가"), n, n, jo(str(n), "이", "가"), n, n, n + 1, n + 2, n, n + 1, n + 2, n + 3),
                keyPoints=["이상은 %d 포함, 초과는 %d 포함하지 않음" % (n, n), "%d, %d, %d" % (n, n + 1, n + 2), "%d, %d, %d" % (n + 1, n + 2, n + 3)],
                rubric=[{"text": "이상은 %s 포함하고 초과는 포함하지 않는다고 설명" % jo(str(n), "을", "를"), "points": 3}, {"text": "%d 이상인 자연수 %d, %d, %d" % (n, n, n + 1, n + 2), "points": 1},
                        {"text": "%d 초과인 자연수 %d, %d, %d" % (n, n + 1, n + 2, n + 3), "points": 1}])


def e2(r):
    while True:
        n = r.randint(1100, 9800)
        if n % 100 and n % 100 != 50:
            break
    up, dn, rd = (int(est(n, 100, m)) for m in ("올림", "버림", "반올림"))
    assert up - dn == 100 and rd in (up, dn)
    return dict(prompt="%s 올림, 버림, 반올림하여 각각 백의 자리까지 나타내고, 그렇게 구한 방법을 설명하시오." % jo(str(n), "을", "를"),
                model="올림: 백의 자리 아래 수 %s 100으로 보고 올려 %d. 버림: 백의 자리 아래 수 %s 0으로 보고 버려 %d. 반올림: 십의 자리 숫자가 %d이므로 %s %d." % (
                    jo(str(n % 100), "을", "를"), up, jo(str(n % 100), "을", "를"), dn, n // 10 % 10, "올려" if rd == up else "버려", rd),
                keyPoints=["올림 %d" % up, "버림 %d" % dn, "반올림 %d (십의 자리 숫자 %d)" % (rd, n // 10 % 10)],
                rubric=[{"text": "올림 %d" % up, "points": 1}, {"text": "버림 %d" % dn, "points": 1}, {"text": "반올림 %d" % rd, "points": 1},
                        {"text": "반올림은 십의 자리 숫자(%d)를 보고 정했다는 설명" % (n // 10 % 10), "points": 2}])


def e3(r):
    N = 10 * r.randint(12, 97)
    c = [m for m in range(N - 20, N + 20) if est(m, 10, "반올림") == N]
    assert c == list(range(N - 5, N + 5))
    return dict(prompt="어떤 자연수를 반올림하여 십의 자리까지 나타내었더니 %s 되었습니다. 어떤 자연수가 될 수 있는 수의 범위를 이상과 이하를 써서 나타내고, 그 까닭을 설명하시오." % jo(str(N), "이", "가"),
                model="일의 자리에서 올려서 %s 되는 수는 %d, %d, %d, %d, %d이고, 일의 자리에서 버려서 %s 되는 수는 %d, %d, %d, %d, %d이다. 따라서 %d 이상 %d 이하인 자연수이다." % (
                    jo(str(N), "이", "가"), N - 5, N - 4, N - 3, N - 2, N - 1, jo(str(N), "이", "가"), N, N + 1, N + 2, N + 3, N + 4, N - 5, N + 4),
                keyPoints=["올려서 %d: %d ~ %d" % (N, N - 5, N - 1), "버려서 %d: %d ~ %d" % (N, N, N + 4), "%d 이상 %d 이하" % (N - 5, N + 4)],
                rubric=[{"text": "일의 자리 숫자가 5 이상이면 올리고 4 이하이면 버린다는 것을 이용한 설명", "points": 2}, {"text": "가장 작은 수 %d" % (N - 5), "points": 1},
                        {"text": "가장 큰 수 %d" % (N + 4), "points": 1}, {"text": "%d 이상 %d 이하" % (N - 5, N + 4), "points": 1}])

LONG_OK = ("b13",)


def _short(fs, long_ok=()):
    """빈칸 문항은 한 줄에 들어가야 1쪽에 15문항이 다 들어간다(두 줄 문항은 2개까지). long_ok 에 든 문항만 두 줄 허용.
    너비 어림: 한글 1, 빈칸 0.3, 숫자·기호 0.58, 답 칸 3.5 → 41 이 한 줄 (인쇄 화면으로 잰 값)."""
    wd = lambda t: sum(1.0 if ord(c) > 0x2E80 else 0.3 if c == " " else 0.58 for c in t.replace("( )", "######"))

    def wrap(f):
        def g(r):
            it = f(r)
            assert f.__name__ in long_ok or wd(it["prompt"]) <= 40.5, (f.__name__, wd(it["prompt"]), it["prompt"])
            return it
        g.__name__ = f.__name__
        return g
    return [wrap(f) for f in fs]


if __name__ == "__main__":
    run_concept(META, _short([b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], LONG_OK), [e1, e2, e3])
