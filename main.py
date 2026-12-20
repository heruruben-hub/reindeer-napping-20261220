#!/usr/bin/env python3
"""One wordless image: Santa's reindeer caught napping on Christmas Eve.

Pure Python stdlib. A tiny software rasterizer draws the scene into an
RGB pixel buffer, then encodes a 1024x1024 PNG with zlib + struct.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(color)


def blend_px(x, y, color, alpha):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            buf[i + k] = int(buf[i + k] * (1 - alpha) + color[k] * alpha)


def rect(x0, y0, x1, y1, color):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    y0, y1 = max(0, int(y0)), min(H, int(y1))
    row = bytes(color) * max(0, x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        if alpha >= 1.0:
            rect(cx - dx, y, cx + dx, y + 1, color)
        else:
            for x in range(int(cx - dx), int(cx + dx) + 1):
                blend_px(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(nodes[i], y, nodes[i + 1], y + 1, color)


def thick_line(x1, y1, x2, y2, width, color):
    r = width / 2.0
    minx, maxx = int(min(x1, x2) - r - 1), int(max(x1, x2) + r + 1)
    miny, maxy = int(min(y1, y2) - r - 1), int(max(y1, y2) + r + 1)
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            px, py = x1 + t * dx, y1 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                set_px(x, y, color)


def arc(cx, cy, rx, ry, a0, a1, width, color):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            thick_line(prev[0], prev[1], p[0], p[1], width, color)
        prev = p


# Palette
NIGHT_TOP = (13, 27, 68)
NIGHT_LOW = (52, 84, 138)
SNOW = (238, 244, 252)
SNOW_SHADOW = (188, 208, 235)
PINE = (24, 74, 62)
PINE_DARK = (16, 54, 48)
BROWN = (146, 92, 52)
BROWN_LIGHT = (186, 130, 80)
BROWN_DARK = (96, 58, 32)
CREAM = (244, 222, 188)
RED = (196, 38, 44)
RED_DARK = (150, 26, 34)
GOLD = (244, 190, 64)
WHITE = (255, 255, 255)
BLACK = (28, 22, 24)


def sky_and_ground():
    for y in range(H):
        if y < 720:
            t = y / 720
            color = tuple(int(NIGHT_TOP[k] + (NIGHT_LOW[k] - NIGHT_TOP[k]) * t)
                          for k in range(3))
        else:
            t = (y - 720) / 304
            color = tuple(int(SNOW[k] + (SNOW_SHADOW[k] - SNOW[k]) * t * 0.55)
                          for k in range(3))
        rect(0, y, W, y + 1, color)
    # Deterministic stars
    seed = 1234567
    for _ in range(170):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        x = seed % W
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        y = seed % 620
        r = 2 if seed % 5 else 3
        circle(x, y, r, (255, 248, 205))
    # Moon with a soft halo
    circle(862, 132, 92, (250, 238, 190), alpha=0.18)
    circle(862, 132, 66, (252, 240, 198))
    circle(838, 112, 12, (232, 216, 170))
    circle(884, 154, 9, (232, 216, 170))
    circle(866, 96, 7, (232, 216, 170))
    # Rolling snow drifts
    ellipse(180, 760, 340, 70, (226, 236, 250))
    ellipse(830, 745, 360, 62, (230, 240, 252))
    ellipse(512, 1010, 640, 90, SNOW)


def pine(x, base, height):
    rect(x - 10, base - 34, x + 10, base, BROWN_DARK)
    for i, frac in enumerate((1.0, 0.78, 0.54)):
        w = height * 0.34 * frac
        top = base - height + i * height * 0.24
        bottom = top + height * 0.48
        polygon([(x - w, bottom), (x + w, bottom), (x, top)],
                PINE if i % 2 == 0 else PINE_DARK)
        polygon([(x - w * 0.55, bottom - height * 0.13),
                 (x + w * 0.2, bottom - height * 0.13),
                 (x, top + height * 0.08)], (235, 243, 252))


def house():
    rect(56, 520, 286, 722, (112, 66, 54))
    polygon([(36, 528), (306, 528), (171, 428)], (84, 44, 44))
    polygon([(52, 522), (290, 522), (171, 436)], SNOW)
    rect(226, 448, 262, 522, (96, 58, 50))
    for wx, wy in ((88, 566), (196, 566), (88, 646)):
        rect(wx, wy, wx + 56, wy + 58, (255, 196, 84))
        rect(wx + 24, wy, wx + 32, wy + 58, (112, 66, 54))
        rect(wx, wy + 25, wx + 56, wy + 33, (112, 66, 54))
    rect(196, 630, 252, 722, (72, 40, 38))
    circle(240, 680, 6, GOLD)
    # Chimney smoke curls
    for cx, cy, r in ((246, 424, 16), (266, 392, 22), (296, 356, 28)):
        circle(cx, cy, r, (220, 228, 240), alpha=0.55)


def gift(x, y, w, h, box, ribbon):
    rect(x, y, x + w, y + h, box)
    rect(x + w // 2 - 6, y, x + w // 2 + 6, y + h, ribbon)
    rect(x, y + h // 2 - 5, x + w, y + h // 2 + 5, ribbon)


def sleigh():
    # Runners
    arc(760, 742, 190, 46, 0.05 * math.pi, 0.95 * math.pi, 11, GOLD)
    thick_line(578, 762, 946, 762, 10, GOLD)
    arc(946, 742, 34, 34, -0.5 * math.pi, 0.6 * math.pi, 10, GOLD)
    thick_line(640, 712, 628, 760, 10, GOLD)
    thick_line(880, 712, 892, 760, 10, GOLD)
    # Body: a chunky curved tub
    polygon([(590, 606), (930, 606), (900, 716), (640, 716)], RED)
    ellipse(760, 712, 132, 26, RED_DARK)
    rect(578, 584, 942, 618, GOLD)
    ellipse(760, 600, 182, 22, (255, 214, 110))
    # Gifts piled high
    gift(622, 512, 104, 84, (44, 138, 120), GOLD)
    gift(716, 486, 118, 110, (88, 76, 170), (255, 214, 110))
    gift(824, 522, 96, 74, (230, 126, 44), RED)
    gift(680, 440, 84, 62, RED, WHITE)
    gift(790, 432, 76, 66, (52, 110, 190), GOLD)
    # Big bell on the front
    circle(606, 648, 30, GOLD)
    circle(606, 660, 9, (160, 104, 20))
    thick_line(584, 632, 628, 632, 7, (160, 104, 20))


def santa():
    # Small impatient Santa standing by the sleigh, tapping one boot.
    x, y = 930, 560
    rect(x - 30, y + 128, x - 4, y + 196, RED_DARK)      # legs
    rect(x + 8, y + 128, x + 34, y + 188, RED_DARK)
    ellipse(x - 22, y + 202, 30, 13, BLACK)              # planted boot
    ellipse(x + 42, y + 190, 30, 13, BLACK)              # tapping boot, lifted
    ellipse(x, y + 84, 58, 72, RED)                      # belly / coat
    rect(x - 52, y + 96, x + 52, y + 120, BLACK)         # belt
    rect(x - 14, y + 98, x + 14, y + 118, GOLD)          # buckle
    thick_line(x - 44, y + 44, x - 78, y + 104, 26, RED)  # arm on hip
    thick_line(x + 44, y + 44, x + 74, y + 78, 26, RED)   # arm raised to wrist
    circle(x + 78, y + 82, 15, (246, 196, 160))
    circle(x + 66, y + 66, 13, GOLD)                     # pocket watch
    circle(x + 66, y + 66, 8, WHITE)
    thick_line(x + 66, y + 66, x + 66, y + 59, 3, BLACK)
    thick_line(x + 66, y + 66, x + 72, y + 68, 3, BLACK)
    circle(x, y, 42, (246, 196, 160))                    # face
    ellipse(x, y + 34, 44, 40, WHITE)                    # beard
    circle(x - 14, y - 6, 5, BLACK)
    circle(x + 14, y - 6, 5, BLACK)
    thick_line(x - 24, y - 20, x - 4, y - 13, 6, WHITE)  # annoyed brows
    thick_line(x + 24, y - 20, x + 4, y - 13, 6, WHITE)
    polygon([(x - 44, y - 30), (x + 44, y - 30), (x + 58, y - 92)], RED)
    rect(x - 46, y - 40, x + 46, y - 22, WHITE)
    circle(x + 60, y - 94, 16, WHITE)


def zzz(x, y, size, color):
    thick_line(x, y, x + size, y, max(7, size // 6), color)
    thick_line(x + size, y, x, y + size, max(7, size // 6), color)
    thick_line(x, y + size, x + size, y + size, max(7, size // 6), color)


def reindeer():
    # Shadow in the snow
    ellipse(390, 884, 300, 44, SNOW_SHADOW)
    # Folded legs tucked under the body
    ellipse(252, 846, 108, 40, BROWN_DARK)
    ellipse(508, 850, 112, 42, BROWN_DARK)
    ellipse(196, 858, 42, 24, BLACK)   # hooves
    ellipse(584, 862, 44, 24, BLACK)
    # Tail peeking out behind the body
    ellipse(622, 676, 32, 24, CREAM)
    # Body, sprawled sideways
    ellipse(392, 756, 252, 122, BROWN)
    ellipse(392, 792, 196, 82, BROWN_LIGHT)
    ellipse(300, 716, 120, 62, BROWN_LIGHT)
    # Folded legs visible against the belly
    ellipse(306, 836, 96, 30, BROWN_DARK)
    ellipse(216, 842, 34, 20, BLACK)
    ellipse(528, 838, 92, 30, BROWN_DARK)
    ellipse(606, 844, 34, 20, BLACK)
    # Neck and head resting low, nose near the snow
    thick_line(238, 716, 168, 782, 96, BROWN)
    ellipse(168, 788, 104, 76, BROWN)
    ellipse(104, 818, 62, 44, CREAM)           # muzzle
    circle(56, 806, 27, (232, 40, 48))         # glowing red nose
    circle(47, 797, 8, (255, 160, 160))
    # Ear flopped down
    ellipse(262, 706, 54, 24, BROWN_DARK)
    ellipse(262, 708, 36, 13, (214, 150, 130))
    # Collar strap, slipped halfway down the neck
    arc(226, 764, 44, 66, -0.4 * math.pi, 0.65 * math.pi, 22, RED)
    circle(262, 824, 18, GOLD)
    circle(262, 832, 6, (160, 104, 20))
    # Closed, contented eye
    arc(168, 768, 30, 20, 0.12 * math.pi, 0.88 * math.pi, 8, BLACK)
    # Antlers sprawled back over the snow
    for sx, sy, ex, ey in ((196, 722, 128, 612), (238, 714, 236, 596)):
        thick_line(sx, sy, ex, ey, 17, (120, 84, 48))
        thick_line((sx + ex) // 2, (sy + ey) // 2,
                   (sx + ex) // 2 - 52, (sy + ey) // 2 - 34, 12, (120, 84, 48))
        thick_line(ex, ey, ex - 44, ey - 40, 12, (120, 84, 48))
        thick_line(ex, ey, ex + 38, ey - 46, 12, (120, 84, 48))
    # Half-on harness: one strap around the belly, one slipped loose
    arc(452, 752, 66, 118, -0.45 * math.pi, 0.62 * math.pi, 26, RED)
    arc(452, 752, 66, 118, -0.45 * math.pi, 0.62 * math.pi, 8, GOLD)
    circle(512, 820, 24, GOLD)                 # harness bell
    circle(512, 830, 7, (160, 104, 20))
    # The loose rein sags from the harness bell toward the sleigh,
    # dragging in the snow because nobody is pulling anything.
    prev = None
    for i in range(41):
        t = i / 40
        x = (1 - t) ** 2 * 512 + 2 * (1 - t) * t * 600 + t ** 2 * 606
        y = (1 - t) ** 2 * 828 + 2 * (1 - t) * t * 906 + t ** 2 * 664
        if prev:
            thick_line(prev[0], prev[1], x, y, 12, RED_DARK)
        prev = (x, y)
    # A dusting of snow settled along the curve of the back
    arc(392, 756, 238, 114, 1.18 * math.pi, 1.72 * math.pi, 20, SNOW)
    arc(392, 756, 210, 100, 1.28 * math.pi, 1.58 * math.pi, 14, SNOW)
    # Big sleepy Zzz drifting up
    zzz(96, 560, 54, (190, 220, 255))
    zzz(150, 468, 78, (205, 232, 255))
    zzz(228, 344, 112, (225, 242, 255))


def falling_snow():
    seed = 987654
    for _ in range(240):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        x = seed % W
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        y = seed % H
        circle(x, y, 3 if seed % 4 else 5, WHITE)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(buf[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    sky_and_ground()
    pine(330, 730, 300)
    pine(992, 726, 270)
    house()
    sleigh()
    santa()
    reindeer()
    falling_snow()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
