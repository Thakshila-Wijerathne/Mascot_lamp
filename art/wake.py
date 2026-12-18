from PIL import Image, ImageDraw
import build_v2 as B
import faces as F
from scenes import shape

FACE_YAWN = B.make(F.CLOSED_EYE, F.CLOSED_EYE, ["..##..", ".#..#.", "#....#", "#....#", ".#..#.", "..##.."], 8, 9)
HALF = ["..........", "..........", "..........", "..........", "##########",
        "#.######.#", "#.######.#", "#..####..#", ".##....##.", "...####..."]
FACE_GROGGY = B.make(HALF, HALF, ["####"], 9, 13)
FACE_KISS = B.make(F.HAPPY_EYE, F.CLOSED_EYE, [".#..", "..#.", ".#..", "..#.", ".#.."], 9, 10,
                   extra=[(["#.#.#"], 0, 11), (["#.#.#"], 17, 11)])
FACE_HUG = B.make(F.HAPPY_EYE, F.HAPPY_EYE, ["#....#", ".#..#.", "..##.."], 8, 11,
                  extra=[(["#.#.#"], 0, 11), (["#.#.#"], 17, 11)])

def arm(x0, y0, x1, y1, w=16, h=22):
    return shape(w, h, lambda d: d.line([(x0, y0), (x1, y1)], fill=1, width=7))
ARM_WAVE_A = arm(3, 11, 10, 2, 16, 13)
ARM_WAVE_B = arm(3, 11, 5, 1, 16, 13)
PAW_OPEN = shape(13, 12, lambda d: [
    lambda d: d.ellipse([0, 0, 4, 6], fill=1), lambda d: d.ellipse([4, 0, 8, 5], fill=1),
    lambda d: d.ellipse([8, 0, 12, 6], fill=1), lambda d: d.ellipse([1, 3, 11, 11], fill=1)])
# stretch: both arms straight up
ARM_UP_L = arm(12, 15, 4, 2, 16, 16)
ARM_UP_R = arm(3, 15, 11, 2, 16, 16)

def heart(w, h):
    def f(d):
        r = w // 4
        return [lambda d: (d.ellipse([0, 0, 2 * r + 1, 2 * r + 1], fill=1),
                           d.ellipse([w - 2 * r - 2, 0, w - 1, 2 * r + 1], fill=1),
                           d.polygon([(0, r + 1), (w - 1, r + 1), (w // 2, h - 1)], fill=1))]
    g = [list(r) for r in shape(w, h, f)]
    for (x, y) in ((4, 3), (5, 3), (3, 4), (3, 5)):   # shine
        if g[y][x] == "o": g[y][x] = "#"
    return ["".join(r) for r in g]
BIG_HEART = heart(22, 19)
MINI_HEART = [".#.#.", "#####", ".###.", "..#.."]
# arms wrapped around the heart (two little paws on the front)
HUG_PAW = [".###.", "#ooo#", "#o#o#", "#ooo#", ".###."]
SPARK = ["..#..", ".....", "#.#.#", ".....", "..#.."]
