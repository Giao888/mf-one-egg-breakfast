"""Entry for make.fun's 'One Egg, One Legendary Breakfast'.

The program paints the legend itself: a sunny-side-up egg with a
glossy yolk, served on golden toast on a rimmed plate, steam still
rising — drawn pixel by pixel with nothing but the standard library
and written to entry.png in the harness output directory.

    One egg, one pan, one legend: crack it into butter singing at
    the edge of brown, slide it onto toast still warm from the
    toaster, and breakfast becomes the best decision you'll make
    all day.

The drawing is pure arithmetic — no randomness, no clock, no files
read — so two runs produce the very same PNG, byte for byte.
"""

import math
import os
import struct
import zlib

WIDTH = 900
HEIGHT = 900
OUTPUT_NAME = "entry.png"

# Palette (RGB).
CREAM = (250, 240, 220)
TABLE = (146, 96, 58)
TABLE_DARK = (122, 78, 46)
PLATE = (252, 252, 250)
PLATE_RIM = (214, 210, 200)
PLATE_SHADOW = (104, 66, 38)
TOAST = (232, 176, 96)
TOAST_CRUST = (188, 122, 52)
TOAST_PALE = (244, 205, 138)
EGG_WHITE = (255, 253, 246)
EGG_SHADE = (238, 228, 205)
YOLK = (247, 166, 34)
YOLK_DEEP = (232, 132, 20)
YOLK_LIGHT = (255, 205, 92)
STEAM = (255, 255, 255)
CHIVE = (74, 148, 62)
PEPPER = (70, 52, 40)
INK = (84, 54, 30)


def blend(dst, src, alpha):
    """Blend src over dst with alpha in [0, 1]; returns an RGB tuple."""
    return tuple(round(s * alpha + d * (1 - alpha))
                 for d, s in zip(dst, src))


class Canvas:
    """A tiny RGB pixel buffer with the shapes a breakfast needs."""

    def __init__(self, width, height, color):
        self.width = width
        self.height = height
        self.pixels = bytearray(bytes(color) * (width * height))

    def set(self, x, y, color, alpha=1.0):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            if alpha >= 1.0:
                self.pixels[i:i + 3] = bytes(color)
            else:
                old = tuple(self.pixels[i:i + 3])
                self.pixels[i:i + 3] = bytes(blend(old, color, alpha))

    def disc(self, cx, cy, r, color, alpha=1.0):
        x0, x1 = int(cx - r - 1), int(cx + r + 1)
        y0, y1 = int(cy - r - 1), int(cy + r + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if d2 <= r * r:
                    edge = min(1.0, (r - d2 ** 0.5) / 1.5 + 0.5)
                    self.set(x, y, color, alpha * max(0.0, edge))

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        x0, x1 = int(cx - rx - 1), int(cx + rx + 1)
        y0, y1 = int(cy - ry - 1), int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if v <= 1.0:
                    edge = min(1.0, (1.0 - v ** 0.5) * rx / 1.5 + 0.5)
                    self.set(x, y, color, alpha * max(0.0, edge))

    def rect(self, x0, y0, x1, y1, color, alpha=1.0):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.set(x, y, color, alpha)

    def rounded_rect(self, x0, y0, x1, y1, r, color, alpha=1.0):
        self.rect(x0 + r, y0, x1 - r, y1, color, alpha)
        self.rect(x0, y0 + r, x1, y1 - r, color, alpha)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.disc(cx, cy, r, color, alpha)


# A 5x7 bitmap font, just the letters the caption needs.
GLYPHS = {
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
}


def draw_caption(canvas, text, cx, y, scale, color):
    """Draw text centred at cx with a blocky hand-set bitmap font."""
    advance = 6 * scale
    width = advance * len(text) - scale
    x = cx - width // 2
    for ch in text:
        glyph = GLYPHS[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "1":
                    canvas.rect(x + col * scale, y + row * scale,
                                x + col * scale + scale - 1,
                                y + row * scale + scale - 1, color)
        x += advance


def paint():
    """Paint the whole scene and return the finished Canvas."""
    c = Canvas(WIDTH, HEIGHT, CREAM)
    # Table: lower band with a soft horizon and plank seams.
    c.rect(0, 560, WIDTH - 1, HEIGHT - 1, TABLE)
    c.rect(0, 560, WIDTH - 1, 572, TABLE_DARK)
    for x in range(0, WIDTH, 90):
        c.rect(x, 640, x + 2, HEIGHT - 1, TABLE_DARK, 0.35)
        c.rect(x + 45, 760, x + 47, HEIGHT - 1, TABLE_DARK, 0.25)

    # Plate shadow, plate, rim.
    c.ellipse(452, 486, 330, 240, PLATE_SHADOW, 0.55)
    c.ellipse(450, 470, 330, 240, PLATE)
    c.ellipse(450, 470, 292, 208, PLATE_RIM)
    c.ellipse(450, 470, 282, 200, PLATE)

    # Two toast slices peeking from under the egg.
    c.rounded_rect(268, 356, 520, 560, 46, TOAST_CRUST)
    c.rounded_rect(282, 368, 506, 548, 38, TOAST)
    c.rounded_rect(296, 382, 492, 534, 30, TOAST_PALE)
    c.rounded_rect(392, 330, 644, 534, 46, TOAST_CRUST)
    c.rounded_rect(406, 342, 630, 522, 38, TOAST)
    c.rounded_rect(420, 356, 616, 508, 30, TOAST_PALE)

    # The egg white: one proud blob of overlapping discs.
    for cx, cy, r in ((450, 452, 128), (368, 420, 74), (536, 424, 78),
                      (398, 512, 76), (508, 510, 72), (450, 388, 72),
                      (342, 478, 52), (560, 478, 54)):
        c.disc(cx, cy, r, EGG_WHITE)
    for cx, cy, r in ((398, 512, 76), (508, 510, 72), (342, 478, 52)):
        c.disc(cx, cy, r, EGG_SHADE, 0.16)

    # The yolk: deep rim, bright dome, one glossy highlight.
    c.disc(452, 448, 66, YOLK_DEEP)
    c.disc(450, 444, 60, YOLK)
    c.disc(438, 428, 34, YOLK_LIGHT, 0.8)
    c.disc(428, 418, 13, (255, 240, 205), 0.95)
    c.disc(472, 470, 9, YOLK_DEEP, 0.35)

    # Chives and pepper scattered like applause.
    for x, y in ((356, 402), (540, 392), (392, 540), (520, 528),
                 (330, 470), (578, 462), (452, 356), (486, 402)):
        c.ellipse(x, y, 9, 4, CHIVE, 0.9)
    for x, y in ((420, 486), (492, 452), (366, 448), (548, 500),
                 (462, 522), (404, 384)):
        c.disc(x, y, 2.4, PEPPER, 0.8)

    # Steam: three lazy S-curves above the plate.
    for base_x, phase in ((372, 0.0), (452, 1.4), (532, 2.8)):
        for t in range(0, 46):
            yy = 268 - t * 2.1
            xx = base_x + 16 * math.sin(phase + t / 7.5)
            fade = 1.0 - t / 52.0
            c.disc(xx, yy, 5.5, STEAM, 0.5 * fade)

    # Butter pat melting at the toast's edge.
    c.rounded_rect(560, 300, 612, 330, 8, (255, 214, 90))
    c.rounded_rect(566, 294, 606, 308, 6, (255, 226, 130))

    draw_caption(c, "ONE EGG. ONE LEGEND.", 450, 776, 6, INK)
    return c


def png_bytes(canvas):
    """Encode the canvas as a PNG using only zlib and struct."""
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        start = y * stride
        raw.extend(canvas.pixels[start:start + stride])

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    header = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                         8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    # The harness points MAKEFUN_OUTPUT_DIR at the folder it reads
    # back; /output is only the local fallback for running by hand.
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    data = png_bytes(paint())
    if len(data) > 1024 * 1024:
        raise SystemExit("entry.png exceeds the 1 MiB gate")
    with open(os.path.join(out, OUTPUT_NAME), "wb") as handle:
        handle.write(data)


if __name__ == "__main__":
    main()
