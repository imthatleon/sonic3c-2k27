"""Generate an v0.2.0-rc.1 IPS from the exact supplied base."""
import hashlib
import struct
import sys
from pathlib import Path

BASE_SHA = "4e61f34b203a71586f24ad0628f4f668849e30a57e38e7d5288818511c93d42b"
FLIGHT = 0x393680
MUSIC = 0x393700
SPECIAL = 0x393740

def be(n, size=4):
    return n.to_bytes(size, "big")

def jmp(address):
    return bytes.fromhex("4ef9") + be(address)

def jsr(address):
    return bytes.fromhex("4eb9") + be(address)

class Code:
    def __init__(self):
        self.data = bytearray()
        self.labels = {}
        self.branches = []
    def emit(self, hexstr):
        self.data.extend(bytes.fromhex(hexstr))
    def label(self, name):
        self.labels[name] = len(self.data)
    def branch(self, op, name):
        self.branches.append((len(self.data), op, name))
        self.data.extend(b"\0\0")
    def finish(self):
        for i, op, name in self.branches:
            d = self.labels[name] - i - 2
            assert -128 <= d <= 127 and d
            self.data[i:i+2] = bytes((op, d & 255))
        return bytes(self.data)

def build(base):
    if hashlib.sha256(base).hexdigest() != BASE_SHA:
        raise ValueError("Unexpected base ROM")
    out = bytearray(base)
    records = []
    def replace(address, expected, new):
        if len(expected) != len(new) or base[address:address+len(expected)] != expected:
            raise ValueError(f"Unexpected bytes at {address:06x}")
        out[address:address+len(new)] = new
        records.append((address, new))
    def cave(address, new):
        replace(address, bytes(len(new)), new)
    # Player 1 only. Logical held Down ($F602), freshly pressed A/B/C ($F603).
    c = Code()
    c.emit("4a28002f")
    c.branch(0x67, "normal")
    c.emit("b0fcb000")
    c.branch(0x66, "flight")
    c.emit("08380001f602")
    c.branch(0x67, "flight")
    c.emit("2f001038f603020000704cdf0001")
    c.branch(0x67, "flight")
    c.emit("4228002f117c0002002042280040")
    c.label("normal")
    c.data.extend(jmp(0x14e28))
    c.label("flight")
    c.data.extend(jmp(0x14e52))
    cave(FLIGHT, c.finish())
    replace(0x14e22, bytes.fromhex("4a28002f662a"), jmp(FLIGHT))
    # Regular results path: only current zone/act $0601 changes cue.
    # $32 is the short standalone Sonic 3 game-clear cue; $26 is credits.
    c = Code()
    c.emit("70290c780601fe10")
    c.branch(0x66, "play")
    c.emit("7032")
    c.label("play")
    c.data.extend(jmp(0x140cc6))
    cave(MUSIC, c.finish())
    for address in (0x2ef4a, 0x1405be):
        replace(address, bytes.fromhex("70294ef900140cc6"), jmp(MUSIC)+bytes.fromhex("4e71"))
    # Existing special LBZ results branch skips its normal music dispatch.
    # Keep its original timer write and return; preserve D0/A0 around music.
    code = bytes.fromhex("2f002f087032") + jsr(0x140cc6) + bytes.fromhex("205f201f317c0060002e4e75")
    cave(SPECIAL, code)
    replace(0x1405a4, bytes.fromhex("317c0060002e4e75"), jmp(SPECIAL)+bytes.fromhex("4e71"))
    checksum = sum(x[0] for x in struct.iter_unpack(">H", out[0x200:])) & 0xffff
    replace(0x18e, base[0x18e:0x190], be(checksum, 2))
    ips = b"PATCH" + b"".join(be(a,3)+be(len(d),2)+d for a,d in sorted(records)) + b"EOF"
    return bytes(out), ips

if __name__ == "__main__":
    base, dest = map(Path, sys.argv[1:3])
    dest.mkdir(parents=True, exist_ok=True)
    rom, patch = build(base.read_bytes())
    (dest/"candidate.bin").write_bytes(rom)
    (dest/"candidate.ips").write_bytes(patch)
    print("Candidate SHA-256:", hashlib.sha256(rom).hexdigest())
