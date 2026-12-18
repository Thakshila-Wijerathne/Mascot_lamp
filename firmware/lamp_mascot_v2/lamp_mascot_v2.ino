/*
  Lamp Mascot v2  -  animated chibi on a 1.3" SH1106 OLED (128x64, I2C)
  Board: Arduino Nano (ATmega328P)   Wiring: SDA -> A4, SCL -> A5, VCC -> 5V, GND -> GND
  Library: U8g2 (Library Manager -> "U8g2" by olikraus)

  Put mascot_sprites.h in the same folder as this .ino (Arduino IDE shows it as a 2nd tab).

  DEMO MODE: there is no button yet, so the sketch just plays every scene of the chosen
  model one after another, and holds the last frame of each scene for SCENE_GAP_MS.
*/
#include <Arduino.h>
#include <U8g2lib.h>
#include <Wire.h>
#include "mascot_sprites.h"

// ---------------- pick the model for this lamp ----------------
#define PARTNER 1
#define SIBLING 2
#define FRIEND  3
#define KID     4
#define MODEL   SIBLING

#define SCENE_GAP_MS 10000UL     // pause after every scene (demo)

typedef void (*FrameFn)(uint8_t k);   // declared up here so the IDE's auto-prototypes see it

U8G2_SH1106_128X64_NONAME_1_HW_I2C u8g2(U8G2_R0, U8X8_PIN_NONE);

// ================= drawing core =================
int16_t ox = 0, oy = 0;      // origin for "part" drawing
bool rotCW = false;          // draw the mascot tipped 90 degrees clockwise (mid-air trip)
int16_t pageTop = 0;         // y of the 8-pixel page currently being drawn

// mode: true = part (uses origin, black pixels clear), false = free (absolute, white only)
void drawSpr(const uint8_t *s, int16_t x, int16_t y, bool part) {
  uint8_t w = pgm_read_byte(s), h = pgm_read_byte(s + 1);
  const uint8_t *d = s + 2;
  bool rot = part && rotCW;
  if (part) { x += ox; y += oy; }
  for (uint8_t r = 0; r < h; r++) {
    if (!rot) {
      int16_t sy = y + r;
      if (sy < pageTop || sy > pageTop + 7) continue;     // skip rows outside this page
    }
    uint16_t i = (uint16_t)r * w;
    for (uint8_t c = 0; c < w; c++, i++) {
      uint8_t v = (pgm_read_byte(d + (i >> 2)) >> (6 - 2 * (i & 3))) & 3;
      if (v == 0 || (v == 2 && !part)) continue;
      int16_t px, py;
      if (rot) { px = ox + (61 - (y - oy + r)); py = oy + (x - ox + c); }
      else     { px = x + c; py = y + r; }
      if (px < 0 || px > 127 || py < 0 || py > 63) continue;
      u8g2.setDrawColor(v == 1 ? 1 : 0);
      u8g2.drawPixel(px, py);
    }
  }
  u8g2.setDrawColor(1);
}
inline void part(const uint8_t *s, int16_t x, int16_t y) { drawSpr(s, x, y, true); }
inline void freeS(const uint8_t *s, int16_t x, int16_t y) { drawSpr(s, x, y, false); }
inline uint8_t sprW(const uint8_t *s) { return pgm_read_byte(s); }
inline uint8_t sprH(const uint8_t *s) { return pgm_read_byte(s + 1); }

void bigText(const char *t, int16_t x, int16_t y)   { u8g2.setFont(u8g2_font_helvB18_tr); u8g2.drawStr(x, y, t); }
void smallText(const char *t, int16_t x, int16_t y) { u8g2.setFont(u8g2_font_helvB10_tr); u8g2.drawStr(x, y, t); }

// draw one frame and hold it
void show(FrameFn f, uint8_t k, uint16_t ms) {
  u8g2.firstPage();
  do {
    pageTop = u8g2.getBufferCurrTileRow() * 8;
    ox = oy = 0; rotCW = false;
    f(k);
  } while (u8g2.nextPage());
  delay(ms);
}
void gap() { delay(SCENE_GAP_MS); }

// ================= body helpers =================
void mascot(int16_t x, int16_t y, const uint8_t *face, const uint8_t *feet = FEET_STAND, bool rot = false) {
  ox = x; oy = y; rotCW = rot;
  part(BODY, 0, 0);
  part(feet, 8, 54);
  part(face, 11, 19);
}
void endMascot() { ox = oy = 0; rotCW = false; }

void sitting(int16_t x, const uint8_t *face, int16_t y = 2) {
  endMascot();
  part(SEAT, x, y + 33);
  part(HEAD, x, y);
  part(face, x + 11, y + 19);
}

// ================= scene: sleeping in bed =================
const int8_t ZPOS[4][2] = {{64, 22}, {70, 15}, {76, 8}, {82, 1}};
void bed(const uint8_t *face, uint8_t k) {
  part(PILLOW, 2, 42);
  part((k & 1) ? BLANKET_B : BLANKET_A, 40, 32);
  part(HEAD, 6, 8);
  part(face, 17, 27);
  part(BED_PAW, 50, 36 + (k & 1));
}
void fSleep(uint8_t k) {
  bed((k % 4 == 3) ? FACE_SNORE : FACE_DREAM, k);
  int16_t zx = ZPOS[k % 4][0], zy = ZPOS[k % 4][1];
  freeS(Z_SMALL, zx, zy + 6);
  if (k % 4 >= 1) freeS(Z_BIG, zx + 12, zy);
}
void sceneSleep() { for (uint8_t k = 0; k < 12; k++) show(fSleep, k, 450); }

// ================= scene: startup (wake up, stretch, stand, wave hi) =================
void sitBed(const uint8_t *face, bool stretch) {
  part(PILLOW, 2, 42);
  if (stretch) {
    part(ARM_UP_L, 18, 26); part(ARM_UP_R, 62, 26);
    part(PAW_OPEN, 16, 19); part(PAW_OPEN, 67, 19);
  }
  sitting(26, face);
  part(BLANKET_A, 18, 44);
}
void fWake(uint8_t k) {
  switch (k) {
    case 0: case 1: case 2: bed(FACE_DREAM, k); break;
    case 3: bed(FACE_GROGGY, 0); break;
    case 4: bed(FACE_SLEEPY, 0); break;
    case 5: bed(FACE_GROGGY, 0); break;
    case 6: bed(FACE_NEUTRAL, 0); break;
    case 7: sitBed(FACE_GROGGY, false); break;
    case 8: sitBed(FACE_YAWN, true); break;
    case 9: sitBed(FACE_GROGGY, false); break;
    case 10: mascot(60, 4, FACE_NEUTRAL); break;
    case 11: mascot(60, 1, FACE_HAPPY); break;
  }
}
void fWave(uint8_t k) {
  const int16_t x = 60;
  mascot(x, 1, FACE_HAPPY); endMascot();
  if (k % 2 == 0) { part(ARM_WAVE_A, x + 34, 31); part(PAW_OPEN, x + 38, 23); }
  else            { part(ARM_WAVE_B, x + 34, 31); part(PAW_OPEN, x + 33, 22); }
  if (k >= 1) {
    bigText("hi!", 12, 38);
    if (k % 2) freeS(SPARK, 6, 6); else freeS(SPARK, 48, 12);
  }
}
void sceneStartup() {
  const uint16_t ms[] = {450, 450, 450, 600, 150, 400, 500, 500, 900, 400, 140, 400};
  for (uint8_t k = 0; k < 12; k++) show(fWake, k, ms[k]);
  for (uint8_t k = 0; k < 8; k++) show(fWave, k, 250);
}

// ================= scene: the 6 moods =================
const uint8_t *const MOODS[] = {FACE_NEUTRAL, FACE_HAPPY, FACE_SHY, FACE_SLEEPY, FACE_SAD, FACE_LOVE};
void fMood(uint8_t m) {
  mascot(42, 1, MOODS[m]); endMascot();
  if (m == 3) freeS(ZZZ, 86, 4);
}
void fBlink(uint8_t m) {               // same mood with eyes shut for a moment
  mascot(42, 1, FACE_BLINK); endMascot();
  if (m == 3) freeS(ZZZ, 86, 4);
}

// ================= scene: run, trip over a rock, faceplant, cry =================
const int16_t ROCK_X = 40;
void rock() { freeS(ROCK, ROCK_X, 54); }
int16_t runX;
void fRun(uint8_t i) {
  mascot(runX, 1 - (i & 1), FACE_HAPPY, (i & 1) ? FEET_RUN2 : FEET_RUN1);
  endMascot(); rock();
}
void fTrip(uint8_t k) {
  if (k == 0) mascot(12, 0, FACE_OUCH, FEET_RUN1);
  else        mascot(44, -2, FACE_OUCH, FEET_RUN2, true);   // tipping forward
  endMascot(); rock();
}
int8_t shake = 0;
void fPlant(uint8_t k) {
  rock();
  part((k & 1) ? BUM_B : BUM_A, 48 + shake, 24);
  part(HEAD, 74 + shake, 26);
  part(FACE_HURT, 85 + shake, 45);
  part(PAW_FLAT, 117 + shake, 57);
  if (k == 0) { freeS(DUST, 66, 58); freeS(DUST, 120, 50); }
  else { freeS(SWEAT, 70, 30 - (k & 1)); freeS(SWEAT, 64, 40 + (k & 1)); }
}
void fCry(uint8_t k) {
  rock();
  if (k == 99) sitting(66, FACE_SAD);
  else sitting(66, (k & 1) ? FACE_CRY2 : FACE_CRY1);
}
void sceneTrip() {
  uint8_t i = 0;
  for (runX = -44; runX < 8; runX += 5, i++) show(fRun, i, 90);
  show(fTrip, 0, 160);
  show(fTrip, 1, 110);
  shake = 2;  show(fPlant, 0, 90);
  shake = -1; show(fPlant, 0, 90);
  shake = 0;
  for (uint8_t k = 1; k < 7; k++) show(fPlant, k, 240);
  for (uint8_t k = 0; k < 7; k++) show(fCry, k, 320);
  show(fCry, 99, 800);
}

// ================= scene: cozy reading =================
const int16_t RX = 42;
void props(uint8_t k) {
  freeS(LAMP, 4, 46);
  freeS(MUG, 104, 51);
  freeS((k & 1) ? STEAM_B : STEAM_A, 106, 44 - (k % 3));
}
void fSitDown(uint8_t k) {
  props(k);
  switch (k) {
    case 0: mascot(RX, 1, FACE_NEUTRAL); break;
    case 1: mascot(RX, 3, FACE_NEUTRAL); break;          // bend knees
    case 2: sitting(RX, FACE_HAPPY); break;               // plop
    case 3: sitting(RX, FACE_NEUTRAL); freeS(BOOK_CLOSED, RX + 44, 40); freeS(PAW_SMALL, RX + 40, 44); break;
    case 4: sitting(RX, FACE_HAPPY);   freeS(BOOK_CLOSED, RX + 39, 34); freeS(PAW_SMALL, RX + 36, 40); break;
    case 5: sitting(RX, FACE_HAPPY);   part(BOOK_CLOSED, RX + 16, 40); break;
  }
}
const uint8_t *readFace; const uint8_t *readBook; int8_t readY;
void fRead(uint8_t k) {
  props(k);
  sitting(RX, readFace, readY);
  part(readBook, RX + 10, readY + 39);
  if (k >= 100) {                         // dozing: z's float up
    uint8_t z = k - 100;
    freeS(Z_BIG, 88 + 4 * (z % 4), 20 - 6 * (z % 4));
    freeS(Z_SMALL, 80 + 4 * (z % 4), 30 - 6 * (z % 4));
  }
}
void readFrame(const uint8_t *face, const uint8_t *book, int8_t y, uint8_t k, uint16_t ms) {
  readFace = face; readBook = book; readY = y; show(fRead, k, ms);
}
void sceneReading() {
  const uint16_t ms[] = {700, 140, 600, 500, 400, 500};
  for (uint8_t k = 0; k < 6; k++) show(fSitDown, k, ms[k]);
  readFrame(FACE_READ, BOOK_OPEN, 2, 0, 1000);
  readFrame(FACE_READ, BOOK_FLIP, 2, 1, 160);
  readFrame(FACE_READ, BOOK_OPEN, 2, 2, 1000);
  readFrame(FACE_READ, BOOK_FLIP, 2, 3, 160);
  readFrame(FACE_READ, BOOK_OPEN, 2, 4, 900);
  readFrame(FACE_DROWSY, BOOK_OPEN, 2, 5, 700);
  readFrame(FACE_DROWSY, BOOK_OPEN, 4, 0, 300);     // nod
  readFrame(FACE_DROWSY, BOOK_OPEN, 2, 1, 500);
  readFrame(FACE_SLEEPY, BOOK_OPEN, 4, 2, 600);
  for (uint8_t z = 0; z < 8; z++) readFrame(FACE_SLEEPY, BOOK_OPEN, 4, 100 + z, 300);
}

// ================= scene: punch warning =================
void fPunch(uint8_t k) {
  if (k < 5) {
    const int8_t J[] = {0, 1, -1, 1, 0};
    int8_t j = J[k];
    mascot(4, 1, FACE_ANGRY); endMascot();
    freeS(VEIN, 52, 2);
    part(ARM_PUNCH, 38, 27);
    part(FIST_S, 42 + j, 15 - abs(j));
    if (k >= 2) bigText("hey!", 68, 30);
  } else if (k < 7) {
    int8_t sh = (k == 5) ? 2 : -2;
    mascot(4, 1, FACE_ANGRY); endMascot();
    freeS(BURST, 46 + sh, 4); freeS(BURST, 96 + sh, 4);
    freeS(BURST, 46 + sh, 50); freeS(BURST, 96 + sh, 50);
    part(FIST_L, 58 + sh, 17);
  } else {
    mascot(4, 1, FACE_ANGRY); endMascot();
    freeS(VEIN, 52, 2 + (k & 1));
    bigText("hey!", 62, 21);
    smallText("stop that", 56, 40);
    smallText(">:(", 76, 58);
  }
}
void scenePunch() {
  const uint16_t ms[] = {120, 120, 120, 120, 300, 90, 90, 600, 600, 600};
  for (uint8_t k = 0; k < 10; k++) show(fPunch, k, ms[k]);
}

// ================= scene: "dis is por yu" + kiss / hug endings =================
const uint8_t *gift;
void fForYou(uint8_t k) {
  mascot(4, 1, FACE_LOVE); endMascot();
  freeS(gift, 54 - sprW(gift) / 2, 32 - sprH(gift) + (k & 1));
  freeS(ARM_GIFT, 38, 30 + (k & 1));
  smallText("dis is", 78, 24);
  smallText("por yu", 78, 42);
}
void fHeartHug(uint8_t k) {
  uint8_t sq = k & 1;
  mascot(42, 1 + sq, FACE_HUG); endMascot();
  part(BIG_HEART, 53, 35 + sq);
  part(HUG_PAW, 51, 41 + sq); part(HUG_PAW, 72, 41 + sq);
  const int8_t H[4][2] = {{20, 30}, {100, 22}, {12, 10}, {108, 6}};
  for (uint8_t i = 0; i < 4; i++)
    if ((k + i) % 3) freeS(MINI_HEART, H[i][0], H[i][1] - (k % 3) * 2);
}
void fHugYou(uint8_t k) {
  if (k < 3) {
    endMascot();
    part(ARM_UP_L, 30, 26); part(ARM_UP_R, 74, 26);
    part(PAW_OPEN, 27, 19 - (k & 1)); part(PAW_OPEN, 80, 19 - (k & 1));
    mascot(42, 1, FACE_HAPPY); endMascot();
  } else {
    mascot(42, 2, FACE_HUG); endMascot();
    part(HUG_PAW, 49, 42); part(HUG_PAW, 74, 42);
    const int8_t H[4][2] = {{10, 8}, {108, 10}, {16, 44}, {104, 46}};
    for (uint8_t i = 0; i < 4; i++) if ((k + i) & 1) freeS(MINI_HEART, H[i][0], H[i][1]);
    if (k & 1) smallText("hug!", 92, 34);
  }
}
void fWinkKiss(uint8_t k) {
  mascot(30, 1, FACE_KISS); endMascot();
  for (uint8_t i = 0; i < min(k + 1, 4); i++) freeS(MINI_HEART, 66 + i * 12, 30 - i * 7);
  if (k >= 3) freeS(BIG_HEART, 98, 4);
}
void fBlowKiss(uint8_t k) {
  mascot(20, 1, FACE_KISS); endMascot();
  if (k < 2) part(HUG_PAW, 47, 29);
  else {
    part(ARM_WAVE_A, 54, 32); part(PAW_OPEN, 58, 24);
    if (k == 2) freeS(MINI_HEART, 74, 26);
    else if (k == 3) freeS(MID_HEART, 80, 18);
    else freeS(BIG_HEART, 92, 8 - (k & 1));
  }
}

// ---- what each model gets ----
#if MODEL == PARTNER
const uint8_t *const GIFTS[] = {GIFT_ROSE, GIFT_BOX, GIFT_CAKE, GIFT_ICECREAM, GIFT_LETTER, GIFT_BALLOON};
const FrameFn ENDINGS[] = {fHeartHug, fHugYou, fBlowKiss, fWinkKiss};
#elif MODEL == SIBLING
const uint8_t *const GIFTS[] = {GIFT_BOX, GIFT_CAKE, GIFT_ICECREAM, GIFT_BALLOON};
const FrameFn ENDINGS[] = {fHeartHug, fHugYou};
#elif MODEL == FRIEND
const uint8_t *const GIFTS[] = {GIFT_BOX, GIFT_CAKE, GIFT_ICECREAM};
const FrameFn ENDINGS[] = {fHeartHug, fHugYou};
#else  // KID
const uint8_t *const GIFTS[] = {GIFT_BALLOON, GIFT_ICECREAM, GIFT_CAKE};
const FrameFn ENDINGS[] = {fHeartHug, fHugYou};
#endif
const uint8_t N_GIFTS = sizeof(GIFTS) / sizeof(GIFTS[0]);
const uint8_t N_ENDINGS = sizeof(ENDINGS) / sizeof(ENDINGS[0]);

void sceneForYou(uint8_t g) {
  gift = GIFTS[g];
  for (uint8_t k = 0; k < 4; k++) show(fForYou, k, 350);
  FrameFn end = ENDINGS[random(N_ENDINGS)];       // always followed by a hug or kiss
  for (uint8_t k = 0; k < 6; k++) show(end, k, 300);
}

// ================= main =================
void setup() {
  u8g2.setBusClock(400000);
  u8g2.begin();
  randomSeed(analogRead(A0));
  sceneStartup(); gap();
}

void loop() {
  for (uint8_t m = 0; m < 6; m++) {          // the 6 moods, each with one blink
    show(fMood, m, 3000);
    show(fBlink, m, 150);
    show(fMood, m, 1000);
    gap();
  }
  sceneTrip();    gap();
  sceneReading(); gap();
  for (uint8_t g = 0; g < N_GIFTS; g++) { sceneForYou(g); gap(); }
  scenePunch();   gap();
  sceneSleep();   gap();                      // what shutdown will look like
  sceneStartup(); gap();
}
