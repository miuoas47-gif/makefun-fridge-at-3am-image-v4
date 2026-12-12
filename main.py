#!/usr/bin/env python3
"""The Fridge at 3 A.M. -- one image, drawn with the standard library only.

It is 3 a.m. The house is dark and asleep. The fridge is wide awake:
humming, glowing, judging. A person in striped pajamas stands barefoot
before the open fridge, squinting into the warm light, while the cat
watches from atop the fridge and the wall clock reads 3:00.

No third-party libraries: the scene is drawn into a plain RGB byte
buffer with hand-written primitives, and the PNG is encoded by hand
with zlib + struct (signature, IHDR, IDAT, IEND). Deterministic:
fixed palette, fixed layout, no clock, no network, no randomness.
"""

import math
import os
import struct
import zlib

W = 1024
H = 768

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = color[0]
        buf[i + 1] = color[1]
        buf[i + 2] = color[2]


def blend(x, y, color, alpha):
    """Alpha-blend color over the pixel at (x, y); alpha 0..255."""
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = (color[0] * alpha + buf[i] * (255 - alpha)) // 255
        buf[i + 1] = (color[1] * alpha + buf[i + 1] * (255 - alpha)) // 255
        buf[i + 2] = (color[2] * alpha + buf[i + 2] * (255 - alpha)) // 255


def rect(x, y, w, h, color):
    for yy in range(max(0, y), min(H, y + h)):
        base = yy * W * 3
        for xx in range(max(0, x), min(W, x + w)):
            i = base + xx * 3
            buf[i] = color[0]
            buf[i + 1] = color[1]
            buf[i + 2] = color[2]


def rect_alpha(x, y, w, h, color, alpha):
    for yy in range(max(0, y), min(H, y + h)):
        for xx in range(max(0, x), min(W, x + w)):
            blend(xx, yy, color, alpha)


def rect_outline(x, y, w, h, color, t=1):
    rect(x, y, w, t, color)
    rect(x, y + h - t, w, t, color)
    rect(x, y, t, h, color)
    rect(x + w - t, y, t, h, color)


def vgrad(x, y, w, h, top, bottom):
    for yy in range(h):
        f = yy / max(1, h - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * f) for k in range(3))
        rect(x, y + yy, w, 1, c)


def line(x0, y0, x1, y1, color, t=1):
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    r = max(1, t // 2)
    for s in range(steps + 1):
        cx = x0 + dx * s // steps
        cy = y0 + dy * s // steps
        if t <= 1:
            px(cx, cy, color)
        else:
            disc(cx, cy, r, color)


def disc(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        for xx in range(cx - dx, cx + dx + 1):
            px(xx, cy + dy, color)


def disc_alpha(cx, cy, r, color, alpha):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        for xx in range(cx - dx, cx + dx + 1):
            blend(xx, cy + dy, color, alpha)


def ellipse(cx, cy, rx, ry, color):
    for dy in range(-ry, ry + 1):
        f = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * math.sqrt(max(0.0, f)))
        for xx in range(cx - dx, cx + dx + 1):
            px(xx, cy + dy, color)


def ellipse_alpha(cx, cy, rx, ry, color, alpha):
    for dy in range(-ry, ry + 1):
        f = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * math.sqrt(max(0.0, f)))
        for xx in range(cx - dx, cx + dx + 1):
            blend(xx, cy + dy, color, alpha)


def tri(x0, y0, x1, y1, x2, y2, color):
    ys = sorted(((y0, x0), (y1, x1), (y2, x2)))
    (ya, xa), (yb, xb), (yc, xc) = ys

    def edge(xa_, ya_, xb_, yb_, y):
        if yb_ == ya_:
            return xa_
        return xa_ + (xb_ - xa_) * (y - ya_) / (yb_ - ya_)

    for y in range(max(0, ya), min(H, yc + 1)):
        if y < yb:
            xa_ = edge(xa, ya, xb, yb, y)
            xb_ = edge(xa, ya, xc, yc, y)
        else:
            xa_ = edge(xb, yb, xc, yc, y)
            xb_ = edge(xa, ya, xc, yc, y)
        lo, hi = sorted((int(xa_), int(xb_)))
        for xx in range(max(0, lo), min(W, hi + 1)):
            px(xx, y, color)


def tri_alpha(x0, y0, x1, y1, x2, y2, color, alpha):
    ys = sorted(((y0, x0), (y1, x1), (y2, x2)))
    (ya, xa), (yb, xb), (yc, xc) = ys

    def edge(xa_, ya_, xb_, yb_, y):
        if yb_ == ya_:
            return xa_
        return xa_ + (xb_ - xa_) * (y - ya_) / (yb_ - ya_)

    for y in range(max(0, ya), min(H, yc + 1)):
        if y < yb:
            xa_ = edge(xa, ya, xb, yb, y)
            xb_ = edge(xa, ya, xc, yc, y)
        else:
            xa_ = edge(xb, yb, xc, yc, y)
            xb_ = edge(xa, ya, xc, yc, y)
        lo, hi = sorted((int(xa_), int(xb_)))
        for xx in range(max(0, lo), min(W, hi + 1)):
            blend(xx, y, color, alpha)


def rrect(x, y, w, h, r, color):
    rect(x + r, y, w - 2 * r, h, color)
    rect(x, y + r, w, h - 2 * r, color)
    disc(x + r, y + r, r, color)
    disc(x + w - r - 1, y + r, r, color)
    disc(x + r, y + h - r - 1, r, color)
    disc(x + w - r - 1, y + h - r - 1, r, color)


# ------------------------------------------------------------- tiny font
# 5x7 bitmap font, only the glyphs this picture needs.
FONT = {
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("01110", "10001", "00001", "00110", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ":": ("00000", "00100", "00000", "00000", "00100", "00000", "00000"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


def text(s, x, y, scale, color):
    cx = x
    for ch in s:
        g = FONT.get(ch)
        if g:
            for row in range(7):
                for col in range(5):
                    if g[row][col] == "1":
                        rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale


def text_width(s, scale):
    return len(s) * 6 * scale - scale


# -------------------------------------------------------------- the scene
WALL_TOP = (10, 17, 34)
WALL_BOT = (24, 36, 60)
FLOOR = (38, 28, 20)
FLOOR_LINE = (22, 15, 10)
CREAM = (245, 233, 200)
WARM = (255, 214, 138)
WARM_DEEP = (247, 185, 92)
SKIN = (242, 201, 160)
HAIR = (43, 30, 22)
PJ = (127, 168, 201)
PJ_LIGHT = (238, 244, 248)
FRIDGE_BODY = (178, 188, 198)
FRIDGE_DARK = (148, 160, 172)
FRIDGE_EDGE = (90, 100, 114)


def draw():
    # --- cold night kitchen: wall and floor
    vgrad(0, 0, W, 600, WALL_TOP, WALL_BOT)
    rect(0, 600, W, H - 600, FLOOR)
    for yy in range(624, H, 26):
        rect(0, yy, W, 2, FLOOR_LINE)
    for xx in range(0, W, 130):
        rect(xx, 600, 2, H - 600, FLOOR_LINE)
    rect(0, 596, W, 5, (58, 66, 84))

    # --- title
    title = "THE FRIDGE AT 3 A.M."
    text(title, (W - text_width(title, 2)) // 2, 16, 2, CREAM)

    # --- window, moon and stars (left wall)
    rect(52, 84, 196, 240, (30, 44, 66))
    rect_outline(52, 84, 196, 240, (70, 84, 110), 4)
    line(150, 84, 150, 324, (70, 84, 110), 3)
    line(52, 204, 248, 204, (70, 84, 110), 3)
    disc(205, 130, 26, (240, 236, 205))
    disc(197, 122, 5, (214, 210, 180))
    disc(214, 140, 4, (214, 210, 180))
    for sx, sy in ((80, 110), (110, 150), (95, 260), (130, 290), (180, 250),
                   (220, 180), (230, 300), (75, 200), (165, 95), (120, 235)):
        disc(sx, sy, 2, (220, 226, 240))
    # curtains
    rect(38, 70, 26, 268, (96, 42, 58))
    rect(238, 70, 26, 268, (96, 42, 58))
    rect(38, 70, 26, 10, (120, 58, 74))
    rect(238, 70, 26, 10, (120, 58, 74))

    # --- wall clock, reading 3:00
    disc(330, 150, 56, (43, 47, 56))
    disc(330, 150, 50, CREAM)
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        x0 = 330 + int(44 * math.sin(a))
        y0 = 150 - int(44 * math.cos(a))
        x1 = 330 + int(48 * math.sin(a))
        y1 = 150 - int(48 * math.cos(a))
        line(x0, y0, x1, y1, (43, 47, 56), 2)
    text("12", 321, 106, 1, (43, 47, 56))
    text("3", 371, 144, 1, (43, 47, 56))
    text("6", 327, 184, 1, (43, 47, 56))
    text("9", 284, 144, 1, (43, 47, 56))
    line(330, 150, 330, 112, (43, 47, 56), 4)   # minute hand: 12
    line(330, 150, 362, 150, (43, 47, 56), 4)   # hour hand: 3
    disc(330, 150, 4, (150, 60, 50))

    # --- rug under the midnight snacker
    ellipse(520, 610, 150, 26, (84, 52, 40))
    ellipse(520, 610, 132, 20, (104, 66, 50))

    # --- the fridge, body and open door
    rect(660, 120, 280, 480, FRIDGE_BODY)
    rect_outline(660, 120, 280, 480, FRIDGE_EDGE, 3)
    line(660, 120, 940, 120, FRIDGE_EDGE, 3)
    # warm interior cavity
    vgrad(680, 150, 240, 430, (255, 232, 176), (247, 185, 92))
    rect_outline(680, 150, 240, 430, (120, 96, 60), 2)
    # interior glow halo
    ellipse_alpha(800, 360, 190, 230, WARM, 26)
    # shelves
    for sy in (262, 372, 482):
        rect(680, sy, 240, 6, (214, 190, 140))
    # shelf 1: takeout box + milk of uncertain age
    rect(700, 214, 88, 48, (250, 248, 244))
    rect(700, 214, 88, 10, (196, 62, 52))
    rect_outline(700, 214, 88, 48, (180, 170, 160), 2)
    line(770, 200, 800, 176, (160, 110, 60), 3)
    line(776, 202, 806, 182, (160, 110, 60), 3)
    # milk carton
    tri(812, 216, 830, 196, 848, 216, (210, 226, 240))
    rect(812, 216, 36, 46, (236, 242, 248))
    rect(812, 238, 36, 10, (70, 120, 190))
    rect_outline(812, 196, 36, 66, (150, 160, 175), 2)
    # small jar
    rect(872, 228, 30, 34, (190, 210, 200))
    rect(872, 228, 30, 6, (120, 130, 140))
    # shelf 2: the sad carrot, eggs, pickle jar
    tri(706, 372, 742, 372, 724, 330, (232, 122, 40))       # carrot
    line(724, 330, 714, 306, (90, 160, 80), 3)
    line(724, 330, 726, 304, (110, 180, 95), 3)
    line(724, 330, 736, 308, (90, 160, 80), 3)
    rect(766, 342, 96, 30, (168, 158, 140))                 # egg carton
    for ex in (782, 806, 830):
        disc(ex, 340, 11, (250, 246, 236))
    rect(878, 322, 34, 50, (110, 150, 90))                  # pickle jar
    rect(878, 322, 34, 8, (70, 100, 60))
    rect(886, 336, 6, 26, (60, 110, 55))
    rect(898, 336, 6, 26, (60, 110, 55))
    # shelf 3: noodle bowl, bottle, sandwich
    ellipse(730, 452, 44, 16, (240, 240, 235))
    rect(700, 452, 60, 22, (240, 240, 235))
    ellipse(730, 452, 36, 10, (220, 170, 90))
    line(716, 440, 700, 414, (150, 100, 50), 3)
    rect(822, 424, 22, 58, (70, 90, 60))
    rect(826, 410, 14, 14, (50, 70, 45))
    tri(878, 482, 912, 482, 895, 448, (244, 220, 170))       # sandwich
    line(878, 482, 912, 482, (190, 150, 90), 2)
    # bottom drawer
    rect(680, 500, 240, 80, (232, 205, 150))
    rect_outline(680, 500, 240, 80, (120, 96, 60), 2)
    rect(770, 530, 60, 8, (120, 96, 60))

    # --- open door, swung to the left, with its own little shelves
    rect(540, 140, 118, 460, FRIDGE_DARK)
    rect_outline(540, 140, 118, 460, FRIDGE_EDGE, 3)
    rect(556, 200, 86, 8, (120, 130, 142))
    rect(556, 300, 86, 8, (120, 130, 142))
    rect(556, 400, 86, 8, (120, 130, 142))
    rect(566, 170, 16, 30, (150, 90, 60))
    rect(596, 168, 16, 32, (90, 130, 80))
    rect(566, 270, 16, 30, (200, 180, 90))
    rect(596, 268, 16, 32, (120, 90, 130))
    rect(566, 370, 16, 30, (90, 120, 160))
    # sticky note on the door
    rect(560, 470, 78, 56, (255, 238, 130))
    rect_outline(560, 470, 78, 56, (210, 180, 80), 2)
    text("EAT ME", 568, 486, 1, (90, 60, 20))
    text("3AM", 578, 504, 1, (90, 60, 20))
    # magnets
    disc(646, 180, 5, (200, 70, 60))
    disc(646, 330, 5, (70, 140, 200))
    disc(646, 450, 5, (90, 180, 90))

    # --- warm light spilling across the cold floor
    tri_alpha(690, 600, 930, 600, 430, 716, WARM, 46)
    tri_alpha(720, 600, 900, 600, 560, 690, WARM, 40)
    ellipse_alpha(760, 640, 220, 46, WARM, 34)
    ellipse_alpha(700, 620, 130, 26, WARM, 44)
    # soft glow around the open mouth of the fridge
    ellipse_alpha(800, 360, 200, 240, WARM, 18)

    # --- the person in striped pajamas, barefoot, squinting
    # legs
    rect(484, 420, 28, 150, PJ)
    rect(520, 420, 28, 150, PJ)
    for yy in range(428, 570, 22):
        rect(484, yy, 64, 8, PJ_LIGHT)
    # bare feet
    ellipse(478, 578, 22, 9, SKIN)
    ellipse(530, 580, 22, 9, SKIN)
    for tx in (462, 470, 478, 486):
        disc(tx, 584, 3, SKIN)
    for tx in (514, 522, 530, 538):
        disc(tx, 586, 3, SKIN)
    # pajama top with stripes
    rrect(476, 268, 76, 158, 12, PJ)
    for yy in range(282, 420, 22):
        rect(476, yy, 76, 8, PJ_LIGHT)
    # far arm, bent, hand near the yawning mouth
    line(492, 288, 462, 340, PJ, 13)
    line(462, 340, 494, 262, SKIN, 11)
    disc(496, 258, 7, SKIN)
    # near arm, reaching for the fridge
    line(540, 288, 600, 312, PJ, 13)
    line(600, 312, 648, 322, SKIN, 11)
    disc(650, 323, 7, SKIN)
    # neck and head
    rect(496, 244, 16, 28, SKIN)
    disc(512, 224, 25, SKIN)
    # messy hair
    disc(506, 202, 20, HAIR)
    tri(486, 208, 470, 186, 498, 200, HAIR)
    tri(508, 196, 516, 172, 528, 198, HAIR)
    tri(528, 202, 544, 184, 534, 210, HAIR)
    # ear, squinting eye, nose, yawning mouth
    disc(490, 226, 5, SKIN)
    line(514, 220, 528, 219, (60, 40, 30), 3)   # squint
    line(512, 212, 528, 210, (60, 40, 30), 2)   # raised brow
    tri(534, 226, 540, 234, 533, 236, (214, 170, 130))
    ellipse(520, 244, 6, 4, (120, 60, 50))      # yawn

    # --- the cat, up too, on top of the fridge
    ellipse(800, 112, 52, 22, (42, 46, 56))
    disc(782, 84, 19, (42, 46, 56))
    tri(768, 72, 762, 52, 778, 66, (42, 46, 56))
    tri(792, 68, 800, 50, 804, 70, (42, 46, 56))
    line(846, 108, 884, 96, (42, 46, 56), 8)    # tail curling up
    line(884, 96, 892, 76, (42, 46, 56), 8)
    disc(776, 82, 3, (216, 255, 122))           # glowing eyes
    disc(790, 82, 3, (216, 255, 122))
    line(760, 88, 744, 84, (120, 126, 140), 1)
    line(760, 92, 746, 94, (120, 126, 140), 1)
    line(804, 88, 820, 84, (120, 126, 140), 1)
    line(804, 92, 818, 94, (120, 126, 140), 1)
    # the cat has notes
    rrect(872, 34, 96, 34, 8, (250, 248, 240))
    tri(886, 66, 900, 66, 884, 80, (250, 248, 240))
    text("MREOW.", 882, 44, 1, (50, 50, 60))

    # --- slippers, kicked off by the rug: barefoot is a 3 a.m. decision
    ellipse(392, 622, 26, 10, (196, 110, 130))
    ellipse(392, 622, 18, 6, (150, 80, 100))
    ellipse(448, 636, 26, 10, (196, 110, 130))
    ellipse(448, 636, 18, 6, (150, 80, 100))


# ------------------------------------------------------------ PNG encoder
def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * W * 3:(y + 1) * W * 3]
    data = zlib.compress(bytes(raw), 9)

    def chunk(tag, payload):
        out = struct.pack(">I", len(payload)) + tag + payload
        out += struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", data)
        + chunk(b"IEND", b"")
    )


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes())
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
