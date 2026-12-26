# Hardware on the Info page

No settings.

The Info page says which clock and chip it is, and what's in the flash: a ring with a slice for each partition, the part in
use in full colour and what's free lighter, and a table with what each is for and how full it is.

- `GET /hardware` has it as JSON, see `src/HardwareInfo.h`. It's only worked out when it's asked for. Of a firmware
  partition only the headers are read, so that takes no time.
- **The model is the one the firmware was built for.** The hardware doesn't say what clock it's in.
- The small partitions (start-up code, settings, which firmware to start, crash report) share a slice. They're separate in the
  table.
- LittleFS says how much of the file system is in use; NVS how many of its entries are. Of the partition with the crash report
  it's the size of the report.
- The slices' colours are the first four of a set that can be told apart when colour blind, each for light and dark.
