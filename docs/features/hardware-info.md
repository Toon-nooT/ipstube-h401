# Hardware on the Info page

The Info page says which clock and chip it is, and what's in the flash: a ring with a slice for each partition, with the part in use in full colour and what's free lighter, and a table with what each is for and how full it is.

<img src="../pictures/hardware-page.png" width="420" alt="The hardware on the Info page">

- **`GET /hardware` has it as JSON**, see `firmware/src/HardwareInfo.*`. It's only worked out when it's asked for. Of a firmware partition only the headers are read, so that takes no time.
- **The model is the one the firmware was built for.** Nothing in the hardware says what clock it's in.
- **How full a partition is**: LittleFS says that of the file system, NVS how many of its entries are in use, and of the one for crash reports it's the size of the report.
- The small partitions (start-up code, settings, which firmware to start, crash report) share a slice, and are separate in the table.
- The colours can be told apart when colour blind, and there are other ones for a dark page.

It has no settings, and works on any ESP32.
