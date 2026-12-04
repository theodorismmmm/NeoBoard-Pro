include <keycap_lib.scad>

module keycap_field(x0=0, y0=0, z0=0) {
    for (k = LAYOUT_KEYS)
        translate([k[0] - x0, k[1] - y0, z0])
            keycap(k[2], k[3], k[4]);
}

keycap_field(KB_KEY_X0, KB_KEY_Y0, 0);
