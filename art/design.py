"""Pixel-art avatar designer for a 128x64 monochrome OLED.
Builds sprites as pixel grids, renders previews, exports ASCII art."""
from PIL import Image, ImageDraw
import math

W, H = 128, 64


class Grid:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = [[0] * w for _ in range(h)]

    def set(self, x, y, v=1):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = v

    def get(self, x, y):
        return self.p[y][x] if 0 <= x < self.w and 0 <= y < self.h else 0

    def ellipse(self, cx, cy, rx, ry, fill=False, v=1):
        for y in range(self.h):
            for x in range(self.w):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if fill:
                    if d <= 1.0:
                        self.set(x, y, v)
        if not fill:
            # outline: pixels inside whose 4-neighbour is outside
            inside = lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0
            for y in range(self.h):
                for x in range(self.w):
                    if inside(x, y) and (not inside(x + 1, y) or not inside(x - 1, y)
                                         or not inside(x, y + 1) or not inside(x, y - 1)):
                        self.set(x, y, v)

    def ascii(self):
        return ["".join("#" if c else "." for c in row) for row in self.p]

    def blit(self, other, ox, oy, transparent=True):
        for y in range(other.h):
            for x in range(other.w):
                v = other.p[y][x]
                if v or not transparent:
                    self.set(ox + x, oy + y, v)


def from_ascii(rows):
    g = Grid(len(rows[0]), len(rows))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            g.p[y][x] = 1 if c == "#" else 0
    return g


def render(grid, path, scale=8):
    img = Image.new("RGB", (grid.w * scale, grid.h * scale), (8, 8, 14))
    d = ImageDraw.Draw(img)
    for y in range(grid.h):
        for x in range(grid.w):
            if grid.p[y][x]:
                d.rectangle([x * scale, y * scale, x * scale + scale - 2, y * scale + scale - 2],
                            fill=(235, 240, 255))
    img.save(path)
