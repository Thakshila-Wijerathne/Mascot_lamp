"""Python mirror of the Arduino drawing logic, to preview animations as a GIF."""
from PIL import Image, ImageDraw
import build_v2 as B
import faces as F

AV_H = 62


class Screen:
    def __init__(self):
        self.p = [[0] * 128 for _ in range(64)]
        self.ox = self.oy = 0
        self.rot = 0   # 0 upright, 1 = lying head-right (fall), -1 = lying head-left (sleep)

    def plot(self, ax, ay, v):
        if self.rot == 0:
            x, y = self.ox + ax, self.oy + ay
        elif self.rot == 1:          # clockwise: head goes right
            x, y = self.ox + (AV_H - 1 - ay), self.oy + ax
        else:                        # counter-clockwise: head goes left
            x, y = self.ox + ay, self.oy + (43 - ax)
        if 0 <= x < 128 and 0 <= y < 64:
            self.p[y][x] = v

    def part(self, rows, ax, ay):
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                if ch == "#":
                    self.plot(ax + c, ay + r, 1)
                elif ch == "o":
                    self.plot(ax + c, ay + r, 0)

    def free(self, rows, x, y):
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                if ch == "#" and 0 <= x + c < 128 and 0 <= y + r < 64:
                    self.p[y + r][x + c] = 1

    def text(self, s, x, y, size=None):
        from PIL import ImageFont
        img = Image.new("1", (128, 64), 0)
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size) if size else None
        ImageDraw.Draw(img).text((x, y - (size or 10)), s, fill=1, font=font)
        px = img.load()
        for yy in range(64):
            for xx in range(128):
                if px[xx, yy]:
                    self.p[yy][xx] = 1

    def image(self, scale=4):
        img = Image.new("RGB", (128 * scale, 64 * scale), (6, 6, 12))
        d = ImageDraw.Draw(img)
        for y in range(64):
            for x in range(128):
                if self.p[y][x]:
                    d.rectangle([x * scale, y * scale, x * scale + scale - 2, y * scale + scale - 2],
                                fill=(230, 236, 255))
        return img


def mascot(s, x, y, face, feet=None, rot=0, extra=None):
    s.ox, s.oy, s.rot = x, y, rot
    s.part(B.BODY, 0, 0)
    s.part(feet or B.FEET_STAND, B.FEET_DX, B.FEET_DY)
    s.part(face, 11, 19)
    if extra:
        rows, dx, dy = extra
        s.part(rows, dx, dy)
    s.rot = 0


frames = []   # (Screen, ms)


def add(fn, ms):
    s = Screen(); fn(s); frames.append((s, ms))


# ---- 1. RUN -> TRIP OVER ROCK -> FACEPLANT -> SIT UP AND CRY ----
import fall as FL
import lie as L
import scenes as S
ROCK_X = 40
def ground(s):
    for x in range(0, 128): s.p[63][x] = 1 if x % 6 else 0
def rock(s): s.free(S.ROCK, ROCK_X, 54)

for i, x in enumerate(range(-44, 8, 5)):
    feet = B.FEET_RUN1 if i % 2 == 0 else B.FEET_RUN2
    bob = 1 if i % 2 else 0
    add(lambda s, x=x, feet=feet, bob=bob: (mascot(s, x, 1 - bob, F.HAPPY, feet), rock(s)), 90)
# foot catches the rock
add(lambda s: (mascot(s, 12, 0, B.FACE_OUCH, B.FEET_RUN1), rock(s)), 160)
# mid-air, tipping forward (to the right)
add(lambda s: (mascot(s, 44, -2, B.FACE_OUCH, B.FEET_RUN2, rot=1), rock(s)), 110)

def faceplant(s, k, shake=0):
    s.ox = s.oy = 0; s.rot = 0
    rock(s)
    s.part(S.BUM_B if k % 2 else S.BUM_A, 48 + shake, 24)
    s.part(L.HEAD, 74 + shake, 26)
    s.part(FL.FACE_HURT, 74 + 11 + shake, 26 + 19)
    s.part(S.PAW_FLAT, 117 + shake, 57)
    if k == 0:
        s.free(FL.DUST, 66, 58); s.free(FL.DUST, 120, 50)
    else:
        s.free(FL.SWEAT, 70, 30 - (k % 2)); s.free(FL.SWEAT, 64, 40 + (k % 2))
add(lambda s: faceplant(s, 0, 2), 90)
add(lambda s: faceplant(s, 0, -1), 90)
for k in range(1, 7):
    add(lambda s, k=k: faceplant(s, k), 240)

def sitting(s, x, face, y=2, extra=()):
    s.ox = s.oy = 0; s.rot = 0
    s.part(S.SEAT, x, y + 33)
    s.part(L.HEAD, x, y)
    s.part(face, x + 11, y + 19)
    for rows, dx, dy in extra:
        s.part(rows, x + dx, y + dy)

# sits up where he fell, cries
for k in range(7):
    face = B.FACE_CRY1 if k % 2 == 0 else B.FACE_CRY2
    def cry(s, face=face, k=k):
        rock(s); sitting(s, 66, face)
    add(cry, 320)
add(lambda s: (rock(s), sitting(s, 66, F.SAD)), 800)

# ---- 2. COZY READING: stand -> sit -> pull out book -> read -> flip -> doze ----
X = 42
def props(s, k=0):
    s.free(S.LAMP, 4, 46)
    s.free(S.MUG, 104, 51)
    s.free(S.STEAM[k % 2], 106, 44 - (k % 3))
add(lambda s: (props(s), mascot(s, X, 1, F.NEUTRAL)), 700)
add(lambda s: (props(s, 1), mascot(s, X, 3, F.NEUTRAL)), 140)       # bend knees
add(lambda s: (props(s, 2), sitting(s, X, F.HAPPY)), 600)            # plop down
# reaches to the side and pulls out a book
add(lambda s: (props(s, 0), sitting(s, X, F.NEUTRAL), s.free(S.BOOK_CLOSED, X + 44, 40),
               s.free(S.PAW, X + 40, 44)), 500)
add(lambda s: (props(s, 1), sitting(s, X, F.HAPPY), s.free(S.BOOK_CLOSED, X + 39, 34),
               s.free(S.PAW, X + 36, 40)), 400)
add(lambda s: (props(s, 2), sitting(s, X, F.HAPPY, extra=[(S.BOOK_CLOSED, 16, 38)])), 500)
reading = lambda s, k, face, bk, y=2: (props(s, k), sitting(s, X, face, y, extra=[(bk, 10, 39)]))
seq = [(B.FACE_READ, B.BOOK_OPEN, 1000), (B.FACE_READ, B.BOOK_FLIP, 160),
       (B.FACE_READ, B.BOOK_OPEN, 1000), (B.FACE_READ, B.BOOK_FLIP, 160),
       (B.FACE_READ, B.BOOK_OPEN, 900), (B.FACE_DROWSY, B.BOOK_OPEN, 700)]
for k, (fc, bk, ms) in enumerate(seq):
    add(lambda s, k=k, fc=fc, bk=bk: reading(s, k, fc, bk), ms)
add(lambda s: reading(s, 0, B.FACE_DROWSY, B.BOOK_OPEN, 4), 300)    # nod
add(lambda s: reading(s, 1, B.FACE_DROWSY, B.BOOK_OPEN), 500)
add(lambda s: reading(s, 2, F.SLEEPY, B.BOOK_OPEN, 4), 600)
zpos = [(88, 20), (92, 14), (96, 8), (100, 2)]
for k in range(8):
    zx, zy = zpos[k % 4]
    add(lambda s, k=k, zx=zx, zy=zy: (reading(s, k, F.SLEEPY, B.BOOK_OPEN, 4),
                                      s.free(B.Z_BIG, zx, zy), s.free(B.Z_SMALL, zx - 8, zy + 10)), 300)

# ---- 3. LYING DOWN, head on a pillow, tucked under a blanket ----
import lie as L
def lying(s, k):
    s.ox = s.oy = 0; s.rot = 0
    s.part(L.PILLOW, 2, 42)
    s.part(L.BLANKET_B if k % 2 else L.BLANKET_A, 40, 32)
    s.part(L.HEAD, 6, 8)
    s.part(L.FACE_SNORE if k % 4 == 3 else L.FACE_DREAM, 6 + 11, 8 + 19)
    s.part(L.PAW, 50, 36 + (k % 2))
    zx, zy = [(64, 22), (70, 15), (76, 8), (82, 1)][k % 4]
    s.free(B.Z_SMALL, zx, zy + 6)
    if k % 4 >= 1: s.free(B.Z_BIG, zx + 12, zy)
for k in range(12):
    add(lambda s, k=k: lying(s, k), 450)

# ---- 4. WARNING: button pressed too long / too often ----
def warn(s, k):
    sh = (2, -2, 1, -1, 0, 0, 0, 0)[k]
    mascot(s, 4 + sh, 1, FL.FACE_HURT)
    s.free(B.IMPACT, 48 + sh, 2) if k < 2 else None
    if k >= 2:
        s.big = True
        s.text("hey!", 64, 19, size=16)
        s.text("stop that", 56, 40, size=11)
        s.text(">_<", 72, 60, size=13)
for k in range(8):
    add(lambda s, k=k: warn(s, k), 90 if k < 4 else 500)

# ---- 5. THE CAT-PUNCH WARNING ----
import punch as P
def punch_screen(s, k):
    if k < 5:                                    # wind up, fist trembling
        j = (0, 1, -1, 1, 0)[k]
        mascot(s, 4, 1, P.FACE_ANGRY)
        s.free(P.VEIN, 52, 2)
        s.ox = s.oy = 0
        s.part(P.ARM, 38, 27)
        s.part(P.FIST_S, 42 + j, 15 - abs(j))
        if k >= 2: s.text("hey!", 70, 24, size=16)
    elif k < 7:                                  # POW, fist at your face
        sh = 2 if k == 5 else -2
        mascot(s, 4, 1, P.FACE_ANGRY)
        for bx, by in ((46, 4), (96, 4), (46, 50), (96, 50)):
            s.free(P.BURST, bx + sh, by)
        s.part(P.FIST_L, 58 + sh, 17)
    else:                                        # glare + message
        mascot(s, 4, 1, P.FACE_ANGRY)
        s.free(P.VEIN, 52, 2 + (k % 2))
        s.text("hey!", 64, 19, size=16)
        s.text("stop that", 56, 40, size=11)
        s.text(">:(", 74, 60, size=13)
for k in range(10):
    add(lambda s, k=k: punch_screen(s, k), (120, 120, 120, 120, 300, 90, 90, 600, 600, 600)[k])

# ---- 6. STARTUP: wake up -> stretch -> get up -> wave hi ----
import wake as W
def lie_face(s, face, k=0):
    s.ox = s.oy = 0; s.rot = 0
    s.part(L.PILLOW, 2, 42)
    s.part(L.BLANKET_B if k % 2 else L.BLANKET_A, 40, 32)
    s.part(L.HEAD, 6, 8)
    s.part(face, 17, 27)
    s.part(L.PAW, 50, 36 + (k % 2))
WAKE = []
WAKE += [(lambda s, k=k: lie_face(s, L.FACE_DREAM, k), 450) for k in range(3)]
WAKE += [(lambda s: lie_face(s, W.FACE_GROGGY), 600), (lambda s: lie_face(s, F.SLEEPY), 150),
         (lambda s: lie_face(s, W.FACE_GROGGY), 400), (lambda s: lie_face(s, F.NEUTRAL), 500)]
def sit_bed(s, face, stretch=False):
    s.ox = s.oy = 0
    s.part(L.PILLOW, 2, 42)
    if stretch:
        s.part(W.ARM_UP_L, 18, 26); s.part(W.ARM_UP_R, 62, 26)
        s.part(W.PAW_OPEN, 16, 19); s.part(W.PAW_OPEN, 67, 19)
    sitting(s, 26, face)
    s.part(L.BLANKET_A, 18, 44)
WAKE += [(lambda s: sit_bed(s, W.FACE_GROGGY), 500),
         (lambda s: sit_bed(s, W.FACE_YAWN, True), 900),
         (lambda s: sit_bed(s, W.FACE_GROGGY), 400)]
WAKE += [(lambda s: mascot(s, 60, 4, F.NEUTRAL), 140), (lambda s: mascot(s, 60, 1, F.HAPPY), 400)]
def wave(s, k):
    x = 60
    mascot(s, x, 1, F.HAPPY)
    s.ox = s.oy = 0
    if k % 2 == 0:
        s.part(W.ARM_WAVE_A, x + 34, 31); s.part(W.PAW_OPEN, x + 38, 23)
    else:
        s.part(W.ARM_WAVE_B, x + 34, 31); s.part(W.PAW_OPEN, x + 33, 22)
    if k >= 1:
        s.text("hi!", 10, 34, size=22)
        if k % 2: s.free(W.SPARK, 6, 6)
        else: s.free(W.SPARK, 48, 12)
WAKE += [(lambda s, k=k: wave(s, k), 250) for k in range(8)]
for fn, ms in WAKE: add(fn, ms)

# ---- 7. HUG and KISS ----
def hug(s, k):
    sq = k % 2
    mascot(s, 42, 1 + sq, W.FACE_HUG)
    s.ox = s.oy = 0
    s.part(W.BIG_HEART, 53, 35 + sq)
    s.part(W.HUG_PAW, 51, 41 + sq); s.part(W.HUG_PAW, 72, 41 + sq)
    for i, (hx, hy) in enumerate(((20, 30), (100, 22), (12, 10), (108, 6))):
        if (k + i) % 3: s.free(W.MINI_HEART, hx, hy - (k % 3) * 2)
for k in range(6): add(lambda s, k=k: hug(s, k), 300)
def kiss(s, k):
    mascot(s, 30, 1, W.FACE_KISS)
    for i in range(min(k + 1, 4)):
        s.free(W.MINI_HEART, 66 + i * 12, 30 - i * 7)
    if k >= 3: s.free(W.BIG_HEART, 98, 4)
for k in range(6): add(lambda s, k=k: kiss(s, k), 300)

# ---- 8. "dis is por yu" with 6 items, each followed by a kiss or hug ----
import gifts as G
FOR_YOU_START = len(frames)
def for_you(s, item, k):
    mascot(s, 4, 1, F.FACES["love"])
    s.ox = s.oy = 0
    h, w = len(item), len(item[0])
    s.free(item, 54 - w // 2, 32 - h + (k % 2))
    s.free(G.ARM, 38, 30 + (k % 2))
    s.text("dis is", 78, 26, size=12)
    s.text("por yu", 78, 44, size=12)
def blow_kiss(s, k):
    mascot(s, 20, 1, W.FACE_KISS)
    s.ox = s.oy = 0
    if k < 2:
        s.part(W.HUG_PAW, 47, 29)                     # paw at the mouth
    else:
        s.part(W.ARM_WAVE_A, 54, 32); s.part(W.PAW_OPEN, 58, 24)   # throws it
        if k == 2: s.free(W.MINI_HEART, 74, 26)
        elif k == 3: s.free(W.heart(12, 11), 80, 18)
        else: s.free(W.BIG_HEART, 92, 8 - (k % 2))
def hug_you(s, k):
    if k < 3:                                        # arms open: come here
        mascot(s, 42, 1, F.HAPPY)
        s.ox = s.oy = 0
        s.part(W.ARM_UP_L, 30, 26); s.part(W.ARM_UP_R, 74, 26)
        s.part(W.PAW_OPEN, 27, 19 - (k % 2)); s.part(W.PAW_OPEN, 80, 19 - (k % 2))
        mascot(s, 42, 1, F.HAPPY)
    else:                                            # squeeze
        mascot(s, 42, 2, W.FACE_HUG)
        s.ox = s.oy = 0
        s.part(W.HUG_PAW, 49, 42); s.part(W.HUG_PAW, 74, 42)
        for i, (hx, hy) in enumerate(((10, 8), (108, 10), (16, 44), (104, 46))):
            if (k + i) % 2: s.free(W.MINI_HEART, hx, hy)
        s.text("hug!", 92, 34, size=12) if k % 2 else None
AFTER = [lambda s, k: hug(s, k), lambda s, k: kiss(s, k), blow_kiss, hug_you]
for i, item in enumerate(G.ITEMS):
    for k in range(4):
        add(lambda s, item=item, k=k: for_you(s, item, k), 350)
    fn = AFTER[i % 4]
    for k in range(6):
        add(lambda s, fn=fn, k=k: fn(s, k), 300)

# write GIF + a contact sheet of key frames
imgs = [f.image(4) for f, _ in frames]
durs = [ms for _, ms in frames]
imgs[0].save("mascot_animations.gif", save_all=True, append_images=imgs[1:], duration=durs, loop=0)
keys = [5, 21, 24, 30, 33, len(frames) - 4, len(frames) - 3, len(frames) - 2, len(frames) - 1]
sheet = Image.new("RGB", (3 * 522, 3 * 266), (60, 60, 70))
for i, k in enumerate(keys):
    sheet.paste(imgs[k], ((i % 3) * 522, (i // 3) * 266))
sheet.save("keyframes.png")
print(len(frames))
