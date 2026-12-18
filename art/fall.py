from PIL import Image, ImageDraw
import build_v2 as B
import lie as L

# --- >< hurt face with ^^^ mouth (22x16) ---
GT = ["..........", "..........", "#.........", ".##.......", "...##.....",
      ".....##...", "...##.....", ".##.......", "#.........", ".........."]
GT = [r[:7].rjust(10, ".") if False else r for r in GT]
LT = [r[::-1] for r in GT]
MOUTH_HURT = [".#...#...#.", "#.#.#.#.#.#"]
FACE_HURT = B.make(GT, LT, MOUTH_HURT, 5, 12, extra=[(["#.#"], 0, 10), (["#.#"], 19, 10)])

# --- body sticking up behind the head, feet in the air (60 x 46) ---
def outline(w, h, fn):
    return L.outline_shape(w, h, fn)
BW, BH = 58, 52
def body_up(kick):
    img = Image.new("1", (BW, BH), 0); d = ImageDraw.Draw(img)
    d.line([(6, 46), (22, 30)], fill=1, width=22)          # chubby torso
    d.ellipse([0, 34, 22, 52], fill=1)
    d.ellipse([12, 14, 42, 40], fill=1)                    # round bum
    d.line([(26, 18), (28, 5 + kick)], fill=1, width=9)     # leg 1 straight up
    d.line([(36, 22), (47, 10 - kick)], fill=1, width=9)    # leg 2 angled
    d.ellipse([21, 0 + kick, 35, 9 + kick], fill=1)        # feet
    d.ellipse([41, 4 - kick, 55, 14 - kick], fill=1)
    px = img.load()
    g = []
    for y in range(BH):
        r = ""
        for x in range(BW):
            if not px[x, y]: r += "."; continue
            edge = any(not (0 <= x+dx < BW and 0 <= y+dy < BH) or not px[x+dx, y+dy]
                       for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)))
            r += "#" if edge else "o"
        g.append(r)
    g = [list(r) for r in g]
    # leg split line + sole pads + little round tail
    for y in range(12, 24):
        x = 31 + (y - 12) // 4
        if g[y][x] == "o": g[y][x] = "#"
    for (cx, cy) in ((28, 4 + kick), (48, 9 - kick)):
        for dx, dy in ((-1, 0), (0, 0), (1, 0), (0, -1)):
            if g[cy+dy][cx+dx] == "o": g[cy+dy][cx+dx] = "#"
    for dx, dy in ((0,0),(1,0),(2,1),(2,2),(1,3),(0,3),(-1,2),(-1,1)):
        x, y = 36 + dx, 30 + dy
        if 0 <= y < BH and g[y][x] == "o": g[y][x] = "#"
    return ["".join(r) for r in g]
BODY_UP_A = body_up(0)
BODY_UP_B = body_up(2)

# --- arms flat on the ground, stretched forward (each 16 x 6) ---
ARM_FLAT = ["..##########....", ".#oooooooooo##..", "#ooooooooooooo#.", "#oo#o#oooooooo#.", ".#############..", "................"]
ARM_FLAT_R = [r[::-1] for r in ARM_FLAT]

SWEAT = [".#.", "#o#", "#o#", ".#."]
DUST = ["#...#", ".....", "#.#.#"]

# --- mini WhatsApp-style crying emoji (15 x 15) ---
CRY_EMOJI = [
    ".....#####.....",
    "...##.....##...",
    "..#.........#..",
    ".#...........#.",
    ".#.##.....##.#.",
    "#.#..#...#..#.#",
    "#.#.........#.#",
    "#.#..#####..#.#",
    "#.#.#.....#.#.#",
    "#.#.#.....#.#.#",
    ".##..#####..##.",
    ".##.........##.",
    "..##.......##..",
    "...###...###...",
    ".....#####.....",
]
DOT = ["##", "##"]
