#!/usr/bin/env python3
"""확통-01 확률의 뜻과 활용 — 예시 생성기(원래 ../gen_school_p_prob.py 문항을 그대로 씀). 다른 단원 생성기의 본보기."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import run
import gen_school_p_prob as P
META = dict(unit="p-prob", tag="확통-01", title="확률의 뜻과 활용", grade="확률과 통계", minutes=50)
if __name__ == "__main__":
    run(META, P.GEN)
