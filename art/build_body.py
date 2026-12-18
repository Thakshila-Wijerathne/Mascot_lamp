from PIL import Image, ImageDraw
from design import Grid, render

BW, BH = 44, 62


def img_to_grid(img):
    g = Grid(img.width, img.height)
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            g.p[y][x] = 1 if px[x, y] else 0
    return g


def outline(mask):
    """Boundary pixels of a filled mask (8-neighbour test)."""
    out = Grid(mask.w, mask.h)
    for y in range(mask.h):
        for x in range(mask.w):
            if mask.p[y][x]:
                for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    if not mask.get(x+dx, y+dy):
                        out.p[y][x] = 1
                        break
    return out


# ---- silhouette (filled) ----
sil = Image.new("1", (BW, BH), 0)
d = ImageDraw.Draw(sil)
d.ellipse([2, 7, 41, 40], fill=1)          # head / hood (40 x 35)
d.ellipse([1, 2, 13, 14], fill=1)          # left ear
d.ellipse([30, 2, 42, 14], fill=1)         # right ear
d.rounded_rectangle([11, 36, 32, 55], radius=5, fill=1)   # body
d.ellipse([6, 40, 14, 50], fill=1)         # left arm
d.ellipse([29, 40, 37, 50], fill=1)        # right arm
d.ellipse([10, 52, 20, 59], fill=1)        # left foot
d.ellipse([23, 52, 33, 59], fill=1)        # right foot
silg = img_to_grid(sil)
art = outline(silg)

# ---- details ----
det = Image.new("1", (BW, BH), 0)
d2 = ImageDraw.Draw(det)
d2.ellipse([8, 15, 35, 37], outline=1)     # face opening
d2.ellipse([4, 5, 10, 11], outline=1)      # inner ear L
d2.ellipse([33, 5, 39, 11], outline=1)     # inner ear R

# seams between body parts

d2.line([21, 53, 22, 57], fill=0)
art.blit(img_to_grid(det), 0, 0)

# separate arms from body with a line, and feet from each other
# short arm creases (hint where arms meet body)
for y in range(44, 47):
    art.set(13, y); art.set(30, y)
for x in range(13, 31):
    pass
# clear body-top line under chin (head overlaps body)
# sprout on top of head (hand-drawn)
sprout = [".##.....##.",
          "#..#...#..#",
          ".#..#.#..#.",
          "..##.#.##..",
          ".....#.....",
          ".....#.....",
          ".....#....."]
for yy, row in enumerate(sprout):
    for xx, c in enumerate(row):
        art.set(16 + xx, yy, 1 if c == "#" else art.get(16 + xx, yy))
belly = [".##.##.",
         "#######",
         "#######",
         ".#####.",
         "..###..",
         "...#..."]
for yy, row in enumerate(belly):
    for xx, c in enumerate(row):
        if c == "#":
            art.set(19 + xx, 43 + yy)
render(art, "body.png", 10)
open("body.txt", "w").write("\n".join(art.ascii()))
