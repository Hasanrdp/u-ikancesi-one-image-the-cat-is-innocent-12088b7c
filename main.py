"""The Cat Is Innocent: a serene cat, a tipped flowerpot, and a shadow
that is still mid-swat. Pure-stdlib flat-poster PNG, 1024x1024."""

import hashlib
import math
import os
import struct
import zlib

EXPECTED_SHA256 = "21e4edf50bd37856242ed948ccd4ee36b6dd6565c0e7bea9356f670bae841390"
EXPECTED_BYTES = 20657

W = H = 1024
px = bytearray(W * H * 3)
mask = bytearray(W * H)   # while MASKING, spans stamp here instead of px
MASKING = False

CREAM = (246, 231, 206)
ARCH = (242, 200, 148)
FLOOR = (23, 94, 99)
FLOOR_D = (16, 72, 78)
SHADOW = (38, 74, 84)
ORANGE = (232, 130, 58)
ORANGE_D = (198, 96, 36)
CREAM_FUR = (253, 240, 220)
PINK = (244, 150, 150)
INK = (52, 38, 32)
TERRA = (190, 92, 58)
TERRA_D = (158, 70, 42)
SOIL = (84, 58, 40)
LEAF = (74, 150, 84)
LEAF_D = (52, 118, 64)
WHITE = (255, 252, 244)
GOLD = (246, 190, 64)


def put(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i:i + 3] = bytes(color)
        else:
            for k in range(3):
                px[i + k] = int(px[i + k] * (1 - alpha) + color[k] * alpha)


def span(y, x0, x1, color, alpha=1.0):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(math.ceil(x0)))
    x1 = min(W - 1, int(math.floor(x1)))
    if x1 < x0:
        return
    if MASKING:
        mask[y * W + x0:y * W + x1 + 1] = b"\x01" * (x1 - x0 + 1)
        return
    if alpha >= 1.0:
        i = (y * W + x0) * 3
        px[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)
    else:
        for x in range(x0, x1 + 1):
            put(x, y, color, alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], color, alpha)


def rot_ellipse(cx, cy, rx, ry, deg, color, alpha=1.0):
    a = math.radians(deg)
    pts = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + ex * math.cos(a) - ey * math.sin(a),
                    cy + ex * math.sin(a) + ey * math.cos(a)))
    poly(pts, color, alpha)


def stroke(points, width, color, alpha=1.0):
    r = width / 2
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        steps = max(1, int(math.hypot(x2 - x1, y2 - y1) / max(2.0, r / 2)))
        for s in range(steps + 1):
            t = s / steps
            ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, color, alpha=1.0):
    pts = []
    for i in range(41):
        t = math.radians(a0 + (a1 - a0) * i / 40)
        pts.append((cx + rx * math.cos(t), cy + ry * math.sin(t)))
    stroke(pts, width, color, alpha)


def room():
    rect(0, 0, W - 1, 758, CREAM)
    rect(0, 759, W - 1, H - 1, FLOOR)
    rect(0, 744, W - 1, 758, ARCH)
    for i in range(6):  # floor boards
        rect(0, 800 + i * 42, W - 1, 803 + i * 42, FLOOR_D)
    ellipse(345, 470, 320, 360, ARCH)          # warm arch behind the cat
    rect(25, 470, 665, 758, ARCH)
    ellipse(345, 930, 250, 42, FLOOR_D, 0.55)  # ground shadow
    ellipse(800, 922, 185, 34, FLOOR_D, 0.55)


def guilty_shadow():
    """The wall shadow re-enacts the crime the cat is denying.
    Stamped into a mask first so overlaps stay one flat shadow tone."""
    global MASKING
    MASKING = True
    rot_ellipse(730, 285, 200, 88, -14, SHADOW)           # arched body
    ellipse(558, 228, 80, 76, SHADOW)                     # head, lowered
    poly([(512, 196), (492, 122), (556, 166)], SHADOW)    # ears, flattened back
    poly([(562, 162), (612, 108), (626, 194)], SHADOW)
    arc(912, 240, 92, 148, -70, 135, 42, SHADOW)          # tail lashing up
    stroke([(620, 335), (700, 445), (768, 512)], 48, SHADOW)  # swatting leg
    ellipse(782, 524, 42, 30, SHADOW)                     # paw, mid-swat
    stroke([(815, 350), (852, 512)], 54, SHADOW)          # hind leg
    ellipse(860, 532, 50, 28, SHADOW)
    stroke([(600, 338), (592, 512)], 46, SHADOW)          # planted front leg
    ellipse(596, 530, 48, 27, SHADOW)
    MASKING = False
    for i, m in enumerate(mask):
        if m:
            j = i * 3
            for k in range(3):
                px[j + k] = int(px[j + k] * 0.22 + SHADOW[k] * 0.78)


def cat():
    # tail wrapped neatly around the feet, tip in front
    arc(350, 838, 215, 92, 15, 345, 54, ORANGE_D)   # tail, darker than body
    for ang in (200, 245, 290, 330):
        t = math.radians(ang)
        x, y = 350 + 215 * math.cos(t), 838 + 92 * math.sin(t)
        stroke([(x - 8, y - 22), (x + 8, y + 22)], 15, ORANGE)
    ellipse(350, 792, 192, 148, ORANGE)        # haunches
    ellipse(350, 648, 142, 196, ORANGE)        # upright body
    ellipse(350, 660, 66, 104, CREAM_FUR)      # chest
    for sx in (304, 396):                      # front legs, perfectly parallel
        ellipse(sx, 792, 34, 108, (240, 150, 82))
        stroke([(sx - 34, 716), (sx - 34, 862)], 6, ORANGE_D, 0.65)
        stroke([(sx + 34, 716), (sx + 34, 862)], 6, ORANGE_D, 0.65)
        ellipse(sx, 898, 42, 28, CREAM_FUR)    # paws together
        stroke([(sx - 13, 888), (sx - 13, 904)], 5, ORANGE_D)
        stroke([(sx + 13, 888), (sx + 13, 904)], 5, ORANGE_D)
    ellipse(408, 904, 15, 10, SOIL, 0.85)      # soil smudge on the guilty paw
    ellipse(424, 892, 8, 6, SOIL, 0.85)
    poly([(248, 330), (228, 178), (352, 272)], ORANGE)   # ears
    poly([(452, 330), (472, 178), (348, 272)], ORANGE)
    poly([(262, 308), (252, 216), (330, 272)], PINK)
    poly([(438, 308), (448, 216), (370, 272)], PINK)
    ellipse(350, 402, 140, 132, ORANGE)        # head
    for dx in (-46, 0, 46):                    # forehead stripes
        stroke([(350 + dx, 282), (350 + dx, 318)], 13, ORANGE_D)
    for sx, sgn in ((228, -1), (472, 1)):      # cheek stripes
        stroke([(sx, 420), (sx + 42 * sgn, 432)], 11, ORANGE_D)
        stroke([(sx + 6 * sgn, 462), (sx + 44 * sgn, 462)], 11, ORANGE_D)
    ellipse(350, 462, 72, 52, CREAM_FUR)       # muzzle
    arc(288, 398, 34, 26, 15, 165, 11, INK)    # closed, serene eyes
    arc(412, 398, 34, 26, 15, 165, 11, INK)
    poly([(332, 438), (368, 438), (350, 460)], PINK)     # nose
    arc(332, 458, 20, 16, 20, 140, 7, INK)     # small blameless smile
    arc(368, 458, 20, 16, 40, 160, 7, INK)
    ellipse(262, 452, 26, 15, PINK, 0.55)      # blush
    ellipse(438, 452, 26, 15, PINK, 0.55)
    for sgn in (-1, 1):                        # whiskers
        for dy, tilt in ((-16, -26), (2, 0), (20, 26)):
            stroke([(350 + 58 * sgn, 452 + dy),
                    (350 + 168 * sgn, 452 + dy + tilt)], 5, INK, 0.75)


def evidence():
    # soil spill and a short trail of pawprints toward the cat
    ellipse(758, 898, 138, 40, SOIL)
    ellipse(682, 914, 76, 24, SOIL)
    for x, y, s in ((588, 952, 16), (528, 932, 15)):
        ellipse(x, y, s, s * 0.8, SOIL)
        for dx in (-s, 0, s):
            ellipse(x + dx * 0.8, y - s * 0.95, s * 0.36, s * 0.44, SOIL)
    # the flowerpot, on its side, mouth toward the cat
    poly([(760, 788), (902, 822), (884, 918), (752, 884)], TERRA)
    rot_ellipse(756, 836, 30, 58, 12, TERRA_D)       # rim
    rot_ellipse(748, 836, 20, 44, 12, SOIL)          # soil inside the mouth
    stroke([(782, 812), (872, 842)], 10, TERRA_D)    # pot band
    # the plant, sprawled but unharmed, one daisy still on it
    stroke([(742, 830), (668, 792), (612, 806)], 11, LEAF_D)
    for cx, cy, deg in ((676, 764, -38), (716, 800, 24), (640, 838, -12),
                         (700, 742, -64)):
        rot_ellipse(cx, cy, 52, 21, deg, LEAF)
    for i in range(8):
        t = 2 * math.pi * i / 8
        ellipse(598 + 30 * math.cos(t), 800 + 30 * math.sin(t), 21, 21, WHITE)
    ellipse(598, 800, 19, 19, GOLD)
    for x, y in ((700, 884), (806, 934), (640, 866), (872, 896)):
        ellipse(x, y, 9, 7, SOIL)


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    room()
    guilty_shadow()
    cat()
    evidence()
    data = png_bytes()
    assert len(data) == EXPECTED_BYTES, len(data)
    assert hashlib.sha256(data).hexdigest() == EXPECTED_SHA256
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    with open(out, "wb") as f:
        f.write(data)
    print(out, len(data))


if __name__ == "__main__":
    main()
