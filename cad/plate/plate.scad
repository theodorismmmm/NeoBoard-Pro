include <../common/parameters.scad>
include <../common/layout.scad>

ORIGIN_X = (PLATE_W - 16 * U) / 2;
ORIGIN_Y = (PLATE_H - 7.2 * U) / 2;

module plate_outline() {
    rounded_rect(PLATE_W, PLATE_H, 2.0, PLATE_THICK);
}

module encoder_cut() {
    translate([ORIGIN_X + ENCODER_XY[0], ORIGIN_Y + ENCODER_XY[1], PLATE_THICK / 2])
        cylinder(h=PLATE_THICK + 0.4, d=ENC_BUSHING_D + 0.6, center=true);
}

module screen_window() {
    translate([
        ORIGIN_X + SCREEN_XY[0] - SCREEN_WH[0] / 2,
        ORIGIN_Y + SCREEN_XY[1] - SCREEN_WH[1] / 2,
        -0.2
    ])
        rounded_rect(SCREEN_WH[0], SCREEN_WH[1], 1.0, PLATE_THICK + 0.4);
}

module plate_screws() {
    for (p = [
        [4, 4],
        [PLATE_W - 4, 4],
        [4, PLATE_H - 4],
        [PLATE_W - 4, PLATE_H - 4],
        [PLATE_W / 2, 4],
        [PLATE_W / 2, PLATE_H - 4]
    ])
        translate([p[0], p[1], PLATE_THICK / 2])
            cylinder(h=PLATE_THICK + 0.4, d=2.4, center=true);
}

module key_cutouts() {
    for (k = LAYOUT_KEYS) {
        x_u = k[0];
        y_u = k[1];
        w_u = k[2];
        cx = ORIGIN_X + (x_u + w_u / 2) * U;
        cy = ORIGIN_Y + (y_u + 0.5) * U;
        translate([cx, cy, PLATE_THICK / 2])
            mx_cutout();
        if (w_u >= 6.0)
            translate([cx, cy, PLATE_THICK / 2])
                plate_stab_pair(STAB_6_25U);
        else if (w_u >= 2.0)
            translate([cx, cy, PLATE_THICK / 2])
                plate_stab_pair(STAB_2U);
    }
}

module switch_plate() {
    difference() {
        plate_outline();
        key_cutouts();
        encoder_cut();
        screen_window();
        plate_screws();
    }
}

switch_plate();
