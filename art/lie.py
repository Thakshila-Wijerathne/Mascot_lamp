from PIL import Image, ImageDraw
import build_v2 as B

def mask_to_rows(fill, edge_fn=None):
    pass

# ---- HEAD: top of BODY, interior forced OFF so it covers the pillow ----
CUT = 37
rows = [list(r) for r in B.BODY[:CUT]]
W = len(rows[0])
# close the bottom between the outermost outline pixels
xs = [x for x, c in enumerate(rows[-1]) if c == "#"]
for x in range(min(xs), max(xs) + 1):
    rows[-1][x] = "#"
# flood fill from outside
H = len(rows)
out = [[False] * W for _ in range(H)]
stack = [(x, 0) for x in range(W)] + [(0, y) for y in range(H)] + [(W - 1, y) for y in range(H)]
while stack:
    x, y = stack.pop()
    if 0 <= x < W and 0 <= y < H and not out[y][x] and rows[y][x] != "#":
        out[y][x] = True
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
HEAD = ["".join("#" if rows[y][x] == "#" else ("." if out[y][x] else "o") for x in range(W)) for y in range(H)]

# ---- PILLOW 60 x 22 ----
def outline_shape(w, h, draw_fn):
    img = Image.new("1", (w, h), 0); draw_fn(ImageDraw.Draw(img)); px = img.load()
    g = []
    for y in range(h):
        r = ""
        for x in range(w):
            if not px[x, y]: r += "."; continue
            edge = any(not (0 <= x + dx < w and 0 <= y + dy < h) or not px[x + dx, y + dy]
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            r += "#" if edge else "o"
        g.append(r)
    return g

PIL_W, PIL_H = 58, 20
PILLOW = [list(r) for r in outline_shape(PIL_W, PIL_H, lambda d: d.rounded_rectangle([1, 1, PIL_W - 2, PIL_H - 2], radius=7, fill=1))]
for x in range(10, 48, 4):                     # soft stitched seam
    PILLOW[PIL_H - 6][x] = "#"; PILLOW[PIL_H - 6][x + 1] = "#"
for (x, y) in ((0, 0), (1, 1), (PIL_W - 1, 0), (PIL_W - 2, 1), (0, PIL_H - 1), (1, PIL_H - 2), (PIL_W - 1, PIL_H - 1), (PIL_W - 2, PIL_H - 2)):
    PILLOW[y][x] = "#"                          # corner tufts
PILLOW = ["".join(r) for r in PILLOW]

# ---- BLANKET 74 x 30 with wavy top + little feet bump ----
BL_W, BL_H = 74, 30
def blanket_draw(d, breathe=0):
    d.rounded_rectangle([0, 8 - breathe, BL_W - 1, BL_H - 1], radius=6, fill=1)
    d.ellipse([16, 2 - breathe, 50, 18 - breathe], fill=1)          # body hump
    d.ellipse([56, 4, 72, 18], fill=1)                              # feet bump
def blanket(breathe):
    g = [list(r) for r in outline_shape(BL_W, BL_H, lambda d: blanket_draw(d, breathe))]
    # folded hem along the top-left + polka dots
    for (x, y) in ((24, 14), (34, 12), (44, 16), (30, 22), (40, 24), (52, 20), (62, 24), (14, 22), (20, 26)):
        y2 = y
        if g[y2][x] == "o":
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                if g[y2 + dy][x + dx] == "o": g[y2 + dy][x + dx] = "#"
    return ["".join(r) for r in g]
BLANKET_A = blanket(0)
BLANKET_B = blanket(1)

# paw resting on top of the blanket near the face
PAW = [".####.", "#oooo#", "#o#o##", "######"]

# dreamy face: closed arcs + tiny smile + blush (22x16)
import faces as F
FACE_DREAM = B.FACE_DREAM
FACE_SNORE = B.make(F.CLOSED_EYE, F.CLOSED_EYE, [".##.", "#..#", ".##."], 9, 11,
                    extra=[(["#.#.#"], 0, 10), (["#.#.#"], 17, 10)])
