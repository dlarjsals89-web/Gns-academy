"""GNS 공부 코인 경제 시뮬레이션
   python3 tools/coin-sim/sim.py

   목표: 열심히 공부한 학생이 한 달에 '밥 한 번'(약 10,000원)을 사 먹을 만큼 모으게 한다.
   환율: 상점의 상품권 기준 — 문화상품권 5,000원 = 2,000코인 → 1코인 = 2.5원 (기존 잔액 가치 유지)
         → 밥 한 번 10,000원 = 4,000코인

   가정 (학원 진도 기준 · 원장님이 바꿔 넣어 볼 수 있게 맨 위에 모아 둠)
     · 단원 수·시험 단계 수는 world.html 의 UNITS 실제 값 (초 32단원/83단계, 중 32/82, 고 37/102)
     · 한 달 공부량(단원 완공 수) : 성실 2.0 · 보통 1.2 · 느슨 0.5
     · 단계 시험 1회 통과 확률     : 성실 0.85 · 보통 0.65 · 느슨 0.45  (떨어지면 재응시 · 재응시 통과도 같은 코인)
     · 통과 점수 분포 → 95점 +10%, 100점 +20% 고득점 보너스 (exam-zone.html 규칙 그대로)
     · 진도표 배율(world.html coinMultOf) : 기존은 상한 없이 누적 진도 전체에 소급 → 새 설정은 1.2배 상한
"""
import random, statistics as stt

BANDS = {'초등': (32, 83), '중등': (32, 82), '고등': (37, 102)}
WON_PER_COIN = 2.5
MEAL_WON = 10000

PROFILES = {          # 한 달 단원 완공, 1회 통과 확률, (95점↑ 확률, 100점 확률)
    '성실': (2.0, 0.85, (0.35, 0.15)),
    '보통': (1.2, 0.65, (0.15, 0.05)),
    '느슨': (0.5, 0.45, (0.05, 0.01)),
}

CURRENT = {'초등': (10, 15), '중등': (40, 60), '고등': (150, 220)}     # (단계당, 단원 완공 보너스)
PROPOSED = {'초등': (500, 600), '중등': (500, 650), '고등': (520, 700)}

SHOP = [('🍬 마이쮸·사탕', 50), ('🥤 편의점 음료수', 200), ('🍜 컵라면 세트', 350),
        ('🏆 문화상품권 5,000원', 2000), ('🍚 밥 한 끼(1만 원) 목표', 4000)]


def month(table, band, prof, rng):
    units_pm, p_pass, (p95, p100) = PROFILES[prof]
    units, stages = BANDS[band]
    st_per_unit = stages / units
    c, f = table[band]
    # 이번 달 완공 단원 수 (포아송 비슷하게 흔들림)
    n_units = max(0, round(rng.gauss(units_pm, units_pm * 0.35)))
    coins, exams = 0, 0
    for _ in range(n_units):
        k = 3 if rng.random() < (st_per_unit - 2) else 2
        for s in range(k):
            while True:                       # 통과할 때까지 응시
                exams += 1
                if rng.random() < p_pass:
                    break
            base = c + (f if s == k - 1 else 0)
            r = rng.random()
            bonus = 0.2 if r < p100 else (0.1 if r < p95 else 0)
            coins += round(base * (1 + bonus))
    return coins, exams, n_units


def run(table, n=4000, seed=7):
    rng = random.Random(seed)
    res = {}
    for band in BANDS:
        for prof in PROFILES:
            xs = [month(table, band, prof, rng) for _ in range(n)]
            cs = [x[0] for x in xs]
            ex = sum(x[1] for x in xs) / n
            res[(band, prof)] = {
                'mean': stt.mean(cs), 'p25': sorted(cs)[n // 4], 'p75': sorted(cs)[3 * n // 4],
                'exams': ex, 'zero': sum(1 for c in cs if c == 0) / n,
            }
    return res


def won(c):
    return c * WON_PER_COIN


def report(name, table):
    r = run(table)
    print(f'\n=== {name} — 단계당/완공 보너스: {table} ===')
    print(f"{'':6}{'유형':4} {'월평균코인':>9} {'≈원':>8} {'밥한끼%':>7} {'시험/월':>6} {'코인0인달':>8}")
    for (band, prof), v in r.items():
        print(f"{band:6}{prof:4} {v['mean']:9.0f} {won(v['mean']):8,.0f} {won(v['mean'])/MEAL_WON*100:6.0f}% "
              f"{v['exams']:6.1f} {v['zero']*100:7.0f}%")
    return r


def cost(r, n_students=40, mix=(('성실', .25), ('보통', .5), ('느슨', .25))):
    tot = 0
    for band in BANDS:
        for prof, w in mix:
            tot += r[(band, prof)]['mean'] * w * n_students / len(BANDS)
    return won(tot)


def retro_demo():
    """기존 배율(상한 없음·소급)의 위험 — 1년 성실 고등학생 예시"""
    base = 0
    print('\n=== 진도표 배율 소급 예시 (새 코인표 · 고등 성실 12개월) ===')
    for m in range(1, 13):
        base += 2 * (2.76 * PROPOSED['고등'][0] + PROPOSED['고등'][1])
        built = 2 * m
        mult_old = 1 + built * 0.008 + (0.25 if m >= 6 else 0) + (0.25 if m >= 10 else 0) + 0.12
        mult_new = min(1.2, mult_old)
        if m in (3, 6, 10, 12):
            print(f'{m:2}개월: 누적 기본 {base:8,.0f} · 기존 배율 {mult_old:.2f} → {base*mult_old:9,.0f}'
                  f' / 상한 1.2 → {base*mult_new:9,.0f}  (차이 ≈ {won(base*(mult_old-mult_new)):,.0f}원)')


if __name__ == '__main__':
    rc = report('지금 설정', CURRENT)
    rp = report('새 설정', PROPOSED)
    print(f'\n학생 40명(성실 25% · 보통 50% · 느슨 25%) 한 달 상점 지출 추정: '
          f'지금 {cost(rc):,.0f}원 → 새 설정 {cost(rp):,.0f}원')
    print('\n=== 첫 보상까지 (새 설정 · 보통 학생) ===')
    for band in BANDS:
        per_exam = rp[(band, '보통')]['mean'] / max(1e-9, rp[(band, '보통')]['exams'])
        print(f'{band}: 시험 1번 ≈ {per_exam:,.0f}코인 ≈ {won(per_exam):,.0f}원 → ' +
              ', '.join(f'{n} {max(1, -(-p // per_exam)):.0f}번' for n, p in SHOP))
    retro_demo()
