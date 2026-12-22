"""미적분Ⅱ 2차(범위가 좁아진 단원) c2-seq · c2-diff · c2-int 새 생성기(gen_<id>.new*.py) 공용 도우미 — 2층 문제 검수팀 미적2-2팀(2026-12-22).
c2app_lib 의 표기·보기 도구(show, pl, acc, mcS, mcT, mcSets, ints, fresh …)를 그대로 쓰고, 유리수 답·수열 표기 도우미만 더한다."""
from c2app_lib import *          # noqa: F401,F403
from c2app_lib import F, fs, plain, M, sp, X, val, near

LIM = "lim_{n→∞} "


def facc(v):
    """유리수(Fraction) 답의 허용 표기"""
    v = F(v)
    a = [plain(v), fs(v), plain(v).replace("-", M), fs(v).replace("-", M)]
    if v.denominator in (2, 4, 5, 8, 10, 20, 25):
        a.append(str(float(v)))
        a.append(str(float(v)).replace("-", M))
    return list(dict.fromkeys(a))


def NF(v):
    """정수·분수 표기(빼기 −)"""
    return fs(v).replace("-", M)


def parF(v):
    s = NF(v)
    return "(%s)" % s if s.startswith(M) else s


def cn(c, v):
    """계수 1 생략(양수 계수): cn(1,'n^2')='n^2', cn(3,'n')='3n'"""
    return ("" if c == 1 else str(c)) + v


def josa(x, a="을", b="를"):
    """숫자로 끝나는 표기 뒤의 조사(받침: 0,1,3,6,7,8)"""
    d = str(x).rstrip("])} ")[-1]
    return a if d in "013678" else b


def chk_diff(f, x0, m, var=X, eps=1e-5):
    """수치 미분(중심차분)으로 미분계수 검산"""
    g = sp.lambdify(var, f, "mpmath")
    import mpmath
    h = mpmath.mpf("1e-10")
    num = (g(mpmath.mpf(val(x0)) + h) - g(mpmath.mpf(val(x0)) - h)) / (2 * h)
    assert near(num, val(m), eps), (f, x0, m, num)


def chk_diff2(f, x0, m, var=X, eps=1e-4):
    """수치 미분으로 이계도함수 값 검산"""
    import mpmath
    g = sp.lambdify(var, f, "mpmath")
    h = mpmath.mpf("1e-8")
    a = mpmath.mpf(val(x0))
    num = (g(a + h) - 2 * g(a) + g(a - h)) / (h * h)
    assert near(num, val(m), eps), (f, x0, m, num)


def mcX(r, ans, wrong, lo=None, hi=None):
    """mcS 를 감싼 보기 만들기 — 정답이 유리수면 근처 값으로, e·π·√·ln 이 든 값이면 배수(2배·절반·부호 반대 …)로 모자란 보기를 채운다.
    (−2e^2 − 1 같은 어색한 보기를 막는다.) 준 오답 가운데 정답보다 항이 많은 것(√3 + 2 꼴)은 뺀다."""
    from c2app_lib import _terms, mcS, _logfix
    lf = lambda z: _logfix(z) if isinstance(z, sp.log) else z      # ln 512 → 9 ln 2 (보기 꼴을 정답과 맞춘다)
    ans = lf(sp.sympify(ans))
    nt = max(1, len(_terms(ans)))
    ws = []
    for w in wrong:
        try:
            w = lf(sp.sympify(w))
            if not w.is_real or len(_terms(w)) > nt or len(show(w)) > 20:
                continue
        except Exception:
            continue
        ws.append(w)
    if nt >= 2 or sp.nsimplify(ans).is_Rational:      # 유리수·여러 항(e − 2 꼴): 근처 값(±1, ±2, 2배 …)으로 채움
        return mcS(r, ans, ws, lo=lo, hi=hi)
    mult = [2, R(1, 2), -1, 3, R(1, 3), -2, R(-1, 2), 4, R(3, 2), R(1, 4), R(2, 3), -3, 6]
    for m in mult:
        try:
            w = lf(sp.simplify(ans * m))
            if len(show(w)) <= 20:
                ws.append(w)
        except Exception:
            pass
    return mcS(r, ans, ws, lo=lo, hi=hi, pad=False)
