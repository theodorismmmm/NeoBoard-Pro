#!/usr/bin/env python3
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).resolve().parent
U = 19.05
CASE_W = 322.0
CASE_H = 138.0
CASE_Z = 12.0
FILLET = 3.0
INNER = 6.0
WEIGHT_W = 180.0
WEIGHT_H = 55.0
WEIGHT_Z = 4.0
SIDEBAR_W = 86.0
SIDEBAR_H = 138.0
KNOB_D = 22.0
KNOB_H = 14.0
SHAFT_D = 6.0


def case_bottom():
    outer = cq.Workplane("XY").box(CASE_W, CASE_H, CASE_Z, centered=(True, True, False))
    outer = outer.edges("|Z").fillet(FILLET)
    cavity = (
        cq.Workplane("XY")
        .workplane(offset=2.5)
        .box(CASE_W - 2 * INNER, CASE_H - 2 * INNER, CASE_Z, centered=(True, True, False))
    )
    recess = (
        cq.Workplane("XY")
        .workplane(offset=-0.05)
        .transformed(offset=(0, -8, 0))
        .box(WEIGHT_W, WEIGHT_H, 1.6, centered=(True, True, False))
    )
    part = outer.cut(cavity).cut(recess)
    return part


def case_weight():
    return (
        cq.Workplane("XY")
        .box(WEIGHT_W - 0.4, WEIGHT_H - 0.4, WEIGHT_Z, centered=(True, True, False))
        .edges("|Z")
        .fillet(2.5)
    )


def case_top():
    z = 10.5
    outer = cq.Workplane("XY").box(CASE_W, CASE_H, z, centered=(True, True, False))
    outer = outer.edges("|Z").fillet(FILLET)
    cavity = (
        cq.Workplane("XY")
        .workplane(offset=2.0)
        .box(CASE_W - 2 * INNER, CASE_H - 2 * INNER, z, centered=(True, True, False))
    )
    return outer.cut(cavity)


def sidebar_case():
    z = 10.5
    outer = cq.Workplane("XY").box(SIDEBAR_W, SIDEBAR_H, z, centered=(True, True, False))
    outer = outer.edges("|Z").fillet(FILLET)
    cavity = (
        cq.Workplane("XY")
        .workplane(offset=2.0)
        .box(SIDEBAR_W - 8, SIDEBAR_H - 8, z, centered=(True, True, False))
    )
    screen = (
        cq.Workplane("XY")
        .workplane(offset=z - 1.5)
        .transformed(offset=(0, 28, 0))
        .box(58, 42, 3, centered=(True, True, False))
    )
    oled = (
        cq.Workplane("XY")
        .workplane(offset=z - 1.2)
        .transformed(offset=(0, -45, 0))
        .box(28, 14, 3, centered=(True, True, False))
    )
    return outer.cut(cavity).cut(screen).cut(oled)


def knob():
    body = cq.Workplane("XY").circle(KNOB_D / 2).extrude(KNOB_H * 0.55)
    taper = (
        cq.Workplane("XY")
        .workplane(offset=KNOB_H * 0.55)
        .circle(KNOB_D / 2)
        .workplane(offset=KNOB_H * 0.45)
        .circle((KNOB_D - 2.5) / 2)
        .loft()
    )
    solid = body.union(taper)
    bore = cq.Workplane("XY").circle((SHAFT_D + 0.15) / 2).extrude(KNOB_H * 0.55)
    return solid.cut(bore)


def plate():
    t = 1.5
    pw = CASE_W - 2 * INNER
    ph = CASE_H - 2 * INNER
    plate = cq.Workplane("XY").box(pw, ph, t, centered=(True, True, False))
    plate = plate.edges("|Z").fillet(1.5)
    ox = -(16 * U) / 2
    oy = -(7.2 * U) / 2
    keys = [
        (0.0, 5.0, 1.0), (1.0, 5.0, 1.0), (2.0, 5.0, 1.0), (3.0, 5.0, 1.0),
        (4.0, 5.0, 1.0), (5.0, 5.0, 1.0), (6.0, 5.0, 1.0), (7.0, 5.0, 1.0),
        (8.0, 5.0, 1.0), (9.0, 5.0, 1.0), (10.0, 5.0, 1.0), (11.0, 5.0, 1.0),
        (12.0, 5.0, 1.0), (13.0, 5.0, 1.0), (14.0, 5.0, 1.0), (15.0, 5.0, 1.0),
        (3.75, 1.0, 6.25), (0.0, 2.0, 2.25), (12.75, 3.0, 2.25),
    ]
    for x_u, y_u, w_u in keys:
        cx = ox + (x_u + w_u / 2) * U
        cy = oy + (y_u + 0.5) * U
        hole = (
            cq.Workplane("XY")
            .transformed(offset=(cx, cy, -0.1))
            .box(14, 14, t + 0.2, centered=(True, True, False))
        )
        plate = plate.cut(hole)
    return plate




def magnet_row():
    mags = None
    for i, y in enumerate([-50.0, -20.0, 20.0, 50.0]):
        cyl = cq.Workplane("YZ").transformed(offset=(0, y, 6)).circle(3.0).extrude(3.0)
        mags = cyl if mags is None else mags.union(cyl)
    return mags


def align_pins():
    pins = None
    for y in [-35.0, 35.0]:
        pin = cq.Workplane("YZ").transformed(offset=(0, y, 6)).circle(1.5).extrude(5.0)
        pins = pin if pins is None else pins.union(pin)
    return pins

def export(name, workplane):
    path = OUT / name
    cq.exporters.export(workplane, str(path))
    print(f"wrote {path}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    export("case_bottom.step", case_bottom())
    export("case_top.step", case_top())
    export("case_weight.step", case_weight())
    export("sidebar_case.step", sidebar_case())
    export("knob.step", knob())
    export("plate.step", plate())
    export("join_magnets.step", magnet_row())
    export("join_align_pins.step", align_pins())


if __name__ == "__main__":
    main()
