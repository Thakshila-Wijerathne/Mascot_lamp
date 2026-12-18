from PIL import Image, ImageDraw

def shape(w, h, fn, details=()):
    """fn may draw one union, or return a list of layer functions (back to front)."""
    probe = Image.new("1", (w, h), 0)
    layers = fn(ImageDraw.Draw(probe))
    if not isinstance(layers, list):
        layers = [lambda d: fn(d)]
    g = [["."] * w for _ in range(h)]
    for lay in layers:
        img = Image.new("1", (w, h), 0); lay(ImageDraw.Draw(img)); px = img.load()
        for y in range(h):
            for x in range(w):
                if not px[x, y]: continue
                edge = any(not (0 <= x+dx < w and 0 <= y+dy < h) or not px[x+dx, y+dy]
                           for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)))
                g[y][x] = "#" if edge else "o"
    for (x, y) in details:
        if 0 <= y < h and 0 <= x < w and g[y][x] == "o": g[y][x] = "#"
    return ["".join(r) for r in g]

PADS = lambda cx, cy: []

# ---- chibi-sized bum-up body for the faceplant (head lands to the RIGHT) ----
def bum_up(kick):
    def f(d):
        return [lambda d: d.line([(28, 30), (18, 18)], fill=1, width=16),
                lambda d: d.ellipse([7, 9, 29, 28], fill=1),
                lambda d: d.ellipse([1, 0 + kick, 14, 10 + kick], fill=1),
                lambda d: d.ellipse([15, 3 - kick, 28, 13 - kick], fill=1)]
    det = PADS(7, 5 + kick) + PADS(21, 8 - kick)
    return shape(34, 36, f, det)
BUM_A, BUM_B = bum_up(0), bum_up(2)

PAW_FLAT = ["..####.", ".#oooo#", "#oo#o#o#", "########"]
PAW_FLAT = [r.ljust(8, ".") for r in PAW_FLAT]

ROCK = shape(16, 9, lambda d: d.ellipse([0, 0, 15, 14], fill=1), [(4, 4), (5, 3), (6, 4), (7, 5), (11, 3), (12, 4)])

# ---- sitting body: torso, arms, lap, feet soles facing us (44 x 28) ----
def seat():
    def f(d):
        return [lambda d: d.rounded_rectangle([11, 0, 32, 20], radius=7, fill=1),
                lambda d: d.ellipse([7, 13, 36, 25], fill=1),
                lambda d: d.ellipse([5, 4, 15, 16], fill=1),
                lambda d: d.ellipse([28, 4, 38, 16], fill=1),
                lambda d: d.ellipse([1, 16, 15, 27], fill=1),
                lambda d: d.ellipse([28, 16, 42, 27], fill=1)]
    det = PADS(8, 21) + PADS(35, 21)
    g = [list(r) for r in shape(44, 28, f, det)]
    for x, y in ((20, 5), (22, 5), (19, 6), (20, 6), (21, 6), (22, 6), (23, 6), (20, 7), (21, 7), (22, 7), (21, 8)):
        if g[y][x] == "o": g[y][x] = "#"          # belly heart
    return ["".join(r) for r in g]
SEAT = seat()

BOOK_CLOSED = shape(12, 14, lambda d: d.rectangle([0, 0, 11, 13], fill=1),
                    [(2, y) for y in range(1, 13)] + [(x, 4) for x in range(5, 10)] + [(x, 6) for x in range(5, 9)])
PAW = [".##.", "#oo#", "#oo#", ".##."]

# ---- cozy props ----
MUG = shape(16, 12, lambda d: [lambda d: d.ellipse([8, 2, 15, 9], fill=1),
                               lambda d: d.ellipse([11, 4, 13, 7], fill=1),
                               lambda d: d.rounded_rectangle([0, 0, 11, 11], radius=2, fill=1)],
            [(12, 5), (13, 5)] + [(x, 2) for x in range(2, 10)])
STEAM = [
    [".#..#.", "#..#..", ".#..#.", "..#..#", ".#..#."],
    ["..#..#", ".#..#.", "#..#..", ".#..#.", "..#..#"],
]
def lamp():
    img = Image.new("1", (26, 18), 0); d = ImageDraw.Draw(img)
    d.line([(1, 17), (6, 17)], fill=1)                 # base
    d.line([(2, 16), (5, 16)], fill=1)
    d.line([(3, 16), (3, 8)], fill=1)                  # pole
    d.line([(3, 8), (9, 3)], fill=1)                   # arm
    d.ellipse([2, 7, 4, 9], outline=1)                 # joint
    d.polygon([(8, 2), (12, 0), (18, 6), (12, 9)], outline=1)   # shade
    px = img.load()
    for (x, y) in ((16, 10), (19, 12), (14, 12), (17, 14), (21, 15), (12, 15)):
        px[x, y] = 1                                   # light sparkles
    return ["".join("#" if px[x, y] else "." for x in range(26)) for y in range(18)]
LAMP = lamp()
