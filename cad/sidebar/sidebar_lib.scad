include <../common/parameters.scad>
include <../common/colorways.scad>
include <../common/layout.scad>

CW = COLORWAY;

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
        translate([-0.1, SIDEBAR_H / 2 - 10, 3])
            cube([3, 20, 6]);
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
