"""원의 넓이(초6-2, e56-carea) 공용 도구 — 원주율·표기·그림(SVG) (2026-12-20 새로 만듦)."""
import math
from common import F
from e56_util import dec, svg, txt, ln

PI = F(314, 100)
PI3 = F(3)
G = 'fill="#c8c8c8"'


def cm(v, u="cm"):
    return "%s %s" % (dec(v), u)


def circ(cx, cy, r, fill="none", dash=False):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="#000" stroke-width="1"%s/>' % (cx, cy, r, fill, ' stroke-dasharray="3,2"' if dash else "")


def dot(x, y):
    return '<circle cx="%.1f" cy="%.1f" r="1.8" fill="#000"/>' % (x, y)


def fig_square_circle(a_lab):
    """정사각형 안에 꽉 찬 원, 원 밖(정사각형 안) 색칠"""
    s, x, y = 80, 30, 8
    c = s / 2
    d = "M%d %d h%d v%d h-%d z M%.1f %.1f a%.1f %.1f 0 1 0 %.1f 0 a%.1f %.1f 0 1 0 -%.1f 0 z" % (x, y, s, s, s, x, y + c, c, c, s, c, c, s)
    body = '<path d="%s" fill="#c8c8c8" fill-rule="evenodd" stroke="#000" stroke-width="1"/>' % d
    body += txt(x + c, y + s + 14, a_lab)
    return svg(s + 60, s + 24, body)


def fig_ring(R_lab, r_lab, R=46, r=26):
    cx, cy = 70, 50
    d = "M%.1f %.1f a%d %d 0 1 0 %d 0 a%d %d 0 1 0 -%d 0 z M%.1f %.1f a%d %d 0 1 0 %d 0 a%d %d 0 1 0 -%d 0 z" % (
        cx - R, cy, R, R, 2 * R, R, R, 2 * R, cx - r, cy, r, r, 2 * r, r, r, 2 * r)
    body = '<path d="%s" fill="#c8c8c8" fill-rule="evenodd" stroke="#000" stroke-width="1"/>' % d
    th = math.radians(-40)                  # 큰 원 반지름: 중심에서 오른쪽 위로 그은 선, 라벨은 선 끝 바깥 옆에
    ex, ey = cx + R * math.cos(th), cy + R * math.sin(th)
    body += dot(cx, cy) + ln(cx, cy, ex, ey, w=1.2) + ln(cx, cy, cx - r, cy, w=1.2)
    body += txt(ex + 5, ey - 2, R_lab, "start") + ('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="10">%s</text>' % (cx - 11, cy - 4, r_lab))
    return svg(170, 100, body)


def fig_lens(a_lab):
    """정사각형 ABCD 에서 A, C 를 중심으로 하는 사분원 두 개가 겹친 부분 색칠"""
    s, x, y = 80, 30, 8
    # 꼭짓점: 왼쪽 아래 A(x, y+s), 오른쪽 위 C(x+s, y). 렌즈: B(x+s, y+s) 와 D(x, y) 를 잇는 두 호
    d = "M%d %d A%d %d 0 0 1 %d %d A%d %d 0 0 1 %d %d z" % (x, y, s, s, x + s, y + s, s, s, x, y)
    body = '<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="#000"/>' % (x, y, s, s)
    body += '<path d="%s" fill="#c8c8c8" stroke="#000" stroke-width="1"/>' % d
    body += txt(x + s / 2, y + s + 14, a_lab)
    return svg(s + 60, s + 24, body)


def fig_semi(lab, quarter=False):
    if quarter:
        R, x, y = 72, 40, 82
        body = '<path d="M%d %d L%d %d A%d %d 0 0 0 %d %d z" fill="none" stroke="#000" stroke-width="1.2"/>' % (x, y, x + R, y, R, R, x, y - R)
        body += txt(x + R / 2, y + 14, lab)
        return svg(R + 80, y + 22, body)
    R, cx, y = 60, 90, 70
    body = '<path d="M%d %d A%d %d 0 0 1 %d %d z" fill="none" stroke="#000" stroke-width="1.2"/>' % (cx - R, y, R, R, cx + R, y)
    body += dot(cx, y) + txt(cx, y + 14, lab)
    return svg(2 * R + 60, y + 22, body)


def fig_track(L_lab, d_lab, L=100, r=26):
    x0, y0 = 40, 8
    body = '<path d="M%d %d h%d a%d %d 0 0 1 0 %d h-%d a%d %d 0 0 1 0 -%d z" fill="#e2e2e2" stroke="#000" stroke-width="1.2"/>' % (x0, y0, L, r, r, 2 * r, L, r, r, 2 * r)
    body += ln(x0, y0, x0, y0 + 2 * r, dash=True) + ln(x0 + L, y0, x0 + L, y0 + 2 * r, dash=True)
    body += txt(x0 + L / 2, y0 + 2 * r + 14, L_lab) + txt(x0 + L - 4, y0 + r + 4, d_lab, "end")
    return svg(L + 2 * r + 50, 2 * r + 26, body)


def fig_estimate(r_lab):
    """원 밖 정사각형, 원, 원 안 정사각형(마름모 모양)"""
    R, cx, cy = 40, 64, 46
    body = '<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="#000"/>' % (cx - R, cy - R, 2 * R, 2 * R)
    body += circ(cx, cy, R)
    body += '<path d="M%d %d L%d %d L%d %d L%d %d z" fill="none" stroke="#000"/>' % (cx, cy - R, cx + R, cy, cx, cy + R, cx - R, cy)
    body += dot(cx, cy) + ln(cx, cy, cx + R, cy, dash=True) + txt(cx + R / 2, cy - 4, r_lab)
    return svg(130, 94, body)
