include <../case/case_lib.scad>

module sb_case() {
    color(cw_case(CW))
    difference() {
        wedge_body(SB_W, SB_D, KB_R, KB_CHAMFER, KB_H_FRONT);
        inner_cavity(SB_W, SB_D);
        for (p = bottom_screws(SB_W, SB_D))
            translate([p[0], p[1], BOTTOM_T - 0.1])
                cylinder(h=5, d=2.0);
        tilt_frame() {
            well_cut(SB_WELL, KB_FLOOR_Z);
            translate([BIG_CX, BIG_CY, -BIG_DEPTH])
                rrect(BIG_W, BIG_D, 1.6, 5);
            translate([BIG_CX, BIG_CY, KB_FLOOR_Z - 0.1])
                rrect(BIG_W - 6, BIG_D - 6, 1.0, 20);
            translate([OLED_CX, OLED_CY, -OLED_DEPTH])
                rrect(OLED_W, OLED_D, 1.2, 5);
            translate([OLED_CX, OLED_CY, KB_FLOOR_Z - 0.1])
                rrect(OLED_W - 6, OLED_D - 4, 1.0, 20);
            translate([LED_CX, LED_CY, -6])
                cylinder(h=10, d=LED_D + 0.6);
        }
        join_magnet_pockets(0, 1);
        for (y = PIN_YS)
            translate([-0.01, y * COS_T, PIN_Z])
                rotate([0, 90, 0])
                    cylinder(h=PIN_LEN + 1, d=ALIGN_RECESS_D);
        pogo_slot(0, -1);
        translate([1.5, POGO_Y - 8, 3])
            cube([4.5, 16, 8]);
        translate([SB_W / 2, SB_D * COS_T - 4, 6])
            rotate([-90, 0, 0])
                rrect(USB_C[0], USB_C[1], USB_C[1] / 2, 6);
    }
}

module sb_bottom() {
    bottom_plate(SB_W, SB_D);
}
