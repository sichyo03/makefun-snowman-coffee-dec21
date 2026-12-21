"""One image: a snowman waiting in line for hot coffee.

Pure-stdlib raster drawing, so the entry runs anywhere Python 3 does.
The joke: he queues politely for the one drink that could melt him,
coin ready, scarf on, a small puddle already forming under his patience.
"""
import math
import os
import struct
import zlib

W = H = 1024
PIXELS = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for c in range(3):
            PIXELS[i + c] = int(PIXELS[i + c] * (1 - alpha) + color[c] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        for x in range(max(0, cx - rx), min(W, cx + rx + 1)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if y1 == y2:
                continue
            if min(y1, y2) <= y < max(y1, y2):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, color, alpha)


def thick_line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        circle(int(x0 + (x1 - x0) * s / steps), int(y0 + (y1 - y0) * s / steps),
               width // 2, color, alpha)


def rounded_rect(x0, y0, x1, y1, r, color, alpha=1.0):
    rect(x0 + r, y0, x1 - r, y1, color, alpha)
    rect(x0, y0 + r, x1, y1 - r, color, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color, alpha)


def person(cx, ground, scale, coat, skin, hat):
    # A patient customer seen from behind-ish: coat, head, hat, legs.
    ellipse(cx, ground - int(150 * scale), int(52 * scale), int(95 * scale), coat)
    circle(cx, ground - int(285 * scale), int(42 * scale), skin)
    ellipse(cx, ground - int(315 * scale), int(48 * scale), int(26 * scale), hat)
    rect(cx - int(48 * scale), ground - int(322 * scale),
         cx + int(48 * scale), ground - int(300 * scale), hat)
    thick_line(cx - int(24 * scale), ground - int(70 * scale),
               cx - int(28 * scale), ground, int(26 * scale), (52, 52, 70))
    thick_line(cx + int(24 * scale), ground - int(70 * scale),
               cx + int(28 * scale), ground, int(26 * scale), (52, 52, 70))


def draw():
    # Cafe wall, floor, warm window light.
    rect(0, 0, W, 760, (250, 226, 190))
    rect(0, 760, W, H, (176, 124, 84))
    for x in range(0, W, 128):
        rect(x, 760, x + 6, H, (150, 102, 66))
    rounded_rect(40, 60, 430, 430, 24, (255, 248, 232))
    rect(60, 80, 410, 410, (196, 226, 240))
    for cx, cy, r in ((140, 160, 34), (210, 140, 44), (300, 170, 38), (350, 300, 30)):
        circle(cx, cy, r, (255, 255, 255), 0.9)
    rect(228, 80, 242, 410, (255, 248, 232))
    rect(60, 238, 410, 252, (255, 248, 232))
    # Falling snow outside the window.
    for i in range(70):
        circle(70 + (i * 53) % 330, 90 + (i * 97) % 310, 5, (255, 255, 255))

    # Menu board with a steaming cup icon.
    rounded_rect(600, 70, 980, 330, 20, (74, 52, 44))
    rounded_rect(622, 92, 958, 308, 14, (96, 70, 58))
    polygon([(720, 150), (860, 150), (845, 250), (735, 250)], (255, 244, 224))
    ellipse(790, 150, 70, 16, (122, 76, 44))
    thick_line(858, 175, 905, 195, 14, (255, 244, 224))
    thick_line(905, 195, 850, 228, 14, (255, 244, 224))
    for sx in (755, 790, 825):
        for s in range(40):
            circle(sx + int(10 * math.sin(s / 7)), 132 - s, 6, (255, 255, 255), 0.75)
    rect(660, 272, 920, 284, (255, 220, 170))
    rect(700, 292, 880, 302, (255, 220, 170), 0.7)

    # Counter on the right with cups and a barista arm handing one over.
    rect(700, 560, 1024, 900, (128, 84, 58))
    rect(680, 530, 1024, 575, (160, 110, 72))
    for cx in (770, 850, 930):
        polygon([(cx - 28, 470), (cx + 28, 470), (cx + 20, 530), (cx - 20, 530)],
                (255, 250, 240))
        ellipse(cx, 470, 28, 8, (122, 76, 44))
        for s in range(26):
            circle(cx + int(7 * math.sin(s / 6)), 452 - s, 5, (255, 255, 255), 0.7)
    ellipse(940, 545, 78, 62, (70, 130, 120))
    circle(940, 445, 46, (240, 198, 160))
    ellipse(940, 408, 50, 26, (70, 50, 90))
    circle(924, 442, 6, (40, 40, 50))
    circle(956, 442, 6, (40, 40, 50))

    # The queue: two customers ahead, reading the menu, in no hurry at all.
    person(610, 920, 0.92, (84, 110, 170), (240, 198, 160), (200, 70, 70))
    person(505, 935, 0.82, (90, 160, 110), (200, 150, 110), (240, 190, 60))

    # Queue rope guiding everyone toward the counter.
    for x in (120, 360, 600):
        rect(x - 8, 880, x + 8, 990, (90, 90, 100))
        circle(x, 875, 16, (200, 170, 90))
    for x0, x1 in ((120, 360), (360, 600)):
        for s in range(61):
            t = s / 60
            circle(int(x0 + (x1 - x0) * t), int(885 + 42 * math.sin(math.pi * t)),
                   7, (180, 50, 60))

    # The snowman: big, patient, next-but-two, melting very slightly.
    ellipse(300, 985, 190, 34, (170, 215, 235), 0.85)          # puddle of patience
    ellipse(300, 900, 150, 118, (255, 255, 255))                # base
    ellipse(300, 900, 150, 118, (210, 230, 245), 0.25)
    circle(300, 720, 108, (255, 255, 255))                      # belly
    circle(300, 560, 84, (255, 255, 255))                       # head
    ellipse(272, 530, 34, 26, (225, 240, 250), 0.8)             # cheek light
    # Scarf, because he dressed for the occasion.
    ellipse(300, 632, 92, 30, (200, 50, 60))
    polygon([(352, 640), (400, 640), (388, 770), (340, 750)], (200, 50, 60))
    rect(344, 700, 394, 716, (240, 200, 80))
    # Stick arms: one holding a coin up, ready to pay.
    thick_line(215, 700, 120, 610, 13, (110, 74, 44))
    thick_line(150, 645, 118, 585, 9, (110, 74, 44))
    thick_line(385, 700, 478, 622, 13, (110, 74, 44))
    thick_line(448, 652, 492, 600, 9, (110, 74, 44))
    circle(498, 592, 30, (245, 200, 70))
    circle(498, 592, 30, (200, 150, 40), 0.35)
    circle(498, 592, 19, (255, 224, 120))
    # Face: hopeful eyes fixed on the cups, carrot up, brave little smile.
    circle(272, 545, 10, (40, 40, 50))
    circle(328, 545, 10, (40, 40, 50))
    circle(275, 541, 3, (255, 255, 255))
    circle(331, 541, 3, (255, 255, 255))
    thick_line(252, 518, 288, 510, 7, (90, 90, 100))
    thick_line(312, 510, 348, 518, 7, (90, 90, 100))
    polygon([(300, 558), (392, 578), (300, 586)], (245, 130, 40))
    for s in range(31):
        t = s / 30
        circle(int(272 + 56 * t), int(602 + 14 * math.sin(math.pi * t)), 5, (70, 60, 70))
    circle(238, 585, 17, (250, 170, 170), 0.65)
    circle(362, 585, 17, (250, 170, 170), 0.65)
    # Buttons and a drip of anticipation.
    for cy in (700, 752):
        circle(300, cy, 11, (40, 40, 50))
    ellipse(392, 660, 10, 20, (170, 215, 235))
    ellipse(205, 800, 9, 18, (170, 215, 235))


def write_png(path):
    raw = b"".join(b"\x00" + bytes(PIXELS[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as handle:
        handle.write(png)


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
