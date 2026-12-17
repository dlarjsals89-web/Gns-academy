"""① 개념 · ② 연산 · ④ 도전(킬러) 시험지 공통 도구 — 대수 8단원 재구성(2026-12-18)용.
③ 응용(학교 시험형)은 common.py 의 run() 을 그대로 쓴다.

출력: $SCHOOL_OUT/<unit>.<stage>-keys.json / -sheets.json  (stage = concept | calc | chal)
회차: 서버 1~20회 그대로 (version 1..20, 코드 <unit>-0N-vNN)

① 개념  run_concept(META, blanks, essays)
   · blanks: 15개 함수 r -> dict(prompt="... ( ) ...", answer="...", accept=[...], topic="...")  (빈칸 1점씩 = 15점)
   · essays: 3개 함수 r -> dict(prompt=..., model=..., keyPoints=[...], rubric=[{"text":..,"points":2},...]) (rubric 합 5점)
   · 총 30점(채점 화면에서 100점으로 환산). 1쪽 빈칸 15 · 2쪽 서술형 3.
② 연산  run_calc(META, gens)
   · gens: 48개 함수(또는 함수 목록을 순환) r -> dict(label="log₂8", answer="3", accept=[...])
   · 1문항 1점 · 48점(→100점 환산) · 35분. 1쪽 1–24번, 2쪽 25–48번.
④ 도전  run_chal(META, gens)
   · gens: 10개 함수. 1~4번 type="mc"(choices 5개, answer "1"~"5"), 5~10번 type="short"(answer 는 0~999 자연수 권장).
   · 각 10점 · 100점 · 70분 · 1쪽 1–5번, 2쪽 6–10번. why(풀이)는 반드시 쓴다.
표기: 분수 [[3/8]], 지수 x^2 / 2^(n+1), 루트 √{3}, 로그 log₂3 (아래첨자 숫자), 그리스 문자 θ π, 보기 box={"title":"보기","lines":[...]},
      표 table={"head":[...],"rows":[[...]]}, 그림 figure="<svg ...>"(가로 300px 안쪽).
모든 정답은 코드로 계산한다(Fraction·sympy·전수 조사). 손으로 정답을 적지 않는다.
"""
import json, os, random
from common import HIDE, strip, mc, lint, items_of, fs, plain, F  # noqa: F401  (mc·fs 는 생성기에서 쓴다)

OUT = os.environ.get("SCHOOL_OUT", "/home/claude/work/school-out")


def _save(meta, stage, keys):
    os.makedirs(OUT, exist_ok=True)
    base = os.path.join(OUT, "%s.%s" % (meta["unit"], stage))
    json.dump(keys, open(base + "-keys.json", "w"), ensure_ascii=False)
    sheets = []
    for k in keys:
        s = strip(k)
        s.update({"tag": meta["tag"], "title": meta["title"], "grade": meta.get("grade", "대수")})
        sheets.append(s)
    json.dump(sheets, open(base + "-sheets.json", "w"), ensure_ascii=False)
    print("  저장:", base + "-keys.json")


def _variety(keys, n):
    for i in range(n):
        ps = {json.dumps([items_of(k)[i].get("prompt"), items_of(k)[i].get("label"), items_of(k)[i].get("choices")], ensure_ascii=False) for k in keys}
        if len(ps) < 12:
            print("  문항 %2d: 서로 다른 회차 %2d/20 (낮음)" % (i + 1, len(ps)))


def _head(meta, stage, no, v, label, points, minutes=None):
    code = "%s-%s-v%02d" % (meta["unit"], no, v)
    h = {"code": code, "unit": meta["unit"], "stage": stage, "version": v, "label": label, "points": points,
         "tag": meta["tag"], "title": meta["title"], "grade": meta.get("grade", "대수")}
    if minutes:
        h["minutes"] = minutes
    return h


def run_concept(meta, blanks, essays):
    assert len(blanks) == 15 and len(essays) == 3
    keys = []
    for v in range(1, 21):
        r = random.Random("%s-concept-%d" % (meta["unit"], v))
        A = []
        for i, g in enumerate(blanks):
            it = g(r)
            assert it.get("prompt") and "( )" in it["prompt"] and str(it.get("answer", "")) != "", (meta["unit"], v, i + 1)
            A.append(dict(no=i + 1, type="blank", topic=it.get("topic", ""), prompt=it["prompt"], answer=str(it["answer"]),
                          accept=[str(x) for x in it.get("accept", [])], why=it.get("why", ""), points=1, **({"wide": True} if it.get("wide") else {})))
        B = []
        for i, g in enumerate(essays):
            it = g(r)
            assert it.get("model") and it.get("rubric") and sum(x["points"] for x in it["rubric"]) == 5, (meta["unit"], v, "서술", i + 1)
            B.append(dict(no=i + 1, type="essay", prompt=it["prompt"], model=it["model"], keyPoints=it.get("keyPoints", []),
                          rubric=it["rubric"], points=5, h=it.get("h", 62)))
        assert "None" not in json.dumps(A + B, ensure_ascii=False)
        k = _head(meta, "concept", "01", v, "① 개념", 30)
        k["pages"] = [{"label": "1쪽 · 개념 빈칸 15문항", "parts": [{"id": "A", "kind": "blank", "name": "개념 빈칸", "items": A}]},
                      {"label": "2쪽 · 서술형", "parts": [{"id": "B", "kind": "essay", "name": "서술형", "items": B}]}]
        keys.append(k)
    print(meta["unit"], meta["title"], "① 개념")
    _variety(keys, 18)
    lint(keys)
    _save(meta, "concept", keys)


def run_calc(meta, gens):
    keys = []
    for v in range(1, 21):
        r = random.Random("%s-calc-%d" % (meta["unit"], v))
        its = []
        for i in range(48):
            g = gens[i % len(gens)] if len(gens) != 48 else gens[i]
            it = g(r)
            assert it.get("label") and str(it.get("answer", "")) != "", (meta["unit"], v, i + 1)
            its.append(dict(no=i + 1, type="arith", label=it["label"], answer=str(it["answer"]), accept=[str(x) for x in it.get("accept", [])], points=1))
        labels = [x["label"] for x in its]
        assert len(set(labels)) == 48, (meta["unit"], v, "같은 문제가 한 장에 두 번")
        assert "None" not in json.dumps(its, ensure_ascii=False)
        k = _head(meta, "calc", "02", v, "② 연산", 48, 35)
        k["pages"] = [{"label": "1쪽 · ② 연산 1–24번", "parts": [{"id": "", "kind": "arith", "name": "연산", "items": its[:24]}]},
                      {"label": "2쪽 · ② 연산 25–48번", "parts": [{"id": "", "kind": "arith", "name": "연산", "items": its[24:]}]}]
        keys.append(k)
    print(meta["unit"], meta["title"], "② 연산")
    lint(keys)
    _save(meta, "calc", keys)


def run_chal(meta, gens):
    assert len(gens) == 10
    keys = []
    for v in range(1, 21):
        r = random.Random("%s-chal-%d" % (meta["unit"], v))
        its = []
        for i, g in enumerate(gens):
            n = i + 1
            it = g(r)
            ctx = (meta["unit"], v, n)
            assert it.get("prompt") and it.get("why"), (ctx, "문제·풀이 필요")
            if n <= 4:
                assert it["type"] == "mc" and len(it["choices"]) == 5 and len(set(map(str, it["choices"]))) == 5 and it["answer"] in ("1", "2", "3", "4", "5"), ctx
            else:
                assert it["type"] == "short" and str(it.get("answer", "")) != "", ctx
            it["no"] = n
            it["points"] = 10
            its.append(it)
        assert "None" not in json.dumps(its, ensure_ascii=False)
        k = _head(meta, "chal", "04", v, "④ 도전·킬러", 100, meta.get("minutes", 70))
        k["format"] = "school-v2"
        k["pages"] = [{"label": "1쪽 · 도전 1–5번", "parts": [{"id": "A", "kind": "app", "name": "도전", "items": its[:5]}]},
                      {"label": "2쪽 · 도전 6–10번", "parts": [{"id": "A", "kind": "app", "name": "도전", "items": its[5:]}]}]
        keys.append(k)
    print(meta["unit"], meta["title"], "④ 도전")
    _variety(keys, 10)
    lint(keys)
    _save(meta, "chal", keys)
