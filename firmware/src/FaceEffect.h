#ifndef _FACE_EFFECT_H
#define _FACE_EFFECT_H

#include <stdint.h>

/*
 * Something that moves on an ordinary clock face, behind the digits: snow, rain that splashes on them, or a night sky.
 *
 * There's no memory for the pictures on the displays, and reading them again for every flake that moved takes too long.
 * So this finds out what the background of a picture is when it's drawn, and only draws there: a bit for each pixel, and
 * a colour for each cell of 8 x 8 pixels to put back. That's 6 KB for each display, read and written 32 bits at a time only, so
 * that it can be in memory that an ESP32 has no other use for. Background is what's even in colour
 * from the edges of the display inward, and what looks the same inside the digits.
 *
 * It doesn't know about the displays or the clock, so that it can be tested without them.
 */
class FaceEffect {
public:
	// The snow crystals from /art.bin, see Art.h. Without them all flakes are specks.
	static const uint8_t *crystals;

	enum Kind : uint8_t { NONE, SNOW, RAIN, STARS, KINDS };

	static const uint8_t DISPLAYS = 6;
	static const int16_t W = 135, H = 240;
	uint16_t frameMs() const { return kind == RAIN ? 45 : 60; }

	// Sends w x h pixels to the display, in the byte order of the displays
	typedef void (*Push)(void *context, int16_t x, int16_t y, int16_t w, int16_t h, const uint16_t *pixels);

	~FaceEffect() { use(NONE); }

	// Which one. What's on the displays has to be drawn again after this. Without the memory for it there's no effect.
	void use(Kind kind);
	Kind inUse() const { return kind; }

	// What's drawn on a display: a picture of W x H pixels in the byte order of the displays, or nothing but black (NULL)
	void drawn(uint8_t display, const uint16_t *pixels);

	// Something that isn't a clock face was, so leave it alone
	void leave(uint8_t display) { ready[display] = false; }

	// Moves everything on by this long, which should be about a frame, and draws a display down to bottom
	void step(uint32_t ms);
	void draw(uint8_t display, int16_t bottom, uint8_t brightness, Push push, void *context);

private:
	static const uint8_t CELL = 8, ACROSS = (W + CELL - 1) / CELL, DOWN = H / CELL;
	static const uint8_t MOST = 40;		// On each display
	static const uint8_t LONGEST = 48;	// Part of a row to draw at once
	static const uint8_t SPLASH = 8;	// Frames

	struct Background {
		volatile uint32_t is[H][(W + 31) / 32];				// A bit for each pixel
		volatile uint32_t colors[DOWN][(ACROSS + 1) / 2];	// Two to each, 0xRRRRRGGGGGGBBBBB

		uint16_t color(uint8_t i, uint8_t j) const { return colors[j][i >> 1] >> ((i & 1) * 16); }
	};
	struct Thing {
		int16_t x, y;			// In 1/16 of a pixel
		int16_t speed;			// Down, the same each frame
		uint8_t size;			// How near it is: which of flakes[], drops[] or stars[]
		uint8_t phase;			// Of its sway, its splash, its twinkling
		uint8_t shape, turn;	// Which crystal, or colour. A turn of 256 is 60 degrees, then a crystal is the same again.
		int8_t spin;
		uint8_t shown;			// How bright a star was drawn, or which part of its splash a drop was
		int16_t left, top;		// Where it was drawn
		uint8_t w, h;			// 0 if it wasn't
	};

	// The splashes, worked out once: with rings or without, of each age, 0-255 for each pixel. And from where to where in a row.
	struct Splashes {
		uint8_t light[2][SPLASH][12][19];
		uint8_t from[2][SPLASH][12], to[2][SPLASH][12];
	};

	Kind kind = NONE;
	Splashes *splashes = nullptr;
	Background *background[DISPLAYS] = {};
	bool ready[DISPLAYS] = {};
	Thing things[DISPLAYS][MOST];
	uint32_t seed = 0x2545f491;

	uint32_t random(uint32_t below);
	uint8_t count() const;
	bool isBackground(uint8_t display, int16_t x, int16_t y) const;
	void fall(uint8_t display, Thing &drop, uint8_t part);
	void twinkle(Thing &star, uint8_t part);
	void across(const Thing &thing, int16_t y, int16_t &x0, int16_t &x1) const;
	void start(Thing &thing, bool anywhere);
	void area(const Thing &thing, int16_t &left, int16_t &top, uint8_t &w, uint8_t &h) const;
	uint8_t light(const Thing &star, int16_t x, int16_t y) const;	// Of 255, what a star adds there
	void lightRow(const Thing &thing, int16_t y, int16_t x0, int16_t x1, uint8_t *to) const;
	void learn(Background &to, const uint16_t *pixels);
	void row(uint8_t display, int16_t x0, int16_t x1, int16_t y, uint8_t brightness, Push push, void *context) const;
};

#endif
