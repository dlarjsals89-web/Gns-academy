#!/usr/bin/env python3
"""확통-06 사건의 독립과 독립시행 (p-indep) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 확통팀, 2026-12-22).
범위: 독립·종속의 뜻과 판정(P(A∩B) = P(A)P(B)), 독립인 사건의 확률 계산, 독립시행의 확률. 확률은 Fraction 전수 조사로 구한다.
빈칸 문장은 한 줄에 들어가게 짧게 쓴다(1쪽 넘침 방지)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util, itertools
from math import comb
from stage_common import run_concept, F, fs, plain
from pst_lib import nC, sb, jo, BAT, pw, facc

_spec = importlib.util.spec_from_file_location("pindep3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_p-indep.py"))
P3 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P3)
trials, bp, bform, NICE, DIE_EV = P3.trials, P3.bp, P3.bform, P3.NICE, P3.DIE_EV

META = dict(unit="p-indep", tag="확통-06", title="사건의 독립과 독립시행", grade="확률과 통계")
SIMPLE = [F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(3, 5)]


def fr(v):
    return dict(answer=plain(v), accept=facc(v))


def b1(r):
    p, a, ac = r.choice([
        ("P(B|A) = P(B)이면 두 사건 A, B는 서로 ( )이라 한다.", "독립", []),
        ("두 사건이 서로 독립이 아닐 때, 두 사건은 서로 ( )이라 한다.", "종속", []),
        ("매번 같은 조건에서 독립적으로 반복하는 시행을 ( )이라 한다.", "독립시행", ["독립 시행"]),
        ("한 사건이 일어나는 것이 다른 사건의 확률에 영향을 주지 않으면 ( )이다.", "독립", []),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="독립·종속·독립시행의 뜻")


def b2(r):
    p, a, ac = r.choice([
        ("A, B가 서로 독립이면 P(A∩B) = ( )", "P(A)P(B)", ["P(A)×P(B)", "P(A) × P(B)", "P(B)P(A)", "P(A)·P(B)"]),
        ("A, B가 서로 독립이면 P(B|A) = ( )", "P(B)", []),
        ("A, B가 서로 독립이면 P(A|B) = ( )", "P(A)", []),
        ("P(A∩B) ≠ P(A)P(B)이면 A, B는 서로 ( )이다.", "종속", []),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="독립일 조건")


def two(r):
    return r.sample(SIMPLE, 2)


def b3(r):
    a, b = two(r)
    return dict(prompt="A, B가 독립, P(A) = %s, P(B) = %s일 때 P(A∩B) = ( )" % (fs(a), fs(b)), topic="독립인 사건의 곱", why="%s × %s" % (plain(a), plain(b)), **fr(a * b))


def b4(r):
    a, b = two(r)
    v = a + b - a * b
    return dict(prompt="A, B가 독립, P(A) = %s, P(B) = %s일 때 P(A∪B) = ( )" % (fs(a), fs(b)), topic="독립인 사건의 합사건", why="%s + %s − %s" % (plain(a), plain(b), plain(a * b)), **fr(v))


def b5(r):
    a, b = two(r)
    k = r.choice(["B|A", "A|B", "Ac|B"])
    v = {"B|A": b, "A|B": a, "Ac|B": 1 - a}[k]
    q = {"B|A": "P(B|A)", "A|B": "P(A|B)", "Ac|B": "P(A^(C)|B)"}[k]
    return dict(prompt="A, B가 독립, P(A) = %s, P(B) = %s일 때 %s = ( )" % (fs(a), fs(b), q), topic="독립과 조건부확률", **fr(v))


def b6(r):
    a, b = two(r)
    k = r.choice(["AcB", "ABc", "AcBc"])
    v = {"AcB": (1 - a) * b, "ABc": a * (1 - b), "AcBc": (1 - a) * (1 - b)}[k]
    q = {"AcB": "P(A^(C)∩B)", "ABc": "P(A∩B^(C))", "AcBc": "P(A^(C)∩B^(C))"}[k]
    return dict(prompt="A, B가 독립, P(A) = %s, P(B) = %s일 때 %s = ( )" % (fs(a), fs(b), q), topic="여사건과 독립", **fr(v))


def b7(r):
    evs = [("짝수", {2, 4, 6}), ("홀수", {1, 3, 5}), ("3의 배수", {3, 6}), ("소수", {2, 3, 5}), ("4 이하", {1, 2, 3, 4}), ("6의 약수", {1, 2, 3, 6}), ("2 이하", {1, 2}), ("5 이상", {5, 6}), ("3 이하", {1, 2, 3})]
    (n1, A), (n2, B) = r.sample(evs, 2)
    ind = F(len(A & B), 6) == F(len(A), 6) * F(len(B), 6)
    return dict(prompt="주사위를 한 번 던질 때, A: %s, B: %s이면 A, B는 서로 ( )이다." % (n1, n2), answer="독립" if ind else "종속", accept=[], topic="독립·종속의 판정",
                why="P(A∩B) = %s, P(A)P(B) = %s" % (plain(F(len(A & B), 6)), plain(F(len(A), 6) * F(len(B), 6))))


def b8(r):
    p, a, ac = r.choice([
        ("독립시행에서 n번 중 r번 일어날 확률은 ₙCᵣ p^r (1 − p)^( )", "n−r", ["n-r", "n − r", "n - r", "(n−r)", "(n-r)"]),
        ("독립시행에서 n번 중 r번 일어날 확률은 ( ) p^r (1 − p)^(n−r)", "ₙCᵣ", ["nCr"]),
        ("독립시행에서 n번 중 r번 일어날 확률은 ₙCᵣ p^( ) (1 − p)^(n−r)", "r", []),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="독립시행의 확률 공식")


def b9(r):
    n = r.randint(3, 6); k = r.randint(1, n - 1)
    v = F(sum(1 for t in itertools.product((0, 1), repeat=n) if sum(t) == k), 2 ** n)
    assert v == bp(n, F(1, 2), k)
    return dict(prompt="동전을 %d번 던질 때 앞면이 %d번 나올 확률은 ( )" % (n, k), topic="독립시행(동전)", why="%s" % bform(n, F(1, 2), k), **fr(v))


def b10(r):
    while True:
        name, ev = r.choice(DIE_EV)
        n = r.randint(2, 4); k = r.randint(1, n)
        p = F(len(ev), 6)
        if p != F(1, 2):
            break
    v = F(sum(1 for t in itertools.product(range(1, 7), repeat=n) if sum(x in ev for x in t) == k), 6 ** n)
    assert v == bp(n, p, k)
    return dict(prompt="주사위를 %d번 던질 때 %s이 %d번 나올 확률은 ( )" % (n, name, k), topic="독립시행(주사위)", why="p = %s, %s" % (plain(p), bform(n, p, k)), **fr(v))


def b11(r):
    p = r.choice(SIMPLE); n = r.randint(2, 4)
    v = trials(n, p, lambda s: all(s))
    assert v == p ** n
    return dict(prompt="성공 확률이 %s인 시행을 %d번 할 때 모두 성공할 확률은 ( )" % (fs(p), n), topic="독립시행(모두 성공)", why=pw(p, n), **fr(v))


def b12(r):
    p = r.choice(SIMPLE); n = r.randint(2, 4)
    v = trials(n, p, lambda s: any(s))
    assert v == 1 - (1 - p) ** n
    return dict(prompt="성공 확률이 %s인 시행을 %d번 할 때 적어도 한 번 성공할 확률은 ( )" % (fs(p), n), topic="독립시행(적어도 한 번)", why="1 − %s" % pw(1 - p, n), **fr(v))


def b13(r):
    p = r.choice([F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 6), F(2, 5)]); n = r.randint(4, 7); k = r.randint(2, n - 2)
    if r.random() < 0.5:
        return dict(prompt="성공 확률 %s, %d번 중 %d번 성공: %s × (%s)^%d × (%s)^( )" % (fs(p), n, k, nC(n, k), fs(p), k, fs(1 - p)), answer=str(n - k), accept=[], topic="독립시행의 식 세우기",
                    why="실패 %d − %d = %d번" % (n, k, n - k))
    return dict(prompt="성공 확률 %s, %d번 중 %d번 성공: %s × (%s)^%d × ( )^%d" % (fs(p), n, k, nC(n, k), fs(p), k, n - k), topic="독립시행의 식 세우기", why="실패할 확률 1 − %s" % plain(p), **fr(1 - p))


def b14(r):
    p, a, ac = r.choice([
        ("A, B가 독립이면 A^(C)와 B는 서로 ( )이다.", "독립", []),
        ("A, B가 독립이면 A^(C)와 B^(C)는 서로 ( )이다.", "독립", []),
        ("P(A) > 0, P(B) > 0이고 A, B가 배반사건이면 A, B는 서로 ( )이다.", "종속", []),
        ("A, B가 독립이고 P(A) > 0, P(B) > 0이면 P(A∩B)는 0보다 ( ).", "크다", ["큼", "크", "큰"]),
    ])
    return dict(prompt=p, answer=a, accept=ac, topic="독립의 성질")


def b15(r):
    a, b = two(r)
    return dict(prompt="A, B가 독립, P(A) = %s, P(A∩B) = %s일 때 P(B) = ( )" % (fs(a), fs(a * b)), topic="독립 조건으로 확률 구하기", why="%s ÷ %s" % (plain(a * b), plain(a)), **fr(b))


# ------------------------------------------------------------------ 서술형
def e1(r):
    evs = [("짝수의 눈이 나오는", {2, 4, 6}), ("홀수의 눈이 나오는", {1, 3, 5}), ("3의 배수의 눈이 나오는", {3, 6}), ("소수의 눈이 나오는", {2, 3, 5}), ("4 이하의 눈이 나오는", {1, 2, 3, 4}),
           ("6의 약수의 눈이 나오는", {1, 2, 3, 6}), ("2 이하의 눈이 나오는", {1, 2}), ("5 이상의 눈이 나오는", {5, 6}), ("3 이하의 눈이 나오는", {1, 2, 3})]
    want = r.choice([True, False])
    while True:
        (n1, A), (n2, B) = r.sample(evs, 2)
        pa, pb, pab = F(len(A), 6), F(len(B), 6), F(len(A & B), 6)
        if (pab == pa * pb) == want:
            break
    res, sym = ("독립", "=") if want else ("종속", "≠")
    st = lambda S: "{%s}" % ", ".join(map(str, sorted(S))) if S else "∅"
    return dict(prompt="한 개의 주사위를 한 번 던질 때, %s 사건을 A, %s 사건을 B라 하자. A, B가 서로 독립인지 종속인지 판정하고 그 이유를 쓰시오." % (n1, n2),
                model="A = %s, B = %s, A∩B = %s이므로 P(A) = %s, P(B) = %s, P(A∩B) = %s. P(A)P(B) = %s이므로 P(A∩B) %s P(A)P(B). 따라서 서로 %s이다."
                      % (st(A), st(B), st(A & B), plain(pa), plain(pb), plain(pab), plain(pa * pb), sym, res),
                keyPoints=["P(A) = %s, P(B) = %s" % (plain(pa), plain(pb)), "P(A∩B) = %s" % plain(pab), res],
                rubric=[{"text": "P(A) = %s, P(B) = %s" % (plain(pa), plain(pb)), "points": 2}, {"text": "P(A∩B) = %s" % plain(pab), "points": 1},
                        {"text": "P(A∩B) %s P(A)P(B)임을 보이고 %s이라고 판정" % (sym, res), "points": 2}], h=58)


def e2(r):
    while True:
        name, ev = r.choice(DIE_EV)
        p = F(len(ev), 6)
        n = r.randint(3, 5); k = r.randint(1, n - 1)
        if p != F(1, 2):
            break
    v = F(sum(1 for t in itertools.product(range(1, 7), repeat=n) if sum(x in ev for x in t) == k), 6 ** n)
    assert v == bp(n, p, k)
    return dict(prompt="한 개의 주사위를 %d번 던질 때, %s이 정확히 %d번 나올 확률을 구하시오. (한 번 던질 때의 확률과 식을 쓰시오.)" % (n, name, k),
                model="한 번 던질 때 %s이 나올 확률은 %s, 나오지 않을 확률은 %s. %d번 중 %d번 나오는 경우는 %s가지이므로 %s = %s."
                      % (name, plain(p), plain(1 - p), n, k, nC(n, k), bform(n, p, k), plain(v)),
                keyPoints=["p = %s" % plain(p), bform(n, p, k), plain(v)],
                rubric=[{"text": "한 번 던질 때의 확률 %s" % plain(p), "points": 1}, {"text": "독립시행의 확률의 식을 세움: %s" % bform(n, p, k), "points": 2},
                        {"text": "답 %s" % plain(v), "points": 2}], h=58)


def e3(r):
    p = r.choice([F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 2), F(2, 5), F(3, 5), F(1, 5)]); n = r.randint(3, 5)
    v = trials(n, p, lambda s: any(s))
    none = (1 - p) ** n
    assert v == 1 - none
    ctx = r.choice([("자유투 성공률이 %s인 선수가 자유투를 %d번 던질 때, 적어도 한 번 성공할 확률", "성공"), ("명중률이 %s인 사수가 표적을 향해 %d번 쏠 때, 적어도 한 번 명중할 확률", "명중"),
                    ("당첨 확률이 %s인 뽑기를 %d번 할 때, 적어도 한 번 당첨될 확률", "당첨")])
    return dict(prompt=(ctx[0] % (fs(p), n)) + "을 구하시오. (단, 각 시행은 서로 독립이다. 여사건을 이용한 과정을 쓰시오.)",
                model="'적어도 한 번 %s'의 여사건은 '%d번 모두 실패'이다. 모두 실패할 확률은 %s = %s이므로 구하는 확률은 1 − %s = %s."
                      % (ctx[1], n, pw(1 - p, n), plain(none), plain(none), plain(v)),
                keyPoints=["여사건: 모두 실패", "%s = %s" % (pw(1 - p, n), plain(none)), plain(v)],
                rubric=[{"text": "여사건이 '%d번 모두 실패'임을 밝힘" % n, "points": 1}, {"text": "모두 실패할 확률 %s = %s" % (pw(1 - p, n), plain(none)), "points": 2},
                        {"text": "답 %s" % plain(v), "points": 2}], h=58)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
