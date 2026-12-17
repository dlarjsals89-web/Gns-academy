#!/usr/bin/env python3
"""대수-07 여러 가지 수열 (s-seqsum) ① 개념 20회분 — 빈칸 15 + 서술형 3 (Q팀 2026-12-18).
범위: ∑의 뜻과 성질, 자연수 거듭제곱의 합, 분수 꼴·무리식 꼴 합, 계차수열, 합과 일반항. 귀납법·점화식은 넣지 않는다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import *
import re

META = dict(unit="s-seqsum", tag="대수-07", title="여러 가지 수열", grade="대수")


def SIG(hi, v="k", lo=1):
    return "∑_{%s=%s}^{%s}" % (v, lo, hi)


def sg(c):
    return ("− " if c < 0 else "+ ") + str(abs(c))


def poly(cs, x="n"):
    """[A, B, C] → An^2 + Bn + C (Fraction 허용)"""
    deg, out = len(cs) - 1, []
    for i, c in enumerate(cs):
        c, e = F(c), deg - i
        if c == 0:
            continue
        mag = abs(c)
        if e == 0:
            body = plain(mag)
        else:
            co = "" if mag == 1 else ("[[%d/%d]]" % (mag.numerator, mag.denominator) if mag.denominator > 1 else str(mag))
            body = co + x + ("^%d" % e if e > 1 else "")
        out.append((("−" if c < 0 else "") if not out else ("− " if c < 0 else "+ ")) + body)
    return " ".join(out) if out else "0"


def J(n, pair):
    """숫자 뒤 조사: J(3, "을를") → '3을', J(2, "을를") → '2를' (끝자리 0·1·3·6·7·8 은 받침)"""
    return "%s%s" % (n, pair[0] if str(n)[-1] in "013678" else pair[1])


def tri(n): return n * (n + 1) // 2
def sq(n): return n * (n + 1) * (2 * n + 1) // 6


def sub_acc(s, i):
    return ["%s_{%s}" % (s, i), "%s_%s" % (s, i), "%s%s" % (s, i)]


# ------------------------------------------------------------------ 빈칸 15
def b1(r):
    m, s = r.randint(8, 30), r.choice("ab")
    return dict(prompt="%s %s_{k} = %s_{1} + %s_{2} + %s_{3} + ⋯ + ( )" % (SIG(m), s, s, s, s), answer="%s_{%d}" % (s, m),
                accept=sub_acc(s, m)[1:], topic="∑의 뜻", why="제1항부터 제%d항까지의 합" % m)


def b2(r):
    c = r.randint(2, 12)
    return dict(prompt="%s %d = ( )  (상수 %s n번 더한 것)" % (SIG("n"), c, J(c, "을를")),
                answer="%dn" % c, accept=["%d×n" % c, "n×%d" % c, "%d × n" % c], topic="∑의 성질", why="%d × n" % c)


def b3(r):
    op = r.choice(["+", "−"])
    return dict(prompt="%s (a_{k} %s b_{k}) = %s a_{k} %s ( )" % (SIG("n"), op, SIG("n"), op), answer="%s b_{k}" % SIG("n"),
                accept=["∑b_{k}", "∑b_k", "Σb_k", "Σ_{k=1}^{n} b_{k}"], wide=True, topic="∑의 성질", why="합의 기호는 덧셈·뺄셈에 대하여 나누어 쓸 수 있다")


def b4(r):
    while True:
        A, B, p, q = r.randint(5, 30), r.randint(2, 20), r.randint(2, 5), r.randint(1, 4)
        if A != B and p != q and p * A != q * B:
            break
    ans = p * A - q * B
    qq = "" if q == 1 else str(q)
    return dict(prompt="%s a_{k} = %d, %s b_{k} = %d일 때 %s (%da_{k} − %sb_{k}) = ( )" % (SIG(10), A, SIG(10), B, SIG(10), p, qq),
                answer=str(ans), accept=[str(ans).replace("-", "−")], topic="∑의 성질", why="%d × %d − %d × %d = %d" % (p, A, q, B, ans))


def b5(r):
    lo = r.choice([1, 1, 2])
    if lo == 1:
        return dict(prompt="1 + 2 + 3 + ⋯ + n = %s k = ( )" % SIG("n"), answer="n(n + 1)/2",
                    accept=["[[n(n + 1)/2]]", "n(n+1)/2", "(n^2 + n)/2", "[[n^2 + n/2]]"], topic="자연수의 거듭제곱의 합", why="자연수의 합 공식")
    return dict(prompt="%s k = 1 + 2 + ⋯ + n = ( )" % SIG("n"), answer="n(n + 1)/2",
                accept=["[[n(n + 1)/2]]", "n(n+1)/2", "(n^2 + n)/2", "[[n^2 + n/2]]"], topic="자연수의 거듭제곱의 합", why="자연수의 합 공식")


def b6(r):
    return dict(prompt="1^2 + 2^2 + 3^2 + ⋯ + n^2 = %s k^2 = ( )" % SIG("n"), answer="n(n + 1)(2n + 1)/6", wide=True,
                accept=["[[n(n + 1)(2n + 1)/6]]", "n(n+1)(2n+1)/6"], topic="자연수의 거듭제곱의 합", why="제곱의 합 공식")


def b7(r):
    return dict(prompt="1^3 + 2^3 + 3^3 + ⋯ + n^3 = %s k^3 = ( )" % SIG("n"), answer="{n(n + 1)/2}^2", wide=True,
                accept=["([[n(n + 1)/2]])^2", "{[[n(n + 1)/2]]}^2", "n^2(n + 1)^2/4", "[[n^2(n + 1)^2/4]]", "(n(n+1)/2)^2"],
                topic="자연수의 거듭제곱의 합", why="세제곱의 합 = (자연수의 합)의 제곱")


def b8(r):
    m = r.randint(11, 40)
    return dict(prompt="%s k = ( )" % SIG(m), answer=str(tri(m)), topic="자연수의 거듭제곱의 합", why="[[%d × %d/2]] = %d" % (m, m + 1, tri(m)))


def b9(r):
    m = r.randint(5, 15)
    return dict(prompt="%s k^2 = ( )" % SIG(m), answer=str(sq(m)), topic="자연수의 거듭제곱의 합", why="[[%d × %d × %d/6]] = %d" % (m, m + 1, 2 * m + 1, sq(m)))


def b10(r):
    if r.random() < .5:
        m = r.randint(4, 12)
        return dict(prompt="%s k^3 = ( )" % SIG(m), answer=str(tri(m) ** 2), topic="자연수의 거듭제곱의 합", why="(%d)^2 = %d" % (tri(m), tri(m) ** 2))
    m = r.randint(5, 30)
    v = sum(F(1, k * (k + 1)) for k in range(1, m + 1))
    assert v == F(m, m + 1)
    return dict(prompt="%s [[1/k(k + 1)]] = ( )" % SIG(m), answer=plain(v), accept=[fs(v)], topic="분수 꼴의 합",
                why="1 − [[1/%d]] = %s" % (m + 1, plain(v)))


def b11(r):
    kind = r.choice(["d", "d", "odd"])
    if kind == "d":
        d = r.randint(2, 5)
        for k in range(1, 9):
            assert F(1, k * (k + d)) == F(1, d) * (F(1, k) - F(1, k + d))
        return dict(prompt="[[1/k(k + %d)]] = ( )([[1/k]] − [[1/k + %d]])" % (d, d), answer="1/%d" % d, accept=["[[1/%d]]" % d],
                    topic="부분분수", why="두 분모의 차가 %d" % d)
    for k in range(1, 9):
        assert F(1, (2 * k - 1) * (2 * k + 1)) == F(1, 2) * (F(1, 2 * k - 1) - F(1, 2 * k + 1))
    return dict(prompt="[[1/(2k − 1)(2k + 1)]] = ( )([[1/2k − 1]] − [[1/2k + 1]])", answer="1/2", accept=["[[1/2]]"],
                topic="부분분수", why="두 분모의 차가 2")


def b12(r):
    a = r.choice([0, 1, 2, 3])
    lo = "√{k}" if a == 0 else "√{k + %d}" % a
    hi = "√{k + %d}" % (a + 1)
    for k in range(1, 6):
        assert abs(1 / ((k + a) ** .5 + (k + a + 1) ** .5) - ((k + a + 1) ** .5 - (k + a) ** .5)) < 1e-12
    return dict(prompt="분모를 유리화하면 [[1/%s + %s]] = ( )" % (lo, hi), answer="%s − %s" % (hi, lo), wide=True,
                accept=["%s - %s" % (hi, lo), "−%s + %s" % (lo, hi)], topic="무리식 꼴의 합", why="분모·분자에 %s − %s%s 곱한다" % (hi, lo, "를" if re.sub(r"\W", "", lo)[-1:] in "k2459" else "을"))


def b13(r):
    return dict(prompt="수열 {a_{n}}에서 b_{n} = a_{n+1} − a_{n} (n = 1, 2, 3, ⋯)으로 정한 수열 {b_{n}}을 수열 {a_{n}}의 ( )이라 한다.",
                answer="계차수열", accept=["계차 수열"], topic="계차수열", why="이웃한 두 항의 차로 이루어진 수열")


def b14(r):
    s = r.choice(["b", "c"])
    return dict(prompt="수열 {a_{n}}의 계차수열을 {%s_{n}}이라 하면 n ≥ 2일 때 a_{n} = a_{1} + %s ( )" % (s, SIG("n−1")),
                answer="%s_{k}" % s, accept=["%s_k" % s, "%sk" % s], topic="계차수열", why="a_{n} = a_{1} + %s_{1} + ⋯ + %s_{n−1}" % (s, s))


def b15(r):
    return dict(prompt="수열 {a_{n}}의 첫째항부터 제n항까지의 합을 S_{n}이라 하면 a_{1} = S_{1}이고, n ≥ 2일 때 a_{n} = S_{n} − ( )",
                answer="S_{n−1}", accept=["S_{n-1}", "S_n-1", "S(n−1)"], topic="합과 일반항", why="S_{n} − S_{n−1} = a_{n}")


# ------------------------------------------------------------------ 서술형 3 (각 5점)
def e1(r):
    p, q, m = r.randint(2, 6), r.choice([x for x in range(-5, 6) if x]), r.randint(8, 15)
    A, B = F(p, 2), F(p, 2) + q
    val = sum(p * k + q for k in range(1, m + 1))
    assert val == A * m * m + B * m
    ex = poly([A, B, 0])
    for n in range(1, 20):
        assert sum(p * k + q for k in range(1, n + 1)) == A * n * n + B * n
    cq = ("+ " if q > 0 else "− ") + ("" if abs(q) == 1 else str(abs(q)))
    return dict(prompt="∑의 성질과 자연수의 합 공식을 이용하여 %s (%dk %s)의 값을 n에 대한 식으로 나타내고, 이를 이용하여 %s (%dk %s)의 값을 구하시오." % (SIG("n"), p, sg(q), SIG(m), p, sg(q)),
                model="%s (%dk %s) = %d%s k %s%s 1 = %d × [[n(n + 1)/2]] %s = %s. n = %s 대입하면 %d." % (
                    SIG("n"), p, sg(q), p, SIG("n"), cq, SIG("n"), p, cq + "n", ex, J(m, "을를"), val),
                keyPoints=["∑ 나누기·상수 꺼내기", "= %s" % ex, "값 %d" % val],
                rubric=[{"text": "%d%s k %s%s 1 처럼 ∑의 성질로 나누고 상수를 앞으로 꺼냄" % (p, SIG("n"), cq, SIG("n")), "points": 2},
                        {"text": "자연수의 합 공식을 써서 정리한 식: %s" % ex, "points": 2},
                        {"text": "n = %d 대입, 값 %d" % (m, val), "points": 1}], h=58)


def e2(r):
    if r.random() < .5:
        m, c = r.randint(6, 15), r.randint(2, 9)
        wrong, right = tri(m) + c, tri(m) + m * c
        assert right == sum(k + c for k in range(1, m + 1)) and wrong != right
        return dict(prompt="다음은 어떤 학생의 풀이이다. 잘못된 부분을 찾아 그 이유를 설명하고, 바른 값을 구하시오.\n「 %s (k + %d) = %s k + %d = %d + %d = %d 」" % (SIG(m), c, SIG(m), c, tri(m), c, wrong),
                    model="%s %s %s %d번 더한 것이므로 %s 아니라 %d × %d = %d이다. 바른 값: %d + %d = %d." % (SIG(m), J(c, "은는"), J(c, "을를"), m, J(c, "이가"), c, m, m * c, tri(m), m * c, right),
                    keyPoints=["상수의 합 %s c = %dc" % (SIG(m), m), "바른 값 %d" % right],
                    rubric=[{"text": "상수 %d의 합을 잘못 계산한 곳(%s k + %d 부분)을 찾음" % (c, SIG(m), c), "points": 2},
                            {"text": "이유: 상수 %s %d번 더해야 함(%s %d = %d)" % (J(c, "을를"), m, SIG(m), c, m * c), "points": 1},
                            {"text": "바른 값 %d" % right, "points": 2}], h=58)
    a1, a2, b1_, b2_ = r.randint(1, 5), r.randint(1, 5), r.randint(1, 5), r.randint(1, 5)
    L, R = a1 * b1_ + a2 * b2_, (a1 + a2) * (b1_ + b2_)
    assert L != R
    return dict(prompt="「 %s a_{k}b_{k} = %s a_{k} × %s b_{k} 」가 항상 성립하는지 판단하고, a_{1} = %d, a_{2} = %d, b_{1} = %d, b_{2} = %s 이용하여 그 이유를 설명하시오." % (SIG(2), SIG(2), SIG(2), a1, a2, b1_, J(b2_, "을를")),
                model="성립하지 않는다. 좌변 = %d × %d + %d × %d = %d, 우변 = (%d + %d)(%d + %d) = %d이므로 %d ≠ %d. 곱의 합은 합의 곱과 다르다." % (a1, b1_, a2, b2_, L, a1, a2, b1_, b2_, R, L, R),
                keyPoints=["성립하지 않음", "좌변 %d" % L, "우변 %d" % R],
                rubric=[{"text": "성립하지 않는다고 판단", "points": 1},
                        {"text": "좌변 a_{1}b_{1} + a_{2}b_{2} = %d 계산" % L, "points": 2},
                        {"text": "우변 (a_{1} + a_{2})(b_{1} + b_{2}) = %d 계산, 서로 달라 성립하지 않음을 설명" % R, "points": 2}], h=58)


def e3(r):
    if r.random() < .5:
        while True:
            a1, p, q = r.randint(1, 6), r.choice([1, 2, 3]), r.randint(-1, 4)
            seq = [a1]
            for n in range(1, 8):
                seq.append(seq[-1] + p * n + q)
            if len(set(seq)) == 8 and p + q != 0:
                break
        A, B, C = F(p, 2), q - F(p, 2), a1 - q
        for n in range(1, 9):
            assert seq[n - 1] == A * n * n + B * n + C
        gen = poly([A, B, C]); bn = poly([p, q])
        return dict(prompt="수열 %s, ⋯의 계차수열을 구하여 이 수열의 일반항 a_{n}을 구하는 과정을 설명하시오. (계차수열은 등차수열이다.)" % ", ".join(map(str, seq[:5])),
                    model="계차수열은 %s, ⋯이므로 b_{n} = %s. n ≥ 2일 때 a_{n} = %d + %s (%s) = %s이고, n = 1일 때도 a_{1} = %d이므로 a_{n} = %s." % (
                        ", ".join(str(seq[i + 1] - seq[i]) for i in range(4)), bn, a1, SIG("n−1"), poly([p, q], "k"), gen, a1, gen),
                    keyPoints=["b_{n} = %s" % bn, "a_{n} = a_{1} + ∑ b_{k}", "a_{n} = %s" % gen],
                    rubric=[{"text": "계차수열을 구하고 b_{n} = %s" % bn, "points": 2},
                            {"text": "a_{n} = a_{1} + %s b_{k} (n ≥ 2) 를 세워 계산" % SIG("n−1"), "points": 2},
                            {"text": "a_{n} = %s (n = 1일 때도 성립 확인)" % gen, "points": 1}], h=58)
    d, m = r.choice([1, 2]), r.randint(6, 20)
    if d == 1:
        v = sum(F(1, k * (k + 1)) for k in range(1, m + 1)); assert v == 1 - F(1, m + 1)
        return dict(prompt="%s [[1/k(k + 1)]]의 값을 구하고, 계산할 때 많은 항이 없어지는 이유를 설명하시오." % SIG(m),
                    model="[[1/k(k + 1)]] = [[1/k]] − [[1/k + 1]]이므로 합은 (1 − [[1/2]]) + ([[1/2]] − [[1/3]]) + ⋯ + ([[1/%d]] − [[1/%d]]). 앞 괄호의 빼는 항과 뒤 괄호의 더하는 항이 서로 지워져 1 − [[1/%d]] = %s." % (m, m + 1, m + 1, plain(v)),
                    keyPoints=["부분분수", "이웃한 항이 지워짐", "값 %s" % plain(v)],
                    rubric=[{"text": "[[1/k(k + 1)]] = [[1/k]] − [[1/k + 1]] 로 나눔", "points": 2},
                            {"text": "이웃한 괄호의 항이 서로 지워진다고 설명(나열해 보여도 인정)", "points": 2},
                            {"text": "값 %s" % plain(v), "points": 1}], h=58)
    v = sum(F(1, (2 * k - 1) * (2 * k + 1)) for k in range(1, m + 1)); assert v == F(m, 2 * m + 1)
    return dict(prompt="%s [[1/(2k − 1)(2k + 1)]]의 값을 구하고, 계산할 때 많은 항이 없어지는 이유를 설명하시오." % SIG(m),
                model="[[1/(2k − 1)(2k + 1)]] = [[1/2]]([[1/2k − 1]] − [[1/2k + 1]])이므로 합은 [[1/2]]{(1 − [[1/3]]) + ([[1/3]] − [[1/5]]) + ⋯ + ([[1/%d]] − [[1/%d]])}. 이웃한 항이 지워져 [[1/2]](1 − [[1/%d]]) = %s." % (2 * m - 1, 2 * m + 1, 2 * m + 1, plain(v)),
                keyPoints=["부분분수(앞에 1/2)", "이웃한 항이 지워짐", "값 %s" % plain(v)],
                rubric=[{"text": "[[1/(2k − 1)(2k + 1)]] = [[1/2]]([[1/2k − 1]] − [[1/2k + 1]]) 로 나눔", "points": 2},
                        {"text": "이웃한 괄호의 항이 서로 지워진다고 설명(나열해 보여도 인정)", "points": 2},
                        {"text": "값 %s" % plain(v), "points": 1}], h=58)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
