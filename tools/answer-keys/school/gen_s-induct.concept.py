#!/usr/bin/env python3
"""대수-08 수학적 귀납법 (s-induct) ① 개념 20회분 — 빈칸 15 + 서술형 3 (Q팀 2026-12-18).
범위: 수열의 귀납적 정의(등차·등비형, a_{n+1} = a_{n} + f(n), a_{n+1} = a_{n}f(n), 이웃한 세 항), 수학적 귀납법의 두 단계."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import *

META = dict(unit="s-induct", tag="대수-08", title="수학적 귀납법", grade="대수")



def _iga(t):
    """X r2: 식 뒤 이/가 — 분수 [[a/b]] 는 분자 끝을 읽음, x^2·x^3(제곱·세제곱)은 '이', 숫자 2·4·5·9 로 끝나면 '가'"""
    import re as _r
    m = _r.search(r"\[\[(.+)/[^/\]]+\]\]$", t)
    s = m.group(1) if m else t
    if _r.search(r"\^\d$", s):
        return "이"
    s = s.rstrip(") }")
    return "가" if s[-1:] in "2459" else "이"


def J(n, pair):
    """숫자 뒤 조사 (끝자리 0·1·3·6·7·8 은 받침)"""
    return "%s%s" % (n, pair[0] if str(n)[-1] in "013678" else pair[1])


def RO(n):
    """숫자 뒤 (으)로: 끝자리 0·3·6 → 으로, 나머지 → 로"""
    return "%s%s" % (n, "으로" if str(n)[-1] in "036" else "로")


def sg(c):
    return ("− " if c < 0 else "+ ") + str(abs(c))


def P(v):
    return "(−%d)" % -v if v < 0 else str(v)


def terms(a1, step, t):
    seq = [a1]
    for n in range(1, t):
        seq.append(step(seq[-1], n))
    return seq


# ------------------------------------------------------------------ 빈칸 15
def b1(r):
    a1, d = r.randint(-5, 9), r.choice([x for x in range(-6, 8) if x])
    seq = terms(a1, lambda x, n: x + d, 4)
    assert len({seq[i + 1] - seq[i] for i in range(3)}) == 1
    return dict(prompt="a_{1} = %d, a_{n+1} = a_{n} %s (n = 1, 2, 3, ⋯)으로 정의된 수열은 공차가 ( )인 등차수열이다." % (a1, sg(d)),
                answer=str(d), accept=[str(d).replace("-", "−")], topic="등차수열의 귀납적 정의", why="a_{n+1} − a_{n} = %d" % d)


def b2(r):
    a1, q = r.randint(1, 6), r.choice([2, 3, 4, 5, -2, -3])
    return dict(prompt="a_{1} = %d, a_{n+1} = %sa_{n} (n = 1, 2, 3, ⋯)으로 정의된 수열은 공비가 ( )인 등비수열이다." % (a1, P(q) if q < 0 else q),
                answer=str(q), accept=[str(q).replace("-", "−")], topic="등비수열의 귀납적 정의", why="a_{n+1} ÷ a_{n} = %d" % q)


def b3(r):
    if r.random() < .5:
        return dict(prompt="모든 자연수 n에 대하여 2a_{n+1} = a_{n} + a_{n+2}를 만족시키는 수열 {a_{n}}은 ( )수열이다.", answer="등차",
                    accept=["등차수열"], topic="이웃한 세 항", why="a_{n+1}은 a_{n}과 a_{n+2}의 등차중항")
    return dict(prompt="모든 자연수 n에 대하여 a_{n+1} − a_{n} = a_{n+2} − a_{n+1}을 만족시키는 수열 {a_{n}}은 ( )수열이다.", answer="등차",
                accept=["등차수열"], topic="이웃한 세 항", why="이웃한 두 항의 차가 일정")


def b4(r):
    if r.random() < .5:
        return dict(prompt="a_{n} ≠ 0이고 모든 자연수 n에 대하여 (a_{n+1})^2 = a_{n}a_{n+2}를 만족시키는 수열 {a_{n}}은 ( )수열이다.", answer="등비",
                    accept=["등비수열"], topic="이웃한 세 항", why="a_{n+1}은 a_{n}과 a_{n+2}의 등비중항")
    return dict(prompt="a_{n} ≠ 0이고 모든 자연수 n에 대하여 a_{n+1} ÷ a_{n} = a_{n+2} ÷ a_{n+1}을 만족시키는 수열 {a_{n}}은 ( )수열이다.", answer="등비",
                accept=["등비수열"], topic="이웃한 세 항", why="이웃한 두 항의 비가 일정")


def b5(r):
    return dict(prompt="a_{n+1} = a_{n} + f(n)이면 n ≥ 2일 때 a_{n} = a_{1} + ∑_{k=1}^{n−1} ( )", answer="f(k)", accept=["f(k)"],
                topic="a_{n+1} = a_{n} + f(n) 꼴", why="a_{n} = a_{1} + f(1) + f(2) + ⋯ + f(n − 1)")


def b6(r):
    return dict(prompt="a_{n+1} = a_{n}f(n)이면 n ≥ 2일 때 a_{n} = a_{1} × f(1) × f(2) × ⋯ × ( )", answer="f(n − 1)", accept=["f(n-1)", "f(n−1)"],
                topic="a_{n+1} = a_{n}f(n) 꼴", why="n − 1개의 식을 변끼리 곱한다")


def b7(r):
    a1, d, t = r.randint(-5, 9), r.choice([x for x in range(-5, 8) if x]), r.randint(4, 6)
    v = terms(a1, lambda x, n: x + d, t)[-1]
    return dict(prompt="a_{1} = %d, a_{n+1} = a_{n} %s일 때 a_{%d} = ( )" % (a1, sg(d), t), answer=str(v), accept=[str(v).replace("-", "−")],
                topic="몇째 항 구하기", why="%d + %d × %s = %d" % (a1, t - 1, P(d), v))


def b8(r):
    a1, q, t = r.randint(1, 5), r.choice([2, 3, -2]), r.randint(4, 5)
    v = terms(a1, lambda x, n: q * x, t)[-1]
    return dict(prompt="a_{1} = %d, a_{n+1} = %sa_{n}일 때 a_{%d} = ( )" % (a1, P(q) if q < 0 else q, t), answer=str(v), accept=[str(v).replace("-", "−")],
                topic="몇째 항 구하기", why="%d × %s^(%d) = %d" % (a1, P(q), t - 1, v))


def b9(r):
    a1, p, q, t = r.randint(1, 4), r.choice([2, 3]), r.choice([-1, 1, 2]), r.choice([4, 5])
    if p == 3:
        t = 4
    seq = terms(a1, lambda x, n: p * x + q, t)
    return dict(prompt="a_{1} = %d, a_{n+1} = %da_{n} %s일 때 a_{%d} = ( )" % (a1, p, sg(q), t), answer=str(seq[-1]),
                topic="몇째 항 구하기", why="차례로 " + ", ".join(map(str, seq)))


def b10(r):
    a1, t = r.randint(1, 5), r.randint(4, 6)
    kind = r.choice(["n", "2n"])
    f = (lambda n: n) if kind == "n" else (lambda n: 2 * n)
    seq = terms(a1, lambda x, n: x + f(n), t)
    return dict(prompt="a_{1} = %d, a_{n+1} = a_{n} + %s일 때 a_{%d} = ( )" % (a1, kind, t), answer=str(seq[-1]),
                topic="a_{n+1} = a_{n} + f(n) 꼴", why="차례로 " + ", ".join(map(str, seq)))


def b11(r):
    return dict(prompt="첫째항과 이웃한 항 사이의 관계식으로 수열을 정의하는 것을 수열의 ( )라 한다.", answer="귀납적 정의",
                accept=["귀납적정의"], topic="귀납적 정의", why="용어")


def b12(r):
    return dict(prompt="수학적 귀납법: 명제 p(n)이 모든 자연수 n에 대하여 성립함을 보이려면 (ⅰ) n = ( )일 때 p(n)이 성립함을 보인다.",
                answer="1", topic="수학적 귀납법", why="첫 단계")


def b13(r):
    return dict(prompt="(ⅱ) n = k일 때 p(n)이 성립한다고 가정하면 n = ( )일 때도 p(n)이 성립함을 보인다.", answer="k + 1",
                accept=["k+1"], topic="수학적 귀납법", why="둘째 단계")


def b14(r):
    kind = r.choice(["odd", "nat", "two"])
    if kind == "odd":
        return dict(prompt="1 + 3 + ⋯ + (2k − 1) = k^2의 양변에 ( )을 더하면 1 + 3 + ⋯ + (2k + 1) = (k + 1)^2",
                    answer="2k + 1", accept=["2k+1", "2(k + 1) − 1"], topic="수학적 귀납법", why="n = k + 1번째 항")
    if kind == "nat":
        return dict(prompt="1 + 2 + ⋯ + k = [[k(k + 1)/2]]의 양변에 ( )을 더하면 1 + 2 + ⋯ + (k + 1) = [[(k + 1)(k + 2)/2]]",
                    answer="k + 1", accept=["k+1"], topic="수학적 귀납법", why="n = k + 1번째 항")
    return dict(prompt="2 + 4 + ⋯ + 2k = k(k + 1)의 양변에 ( )을 더하면 2 + 4 + ⋯ + 2(k + 1) = (k + 1)(k + 2)",
                answer="2(k + 1)", accept=["2k + 2", "2k+2", "2(k+1)"], topic="수학적 귀납법", why="n = k + 1번째 항")


def b15(r):
    m = r.randint(2, 5)
    return dict(prompt="n ≥ %d인 모든 자연수 n에 대하여 명제 p(n)이 성립함을 수학적 귀납법으로 보일 때, (ⅰ)에서는 n = ( )일 때 성립함을 보인다." % m,
                answer=str(m), topic="수학적 귀납법", why="처음 값 n = %d" % m)


# ------------------------------------------------------------------ 서술형 3
def e1(r):
    it = _e1(r)
    it["model"] = it["model"].replace("-", "−")
    for x in it["rubric"] + [{"text": ""}]:
        x["text"] = x["text"].replace("-", "−")
    it["keyPoints"] = [k.replace("-", "−") for k in it["keyPoints"]]
    return it


def _e1(r):
    kind = r.choice(["ap", "gp"])
    if kind == "ap":
        a1, d, t = r.randint(-5, 9), r.choice([x for x in range(-5, 7) if x not in (0, 1, -1)]), r.randint(10, 30)
        seq = terms(a1, lambda x, n: x + d, t)
        c0 = a1 - d
        gen = "%dn" % d if c0 == 0 else "%dn %s" % (d, sg(c0))
        gen = gen.replace("-", "−")
        for n in range(1, t + 1):
            assert seq[n - 1] == d * n + c0
        return dict(prompt="a_{1} = %d, a_{n+1} = a_{n} %s (n = 1, 2, 3, ⋯)으로 정의된 수열 {a_{n}}이 어떤 수열인지 설명하고, 일반항 a_{n}과 a_{%d}의 값을 구하시오." % (a1, sg(d), t),
                    model="a_{n+1} − a_{n} = %s 일정하므로 첫째항 %d, 공차 %d인 등차수열이다. a_{n} = %d + (n − 1) × %s = %s, a_{%d} = %d." % (RO(d), a1, d, a1, P(d), gen, t, seq[-1]),
                    keyPoints=["등차수열(첫째항 %d, 공차 %d)" % (a1, d), "a_{n} = %s" % gen, "a_{%d} = %d" % (t, seq[-1])],
                    rubric=[{"text": "이웃한 항의 차가 %s 일정하여 첫째항 %d, 공차 %d인 등차수열이라고 설명" % (RO(d), a1, d), "points": 2},
                            {"text": "일반항 a_{n} = %s" % gen, "points": 2},
                            {"text": "a_{%d} = %d" % (t, seq[-1]), "points": 1}], h=58)
    a1, q, t = r.randint(1, 5), r.choice([2, 3, -2]), r.randint(5, 8)
    seq = terms(a1, lambda x, n: q * x, t)
    gen = ("%d × " % a1 if a1 != 1 else "") + "%s^(n−1)" % P(q)
    return dict(prompt="a_{1} = %d, a_{n+1} = %sa_{n} (n = 1, 2, 3, ⋯)으로 정의된 수열 {a_{n}}이 어떤 수열인지 설명하고, 일반항 a_{n}과 a_{%d}의 값을 구하시오." % (a1, P(q) if q < 0 else q, t),
                model="a_{n+1} ÷ a_{n} = %s 일정하므로 첫째항 %d, 공비 %d인 등비수열이다. a_{n} = %s, a_{%d} = %d." % (RO(q), a1, q, gen, t, seq[-1]),
                keyPoints=["등비수열(첫째항 %d, 공비 %d)" % (a1, q), "a_{n} = %s" % gen, "a_{%d} = %d" % (t, seq[-1])],
                rubric=[{"text": "이웃한 항의 비가 %s 일정하여 첫째항 %d, 공비 %d인 등비수열이라고 설명" % (RO(q), a1, q), "points": 2},
                        {"text": "일반항 a_{n} = %s" % gen, "points": 2},
                        {"text": "a_{%d} = %d" % (t, seq[-1]), "points": 1}], h=58)


IDS = [  # (등식 글, n항, 합 공식 k, (ⅱ)에서 더한 뒤 정리한 식)
    ("1 + 2 + 3 + ⋯ + n = [[n(n + 1)/2]]", lambda i: F(i), lambda n: F(n * (n + 1), 2), "k + 1", "[[k(k + 1)/2]] + (k + 1) = [[(k + 1)(k + 2)/2]]"),
    ("1 + 3 + 5 + ⋯ + (2n − 1) = n^2", lambda i: F(2 * i - 1), lambda n: F(n * n), "2k + 1", "k^2 + (2k + 1) = (k + 1)^2"),
    ("2 + 4 + 6 + ⋯ + 2n = n(n + 1)", lambda i: F(2 * i), lambda n: F(n * (n + 1)), "2(k + 1)", "k(k + 1) + 2(k + 1) = (k + 1)(k + 2)"),
    ("1 + 2 + 2^2 + ⋯ + 2^(n−1) = 2^n − 1", lambda i: F(2 ** (i - 1)), lambda n: F(2 ** n - 1), "2^k", "2^k − 1 + 2^k = 2^(k+1) − 1"),
    ("1 × 2 + 2 × 3 + ⋯ + n(n + 1) = [[n(n + 1)(n + 2)/3]]", lambda i: F(i * (i + 1)), lambda n: F(n * (n + 1) * (n + 2), 3), "(k + 1)(k + 2)",
     "[[k(k + 1)(k + 2)/3]] + (k + 1)(k + 2) = [[(k + 1)(k + 2)(k + 3)/3]]"),
]
for _t, term, tot, _a, _b in IDS:
    for n in range(1, 15):
        assert sum(term(i) for i in range(1, n + 1)) == tot(n)


def e2(r):
    txt, term, tot, add, after = IDS[r.randrange(len(IDS))]
    addj = add + {"k + 1": "을", "2k + 1": "을", "2(k + 1)": "을", "2^k": "를", "(k + 1)(k + 2)": "를"}[add]
    return dict(prompt="모든 자연수 n에 대하여 등식 %s%s 성립함을 수학적 귀납법으로 증명하시오." % (txt, _iga(txt)),
                model="(ⅰ) n = 1일 때 (좌변) = %s, (우변) = %s 성립. (ⅱ) n = k일 때 성립한다고 가정하고 양변에 %s 더하면 %s. 따라서 n = k + 1일 때도 성립하므로 모든 자연수 n에 대하여 성립한다." % (
                    plain(term(1)), RO(plain(tot(1))), addj, after),
                keyPoints=["n = 1 확인", "n = k 가정", "%s 더함" % add, "n = k + 1 성립"],
                rubric=[{"text": "(ⅰ) n = 1일 때 양변이 %s 같음을 확인" % RO(plain(tot(1))), "points": 1},
                        {"text": "(ⅱ) n = k일 때 성립한다고 가정", "points": 1},
                        {"text": "양변에 %s 더해 정리: %s" % (addj, after), "points": 2},
                        {"text": "n = k + 1일 때도 성립하므로 모든 자연수에서 성립한다고 결론", "points": 1}], h=70)


def e3(r):
    a1, t = r.randint(1, 6), r.randint(6, 12)
    seq = terms(F(a1), lambda x, n: x * F(n + 1, n), t)
    for n in range(1, t + 1):
        assert seq[n - 1] == a1 * n
    return dict(prompt="a_{1} = %d, a_{n+1} = [[n + 1/n]]a_{n} (n = 1, 2, 3, ⋯)으로 정의된 수열 {a_{n}}에서 a_{%d}의 값을 구하는 과정을 설명하시오." % (a1, t),
                model="n에 1, 2, ⋯, %s 넣은 식을 변끼리 곱하면 a_{%d} = a_{1} × [[2/1]] × [[3/2]] × ⋯ × [[%d/%d]] = %d × %d = %d (분자·분모가 서로 약분됨)." % (J(t - 1, "을를"), t, t, t - 1, a1, t, a1 * t),
                keyPoints=["변끼리 곱함", "약분되어 %d배" % t, "a_{%d} = %d" % (t, a1 * t)],
                rubric=[{"text": "a_{%d} = a_{1} × [[2/1]] × [[3/2]] × ⋯ × [[%d/%d]] 처럼 곱으로 나타냄(차례로 구해도 인정)" % (t, t, t - 1), "points": 2},
                        {"text": "분자와 분모가 약분되어 a_{1} × %s 됨을 보임" % J(t, "이가"), "points": 2},
                        {"text": "a_{%d} = %d" % (t, a1 * t), "points": 1}], h=58)


if __name__ == "__main__":

    
    def _uminus(g):
        """X r2: 학생이 보는 글(prompt·choices·box)의 ASCII '-' (숫자·문자 앞) → '−'. 난수 소비 그대로."""
        import re as _re
        fx = lambda t: _re.sub(r"(?<![A-Za-z])-(?=[\d(a-z\[√])", "−", t) if isinstance(t, str) else t
        def w(r):
            it = g(r)
            for key in ("prompt", "label"):
                if key in it: it[key] = fx(it[key])
            if it.get("choices"): it["choices"] = [fx(c) for c in it["choices"]]
            if it.get("box") and it["box"].get("lines"): it["box"]["lines"] = [fx(l) for l in it["box"]["lines"]]
            return it
        return w
    run_concept(META, [_uminus(g) for g in [b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15]], [e1, e2, e3])
