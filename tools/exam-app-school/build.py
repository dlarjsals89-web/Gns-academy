#!/usr/bin/env python3
"""python3 build.py <unit> [--pdf 1,7,20]  →  out/<unit>-keys.json, out/<unit>-sheets.json (+ out/<unit>-v01.pdf ...)
units/<unit 의 - 를 _ 로>.py 를 불러 20회차를 만들고 형식·다양성·지면 넘침을 검사한다."""
import sys, os, json, importlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib")); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "units"))
import gx, render
def main():
    unit = sys.argv[1]; pdf = [1, 2, 20]
    if "--pdf" in sys.argv: pdf = [int(x) for x in sys.argv[sys.argv.index("--pdf") + 1].split(",")]
    mod = importlib.import_module(unit.replace("-", "_"))
    keys, sheets, weak = gx.build_unit(mod)
    root = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(root, "out"); os.makedirs(out, exist_ok=True)
    json.dump(keys, open(os.path.join(out, unit + "-keys.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(sheets, open(os.path.join(out, unit + "-sheets.json"), "w", encoding="utf-8"), ensure_ascii=False)
    over = render.to_pdf([(sheets[v - 1], keys[v - 1]) for v in range(1, 21)], os.path.join(out, unit + "-all.pdf"))
    if pdf: render.to_pdf([(sheets[v - 1], keys[v - 1]) for v in pdf], os.path.join(out, unit + "-sample.pdf"))
    print("OK %s: 20회차" % unit)
    if weak: print("  ⚠ 회차끼리 너무 닮은 문항(서로 다른 판이 8개 미만):", weak)
    if over: print("  ⚠ 지면 넘침 (회차, 쪽, 단, 넘친 px):", over[:12], "… 총 %d곳" % len(over))
    if hasattr(mod, "selfcheck"): mod.selfcheck(); print("  검산(selfcheck) 통과")
    return 1 if (weak or over) else 0
if __name__ == "__main__": sys.exit(main())
