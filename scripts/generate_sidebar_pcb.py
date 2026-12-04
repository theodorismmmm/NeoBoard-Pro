#!/usr/bin/env python3
import json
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

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LAYOUT = json.load(open(os.path.join(ROOT, "cad", "common", "layout60.json")))
U = 19.05
INSET = 6.2
BOARD_W = round(LAYOUT["sidebar"]["width"] - 2 * INSET, 3)
BOARD_H = round(LAYOUT["sidebar"]["depth"] - 2 * INSET, 3)
PCB_TOP = LAYOUT["sidebar"]["depth"] - INSET
POS = {"mcu": (31.0, 32.0), "reg": (12.0, 32.0), "pogo": (3.0, 58.05), "tft": (31.0, 19.0), "oled": (31.0, 47.0), "flash": (50.0, 32.0)}
OUT_DIR = os.path.join(ROOT, "pcb", "sidebar")
DOCS_DIR = os.path.join(ROOT, "docs", "renders")


def key_layout():
    keys = []
    for i, k in enumerate(LAYOUT["macro_keys"], start=1):
        keys.append(
            {
                "ref": f"SW{i}",
                "dref": f"D{i}",
                "name": k["legend"][0],
                "x": round(k["cx"] - INSET, 4),
                "y": round(PCB_TOP - k["cy"], 4),
                "row": k["matrix"][0],
                "col": k["matrix"][1],
                "idx": i,
            }
        )
    return keys


def build_nets(keys):
    nets = ["ROW0", "ROW1", "ROW2", "COL0", "COL1"]
    for k in keys:
        nets.append(f"SW{k['idx']}_MID")
    nets.extend(
        [
            "GND",
            "3V3",
            "5V",
            "VBUS",
            "I2C_SDA",
            "I2C_SCL",
            "UART_TX",
            "UART_RX",
            "DETECT",
            "VBAT",
            "CHG_STAT",
            "TFT_CS",
            "TFT_DC",
            "TFT_RST",
            "TFT_SCK",
            "TFT_MOSI",
            "TFT_BL",
            "OLED_SDA",
            "OLED_SCL",
            "SWDCLK",
            "SWDIO",
            "RESET",
            "USB_D+",
            "USB_D-",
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

    write_text(os.path.join(OUT_DIR, "sidebar.kicad_pro"), kicad_pro("sidebar", paper="A4"))

    sch = [sch_header("Sidebar Macro Pad Module", paper="A4")]
    for i, k in enumerate(keys):
        x = 30 + (i % 3) * 45
        y = 30 + (i // 3) * 35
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
        ("U1", "RP2040", 180, 40, [
            {"num": "1", "name": "VDD", "etype": "power_in"},
            {"num": "2", "name": "GND", "etype": "power_in"},
            {"num": "3", "name": "USB_D+", "etype": "bidirectional"},
            {"num": "4", "name": "USB_D-", "etype": "bidirectional"},
            {"num": "5", "name": "SDA", "etype": "bidirectional"},
            {"num": "6", "name": "SCL", "etype": "bidirectional"},
            {"num": "7", "name": "TX", "etype": "output"},
            {"num": "8", "name": "RX", "etype": "input"},
        ]),
        ("U2", "AMS1117-3.3", 180, 90, [
            {"num": "1", "name": "GND", "etype": "power_in"},
            {"num": "2", "name": "VOUT", "etype": "power_out"},
            {"num": "3", "name": "VIN", "etype": "power_in"},
        ]),
        ("J1", "Pogo_6Pin_Host", 260, 40, [
            {"num": "1", "name": "5V", "etype": "passive"},
            {"num": "2", "name": "GND", "etype": "passive"},
            {"num": "3", "name": "SDA", "etype": "passive"},
            {"num": "4", "name": "SCL", "etype": "passive"},
            {"num": "5", "name": "TX", "etype": "passive"},
            {"num": "6", "name": "DETECT", "etype": "passive"},
        ]),
        ("TFT1", "ST7789_2p4", 260, 90, [
            {"num": "1", "name": "VCC", "etype": "power_in"},
            {"num": "2", "name": "GND", "etype": "power_in"},
            {"num": "3", "name": "SCK", "etype": "input"},
            {"num": "4", "name": "MOSI", "etype": "input"},
            {"num": "5", "name": "CS", "etype": "input"},
            {"num": "6", "name": "DC", "etype": "input"},
            {"num": "7", "name": "RST", "etype": "input"},
            {"num": "8", "name": "BL", "etype": "input"},
        ]),
        ("OLED1", "SSD1305_2p23", 320, 40, [
            {"num": "1", "name": "GND", "etype": "power_in"},
            {"num": "2", "name": "VCC", "etype": "power_in"},
            {"num": "3", "name": "SCL", "etype": "input"},
            {"num": "4", "name": "SDA", "etype": "bidirectional"},
        ]),
    ]
    for ref, value, x, y, pins in blocks:
        sch.append(sch_symbol_box(ref, value, x, y, pins, "Device:R"))
    sch.append(sch_label("3V3", 165, 35))
    sch.append(sch_label("GND", 165, 37.5))
    sch.append(sch_junction(165, 35))
    sch.append(
        f'\t(text "Sidebar macro pad\\n6x MX + 2.4in TFT + 2.23 OLED\\nAuthor: theodorismmmm"\n'
        f'\t\t(exclude_from_sim no) (at 40 130 0)\n'
        f'\t\t(effects (font (size 2 2) (thickness 0.3)) (justify left bottom))\n'
        f'\t\t(uuid "{uid()}"))\n'
    )
    sch.append(")\n")
    write_text(os.path.join(OUT_DIR, "sidebar.kicad_sch"), "".join(sch))

    pcb = [pcb_header("Sidebar Macro Pad Module")]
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
    pcb.append(outline_rect(0, 0, BOARD_W, BOARD_H, radius=2.0))

    render_pads = []
    render_traces = []
    silk_texts = [{"x": 6, "y": 6, "t": "theodorismmmm SIDEBAR", "side": "top"}]
    holes = []
    gerber_fcu = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]
    gerber_bcu = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]
    gerber_fmask = []
    gerber_bmask = []
    gerber_fsilk = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]
    gerber_bsilk = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]
    gerber_edge = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]

    col_bus_y = {0: BOARD_H - 10.0, 1: BOARD_H - 12.0}
    row_bus_x = {0: 5.0, 1: 6.5, 2: 8.0}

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
        dy = k["y"]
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

    for c in range(2):
        ys = col_bus_y[c]
        pcb.append(segment(12, ys, 55, ys, 0.3, "B.Cu", net_id[f"COL{c}"], f"COL{c}"))
        render_traces.append({"x1": 12, "y1": ys, "x2": 55, "y2": ys, "w": 0.35, "side": "bottom"})
        gerber_bcu.append(gerber_draw_line(12, ys, 55, ys, 10))
    for r in range(3):
        xs = row_bus_x[r]
        pcb.append(segment(xs, 15, xs, 80, 0.3, "F.Cu", net_id[f"ROW{r}"], f"ROW{r}"))
        render_traces.append({"x1": xs, "y1": 15, "x2": xs, "y2": 80, "w": 0.35, "side": "top"})
        gerber_fcu.append(gerber_draw_line(xs, 15, xs, 80, 10))

    mcu_x, mcu_y = POS["mcu"]
    mcu_map = [
        ("1", -4.5, -4.0, "3V3"),
        ("2", -4.5, -2.0, "GND"),
        ("3", -4.5, 0.0, "USB_D+"),
        ("4", -4.5, 2.0, "USB_D-"),
        ("5", -4.5, 4.0, "I2C_SDA"),
        ("6", 4.5, -4.0, "I2C_SCL"),
        ("7", 4.5, -2.0, "UART_TX"),
        ("8", 4.5, 0.0, "UART_RX"),
        ("9", 4.5, 2.0, "TFT_CS"),
        ("10", 4.5, 4.0, "TFT_DC"),
        ("11", -2.0, 5.5, "TFT_RST"),
        ("12", 0.0, 5.5, "TFT_SCK"),
        ("13", 2.0, 5.5, "TFT_MOSI"),
        ("14", -2.0, -5.5, "TFT_BL"),
        ("15", 0.0, -5.5, "OLED_SDA"),
        ("16", 2.0, -5.5, "OLED_SCL"),
        ("17", -3.0, 5.5, "ROW0"),
        ("18", 3.0, 5.5, "ROW1"),
        ("19", -3.0, -5.5, "ROW2"),
        ("20", 3.0, -5.5, "COL0"),
        ("21", -1.0, 5.5, "COL1"),
        ("22", 1.0, -5.5, "RESET"),
    ]
    mcu_pads = []
    for num, px, py, nname in mcu_map:
        mcu_pads.append(
            {
                "num": num,
                "x": px,
                "y": py,
                "sx": 0.9,
                "sy": 0.55,
                "net_id": net_id[nname],
                "net_name": nname,
            }
        )
        render_pads.append({"x": mcu_x + px, "y": mcu_y + py, "sx": 0.45, "sy": 0.28, "side": "top"})
        gerber_fcu.append(gerber_flash(mcu_x + px, mcu_y + py, 14))
        gerber_fmask.append(gerber_flash(mcu_x + px, mcu_y + py, 14))
    pcb.append(
        generic_smd_ic(
            "U1",
            "RP2040",
            "Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm",
            mcu_x,
            mcu_y,
            mcu_pads,
            silk_w=8,
            silk_h=8,
        )
    )
    silk_texts.append({"x": mcu_x - 4, "y": mcu_y - 7, "t": "U1 RP2040", "side": "top"})

    reg_x, reg_y = POS["reg"]
    reg_pads = [
        {"num": "1", "x": -2.0, "y": 0.0, "sx": 1.0, "sy": 1.5, "net_id": net_id["GND"], "net_name": "GND"},
        {"num": "2", "x": 0.0, "y": 0.0, "sx": 1.0, "sy": 1.5, "net_id": net_id["3V3"], "net_name": "3V3"},
        {"num": "3", "x": 2.0, "y": 0.0, "sx": 1.0, "sy": 1.5, "net_id": net_id["5V"], "net_name": "5V"},
    ]
    for p in reg_pads:
        render_pads.append({"x": reg_x + p["x"], "y": reg_y + p["y"], "sx": 0.5, "sy": 0.75, "side": "top"})
        gerber_fcu.append(gerber_flash(reg_x + p["x"], reg_y + p["y"], 14))
    pcb.append(
        generic_smd_ic(
            "U2",
            "AMS1117-3.3",
            "Package_TO_SOT_SMD:SOT-223-3_TabPin2",
            reg_x,
            reg_y,
            reg_pads,
            silk_w=7,
            silk_h=6,
        )
    )

    pogo_x, pogo_y = POS["pogo"]
    pogo_map = [
        ("1", 0.0, -7.5, "5V"),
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
            "J1",
            "Pogo_6P_Magnetic",
            "Connector:Pogo_6Pin_2.54mm",
            pogo_x,
            pogo_y,
            pogo_pads,
            silk_w=6,
            silk_h=18,
        )
    )
    silk_texts.append({"x": pogo_x + 3, "y": pogo_y - 12, "t": "TO MAIN", "side": "top"})

    tft_x, tft_y = POS["tft"]
    tft_map = [
        ("1", -8.0, 0.0, "3V3"),
        ("2", -6.0, 0.0, "GND"),
        ("3", -4.0, 0.0, "TFT_SCK"),
        ("4", -2.0, 0.0, "TFT_MOSI"),
        ("5", 0.0, 0.0, "TFT_CS"),
        ("6", 2.0, 0.0, "TFT_DC"),
        ("7", 4.0, 0.0, "TFT_RST"),
        ("8", 6.0, 0.0, "TFT_BL"),
    ]
    tft_pads = []
    for num, px, py, nname in tft_map:
        tft_pads.append(
            {
                "num": num,
                "x": px,
                "y": py,
                "sx": 1.0,
                "sy": 1.6,
                "net_id": net_id[nname],
                "net_name": nname,
            }
        )
        render_pads.append({"x": tft_x + px, "y": tft_y + py, "sx": 0.5, "sy": 0.8, "side": "top"})
        gerber_fcu.append(gerber_flash(tft_x + px, tft_y + py, 14))
    pcb.append(
        generic_smd_ic(
            "TFT1",
            "ST7789_2p4_IPS",
            "Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical",
            tft_x,
            tft_y,
            tft_pads,
            silk_w=42,
            silk_h=10,
        )
    )
    silk_texts.append({"x": tft_x - 14, "y": tft_y - 8, "t": "2.4in ST7789", "side": "top"})
    render_pads.append({"x": tft_x, "y": tft_y - 18, "sx": 20, "sy": 14, "shape": "rect", "side": "top", "mask": False})

    oled_x, oled_y = POS["oled"]
    oled_map = [
        ("1", -3.0, 0.0, "GND"),
        ("2", -1.0, 0.0, "3V3"),
        ("3", 1.0, 0.0, "OLED_SCL"),
        ("4", 3.0, 0.0, "OLED_SDA"),
    ]
    oled_pads = []
    for num, px, py, nname in oled_map:
        oled_pads.append(
            {
                "num": num,
                "x": px,
                "y": py,
                "sx": 1.2,
                "sy": 1.6,
                "net_id": net_id[nname],
                "net_name": nname,
            }
        )
        render_pads.append({"x": oled_x + px, "y": oled_y + py, "sx": 0.6, "sy": 0.8, "side": "top"})
        gerber_fcu.append(gerber_flash(oled_x + px, oled_y + py, 14))
    pcb.append(
        generic_smd_ic(
            "OLED1",
            "SSD1305_2p23",
            "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
            oled_x,
            oled_y,
            oled_pads,
            silk_w=24,
            silk_h=10,
        )
    )
    silk_texts.append({"x": oled_x - 10, "y": oled_y - 7, "t": "2.23 OLED", "side": "top"})
    render_pads.append({"x": oled_x, "y": oled_y - 5, "sx": 12, "sy": 6, "shape": "rect", "side": "top", "mask": False})

    flash_x, flash_y = POS["flash"]
    flash_pads = [
        {"num": "1", "x": -1.5, "y": -2.0, "sx": 0.6, "sy": 1.0, "net_id": net_id["3V3"], "net_name": "3V3"},
        {"num": "2", "x": -0.5, "y": -2.0, "sx": 0.6, "sy": 1.0, "net_id": net_id["GND"], "net_name": "GND"},
        {"num": "3", "x": 0.5, "y": -2.0, "sx": 0.6, "sy": 1.0, "net_id": net_id["SWDCLK"], "net_name": "SWDCLK"},
        {"num": "4", "x": 1.5, "y": -2.0, "sx": 0.6, "sy": 1.0, "net_id": net_id["SWDIO"], "net_name": "SWDIO"},
        {"num": "5", "x": -1.5, "y": 2.0, "sx": 0.6, "sy": 1.0, "net_id": net_id["GND"], "net_name": "GND"},
        {"num": "6", "x": -0.5, "y": 2.0, "sx": 0.6, "sy": 1.0, "net_id": net_id["3V3"], "net_name": "3V3"},
        {"num": "7", "x": 0.5, "y": 2.0, "sx": 0.6, "sy": 1.0, "net_id": net_id["RESET"], "net_name": "RESET"},
        {"num": "8", "x": 1.5, "y": 2.0, "sx": 0.6, "sy": 1.0, "net_id": net_id["GND"], "net_name": "GND"},
    ]
    for p in flash_pads:
        render_pads.append({"x": flash_x + p["x"], "y": flash_y + p["y"], "sx": 0.3, "sy": 0.5, "side": "top"})
        gerber_fcu.append(gerber_flash(flash_x + p["x"], flash_y + p["y"], 14))
    pcb.append(
        generic_smd_ic(
            "U3",
            "W25Q16JV",
            "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
            flash_x,
            flash_y,
            flash_pads,
            silk_w=5,
            silk_h=4,
        )
    )

    routes = [
        ([(pogo_x, pogo_y - 7.5), (reg_x + 2.0, pogo_y - 7.5), (reg_x + 2.0, reg_y)], "5V", 0.5, "F.Cu"),
        ([(reg_x, reg_y), (mcu_x - 4.5, reg_y), (mcu_x - 4.5, mcu_y - 4.0)], "3V3", 0.5, "F.Cu"),
        ([(pogo_x, pogo_y - 4.5), (15.0, pogo_y - 4.5), (15.0, 125.0), (70.0, 125.0)], "GND", 0.5, "B.Cu"),
        ([(pogo_x, pogo_y - 1.5), (mcu_x - 10.0, pogo_y - 1.5), (mcu_x - 10.0, mcu_y + 4.0), (mcu_x - 4.5, mcu_y + 4.0)], "I2C_SDA", 0.25, "F.Cu"),
        ([(pogo_x, pogo_y + 1.5), (mcu_x - 12.0, pogo_y + 1.5), (mcu_x - 12.0, mcu_y - 4.0), (mcu_x + 4.5, mcu_y - 4.0)], "I2C_SCL", 0.25, "F.Cu"),
        ([(pogo_x, pogo_y + 4.5), (mcu_x - 8.0, pogo_y + 4.5), (mcu_x - 8.0, mcu_y - 2.0), (mcu_x + 4.5, mcu_y - 2.0)], "UART_TX", 0.25, "F.Cu"),
        ([(pogo_x, pogo_y + 7.5), (mcu_x - 6.0, pogo_y + 7.5), (mcu_x - 6.0, mcu_y + 0.0), (mcu_x + 4.5, mcu_y + 0.0)], "UART_RX", 0.25, "F.Cu"),
        ([(mcu_x + 4.5, mcu_y + 2.0), (tft_x + 0.0, mcu_y + 2.0), (tft_x + 0.0, tft_y)], "TFT_CS", 0.25, "F.Cu"),
        ([(mcu_x + 4.5, mcu_y + 4.0), (tft_x + 2.0, mcu_y + 4.0), (tft_x + 2.0, tft_y)], "TFT_DC", 0.25, "F.Cu"),
        ([(mcu_x - 2.0, mcu_y + 5.5), (tft_x + 4.0, mcu_y + 5.5), (tft_x + 4.0, tft_y)], "TFT_RST", 0.25, "F.Cu"),
        ([(mcu_x + 0.0, mcu_y + 5.5), (tft_x - 4.0, mcu_y + 5.5), (tft_x - 4.0, tft_y)], "TFT_SCK", 0.25, "F.Cu"),
        ([(mcu_x + 2.0, mcu_y + 5.5), (tft_x - 2.0, mcu_y + 5.5), (tft_x - 2.0, tft_y)], "TFT_MOSI", 0.25, "F.Cu"),
        ([(mcu_x - 2.0, mcu_y - 5.5), (tft_x + 6.0, mcu_y - 5.5), (tft_x + 6.0, tft_y)], "TFT_BL", 0.25, "F.Cu"),
        ([(mcu_x + 0.0, mcu_y - 5.5), (oled_x + 3.0, mcu_y - 5.5), (oled_x + 3.0, oled_y)], "OLED_SDA", 0.25, "F.Cu"),
        ([(mcu_x + 2.0, mcu_y - 5.5), (oled_x + 1.0, mcu_y - 5.5), (oled_x + 1.0, oled_y)], "OLED_SCL", 0.25, "F.Cu"),
        ([(mcu_x - 3.0, mcu_y + 5.5), (row_bus_x[0], mcu_y + 5.5), (row_bus_x[0], 80)], "ROW0", 0.25, "F.Cu"),
        ([(mcu_x + 3.0, mcu_y + 5.5), (row_bus_x[1], mcu_y + 5.5), (row_bus_x[1], 80)], "ROW1", 0.25, "F.Cu"),
        ([(mcu_x - 3.0, mcu_y - 5.5), (row_bus_x[2], mcu_y - 5.5), (row_bus_x[2], 80)], "ROW2", 0.25, "F.Cu"),
        ([(mcu_x + 3.0, mcu_y - 5.5), (55.0, mcu_y - 5.5), (55.0, col_bus_y[0])], "COL0", 0.25, "B.Cu"),
        ([(mcu_x - 1.0, mcu_y + 5.5), (50.0, mcu_y + 5.5), (50.0, col_bus_y[1])], "COL1", 0.25, "B.Cu"),
        ([(mcu_x - 4.5, mcu_y - 2.0), (70.0, mcu_y - 2.0), (70.0, 125.0)], "GND", 0.5, "B.Cu"),
        ([(tft_x - 8.0, tft_y), (tft_x - 8.0, reg_y), (reg_x, reg_y)], "3V3", 0.4, "F.Cu"),
        ([(oled_x - 1.0, oled_y), (oled_x - 1.0, reg_y + 3.0), (reg_x, reg_y + 3.0), (reg_x, reg_y)], "3V3", 0.35, "F.Cu"),
    ]
    for pts, nname, width, layer in routes:
        pcb.append(route_manhattan(pts, width, layer, net_id[nname], nname))
        side = "top" if layer == "F.Cu" else "bottom"
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            if abs(x1 - x2) > 1e-6 and abs(y1 - y2) > 1e-6:
                render_traces.append({"x1": x1, "y1": y1, "x2": x2, "y2": y1, "w": width, "side": side})
                render_traces.append({"x1": x2, "y1": y1, "x2": x2, "y2": y2, "w": width, "side": side})
                g = gerber_fcu if layer == "F.Cu" else gerber_bcu
                ap = 11 if width >= 0.4 else 10
                g.append(gerber_draw_line(x1, y1, x2, y1, ap))
                g.append(gerber_draw_line(x2, y1, x2, y2, ap))
            else:
                render_traces.append({"x1": x1, "y1": y1, "x2": x2, "y2": y2, "w": width, "side": side})
                g = gerber_fcu if layer == "F.Cu" else gerber_bcu
                g.append(gerber_draw_line(x1, y1, x2, y2, 11 if width >= 0.4 else 10))
        if layer == "B.Cu":
            pcb.append(via(pts[0][0], pts[0][1], net_id[nname]))
            holes.append((pts[0][0], pts[0][1], 1))

    keep = [(k["x"] - 9.8, k["y"] - 9.0, k["x"] + 10.2, k["y"] + 9.0) for k in keys]
    for gx in range(12, int(BOARD_W), 14):
        for gy in range(12, int(BOARD_H), 14):
            if any(x0 <= gx <= x1 and y0 <= gy <= y1 for x0, y0, x1, y1 in keep):
                continue
            pcb.append(via(float(gx), float(gy), net_id["GND"]))
            holes.append((float(gx), float(gy), 1))
            render_pads.append({"x": float(gx), "y": float(gy), "sx": 0.4, "sy": 0.4, "shape": "circle", "side": "both", "hole": 0.3})

    pcb.append(
        f'\t(gr_text "theodorismmmm\\nSidebar Macropad\\nRP2040 + ST7789 + SSD1305"\n'
        f'\t\t(at 12 62 0)\n'
        f'\t\t(layer "F.SilkS")\n'
        f'\t\t(uuid "{uid()}")\n'
        f'\t\t(effects (font (size 1.2 1.2) (thickness 0.18)) (justify left bottom))\n'
        f'\t)\n'
    )
    pcb.append(
        f'\t(gr_text "POGO MATCH MAIN KB"\n'
        f'\t\t(at 12 110 0)\n'
        f'\t\t(layer "B.SilkS")\n'
        f'\t\t(uuid "{uid()}")\n'
        f'\t\t(effects (font (size 1.0 1.0) (thickness 0.15)) (justify left bottom) (mirror))\n'
        f'\t)\n'
    )
    pcb.append(")\n")
    write_text(os.path.join(OUT_DIR, "sidebar.kicad_pcb"), "".join(pcb))

    bom = [
        {"Reference": "SW1-SW6", "Quantity": 6, "Value": "Kailh MX Hotswap Socket", "Footprint": "Socket_Keyboard_CherryMX", "Manufacturer": "Kailh", "MPN": "PG1511-02", "Approx_USD": "0.35", "Description": "MX hotswap socket"},
        {"Reference": "D1-D6", "Quantity": 6, "Value": "1N4148W", "Footprint": "D_SOD-123", "Manufacturer": "Diodes Inc", "MPN": "1N4148W-7-F", "Approx_USD": "0.03", "Description": "Matrix diode"},
        {"Reference": "U1", "Quantity": 1, "Value": "E73-2G4M08S1C", "Footprint": "Ebyte_E73-2G4M08S1C", "Manufacturer": "Ebyte", "MPN": "E73-2G4M08S1C", "Approx_USD": "6.50", "Description": "nRF52840 BLE MCU attached and standalone"},
        {"Reference": "U2", "Quantity": 1, "Value": "BQ24075", "Footprint": "VQFN-16", "Manufacturer": "Texas Instruments", "MPN": "BQ24075RGTR", "Approx_USD": "1.80", "Description": "Sidebar LiPo charger power-path"},
        {"Reference": "U3", "Quantity": 1, "Value": "DW01A+FS8205A", "Footprint": "SOT-23-6", "Manufacturer": "Fortune", "MPN": "DW01A", "Approx_USD": "0.15", "Description": "Sidebar battery protection"},
        {"Reference": "J1", "Quantity": 1, "Value": "Magnetic Pogo 6P", "Footprint": "Pogo_6Pin_2.54mm", "Manufacturer": "CUI / Mill-Max style", "MPN": "MP-301206-6P", "Approx_USD": "3.80", "Description": "Mating magnetic pogo VBAT/5V GND SDA/TX SCL/RX DETECT"},
        {"Reference": "J2", "Quantity": 1, "Value": "USB-C 16P", "Footprint": "USB_C_Receptacle_USB2.0", "Manufacturer": "GCT", "MPN": "USB4105-GF-A", "Approx_USD": "0.90", "Description": "Sidebar USB-C charge and flash"},
        {"Reference": "BT1", "Quantity": 1, "Value": "JST-PH 2P", "Footprint": "JST_PH_B2B-PH-K", "Manufacturer": "JST", "MPN": "B2B-PH-K-S", "Approx_USD": "0.25", "Description": "Sidebar LiPo connector"},
        {"Reference": "BT_PACK", "Quantity": 1, "Value": "LiPo 3.7V 800mAh", "Footprint": "Pouch", "Manufacturer": "Generic", "MPN": "LP502535", "Approx_USD": "4.50", "Description": "Small molded LiPo for detached sidebar runtime"},
        {"Reference": "SW_PWR", "Quantity": 1, "Value": "SS12D00", "Footprint": "SW_SPDT_PCM12", "Manufacturer": "Taiwan Alpha", "MPN": "SS12D00G6", "Approx_USD": "0.40", "Description": "Sidebar power switch"},
        {"Reference": "TFT1", "Quantity": 1, "Value": "ST7789 2.4in IPS", "Footprint": "Display_2p4", "Manufacturer": "Generic", "MPN": "ST7789-2.4-IPS", "Approx_USD": "7.50", "Description": "Color TFT"},
        {"Reference": "OLED1", "Quantity": 1, "Value": "SSD1305 2.23in 128x32", "Footprint": "OLED_2p23_FPC", "Manufacturer": "Waveshare", "MPN": "2.23inch-OLED-Module", "Approx_USD": "9.50", "Description": "Status OLED bar"},
        {"Reference": "MAG1-MAG8", "Quantity": 8, "Value": "N52 Disc 6x3mm", "Footprint": "MAG_D6_H3", "Manufacturer": "KJ Magnetics", "MPN": "D42-N52", "Approx_USD": "0.45", "Description": "Neodymium magnets opposite polarity to keyboard"},
        {"Reference": "R_DET", "Quantity": 1, "Value": "10k 1%", "Footprint": "R_0603", "Manufacturer": "Yageo", "MPN": "RC0603FR-0710KL", "Approx_USD": "0.02", "Description": "DETECT pull-up for hot-plug attach sense"},
        {"Reference": "C1-C12", "Quantity": 12, "Value": "100nF 50V", "Footprint": "C_0603", "Manufacturer": "Murata", "MPN": "GRM188R71H104KA93D", "Approx_USD": "0.05", "Description": "Decoupling"},
        {"Reference": "C13-C14", "Quantity": 2, "Value": "10uF 16V", "Footprint": "C_0805", "Manufacturer": "Samsung", "MPN": "CL21A106KOQNNNE", "Approx_USD": "0.08", "Description": "Bulk caps"},
        {"Reference": "R1-R6", "Quantity": 6, "Value": "10k 1%", "Footprint": "R_0603", "Manufacturer": "Yageo", "MPN": "RC0603FR-0710KL", "Approx_USD": "0.02", "Description": "Pull-ups"},
        {"Reference": "R7-R8", "Quantity": 2, "Value": "5.1k 1%", "Footprint": "R_0603", "Manufacturer": "Yageo", "MPN": "RC0603FR-075K1L", "Approx_USD": "0.02", "Description": "USB-C CC"},
    ]
    write_bom(os.path.join(OUT_DIR, "bom.csv"), bom)

    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-F_Cu.gbr"), "Copper,L1,Top", "".join(gerber_fcu))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-B_Cu.gbr"), "Copper,L2,Bot", "".join(gerber_bcu))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-F_Mask.gbr"), "Soldermask,Top", "".join(gerber_fmask))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-B_Mask.gbr"), "Soldermask,Bot", "".join(gerber_bmask))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-F_SilkS.gbr"), "Legend,Top", "".join(gerber_fsilk))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-B_SilkS.gbr"), "Legend,Bot", "".join(gerber_bsilk))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-Edge_Cuts.gbr"), "Profile", "".join(gerber_edge))
    write_excellon(os.path.join(OUT_DIR, "gerbers", "sidebar-PTH.drl"), holes)
    write_excellon(os.path.join(OUT_DIR, "gerbers", "sidebar.drl"), holes)

    top_path = os.path.join(OUT_DIR, "renders", "sidebar-top.png")
    bot_path = os.path.join(OUT_DIR, "renders", "sidebar-bottom.png")
    render_board(top_path, BOARD_W, BOARD_H, render_pads, render_traces, silk_texts, (0, 0, BOARD_W, BOARD_H), side="top", scale=10)
    render_board(
        bot_path,
        BOARD_W,
        BOARD_H,
        render_pads,
        render_traces,
        silk_texts + [{"x": 6, "y": 124, "t": "theodorismmmm bottom", "side": "bottom"}],
        (0, 0, BOARD_W, BOARD_H),
        side="bottom",
        scale=10,
    )
    copy_file(top_path, os.path.join(DOCS_DIR, "pcb-sidebar-top.png"))
    copy_file(bot_path, os.path.join(DOCS_DIR, "pcb-sidebar-bottom.png"))

    print(f"Generated sidebar PCB with {len(keys)} keys")
    print(f"Output: {OUT_DIR}")


if __name__ == "__main__":
    generate()
