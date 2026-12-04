include <layout.scad>

SWITCH_HOLE = 14.0;
PLATE_THICK = KB_PLATE_T;
STAB_W = 7.0;
STAB_H = 15.0;
STAB_2U = 11.938;
STAB_6U25 = 50.0;
ENC_BUSHING_D = 7.0;
ENC_SHAFT_D = 6.0;
MAGNET_POCKET_CLEAR = 0.15;
ALIGN_RECESS_D = 3.2;
POGO_SLOT = [20.0, 5.0, 1.6];
USB_C = [9.4, 3.6];
SCREW_D = 2.2;
STEM_CROSS = 1.15;
STEM_ARM = 4.1;
STEM_H = 4.0;
KEYCAP_WALL = 1.3;
MATERIAL = "6063-T5 bead-blasted, clear anodized";
COLORWAY = "silver";
$fn = 64;

module rrect(w, h, r, hgt=1) {
    rr = min(r, w / 2 - 0.01, h / 2 - 0.01);
    translate([-w / 2, -h / 2, 0])
        hull() {
            translate([rr, rr, 0]) cylinder(h=hgt, r=rr);
            translate([w - rr, rr, 0]) cylinder(h=hgt, r=rr);
            translate([rr, h - rr, 0]) cylinder(h=hgt, r=rr);
            translate([w - rr, h - rr, 0]) cylinder(h=hgt, r=rr);
        }
}

module rrect2d(w, h, r) {
    rr = min(r, w / 2 - 0.01, h / 2 - 0.01);
    translate([-w / 2, -h / 2])
        hull() {
            translate([rr, rr]) circle(r=rr);
            translate([w - rr, rr]) circle(r=rr);
            translate([rr, h - rr]) circle(r=rr);
            translate([w - rr, h - rr]) circle(r=rr);
        }
}

module tilt_frame(h_front=KB_H_FRONT) {
    translate([0, 0, h_front])
        rotate([KB_TILT, 0, 0])
            children();
}

function profile_of(name) = PROFILES[search([name], PROFILES)[0]];
