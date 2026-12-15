#!/usr/bin/env python3
"""초6-05 비례식과 비례배분 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 5)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from e56_util import *

META = dict(unit="e56-prop", tag="초6-05", title="비례식과 비례배분", grade="초6")


def simp(a, b):
    """두 수(분수·소수 Fraction)의 비 → 가장 간단한 자연수의 비"""
    a, b = F(a), F(b)
    L = a.denominator * b.denominator
    x, y = int(a * L), int(b * L)
    g = gcd(x, y)
    return x // g, y // g


def rs(t):
    return "%d : %d" % t


def q1(r):
    while True:
        a, b = r.randint(2, 9), r.randint(2, 9)
        if gcd(a, b) == 1 and a != b:
            break
    m = r.randint(2, 6)
    ans = "%d : %d" % (a * m, b * m)
    wrong = ["%d : %d" % (b * m, a * m), "%d : %d" % (a + m, b + m), "%d : %d" % (a * m, b * m + m), "%d : %d" % (a * m + 1, b * m), "%d : %d" % (a * (m + 1), b * m)]
    wrong = [w for w in wrong if F(*map(int, w.split(" : "))) != F(a, b)]
    ch, k = smc(r, ans, wrong)
    return dict(type="mc", prompt="비율이 %s 같은 비는?" % jo("%d : %d" % (a, b), "과", "와"), choices=ch, answer=k,
                why="%d : %d의 전항과 후항에 %s 곱하면 %s" % (a, b, jo(str(m), "을", "를"), ans), topic="비의 성질", level="하")


def q2(r):
    while True:
        kind = r.choice(["dd", "fd", "ff"])
        if kind == "dd":
            a, b = F(r.randint(1, 30), 10), F(r.randint(1, 30), 10)
            sa, sb = dec(a), dec(b)
        elif kind == "fd":
            a = F(r.randint(1, 9), 10); b = F(r.randint(1, 5), r.choice([2, 3, 4, 5, 6]))
            sa, sb = dec(a), mx(b)
        else:
            a = F(r.randint(1, 5), r.choice([2, 3, 4, 5, 6])); b = F(r.randint(1, 5), r.choice([2, 3, 4, 5, 6, 7]))
            sa, sb = mx(a), mx(b)
        if a != b and a.denominator * 1 and (a * 10).denominator == 1 or kind != "dd":
            t = simp(a, b)
            if a != b and max(t) <= 40 and t[0] != t[1]:
                break
    ans = rs(t)
    wrong = [rs((t[1], t[0])), rs((t[0] * 2, t[1] * 2)), rs((a.numerator, b.numerator)) if a.numerator != b.numerator else rs((t[0] + 1, t[1])),
             rs((t[0] + 1, t[1] + 1)), rs((t[0], t[1] + 1)), rs((t[0] + 2, t[1]))]
    wrong = [w for w in wrong if w != ans]
    ch, k = smc(r, ans, wrong)
    return dict(type="mc", prompt="%s : %s 가장 간단한 자연수의 비로 나타낸 것은?" % (sa, jo(sb, "을", "를")), choices=ch, answer=k,
                why="전항과 후항에 같은 수를 곱하여 자연수로 만든 뒤, 최대공약수로 나누면 %s" % ans, topic="간단한 자연수의 비", level="하")


def q3(r):
    while True:
        a, b = r.randint(2, 12), r.randint(2, 12)
        m = r.randint(2, 9)
        if a != b and gcd(a, b) == 1:
            break
    pos = r.choice([0, 1, 2, 3])
    terms = [a, b, a * m, b * m]
    ans = terms[pos]
    shown = ["□" if i == pos else str(t) for i, t in enumerate(terms)]
    ch, k = mc(r, ans, [ans + m, ans - m, ans + 1, terms[[1, 0, 3, 2][pos]], ans * 2], lo=0)
    assert terms[0] * terms[3] == terms[1] * terms[2]
    return dict(type="mc", prompt="□ 안에 알맞은 수는?\n%s : %s = %s : %s" % tuple(shown), choices=ch, answer=k,
                why="외항의 곱과 내항의 곱은 같다: %d × %d = %d × %d" % (terms[0], terms[3], terms[1], terms[2]), topic="비례식의 성질", level="하")


def q4(r):
    while True:
        a, b = r.randint(1, 9), r.randint(1, 9)
        N = r.randint(20, 300)
        if a != b and gcd(a, b) == 1 and N % (a + b) == 0:
            break
    big = N * max(a, b) // (a + b); small = N - big
    who = r.choice(["형", "동생"])
    ans = N * a // (a + b) if who == "형" else N * b // (a + b)
    ch, k = mc(r, ans, [N - ans, N // a if N % a == 0 and N // a != ans else ans + a + b, N * a // b if (N * a) % b == 0 else ans + 1, ans + a + b, ans - (a + b)], lo=0)
    item = r.choice([("구슬", "개"), ("색종이", "장"), ("사탕", "개")])
    return dict(type="mc", prompt="%s %s 형과 동생이 %s 나누어 가지려고 합니다. %s %s 몇 %s 가집니까?" % (item[0], jo("%d%s" % (N, item[1]), "을", "를"), jo("%d : %d" % (a, b), "으로", "로"), jo(who, "은", "는"), jo(item[0], "을", "를"), item[1]),
                choices=ch, answer=k, why="%d × [[%d/%d]] = %d" % (N, a if who == "형" else b, a + b, ans), topic="비례배분", level="하")


def q5(r):
    while True:
        a = F(r.randint(1, 5), r.choice([2, 3, 4, 5, 6])); b = r.randint(2, 9); d = r.randint(2, 30)
        x = a * d / b
        if a.denominator > 1 and a < 1 and x.denominator > 1 and x.denominator <= 12:
            break
    assert a * d == b * x
    ch, k = mc(r, x, [b * d / a, a * b / d, x * 2, x + 1, b / (a * d)], fmt=mx, lo=0)
    return dict(type="mc", prompt="□ 안에 알맞은 수는?\n%s : %d = □ : %d" % (mx(a), b, d), choices=ch, answer=k,
                why="%d × □ = %s × %d = %s 이므로 □ = %s" % (b, plain(a), d, mxp(a * d), mxp(x)), topic="비례식의 성질(분수)", level="중")


def q6(r):
    while True:
        L = r.randint(2, 9); km = L * r.randint(8, 16); D = r.randint(50, 600)   # 1 L로 8~16 km (현실적인 연비)
        need = F(L * D, km)
        if D != km and D % 10 == 0 and is_fin(need, 1) and need > 1:
            break
    ch, k = mc(r, need, [F(km * D, L) if is_fin(F(km * D, L), 1) else need + 2, need + 1, need - 1 if need > 1 else need + 3, F(L * km, D) if is_fin(F(L * km, D), 2) else need * 2, need * 10], fmt=dec, lo=0)
    return dict(type="mc", prompt="휘발유 %d L로 %d km를 가는 자동차가 있습니다. 이 자동차가 %d km를 가려면 휘발유는 몇 L 필요합니까?" % (L, km, D), choices=ch, answer=k,
                why="%d : %d = □ : %d → %d × □ = %d × %d, □ = %s" % (L, km, D, km, L, D, dec(need)), topic="비례식의 활용", level="중")


def q7(r):
    while True:
        a, b = r.randint(1, 9), r.randint(1, 9); unit = r.randint(3, 15)
        if a != b and gcd(a, b) == 1:
            break
    x = a * unit; N = (a + b) * unit
    ch, k = mc(r, N, [x + b, x * b // a if (x * b) % a == 0 else N + a, x * (a + b), N - unit, N + unit], lo=0)
    return dict(type="mc", prompt="사탕을 형과 동생이 %s 나누어 가졌더니 형이 가진 사탕이 %d개였습니다. 처음 사탕은 모두 몇 개였습니까?" % (jo("%d : %d" % (a, b), "으로", "로"), x), choices=ch, answer=k,
                why="형은 전체의 [[%d/%d]]이므로 전체 = %d ÷ [[%d/%d]] = %d (개)" % (a, a + b, x, a, a + b, N), topic="비례배분의 전체 구하기", level="중")


def q8(r):
    while True:
        st = F(r.randint(5, 30), 10); sh = F(r.randint(5, 40), 10); tsh = F(r.randint(20, 150), 10)
        h = st * tsh / sh
        if st != sh and is_fin(h, 2) and h < 40 and len(dec(h)) <= 5:
            break
    ch, k = mc(r, h, [sh * tsh / st if is_fin(sh * tsh / st, 3) else h + 1, tsh - sh + st, h + F(1, 2), h * 2, st * sh / tsh if is_fin(st * sh / tsh, 3) else h + 2], fmt=dec, lo=0)
    return dict(type="mc", prompt="같은 시각에 길이가 %s m인 막대의 그림자 길이는 %s m이고, 나무의 그림자 길이는 %s m입니다. 나무의 높이는 몇 m입니까?" % (dec(st), dec(sh), dec(tsh)),
                choices=ch, answer=k, why="%s : %s = □ : %s → □ = %s" % (dec(st), dec(sh), dec(tsh), dec(h)), topic="비례식의 활용(그림자)", level="중")


def q9(r):
    while True:
        a, b = r.randint(1, 9), r.randint(1, 9); unit = r.randint(1, 6)
        if a != b and gcd(a, b) == 1:
            break
    w, h = a * unit, b * unit
    P = 2 * (w + h)
    ans = w * h
    ch, k = mc(r, ans, [(P // 2) ** 2 // 4 if (P // 2) % 2 == 0 else ans + 1, P * a * b // (a + b) if (P * a * b) % (a + b) == 0 else ans + a, (P * a // (a + b)) * (P * b // (a + b)) if (P * a) % (a + b) == 0 and (P * b) % (a + b) == 0 else ans * 2, ans * 2, ans + w], lo=0)
    return dict(type="mc", prompt="둘레가 %d cm이고, 가로와 세로의 비가 %d : %d인 직사각형의 넓이는 몇 cm^2입니까?" % (P, a, b), choices=ch, answer=k,
                why="가로 + 세로 = %d이므로 가로 %d × [[%d/%d]] = %d, 세로 %d. 넓이 %d × %d = %d" % (P // 2, P // 2, a, a + b, w, h, w, h, ans), topic="비례배분과 도형", level="상")


def q10(r):
    while True:
        p = F(r.randint(1, 4), r.choice([2, 3, 4, 5, 6])); q = F(r.randint(1, 4), r.choice([2, 3, 4, 5, 6, 7]))
        if p < 1 and q < 1 and p != q:
            t = simp(q, p)   # 가 × p = 나 × q → 가 : 나 = q : p
            if max(t) <= 30:
                break
    ans = rs(t)
    assert F(t[0]) * p == F(t[1]) * q
    wrong = [rs((t[1], t[0])), rs(simp(p, q)) if rs(simp(p, q)) != ans else rs((t[0] + 1, t[1])), rs((p.numerator, q.numerator)), rs((q.denominator, p.denominator)),
             rs((t[0] + 1, t[1])), rs((t[0], t[1] + 1))]
    wrong = [w for w in wrong if w != ans and not w.startswith("0")]
    ch, k = smc(r, ans, wrong)
    return dict(type="mc", prompt="가의 %s 나의 %s 같을 때, 가 : 나를 가장 간단한 자연수의 비로 나타낸 것은? (단, 가, 나는 0이 아닙니다.)" % (jo(mx(p), "과", "와"), jo(mx(q), "이", "가")), choices=ch, answer=k,
                why="가 × %s = 나 × %s 이므로 가 : 나 = %s : %s = %s" % (plain(p), plain(q), plain(q), plain(p), ans), topic="곱이 같은 두 수의 비", level="상")


def q11(r):
    while True:
        a, b = r.randint(1, 7), r.randint(1, 7); c, d = r.randint(1, 7), r.randint(1, 7)
        N = r.randint(20, 200)
        if gcd(a, b) != 1 or gcd(c, d) != 1 or F(a, b) <= F(c, d) or a == b or c == d:
            continue
        if N % (a + b) or N % (c + d):
            continue
        k = N * a // (a + b) - N * c // (c + d)
        if k > 0:
            break
    x0 = N * a // (a + b); x1 = x0 - k
    assert F(x1, N - x1) == F(c, d)
    ch, kk = mc(r, k, [N * c // (c + d), x0, abs(a - c) * 2, k + 1, k * 2], lo=0)
    return dict(type="mc", prompt="구슬 %d개를 형과 동생이 %s 나누어 가졌습니다. 그 뒤 형이 동생에게 구슬 몇 개를 주었더니 형과 동생의 구슬 수의 비가 %s 되었습니다. 형이 동생에게 준 구슬은 몇 개입니까?" % (N, jo("%d : %d" % (a, b), "으로", "로"), jo("%d : %d" % (c, d), "이", "가")),
                choices=ch, answer=kk, why="처음 형 %d × [[%d/%d]] = %d개, 나중 형 %d × [[%d/%d]] = %d개이므로 %d개를 주었다." % (N, a, a + b, x0, N, c, c + d, x1, k),
                topic="비례배분의 활용", level="상")


def q12(r):
    while True:
        a, b = r.randint(1, 9), r.randint(2, 9); c, d = r.randint(1, 9), r.randint(1, 9); m = r.randint(2, 30)
        if gcd(a, b) != 1 or gcd(c, d) != 1 or b * c - a * d <= 0:
            continue
        kk = F(m * d, b * c - a * d)
        if kk.denominator == 1 and 2 <= kk <= 20:
            break
    kk = int(kk); A, B = a * kk, b * kk
    assert F(A + m, B) == F(c, d)
    ask = r.choice(["가", "나"])
    ans = A if ask == "가" else B
    ch, k = mc(r, ans, [B if ask == "가" else A, A + m, ans + kk, ans * 2, ans - kk], lo=0)
    return dict(type="mc", prompt="두 수 가와 나의 비는 %d : %d입니다. 가에 %s 더하면 가와 나의 비가 %s 됩니다. %s는 얼마입니까?" % (a, b, jo(str(m), "을", "를"), jo("%d : %d" % (c, d), "이", "가"), ask),
                choices=ch, answer=k, why="가 = %d × □, 나 = %d × □라 하면 (%d × □ + %d) : (%d × □) = %d : %d에서 □ = %d. 가 = %d, 나 = %d" % (a, b, a, m, b, c, d, kk, A, B),
                topic="비가 바뀌는 문제", level="상")


def s13(r):
    while True:
        a, b = r.randint(2, 9), r.randint(1, 9); W = r.randint(100, 900)
        if a > b and gcd(a, b) == 1 and (W * b) % a == 0 and W % 10 == 0:   # 밀가루가 설탕보다 많게(2 : 9 같은 반죽은 없다)
            break
    ans = W * b // a
    return dict(type="short", prompt="밀가루와 설탕을 %s 섞어 빵 반죽을 만들려고 합니다. 밀가루를 %d g 넣는다면 설탕은 몇 g 넣어야 하는지 구하시오." % (jo("%d : %d" % (a, b), "으로", "로"), W),
                answer=str(ans), accept=["%d g" % ans, "%dg" % ans], unit="g", why="%d : %d = %d : □ → %d × □ = %d × %d, □ = %d" % (a, b, W, a, b, W, ans), topic="비례식의 활용", level="중")


def s14(r):
    while True:
        kind = r.choice(["df", "ff"])
        if kind == "df":
            p = F(r.randint(1, 9), 10); q = F(r.randint(1, 4), r.choice([2, 3, 4, 5])); sp, sq = dec(p), mx(q)
        else:
            p = F(r.randint(1, 4), r.choice([2, 3, 4, 5])); q = F(r.randint(1, 4), r.choice([2, 3, 5, 6])); sp, sq = mx(p), mx(q)
        if p == q or p >= 1 or q >= 1:
            continue
        t = simp(p, q)
        N = r.choice(range(1000, 30001, 100))
        if N % (t[0] + t[1]) == 0 and max(t) <= 12:
            break
    A = N * t[0] // (t[0] + t[1]); B = N - A
    prompt = "용돈 %d원을 형과 동생이 %s : %s 나누어 가지려고 합니다. 형은 동생보다 몇 원을 더 많이(또는 적게) 가지는지 구하시오." % (N, sp, jo(sq, "으로", "로"))
    big = "더 많이" if A > B else "더 적게"
    model = "%s : %s 간단한 자연수의 비로 나타내면 %d : %d입니다. 형은 %d × [[%d/%d]] = %d (원), 동생은 %d × [[%d/%d]] = %d (원)이므로 형은 동생보다 %d원 %s 가집니다." % (
        sp, jo(sq, "을", "를"), t[0], t[1], N, t[0], t[0] + t[1], A, N, t[1], t[0] + t[1], B, abs(A - B), big)
    return ess(prompt, "%d원 %s" % (abs(A - B), big), model, [("가장 간단한 자연수의 비 %d : %d" % t, 3), ("형 %d원, 동생 %d원" % (A, B), 3), ("차 %d원 (%s)" % (abs(A - B), big), 2)],
               h=46, topic="비례배분", level="중상")


def s15(r):
    from math import lcm
    while True:
        a, b = r.randint(12, 48), r.randint(12, 48); m = r.randint(2, 15)
        if a != b and (a * m) % b == 0 and lcm(a, b) // a >= 2:
            break
    n2 = a * m // b
    L = lcm(a, b); turns = L // a
    head = "서로 맞물려 돌아가는 두 톱니바퀴 가와 나가 있습니다. 가의 톱니는 %d개, 나의 톱니는 %d개입니다. 다음 물음에 답하시오." % (a, b)
    p1 = "가가 %d바퀴 도는 동안 나는 몇 바퀴 도는지 구하시오." % m
    p2 = "처음에 맞물린 두 톱니가 다시 처음으로 같은 자리에서 맞물리려면 가는 적어도 몇 바퀴 돌아야 하는지 구하시오."
    model = ("(1) 맞물린 톱니 수는 같으므로 (가의 톱니 수) × (가의 회전 수) = (나의 톱니 수) × (나의 회전 수). %d × %d = %d × □, □ = %d (바퀴). "
             "(2) 맞물린 톱니 수가 %d과 %d의 공배수일 때 다시 만나므로 가장 작은 공배수 %d개가 맞물려야 한다. %d ÷ %d = %d (바퀴)."
             % (a, m, b, n2, a, b, L, L, a, turns))
    model = model.replace("%d과 %d" % (a, b), "%s %d" % (jo(str(a), "과", "와"), b))
    return ess2(head, p1, p2, "(1) %d바퀴 (2) %d바퀴" % (n2, turns), model,
                [("(1) 회전 수의 비와 톱니 수의 관계로 식 %d × %d = %d × □" % (a, m, b), 3), ("(1) %d바퀴" % n2, 2),
                 ("(2) 맞물린 톱니 수가 %d (최소공배수)" % L, 3), ("(2) %d바퀴" % turns, 2)], h=58, topic="톱니바퀴와 비례식", level="상")


def s16(r):
    while True:
        A = r.choice(range(100000, 1000001, 50000)); B = r.choice(range(100000, 1000001, 50000))
        fee = r.choice(range(10000, 100001, 10000)); P = r.choice(range(100000, 1000001, 10000))
        t = simp(A, B)
        rest = P - fee
        if A != B and rest > 0 and rest % ((t[0] + t[1]) * 1000) == 0 and max(t) <= 12 and t[0] != t[1]:
            break
    ga = rest * t[0] // (t[0] + t[1]); na0 = rest - ga; na = na0 + fee
    head = ("가는 %d원, 나는 %d원을 내어 함께 가게를 차렸습니다. 한 달 동안 얻은 이익 %d원 중에서 가게를 운영한 나가 수고비로 %d원을 먼저 받고, 나머지는 낸 돈의 비로 나누어 가지기로 했습니다. 다음 물음에 답하시오."
            % (A, B, P, fee))
    p1 = "가와 나가 낸 돈의 비를 가장 간단한 자연수의 비로 나타내시오."
    p2 = "가와 나가 받는 돈은 각각 얼마인지 구하시오."
    model = ("(1) %d : %d = %d : %d. (2) 나머지 이익은 %d − %d = %d (원). 가는 %d × [[%d/%d]] = %d (원), 나는 %d × [[%d/%d]] = %d (원)에 수고비 %d원을 더해 %d (원)."
             % (A, B, t[0], t[1], P, fee, rest, rest, t[0], t[0] + t[1], ga, rest, t[1], t[0] + t[1], na0, fee, na))
    assert ga + na == P
    return ess2(head, p1, p2, "(1) %d : %d (2) 가 %d원, 나 %d원" % (t[0], t[1], ga, na), model,
                [("(1) %d : %d" % t, 3), ("(2) 나머지 이익 %d원" % rest, 3), ("(2) 가 %d원" % ga, 4), ("(2) 나 %d원 (수고비 포함)" % na, 4)], h=72, topic="비례배분의 활용(이익 나누기)", level="최상")


# ---- 정답 번호 쏠림 막기 (2라운드 교차 검토에서 넣음; common.py 는 그대로) ----
# ① 수 보기: 오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 정답이 ①~⑤ 어디에나 놓일 수 있게 한다(앞의 실수 유형 오답이 먼저 쓰인다).
# ② 문항을 다시 뽑아(같은 r) 단원 전체에서 ①~⑤ 가 고르게 나오게 한다.
_mc_common = mc


def mc(r, ans, wrong, **kw):
    wrong = list(wrong)
    if isinstance(ans, int) and not isinstance(ans, bool) and not kw.get("keep_order"):   # 분수·소수 답에는 보태지 않는다(47/78 같은 어색한 보기가 생김)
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
