include <../common/parameters.scad>

module n52_disc() {
    color([0.86, 0.86, 0.88])
        cylinder(h=MAGNET_H, d=MAGNET_D);
}

module pogo_pin_row(count=POGO_N, pitch=POGO_PITCH) {
    for (i = [0:count - 1])
        translate([0, (i - (count - 1) / 2) * pitch, 0]) {
            color([1.0, 0.75, 0.35]) {
                cylinder(h=0.8, d=1.5);
                cylinder(h=2.1, d=0.9);
                translate([0, 0, 2.1]) sphere(d=0.9, $fn=16);
            }
        }
}

module pogo_pad_row(count=POGO_N, pitch=POGO_PITCH) {
    for (i = [0:count - 1])
        translate([0, (i - (count - 1) / 2) * pitch, 0])
            color([1.0, 0.75, 0.35]) cylinder(h=0.8, d=1.9);
}
