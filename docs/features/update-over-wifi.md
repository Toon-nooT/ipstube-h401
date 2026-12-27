# Update over Wi-Fi

New firmware from the Info page or with one command, without a cable. An H401 can only be put into download mode by hand: an ESP32 has no switch for that in software (an S2, S3 or C3 has), and its USB chip isn't wired to the pin that decides it. So
this saves unplugging it and holding the button for every update.

## Use

Info page, **Update over Wi-Fi**: choose `firmware.bin`, Install. Or:

```sh
curl -H "X-Update: 1" -F "file=@firmware.bin" http://<clock>/update
curl http://<clock>/update        # What's running
```

Files with one of the names in [`binaries`](../../binaries/README.md), such as `app.html.gz`, go into the file system instead.

## How it's kept safe

- **There are two firmwares on the flash.** A new one goes where the running one isn't, so a lost connection does no harm.
- **It's on trial until it has been up and on Wi-Fi for a minute.** If it crashes or hangs before that, or can't get on Wi-Fi for five minutes, the clock goes back to the one before. Pulling the plug in that first minute does the same. The Info page says when the trial is over.
- **Firmware for other hardware is refused**: each build has its name in it (`OTA_UPDATE`). So is a damaged file.
- **A POST needs the header `X-Update`**, which a page of another site can't send. If the web pages have a login, it's needed too.

Sending takes about half a minute, and restarting 8 seconds. Settings and faces stay.

## The partitions

`firmware/partitions_8M_ota.csv`, used by `ipstube_dim_ota` and `ipstube_dim_psram`:

| | The original's, 8 MB | This one |
|---|---|---|
| Firmware | 1 x 1,472 KB | 2 x 1,536 KB |
| File system | 6,592 KB from 0x180000 | 4,992 KB from 0x310000 |

Settings and Wi-Fi are in `nvs`, which is in the same place. A clock with 4 MB has no room for this.

**The first time takes a cable**, for all five parts: bootloader 0x1000, `partitions.bin` 0x8000, `boot_app0.bin` 0xe000, `firmware.bin` 0x10000 and `littlefs.bin` **0x310000**. That erases the faces on the clock: download them first, from `/ips/faces/<name>.tar.gz`.
`.merge_firmware.py` puts the file system at 0x180000, so don't use `merge_bin` with this table. After it, unplug the clock and plug it in again.

## Files

- `firmware/src/OTAUpdate.*`: receiving, checking and the trial
- `firmware/partitions_8M_ota.csv`
- `firmware/web/src/info.html`: the page

## Check it

1. Send the firmware that's on it once more: `partition` goes from app0 to app1, and faces and settings are the same.
2. After a minute `trial` is false.
3. Without the header, with firmware of another build, or with half a file: refused, and the clock goes on.
4. Restart it during the trial: the firmware from before is back, and `failed` is true.

What hasn't been tried on a clock: firmware that crashes by itself, and five minutes without Wi-Fi during a trial.

## In another firmware

Try the way back first, before you rely on it.
