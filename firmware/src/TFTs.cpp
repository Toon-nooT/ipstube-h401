#include "TFTs.h"
#include "IPSClock.h"
#include "FaceColor.h"
#include "ImageStore.h"
#include "LiveFairArt.h"
#include "LiveFilmsArt.h"
#include "LiveDioramaArt.h"
#include "Art.h"
#ifdef BOARD_HAS_PSRAM
#include "rom/miniz.h"
#include "LiveTubePacked.h"
#endif
#include <WiFi.h>
#include "matrix-code-14.h"
#include <byteswap.h>
#include <new>

#ifdef TFT_BACKLIGHT_PIN
  #define TFT_BACKLIGHT_OFF  digitalWrite(TFT_BACKLIGHT_PIN, TFT_BACKLIGHT_OFF_VALUE);
  #define TFT_BACKLIGHT_ON   digitalWrite(TFT_BACKLIGHT_PIN, TFT_BACKLIGHT_ON_VALUE);
  #define TFT_BACKLIGHT_INIT pinMode(TFT_BACKLIGHT_PIN, OUTPUT);
#else
  #define TFT_BACKLIGHT_OFF  ;
  #define TFT_BACKLIGHT_ON  ;
  #define TFT_BACKLIGHT_INIT ;
#endif

#ifdef DIM_WITH_TFT_BACKLIGHT_PIN
  #undef TFT_BACKLIGHT_OFF
  #undef TFT_BACKLIGHT_ON
  #undef TFT_BACKLIGHT_INIT
  #define SET_DIMMING(lvl) ledcWrite(TFT_PWM_CHANNEL, TFT_BACKLIGHT_ON_VALUE == 1 ? lvl: 255 - lvl);

  #define TFT_BACKLIGHT_INIT ledcSetup(TFT_BACKLIGHT_PIN, TFT_PWM_FREQ, TFT_PWM_RESOLUTION); \
    ledcAttachPin(TFT_BACKLIGHT_PIN, TFT_PWM_CHANNEL); \
    ledcChangeFrequency(TFT_PWM_CHANNEL, TFT_PWM_FREQ, TFT_PWM_RESOLUTION);
  #define TFT_BACKLIGHT_OFF  ledcWrite(TFT_PWM_CHANNEL, TFT_BACKLIGHT_ON_VALUE == 1 ? 0 : 255);
  #define TFT_BACKLIGHT_ON   SET_DIMMING(dimming);
#else
  #define SET_DIMMING(lvl) invalidateAllDigits();
#endif

#define MATRIX_FONT &matrix_code_nfi14pt7b

#define DARKER_GREY 0x18E3

// Clipping macro for pushImage
#define PI_CLIP                                        \
  if (_vpOoB) return;                                  \
  x+= _xDatum;                                         \
  y+= _yDatum;                                         \
                                                       \
  if ((x >= _vpW) || (y >= _vpH)) return;              \
                                                       \
  int32_t dx = 0;                                      \
  int32_t dy = 0;                                      \
  int32_t dw = w;                                      \
  int32_t dh = h;                                      \
                                                       \
  if (x < _vpX) { dx = _vpX - x; dw -= dx; x = _vpX; } \
  if (y < _vpY) { dy = _vpY - y; dh -= dy; y = _vpY; } \
                                                       \
  if ((x + dw) > _vpW ) dw = _vpW - x;                 \
  if ((y + dh) > _vpH ) dh = _vpH - y;                 \
                                                       \
  if (dw < 1 || dh < 1) return;

SemaphoreHandle_t TFTs::tftMutex = 0;
const char *TFTs::INVALID_DIGIT = "nosuchfile";

#ifdef PSRAM_SPRITE
uint8_t *StaticSprite::output_buffer = NULL;
#else
uint8_t StaticSprite::output_buffer[(TFT_HEIGHT * TFT_WIDTH + 1) * sizeof(uint16_t)];
#endif

void StaticSprite::pushImageWithTransparency(int32_t x, int32_t y, int32_t w, int32_t h, uint16_t *data, uint16_t transparentColor)
{
  if (data == nullptr) return;

  PI_CLIP;

  // Pointer within original image
  uint16_t *ptro = data + dx + dy * w;
  // Pointer within sprite image
  uint16_t *ptrs = _img + x + y * _iwidth;

  uint16_t oPixel;

  if(_swapBytes)
  {
    while (dh--)
    {
      for (int pixelX = 0; pixelX < dw; pixelX++) {
        oPixel = ptro[pixelX];
        if (oPixel != transparentColor) {
          ptrs[pixelX] = __bswap_16(oPixel);
        }
      }
      ptro += w;
      ptrs += _iwidth;
    }
  }
  else
  {
    while (dh--)
    {
      for (int pixelX = 0; pixelX < dw; pixelX++) {
        oPixel = ptro[pixelX];
        if (oPixel != transparentColor) {
          ptrs[pixelX] = oPixel;
        }
      }
      ptro += w;
      ptrs += _iwidth;
    }
  }
}

void StaticSprite::pushImageWithAlpha(int32_t x, int32_t y, int32_t w, int32_t h, uint16_t *data, uint8_t *alpha, uint8_t opaque)
{
  if (data == nullptr || alpha == nullptr) return;

  PI_CLIP;

  // Pointer within original image
  uint16_t *ptro = data + dx + dy * w;
  uint8_t *ptra = alpha + dx + dy * w;
  // Pointer within sprite image
  uint16_t *ptrs = _img + x + y * _iwidth;

  uint16_t oPixel;
  uint8_t alphaValue;

  if(_swapBytes)
  {
    while (dh--)
    {
      for (int pixelX = 0; pixelX < dw; pixelX++) {
        oPixel = ptro[pixelX];
        alphaValue = ptra[pixelX];
        if (alphaValue == opaque) {
          ptrs[pixelX] = __bswap_16(oPixel);
        } else if (alphaValue != 0) {
          ptrs[pixelX] = __bswap_16(fastBlend(alphaValue, oPixel, __bswap_16(ptrs[pixelX])));
        }
      }
      ptro += w;
      ptra += w;
      ptrs += _iwidth;
    }
  }
  else
  {
    while (dh--)
    {
      for (int pixelX = 0; pixelX < dw; pixelX++) {
        oPixel = ptro[pixelX];
        alphaValue = ptra[pixelX];
        if (alphaValue == opaque) {
          ptrs[pixelX] = oPixel;
        } else if (alphaValue != 0) {
          ptrs[pixelX] = fastBlend(alphaValue, oPixel, ptrs[pixelX]);
        }
      }
      ptro += w;
      ptra += w;
      ptrs += _iwidth;
    }
  }
}

void StaticSprite::init() {
#ifdef PSRAM_SPRITE
  if (output_buffer == NULL) {
    output_buffer = (uint8_t*)ps_malloc((TFT_HEIGHT * TFT_WIDTH + 1) * sizeof(uint16_t));
  }
#endif

  _iwidth  = _dwidth  = _bitwidth = TFT_WIDTH;
  _iheight = _dheight = TFT_HEIGHT;

  cursor_x = 0;
  cursor_y = 0;
  setTextWrap(true, true);

  // Default scroll rectangle and gap fill colour
  _sx = 0;
  _sy = 0;
  _sw = TFT_WIDTH;
  _sh = TFT_HEIGHT;
  _scolor = TFT_BLACK;

  _img8   = output_buffer;
  _img8_1 = _img8;
  _img8_2 = _img8;
  _img    = (uint16_t*) _img8;
  _img4   = _img8;

  _created = true;

  rotation = 0;
  setViewport(0, 0, _dwidth, _dheight);
  setPivot(_iwidth/2, _iheight/2);
}

// Recursive, because code holding it calls things that claim it too, such as checkStatus()
void TFTs::claim() {
  xSemaphoreTakeRecursive(tftMutex, portMAX_DELAY);
}

void TFTs::release(){
  xSemaphoreGiveRecursive(tftMutex);
}

#ifdef SMOOTH_FONT
DigitalRainAnim& TFTs::getMatrixAnimator() {
  static DigitalRainAnim *animator = NULL;

  if (animator == NULL) {
    animator = new DigitalRainAnim();
    animator->init(this);
  }

  return *animator;
}
#else
DigitalRainAnimation& TFTs::getMatrixAnimator() {
  static DigitalRainAnimation *animator = NULL;

  if (animator == NULL) {
    animator = new DigitalRainAnimation();
    animator->init(&getSprite());
  }

  return *animator;
}
#endif

StaticSprite& TFTs::getSprite() {
  static bool initialized = false;
  static StaticSprite *sprite;

  liveBufferUsed = true;  // It's this sprite's

  if (!initialized) {
    initialized = true;
    sprite = new StaticSprite(tfts);
    sprite->init();
  }

  return *sprite;
}

static TFT_eSprite *statusSprite = NULL;

// The status sprite has four bits a pixel, so it's drawn in indexes into this
enum { STATUS_BLACK, STATUS_GOLD, STATUS_WHITE };
static const uint16_t statusPalette[16] = { TFT_BLACK, TFT_GOLD, TFT_WHITE };

// Its 1-5K are only allocated while a status is shown, see checkStatus()
TFT_eSprite& TFTs::getStatusSprite(int16_t height) {
  if (statusSprite == NULL) {
    statusSprite = new StaticSprite(tfts);
    statusSprite->setColorDepth(4);
  }

  if (statusSprite->created() && statusSprite->height() != height) {
    if (statusSprite->height() > height) {
      statusShrunk = true;
    }
    statusSprite->deleteSprite();
  }

  if (!statusSprite->created()) {
    statusSprite->createSprite(width(), height);	// If there isn't the memory, drawing on it does nothing
    statusSprite->createPalette(statusPalette);
  }

  statusSprite->fillSprite(STATUS_BLACK);
  return *statusSprite;
}

// Returns true if a status message was just removed, or replaced by a shorter one, so what it
// covered needs drawing again
bool TFTs::checkStatus() {
  bool uncovered = false;

  if (statusSet && millis() - statusTime > statusDuration) {
    claim();  // setStatus() is called by other tasks too
    if (millis() - statusTime > statusDuration) {
      statusSet = false;
      if (statusSprite != NULL) {
        statusSprite->deleteSprite();
      }
      uncovered = true;
    }
    release();
  }

  if (statusShrunk) {
    statusShrunk = false;
    uncovered = true;
  }

  if (uncovered) {
    invalidateAllDigits();
  }

  return uncovered;
}

void TFTs::setStatus(const char* s) {
  claim();

  statusCount = 0;
  TFT_eSprite& sprite = getStatusSprite(fontHeight(2));
  sprite.setTextDatum(BC_DATUM);
  sprite.setTextColor(STATUS_GOLD);
  sprite.drawString(s, width()/2, sprite.height(), 2);

  showStatus(5000);

  release();
}

// Copies the nth of value's lines. A value with line breaks is split at them, otherwise into lines
// of equal length.
static void statusLine(const char *value, uint8_t lines, uint8_t n, char (&line)[64]) {
  const char *start = value;
  const char *end;

  if (strchr(value, '\n') != NULL) {
    for (uint8_t i = 0; i < n && *start; i++) {
      start = strchr(start, '\n');
      start = start != NULL ? start + 1 : value + strlen(value);
    }
    for (end = start; *end && *end != '\n'; end++);
  } else {
    size_t length = strlen(value);
    size_t perLine = (length + lines - 1) / lines;
    start += std::min(length, n * perLine);
    end = start + std::min(perLine, strlen(start));
  }

  size_t count = std::min((size_t)(end - start), sizeof(line) - 1);
  memcpy(line, start, count);
  line[count] = 0;
}

// The width of the widest of value's lines in font
static int16_t widestLine(TFT_eSPI& tft, const char *value, uint8_t lines, uint8_t font) {
  char line[64];
  int16_t widest = 0;

  for (uint8_t n = 0; n < lines; n++) {
    statusLine(value, lines, n, line);
    widest = std::max(widest, tft.textWidth(line, font));
  }

  return widest;
}

// The font and number of lines that a status with a label shows value in
static void labelledLayout(TFT_eSPI& tft, const char *value, bool split, uint8_t& font, uint8_t& lines) {
  font = 2;
  lines = 1;

  if (strchr(value, '\n') != NULL) {
    // Its lines as they are, in the bigger font if they fit
    lines = 1 + std::count(value, value + strlen(value), '\n');
    font = widestLine(tft, value, lines, 4) <= tft.width() - 4 ? 4 : 2;
  } else {
    // The biggest font and fewest lines it fits in. If it doesn't fit, the ends are cut off.
    static const struct { uint8_t font, lines; } layouts[] = { {4, 1}, {4, 2}, {2, 1}, {2, 2}, {2, 3}, {2, 4} };
    for (auto& layout : layouts) {
      if (layout.lines > 1 && !split) {
        continue;
      }

      font = layout.font;
      lines = layout.lines;
      if (widestLine(tft, value, lines, font) <= tft.width() - 4) {
        break;
      }
    }
  }
}

// The height of a status with a label
static int16_t labelledHeight(TFT_eSPI& tft, const char *value, bool split) {
  uint8_t font, lines;
  labelledLayout(tft, value, split, font, lines);

  // At least two lines of font 4, so that changing to a value in fewer lines doesn't redraw the digits
  int16_t valueHeight = std::max(tft.fontHeight(font) * lines, tft.fontHeight(4) * 2);
  return tft.fontHeight(2) + valueHeight;
}

// Draws label at the top of sprite, and value in the middle of the space below it
static void drawLabelled(TFT_eSPI& tft, TFT_eSprite& sprite, const char *label, const char *value, bool split) {
  uint8_t font, lines;
  char line[64];
  labelledLayout(tft, value, split, font, lines);

  int16_t labelHeight = tft.fontHeight(2);
  int16_t lineHeight = tft.fontHeight(font);

  sprite.setTextDatum(TC_DATUM);
  sprite.setTextColor(STATUS_GOLD);
  sprite.drawString(label, tft.width()/2, 0, 2);

  sprite.setTextColor(STATUS_WHITE);
  int16_t y = labelHeight + (sprite.height() - labelHeight - lineHeight * lines) / 2;
  for (uint8_t n = 0; n < lines; n++, y += lineHeight) {
    statusLine(value, lines, n, line);
    sprite.drawString(line, tft.width()/2, y, font);
  }
}

void TFTs::setStatus(const char *label, const char *value, bool split) {
  claim();

  statusCount = 0;
  TFT_eSprite& sprite = getStatusSprite(labelledHeight(*this, value, split));
  drawLabelled(*this, sprite, label, value, split);

  showStatus(6000);  // Longer, as there's more to read

  release();
}

// The displays in order from the left. Their numbers run the other way on some clocks, see GLOBAL_DEFINES.h.
static const uint8_t displaysFromLeft[NUM_DIGITS] =
  { HOURS_TENS, HOURS_ONES, MINUTES_TENS, MINUTES_ONES, SECONDS_TENS, SECONDS_ONES };

static uint8_t fromLeft(uint8_t digit) {
  uint8_t n = 0;
  while (n < NUM_DIGITS - 1 && displaysFromLeft[n] != digit) {
    n++;
  }
  return n;
}

void TFTs::setStatus(const DisplayStatus *statuses, uint8_t count) {
  count = std::min(count, (uint8_t)NUM_DIGITS);
  if (count == 0) {
    return;
  }

  claim();

  // Displays that had a status and won't now need their digits drawing again
  if (statusSet && (statusCount == 0 || count < statusCount)) {
    statusShrunk = true;
  }

  // One sprite, drawn for each display in turn, as each takes up to 5K. All are as high as the highest.
  int16_t height = 0;
  for (uint8_t n = 0; n < count; n++) {
    strlcpy(statusTexts[n].label, statuses[n].label, sizeof(statusTexts[n].label));
    strlcpy(statusTexts[n].value, statuses[n].value, sizeof(statusTexts[n].value));
    statusTexts[n].split = statuses[n].split;
    height = std::max(height, labelledHeight(*this, statusTexts[n].value, statusTexts[n].split));
  }
  statusCount = count;
  getStatusSprite(height);

  showStatus(6000);

  release();
}

// Shows the status for duration milliseconds
void TFTs::showStatus(unsigned long duration) {
  statusTime = millis();
  statusDuration = duration;
  statusSet = true;

  uint8_t saved = chip_select.getDigitMap();
  drawStatusEverywhere();
  chip_select.setDigitMap(saved, true);
}

void TFTs::printlnAll(const char* s) {
  claim();

  uint8_t saved = chip_select.getDigitMap();
  chip_select.setAll();

  if (getCursorY() >= height() - 10) {
    setCursor(0,0);
    fillRect(0, 0, width(), height(), TFT_BLACK);
  }
  println(s);

  chip_select.setDigitMap(saved, true);

  release();
}

void TFTs::printAll(const char* s) {
  claim();

  uint8_t saved = chip_select.getDigitMap();
  chip_select.setAll();

  if (getCursorY() >= height() - 10) {
    setCursor(0,0);
    fillRect(0, 0, width(), height(), TFT_BLACK);
  }
  print(s);

  chip_select.setDigitMap(saved, true);

  release();
}

// Draws the status on digit's display, which is selected. One status on every display can be drawn on
// several at once.
void TFTs::drawStatus(uint8_t digit) {
  if (!enabled) {
    return;
  }

  if (statusSet && statusSprite != NULL) {
    if (statusCount > 0) {
      uint8_t n = 0;
      while (n < statusCount && displaysFromLeft[n] != digit) {
        n++;
      }
      if (n == statusCount) {
        return;  // It has none
      }

      statusSprite->fillSprite(STATUS_BLACK);
      drawLabelled(*this, *statusSprite, statusTexts[n].label, statusTexts[n].value, statusTexts[n].split);
    }

#ifdef USE_DMA
  while(dmaBusy()) {
    delay(1);
  }
#endif
    statusSprite->pushSprite(0, height() - statusSprite->height());
  }
}

// Draws the status on every display it's on. Changes which displays are selected.
void TFTs::drawStatusEverywhere() {
  if (statusCount == 0) {
    chip_select.setAll();
    drawStatus(HOURS_TENS);  // The same on all of them
  } else {
    for (uint8_t n = 0; n < statusCount; n++) {
      chip_select.setDigit(displaysFromLeft[n]);
      drawStatus(displaysFromLeft[n]);
    }
  }
}

void TFTs::animateRain() {
#ifdef SMOOTH_FONT
  DigitalRainAnim animator = getMatrixAnimator();
#else
  DigitalRainAnimation& animator = getMatrixAnimator();
#endif

  if (animator.loop()) {
    claim();

    uint8_t saved = chip_select.getDigitMap();
    chip_select.setAll();

  #ifndef SMOOTH_FONT
    TFT_eSprite& sprite = getSprite();
    sprite.setFreeFont(MATRIX_FONT);                   // Select the font
  #endif
    animator.animate(dimming);
  #ifndef SMOOTH_FONT
    pushRain(sprite);
  #endif
    drawStatusEverywhere();

    chip_select.setDigitMap(saved, true);

    release();
  }
}

// Whether the status, if there is one, is on this display
bool TFTs::hasStatusOn(uint8_t digit) {
  if (!statusSet || statusSprite == NULL || !statusSprite->created()) {
    return false;
  }
  if (statusCount == 0) {
    return true;  // The same on all of them
  }
  for (uint8_t n = 0; n < statusCount; n++) {
    if (displaysFromLeft[n] == digit) {
      return true;
    }
  }
  return false;
}

void TFTs::animateSnow() {
  static const uint8_t displays[SnowAnimation::DISPLAYS] = { HOURS_TENS, HOURS_ONES, MINUTES_TENS, MINUTES_ONES, SECONDS_TENS, SECONDS_ONES };
  static SnowAnimation *animator = NULL;

  if (animator == NULL) {
    animator = new SnowAnimation();
    animator->init(this, &chip_select, displays);
  }

  if (animator->loop()) {
    claim();
#ifdef USE_DMA
    while(dmaBusy()) {
      delay(1);
    }
#endif
    uint8_t saved = chip_select.getDigitMap();

    // Not over a status: snow there would cover it until it's drawn again, which flickers
    int16_t bottom[SnowAnimation::DISPLAYS];
    for (uint8_t d = 0; d < SnowAnimation::DISPLAYS; d++) {
      bottom[d] = hasStatusOn(displays[d]) ? height() - statusSprite->height() : height();
    }

    if (animator->animate(dimming, bottom)) {
      drawStatusEverywhere();
    }

    chip_select.setDigitMap(saved, true);
    release();
  }
}

// Pushes a frame of rain to every display, except where a status is on the displays that show one.
// Rain there would cover the status until drawStatusEverywhere() draws it again, which flickers, and
// more so on the displays it draws last. Call it with every display selected.
void TFTs::pushRain(TFT_eSprite &sprite) {
  if (!statusSet || statusSprite == NULL || !statusSprite->created()) {
    sprite.pushSprite(0, 0);
    return;
  }

  int16_t statusTop = height() - statusSprite->height();
  sprite.pushSprite(0, 0, 0, 0, width(), statusTop);

  // The rest of the rain goes on the displays without a status
  uint8_t all = chip_select.getDigitMap();
  uint8_t without = 0;
  if (statusCount > 0) {
    without = all;
    for (uint8_t n = 0; n < statusCount; n++) {
      without &= ~(1 << displaysFromLeft[n]);
    }
  }

  if (without != 0) {
    chip_select.setDigitMap(without);
    sprite.pushSprite(0, statusTop, 0, statusTop, width(), height() - statusTop);
    chip_select.setDigitMap(all);
  }
}

void TFTs::drawMeter(int val, bool first, const char *legend) {
  if (!enabled) {
    return;
  }

  static uint16_t last_angle = 30;

  int x = width() / 2;
  int y = height() / 2;
  int r = width() / 2;

  claim();
  uint8_t saved = chip_select.getDigitMap();

  chip_select.setAll();

  if (first) {
    last_angle = 30;
    fillCircle(x, y, r, DARKER_GREY);
    drawSmoothCircle(x, y, r, TFT_SILVER, DARKER_GREY);
    uint16_t tmp = r - 3;
    drawArc(x, y, tmp, tmp - tmp / 5, last_angle, 330, TFT_BLACK, DARKER_GREY);
  }

  r -= 3;

  // Range here is 0-100 so value is scaled to an angle 30-330
  int val_angle = map(val, 0, 100, 30, 330);


  if (last_angle != val_angle) {
    char str_buf[8];         // Buffed for string
    itoa (val, str_buf, 10); // Convert value to string (null terminated)

    setTextDatum(MC_DATUM);
    setTextColor(TFT_WHITE, DARKER_GREY, true);
    setTextFont(4);
    drawString(str_buf, x, y);

    setTextDatum(TC_DATUM);
    setTextColor(TFT_GOLD, DARKER_GREY, true);
    setTextFont(2);
    drawString(legend, x, y + (r * 0.4));

    setTextColor(defaultTextColor, defaultTextBackground, true);

    // Allocate a value to the arc thickness dependant of radius
    uint8_t thickness = r / 5;
    if ( r < 25 ) thickness = r / 3;

    // Update the arc, only the zone between last_angle and new val_angle is updated
    if (val_angle > last_angle) {
      drawArc(x, y, r, r - thickness, last_angle, val_angle, TFT_SKYBLUE, TFT_BLACK); // TFT_SKYBLUE random(0x10000)
    }
    else {
      drawArc(x, y, r, r - thickness, val_angle, last_angle, TFT_BLACK, DARKER_GREY);
    }
    last_angle = val_angle; // Store meter arc position for next redraw
  }

  chip_select.setDigitMap(saved, true);

  release();
}

#ifdef BOARD_HAS_PSRAM
// The drawings for the nixie faces are only unpacked while one of those is on. That takes 49 KB of the extra memory, and leaves
// 32 KB of the firmware for other faces.
static bool openTubes(bool open) {
  static uint8_t *room = NULL;
  if (!open || room != NULL) {
    if (!open) {
      LiveClock::tubeDrawing = LiveClock::innardsDrawing = NULL;
      free(room);
      room = NULL;
    }
    return true;
  }
  room = (uint8_t *)heap_caps_malloc_prefer(TUBE_SIZE, 2, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT, MALLOC_CAP_8BIT);
  tinfl_decompressor *state = (tinfl_decompressor *)heap_caps_malloc_prefer(sizeof(tinfl_decompressor), 2, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT, MALLOC_CAP_8BIT);
  uint8_t *packed = (uint8_t *)heap_caps_malloc_prefer(TUBE_FILE, 2, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT, MALLOC_CAP_8BIT);
  const size_t HEADER = 10, FOOTER = 8;   // Of a gzip file without a name
  size_t in = TUBE_FILE - HEADER - FOOTER, out = TUBE_SIZE;
  bool good = false;
  fs::File file = LittleFS.open("/tubes.bin.gz");
  if (room != NULL && state != NULL && packed != NULL && file && file.read(packed, TUBE_FILE) == TUBE_FILE) {
    tinfl_init(state);
    good = tinfl_decompress(state, packed + HEADER, &in, room, room, &out, TINFL_FLAG_USING_NON_WRAPPING_OUTPUT_BUF) == TINFL_STATUS_DONE && out == TUBE_SIZE;
  }
  free(packed);
  free(state);
  if (!good) {
    free(room);
    room = NULL;
    return false;
  }
  LiveClock::tubeDrawing = room;
  LiveClock::innardsDrawing = room + TUBE_INNARDS;
  return true;
}
#endif

// Part of /art.bin, see Art.h, in a room that's given back if it isn't wanted. NULL without the file or the memory for it.
static const uint8_t *loadArt(uint8_t *&room, bool wanted, size_t from, size_t size) {
  if (!wanted) {
    free(room);
    room = NULL;
  } else if (room == NULL) {
    fs::File file = LittleFS.exists("/art.bin") ? LittleFS.open("/art.bin") : fs::File();
    room = file ? (uint8_t *)malloc(size) : NULL;
    if (room != NULL && (!file.seek(from) || file.read(room, size) != size)) {
      free(room);
      room = NULL;
    }
  }
  return room;
}

// The strokes of this style's own digits, from the file system. Without them, or the memory for them, it has those in the firmware.
static void loadStrokes(LiveClock::Style style) {
  static uint8_t *room = NULL;
  LiveClock::strokes = NULL;
  uint8_t set = style == LiveClock::STYLES ? 255 : LiveClock::strokesFor(style);
  if (set != 255) {
    fs::File file = LittleFS.exists("/strokes.bin") ? LittleFS.open("/strokes.bin") : fs::File();
    if (room == NULL) {
      room = (uint8_t *)malloc(LiveClock::STROKES_SIZE);
    }
    if (room != NULL && file && file.seek(set * LiveClock::STROKES_SIZE) && file.read(room, LiveClock::STROKES_SIZE) == LiveClock::STROKES_SIZE) {
      LiveClock::strokes = room;
      return;
    }
  }
  free(room);
  room = NULL;
}

void TFTs::setLiveFace(const String &name) {
  LiveClock::Style style = LiveClock::styleOf(name.c_str());
  if (style == liveStyle) {
    return;
  }

  claim();
  liveStyle = style;
  delete live;
  live = NULL;
  liveSpeed = "";
#ifdef BOARD_HAS_PSRAM
  if (!openTubes(LiveClock::needsTubes(style))) {
    style = LiveClock::STYLES;    // No memory for it, or the file is missing: then as a face with images
  }
  // The faces that are drawn beforehand. Without the file or the memory they're stills as well.
  static const struct {
    LiveClock::Style style;
    const char *file;
    uint32_t size;
    const uint8_t **where;
  } drawings[] = { { LiveClock::FAIR, "/fair.bin.gz", FAIR_SIZE, &LiveClock::fair }, { LiveClock::FILMS, "/films.bin.gz", FILMS_SIZE, &LiveClock::films },
    { LiveClock::DIORAMA, "/diorama.bin.gz", DIORAMA_SIZE, &LiveClock::diorama } };
  static uint8_t *drawn = NULL;
  LiveClock::fair = LiveClock::films = LiveClock::diorama = NULL;
  free(drawn);
  drawn = NULL;
  for (auto &d : drawings) {
    if (d.style == style) {
      *d.where = drawn = ImageStore::unpacked(d.file, d.size);
      style = drawn == NULL ? LiveClock::STYLES : style;
      break;
    }
  }
#else
  if (style == LiveClock::FAIR || style == LiveClock::FILMS || style == LiveClock::DIORAMA) {
    style = LiveClock::STYLES;
  }
#endif
  if (style != LiveClock::STYLES && width() == LiveClock::WIDTH && height() == LiveClock::HEIGHT) {
#ifndef PSRAM_SPRITE
    static_assert(sizeof(StaticSprite::output_buffer) >= LiveClock::BUFFER_SIZE, "The display buffer is too small");
#endif
    static_assert(LiveClock::DISPLAYS == NUM_DIGITS, "It's for six displays");
    getSprite();
    // In the fast memory, also if there's PSRAM: it's used all the time. Not enough leaves the face's images, which are
    // stills of it. delete gives it back, as that's free().
    void *room = heap_caps_malloc(sizeof(LiveClock), MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    live = room != NULL ? new (room) LiveClock() : NULL;
    if (live != NULL) {
      loadStrokes(style);
      static uint8_t *cards = NULL;
      LiveClock::cards = NULL;
      LiveClock::cards = loadArt(cards, LiveClock::needsCards(style), ART_CARDS, ART_CARDS_SIZE);
      live->begin(style, StaticSprite::output_buffer, esp_random());
      live->setSpeed(liveSpeedPercent);
      live->setClarity(liveReadability);
      liveBufferUsed = false;
      liveRecolor = true;
      liveDrawn = 0;
      liveDue = 0;
      liveSince = millis();
      memset(liveBottom, 0, sizeof(liveBottom));
    }
  }
  invalidateAllDigits();
  release();
}

// Has the live face draw this digit from now on, if there is one and it's a digit of the clock face.
// Weather icons and slides are images, also with a live face.
bool TFTs::showLiveDigit(uint8_t digit) {
  if (live == NULL) {
    return false;
  }
  if (showDigits == IPSClock::WEATHER || showDigits == IPSClock::SLIDE_SHOW) {
    live->setGlyph(fromLeft(digit), LiveClock::NONE);
    return false;
  }

  const char *name = icons[digit];
  char glyph = ' ';
  if ((name[0] >= '0' && name[0] <= '9') || strcmp(name, "am") == 0 || strcmp(name, "pm") == 0) {
    glyph = name[0];
  } else if (strcmp(name, "colon") == 0) {
    glyph = ':';
  }
  live->setGlyph(fromLeft(digit), glyph);
  return true;
}

// The wire to the displays, for the two that draw on it, see below. Neither has it for more than some 50 us.
static volatile char wireBusy = 0;
static uint8_t wireTo = 0;    // The digit it's connected to
#ifdef CGRAM_OFFSET
static const uint8_t liveLeft = 52, liveTop = 40;    // Where the picture is in the display's memory, rotated as it is
#else
static const uint8_t liveLeft = 0, liveTop = 0;
#endif

#if CONFIG_IDF_TARGET_ESP32 && defined(TFT_DIRECT_SELECT)
static_assert((TFT_ENABLE_H10 | TFT_ENABLE_H1 | TFT_ENABLE_M10 | TFT_ENABLE_M1 | TFT_ENABLE_S10 | TFT_ENABLE_S1 | TFT_DC) < 32, "Pins of the first register");
static const uint32_t everyDisplay = 1 << TFT_ENABLE_H10 | 1 << TFT_ENABLE_H1 | 1 << TFT_ENABLE_M10 | 1 << TFT_ENABLE_M1 | 1 << TFT_ENABLE_S10 | 1 << TFT_ENABLE_S1;
static DRAM_ATTR const uint32_t displayPins[NUM_DIGITS] = { 1 << TFT_ENABLE_H10, 1 << TFT_ENABLE_H1, 1 << TFT_ENABLE_M10, 1 << TFT_ENABLE_M1, 1 << TFT_ENABLE_S10, 1 << TFT_ENABLE_S1 };

// Live faces send most of the time, and what the wires radiate drowned out the Wi-Fi antenna next to them: pings took
// 100 ms and more, half of them got lost, and connections broke. At 26.7 MHz with softer edges the clock answers as it
// does with pictures. Not softer still (GPIO_DRIVE_CAP_0): then the displays misread commands, such as 0x2a, set the
// columns, as 0x28, which turns them off.
static void quietWire(bool quiet) {
  static uint32_t clockWas;
  if (quiet) {
    clockWas = READ_PERI_REG(SPI_CLOCK_REG(SPI_PORT));
    WRITE_PERI_REG(SPI_CLOCK_REG(SPI_PORT), 2 << SPI_CLKCNT_N_S | 1 << SPI_CLKCNT_H_S | 2 << SPI_CLKCNT_L_S);  // 80 MHz / 3
  } else {
    WRITE_PERI_REG(SPI_CLOCK_REG(SPI_PORT), clockWas);
  }
  for (int pin : { TFT_SCLK, TFT_MOSI }) {
    gpio_set_drive_capability((gpio_num_t)pin, quiet ? GPIO_DRIVE_CAP_1 : GPIO_DRIVE_CAP_DEFAULT);
  }
}

// 0.1 us for the last bit to arrive, before the pins that say what it's for and which display it's for change
static inline __attribute__((always_inline)) void settle() {
  for (int i = 0; i < 24; i++) {
    __asm__ __volatile__("nop");
  }
}

static inline __attribute__((always_inline)) void sendLive(uint32_t bits, uint32_t value) {
  WRITE_PERI_REG(SPI_MOSI_DLEN_REG(SPI_PORT), bits - 1);
  WRITE_PERI_REG(SPI_W0_REG(SPI_PORT), value);
  SET_PERI_REG_MASK(SPI_CMD_REG(SPI_PORT), SPI_USR);
  while (READ_PERI_REG(SPI_CMD_REG(SPI_PORT)) & SPI_USR) {
  }
}
static inline __attribute__((always_inline)) void sendLiveCommand(uint8_t command) {
  settle();
  GPIO.out_w1tc = 1 << TFT_DC;
  sendLive(8, command);
  settle();
  GPIO.out_w1ts = 1 << TFT_DC;
}
static inline __attribute__((always_inline)) uint32_t range(uint32_t from, uint32_t to) {    // High bytes first
  return (from >> 8 & 0xff) | (from & 0xff) << 8 | (to >> 8 & 0xff) << 16 | (to & 0xff) << 24;
}

// What setDigit(), setAddrWindow() and pushPixels() do, but in RAM: from flash, with both cores running from it, they took
// longer than the wire, and how much depended on where the linker had put them.
void IRAM_ATTR TFTs::pushLive(void *context, int16_t x, int16_t y, int16_t w, int16_t h, const uint16_t *pixels) {
  uint8_t digit = (uint8_t)(uintptr_t)context;
  while (__atomic_test_and_set(&wireBusy, __ATOMIC_ACQUIRE)) {
  }
  if (digit != wireTo) {
    wireTo = digit;
    settle();
    GPIO.out_w1ts = everyDisplay;
    settle();
    GPIO.out_w1tc = displayPins[digit];
  }
  x += liveLeft;
  y += liveTop;
  sendLiveCommand(TFT_CASET);
  sendLive(32, range(x, x + w - 1));
  sendLiveCommand(TFT_PASET);
  sendLive(32, range(y, y + h - 1));
  sendLiveCommand(TFT_RAMWR);
  uint32_t left = w * h;
  while (left > 0) {
    uint32_t n = left > 32 ? 32 : left;
    volatile uint32_t *to = (volatile uint32_t *)SPI_W0_REG(SPI_PORT);
    for (uint32_t i = 0; i < n; i += 2, pixels += 2) {     // Pixels may start halfway a word
      *to++ = pixels[0] | (uint32_t)(i + 1 < n ? pixels[1] : 0) << 16;
    }
    WRITE_PERI_REG(SPI_MOSI_DLEN_REG(SPI_PORT), n * 16 - 1);
    SET_PERI_REG_MASK(SPI_CMD_REG(SPI_PORT), SPI_USR);
    left -= n;
    while (READ_PERI_REG(SPI_CMD_REG(SPI_PORT)) & SPI_USR) {
    }
  }
  __atomic_clear(&wireBusy, __ATOMIC_RELEASE);
}
#else
static void quietWire(bool) {}

void TFTs::pushLive(void *context, int16_t x, int16_t y, int16_t w, int16_t h, const uint16_t *pixels) {
  uint8_t digit = (uint8_t)(uintptr_t)context;
  while (__atomic_test_and_set(&wireBusy, __ATOMIC_ACQUIRE)) {
  }
  if (digit != wireTo) {
    wireTo = digit;
    tfts->chip_select.setDigit(digit);
  }
  tfts->setAddrWindow(x, y, w, h);
  tfts->pushPixels(pixels, w * h);
  __atomic_clear(&wireBusy, __ATOMIC_RELEASE);
}
#endif

// Draws displays until all are up to date or time's up. Two can do this at the same time.
void TFTs::drawLive(uint8_t worker) {
  static portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
  do {
    uint8_t n = NUM_DIGITS;
    portENTER_CRITICAL(&mux);
    for (uint8_t i = 0; i < NUM_DIGITS && n == NUM_DIGITS; i++) {
      uint8_t next = (liveNext + i) % NUM_DIGITS;
      if (liveDue >> next & 1) {
        n = next;
        liveDue &= ~(1 << n);
        liveNext = (n + 1) % NUM_DIGITS;    // So that none has to wait longer than the others
        liveDrawn++;
      }
    }
    portEXIT_CRITICAL(&mux);
    if (n == NUM_DIGITS) {
      return;
    }
    live->render(n, liveBottom[n], pushLive, (void *)(uintptr_t)displaysFromLeft[n], worker);
  } while (millis() - liveStart < LiveClock::FRAME_MS - 5);
}

#if !CONFIG_FREERTOS_UNICORE
static TaskHandle_t liveTask = NULL;
static SemaphoreHandle_t liveDone = NULL;

void TFTs::liveTaskFn(void *) {
  while (true) {
    ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
    tfts->drawLive(1);
    xSemaphoreGive(liveDone);
  }
}
#endif

// Each step all displays have to be drawn. The other core helps, if it's there. This returns after a frame at
// the latest, or when the display it's at is done, as the buttons and the web page's changes wait for it.
void TFTs::animateLiveFace() {
  unsigned long now = millis();
  if (live == NULL || !enabled || (liveDue == 0 && now - liveFrame < LiveClock::FRAME_MS)) {
    return;
  }
  uint8_t changed = 0;
  for (uint8_t n = 0; n < NUM_DIGITS; n++) {
    changed |= (live->glyphOf(n) != liveGlyphs[n]) << n;
  }
  if (liveQuiet && changed == 0) {
    liveDue = 0;
    return;
  }
  const bool redraws = liveBufferUsed || liveRecolor || liveDimming != dimming;

  claim();
#ifdef USE_DMA
  while(dmaBusy()) {
    delay(1);
  }
#endif

  if (liveBufferUsed) {
    liveBufferUsed = false;
    live->bufferLost();
  }

  if (liveRecolor || liveDimming != dimming) {
    liveRecolor = false;
    liveDimming = dimming;
    uint16_t *colors = live->resetColors();
    for (uint16_t i = 0; i < LiveClock::COLORS; i++) {
      uint16_t color = colors[i];
      if (faceColorSet) {
        uint16_t r = color >> 11, g = (color >> 5) & 0x3f, b = color & 0x1f;
        FaceColor::apply(r, g, b, faceColorShift, faceColorStrength);
        color = r << 11 | g << 5 | b;
      }
      colors[i] = dimColor(color);
    }
    live->useColors();
  }

  if (now - liveFrame >= LiveClock::FRAME_MS) {
    // What there wasn't time to draw is still stepped through, so that a slow face doesn't run slow
    uint8_t steps = liveFrame == 0 ? 1 : (now - liveFrame) / LiveClock::FRAME_MS;
    steps = steps > 4 ? 4 : steps;
    liveFrame = steps < 4 && liveFrame != 0 ? liveFrame + steps * LiveClock::FRAME_MS : now;
    live->step(liveQuiet ? 75 : steps);    // Past what happens at a change: it's seen once
    liveDue = liveQuiet && !redraws ? changed : LiveClock::EVERY;
    for (uint8_t n = 0; n < NUM_DIGITS; n++) {
      liveGlyphs[n] = live->glyphOf(n);
      if (liveQuiet && changed >> n & 1) {
        live->redraw(n);    // Some leave out frames by themselves
      }
    }
  }

  for (uint8_t n = 0; n < NUM_DIGITS; n++) {
    // Not over a status: light there would cover it until it's drawn again, which flickers
    int16_t bottom = hasStatusOn(displaysFromLeft[n]) ? height() - statusSprite->height() : height();
    if (bottom != liveBottom[n]) {
      liveBottom[n] = bottom;
      live->redraw(n);
    }
  }

  uint8_t saved = chip_select.getDigitMap();
  bool swap = getSwapBytes();
  setSwapBytes(false);
  wireTo = NUM_DIGITS;
  liveStart = now;
  startWrite();
  quietWire(true);
#if !CONFIG_FREERTOS_UNICORE
  if (liveTask == NULL && liveDone == NULL) {
    // On core 0, below the tasks there. Without it, for lack of memory, this one draws alone.
    liveDone = xSemaphoreCreateBinary();
    if (liveDone != NULL && xTaskCreatePinnedToCore(liveTaskFn, "Live face", 4096, NULL, tskIDLE_PRIORITY + 1, &liveTask, 0) != pdPASS) {
      liveTask = NULL;
    }
  }
  if (liveTask != NULL) {
    xTaskNotifyGive(liveTask);
  }
#endif
  drawLive(0);
#if !CONFIG_FREERTOS_UNICORE
  if (liveTask != NULL) {
    xSemaphoreTake(liveDone, portMAX_DELAY);
  }
#endif
  quietWire(false);
  endWrite();
  setSwapBytes(swap);
  chip_select.setDigitMap(saved, true);

  if (now - liveSince >= 10000) {
    // Such as "24.8 frames a second on each display"
    uint32_t tenths = liveDrawn * 10000UL / NUM_DIGITS / (now - liveSince);
    char text[48];
    snprintf(text, sizeof(text), "%u.%u frames a second on each display", (unsigned)(tenths / 10), (unsigned)(tenths % 10));
    liveSpeed = text;
    liveDrawn = 0;
    liveSince = now;
  }
  release();
}

void TFTs::setShowDigits(byte show) {
  showDigits = show;
}

void TFTs::setDimming(uint8_t dimming) {
  if (dimming != this->dimming) {
    if (!fadedOut) {   // Otherwise fadeIn() sets it
      SET_DIMMING(dimming);
    }
    this->dimming = dimming;
  }
}

void TFTs::fadeOut() {
  bool requested = fadeRequested;
  fadeRequested = false;
#ifdef DIM_WITH_TFT_BACKLIGHT_PIN
  if (requested && enabled && !fadedOut && fadeMs > 0) {
    rampBacklight(false);
    fadedOut = true;
  }
#endif
}

void TFTs::fadeIn() {
#ifdef DIM_WITH_TFT_BACKLIGHT_PIN
  if (fadedOut) {
    fadedOut = false;
    if (enabled) {
      rampBacklight(true);
    }
  }
#endif
}

// Between off and the brightness over fadeMs, in steps of about 15 ms. Squared, as the eye sees
// a change at low brightness much more than one at high.
void TFTs::rampBacklight(bool up) {
#ifdef DIM_WITH_TFT_BACKLIGHT_PIN
  uint16_t steps = fadeMs / 15 > 0 ? fadeMs / 15 : 1;
  for (uint16_t i = 1; i <= steps; i++) {
    uint32_t x = up ? i : steps - i;    // 0 to steps, of the brightness
    uint8_t level = dimming * x * x / (steps * steps);
    SET_DIMMING(level);
    delay(fadeMs / steps);
  }
#endif
}

void TFTs::invalidateAllDigits() {
  for (uint8_t digit=0; digit < NUM_DIGITS; digit++) {
    setDigit(digit, INVALID_DIGIT, TFTs::no);
  }
}

void TFTs::begin(fs::FS& fs) {
  if (tftMutex == 0) {
    tftMutex = xSemaphoreCreateRecursiveMutex();
  }

  this->fs = &fs;
  
  // Start with all displays selected.
  chip_select.begin();
  chip_select.setAll();
  writecommand(1);

  // Initialize the super class.
  init();

#ifdef USE_DMA
  initDMA();
#endif
  
  // Clear all displays
  fillScreen(TFT_BLACK);

  invalidateAllDigits();

  // Turn power on to displays.
  TFT_BACKLIGHT_INIT; // Set pin for turning tft backlight on and off.

  enableAllDisplays();
}

void TFTs::enableAllDisplays() {
  chip_select.setAll();
  writecommand(0x29); // Display ON
  if (!fadedOut) {   // Otherwise fadeIn() turns it on, once the new pictures are drawn
    TFT_BACKLIGHT_ON;
  }
  enabled = true;
}

void TFTs::disableAllDisplays() {
  chip_select.setAll();
  writecommand(0x28); // Display OFF
  TFT_BACKLIGHT_OFF;
  enabled = false;
}

void TFTs::clear() {
  // Start with all displays selected.
  chip_select.setAll();
  enableAllDisplays();
}

void TFTs::setDigit(uint8_t digit, const char *name, show_t show) {
  bool changed = strcmp(icons[digit], name) != 0;
  strcpy(icons[digit], name);

  if (live != NULL && strcmp(name, INVALID_DIGIT) == 0) {
    live->setGlyph(fromLeft(digit), LiveClock::NONE);  // Until it's shown again, as something else may be
    liveBufferUsed = true;
  }
  
  if (show != no && (changed || show == force)) {
    showDigit(digit);
  }
}

/* 
 * Displays the bitmap for the value to the given digit. 
 */
void TFTs::showDigit(uint8_t digit) {
  if (!enabled) {
    return;
  }

  if (showLiveDigit(digit)) {
    return;
  }

  if (*icons[digit] == 0) {
#ifdef USE_DMA
    while(dmaBusy()) {
      delay(1);
    }
#endif
    chip_select.setDigit(digit);
    fillScreen(TFT_BLACK);
    drawnForEffect(digit, false);
    drawStatus(digit);
  } else {
    unsigned long start = millis();
    TFT_eSprite& sprite = drawImage(digit);
#ifdef DEBUG_OUTPUT
    Serial.printf("Draw image took %d ms\n", millis() - start);
#endif
    drawnForEffect(digit, true);
#ifndef USE_DMA
    sprite.pushSprite(0,0);
#endif
    drawStatus(digit);
  }
}

// What's in the display buffer, or nothing but black, is on a display now
void TFTs::drawnForEffect(uint8_t digit, bool picture) {
  if (showDigits == IPSClock::WEATHER || showDigits == IPSClock::SLIDE_SHOW || width() != FaceEffect::W || height() != FaceEffect::H) {
    effect.leave(digit);
  } else {
    effect.drawn(digit, picture ? (const uint16_t *)StaticSprite::output_buffer : NULL);
#ifndef USE_DMA
    if (picture) {    // So that nothing is gone until the next frame
      effect.draw(digit, height(), effectBrightness(), pushToBuffer, NULL);
    }
#endif
  }
}

void TFTs::pushToBuffer(void *, int16_t x, int16_t y, int16_t w, int16_t, const uint16_t *pixels) {
  memcpy(StaticSprite::output_buffer + (y * FaceEffect::W + x) * sizeof(uint16_t), pixels, w * sizeof(uint16_t));
}

uint8_t TFTs::effectBrightness() {
#ifdef DIM_WITH_TFT_BACKLIGHT_PIN
  return 255;
#else
  return dimming;
#endif
}

void TFTs::setEffect(uint8_t kind) {
  if (kind != effectWanted) {
    effectWanted = kind;
    claim();
    static uint8_t *snow = NULL;
    FaceEffect::crystals = NULL;
    FaceEffect::crystals = loadArt(snow, kind == FaceEffect::SNOW, ART_SNOW, ART_SNOW_SIZE);
    effect.use((FaceEffect::Kind)kind);
    invalidateAllDigits();
    release();
  }
}

// Opening a picture takes 50 ms and reading it as long, which is a few frames of the effect. So meanwhile the other core draws
// it, for the task that's waiting for the file and has claimed the displays, so that nothing else uses them.
#if !CONFIG_FREERTOS_UNICORE
static TaskHandle_t effectTask = NULL;
static SemaphoreHandle_t effectDone = NULL;
static volatile bool effectHelps = false;

void TFTs::effectTaskFn(void *) {
  while (true) {
    ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
    while (effectHelps) {
      tfts->drawEffect();
      delay(2);
    }
    xSemaphoreGive(effectDone);
  }
}

bool TFTs::startEffectHelper() {
  if (effect.inUse() == FaceEffect::NONE) {
    return false;
  }
  if (effectTask == NULL && effectDone == NULL) {
    effectDone = xSemaphoreCreateBinary();
    if (effectDone != NULL && xTaskCreatePinnedToCore(effectTaskFn, "Effect", 3584, NULL, tskIDLE_PRIORITY + 1, &effectTask, 0) != pdPASS) {
      effectTask = NULL;    // No memory for it: the effect stands still for a moment
    }
  }
  if (effectTask == NULL) {
    return false;
  }
  claim();
  effectHelps = true;
  xTaskNotifyGive(effectTask);
  return true;
}

void TFTs::stopEffectHelper() {
  effectHelps = false;
  xSemaphoreTake(effectDone, portMAX_DELAY);
  release();
}
#else
bool TFTs::startEffectHelper() { return false; }
void TFTs::stopEffectHelper() {}
#endif

void TFTs::animateEffect() {
  if (effect.inUse() != FaceEffect::NONE) {
    claim();
    drawEffect();
    release();
  }
}

// The caller has claimed the displays
void TFTs::drawEffect() {
  unsigned long passed = millis() - effectFrame;
  if (effect.inUse() == FaceEffect::NONE || !enabled || passed < effect.frameMs()) {
    return;
  }
  effectFrame += passed;

#ifdef USE_DMA
  while(dmaBusy()) {
    delay(1);
  }
#endif
  uint8_t saved = chip_select.getDigitMap();
  bool swap = getSwapBytes();
  setSwapBytes(false);
  effect.step(passed);
  wireTo = NUM_DIGITS;
  startWrite();
  quietWire(true);    // For Wi-Fi, as a live face
  for (uint8_t digit = 0; digit < NUM_DIGITS; digit++) {
    if (strcmp(icons[digit], INVALID_DIGIT) == 0) {   // Something else was drawn there, or will be
      effect.leave(digit);
      continue;
    }
    // Not over a status: that isn't drawn again until it changes
    effect.draw(digit, hasStatusOn(digit) ? height() - statusSprite->height() : height(), effectBrightness(), pushLive, (void *)(uintptr_t)digit);
  }
  quietWire(false);
  endWrite();
  setSwapBytes(swap);
  chip_select.setDigitMap(saved, true);
}

uint8_t calc_shift(uint16_t mask) {
    uint8_t count = 0;
    if ((mask & 0xFFFF) == 0) {
        count += 16;
        mask >>= 16;
    }
    if ((mask & 0xFF) == 0) {
        count += 8;
        mask >>= 8;
    }
    if ((mask & 0xF) == 0) {
        count += 4;
        mask >>= 4;
    }
    if ((mask & 0x3) == 0) {
        count += 2;
        mask >>= 2;
    }
    if ((mask & 0x1) == 0) {
        count += 1;
    }
    return count;
}

uint16_t rotate_right(uint16_t value, int count) {
  return (value >> count) | (value << (16 - count));
}

// These BMP functions are stolen directly from the TFT_SPIFFS_BMP example in the TFT_eSPI library.
// Unfortunately, they aren't part of the library itself, so I had to copy them.
// I've modified DrawImage to buffer the whole image at once instead of doing it line-by-line.
bool TFTs::LoadBMPImageIntoBuffer(fs::File &bmpFile) {
  uint32_t bmpStart, headerSize, paletteSize = 0;
  int16_t w, h, row, col;
  uint16_t  r, g, b, bitDepth;
  
  // First two bytes should already have been read
  bmpFile.seek(8, fs::SeekCur); // Skip file size and a reserved word
  bmpStart = read32(bmpFile); // start of bitmap
  headerSize = read32(bmpFile); // header size
  int32_t bmpWidth = read32(bmpFile); // width
  int32_t bmpHeight = read32(bmpFile); // height, negative if the rows are top down

  // Images come from uploaded archives so don't trust the header. Anything bigger than
  // the display would overflow the row buffers in LoadImageBytesIntoSprite().
  if (bmpWidth <= 0 || bmpWidth > TFT_WIDTH || bmpHeight == 0 || abs(bmpHeight) > TFT_HEIGHT) {
    return false;
  }
  w = bmpWidth;
  h = bmpHeight;
  uint16_t planes = read16(bmpFile); // color planes (must be 1)
  if (planes != 1) {
#ifdef DEBUG_OUTPUT
    Serial.print("Bad color planes: ");
    Serial.println(planes);
#endif
    return false;
  }

  bitDepth = read16(bmpFile);
  if (bitDepth != 24 && bitDepth != 16 && bitDepth != 1 && bitDepth != 4 && bitDepth != 2 && bitDepth != 8) {
#ifdef DEBUG_OUTPUT
    Serial.print("Bad bit depth: ");
    Serial.println(bitDepth);
#endif
    return false;
  }

  int32_t compression = read32(bmpFile);

#ifdef DEBUG_OUTPUT
  Serial.print("image W, H, BPP: ");
  Serial.print(w); 
  Serial.print(", "); 
  Serial.print(h);
  Serial.print(", "); 
  Serial.println(bitDepth);
  Serial.print("dimming: ");
  Serial.println(dimming);
#endif
  uint32_t *palette = NULL;
  MaskData maskData;
  if (bitDepth <= 8) // 1,2,4,8 bit bitmap: read color palette
  {
    read32(bmpFile); read32(bmpFile); read32(bmpFile); // size, w resolution, h resolution
    paletteSize = read32(bmpFile);
    if (paletteSize == 0) paletteSize = 1 << bitDepth; // if 0, size is 2^bitDepth
    if (paletteSize > (1u << bitDepth)) {
      return false;   // A pixel can't index more colors than this
    }

    // On the heap because the clock task doesn't have 1K of stack to spare. Room for every
    // color a pixel can index, even if the palette is shorter.
    palette = (uint32_t*)heap_caps_calloc(1 << bitDepth, sizeof(uint32_t), MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    if (palette == NULL) {
      return false;
    }

    if (compression == 3) {
      bmpFile.seek(14 + 12 + headerSize); // start of color palette
    } else if (compression == 6) {
      bmpFile.seek(14 + 16 + headerSize); // start of color palette
    } else {
      bmpFile.seek(14 + headerSize); // start of color palette
    }
    for (uint16_t i = 0; i < paletteSize; i++) {
      palette[i] = read32(bmpFile);
      if (recolor) {
        palette[i] = FaceColor::applyToPaletteEntry(palette[i], faceColorShift, faceColorStrength);
      }
    }
  } else if (bitDepth == 16) {
    // Seek past some data
    bmpFile.seek(20, fs::SeekCur);
    if (bmpFile.position() != bmpStart) {
      maskData.rMask = read32(bmpFile);
      maskData.rShift = (calc_shift(maskData.rMask) - (5 - __builtin_popcount(maskData.rMask))) % 16;
      maskData.gMask = read32(bmpFile);
      maskData.gShift = (calc_shift(maskData.gMask) - (6 - __builtin_popcount(maskData.gMask))) % 16;
      maskData.bMask = read32(bmpFile);
      maskData.bShift = (calc_shift(maskData.bMask) - (5 - __builtin_popcount(maskData.bMask))) % 16;
      if (maskData.gMask != 0x07e0) {  // 0x07e0 is the green mask for RGB565
        // We have either ARGB4444 or ARGB1555
        maskData.aMask = read32(bmpFile);
        maskData.aShift = calc_shift(maskData.aMask);
      }
#ifdef DEBUG_OUTPUT
      Serial.printf("rMask=%04x, rShift=%04x, gMask=%04x, gShift=%04x, bMask=%04x, bShift=%04x, aMask=%04x, aShift=%04x\n",
        maskData.rMask, maskData.rShift, maskData.gMask, maskData.gShift, maskData.bMask, maskData.bShift, maskData.aMask, maskData.aShift
      );
#endif
    }
  }

  bmpFile.seek(bmpStart);

  bool loaded = LoadImageBytesIntoSprite(w, abs(h), bitDepth, ((bitDepth * w +31) >> 5) * 4, h > 0, &maskData, palette, bmpFile);
  free(palette);

  return loaded;
}

bool TFTs::LoadCLKImageIntoBuffer(fs::File &clkFile) {
  int16_t w, h;

  // First two bytes should already have been read
  w = read16(clkFile);
  h = read16(clkFile);

  // Don't trust the header, see LoadBMPImageIntoBuffer()
  if (w <= 0 || w > TFT_WIDTH || h <= 0 || h > TFT_HEIGHT) {
    return false;
  }
#ifdef DEBUG_OUTPUT
  Serial.print("image W, H: ");
  Serial.print(w); 
  Serial.print(", "); 
  Serial.println(h);
  Serial.print("dimming: ");
  Serial.println(dimming);
#endif

  MaskData maskData;

  return LoadImageBytesIntoSprite(w, h, 16, w * 2, false, &maskData, 0, clkFile);
}

uint16_t TFTs::dimColor(uint16_t color) {
#ifdef DIM_WITH_TFT_BACKLIGHT_PIN
  return color;
#else
  if (dimming == 255) {
    return color;
  }

#define TFT_RED         0xF800      /* 255,   0,   0 */

  // 16 BPP pixel format: R5, G6, B5 ; bin: RRRR RGGG GGGB BBBB
  // align to 8-bit value (MSB left aligned)
  uint16_t r, g, b;

  r = color >> 11;
  g = (color >> 5) & 0x3f;
  b = color & 0x1f;

  r *= dimming;
  g *= dimming;
  b *= dimming;
  r = r >> 8;
  g = g >> 8;
  b = b >> 8;

  return (r << 11) | (g << 5) | b;
#endif
}

void TFTs::setMonochromeColor(int color) {
  monochromeColor = color;
}

bool TFTs::isLiveFor24Hours() {
  return live != NULL && LiveClock::isFor24Hours(liveStyle);
}

void TFTs::setLiveLook(uint8_t speed, uint8_t readability) {
  liveSpeedPercent = speed;
  liveReadability = readability;
  if (live != NULL) {
    live->setSpeed(speed);
    live->setClarity(readability);
  }
}

bool TFTs::setFaceColor(uint16_t hue, uint8_t strength) {
  int32_t shift = FaceColor::shiftOf(hue);
  bool set = FaceColor::changes(hue, strength);
  if (set == faceColorSet && (!set || (shift == faceColorShift && strength == faceColorStrength))) {
    return false;
  }

  faceColorShift = shift;
  faceColorStrength = strength;
  faceColorSet = set;
  liveRecolor = true;
  return true;
}

bool TFTs::LoadImageBytesIntoSprite(int16_t w, int16_t h, uint8_t bitDepth, int16_t rowSize, bool reversed, MaskData *pMaskData, uint32_t *palette, fs::File &file) {
  // Calculate top left coords of box - default to MIDDLE_CENTER
  int16_t x = (TFT_WIDTH - boxWidth) / 2;
  int16_t y = (TFT_HEIGHT - boxHeight) / 2;

  switch (imageJustification) {
    case TOP_LEFT: x = y = 0; break;
    case TOP_CENTER: y = 0; break;
    case TOP_RIGHT: x = (TFT_WIDTH - boxWidth); y = 0; break;
    case MIDDLE_LEFT: x = 0; break;
    case MIDDLE_RIGHT: x = (TFT_WIDTH - boxWidth); break;
    case BOTTOM_LEFT: x = 0; y = (TFT_HEIGHT - boxHeight); break;
    case BOTTOM_CENTER: y = (TFT_HEIGHT - boxHeight); break;
    case BOTTOM_RIGHT: x = (TFT_WIDTH - boxWidth); y = (TFT_HEIGHT - boxHeight); break;
  }

  // Center image in box
  int16_t imgXOffset = (boxWidth - w) / 2;
  int16_t imgYOffset = (boxHeight - h) / 2;

  x += imgXOffset;
  y += imgYOffset;

  uint32_t outputBufferSize = w * 2;
  if (outputBufferSize < rowSize) {
    outputBufferSize = rowSize; // So that input and output buffer can be the same. Basically for bitDepth >= 16
  }
  uint8_t outputBuffer[outputBufferSize];
  uint8_t alphaBuffer[w];

  uint32_t inputBufferSize = rowSize;
  uint8_t *inputBuffer = outputBuffer;

  if (bitDepth < 16) {
    inputBuffer = (uint8_t*)heap_caps_malloc(inputBufferSize, MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    if (inputBuffer == NULL) {
      return false;
    }
  }

  uint8_t opaque = rotate_right(pMaskData->aMask, pMaskData->aShift);
  if (bitDepth == 1 && monochromeColor >= 0) {
    opaque = 1;
  }
#ifdef DEBUG_OUTPUT
  Serial.printf("image w=%d, h=%d, dimming=%d, rowSize=%d, reversed=%d, inputBufferSize=%d, outputBufferSize=%d\n", w, h, dimming, rowSize, reversed, inputBufferSize, outputBufferSize);
  Serial.printf("bitDepth=%d, opaque=%d, aMask=%04x, aShift=%d\n", bitDepth, opaque, pMaskData->aMask, pMaskData->aShift);
#endif
  StaticSprite& sprite = getSprite();
  bool leaveBackground = opaque != 0;
  leaveBackground = leaveBackground || (w == TFT_WIDTH && h == TFT_HEIGHT);
  if (!leaveBackground) {
    sprite.fillSprite(0);
  }
  
  bool oldSwapBytes = sprite.getSwapBytes();
  sprite.setSwapBytes(true);

  // 0,0 coordinates are top left
  int spriteRow = 0;
#ifdef USE_DMA
  int dmaBufRows = 0;
  spriteRow = h + imgYOffset;
  if (h != sprite.height()) {
      while (dmaBusy()) {
        delay(1);
      }
      pushImageDMA(0, spriteRow, sprite.width(), sprite.height() - spriteRow, (uint16_t const*)(&StaticSprite::output_buffer[sprite.width() * spriteRow * 2]));
  }
#endif
  // dimColor() takes a uint16_t, so keep -1 meaning 'use the palette'
  int oneBitColor = monochromeColor >= 0 ? dimColor(monochromeColor) : -1;
  uint16_t lastIn = 0, lastOut = 0;  // Black stays black

  for (int row = 0; row < h; row++) {
    size_t read = file.read(inputBuffer, inputBufferSize);
    if (read != inputBufferSize) {
#ifdef DEBUG_OUTPUT
      Serial.println("Bytes read, bytes asked for:");
      Serial.print(read);
      Serial.print(", ");
      Serial.println(inputBufferSize);
#endif
      break;
    }
    
    // Colors are already in 16-bit R5, G6, B5 format
#ifdef DIM_WITH_TFT_BACKLIGHT_PIN
    if (
      bitDepth != 16
      || pMaskData->aMask != 0
      || recolor
#ifdef TFTS_FX
      || IPSClock::getFx() != IPSClock::NONE
#endif
    ) {
#else
    if (
      dimming != 255
      || bitDepth != 16
      || pMaskData->aMask != 0
      || recolor
#ifdef TFTS_FX
      || TFTs::getFx() != NONE
#endif
    ) {
#endif
      uint8_t*  inputPtr = inputBuffer;

      for (int col = 0; col < w; col++)
      {
        uint16_t r, g, b;
        uint32_t c = 0;
        int pixel = 0;

        switch (bitDepth) {
          case 32:
            inputPtr++;
          case 24:
            // To 5/6/5 bits, like the palette colours below: finalPixel packs them as they are
            b = *inputPtr++ >> 3;
            g = *inputPtr++ >> 2;
            r = *inputPtr++ >> 3;
            break;
          case 16:
            {
              uint16_t pix;
              ((uint8_t *)&pix)[0] = inputBuffer[col*2]; // LSB
              ((uint8_t *)&pix)[1] = inputBuffer[col*2+1]; // MSB

              // align to 8-bit value (MSB left aligned)
              r = rotate_right((pix & pMaskData->rMask), pMaskData->rShift);
              g = rotate_right((pix & pMaskData->gMask), pMaskData->gShift);
              b = rotate_right((pix & pMaskData->bMask), pMaskData->bShift);
              if (opaque != 0) {
                alphaBuffer[col] = rotate_right((pix & pMaskData->aMask), pMaskData->aShift) * 255 / opaque;
              }
            }
            break;
          case 8:
            c = palette[*inputPtr++];
            b = (c >> 3) & 0x1f; g = (c >> 10) & 0x3f; r = (c >> 19) & 0x1f;
            // b = c & 0xff; g = (c >> 8) & 0xff; r = (c >> 16) & 0xff;
            break;
          case 4:
            c = palette[(*inputPtr >> ((col & 0x01)?0:4)) & 0x0F];
            if (col & 0x01) inputPtr++;
            b = (c >> 3) & 0x1f; g = (c >> 10) & 0x3f; r = (c >> 19) & 0x1f;
            break;
          case 2:
            pixel = (*inputPtr >> ((3 - (col & 0x03))<< 1)) & 0x03;
            if ((col & 0x03) == 0x03) inputPtr++;
            c = palette[pixel];
            b = (c >> 3) & 0x1f; g = (c >> 10) & 0x3f; r = (c >> 19) & 0x1f;
            break;
          case 1:
            pixel = (*inputPtr >> (7 - (col & 0x07))) & 0x01;
            if ((col & 0x07) == 0x07) inputPtr++;
            alphaBuffer[col] = 255;
            if (oneBitColor >= 0 && pixel == 1) {
              r = (oneBitColor >> 11) & 0x1f;
              b = (oneBitColor) & 0x1f;
              g = (oneBitColor >> 5) & 0x3f;
            } else {
              c = palette[pixel];
              b = (c >> 3) & 0x1f; g = (c >> 10) & 0x3f; r = (c >> 19) & 0x1f;
              if (b == 0 && g == 0 && r == 0) {
                alphaBuffer[col] = 0;
              }
            }
            break;
        }
        // A palette was recoloured as it was read, see LoadBMPImageIntoBuffer()
        if (recolor && bitDepth >= 16) {
          // Faces have runs of the same colour, and the last pixel has the same answer
          uint16_t in = (r << 11) | (g << 5) | b;
          if (in != lastIn) {
            lastIn = in;
            FaceColor::apply(r, g, b, faceColorShift, faceColorStrength);
            lastOut = (r << 11) | (g << 5) | b;
          } else {
            r = lastOut >> 11; g = (lastOut >> 5) & 0x3f; b = lastOut & 0x1f;
          }
        }
#ifdef TFTS_FX
        if (TFTs::getFx() == IPSClock::GREYSCALE) {
          // convert to greyscale
          // if they were all 8 bit: uint8_t grey = r * 299 + g * 587 + b * 114 / 1000;
          uint16_t grey = (((r * 598) + 299) + (g * 587) + ((b * 228) + 114)) / 1000;
          r = grey >> 1;
          g = grey;
          b = grey >> 1;
          r = (r * (oneBitColor >> 11)) / 31;
          g = (g * ((oneBitColor >> 5) & 0x3f)) / 63;
          b = (b * (oneBitColor & 0x1f)) / 31;
        }
#endif
#ifndef DIM_WITH_TFT_BACKLIGHT_PIN        
        if (dimming != 255 && bitDepth != 1) {
          r *= dimming;
          g *= dimming;
          b *= dimming;
          r = r >> 8;
          g = g >> 8;
          b = b >> 8;
        }
#endif
        // convert to RGB565
        uint16_t finalPixel = (r << 11) | (g << 5) | b;
        outputBuffer[col*2+1] = finalPixel >> 8;
        outputBuffer[col*2] = finalPixel & 0xff;
      }
    }

    int spriteRow = reversed ? (h-row-1) + y : row + y;
    if (opaque != 0) {
      sprite.pushImageWithAlpha(x, spriteRow, w, 1, (uint16_t*)outputBuffer, alphaBuffer, 255);
    } else {
      sprite.pushImage(x, spriteRow, w, 1, (uint16_t*)outputBuffer);
    }
#ifdef USE_DMA
    dmaBufRows++;
    if (dmaBufRows == 10) {
      while (dmaBusy()) {
        delay(1);
      }
      pushImageDMA(0, spriteRow, sprite.width(), dmaBufRows, (uint16_t const*)(&StaticSprite::output_buffer[sprite.width() * spriteRow * 2]));
      dmaBufRows = 0;
    }
#endif
  }

#ifdef USE_DMA
  if (dmaBufRows != 0 || spriteRow != 0) {
      while (dmaBusy()) {
        delay(1);
      }
      pushImageDMA(0, 0, sprite.width(), spriteRow + dmaBufRows, (uint16_t const*)(&StaticSprite::output_buffer[0]));
  }
#endif

  sprite.setSwapBytes(oldSwapBytes);

  if (bitDepth < 16) {
    free(inputBuffer);
  }

  return true;
}

bool TFTs::LoadImageIntoBuffer(const char* filename) {
  bool loaded = false;

  // No exists() check first, it opens the file too
  fs::File file = ImageStore::isIn(filename) ? ImageStore::open(filename) : fs->open(filename, "r");
  if (file) {
    // The C library would read it through a 4 KB buffer, for every digit that changes. Its rows are a few
    // hundred bytes, and LittleFS has its own 512 byte cache.
    file.setBufferSize(512);
    uint16_t magic = read16(file);

    if (magic == 0x4B43) { // look for "CK" header
      loaded = LoadCLKImageIntoBuffer(file);
    }

    if (magic == 0x4D42) {
      loaded = LoadBMPImageIntoBuffer(file);
    }

    file.close();
  }

  if (!loaded) {
    getSprite().fillSprite(0);
  }
  return loaded;
}

TFT_eSprite& TFTs::drawImage(uint8_t digit) {
#ifdef DEBUG_OUTPUT
  uint32_t StartTime = millis();
#endif
  char filename[255];

  yield();

#ifdef USE_DMA
  while(dmaBusy()) {
    delay(1);
  }
#endif
  chip_select.setDigit(digit);

  // Each cache has two directories, see ImageUnpacker.h
  if (showDigits == IPSClock::WEATHER) {
    strcpy(filename, ImageUnpacker::cacheDir("/ips/weather_cache").c_str());
  } else if (showDigits == IPSClock::SLIDE_SHOW) {
    strcpy(filename, ImageUnpacker::cacheDir("/ips/slides_cache").c_str());
  } else {
    strcpy(filename, ImageUnpacker::cacheDir("/ips/cache").c_str());
  }
  strcat(filename, "/");
  strcat(filename, icons[digit]);
  strcat(filename, ".bmp");
  
  recolor = faceColorSet && showDigits != IPSClock::WEATHER && showDigits != IPSClock::SLIDE_SHOW;
  bool helped = startEffectHelper();
  LoadImageIntoBuffer(filename);
  if (helped) {
    stopEffectHelper();
  }
  recolor = false;
  // }
#ifdef USE_DMA
  else {
    TFT_eSprite& sprite = getSprite();
    pushImageDMA(0, 0, sprite.width(), sprite.height(), (uint16_t const*)(&StaticSprite::output_buffer[0]));
  }
#endif

  return getSprite();
#ifdef DEBUG_OUTPUT
  Serial.print("img transfer: ");  
  Serial.println(millis() - StartTime);  
#endif
}


// These read 16- and 32-bit types from the SD card file.
// BMP data is stored little-endian, Arduino is little-endian too.
// May need to reverse subscript order if porting elsewhere.

uint16_t TFTs::read16(fs::File &f) {
  uint16_t result;
  ((uint8_t *)&result)[0] = f.read(); // LSB
  ((uint8_t *)&result)[1] = f.read(); // MSB
  return result;
}

uint32_t TFTs::read32(fs::File &f) {
  uint32_t result;
  ((uint8_t *)&result)[0] = f.read(); // LSB
  ((uint8_t *)&result)[1] = f.read();
  ((uint8_t *)&result)[2] = f.read();
  ((uint8_t *)&result)[3] = f.read(); // MSB
  return result;
}
//// END STOLEN CODE
