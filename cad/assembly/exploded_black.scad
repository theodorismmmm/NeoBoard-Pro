include <../common/parameters.scad>
include <../case/case_lib.scad>
include <../sidebar/sidebar_lib.scad>
use <../knob/knob.scad>
use <../plate/plate.scad>
include <magnets.scad>

COLORWAY = "black";
CW = COLORWAY;

module exploded_scene() {
    translate([0, 0, -40])
        case_bottom();
    translate([
        (CASE_OUTER_W - WEIGHT_W) / 2 + 0.2,
        (CASE_OUTER_H - WEIGHT_H) / 2 - 8 + 0.2,
        -55
    ])
        case_weight();
    translate([INNER_MARGIN, INNER_MARGIN, 0])
        color([0.12, 0.12, 0.14])
            switch_plate();
    translate([0, 0, 35])
        case_top();
    translate([CASE_OUTER_W - 28, CASE_OUTER_H - 22, 55])
        ec11_knob();
    for (i = [0:3])
        translate([CASE_OUTER_W + 8, join_magnet_ys()[i], 10])
            rotate([0, 90, 0])
                n52_disc();
    translate([CASE_OUTER_W + 18, CASE_OUTER_H / 2, 10])
        rotate([90, 0, 90])
            pogo_pin_row();
    translate([CASE_OUTER_W + 55, 0, 0])
        sidebar_assembly();
}

exploded_scene();
