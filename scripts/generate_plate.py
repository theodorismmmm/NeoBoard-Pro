#!/usr/bin/env python3
import json
import math
from pathlib import Path

import ezdxf
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
U = 19.05
SWITCH = 14.0
PLATE_THICK = 1.5
CASE_OUTER_W = 322.0
CASE_OUTER_H = 138.0
INNER_MARGIN = 6.0
PLATE_W = CASE_OUTER_W - 2 * INNER_MARGIN
PLATE_H = CASE_OUTER_H - 2 * INNER_MARGIN
ENC_D = 7.6
SCREEN = (48.0, 12.0)
ORIGIN_X = (PLATE_W - 16 * U) / 2
ORIGIN_Y = (PLATE_H - 7.2 * U) / 2

LAYOUT_KEYS = [
    (0.0, 5.0, 1.0), (1.0, 5.0, 1.0), (2.0, 5.0, 1.0), (3.0, 5.0, 1.0),
    (4.0, 5.0, 1.0), (5.0, 5.0, 1.0), (6.0, 5.0, 1.0), (7.0, 5.0, 1.0),
    (8.0, 5.0, 1.0), (9.0, 5.0, 1.0), (10.0, 5.0, 1.0), (11.0, 5.0, 1.0),
    (12.0, 5.0, 1.0), (13.0, 5.0, 1.0), (14.0, 5.0, 1.0), (15.0, 5.0, 1.0),
    (0.0, 4.0, 1.5), (1.5, 4.0, 1.0), (2.5, 4.0, 1.0), (3.5, 4.0, 1.0),
    (4.5, 4.0, 1.0), (5.5, 4.0, 1.0), (6.5, 4.0, 1.0), (7.5, 4.0, 1.0),
    (8.5, 4.0, 1.0), (9.5, 4.0, 1.0), (10.5, 4.0, 1.0), (11.5, 4.0, 1.0),
    (12.5, 4.0, 1.0), (13.5, 4.0, 1.5), (15.0, 4.0, 1.0),
    (0.0, 3.0, 1.75), (1.75, 3.0, 1.0), (2.75, 3.0, 1.0), (3.75, 3.0, 1.0),
    (4.75, 3.0, 1.0), (5.75, 3.0, 1.0), (6.75, 3.0, 1.0), (7.75, 3.0, 1.0),
    (8.75, 3.0, 1.0), (9.75, 3.0, 1.0), (10.75, 3.0, 1.0), (11.75, 3.0, 1.0),
    (12.75, 3.0, 2.25), (15.0, 3.0, 1.0),
    (0.0, 2.0, 2.25), (2.25, 2.0, 1.0), (3.25, 2.0, 1.0), (4.25, 2.0, 1.0),
    (5.25, 2.0, 1.0), (6.25, 2.0, 1.0), (7.25, 2.0, 1.0), (8.25, 2.0, 1.0),
    (9.25, 2.0, 1.0), (10.25, 2.0, 1.0), (11.25, 2.0, 1.0), (12.25, 2.0, 1.75),
    (14.0, 2.0, 1.0), (15.0, 2.0, 1.0),
    (0.0, 1.0, 1.25), (1.25, 1.0, 1.25), (2.5, 1.0, 1.25), (3.75, 1.0, 6.25),
    (10.0, 1.0, 1.25), (11.25, 1.0, 1.25), (12.5, 1.0, 1.25), (13.75, 1.0, 1.25),
    (15.0, 1.0, 1.0),
    (0.0, 6.0, 1.0), (1.25, 6.0, 1.0), (2.25, 6.0, 1.0), (3.25, 6.0, 1.0),
    (4.25, 6.0, 1.0), (5.5, 6.0, 1.0), (6.5, 6.0, 1.0), (7.5, 6.0, 1.0),
    (8.5, 6.0, 1.0), (9.75, 6.0, 1.0), (10.75, 6.0, 1.0), (11.75, 6.0, 1.0),
    (12.75, 6.0, 1.0), (14.0, 6.0, 1.0), (15.0, 6.0, 1.0),
]

ENCODER_XY = (15.0 * U + U / 2, 6.0 * U + U / 2)
SCREEN_XY = (7.75 * U, 6.55 * U)
STAB_2U = (-11.938, 11.938)
STAB_6_25U = (-50.0, 50.0)


def key_center(x_u, y_u, w_u):
    return (
        ORIGIN_X + (x_u + w_u / 2) * U,
        ORIGIN_Y + (y_u + 0.5) * U,
    )


def rounded_rect_points(x, y, w, h, r, n=8):
    pts = []
    corners = [
        (x + w - r, y + h - r, 0, 90),
        (x + r, y + h - r, 90, 180),
        (x + r, y + r, 180, 270),
        (x + w - r, y + r, 270, 360),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def add_rect(msp, cx, cy, w, h, layer="CUT"):
    x0, y0 = cx - w / 2, cy - h / 2
    msp.add_lwpolyline(
        [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h), (x0, y0)],
        dxfattribs={"layer": layer, "closed": True},
    )


def add_circle(msp, cx, cy, d, layer="CUT"):
    msp.add_circle((cx, cy), d / 2, dxfattribs={"layer": layer})


def write_dxf(path: Path):
    doc = ezdxf.new("R2010")
    doc.layers.add("OUTLINE", color=3)
    doc.layers.add("CUT", color=1)
    doc.layers.add("STAB", color=5)
    doc.layers.add("INFO", color=7)
    msp = doc.modelspace()
    outline = rounded_rect_points(0, 0, PLATE_W, PLATE_H, 2.0)
    msp.add_lwpolyline(outline + [outline[0]], dxfattribs={"layer": "OUTLINE", "closed": True})
    for x_u, y_u, w_u in LAYOUT_KEYS:
        cx, cy = key_center(x_u, y_u, w_u)
        add_rect(msp, cx, cy, SWITCH, SWITCH, "CUT")
        if w_u >= 6.0:
            for ox in STAB_6_25U:
                add_rect(msp, cx + ox, cy, 7.0, 14.0, "STAB")
        elif w_u >= 2.0:
            for ox in STAB_2U:
                add_rect(msp, cx + ox, cy, 7.0, 14.0, "STAB")
    ex, ey = ORIGIN_X + ENCODER_XY[0], ORIGIN_Y + ENCODER_XY[1]
    add_circle(msp, ex, ey, ENC_D, "CUT")
    sx = ORIGIN_X + SCREEN_XY[0]
    sy = ORIGIN_Y + SCREEN_XY[1]
    add_rect(msp, sx, sy, SCREEN[0], SCREEN[1], "CUT")
    for p in [
        (4, 4), (PLATE_W - 4, 4), (4, PLATE_H - 4), (PLATE_W - 4, PLATE_H - 4),
        (PLATE_W / 2, 4), (PLATE_W / 2, PLATE_H - 4),
    ]:
        add_circle(msp, p[0], p[1], 2.4, "CUT")
    msp.add_text(
        "theodorismmmm 75% plate",
        dxfattribs={"layer": "INFO", "height": 3.0},
    ).set_placement((4, -8))
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.saveas(path)


def write_svg(path: Path):
    scale = 2.0
    pad = 20
    w = int(PLATE_W * scale + pad * 2)
    h = int(PLATE_H * scale + pad * 2)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#f4f4f2"/>',
        f'<g transform="translate({pad},{pad}) scale({scale},{scale})">',
        f'<rect x="0" y="0" width="{PLATE_W}" height="{PLATE_H}" rx="2" ry="2" fill="#d8d8d4" stroke="#222" stroke-width="0.4"/>',
    ]
    for x_u, y_u, w_u in LAYOUT_KEYS:
        cx, cy = key_center(x_u, y_u, w_u)
        x0, y0 = cx - SWITCH / 2, cy - SWITCH / 2
        lines.append(
            f'<rect x="{x0:.3f}" y="{y0:.3f}" width="{SWITCH}" height="{SWITCH}" fill="#111" stroke="none"/>'
        )
        spans = STAB_6_25U if w_u >= 6.0 else (STAB_2U if w_u >= 2.0 else ())
        for ox in spans:
            lines.append(
                f'<rect x="{cx + ox - 3.5:.3f}" y="{cy - 7:.3f}" width="7" height="14" fill="#333"/>'
            )
    ex, ey = ORIGIN_X + ENCODER_XY[0], ORIGIN_Y + ENCODER_XY[1]
    lines.append(f'<circle cx="{ex:.3f}" cy="{ey:.3f}" r="{ENC_D/2:.3f}" fill="#111"/>')
    sx = ORIGIN_X + SCREEN_XY[0] - SCREEN[0] / 2
    sy = ORIGIN_Y + SCREEN_XY[1] - SCREEN[1] / 2
    lines.append(
        f'<rect x="{sx:.3f}" y="{sy:.3f}" width="{SCREEN[0]}" height="{SCREEN[1]}" rx="1" fill="#111"/>'
    )
    for p in [
        (4, 4), (PLATE_W - 4, 4), (4, PLATE_H - 4), (PLATE_W - 4, PLATE_H - 4),
        (PLATE_W / 2, 4), (PLATE_W / 2, PLATE_H - 4),
    ]:
        lines.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="1.2" fill="#111"/>')
    lines.append("</g>")
    lines.append(
        f'<text x="{pad}" y="{h - 6}" font-family="monospace" font-size="12" fill="#333">theodorismmmm — 75% MX plate</text>'
    )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines))


def write_meta(path: Path):
    meta = {
        "author": "theodorismmmm",
        "layout": "75%",
        "unit_mm": U,
        "switch_hole_mm": SWITCH,
        "plate_size_mm": [PLATE_W, PLATE_H],
        "thickness_mm": PLATE_THICK,
        "material": "aluminum_or_FR4",
        "features": ["mx_cutouts", "stabilizer_slots", "encoder_hole", "screen_window"],
    }
    path.write_text(json.dumps(meta, indent=2))


def main():
    mech = ROOT / "mechanical"
    plate_dir = ROOT / "cad" / "plate"
    write_dxf(mech / "plate.dxf")
    write_dxf(plate_dir / "plate.dxf")
    write_svg(mech / "plate.svg")
    write_svg(plate_dir / "plate.svg")
    write_meta(plate_dir / "plate_meta.json")
    print("plate dxf/svg written")


if __name__ == "__main__":
    main()
