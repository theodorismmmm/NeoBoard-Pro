#!/usr/bin/env python3
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "renders"
OUT.mkdir(parents=True, exist_ok=True)

COLORWAYS = {
    "silver_white": ((210, 214, 220), (242, 242, 247), (184, 188, 194)),
    "space_grey": ((90, 94, 102), (56, 58, 64), (46, 46, 51)),
    "deep_blue": ((30, 56, 107), (51, 115, 191), (20, 26, 41)),
    "retro_beige": ((219, 199, 158), (230, 107, 46), (140, 89, 46)),
}


def save(img, name):
    path = OUT / name
    img.save(path, "PNG")
    print(path)


def rounded(draw, xy, r, fill, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=width)


def draw_keyboard(draw, x, y, w, h, case, accent, keys_alpha, keys_mod):
    rounded(draw, (x, y, x + w, y + h), 18, case, (30, 30, 34), 2)
    marginal = 10
    rows = [14, 14, 14, 14, 12]
    kw = (w - 2 * marginal - 40) / 15.0
    kh = (h - 2 * marginal - 28) / 6.2
    cy = y + marginal + 6
    for ri, cols in enumerate(rows):
        cx = x + marginal
        for ci in range(cols):
            fill = keys_mod if (ri == 0 or ci in (0, cols - 1) or ri == len(rows) - 1) else keys_alpha
            bw = kw * (1.5 if (ri == 1 and ci == 0) else 1.0)
            if ri == 3 and ci == 0:
                bw = kw * 1.75
            rounded(draw, (cx, cy, cx + bw - 3, cy + kh - 3), 4, fill, (20, 20, 24), 1)
            cx += bw
        if ri == 0:
            rounded(draw, (x + w - 34, y + 12, x + w - 14, y + 32), 10, accent)
            rounded(draw, (x + w - 92, y + 12, x + w - 40, y + 28), 3, (20, 40, 60))
        cy += kh
    cy = y + h - marginal - kh
    rounded(draw, (x + marginal + kw * 3.5, cy, x + marginal + kw * 9.5, cy + kh - 3), 4, keys_alpha, (20, 20, 24), 1)


def draw_sidebar(draw, x, y, w, h, case, accent, keys_alpha):
    rounded(draw, (x, y, x + w, y + h), 16, case, (30, 30, 34), 2)
    rounded(draw, (x + 12, y + 14, x + w - 12, y + 70), 6, (18, 28, 48), (10, 10, 14), 1)
    for i in range(6):
        fill = (40, 180, 220) if i % 2 == 0 else (30, 120, 180)
        draw.rectangle((x + 18, y + 22 + i * 7, x + w - 18, y + 26 + i * 7), fill=fill)
    rounded(draw, (x + 18, y + 78, x + w - 18, y + 96), 3, (8, 8, 10), accent, 1)
    kw = (w - 36) / 2
    kh = 22
    for r in range(3):
        for c in range(2):
            xx = x + 12 + c * (kw + 6)
            yy = y + 108 + r * (kh + 8)
            rounded(draw, (xx, yy, xx + kw, yy + kh), 5, keys_alpha, (20, 20, 24), 1)


def case_parts():
    img = Image.new("RGB", (1400, 900), (236, 238, 242))
    d = ImageDraw.Draw(img)
    case, accent, weight = COLORWAYS["silver_white"]
    rounded(d, (80, 80, 680, 320), 20, case, (40, 40, 44), 2)
    d.text((90, 50), "case top", fill=(40, 40, 44))
    rounded(d, (80, 380, 680, 680), 20, case, (40, 40, 44), 2)
    d.text((90, 350), "case bottom", fill=(40, 40, 44))
    rounded(d, (760, 200, 1280, 420), 12, weight, (40, 40, 44), 2)
    d.text((770, 170), "weight", fill=(40, 40, 44))
    rounded(d, (760, 500, 980, 720), 40, accent, (40, 40, 44), 2)
    d.text((770, 470), "knob", fill=(40, 40, 44))
    save(img, "case-parts.png")


def plate_top():
    img = Image.new("RGB", (1600, 720), (245, 246, 248))
    d = ImageDraw.Draw(img)
    rounded(d, (40, 40, 1560, 680), 8, (188, 194, 204), (60, 60, 66), 2)
    u = 88
    ox, oy = 70, 70
    layout = [
        [1] * 16,
        [1.5] + [1] * 12 + [1.5] + [1],
        [1.75] + [1] * 11 + [2.25] + [1],
        [2.25] + [1] * 10 + [1.75] + [1, 1],
        [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25, 1],
    ]
    for ri, row in enumerate(layout):
        x = ox
        y = oy + (0 if ri else 0) + ri * u * 0.95 + (u * 0.9 if ri else 0)
        if ri == 0:
            y = oy
        for w in row:
            bw = w * u
            rounded(d, (x + 4, y + 4, x + bw - 4, y + u * 0.85 - 4), 4, (245, 246, 248), (50, 50, 55), 1)
            x += bw
    rounded(d, (ox + 14.2 * u, oy + 8, ox + 14.2 * u + 36, oy + 44), 18, (120, 124, 130))
    rounded(d, (ox + 7.2 * u, oy + 10, ox + 10.2 * u, oy + 36), 4, (20, 30, 50))
    save(img, "plate-top.png")


def knob():
    img = Image.new("RGB", (800, 800), (230, 232, 236))
    d = ImageDraw.Draw(img)
    cx, cy, r = 400, 400, 220
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 204, 210), outline=(40, 40, 44), width=3)
    for i in range(24):
        import math
        a = i * math.pi * 2 / 24
        x0 = cx + math.cos(a) * (r - 8)
        y0 = cy + math.sin(a) * (r - 8)
        d.ellipse((x0 - 10, y0 - 10, x0 + 10, y0 + 10), fill=(170, 174, 180))
    d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(150, 154, 160), outline=(40, 40, 44), width=2)
    d.text((cx - 12, cy - 18), "T", fill=(40, 40, 44))
    save(img, "knob.png")


def keycaps_set():
    img = Image.new("RGB", (1400, 900), (240, 241, 244))
    d = ImageDraw.Draw(img)
    names = list(COLORWAYS.keys())
    for i, name in enumerate(names):
        case, accent, _ = COLORWAYS[name]
        alpha = tuple(min(255, c + 40) for c in case) if name != "space_grey" else (110, 114, 120)
        x0 = 60 + (i % 2) * 680
        y0 = 60 + (i // 2) * 420
        d.text((x0, y0 - 24), name.replace("_", " "), fill=(40, 40, 44))
        for r in range(3):
            for c in range(6):
                fill = accent if c in (0, 5) or r == 2 else alpha
                xx = x0 + c * 100
                yy = y0 + 20 + r * 100
                rounded(d, (xx, yy, xx + 88, yy + 84), 10, fill, (30, 30, 34), 2)
    save(img, "keycaps-set.png")


def sidebar_case():
    img = Image.new("RGB", (900, 1100), (236, 238, 242))
    d = ImageDraw.Draw(img)
    case, accent, _ = COLORWAYS["deep_blue"]
    draw_sidebar(d, 220, 80, 460, 940, case, accent, (230, 234, 240))
    save(img, "sidebar-case.png")


def assembly_exploded():
    img = Image.new("RGB", (1600, 1200), (248, 249, 251))
    d = ImageDraw.Draw(img)
    case, accent, weight = COLORWAYS["space_grey"]
    layers = [
        (180, "top case", case),
        (320, "keycaps", (220, 222, 226)),
        (460, "plate", (186, 190, 198)),
        (600, "pcb", (34, 120, 72)),
        (760, "weight", weight),
        (920, "bottom case", case),
    ]
    for y, label, fill in layers:
        rounded(d, (220, y, 1100, y + 90), 16, fill, (30, 30, 34), 2)
        d.text((1120, y + 30), label, fill=(40, 40, 44))
    draw_sidebar(d, 1280, 260, 260, 620, case, accent, (200, 204, 210))
    d.text((1280, 220), "sidebar", fill=(40, 40, 44))
    save(img, "assembly-exploded.png")


def main():
    case_parts()
    plate_top()
    knob()
    keycaps_set()
    sidebar_case()
    assembly_exploded()


if __name__ == "__main__":
    main()
