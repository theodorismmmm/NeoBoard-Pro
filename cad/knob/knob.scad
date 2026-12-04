include <../common/parameters.scad>
include <../common/colorways.scad>

CW = COLORWAY;

module knurl_ring(d, h, n=KNOB_KNURL) {
    for (i = [0:n - 1])
        rotate([0, 0, i * 360 / n])
            translate([d / 2 - 0.35, 0, 0])
                cylinder(h=h, r=0.55, $fn=12);
}

module ec11_knob() {
    color(cw_accent(CW))
    difference() {
        union() {
            cylinder(h=KNOB_H * 0.55, d=KNOB_D);
            translate([0, 0, KNOB_H * 0.55])
                cylinder(h=KNOB_H * 0.45, d1=KNOB_D, d2=KNOB_D - 2.5);
            translate([0, 0, 1.2])
                knurl_ring(KNOB_D, KNOB_H * 0.45);
        }
        translate([0, 0, -0.1])
            difference() {
                cylinder(h=KNOB_H * 0.55, d=ENC_SHAFT_D + 0.15);
                translate([ENC_SHAFT_D / 2 - 0.2, -ENC_SHAFT_D, -0.1])
                    cube([ENC_SHAFT_D, ENC_SHAFT_D * 2, KNOB_H * 0.55 + 0.2]);
            }
        translate([0, 0, KNOB_H - 1.2])
            cylinder(h=1.4, d=KNOB_D - 6);
        translate([0, 0, KNOB_H - 0.5])
            linear_extrude(0.6)
                text("T", size=5, halign="center", valign="center", font="Liberation Sans:style=Bold");
    }
}

ec11_knob();
