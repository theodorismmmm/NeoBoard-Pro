import csv
import os
import uuid
from pathlib import Path

from PIL import Image, ImageDraw


def uid():
    return str(uuid.uuid4())


def ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)


def sexp_escape(text):
    return str(text).replace("\\", "\\\\").replace('"', '\\"')


def write_text(path, text):
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
        if not text.endswith("\n"):
            handle.write("\n")


def write_bom(path, rows):
    ensure_dir(os.path.dirname(path))
    fieldnames = [
        "Reference",
        "Quantity",
        "Value",
        "Footprint",
        "Manufacturer",
        "MPN",
        "Approx_USD",
        "Description",
    ]
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def kicad_pro(name, paper="A3"):
    return f'''{{
  "board": {{
    "design_settings": {{
      "defaults": {{
        "board_thickness": 1.6,
        "copper_line_width": 0.2,
        "copper_text_size_h": 1.5,
        "copper_text_size_v": 1.5,
        "copper_text_thickness": 0.3,
        "other_line_width": 0.15,
        "silk_line_width": 0.15,
        "silk_text_size_h": 1.0,
        "silk_text_size_v": 1.0,
        "silk_text_thickness": 0.15
      }},
      "rules": {{
        "min_clearance": 0.2,
        "min_track_width": 0.2,
        "min_via_diameter": 0.6,
        "min_via_drill": 0.3,
        "solder_mask_clearance": 0.05,
        "solder_mask_min_width": 0.0
      }}
    }},
    "layer_presets": [],
    "viewports": []
  }},
  "boards": [],
  "cvpcb": {{
    "equivalence_files": []
  }},
  "libraries": {{
    "pinned_footprint_libs": [],
    "pinned_symbol_libs": []
  }},
  "meta": {{
    "filename": "{name}.kicad_pro",
    "version": 1
  }},
  "net_settings": {{
    "classes": [
      {{
        "bus_width": 12,
        "clearance": 0.2,
        "diff_pair_gap": 0.25,
        "diff_pair_via_gap": 0.25,
        "diff_pair_width": 0.2,
        "line_style": 0,
        "microvia_diameter": 0.3,
        "microvia_drill": 0.1,
        "name": "Default",
        "pcb_color": "rgba(0, 0, 0, 0.000)",
        "schematic_color": "rgba(0, 0, 0, 0.000)",
        "track_width": 0.25,
        "via_diameter": 0.6,
        "via_drill": 0.3,
        "wire_width": 6
      }},
      {{
        "bus_width": 12,
        "clearance": 0.25,
        "diff_pair_gap": 0.25,
        "diff_pair_via_gap": 0.25,
        "diff_pair_width": 0.2,
        "line_style": 0,
        "microvia_diameter": 0.3,
        "microvia_drill": 0.1,
        "name": "Power",
        "pcb_color": "rgba(0, 0, 0, 0.000)",
        "schematic_color": "rgba(0, 0, 0, 0.000)",
        "track_width": 0.5,
        "via_diameter": 0.8,
        "via_drill": 0.4,
        "wire_width": 6
      }}
    ],
    "meta": {{
      "version": 3
    }},
    "net_colors": null,
    "netclass_assignments": null,
    "netclass_patterns": []
  }},
  "pcbnew": {{
    "last_paths": {{
      "gencad": "",
      "idf": "",
      "netlist": "",
      "plot": "gerbers/",
      "specctra_dsn": "",
      "step": "",
      "svg": "",
      "vrml": ""
    }},
    "page_layout_descr_file": ""
  }},
  "schematic": {{
    "annotate_start_num": 0,
    "drawing": {{
      "dashed_lines_dash_length_ratio": 12.0,
      "dashed_lines_gap_length_ratio": 3.0,
      "default_line_thickness": 6.0,
      "default_text_size": 50.0,
      "field_names": [],
      "intersheets_ref_own_page": false,
      "intersheets_ref_prefix": "",
      "intersheets_ref_short": false,
      "intersheets_ref_show": false,
      "intersheets_ref_suffix": "",
      "junction_size_choice": 3,
      "label_size_ratio": 0.375,
      "operating_point_overlay_i_precision": 3,
      "operating_point_overlay_i_range": "~A",
      "operating_point_overlay_v_precision": 3,
      "operating_point_overlay_v_range": "~V",
      "overbar_offset_ratio": 1.23,
      "pin_symbol_size": 25.0,
      "text_offset_ratio": 0.15
    }},
    "legacy_lib_dir": "",
    "legacy_lib_list": [],
    "meta": {{
      "version": 1
    }},
    "net_format_name": "",
    "page_layout_descr_file": "",
    "plot_directory": "",
    "spice_current_sheet_as_root": false,
    "spice_external_command": "spice \\"%I\\"",
    "spice_model_current_sheet_as_root": true,
    "spice_save_all_currents": false,
    "spice_save_all_dissipations": false,
    "spice_save_all_voltages": false,
    "subsheet_field_names": [],
    "symbol_field_visible": {{
      "Datasheet": false,
      "Description": true,
      "Footprint": true,
      "Value": true
    }},
    "viewport": {{
      "viewports": []
    }}
  }},
  "sheets": [
    [
      "{uid()}",
      "Root"
    ]
  ],
  "text_variables": {{
    "AUTHOR": "theodorismmmm",
    "PROJECT": "{name}",
    "PAPER": "{paper}"
  }}
}}
'''


def sch_header(title, paper="A3"):
    return f'''(kicad_sch
\t(version 20231120)
\t(generator "eeschema")
\t(generator_version "8.0")
\t(uuid "{uid()}")
\t(paper "{paper}")
\t(title_block
\t\t(title "{sexp_escape(title)}")
\t\t(date "2026-05-01")
\t\t(rev "1.0")
\t\t(company "theodorismmmm")
\t\t(comment 1 "Concept wireless mechanical keyboard")
\t\t(comment 2 "Author: theodorismmmm")
\t)
'''


def pcb_header(title):
    return f'''(kicad_pcb
\t(version 20240108)
\t(generator "pcbnew")
\t(generator_version "8.0")
\t(general
\t\t(thickness 1.6)
\t\t(legacy_teardrops no)
\t)
\t(paper "A3")
\t(title_block
\t\t(title "{sexp_escape(title)}")
\t\t(date "2026-05-01")
\t\t(rev "1.0")
\t\t(company "theodorismmmm")
\t\t(comment 1 "Author: theodorismmmm")
\t)
\t(layers
\t\t(0 "F.Cu" signal)
\t\t(31 "B.Cu" signal)
\t\t(32 "B.Adhes" user "B.Adhesive")
\t\t(33 "F.Adhes" user "F.Adhesive")
\t\t(34 "B.Paste" user)
\t\t(35 "F.Paste" user)
\t\t(36 "B.SilkS" user "B.Silkscreen")
\t\t(37 "F.SilkS" user "F.Silkscreen")
\t\t(38 "B.Mask" user)
\t\t(39 "F.Mask" user)
\t\t(40 "Dwgs.User" user "User.Drawings")
\t\t(41 "Cmts.User" user "User.Comments")
\t\t(42 "Eco1.User" user "User.Eco1")
\t\t(43 "Eco2.User" user "User.Eco2")
\t\t(44 "Edge.Cuts" user)
\t\t(45 "Margin" user)
\t\t(46 "B.CrtYd" user "B.Courtyard")
\t\t(47 "F.CrtYd" user "F.Courtyard")
\t\t(48 "B.Fab" user)
\t\t(49 "F.Fab" user)
\t)
'''


def net_block(nets):
    lines = ['\t(net 0 "")']
    for idx, name in enumerate(nets, start=1):
        lines.append(f'\t(net {idx} "{sexp_escape(name)}")')
    return "\n".join(lines) + "\n"


def outline_rect(x0, y0, x1, y1, radius=2.0):
    pts = [
        (x0 + radius, y0),
        (x1 - radius, y0),
        (x1, y0 + radius),
        (x1, y1 - radius),
        (x1 - radius, y1),
        (x0 + radius, y1),
        (x0, y1 - radius),
        (x0, y0 + radius),
        (x0 + radius, y0),
    ]
    lines = []
    for i in range(len(pts) - 1):
        a = pts[i]
        b = pts[i + 1]
        lines.append(
            f'\t(gr_line (start {a[0]:.4f} {a[1]:.4f}) (end {b[0]:.4f} {b[1]:.4f}) '
            f'(stroke (width 0.1) (type default)) (layer "Edge.Cuts") (uuid "{uid()}"))'
        )
    return "\n".join(lines) + "\n"


def segment(x1, y1, x2, y2, width, layer, net_id, net_name):
    return (
        f'\t(segment (start {x1:.4f} {y1:.4f}) (end {x2:.4f} {y2:.4f}) '
        f'(width {width:.3f}) (layer "{layer}") (net {net_id}) (uuid "{uid()}"))\n'
    )


def via(x, y, net_id, size=0.6, drill=0.3):
    return (
        f'\t(via (at {x:.4f} {y:.4f}) (size {size}) (drill {drill}) '
        f'(layers "F.Cu" "B.Cu") (net {net_id}) (uuid "{uid()}"))\n'
    )


def property_block(name, value, x, y, layer, hide=False):
    hide_txt = " hide" if hide else ""
    return (
        f'\t\t(property "{name}" "{sexp_escape(value)}"\n'
        f'\t\t\t(at {x:.4f} {y:.4f} 0)\n'
        f'\t\t\t(layer "{layer}"){hide_txt}\n'
        f'\t\t\t(uuid "{uid()}")\n'
        f'\t\t\t(effects (font (size 1 1) (thickness 0.15)))\n'
        f'\t\t)\n'
    )


def mx_hotswap_footprint(ref, x, y, net1_id, net1_name, net2_id, net2_name, value="Kailh_MX_Hotswap"):
    pads = []
    pad_defs = [
        ("1", -6.35, -2.54, net1_id, net1_name, "roundrect"),
        ("2", 5.0, -5.08, net2_id, net2_name, "roundrect"),
        ("3", 0.0, 0.0, 0, "", "circle"),
        ("4", -3.81, 2.54, 0, "", "circle"),
        ("5", 2.54, 5.08, 0, "", "circle"),
    ]
    for num, px, py, nid, nname, shape in pad_defs:
        if num in ("1", "2"):
            pads.append(
                f'\t\t(pad "{num}" smd {shape} (at {px:.3f} {py:.3f}) (size 2.55 2.5) '
                f'(layers "B.Cu" "B.Paste" "B.Mask") (roundrect_rratio 0.25) '
                f'(net {nid} "{sexp_escape(nname)}") (uuid "{uid()}"))\n'
            )
        else:
            drill = 4.0 if num == "3" else 1.7
            size = 4.2 if num == "3" else 2.2
            pads.append(
                f'\t\t(pad "{num}" np_thru_hole circle (at {px:.3f} {py:.3f}) '
                f'(size {size} {size}) (drill {drill}) (layers "*.Cu" "*.Mask") '
                f'(uuid "{uid()}"))\n'
            )
    body = (
        f'\t(footprint "Socket_Keyboard_CherryMX"\n'
        f'\t\t(layer "F.Cu")\n'
        f'\t\t(uuid "{uid()}")\n'
        f'\t\t(at {x:.4f} {y:.4f})\n'
        f'\t\t(descr "Kailh MX hotswap socket")\n'
        f'\t\t(tags "mx hotswap kailh")\n'
        f'{property_block("Reference", ref, 0, -9.5, "F.SilkS")}'
        f'{property_block("Value", value, 0, 9.5, "F.Fab", hide=True)}'
        f'{property_block("Footprint", "Socket_Keyboard_CherryMX", 0, 0, "F.Fab", hide=True)}'
        f'{property_block("Datasheet", "~", 0, 0, "F.Fab", hide=True)}'
        f'\t\t(attr smd)\n'
        f'\t\t(fp_line (start -7 -7) (end 7 -7) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid "{uid()}"))\n'
        f'\t\t(fp_line (start 7 -7) (end 7 7) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid "{uid()}"))\n'
        f'\t\t(fp_line (start 7 7) (end -7 7) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid "{uid()}"))\n'
        f'\t\t(fp_line (start -7 7) (end -7 -7) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid "{uid()}"))\n'
        f'\t\t(fp_circle (center 0 0) (end 2 0) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))\n'
        f'{"".join(pads)}'
        f'\t)\n'
    )
    return body


def diode_footprint(ref, x, y, net_a_id, net_a_name, net_c_id, net_c_name, rot=0):
    return (
        f'\t(footprint "Diode_SMD:D_SOD-123"\n'
        f'\t\t(layer "F.Cu")\n'
        f'\t\t(uuid "{uid()}")\n'
        f'\t\t(at {x:.4f} {y:.4f} {rot})\n'
        f'\t\t(descr "SOD-123 diode")\n'
        f'\t\t(tags "diode")\n'
        f'{property_block("Reference", ref, 0, -2.2, "F.SilkS")}'
        f'{property_block("Value", "1N4148W", 0, 2.2, "F.Fab", hide=True)}'
        f'{property_block("Footprint", "Diode_SMD:D_SOD-123", 0, 0, "F.Fab", hide=True)}'
        f'\t\t(attr smd)\n'
        f'\t\t(fp_line (start -1.7 -0.9) (end 1.7 -0.9) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid "{uid()}"))\n'
        f'\t\t(fp_line (start 1.7 -0.9) (end 1.7 0.9) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid "{uid()}"))\n'
        f'\t\t(fp_line (start 1.7 0.9) (end -1.7 0.9) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid "{uid()}"))\n'
        f'\t\t(fp_line (start -1.7 0.9) (end -1.7 -0.9) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid "{uid()}"))\n'
        f'\t\t(pad "1" smd rect (at -1.65 0) (size 0.9 1.2) (layers "F.Cu" "F.Paste" "F.Mask") '
        f'(net {net_a_id} "{sexp_escape(net_a_name)}") (uuid "{uid()}"))\n'
        f'\t\t(pad "2" smd rect (at 1.65 0) (size 0.9 1.2) (layers "F.Cu" "F.Paste" "F.Mask") '
        f'(net {net_c_id} "{sexp_escape(net_c_name)}") (uuid "{uid()}"))\n'
        f'\t)\n'
    )


def generic_smd_ic(ref, value, footprint, x, y, pads, silk_w=5, silk_h=5):
    pad_txt = []
    for p in pads:
        pad_txt.append(
            f'\t\t(pad "{p["num"]}" smd {p.get("shape", "rect")} (at {p["x"]:.3f} {p["y"]:.3f}) '
            f'(size {p["sx"]:.3f} {p["sy"]:.3f}) (layers "F.Cu" "F.Paste" "F.Mask") '
            f'(net {p["net_id"]} "{sexp_escape(p["net_name"])}") (uuid "{uid()}"))\n'
        )
    return (
        f'\t(footprint "{sexp_escape(footprint)}"\n'
        f'\t\t(layer "F.Cu")\n'
        f'\t\t(uuid "{uid()}")\n'
        f'\t\t(at {x:.4f} {y:.4f})\n'
        f'\t\t(descr "{sexp_escape(value)}")\n'
        f'\t\t(tags "ic")\n'
        f'{property_block("Reference", ref, 0, -(silk_h / 2 + 1.5), "F.SilkS")}'
        f'{property_block("Value", value, 0, silk_h / 2 + 1.5, "F.Fab", hide=True)}'
        f'{property_block("Footprint", footprint, 0, 0, "F.Fab", hide=True)}'
        f'\t\t(attr smd)\n'
        f'\t\t(fp_rect (start {-silk_w/2:.3f} {-silk_h/2:.3f}) (end {silk_w/2:.3f} {silk_h/2:.3f}) '
        f'(stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS") (uuid "{uid()}"))\n'
        f'{"".join(pad_txt)}'
        f'\t)\n'
    )


def connector_footprint(ref, value, footprint, x, y, pads, w=8, h=4):
    return generic_smd_ic(ref, value, footprint, x, y, pads, silk_w=w, silk_h=h)


def sch_symbol_box(ref, value, x, y, pins, lib_id="Device:R"):
    pin_txt = []
    for i, pin in enumerate(pins):
        px = x - 10.16
        py = y + (i - (len(pins) - 1) / 2) * 2.54
        pin_txt.append(
            f'\t\t(pin {pin["etype"]} line (at {px:.2f} {py:.2f} 0) (length 2.54)\n'
            f'\t\t\t(name "{sexp_escape(pin["name"])}" (effects (font (size 1.27 1.27))))\n'
            f'\t\t\t(number "{pin["num"]}" (effects (font (size 1.27 1.27))))\n'
            f'\t\t\t(uuid "{uid()}")\n'
            f'\t\t)\n'
        )
    h = max(5.08, len(pins) * 2.54 + 2.54)
    return (
        f'\t(symbol (lib_id "{lib_id}") (at {x:.2f} {y:.2f} 0) (unit 1)\n'
        f'\t\t(in_bom yes) (on_board yes) (dnp no)\n'
        f'\t\t(uuid "{uid()}")\n'
        f'\t\t(property "Reference" "{ref}" (at {x:.2f} {y - h/2 - 2:.2f} 0)\n'
        f'\t\t\t(effects (font (size 1.27 1.27))))\n'
        f'\t\t(property "Value" "{sexp_escape(value)}" (at {x:.2f} {y + h/2 + 2:.2f} 0)\n'
        f'\t\t\t(effects (font (size 1.27 1.27))))\n'
        f'\t\t(property "Footprint" "" (at {x:.2f} {y:.2f} 0)\n'
        f'\t\t\t(effects (font (size 1.27 1.27)) hide))\n'
        f'\t\t(property "Datasheet" "~" (at {x:.2f} {y:.2f} 0)\n'
        f'\t\t\t(effects (font (size 1.27 1.27)) hide))\n'
        f'\t\t(pin_numbers hide)\n'
        f'\t\t(instances (project "" (path "/{uid()}" (reference "{ref}") (unit 1))))\n'
        f'{"".join(pin_txt)}'
        f'\t)\n'
    )


def sch_wire(x1, y1, x2, y2):
    return (
        f'\t(wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f}))\n'
        f'\t\t(stroke (width 0) (type default))\n'
        f'\t\t(uuid "{uid()}"))\n'
    )


def sch_label(name, x, y):
    return (
        f'\t(label "{sexp_escape(name)}" (at {x:.2f} {y:.2f} 0) (fields_autoplaced)\n'
        f'\t\t(effects (font (size 1.27 1.27)) (justify left bottom))\n'
        f'\t\t(uuid "{uid()}"))\n'
    )


def sch_junction(x, y):
    return f'\t(junction (at {x:.2f} {y:.2f}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))\n'


def gerber_header(layer_name):
    return (
        "G04 #@! TF.GenerationSoftware,theodorismmmm,KeyboardPCB,1.0*\n"
        f"G04 #@! TF.FileFunction,{layer_name}*\n"
        "G04 #@! TF.Part,Single*\n"
        "%FSLAX46Y46*%\n"
        "%MOMM*%\n"
        "%LPD*%\n"
        "G75*\n"
        "%ADD10C,0.200000*%\n"
        "%ADD11C,0.500000*%\n"
        "%ADD12C,1.500000*%\n"
        "%ADD13R,2.550000X2.500000*%\n"
        "%ADD14R,0.900000X1.200000*%\n"
        "%ADD15C,0.600000*%\n"
    )


def gerber_flash(x, y, aperture=12):
    return f"D{aperture:02d}*\nX{int(round(x * 1e4))}Y{int(round(y * 1e4))}D03*\n"


def gerber_draw_line(x1, y1, x2, y2, aperture=10):
    return (
        f"D{aperture:02d}*\n"
        f"X{int(round(x1 * 1e4))}Y{int(round(y1 * 1e4))}D02*\n"
        f"X{int(round(x2 * 1e4))}Y{int(round(y2 * 1e4))}D01*\n"
    )


def gerber_rect_outline(x0, y0, x1, y1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    out = []
    for i in range(len(pts) - 1):
        out.append(gerber_draw_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 10))
    return "".join(out)


def write_gerber(path, layer_name, body):
    write_text(path, gerber_header(layer_name) + body + "M02*\n")


def write_excellon(path, holes):
    lines = [
        "M48",
        "METRIC,TZ",
        "T1C0.3000",
        "T2C1.5000",
        "T3C4.0000",
        "%",
        "G90",
        "G05",
        "M72",
    ]
    current = None
    for x, y, tool in holes:
        if tool != current:
            lines.append(f"T{tool}")
            current = tool
        lines.append(f"X{int(round(x * 10000))}Y{int(round(y * 10000))}")
    lines.append("M30")
    write_text(path, "\n".join(lines) + "\n")


def mm_to_px(mm, scale):
    return int(round(mm * scale))


def render_board(
    path,
    width_mm,
    height_mm,
    pads,
    traces,
    silk_texts,
    outline,
    side="top",
    scale=8,
):
    margin = 20
    img_w = mm_to_px(width_mm, scale) + margin * 2
    img_h = mm_to_px(height_mm, scale) + margin * 2
    img = Image.new("RGB", (img_w, img_h), (24, 28, 32))
    draw = ImageDraw.Draw(img, "RGBA")

    def tx(x):
        return margin + mm_to_px(x, scale)

    def ty(y):
        return margin + mm_to_px(y, scale)

    board_color = (20, 110, 55, 255) if side == "top" else (18, 95, 48, 255)
    x0, y0, x1, y1 = outline
    draw.rounded_rectangle(
        [tx(x0), ty(y0), tx(x1), ty(y1)],
        radius=mm_to_px(2.0, scale),
        fill=board_color,
        outline=(10, 60, 30, 255),
        width=2,
    )

    copper = (205, 145, 55, 230) if side == "top" else (190, 130, 45, 230)
    for tr in traces:
        if tr.get("side", "top") != side and tr.get("side") != "both":
            continue
        draw.line(
            [tx(tr["x1"]), ty(tr["y1"]), tx(tr["x2"]), ty(tr["y2"])],
            fill=copper,
            width=max(2, mm_to_px(tr.get("w", 0.25), scale)),
        )

    for pad in pads:
        if pad.get("side", "top") not in (side, "both"):
            continue
        px = tx(pad["x"])
        py = ty(pad["y"])
        sx = max(2, mm_to_px(pad.get("sx", 1.5), scale))
        sy = max(2, mm_to_px(pad.get("sy", 1.5), scale))
        shape = pad.get("shape", "rect")
        fill = copper
        if pad.get("mask", True):
            if shape == "circle":
                draw.ellipse([px - sx, py - sy, px + sx, py + sy], fill=fill)
                hole = pad.get("hole", 0)
                if hole:
                    hr = max(1, mm_to_px(hole / 2, scale))
                    draw.ellipse([px - hr, py - hr, px + hr, py + hr], fill=(30, 30, 30, 255))
            else:
                draw.rounded_rectangle(
                    [px - sx, py - sy, px + sx, py + sy],
                    radius=max(1, sx // 4),
                    fill=fill,
                )

    silk = (235, 235, 230, 255)
    for text in silk_texts:
        if text.get("side", "top") != side:
            continue
        draw.text((tx(text["x"]), ty(text["y"])), text["t"], fill=silk)

    for pad in pads:
        if pad.get("kind") == "switch" and side == "top":
            cx, cy = tx(pad["x"]), ty(pad["y"])
            r = mm_to_px(7, scale)
            draw.rectangle([cx - r, cy - r, cx + r, cy + r], outline=silk, width=1)
            draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], outline=silk, width=1)

    label = "TOP" if side == "top" else "BOTTOM"
    draw.text((margin, 4), f"{label}  theodorismmmm", fill=(200, 210, 220, 255))
    img.save(path, "PNG")


def route_manhattan(points, width, layer, net_id, net_name):
    segs = []
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]
        if abs(x1 - x2) < 1e-6 or abs(y1 - y2) < 1e-6:
            segs.append(segment(x1, y1, x2, y2, width, layer, net_id, net_name))
        else:
            segs.append(segment(x1, y1, x2, y1, width, layer, net_id, net_name))
            segs.append(segment(x2, y1, x2, y2, width, layer, net_id, net_name))
    return "".join(segs)


def copy_file(src, dst):
    ensure_dir(os.path.dirname(dst))
    with open(src, "rb") as s, open(dst, "wb") as d:
        d.write(s.read())
