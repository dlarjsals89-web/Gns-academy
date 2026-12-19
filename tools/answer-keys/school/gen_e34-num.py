#!/usr/bin/env python3
"""초4-01 큰 수(2022 개정 초4-1 1단원: 만·억·조, 자릿값, 뛰어 세기, 크기 비교) — ③ 응용·심화 학교 시험형(선택 12 + 서답 1 + 서술 3) 20회분.
2026-12-20 현행 맞춤: 예전 「네 자리 수」 16문항 유형은 그대로 두고 수의 범위를 만·억·조로 올렸다.
모든 정답은 코드로 계산하고, 조건에 맞는 수·개수는 전수 조사로 한 번 더 확인한다."""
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

META = dict(unit="e34-num", tag="초4-01", title="큰 수", grade="초4")
PN = ["일", "십", "백", "천", "만", "십만", "백만", "천만", "억", "십억", "백억", "천억", "조", "십조", "백조", "천조"]
G4 = ["", "만", "억", "조"]


def han(n):
    """3억 4000만 25 꼴(네 자리씩 끊어 만·억·조)"""
    n = int(n)
    if n == 0:
        return "0"
    parts, i = [], 0
    while n:
        g = n % 10000
        if g:
            parts.append("%d%s" % (g, G4[i]))
        n //= 10000; i += 1
    return " ".join(reversed(parts))


def _bat(n):
    """수를 읽은 끝소리에 받침이 있나(ㄹ 받침 여부도) → (받침, ㄹ받침)"""
    s = str(int(n)); z = len(s) - len(s.rstrip("0"))
    if z == 0:
        d = int(s[-1]); return d in (0, 1, 3, 6, 7, 8), d in (1, 7, 8)
    if z % 4 == 0 and z // 4 == 3:          # …조
        return False, False
    return True, False                      # 십·백·천·만·억


def jo(n, a, b):
    """jo(4, "이", "가") → "4가", 큰 수는 끝을 십·백·천·만·억·조로 읽어 받침을 본다"""
    return "%d%s" % (int(n), a if _bat(n)[0] else b)


def hjo(n, a, b):
    """han 표기 뒤 조사"""
    return "%s%s" % (han(n), a if _bat(n)[0] else b)


def ro(n):
    bat, rieul = _bat(n)
    return "%d%s" % (int(n), "으로" if bat and not rieul else "로")


def digits(n):
    return [int(c) for c in str(n)]


def from_digits(ds):
    return int("".join(map(str, ds)))


def cards_txt(cs):
    return ", ".join(map(str, cs[:-1])) + ", " + jo(cs[-1], "을", "를")


# ------------------------------------------------------------------ 선택형
def q1(r):
    ds = r.sample(range(1, 10), 9)          # 아홉 자리 수, 숫자가 모두 다름
    n = from_digits(ds)
    k = r.randint(4, 8)                     # 만 ~ 억의 자리
    d = ds[8 - k]
    ans = d * 10 ** k
    wrong = [d * 10 ** j for j in range(3, 10) if j != k] + [d * 10 ** k * 10, d + 10 ** k]
    pool = [d * 10 ** j for j in range(3, 10) if j != k] + [ds[8 - j] * 10 ** j for j in range(4, 9) if j != k]
    ch, a = mc(r, ans, wrong, lo=0, pool=[w for w in dict.fromkeys(pool) if w != ans and w > 0])
    return dict(type="mc", prompt="%d에서 숫자 %s 나타내는 값은 얼마입니까?" % (n, jo(d, "이", "가")), choices=ch, answer=a,
                why="%s %s의 자리 숫자이므로 %d(%s)%s 나타냅니다." % (jo(d, "은", "는"), PN[k], ans, han(ans), "을" if _bat(ans)[0] else "를"), topic="큰 수의 자릿값", level="하")


def q2(r):
    a, b, c = r.randint(2, 99), r.randint(11, 999), r.randint(1, 99)    # 만의 자리 묶음에 0이 끼는 수
    ans = a * 10 ** 8 + b * 10 ** 4 + c
    wrong = [int("%d%d%d" % (a, b, c)), a * 10 ** 8 + b * 10 ** 5 + c, a * 10 ** 8 + b * 10 ** 4 + c * 10, a * 10 ** 9 + b * 10 ** 4 + c,
             a * 10 ** 7 + b * 10 ** 4 + c, a * 10 ** 8 + b * 10 ** 3 + c]
    ch, an = mc(r, ans, wrong, lo=0, pool=[w for w in wrong if w != ans])
    return dict(type="mc", prompt="억이 %d개, 만이 %d개, 일이 %d개인 수는 얼마입니까?" % (a, b, c), choices=ch, answer=an,
                why="%d억 %d만 %d이므로 네 자리씩 끊어 빈 자리에 0을 쓰면 %d입니다." % (a, b, c, ans), topic="큰 수 쓰기", level="하")


def q3(r):
    step = r.choice([10 ** 5, 10 ** 6, 10 ** 7, 10 ** 8, 10 ** 9])
    s = r.randint(10, 99) * step * 10 + r.randint(0, 9) * step + r.randint(0, 9) * step // 10
    k = r.randint(3, 5)
    ans = s + step * k
    other = step * 10
    wrong = [s + other * k, s + step // 10 * k, s + step * (k - 1), s + step * (k + 1), s - step * k]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="%d에서 %s씩 %d번 뛰어 센 수는 얼마입니까?" % (s, han(step), k), choices=ch, answer=a,
                why="%s씩 %d번은 %s만큼 커지므로 %d + %d = %d입니다." % (han(step), k, han(step * k), s, step * k, ans), topic="큰 수 뛰어 세기", level="하")


def q4(r):
    while True:
        cards = sorted(r.sample(range(0, 10), 8))
        if cards[0] == 0:
            break
    nz = sorted(cards)
    ans = from_digits([nz[1], 0] + nz[2:])
    perms = sorted(from_digits(p) for p in itertools.permutations(cards) if p[0] != 0)
    assert perms[0] == ans
    wrong = [from_digits(nz[1:]), perms[1], perms[2], from_digits(nz[1:] + [0]), perms[-1], perms[3]]
    ch, a = mc(r, ans, wrong, lo=0, pool=[w for w in wrong if w != ans])
    return dict(type="mc", prompt="숫자 카드 %s 한 번씩만 사용하여 여덟 자리 수를 만들려고 합니다. 만들 수 있는 가장 작은 여덟 자리 수는 얼마입니까?" % cards_txt(r.sample(cards, 8)),
                choices=ch, answer=a, why="0은 천만의 자리에 올 수 없으므로 천만의 자리에 %d, 그다음 자리에 0을 놓고 나머지를 작은 수부터 놓으면 %d입니다." % (nz[1], ans),
                topic="수 카드로 큰 수 만들기", level="하")


def q5(r):
    a, b, c = r.randint(2, 6), r.randint(11, 18), r.randint(12, 25)
    ans = 10 ** 6 * a + 10 ** 5 * b + 10 ** 4 * c
    wrong = [10 ** 6 * a + 10 ** 5 * (b % 10) + 10 ** 4 * c, 10 ** 6 * a + 10 ** 5 * b + 10 ** 4 * (c % 10), 10 ** 6 * a + 10 ** 5 * (b % 10) + 10 ** 4 * (c % 10),
             ans + 10 ** 6, ans + 10 ** 5, ans - 10 ** 5]
    ch, an = mc(r, ans, wrong, lo=0, fmt=lambda v: han(v) + " 원", pool=[w for w in wrong if w != ans])
    return dict(type="mc", prompt="어느 가게의 금고에는 100만 원짜리 수표 %d장, 10만 원짜리 수표 %d장, 만 원짜리 지폐 %d장이 들어 있습니다. 금고에 들어 있는 돈은 모두 얼마입니까?" % (a, b, c),
                choices=ch, answer=an,
                why="%d만 원 + %d만 원 + %d만 원 = %d만 원(%d원)입니다." % (100 * a, 10 * b, c, ans // 10 ** 4, ans), topic="큰 수와 돈", level="중")


def q6(r):
    while True:
        L = r.choice([7, 8, 9])
        k = r.randint(1, 3)                 # 빈칸 자리: 왼쪽에서 2~4번째
        left = digits(r.randint(10 ** (L - 1), 10 ** L - 1))
        right = list(left)
        right[k] = r.randint(1, 8)
        for j in range(k + 1, L):
            right[j] = r.randint(0, 9)
        sign = r.choice(["<", ">"])
        R = from_digits(right)
        good = []
        for x in range(10):
            Lv = list(left); Lv[k] = x
            v = from_digits(Lv)
            if (v < R) if sign == "<" else (v > R):
                good.append(x)
        if 2 <= len(good) <= 8 and left[0] != 0:
            break
    show = "".join("□" if j == k else str(left[j]) for j in range(L))
    ans = len(good)
    wrong = [ans - 1, ans + 1, ans - 2, ans + 2, 10 - ans]
    ch, a = mc(r, ans, wrong, lo=0, hi=10, fmt=lambda v: "%d개" % v)
    return dict(type="mc", prompt="0부터 9까지의 숫자 중에서 □ 안에 들어갈 수 있는 숫자는 모두 몇 개입니까?\n%s %s %d" % (show, sign, R),
                choices=ch, answer=a,
                why="자리 수가 같으므로 높은 자리부터 비교합니다. □에 0부터 9까지 넣어 보면 알맞은 숫자는 %s → %d개입니다." % (", ".join(map(str, good)), ans), topic="큰 수의 크기 비교", level="중")


def q7(r):
    step = r.choice([10 ** 6, 10 ** 7, 10 ** 8])
    end = r.randint(10, 99) * step * 10 + r.randint(0, 9) * step + r.randint(1, 9) * step // 10
    k = r.randint(3, 5)
    ans = end - step * k
    other = step * 10 if r.random() < .5 else step // 10
    wrong = [end + step * k, end - step * (k - 1), end - step * (k + 1), end - other * k, end - step]
    ch, a = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="어떤 수에서 %s씩 커지게 %d번 뛰어 세었더니 %s 되었습니다. 어떤 수는 얼마입니까?" % (han(step), k, jo(end, "이", "가")), choices=ch, answer=a,
                why="%d에서 거꾸로 %s씩 %d번 뛰어 세면 %d입니다." % (end, han(step), k, ans), topic="거꾸로 뛰어 세기", level="중")


def all5():
    return range(10000, 100000)


def clue_set(r):
    """조건 5개로 하나뿐인 다섯 자리 수 — 10000~99999 전수 조사로 확인"""
    for _ in range(500):
        a = r.randint(2, 8)
        b = a + r.choice([-2, -1, 1, 2])
        if not 0 <= b <= 9:
            continue
        c, o = r.randint(0, 9), r.randint(0, 9)
        s = r.randint(15, 32)
        t = s - a - b - c - o
        if not 0 <= t <= 9:
            continue
        n = from_digits([a, b, c, t, o])
        db = b - a
        conds = [
            ("다섯 자리 수이고, 만의 자리 숫자는 %d보다 크고 %d보다 작습니다." % (a - 1, a + 1), lambda d: len(d) == 5 and a - 1 < d[0] < a + 1),
            ("천의 자리 숫자는 만의 자리 숫자보다 %d %s." % (abs(db), "큽니다" if db > 0 else "작습니다"), lambda d: d[1] - d[0] == db),
            ("백의 자리 숫자는 %d입니다." % c, lambda d: d[2] == c),
            ("일의 자리 숫자는 %d입니다." % o, lambda d: d[4] == o) if r.random() < .5 or o == 0 else
            ("일의 자리 숫자는 %d보다 크고 %d보다 작습니다." % (o - 1, o + 1), lambda d: o - 1 < d[4] < o + 1),
            ("각 자리 숫자를 모두 더하면 %d입니다." % s, lambda d: sum(d) == s),
        ]
        sols = [m for m in all5() if all(cd[1](digits(m)) for cd in conds)]
        if sols == [n]:
            return n, conds, (a, b, c, t, o, s)
    raise AssertionError("조건 만들기 실패")


def q8(r):
    n, conds, (a, b, c, t, o, s) = clue_set(r)
    wrong = [from_digits([a, b, c, o, t]), from_digits([b, a, c, t, o]), n + 10, n - 10, from_digits([a, b, t, c, o]), n + 1000]
    ch, an = mc(r, n, [w for w in wrong if 10000 <= w <= 99999], lo=9999, hi=99999)
    return dict(type="mc", prompt="다음 조건을 모두 만족하는 수는 어느 것입니까?", box={"title": "조건", "lines": [cd[0] for cd in conds]},
                choices=ch, answer=an, why="만의 자리 %d, 천의 자리 %d, 백의 자리 %d, 일의 자리 %d이고 합이 %d이므로 십의 자리는 %d → %d." % (a, b, c, o, s, t, n),
                topic="조건에 맞는 큰 수", level="중")


def q9(r):
    cards = r.sample(range(0, 10), 5)
    perms = sorted({from_digits(p) for p in itertools.permutations(cards) if p[0] != 0})
    big = r.choice([True, False])
    k = r.randint(2, 4)
    lst = perms[::-1] if big else perms
    ans = lst[k - 1]
    wrong = [lst[k - 2], lst[k], lst[k + 1], lst[0]]
    pool = lst[:k + 5] + wrong
    ch, a = mc(r, ans, wrong, lo=0, pool=[w for w in dict.fromkeys(pool) if w != ans])
    return dict(type="mc", prompt="숫자 카드 %s 한 번씩만 사용하여 다섯 자리 수를 만들려고 합니다. 만들 수 있는 수 중에서 %d번째로 %s 수는 얼마입니까?" % (cards_txt(cards), k, "큰" if big else "작은"),
                choices=ch, answer=a, why="%s 수부터 차례로 쓰면 %s, …이므로 %d번째는 %d입니다." % ("큰" if big else "작은", ", ".join(map(str, lst[:k + 1])), k, ans),
                topic="수 카드로 큰 수 만들기", level="중상")


def q10(r):
    while True:
        lo = r.randint(10, 80) * 10000 + r.randint(0, 9) * 1000 + r.randint(0, 9) * 100
        hi = lo + r.randint(6, 20) * 10000 + r.randint(0, 9) * 1000
        th, hu = r.randint(1, 9), r.randint(0, 9)
        par = r.choice(["짝수", "홀수"])
        tail = th * 1000 + hu * 100
        sol = [m for m in range(lo + 1, hi) if m % 10000 == tail and ((m // 10000) % 10 % 2 == 0) == (par == "짝수")]
        if 3 <= len(sol) <= 10 and hi < 10 ** 6:
            break
    ans = len(sol)
    nopar = len([m for m in range(lo + 1, hi) if m % 10000 == tail])
    wrong = [ans - 1, ans + 1, nopar, ans + 2, ans - 2]
    ch, a = mc(r, ans, wrong, lo=0, fmt=lambda v: "%d개" % v)
    return dict(type="mc", prompt="%d보다 크고 %d보다 작은 수 중에서 천의 자리 숫자가 %d, 백의 자리 숫자가 %d, 십의 자리와 일의 자리 숫자가 0이고, 만의 자리 숫자가 %s인 수는 모두 몇 개입니까?" % (lo, hi, th, hu, par),
                choices=ch, answer=a, why="알맞은 수는 %s %d개입니다." % (ro(sol[-1]).join([", ".join(map(str, sol[:-1])) + (", " if len(sol) > 1 else ""), ""]), ans),
                topic="조건에 맞는 수의 개수", level="상")


def q11(r):
    x = r.randint(40, 69) * 10 ** 8 + r.randint(0, 9) * 10 ** 7 + r.randint(0, 9) * 10 ** 6 + r.randint(0, 99) * 10 ** 4
    a, b, c = r.randint(2, 4), r.randint(2, 4), r.randint(3, 6)
    y = x - 10 ** 8 * a - 10 ** 7 * b
    ans = x + 10 ** 6 * c
    wrong = [y + 10 ** 6 * c, x - 10 ** 6 * c, x + 10 ** 5 * c, x + 10 ** 7 * c, x + 10 ** 6 * (c - 1)]
    ch, an = mc(r, ans, wrong, lo=0)
    prompt = "어떤 수에서 1억씩 작아지게 %d번 뛰어 센 다음, 다시 1000만씩 작아지게 %d번 뛰어 세었더니 %s 되었습니다. 어떤 수에서 100만씩 커지게 %d번 뛰어 센 수는 얼마입니까?" % (a, b, jo(y, "이", "가"), c)
    return dict(type="mc", prompt=prompt, choices=ch, answer=an,
                why="거꾸로 생각하면 어떤 수는 %d + %d + %d = %d. %d + %d = %d." % (y, 10 ** 7 * b, 10 ** 8 * a, x, x, 10 ** 6 * c, ans), topic="뛰어 세기의 활용", level="상")


def numline_svg(Ls, Rs, n, k):
    W, x0, x1, y = 290, 20, 270, 30
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="58" viewBox="0 0 %d 58"><g stroke="#000" stroke-width="1">' % (W, W)
    s += '<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (x0 - 8, y, x1 + 8, y)
    for i in range(n + 1):
        xx = x0 + (x1 - x0) * i / n
        s += '<line x1="%.1f" y1="%d" x2="%.1f" y2="%d"/>' % (xx, y - (7 if i in (0, n) else 4), xx, y + (7 if i in (0, n) else 4))
    s += "</g>"
    xk = x0 + (x1 - x0) * k / n
    s += '<text x="%d" y="52" font-size="11" text-anchor="middle">%s</text><text x="%d" y="52" font-size="11" text-anchor="middle">%s</text>' % (x0, Ls, x1, Rs)
    s += '<path d="M%.1f %d l-4 -8 h8 z" fill="#000"/><text x="%.1f" y="12" font-size="11" text-anchor="middle">㉠</text></svg>' % (xk, y - 3, xk)
    return s


def q12(r):
    n, unit = r.choice([(10, 10 ** 7), (5, 2 * 10 ** 7), (4, 25 * 10 ** 6), (10, 10 ** 5), (5, 2 * 10 ** 5), (10, 10 ** 8), (5, 2 * 10 ** 8), (4, 25 * 10 ** 4), (10, 10 ** 10), (5, 2 * 10 ** 11)])
    L = r.randint(1, 8) * unit * n
    R = L + unit * n
    k = r.randint(1, n - 1)
    ans = L + unit * k
    wrong = [L + unit // 10 * k, L + unit * 10 * k, R - unit * k, L + unit * (k + 1), L + unit * (k - 1)]
    ch, a = mc(r, ans, wrong, lo=L, hi=R, fmt=han, pool=[w for w in wrong if L < w <= R and w != ans])
    return dict(type="mc", prompt="수직선에서 %s %s 사이를 %d칸으로 똑같이 나누었습니다. ㉠이 나타내는 수는 얼마입니까?" % (hjo(L, "과", "와"), han(R), n),
                figure=numline_svg(han(L), han(R), n, k), choices=ch, answer=a,
                why="%d칸이 %s이므로 한 칸은 %s입니다. ㉠은 %s에서 %d칸 → %s." % (n, han(R - L), han(unit), han(L), k, han(ans)), topic="수직선과 뛰어 세기", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        cards = r.sample(range(0, 10), 6)
        lead = r.choice([c for c in cards if c != 0])
        hi_lim = r.choice([True, False])
        par = r.choice(["짝수", "홀수"])
        isp = (lambda m: m % 2 == 0) if par == "짝수" else (lambda m: m % 2 == 1)
        nums = {from_digits(p) for p in itertools.permutations(cards, 5) if p[0] != 0}
        if hi_lim:
            cond = lambda m: lead * 10000 < m < lead * 10000 + 10000 and isp(m)
            txt = "%d보다 크고 %d보다 작은 %s" % (lead * 10000, lead * 10000 + 10000, par)
        else:
            cond = lambda m: m > lead * 10000 and isp(m)
            txt = "%d보다 큰 %s" % (lead * 10000, par)
        sol = sorted(m for m in nums if cond(m))
        if 24 <= len(sol) <= 72:
            break
    ans = len(sol)
    groups = {}
    for m in sol:
        groups.setdefault((m // 10000, m % 10), []).append(m)
    assert all(len(v) == 24 for v in groups.values())
    by = ", ".join("%d□□□%d %d개" % (k[0], k[1], len(vs)) for k, vs in sorted(groups.items()))
    return dict(type="short", prompt="숫자 카드 %s 중에서 5장을 골라 한 번씩만 사용하여 다섯 자리 수를 만들려고 합니다. 만들 수 있는 수 중에서 %s는 모두 몇 개인지 구하시오." % (", ".join(map(str, cards)), txt),
                answer=str(ans), accept=["%d개" % ans], unit="개",
                why="만의 자리와 일의 자리 숫자를 먼저 정하고, 남은 카드 4장 중 3장을 천·백·십의 자리에 놓는 방법은 4 × 3 × 2 = 24가지씩: %s → 모두 %d개." % (by, ans),
                topic="수 카드로 큰 수 만들기", level="중상")


def s14(r):
    a, b, c = r.randint(2, 5), r.randint(12, 19), r.randint(13, 29)
    tot = 10 ** 6 * a + 10 ** 5 * b + 10 ** 4 * c
    price = r.choice([7, 8, 9, 10, 12, 15]) * 10 ** 6
    while price <= tot:
        price += 10 ** 6
    need = price - tot
    assert 0 < need
    prompt = ("민준이네 가족은 100만 원짜리 수표 %d장, 10만 원짜리 수표 %d장, 만 원짜리 지폐 %d장을 모았습니다. %s 원짜리 중고 자동차를 사려면 얼마가 더 있어야 하는지 구하시오. (풀이 과정을 쓰시오.)" % (a, b, c, han(price)))
    return dict(type="essay", prompt=prompt, answer="%s 원(%d원)" % (han(need), need), h=40,
                model="10만 원짜리 %d장은 %s 원, 만 원짜리 %d장은 %s 원이므로 모은 돈은 %s 원 + %s 원 + %s 원 = %s 원(%d원). 더 있어야 하는 돈은 %s 원 − %s 원 = %s 원(%d원)." % (
                    b, han(10 ** 5 * b), c, han(10 ** 4 * c), han(10 ** 6 * a), han(10 ** 5 * b), han(10 ** 4 * c), han(tot), tot, han(price), han(tot), han(need), need),
                keyPoints=["10만 원 %d장 = %s 원" % (b, han(10 ** 5 * b)), "만 원 %d장 = %s 원" % (c, han(10 ** 4 * c)), "모은 돈 %s 원" % han(tot), "답 %s 원" % han(need)],
                rubric=[{"text": "10만 원짜리 %d장과 만 원짜리 %d장이 각각 %s 원, %s 원임을 구함" % (b, c, han(10 ** 5 * b), han(10 ** 4 * c)), "points": 3},
                        {"text": "모은 돈이 모두 %s 원(%d원)임을 구함" % (han(tot), tot), "points": 3}, {"text": "더 있어야 하는 돈 %s 원(%d원)" % (han(need), need), "points": 2}],
                topic="큰 수와 돈의 활용", level="중상")


def s15(r):
    while True:
        step = r.choice([2 * 10 ** 5, 5 * 10 ** 5, 10 ** 6, 10 ** 7, 2 * 10 ** 7, 5 * 10 ** 7, 10 ** 8, 2 * 10 ** 6])
        U = 10 ** len(str(step))                         # step 보다 큰 가장 작은 10의 거듭제곱
        if U // step < 5:
            U *= 10
        T = r.randint(2, 9) * U
        j = r.randint(3, 13)
        off = r.randrange(0, step, 10 ** 4)
        s = T - step * j - off
        k = -(-(T - s + 1) // step)
        if 4 <= k <= 15 and s > 0 and s % 10 ** 4 == 0:
            break
    seq = [s + step * i for i in range(4)]
    first = s + step * k
    assert first > T and first - step <= T
    show = "%d, %d, □, %d" % (seq[0], seq[1], seq[3])
    prompt = ("어떤 규칙으로 뛰어 세었습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n%s, …\n(1) 얼마씩 뛰어 세었는지 구하고, □에 알맞은 수를 구하시오.\n"
              "(2) 같은 규칙으로 계속 뛰어 셀 때, 처음으로 %s보다 커지는 수를 구하시오.") % (show, han(T))
    return dict(type="essay", prompt=prompt, answer="(1) %s씩, □ = %d (2) %d" % (han(step), seq[2], first), h=48,
                model="(1) %d − %d = %d(%s)이므로 %s씩 뛰어 세었고 □ = %d + %d = %d. (2) %d에서 %s씩 뛰어 세면 …, %d, %d이므로 처음으로 %s(%d)보다 커지는 수는 %d." % (
                    seq[1], seq[0], step, han(step), han(step), seq[1], step, seq[2], s, han(step), first - step, first, han(T), T, first),
                keyPoints=["%s씩 뛰어 셈" % han(step), "□ = %d" % seq[2], "답 %d" % first],
                rubric=[{"text": "(1) %s(%d)씩 뛰어 센 것을 찾음" % (han(step), step), "points": 3}, {"text": "(1) □ = %d" % seq[2], "points": 2},
                        {"text": "(2) %s보다 커지기 직전의 수 %d까지 차례로 뛰어 셈" % (han(T), first - step), "points": 2}, {"text": "(2) %d" % first, "points": 3}],
                topic="큰 수 뛰어 세기의 규칙", level="상")


def s16(r):
    for _ in range(5000):
        a = r.randint(2, 8)
        m = r.choice([2, 3])
        c = r.randint(0, 9)
        s = r.randint(a + c + 6, a + c + 20)
        sol = [n for n in range(a * 10000, a * 10000 + 10000)
               if digits(n)[1] == m * digits(n)[4] and digits(n)[3] == c and sum(digits(n)) == s and len(set(digits(n))) == 5]
        if 2 <= len(sol) <= 4:
            small = min(sol)
            T = (a + 1) * 10000
            k = -(-(T - small + 1) // 1000)
            if k >= 2:
                break
    else:
        raise AssertionError
    assert small + 1000 * k > T >= small + 1000 * (k - 1)
    prompt = ("다음 조건을 모두 만족하는 다섯 자리 수를 구하려고 합니다. 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "· %d보다 크고 %d보다 작습니다.\n· 천의 자리 숫자는 일의 자리 숫자의 %d배이고, 십의 자리 숫자는 %d입니다.\n· 각 자리 숫자를 모두 더하면 %d이고, 다섯 숫자는 모두 다릅니다.\n"
              "(1) 조건을 모두 만족하는 수를 모두 구하시오.\n(2) (1)에서 구한 수 중 가장 작은 수에서 1000씩 뛰어 셀 때, 몇 번 뛰어 세면 처음으로 %d보다 커지는지 구하시오.") % (a * 10000, T, m, c, s, T)
    pairs = [(m * o, o) for o in range(0, 10) if m * o <= 9]
    cand = ", ".join("천 %d·일 %d" % p for p in pairs[:-1]) + ", " + "천 %d·일 %s" % (pairs[-1][0], jo(pairs[-1][1], "이", "가"))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %d번" % (", ".join(map(str, sol)), k), h=62,
                model="(1) 만의 자리 숫자는 %d, 십의 자리 숫자는 %d. (천, 일)은 %s 될 수 있고, 백의 자리 숫자 = %d − %d − %d − 천 − 일 이 0~9이며 다섯 숫자가 모두 다른 경우를 찾으면 %s. "
                      "(2) 가장 작은 수 %d에서 1000씩 뛰어 세면 %d번째에 %s 되어 처음으로 %d보다 커진다." % (a, c, cand, s, a, c, ", ".join(map(str, sol)), small, k, jo(small + 1000 * k, "이", "가"), T),
                keyPoints=["만의 자리 %d" % a, "(천, 일) 후보", "(1) %s" % ", ".join(map(str, sol)), "(2) %d번" % k],
                rubric=[{"text": "만의 자리 숫자가 %d임을 앎" % a, "points": 2}, {"text": "천의 자리·일의 자리 숫자의 가능한 짝을 찾고 백의 자리 숫자를 구함", "points": 4},
                        {"text": "(1) 조건에 맞는 수 %s 빠짐없이 구함" % jo(sol[-1], "을", "를").join([", ".join(map(str, sol[:-1])) + (", " if len(sol) > 1 else ""), ""]), "points": 3},
                        {"text": "(2) %d에서 1000씩 뛰어 세어 %d번째에 %d" % (small, k, small + 1000 * k), "points": 5}],
                topic="조건에 맞는 수와 뛰어 세기", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
