# Update over Wi-Fi

New firmware from the Info page or with one command, without USB and the button. The clock can't be put into
download mode by software: the ESP32 has no switch for it (the S2, S3 and C3 do), and this clock's USB chip
isn't wired to the pin that decides it.

## Use

Info page, **Update over Wi-Fi**: choose `firmware.bin`, Install. Or:

```sh
curl -H "X-Update: 1" -F "file=@firmware.bin" http://<clock>/update
curl http://<clock>/update        # What's running
```

A file called `app.html.gz` replaces the web UI's main page, which is in the file system and not in the firmware.

## How it's kept safe

- It goes into the app partition that isn't in use. The firmware that runs isn't touched, so a lost connection does
  no harm.
- Firmware for other hardware is refused: each build has its name in it (`OTA_UPDATE`). So is a damaged file.
- New firmware is on trial until it has been up and on Wi-Fi for a minute. If it crashes or hangs before that, or
  can't get on Wi-Fi for five minutes, the clock goes back to the one before. Pulling the plug in that first minute
  does the same. The Info page says all this, and when the trial is over.
- A POST needs the header `X-Update`, which a page of another site can't send. If the web login is on, it's needed too.

## The build

`ipstube_dim_ota`, with `partitions_8M_ota.csv`:

| | 8 MB as upstream has it | `_ota` |
|---|---|---|
| Firmware | 1 x 1,472 KB | 2 x 1,536 KB |
| File system | 6,592 KB from 0x180000 | 4,992 KB from 0x310000 |

Other builds don't change. `firmware.bin` of `ipstube_dim_ota` is the one to send. Settings and Wi-Fi are in `nvs`, which stays
where it was; the settings checksum doesn't change.

**The first time takes USB**, and all five parts: bootloader 0x1000, `partitions.bin` 0x8000, `boot_app0.bin` 0xe000,
`firmware.bin` 0x10000, `littlefs.bin` **0x310000**. That erases the uploaded faces: download them first, from
`/ips/faces/<name>.tar.gz`. `.merge_firmware.py` still has the file system at 0x180000, so don't use `merge_bin` for this build.
There's no room for this on a 4 MB clock.

## Tested on the clock

On an H401 with build dbde9c7: sending took 27 s and restarting 8 s; settings and faces were kept. Refused, with the clock
going on: no `X-Update` header, a file that isn't firmware, firmware without this build's name in it, a damaged file,
and an upload that broke off. Restarted during its trial, the clock went back to the firmware before it. Not tested: firmware that
really crashes, and no Wi-Fi for five minutes.

After the first flash over USB the clock didn't restart by itself: unplug it and plug it in again.

## To test

1. Send the firmware that's on it once more: `partition` changes from app0 to app1, and faces and settings are the same.
2. After a minute `trial` is false.
3. Send firmware of another build: refused. Send half a file: refused, and the clock goes on.
4. Firmware that crashes at the start: the clock comes back with the old one, and `failed` is true.
