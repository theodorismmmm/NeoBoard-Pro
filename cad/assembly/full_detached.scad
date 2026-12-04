include <../common/parameters.scad>
include <../case/case_lib.scad>
include <../sidebar/sidebar_lib.scad>
use <../knob/knob.scad>
use <../keycaps/keycap_lib.scad>
use <../plate/plate.scad>
include <magnets.scad>

COLORWAY = "black";
CW = COLORWAY;
GAP = 28.0;

module keycap_field() {
    for (k = LAYOUT_KEYS) {
        x_u = k[0];
        y_u = k[1];
        w_u = k[2];
        is_mod = (w_u > 1.05) || (y_u >= 5.5);
        translate([
            INNER_MARGIN + (x_u + w_u / 2) * U + ((PLATE_W - 16 * U) / 2),
            INNER_MARGIN + (y_u + 0.5) * U + ((PLATE_H - 7.2 * U) / 2),
            CASE_BOT_Z + CASE_TOP_Z + 2.0
        ])
            keycap(w_u, y_u >= 5.0 ? "r1" : (y_u >= 4.0 ? "r2" : (y_u >= 3.0 ? "r3" : (y_u >= 2.0 ? "r4" : "r5"))), is_mod ? "mod" : "alpha");
    }
}

module detached_scene() {
    case_assembly();
    translate([INNER_MARGIN, INNER_MARGIN, CASE_BOT_Z + 1.0])
        color([0.12, 0.12, 0.14])
            switch_plate();
    translate([CASE_OUTER_W - 28, CASE_OUTER_H - 22, CASE_BOT_Z + CASE_TOP_Z + 1.5])
        ec11_knob();
    keycap_field();
    for (y = join_magnet_ys())
        translate([CASE_OUTER_W - MAGNET_H - 0.2, y, (CASE_BOT_Z + CASE_TOP_Z) / 2])
            rotate([0, 90, 0])
                n52_disc();
    for (y = join_align_ys())
        translate([CASE_OUTER_W - 0.2, y, (CASE_BOT_Z + CASE_TOP_Z) / 2])
            rotate([0, 90, 0])
                align_pin_solid();
    translate([CASE_OUTER_W - 1.0, CASE_OUTER_H / 2, (CASE_BOT_Z + CASE_TOP_Z) / 2])
        rotate([90, 0, 90])
            pogo_pin_row();
    translate([CASE_OUTER_W + GAP, 0, 0]) {
        sidebar_assembly();
        for (y = sidebar_magnet_ys())
            translate([0.4, y, (SIDEBAR_Z_BOT + SIDEBAR_Z_TOP) / 2])
                rotate([0, 90, 0])
                    n52_disc();
        translate([1.2, SIDEBAR_H / 2, (SIDEBAR_Z_BOT + SIDEBAR_Z_TOP) / 2])
            rotate([90, 0, -90])
                pogo_pin_row();
    }
}

detached_scene();
