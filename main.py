import math
import os
import struct
import zlib

W = H = 1024
PX = bytearray(W * H * 3)


def put(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            PX[i:i + 3] = bytes(color)
        else:
            for c in range(3):
                PX[i + c] = int(PX[i + c] * (1 - alpha) + color[c] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry
        span = int(rx * math.sqrt(max(0.0, 1 - t * t)))
        for x in range(max(0, cx - span), min(W, cx + span + 1)):
            put(x, y, color, alpha)


def ring(cx, cy, rx, ry, thick, color, alpha=1.0):
    for y in range(max(0, cy - ry - thick), min(H, cy + ry + thick + 1)):
        for x in range(max(0, cx - rx - thick), min(W, cx + rx + thick + 1)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 0.82 < d < 1.18:
                put(x, y, color, alpha)


def line(x0, y0, x1, y1, thick, color, alpha=1.0):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = max(1, thick // 2)
    for s in range(steps + 1):
        x = int(x0 + (x1 - x0) * s / steps)
        y = int(y0 + (y1 - y0) * s / steps)
        ellipse(x, y, r, r, color, alpha)


def triangle(a, b, c, color, alpha=1.0):
    x0 = max(0, min(a[0], b[0], c[0])); x1 = min(W - 1, max(a[0], b[0], c[0]))
    y0 = max(0, min(a[1], b[1], c[1])); y1 = min(H - 1, max(a[1], b[1], c[1]))
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if den == 0:
        return
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            w0 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
            w1 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
            if w0 >= 0 and w1 >= 0 and w0 + w1 <= 1:
                put(x, y, color, alpha)


def paw(cx, cy, scale, color, alpha=0.95):
    ellipse(cx, cy, int(34 * scale), int(26 * scale), color, alpha)
    for dx, dy in ((-38, -24), (-14, -38), (14, -38), (38, -24)):
        ellipse(cx + int(dx * scale), cy + int(dy * scale),
                int(13 * scale), int(17 * scale), color, alpha)


def hash_noise(x, y):
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) % 7) - 3


def scene():
    # Kitchen wall, tiles, and a moonlit window.
    for y in range(0, 690):
        t = y / 690
        rect(0, y, W, y + 1, (int(38 + 34 * t), int(74 + 30 * t), int(88 + 22 * t)))
    for x in range(0, W, 128):
        rect(x, 0, x + 4, 690, (24, 52, 64), 0.55)
    for y in range(0, 690, 128):
        rect(0, y, W, y + 4, (24, 52, 64), 0.55)
    rect(72, 64, 372, 404, (18, 34, 58))
    rect(88, 80, 356, 388, (28, 52, 92))
    ellipse(282, 150, 48, 48, (246, 232, 178))
    ellipse(258, 138, 42, 42, (28, 52, 92))
    for sx, sy in ((130, 130), (180, 250), (320, 300), (140, 330), (330, 110)):
        ellipse(sx, sy, 5, 5, (255, 248, 205))
    rect(214, 64, 230, 404, (14, 26, 42))
    rect(72, 226, 372, 242, (14, 26, 42))
    rect(56, 404, 388, 428, (96, 62, 40))

    # Wooden floor and rug.
    for y in range(690, H):
        t = (y - 690) / 334
        rect(0, y, W, y + 1, (int(112 + 52 * t), int(72 + 34 * t), int(42 + 20 * t)))
    for i in range(-4, 10):
        line(512 + i * 90, 690, 512 + i * 210, 1024, 5, (74, 44, 26), 0.65)
    for y in (760, 850, 955):
        rect(0, y, W, y + 5, (74, 44, 26), 0.55)
    ellipse(560, 902, 430, 104, (128, 44, 52))
    ellipse(560, 902, 386, 86, (164, 62, 64))
    ring(560, 902, 330, 64, 5, (232, 190, 130), 0.8)

    # The tipped flour sack: the crime scene.
    ellipse(238, 884, 230, 62, (40, 24, 18), 0.35)
    # Sack knocked onto its side, torn mouth spilling to the right.
    triangle((96, 742), (322, 682), (398, 842), (226, 198, 154))
    triangle((96, 742), (398, 842), (142, 884), (226, 198, 154))
    triangle((128, 756), (318, 706), (372, 832), (240, 216, 176))
    triangle((128, 756), (372, 832), (164, 862), (240, 216, 176))
    line(110, 756, 150, 876, 10, (198, 164, 118))
    ellipse(372, 792, 58, 78, (198, 164, 118))
    ellipse(382, 792, 42, 62, (255, 252, 242))
    triangle((382, 830), (470, 902), (330, 902), (255, 252, 242))
    ellipse(222, 784, 62, 52, (178, 58, 52))
    ellipse(222, 784, 46, 38, (246, 226, 178))
    line(222, 752, 222, 816, 7, (196, 140, 62))
    for dy in (-22, 0, 22):
        line(222, 784 + dy, 198, 766 + dy, 6, (196, 140, 62))
        line(222, 784 + dy, 246, 766 + dy, 6, (196, 140, 62))
    ellipse(340, 890, 150, 50, (252, 248, 238))
    ellipse(400, 916, 110, 38, (255, 252, 244))
    for sx, sy, sr in ((300, 866, 26), (470, 884, 20), (540, 930, 16), (210, 914, 22)):
        ellipse(sx, sy, sr, sr // 2, (255, 255, 250), 0.9)

    # Flour pawprints lead straight to the suspect.
    for cx, cy, s in ((498, 848, 0.78), (568, 892, 0.88), (628, 848, 0.95)):
        paw(cx, cy, s, (255, 252, 242), 0.96)

    # The suspect, sitting far too calmly.
    ellipse(742, 918, 238, 58, (40, 24, 18), 0.38)
    line(560, 900, 700, 952, 58, (104, 104, 118))
    line(700, 952, 900, 946, 58, (104, 104, 118))
    for tx in (640, 730, 820):
        line(tx, 928, tx + 24, 968, 14, (66, 66, 82))
    ellipse(742, 742, 196, 224, (118, 118, 132))
    ellipse(742, 786, 128, 168, (238, 226, 204))
    paw(742, 812, 0.95, (168, 156, 140), 0.5)
    for sx, sy in ((590, 650), (580, 730), (894, 650), (904, 730)):
        line(sx, sy, sx + (54 if sx < 742 else -54), sy + 26, 18, (76, 76, 92))
    ellipse(656, 930, 72, 38, (118, 118, 132))
    ellipse(828, 930, 72, 38, (118, 118, 132))
    paw(656, 936, 1.05, (255, 252, 242))
    paw(828, 936, 1.05, (255, 252, 242))

    # One paw raised, swearing innocence; it is covered in flour.
    line(896, 700, 962, 540, 76, (118, 118, 132))
    ellipse(968, 516, 62, 72, (255, 252, 242))
    ellipse(968, 536, 30, 24, (244, 150, 164))
    for dx, dy in ((-38, -34), (-13, -50), (13, -50), (38, -34)):
        ellipse(968 + dx, 516 + dy, 14, 18, (244, 150, 164))

    # Head: closed eyes, smug mouth, flour on the nose.
    triangle((604, 402), (640, 252), (716, 356), (118, 118, 132))
    triangle((880, 402), (844, 252), (768, 356), (118, 118, 132))
    triangle((632, 378), (652, 300), (694, 356), (244, 166, 176))
    triangle((852, 378), (832, 300), (790, 356), (244, 166, 176))
    ellipse(742, 452, 178, 158, (132, 132, 146))
    ellipse(742, 510, 118, 92, (238, 226, 204))
    for dx in (-54, 0, 54):
        line(742 + dx, 316, 742 + dx, 368, 15, (80, 80, 96))
    line(626, 448, 658, 466, 13, (42, 40, 52))
    line(658, 466, 690, 448, 13, (42, 40, 52))
    line(794, 448, 826, 466, 13, (42, 40, 52))
    line(826, 466, 858, 448, 13, (42, 40, 52))
    triangle((722, 502), (762, 502), (742, 526), (232, 116, 138))
    ellipse(742, 492, 20, 13, (255, 252, 242))
    line(742, 526, 742, 544, 7, (70, 58, 62))
    line(742, 544, 708, 534, 7, (70, 58, 62))
    line(742, 544, 778, 534, 7, (70, 58, 62))
    for dy in (-18, 4, 26):
        line(640, 512 + dy, 520, 492 + dy, 5, (250, 248, 240), 0.9)
        line(844, 512 + dy, 964, 492 + dy, 5, (250, 248, 240), 0.9)
    ring(742, 252, 104, 26, 9, (250, 204, 84), 0.95)

    # Deterministic grain and vignette for a painted finish.
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            n = hash_noise(x, y)
            d = math.hypot(x - 512, y - 512) / 724
            shade = int(26 * d * d)
            for c in range(3):
                PX[i + c] = max(0, min(255, PX[i + c] + n - shade))


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(PX[y * W * 3:(y + 1) * W * 3])

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def main():
    scene()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes())
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
