#!/usr/bin/env python3
"""중3-04 「이차함수」(m3-quadfn) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층, 2026-12-20 현행 2022 개정 맞춤).
범위: 이차함수의 뜻, y = ax^2 의 그래프, 평행이동, y = a(x − p)^2 + q, y = ax^2 + bx + c 의 그래프(꼭짓점·축·y절편·a b c 의 부호),
이차함수의 최댓값·최솟값(2022 개정에서 중3으로 옴). 모든 정답은 코드로 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept, F, fs, plain

META = dict(unit="m3-quadfn", tag="중3-04", title="이차함수", grade="중3")


def num(x):
    """문제 표기: −3, [[1/2]]"""
    x = F(x)
    return ("−" + fs(-x)) if x < 0 else fs(x)


def cf(a):
    a = F(a)
    return "" if a == 1 else "−" if a == -1 else num(a)


def pf(a, b, c):
    """ax^2 + bx + c"""
    out = ""
    for co, m in ((a, "x^2"), (b, "x"), (c, "")):
        co = F(co)
        if co == 0:
            continue
        t = (fs(abs(co)) if abs(co) != 1 or not m else "") + m
        out = (("−" if co < 0 else "") + t) if not out else out + (" − " if co < 0 else " + ") + t
    return out or "0"


def vform(a, p, q):
    inner = "x" if p == 0 else "(x %s %s)" % ("−" if p > 0 else "+", fs(abs(p)))
    s = "%s%s^2" % (cf(a), inner)
    if q:
        s += (" + " if q > 0 else " − ") + fs(abs(q))
    return s


def acc(x):
    x = F(x)
    out = [plain(x)]
    if x < 0:
        out.append("−" + plain(-x))
    return list(dict.fromkeys(out))


def jo(t, pair):
    """식·좌표 뒤 조사: 마지막 소리의 받침으로 고른다. pair = "을를" / "이가" / "은는" """
    u = t.rstrip()
    if u.endswith(")"):
        u = u[:-1].rstrip()
    if u.endswith("^2"):
        bat = True                                  # 제곱
    elif u[-1].isdigit():
        bat = u[-1] in "013678"
    else:
        bat = False                                 # x(엑스), q(큐) …
    return t + (pair[0] if bat else pair[1])


def nz(r, lo, hi):
    while True:
        v = r.randint(lo, hi)
        if v:
            return v


def pt(x, y):
    return "(%s, %s)" % (num(x), num(y))


# ------------------------------------------------------------------ 빈칸
DEF = [("y가 x에 대한 이차식 y = ax^2 + bx + c (a, b, c는 상수, a ≠ 0)로 나타내어질 때, y를 x에 대한 ( )라 한다.", "이차함수", []),
       ("이차함수 y = ax^2 + bx + c에서 a ( ) 0이어야 한다. (등호, 부등호 중 알맞은 기호)", "≠", ["=/=", "!="]),
       ("이차함수 y = x^2의 그래프와 같은 모양의 곡선을 ( )이라 한다.", "포물선", []),
       ("포물선은 선대칭도형이고, 그 대칭축을 포물선의 ( )이라 한다.", "축", []),
       ("포물선과 축의 교점을 포물선의 ( )이라 한다.", "꼭짓점", [])]


def b1(r):
    p, a, ac = r.choice(DEF)
    return dict(prompt=p, answer=a, accept=ac, topic="이차함수와 포물선의 뜻")


def b2(r):
    a, b, c = nz(r, -3, 3), r.randint(-6, 6), r.randint(-9, 9)
    k = nz(r, -3, 3)
    v = a * k * k + b * k + c
    return dict(prompt="이차함수 f(x) = %s에서 f(%s) = ( )이다." % (pf(a, b, c), num(k)), answer=plain(v), accept=acc(v), topic="함숫값")


PROP = [("이차함수 y = ax^2의 그래프는 a > 0이면 ( )로 볼록하다.", "아래", ["아래쪽"]),
        ("이차함수 y = ax^2의 그래프는 a < 0이면 ( )로 볼록하다.", "위", ["위쪽"]),
        ("이차함수 y = ax^2의 그래프는 a의 절댓값이 클수록 폭이 ( ).", "좁아진다", ["좁다", "좁아짐"]),
        ("이차함수 y = ax^2의 그래프의 꼭짓점의 좌표는 ( )이다.", "(0, 0)", ["(0,0)", "원점", "O(0, 0)"]),
        ("이차함수 y = ax^2의 그래프의 축의 방정식은 ( )이다.", "x = 0", ["x=0", "y축"]),
        ("이차함수 y = ax^2의 그래프와 x축에 대하여 대칭인 그래프를 나타내는 식은 y = ( )이다.", "−ax^2", ["-ax^2", "−ax²", "-ax²"])]


def b3(r):
    p, a, ac = r.choice(PROP)
    return dict(prompt=p, answer=a, accept=ac, topic="y = ax²의 그래프의 성질")


def b4(r):
    a = r.choice([F(1, 2), F(1, 3), 2, 3, -1, -2, -3, F(-1, 2), F(3, 2)])
    while True:
        x = nz(r, -4, 4)
        y = a * x * x
        if y.denominator == 1 if isinstance(y, F) else True:
            break
    return dict(prompt="이차함수 y = ax^2의 그래프가 점 %s 지날 때, 상수 a의 값은 ( )이다." % jo(pt(x, y), "을를"), answer=plain(a), accept=acc(a), topic="그래프가 지나는 점",
                why="%s = a × %s^2" % (num(y), "(%s)" % num(x) if x < 0 else num(x)))


def b5(r):
    a = r.choice([1, 2, 3, -1, -2, F(1, 2), F(-1, 3)])
    q = nz(r, -7, 7)
    ans = vform(a, 0, q).replace("−", "-")
    return dict(prompt="이차함수 y = %sx^2의 그래프를 y축의 방향으로 %s만큼 평행이동한 그래프를 나타내는 이차함수의 식은 y = ( )이다." % (cf(a), num(q)),
                answer=vform(a, 0, q), accept=[ans, ans.replace(" ", "")], topic="y축 방향 평행이동")


def b6(r):
    a = r.choice([1, 2, 3, -1, -2, F(1, 2), F(-1, 3)])
    p = nz(r, -5, 5)
    ans = vform(a, p, 0)
    return dict(prompt="이차함수 y = %sx^2의 그래프를 x축의 방향으로 %s만큼 평행이동한 그래프를 나타내는 이차함수의 식은 y = ( )이다." % (cf(a), num(p)),
                answer=ans, accept=[ans.replace("−", "-"), ans.replace("−", "-").replace(" ", "")], topic="x축 방향 평행이동")


def b7(r):
    a = r.choice([1, 2, 3, -1, -2, -3, F(1, 2), F(-1, 2)])
    p, q = nz(r, -5, 5), r.randint(-8, 8)
    if r.random() < 0.5:
        return dict(prompt="이차함수 y = %s의 그래프의 꼭짓점의 좌표는 (( ), %s)이다." % (vform(a, p, q), num(q)), answer=plain(p), accept=acc(p), topic="꼭짓점")
    return dict(prompt="이차함수 y = %s의 그래프의 꼭짓점의 좌표는 (%s, ( ))이다." % (vform(a, p, q), num(p)), answer=plain(q), accept=acc(q), topic="꼭짓점")


def b8(r):
    a = r.choice([1, 2, 3, -1, -2, -3, F(1, 2), F(-1, 2)])
    p, q = nz(r, -5, 5), r.randint(-8, 8)
    return dict(prompt="이차함수 y = %s의 그래프의 축의 방정식은 x = ( )이다." % vform(a, p, q), answer=plain(p), accept=acc(p), topic="축의 방정식")


def b9(r):
    a = r.choice([1, 1, 2, -1, 3, -2])
    p, q = nz(r, -5, 5), r.randint(-9, 9)
    b, c = -2 * a * p, a * p * p + q
    if r.random() < 0.5:
        shown = vform(a, p, q).replace(fs(abs(p)) + ")", "( ))", 1)
        sg = "−" if p > 0 else "+"
        return dict(prompt="%s = %s (빈칸에는 양수를 쓴다.)" % (pf(a, b, c), shown), answer=str(abs(p)), accept=[], topic="y = a(x − p)² + q 꼴로 바꾸기",
                    why="%s = %s" % (pf(a, b, c), vform(a, p, q)))
    inner = vform(a, p, 0)
    return dict(prompt="%s = %s + ( )" % (pf(a, b, c), inner), answer=plain(q), accept=acc(q), topic="y = a(x − p)² + q 꼴로 바꾸기",
                why="%s = %s" % (pf(a, b, c), vform(a, p, q)))


def b10(r):
    a = r.choice([1, 2, 3, -1, -2, -3])
    p, q = nz(r, -4, 4), r.randint(-9, 9)
    b, c = -2 * a * p, a * p * p + q
    assert -F(b, 2 * a) == p and a * p * p + b * p + c == q
    if r.random() < 0.5:
        return dict(prompt="이차함수 y = %s의 그래프의 꼭짓점의 좌표는 ( )이다." % pf(a, b, c), answer=pt(p, q).replace("−", "-"), accept=[pt(p, q), pt(p, q).replace(" ", "").replace("−", "-")],
                    topic="y = ax² + bx + c의 꼭짓점", why="y = %s" % vform(a, p, q))
    return dict(prompt="이차함수 y = %s의 그래프의 축의 방정식은 x = ( )이다." % pf(a, b, c), answer=plain(p), accept=acc(p), topic="y = ax² + bx + c의 축",
                why="y = %s" % vform(a, p, q))


def b11(r):
    a = r.choice([1, 2, -1, -2, 3])
    if r.random() < 0.5:
        b, c = r.randint(-6, 6), nz(r, -9, 9)
        return dict(prompt="이차함수 y = %s의 그래프가 y축과 만나는 점의 y좌표는 ( )이다." % pf(a, b, c), answer=plain(c), accept=acc(c), topic="y절편")
    p, q = nz(r, -4, 4), r.randint(-6, 6)
    c = a * p * p + q
    return dict(prompt="이차함수 y = %s의 그래프가 y축과 만나는 점의 y좌표는 ( )이다." % vform(a, p, q), answer=plain(c), accept=acc(c), topic="y절편",
                why="x = 0을 대입: %s" % plain(c))


SIGN = [("이차함수 y = ax^2 + bx + c의 그래프가 위로 볼록하면 a ( ) 0이다.", "<"),
        ("이차함수 y = ax^2 + bx + c의 그래프가 아래로 볼록하면 a ( ) 0이다.", ">"),
        ("이차함수 y = ax^2 + bx + c의 그래프의 축이 y축의 오른쪽에 있으면 ab ( ) 0이다.", "<"),
        ("이차함수 y = ax^2 + bx + c의 그래프의 축이 y축의 왼쪽에 있으면 ab ( ) 0이다.", ">"),
        ("이차함수 y = ax^2 + bx + c의 그래프가 y축과 x축의 위쪽에서 만나면 c ( ) 0이다.", ">"),
        ("이차함수 y = ax^2 + bx + c의 그래프가 y축과 x축의 아래쪽에서 만나면 c ( ) 0이다.", "<")]


def b12(r):
    p, a = r.choice(SIGN)
    return dict(prompt=p + " (부등호 >, < 중 하나)", answer=a, accept=[], topic="a, b, c의 부호")


MM = [("이차함수 y = a(x − p)^2 + q에서 a > 0이면 x = p일 때 ( ) q를 갖고, 최댓값은 없다.", "최솟값", []),
      ("이차함수 y = a(x − p)^2 + q에서 a < 0이면 x = p일 때 ( ) q를 갖고, 최솟값은 없다.", "최댓값", []),
      ("이차함수 y = a(x − p)^2 + q (a > 0)의 최솟값은 ( )이다.", "q", []),
      ("이차함수 y = a(x − p)^2 + q (a < 0)는 x = ( )일 때 최댓값을 갖는다.", "p", []),
      ("이차함수의 그래프가 아래로 볼록하면 ( )은 있고 최댓값은 없다.", "최솟값", [])]


def b13(r):
    p, a, ac = r.choice(MM)
    return dict(prompt=p, answer=a, accept=ac, topic="최댓값·최솟값의 뜻")


def b14(r):
    a = r.choice([1, 2, 3, -1, -2, -3])
    p, q = nz(r, -4, 4), nz(r, -9, 9)
    b, c = -2 * a * p, a * p * p + q
    vals = [a * F(x, 2) ** 2 + b * F(x, 2) + c for x in range(-30, 31)]
    assert (min(vals) if a > 0 else max(vals)) == q
    w = "최솟값" if a > 0 else "최댓값"
    return dict(prompt="이차함수 y = %s의 %s은 ( )이다." % (pf(a, b, c), w), answer=plain(q), accept=acc(q), topic="최댓값·최솟값 구하기",
                why="y = %s" % vform(a, p, q))


def b15(r):
    a = r.choice([1, -1, 2, -2])
    p, M = nz(r, -4, 4), nz(r, -9, 9)
    b = -2 * a * p
    k = M + a * p * p
    assert a * p * p + b * p + k == M
    w = "최솟값" if a > 0 else "최댓값"
    return dict(prompt="이차함수 y = %s + k의 %s이 %s일 때, 상수 k의 값은 ( )이다." % (pf(a, b, 0), w, num(M)), answer=plain(k), accept=acc(k), topic="최댓값·최솟값과 미지수",
                why="y = %s + k → %s + k = %s" % (vform(a, p, -a * p * p), num(-a * p * p), num(M)))


# ------------------------------------------------------------------ 서술형
def e1(r):
    a = r.choice([1, 2, -1, -2, 3])
    p, q = nz(r, -4, 4), r.randint(-9, 9)
    b, c = -2 * a * p, a * p * p + q
    s1 = "%s(x^2 %s %dx) %s" % (cf(a), "−" if 2 * p > 0 else "+", abs(2 * p), ("+ %d" % c) if c > 0 else ("− %d" % -c) if c < 0 else "")
    return dict(prompt="이차함수 y = %s y = a(x − p)^2 + q 꼴로 고치는 과정을 쓰고, 그래프의 꼭짓점의 좌표와 축의 방정식을 구하시오." % jo(pf(a, b, c), "을를"),
                model="y = %s = %s = %s. 꼭짓점의 좌표는 %s, 축의 방정식은 x = %s." % (pf(a, b, c), s1.strip(), vform(a, p, q), pt(p, q), num(p)),
                keyPoints=["y = %s" % vform(a, p, q), "꼭짓점 %s" % pt(p, q), "축 x = %s" % num(p)],
                rubric=[{"text": "완전제곱식을 이용하여 y = %s 꼴로 고침(과정 포함)" % vform(a, p, q), "points": 3},
                        {"text": "꼭짓점 %s" % pt(p, q), "points": 1}, {"text": "축의 방정식 x = %s" % num(p), "points": 1}])


def e2(r):
    a = r.choice([1, 2, -1, -2, 3, F(1, 2)])
    while True:
        p = nz(r, -4, 4)
        s = r.choice([x for x in range(-4, 5) if x != p])
        k = r.randint(-8, 8)
        t = a * (s - p) ** 2 + k
        if F(t).denominator == 1:
            break
    assert [kk for kk in range(-100, 101) if a * (s - p) ** 2 + kk == t] == [k]
    return dict(prompt="이차함수 y = %sx^2의 그래프를 x축의 방향으로 %s만큼, y축의 방향으로 k만큼 평행이동하였더니 점 %s 지났다. 상수 k의 값과 이 그래프의 꼭짓점의 좌표를 구하시오." % (
        cf(a), num(p), jo(pt(s, t), "을를")),
                model="평행이동한 그래프의 식은 y = %s + k. 점 %s 대입하면 %s = %s × %s + k이므로 k = %s. 꼭짓점의 좌표는 %s." % (
                    vform(a, p, 0), pt(s, t) + "의 좌표를", num(t), num(a), num((s - p) ** 2), num(k), pt(p, k)),
                keyPoints=["y = %s + k" % vform(a, p, 0), "k = %s" % num(k), "꼭짓점 %s" % pt(p, k)],
                rubric=[{"text": "평행이동한 식 y = %s + k" % vform(a, p, 0), "points": 2}, {"text": "점을 대입하여 k = %s" % num(k), "points": 2},
                        {"text": "꼭짓점 %s" % pt(p, k), "points": 1}])


def e3(r):
    a = r.choice([1, 2, -1, -2, -3, 3])
    p, q = nz(r, -4, 4), nz(r, -9, 9)
    b, c = -2 * a * p, a * p * p + q
    has, no = ("최솟값", "최댓값") if a > 0 else ("최댓값", "최솟값")
    shape = "아래로 볼록" if a > 0 else "위로 볼록"
    trend = "한없이 커지므로" if a > 0 else "한없이 작아지므로"
    trend2 = "한없이 커지므로" if a > 0 else "한없이 작아지므로"   # 채점 기준 문장용
    return dict(prompt="이차함수 y = %s의 %s을 구하고, %s이 없는 이유를 설명하시오." % (pf(a, b, c), has, no),
                model="y = %s이므로 x = %s일 때 %s %s. x^2의 계수가 %s이므로 그래프가 %s하고, x의 값이 꼭짓점에서 멀어질수록 y의 값이 %s %s은 없다." % (
                    vform(a, p, q), num(p), has, num(q), "양수" if a > 0 else "음수", shape, trend, no),
                keyPoints=["y = %s" % vform(a, p, q), "%s %s" % (has, num(q)), shape],
                rubric=[{"text": "y = %s 꼴로 고침" % vform(a, p, q), "points": 1}, {"text": "x = %s일 때 %s %s" % (num(p), has, num(q)), "points": 2},
                        {"text": "그래프가 %s하고 y의 값이 %s %s이 없다고 설명" % (shape, trend2, no), "points": 2}])


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
