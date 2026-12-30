# EMV & ISO 8583 payment skills

Two independent [Agent Skills](https://agentskills.io/) for debugging card payments. Each works on its own, responds in the user's language and includes an offline Python utility. [Panduan bahasa Indonesia](#bahasa-indonesia).

| Skill on skills.sh | Try this in any agent |
| --- | --- |
| [EMV](https://skills.sh/jumadi59/payment-skills/emv) | `Use the emv skill to inspect 770982020000940408010100 and locate the first broken TLV boundary.` |
| [ISO 8583](https://skills.sh/jumadi59/payment-skills/iso8583) | `Use the iso8583 skill to decode A0200000000000000400000000000000 and explain where the data starts after the binary maps.` |

## EDC and mPOS vendors

Start with the [EMV device guide](emv/references/edc-vendors.md) for a stalled reader or kernel. Use the [ISO 8583 handoff guide](iso8583/references/edc-vendors.md) when the application builds a message, receives a host reply or loses the reader connection.

The guides cover 21 vendors across 25 integration paths. PAX, Newland, TOPWISE and ANFU have separate entries for integrated terminals and external readers. The other entries cover SUNMI, NEXGO, Ingenico, Verifone, Urovo, WizarPOS, Centerm, FEITIAN, Telpo, Wiseasy, Kozen, SmartPeak, NEWPOS, Tianyu, Sunyard, VENDOTEK and BBPOS.

Include the model, SDK version if known, insert or tap, and the last observed event. For example, ask “On SUNMI PayLib V2, the host approved a test sale after onOnlineProc but onTransResult never arrived. Which callback and session checks come first?”

These are diagnostic guides. Check API names against your SDK release and field mappings against your host profile. No vendor SDK, device certification or hardware test results are included.

## Install with skills.sh

Open a terminal in your project and run the [skills CLI](https://skills.sh/jumadi59/payment-skills) with Node.js 22.20+.

```sh
npx skills add jumadi59/payment-skills --skill emv iso8583
```

To target specific agents, pass their IDs after `--agent`. Keep one skill name to install only that skill. Use `--global` instead of `--project` for a user-wide install.

```sh
npx skills add jumadi59/payment-skills --project --skill emv iso8583 --agent claude-code cursor codex --copy
npx skills list
```

For an existing project installation managed by the skills CLI, run `npx skills update emv iso8583 --project` in that project. For a manual installation, replace the two skill folders with the latest copies after saving any local edits.

| Agent | CLI ID |
| --- | --- |
| Claude Code | `claude-code` |
| Cursor | `cursor` |
| Codex | `codex` |
| GitHub Copilot | `github-copilot` |
| Gemini CLI | `gemini-cli` |
| OpenCode | `opencode` |
| Windsurf | `windsurf` |
| Cline | `cline` |

Project installation was checked with skills CLI 1.13.1 for these eight targets. Agent features vary by version. Ask by skill name, or use `/emv` and `/iso8583` in Claude Code or `$emv` and `$iso8583` in Codex. If your agent cannot run Python, you can still use the written guides and run the helpers separately.

For other [Agent Skills clients](https://github.com/vercel-labs/skills/blob/main/docs/agents.md), use the corresponding CLI ID or copy the complete [emv](emv/) and [iso8583](iso8583/) folders to the client's skills directory.

## Manual and built-in installation in Codex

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

Kedua skill sudah memuat panduan untuk 21 vendor. Sebutkan merek, model, versi SDK bila diketahui, cara baca kartu, dan gejala terakhir. Contoh pertanyaan berdasarkan vendor berikut menggunakan skenario uji.

- **PAX** — “Di A920 dengan DAL dan ClssEntryApi, insert berhasil tetapi DE55 kosong saat tap. Bagaimana memeriksa kernel yang dipilih dan panjang TLV?”
- **SUNMI** — “Di PayLib V2, host sudah menyetujui transaksi tetapi onTransResult belum muncul. Apa yang perlu dicek setelah onOnlineProc?”
- **Newland** — “Di mPOS ME SDK, koneksi putus saat second issuance setelah respons host. Bagaimana memastikan status transaksi tanpa mengirim ulang sale?”
- **TOPWISE** — “Di T1, aplikasi memakai transaction manager dan membaca tag lewat AIDL. Bagaimana melacak tag ganda di DE55?”

Untuk memasang keduanya melalui [skills.sh](https://skills.sh/jumadi59/payment-skills), jalankan perintah berikut di folder proyek. Gunakan Node.js 22.20 atau lebih baru.

```sh
npx skills add jumadi59/payment-skills --skill emv iso8583
```

Tambahkan `--agent` dan ID agen dari [tabel instalasi](#install-with-skillssh) bila ingin memilih agen tertentu, misalnya `--agent claude-code cursor`. Setelah terpasang, coba minta agen menjalankan tugas berikut.

> Gunakan skill iso8583 untuk memeriksa bitmap 3020000000000200, lalu gunakan skill emv untuk memeriksa isi DE55 sintetis 9F02060000000012505F2A020360.

Jika ingin memasang secara manual di Codex, ikuti langkah berikut.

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
