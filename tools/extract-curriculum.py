#!/usr/bin/env python3
"""math-3d.html 안의 교육과정 데이터 블록(const GNS = …)을 gns-curriculum.js 로 뽑는다.

수학의 산(math-mountain.html)은 math-3d.html 을 건드리지 않고 같은 102단원 데이터를 쓴다.
math-3d.html 의 단원·연결을 고친 뒤에는 이 스크립트를 다시 돌려 두 화면을 맞춘다.

    python3 tools/extract-curriculum.py            # 저장소 루트에서
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'math-3d.html'), encoding='utf-8').read()
m = re.search(r'<script>(/\* GNS 영어수학 · 2022 개정 수학 교육과정 3D 맵 — curriculum data.*?\n\}\)\(\);\n)</script>', src, re.S)
if not m:
    sys.exit('교육과정 데이터 블록을 찾지 못했습니다 (math-3d.html 의 const GNS 블록 머리말이 바뀌었는지 확인).')
body = m.group(1)
if 'const GNS = (function () {' not in body or 'UNIT_NO_CALC' not in body:
    sys.exit('뽑은 블록이 예상과 다릅니다.')
out = ('/* 자동 생성 — 직접 고치지 마세요. 원본: math-3d.html 의 교육과정 데이터 블록.\n'
       '   다시 만들기: python3 tools/extract-curriculum.py */\n' + body + 'window.GNS = GNS;\n')
open(os.path.join(ROOT, 'gns-curriculum.js'), 'w', encoding='utf-8').write(out)
print('gns-curriculum.js', len(out), 'bytes')
