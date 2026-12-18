from design import Grid, from_ascii, render

# Each face is 22 x 16 and sits inside the hood opening at (11, 18).
EYE = [
    "...####...",
    ".##....##.",
    "#........#",
    "#..####..#",
    "#.#.####.#",
    "#.######.#",
    "#.######.#",
    "#..####..#",
    ".##....##.",
    "...####...",
]
EYE_DOWN = [
    "...####...",
    ".##....##.",
    "#........#",
    "#........#",
    "#..####..#",
    "#.#.####.#",
    "#.######.#",
    "#.######.#",
    ".##.##.##.",
    "...####...",
]
EYE_UP = [
    "...####...",
    ".##.##.##.",
    "#.#.####.#",
    "#.######.#",
    "#.######.#",
    "#..####..#",
    "#........#",
    "#........#",
    ".##....##.",
    "...####...",
]
HAPPY_EYE = [
    "..........",
    "..........",
    "..........",
    "...####...",
    "..#....#..",
    ".#......#.",
    "#........#",
    "..........",
    "..........",
    "..........",
]
CLOSED_EYE = [
    "..........",
    "..........",
    "..........",
    "..........",
    "..........",
    "#........#",
    ".#......#.",
    "..######..",
    "..........",
    "..........",
]
HEART = [
    "..........",
    ".###..###.",
    "##########",
    "##########",
    "##########",
    ".########.",
    "..######..",
    "...####...",
    "....##....",
    "..........",
]


def blank():
    return [list("." * 22) for _ in range(16)]


def put(face, rows, ox, oy):
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == "#":
                face[oy + y][ox + x] = "#"


def finish(face):
    return ["".join(r) for r in face]


def two_eyes(face, eye, y=0):
    put(face, eye, 0, y)
    put(face, eye, 12, y)


def blush(face, y=10):
    put(face, ["#.#.#"], 0, y)
    put(face, ["#.#.#"], 17, y)


# 1. NEUTRAL: googly eyes, small smile
f = blank(); two_eyes(f, EYE)
put(f, ["#....#", ".####."], 8, 13)
NEUTRAL = finish(f)

# 2. HAPPY: ^ ^, blush, open smile
f = blank(); two_eyes(f, HAPPY_EYE)
blush(f, 9)
put(f, ["########", ".#....#.", "..####.."], 7, 11)
HAPPY = finish(f)

# 3. SHY: eyes looking down, blush, wobbly mouth
f = blank(); two_eyes(f, EYE_DOWN)
blush(f, 11)
put(f, [".#..#..#.", "#.##.##.#"], 6, 13)
SHY = finish(f)

# 4. SLEEPY: closed eyes, tiny o mouth
f = blank(); two_eyes(f, CLOSED_EYE)
put(f, [".##.", "#..#", ".##."], 9, 11)
SLEEPY = finish(f)

# 5. SAD: eyes looking up, tear, wobbly frown
f = blank(); two_eyes(f, EYE_UP)
put(f, [".#.", "###", "###", ".#."], 2, 10)   # tear
put(f, [".####.", "#....#"], 8, 13)
SAD = finish(f)

# 6. LOVE (used for "for you"): heart eyes, blush, smile
f = blank(); two_eyes(f, HEART)
blush(f, 11)
put(f, ["#....#", ".####."], 8, 13)
LOVE = finish(f)

FACES = {"neutral": NEUTRAL, "happy": HAPPY, "shy": SHY,
         "sleepy": SLEEPY, "sad": SAD, "love": LOVE}
