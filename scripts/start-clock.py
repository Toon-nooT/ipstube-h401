"""Starts a clock that's stuck in download mode (dark displays), without unplugging it: py start-clock.py [COM6]

An ESP32 reads its GPIO0 pin when the power comes on: low, as with the button held, means download mode. A normal
restart doesn't read the pin again, but one by the RTC watchdog does. So this sets that watchdog off, over USB. It
only writes to registers, not to the flash. Needs pyserial; PlatformIO's own Python has it.
"""
import struct, sys, time
import serial

p = serial.Serial(); p.port = sys.argv[1] if len(sys.argv) > 1 else 'COM6'; p.baudrate = 115200; p.timeout = .3; p.dtr = p.rts = False; p.open()


def command(op, data):
    """Sends a command to the ESP32's boot loader. Returns the value it answers, None if it doesn't"""
    b = struct.pack('<BBHI', 0, op, len(data), 0) + data
    p.reset_input_buffer(); p.write(b'\xc0' + b.replace(b'\xdb', b'\xdb\xdd').replace(b'\xc0', b'\xdb\xdc') + b'\xc0')
    end, got = time.time() + 1, b''
    while time.time() < end:
        got += p.read(64)
        for f in got.split(b'\xc0'):
            f = f.replace(b'\xdb\xdc', b'\xc0').replace(b'\xdb\xdd', b'\xdb')
            if len(f) >= 8 and f[:2] == bytes((1, op)): return struct.unpack('<I', f[4:8])[0]


def read(a): return command(0x0a, struct.pack('<I', a))
def write(a, v): return command(0x09, struct.pack('<IIII', a, v, 0xffffffff, 0))


if not any(command(8, b'\x07\x07\x12\x20' + b'\x55' * 32) is not None for _ in range(8)): sys.exit("No answer: it isn't in download mode, or it's on another port")
time.sleep(.3)
if not (read(0x3FF4403C) or 0) & 1: sys.exit('GPIO0 is low: let go of the button first')
write(0x3FF480A4, 0x50D83AA1)                                       # RTC_CNTL_WDTWPROTECT: unlock
write(0x3FF48090, 30000)                                            # WDTCONFIG1: 0.2 s
write(0x3FF4808C, 1 << 31 | 4 << 28 | 7 << 14 | 7 << 11)            # WDTCONFIG0: on, and reset everything
p.timeout = .1; got = b''; end = time.time() + 3
while time.time() < end: got += p.read(256)
for line in got.decode('latin1').splitlines():
    if 'rst:' in line or 'boot:' in line: print(line.strip()[:100])
print('Still in download mode' if b'waiting for download' in got else 'Started')
