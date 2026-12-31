// Animated start-up screen: a hot nozzle prints the Nate's Print Shop logo from
// the bottom up, then the spools turn, a glint runs over the name and the text
// types itself in. After that bootStatus() shows what setup() is really doing.
//
// Include this after SCREEN_W / SCREEN_H / PX / PY and tft exist. Needs only
// pushImage, drawString, textWidth, fillRect and drawLine, so it works with both
// TFT_eSPI and LovyanGFX. One row of pixels is worked out at a time (no big buffer),
// so the boards without PSRAM are fine. It ends by itself after about 3.5 seconds.
#pragma once
#include <math.h>
#include "boot_logo.h"

struct BootLook { uint16_t bg, accent, line, white, gray; };

// a over b, k = 0..32
static inline uint16_t bootMix(uint16_t a, uint16_t b, int k) {
  uint32_t A = (a | ((uint32_t)a << 16)) & 0x07E0F81F, B = (b | ((uint32_t)b << 16)) & 0x07E0F81F;
  uint32_t m = (B + (((A - B) * (uint32_t)k) >> 5)) & 0x07E0F81F;
  return (uint16_t)(m | (m >> 16));
}
static inline float bootPart(uint32_t t, uint32_t from, uint32_t to) {
  return t <= from ? 0.0f : t >= to ? 1.0f : (float)(t - from) / (float)(to - from);
}

static const int BOOT_LX = (SCREEN_W - BOOT_LOGO_W) / 2, BOOT_LY = PY(20);
static const uint32_t BOOT_PRINT_FROM = 350, BOOT_PRINT_TO = 2150, BOOT_END = 3500;

// The orange parts of the logo are the two spools and the ribbon.
static inline bool bootIsOrange(uint16_t c) {
  int r = c >> 11, g = (c >> 5) & 63, b = c & 31;
  return r > 24 && g > 18 && g < 42 && b < 14;
}

// One row of the picture around the logo at time t. line = first row already printed.
static void bootRow(uint16_t *out, int y, int line, int nozX, uint32_t t, const BootLook &k, const int8_t *spin) {
  const int S = BOOT_LOGO_H;                      // everything below is a share of the logo height
  const uint16_t HOT = 0xFD20, STEEL = 0xBDF7;
  const bool inside = y >= 0 && y < BOOT_LOGO_H;
  const uint8_t *src = inside ? BOOT_LOGO + (int32_t)y * BOOT_LOGO_W : nullptr;
  const bool spoolRow = y * 100 < S * 25 || y * 100 > S * 71;
  const int glint = (int)(bootPart(t, BOOT_PRINT_TO, BOOT_END - 350) * (BOOT_LOGO_W * 1.7f)) - y / 2;
  const int glintW = S / 9;
  for (int x = 0; x < BOOT_LOGO_W; x++) {
    uint8_t i = inside ? src[x] : 0;
    uint16_t c = k.bg;
    if (i && y < line) {
      c = bootMix(k.accent, k.bg, 3);             // not printed yet: a faint shadow of the logo
    } else if (i) {
      c = BOOT_LOGO_PAL[i];
      if (t > BOOT_PRINT_TO) {
        if (spoolRow && spin[x] && bootIsOrange(c)) c = bootMix(0xFFFF, c, spin[x]);
        int d = x - glint;
        if (d > -glintW && d < 0 && t < BOOT_END - 350) c = bootMix(c == 0xFFFF || (c >> 11) > 28 ? k.accent : 0xFFFF, c, 14);
      }
      int fresh = y - line;                       // the newest rows still glow
      if (line > 0 && fresh * 16 < S) c = bootMix(HOT, c, 28 - fresh * 28 * 16 / S);
    }
    // the nozzle: a steel block with a pointed tip that touches the line
    int up = line - 1 - y, off = x > nozX ? x - nozX : nozX - x;
    if (line > 0 && up >= 0) {
      if (up * 24 < S) { if (off <= S / 80 + up) c = 0xFE60; }
      else if (up * 7 < S) { if (off <= S / 20) c = up * 11 > S && up * 9 < S ? HOT : STEEL; }
    }
    out[x] = c;
  }
}

static void bootRows(int from, int to, int line, int nozX, uint32_t t, const BootLook &k, const int8_t *spin) {
  static uint16_t row[BOOT_LOGO_W];
  if (from < -BOOT_LOGO_H / 7) from = -BOOT_LOGO_H / 7;
  if (to > BOOT_LOGO_H) to = BOOT_LOGO_H;
  for (int y = from; y < to; y++) {
    if (BOOT_LY + y < 13) continue;               // never draw over the frame
    bootRow(row, y, line, nozX, t, k, spin);
    tft.pushImage(BOOT_LX, BOOT_LY + y, BOOT_LOGO_W, 1, row);
  }
}

// Types one centred line of text; how = 0..1 of it.
static void bootType(const String &s, int y, int font, uint16_t color, float how, int &done) {
  int n = (int)(s.length() * how + 0.5f);
  if (n <= done) return;
  tft.setTextFont(font);                         // LovyanGFX's textWidth has no font number
  int left = SCREEN_W / 2 - tft.textWidth(s) / 2;
  tft.setTextFont(1);
  tft.setTextColor(color);
  tft.setTextDatum(ML_DATUM);
  tft.drawString(s.substring(0, n), left, y, font);
  done = n;
}

// The line at the bottom and the bar under it. Call it with what really happened.
static void bootStatus(const String &s, int percent, const BootLook &k) {
  tft.fillRect(PX(45), PY(190), PX(230), PY(12), k.bg);
  tft.setTextDatum(MC_DATUM);
  tft.setTextColor(k.gray);
  tft.drawString(s, SCREEN_W / 2, PY(196), 1);
  tft.setTextDatum(TL_DATUM);
  int w = PX(110), x = (SCREEN_W - w) / 2, y = PY(205), h = PY(2);
  tft.fillRect(x, y, w, h, k.line);
  tft.fillRect(x, y, w * percent / 100, h, k.accent);
}

static void bootSplash(const BootLook &k, const String &title, const String &made, const String &printer) {
  tft.fillScreen(k.bg);

  // a turning cylinder: three bright stripes, squeezed together toward the edges
  static float turn[BOOT_LOGO_W];
  static int8_t spin[BOOT_LOGO_W];
  const float mid = BOOT_LOGO_W * 0.497f, rad = BOOT_LOGO_W * 0.127f;
  for (int x = 0; x < BOOT_LOGO_W; x++) {
    float u = (x - mid) / rad;
    turn[x] = u > -1 && u < 1 ? asinf(u) : 99.0f;
    spin[x] = 0;
  }

  const int W = SCREEN_W, H = SCREEN_H;
  int doneTitle = 0, doneMade = 0, donePrinter = 0, lastLine = BOOT_LOGO_H, cut = 0;
  bool shadow = false, status = false;
  const uint32_t start = millis();
  for (;;) {
    uint32_t t = millis() - start;
    if (t > BOOT_END) t = BOOT_END;

    // frame: both long sides grow from opposite corners
    if (cut < 32) {
      int to = (int)(32 * bootPart(t, 0, 400));
      for (; cut < to; cut++) {
        int a = (W - 20) * cut / 32, b = (W - 20) * (cut + 1) / 32, c = (H - 20) * cut / 32, d = (H - 20) * (cut + 1) / 32;
        tft.fillRect(10 + a, 10, b - a, 1, k.accent);          tft.fillRect(W - 10 - b, H - 11, b - a, 1, k.accent);
        tft.fillRect(W - 11, 10 + c, 1, d - c, k.accent);      tft.fillRect(10, H - 10 - d, 1, d - c, k.accent);
        if (a >= 2 && b <= W - 22) { tft.fillRect(10 + a, 12, b - a, 1, k.line); tft.fillRect(W - 10 - b, H - 13, b - a, 1, k.line); }
        if (c >= 2 && d <= H - 22) { tft.fillRect(W - 13, 10 + c, 1, d - c, k.line); tft.fillRect(12, H - 10 - d, 1, d - c, k.line); }
      }
      if (cut == 32) {
        tft.drawLine(10, 40, 30, 40, k.accent);         tft.drawLine(30, 40, 40, 30, k.accent);
        tft.drawLine(40, 30, 90, 30, k.accent);         tft.drawLine(W - 10, H - 40, W - 30, H - 40, k.accent);
        tft.drawLine(W - 30, H - 40, W - 40, H - 30, k.accent);  tft.drawLine(W - 40, H - 30, W - 90, H - 30, k.accent);
      }
    }
    if (!status) { status = true; bootStatus("Initializing Core Systems...", 0, k); }

    if (t < BOOT_PRINT_TO) {                      // printing, bottom up
      float p = bootPart(t, BOOT_PRINT_FROM, BOOT_PRINT_TO);
      int line = BOOT_LOGO_H - (int)(BOOT_LOGO_H * p);
      float swing = fmodf(t / 260.0f, 2.0f);      // nozzle goes side to side
      if (swing > 1) swing = 2 - swing;
      int nozX = (int)(BOOT_LOGO_W * (0.12f + 0.76f * swing));
      if (!shadow) { shadow = true; bootRows(0, BOOT_LOGO_H, BOOT_LOGO_H, -999, t, k, spin); }
      bootRows(line - BOOT_LOGO_H / 7 - 1, lastLine + BOOT_LOGO_H / 16 + 2, line, nozX, t, k, spin);
      lastLine = line;
    } else {                                      // done: spools turn, a glint runs over the name
      bool last = t >= BOOT_END;
      for (int x = 0; x < BOOT_LOGO_W; x++) {
        float s = turn[x] < 9 && !last ? cosf(3 * turn[x] - (t - BOOT_PRINT_TO) / 90.0f) : 0;
        spin[x] = s > 0.35f ? (int8_t)((s - 0.35f) * 26) : 0;
      }
      bootRows(-BOOT_LOGO_H / 7, BOOT_LOGO_H, 0, -999, t, k, spin);
    }

    bootType(title, PY(151), 2, k.white, bootPart(t, 1500, 2500), doneTitle);
    bootType(made, PY(167), 1, k.accent, bootPart(t, 2000, 2900), doneMade);
    bootType(printer, PY(180), 1, k.white, bootPart(t, 2600, 3200), donePrinter);
    if (t >= BOOT_END) break;
    delay(4);
  }
  tft.setTextDatum(TL_DATUM);
}
