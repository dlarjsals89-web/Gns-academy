"""기하-2팀(2층 문제 검수팀, 2026-12-22) 공통 보조 — g-conic / g-space / g-vector 새 범위(.new) 생성기용.
옛 생성기(gen_g-space.py, gen_g-conic.py, gen_g-vector.py)의 보조 도구(S, mc, mcs, mcn, poly, box_svg …)를 그대로 불러 쓴다.
(옛 생성기 파일은 지우지 말 것 — 이 파일이 읽는다.)"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import F, fs, plain  # noqa: E402,F401


def _load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fn))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


G3 = _load("g2_space_old", "gen_g-space.py")      # 정답 자리 고르게 놓는 mc/mcs/mcn, S, box_svg, rel, solids …
GC = _load("g2_conic_old", "gen_g-conic.py")      # ell, hyp, disc_tangent, 후보 목록
GV = _load("g2_vector_old", "gen_g-vector.py")    # hex_svg, HEX, lc

S, mc, mcs, mcn, bogi_opts = G3.S, G3.mc, G3.mcs, G3.mcn, G3.bogi_opts
ov, poly, pt, shift, sqr, ro, eul, wa, ga, par = G3.ov, G3.poly, G3.pt, G3.shift, G3.sqr, G3.ro, G3.eul, G3.wa, G3.ga, G3.par
sub, dot3, cross, n2 = G3.sub, G3.dot3, G3.cross, G3.n2


def num(x):
    """정답 표기: 음수는 − (유니코드), 분수는 a/b"""
    x = F(x)
    return ("−" + plain(-x)) if x < 0 else plain(x)


def acc(x):
    x = F(x)
    out = [plain(x), fs(x), num(x)]
    return list(dict.fromkeys(out))[1:] if False else list(dict.fromkeys(out))


def sg(x):
    """문장 속 수: 음수는 −3, 분수는 [[1/2]] (−[[1/2]])"""
    x = F(x)
    return ("−" + fs(-x)) if x < 0 else fs(x)


def co(c, v):
    """계수 붙인 항(맨 앞): 1x → x, −1x → −x, 3/2 → [[3/2]]x"""
    return poly([(c, v)])


def lineq(m, n):
    """y = mx + n"""
    return "y = " + poly([(m, "x"), (n, "")])


def linetxt(m, n):
    """정답표·채점 기준용(분수는 a/b): y = (1/2)x − 3"""
    m, n = F(m), F(n)
    if m == 0:
        return "y = %s" % num(n)
    ms = "" if m == 1 else "−" if m == -1 else (num(m) if m.denominator == 1 else "(%s)" % num(m))
    out = "y = %sx" % ms
    if n != 0:
        out += " %s %s" % ("−" if n < 0 else "+", plain(abs(n)))
    return out


# ---------------------------------------------------------------- 이차곡선과 직선 (g-conic)
def meet(conic, m, n):
    """직선 y = mx + n 과 이차곡선의 교점: (개수, 접하는가). conic = ('p', k): y^2 = kx / ('e', A, B): x^2/A + y^2/B = 1 / ('h', A, B): x^2/A − y^2/B = 1"""
    m, n = F(m), F(n)
    if conic[0] == "p":
        a2, a1, a0 = m * m, 2 * m * n - conic[1], n * n
    else:
        s = 1 if conic[0] == "e" else -1
        A, B = conic[1], conic[2]
        a2, a1, a0 = F(1, A) + s * m * m / B, 2 * s * m * n / B, s * n * n / B - 1
    if a2 == 0:
        return (1 if a1 != 0 else 0), False
    D = a1 * a1 - 4 * a2 * a0
    return (2 if D > 0 else 1 if D == 0 else 0), D == 0


def on(conic, x, y):
    x, y = F(x), F(y)
    if conic[0] == "p":
        return y * y == conic[1] * x
    return x * x / conic[1] + (1 if conic[0] == "e" else -1) * y * y / conic[2] == 1


def cname(conic):
    if conic[0] == "p":
        return "포물선 y^2 = %sx" % ("" if conic[1] == 1 else "−" if conic[1] == -1 else sg(conic[1]))
    return ("타원 " + GC.ell(conic[1], conic[2])) if conic[0] == "e" else ("쌍곡선 " + GC.hyp(conic[1], conic[2]))


def un(x):
    """보조사 은/는"""
    return "은" if G3._jong(x) else "는"


def frac_tan(x1, A, y1, B, kind):
    """곡선 위의 점에서의 접선: [[4x/18]] − [[2y/36]] = 1 (kind 'e' 타원 +, 'h' 쌍곡선 −) — 부호가 겹치지 않게"""
    s2 = y1 if kind == "e" else -y1
    t1 = ("−" if x1 < 0 else "") + "[[%sx/%d]]" % ("" if abs(x1) == 1 else abs(x1), A)
    t2 = (" − " if s2 < 0 else " + ") + "[[%sy/%d]]" % ("" if abs(y1) == 1 else abs(y1), B)
    return t1 + t2 + " = 1"


# ---------------------------------------------------------------- 벡터의 연산 (g-vector)
def V(s):
    """벡터 표기: vec{AB}, vec{a} — 인쇄기가 글자 위에 화살표를 그린다"""
    return "vec{%s}" % s


def lcv(x, y, a="a", b="b"):
    """x·a→ + y·b→  (0인 항은 뺌)"""
    return poly([(x, V(a)), (y, V(b))])


def vacc(name):
    """벡터 정답의 여러 표기"""
    return [name, "벡터 " + name, name + "→", "→" + name]


def mcstr(r, ans, wrong, key=None):
    """문자열 보기 5개(정답 1 + 서로 다른 오답 4)를 섞어(또는 key 로 정렬해) 돌려준다 → (보기, 정답 번호)"""
    ws = []
    for w in wrong:
        if w != ans and w not in ws:
            ws.append(w)
    assert len(ws) >= 4, ("오답이 모자람", ans, wrong)
    opts = [ans] + ws[:4]
    if key:
        opts.sort(key=key)
    else:
        r.shuffle(opts)
    return opts, str(opts.index(ans) + 1)


HEXL = {c: GV.HEX[(3 + i) % 6] for i, c in enumerate("ABCDEF")}      # 정육각형 ABCDEF 의 격자 좌표 (60° 기저), O = (0, 0)
HEXL["O"] = (0, 0)


def hvec(X, Y):
    return (HEXL[Y][0] - HEXL[X][0], HEXL[Y][1] - HEXL[X][1])


def hnorm2(v):
    """60° 기저 좌표 (i, j) 인 벡터의 크기의 제곱 (한 변 1)"""
    return v[0] * v[0] + v[0] * v[1] + v[1] * v[1]
