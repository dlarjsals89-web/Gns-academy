#!/usr/bin/env python3
"""초6-12 「공간과 입체」(e56-cube) ① 개념 — 빈칸 15 + 서술형 3, 20회 (2층 초등팀, 2026-12-22 새 소단원).
범위(2022 개정 초6-2): 쌓기나무로 쌓은 모양을 위·앞·옆에서 본 모양, 쌓기나무의 개수(위에서 본 모양에 수 쓰기), 층별로 나타낸 모양, 여러 가지 모양 만들기.
① 개념 시험지는 그림을 넣을 수 없어 쌓은 높이를 글로 알려 주고 묻는다(그림 문제는 ③ 응용).
정답은 높이 표를 3차원 칸 집합으로 바꿔 e_el_lib 의 front·side·layer·total 로 전수 계산한다."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_common import run_concept
from e56_util import jo
from e_el_lib import cubes, total, front, side, layer, layer_counts, polycubes

META = dict(unit="e56-cube", tag="초6-12", title="공간과 입체", grade="초6")
A = lambda n: ["%d개" % n]


def heights(r, k, hmax=3):
    while True:
        hs = [r.randint(1, hmax) for _ in range(k)]
        if max(hs) >= 2 and len(set(hs)) >= 2:
            return hs


def b1(r):
    v = r.randint(0, 2)
    if v == 0:
        return dict(prompt="쌓은 모양을 ( )에서 본 모양은 1층의 쌓기나무 자리와 같습니다. (위, 앞, 옆 중)", answer="위", accept=["위쪽"], topic="위에서 본 모양")
    n = r.randint(4, 9)
    if v == 1:
        return dict(prompt="위에서 본 모양이 %d칸이면 1층에 놓인 쌓기나무는 ( )개입니다." % n, answer=str(n), accept=A(n), topic="위에서 본 모양",
                    why="위에서 본 모양의 칸 수 = 1층에 놓인 쌓기나무의 수.")
    return dict(prompt="1층에 놓인 쌓기나무가 %d개이면 위에서 본 모양은 ( )칸입니다." % n, answer=str(n), accept=["%d칸" % n], topic="위에서 본 모양",
                why="위에서 본 모양의 칸 수 = 1층에 놓인 쌓기나무의 수.")


def b2(r):
    hs = heights(r, r.randint(4, 6))
    hm = [hs]
    return dict(prompt="위에서 본 모양에 쓴 수가 %s이면 쌓기나무는 모두 ( )개입니다." % ", ".join(map(str, hs)), answer=str(total(hm)), accept=A(total(hm)),
                topic="위에서 본 모양에 수 쓰기", why=" + ".join(map(str, hs)) + " = %d." % total(hm))


def stack(r):
    """1층 ≥ 2층 ≥ 3층 인 층별 개수 (실제 높이 표에서 뽑는다)."""
    hs = heights(r, r.randint(4, 7))
    if max(hs) < 3:
        hs[0] = 3
    return hs, layer_counts([hs])


def b3(r):
    hs, lc = stack(r)
    assert sum(lc) == sum(hs)
    return dict(prompt="1층에 %d개, 2층에 %d개, 3층에 %d개를 쌓았습니다. 쌓기나무는 모두 ( )개입니다." % tuple(lc), answer=str(sum(lc)), accept=A(sum(lc)),
                topic="층별로 나타낸 모양", why="%d + %d + %d = %d." % (lc[0], lc[1], lc[2], sum(lc)))


def b4(r):
    hs = heights(r, 3)
    ans = side([hs])
    assert len(ans) == 1
    return dict(prompt="옆으로 한 줄로 쌓아 앞에서 보면 %d층, %d층, %d층입니다. 옆에서 보면 ( )층입니다." % tuple(hs), answer=str(ans[0]),
                accept=["%d층" % ans[0]], topic="옆에서 본 모양", why="옆에서 보면 가장 높은 %d층만큼 보인다." % ans[0])


def b5(r):
    hs = heights(r, r.randint(4, 6))
    k = r.choice([2, 2, 3]) if max(hs) >= 3 else 2
    n = len(layer([hs], k))
    assert n == sum(1 for h in hs if h >= k)
    return dict(prompt="각 자리에 쓴 수가 %s일 때 %d층에 놓인 쌓기나무는 ( )개입니다." % (", ".join(map(str, hs)), k), answer=str(n), accept=A(n),
                topic="층별 쌓기나무의 수", why="%d 이상인 수가 쓰인 자리의 수 = %d." % (k, n))


def b6(r):
    hs = heights(r, r.randint(4, 6))
    lc = layer_counts([hs])
    return dict(prompt="각 자리에 쓴 수가 %s이면 이 모양은 ( )층까지 쌓은 모양입니다." % ", ".join(map(str, hs)), answer=str(len(lc)), accept=["%d층" % len(lc)],
                topic="가장 높은 층", why="가장 큰 수가 %d이므로 %d층." % (max(hs), len(lc)))


def b7(r):
    hs = heights(r, 3)
    ans = front([[h] for h in hs])
    assert len(ans) == 1
    return dict(prompt="앞뒤로 한 줄로 쌓아 앞부터 %d층, %d층, %d층입니다. 앞에서 보면 ( )층입니다." % tuple(reversed(hs)), answer=str(ans[0]),
                accept=["%d층" % ans[0]], topic="앞에서 본 모양", why="앞에서 보면 그 줄에서 가장 높은 %d층만큼 보인다." % ans[0])


def two(r):
    while True:
        hm = [[r.randint(1, 3), r.randint(1, 3)], [r.randint(1, 3), r.randint(1, 3)]]
        if len({h for row in hm for h in row}) >= 2:
            return hm


TWO = "각 자리에 쌓은 쌓기나무의 수가 뒷줄은 왼쪽부터 %d, %d이고 앞줄은 왼쪽부터 %d, %d입니다."


def b8(r):
    hm = two(r)
    j = r.randrange(2)
    ans = front(hm)[j]
    return dict(prompt=(TWO % (hm[0][0], hm[0][1], hm[1][0], hm[1][1])) + " 앞에서 본 모양의 %s 줄은 ( )층입니다." % ("왼쪽" if j == 0 else "오른쪽"), answer=str(ans), accept=["%d층" % ans],
                topic="앞에서 본 모양", why="%s 줄의 두 자리 %d, %d 중 큰 수." % ("왼쪽" if j == 0 else "오른쪽", hm[0][j], hm[1][j]))


def b9(r):
    hm = two(r)
    i = r.randrange(2)                      # 0 = 뒷줄, 1 = 앞줄
    ans = side(hm)[0 if i == 1 else 1]      # side 는 앞줄부터
    assert ans == max(hm[i])
    return dict(prompt=(TWO % (hm[0][0], hm[0][1], hm[1][0], hm[1][1])) + " 옆에서 본 모양에서 %s은 ( )층으로 보입니다." % ("뒷줄" if i == 0 else "앞줄"), answer=str(ans), accept=["%d층" % ans],
                topic="옆에서 본 모양", why="%s의 두 자리 %d, %d 중 큰 수." % ("뒷줄" if i == 0 else "앞줄", hm[i][0], hm[i][1]))


def b10(r):
    a, b, c = r.randint(2, 5), r.randint(2, 5), r.randint(2, 4)
    hm = [[c] * a for _ in range(b)]
    assert total(hm) == a * b * c
    return dict(prompt="가로 %d개, 세로 %d개, 높이 %d층으로 빈틈없이 쌓으면 쌓기나무는 모두 ( )개입니다." % (a, b, c), answer=str(total(hm)), accept=A(total(hm)),
                topic="빈틈없이 쌓은 모양", why="%d × %d × %d = %d." % (a, b, c, a * b * c))


def b11(r):
    a = r.randint(4, 15); k = r.choice([1, 2])
    return dict(prompt="%d층에 %d개가 놓여 있으면 %d층에 놓을 수 있는 쌓기나무는 가장 많아야 ( )개입니다." % (k, a, k + 1), answer=str(a), accept=A(a), topic="층별로 나타낸 모양",
                why="위층의 쌓기나무 아래에는 반드시 아래층의 쌓기나무가 있어야 한다.")


def b12(r):
    n = r.choice([2, 3, 3, 4])
    used = r.randint(n * n, n ** 3 - 2)
    return dict(prompt="한 모서리가 %d개인 정육면체를 만들려면 쌓기나무 %d개에 ( )개가 더 필요합니다." % (n, used), answer=str(n ** 3 - used),
                accept=A(n ** 3 - used), topic="정육면체 모양 만들기", why="%d × %d × %d = %d, %d − %d = %d." % (n, n, n, n ** 3, n ** 3, used, n ** 3 - used))


def b13(r):
    k, h = r.randint(4, 9), r.choice([2, 3, 4])
    hm = [[h] * k]
    return dict(prompt="위에서 본 모양이 %d칸이고 모든 자리에 %d층씩 쌓으면 쌓기나무는 모두 ( )개입니다." % (k, h), answer=str(total(hm)), accept=A(total(hm)), topic="쌓기나무의 개수",
                why="%d × %d = %d." % (k, h, k * h))


def b14(r):
    hs, lc = stack(r)
    miss = r.randrange(3)
    names = ["1층", "2층", "3층"]
    known = [("%s에 %d개" % (names[i], lc[i])) for i in range(3) if i != miss]
    return dict(prompt="%d개로 3층까지 쌓았습니다. %s, %s이면 %s에는 ( )개입니다." % (sum(lc), known[0], known[1], names[miss]), answer=str(lc[miss]), accept=A(lc[miss]),
                topic="층별 쌓기나무의 수", why="%d − %d − %d = %d." % (sum(lc), *[lc[i] for i in range(3) if i != miss], lc[miss]))


def b15(r):
    n = r.choice([2, 3, 4, 4])
    ans = polycubes(n)
    return dict(prompt="쌓기나무 %d개를 붙여 만든 모양은 모두 ( )가지입니다. (돌려서 같으면 한 가지)" % n, answer=str(ans),
                accept=["%d가지" % ans], topic="여러 가지 모양 만들기", why="쌓기나무 2개 → 1가지, 3개 → 2가지, 4개 → 8가지.")


# ---------------------------------------------------------------- 서술형 (5점)
def e1(r):
    hs = heights(r, r.randint(4, 5))
    t = total([hs])
    return dict(prompt="쌓은 모양을 그린 그림만 보고는 쌓기나무의 개수를 정확히 알 수 없는 까닭을 쓰고, 위에서 본 모양의 각 자리에 쓴 수가 %s일 때 쌓기나무의 개수를 구하시오." % ", ".join(map(str, hs)), h=52,
                model="뒤쪽이나 아래쪽에 가려서 보이지 않는 쌓기나무가 있을 수 있기 때문이다. 위에서 본 모양의 각 자리에 쌓은 개수를 쓰면 정확히 알 수 있고, %s = %d(개)이다." % (" + ".join(map(str, hs)), t),
                keyPoints=["보이지 않는 쌓기나무가 있을 수 있음", "각 자리의 수를 모두 더함", "%d개" % t],
                rubric=[{"text": "가려서 보이지 않는 쌓기나무가 있을 수 있다는 까닭", "points": 2}, {"text": "각 자리에 쓴 수를 모두 더하는 식", "points": 1}, {"text": "%d개" % t, "points": 2}])


def e2(r):
    hm = two(r)
    f, s = front(hm), side(hm)
    return dict(prompt=(TWO % (hm[0][0], hm[0][1], hm[1][0], hm[1][1])) + " 앞과 옆(오른쪽 옆)에서 본 모양은 각각 왼쪽부터 몇 층, 몇 층으로 보이는지 구하고, 구한 방법을 설명하시오.", h=52,
                model="앞에서 보면 각 세로줄에서 가장 높은 층이 보이므로 왼쪽부터 %d층, %d층이다. 오른쪽 옆에서 보면 왼쪽에 앞줄, 오른쪽에 뒷줄이 보이고 각 줄에서 가장 높은 층이 보이므로 왼쪽부터 %d층, %d층이다." % (f[0], f[1], s[0], s[1]),
                keyPoints=["앞: %d층, %d층" % (f[0], f[1]), "옆: %d층, %d층" % (s[0], s[1]), "각 줄에서 가장 높은 층이 보임"],
                rubric=[{"text": "앞에서 본 모양 왼쪽부터 %d층, %d층" % (f[0], f[1]), "points": 2}, {"text": "옆에서 본 모양 왼쪽부터 %d층, %d층" % (s[0], s[1]), "points": 2},
                        {"text": "각 줄에서 가장 높이 쌓은 층만큼 보인다는 설명", "points": 1}])


def e3(r):
    hs, lc = stack(r)
    return dict(prompt="쌓기나무로 쌓은 모양의 1층에 %d개, 2층에 %d개가 놓여 있습니다. 3층에 놓을 수 있는 쌓기나무는 가장 많아야 몇 개인지 구하고, 그 까닭을 설명하시오." % (lc[0], lc[1]), h=52,
                model="위층의 쌓기나무 아래에는 반드시 쌓기나무가 있어야 한다. 3층의 쌓기나무는 2층의 쌓기나무 위에만 놓을 수 있으므로 가장 많아야 %d개이다." % lc[1],
                keyPoints=["위층 쌓기나무 아래에는 반드시 쌓기나무가 있음", "가장 많아야 %d개" % lc[1]],
                rubric=[{"text": "위층의 쌓기나무는 아래층 쌓기나무 위에만 놓을 수 있다는 까닭", "points": 3}, {"text": "가장 많아야 %d개" % lc[1], "points": 2}])

LONG_OK = ("b8", "b9")


def _short(fs, long_ok=()):
    """빈칸 문항은 한 줄에 들어가야 1쪽에 15문항이 다 들어간다(두 줄 문항은 2개까지). long_ok 에 든 문항만 두 줄 허용.
    너비 어림: 한글 1, 빈칸 0.3, 숫자·기호 0.58, 답 칸 3.5 → 41 이 한 줄 (인쇄 화면으로 잰 값)."""
    wd = lambda t: sum(1.0 if ord(c) > 0x2E80 else 0.3 if c == " " else 0.58 for c in t.replace("( )", "######"))

    def wrap(f):
        def g(r):
            it = f(r)
            assert f.__name__ in long_ok or wd(it["prompt"]) <= 40.5, (f.__name__, wd(it["prompt"]), it["prompt"])
            return it
        g.__name__ = f.__name__
        return g
    return [wrap(f) for f in fs]


if __name__ == "__main__":
    run_concept(META, _short([b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11, b12, b13, b14, b15], LONG_OK), [e1, e2, e3])
