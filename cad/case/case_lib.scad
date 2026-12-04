include <../common/parameters.scad>
include <../common/colorways.scad>
include <../common/layout.scad>

CW = COLORWAY;

function join_magnet_ys() = [
    18,
    CASE_OUTER_H * 0.35,
    CASE_OUTER_H * 0.65,
    CASE_OUTER_H - 18
];

function join_align_ys() = [
    CASE_OUTER_H * 0.22,
    CASE_OUTER_H * 0.78
];

module keyboard_join_magnet_pockets(through_z) {
    for (y = join_magnet_ys())
        translate([CASE_OUTER_W - MAGNET_H - 0.4, y, through_z / 2])
            rotate([0, 90, 0])
                cylinder(h=MAGNET_H + MAGNET_POCKET_CLEAR, d=MAGNET_D + MAGNET_POCKET_CLEAR);
}

module keyboard_align_pins(through_z) {
    for (y = join_align_ys())
        translate([CASE_OUTER_W - 0.2, y, through_z / 2])
            rotate([0, 90, 0])
                cylinder(h=ALIGN_PIN_L, d=ALIGN_PIN_D);
}

module keyboard_pogo_window(through_z) {
    translate([CASE_OUTER_W - 2.2, CASE_OUTER_H / 2 - POGO_WINDOW_H / 2, through_z / 2 - POGO_WINDOW_W / 2])
        cube([3.0, POGO_WINDOW_H, POGO_WINDOW_W]);
}

module screw_bosses(h) {
    positions = [
        [INNER_MARGIN + 4, INNER_MARGIN + 4],
        [CASE_OUTER_W - INNER_MARGIN - 4, INNER_MARGIN + 4],
        [INNER_MARGIN + 4, CASE_OUTER_H - INNER_MARGIN - 4],
        [CASE_OUTER_W - INNER_MARGIN - 4, CASE_OUTER_H - INNER_MARGIN - 4],
        [CASE_OUTER_W / 2, INNER_MARGIN + 4],
        [CASE_OUTER_W / 2, CASE_OUTER_H - INNER_MARGIN - 4]
    ];
    for (p = positions) {
        translate([p[0], p[1], 0]) {
            difference() {
                cylinder(h=h, d=SCREW_BOSS);
                translate([0, 0, -0.1])
                    cylinder(h=h + 0.2, d=SCREW_D);
            }
        }
    }
}

module gasket_rails(h) {
    inset = INNER_MARGIN - 0.5;
    translate([inset, inset, 0])
        difference() {
            rounded_rect(CASE_OUTER_W - 2 * inset, CASE_OUTER_H - 2 * inset, 2.5, h);
            translate([GASKET_W, GASKET_W, -0.1])
                rounded_rect(
                    CASE_OUTER_W - 2 * inset - 2 * GASKET_W,
                    CASE_OUTER_H - 2 * inset - 2 * GASKET_W,
                    1.5,
                    h + 0.2
                );
        }
}

module case_top() {
    color(cw_case(CW))
    difference() {
        union() {
            rounded_rect(CASE_OUTER_W, CASE_OUTER_H, CASE_FILLET, CASE_TOP_Z);
            translate([0.5, 0.5, -CASE_LIP])
                rounded_rect(CASE_OUTER_W - 1.0, CASE_OUTER_H - 1.0, CASE_FILLET - 0.4, CASE_LIP);
        }
        translate([INNER_MARGIN, INNER_MARGIN, 2.0])
            rounded_rect(PLATE_W, PLATE_H, 2.0, CASE_TOP_Z);
        translate([INNER_MARGIN - 0.8, INNER_MARGIN - 0.8, CASE_TOP_Z - 3.2])
            rounded_rect(PLATE_W + 1.6, PLATE_H + 1.6, 2.2, 3.5);
        if (MOUNT == "gasket") {
            translate([0, 0, CASE_TOP_Z - 4.5])
                gasket_rails(GASKET_H + 0.4);
        }
        translate([CASE_OUTER_W - 28, CASE_OUTER_H - 22, CASE_TOP_Z - 6])
            cylinder(h=8, d=ENC_BUSHING_D + 0.4);
        translate([CASE_OUTER_W / 2 - 28, CASE_OUTER_H - 18, CASE_TOP_Z - 1.2])
            cube([56, 14, 3], center=false);
        translate([12, CASE_OUTER_H / 2 - 8, -1])
            cube([8, 16, 6]);
        keyboard_join_magnet_pockets(CASE_TOP_Z);
        keyboard_pogo_window(CASE_TOP_Z);
        for (p = [
            [INNER_MARGIN + 4, INNER_MARGIN + 4],
            [CASE_OUTER_W - INNER_MARGIN - 4, INNER_MARGIN + 4],
            [INNER_MARGIN + 4, CASE_OUTER_H - INNER_MARGIN - 4],
            [CASE_OUTER_W - INNER_MARGIN - 4, CASE_OUTER_H - INNER_MARGIN - 4],
            [CASE_OUTER_W / 2, INNER_MARGIN + 4],
            [CASE_OUTER_W / 2, CASE_OUTER_H - INNER_MARGIN - 4]
        ])
            translate([p[0], p[1], -0.1])
                cylinder(h=CASE_TOP_Z + CASE_LIP + 0.2, d=SCREW_D + 0.3);
    }
    color(cw_accent(CW))
        keyboard_align_pins(CASE_TOP_Z);
}

module case_bottom() {
    color(cw_case(CW))
    difference() {
        rounded_rect(CASE_OUTER_W, CASE_OUTER_H, CASE_FILLET, CASE_BOT_Z);
        translate([INNER_MARGIN - 1.0, INNER_MARGIN - 1.0, 2.5])
            rounded_rect(PLATE_W + 2.0, PLATE_H + 2.0, 2.5, CASE_BOT_Z);
        translate([
            (CASE_OUTER_W - WEIGHT_W) / 2,
            (CASE_OUTER_H - WEIGHT_H) / 2 - 8,
            -0.1
        ])
            rounded_rect(WEIGHT_W, WEIGHT_H, 3.0, WEIGHT_RECESS + 0.2);
        translate([CASE_OUTER_W / 2 - 14, 8, -0.1])
            cube([28, 10, 4]);
        translate([18, CASE_OUTER_H / 2 - 6, CASE_BOT_Z - 3])
            cube([14, 12, 4]);
        keyboard_join_magnet_pockets(CASE_BOT_Z);
        keyboard_pogo_window(CASE_BOT_Z);
        for (p = [
            [INNER_MARGIN + 4, INNER_MARGIN + 4],
            [CASE_OUTER_W - INNER_MARGIN - 4, INNER_MARGIN + 4],
            [INNER_MARGIN + 4, CASE_OUTER_H - INNER_MARGIN - 4],
            [CASE_OUTER_W - INNER_MARGIN - 4, CASE_OUTER_H - INNER_MARGIN - 4],
            [CASE_OUTER_W / 2, INNER_MARGIN + 4],
            [CASE_OUTER_W / 2, CASE_OUTER_H - INNER_MARGIN - 4]
        ])
            translate([p[0], p[1], -0.1])
                cylinder(h=CASE_BOT_Z + 0.2, d=SCREW_D + 0.15);
    }
    translate([0, 0, 2.5])
        screw_bosses(CASE_BOT_Z - 3.5);
    color(cw_accent(CW))
        keyboard_align_pins(CASE_BOT_Z);
}

module case_weight() {
    color(cw_weight(CW))
    difference() {
        rounded_rect(WEIGHT_W - 0.4, WEIGHT_H - 0.4, 2.8, WEIGHT_Z);
        for (x = [20, WEIGHT_W / 2, WEIGHT_W - 20])
            for (y = [12, WEIGHT_H - 12])
                translate([x, y, -0.1])
                    cylinder(h=WEIGHT_Z + 0.2, d=2.5);
        translate([WEIGHT_W / 2, WEIGHT_H / 2, WEIGHT_Z - 0.6])
            linear_extrude(0.7)
                text("theodorismmmm", size=5, halign="center", valign="center", font="Liberation Sans:style=Bold");
    }
}

module case_assembly() {
    case_bottom();
    translate([
        (CASE_OUTER_W - WEIGHT_W) / 2 + 0.2,
        (CASE_OUTER_H - WEIGHT_H) / 2 - 8 + 0.2,
        -WEIGHT_Z + WEIGHT_RECESS
    ])
        case_weight();
    translate([0, 0, CASE_BOT_Z + 0.2])
        case_top();
}
