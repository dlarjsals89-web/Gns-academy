# GNS 웹캠 브릿지 (Android)

갤럭시 탭 같은 안드로이드 기기에서 **USB 외장 웹캠(UVC)** 영상을
`exam-zone.html` 로 넘겨 주는 아주 작은 앱입니다.

안드로이드 크롬은 USB 웹캠을 `getUserMedia` 로 잡지 못합니다.
그래서 이 앱이 웹캠을 대신 열어 **`http://127.0.0.1:18765`** 로 최신 사진을 내보내고,
`exam-zone.html` 은 그 사진을 받아 **자동 스캔(AS)·1쪽→2쪽 연속 촬영·📸 지금 찍기**를
그대로 실행합니다.

## 쓰는 순서 (태블릿)

1. [최신 APK 받기](https://github.com/dlarjsals89-web/Gns-academy/releases/tag/webcam-bridge-latest)
   → `GNS-Webcam-Bridge.apk` 를 내려받아 설치합니다.
   ("출처를 알 수 없는 앱 설치" 허용이 필요할 수 있습니다.)
2. 앱을 엽니다. USB-C OTG 젠더(또는 허용된 허브)에 웹캠을 꽂습니다.
3. **"USB 기기를 사용하도록 허용하시겠습니까?"** 창이 뜨면 **허용**을 누릅니다.
4. 앱 화면에 `🟢 연결됨 1280×720` 이 뜨면 준비 완료입니다.
5. `시험장 열기` → `exam-zone` 에서 📷 를 누르면 **자동으로 🔌 USB 웹캠 모드**로 시작합니다.
   (앱이 꺼져 있으면 예전처럼 📱 내장 카메라로 열립니다.)
6. 크롬이 **‘로컬 네트워크 기기’ 접근**을 물으면 **[허용]** 을 눌러 주세요. (한 번만 물어봐요)
   크롬 142 부터는 https 페이지가 내 기기의 127.0.0.1 에 접근할 때 이 권한을 묻습니다.
   잘못 눌러 막혔다면 주소창 왼쪽 ⓘ/자물쇠 → **로컬 네트워크 → 허용**.

> 계속 켜 두려면 앱의 `🔋 배터리 최적화 해제` 를 한 번 눌러 주세요.
> 알림창에 "GNS 웹캠 브릿지 실행 중" 이 떠 있는 동안에는 화면을 꺼도 동작합니다.

## API (exam-zone.html 이 쓰는 주소)

| 주소 | 응답 |
| --- | --- |
| `GET /health` | `{"ok":true,"connected":true,"width":1280,"height":720}` |
| `GET /shot.jpg` | 최신 프레임 JPEG (아직 없으면 503) |
| `GET /status` | `{"ok":true,"message":"연결됨 1280×720 …"}` |

모든 응답에 `Access-Control-Allow-Origin: *`, `Access-Control-Allow-Methods: GET, HEAD, OPTIONS`,
`Access-Control-Allow-Private-Network: true`, `Cache-Control: no-store` 헤더가 붙습니다.
서버는 **127.0.0.1(루프백)** 에만 바인딩되어 같은 기기 밖에서는 접근할 수 없습니다.

> 크롬의 Local Network Access(142+) 때문에 페이지는 `targetAddressSpace: "loopback"` 으로 요청하고,
> `loopback-network` 권한이 `denied` 면 안내 문구를 띄웁니다. 권한을 허용하면 바로 동작합니다.

## 구조

```
app/src/main/java/com/gnsacademy/webcambridge/
  MainActivity.java      화면(상태·미리보기·시험장 열기) — 자기 서버를 읽어서 보여 준다
  BridgeService.java     포그라운드 서비스 — UVC 카메라를 열고 NV21 → JPEG 으로 변환
  LocalHttpServer.java   초경량 HTTP 서버 (127.0.0.1:18765)
  BridgeState.java       스레드 사이에서 공유하는 최신 프레임·상태
```

- UVC 라이브러리: [`com.herohan:UVCAndroid:1.0.13`](https://github.com/shiyinghan/UVCAndroid) (Maven Central)
- `minSdk 24`, `targetSdk 34`, Java 8
- 포그라운드 서비스 타입: `connectedDevice` (USB 장치 유지)

## 직접 빌드

```bash
cd android-webcam-bridge
./gradlew assembleDebug
# 결과: app/build/outputs/apk/debug/app-debug.apk
```

GitHub Actions(`.github/workflows/build-webcam-apk.yml`)가 `android-webcam-bridge/**` 가 바뀔 때마다
APK 를 빌드해 **Release `webcam-bridge-latest`** 에 자동으로 올립니다.

> 워크플로 파일은 [`ci/build-webcam-apk.yml`](ci/build-webcam-apk.yml) 에 같은 내용으로 들어 있습니다.
> 저장소에 자동으로 올릴 권한이 없는 도구(예: 권한이 제한된 GitHub App)로 작업할 때는
> 이 파일을 `.github/workflows/build-webcam-apk.yml` 로 한 번 복사해 두면 그다음부터 자동 빌드됩니다.

## 서명 키

`keystore/gns-bridge.jks` (별칭 `gnsbridge`, 비밀번호 `gnsbridge2026`) 는
**앱을 덮어쓸 수 있게 하려고** 저장소에 함께 두었습니다. 개인용 사이드로드 앱이며
Play 스토어에는 올리지 않습니다.
