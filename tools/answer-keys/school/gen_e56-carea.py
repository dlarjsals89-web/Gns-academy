#!/usr/bin/env python3
"""초6-09 원의 넓이(e56-carea) — ③ 응용·심화 학교 시험형 20회분 (2층, 2026-12-20 새 단원).
2022 개정 초6-2 「원의 넓이」: 원주와 지름, 원주율, 원주 구하기, 원의 넓이 어림하기·공식, 색칠한 부분의 넓이.
원주율은 문제마다 밝힌다(대부분 3.14, 일부 3). 모든 정답은 Fraction 으로 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from e56_util import *
from e_circle import PI, PI3, cm, fig_square_circle, fig_ring, fig_lens, fig_semi, fig_track, fig_estimate

META = dict(unit="e56-carea", tag="초6-09", title="원의 넓이", grade="초6")
P = " (원주율: 3.14)"
P3 = " (원주율: 3)"


def dmc(r, ans, wrong, unit="cm", lo=0):
    return mc(r, ans, [w for w in wrong if w != ans], fmt=lambda v: dec(v) + " " + unit, lo=lo)


TRUE = ["원주율은 원의 지름에 대한 원주의 비율입니다.", "원의 크기와 관계없이 원주율은 일정합니다.", "(원주) ÷ (지름)을 계산하면 약 3.14입니다.",
        "원주는 지름의 약 3배입니다.", "원주율은 3.1415926…과 같이 끝없이 이어지는 수입니다."]
FALSE = ["원이 클수록 원주율도 커집니다.", "원주율은 원주를 반지름으로 나눈 값입니다.", "원주는 지름의 약 2배입니다.", "원주율은 정확히 3.14입니다.",
         "원주율은 (지름) ÷ (원주)로 구합니다.", "지름이 2배가 되면 원주율도 2배가 됩니다."]


def q1(r):
    good = r.choice([True, False])
    if good:
        ans = r.choice(TRUE); wrong = r.sample(FALSE, 4)
    else:
        ans = r.choice(FALSE); wrong = r.sample(TRUE, 4)
    ch, k = smc(r, ans, wrong)
    return dict(type="mc", prompt="원주와 원주율에 대한 설명으로 %s 것은?" % ("옳은" if good else "옳지 않은"), choices=ch, answer=k,
                why="원주율 = (원주) ÷ (지름), 원의 크기와 관계없이 약 3.14로 일정하다. 답: " + ans, topic="원주율의 뜻", level="하")


def q2(r):
    use_r = r.choice([True, False])
    n = r.randint(3, 25)
    d = 2 * n if use_r else n
    ans = d * PI
    wrong = [n * PI if use_r else F(n, 2) * PI, d * d * PI, n * n * PI, d * 3, 2 * d * PI]
    ch, k = dmc(r, ans, wrong)
    return dict(type="mc", prompt="%s %d cm인 원의 원주는 몇 cm입니까?%s" % ("반지름이" if use_r else "지름이", n, P), choices=ch, answer=k,
                why="(원주) = (지름) × (원주율) = %d × 3.14 = %s (cm)" % (d, dec(ans)), topic="원주 구하기", level="하")


def q3(r):
    d = r.randint(4, 40)
    c = d * PI
    want_r = r.choice([True, False]) and d % 2 == 0
    ans = F(d, 2) if want_r else F(d)
    wrong = [F(d) if want_r else F(d, 2), F(d * 2), ans + 1, ans - 1, ans + 2]
    ch, k = dmc(r, ans, wrong)
    return dict(type="mc", prompt="원주가 %s cm인 원의 %s 몇 cm입니까?%s" % (dec(c), "반지름은" if want_r else "지름은", P), choices=ch, answer=k,
                why="(지름) = (원주) ÷ (원주율) = %s ÷ 3.14 = %d (cm)%s" % (dec(c), d, (", 반지름 = %d ÷ 2 = %s (cm)" % (d, dec(ans))) if want_r else ""), topic="원주로 지름 구하기", level="하")


def q4(r):
    use_d = r.choice([True, False])
    rad = r.randint(2, 15)
    d = 2 * rad
    ans = rad * rad * PI
    wrong = [d * PI, d * d * PI, rad * PI, rad * rad * 3, rad * 2 * PI * 2]
    ch, k = dmc(r, ans, wrong, "cm^2")
    return dict(type="mc", prompt="%s %d cm인 원의 넓이는 몇 cm^2입니까?%s" % ("지름이" if use_d else "반지름이", d if use_d else rad, P), choices=ch, answer=k,
                why="%s(원의 넓이) = (반지름) × (반지름) × (원주율) = %d × %d × 3.14 = %s (cm^2)" % ("반지름은 %d cm. " % rad if use_d else "", rad, rad, dec(ans)), topic="원의 넓이", level="하")


def q5(r):
    rad = r.randint(3, 15)
    a, b = 2 * rad * rad, 4 * rad * rad
    ask = r.choice(["합", "차"])
    ans = a + b if ask == "합" else b - a
    wrong = [b, a, rad * rad * 3, a + b if ask == "차" else b - a, ans + rad, ans - rad]
    ch, k = mc(r, ans, [w for w in wrong if w != ans], lo=0)
    return dict(type="mc", prompt="반지름이 %d cm인 원의 넓이를 원 안의 정사각형과 원 밖의 정사각형의 넓이로 어림하려고 합니다. '원의 넓이는 ㉠ cm^2보다 크고 ㉡ cm^2보다 작습니다.'에서 ㉠과 ㉡의 %s 얼마입니까?" % (rad, jo(ask, "은", "는")),
                figure=fig_estimate("%d cm" % rad), choices=ch, answer=k,
                why="원 안의 정사각형(마름모 모양)은 대각선이 %d cm이므로 %d × %d ÷ 2 = %d, 원 밖의 정사각형은 %d × %d = %d. ㉠ = %d, ㉡ = %d → %s %d" % (
                    2 * rad, 2 * rad, 2 * rad, a, 2 * rad, 2 * rad, b, a, b, ask, ans), topic="원의 넓이 어림하기", level="중")


def q6(r):
    d = r.choice([30, 40, 50, 60, 70, 80, 90, 100])
    n = r.randint(3, 12)
    ans = d * PI * n
    wrong = [F(d, 2) * PI * n, d * PI * (n + 1), d * PI, d * 3 * n, 2 * d * PI * n]
    ch, k = dmc(r, ans, wrong)
    obj = r.choice(["굴렁쇠", "바퀴", "훌라후프"])
    return dict(type="mc", prompt="지름이 %d cm인 %s 똑바로 %d바퀴 굴렸습니다. %s 굴러간 거리는 몇 cm입니까?%s" % (d, jo(obj, "을", "를"), n, jo(obj, "이", "가"), P), choices=ch, answer=k,
                why="한 바퀴 굴러간 거리는 원주 %d × 3.14 = %s (cm), %d바퀴: %s × %d = %s (cm)" % (d, dec(d * PI), n, dec(d * PI), n, dec(ans)), topic="원주의 활용", level="중")


def q7(r):
    rad = r.randint(2, 15)
    c = 2 * rad * PI
    ans = rad * rad * PI
    wrong = [4 * rad * rad * PI, c, rad * PI, (2 * rad) * PI * rad, rad * rad * 3]
    ch, k = dmc(r, ans, wrong, "cm^2")
    return dict(type="mc", prompt="원주가 %s cm인 원의 넓이는 몇 cm^2입니까?%s" % (dec(c), P), choices=ch, answer=k,
                why="지름 = %s ÷ 3.14 = %d (cm), 반지름 %d cm → 넓이 %d × %d × 3.14 = %s (cm^2)" % (dec(c), 2 * rad, rad, rad, rad, dec(ans)), topic="원주로 넓이 구하기", level="중")


def q8(r):
    a = r.randint(2, 6); t = r.choice([2, 3, 4])
    b = a * t
    kind = r.choice(["반지름", "지름"])
    want = r.choice(["넓이", "원주"])
    ans = t * t if want == "넓이" else t
    wrong = [t, t * t, 2 * t, t * t + 1, t + 1, t * t * t]
    ch, k = mc(r, ans, [w for w in wrong if w != ans], lo=1, fmt=lambda v: "%d배" % v)
    return dict(type="mc", prompt="%s %d cm인 원 ㉮와 %s %d cm인 원 ㉯가 있습니다. 원 ㉯의 %s 원 ㉮의 %s 몇 배입니까?" % (jo(kind, "이", "가"), a, jo(kind, "이", "가"), b, jo(want, "은", "는"), jo(want, "의", "의")),
                choices=ch, answer=k,
                why="%s %d배이므로 원주는 %d배, 넓이는 %d × %d = %d배" % (jo(kind, "이", "가"), t, t, t, t, t * t), topic="원의 크기와 넓이·원주", level="중")


def q9(r):
    rad = r.randint(2, 12)
    s = 2 * rad
    ans = s * s - rad * rad * PI
    wrong = [rad * rad * PI, s * s, s * s - s * s * PI / 4 * 4 if False else s * s - 2 * rad * PI, s * s - rad * rad * 3, ans * 2]
    ch, k = dmc(r, ans, [w for w in wrong if w > 0], "cm^2")
    return dict(type="mc", prompt="한 변의 길이가 %d cm인 정사각형 안에 꼭 맞는 원을 그렸습니다. 색칠한 부분의 넓이는 몇 cm^2입니까?%s" % (s, P),
                figure=fig_square_circle("%d cm" % s), choices=ch, answer=k,
                why="정사각형 %d × %d = %d, 원(반지름 %d cm) %d × %d × 3.14 = %s → %d − %s = %s (cm^2)" % (s, s, s * s, rad, rad, rad, dec(rad * rad * PI), s * s, dec(rad * rad * PI), dec(ans)),
                topic="색칠한 부분의 넓이", level="중상")


def q10(r):
    while True:
        R, a = r.randint(4, 15), r.randint(2, 10)
        if a < R:
            break
    ans = (R * R - a * a) * PI
    wrong = [R * R * PI, (R - a) * (R - a) * PI, (R * R + a * a) * PI, 2 * (R - a) * PI, (R * R - a * a) * 3]
    ch, k = dmc(r, ans, [w for w in wrong if w > 0], "cm^2")
    return dict(type="mc", prompt="중심이 같은 두 원을 그렸습니다. 큰 원의 반지름은 %d cm, 작은 원의 반지름은 %d cm일 때 색칠한 부분의 넓이는 몇 cm^2입니까?%s" % (R, a, P),
                figure=fig_ring("%d cm" % R, "%d cm" % a), choices=ch, answer=k,
                why="%d × %d × 3.14 − %d × %d × 3.14 = %s − %s = %s (cm^2)" % (R, R, a, a, dec(R * R * PI), dec(a * a * PI), dec(ans)), topic="색칠한 부분의 넓이", level="상")


def q11(r):
    a = r.choice([2, 4, 6, 8, 10, 12, 14, 20])
    q = a * a * PI / 4
    ans = 2 * q - a * a
    wrong = [q, 2 * q, a * a - q, a * a, 2 * (a * a - q)]
    ch, k = dmc(r, ans, [w for w in wrong if w > 0], "cm^2")
    return dict(type="mc", prompt="한 변의 길이가 %d cm인 정사각형 안에 두 꼭짓점을 각각 중심으로 하는 원의 일부(원의 [[1/4]])를 두 개 그렸습니다. 색칠한 부분의 넓이는 몇 cm^2입니까?%s" % (a, P),
                figure=fig_lens("%d cm" % a), choices=ch, answer=k,
                why="원의 [[1/4]] 하나: %d × %d × 3.14 ÷ 4 = %s. 두 개의 넓이에서 정사각형 넓이를 빼면 %s × 2 − %d = %s (cm^2)" % (a, a, dec(q), dec(q), a * a, dec(ans)),
                topic="색칠한 부분의 넓이", level="상")


def q12(r):
    quarter = r.choice([True, False])
    if quarter:
        rad = r.randint(2, 20)
        arc = 2 * rad * PI / 4
        ans = arc + 2 * rad
        wrong = [arc, arc + rad, 2 * rad * PI + 2 * rad, rad * rad * PI / 4, arc * 2 + 2 * rad]
        lab, txt_ = "%d cm" % rad, "반지름이 %d cm인 원의 [[1/4]]" % rad
        why = "곡선 부분 %d × 2 × 3.14 ÷ 4 = %s, 반지름 두 개 %d → %s + %d = %s (cm)" % (rad, dec(arc), 2 * rad, dec(arc), 2 * rad, dec(ans))
    else:
        d = 2 * r.randint(2, 20)
        arc = d * PI / 2
        ans = arc + d
        wrong = [arc, d * PI, d * PI + d, arc + d / 2, F(d, 2) * F(d, 2) * PI / 2]
        lab, txt_ = "%d cm" % d, "지름이 %d cm인 반원" % d
        why = "곡선 부분 %d × 3.14 ÷ 2 = %s, 지름 %d → %s + %d = %s (cm)" % (d, dec(arc), d, dec(arc), d, dec(ans))
    ch, k = dmc(r, ans, [w for w in wrong if w > 0])
    return dict(type="mc", prompt="다음 도형은 %s입니다. 이 도형의 둘레는 몇 cm입니까?%s" % (txt_, P), figure=fig_semi(lab, quarter), choices=ch, answer=k, why=why,
                topic="원의 일부의 둘레", level="상")


def s13(r):
    rad = r.randint(2, 20)
    S = rad * rad * PI
    ans = 2 * rad * PI
    return dict(type="short", prompt="넓이가 %s cm^2인 원의 원주는 몇 cm인지 구하시오.%s" % (dec(S), P), answer=dec(ans), accept=[dec(ans) + "cm", dec(ans) + " cm"], unit="cm",
                why="%s ÷ 3.14 = %d = %d × %d이므로 반지름 %d cm, 원주 %d × 3.14 = %s (cm)" % (dec(S), rad * rad, rad, rad, rad, 2 * rad, dec(ans)), topic="넓이로 원주 구하기", level="중")


def s14(r):
    rad = r.randint(3, 20)
    L = 2 * rad * PI
    ans = rad * rad * PI
    obj = r.choice(["끈", "철사", "리본"])
    prompt = "길이가 %s cm인 %s 겹치지 않게 모두 사용하여 원을 하나 만들었습니다. 만든 원의 넓이는 몇 cm^2인지 구하시오.%s" % (dec(L), jo(obj, "을", "를"), P)
    model = "%s의 길이가 원주이므로 지름은 %s ÷ 3.14 = %d (cm), 반지름은 %d cm. 넓이는 %d × %d × 3.14 = %s (cm^2)." % (obj, dec(L), 2 * rad, rad, rad, rad, dec(ans))
    return ess(prompt, cm(ans, "cm^2"), model, [("원주로 지름(%d cm) 또는 반지름(%d cm)을 구함" % (2 * rad, rad), 3), ("(반지름) × (반지름) × (원주율)로 넓이를 구하는 식", 3), ("답 %s cm^2" % dec(ans), 2)],
               h=34, topic="원주와 넓이의 관계", level="중상")


def s15(r):
    while True:
        d = r.choice([40, 50, 60, 70, 80, 100])
        n = r.randint(5, 20)
        m = r.choice([50, 100, 200, 300, 157 * 2, 628, 942])
        dist = d * PI * n / 100
        laps = F(m * 100) / (d * PI)
        if laps.denominator == 1 and 5 <= laps <= 400 and laps != n and is_fin(dist, 2):
            break
    head = "지름이 %d cm인 바퀴가 있습니다. 다음 물음에 답하시오.%s" % (d, P)
    p1 = "이 바퀴가 %d바퀴 굴러간 거리는 몇 m인지 구하시오." % n
    p2 = "이 바퀴로 %d m를 가려면 바퀴가 몇 바퀴 굴러야 하는지 구하시오." % m
    model = "(1) 한 바퀴는 원주 %d × 3.14 = %s (cm). %d바퀴: %s × %d = %s (cm) = %s (m). (2) %d m = %d cm, %d ÷ %s = %d (바퀴)." % (
        d, dec(d * PI), n, dec(d * PI), n, dec(dist * 100), dec(dist), m, m * 100, m * 100, dec(d * PI), laps)
    it = ess2(head, p1, p2, "(1) %s m (2) %d바퀴" % (dec(dist), laps), model,
              [("(1) 한 바퀴 굴러간 거리 = 원주 %s cm" % dec(d * PI), 2), ("(1) %s m(단위 바꾸기 포함)" % dec(dist), 3), ("(2) %d m = %d cm로 바꾸어 원주로 나누는 식" % (m, m * 100), 2), ("(2) %d바퀴" % laps, 3)],
              h=44, topic="원주의 활용", level="상")
    return it


def s16(r):
    L = r.choice([20, 30, 40, 50, 60, 80, 100])
    rad = r.choice([5, 10, 15, 20, 25])
    per = 2 * L + 2 * rad * PI
    area = L * 2 * rad + rad * rad * PI
    head = "다음은 직사각형의 양쪽에 반원을 붙여 만든 운동장 모양입니다. 직사각형의 가로는 %d m, 반원의 지름은 %d m입니다. 다음 물음에 답하시오.%s" % (L, 2 * rad, P)
    p1 = "운동장의 둘레는 몇 m인지 구하시오."
    p2 = "운동장의 넓이는 몇 m^2인지 구하시오."
    model = ("(1) 양쪽 반원 두 개의 곡선 부분을 합하면 지름 %d m인 원의 원주이므로 %d × 3.14 = %s (m). 둘레 = %s + %d × 2 = %s (m). "
             "(2) 직사각형 %d × %d = %d (m^2), 반원 두 개 = 반지름 %d m인 원 %d × %d × 3.14 = %s (m^2). 넓이 = %d + %s = %s (m^2)." % (
                 2 * rad, 2 * rad, dec(2 * rad * PI), dec(2 * rad * PI), L, dec(per), L, 2 * rad, L * 2 * rad, rad, rad, rad, dec(rad * rad * PI), L * 2 * rad, dec(rad * rad * PI), dec(area)))
    it = ess2(head, p1, p2, "(1) %s m (2) %s m^2" % (dec(per), dec(area)), model,
              [("(1) 두 반원의 곡선 부분 = 원 하나의 원주 %s m" % dec(2 * rad * PI), 3), ("(1) 둘레 %s m" % dec(per), 3),
               ("(2) 직사각형 %d m^2와 원 %s m^2로 나누어 구함" % (L * 2 * rad, dec(rad * rad * PI)), 4), ("(2) 넓이 %s m^2" % dec(area), 4)], h=56, topic="원이 들어간 도형의 둘레와 넓이", level="최상")
    it["figure"] = fig_track("%d m" % L, "%d m" % (2 * rad))
    return it


# ---- 정답 번호 쏠림 막기(e56 단원과 같은 방식) ----
_mc_common = mc


def mc(r, ans, wrong, **kw):
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0]
    return _mc_common(r, ans, wrong, **kw)


_POS = [0] * 5


def _even(f):
    def g(r):
        for _try in range(200):
            it = f(r)
            if it.get("type") != "mc":
                return it
            a = int(it["answer"]) - 1
            if _POS[a] <= min(_POS) + 1:
                break
        _POS[a] += 1
        return it
    g.__name__ = f.__name__
    return g


if __name__ == "__main__":
    run(META, [_even(f) for f in [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]])
