#!/usr/bin/env python3
"""초5-09 다각형 ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 4).
각도는 좌표로 그린 그림에서 다시 재어(atan2) 계산값과 맞는지 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


def mcp(r, ans, wrong, lo=0, hi=None, fmt=None, step=1):
    """mc() 와 같지만, 정답이 ①~⑤ 중 고르게 놓이도록 정답보다 작은/큰 오답 개수를 정해서 고른다(학생이 실제로 하는 실수 오답을 먼저 쓴다)."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    W = [w for w in dict.fromkeys(wrong) if ok(w)]
    below, above = [w for w in W if w < ans], [w for w in W if w > ans]
    fb = [ans - step * i for i in range(1, 40) if ok(ans - step * i) and ans - step * i not in W]
    fa = [ans + step * i for i in range(1, 40) if ok(ans + step * i) and ans + step * i not in W]
    ks = [k for k in range(5) if len(below) + len(fb) >= k and len(above) + len(fa) >= 4 - k]
    pref = [k for k in ks if k <= len(below) and 4 - k <= len(above)]
    k = r.choice(pref if pref and r.random() < .5 else ks)
    pick = (below + fb)[:k] + (above + fa)[:4 - k]
    ch, a = _mc_common(r, ans, pick, fmt=fmt, lo=lo, hi=hi)   # 아래에서 mc 를 감싸므로 원래 mc 를 부른다
    assert a == str(k + 1)
    return ch, a
import math

META = dict(unit="e56-poly", tag="초5-09", title="다각형", grade="초5")
ESS = " (풀이 과정을 쓰시오.)"
HANG = "ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ"
NAME = {3: "삼각형", 4: "사각형", 5: "오각형", 6: "육각형", 7: "칠각형", 8: "팔각형", 9: "구각형", 10: "십각형", 11: "십일각형",
        12: "십이각형", 13: "십삼각형", 14: "십사각형", 15: "십오각형", 16: "십육각형", 17: "십칠각형", 18: "십팔각형", 19: "십구각형", 20: "이십각형"}
NICE = [5, 6, 8, 9, 10, 12]                 # 한 각의 크기가 자연수(도)인 정다각형


def jn(x, a, b):
    """수 뒤 조사: jn(77, '을', '를') → '77을' / jn(3, '으로', '로') → '3으로'"""
    d = str(x)[-1]
    if a == "으로":
        return "%s%s" % (x, "으로" if d in "036" else "로")
    return "%s%s" % (x, a if d in "013678" else b)


def diag(n): return n * (n - 3) // 2
def tot(n): return 180 * (n - 2)
def inner(n):
    assert tot(n) % n == 0
    return tot(n) // n


def ang(p, v, q):
    a1 = math.atan2(p[1] - v[1], p[0] - v[0]); a2 = math.atan2(q[1] - v[1], q[0] - v[0])
    d = abs(math.degrees(a1 - a2)) % 360
    return min(d, 360 - d)


def brute_diag(n):
    return sum(1 for i in range(n) for j in range(i + 1, n) if (j - i) % n not in (1, n - 1))


def svg(W, H, body):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="sans-serif">%s</svg>' % (W, H, W, H, body)


def poly(pts, extra=""):
    return '<polygon points="%s" fill="none" stroke="#000" stroke-width="1"%s/>' % (" ".join("%.1f,%.1f" % p for p in pts), extra)


def line(p, q, dash=False):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="1"%s/>' % (p[0], p[1], q[0], q[1], ' stroke-dasharray="3,2"' if dash else "")


def text(p, t, size=11, anchor="middle"):
    return '<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s">%s</text>' % (p[0], p[1] + 4, size, anchor, t)


def regular(n, cx, cy, R, rot=-90):
    return [(cx + R * math.cos(math.radians(rot + 360.0 * k / n)), cy + R * math.sin(math.radians(rot + 360.0 * k / n))) for k in range(n)]


def outlab(pts, cx, cy, k, t, d=10):
    x, y = pts[k]; l = math.hypot(x - cx, y - cy) or 1
    return text((x + (x - cx) / l * d, y + (y - cy) / l * d), t)


# ------------------------------------------------------------------ 선택형
def q1(r):
    n = r.randint(5, 12); s = r.randint(3, 15)
    kind = r.choice(["둘레", "역"])
    if kind == "둘레":
        ans = n * s
        ch, a = mcp(r, ans, [(n - 1) * s, (n + 1) * s, n + s, 2 * n * s, (n - 2) * s], lo=0)
        return dict(type="mc", prompt="한 변의 길이가 %d cm인 정%s의 모든 변의 길이의 합은 몇 cm입니까?" % (s, NAME[n]), choices=ch, answer=a,
                    why="정%s은 변이 %d개이고 길이가 모두 같다: %d × %d = %d (cm)." % (NAME[n], n, s, n, ans), topic="정다각형의 둘레", level="하")
    P = n * s
    ch, a = mcp(r, s, [P // (n - 1) if P % (n - 1) == 0 else s + 1, P // (n + 1) if P % (n + 1) == 0 else s - 1, P - n, s + 2, s * 2], lo=0)
    return dict(type="mc", prompt="모든 변의 길이의 합이 %d cm인 정%s의 한 변의 길이는 몇 cm입니까?" % (P, NAME[n]), choices=ch, answer=a,
                why="정%s은 변이 %d개이므로 %d ÷ %d = %d (cm)." % (NAME[n], n, P, n, s), topic="정다각형의 둘레", level="하")


def q2(r):
    if r.random() < .5:
        n = r.randint(5, 12)
        ans = diag(n); assert ans == brute_diag(n)
        ch, a = mcp(r, ans, [n * (n - 3), n * (n - 2) // 2, n - 3, n * (n - 1) // 2, ans - n], lo=0)
        return dict(type="mc", prompt="%s의 대각선은 모두 몇 개입니까?" % NAME[n], choices=ch, answer=a,
                    why="한 꼭짓점에서 %d − 3 = %d개씩, 꼭짓점 %d개에서 세면 같은 대각선을 두 번 세므로 %d × %d ÷ 2 = %d (개)." % (n, n - 3, n, n, n - 3, ans), topic="대각선의 수", level="하")
    n, m = sorted(r.sample(range(4, 11), 2))
    kind = r.choice(["합", "차"])
    ans = diag(n) + diag(m) if kind == "합" else diag(m) - diag(n)
    assert diag(n) == brute_diag(n) and diag(m) == brute_diag(m) and ans > 0
    ch, a = mcp(r, ans, [(n - 3) + (m - 3) if kind == "합" else m - n, diag(m), diag(n), ans + 2, ans - 2, 2 * ans], lo=0, fmt=lambda x: "%d개" % x)
    return dict(type="mc", prompt="%s의 대각선의 수와 %s의 대각선의 수의 %s 몇 개입니까?" % (NAME[n], NAME[m], "합은" if kind == "합" else "차는"), choices=ch, answer=a,
                why="%s: %d × %d ÷ 2 = %d (개), %s: %d × %d ÷ 2 = %d (개). %s %d개." % (NAME[n], n, n - 3, diag(n), NAME[m], m, m - 3, diag(m), "합은" if kind == "합" else "차는", ans), topic="대각선의 수", level="하")


def q3(r):
    k = r.randint(2, 9); n = k + 3
    ans = diag(n)
    ch, a = mcp(r, ans, [k * (k + 3), diag(k + 2), diag(k + 4), k * (k + 2) // 2 if k % 2 == 0 else k * (k + 1) // 2, n * k], lo=0)
    return dict(type="mc", prompt="한 꼭짓점에서 그을 수 있는 대각선이 %d개인 다각형이 있습니다. 이 다각형의 대각선은 모두 몇 개입니까?" % k, choices=ch, answer=a,
                why="변의 수 − 3 = %d이므로 %s. 대각선은 %d × %d ÷ 2 = %d (개)." % (k, NAME[n], n, k, ans), topic="대각선의 수", level="하")


BT = ["정사각형은 두 대각선의 길이가 같습니다.", "마름모의 두 대각선은 서로 수직으로 만납니다.", "직사각형의 두 대각선은 길이가 같습니다.",
      "평행사변형에서 한 대각선은 다른 대각선을 똑같이 둘로 나눕니다.", "삼각형에는 대각선이 없습니다.", "정다각형은 모든 각의 크기가 같습니다.",
      "오각형의 대각선은 5개입니다.", "정사각형의 두 대각선은 서로 수직으로 만납니다."]
BF = ["마름모는 두 대각선의 길이가 항상 같습니다.", "직사각형의 두 대각선은 항상 서로 수직으로 만납니다.", "변의 길이가 모두 같은 다각형은 모두 정다각형입니다.",
      "사각형의 대각선은 4개입니다.", "원은 다각형입니다.", "육각형의 대각선은 6개입니다.", "평행사변형의 두 대각선은 항상 길이가 같습니다.",
      "칠각형의 한 꼭짓점에서 그을 수 있는 대각선은 5개입니다."]
SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q4(r):
    truth = r.choice([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)])
    tp, fp = r.sample(BT, 3), r.sample(BF, 3)
    lines = [(tp if t else fp)[i] for i, t in enumerate(truth)]
    key = ", ".join("ㄱㄴㄷ"[i] for i, t in enumerate(truth) if t)
    others = [s for s in SETS if s != key]; r.shuffle(others)
    opts = sorted([key] + others[:4], key=SETS.index)
    return dict(type="mc", prompt="옳은 것을 <보기>에서 모두 고른 것은?", box={"title": "보기", "lines": ["ㄱ. " + lines[0], "ㄴ. " + lines[1], "ㄷ. " + lines[2]]},
                choices=opts, answer=str(opts.index(key) + 1),
                why="옳은 것: %s. (마름모: 대각선이 수직, 길이는 다를 수 있음 / 직사각형: 대각선 길이 같음, 수직은 아닐 수 있음 / 평행사변형: 서로 반으로 나눔 / 대각선 수 — 사각형 2개, 오각형 5개, 육각형 9개, 칠각형 한 꼭짓점에서 4개 / 정다각형은 변의 길이와 각의 크기가 모두 같아야 함)" % key,
                topic="다각형과 대각선의 성질", level="중")


def q5(r):
    while True:
        n, m = r.sample(range(3, 11), 2)
        L = n * m // math.gcd(n, m)
        P = L * r.randint(1, 6)
        if 12 <= P <= 120 and P // m != P // n:
            break
    ans = P // m
    ch, a = mcp(r, ans, [P // n, P // m + 1, P - m, P // (m + 1) if P % (m + 1) == 0 else ans - 1, ans * 2], lo=0)
    return dict(type="mc", prompt="철사를 겹치지 않게 모두 사용하여 한 변이 %d cm인 정%s을 만들었습니다. 이 철사를 다시 펴서 모두 사용하여 정%s을 만들면 한 변의 길이는 몇 cm입니까?" % (P // n, NAME[n], NAME[m]),
                choices=ch, answer=a, why="철사의 길이 %d × %d = %d (cm), 정%s의 한 변은 %d ÷ %d = %d (cm)." % (P // n, n, P, NAME[m], P, m, ans), topic="정다각형의 둘레", level="중")


def q6(r):
    n, m = sorted(r.sample(NICE, 2))
    kind = r.choice(["합", "차"])
    ans = inner(n) + inner(m) if kind == "합" else inner(m) - inner(n)
    f = (lambda x, y: x + y) if kind == "합" else (lambda x, y: y - x)
    wrong = [f(360 // n, 360 // m) if kind == "합" else 360 // n - 360 // m, f(tot(n), tot(m)), f(180 * (n - 3) // n if 180 * (n - 3) % n == 0 else 1, inner(m)),
             ans + 10, ans - 10, ans + 20]
    ch, a = mcp(r, ans, [w for w in wrong if w > 0], lo=0, fmt=lambda x: "%d°" % x)
    return dict(type="mc", prompt="정%s의 한 각의 크기와 정%s의 한 각의 크기의 %s 몇 도입니까? (단, 다각형은 한 꼭짓점에서 대각선을 그어 삼각형으로 나눌 수 있습니다.)" % (NAME[n], NAME[m], "합은" if kind == "합" else "차는"),
                choices=ch, answer=a,
                why="정%s: 삼각형 %d개 → %d°, 한 각 %d°. 정%s: 삼각형 %d개 → %d°, 한 각 %d°. 답 %d°." % (NAME[n], n - 2, tot(n), inner(n), NAME[m], m - 2, tot(m), inner(m), ans),
                topic="정다각형의 한 각", level="중")


def q7(r):
    n = r.randint(5, 12)        # 대각선 수를 차례로 세어(2, 5, 9, 14, …) 찾을 수 있는 범위까지만
    D = diag(n)
    kind = r.choice(["한 꼭짓점", "변"])
    ans = n - 3 if kind == "한 꼭짓점" else n
    wrong = [n, n - 3, n - 2, n + 3, D // 2, n - 1]
    ch, a = mcp(r, ans, wrong, lo=0)
    q = "한 꼭짓점에서 그을 수 있는 대각선은 몇 개입니까?" if kind == "한 꼭짓점" else "변은 몇 개입니까?"
    return dict(type="mc", prompt="대각선이 모두 %d개인 다각형이 있습니다. 이 다각형의 %s" % (D, q), choices=ch, answer=a,
                why="대각선의 수를 차례로 구하면 %s → 대각선이 %d개인 다각형은 %s(변 %d개, 한 꼭짓점에서 %d개). 답 %d." % (", ".join("%s %d개" % (NAME[x], diag(x)) for x in range(4, n + 1)), D, NAME[n], n, n - 3, ans), topic="대각선의 수", level="중")


def q8(r):
    n = r.choice(NICE)
    S = tot(n)
    kind = r.choice(["한 각", "대각선"])
    if kind == "한 각":
        ans = inner(n)
        ch, a = mcp(r, ans, [S // (n - 2), 360 // n, S // (n + 1) if S % (n + 1) == 0 else ans - 5, ans + 12, 180 - 360 // n + 10], lo=0, fmt=lambda x: "%d°" % x)
        q = "한 각의 크기는 몇 도입니까?"
    else:
        ans = diag(n)
        ch, a = mcp(r, ans, [diag(n - 1), diag(n + 1), n - 3, n * (n - 3), diag(n - 2)], lo=0)
        q = "대각선은 모두 몇 개입니까?"
    return dict(type="mc", prompt="모든 각의 크기의 합이 %d°인 정다각형이 있습니다. 이 정다각형의 %s" % (S, q), choices=ch, answer=a,
                why="%d ÷ 180 = %d이므로 삼각형 %d개로 나뉜다 → 변이 %d개인 정%s. 답 %s." % (S, n - 2, n - 2, n, NAME[n], ("%d°" % ans) if kind == "한 각" else "%d개" % ans),
                topic="다각형의 각의 합", level="중")


def q9(r):
    while True:
        a = r.randint(4, 16); d = 2 * r.randint(4, 12)
        if a < d - 1 and 0.6 <= a / math.sqrt(d * d - a * a) <= 2.5:   # 너무 길쭉한 직사각형(4 × 21.6 등)은 그림에서 ㅇ이 대각선과 겹친다
            break
    h = math.sqrt(d * d - a * a)
    k = min(150.0 / a, 80.0 / h)
    x0, y0 = 28, 14
    A, B, C, D = (x0, y0), (x0, y0 + h * k), (x0 + a * k, y0 + h * k), (x0 + a * k, y0)
    O = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2)
    body = poly([A, B, C, D]) + line(A, C) + line(B, D)
    body += text((A[0] - 9, A[1] - 2), "ㄱ") + text((B[0] - 9, B[1] + 4), "ㄴ") + text((C[0] + 9, C[1] + 4), "ㄷ") + text((D[0] + 9, D[1] - 2), "ㄹ") + text((O[0], O[1] - 12), "ㅇ")
    fig = svg(int(C[0] + 24), int(C[1] + 14), body)
    ans = a + d
    assert abs(math.dist(O, B) / k - d / 2) < 1e-6 and abs(math.dist(B, C) / k - a) < 1e-6
    ch, an = mcp(r, ans, [a + d // 2, 2 * a + d, a + 2 * d, d, 2 * (a + d)], lo=0)
    return dict(type="mc", prompt="다음 직사각형 ㄱㄴㄷㄹ에서 변 ㄴㄷ의 길이는 %d cm, 대각선 ㄱㄷ의 길이는 %d cm입니다. 두 대각선이 만나는 점을 ㅇ이라 할 때, 삼각형 ㅇㄴㄷ의 세 변의 길이의 합은 몇 cm입니까?" % (a, d),
                figure=fig, choices=ch, answer=an,
                why="직사각형의 두 대각선은 길이가 같고 서로를 반으로 나누므로 선분 ㅇㄴ = 선분 ㅇㄷ = %d ÷ 2 = %d (cm). %d + %d + %d = %d (cm)." % (d, d // 2, d // 2, d // 2, a, ans),
                topic="사각형의 대각선의 성질", level="중상")


def two_poly_svg(n, m):
    s = 46.0
    P, Q = (0.0, 0.0), (0.0, s)                      # 맞닿은 변 (위 P, 아래 Q)

    def build(k, side):
        pts = [Q, P]
        ext = 180.0 - 180.0 * (k - 2) / k
        # Q에서 P로 가는 방향을 시작으로 반대쪽에 다각형을 만든다
        d = math.atan2(P[1] - Q[1], P[0] - Q[0])
        cur = P
        for _ in range(k - 2):
            d += math.radians(ext) * side
            cur = (cur[0] + s * math.cos(d), cur[1] + s * math.sin(d))
            pts.append(cur)
        return pts
    A = build(n, -1); B = build(m, 1)
    # 왼쪽/오른쪽 구분
    if sum(p[0] for p in A) > 0:
        A = build(n, 1); B = build(m, -1)
    allp = A + B
    mx, my = min(p[0] for p in allp), min(p[1] for p in allp)
    sh = lambda p: (p[0] - mx + 16, p[1] - my + 16)
    A = [sh(p) for p in A]; B = [sh(p) for p in B]
    W = max(p[0] for p in A + B) + 16; H = max(p[1] for p in A + B) + 16
    Pp = A[1]
    na, nb = A[2], B[2]                              # P와 이웃한 두 꼭짓점(맞닿은 변 말고)
    assert abs(math.dist(Pp, na) - s) < 1e-6 and abs(math.dist(B[-1], A[0]) - s) < 1e-6
    body = poly(A) + poly(B) + text((Pp[0], Pp[1] - 12), "ㄴ") + text((na[0] - 8, na[1] - 8), "ㄱ") + text((nb[0] + 8, nb[1] - 8), "ㄷ")
    return svg(int(W), int(H), body), Pp, na, nb


def q10(r):
    while True:
        n, m = r.sample([4, 5, 6, 8, 9, 10, 12], 2)
        g = 360 - inner(n) - inner(m)
        if 0 < g < 180:
            break
    fig, P, A, B = two_poly_svg(n, m)
    assert abs(ang(A, P, B) - g) < 1e-6, (n, m, ang(A, P, B), g)
    ch, a = mcp(r, g, [inner(n) + inner(m) - 180, 180 - g, 360 // n + 360 // m, g + 10, g - 18, abs(inner(n) - inner(m))], lo=0, fmt=lambda x: "%d°" % x)
    return dict(type="mc", prompt="다음 그림은 정%s과 정%s의 한 변을 맞닿게 붙여 놓은 것입니다. 각 ㄱㄴㄷ의 크기는 몇 도입니까?" % (NAME[n], NAME[m]),
                figure=fig, choices=ch, answer=a,
                why="정%s의 한 각 %d°, 정%s의 한 각 %d°. 한 점을 둘러싼 각은 360°이므로 360° − %d° − %d° = %d°." % (NAME[n], inner(n), NAME[m], inner(m), inner(n), inner(m), g),
                topic="정다각형의 각", level="상")


def q11(r):
    k = r.randint(2, 4); n = 2 * k + 3        # 칠·구·십일각형(표를 만들어 찾을 수 있는 범위). k = 1(오각형)은 보기가 1·2개처럼 어색해져 뺐다
    assert diag(n) == k * n
    kind = r.choice(["변", "한 꼭짓점"])
    ans = n if kind == "변" else n - 3
    ch, a = mcp(r, ans, [k + 3, 2 * k, 2 * k + 3, k * n, 2 * k + 1, k], lo=0)
    q = "변은 몇 개입니까?" if kind == "변" else "한 꼭짓점에서 그을 수 있는 대각선은 몇 개입니까?"
    return dict(type="mc", prompt=("대각선의 수가 변의 수의 %d배인 다각형이 있습니다. 이 다각형의 %s" % (k, q)) if k > 1 else ("대각선의 수와 변의 수가 같은 다각형이 있습니다. 이 다각형의 %s" % q), choices=ch, answer=a,
                why="변의 수와 대각선의 수를 표로 정리하면 %s → %s의 대각선이 %d개로 변의 수(%d)의 %d배. (대각선의 수 = 변의 수 × (변의 수 − 3) ÷ 2 이므로 (변의 수 − 3) ÷ 2 = %d) 답 %d." % (", ".join("%s %d개" % (NAME[x], diag(x)) for x in range(4, n + 1)), NAME[n], diag(n), n, k, k, ans), topic="대각선의 수", level="상")


def q12(r):
    n = r.randint(5, 12)
    T = n + diag(n)
    assert T == n * (n - 1) // 2
    sols = [x for x in range(3, 40) if x + diag(x) == T]
    assert sols == [n]
    ans = tot(n)
    ch, a = mcp(r, ans, [tot(n - 1), tot(n + 1), 180 * n, 360 * (n - 2), ans - 90], lo=0, fmt=lambda x: "%d°" % x)
    return dict(type="mc", prompt="변의 수와 대각선의 수의 합이 %d인 다각형이 있습니다. 이 다각형의 모든 각의 크기의 합은 몇 도입니까?" % T, choices=ch, answer=a,
                why="변이 %d개이면 대각선 %d개, 합 %d이므로 %s. 삼각형 %d개로 나뉘어 180° × %d = %d°." % (n, diag(n), T, NAME[n], n - 2, n - 2, ans), topic="대각선과 각의 합", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    n = r.randint(5, 12); s = r.randint(3, 14)
    D = diag(n)
    return dict(type="short", prompt="대각선이 모두 %d개인 정다각형이 있습니다. 이 정다각형의 한 변의 길이가 %d cm일 때, 모든 변의 길이의 합은 몇 cm인지 구하시오." % (D, s),
                answer=str(n * s), accept=[str(n * s), "%dcm" % (n * s), "%d cm" % (n * s)], unit="cm",
                why="대각선이 %d개인 다각형은 %s이므로 %d × %d = %d (cm)." % (D, NAME[n], s, n, n * s), topic="대각선과 둘레", level="중")


def s14(r):
    n = r.randint(5, 12); s = r.randint(3, 15)
    S, P = tot(n), n * s
    return dict(type="essay", prompt="모든 각의 크기의 합이 %d°인 정다각형의 모든 변의 길이의 합이 %d cm입니다. 이 정다각형의 한 변의 길이는 몇 cm인지 구하시오.%s" % (S, P, ESS),
                answer="%d cm" % s, h=40,
                model="다각형은 한 꼭짓점에서 대각선을 그어 (변의 수 − 2)개의 삼각형으로 나눌 수 있다. %d ÷ 180 = %d이므로 삼각형이 %d개, 변의 수는 %d개(정%s)이다. 한 변은 %d ÷ %d = %d (cm)." % (S, n - 2, n - 2, n, NAME[n], P, n, s),
                keyPoints=["삼각형 %d개" % (n - 2), "정%s" % NAME[n], "%d cm" % s],
                rubric=[{"text": "%d ÷ 180 = %s 삼각형의 수를 구함" % (S, jn(n - 2, "으로", "로")), "points": 3}, {"text": "변의 수가 %d개(정%s)임을 구함" % (n, NAME[n]), "points": 3},
                        {"text": "한 변의 길이 %d cm" % s, "points": 2}],
                topic="다각형의 각의 합", level="중상")


def s15(r):
    n = r.choice(NICE + [15, 18])
    cond = r.choice(["한", "전체"])
    if n > 12:
        cond = "한"             # 십오·십팔각형은 대각선 수(90·135개)에서 거꾸로 찾기 어려우므로 '한 꼭짓점에서 긋는 수'로만 준다
    if cond == "한":
        c, q1t, a1, w1 = "한 꼭짓점에서 그을 수 있는 대각선이 %d개인 정다각형" % (n - 3), "대각선은 모두 몇 개입니까?", diag(n), "대각선 %d개" % diag(n)
        m1 = "한 꼭짓점에서 대각선이 %d개이므로 변의 수는 %d + 3 = %d, 정%s. 대각선은 %d × %d ÷ 2 = %d (개)." % (n - 3, n - 3, n, NAME[n], n, n - 3, diag(n))
    else:
        c, q1t, a1, w1 = "대각선이 모두 %d개인 정다각형" % diag(n), "한 꼭짓점에서 그을 수 있는 대각선은 몇 개입니까?", n - 3, "%d개" % (n - 3)
        m1 = "대각선의 수를 차례로 구하면 %s이므로 정%s(변의 수 × (변의 수 − 3) ÷ 2 = %d). 한 꼭짓점에서 %d − 3 = %d (개)." % (", ".join("%s %d개" % (NAME[x], diag(x)) for x in range(4, n + 1)), NAME[n], diag(n), n, n - 3)
    return dict(type="essay", prompt="%s이 있습니다. 다음 물음에 답하시오.%s\n(1) 이 정다각형의 %s\n(2) 이 정다각형의 한 각의 크기는 몇 도입니까?" % (c, ESS, q1t),
                answer="(1) %d개 (2) %d°" % (a1, inner(n)), h=50,
                model="(1) %s (2) 삼각형 %d개로 나뉘므로 모든 각의 합은 180° × %d = %d°, 한 각은 %d° ÷ %d = %d°." % (m1, n - 2, n - 2, tot(n), tot(n), n, inner(n)),
                keyPoints=["변의 수 %d" % n, "(1) %d개" % a1, "각의 합 %d°" % tot(n), "(2) %d°" % inner(n)],
                rubric=[{"text": "변의 수가 %d개임을 구함" % n, "points": 2}, {"text": "(1) %d개" % a1, "points": 3},
                        {"text": "모든 각의 크기의 합 %d°" % tot(n), "points": 3}, {"text": "(2) 한 각 %d°" % inner(n), "points": 2}],
                topic="대각선과 정다각형의 각", level="상")


def s16(r):
    n = r.choice([5, 6, 9, 10, 12])
    kind = r.randrange(3) if n in (5, 6) else r.randrange(2)
    I = inner(n); base = (180 - I) // 2
    assert (180 - I) % 2 == 0
    ans = I - base
    k = min(n, 14)
    pts = regular(n, 75, 70, 54)
    L = HANG[:n]
    body = poly(pts) + "".join(outlab(pts, 75, 70, i, L[i]) for i in range(n))
    tri = "삼각형 %s%s%s" % (L[0], L[1], L[2])
    if kind == 0:
        body += line(pts[0], pts[2])
        # 그림에서 재어 확인
        assert abs(ang(pts[1], pts[0], pts[2]) - base) < 1e-6 and abs(ang(pts[2], pts[0], pts[n - 1]) - ans) < 1e-6
        target = "각 %s%s%s" % (L[2], L[0], L[n - 1]); seg = "선분 %s%s" % (L[0], L[2])
        tri = "삼각형 %s%s%s" % (L[0], L[1], L[2]); ang1 = "각 %s%s%s" % (L[1], L[0], L[2])
    else:
        body += line(pts[0], pts[2])
        assert kind == 2 or abs(ang(pts[0], pts[2], pts[3]) - ans) < 1e-6 and abs(ang(pts[1], pts[2], pts[0]) - base) < 1e-6
        target = "각 %s%s%s" % (L[0], L[2], L[3]); seg = "선분 %s%s" % (L[0], L[2])
        tri = "삼각형 %s%s%s" % (L[0], L[1], L[2]); ang1 = "각 %s%s%s" % (L[1], L[2], L[0])
    fig = svg(150, 140, body)
    if kind == 2:
        # 두 대각선 ㄱㄷ, ㄴㄹ이 만나는 점 X — 각 ㄱXㄴ = 2 × (밑각)
        body += line(pts[1], pts[3])
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = pts[0], pts[2], pts[1], pts[3]
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        tt = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        X = (x1 + tt * (x2 - x1), y1 + tt * (y2 - y1))
        Lx = HANG[n]
        ans = 2 * base
        assert abs(ang(pts[0], X, pts[1]) - ans) < 1e-6 and abs(ang(pts[1], X, pts[2]) - (180 - 2 * base)) < 1e-6 and abs(ang(pts[2], pts[1], pts[3]) - base) < 1e-6
        body += text((X[0] - 12, X[1] - 1), Lx)
        fig = svg(150, 140, body)
        target = "각 %s%s%s" % (L[0], Lx, L[1]); tri2 = "삼각형 %s%s%s" % (L[1], L[2], L[3]); small = "삼각형 %s%s%s" % (Lx, L[1], L[2])
        a2 = "각 %s%s%s" % (L[1], L[2], L[0]); a3 = "각 %s%s%s" % (L[2], L[1], L[3]); a4 = "각 %s%s%s" % (L[1], Lx, L[2])
        return dict(type="essay", prompt=("다음 그림과 같이 정%s에 선분 %s%s과 선분 %s%s을 그어 두 선분이 만나는 점을 %s이라 하였습니다. 다음 물음에 답하시오.%s\n(1) 정%s의 한 각의 크기는 몇 도입니까?\n(2) %s의 크기는 몇 도입니까?")
                    % (NAME[n], L[0], L[2], L[1], L[3], Lx, ESS, NAME[n], target),
                    figure=fig, answer="(1) %d° (2) %d°" % (I, ans), h=56,
                    model=("(1) 정%s은 삼각형 %d개로 나뉘므로 모든 각의 합은 180° × %d = %d°, 한 각은 %d° ÷ %d = %d°.\n"
                           "(2) %s과 %s은 모두 두 변의 길이가 같은 이등변삼각형이므로 %s = %s = (180° − %d°) ÷ 2 = %d°. %s에서 %s = 180° − %d° − %d° = %d°. 따라서 %s = 180° − %d° = %d°.")
                    % (NAME[n], n - 2, n - 2, tot(n), tot(n), n, I, tri, tri2, a2, a3, I, base, small, a4, base, base, 180 - 2 * base, target, 180 - 2 * base, ans),
                    keyPoints=["모든 각의 합 %d°" % tot(n), "(1) %d°" % I, "%s = %s = %d°" % (a2, a3, base), "(2) %d°" % ans],
                    rubric=[{"text": "모든 각의 크기의 합 %d°를 구함" % tot(n), "points": 3}, {"text": "(1) 한 각 %d°" % I, "points": 3},
                            {"text": "이등변삼각형임을 이용하여 %s = %s = %d°를 구함" % (a2, a3, base), "points": 3},
                            {"text": "%s = %d° (또는 삼각형의 바깥쪽 각으로 %d° + %d°)를 구함" % (a4, 180 - 2 * base, base, base), "points": 2},
                            {"text": "(2) %d°" % ans, "points": 3}],
                    topic="정다각형과 이등변삼각형", level="최상")
    return dict(type="essay", prompt=("다음 그림과 같이 정%s에 %s을 그었습니다. 다음 물음에 답하시오.%s\n(1) 정%s의 한 각의 크기는 몇 도입니까?\n(2) %s의 크기는 몇 도입니까?")
                % (NAME[n], seg, ESS, NAME[n], target),
                figure=fig, answer="(1) %d° (2) %d°" % (I, ans), h=56,
                model=("(1) 정%s은 삼각형 %d개로 나뉘므로 모든 각의 합은 180° × %d = %d°, 한 각은 %d° ÷ %d = %d°.\n"
                       "(2) %s은 두 변의 길이가 같은 이등변삼각형이므로 %s = (180° − %d°) ÷ 2 = %d°. 따라서 %s = %d° − %d° = %d°.")
                % (NAME[n], n - 2, n - 2, tot(n), tot(n), n, I, tri, ang1, I, base, target, I, base, ans),
                keyPoints=["모든 각의 합 %d°" % tot(n), "(1) %d°" % I, "%s = %d°" % (ang1, base), "(2) %d°" % ans],
                rubric=[{"text": "모든 각의 크기의 합 %d°를 구함" % tot(n), "points": 3}, {"text": "(1) 한 각 %d°" % I, "points": 3},
                        {"text": "%s이 이등변삼각형임을 이용하여 %s = %d°를 구함" % (tri, ang1, base), "points": 4},
                        {"text": "(2) %d°" % ans, "points": 4}],
                topic="정다각형과 이등변삼각형", level="최상")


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
