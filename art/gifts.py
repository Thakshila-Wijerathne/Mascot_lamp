from PIL import Image, ImageDraw
from scenes import shape
import compose as C
import wake as W

def dots(rows, pts, ch="#"):
    g = [list(r) for r in rows]
    for x, y in pts:
        if 0 <= y < len(g) and 0 <= x < len(g[0]) and g[y][x] == "o": g[y][x] = ch
    return ["".join(r) for r in g]

ROSE = C.ROSE
GIFT = dots(shape(18, 19, lambda d: [
    lambda d: d.ellipse([2, 0, 8, 6], fill=1), lambda d: d.ellipse([9, 0, 15, 6], fill=1),
    lambda d: d.rectangle([1, 9, 16, 18], fill=1), lambda d: d.rectangle([0, 5, 17, 9], fill=1)]),
    [(8, y) for y in range(6, 18)] + [(9, y) for y in range(6, 18)] + [(5, 3), (12, 3)])
CAKE = dots(shape(20, 19, lambda d: [
    lambda d: d.ellipse([7, 0, 12, 5], fill=1),                         # cherry
    lambda d: d.rounded_rectangle([0, 5, 19, 18], radius=3, fill=1)]),
    [(x, 9 + (x % 4 == 1)) for x in range(1, 19)] + [(x, 13) for x in range(1, 19)] +
    [(9, 2), (4, 15), (14, 11)])
ICECREAM = dots(shape(15, 23, lambda d: [
    lambda d: d.polygon([(2, 10), (12, 10), (7, 22)], fill=1),
    lambda d: d.ellipse([0, 1, 14, 12], fill=1),
    lambda d: d.ellipse([5, 0, 9, 4], fill=1)]),
    [(4, 13), (8, 13), (10, 13), (6, 15), (9, 16), (5, 12), (7, 18), (3, 7), (4, 6)])
def letter():
    g = [list(r) for r in shape(21, 15, lambda d: d.rectangle([0, 0, 20, 14], fill=1))]
    for i in range(10):
        for x in (i, 20 - i):
            if g[i // 1 if i < 7 else 7][x] in "o": pass
    for x in range(0, 11):
        y = x * 7 // 10
        if g[y][x] == "o": g[y][x] = "#"
        if g[y][20 - x] == "o": g[y][20 - x] = "#"
    for (x, y) in ((9, 6), (11, 6), (8, 7), (9, 7), (10, 7), (11, 7), (12, 7), (9, 8), (10, 8), (11, 8), (10, 9)):
        g[y][x] = "#"
    return ["".join(r) for r in g]
LETTER = letter()
def balloon():
    h = W.heart(16, 14)
    rows = [r for r in h] + ["........#.......", ".......#........", "........#.......",
                             ".........#......", "........#.......", ".......#........", "........#......."]
    return rows
BALLOON = balloon()
ITEMS = [ROSE, GIFT, CAKE, ICECREAM, LETTER, BALLOON]
NAMES = ["rose", "gift", "cake", "ice cream", "letter", "balloon"]
ARM = C.ARM
