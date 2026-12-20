#!/usr/bin/env python3
"""GNS 학생 3D 로우폴리 캐릭터 4종(student-boy1·boy2·girl1·girl2.glb) 생성기.
· 자체 제작(절차적 메시) — 외부 모델·텍스처 없음, 상업적 이용 자유(CC0/MIT 호환)
· 실행: python3 tools/student3d/build_students.py  → assets/models/student-*.glb
· 구성: StudentBody(정점 색 로우폴리 · TEXCOORD_1.x = 옷 색으로 물들일 겉옷 표시) ·
        StudentFace(얼굴 판 · gns-student3d.js 가 표정 캔버스 텍스처를 올린다) · StudentExtra(boy2 안경)
· 뼈대 10관절: body·head·armL·elbowL·armR·elbowR·legL·kneeL·legR·kneeR (키 1.0, 발 y=0, 앞 +Z)
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chars
from kit import GLB

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'models'))
SKIN = {'boy1': '#F0C6A6', 'boy2': '#ECC2A1', 'girl1': '#F2C9A9', 'girl2': '#EEC0A0'}
for name in (sys.argv[1:] or list(chars.BUILDERS)):
    buf, face, extra = chars.BUILDERS[name]()
    g = GLB(); g.body = buf; g.face = face; g.extra = extra
    tot = g.save(os.path.join(OUT, 'student-%s.glb' % name), chars.J, face=None, face_skin=SKIN[name])
    print(name, 'tris', len(buf.P) // 3, 'glb', tot, 'bytes')
