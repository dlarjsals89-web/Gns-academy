#!/usr/bin/env python3
"""초6-03 넓이와 부피(직육면체의 겉넓이와 부피) — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 5)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from e56_util import *

META = dict(unit="e56-vol", tag="초6-03", title="넓이와 부피", grade="초6")


def box_svg(a, b, c, la, lb, lc):
    """가로 a(오른쪽), 세로 b(안쪽 비스듬히), 높이 c 직육면체 겨냥도 — 길이 비율은 수치에 맞춤, 보이지 않는 모서리는 점선"""
    m = max(a, b * 0.6, c)
    s = 110.0 / m
    W, Dp, H = a * s, b * s * 0.45, c * s
    ox, oy = 30, 14 + Dp * 0.8 + H
    dx, dy = Dp, -Dp * 0.8
    A = (ox, oy); B = (ox + W, oy); C = (ox + W, oy - H); Dd = (ox, oy - H)
    E = (ox + dx, oy + dy); Fp = (ox + W + dx, oy + dy); G = (ox + W + dx, oy - H + dy); Hh = (ox + dx, oy - H + dy)
    body = "".join(ln(*p, *q) for p, q in [(A, B), (B, C), (C, Dd), (Dd, A), (B, Fp), (Fp, G), (C, G), (Dd, Hh), (Hh, G)])
    body += "".join(ln(*p, *q, dash=True) for p, q in [(A, E), (E, Fp), (E, Hh)])
    body += txt(ox + W / 2, oy + 14, la) + txt(ox + W + dx / 2 + 6, oy + dy / 2 + 12, lb, "start") + txt(ox + W + dx + 5, oy - H / 2 + dy + 4, lc, "start")
    return svg(int(ox + W + dx + 45), int(oy + 20), body)


def dims(r, lo=2, hi=12):
    while True:
        a, b, c = r.randint(lo, hi), r.randint(lo, hi), r.randint(lo, hi)
        if len({a, b, c}) == 3:
            return a, b, c


def q1(r):
    a, b, c = dims(r)
    ans = a * b * c
    ch, k = mc(r, ans, [a + b + c, 2 * (a * b + b * c + c * a), a * b + b * c + c * a, a * b * 2 + c, ans + a * b], lo=0)
    return dict(type="mc", prompt="가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체의 부피는 몇 cm^3입니까?" % (a, b, c), choices=ch, answer=k,
                why="%d × %d × %d = %d (cm^3)" % (a, b, c, ans), topic="직육면체의 부피", level="하")


def q2(r):
    a, b, c = dims(r, 3, 12)
    ans = 2 * (a * b + b * c + c * a)
    ch, k = mc(r, ans, [a * b + b * c + c * a, a * b * c, 6 * a * b if 6 * a * b != ans else ans + 2, 2 * a * b + 4 * b * c, ans + 2 * a * b], lo=0)
    return dict(type="mc", prompt="다음 직육면체의 겉넓이는 몇 cm^2입니까?", figure=box_svg(a, b, c, "%d cm" % a, "%d cm" % b, "%d cm" % c), choices=ch, answer=k,
                why="(%d × %d + %d × %d + %d × %d) × 2 = %d (cm^2)" % (a, b, b, c, c, a, ans), topic="직육면체의 겉넓이", level="하")


def q3(r):
    e = r.randint(3, 15)
    kind = r.choice(["부피", "겉넓이"])
    if kind == "부피":
        ans = e ** 3; wrong = [6 * e * e, e * e, e * 3, 4 * e * e, e * e * 2]
        unit = "cm^3"
    else:
        ans = 6 * e * e; wrong = [e ** 3, e * e, 4 * e * e, 12 * e, 6 * e]
        unit = "cm^2"
    ch, k = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="한 모서리의 길이가 %d cm인 정육면체의 %s 몇 %s입니까?" % (e, jo(kind, "은", "는"), unit), choices=ch, answer=k,
                why=("%d × %d × %d = %d" % (e, e, e, ans)) if kind == "부피" else ("%d × %d × 6 = %d" % (e, e, ans)), topic="정육면체의 부피와 겉넓이", level="하")


def q4(r):
    while True:
        a = F(r.randint(5, 40), 10); b = F(r.randint(5, 40), 10); c = F(r.randint(5, 40), 10)
        cm = r.sample([0, 1, 2], r.choice([1, 2]))
        v = a * b * c
        if is_fin(v, 2) and len({a, b, c}) == 3 and len(dec(v)) <= 5:
            break
    shown = []
    for i, x in enumerate((a, b, c)):
        shown.append("%s cm" % dec(x * 100) if i in cm else "%s m" % dec(x))
    ans = v
    assert a * 100 * b * 100 * c * 100 == v * 1000000
    ch, k = mc(r, ans, [v * 10, v * 100, v / 10, v * 1000, v * 1000000], fmt=dec, lo=0)
    return dict(type="mc", prompt="가로 %s, 세로 %s, 높이 %s인 직육면체의 부피는 몇 m^3입니까?" % tuple(shown), choices=ch, answer=k,
                why="단위를 m로 맞추면 %s × %s × %s = %s (m^3)" % (dec(a), dec(b), dec(c), dec(v)), topic="부피의 단위(m^3)", level="하")


def q5(r):
    kind = r.choice(["부피", "겉넓이"])
    a, b, h = dims(r, 3, 12)
    if kind == "부피":
        V = a * b * h
        ans = V // (a * b); assert ans * a * b == V
        prompt = "부피가 %d cm^3이고 가로가 %d cm, 세로가 %d cm인 직육면체의 높이는 몇 cm입니까?" % (V, a, b)
        wrong = [V // a if V % a == 0 else h + 1, V // (a + b) if V % (a + b) == 0 else h + 2, h * 2, h - 1]
        why = "%d ÷ (%d × %d) = %d (cm)" % (V, a, b, h)
    else:
        S = 2 * (a * b + b * h + h * a)
        ans = (S // 2 - a * b) // (a + b)
        assert ans == h
        prompt = "겉넓이가 %d cm^2이고 가로가 %d cm, 세로가 %d cm인 직육면체의 높이는 몇 cm입니까?" % (S, a, b)
        wrong = [(S - a * b) // (2 * (a + b)), (S // 2 - a * b) // a if (S // 2 - a * b) % a == 0 else h + 1, h * 2, h + 2, h - 1]
        why = "옆면의 넓이의 합 = %d − %d × %d × 2 = %d, 옆면의 둘레 (%d + %d) × 2 = %d이므로 높이는 %d ÷ %d = %d (cm)" % (S, a, b, S - 2 * a * b, a, b, 2 * (a + b), S - 2 * a * b, 2 * (a + b), h)
    ch, k = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=k, why=why, topic="부피·겉넓이로 모서리 길이 구하기", level="중")


def q6(r):
    e = r.choice([2, 3, 4, 5])
    a, b, c = [e * r.randint(2, 6) for _ in range(3)]
    ans = (a // e) * (b // e) * (c // e)
    brute = sum(1 for x in range(0, a, e) for y in range(0, b, e) for z in range(0, c, e))
    assert brute == ans
    ch, k = mc(r, ans, [a * b * c, a * b * c // e, a * b * c // (e * e), ans * e, ans + (a // e) * (b // e)], lo=0)
    return dict(type="mc", prompt="안치수가 가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체 모양의 상자에 한 모서리의 길이가 %d cm인 정육면체 모양의 블록을 빈틈없이 가득 채우려고 합니다. 블록은 모두 몇 개 필요합니까?" % (a, b, c, e),
                choices=ch, answer=k, why="가로 %d개, 세로 %d개, 높이 %d층 → %d × %d × %d = %d (개)" % (a // e, b // e, c // e, a // e, b // e, c // e, ans), topic="쌓기나무와 부피", level="중")


def q7(r):
    e = r.randint(3, 15)
    S = 6 * e * e; V = e ** 3
    if r.random() < .5:
        ans = V
        ch, k = mc(r, ans, [S, e * e, S // 4 * e if S % 4 == 0 else ans + e, ans - e * e, 4 * e * e * e // 3 if (4 * e ** 3) % 3 == 0 else ans + 2 * e], lo=0)
        prompt = "겉넓이가 %d cm^2인 정육면체의 부피는 몇 cm^3입니까?" % S
        why = "한 면의 넓이 %d ÷ 6 = %d = %d × %d이므로 한 모서리는 %d cm, 부피는 %d (cm^3)" % (S, e * e, e, e, e, V)
    else:
        ans = S
        ch, k = mc(r, ans, [V, e * e, 4 * e * e, 12 * e, ans + 6 * e], lo=0)
        prompt = "부피가 %d cm^3인 정육면체의 겉넓이는 몇 cm^2입니까?" % V
        why = "%d = %d × %d × %d이므로 한 모서리는 %d cm, 겉넓이는 %d × %d × 6 = %d (cm^2)" % (V, e, e, e, e, e, e, S)
    return dict(type="mc", prompt=prompt, choices=ch, answer=k, why=why, topic="정육면체의 겉넓이와 부피", level="중")


def q8(r):
    while True:
        fa, fb, fc = r.choice([2, 3, 4]), r.choice([2, 3, 5]), r.choice([F(1, 2), F(1, 3), F(1, 4), 2])
        if fa != fb:
            break
    ans = F(fa) * fb * fc
    names = {F(1, 2): "[[1/2]]", F(1, 3): "[[1/3]]", F(1, 4): "[[1/4]]", 2: "2배"}
    tc = "2배로" if fc == 2 else "%s배로" % names[fc]
    ch, k = mc(r, ans, [F(fa + fb) + fc, F(fa) * fb, F(fa) * fb / fc if fc != 2 else ans + 1, ans * 2, ans / 2], fmt=mx, lo=0)
    return dict(type="mc", prompt="어떤 직육면체의 가로를 %d배, 세로를 %d배로 늘이고 높이를 %s 바꾸었습니다. 새로 만든 직육면체의 부피는 처음 부피의 몇 배입니까?" % (fa, fb, tc),
                choices=ch, answer=k, why="부피는 (가로) × (세로) × (높이)이므로 %d × %d × %s = %s (배)" % (fa, fb, plain(fc), mxp(ans)), topic="부피의 변화", level="중")


def q9(r):
    a, b, c = dims(r, 2, 10)
    ab, bc, ca = a * b, b * c, c * a
    V = a * b * c
    assert isqrt(ab * bc * ca) ** 2 == ab * bc * ca and isqrt(ab * bc * ca) == V
    sols = [(x, y, z) for x in range(1, 11) for y in range(1, 11) for z in range(1, 11) if x * y == ab and y * z == bc and z * x == ca]
    assert sols == [(a, b, c)]
    ch, k = mc(r, V, [ab + bc + ca, 2 * (ab + bc + ca), ab * bc // a if (ab * bc) % a == 0 and ab * bc // a != V else V + ab, V * 2, V - ab], lo=0)
    return dict(type="mc", prompt="직육면체에서 서로 만나는 세 면의 넓이가 각각 %d cm^2, %d cm^2, %d cm^2입니다. 이 직육면체의 부피는 몇 cm^3입니까? (단, 모서리의 길이는 모두 자연수입니다.)" % (ab, bc, ca),
                choices=ch, answer=k, why="가로 × 세로 = %d, 세로 × 높이 = %d, 높이 × 가로 = %d인 자연수는 %d, %d, %d이므로 부피는 %d (cm^3)" % (ab, bc, ca, a, b, c, V),
                topic="세 면의 넓이로 부피 구하기", level="상")


def q10(r):
    while True:
        a, b, c = dims(r, 6, 15)
        p, q, s = r.randint(1, a - 2), r.randint(1, b - 2), r.randint(1, c - 2)
        if len({p, q, s}) >= 2:
            break
    S0 = 2 * (a * b + b * c + c * a)
    ans = S0
    cut = p * q + q * s + s * p
    ch, k = mc(r, ans, [S0 - cut, S0 - 2 * cut, S0 + cut, a * b * c - p * q * s, S0 - p * q], lo=0)
    return dict(type="mc", prompt="가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체의 한 꼭짓점 부분에서 가로 %d cm, 세로 %d cm, 높이 %d cm인 작은 직육면체를 잘라 냈습니다. 남은 입체도형의 겉넓이는 몇 cm^2입니까?" % (a, b, c, p, q, s),
                choices=ch, answer=k, why="잘라 낸 자리에 새로 생긴 세 면이 없어진 세 면과 넓이가 같으므로 겉넓이는 처음과 같다: (%d × %d + %d × %d + %d × %d) × 2 = %d (cm^2)" % (a, b, b, c, c, a, ans),
                topic="잘라 낸 입체의 겉넓이", level="상")


def q11(r):
    a, b, c = r.randint(3, 7), r.randint(3, 7), r.randint(3, 7)
    kind = r.choice(["한 면도", "두 면만", "세 면"])
    cnt = {0: 0, 1: 0, 2: 0, 3: 0}
    for x in range(a):
        for y in range(b):
            for z in range(c):
                f = (x in (0, a - 1)) + (y in (0, b - 1)) + (z in (0, c - 1))
                cnt[f] += 1
    key = {"한 면도": 0, "두 면만": 2, "세 면": 3}[kind]
    ans = cnt[key]
    if key == 0:
        assert ans == (a - 2) * (b - 2) * (c - 2)
    if key == 2:
        assert ans == 4 * ((a - 2) + (b - 2) + (c - 2))
    wrong = [cnt[k2] for k2 in cnt if k2 != key and cnt[k2] != ans] + [a * b * c - ans, (a - 1) * (b - 1) * (c - 1), 4 * (a + b + c)]
    ch, k = mc(r, ans, wrong, lo=-1)
    txtk = {"한 면도": "한 면도 색칠되지 않은", "두 면만": "두 면만 색칠된", "세 면": "세 면이 색칠된"}[kind]
    return dict(type="mc", prompt="한 모서리의 길이가 1 cm인 쌓기나무를 빈틈없이 쌓아 가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체를 만든 뒤 겉면(밑면 포함)을 모두 색칠했습니다. %s 쌓기나무는 몇 개입니까?" % (a, b, c, txtk),
                choices=ch, answer=k, why={0: "안쪽 (%d − 2) × (%d − 2) × (%d − 2) = %d (개)" % (a, b, c, ans), 2: "꼭짓점을 뺀 모서리 위: 4 × (%d + %d + %d) = %d (개)" % (a - 2, b - 2, c - 2, ans), 3: "꼭짓점 위의 8개"}[key],
                topic="색칠한 쌓기나무의 개수", level="상")


def q12(r):
    while True:
        a, b, c = r.sample([2, 3, 4, 5, 6, 8, 9, 10, 12], 3)
        L = a * b * c // gcd(a, b) // gcd(a * b // gcd(a, b), c) if False else None
        from math import lcm
        L = lcm(a, b, c)
        if L <= 60:
            break
    ans = (L // a) * (L // b) * (L // c)
    assert ans * a * b * c == L ** 3
    ch, k = mc(r, ans, [L ** 3, L, (L // a) + (L // b) + (L // c), ans * 2, ans // 2 if ans % 2 == 0 else ans + 1], lo=0)
    return dict(type="mc", prompt="가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체 모양의 나무토막을 같은 방향으로 빈틈없이 쌓아서 가장 작은 정육면체를 만들려고 합니다. 나무토막은 몇 개 필요합니까?" % (a, b, c),
                choices=ch, answer=k, why="정육면체의 한 모서리는 %d, %d, %d의 최소공배수 %d cm. (%d ÷ %d) × (%d ÷ %d) × (%d ÷ %d) = %d (개)" % (a, b, c, L, L, a, L, b, L, c, ans),
                topic="쌓아서 정육면체 만들기", level="상")


def s13(r):
    if r.random() < .5:
        e = r.randint(2, 15)
        L = 12 * e
        ans = 6 * e * e
        return dict(type="short", prompt="모든 모서리의 길이의 합이 %d cm인 정육면체의 겉넓이는 몇 cm^2인지 구하시오." % L, answer=str(ans), accept=["%d cm^2" % ans, "%dcm^2" % ans, "%d㎠" % ans], unit="cm^2",
                    why="정육면체의 모서리는 12개이므로 한 모서리는 %d ÷ 12 = %d (cm), 겉넓이는 %d × %d × 6 = %d (cm^2)" % (L, e, e, e, ans), topic="정육면체의 겉넓이", level="중")
    a, b, c = dims(r, 2, 15)
    L = 4 * (a + b + c)
    ans = a * b * c
    return dict(type="short", prompt="가로가 %d cm, 세로가 %d cm이고, 모든 모서리의 길이의 합이 %d cm인 직육면체의 부피는 몇 cm^3인지 구하시오." % (a, b, L), answer=str(ans), accept=["%d cm^3" % ans, "%dcm^3" % ans, "%d㎤" % ans], unit="cm^3",
                why="가로, 세로, 높이가 4개씩이므로 높이는 %d ÷ 4 − %d − %d = %d (cm), 부피는 %d × %d × %d = %d (cm^3)" % (L, a, b, c, a, b, c, ans), topic="직육면체의 부피", level="중")


def s14(r):
    a, b, c = dims(r, 4, 20)
    ans = a * b + 2 * (a * c + b * c)
    prompt = "가로 %d cm, 세로 %d cm, 높이 %d cm인 뚜껑이 없는 직육면체 모양의 상자가 있습니다. 이 상자의 바깥쪽 겉면에 빈틈없이 종이를 붙이려면 종이는 몇 cm^2가 필요합니까? (단, 상자의 두께는 생각하지 않습니다.)" % (a, b, c)
    model = "뚜껑이 없으므로 밑면은 1개만 있다. 밑면의 넓이는 %d × %d = %d (cm^2), 옆면의 넓이의 합은 (%d + %d) × 2 × %d = %d (cm^2)이므로 %d + %d = %d (cm^2)." % (
        a, b, a * b, a, b, c, 2 * (a + b) * c, a * b, 2 * (a + b) * c, ans)
    return ess(prompt, "%d cm^2" % ans, model, [("밑면의 넓이 %d cm^2 (밑면 1개)" % (a * b), 2), ("옆면의 넓이의 합 %d cm^2" % (2 * (a + b) * c), 4), ("필요한 종이 %d cm^2" % ans, 2)],
               h=46, topic="뚜껑 없는 상자의 겉넓이", level="중상")


def s15(r):
    while True:
        a, b = r.randint(10, 30), r.randint(10, 30)
        h1 = r.randint(5, 15); rise = r.randint(1, 4)
        V = a * b * rise
        a2, b2 = r.randint(8, 25), r.randint(8, 25)
        h0 = r.randint(4, 12)
        up = F(V, a2 * b2)
        if (a2, b2) != (a, b) and is_fin(up, 1) and up < 6 and up.denominator > 1:
            break
    head = ("안치수가 가로 %d cm, 세로 %d cm인 직육면체 모양의 수조에 물이 %d cm 높이만큼 들어 있습니다. 이 수조에 돌을 완전히 잠기게 넣었더니 물의 높이가 %d cm가 되었습니다. 다음 물음에 답하시오."
            % (a, b, h1, h1 + rise))
    p1 = "돌의 부피는 몇 cm^3인지 구하시오."
    p2 = "이 돌을 꺼내어 안치수가 가로 %d cm, 세로 %d cm인 다른 수조(물 높이 %d cm)에 완전히 잠기게 넣으면 물의 높이는 몇 cm가 되는지 구하시오. (단, 물은 넘치지 않습니다.)" % (a2, b2, h0)
    model = "(1) 늘어난 물의 부피가 돌의 부피: %d × %d × %d = %d (cm^3). (2) 늘어나는 물의 높이는 %d ÷ (%d × %d) = %s (cm)이므로 %d + %s = %s (cm)." % (
        a, b, rise, V, V, a2, b2, dec(up), h0, dec(up), dec(h0 + up))
    return ess2(head, p1, p2, "(1) %d cm^3 (2) %s cm" % (V, dec(h0 + up)), model,
                [("(1) 늘어난 물의 높이 %d cm로 부피를 구하는 식" % rise, 2), ("(1) 돌의 부피 %d cm^3" % V, 2),
                 ("(2) 늘어나는 물의 높이 %s cm" % dec(up), 4), ("(2) 물의 높이 %s cm" % dec(h0 + up), 2)], h=58, topic="물에 잠긴 물체의 부피", level="상")


def s16(r):
    while True:
        g = r.randint(2, 6)
        x, y, z = r.randint(1, 5), r.randint(1, 5), r.randint(1, 5)
        if gcd(gcd(x, y), z) == 1 and len({x, y, z}) >= 2:
            break
    a, b, c = g * x, g * y, g * z
    assert gcd(gcd(a, b), c) == g
    n = x * y * z
    S0 = 2 * (a * b + b * c + c * a)
    S1 = n * 6 * g * g
    inc = S1 - S0
    head = "가로 %d cm, 세로 %d cm, 높이 %d cm인 직육면체 모양의 나무토막을 잘라서 크기가 같은 정육면체 여러 개로 남김없이 나누려고 합니다. 정육면체를 가장 크게 만들 때, 다음 물음에 답하시오." % (a, b, c)
    p1 = "정육면체의 한 모서리의 길이와 정육면체의 개수를 구하시오."
    p2 = "잘라 만든 정육면체들의 겉넓이의 합은 처음 나무토막의 겉넓이보다 몇 cm^2 늘어나는지 구하시오."
    model = ("(1) 한 모서리는 %d, %d, %d의 최대공약수인 %d cm이고, 개수는 (%d ÷ %d) × (%d ÷ %d) × (%d ÷ %d) = %d (개). "
             "(2) 처음 겉넓이는 (%d × %d + %d × %d + %d × %d) × 2 = %d (cm^2), 정육면체들의 겉넓이의 합은 %d × %d × 6 × %d = %d (cm^2)이므로 %d − %d = %d (cm^2) 늘어난다."
             % (a, b, c, g, a, g, b, g, c, g, n, a, b, b, c, c, a, S0, g, g, n, S1, S1, S0, inc))
    return ess2(head, p1, p2, "(1) %d cm, %d개 (2) %d cm^2" % (g, n, inc), model,
                [("(1) 한 모서리 %d cm (최대공약수)" % g, 3), ("(1) 정육면체 %d개" % n, 3), ("(2) 처음 겉넓이 %d cm^2" % S0, 3),
                 ("(2) 정육면체들의 겉넓이의 합 %d cm^2" % S1, 3), ("(2) 늘어난 넓이 %d cm^2" % inc, 2)], h=72, topic="잘라 만든 정육면체의 겉넓이", level="최상")


# ---- 정답 번호 쏠림 막기 (2라운드 교차 검토에서 넣음; common.py 는 그대로) ----
# ① 수 보기: 오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 정답이 ①~⑤ 어디에나 놓일 수 있게 한다(앞의 실수 유형 오답이 먼저 쓰인다).
# ② 문항을 다시 뽑아(같은 r) 단원 전체에서 ①~⑤ 가 고르게 나오게 한다.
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
