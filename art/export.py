from faces import FACES
import compose  # noqa: builds ROSE, ARM, ZZZ

body = open("body.txt").read().split("\n")


def sprite(name, rows, comment):
    w, h = len(rows[0]), len(rows)
    out = [f"// {comment} ({w} x {h})",
           f"const uint8_t {name}_W = {w}, {name}_H = {h};",
           f"const char {name}[] PROGMEM ="]
    for r in rows:
        out.append(f'  "{r}"')
    out[-1] += ";"
    return "\n".join(out) + "\n"


parts = []
parts.append(sprite("BODY", body, "Mascot: bear-ear hood, sprout, heart belly"))
names = {"neutral": "Neutral: googly eyes, small smile",
         "happy": "Happy: ^ ^ eyes, blush, open smile",
         "shy": "Shy: eyes looking down, blush, wobbly mouth",
         "sleepy": "Sleepy: closed eyes, little o mouth",
         "sad": "Sad: eyes looking up, tear, frown",
         "love": "Love: heart eyes, blush, smile"}
for k, v in names.items():
    parts.append(sprite("FACE_" + k.upper(), FACES[k], v))
parts.append(sprite("ROSE", compose.ROSE, "Rose with leaves"))
parts.append(sprite("ARM_UP", compose.ARM, "Raised arm with paw (holds the rose)"))
parts.append(sprite("ZZZ", compose.ZZZ, "Sleepy z z"))

# closed-eye face for blinking = neutral face with eyes replaced
from faces import blank, two_eyes, put, finish, CLOSED_EYE
f = blank(); two_eyes(f, CLOSED_EYE); put(f, ["#....#", ".####."], 8, 13)
parts.append(sprite("FACE_BLINK", finish(f), "Blink frame: eyes closed, same smile"))

open("sprites.h.txt", "w").write("\n".join(parts))
print(sum(len(p) for p in parts))
