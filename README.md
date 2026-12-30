# EMV & ISO 8583 payment skills

Two independent [Agent Skills](https://agentskills.io/) for debugging card payments. Each works on its own, responds in the user's language and includes an offline Python utility. [Panduan bahasa Indonesia](#bahasa-indonesia).

| Skill | Try this in Codex |
| --- | --- |
| [EMV](emv/SKILL.md) | `$emv Inspect 770982020000940408010100 and locate the first broken TLV boundary.` |
| [ISO 8583](iso8583/SKILL.md) | `$iso8583 Decode A0200000000000000400000000000000 and explain where the data starts after the binary maps.` |

## Install in Codex

[Download the ZIP](https://github.com/jumadi59/payment-skills/archive/refs/heads/main.zip) and extract it. Copy either or both folders, **emv** and **iso8583**, directly into `~/.agents/skills/` for your user or `.agents/skills/` in a project. Create the destination if needed. On Windows the user directory is `%USERPROFILE%\.agents\skills\`. Keep each folder intact, for example `~/.agents/skills/emv/SKILL.md`. Restart Codex if the skills do not appear.

Alternatively, in Codex use the built-in skill installer for each desired folder.

```text
$skill-installer Install https://github.com/jumadi59/payment-skills/tree/main/emv
$skill-installer Install https://github.com/jumadi59/payment-skills/tree/main/iso8583
```

## Offline examples

From the repository root, use Python 3.9+ with the standard library. Substitute `python3` or `py -3` if appropriate. These commands work in PowerShell and POSIX shells.

```sh
echo "9F02060000000012505F2A020360" | python emv/scripts/tlv.py
echo "3 4 11 55" | python iso8583/scripts/bitmap.py encode
echo "3020000000000200" | python iso8583/scripts/bitmap.py decode
python -m unittest discover -s tests -v
```

Expect tags 9F02 and 5F2A at byte offsets 0 and 9. The bitmap commands return `3020000000000200` and `3 4 11 55`. Use the [worked DE55 example](iso8583/references/wire-checks.md) to connect the two skills.

The TLV utility inspects unpadded, definite-length objects. The bitmap utility expects the map alone and reserves bits 1 and 65 for extensions. Neither tool validates a complete payment message or certifies compliance. Consult your host and kernel specifications.

**Use synthetic input only.** Never paste production traces, account numbers, track data, PIN blocks, cryptographic keys or authentication data into chat, issues or test fixtures. Structural output is not a redaction service.

## Bahasa Indonesia

Pilih **emv** untuk menelusuri transaksi kartu chip, APDU dan tag EMV. Pilih **iso8583** untuk memeriksa bitmap, panjang field dan alur komunikasi dengan host. Keduanya bisa digunakan bersama untuk memeriksa DE55.

1. [Unduh ZIP](https://github.com/jumadi59/payment-skills/archive/refs/heads/main.zip) dan ekstrak.
2. Salin folder `emv` atau `iso8583`, atau keduanya, ke `%USERPROFILE%\.agents\skills\` di Windows atau `~/.agents/skills/` di macOS dan Linux. Pastikan file `SKILL.md` ada langsung di dalam masing-masing folder skill.
3. Buka ulang Codex bila perlu, lalu coba permintaan berikut dengan data sintetis.

```text
$emv Jelaskan posisi dan panjang setiap tag dalam 9F02060000000012505F2A020360.
$iso8583 Buat bitmap untuk DE3, DE4, DE11, dan DE55. Jelaskan cara menghitungnya.
$iso8583 $emv Periksa DE55 9F02060000000012505F2A020360 dengan prefix ASCII 014 dan isi biner. Apakah panjangnya cocok?
```

Alat bantu Python dapat dijalankan secara offline tanpa paket tambahan. Gunakan data sintetis saja. Jangan sertakan log produksi, data kartu, PIN atau kunci di percakapan, laporan masalah maupun pengujian. Ketentuan field dan keputusan transaksi tetap mengikuti spesifikasi host dan kernel yang digunakan.

## License

[MIT](LICENSE). Independent educational and development tools. No affiliation with or endorsement by EMVCo or ISO.
