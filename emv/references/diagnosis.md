# EMV diagnosis

## Locate the phase

For a contact transaction, use this as a diagnostic map. Contactless kernels can combine or omit stages. Follow the selected kernel's outcome, restart and user-interface instructions.

| Observation | Evidence to check next |
| --- | --- |
| No application selected | Interface, candidate list, AID selection mode and SELECT status words |
| GPO fails | PDOL requested by the application, actual byte count and placement of tag 83 |
| Records missing | AIP and AFL from GPO, record ranges, per-command SW1/SW2 |
| CVM unexpected | Applicable CVM rules, amount and currency, terminal capabilities, kernel limits, 9F34 and 95 where present |
| Different card decision | Transaction phase, requested cryptogram type, returned 9F27, TVR (95), TSI (9B) and kernel result |
| Online response received but sale incomplete | Host decision, issuer data delivery, terminal completion callback and final transaction state |

A response APDU ends in SW1/SW2. For example, 90 00 indicates successful command processing. It does not establish sale approval. In a GPO response, template 80 has positional data (two bytes of AIP followed by AFL entries of four bytes each), while template 77 contains TLVs. Interpret template 80 according to the command that produced it.

## Separate similar encodings

- A synthetic PDOL definition `9F02065F2A02` requests six bytes of amount and two bytes of currency. It contains tag and requested length pairs. Its packed value contains only the eight data bytes in that order. For example, the GPO command data can be `83080000000012500360`. Apply the applicable DOL formatting rules for unavailable, short or long inputs.
- A synthetic TLV sequence `9F02060000000012505F2A020360` instead occupies 14 bytes. Run the helper on this sequence. Expect 9F02 at offset 0 and 5F2A at offset 9. The amount is 12 packed decimal digits. Interpret its scale using the currency exponent and transaction profile.
- For a nested example, `770A82020000940408010100` contains 82 at byte 2 and 94 at byte 6. Change 0A to 09 and the last child overruns its parent. Diagnose the parent boundary before looking at the next object.
- Treat primitive values as opaque unless the specific tag defines a different grammar. For example, decoding 9F10 requires the applicable issuer application data format. Decode bit positions using the correct version of the relevant specification.

## Check the online handoff

For an EMV application cryptogram, bits 8 and 7 of CID (9F27) distinguish AAC (00), TC (01) and ARQC (10). Consult the profile for other values. An ARQC requests online authorization. Correlate the actual kernel outcome with the host exchange.

1. Compare the packed amount, currency, date and transaction type with the equivalent host fields where mappings exist. Preserve leading zeros. Check the host's DE55 tag list for this message direction and transaction type.
2. Distinguish response code DE39 from EMV authorization response code 8A. Apply the documented mapping and encoding. Pass issuer authentication data (91) and scripts (71/72) through the documented kernel interface in the required order. Preserve repeated scripts.
3. On applicable contact flows check the final GENERATE AC result, including a possible AAC after host approval. For contactless, follow the kernel's completion contract. If states disagree, use the host's recovery procedure and guard against double posting.

Consult the applicable [EMVCo specifications](https://www.emvco.com/specifications/) for the interface and version, then the kernel API contract and authorized host profile. Record the source version for a bit-level or mandatory-tag claim.
