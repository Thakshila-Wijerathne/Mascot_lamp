from PIL import Image, ImageDraw, ImageFont
from design import Grid, from_ascii, render
from faces import FACES

body = from_ascii(open("body.txt").read().split("\n"))

ROSE_OLD = [
    "....#####....",
    "..##.....##..",
    ".#...###...#.",
    "#...#...#...#",
    "#..#..##.#..#",
    "#..#.#...#..#",
    ".#..#...#..#.",
    "..#..###..#..",
    "...##...##...",
    ".....###.....",
    "......#......",
    ".###..#......",
    "#...#.#......",
    ".###.##......",
    "......#.###..",
    "......##...#.",
    "......#.###..",
    "......#......",
    "......#......",
]
ROSE = [
    ".....#####.....",
    "...##.....##...",
    "..#...###...#..",
    ".#...#...#...#.",
    "#...#..##.#...#",
    "#..#..#..#.#..#",
    "#..#..#.#..#..#",
    "#...#..#..#...#",
    ".#...#...#...#.",
    "..#...###...#..",
    "...##.....##...",
    ".....#####.....",
    ".......#.......",
    "..###..#.......",
    ".#...#.#.......",
    "..###.##.......",
    ".......##.###..",
    ".......#.#...#.",
    ".......#..###..",
    ".......#.......",
    ".......#.......",
]
ARM = [
    "............###.",
    "...........#...#",
    "..........#.#.#.",
    ".........##...#.",
    "........##.###..",
    ".......##.......",
    "......##........",
    ".....##.........",
    "....##..........",
    "...##...........",
    "..##............",
    ".##.............",
]
ZZZ = [
    "#####.......",
    "...#........",
    "..#.........",
    ".#....####..",
    "#####...#...",
    ".......#....",
    "......####..",
]


def text(g, s, x, y):
    img = Image.new("1", (128, 64), 0)
    d = ImageDraw.Draw(img)
    d.text((x, y), s, fill=1)
    px = img.load()
    for yy in range(64):
        for xx in range(128):
            if px[xx, yy]:
                g.set(xx, yy)


def screen(face, ax=42, extras=()):
    g = Grid(128, 64)
    g.blit(body, ax, 1)
    g.blit(from_ascii(FACES[face]), ax + 11, 1 + 19)
    for kind, x, y, *rest in extras:
        if kind == "rose":
            g.blit(from_ascii(ROSE), x, y)
        elif kind == "zzz":
            g.blit(from_ascii(ZZZ), x, y)
        elif kind == "arm":
            g.blit(from_ascii(ARM), x, y)
        elif kind == "text":
            text(g, rest[0], x, y)
    return g


shots = {
    "neutral": screen("neutral"),
    "happy": screen("happy"),
    "shy": screen("shy"),
    "sleepy": screen("sleepy", extras=[("zzz", 86, 4)]),
    "sad": screen("sad"),
    "foryou": screen("love", ax=4, extras=[("rose", 47, 12), ("arm", 38, 30), ("text", 76, 18, "dis is"), ("text", 76, 32, "por yu")]),
}
sheet = Image.new("RGB", (2 * 128 * 4 + 30, 3 * 64 * 4 + 40), (60, 60, 70))
for i, (name, g) in enumerate(shots.items()):
    render(g, f"shot_{name}.png", 4)
    im = Image.open(f"shot_{name}.png")
    sheet.paste(im, ((i % 2) * (128 * 4 + 10) + 10, (i // 2) * (64 * 4 + 10) + 10))
sheet.save("sheet.png")
