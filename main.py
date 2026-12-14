"""Paint a flour-dusted kitchen robot hoisting a lopsided sourdough loaf.

Pure standard library. Renders at 2x and box-downsamples for smooth edges,
then writes a 1024x1024 PNG to /output/entry.png.
"""

import math
import os
import random
import struct
import zlib

S = 2
W = H = 1024 * S
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i], px[i + 1], px[i + 2] = color
        else:
            px[i] = int(px[i] * (1 - alpha) + color[0] * alpha)
            px[i + 1] = int(px[i + 1] * (1 - alpha) + color[1] * alpha)
            px[i + 2] = int(px[i + 2] * (1 - alpha) + color[2] * alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    r = max(rx, ry)
    cosr, sinr = math.cos(rot), math.sin(rot)
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cosr + dy * sinr) / rx
            v = (-dx * sinr + dy * cosr) / ry
            if u * u + v * v <= 1.0:
                blend(x, y, color, alpha)


def rrect(x0, y0, x1, y1, rad, color, alpha=1.0):
    x0, y0, x1, y1, rad = x0 * S, y0 * S, x1 * S, y1 * S, rad * S
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            qx = max(x0 + rad - x, 0, x - (x1 - rad))
            qy = max(y0 + rad - y, 0, y - (y1 - rad))
            if qx * qx + qy * qy <= rad * rad:
                blend(x, y, color, alpha)


def poly(points, color, alpha=1.0):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(int(a), int(b) + 1):
                blend(x, y, color, alpha)


def thick_line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * S) + 1
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, width / 2, color, alpha)


def scene():
    rng = random.Random(7)
    # Warm kitchen wall, vertical gradient.
    for y in range(H):
        t = y / H
        color = (int(250 - 60 * t), int(214 - 62 * t), int(160 - 55 * t))
        for x in range(W):
            i = (y * W + x) * 3
            px[i], px[i + 1], px[i + 2] = color
    # Window glow, left.
    rrect(70, 90, 330, 430, 26, (255, 240, 205))
    rrect(92, 112, 308, 408, 18, (255, 226, 170))
    thick_line(200, 112, 200, 408, 14, (196, 138, 92))
    thick_line(92, 260, 308, 260, 14, (196, 138, 92))
    ellipse(150, 180, 42, 42, (255, 248, 220), 0.9)
    # Shelf with jars, right.
    rrect(700, 300, 960, 322, 8, (150, 96, 58))
    for jx, jc in [(735, (214, 120, 84)), (800, (126, 168, 140)), (868, (232, 190, 110))]:
        rrect(jx, 228, jx + 52, 300, 12, jc)
        rrect(jx + 4, 214, jx + 48, 232, 8, (110, 72, 46))
        ellipse(jx + 26, 262, 15, 20, (255, 246, 226), 0.55)
    # Hanging pans.
    for hx in (760, 855):
        thick_line(hx, 70, hx, 120, 7, (120, 86, 60))
        ellipse(hx, 168, 46, 46, (104, 112, 124))
        ellipse(hx, 168, 34, 34, (140, 150, 162))
    # Counter and floor shadow.
    poly([(0, 790), (1024, 790), (1024, 1024), (0, 1024)], (146, 92, 56))
    poly([(0, 790), (1024, 790), (1024, 828), (0, 828)], (178, 118, 72))
    ellipse(512, 905, 300, 46, (90, 52, 30), 0.35)
    # Spilled flour sack, right of robot.
    poly([(790, 900), (812, 770), (880, 742), (934, 790), (946, 900)], (226, 205, 168))
    ellipse(868, 756, 58, 26, (250, 246, 238))
    ellipse(868, 884, 86, 20, (250, 246, 238), 0.85)
    # Mixing bowl, left.
    poly([(120, 838), (300, 838), (268, 916), (152, 916)], (96, 140, 168))
    ellipse(210, 838, 92, 20, (250, 246, 238))
    thick_line(268, 770, 330, 716, 16, (150, 96, 58))
    ellipse(336, 710, 26, 18, (250, 246, 238), 0.9)


def robot_and_loaf():
    rng = random.Random(11)
    # Legs and feet.
    rrect(440, 820, 486, 892, 16, (92, 104, 120))
    rrect(538, 820, 584, 892, 16, (92, 104, 120))
    ellipse(458, 900, 52, 20, (66, 76, 92))
    ellipse(566, 900, 52, 20, (66, 76, 92))
    # Body: rounded teal shell with belly panel.
    rrect(392, 560, 632, 845, 90, (86, 168, 164))
    rrect(392, 560, 632, 640, 80, (110, 190, 184), 0.8)
    ellipse(512, 718, 88, 104, (238, 246, 240))
    ellipse(512, 700, 30, 30, (244, 176, 84))
    ellipse(512, 700, 17, 17, (255, 214, 140))
    # Apron, flour-dusted.
    poly([(440, 612), (584, 612), (606, 828), (418, 828)], (250, 244, 230))
    poly([(440, 612), (584, 612), (590, 668), (434, 668)], (238, 226, 204))
    thick_line(452, 612, 470, 560, 12, (238, 226, 204))
    thick_line(572, 612, 554, 560, 12, (238, 226, 204))
    rrect(478, 736, 546, 796, 14, (240, 230, 210))
    for _ in range(46):
        ellipse(rng.uniform(435, 590), rng.uniform(625, 820), rng.uniform(6, 20),
                rng.uniform(4, 12), (255, 255, 255), rng.uniform(0.35, 0.8))
    # Arms raised high, holding the board.
    thick_line(404, 612, 330, 430, 52, (86, 168, 164))
    thick_line(620, 612, 700, 414, 52, (86, 168, 164))
    ellipse(330, 424, 36, 36, (238, 246, 240))
    ellipse(700, 408, 36, 36, (238, 246, 240))
    for fx, fy in [(312, 398), (330, 390), (350, 398), (682, 382), (702, 374), (720, 384)]:
        ellipse(fx, fy, 13, 20, (238, 246, 240))
    # Head: big rounded screen face, tilted with pride.
    rrect(382, 330, 642, 575, 105, (96, 178, 172))
    rrect(406, 354, 618, 548, 86, (38, 52, 66))
    ellipse(512, 400, 120, 46, (70, 96, 112), 0.55)
    # Antenna with a flour pompom.
    thick_line(512, 332, 512, 282, 13, (92, 104, 120))
    ellipse(512, 268, 30, 30, (244, 176, 84))
    ellipse(500, 252, 24, 18, (255, 255, 255), 0.9)
    # Ears.
    ellipse(380, 452, 24, 44, (244, 176, 84))
    ellipse(644, 452, 24, 44, (244, 176, 84))
    # Eyes: one wide and glowing, one squinting with pride.
    ellipse(464, 448, 34, 42, (140, 240, 226))
    ellipse(464, 452, 17, 23, (22, 60, 66))
    ellipse(458, 438, 8, 10, (255, 255, 255))
    thick_line(532, 446, 592, 434, 17, (140, 240, 226))
    # Blush and a huge grin.
    ellipse(438, 506, 30, 16, (244, 150, 140), 0.75)
    ellipse(590, 500, 30, 16, (244, 150, 140), 0.75)
    for i in range(41):
        t = i / 40
        ang = math.pi * (0.12 + 0.76 * t)
        ellipse(512 + 62 * math.cos(ang), 478 + 44 * math.sin(ang), 9, 9, (170, 245, 232))
    # Flour dusted all over the face shell.
    for _ in range(16):
        ellipse(rng.uniform(395, 630), rng.uniform(340, 565), rng.uniform(5, 14),
                rng.uniform(4, 8), (255, 255, 255), rng.uniform(0.18, 0.45))


def loaf():
    rng = random.Random(23)
    # Wooden board, tilted, gripped at both ends.
    poly([(268, 402), (756, 356), (768, 392), (280, 438)], (176, 118, 70))
    poly([(268, 402), (756, 356), (760, 368), (272, 414)], (206, 148, 92))
    # The loaf: gloriously lopsided, sagging to the right, about to slide.
    ellipse(500, 258, 208, 90, (196, 122, 58), rot=-0.10)
    ellipse(472, 234, 178, 78, (222, 152, 80), rot=-0.10)
    ellipse(438, 208, 128, 54, (240, 182, 106), rot=-0.10)
    ellipse(678, 292, 66, 56, (206, 134, 66), rot=-0.35)
    ellipse(690, 318, 46, 30, (186, 112, 52), rot=-0.35)
    # Scoring slashes across the crust.
    for sx, sy in [(372, 218), (462, 198), (552, 194), (632, 210)]:
        thick_line(sx - 42, sy + 16, sx + 42, sy - 16, 17, (250, 224, 176))
        thick_line(sx - 42, sy + 16, sx + 42, sy - 16, 8, (255, 240, 205))
    # Flour dusting on the crust.
    for _ in range(60):
        ellipse(rng.uniform(320, 700), rng.uniform(165, 320), rng.uniform(5, 15),
                rng.uniform(3, 8), (255, 250, 240), rng.uniform(0.2, 0.55))
    # A heroic flour cloud bursting around the loaf.
    for _ in range(70):
        ang = rng.uniform(0, math.tau)
        rad = rng.uniform(215, 340)
        x = 512 + rad * math.cos(ang)
        y = 258 + rad * 0.58 * math.sin(ang)
        ellipse(x, y, rng.uniform(4, 15), rng.uniform(4, 15),
                (255, 252, 246), rng.uniform(0.35, 0.9))
    # Sparkles of triumph.
    for sx, sy, sr in [(238, 190, 26), (792, 168, 32), (842, 300, 22), (188, 330, 20)]:
        poly([(sx, sy - sr), (sx + sr * 0.28, sy - sr * 0.28), (sx + sr, sy),
              (sx + sr * 0.28, sy + sr * 0.28), (sx, sy + sr),
              (sx - sr * 0.28, sy + sr * 0.28), (sx - sr, sy),
              (sx - sr * 0.28, sy - sr * 0.28)], (255, 214, 110), 0.95)


def write_png(path):
    out_w = out_h = 1024
    raw = bytearray()
    for y in range(out_h):
        raw.append(0)
        for x in range(out_w):
            acc = [0, 0, 0]
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    acc[0] += px[i]
                    acc[1] += px[i + 1]
                    acc[2] += px[i + 2]
            raw += bytes((acc[0] // 4, acc[1] // 4, acc[2] // 4))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", out_w, out_h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    scene()
    robot_and_loaf()
    loaf()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
