#!/usr/bin/env python3.13
"""One image: a prim, haloed cat sits in perfect innocence while a bold
trail of soil pawprints leads from a tipped-over plant straight to its
one raised, soil-black paw. Stdlib-only rasterizer + PNG encoder."""

import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

# Limited, high-contrast palette.
WALL = (242, 233, 206)
FLOOR = (205, 168, 118)
FLOOR_DARK = (178, 140, 94)
ORANGE = (233, 128, 46)
ORANGE_DARK = (192, 88, 30)
CREAM = (255, 241, 216)
PINK = (233, 122, 132)
INK = (43, 32, 26)
SOIL = (54, 37, 24)
POT = (178, 76, 49)
POT_DARK = (142, 56, 36)
LEAF = (56, 140, 74)
LEAF_DARK = (38, 106, 56)
GOLD = (240, 183, 49)


def _span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1 + 1)):
        _span(y, x0, x1, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(y, int(cx - dx), int(cx + dx), color)


def rot_ellipse(cx, cy, rx, ry, deg, color):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    ext = int(math.hypot(rx, ry)) + 1
    for y in range(int(cy - ext), int(cy + ext) + 1):
        if y < 0 or y >= H:
            continue
        run = None
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            inside = u * u + v * v <= 1.0
            if inside and run is None:
                run = x
            elif not inside and run is not None:
                _span(y, run, x - 1, color)
                run = None
        if run is not None:
            _span(y, run, int(cx + ext), color)


def polygon(points, color):
    ys = [p[1] for p in points]
    n = len(points)
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(y, int(nodes[i]), int(nodes[i + 1]), color)


def thick_line(x0, y0, x1, y1, width, color):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist / 3))
    r = width / 2
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, color)


def thick_arc(cx, cy, rx, ry, a0, a1, width, color):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 3))
    r = width / 2
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a), r, r, color)


def pawprint(cx, cy, deg):
    """One bold soil pawprint: big pad plus three toe beans."""
    a = math.radians(deg)
    rot_ellipse(cx, cy, 34, 27, deg, SOIL)
    for off in (-0.75, 0.0, 0.75):
        ta = a + off
        tx = cx + 44 * math.cos(ta)
        ty = cy + 44 * math.sin(ta)
        rot_ellipse(tx, ty, 15, 12, math.degrees(ta), SOIL)


def draw():
    # Composition, left to right: crime scene -> pawprint trail -> suspect.
    # Everything is a huge flat shape so the single clue (the trail ending
    # at the soil-black raised paw) reads at thumbnail size, no text needed.
    # Room: plain wall, plain floor, one baseboard line.
    rect(0, 0, W - 1, H - 1, WALL)
    rect(0, 738, W - 1, H - 1, FLOOR)
    rect(0, 726, W - 1, 738, FLOOR_DARK)
    for x in range(90, W, 210):  # faint floorboard seams
        rect(x, 742, x + 4, H - 1, FLOOR_DARK)

    # --- The crime scene, left: tipped pot, spilled soil, sprawled leaves.
    ellipse(238, 856, 152, 46, SOIL)          # main soil spill
    ellipse(108, 892, 72, 28, SOIL)
    for cx, cy, rx, ry, deg, col in (          # leaves flopped on the floor
            (352, 742, 86, 30, -28, LEAF), (398, 792, 78, 27, 18, LEAF_DARK),
            (322, 700, 70, 25, -55, LEAF_DARK), (438, 742, 66, 24, 42, LEAF),
            (286, 786, 62, 23, 8, LEAF)):
        rot_ellipse(cx, cy, rx, ry, deg, col)
    polygon([(308, 648), (308, 798), (158, 762), (158, 684)], POT)   # pot body
    polygon([(308, 648), (262, 660), (262, 786), (308, 798)], POT_DARK)  # rim band
    ellipse(308, 723, 30, 75, SOIL)           # dark open mouth of the pot
    ellipse(158, 723, 16, 39, POT_DARK)       # pot base, now facing left
    ellipse(235, 700, 46, 14, (196, 96, 62))  # highlight

    # --- The suspect, centre-right: prim, upright, serenely innocent.
    ellipse(692, 922, 258, 40, FLOOR_DARK)    # shadow
    # Tail curled neatly around the base.
    thick_arc(692, 842, 252, 88, math.radians(168), math.radians(372), 46, ORANGE)
    thick_arc(692, 842, 252, 88, math.radians(196), math.radians(214), 48, ORANGE_DARK)
    thick_arc(692, 842, 252, 88, math.radians(300), math.radians(318), 48, ORANGE_DARK)
    ellipse(946, 862, 34, 30, CREAM)          # tail tip
    # Haunches and upright body.
    ellipse(548, 838, 112, 98, ORANGE)
    ellipse(836, 838, 112, 98, ORANGE)
    ellipse(692, 698, 196, 238, ORANGE)
    ellipse(692, 726, 112, 176, CREAM)        # cream chest
    for y in (612, 676, 740):                 # flank stripes
        thick_line(516, y, 566, y + 16, 17, ORANGE_DARK)
        thick_line(868, y, 818, y + 16, 17, ORANGE_DARK)
    # One front leg planted primly; the other raised, paw black with soil.
    ellipse(748, 812, 44, 122, ORANGE)
    ellipse(748, 922, 56, 30, CREAM)
    thick_line(646, 742, 586, 838, 76, ORANGE)
    rot_ellipse(578, 856, 46, 38, -32, SOIL)  # THE paw
    for dx, dy in ((-38, -30), (-6, -44), (28, -34)):
        ellipse(578 + dx, 856 + dy, 15, 13, SOIL)
    # Ears, then head.
    polygon([(548, 352), (566, 188), (668, 292)], ORANGE)
    polygon([(836, 352), (818, 188), (716, 292)], ORANGE)
    polygon([(576, 322), (588, 232), (640, 292)], PINK)
    polygon([(808, 322), (796, 232), (744, 292)], PINK)
    ellipse(692, 438, 172, 162, ORANGE)
    for x in (648, 692, 736):                 # forehead stripes
        thick_line(x, 292, x, 336, 16, ORANGE_DARK)
    thick_line(536, 452, 584, 462, 14, ORANGE_DARK)
    thick_line(848, 452, 800, 462, 14, ORANGE_DARK)
    ellipse(692, 512, 100, 68, CREAM)         # muzzle
    ellipse(588, 500, 34, 20, PINK)           # blush
    ellipse(796, 500, 34, 20, PINK)
    # Serenely closed eyes and raised, innocent brows.
    thick_arc(612, 448, 46, 34, math.pi, 2 * math.pi, 15, INK)
    thick_arc(772, 448, 46, 34, math.pi, 2 * math.pi, 15, INK)
    thick_arc(612, 398, 40, 26, math.radians(205), math.radians(335), 11, ORANGE_DARK)
    thick_arc(772, 398, 40, 26, math.radians(205), math.radians(335), 11, ORANGE_DARK)
    polygon([(668, 486), (716, 486), (692, 512)], PINK)   # nose
    thick_arc(672, 512, 21, 17, math.radians(15), math.radians(165), 9, INK)
    thick_arc(712, 512, 21, 17, math.radians(15), math.radians(165), 9, INK)
    for sx, sy, ex, ey in ((600, 500, 486, 478), (600, 524, 492, 532),
                           (784, 500, 898, 478), (784, 524, 892, 532)):
        thick_line(sx, sy, ex, ey, 7, INK)    # whiskers
    # A halo. Obviously.
    thick_arc(692, 138, 116, 30, 0, 2 * math.pi, 20, GOLD)

    # --- The clue, drawn last so it sits in the foreground: a bold curving
    # trail of soil pawprints from the spill to the cat's raised black paw.
    pawprint(392, 912, -14)
    pawprint(482, 958, 12)
    pawprint(574, 918, -12)
    pawprint(662, 962, 10)


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png_bytes())


if __name__ == "__main__":
    main()
