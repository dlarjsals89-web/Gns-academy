# 초등부 공식 정답표 (exam-zone 연동) — 시험별 분리 정본 32단원

`exam-zone.html`이 시험지 사진을 채점할 때, Gemini가 **문제를 새로 풀지 않고** 학원 공식 정답표·서술형 채점기준과 학생 손글씨를 1:1 대조하도록 만드는 데이터와 도구.

| 경로 | 설명 |
|---|---|
| `data/elementary-answer-keys.json` | 사이트가 읽는 정답표 — 초4 11단원·28시험·529문항 / 초5 13단원·34시험·606문항 / 초6 8단원·21시험·378문항 = **32단원 · 83시험 · 1,513문항(166쪽)** |
| `tools/answer-keys/build_elementary_answer_keys.py` | 학년별 정본 `gns_exams/elementary/{e4,e5,e6}/answer_keys.json` 을 읽어 위 JSON 생성 |
| `tools/answer-keys/verify_elementary_answer_keys.py` | 단원·시험·문항 수, 사이트 단원 목록 일치, 쪽/구역 구성, 번호 연속, 정답·발문 누락, 루브릭 합계, 정본 문항 단위 대조 |
| `tools/answer-keys/test_exam_zone_keys.py` | `exam-zone.html`의 실제 어댑터 코드를 quickjs로 돌려 32단원×83시험 쪽 매핑·프롬프트·점수 재계산 검증 (esprima로 페이지 문법도 검사) |

## 다시 만들기

정본(`gns_exams`)이 있는 노트북에서:

```bash
# 기본 경로: 저장소 옆 ../gns_exams/elementary
python3 tools/answer-keys/build_elementary_answer_keys.py
python3 tools/answer-keys/verify_elementary_answer_keys.py --build   # 전부 통과하면 exit 0
python3 tools/answer-keys/test_exam_zone_keys.py                     # 어댑터·점수 계산 검증

# 원본 위치가 다르면
GNS_EXAMS=/경로/gns_exams/elementary python3 tools/answer-keys/build_elementary_answer_keys.py
```

정본은 **단일 출처**다. 정답·문항을 이 저장소에서 고치지 말고 `gns_exams` 쪽을 고친 뒤 다시 생성한다.

## JSON 구조 (시험 하나 = A4 양면 1장 = 2쪽)

```jsonc
{
  "meta": { "unitCount": 32, "examCount": 83, "itemCount": 1513,
            "counts": {"e4":11,"e5":13,"e6":8}, "exams": {"e4":28,"e5":34,"e6":21},
            "items": {"e4":529,"e5":606,"e6":378}, "order": ["e34-num", "..."] },
  "units": {
    "e34-num": {
      "code": "e34-num", "grade": "e4", "gradeLabel": "초4", "tag": "초4-01", "unitNo": 1,
      "title": "네 자리 수", "stage": 3, "noCalc": false,     // 3 = 개념·연산·활용, 2 = 개념·활용(NO_CALC)
      "notes": ["· 단원 공통 채점 메모 …"],
      "stages": {
        "concept": {
          "code": "e34-num-01", "label": "① 개념", "points": 25,
          "notes": ["· 단계 메모(있을 때) …"],
          "pages": [
            { "label": "1쪽 · 개념 빈칸 10문항", "parts": [
              { "id": "A", "name": "개념 빈칸", "kind": "blank", "items": [
                { "no": 1, "type": "blank", "topic": "자릿값의 합", "prompt": "…", "answer": "2",
                  "accept": [], "why": "…", "points": 1 } ] } ] },
            { "label": "2쪽 · 백지·서술형·논술", "parts": [
              { "id": "B", "name": "백지·서술형·논술", "kind": "essay", "items": [
                { "no": 1, "type": "essay", "prompt": "…", "model": "…", "keyPoints": ["…"],
                  "rubric": [{"text": "…", "points": 2}], "points": 5 } ] } ] } ] },
        "calc": {
          "code": "e34-num-02", "label": "② 연산", "points": 46, "minutes": 20,
          "pages": [
            { "label": "1쪽 · ② 연산 1–23번", "legend": "…", "parts": [
              { "id": "", "name": "연산", "kind": "arith", "items": [
                { "no": 1, "type": "arith", "label": "3000 + 400 + 50 + 7", "answer": "3457",
                  "why": "…", "points": 1 } ] } ] },
            { "label": "2쪽 · ② 연산 24–46번", "parts": [ /* 이어서 24–46번 */ ] } ] },
        "app":   { "label": "③ 활용", "pages": [ /* 1쪽 1–5번 · 2쪽 6–9번, kind "app" */ ] }
      }
    }
  }
}
```

### 쪽 분배 규칙 (생성기 코드 + 인쇄된 PDF 꼬리말로 확인)

| 학년 | 개념 1쪽 | 개념 2쪽 | 연산 | 활용 |
|---|---|---|---|---|
| 초4 | 빈칸 1–10 (2단계 단원 1–11) | PART B 백지·서술·논술 1–3 (번호 다시 시작) | 46문항 → 1–23 / 24–46 | 9~10문항 → 5/4~5 |
| 초5 | 빈칸 1–10 | PART A 백지정리 11 · B 서술형 12–13 · C 논술 14 | 40문항 → 1–20 / 21–40 | 8문항 → 1–4 / 5–8 |
| 초6 | 빈칸 1–12 (2단계 단원 1–10) | PART B 서술형·논술 13–15 | 40문항 → 1–20 / 21–40 (정본 `pageSplit`) | 8문항 → 1–4 / 5–8 |

- 초4·초6은 2쪽 서술형이 인쇄된 번호를 그대로 쓰고(초4는 1부터 다시), 초5는 11~14번으로 이어진다.
- 단계 키는 `exam-zone.html` 의 `concept` · `calc` · `app` 을 쓴다(정본의 `apply` 를 `app` 으로 옮겨 담는다).
- `calc` 구역 id는 인쇄에 PART 표시가 없어 `""`, 초4 `app` 은 두 쪽 모두 `PART A` 라 `"A"`.

## 1,000명 기준 상위 % (BENCHMARK_1000 · exam-zone.html 내장)

채점 결과 카드에 `📊 [초5-04 · ② 연산] 기준 1,000명 + 누적 12건 중 상위 8.4% (84등 / 1,012명)` 처럼 띄운다.

- 기준 풀 = **같은 단원·같은 단계**의 내장 1,000명 분포 + 그 단원·단계의 실제 응시 기록(`gns-exams-v1`) N건.
  다른 단원·다른 단계 점수는 섞지 않고, 시범 학생(`demo`) 기록도 뺀다.
- 내장 1,000명은 화면 표시용 가상 분포다(평균 58.3 · 표준편차 16.2 정규분포를 0~100 정수 101구간으로 반올림, 합계 정확히 1,000명).
  `gns-exams-v1` · `gns-students-v1` · Supabase `gns_state` 어디에도 저장하지 않고 읽기만 한다.
- 실제 기록은 확정할 때 `applyToMap()` 이 `gns-exams-v1` 에 쌓고, Supabase `gns_state` 동기화도 같은 저장소로 합쳐지므로 결과 카드는 그때그때 다시 읽어 계산한다(1,000 + 누적 N건).
- 등수는 동점을 위 등수로 세고(100점은 1등), 상위 % = 등수 ÷ (1,000 + N) × 100.
- 검증: `test_exam_zone_keys.py` 가 분포 합계·평균·표준편차, 80점 상위 9.0% · 90점 상위 2.3%, 같은 단원·단계 필터, demo 제외, 표시 문구를 확인한다.

## exam-zone 동작
- 자리(1·2·3번)마다 **1쪽·2쪽 사진 슬롯 2개**. 두 장을 올리면 Gemini 호출 1번에 두 이미지를 함께 보내 두 쪽 문항을 합쳐 단계 점수 하나를 낸다. 한 장만 올리면 그 쪽만 채점하고 "부분 채점"으로 표시해 확정을 막는다.
- 프롬프트에 단원 코드·쪽·구역·문항별 정답·채점기준·배점, 단계별 운영 메모가 들어가고 "문제를 새로 풀지 말고 대조하라"는 절차 10단계가 붙는다.
- 점수는 모델이 준 값을 그대로 쓰지 않고 정답표 배점으로 `획득 ÷ 그 쪽 배점 합계 × 100` 을 다시 계산한다. 통과 기준 80점.
- 사진 오른쪽 위 단원 코드 칩·꼬리말(`e34-num · ① 개념 · 1/2`)을 읽어 `paper_code`/`paper_side` 로 보고하고, 기대값과 다르면 결과 카드에 경고를 띄운다.
- 정답표에 없는 단원(중·고등)은 기존 AI 직접 채점으로 그대로 동작한다.
