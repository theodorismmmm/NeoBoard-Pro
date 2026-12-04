#!/usr/bin/env python3
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RENDERS = ROOT / "docs" / "renders"
CAD = ROOT / "cad"
OPENSCAD = Path("/usr/bin/openscad")


def font(size):
    for p in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def try_openscad_png(scad: Path, out: Path, camera=None, size=(1200, 800)):
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "xvfb-run", "-a", str(OPENSCAD),
        "-o", str(out),
        f"--imgsize={size[0]},{size[1]}",
        "--projection=ortho",
        "--colorscheme=BeforeDawn",
    ]
    if camera:
        cmd.append(f"--camera={camera}")
    cmd.append(str(scad))
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        return r.returncode == 0 and out.exists() and out.stat().st_size > 1000
    except Exception:
        return False


def rounded_rect(draw, xy, radius, fill, outline=None, width=1):
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def label(draw, text, xy, size=22, fill=(30, 30, 34)):
    draw.text(xy, text, font=font(size), fill=fill)


def case_parts_diagram(path: Path):
    img = Image.new("RGB", (1400, 900), (236, 238, 240))
    d = ImageDraw.Draw(img)
    label(d, "CASE PARTS — theodorismmmm", (40, 28), 28)
    label(d, "CNC Al 6063/6061 · gasket mount · brass/Al weight", (40, 68), 16, (80, 80, 88))
    parts = [
        ("TOP CASE", (60, 140, 520, 420), (180, 188, 196), "322 × 138 × 10.5 mm"),
        ("BOTTOM CASE", (560, 140, 1020, 420), (160, 168, 176), "322 × 138 × 12 mm"),
        ("WEIGHT", (1060, 180, 1340, 380), (120, 124, 130), "180 × 55 × 4 mm"),
    ]
    for name, box, col, dim in parts:
        rounded_rect(d, box, 18, col, (40, 40, 48), 2)
        cx = (box[0] + box[2]) // 2
        cy = (box[1] + box[3]) // 2
        tw = d.textlength(name, font=font(22))
        d.text((cx - tw / 2, cy - 18), name, font=font(22), fill=(25, 25, 30))
        tw2 = d.textlength(dim, font=font(14))
        d.text((cx - tw2 / 2, cy + 16), dim, font=font(14), fill=(45, 45, 50))
    colors = [
        ("Silver/White", (209, 214, 219)),
        ("Space Grey", (89, 94, 102)),
        ("Deep Blue", (31, 56, 107)),
        ("Retro Beige", (219, 199, 158)),
        ("Black Anodized", (15, 15, 18)),
    ]
    x = 60
    for name, col in colors:
        d.ellipse((x, 520, x + 48, 568), fill=col, outline=(30, 30, 34), width=2)
        label(d, name, (x + 60, 530), 16)
        x += 260
    label(d, "Mount: gasket rails · USB-C / battery bay · encoder bushing · OLED strip window", (40, 620), 15, (70, 70, 78))
    d.rectangle((60, 680, 1340, 840), outline=(50, 50, 58), width=2)
    d.line((60, 760, 1340, 760), fill=(50, 50, 58), width=1)
    label(d, "SECTION (simplified)", (80, 700), 18)
    d.polygon([(120, 800), (1280, 800), (1280, 780), (120, 780)], fill=(170, 178, 186))
    d.polygon([(200, 780), (1200, 780), (1200, 740), (200, 740)], fill=(190, 196, 204))
    d.rectangle((520, 810, 900, 830), fill=(110, 114, 120))
    label(d, "weight", (670, 808), 12, (240, 240, 244))
    label(d, "bottom", (80, 790), 12)
    label(d, "top", (80, 748), 12)
    img.save(path)


def plate_top_diagram(path: Path):
    img = Image.new("RGB", (1400, 700), (244, 244, 240))
    d = ImageDraw.Draw(img)
    label(d, "SWITCH PLATE — 75% MX", (40, 24), 28)
    label(d, "Aluminum / FR4 · 1.5 mm · stabilizer slots · encoder · screen window", (40, 62), 15, (70, 70, 78))
    ox, oy = 80, 110
    scale = 3.6
    pw, ph = 310, 126
    rounded_rect(d, (ox, oy, ox + int(pw * scale), oy + int(ph * scale)), 10, (210, 210, 205), (20, 20, 24), 2)
    rows = [
        (0, 15, 1.0),
        (1, 16, 1.0),
        (2, 14, 1.0),
        (3, 14, 1.0),
        (4, 9, 1.25),
        (5, 15, 1.0),
    ]
    u = 18 * scale / 19.05 * 19.05 / 5.2
    u = 22
    y = oy + 30
    for ri, (row, count, w0) in enumerate(rows):
        x = ox + 24
        for i in range(count):
            w = 6.25 if (ri == 4 and i == 3) else (2.25 if (ri == 2 and i == 12) else (1.5 if (ri == 1 and i in (0, 13)) else 1.0))
            if ri == 4 and i > 3:
                w = 1.25
            bw = int(w * u) - 4
            bh = int(u) - 4
            if x + bw > ox + int(pw * scale) - 20:
                break
            d.rectangle((x, y, x + bw, y + bh), fill=(24, 24, 28))
            if w >= 2:
                d.rectangle((x + 8, y + 4, x + 14, y + bh - 4), fill=(70, 70, 78))
                d.rectangle((x + bw - 14, y + 4, x + bw - 8, y + bh - 4), fill=(70, 70, 78))
            x += int(w * u)
        y += int(u) + 2
    d.ellipse((ox + int(pw * scale) - 70, oy + 40, ox + int(pw * scale) - 40, oy + 70), fill=(24, 24, 28))
    d.rectangle((ox + 420, oy + 28, ox + 620, oy + 58), fill=(24, 24, 28))
    label(d, "encoder", (ox + int(pw * scale) - 100, oy + 78), 13)
    label(d, "screen window", (ox + 470, oy + 8), 13)
    img.save(path)


def knob_diagram(path: Path):
    img = Image.new("RGB", (900, 700), (232, 234, 238))
    d = ImageDraw.Draw(img)
    label(d, "EC11 ENCODER KNOB", (40, 28), 28)
    label(d, "Ø22 × 14 mm · D-shaft · knurled · theodorismmmm", (40, 68), 15, (70, 70, 78))
    cx, cy = 320, 380
    for i in range(24):
        a = i * math.pi * 2 / 24
        x = cx + math.cos(a) * 150
        y = cy + math.sin(a) * 150
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(90, 100, 120))
    d.ellipse((cx - 140, cy - 140, cx + 140, cy + 140), fill=(120, 130, 150), outline=(30, 30, 40), width=3)
    d.ellipse((cx - 100, cy - 100, cx + 100, cy + 100), fill=(140, 150, 170))
    d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), fill=(40, 40, 48))
    d.rectangle((cx + 8, cy - 28, cx + 28, cy + 28), fill=(140, 150, 170))
    label(d, "knurl", (520, 220), 18)
    label(d, "D-shaft bore Ø6", (520, 280), 18)
    label(d, "top recess + mark", (520, 340), 18)
    d.line((460, 250, cx + 120, cy - 80), fill=(40, 40, 48), width=2)
    d.line((500, 300, cx + 40, cy), fill=(40, 40, 48), width=2)
    img.save(path)


def keycaps_diagram(path: Path):
    img = Image.new("RGB", (1400, 900), (248, 246, 242))
    d = ImageDraw.Draw(img)
    label(d, "KEYCAPS — Cherry / SA-ish parametric", (40, 24), 28)
    label(d, "colorways: silver/white · space grey · deep blue · retro beige/orange · black anodized", (40, 62), 15, (70, 70, 78))
    ways = [
        ("silver_white", (245, 245, 250), (199, 204, 214)),
        ("space_grey", (107, 112, 122), (56, 61, 71)),
        ("deep_blue", (224, 230, 240), (36, 71, 133)),
        ("retro_beige", (237, 224, 199), (224, 115, 51)),
        ("black", (20, 20, 23), (31, 31, 33)),
    ]
    sizes = [("1u", 1), ("1.25u", 1.25), ("1.5u", 1.5), ("2u", 2), ("2.25u", 2.25), ("6.25u", 6.25)]
    y = 120
    for name, alpha, mod in ways:
        label(d, name, (40, y), 18)
        x = 220
        for si, (label_s, w) in enumerate(sizes):
            col = mod if w >= 1.25 else alpha
            bw = int(54 * w)
            bh = 54
            outline = (90, 90, 98) if name == "black" else (30, 30, 34)
            rounded_rect(d, (x, y, x + bw, y + bh), 8, col, outline, 2)
            stem = (180, 180, 188) if name == "black" else (20, 20, 24)
            d.ellipse((x + bw / 2 - 6, y + 18, x + bw / 2 + 6, y + 30), fill=stem)
            if y == 120:
                tw = d.textlength(label_s, font=font(12))
                d.text((x + bw / 2 - tw / 2, y - 22), label_s, font=font(12), fill=(40, 40, 48))
            x += bw + 18
        y += 100
    label(d, "Rows R1–R5 heights · MX stem · multi-stem on 2u+ · black legends dark-grey", (40, 820), 15, (70, 70, 78))
    img.save(path)


def sidebar_diagram(path: Path):
    img = Image.new("RGB", (900, 1000), (234, 236, 240))
    d = ImageDraw.Draw(img)
    label(d, "SIDEBAR MODULE CASE", (40, 28), 28)
    label(d, "Al matching main case · 6 keys · large screen · OLED", (40, 68), 15, (70, 70, 78))
    rounded_rect(d, (180, 120, 720, 900), 28, (170, 178, 190), (30, 30, 40), 3)
    rounded_rect(d, (230, 170, 670, 420), 14, (20, 24, 36), (10, 10, 14), 2)
    label(d, "main screen window 58×42", (280, 280), 16, (200, 210, 230))
    for r in range(3):
        for c in range(2):
            x0 = 280 + c * 160
            y0 = 470 + r * 110
            rounded_rect(d, (x0, y0, x0 + 120, y0 + 80), 10, (30, 30, 36))
    rounded_rect(d, (310, 820, 590, 870), 8, (20, 24, 36))
    label(d, "OLED 28×14", (380, 832), 14, (200, 210, 230))
    img.save(path)


def assembly_exploded(path: Path):
    img = Image.new("RGB", (1500, 1000), (240, 242, 245))
    d = ImageDraw.Draw(img)
    label(d, "ASSEMBLY — EXPLODED VIEW", (40, 24), 28)
    label(d, "theodorismmmm wireless 75% + sidebar", (40, 62), 16, (70, 70, 78))
    layers = [
        (120, "keycaps", (245, 245, 250), 70),
        (230, "plate + switches", (190, 190, 185), 55),
        (340, "gasket / PCB", (120, 160, 140), 45),
        (430, "top case", (180, 188, 196), 70),
        (560, "bottom case", (150, 158, 166), 80),
        (700, "weight", (100, 104, 110), 40),
    ]
    for y, name, col, h in layers:
        rounded_rect(d, (180, y, 980, y + h), 16, col, (35, 35, 42), 2)
        label(d, name, (1020, y + h // 2 - 10), 18)
        d.line((990, y + h // 2, 1010, y + h // 2), fill=(35, 35, 42), width=2)
    for i, y in enumerate([155, 265, 370, 480, 620]):
        d.line((140, y, 140, y + 50), fill=(80, 80, 90), width=2)
        d.polygon([(140, y + 50), (132, y + 38), (148, y + 38)], fill=(80, 80, 90))
    rounded_rect(d, (1120, 200, 1420, 760), 20, (165, 175, 190), (35, 35, 42), 2)
    rounded_rect(d, (1160, 240, 1380, 400), 10, (20, 24, 36))
    for r in range(3):
        for c in range(2):
            x0 = 1185 + c * 100
            y0 = 440 + r * 70
            rounded_rect(d, (x0, y0, x0 + 80, y0 + 50), 8, (30, 30, 36))
    label(d, "sidebar", (1200, 170), 18)
    d.ellipse((860, 130, 920, 190), fill=(130, 140, 160), outline=(30, 30, 40), width=2)
    label(d, "knob", (860, 100), 14)
    label(d, "Z-offset exploded · gasket mount stack", (40, 920), 15, (70, 70, 78))
    img.save(path)


def maybe_overlay_openscad():
    jobs = [
        (CAD / "case" / "case.scad", RENDERS / "_os_case.png", "160,120,140,0,0,0"),
        (CAD / "plate" / "plate.scad", RENDERS / "_os_plate.png", "0,0,220,0,0,0"),
        (CAD / "knob" / "knob.scad", RENDERS / "_os_knob.png", "40,30,40,0,0,0"),
        (CAD / "keycaps" / "keycaps_set.scad", RENDERS / "_os_keycaps.png", "80,60,120,0,0,0"),
        (CAD / "sidebar" / "sidebar_case.scad", RENDERS / "_os_sidebar.png", "80,80,120,0,0,0"),
    ]
    for scad, out, cam in jobs:
        if scad.exists():
            try_openscad_png(scad, out, camera=cam)


def main():
    RENDERS.mkdir(parents=True, exist_ok=True)
    case_parts_diagram(RENDERS / "case-parts.png")
    plate_top_diagram(RENDERS / "plate-top.png")
    knob_diagram(RENDERS / "knob.png")
    keycaps_diagram(RENDERS / "keycaps-set.png")
    keycaps_diagram(RENDERS / "keycaps-colorways.png")
    sidebar_diagram(RENDERS / "sidebar-case.png")
    assembly_exploded(RENDERS / "assembly-exploded.png")
    maybe_overlay_openscad()
    print("renders written to", RENDERS)


if __name__ == "__main__":
    main()
