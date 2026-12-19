#!/usr/bin/env python3
"""초6-09 「원의 넓이」(e56-carea) ② 연산 — 48문항, 20회 (2층, 2026-12-20 새 단원).
12유형 × 4문항, 쉬운 것 → 어려운 것: 원주(지름·반지름), 지름·반지름(원주), 넓이(반지름·지름·원주율 3), 넓이 → 반지름, 반원, 고리, 정사각형 − 원.
원주율은 문항마다 밝힌다(3.14 또는 3). 모든 정답은 Fraction 으로 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_calc, F
from e56_util import dec
from e_circle import PI

META = dict(unit="e56-carea", tag="초6-09", title="원의 넓이", grade="초6")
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


def A(v, u):
    return dict(answer=dec(v), accept=[dec(v) + u, dec(v) + " " + u] + (["%s%s" % (dec(v), u.replace("^2", "²"))] if "^2" in u else []))


@fresh
def c1(r):
    d = r.randint(2, 50)
    return dict(label="지름 %d cm인 원의 원주 (원주율 3.14)" % d, **A(d * PI, "cm"))


@fresh
def c2(r):
    n = r.randint(2, 30)
    return dict(label="반지름 %d cm인 원의 원주 (원주율 3.14)" % n, **A(2 * n * PI, "cm"))


@fresh
def c3(r):
    n = r.randint(2, 40)
    if r.random() < .5:
        return dict(label="지름 %d cm인 원의 원주 (원주율 3)" % n, **A(3 * n, "cm"))
    return dict(label="반지름 %d cm인 원의 원주 (원주율 3)" % n, **A(6 * n, "cm"))


@fresh
def c4(r):
    d = r.randint(2, 50)
    return dict(label="원주 %s cm인 원의 지름 (원주율 3.14)" % dec(d * PI), **A(F(d), "cm"))


@fresh
def c5(r):
    n = r.randint(2, 30)
    return dict(label="원주 %s cm인 원의 반지름 (원주율 3.14)" % dec(2 * n * PI), **A(F(n), "cm"))


@fresh
def c6(r):
    n = r.randint(2, 25)
    return dict(label="반지름 %d cm인 원의 넓이 (원주율 3.14)" % n, **A(n * n * PI, "cm^2"))


@fresh
def c7(r):
    n = r.randint(2, 25)
    return dict(label="지름 %d cm인 원의 넓이 (원주율 3.14)" % (2 * n), **A(n * n * PI, "cm^2"))


@fresh
def c8(r):
    n = r.randint(2, 30)
    if r.random() < .5:
        return dict(label="반지름 %d cm인 원의 넓이 (원주율 3)" % n, **A(3 * n * n, "cm^2"))
    return dict(label="지름 %d cm인 원의 넓이 (원주율 3)" % (2 * n), **A(3 * n * n, "cm^2"))


@fresh
def c9(r):
    n = r.randint(2, 20)
    return dict(label="넓이 %s cm^2인 원의 반지름 (원주율 3.14)" % dec(n * n * PI), **A(F(n), "cm"))


@fresh
def c10(r):
    n = r.randint(2, 20)
    if r.random() < .5:
        return dict(label="반지름 %d cm인 반원의 넓이 (원주율 3.14)" % n, **A(n * n * PI / 2, "cm^2"))
    return dict(label="반지름 %d cm인 원의 [[1/4]]의 넓이 (원주율 3.14)" % n, **A(n * n * PI / 4, "cm^2"))


@fresh
def c11(r):
    while True:
        a, b = r.randint(3, 15), r.randint(1, 12)
        if b < a:
            break
    return dict(label="반지름 %d cm인 원에서 중심이 같은 반지름 %d cm인 원을 뺀 넓이 (원주율 3.14)" % (a, b), **A((a * a - b * b) * PI, "cm^2"))


@fresh
def c12(r):
    n = r.randint(2, 15)
    return dict(label="한 변 %d cm인 정사각형에서 꼭 맞게 그린 원을 뺀 넓이 (원주율 3.14)" % (2 * n), **A(4 * n * n - n * n * PI, "cm^2"))


GENS = [g for g in (c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12) for _ in range(4)]

if __name__ == "__main__":
    assert len(GENS) == 48
    run_calc(META, GENS)
