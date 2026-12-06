import unittest
from tools.romtool import apply_ips, fix_checksum, verify

class RomToolTests(unittest.TestCase):
    def test_ips_literal(self):
        self.assertEqual(apply_ips(b"abcd", b"PATCH\x00\x00\x01\x00\x02XYEOF"), b"aXYd")
    def test_ips_rle(self):
        self.assertEqual(apply_ips(b"abcd", b"PATCH\x00\x00\x01\x00\x00\x00\x02ZEOF"), b"aZZd")
    def test_invalid(self):
        for patch in [b"", b"PATCH", b"PATCHEOFx", b"PATCH\x00\x00\x04\x00\x01XEOF"]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                apply_ips(b"abcd", patch)
    def test_checksum(self):
        rom = bytes(512) + bytes.fromhex("1234abcd")
        self.assertEqual(fix_checksum(rom)[0x18e:0x190], bytes.fromhex("be01"))
    def test_wrong_base(self):
        with self.assertRaises(ValueError):
            verify(b"abcd")

if __name__ == "__main__":
    unittest.main()
