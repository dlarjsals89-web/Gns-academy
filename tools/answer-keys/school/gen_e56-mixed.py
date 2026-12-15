#!/usr/bin/env python3
"""초5-01 자연수의 혼합 계산 — ③ 응용·심화 학교 시험형 20회 (출제팀 3)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from t3_e5util import *

META = dict(unit="e56-mixed", tag="초5-01", title="자연수의 혼합 계산", grade="초5")


def fill(r, tmpl, rng, ok=lambda s, v: True, tries=4000):
    """틀(tmpl)의 {a}{b}… 에 범위 안 수를 넣어 초등 계산이 되는 식을 만든다."""
    for _ in range(tries):
        vals = {k: r.randint(*v) for k, v in rng.items()}
        s = tmpl.format(**vals)
        v = ev(s)
        if v is not None and v > 0 and ok(s, v):
            return s, v, vals
    raise RuntimeError("식을 못 만듦: " + tmpl)


def calc_mc(r, tmpls, topic, level, head="다음을 계산하면?"):
    tmpl, rng = r.choice(tmpls)
    s, v, _ = fill(r, tmpl, rng, ok=lambda s, v: (ev(s, "lr") not in (None, v)) or (ev_np(s) not in (None, v)))
    wrong = [ev(s, "lr"), ev_np(s), v + 10, v - 10, v + 1, v - 1, v + 2]
    wrong = [w for w in wrong if w is not None]
    ch, a = mc(r, v, wrong, lo=0)
    why = "괄호 안 → 곱셈·나눗셈 → 덧셈·뺄셈 순서로 계산하면 %d." % v
    if ev(s, "lr") not in (None, v):
        why += " (앞에서부터 차례로 계산하면 틀린 값 %d.)" % ev(s, "lr")
    return dict(type="mc", prompt=head + "\n" + s, choices=ch, answer=a, why=why, topic=topic, level=level)


def q1(r):
    return calc_mc(r, [("{a} − ({b} + {c})", dict(a=(50, 99), b=(10, 30), c=(5, 25))),
                       ("{a} − ({b} − {c}) + {d}", dict(a=(40, 90), b=(20, 40), c=(5, 19), d=(5, 30))),
                       ("{a} + {b} − ({c} + {d})", dict(a=(20, 60), b=(15, 45), c=(10, 30), d=(5, 20)))],
                   "덧셈·뺄셈이 섞인 식", "하")


def q2(r):
    return calc_mc(r, [("{a} ÷ ({b} × {c})", dict(a=(24, 144), b=(2, 6), c=(2, 6))),
                       ("{a} × {b} ÷ ({c} × {d})", dict(a=(6, 36), b=(2, 9), c=(2, 6), d=(2, 4))),
                       ("{a} ÷ ({b} × {c}) × {d}", dict(a=(24, 144), b=(2, 6), c=(2, 6), d=(2, 9)))],
                   "곱셈·나눗셈이 섞인 식", "하")


def order_value(vals, ops, i, order):
    """order 순서대로 (그 기호 양옆의 덩어리를 묶어) 계산한 값 — 괄호(i번 기호)를 무시한 순서면 다른 값이 나온다"""
    grp = [[k, k, float(vals[k])] for k in range(len(vals))]   # [왼쪽 끝, 오른쪽 끝, 값]
    for k in order:
        a = next(g for g in grp if g[1] == k); b = next(g for g in grp if g[0] == k + 1)
        x, y = a[2], b[2]
        v = x + y if ops[k] == "+" else x - y if ops[k] == "−" else x * y if ops[k] == "×" else x / y
        grp = [g for g in grp if g is not a and g is not b] + [[a[0], b[1], v]]
    return grp[0][2]


def order_valid(ops, i, order, canon):
    """order 가 수학적으로도 맞는 계산 순서인가(임의의 수로 계산해 기준 순서와 값이 같은지) — 그런 순서는 오답 보기로 쓰지 않는다"""
    rr = random.Random(7)
    for _ in range(4):
        vals = [rr.uniform(1.5, 9.5) for _ in range(len(ops) + 1)]
        if abs(order_value(vals, ops, i, order) - order_value(vals, ops, i, canon)) > 1e-7:
            return False
    return True


def q3(r):
    """계산 순서 — 연산 기호에 ㉠~㉤를 붙이고 순서를 고른다"""
    M = "㉠㉡㉢㉣㉤"
    for _ in range(4000):
        nums = [r.randint(2, 30) for _ in range(6)]
        ops = [r.choice("+−×÷") for _ in range(5)]
        if not any(o in "×÷" for o in ops) or not any(o in "+−" for o in ops):
            continue
        i = r.randint(0, 3)                     # 괄호: nums[i] ~ nums[i+1]
        if ops[i] in "×÷":
            continue
        def build(lab):
            parts = [str(n) for n in nums]
            parts[i] = "(" + parts[i]; parts[i + 1] += ")"
            s = parts[0]
            for k in range(5):
                s += " " + ops[k] + ("^(%s)" % M[k] if lab else "") + " " + parts[k + 1]
            return s
        s = build(False)
        v = ev(s)
        if v is None or v <= 0:
            continue
        key = lambda k: (0 if k == i else 1, 0 if ops[k] in "×÷" else 1, k)
        order = sorted(range(5), key=key)
        lr = list(range(5))
        par_lr = [i] + [k for k in range(5) if k != i]
        no_par = sorted(range(5), key=lambda k: (0 if ops[k] in "×÷" else 1, k))
        sw = order[:]; j = r.randint(1, 3); sw[j], sw[j + 1] = sw[j + 1], sw[j]
        cand = [lr, par_lr, no_par, sw, order[::-1]]
        perms = list(itertools.permutations(range(5))); r.shuffle(perms)
        cand += [list(p) for p in perms[:30]]
        fmt = lambda o: " → ".join(M[k] for k in o)
        ans = fmt(order)
        assert abs(order_value(nums, ops, i, order) - v) < 1e-7
        wrong = [fmt(c) for c in cand if c != order and not order_valid(ops, i, c, order)]   # 값이 같아지는 다른 순서는 보기에서 뺀다
        ch, a = shuffled(r, ans, wrong)
        return dict(type="mc", prompt="다음 식을 계산하는 순서를 바르게 나타낸 것은?\n" + build(True),
                    choices=ch, answer=a, why="괄호 안 → 곱셈·나눗셈(앞에서부터) → 덧셈·뺄셈(앞에서부터): %s. 값은 %d." % (ans, v),
                    topic="혼합 계산의 순서", level="하")
    raise RuntimeError("q3")


def q4(r):
    return calc_mc(r, [("{a} + {b} × {c} − {d} ÷ {e}", dict(a=(10, 50), b=(2, 9), c=(3, 12), d=(12, 72), e=(2, 6))),
                       ("{a} × {b} − {c} ÷ {d} + {e}", dict(a=(3, 12), b=(4, 9), c=(12, 60), d=(2, 6), e=(5, 30))),
                       ("({a} + {b}) × {c} − {d} ÷ {e}", dict(a=(3, 15), b=(2, 10), c=(2, 6), d=(12, 72), e=(2, 6))),
                       ("{a} − {b} × ({c} − {d}) ÷ {e}", dict(a=(40, 99), b=(2, 9), c=(8, 20), d=(1, 7), e=(2, 6)))],
                   "덧셈·뺄셈·곱셈·나눗셈이 섞인 식", "하")


SHOP = [("연필", "자루"), ("공책", "권"), ("지우개", "개"), ("볼펜", "자루"), ("색연필", "자루")]


def q5(r):
    while True:
        (n1, u1), (n2, u2) = r.sample(SHOP, 2)
        a, c = r.randrange(300, 1300, 100), r.randrange(200, 1000, 100)
        b, d = r.randint(2, 6), r.randint(2, 5)
        e = r.choice([5000, 10000])
        tot = a * b + c * d
        if a != c and tot < e and tot > e // 3:
            break
    ans = e - tot
    s = "%d − (%d × %d + %d × %d)" % (e, a, b, c, d)
    assert ev(s) == ans
    wrong = [e - a * b + c * d, e - (a + c) * (b + d), tot, ans + 100, ans - 100, ans + 1000, ans + 200, ans + 500, ans + 300]
    wrong = [w for w in wrong if 0 < w < e]
    ch, an = mc(r, ans, wrong, lo=0)
    prompt = ("한 %s에 %d원인 %s %s 한 %s에 %d원인 %s %s 사고 %d원을 냈습니다. 받아야 할 거스름돈은 얼마입니까?"
              % (u1, a, n1, jo("%d%s" % (b, u1), "와"), u2, c, n2, jo("%d%s" % (d, u2), "를"), e))
    return dict(type="mc", prompt=prompt, choices=[x + "원" for x in ch], answer=an,
                why="%s = %d(원)." % (s, ans), topic="혼합 계산의 활용", level="중")


def q6(r):
    """계산 결과가 가장 큰(작은) 식"""
    T = ["{p} + {q} × {s}", "({p} + {q}) × {s}", "{p} × {q} + {s}", "{p} × ({q} + {s})", "{p} × {q} − {s}",
         "{p} × ({q} − {s})", "({p} − {q}) × {s}", "{p} − {q} + {s}", "{p} + {q} − {s}", "{p} − ({q} + {s})"]
    while True:
        p, q, s = r.randint(5, 20), r.randint(3, 12), r.randint(2, 9)
        pool = [t.format(p=p, q=q, s=s) for t in T]
        good = [(e, ev(e)) for e in pool if ev(e) is not None]
        r.shuffle(good)
        pick, seen = [], set()
        for e, v in good:
            if v not in seen:
                seen.add(v); pick.append((e, v))
        if len(pick) >= 5:
            pick = pick[:5]
            break
    big = r.choice(["큰", "작은"])
    tgt = (max if big == "큰" else min)(pick, key=lambda x: x[1])
    ch = [e for e, _ in pick]
    return dict(type="mc", prompt="다음 중 계산 결과가 가장 %s 것은?" % big, choices=ch, answer=str(ch.index(tgt[0]) + 1),
                why=" / ".join("%s = %d" % (e, v) for e, v in pick) + ".", topic="계산 결과 비교", level="중")


def q7(r):
    """□ 안에 알맞은 수"""
    forms = [("□ × {a} + {b} = {c}", lambda x, a, b: "%d × %d + %d" % (x, a, b), lambda x, a, b: [(x * a + b + b) // a if (x * a + 2 * b) % a == 0 else x * a, x + b, (x * a + b) // a if (x * a + b) % a == 0 else x * 2]),
             ("({a} + □) ÷ {b} = {c}", lambda x, a, b: "(%d + %d) ÷ %d" % (a, x, b), lambda x, a, b: [x + 2 * a, x * b, x + a]),
             ("{a} − □ ÷ {b} = {c}", lambda x, a, b: "%d − %d ÷ %d" % (a, x, b), lambda x, a, b: [x // b if x % b == 0 else x + b, x + b, x - b]),
             ("(□ − {a}) × {b} = {c}", lambda x, a, b: "(%d − %d) × %d" % (x, a, b), lambda x, a, b: [x - 2 * a, x + b, x - a])]
    name, mk, wr = r.choice(forms)
    for _ in range(4000):
        x, a, b = r.randint(4, 40), r.randint(3, 30), r.randint(2, 9)
        c = ev(mk(x, a, b))
        if c is None or c <= 0:
            continue
        # □의 값이 하나뿐인지 전수 확인
        sols = [y for y in range(0, 400) if ev(mk(y, a, b)) == c]
        if sols == [x]:
            break
    else:
        raise RuntimeError("q7")
    wrong = [w for w in wr(x, a, b) if w > 0] + [x + 1, x - 1, x + 2]
    ch, an = mc(r, x, wrong, lo=0)
    return dict(type="mc", prompt="□ 안에 알맞은 수는?\n" + name.format(a=a, b=b, c=c), choices=ch, answer=an,
                why="거꾸로 생각하면 □ = %d. (확인: %s = %d)" % (x, mk(x, a, b), c), topic="□ 안의 수 구하기", level="중")


def q8(r):
    """괄호로 한 번 묶어 식이 성립하게"""
    for _ in range(4000):
        nums = [r.randint(2, 12) for _ in range(5)]
        ops = r.choice([["×", "+", "−", "÷"], ["+", "×", "−", "÷"], ["×", "−", "+", "÷"], ["−", "×", "+", "÷"], ["+", "÷", "×", "−"], ["×", "+", "÷", "−"]])
        def build(i, j):
            parts = [str(n) for n in nums]
            if i is not None:
                parts[i] = "(" + parts[i]; parts[j] = parts[j] + ")"
            s = parts[0]
            for k in range(4):
                s += " " + ops[k] + " " + parts[k + 1]
            return s
        base = ev(build(None, None))
        opts = {}
        for i in range(5):
            for j in range(i + 1, 5):
                if (i, j) == (0, 4):
                    continue
                e = build(i, j); v = ev(e)
                if v is not None and v > 0 and v != base:
                    opts.setdefault(v, []).append(e)
        uniq = [(v, es[0]) for v, es in opts.items() if len(es) == 1]
        if len(uniq) >= 1 and len(opts) >= 5:
            v, e = r.choice(uniq)
            others = [es[0] for w, es in opts.items() if w != v]
            r.shuffle(others)
            ch, an = shuffled(r, e, others[:4])
            # 정답 하나뿐: 보기 중 값이 v 인 것은 e 뿐
            assert sum(1 for c in ch if ev(c) == v) == 1
            return dict(type="mc", prompt="다음 식이 성립하도록 ( )로 한 번 묶은 것은?\n%s = %d" % (build(None, None), v),
                        choices=ch, answer=an, why="%s = %d." % (e, v), topic="괄호의 위치", level="중")
    raise RuntimeError("q8")


def q9(r):
    """약속 기호"""
    rules = [("가 × 나 − (가 + 나)", lambda x, y: "%d × %d − (%d + %d)" % (x, y, x, y)),
             ("(가 + 나) × 나 − 가", lambda x, y: "(%d + %d) × %d − %d" % (x, y, y, x)),
             ("가 × 2 + 나 × 3", lambda x, y: "%d × 2 + %d × 3" % (x, y)),
             ("(가 − 나) × 가 + 나", lambda x, y: "(%d − %d) × %d + %d" % (x, y, x, y))]
    sym = r.choice(["◆", "★", "●", "▲"])
    rule, f = r.choice(rules)
    for _ in range(4000):
        x, y, z = r.randint(2, 9), r.randint(2, 9), r.randint(2, 6)
        if r.random() < 0.5:
            u = ev(f(x, y)); w = ev(f(u, z)) if u is not None else None
            shape = "(%d %s %d) %s %d" % (x, sym, y, sym, z)
            alt = ev(f(x, ev(f(y, z)))) if ev(f(y, z)) is not None else None
        else:
            u = ev(f(y, z)); w = ev(f(x, u)) if u is not None else None
            shape = "%d %s (%d %s %d)" % (x, sym, y, sym, z)
            alt = ev(f(ev(f(x, y)), z)) if ev(f(x, y)) is not None else None
        if u is not None and w is not None and 0 < w < 1000 and u > 0:
            break
    wrong = [u, w + 1, w - 1, w + 10, w - 10] if alt in (None, w) else [alt, u, w + 1, w - 1, w + 10]
    ch, an = mc(r, w, wrong, lo=0)
    return dict(type="mc", prompt="기호 %s를 다음과 같이 약속할 때, %s의 값은?" % (sym, shape),
                box={"title": "약속", "lines": ["가 %s 나 = %s" % (sym, rule)]}, choices=ch, answer=an,
                why="괄호 안의 약속을 먼저 계산하면 %d, 그다음 약속을 계산하면 %d." % (u, w), topic="약속에 따라 계산하기", level="상")


def q10(r):
    """□ 안에 들어갈 수 있는 가장 큰 자연수"""
    forms = [("{a} − □ × {b} > {c}", lambda x, a, b: "%d − %d × %d" % (a, x, b), ">"),
             ("(□ + {a}) × {b} < {c}", lambda x, a, b: "(%d + %d) × %d" % (x, a, b), "<"),
             ("{a} + □ × {b} < {c}", lambda x, a, b: "%d + %d × %d" % (a, x, b), "<")]
    name, mk, cmp = r.choice(forms)
    for _ in range(4000):
        a, b = r.randint(20, 90), r.randint(3, 9)
        c = r.randint(30, 150)
        good = [x for x in range(1, 300) if ev(mk(x, a, b)) is not None and ((ev(mk(x, a, b)) > c) if cmp == ">" else (ev(mk(x, a, b)) < c))]
        if good and 3 <= max(good) <= 25 and good == list(range(1, max(good) + 1)) and (c - (a if cmp != ">" else 0)) % b != 0:
            break
    else:
        raise RuntimeError("q10")
    ans = max(good)
    ch, an = mc(r, ans, [ans + 1, ans - 1, ans + 2, ans - 2], lo=0)
    return dict(type="mc", prompt="□ 안에 들어갈 수 있는 자연수 중에서 가장 큰 수는?\n" + name.format(a=a, b=b, c=c), choices=ch, answer=an,
                why="□ = %d일 때 %s = %d, □ = %d일 때 %s = %s이므로 가장 큰 수는 %d." % (ans, mk(ans, a, b), ev(mk(ans, a, b)), ans + 1, mk(ans + 1, a, b),
                                                                         ev(mk(ans + 1, a, b)) if ev(mk(ans + 1, a, b)) is not None else "계산할 수 없음", ans),
                topic="혼합 계산과 수의 범위", level="상")


def q11(r):
    """책 읽기 — (N − a × b) ÷ c"""
    while True:
        a, b, c = r.randint(8, 25), r.randint(3, 7), r.randint(2, 6)
        x = r.randint(10, 40)
        N = a * b + c * x
        if x != a and N < 300:
            break
    s = "(%d − %d × %d) ÷ %d" % (N, a, b, c)
    assert ev(s) == x
    wrong = [ev("%d − %d × %d ÷ %d" % (N, a, b, c)), (N - a) * b // c if ((N - a) * b) % c == 0 else None, (N - a * b), x + 2, x - 2, x + 5]
    wrong = [w for w in wrong if w is not None and w > 0]
    ch, an = mc(r, x, wrong, lo=0)
    prompt = ("%d쪽짜리 동화책을 하루에 %d쪽씩 %d일 동안 읽고, 나머지는 %d일 동안 매일 똑같은 쪽수씩 읽어 모두 읽었습니다. "
              "나머지를 읽은 %d일 동안 하루에 몇 쪽씩 읽었습니까?") % (N, a, b, c, c)
    return dict(type="mc", prompt=prompt, choices=[str(v) + "쪽" for v in ch], answer=an,
                why="%s = %d(쪽)." % (s, x), topic="혼합 계산의 활용", level="상")


def q12(r):
    """버스 대여료 나누어 내기 — (a + b × n) ÷ n"""
    while True:
        n = r.choice([8, 10, 12, 15, 16, 20, 24, 25, 30])
        a = r.randrange(40000, 160001, 10000)
        b = r.randrange(1000, 6001, 500)
        if a % n == 0 and (a // n) % 100 == 0:
            break
    ans = (a + b * n) // n
    s = "(%d + %d × %d) ÷ %d" % (a, b, n, n)
    assert ev(s) == ans == a // n + b
    wrong = [a + b * n, (a + b) // n if (a + b) % n == 0 else a // n, a // n, a + b, ans + 1000, ans - 500]
    ch, an = mc(r, ans, [w for w in wrong if w > 0], lo=0)
    prompt = ("학생 %d명이 체험 학습을 가려고 합니다. 버스 대여료 %d원과 한 사람당 %d원인 입장료를 모두 합한 금액을 %d명이 똑같이 나누어 낸다면, "
              "한 사람이 내야 할 돈은 얼마입니까?") % (n, a, b, n)
    return dict(type="mc", prompt=prompt, choices=[x + "원" for x in ch], answer=an,
                why="%s = %d(원)." % (s, ans), topic="혼합 계산의 활용", level="상")


def s13(r):
    tmpl, rng = r.choice([("{e} + {a} ÷ ({b} − {c}) × {d} − {f}", dict(a=(24, 96), b=(5, 12), c=(1, 4), d=(2, 6), e=(5, 30), f=(3, 20))),
                          ("{a} + ({b} + {c}) × {d} − {e} ÷ {f}", dict(a=(10, 50), b=(3, 15), c=(2, 9), d=(2, 5), e=(20, 90), f=(2, 9))),
                          ("{e} + ({a} − {b}) × {c} ÷ {d}", dict(a=(20, 60), b=(2, 15), c=(2, 9), d=(2, 6), e=(5, 40)))])
    s, v, _ = fill(r, tmpl, rng)
    return dict(type="short", prompt="다음을 계산하시오.\n" + s, answer=str(v), accept=[str(v)],
                why="괄호 안 → 곱셈·나눗셈(앞에서부터) → 덧셈·뺄셈(앞에서부터) 순서로 계산하면 %d." % v, topic="혼합 계산", level="중")


STORIES = [("색종이", "장", "색종이가 한 묶음에 {a}장씩 {b}묶음 있습니다. 이것을 {c}명이 똑같이 나누어 가진 후 한 사람이 {d}장씩 사용했습니다", "한 사람에게 남은 색종이는 몇 장"),
           ("구슬", "개", "구슬이 한 상자에 {a}개씩 {b}상자 있습니다. 이것을 {c}명이 똑같이 나누어 가진 후 한 사람이 {d}개씩 동생에게 주었습니다", "한 사람에게 남은 구슬은 몇 개"),
           ("사탕", "개", "사탕이 한 봉지에 {a}개씩 {b}봉지 있습니다. 이것을 {c}모둠이 똑같이 나누어 가진 후 모둠마다 {d}개씩 먹었습니다", "한 모둠에 남은 사탕은 몇 개")]


def s14(r):
    name, u, story, ask = r.choice(STORIES)
    while True:
        a, b, c = r.randint(12, 30), r.randint(3, 8), r.randint(3, 9)
        if (a * b) % c == 0 and a % c != 0 and b % c != 0 and a * b // c >= 8:
            d = r.randint(3, a * b // c - 3)
            break
    s = "%d × %d ÷ %d − %d" % (a, b, c, d)
    ans = ev(s)
    assert ans == a * b // c - d and ans > 0
    prompt = (story.format(a=a, b=b, c=c, d=d) + ". " + ask + "인지 하나의 식으로 나타내어 답을 구하시오. (풀이 과정을 쓰시오.)")
    model = "전체 %s: %d × %d = %d(%s), 똑같이 나눈 몫: %d ÷ %d = %d(%s), 남은 %s: %d − %d = %d(%s). 하나의 식: %s = %d" % (
        name, a, b, a * b, u, a * b, c, a * b // c, u, name, a * b // c, d, ans, u, s, ans)
    return dict(type="essay", prompt=prompt, answer="%s = %d, %d%s" % (s, ans, ans, u), h=48, model=model,
                keyPoints=["하나의 식 " + s, "계산 순서", "답 %d%s" % (ans, u)],
                rubric=[{"text": "하나의 식 %s (또는 같은 뜻의 식)을 세움" % s, "points": 4},
                        {"text": "계산 순서에 맞게 계산함 (%d × %d = %d, %d ÷ %d = %d)" % (a, b, a * b, a * b, c, a * b // c), "points": 2},
                        {"text": "답 %d%s" % (ans, u), "points": 2}],
                topic="혼합 계산의 활용(식 세우기)", level="중상")


def s15(r):
    """잘못 계산한 어떤 수"""
    kinds = [("더한 후 {b}로 나누어야", "뺀 후 {b}를 곱했더니", lambda x, a, b: "(%d − %d) × %d" % (x, a, b), lambda x, a, b: "(%d + %d) ÷ %d" % (x, a, b), "(□ − {a}) × {b} = {c}", "(□ + {a}) ÷ {b}"),
             ("뺀 후 {b}를 곱해야", "더한 후 {b}로 나누었더니", lambda x, a, b: "(%d + %d) ÷ %d" % (x, a, b), lambda x, a, b: "(%d − %d) × %d" % (x, a, b), "(□ + {a}) ÷ {b} = {c}", "(□ − {a}) × {b}")]
    right, wrongdo, mkw, mkr, eqw, eqr = r.choice(kinds)
    for _ in range(4000):
        x, a, b = r.randint(10, 80), r.randint(2, 15), r.randint(2, 9)
        c, ans = ev(mkw(x, a, b)), ev(mkr(x, a, b))
        if c and ans and c > 0 and ans > 0 and [y for y in range(0, 1000) if ev(mkw(y, a, b)) == c] == [x]:
            break
    else:
        raise RuntimeError("s15")
    fb = lambda t: t.replace("{b}로", jo(b, "로")).replace("{b}를", jo(b, "를"))
    prompt = ("어떤 수에" + ("서" if right.startswith("뺀") else "") + " %s %s 할 것을 잘못하여 %s %s %s 되었습니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n"
              "(1) 어떤 수를 구하시오.\n(2) 바르게 계산한 값을 구하시오.") % (jo(a, "를"), fb(right), jo(a, "를"), fb(wrongdo), jo(c, "가"))
    model = "(1) 어떤 수를 □라 하면 %s, □ = %d. (2) %s = %d." % (eqw.format(a=a, b=b, c=c), x, mkr(x, a, b), ans)
    return dict(type="essay", prompt=prompt, answer="(1) %d (2) %d" % (x, ans), h=56, model=model,
                keyPoints=["잘못 계산한 식 " + eqw.format(a=a, b=b, c=c), "어떤 수 %d" % x, "바른 식 " + mkr(x, a, b), "답 %d" % ans],
                rubric=[{"text": "잘못 계산한 식을 세움: %s" % eqw.format(a=a, b=b, c=c), "points": 3},
                        {"text": "(1) 어떤 수 %d" % x, "points": 3},
                        {"text": "바르게 계산하는 식을 세움: %s" % mkr(x, a, b), "points": 2},
                        {"text": "(2) %d" % ans, "points": 2}],
                topic="잘못 계산한 식", level="상")


def s16(r):
    """수 카드 4장 → 계산 결과가 가장 큰 값·가장 작은 값"""
    T = ["({0} + {1}) × {2} − {3}", "{0} × ({1} − {2}) + {3}", "{0} × {1} − {2} × {3}", "({0} + {1}) × ({2} − {3})"]
    for _ in range(400):
        t = r.choice(T)
        cards = sorted(r.sample(range(1, 10), 4))
        vals = {}
        for p in itertools.permutations(cards):
            e = t.format(*p)
            v = ev(e)
            if v is not None:
                vals.setdefault(v, []).append(e)
        if len(vals) >= 6:
            break
    mx, mn = max(vals), min(vals)
    # 검산: 자연수 결과만 따로 전수 조사
    assert mx == max(ev(t.format(*p)) for p in itertools.permutations(cards) if ev(t.format(*p)) is not None)
    shape = t.format("□", "□", "□", "□")
    em, en = vals[mx][0], vals[mn][0]
    prompt = ("수 카드 %s □ 안에 한 번씩 모두 넣어 다음 식을 만들려고 합니다. 다음 물음에 답하시오. (풀이 과정을 쓰시오.)\n%s\n"
              "(1) 계산 결과가 가장 클 때의 식을 쓰고, 그 값을 구하시오.\n(2) 계산 결과가 가장 작을 때의 식을 쓰고, 그 값을 구하시오. (단, 계산 중에 0보다 작은 수가 나오면 안 됩니다.)") % (
        jo(", ".join(map(str, cards)), "를"), shape)
    top = sorted(vals, reverse=True)[:3]; bot = sorted(vals)[:3]
    cmp_ = lambda vs: ", ".join("%s = %d" % (vals[x][0], x) for x in vs)
    model = ("(1) 곱해지는 수는 크게, 빼는 수는 작게 놓은 경우들을 비교한다: %s → 가장 큰 값은 %s = %d. "
             "(2) 곱해지는 수(또는 괄호 안의 차)는 작게 놓은 경우들을 비교한다: %s → 가장 작은 값은 %s = %d." % (cmp_(top), em, mx, cmp_(bot), en, mn))
    if len(vals[mx]) > 1 or len(vals[mn]) > 1:
        model += " (값이 같은 다른 식도 정답으로 인정)"
    return dict(type="essay", prompt=prompt, answer="(1) %s = %d (2) %s = %d" % (em, mx, en, mn), h=64, model=model,
                keyPoints=["(1) 식 %s" % em, "(1) 값 %d" % mx, "(2) 식 %s" % en, "(2) 값 %d" % mn],
                rubric=[{"text": "(1) 가장 큰 값이 되는 식 %s (같은 값이 되는 식 인정)" % em, "points": 4},
                        {"text": "(1) 가장 큰 값 %d" % mx, "points": 3},
                        {"text": "(2) 가장 작은 값이 되는 식 %s (같은 값이 되는 식 인정)" % en, "points": 4},
                        {"text": "(2) 가장 작은 값 %d" % mn, "points": 3}],
                topic="수 카드로 식 만들기", level="최상")


# ---- 정답 번호 쏠림 막기 (2라운드 교차 검토에서 넣음; common.py 는 그대로) ----
# ① 수 보기: 오답 후보 뒤에 '정답 ± 같은 간격' 값을 양쪽으로 보태 정답이 ①~⑤ 어디에나 놓일 수 있게 한다(앞의 실수 유형 오답이 먼저 쓰인다).
# ② 문항을 다시 뽑아(같은 r) 단원 전체에서 ①~⑤ 가 고르게 나오게 한다.
_mc_common = mc


def mc(r, ans, wrong, **kw):
    wrong = list(wrong)
    if isinstance(ans, (int, F)) and not isinstance(ans, bool) and not kw.get("keep_order"):
        nums = [w for w in wrong if isinstance(w, (int, F)) and not isinstance(w, bool) and w != ans]
        step = min([abs(w - ans) for w in nums] or [1])
        wrong += [c for k in range(1, 5) for c in (ans - step * k, ans + step * k) if c > 0]
    return _mc_common(r, ans, wrong, **kw)


_POS = [0] * 5


def _even(f):
    def g(r):
        for _try in range(200):
            it = f(r)
            if it.get("type") != "mc":
                return it
            a = int(it["answer"]) - 1
            if _POS[a] <= min(_POS) + 1:
                break
        _POS[a] += 1
        return it
    g.__name__ = f.__name__
    return g



GEN = [q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12, s13, s14, s15, s16]
if __name__ == "__main__":
    run(META, [_even(f) for f in GEN])
