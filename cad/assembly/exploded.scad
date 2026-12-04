include <assembly_lib.scad>
keyboard_unit(explode=60);
translate([KB_W + SB_DETACH_GAP + 40, 0, 0]) sidebar_unit(explode=40);
