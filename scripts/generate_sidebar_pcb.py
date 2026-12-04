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
BOARD_W = 80.0
BOARD_H = 130.0
OUT_DIR = "/workspace/pcb/sidebar"
DOCS_DIR = "/workspace/docs/renders"


def key_layout():
    keys = []
    idx = 1
    for r in range(3):
        for c in range(2):
            keys.append(
                {
                    "ref": f"SW{idx}",
                    "name": f"M{idx}",
                    "row": r,
                    "col": c,
                    "x": 22.0 + c * U,
                    "y": 78.0 + r * U,
                }
            )
            idx += 1
    return keys


def build_nets(keys):
    nets = ["GND", "3V3", "5V", "USB_D+", "USB_D-", "I2C_SDA", "I2C_SCL", "UART_TX", "UART_RX"]
    for r in sorted({k["row"] for k in keys}):
        nets.append(f"ROW{r}")
    for c in sorted({k["col"] for k in keys}):
        nets.append(f"COL{c}")
    nets.extend(
        [
            "TFT_CS",
            "TFT_DC",
            "TFT_RST",
            "TFT_SCK",
            "TFT_MOSI",
            "TFT_BL",
            "OLED_SDA",
            "OLED_SCL",
            "SWD_CLK",
            "SWD_DIO",
            "RESET",
        ]
    )
    return nets


def pad_list(net_id, mapping, sx=1.0, sy=1.0):
    pads = []
    for num, px, py, nname in mapping:
        pads.append(
            {
                "num": str(num),
                "x": px,
                "y": py,
                "sx": sx,
                "sy": sy,
                "net_id": net_id[nname],
                "net_name": nname,
            }
        )
    return pads


def generate():
    ensure_dir(OUT_DIR)
    ensure_dir(os.path.join(OUT_DIR, "gerbers"))
    ensure_dir(os.path.join(OUT_DIR, "renders"))
    ensure_dir(DOCS_DIR)

    keys = key_layout()
    nets = build_nets(keys)
    net_id = {name: i + 1 for i, name in enumerate(nets)}

    write_text(os.path.join(OUT_DIR, "sidebar.kicad_pro"), kicad_pro("sidebar", paper="A4"))

    sch = [sch_header("Sidebar Macro Pad PCB")]
    sch.append("\t(lib_symbols)\n")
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
        (
            "U1",
            "RP2040",
            180,
            40,
            [
                {"num": "1", "name": "VDD", "etype": "power_in"},
                {"num": "2", "name": "GND", "etype": "power_in"},
                {"num": "3", "name": "USB_D+", "etype": "bidirectional"},
                {"num": "4", "name": "USB_D-", "etype": "bidirectional"},
                {"num": "5", "name": "SDA", "etype": "bidirectional"},
                {"num": "6", "name": "SCL", "etype": "bidirectional"},
                {"num": "7", "name": "TX", "etype": "output"},
                {"num": "8", "name": "RX", "etype": "input"},
            ],
        ),
        (
            "J1",
            "Pogo_6Pin_Host",
            260,
            40,
            [
                {"num": "1", "name": "SIDE_5V", "etype": "passive"},
                {"num": "2", "name": "GND", "etype": "passive"},
                {"num": "3", "name": "SDA", "etype": "passive"},
                {"num": "4", "name": "SCL", "etype": "passive"},
                {"num": "5", "name": "TX", "etype": "passive"},
                {"num": "6", "name": "RX", "etype": "passive"},
            ],
        ),
        (
            "DISP1",
            "ST7789_2p4",
            260,
            95,
            [
                {"num": "1", "name": "VCC", "etype": "power_in"},
                {"num": "2", "name": "GND", "etype": "power_in"},
                {"num": "3", "name": "SCL", "etype": "input"},
                {"num": "4", "name": "SDA", "etype": "bidirectional"},
                {"num": "5", "name": "RES", "etype": "input"},
                {"num": "6", "name": "DC", "etype": "input"},
                {"num": "7", "name": "CS", "etype": "input"},
                {"num": "8", "name": "BL", "etype": "input"},
            ],
        ),
        (
            "OLED1",
            "SSD1306_0p96",
            180,
            95,
            [
                {"num": "1", "name": "VCC", "etype": "power_in"},
                {"num": "2", "name": "GND", "etype": "power_in"},
                {"num": "3", "name": "SCL", "etype": "input"},
                {"num": "4", "name": "SDA", "etype": "bidirectional"},
            ],
        ),
    ]
    for ref, value, x, y, pins in blocks:
        sch.append(sch_symbol_box(ref, value, x, y, pins, "Device:R"))
    sch.append(sch_label("3V3", 165, 35))
    sch.append(sch_label("GND", 165, 37.5))
    sch.append(sch_junction(165, 35))
    sch.append(
        f'\t(text "Sidebar macro pad\\nAuthor: theodorismmmm\\n6 MX keys + ST7789 + SSD1306 + RP2040"\n'
        f'\t\t(exclude_from_sim no) (at 40 140 0)\n'
        f'\t\t(effects (font (size 2 2) (thickness 0.3)) (justify left bottom))\n'
        f'\t\t(uuid "{uid()}"))\n'
    )
    sch.append(")\n")
    write_text(os.path.join(OUT_DIR, "sidebar.kicad_sch"), "".join(sch))

    pcb = [pcb_header("Sidebar Macro Pad PCB")]
    pcb.append(net_block(nets))
    pcb.append("\t(setup\n\t\t(pad_to_mask_clearance 0.05)\n\t)\n")
    pcb.append(outline_rect(0, 0, BOARD_W, BOARD_H, radius=2.5))

    render_pads = []
    render_traces = []
    silk_texts = [{"x": 8, "y": 6, "t": "theodorismmmm sidebar", "side": "top"}]
    holes = []
    gerber_fcu = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]
    gerber_bcu = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]
    gerber_fmask = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]
    gerber_bmask = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]
    gerber_fsilk = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]
    gerber_bsilk = []
    gerber_edge = [gerber_rect_outline(0, 0, BOARD_W, BOARD_H)]

    for k in keys:
        col_n = f"COL{k['col']}"
        row_n = f"ROW{k['row']}"
        pcb.append(
            mx_hotswap_footprint(
                k["ref"],
                k["x"],
                k["y"],
                net_id[col_n],
                col_n,
                net_id[row_n],
                row_n,
            )
        )
        dref = k["ref"].replace("SW", "D")
        dx, dy = k["x"] + 9.0, k["y"]
        pcb.append(
            diode_footprint(
                dref,
                dx,
                dy,
                net_id[row_n],
                row_n,
                net_id[col_n],
                col_n,
                rot=90,
            )
        )
        pcb.append(
            route_manhattan(
                [(k["x"] + 5.0, k["y"] - 5.08), (dx, dy)],
                0.25,
                "B.Cu",
                net_id[col_n],
                col_n,
            )
        )
        render_pads.append({"x": k["x"], "y": k["y"], "sx": 14, "sy": 14, "shape": "rect", "side": "both", "kind": "switch", "hole": 4})
        render_pads.append({"x": dx, "y": dy, "sx": 2.5, "sy": 1.4, "shape": "rect", "side": "top"})
        render_traces.append({"x1": k["x"] + 5.0, "y1": k["y"] - 5.08, "x2": dx, "y2": dy, "w": 0.25, "side": "bottom"})
        gerber_bcu.append(gerber_flash(k["x"] - 6.35, k["y"] - 2.54, 13))
        gerber_bcu.append(gerber_flash(k["x"] + 5.0, k["y"] - 5.08, 13))
        gerber_bmask.append(gerber_flash(k["x"] - 6.35, k["y"] - 2.54, 13))
        gerber_bmask.append(gerber_flash(k["x"] + 5.0, k["y"] - 5.08, 13))
        gerber_fsilk.append(gerber_draw_line(k["x"] - 7, k["y"] - 7, k["x"] + 7, k["y"] - 7))
        gerber_fsilk.append(gerber_draw_line(k["x"] + 7, k["y"] - 7, k["x"] + 7, k["y"] + 7))
        gerber_fsilk.append(gerber_draw_line(k["x"] + 7, k["y"] + 7, k["x"] - 7, k["y"] + 7))
        gerber_fsilk.append(gerber_draw_line(k["x"] - 7, k["y"] + 7, k["x"] - 7, k["y"] - 7))
        silk_texts.append({"x": k["x"] - 3, "y": k["y"] - 8.5, "t": k["ref"], "side": "top"})
        holes.append((k["x"], k["y"], 0))
        holes.append((k["x"] - 3.81, k["y"] + 2.54, 0))
        holes.append((k["x"] + 2.54, k["y"] + 5.08, 0))

    for c in range(2):
        ys = 70.0 + c * 2.0
        pcb.append(segment(10, ys, 70, ys, 0.3, "B.Cu", net_id[f"COL{c}"], f"COL{c}"))
        render_traces.append({"x1": 10, "y1": ys, "x2": 70, "y2": ys, "w": 0.3, "side": "bottom"})
        gerber_bcu.append(gerber_draw_line(10, ys, 70, ys, 10))
    for r in range(3):
        xs = 12.0 + r * 2.0
        pcb.append(segment(xs, 70, xs, 120, 0.3, "F.Cu", net_id[f"ROW{r}"], f"ROW{r}"))
        render_traces.append({"x1": xs, "y1": 70, "x2": xs, "y2": 120, "w": 0.3, "side": "top"})
        gerber_fcu.append(gerber_draw_line(xs, 70, xs, 120, 10))

    mcu_x, mcu_y = 58.0, 28.0
    mcu_map = [
        ("1", -5.0, -4.0, "3V3"),
        ("2", -5.0, -2.0, "GND"),
        ("3", -5.0, 0.0, "USB_D+"),
        ("4", -5.0, 2.0, "USB_D-"),
        ("5", -5.0, 4.0, "I2C_SDA"),
        ("6", 5.0, -4.0, "I2C_SCL"),
        ("7", 5.0, -2.0, "UART_TX"),
        ("8", 5.0, 0.0, "UART_RX"),
        ("9", 5.0, 2.0, "TFT_CS"),
        ("10", 5.0, 4.0, "TFT_DC"),
        ("11", -2.5, 5.5, "TFT_RST"),
        ("12", 0.0, 5.5, "TFT_SCK"),
        ("13", 2.5, 5.5, "TFT_MOSI"),
        ("14", -2.5, -5.5, "TFT_BL"),
        ("15", 0.0, -5.5, "OLED_SDA"),
        ("16", 2.5, -5.5, "OLED_SCL"),
        ("17", -3.5, 5.5, "ROW0"),
        ("18", 3.5, 5.5, "COL0"),
        ("19", -3.5, -5.5, "RESET"),
        ("20", 3.5, -5.5, "SWD_DIO"),
    ]
    mcu_pads = pad_list(net_id, mcu_map, sx=0.9, sy=0.9)
    for p in mcu_pads:
        render_pads.append({"x": mcu_x + p["x"], "y": mcu_y + p["y"], "sx": 0.6, "sy": 0.6, "side": "top"})
        gerber_fcu.append(gerber_flash(mcu_x + p["x"], mcu_y + p["y"], 14))
        gerber_fmask.append(gerber_flash(mcu_x + p["x"], mcu_y + p["y"], 14))
    pcb.append(
        generic_smd_ic(
            "U1",
            "RP2040",
            "Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm",
            mcu_x,
            mcu_y,
            mcu_pads,
            silk_w=12,
            silk_h=12,
        )
    )
    silk_texts.append({"x": mcu_x - 6, "y": mcu_y - 8, "t": "U1 RP2040", "side": "top"})
    render_pads.append({"x": mcu_x, "y": mcu_y, "sx": 10, "sy": 10, "shape": "rect", "side": "top"})

    flash_x, flash_y = 58.0, 48.0
    flash_map = [
        ("1", -2.5, -1.5, "TFT_CS"),
        ("2", -0.8, -1.5, "TFT_MOSI"),
        ("3", 0.8, -1.5, "3V3"),
        ("4", 2.5, -1.5, "GND"),
        ("5", -2.5, 1.5, "TFT_MOSI"),
        ("6", -0.8, 1.5, "TFT_SCK"),
        ("7", 0.8, 1.5, "3V3"),
        ("8", 2.5, 1.5, "3V3"),
    ]
    flash_pads = pad_list(net_id, flash_map, sx=0.8, sy=1.0)
    for p in flash_pads:
        render_pads.append({"x": flash_x + p["x"], "y": flash_y + p["y"], "sx": 0.5, "sy": 0.6, "side": "top"})
        gerber_fcu.append(gerber_flash(flash_x + p["x"], flash_y + p["y"], 14))
    pcb.append(
        generic_smd_ic(
            "U2",
            "W25Q16JV",
            "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
            flash_x,
            flash_y,
            flash_pads,
            silk_w=6,
            silk_h=5,
        )
    )

    usb_x, usb_y = 40.0, 8.0
    usb_map = [
        ("A1", -4.0, 2.0, "GND"),
        ("A4", -1.5, 2.0, "5V"),
        ("A6", 1.5, 2.0, "USB_D+"),
        ("A7", 3.0, 2.0, "USB_D-"),
        ("B1", -4.0, -2.0, "GND"),
        ("B4", -1.5, -2.0, "5V"),
        ("B6", 1.5, -2.0, "USB_D+"),
        ("B7", 3.0, -2.0, "USB_D-"),
    ]
    usb_pads = pad_list(net_id, usb_map, sx=0.8, sy=1.2)
    for p in usb_pads:
        render_pads.append({"x": usb_x + p["x"], "y": usb_y + p["y"], "sx": 0.5, "sy": 0.7, "side": "top"})
        gerber_fcu.append(gerber_flash(usb_x + p["x"], usb_y + p["y"], 14))
    pcb.append(
        generic_smd_ic(
            "J2",
            "USB_C_16P",
            "Connector_USB:USB_C_Receptacle_USB2.0",
            usb_x,
            usb_y,
            usb_pads,
            silk_w=9,
            silk_h=8,
        )
    )
    render_pads.append({"x": usb_x, "y": usb_y, "sx": 9, "sy": 8, "shape": "rect", "side": "top"})

    pogo_x, pogo_y = 8.0, 55.0
    pogo_map = [
        ("1", 0.0, -7.5, "5V"),
        ("2", 0.0, -4.5, "GND"),
        ("3", 0.0, -1.5, "I2C_SDA"),
        ("4", 0.0, 1.5, "I2C_SCL"),
        ("5", 0.0, 4.5, "UART_TX"),
        ("6", 0.0, 7.5, "UART_RX"),
    ]
    pogo_pads = pad_list(net_id, pogo_map, sx=1.6, sy=1.6)
    for p in pogo_pads:
        render_pads.append({"x": pogo_x + p["x"], "y": pogo_y + p["y"], "sx": 1.2, "sy": 1.2, "shape": "circle", "side": "both"})
        gerber_fcu.append(gerber_flash(pogo_x + p["x"], pogo_y + p["y"], 12))
        gerber_bcu.append(gerber_flash(pogo_x + p["x"], pogo_y + p["y"], 12))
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
    silk_texts.append({"x": pogo_x + 4, "y": pogo_y - 12, "t": "HOST", "side": "top"})
    render_pads.append({"x": pogo_x, "y": pogo_y, "sx": 6, "sy": 16, "shape": "rect", "side": "both"})

    disp_x, disp_y = 36.0, 38.0
    disp_map = [
        ("1", -10.0, 12.0, "3V3"),
        ("2", -7.0, 12.0, "GND"),
        ("3", -4.0, 12.0, "TFT_SCK"),
        ("4", -1.0, 12.0, "TFT_MOSI"),
        ("5", 2.0, 12.0, "TFT_RST"),
        ("6", 5.0, 12.0, "TFT_DC"),
        ("7", 8.0, 12.0, "TFT_CS"),
        ("8", 11.0, 12.0, "TFT_BL"),
    ]
    disp_pads = pad_list(net_id, disp_map, sx=1.2, sy=1.5)
    for p in disp_pads:
        render_pads.append({"x": disp_x + p["x"], "y": disp_y + p["y"], "sx": 0.8, "sy": 0.9, "side": "top"})
        gerber_fcu.append(gerber_flash(disp_x + p["x"], disp_y + p["y"], 14))
    pcb.append(
        generic_smd_ic(
            "DISP1",
            "ST7789_2p4_IPS",
            "Display:TFT_2p4_ST7789",
            disp_x,
            disp_y,
            disp_pads,
            silk_w=40,
            silk_h=30,
        )
    )
    silk_texts.append({"x": disp_x - 12, "y": disp_y - 18, "t": "2.4in ST7789", "side": "top"})
    render_pads.append({"x": disp_x, "y": disp_y, "sx": 36, "sy": 28, "shape": "rect", "side": "top"})

    oled_x, oled_y = 36.0, 62.0
    oled_map = [
        ("1", -6.0, 5.0, "3V3"),
        ("2", -2.0, 5.0, "GND"),
        ("3", 2.0, 5.0, "OLED_SCL"),
        ("4", 6.0, 5.0, "OLED_SDA"),
    ]
    oled_pads = pad_list(net_id, oled_map, sx=1.2, sy=1.5)
    for p in oled_pads:
        render_pads.append({"x": oled_x + p["x"], "y": oled_y + p["y"], "sx": 0.8, "sy": 0.9, "side": "top"})
        gerber_fcu.append(gerber_flash(oled_x + p["x"], oled_y + p["y"], 14))
    pcb.append(
        generic_smd_ic(
            "OLED1",
            "SSD1306_0p96",
            "Display:OLED_0p96_SSD1306",
            oled_x,
            oled_y,
            oled_pads,
            silk_w=28,
            silk_h=14,
        )
    )
    silk_texts.append({"x": oled_x - 8, "y": oled_y - 10, "t": "OLED", "side": "top"})
    render_pads.append({"x": oled_x, "y": oled_y, "sx": 28, "sy": 12, "shape": "rect", "side": "top"})

    power_routes = [
        ([(usb_x - 1.5, usb_y + 2.0), (mcu_x - 5.0, usb_y + 2.0), (mcu_x - 5.0, mcu_y - 4.0)], "5V", "F.Cu", 0.45),
        ([(usb_x + 1.5, usb_y + 2.0), (mcu_x - 5.0, usb_y + 4.0), (mcu_x - 5.0, mcu_y + 0.0)], "USB_D+", "F.Cu", 0.25),
        ([(usb_x + 3.0, usb_y + 2.0), (mcu_x - 7.0, usb_y + 6.0), (mcu_x - 5.0, mcu_y + 2.0)], "USB_D-", "F.Cu", 0.25),
        ([(mcu_x + 5.0, mcu_y - 2.0), (pogo_x + 10.0, mcu_y - 2.0), (pogo_x, pogo_y + 4.5)], "UART_TX", "B.Cu", 0.25),
        ([(mcu_x + 5.0, mcu_y + 0.0), (pogo_x + 12.0, mcu_y + 0.0), (pogo_x, pogo_y + 7.5)], "UART_RX", "B.Cu", 0.25),
        ([(mcu_x - 5.0, mcu_y + 4.0), (pogo_x + 14.0, mcu_y + 4.0), (pogo_x, pogo_y - 1.5)], "I2C_SDA", "B.Cu", 0.25),
        ([(mcu_x + 5.0, mcu_y - 4.0), (pogo_x + 16.0, mcu_y - 4.0), (pogo_x, pogo_y + 1.5)], "I2C_SCL", "B.Cu", 0.25),
        ([(mcu_x + 0.0, mcu_y + 5.5), (disp_x - 4.0, mcu_y + 5.5), (disp_x - 4.0, disp_y + 12.0)], "TFT_SCK", "F.Cu", 0.25),
        ([(mcu_x + 2.5, mcu_y + 5.5), (disp_x - 1.0, disp_y + 12.0)], "TFT_MOSI", "F.Cu", 0.25),
        ([(mcu_x + 5.0, mcu_y + 4.0), (disp_x + 5.0, disp_y + 12.0)], "TFT_DC", "F.Cu", 0.25),
        ([(mcu_x + 5.0, mcu_y + 2.0), (disp_x + 8.0, disp_y + 12.0)], "TFT_CS", "F.Cu", 0.25),
        ([(mcu_x + 0.0, mcu_y - 5.5), (oled_x + 6.0, oled_y + 5.0)], "OLED_SDA", "F.Cu", 0.25),
        ([(mcu_x + 2.5, mcu_y - 5.5), (oled_x + 2.0, oled_y + 5.0)], "OLED_SCL", "F.Cu", 0.25),
        ([(pogo_x, pogo_y - 7.5), (20.0, pogo_y - 7.5), (20.0, 20.0), (mcu_x - 8.0, 20.0)], "5V", "F.Cu", 0.45),
        ([(pogo_x, pogo_y - 4.5), (16.0, pogo_y - 4.5), (16.0, 110.0)], "GND", "B.Cu", 0.5),
    ]
    for pts, nname, layer, width in power_routes:
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            if abs(x1 - x2) < 1e-6 or abs(y1 - y2) < 1e-6:
                pcb.append(segment(x1, y1, x2, y2, width, layer, net_id[nname], nname))
                render_traces.append({"x1": x1, "y1": y1, "x2": x2, "y2": y2, "w": width, "side": "top" if layer == "F.Cu" else "bottom"})
                (gerber_fcu if layer == "F.Cu" else gerber_bcu).append(gerber_draw_line(x1, y1, x2, y2, 11 if width >= 0.4 else 10))
            else:
                pcb.append(segment(x1, y1, x2, y1, width, layer, net_id[nname], nname))
                pcb.append(segment(x2, y1, x2, y2, width, layer, net_id[nname], nname))
                render_traces.append({"x1": x1, "y1": y1, "x2": x2, "y2": y1, "w": width, "side": "top" if layer == "F.Cu" else "bottom"})
                render_traces.append({"x1": x2, "y1": y1, "x2": x2, "y2": y2, "w": width, "side": "top" if layer == "F.Cu" else "bottom"})
                (gerber_fcu if layer == "F.Cu" else gerber_bcu).append(gerber_draw_line(x1, y1, x2, y1, 11 if width >= 0.4 else 10))
                (gerber_fcu if layer == "F.Cu" else gerber_bcu).append(gerber_draw_line(x2, y1, x2, y2, 11 if width >= 0.4 else 10))
        if layer == "B.Cu":
            vx, vy = pts[-1]
            pcb.append(via(vx, vy, net_id[nname]))
            holes.append((vx, vy, 1))

    for gx in range(12, int(BOARD_W), 14):
        for gy in range(12, int(BOARD_H), 14):
            pcb.append(via(float(gx), float(gy), net_id["GND"], size=0.6, drill=0.3))
            holes.append((float(gx), float(gy), 1))
            render_pads.append({"x": float(gx), "y": float(gy), "sx": 0.4, "sy": 0.4, "shape": "circle", "side": "both", "hole": 0.3})

    pcb.append(
        f'\t(gr_text "theodorismmmm\\nSidebar RP2040\\nST7789 + SSD1306"\n'
        f'\t\t(at 8 120 0)\n'
        f'\t\t(layer "F.SilkS")\n'
        f'\t\t(uuid "{uid()}")\n'
        f'\t\t(effects (font (size 1.2 1.2) (thickness 0.18)) (justify left bottom))\n'
        f'\t)\n'
    )
    pcb.append(")\n")
    write_text(os.path.join(OUT_DIR, "sidebar.kicad_pcb"), "".join(pcb))

    bom = [
        {"Reference": "SW1-SW6", "Quantity": 6, "Value": "Kailh MX Hotswap Socket", "Footprint": "Socket_Keyboard_CherryMX", "Manufacturer": "Kailh", "MPN": "PG1511-02", "Approx_USD": "0.35", "Description": "MX hotswap socket"},
        {"Reference": "D1-D6", "Quantity": 6, "Value": "1N4148W", "Footprint": "D_SOD-123", "Manufacturer": "Diodes Inc", "MPN": "1N4148W-7-F", "Approx_USD": "0.03", "Description": "Matrix diode"},
        {"Reference": "U1", "Quantity": 1, "Value": "RP2040", "Footprint": "QFN-56", "Manufacturer": "Raspberry Pi", "MPN": "RP2040", "Approx_USD": "1.00", "Description": "Sidebar MCU"},
        {"Reference": "U2", "Quantity": 1, "Value": "W25Q16JV", "Footprint": "SOIC-8", "Manufacturer": "Winbond", "MPN": "W25Q16JVSSIQ", "Approx_USD": "0.35", "Description": "16Mbit flash"},
        {"Reference": "Y1", "Quantity": 1, "Value": "12MHz", "Footprint": "Crystal_SMD_3225", "Manufacturer": "Epson", "MPN": "Q22FA1280003400", "Approx_USD": "0.40", "Description": "MCU crystal"},
        {"Reference": "J1", "Quantity": 1, "Value": "Pogo 6P Magnetic", "Footprint": "Pogo_6Pin_2.54mm", "Manufacturer": "CUI Devices", "MPN": "PPTC061LFBN-RC", "Approx_USD": "1.20", "Description": "Host interconnect"},
        {"Reference": "J2", "Quantity": 1, "Value": "USB-C 16P", "Footprint": "USB_C_Receptacle_USB2.0", "Manufacturer": "GCT", "MPN": "USB4105-GF-A", "Approx_USD": "0.90", "Description": "Flash / power USB-C"},
        {"Reference": "DISP1", "Quantity": 1, "Value": "ST7789 2.4in IPS", "Footprint": "Display_2p4", "Manufacturer": "Generic", "MPN": "ST7789-2.4-IPS", "Approx_USD": "7.50", "Description": "Color TFT for images and stats"},
        {"Reference": "OLED1", "Quantity": 1, "Value": "SSD1306 0.96in", "Footprint": "OLED_0p96", "Manufacturer": "Generic", "MPN": "SSD1306-0.96-I2C", "Approx_USD": "2.20", "Description": "Status OLED"},
        {"Reference": "C1-C12", "Quantity": 12, "Value": "100nF 50V", "Footprint": "C_0603", "Manufacturer": "Murata", "MPN": "GRM188R71H104KA93D", "Approx_USD": "0.05", "Description": "Decoupling"},
        {"Reference": "C13-C14", "Quantity": 2, "Value": "10uF 16V", "Footprint": "C_0805", "Manufacturer": "Samsung", "MPN": "CL21A106KOQNNNE", "Approx_USD": "0.08", "Description": "Bulk caps"},
        {"Reference": "R1-R8", "Quantity": 8, "Value": "10k 1%", "Footprint": "R_0603", "Manufacturer": "Yageo", "MPN": "RC0603FR-0710KL", "Approx_USD": "0.02", "Description": "Pull-ups"},
        {"Reference": "R9-R10", "Quantity": 2, "Value": "5.1k 1%", "Footprint": "R_0603", "Manufacturer": "Yageo", "MPN": "RC0603FR-075K1L", "Approx_USD": "0.02", "Description": "USB-C CC"},
        {"Reference": "L1", "Quantity": 1, "Value": "Ferrite 600R", "Footprint": "L_0603", "Manufacturer": "Wurth", "MPN": "74279262", "Approx_USD": "0.15", "Description": "USB ferrite"},
    ]
    write_bom(os.path.join(OUT_DIR, "bom.csv"), bom)

    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-F_Cu.gbr"), "Copper,L1,Top", "".join(gerber_fcu))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-B_Cu.gbr"), "Copper,L2,Bot", "".join(gerber_bcu))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-F_Mask.gbr"), "Soldermask,Top", "".join(gerber_fmask))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-B_Mask.gbr"), "Soldermask,Bot", "".join(gerber_bmask))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-F_SilkS.gbr"), "Legend,Top", "".join(gerber_fsilk))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-B_SilkS.gbr"), "Legend,Bot", "".join(gerber_bsilk) + gerber_rect_outline(0, 0, BOARD_W, BOARD_H))
    write_gerber(os.path.join(OUT_DIR, "gerbers", "sidebar-Edge_Cuts.gbr"), "Profile", "".join(gerber_edge))
    write_excellon(os.path.join(OUT_DIR, "gerbers", "sidebar-PTH.drl"), holes)
    write_excellon(os.path.join(OUT_DIR, "gerbers", "sidebar.drl"), holes)

    top_path = os.path.join(OUT_DIR, "renders", "sidebar-top.png")
    bot_path = os.path.join(OUT_DIR, "renders", "sidebar-bottom.png")
    render_board(top_path, BOARD_W, BOARD_H, render_pads, render_traces, silk_texts, (0, 0, BOARD_W, BOARD_H), side="top", scale=8)
    render_board(
        bot_path,
        BOARD_W,
        BOARD_H,
        render_pads,
        render_traces,
        silk_texts + [{"x": 6, "y": 124, "t": "theodorismmmm bottom", "side": "bottom"}],
        (0, 0, BOARD_W, BOARD_H),
        side="bottom",
        scale=8,
    )
    copy_file(top_path, os.path.join(DOCS_DIR, "pcb-sidebar-top.png"))
    copy_file(bot_path, os.path.join(DOCS_DIR, "pcb-sidebar-bottom.png"))

    print(f"Generated sidebar PCB with {len(keys)} keys")
    print(f"Output: {OUT_DIR}")


if __name__ == "__main__":
    generate()
