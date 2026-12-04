include <../common/parameters.scad>
include <../common/colorways.scad>

function cap_h(row) = profile_of(row)[1];
function cap_tilt(row) = profile_of(row)[2];

module cherry_stem() {
    difference() {
        cylinder(h=STEM_H, d=5.6);
        translate([0, 0, STEM_H / 2]) {
            cube([STEM_CROSS, STEM_ARM, STEM_H + 0.2], center=true);
            cube([STEM_ARM, STEM_CROSS, STEM_H + 0.2], center=true);
        }
    }
}

module cap_solid(bw, bd, tw, td, h, tilt) {
    hull() {
        rrect(bw, bd, 0.9, 0.01);
        translate([0, CAP_SHIFT_Y, h])
            rotate([tilt, 0, 0])
                translate([0, 0, -0.6])
                    rrect(tw, td, 2.0, 0.6);
    }
}

module cap_dish(tw, td, h, tilt) {
    r = (tw / 2) * (tw / 2) / (2 * CAP_DISH) + CAP_DISH / 2;
    translate([0, CAP_SHIFT_Y, h])
        rotate([tilt, 0, 0])
            translate([0, 0, r - CAP_DISH])
                rotate([90, 0, 0])
                    cylinder(h=td + 8, r=r, center=true, $fn=160);
}

module keycap(w_u=1.0, row="home", kind="alpha", cw=COLORWAY, with_stem=true) {
    bw = w_u * U - CAP_GAP;
    bd = U - CAP_GAP;
    tw = bw - 2 * CAP_INSET_X;
    td = bd - 2 * CAP_INSET_Y;
    h = cap_h(row);
    tilt = cap_tilt(row);
    col = kind == "mod" ? cw_keycap_mod(cw) : cw_keycap_alpha(cw);
    color(col) {
        difference() {
            cap_solid(bw, bd, tw, td, h, tilt);
            cap_dish(tw, td, h, tilt);
            translate([0, 0, -0.01])
                cap_solid(bw - 2 * KEYCAP_WALL, bd - 2 * KEYCAP_WALL, tw - 2 * KEYCAP_WALL, td - 2 * KEYCAP_WALL, h - 1.6, tilt);
        }
        if (with_stem) {
            translate([0, 0, h - 1.6 - STEM_H - 0.4]) {
                cherry_stem();
                translate([0, 0, STEM_H - 0.01]) cylinder(h=1.2, d=5.6);
            }
            if (w_u >= 2.0)
                for (x = (w_u >= 6.0 ? [-STAB_6U25, STAB_6U25] : [-STAB_2U, STAB_2U]))
                    translate([x, 0, h - 1.6 - STEM_H - 0.4]) {
                        cherry_stem();
                        translate([0, 0, STEM_H - 0.01]) cylinder(h=1.2, d=5.6);
                    }
        }
    }
}
