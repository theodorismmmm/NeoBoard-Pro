# the-keyboard

- Author: theodorismmmm
- Concept wireless 75% mechanical keyboard with magnetically detachable sidebar
- Fun concept build — electronics kept plausible

## Overview

- CNC aluminum case, gasket or top mount, with weight
- Gateron Ink Black V2 (MX) on Kailh hotswap sockets
- nRF52840 BLE + ZMK, USB-C charging/wired
- EC11 encoder + 1.14–1.3" ST7789 IPS near top-right
- Sidebar: larger ST7789/ILI9341, SSD1306 OLED, 6 bindable keys
- Magnetic dock: N52 disc magnets + alignment pins + spring pogo connector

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
- Join face: 4× N52 Ø6×3 mm magnet pockets, 2× alignment pins, 6-pin magnetic pogo

### Sidebar module

- 6 MX hotswap keys
- 2.0–2.8" IPS TFT (ST7789 / ILI9341)
- 0.96" OLED SSD1306 for status
- Interconnect: magnetic pogo 6P — VBAT/5V, GND, SDA/TX, SCL/RX, DETECT
- Matching aluminum case with opposite-polarity magnet pockets + alignment recesses
- Fully detachable; keeps running standalone
- Own LiPo (~800mAh), BQ24075 charger, USB-C, nRF52840 BLE
- Hot-plug DETECT pin switches attached (pogo) vs standalone BLE mode
- Host companion supports serial (attached) and BLE (detached) transports

## Colorways

- Silver / white
- Space grey
- Deep blue
- Retro beige / orange
- Black anodized (case + sidebar + black keycaps / dark-grey legends)

## Repository layout

- `pcb/keyboard/` — KiCad 8 schematic, PCB, gerbers, BOM, renders
- `pcb/sidebar/` — KiCad 8 schematic, PCB, gerbers, BOM, renders
- `cad/` — OpenSCAD sources, STL, STEP (incl. magnet/align join features)
- `mechanical/` — plate DXF/SVG
- `firmware/zmk-config/` — ZMK shield, keymap, overlay
- `firmware/sidebar/` — PlatformIO sidebar firmware (attach detect + BLE mode)
- `firmware/companion/` — Python host companion (serial / BLE)
- `docs/renders/` — preview PNGs
- `docs/renders/black/` — real Blender CAD renders of black colorway

## Renders

### Concept art (AI product visuals)

- ![Silver / white](renders/assembly-silver-white.png)
- ![Space grey](renders/assembly-space-grey.png)
- ![Deep blue](renders/assembly-deep-blue.png)
- ![Retro beige / orange](renders/assembly-retro-beige.png)
- ![Black anodized (real CAD)](renders/assembly-black.png)
- ![Exploded view](renders/exploded-view.png)
- ![Keycaps](renders/keycaps-colorways.png)
- ![Sidebar detail](renders/sidebar-detail.png)
- ![Encoder + display](renders/encoder-display-detail.png)
- ![Sidebar attached](renders/sidebar-attached-concept.png)
- ![Sidebar detached](renders/sidebar-detached-concept.png)
- ![Magnetic connector close-up](renders/magnetic-connector-closeup-concept.png)

### Diagram / board previews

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

### Real CAD renders (Blender EEVEE of OpenSCAD STL geometry — black colorway)

- ![Black attached](renders/black/assembly-attached.png)
- ![Black detached](renders/black/assembly-detached.png)
- ![Black exploded](renders/black/assembly-exploded.png)
- ![Black top](renders/black/assembly-top.png)
- ![Black connector close-up](renders/black/connector-closeup.png)
- ![Black knob close-up](renders/black/knob-closeup.png)
- ![Black screens close-up](renders/black/screens-closeup.png)

## PCB

- Main board KiCad 8 project
- Sidebar KiCad 8 project
- Gerbers per board
- BOM with MPNs and approximate prices (incl. N52 magnets, magnetic pogo, align pins)
- Top/bottom PNG renders
- Pogo nets: power, GND, UART/I2C, DETECT

## CAD / mechanical

- Case (top, bottom, weight) with magnet pockets, align pins, pogo window
- Sidebar case with opposite magnets, align recesses, battery bay, pogo window
- Plate (aluminum / FR4)
- Encoder knob
- Keycaps (parametric + STL samples)
- STEP join hardware (`join_magnets.step`, `join_align_pins.step`)
- Assembled / detached / exploded previews

## Firmware

- ZMK config (keymap, shield, encoder, display)
- Sidebar firmware (PlatformIO) — DETECT hot-plug, attached pogo vs standalone BLE
- Companion Python script (images, AI token usage, system stats, link-mode events)

## Build notes

- Concept for fun
- Verify footprints, magnet polarity, and clearances before any fab
- ZMK west build against pinned zephyr/zmk revisions
- Sidebar flashed via USB UF2 or SWD
- Regenerate black CAD renders: `blender -b -P scripts/blender_render_black.py -- --engine=EEVEE --samples=80`

## BOM highlights

- See `pcb/keyboard/bom.csv`
- See `pcb/sidebar/bom.csv`

## License

- MIT — theodorismmmm
