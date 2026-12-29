# -*- coding: utf-8 -*-
"""exam-zone.html 정답표 어댑터 검증 (quickjs + esprima).

브라우저 없이, 실제 `exam-zone.html` 안의 코드를 그대로 떼어 quickjs 에서 돌린다.
  · esprima — 페이지의 인라인 스크립트 3개 문법 검사
  · keySheets()/keyPlan()/planItems()/planMax()/buildKeyPrompt() — 단원·단계·쪽·구역·문항이
    `data/answer-keys.json` 과 정확히 맞물리는지 (64단원 × 165시험 = 330쪽, 초4~중3)
  · normalizeResult() — 채점 결과 점수 재계산(획득 ÷ 정답표 배점 × 100)이 맞는지,
    만점 100 · 전부 오답 0 · 절반 정답 반올림

사용법
    python3 tools/answer-keys/test_exam_zone_keys.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
HTML_PATH = os.path.join(REPO, "exam-zone.html")
JSON_PATH = os.path.join(REPO, "data", "answer-keys.json")

failures = []


def fail(msg):
    failures.append(msg)


def slice_between(text, start_marker, end_marker):
    i = text.index(start_marker)
    j = text.index(end_marker, i)
    return text[i:j]


def slice_function(text, header):
    i = text.index(header)
    depth, started = 0, False
    for k in range(i, len(text)):
        ch = text[k]
        if ch == "{":
            depth += 1
            started = True
        elif ch == "}":
            depth -= 1
            if started and depth == 0:
                return text[i:k + 1]
    raise SystemExit("함수 끝을 찾지 못했습니다: %s" % header)


def main():
    html = open(HTML_PATH, encoding="utf-8").read()
    doc = json.load(open(JSON_PATH, encoding="utf-8"))

    # ---- 1. 문법 -----------------------------------------------------------------
    try:
        import esprima
    except ImportError:
        esprima = None
    scripts = re.findall(r"<script(?![^>]*src=)[^>]*>(.*?)</script>", html, re.S)
    if esprima:
        for i, s in enumerate(scripts):
            if not s.strip():
                continue
            try:
                esprima.parseScript(s)
            except Exception as e:
                fail("인라인 스크립트 %d 문법 오류: %s" % (i, e))
        print("esprima — 인라인 스크립트 %d개 문법 OK" % len([s for s in scripts if s.strip()]))
    else:
        print("esprima 없음 — 문법 검사 건너뜀")

    try:
        import quickjs
    except ImportError:
        raise SystemExit("quickjs 가 없습니다: pip install quickjs")

    keys_block = slice_between(
        html,
        "const KEYS_URL = \"data/answer-keys.json\";",
        "/* =========================================================\n     9.6 1,000명 기준 상위%",
    )
    normalize = slice_function(html, "function normalizeResult(raw, e, src, model) {")
    paper_block = slice_between(
        html,
        "  /* =========================================================\n     ✦ 다른 단원 시험지 차단",
        "  function normalizeResult(raw, e, src, model) {",
    )
    bench_block = slice_between(
        html,
        "const BENCHMARK_1000 = {",
        "/* 결과 카드에 붙는 공식 정답표 대조 줄",
    )

    ctx = quickjs.Context()
    ctx.set_time_limit(60)
    ctx.eval(open(os.path.join(os.path.dirname(__file__), "..", "..", "gns-points.js"), encoding="utf-8").read())      # 100점 기준 배점
    ctx.eval(
        "const STAGE_DEF = {concept:{id:'concept',short:'개념',per:10},"
        "calc:{id:'calc',short:'연산',per:1},app:{id:'app',short:'응용',per:4}};\n"
        "const PASS = 80;\n"
        "const UNIT = {'e56-mixed': {name: '자연수의 혼합 계산', tierLabel: '초5'}};\n"
        "const MAP_EXAM_KEY = 'gns-exams-v1';\n"
        "var LS = {};\n"
        "var localStorage = {getItem: k => (k in LS ? LS[k] : null), setItem: (k, v) => { LS[k] = String(v); }, removeItem: k => { delete LS[k]; }};\n"
        "function setRecs(recs) { LS[MAP_EXAM_KEY] = JSON.stringify({version: 1, records: recs}); }\n"
        "let OUT = [];\n" + keys_block + "\n" + paper_block + "\n" + normalize + "\n" + bench_block + "\n"
        "function scopeOf(unit, stage, p1, p2) {\n"
        "  const e = {unit: unit, stage: stage, photo: p1 ? 'x' : null, photo2: p2 ? 'x' : null};\n"
        "  const plan = keyPlan(e);\n"
        "  if (!plan) return null;\n"
        "  return {pages: plan.pages.map(x => x.slot), items: planCount(plan), max: planRaw(plan),\n"
        "          parts: plan.pages.map(x => (x.page.parts || []).map(y => (y.id || '-') + ':' + y.kind + ':' + y.items.length)),\n"
        "          pts: plan.pages.map(x => (x.page.parts || []).reduce((a, y) => a + y.items.reduce((b, it) => b + (Number(it.points) || 0), 0), 0)),\n"
        "          label: plan.sheet.label, sheetPages: (plan.sheet.pages || []).length};\n"
        "}\n"
        "function promptOf(unit, stage, p1, p2) {\n"
        "  const e = {unit: unit, stage: stage, photo: p1 ? 'x' : null, photo2: p2 ? 'x' : null};\n"
        "  const plan = keyPlan(e);\n"
        "  return plan ? buildKeyPrompt(e, plan) : '';\n"
        "}\n"
        "function gradeWith(unit, stage, maker) {\n"
        "  const e = {unit: unit, stage: stage, photo: 'x', photo2: 'x', at: 1};\n"
        "  const plan = keyPlan(e);\n"
        "  const items = planItems(plan);\n"
        "  const raw = {items: items.map((o, i) => maker(o, i)), score: 999, summary: 't', paper_code: '', paper_side: null};\n"
        "  const r = normalizeResult(raw, e, 'ai', 'test');\n"
        "  return {score: r.score, earned: r.official ? r.official.earned : null, max: r.official ? r.official.max : null,\n"
        "          items: r.items.length, total: items.length, full: r.official && r.official.partial === false};\n"
        "}\n"
    )
    ctx.eval("var DOC = JSON.parse(%s);" % json.dumps(json.dumps(doc, ensure_ascii=False)))
    ctx.eval("KEYS.doc = DOC; KEYS.ready = true; KEYS.error = '';")

    # ---- 2. 단원·단계·쪽 매핑 -----------------------------------------------------
    units = doc["units"]
    # 페이지가 실제로 쓰는 단계 키(STATION_STAGE) — 키 이름이 어긋나면 연동이 조용히 끊긴다
    mstage = re.search(r"const STATION_STAGE\s*=\s*\{([^}]*)\}", html)
    stage_order = [v for k, v in sorted(re.findall(r"(\d+)\s*:\s*\"([a-z]+)\"", mstage.group(1)),
                                        key=lambda x: int(x[0]))]
    checks = 0
    for code, u in units.items():
        stages = u["stages"]
        want_stages = [x for x in stage_order if not (u["noCalc"] and x == "calc")]
        if list(stages) != want_stages:
            fail("%s 단계 %s ≠ %s" % (code, list(stages), want_stages))
        for sid, sh in stages.items():
            checks += 1
            sc = ctx.eval("JSON.stringify(scopeOf(%s,%s,true,true))" % (json.dumps(code), json.dumps(sid)))
            sc = json.loads(sc)
            if sc is None:
                fail("%s %s — keyPlan 결과 없음(연동 실패)" % (code, sid))
                continue
            if sc["sheetPages"] != 2 or sc["pages"] != [1, 2]:
                fail("%s %s 쪽 매핑 %s (기대 [1,2], sheetPages=%s)" % (code, sid, sc["pages"], sc["sheetPages"]))
            want_items = sum(len(p["items"]) for p in sh["pages"] for p in p["parts"])
            want_max = sum(float(it["points"]) for p in sh["pages"] for pr in p["parts"] for it in pr["items"])
            if sc["items"] != want_items:
                fail("%s %s 문항 수 %s ≠ %s" % (code, sid, sc["items"], want_items))
            if abs(sc["max"] - want_max) > 1e-6:
                fail("%s %s 배점 합 %.2f ≠ %.2f" % (code, sid, sc["max"], want_max))
            for i, pg in enumerate(sh["pages"]):
                want_parts = [(p["id"] or "-") + ":" + p["kind"] + ":" + str(len(p["items"])) for p in pg["parts"]]
                if sc["parts"][i] != want_parts:
                    fail("%s %s %d쪽 구역 %s ≠ %s" % (code, sid, i + 1, sc["parts"][i], want_parts))
                if abs(sc["pts"][i] - sum(float(it["points"]) for p in pg["parts"] for it in p["items"])) > 1e-6:
                    fail("%s %s %d쪽 배점 합 불일치" % (code, sid, i + 1))

            # 한 쪽만 찍었을 때 그 쪽만 채점하는지
            one = json.loads(ctx.eval("JSON.stringify(scopeOf(%s,%s,true,false))" % (json.dumps(code), json.dumps(sid))))
            if one["pages"] != [1] or one["items"] != len(sh["pages"][0]["parts"][0]["items"]) or one["items"] != sum(len(p["items"]) for p in sh["pages"][0]["parts"]):
                fail("%s %s 1쪽 단독 채점 매핑 이상: %s" % (code, sid, one))
            two = json.loads(ctx.eval("JSON.stringify(scopeOf(%s,%s,false,true))" % (json.dumps(code), json.dumps(sid))))
            if two["pages"] != [2]:
                fail("%s %s 2쪽 단독 채점 매핑 이상: %s" % (code, sid, two))
    print("keyPlan — %d단원 · %d시험 · 2쪽 매핑 검사 완료" % (len(units), checks))

    # ---- 3. 프롬프트 -------------------------------------------------------------
    pr = ctx.eval("promptOf('e56-mixed','concept',true,true)")
    for needle in [
        "[공식 정답표 · 초5-01 자연수의 혼합 계산 (e56-mixed) · 개념 시험지 · 1쪽 + 2쪽]",
        "===== 1쪽 · 개념 빈칸 10문항 =====",
        "===== 2쪽 · 백지 정리 · 서술형 · 논술 =====",
        "[PART A 백지 정리 · 1문항",
        "11) 문항:",
        "12) 문항:",
        "모범답안:",
        "핵심 요소:",
        "채점기준:",
        "배점 합계: 30점",
        "학원 채점·운영 메모",
    ]:
        if needle not in pr:
            fail("프롬프트에 '%s' 없음" % needle)

    pr2 = ctx.eval("promptOf('e34-num','calc',true,true)")
    for needle in ["===== 1쪽 · ② 연산 1–23번 =====", "===== 2쪽 · ② 연산 24–46번 =====", "= 3457", "배점 합계: 46점"]:
        if needle not in pr2:
            fail("초4 연산 프롬프트에 '%s' 없음" % needle)

    pr3 = ctx.eval("promptOf('e34-num','concept',true,true)")
    if "B1) 문항:" not in pr3 or "B3) 문항:" not in pr3:
        fail("초4 개념 2쪽 서술형이 인쇄 번호(B1·B3)로 들어가지 않음")
    if "1쪽 · 개념 빈칸 10문항" not in pr3:
        fail("초4 개념 1쪽 라벨 없음")

    pr4 = ctx.eval("promptOf('e56-line','app',true,true)")
    for needle in ["시험지 · 1쪽 + 2쪽", "1쪽 활용 4문항 / 2쪽 활용 4문항 = 모두 8문항", "1) ", "5) ", "배점 합계: 80점"]:
        if needle not in pr4:
            fail("초6 2단계 활용 프롬프트에 '%s' 없음" % needle)

    # ---- 3-b. 중등(m1~m3) — 같은 어댑터로 정답표 배지·1:1 프롬프트가 붙는지 -------------------
    pm1 = ctx.eval("promptOf('m1-prime','concept',true,true)")
    for needle in [
        "[공식 정답표 · 중1-01 소인수분해 (m1-prime) · 개념 시험지 · 1쪽 + 2쪽]",
        "===== 1쪽 · 개념 빈칸 11문항 =====",
        "===== 2쪽 · 백지·서술형·논술 =====",
        "배점 합계: 26점",
    ]:
        if needle not in pm1:
            fail("중1 개념 프롬프트에 '%s' 없음" % needle)

    pm2 = ctx.eval("promptOf('m3-quadeq','calc',true,true)")
    for needle in ["[공식 정답표 · 중3-03 이차방정식 (m3-quadeq) · 연산 시험지 · 1쪽 + 2쪽]",
                   "===== 1쪽 · ② 연산 1–23번 =====", "===== 2쪽 · ② 연산 24–46번 =====",
                   "배점 합계: 46점"]:
        if needle not in pm2:
            fail("중3 연산 프롬프트에 '%s' 없음" % needle)

    pm3 = ctx.eval("promptOf('m2-sys','app',true,true)")
    for needle in ["[공식 정답표 · 중2-04 연립일차방정식 (m2-sys) · 응용 시험지 · 1쪽 + 2쪽]",
                   "1쪽 PART A 활용 5문항 / 2쪽 PART A 활용 4문항 = 모두 9문항", "배점 합계: 36점"]:
        if needle not in pm3:
            fail("중2 활용 프롬프트에 '%s' 없음" % needle)

    # 중등 2단계(NO_CALC) 단원은 개념·활용 두 단계만 정답표가 붙는다
    for code in ("m1-basic", "m2-stat", "m3-sin"):
        for sid in ("concept", "app"):
            if ctx.eval("scopeOf(%s,%s,true,true) !== null" % (json.dumps(code), json.dumps(sid))) is not True:
                fail("%s %s 정답표 연동 실패" % (code, sid))
        if ctx.eval("promptOf(%s,'app',true,true).length > 0" % json.dumps(code)) is not True:
            fail("%s 활용 프롬프트가 비어 있음" % code)
    print("중등 32단원 — 중1/중3 개념·연산·활용 프롬프트와 2단계 단원 확인 완료")

    # 미연동(고등) 단원은 keyPlan 이 null 이어야 한다 (기존 AI 직접 채점 fallback)
    for mid in ("h1-poly", "h2-func", "c1-diff"):
        if ctx.eval("scopeOf(%s,'concept',true,true) === null" % json.dumps(mid)) is not True:
            fail("정답표에 없는 단원(%s)인데 keyPlan 이 null 이 아님" % mid)
        if ctx.eval("promptOf(%s,'concept',true,true)" % json.dumps(mid)) != "":
            fail("정답표에 없는 단원(%s)인데 프롬프트가 만들어짐" % mid)
    print("buildKeyPrompt — 대표 10종 확인 완료 (초4/초5/초6/중1/중2/중3 · 개념/연산/활용 · 미연동 fallback)")

    # ---- 4. 채점 점수 재계산 -----------------------------------------------------
    def expect_score(earned, total):
        return round(earned / total * 100) if total else 0

    sample = [("e34-num", "calc"), ("e56-mixed", "concept"), ("e56-mixed", "app"),
              ("e56-fracdiv", "calc"), ("e56-line", "app"), ("e34-plane", "concept"),
              ("m1-prime", "concept"), ("m2-sys", "calc"), ("m3-quadeq", "app"), ("m1-basic", "app")]
    for code, sid in sample:
        sh = units[code]["stages"][sid]
        total = sum(float(it["points"]) for p in sh["pages"] for pr_ in p["parts"] for it in pr_["items"])

        allright = json.loads(ctx.eval(
            "JSON.stringify(gradeWith(%s,%s,function(o){return {no:o.no, page:o.page, part:o.part, ok:true, points:o.raw, max:o.raw, prompt:'p', student_answer:'a'};}))"
            % (json.dumps(code), json.dumps(sid))))
        if allright["score"] != 100 or abs((allright["earned"] or 0) - 100) > 0.01:      # 문항 점수는 100점 기준(gns-points.js)
            fail("%s %s 만점 채점 %s (기대 100 / %s점)" % (code, sid, allright, total))

        allwrong = json.loads(ctx.eval(
            "JSON.stringify(gradeWith(%s,%s,function(o){return {no:o.no, page:o.page, part:o.part, ok:false, points:0, prompt:'p', student_answer:'b'};}))"
            % (json.dumps(code), json.dumps(sid))))
        if allwrong["score"] != 0:
            fail("%s %s 전부 오답 채점 %s (기대 0)" % (code, sid, allwrong))

        half = json.loads(ctx.eval(
            "JSON.stringify(gradeWith(%s,%s,function(o,i){return {no:o.no, page:o.page, part:o.part, ok:i%%2===0, points:i%%2===0?o.raw:0, prompt:'p', student_answer:'c'};}))"
            % (json.dumps(code), json.dumps(sid))))
        earned = sum(float(it["points"]) for i, (p_, it) in enumerate(
            [(p_, it2) for p_ in sh["pages"] for pr_ in p_["parts"] for it2 in pr_["items"]]) if i % 2 == 0)
        if abs(half["score"] - expect_score(earned, total)) > 2:      # 서술형을 정수로 맞추면서 1~2점 차이는 날 수 있다
            fail("%s %s 절반 정답 %s (기대 %s)" % (code, sid, half["score"], expect_score(earned, total)))
        if not half["full"]:
            fail("%s %s 두 쪽을 다 찍었는데 부분 채점으로 표시됨" % (code, sid))
    print("normalizeResult — 만점 100 · 전부 오답 0 · 절반 정답 반올림 확인 완료")

    # ---- 4-b. 다른 단원 시험지 차단 (클라이언트 이중 잠금) ---------------------------
    ctx.eval(
        "function normalizeRaw(raw, unit, stage) {\n"
        "  const e = {unit: unit, stage: stage, photo: 'x', photo2: 'x', at: 1};\n"
        "  return normalizeResult(raw, e, 'ai', 'test');\n"
        "}\n"
        "function allOk(unit, stage) {\n"
        "  const e = {unit: unit, stage: stage, photo: 'x', photo2: 'x'};\n"
        "  const plan = keyPlan(e);\n"
        "  return planItems(plan).map(o => ({no: o.no, page: o.page, part: o.part, ok: true, points: o.raw, max: o.raw, prompt: 'p'}));\n"
        "}\n"
    )

    def run_raw(unit, stage, raw):
        return json.loads(ctx.eval("JSON.stringify(normalizeRaw(%s,%s,%s))"
                                   % (json.dumps(raw), json.dumps(unit), json.dumps(stage))))

    base_items = json.loads(ctx.eval("JSON.stringify(allOk('e34-num','concept'))"))
    if len(base_items) < 10:
        fail("차단 검사 준비 실패 — 초4-01 개념 문항 %d개" % len(base_items))

    # ① 모델이 스스로 다른 시험지라 하고 100점을 준 경우
    worst = run_raw("e34-num", "concept", {"score": 100, "passed": True, "paper_mismatch": True,
                                           "paper_code": "중2-05", "paper_title": "이차함수",
                                           "items": base_items, "correct_count": len(base_items)})
    if not worst.get("wrongPaper") or worst["score"] != 0 or worst["passed"] or worst["items"]:
        fail("다른 단원(플래그) 차단 실패: %s" % {k: worst.get(k) for k in ("score", "passed", "wrongPaper", "items")})
    if "다른 시험지" not in worst.get("summary", ""):
        fail("다른 단원 요약 문구 없음: %s" % worst.get("summary"))

    # ② 모델이 paper_mismatch=false 라고 거짓말하고 다른 단원 코드를 준 경우 — 코드로 잡아낸다
    lie = run_raw("e34-num", "app", {"score": 100, "passed": True, "paper_mismatch": False,
                                      "paper_code": "m2-sys", "paper_title": "연립일차방정식",
                                      "items": json.loads(ctx.eval("JSON.stringify(allOk('e34-num','app'))"))})
    if not lie.get("wrongPaper") or lie["score"] != 0 or lie["passed"]:
        fail("다른 단원(코드 불일치) 차단 실패: %s" % {k: lie.get(k) for k in ("score", "passed", "wrongPaper")})
    if lie.get("wrongInfo", {}).get("why") != "code":
        fail("코드 불일치 사유가 code 가 아님: %s" % lie.get("wrongInfo", {}).get("why"))

    # ③ 같은 단원의 다른 단계 시험지
    other_stage = run_raw("e34-num", "concept", {"score": 100, "paper_mismatch": False,
                                                  "paper_code": "e34-num", "paper_stage": "계산력",
                                                  "items": base_items})
    if not other_stage.get("wrongPaper") or other_stage["score"] != 0:
        fail("다른 단계 차단 실패: %s" % {k: other_stage.get(k) for k in ("score", "passed", "wrongPaper")})

    # ④ 정상 — 인쇄 코드(e34-num) 일치
    good = run_raw("e34-num", "concept", {"score": 100, "passed": True, "paper_mismatch": False,
                                           "paper_code": "e34-num", "paper_stage": "개념",
                                           "items": base_items, "correct_count": len(base_items)})
    if good.get("wrongPaper") or good["score"] != 100 or not good["passed"] or len(good["items"]) != len(base_items):
        fail("정상 시험지가 차단됨(코드): %s" % {k: good.get(k) for k in ("score", "passed", "wrongPaper", "items")})

    # ⑤ 정상 — 태그(초4-01)·대괄호·공백·소문자 표기 흔들림
    for code in ("[초4-01]", "초4-01", " e34-num ", "E34-NUM", "e34-num-01", "초4-01 네 자리 수"):
        r = run_raw("e34-num", "concept", {"score": 100, "paper_code": code, "items": base_items})
        if r.get("wrongPaper"):
            fail("정상 표기 '%s'가 다른 시험지로 오대됨" % code)

    # ⑥ 코드를 못 읽었어도 단원 코드 모양이 아니면 통과 (정상 채점 흐름을 막지 않는다)
    nocode = run_raw("e34-num", "concept", {"score": 100, "paper_code": "", "items": base_items})
    if nocode.get("wrongPaper") or nocode["score"] != 100:
        fail("코드 미인식 정상 시험지가 차단됨")
    junk = run_raw("e34-num", "concept", {"score": 100, "paper_code": "NO.04", "items": base_items})
    if junk.get("wrongPaper"):
        fail("코드 아닌 값(NO.04)을 다른 시험지로 오대됨")

    # ⑦ 정답표가 없는 단원 — 모델 플래그만으로 0점
    nokey = run_raw("h1-poly", "concept", {"score": 100, "passed": True, "paper_mismatch": True, "items": []})
    if not nokey.get("wrongPaper") or nokey["score"] != 0:
        fail("정답표 없는 단원 플래그 차단 실패")
    nokey_ok = run_raw("h1-poly", "concept", {"score": 90, "paper_mismatch": False, "items": []})
    if nokey_ok.get("wrongPaper") or nokey_ok["score"] != 90:
        fail("정답표 없는 단원 정상 채점이 차단됨")
    print("다른 단원 시험지 차단 — 플래그·코드·단계·정상 6종 확인 완료")

    # ---- 5. 1,000명 기준 상위 % (BENCHMARK_1000 + 같은 단원·단계 실제 기록) -----------
    counts = json.loads(ctx.eval("JSON.stringify(BENCHMARK_1000.counts)"))
    if len(counts) != 101:
        fail("BENCHMARK_1000.counts 길이 %d (기대 101)" % len(counts))
    if sum(counts) != 1000:
        fail("BENCHMARK_1000 합계 %d (기대 1,000명)" % sum(counts))
    mean = sum(i * c for i, c in enumerate(counts)) / 1000.0
    sd = (sum(c * (i - mean) ** 2 for i, c in enumerate(counts)) / 1000.0) ** 0.5
    if abs(mean - 58.3) > 0.5:
        fail("내장 분포 평균 %.2f (기대 58.3)" % mean)
    if abs(sd - 16.2) > 0.5:
        fail("내장 분포 표준편차 %.2f (기대 16.2)" % sd)

    def bench(score, unit="e56-mixed", stage="calc"):
        return json.loads(ctx.eval("JSON.stringify(benchOf(%s,%s,%s))"
                                   % (json.dumps(score), json.dumps(unit), json.dumps(stage))))

    ctx.eval("setRecs([])")
    b80 = bench(80)
    b90 = bench(90)
    b58 = bench(58)
    if b80["total"] != 1000 or b80["real"] != 0:
        fail("기록 0건일 때 기준 인원 %s" % b80)
    if not (8.0 <= b80["pct"] <= 10.0):
        fail("80점 상위 %% %.1f (기대 8~10%%)" % b80["pct"])
    if not (1.8 <= b90["pct"] <= 3.0):
        fail("90점 상위 %% %.1f (기대 2~3%%)" % b90["pct"])
    if not (45.0 <= b58["pct"] <= 55.0):
        fail("58점 상위 %% %.1f (기대 45~55%%)" % b58["pct"])

    # 같은 단원·같은 단계 기록만 합산된다
    ctx.eval("setRecs(["
             "{id:'a',unit:'e56-mixed',stage:'calc',score:95,demo:false},"
             "{id:'b',unit:'e56-mixed',stage:'calc',score:85,demo:false},"
             "{id:'c',unit:'e56-mixed',stage:'calc',score:40,demo:false},"
             "{id:'d',unit:'e56-mixed',stage:'concept',score:99,demo:false},"
             "{id:'e',unit:'e56-div',stage:'calc',score:99,demo:false},"
             "{id:'f',unit:'e56-mixed',stage:'calc',score:100,demo:true}])")
    b80b = bench(80)
    if b80b["real"] != 3:
        fail("같은 단원·단계 기록 3건만 세야 하는데 %s건" % b80b["real"])
    if b80b["total"] != 1003:
        fail("기준 인원 %s (기대 1,003)" % b80b["total"])
    if b80b["rank"] != b80["rank"] + 2:
        fail("80점 등수 %s (기록 2건이 위이므로 %s 이어야 함)" % (b80b["rank"], b80["rank"] + 2))
    if b80b["pct"] <= b80["pct"]:
        fail("나보다 높은 기록 2건이 쌓였는데 상위 %%가 나아짐: %.2f → %.2f" % (b80["pct"], b80b["pct"]))

    # 다른 단원·다른 단계 기록만 있으면 기준은 1,000명 그대로
    ctx.eval("setRecs([{id:'x',unit:'e56-div',stage:'calc',score:99,demo:false},"
             "{id:'y',unit:'e56-mixed',stage:'app',score:99,demo:false}])")
    other = bench(80)
    if other["real"] != 0 or other["total"] != 1000:
        fail("다른 단원·단계 기록이 섞임: %s" % other)

    # 동점은 '위 등수'로 센다 — 100점은 1등
    ctx.eval("setRecs([])")
    top = bench(100, "e56-mixed", "app")
    if top["rank"] != 1 or abs(top["pct"] - 0.1) > 1e-9:
        fail("100점 등수/상위 %% %s" % top)

    # 표시 문구 — 단원·단계가 보이고, 누적 건수가 붙는다
    line0 = ctx.eval("benchLineOf(80,'e56-mixed','calc')")
    if "[초5-01 · ② 연산]" not in line0 or "기준 1,000명 중" not in line0 or "상위 " not in line0:
        fail("표시 문구(기록 0건) 이상: %s" % line0)
    ctx.eval("setRecs([{id:'a',unit:'e56-mixed',stage:'calc',score:95,demo:false}])")
    line1 = ctx.eval("benchLineOf(80,'e56-mixed','calc')")
    if "기준 1,000명 + 누적 1건 중" not in line1 or "/ 1,001명" not in line1:
        fail("표시 문구(누적 1건) 이상: %s" % line1)
    print("BENCHMARK_1000 — 평균 %.1f·표준편차 %.1f·합계 1,000명 / 80점 상위 %.1f%% · 90점 상위 %.1f%%"
          % (mean, sd, b80["pct"], b90["pct"]))
    print("실제 기록 — 같은 단원·같은 단계만 합산(1,000+N) · 표시 %s" % line1[:70])

    if failures:
        print("\n실패 %d건" % len(failures))
        for f in failures[:40]:
            print("  ✗", f)
        return 1
    print("\n모든 검사 통과")
    return 0


if __name__ == "__main__":
    sys.exit(main())
