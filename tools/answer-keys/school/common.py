"""③ 응용·심화 학교 시험형 공통 도구 (선택형 12 + 서답형 1 + 서술형 3 = 100점, 20회분 → 서버 21~40회).

단원 생성기(gen_<unit>.py)는 이렇게 쓴다:

    from common import *
    META = dict(unit="m2-sys", tag="중2-04", title="연립일차방정식", grade="중2")
    def q1(r): return dict(type="mc", prompt=..., choices=[...5개 문자열...], answer="3", why="...", topic="...", level="하")
    ...
    def s13(r): return dict(type="short", prompt=..., answer="...", accept=[...], unit="명", why=..., topic=..., level=...)
    def s14(r): return dict(type="essay", prompt=..., answer=..., model=..., keyPoints=[...], rubric=[{"text":..,"points":3},...], h=48, ...)
    if __name__ == "__main__": run(META, [q1, ..., q12, s13, s14, s15, s16])

규칙
· 문항 16개 순서 고정: 1~12 선택형(쉬움→어려움), 13 서답형, 14·15·16 서술형(14 → 8점, 15 → 10점, 16 → 14점).
  선택형 배점은 PTS 그대로, 서답형 6점. 서술형 rubric 점수 합 = 그 문항 배점(8/10/14). run()이 배점을 채워 넣고 검사한다.
· 모든 정답은 코드로 계산한다(Fraction, 전수 조사 assert). 손으로 정답을 적지 않는다.
· 선택형 보기는 mc(r, 정답, 오답후보들)로 만든다 → 서로 다른 5개, 정답 하나, 작은 값부터.
· 표기: 분수 [[3/8]] (fs()), 지수 x^2 / x^(n+1), 루트 √{3}, 여사건 A^(C). 보기 상자 box={"title":"보기","lines":[...]}, 표 table={"head":[...],"rows":[[...]]},
  그림 figure="<svg ...>" (가로 300px 안쪽, 검은 선, 글자 11px).
· 서술형 prompt 끝에 "(풀이 과정을 쓰시오.)" 를 붙이고, 15·16번은 (1)(2) 소문항을 둔다. 줄바꿈은 \n.
"""
import itertools, json, os, random, sys
from fractions import Fraction as F
from math import comb, factorial, gcd, isqrt

HIDE = ["answer", "accept", "why", "model", "keyPoints", "rubric"]
PTS = [4, 4, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6]
ESSAY_PTS = {13: 6, 14: 8, 15: 10, 16: 14}
V0 = 20
OUT = os.environ.get("SCHOOL_OUT", "/home/claude/work/school-out")


def fs(x):
    """보기·문제 표기용: 정수면 그대로, 분수면 [[a/b]]"""
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    return ("-" if x < 0 else "") + "[[%d/%d]]" % (abs(x.numerator), x.denominator)


def plain(x):
    """정답표·풀이용: 3/8"""
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def mc(r, ans, wrong, fmt=None, keep_order=False, lo=None, hi=None):
    """정답 + 오답 후보 → (보기 5개, 정답 번호 '1'~'5'). 수(int/Fraction)면 작은 값부터 정렬.
    lo/hi: 보기로 허용할 값의 범위(확률이면 lo=0, hi=1). 문자열 보기는 fmt=str, keep_order 로."""
    if fmt is None:
        fmt = fs if isinstance(ans, (int, F)) else str
    ok = lambda v: (lo is None or v > lo) and (hi is None or v <= hi) if isinstance(v, (int, F)) else True
    seen, opts = {ans}, [ans]
    num = isinstance(ans, (int, F)) and not keep_order
    if num:
        # 정답 번호가 한쪽(②·③)에 몰리지 않게: 정답이 놓일 자리 t(0~4)를 먼저 정하고, 정답보다 작은 오답 t개 · 큰 오답 4−t개를 고른다
        lows = [w for w in wrong if isinstance(w, (int, F)) and w < ans and ok(w)]
        highs = [w for w in wrong if isinstance(w, (int, F)) and w > ans and ok(w)]
        lows = list(dict.fromkeys(lows)); highs = list(dict.fromkeys(highs))
        t = r.randrange(5)
        t = max(t, 4 - len(highs)) if len(highs) < 4 - t else t
        t = min(t, len(lows)) if len(lows) < t else t
        for w in lows[:t] + highs[:4 - t]:
            if w not in seen:
                seen.add(w); opts.append(w)
    for w in wrong:
        if len(opts) == 5:
            break
        if w not in seen and ok(w):
            seen.add(w); opts.append(w)
    if len(opts) < 5 and isinstance(ans, (int, F)):
        if isinstance(ans, F) and ans.denominator > 1:
            ds = (ans.denominator, ans.denominator * 2, 36, 60, 120)
        else:
            ds = (1, 2)
        for d in ds:
            for k in range(1, 200):
                for c in (ans + F(k, d), ans - F(k, d)):
                    if isinstance(ans, int) and F(c).denominator == 1:
                        c = int(c)
                    if len(opts) < 5 and c not in seen and ok(c):
                        seen.add(c); opts.append(c)
                if len(opts) == 5:
                    break
            if len(opts) == 5:
                break
    assert len(opts) == 5, ("보기가 5개가 안 됨", ans, wrong)
    if not keep_order:
        try:
            opts.sort()
        except TypeError:
            pass
    shown = [fmt(o) for o in opts]
    assert len(set(shown)) == 5 and opts.count(ans) == 1, ("보기 중복/정답 없음", shown)
    return shown, str(opts.index(ans) + 1)


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in HIDE}
    if isinstance(o, list):
        return [strip(x) for x in o]
    return o


def minutes_for(grade):
    g = str(grade)
    return 40 if g.startswith("초") else 45 if g.startswith("중") else 50


def check_item(it, n, ctx):
    t = it["type"]
    assert t in ("mc", "short", "essay"), ctx
    assert it.get("prompt"), ctx
    if n <= 12:
        assert t == "mc", (ctx, "1~12는 선택형")
        ch = it["choices"]
        assert len(ch) == 5 and len(set(map(str, ch))) == 5, (ctx, ch)
        assert it["answer"] in ("1", "2", "3", "4", "5"), ctx
    elif n == 13:
        assert t == "short" and str(it.get("answer", "")) != "", ctx
    else:
        assert t == "essay", (ctx, "14~16은 서술형")
        assert it.get("model") and it.get("rubric") and str(it.get("answer", "")) != "", ctx
        assert sum(x["points"] for x in it["rubric"]) == ESSAY_PTS[n], (ctx, "rubric 합계", ESSAY_PTS[n])
    assert "None" not in json.dumps(it, ensure_ascii=False), (ctx, "None 이 문장에 섞임")


def build(meta, gens, v):
    r = random.Random("%s-school-%d" % (meta["unit"], v))
    its = []
    for i, g in enumerate(gens):
        it = g(r)
        n = i + 1
        it["no"] = n
        it["points"] = PTS[i] if n <= 12 else ESSAY_PTS[n]
        check_item(it, n, "%s v%d #%d" % (meta["unit"], v, n))
        its.append(it)
    assert len(its) == 16 and sum(x["points"] for x in its) == 100
    code = "%s-03-v%02d" % (meta["unit"], V0 + v)
    return {"code": code, "unit": meta["unit"], "stage": "app", "version": V0 + v, "label": "③ 응용·심화", "points": 100,
            "minutes": meta.get("minutes", minutes_for(meta["grade"])), "format": "school-v2",
            "tag": meta["tag"], "title": meta["title"], "grade": meta["grade"],
            "pages": [{"label": "1쪽 · 선택형 1–9번", "parts": [{"id": "A", "kind": "app", "name": "선택형", "items": its[:9]}]},
                      {"label": "2쪽 · 선택형 10–12 · 서답형 · 서술형", "parts": [{"id": "A", "kind": "app", "name": "선택형·서답형·서술형", "items": its[9:]}]}]}


def items_of(ex):
    return [it for p in ex["pages"] for pt in p["parts"] for it in pt["items"]]


def run(meta, gens):
    assert len(gens) == 16
    os.makedirs(OUT, exist_ok=True)
    keys = [build(meta, gens, v) for v in range(1, 21)]
    print(meta["unit"], meta["title"])
    for i in range(16):
        ps = {json.dumps([items_of(k)[i].get("prompt"), items_of(k)[i].get("choices")], ensure_ascii=False) for k in keys}
        print("  문항 %2d: 서로 다른 회차 %2d/20" % (i + 1, len(ps)))
    json.dump(keys, open(os.path.join(OUT, meta["unit"] + "-keys.json"), "w"), ensure_ascii=False)
    json.dump([strip(k) for k in keys], open(os.path.join(OUT, meta["unit"] + "-sheets.json"), "w"), ensure_ascii=False)
    print("  저장:", os.path.join(OUT, meta["unit"] + "-keys.json"))
