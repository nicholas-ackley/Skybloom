"""Makes the moving-water frames for the village fountain from Nick's drawing.

Run from the repo root:  python3 tools/art/animate_fountain.py
Reads  skybloom-game/assets/Objects/Fountain/fountain_still.png (never changed)
Writes skybloom-game/assets/Objects/Fountain/fountain_sheet.png: 8 frames of 64x56, side by side.
Only water moves, only the drawing's own colours are used, and frame 1 is the drawing itself.
Running it again overwrites the sheet, including any frames you painted by hand. Needs Pillow.
"""

import math
import os

from PIL import Image

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                      "skybloom-game", "assets", "Objects", "Fountain")
FRAMES = 8
WHITE, WATER, DEEP = (225, 225, 230, 255), (91, 190, 228, 255), (35, 147, 190, 255)
WET = (WHITE, WATER, DEEP)
CLEAR = (0, 0, 0, 0)

# The big pool, as an oval: middle, half width, half height
POOL_X, POOL_Y, POOL_RX, POOL_RY = 31.5, 30.5, 20.5, 12.0
RING = 14.5 / POOL_RX  # how far out the drawn ripple is, 0 = middle, 1 = edge
RING_GAP = 0.36        # distance between two ripples
# Where a drop flies on the left side (the right side is mirrored). These are the drawn drops.
DROP_PATHS = (((29, 5), (26, 6), (23, 8), (20, 10), (20, 14), (21, 17)),
              ((22, 12), (23, 15), (24, 18)), ((26, 17),))


def in_small_bowls(x, y):
    """The two upper bowls and the splashes at the foot of the column."""
    return (22 <= x <= 41 and y <= 31 and not (y <= 24 and (x <= 25 or x >= 38))) or (27 <= x <= 36 and y <= 37)


def neighbours(img, x, y, colours):
    found = [img.getpixel((x + dx, y + dy)) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    return [c for c in found if c in colours]


def without_drops(still):
    img = still.copy()
    colours = {c for _, c in still.getcolors()}
    for path in DROP_PATHS:
        for x, y in path:
            for px in (x, 63 - x):
                around = [c for c in neighbours(still, px, y, colours) if c != WHITE]
                img.putpixel((px, y), max(sorted(set(around)), key=around.count))
    return img


def without_ripple(img, pool):
    """Fills the drawn ripple with the water around it."""
    img = img.copy()
    left = [p for p in pool if img.getpixel(p) == WHITE]
    while left:
        fill = {}
        for x, y in left:
            around = neighbours(img, x, y, (WATER, DEEP))
            if around:
                fill[x, y] = max((WATER, DEEP), key=around.count)
        if not fill:
            break
        for p, colour in fill.items():
            img.putpixel(p, colour)
        left = [p for p in left if p not in fill]
    return img


def draw_ripples(img, pool, step):
    for x, y in pool:
        dx, dy = (x - POOL_X) / POOL_RX, (y - POOL_Y) / POOL_RY
        out = math.hypot(dx, dy)
        for ring in (RING - RING_GAP + step * RING_GAP, RING + step * RING_GAP):
            if abs(out - ring) > 0.047 or ring > 0.98:
                continue
            if ring > 0.84 and int((math.atan2(dy, abs(dx)) + math.pi) * 5) % 2:
                continue  # breaks up as it reaches the edge
            img.putpixel((x, y), WHITE)


def draw_drops(img, step):
    for path in DROP_PATHS:
        for i, (x, y) in enumerate(path):
            if i + 1 < len(path):
                nx, ny = path[i + 1]
            else:
                nx, ny = x, y + 3
                if step >= 0.5:
                    continue  # it landed
            px, py = round(x + (nx - x) * step), round(y + (ny - y) * step)
            img.putpixel((px, py), WHITE)
            img.putpixel((63 - px, py), WHITE)


def flow(img, base):
    """Slides the water in the small bowls and splashes down one pixel."""
    for x in range(22, 42):
        run = []
        for y in range(16, 39):
            wet = in_small_bowls(x, y) and base.getpixel((x, y)) in WET
            if wet:
                run.append(y)
            if run and not wet:
                for i, at in enumerate(run):
                    img.putpixel((x, at), base.getpixel((x, run[i - 1])))
                run = []


def bob(img, base):
    """The water on top jumps up one pixel."""
    for x in range(25, 39):
        for y in range(8, 13):
            colour = base.getpixel((x, y + 1))
            if colour in WET or colour == CLEAR:
                img.putpixel((x, y), colour)


def main():
    still = Image.open(os.path.join(FOLDER, "fountain_still.png")).convert("RGBA")
    w, h = still.size
    dry = without_drops(still)
    pool = [(x, y) for y in range(19, 43) for x in range(w)
            if dry.getpixel((x, y)) in WET and not in_small_bowls(x, y)]
    calm = without_ripple(dry, pool)

    sheet = Image.new("RGBA", (w * FRAMES, h))
    for f in range(FRAMES):
        img = still
        if f:
            img = calm.copy()
            draw_ripples(img, pool, f / FRAMES)
            if f // 2 % 2:
                flow(img, calm)
                bob(img, calm)
            draw_drops(img, f * 2 % FRAMES / FRAMES)
        sheet.paste(img, (w * f, 0))
    sheet.save(os.path.join(FOLDER, "fountain_sheet.png"))


if __name__ == "__main__":
    main()
