#!/usr/bin/env python3
"""확통-04 「통계적 추정」(p-est) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층, 2026-12-20 현행 맞춤).
범위(2022 개정 확률과 통계): 모집단과 표본(전수조사·표본조사·임의추출), 표본평균의 평균·분산·분포, 모평균의 추정,
표본비율의 평균·분산·분포, 모비율의 추정 (모비율은 2022 개정에서 다시 들어옴).
정답은 Fraction 으로 계산하고 소수는 유한소수일 때만 쓴다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
from math import isqrt
from stage_common import run_concept, F, fs, plain

_spec = importlib.util.spec_from_file_location("pest3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_p-est.py"))
P3 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P3)
dec, XB, XL, PH, PNICE, CTX_P, sqrt_f, OK6 = P3.dec, P3.XB, P3.XL, P3.PH, P3.PNICE, P3.CTX_P, P3.sqrt_f, P3.OK6
Z95, Z99 = P3.Z95, P3.Z99

META = dict(unit="p-est", tag="확통-04", title="통계적 추정", grade="확률과 통계")
QH = "q̂"


def dacc(x):
    """소수 정답의 여러 표기 (0.25 / .25 / 1/4)"""
    x = F(x)
    out = [dec(x)]
    d = dec(x)
    if d.startswith("0."):
        out.append(d[1:])
    if x.denominator != 1:
        out.append(plain(x))
    return list(dict.fromkeys(out))


def sq_txt(x):
    x = F(x)
    return "%s^2" % plain(x) if x.denominator == 1 else "(%s)^2" % plain(x)


def eul_n(w):
    return "을" if P3._bat(w) else "를"


# ------------------------------------------------------------------ 빈칸
TERM = [("조사 대상 전체를 조사하는 것을 ( )라 한다.", "전수조사", ["전수 조사"]),
        ("조사 대상의 일부만을 뽑아서 조사하는 것을 ( )라 한다.", "표본조사", ["표본 조사"]),
        ("표본조사에서 조사하려는 대상 전체를 ( )이라 한다.", "모집단", []),
        ("표본조사에서 모집단에서 뽑은 일부를 ( )이라 한다.", "표본", []),
        ("모집단의 각 대상이 같은 확률로 뽑히도록 표본을 추출하는 방법을 ( )이라 한다.", "임의추출", ["임의 추출"]),
        ("한 번 뽑은 것을 되돌려 놓고 다시 뽑는 추출을 ( )이라 한다.", "복원추출", ["복원 추출"])]


def b1(r):
    p, a, ac = r.choice(TERM)
    return dict(prompt=p, answer=a, accept=ac, topic="모집단과 표본")


SYM = [("표본평균을 기호로 ( )와 같이 나타낸다.", XB, ["X̄", "Xbar", "bar X"]),
       ("표본분산이 S^2일 때, 표본표준편차는 ( )이다.", "S", ["√S^2", "√{S^2}", "√(S^2)"]),
       ("모평균, 모분산, 모표준편차를 기호로 m, ( ), σ로 나타낸다.", "σ^2", ["σ²"]),
       ("표본분산은 편차의 제곱의 합을 ( )로 나누어 구한다.", "n − 1", ["n-1", "n−1"])]


def b2(r):
    p, a, ac = r.choice(SYM)
    return dict(prompt=p, answer=a, accept=ac, topic="표본평균·표본분산의 기호")


FORM = [("모평균 m, 모표준편차 σ, 표본의 크기 n일 때 E(%s) = ( )" % XB, "m", []),
        ("모평균 m, 모표준편차 σ, 표본의 크기 n일 때 V(%s) = ( )" % XB, "σ^2/n", ["[[σ^2/n]]", "σ²/n"]),
        ("모평균 m, 모표준편차 σ, 표본의 크기 n일 때 σ(%s) = ( )" % XB, "σ/√n", ["[[σ/√{n}]]", "σ/√{n}", "σ/√(n)"])]


def b3(r):
    p, a, ac = r.choice(FORM)
    return dict(prompt=p, answer=a, accept=ac, topic="표본평균의 평균·분산 공식")


def b4(r):
    m = r.choice([20, 30, 50, 60, 80, 100, 150])
    k = r.choice([2, 3, 4, 5, 6, 8, 10])
    nn = k * k
    s = k * r.randint(1, 5) if r.random() < 0.6 else r.randint(2, 12)
    kind = r.choice(["E", "V", "sd"])
    if kind == "E":
        return dict(prompt="모집단 N(%d, %d^2), 표본의 크기 %d일 때 E(%s) = ( )" % (m, s, nn, XB),
                    answer=str(m), accept=[], topic="표본평균의 평균")
    if kind == "V":
        v = F(s * s, nn)
        return dict(prompt="모집단 N(%d, %d^2), 표본의 크기 %d일 때 V(%s) = ( )" % (m, s, nn, XB),
                    answer=plain(v), accept=[fs(v)] + ([dec(v)] if OK6(v) and v.denominator != 1 else []), topic="표본평균의 분산", why="%d ÷ %d" % (s * s, nn))
    v = F(s, k)
    return dict(prompt="모집단 N(%d, %d^2), 표본의 크기 %d일 때 σ(%s) = ( )" % (m, s, nn, XB),
                answer=plain(v), accept=[fs(v)] + ([dec(v)] if OK6(v) and v.denominator != 1 else []), topic="표본평균의 표준편차", why="%d ÷ √{%d}" % (s, nn))


def b5(r):
    if r.random() < 0.5:
        m, s = r.choice([50, 60, 100, 120]), r.choice([4, 6, 8, 10, 12])
        k = r.choice([2, 4])
        return dict(prompt="모집단 N(%d, %d^2), 표본의 크기 %d일 때 %s는 N(%d, ( ))을 따른다." % (m, s, k * k, XB, m),
                    answer=sq_txt(F(s, k)), accept=list(dict.fromkeys([plain(F(s * s, k * k)), "(%s)^2" % plain(F(s, k)), fs(F(s * s, k * k)), "(%s)^2" % fs(F(s, k))])),
                    topic="표본평균의 분포")
    return dict(prompt="모집단이 정규분포가 아니어도 n이 충분히 크면 %s는 근사적으로 ( )를 따른다." % XB, answer="정규분포",
                accept=["정규 분포", "정규분포 N(m, σ^2/n)"], topic="표본평균의 분포(큰 표본)")


def b6(r):
    conf = r.choice([95, 99])
    z = "1.96" if conf == 95 else "2.58"
    if r.random() < 0.5:
        return dict(prompt="모평균의 신뢰도 %d %% 신뢰구간: %s − %s × [[σ/√{n}]] ≤ m ≤ %s + ( ) × [[σ/√{n}]]" % (conf, XL, z, XL),
                    answer=z, accept=[], topic="모평균의 신뢰구간(식)")
    return dict(prompt="같은 표본에서 신뢰도를 95 %에서 99 %로 높이면 신뢰구간의 길이는 ( )진다.", answer="길어", accept=["길", "길어진다", "길어진다."],
                topic="신뢰도와 신뢰구간의 길이")


def b7(r):
    s, k, s0 = P3.nice_s0(r)
    nn = k * k
    xb = r.choice([50, 60, 72, 80, 100, 150, 200]) + r.choice([F(0), F(1, 2)])
    conf = r.choice([95, 99])
    z = Z95 if conf == 95 else Z99
    a, b = xb - z * s0, xb + z * s0
    ask = r.choice(["a", "b"])
    ans = a if ask == "a" else b
    return dict(prompt="σ = %d, n = %d, %s = %s일 때 신뢰도 %d %%의 신뢰구간 a ≤ m ≤ b에서 %s = ( ) (%s 이용)" % (s, nn, XL, dec(xb), conf, ask, dec(z)),
                answer=dec(ans), accept=dacc(ans), topic="모평균의 신뢰구간", why="%s %s %s × %d/%d" % (dec(xb), "−" if ask == "a" else "+", dec(z), s, k))


def b8(r):
    if r.random() < 0.5:
        kk = r.choice([4, 9, 16, 25])
        rt = isqrt(kk)
        return dict(prompt="같은 신뢰도에서 n을 %d배로 하면 모평균의 신뢰구간의 길이는 ( )배가 된다." % kk, answer="1/%d" % rt, accept=["[[1/%d]]" % rt] + ([dec(F(1, rt))] if OK6(F(1, rt)) else []),
                    topic="표본의 크기와 신뢰구간의 길이")
    s, k, s0 = P3.nice_s0(r)
    conf = r.choice([95, 99])
    z = Z95 if conf == 95 else Z99
    L = 2 * z * s0
    return dict(prompt="σ = %d, n = %d일 때 모평균의 신뢰도 %d %% 신뢰구간의 길이는 ( ) (%s 이용)" % (s, k * k, conf, dec(z)), answer=dec(L), accept=dacc(L), topic="신뢰구간의 길이", why="2 × %s × %d/%d" % (dec(z), s, k))


def b9(r):
    pre, who, unit = r.choice(CTX_P)
    ph = r.choice(PNICE)
    nn = r.choice([100, 200, 400, 500, 1000])
    x = ph * nn
    assert x.denominator == 1
    if r.random() < 0.3:
        return dict(prompt="크기가 n인 표본에서 어떤 특성을 가진 것의 개수가 X일 때, 표본비율 %s = ( )" % PH, answer="X/n", accept=["[[X/n]]"], topic="표본비율의 뜻")
    cop = "이었다" if (ord(who[-1]) - 0xAC00) % 28 else "였다"
    return dict(prompt="임의추출한 %d%s 중 %s%s %d%s일 때, 표본비율 %s = ( )"
                % (nn, unit, who, "이" if (ord(who[-1]) - 0xAC00) % 28 else "가", int(x), unit, PH),
                answer=dec(ph), accept=dacc(ph), topic="표본비율 구하기")


def b10(r):
    kind = r.choice(["E", "V", "sd"])
    if kind == "E":
        return dict(prompt="모비율 p, 표본의 크기 n일 때 E(%s) = ( )" % PH, answer="p", accept=[], topic="표본비율의 평균 공식")
    if kind == "V":
        return dict(prompt="모비율 p, 표본의 크기 n일 때 V(%s) = ( ) (q = 1 − p)" % PH, answer="pq/n",
                    accept=["[[pq/n]]", "p(1−p)/n", "p(1-p)/n"], topic="표본비율의 분산 공식")
    return dict(prompt="모비율 p, 표본의 크기 n일 때 σ(%s) = ( ) (q = 1 − p)" % PH, answer="√(pq/n)",
                accept=["√{[[pq/n]]}", "√{pq/n}", "√pq/√n", "√(pq)/√n"], topic="표본비율의 표준편차 공식")


def b11(r):
    while True:
        p = r.choice(PNICE)
        q = 1 - p
        nn = r.choice([100, 200, 400, 500, 625, 1000])
        kind = r.choice(["E", "V", "sd"])
        val = {"E": p, "V": p * q / nn, "sd": None}[kind]
        if kind == "sd":
            if isqrt(nn) ** 2 != nn:
                continue
            val = sqrt_f(p * q) / isqrt(nn)
        if OK6(val):
            break
    ask = {"E": "E(%s)" % PH, "V": "V(%s)" % PH, "sd": "σ(%s)" % PH}[kind]
    return dict(prompt="모비율 %s, 표본의 크기 %d일 때 %s = ( )" % (dec(p), nn, ask),
                answer=dec(val), accept=dacc(val), topic="표본비율의 평균·분산 계산")


def b12(r):
    if r.random() < 0.5:
        return dict(prompt="n이 충분히 크면 표본비율 %s는 근사적으로 정규분포 N(p, ( ))를 따른다. (q = 1 − p)" % PH, answer="pq/n",
                    accept=["[[pq/n]]", "p(1−p)/n", "p(1-p)/n"], topic="표본비율의 분포")
    if r.random() < 0.5:
        return dict(prompt="n이 충분히 크면 표본비율 %s는 근사적으로 정규분포 N(( ), [[pq/n]])을 따른다. (p는 모비율)" % PH, answer="p",
                    accept=[], topic="표본비율의 분포")
    return dict(prompt="n이 충분히 크면 Z = (%s − p) ÷ √{[[pq/n]]}은 근사적으로 ( )정규분포 N(0, 1)을 따른다." % PH, answer="표준",
                accept=["표준정규분포"], topic="표본비율의 표준화")


def b13(r):
    conf = r.choice([95, 99])
    z = "1.96" if conf == 95 else "2.58"
    pos = r.choice(["lo", "hi", "q"])
    L = "( )" if pos == "lo" else z
    R = "( )" if pos == "hi" else z
    rad = "√{[[%s%s/n]]}" % (PH, QH)
    tail = "(단, %s = 1 − %s)" % (QH, PH)
    if pos == "q":
        tail = "(단, %s = ( ))" % QH
    ans = {"lo": z, "hi": z, "q": "1 − %s" % PH}[pos]
    acc = ["1-p̂", "1−p̂", "1 - p̂"] if pos == "q" else []
    return dict(prompt="신뢰도 %d %%: %s − %s × %s ≤ p ≤ %s + %s × %s %s"
                       % (conf, PH, L, rad, PH, R, rad, tail), answer=ans, accept=acc, topic="모비율의 신뢰구간(식)")


def ci_case(r):
    for _ in range(500):
        pre, who, unit = r.choice(CTX_P)
        ph = r.choice(PNICE)
        k = r.choice([10, 20, 25, 40, 50])
        nn = k * k
        x = ph * nn
        conf = r.choice([95, 99])
        z = Z95 if conf == 95 else Z99
        sdv = sqrt_f(ph * (1 - ph)) / k
        a, b = ph - z * sdv, ph + z * sdv
        if x.denominator == 1 and a > 0 and b < 1 and OK6(a) and OK6(b):
            return pre, who, unit, ph, k, nn, int(x), conf, z, sdv, a, b
    raise RuntimeError


def b14(r):
    pre, who, unit, ph, k, nn, x, conf, z, sdv, a, b = ci_case(r)
    ask = r.choice(["a", "b"])
    ans = a if ask == "a" else b
    return dict(prompt="n = %d, %s = %s일 때 모비율의 신뢰도 %d %% 신뢰구간 a ≤ p ≤ b에서 %s = ( ) (%s 이용)"
                       % (nn, PH, dec(ph), conf, ask, dec(z)), answer=dec(ans), accept=dacc(ans), topic="모비율의 신뢰구간",
                why="√{%s × %s ÷ %d} = %s, %s %s %s × %s" % (dec(ph), dec(1 - ph), nn, dec(sdv), dec(ph), "−" if ask == "a" else "+", dec(z), dec(sdv)))


def b15(r):
    if r.random() < 0.4:
        kk = r.choice([4, 9, 16])
        rt = isqrt(kk)
        return dict(prompt="표본비율·신뢰도가 같을 때 n을 %d배로 하면 모비율의 신뢰구간의 길이는 ( )배" % kk, answer="1/%d" % rt,
                    accept=["[[1/%d]]" % rt] + ([dec(F(1, rt))] if OK6(F(1, rt)) else []), topic="모비율 신뢰구간의 길이(성질)")
    pre, who, unit, ph, k, nn, x, conf, z, sdv, a, b = ci_case(r)
    L = b - a
    return dict(prompt="n = %d, %s = %s일 때 모비율의 신뢰도 %d %% 신뢰구간의 길이는 ( ) (%s 이용)" % (nn, PH, dec(ph), conf, dec(z)),
                answer=dec(L), accept=dacc(L), topic="모비율 신뢰구간의 길이", why="2 × %s × %s" % (dec(z), dec(sdv)))


# ------------------------------------------------------------------ 서술형
def e1(r):
    m = r.choice([40, 50, 60, 80, 100, 120])
    k = r.choice([2, 3, 4, 5])
    s = k * r.randint(1, 4)
    nn = k * k
    k2 = 2 * k
    return dict(prompt="정규분포 N(%d, %d^2)을 따르는 모집단에서 크기가 %d인 표본을 임의추출할 때, 표본평균 %s의 평균과 표준편차를 구하시오. 또, 표본의 크기를 %s 늘리면 %s의 표준편차는 처음의 몇 배가 되는지 이유와 함께 쓰시오."
                       % (m, s, nn, XB, P3.ro(k2 * k2), XB),
                model="E(%s) = m = %d, σ(%s) = [[σ/√{n}]] = %d ÷ %d = %s. 표본의 크기를 %s 하면 σ(%s) = %d ÷ %d = %s이므로 처음의 [[1/2]]배이다. (표준편차는 √{n}에 반비례)"
                      % (XB, m, XB, s, k, plain(F(s, k)), P3.ro(k2 * k2), XB, s, k2, plain(F(s, k2))),
                keyPoints=["E(%s) = %d" % (XB, m), "σ(%s) = %s" % (XB, plain(F(s, k))), "1/2배"],
                rubric=[{"text": "E(%s) = %d" % (XB, m), "points": 1}, {"text": "σ(%s) = σ/√n = %s" % (XB, plain(F(s, k))), "points": 2},
                        {"text": "표본의 크기가 4배이면 표준편차는 1/√4 = 1/2배라고 이유와 함께 씀 (σ(%s) = %s 계산으로 보여도 인정)" % (XB, plain(F(s, k2))), "points": 2}], h=54)


def e2(r):
    s, k, s0 = P3.nice_s0(r)
    nn = k * k
    ctx = r.choice([("어느 과수원에서 수확한 사과 한 개의 무게", "g", [250, 280, 300, 320]), ("어느 고등학교 학생의 하루 스마트폰 사용 시간", "분", [120, 150, 180]),
                    ("어느 공장에서 생산한 건전지의 수명", "시간", [100, 120, 150])])
    xb = r.choice(ctx[2]) + r.choice([F(0), F(1, 2)])
    a, b = xb - Z95 * s0, xb + Z95 * s0
    return dict(prompt="%s 표준편차가 %d %s인 정규분포를 따른다고 한다. 크기가 %d인 표본을 임의추출하여 구한 표본평균이 %s %s일 때, 모평균 m에 대한 신뢰도 95 %%의 신뢰구간을 구하시오. (단, P(|Z| ≤ 1.96) = 0.95)"
                       % (P3.jo(ctx[0], "은", "는"), s, ctx[1], nn, dec(xb), ctx[1]),
                model="모평균의 신뢰도 95 %%의 신뢰구간은 %s − 1.96 × [[σ/√{n}]] ≤ m ≤ %s + 1.96 × [[σ/√{n}]]. σ/√n = %d ÷ %d = %s이므로 %s − %s ≤ m ≤ %s + %s, 즉 %s ≤ m ≤ %s."
                      % (XL, XL, s, k, dec(s0), dec(xb), dec(Z95 * s0), dec(xb), dec(Z95 * s0), dec(a), dec(b)),
                keyPoints=["%s ± 1.96 × σ/√n" % XL, "σ/√n = %s" % dec(s0), "%s ≤ m ≤ %s" % (dec(a), dec(b))],
                rubric=[{"text": "신뢰구간의 식 %s − 1.96 × σ/√n ≤ m ≤ %s + 1.96 × σ/√n을 씀" % (XL, XL), "points": 2},
                        {"text": "σ/√n = %s (1.96 × σ/√n = %s)" % (dec(s0), dec(Z95 * s0)), "points": 1},
                        {"text": "%s ≤ m ≤ %s" % (dec(a), dec(b)), "points": 2}], h=54)


def e3(r):
    pre, who, unit, ph, k, nn, x, conf, z, sdv, a, b = ci_case(r)
    obj = {"명": "명을", "개": "개를", "가구": "가구를"}[unit]
    sbj = {"명": "명이", "개": "개가", "가구": "가구가"}[unit]
    cop = "이었다" if (ord(who[-1]) - 0xAC00) % 28 else "였다"
    q = 1 - ph
    return dict(prompt="%s 중에서 %d%s 임의추출하여 조사하였더니 %d%s %s%s. %s 전체에서 %s의 비율 p에 대한 신뢰도 %d %%의 신뢰구간을 구하시오. (단, P(|Z| ≤ %s) = 0.%d)"
                       % (pre, nn, obj, x, sbj, who, cop, pre.replace("어느 ", "이 ", 1), who, conf, dec(z), conf),
                model="표본비율 %s = %d/%d = %s, %s = %s. 표본의 크기가 충분히 크므로 신뢰구간은 %s − %s√{[[%s%s/n]]} ≤ p ≤ %s + %s√{[[%s%s/n]]}. "
                      "√{%s × %s ÷ %d} = %s이므로 %s − %s × %s ≤ p ≤ %s + %s × %s, 즉 %s ≤ p ≤ %s."
                      % (PH, x, nn, dec(ph), QH, dec(q), PH, dec(z), PH, QH, PH, dec(z), PH, QH, dec(ph), dec(q), nn, dec(sdv),
                         dec(ph), dec(z), dec(sdv), dec(ph), dec(z), dec(sdv), dec(a), dec(b)),
                keyPoints=["%s = %s" % (PH, dec(ph)), "√(%s%s/n) = %s" % (PH, QH, dec(sdv)), "%s ≤ p ≤ %s" % (dec(a), dec(b))],
                rubric=[{"text": "표본비율 %s = %s%s 구함" % (PH, dec(ph), eul_n(dec(ph))), "points": 1},
                        {"text": "신뢰구간의 식 %s ± %s√(%s%s/n)을 세우고 √(%s%s/n) = %s%s 구함" % (PH, dec(z), PH, QH, PH, QH, dec(sdv), eul_n(dec(sdv))), "points": 2},
                        {"text": "%s ≤ p ≤ %s" % (dec(a), dec(b)), "points": 2}], h=54)


if __name__ == "__main__":
    run_concept(META, [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], [e1, e2, e3])
