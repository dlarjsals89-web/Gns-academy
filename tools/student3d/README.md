# GNS 학생 3D 로우폴리 생성기 (2026-12-20)

`gns-student3d.js`(v7)가 쓰는 `assets/models/student-boy1·boy2·girl1·girl2.glb` 를 만드는 자체 제작(절차적) 스크립트다.
TripoSR 로 만든 뭉개진 메시·텍스처를 대신해, 시안(`attachments/2026-12-18/student-3d-*-apose.png`)의
**선명한 로우폴리(faceted) 치비 스타일**을 그대로 3D 로 재구성했다. 외부 모델·이미지·텍스처를 쓰지 않으므로
상업적 이용에 제약이 없다(자체 제작 · CC0/MIT 호환).

- `python3 tools/student3d/build_students.py [boy1 boy2 girl1 girl2]` → `assets/models/student-*.glb`
- 메시 구성: `StudentBody`(정점 색 · flat 노멀 로우폴리, `TEXCOORD_1.x=1` 은 옷 색으로 물들일 겉옷) ·
  `StudentFace`(앞 얼굴 판, UV 1:1 평면 매핑 → `gns-student3d.js` 가 표정 16종 캔버스를 텍스처로 올림) ·
  `StudentExtra`(boy2 둥근 안경 — 눈 소품을 쓰면 숨김)
- 뼈대 10관절(identity rest): `body`·`head`·`armL/elbowL`·`armR/elbowR`·`legL/kneeL`·`legR/kneeR`, 키 1.0·발 y=0·앞 +Z
- `preview.py` 는 브라우저 없이 빠르게 실루엣을 확인하는 소프트웨어 래스터라이저다.
