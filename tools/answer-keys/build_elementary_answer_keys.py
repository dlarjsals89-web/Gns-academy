# -*- coding: utf-8 -*-
"""초등부 32단원 '시험별 분리 정본' 정답표 → exam-zone 연동 JSON 생성기.

정본(단일 출처)
    gns_exams/elementary/e4/answer_keys.json   초4 11단원 · 28시험 · 529문항
    gns_exams/elementary/e5/answer_keys.json   초5 13단원 · 34시험 · 606문항
    gns_exams/elementary/e6/answer_keys.json   초6  8단원 · 21시험 · 378문항
    → 32단원 · 83시험 · 1,513문항

정본 3개 파일은 학년별 시험지 생성기(e4/src/build_split.py, e5/src/split_render.py,
e6/src/build_exams.py)가 실제로 찍어 낸 PDF와 1:1로 맞춰 둔 자료다. 이 스크립트는 그
정본을 **그대로 읽어** 사이트가 읽는 `data/elementary-answer-keys.json` 으로 옮기기만
한다. 문항을 새로 만들거나 정답을 추론하지 않는다(옛 norm_e6() 같은 재구성 금지).

## 시험지 1장 = A4 양면 2쪽 (학년 공통)
`exam-zone.html` 의 `keySheets()` 는 단원 → 단계(concept·calc·app) → 쪽(page1·page2)
→ 구역(parts: A/B/C) → 문항 구조를 읽는다. 정본에는 쪽 정보가 없으므로, 생성기 코드와
인쇄된 PDF 꼬리말로 확인한 분배 규칙을 아래에 고정한다.

  ① 개념  e4 1쪽 빈칸(10 또는 11문항) / 2쪽 논술 3문항(PART B, 번호 1·2·3으로 다시 시작)
           e5 1쪽 빈칸 1–10 / 2쪽 PART A 백지정리 11 · PART B 서술형 12–13 · PART C 논술 14
           e6 1쪽 빈칸 1–12(2단계 단원 1–10) / 2쪽 PART B 서술형·논술 13–15
  ② 연산  40문항(초4 46문항)을 반으로 나눠 1쪽 1–20(초4 1–23) / 2쪽 21–40(24–46)
          e6 정본의 pageSplit {1:20, 2:20} 과 같은 값이다.
  ③ 활용  8~10문항을 반으로 나눠 1쪽 1–5 / 2쪽 6–10 (e5·e6 은 1–4 / 5–8)

사용법
    python3 tools/answer-keys/build_elementary_answer_keys.py            # 생성
    python3 tools/answer-keys/build_elementary_answer_keys.py --check    # 기존 JSON 과 비교
    GNS_EXAMS=/경로/gns_exams/elementary python3 tools/answer-keys/build_elementary_answer_keys.py
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
EXAMS = os.environ.get("GNS_EXAMS") or os.path.abspath(os.path.join(REPO, "..", "gns_exams", "elementary"))
OUT = os.path.join(REPO, "data", "elementary-answer-keys.json")

GRADES = [
    ("e4", "초4"),
    ("e5", "초5"),
    ("e6", "초6"),
]

# 시험(단계) 하나가 몇 쪽짜리인지 — 모든 학년 공통 A4 양면 1장
EXAM_PAGES = 2

# 문항 type → 구역 종류
ESSAY_TYPES = {"essay", "서술형", "논술", "백지 정리"}
BLANK_TYPES = {"blank", "개념 빈칸"}
CALC_TYPES = {"calc", "연산"}
APP_TYPES = {"apply", "app", "활용"}

# 정본은 "apply", exam-zone.html 의 단계 키는 "app" — 내보낼 때 이름을 맞춘다
STAGE_OUT = {"concept": "concept", "calc": "calc", "apply": "app"}
STAGE_ORDER = ["concept", "calc", "app"]


# --------------------------------------------------------------------- util --
def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dedup(xs):
    seen, out = set(), []
    for x in xs:
        s = str(x).strip()
        if s and s not in seen:
            seen.add(s)
            out.append(s)
    return out


def accept_of(q):
    return dedup(q.get("accept") or [])


def rubric_of(q):
    out = []
    for row in q.get("rubric") or []:
        if isinstance(row, dict):
            text, pts = row.get("text", ""), row.get("points", 0)
        elif isinstance(row, (list, tuple)) and len(row) >= 2:
            text, pts = row[0], row[1]
        else:
            continue
        out.append({"text": str(text).strip(), "points": float(pts)})
    return out


def kind_of(q):
    t = str(q.get("type") or "").strip()
    if t in ESSAY_TYPES:
        return "essay"
    if t in BLANK_TYPES:
        return "blank"
    if t in CALC_TYPES:
        return "arith"
    if t in APP_TYPES:
        return "app"
    raise SystemExit("알 수 없는 문항 type: %r (no=%s)" % (t, q.get("no")))


def item_of(q, kind):
    """정본 문항 하나 → exam-zone 이 읽는 문항 하나. 값은 정본 그대로 옮긴다."""
    base = {"no": int(q["no"]), "type": kind}
    topic = str(q.get("topic") or "").strip()
    if topic:
        base["topic"] = topic
    points = q.get("points")
    base["points"] = float(points) if points is not None else 0

    if kind == "essay":
        # 정본은 학년마다 모범답안을 model 또는 answer 에 담는다(e6 answer="모범답안 참조").
        model = str(q.get("model") or "").strip()
        ans = str(q.get("answer") or "").strip()
        if not model or model.startswith("모범답안 참조"):
            model = ans or model
        base["prompt"] = str(q.get("prompt") or "").strip()
        base["model"] = model
        kp = [str(x).strip() for x in (q.get("keyPoints") or q.get("key_points") or []) if str(x).strip()]
        if kp:
            base["keyPoints"] = kp
        rub = rubric_of(q)
        if rub:
            base["rubric"] = rub
        if q.get("lines") is not None:
            base["lines"] = q["lines"]
        return base

    if kind == "arith":
        # e4·e6 은 label, e5 는 prompt 에 인쇄된 식이 들어 있다.
        label = str(q.get("label") or q.get("prompt") or "").strip()
        base["label"] = label
        base["answer"] = str(q.get("answer", "")).strip()
        acc = accept_of(q)
        if acc:
            base["accept"] = acc
        why = str(q.get("why") or q.get("criteria") or "").strip()
        if why:
            base["why"] = why
        unit = str(q.get("unit") or "").strip()
        if unit:
            base["unit"] = unit
        return base

    # blank · app
    prompt = str(q.get("prompt") or q.get("label") or "").strip()
    base["prompt"] = prompt
    base["answer"] = str(q.get("answer", "")).strip()
    acc = accept_of(q)
    if acc:
        base["accept"] = acc
    unit = str(q.get("unit") or "").strip()
    if unit:
        base["unit"] = unit
    why = str(q.get("why") or q.get("criteria") or "").strip()
    if why:
        base["why"] = why
    return base


def page(label, parts, legend=None, minutes=None, note=None):
    p = {"label": label, "parts": [x for x in parts if x.get("items")]}
    if legend:
        p["legend"] = legend
    if minutes is not None:
        p["minutes"] = minutes
    if note:
        p["note"] = note
    return p


def part(pid, name, kind, items):
    return {"id": pid or "", "name": name, "kind": kind, "items": items}


def chunks(seq, first_n):
    return seq[:first_n], seq[first_n:]


# ---------------------------------------------------------------- normalize --
def norm_concept(grade, sh):
    """① 개념 — 1쪽 빈칸 / 2쪽 백지·서술·논술."""
    qs = sorted(sh["questions"], key=lambda q: int(q["no"]))
    blanks = [q for q in qs if kind_of(q) == "blank"]
    essays = [q for q in qs if kind_of(q) == "essay"]
    other = [q for q in qs if kind_of(q) not in ("blank", "essay")]
    if other:
        raise SystemExit("개념 단계에 빈칸·서술이 아닌 문항: %s" % [q["no"] for q in other])
    if not blanks:
        raise SystemExit("개념 단계에 빈칸 문항이 없습니다: %s" % sh.get("code"))

    p1_parts = [part("A", "개념 빈칸", "blank", [item_of(q, "blank") for q in blanks])]

    # 2쪽 구역 — e6 정본의 parts(A/B)와 e5 정본의 인쇄 PART(A·B·C)를 그대로 존중
    p2_parts = []
    if sh.get("parts"):
        by_no = {int(q["no"]): q for q in essays}
        for spec in sh["parts"]:
            nums = [int(n) for n in (spec.get("items") or [])]
            items = [item_of(by_no[n], "essay") for n in nums if n in by_no]
            if items:
                p2_parts.append(part(spec.get("id"), spec.get("name") or "서술형", spec.get("kind") or "essay", items))
    elif grade == "e5":
        groups = [("A", "백지 정리"), ("B", "서술형"), ("C", "논술")]
        for pid, name in groups:
            items = [item_of(q, "essay") for q in essays if str(q.get("part") or "").upper() == pid]
            if items:
                p2_parts.append(part(pid, name, "essay", items))
    else:
        p2_parts = [part("B", "백지·서술형·논술" if grade == "e4" else "서술형·논술", "essay",
                         [item_of(q, "essay") for q in essays])]

    p1 = page("1쪽 · 개념 빈칸 %d문항" % len(blanks), p1_parts)
    p2 = page("2쪽 · %s" % " · ".join(x["name"] for x in p2_parts) if p2_parts else "2쪽", p2_parts)
    return [p1, p2] if p2_parts else [p1]


def norm_calc(grade, sh):
    """② 연산 — 1·2쪽 연속(반씩 나눔, 40문항이면 20/20)."""
    qs = sorted(sh["questions"], key=lambda q: int(q["no"]))
    items = [item_of(q, "arith") for q in qs]
    split = sh.get("pageSplit") or {}
    if split:
        first = int(split.get("1") or split.get(1))
    else:
        first = (len(items) + 1) // 2
    a, b = chunks(items, first)
    legend = str(sh.get("legend") or "").strip()
    minutes = sh.get("minutes")
    label = sh.get("label") or "② 연산"
    pages = []
    for i, chunk in enumerate([a, b], 1):
        if not chunk:
            continue
        rng = "%d–%d번" % (chunk[0]["no"], chunk[-1]["no"])
        pages.append(page("%d쪽 · %s %s" % (i, label, rng),
                          [part("", "연산", "arith", chunk)],
                          legend=legend if i == 1 else None,
                          minutes=minutes if i == 1 else None))
    return pages


def norm_apply(grade, sh):
    """③ 활용 — 1·2쪽 연속(반씩 나눔). 초4 시험지는 두 쪽 모두 PART A 로 인쇄된다."""
    qs = sorted(sh["questions"], key=lambda q: int(q["no"]))
    items = [item_of(q, kind_of(q)) for q in qs]
    first = (len(items) + 1) // 2
    a, b = chunks(items, first)
    label = sh.get("label") or "③ 활용"
    minutes = sh.get("minutes")
    pages = []
    for i, chunk in enumerate([a, b], 1):
        if not chunk:
            continue
        rng = "%d–%d번" % (chunk[0]["no"], chunk[-1]["no"])
        pages.append(page("%d쪽 · %s %s" % (i, label, rng),
                          [part("A" if grade == "e4" else "", "활용", "app", chunk)],
                          minutes=minutes if i == 1 else None))
    return pages


def norm_unit(grade, label, u, meta, uid, norms=None):
    """단원 하나 → 사이트 형식. norms 로 쪽 나누는 함수를 바꿔 끼울 수 있다(중등 빌더가 쓴다)."""
    norms = norms or {"concept": norm_concept, "calc": norm_calc, "app": norm_apply}
    # e4 정본은 단원 객체에 code 가 없고 units 키(uid)가 곧 단원 코드다.
    code = u.get("code") or uid
    if code != uid:
        raise SystemExit("단원 코드 불일치: units 키 %s ≠ code %s" % (uid, code))
    stages_in = u.get("stages") or {}
    stages = {}

    def stage_wrap(sh, pages):
        d = {
            "code": sh.get("code") or code,
            "label": sh.get("label") or "",
            "pages": pages,
        }
        if sh.get("minutes") is not None:
            d["minutes"] = sh["minutes"]
        if sh.get("timeNote"):
            d["timeNote"] = sh["timeNote"]
        pts = sh.get("points", sh.get("totalPoints"))
        if pts is None:
            pts = sum(float(it.get("points") or 0) for p in pages for pr in p["parts"] for it in pr["items"])
        d["points"] = float(pts)
        notes = [str(x).strip() for x in (sh.get("notes") or []) if str(x).strip()]
        if notes:
            d["notes"] = notes
        return d

    if "concept" in stages_in:
        stages["concept"] = stage_wrap(stages_in["concept"], norms["concept"](grade, stages_in["concept"]))
    if "calc" in stages_in:
        stages["calc"] = stage_wrap(stages_in["calc"], norms["calc"](grade, stages_in["calc"]))
    if "apply" in stages_in:
        stages["app"] = stage_wrap(stages_in["apply"], norms["app"](grade, stages_in["apply"]))

    if list(stages) != [s for s in STAGE_ORDER if s in stages]:
        raise SystemExit("%s 단계 순서가 concept → calc → app 이 아닙니다: %s" % (code, list(stages)))

    no_calc = bool(u.get("noCalc")) or "calc" not in stages

    tag = str(u.get("tag") or "").strip()
    if not tag:
        no = int(u.get("no") or 0)
        tag = "%s-%02d" % (label, no)
    unit_no = int(tag.split("-")[-1]) if "-" in tag else int(u.get("no") or 0)

    notes = [str(x).strip() for x in (u.get("notes") or []) if str(x).strip()]

    return {
        "code": code,
        "grade": grade,
        "gradeLabel": label,
        "unitNo": unit_no,
        "tag": tag,
        "title": str(u["title"]).strip(),
        "stage": 2 if no_calc else 3,
        "noCalc": no_calc,
        "subtitle": str(u.get("subtitle") or "").strip(),
        "notes": notes,
        "stages": stages,
    }


# ------------------------------------------------------------------- build ---
def build():
    units, order, counts = {}, [], {}
    total_exams = total_items = 0
    for grade, label in GRADES:
        path = os.path.join(EXAMS, grade, "answer_keys.json")
        if not os.path.exists(path):
            raise SystemExit("정본 정답표를 찾지 못했습니다: %s" % path)
        doc = load(path)
        src_units = doc.get("units") or {}
        meta = doc.get("meta") or {}
        want = meta.get("order") or list(src_units)
        if len(want) != len(src_units):
            raise SystemExit("%s 정본 meta.order 가 단원 수와 다릅니다" % grade)
        g_units = g_exams = g_items = 0
        for uid in want:
            u = src_units[uid]
            d = norm_unit(grade, label, u, meta, uid)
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
        total_exams += g_exams
        total_items += g_items

    doc = {
        "meta": {
            "title": "GNS 초등부 32단원 시험별 분리 정답표",
            "version": 2,
            "generatedAt": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
            "source": "gns_exams/elementary/{e4,e5,e6}/answer_keys.json",
            "unitCount": len(units),
            "examCount": total_exams,
            "itemCount": total_items,
            "counts": counts,
            "exams": {"e4": 28, "e5": 34, "e6": 21},
            "items": {"e4": 529, "e5": 606, "e6": 378},
            "order": order,
            "examPages": EXAM_PAGES,
            "sideRule": "시험 하나가 A4 양면 1장(2쪽). 개념은 1쪽 빈칸·2쪽 백지·서술·논술, 연산과 활용은 1·2쪽이 이어지는 한 시험지다.",
            "howToGrade": "문제를 새로 풀지 말고 이 정답표·채점기준과 학생 손글씨를 1:1 대조한다.",
            "scoreRule": "획득 배점 ÷ 그 시험(찍힌 쪽)의 배점 합계 × 100을 반올림해 100점 만점으로 환산한다.",
        },
        "units": units,
    }
    return doc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="생성만 하고 기존 JSON 과 비교")
    args = ap.parse_args()
    doc = build()
    text = json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=False)
    m = doc["meta"]
    summary = "단원 %d · 시험 %d · 문항 %d" % (m["unitCount"], m["examCount"], m["itemCount"])
    if args.check:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        print(summary)
        same = False
        if old.strip():
            try:
                a = json.loads(old)
                b = json.loads(text)
                a.get("meta", {}).pop("generatedAt", None)
                b.get("meta", {}).pop("generatedAt", None)
                same = json.dumps(a, ensure_ascii=False, sort_keys=True) == json.dumps(b, ensure_ascii=False, sort_keys=True)
            except Exception:
                same = False
        print("기존 파일과 %s (generatedAt 제외)" % ("같습니다" if same else "다릅니다"))
        return 0 if same else 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print("저장:", OUT)
    print(summary + " (%s · %s)" % (m["counts"], m["items"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
