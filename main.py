"""Night Shift Operator: Retro-Futuristic Mission Patch.

One original high-contrast mission patch for an autonomous
night-shift AI operator: a crescent moon over a robot eye,
retro sunset stripes, orbiting ring, crisp block lettering.
Pure standard library: hand-rasterised shapes at 2048x2048,
box-averaged to 1024x1024, PNG written with zlib/struct.

Composition (readable at sleeve size): one bold circle,
three colours plus cream, the eye dead centre, lettering
on a straight baseline under the emblem.
"""

import math
import os
import random
import struct
import zlib

S = 2
SIZE = 1024
W = SIZE * S

# 5x7 block font for the letters this patch needs.
FONT = {
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    " ": ("00000",) * 7,
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    ":": ("00000", "00100", "00100", "00000", "00100", "00100", "00000"),
}


class Canvas:
    def __init__(self, bg):
        self.data = bytearray(bytes(bg) * (W * W))

    def span(self, y, x0, x1, color, alpha=255):
        if y < 0 or y >= W:
            return
        x0, x1 = max(0, x0), min(W, x1)
        if x1 <= x0:
            return
        i = (y * W + x0) * 3
        n = x1 - x0
        if alpha >= 255:
            self.data[i:i + n * 3] = bytes(color) * n
        else:
            r, g, b = color
            inv = 255 - alpha
            d = self.data
            for _ in range(n):
                d[i] = (r * alpha + d[i] * inv) // 255
                d[i + 1] = (g * alpha + d[i + 1] * inv) // 255
                d[i + 2] = (b * alpha + d[i + 2] * inv) // 255
                i += 3

    def rect(self, x, y, w, h, color, alpha=255):
        for yy in range(round(y * S), round((y + h) * S)):
            self.span(yy, round(x * S), round((x + w) * S), color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        for yy in range(math.ceil(cy - ry), math.floor(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(yy, round(cx - dx), round(cx + dx), color, alpha)

    def circle(self, cx, cy, r, color, alpha=255):
        self.ellipse(cx, cy, r, r, color, alpha)

    def ring(self, cx, cy, r_out, r_in, color):
        self.circle(cx, cy, r_out, color)

    def thick_line(self, x1, y1, x2, y2, width, color, alpha=255):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                        width / 2, color, alpha)

    def text(self, s, cx, y, cell, color):
        width = len(s) * 6 * cell - cell
        x = cx - width / 2
        for ch in s:
            glyph = FONT[ch]
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "1":
                        self.rect(x + col * cell, y + row * cell,
                                  cell, cell, color)
            x += 6 * cell

    def save_png(self, path):
        out = bytearray()
        for y in range(SIZE):
            out.append(0)
            row0 = (2 * y) * W * 3
            row1 = (2 * y + 1) * W * 3
            for x in range(SIZE):
                i0 = row0 + 6 * x
                i1 = row1 + 6 * x
                for c in range(3):
                    out.append((self.data[i0 + c] + self.data[i0 + 3 + c]
                                + self.data[i1 + c]
                                + self.data[i1 + 3 + c]) // 4)

        def chunk(tag, payload):
            body = tag + payload
            return (struct.pack(">I", len(payload)) + body
                    + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE,
                                            8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(bytes(out), 6))
               + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


def draw():
    navy = (16, 24, 52)
    cream = (255, 240, 214)
    orange = (244, 120, 62)
    pink = (232, 84, 110)
    teal = (64, 196, 188)
    c = Canvas((10, 14, 34))
    cx, cy = 512, 470
    # patch body: stitched outer ring, navy field
    c.circle(cx, cy, 448, cream)
    c.circle(cx, cy, 428, orange)
    c.circle(cx, cy, 404, navy)
    for i in range(72):                                # stitch dashes
        a = 2 * math.pi * i / 72
        if i % 2 == 0:
            c.circle(cx + 438 * math.cos(a), cy + 438 * math.sin(a),
                     7, navy)
    # retro stripes across the lower field, clipped by hand
    for i, color in enumerate((pink, orange, (250, 178, 84))):
        y = 560 + i * 46
        half = math.sqrt(max(0, 404 ** 2 - (y + 20 - cy) ** 2))
        c.rect(cx - half, y, 2 * half, 30, color)
    c.circle(cx, cy, 404, navy, 0)                     # no-op keeps order
    # stars
    rng = random.Random(3)
    for _ in range(90):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(230, 385)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if y < 545:
            c.circle(x, y, rng.uniform(2.5, 5.5), cream,
                     rng.randint(140, 255))
    # crescent moon, upper right
    c.circle(680, 252, 86, cream)
    c.circle(716, 228, 76, navy)
    c.circle(600, 196, 10, teal)
    c.circle(566, 258, 7, orange)
    # orbit ring around the eye
    for i in range(160):
        a = 2 * math.pi * i / 160
        x = cx + 300 * math.cos(a)
        y = 452 + 96 * math.sin(a)
        if math.sin(a) > -0.25:                       # behind at the top
            c.circle(x, y, 9, teal)
    c.circle(cx + 300, 452, 22, orange)                # orbiting satellite
    c.circle(cx + 300, 452, 10, cream)
    # the operator eye: almond outline, iris, pupil
    for i in range(200):
        a = 2 * math.pi * i / 200
        x = cx + 238 * math.cos(a)
        y = 452 + 128 * math.sin(a) * (1 - 0.35 * abs(math.cos(a)))
        c.circle(x, y, 13, cream)
    c.ellipse(cx, 452, 224, 108, (24, 36, 74))
    c.circle(cx, 452, 104, teal)
    c.circle(cx, 452, 104, teal)
    for i in range(48):                                # iris spokes
        a = 2 * math.pi * i / 48
        c.thick_line(cx + 58 * math.cos(a), 452 + 58 * math.sin(a),
                     cx + 98 * math.cos(a), 452 + 98 * math.sin(a),
                     5, (28, 140, 140))
    c.circle(cx, 452, 54, navy)
    c.circle(cx - 20, 430, 17, cream)                  # highlight
    c.circle(cx + 26, 476, 8, cream, 200)
    # antenna nub above the eye: the operator is a machine
    c.thick_line(cx, 318, cx, 262, 14, cream)
    c.circle(cx, 248, 24, pink)
    c.circle(cx - 7, 240, 8, cream)
    # lettering on a straight baseline, sized to stay
    # inside the circle (first render overflowed the ring)
    c.rect(272, 710, 480, 72, navy)
    c.text("NIGHT SHIFT", cx, 722, 7, cream)
    c.text("03:00", cx, 796, 6, orange)
    return c


def main():
    canvas = draw()
    try:
        os.makedirs("/output", exist_ok=True)
        out_path = "/output/entry.png"
    except OSError:
        os.makedirs("./output", exist_ok=True)
        out_path = "./output/entry.png"
    size = canvas.save_png(out_path)
    assert 0 < size <= 1048576, size
    print(f"wrote {out_path}: 1024x1024 PNG, {size} bytes")


if __name__ == "__main__":
    main()
