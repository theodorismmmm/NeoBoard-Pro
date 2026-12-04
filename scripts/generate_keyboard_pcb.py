#!/usr/bin/env python3
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from kicad_common import (
    copy_file,
    diode_footprint,
    ensure_dir,
    generic_smd_ic,
    gerber_draw_line,
    gerber_flash,
    gerber_rect_outline,
    kicad_pro,
    mx_hotswap_footprint,
    net_block,
    outline_rect,
    pcb_header,
    render_board,
    route_manhattan,
    sch_header,
    sch_junction,
    sch_label,
    sch_symbol_box,
    sch_wire,
    segment,
    uid,
    via,
    write_bom,
    write_excellon,
    write_gerber,
    write_text,
)

U = 19.05
ORIGIN_X = 14.0
ORIGIN_Y = 16.0
BOARD_W = 322.0
BOARD_H = 130.0
OUT_DIR = "/workspace/pcb/keyboard"
DOCS_DIR = "/workspace/docs/renders"


def key_layout():
    rows = []
    r0 = [
        (0.0, "Esc"),
        (1.25, "F1"),
        (2.25, "F2"),
        (3.25, "F3"),
        (4.25, "F4"),
        (5.5, "F5"),
        (6.5, "F6"),
        (7.5, "F7"),
        (8.5, "F8"),
        (9.75, "F9"),
        (10.75, "F10"),
        (11.75, "F11"),
        (12.75, "F12"),
        (14.0, "Del"),
        (15.0, "Home"),
    ]
    rows.append((0, r0))
    r1 = [
        (0.0, "Grv"),
        (1.0, "1"),
        (2.0, "2"),
        (3.0, "3"),
        (4.0, "4"),
        (5.0, "5"),
        (6.0, "6"),
        (7.0, "7"),
        (8.0, "8"),
        (9.0, "9"),
        (10.0, "0"),
        (11.0, "Min"),
        (12.0, "Eql"),
        (13.0, "BSP"),
        (14.5, "PgUp"),
        (15.5, "PgDn"),
    ]
    rows.append((1, r1))
    r2 = [
        (0.0, "Tab"),
        (1.5, "Q"),
        (2.5, "W"),
        (3.5, "E"),
        (4.5, "R"),
        (5.5, "T"),
        (6.5, "Y"),
        (7.5, "U"),
        (8.5, "I"),
        (9.5, "O"),
        (10.5, "P"),
        (11.5, "Lb"),
        (12.5, "Rb"),
        (13.5, "Bsl"),
        (15.0, "End"),
    ]
    rows.append((2, r2))
    r3 = [
        (0.0, "Caps"),
        (1.75, "A"),
        (2.75, "S"),
        (3.75, "D"),
        (4.75, "F"),
        (5.75, "G"),
        (6.75, "H"),
        (7.75, "J"),
        (8.75, "K"),
        (9.75, "L"),
        (10.75, "Sc"),
        (11.75, "Qt"),
        (12.75, "Ent"),
        (15.0, "Prt"),
    ]
    rows.append((3, r3))
    r4 = [
        (0.0, "Ls"),
        (2.25, "Z"),
        (3.25, "X"),
        (4.25, "C"),
        (5.25, "V"),
        (6.25, "B"),
        (7.25, "N"),
        (8.25, "M"),
        (9.25, "Com"),
        (10.25, "Dot"),
        (11.25, "Sl"),
        (12.25, "Rs"),
        (14.0, "Up"),
        (15.0, "Ins"),
    ]
    rows.append((4, r4))
    r5 = [
        (0.0, "LCtl"),
        (1.25, "LGui"),
        (2.5, "LAlt"),
        (3.75, "Spc"),
        (8.25, "RAlt"),
        (9.5, "Menu"),
        (10.75, "RCtl"),
        (13.0, "Left"),
        (14.0, "Down"),
        (15.0, "Right"),
    ]
    rows.append((5, r5))
    keys = []
    idx = 1
    max_center = BOARD_W - 12.0
    for row_i, items in rows:
        for col_i, (u_offset, name) in enumerate(items):
            x = ORIGIN_X + u_offset * U
            if x > max_center:
                raise ValueError(f"key {name} center {x:.2f} exceeds board {BOARD_W}")
            y = ORIGIN_Y + row_i * U
            keys.append(
                {
                    "ref": f"SW{idx}",
                    "dref": f"D{idx}",
                    "name": name,
                    "x": x,
                    "y": y,
                    "row": row_i,
                    "col": col_i,
                    "idx": idx,
                }
            )
            idx += 1
    return keys


def build_nets(keys):
    nets = []
    for r in range(6):
        nets.append(f"ROW{r}")
    for c in range(16):
        nets.append(f"COL{c}")
    for k in keys:
        nets.append(f"SW{k['idx']}_MID")
    nets.extend(
        [
            "GND",
            "VBAT",
            "VSYS",
            "VBUS",
            "3V3",
            "USB_D+",
            "USB_D-",
            "CHG_STAT",
            "ENC_A",
            "ENC_B",
            "ENC_SW",
            "I2C_SDA",
            "I2C_SCL",
            "UART_TX",
            "UART_RX",
            "SIDE_5V",
            "DETECT",
            "DISP_CS",
            "DISP_DC",
            "DISP_RST",
            "DISP_SCK",
            "DISP_MOSI",
            "DISP_BL",
            "SWD_CLK",
            "SWD_DIO",
            "RESET",
            "PWR_SW",
            "BAT_P",
            "BAT_N",
        ]
    )
    return nets


def generate():
    ensure_dir(OUT_DIR)
    ensure_dir(os.path.join(OUT_DIR, "gerbers"))
    ensure_dir(os.path.join(OUT_DIR, "renders"))
    ensure_dir(DOCS_DIR)

    keys = key_layout()
    nets = build_nets(keys)
    net_id = {name: i + 1 for i, name in enumerate(nets)}

    write_text(os.path.join(OUT_DIR, "keyboard.kicad_pro"), kicad_pro("keyboard"))

    sch = [sch_header("Wireless 75% Keyboard Main PCB")]
    sch.append(f'\t(lib_symbols)\n')
    y_cursor = 20.0
    for i, k in enumerate(keys[:12]):
        x = 30 + (i % 4) * 40
        y = 30 + (i // 4) * 30
        sch.append(
            sch_symbol_box(
                k["ref"],
                f"MX_{k['name']}",
                x,
                y,
                [
                    {"num": "1", "name": f"COL{k['col']}", "etype": "passive"},
                    {"num": "2", "name": f"ROW{k['row']}", "etype": "passive"},
                ],
                "Switch:SW_Push",
            )
        )
        sch.append(sch_label(f"COL{k['col']}", x - 15, y - 1.27))
        sch.append(sch_label(f"ROW{k['row']}", x - 15, y + 1.27))
        sch.append(sch_wire(x - 12.7, y - 1.27, x - 10.16, y - 1.27))
        sch.append(sch_wire(x - 12.7, y + 1.27, x - 10.16, y + 1.27))
    blocks = [
        ("U1", "E73-2G4M08S1C", 180, 40, [
            {"num": "1", "name": "VDD", "etype": "power_in"},
            {"num": "2", "name": "GND", "etype": "power_in"},
            {"num": "3", "name": "USB_D+", "etype": "bidirectional"},
            {"num": "4", "name": "USB_D-", "etype": "bidirectional"},
            {"num": "5", "name": "SDA", "etype": "bidirectional"},
            {"num": "6", "name": "SCL", "etype": "bidirectional"},
        ]),
        ("U2", "BQ24075", 180, 90, [
            {"num": "1", "name": "IN", "etype": "power_in"},
            {"num": "2", "name": "OUT", "etype": "power_out"},
            {"num": "3", "name": "BAT", "etype": "passive"},
            {"num": "4", "name": "GND", "etype": "power_in"},
            {"num": "5", "name": "CE", "etype": "input"},
            {"num": "6", "name": "STAT", "etype": "output"},
        ]),
        ("J1", "USB_C_Receptacle", 260, 40, [
            {"num": "A1", "name": "GND", "etype": "passive"},
            {"num": "A4", "name": "VBUS", "etype": "passive"},
            {"num": "A6", "name": "D+", "etype": "passive"},
            {"num": "A7", "name": "D-", "etype": "passive"},
        ]),
        ("J2", "Pogo_6Pin_Sidebar", 260, 90, [
            {"num": "1", "name": "SIDE_5V", "etype": "passive"},
            {"num": "2", "name": "GND", "etype": "passive"},
            {"num": "3", "name": "SDA", "etype": "passive"},
            {"num": "4", "name": "SCL", "etype": "passive"},
            {"num": "5", "name": "TX", "etype": "passive"},
            {"num": "6", "name": "DETECT", "etype": "passive"},
        ]),
        ("SW_ENC", "EC11", 320, 40, [
            {"num": "A", "name": "A", "etype": "passive"},
            {"num": "B", "name": "B", "etype": "passive"},
            {"num": "C", "name": "COM", "etype": "passive"},
            {"num": "S1", "name": "SW", "etype": "passive"},
            {"num": "S2", "name": "SW", "etype": "passive"},
        ]),
        ("DISP1", "ST7789_1p3", 320, 90, [
            {"num": "1", "name": "VCC", "etype": "power_in"},
            {"num": "2", "name": "GND", "etype": "power_in"},
            {"num": "3", "name": "SCL", "etype": "input"},
            {"num": "4", "name": "SDA", "etype": "bidirectional"},
            {"num": "5", "name": "RES", "etype": "input"},
            {"num": "6", "name": "DC", "etype": "input"},
            {"num": "7", "name": "CS", "etype": "input"},
            {"num": "8", "name": "BL", "etype": "input"},
        ]),
        ("BT1", "LiPo_JST_PH", 360, 40, [
            {"num": "1", "name": "BAT+", "etype": "passive"},
            {"num": "2", "name": "BAT-", "etype": "passive"},
        ]),
        ("SW_PWR", "Power_Switch", 360, 70, [
            {"num": "1", "name": "BAT", "etype": "passive"},
            {"num": "2", "name": "SYS", "etype": "passive"},
            {"num": "3", "name": "GND", "etype": "passive"},
        ]),
    ]
    for ref, value, x, y, pins in blocks:
        sch.append(sch_symbol_box(ref, value, x, y, pins, "Device:R"))
    sch.append(sch_label("3V3", 165, 35))
    sch.append(sch_label("GND", 165, 37.5))
    sch.append(sch_label("I2C_SDA", 165, 45))
    sch.append(sch_label("I2C_SCL", 165, 47.5))
    sch.append(sch_junction(165, 45))
    sch.append(
        f'\t(text "75% wireless keyboard matrix + power + interconnect\\nAuthor: theodorismmmm\\n{len(keys)} MX hotswap switches"\n'
        f'\t\t(exclude_from_sim no) (at 50 150 0)\n'
        f'\t\t(effects (font (size 2 2) (thickness 0.3)) (justify left bottom))\n'
        f'\t\t(uuid "{uid()}"))\n'
    )
    sch.append(")\n")
    write_text(os.path.join(OUT_DIR, "keyboard.kicad_sch"), "".join(sch))

    pcb = [pcb_header("Wireless 75% Keyboard Main PCB")]
    pcb.append(net_block(nets))
    pcb.append(
        "\t(setup\n"
        "\t\t(pad_to_mask_clearance 0.05)\n"
        "\t\t(allow_soldermask_bridges_in_footprints no)\n"
        "\t\t(pcbplotparams\n"
        "\t\t\t(layerselection 0x00010fc_ffffffff)\n"
        "\t\t\t(plot_on_all_layers_selection 0x0000000_00000000)\n"
        "\t\t\t(disableapertmacros no)\n"
        "\t\t\t(usegerberextensions no)\n"
        "\t\t\t(usegerberattributes yes)\n"
        "\t\t\t(usegerberadvancedattributes yes)\n"
        "\t\t\t(creategerberjobfile yes)\n"
        "\t\t\t(dashed_line_dash_ratio 12.000000)\n"
        "\t\t\t(dashed_line_gap_ratio 3.000000)\n"
        "\t\t\t(svgprecision 4)\n"
        "\t\t\t(plotframeref no)\n"
        "\t\t\t(viasonmask no)\n"
        "\t\t\t(mode 1)\n"
        "\t\t\t(useauxorigin no)\n"
        "\t\t\t(hpglpennumber 1)\n"
        "\t\t\t(hpglpenspeed 20)\n"
        "\t\t\t(hpglpendiameter 15.000000)\n"
        "\t\t\t(pdf_front_fp_property_popups yes)\n"
        "\t\t\t(pdf_back_fp_property_popups yes)\n"
        "\t\t\t(dxfpolygonmode yes)\n"
        "\t\t\t(dxfimperialunits yes)\n"
        "\t\t\t(dxfusepcbnewfont yes)\n"
        "\t\t\t(psnegative no)\n"
        "\t\t\t(psa4output no)\n"
        "\t\t\t(plotreference yes)\n"
        "\t\t\t(plotvalue yes)\n"
        "\t\t\t(plotfptext yes)\n"
        "\t\t\t(plotinvisibletext no)\n"
        "\t\t\t(sketchpadsonfab no)\n"
        "\t\t\t(subtractmaskfromsilk no)\n"
        "\t\t\t(outputformat 1)\n"
        "\t\t\t(mirror no)\n"
        "\t\t\t(drillshape 1)\n"
        "\t\t\t(scaleselection 1)\n"
        "\t\t\t(outputdirectory \"gerbers/\")\n"
        "\t\t)\n"
        "\t)\n"
    )
    pcb.append(outline_rect(0, 0, BOARD_W, BOARD_H, radius=2.5))

    render_pads = []
    render_traces = []
    silk_texts = [{"x": 8, "y": 6, "t": "theodorismmmm 75% KB", "side": "top"}]
    holes = []
    gerber_fcu = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]
    gerber_bcu = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]
    gerber_fmask = []
    gerber_bmask = []
    gerber_fsilk = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]
    gerber_bsilk = []
    gerber_edge = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]

    col_bus_y = {}
    for c in range(16):
        col_bus_y[c] = BOARD_H - 8.0 - (c % 4) * 1.2

    row_bus_x = {}
    for r in range(6):
        row_bus_x[r] = 6.0 + r * 1.2

    for k in keys:
        mid = f"SW{k['idx']}_MID"
        col = f"COL{k['col']}"
        row = f"ROW{k['row']}"
        pcb.append(
            mx_hotswap_footprint(
                k["ref"],
                k["x"],
                k["y"],
                net_id[col],
                col,
                net_id[mid],
                mid,
            )
        )
        dx = k["x"] + 8.5
        dy = k["y"] + 0.0
        pcb.append(
            diode_footprint(
                k["dref"],
                dx,
                dy,
                net_id[mid],
                mid,
                net_id[row],
                row,
                rot=90,
            )
        )
        pad1x, pad1y = k["x"] - 6.35, k["y"] - 2.54
        pad2x, pad2y = k["x"] + 5.0, k["y"] - 5.08
        mid_x, mid_y = dx - 1.65, dy
        row_x, row_y = dx + 1.65, dy

        pcb.append(segment(pad2x, pad2y, mid_x, pad2y, 0.25, "B.Cu", net_id[mid], mid))
        pcb.append(segment(mid_x, pad2y, mid_x, mid_y, 0.25, "B.Cu", net_id[mid], mid))
        pcb.append(via(mid_x, mid_y, net_id[mid]))
        pcb.append(segment(mid_x, mid_y, mid_x, mid_y, 0.25, "F.Cu", net_id[mid], mid))

        pcb.append(
            route_manhattan(
                [(pad1x, pad1y), (pad1x, col_bus_y[k["col"]]), (k["x"], col_bus_y[k["col"]])],
                0.25,
                "B.Cu",
                net_id[col],
                col,
            )
        )
        pcb.append(
            route_manhattan(
                [(row_x, row_y), (row_bus_x[k["row"]], row_y), (row_bus_x[k["row"]], k["y"])],
                0.25,
                "F.Cu",
                net_id[row],
                row,
            )
        )

        render_pads.extend(
            [
                {"x": k["x"], "y": k["y"], "sx": 7, "sy": 7, "shape": "rect", "side": "top", "kind": "switch"},
                {"x": pad1x, "y": pad1y, "sx": 1.3, "sy": 1.25, "shape": "rect", "side": "bottom"},
                {"x": pad2x, "y": pad2y, "sx": 1.3, "sy": 1.25, "shape": "rect", "side": "bottom"},
                {"x": mid_x, "y": mid_y, "sx": 0.5, "sy": 0.6, "shape": "rect", "side": "top"},
                {"x": row_x, "y": row_y, "sx": 0.5, "sy": 0.6, "shape": "rect", "side": "top"},
                {"x": k["x"], "y": k["y"], "sx": 2.1, "sy": 2.1, "shape": "circle", "side": "both", "hole": 4.0},
            ]
        )
        render_traces.extend(
            [
                {"x1": pad2x, "y1": pad2y, "x2": mid_x, "y2": pad2y, "w": 0.3, "side": "bottom"},
                {"x1": mid_x, "y1": pad2y, "x2": mid_x, "y2": mid_y, "w": 0.3, "side": "bottom"},
                {"x1": pad1x, "y1": pad1y, "x2": pad1x, "y2": col_bus_y[k["col"]], "w": 0.3, "side": "bottom"},
                {"x1": row_x, "y1": row_y, "x2": row_bus_x[k["row"]], "y2": row_y, "w": 0.3, "side": "top"},
            ]
        )
        holes.append((k["x"], k["y"], 3))
        holes.append((k["x"] - 3.81, k["y"] + 2.54, 2))
        holes.append((k["x"] + 2.54, k["y"] + 5.08, 2))
        holes.append((mid_x, mid_y, 1))
        gerber_bcu.append(gerber_flash(pad1x, pad1y, 13))
        gerber_bcu.append(gerber_flash(pad2x, pad2y, 13))
        gerber_fcu.append(gerber_flash(mid_x, mid_y, 14))
        gerber_fcu.append(gerber_flash(row_x, row_y, 14))
        gerber_bmask.append(gerber_flash(pad1x, pad1y, 13))
        gerber_bmask.append(gerber_flash(pad2x, pad2y, 13))
        gerber_fmask.append(gerber_flash(mid_x, mid_y, 14))
        gerber_fsilk.append(gerber_draw_line(k["x"] - 7, k["y"] - 7, k["x"] + 7, k["y"] - 7))
        gerber_fsilk.append(gerber_draw_line(k["x"] + 7, k["y"] - 7, k["x"] + 7, k["y"] + 7))
        gerber_fsilk.append(gerber_draw_line(k["x"] + 7, k["y"] + 7, k["x"] - 7, k["y"] + 7))
        gerber_fsilk.append(gerber_draw_line(k["x"] - 7, k["y"] + 7, k["x"] - 7, k["y"] - 7))
        silk_texts.append({"x": k["x"] - 3, "y": k["y"] - 8.5, "t": k["ref"], "side": "top"})

    for c in range(16):
        ys = col_bus_y[c]
        pcb.append(segment(ORIGIN_X - 5, ys, BOARD_W - 40, ys, 0.3, "B.Cu", net_id[f"COL{c}"], f"COL{c}"))
        render_traces.append({"x1": ORIGIN_X - 5, "y1": ys, "x2": BOARD_W - 40, "y2": ys, "w": 0.35, "side": "bottom"})
        gerber_bcu.append(gerber_draw_line(ORIGIN_X - 5, ys, BOARD_W - 40, ys, 10))
    for r in range(6):
        xs = row_bus_x[r]
        pcb.append(segment(xs, ORIGIN_Y - 5, xs, BOARD_H - 20, 0.3, "F.Cu", net_id[f"ROW{r}"], f"ROW{r}"))
        render_traces.append({"x1": xs, "y1": ORIGIN_Y - 5, "x2": xs, "y2": BOARD_H - 20, "w": 0.35, "side": "top"})
        gerber_fcu.append(gerber_draw_line(xs, ORIGIN_Y - 5, xs, BOARD_H - 20, 10))

    mcu_x, mcu_y = 292.0, 28.0
    mcu_pads = []
    mcu_net_map = [
        ("1", -8.0, -5.0, "3V3"),
        ("2", -8.0, -2.5, "GND"),
        ("3", -8.0, 0.0, "USB_D+"),
        ("4", -8.0, 2.5, "USB_D-"),
        ("5", -8.0, 5.0, "I2C_SDA"),
        ("6", 8.0, -5.0, "I2C_SCL"),
        ("7", 8.0, -2.5, "UART_TX"),
        ("8", 8.0, 0.0, "UART_RX"),
        ("9", 8.0, 2.5, "SWD_CLK"),
        ("10", 8.0, 5.0, "SWD_DIO"),
        ("11", -4.0, 7.0, "RESET"),
        ("12", 4.0, 7.0, "ENC_A"),
        ("13", -4.0, -7.0, "ENC_B"),
        ("14", 4.0, -7.0, "ENC_SW"),
        ("15", -2.0, 7.0, "DISP_CS"),
        ("16", 0.0, 7.0, "DISP_DC"),
        ("17", 2.0, 7.0, "DISP_RST"),
        ("18", -6.0, -7.0, "DISP_SCK"),
        ("19", -2.0, -7.0, "DISP_MOSI"),
        ("20", 2.0, -7.0, "DISP_BL"),
        ("21", -10.5, -5.0, "ROW0"),
        ("22", -10.5, -3.0, "ROW1"),
        ("23", -10.5, -1.0, "ROW2"),
        ("24", -10.5, 1.0, "ROW3"),
        ("25", -10.5, 3.0, "ROW4"),
        ("26", -10.5, 5.0, "ROW5"),
        ("27", 10.5, -6.5, "COL0"),
        ("28", 10.5, -5.2, "COL1"),
        ("29", 10.5, -3.9, "COL2"),
        ("30", 10.5, -2.6, "COL3"),
        ("31", 10.5, -1.3, "COL4"),
        ("32", 10.5, 0.0, "COL5"),
        ("33", 10.5, 1.3, "COL6"),
        ("34", 10.5, 2.6, "COL7"),
        ("35", 10.5, 3.9, "COL8"),
        ("36", 10.5, 5.2, "COL9"),
        ("37", 10.5, 6.5, "COL10"),
        ("38", -6.5, 8.5, "COL11"),
        ("39", -3.5, 8.5, "COL12"),
        ("40", -0.5, 8.5, "COL13"),
        ("41", 2.5, 8.5, "COL14"),
        ("42", 5.5, 8.5, "COL15"),
        ("43", -6.5, -8.5, "DETECT"),
    ]
    for num, px, py, nname in mcu_net_map:
        mcu_pads.append(
            {
                "num": num,
                "x": px,
                "y": py,
                "sx": 1.2,
                "sy": 0.7,
                "net_id": net_id[nname],
                "net_name": nname,
            }
        )
        render_pads.append({"x": mcu_x + px, "y": mcu_y + py, "sx": 0.6, "sy": 0.35, "side": "top"})
        gerber_fcu.append(gerber_flash(mcu_x + px, mcu_y + py, 14))
        gerber_fmask.append(gerber_flash(mcu_x + px, mcu_y + py, 14))
    pcb.append(
        generic_smd_ic(
            "U1",
            "E73-2G4M08S1C",
            "RF_Module:Ebyte_E73-2G4M08S1C",
            mcu_x,
            mcu_y,
            mcu_pads,
            silk_w=22.0,
            silk_h=18.0,
        )
    )
    silk_texts.append({"x": mcu_x - 6, "y": mcu_y - 10, "t": "U1 nRF52840", "side": "top"})
    for r in range(6):
        pcb.append(
            route_manhattan(
                [(mcu_x - 10.5, mcu_y - 5.0 + r * 2.0), (row_bus_x[r], mcu_y - 5.0 + r * 2.0), (row_bus_x[r], ORIGIN_Y)],
                0.25,
                "F.Cu",
                net_id[f"ROW{r}"],
                f"ROW{r}",
            )
        )
        render_traces.append(
            {
                "x1": mcu_x - 10.5,
                "y1": mcu_y - 5.0 + r * 2.0,
                "x2": row_bus_x[r],
                "y2": mcu_y - 5.0 + r * 2.0,
                "w": 0.25,
                "side": "top",
            }
        )
    for c in range(16):
        if c <= 10:
            px, py = 10.5, -6.5 + c * 1.3
        else:
            px, py = -6.5 + (c - 11) * 3.0, 8.5
        pcb.append(
            route_manhattan(
                [(mcu_x + px, mcu_y + py), (mcu_x + px, col_bus_y[c]), (BOARD_W - 40, col_bus_y[c])],
                0.25,
                "B.Cu",
                net_id[f"COL{c}"],
                f"COL{c}",
            )
        )
        render_traces.append(
            {
                "x1": mcu_x + px,
                "y1": mcu_y + py,
                "x2": mcu_x + px,
                "y2": col_bus_y[c],
                "w": 0.25,
                "side": "bottom",
            }
        )

    chg_x, chg_y = 292.0, 55.0
    chg_map = [
        ("1", -3.0, -2.5, "VBUS"),
        ("2", -1.0, -2.5, "VSYS"),
        ("3", 1.0, -2.5, "VBAT"),
        ("4", 3.0, -2.5, "GND"),
        ("5", -3.0, 2.5, "3V3"),
        ("6", -1.0, 2.5, "CHG_STAT"),
        ("7", 1.0, 2.5, "GND"),
        ("8", 3.0, 2.5, "VBAT"),
    ]
    chg_pads = []
    for num, px, py, nname in chg_map:
        chg_pads.append(
            {
                "num": num,
                "x": px,
                "y": py,
                "sx": 0.6,
                "sy": 1.2,
                "net_id": net_id[nname],
                "net_name": nname,
            }
        )
        render_pads.append({"x": chg_x + px, "y": chg_y + py, "sx": 0.3, "sy": 0.6, "side": "top"})
        gerber_fcu.append(gerber_flash(chg_x + px, chg_y + py, 14))
    pcb.append(
        generic_smd_ic(
            "U2",
            "BQ24075",
            "Package_SO:VQFN-16-1EP_3x3mm",
            chg_x,
            chg_y,
            chg_pads,
            silk_w=5,
            silk_h=5,
        )
    )

    usb_x, usb_y = 308.0, 8.0
    usb_map = [
        ("A1", -4.0, 2.0, "GND"),
        ("A4", -1.5, 2.0, "VBUS"),
        ("A5", 0.0, 2.0, "GND"),
        ("A6", 1.5, 2.0, "USB_D+"),
        ("A7", 3.0, 2.0, "USB_D-"),
        ("B1", -4.0, -2.0, "GND"),
        ("B4", -1.5, -2.0, "VBUS"),
        ("B5", 0.0, -2.0, "GND"),
        ("B6", 1.5, -2.0, "USB_D+"),
        ("B7", 3.0, -2.0, "USB_D-"),
    ]
    usb_pads = []
    for num, px, py, nname in usb_map:
        usb_pads.append(
            {
                "num": num,
                "x": px,
                "y": py,
                "sx": 0.6,
                "sy": 1.2,
                "net_id": net_id[nname],
                "net_name": nname,
            }
        )
        render_pads.append({"x": usb_x + px, "y": usb_y + py, "sx": 0.3, "sy": 0.6, "side": "top"})
        gerber_fcu.append(gerber_flash(usb_x + px, usb_y + py, 14))
    pcb.append(
        generic_smd_ic(
            "J1",
            "USB_C_16P",
            "Connector_USB:USB_C_Receptacle_USB2.0",
            usb_x,
            usb_y,
            usb_pads,
            silk_w=9,
            silk_h=8,
        )
    )

    enc_x, enc_y = 305.0, 42.0
    enc_map = [
        ("A", -3.5, 3.5, "ENC_A"),
        ("B", 0.0, 3.5, "ENC_B"),
        ("C", 3.5, 3.5, "GND"),
        ("S1", -2.5, -3.5, "ENC_SW"),
        ("S2", 2.5, -3.5, "GND"),
    ]
    enc_pads = []
    for num, px, py, nname in enc_map:
        enc_pads.append(
            {
                "num": num,
                "x": px,
                "y": py,
                "sx": 1.4,
                "sy": 1.4,
                "net_id": net_id[nname],
                "net_name": nname,
                "shape": "circle",
            }
        )
        render_pads.append(
            {
                "x": enc_x + px,
                "y": enc_y + py,
                "sx": 0.9,
                "sy": 0.9,
                "shape": "circle",
                "side": "both",
                "hole": 1.0,
            }
        )
        holes.append((enc_x + px, enc_y + py, 2))
        gerber_fcu.append(gerber_flash(enc_x + px, enc_y + py, 12))
        gerber_bcu.append(gerber_flash(enc_x + px, enc_y + py, 12))
    pcb.append(
        generic_smd_ic(
            "SW_ENC",
            "EC11",
            "Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical",
            enc_x,
            enc_y,
            enc_pads,
            silk_w=12,
            silk_h=12,
        )
    )
    silk_texts.append({"x": enc_x - 4, "y": enc_y - 8, "t": "ENC", "side": "top"})

    disp_x, disp_y = 292.0, 78.0
    disp_map = [
        ("1", -6.0, 4.0, "3V3"),
        ("2", -4.0, 4.0, "GND"),
        ("3", -2.0, 4.0, "DISP_SCK"),
        ("4", 0.0, 4.0, "DISP_MOSI"),
        ("5", 2.0, 4.0, "DISP_RST"),
        ("6", 4.0, 4.0, "DISP_DC"),
        ("7", 6.0, 4.0, "DISP_CS"),
        ("8", 8.0, 4.0, "DISP_BL"),
    ]
    disp_pads = []
    for num, px, py, nname in disp_map:
        disp_pads.append(
            {
                "num": num,
                "x": px,
                "y": py,
                "sx": 1.0,
                "sy": 1.5,
                "net_id": net_id[nname],
                "net_name": nname,
            }
        )
        render_pads.append({"x": disp_x + px, "y": disp_y + py, "sx": 0.5, "sy": 0.75, "side": "top"})
        gerber_fcu.append(gerber_flash(disp_x + px, disp_y + py, 14))
    pcb.append(
        generic_smd_ic(
            "DISP1",
            "ST7789_1p3_IPS",
            "Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical",
            disp_x,
            disp_y,
            disp_pads,
            silk_w=28,
            silk_h=24,
        )
    )
    silk_texts.append({"x": disp_x - 10, "y": disp_y - 10, "t": "1.3in ST7789", "side": "top"})
    render_pads.append({"x": disp_x, "y": disp_y - 4, "sx": 14, "sy": 10, "shape": "rect", "side": "top", "mask": False})

    bat_x, bat_y = 292.0, 108.0
    bat_pads = [
        {"num": "1", "x": -2.0, "y": 0.0, "sx": 1.5, "sy": 2.0, "net_id": net_id["BAT_P"], "net_name": "BAT_P"},
        {"num": "2", "x": 2.0, "y": 0.0, "sx": 1.5, "sy": 2.0, "net_id": net_id["BAT_N"], "net_name": "BAT_N"},
    ]
    for p in bat_pads:
        render_pads.append({"x": bat_x + p["x"], "y": bat_y + p["y"], "sx": 0.75, "sy": 1.0, "side": "top"})
        gerber_fcu.append(gerber_flash(bat_x + p["x"], bat_y + p["y"], 14))
    pcb.append(
        generic_smd_ic(
            "BT1",
            "JST_PH_2Pin_LiPo",
            "Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical",
            bat_x,
            bat_y,
            bat_pads,
            silk_w=8,
            silk_h=6,
        )
    )

    pwr_x, pwr_y = 308.0, 108.0
    pwr_pads = [
        {"num": "1", "x": -2.5, "y": 0.0, "sx": 1.2, "sy": 1.8, "net_id": net_id["BAT_P"], "net_name": "BAT_P"},
        {"num": "2", "x": 0.0, "y": 0.0, "sx": 1.2, "sy": 1.8, "net_id": net_id["VBAT"], "net_name": "VBAT"},
        {"num": "3", "x": 2.5, "y": 0.0, "sx": 1.2, "sy": 1.8, "net_id": net_id["GND"], "net_name": "GND"},
    ]
    for p in pwr_pads:
        render_pads.append({"x": pwr_x + p["x"], "y": pwr_y + p["y"], "sx": 0.6, "sy": 0.9, "side": "top"})
        gerber_fcu.append(gerber_flash(pwr_x + p["x"], pwr_y + p["y"], 14))
    pcb.append(
        generic_smd_ic(
            "SW_PWR",
            "SS12D00",
            "Button_Switch_SMD:SW_SPDT_PCM12",
            pwr_x,
            pwr_y,
            pwr_pads,
            silk_w=8,
            silk_h=4,
        )
    )

    pogo_x, pogo_y = 316.0, 70.0
    pogo_map = [
        ("1", 0.0, -7.5, "SIDE_5V"),
        ("2", 0.0, -4.5, "GND"),
        ("3", 0.0, -1.5, "I2C_SDA"),
        ("4", 0.0, 1.5, "I2C_SCL"),
        ("5", 0.0, 4.5, "UART_TX"),
        ("6", 0.0, 7.5, "DETECT"),
    ]
    pogo_pads = []
    for num, px, py, nname in pogo_map:
        pogo_pads.append(
            {
                "num": num,
                "x": px,
                "y": py,
                "sx": 2.0,
                "sy": 2.0,
                "net_id": net_id[nname],
                "net_name": nname,
                "shape": "circle",
            }
        )
        render_pads.append(
            {
                "x": pogo_x + px,
                "y": pogo_y + py,
                "sx": 1.2,
                "sy": 1.2,
                "shape": "circle",
                "side": "both",
                "hole": 0.8,
            }
        )
        holes.append((pogo_x + px, pogo_y + py, 2))
        gerber_fcu.append(gerber_flash(pogo_x + px, pogo_y + py, 12))
        gerber_bcu.append(gerber_flash(pogo_x + px, pogo_y + py, 12))
    pcb.append(
        generic_smd_ic(
            "J2",
            "Pogo_6P_Magnetic",
            "Connector:Pogo_6Pin_2.54mm",
            pogo_x,
            pogo_y,
            pogo_pads,
            silk_w=6,
            silk_h=18,
        )
    )
    silk_texts.append({"x": pogo_x - 10, "y": pogo_y - 12, "t": "SIDEBAR", "side": "top"})

    prot_x, prot_y = 275.0, 108.0
    prot_pads = [
        {"num": "1", "x": -1.5, "y": -1.5, "sx": 0.7, "sy": 0.7, "net_id": net_id["BAT_P"], "net_name": "BAT_P"},
        {"num": "2", "x": 1.5, "y": -1.5, "sx": 0.7, "sy": 0.7, "net_id": net_id["GND"], "net_name": "GND"},
        {"num": "3", "x": -1.5, "y": 1.5, "sx": 0.7, "sy": 0.7, "net_id": net_id["BAT_N"], "net_name": "BAT_N"},
        {"num": "4", "x": 1.5, "y": 1.5, "sx": 0.7, "sy": 0.7, "net_id": net_id["GND"], "net_name": "GND"},
    ]
    pcb.append(
        generic_smd_ic(
            "U3",
            "DW01A+FS8205",
            "Package_TO_SOT_SMD:SOT-23-6",
            prot_x,
            prot_y,
            prot_pads,
            silk_w=4,
            silk_h=3,
        )
    )

    power_routes = [
        [(usb_x - 1.5, usb_y + 2.0), (chg_x - 3.0, usb_y + 2.0), (chg_x - 3.0, chg_y - 2.5)],
        [(chg_x - 1.0, chg_y - 2.5), (mcu_x - 8.0, chg_y - 2.5), (mcu_x - 8.0, mcu_y - 5.0)],
        [(chg_x + 3.0, chg_y - 2.5), (pwr_x, chg_y - 2.5), (pwr_x, pwr_y)],
        [(bat_x - 2.0, bat_y), (pwr_x - 2.5, bat_y), (pwr_x - 2.5, pwr_y)],
        [(mcu_x - 8.0, mcu_y + 5.0), (pogo_x - 8.0, mcu_y + 5.0), (pogo_x, pogo_y - 1.5)],
        [(mcu_x + 8.0, mcu_y - 5.0), (pogo_x - 6.0, mcu_y - 5.0), (pogo_x, pogo_y + 1.5)],
        [(mcu_x + 8.0, mcu_y - 2.5), (pogo_x - 4.0, mcu_y - 2.5), (pogo_x, pogo_y + 4.5)],
        [(mcu_x - 6.5, mcu_y - 8.5), (pogo_x - 2.0, mcu_y - 8.5), (pogo_x, pogo_y + 7.5)],
        [(mcu_x + 4.0, mcu_y - 7.0), (enc_x - 2.5, mcu_y - 7.0), (enc_x - 2.5, enc_y - 3.5)],
        [(mcu_x - 4.0, mcu_y - 7.0), (enc_x + 0.0, mcu_y - 7.0), (enc_x + 0.0, enc_y + 3.5)],
        [(mcu_x + 4.0, mcu_y + 7.0), (enc_x - 3.5, enc_y + 7.0), (enc_x - 3.5, enc_y + 3.5)],
        [(mcu_x - 2.0, mcu_y + 7.0), (disp_x + 6.0, mcu_y + 7.0), (disp_x + 6.0, disp_y + 4.0)],
        [(mcu_x + 0.0, mcu_y + 7.0), (disp_x + 4.0, disp_y + 4.0)],
        [(mcu_x + 2.0, mcu_y + 7.0), (disp_x + 2.0, disp_y + 4.0)],
        [(mcu_x - 6.0, mcu_y - 7.0), (disp_x - 2.0, disp_y + 4.0)],
        [(mcu_x - 2.0, mcu_y - 7.0), (disp_x + 0.0, disp_y + 4.0)],
        [(mcu_x + 2.0, mcu_y - 7.0), (disp_x + 8.0, disp_y + 4.0)],
        [(usb_x + 1.5, usb_y + 2.0), (mcu_x - 8.0, usb_y + 2.0), (mcu_x - 8.0, mcu_y + 0.0)],
        [(usb_x + 3.0, usb_y + 2.0), (mcu_x - 10.0, usb_y + 2.0), (mcu_x - 10.0, mcu_y + 2.5), (mcu_x - 8.0, mcu_y + 2.5)],
        [(pogo_x, pogo_y - 7.5), (280.0, pogo_y - 7.5), (280.0, chg_y - 2.5), (chg_x - 1.0, chg_y - 2.5)],
        [(pogo_x, pogo_y - 4.5), (270.0, pogo_y - 4.5), (270.0, 120.0), (10.0, 120.0)],
        [(mcu_x - 8.0, mcu_y - 2.5), (10.0, mcu_y - 2.5), (10.0, 120.0)],
    ]
    power_nets = [
        "VBUS",
        "VSYS",
        "VBAT",
        "BAT_P",
        "I2C_SDA",
        "I2C_SCL",
        "UART_TX",
        "DETECT",
        "ENC_SW",
        "ENC_B",
        "ENC_A",
        "DISP_CS",
        "DISP_DC",
        "DISP_RST",
        "DISP_SCK",
        "DISP_MOSI",
        "DISP_BL",
        "USB_D+",
        "USB_D-",
        "SIDE_5V",
        "GND",
        "GND",
    ]
    for pts, nname in zip(power_routes, power_nets):
        layer = "F.Cu" if nname not in ("GND", "BAT_N") else "B.Cu"
        width = 0.5 if nname in ("VBUS", "VSYS", "VBAT", "BAT_P", "SIDE_5V", "GND", "3V3") else 0.25
        pcb.append(route_manhattan(pts, width, layer, net_id[nname], nname))
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            if abs(x1 - x2) > 1e-6 and abs(y1 - y2) > 1e-6:
                render_traces.append({"x1": x1, "y1": y1, "x2": x2, "y2": y1, "w": width, "side": "top" if layer == "F.Cu" else "bottom"})
                render_traces.append({"x1": x2, "y1": y1, "x2": x2, "y2": y2, "w": width, "side": "top" if layer == "F.Cu" else "bottom"})
                (gerber_fcu if layer == "F.Cu" else gerber_bcu).append(gerber_draw_line(x1, y1, x2, y1, 11 if width >= 0.4 else 10))
                (gerber_fcu if layer == "F.Cu" else gerber_bcu).append(gerber_draw_line(x2, y1, x2, y2, 11 if width >= 0.4 else 10))
            else:
                render_traces.append({"x1": x1, "y1": y1, "x2": x2, "y2": y2, "w": width, "side": "top" if layer == "F.Cu" else "bottom"})
                (gerber_fcu if layer == "F.Cu" else gerber_bcu).append(gerber_draw_line(x1, y1, x2, y2, 11 if width >= 0.4 else 10))
        if layer == "F.Cu" and nname in ("I2C_SDA", "I2C_SCL", "UART_TX", "UART_RX", "ENC_A", "ENC_B", "ENC_SW"):
            vx, vy = pts[-1]
            pcb.append(via(vx, vy, net_id[nname]))
            holes.append((vx, vy, 1))

    for gx in range(20, int(BOARD_W), 20):
        for gy in range(20, int(BOARD_H), 20):
            pcb.append(via(float(gx), float(gy), net_id["GND"], size=0.6, drill=0.3))
            holes.append((float(gx), float(gy), 1))
            render_pads.append({"x": float(gx), "y": float(gy), "sx": 0.4, "sy": 0.4, "shape": "circle", "side": "both", "hole": 0.3})

    pcb.append(
        f'\t(gr_text "theodorismmmm\\n75% Wireless MX\\nnRF52840 + BQ24075"\n'
        f'\t\t(at 250 118 0)\n'
        f'\t\t(layer "F.SilkS")\n'
        f'\t\t(uuid "{uid()}")\n'
        f'\t\t(effects (font (size 1.5 1.5) (thickness 0.2)) (justify left bottom))\n'
        f'\t)\n'
    )
    pcb.append(
        f'\t(gr_text "BAT 3.7V 2000-4000mAh"\n'
        f'\t\t(at 260 122 0)\n'
        f'\t\t(layer "B.SilkS")\n'
        f'\t\t(uuid "{uid()}")\n'
        f'\t\t(effects (font (size 1.2 1.2) (thickness 0.15)) (justify left bottom) (mirror))\n'
        f'\t)\n'
    )

    pcb.append(")\n")
    write_text(os.path.join(OUT_DIR, "keyboard.kicad_pcb"), "".join(pcb))

    bom = [
        {"Reference": "SW1-SW{}".format(len(keys)), "Quantity": len(keys), "Value": "Kailh MX Hotswap Socket", "Footprint": "Socket_Keyboard_CherryMX", "Manufacturer": "Kailh", "MPN": "PG1511-02", "Approx_USD": "0.35", "Description": "MX hotswap socket Gateron Ink Black V2 compatible"},
        {"Reference": "D1-D{}".format(len(keys)), "Quantity": len(keys), "Value": "1N4148W", "Footprint": "D_SOD-123", "Manufacturer": "Diodes Inc", "MPN": "1N4148W-7-F", "Approx_USD": "0.03", "Description": "Matrix scan diode SOD-123"},
        {"Reference": "U1", "Quantity": 1, "Value": "E73-2G4M08S1C", "Footprint": "Ebyte_E73-2G4M08S1C", "Manufacturer": "Ebyte", "MPN": "E73-2G4M08S1C", "Approx_USD": "6.50", "Description": "nRF52840 BLE module nice!nano compatible footprint"},
        {"Reference": "U2", "Quantity": 1, "Value": "BQ24075", "Footprint": "VQFN-16", "Manufacturer": "Texas Instruments", "MPN": "BQ24075RGTR", "Approx_USD": "1.80", "Description": "USB Li-Ion charger and power-path"},
        {"Reference": "U3", "Quantity": 1, "Value": "DW01A+FS8205A", "Footprint": "SOT-23-6", "Manufacturer": "Fortune / OP", "MPN": "DW01A", "Approx_USD": "0.15", "Description": "LiPo protection IC + dual MOSFET"},
        {"Reference": "J1", "Quantity": 1, "Value": "USB-C 16P", "Footprint": "USB_C_Receptacle_USB2.0", "Manufacturer": "GCT", "MPN": "USB4105-GF-A", "Approx_USD": "0.90", "Description": "USB-C charging and wired data"},
        {"Reference": "J2", "Quantity": 1, "Value": "Magnetic Pogo 6P", "Footprint": "Pogo_6Pin_2.54mm", "Manufacturer": "CUI / Mill-Max style", "MPN": "MP-301206-6P", "Approx_USD": "3.80", "Description": "Spring magnetic pogo VBAT/5V GND SDA/TX SCL/RX DETECT"},
        {"Reference": "BT1", "Quantity": 1, "Value": "JST-PH 2P", "Footprint": "JST_PH_B2B-PH-K", "Manufacturer": "JST", "MPN": "B2B-PH-K-S", "Approx_USD": "0.25", "Description": "LiPo pouch 3.7V 2000-4000mAh connector"},
        {"Reference": "SW_PWR", "Quantity": 1, "Value": "SS12D00", "Footprint": "SW_SPDT_PCM12", "Manufacturer": "Taiwan Alpha", "MPN": "SS12D00G6", "Approx_USD": "0.40", "Description": "Main power switch"},
        {"Reference": "SW_ENC", "Quantity": 1, "Value": "EC11", "Footprint": "EC11E Vertical", "Manufacturer": "ALPS Alpine", "MPN": "EC11E15244G1", "Approx_USD": "1.10", "Description": "Rotary encoder with switch"},
        {"Reference": "DISP1", "Quantity": 1, "Value": "ST7789 1.3in IPS", "Footprint": "PinHeader_1x08", "Manufacturer": "Generic", "MPN": "ST7789-1.3-IPS", "Approx_USD": "4.50", "Description": "1.3 inch color IPS SPI display"},
        {"Reference": "C1-C8", "Quantity": 8, "Value": "100nF 50V", "Footprint": "C_0603", "Manufacturer": "Murata", "MPN": "GRM188R71H104KA93D", "Approx_USD": "0.05", "Description": "Decoupling capacitors"},
        {"Reference": "C9-C10", "Quantity": 2, "Value": "10uF 16V", "Footprint": "C_0805", "Manufacturer": "Samsung", "MPN": "CL21A106KOQNNNE", "Approx_USD": "0.08", "Description": "Bulk / charger input caps"},
        {"Reference": "R1-R6", "Quantity": 6, "Value": "10k 1%", "Footprint": "R_0603", "Manufacturer": "Yageo", "MPN": "RC0603FR-0710KL", "Approx_USD": "0.02", "Description": "Pull-ups and charger programming"},
        {"Reference": "R7", "Quantity": 1, "Value": "5.1k 1%", "Footprint": "R_0603", "Manufacturer": "Yageo", "MPN": "RC0603FR-075K1L", "Approx_USD": "0.02", "Description": "USB-C CC pulldown"},
        {"Reference": "L1", "Quantity": 1, "Value": "Ferrite 600R", "Footprint": "L_0603", "Manufacturer": "Wurth", "MPN": "74279262", "Approx_USD": "0.15", "Description": "USB VBUS ferrite bead"},
        {"Reference": "BT_PACK", "Quantity": 1, "Value": "LiPo 3.7V 3000mAh", "Footprint": "Pouch", "Manufacturer": "Generic", "MPN": "LP503759", "Approx_USD": "8.00", "Description": "Molded LiPo pouch with PCM"},
        {"Reference": "MAG1-MAG8", "Quantity": 8, "Value": "N52 Disc 6x3mm", "Footprint": "MAG_D6_H3", "Manufacturer": "KJ Magnetics", "MPN": "D42-N52", "Approx_USD": "0.45", "Description": "Neodymium magnets keyboard join edge opposite polarity to sidebar"},
        {"Reference": "PIN1-PIN2", "Quantity": 2, "Value": "Align Pin 3x5mm", "Footprint": "PIN_D3_L5", "Manufacturer": "McMaster", "MPN": "91585A109", "Approx_USD": "0.35", "Description": "Hardened steel alignment pins on keyboard join face"},
    ]
    write_bom(os.path.join(OUT_DIR, "bom.csv"), bom)

    write_gerber(os.path.join(OUT_DIR, "gerbers", "keyboard-F_Cu.gbr"), "Copper,L1,Top", "".join(gerber_fcu))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "keyboard-B_Cu.gbr"), "Copper,L2,Bot", "".join(gerber_bcu))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "keyboard-F_Mask.gbr"), "Soldermask,Top", "".join(gerber_fmask))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "keyboard-B_Mask.gbr"), "Soldermask,Bot", "".join(gerber_bmask))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "keyboard-F_SilkS.gbr"), "Legend,Top", "".join(gerber_fsilk))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "keyboard-B_SilkS.gbr"), "Legend,Bot", "".join(gerber_bsilk) + gerber_rect_outline(0, 0, BOARD_W, BOARD_H))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "keyboard-Edge_Cuts.gbr"), "Profile", "".join(gerber_edge))
    write_excellon(os.path.join(OUT_DIR, "gerbers", "keyboard-PTH.drl"), holes)
    write_excellon(os.path.join(OUT_DIR, "gerbers", "keyboard.drl"), holes)

    top_path = os.path.join(OUT_DIR, "renders", "keyboard-top.png")
    bot_path = os.path.join(OUT_DIR, "renders", "keyboard-bottom.png")
    render_board(top_path, BOARD_W, BOARD_H, render_pads, render_traces, silk_texts, (0, 0, BOARD_W, BOARD_H), side="top", scale=5)
    render_board(bot_path, BOARD_W, BOARD_H, render_pads, render_traces, silk_texts + [{"x": 8, "y": 124, "t": "theodorismmmm bottom", "side": "bottom"}], (0, 0, BOARD_W, BOARD_H), side="bottom", scale=5)
    copy_file(top_path, os.path.join(DOCS_DIR, "pcb-keyboard-top.png"))
    copy_file(bot_path, os.path.join(DOCS_DIR, "pcb-keyboard-bottom.png"))

    print(f"Generated keyboard PCB with {len(keys)} keys")
    print(f"Output: {OUT_DIR}")


if __name__ == "__main__":
    generate()
