#!/usr/bin/env python3
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "cad" / "common" / "layout60.json").read_text())
PX = 48
INTER = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DEJAVU_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def font(size_px, weight="Medium"):
    try:
        f = ImageFont.truetype(INTER, size_px)
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
        return f
    except Exception:
        return ImageFont.truetype(DEJAVU, size_px)


def mm(v):
    return int(round(v * PX))


def legend_image(k):
    tw, td = k["top_w"], k["top_d"]
    W, H = mm(tw), mm(td)
    img = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(img)
    mx, my = 1.35, 1.2
    st = k["style"]
    if st == "letter":
        f = font(mm(4.3), "Medium")
        dr.text((mm(mx), mm(my)), k["legend"][0], font=f, fill=255, anchor="la")
    elif st == "dual":
        f = font(mm(3.3), "Medium")
        dr.text((mm(mx), mm(my)), k["legend"][0], font=f, fill=255, anchor="la")
        dr.text((mm(mx), mm(my + 5.4)), k["legend"][1], font=f, fill=255, anchor="la")
    elif st == "text":
        f = font(mm(2.9), "Bold" if k["kind"] == "mod" else "SemiBold")
        dr.text((mm(mx), mm(my + 0.3)), k["legend"][0], font=f, fill=255, anchor="la")
    elif st == "winlogo":
        s = mm(1.45)
        g = mm(0.28)
        x0, y0 = mm(mx + 0.2), mm(my + 0.5)
        for i in range(2):
            for j in range(2):
                dr.rectangle([x0 + i * (s + g), y0 + j * (s + g), x0 + i * (s + g) + s, y0 + j * (s + g) + s], fill=255)
    elif st == "center":
        f = font(mm(3.9), "SemiBold")
        dr.text((W / 2, H / 2), k["legend"][0], font=f, fill=255, anchor="mm")
    return img


def rounded(dr, box, r, **kw):
    dr.rounded_rectangle(box, r, **kw)


def bt_icon(dr, x, y, s, col, w):
    pts = [(x - s * 0.35, y - s * 0.28), (x + s * 0.35, y + s * 0.28), (x, y + s * 0.55), (x, y - s * 0.55), (x + s * 0.35, y - s * 0.28), (x - s * 0.35, y + s * 0.28)]
    dr.line(pts, fill=col, width=w, joint="curve")


def mini_screen(path):
    W, H = 960, 540
    img = Image.new("RGB", (W, H), (6, 7, 10))
    dr = ImageDraw.Draw(img)
    dr.text((40, 30), "75%", font=font(170, "Bold"), fill=(245, 246, 250))
    bt_icon(dr, 880, 95, 110, (70, 150, 255), 12)
    dr.text((44, 225), "CONNECTED", font=font(62, "SemiBold"), fill=(205, 210, 220))
    rounded(dr, (610, 228, 740, 288), 10, outline=(80, 220, 120), width=8)
    dr.rectangle((744, 244, 756, 272), fill=(80, 220, 120))
    dr.rectangle((622, 240, 700, 276), fill=(80, 220, 120))
    random.seed(4)
    pts = []
    v = 0.5
    for i in range(48):
        v = min(0.95, max(0.1, v + random.uniform(-0.22, 0.22)))
        pts.append((40 + i * 13.5, 470 - v * 110))
    dr.line(pts, fill=(60, 220, 210), width=7, joint="curve")
    dr.text((710, 372), "82%", font=font(100, "SemiBold"), fill=(245, 246, 250))
    img.save(path)


def big_screen(path):
    W, H = 1280, 960
    img = Image.new("RGB", (W, H), (10, 10, 16))
    dr = ImageDraw.Draw(img)
    dr.text((50, 40), "AI USAGE", font=font(64, "Bold"), fill=(240, 240, 248))
    dr.text((1230, 40), "12:45", font=font(64, "SemiBold"), fill=(240, 240, 248), anchor="ra")
    dr.line((50, 130, 1230, 130), fill=(50, 50, 70), width=3)
    vals = [0.45, 0.72, 0.55, 0.88, 0.62, 0.95, 0.5, 0.78, 0.66, 0.9, 0.58, 0.83]
    base, top = 540, 170
    bw = 70
    for i, v in enumerate(vals):
        x = 90 + i * 95
        h = (base - top) * v
        for yy in range(int(base - h), base):
            t = (yy - (base - h)) / max(1, h)
            c = (int(170 - 60 * t), int(110 - 50 * t), 255)
            dr.line((x, yy, x + bw, yy), fill=c)
    for gy in range(top, base, 90):
        dr.line((60, gy, 1220, gy), fill=(36, 36, 52), width=2)
    boxes = [("128k", "TOKENS"), ("64", "REQUESTS"), ("82%", "QUOTA")]
    for i, (a, b) in enumerate(boxes):
        x0 = 50 + i * 400
        rounded(dr, (x0, 600, x0 + 380, 820), 24, outline=(70, 70, 95), width=4, fill=(18, 18, 28))
        dr.text((x0 + 190, 690), a, font=font(96, "Bold"), fill=(245, 245, 250), anchor="mm")
        dr.text((x0 + 190, 780), b, font=font(44, "SemiBold"), fill=(170, 170, 190), anchor="mm")
    dr.line((50, 890, 1230, 890), fill=(90, 70, 200), width=8)
    dr.ellipse((760, 872, 796, 908), fill=(170, 150, 255))
    img.save(path)


def oled(path):
    W, H = 1024, 256
    img = Image.new("RGB", (W, H), (0, 0, 0))
    dr = ImageDraw.Draw(img)
    f = ImageFont.truetype(MONO_B, 92)
    col = (225, 240, 255)
    dr.text((24, 18), "LAYER: 1", font=f, fill=col)
    dr.text((24, 134), "MODE:  MACRO", font=f, fill=col)
    img.save(path)


def logo(path):
    f = font(mm(3.0) * 2, "SemiBold")
    t = D["logo"]["text"]
    tmp = Image.new("L", (10, 10))
    bb = ImageDraw.Draw(tmp).textbbox((0, 0), t, font=f)
    img = Image.new("L", (bb[2] + 8, bb[3] + 8), 0)
    ImageDraw.Draw(img).text((4, 4), t, font=f, fill=255)
    img.save(path)


def main():
    leg = ROOT / "cad" / "legends"
    leg.mkdir(parents=True, exist_ok=True)
    for k in D["keys"] + D["macro_keys"]:
        legend_image(k).save(leg / f"{k['id']}.png", optimize=True)
    scr = ROOT / "cad" / "screens"
    scr.mkdir(parents=True, exist_ok=True)
    mini_screen(scr / "mini_screen.png")
    big_screen(scr / "big_screen.png")
    oled(scr / "oled.png")
    logo(scr / "logo_mask.png")
    sheet_w = 15 * 19.05 + 10
    S = 8
    sheet = Image.new("RGB", (int(sheet_w * S), int(6 * 19.05 * S)), (40, 41, 44))
    for k in D["keys"]:
        im = legend_image(k).resize((int(k["top_w"] * S), int(k["top_d"] * S)), Image.LANCZOS)
        x = int((k["cx"] - k["top_w"] / 2) * S)
        y = int((D["keyboard"]["key_y0"] + 5 * 19.05 - k["cy"] - k["top_d"] / 2 + 10) * S)
        bg = (205, 206, 208) if k["kind"] == "mod" else (44, 45, 49)
        fg = (40, 40, 44) if k["kind"] == "mod" else (245, 245, 245)
        tile = Image.new("RGB", im.size, bg)
        tile.paste(Image.new("RGB", im.size, fg), mask=im)
        sheet.paste(tile, (x, y))
    sheet.save(ROOT / "cad" / "legends" / "_legend_sheet.png")
    print("textures ok", len(D["keys"]) + 6)


if __name__ == "__main__":
    main()
