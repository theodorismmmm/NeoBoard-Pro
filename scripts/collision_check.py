#!/usr/bin/env python3
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "cad" / "common" / "layout60.json").read_text())


def cap_box(k):
    return (k["cx"] - k["base_w"] / 2, k["cy"] - k["base_d"] / 2, k["cx"] + k["base_w"] / 2, k["cy"] + k["base_d"] / 2)


def rect(cx, cy, w, d):
    return (cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2)


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def gap(a, b):
    dx = max(b[0] - a[2], a[0] - b[2], 0.0)
    dy = max(b[1] - a[3], a[1] - b[3], 0.0)
    return math.hypot(dx, dy)


def inside(a, w, margin=0.0):
    return a[0] >= w[0] + margin and a[1] >= w[1] + margin and a[2] <= w[0] + w[2] - margin and a[3] <= w[1] + w[3] - margin


def check(keys, well, obstacles, outline):
    res = {"keys": len(keys), "cap_cap_overlaps": [], "cap_obstacle_overlaps": [], "caps_outside_well": [], "min_gap_mm": {}}
    boxes = [(k["id"], cap_box(k)) for k in keys]
    gaps = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if overlap(boxes[i][1], boxes[j][1]):
                res["cap_cap_overlaps"].append([boxes[i][0], boxes[j][0]])
            gaps.append(gap(boxes[i][1], boxes[j][1]))
    res["min_gap_mm"]["cap_to_cap"] = round(min(gaps), 3)
    for name, ob in obstacles.items():
        g = []
        for kid, b in boxes:
            if overlap(b, ob):
                res["cap_obstacle_overlaps"].append([kid, name])
            g.append(gap(b, ob))
        res["min_gap_mm"]["cap_to_" + name] = round(min(g), 3)
    for kid, b in boxes:
        if not inside(b, well):
            res["caps_outside_well"].append(kid)
    res["min_gap_mm"]["cap_to_well_wall"] = round(min(min(b[0] - well[0], b[1] - well[1], well[0] + well[2] - b[2], well[1] + well[3] - b[3]) for _, b in boxes), 3)
    for name, ob in obstacles.items():
        if not (ob[0] >= 0 and ob[1] >= 0 and ob[2] <= outline[0] and ob[3] <= outline[1]):
            res["cap_obstacle_overlaps"].append(["outline", name])
        if overlap(ob, (well[0], well[1], well[0] + well[2], well[1] + well[3])):
            res["cap_obstacle_overlaps"].append(["key_well", name])
    res["pass"] = not (res["cap_cap_overlaps"] or res["cap_obstacle_overlaps"] or res["caps_outside_well"])
    return res


def main():
    kb, sb = D["keyboard"], D["sidebar"]
    ms, kn, bs, ol, led = D["mini_screen"], D["knob"], D["big_screen"], D["oled"], D["led"]
    kb_obs = {
        "mini_screen": rect(ms["cx"], ms["cy"], ms["recess_w"], ms["recess_d"]),
        "knob": rect(kn["cx"], kn["cy"], kn["d"], kn["d"]),
    }
    sb_obs = {
        "big_screen": rect(bs["cx"], bs["cy"], bs["recess_w"], bs["recess_d"]),
        "oled": rect(ol["cx"], ol["cy"], ol["recess_w"], ol["recess_d"]),
        "led": rect(led["cx"], led["cy"], led["d"] + 0.6, led["d"] + 0.6),
    }
    r1 = check(D["keys"], kb["well"], kb_obs, (kb["width"], kb["depth"]))
    r2 = check(D["macro_keys"], sb["well"], sb_obs, (sb["width"], sb["depth"]))
    sg = gap(kb_obs["mini_screen"], kb_obs["knob"])
    out = {"method": "2D axis-aligned bounding boxes of keycap bases (largest footprint) vs screen recesses, knob, LED and case key-well, in the tilted top-plate frame",
           "keyboard": r1, "sidebar": r2, "mini_screen_to_knob_gap_mm": round(sg, 3), "pass": r1["pass"] and r2["pass"] and sg > 0}
    (ROOT / "docs" / "collision_check_layout.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"pass": out["pass"], "keyboard": r1["min_gap_mm"], "sidebar": r2["min_gap_mm"], "keys": [r1["keys"], r2["keys"]]}))
    sys.exit(0 if out["pass"] else 1)


if __name__ == "__main__":
    main()
