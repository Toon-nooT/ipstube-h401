# The firmware

For the IPSTube H401. See [how it works](../docs/how-it-works.md), [how to build it](../docs/building.md) and
[what it takes to use a part of it](../docs/porting.md).

It's made from [EleksTubeIPS](https://github.com/judge2005/EleksTubeIPS) v2.2.1 by Paul Andrews and contributors, which is [MIT licensed](LICENSE-EleksTubeIPS.txt). Counted on 2026-12-25, without empty lines: of its 7,320 lines of C++ 98% are still here as they were, 72 files haven't changed at all, and 26% of the C++ here is from it. What was added here is [free for noncommercial use](../LICENSE-CODE.md). [`docs/user-guide.md`](docs/user-guide.md) is for the settings that came with it. None of the original's faces, icons and slides are in here any more.

| | |
|---|---|
| `src` | The C++. `main.cpp` ties it together, `TFTs` has the displays, `IPSClock` the time, `Live*` the live faces |
| `web/src` | The web pages. The build puts them in `data` |
| `data/ips` | The faces, weather icons and slides that a new clock starts with, all made for this project. They're in the part of the flash for files, not in the firmware |
| `patches` | Changes to libraries, applied by the build |
| `platformio.ini` | The builds |
