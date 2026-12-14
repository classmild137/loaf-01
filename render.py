#!/usr/bin/env python3
"""Draw the entry: a tiny robot, a lost fight with flour, one proud loaf.

The joke has to land in one glance, so the frame is built around two
things only: the robot's hopeful face and the loaf sagging off its
board. Everything else is warm kitchen shorthand kept to the edges --
an arched window, a shelf of jars, a tipped flour sack -- so nothing
competes with the centre.

The robot stands on the counter, both arms hoisted overhead holding a
wooden board that tilts under the weight. The sourdough leans hard to
one side and droops over the board's edge like it is reconsidering.
The robot does not notice. One glowing amber eye squints with pride,
the other stays wide and hopeful, its apron and face are dusted white,
flour still hangs in the air around it, and a small heart of steam
curls off the crust. It lost the fight with the flour bag. It won
the loaf.

Drawn deterministically with PIL at 2x and downscaled to 1024x1024, so
edges stay smooth and two runs write byte-identical files. Flat warm
colour with soft alpha shading keeps the PNG small, which also helps
the size tie-break.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor; final image is 1024x1024


def B(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def P(*pts):
    return [(x * S, y * S) for x, y in pts]


INK = (74, 44, 32)          # warm cocoa outline
WALL_TOP = (250, 214, 160)  # morning peach
WALL_BOT = (243, 183, 128)
TILE = (238, 196, 145)
WOOD = (166, 106, 62)
WOOD_D = (138, 84, 46)
WOOD_L = (196, 138, 84)
CREAM = (255, 246, 226)
ENAMEL = (250, 240, 216)    # robot head / body
ENAMEL_D = (232, 210, 176)
MINT = (126, 199, 178)      # robot accents
MINT_D = (88, 164, 146)
CORAL = (238, 110, 86)
APRON = (255, 251, 240)
APRON_D = (236, 224, 200)
FLOUR = (255, 255, 250)
CRUST = (214, 138, 62)
CRUST_D = (176, 100, 40)
CRUST_L = (240, 178, 102)
CRUMB = (250, 222, 170)
AMBER = (255, 176, 46)
TEAL_EYE = (36, 120, 122)
BLUSH = (248, 150, 132)
SACK = (222, 192, 146)
SACK_D = (192, 158, 110)


def smooth(points, closed=True, steps=14):
    """Catmull-Rom spline through points, for blobby organic shapes."""
    pts = list(points)
    if closed:
        ext = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        ext = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    if closed:
        out.append(out[0])
    else:
        out.append(pts[-1])
    return [(x * S, y * S) for x, y in out]


def blob(d, points, fill, outline=None, width=7):
    d.polygon(smooth(points), fill=fill)
    if outline:
        d.line(smooth(points), fill=outline, width=width * S, joint="curve")


def ell(d, box, fill, outline=None, width=7):
    d.ellipse(B(*box), fill=fill,
              outline=outline, width=width * S if outline else 1)


def line(d, points, fill, width=7):
    d.line(P(*points), fill=fill, width=width * S, joint="curve")
    for x, y in (points[0], points[-1]):
        r = width / 2
        d.ellipse(B(x - r, y - r, x + r, y + r), fill=fill)


def arc_line(d, box, start, end, fill, width=7):
    d.arc(B(*box), start, end, fill=fill, width=width * S)


def flour_puffs(d, rng, cx, cy, spread, count, rmin=8, rmax=30, alpha=235):
    for _ in range(count):
        x = cx + rng.gauss(0, spread)
        y = cy + rng.gauss(0, spread * 0.55)
        r = rng.uniform(rmin, rmax)
        d.ellipse(B(x - r, y - r * 0.72, x + r, y + r * 0.72),
                  fill=FLOUR + (alpha,))


def speckles(d, rng, box, count, rmax=5, alpha=220):
    x0, y0, x1, y1 = box
    for _ in range(count):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y1)
        r = rng.uniform(1.6, rmax)
        d.ellipse(B(x - r, y - r, x + r, y + r), fill=FLOUR + (alpha,))


def steam_heart(d, cx, cy, scale=1.0):
    """A little heart of steam curling off the crust."""
    pts = []
    for i in range(41):
        t = i / 40 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * 1.55 * scale, cy - y * 1.55 * scale))
    d.line([(x * S, y * S) for x, y in pts], fill=(255, 252, 244, 215),
           width=int(7 * S * scale), joint="curve")


def background(img, d, rng):
    # Warm vertical gradient wall.
    for y in range(1024):
        t = y / 1023
        col = tuple(int(WALL_TOP[k] + (WALL_BOT[k] - WALL_TOP[k]) * t)
                    for k in range(3))
        d.line([(0, y * S), (1024 * S, y * S)], fill=col, width=S)
    # Faint tile grid on the backsplash band.
    for x in range(0, 1025, 128):
        line(d, [(x, 640), (x, 852)], TILE, 3)
    for y in (640, 712, 784, 852):
        line(d, [(0, y), (1024, y)], TILE, 3)
    # Arched window, left: morning light, kept simple.
    d.rounded_rectangle(B(66, 96, 292, 470), radius=110 * S,
                        fill=(255, 232, 178), outline=INK, width=8 * S)
    d.rounded_rectangle(B(92, 122, 266, 444), radius=88 * S,
                        fill=(255, 243, 205))
    ell(d, (118, 150, 196, 228), (255, 205, 92))          # sun
    blob(d, [(92, 444), (92, 372), (160, 330), (226, 366), (266, 340),
             (266, 444)], (196, 214, 150))               # hills
    line(d, [(179, 122), (179, 444)], INK, 6)
    line(d, [(92, 300), (266, 300)], INK, 6)
    # Curtains.
    blob(d, [(66, 96), (128, 110), (112, 250), (128, 380), (82, 470),
             (66, 380)], CORAL, INK, 6)
    blob(d, [(292, 96), (232, 112), (248, 250), (234, 380), (278, 470),
             (292, 380)], CORAL, INK, 6)
    # Shelf with jars, right: three shapes, no clutter.
    d.rounded_rectangle(B(742, 300, 968, 326), radius=10 * S,
                        fill=WOOD, outline=INK, width=6 * S)
    for x, h, col in ((772, 86, MINT), (838, 112, CORAL), (908, 74, AMBER)):
        d.rounded_rectangle(B(x, 300 - h, x + 48, 300), radius=14 * S,
                            fill=col, outline=INK, width=6 * S)
        d.rounded_rectangle(B(x + 4, 292 - h, x + 44, 308 - h),
                            radius=8 * S, fill=WOOD_D, outline=INK, width=5 * S)
        ell(d, (x + 10, 268 - h, x + 26, 300 - h), (255, 255, 255, 90))
    # Hanging utensils, far right, small.
    line(d, [(952, 420), (952, 500)], INK, 6)
    ell(d, (928, 500, 976, 566), MINT, INK, 6)
    line(d, [(884, 420), (884, 492)], INK, 6)
    d.rounded_rectangle(B(862, 492, 906, 560), radius=16 * S,
                        fill=WOOD_L, outline=INK, width=6 * S)
    # Counter: top surface and front, wood planks.
    d.rectangle(B(0, 852, 1024, 1024), fill=WOOD)
    d.rectangle(B(0, 852, 1024, 884), fill=WOOD_L)
    line(d, [(0, 852), (1024, 852)], INK, 8)
    line(d, [(0, 884), (1024, 884)], WOOD_D, 5)
    for x in range(90, 1024, 170):
        line(d, [(x, 890), (x - 26, 1024)], WOOD_D, 5)
    for y in (944, 992):
        line(d, [(0, y), (1024, y)], WOOD_D, 4)


def flour_sack(d, rng):
    """The opponent: a tipped-over flour sack, spilling its guts."""
    ell(d, (96, 812, 330, 884), (0, 0, 0, 46))            # shadow
    blob(d, [(128, 852), (118, 748), (150, 684), (196, 652), (252, 668),
             (298, 728), (286, 852)], SACK, INK, 7)
    # Rolled-down sack mouth with a stitched seam, flour heaped inside.
    blob(d, [(146, 700), (196, 664), (256, 680), (246, 720), (184, 730),
             (152, 726)], SACK_D, INK, 6)
    ell(d, (164, 672, 248, 712), FLOUR, INK, 5)           # flour inside
    line(d, [(132, 770), (292, 762)], SACK_D, 5)          # seam
    # Wheat sprig printed on the sack.
    line(d, [(208, 828), (208, 756)], (150, 104, 52), 6)
    for i, dy in enumerate(range(0, 58, 15)):
        for sgn in (-1, 1):
            ell(d, (208 + sgn * 20 - 11, 758 + dy, 208 + sgn * 20 + 11,
                    782 + dy), (196, 148, 74), INK, 4)
    # The spill: a white puddle with footprints of the crime.
    blob(d, [(250, 856), (330, 832), (420, 848), (452, 872), (380, 890),
             (282, 886)], FLOUR)
    speckles(d, rng, (240, 820, 470, 896), 46, 5)
    flour_puffs(d, rng, 210, 690, 46, 7, 8, 22, 200)


def rolling_pin_and_bowl(d):
    ell(d, (700, 836, 966, 884), (0, 0, 0, 40))
    # Mixing bowl with a last blob of dough, right of the robot.
    blob(d, [(716, 780), (872, 780), (848, 850), (742, 850)], MINT, INK, 7)
    ell(d, (716, 758, 872, 796), MINT_D, INK, 7)
    blob(d, [(748, 766), (786, 736), (832, 742), (848, 766)], CRUMB, INK, 6)
    # Rolling pin resting in front, dusted.
    line(d, [(726, 888), (928, 864)], WOOD_L, 34)
    line(d, [(726, 888), (928, 864)], INK, 3)
    line(d, [(700, 892), (734, 886)], WOOD_D, 16)
    line(d, [(920, 866), (954, 860)], WOOD_D, 16)
    ell(d, (770, 856, 880, 884), FLOUR + (190,))


def loaf_and_board(d, rng):
    """The trophy: a board tilting under a loaf that sags off its edge."""
    # Board, tilted down to the right under the weight.
    board = [(264, 420), (772, 362), (786, 404), (278, 464)]
    d.polygon(P(*board), fill=WOOD_L)
    d.line(P(*(board + [board[0]])), fill=INK, width=8 * S, joint="curve")
    line(d, [(300, 440), (752, 386)], WOOD_D, 4)
    # Handle hole end.
    ell(d, (282, 424, 316, 452), WOOD, INK, 5)
    # The loaf: a big golden blob leaning right, drooping over the edge.
    loaf = [(356, 402), (348, 322), (398, 252), (486, 214), (586, 216),
            (678, 254), (726, 318), (730, 392), (786, 438), (782, 516),
            (716, 536), (672, 470), (644, 408), (520, 420), (420, 420)]
    blob(d, loaf, CRUST, INK, 8)
    # Sagging fold lines where it gives up holding its shape, and a
    # stretch mark on the drooping tongue of crust.
    arc_line(d, (648, 336, 792, 512), 300, 120, CRUST_D, 7)
    arc_line(d, (616, 302, 748, 446), 310, 110, CRUST_D, 6)
    arc_line(d, (676, 420, 776, 528), 320, 100, CRUST_L, 6)
    # Pale scored slash across the top, opening like a grin.
    blob(d, [(420, 292), (500, 252), (596, 258), (640, 292), (560, 316),
             (466, 318)], CRUMB, CRUST_D, 6)
    line(d, [(446, 296), (616, 282)], CRUST_D, 5)
    # Crust shading and highlights.
    blob(d, [(368, 380), (380, 300), (420, 262), (436, 330), (420, 402)],
         CRUST_L + (150,))
    ell(d, (452, 228, 560, 262), (255, 226, 170, 140))
    speckles(d, rng, (380, 240, 700, 400), 60, 4, 150)   # flour on crust
    # One heroic crumb escaping.
    ell(d, (756, 520, 786, 550), CRUST_L, INK, 5)
    ell(d, (724, 566, 744, 586), CRUMB, INK, 4)
    # Steam: two lazy S-curls and a heart.
    for cx, cy in ((452, 176), (620, 158)):
        pts = [(cx + 20 * math.sin(i / 4.4), cy - i * 4.8)
               for i in range(20)]
        d.line([(x * S, y * S) for x, y in pts],
               fill=(255, 252, 244, 185), width=7 * S, joint="curve")
    steam_heart(d, 540, 118, 1.15)


def robot(d, rng):
    """The hero: tiny, earnest, dusted, hoisting with everything it has."""
    cx = 512
    # Soft shadow on the counter.
    ell(d, (cx - 190, 830, cx + 190, 892), (0, 0, 0, 52))
    # Legs and big proud feet, one toe tapping.
    line(d, [(cx - 52, 800), (cx - 58, 852)], MINT_D, 30)
    line(d, [(cx + 52, 800), (cx + 66, 848)], MINT_D, 30)
    blob(d, [(cx - 120, 884), (cx - 116, 838), (cx - 60, 826),
             (cx - 10, 844), (cx - 6, 884)], CORAL, INK, 7)
    blob(d, [(cx + 14, 880), (cx + 22, 834), (cx + 76, 824),
             (cx + 130, 842), (cx + 134, 880)], CORAL, INK, 7)
    ell(d, (cx - 104, 840, cx - 56, 858), (255, 255, 255, 110))
    ell(d, (cx + 34, 836, cx + 80, 852), (255, 255, 255, 110))
    # Body: a rounded enamel pot belly.
    blob(d, [(cx - 118, 826), (cx - 132, 706), (cx - 92, 636),
             (cx + 92, 636), (cx + 132, 706), (cx + 118, 826)],
         ENAMEL, INK, 8)
    # Apron, already losing to the flour.
    blob(d, [(cx - 88, 826), (cx - 96, 700), (cx - 58, 656),
             (cx + 58, 656), (cx + 96, 700), (cx + 88, 826)],
         APRON, INK, 7)
    line(d, [(cx - 58, 656), (cx - 30, 622)], INK, 7)    # apron straps
    line(d, [(cx + 58, 656), (cx + 30, 622)], INK, 7)
    d.rounded_rectangle(B(cx - 52, 748, cx + 52, 812), radius=16 * S,
                        fill=APRON_D, outline=INK, width=6 * S)  # pocket
    # A tiny wheat sprig embroidered on the pocket.
    line(d, [(cx, 800), (cx, 762)], (196, 148, 74), 5)
    for dy in (0, 13, 26):
        for sgn in (-1, 1):
            ell(d, (cx + sgn * 13 - 8, 764 + dy, cx + sgn * 13 + 8,
                    780 + dy), (222, 176, 96), INK, 3)
    # Flour handprints and dust all over the apron.
    flour_puffs(d, rng, cx - 40, 716, 34, 6, 9, 24, 235)
    flour_puffs(d, rng, cx + 48, 788, 28, 5, 8, 20, 235)
    speckles(d, rng, (cx - 92, 664, cx + 92, 822), 70, 5)
    # Arms hoisted wide overhead, clear of the head so the hoist reads:
    # elbows bowed out, hands gripping the board near its two ends.
    line(d, [(cx - 108, 676), (cx - 214, 572), (cx - 206, 458)], MINT, 42)
    line(d, [(cx + 108, 676), (cx + 222, 562), (cx + 208, 428)], MINT, 42)
    # Mitten hands gripping under the board, fingers curled over the top.
    ell(d, (cx - 246, 424, cx - 166, 488), ENAMEL, INK, 7)
    ell(d, (cx + 168, 394, cx + 248, 458), ENAMEL, INK, 7)
    for dx in (-232, -206, -180):
        arc_line(d, (cx + dx, 410, cx + dx + 36, 456), 180, 360, INK, 6)
    for dx in (182, 208, 234):
        arc_line(d, (cx + dx, 380, cx + dx + 36, 426), 180, 360, INK, 6)
    speckles(d, rng, (cx - 246, 390, cx + 248, 488), 26, 4)
    # Head: one big hopeful dome.
    ell(d, (cx - 156, 448, cx + 156, 668), ENAMEL, INK, 9)
    ell(d, (cx - 156, 448, cx + 156, 668), None)
    # Ear caps / side dials.
    ell(d, (cx - 192, 532, cx - 140, 606), MINT, INK, 7)
    ell(d, (cx + 140, 532, cx + 192, 606), MINT, INK, 7)
    ell(d, (cx - 178, 556, cx - 154, 582), CORAL, INK, 5)
    ell(d, (cx + 154, 556, cx + 178, 582), CORAL, INK, 5)
    # Face screen: a warm dark visor the eyes glow in.
    blob(d, [(cx - 118, 612), (cx - 126, 522), (cx - 70, 478),
             (cx + 70, 478), (cx + 126, 522), (cx + 118, 612),
             (cx + 60, 640), (cx - 60, 640)], (58, 52, 72), INK, 7)
    # Left eye: wide, hopeful, teal, looking up at the loaf.
    ell(d, (cx - 92, 516, cx - 30, 584), TEAL_EYE)
    ell(d, (cx - 92, 516, cx - 30, 584), (120, 230, 220, 70))
    ell(d, (cx - 74, 528, cx - 48, 556), (255, 255, 255))
    ell(d, (cx - 44, 556, cx - 34, 568), (255, 255, 255, 200))
    # Right eye: glowing amber, squinting with pride -- a happy crescent
    # under a heavy proud lid.
    ell(d, (cx + 28, 512, cx + 96, 588), (255, 150, 30, 90))   # glow halo
    arc_line(d, (cx + 34, 524, cx + 92, 582), 15, 165, AMBER, 17)
    arc_line(d, (cx + 34, 524, cx + 92, 582), 15, 165,
             (255, 214, 120), 7)
    line(d, [(cx + 30, 512), (cx + 96, 500)], (255, 252, 244), 10)  # lid
    # Raised hopeful brow over the wide eye.
    arc_line(d, (cx - 96, 492, cx - 26, 532), 200, 330,
             (255, 252, 244), 9)
    # Small open grin, one tooth, utterly delighted.
    blob(d, [(cx - 34, 596), (cx + 36, 592), (cx + 26, 626),
             (cx - 22, 628)], (255, 252, 244))
    d.rounded_rectangle(B(cx - 12, 594, cx + 10, 612), radius=5 * S,
                        fill=(255, 255, 255), outline=INK, width=4 * S)
    # Blush lights.
    ell(d, (cx - 122, 584, cx - 84, 610), BLUSH + (200,))
    ell(d, (cx + 86, 580, cx + 124, 606), BLUSH + (200,))
    # Flour dusted across the face and dome: the lost fight, worn proudly.
    flour_puffs(d, rng, cx - 96, 486, 30, 6, 9, 26, 240)
    flour_puffs(d, rng, cx + 104, 616, 24, 5, 8, 20, 235)
    blob(d, [(cx - 140, 540), (cx - 118, 486), (cx - 76, 466),
             (cx - 92, 522), (cx - 122, 562)], FLOUR + (225,))
    speckles(d, rng, (cx - 150, 452, cx + 150, 660), 90, 5)
    # Antenna with a tiny wheat-gold bulb, bent from the effort.
    line(d, [(cx + 84, 462), (cx + 118, 404), (cx + 150, 392)], INK, 8)
    ell(d, (cx + 132, 368, cx + 172, 408), AMBER, INK, 6)
    ell(d, (cx + 142, 376, cx + 156, 390), (255, 255, 255, 190))


def render(path):
    rng = random.Random(20261214)
    img = Image.new("RGB", (1024 * S, 1024 * S), WALL_TOP)
    d = ImageDraw.Draw(img, "RGBA")
    background(img, d, rng)
    # Warm light wash from the window.
    wash = Image.new("RGBA", img.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    wd.polygon(P((120, 140), (300, 200), (760, 760), (300, 900)),
               fill=(255, 226, 160, 46))
    img.paste(Image.alpha_composite(img.convert("RGBA"), wash)
              .convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    flour_sack(d, rng)
    rolling_pin_and_bowl(d)
    robot(d, rng)
    loaf_and_board(d, rng)
    # Flour still hanging in the air around the hero.
    flour_puffs(d, rng, 330, 470, 60, 8, 7, 20, 170)
    flour_puffs(d, rng, 706, 500, 54, 8, 7, 20, 170)
    speckles(d, rng, (240, 180, 800, 700), 130, 4, 150)
    # Gentle vignette to keep the eye in the middle.
    vig = Image.new("L", img.size, 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse(B(-260, -300, 1284, 1180), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(90 * S))
    dark = Image.new("RGB", img.size, (96, 52, 30))
    img = Image.composite(img, dark, vig)
    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save(path, "PNG", optimize=True)


if __name__ == "__main__":
    render("entry.png")
    print("rendered entry.png")
