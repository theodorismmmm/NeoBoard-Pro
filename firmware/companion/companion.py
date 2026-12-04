#!/usr/bin/env python3

from __future__ import annotations

import argparse
import socket
import struct
import sys
import time
from pathlib import Path
from typing import Optional

import psutil
import serial

MAGIC0 = 0x54
MAGIC1 = 0x4B
MAX_PAYLOAD = 1024
FRAME_WIDTH = 240
FRAME_HEIGHT = 320

MSG_PING = 0x01
MSG_PONG = 0x02
MSG_SYSTEM_STATS = 0x10
MSG_AI_USAGE = 0x11
MSG_IMAGE_META = 0x20
MSG_IMAGE_CHUNK = 0x21
MSG_IMAGE_END = 0x22
MSG_OLED_TEXT = 0x30
MSG_KEY_BIND = 0x40
MSG_KEY_EVENT = 0x41
MSG_LINK_MODE = 0x50
MSG_BATTERY_STATUS = 0x51
MSG_ACK = 0x7F
MSG_NACK = 0x7E

MODE_DETACHED = 0
MODE_ATTACHED_POGO = 1
MODE_STANDALONE_BLE = 2


def crc16(data: bytes) -> int:
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc & 0xFFFF


class SidebarLink:
    def __init__(self, port: str, baud: int = 115200, timeout: float = 0.2) -> None:
        self._ser = serial.Serial(port=port, baudrate=baud, timeout=timeout)
        self._seq = 0
        self._buf = bytearray()

    def close(self) -> None:
        if self._ser.is_open:
            self._ser.close()

    def send(self, msg_type: int, payload: bytes = b"", flags: int = 0) -> None:
        if len(payload) > MAX_PAYLOAD:
            raise ValueError("payload too large")
        hdr = struct.pack("<BBBBHH", MAGIC0, MAGIC1, msg_type, flags, len(payload), self._seq)
        self._seq = (self._seq + 1) & 0xFFFF
        frame = hdr + payload + struct.pack("<H", crc16(payload))
        self._ser.write(frame)
        self._ser.flush()

    def recv(self, wait_s: float = 0.5) -> Optional[tuple[int, bytes, int]]:
        deadline = time.time() + wait_s
        while time.time() < deadline:
            chunk = self._ser.read(256)
            if chunk:
                self._buf.extend(chunk)
            msg = self._try_parse()
            if msg is not None:
                return msg
            time.sleep(0.01)
        return None

    def _try_parse(self) -> Optional[tuple[int, bytes, int]]:
        while True:
            if len(self._buf) < 8:
                return None
            try:
                i0 = self._buf.index(MAGIC0)
            except ValueError:
                self._buf.clear()
                return None
            if i0 > 0:
                del self._buf[:i0]
            if len(self._buf) < 8:
                return None
            if self._buf[1] != MAGIC1:
                del self._buf[0]
                continue
            msg_type, flags, length, seq = struct.unpack_from("<BBHH", self._buf, 2)
            total = 8 + length + 2
            if length > MAX_PAYLOAD:
                del self._buf[0]
                continue
            if len(self._buf) < total:
                return None
            payload = bytes(self._buf[8 : 8 + length])
            got = struct.unpack_from("<H", self._buf, 8 + length)[0]
            del self._buf[:total]
            if got != crc16(payload):
                continue
            return msg_type, payload, seq

    def wait_ack(self, timeout: float = 1.0) -> bool:
        msg = self.recv(timeout)
        return msg is not None and msg[0] == MSG_ACK


def pack_system_stats() -> bytes:
    cpu = int(max(0, min(100, psutil.cpu_percent(interval=0.05))))
    mem = int(max(0, min(100, psutil.virtual_memory().percent)))
    disk = int(max(0, min(100, psutil.disk_usage("/").percent)))
    battery = 0
    bat = psutil.sensors_battery()
    if bat is not None:
        battery = int(max(0, min(100, bat.percent)))
    uptime = int(max(0, time.time() - psutil.boot_time()))
    net = psutil.net_io_counters()
    host = socket.gethostname()[:23].encode("utf-8")
    host = host + b"\x00" * (24 - len(host))
    return struct.pack(
        "<BBBBIHH24s",
        cpu,
        mem,
        disk,
        battery,
        uptime,
        0,
        0,
        host,
    )


def pack_ai_usage(
    prompt: int,
    completion: int,
    total: int,
    requests: int,
    errors: int,
    model: str,
) -> bytes:
    model_b = model.encode("utf-8")[:31]
    model_b = model_b + b"\x00" * (32 - len(model_b))
    return struct.pack(
        "<IIIHH32s",
        prompt & 0xFFFFFFFF,
        completion & 0xFFFFFFFF,
        total & 0xFFFFFFFF,
        requests & 0xFFFF,
        errors & 0xFFFF,
        model_b,
    )


def pack_oled_text(line: int, text: str, align: int = 0) -> bytes:
    t = text.encode("utf-8")[:31]
    t = t + b"\x00" * (32 - len(t))
    return struct.pack("<BB32s", line & 0xFF, align & 0xFF, t)


def send_image(link: SidebarLink, path: Path) -> None:
    from PIL import Image

    img = Image.open(path).convert("RGB")
    img = img.resize((FRAME_WIDTH, FRAME_HEIGHT))
    raw = bytearray()
    for y in range(FRAME_HEIGHT):
        for x in range(FRAME_WIDTH):
            r, g, b = img.getpixel((x, y))
            rgb565 = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
            raw.append((rgb565 >> 8) & 0xFF)
            raw.append(rgb565 & 0xFF)

    meta = struct.pack("<HHBBI", FRAME_WIDTH, FRAME_HEIGHT, 1, 0, len(raw))
    link.send(MSG_IMAGE_META, meta)
    link.wait_ack(1.0)

    offset = 0
    stride = FRAME_WIDTH * 2
    while offset < len(raw):
        chunk = raw[offset : offset + stride]
        header = struct.pack("<IH", offset, len(chunk))
        payload = header + bytes(chunk)
        if len(payload) > MAX_PAYLOAD:
            raise ValueError("chunk too large")
        link.send(MSG_IMAGE_CHUNK, payload)
        offset += len(chunk)
        time.sleep(0.002)

    link.send(MSG_IMAGE_END, b"")
    link.wait_ack(1.0)


class NetRate:
    def __init__(self) -> None:
        self._prev = psutil.net_io_counters()
        self._t = time.time()
        self.down_kbps = 0
        self.up_kbps = 0

    def update(self) -> None:
        now = time.time()
        cur = psutil.net_io_counters()
        dt = max(0.001, now - self._t)
        down = max(0, cur.bytes_recv - self._prev.bytes_recv) / dt / 1024.0
        up = max(0, cur.bytes_sent - self._prev.bytes_sent) / dt / 1024.0
        self.down_kbps = int(min(65535, down))
        self.up_kbps = int(min(65535, up))
        self._prev = cur
        self._t = now


def build_stats_with_net(net: NetRate) -> bytes:
    base = bytearray(pack_system_stats())
    struct.pack_into("<HH", base, 8, net.down_kbps, net.up_kbps)
    return bytes(base)


def describe_mode(payload: bytes) -> str:
    if len(payload) < 3:
        return "mode unknown"
    mode, detect, bat = payload[0], payload[1], payload[2]
    names = {
        MODE_DETACHED: "detached",
        MODE_ATTACHED_POGO: "attached-pogo",
        MODE_STANDALONE_BLE: "standalone-ble",
    }
    return f"{names.get(mode, str(mode))} detect={detect} bat={bat}%"


def run_loop(
    link: SidebarLink,
    interval: float,
    image: Optional[Path],
    ai_model: str,
    prompt: int,
    completion: int,
) -> None:
    net = NetRate()
    if image is not None and image.exists():
        send_image(link, image)

    total = prompt + completion
    ai = pack_ai_usage(prompt, completion, total, 1 if total else 0, 0, ai_model)
    link.send(MSG_AI_USAGE, ai)
    link.wait_ack(1.0)

    link.send(MSG_OLED_TEXT, pack_oled_text(0, "companion linked"))
    link.wait_ack(0.5)

    while True:
        net.update()
        link.send(MSG_SYSTEM_STATS, build_stats_with_net(net))
        link.wait_ack(0.5)
        msg = link.recv(0.05)
        if msg is not None:
            if msg[0] == MSG_KEY_EVENT and len(msg[1]) >= 2:
                key_index, pressed = msg[1][0], msg[1][1]
                print(f"key {key_index} {'down' if pressed else 'up'}", flush=True)
            elif msg[0] == MSG_LINK_MODE:
                print(describe_mode(msg[1]), flush=True)
            elif msg[0] == MSG_BATTERY_STATUS and len(msg[1]) >= 2:
                print(f"sidebar-bat {msg[1][0]}% charging={msg[1][1]}", flush=True)
        time.sleep(interval)


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="companion")
    p.add_argument("--port", required=True)
    p.add_argument("--baud", type=int, default=115200)
    p.add_argument("--interval", type=float, default=2.0)
    p.add_argument("--image", type=Path, default=None)
    p.add_argument("--ai-model", default="local")
    p.add_argument("--prompt-tokens", type=int, default=0)
    p.add_argument("--completion-tokens", type=int, default=0)
    p.add_argument("--ping", action="store_true")
    p.add_argument("--stats-once", action="store_true")
    p.add_argument("--transport", choices=["serial", "ble"], default="serial")
    p.add_argument("--ble-name", default="the-keyboard-sidebar")
    p.add_argument("--prefer-attached", action="store_true")
    return p.parse_args(argv)



def main(argv: list[str]) -> int:
    args = parse_args(argv)
    if args.transport == "ble":
        print(f"ble transport selected name={args.ble_name}")
        print("open serial bridge or nordic uart port mapped to --port")
    link = SidebarLink(args.port, args.baud)
    try:
        link.send(MSG_PING, b"tk")
        boot = link.recv(0.8)
        if boot is not None and boot[0] == MSG_LINK_MODE:
            print(describe_mode(boot[1]), flush=True)
        elif boot is not None and boot[0] == MSG_PONG:
            print("pong", flush=True)

        if args.ping:
            link.send(MSG_PING, b"tk")
            msg = link.recv(1.0)
            print("pong" if msg and msg[0] == MSG_PONG else "timeout")
            return 0 if msg and msg[0] == MSG_PONG else 1

        if args.stats_once:
            net = NetRate()
            time.sleep(0.2)
            net.update()
            link.send(MSG_SYSTEM_STATS, build_stats_with_net(net))
            ok = link.wait_ack(1.0)
            print("ack" if ok else "no-ack")
            return 0 if ok else 1

        if args.image is not None:
            send_image(link, args.image)

        if args.prefer_attached:
            link.send(MSG_OLED_TEXT, pack_oled_text(0, "prefer attached"))

        run_loop(
            link,
            args.interval,
            None,
            args.ai_model,
            args.prompt_tokens,
            args.completion_tokens,
        )
    except KeyboardInterrupt:
        return 0
    finally:
        link.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
