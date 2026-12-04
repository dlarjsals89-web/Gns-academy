# 공식 정답표 (exam-zone 연동) — 초4~중3 64단원 통합

`exam-zone.html`이 시험지 사진을 채점할 때, Gemini가 **문제를 새로 풀지 않고** 학원 공식 정답표·서술형 채점기준과 학생 손글씨를 1:1 대조하도록 만드는 데이터와 도구.

| 경로 | 설명 |
|---|---|
| `data/answer-keys.json` | **사이트가 읽는 통합 정답표** — 초4~중3 64단원 · 165시험 · 3,077문항(330쪽) |
| `data/elementary-answer-keys.json` | 초등부만 따로 뽑은 정답표 — 초4 11·28·529 / 초5 13·34·606 / 초6 8·21·378 = **32단원 · 83시험 · 1,513문항(166쪽)** · 통합본과 문항 단위로 같다(회귀 기준 파일) |
| `tools/answer-keys/build_answer_keys.py` | **통합 빌더** — `gns_exams/{elementary,middle}/{e4..m3}/answer_keys.json` 여섯 정본을 읽어 `data/answer-keys.json` 생성. 초등 변환은 아래 초등 빌더 함수를 그대로 쓰고, 생성할 때 `data/elementary-answer-keys.json` 과 문항 단위로 대조한다 |
| `tools/answer-keys/build_elementary_answer_keys.py` | 초등부 빌더 — `data/elementary-answer-keys.json` 생성(초등만) |
| `tools/answer-keys/verify_answer_keys.py` | **통합 검수** — 단원·시험·문항 수, 사이트 단원 목록 일치, 쪽/구역 구성, 번호 연속, 정답·발문 누락, 루브릭 합계, 정본 문항 단위 대조, 초등 32단원 유지 |
| `tools/answer-keys/verify_elementary_answer_keys.py` | 초등부 검수 — `data/elementary-answer-keys.json` 전용 |
| `tools/answer-keys/test_exam_zone_keys.py` | `exam-zone.html`의 실제 어댑터 코드를 quickjs로 돌려 **64단원×165시험** 쪽 매핑·프롬프트·점수 재계산 검증 (esprima로 페이지 문법도 검사) |

## 다시 만들기

정본(`gns_exams`)이 있는 노트북에서:

```bash
# 기본 경로: 저장소 옆 ../gns_exams
python3 tools/answer-keys/build_answer_keys.py                     # 통합 64단원 → data/answer-keys.json
python3 tools/answer-keys/verify_answer_keys.py --build            # 전부 통과하면 exit 0
python3 tools/answer-keys/test_exam_zone_keys.py                   # 어댑터·점수 계산 검증

# 초등부만 다시 뽑을 때
python3 tools/answer-keys/build_elementary_answer_keys.py
python3 tools/answer-keys/verify_elementary_answer_keys.py --build

# 원본 위치가 다르면
GNS_EXAMS=/경로/gns_exams python3 tools/answer-keys/build_answer_keys.py
```

정본은 **단일 출처**다. 정답·문항을 이 저장소에서 고치지 말고 `gns_exams` 쪽을 고친 뒤 다시 생성한다.

## JSON 구조 (시험 하나 = A4 양면 1장 = 2쪽)

```jsonc
{
  "meta": { "unitCount": 64, "examCount": 165, "itemCount": 3077,
            "counts": {"e4":11,"e5":13,"e6":8,"m1":12,"m2":13,"m3":7},
            "exams":  {"e4":28,"e5":34,"e6":21,"m1":32,"m2":32,"m3":18},
            "items":  {"e4":529,"e5":606,"e6":378,"m1":644,"m2":575,"m3":345},
            "order": ["e34-num", "…", "m3-stat"] },
  "units": {
    "m1-prime": {
      "code": "m1-prime", "grade": "m1", "gradeLabel": "중1", "tag": "중1-01", "unitNo": 1,
      "title": "소인수분해", "stage": 3, "noCalc": false,   // 3 = 개념·연산·활용, 2 = 개념·활용(NO_CALC)
      "notes": ["· 단원 공통 채점 메모 …"],
      "stages": {
        "concept": {
          "code": "m1-prime-01", "label": "① 개념", "points": 26,
          "pages": [
            { "label": "1쪽 · 개념 빈칸 11문항", "parts": [
              { "id": "A", "name": "개념 빈칸", "kind": "blank", "items": [
                { "no": 1, "type": "blank", "topic": "소수", "prompt": "…", "answer": "소수",
                  "accept": [], "why": "…", "points": 1 } ] } ] },
            { "label": "2쪽 · 백지·서술형·논술", "parts": [
              { "id": "B", "name": "백지·서술형·논술", "kind": "essay", "items": [
                { "no": 1, "type": "essay", "prompt": "…", "model": "…", "keyPoints": ["…"],
                  "rubric": [{"text": "…", "points": 2}], "points": 5 } ] } ] } ] },
        "calc": {
          "code": "m1-prime-02", "label": "② 연산", "points": 46, "minutes": 25,
          "pages": [
            { "label": "1쪽 · ② 연산 1–23번", "parts": [
              { "id": "", "name": "연산", "kind": "arith", "items": [
                { "no": 1, "type": "arith", "label": "1부터 10까지 소수의 개수", "answer": "4",
                  "why": "…", "points": 1 } ] } ] },
            { "label": "2쪽 · ② 연산 24–46번", "parts": [ /* 이어서 24–46번 */ ] } ] },
        "app": { "label": "③ 활용", "pages": [ /* 1쪽 1–5번 · 2쪽 6–9번, 두 쪽 모두 PART A, kind "app" */ ] }
      }
    }
  }
}
```

### 쪽 분배 규칙 (생성기 코드 + 인쇄된 PDF 꼬리말로 확인)

| 학년 | 개념 1쪽 | 개념 2쪽 | 연산 | 활용 |
|---|---|---|---|---|
| 초4 | 빈칸 1–10 (2단계 단원 1–11) | PART B 백지·서술·논술 1–3 (번호 다시 시작) | 46문항 → 1–23 / 24–46 | 9~10문항 → 5/4~5, 두 쪽 PART A |
| 초5 | 빈칸 1–10 | PART A 백지정리 11 · B 서술형 12–13 · C 논술 14 | 40문항 → 1–20 / 21–40 | 8문항 → 1–4 / 5–8 |
| 초6 | 빈칸 1–12 (2단계 단원 1–10) | PART B 서술형·논술 13–15 | 40문항 → 1–20 / 21–40 (정본 `pageSplit`) | 8문항 → 1–4 / 5–8 |
| 중1·중2·중3 | 빈칸 1–11 | PART B 백지·서술형·논술 1–3 (번호 다시 시작) | 46문항 → 1–23 / 24–46 | 9문항 → 1–5 / 6–9, 두 쪽 PART A |

- 중등 시험지 단원 코드 칩·꼬리말은 `m1-prime · ① 개념 · 1/2쪽` 처럼 **단원 코드**를 찍는다. 통합 JSON 의 `code` 도 단원 코드라 사진에서 읽은 `paper_code` 와 그대로 맞출 수 있다.
- 단계 키는 `exam-zone.html` 의 `concept` · `calc` · `app` 을 쓴다(정본의 `apply` 를 `app` 으로 옮겨 담는다).
- `calc` 구역 id는 인쇄에 PART 표시가 없어 `""`, 활용(초4·중등)은 두 쪽 모두 `PART A` 라 `"A"`.
- 중등 문항 중 "오른쪽 그림에서 …" 처럼 **발문이 같고 그림만 다른 문항**이 실제 시험지에 있다 — 검수기(`verify_answer_keys.py`)는 발문 중복 검사를 초등에만 한다.

## 1,000명 기준 상위 % (BENCHMARK_1000 · exam-zone.html 내장)

채점 결과 카드에 `📊 [중2-04 · ② 연산] 기준 1,000명 + 누적 12건 중 상위 8.4% (84등 / 1,012명)` 처럼 띄운다.

- 기준 풀 = **같은 단원·같은 단계**의 내장 1,000명 분포 + 그 단원·단계의 실제 응시 기록(`gns-exams-v1`) N건.
  다른 단원·다른 단계 점수는 섞지 않고, 시범 학생(`demo`) 기록도 뺀다.
- 내장 1,000명은 화면 표시용 가상 분포다(평균 58.3 · 표준편차 16.2 정규분포를 0~100 정수 101구간으로 반올림, 합계 정확히 1,000명).
  `gns-exams-v1` · `gns-students-v1` · Supabase `gns_state` 어디에도 저장하지 않고 읽기만 한다.
- 실제 기록은 확정할 때 `applyToMap()` 이 `gns-exams-v1` 에 쌓고, Supabase `gns_state` 동기화도 같은 저장소로 합쳐지므로 결과 카드는 그때그때 다시 읽어 계산한다(1,000 + 누적 N건).
- 등수는 동점을 위 등수로 세고(100점은 1등), 상위 % = 등수 ÷ (1,000 + N) × 100.
- 검증: `test_exam_zone_keys.py` 가 분포 합계·평균·표준편차, 80점 상위 9.0% · 90점 상위 2.3%, 같은 단원·단계 필터, demo 제외, 표시 문구를 확인한다.

## exam-zone 동작
- 헤더 배지 `📗 공식 정답표 연동됨 · 초4~중3 64단원` — `data/answer-keys.json` 의 `meta.unitCount` 를 그대로 쓴다.
- 자리(1·2·3번)마다 **1쪽·2쪽 사진 슬롯 2개**. 두 장을 올리면 Gemini 호출 1번에 두 이미지를 함께 보내 두 쪽 문항을 합쳐 단계 점수 하나를 낸다. 한 장만 올리면 그 쪽만 채점하고 "부분 채점"으로 표시해 확정을 막는다.
- 프롬프트에 단원 코드·쪽·구역·문항별 정답·채점기준·배점, 단계별 운영 메모가 들어가고 "문제를 새로 풀지 말고 대조하라"는 절차 10단계가 붙는다.
- 점수는 모델이 준 값을 그대로 쓰지 않고 정답표 배점으로 `획득 ÷ 그 쪽 배점 합계 × 100` 을 다시 계산한다. 통과 기준 80점.
- 사진 오른쪽 위 단원 코드 칩·꼬리말(`e34-num · ① 개념 · 1/2` / `m1-prime · ② 연산 · 2/2`)을 읽어 `paper_code`/`paper_side` 로 보고하고, 기대값과 다르면 결과 카드에 경고를 띄운다.
- 정답표에 없는 단원(고등)은 기존 AI 직접 채점으로 그대로 동작한다.
