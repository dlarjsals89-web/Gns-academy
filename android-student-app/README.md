# 📱 GNS 진도표 — 학생용 안드로이드 앱 (v1.2.1)

지엔에스영어수학학원 학생이 자기 폰에서 **로그인 → 진도표(world.html) → 성적표(my-report.html) →
3D 진도표(math-3d.html) → 상점(coin-shop.html)** 을 쓰고, 시험에 통과하면 **"🎉 통과닷!" 알림**을 받는 앱입니다.
v1.2.1부터는 **원장 이름(임건민/원장) + 원장 PIN**으로도 로그인해 4탭을 체험용으로 둘러볼 수 있습니다.
상점에서는 간식·선물 교환과 **내 캐릭터 옷장**을 쓰고, **🏆 캐릭터 구매·강화**로 108명 위인 상점
(shop-proto.html)에 들어가 **캐릭터 구매 · 레벨업(Lv.20) · ★승급(★5)** 까지 같은 코인으로 할 수 있습니다.

| | |
|---|---|
| 앱 이름 | GNS 진도표 |
| 패키지 | `kr.gnsacademy.student` |
| 버전 | 1.2.1 (versionCode 4) |
| minSdk / targetSdk | 24 (Android 7.0) / **36 (Android 16)** |
| 화면 | `https://dlarjsals89-web.github.io/Gns-academy/` 의 `world.html` · `my-report.html` · `math-3d.html` · `coin-shop.html` · `shop-proto.html` · `privacy.html` |

---

## 1. 어떻게 동작하나

```
[학생 로그인]  이름 + 4자리 PIN  ──▶  Supabase RPC gns_student_login
                                       (gns_state 'gns-main' 의 학생 PIN 해시와 대조 · 5회 실패 시 10분 잠금)
                                       ▼  성공: 세션 토큰(30일)
[앱]  gns_student_pull(token) ──▶  내 학생 1명(pin·memo 제외) + 내 시험 기록만
        │
        ├─ 진도표 탭 : world.html 에 내 데이터만 주입 (gns-nav 공통 메뉴 숨김)
        ├─ 성적표 탭 : my-report.html (읽기 전용 · 내 진도 요약·단계 배지·최근 시험·점수 추이)
        ├─ 3D 탭     : math-3d.html 하늘섬 (내 진도만 · 원장용 도구는 감춤)
        ├─ 상점 탭   : coin-shop.html (간식·선물 교환 + 내 캐릭터 옷장)
        │               └ 🏆 캐릭터 구매·강화 → shop-proto.html (108 위인 구매·레벨업·★승급)
        └─ 15분마다(WorkManager) + 앱 켜 둔 동안 1분마다 확인 → 새 통과가 있으면 알림
```

* **로그인 (서버 RPC 검증)** — 앱에는 Supabase 주소·공개(publishable) 키만 빌드 때 들어가고,
  학생은 이름과 선생님께 받은 4자리 비밀번호만 넣습니다. (anon 키 입력 화면 없음)
* **원장 이름 로그인 (v1.2.1)** — 이름에 `임건민` · `원장` · `원장님` · `principal` 을 넣고 원장 PIN(기본 `9393`,
  `gns_state`의 students 문서에 `adminPin`이 있으면 그 값)을 넣으면 서버가 `sid='principal'`,
  `name='임건민 (원장)'`, `grade='전체'` 세션을 줍니다. 이 세션의 `gns_student_pull`은 개인정보 없는
  원장 체험용 학생 객체(`id:'principal'`)와 `records: []`만 돌려주므로 다른 학생 정보는 폰에 오지 않습니다.
  앱은 이 폰에 원장 지갑이 없을 때만 체험용 코인 **100,000**을 채워 상점·캐릭터 구매를 시험해 볼 수 있게 합니다
  (localStorage 에만 쓰고 서버에는 쓰지 않습니다). 원장 PIN을 5번 틀리면 학생과 같이 10분 잠깁니다.
* **내 데이터만** — 서버 함수가 PIN 해시와 학원 기록을 대조한 뒤, 로그인한 학생의 객체 1명(`pin`·`memo` 제외)과
  그 학생의 `exams.records` 만 돌려줍니다. 다른 학생 정보는 폰에 오지 않습니다.
* **읽기 전용** — 학생 앱은 학원 기록을 고치지 않습니다. 로그인·조회·로그아웃 RPC만 부릅니다.
  학원 기록을 쓰는 곳은 지금처럼 학원 태블릿의 `exam-zone.html` 하나입니다.
* **화면 잠금** — 앱 안에서는 `world.html` · `my-report.html` · `math-3d.html` · `coin-shop.html` ·
  `shop-proto.html` · `privacy.html` 만 엽니다.
  같은 사이트의 관리자 화면(`report.html` · `roster.html` · `exam-zone.html` · `office.html` …)은 차단하고,
  외부 링크는 기기 브라우저로 넘깁니다. 공통 이동 메뉴(`gns-nav.js`, 12개)도 앱 WebView(UA `GNSStudent/` 또는 `?app=1`)에서는 뜨지 않습니다.
* **원장용 도구는 학생 앱에서 감춥니다** — 3D의 `체험 +1층`·`4층 도전`·`초기화`·`예시 진도`·`진도 상태 바꾸기`·
  Supabase 설정·학생 관리·백업, 코인 상점의 `⚙ 상점 관리`(원장 PIN), 캐릭터 상점의 `배틀·디펜스·펫` 링크.
  진도를 만드는 것은 학원 태블릿(시험장)이고, 학생은 자기 기록을 **보기만** 합니다.
* **화면 사이 이동** — 페이지 안의 진도표·성적표·3D·상점 링크는 앱의 탭 이동(`GnsApp.openTab`)으로 넘어가고,
  관리자 화면 링크는 막고 "앱에서는 이 화면을 열 수 없어요"로 알립니다. 상점 탭 안에서 캐릭터 상점까지 들어갔으면
  뒤로가기로 코인 상점에 돌아옵니다.
* **3D 학생 캐릭터** — 코인 상점 옷장에서 꾸민 머리·의상·날개/망토·무기·오라가 하늘섬을 걷는 내 캐릭터와
  4층 무대에서 춤추는 아바타에 그대로 붙고, 캐릭터 상점에서 장착한 **대표 캐릭터**의 속성 색으로
  발밑 고리와 머리 위 휘장 빛이 생깁니다 (지갑 `rep` → `gns_shared_v1` 거울 → `math-3d.html`).

## 2. 서버 준비 (원장님 · 한 번만)

Supabase → SQL Editor → 저장소 루트의 **`supabase-student-login.sql`** 전체를 붙여넣고 Run.

* **v1.2.1 확인:** 원장 이름 로그인은 서버 함수(`gns_student_login` · `gns_student_pull`)가 바뀌므로,
  v1.2.1 앱을 쓰기 전에 이 SQL 파일을 SQL Editor에서 **한 번 다시 실행**해야 합니다 (여러 번 실행해도 안전).

* 만드는 것: `gns_sessions`(세션 토큰) · `gns_login_attempts`(5회 실패 → 10분 잠금) 표와
  `gns_student_login` · `gns_student_pull` · `gns_student_logout` 함수.
* 기존 `gns_state` 표와 정책은 **건드리지 않습니다** (학원 태블릿의 exam-zone·roster·world·report 그대로 동작).
* 여러 번 실행해도 안전합니다.
* 학생 비밀번호는 `roster.html`(학생 명부)에서 학생별로 4자리 PIN을 정하면 됩니다.
  아직 PIN을 정하지 않은 학생은 앱에서 "아직 비밀번호가 정해지지 않았어요. 선생님께 받아 주세요."로 안내됩니다.

## 3. 폴더

```
android-student-app/
├─ app/src/main/
│  ├─ java/kr/gnsacademy/student/
│  │  ├─ LoginActivity.java  런처 · 이름 + 4자리 PIN 로그인 (동명이인은 학년 선택)
│  │  ├─ MainActivity.java   하단 탭 4개(진도표·성적표·3D·상점) · 내 정보/알림/로그아웃 · WebView 보안
│  │  ├─ CloudClient.java    Supabase RPC (gns_student_login / pull / logout)
│  │  ├─ PassChecker.java    새 통과 찾기 (동시 실행 방지 · 기준점)
│  │  ├─ PassWorker.java     15분 주기 확인 (WorkManager)
│  │  ├─ Notifier.java       알림 채널·권한
│  │  ├─ UnitNames.java      단원 이름표 · 학년 이름표
│  │  ├─ Prefs.java          토큰·내 데이터 사본·알림 설정 (이 폰에만)
│  │  └─ App.java
│  ├─ assets/inject.js       페이지에 심는 스크립트 (내 학생 1명 + 내 기록만 주입 · 관리자 UI 숨김 · 탭 이동)
│  ├─ assets/units.json      단원 102개 이름표 (exam-zone.html 의 __GNS_UNITS__)
│  └─ res/                   아이콘·스플래시·화면(로그인·메인·내 정보)
├─ app/src/test/…            JVM 검사 28개 (CloudClient 8 · NotificationFlow 7 · PassChecker 6 · Screen 2 · 화면 잠금 2 · 탭 규칙 3)
└─ tools/
   ├─ make_icons.py          학원 로고로 앱 아이콘 다시 만들기
   └─ test_bridge.py         실제 페이지(진도표·성적표·3D·코인 상점·캐릭터 상점·원장 로그인)에 심어 보는 검사 88개 (headless Chromium)
```

## 4. 빌드

준비: JDK 17, Android SDK `platforms;android-36` · `build-tools;36.0.0`, Gradle 8.13(래퍼 사용).

**빌드에 넣는 서버 설정 (저장소에 남기지 않음)** — `local.properties`(gitignore) 또는 환경변수:

```properties
# android-student-app/local.properties
GNS_SB_URL=https://qwxeaswadydjelnhnfyp.supabase.co
GNS_SB_KEY=<Supabase anon / publishable 키>
```

같은 값을 환경변수 `GNS_SB_URL` · `GNS_SB_KEY` 로 줘도 됩니다. 키가 비어 있으면 빈 값으로 빌드되고
앱 로그인 화면에서 "앱에 서버 설정이 완료되지 않았어요"로 안내합니다.
BuildConfig 필드 `GNS_SB_URL` · `GNS_SB_KEY` 로 주입됩니다 (`app/build.gradle`).

```bash
cd android-student-app
./gradlew testDebugUnitTest
python3 tools/test_bridge.py     # 이 환경은 LD_LIBRARY_PATH=…/libs 를 붙여 실행
./gradlew bundleRelease assembleRelease
# 결과
#   app/build/outputs/bundle/release/app-release.aab   ← 플레이스토어 업로드용
#   app/build/outputs/apk/release/app-release-unsigned.apk  ← 서명 키 없이 빌드하면 unsigned
```

* `ScreenTest` — 로그인·메인 화면이 실제로 만들어지는지 (테마·레이아웃·리소스 확인, Robolectric)
* `NotificationFlowTest` — 가짜 Supabase RPC 응답 → PassChecker → 알림. 제목 `🎉 통과닷!`, 본문 `「일차방정식」 계산력 합격! · 92점`
* `CloudClientTest` — RPC 주소·본문(`p_name`·`p_pin`·`p_grade`·`p_token`)·오류 안내
* `AppTabsTest` — 탭 4개가 여는 화면 · 학생 화면 6개만 허용 · `GnsApp.openTab` 이름 대응
* `test_bridge.py` — 앱 UA 로 world.html 진도 주입(다른 학생 제거·내 것만) + my-report.html 렌더 +
  3D(원장 도구 숨김·옷장 장식) + 코인 상점 → 캐릭터 상점 구매·레벨업·★승급·대표 캐릭터 → 3D 반영 +
  탭 이동 + privacy.html + 일반 브라우저 회귀
* 이 작업 환경은 Robolectric 이 쓰는 android-all jar 를 직접 받을 수 없어(429) 미리 받아 둔 폴더를 씁니다:
  `ROBOLECTRIC_DEPS_DIR=/workspace/.m2/repository/org/robolectric/android-all-instrumented/15-robolectric-12650502-i7 ./gradlew testDebugUnitTest`

## 5. 서명 키 ⚠️

| | |
|---|---|
| 키 파일 | `downloads/keystore/gns-student-release.jks` (저장소 **밖**) |
| 별칭 | `gns-student` (RSA 4096, 10,000일) |
| 비밀번호 | `keystore.properties`(gitignore) 또는 환경변수 |
| 인증서 SHA-256 | `477eef759cb5a9696546474f22ea1fee77d9025554653be3f14dde9d3be29aab` (v1.1.0 릴리즈 APK 와 같은 인증서) |

빌드는 아래 순서로 서명 정보를 찾습니다.

1. 환경변수 `GNS_KS_FILE` · `GNS_KS_STORE_PASSWORD` · `GNS_KS_ALIAS` · `GNS_KS_KEY_PASSWORD`
2. `android-student-app/keystore.properties` (`storeFile`, `storePassword`, `keyAlias`, `keyPassword`)

**이전 앱(`gns-bridge.jks`)을 재사용하지 않았습니다.** 키 파일·비밀번호는 GitHub 에 올리지 마세요
(`.gitignore` 에 `*.jks`, `keystore.properties`, `local.properties` 가 들어 있습니다).

> 앱을 한 번 올린 뒤에는 이 키를 잃어버리면 **업데이트를 올릴 수 없습니다.** 별도 백업해 두세요.

## 6. 플레이스토어 등록 순서

1. Play Console → 새 앱 만들기 (앱 이름 `GNS 진도표`, 기본 언어 한국어, 앱·무료)
2. **앱 콘텐츠**
   * 개인정보처리방침 URL — `https://dlarjsals89-web.github.io/Gns-academy/privacy.html`
   * 데이터 보안: 수집 항목 = 이름, 학년, 로그인 PIN(해시), 학습 기록(진도·시험 점수·통과 여부). 전송 HTTPS, 삭제 요청 안내.
   * 콘텐츠 등급 설문, 타깃 연령(초4~6 포함 시 Families 정책 · 보호자 안내), 광고 없음.
   * 앱 액세스: 심사용 테스트 학생 이름·PIN 안내 필요.
3. **비공개 테스트** 트랙에 `aab` 업로드 → 테스터(학생·부모) 초대
   (신규 개인 개발자 계정은 최근 정책상 테스터 12명 · 연속 14일 테스트가 필요할 수 있습니다)
4. 테스트 통과 후 **프로덕션** 출시

## 7. 학생 폰 사용 (한 번만)

1. 앱 설치 → 첫 화면에서 **이름**과 선생님께 받은 **4자리 비밀번호** 입력 → 로그인
2. 같은 이름이 여러 명이면 **학년 선택** 칸이 나타납니다.
3. 원장님은 이름에 **임건민** 또는 **원장**을 넣고 원장 PIN(기본 9393)을 입력하면 원장 체험 모드로 열립니다.
4. 로그인 후: 아래 탭 **진도표 · 성적표 · 3D · 상점**, 위 오른쪽 **⚙ 내 정보**에서
   알림 설정 · 알림 테스트 · 개인정보처리방침 · 로그아웃.
5. 다음부터는 앱을 열면 저장된 세션으로 자동 로그인됩니다 (30일, 그 뒤에는 다시 로그인).

## 8. 알림이 안 올 때

* 폰 설정 › 앱 › GNS 진도표 › 알림 이 켜져 있는지
* 배터리 최적화에서 앱이 제한되지 않았는지 (제조사별 '절전' 설정)
* ⚙ 내 정보 화면의 '마지막 확인' 문구 확인
* 시험 기록은 **학원 태블릿에서 채점이 끝나야** Supabase 에 올라갑니다. 채점 전에는 알림이 없습니다.
