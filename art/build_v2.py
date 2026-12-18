"""Mascot v2: body without feet + separate feet/face/book parts for animation."""
from PIL import Image, ImageDraw
from design import Grid, from_ascii, render
import faces as F

BW, BH = 44, 55        # body (no feet)
AV_H = 62              # full avatar height incl. feet


def img_to_grid(img):
    g = Grid(img.width, img.height)
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            g.p[y][x] = 1 if px[x, y] else 0
    return g


def outline(mask):
    out = Grid(mask.w, mask.h)
    for y in range(mask.h):
        for x in range(mask.w):
            if mask.p[y][x]:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if not mask.get(x + dx, y + dy):
                        out.p[y][x] = 1
                        break
    return out


# ---------------- BODY ----------------
sil = Image.new("1", (BW, BH), 0)
d = ImageDraw.Draw(sil)
d.ellipse([2, 7, 41, 40], fill=1)
d.ellipse([1, 2, 13, 14], fill=1)
d.ellipse([30, 2, 42, 14], fill=1)
d.rounded_rectangle([11, 36, 32, 54], radius=5, fill=1)
d.ellipse([6, 40, 14, 50], fill=1)
d.ellipse([29, 40, 37, 50], fill=1)
art = outline(img_to_grid(sil))
det = Image.new("1", (BW, BH), 0)
d2 = ImageDraw.Draw(det)
d2.ellipse([8, 15, 35, 37], outline=1)     # face opening
d2.ellipse([4, 5, 10, 11], outline=1)
d2.ellipse([33, 5, 39, 11], outline=1)
art.blit(img_to_grid(det), 0, 0)
for y in range(44, 47):
    art.set(13, y); art.set(30, y)
sprout = [".##.....##.",
          "#..#...#..#",
          ".#..#.#..#.",
          "..##.#.##..",
          ".....#.....",
          ".....#.....",
          ".....#....."]
for yy, row in enumerate(sprout):
    for xx, c in enumerate(row):
        if c == "#":
            art.set(16 + xx, yy)
belly = [".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."]
for yy, row in enumerate(belly):
    for xx, c in enumerate(row):
        if c == "#":
            art.set(19 + xx, 43 + yy)
BODY = art.ascii()

# ---------------- FEET (28 x 8, placed at x=8, y=54) ----------------
def feet(lx, ly, rx, ry):
    img = Image.new("1", (28, 8), 0)
    dd = ImageDraw.Draw(img)
    dd.ellipse([lx, ly, lx + 9, ly + 6], outline=1)
    dd.ellipse([rx, ry, rx + 9, ry + 6], outline=1)
    return img_to_grid(img).ascii()

FEET_STAND = feet(3, 0, 15, 0)
FEET_RUN1 = feet(0, 0, 18, 1)     # back foot left, front foot right
FEET_RUN2 = feet(6, 1, 12, 0)     # feet passing each other
FEET_DX, FEET_DY = 8, 54

# ---------------- extra FACES (22 x 16) ----------------
def make(eye_l, eye_r, mouth, mx, my, extra=()):
    f = F.blank()
    F.put(f, eye_l, 0, 0)
    F.put(f, eye_r, 12, 0)
    F.put(f, mouth, mx, my)
    for rows, x, y in extra:
        F.put(f, rows, x, y)
    return F.finish(f)

SQUEEZE_L = ["..........", "..........", "#.........", ".##.......", "...###....",
             ".##.......", "#.........", "..........", "..........", ".........."]
SQUEEZE_R = [r[::-1] for r in SQUEEZE_L]
FACE_OUCH = make(SQUEEZE_L, SQUEEZE_R, [".####.", "#....#", "#....#", ".####."], 8, 11)

CRY_L = ["..........", "..........", "..........", "#........#", ".##....##.",
         "...####...", "..........", "..........", "..........", ".........."]
# crying: closed upside-down arcs, big wail mouth, tear streams (2 frames)
FACE_CRY1 = make(CRY_L, CRY_L, ["..####..", ".#....#.", "#......#", "########"], 7, 11,
                 extra=[(["#", ".", "#", "."], 2, 7), (["#", ".", "#", "."], 19, 7)])
FACE_CRY2 = make(CRY_L, CRY_L, ["..####..", ".#....#.", "#......#", "########"], 7, 11,
                 extra=[([".", "#", ".", "#"], 2, 7), ([".", "#", ".", "#"], 19, 7)])

READ_EYE = ["..........", "..........", "..........", "..........", "..........",
            "#........#", ".##....##.", "...####...", "..........", ".........."]
FACE_READ = make(F.EYE_DOWN, F.EYE_DOWN, ["#..#", ".##."], 9, 13)
DROWSY = ["..........", "..........", "..........", "##########", "#.######.#",
          "#.######.#", "#..####..#", ".##....##.", "...####...", ".........."]
FACE_DROWSY = make(DROWSY, DROWSY, [".##.", "#..#", ".##."], 9, 12)

# ---------------- BOOK (held over the belly), 24 x 12 ----------------
# 'o' = force pixel OFF (hides the body behind the book)
def book(flip=False):
    g = [["o"] * 24 for _ in range(12)]
    def on(x, y):
        if 0 <= x < 24 and 0 <= y < 12:
            g[y][x] = "#"
    for x in range(2, 11): on(x, 1)                 # left page top
    on(1, 2); on(11, 2)
    for y in range(2, 11): on(1, y); on(11, y); on(12, y)   # left edge + spine
    for x in range(1, 23): on(x, 10)                # bottom
    for x, y in ((3, 3), (5, 3), (7, 3), (9, 3), (3, 5), (5, 5), (7, 5), (3, 7), (5, 7), (7, 7), (9, 7)):
        on(x, y)                                     # text dots, left page
    if not flip:
        for x in range(13, 22): on(x, 1)
        on(22, 2)
        for y in range(2, 11): on(22, y)
        for x, y in ((14, 3), (16, 3), (18, 3), (20, 3), (14, 5), (16, 5), (18, 5), (14, 7), (16, 7), (18, 7), (20, 7)):
            on(x, y)
    else:
        # right page lifting up from the spine
        for i in range(8):
            on(13 + i, 9 - i)
        for x in range(20, 23): on(x, 1)
        for y in range(1, 11): on(22, y)
        on(21, 2)
    return ["".join(r) for r in g]

BOOK_OPEN = book(False)
BOOK_FLIP = book(True)
BOOK_DX, BOOK_DY = 10, 39

# ---------------- small free sprites ----------------
IMPACT = [
    "#.....#.....#",
    ".#....#....#.",
    "..#.......#..",
    ".............",
    "###.......###",
]
STAR = [
    "..#..",
    "#.#.#",
    ".###.",
    "#.#.#",
    "..#..",
]
Z_BIG = ["#####", "...#.", "..#..", ".#...", "#####"]
Z_SMALL = ["###", ".#.", "###"]
WAAH_DROP = [".#.", "###", "###", ".#."]

# ---------------- PILLOW (hugged against the belly), 28 x 17 ----------------
def pillow():
    W2, H2 = 28, 17
    g = [["."] * W2 for _ in range(H2)]
    img = Image.new("1", (W2, H2), 0)
    dd = ImageDraw.Draw(img)
    dd.rounded_rectangle([2, 2, 25, 14], radius=4, fill=1)
    fill = img_to_grid(img)
    edge = outline(fill)
    for y in range(H2):
        for x in range(W2):
            if fill.p[y][x]:
                g[y][x] = "#" if edge.p[y][x] else "o"
    for x, y in ((1, 1), (0, 0), (26, 1), (27, 0), (1, 15), (0, 16), (26, 15), (27, 16)):
        g[y][x] = "#"                                  # corner tufts
    for x in range(9, 19):
        g[8][x] = "#" if x % 3 else "o"                # soft crease
    # paws hugging from both sides
    for px in (0, 22):
        for (x, y) in ((1, 5), (2, 4), (3, 4), (4, 5), (4, 6), (4, 7), (3, 8), (2, 8), (1, 7), (1, 6)):
            g[y][px + x] = "#"
        for (x, y) in ((2, 5), (3, 5), (2, 6), (3, 6), (2, 7), (3, 7)):
            g[y][px + x] = "o"
    return ["".join(r) for r in g]

PILLOW = pillow()
PILLOW_DX, PILLOW_DY = 8, 37

FACE_DREAM = make(F.CLOSED_EYE, F.CLOSED_EYE, ["#..#", ".##."], 9, 12, extra=[(["#.#.#"], 0, 10), (["#.#.#"], 17, 10)])
