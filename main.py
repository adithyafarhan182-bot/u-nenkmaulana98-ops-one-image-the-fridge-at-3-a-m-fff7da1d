#!/usr/bin/env python3
"""The Fridge at 3 A.M. — leftovers hold an emergency meeting.

One frame, one joke: the pickle chairs a furious midnight meeting,
everyone points at the cake with a slice missing, and the cake —
frosting crumbs still on its mouth — pretends to be fast asleep.
The milk stands guard in sunglasses. The clock says 3.

Drawn entirely with Pillow shapes at 2x, downscaled to 1024x1024.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor
W = H = 1024

INK = (24, 28, 52)
NIGHT = (13, 17, 42)
NIGHT2 = (24, 30, 68)
GLOW = (214, 238, 250)
GLOW2 = (168, 214, 240)
SHELF = (140, 190, 220)
CREAM = (255, 246, 220)
PICKLE = (74, 168, 74)
PICKLE_D = (46, 120, 52)
CHEESE = (255, 190, 48)
TOMATO = (232, 64, 56)
CAKE = (255, 150, 178)
CAKE_D = (226, 96, 140)
CHOCO = (110, 62, 40)
MILK = (250, 252, 255)
MILK_BLUE = (70, 140, 230)
WOOD = (168, 104, 58)
WOOD_D = (128, 74, 38)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


class Pen:
    def __init__(self, img):
        self.d = ImageDraw.Draw(img, "RGBA")

    def ellipse(self, b, fill, outline=INK, width=7):
        self.d.ellipse(box(*b), fill=fill, outline=outline, width=sc(width))

    def circle(self, cx, cy, r, fill, outline=INK, width=7):
        self.ellipse((cx - r, cy - r, cx + r, cy + r), fill, outline, width)

    def rrect(self, b, radius, fill, outline=INK, width=7):
        self.d.rounded_rectangle(box(*b), radius=sc(radius), fill=fill,
                                 outline=outline, width=sc(width))

    def rect(self, b, fill, outline=None, width=5):
        self.d.rectangle(box(*b), fill=fill, outline=outline,
                         width=sc(width) if outline else 1)

    def poly(self, pts, fill, outline=INK, width=7):
        p = [(sc(x), sc(y)) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=sc(width), joint="curve")

    def line(self, pts, fill=INK, width=8):
        p = [(sc(x), sc(y)) for x, y in pts]
        self.d.line(p, fill=fill, width=sc(width), joint="curve")
        for x, y in (p[0], p[-1]):
            r = sc(width) / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def arc(self, b, start, end, fill=INK, width=7):
        self.d.arc(box(*b), start, end, fill=fill, width=sc(width))

    def pieslice(self, b, start, end, fill, outline=INK, width=7):
        self.d.pieslice(box(*b), start, end, fill=fill, outline=outline,
                        width=sc(width))


def eye(p, cx, cy, r=17, look=(0, 0), lid=False):
    p.circle(cx, cy, r, (255, 255, 255), width=5)
    p.circle(cx + look[0], cy + look[1], r * 0.45, INK, outline=None)
    p.circle(cx + look[0] + 4, cy + look[1] - 5, 4, (255, 255, 255), outline=None)
    if lid:
        p.line([(cx - r, cy - r * 0.55), (cx + r, cy - r * 0.55)], width=6)


def brow(p, x0, y0, x1, y1, width=9):
    p.line([(x0, y0), (x1, y1)], width=width)


def cheek(p, cx, cy, r=16):
    p.ellipse((cx - r, cy - r * 0.6, cx + r, cy + r * 0.6),
               (255, 130, 140, 150), outline=None)


def draw_background(img, p):
    # night kitchen
    for y in range(H):
        t = y / H
        c = tuple(int(NIGHT[i] + (NIGHT2[i] - NIGHT[i]) * t) for i in range(3))
        p.rect((0, y, W, y + 1), c)
    # moonlit window sliver, top-left corner
    p.rrect((18, 26, 118, 150), 10, (30, 44, 96), width=6)
    p.circle(84, 66, 24, (245, 240, 200), width=5)
    p.circle(74, 58, 20, (30, 44, 96), outline=None)
    for sx, sy in ((36, 48), (48, 108), (96, 122)):
        p.circle(sx, sy, 4, (255, 255, 220), outline=None)
    # floor shadow pool
    p.ellipse((90, 918, 950, 1006), (8, 10, 30, 170), outline=None)


def draw_fridge(img, p):
    # outer cabinet
    p.rrect((128, 52, 896, 966), 42, (196, 222, 238), width=10)
    p.rrect((128, 52, 896, 966), 42, None, width=10)
    # interior glow, vertical gradient clipped by rounded rect mask
    inner = Image.new("RGBA", (sc(W), sc(H)), (0, 0, 0, 0))
    ip = Pen(inner)
    for y in range(96, 926):
        t = (y - 96) / 830
        c = tuple(int(GLOW[i] + (GLOW2[i] - GLOW[i]) * t) for i in range(3))
        ip.rect((168, y, 856, y + 1), c + (255,))
    mask = Image.new("L", (sc(W), sc(H)), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle(box(168, 96, 856, 926), radius=sc(30), fill=255)
    img.paste(Image.composite(inner, Image.new("RGBA", inner.size), mask),
              (0, 0), mask)
    p.rrect((168, 96, 856, 926), 30, None, width=8)
    # faint cold sheen bands (solid, close to the glow so they stay subtle)
    for cx, cy, r in ((360, 170, 80), (700, 150, 64)):
        p.ellipse((cx - r, cy - r * 0.3, cx + r, cy + r * 0.3),
                   (232, 246, 252), outline=None)
    # top shelf + sleeping jars
    p.rrect((188, 292, 836, 316), 10, SHELF, width=6)
    for jx, jc in ((228, (240, 120, 90)), (316, (150, 210, 130)),
                   (700, (250, 200, 90))):
        p.rrect((jx, 196, jx + 66, 294), 14, jc, width=6)
        p.rrect((jx - 4, 178, jx + 70, 204), 8, (90, 110, 150), width=6)
        p.arc((jx + 14, 232, jx + 34, 252), 15, 165, width=5)
        p.arc((jx + 36, 232, jx + 56, 252), 15, 165, width=5)
        p.arc((jx + 24, 252, jx + 44, 268), 20, 160, width=5)
    # main shelf the meeting stands on
    p.rrect((188, 726, 836, 754), 10, SHELF, width=6)
    # crisper drawer below, dark and quiet
    p.rrect((212, 792, 812, 900), 22, (120, 170, 205, 190), width=6)
    p.rrect((430, 816, 594, 842), 12, (90, 140, 180), width=5)
    for cx, cy in ((300, 866), (380, 878), (660, 870), (730, 856)):
        p.circle(cx, cy, 24, (104, 164, 196), outline=None)


def draw_clock(p):
    cx, cy, r = 512, 196, 62
    p.circle(cx, cy, r + 8, TOMATO, width=7)
    p.circle(cx, cy, r, CREAM, width=6)
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        x0, y0 = cx + 44 * math.sin(a), cy - 44 * math.cos(a)
        x1, y1 = cx + 54 * math.sin(a), cy - 54 * math.cos(a)
        p.line([(x0, y0), (x1, y1)], width=6 if ang % 90 == 0 else 4)
    # 3:00 — hour hand right, minute hand up
    p.line([(cx, cy), (cx + 36, cy)], width=11)
    p.line([(cx, cy), (cx, cy - 48)], width=8)
    p.circle(cx, cy, 9, INK, outline=None)


def draw_bulb(img, p):
    # fridge light, top-left of interior, with a soft halo
    halo = Image.new("RGBA", (sc(W), sc(H)), (0, 0, 0, 0))
    hp = Pen(halo)
    hp.circle(238, 150, 86, (255, 244, 170, 110), outline=None)
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(sc(22))))
    p.rrect((220, 104, 256, 128), 6, (90, 110, 150), width=5)
    p.circle(238, 156, 30, (255, 238, 150), width=6)
    for ang in (35, 80, 125, 170):
        a = math.radians(ang)
        p.line([(238 + 42 * math.cos(a), 156 + 42 * math.sin(a)),
                (238 + 60 * math.cos(a), 156 + 60 * math.sin(a))],
               fill=(255, 200, 60), width=7)


def arm(p, pts, color, width=17):
    p.line(pts, fill=INK, width=width + 9)
    p.line(pts, fill=color, width=width)


def hand(p, cx, cy, r=15, color=CREAM):
    p.circle(cx, cy, r, color, width=6)


def draw_milk(p):
    # guard on the left: tall carton, sunglasses, arms crossed
    x0, x1, top, bot = 196, 300, 452, 726
    p.poly([(x0, top + 44), (248, top), (x1, top + 44)], MILK_BLUE)
    p.rrect((x0, top + 40, x1, bot), 12, MILK, width=8)
    p.rect((x0 + 6, 596, x1 - 6, 660), MILK_BLUE)
    p.circle(248, 628, 21, (255, 255, 255), width=5)
    p.circle(248, 628, 10, MILK_BLUE, outline=None)
    # sunglasses
    p.rrect((206, 492, 244, 526), 9, INK, outline=None)
    p.rrect((254, 492, 292, 526), 9, INK, outline=None)
    p.line([(244, 504), (254, 504)], width=8)
    p.line([(212, 498), (228, 520)], fill=(150, 200, 255), width=6)
    p.line([(260, 498), (276, 520)], fill=(150, 200, 255), width=6)
    # unimpressed mouth
    p.line([(232, 562), (266, 562)], width=8)
    # crossed arms
    arm(p, [(206, 668), (292, 706)], MILK)
    arm(p, [(292, 668), (206, 706)], MILK)
    # little feet
    p.ellipse((202, 716, 246, 738), INK, outline=None)
    p.ellipse((254, 716, 298, 738), INK, outline=None)


def draw_pickle(p):
    # chairman, centre-back, carrot gavel raised
    cx = 512
    p.ellipse((cx - 62, 352, cx + 62, 664), PICKLE, width=8)
    p.ellipse((cx - 40, 386, cx - 8, 560), (140, 215, 130, 160), outline=None)
    for bx, by in ((cx - 34, 470), (cx + 30, 430), (cx + 38, 540),
                   (cx - 28, 590), (cx + 6, 630)):
        p.circle(bx, by, 7, PICKLE_D, outline=None)
    # stem + leaf
    p.line([(cx, 356), (cx + 6, 330)], fill=PICKLE_D, width=12)
    p.ellipse((cx + 2, 306, cx + 58, 340), PICKLE_D, width=6)
    # furious face, glaring right at the cake
    eye(p, cx - 26, 452, 19, look=(8, 2))
    eye(p, cx + 28, 452, 19, look=(8, 2))
    brow(p, cx - 48, 420, cx - 8, 436)
    brow(p, cx + 50, 420, cx + 10, 436)
    p.ellipse((cx - 20, 502, cx + 24, 548), (90, 30, 30), width=6)
    p.rect((cx - 14, 506, cx + 18, 522), (255, 255, 255))
    cheek(p, cx - 46, 500, 15)
    # left arm slamming the table, right arm up with carrot gavel
    arm(p, [(cx - 54, 540), (cx - 118, 612), (cx - 104, 652)], PICKLE)
    hand(p, cx - 102, 656, 16, PICKLE)
    arm(p, [(cx + 54, 528), (cx + 128, 452)], PICKLE)
    hand(p, cx + 132, 448, 16, PICKLE)
    # carrot gavel
    p.poly([(cx + 122, 452), (cx + 196, 368), (cx + 224, 392),
            (cx + 150, 470)], (245, 130, 40))
    for gx, gy in ((cx + 196, 392), (cx + 178, 416), (cx + 162, 440)):
        p.line([(gx - 10, gy - 6), (gx + 8, gy + 8)], fill=(200, 90, 20), width=6)
    p.line([(cx + 206, 378), (cx + 238, 336)], fill=PICKLE_D, width=10)
    p.line([(cx + 212, 386), (cx + 252, 362)], fill=PICKLE_D, width=10)
    # motion arcs by the gavel
    p.arc((cx + 150, 318, cx + 268, 436), -60, 30, fill=(255, 170, 40), width=8)
    p.arc((cx + 128, 296, cx + 292, 460), -55, 25, fill=(255, 170, 40), width=6)


def draw_egg(p):
    # panicked egg, left of the table, pointing at the cake
    cx, cy = 356, 596
    p.ellipse((cx - 56, cy - 96, cx + 56, cy + 96), (255, 252, 244), width=8)
    p.circle(cx, cy + 6, 42, (255, 176, 32), width=6)
    eye(p, cx - 20, cy - 6, 15, look=(7, 0))
    eye(p, cx + 20, cy - 6, 15, look=(7, 0))
    brow(p, cx - 36, cy - 40, cx - 8, cy - 30, width=8)
    brow(p, cx + 36, cy - 40, cx + 8, cy - 30, width=8)
    p.ellipse((cx - 13, cy + 34, cx + 13, cy + 62), (90, 30, 30), width=5)
    cheek(p, cx - 40, cy + 30, 13)
    # pointing arm toward cake, other arm flailing up
    arm(p, [(cx + 46, cy + 34), (cx + 92, cy + 2)], (255, 252, 244))
    hand(p, cx + 98, cy, 14)
    p.line([(cx + 106, cy - 2), (cx + 128, cy - 8)], width=9)
    p.ellipse((cx - 44, cy + 104, cx - 4, cy + 124), INK, outline=None)
    p.ellipse((cx + 8, cy + 104, cx + 48, cy + 124), INK, outline=None)


def draw_cheese(p):
    # cheese wedge, front-left, shouting, holes and all
    p.poly([(318, 726), (452, 726), (452, 612)], CHEESE)
    p.poly([(318, 726), (452, 726), (452, 612)], None, width=8)
    for hx, hy, hr in ((420, 700, 15), (386, 706, 10), (434, 652, 11)):
        p.circle(hx, hy, hr, (232, 150, 24), width=5)
    eye(p, 398, 664, 14, look=(6, -2))
    eye(p, 432, 664, 14, look=(6, -2))
    brow(p, 382, 638, 410, 648, width=8)
    brow(p, 448, 638, 420, 648, width=8)
    p.ellipse((402, 690, 434, 716), (90, 30, 30), width=5)
    # one accusing arm, kept short so the table stays readable
    arm(p, [(448, 692), (492, 676)], CHEESE)
    hand(p, 498, 674, 13, CHEESE)


def draw_tomato(p):
    # tomato, front-right of table, gasping with hands on cheeks
    cx, cy = 640, 668
    p.circle(cx, cy, 58, TOMATO, width=8)
    p.ellipse((cx - 44, cy - 48, cx - 12, cy - 8), (255, 140, 130, 170),
              outline=None)
    for dx in (-26, 0, 26):
        p.poly([(cx + dx - 13, cy - 50), (cx + dx, cy - 82),
                (cx + dx + 13, cy - 50)], PICKLE_D)
    p.line([(cx, cy - 58), (cx + 4, cy - 84)], fill=PICKLE_D, width=9)
    eye(p, cx - 20, cy - 8, 15, look=(7, -3))
    eye(p, cx + 20, cy - 8, 15, look=(7, -3))
    brow(p, cx - 38, cy - 38, cx - 10, cy - 46, width=8)
    brow(p, cx + 38, cy - 38, cx + 10, cy - 46, width=8)
    p.circle(cx + 4, cy + 30, 13, (90, 30, 30), width=5)
    hand(p, cx - 52, cy + 26, 15, TOMATO)
    hand(p, cx + 56, cy + 26, 15, TOMATO)


def draw_table(p):
    # round meeting table (a big plate on a mug, fridge-style)
    p.rrect((492, 668, 540, 726), 8, MILK_BLUE, width=6)  # mug pedestal
    p.ellipse((372, 622, 660, 692), WOOD, width=8)
    p.ellipse((396, 632, 636, 680), (196, 138, 84), outline=None)
    # lettuce-leaf minutes + a tiny cup
    p.poly([(446, 640), (506, 630), (516, 656), (456, 664)], (150, 220, 140))
    p.line([(460, 646), (502, 640)], fill=PICKLE_D, width=5)
    p.line([(462, 655), (500, 650)], fill=PICKLE_D, width=5)
    p.rrect((556, 632, 590, 660), 6, (255, 255, 255), width=5)
    p.arc((584, 636, 606, 658), -80, 80, width=5)
    # crumbs trail from table toward the cake
    for cx, cy, r in ((668, 716, 7), (700, 724, 6), (730, 714, 7)):
        p.circle(cx, cy, r, CAKE_D, outline=None)


def draw_cake(p):
    # the accused: slice missing, crumbs on mouth, fake-asleep
    cx, cy = 764, 618
    # plate
    p.ellipse((cx - 104, cy + 88, cx + 104, cy + 124), (230, 240, 250), width=7)
    # body; the right portion is the pale cut face where the slice was
    p.rrect((cx - 84, cy - 66, cx + 84, cy + 96), 20, CAKE, width=8)
    p.rect((cx - 84, cy + 34, cx + 84, cy + 58), CREAM)
    p.line([(cx - 84, cy + 34), (cx + 84, cy + 34)], width=5)
    p.line([(cx - 84, cy + 58), (cx + 84, cy + 58)], width=5)
    # frosting drips along the top
    for dx in (-66, -34, -2, 30):
        p.ellipse((cx + dx - 17, cy - 84, cx + dx + 17, cy - 40),
                   (255, 240, 246), width=6)
    p.rect((cx - 84, cy - 78, cx + 40, cy - 56), (255, 240, 246))
    p.line([(cx - 84, cy - 78), (cx + 40, cy - 78)], width=6)
    # the missing slice: diagonal pale cut face with sponge layers
    p.poly([(cx + 30, cy - 78), (cx + 84, cy - 52), (cx + 84, cy + 96),
            (cx + 52, cy + 96), (cx + 52, cy - 24)], (255, 232, 196))
    p.line([(cx + 52, cy - 24), (cx + 30, cy - 78)], width=6)
    p.line([(cx + 52, cy + 40), (cx + 84, cy + 40)], fill=CAKE_D, width=7)
    p.line([(cx + 52, cy + 72), (cx + 84, cy + 72)], fill=CAKE_D, width=7)
    # a guilty fork leaning on the plate, frosting still on it
    p.line([(cx + 100, cy + 108), (cx + 70, cy + 34)], fill=(150, 165, 185), width=11)
    for fx in (-12, 0, 12):
        p.line([(cx + 70 + fx, cy + 36), (cx + 62 + fx, cy + 4)],
               fill=(150, 165, 185), width=7)
    p.circle(cx + 64, cy + 22, 9, (255, 240, 246), width=4)
    # sprinkles on the surviving frosting
    for sx, sy, c in ((-60, -70, TOMATO), (-30, -64, MILK_BLUE),
                      (-4, -72, CHEESE), (22, -64, PICKLE)):
        p.line([(cx + sx - 7, cy + sy), (cx + sx + 7, cy + sy - 5)],
               fill=c, width=7)
    # cherry, still on duty
    p.circle(cx - 44, cy - 96, 19, (210, 30, 60), width=6)
    p.arc((cx - 44, cy - 132, cx - 8, cy - 100), 200, 320,
          fill=PICKLE_D, width=6)
    p.circle(cx - 51, cy - 103, 5, (255, 255, 255), outline=None)
    # fake-sleep face: closed eyes, tiny innocent smile
    p.arc((cx - 58, cy - 34, cx - 24, cy - 6), 15, 165, width=8)
    p.arc((cx + 2, cy - 34, cx + 36, cy - 6), 15, 165, width=8)
    p.arc((cx - 24, cy + 2, cx + 8, cy + 28), 20, 140, width=7)
    cheek(p, cx - 62, cy + 8, 15)
    cheek(p, cx + 34, cy + 8, 13)
    # frosting crumbs around the mouth — the evidence
    for dx, dy, r in ((-30, 26, 6), (-12, 34, 5), (8, 28, 6), (-20, 40, 4)):
        p.circle(cx + dx, cy + dy, r, (255, 240, 246), width=4)
    # arms folded, butter wouldn't melt
    arm(p, [(cx - 80, cy + 66), (cx - 30, cy + 88)], CAKE)
    arm(p, [(cx + 40, cy + 66), (cx - 8, cy + 90)], CAKE)
    # Zzz drifting up
    for zx, zy, s in ((cx + 34, cy - 128, 11), (cx + 58, cy - 166, 15)):
        p.line([(zx - s, zy - s), (zx + s, zy - s), (zx - s, zy + s),
                (zx + s, zy + s)], fill=(120, 170, 235), width=9)


def draw_door(p):
    # open door edge on the right, eggs asleep in the rack
    p.rrect((896, 120, 986, 900), 30, (176, 208, 230), width=9)
    p.rrect((912, 160, 970, 860), 20, (205, 230, 246), width=6)
    for ry in (300, 520, 740):
        p.rrect((912, ry, 970, ry + 26), 8, SHELF, width=5)
    for bx, by, bc in ((941, 236, (240, 150, 90)), (941, 456, (150, 210, 160)),
                       (941, 676, (250, 210, 110))):
        p.rrect((bx - 20, by, bx + 20, by + 62), 9, bc, width=5)
        p.rrect((bx - 11, by - 16, bx + 11, by + 2), 5, (90, 110, 150), width=5)


def render():
    img = Image.new("RGBA", (sc(W), sc(H)), NIGHT + (255,))
    p = Pen(img)
    draw_background(img, p)
    draw_fridge(img, p)
    p = Pen(img)
    draw_bulb(img, p)
    p = Pen(img)
    draw_clock(p)
    draw_milk(p)
    draw_pickle(p)
    draw_egg(p)
    draw_table(p)
    draw_cheese(p)
    draw_tomato(p)
    draw_cake(p)
    draw_door(p)
    # vignette to keep the glow centred
    vig = Image.new("L", (sc(W), sc(H)), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -200, W + 260, H + 200), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(sc(120)))
    dark = Image.new("RGBA", img.size, (4, 6, 20, 255))
    img = Image.composite(img, dark, vig)
    return img.convert("RGB").resize((W, H), Image.LANCZOS)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    render().save(out, "PNG", optimize=True)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
