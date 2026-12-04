include <../common/parameters.scad>

PLATE_W = KB_WELL[2] - 0.6;
PLATE_D = KB_WELL[3] - 0.6;
PX0 = KB_WELL[0] + 0.3;
PY0 = KB_WELL[1] + 0.3;

module plate_2d() {
    difference() {
        translate([PLATE_W / 2, PLATE_D / 2]) rrect2d(PLATE_W, PLATE_D, 1.0);
        for (k = LAYOUT_KEYS) {
            translate([k[0] - PX0, k[1] - PY0]) {
                square([SWITCH_HOLE, SWITCH_HOLE], center=true);
                if (k[2] >= 2.0)
                    for (x = (k[2] >= 6.0 ? [-STAB_6U25, STAB_6U25] : [-STAB_2U, STAB_2U]))
                        translate([x, -0.5]) square([STAB_W, STAB_H], center=true);
            }
        }
        for (x = [0.18, 0.5, 0.82])
            for (y = [0, PLATE_D])
                translate([PLATE_W * x, y]) square([12, 3], center=true);
    }
}

module switch_plate() {
    linear_extrude(PLATE_THICK) plate_2d();
}

switch_plate();
