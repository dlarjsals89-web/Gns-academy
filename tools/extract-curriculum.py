#!/usr/bin/env python3
"""math-3d.html 안의 교육과정 데이터 블록(const GNS = …)을 gns-curriculum.js 로 뽑는다.

수학의 산(math-mountain.html)·수학 열차(math-train.html)·등산로(trail.html)는
math-3d.html 을 건드리지 않고 같은 단원 데이터를 이 파일로 나눠 쓴다.

    python3 tools/extract-curriculum.py            # 저장소 루트에서
    python3 tools/extract-curriculum.py --force    # 그래도 지금 파일을 덮어쓴다

★ 2026-12-12 부터 gns-curriculum.js 가 math-3d.html 의 블록보다 **앞서 있다**.
   (초5 「다각형」 삭제 · 확률과 통계 「경우의 수와 이항정리」 신설 · 관문(gate) 9개는
    gns-curriculum.js 에만 있다. math-3d.html 안의 블록은 12-09 자 그대로다.)
   그래서 그냥 뽑으면 trail.html·gns-next.js 가 쓰는 GATES·GATE_OF·TILES 가 사라지고
   단원 하나가 되살아난다. 이 스크립트는 그런 '되돌리기'를 알아채면 쓰지 않고 멈춘다.
   math-3d.html 쪽 블록을 먼저 최신으로 올린 뒤에 다시 돌리면 된다.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'math-3d.html')
DST = os.path.join(ROOT, 'gns-curriculum.js')
FORCE = '--force' in sys.argv[1:]

src = open(SRC, encoding='utf-8').read()
m = re.search(r'<script>(/\* GNS 영어수학 · 2022 개정 수학 교육과정 3D 맵 — curriculum data.*?\n\}\)\(\);\n)</script>', src, re.S)
if not m:
    sys.exit('교육과정 데이터 블록을 찾지 못했습니다 (math-3d.html 의 const GNS 블록 머리말이 바뀌었는지 확인).')
body = m.group(1)
if 'const GNS = (function () {' not in body or 'UNIT_NO_CALC' not in body:
    sys.exit('뽑은 블록이 예상과 다릅니다.')

UNIT_RE = re.compile(r"^\s*\['([a-z0-9-]+)',", re.M)


def unit_ids(text):
    return set(UNIT_RE.findall(text))


if os.path.exists(DST) and not FORCE:
    now = open(DST, encoding='utf-8').read()
    lost_units = sorted(unit_ids(now) - unit_ids(body))
    lost_exports = [k for k in ('const GATES', 'const TILES', 'GATE_OF')
                    if k in now and k not in body]
    if lost_units or lost_exports:
        sys.exit(
            'gns-curriculum.js 가 math-3d.html 의 블록보다 앞서 있어 덮어쓰지 않았습니다.\n'
            '  잃게 되는 단원: %s\n'
            '  잃게 되는 것: %s\n'
            '  (trail.html · gns-next.js 가 GATES/TILES 를 씁니다.)\n'
            '  math-3d.html 의 블록을 먼저 최신으로 올린 뒤 다시 돌리거나, 정말 되돌리려면 --force.'
            % (', '.join(lost_units) or '없음', ', '.join(lost_exports) or '없음'))

out = ('/* 자동 생성 — 직접 고치지 마세요. 원본: math-3d.html 의 교육과정 데이터 블록.\n'
       '   다시 만들기: python3 tools/extract-curriculum.py */\n' + body + 'window.GNS = GNS;\n')
open(DST, 'w', encoding='utf-8').write(out)
print('gns-curriculum.js', len(out), 'bytes')
