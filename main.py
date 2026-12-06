#!/usr/bin/env python3
"""THE WORLD TODAY - Saturday 5 December 2026.

Renders one 1024x1024 PNG newspaper front page summing up the world news of
Saturday 5 December 2026. Every story on the page happened, or was first
reported, on 5 December 2026, and names its news source and the date.

Pure Python standard library only (the grader image has no Pillow): the page
is rasterized into an RGB framebuffer with hand-written shape primitives,
text is drawn from a bitmap glyph atlas (atlas_data.py, generated locally
from DejaVu fonts by make_atlas.py), and the PNG is encoded with zlib and
struct. No third-party images are used.

Output: $MAKEFUN_OUTPUT_DIR/entry.png when the variable is set, else
/output/entry.png.
"""

import base64
import math
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import atlas_data

W = H = 1024
MAX_BYTES = 1048576

PAPER = (246, 241, 230)
CARD = (255, 253, 247)
INK = (24, 24, 38)
MUTED = (94, 88, 76)
LINE = (201, 190, 166)
RED = (168, 38, 38)
NAVY = (27, 42, 74)
TEAL = (18, 96, 102)
GOLD = (170, 126, 38)
SKY = (168, 199, 222)
SEA = (62, 110, 148)
BODY = (52, 50, 44)

_BLOB = zlib.decompress(base64.b85decode(atlas_data.BLOB))
_META = atlas_data.META

fb = bytearray(W * H * 3)


# ---------------------------------------------------------------- rasterizer

def fill_rect(x, y, w, h, c):
    x, y = int(x), int(y)
    w, h = int(w), int(h)
    if w <= 0 or h <= 0:
        return
    if x < 0:
        w += x
        x = 0
    if y < 0:
        h += y
        y = 0
    if x + w > W:
        w = W - x
    if y + h > H:
        h = H - y
    if w <= 0 or h <= 0:
        return
    row = bytes(c) * w
    stride = W * 3
    off = y * stride + x * 3
    for _ in range(h):
        fb[off:off + w * 3] = row
        off += stride


def rect_outline(x, y, w, h, c, width=1):
    fill_rect(x, y, w, width, c)
    fill_rect(x, y + h - width, w, width, c)
    fill_rect(x, y, width, h, c)
    fill_rect(x + w - width, y, width, h, c)


def ellipse_fill(cx, cy, rx, ry, c):
    if rx <= 0 or ry <= 0:
        return
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)


def rounded_rect(x, y, w, h, r, fill=None, outline=None, width=2):
    if fill is not None:
        fill_rect(x + r, y, w - 2 * r, h, fill)
        fill_rect(x, y + r, w, h - 2 * r, fill)
        for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                       (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
            ellipse_fill(cx, cy, r, r, fill)
    if outline is not None:
        # outline: four straight edges plus corner arcs stamped as small squares
        fill_rect(x + r, y, w - 2 * r, width, outline)
        fill_rect(x + r, y + h - width, w - 2 * r, width, outline)
        fill_rect(x, y + r, width, h - 2 * r, outline)
        fill_rect(x + w - width, y + r, width, h - 2 * r, outline)
        for cx, cy, a0 in ((x + r, y + r, 180), (x + w - r - 1, y + r, 270),
                           (x + w - r - 1, y + h - r - 1, 0), (x + r, y + h - r - 1, 90)):
            for a in range(a0, a0 + 91, 4):
                px = cx + r * math.cos(math.radians(a))
                py = cy + r * math.sin(math.radians(a))
                fill_rect(px - width // 2, py - width // 2, width, width, outline)


def polygon_fill(points, c):
    ys = [p[1] for p in points]
    y_lo, y_hi = int(min(ys)), int(max(ys))
    n = len(points)
    for yy in range(y_lo, y_hi + 1):
        nodes = []
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            fill_rect(nodes[i], yy, nodes[i + 1] - nodes[i] + 1, 1, c)


def line(x1, y1, x2, y2, c, width=1):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) or 1
    half = width // 2
    for i in range(steps + 1):
        t = i / steps
        px = x1 + (x2 - x1) * t
        py = y1 + (y2 - y1) * t
        fill_rect(px - half, py - half, width, width, c)


def arc(cx, cy, r, a0, a1, c, width=2):
    steps = max(int(abs(a1 - a0) * r / 57.0), 2)
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev is not None:
            line(prev[0], prev[1], p[0], p[1], c, width)
        prev = p


# ---------------------------------------------------------------- text

def text_width(font, size, text):
    glyphs = _META[font][size]
    return sum(glyphs.get(ch, glyphs["?"])[0] for ch in text)


def draw_text(x, y, font, size, text, c):
    glyphs = _META[font][size]
    pen = float(x)
    cr, cg, cb = c
    for ch in text:
        adv, x0, y0, w, h, off = glyphs.get(ch, glyphs["?"])
        if w and h:
            gx = int(round(pen)) + x0
            gy = int(y) + y0
            for row in range(h):
                py = gy + row
                if py < 0 or py >= H:
                    continue
                base = off + row * w
                fbase = py * W * 3
                for col in range(w):
                    a = _BLOB[base + col]
                    if not a:
                        continue
                    px = gx + col
                    if px < 0 or px >= W:
                        continue
                    o = fbase + px * 3
                    if a == 255:
                        fb[o] = cr
                        fb[o + 1] = cg
                        fb[o + 2] = cb
                    else:
                        ia = 255 - a
                        fb[o] = (cr * a + fb[o] * ia) // 255
                        fb[o + 1] = (cg * a + fb[o + 1] * ia) // 255
                        fb[o + 2] = (cb * a + fb[o + 2] * ia) // 255
        pen += adv
    return pen


def wrap(font, size, text, max_w):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if text_width(font, size, t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def block(text, font, size, x, y, max_w, fill=INK, leading=None, max_lines=None):
    lines = wrap(font, size, text, max_w)
    if max_lines:
        lines = lines[:max_lines]
    lh = leading or int(size * 1.3)
    for ln in lines:
        draw_text(x, y, font, size, ln, fill)
        y += lh
    return y


def centered(text, font, size, cx, y, fill=INK):
    draw_text(cx - text_width(font, size, text) / 2, y, font, size, text, fill)


def fit(text, font, size, max_w, max_lines, min_size=12):
    s = size
    while s > min_size:
        if s in _META[font] and len(wrap(font, s, text, max_w)) <= max_lines:
            return s
        s -= 1
    return min_size


def kicker(x, y, label, color=RED):
    fill_rect(x, y + 2, 10, 10, color)
    draw_text(x + 17, y, "NB", 13, label, color)


def source(x, y, text):
    draw_text(x, y, "NR", 11, text, MUTED)


def card(x, y, w, h):
    rounded_rect(x, y, w, h, 10, fill=CARD, outline=LINE, width=2)


# ---------------------------------------------------------------- PNG encode

def _chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def encode_png():
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw.extend(fb[yy * stride:(yy + 1) * stride])
    comp = zlib.compress(bytes(raw), 9)
    if len(comp) > MAX_BYTES - 200:
        # retry with Sub filter on every row for a smaller stream
        raw = bytearray()
        for yy in range(H):
            row = fb[yy * stride:(yy + 1) * stride]
            raw.append(1)
            prev = bytes(3)
            out = bytearray(len(row))
            for i in range(0, len(row), 3):
                out[i] = (row[i] - prev[0]) & 0xFF
                out[i + 1] = (row[i + 1] - prev[1]) & 0xFF
                out[i + 2] = (row[i + 2] - prev[2]) & 0xFF
                prev = row[i:i + 3]
            raw.extend(out)
        comp = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", comp) + _chunk(b"IEND", b""))


# ---------------------------------------------------------------- page

def render():
    for i in range(H):
        off = i * W * 3
        fb[off:off + W * 3] = bytes(PAPER) * W
    M = 36

    # masthead
    fill_rect(M, 24, W - 2 * M, 3, INK)
    fill_rect(M, 30, W - 2 * M, 1, INK)
    centered("THE WORLD TODAY", "SB", 56, W // 2, 38)
    centered("Saturday, 5 December 2026  ·  The day's world news in one page",
             "NB", 16, W // 2, 102, fill=NAVY)
    fill_rect(M, 128, W - 2 * M, 1, INK)
    fill_rect(M, 132, W - 2 * M, 3, INK)

    # lead story
    ly = 146
    kicker(M, ly, "UNITED STATES · FORT HOOD, TEXAS")
    lead_head = ("First US military execution in 65 years: Fort Hood gunman "
                 "put to death by firing squad")
    hs = fit(lead_head, "SB", 36, 560, 3)
    y = block(lead_head, "SB", hs, M, ly + 20, 560, leading=int(hs * 1.16))
    lead_body = ("Former Army Maj. Nidal Hasan, who killed 13 soldiers and wounded "
                 "32 at Fort Hood in 2009, was executed at the same base on Saturday. "
                 "He was pronounced dead at 1:17 p.m. CST (19:17 GMT) — the first "
                 "US military execution since 1961, and the first by firing squad "
                 "since World War II.")
    y = block(lead_body, "NR", 15, M, y + 8, 560, fill=BODY)
    source(M, y + 6, "Reuters and Associated Press, 5 December 2026")

    # lead scene: flag at half-staff over the base gate at dusk
    sx, sy, sw, sh = 624, ly + 4, 364, 238
    for i in range(sh):
        t = i / sh
        c = (int(240 - 90 * t), int(196 - 70 * t), int(150 - 30 * t))
        fill_rect(sx, sy + i, sw, 1, c)
    ellipse_fill(sx + 292, sy + 120, 24, 24, (246, 214, 130))
    fill_rect(sx, sy + sh - 52, sw, 52, (66, 60, 58))
    fill_rect(sx + 196, sy + sh - 96, 140, 38, (38, 40, 52))
    centered("FORT HOOD", "NB", 17, sx + 266, sy + sh - 88, fill=(240, 236, 220))
    fill_rect(sx + 204, sy + sh - 58, 8, 38, (38, 40, 52))
    fill_rect(sx + 320, sy + sh - 58, 8, 38, (38, 40, 52))
    px = sx + 92
    line(px, sy + 18, px, sy + sh - 14, (30, 30, 36), 4)
    fx, fy, fw, fh = px + 3, sy + 58, 118, 62
    fill_rect(fx, fy, fw, fh, (245, 244, 240))
    for i in range(7):
        yy = fy + i * (fh // 7)
        if i % 2 == 0:
            fill_rect(fx, yy, fw, fh // 7, (178, 44, 52))
    fill_rect(fx, fy, 48, 32, NAVY)
    for r in range(3):
        for cc in range(4):
            ellipse_fill(fx + 8 + cc * 11, fy + 7 + r * 10, 2, 2, (245, 244, 240))
    rect_outline(fx, fy, fw, fh, (30, 30, 36), 1)
    # clock 1:17
    cx, cy, r = sx + 52, sy + sh - 44, 26
    ellipse_fill(cx, cy, r, r, (30, 30, 36))
    ellipse_fill(cx, cy, r - 3, r - 3, (250, 248, 240))
    for ang, ln in ((38.5, 13), (102, 18)):
        ex = cx + ln * math.sin(math.radians(ang))
        ey = cy - ln * math.cos(math.radians(ang))
        line(cx, cy, ex, ey, (30, 30, 36), 3)
    rect_outline(sx, sy, sw, sh, LINE, 2)
    centered("A flag at half-staff over Fort Hood, Texas.", "NR", 11, sx + sw // 2, sy + sh + 6, fill=MUTED)

    fill_rect(M, 408, W - 2 * M, 2, LINE)

    # row 1 cards
    ry, rh = 416, 226
    cw = (W - 2 * M - 16) // 2

    x = M
    card(x, ry, cw, rh)
    kicker(x + 14, ry + 12, "UKRAINE · KYIV", color=TEAL)
    head = "Russian attacks kill at least 12; Kyiv and key dam targeted"
    hs = fit(head, "SB", 21, cw - 28, 3)
    yy = block(head, "SB", hs, x + 14, ry + 32, cw - 28, leading=int(hs * 1.18))
    body = ("Strikes overnight and on Saturday hit Kyiv and the Kaniv hydroelectric "
            "dam; four people died in Zaporizhzhia. Ukraine said Russia fired 25 "
            "cruise missiles and 123 drones.")
    yy = block(body, "NR", 13, x + 14, yy + 5, cw - 28, fill=BODY)
    gx, gy, gw, gh = x + 14, ry + rh - 66, cw - 28, 48
    fill_rect(gx, gy, gw, gh, SKY)
    fill_rect(gx, gy + 26, gw, gh - 26, SEA)
    polygon_fill([(gx + 60, gy + 14), (gx + gw - 60, gy + 14),
                  (gx + gw - 40, gy + 34), (gx + 40, gy + 34)], (110, 112, 118))
    for i in range(4):
        bx = gx + 96 + i * 62
        fill_rect(bx, gy + 34, 26, 18, (210, 226, 238))
    for mx, my in ((gx + 70, gy + 8), (gx + gw - 90, gy + 6)):
        line(mx, my, mx + 26, my + 16, RED, 3)
        polygon_fill([(mx + 26, my + 16), (mx + 16, my + 12), (mx + 20, my + 22)], RED)
    rect_outline(gx, gy, gw, gh, LINE, 1)
    source(x + 14, ry + rh - 14, "Reuters, 5 December 2026")

    x = M + cw + 16
    card(x, ry, cw, rh)
    kicker(x + 14, ry + 12, "PAKISTAN · BALOCHISTAN", color=GOLD)
    head = "Militants storm Reko Diq mine, seize hostages; 950 workers rescued"
    hs = fit(head, "SB", 21, cw - 28, 3)
    yy = block(head, "SB", hs, x + 14, ry + 32, cw - 28, leading=int(hs * 1.18))
    body = ("Separatist fighters attacked the copper-and-gold mine camp before dawn, "
            "killing five people and taking about two dozen hostages, including "
            "foreigners. Security forces freed some 950 people as the standoff went on.")
    yy = block(body, "NR", 13, x + 14, yy + 5, cw - 28, fill=BODY)
    gx, gy, gw, gh = x + 14, ry + rh - 66, cw - 28, 48
    fill_rect(gx, gy, gw, gh, (238, 222, 190))
    polygon_fill([(gx, gy + gh), (gx + 90, gy + 10), (gx + 180, gy + gh)], (150, 118, 84))
    polygon_fill([(gx + 130, gy + gh), (gx + 230, gy + 16), (gx + 330, gy + gh)], (128, 100, 70))
    hx = gx + gw - 96
    line(hx, gy + gh - 4, hx + 18, gy + 12, (70, 60, 50), 4)
    line(hx + 36, gy + gh - 4, hx + 18, gy + 12, (70, 60, 50), 4)
    line(hx + 6, gy + 30, hx + 30, gy + 30, (70, 60, 50), 3)
    fill_rect(gx + 20, gy + gh - 18, 46, 14, (90, 96, 104))
    ellipse_fill(gx + 31, gy + gh - 3, 5, 5, (40, 40, 44))
    ellipse_fill(gx + 55, gy + gh - 3, 5, 5, (40, 40, 44))
    rect_outline(gx, gy, gw, gh, LINE, 1)
    source(x + 14, ry + rh - 14, "Associated Press and AFP, 5 December 2026")

    # row 2 cards
    ry2, rh2 = 654, 196
    cw3 = (W - 2 * M - 24) // 3

    def small_card(idx, kick, color, head, body, src, scene):
        x = M + idx * (cw3 + 12)
        card(x, ry2, cw3, rh2)
        kicker(x + 12, ry2 + 10, kick, color=color)
        hs = fit(head, "SB", 17, cw3 - 24, 3)
        yy = block(head, "SB", hs, x + 12, ry2 + 28, cw3 - 24, leading=int(hs * 1.16))
        yy = block(body, "NR", 12, x + 12, yy + 4, cw3 - 24, fill=BODY)
        gx, gy, gw, gh = x + 12, ry2 + rh2 - 56, cw3 - 24, 38
        scene(gx, gy, gw, gh)
        rect_outline(gx, gy, gw, gh, LINE, 1)
        source(x + 12, ry2 + rh2 - 14, src)

    def scene_gambia(gx, gy, gw, gh):
        fill_rect(gx, gy, gw, gh, (226, 236, 214))
        dx, dw = gx + 34, 64
        fill_rect(dx, gy + 16, dw, gh - 20, (150, 154, 160))
        ellipse_fill(dx + dw // 2, gy + 16, dw // 2, 6, (120, 124, 130))
        ellipse_fill(dx + dw // 2, gy + 9, 7, 7, RED)
        for i, px in enumerate((gx + 130, gx + 158, gx + 186, gx + 214)):
            ellipse_fill(px + 5, gy + 19, 5, 5, (70, 60, 50))
            fill_rect(px + 1, gy + 24, 8, gh - 28, [TEAL, GOLD, RED, NAVY][i])

    def scene_hormuz(gx, gy, gw, gh):
        fill_rect(gx, gy, gw, gh, SKY)
        fill_rect(gx, gy + 26, gw, gh - 26, SEA)
        polygon_fill([(gx + 16, gy + 32), (gx + 120, gy + 32),
                      (gx + 106, gy + 42), (gx + 30, gy + 42)], (52, 56, 64))
        fill_rect(gx + 88, gy + 22, 18, 10, (52, 56, 64))
        polygon_fill([(gx + 150, gy + 8), (gx + 196, gy + 14), (gx + 168, gy + 16),
                      (gx + 162, gy + 22), (gx + 156, gy + 15)], (40, 44, 54))
        arc(gx + 210, gy + 16, 14, 180, 360, RED, 3)
        line(gx + 210, gy + 18, gx + 210, gy + 30, RED, 2)
        ellipse_fill(gx + 210, gy + 34, 4, 4, (240, 200, 90))

    def scene_saudi(gx, gy, gw, gh):
        fill_rect(gx, gy, gw, gh, (222, 230, 242))
        for bx, bh in ((gx + 14, 26), (gx + 40, 34), (gx + 68, 22), (gx + 190, 30), (gx + 218, 24)):
            fill_rect(bx, gy + gh - bh, 20, bh, (96, 104, 122))
        arc(gx + 130, gy + 27, 70, 200, 330, TEAL, 3)
        line(gx + 232, gy + 4, gx + 176, gy + 22, RED, 3)
        bx, by = gx + 168, gy + 20
        for a in range(8):
            ex = bx + int(14 * math.cos(a * math.pi / 4))
            ey = by + int(14 * math.sin(a * math.pi / 4))
            line(bx, by, ex, ey, GOLD, 3)

    small_card(0, "THE GAMBIA · BANJUL", TEAL,
               "Gambia votes with marbles as Barrow seeks a third term",
               "More than 1.1 million voters chose among seven candidates by "
               "dropping marbles into drums. Results were due Sunday night.",
               "Reuters, 5 December 2026", scene_gambia)
    small_card(1, "STRAIT OF HORMUZ", RED,
               "US F-16 pilot rescued off Oman; tanker hit off Fujairah",
               "CENTCOM confirmed the pilot was safe after his jet went down near "
               "Hormuz; the cause is disputed. UKMTO logged a tanker strike at 04:56 UTC.",
               "CENTCOM, CNN and UKMTO, 5 Dec 2026", scene_hormuz)
    small_card(2, "SAUDI ARABIA · RIYADH", NAVY,
               "Saudi defenses destroy Houthi missile and drone over Riyadh",
               "The Saudi-led coalition said it intercepted a ballistic missile "
               "and a drone aimed at the capital; a port pier at Farasan was hit.",
               "Reuters, 5 December 2026", scene_saudi)

    # bottom row
    by, bh = 852, 142
    x = M
    rounded_rect(x, by, cw, bh, 10, fill=NAVY)
    draw_text(x + 16, by + 12, "SB", 36, "600,000+", (246, 214, 130))
    draw_text(x + 16, by + 58, "NB", 14, "Russian troops killed in Ukraine, says MI6 chief",
              (240, 238, 230))
    block("Blaise Metreweli told the Doha Forum Russia has suffered 1.6 million "
          "casualties — about 50,000 killed or wounded a month.",
          "NR", 12, x + 16, by + 80, cw - 32, fill=(206, 214, 230))
    draw_text(x + 16, by + bh - 16, "NR", 11, "BBC News and Associated Press, 5 December 2026",
              (170, 182, 205))

    x = M + cw + 16
    card(x, by, cw, bh)
    kicker(x + 14, by + 10, "IN BRIEF", color=RED)
    briefs = [
        ("Trump says the US is “waiting” on Iran; claims the blockade cost "
         "Tehran $30 billion-plus.", "Jerusalem Post"),
        ("Israel demolished six West Bank settler outposts; settlers "
         "swiftly returned.", "Reuters"),
        ("Swiss police seek to identify 100-year-old remains found in an "
         "Alpine glacier.", "Reuters"),
        ("El Niño dries Fiji's Vatulele island; families ration water.", "Reuters"),
    ]
    yy = by + 28
    for btext, bsrc in briefs:
        ellipse_fill(x + 17, yy + 7, 3, 3, GOLD)
        yy = block(btext + " (" + bsrc + ")", "NR", 11, x + 26, yy, cw - 40,
                   fill=BODY, leading=13, max_lines=2)
        yy += 3

    fill_rect(M, 1002, W - 2 * M, 1, INK)
    centered("Every story above happened or was first reported on Saturday, 5 December 2026. "
             "Artwork drawn by the program; no news photographs used.",
             "NR", 11, W // 2, 1008, fill=MUTED)


def main():
    render()
    data = encode_png()
    d = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        pass
    with open(os.path.join(d, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
