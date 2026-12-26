#ifndef _LIVE_CLOCK_H
#define _LIVE_CLOCK_H

#include <stdint.h>
#include <stddef.h>
#ifdef ESP32
#include <esp_attr.h>
#define IN_RAM IRAM_ATTR	// Both cores run this most of the time. From flash they'd be in each other's way.
#else
#define IN_RAM
#endif

/*
 * Draws the clock's digits live, out of light: on each display particles run along the strokes of its digit
 * and light up what's around them. When a digit changes its particles go to the new one. What the light
 * looks like, how it moves and what else there is to see is the style: northern lights, fire, stars...
 *
 * The light is kept in a grid of 3 x 3 pixel cells for each display, that fades a little every frame.
 * It's shown smoothed, and only where it changed: a full picture for each display would be six 64.8 KB
 * pushes, about 80 ms, for every frame.
 *
 * Two kinds of style do something else. In the liquids, mercury, goo and ferro, the grid holds how much liquid there
 * is: the particles are blobs of it that melt together, and it's drawn with the light falling on its surface.
 * It drips into a pool whose waves go on from display to display. And flip draws the cards of a split-flap
 * clock, pixel by pixel, as they fall.
 *
 * And in code, console and supercomputer there's no digit drawn at all. The display is full of falling characters, or of a
 * control panel's lamps, that go on and off by chance. Where the digit is that chance is higher: look
 * through your eyelashes, or from afar, and there it is.
 *
 * Balloon has no grid either: each display is a balloon with the digit printed on it, worked out row by row,
 * and only the rows and pixels where it is or was are sent.
 *
 * Nixie keeps how far each spot is from the digit's wire, which says how much of its glow there is, and at the
 * corners of large tiles how brightly the wire burns and how much light of the whole digit falls there. The
 * latter lights the glass and metal of the tube, see LiveTube.h. That changes slowly, and a tile is only sent if
 * it did.
 *
 * What's from TERMINAL on is in LiveScenes.cpp, LiveMoreScenes.cpp, LiveNightScenes.cpp, LiveTimeScenes.cpp and LiveHauntedScenes.cpp: small scenes that paint every row anew. Only the stretches that
 * differ from last time are sent.
 *
 * No Arduino or display code in here, so the simulator runs this same file, see simulator/live.
 * Whole numbers only.
 */
class LiveClock {
public:
	enum Style { AURORA, FIRE, RAIN, LIGHTNING, SAND, LAVA, MERCURY, GOO, FLIP, CODE, SUPERCOMPUTER, BALLOON, NIXIE, NIXIE_BARE,
		// These are in LiveScenes.cpp
		TERMINAL, SANDGLASS, SHOAL, BLACKHOLE, CAT, ZEN, PINART, BLOCKFALL, PAINT, SKYLINE, JELLY, UFO,
		// And these in LiveMoreScenes.cpp
		SNOWDRIFT, BIRDTRACKS, SNOWPLOUGH, FROSTWIPE, ICERINK, SNOWBALLS, BRUSHSTROKE, MOBILE,
		STRINGART, STAINEDSUN, SWISS, MARBLES, EMBROIDERY, ANTS, LAUNDRY, TOASTER, PAINTER,
		// And these in LiveNightScenes.cpp
		SPARKS, PLASMA, ECLIPSE, FAIRYLIGHTS, FILAMENT, RIPPLES, SCOPE, LANTERNS, HAUNT,
		RIDGES, NEONRAIN, SNOWGLOBE, STARS,
		// And these in LiveTimeScenes.cpp
		STILLWATER, WATERWORM, OVERGROWN,
		// And these in LiveHauntedScenes.cpp
		SAHARA, BONES, EYES, COBWEB, GRAVES, SLIME, FOURIER, FOAM,
		// And these in LiveCuteScenes.cpp
		KAWAII, MOLE, KITTEN, DUCKLINGS,
		// And this in LiveBeachScenes.cpp
		PEBBLES,
		// And these in LiveOddScenes.cpp
		TOILET, AIRDOTS, SQUIGGLE,
		// And this in LiveCityScene.cpp
		MEGACITY,
		// And this in LiveFairScene.cpp
		FAIR,
		// And this in LiveBeeScene.cpp
		HONEYBEES,
		// And this in LiveMeshScene.cpp
		DELAUNAY,
		// And this in LiveFilmScene.cpp
		FILMS,
		// And these in LiveFluidScenes.cpp
		FERRO, INKDROP,
		// And this in LiveDioramaScene.cpp
		DIORAMA,
		STYLES };

	// The style with this name, as in a face's live.txt. STYLES if there's none.
	static Style styleOf(const char *name);
	static const char* nameOf(uint8_t style);

	// What setClarity() changes in a style, for the web page to show: "Readability", "Fish"...
	static const char* sliderOf(uint8_t style);

	// Every style is a clock face that's always there, without a file: its name with _live after it. STYLES
	// if this isn't the name of one.
	static Style ofFace(const char *face);

	static const uint8_t DISPLAYS = 6;
	static const int16_t WIDTH = 135, HEIGHT = 240;
	static const uint8_t FRAME_MS = 40;
	// The displays aren't next to each other: what goes from one to the next can't be seen for almost as long as one is wide.
	// So what moves past them has its place in a world where they're this far apart.
	static const int16_t GAP = 115, PITCH = WIDTH + GAP, WORLD = DISPLAYS * PITCH - GAP;

	// For the light of all displays: what it is, what the displays show of it, and where the digits are
	static const int16_t CELL = 3, COLUMNS = WIDTH / CELL, ROWS = HEIGHT / CELL;
	static const size_t BUFFER_SIZE = 3 * DISPLAYS * COLUMNS * ROWS;

	// Draws w x h pixels at x, y on the display being rendered. They're ready to send: high byte first.
	typedef void (*Push)(void *context, int16_t x, int16_t y, int16_t w, int16_t h, const uint16_t *pixels);

	void begin(Style style, uint8_t *buffer, uint32_t seed);

	// The drawings for the nixie faces. They have to be here before one of those is drawn, if they're packed: see LiveTubePacked.h.
	static const uint8_t *tubeDrawing, *innardsDrawing;
	static bool needsTubes(Style style) { return style == NIXIE || style == NIXIE_BARE; }

	// The points along the strokes of a glyph, in pixels. Nothing for a space.
	static const uint8_t POINTS = 96;
	static const uint8_t (*pointsOf(char glyph))[2];

	// The digits of the flip clock and the balloons, from /art.bin, see Art.h. Without them the cards and balloons are empty.
	static const uint8_t *cards;
	static bool needsCards(Style style) { return style == FLIP || style == BALLOON; }
	// What /fair.bin.gz has, unpacked: all drawings of the fair, see LiveFairArt.h. It has to be here from begin() on.
	static const uint8_t *fair;
	// And what /films.bin.gz has, see LiveFilmsArt.h
	static const uint8_t *films;
	// And /diorama.bin.gz, see LiveDioramaArt.h
	static const uint8_t *diorama;

	// Many styles have strokes of their own, after a font: which set of /strokes.bin, made by tools/facekit/live-strokes.py. 255 for
	// those of LiveGlyphs.h, that every style has if there's no set here. It has to be here from begin() on.
	static uint8_t strokesFor(Style style);
	static const uint8_t *strokes;
	static const size_t GLYPHS = 13, STROKES_SIZE = GLYPHS * POINTS * 3;
	// How far the stroke goes to each side at each of its points, in 1/4 pixel. NULL if it's the same everywhere, USUAL.
	static const uint8_t* widthsOf(char glyph);
	static void beside(char glyph, uint8_t point, uint32_t chance, int32_t room, int32_t &dx, int32_t &dy);
	static const uint8_t USUAL = 40;

	// A sine, near enough: 256 is a full turn, and it's -256 to 256
	static int16_t wave(uint8_t angle) {
		int16_t a = angle & 127;
		int16_t v = (a * (128 - a)) >> 4;
		return angle & 128 ? -v : v;
	}

	// Shows hours up to 24, whatever the clock is set to
	static bool isFor24Hours(Style style) { return style == TERMINAL; }

	// How fast everything moves, 25 to 200 percent. A digit takes no longer to change when that's slow.
	static const uint8_t SLOWEST = 25, FASTEST = 200;
	void setSpeed(uint8_t percent) { speed = percent < SLOWEST ? SLOWEST : percent > FASTEST ? FASTEST : percent; }

	// The style's own slider, 0 to 100, where 0 is as it was made: see sliderOf(). In the light, the liquids and the
	// tiles it's how much easier the digits are to read: they're filled in, and what's around them is dimmed. A scene has
	// more of whatever makes it lively: fish, wind, sparks...
	void setClarity(uint8_t percent) { clarity = percent > 100 ? 100 : percent; }

	// Something else used the buffer: the light starts from dark, but the particles are where they were
	void bufferLost();

	// What a display shows, by its number from the left: '0' to '9', ':', 'a' for AM, 'p' for PM, ' ', or
	// NONE for a display that something else draws on
	static const char NONE = 0;
	void setGlyph(uint8_t display, char glyph);
	char glyphOf(uint8_t display) const { return glyphs[display]; }

	// Draw all of a display again at the next render()
	void redraw(uint8_t display) { stale[display] = true; }

	// The colours from dark to bright, as RGB565. Change them between these two if need be.
	// Scenes know theirs by 8 bits. Only the films have more, 128 each, and the diorama twice that.
	static const uint16_t COLORS = 12 * 128;
	uint16_t* resetColors();
	void useColors();

	static const uint8_t EVERY = (1 << DISPLAYS) - 1;

	// Moves everything on by some frames. What only concerns one display is put off until that's rendered.
	void step(uint8_t frames = 1);

	// Shows what changed on a display, above bottom. Two displays can be rendered at the same time, by two
	// workers, 0 and 1. Not while step() or anything else is called.
	static const uint8_t WORKERS = 2;
	void render(uint8_t display, int16_t bottom, Push push, void *context, uint8_t worker = 0);

private:
	static const uint8_t PARTICLES = 170;	// On each display
	static const uint8_t MOTES = 60;		// Things that move behind the digits, past all displays
	static const uint8_t UNIT = 32;			// Positions are in 1/32 pixel
	static const uint8_t MORPH_FRAMES = 14;
	static const uint8_t FLIP_FRAMES = 11;

	struct Particle {
		int16_t x, y;
		int16_t vx, vy;
		uint16_t at;		// How far along the strokes it is
		uint8_t phase;
		uint8_t pace;
	};
	struct Mote {
		int16_t x;			// From the left of the first display
		int16_t y;
		uint8_t phase, speed;
		int16_t to;			// Where a drop that rises ends
	};

	Style style = AURORA;
	Particle particles[DISPLAYS][PARTICLES];
	Mote motes[MOTES];
	char glyphs[DISPLAYS] = {};
	char shapes[DISPLAYS] = {};	// Where the particles are: a colon that blinks stays one, but dims
	uint8_t morph[DISPLAYS] = {};
	bool stale[DISPLAYS] = {};
	uint8_t *light = nullptr;	// [display][row][column]
	uint8_t *shown = nullptr;	// The same, as it was last drawn
	uint16_t colors[COLORS];
	uint16_t frame = 0;
	int16_t surface[DISPLAYS * COLUMNS] = {};	// Of the pool: how far above its level, and how fast it rises
	int16_t rising[DISPLAYS * COLUMNS] = {};
	char flipFrom[DISPLAYS] = {};	// The card that falls, over the one of glyphs[]
	uint8_t flip[DISPLAYS] = {};	// How far it is: 0 when it starts, FLIP_FRAMES when it's down
	uint8_t flipDrawn[DISPLAYS] = {};
	bool masked[DISPLAYS] = {};		// The buffer has which tiles are in the digit
	uint32_t seed = 1;
	uint8_t speed = 100, clarity = 0;
	uint8_t due = 0;				// Of the next step, in percent
	uint8_t eased[DISPLAYS] = {};	// How much of the last step a display shows, and how much it has to
	uint8_t ease[DISPLAYS] = {};
	bool late[DISPLAYS] = {};		// More than one step was: there's too much to do
	uint8_t pending[DISPLAYS] = {};	// How many steps still have to be done for a display

	// The slider of a scene, as 0 to most
	int32_t more(int32_t most) const { return clarity * most / 100; }
	// How many frames a scene has for a change that needn't be quick: up to most, and done before the next one
	uint8_t takes(uint8_t display, uint8_t most) const {
		return lives[display] < 25 ? 22 : lives[display] - 3 > most ? most : lives[display] - 3;
	}

	uint8_t* lightOf(uint8_t display) { return light + (size_t)display * COLUMNS * ROWS; }
	uint8_t* nearOf(uint8_t display) { return light + (size_t)(2 * DISPLAYS + display) * COLUMNS * ROWS; }
	void catchUp(uint8_t display);
	void advance(uint8_t displays, bool everything);
	void findNear(uint8_t display);
	uint8_t clearer(uint8_t display, uint8_t v, uint8_t near, bool pool) const;
	uint32_t random(uint32_t below);
	uint8_t curtain(int32_t x) const;

	// Weight is how many steps' light it is, in 1/16
	void add(uint8_t *grid, int16_t x, int16_t y, uint8_t amount, uint8_t weight = 16);
	void addAround(uint8_t *grid, int16_t x, int16_t y, uint8_t amount, uint8_t weight = 16);
	void addPast(int16_t x, int16_t y, uint8_t amount);

	__attribute__((noinline)) void renderGrid(uint8_t display, int16_t bottom, Push push, void *context);
	void fade(uint8_t display);
	void burn(uint8_t display);
	void drawSky(uint8_t display, uint8_t weight);
	void drawBolts(uint8_t display);
	void drawDune(uint8_t display);
	void drawBubbles(uint8_t display);
	void moveParticles(uint8_t display, bool paint, uint8_t weight = 16);
	bool isLiquid() const { return style == MERCURY || style == GOO; }
	bool standsClear() const { return style == GOO; }	// Of the pool, that's as dark as the digit
	void moveSurface();
	void drawPool(uint8_t display);
	void addBlob(uint8_t *grid, int16_t x, int16_t y, uint8_t much = 13);
	void moveDrops(uint8_t displays, bool move);
	void flipRow(uint8_t display, int16_t y, uint16_t *pixels);
	void renderFlip(uint8_t display, int16_t bottom, Push push, void *context);

	// The displays of small tiles. In the light of a display: how bright each is, whether it's in the digit
	// and which character it has.
	struct Tiles {
		uint8_t width, height, columns, rows, left;
		uint8_t shift;		// Of every other row, to the right

		int16_t x(uint8_t column, uint8_t row) const { return left + column * width + (row & 1 ? shift : 0); }
	};
	static const Tiles codeTiles, blinkerTiles;
	static const uint16_t MOST_TILES = COLUMNS * ROWS / 3;
	bool isTiled() const { return style == CODE || style == SUPERCOMPUTER; }
	const Tiles& tilesOf() const { return style == CODE ? codeTiles : blinkerTiles; }
	void maskTiles(uint8_t display);
	void stepCode(uint8_t display);
	void stepBlinkers(uint8_t display);
	void drawBlinker(uint8_t state, uint16_t *pixels);
	void drawCharacter(uint8_t state, uint16_t *pixels);
	void renderTiles(uint8_t display, int16_t bottom, Push push, void *context);

	// A balloon, in 1/8 pixel: where its middle is, and how far each row leans for every 256 rows down
	struct Balloon {
		int16_t x, y, lean;
	};
	static const uint8_t POP_FRAMES = 17, POP_ENDS = 7, POP_ENTERS = 3;		// The next one comes while the shreds fall
	uint8_t hues[DISPLAYS] = {};	// Its colour, that of the one before, and from where it came
	uint8_t hueFrom[DISPLAYS] = {};
	uint8_t cameFrom[DISPLAYS] = {};
	void setBalloonColors();
	Balloon balloonOf(uint8_t display, bool popped) const;
	void balloonRow(uint8_t display, int16_t y, uint16_t *pixels, uint8_t &from, uint8_t &to);
	void renderBalloon(uint8_t display, int16_t bottom, Push push, void *context);
	// Two of the colours, that are high byte first
	static uint16_t blend(uint16_t a, uint16_t b, uint8_t eighths) {
		a = a >> 8 | a << 8;
		b = b >> 8 | b << 8;
		uint32_t x = (a | (uint32_t)a << 16) & 0x07e0f81f, y = (b | (uint32_t)b << 16) & 0x07e0f81f;
		uint32_t m = ((x * (8 - eighths) + y * eighths) >> 3) & 0x07e0f81f;
		uint16_t v = m | m >> 16;
		return v >> 8 | v << 8;
	}
	void fillRun(uint16_t *pixels, int16_t from, int16_t to, uint16_t color, uint8_t &first, uint8_t &last) const;

	// The nixie tubes: cells of 2 x 2 pixels, tiles of 15 x 16
	static const int16_t WIRE_COLUMNS = 68, WIRE_ROWS = 120, WIRE_CELLS = WIRE_COLUMNS * WIRE_ROWS;
	static const uint8_t TILE_WIDE = 15, TILE_HIGH = 16, CORNERS = 10 * 16;
	static const uint8_t NIXIE_OUT = 4, NIXIE_FRAMES = 14;	// The old digit fades, then the new one comes on
	uint8_t burns[DISPLAYS] = {};		// How brightly a digit is on
	uint8_t glow[256] = {};			// By how far from the wire, in 1/4 pixel
	uint8_t reach[232] = {};		// How much light gets how far
	int16_t bent[WIDTH] = {};		// What's seen by reflection in the sides of the glass
	uint8_t* wireOf(uint8_t display) { return light + (size_t)display * WIRE_CELLS; }
	uint8_t* unlitOf(uint8_t display) { return light + (size_t)DISPLAYS * WIRE_CELLS + (size_t)display * WIRE_CELLS / 4; }
	uint8_t* cornersOf(uint8_t display) { return light + (size_t)DISPLAYS * WIRE_CELLS * 5 / 4 + (size_t)display * CORNERS; }
	uint8_t* fallsOf(uint8_t display) { return cornersOf(DISPLAYS) + (size_t)display * CORNERS; }
	bool isNixie() const { return style == NIXIE || style == NIXIE_BARE; }
	int16_t wireX(uint8_t x) const;		// Of a point of a digit, in 1/4 pixel: without the glass there's room for more
	int16_t wireY(uint8_t y) const;
	void beginNixie();
	void setNixieColors();
	uint8_t falling(uint8_t display, uint8_t column, uint8_t row) const;
	void bendWire(uint8_t display, char glyph, uint8_t from = 0, uint8_t to = WIRE_COLUMNS);	// Only these columns
	uint8_t burning(uint8_t display, uint8_t column, uint8_t row) const;
	void renderNixie(uint8_t display, int16_t bottom, Push push, void *context);

	// The scenes
public:
	struct Canvas;
private:
	uint8_t ages[DISPLAYS] = {};	// Frames since the digit changed, up to 255
	uint16_t since[DISPLAYS] = {};	// And how many there were between the last changes
	uint16_t lives[DISPLAYS] = {};
	uint32_t lookIs[DISPLAYS] = {};	// What a scene looks like while nothing moves, and a number for it: see Canvas::look()
	uint8_t looksLike[DISPLAYS] = {};
	uint32_t rowsChanged[DISPLAYS] = {};	// Of a scene of things in rows, a bit for each row
	static const uint8_t THINGS = 24;
	uint8_t things[DISPLAYS][THINGS] = {};	// How a scene last drew each of its things, if it keeps that
	bool isScene() const { return style >= TERMINAL; }
	// The memory of the particles, which scenes don't have. What a scene keeps in it is for all displays; what
	// it only needs while it draws is in the worker's own part, see Canvas.
	void* scratch() { return particles; }
	static const size_t SCRATCH = DISPLAYS * PARTICLES / WORKERS * sizeof(Particle);
	void setSceneColors();
	void beginScene();
	void changeScene(uint8_t display);
	void stepScene(uint8_t displays, bool everything);
	void renderScene(uint8_t display, int16_t bottom, Push push, void *context, uint8_t worker);
	void stepTerminal();
	void mapHole();
	void stepShoal(uint8_t display);
	void stepPins(uint8_t display);
	void stepSkyline(uint8_t display);
	void drawTerminal(Canvas &canvas);
	void drawSandglass(Canvas &canvas);
	void drawShoal(Canvas &canvas);
	void drawBlackhole(Canvas &canvas);
	void drawCat(Canvas &canvas);
	void drawZen(Canvas &canvas);
	void drawPins(Canvas &canvas);
	void drawBlocks(Canvas &canvas);
	void drawPaint(Canvas &canvas);
	void drawSkyline(Canvas &canvas);
	void drawJelly(Canvas &canvas);
	void drawUfo(Canvas &canvas);
	void setMoreColors();
	void drawMore(Canvas &canvas);
	int32_t gleamAt(uint8_t display) const;
	void drawSnowdrift(Canvas &canvas);
	void drawBirdtracks(Canvas &canvas);
	void drawSnowplough(Canvas &canvas);
	void drawFrostwipe(Canvas &canvas);
	void drawIcerink(Canvas &canvas);
	void drawSnowballs(Canvas &canvas);
	void setDioramaColors();
	bool isNight() const;
	void drawDiorama(Canvas &canvas);
	void setFluidColors();
	void drawFerro(Canvas &canvas);
	void drawInkdrop(Canvas &canvas);
	void drawBrushstroke(Canvas &canvas);
	void drawMobile(Canvas &canvas);
	void drawStringart(Canvas &canvas);
	void drawStainedsun(Canvas &canvas);
	void drawSwiss(Canvas &canvas);
	void drawMarbles(Canvas &canvas);
	void drawEmbroidery(Canvas &canvas);
	void drawAnts(Canvas &canvas);
	void drawLaundry(Canvas &canvas);
	void drawToaster(Canvas &canvas);
	void drawPainter(Canvas &canvas);
	void setNightColors();
	void drawNight(Canvas &canvas);
	void drawSparks(Canvas &canvas);
	void drawPlasma(Canvas &canvas);
	void drawEclipse(Canvas &canvas);
	void drawFairylights(Canvas &canvas);
	void drawFilament(Canvas &canvas);
	void drawRipples(Canvas &canvas);
	void drawScope(Canvas &canvas);
	void drawLanterns(Canvas &canvas);
	void drawHaunt(Canvas &canvas);
	void drawRidges(Canvas &canvas);
	void drawNeonrain(Canvas &canvas);
	void drawSnowglobe(Canvas &canvas);
	void drawStars(Canvas &canvas);
	int32_t lifeOf(uint8_t display, int32_t *of = nullptr) const;	// How far a digit is, 0 to 255, and of how many seconds
	uint8_t nextToChange() const;
	void setTimeColors();
	void beginTime();
	void changeTime(uint8_t display);
	void stepTime();
	void moveWorm();
	void swim();
	void drop(int16_t x, int16_t y, uint8_t much);
	void drawTime(Canvas &canvas);
	void drawStillwater(Canvas &canvas);
	void drawWaterworm(Canvas &canvas);
	void drawOvergrown(Canvas &canvas);
	void setHauntedColors();
	void writeWire(uint8_t display, char glyph, uint8_t from, uint8_t to);
	uint8_t written(uint8_t display, uint8_t from, uint8_t quick, uint8_t slow) const;
	void drawHaunted(Canvas &canvas);
	void drawSahara(Canvas &canvas);
	void drawBones(Canvas &canvas);
	void drawEyes(Canvas &canvas);
	void drawCobweb(Canvas &canvas);
	void drawGraves(Canvas &canvas);
	void stepSlime(uint8_t display);
	void drawSlime(Canvas &canvas);
	void drawFourier(Canvas &canvas);
	void stepFoam(uint8_t display);
	void drawFoam(Canvas &canvas);
	void setBeeColors();
	void drawHoneybees(Canvas &canvas);
	void setMeshColors();
	void drawDelaunay(Canvas &canvas);
	void setFilmColors();
	void drawFilms(Canvas &canvas);
	void setFairColors();
	void drawFair(Canvas &canvas);
	void setCityColors();
	void drawMegacity(Canvas &canvas);
	void setOddColors();
	void drawToilet(Canvas &canvas);
	void drawAirdots(Canvas &canvas);
	void drawSquiggle(Canvas &canvas);
	void setBeachColors();
	void sortPebbles(uint8_t display);
	void drawPebbles(Canvas &canvas);
	void setCuteColors();
	void drawKawaii(Canvas &canvas);
	void drawMole(Canvas &canvas);
	void drawKitten(Canvas &canvas);
	void drawDucklings(Canvas &canvas);
	void newMote(Mote &mote, bool anywhere);
	void moveMotes();
};

#endif
