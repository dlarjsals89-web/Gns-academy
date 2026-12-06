# GNS 시험장 (일체형 부스 앱)

갤럭시 탭 같은 안드로이드 기기에서 **크롬도, 로컬 HTTP 서버도 거치지 않고**
`exam-zone.html` 을 전체 화면으로 띄우고 **USB 외장 웹캠(UVC)** 영상을 페이지에 바로 넘기는 앱입니다.
(별도로 깔던 `GNS 웹캠 브릿지` 앱의 일체형 버전입니다.)

- 패키지 `com.gnsacademy.examkiosk` · 앱 이름 **GNS 시험장** · `minSdk 24` · `targetSdk 34`
- 전체 화면 `WebView` → `https://dlarjsals89-web.github.io/Gns-academy/exam-zone.html`
- USB 웹캠: [`com.herohan:UVCAndroid:1.0.13`](https://github.com/shiyinghan/UVCAndroid) — 꽂으면 권한 요청,
  `1280×960 → 1280×720 → 1024×768 → 640×480` 순으로 시도하고, 4초 동안 영상이 없으면 다음 크기로 다시 엽니다.
- 화면 왼쪽 위에 손가락 하나 크기의 상태 바(웹캠 상태 · `🎥 다시` · `🔄 새로고침`)만 둡니다.

## 페이지가 쓰는 다리 (`window.GnsNativeWebcam`)

| 함수 | 돌려주는 값 |
| --- | --- |
| `isConnected()` | `boolean` — 웹캠이 열려 최신 사진이 준비됨 |
| `getWidth()` / `getHeight()` | `int` — 현재 프레임 크기 |
| `getLatestFrameBase64()` | `String` — `data:image/jpeg;base64,…` 최신 JPEG (없으면 `null`) |
| `startBackgroundRelay(url, key, seat, zoom, flipV, rot180)` | `boolean` — 화면이 꺼져도 송출하는 포그라운드 서비스를 켠다 |
| `updateRelayOpts(seat, zoom, flipV, rot180)` | 자리·배율·반전만 바꿀 때 (송출은 끊기지 않음) |
| `stopBackgroundRelay()` | 상시 알림과 절전 방지를 함께 내린다 |
| `isBackgroundRelayRunning()` | `boolean` — 지금 네이티브 송출이 도는지 |

`exam-zone.html` 은 카메라 창을 열 때 `isConnected()` 가 `true` 면 네이티브 일체형 모드로
`180ms` 마다 최신 사진을 `<canvas>` 에 그려 기존 자동 스캔(AS)·1쪽→2쪽 연속 촬영·`📸 지금 찍기`·저장을
그대로 실행합니다. 웹캠이 아직 안 꽂혔으면 내장 카메라로 열되, `📱 일체형 웹캠` 버튼으로 전환할 수 있고
웹캠을 꽂으면 자동으로 일체형 모드로 바뀝니다.

## 📡 공기계 카메라 송출 (태블릿으로 중계)

이 앱의 USB 웹캠 화면을 **다른 기기의 시험 존으로 그대로 보낼 수 있습니다** (APK 수정 없이 웹페이지만으로).

1. 공기계: 앱을 열고 상단 **📡 카메라 송출** (또는 `exam-zone.html?cam=2`) → 원장님 PIN → 자리 선택.
2. 태블릿: `exam-zone.html?seat=2` → 📷 촬영 → **📡 원격 카메라** → 공기계 화면이 미리보기로 나옵니다.
3. 태블릿에서 **📸 지금 찍기** → 공기계가 그 순간 고화질로 찍어 보내고, 1쪽/2쪽 슬롯에 저장됩니다.

- 두 기기가 **같은 Supabase**(`gns-cloud-v1`)를 쓰면 됩니다. 공기계에 설정이 없으면 송출기 화면에
  태블릿의 **세팅 코드(GNS1-…)**를 붙여넣는 안내가 나옵니다. 표 구조는 그대로이고
  `gns-remote-cam-{자리}` · `-pv` · `-ctl` 세 줄을 더 씁니다.
- **🔍 확대(1.0x~3.0x)** — 웹캠이 멀어 시험지가 작게 보이면 가운데를 잘라 크게 보냅니다.
  조절은 원장님 PIN이 필요하고, 태블릿 슬라이더로 움직이면 공기계 배율이 따라 바뀝니다.

## 🌙 화면을 꺼도 송출은 계속됩니다 (v1.1~)

공기계는 화면을 켜 둘 필요가 없습니다. **송출을 켠 채로 전원 버튼을 눌러 화면을 꺼도** 태블릿에서
계속 보이고 📸 촬영 요청도 됩니다. (화면만 꺼지는 것이고, USB 웹캠·중계는 포그라운드 서비스가 이어서 맡습니다)

- 송출을 켜면 상시 알림 **“📡 GNS 원격 카메라 송출 중 · N번 자리”** 가 내려갑니다. 이 알림이 보이면 화면을 꺼도 됩니다.
- 구조 — 앱 화면이 앞에 있을 때는 웹페이지가 송출하고, **화면이 꺼지거나 앱이 뒤로 가면(onStop)**
  `RelayService` 가 바통을 받아 **네이티브 Java 로 직접** Supabase 에 프리뷰(640px)를 올리고
  촬영 요청(`shoot`)을 받아 고화질(1600px)을 올립니다. 다시 화면을 켜면 웹페이지가 이어받습니다.
  (한 행을 두 곳에서 동시에 덮어쓰지 않도록 송출 주인은 한 번에 하나입니다)
- `WAKE_LOCK`(부분 절전 방지)을 잡고 있어 화면이 꺼져도 CPU·USB 가 잠들지 않습니다.
- 안드로이드 13+ 에서는 첫 실행 때 **알림 권한**을 물어봅니다 — 허용해야 상시 알림이 보입니다.
- 송출을 닫으면 알림도 함께 사라지고 절전 방지도 풀립니다.
- 앱이 화면에 떠 있는 동안에는 기존처럼 `FLAG_KEEP_SCREEN_ON` 으로 화면이 저절로 꺼지는 것을 막습니다.

## 설치

1. [최신 APK 받기](https://github.com/dlarjsals89-web/Gns-academy/releases/tag/exam-kiosk-latest)
   → `GNS-Exam-Kiosk.apk` 를 내려받아 설치합니다.
   ("출처를 알 수 없는 앱 설치" 허용이 필요할 수 있습니다.)
2. USB-C OTG 젠더(또는 허용된 허브)에 웹캠을 꽂고 앱을 엽니다.
3. **"USB 기기를 사용하도록 허용하시겠습니까?"** 창이 뜨면 **허용**을 누릅니다.
   (앱을 열기 전에 꽂아 두면 앱이 자동으로 뜹니다.)
4. 왼쪽 위 상태 바에 `🎥 웹캠 연결됨 1280×720` 이 뜨면 준비 완료입니다.
5. 시험장에서 📷 를 누르면 **📱 일체형 웹캠** 모드로 바로 시작합니다.

> 웹캠이 안 잡히면 상태 바의 `🎥 다시` 를 누르세요. 인터넷이 끊겨 화면이 안 뜨면 `🔄` 로 새로고침합니다.
> 처음 한 번은 내장 카메라 권한(예비 경로)을 물을 수 있습니다 — 허용해 두면 웹캠이 없을 때도 쓸 수 있습니다.

## 직접 빌드

```bash
cd android-exam-kiosk
./gradlew assembleDebug
# 결과: app/build/outputs/apk/debug/app-debug.apk
```

서명은 저장소의 `keystore/gns-bridge.jks`(별칭 `gnsbridge`)로 합니다 — 같은 키라 새 버전을 덮어쓸 수 있습니다.
개인용 사이드로드 앱이며 Play 스토어에는 올리지 않습니다.

`.github/workflows/build-exam-kiosk.yml` 이 저장소에 있으면 `android-exam-kiosk/**` 를 고칠 때마다
GitHub Actions 가 APK 를 빌드해 `exam-kiosk-latest` 릴리스에 올립니다.
(워크플로 파일 원본은 `android-exam-kiosk/ci/build-exam-kiosk.yml`)
