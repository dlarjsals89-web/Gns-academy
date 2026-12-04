# -*- coding: utf-8 -*-
"""exam-zone.html 통합 공식 정답표 JSON 검수 (초4~중3 64단원 165시험 3,077문항).

확인 항목
  1  JSON 유효 · meta 숫자 일치 — 64단원 / 165시험 / 3,077문항
       초4 11·28·529 / 초5 13·34·606 / 초6 8·21·378
       중1 12·32·644 / 중2 13·32·575 / 중3 7·18·345
  2  단원 코드·이름·noCalc(2단계)·학년이 exam-zone.html 의 __GNS_UNITS__ 와 정확히 일치
  3  단계 구성 — 3단계=개념·연산·활용, 2단계=개념·활용, 순서 고정
  4  쪽 구성 — 시험마다 A4 양면 1장(2쪽)
       개념 1쪽 빈칸 / 2쪽 백지·서술·논술 (구역 A·B·C, 번호는 인쇄된 그대로)
       연산 1·2쪽에 반씩(46문항 → 23/23, 40문항 → 20/20)
       활용 1·2쪽에 반씩(9문항 → 5/4, 8문항 → 4/4)
  5  문항 번호 — 쪽 안에서 1부터(개념 2쪽 서술형은 인쇄대로 1부터 다시) 중복·건너뜀 없음,
     연산·활용은 두 쪽을 이어 1..n 연속
  6  정답·발문 누락 0건, 배점 > 0
  7  서술형 — 모범답안·채점기준이 있고 루브릭 배점 합 = 문항 배점
  8  같은 단계 안에서 발문 중복 없음
  9  정본(gns_exams/{elementary,middle}/{e4..m3}/answer_keys.json)이 있으면 문항 단위로 대조
 10  초등 32단원이 data/elementary-answer-keys.json 과 문항 단위로 같은지 (100% 유지)
 11  생성기 재실행 결과와 동일(--build 일 때)

사용법
    python3 tools/answer-keys/verify_answer_keys.py            # 검사만
    python3 tools/answer-keys/verify_answer_keys.py --build    # 생성기 재실행 결과까지 비교
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
JSON_PATH = os.path.join(REPO, "data", "answer-keys.json")
ELEMENTARY_PATH = os.path.join(REPO, "data", "elementary-answer-keys.json")
HTML_PATH = os.path.join(REPO, "exam-zone.html")
EXAMS = os.environ.get("GNS_EXAMS") or os.path.abspath(os.path.join(REPO, "..", "gns_exams"))

# (학년, 정본 폴더)  — 사이트 단원 순서와 같다
GRADES = [("e4", "elementary"), ("e5", "elementary"), ("e6", "elementary"),
          ("m1", "middle"), ("m2", "middle"), ("m3", "middle")]

EXPECT_UNITS = {"e4": 11, "e5": 13, "e6": 8, "m1": 12, "m2": 13, "m3": 7, "total": 64}
EXPECT_EXAMS = {"e4": 28, "e5": 34, "e6": 21, "m1": 32, "m2": 32, "m3": 18, "total": 165}
EXPECT_ITEMS = {"e4": 529, "e5": 606, "e6": 378, "m1": 644, "m2": 575, "m3": 345, "total": 3077}

STAGE_ORDER = ["concept", "calc", "app"]        # exam-zone.html 의 단계 키
KIND_OF_PART = {"blank", "essay", "arith", "app"}
CALC_46 = {"e4", "m1", "m2", "m3"}              # 연산 46문항(나머지 40문항)

errors = []
warns = []


def err(msg):
    errors.append(msg)


def warn(msg):
    warns.append(msg)


def site_stage_order():
    """exam-zone.html 이 쓰는 단계 키 순서를 페이지에서 직접 읽는다 (concept·calc·app)."""
    html = open(HTML_PATH, encoding="utf-8").read()
    m = re.search(r"const STATION_STAGE\s*=\s*\{([^}]*)\}", html)
    if not m:
        raise SystemExit("exam-zone.html 에서 STATION_STAGE 를 찾지 못했습니다")
    pairs = re.findall(r"(\d+)\s*:\s*\"([a-z]+)\"", m.group(1))
    order = [v for k, v in sorted(pairs, key=lambda x: int(x[0]))]
    if not order:
        raise SystemExit("STATION_STAGE 에서 단계 키를 읽지 못했습니다")
    return order


def site_units():
    """exam-zone.html 의 단원 목록을 읽는다."""
    html = open(HTML_PATH, encoding="utf-8").read()
    m = re.search(r"window\.__GNS_UNITS__\s*=\s*(\[.*?\]);</script>", html, re.S)
    if not m:
        raise SystemExit("exam-zone.html 에서 __GNS_UNITS__ 를 찾지 못했습니다")
    return json.loads(m.group(1))


def items_of(stage):
    return [(p, it) for pg in stage.get("pages") or [] for p in pg.get("parts") or [] for it in p.get("items") or []]


def check_pages(code, sid, stage):
    tag = "[%s %s]" % (code, sid)
    pages = stage.get("pages") or []
    if len(pages) != 2:
        err("%s 쪽이 2개가 아님(%d) — 시험 하나는 A4 양면 1장" % (tag, len(pages)))
    total = 0
    for pi, pg in enumerate(pages, 1):
        if not pg.get("label"):
            err("%s %d쪽 label 없음" % (tag, pi))
        parts = pg.get("parts") or []
        if not parts:
            err("%s %d쪽 parts 없음" % (tag, pi))
        for p in parts:
            if p.get("kind") not in KIND_OF_PART:
                err("%s %d쪽 PART %s kind 이상(%r)" % (tag, pi, p.get("id"), p.get("kind")))
            if not (p.get("items") or []):
                err("%s %d쪽 PART %s 문항 없음" % (tag, pi, p.get("id")))
            if "id" not in p or "name" not in p:
                err("%s %d쪽 PART id/name 누락" % (tag, pi, p.get("id")))
            total += len(p.get("items") or [])
    return total


def check_concept(code, stage, grade):
    tag = "[%s concept]" % code
    pages = stage["pages"]
    p1 = [p for p in pages[0]["parts"]]
    p2 = [p for p in (pages[1]["parts"] if len(pages) > 1 else [])]
    if any(p["kind"] != "blank" for p in p1):
        err("%s 1쪽에 빈칸이 아닌 구역이 있음: %s" % (tag, [(p["id"], p["kind"]) for p in p1]))
    if any(p["kind"] != "essay" for p in p2):
        err("%s 2쪽에 서술형이 아닌 구역이 있음: %s" % (tag, [(p["id"], p["kind"]) for p in p2]))
    if not p2:
        err("%s 2쪽(백지·서술·논술)이 없음" % tag)
    n1 = sum(len(p["items"]) for p in p1)
    if n1 not in (10, 11, 12):
        err("%s 1쪽 빈칸 문항 %d (기대 10~12)" % (tag, n1))
    if grade in ("m1", "m2", "m3") and p2:
        if len(p2) != 1 or p2[0]["id"] != "B" or p2[0]["name"] != "백지·서술형·논술":
            err("%s 중등 개념 2쪽은 PART B 백지·서술형·논술 하나여야 함: %s"
                % (tag, [(p["id"], p["name"]) for p in p2]))
        if [len(p["items"]) for p in p2] != [3]:
            err("%s 중등 개념 2쪽 서술형 3문항이 아님: %s" % (tag, [len(p["items"]) for p in p2]))
    nos = [it["no"] for p in p2 for it in p["items"]]
    if nos and nos != sorted(nos):
        err("%s 2쪽 번호가 커지는 순서가 아님: %s" % (tag, nos))
    if len(p2) > 1:
        ids = [p["id"] for p in p2]
        if ids != sorted(ids):
            err("%s 2쪽 구역 순서 이상: %s" % (tag, ids))


def check_arith(code, sid, stage, grade, unit):
    tag = "[%s %s]" % (code, sid)
    pages = stage["pages"]
    for p in (pr for pg in pages for pr in pg["parts"]):
        if p["kind"] != "arith":
            err("%s 연산 구역 kind=%s" % (tag, p["kind"]))
    nos = [it["no"] for p in (pr for pg in pages for pr in pg["parts"]) for it in p["items"]]
    if nos != list(range(1, len(nos) + 1)):
        err("%s 번호가 1..%d 연속이 아님: %s" % (tag, len(nos), nos[:8]))
    want = 46 if grade in CALC_46 else 40
    if len(nos) != want:
        err("%s 연산 문항 %d (기대 %d)" % (tag, len(nos), want))
    first = len(pages[0]["parts"][0]["items"]) if pages and pages[0]["parts"] else 0
    want_first = (want + 1) // 2
    if first != want_first:
        err("%s 1쪽 연산 문항 %d (기대 %d)" % (tag, first, want_first))
    for it in (it for p in (pr for pg in pages for pr in pg["parts"]) for it in p["items"]):
        if not str(it.get("label", "")).strip():
            err("%s %s번 인쇄된 식(label) 없음" % (tag, it.get("no")))


def check_apply(code, stage, grade):
    tag = "[%s apply]" % code
    pages = stage["pages"]
    for p in (pr for pg in pages for pr in pg["parts"]):
        if p["kind"] != "app":
            err("%s 활용 구역 kind=%s" % (tag, p["kind"]))
    nos = [it["no"] for p in (pr for pg in pages for pr in pg["parts"]) for it in p["items"]]
    if nos != list(range(1, len(nos) + 1)):
        err("%s 번호가 1..%d 연속이 아님: %s" % (tag, len(nos), nos[:8]))
    if not (7 <= len(nos) <= 10):
        err("%s 활용 문항 %d (기대 7~10)" % (tag, len(nos)))
    first = len(pages[0]["parts"][0]["items"]) if pages and pages[0]["parts"] else 0
    if first != (len(nos) + 1) // 2:
        err("%s 1쪽 활용 문항 %d (기대 %d)" % (tag, first, (len(nos) + 1) // 2))
    if grade in ("m1", "m2", "m3"):
        ids = [pr["id"] for pg in pages for pr in pg["parts"]]
        if ids != ["A"] * len(ids):
            err("%s 중등 활용은 두 쪽 모두 PART A: %s" % (tag, ids))


def check_unit(code, u, site):
    tag = "[%s]" % code
    if u["code"] != code:
        err("%s code 필드 불일치" % tag)
    if site:
        if site["name"] != u["title"]:
            err("%s 이름 불일치: 정답표 '%s' vs 사이트 '%s'" % (tag, u["title"], site["name"]))
        if bool(site.get("noCalc")) != bool(u["noCalc"]):
            err("%s noCalc 불일치: 정답표 %s vs 사이트 %s" % (tag, u["noCalc"], site.get("noCalc")))
        if site.get("tierLabel") != u["gradeLabel"]:
            err("%s 학년 불일치: %s vs %s" % (tag, u["gradeLabel"], site.get("tierLabel")))
        if int(u["stage"]) != (2 if site.get("noCalc") else 3):
            err("%s stage %s ≠ noCalc=%s" % (tag, u["stage"], site.get("noCalc")))
    else:
        err("%s exam-zone 단원 목록에 없음" % tag)

    stages = u.get("stages") or {}
    order = site_stage_order()                      # 페이지가 쓰는 키: concept · calc · app
    want = [x for x in order if not (u["noCalc"] and x == "calc")]
    if list(stages) != want:
        err("%s 단계 구성 %s (기대 %s)" % (tag, list(stages), want))

    seen = {}
    for sid, stage in stages.items():
        check_pages(code, sid, stage)
        if sid == "concept":
            check_concept(code, stage, u["grade"])
        elif sid == "calc":
            check_arith(code, sid, stage, u["grade"], u)
        elif sid == "app":
            check_apply(code, stage, u["grade"])
        else:
            err("%s 알 수 없는 단계 키 %s" % (tag, sid))

        pts = sum(float(it.get("points") or 0) for _, it in items_of(stage))
        if stage.get("points") is not None and abs(float(stage["points"]) - pts) > 1e-6:
            err("%s %s 배점 합계 %s ≠ 문항 합 %.2f" % (tag, sid, stage["points"], pts))

        for p, it in items_of(stage):
            key = "%s %s/%s" % (sid, p.get("id") or "-", it.get("no"))
            if not (float(it.get("points") or 0) > 0):
                err("%s %s 배점 0 이하" % (tag, key))
            if p["kind"] == "essay":
                if not str(it.get("model", "")).strip():
                    err("%s %s 모범답안 없음" % (tag, key))
                rub = it.get("rubric") or []
                if not rub:
                    err("%s %s 채점기준 없음" % (tag, key))
                else:
                    s = sum(float(r.get("points") or 0) for r in rub)
                    if abs(s - float(it["points"])) > 1e-6:
                        err("%s %s 루브릭 합 %.2f ≠ 배점 %.2f" % (tag, key, s, float(it["points"])))
                if not str(it.get("prompt", "")).strip():
                    err("%s %s 발문 없음" % (tag, key))
            else:
                if not str(it.get("answer", "")).strip():
                    err("%s %s 정답 없음" % (tag, key))
                if not str(it.get("prompt") or it.get("label") or "").strip():
                    err("%s %s 발문 없음" % (tag, key))
            pr = str(it.get("prompt") or it.get("label") or "").strip()
            # 중등은 "오른쪽 그림에서 …" 처럼 발문이 같고 그림만 다른 문항이 실제 시험지에 있다 —
            # 발문 중복 검사는 글자만으로 구분되는 초등에만 한다.
            if pr and p["kind"] in ("blank", "essay", "app") and u["grade"] not in ("m1", "m2", "m3") and pr in seen:
                err("%s 발문 중복: %s / %s" % (tag, seen[pr], key))
            if pr:
                seen.setdefault(pr, key)
    return sum(len(items_of(s)) for s in stages.values())


def check_against_canonical(units):
    """정본(gns_exams)이 있으면 문항 단위로 대조한다."""
    if not os.path.isdir(EXAMS):
        warn("정본 폴더가 없어 대조를 건너뜁니다: %s" % EXAMS)
        return
    for grade, root in GRADES:
        path = os.path.join(EXAMS, root, grade, "answer_keys.json")
        if not os.path.exists(path):
            warn("%s 정본이 없어 대조를 건너뜁니다" % grade)
            continue
        canon = json.load(open(path, encoding="utf-8"))
        for code, cu in (canon.get("units") or {}).items():
            u = units.get(code)
            if not u:
                err("[정본] %s 가 정답표에 없음" % code)
                continue
            if str(cu.get("title")).strip() != u["title"]:
                err("[정본] %s 이름 '%s' ≠ '%s'" % (code, cu.get("title"), u["title"]))
            c_stages = cu.get("stages") or {}
            # 정본은 apply, 사이트 JSON 은 app — 이름만 다르고 같은 단계다
            c_ids = {"app" if k == "apply" else k for k in c_stages}
            if set(c_ids) != set(u.get("stages") or {}):
                err("[정본] %s 단계 %s ≠ %s" % (code, sorted(c_stages), sorted(u.get("stages") or {})))
                continue
            for src_sid, csh in c_stages.items():
                sid = "app" if src_sid == "apply" else src_sid
                cq = {int(q["no"]): q for q in csh.get("questions") or []}
                ours = {}
                for p, it in items_of(u["stages"][sid]):
                    ours[int(it["no"])] = it
                if len(cq) != len(ours):
                    err("[정본] %s %s 문항 수 %d ≠ %d" % (code, sid, len(cq), len(ours)))
                for no, q in cq.items():
                    it = ours.get(no)
                    if it is None:
                        err("[정본] %s %s %d번이 정답표에 없음" % (code, sid, no))
                        continue
                    ans = str(q.get("answer", "")).strip()
                    theirs = str(it.get("answer", "")).strip()
                    if str(q.get("type")) in ("essay", "서술형", "논술", "백지 정리"):
                        model = str(it.get("model", "")).strip()
                        if not model:
                            err("[정본] %s %s %d번 모범답안 없음" % (code, sid, no))
                        cmodel = str(q.get("model") or "").strip()
                        cans = ans
                        if not cmodel and "모범답안 참조" not in cans:
                            cmodel = cans          # 초4·초5·중등 정본은 answer 에 모범답안을 담는다
                        if cmodel and model and cmodel != model:
                            err("[정본] %s %s %d번 모범답안이 정본과 다름" % (code, sid, no))
                        rub = q.get("rubric") or []
                        for want, got in zip(rub, it.get("rubric") or []):
                            if str(want.get("text", "")).strip() != str(got.get("text", "")).strip():
                                err("[정본] %s %s %d번 채점기준이 정본과 다름" % (code, sid, no))
                                break
                    elif ans != theirs:
                        err("[정본] %s %s %d번 정답 '%s' ≠ '%s'" % (code, sid, no, theirs, ans))
                    if abs(float(q.get("points") or 0) - float(it.get("points") or 0)) > 1e-6:
                        err("[정본] %s %s %d번 배점 %s ≠ %s" % (code, sid, no, it.get("points"), q.get("points")))


def check_elementary_preserved(units):
    """초등 32단원이 기존 elementary-answer-keys.json 과 같은지(100% 유지)."""
    if not os.path.exists(ELEMENTARY_PATH):
        warn("초등 기존 파일이 없어 유지 대조를 건너뜁니다")
        return
    old = json.load(open(ELEMENTARY_PATH, encoding="utf-8")).get("units") or {}
    if len(old) != EXPECT_UNITS["total"] - 32:
        err("초등 기존 파일 단원 수 %d (기대 32)" % len(old))
    for code, ou in old.items():
        u = units.get(code)
        if not u:
            err("[초등유지] %s 가 통합 정답표에 없음" % code)
            continue
        if json.dumps(ou, ensure_ascii=False, sort_keys=True) != json.dumps(u, ensure_ascii=False, sort_keys=True):
            err("[초등유지] %s 문항이 기존 정답표와 다름" % code)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true", help="생성기를 다시 돌려 결과가 같은지도 확인")
    args = ap.parse_args()

    if not os.path.exists(JSON_PATH):
        raise SystemExit("정답표 파일이 없습니다: %s" % JSON_PATH)
    try:
        doc = json.load(open(JSON_PATH, encoding="utf-8"))
    except Exception as e:
        raise SystemExit("JSON 해석 실패: %s" % e)

    meta = doc.get("meta") or {}
    units = doc.get("units") or {}
    tiers = set(EXPECT_UNITS) - {"total"}
    sites = {u["id"]: u for u in site_units() if u.get("tier") in tiers}

    if len(units) != EXPECT_UNITS["total"]:
        err("단원 수 %d ≠ %d" % (len(units), EXPECT_UNITS["total"]))
    if meta.get("unitCount") != len(units):
        err("meta.unitCount %s ≠ %d" % (meta.get("unitCount"), len(units)))

    cnt, exams, items = {}, {}, {}
    for u in units.values():
        g = u["grade"]
        cnt[g] = cnt.get(g, 0) + 1
        exams[g] = exams.get(g, 0) + len(u.get("stages") or {})
        items[g] = items.get(g, 0) + sum(len(items_of(s)) for s in (u.get("stages") or {}).values())
    for g, _root in GRADES:
        if cnt.get(g) != EXPECT_UNITS[g]:
            err("%s 단원 수 %s ≠ %d" % (g, cnt.get(g), EXPECT_UNITS[g]))
        if (meta.get("counts") or {}).get(g) != EXPECT_UNITS[g]:
            err("meta.counts[%s] %s ≠ %d" % (g, (meta.get("counts") or {}).get(g), EXPECT_UNITS[g]))
        if exams.get(g) != EXPECT_EXAMS[g]:
            err("%s 시험 수 %s ≠ %d" % (g, exams.get(g), EXPECT_EXAMS[g]))
        if (meta.get("exams") or {}).get(g) != EXPECT_EXAMS[g]:
            err("meta.exams[%s] %s ≠ %d" % (g, (meta.get("exams") or {}).get(g), EXPECT_EXAMS[g]))
        if items.get(g) != EXPECT_ITEMS[g]:
            err("%s 문항 수 %s ≠ %d" % (g, items.get(g), EXPECT_ITEMS[g]))
        if (meta.get("items") or {}).get(g) != EXPECT_ITEMS[g]:
            err("meta.items[%s] %s ≠ %d" % (g, (meta.get("items") or {}).get(g), EXPECT_ITEMS[g]))

    total_items = sum(items.values())
    total_exams = sum(exams.values())
    if total_items != EXPECT_ITEMS["total"]:
        err("전체 문항 %d ≠ %d" % (total_items, EXPECT_ITEMS["total"]))
    if total_exams != EXPECT_EXAMS["total"]:
        err("전체 시험 %d ≠ %d" % (total_exams, EXPECT_EXAMS["total"]))
    if meta.get("itemCount") != total_items:
        err("meta.itemCount %s ≠ 실제 %d" % (meta.get("itemCount"), total_items))
    if meta.get("examCount") != total_exams:
        err("meta.examCount %s ≠ 실제 %d" % (meta.get("examCount"), total_exams))

    missing = sorted(set(sites) - set(units))
    extra = sorted(set(units) - set(sites))
    if missing:
        err("사이트에 있는데 정답표가 없는 단원(초4~중3): %s" % missing)
    if extra:
        err("정답표에만 있는 단원: %s" % extra)

    order = meta.get("order") or []
    if sorted(order) != sorted(units):
        err("meta.order 가 단원 목록과 다름")
    for code in order:
        if code in units:
            check_unit(code, units[code], sites.get(code))

    check_against_canonical(units)
    check_elementary_preserved(units)

    if args.build:
        before = open(JSON_PATH, encoding="utf-8").read()
        p = subprocess.run([sys.executable, os.path.join(HERE, "build_answer_keys.py")],
                           capture_output=True, text=True)
        after = open(JSON_PATH, encoding="utf-8").read()
        if p.returncode != 0:
            err("생성기 실행 실패: %s" % (p.stderr.strip()[-400:] or p.stdout.strip()[-400:]))
        else:
            b = json.loads(before)
            a = json.loads(after)
            b.get("meta", {}).pop("generatedAt", None)
            a.get("meta", {}).pop("generatedAt", None)
            if json.dumps(b, ensure_ascii=False, sort_keys=True) != json.dumps(a, ensure_ascii=False, sort_keys=True):
                err("생성기 재실행 결과가 기존 JSON 과 다름")
            with open(JSON_PATH, "w", encoding="utf-8") as f:
                f.write(before)   # generatedAt 만 갱신된 파일을 원래대로 되돌린다

    print("단원 %d (%s) · 시험 %d (%s) · 문항 %d (%s)"
          % (len(units), cnt, total_exams, exams, total_items, items))
    for w in warns:
        print("  ⚠", w)
    if errors:
        print("\n실패 %d건" % len(errors))
        for e in errors[:40]:
            print("  ✗", e)
        return 1
    print("모든 검사 통과 — 누락 0건 · 빈 정답 0건 · 초등 32단원 유지 (%s)" % JSON_PATH)
    return 0


if __name__ == "__main__":
    sys.exit(main())
