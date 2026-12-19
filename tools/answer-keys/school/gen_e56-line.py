#!/usr/bin/env python3
"""초6-08 여러 가지 그래프(e56-line) — ③ 응용·심화 학교 시험형 20회분 (2층, 2026-12-20 현행 맞춤으로 새로 만듦).
2022 개정 초6-1 「여러 가지 그래프」: 그림그래프 해석(어림값으로 나타내기), 띠그래프, 원그래프, 비율그래프로 나타내기·해석.
(예전 「꺾은선그래프」는 초4로 옮겨 가 e34-graph 에서 다룬다. 단원 id 는 학생 기록 보존을 위해 그대로 둔다.)
그래프 그림은 백분율 값에서 바로 그린다(e_ratiograph). 모든 정답은 코드로 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from e56_util import *
from e_ratiograph import parts, band_svg, pie_svg, pic_svg, NICE_N

META = dict(unit="e56-line", tag="초6-08", title="여러 가지 그래프", grade="초6")

FAV = [("좋아하는 과일", ["사과", "포도", "귤", "배", "딸기", "감"]), ("좋아하는 운동", ["축구", "야구", "농구", "수영", "배구", "줄넘기"]),
       ("가고 싶은 나라", ["미국", "일본", "영국", "호주", "프랑스", "캐나다"]), ("등교 방법", ["걷기", "버스", "자전거", "자동차", "지하철"]),
       ("좋아하는 간식", ["떡볶이", "과자", "빵", "아이스크림", "과일"]), ("좋아하는 동물", ["강아지", "고양이", "토끼", "햄스터", "앵무새"])]
REG = ["강원", "충청", "전라", "경상", "제주", "경기"]
CROP = ["감자", "고구마", "옥수수", "양파", "배추"]


def theme(r, m):
    what, pool = r.choice(FAV)
    if what == "좋아하는 간식":
        pool = ["떡볶이", "과자", "빵", "젤리", "과일"]
    names = r.sample(pool, m)
    return what, names


def pc(v):
    return "%s%%" % dec(v)


def mcp(r, ans, wrong, **kw):
    return mc(r, ans, list(wrong) + [ans + 5, ans - 5, ans + 10, ans - 10, ans + 15], fmt=pc, lo=0, hi=100, **kw)


def ratio_pair(r, m, tmax=4):
    """p_i = t × p_j 인 (i, j) 가 있는 백분율"""
    while True:
        p = parts(r, m)
        pairs = [(i, j, p[i] // p[j]) for i in range(m) for j in range(m) if i != j and p[i] % p[j] == 0 and 2 <= p[i] // p[j] <= tmax]
        if pairs:
            return p, r.choice(pairs)


# ------------------------------------------------------------------ 선택형
def q1(r):
    m = r.choice([4, 5])
    what, names = theme(r, m)
    p = parts(r, m)
    i = r.randrange(m)
    ans = p[i]
    ch, k = mcp(r, ans, [x for j, x in enumerate(p) if j != i] + [100 - ans])
    return dict(type="mc", prompt="다음은 %s 조사하여 나타낸 띠그래프입니다. %s 차지하는 비율은 몇 %%입니까?" % (jo(what, "을", "를"), jo(names[i], "이", "가")),
                figure=band_svg([("", names, p, {i})]), choices=ch, answer=k,
                why="백분율의 합은 100 %%이므로 100 − (%s) = %d (%%)" % (" + ".join(str(x) for j, x in enumerate(p) if j != i), ans), topic="띠그래프 읽기", level="하")


def q2(r):
    crop = r.choice(CROP)
    regs = r.sample(REG, 5)
    while True:
        vals = [r.randint(10, 59) * 100 for _ in range(5)]
        if len(set(vals)) == 5 and all(v % 1000 for v in vals):
            break
    i = r.randrange(5)
    v = vals[i]
    big, small = v // 1000, (v % 1000) // 100
    wrong = [small * 1000 + big * 100, v + 100, v - 100, v + 1000, v - 1000, big * 100 + small * 10]
    ch, k = mc(r, v, [w for w in wrong if w > 0 and w != v], lo=0, fmt=lambda x: "%d t" % x)
    return dict(type="mc", prompt="다음은 권역별 %s 생산량을 나타낸 그림그래프입니다. %s 권역의 %s 생산량은 몇 t입니까?" % (crop, regs[i], crop),
                figure=pic_svg(regs, vals, 1000, 100, "t"), choices=ch, answer=k,
                why="큰 그림 %d개(%d t), 작은 그림 %d개(%d t) → %d t" % (big, big * 1000, small, small * 100, v), topic="그림그래프 읽기", level="하")


def q3(r):
    what, names = theme(r, 4)
    N = r.choice(NICE_N)
    p = parts(r, 4)
    cnt = [N * x // 100 for x in p]
    assert all(N * x % 100 == 0 for x in p) and sum(cnt) == N
    i = r.randrange(4)
    ans = p[i]
    wrong = [x for j, x in enumerate(p) if j != i] + ([cnt[i]] if cnt[i] != ans and cnt[i] <= 100 else [])
    ch, k = mcp(r, ans, wrong)
    return dict(type="mc", prompt="다음은 %s 조사하여 나타낸 표입니다. 원그래프로 나타낼 때 %s 차지하는 비율은 전체의 몇 %%입니까?" % (jo(what, "을", "를"), jo(names[i], "이", "가")),
                table={"head": [], "rows": [["%s" % what.replace("좋아하는 ", "").replace("가고 싶은 ", "")] + names + ["합계"], ["학생 수(명)"] + [str(c) for c in cnt] + [str(N)]]}, choices=ch, answer=k,
                why="%d ÷ %d × 100 = %d (%%)" % (cnt[i], N, ans), topic="백분율 구하기", level="하")


TRUE = ["띠그래프는 전체에 대한 각 부분의 비율을 띠 모양에 나타낸 그래프입니다.", "원그래프는 전체에 대한 각 부분의 비율을 원 모양에 나타낸 그래프입니다.",
        "띠그래프와 원그래프에서 각 항목의 백분율을 모두 더하면 100 %입니다.", "띠그래프에서 길이가 긴 부분일수록 차지하는 비율이 큽니다.",
        "원그래프에서 넓은 부분일수록 차지하는 비율이 큽니다.", "비율그래프를 보면 각 항목이 전체의 몇 %인지 한눈에 알 수 있습니다."]
FALSE = ["띠그래프에서 각 항목의 백분율을 모두 더한 값은 항목의 수에 따라 달라집니다.", "원그래프는 시간에 따라 변하는 양을 나타내기에 가장 알맞습니다.",
         "띠그래프에서 길이가 짧은 부분일수록 차지하는 비율이 큽니다.", "원그래프에서는 전체에 대한 각 부분의 비율을 알 수 없습니다.",
         "두 비율그래프에서 어떤 항목의 비율이 같으면 조사한 전체 수가 달라도 그 항목의 수는 항상 같습니다."]


def q4(r):
    bad = r.choice(FALSE)
    ch, k = smc(r, bad, r.sample(TRUE, 4))
    return dict(type="mc", prompt="띠그래프와 원그래프에 대한 설명으로 옳지 않은 것은?", choices=ch, answer=k, why="옳지 않은 것: " + bad, topic="비율그래프의 특징", level="하")


def q5(r):
    m = r.choice([4, 5])
    what, names = theme(r, m)
    N = r.choice([n for n in NICE_N if n >= 100])
    p = parts(r, m)
    i = r.randrange(m)
    ans = N * p[i] // 100
    wrong = [p[i], N * p[(i + 1) % m] // 100, ans + N // 20, ans - N // 20, ans + N // 10]
    ch, k = mc(r, ans, [w for w in wrong if w != ans], lo=0, fmt=lambda v: "%d명" % v)
    return dict(type="mc", prompt="학생 %d명을 대상으로 %s 조사하여 나타낸 원그래프입니다. %s 답한 학생은 몇 명입니까?" % (N, jo(what, "을", "를"), jo(names[i], "이라고", "라고")),
                figure=pie_svg(names, p), choices=ch, answer=k, why="%d × [[%d/100]] = %d (명)" % (N, p[i], ans), topic="원그래프와 항목의 수", level="중")


def q6(r):
    m = r.choice([4, 5])
    what, names = theme(r, m)
    p = parts(r, m)
    L = r.choice([10, 15, 20, 25, 30, 40])
    i = r.randrange(m)
    ans = F(L * p[i], 100)
    ch, k = mc(r, ans, [F(p[i], 10), F(L * p[i], 10), ans + F(1, 2), ans - F(1, 2), ans + 1, F(L * p[(i + 1) % m], 100)], fmt=lambda v: dec(v) + " cm", lo=0)
    return dict(type="mc", prompt="다음은 %s 조사한 비율을 나타낸 표입니다. 전체 길이가 %d cm인 띠그래프로 나타낼 때, %s 차지하는 부분의 길이는 몇 cm입니까?" % (jo(what, "을", "를"), L, jo(names[i], "이", "가")),
                table={"head": [], "rows": [[what.replace("좋아하는 ", "").replace("가고 싶은 ", "")] + names + ["합계"], ["백분율(%)"] + [str(x) for x in p] + ["100"]]}, choices=ch, answer=k,
                why="%d × [[%d/100]] = %s (cm)" % (L, p[i], dec(ans)), topic="띠그래프로 나타내기", level="중")


def q7(r):
    m = r.choice([4, 5])
    what, names = theme(r, m)
    p, (i, j, t) = ratio_pair(r, m)
    ch, k = mc(r, t, [t + 1, t - 1, t + 2, p[i] - p[j] if p[i] - p[j] < 30 else t + 3, t * 2], lo=1, fmt=lambda v: "%d배" % v)
    return dict(type="mc", prompt="다음은 %s 조사하여 나타낸 원그래프입니다. %s 답한 학생 수는 %s 답한 학생 수의 몇 배입니까?" % (jo(what, "을", "를"), jo(names[i], "이라고", "라고"), jo(names[j], "이라고", "라고")),
                figure=pie_svg(names, p), choices=ch, answer=k, why="비율을 비교하면 %d %% ÷ %d %% = %d (배)" % (p[i], p[j], t), topic="원그래프 비교", level="중")


RATIO = ["우리 반 학생들이 좋아하는 과일별 학생 수의 비율", "한 달 용돈을 쓴 곳별 금액의 비율", "학교 땅을 쓰임새별로 나눈 넓이의 비율", "하루 24시간을 하는 일별로 나눈 시간의 비율",
         "우리 반 학생들의 혈액형별 비율"]
OTHER = ["하루 동안 운동장 기온의 변화", "월별 내 키의 변화", "연도별 우리 마을 인구의 변화", "일주일 동안 강아지 무게의 변화", "1년 동안 우리 집 전기 사용량의 변화"]


def q8(r):
    ans = r.choice(RATIO)
    ch, k = smc(r, ans, r.sample(OTHER, 4))
    g = r.choice(["띠그래프", "원그래프"])
    return dict(type="mc", prompt="다음 중 %s로 나타내기에 가장 알맞은 것은?" % g, choices=ch, answer=k,
                why="%s는 전체에 대한 각 부분의 비율을 나타내기에 알맞다(시간에 따른 변화는 꺾은선그래프). 답: %s" % (g, ans), topic="알맞은 그래프", level="중")


def rnd100(v):
    return (v + 50) // 100 * 100


def q9(r):
    crop = r.choice(CROP)
    regs = r.sample(REG, 5)
    while True:
        raw = [r.randint(1050, 5949) for _ in range(5)]
        rd = [rnd100(v) for v in raw]
        i = r.randrange(5)
        if len(set(rd)) == 5 and raw[i] % 100 >= 50 and rd[i] % 1000 != 0:
            break
    v = rd[i]
    ans = v // 1000 + (v % 1000) // 100
    tr = raw[i] // 100 * 100
    wrong = [tr // 1000 + (tr % 1000) // 100, v // 100, ans + 1, ans - 1, v // 1000, (v % 1000) // 100]
    ch, k = mc(r, ans, [w for w in wrong if w > 0 and w != ans], lo=0, fmt=lambda x: "%d개" % x)
    return dict(type="mc", prompt="다음은 권역별 %s 생산량을 조사한 표입니다. 생산량을 반올림하여 백의 자리까지 나타낸 다음, 큰 그림은 1000 t, 작은 그림은 100 t으로 하여 그림그래프로 나타내려고 합니다. %s 권역에 그려야 할 그림은 모두 몇 개입니까?" % (crop, regs[i]),
                table={"head": [], "rows": [["권역"] + regs, ["생산량(t)"] + [str(x) for x in raw]]}, choices=ch, answer=k,
                why="%d t → 반올림하여 %d t → 큰 그림 %d개, 작은 그림 %d개, 모두 %d개" % (raw[i], v, v // 1000, (v % 1000) // 100, ans), topic="그림그래프로 나타내기", level="중상")


def two_years(r, m, want=None):
    """두 해의 띠그래프: 항목 순서는 같게. want='rate_down_count_up' 이면 어떤 항목의 비율은 줄고 수는 늘게"""
    while True:
        p1 = parts(r, m)
        p2 = parts(r, m); r.shuffle(p2)
        N1, N2 = sorted(r.sample([n for n in NICE_N if 100 <= n <= 600], 2))
        if r.random() < 0.3 and want is None:
            N1, N2 = N2, N1
        idx = list(range(m)); r.shuffle(idx)
        for i in idx:
            c1, c2 = N1 * p1[i] // 100, N2 * p2[i] // 100
            if c1 == c2:
                continue
            if want == "rate_down_count_up" and not (p2[i] < p1[i] and c2 > c1):
                continue
            return p1, p2, N1, N2, i, c1, c2


def q10(r):
    m = 4
    what, names = theme(r, m)
    y1, y2 = r.choice([(2020, 2025), (2021, 2025), (2015, 2025), (2022, 2026)])
    p1, p2, N1, N2, i, c1, c2 = two_years(r, m)
    more = c2 > c1
    ans = abs(c2 - c1)
    ch, k = mc(r, ans, [abs(p2[i] - p1[i]), abs(N2 - N1), c1, c2, ans + 10, ans - 10], lo=0, fmt=lambda v: "%d명" % v)
    return dict(type="mc", prompt="다음은 어느 학교 학생들의 %s 조사하여 나타낸 띠그래프입니다. 조사한 학생은 %d년에 %d명, %d년에 %d명입니다. %s 답한 학생은 %d년이 %d년보다 몇 명 %s?" % (
        jo(what, "을", "를"), y1, N1, y2, N2, jo(names[i], "이라고", "라고"), y2, y1, "더 많습니까" if more else "더 적습니까"),
                figure=band_svg([("%d년" % y1, names, p1, set()), ("%d년" % y2, names, p2, set())]), choices=ch, answer=k,
                why="%d년: %d × [[%d/100]] = %d (명), %d년: %d × [[%d/100]] = %d (명) → %d명 %s" % (y1, N1, p1[i], c1, y2, N2, p2[i], c2, ans, "더 많다" if more else "더 적다"),
                topic="두 띠그래프 비교", level="상")


def q11(r):
    m = r.choice([4, 5])
    what, names = theme(r, m)
    while True:
        p = parts(r, m)
        i = r.randrange(m)
        q = r.choice([20, 25, 40, 50, 60, 75, 30])
        N = r.choice([n for n in NICE_N if n >= 100])
        if (N * p[i] * q) % 10000 == 0:
            break
    ans = N * p[i] * q // 10000
    sex = r.choice(["남학생", "여학생"])
    wrong = [N * p[i] // 100, N * q // 100, p[i] * q // 100 if p[i] * q % 100 == 0 else ans + 2, N * p[i] // 100 - ans, ans + 5, ans - 5]
    ch, k = mc(r, ans, [w for w in wrong if w > 0 and w != ans], lo=0, fmt=lambda v: "%d명" % v)
    return dict(type="mc", prompt="학생 %d명을 대상으로 %s 조사하여 나타낸 띠그래프입니다. %s 답한 학생 중 %d %%가 %s일 때, %s 답한 %s 몇 명입니까?" % (
        N, jo(what, "을", "를"), jo(names[i], "이라고", "라고"), q, sex, jo(names[i], "이라고", "라고"), jo(sex, "은", "는")),
                figure=band_svg([("", names, p, set())]), choices=ch, answer=k,
                why="%s: %d × [[%d/100]] = %d (명), 그중 %s: %d × [[%d/100]] = %d (명)" % (names[i], N, p[i], N * p[i] // 100, sex, N * p[i] // 100, q, ans), topic="비율의 비율", level="상")


def q12(r):
    m = r.choice([4, 5])
    what, names = theme(r, m)
    p, (i, j, t) = ratio_pair(r, m, 3)
    S = 100 - p[i] - p[j]
    ans = p[i]
    ch, k = mcp(r, ans, [p[j], 100 - S, ans + 5, ans - 5, ans + 10])
    return dict(type="mc", prompt="다음은 %s 조사하여 나타낸 띠그래프인데 %s %s의 비율이 지워졌습니다. %s 차지하는 비율이 %s 차지하는 비율의 %d배일 때, %s 차지하는 비율은 몇 %%입니까?" % (
        jo(what, "을", "를"), jo(names[i], "과", "와"), names[j], jo(names[i], "이", "가"), jo(names[j], "이", "가"), t, jo(names[i], "이", "가")),
                figure=band_svg([("", names, p, {i, j})]), choices=ch, answer=k,
                why="두 항목의 합: 100 − %d = %d (%%). %s □ %%라 하면 □ × %d = %d, □ = %d → %s %d %%" % (S, 100 - S, jo(names[j], "을", "를"), t + 1, 100 - S, p[j], names[i], ans), topic="비율그래프의 빠진 값", level="상")


# ------------------------------------------------------------------ 서답·서술
def s13(r):
    m = r.choice([4, 5])
    what, names = theme(r, m)
    N = r.choice([n for n in NICE_N if n >= 100])
    p = parts(r, m)
    i, j = sorted(r.sample(range(m), 2))
    ans = N * (p[i] + p[j]) // 100
    return dict(type="short", prompt="학생 %d명을 대상으로 %s 조사하여 원그래프로 나타내려고 각 항목의 백분율을 구한 표입니다. %s %s 답한 학생은 모두 몇 명인지 구하시오." % (N, jo(what, "을", "를"), jo(names[i], "이나", "나"), jo(names[j], "이라고", "라고")),
                table={"head": [], "rows": [[what.replace("좋아하는 ", "").replace("가고 싶은 ", "")] + names + ["합계"], ["백분율(%)"] + [str(x) for x in p] + ["100"]]}, answer=str(ans), accept=["%d명" % ans], unit="명",
                why="(%d + %d) %% = %d %%, %d × [[%d/100]] = %d (명)" % (p[i], p[j], p[i] + p[j], N, p[i] + p[j], ans), topic="원그래프와 항목의 수", level="중")


def s14(r):
    what, names = theme(r, 5)
    N = r.choice([n for n in NICE_N if n >= 60])
    p = parts(r, 5)
    cnt = [N * x // 100 for x in p]
    order = list(range(5)); r.shuffle(order)
    names = [names[o] for o in order]; p = [p[o] for o in order]; cnt = [cnt[o] for o in order]
    i = r.randrange(5)
    rest = N - cnt[i]
    prompt = "다음은 학생 %d명을 대상으로 %s 조사한 표인데 %s 답한 학생 수가 지워졌습니다. 이 표를 원그래프로 나타낼 때, %s 차지하는 비율은 전체의 몇 %%인지 구하시오." % (
        N, jo(what, "을", "를"), jo(names[i], "이라고", "라고"), jo(names[i], "이", "가"))
    model = "%s 답한 학생은 %d − (%s) = %d − %d = %d (명). 비율은 %d ÷ %d × 100 = %d (%%)." % (
        jo(names[i], "이라고", "라고"), N, " + ".join(str(c) for j, c in enumerate(cnt) if j != i), N, rest, cnt[i], cnt[i], N, p[i])
    it = ess(prompt, "%d %%" % p[i], model, [("%s 학생 수 %d명을 구함" % (names[i], cnt[i]), 3), ("(학생 수) ÷ (전체) × 100으로 백분율을 구하는 식", 3), ("답 %d %%" % p[i], 2)], h=32,
             topic="표를 비율그래프로", level="중상")
    it["table"] = {"head": [], "rows": [[what.replace("좋아하는 ", "").replace("가고 싶은 ", "")] + names + ["합계"], ["학생 수(명)"] + ["?" if j == i else str(c) for j, c in enumerate(cnt)] + [str(N)]]}
    return it


def s15(r):
    m = 5
    what, names = theme(r, m)
    N = r.choice([n for n in NICE_N if n >= 100])
    p = parts(r, m)
    i = r.randrange(1, m)
    top = N * p[0] // 100; c = N * p[i] // 100
    head = "학생 %d명을 대상으로 %s 조사하여 나타낸 띠그래프인데 %s 차지하는 비율이 지워졌습니다. 다음 물음에 답하시오." % (N, jo(what, "을", "를"), jo(names[i], "이", "가"))
    p1 = "%s 차지하는 비율은 몇 %%인지 구하시오." % jo(names[i], "이", "가")
    p2 = "가장 많은 학생이 답한 %s 답한 학생은 %s 답한 학생보다 몇 명 더 많은지 구하시오." % (jo(names[0], "이라고", "라고"), jo(names[i], "이라고", "라고"))
    model = "(1) 100 − (%s) = %d (%%). (2) %s: %d × [[%d/100]] = %d (명), %s: %d × [[%d/100]] = %d (명) → %d − %d = %d (명)." % (
        " + ".join(str(x) for j, x in enumerate(p) if j != i), p[i], names[0], N, p[0], top, names[i], N, p[i], c, top, c, top - c)
    it = ess2(head, p1, p2, "(1) %d %% (2) %d명" % (p[i], top - c), model,
              [("(1) 백분율의 합이 100 %임을 이용한 식", 2), ("(1) %d %%" % p[i], 2), ("(2) %s %d명, %s %d명을 각각 구함" % (names[0], top, names[i], c), 3), ("(2) %d명" % (top - c), 3)],
              h=44, topic="띠그래프 해석", level="상")
    it["figure"] = band_svg([("", names, p, {i})])
    return it


def s16(r):
    m = 4
    what, names = theme(r, m)
    y1, y2 = r.choice([(2020, 2025), (2021, 2025), (2015, 2025), (2022, 2026)])
    p1, p2, N1, N2, i, c1, c2 = two_years(r, m, "rate_down_count_up")
    head = "다음은 어느 학교 학생들의 %s 조사하여 나타낸 띠그래프입니다. 조사한 학생은 %d년에 %d명, %d년에 %d명입니다. 다음 물음에 답하시오." % (jo(what, "을", "를"), y1, N1, y2, N2)
    p1t = "%s 답한 학생은 %d년과 %d년에 각각 몇 명인지 구하시오." % (jo(names[i], "이라고", "라고"), y1, y2)
    p2t = "'%s 답한 학생의 비율이 줄었으므로 학생 수도 줄었다.'는 말이 옳은지 판단하고, 그 까닭을 설명하시오." % jo(names[i], "이라고", "라고")
    model = ("(1) %d년: %d × [[%d/100]] = %d (명), %d년: %d × [[%d/100]] = %d (명). (2) 옳지 않다. 비율은 %d %%에서 %d %%로 줄었지만 조사한 전체 학생 수가 %d명에서 %d명으로 늘어서 "
             "학생 수는 %d명에서 %d명으로 %d명 늘었다. 비율그래프는 전체 수가 다르면 비율만으로 항목의 수를 비교할 수 없다." % (
                 y1, N1, p1[i], c1, y2, N2, p2[i], c2, p1[i], p2[i], N1, N2, c1, c2, c2 - c1))
    it = ess2(head, p1t, p2t, "(1) %d년 %d명, %d년 %d명 (2) 옳지 않다(학생 수는 %d명 늘었다)" % (y1, c1, y2, c2, c2 - c1), model,
              [("(1) %d년 %d명" % (y1, c1), 3), ("(1) %d년 %d명" % (y2, c2), 3), ("(2) 옳지 않다고 판단", 2),
               ("(2) 비율은 %d %%→%d %%로 줄었지만 학생 수는 %d명 늘었음을 수로 보임" % (p1[i], p2[i], c2 - c1), 3), ("(2) 전체 수가 달라 비율만으로 수를 비교할 수 없다는 까닭", 3)],
              h=56, topic="두 비율그래프 해석", level="최상")
    it["figure"] = band_svg([("%d년" % y1, names, p1, set()), ("%d년" % y2, names, p2, set())])
    return it


# ---- 정답 번호 쏠림 막기(예전 e56-line 과 같은 방식; common.py 는 그대로) ----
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
