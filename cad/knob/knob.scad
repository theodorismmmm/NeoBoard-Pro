include <../common/parameters.scad>
include <../common/colorways.scad>

CW = COLORWAY;

module ec11_knob() {
    color(cw_accent(CW))
    difference() {
        union() {
            cylinder(h=0.6, d1=KNOB_D - 1.2, d2=KNOB_D);
            translate([0, 0, 0.6])
                cylinder(h=KNOB_H - 1.6, d=KNOB_D);
            translate([0, 0, KNOB_H - 1.0])
                cylinder(h=1.0, d1=KNOB_D, d2=KNOB_D - 2.2);
        }
        for (i = [0:59])
            rotate([0, 0, i * 6])
                translate([KNOB_D / 2, 0, 1.0])
                    rotate([0, 0, 45])
                        cube([0.45, 0.45, (KNOB_H - 2.4) * 2], center=true);
        translate([0, 0, -0.1])
            difference() {
                cylinder(h=KNOB_H - 2.5, d=ENC_SHAFT_D + 0.1);
                translate([ENC_SHAFT_D / 2 - 1.5, -ENC_SHAFT_D, -0.1])
                    cube([ENC_SHAFT_D, ENC_SHAFT_D * 2, KNOB_H]);
            }
        translate([0, 0, KNOB_H - 0.3])
            cylinder(h=1, d=KNOB_D - 6);
        translate([0, 5.2, KNOB_H - 0.6])
            cylinder(h=1, d=1.2);
    }
}

ec11_knob();
