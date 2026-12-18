from PIL import Image, ImageDraw
import build_v2 as B
import faces as F
from scenes import shape

# angry eyes: brow slanting down toward the nose, narrowed eye under it (10x10)
ANG_L = ["..........", "#.........", ".##.......", "...##.....", ".....##...",
         "..######..", ".########.", ".########.", "..######..", ".........."]
ANG_R = [r[::-1] for r in ANG_L]
FACE_ANGRY = B.make(ANG_L, ANG_R, ["..####..", ".#....#.", "#......#"], 7, 12)

def fist(w, h):
    fw = w // 4
    def f(d):
        lay = [lambda d: d.rounded_rectangle([1, h // 4, w - 2, h - 1], radius=max(2, w // 6), fill=1)]
        for i in range(4):                       # four curled fingers, knuckles on top
            lay.append(lambda d, i=i: d.rounded_rectangle([i * fw, 0, i * fw + fw, h * 3 // 5], radius=max(2, fw // 2), fill=1))
        lay.append(lambda d: d.rounded_rectangle([w // 5, h * 3 // 5 - 1, w - 2 - w // 8, h - 1 - h // 10], radius=max(2, h // 8), fill=1))  # thumb
        return lay
    return shape(w, h, f)
FIST_S = fist(14, 13)     # raised, winding up
FIST_L = fist(34, 30)     # flying at your face

# raised arm stub from the shoulder up to the fist (simple 2-line sleeve)
ARM = shape(12, 22, lambda d: d.line([(3, 21), (8, 1)], fill=1, width=7))
SPEED = ["#####..###", "..........", "..#######.", "..........", "####...###"]
BURST = [
    "#....#....#",
    ".#...#...#.",
    "..#.....#..",
    "...........",
    "###.....###",
    "...........",
    "..#.....#..",
    ".#...#...#.",
    "#....#....#",
]
VEIN = [".#...#.", "##...##", ".......", ".......", ".......", "##...##", ".#...#."]
