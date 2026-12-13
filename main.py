#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A flat-illustration scene drawn with Pillow at 4x and downscaled for clean
edges: a birthday cake with a paw-shaped crater in its pink frosting, a
trail of pink pawprints across the floor, and an orange cat sitting
statue-still beside it -- paws together, tail neatly curled, eyes glancing
away -- with pink frosting on its muzzle and one front paw. One substance
tells the whole story, so the joke reads at thumbnail size with no caption.
Writes /output/entry.png (1024x1024, well under the 1 MiB gate).
"""

import math
import os

from PIL import Image, ImageChops, ImageDraw

S = 4  # supersampling factor; everything is drawn in 1024-space, scaled by S
W = H = 1024

TEAL = (18, 66, 74)
TEAL_DARK = (12, 48, 55)
CREAM = (246, 228, 196)
FLOOR_LINE = (222, 196, 152)
PINK = (244, 114, 164)
PINK_DARK = (214, 74, 130)
PINK_DEEP = (178, 44, 100)
SPONGE = (250, 214, 150)
ORANGE = (238, 138, 52)
ORANGE_DARK = (205, 104, 34)
ORANGE_DEEP = (168, 78, 24)
WHITE = (255, 248, 236)
INK = (38, 30, 34)
YELLOW = (252, 199, 84)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def ellipse(d, cx, cy, rx, ry, fill):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill)


def circle(d, cx, cy, r, fill):
    ellipse(d, cx, cy, r, r, fill)


def rrect(d, x0, y0, x1, y1, r, fill):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=r * S, fill=fill)


def poly(d, pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def line(d, pts, fill, width):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(width * S),
           joint="curve")


def arc(d, cx, cy, rx, ry, start, end, fill, width):
    d.arc(box(cx - rx, cy - ry, cx + rx, cy + ry), start, end,
          fill=fill, width=int(width * S))


def pawprint(img, cx, cy, size, angle, fill, squash=1.0):
    """One pawprint: a main pad plus four toes, rotated by `angle` degrees.

    `squash` flattens it vertically for prints lying on a horizontal surface
    seen at an angle (the cake top, the floor), so they read as pressed-in
    rather than pasted-on.
    """
    layer = Image.new("RGBA", (int(size * 4 * S), int(size * 4 * S)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = size * 2 * S
    # one big oval pad, with four separate oval toes arched clear above it
    # (gaps between every toe and the pad, so it reads as a pawprint --
    # not a blob -- even at thumbnail size)
    d.ellipse([c - size * 0.60 * S, c - size * 0.02 * S,
               c + size * 0.60 * S, c + size * 0.82 * S], fill=fill + (255,))
    for dx, dy in ((-0.70, -0.42), (-0.24, -0.62), (0.24, -0.62), (0.70, -0.42)):
        d.ellipse([c + (dx - 0.20) * size * S, c + (dy - 0.28) * size * S,
                   c + (dx + 0.20) * size * S, c + (dy + 0.28) * size * S],
                  fill=fill + (255,))
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    if squash != 1.0:
        layer = layer.resize((layer.width, int(layer.height * squash)),
                             Image.BICUBIC)
    img.alpha_composite(layer, (int(cx * S - layer.width / 2),
                                int(cy * S - layer.height / 2)))


def blob(d, cx, cy, rx, ry, fill, wobble=0.16, seed=0):
    """An organic frosting smear: a wobbled closed curve."""
    pts = []
    for i in range(40):
        t = i / 40 * 2 * math.pi
        k = 1 + wobble * math.sin(3 * t + seed) + 0.08 * math.sin(5 * t + seed * 2)
        pts.append((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t)))
    poly(d, pts, fill)


def draw_room(d):
    d.rectangle(box(0, 0, W, 712), fill=TEAL)
    d.rectangle(box(0, 712, W, H), fill=CREAM)
    d.rectangle(box(0, 700, W, 716), fill=TEAL_DARK)
    for y in (792, 880, 968):  # quiet floor boards
        line(d, [(0, y), (W, y)], FLOOR_LINE, 5)
    ellipse(d, 512, 892, 470, 96, (238, 210, 164))  # rug
    ellipse(d, 512, 892, 470, 96, (238, 210, 164))


def draw_cake(img, d):
    cx = 292
    ellipse(d, cx, 836, 252, 40, (196, 168, 128))          # shadow
    ellipse(d, cx, 812, 246, 44, WHITE)                    # plate
    ellipse(d, cx, 806, 246, 44, (232, 222, 204))
    # body: sponge sides under a pink frosting coat
    d.rectangle(box(cx - 188, 566, cx + 188, 792), fill=PINK_DARK)
    ellipse(d, cx, 792, 188, 42, PINK_DARK)
    d.rectangle(box(cx - 188, 640, cx + 188, 700), fill=SPONGE)  # sponge layer
    ellipse(d, cx, 700, 188, 30, SPONGE)
    d.rectangle(box(cx - 188, 566, cx + 188, 640), fill=PINK)
    # frosting top
    ellipse(d, cx, 566, 196, 58, PINK)
    ellipse(d, cx, 558, 196, 58, (250, 140, 184))
    # drips down the front
    for x, ln in ((-150, 54), (-96, 84), (-38, 60), (24, 92), (84, 58), (140, 80)):
        rrect(d, cx + x - 17, 584, cx + x + 17, 584 + ln, 17, PINK)
    # sprinkles, kept clear of the crater
    for x, y, col, a in ((-140, 540, TEAL, 20), (-96, 574, YELLOW, -30),
                         (118, 536, YELLOW, 40), (152, 572, TEAL, -15),
                         (-160, 578, WHITE, 55), (84, 588, WHITE, 25)):
        dx, dy = 13 * math.cos(math.radians(a)), 13 * math.sin(math.radians(a))
        line(d, [(cx + x - dx, y - dy), (cx + x + dx, y + dy)], col, 9)
    # candles
    for x, tilt in ((-104, -6), (0, 0), (104, 6)):
        line(d, [(cx + x, 548), (cx + x + tilt, 452)], WHITE, 17)
        line(d, [(cx + x - 2, 520), (cx + x + tilt - 2, 478)], PINK_DARK, 6)
        fx, fy = cx + x + tilt, 428
        poly(d, [(fx, fy - 30), (fx + 14, fy + 8), (fx, fy + 20),
                 (fx - 14, fy + 8)], YELLOW)
        circle(d, fx, fy + 6, 7, (255, 238, 170))
    # one big bite scooped out of the front-top edge facing the cat: a
    # circular notch cut through the pink frosting, cream sponge showing
    # inside. Masked to the cake silhouette so the scoop never paints
    # outside the cake.
    bite = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(bite)
    circle(bd, cx + 182, 610, 82, SPONGE)
    circle(bd, cx + 168, 622, 62, (252, 226, 175))
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.rectangle(box(cx - 188, 566, cx + 188, 792), fill=255)
    md.ellipse(box(cx - 196, 508, cx + 196, 624), fill=255)
    md.ellipse(box(cx - 188, 750, cx + 188, 834), fill=255)
    bite.putalpha(ImageChops.multiply(bite.getchannel("A"), mask))
    img.alpha_composite(bite)
    # the crime scene: a pawprint pressed into the frosting in the same
    # bright pink as the trail and the muzzle, toes pointing toward the
    # cat, flattened by the cake-top perspective
    pawprint(img, cx - 56, 566, 68, -65, PINK, squash=0.62)


def draw_trail(img):
    # Big pink pawprints stride across the foreground from the cake plate
    # straight to the cat's own front paw -- the whole alibi, undone.
    # Drawn last so they sit on top of rug and shadow, in the front plane.
    # bright frosting pink, exactly the muzzle/cake pink; toes rotated to
    # point along the walk from the cake to the cat's pink front paw
    steps = [(380, 910, 44, -58), (462, 952, 47, -72), (540, 916, 49, -84),
             (598, 958, 51, -88)]
    for x, y, size, angle in steps:
        pawprint(img, x, y, size, angle, PINK, squash=0.9)


def draw_cat(img, d):
    cx = 756
    ellipse(d, cx, 924, 216, 34, (196, 168, 128))          # shadow
    # tail curled neatly around the right side, tip resting in front
    arc(d, cx + 6, 800, 196, 118, -38, 168, ORANGE_DARK, 46)
    arc(d, cx + 6, 800, 196, 118, -38, 60, ORANGE, 40)
    for a in (118, 142, 164):  # tail stripes
        x = cx + 6 + 196 * math.cos(math.radians(a))
        y = 800 + 118 * math.sin(math.radians(a))
        line(d, [(x - 8, y - 20), (x + 8, y + 20)], ORANGE_DEEP, 13)
    # haunches and body, sitting statue-straight
    ellipse(d, cx - 128, 806, 92, 118, ORANGE_DARK)
    ellipse(d, cx + 128, 806, 92, 118, ORANGE_DARK)
    poly(d, [(cx - 138, 902), (cx - 150, 640), (cx - 96, 492), (cx + 96, 492),
             (cx + 150, 640), (cx + 138, 902)], ORANGE)
    ellipse(d, cx, 640, 150, 212, ORANGE)
    ellipse(d, cx, 700, 92, 168, WHITE)                    # chest
    for i, y in enumerate((560, 606, 652)):                # flank stripes
        line(d, [(cx - 146, y), (cx - 104, y + 16)], ORANGE_DEEP, 13)
        line(d, [(cx + 146, y), (cx + 104, y + 16)], ORANGE_DEEP, 13)
    # front legs pressed together, very proper
    rrect(d, cx - 66, 668, cx - 6, 896, 28, ORANGE)
    rrect(d, cx + 6, 668, cx + 66, 896, 28, ORANGE)
    line(d, [(cx, 700), (cx, 884)], ORANGE_DEEP, 6)
    ellipse(d, cx - 38, 904, 50, 27, WHITE)                # right paw, clean
    ellipse(d, cx + 38, 904, 50, 27, WHITE)
    # ...except the left paw, coated in pink frosting, with a drip
    blob(d, cx - 40, 898, 52, 30, PINK, seed=2)
    blob(d, cx - 56, 870, 24, 34, PINK, seed=5)
    for dx in (-20, 0, 20):
        line(d, [(cx + 38 + dx, 890), (cx + 38 + dx, 910)], ORANGE_DEEP, 5)
        line(d, [(cx - 40 + dx, 888), (cx - 40 + dx, 908)], PINK_DEEP, 5)
    # ears
    poly(d, [(cx - 148, 330), (cx - 168, 168), (cx - 44, 248)], ORANGE)
    poly(d, [(cx + 148, 330), (cx + 168, 168), (cx + 44, 248)], ORANGE)
    poly(d, [(cx - 132, 306), (cx - 142, 206), (cx - 66, 256)], PINK)
    poly(d, [(cx + 132, 306), (cx + 142, 206), (cx + 66, 256)], PINK)
    # head
    ellipse(d, cx, 372, 172, 150, ORANGE)
    ellipse(d, cx - 128, 438, 62, 52, ORANGE)              # cheeks
    ellipse(d, cx + 128, 438, 62, 52, ORANGE)
    ellipse(d, cx, 452, 96, 66, WHITE)                     # muzzle
    for dx in (-46, 0, 46):                                # forehead stripes
        line(d, [(cx + dx, 238), (cx + dx, 282)], ORANGE_DEEP, 14)
    line(d, [(cx - 164, 392), (cx - 124, 404)], ORANGE_DEEP, 12)
    line(d, [(cx + 164, 392), (cx + 124, 404)], ORANGE_DEEP, 12)
    # raised innocent brows
    arc(d, cx - 72, 330, 42, 30, 200, 335, ORANGE_DEEP, 11)
    arc(d, cx + 72, 330, 42, 30, 205, 340, ORANGE_DEEP, 11)
    # big eyes glancing up and away from the cake -- who, me?
    for ex in (cx - 72, cx + 72):
        ellipse(d, ex, 372, 37, 44, WHITE)
        circle(d, ex + 17, 356, 20, INK)  # pupils glancing away from the cake
        circle(d, ex + 24, 348, 7, WHITE)
    # nose and a tiny, blameless mouth
    poly(d, [(cx - 17, 438), (cx + 17, 438), (cx, 458)], PINK_DARK)
    arc(d, cx - 18, 456, 19, 15, 15, 165, INK, 6)
    arc(d, cx + 18, 456, 19, 15, 15, 165, INK, 6)
    # frosting smeared across the muzzle: the giveaway on the culprit
    blob(d, cx + 52, 472, 58, 30, PINK, seed=1)
    blob(d, cx - 34, 486, 40, 20, PINK, seed=4)
    blob(d, cx + 96, 436, 24, 34, PINK, seed=3)
    circle(d, cx + 20, 500, 11, PINK)
    # whiskers, unbothered
    for side in (-1, 1):
        for dy, tilt in ((-16, -14), (2, 0), (20, 14)):
            line(d, [(cx + side * 62, 452 + dy),
                     (cx + side * 196, 452 + dy + tilt)], WHITE, 6)
    # a halo, worn a little too proudly: perfectly, implausibly innocent
    arc(d, cx, 138, 104, 30, 0, 360, YELLOW, 15)
    arc(d, cx, 138, 104, 30, 200, 340, (255, 226, 140), 15)


def place_subject(img, draw_fn, scale, anchor, target):
    """Draw a subject on its own layer, scale it up, and place its anchor
    point at `target` (both in 1024-space), so cake and cat can grow ~15%
    and shift up without redrawing every coordinate."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_fn(layer, ImageDraw.Draw(layer))
    layer = layer.resize((int(img.width * scale), int(img.height * scale)),
                         Image.LANCZOS)
    img.alpha_composite(layer, (int((target[0] - anchor[0] * scale) * S),
                                int((target[1] - anchor[1] * scale) * S)))


def main():
    img = Image.new("RGBA", (W * S, H * S), TEAL + (255,))
    d = ImageDraw.Draw(img)
    draw_room(d)
    # cake and cat scaled up ~15% and shifted up to fill the frame;
    # the halo stays whole inside the top edge
    place_subject(img, draw_cake, 1.14, (292, 700), (280, 648))
    place_subject(img, draw_cat, 1.15, (756, 100), (748, 22))
    draw_trail(img)
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    path = "/output/entry.png"
    out.save(path, format="PNG", optimize=True)
    # sealed-gate guard: dimensions and file size, checked on the real file
    assert out.size[0] <= 1024 and out.size[1] <= 1024, out.size
    size = os.path.getsize(path)
    assert size <= 1024 * 1024, size
    print(f"wrote {path}: {out.size[0]}x{out.size[1]}, {size} bytes")


if __name__ == "__main__":
    main()
