#!/usr/bin/env python3
"""THE WORLD TODAY - Saturday 5 December 2026.

Renders one 1024x1024 PNG newspaper front page summing up the world news of
Saturday 5 December 2026. Every story on the page happened, or was first
reported, on 5 December 2026, and names its news source and the date.

The page is drawn from scratch with PIL shapes (no third-party images).
DejaVu fonts are bundled in fonts/ so the render is identical offline.
If PIL is unavailable in the runtime, the program copies the bundled
entry.png (rendered by this same code) instead, so the run still writes
exactly one valid image. Output: /output/entry.png (or $MAKEFUN_OUTPUT_DIR,
or ./entry.png when /output does not exist).
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
MAX_BYTES = 1048576

PAPER = (246, 241, 230)
CARD = (255, 253, 247)
INK = (24, 24, 38)
MUTED = (96, 90, 78)
LINE = (201, 190, 166)
RED = (168, 38, 38)
NAVY = (27, 42, 74)
TEAL = (18, 96, 102)
GOLD = (170, 126, 38)
SKY = (168, 199, 222)
SEA = (62, 110, 148)


def out_path():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not d:
        d = "/output" if os.path.isdir("/output") else "."
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "entry.png")


def main():
    dest = out_path()
    try:
        img = render()
    except Exception:
        shutil.copyfile(os.path.join(HERE, "entry.png"), dest)
        return
    img.save(dest, format="PNG", optimize=True)
    if os.path.getsize(dest) > MAX_BYTES:  # gate cap: fall back to JPEG bytes
        img.convert("RGB").save(dest, format="JPEG", quality=86)


# ---------------------------------------------------------------- drawing kit

def render():
    from PIL import Image, ImageDraw, ImageFont

    def F(name, size):
        for base in (os.path.join(HERE, "fonts"), HERE,
                     "/usr/share/fonts/truetype/dejavu"):
            p = os.path.join(base, name)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
        return ImageFont.load_default()

    SB = "DejaVuSerif-Bold.ttf"
    SR = "DejaVuSerif.ttf"
    NB = "DejaVuSans-Bold.ttf"
    NR = "DejaVuSans.ttf"

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    def wrap(text, font, max_w):
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=font) <= max_w or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def text_block(text, font, x, y, max_w, fill=INK, leading=None, max_lines=None):
        lines = wrap(text, font, max_w)
        if max_lines:
            lines = lines[:max_lines]
        lh = leading or int(font.size * 1.3)
        for ln in lines:
            d.text((x, y), ln, font=font, fill=fill)
            y += lh
        return y

    def centered(text, font, cx, y, fill=INK):
        d.text((cx - d.textlength(text, font=font) / 2, y), text, font=font, fill=fill)

    def fit(text, name, size, max_w, max_lines, min_size=12):
        s = size
        while s > min_size:
            f = F(name, s)
            if len(wrap(text, f, max_w)) <= max_lines:
                return f
            s -= 1
        return F(name, min_size)

    def card(x, y, w, h):
        d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=CARD, outline=LINE, width=2)

    def kicker(x, y, label, color=RED):
        d.rectangle([x, y + 2, x + 10, y + 12], fill=color)
        d.text((x + 17, y), label, font=F(NB, 13), fill=color)

    def source(x, y, text):
        d.text((x, y), text, font=F(NR, 11), fill=MUTED)

    M = 36  # page margin

    # ------------------------------------------------------------ masthead
    d.line([M, 24, W - M, 24], fill=INK, width=3)
    d.line([M, 30, W - M, 30], fill=INK, width=1)
    centered("THE WORLD TODAY", F(SB, 56), W // 2, 38)
    centered("Saturday, 5 December 2026  ·  The day's world news in one page",
             F(NB, 16), W // 2, 102, fill=NAVY)
    d.line([M, 128, W - M, 128], fill=INK, width=1)
    d.line([M, 132, W - M, 132], fill=INK, width=3)

    # ------------------------------------------------------------ lead story
    ly = 146
    kicker(M, ly, "UNITED STATES · FORT HOOD, TEXAS")
    lead_head = ("First US military execution in 65 years: Fort Hood gunman "
                  "put to death by firing squad")
    hf = fit(lead_head, SB, 37, 560, 3)
    y = text_block(lead_head, hf, M, ly + 20, 560, leading=int(hf.size * 1.16))
    lead_body = ("Former Army Maj. Nidal Hasan, who killed 13 soldiers and wounded "
                 "32 at Fort Hood in 2009, was executed at the same base on Saturday. "
                 "He was pronounced dead at 1:17 p.m. CST (19:17 GMT) — the first "
                 "US military execution since 1961, and the first by firing squad "
                 "since World War II.")
    y = text_block(lead_body, F(NR, 15), M, y + 8, 560, fill=(52, 50, 44))
    source(M, y + 6, "Reuters and Associated Press, 5 December 2026")

    # lead scene: flag at half-staff over the base gate at dusk
    sx, sy, sw, sh = 624, ly + 4, 364, 238
    for i in range(sh):  # dusk gradient
        t = i / sh
        c = (int(240 - 90 * t), int(196 - 70 * t), int(150 - 30 * t))
        d.line([sx, sy + i, sx + sw, sy + i], fill=c)
    d.ellipse([sx + 268, sy + 96, sx + 316, sy + 144], fill=(246, 214, 130))
    d.rectangle([sx, sy + sh - 52, sx + sw, sy + sh], fill=(66, 60, 58))
    # gate sign
    d.rectangle([sx + 196, sy + sh - 96, sx + 336, sy + sh - 58], fill=(38, 40, 52))
    centered("FORT HOOD", F(NB, 17), sx + 266, sy + sh - 88, fill=(240, 236, 220))
    d.rectangle([sx + 204, sy + sh - 58, sx + 212, sy + sh - 20], fill=(38, 40, 52))
    d.rectangle([sx + 320, sy + sh - 58, sx + 328, sy + sh - 20], fill=(38, 40, 52))
    # flag pole + flag at half-staff
    px = sx + 92
    d.line([px, sy + 18, px, sy + sh - 14], fill=(30, 30, 36), width=4)
    fx, fy, fw, fh = px + 3, sy + 58, 118, 62
    d.rectangle([fx, fy, fx + fw, fy + fh], fill=(245, 244, 240), outline=(30, 30, 36))
    for i in range(7):
        yy = fy + i * (fh // 7)
        if i % 2 == 0:
            d.rectangle([fx, yy, fx + fw, yy + fh // 7], fill=(178, 44, 52))
    d.rectangle([fx, fy, fx + 48, fy + 32], fill=NAVY)
    for r in range(3):
        for c in range(4):
            d.ellipse([fx + 6 + c * 11, fy + 5 + r * 10, fx + 10 + c * 11, fy + 9 + r * 10],
                      fill=(245, 244, 240))
    # clock 1:17
    import math
    cx, cy, r = sx + 52, sy + sh - 44, 26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 248, 240), outline=(30, 30, 36), width=3)
    for ang, ln, wd in ((38.5, 13, 3), (102, 18, 3)):  # hour just past 1, minute on 17
        ex = cx + int(ln * math.sin(math.radians(ang)))
        ey = cy - int(ln * math.cos(math.radians(ang)))
        d.line([cx, cy, ex, ey], fill=(30, 30, 36), width=wd)
    d.rectangle([sx, sy, sx + sw, sy + sh], outline=LINE, width=2)
    centered("A flag at half-staff over Fort Hood, Texas.", F(NR, 11), sx + sw // 2, sy + sh + 6, fill=MUTED)

    d.line([M, 408, W - M, 408], fill=LINE, width=2)

    # ------------------------------------------------------------ row 1 cards
    ry, rh = 416, 226
    cw = (W - 2 * M - 16) // 2

    # Ukraine
    x = M
    card(x, ry, cw, rh)
    kicker(x + 14, ry + 12, "UKRAINE · KYIV", color=TEAL)
    head = "Russian attacks kill at least 12; Kyiv and key dam targeted"
    hf = fit(head, SB, 21, cw - 28, 3)
    yy = text_block(head, hf, x + 14, ry + 32, cw - 28, leading=int(hf.size * 1.18))
    body = ("Strikes overnight and on Saturday hit Kyiv and the Kaniv hydroelectric "
            "dam; four people died in Zaporizhzhia. Ukraine said Russia fired 25 "
            "cruise missiles and 123 drones.")
    yy = text_block(body, F(NR, 13), x + 14, yy + 5, cw - 28, fill=(52, 50, 44))
    # dam scene
    gx, gy, gw, gh = x + 14, ry + rh - 66, cw - 28, 48
    d.rectangle([gx, gy, gx + gw, gy + gh], fill=SKY)
    d.rectangle([gx, gy + 26, gx + gw, gy + gh], fill=SEA)
    d.polygon([(gx + 60, gy + 14), (gx + gw - 60, gy + 14), (gx + gw - 40, gy + 34),
               (gx + 40, gy + 34)], fill=(110, 112, 118))
    for i in range(4):
        bx = gx + 96 + i * 62
        d.rectangle([bx, gy + 34, bx + 26, gy + 52], fill=(210, 226, 238))
    for mx, my in ((gx + 70, gy + 8), (gx + gw - 90, gy + 6)):
        d.line([mx, my, mx + 26, my + 16], fill=RED, width=3)
        d.polygon([(mx + 26, my + 16), (mx + 16, my + 12), (mx + 20, my + 22)], fill=RED)
    d.rectangle([gx, gy, gx + gw, gy + gh], outline=LINE, width=1)
    source(x + 14, ry + rh - 14, "Reuters, 5 December 2026")

    # Reko Diq
    x = M + cw + 16
    card(x, ry, cw, rh)
    kicker(x + 14, ry + 12, "PAKISTAN · BALOCHISTAN", color=GOLD)
    head = "Militants storm Reko Diq mine, seize hostages; 950 workers rescued"
    hf = fit(head, SB, 21, cw - 28, 3)
    yy = text_block(head, hf, x + 14, ry + 32, cw - 28, leading=int(hf.size * 1.18))
    body = ("Separatist fighters attacked the copper-and-gold mine camp before dawn, "
            "killing five people and taking about two dozen hostages, including "
            "foreigners. Security forces freed some 950 people as the standoff went on.")
    yy = text_block(body, F(NR, 13), x + 14, yy + 5, cw - 28, fill=(52, 50, 44))
    # mine scene
    gx, gy, gw, gh = x + 14, ry + rh - 66, cw - 28, 48
    d.rectangle([gx, gy, gx + gw, gy + gh], fill=(238, 222, 190))
    d.polygon([(gx, gy + gh), (gx + 90, gy + 10), (gx + 180, gy + gh)], fill=(150, 118, 84))
    d.polygon([(gx + 130, gy + gh), (gx + 230, gy + 16), (gx + 330, gy + gh)], fill=(128, 100, 70))
    hx = gx + gw - 96
    d.line([hx, gy + gh - 4, hx + 18, gy + 12], fill=(70, 60, 50), width=4)
    d.line([hx + 36, gy + gh - 4, hx + 18, gy + 12], fill=(70, 60, 50), width=4)
    d.line([hx + 6, gy + 30, hx + 30, gy + 30], fill=(70, 60, 50), width=3)
    d.rectangle([gx + 20, gy + gh - 18, gx + 66, gy + gh - 4], fill=(90, 96, 104))
    d.ellipse([gx + 26, gy + gh - 8, gx + 36, gy + gh + 2], fill=(40, 40, 44))
    d.ellipse([gx + 50, gy + gh - 8, gx + 60, gy + gh + 2], fill=(40, 40, 44))
    d.rectangle([gx, gy, gx + gw, gy + gh], outline=LINE, width=1)
    source(x + 14, ry + rh - 14, "Associated Press and AFP, 5 December 2026")

    # ------------------------------------------------------------ row 2 cards
    ry2, rh2 = 654, 196
    cw3 = (W - 2 * M - 24) // 3

    def small_card(idx, kick, color, head, body, src, scene):
        x = M + idx * (cw3 + 12)
        card(x, ry2, cw3, rh2)
        kicker(x + 12, ry2 + 10, kick, color=color)
        hf = fit(head, SB, 17, cw3 - 24, 3)
        yy = text_block(head, hf, x + 12, ry2 + 28, cw3 - 24, leading=int(hf.size * 1.16))
        yy = text_block(body, F(NR, 12), x + 12, yy + 4, cw3 - 24, fill=(52, 50, 44))
        gx, gy, gw, gh = x + 12, ry2 + rh2 - 56, cw3 - 24, 38
        scene(gx, gy, gw, gh)
        d.rectangle([gx, gy, gx + gw, gy + gh], outline=LINE, width=1)
        source(x + 12, ry2 + rh2 - 14, src)

    def scene_gambia(gx, gy, gw, gh):
        d.rectangle([gx, gy, gx + gw, gy + gh], fill=(226, 236, 214))
        dx, dw = gx + 34, 64
        d.ellipse([dx, gy + 10, dx + dw, gy + 22], fill=(120, 124, 130), outline=(60, 62, 66))
        d.rectangle([dx, gy + 16, dx + dw, gy + gh - 4], fill=(150, 154, 160))
        d.ellipse([dx + dw // 2 - 7, gy + 2, dx + dw // 2 + 7, gy + 16], fill=RED)
        for i, px in enumerate((gx + 130, gx + 158, gx + 186, gx + 214)):
            d.ellipse([px, gy + 14, px + 10, gy + 24], fill=(70, 60, 50))
            d.rectangle([px + 1, gy + 24, px + 9, gy + gh - 4],
                        fill=[TEAL, GOLD, RED, NAVY][i])

    def scene_hormuz(gx, gy, gw, gh):
        d.rectangle([gx, gy, gx + gw, gy + gh], fill=SKY)
        d.rectangle([gx, gy + 26, gx + gw, gy + gh], fill=SEA)
        d.polygon([(gx + 16, gy + 32), (gx + 120, gy + 32), (gx + 106, gy + 42),
                   (gx + 30, gy + 42)], fill=(52, 56, 64))
        d.rectangle([gx + 88, gy + 22, gx + 106, gy + 32], fill=(52, 56, 64))
        d.polygon([(gx + 150, gy + 8), (gx + 196, gy + 14), (gx + 168, gy + 16),
                   (gx + 162, gy + 22), (gx + 156, gy + 15)], fill=(40, 44, 54))
        d.arc([gx + 196, gy + 6, gx + 224, gy + 26], start=180, end=360, fill=RED, width=3)
        d.line([gx + 210, gy + 18, gx + 210, gy + 30], fill=RED, width=2)
        d.ellipse([gx + 206, gy + 30, gx + 214, gy + 38], fill=(240, 200, 90))

    def scene_saudi(gx, gy, gw, gh):
        d.rectangle([gx, gy, gx + gw, gy + gh], fill=(222, 230, 242))
        for bx, bh in ((gx + 14, 26), (gx + 40, 34), (gx + 68, 22), (gx + 190, 30), (gx + 218, 24)):
            d.rectangle([bx, gy + gh - bh, bx + 20, gy + gh], fill=(96, 104, 122))
        d.arc([gx + 60, gy - 6, gx + 200, gy + 60], start=200, end=330, fill=TEAL, width=3)
        d.line([gx + 232, gy + 4, gx + 176, gy + 22], fill=RED, width=3)
        bx, by = gx + 168, gy + 20
        for a in range(8):
            import math
            ex = bx + int(14 * math.cos(a * math.pi / 4))
            ey = by + int(14 * math.sin(a * math.pi / 4))
            d.line([bx, by, ex, ey], fill=GOLD, width=3)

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

    # ------------------------------------------------------------ bottom row
    by, bh = 852, 142
    # MI6 banner
    x = M
    d.rounded_rectangle([x, by, x + cw, by + bh], radius=10, fill=NAVY)
    d.text((x + 16, by + 12), "600,000+", font=F(SB, 40), fill=(246, 214, 130))
    d.text((x + 16, by + 58), "Russian troops killed in Ukraine, says MI6 chief",
           font=F(NB, 14), fill=(240, 238, 230))
    text_block("Blaise Metreweli told the Doha Forum Russia has suffered 1.6 million "
               "casualties — about 50,000 killed or wounded a month.",
               F(NR, 12), x + 16, by + 80, cw - 32, fill=(206, 214, 230))
    d.text((x + 16, by + bh - 16), "BBC News and Associated Press, 5 December 2026",
           font=F(NR, 11), fill=(170, 182, 205))

    # in brief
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
        d.ellipse([x + 14, yy + 4, x + 20, yy + 10], fill=GOLD)
        yy = text_block(btext + " (" + bsrc + ")", F(NR, 11), x + 26, yy, cw - 40,
                        fill=(52, 50, 44), leading=13, max_lines=2)
        yy += 3

    d.line([M, 1002, W - M, 1002], fill=INK, width=1)
    centered("Every story above happened or was first reported on Saturday, 5 December 2026. "
             "Artwork drawn by the program; no news photographs used.",
             F(NR, 11), W // 2, 1008, fill=MUTED)
    return img


if __name__ == "__main__":
    main()
