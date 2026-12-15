#!/usr/bin/env python3
"""초4-09 길이·시간·들이와 무게 — ③ 응용·심화 학교 시험형 20회분.
mm·cm·m·km, 시·분·초(시각과 시간의 덧셈·뺄셈), L·mL, kg·g. 모든 값은 가장 작은 단위(mm, 초, mL, g)의 정수로 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
import re


# ---- 정답 번호가 ③에 몰리지 않게 (common.mc 는 정답보다 작은/큰 오답 후보가 모자라면 자리를 가운데로 당긴다) ----
_mc_common = mc


def mc(r, ans, wrong, **kw):
    """오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 준다. 앞의 후보(실수 유형 오답)가 먼저 쓰이고, 모자랄 때만 쓰인다."""
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0 or ans <= 0]
    return _mc_common(r, ans, wrong, **kw)

META = dict(unit="e34-meas", tag="초4-09", title="길이·시간·들이와 무게", grade="초4")


def J(x, pair):
    t = str(x)
    a, b = pair.split("/")
    c = t[-1]
    if "가" <= c <= "힣":
        jong = (ord(c) - 0xAC00) % 28
        bat, rieul = jong != 0, jong == 8
    elif c.isalpha():                    # m, g, L, mL 등 — 읽는 소리(미터, 그램, 리터)
        bat, rieul = {"m": (False, False), "g": (True, False), "L": (False, False)}.get(c, (False, False))
    else:
        n = int(re.sub(r"[^0-9]", "", t) or 0)
        bat = n % 10 == 0 or n % 10 in (1, 3, 6, 7, 8)
        rieul = n % 10 != 0 and n % 10 in (1, 7, 8)
    if a == "으로":
        return t + ("로" if (not bat or rieul) else "으로")
    return t + (a if bat else b)


def shuf(r, ans, wrong):
    opts = [ans]
    for w in wrong:
        if w not in opts and len(opts) < 5:
            opts.append(w)
    assert len(opts) == 5, (ans, wrong)
    r.shuffle(opts)
    return [str(o) for o in opts], str(opts.index(ans) + 1)


def two(v, big, small, k):
    """v(작은 단위) → '2km 30m' 꼴. 0인 부분은 뺀다."""
    a, b = divmod(v, k)
    if a and b:
        return "%d%s %d%s" % (a, big, b, small)
    return "%d%s" % (a, big) if a else "%d%s" % (b, small)


def km(v): return two(v, "km", "m", 1000)
def lml(v): return two(v, "L", "mL", 1000)
def kgg(v): return two(v, "kg", "g", 1000)
def cmm(v): return two(v, "cm", "mm", 10)


def hms(s):
    h, m, c = s // 3600, s % 3600 // 60, s % 60
    out = []
    if h: out.append("%d시간" % h)
    if m: out.append("%d분" % m)
    if c: out.append("%d초" % c)
    return " ".join(out)


def clock(s):
    """하루 중 초 → '오후 2시 5분 30초' (12시간제, 12시대는 '낮 12시 ○분', 0시대는 '밤 12시 ○분')"""
    s %= 86400
    h, m, c = s // 3600, s % 3600 // 60, s % 60
    ap = "오전" if h < 12 else "오후"
    if h == 12:
        ap = "낮"          # 12시대는 '오후 12시'가 아니라 '낮 12시'
    elif h == 0:
        ap = "밤"          # 0시대는 '밤 12시'
    hh = h % 12
    if hh == 0:
        hh = 12
    if m == 0 and c == 0:
        return "%s %d시" % (ap, hh)
    # '12분 0초', '0분 5초'처럼 0인 부분은 쓰지 않는다
    return "%s %d시" % (ap, hh) + (" %d분" % m if m else "") + (" %d초" % c if c else "")


def mcs(r, ans, wrong, fmt):
    """값(정수) 보기를 fmt 로 표기, 작은 값부터. 정답 자리는 ①~⑤에 고르게(문제 내용으로 정함)."""
    import zlib
    cands = list(dict.fromkeys(w for w in wrong if w != ans and w > 0))
    step = min([abs(w - ans) for w in cands] or [100])
    lows = [c for c in cands if c < ans] + [ans - step * k for k in range(1, 9) if ans - step * k > 0 and ans - step * k not in cands]
    highs = [c for c in cands if c > ans] + [ans + step * k for k in range(1, 9) if ans + step * k not in cands]
    t = zlib.crc32(repr((ans, list(wrong))).encode()) % 5
    t = min(t, len(lows))
    opts = sorted(lows[:t] + [ans] + highs[:4 - t])
    sh = [fmt(o) for o in opts]
    assert len(set(sh)) == 5
    return sh, str(opts.index(ans) + 1)


# ------------------------------------------------------------------ 선택형
def q1(r):
    kind = r.choice(["km", "L", "kg"])
    a, b = r.randint(2, 9), r.choice([r.randint(10, 99), r.randint(101, 999)])
    v = 1000 * a + b
    big, small = {"km": ("km", "m"), "L": ("L", "mL"), "kg": ("kg", "g")}[kind]
    ans = v
    wrong = [int("%d%d" % (a, b)), 100 * a + b, 1000 * a + b * 10 if b < 100 else 10000 * a + b, 10000 * a + b, 1000 * (a + 1) + b]
    ch, an = mc(r, ans, wrong, lo=0)
    return dict(type="mc", prompt="□ 안에 알맞은 수는 얼마입니까?\n%d%s %d%s = □%s" % (a, big, b, small, small), choices=ch, answer=an,
                why="1%s = 1000%s이므로 %d%s = %d%s, %d + %d = %d." % (big, small, a, big, 1000 * a, small, 1000 * a, b, v), topic="단위 바꾸기", level="하")


def q2(r):
    a, b = r.randint(2, 9), r.randint(10, 59)
    s = 60 * a + b
    wrong = [100 * a + b, 10 * a + b, 60 * a, s + 60, s - 10]
    ch, an = mc(r, s, wrong, lo=0)
    return dict(type="mc", prompt="%d분 %d초는 몇 초입니까?" % (a, b), choices=[c + "초" for c in ch], answer=an,
                why="1분 = 60초이므로 %d분 = %d초, %d + %d = %d(초)." % (a, 60 * a, 60 * a, b, s), topic="시간의 단위", level="하")


def q3(r):
    a, b = r.randint(3, 15), r.randint(1, 9)
    v = 10 * a + b
    kind = r.choice(["cm→mm", "mm→cm"])
    if kind == "cm→mm":
        ans = v
        ch, an = mc(r, ans, [a * 100 + b, a + b, int("%d0%d" % (a, b)), v + 10, v - 1], lo=0)
        return dict(type="mc", prompt="%dcm %dmm는 몇 mm입니까?" % (a, b), choices=[c + "mm" for c in ch], answer=an,
                    why="1cm = 10mm이므로 %d + %d = %d(mm)." % (10 * a, b, v), topic="mm 단위", level="하")
    ans = cmm(v)
    wrong = [cmm(v + 10 * r.choice([1, -1])), "%dcm %dmm" % (b, a) if a < 10 and a != b else "%dcm %dmm" % (a + 1, b),
             "%dcm %dmm" % (a // 10 or 1, a % 10 * 10 + b) if False else "%dcm %dmm" % (a, b + 1 if b < 9 else b - 1), "%dcm" % v, "%dcm %dmm" % (a * 10, b)]
    ch, an = shuf(r, ans, wrong)
    return dict(type="mc", prompt="%dmm는 몇 cm 몇 mm입니까?" % v, choices=ch, answer=an,
                why="10mm = 1cm이므로 %dmm = %dcm %dmm." % (v, a, b), topic="mm 단위", level="하")


def q4(r):
    st = r.randint(7, 15) * 3600 + r.randint(10, 59) * 60 + r.randint(10, 59)
    du = r.randint(1, 3) * 3600 + r.randint(10, 59) * 60 + r.randint(10, 59)
    if (st % 60 + du % 60) < 60 or (st % 3600 // 60 + du % 3600 // 60) < 60:
        return q4(r)
    ans = clock(st + du)
    # 받아올림을 하지 않은 실수, 100으로 받아올림한 실수 등
    h1, m1, s1 = st // 3600, st % 3600 // 60, st % 60
    h2, m2, s2 = du // 3600, du % 3600 // 60, du % 60
    noc = clock((h1 + h2) * 3600 + (m1 + m2) % 60 * 60 + (s1 + s2) % 60)
    wrong = [clock(st + du - 60), clock(st + du + 60), clock(st + du - 3600), noc, clock(st + du + 3600)]
    ch, an = shuf(r, ans, wrong)
    return dict(type="mc", prompt="민호는 %s에 책을 읽기 시작하여 %s 동안 읽었습니다. 책 읽기를 마친 시각은 언제입니까?" % (clock(st), hms(du)),
                choices=ch, answer=an, why="초끼리, 분끼리, 시끼리 더하고 60초 = 1분, 60분 = 1시간으로 받아올리면 %s." % ans, topic="시각과 시간의 덧셈", level="하")


def q5(r):
    a = r.randint(1, 4) * 1000 + r.randint(300, 950)
    b = r.randint(1, 3) * 1000 + r.randint(200, 950)
    op = r.choice(["+", "−"])
    if op == "+":
        if a % 1000 + b % 1000 < 1000:
            return q5(r)
        ans = a + b
        wrong = [ans - 1000, ans + 1000, ans - 100, ans + 100, (a // 1000 + b // 1000) * 1000 + (a % 1000 + b % 1000) % 1000]
    else:
        if a <= b or a % 1000 >= b % 1000:
            if a <= b:
                a, b = b + 1000, a
            if a % 1000 >= b % 1000:
                return q5(r)
        ans = a - b
        wrong = [ans + 1000, (a // 1000 - b // 1000) * 1000 + (b % 1000 - a % 1000), ans - 100, ans + 100, ans - 1000]
    kind = r.choice(["L", "kg"])
    f = lml if kind == "L" else kgg
    ch, an = mcs(r, ans, wrong, f)
    return dict(type="mc", prompt="계산 결과는 얼마입니까?\n%s %s %s" % (f(a), op, f(b)), choices=ch, answer=an,
                why="1%s = %s 받아올림·받아내림하여 계산하면 %s." % (kind, J("1000" + ("mL" if kind == "L" else "g"), "으로/로"), f(ans)), topic="들이와 무게의 덧셈과 뺄셈", level="중")


def q6(r):
    a = r.randint(2, 5)
    x, y = r.sample(range(1, 10), 2)
    cands = [a * 1000 + 10 * x + y, a * 1000 + 100 * x + y, a * 1000 + 100 * x + 10 * y, a * 1000 + 100 * y + 10 * x,
             a * 1000 + 10 * y + x, (a - 1) * 1000 + 900 + 10 * x + y, a * 1000 + 100 * y + x]
    vals = r.sample(sorted(set(cands)), 5)
    heavy = r.choice([True, False])
    t = max(vals) if heavy else min(vals)
    shown = [kgg(v) if r.random() < .5 else "%dg" % v for v in vals]
    assert len(set(shown)) == 5
    ans = shown[vals.index(t)]
    return dict(type="mc", prompt="다음 중 가장 %s 것은 어느 것입니까?" % ("무거운" if heavy else "가벼운"), choices=shown, answer=str(shown.index(ans) + 1),
                why="모두 g으로 나타내면 %s이므로 %s." % (", ".join("%dg" % v for v in vals), ans), topic="무게 비교", level="중")


def q7(r):
    a = r.randint(1, 3) * 1000 + r.randint(100, 900)
    b = r.randint(500, 1900)
    direct = r.randint(max(a, b) + 100, a + b - 200)
    ans = a + b - direct
    wrong = [a + b, a - b if a > b else b - a, ans + 100, ans + 1000, direct - a]
    ch, an = mc(r, ans, [w for w in wrong if w > 0], lo=0)
    return dict(type="mc", prompt="집에서 학교까지는 %s, 학교에서 도서관까지는 %s입니다. 집에서 도서관까지 바로 가는 길은 %s입니다. 학교를 거쳐 가는 길은 바로 가는 길보다 몇 m 더 멉니까?" % (km(a), km(b), km(direct)),
                choices=[c + "m" for c in ch], answer=an, why="거쳐 가는 길 %s = %dm. %d − %d = %d(m)." % (km(a + b), a + b, a + b, direct, ans), topic="길이의 덧셈과 뺄셈", level="중")


def q8(r):
    du = r.randint(1, 2) * 3600 + r.randint(5, 55) * 60 + r.randint(5, 55)
    end = r.randint(13, 18) * 3600 + r.randint(0, 50) * 60 + r.randint(0, 50)
    if end % 60 >= du % 60 or end % 3600 // 60 >= du % 3600 // 60:
        return q8(r)
    st = end - du
    ans = clock(st)
    wrong = [clock(st + 60), clock(st - 60), clock(end + du), clock(st + 3600), clock(st - 3600)]
    ch, an = shuf(r, ans, wrong)
    return dict(type="mc", prompt="영화가 %s 동안 상영되어 %s에 끝났습니다. 영화가 시작한 시각은 언제입니까?" % (hms(du), clock(end)), choices=ch, answer=an,
                why="끝난 시각 − 걸린 시간: 받아내림 1분 = 60초, 1시간 = 60분으로 계산하면 %s." % ans, topic="시각과 시간의 뺄셈", level="중")


def q9(r):
    start = r.randint(3, 5) * 1000 + r.randint(0, 9) * 100
    cup = r.choice([150, 250, 350, 450, 300, 400])
    k = r.randint(2, 4)
    add = r.randint(1, 2) * 1000 + r.randint(1, 9) * 100 + r.choice([0, 50])
    ans = start - cup * k + add
    assert ans > 0
    wrong = [start - cup + add, start - cup * k - add if start - cup * k - add > 0 else ans + 1000, ans + cup, ans - cup, start + cup * k - add]
    ch, an = mcs(r, ans, [w for w in wrong if w > 0 and w != ans], lml)
    return dict(type="mc", prompt="물통에 물이 %s 들어 있습니다. 이 물통에서 %dmL씩 %d번 덜어 낸 다음, 물을 %s 더 부었습니다. 지금 물통에 들어 있는 물은 얼마입니까?" % (lml(start), cup, k, lml(add)),
                choices=ch, answer=an, why="%s − %dmL × %d = %s, 여기에 %s를 더하면 %s." % (lml(start), cup, k, lml(start - cup * k), lml(add), lml(ans)), topic="들이의 계산", level="상")


def q10(r):
    a = r.randint(150, 320)
    d = r.choice([60, 80, 100, 120, 150])
    na, nb = r.choice([(4, 3), (3, 2), (5, 2), (2, 3), (3, 4)])
    tot = na * a + nb * (a + d)
    wrong = [a + d, (tot - nb * d) // (na + nb) + 10, tot // (na + nb), a - d if a > d else a + 2 * d, (tot + nb * d) // (na + nb)]
    ch, an = mc(r, a, [w for w in wrong if w > 0], lo=0)
    return dict(type="mc", prompt="무게가 같은 사과 %d개와 무게가 같은 배 %d개의 무게를 모두 재었더니 %s이었습니다. 배 한 개는 사과 한 개보다 %dg 더 무겁다면, 사과 한 개의 무게는 몇 g입니까?" % (na, nb, kgg(tot), d),
                choices=[c + "g" for c in ch], answer=an,
                why="배를 사과로 바꾸면 %dg씩 가벼워지므로 사과 %d개 = %d − %d = %d(g), 한 개 %dg." % (d, na + nb, tot, nb * d, tot - nb * d, a), topic="무게 문제 해결", level="상")


def q11(r):
    sec = r.randint(15, 50)
    mode = r.choice(["빨라", "느려"])
    days = r.randint(3, 9)
    base = r.choice([9, 10, 8]) * 3600
    diff = sec * days
    ans_s = base + diff if mode == "빨라" else base - diff
    ans = clock(ans_s)
    wrong = [clock(base - diff if mode == "빨라" else base + diff), clock(ans_s + sec), clock(ans_s - sec), clock(base + (diff if mode == "빨라" else -diff) + 60), clock(base + sec * 10 * (1 if mode == "빨라" else -1))]
    ch, an = shuf(r, ans, [w for w in wrong if w != ans] + [clock(ans_s + 120)])
    return dict(type="mc", prompt="하루에 %d초씩 %s지는 시계가 있습니다. 이 시계를 %s에 정확하게 맞추어 놓았습니다. %d일 후 %s에 이 시계가 가리키는 시각은 언제입니까?" % (sec, mode, clock(base), days, clock(base)),
                choices=ch, answer=an, why="%d일 동안 %d초 × %d = %d초 = %s %s집니다 → %s." % (days, sec, days, diff, hms(diff), mode, ans), topic="시간의 활용", level="상")


def q12(r):
    L = r.randint(8, 25) * 10 + r.randint(1, 9)        # mm
    n = r.choice([3, 4])
    o = r.randint(5, 25)
    if o % 10 == 0:
        o += 3
    ans = L * n - o * (n - 1)
    wrong = [L * n, L * n - o * n, L * n - o, ans + 10, ans - 10, ans + 20]
    ch, an = mcs(r, ans, wrong, cmm)
    return dict(type="mc", prompt="길이가 %s인 색 테이프 %d장을 %s씩 겹치게 한 줄로 이어 붙였습니다. 이어 붙인 색 테이프의 전체 길이는 얼마입니까?" % (cmm(L), n, cmm(o)),
                choices=ch, answer=an, why="%d장의 길이 %s에서 겹친 %d군데 %s를 빼면 %s." % (n, cmm(L * n), n - 1, cmm(o * (n - 1)), cmm(ans)), topic="길이의 활용", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    h, m, s = r.randint(1, 2), r.randint(5, 55), r.randint(5, 55)
    ans = h * 3600 + m * 60 + s
    return dict(type="short", prompt="%d시간 %d분 %d초는 모두 몇 초인지 구하시오." % (h, m, s), answer=str(ans), accept=["%d초" % ans], unit="초",
                why="1시간 = 3600초, 1분 = 60초 → %d + %d + %d = %d." % (h * 3600, m * 60, s, ans), topic="시간의 단위", level="중")


def s14(r):
    tot = r.randint(2, 3) * 1000
    a = r.randint(4, 9) * 50 + r.choice([0, 20, 30])
    d = r.randint(3, 15) * 10
    b = a - d
    ans = tot - a - b
    assert ans > 0
    drink = r.choice(["주스", "우유", "물"])
    prompt = "%s %dL가 있었습니다. 형이 %dmL를 마셨고, 동생은 형보다 %dmL 적게 마셨습니다. 남은 %s 몇 mL인지 구하시오. (풀이 과정을 쓰시오.)" % (drink, tot // 1000, a, d, J(drink, "은/는"))
    return dict(type="essay", prompt=prompt, answer="%dmL" % ans, h=40,
                model="동생이 마신 양 %d − %d = %d(mL). %dL = %dmL이므로 남은 양은 %d − %d − %d = %d(mL)." % (a, d, b, tot // 1000, tot, tot, a, b, ans),
                keyPoints=["동생 %dmL" % b, "%dL = %dmL" % (tot // 1000, tot), "답 %dmL" % ans],
                rubric=[{"text": "동생이 마신 양 %dmL를 구함" % b, "points": 3}, {"text": "%dL = %dmL로 바꾸어 남은 양의 식을 세움" % (tot // 1000, tot), "points": 3},
                        {"text": "남은 양 %dmL (%s)" % (ans, lml(ans)), "points": 2}],
                topic="들이의 덧셈과 뺄셈", level="중상")


def s15(r):
    st = r.randint(8, 11) * 3600 + r.randint(10, 55) * 60 + r.randint(10, 55)
    du = r.randint(1, 3) * 3600 + r.randint(10, 55) * 60 + r.randint(10, 55)
    arr = st + du
    if st % 60 + du % 60 <= 60 or arr >= 15 * 3600:
        return s15(r)
    T = (arr // 3600 + r.randint(2, 3)) * 3600        # (2)의 답이 1시간을 넘게(몇 시간 몇 분 몇 초)
    left = T - arr
    prompt = ("기차가 %s에 출발하여 %s 동안 달려서 도착하였습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n(1) 기차가 도착한 시각을 구하시오.\n(2) 기차가 도착한 시각부터 %s까지는 몇 시간 몇 분 몇 초인지 구하시오."
              % (clock(st), hms(du), clock(T).replace(" 0분 0초", "")))
    return dict(type="essay", prompt=prompt, answer="(1) %s (2) %s" % (clock(arr), hms(left)), h=46,
                model="(1) %s + %s = %s (60초 = 1분, 60분 = 1시간으로 받아올림). (2) %s − %s = %s." % (clock(st), hms(du), clock(arr), clock(T), clock(arr), hms(left)),
                keyPoints=["도착 %s" % clock(arr), "%s" % hms(left)],
                rubric=[{"text": "(1) 시각과 시간의 덧셈을 같은 단위끼리 하고 받아올림함", "points": 3}, {"text": "(1) %s" % clock(arr), "points": 2},
                        {"text": "(2) 시각과 시각의 뺄셈을 받아내림하여 계산함", "points": 2}, {"text": "(2) %s" % hms(left), "points": 3}],
                topic="시각과 시간의 계산", level="상")


def s16(r):
    while True:
        box = r.randint(2, 9) * 50 + r.choice([0, 20, 30])
        bead = r.randint(4, 16) * 10 + r.choice([0, 5])
        n1, n2 = r.randint(3, 8), None
        n2 = n1 + r.randint(2, 6)
        w1, w2 = box + bead * n1, box + bead * n2
        lim = (w2 // 1000 + 1) * 1000
        k = -(-(lim - w2 + 1) // bead)           # 더 넣어서 처음으로 lim 보다 무거워지는 개수
        if w1 > 1000 and 2 <= k <= 15:
            break
    assert w2 + bead * k > lim >= w2 + bead * (k - 1)
    prompt = ("빈 상자에 무게가 같은 구슬 %d개를 넣고 무게를 재었더니 %s이었고, 구슬 %d개를 넣고 재었더니 %s이었습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 구슬 한 개의 무게와 빈 상자의 무게를 각각 구하시오.\n(2) 구슬 %d개가 들어 있는 상자에 구슬을 적어도 몇 개 더 넣어야 상자 전체의 무게가 %s보다 무거워지는지 구하시오.") % (
        n1, kgg(w1), n2, kgg(w2), n2, kgg(lim))
    return dict(type="essay", prompt=prompt, answer="(1) 구슬 %dg, 상자 %dg (2) %d개" % (bead, box, k), h=62,
                model="(1) 구슬 %d개의 무게가 %s − %s = %dg이므로 구슬 1개는 %dg. 빈 상자는 %d − %d × %d = %d(g). (2) %d − %d = %d(g)보다 더 무거워져야 하므로 %dg씩 %d개를 넣으면 %dg으로 처음 넘는다. %d개." % (
                    n2 - n1, kgg(w2), kgg(w1), w2 - w1, bead, w1, bead, n1, box, lim, w2, lim - w2, bead, k, bead * k, k),
                keyPoints=["구슬 %d개 = %dg" % (n2 - n1, w2 - w1), "구슬 1개 %dg" % bead, "빈 상자 %dg" % box, "%d개" % k],
                rubric=[{"text": "(1) 두 무게의 차 %dg이 구슬 %d개의 무게임을 앎" % (w2 - w1, n2 - n1), "points": 3}, {"text": "(1) 구슬 한 개 %dg" % bead, "points": 2},
                        {"text": "(1) 빈 상자 %dg" % box, "points": 3}, {"text": "(2) 더 넣어야 하는 무게가 %dg보다 커야 함을 앎" % (lim - w2), "points": 3},
                        {"text": "(2) %d개" % k, "points": 3}],
                topic="무게의 활용", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
