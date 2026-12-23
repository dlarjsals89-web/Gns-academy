/* 자동 생성 — 직접 고치지 마세요. 원본: math-3d.html 의 교육과정 데이터 블록.
   다시 만들기: python3 tools/extract-curriculum.py */
/* GNS 영어수학 · 2022 개정 수학 교육과정 3D 맵 — curriculum data
   106 units, 5 domains, 12 tiers (초4 → 확률과 통계 → 수능 밖 심화). No student data anywhere in this file.
   2026-12-22: 2022 개정 재검토 — 평면도형의 이동(초4)·수의 범위와 어림하기(초5)·공간과 입체(초6) 신설, 미적분1·확통·미적분2·기하 소단원 분리(9·9·9·9), 기하 순서 이차곡선→공간→벡터.
   2026-12-20: 2022 개정 맞춤 — e34-num 큰 수 · e34-graph 막대+꺾은선 · e56-line 여러 가지 그래프 · 초6 원의 넓이(e56-carea) 신설 · 중2 통계(m2-stat) 삭제(중3과 겹침) · 미적분2 도함수의 활용·정적분의 활용 신설.
   2026-12-12: 초5 「다각형」(e56-poly) 삭제 · 확률과 통계 「경우의 수와 이항정리」(p-case) 신설 · 관문(gate) 9개 계산.
   (머리말의 단원 수가 101로 적혀 있던 것을 실제 배열(102)에 맞춰 고침 — 2026-12-12) */
const GNS = (function () {
  const DOMAINS = [
    { id: 'alg',  name: '수와 연산·대수', color: '#FBBF24' },
    { id: 'eq',   name: '방정식·부등식',  color: '#FB7185' },
    { id: 'fn',   name: '함수·해석',      color: '#38BDF8' },
    { id: 'geo',  name: '기하·도형',      color: '#34D399' },
    { id: 'stat', name: '확률·통계',      color: '#C084FC' }
  ];

  /* 학년·과정 티어 — 초4부터 시작해 수능 범위 끝(확률과 통계)에서 완주, 그 위는 수능 밖 심화 */
  const TIERS = [
    { id: 'e4',    label: '초4',             short: '초4',           stage: 'elem', exam: true  },
    { id: 'e5',    label: '초5',             short: '초5',           stage: 'elem', exam: true  },
    { id: 'e6',    label: '초6',             short: '초6',           stage: 'elem', exam: true  },
    { id: 'm1',    label: '중1',             short: '중1',           stage: 'mid',  exam: true  },
    { id: 'm2',    label: '중2',             short: '중2',           stage: 'mid',  exam: true  },
    { id: 'm3',    label: '중3',             short: '중3',           stage: 'mid',  exam: true  },
    { id: 'ch1',   label: '공통수학1',   short: '공통수학1',     stage: 'high', exam: true  },
    { id: 'ch2',   label: '공통수학2',   short: '공통수학2',     stage: 'high', exam: true  },
    { id: 'alg',   label: '대수',            short: '대수',          stage: 'high', exam: true  },
    { id: 'cal',   label: '미적분1',         short: '미적분1',       stage: 'high', exam: true  },
    { id: 'prob',  label: '확률과 통계',     short: '확률과통계',    stage: 'high', exam: true  },
    { id: 'adv',   label: '기하·미적분2',    short: '기하·미적2',    stage: 'high', exam: false },
  ];

  /* 수능 수학 완주 지점 — 2022 개정 수능 수학 범위는 공통수학1·2 + 선택(대수·미적분Ⅰ·확률과 통계)까지 */
  const GOAL = {
    title: '수능 수학 완공',
    short: '수능 완공',
    sub: '2022 개정 수능 수학 = 공통수학1·2 + 대수 · 미적분1 · 확률과 통계',
    note: '기하 · 미적분2는 수능 수학 범위 밖의 심화 확장입니다. 여기까지 오면 수능 수학은 이미 완공입니다.'
  };

  /* [id, 이름, 티어, 영역, 설명] — 티어 순서 = 초4 → 수능 범위 끝(확률과 통계) → 수능 밖 심화 */
  const UNITS = [
  /* ── 초4 ───────────────────────────────────── */
    ['e34-num',      '큰 수',                     'e4',    'alg',  '만·억·조까지 큰 수를 자릿값으로 읽고 쓰며 크기를 비교합니다.'],
    ['e34-mul',      '곱셈과 나눗셈',             'e4',    'alg',  '두 자리 수의 곱셈·나눗셈으로 계산의 폭을 넓힙니다.'],
    ['e34-frac',     '분수와 소수',               'e4',    'alg',  '전체를 나누어 나타내는 분수와 소수의 첫 개념입니다.'],
    ['e34-add',      '분수·소수의 덧셈과 뺄셈',   'e4',    'alg',  '같은 단위끼리 더하고 빼는 원리를 분수·소수로 옮깁니다.'],
    ['e34-plane',    '평면도형',                  'e4',    'geo',  '선분·직선·각, 다각형의 기본 요소를 익힙니다.'],
    ['e34-move',     '평면도형의 이동',           'e4',    'geo',  '밀기·뒤집기·돌리기로 도형이 어떻게 바뀌는지, 점의 이동을 위치와 방향으로 설명합니다.'],
    ['e34-angle',    '각도',                      'e4',    'geo',  '각의 크기를 재고 어림하며 도형의 성질을 수치로 봅니다.'],
    ['e34-circle',   '원',                        'e4',    'geo',  '원의 중심·반지름·지름과 컴퍼스 작도를 배웁니다.'],
    ['e34-tri',      '삼각형과 사각형',           'e4',    'geo',  '변과 각에 따라 도형을 분류하는 사고를 시작합니다.'],
    ['e34-meas',     '길이·시간·들이와 무게',     'e4',    'geo',  '단위를 정해 양을 재고 단위 사이를 환산합니다.'],
    ['e34-graph',    '막대그래프와 꺾은선그래프', 'e4',    'stat', '막대그래프로 크기를 비교하고 꺾은선그래프로 변화를 읽습니다.'],
    ['e34-rule',     '규칙 찾기',                 'e4',    'fn',   '수와 모양의 변화에서 규칙을 발견해 다음을 예상합니다.'],
    ['e34-polygon',  '다각형',                    'e4',    'geo',  '다각형·정다각형과 대각선의 뜻과 성질을 익힙니다.'],

  /* ── 초5 ───────────────────────────────────── */
    ['e56-mixed',    '자연수의 혼합 계산',        'e5',    'alg',  '계산 순서를 지켜 여러 연산이 섞인 식을 정확히 계산합니다.'],
    ['e56-est',      '수의 범위와 어림하기',      'e5',    'alg',  '이상·이하·초과·미만으로 범위를 나타내고 올림·버림·반올림으로 어림합니다.'],
    ['e56-div',      '약수와 배수',               'e5',    'alg',  '약수·배수·공약수·공배수로 수의 관계를 들여다봅니다.'],
    ['e56-fracop',   '약분과 통분',               'e5',    'alg',  '분수를 같은 크기로 맞추는 통분이 분수 계산의 열쇠입니다.'],
    ['e56-fracadd',  '분수의 덧셈과 뺄셈',        'e5',    'alg',  '통분을 이용해 분모가 다른 분수를 더하고 뺍니다.'],
    ['e56-fracmul',  '분수의 곱셈',               'e5',    'alg',  '"몇 분의 몇"이라는 곱셈의 새로운 의미를 익힙니다.'],
    ['e56-decmul',   '소수의 곱셈',               'e5',    'alg',  '소수점 위치의 규칙을 스스로 찾아냅니다.'],
    ['e56-cong',     '합동과 대칭',               'e5',    'geo',  '도형을 겹쳐 보고 뒤집고 돌려 보는 변환 감각을 만듭니다.'],
    ['e56-cuboid',   '직육면체',                  'e5',    'geo',  '면·모서리·꼭짓점으로 입체도형을 설명합니다.'],
    ['e56-area',     '다각형의 둘레와 넓이',      'e5',    'geo',  '넓이 공식을 만들어 쓰는 원리적 사고를 기릅니다.'],
    ['e56-pattern',  '규칙과 대응',               'e5',    'fn',   '두 양 사이의 대응 관계를 식으로 표현합니다.'],
    ['e56-avg',      '평균',                      'e5',    'stat', '자료를 하나의 값으로 요약해 비교하는 방법을 배웁니다.'],
    ['e56-prob',     '가능성',                    'e5',    'stat', '일어날 가능성을 수로 표현하는 확률의 출발점입니다.'],

  /* ── 초6 ───────────────────────────────────── */
    ['e56-fracdiv',  '분수의 나눗셈',             'e6',    'alg',  '곱셈의 역수 관계로 나눗셈을 곱셈으로 바꿔 계산합니다.'],
    ['e56-decdiv',   '소수의 나눗셈',             'e6',    'alg',  '나누어떨어지지 않는 경우까지 나눗셈을 확장합니다.'],
    ['e56-prism',    '각기둥과 각뿔',             'e6',    'geo',  '밑면과 옆면의 구조로 기둥과 뿔을 구분합니다.'],
    ['e56-round',    '원기둥·원뿔·구',            'e6',    'geo',  '곡면을 가진 입체도형의 요소를 이해합니다.'],
    ['e56-cube',     '공간과 입체',               'e6',    'geo',  '쌓기나무로 만든 입체를 위·앞·옆에서 본 모양으로 나타내고 쌓기나무 개수를 셉니다.'],
    ['e56-carea',    '원의 넓이',                 'e6',    'geo',  '원주와 원주율을 알고 원의 넓이를 어림하고 공식으로 구합니다.'],
    ['e56-vol',      '넓이와 부피',               'e6',    'geo',  '부피 단위와 겉넓이·부피 계산으로 공간 양감을 키웁니다.'],
    ['e56-ratio',    '비와 비율',                 'e6',    'fn',   '두 양을 비교하는 비율 개념은 중학 함수의 씨앗입니다.'],
    ['e56-prop',     '비례식과 비례배분',         'e6',    'fn',   '비의 성질로 미지의 값을 구하는 비례 사고를 완성합니다.'],
    ['e56-line',     '여러 가지 그래프',          'e6',    'stat', '그림그래프·띠그래프·원그래프로 자료의 비율을 나타내고 해석합니다.'],

  /* ── 중1 ───────────────────────────────────── */
    ['m1-prime',     '소인수분해',                'm1',    'alg',  '수를 소수의 곱으로 분해해 약수와 최대공약수를 구합니다.'],
    ['m1-int',       '정수와 유리수',             'm1',    'alg',  '음수를 도입해 사칙연산의 세계를 수직선 전체로 넓힙니다.'],
    ['m1-expr',      '문자의 사용과 식의 계산',   'm1',    'alg',  '수를 문자로 일반화하고 식을 간단히 정리합니다.'],
    ['m1-lineq',     '일차방정식',                'm1',    'eq',   '등식의 성질로 미지수를 구하는 방정식 풀이의 기본형입니다.'],
    ['m1-lineq-app', '일차방정식의 활용',         'm1',    'eq',   '문장을 식으로 번역해 실생활 문제를 해결합니다.'],
    ['m1-coord',     '좌표평면과 그래프',         'm1',    'fn',   '순서쌍과 좌표로 두 양의 관계를 평면 위에 그립니다.'],
    ['m1-prop',      '정비례와 반비례',           'm1',    'fn',   '비례 관계를 식과 그래프로 동시에 이해합니다.'],
    ['m1-basic',     '기본도형',                  'm1',    'geo',  '점·선·면과 위치 관계를 논리적으로 서술하는 첫걸음입니다.'],
    ['m1-construct', '작도와 합동',               'm1',    'geo',  '자와 컴퍼스만으로 도형을 그리고 합동 조건을 증명합니다.'],
    ['m1-planefig',  '평면도형의 성질',           'm1',    'geo',  '삼각형·다각형의 각과 변의 성질을 근거 있게 설명합니다.'],
    ['m1-solid',     '입체도형의 성질',           'm1',    'geo',  '회전체와 겉넓이·부피로 공간도형을 다룹니다.'],
    ['m1-stat',      '자료의 정리와 해석',        'm1',    'stat', '대푯값과 도수분포표·히스토그램으로 자료의 분포를 읽습니다.'],

  /* ── 중2 ───────────────────────────────────── */
    ['m2-rat',       '유리수와 순환소수',         'm2',    'alg',  '분수를 소수로, 소수를 분수로 자유롭게 바꿉니다.'],
    ['m2-poly',      '식의 계산',                 'm2',    'alg',  '지수법칙과 다항식의 사칙연산을 정리합니다.'],
    ['m2-ineq',      '일차부등식',                'm2',    'eq',   '부등호의 방향이 바뀌는 조건까지 담은 부등식 풀이입니다.'],
    ['m2-sys',       '연립일차방정식',            'm2',    'eq',   '두 미지수를 소거해 동시에 만족하는 값을 찾습니다.'],
    ['m2-linfn',     '일차함수와 그래프',         'm2',    'fn',   '기울기와 절편으로 직선을 해석하는 함수의 첫 장입니다.'],
    ['m2-linfn-eq',  '일차함수와 일차방정식',     'm2',    'fn',   '그래프의 교점이 연립방정식의 해임을 연결합니다.'],
    ['m2-case',      '경우의 수',                 'm2',    'stat', '합의 법칙과 곱의 법칙으로 세는 전략을 세웁니다.'],
    ['m2-prob',      '확률',                      'm2',    'stat', '경우의 수로 확률을 계산하고 그 성질을 익힙니다.'],
    ['m2-trig',      '삼각형의 성질',             'm2',    'geo',  '이등변삼각형과 직각삼각형의 성질을 증명합니다.'],
    ['m2-quad',      '사각형의 성질',             'm2',    'geo',  '평행사변형·마름모·사각형 사이의 포함 관계를 정리합니다.'],
    ['m2-sim',       '도형의 닮음',               'm2',    'geo',  '닮음비로 길이와 넓이의 관계를 설명합니다.'],
    ['m2-pyth',      '피타고라스 정리',           'm2',    'geo',  '직각삼각형의 세 변 사이의 관계를 증명하고 활용합니다.'],

  /* ── 중3 ───────────────────────────────────── */
    ['m3-sqrt',      '제곱근과 실수',             'm3',    'alg',  '무리수를 도입해 수 체계를 실수로 완성합니다.'],
    ['m3-factor',    '인수분해',                  'm3',    'alg',  '식을 곱의 꼴로 바꿔 방정식과 함수의 열쇠를 만듭니다.'],
    ['m3-quadeq',    '이차방정식',                'm3',    'eq',   '인수분해·근의 공식으로 이차방정식을 해결합니다.'],
    ['m3-quadfn',    '이차함수',                  'm3',    'fn',   '포물선의 꼭짓점과 축으로 최댓값·최솟값을 다룹니다.'],
    ['m3-sin',       '삼각비',                    'm3',    'geo',  '직각삼각형의 변의 비로 각과 길이를 연결합니다.'],
    ['m3-circle',    '원의 성질',                 'm3',    'geo',  '원주각·접선의 성질로 원 도형을 증명합니다.'],
    ['m3-stat',      '통계적 문제해결',           'm3',    'stat', '문제 설정부터 결론까지 통계적 탐구 과정을 경험합니다.'],

  /* ── 공통수학1(상) ─────────────────────────── */
    ['h1-poly',      '다항식의 연산',             'ch1',   'alg',  '다항식의 사칙연산과 곱셈 공식을 고등 수준으로 정리합니다.'],
    ['h1-rem',       '항등식과 나머지정리',       'ch1',   'alg',  '항등식의 원리로 나머지와 인수를 계산합니다.'],
    ['h1-factor',    '인수분해(고등)',            'ch1',   'alg',  '복잡한 다항식을 인수분해하는 여러 기법을 익힙니다.'],
    ['h1-complex',   '복소수',                    'ch1',   'alg',  '허수 단위를 도입해 수의 범위를 복소수로 확장합니다.'],
    ['h1-quadeq',    '이차방정식(고등)',          'ch1',   'eq',   '판별식과 근과 계수의 관계로 해의 성질을 분석합니다.'],
    ['h1-quadfn',    '이차방정식과 이차함수',     'ch1',   'fn',   '그래프와 x축의 교점으로 방정식의 해를 해석합니다.'],
    ['h1-eqineq',    '여러 가지 방정식과 부등식', 'ch1',   'eq',   '삼차·사차·연립·이차부등식까지 해법을 넓힙니다.'],
    ['h1-perm',      '경우의 수(순열과 조합)',    'ch1',   'stat', '배열과 선택을 세는 공식을 세워 경우의 수를 계산합니다.'],
    ['h1-matrix',    '행렬',                      'ch1',   'alg',  '행렬의 연산과 그 구조를 다루는 새로운 대수 영역입니다.'],

  /* ── 공통수학2(하) ─────────────────────────── */
    ['h2-plane',     '좌표평면',                  'ch2',   'geo',  '두 점 사이의 거리와 선분의 내분으로 좌표 위 도형을 계산합니다.'],
    ['h2-line',      '직선의 방정식',             'ch2',   'geo',  '직선을 방정식으로 표현하고 두 직선의 평행·수직을 판별합니다.'],
    ['h2-circle',    '원의 방정식',               'ch2',   'geo',  '원을 방정식으로 나타내고 원과 직선의 위치 관계를 해석합니다.'],
    ['h2-move',      '도형의 이동',               'ch2',   'geo',  '평행이동·대칭이동으로 도형과 그래프가 옮겨지는 규칙을 다룹니다.'],
    ['h2-set',       '집합',                      'ch2',   'alg',  '집합의 뜻과 포함 관계, 합집합·교집합·여집합의 연산을 다룹니다.'],
    ['h2-prop',      '명제',                      'ch2',   'alg',  '명제와 조건, 역·대우, 필요·충분조건과 증명으로 논리를 세웁니다.'],
    ['h2-func',      '함수',                      'ch2',   'fn',   '합성함수·역함수로 함수 개념을 고등 수준으로 완성합니다.'],
    ['h2-ratfn',     '유리함수',                  'ch2',   'fn',   '유리식의 계산과 유리함수 y = k/(x−p) + q 의 그래프·점근선을 다룹니다.'],
    ['h2-irrfn',     '무리함수',                  'ch2',   'fn',   '무리식의 계산과 무리함수 y = √(a(x−p)) + q 의 그래프·변환을 다룹니다.'],

  /* ── 대수 ──────────────────────────────────── */
    ['s-exp',        '지수와 로그',               'alg',   'alg',  '지수법칙을 실수로 넓히고 그 역인 로그를 정의합니다.'],
    ['s-expfn',      '지수함수와 로그함수',       'alg',   'fn',   '지수·로그 함수의 그래프와 실생활 모델을 다룹니다.'],
    ['s-trig',       '삼각함수',                  'alg',   'fn',   '일반각·호도법으로 삼각함수를 정의하고 관계식을 익힙니다.'],
    ['s-trigfn',     '삼각함수의 그래프',         'alg',   'fn',   '사인·코사인·탄젠트 함수의 그래프와 주기·최대·최소를 다룹니다.'],
    ['s-trigapp',    '삼각함수의 활용',           'alg',   'fn',   '삼각방정식·부등식과 사인·코사인 법칙으로 문제를 풉니다.'],
    ['s-seq',        '등차수열과 등비수열',       'alg',   'fn',   '규칙적인 수의 나열을 일반항과 점화식으로 표현합니다.'],
    ['s-seqsum',     '여러 가지 수열',            'alg',   'fn',   '합의 기호 Σ와 여러 가지 수열의 합을 구합니다.'],
    ['s-induct',     '수학적 귀납법',             'alg',   'fn',   '수열의 귀납적 정의와 수학적 귀납법으로 증명하는 힘을 기릅니다.'],

  /* ── 미적분1 ───────────────────────────────── */
    ['c1-limit',     '함수의 극한',               'cal',   'fn',   '다가가는 방식으로 함수의 값을 따지고 극한의 성질로 계산합니다.'],
    ['c1-cont',      '함수의 연속',               'cal',   'fn',   '연속의 뜻과 성질, 최대·최소 정리와 사잇값 정리를 다룹니다.'],
    ['c1-diff',      '미분계수와 도함수',         'cal',   'fn',   '순간변화율로 도함수를 정의하고 미분 공식을 익힙니다.'],
    ['c1-tan',       '접선의 방정식과 평균값 정리', 'cal', 'fn',   '곡선 위의 접선을 구하고 롤의 정리·평균값 정리를 이해합니다.'],
    ['c1-incdec',    '함수의 증가·감소와 극대·극소', 'cal', 'fn',  '도함수의 부호로 증가·감소를 판정하고 극값을 구합니다.'],
    ['c1-diffapp',   '도함수의 활용',             'cal',   'fn',   '그래프 개형·최대최소·방정식과 부등식·속도와 가속도에 미분을 씁니다.'],
    ['c1-indef',     '부정적분',                  'cal',   'fn',   '미분의 역연산으로 다항함수의 부정적분을 구합니다.'],
    ['c1-int',       '정적분',                    'cal',   'fn',   '정적분의 뜻과 성질, 미적분의 기본정리를 다룹니다.'],
    ['c1-intapp',    '정적분의 활용',             'cal',   'fn',   '넓이·속도·거리 등 정적분으로 양을 계산합니다.'],

  /* ── 확률과 통계 ───────────────────────────── */
    ['p-perm',       '여러 가지 순열',            'prob',  'stat', '중복순열과 같은 것이 있는 순열로 경우의 수를 셉니다.'],
    ['p-comb',       '중복조합',                  'prob',  'stat', '중복을 허락해 순서 없이 고르는 경우의 수를 셉니다.'],
    ['p-binom',      '이항정리',                  'prob',  'stat', '이항정리로 전개식의 계수를 구하고 이항계수의 성질을 탐구합니다.'],
    ['p-prob',       '확률의 뜻과 활용',          'prob',  'stat', '확률의 공리와 덧셈정리, 여사건의 확률로 확률 계산을 체계화합니다.'],
    ['p-cond',       '조건부확률',                'prob',  'stat', '조건이 주어졌을 때의 확률과 확률의 곱셈정리를 다룹니다.'],
    ['p-indep',      '사건의 독립과 독립시행',    'prob',  'stat', '두 사건의 독립·종속을 판정하고 독립시행의 확률을 구합니다.'],
    ['p-dist',       '이산확률분포와 이항분포',   'prob',  'stat', '이산확률변수의 평균·분산과 이항분포를 이해합니다.'],
    ['p-normal',     '연속확률분포와 정규분포',   'prob',  'stat', '연속확률변수와 정규분포·표준정규분포로 확률을 구합니다.'],
    ['p-est',        '통계적 추정',               'prob',  'stat', '표본으로 모평균·모비율을 추정하는 원리를 배웁니다.'],

  /* ── 미적분2 · 기하 (수능 밖 심화) ──────────── */
    ['c2-seq',       '수열의 극한',               'adv',   'fn',   '무한수열의 수렴·발산과 극한값의 계산을 다룹니다.'],
    ['c2-series',    '급수',                      'adv',   'fn',   '급수의 수렴과 등비급수의 합을 구합니다.'],
    ['c2-expdiff',   '지수함수와 로그함수의 미분', 'adv',  'fn',   '지수·로그함수의 극한과 도함수를 구합니다.'],
    ['c2-trigdiff',  '삼각함수의 미분',           'adv',   'fn',   '삼각함수의 덧셈정리와 극한으로 삼각함수를 미분합니다.'],
    ['c2-diff',      '여러 가지 미분법',          'adv',   'fn',   '몫·합성함수·매개변수·음함수·역함수의 미분과 이계도함수를 익힙니다.'],
    ['c2-diffapp',   '도함수의 활용(미적분2)',    'adv',   'fn',   '지수·로그·삼각함수의 극값·변곡점·그래프 개형과 속도·가속도를 다룹니다.'],
    ['c2-intfn',     '여러 가지 함수의 적분',     'adv',   'fn',   '지수·로그·삼각함수 등 여러 가지 함수의 부정적분을 구합니다.'],
    ['c2-int',       '치환적분과 부분적분',       'adv',   'fn',   '치환적분법과 부분적분법으로 적분을 계산합니다.'],
    ['c2-intapp',    '정적분의 활용(미적분2)',    'adv',   'fn',   '정적분과 급수, 넓이·부피, 움직인 거리를 여러 함수로 구합니다.'],
    ['g-parab',      '포물선',                    'adv',   'geo',  '초점과 준선으로 포물선의 방정식과 성질을 다룹니다.'],
    ['g-ellipse',    '타원',                      'adv',   'geo',  '두 초점까지 거리의 합으로 타원의 방정식과 성질을 다룹니다.'],
    ['g-hyper',      '쌍곡선',                    'adv',   'geo',  '두 초점까지 거리의 차로 쌍곡선의 방정식과 점근선을 다룹니다.'],
    ['g-conic',      '이차곡선과 직선',           'adv',   'geo',  '이차곡선과 직선의 위치 관계와 접선의 방정식을 구합니다.'],
    ['g-space',      '직선과 평면의 위치 관계',   'adv',   'geo',  '공간에서 직선·평면의 위치 관계, 삼수선의 정리, 정사영을 다룹니다.'],
    ['g-coord',      '공간좌표',                  'adv',   'geo',  '공간좌표로 두 점 사이 거리·내분점과 구의 방정식을 구합니다.'],
    ['g-vector',     '벡터의 연산',               'adv',   'geo',  '벡터의 뜻과 덧셈·뺄셈·실수배를 다룹니다.'],
    ['g-dot',        '벡터의 성분과 내적',        'adv',   'geo',  '평면벡터의 성분과 내적으로 길이·각을 계산합니다.'],
    ['g-veceq',      '벡터와 도형의 방정식',      'adv',   'geo',  '벡터로 직선과 원의 방정식을 나타냅니다.'],
  ];

  /* 선수 → 후수 */
  const EDGES = [  /* 선수 → 후수 — 2022 개정 교육과정 기준 재정비(2026-12-18): '먼저 반드시 알아야 하는 단원'만, 간접 선수는 사슬로 */
    ['e34-num','e34-mul'], ['e34-mul','e34-frac'], ['e34-frac','e34-add'], ['e34-plane','e34-angle'], ['e34-plane','e34-circle'],
    ['e34-angle','e34-tri'], ['e34-num','e34-meas'], ['e34-num','e34-graph'], ['e34-num','e34-rule'], ['e34-tri','e34-polygon'], ['e34-plane','e34-move'], ['e34-move','e56-cong'], ['e34-num','e56-est'], ['e56-cuboid','e56-cube'], ['e56-prism','e56-cube'],
    ['e34-mul','e56-mixed'], ['e56-mixed','e56-div'], ['e56-div','e56-fracop'], ['e34-frac','e56-fracop'], ['e56-fracop','e56-fracadd'],
    ['e34-add','e56-fracadd'], ['e56-fracop','e56-fracmul'], ['e56-fracmul','e56-decmul'], ['e34-add','e56-decmul'], ['e34-tri','e56-cong'],
    ['e34-tri','e56-cuboid'], ['e34-polygon','e56-area'], ['e34-meas','e56-area'], ['e34-rule','e56-pattern'], ['e34-graph','e56-avg'],
    ['e56-mixed','e56-avg'], ['e34-frac','e56-prob'],

    ['e56-fracmul','e56-fracdiv'], ['e56-decmul','e56-decdiv'], ['e56-fracdiv','e56-decdiv'], ['e56-cuboid','e56-prism'], ['e56-prism','e56-round'],
    ['e34-circle','e56-carea'], ['e56-area','e56-carea'], ['e56-carea','e56-round'], ['e56-carea','m1-planefig'], ['e34-circle','e56-round'], ['e56-area','e56-vol'], ['e56-cuboid','e56-vol'], ['e34-circle','e56-vol'], ['e56-fracop','e56-ratio'],
    ['e56-pattern','e56-ratio'], ['e56-ratio','e56-prop'], ['e56-fracdiv','e56-prop'], ['e34-graph','e56-line'],

    ['e56-div','m1-prime'], ['e56-fracadd','m1-int'], ['e56-decdiv','m1-int'], ['m1-int','m1-expr'], ['e56-pattern','m1-expr'],
    ['m1-expr','m1-lineq'], ['m1-lineq','m1-lineq-app'], ['m1-int','m1-coord'], ['e56-pattern','m1-coord'], ['m1-coord','m1-prop'],
    ['m1-expr','m1-prop'], ['e56-prop','m1-prop'], ['e34-plane','m1-basic'], ['e34-angle','m1-basic'], ['m1-basic','m1-construct'],
    ['e56-cong','m1-construct'], ['m1-basic','m1-planefig'], ['e34-polygon','m1-planefig'], ['e56-vol','m1-planefig'], ['e56-prism','m1-solid'],
    ['e56-round','m1-solid'], ['e56-vol','m1-solid'], ['m1-planefig','m1-solid'], ['e56-avg','m1-stat'], ['e56-line','m1-stat'],
    ['m1-int','m2-rat'], ['m1-prime','m2-rat'], ['e56-decdiv','m2-rat'], ['m1-expr','m2-poly'], ['m1-prime','m2-poly'],
    ['m1-lineq','m2-ineq'], ['m1-lineq','m2-sys'], ['m1-lineq-app','m2-sys'], ['m1-prop','m2-linfn'], ['m1-lineq','m2-linfn'],
    ['m2-linfn','m2-linfn-eq'], ['m2-sys','m2-linfn-eq'], ['e56-prob','m2-case'], ['m2-case','m2-prob'], ['e56-prob','m2-prob'],
    ['m1-construct','m2-trig'], ['m1-planefig','m2-trig'], ['m2-trig','m2-quad'], ['m2-trig','m2-sim'], ['m2-quad','m2-sim'],
    ['e56-prop','m2-sim'], ['m2-sim','m2-pyth'], ['e56-area','m2-pyth'],

    ['m2-rat','m3-sqrt'], ['m2-poly','m3-sqrt'], ['m2-pyth','m3-sqrt'], ['m1-prime','m3-sqrt'], ['m2-poly','m3-factor'],
    ['m1-prime','m3-factor'], ['m3-factor','m3-quadeq'], ['m3-sqrt','m3-quadeq'], ['m2-linfn','m3-quadfn'], ['m3-quadeq','m3-quadfn'],
    ['m2-sim','m3-sin'], ['m2-pyth','m3-sin'], ['m3-sqrt','m3-sin'], ['m2-trig','m3-circle'], ['m1-planefig','m3-circle'],
    ['m2-pyth','m3-circle'], ['m1-stat','m3-stat'], ['m3-sqrt','m3-stat'],

    ['m2-poly','h1-poly'], ['m3-factor','h1-poly'], ['h1-poly','h1-rem'], ['h1-rem','h1-factor'], ['m3-factor','h1-factor'],
    ['m3-sqrt','h1-complex'], ['m3-quadeq','h1-complex'], ['h1-poly','h1-complex'], ['h1-complex','h1-quadeq'], ['h1-factor','h1-quadeq'],
    ['m3-quadeq','h1-quadeq'], ['h1-quadeq','h1-quadfn'], ['m3-quadfn','h1-quadfn'], ['h1-quadeq','h1-eqineq'], ['h1-quadfn','h1-eqineq'],
    ['h1-factor','h1-eqineq'], ['m2-ineq','h1-eqineq'], ['m2-sys','h1-eqineq'], ['m2-case','h1-perm'], ['m2-sys','h1-matrix'],
    ['m1-int','h1-matrix'],

    ['m1-coord','h2-plane'], ['m2-sim','h2-plane'], ['m2-pyth','h2-plane'], ['m3-sqrt','h2-plane'], ['h2-plane','h2-line'],
    ['m2-linfn','h2-line'], ['m2-linfn-eq','h2-line'], ['h2-plane','h2-circle'], ['h2-line','h2-circle'], ['m3-circle','h2-circle'],
    ['h1-quadeq','h2-circle'], ['h2-line','h2-move'], ['h2-circle','h2-move'], ['m3-quadfn','h2-move'], ['m1-prime','h2-set'],
    ['m2-ineq','h2-prop'], ['h2-set','h2-prop'], ['h2-set','h2-func'], ['m2-linfn','h2-func'], ['h1-quadfn','h2-func'], ['h2-func','h2-ratfn'],
    ['h2-move','h2-ratfn'], ['h1-factor','h2-ratfn'], ['h2-ratfn','h2-irrfn'], ['h2-func','h2-irrfn'], ['m3-sqrt','h2-irrfn'],

    ['m2-poly','s-exp'], ['m3-sqrt','s-exp'], ['s-exp','s-expfn'], ['h2-func','s-expfn'], ['h2-move','s-expfn'],
    ['m3-sin','s-trig'], ['h2-func','s-trig'], ['h2-circle','s-trig'], ['s-trig','s-trigfn'], ['s-trigfn','s-trigapp'], ['m3-circle','s-trigapp'],
    ['m2-pyth','s-trigapp'], ['h2-func','s-seq'], ['m2-linfn','s-seq'], ['s-exp','s-seq'], ['s-seq','s-seqsum'], ['s-seqsum','s-induct'],
    ['h2-set','s-seqsum'],

    ['h2-func','c1-limit'], ['h2-ratfn','c1-limit'], ['h2-irrfn','c1-limit'], ['c1-limit','c1-cont'], ['c1-cont','c1-diff'], ['h2-line','c1-diff'], ['h1-poly','c1-diff'],
    ['c1-diff','c1-tan'], ['h2-line','c1-tan'], ['c1-diff','c1-incdec'], ['h1-eqineq','c1-incdec'], ['c1-incdec','c1-diffapp'], ['c1-tan','c1-diffapp'],
    ['c1-diff','c1-indef'], ['c1-indef','c1-int'], ['c1-int','c1-intapp'], ['c1-diffapp','c1-intapp'], ['h1-eqineq','c1-intapp'],

    ['h1-perm','p-perm'], ['p-perm','p-comb'], ['p-comb','p-binom'], ['p-perm','p-prob'], ['m2-prob','p-prob'], ['h2-set','p-prob'],
    ['p-prob','p-cond'], ['p-cond','p-indep'], ['p-indep','p-dist'], ['p-binom','p-dist'], ['s-seqsum','p-dist'], ['m3-stat','p-dist'],
    ['p-dist','p-normal'], ['p-normal','p-est'], ['m3-stat','p-est'],

    ['s-seq','c2-seq'], ['s-seqsum','c2-seq'], ['c1-limit','c2-seq'], ['c2-seq','c2-series'], ['s-expfn','c2-expdiff'], ['c1-diff','c2-expdiff'],
    ['s-trig','c2-trigdiff'], ['c2-expdiff','c2-trigdiff'], ['c2-trigdiff','c2-diff'], ['c1-diffapp','c2-diff'], ['c2-diff','c2-diffapp'],
    ['c1-diffapp','c2-diffapp'], ['c2-diff','c2-intfn'], ['c1-int','c2-intfn'], ['c2-intfn','c2-int'], ['c2-int','c2-intapp'], ['c1-intapp','c2-intapp'],
    ['c2-diffapp','c2-intapp'], ['c2-series','c2-intapp'],
    ['h2-move','g-parab'], ['m3-quadfn','g-parab'], ['h2-circle','g-ellipse'], ['g-parab','g-ellipse'], ['g-ellipse','g-hyper'], ['g-hyper','g-conic'],
    ['h1-quadeq','g-conic'], ['m1-solid','g-space'], ['m2-pyth','g-space'], ['m3-sin','g-space'], ['g-space','g-coord'], ['h2-plane','g-coord'],
    ['h2-plane','g-vector'], ['h2-line','g-vector'], ['g-vector','g-dot'], ['m3-sin','g-dot'], ['g-dot','g-veceq'], ['h2-circle','g-veceq'],
  ];

  /* 상담용 발표 코스 (스텝 = 단원 + 설명) */
  const STORIES = [
    {
      id: 'eq-fn', title: '방정식 → 함수 라인', desc: '식을 푸는 힘이 그래프로, 그래프가 미적으로',
      steps: [
        ['m1-lineq',     '중1 일차방정식. 미지수를 등식의 성질로 풀어내는 첫 단추입니다.'],
        ['m3-quadeq',    '중3 이차방정식. 인수분해와 근의 공식으로 해의 폭이 넓어집니다.'],
        ['m3-quadfn',    '같은 식을 그래프로 보면 최댓값·최솟값 문제가 됩니다.'],
        ['h2-func',      '고1 함수. 합성과 역함수로 관계 자체를 다루기 시작합니다.'],
        ['s-expfn',      '지수·로그 함수는 성장과 감소를 식으로 설명합니다.'],
        ['c1-diffapp',   '미적분에서는 이 그래프의 기울기와 극값을 계산합니다.']
      ]
    },
    {
      id: 'geo-trig', title: '기하 → 삼각함수 라인', desc: '도형 증명이 주기 함수로 이어지는 길',
      steps: [
        ['m1-planefig',  '중1 평면도형의 성질. 근거를 대고 설명하는 증명의 시작입니다.'],
        ['m2-sim',       '닮음은 길이의 비를 다루는 강력한 도구가 됩니다.'],
        ['m2-pyth',      '피타고라스 정리로 직각삼각형의 세 변이 하나로 묶입니다.'],
        ['m3-sin',       '그 비를 각의 함수로 보는 순간이 삼각비입니다.'],
        ['s-trig',       '고등 삼각함수는 각을 실수 전체로 넓혀 주기 그래프를 그립니다.'],
        ['c2-diff',      '삼각함수의 미분까지 가면 파동·회전 문제를 계산할 수 있습니다.']
      ]
    },
    {
      id: 'num-calc', title: '수와 연산 → 미적분 라인', desc: '초등 분수에서 시작해 미분까지',
      steps: [
        ['e56-fracop',   '초5 약분과 통분. 분수를 같은 크기로 맞추는 감각입니다.'],
        ['m1-int',       '중1 정수와 유리수. 음수까지 수의 세계가 넓어집니다.'],
        ['m3-factor',    '중3 인수분해. 식을 곱의 꼴로 바꾸는 기술이 됩니다.'],
        ['h1-poly',      '공통수학1 다항식의 연산으로 식 계산이 완성됩니다.'],
        ['c1-limit',     '미적분의 극한은 "가까이 가면 어떻게 되는가"를 묻습니다.'],
        ['c1-diff',      '그 답이 순간변화율, 곧 미분입니다.']
      ]
    },
    {
      id: 'prob-stat', title: '확률·통계 라인', desc: '세는 기술에서 데이터 판단까지',
      steps: [
        ['e56-prob',     '초5 가능성. 일어날 일을 수로 표현하기 시작합니다.'],
        ['m2-case',      '중2 경우의 수. 빠짐없이 세는 전략을 세웁니다.'],
        ['m2-prob',      '그 경우의 수로 확률을 계산합니다.'],
        ['h1-perm',      '공통수학1 순열과 조합으로 계산이 일반화됩니다.'],
        ['p-cond',       '조건부확률은 정보가 주어졌을 때의 확률입니다.'],
        ['p-est',        '표본으로 전체를 추정하는 통계적 사고로 마무리됩니다.']
      ]
    },
    {
      id: 'journey', title: '초등 → 고등 전체 여정', desc: '학부모 상담용 큰 그림',
      steps: [
        ['e34-frac',     '초등에서 처음 만나는 분수와 소수. 여기서 수 감각이 결정됩니다.'],
        ['e56-prop',     '비례 사고는 중학 함수의 씨앗입니다.'],
        ['m1-lineq',     '중1 방정식으로 "모르는 값을 구하는" 훈련을 시작합니다.'],
        ['m2-linfn',     '중2 일차함수에서 그래프와 식이 만납니다.'],
        ['m3-quadfn',    '중3 이차함수까지 오면 고등 과정의 절반이 보입니다.'],
        ['h2-func',      '공통수학2 함수·도형의 방정식이 대학 진학 과정의 토대입니다.'],
        ['c1-limit',     '미적분1은 지금까지의 모든 단원이 모이는 지점, 곧 수능 수학의 끝입니다.']
      ]
    }
  ];

  /* 예시 진도: 이 단원들이 지금 "진행중"이라고 가정 (실제 운영 시 카드에서 클릭해 변경) */
  const SAMPLE_ACTIVE = ['m2-prob', 'm3-quadfn', 'h1-eqineq'];

  /* ── 수능 필수 단원 (서랍 앞면 붉은 테두리) ─────────────────────────
     근거 — 2026년 12월 확인:
       · 2028학년도 수능 수학 출제 범위 = 대수 · 미적분Ⅰ · 확률과 통계 (교육부 2028 대입개편,
         한국교육과정평가원 「2028학년도 수능 예시문항 안내」 2025.4) → 세 과목 단원은 매년 직접 출제.
       · 평가원은 “출제 범위 이외 공통 과목인 공통수학1·2의 내용은 간접적으로 출제 범위에 포함”이라고 밝힘
         → 공통수학1·2 단원은 선수 개념으로 반드시 필요.
       · 중등 직결 핵심 = 고등 첫 단원·수능 개념으로 바로 이어지는 단원
         (중3 인수분해→공통수학1 다항식, 이차함수→미적분 그래프, 삼각비→대수 삼각함수 등).
       · 기하 · 미적분Ⅱ는 2028 수능 범위에서 제외(진로선택) → 붉은 테두리 없음. */
  const NEED = {
    direct: ['s-exp', 's-expfn', 's-trig', 's-trigfn', 's-trigapp', 's-seq', 's-seqsum', 's-induct',
             'c1-limit', 'c1-cont', 'c1-diff', 'c1-tan', 'c1-incdec', 'c1-diffapp', 'c1-indef', 'c1-int', 'c1-intapp',
             'p-perm', 'p-comb', 'p-binom', 'p-prob', 'p-cond', 'p-indep', 'p-dist', 'p-normal', 'p-est'],
    common: ['h1-poly', 'h1-rem', 'h1-factor', 'h1-complex', 'h1-quadeq', 'h1-quadfn',
             'h1-eqineq', 'h1-perm', 'h1-matrix',
             'h2-plane', 'h2-line', 'h2-circle', 'h2-move', 'h2-set', 'h2-prop', 'h2-func', 'h2-ratfn', 'h2-irrfn'],
    middle: ['m1-lineq', 'm2-linfn', 'm2-sim', 'm2-pyth',
             'm3-sqrt', 'm3-factor', 'm3-quadeq', 'm3-quadfn', 'm3-sin', 'm3-circle']
  };

  const NEED_WHY = {
    direct: '2028 수능 수학 직접 출제 과목(대수 · 미적분Ⅰ · 확률과 통계)입니다. 해마다 빠짐없이 출제됩니다.',
    common: '평가원이 공통수학1·2를 2028 수능 출제 범위에 간접 포함으로 밝혔습니다. 대수·미적분Ⅰ의 선수 개념이라 반드시 거쳐야 합니다.',
    middle: '중등에서 고등 첫 단원·수능 개념으로 바로 이어지는 직결 단원입니다.'
  };

  const NEED_UNIT_WHY = {
    'm1-lineq':   '중1 일차방정식 → 공통수학1 방정식·부등식으로 그대로 이어집니다.',
    'm2-linfn':   '일차함수 그래프 해석은 수능 함수·미적분 그래프 문항의 기본기입니다.',
    'm2-sim':     '닮음비는 삼각비·도형의 방정식·벡터로 이어지는 도형 도구의 뿌리입니다.',
    'm2-pyth':    '피타고라스 정리는 삼각비와 삼각함수, 좌표평면 거리 계산의 바탕입니다.',
    'm3-sqrt':    '제곱근·실수 → 공통수학1 복소수와 근의 공식 계산의 기초입니다.',
    'm3-factor':  '중3 인수분해 → 공통수학1 다항식 첫 단원과 직접 연결됩니다.',
    'm3-quadeq':  '이차방정식 → 공통수학1 방정식·부등식·판별식으로 확장됩니다.',
    'm3-quadfn':  '이차함수 그래프 → 수능 미적분의 그래프 개형·최대최소 문항의 뿌리입니다.',
    'm3-sin':     '삼각비는 대수 삼각함수의 출발점입니다.',
    'm3-circle':  '원의 성질 → 공통수학2 원의 방정식으로 이어집니다.',
    'h2-plane':   '좌표평면의 두 점 사이 거리·내분은 직선·원의 방정식과 평면벡터의 바탕입니다.',
    'h2-line':    '직선의 방정식은 평면벡터·이차곡선, 미분의 접선 문제로 이어집니다.',
    'h2-circle':  '원의 방정식은 이차곡선·평면벡터의 좌표 계산으로 확장됩니다.',
    'h2-move':    '도형의 이동은 함수 그래프의 변환과 이차곡선의 평행이동으로 이어집니다.'
  };

  const EXAM_NEED = {};
  ['direct', 'common', 'middle'].forEach(function (k) {
    NEED[k].forEach(function (id) {
      EXAM_NEED[id] = { kind: k, why: NEED_UNIT_WHY[id] || NEED_WHY[k] };
    });
  });

  /* ── 단원 3단계 정복(평가) ────────────────────────────────────
     1단계 개념·서술형 → 2단계 계산력 타임어택 → 3단계 응용·심화.
     세 단계를 모두 80점 이상으로 통과해야 그 단원을 '완전 정복'으로 본다.
     (원장님 교육과정설명서 2p Balance 삼각형)
     · mode 'omr'   = 1~5 오답노트형 답안 찍기 (문항당 per 점)
     · mode 'count' = 맞은 개수 입력 — 회차마다 문항 수가 다르다 (정확도·스피드)
     계산력(calc) 단계가 없는 단원은 아래 NO_CALC 목록 — 개념·서술형 → 응용·심화 2단계로 정복합니다. */
  const EXAM_STAGES = [
    { id: 'concept', name: '개념·서술형 시험', short: '개념·서술형', icon: '📘',
      mode: 'omr', items: 10, per: 10, pass: 80, color: '#2BD9A0',
      how: '개념 정의·공식과 서술형 문항을 함께 평가합니다 (10문항 × 10점)' },
    { id: 'calc', name: '계산력 타임어택', short: '계산력', icon: '⚡',
      mode: 'count', items: 100, per: 1, pass: 80, color: '#38BDF8',
      how: '회차마다 문항 수가 다른 계산력 시험 — 제한 시간 안에 푼 정확도·스피드를 100점으로 환산합니다' },
    { id: 'app', name: '응용·심화', short: '응용·심화', icon: '🏆',
      mode: 'omr', items: 10, per: 10, pass: 80, color: '#FFB020',
      how: '인근 학교 기출 변형·고난도 응용 문항으로 평가합니다 (10문항 × 10점)' }
  ];

  /* ── 계산력 없이 2단계로 정복하는 단원 ───────────────────────────
     개념·서술형 → 응용·심화 두 단계만 치르는 단원. 계산력 타임어택이
     중심이 되는 단원(수·식·방정식·함수·미적분, 넓이·부피·단위 환산,
     도형의 방정식 — 좌표평면·직선·원·이동)은 3단계 그대로 둔다.
       · 도형의 성질·작도·증명 — 각, 합동, 다각형, 닮음, 피타고라스, 원, 삼각비, 공간도형
       · 자료·통계 — 그래프, 평균, 산포도, 통계적 문제해결
       · 경우의 수·확률·집합과 명제 — 세고 따지는 단원
     여기 없는 단원은 모두 3단계(개념·계산력·응용력)입니다. */
  const NO_CALC = [
    /* 초4 */ 'e34-move', 'e34-plane', 'e34-angle', 'e34-circle', 'e34-tri', 'e34-graph', 'e34-polygon',   /* 다각형(2026-12-23): 계산력 시험지가 없는 도형 단원인데 목록에서 빠져 3단계로 잡혀 있었다 */
    /* 초5 */ 'e56-cong', 'e56-cuboid', 'e56-avg', 'e56-prob',
    /* 초6 */ 'e56-prism', 'e56-round', 'e56-cube', 'e56-line',
    /* 중1 */ 'm1-basic', 'm1-construct', 'm1-planefig', 'm1-stat',
    /* 중2 */ 'm2-trig', 'm2-quad', 'm2-sim', 'm2-pyth', 'm2-case', 'm2-prob',
    /* 중3 */ 'm3-sin', 'm3-circle', 'm3-stat',
    /* 공통수학1 · 2 */ 'h1-perm', 'h2-set', 'h2-prop',
    /* 확률과 통계 */ 'p-perm', 'p-comb', 'p-binom', 'p-prob', 'p-cond', 'p-indep', 'p-dist', 'p-normal', 'p-est',
    /* 기하 (수능 밖 심화) */ 'g-parab', 'g-ellipse', 'g-hyper', 'g-conic', 'g-space', 'g-coord', 'g-vector', 'g-dot', 'g-veceq'
  ];
  const UNIT_NO_CALC = {};
  NO_CALC.forEach(function (id) { UNIT_NO_CALC[id] = true; });

  const NEED_SOURCES = [
    { label: '교육부 2028 대입제도 개편안', note: '수학 출제범위 = 대수 · 미적분Ⅰ · 확률과 통계' },
    { label: '평가원 2028 수능 예시문항 안내 (2025.4)', note: '공통수학1·2는 간접 출제 범위' },
    { label: '2028 수능 수학 단원별 출제 비중', note: '지수·로그 4 · 삼각함수 3 · 수열 4 · 극한 2 · 미분 5 · 적분 4문항' }
  ];


  /* ── 관문(gate) 9개 · 옆길(side) — 2026-12-12 회의 확정 규칙 ────────────────
     · 관문 = 학년·과정 층(tier) 9개. 마지막 관문(9)은 대수 · 미적분Ⅰ · 확률과 통계(수능 세 봉우리).
     · 필수(need) = 그 층에서 '층 밖(곁가지 adv 제외)'으로 이어지는 단원의 **층 안 선수 폐포**.
       (한 걸음(1-hop)만 쓰면 공통수학1이 3단원으로 열려 너무 느슨해진다 → 폐포 기준으로 확정)
     · 옆길(side) = 그 층의 나머지 단원. 미뤄도 다음 관문이 열린다.
     · 곁가지(adv 6단원)는 정상이 아니라 별도 봉우리.
     같은 규칙의 원본 계산: work/experts/tools/gates.py */
  const GATE_TIERS = ['e4', 'e5', 'e6', 'm1', 'm2', 'm3', 'ch1', 'ch2', 'alg', 'cal', 'prob'];
  const GATE_NO = { e4: 1, e5: 2, e6: 3, m1: 4, m2: 5, m3: 6, ch1: 7, ch2: 8, alg: 9, cal: 9, prob: 9 };
  const GATE_NAME = {
    e4: '수와 분수의 첫 고개', e5: '분수와 넓이 고개', e6: '비와 입체 고개',
    m1: '문자의 첫 산장', m2: '함수의 문', m3: '이차와 삼각비 능선',
    ch1: '고등 첫 문', ch2: '도형과 집합 고개', alg: '수능 세 봉우리', cal: '수능 세 봉우리', prob: '수능 세 봉우리'
  };
  const TIER_INDEX = {}, TIER_BY_ID = {};
  TIERS.forEach(function (t, i) { TIER_INDEX[t.id] = i; TIER_BY_ID[t.id] = t; });

  const UNIT_BY_ID = {}, UNIT_ORDER = [];
  UNITS.forEach(function (u) {
    UNIT_BY_ID[u[0]] = { id: u[0], n: u[1], tier: u[2], domain: u[3], desc: u[4],
      stages: UNIT_NO_CALC[u[0]] ? 2 : 3, tierIndex: TIER_INDEX[u[2]] };
    UNIT_ORDER.push(u[0]);
  });
  const SUC = {}, PRE = {};
  EDGES.forEach(function (e) {
    (SUC[e[0]] = SUC[e[0]] || []).push(e[1]);
    (PRE[e[1]] = PRE[e[1]] || []).push(e[0]);
  });

  /* 같은 층 선수까지 포함한 층 안 선수 폐포 — math-3d 의 tierIndex < base 필터 버그를 고친 규칙 */
  function tierClosure(seedIds, tier) {
    var seen = {}, q = [], h = 0;
    seedIds.forEach(function (id) { if (!seen[id]) { seen[id] = 1; q.push(id); } });   /* 씨앗도 필수에 든다 */
    seedIds.forEach(function (id) { (PRE[id] || []).forEach(function (p) { if (!seen[p]) { seen[p] = 1; q.push(p); } }); });
    while (h < q.length) {
      var id = q[h++];
      (PRE[id] || []).forEach(function (p) { if (!seen[p]) { seen[p] = 1; q.push(p); } });
    }
    return Object.keys(seen).filter(function (id) { return UNIT_BY_ID[id] && UNIT_BY_ID[id].tier === tier; });
  }

  const GATES = GATE_TIERS.map(function (tier) {
    var us = UNIT_ORDER.filter(function (id) { return UNIT_BY_ID[id].tier === tier; });
    var need;
    if (tier === 'alg' || tier === 'cal' || tier === 'prob') need = us.slice();
    else {
      var seed = us.filter(function (id) {
        return (SUC[id] || []).some(function (b) { return UNIT_BY_ID[b] && UNIT_BY_ID[b].tier !== tier && UNIT_BY_ID[b].tier !== 'adv'; });
      });
      need = tierClosure(seed, tier);
    }
    var inNeed = {}; need.forEach(function (id) { inNeed[id] = 1; });
    var side = us.filter(function (id) { return !inNeed[id]; });
    var win = function (l) { return l.reduce(function (a, id) { return a + UNIT_BY_ID[id].stages; }, 0); };
    return {
      no: GATE_NO[tier], tier: tier, name: GATE_NAME[tier],
      label: TIER_BY_ID[tier].label, short: TIER_BY_ID[tier].short,
      units: us.length, windows: win(us),
      need: need, needUnits: need.length, needWindows: win(need),
      side: side, sideWindows: win(side)
    };
  });

  /* 단원 → 관문 번호(0 = 곁가지) · 옆길 여부 */
  const GATE_OF = {}, SIDE_OF = {}, GATE_BY_NO = {};
  GATES.forEach(function (g) {
    GATE_BY_NO[g.no] = GATE_BY_NO[g.no] || { no: g.no, name: g.name, tiers: [], need: [], side: [] };
    GATE_BY_NO[g.no].tiers.push(g.tier);
    g.need.forEach(function (id) { GATE_OF[id] = g.no; GATE_BY_NO[g.no].need.push(id); });
    g.side.forEach(function (id) { GATE_OF[id] = g.no; SIDE_OF[id] = true; GATE_BY_NO[g.no].side.push(id); });
  });
  UNIT_ORDER.forEach(function (id) { if (UNIT_BY_ID[id].tier === 'adv') GATE_OF[id] = 0; });

  const TOTAL = {
    units: UNIT_ORDER.length,
    windows: UNIT_ORDER.reduce(function (a, id) { return a + UNIT_BY_ID[id].stages; }, 0),
    gates: 9,
    gateUnits: GATES.reduce(function (a, g) { return a + g.units; }, 0),
    gateWindows: GATES.reduce(function (a, g) { return a + g.windows; }, 0),
    needUnits: GATES.reduce(function (a, g) { return a + g.needUnits; }, 0),
    needWindows: GATES.reduce(function (a, g) { return a + g.needWindows; }, 0),
    sideUnits: GATES.reduce(function (a, g) { return a + g.side.length; }, 0),
    sideWindows: GATES.reduce(function (a, g) { return a + g.sideWindows; }, 0),
    advUnits: UNIT_ORDER.filter(function (id) { return UNIT_BY_ID[id].tier === 'adv'; }).length
  };

  /* 단원 순서(코스) — 관문 → 단원 → 단계. trail 이 '내 앞 5칸'을 이 순서로 그린다 */
  const STAGE_ORDER = ['concept', 'calc', 'app'];
  const TILES = [];
  UNIT_ORDER.forEach(function (id) {
    var u = UNIT_BY_ID[id];
    var ids = u.stages === 2 ? ['concept', 'app'] : STAGE_ORDER;
    ids.forEach(function (s) { TILES.push({ unit: id, stage: s, gate: GATE_OF[id] || 0, tier: u.tier }); });
  });

  /* ── 2026-12-22 소단원 분리(원장님) — 옛 단원 → 새 단원. 학생 기록 옮기기·옛 시험지 채점에 쓴다.
     옛 시험지(회차 1~20)는 옛 범위 전체를 다루므로, 통과하면 여기 적힌 새 단원도 함께 통과로 본다. */
  const SPLIT = {
    'c1-limit': ['c1-limit', 'c1-cont'], 'c1-diffapp': ['c1-tan', 'c1-incdec', 'c1-diffapp'], 'c1-int': ['c1-indef', 'c1-int'],
    'p-case': ['p-perm', 'p-comb', 'p-binom'], 'p-cond': ['p-cond', 'p-indep'], 'p-dist': ['p-dist', 'p-normal'],
    'c2-seq': ['c2-seq', 'c2-series'], 'c2-diff': ['c2-expdiff', 'c2-trigdiff', 'c2-diff'], 'c2-int': ['c2-intfn', 'c2-int'],
    'g-conic': ['g-parab', 'g-ellipse', 'g-hyper', 'g-conic'], 'g-space': ['g-space', 'g-coord'], 'g-vector': ['g-vector', 'g-dot', 'g-veceq'],
    /* 2026-12-23 원장님 — 공통수학2 집합/명제, 유리함수/무리함수 분리 */
    'h2-set': ['h2-set', 'h2-prop'], 'h2-ratfn': ['h2-ratfn', 'h2-irrfn']
  };
  /* 새 단원 → 그 단원을 함께 다루던 옛 시험지 코드(새 시험지가 생기기 전까지 이 시험지로 친다) */
  const LEGACY_SHEET = {};
  Object.keys(SPLIT).forEach(function (old) { SPLIT[old].forEach(function (nu) { if (!LEGACY_SHEET[nu]) LEGACY_SHEET[nu] = old; }); });
  const LEGACY_UNITS = [['p-case', '경우의 수와 이항정리(옛 통합)', 'prob', 'stat', '2026-12-22 여러 가지 순열·중복조합·이항정리로 나뉜 옛 단원입니다.']];

  /* 📍 지금 위치 — 진도표(nowUnitOf)·내 성적표·3D 와 같은 규칙. 명부·인쇄실이 함께 쓴다.
     완공(필요한 단계 모두 통과)했거나 '넘긴 단원'(statuses done)은 지나간 것으로 본다. 모두 끝냈으면 '' */
  function nowUnit(st) {
    st = st || {};
    var cq = st.conquest || {}, sts = st.statuses || {};
    function ids(id) { return UNIT_BY_ID[id].stages === 2 ? ['concept', 'app'] : STAGE_ORDER; }
    function n(id) { var c = cq[id] || {}; return ids(id).filter(function (k) { return c[k]; }).length; }
    function full(id) { return n(id) >= ids(id).length || sts[id] === 'done'; }
    function listOf(t) { return UNIT_ORDER.filter(function (id) { return UNIT_BY_ID[id].tier === t; }); }
    function tierFull(t) { return listOf(t).every(full); }
    var tiers = TIERS.map(function (t) { return t.id; }).filter(function (t) { return listOf(t).length; });
    var cur = tiers.indexOf(st.grade) >= 0 ? st.grade : '';
    if (!cur || tierFull(cur)) {
      var from = cur ? tiers.indexOf(cur) + 1 : 0, cand = tiers.slice(from).concat(tiers.slice(0, from));
      var left = cand.filter(function (t) { return !tierFull(t); });
      var nt = left.filter(function (t) { return t !== 'adv'; })[0] || left[0];
      if (!nt) return '';
      cur = nt;
    }
    var us = listOf(cur).filter(function (id) { return !full(id); });
    return us.filter(function (id) { return n(id) > 0 || sts[id] === 'active'; })[0] || us[0] || '';
  }

  return {
    nowUnit: nowUnit,
    SPLIT: SPLIT, LEGACY_SHEET: LEGACY_SHEET, LEGACY_UNITS: LEGACY_UNITS, DOMAINS, TIERS, GOAL, UNITS, EDGES, STORIES, SAMPLE_ACTIVE,
           EXAM_NEED, NEED, NEED_SOURCES, EXAM_STAGES, NO_CALC, UNIT_NO_CALC,
           GATES, GATE_BY_NO, GATE_OF, SIDE_OF, GATE_NAME, GATE_TIERS,
           UNIT_BY_ID, UNIT_ORDER, SUC, PRE, TIER_INDEX, TIER_BY_ID,
           TOTAL, TILES, STAGE_ORDER, tierClosure };
})();
window.GNS = GNS;
