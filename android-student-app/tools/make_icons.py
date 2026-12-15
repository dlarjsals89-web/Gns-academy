#!/usr/bin/env python3
"""GNS 진도표 앱 아이콘·스플래시 생성.

학원 로고(icon-512.png)에서 글자 마크만 떼어 내 cream 배경 위에 앉힌다.
  · mipmap-*dpi/ic_launcher.png        (레거시, 둥근 사각)
  · mipmap-*dpi/ic_launcher_round.png  (레거시, 원형)
  · mipmap-*dpi/ic_launcher_foreground.png  (적응형 아이콘 앞면, 투명)
  · mipmap-*dpi/ic_launcher_mono.png   (테마 아이콘용 흰 실루엣)
  · drawable-xxhdpi/ic_splash.png      (앱을 열 때 잠깐 보이는 로고)
"""
from PIL import Image, ImageDraw

import os
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
SRC = os.path.join(os.path.dirname(APP), "icon-512.png")     # 저장소 루트의 학원 로고
RES = os.path.join(APP, "app/src/main/res")

CREAM = (246, 237, 221, 255)
BG_TOL = 30

src = Image.open(SRC).convert("RGBA")
w, h = src.size
bg = src.getpixel((2, 2))
px = src.load()

# 1) 로고 글자만 오려 내고 배경(cream)은 투명하게
xs, ys = [], []
for y in range(h):
    for x in range(w):
        p = px[x, y]
        if abs(p[0] - bg[0]) + abs(p[1] - bg[1]) + abs(p[2] - bg[2]) > BG_TOL:
            xs.append(x)
            ys.append(y)
box = (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
mark = src.crop(box)

mp = mark.load()
for y in range(mark.size[1]):
    for x in range(mark.size[0]):
        r, g, b, a = mp[x, y]
        if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) <= BG_TOL:
            mp[x, y] = (r, g, b, 0)
        elif a > 0:
            mp[x, y] = (r, g, b, 255)

MARK_W, MARK_H = mark.size
print("mark", mark.size)

# 2) 실루엣(테마 아이콘) — 글자 모양 그대로 흰색
mono = Image.new("RGBA", mark.size, (255, 255, 255, 0))
mono.putalpha(mark.split()[3])


def put_mark(canvas, fraction):
    """canvas 폭의 fraction 만큼 차지하게 가운데 놓는다."""
    target_w = int(canvas.size[0] * fraction)
    target_h = max(1, int(target_w * MARK_H / MARK_W))
    m = mark.resize((target_w, target_h), Image.LANCZOS)
    canvas.alpha_composite(m, ((canvas.size[0] - target_w) // 2, (canvas.size[1] - target_h) // 2))


def put_mono(canvas, fraction):
    target_w = int(canvas.size[0] * fraction)
    target_h = max(1, int(target_w * MONO_H / MONO_W))
    m = mono.resize((target_w, target_h), Image.LANCZOS)
    canvas.alpha_composite(m, ((canvas.size[0] - target_w) // 2, (canvas.size[1] - target_h) // 2))


MONO_W, MONO_H = mono.size

LEGACY = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
ADAPTIVE = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}

for dpi, size in LEGACY.items():
    # 둥근 사각형 (레거시 런처)
    sq = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size * 4 - 1, size * 4 - 1], radius=int(size * 4 * 0.22), fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    plate = Image.new("RGBA", (size, size), CREAM)
    sq.paste(plate, (0, 0), mask)
    put_mark(sq, 0.70)
    sq.save(f"{RES}/mipmap-{dpi}/ic_launcher.png")

    # 원형
    rd = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    circle = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(circle).ellipse([0, 0, size * 4 - 1, size * 4 - 1], fill=255)
    circle = circle.resize((size, size), Image.LANCZOS)
    rd.paste(Image.new("RGBA", (size, size), CREAM), (0, 0), circle)
    put_mark(rd, 0.60)
    rd.save(f"{RES}/mipmap-{dpi}/ic_launcher_round.png")

for dpi, size in ADAPTIVE.items():
    fg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    put_mark(fg, 0.60)
    fg.save(f"{RES}/mipmap-{dpi}/ic_launcher_foreground.png")

    mo = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    put_mono(mo, 0.60)
    mo.save(f"{RES}/mipmap-{dpi}/ic_launcher_mono.png")

# 3) 스플래시 로고 (투명 배경 + 마크) — xxhdpi 432px
splash = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
put_mark(splash, 0.82)
splash.save(f"{RES}/drawable-xxhdpi/ic_splash.png")

print("done")
