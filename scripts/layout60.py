#!/usr/bin/env python3
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
U = 19.05

KB = {
    "width": 303.75,
    "depth": 128.25,
    "h_front": 15.0,
    "h_back": 24.0,
    "bezel_side": 9.0,
    "bezel_front": 9.0,
    "corner_r": 6.0,
    "chamfer": 0.7,
    "well_clearance": 0.9,
    "well_r": 1.5,
    "plate_z": -5.5,
    "plate_t": 1.5,
    "floor_z": -11.0,
    "cap_z": 1.1,
}
KB["tilt_deg"] = math.degrees(math.atan((KB["h_back"] - KB["h_front"]) / KB["depth"]))
KB["key_x0"] = KB["bezel_side"]
KB["key_y0"] = KB["bezel_front"]
KB["well"] = [
    KB["key_x0"] - KB["well_clearance"],
    KB["key_y0"] - KB["well_clearance"],
    15 * U + 2 * KB["well_clearance"],
    5 * U + 2 * KB["well_clearance"],
]
STRIP_Y0 = KB["well"][1] + KB["well"][3]
STRIP_CY = (STRIP_Y0 + KB["depth"]) / 2

KNOB = {"cx": 285.0, "cy": STRIP_CY, "d": 17.0, "h": 11.0, "lift": 0.8}
MINI_SCREEN = {
    "cx": KNOB["cx"] - KNOB["d"] / 2 - 5.5 - 17.0,
    "cy": STRIP_CY,
    "recess_w": 36.0,
    "recess_d": 18.0,
    "glass_w": 35.2,
    "glass_d": 17.2,
    "active_w": 24.9,
    "active_d": 14.0,
    "depth": 1.6,
    "part": "1.14in ST7789 IPS 240x135",
}
LOGO = {"x": KB["bezel_side"] + 1.5, "cy": STRIP_CY, "text": "NEOBOARD PRO", "size": 3.0}

SB = {
    "width": 74.2,
    "depth": KB["depth"],
    "h_front": KB["h_front"],
    "h_back": KB["h_back"],
    "corner_r": 6.0,
    "chamfer": 0.7,
    "well_clearance": 0.9,
    "well_r": 1.5,
    "bezel_front": 7.0,
    "attach_gap": 0.3,
    "detach_gap": 30.0,
}
SB["key_x0"] = (SB["width"] - 3 * U) / 2
SB["key_y0"] = SB["bezel_front"]
SB["well"] = [
    SB["key_x0"] - SB["well_clearance"],
    SB["key_y0"] - SB["well_clearance"],
    3 * U + 2 * SB["well_clearance"],
    3 * U + 2 * SB["well_clearance"],
]
OLED = {
    "x0": SB["well"][0],
    "y0": SB["well"][1] + SB["well"][3] + 2.85,
    "recess_w": 47.0,
    "recess_d": 11.0,
    "active_w": 41.0,
    "active_d": 7.4,
    "depth": 1.4,
    "part": "2.23in SSD1305 OLED 128x32",
}
OLED["cx"] = OLED["x0"] + OLED["recess_w"] / 2
OLED["cy"] = OLED["y0"] + OLED["recess_d"] / 2
LED = {"cx": SB["well"][0] + SB["well"][2] - 5.0, "cy": OLED["cy"], "d": 2.2}
BIG_SCREEN = {
    "cx": SB["width"] / 2,
    "recess_w": 56.0,
    "recess_d": 41.0,
    "glass_w": 55.2,
    "glass_d": 40.2,
    "active_w": 48.96,
    "active_d": 36.72,
    "depth": 1.8,
    "part": "2.4in ST7789V IPS 240x320",
}
BIG_SCREEN["cy"] = OLED["y0"] + OLED["recess_d"] + 3.0 + BIG_SCREEN["recess_d"] / 2

JOIN = {
    "magnet_d": 6.0,
    "magnet_h": 3.0,
    "magnet_ys": [16.0, 46.0, 82.0, 112.0],
    "magnet_z": 7.0,
    "pin_d": 3.0,
    "pin_len": 4.0,
    "pin_ys": [30.0, 98.0],
    "pin_z": 7.0,
    "pogo_y": 64.0,
    "pogo_z": 7.5,
    "pogo_count": 6,
    "pogo_pitch": 2.54,
    "pogo_slot": [20.0, 5.0, 1.6],
}

PROFILE = {
    "num": {"h": 9.0, "tilt": 7.0},
    "top": {"h": 8.0, "tilt": 3.0},
    "home": {"h": 7.5, "tilt": 0.0},
    "shift": {"h": 8.1, "tilt": -4.0},
    "bottom": {"h": 8.1, "tilt": -5.0},
    "macro": {"h": 7.5, "tilt": 0.0},
}
CAP = {"gap": 0.95, "top_inset_x": 2.75, "top_inset_y": 2.2, "top_shift_y": 0.6, "dish": 0.5, "base_r": 0.9, "top_r": 2.0}

ROWS = [
    ("num", [
        ("esc", 1, "mod", ["Esc"], "text"),
        ("1", 1, "alpha", ["!", "1"], "dual"),
        ("2", 1, "alpha", ["@", "2"], "dual"),
        ("3", 1, "alpha", ["#", "3"], "dual"),
        ("4", 1, "alpha", ["$", "4"], "dual"),
        ("5", 1, "alpha", ["%", "5"], "dual"),
        ("6", 1, "alpha", ["^", "6"], "dual"),
        ("7", 1, "alpha", ["&", "7"], "dual"),
        ("8", 1, "alpha", ["*", "8"], "dual"),
        ("9", 1, "alpha", ["(", "9"], "dual"),
        ("0", 1, "alpha", [")", "0"], "dual"),
        ("minus", 1, "alpha", ["_", "-"], "dual"),
        ("equal", 1, "alpha", ["+", "="], "dual"),
        ("bspc", 2, "mod", ["Backspace"], "text"),
    ]),
    ("top", [
        ("tab", 1.5, "mod", ["Tab"], "text"),
        *[(c.lower(), 1, "alpha", [c], "letter") for c in "QWERTYUIOP"],
        ("lbkt", 1, "alpha", ["{", "["], "dual"),
        ("rbkt", 1, "alpha", ["}", "]"], "dual"),
        ("bslh", 1.5, "alpha", ["|", "\\"], "dual"),
    ]),
    ("home", [
        ("caps", 1.75, "mod", ["Caps Lock"], "text"),
        *[(c.lower(), 1, "alpha", [c], "letter") for c in "ASDFGHJKL"],
        ("semi", 1, "alpha", [":", ";"], "dual"),
        ("quote", 1, "alpha", ['"', "'"], "dual"),
        ("enter", 2.25, "mod", ["Enter"], "text"),
    ]),
    ("shift", [
        ("lshift", 2.25, "mod", ["Shift"], "text"),
        *[(c.lower(), 1, "alpha", [c], "letter") for c in "ZXCVBNM"],
        ("comma", 1, "alpha", ["<", ","], "dual"),
        ("dot", 1, "alpha", [">", "."], "dual"),
        ("slash", 1, "alpha", ["?", "/"], "dual"),
        ("rshift", 2.75, "mod", ["Shift"], "text"),
    ]),
    ("bottom", [
        ("lctrl", 1.25, "mod", ["Ctrl"], "text"),
        ("lgui", 1.25, "mod", ["Win"], "winlogo"),
        ("lalt", 1.25, "mod", ["Alt"], "text"),
        ("space", 6.25, "alpha", [], "none"),
        ("ralt", 1.25, "mod", ["Alt"], "text"),
        ("fn", 1.25, "mod", ["Fn"], "text"),
        ("menu", 1.25, "mod", ["Menu"], "text"),
        ("rctrl", 1.25, "mod", ["Ctrl"], "text"),
    ]),
]


def cap_dims(w_u, row):
    bw = w_u * U - CAP["gap"]
    bd = U - CAP["gap"]
    tw = bw - 2 * CAP["top_inset_x"]
    td = bd - 2 * CAP["top_inset_y"]
    p = PROFILE[row]
    return {"base_w": round(bw, 4), "base_d": round(bd, 4), "top_w": round(tw, 4), "top_d": round(td, 4), "h": p["h"], "tilt": p["tilt"]}


def build():
    keys = []
    for r, (row, items) in enumerate(ROWS):
        x_u = 0.0
        for c, (kid, w, kind, legend, style) in enumerate(items):
            cx = KB["key_x0"] + (x_u + w / 2) * U
            cy = KB["key_y0"] + (4 - r + 0.5) * U
            keys.append({
                "id": kid, "row": row, "matrix": [r, c], "x_u": x_u, "y_u": r, "w_u": w,
                "cx": round(cx, 4), "cy": round(cy, 4), "kind": kind, "legend": legend, "style": style,
                "stab": w >= 2, **cap_dims(w, row),
            })
            x_u += w
        assert abs(x_u - 15.0) < 1e-6, (row, x_u)
    macro = []
    for i in range(6):
        col, rr = i % 2, i // 2
        cx = SB["key_x0"] + (col * 1.5 + 0.75) * U
        cy = SB["key_y0"] + (2 - rr + 0.5) * U
        macro.append({"id": f"m{i+1}", "row": "macro", "matrix": [rr, col], "w_u": 1.5, "cx": round(cx, 4), "cy": round(cy, 4),
                      "kind": "alpha", "legend": [f"M{i+1}"], "style": "center", "stab": False, **cap_dims(1.5, "macro")})
    data = {
        "name": "NeoBoard Pro 60",
        "author": "theodorismmmm",
        "unit": U,
        "keyboard": KB, "knob": KNOB, "mini_screen": MINI_SCREEN, "logo": LOGO,
        "sidebar": SB, "oled": OLED, "led": LED, "big_screen": BIG_SCREEN,
        "join": JOIN, "profile": PROFILE, "cap": CAP,
        "keys": keys, "macro_keys": macro,
    }
    return data


def write_scad(d, path):
    kb, sb = d["keyboard"], d["sidebar"]
    lines = ["U = 19.05;"]
    scalars = {
        "KB_W": kb["width"], "KB_D": kb["depth"], "KB_H_FRONT": kb["h_front"], "KB_H_BACK": kb["h_back"],
        "KB_TILT": round(kb["tilt_deg"], 5), "KB_R": kb["corner_r"], "KB_CHAMFER": kb["chamfer"],
        "KB_PLATE_Z": kb["plate_z"], "KB_PLATE_T": kb["plate_t"], "KB_FLOOR_Z": kb["floor_z"], "KB_CAP_Z": kb["cap_z"],
        "KB_KEY_X0": kb["key_x0"], "KB_KEY_Y0": kb["key_y0"],
        "KNOB_CX": d["knob"]["cx"], "KNOB_CY": d["knob"]["cy"], "KNOB_D": d["knob"]["d"], "KNOB_H": d["knob"]["h"], "KNOB_LIFT": d["knob"]["lift"],
        "MINI_CX": d["mini_screen"]["cx"], "MINI_CY": d["mini_screen"]["cy"], "MINI_W": d["mini_screen"]["recess_w"],
        "MINI_D": d["mini_screen"]["recess_d"], "MINI_DEPTH": d["mini_screen"]["depth"],
        "SB_W": sb["width"], "SB_D": sb["depth"], "SB_KEY_X0": sb["key_x0"], "SB_KEY_Y0": sb["key_y0"],
        "SB_ATTACH_GAP": sb["attach_gap"], "SB_DETACH_GAP": sb["detach_gap"],
        "OLED_CX": d["oled"]["cx"], "OLED_CY": d["oled"]["cy"], "OLED_W": d["oled"]["recess_w"], "OLED_D": d["oled"]["recess_d"], "OLED_DEPTH": d["oled"]["depth"],
        "LED_CX": d["led"]["cx"], "LED_CY": d["led"]["cy"], "LED_D": d["led"]["d"],
        "BIG_CX": d["big_screen"]["cx"], "BIG_CY": d["big_screen"]["cy"], "BIG_W": d["big_screen"]["recess_w"],
        "BIG_D": d["big_screen"]["recess_d"], "BIG_DEPTH": d["big_screen"]["depth"],
        "MAGNET_D": d["join"]["magnet_d"], "MAGNET_H": d["join"]["magnet_h"], "MAGNET_Z": d["join"]["magnet_z"],
        "PIN_D": d["join"]["pin_d"], "PIN_LEN": d["join"]["pin_len"], "PIN_Z": d["join"]["pin_z"],
        "POGO_Y": d["join"]["pogo_y"], "POGO_Z": d["join"]["pogo_z"], "POGO_N": d["join"]["pogo_count"], "POGO_PITCH": d["join"]["pogo_pitch"],
        "CAP_GAP": d["cap"]["gap"], "CAP_INSET_X": d["cap"]["top_inset_x"], "CAP_INSET_Y": d["cap"]["top_inset_y"],
        "CAP_SHIFT_Y": d["cap"]["top_shift_y"], "CAP_DISH": d["cap"]["dish"],
    }
    for k, v in scalars.items():
        lines.append(f"{k} = {round(v, 5)};")
    lines.append("KB_WELL = [" + ", ".join(str(round(v, 4)) for v in kb["well"]) + "];")
    lines.append("SB_WELL = [" + ", ".join(str(round(v, 4)) for v in sb["well"]) + "];")
    lines.append("MAGNET_YS = [" + ", ".join(str(v) for v in d["join"]["magnet_ys"]) + "];")
    lines.append("PIN_YS = [" + ", ".join(str(v) for v in d["join"]["pin_ys"]) + "];")
    lines.append("PROFILES = [" + ", ".join(f'["{k}", {v["h"]}, {v["tilt"]}]' for k, v in d["profile"].items()) + "];")
    lines.append("")
    lines.append("LAYOUT_KEYS = [")
    rows = []
    for k in d["keys"]:
        lab = k["legend"][-1] if k["legend"] else ""
        lab = lab.replace("\\", "\\\\").replace('"', '\\"')
        rows.append(f'    [{k["cx"]}, {k["cy"]}, {k["w_u"]}, "{k["row"]}", "{k["kind"]}", "{lab}", {k["matrix"][0]}, {k["matrix"][1]}]')
    lines.append(",\n".join(rows))
    lines.append("];")
    lines.append("")
    lines.append("MACRO_KEYS = [")
    lines.append(",\n".join(f'    [{k["cx"]}, {k["cy"]}, {k["w_u"]}, "macro", "alpha", "{k["legend"][0]}", {k["matrix"][0]}, {k["matrix"][1]}]' for k in d["macro_keys"]))
    lines.append("];")
    lines.append("")
    lines.append("STABS = [")
    lines.append(",\n".join(f'    [{k["cx"]}, {k["cy"]}, {k["w_u"]}]' for k in d["keys"] if k["stab"]))
    lines.append("];")
    path.write_text("\n".join(lines) + "\n")


def main():
    d = build()
    out = ROOT / "cad" / "common"
    out.mkdir(parents=True, exist_ok=True)
    (out / "layout60.json").write_text(json.dumps(d, indent=1))
    write_scad(d, out / "layout.scad")
    print(len(d["keys"]), "keys +", len(d["macro_keys"]), "macro keys")


if __name__ == "__main__":
    main()
