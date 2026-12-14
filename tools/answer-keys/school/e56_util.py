"""출제팀 5 (초6 단원) 공용 작은 도구 — 대분수·소수 표기, 문자열 보기, 서술형 꾸러미, 그림(SVG) 틀."""
from common import *


def mx(x):
    """대분수 표기: 7/3 → 2[[1/3]], 2/3 → [[2/3]], 4 → 4 (양수만)"""
    x = F(x)
    assert x >= 0
    if x.denominator == 1:
        return str(x.numerator)
    w, rem = divmod(x.numerator, x.denominator)
    return ("%d" % w if w else "") + "[[%d/%d]]" % (rem, x.denominator)


def mxp(x):
    """정답표용 대분수: 2 1/3"""
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    w, rem = divmod(x.numerator, x.denominator)
    return ("%d " % w if w else "") + "%d/%d" % (rem, x.denominator)


def acc_fr(x):
    """대분수 답의 다른 표기(가분수 등)"""
    x = F(x)
    out = {mxp(x), plain(x), mx(x)}
    return sorted(out - {mxp(x)})


def is_fin(x, k=6):
    x = F(x)
    return (x * 10 ** k).denominator == 1


def dec(x):
    """유한소수 Fraction → '2.45' (끝자리 0 없이)"""
    x = F(x)
    for k in range(0, 9):
        y = x * 10 ** k
        if y.denominator == 1:
            n = y.numerator
            neg = n < 0
            s = str(abs(n)).rjust(k + 1, "0")
            s = s if k == 0 else s[:-k] + "." + s[-k:]
            return ("-" if neg else "") + s
    raise AssertionError(("유한소수가 아님", x))


def D(s):
    """'2.45' → Fraction"""
    return F(str(s))


def num(x):
    """정수면 정수, 아니면 소수 표기"""
    return dec(x)


def smc(r, ans, wrong):
    """문자열 보기: 정답 + 오답(서로 다른 4개 이상) → 섞은 5개, 정답 번호"""
    opts = [ans]
    for w in wrong:
        if w not in opts:
            opts.append(w)
        if len(opts) == 5:
            break
    assert len(opts) == 5, ("문자열 보기 모자람", ans, wrong)
    r.shuffle(opts)
    return opts, str(opts.index(ans) + 1)


def ess(prompt, answer, model, rubric, h=48, topic="", level="상"):
    rb = [{"text": t, "points": p} for t, p in rubric]
    return dict(type="essay", prompt=prompt + " (풀이 과정을 쓰시오.)" if "(1)" not in prompt else prompt,
                answer=answer, model=model, keyPoints=[t for t, _ in rubric], rubric=rb, h=h, topic=topic, level=level)


def ess2(head, p1, p2, answer, model, rubric, h=60, topic="", level="상"):
    prompt = head + " (풀이 과정을 쓰시오.)\n(1) " + p1 + "\n(2) " + p2
    rb = [{"text": t, "points": p} for t, p in rubric]
    return dict(type="essay", prompt=prompt, answer=answer, model=model, keyPoints=[t for t, _ in rubric], rubric=rb, h=h, topic=topic, level=level)


def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-size="11" font-family="sans-serif">%s</svg>'
            % (w, h, w, h, body))


def txt(x, y, s, anchor="middle"):
    return '<text x="%.1f" y="%.1f" text-anchor="%s">%s</text>' % (x, y, anchor, s)


def ln(x1, y1, x2, y2, dash=False, w=1):
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#000" stroke-width="%s"%s/>' % (
        x1, y1, x2, y2, w, ' stroke-dasharray="3,2"' if dash else "")


# ---- 조사 붙이기: 숫자·분수·단위 뒤에 을/를, 이/가, 은/는, 과/와, (으)로, 이었/였
_DIG = {"0": "영", "1": "일", "2": "이", "3": "삼", "4": "사", "5": "오", "6": "육", "7": "칠", "8": "팔", "9": "구"}
_UNIT = {"kg": "램", "g": "램", "L": "터", "mL": "터", "m": "터", "cm": "터", "km": "터", "mm": "터", "m^2": "터", "cm^2": "터",
         "m^3": "터", "cm^3": "터", "%": "트", "원": "원", "개": "개", "명": "명", "분": "분", "초": "초", "시간": "간", "배": "배"}


def _last_syl(s):
    s = str(s).strip()
    for u in sorted(_UNIT, key=len, reverse=True):
        if s.endswith(" " + u) or (s.endswith(u) and not "가" <= u[-1] <= "힣" and not s[:-len(u)][-1:].isalpha()):
            return _UNIT[u]
    if s.endswith("]]"):
        s = s[:-2].split("/")[0]
    c = s[-1]
    if c.isdigit():
        return _DIG[c]
    return c


def jo(s, a, b):
    """jo('3', '을', '를') → '3을'.  a: 받침 있을 때, b: 받침 없을 때"""
    c = _last_syl(s)
    code = ord(c) - 0xAC00
    if not 0 <= code < 11172:
        return str(s) + b
    jong = code % 28
    if a == "으로":
        return str(s) + ("로" if jong in (0, 8) else "으로")
    return str(s) + (a if jong else b)
