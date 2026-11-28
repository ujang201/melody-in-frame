#!/usr/bin/env python3
"""Melody in Frame: render the "Your Melody" section as a PNG.

Pure Python 3 standard library only: a small rasterizer, an embedded
5x7 bitmap font, and a hand-rolled PNG encoder (zlib + struct).

Fixed, deterministic content: the eight-note melody
C5 E5 G5 E5 A5 G5 E5 D5 and Melody No. 042. No time, no randomness,
no network, no files read outside this repository.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

BG = (253, 251, 246)      # warm off-white paper
INK = (24, 24, 34)        # near-black ink
ACCENT = (38, 74, 150)    # deep blue, used sparingly for the rule lines

MELODY = ["C5", "E5", "G5", "E5", "A5", "G5", "E5", "D5"]
MELODY_NO = "042"

# Diatonic steps above E4 (the bottom staff line): E4=0, F4=1, ... A5=10.
PITCH_STEP = {"C5": 5, "D5": 6, "E5": 7, "F5": 8, "G5": 9, "A5": 10}

# 5x7 bitmap font: each glyph is 7 rows of 5 bits ("#" = ink).
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


class Canvas:
    """A plain RGB raster canvas backed by a bytearray."""

    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def set_pixel(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(colour)

    def fill_rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set_pixel(xx, yy, colour)

    def hline(self, x0, x1, y, thickness, colour):
        self.fill_rect(x0, y - thickness // 2, x1 - x0, thickness, colour)

    def vline(self, x, y0, y1, thickness, colour):
        self.fill_rect(x - thickness // 2, y0, thickness, y1 - y0, colour)

    def rect_border(self, x0, y0, x1, y1, thickness, colour):
        self.fill_rect(x0, y0, x1 - x0, thickness, colour)
        self.fill_rect(x0, y1 - thickness, x1 - x0, thickness, colour)
        self.fill_rect(x0, y0, thickness, y1 - y0, colour)
        self.fill_rect(x1 - thickness, y0, thickness, y1 - y0, colour)

    def filled_ellipse(self, cx, cy, rx, ry, colour):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                dx = (xx - cx) / rx
                dy = (yy - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set_pixel(xx, yy, colour)

    def text_width(self, text, scale):
        return len(text) * 6 * scale - scale

    def draw_text(self, text, x, y, scale, colour):
        """Draw text with its top-left corner at (x, y).

        The embedded font holds capitals only, so lowercase input is
        rendered as capitals rather than as blanks.
        """
        text = text.upper()
        cx = x
        for ch in text:
            glyph = GLYPHS.get(ch, GLYPHS[" "])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, colour)
            cx += 6 * scale

    def draw_text_centred(self, text, centre_x, y, scale, colour):
        x = centre_x - self.text_width(text, scale) // 2
        self.draw_text(text, x, y, scale, colour)


def png_bytes(canvas):
    """Encode the canvas as a PNG (filter 0 scanlines, zlib)."""
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        start = y * stride
        raw += canvas.pixels[start:start + stride]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def draw():
    c = Canvas(WIDTH, HEIGHT, BG)

    # Tidy double frame.
    c.rect_border(24, 24, 1000, 1000, 4, INK)
    c.rect_border(38, 38, 986, 986, 1, INK)

    # Header.
    c.draw_text_centred("Your Melody", WIDTH // 2, 88, 10, INK)
    c.draw_text_centred("SYMPHONY PRELUDE", WIDTH // 2, 196, 4, INK)
    c.hline(212, 812, 252, 3, ACCENT)

    # Staff: five lines, 30 px apart, bottom line E4 at y=500.
    staff_top = 380
    staff_bottom = 500
    spacing = 30
    for i in range(5):
        y = staff_top + i * spacing
        c.hline(110, 914, y, 2, INK)

    # Notes at correct staff positions (15 px per diatonic step).
    note_xs = [170 + i * 98 for i in range(8)]
    for name, nx in zip(MELODY, note_xs):
        step = PITCH_STEP[name]
        ny = staff_bottom - step * (spacing // 2)
        # Ledger line for A5, which sits on the line above the staff.
        if name == "A5":
            c.hline(nx - 28, nx + 28, ny, 2, INK)
        # Filled note head, slightly tilted ellipse.
        c.filled_ellipse(nx, ny, 17, 12, INK)
        # Stem down on the left (all notes sit above the middle line).
        c.vline(nx - 16, ny, ny + 64, 4, INK)
        # Note name label underneath the staff.
        c.draw_text_centred(name, nx, 556, 4, INK)

    # Note numbers above the staff, small.
    for i, nx in enumerate(note_xs, start=1):
        c.draw_text_centred(str(i), nx, 316, 3, INK)

    c.hline(212, 812, 640, 3, ACCENT)

    # Melody No. — large and unmissable.
    c.draw_text_centred("Melody No. " + MELODY_NO, WIDTH // 2, 700, 8, INK)
    c.draw_text_centred("Prelude Pass", WIDTH // 2, 812, 4, INK)

    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(draw())
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
