"""Convert a synthetic ISO 8583 bitmap to/from a DE list on stdin."""
import re
import sys


def decode(source):
    compact = re.sub(rb"[ \t\r\n]", b"", source)
    if not re.fullmatch(rb"[0-9A-Fa-f]{16}(?:[0-9A-Fa-f]{16})?", compact):
        raise ValueError("expected 16 or 32 hex characters for the bitmap alone")
    raw = bytes.fromhex(compact.decode("ascii"))
    if bool(raw[0] & 0x80) != (len(raw) == 16):
        raise ValueError("secondary bitmap presence disagrees with bit 1")
    if len(raw) == 16 and raw[8] & 0x80:
        raise ValueError("bit 65 set: tertiary map or different profile unsupported")
    return [i + 1 for i in range(1, len(raw) * 8)
            if raw[i // 8] & (0x80 >> (i % 8))]


def encode(source):
    fields = set()
    for token in source.split():
        if not re.fullmatch(rb"[1-9][0-9]{0,2}", token):
            raise ValueError("expected space-separated DE numbers without leading zeros")
        field = int(token)
        if not 2 <= field <= 128 or field == 65:
            raise ValueError("allowed fields are 2-64 and 66-128")
        if field in fields:
            raise ValueError("duplicate field")
        fields.add(field)
    if not fields:
        raise ValueError("provide at least one field")
    raw = bytearray(16 if max(fields) > 64 else 8)
    if len(raw) == 16:
        raw[0] = 0x80
    for field in fields:
        index, bit = divmod(field - 1, 8)
        raw[index] |= 0x80 >> bit
    return raw.hex().upper()


if __name__ == "__main__":
    if sys.argv[1:] not in (["encode"], ["decode"]):
        sys.exit("usage: python bitmap.py encode|decode < input.txt")
    source = sys.stdin.buffer.read(4097)
    if len(source) > 4096:
        sys.exit("bitmap error: input exceeds 4 KiB")
    try:
        if sys.argv[1] == "encode":
            print(encode(source))
        else:
            print(*decode(source))
    except ValueError as error:
        sys.exit(f"bitmap error: {error}")
