#!/usr/bin/env python3
"""초5-12 평균 ③ 응용·심화 — 학교 시험형 20회분 생성기 (출제팀 4).
모든 평균은 실제 자료(수의 목록)를 만들어 합 ÷ 개수로 다시 계산해 확인한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *


def mcp(r, ans, wrong, lo=0, hi=None, fmt=None, step=1):
    """수 보기: 학생이 실제로 하는 실수 오답(wrong)을 먼저 쓰고, 모자라는 쪽은 정답 ± step 으로 채운다. 정답 자리는 _bmc 가 고르게 정한다."""
    ok = lambda v: v != ans and (lo is None or v > lo) and (hi is None or v <= hi)
    W = [w for w in dict.fromkeys(wrong) if ok(w)]
    fill = [v for i in range(1, 40) for v in (ans - step * i, ans + step * i) if ok(v)]
    return _bmc(r, ans, W + fill, fmt=fmt, lo=lo, hi=hi)

# ==== 정답 번호를 ①~⑤에 고르게 (B팀 · common.py 는 그대로 두고 이 단원 안에서 감싼다) ====
# 지금까지 가장 덜 나온 번호를 정답 자리로 정하고, 정답보다 작은 오답 k개 · 큰 오답 4−k개를 고른다(앞에 적힌 '실수 유형' 오답이 먼저 쓰인다).
_mc_common = mc
_POS = [0, 0, 0, 0, 0]


def _pick(r, feas):
    feas = list(feas)
    m = min(_POS[k] for k in feas)
    c = [k for k in feas if _POS[k] == m]
    k = r.choice(c) if r is not None else c[0]
    _POS[k] += 1
    return k


def note(an):
    """손으로 짠 보기의 정답 번호도 세어 두어 다른 문항이 균형을 맞추게 한다."""
    _POS[int(an) - 1] += 1
    return an


def bsorted(r, ans, cands, key=lambda v: v):
    """값(또는 key) 순서로 늘어놓는 보기: (보기 5개, 정답 번호)."""
    used, lows, highs = [ans], [], []
    for c in cands:
        if c in used or key(c) == key(ans):
            continue
        used.append(c)
        (lows if key(c) < key(ans) else highs).append(c)
    feas = [k for k in range(5) if k <= len(lows) and 4 - k <= len(highs)]
    assert feas, ("보기가 모자람", ans, cands)
    k = _pick(r, feas)
    return sorted(lows[:k] + highs[:4 - k] + [ans], key=key), str(k + 1)


def _bmc(r, ans, cands, fmt=None, lo=None, hi=None):
    if fmt is None:
        fmt = fs
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi)
    opts, a = bsorted(r, ans, [c for c in cands if isinstance(c, (int, F)) and not isinstance(c, bool) and ok(c)])
    shown = [fmt(o) for o in opts]
    assert len(set(shown)) == 5 and opts.count(ans) == 1, ("보기 중복", shown)
    return shown, a


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    """common.mc 와 같은 모양. 수 보기는 모자라는 쪽에 '정답 ± 한 칸' 값을 덧붙인다(자연수 답이면 자연수만, 0·음수 없음)."""
    if keep_order or not isinstance(ans, (int, F)) or isinstance(ans, bool):
        ch, a = _mc_common(r, ans, wrong, fmt=fmt, keep_order=keep_order, lo=lo, hi=hi)
        note(a)
        return ch, a
    wrong = list(wrong)
    if isinstance(ans, int) or F(ans).denominator == 1 and all(F(w).denominator == 1 for w in wrong if isinstance(w, (int, F))):
        u = 1
    else:
        u = F(1, F(ans).denominator) if F(ans).denominator > 1 else F(1, 2)
    floor = 0 if (lo is None or lo >= 0) else lo
    extra = [e for k in range(1, 7) for e in (ans + u * k, ans - u * k) if e > floor]
    if u != 1:
        extra += [e for e in (ans + 1, ans - 1, ans + 2) if e > floor]
    return _bmc(r, ans, wrong + extra, fmt=fmt, lo=lo, hi=hi)


def shuffled(r, ans, wrongs):
    """문자열 보기: 오답은 섞고, 정답 자리는 덜 나온 번호로."""
    opts = [ans]
    for w in wrongs:
        if w not in opts:
            opts.append(w)
        if len(opts) == 5:
            break
    assert len(opts) == 5, ("보기 부족", ans, wrongs)
    rest = opts[1:]
    r.shuffle(rest)
    k = _pick(r, range(5))
    rest.insert(k, ans)
    return rest, str(k + 1)


smc = shuffled


def by_key(ans, wrongs, key):
    return bsorted(None, ans, wrongs, key)
# ==== (정답 번호 고르게 끝) ====


META = dict(unit="e56-avg", tag="초5-12", title="평균", grade="초5")
ESS = " (풀이 과정을 쓰시오.)"
NAMES = ["민준", "서연", "지호", "하은", "도윤", "지우", "시우", "수아", "예준", "지민", "주원", "채원"]
CTX = [("줄넘기 기록", "회", 60, 140), ("수학 점수", "점", 60, 100), ("윗몸 말아 올리기 기록", "회", 20, 60), ("독서 시간", "분", 20, 90), ("턱걸이 기록", "회", 3, 25)]


def jo(w, a, b):
    """받침 있으면 a(은/이/을/과/으로), 없으면 b(는/가/를/와/로). 숫자도 읽는 소리로."""
    w = str(w); c = w[-1]
    if c.isdigit():
        bat = c in "013678"; rieul = c in "178"          # 0(영·십·백·천·만), 1(일), 3(삼), 6(육), 7(칠), 8(팔)
    else:
        k = ord(c) - 0xAC00
        bat = 0 <= k < 11172 and k % 28 != 0; rieul = 0 <= k < 11172 and k % 28 == 8
    if a == "으로":
        return w + ("로" if (not bat or rieul) else "으로")
    return w + (a if bat else b)


def avg(xs):
    return F(sum(xs), len(xs))


def data_with_avg(r, n, lo, hi, tries=500):
    """평균이 자연수인 n개의 자료."""
    for _ in range(tries):
        xs = [r.randint(lo, hi) for _ in range(n)]
        if sum(xs) % n == 0:
            return xs
    raise AssertionError("자료를 못 만듦")


def tbl(head0, row0, names, vals):
    return {"head": [head0] + names, "rows": [[row0] + [str(v) for v in vals]]}


# ------------------------------------------------------------------ 선택형
def q1(r):
    what, u, lo, hi = r.choice(CTX)
    n = r.randint(4, 6)
    xs = data_with_avg(r, n, lo, hi)
    nm = r.sample(NAMES, n)
    m = sum(xs) // n
    assert avg(xs) == m
    ch, a = mcp(r, m, [sum(xs), sum(xs) // (n - 1) if sum(xs) % (n - 1) == 0 else m + 2, sum(xs) // (n + 1) if sum(xs) % (n + 1) == 0 else m - 2, (max(xs) + min(xs)) // 2 if (max(xs) + min(xs)) // 2 != m else m + 1, m + 3], lo=0,
                fmt=lambda x: "%d%s" % (x, u))
    return dict(type="mc", prompt="학생 %d명의 %s입니다. %s의 평균은 몇 %s입니까?" % (n, what, what, u), table=tbl("이름", "기록(%s)" % u, nm, xs), choices=ch, answer=a,
                why="합 %d ÷ %d명 = %d(%s)." % (sum(xs), n, m, u), topic="평균 구하기", level="하")


def q2(r):
    what, u, lo, hi = r.choice(CTX)
    while True:
        xs = data_with_avg(r, 5, lo, hi)
        m = sum(xs) // 5
        k = sum(1 for x in xs if x > m)
        if 1 <= k <= 4 and len(set(xs)) == 5:
            break
    nm = r.sample(NAMES, 5)
    ch, a = _bmc(r, k, [1, 2, 3, 4, 5], lo=0)             # 0명은 있을 수 없는 답이라 보기에서 뺌
    return dict(type="mc", prompt="학생 5명의 %s입니다. 기록이 평균보다 높은 학생은 몇 명입니까?" % what, table=tbl("이름", "기록(%s)" % u, nm, xs), choices=[c + "명" for c in ch], answer=a,
                why="평균은 %d ÷ 5 = %d(%s). %d%s보다 높은 학생은 %s %d명." % (sum(xs), m, u, m, u, jo(", ".join(n for n, x in zip(nm, xs) if x > m), "으로", "로"), k), topic="평균 구하기", level="하")


def q3(r):
    kind = r.randrange(2)
    if kind == 0:
        n, m = r.randint(5, 12), r.randint(15, 60)
        ans = n * m
        ch, a = mcp(r, ans, [n + m, ans + m, ans - m, m * (n - 1), m * (n + 1) + 1], lo=0)
        return dict(type="mc", prompt="민수는 %d일 동안 하루 평균 %d쪽씩 책을 읽었습니다. 민수가 %d일 동안 읽은 책은 모두 몇 쪽입니까?" % (n, m, n), choices=[c + "쪽" for c in ch], answer=a,
                    why="(자료의 합) = (평균) × (자료의 수) = %d × %d = %d (쪽)." % (m, n, ans), topic="평균의 이용", level="하")
    n, m = r.randint(4, 9), r.randint(30, 45)
    ans = n * m
    ch, a = mcp(r, ans, [n + m, ans + m, ans - m, m * (n - 1), m * (n + 1)], lo=0)
    return dict(type="mc", prompt="어느 모둠 학생 %d명의 몸무게의 평균은 %d kg입니다. 이 모둠 학생들의 몸무게의 합은 몇 kg입니까?" % (n, m), choices=[c + " kg" for c in ch], answer=a,
                why="(자료의 합) = (평균) × (자료의 수) = %d × %d = %d (kg)." % (m, n, ans), topic="평균의 이용", level="하")


def q4(r):
    what, u, lo, hi = r.choice(CTX)
    n = r.randint(4, 6)
    while True:
        xs = [r.randint(lo, hi) for _ in range(n)]
        if sum(xs) % n == 0:
            break
    m = sum(xs) // n
    k = r.randrange(n)
    ans = xs[k]
    assert n * m - (sum(xs) - ans) == ans
    nm = r.sample(NAMES, n)
    shown = [("?" if i == k else str(x)) for i, x in enumerate(xs)]
    ch, a = mcp(r, ans, [m, ans + n, ans - n, n * m - sum(xs) + ans + m, ans + 1], lo=0, fmt=lambda x: "%d%s" % (x, u))
    return dict(type="mc", prompt="학생 %d명의 %s의 평균은 %d%s입니다. %s의 기록은 몇 %s입니까?" % (n, what, m, u, nm[k], u),
                table={"head": ["이름"] + nm, "rows": [["기록(%s)" % u] + shown]}, choices=ch, answer=a,
                why="전체 합 %d × %d = %d, 나머지 학생의 합 %d이므로 %d − %d = %d(%s)." % (m, n, n * m, sum(xs) - ans, n * m, sum(xs) - ans, ans, u),
                topic="평균을 이용하여 모르는 값 구하기", level="중")


def q5(r):
    while True:
        n1, n2 = r.sample([3, 4, 5, 6], 2)
        m1, m2 = r.randint(70, 95), r.randint(70, 95)
        if m1 != m2:
            break
    S1, S2 = n1 * m1, n2 * m2
    ans = abs(m1 - m2)
    wrong = [abs(S1 - S2), abs(S1 - S2) // (n1 + n2) if abs(S1 - S2) % (n1 + n2) == 0 else ans + 1, ans + 2, ans * 2, abs(n1 - n2)]
    ch, a = mcp(r, ans, [w for w in wrong if w > 0], lo=0)
    return dict(type="mc", prompt="가 모둠 %d명의 수학 점수의 합은 %d점이고, 나 모둠 %d명의 수학 점수의 합은 %d점입니다. 두 모둠의 수학 점수의 평균의 차는 몇 점입니까?" % (n1, S1, n2, S2),
                choices=[c + "점" for c in ch], answer=a, why="가 모둠 %d ÷ %d = %d(점), 나 모둠 %d ÷ %d = %d(점), 차 %d점." % (S1, n1, m1, S2, n2, m2, ans),
                topic="평균 비교하기", level="중")


def q6(r):
    while True:
        n1, n2 = r.sample(range(3, 16), 2)
        m1, m2 = r.randint(60, 95), r.randint(60, 95)
        if m1 != m2 and (n1 * m1 + n2 * m2) % (n1 + n2) == 0 and (m1 + m2) % 2 == 0:
            break
    ans = (n1 * m1 + n2 * m2) // (n1 + n2)
    if ans == (m1 + m2) // 2:
        return q6(r)
    ch, a = mcp(r, ans, [(m1 + m2) // 2, ans + 1, ans - 1, (n1 * m1 + n2 * m2) // max(n1, n2) if (n1 * m1 + n2 * m2) % max(n1, n2) == 0 else ans + 2], lo=0)
    return dict(type="mc", prompt="어느 반 남학생 %d명의 키의 평균은 %d cm이고, 여학생 %d명의 키의 평균은 %d cm입니다. 이 반 전체 학생의 키의 평균은 몇 cm입니까?" % (n1, m1 + 70, n2, m2 + 70),
                choices=[str(int(c) + 70) + " cm" for c in ch], answer=a,
                why="(%d × %d + %d × %d) ÷ %d = %d (cm). 두 평균을 더해 2로 나누면 안 된다." % (m1 + 70, n1, m2 + 70, n2, n1 + n2, ans + 70), topic="전체의 평균", level="중")


def q7(r):
    n, m, d = r.randint(4, 12), r.randint(70, 88), r.randint(1, 3)
    ans = (n + 1) * (m + d) - n * m
    if ans > 100:
        return q7(r)
    ch, a = mcp(r, ans, [m + d, m + 2 * d, ans - d, ans + d, m + n], lo=0)
    return dict(type="mc", prompt="어느 모둠 학생 %d명의 수학 점수의 평균은 %d점입니다. 이 모둠에 학생 한 명이 새로 들어와서 평균이 %d점 올랐습니다. 새로 들어온 학생의 점수는 몇 점입니까?" % (n, m, d),
                choices=[c + "점" for c in ch], answer=a,
                why="새 합 %d × %d = %d, 원래 합 %d × %d = %d. %d − %d = %d (점)." % (n + 1, m + d, (n + 1) * (m + d), n, m, n * m, (n + 1) * (m + d), n * m, ans), topic="평균의 변화", level="중")


def q8(r):
    while True:
        d, k = r.randint(6, 12), r.randint(2, 5)
        a, P = r.randint(15, 40), None
        rest = d - k
        b = r.randint(15, 50)
        P = k * a + rest * b
        if b != a and 100 <= P <= 600:
            break
    ch, an = mcp(r, b, [P // d if P % d == 0 else b + 2, (P - k * a) // d if (P - k * a) % d == 0 else b - 1, b + 1, (P - a) // rest if (P - a) % rest == 0 else b + 3, a], lo=0)
    return dict(type="mc", prompt="%d쪽인 동화책을 %d일 동안 모두 읽으려고 합니다. 처음 %d일 동안 하루 평균 %d쪽씩 읽었다면, 남은 날 동안은 하루 평균 몇 쪽씩 읽어야 합니까?" % (P, d, k, a),
                choices=[c + "쪽" for c in ch], answer=an,
                why="처음 %d일 동안 %d × %d = %d (쪽). 남은 %d쪽을 %d일 동안: %d ÷ %d = %d (쪽)." % (k, a, k, k * a, P - k * a, rest, P - k * a, rest, b), topic="평균의 이용", level="중")


SETS = ["ㄱ", "ㄴ", "ㄷ", "ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]


def q9(r):
    while True:
        A = [r.randint(60, 100) for _ in range(4)]; B = [r.randint(60, 100) for _ in range(4)]
        if sum(A) % 4 == 0 and sum(B) % 4 == 0:
            break
    ma, mb = sum(A) // 4, sum(B) // 4
    st = []
    x = r.choice([ma, ma + 1, ma - 2])
    st.append(("가 모둠의 점수의 평균은 %d점입니다." % x, x == ma))
    if r.random() < .5:
        st.append(("가 모둠의 평균이 나 모둠의 평균보다 높습니다.", ma > mb))
    else:
        st.append(("두 모둠의 평균의 차는 %d점입니다." % (abs(ma - mb) + r.choice([0, 0, 2])), None))
        st[-1] = (st[-1][0], int(st[-1][0].split("차는 ")[1].split("점")[0]) == abs(ma - mb))
    y = r.choice([mb + r.randint(1, 6), mb - r.randint(1, 6)])
    newm = F(sum(B) + y, 5)
    st.append(("나 모둠에 %d점인 학생이 한 명 더 들어오면 나 모둠의 평균은 올라갑니다." % y, newm > mb))
    k = sum(1 for v in A if v > ma)
    kk = r.choice([k, k + 1 if k < 4 else k - 1])
    st.append(("가 모둠에서 점수가 평균보다 높은 학생은 %d명입니다." % kk, kk == k))
    pick = r.sample(st, 3)
    key = ", ".join("ㄱㄴㄷ"[i] for i, (s, t) in enumerate(pick) if t)
    if not key:
        return q9(r)
    others = [s for s in SETS if s != key]; r.shuffle(others)
    opts, _an = bsorted(r, key, others, key=SETS.index)
    return dict(type="mc", prompt="두 모둠 학생들의 수학 점수를 나타낸 표입니다. 옳은 것을 <보기>에서 모두 고른 것은?",
                table={"head": ["모둠", "1번", "2번", "3번", "4번"], "rows": [["가 모둠"] + [str(v) for v in A], ["나 모둠"] + [str(v) for v in B]]},
                box={"title": "보기", "lines": ["ㄱ. " + pick[0][0], "ㄴ. " + pick[1][0], "ㄷ. " + pick[2][0]]}, choices=opts, answer=str(opts.index(key) + 1),
                why="가 모둠 평균 %d ÷ 4 = %d(점), 나 모둠 평균 %d ÷ 4 = %d(점). 평균보다 높은 점수가 들어오면 평균은 올라가고, 낮은 점수가 들어오면 내려간다. %s" % (
                    sum(A), ma, sum(B), mb, ", ".join("%s %s" % ("ㄱㄴㄷ"[i], "○" if t else "×") for i, (s, t) in enumerate(pick)) + "."), topic="평균 비교와 해석", level="상")


def q10(r):
    while True:
        n, m = r.randint(4, 8), r.randint(30, 80)
        a = r.randint(20, 95); b = r.randint(20, 95)
        if a != b and (a - b) % n == 0:
            break
    ans = m + (a - b) // n
    ch, an = mcp(r, ans, [m + (b - a) // n, m + a - b, m - a + b, ans + 1, ans - 1], lo=0)
    return dict(type="mc", prompt="%d개의 수의 평균을 구했더니 %d입니다. 그런데 이 중 %s %s 잘못 보고 계산한 것이었습니다. 바르게 구한 평균은 얼마입니까?" % (n, m, jo(a, "을", "를"), jo(b, "으로", "로")),
                choices=ch, answer=an,
                why="잘못 구한 합 %d × %d = %d, 바른 합 %d − %d + %d = %d. %d ÷ %d = %d." % (m, n, n * m, n * m, b, a, n * m - b + a, n * m - b + a, n, ans), topic="평균의 이용", level="상")


def q11(r):
    while True:
        a, b, c = r.randint(20, 90), r.randint(20, 90), r.randint(20, 90)
        if (a + b) % 2 == 0 and (b + c) % 2 == 0 and (a + c) % 2 == 0 and (a + b + c) % 3 == 0 and len({a, b, c}) == 3:
            break
    p, q, s = (a + b) // 2, (b + c) // 2, (a + c) // 2
    ans = (a + b + c) // 3
    assert F(2 * (p + q + s), 6) == ans
    ch, an = mcp(r, ans, [(p + q + s), (p + q + s) // 3 if (p + q + s) % 3 == 0 else ans + 1, 2 * (p + q + s) // 3 if 2 * (p + q + s) % 3 == 0 else ans + 2, ans - 1, ans + 3], lo=0)
    return dict(type="mc", prompt="세 수 ㉮, ㉯, ㉰가 있습니다. ㉮와 ㉯의 평균은 %d, ㉯와 ㉰의 평균은 %d, ㉮와 ㉰의 평균은 %d입니다. 세 수 ㉮, ㉯, ㉰의 평균은 얼마입니까?" % (p, q, s),
                choices=ch, answer=an,
                why="㉮ + ㉯ = %d, ㉯ + ㉰ = %d, ㉮ + ㉰ = %d. 모두 더하면 세 수의 합의 2배 = %d이므로 합 %d, 평균 %d." % (2 * p, 2 * q, 2 * s, 2 * (p + q + s), p + q + s, ans), topic="평균의 이용", level="상")


def q12(r):
    while True:
        xs = sorted(r.sample(range(55, 101), 5), reverse=True)
        if sum(xs) % 5 == 0 and (xs[0] + xs[1]) % 2 == 0 and sum(xs[2:]) % 3 == 0:
            break
    m, h = sum(xs) // 5, (xs[0] + xs[1]) // 2
    ans = sum(xs[2:]) // 3
    assert 5 * m - 2 * h == 3 * ans
    ch, an = mcp(r, ans, [m - (h - m), (5 * m - h) // 4 if (5 * m - h) % 4 == 0 else ans + 1, 2 * m - h, ans - 2, (m + h) // 2 if (m + h) % 2 == 0 else ans + 3], lo=0)
    return dict(type="mc", prompt="학생 5명의 수학 점수의 평균은 %d점입니다. 이 중 점수가 높은 2명의 평균이 %d점일 때, 나머지 3명의 평균은 몇 점입니까?" % (m, h),
                choices=[c + "점" for c in ch], answer=an,
                why="5명의 합 %d × 5 = %d, 2명의 합 %d × 2 = %d. 나머지 3명의 합 %d, 평균 %d ÷ 3 = %d (점)." % (m, 5 * m, h, 2 * h, 5 * m - 2 * h, 5 * m - 2 * h, ans), topic="평균의 이용", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    while True:
        n = r.randint(3, 6); m = r.randint(70, 92); d = r.randint(1, 3)
        ans = (n + 1) * (m + d) - n * m
        if ans <= 100:
            break
    what = r.choice(["단원 평가", "받아쓰기", "수학 시험"])
    return dict(type="short", prompt="영지의 %s 점수는 %d회까지의 평균이 %d점입니다. %d회까지의 평균이 %d점이 되려면 %d회에 몇 점을 받아야 하는지 구하시오." % (what, n, m, n + 1, m + d, n + 1),
                answer=str(ans), accept=[str(ans), "%d점" % ans, "%d 점" % ans], unit="점",
                why="%d × %d − %d × %d = %d − %d = %d (점)." % (m + d, n + 1, m, n, (n + 1) * (m + d), n * m, ans), topic="평균을 이용하여 목표 정하기", level="중")


def s14(r):
    what, u, lo, hi = r.choice(CTX[:3])
    while True:
        A = [r.randint(lo, hi) for _ in range(4)]
        if sum(A) % 4 == 0:
            m = sum(A) // 4
            B = [r.randint(lo, hi) for _ in range(4)]
            x = 5 * m - sum(B)
            if lo <= x <= hi:
                break
    nn = r.sample(NAMES, 9)
    nA, nB = nn[:4], nn[4:]
    Bt = [str(v) for v in B] + ["?"]
    assert avg(B + [x]) == avg(A)
    return dict(type="essay", prompt="두 모둠의 %s입니다. 두 모둠의 %s의 평균이 같을 때, 나 모둠 %s의 기록은 몇 %s인지 구하시오.%s" % (what, what, nB[4], u, ESS),
                table={"head": ["가 모둠"] + nA + [""], "rows": [["기록(%s)" % u] + [str(v) for v in A] + [""], ["나 모둠"] + nB, ["기록(%s)" % u] + Bt]},
                answer="%d%s" % (x, u), h=38,
                model="가 모둠의 평균은 %d ÷ 4 = %d(%s). 나 모둠 5명의 합은 %d × 5 = %d이어야 하므로 %s의 기록은 %d − %d = %d(%s)." % (sum(A), m, u, m, 5 * m, nB[4], 5 * m, sum(B), x, u),
                keyPoints=["가 모둠 평균 %d" % m, "나 모둠 합 %d" % (5 * m), "%d%s" % (x, u)],
                rubric=[{"text": "가 모둠의 평균 %s 구함" % jo("%d%s" % (m, u), "을", "를"), "points": 3}, {"text": "나 모둠의 합이 %d × 5 = %d임을 구함" % (m, 5 * m), "points": 3},
                        {"text": "%s의 기록 %d%s" % (nB[4], x, u), "points": 2}],
                topic="평균을 이용하여 모르는 값 구하기", level="중상")


def s15(r):
    while True:
        n1, n2 = r.randint(8, 15), r.randint(8, 15)
        m1, m2 = r.randint(65, 90), r.randint(65, 90)
        T = n1 * m1 + n2 * m2
        if n1 != n2 and m1 != m2 and T % (n1 + n2) == 0:
            M = T // (n1 + n2)
            y = (n1 + n2 + 1) * (M + 1) - T
            if y <= 100:
                break
    return dict(type="essay", prompt="어느 반 남학생 %d명의 수학 점수의 평균은 %d점, 여학생 %d명의 수학 점수의 평균은 %d점입니다. 다음 물음에 답하시오.%s\n"
                "(1) 이 반 전체 학생의 수학 점수의 평균은 몇 점입니까?\n(2) 전학생 한 명이 이 반에 들어와서 반 전체의 평균이 1점 올랐습니다. 전학생의 점수는 몇 점입니까?" % (n1, m1, n2, m2, ESS),
                answer="(1) %d점 (2) %d점" % (M, y), h=50,
                model="(1) 전체 합 %d × %d + %d × %d = %d, %d ÷ %d = %d (점). (2) 새 합 %d × %d = %d이므로 전학생의 점수는 %d − %d = %d (점)." % (m1, n1, m2, n2, T, T, n1 + n2, M, M + 1, n1 + n2 + 1, (n1 + n2 + 1) * (M + 1), (n1 + n2 + 1) * (M + 1), T, y),
                keyPoints=["전체 합 %d" % T, "(1) %d점" % M, "새 합 %d" % ((n1 + n2 + 1) * (M + 1)), "(2) %d점" % y],
                rubric=[{"text": "반 전체의 점수의 합 %s 구함" % jo(T, "을", "를"), "points": 3}, {"text": "(1) %d점" % M, "points": 2},
                        {"text": "%d명의 합 %d × %d = %s 구함" % (n1 + n2 + 1, M + 1, n1 + n2 + 1, jo((n1 + n2 + 1) * (M + 1), "을", "를")), "points": 3}, {"text": "(2) %d점" % y, "points": 2}],
                topic="전체의 평균과 평균의 변화", level="상")


def s16(r):
    while True:
        xs = [r.randint(60, 100) for _ in range(5)]
        if sum(xs) % 5 == 0 and xs[0] != xs[1]:
            break
    if xs[0] < xs[1]:
        xs[0], xs[1] = xs[1], xs[0]
    m = sum(xs) // 5
    d = xs[0] - xs[1]
    nm = r.sample(NAMES, 5)
    S2 = xs[0] + xs[1]
    assert (S2 + d) % 2 == 0
    shown = ["?", "?"] + [str(v) for v in xs[2:]]
    return dict(type="essay", prompt="학생 5명의 수학 점수의 평균은 %d점입니다. %s의 점수는 %s의 점수보다 %d점 높습니다. 다음 물음에 답하시오.%s\n"
                "(1) %s %s의 점수의 합은 몇 점입니까?\n(2) %s %s의 점수는 각각 몇 점입니까?" % (m, nm[0], nm[1], d, ESS, jo(nm[0], "과", "와"), nm[1], jo(nm[0], "과", "와"), nm[1]),
                table={"head": ["이름"] + nm, "rows": [["점수(점)"] + shown]},
                answer="(1) %d점 (2) %s %d점, %s %d점" % (S2, nm[0], xs[0], nm[1], xs[1]), h=56,
                model=("(1) 5명의 점수의 합은 %d × 5 = %d (점). 나머지 3명의 합이 %d이므로 두 사람의 합은 %d − %d = %d (점).\n"
                       "(2) %s의 점수를 □라 하면 %s의 점수는 □ + %d. □ + □ + %d = %d, □ × 2 = %d, □ = %d. %s %d점, %s %d점.")
                % (m, 5 * m, sum(xs[2:]), 5 * m, sum(xs[2:]), S2, nm[1], nm[0], d, d, S2, S2 - d, xs[1], nm[0], xs[0], nm[1], xs[1]),
                keyPoints=["5명의 합 %d" % (5 * m), "(1) %d점" % S2, "합과 차로 두 점수", "(2) %d점, %d점" % (xs[0], xs[1])],
                rubric=[{"text": "5명의 점수의 합 %d × 5 = %s 구함" % (m, jo(5 * m, "을", "를")), "points": 3}, {"text": "(1) 두 사람의 합 %d점" % S2, "points": 3},
                        {"text": "합 %d, 차 %s 이용하여 식을 세움(표·그림으로 두 점수를 찾아도 인정)" % (S2, jo(d, "을", "를")), "points": 4}, {"text": "(2) %s %d점, %s %d점" % (nm[0], xs[0], nm[1], xs[1]), "points": 4}],
                topic="평균과 합·차", level="최상")


if __name__ == "__main__":
    run(META, [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16])
