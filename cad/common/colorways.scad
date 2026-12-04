function cw_case(name) =
    name == "silver"       ? [0.78, 0.79, 0.81] :
    name == "space_grey"   ? [0.35, 0.37, 0.40] :
    name == "black"        ? [0.06, 0.06, 0.07] :
                             [0.78, 0.79, 0.81];

function cw_accent(name) =
    name == "silver"       ? [0.86, 0.87, 0.88] :
    name == "space_grey"   ? [0.55, 0.57, 0.60] :
    name == "black"        ? [0.18, 0.18, 0.20] :
                             [0.86, 0.87, 0.88];

function cw_keycap_alpha(name) =
    name == "silver"       ? [0.17, 0.17, 0.19] :
    name == "space_grey"   ? [0.17, 0.17, 0.19] :
    name == "black"        ? [0.08, 0.08, 0.09] :
                             [0.17, 0.17, 0.19];

function cw_keycap_mod(name) =
    name == "silver"       ? [0.74, 0.75, 0.76] :
    name == "space_grey"   ? [0.74, 0.75, 0.76] :
    name == "black"        ? [0.12, 0.12, 0.13] :
                             [0.74, 0.75, 0.76];

function cw_legend_alpha(name) = [0.95, 0.95, 0.95];

function cw_legend_mod(name) = [0.12, 0.12, 0.13];

function cw_plate(name) = [0.08, 0.08, 0.09];
