include <../common/parameters.scad>
include <../common/colorways.scad>

function row_height(row) =
    PROFILE == "sa" ? SA_BASE :
    row == "r1" ? CHERRY_R1 :
    row == "r2" ? CHERRY_R2 :
    row == "r3" ? CHERRY_R3 :
    row == "r4" ? CHERRY_R4 :
                  CHERRY_R5;

function top_shrink(row) =
    PROFILE == "sa" ? 2.8 :
    row == "r3" ? 1.6 :
    2.0;

function dish_r(row) =
    PROFILE == "sa" ? 28 :
    40;

module cherry_stem() {
    difference() {
        cylinder(h=STEM_H, d=5.6);
        translate([0, 0, STEM_H / 2]) {
            cube([STEM_CROSS, STEM_ARM, STEM_H + 0.2], center=true);
            cube([STEM_ARM, STEM_CROSS, STEM_H + 0.2], center=true);
        }
    }
}

module keycap_shell(w_u, row) {
    w = w_u * U - 0.8;
    d = U - 0.8;
    h = row_height(row);
    shrink = top_shrink(row);
    hull() {
        translate([-w / 2, -d / 2, 0])
            cube([w, d, 0.2]);
        translate([-w / 2 + shrink / 2, -d / 2 + shrink / 2, h - 0.2])
            cube([w - shrink, d - shrink, 0.2]);
    }
}

module keycap_cavity(w_u, row) {
    w = w_u * U - 0.8 - 2 * KEYCAP_WALL;
    d = U - 0.8 - 2 * KEYCAP_WALL;
    h = row_height(row) - 1.4;
    shrink = top_shrink(row);
    hull() {
        translate([-w / 2, -d / 2, -0.1])
            cube([w, d, 0.2]);
        translate([-w / 2 + shrink / 2, -d / 2 + shrink / 2, h])
            cube([w - shrink, d - shrink, 0.2]);
    }
}

module top_dish(w_u, row) {
    h = row_height(row);
    r = dish_r(row);
    translate([0, 0, h + r - 1.1])
        sphere(r=r, $fn=48);
}

module keycap(w_u=1.0, row="r3", kind="alpha", cw=COLORWAY, with_stem=true) {
    col = kind == "mod" ? cw_keycap_mod(cw) : cw_keycap_alpha(cw);
    color(col)
    difference() {
        keycap_shell(w_u, row);
        keycap_cavity(w_u, row);
        top_dish(w_u, row);
    }
    if (with_stem) {
        color(col)
            cherry_stem();
        if (w_u >= 2.0) {
            color(col)
            for (x = (w_u >= 6.0 ? [-50, 50] : [-11.938, 11.938]))
                translate([x, 0, 0])
                    cherry_stem();
        }
    }
}
