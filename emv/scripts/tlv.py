"""Print the structure of synthetic EMV BER-TLV hex supplied on stdin."""
import re
import sys

NAMES = {
    "57": "Track 2 Equivalent Data", "5A": "Application PAN",
    "5F2A": "Transaction Currency Code", "6F": "FCI Template",
    "70": "Record Template", "71": "Issuer Script Template 1",
    "72": "Issuer Script Template 2", "77": "Response Template Format 2",
    "80": "Response Template Format 1", "82": "AIP", "83": "Command Template",
    "8A": "Authorization Response Code", "8C": "CDOL1", "8D": "CDOL2",
    "91": "Issuer Authentication Data", "94": "AFL", "95": "TVR",
    "9A": "Transaction Date", "9B": "TSI", "9C": "Transaction Type",
    "9F02": "Amount Authorized", "9F10": "Issuer Application Data",
    "9F26": "Application Cryptogram", "9F27": "CID", "9F34": "CVM Results",
    "9F36": "ATC", "9F37": "Unpredictable Number", "9F38": "PDOL",
}


def inspect_tlv(source):
    if len(source) > 262144:
        raise ValueError("input exceeds 256 KiB")
    compact = re.sub(rb"[ \t\r\n]", b"", source)
    if not re.fullmatch(rb"(?:[0-9A-Fa-f]{2})+", compact):
        raise ValueError("expected complete hex bytes separated by optional whitespace")
    data = bytes.fromhex(compact.decode("ascii"))
    rows = []

    def walk(pos, end, depth):
        if depth > 16:
            raise ValueError(f"byte {pos}: nesting limit exceeded")
        while pos < end:
            start = pos
            first = data[pos]
            pos += 1
            if first == 0:
                raise ValueError(f"byte {start}: zero tag or unsupported padding")
            if first & 0x1F == 0x1F:
                while True:
                    if pos == end:
                        raise ValueError(f"byte {start}: truncated tag")
                    if pos - start >= 3:
                        raise ValueError(f"byte {start}: tag longer than three bytes")
                    part = data[pos]
                    if pos == start + 1 and part & 0x7F == 0:
                        raise ValueError(f"byte {start}: invalid tag continuation")
                    pos += 1
                    if not part & 0x80:
                        break
            tag = data[start:pos].hex().upper()
            if pos == end:
                raise ValueError(f"byte {pos}: missing length")
            size = data[pos]
            pos += 1
            if size & 0x80:
                count = size & 0x7F
                if count not in (1, 2):
                    raise ValueError(f"byte {pos - 1}: indefinite or unsupported length")
                if pos + count > end:
                    raise ValueError(f"byte {pos}: truncated long length")
                size = int.from_bytes(data[pos:pos + count], "big")
                pos += count
            stop = pos + size
            if stop > end:
                raise ValueError(
                    f"byte {start}: value needs {size} bytes, {end - pos} available"
                )
            label = NAMES.get(tag, "")
            rows.append(f"{'  ' * depth}@{start} {tag} len={size} end={stop} {label}".rstrip())
            if first & 0x20 and size:
                walk(pos, stop, depth + 1)
            pos = stop

    walk(0, len(data), 0)
    return rows


if __name__ == "__main__":
    try:
        print("\n".join(inspect_tlv(sys.stdin.buffer.read(262145))))
    except ValueError as error:
        sys.exit(f"TLV error: {error}")
