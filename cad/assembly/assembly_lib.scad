include <../sidebar/sidebar_lib.scad>
use <../knob/knob.scad>
include <../keycaps/keycap_lib.scad>
use <../plate/plate.scad>
include <magnets.scad>

module screen_glass(w, d, depth) {
    color([0.02, 0.02, 0.025])
        translate([0, 0, -depth])
            rrect(w - 0.8, d - 0.8, 1.0, depth - 0.2);
}

module keyboard_unit(explode=0) {
    kb_case();
    translate([0, 0, -explode * 0.3]) kb_bottom();
    kb_align_pins();
    tilt_frame() {
        translate([KB_WELL[0] + 0.3, KB_WELL[1] + 0.3, KB_PLATE_Z - KB_PLATE_T + explode * 0.4])
            color(cw_plate(CW)) switch_plate();
        for (k = LAYOUT_KEYS)
            translate([k[0], k[1], KB_CAP_Z + explode])
                keycap(k[2], k[3], k[4], with_stem=false);
        translate([MINI_CX, MINI_CY, explode * 0.8])
            screen_glass(MINI_W, MINI_D, MINI_DEPTH);
        translate([KNOB_CX, KNOB_CY, KNOB_LIFT + explode * 1.2])
            ec11_knob();
    }
    for (y = MAGNET_YS)
        translate([KB_W - MAGNET_H - 0.15, y * COS_T, MAGNET_Z])
            rotate([0, 90, 0]) n52_disc();
    translate([KB_W - POGO_SLOT[2], POGO_Y, POGO_Z])
        rotate([0, 90, 0]) pogo_pin_row();
}

module sidebar_unit(explode=0) {
    sb_case();
    translate([0, 0, -explode * 0.3]) sb_bottom();
    tilt_frame() {
        for (k = MACRO_KEYS)
            translate([k[0], k[1], KB_CAP_Z + explode])
                keycap(k[2], k[3], k[4], with_stem=false);
        translate([BIG_CX, BIG_CY, explode * 0.8]) screen_glass(BIG_W, BIG_D, BIG_DEPTH);
        translate([OLED_CX, OLED_CY, explode * 0.8]) screen_glass(OLED_W, OLED_D, OLED_DEPTH);
    }
    for (y = MAGNET_YS)
        translate([0.15, y * COS_T, MAGNET_Z])
            rotate([0, 90, 0]) n52_disc();
    translate([POGO_SLOT[2], POGO_Y, POGO_Z])
        rotate([0, -90, 0]) pogo_pad_row();
}
