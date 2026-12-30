"""Only synthetic byte strings belong in these tests."""
import subprocess
import sys
import unittest
from pathlib import Path

from emv.scripts.tlv import inspect_tlv
from iso8583.scripts.bitmap import decode, encode

ROOT = Path(__file__).resolve().parents[1]


class EmvTests(unittest.TestCase):
    def test_nested_offsets(self):
        self.assertEqual(inspect_tlv(b"77 0A 82020000 940408010100"), [
            "@0 77 len=10 end=12 Response Template Format 2",
            "  @2 82 len=2 end=6 AIP",
            "  @6 94 len=4 end=12 AFL",
        ])

    def test_parent_boundary_limits_child(self):
        with self.assertRaisesRegex(ValueError, "byte 6: value needs 4 bytes, 3 available"):
            inspect_tlv(b"770982020000940408010100")

    def test_opaque_and_duplicate(self):
        rows = inspect_tlv(b"5A04DEADBEEF5A00")
        self.assertEqual(len(rows), 2)
        self.assertIn("@6 5A len=0", rows[1])
        self.assertNotIn("DEADBEEF", str(rows))

    def test_long_lengths(self):
        for size, prefix in [(128, b"8180"), (256, b"820100")]:
            rows = inspect_tlv(b"DF8101" + prefix + b"00" * size)
            self.assertIn(f"len={size} ", rows[0])

    def test_malformed_input(self):
        for data in (b"", b"F", b"GG", b"00", b"9F", b"9F8000", b"DF81810100",
                     b"82", b"8280", b"828201", b"820201", b"ABCDEF80"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                inspect_tlv(data)

    def test_nesting_is_bounded(self):
        value = bytes.fromhex("82020000")
        for _ in range(17):
            value = bytes([0x77, len(value)]) + value
        with self.assertRaisesRegex(ValueError, "nesting limit"):
            inspect_tlv(value.hex().encode())


class BitmapTests(unittest.TestCase):
    def test_secondary(self):
        expected = b"A0200000000000000400000000000000"
        self.assertEqual(decode(expected), [3, 11, 70])
        self.assertEqual(encode(b"70 3 11"), expected.decode())

    def test_map_edges(self):
        self.assertEqual(encode(b"2 64 66 128"), "C0000000000000014000000000000001")
        self.assertEqual(decode(b"0000000000000000"), [])

    def test_every_supported_field(self):
        for field in range(2, 129):
            if field != 65:
                self.assertEqual(decode(encode(str(field).encode()).encode()), [field])

    def test_invalid_map(self):
        for data in (b"0", b"Z" * 16, b"8" + b"0" * 15, b"0" * 32, b"F" * 32):
            with self.subTest(data=data), self.assertRaises(ValueError):
                decode(data)

    def test_invalid_field_list(self):
        for data in (b"", b"1", b"65", b"129", b"3 3", b"-1", b"01", b"3,4"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                encode(data)


class IntegrationTests(unittest.TestCase):
    def test_de55_layout(self):
        icc = bytes.fromhex("9F02060000000012505F2A020360")
        body = (b"0200" + bytes.fromhex("3020000000000200") +
                b"000000" + b"000000001250" + b"123456" + b"014" + icc)
        self.assertEqual(len(body), 53)
        self.assertEqual(decode(body[4:12].hex().encode()), [3, 4, 11, 55])
        self.assertEqual(encode(b"3 4 11 55"), "3020000000000200")
        self.assertEqual(int(body[36:39]), len(body[39:]))
        rows = inspect_tlv(body[39:].hex().encode())
        self.assertIn("@0 9F02 len=6 end=9", rows[0])
        self.assertIn("@9 5F2A len=2 end=14", rows[1])

    def test_de55_ascii_hex_in_binary_profile(self):
        # A display conversion at the terminal adapter doubles the wire length.
        displayed = b"9F02060000000012505F2A020360"
        prefix = b"014"
        end = int(prefix)
        self.assertEqual(len(displayed[end:]), 14)
        with self.assertRaises(ValueError):
            inspect_tlv(displayed[:end].hex().encode())
        binary = bytes.fromhex(displayed.decode("ascii"))
        self.assertEqual(len(binary), end)
        self.assertEqual(len(inspect_tlv(binary.hex().encode())), 2)

    def test_cli_errors_do_not_echo_input(self):
        for args in (["emv/scripts/tlv.py"], ["iso8583/scripts/bitmap.py", "decode"],
                     ["iso8583/scripts/bitmap.py", "encode"]):
            result = subprocess.run([sys.executable, *args], cwd=ROOT,
                                    input=b"PRIVATE-MARKER", capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, b"")
            self.assertNotIn(b"PRIVATE-MARKER", result.stderr)
            self.assertNotIn(b"Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
