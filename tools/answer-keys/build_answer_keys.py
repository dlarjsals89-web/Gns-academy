# -*- coding: utf-8 -*-
"""초4~중3 64단원 통합 정답표 → exam-zone 연동 JSON 생성기.

정본(단일 출처)
    gns_exams/elementary/e4/answer_keys.json   초4 11단원 · 28시험 · 529문항
    gns_exams/elementary/e5/answer_keys.json   초5 13단원 · 34시험 · 606문항
    gns_exams/elementary/e6/answer_keys.json   초6  8단원 · 21시험 · 378문항
    gns_exams/middle/m1/answer_keys.json       중1 12단원 · 32시험 · 644문항
    gns_exams/middle/m2/answer_keys.json       중2 13단원 · 32시험 · 575문항
    gns_exams/middle/m3/answer_keys.json       중3  7단원 · 18시험 · 345문항
    → 64단원 · 165시험 · 3,077문항

이 스크립트는 여섯 정본을 **그대로 읽어** 사이트가 읽는 `data/answer-keys.json` 으로
옮기기만 한다. 문항을 새로 만들거나 정답을 추론하지 않는다. 초등 변환은
`build_elementary_answer_keys.py` 의 함수를 그대로 쓰므로 초등 32단원 결과는
`data/elementary-answer-keys.json` 과 문항 단위로 같다(생성할 때 직접 대조한다).

## 시험지 1장 = A4 양면 2쪽 (초·중 공통)
`exam-zone.html` 의 `keySheets()` 는 단원 → 단계(concept·calc·app) → 쪽(page1·page2)
→ 구역(parts: A/B/C) → 문항 구조를 읽는다. 정본에는 쪽 정보가 없으므로, 생성기 코드와
인쇄된 PDF 꼬리말로 확인한 분배 규칙을 아래에 고정한다.

  ① 개념  1쪽 빈칸(초4~중3 10~12문항) / 2쪽 PART B 서술형·논술(3문항, 번호 다시 시작)
           (초5는 2쪽이 PART A 백지정리 11 · B 서술형 12–13 · C 논술 14)
  ② 연산  46문항(초5·초6 40문항) — 1쪽 1–23(초5·초6 1–20) / 2쪽 24–46(21–40)
  ③ 활용  8~10문항을 반으로 나눠 1쪽 1–5 / 2쪽 6–9 (초5·초6 은 1–4 / 5–8)
           중등은 두 쪽 모두 PART A 로 인쇄된다.

사용법
    python3 tools/answer-keys/build_answer_keys.py            # 생성
    python3 tools/answer-keys/build_answer_keys.py --check    # 기존 JSON 과 비교
    GNS_EXAMS=/경로/gns_exams python3 tools/answer-keys/build_answer_keys.py
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import build_elementary_answer_keys as E  # noqa: E402  (같은 폴더의 초등 빌더를 그대로 쓴다)

REPO = E.REPO
EXAMS = os.environ.get("GNS_EXAMS") or os.path.abspath(os.path.join(REPO, "..", "gns_exams"))
OUT = os.path.join(REPO, "data", "answer-keys.json")

# (학년 코드, 학년 표시, 정본 폴더)  — 사이트 단원 순서(초4 → 중3)와 같다
GRADES = [
    ("e4", "초4", "elementary"),
    ("e5", "초5", "elementary"),
    ("e6", "초6", "elementary"),
    ("m1", "중1", "middle"),
    ("m2", "중2", "middle"),
    ("m3", "중3", "middle"),
]
MIDDLE = ("m1", "m2", "m3")

# 시험(단계) 하나가 몇 쪽짜리인지 — 모든 학년 공통 A4 양면 1장
EXAM_PAGES = E.EXAM_PAGES


def norm_concept_middle(grade, sh):
    """① 개념 — 1쪽 빈칸 / 2쪽 PART B 백지·서술형·논술 (중등 인쇄 그대로)."""
    qs = sorted(sh["questions"], key=lambda q: int(q["no"]))
    blanks = [q for q in qs if E.kind_of(q) == "blank"]
    essays = [q for q in qs if E.kind_of(q) == "essay"]
    other = [q for q in qs if E.kind_of(q) not in ("blank", "essay")]
    if other:
        raise SystemExit("개념 단계에 빈칸·서술이 아닌 문항: %s" % [q["no"] for q in other])
    if not blanks:
        raise SystemExit("개념 단계에 빈칸 문항이 없습니다: %s" % sh.get("code"))

    p1 = E.page("1쪽 · 개념 빈칸 %d문항" % len(blanks),
                [E.part("A", "개념 빈칸", "blank", [E.item_of(q, "blank") for q in blanks])])
    if not essays:
        return [p1]
    p2 = E.page("2쪽 · 백지·서술형·논술",
                [E.part("B", "백지·서술형·논술", "essay", [E.item_of(q, "essay") for q in essays])])
    return [p1, p2]


def norm_apply_middle(grade, sh):
    """③ 활용(2단계 단원은 ② 활용) — 1·2쪽 연속, 두 쪽 모두 PART A 로 인쇄된다."""
    qs = sorted(sh["questions"], key=lambda q: int(q["no"]))
    items = [E.item_of(q, E.kind_of(q)) for q in qs]
    first = (len(items) + 1) // 2
    a, b = E.chunks(items, first)
    label = sh.get("label") or "③ 활용"
    minutes = sh.get("minutes")
    pages = []
    for i, chunk in enumerate([a, b], 1):
        if not chunk:
            continue
        rng = "%d–%d번" % (chunk[0]["no"], chunk[-1]["no"])
        pages.append(E.page("%d쪽 · %s %s" % (i, label, rng),
                            [E.part("A", "활용", "app", chunk)],
                            minutes=minutes if i == 1 else None))
    return pages


MIDDLE_NORMS = {
    "concept": norm_concept_middle,
    "calc": E.norm_calc,          # 46문항 → 1–23 / 24–46 (반씩)
    "app": norm_apply_middle,
}


def build():
    units, order = {}, []
    counts, exams, items = {}, {}, {}
    for grade, label, root in GRADES:
        path = os.path.join(EXAMS, root, grade, "answer_keys.json")
        if not os.path.exists(path):
            raise SystemExit("정본 정답표를 찾지 못했습니다: %s" % path)
        doc = E.load(path)
        src_units = doc.get("units") or {}
        meta = doc.get("meta") or {}
        want = meta.get("order") or list(src_units)
        if len(want) != len(src_units):
            raise SystemExit("%s 정본 meta.order 가 단원 수와 다릅니다" % grade)
        g_units = g_exams = g_items = 0
        for uid in want:
            u = src_units[uid]
            d = E.norm_unit(grade, label, u, meta, uid, norms=MIDDLE_NORMS if grade in MIDDLE else None)
            if d["code"] in units:
                raise SystemExit("단원 코드 중복: %s" % d["code"])
            units[d["code"]] = d
            order.append(d["code"])
            g_units += 1
            g_exams += len(d["stages"])
            for sh in d["stages"].values():
                g_items += sum(len(pr["items"]) for p in sh["pages"] for pr in p["parts"])
        if meta.get("unitCount") is not None and int(meta["unitCount"]) != g_units:
            raise SystemExit("%s 정본 단원 수 %s ≠ %d" % (grade, meta["unitCount"], g_units))
        if meta.get("examCount") is not None and int(meta["examCount"]) != g_exams:
            raise SystemExit("%s 정본 시험 수 %s ≠ %d" % (grade, meta["examCount"], g_exams))
        if meta.get("itemCount") is not None and int(meta["itemCount"]) != g_items:
            raise SystemExit("%s 정본 문항 수 %s ≠ %d" % (grade, meta["itemCount"], g_items))
        counts[grade] = g_units
        exams[grade] = g_exams
        items[grade] = g_items

    out = {
        "meta": {
            "title": "GNS 초4~중3 64단원 시험별 분리 정답표",
            "version": 3,
            "generatedAt": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
            "source": "gns_exams/{elementary,middle}/{e4,e5,e6,m1,m2,m3}/answer_keys.json",
            "unitCount": len(units),
            "examCount": sum(exams.values()),
            "itemCount": sum(items.values()),
            "counts": counts,
            "exams": exams,
            "items": items,
            "order": order,
            "examPages": EXAM_PAGES,
            "sideRule": "시험 하나가 A4 양면 1장(2쪽). 개념은 1쪽 빈칸·2쪽 백지·서술·논술, 연산과 활용은 1·2쪽이 이어지는 한 시험지다.",
            "howToGrade": "문제를 새로 풀지 말고 이 정답표·채점기준과 학생 손글씨를 1:1 대조한다.",
            "scoreRule": "획득 배점 ÷ 그 시험(찍힌 쪽)의 배점 합계 × 100을 반올림해 100점 만점으로 환산한다.",
        },
        "units": units,
    }
    return out


def check_elementary_same(doc):
    """초등 32단원이 기존 파일과 똑같은지 확인한다(100% 유지)."""
    path = os.path.join(REPO, "data", "elementary-answer-keys.json")
    if not os.path.exists(path):
        return "초등 기존 파일 없음 — 대조 건너뜀"
    old = E.load(path)
    old_units = {k: v for k, v in (old.get("units") or {}).items()
                 if v.get("grade") in ("e4", "e5", "e6")}
    new_units = {k: v for k, v in doc["units"].items() if k in old_units}
    if json.dumps(old_units, ensure_ascii=False, sort_keys=True) != json.dumps(new_units, ensure_ascii=False, sort_keys=True):
        diff = sorted(set(old_units) ^ set(new_units))
        for k in sorted(set(old_units) & set(new_units)):
            if json.dumps(old_units[k], ensure_ascii=False, sort_keys=True) != json.dumps(new_units[k], ensure_ascii=False, sort_keys=True):
                diff.append(k)
        raise SystemExit("초등 32단원이 기존 정답표와 달라졌습니다: %s" % diff[:8])
    return "초등 32단원 %d개 동일" % len(old_units)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="생성만 하고 기존 JSON 과 비교")
    args = ap.parse_args()
    doc = build()
    same = check_elementary_same(doc)
    text = json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=False)
    m = doc["meta"]
    summary = "단원 %d · 시험 %d · 문항 %d" % (m["unitCount"], m["examCount"], m["itemCount"])
    print(summary + " (%s · %s)" % (m["counts"], m["items"]))
    print(same)
    if args.check:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        ok = False
        if old.strip():
            try:
                a = json.loads(old)
                b = json.loads(text)
                a.get("meta", {}).pop("generatedAt", None)
                b.get("meta", {}).pop("generatedAt", None)
                ok = json.dumps(a, ensure_ascii=False, sort_keys=True) == json.dumps(b, ensure_ascii=False, sort_keys=True)
            except Exception:
                ok = False
        print("기존 파일과 %s (generatedAt 제외)" % ("같습니다" if ok else "다릅니다"))
        return 0 if ok else 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print("저장:", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
