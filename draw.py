#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page (1024x1024 PNG).

Code-drawn infographic poster: masthead, date band, sunset banner, lead
panel, three story panels, ALSO TODAY strip, footer. Deterministic output:
same pixels on every run, no randomness, no network, no clock reads.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28
CONTENT_W = W - 2 * MARGIN

CREAM = (247, 241, 222)
INK = (38, 38, 38)
NAVY = (31, 42, 74)
NAVY_DARK = (24, 34, 62)
ORANGE = (232, 114, 42)
PALE_BLUE = (220, 232, 245)
RED = (200, 40, 32)
GRAY = (96, 92, 84)
SUBHEAD_GRAY = (74, 70, 64)

FONTS = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def text_w(text, f):
    return f.getlength(text)


def wrap_text(text, f, max_w):
    """Greedy word wrap to a pixel width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, cx, y, lines, f, fill, leading):
    """Draw wrapped lines centered on cx, starting at y. Returns bottom y."""
    for line in lines:
        w = text_w(line, f)
        draw.text((cx - w / 2, y), line, font=f, fill=fill)
        y += leading
    return y


def fit_font(path_name, text, max_w, start, minimum=20):
    """Largest font size (<= start) at which text fits max_w on one line."""
    size = start
    while size > minimum:
        f = font(path_name, size)
        if text_w(text, f) <= max_w:
            return f
        size -= 1
    return font(path_name, minimum)


def vgrad(draw, box, top, bottom):
    """Vertical gradient fill inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    span = max(1, y1 - y0)
    for yy in range(y0, y1):
        t = (yy - y0) / span
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(x0, yy), (x1, yy)], fill=col)


def draw_sunset_banner(draw, x0, y0, x1, y1):
    """Orange-purple dusk sky, sun at right, two ships on a dark sea."""
    horizon = y0 + int((y1 - y0) * 0.52)
    vgrad(draw, (x0, y0, x1, horizon), (66, 38, 88), (224, 118, 54))
    # Sun with a thin ring, low at the right.
    sx, sy, sr = x1 - 130, horizon - 22, 30
    draw.ellipse([sx - sr - 6, sy - sr - 6, sx + sr + 6, sy + sr + 6],
                 outline=(250, 220, 140), width=3)
    draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(250, 222, 142))
    # Birds: three small chevrons in the sky.
    for bx, by, s in [(x0 + 130, y0 + 26, 10), (x0 + 190, y0 + 18, 8),
                      (x1 - 330, y0 + 34, 9)]:
        draw.line([(bx - s, by), (bx, by - 5), (bx + s, by)],
                  fill=(40, 26, 52), width=2)
    # Sea.
    draw.rectangle([x0, horizon, x1, y1], fill=(22, 36, 64))
    for wy, ww in [(horizon + 18, 3), (horizon + 44, 2), (horizon + 68, 2)]:
        draw.line([(x0 + 14, wy), (x1 - 14, wy)], fill=(74, 104, 142), width=ww)
    # Left ship: hull, superstructure, red funnel, lit portholes.
    draw.polygon([(x0 + 52, horizon + 30), (x0 + 262, horizon + 30),
                  (x0 + 278, horizon + 52), (x0 + 52, horizon + 52)],
                 fill=(10, 12, 20))
    draw.rectangle([x0 + 92, horizon + 8, x0 + 172, horizon + 30],
                   fill=(10, 12, 20))
    draw.rectangle([x0 + 178, horizon + 2, x0 + 198, horizon + 30],
                   fill=(178, 52, 40))
    for px in range(x0 + 66, x0 + 256, 22):
        draw.rectangle([px, horizon + 38, px + 8, horizon + 44],
                       fill=(250, 200, 90))
    # Right ship: smaller hull with one mast.
    draw.polygon([(x1 - 268, horizon + 36), (x1 - 78, horizon + 36),
                  (x1 - 62, horizon + 56), (x1 - 268, horizon + 56)],
                 fill=(10, 12, 20))
    draw.rectangle([x1 - 210, horizon + 14, x1 - 178, horizon + 36],
                   fill=(10, 12, 20))
    draw.line([(x1 - 150, horizon + 36), (x1 - 150, horizon + 6)],
              fill=(10, 12, 20), width=4)
    draw.rectangle([x1 - 92, horizon + 42, x1 - 82, horizon + 48],
                   fill=(250, 200, 90))


def draw_lead_panel(draw, x0, y0, x1, y1):
    """Navy lead panel: US-IRAN STANDOFF / TRUMP HOLDS OFF IRAN STRIKES."""
    draw.rectangle([x0, y0, x1, y1], fill=NAVY)
    kx = x0 + 20
    draw.text((kx, y0 + 8), "US-IRAN STANDOFF",
              font=font("DejaVuSans-Bold.ttf", 30), fill=ORANGE)
    headline = "TRUMP HOLDS OFF IRAN STRIKES"
    hf = fit_font("DejaVuSerif-Bold.ttf", headline, x1 - x0 - 40, 54)
    draw.text((kx, y0 + 40), headline, font=hf, fill=(255, 255, 255))
    sub = ("US postpones hitting Iranian power plants for five days after "
           "talks with Tehran; Iran denies any talks, Israeli jets cut "
           "power in Tehran")
    sf = font("DejaVuSans.ttf", 24)
    lines = wrap_text(sub, sf, x1 - x0 - 40)
    yy = y0 + 100
    for line in lines:
        draw.text((kx, yy), line, font=sf, fill=(235, 238, 245))
        yy += 28


def draw_panel_city(draw, x0, y0, x1, y1):
    """Night city skyline with an orange explosion."""
    draw.rectangle([x0, y0, x1, y1], fill=(16, 20, 48))
    for sx, sy in [(x0 + 24, y0 + 14), (x0 + 66, y0 + 26), (x0 + 120, y0 + 10),
                   (x0 + 168, y0 + 22), (x0 + 220, y0 + 12), (x0 + 262, y0 + 26),
                   (x0 + 290, y0 + 16)]:
        draw.ellipse([sx, sy, sx + 2, sy + 2], fill=(220, 220, 200))
    # Buildings, back row then front row, with lit windows.
    buildings = [(x0 + 6, y0 + 58, 46, 72), (x0 + 56, y0 + 34, 52, 96),
                 (x0 + 112, y0 + 48, 44, 82), (x0 + 160, y0 + 28, 50, 102),
                 (x0 + 214, y0 + 52, 46, 78), (x0 + 264, y0 + 40, 38, 90)]
    for bx, by, bw, bh in buildings:
        draw.rectangle([bx, by, bx + bw, y1], fill=(8, 10, 26))
        for wy in range(by + 12, y1 - 10, 18):
            for wx in range(bx + 8, bx + bw - 8, 16):
                if (wx + wy) % 32 < 16:
                    draw.rectangle([wx, wy, wx + 6, wy + 8],
                                   fill=(250, 200, 90))
    # Explosion: orange burst with yellow core and rays.
    ex, ey = x0 + 205, y0 + 52
    for r, col in [(30, (255, 140, 40)), (20, (255, 180, 60)),
                   (11, (255, 230, 130))]:
        draw.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1),
                   (1, 1), (-1, -1), (1, -1), (-1, 1)]:
        draw.line([(ex + dx * 30, ey + dy * 30), (ex + dx * 42, ey + dy * 42)],
                  fill=(255, 140, 40), width=3)


def draw_panel_tower(draw, x0, y0, x1, y1):
    """Watchtower, US flag and gate at dusk."""
    vgrad(draw, (x0, y0, x1, y1 - 26), (242, 202, 152), (246, 224, 184))
    draw.ellipse([x1 - 52, y0 + 12, x1 - 22, y0 + 42], fill=(250, 226, 150))
    draw.rectangle([x0, y1 - 26, x1, y1], fill=(150, 120, 80))
    # Watchtower at left: slanted legs, cabin, windows, roof.
    draw.line([(x0 + 26, y1 - 26), (x0 + 44, y0 + 34)], fill=(52, 38, 26),
              width=7)
    draw.line([(x0 + 74, y1 - 26), (x0 + 56, y0 + 34)], fill=(52, 38, 26),
              width=7)
    draw.line([(x0 + 30, y0 + 78), (x0 + 70, y0 + 78)], fill=(52, 38, 26),
              width=5)
    draw.rectangle([x0 + 22, y0 + 8, x0 + 78, y0 + 36], fill=(52, 38, 26))
    for wx in (x0 + 30, x0 + 46, x0 + 62):
        draw.rectangle([wx, y0 + 16, wx + 8, y0 + 28], fill=(250, 200, 90))
    draw.polygon([(x0 + 16, y0 + 8), (x0 + 84, y0 + 8), (x0 + 50, y0 + 2)],
                 fill=(40, 28, 18))
    # Flag pole and US flag at centre.
    fx = x0 + 148
    draw.line([(fx, y0 + 14), (fx, y1 - 26)], fill=(90, 90, 90), width=4)
    draw.ellipse([fx - 4, y0 + 8, fx + 4, y0 + 16], fill=(230, 190, 60))
    fw, fh = 74, 46
    for i in range(7):
        col = (178, 52, 48) if i % 2 == 0 else (245, 245, 240)
        draw.rectangle([fx + 4, y0 + 14 + i * 6, fx + 4 + fw,
                        y0 + 14 + (i + 1) * 6], fill=col)
    draw.rectangle([fx + 4, y0 + 14, fx + 4 + 30, y0 + 14 + 24],
                   fill=(36, 54, 120))
    for sy in (y0 + 19, y0 + 27, y0 + 35):
        for sx in (fx + 10, fx + 20, fx + 28):
            draw.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    # Gate at right: dark doorway with bars.
    draw.rectangle([x1 - 62, y0 + 34, x1 - 12, y1 - 26], fill=(40, 32, 26))
    for bx in (x1 - 50, x1 - 38, x1 - 26):
        draw.line([(bx, y0 + 40), (bx, y1 - 32)], fill=(220, 220, 210),
                  width=3)
    draw.rectangle([x1 - 62, y0 + 34, x1 - 12, y0 + 42], fill=(28, 22, 18))


def draw_panel_beach(draw, x0, y0, x1, y1):
    """Beach: pale sky, teal sea, shark fin, sand, towel."""
    draw.rectangle([x0, y0, x1, y0 + 34], fill=(190, 220, 235))
    draw.ellipse([x1 - 48, y0 + 8, x1 - 20, y0 + 36], fill=(250, 226, 150))
    draw.rectangle([x0, y0 + 34, x1, y1 - 28], fill=(38, 160, 170))
    for wy in (y0 + 52, y0 + 76, y0 + 100):
        draw.arc([x0 + 10, wy - 8, x0 + 110, wy + 8], 200, 340,
                 fill=(235, 245, 245), width=3)
        draw.arc([x0 + 150, wy - 8, x0 + 250, wy + 8], 200, 340,
                 fill=(235, 245, 245), width=3)
    # Shark fin cutting the water.
    fx, fy = x0 + 150, y0 + 62
    draw.polygon([(fx - 26, fy + 12), (fx, fy - 20), (fx + 22, fy + 12)],
                 fill=(24, 44, 66))
    draw.rectangle([x0, y1 - 28, x1, y1], fill=(238, 220, 170))
    # Red and white towel on the sand.
    draw.rectangle([x1 - 78, y1 - 22, x1 - 16, y1 - 6], fill=(200, 40, 32))
    draw.rectangle([x1 - 62, y1 - 22, x1 - 46, y1 - 6], fill=(245, 245, 240))
    draw.rectangle([x1 - 30, y1 - 22, x1 - 16, y1 - 6], fill=(245, 245, 240))


PANELS = [
    (draw_panel_city,
     "RUSSIAN STRIKES KILL 12 ACROSS UKRAINE",
     "Missiles hit Kyiv homes and the Kaniv dam; CIA chief sees no deal "
     "this winter."),
    (draw_panel_tower,
     "HASAN EXECUTED BY FIRING SQUAD",
     "Put to death at 1:17 p.m.; first US military execution since 1961."),
    (draw_panel_beach,
     "SHARK KILLS SURFER OFF NAROOMA",
     "Man in his 20s mauled at Narooma; 15,000 expected at Bondi nearly "
     "a year on."),
]

ALSO_TODAY = ("Luxon to be NZ acting finance minister; Trump names Waltz "
              "press secretary; F-16 loss near Hormuz probed as friendly "
              "fire; Trump calls Qatar emir on Gaza.")


def build():
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)

    # Masthead.
    mast = font("DejaVuSerif-Bold.ttf", 112)
    mw = text_w("THE WORLD", mast)
    draw.text(((W - mw) / 2, 12), "THE WORLD", font=mast, fill=INK)
    draw.line([(MARGIN, 136), (W - MARGIN, 136)], fill=INK, width=3)
    draw.line([(MARGIN, 142), (W - MARGIN, 142)], fill=INK, width=1)

    # Date band.
    draw.rectangle([MARGIN, 152, W - MARGIN, 206], fill=NAVY)
    date_f = font("DejaVuSans-Bold.ttf", 44)
    date_t = "SUNDAY, 6 DECEMBER 2026"
    dw = text_w(date_t, date_f)
    draw.text(((W - dw) / 2, 160), date_t, font=date_f, fill=(255, 255, 255))

    # Sunset banner.
    draw_sunset_banner(draw, MARGIN, 216, W - MARGIN, 344)

    # Lead panel.
    draw_lead_panel(draw, MARGIN, 356, W - MARGIN, 510)

    # Three story panels.
    col_w = 308
    gap = 22
    for i, (illustration, headline, subhead) in enumerate(PANELS):
        x0 = MARGIN + i * (col_w + gap)
        x1 = x0 + col_w
        illustration(draw, x0, 524, x1, 644)
        hf = font("DejaVuSans-Bold.ttf", 29)
        lines = wrap_text(headline, hf, col_w)
        draw_centered(draw, (x0 + x1) / 2, 652, lines, hf, INK, 31)
        sf = font("DejaVuSans.ttf", 21)
        sub_lines = wrap_text(subhead, sf, col_w)
        draw_centered(draw, (x0 + x1) / 2, 750, sub_lines, sf,
                      SUBHEAD_GRAY, 24)

    # ALSO TODAY strip.
    draw.rectangle([MARGIN, 826, W - MARGIN, 922], fill=PALE_BLUE)
    draw.text((MARGIN + 20, 836), "ALSO TODAY",
              font=font("DejaVuSans-Bold.ttf", 26), fill=RED)
    bf = font("DejaVuSans.ttf", 23)
    body = wrap_text(ALSO_TODAY, bf, CONTENT_W - 40)
    yy = 868
    for line in body:
        draw.text((MARGIN + 20, yy), line, font=bf, fill=(30, 44, 74))
        yy += 28

    # Footer.
    foot = font("DejaVuSans.ttf", 18)
    ft = "All events reported on 6 December 2026 · Sources: Reuters and wire reports"
    fw = text_w(ft, foot)
    draw.text(((W - fw) / 2, 940), ft, font=foot, fill=GRAY)

    return img


def main():
    img = build()
    img.save("entry.png", format="PNG")


if __name__ == "__main__":
    main()
