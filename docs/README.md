# the-keyboard

- Author: theodorismmmm
- Concept wireless 75% mechanical keyboard with attachable sidebar macro pad
- Fun concept build — electronics kept plausible

## Overview

- CNC aluminum case, gasket or top mount, with weight
- Gateron Ink Black V2 (MX) on Kailh hotswap sockets
- nRF52840 BLE + ZMK, USB-C charging/wired
- EC11 encoder + 1.14–1.3" ST7789 IPS near top-right
- Sidebar: larger ST7789/ILI9341, SSD1306 OLED, 6 bindable keys

## Specs

### Main keyboard

- Layout: 75% with function row
- Switches: Gateron Ink Black V2, MX-style 3-pin/5-pin
- Sockets: Kailh MX hotswap
- MCU: nRF52840 (E73 / nice!nano-compatible footprint)
- Wireless: Bluetooth LE (ZMK)
- Power: USB-C, BQ24075 charger, molded LiPo 3.7V 2000–4000mAh, protection, power switch
- Encoder: EC11 rotary with push
- Display: 1.14–1.3" color IPS ST7789
- Mount: gasket or top mount
- Case: CNC 6063/6061 aluminum, anodized, with weight

### Sidebar module

- 6 MX hotswap keys
- 2.0–2.8" IPS TFT (ST7789 / ILI9341)
- 0.96" OLED SSD1306 for status
- Interconnect: magnetic pogo-pin or JST (I2C/UART + power)
- Matching aluminum case
- Host companion script for images / AI usage / system stats

## Colorways

- Silver / white
- Space grey
- Deep blue
- Retro beige / orange

## Repository layout

- `pcb/keyboard/` — KiCad 8 schematic, PCB, gerbers, BOM, renders
- `pcb/sidebar/` — KiCad 8 schematic, PCB, gerbers, BOM, renders
- `cad/` — OpenSCAD sources, STL, STEP
- `mechanical/` — plate DXF/SVG
- `firmware/zmk-config/` — ZMK shield, keymap, overlay
- `firmware/sidebar/` — PlatformIO sidebar firmware
- `firmware/companion/` — Python host companion
- `docs/renders/` — preview PNGs

## Renders

- ![Silver / white](renders/assembly-silver-white.png)
- ![Space grey](renders/assembly-space-grey.png)
- ![Deep blue](renders/assembly-deep-blue.png)
- ![Retro beige / orange](renders/assembly-retro-beige.png)
- ![Exploded view](renders/exploded-view.png)
- ![Keycaps](renders/keycaps-colorways.png)
- ![Sidebar detail](renders/sidebar-detail.png)
- ![Encoder + display](renders/encoder-display-detail.png)
- ![PCB keyboard top](renders/pcb-keyboard-top.png)
- ![PCB keyboard bottom](renders/pcb-keyboard-bottom.png)
- ![PCB sidebar top](renders/pcb-sidebar-top.png)
- ![PCB sidebar bottom](renders/pcb-sidebar-bottom.png)
- ![Case parts](renders/case-parts.png)
- ![Plate](renders/plate-top.png)
- ![Knob](renders/knob.png)
- ![Keycap set CAD](renders/keycaps-set.png)
- ![Sidebar case](renders/sidebar-case.png)
- ![Assembly exploded CAD](renders/assembly-exploded.png)

## PCB

- Main board KiCad 8 project
- Sidebar KiCad 8 project
- Gerbers per board
- BOM with MPNs and approximate prices
- Top/bottom PNG renders

## CAD / mechanical

- Case (top, bottom, weight)
- Plate (aluminum / FR4)
- Encoder knob
- Keycaps (parametric + STL samples)
- Sidebar case
- Assembled and exploded previews

## Firmware

- ZMK config (keymap, shield, encoder, display)
- Sidebar firmware (PlatformIO)
- Companion Python script (images, AI token usage, system stats)

## Build notes

- Concept for fun
- Verify footprints and clearances before any fab
- ZMK west build against pinned zephyr/zmk revisions
- Sidebar flashed via USB UF2 or SWD

## BOM highlights

- See `pcb/keyboard/bom.csv`
- See `pcb/sidebar/bom.csv`

## License

- MIT — theodorismmmm
