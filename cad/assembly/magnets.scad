include <../common/parameters.scad>

module n52_disc() {
    color([0.15, 0.15, 0.18])
        cylinder(h=MAGNET_H, d=MAGNET_D);
}

module pogo_pin_row(count=6, pitch=2.54) {
    for (i = [0:count - 1]) {
        translate([0, (i - (count - 1) / 2) * pitch, 0]) {
            color([0.85, 0.85, 0.88])
                cylinder(h=4.5, d=1.4);
            color([0.75, 0.55, 0.15])
                translate([0, 0, 4.5])
                    sphere(d=1.5);
        }
    }
}

module align_pin_solid() {
    color([0.55, 0.55, 0.58])
        cylinder(h=ALIGN_PIN_L, d=ALIGN_PIN_D);
}
