# GNS 학생 3D 모델 파이프라인 (2026-12-20 · v8)

`gns-student3d.js`(v8)가 쓰는 `assets/models/student-boy1·boy2·girl1·girl2.glb` 의 출처와 만드는 방법.

## 지금 쓰는 모델 (3D 생성 도구로 제작)
시안(`attachments/2026-12-18/student-3d-*-apose.png`)을 그대로 입력으로 넣어 실제 3D 생성 도구로 뽑았다.

| 모델 | 도구(스페이스) | 모델 라이선스 | 앞면 | 삼각형 | 텍스처 |
|---|---|---|---|---|---|
| boy1 | TRELLIS.2-4B (`suvadityamuk/trellis2-cuda`) | MIT | +Z | 96,447 | 2048 JPEG |
| boy2 | `trellis-community/TRELLIS` | MIT | +Z | 2,643 | 2048 JPEG |
| girl1 | TRELLIS.2-4B (`suvadityamuk/trellis2-cuda`) | MIT | +Z | 99,458 | 2048 JPEG |
| girl2 | Stable Fast 3D (`Cq79/stable-fast-3d`) | Stability AI Community License (연매출 < $1M 상업 이용 허용) | -Z → 180° 회전 | 14,260 | 2048 JPEG |

- Tencent Hunyuan3D 는 라이선스가 한국(EU·UK·KR)을 제외해 쓰지 않았다. Meshy 무료는 CC BY 4.0 의무라 쓰지 않았다.
- TRELLIS.2 결과는 99k tris 라 감면을 시험했지만 pymeshlab 텍스처 감면이 얼굴을 뭉개 `target=0`(감면 없음)으로 두었다.
- 최종 GLB: 키 1.0 · 발 y=0 · 가운데 x=0 · 앞 +Z, 10관절 스키닝(`body·head·armL·elbowL·armR·elbowR·legL·kneeL·legR·kneeR`),
  `TEXCOORD_1.x = 1` 은 옷 색으로 물들일 겉옷 마스크(몸통·소매 구역 + 앞가운데 셔츠·흰 셔츠 제외), 재질 `StuBody` 하나.
- `build_from_generated.py`: 생성 GLB 4종 → 사이트용 GLB (`TRELLIS_WORK` 폴더 기준, 기본 `/workspace/trellis-work`).
  `python3 tools/student3d/build_from_generated.py [boy1 boy2 girl1 girl2]` → `$TRELLIS_WORK/final/student-*.glb`.

## 이전 절차적 생성기 (v7 · 2026-12-20 오전, 지금은 미사용)
`build_students.py` · `chars.py` · `kit.py` · `preview.py` 는 저녁 3D 생성 도구 작업 전에 만든
절차적 로우폴리 생성기다(당시 `StudentBody`·`StudentFace`·`StudentExtra` 메시 구성 — v8 JS 는 텍스처 모델 1메시 + 표정 데칼 구조).
참고용으로 폴더에 남겨 둔다.
