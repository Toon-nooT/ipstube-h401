// The firmware's LiveClock for the simulator: the same source, compiled to WebAssembly by build.mjs.
// Each display is a 135 x 240 RGB565 picture (high byte first) that render() draws the changes into.
#include "../../firmware/src/LiveClock.cpp"
#include "../../firmware/src/LiveScenes.cpp"
#include "../../firmware/src/LiveMoreScenes.cpp"
#include "../../firmware/src/LiveNightScenes.cpp"
#include "../../firmware/src/LiveTimeScenes.cpp"
#include "../../firmware/src/LiveHauntedScenes.cpp"
#include "../../firmware/src/LiveCuteScenes.cpp"
#include "../../firmware/src/LiveBeachScenes.cpp"
#include "../../firmware/src/LiveOddScenes.cpp"
#include "../../firmware/src/LiveCityScene.cpp"
#include "../../firmware/src/LiveFairScene.cpp"
#include "../../firmware/src/LiveBeeScene.cpp"
#include "../../firmware/src/LiveMeshScene.cpp"
#include "../../firmware/src/LiveFilmScene.cpp"
#include "../../firmware/src/LiveFluidScenes.cpp"
#include "../../firmware/src/LiveDioramaScene.cpp"
#include "../../firmware/src/FaceColor.h"

// What the clock has as /strokes.bin, see LiveClock::strokesFor(). build.mjs writes this.
static const uint8_t allStrokes[] = {
#include "strokes.inc"
};
static bool ownStrokes = true;
// And as /art.bin
static const uint8_t allArt[] = {
#include "art.inc"
};
#ifdef FROM_FILES
// The clock has these files itself, so its web page puts what a face needs here: see file_of() and livefaces.js
alignas(4) static uint8_t drawings[FAIR_SIZE > FILMS_SIZE ? FAIR_SIZE > DIORAMA_SIZE ? FAIR_SIZE : DIORAMA_SIZE : FILMS_SIZE > DIORAMA_SIZE ? FILMS_SIZE : DIORAMA_SIZE];
static const uint8_t *const allFair = drawings, *const allFilms = drawings, *const allDiorama = drawings;
#else
// And as /fair.bin.gz, unpacked
alignas(4) static const uint8_t allFair[] = {
#include "fair.inc"
};
// And as /films.bin.gz
alignas(4) static const uint8_t allFilms[] = {
#include "films.inc"
};
// And as /diorama.bin.gz
alignas(4) static const uint8_t allDiorama[] = {
#include "diorama.inc"
};
#endif

#define EXPORT(name) extern "C" __attribute__((export_name(#name)))

extern "C" void *memset(void *p, int v, unsigned long n) { unsigned char *c = (unsigned char *)p; while (n--) *c++ = v; return p; }
extern "C" void *memcpy(void *p, const void *q, unsigned long n) { unsigned char *c = (unsigned char *)p; const unsigned char *s = (const unsigned char *)q; while (n--) *c++ = *s++; return p; }

static LiveClock clock;
static uint8_t buffer[LiveClock::BUFFER_SIZE];
static uint16_t pictures[LiveClock::DISPLAYS][LiveClock::HEIGHT][LiveClock::WIDTH];
static uint32_t sent;	// Bytes the clock would send: the pixels, and 11 for each place

static void push(void *context, int16_t x, int16_t y, int16_t w, int16_t h, const uint16_t *pixels) {
	uint16_t (*picture)[LiveClock::WIDTH] = (uint16_t (*)[LiveClock::WIDTH])context;
	for (int16_t j = 0; j < h; j++) for (int16_t i = 0; i < w; i++) picture[y + j][x + i] = pixels[j * w + i];
	sent += 11 + w * h * 2;
}

// To be called once, first. Without it the linker would run the constructors again at every call.
extern "C" void __wasm_call_ctors();
EXPORT(_initialize) void initialize() { __wasm_call_ctors(); }

// Off: every style with the strokes of LiveGlyphs.h, as on a clock without that file. Before begin().
EXPORT(set_strokes) void setStrokes(int on) { ownStrokes = on; }
EXPORT(begin) void begin(int style, uint32_t seed) {
	uint8_t set = LiveClock::strokesFor((LiveClock::Style)style);
	LiveClock::strokes = ownStrokes && (set + 1) * LiveClock::STROKES_SIZE <= sizeof(allStrokes) ? allStrokes + set * LiveClock::STROKES_SIZE : nullptr;
	LiveClock::cards = allArt + ART_CARDS;
	LiveClock::fair = allFair;
	LiveClock::films = allFilms;
	LiveClock::diorama = allDiorama;
	clock.begin((LiveClock::Style)style, buffer, seed);
}
// The number of the style with the name at name(), or -1
static char wanted[32];
EXPORT(name) char *name() { return wanted; }
EXPORT(style_of) int styleOf() { LiveClock::Style s = LiveClock::styleOf(wanted); return s == LiveClock::STYLES ? -1 : s; }
EXPORT(slider_of) const char *sliderOf(int style) { return LiveClock::sliderOf(style); }
// What a style needs of the clock's files, unpacked at file_at(). Empty if it's nothing, or in here already.
EXPORT(file_of) const char *fileOf(int style) {
#ifdef FROM_FILES
	return style == LiveClock::FAIR ? "/fair.bin" : style == LiveClock::FILMS ? "/films.bin" : style == LiveClock::DIORAMA ? "/diorama.bin" : "";
#else
	return "";
#endif
}
EXPORT(file_at) uint8_t *fileAt() {
#ifdef FROM_FILES
	return drawings;
#else
	return nullptr;
#endif
}
EXPORT(is_24) int is24(int style) { return LiveClock::isFor24Hours((LiveClock::Style)style); }
EXPORT(buffer_lost) void bufferLost() { for (uint8_t &b : buffer) b = 0xa5; clock.bufferLost(); }
EXPORT(set_glyph) void setGlyph(int d, int g) { clock.setGlyph(d, (char)g); }
EXPORT(set_look) void setLook(int speed, int clarity) { clock.setSpeed(speed); clock.setClarity(clarity); }
EXPORT(redraw) void redraw(int d) { clock.redraw(d); }
EXPORT(step) void step() { clock.step(); }
EXPORT(step_some) void stepSome(int frames) { clock.step(frames); }
EXPORT(render) uint32_t render(int d, int bottom) { sent = 0; clock.render(d, bottom, push, pictures[d]); return sent; }
EXPORT(picture) uint16_t *picture(int d) { return &pictures[d][0][0]; }
// The same as TFTs::animateLive()
EXPORT(set_color) void setColor(int hue, int strength) {
	uint16_t *colors = clock.resetColors();
	if (FaceColor::changes(hue, strength)) {
		int32_t shift = FaceColor::shiftOf(hue);
		for (uint16_t i = 0; i < LiveClock::COLORS; i++) {
			uint16_t r = colors[i] >> 11, g = colors[i] >> 5 & 0x3f, b = colors[i] & 0x1f;
			FaceColor::apply(r, g, b, shift, strength);
			colors[i] = r << 11 | g << 5 | b;
		}
	}
	clock.useColors();
}
