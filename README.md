# Lamp Mascot

An animated chibi mascot for a handmade LED lamp, running on an **Arduino Nano** with a
**1.3" SH1106 OLED** (128x64, I2C). Each lamp is built for one person, so the sketch has
"models" that pick which scenes that lamp gets.

![demo](previews/Sibling%20lamp%20demo%20(emulated).gif)

## Hardware
| Part | Pin |
|---|---|
| OLED SDA | A4 |
| OLED SCL | A5 |
| OLED VCC | 5V |
| OLED GND | GND |

## Flashing
1. Install **U8g2** (by olikraus) from the Arduino Library Manager.
2. Open `firmware/lamp_mascot_v2/lamp_mascot_v2.ino` (the `mascot_sprites.h` tab opens with it).
3. Set the model near the top: `#define MODEL SIBLING` (or `PARTNER`, `FRIEND`, `KID`).
4. Board: Arduino Nano, Processor: ATmega328P (Old Bootloader for most clones). Upload.

Flash use (Sibling model): about 26.5 KB of 30 KB, RAM about 1 KB of 2 KB.

## Scenes
- **Every lamp:** wake-up + wave "hi!" (startup), sleeping in bed (shutdown), 6 moods
  (neutral, happy, shy, sleepy, sad, love), punch warning "hey! stop that >:(".
- **Story:** run, trip over a rock, faceplant, sit up and cry, sad.
- **Cozy reading:** sit down, pull out a book, read, flip pages, doze off.
- **"dis is por yu" gifts:** rose, gift box, cake, ice cream, love letter, heart balloon.
- **Endings (always after a gift):** heart hug, hug-you, blow kiss, wink kiss.

| Model | Gifts | Endings |
|---|---|---|
| PARTNER | all 6 | all 4 |
| SIBLING | gift box, cake, ice cream, balloon | heart hug, hug-you |
| FRIEND | gift box, cake, ice cream | heart hug, hug-you |
| KID | balloon, ice cream, cake | heart hug, hug-you |

## Repo layout
```
firmware/lamp_mascot_v2/   current sketch + mascot_sprites.h (the art library)
firmware/lamp_mascot_v1/   first version: 6 static moods + rose
art/                       Python scripts that draw every sprite (needs Pillow)
previews/                  GIF / PNG previews of each scene
tools/host-test/           runs the real sketch on a PC and dumps every frame
tools/avr-size-check.sh    compiles for the ATmega328P to check flash/RAM
```

## Editing the art
```
cd art
python3 animate.py      # preview of every scene -> mascot_animations.gif
python3 export_lib.py   # rebuild mascot_sprites.h
cp mascot_sprites.h ../firmware/lamp_mascot_v2/
```
Sprites are stored at 2 bits per pixel (skip / white / black). Art that a model doesn't
use is dropped by the linker, so the library can keep growing.

## Roadmap
- [ ] Button input: wake, mood change, long-press soft power-off
- [ ] Punch warning on button spam / over-long press
- [ ] Hook the scenes to the LED strip modes
