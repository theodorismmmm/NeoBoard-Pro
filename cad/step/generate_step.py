#!/usr/bin/env python3
import json
import math
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
D = json.loads((ROOT / "cad" / "common" / "layout60.json").read_text())
KB, SB, J = D["keyboard"], D["sidebar"], D["join"]
TILT = KB["tilt_deg"]
COS = math.cos(math.radians(TILT))


def tilt_loc(x, y, z=0.0):
    return cq.Location(cq.Vector(0, 0, KB["h_front"])) * cq.Location(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), TILT) * cq.Location(cq.Vector(x, y, z))


def rrect_solid(w, d, r, h):
    return cq.Workplane("XY").rect(w, d).extrude(h).edges("|Z").fillet(min(r, w / 2 - 0.05, d / 2 - 0.05))


def wedge(w, d):
    hf, hb = KB["h_front"], KB["h_back"]
    dp = d * COS
    prof = cq.Workplane("YZ").polyline([(0, 0), (dp, 0), (dp, hb), (0, hf)]).close().extrude(w)
    plan = rrect_solid(w, dp, KB["corner_r"], 60).translate((w / 2, dp / 2, -5))
    return prof.intersect(plan)


def pocket(cx, cy, w, d, r, z0, h):
    return rrect_solid(w, d, r, h).translate((cx, cy, z0)).val().moved(tilt_loc(0, 0, 0))


def tub(w, d, well, recesses, join_side):
    body = wedge(w, d)
    cuts = [pocket(well[0] + well[2] / 2, well[1] + well[3] / 2, well[2], well[3], KB["well_r"], KB["floor_z"], -KB["floor_z"] + 5)]
    for cx, cy, rw, rd, depth in recesses:
        cuts.append(pocket(cx, cy, rw, rd, 1.2, -depth, depth + 5))
    for c in cuts:
        body = body.cut(cq.Workplane().add(c))
    x_face = w if join_side == "right" else 0.0
    sgn = -1 if join_side == "right" else 1
    for y in J["magnet_ys"]:
        cyl = cq.Workplane("YZ").circle((J["magnet_d"] + 0.15) / 2).extrude(J["magnet_h"] + 0.3).translate((x_face if sgn > 0 else x_face - J["magnet_h"] - 0.3, y * COS, J["magnet_z"]))
        body = body.cut(cyl)
    slot = cq.Workplane("YZ").rect(J["pogo_slot"][0], J["pogo_slot"][1]).extrude(J["pogo_slot"][2]).translate((x_face if sgn > 0 else x_face - J["pogo_slot"][2], J["pogo_y"], J["pogo_z"]))
    body = body.cut(slot)
    return body


def kb_case():
    ms, kn = D["mini_screen"], D["knob"]
    body = tub(KB["width"], KB["depth"], KB["well"], [(ms["cx"], ms["cy"], ms["recess_w"], ms["recess_d"], ms["depth"])], "right")
    hole = cq.Workplane().add(cq.Workplane("XY").circle(3.7).extrude(30).translate((kn["cx"], kn["cy"], -20)).val().moved(tilt_loc(0, 0, 0)))
    return body.cut(hole)


def sb_case():
    bs, ol = D["big_screen"], D["oled"]
    return tub(SB["width"], SB["depth"], SB["well"], [(bs["cx"], bs["cy"], bs["recess_w"], bs["recess_d"], bs["depth"]), (ol["cx"], ol["cy"], ol["recess_w"], ol["recess_d"], ol["depth"])], "left")


def plate():
    w = KB["well"]
    pw, pd = w[2] - 0.6, w[3] - 0.6
    p = cq.Workplane("XY").rect(pw, pd).extrude(KB["plate_t"]).edges("|Z").fillet(1.0)
    pts = [(k["cx"] - (w[0] + 0.3) - pw / 2, k["cy"] - (w[1] + 0.3) - pd / 2) for k in D["keys"]]
    p = p.faces(">Z").workplane().pushPoints(pts).rect(14, 14).cutThruAll()
    st = []
    for k in D["keys"]:
        if k["w_u"] >= 2:
            off = 50.0 if k["w_u"] >= 6 else 11.938
            for s in (-off, off):
                st.append((k["cx"] - (w[0] + 0.3) - pw / 2 + s, k["cy"] - (w[1] + 0.3) - pd / 2 - 0.5))
    return p.faces(">Z").workplane().pushPoints(st).rect(7, 15).cutThruAll()


def knob():
    kn = D["knob"]
    k = cq.Workplane("XY").circle(kn["d"] / 2).extrude(kn["h"]).faces(">Z").edges().chamfer(0.9)
    k = k.faces("<Z").workplane().circle(3.05).cutBlind(-(kn["h"] - 2.5))
    return k


def magnets():
    r = cq.Workplane("XY")
    for i, y in enumerate(J["magnet_ys"]):
        r = r.union(cq.Workplane("XY").circle(J["magnet_d"] / 2).extrude(J["magnet_h"]).translate((0, y, 0)))
    return r


def pins():
    r = cq.Workplane("XY")
    for y in J["pin_ys"]:
        r = r.union(cq.Workplane("XY").circle(J["pin_d"] / 2).extrude(J["pin_len"] + 2).faces(">Z").edges().chamfer(0.4).translate((0, y, 0)))
    return r


def export(name, wp):
    cq.exporters.export(wp, str(OUT / f"{name}.step"))
    print("step", name)


def main():
    export("case", kb_case())
    export("sidebar_case", sb_case())
    export("plate", plate())
    export("knob", knob())
    export("join_magnets", magnets())
    export("join_align_pins", pins())


if __name__ == "__main__":
    main()
