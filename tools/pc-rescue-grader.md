# 🤖 원장님 PC — Claude 대신 채점 작업 (Max 요금제 안에서, 추가 요금 없음)

Gemini가 막히면 시험장은 시험지를 "대신 채점 대기 줄"(gns_grade_rescue)에 넣는다.
이 줄은 원장님 PC의 Claude(Claude Code)가 처리한다. 출근해서 PC의 Claude 앱에서 아래를 한 번 켜 두면 된다.

## 바로 채점하는 로봇 (2026-12-29)
`tools/pc-robot/GNS-robot-setup.cmd` 을 학원 PC에서 한 번 더블클릭하면, 바탕화면 **GNS 시험장 + 자동인쇄** 아이콘에 채점 로봇이 더해지고 그림이 학원 상표로 바뀐다(원래 아이콘은 `%LOCALAPPDATA%\GNS-Start\original.lnk` 에 보관).
- 로봇은 5~10초마다 대기 줄을 보고, 시험지가 있으면 바로 `claude -p` (Max 로그인)로 채점한다. 한 번에 3장까지.
- Claude에게는 사진과 지시문만 주고 도구(파일·명령·인터넷)는 모두 끈다. 원장님 코드는 PC에 잠가 저장하며 이 저장소에는 없다.
- 기록: `%LOCALAPPDATA%\GNS-Start\robot.log` (학생 이름은 적지 않는다)
- 아래 10분 예약은 로봇이 꺼졌을 때를 위한 예비다.

## 켜는 방법 (예비 · 10분 예약)
1. PC에서 **Claude 앱**을 연다 → 왼쪽 **Code** (Claude Code).
2. 아래 상자 안의 글을 통째로 복사해 붙여 넣고 보낸다.
3. 매일 자동으로 돌게 하려면 앱의 **예약 작업(Scheduled)** 에 같은 글을 넣고, 학원 시간(예: 평일 14:00~22:00) 동안 **10분마다**로 정한다.

`원장님코드` 자리는 PC에서 직접 타이핑한다 (이 문서·대화창에 적지 않는다).

```
GNS 학원 시험장의 "Claude 대신 채점 대기 줄"을 처리해 줘. 데이터는 이 줄의 시험지만 다루고, 다른 것은 고치지 마.

서버: https://qwxeaswadydjelnhnfyp.supabase.co/functions/v1/gns-grade  (POST, Content-Type: application/json, Origin 헤더는 보내지 않는다)
원장님 코드(staff_code): 원장님코드

1) {"action":"rescue-list","staff_code":"…"} 로 기다리는 시험지 목록을 받는다. 비어 있으면 "대기 없음"이라고만 하고 끝낸다.
2) 오래된 것부터 한 장씩 {"action":"rescue-get","staff_code":"…","id":"…"} 로 받는다.
   item 에 prompt(채점 지시와 정답표), schema(답 형식), images(시험지 사진 data URL 1~2장)가 있다.
3) 사진을 파일로 저장해 직접 보고, prompt 의 지시대로 채점한다. 결과는 schema 모양의 JSON(문항별 items 배열 포함)으로 만든다.
   - 사진 맨 위 이름이 item.student_name 과 다르거나, 같은 사진이 다른 학생 이름으로 또 들어와 있으면 채점하지 말고
     {"action":"rescue-done","staff_code":"…","id":"…","fail":"이름 불일치 — 원장님 확인 필요"} 로 보낸다.
   - 사진이 흐려 읽을 수 없어도 fail 로 이유를 적어 보낸다.
4) 채점했으면 {"action":"rescue-done","staff_code":"…","id":"…","model":"claude-code","result":{…}} 로 돌려준다.
5) 끝나면 "처리 N장 · 보류 N장"만 짧게 알려 준다. 학생 이름은 보고에 쓰지 않는다.
```

## 확인
- 시험장 화면은 넘긴 뒤 10분 동안 5초마다(그 뒤 30초마다) 결과를 확인해 점수를 붙인다 ("🤖 Claude가 채점할 차례" 표시가 사라진다).
- 사무실 화면의 채점 칸에 "대기 N장"이 보인다. 0이 되면 다 처리된 것.
