#!/usr/bin/env python3
"""초5-14 「수의 범위와 어림하기」(e56-est) ② 연산 — 48문항, 20회 (2층 초등팀, 2026-12-22 새 소단원).
12유형 × 4문항, 쉬운 것 → 어려운 것: 자연수 올림·버림·반올림, 소수 올림·버림·반올림, 범위에 드는 자연수의 개수·가장 큰(작은) 수,
어림하기 전의 수(가장 큰·작은 수, 개수), 올림·버림의 활용.
모든 정답은 e_el_lib.est (Fraction + 자릿수 방법 검산) 과 전수 조사로 구한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_calc, F
from e56_util import dec, jo
from e_el_lib import est, PLACE, nat_range

META = dict(unit="e56-est", tag="초5-14", title="수의 범위와 어림하기", grade="초5")
_SEEN = {"r": None, "labels": set()}


def fresh(g):
    """같은 회차(같은 r)에서 이미 나온 label 이면 다시 뽑는다"""
    def w(r):
        if _SEEN["r"] is not r:
            _SEEN["r"], _SEEN["labels"] = r, set()
        for _ in range(500):
            it = g(r)
            if it["label"] not in _SEEN["labels"]:
                _SEEN["labels"].add(it["label"])
                return it
        raise AssertionError("서로 다른 문제를 못 만듦: " + g.__name__)
    w.__name__ = g.__name__
    return w


def _int(r, mode):
    while True:
        u = r.choice([10, 100, 1000])
        n = r.randint(u + 1, 99 * u) if u < 1000 else r.randint(1001, 99000)
        if n % u or r.random() < .08:          # 가끔은 아래 자리가 모두 0인 수(그대로)
            break
    return dict(label="%s %s하여 %s까지" % (jo(str(n), "을", "를"), mode, PLACE[u]), answer=dec(est(n, u, mode)))


@fresh
def c1(r): return _int(r, "올림")
@fresh
def c2(r): return _int(r, "버림")
@fresh
def c3(r): return _int(r, "반올림")


def _dec(r, mode):
    while True:
        u = r.choice([F(1, 10), F(1, 100)])
        x = F(r.randint(1001, 19998), 1000)
        v = est(x, u, mode)
        if (v / u).numerator % 10 != 0 and (x * 1000).numerator % 10 != 0:     # 3.0, 2.40 처럼 0으로 끝나는 답은 내지 않는다
            break
    return dict(label="%s %s하여 %s까지" % (jo(dec(x), "을", "를"), mode, PLACE[u]), answer=dec(v))


@fresh
def c4(r): return _dec(r, "올림")
@fresh
def c5(r): return _dec(r, "버림")
@fresh
def c6(r): return _dec(r, "반올림")


@fresh
def c7(r):
    a = r.randint(2, 80); b = a + r.randint(2, 20)
    k1, k2 = r.choice(["이상", "초과"]), r.choice(["이하", "미만"])
    ans = len(nat_range(a, k1, b, k2))
    assert ans == (b - a + 1) - (k1 == "초과") - (k2 == "미만")
    return dict(label="%d %s %d %s인 자연수의 개수" % (a, k1, b, k2), answer=str(ans), accept=["%d개" % ans])


@fresh
def c8(r):
    a = r.randint(2, 80); b = a + r.randint(3, 20)
    k1, k2 = r.choice(["이상", "초과"]), r.choice(["이하", "미만"])
    xs = nat_range(a, k1, b, k2)
    big = r.random() < .5
    return dict(label="%d %s %d %s인 자연수 중 가장 %s 수" % (a, k1, b, k2, "큰" if big else "작은"), answer=str(max(xs) if big else min(xs)))


def _pre(r, mode):
    u = r.choice([10, 100])
    N = u * r.randint(11, 98)
    c = [m for m in range(N - 2 * u, N + 2 * u) if est(m, u, mode) == N]
    assert len(c) == u and c == list(range(c[0], c[-1] + 1))
    big = r.random() < .5
    return dict(label="%s하여 %s까지 나타내면 %s 되는 자연수 중 가장 %s 수" % (mode, PLACE[u], jo(str(N), "이", "가"), "큰" if big else "작은"), answer=str(c[-1] if big else c[0]))


@fresh
def c9(r): return _pre(r, "반올림")


@fresh
def c10(r): return _pre(r, r.choice(["올림", "버림"]))


@fresh
def c11(r):
    kind = r.choice(["버스", "상자", "묶음"])
    if kind == "버스":
        n = r.randint(101, 499)
        cap = r.choice([10, 100])
        if n % cap == 0:
            n += 3
        ans = int(est(n, cap, "올림")) // cap
        assert (ans - 1) * cap < n <= ans * cap
        return dict(label="%d명이 %d명씩 타는 배에 모두 타려면 배는 적어도 몇 척?" % (n, cap), answer=str(ans), accept=["%d척" % ans, "%d대" % ans])
    if kind == "상자":
        n = r.randint(101, 999)
        cap = r.choice([10, 100])
        if n % cap == 0:
            n += 7
        ans = int(est(n, cap, "올림")) // cap
        assert (ans - 1) * cap < n <= ans * cap
        return dict(label="공 %d개를 %d개씩 모두 담으려면 상자는 적어도 몇 개?" % (n, cap), answer=str(ans), accept=["%d개" % ans, "%d상자" % ans])
    n = r.randint(101, 999)
    if n % 10 == 0:
        n += 1
    ans = int(est(n, 10, "올림"))
    assert ans - 10 < n <= ans
    return dict(label="색종이 %d장이 필요할 때 10장 묶음으로 적어도 몇 장 사야 하나?" % n, answer=str(ans), accept=["%d장" % ans])


@fresh
def c12(r):
    kind = r.choice(["지폐", "포장", "리본"])
    if kind == "지폐":
        n = r.randint(11, 98) * 1000 + r.randint(1, 99) * 10
        ans = int(est(n, 1000, "버림"))
        assert ans <= n < ans + 1000
        return dict(label="동전 %d원은 1000원짜리 지폐로 얼마까지 바꿀 수 있나?" % n, answer=str(ans), accept=["%d원" % ans])
    if kind == "포장":
        n = r.randint(101, 999)
        cap = r.choice([10, 100])
        if n % cap == 0:
            n += 3
        ans = int(est(n, cap, "버림")) // cap
        assert ans * cap <= n < (ans + 1) * cap
        return dict(label="사탕 %d개를 %d개씩 담으면 몇 봉지까지 팔 수 있나?" % (n, cap), answer=str(ans), accept=["%d봉지" % ans, "%d개" % ans])
    n = r.randint(201, 999)
    if n % 100 == 0:
        n += 9
    ans = int(est(n, 100, "버림")) // 100
    assert ans * 100 <= n < (ans + 1) * 100
    return dict(label="끈 %d cm로 100 cm짜리 리본을 몇 개까지 만들 수 있나?" % n, answer=str(ans), accept=["%d개" % ans])


GENS = [g for g in (c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12) for _ in range(4)]

if __name__ == "__main__":
    assert len(GENS) == 48
    run_calc(META, GENS)
