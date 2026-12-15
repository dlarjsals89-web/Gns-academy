# 📱 GNS 진도표 — 학생용 안드로이드 앱

지엔에스영어수학학원 학생이 자기 폰에서 **진도표(world.html)** 를 보고,
시험에 통과하면 **"🎉 통과닷!" 알림**을 바로 받는 앱입니다.

| | |
|---|---|
| 앱 이름 | GNS 진도표 |
| 패키지 | `kr.gnsacademy.student` |
| 버전 | 1.0.0 (versionCode 1) |
| minSdk / targetSdk | 24 (Android 7.0) / **36 (Android 16)** |
| 화면 | `https://dlarjsals89-web.github.io/Gns-academy/world.html` (풀스크린 WebView) |

> targetSdk 36 은 2026-08-31 부터 Google Play 가 **새 앱**에 요구하는 값입니다.

---

## 1. 어떻게 동작하나

```
학원 태블릿(시험장)  ── 채점·통과 기록 ──▶  Supabase gns_state (id = gns-main)
                                                    │  (읽기만)
                                                    ▼
                                   학생 폰 앱 ── 15분마다 + 앱을 열 때마다 확인
                                        │              └─ 새 통과가 있으면 알림
                                        └─ 받아 둔 진도를 world.html 저장소에 '더해서' 보여 줌
```

* **알림** — `WorkManager` 가 15분마다(안드로이드 최소 주기) `gns-main` 한 줄을 읽어,
  이 학생의 시험 기록 중 `pass=true` 이고 지난번에 본 시각(`lastAt`)보다 뒤에 생긴 것을 찾습니다.
  처음 연결할 때는 지나간 기록으로 알림을 쏟아 내지 않고 기준점만 잡습니다.
  문구 예: `🎉 통과닷!` / `「일차방정식」 계산력 합격! · 92점`
* **읽기 전용** — 학생 폰은 학원 기록을 **고치지 않습니다**(POST 하지 않음).
  학생 수십 명의 폰이 같은 줄을 동시에 덮어써서 진도가 사라지는 사고를 막기 위한 선택입니다.
  학원 기록을 쓰는 곳은 지금처럼 학원 태블릿의 `exam-zone.html` 하나입니다.
* **화면** — 앱이 마지막으로 받아 둔 학원 기록을 페이지 저장소(`gns-students-v1`, `gns-exams-v1`)에
  **합집합으로 더하고**, '내 학생'을 `selected` 로 맞춘 뒤 페이지를 새로 고칩니다.
  페이지 쪽 연결 정보(`gns-cloud-v1`)는 건드리지 않으므로 페이지가 클라우드에 쓰지 않습니다.

## 2. 폴더

```
android-student-app/
├─ app/src/main/
│  ├─ java/kr/gnsacademy/student/
│  │  ├─ MainActivity.java   WebView · 페이지와의 다리 · 뒤로가기 · 파일 선택
│  │  ├─ SetupActivity.java  주소·anon 키·내 학생·알림 설정
│  │  ├─ PassChecker.java    새 통과 찾기 (핵심 로직)
│  │  ├─ PassWorker.java     15분 주기 확인 (WorkManager)
│  │  ├─ Notifier.java       알림 채널·권한
│  │  ├─ CloudClient.java    Supabase 읽기 (REST)
│  │  ├─ UnitNames.java      단원 이름표
│  │  └─ Prefs.java          이 폰에만 저장되는 설정
│  ├─ assets/inject.js       페이지에 심는 스크립트 (다리 + 진도 합치기)
│  ├─ assets/units.json      단원 102개 이름표 (exam-zone.html 의 __GNS_UNITS__)
│  └─ res/                   아이콘·스플래시·화면
├─ app/src/test/…            알림 판정 JVM 테스트
└─ tools/
   ├─ make_icons.py          학원 로고로 앱 아이콘 다시 만들기
   └─ test_bridge.py         world.html 에 실제로 심어 보는 검사 (headless Chromium)
```

## 3. 빌드

준비: JDK 17, Android SDK `platforms;android-36` · `build-tools;36.0.0`, Gradle 8.13(래퍼 사용).

```bash
cd android-student-app
# 서명 정보 (아래 4번) 를 keystore.properties 또는 환경변수로 준비한 뒤
./gradlew bundleRelease assembleRelease
# 결과
#   app/build/outputs/bundle/release/app-release.aab   ← 플레이스토어 업로드용
#   app/build/outputs/apk/release/app-release.apk      ← 직접 설치·테스트용
```

검사 (총 13개):

```bash
./gradlew testDebugUnitTest          # 알림 판정 6 · 화면이 뜨는지 2 · 알림 끝까지 5
python3 tools/test_bridge.py         # 실제 world.html 에 진도가 더해지는지 8가지
```

* `ScreenTest` — 설정·메인 화면이 실제로 만들어지는지 (테마·레이아웃·리소스 확인, Robolectric)
* `NotificationFlowTest` — 가짜 Supabase 응답 → 알림까지. 제목 `🎉 통과닷!`, 본문 `「일차방정식」 계산력 합격! · 92점`
* 이 작업 환경은 Robolectric 이 쓰는 android-all jar 를 직접 받을 수 없어(429) 미리 받아 둔 폴더를 씁니다:
  `ROBOLECTRIC_DEPS_DIR=/path/to/robo-deps ./gradlew testDebugUnitTest`
  (일반 PC 에서는 그냥 `./gradlew test` 로 자동 다운로드됩니다)

## 4. 서명 키 ⚠️

| | |
|---|---|
| 키 파일 | `downloads/keystore/gns-student-release.jks` (저장소 **밖**) |
| 별칭 | `gns-student` (RSA 4096, 10,000일) |
| 비밀번호 | `keystore.properties`(gitignore) 또는 환경변수 |
| 인증서 SHA-256 | `a8caf6b7b3fa87e633c8ec0877efb6da4c664fd1bff9554b976f0f00e7015997` |

빌드는 아래 순서로 서명 정보를 찾습니다.

1. 환경변수 `GNS_KS_FILE` · `GNS_KS_STORE_PASSWORD` · `GNS_KS_ALIAS` · `GNS_KS_KEY_PASSWORD`
2. `android-student-app/keystore.properties` (`storeFile`, `storePassword`, `keyAlias`, `keyPassword`)

**이전 앱(`gns-bridge.jks`)을 재사용하지 않았습니다.** 그 키는 2026-12-05 공개 저장소에
노출된 이력이 있어, 새 앱은 새 키로 서명합니다. 키 파일·비밀번호는 GitHub 에 올리지 마세요
(`.gitignore` 에 `*.jks`, `keystore.properties` 가 들어 있습니다).

> 앱을 한 번 올린 뒤에는 이 키를 잃어버리면 **업데이트를 올릴 수 없습니다.** 별도 백업해 두세요.

## 5. 플레이스토어 등록 순서

1. Play Console → 새 앱 만들기 (앱 이름 `GNS 진도표`, 기본 언어 한국어, 앱·무료)
2. **앱 콘텐츠**
   * 개인정보처리방침 URL — 학생 이름·시험 기록을 다루므로 필요합니다.
   * 데이터 보안: 수집 항목 = 이름, 학습 기록(시험 점수·통과 여부). 전송은 HTTPS, 삭제 요청 안내.
   * 콘텐츠 등급 설문, 타깃 연령(만 13세 미만 포함 시 보호자 안내), 광고 없음.
3. **비공개 테스트** 트랙에 `GNS-진도표-v1.0.0.aab` 업로드 → 테스터(학생·학부모) 초대
   (신규 개인 개발자 계정은 최근 정책상 테스터 12명 · 14일 테스트가 필요할 수 있습니다)
4. 테스트 통과 후 **프로덕션** 출시

## 6. 학생 폰 설정 (한 번만)

1. 앱 설치 → 처음 열면 설정 화면이 뜹니다 (아래 왼쪽 종 버튼으로도 열 수 있습니다).
2. **Supabase 주소**는 미리 채워져 있습니다. 비어 있으면 `https://qwxeaswadydjelnhnfyp.supabase.co`
3. **anon 키** — 원장님이 Supabase 대시보드 `⚙️ → API Keys → anon/public` 에서 복사해 준 값을 붙여넣기.
4. **학생 목록에서 고르기** → 자기 이름 선택
5. **저장하고 시작하기** → 알림 권한 허용 → `알림 테스트` 로 알림이 뜨는지 확인

연결 정보는 그 폰의 앱 저장소에만 남고, 앱을 지우면 함께 지워집니다.

## 7. 알림이 안 올 때

* 폰 설정 › 앱 › GNS 진도표 › 알림 이 켜져 있는지
* 배터리 최적화에서 앱이 제한되지 않았는지 (제조사별 '절전' 설정)
* 설정 화면의 `지금 확인` 이 어떤 결과를 보여 주는지 확인
* 시험 기록은 **학원 태블릿에서 채점이 끝나야** Supabase 에 올라갑니다. 채점 전에는 알림이 없습니다.
