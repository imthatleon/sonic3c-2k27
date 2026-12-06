"""Verify the exact base ROM and apply IPS patches without modifying the input."""
import argparse
import hashlib
from pathlib import Path

BASE_SHA256 = "4e61f34b203a71586f24ad0628f4f668849e30a57e38e7d5288818511c93d42b"
BASE_SIZE = 3932160

def verify(data):
    if len(data) != BASE_SIZE or hashlib.sha256(data).hexdigest() != BASE_SHA256:
        raise ValueError("Wrong base ROM: expected Sonic 3 Complete v130810")

def apply_ips(base, patch):
    if not patch.startswith(b"PATCH"):
        raise ValueError("Invalid IPS header")
    output = bytearray(base)
    pos = 5
    while True:
        if pos + 3 > len(patch):
            raise ValueError("Missing IPS EOF")
        if patch[pos:pos+3] == b"EOF":
            pos += 3
            if pos != len(patch):
                raise ValueError("Unsupported IPS truncation or trailing data")
            return bytes(output)
        offset = int.from_bytes(patch[pos:pos+3], "big")
        pos += 3
        if pos + 2 > len(patch):
            raise ValueError("Truncated IPS record")
        size = int.from_bytes(patch[pos:pos+2], "big")
        pos += 2
        if size:
            if pos + size > len(patch):
                raise ValueError("Truncated IPS payload")
            data = patch[pos:pos+size]
            pos += size
        else:
            if pos + 3 > len(patch):
                raise ValueError("Truncated IPS RLE record")
            count = int.from_bytes(patch[pos:pos+2], "big")
            if not count:
                raise ValueError("Empty RLE")
            data = patch[pos+2:pos+3] * count
            pos += 3
        if offset + len(data) > len(output):
            raise ValueError("IPS record exceeds base ROM")
        output[offset:offset+len(data)] = data

def fix_checksum(data):
    if len(data) < 512 or len(data) % 2:
        raise ValueError("Expected a word-aligned Genesis ROM")
    result = bytearray(data)
    checksum = sum((data[i] << 8) | data[i+1] for i in range(512, len(data), 2)) & 65535
    result[0x18e:0x190] = checksum.to_bytes(2, "big")
    return bytes(result)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("base", type=Path)
    parser.add_argument("--patch", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    base = args.base.read_bytes()
    verify(base)
    if args.patch:
        if not args.output or args.output.resolve() == args.base.resolve():
            parser.error("Specify a separate output path")
        result = fix_checksum(apply_ips(base, args.patch.read_bytes()))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as f:
            f.write(result)
        print("Patched SHA-256:", hashlib.sha256(result).hexdigest())
    else:
        print("Base ROM verified")

if __name__ == "__main__":
    main()
