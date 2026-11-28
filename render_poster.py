#!/usr/bin/env python3
"""Render the 28 November 2026 world-news front page (1024x1024 PNG).

Draws a newspaper front page with Pillow only: masthead, lead story with a
flat illustration of the Gulf of Oman standoff, a day-in-numbers strip, six
story cards with small drawn icons, and an "also today" footer. Every
headline was checked against wire and press reports dated 28 Nov 2026
(SCMP, Economic Times, OneTurn, The Hindu, Times Now, NDTV).
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 230)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
RED = (179, 38, 30)
GOLD = (201, 162, 39)
GREY = (90, 90, 90)
CARD = (255, 255, 255)
LINE = (180, 172, 156)
SEA = (38, 90, 130)
SKY = (214, 231, 240)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning a list of lines fitting width pixels."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- icons
def icon_ship(d, x, y, s):
    # cargo ship on waves, inside an s x s box at (x, y)
    d.polygon([(x + 6, y + s * 0.62), (x + s - 6, y + s * 0.62),
               (x + s - 16, y + s * 0.86), (x + 16, y + s * 0.86)], fill=NAVY)
    d.rectangle([x + 22, y + 14, x + 40, y + s * 0.60], fill=RED)
    d.rectangle([x + 44, y + 22, x + 62, y + s * 0.60], fill=GOLD)
    d.rectangle([x + 66, y + 30, x + s - 18, y + s * 0.60], fill=SEA)
    d.rectangle([x + s - 16, y + 26, x + s - 8, y + s * 0.60], fill=INK)
    for wy in (y + s * 0.90, y + s * 0.96):
        d.arc([x + 4, wy - 4, x + s - 4, wy + 8], 0, 180, fill=SEA, width=3)


def icon_burst(d, x, y, s):
    cx, cy, r = x + s / 2, y + s / 2, s * 0.42
    pts = []
    import math
    for i in range(16):
        ang = math.pi * i / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=GOLD)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED)


def icon_drone(d, x, y, s):
    d.ellipse([x + 8, y + 8, x + 26, y + 26], outline=INK, width=3)
    d.ellipse([x + s - 26, y + 8, x + s - 8, y + 26], outline=INK, width=3)
    d.ellipse([x + 8, y + s - 26, x + 26, y + s - 8], outline=INK, width=3)
    d.ellipse([x + s - 26, y + s - 26, x + s - 8, y + s - 8], outline=INK, width=3)
    d.line([x + 22, y + 22, x + s - 22, y + s - 22], fill=INK, width=3)
    d.line([x + s - 22, y + 22, x + 22, y + s - 22], fill=INK, width=3)
    d.rectangle([x + s / 2 - 14, y + s / 2 - 10, x + s / 2 + 14, y + s / 2 + 10],
                fill=NAVY)
    d.ellipse([x + s / 2 - 4, y + s / 2 - 4, x + s / 2 + 4, y + s / 2 + 4],
              fill=RED)


def icon_ballot(d, x, y, s):
    d.rectangle([x + 10, y + s * 0.42, x + s - 10, y + s * 0.88], fill=NAVY)
    d.rectangle([x + 10, y + s * 0.42, x + s - 10, y + s * 0.54], fill=RED)
    d.polygon([(x + s / 2 - 14, y + 6), (x + s / 2 + 14, y + 6),
               (x + s / 2 + 8, y + s * 0.40), (x + s / 2 - 8, y + s * 0.40)],
              fill=CARD, outline=INK)
    d.line([x + s / 2 - 4, y + 14, x + s / 2 + 4, y + 14], fill=GREY, width=2)
    d.line([x + s / 2 - 4, y + 22, x + s / 2 + 4, y + 22], fill=GREY, width=2)


def icon_building(d, x, y, s):
    d.polygon([(x + 8, y + 26), (x + s / 2, y + 8), (x + s - 8, y + 26)],
              fill=RED)
    for i, cx in enumerate((x + 18, x + s / 2 - 5, x + s - 28)):
        d.rectangle([cx, y + 32, cx + 10, y + s - 12], fill=NAVY)
    d.rectangle([x + 8, y + s - 12, x + s - 8, y + s - 6], fill=NAVY)


def icon_vial(d, x, y, s):
    d.rectangle([x + s / 2 - 5, y + 6, x + s / 2 + 5, y + 18], fill=INK)
    d.polygon([(x + s / 2 - 16, y + 18), (x + s / 2 + 16, y + 18),
               (x + s / 2 + 12, y + s - 8), (x + s / 2 - 12, y + s - 8)],
              fill=CARD, outline=INK)
    d.polygon([(x + s / 2 - 12, y + s * 0.55), (x + s / 2 + 12, y + s * 0.55),
               (x + s / 2 + 10, y + s - 10), (x + s / 2 - 10, y + s - 10)],
              fill=SEA)
    d.line([x + s / 2 - 16, y + s * 0.42, x + s / 2 + 16, y + s * 0.42],
           fill=RED, width=3)


def lead_scene(d, x, y, w, h):
    """Flat illustration: blockade line, cargo ship and warship at sea."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=SEA)
    d.ellipse([x + w - 66, y + 14, x + w - 18, y + 62], fill=(244, 196, 66))
    # dashed blockade line
    for bx in range(x + 8, x + w - 8, 26):
        d.line([bx, y + h * 0.60, bx + 16, y + h * 0.60], fill=RED, width=4)
    d.text((x + 10, y + 8), "BLOCKADE LINE",
           font=SANS_B(15), fill=RED)
    # cargo ship (left)
    d.polygon([(x + 16, y + h * 0.66), (x + 150, y + h * 0.66),
               (x + 138, y + h * 0.86), (x + 28, y + h * 0.86)], fill=(30, 30, 30))
    d.rectangle([x + 34, y + h * 0.46, x + 62, y + h * 0.66], fill=RED)
    d.rectangle([x + 66, y + h * 0.52, x + 94, y + h * 0.66], fill=GOLD)
    d.rectangle([x + 98, y + h * 0.56, x + 126, y + h * 0.66], fill=(240, 240, 240))
    # warship (right)
    d.polygon([(x + w - 150, y + h * 0.68), (x + w - 16, y + h * 0.68),
               (x + w - 28, y + h * 0.86), (x + w - 138, y + h * 0.86)],
              fill=NAVY)
    d.rectangle([x + w - 96, y + h * 0.56, x + w - 66, y + h * 0.68], fill=NAVY)
    d.line([x + w - 80, y + h * 0.56, x + w - 80, y + h * 0.40], fill=NAVY,
           width=4)
    d.polygon([(x + w - 80, y + h * 0.40), (x + w - 58, y + h * 0.46),
               (x + w - 80, y + h * 0.52)], fill=RED)
    # waves
    for wy in (y + h * 0.92,):
        for wx in range(x + 6, x + w - 20, 44):
            d.arc([wx, wy - 8, wx + 34, wy + 10], 180, 360, fill=(255, 255, 255),
                  width=3)


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=NAVY, width=6)

    # masthead
    d.rectangle([6, 6, W - 7, 118], fill=NAVY)
    d.text((W // 2, 16), "THE WORLD TODAY", font=SERIF_B(62),
           fill=(255, 255, 255), anchor="ma")
    d.line([60, 92, W - 60, 92], fill=GOLD, width=2)
    d.text((W // 2, 96), "SATURDAY, 28 NOVEMBER 2026  ·  ONE DAY IN WORLD NEWS",
           font=SANS_B(20), fill=GOLD, anchor="ma")

    # lead story
    lx, ly, lw, lh = 24, 134, W - 48, 300
    d.rectangle([lx, ly, lx + lw, ly + lh], fill=CARD, outline=NAVY, width=2)
    d.rectangle([lx, ly, lx + 10, ly + lh], fill=RED)
    tx = lx + 28
    d.text((tx, ly + 16), "GULF OF OMAN  ·  LEAD STORY", font=SANS_B(19),
           fill=RED)
    d.text((tx, ly + 46), "U.S. DISABLES SHIP", font=SERIF_B(46), fill=INK)
    d.text((tx, ly + 96), "IN GULF STANDOFF", font=SERIF_B(46), fill=INK)
    deck = ("U.S. forces stop the Pacific Archer as it tries to breach "
            "the naval blockade on Iranian ports. Tehran vows to defy the "
            "Hormuz closure.")
    draw_lines(d, wrap(d, deck, SANS(21), 560), tx, ly + 158, SANS(21),
               (60, 60, 60), 27)
    d.text((tx, ly + 262), "U.S. NAVY  ·  GULF OF OMAN", font=SANS_B(15),
           fill=GREY)
    lead_scene(d, lx + lw - 330, ly + 22, 306, 256)

    # day in numbers
    stats = [
        ("1,246", "drones Russia says\nit downed overnight"),
        ("7", "pupils killed in\nAfghan school blast"),
        ("$1.83bn", "FDIC loss, biggest U.S.\nbank failure since 2024"),
        ("600,000", "without power after\nThanksgiving storms"),
        ("$13bn", "U.S. Black Friday\nonline sales (Adobe)"),
    ]
    sy, sh, gap = 448, 74, 10
    bw = (W - 48 - gap * 4) // 5
    for i, (num, label) in enumerate(stats):
        bx = 24 + i * (bw + gap)
        d.rectangle([bx, sy, bx + bw, sy + sh], fill=CARD, outline=LINE,
                    width=1)
        d.text((bx + bw // 2, sy + 6), num, font=SERIF_B(27), fill=RED,
               anchor="ma")
        ly2 = sy + 38
        for line in label.split("\n"):
            d.text((bx + bw // 2, ly2), line, font=SANS(13), fill=INK,
                   anchor="ma")
            ly2 += 15

    # section header
    d.line([24, 536, 380, 536], fill=NAVY, width=2)
    d.line([644, 536, W - 24, 536], fill=NAVY, width=2)
    d.rectangle([372, 522, 652, 552], fill=PAPER)
    d.text((512, 528), "THE DAY IN BRIEF", font=SANS_B(20), fill=NAVY,
           anchor="ma")

    cards = [
        ("UKRAINE", "Kyiv's lasers join the drone war",
         "Ukraine says it shot down a Russian drone with a laser for the "
         "first time; Zelenskyy faults Trump for calling Putin 'friend'.",
         icon_drone),
        ("AFGHANISTAN", "School blast kills 7 pupils",
         "An explosives depot blows up next to a middle school in Kunar; "
         "nearly 100 people are hurt.",
         icon_burst),
        ("SPAIN", "Spain votes as the right leads",
         "Sánchez makes his final pitch before Sunday's snap election; "
         "polls put the conservatives ahead.",
         icon_ballot),
        ("AUSTRALIA", "Victoria turns after 12 years",
         "Labor concedes defeat in the state election; Liberal Jess Wilson "
         "is set to become premier.",
         icon_building),
        ("TAIWAN", "Taiwan votes under China's jets",
         "Islanders pick mayors and county chiefs as Beijing flies "
         "warplanes around Taiwan.",
         icon_ballot),
        ("HEALTH", "Africa's first Ebola mRNA trial",
         "Uganda starts a trial of an mRNA vaccine against Ebola; the WHO "
         "warns measles is back.",
         icon_vial),
    ]
    cw, chh, cgap = 488, 112, 8
    cx0, cy0 = 24, 552
    for i, (kicker, head, deck_text, icon) in enumerate(cards):
        cx = cx0 + (i % 2) * (cw + cgap)
        cy = cy0 + (i // 2) * (chh + cgap)
        d.rectangle([cx, cy, cx + cw, cy + chh], fill=CARD, outline=LINE,
                    width=1)
        icon(d, cx + 12, cy + 12, 84)
        tx2 = cx + 108
        d.text((tx2, cy + 10), kicker, font=SANS_B(15), fill=RED)
        d.text((tx2, cy + 30), head, font=SANS_B(20), fill=INK)
        draw_lines(d, wrap(d, deck_text, SANS(15), cw - 122), tx2, cy + 54,
                   SANS(15), (70, 70, 70), 18)

    # footer: also today
    fy = 912
    d.line([24, fy, W - 24, fy], fill=NAVY, width=2)
    d.text((24, fy + 10), "ALSO TODAY", font=SANS_B(17), fill=NAVY)
    also = ("Magnitude 6.7 quake shakes Kamchatka  ·  Netanyahu offers "
            "Eisenkot a rotating premiership  ·  Houthis and Saudis trade "
            "strikes on rival capitals  ·  WWE wrestler Bronson Reed dies "
            "at 38")
    draw_lines(d, wrap(d, also, SANS(17), W - 48), 24, fy + 36, SANS(17),
               INK, 22)
    d.line([24, 996, W - 24, 996], fill=LINE, width=1)
    d.text((W // 2, 1002),
           "Sources: AP, Reuters, SCMP, The Hindu, Economic Times  ·  "
           "The World Today, Saturday 28 November 2026",
           font=SANS(13), fill=GREY, anchor="ma")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "poster.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} ({os.path.getsize(out)} bytes, {img.size})")


if __name__ == "__main__":
    main()
