#!/usr/bin/env python3
"""초4-01 네 자리 수 — ③ 응용·심화 학교 시험형(선택 12 + 서답 1 + 서술 3) 20회분.
모든 정답은 코드로 계산하고, 조건에 맞는 수는 1000~9999 전수 조사로 한 번 더 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re


# ---- 정답 번호가 ③에 몰리지 않게 (common.mc 는 정답보다 작은/큰 오답 후보가 모자라면 자리를 가운데로 당긴다) ----
_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다. 앞의 후보(실수 유형 오답)가 먼저 쓰이고, 모자랄 때만 쓰인다."""
    pool = kw.pop("pool", None)   # (2라운드) 자리 재조정에 쓸 오답 후보를 문항이 직접 줄 때
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    ch, an = _mc_common(r, ans, wrong, **kw)
    # (2라운드) 정답 번호 고르게: 난수(r)는 더 쓰지 않고, 지금까지 덜 나온 자리에 정답이 오도록 정답보다 작은/큰 오답 개수만 다시 고른다.
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        fmt = kw.get("fmt") or fs; lo, hi = kw.get("lo"), kw.get("hi")
        okv = lambda v: isinstance(v, (int, F)) and not isinstance(v, bool) and (lo is None or v > lo) and (hi is None or v <= hi)
        cands = pool if pool is not None else wrong
        lows = list(dict.fromkeys(w for w in cands if okv(w) and w < ans))
        highs = list(dict.fromkeys(w for w in cands if okv(w) and w > ans))
        if isinstance(ans, int) and ans < 100:   # 작은 자연수 답: 작은 쪽 오답이 모자라면 1씩 작은 값으로 채움(0·음수 제외)
            st_ = 5 if ans % 5 == 0 and ans >= 10 else 1      # 15° 옆에 13°, 14°가 끼지 않게 5의 배수 답은 5씩
            lows += [ans - st_ * k for k in range(1, 5) if ans - st_ * k > 0 and okv(ans - st_ * k) and ans - st_ * k not in lows]
        feas = [t for t in range(5) if len(lows) >= t and len(highs) >= 4 - t]
        if feas:
            fr_, qn = sys._getframe(1), "?"          # 부른 문항 함수 이름(q1~q12) — 문항별로도 고르게
            while fr_ is not None and not re.fullmatch(r"q\d+", fr_.f_code.co_name):
                fr_ = fr_.f_back
            qn = fr_.f_code.co_name if fr_ is not None else "?"
            qt = _POS_Q.setdefault(qn, [0] * 5)
            t = min(feas, key=lambda t: (_POS_TALLY[t] + 3 * qt[t], abs(t - (int(an) - 1))))
            qt[t] += 1
            opts = sorted(lows[:t] + [ans] + highs[:4 - t])
            out = [fmt(o) for o in opts]
            if len(set(out)) == 5:
                _POS_TALLY[t] += 1
                return out, str(opts.index(ans) + 1)
        _POS_TALLY[int(an) - 1] += 1
    return ch, an


_POS_TALLY = [0] * 5
_POS_Q = {}

META = dict(unit="e34-num", tag="초4-01", title="네 자리 수", grade="초4")
PLACE = ["천", "백", "십", "일"]
VAL = [1000, 100, 10, 1]


def digits(n):
    return [int(c) for c in str(n)]


def shuf(r, ans, wrong):
    """문장·수 보기를 섞어서 (보기, 정답 번호). 정답 하나, 서로 다른 5개."""
    opts = [ans]
    for w in wrong:
        if w not in opts and len(opts) < 5:
            opts.append(w)
    assert len(opts) == 5, (ans, wrong)
    r.shuffle(opts)
    return [str(o) for o in opts], str(opts.index(ans) + 1)


def jo(n, a, b):
    """수 뒤의 조사: jo(4, "이", "가") → "4가", jo(30, "을", "를") → "30을" (끝이 0이면 십·백·천으로 읽어 받침 있음)"""
    n = int(n)
    bat = n % 10 == 0 or n % 10 in (1, 3, 6, 7, 8)
    return "%d%s" % (n, a if bat else b)


def ro(n):
    """수 뒤의 '으로/로': 받침이 없거나 ㄹ 받침(1·7·8)이면 '로'"""
    n = int(n)
    d = n % 10
    return "%d%s" % (n, "으로" if (d == 0 or d in (3, 6)) else "로")


def all4():
    return range(1000, 10000)


# ------------------------------------------------------------------ 선택형
def q1(r):
    while True:
        n = r.randint(1000, 9999)
        d = digits(n)
        if len(set(d)) == 4 and 0 not in d:
            break
    k = r.choice([0, 1, 2])
    ans = d[k] * VAL[k]
    wrong = [d[k] * v for v in VAL if v != VAL[k]] + [d[k] * VAL[k] * 10, d[k] + VAL[k]]
    # 보기는 자릿값을 헷갈린 값만(895, 1290 같은 뜻 없는 수가 끼지 않게): 같은 숫자의 다른 자릿값, 다른 숫자의 자릿값, 그 자리부터 읽은 수
    pool = [d[k] * v for v in VAL if v != VAL[k]] + [d[i] * VAL[i] for i in range(4) if i != k] + [n % (VAL[k] * 10), n - n % VAL[k], d[k] + VAL[k]]
    ch, a = mc(r, ans, wrong, lo=0, pool=[w for w in dict.fromkeys(pool) if w != ans and w > 0])
    return dict(type="mc", prompt="%d에서 숫자 %s 나타내는 값은 얼마입니까?" % (n, jo(d[k], "이", "가")), choices=ch, answer=a,
                why="%s %s의 자리 숫자이므로 %s 나타냅니다." % (jo(d[k], "은", "는"), PLACE[k], jo(ans, "을", "를")), topic="자릿값", level="하")


def q2(r):
    a, b, c, e = r.randint(2, 8), r.randint(1, 9), r.randint(11, 19), r.randint(1, 9)      # '100이 0개' 같은 말이 나오지 않게
    ans = 1000 * a + 100 * b + 10 * c + e
    wrong = [1000 * a + 100 * b + 10 * (c % 10) + e, ans - 100, ans + 1000, ans + 100, 1000 * a + 100 * b + c + 10 * e]
    ch, an = mc(r, ans, wrong, lo=999)
    return dict(type="mc", prompt="1000이 %d개, 100이 %d개, 10이 %d개, 1이 %d개인 수는 얼마입니까?" % (a, b, c, e), choices=ch, answer=an,
                why="10이 %d개이면 %d이므로 %s = %d입니다." % (c, 10 * c, " + ".join(str(t) for t in (1000 * a, 100 * b, 10 * c, e) if t), ans), topic="네 자리 수 만들기", level="하")


def q3(r):
    s = r.randint(1, 8) * 1000 + r.randint(0, 9) * 100 + r.randint(0, 9) * 10 + r.randint(0, 9)
    step = r.choice([10, 100])
    k = r.randint(3, 5)
    ans = s + step * k
    other = 100 if step == 10 else 10
    wrong = [s + other * k, s + 1000 * k, s + step * (k - 1), s + step * (k + 1), s - step * k]
    ch, a = mc(r, ans, wrong, lo=999, hi=9999)
    return dict(type="mc", prompt="%d에서 %d씩 %d번 뛰어 센 수는 얼마입니까?" % (s, step, k), choices=ch, answer=a,
                why="%d씩 %d번은 %d만큼 커지므로 %d + %d = %d입니다." % (step, k, step * k, s, step * k, ans), topic="뛰어 세기", level="하")


def q4(r):
    while True:
        cards = sorted(r.sample(range(0, 10), 4))
        if cards[0] == 0:
            break
    nz = sorted(cards)
    ans = int("%d0%d%d" % (nz[1], nz[2], nz[3]))
    perms = sorted(int("".join(map(str, p))) for p in itertools.permutations(cards) if p[0] != 0)
    assert perms[0] == ans
    wrong = [int("".join(map(str, nz[1:]))), perms[1], perms[2], int("%d%d%d0" % (nz[1], nz[2], nz[3])), perms[-1]]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="숫자 카드 %s 한 번씩만 사용하여 네 자리 수를 만들려고 합니다. 만들 수 있는 가장 작은 네 자리 수는 얼마입니까?" % (lambda cs: ", ".join(map(str, cs[:-1])) + ", " + jo(cs[-1], "을", "를"))(r.sample(cards, 4)),
                choices=ch, answer=a, why="0은 천의 자리에 올 수 없으므로 천의 자리에 %d, 그다음 자리에 0을 놓으면 %d입니다." % (nz[1], ans),
                topic="수 카드로 수 만들기", level="하")


def q5(r):
    a, b, c = r.randint(2, 6), r.randint(11, 18), r.randint(12, 25)
    ans = 1000 * a + 100 * b + 10 * c
    wrong = [1000 * a + 100 * (b % 10) + 10 * c, 1000 * a + 100 * b + 10 * (c % 10), 1000 * a + 100 * (b % 10) + 10 * (c % 10),
             ans + 1000, ans + 100]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="민서의 저금통에는 1000원짜리 지폐 %d장, 100원짜리 동전 %d개, 10원짜리 동전 %d개가 들어 있습니다. 저금통에 들어 있는 돈은 모두 얼마입니까?" % (a, b, c),
                choices=[x + "원" for x in ch], answer=an,
                why="%d원 + %d원 + %d원 = %d원입니다." % (1000 * a, 100 * b, 10 * c, ans), topic="돈 세기", level="중")


def q6(r):
    while True:
        k = r.choice([1, 2])               # 빈칸 자리: 백 또는 십
        left = digits(r.randint(1000, 9999))
        right = list(left)
        right[k] = r.randint(1, 8)
        for j in range(k + 1, 4):
            right[j] = r.randint(0, 9)
        sign = r.choice(["<", ">"])
        R = int("".join(map(str, right)))
        good = []
        for x in range(10):
            L = list(left); L[k] = x
            Lv = int("".join(map(str, L)))
            if (Lv < R) if sign == "<" else (Lv > R):
                good.append(x)
        if 2 <= len(good) <= 8 and left[0] != 0:
            break
    show = "".join("□" if j == k else str(left[j]) for j in range(4))
    ans = len(good)
    wrong = [ans - 1, ans + 1, ans - 2, ans + 2, 10 - ans]
    ch, a = mc(r, ans, wrong, lo=0, hi=10)
    return dict(type="mc", prompt="0부터 9까지의 숫자 중에서 □ 안에 들어갈 수 있는 숫자는 모두 몇 개입니까?\n%s %s %d" % (show, sign, R),
                choices=[c + "개" for c in ch], answer=a,
                why="□에 0부터 9까지 넣어 보면 알맞은 숫자는 %s → %d개입니다." % (", ".join(map(str, good)), ans), topic="수의 크기 비교", level="중")


def q7(r):
    end = r.randint(3, 8) * 1000 + r.randint(0, 9) * 100 + r.randint(1, 9) * 10 + r.randint(0, 9)
    step = r.choice([100, 10, 1000])
    k = r.randint(3, 5) if step != 1000 else 2
    ans = end - step * k
    wrong = [end + step * k, end - step * (k - 1), end - step * (k + 1), end - (100 if step != 100 else 10) * k, end - step]
    ch, a = mc(r, ans, wrong, lo=999, hi=9999)
    return dict(type="mc", prompt="어떤 수에서 %d씩 커지게 %d번 뛰어 세었더니 %s 되었습니다. 어떤 수는 얼마입니까?" % (step, k, jo(end, "이", "가")), choices=ch, answer=a,
                why="%d에서 거꾸로 %d씩 %d번 뛰어 세면 %d입니다." % (end, step, k, ans), topic="거꾸로 뛰어 세기", level="중")


def clue_set(r):
    """조건 4개로 하나뿐인 네 자리 수(서로 다른 숫자 아니어도 됨) — 전수 조사로 확인"""
    for _ in range(500):
        th = r.randint(2, 8)
        h = th + r.choice([-2, -1, 1, 2])
        if not 0 <= h <= 9:
            continue
        o = r.randint(0, 9)
        s = r.randint(12, 26)
        t = s - th - h - o
        if not 0 <= t <= 9:
            continue
        n = 1000 * th + 100 * h + 10 * t + o
        dh = h - th
        conds = [
            ("천의 자리 숫자는 %d보다 크고 %d보다 작습니다." % (th - 1, th + 1), lambda d: th - 1 < d[0] < th + 1),
            ("백의 자리 숫자는 천의 자리 숫자보다 %d %s." % (abs(dh), "큽니다" if dh > 0 else "작습니다"), lambda d: d[1] - d[0] == dh),
            ("일의 자리 숫자는 %d입니다." % o, lambda d: d[3] == o) if r.random() < .5 or o == 0 else      # o = 0이면 '−1보다 크고'가 되므로 그대로 알려 준다
            ("일의 자리 숫자는 %d보다 크고 %d보다 작습니다." % (o - 1, o + 1), lambda d: o - 1 < d[3] < o + 1),
            ("각 자리 숫자를 모두 더하면 %d입니다." % s, lambda d: sum(d) == s),
        ]
        sols = [m for m in all4() if all(c[1](digits(m)) for c in conds)]
        if sols == [n]:
            return n, conds, (th, h, t, o, s)
    raise AssertionError("조건 만들기 실패")


def q8(r):
    n, conds, (th, h, t, o, s) = clue_set(r)
    wrong = [int("%d%d%d%d" % (th, h, o, t)), int("%d%d%d%d" % (h, th, t, o)), n + 10, n - 10, int("%d%d%d%d" % (th, t, h, o))]
    ch, a = mc(r, n, [w for w in wrong if 1000 <= w <= 9999], lo=999, hi=9999)
    return dict(type="mc", prompt="다음 조건을 모두 만족하는 네 자리 수는 어느 것입니까?", box={"title": "조건", "lines": [c[0] for c in conds]},
                choices=ch, answer=a, why="천의 자리 %d, 백의 자리 %d, 일의 자리 %d이고 합이 %d이므로 십의 자리는 %d → %d." % (th, h, o, s, t, n),
                topic="조건에 맞는 수", level="중")


def q9(r):
    cards = r.sample(range(0, 10), 4)
    perms = sorted({int("".join(map(str, p))) for p in itertools.permutations(cards) if p[0] != 0})
    big = r.choice([True, False])
    k = r.randint(2, 4)
    lst = perms[::-1] if big else perms
    ans = lst[k - 1]
    wrong = [lst[k - 2], lst[k], lst[k + 1], lst[0]] + ([] if big else [sorted(int("".join(map(str, p))) for p in itertools.permutations(cards))[k - 1]])
    pool = lst[:k + 5] + wrong            # 보기는 같은 카드로 만든 수만(7541, 9609 같은 만들 수 없는 수가 끼지 않게)
    ch, a = mc(r, ans, wrong, lo=0, pool=[w for w in dict.fromkeys(pool) if w != ans])
    return dict(type="mc", prompt="숫자 카드 %s 한 번씩만 사용하여 네 자리 수를 만들려고 합니다. 만들 수 있는 수 중에서 %d번째로 %s 수는 얼마입니까?" % (", ".join(map(str, cards[:-1])) + ", " + jo(cards[-1], "을", "를"), k, "큰" if big else "작은"),
                choices=ch, answer=a, why="%s 수부터 차례로 쓰면 %s, …이므로 %d번째는 %d입니다." % ("큰" if big else "작은", ", ".join(map(str, lst[:k + 1])), k, ans),
                topic="수 카드로 수 만들기", level="중상")


def q10(r):
    while True:
        lo = r.randint(2, 7) * 1000 + r.randint(0, 9) * 100 + r.randint(0, 9) * 10
        hi = lo + r.randint(6, 20) * 100 + r.randint(0, 9) * 10
        t, o = r.randint(0, 9), r.randint(0, 9)
        par = r.choice(["짝수", "홀수"])
        sol = [m for m in range(lo + 1, hi) if digits(m)[2] == t and digits(m)[3] == o and (digits(m)[1] % 2 == 0) == (par == "짝수")]
        if 3 <= len(sol) <= 12 and hi <= 9999:
            break
    ans = len(sol)
    nohun = len([m for m in range(lo + 1, hi) if digits(m)[2] == t and digits(m)[3] == o])
    wrong = [ans - 1, ans + 1, nohun, ans + 2, ans - 2]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%d보다 크고 %d보다 작은 네 자리 수 중에서 십의 자리 숫자가 %d, 일의 자리 숫자가 %d이고, 백의 자리 숫자가 %s인 수는 모두 몇 개입니까?" % (lo, hi, t, o, par),
                choices=[c + "개" for c in ch], answer=a, why="알맞은 수는 %s %d개입니다." % (ro(sol[-1]).join([", ".join(map(str, sol[:-1])) + (", " if len(sol) > 1 else ""), ""]), ans),
                topic="조건에 맞는 수의 개수", level="상")


def q11(r):
    x = r.randint(4, 6) * 1000 + r.randint(0, 9) * 100 + r.randint(0, 9) * 10 + r.randint(0, 9)
    a, b, c = r.randint(1, 2), r.randint(2, 4), r.randint(3, 6)
    y = x - 1000 * a - 10 * b      # 잘못 뛰어 센 결과
    ans = x + 100 * c
    wrong = [y + 100 * c, x - 100 * c, x + 10 * c, x + 1000 * c, x + 100 * (c - 1)]
    ch, an = mc(r, ans, wrong, lo=999, hi=9999)
    prompt = "어떤 수에서 1000씩 작아지게 %d번 뛰어 센 다음, 다시 10씩 작아지게 %d번 뛰어 세었더니 %s 되었습니다. 어떤 수에서 100씩 커지게 %d번 뛰어 센 수는 얼마입니까?" % (a, b, jo(y, "이", "가"), c)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="거꾸로 생각하면 어떤 수는 %d + %d + %d = %d. %d + %d = %d." % (y, 10 * b, 1000 * a, x, x, 100 * c, ans), topic="뛰어 세기의 활용", level="상")


def numline_svg(L, R, n, k):
    W, x0, x1, y = 290, 14, 276, 30
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="58" viewBox="0 0 %d 58"><g stroke="#000" stroke-width="1">' % (W, W)
    s += '<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (x0 - 6, y, x1 + 6, y)
    for i in range(n + 1):
        xx = x0 + (x1 - x0) * i / n
        s += '<line x1="%.1f" y1="%d" x2="%.1f" y2="%d"/>' % (xx, y - (7 if i in (0, n) else 4), xx, y + (7 if i in (0, n) else 4))
    s += "</g>"
    xk = x0 + (x1 - x0) * k / n
    s += '<text x="%d" y="52" font-size="11" text-anchor="middle">%d</text><text x="%d" y="52" font-size="11" text-anchor="middle">%d</text>' % (x0, L, x1, R)
    s += '<path d="M%.1f %d l-4 -8 h8 z" fill="#000"/><text x="%.1f" y="12" font-size="11" text-anchor="middle">㉠</text></svg>' % (xk, y - 3, xk)
    return s


def q12(r):
    n, unit = r.choice([(10, 20), (10, 50), (5, 20), (5, 40), (4, 50), (4, 25), (5, 200), (4, 250), (10, 200), (5, 60)])
    L = r.randint(1, 6) * 1000 + r.randint(0, 8) * 100
    R = L + unit * n
    k = r.randint(1, n - 1)
    assert R <= 9999
    ans = L + unit * k
    wrong = [L + 10 * k, L + 100 * k, R - unit * k, L + unit * (k + 1), L + unit * (k - 1)]
    ch, a = mc(r, ans, wrong, lo=L, hi=R)
    return dict(type="mc", prompt="수직선에서 %s %d 사이를 %d칸으로 똑같이 나누었습니다. ㉠이 나타내는 수는 얼마입니까?" % (jo(L, "과", "와"), R, n),
                figure=numline_svg(L, R, n, k), choices=ch, answer=a,
                why="%d칸이 %d이므로 한 칸은 %d입니다. ㉠은 %d에서 %d칸 → %d." % (n, R - L, unit, L, k, ans), topic="수직선과 뛰어 세기", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        cards = r.sample(range(0, 10), 5)
        lead = r.choice([c for c in cards if c != 0])
        hi_lim = r.choice([True, False])
        par = r.choice(["짝수", "홀수"])
        isp = (lambda m: m % 2 == 0) if par == "짝수" else (lambda m: m % 2 == 1)
        nums = {int("".join(map(str, p))) for p in itertools.permutations(cards, 4) if p[0] != 0}
        if hi_lim:
            cond = lambda m: lead * 1000 < m < lead * 1000 + 1000 and isp(m)
            txt = "%d보다 크고 %d보다 작은 %s" % (lead * 1000, lead * 1000 + 1000, par)
        else:
            cond = lambda m: m > lead * 1000 and isp(m)
            txt = "%d보다 큰 %s" % (lead * 1000, par)
        sol = sorted(m for m in nums if cond(m))
        if 4 <= len(sol) <= 30:
            break
    ans = len(sol)
    groups = {}
    for m in sol:
        groups.setdefault((m // 1000, m % 10), []).append(m)
    by = ", ".join("%d□□%d %d개" % (k[0], k[1], len(vs)) for k, vs in sorted(groups.items()))
    return dict(type="short", prompt="숫자 카드 %s 중에서 4장을 골라 한 번씩만 사용하여 네 자리 수를 만들려고 합니다. 만들 수 있는 수 중에서 %s는 모두 몇 개인지 구하시오." % (", ".join(map(str, cards)), txt),
                answer=str(ans), accept=["%d개" % ans], unit="개",
                why="천의 자리와 일의 자리 숫자를 먼저 정하고, 남은 카드 3장 중 2장을 백·십의 자리에 놓는 방법은 3 × 2 = 6가지씩: %s → 모두 %d개." % (by, ans),
                topic="수 카드로 수 만들기", level="중상")


def s14(r):
    a, b, c = r.randint(2, 5), r.randint(12, 19), r.randint(13, 29)
    price = r.choice([5000, 6000, 7000, 8000, 9000])
    tot = 1000 * a + 100 * b + 10 * c
    while price <= tot:
        price += 1000
    need = price - tot
    assert 0 < need < 10000
    prompt = ("지호는 1000원짜리 지폐 %d장, 100원짜리 동전 %d개, 10원짜리 동전 %d개를 가지고 있습니다. %d원짜리 장난감을 사려면 얼마가 더 있어야 하는지 구하시오. (풀이 과정을 쓰시오.)" % (a, b, c, price))
    return dict(type="essay", prompt=prompt, answer="%d원" % need, h=40,
                model="100원짜리 %d개는 %d원, 10원짜리 %d개는 %d원이므로 가진 돈은 %d + %d + %d = %d(원). 더 있어야 하는 돈은 %d − %d = %d(원)." % (b, 100 * b, c, 10 * c, 1000 * a, 100 * b, 10 * c, tot, price, tot, need),
                keyPoints=["100원 %d개 = %d원" % (b, 100 * b), "10원 %d개 = %d원" % (c, 10 * c), "가진 돈 %d원" % tot, "답 %d원" % need],
                rubric=[{"text": "100원짜리 %d개와 10원짜리 %d개가 각각 %d원, %d원임을 구함" % (b, c, 100 * b, 10 * c), "points": 3},
                        {"text": "가진 돈이 모두 %d원임을 구함" % tot, "points": 3}, {"text": "더 있어야 하는 돈 %d원" % need, "points": 2}],
                topic="돈 세기의 활용", level="중상")


def s15(r):
    while True:
        step = r.choice([10, 100, 20, 50, 200])
        s = r.randint(1, 7) * 1000 + r.randint(0, 9) * 100 + r.randint(0, 9) * 10 + r.randint(0, 9)
        if step in (20, 50, 200):
            s -= s % 10
        T = (s // 1000 + 1) * 1000
        k = -(-(T - s + 1) // step)   # 처음으로 T보다 커지는 번째
        if 4 <= k <= 15 and s + step * k <= 9999:
            break
    seq = [s + step * i for i in range(4)]
    first = s + step * k
    assert first > T and first - step <= T
    show = "%d, %d, □, %d" % (seq[0], seq[1], seq[3])
    prompt = ("어떤 규칙으로 뛰어 세었습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n%s, …\n(1) 몇씩 뛰어 세었는지 구하고, □에 알맞은 수를 구하시오.\n"
              "(2) 같은 규칙으로 계속 뛰어 셀 때, 처음으로 %d보다 커지는 수를 구하시오.") % (show, T)
    return dict(type="essay", prompt=prompt, answer="(1) %d씩, □ = %d (2) %d" % (step, seq[2], first), h=48,
                model="(1) %d − %d = %d이므로 %d씩 뛰어 세었고 □ = %d + %d = %d. (2) %d에서 %d씩 뛰어 세면 …, %d, %d이므로 처음으로 %d보다 커지는 수는 %d." % (
                    seq[1], seq[0], step, step, seq[1], step, seq[2], s, step, first - step, first, T, first),
                keyPoints=["%d씩 뛰어 셈" % step, "□ = %d" % seq[2], "답 %d" % first],
                rubric=[{"text": "(1) %d씩 뛰어 센 것을 찾음" % step, "points": 3}, {"text": "(1) □ = %d" % seq[2], "points": 2},
                        {"text": "(2) %d보다 커지기 직전의 수 %d까지 차례로 뛰어 셈" % (T, first - step), "points": 2}, {"text": "(2) %d" % first, "points": 3}],
                topic="뛰어 세기의 규칙", level="상")


def s16(r):
    for _ in range(2000):
        th = r.randint(2, 8)
        m = r.choice([2, 3])
        s = r.randint(th + 6, th + 20)
        sol = [n for n in range(th * 1000, th * 1000 + 1000)
               if digits(n)[1] == m * digits(n)[3] and sum(digits(n)) == s and len(set(digits(n))) == 4]
        if 2 <= len(sol) <= 4:
            break
    else:
        raise AssertionError
    big = min(sol)
    T = (th + 1) * 1000
    k = -(-(T - big + 1) // 100)
    assert big + 100 * k > T >= big + 100 * (k - 1)
    prompt = ("다음 조건을 모두 만족하는 네 자리 수를 구하려고 합니다. 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "· %d보다 크고 %d보다 작습니다.\n· 백의 자리 숫자는 일의 자리 숫자의 %d배입니다.\n· 각 자리 숫자를 모두 더하면 %d이고, 네 숫자는 모두 다릅니다.\n"
              "(1) 조건을 모두 만족하는 수를 모두 구하시오.\n(2) (1)에서 구한 수 중 가장 작은 수에서 100씩 뛰어 셀 때, 몇 번 뛰어 세면 처음으로 %d보다 커지는지 구하시오.") % (th * 1000, T, m, s, T)
    pairs = [(m * o, o) for o in range(0, 10) if m * o <= 9]
    cand = ", ".join("백 %d·일 %d" % p for p in pairs[:-1]) + ", " + "백 %d·일 %s" % (pairs[-1][0], jo(pairs[-1][1], "이", "가"))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %d번" % (", ".join(map(str, sol)), k), h=62,
                model="(1) 천의 자리 숫자는 %d. (백, 일)은 %s 될 수 있고, 십의 자리 숫자 = %d − %d − 백 − 일 이 0~9이며 네 숫자가 모두 다른 경우를 찾으면 %s. "
                      "(2) 가장 작은 수 %d에서 100씩 뛰어 세면 %d번째에 %s 되어 처음으로 %d보다 커진다." % (th, cand, s, th, ", ".join(map(str, sol)), big, k, jo(big + 100 * k, "이", "가"), T),
                keyPoints=["천의 자리 %d" % th, "(백, 일) 후보", "(1) %s" % ", ".join(map(str, sol)), "(2) %d번" % k],
                rubric=[{"text": "천의 자리 숫자가 %d임을 앎" % th, "points": 2}, {"text": "백의 자리·일의 자리 숫자의 가능한 짝을 찾고 십의 자리 숫자를 구함", "points": 4},
                        {"text": "(1) 조건에 맞는 수 %s 빠짐없이 구함" % jo(sol[-1], "을", "를").join([", ".join(map(str, sol[:-1])) + (", " if len(sol) > 1 else ""), ""]), "points": 3},
                        {"text": "(2) %d에서 100씩 뛰어 세어 %d번째에 %d" % (big, k, big + 100 * k), "points": 5}],
                topic="조건에 맞는 수와 뛰어 세기", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
