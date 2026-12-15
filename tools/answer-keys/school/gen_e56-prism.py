#!/usr/bin/env python3
"""초6-06 각기둥과 각뿔 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 5)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from e56_util import *

META = dict(unit="e56-prism", tag="초6-06", title="각기둥과 각뿔", grade="초6")

POLY = {3: "삼각", 4: "사각", 5: "오각", 6: "육각", 7: "칠각", 8: "팔각", 9: "구각", 10: "십각", 11: "십일각", 12: "십이각", 13: "십삼각", 14: "십사각", 15: "십오각", 16: "십육각", 17: "십칠각", 18: "십팔각", 19: "십구각", 20: "이십각"}


def prism(n):
    return dict(면=n + 2, 모서리=3 * n, 꼭짓점=2 * n)


def pyramid(n):
    return dict(면=n + 1, 모서리=2 * n, 꼭짓점=n + 1)


def brute_prism(n):
    """꼭짓점·모서리·면을 직접 만들어 세어 본다(검산)"""
    V = [(i, 0) for i in range(n)] + [(i, 1) for i in range(n)]
    E = {frozenset({(i, z), ((i + 1) % n, z)}) for i in range(n) for z in (0, 1)} | {frozenset({(i, 0), (i, 1)}) for i in range(n)}
    Fc = 2 + n
    return dict(면=Fc, 모서리=len(E), 꼭짓점=len(V))


def brute_pyr(n):
    V = [i for i in range(n)] + ["T"]
    E = {frozenset({i, (i + 1) % n}) for i in range(n)} | {frozenset({i, "T"}) for i in range(n)}
    return dict(면=1 + n, 모서리=len(E), 꼭짓점=len(V))


for _n in range(3, 21):
    assert prism(_n) == brute_prism(_n) and pyramid(_n) == brute_pyr(_n)


def leg_min(n, a):
    """밑면이 한 변 a 인 정n각형인 각뿔이 실제로 만들어지려면 옆면의 모서리가 밑면의 중심~꼭짓점 거리보다 길어야 한다 → 가능한 가장 짧은 자연수 길이"""
    import math
    R = a / (2 * math.sin(math.pi / n))
    return max(a + 1, int(math.floor(R)) + 2)


def q1(r):
    n = r.randint(3, 12); what = r.choice(["면", "모서리", "꼭짓점"])
    ans = prism(n)[what]
    ch, k = mc(r, ans, [v for kk, v in prism(n).items() if kk != what] + list(pyramid(n).values()) + [ans + 1, ans - 1], lo=0)
    return dict(type="mc", prompt="%s기둥의 %s의 수는?" % (POLY[n], what), choices=ch, answer=k,
                why="%s기둥: 면 %d개, 모서리 %d개, 꼭짓점 %d개" % (POLY[n], n + 2, 3 * n, 2 * n), topic="각기둥의 구성 요소", level="하")


def q2(r):
    n = r.randint(3, 12); what = r.choice(["면", "모서리", "꼭짓점"])
    ans = pyramid(n)[what]
    ch, k = mc(r, ans, [v for kk, v in pyramid(n).items() if kk != what] + list(prism(n).values()) + [ans + 1, ans - 1], lo=0)
    return dict(type="mc", prompt="%s뿔의 %s의 수는?" % (POLY[n], what), choices=ch, answer=k,
                why="%s뿔: 면 %d개, 모서리 %d개, 꼭짓점 %d개" % (POLY[n], n + 1, 2 * n, n + 1), topic="각뿔의 구성 요소", level="하")


T3 = ["각기둥의 두 밑면은 평행하고 합동입니다.", "각기둥의 옆면은 모두 직사각형입니다.", "각뿔의 옆면은 모두 삼각형입니다.", "각뿔의 밑면은 1개입니다.",
      "각기둥의 두 밑면 사이의 거리가 높이입니다.", "각기둥의 밑면은 2개입니다.", "각기둥의 이름은 밑면의 모양으로 정합니다.",
      "각뿔의 이름은 밑면의 모양으로 정합니다."]
F3 = ["각기둥의 옆면은 모두 삼각형입니다.", "각뿔의 밑면은 2개입니다.", "각기둥의 두 밑면은 서로 수직입니다.", "각뿔의 옆면은 모두 직사각형입니다.",
      "각기둥의 이름은 옆면의 모양으로 정합니다.", "각기둥의 밑면은 1개입니다.", "각뿔의 꼭짓점의 수는 밑면의 변의 수와 같습니다."]


def q3(r):
    bad = r.choice(F3)
    goods = r.sample(T3, 4)
    ch, k = smc(r, bad, goods)
    return dict(type="mc", prompt="각기둥과 각뿔에 대한 설명으로 옳지 않은 것은?", choices=ch, answer=k, why="옳지 않은 것: " + bad, topic="각기둥과 각뿔의 성질", level="하")


def q4(r):
    n = r.randint(3, 15)
    kind = r.choice(["기둥", "뿔"])
    if kind == "기둥":
        E = 3 * n; what = r.choice(["면", "꼭짓점"]); ans = prism(n)[what]
        wrong = [pyramid(n)[what], E // 3 + 1, E - 2, prism(n)["면" if what == "꼭짓점" else "꼭짓점"], ans + 2]
        why = "모서리 3 × □ = %d → □ = %d, %s기둥의 %s %d개" % (E, n, POLY[n], what, ans)
    else:
        E = 2 * n; what = r.choice(["면", "꼭짓점"]); ans = pyramid(n)[what]
        wrong = [prism(n)[what], n, E - 1, ans + 2, ans - 2]
        why = "모서리 2 × □ = %d → □ = %d, %s뿔의 %s %d개" % (E, n, POLY[n], what, ans)
    ch, k = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="모서리가 %d개인 각%s의 %s 몇 개입니까?" % (E, kind, jo(what, "은", "는")), choices=ch, answer=k, why=why, topic="구성 요소 사이의 관계", level="하")


def q5(r):
    kind = r.choice(["기둥", "뿔"])
    n = r.randint(3, 15)
    S = 6 * n + 2 if kind == "기둥" else 4 * n + 2
    assert S == sum((prism(n) if kind == "기둥" else pyramid(n)).values())
    ans = "%s%s" % (POLY[n], kind)
    alt = [POLY[m] + kk for m in range(3, 16) for kk in ("기둥", "뿔") if sum((prism(m) if kk == "기둥" else pyramid(m)).values()) != S]
    wrong = [POLY[n] + ("뿔" if kind == "기둥" else "기둥")] + [POLY[m] + kind for m in (n - 1, n + 1, n + 2) if 3 <= m <= 20] + alt
    ch, k = smc(r, ans, wrong)
    return dict(type="mc", prompt="면, 모서리, 꼭짓점의 수를 모두 더하면 %d인 각%s의 이름은?" % (S, kind), choices=ch, answer=k,
                why="밑면의 변이 □개이면 합은 %s = %d → □ = %d" % ("(□ + 2) + 3 × □ + 2 × □ = 6 × □ + 2" if kind == "기둥" else "(□ + 1) + 2 × □ + (□ + 1) = 4 × □ + 2", S, n),
                topic="구성 요소의 수로 이름 찾기", level="중")


def q6(r):
    n = r.randint(3, 8); a = r.randint(2, 12); h = r.randint(3, 20)
    kind = r.choice(["모서리", "옆면"])
    if kind == "모서리":
        ans = 2 * n * a + n * h; prompt = "밑면이 한 변의 길이가 %d cm인 정%s형이고, 높이가 %d cm인 각기둥의 모든 모서리의 길이의 합은 몇 cm입니까?" % (a, POLY[n], h)
        wrong = [n * a + n * h, 2 * n * a + 2 * h, n * a + 2 * n * h, 2 * (a + h) * n, ans + a]
        why = "밑면의 모서리 %d × 2 = %d개, 옆면의 모서리 %d개: %d × %d + %d × %d = %d (cm)" % (n, 2 * n, n, a, 2 * n, h, n, ans)
    else:
        ans = n * a * h; prompt = "밑면이 한 변의 길이가 %d cm인 정%s형이고, 높이가 %d cm인 각기둥의 옆면의 넓이의 합은 몇 cm^2입니까?" % (a, POLY[n], h)
        wrong = [a * h, (n + 2) * a * h, n * a * h // 2 if (n * a * h) % 2 == 0 else ans + a, 2 * n * a * h, ans + a * h]
        why = "옆면은 가로 %d cm, 세로 %d cm인 직사각형 %d개: %d × %d × %d = %d (cm^2)" % (a, h, n, a, h, n, ans)
    ch, k = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt, choices=ch, answer=k, why=why, topic="각기둥의 모서리와 옆면", level="중")


def q7(r):
    n = r.randint(3, 10); a = r.randint(2, 12); b = r.randint(leg_min(n, a), leg_min(n, a) + 9)
    ans = n * a + n * b
    ch, k = mc(r, ans, [n * a + b, a + n * b, 2 * n * a + n * b, (n + 1) * (a + b), ans + a], lo=0)
    return dict(type="mc", prompt="밑면이 한 변의 길이가 %d cm인 정%s형이고, 옆면이 모두 합동인 이등변삼각형인 각뿔이 있습니다. 옆면의 모서리의 길이가 %d cm일 때, 이 각뿔의 모든 모서리의 길이의 합은 몇 cm입니까?" % (a, POLY[n], b),
                choices=ch, answer=k, why="밑면의 모서리 %d개, 옆면의 모서리 %d개: %d × %d + %d × %d = %d (cm)" % (n, n, a, n, b, n, ans), topic="각뿔의 모서리의 길이", level="중")


def q8(r):
    n = r.randint(3, 10)
    m = 2 * n - 1   # 각기둥 꼭짓점 2n = 각뿔 꼭짓점 m + 1
    assert prism(n)["꼭짓점"] == pyramid(m)["꼭짓점"]
    what = r.choice(["모서리", "면"])
    ans = pyramid(m)[what]
    ch, k = mc(r, ans, [prism(n)[what], pyramid(2 * n)[what], pyramid(n)[what], ans + 2, ans - 1], lo=0)
    return dict(type="mc", prompt="모서리가 %d개인 각기둥과 꼭짓점의 수가 같은 각뿔이 있습니다. 이 각뿔의 %s 몇 개입니까?" % (3 * n, jo(what, "은", "는")), choices=ch, answer=k,
                why="각기둥은 %s기둥(꼭짓점 %d개). 꼭짓점이 %d개인 각뿔은 %s뿔이므로 %s %d개" % (POLY[n], 2 * n, 2 * n, POLY.get(m, "%d각" % m), what, ans), topic="각기둥과 각뿔의 비교", level="중")


def net_svg(k, h):
    """직각삼각형(3k, 4k, 5k) 밑면, 높이 h인 삼각기둥의 전개도 — 옆면 3개를 가로로, 위·아래에 밑면 삼각형"""
    a, b, c = 3 * k, 4 * k, 5 * k
    tot = a + b + c
    s = min(240.0 / tot, 70.0 / (h + 2 * a * b / c * 0 + 2 * 3 * k))
    s = min(240.0 / tot, 120.0 / (h + 2 * 2.4 * k))
    W, H = tot * s, h * s
    ox, oy = 46, 2.4 * k * s + 8
    xs = [ox, ox + a * s, ox + (a + b) * s, ox + W]
    body = ln(ox, oy, ox + W, oy) + ln(ox, oy + H, ox + W, oy + H) + "".join(ln(x, oy, x, oy + H) for x in xs)
    # 가운데(5k = 빗변) 사각형 위·아래에 삼각형: 빗변 위에서 꼭짓점은 왼쪽에서 1.8k, 높이 2.4k
    x0 = xs[2]  # 세 번째 사각형이 빗변 c
    px = x0 + 1.8 * k * s if False else None
    # 빗변 사각형은 세 번째(가로 c) → 왼쪽 끝 xs[2]
    ax, ay = xs[2] + (c - 1.8 * k) * s, oy - 2.4 * k * s
    body += ln(xs[2], oy, ax, ay) + ln(ax, ay, xs[3], oy)
    bx, by = ax, oy + H + 2.4 * k * s
    body += ln(xs[2], oy + H, bx, by) + ln(bx, by, xs[3], oy + H)
    body += txt(ox + a * s / 2, oy + H / 2 + 4, "%d cm" % a) + txt(ox + (a + b / 2) * s, oy + H / 2 + 4, "%d cm" % b) + txt(ox + (a + b + c / 2) * s, oy + H / 2 + 4, "%d cm" % c)
    body += txt(ox - 4, oy + H / 2 + 4, "%d cm" % h, "end")
    return svg(int(ox + W + 10), int(by + 6), body)


def q9(r):
    k = r.choice([1, 2, 3]); h = r.randint(4, min(15, 7 * k))   # 가장 좁은 옆면에도 길이 글자가 들어가게
    a, b, c = 3 * k, 4 * k, 5 * k
    kind = r.choice(["모서리", "옆면"])
    if kind == "모서리":
        ans = 2 * (a + b + c) + 3 * h
        prompt = "다음은 밑면이 직각삼각형인 삼각기둥의 전개도입니다. 이 전개도로 만든 삼각기둥의 모든 모서리의 길이의 합은 몇 cm입니까?"
        wrong = [(a + b + c) + 3 * h, 2 * (a + b + c) + h, 2 * (a + b + c) + 2 * h, 3 * (a + b + c) + 3 * h, ans + h]
        why = "밑면의 모서리 (%d + %d + %d) × 2 = %d, 옆면의 모서리 %d × 3 = %d: %d (cm)" % (a, b, c, 2 * (a + b + c), h, 3 * h, ans)
    else:
        ans = (a + b + c) * h + a * b
        prompt = "다음은 밑면이 직각삼각형인 삼각기둥의 전개도입니다. 이 전개도의 넓이는 몇 cm^2입니까?"
        wrong = [(a + b + c) * h, (a + b + c) * h + a * b // 2, (a + b + c) * h + 2 * a * b, (a + b + c) * h + b * c, ans + h]
        why = "옆면 (%d + %d + %d) × %d = %d, 밑면 2개 %d × %d ÷ 2 × 2 = %d: %d (cm^2)" % (a, b, c, h, (a + b + c) * h, a, b, a * b, ans)
    ch, kk = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt=prompt + " (단, 밑면의 세 변의 길이는 %d cm, %d cm, %d cm입니다.)" % (a, b, c), figure=net_svg(k, h), choices=ch, answer=kk, why=why, topic="삼각기둥의 전개도", level="상")


def q10(r):
    while True:
        ns = [r.randint(3, 12) for _ in range(3)]
        cands = []
        n1, n2, n3 = ns
        st_t = [("%s기둥의 꼭짓점은 %d개입니다." % (POLY[n1], 2 * n1), True), ("%s기둥의 꼭짓점은 %d개입니다." % (POLY[n1], n1 + 2), n1 + 2 == 2 * n1)]
        st_u = [("%s뿔의 모서리는 %d개입니다." % (POLY[n2], 2 * n2), True), ("%s뿔의 모서리는 %d개입니다." % (POLY[n2], 3 * n2), False)]
        st_v = [("%s기둥과 %s뿔의 면의 수의 차는 1입니다." % (POLY[n3], POLY[n3]), True), ("%s기둥과 %s뿔의 꼭짓점의 수는 같습니다." % (POLY[n3], POLY[n3]), 2 * n3 == n3 + 1)]
        pick = [r.choice(st_t), r.choice(st_u), r.choice(st_v)]
        if any(p[1] for p in pick):
            break
    # 진위는 공식 함수로 다시 판정
    truth = [p[1] for p in pick]
    assert truth[0] == (("%d개" % prism(n1)["꼭짓점"]) in pick[0][0])
    assert truth[1] == (("%d개" % pyramid(n2)["모서리"]) in pick[1][0])
    if "차는 1" in pick[2][0]:
        assert truth[2] == (prism(n3)["면"] - pyramid(n3)["면"] == 1)
    else:
        assert truth[2] == (prism(n3)["꼭짓점"] == pyramid(n3)["꼭짓점"])
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
    others = [s for s in SETS if s != key]; r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="옳은 것만을 <보기>에서 있는 대로 고른 것은?", box={"title": "보기", "lines": ["ㄱ. " + pick[0][0], "ㄴ. " + pick[1][0], "ㄷ. " + pick[2][0]]},
                choices=opts, answer=str(opts.index(key) + 1), why="ㄱ: %s기둥 꼭짓점 %d개, ㄴ: %s뿔 모서리 %d개, ㄷ: %s기둥 면 %d개·꼭짓점 %d개, %s뿔 면 %d개·꼭짓점 %d개" % (
                    POLY[n1], 2 * n1, POLY[n2], 2 * n2, POLY[n3], n3 + 2, 2 * n3, POLY[n3], n3 + 1, n3 + 1), topic="각기둥과 각뿔의 구성 요소", level="상")


def q11(r):
    n = r.randint(3, 9); h = r.randint(3, 20); a = r.randint(2, 15)
    L = 2 * n * a + n * h
    ans = a
    assert (L - n * h) % (2 * n) == 0 and (L - n * h) // (2 * n) == a
    ch, k = mc(r, ans, [(L - h) // (2 * n) if (L - h) % (2 * n) == 0 else a + 1, (L - n * h) // n, (L - 2 * h) // (2 * n) if (L - 2 * h) % (2 * n) == 0 else a + 2, a - 1, a + 3], lo=0)
    return dict(type="mc", prompt="밑면이 정%s형인 각기둥의 높이가 %d cm이고, 모든 모서리의 길이의 합이 %d cm입니다. 밑면의 한 변의 길이는 몇 cm입니까?" % (POLY[n], h, L), choices=ch, answer=k,
                why="옆면의 모서리 %d × %d = %d, 밑면의 모서리 %d개의 합 %d − %d = %d이므로 %d ÷ %d = %d (cm)" % (h, n, n * h, 2 * n, L, n * h, L - n * h, L - n * h, 2 * n, a),
                topic="모서리의 길이의 합으로 변 구하기", level="상")


def q12(r):
    n = r.randint(3, 12); a = r.randint(2, 9); b = r.randint(leg_min(n, a), leg_min(n, a) + 7)
    L = n * (a + b)
    what = r.choice(["면", "꼭짓점", "모서리"])
    ans = pyramid(n)[what]
    cands = [m for m in range(3, 40) if m * (a + b) == L]
    assert cands == [n]
    ch, k = mc(r, ans, [prism(n)[what], n, L // a if L % a == 0 else ans + 3, ans + 1, ans - 1], lo=0)
    return dict(type="mc", prompt="밑면이 정다각형이고 옆면이 모두 합동인 이등변삼각형인 각뿔이 있습니다. 밑면의 한 변의 길이는 %d cm, 옆면의 모서리의 길이는 %d cm이고, 모든 모서리의 길이의 합이 %d cm일 때, 이 각뿔의 %s 몇 개입니까?" % (a, b, L, jo(what, "은", "는")),
                choices=ch, answer=k, why="밑면의 변이 □개이면 모서리 길이의 합은 (%d + %d) × □ = %d → □ = %d, %s뿔의 %s %d개" % (a, b, L, n, POLY[n], what, ans), topic="각뿔의 모서리와 구성 요소", level="상")


def s13(r):
    n = r.randint(3, 15)
    kind = r.choice(["기둥", "뿔"])
    if kind == "기둥":
        V = 2 * n; ans = 3 * n
        prompt = "꼭짓점이 %d개인 각기둥의 모서리는 몇 개인지 구하시오." % V
        why = "2 × □ = %d → □ = %d, 모서리 3 × %d = %d (개)" % (V, n, n, ans)
    else:
        V = n + 1; ans = 2 * n
        prompt = "꼭짓점이 %d개인 각뿔의 모서리는 몇 개인지 구하시오." % V
        why = "□ + 1 = %d → □ = %d, 모서리 2 × %d = %d (개)" % (V, n, n, ans)
    return dict(type="short", prompt=prompt, answer=str(ans), accept=["%d개" % ans], unit="개", why=why, topic="구성 요소 사이의 관계", level="중")


def s14(r):
    n = r.randint(3, 8); a = r.randint(2, 12); h = r.randint(3, 15)
    S = n * a * h
    L = 2 * n * a + n * h
    prompt = "밑면이 정%s형인 각기둥의 높이가 %d cm이고, 옆면의 넓이의 합이 %d cm^2입니다. 이 각기둥의 모든 모서리의 길이의 합은 몇 cm입니까?" % (POLY[n], h, S)
    model = "옆면은 합동인 직사각형 %d개이므로 한 옆면의 넓이는 %d ÷ %d = %d (cm^2), 밑면의 한 변은 %d ÷ %d = %d (cm). 모든 모서리의 길이의 합은 %d × %d + %d × %d = %d (cm)." % (
        n, S, n, a * h, a * h, h, a, a, 2 * n, h, n, L)
    return ess(prompt, "%d cm" % L, model, [("한 옆면의 넓이 %d cm^2" % (a * h), 2), ("밑면의 한 변 %d cm" % a, 3), ("모든 모서리의 길이의 합 %d cm" % L, 3)], h=46,
               topic="옆면의 넓이와 모서리", level="중상")


def s15(r):
    n = r.randint(3, 15)
    src = r.choice(["뿔", "기둥"]); what = r.choice(["모서리", "면", "꼭짓점"])
    if src == "기둥" and what == "꼭짓점":
        what = "모서리"
    S = (pyramid(n) if src == "뿔" else prism(n))[what]
    sols = [m for m in range(3, 40) if (pyramid(m) if src == "뿔" else prism(m))[what] == S]
    assert sols == [n]
    other = "기둥" if src == "뿔" else "뿔"
    od = prism(n) if other == "기둥" else pyramid(n)
    tot = sum(od.values())
    rule = {("뿔", "모서리"): "(밑면의 변의 수) × 2", ("뿔", "면"): "(밑면의 변의 수) + 1", ("뿔", "꼭짓점"): "(밑면의 변의 수) + 1",
            ("기둥", "모서리"): "(밑면의 변의 수) × 3", ("기둥", "면"): "(밑면의 변의 수) + 2"}[(src, what)]
    head = "%s %d개인 각%s이 있습니다. 다음 물음에 답하시오." % (jo(what, "이", "가"), S, src)
    p1 = "이 각%s의 이름을 쓰시오." % src
    p2 = "이 각%s과 밑면의 모양이 같은 각%s의 면, 모서리, 꼭짓점의 수의 합을 구하시오." % (src, other)
    model = "(1) 각%s의 %s의 수는 %s이므로 밑면의 변은 %d개, %s%s. (2) %s%s의 면 %d개, 모서리 %d개, 꼭짓점 %d개이므로 합은 %d." % (
        src, what, rule, n, POLY[n], src, POLY[n], other, od["면"], od["모서리"], od["꼭짓점"], tot)
    return ess2(head, p1, p2, "(1) %s%s (2) %d" % (POLY[n], src, tot), model,
                [("(1) 밑면의 변의 수 %d" % n, 2), ("(1) %s%s" % (POLY[n], src), 2), ("(2) 면 %d, 모서리 %d, 꼭짓점 %d" % (od["면"], od["모서리"], od["꼭짓점"]), 3), ("(2) 합 %d" % tot, 3)],
                h=58, topic="각뿔과 각기둥의 구성 요소", level="상")


def s16(r):
    n = r.randint(3, 9)
    m = 2 * n - 1
    T = (n + 2) + (m + 1)
    sols = [(x, y) for x in range(3, 30) for y in range(3, 60) if 2 * x == y + 1 and (x + 2) + (y + 1) == T]
    assert sols == [(n, m)]
    while True:
        a = r.randint(2, 9); h = r.randint(3, 15); b = r.randint(leg_min(m, a), leg_min(m, a) + 6)
        Lp = 2 * n * a + n * h; Ly = m * a + m * b
        if Lp != Ly:
            break
    head = ("밑면이 정다각형인 각기둥 가와 각뿔 나가 있습니다. 가와 나의 꼭짓점의 수는 같고, 가와 나의 면의 수를 더하면 %d입니다. 다음 물음에 답하시오." % T)
    p1 = "각기둥 가와 각뿔 나의 이름을 각각 쓰시오."
    p2 = ("가의 밑면의 한 변은 %d cm, 높이는 %d cm이고, 나의 밑면의 한 변은 %d cm, 옆면의 모서리는 모두 %d cm입니다. 가와 나의 모든 모서리의 길이의 합의 차를 구하시오." % (a, h, a, b))
    model = ("(1) 가의 밑면의 변을 □개, 나의 밑면의 변을 ○개라 하면 꼭짓점: 2 × □ = ○ + 1, 면: (□ + 2) + (○ + 1) = %d. 두 식에서 3 × □ + 2 = %d, □ = %d, ○ = %d. 가는 %s기둥, 나는 %s뿔. "
             "(2) 가: %d × %d + %d × %d = %d (cm), 나: %d × %d + %d × %d = %d (cm). 차는 %d cm."
             % (T, T, n, m, POLY[n], POLY.get(m), a, 2 * n, h, n, Lp, a, m, b, m, Ly, abs(Lp - Ly)))
    return ess2(head, p1, p2, "(1) 가 %s기둥, 나 %s뿔 (2) %d cm" % (POLY[n], POLY.get(m), abs(Lp - Ly)), model,
                [("(1) 꼭짓점과 면의 수로 식을 세움", 3), ("(1) 가 %s기둥, 나 %s뿔" % (POLY[n], POLY.get(m)), 3),
                 ("(2) 가의 모서리의 길이의 합 %d cm" % Lp, 3), ("(2) 나의 모서리의 길이의 합 %d cm" % Ly, 3), ("(2) 차 %d cm" % abs(Lp - Ly), 2)], h=72,
                topic="각기둥과 각뿔의 구성 요소 활용", level="최상")


# ---- 정답 번호 쏠림 막기 (2라운드 교차 검토에서 넣음; common.py 는 그대로) ----
# ① 수 보기: 오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 정답이 ①~⑤ 어디에나 놓일 수 있게 한다(앞의 실수 유형 오답이 먼저 쓰인다).
# ② 문항을 다시 뽑아(같은 r) 단원 전체에서 ①~⑤ 가 고르게 나오게 한다.
_mc_common = mc


def mc(r, ans, wrong, **kw):
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c >= 4]   # 면·꼭짓점이 1~3개인 입체는 없으므로 4 이상만 보탠다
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
