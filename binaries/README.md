# What's on my clock

Made for one clock: my **IPSTube H401 with 8 MB of flash**. Built from this repository on 2026-12-25, build `ipstube_dim_psram`.

**On any other clock it's at your own risk.** I take no responsibility if it goes wrong. [Read this first](../README.md#can-i-put-it-on-my-clock); [what I did with them](../docs/building.md) are notes, not instructions.

| File | Goes to | |
|---|---|---|
| `firmware.bin` | 0x10000 | The firmware. **All you need for an update**, over Wi-Fi |
| `app.html.gz` | over Wi-Fi | The frame of the web pages, with the menu |
| `live.wasm.gz` | over Wi-Fi | The live faces' code for the web page, which shows them moving |
| `art.bin` | over Wi-Fi | The digits of the flip clock and the balloons, and the snow crystals |
| `strokes.bin` | over Wi-Fi | The live faces' own digits. Without it they all have the same ones |
| `fair.bin.gz` | over Wi-Fi | The drawings of the fair. Without it that live face stands still |
| `films.bin.gz` | over Wi-Fi | The drawings of the films. Without it that live face stands still |
| `diorama.bin.gz` | over Wi-Fi | The same for the diorama |
| `tubes.bin.gz` | over Wi-Fi | The drawings of the nixie tubes. Without it those two live faces stand still |
| `bootloader.bin` | 0x1000 | Only the first time |
| `partitions.bin` | 0x8000 | Only the first time |
| `boot_app0.bin` | 0xe000 | Only the first time |
| `littlefs.bin` | 0x310000 | Only the first time: the pages, 20 clock faces, three sets of weather icons and ten slides. **It replaces all faces on the clock** |

`LICENSE-CODE.md` and `LICENSE-EleksTubeIPS.txt` are the licences. `SHA256SUMS` has the checksums: `sha256sum -c SHA256SUMS`.

These are the files that get used here, not a tested release.
