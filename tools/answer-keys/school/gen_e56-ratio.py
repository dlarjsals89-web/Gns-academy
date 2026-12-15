#!/usr/bin/env python3
"""초6-04 비와 비율 — ③ 응용·심화 학교 시험형 20회분 생성기 (출제팀 5)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from e56_util import *

META = dict(unit="e56-ratio", tag="초6-04", title="비와 비율", grade="초6")


def pct(x):
    """비율 → '37.5 %' (유한소수만)"""
    return dec(F(x) * 100) + " %"


def pmc(r, ans, wrong):
    """백분율 보기: 수(비율)로 받아 % 문자열로"""
    return mc(r, ans, [w for w in wrong if w > 0 and is_fin(w * 100, 2)], fmt=pct, lo=0)


def q1(r):
    A, B = r.sample([("사과", "배"), ("남학생", "여학생"), ("빨간 구슬", "파란 구슬"), ("연필", "지우개"), ("강아지", "고양이")], 1)[0]
    while True:
        a, b = r.randint(3, 15), r.randint(3, 15)
        if a != b:
            break
    kind = r.choice([0, 1, 2])
    if kind == 0:
        q = "%s 수에 대한 %s 수의 비" % (B, A); ans = "%d : %d" % (a, b)
    elif kind == 1:
        q = "%s 수의 %s 수에 대한 비" % (A, B); ans = "%d : %d" % (a, b)
    else:
        q = "전체 수에 대한 %s 수의 비" % B; ans = "%d : %d" % (b, a + b)
    wrong = ["%d : %d" % (b, a), "%d : %d" % (a + b, b), "%d : %d" % (a, a + b), "%d : %d" % (b, a + b), "%d : %d" % (a + b, a), "%d : %d" % (a, b)]
    ch, k = smc(r, ans, [w for w in wrong if w != ans])
    u = "명" if "학생" in A else ("마리" if A in ("강아지",) else "개")
    return dict(type="mc", prompt="%s %d%s %s %d%s 있습니다. %s를 나타낸 것은?" % (A, a, jo(u, "과", "와"), B, b, jo(u, "이", "가"), q),
                choices=ch, answer=k, why="기준량이 뒤에 온다: %s" % ans, topic="비의 뜻", level="하")


def q2(r):
    while True:
        a, b = r.randint(1, 30), r.choice([2, 4, 5, 8, 10, 20, 25, 40, 50])
        x = F(a, b)
        if x.denominator > 1 and a < 3 * b:
            break
    ch, k = mc(r, x, [x * 10, x / 10, F(b, a) if is_fin(F(b, a)) else x + 1, x + F(1, 10), x * 100], fmt=dec, lo=0)
    return dict(type="mc", prompt="비 %d : %d의 비율을 소수로 나타낸 것은?" % (a, b), choices=ch, answer=k,
                why="%d ÷ %d = %s" % (a, b, dec(x)), topic="비율을 소수로", level="하")


def q3(r):
    while True:
        a, b = r.randint(1, 30), r.choice([4, 5, 8, 16, 20, 25, 40, 50])
        x = F(a, b)
        if x.denominator > 1 and is_fin(x * 100, 1):
            break
    ch, k = pmc(r, x, [x / 10, x / 100, x * 10, F(b, a), x + F(1, 100)])
    return dict(type="mc", prompt="비율 %s 백분율로 나타낸 것은?" % jo(mx(x) if x < 1 else fs(x), "을", "를"), choices=ch, answer=k,
                why="%s × 100 = %s (%%)" % (plain(x), dec(x * 100)), topic="백분율", level="하")


def q4(r):
    while True:
        n = r.choice([20, 25, 30, 40, 50, 60, 80, 120, 150, 200, 300, 400, 500])
        p = r.choice(range(5, 96, 5))
        ans = F(n * p, 100)
        if ans.denominator == 1:
            break
    ans = int(ans)
    ch, k = mc(r, ans, [n - ans, n * p, F(n, p) if F(n, p).denominator == 1 else ans + 5, ans * 10 if ans * 10 != n else ans + 10, ans + 1], lo=0)
    ctx = r.choice(["어느 학교 학생 %d명 중 %d %%가 안경을 썼습니다. 안경을 쓴 학생은 몇 명입니까?", "어느 과수원에서 딴 사과 %d개 중 %d %%가 상자에 담겼습니다. 상자에 담긴 사과는 몇 개입니까?"])
    return dict(type="mc", prompt=ctx % (n, p), choices=ch, answer=k, why="%d × [[%d/100]] = %d" % (n, p, ans), topic="비교하는 양 구하기", level="하")


def q5(r):
    while True:
        s = r.randint(5, 60); w = r.randint(40, 400)
        x = F(s, s + w)
        if is_fin(x * 100, 1) and x < F(1, 2):
            break
    ch, k = pmc(r, x, [F(s, w), F(w, s + w), F(s, w + s) / 10, x + F(1, 100), x + F(5, 100)])
    return dict(type="mc", prompt="소금 %d g을 물 %d g에 모두 녹여 소금물을 만들었습니다. 이 소금물의 진하기는 몇 %%입니까? (단, 진하기는 소금물의 양에 대한 소금의 양의 비율입니다.)" % (s, w),
                choices=ch, answer=k, why="소금물 %d g에 대한 소금 %d g의 비율: [[%d/%d]] × 100 = %s (%%)" % (s + w, s, s, s + w, dec(x * 100)), topic="용액의 진하기", level="중")


def q6(r):
    while True:
        P = r.choice(range(5000, 60001, 1000)); d = r.choice(range(5, 61, 5))
        S = F(P * (100 - d), 100)
        if S.denominator == 1 and S % 100 == 0:
            break
    S = int(S)
    x = F(P - S, P)
    ch, k = pmc(r, x, [F(S, P), F(P - S, S) if is_fin(F(P - S, S) * 100, 2) else x + F(5, 100), x + F(10, 100), x - F(5, 100) if x > F(5, 100) else x + F(15, 100)])
    return dict(type="mc", prompt="정가가 %d원인 물건을 할인하여 %d원에 샀습니다. 이 물건의 할인율은 몇 %%입니까?" % (P, S), choices=ch, answer=k,
                why="할인 금액 %d원, 정가에 대한 할인 금액의 비율 = %s" % (P - S, pct(x)), topic="할인율", level="중")


def q7(r):
    names = sorted(r.sample(["가", "나", "다", "라", "마", "바", "사", "아", "자"], 5), key="가나다라마바사아자".index)
    while True:
        rows = [(r.choice(range(1000, 30001, 500)), r.choice([2, 4, 5, 8, 10, 12, 15, 20, 25])) for _ in range(5)]
        dens = [F(p, a) for p, a in rows]
        best = max(dens)
        pops = [p for p, _ in rows]
        if len(set(dens)) == 5 and dens.count(best) == 1 and pops.index(max(pops)) != dens.index(best):
            break
    ans = names[dens.index(best)] + " 마을"
    ch = [n + " 마을" for n in names]
    return dict(type="mc", prompt="다음은 다섯 마을의 인구와 넓이를 나타낸 표입니다. 넓이에 대한 인구의 비율이 가장 높은 마을은?",
                table={"head": ["마을"] + names, "rows": [["인구(명)"] + [str(p) for p, _ in rows], ["넓이(km^2)"] + [str(a) for _, a in rows]]},
                choices=ch, answer=str(names.index(ans.split()[0]) + 1),
                why="1 km^2당 인구: " + ", ".join("%s %s" % (n, dec(dd) if is_fin(dd) else "약 %d" % round(dd)) for n, dd in zip(names, dens)), topic="인구 밀도(넓이에 대한 인구의 비율)", level="중")


def q8(r):
    while True:
        P = r.choice(range(800, 20001, 100)); up = r.choice(range(5, 81, 5))
        Q = F(P * (100 + up), 100)
        if Q.denominator == 1 and Q % 10 == 0:
            break
    Q = int(Q)
    x = F(Q - P, P)
    ch, k = pmc(r, x, [F(Q - P, Q) if is_fin(F(Q - P, Q) * 100, 2) else x + F(5, 100), F(Q, P), x + F(10, 100), x / 10])
    item = r.choice(["우유 한 통", "과자 한 봉지", "공책 한 권", "티셔츠 한 장"])
    return dict(type="mc", prompt="%s의 가격이 작년에는 %d원이었는데 올해는 %d원이 되었습니다. 올해 가격은 작년 가격보다 몇 %% 올랐습니까? (작년 가격에 대한, 오른 금액의 비율)" % (item, P, Q), choices=ch, answer=k,
                why="오른 금액 %d원, [[%d/%d]] × 100 = %s (%%)" % (Q - P, Q - P, P, dec(x * 100)), topic="기준량에 대한 비율", level="중")


def q9(r):
    while True:
        A = r.choice(range(10000, 200001, 10000)); i = r.choice([F(x, 10) for x in range(5, 61, 5)])
        B = A * (100 + i) / 100
        C = r.choice(range(10000, 300001, 10000))
        ans = C * (100 + i) / 100
        if B.denominator == 1 and ans.denominator == 1 and C != A:
            break
    ans = int(ans)
    intr = int(C * i / 100)
    ch, k = mc(r, ans, [intr, C + int(B - A), ans + 1000, ans - 1000 if ans - 1000 > C else ans + 2000, C + intr * 10], lo=0, fmt=lambda v: "%d원" % v)
    return dict(type="mc", prompt="은행에 %d원을 1년 동안 예금하였더니 %d원이 되었습니다. 같은 이자율로 %d원을 1년 동안 예금하면 1년 뒤에 받는 돈은 모두 얼마입니까?" % (A, int(B), C),
                choices=ch, answer=k, why="이자율 = [[%d/%d]] = %s. %d원의 이자는 %d원이므로 %d원" % (int(B - A), A, pct(i / 100), C, intr, ans), topic="이자율", level="상")


def q10(r):
    while True:
        p, a = r.choice([5, 8, 10, 12, 15, 20]), r.choice([100, 150, 200, 250, 300, 400])
        q, b = r.choice([5, 8, 10, 12, 15, 20, 25]), r.choice([100, 150, 200, 300, 400])
        salt = F(p * a, 100) + F(q * b, 100)
        x = salt / (a + b)
        if p != q and is_fin(x * 100, 1):
            break
    ch, k = pmc(r, x, [F(p + q, 100), F(p + q, 200), x + F(1, 100), x - F(1, 100), salt / max(a, b) if is_fin(salt / max(a, b) * 100, 2) else x + F(2, 100)])
    return dict(type="mc", prompt="진하기가 %d %%인 소금물 %d g과 진하기가 %d %%인 소금물 %d g을 섞었습니다. 섞은 소금물의 진하기는 몇 %%입니까?" % (p, a, q, b),
                choices=ch, answer=k, why="소금의 양 %s + %s = %s (g), 소금물 %d g이므로 %s" % (dec(F(p * a, 100)), dec(F(q * b, 100)), dec(salt), a + b, pct(x)), topic="소금물 섞기", level="상")


def q11(r):
    while True:
        a, b = r.randint(5, 30), r.randint(5, 30)
        x, y = r.choice(range(10, 61, 10)), r.choice(range(10, 51, 10))
        inc = r.choice([True, False])
        f = F(100 + x, 100) * (F(100 - y, 100) if inc else F(100 + y, 100))
        if f != 1:
            break
    S0 = a * b
    S1 = S0 * f
    ch_r = f - 1
    word = "줄이면" if inc else "늘이면"
    ans = "%s %% %s" % (dec(abs(ch_r) * 100), "늘어납니다" if ch_r > 0 else "줄어듭니다")
    naive = x - y if inc else x + y
    wrong = ["%s %% %s" % (dec(abs(ch_r) * 100), "줄어듭니다" if ch_r > 0 else "늘어납니다"),
             "%d %% %s" % (abs(naive), "늘어납니다" if naive > 0 else "줄어듭니다") if naive else "변하지 않습니다",
             "%d %% %s" % (abs(naive) + 5, "늘어납니다" if ch_r > 0 else "줄어듭니다"),
             "%s %% %s" % (dec(abs(ch_r) * 100 + 2), "늘어납니다" if ch_r > 0 else "줄어듭니다"), "변하지 않습니다"]
    ch, k = smc(r, ans, wrong)
    return dict(type="mc", prompt="가로 %d cm, 세로 %d cm인 직사각형이 있습니다. 가로를 %d %% 늘이고 세로를 %d %% %s 새 직사각형의 넓이는 처음 넓이보다 어떻게 됩니까?" % (a, b, x, y, word),
                choices=ch, answer=k, why="새 넓이 = 처음 넓이 × %s × %s = 처음 넓이의 %s배이므로 %s" % (dec(F(100 + x, 100)), dec(F(100 - y, 100) if inc else F(100 + y, 100)), dec(f), ans),
                topic="비율과 넓이의 변화", level="상")


def q12(r):
    while True:
        C = r.choice(range(2000, 30001, 1000)); p = r.choice(range(10, 61, 10)); q = r.choice(range(5, 31, 5))
        P = F(C * (100 + p), 100); S = P * (100 - q) / 100
        prof = S - C
        if P.denominator == 1 and S.denominator == 1 and prof > 0:
            break
    prof = int(prof)
    ch, k = mc(r, prof, [int(C * (p - q) / 100) if (C * (p - q)) % 100 == 0 else prof + 100, int(P) - C, int(P - S), prof + 100, prof * 2], lo=0, fmt=lambda v: "%d원" % v)
    return dict(type="mc", prompt="원가가 %d원인 물건에 원가의 %d %%만큼 이익을 붙여 정가를 정했습니다. 이 물건을 정가의 %d %%만큼 할인하여 팔았다면 이익은 얼마입니까?" % (C, p, q),
                choices=ch, answer=k, why="정가 %d원, 판매 가격 %d × %s = %d원, 이익 %d − %d = %d원" % (int(P), int(P), dec(F(100 - q, 100)), int(S), int(S), C, prof), topic="원가·정가·할인", level="상")


def s13(r):
    while True:
        n = r.randint(20, 40); a = r.choice(range(10, 91, 5)); b = r.choice(range(10, 91, 5))
        boys = F(n * a, 100); g = boys * b / 100
        if boys.denominator == 1 and g.denominator == 1 and g > 0:
            break
    return dict(type="short", prompt="어느 반 학생 %d명 중 %d %%가 남학생이고, 남학생 중 %d %%가 안경을 썼습니다. 안경을 쓴 남학생은 몇 명인지 구하시오." % (n, a, b),
                answer=str(int(g)), accept=["%d명" % g], unit="명", why="남학생 %d × %s = %d (명), 안경 쓴 남학생 %d × %s = %d (명)" % (n, dec(F(a, 100)), boys, boys, dec(F(b, 100)), g),
                topic="비율의 비율", level="중")


def s14(r):
    while True:
        p = r.choice([4, 5, 6, 8, 10, 12, 15, 20]); a = r.choice(range(100, 501, 50)); w = r.choice(range(50, 401, 50))
        salt = F(p * a, 100); x = salt / (a + w)
        if salt.denominator == 1 and is_fin(x * 100, 1):
            break
    prompt = "진하기가 %d %%인 소금물 %d g에 물 %d g을 더 넣었습니다. 새로 만든 소금물의 진하기는 몇 %%입니까?" % (p, a, w)
    model = "소금의 양은 %d × [[%d/100]] = %d (g)이고, 새 소금물의 양은 %d + %d = %d (g)이므로 진하기는 [[%d/%d]] × 100 = %s (%%)." % (a, p, salt, a, w, a + w, salt, a + w, dec(x * 100))
    return ess(prompt, pct(x), model, [("소금의 양 %d g" % salt, 3), ("새 소금물의 양 %d g" % (a + w), 3), ("진하기 %s" % pct(x), 2)], h=46, topic="소금물의 진하기", level="중상")


def s15(r):
    while True:
        at = r.choice(range(20, 61, 5)); hit = r.randint(4, at // 2)
        avg = F(hit, at)
        c = r.choice([5, 10, 15, 20]); tgt = r.choice([F(3, 10), F(35, 100), F(4, 10), F(1, 4), F(32, 100), F(36, 100)])
        need = max(0, -(-(tgt * (at + c) - hit).numerator // (tgt * (at + c) - hit).denominator))
        if is_fin(avg, 3) and 0 < need <= c and avg < tgt:
            break
    assert F(hit + need, at + c) >= tgt and F(hit + need - 1, at + c) < tgt
    head = "어느 야구 선수가 지금까지 %d타수 중 안타를 %d개 쳤습니다. (타율은 타수에 대한 안타 수의 비율입니다.) 다음 물음에 답하시오." % (at, hit)
    p1 = "이 선수의 지금까지의 타율을 소수로 나타내시오."
    p2 = "앞으로 %d타수에서 안타를 적어도 몇 개 쳐야 전체 타율이 %s 이상이 되는지 구하시오." % (c, dec(tgt))
    model = ("(1) [[%d/%d]] = %s. (2) 전체 %d타수에서 타율이 %s 이상이려면 안타가 %d × %s = %s개 이상이어야 하므로 전체 안타는 %d개 이상, 앞으로 %d − %d = %d개 이상 쳐야 한다."
             % (hit, at, dec(avg), at + c, dec(tgt), at + c, dec(tgt), dec(tgt * (at + c)), hit + need, hit + need, hit, need))
    return ess2(head, p1, p2, "(1) %s (2) %d개" % (dec(avg), need), model,
                [("(1) 타율 %s" % dec(avg), 3), ("(2) 전체 타수 %d에서 필요한 안타 수 %s개 이상" % (at + c, dec(tgt * (at + c))), 3),
                 ("(2) 앞으로 쳐야 할 안타 %d개" % need, 4)], h=58, topic="타율과 비율", level="상")


def s16(r):
    while True:
        P = r.choice(range(20000, 60001, 1000)); p = r.choice(range(10, 41, 5))
        Q = r.choice(range(20000, 60001, 1000)); q = r.choice(range(5, 31, 5)); cp = r.choice(range(500, 5001, 500))
        A = F(P * (100 - p), 100); B = F(Q * (100 - q), 100) - cp
        if P != Q and A.denominator == 1 and B.denominator == 1 and A != B and abs(Q - P) <= 5000 and B > 0 and abs(A - B) * 4 <= min(A, B):   # 같은 운동화이므로 정가·판매가가 지나치게 벌어지지 않게(16000원 대 3000원 같은 경우 제외)
            rate = (Q - B) / Q
            if is_fin(rate * 100, 1):
                break
    A, B = int(A), int(B)
    cheap = "가" if A < B else "나"
    head = ("같은 운동화를 가 가게에서는 정가 %d원에서 %d %% 할인하여 팔고, 나 가게에서는 정가 %d원에서 %d %% 할인한 뒤 %d원짜리 할인 쿠폰을 한 번 더 써서 팝니다. 다음 물음에 답하시오."
            % (P, p, Q, q, cp))
    p1 = "두 가게에서 운동화를 살 때 내야 하는 돈을 각각 구하고, 어느 가게에서 사는 것이 몇 원 더 싼지 구하시오."
    p2 = "나 가게에서 실제로 할인받은 금액은 나 가게 정가의 몇 %인지 구하시오."
    model = ("(1) 가: %d × %s = %d (원), 나: %d × %s − %d = %d (원)이므로 %s 가게가 %d원 더 싸다. (2) 할인받은 금액 %d − %d = %d (원), [[%d/%d]] × 100 = %s (%%)."
             % (P, dec(F(100 - p, 100)), A, Q, dec(F(100 - q, 100)), cp, B, cheap, abs(A - B), Q, B, Q - B, Q - B, Q, dec(rate * 100)))
    return ess2(head, p1, p2, "(1) 가 %d원, 나 %d원, %s 가게가 %d원 더 쌈 (2) %s" % (A, B, cheap, abs(A - B), pct(rate)), model,
                [("(1) 가 가게 %d원" % A, 3), ("(1) 나 가게 %d원 (쿠폰까지)" % B, 3), ("(1) %s 가게가 %d원 더 쌈" % (cheap, abs(A - B)), 2),
                 ("(2) 실제 할인 금액 %d원" % (Q - B), 3), ("(2) %s" % pct(rate), 3)], h=72, topic="할인율 비교", level="최상")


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
