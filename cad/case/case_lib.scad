include <../common/parameters.scad>
include <../common/colorways.scad>

CW = COLORWAY;
TAN_T = tan(KB_TILT);
COS_T = cos(KB_TILT);

module wedge_body(w, d, r, ch, h_front) {
    hull() {
        translate([w / 2, d * COS_T / 2, 0])
            rrect(w - 1.2, d * COS_T - 1.2, r - 0.6, 0.01);
        translate([w / 2, d * COS_T / 2, 0.6])
            rrect(w, d * COS_T, r, 0.01);
        tilt_frame(h_front) {
            translate([w / 2, d / 2, -ch - 0.01])
                rrect(w, d, r, 0.01);
            translate([w / 2, d / 2, -0.01])
                rrect(w - 2 * ch, d - 2 * ch, r - ch, 0.01);
        }
    }
}

module well_cut(well, floor_z) {
    translate([well[0] + well[2] / 2, well[1] + well[3] / 2, 0]) {
        translate([0, 0, floor_z])
            rrect(well[2], well[3], 1.5, -floor_z + 2);
        hull() {
            translate([0, 0, -0.45])
                rrect(well[2], well[3], 1.5, 0.01);
            translate([0, 0, 0])
                rrect(well[2] + 0.9, well[3] + 0.9, 1.95, 2);
        }
    }
}

module join_magnet_pockets(x_face, dir) {
    for (y = MAGNET_YS)
        translate([x_face, y * COS_T, MAGNET_Z])
            rotate([0, dir * 90, 0])
                translate([0, 0, -0.01])
                    cylinder(h=MAGNET_H + 0.3, d=MAGNET_D + MAGNET_POCKET_CLEAR);
}

module pogo_slot(x_face, dir) {
    translate([x_face, POGO_Y, POGO_Z])
        rotate([90, 0, dir * 90])
            translate([0, 0, -POGO_SLOT[2]])
                rrect(POGO_SLOT[0], POGO_SLOT[1], 1.5, POGO_SLOT[2] + 0.01);
}

BOTTOM_T = 2.5;
WALL = 4.0;
LEDGE = 3.5;

module inner_cavity(w, d) {
    hull() {
        translate([w / 2, d * COS_T / 2, BOTTOM_T - 0.01])
            rrect(w - 2 * (WALL + LEDGE), d * COS_T - 2 * (WALL + LEDGE), 2, 0.01);
        tilt_frame()
            translate([w / 2, d / 2, -4.6])
                rrect(w - 2 * (WALL + LEDGE), d - 2 * (WALL + LEDGE), 2, 0.01);
    }
    translate([w / 2, d * COS_T / 2, -0.1])
        rrect(w - 2 * WALL, d * COS_T - 2 * WALL, 2.5, BOTTOM_T + 0.1);
}

function bottom_screws(w, d) = [
    [WALL + LEDGE / 2, WALL + LEDGE / 2 + 10], [w - WALL - LEDGE / 2, WALL + LEDGE / 2 + 10],
    [WALL + LEDGE / 2, d * COS_T - WALL - LEDGE / 2 - 10], [w - WALL - LEDGE / 2, d * COS_T - WALL - LEDGE / 2 - 10],
    [w / 2, WALL + LEDGE / 2], [w / 2, d * COS_T - WALL - LEDGE / 2]
];

module bottom_plate(w, d) {
    color(cw_case(CW))
    difference() {
        translate([w / 2, d * COS_T / 2, 0])
            rrect(w - 2 * WALL - 0.2, d * COS_T - 2 * WALL - 0.2, 2.4, BOTTOM_T);
        for (p = bottom_screws(w, d))
            translate([p[0], p[1], -0.1]) {
                cylinder(h=BOTTOM_T + 0.2, d=2.4);
                cylinder(h=1.3, d1=4.6, d2=2.4);
            }
        for (p = [[24, 14], [w - 24, 14], [24, d * COS_T - 14], [w - 24, d * COS_T - 14]])
            translate([p[0], p[1], -0.1])
                cylinder(h=1.1, d=12);
        translate([w / 2, d * COS_T / 2, BOTTOM_T - 0.6])
            linear_extrude(0.7)
                text("theodorismmmm", size=5, halign="center", valign="center", font="DejaVu Sans:style=Bold");
    }
}

module kb_bottom() {
    bottom_plate(KB_W, KB_D);
}

module kb_case() {
    color(cw_case(CW))
    difference() {
        wedge_body(KB_W, KB_D, KB_R, KB_CHAMFER, KB_H_FRONT);
        inner_cavity(KB_W, KB_D);
        for (p = bottom_screws(KB_W, KB_D))
            translate([p[0], p[1], BOTTOM_T - 0.1])
                cylinder(h=5, d=2.0);
        tilt_frame() {
            well_cut(KB_WELL, KB_FLOOR_Z);
            translate([MINI_CX, MINI_CY, -MINI_DEPTH])
                rrect(MINI_W, MINI_D, 1.2, 5);
            translate([MINI_CX, MINI_CY, KB_FLOOR_Z - 0.1])
                rrect(MINI_W - 6, MINI_D - 4, 1.0, 20);
            translate([KNOB_CX, KNOB_CY, KB_FLOOR_Z - 0.1])
                cylinder(h=20, d=ENC_BUSHING_D + 0.4);
            translate([KNOB_CX, KNOB_CY, KB_FLOOR_Z - 0.1])
                rrect(14, 14, 1, -KB_FLOOR_Z - 2.5);
        }
        join_magnet_pockets(KB_W, -1);
        for (y = PIN_YS)
            translate([KB_W - 6, y * COS_T, PIN_Z])
                rotate([0, 90, 0])
                    cylinder(h=6.1, d=PIN_D - 0.05);
        pogo_slot(KB_W, 1);
        translate([KB_W - 6, POGO_Y - 8, 3])
            cube([4.5, 16, 8]);
        translate([42, KB_D * COS_T - 4, 6])
            rotate([-90, 0, 0])
                rrect(USB_C[0], USB_C[1], USB_C[1] / 2, 6);
    }
}

module kb_align_pins() {
    color(cw_accent(CW))
    for (y = PIN_YS)
        translate([KB_W - 2, y * COS_T, PIN_Z])
            rotate([0, 90, 0])
                cylinder(h=PIN_LEN + 2, d=PIN_D);
}
