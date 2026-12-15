"""Deny Everything: a golden retriever, an exploded sofa cushion, total innocence.

Pure standard library. Draws a 1024x1024 cartoon into a pixel buffer and
writes it as a PNG to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def rrect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        circle(cx, cy, r, color)


def line(x0, y0, x1, y1, width, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s / steps
        y = y0 + (y1 - y0) * s / steps
        circle(int(x), int(y), width, color)


# palette
WALL = (250, 238, 214); FLOOR = (196, 141, 96); RUG = (176, 72, 72)
SOFA = (72, 116, 140); SOFA_D = (54, 92, 112); SOFA_L = (96, 142, 166)
FLUFF = (255, 255, 255); FLUFF_S = (226, 232, 238)
GOLD = (232, 176, 84); GOLD_D = (198, 138, 52); GOLD_L = (246, 205, 130)
CREAM = (252, 236, 200); DARK = (52, 38, 28); PINK = (240, 140, 150)

# room
rect(0, 0, W, 700, WALL)
rect(0, 700, W, H, FLOOR)
for i in range(6):
    rect(0, 700 + i * 56, W, 704 + i * 56, (178, 124, 82))
ellipse(512, 930, 430, 78, RUG)
ellipse(512, 930, 360, 60, (190, 88, 88))
# picture frame on wall, crooked
rrect(96, 90, 300, 250, 10, (150, 104, 62))
rrect(116, 110, 280, 230, 6, (206, 230, 240))
circle(240, 150, 26, (250, 205, 90))
ellipse(180, 215, 70, 26, (140, 190, 130))

# sofa back and arms
rrect(120, 380, 904, 700, 60, SOFA)
rrect(150, 410, 470, 640, 40, SOFA_L)
rrect(554, 410, 874, 640, 40, SOFA_L)
rrect(84, 540, 216, 820, 48, SOFA_D)    # left arm
rrect(808, 540, 940, 820, 48, SOFA_D)   # right arm
rrect(150, 640, 874, 830, 36, SOFA)     # seat base
# torn cushion in the middle: jagged dark hole with stuffing bursting out
ellipse(512, 700, 250, 105, (44, 66, 82))
for ang in range(0, 360, 18):
    a = math.radians(ang)
    x = int(512 + 235 * math.cos(a)); y = int(700 + 95 * math.sin(a))
    circle(x, y, 26, SOFA_D)

# fluff explosion: white blobs everywhere
import random
random.seed(7)
for _ in range(90):
    ang = random.uniform(0, 2 * math.pi)
    dist = random.uniform(60, 430)
    x = int(512 + dist * math.cos(ang))
    y = int(690 + dist * 0.62 * math.sin(ang))
    r = random.randint(14, 44)
    circle(x, y + 5, r, FLUFF_S)
    circle(x, y, r, FLUFF)
for _ in range(40):  # floor fluff
    x = random.randint(60, 964); y = random.randint(800, 990)
    circle(x, y, random.randint(12, 34), FLUFF)
# flying feathers
for x, y in [(210, 300), (330, 210), (700, 240), (820, 330), (610, 160), (430, 140)]:
    ellipse(x, y, 26, 11, FLUFF)
    line(x - 22, y, x + 22, y, 2, FLUFF_S)

# ---- the dog: sitting proudly in the middle of the wreckage ----
# tail wagging out the side
for t in range(40):
    x = int(660 + t * 4.2); y = int(760 - 60 * math.sin(t / 40 * math.pi))
    circle(x, y, 26 - t // 4, GOLD_D)
# body
ellipse(512, 660, 150, 170, GOLD)
ellipse(512, 700, 105, 125, GOLD_L)       # chest
# front legs, planted like a statue
rrect(428, 720, 486, 880, 26, GOLD)
rrect(538, 720, 596, 880, 26, GOLD)
ellipse(457, 888, 42, 20, GOLD_D)          # paws
ellipse(567, 888, 42, 20, GOLD_D)
# haunches
ellipse(392, 790, 70, 95, GOLD)
ellipse(632, 790, 70, 95, GOLD)
# head held high
circle(512, 430, 128, GOLD)
ellipse(512, 492, 82, 62, CREAM)           # muzzle
ellipse(512, 462, 30, 21, DARK)            # nose
line(512, 483, 512, 508, 4, DARK)
# smug closed-mouth smile
for t in range(41):
    a = math.radians(200 + t * 3.5)
    set_px(int(512 + 44 * math.cos(a)), int(492 + 30 * math.sin(a)), DARK)
    circle(int(512 + 44 * math.cos(a)), int(492 + 30 * math.sin(a)), 3, DARK)
# floppy ears
ellipse(398, 452, 44, 96, GOLD_D)
ellipse(626, 452, 44, 96, GOLD_D)
ellipse(404, 460, 26, 74, GOLD)
ellipse(620, 460, 26, 74, GOLD)
# eyes looking sideways, deeply innocent
ellipse(458, 420, 17, 21, DARK)
ellipse(566, 420, 17, 21, DARK)
circle(464, 412, 6, FLUFF)
circle(572, 412, 6, FLUFF)
# raised eyebrows
line(428, 378, 486, 366, 6, GOLD_D)
line(538, 366, 596, 378, 6, GOLD_D)
# blush of pure innocence
ellipse(420, 478, 26, 14, PINK)
ellipse(604, 478, 26, 14, PINK)
# one incriminating feather on the nose
ellipse(548, 438, 30, 12, FLUFF)
line(524, 442, 574, 434, 2, FLUFF_S)
# fluff crown
for x, y, r in [(470, 318, 30), (520, 306, 36), (566, 322, 28)]:
    circle(x, y, r, FLUFF)

# speech bubble: "NOT ME."
rrect(648, 92, 956, 218, 42, FLUFF)
for t in range(30):  # bubble tail
    circle(int(700 - t * 2.4), int(212 + t * 3.4), 16 - t // 3, FLUFF)
FONT = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    ".": ["00000", "00000", "00000", "00000", "00000", "00000", "00100"],
    " ": ["00000"] * 7,
}
text = "NOT ME."
scale = 7
tw = len(text) * 6 * scale
x0 = 802 - tw // 2
for ci, ch in enumerate(text):
    glyph = FONT[ch]
    for row in range(7):
        for col in range(5):
            if glyph[row][col] == "1":
                rect(x0 + (ci * 6 + col) * scale, 128 + row * scale,
                     x0 + (ci * 6 + col + 1) * scale, 128 + (row + 1) * scale, DARK)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
