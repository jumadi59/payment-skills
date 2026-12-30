# ISO 8583 wire checks

## Worked example

This deliberately small teaching profile uses an ASCII MTI, binary bitmap, fixed ASCII DE3/4/11 and a three-digit ASCII byte length for binary DE55. No transport header or trailer is present. These fields illustrate packing only. A network will have its own mandatory fields and rules.

| Offset [start, end) | Component | Representation | Synthetic content |
| --- | --- | --- | --- |
| 0..4 | MTI | ASCII | `0200` |
| 4..12 | Primary map | Hex view of 8 bytes | `3020000000000200` |
| 12..18 | DE3 | ASCII | `000000` |
| 18..30 | DE4 | ASCII | `000000001250` |
| 30..36 | DE11 | ASCII | `123456` |
| 36..39 | DE55 prefix | ASCII | `014` |
| 39..53 | DE55 value | Hex view of 14 bytes | `9F02060000000012505F2A020360` |

The first byte 30 hex sets bits 3 and 4. The next byte 20 hex sets bit 11. Byte seven is 02 hex, setting bit 55. If bit 1 is set, consume the entire secondary map before DE values. For example, `A0200000000000000400000000000000` selects DE3, DE11 and DE70.

If the DE55 value is sent as 28 ASCII hex characters and the prefix counts transmitted bytes, the prefix becomes `028` and the body ends at 67. If the profile instead counts decoded bytes, the prefix remains `014`. A binary bitmap takes eight bytes per map, an ASCII hex bitmap takes sixteen. Changing both representations shifts two separate boundaries.

## Length and data are independent

- A two-digit ASCII length of 15 is hex `31 35`. Packed decimal is `15` and a one-byte unsigned binary length is `0F`. Confirm prefix width, encoding and limits separately from the payload.
- Fifteen packed decimal digits occupy eight bytes. A digit count excludes the pad nibble. Check its side and value against the profile. Check valid digits before conversion. Reject truncated prefixes, impossible sizes and unexpected trailing data.
- For nested fields, bound each parser to its own payload. A correct outer prefix can contain a malformed inner TLV. Do not scan for a familiar tag to regain alignment.
- Compare an independent known-good fixture, encode/decode results, and the exact consumed length. Test a secondary map, odd packed digits, prefix limits, truncation, split or concatenated frames and unexpected fields.

## Match the exchange

Common 1987-style examples include 0100/0110 for authorization, 0200/0210 for financial messages, 0400/0410 for reversal requests and 0420/0430 for reversal advice. Verify the actual pair and response code table. A response MTI alone does not determine approval.

Correlate events using the host's required identifiers, which can include STAN (DE11), RRN (DE37), terminal identity, date and original data (often DE90). A STAN can repeat. Distinguish a local parse failure, a connection failure before sending, a sent request with unknown result, and an explicit host decline.

For an unknown result, retain the original transaction identity and state. Follow the documented inquiry, reversal or reconciliation rules. Avoid blind sale retries. Test late responses, duplicate callbacks and process restarts with a fake host. Verify a single financial effect and the expected recovery state. Determine MAC coverage, padding and encoding from the authorized specification and use an approved verifier.

Use the [ISO catalogue](https://www.iso.org/search.html?q=ISO%208583) to identify the edition. Use the applicable host integration guide for field definitions, timing, echo requirements and private subfields.
