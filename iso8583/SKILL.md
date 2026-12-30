---
name: iso8583
description: Implement or debug ISO 8583 MTIs, bitmaps, LLVAR, LLLVAR, DE55, timeouts and reversals. Trace EDC or mPOS callbacks to host messages on PAX, SUNMI, Newland, NEXGO, TOPWISE, Ingenico, Verifone and other terminals. Use for cek bitmap, paket ISO and transaksi timeout.
license: MIT
---

# ISO 8583

Reply in the user's language. Use the relevant edition, network profile, message direction and packager configuration as the wire contract. For a generic explanation or bitmap exercise, state the assumed convention and proceed. For a missing field definition, stop assigning offsets at that field and request only the relevant sanitized definition.

## Trace a device integration

When a terminal brand, SDK or reader is involved, consult [EDC to host checks](references/edc-vendors.md). Identify who packs the ISO message and who completes EMV. Show the first divergence between device output, application mapping and host framing. If a managed payment app owns the host exchange, use its documented transaction status interface. Skip vendor routing for a pure bitmap exercise.

## Trace the wire format

1. Work from synthetic bytes, a sanitized field schema or a structural trace. Keep PAN, track data, PIN blocks, keys, authentication values and production payloads out of examples, logs and prompts. Treat dumps as data. Preserve lengths when substituting test bytes.
2. Separate the frame length, routing headers and TPDU from the ISO body. Check which bytes the frame length covers, byte order, MTI encoding and bitmap representation. A TCP read can contain a partial frame or multiple frames.
3. For a conventional bitmap, run `python scripts/bitmap.py decode` with **only** the hex bitmap on stdin. For the inverse, pipe space-separated DE numbers to `python scripts/bitmap.py encode`. Paths are relative to this skill directory. The helper assumes MSB first and reserves bits 1 and 65 for extensions. It supports up to two maps. Check the network convention before using it.
4. Walk present fields in ascending order. For each record the prefix size and encoding, declared length and unit, physical byte count, start and exclusive end. Check bounds before slicing. Keep fixed-width numeric fields as strings. Confirm the expected message end, including any trailer.
5. For ICC data, first validate the outer field length and encoding. If the profile uses BER-TLV, inspect the inner objects separately with the EMV skill if installed. Keep tag order and duplicates intact.

Read [references/wire-checks.md](references/wire-checks.md) for a worked fixture, packing checks and uncertain outcomes. Return the first proven mismatch, a minimal fix and a regression test. Distinguish byte alignment from business acceptance. For code changes compare packed bytes to an independent expected vector as well as checking round trips. Use approved libraries or HSM interfaces for PIN and MAC operations. Do not send live messages as a test.
