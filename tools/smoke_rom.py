"""Create an original, minimal 68000 ROM for emulator CI, no game data."""
from pathlib import Path
import struct
import sys
from romtool import fix_checksum

rom = bytearray(0x10000)
struct.pack_into(">II", rom, 0, 0x00ffff00, 0x00000200)
for pos in range(8, 0x100, 4):
    struct.pack_into(">I", rom, pos, 0x200)
rom[0x100:0x110] = b"SEGA MEGA DRIVE "
rom[0x120:0x150] = b"2K27 CI SMOKE TEST".ljust(48)
rom[0x150:0x180] = b"2K27 CI SMOKE TEST".ljust(48)
rom[0x190:0x1a0] = b"J".ljust(16)
struct.pack_into(">IIII", rom, 0x1a0, 0, len(rom)-1, 0xff0000, 0xffffff)
rom[0x1f0:0x200] = b"U".ljust(16)
# MOVE.W #$2700,SR; BRA.S to itself.
rom[0x200:0x206] = bytes.fromhex("46fc270060fe")
path = Path(sys.argv[1])
path.parent.mkdir(parents=True, exist_ok=True)
path.write_bytes(fix_checksum(rom))
