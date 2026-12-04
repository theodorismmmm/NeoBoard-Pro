include <keycap_lib.scad>

module placed(w, row, kind, x, y) {
    translate([x, y, 0])
        keycap(w, row, kind);
}

module keycaps_preview() {
    placed(1.0, "r1", "alpha", 0, 40);
    placed(1.0, "r2", "alpha", 20, 40);
    placed(1.0, "r3", "alpha", 40, 40);
    placed(1.0, "r4", "alpha", 60, 40);
    placed(1.0, "r5", "alpha", 80, 40);
    placed(1.25, "r5", "mod", 0, 15);
    placed(1.5, "r2", "mod", 30, 15);
    placed(1.75, "r3", "mod", 65, 15);
    placed(2.0, "r4", "mod", 0, -15);
    placed(2.25, "r3", "mod", 50, -15);
    placed(6.25, "r5", "mod", 55, -45);
}

keycaps_preview();
