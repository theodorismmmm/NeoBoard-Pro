include <../common/parameters.scad>
include <../common/colorways.scad>
include <../common/layout.scad>

CW = COLORWAY;

function sidebar_magnet_ys() = [
    18,
    SIDEBAR_H * 0.35,
    SIDEBAR_H * 0.65,
    SIDEBAR_H - 18
];

function sidebar_align_ys() = [
    SIDEBAR_H * 0.22,
    SIDEBAR_H * 0.78
];

module sidebar_magnet_pockets(through_z) {
    for (y = sidebar_magnet_ys())
        translate([-0.05, y, through_z / 2])
            rotate([0, 90, 0])
                cylinder(h=MAGNET_H + MAGNET_POCKET_CLEAR, d=MAGNET_D + MAGNET_POCKET_CLEAR);
}

module sidebar_align_recesses(through_z) {
    for (y = sidebar_align_ys())
        translate([-0.05, y, through_z / 2])
            rotate([0, 90, 0])
                cylinder(h=ALIGN_RECESS_L, d=ALIGN_RECESS_D);
}

module sidebar_pogo_window(through_z) {
    translate([-0.2, SIDEBAR_H / 2 - POGO_WINDOW_H / 2, through_z / 2 - POGO_WINDOW_W / 2])
        cube([2.6, POGO_WINDOW_H, POGO_WINDOW_W]);
}

module sidebar_top() {
    color(cw_case(CW))
    difference() {
        rounded_rect(SIDEBAR_W, SIDEBAR_H, CASE_FILLET, SIDEBAR_Z_TOP);
        translate([4, 4, 2.0])
            rounded_rect(SIDEBAR_W - 8, SIDEBAR_H - 8, 2.0, SIDEBAR_Z_TOP);
        translate([
            (SIDEBAR_W - SIDEBAR_SCREEN_W) / 2,
            SIDEBAR_H - 22 - SIDEBAR_SCREEN_H,
            SIDEBAR_Z_TOP - 1.5
        ])
            rounded_rect(SIDEBAR_SCREEN_W, SIDEBAR_SCREEN_H, 1.5, 3);
        translate([
            (SIDEBAR_W - SIDEBAR_OLED_W) / 2,
            18,
            SIDEBAR_Z_TOP - 1.2
        ])
            rounded_rect(SIDEBAR_OLED_W, SIDEBAR_OLED_H, 1.0, 3);
        for (k = SIDEBAR_KEYS) {
            translate([(k[0] + k[2] / 2) * U + 8, (k[1] + 0.5) * U + 6, SIDEBAR_Z_TOP - 2])
                cube([SWITCH_HOLE + 1.5, SWITCH_HOLE + 1.5, 4], center=true);
        }
        for (p = [
            [6, 6],
            [SIDEBAR_W - 6, 6],
            [6, SIDEBAR_H - 6],
            [SIDEBAR_W - 6, SIDEBAR_H - 6]
        ])
            translate([p[0], p[1], -0.1])
                cylinder(h=SIDEBAR_Z_TOP + 0.2, d=SCREW_D + 0.3);
        sidebar_magnet_pockets(SIDEBAR_Z_TOP);
        sidebar_align_recesses(SIDEBAR_Z_TOP);
        sidebar_pogo_window(SIDEBAR_Z_TOP);
        translate([SIDEBAR_W - 18, SIDEBAR_H / 2 - 6, -0.1])
            cube([12, 12, 4]);
    }
}

module sidebar_bottom() {
    color(cw_accent(CW))
    difference() {
        rounded_rect(SIDEBAR_W, SIDEBAR_H, CASE_FILLET, SIDEBAR_Z_BOT);
        translate([3.5, 3.5, 2.2])
            rounded_rect(SIDEBAR_W - 7, SIDEBAR_H - 7, 2.2, SIDEBAR_Z_BOT);
        for (p = [
            [6, 6],
            [SIDEBAR_W - 6, 6],
            [6, SIDEBAR_H - 6],
            [SIDEBAR_W - 6, SIDEBAR_H - 6]
        ])
            translate([p[0], p[1], -0.1])
                cylinder(h=SIDEBAR_Z_BOT + 0.2, d=SCREW_D + 0.15);
        translate([SIDEBAR_W / 2 - 8, 6, -0.1])
            cube([16, 8, 3]);
        sidebar_magnet_pockets(SIDEBAR_Z_BOT);
        sidebar_align_recesses(SIDEBAR_Z_BOT);
        sidebar_pogo_window(SIDEBAR_Z_BOT);
        translate([
            (SIDEBAR_W - SIDEBAR_BAT_W) / 2,
            36,
            2.2
        ])
            rounded_rect(SIDEBAR_BAT_W, SIDEBAR_BAT_H, 1.5, SIDEBAR_BAT_Z);
        translate([SIDEBAR_W - 16, SIDEBAR_H / 2 - 5, SIDEBAR_Z_BOT - 3])
            cube([10, 10, 4]);
    }
    for (p = [
        [6, 6],
        [SIDEBAR_W - 6, 6],
        [6, SIDEBAR_H - 6],
        [SIDEBAR_W - 6, SIDEBAR_H - 6]
    ])
        translate([p[0], p[1], 2.2])
            difference() {
                cylinder(h=SIDEBAR_Z_BOT - 3, d=SCREW_BOSS);
                translate([0, 0, -0.1])
                    cylinder(h=SIDEBAR_Z_BOT - 2.8, d=SCREW_D);
            }
}

module sidebar_assembly() {
    sidebar_bottom();
    translate([0, 0, SIDEBAR_Z_BOT + 0.2])
        sidebar_top();
}
