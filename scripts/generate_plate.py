#!/usr/bin/env python3
import json
import math
from pathlib import Path

import ezdxf

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "cad" / "common" / "layout60.json").read_text())
KB = D["keyboard"]
SWITCH = 14.0
STAB_2U = 11.938
STAB_6U25 = 50.0
STAB = (7.0, 15.0)
WELL = KB["well"]
PLATE_W = WELL[2] - 0.6
PLATE_H = WELL[3] - 0.6
PX0 = WELL[0] + 0.3
PY0 = WELL[1] + 0.3


def key_centers():
    for k in D["keys"]:
        yield k, k["cx"] - PX0, PLATE_H - (k["cy"] - PY0)


def stab_offsets(w):
    if w >= 6.0:
        return (-STAB_6U25, STAB_6U25)
    if w >= 2.0:
        return (-STAB_2U, STAB_2U)
    return ()


def rounded_rect_points(x, y, w, h, r, n=8):
    pts = []
    for cx, cy, a0 in ((x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180), (x + w - r, y + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def tabs():
    for fx in (0.18, 0.5, 0.82):
        for y in (0.0, PLATE_H):
            yield PLATE_W * fx, y


def write_dxf(path):
    doc = ezdxf.new("R2010")
    for name, c in (("OUTLINE", 3), ("CUT", 1), ("STAB", 5), ("INFO", 7)):
        doc.layers.add(name, color=c)
    msp = doc.modelspace()
    o = rounded_rect_points(0, 0, PLATE_W, PLATE_H, 1.0)
    msp.add_lwpolyline(o + [o[0]], dxfattribs={"layer": "OUTLINE", "closed": True})

    def rect(cx, cy, w, h, layer):
        x0, y0 = cx - w / 2, cy - h / 2
        msp.add_lwpolyline([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h), (x0, y0)], dxfattribs={"layer": layer, "closed": True})

    for k, cx, cy in key_centers():
        rect(cx, cy, SWITCH, SWITCH, "CUT")
        for ox in stab_offsets(k["w_u"]):
            rect(cx + ox, cy + 0.5, STAB[0], STAB[1], "STAB")
    for x, y in tabs():
        rect(x, y, 12.0, 3.0, "CUT")
    msp.add_text("theodorismmmm NeoBoard Pro 60% plate", dxfattribs={"layer": "INFO", "height": 3.0}).set_placement((4, -8))
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.saveas(path)


def write_svg(path):
    s, pad = 2.0, 20
    w, h = int(PLATE_W * s + 2 * pad), int(PLATE_H * s + 2 * pad + 20)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           f'<rect width="{w}" height="{h}" fill="#f4f4f2"/>',
           f'<g transform="translate({pad},{pad}) scale({s})">',
           f'<rect width="{PLATE_W:.3f}" height="{PLATE_H:.3f}" rx="1" fill="#d8d8d4" stroke="#222" stroke-width="0.4"/>']
    for k, cx, cy in key_centers():
        sy = PLATE_H - cy
        out.append(f'<rect x="{cx - SWITCH / 2:.3f}" y="{sy - SWITCH / 2:.3f}" width="{SWITCH}" height="{SWITCH}" fill="#111"/>')
        for ox in stab_offsets(k["w_u"]):
            out.append(f'<rect x="{cx + ox - STAB[0] / 2:.3f}" y="{sy - 0.5 - STAB[1] / 2:.3f}" width="{STAB[0]}" height="{STAB[1]}" fill="#333"/>')
    for x, y in tabs():
        out.append(f'<rect x="{x - 6:.3f}" y="{PLATE_H - y - 1.5:.3f}" width="12" height="3" fill="#f4f4f2"/>')
    out.append("</g>")
    out.append(f'<text x="{pad}" y="{h - 8}" font-family="monospace" font-size="12" fill="#333">theodorismmmm - NeoBoard Pro 60% MX plate</text>')
    out.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out))


def write_meta(path):
    meta = {"author": "theodorismmmm", "layout": "ANSI 60% (61 keys)", "unit_mm": D["unit"], "switch_hole_mm": SWITCH,
            "plate_size_mm": [round(PLATE_W, 3), round(PLATE_H, 3)], "thickness_mm": KB["plate_t"],
            "stabilizers": {"2u_2.25u_2.75u_mm": STAB_2U * 2, "6.25u_mm": STAB_6U25 * 2},
            "keys": len(D["keys"]), "mount": "gasket strips + 6 flex tabs"}
    path.write_text(json.dumps(meta, indent=2))


def main():
    for p in (ROOT / "cad" / "plate" / "plate.dxf", ROOT / "mechanical" / "plate.dxf"):
        write_dxf(p)
    for p in (ROOT / "cad" / "plate" / "plate.svg", ROOT / "mechanical" / "plate.svg"):
        write_svg(p)
    write_meta(ROOT / "cad" / "plate" / "plate_meta.json")
    print("plate ok", len(D["keys"]))


if __name__ == "__main__":
    main()
