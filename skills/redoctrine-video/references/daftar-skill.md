# Daftar skill fondasi redoctrine-video v0.1.0

14 skill yang sudah direview Opus dan diperbaiki. Versi dicatat apa adanya dari berkas VERSION atau header SKILL.md — bila tidak ada, ditulis "tanpa versi" (jangan diasumsikan). Jalur relatif terhadap workspace (bukan di dalam repo ini).

| # | Skill | Versi | Jalur asli | Memiliki (satu baris) |
|---|---|---|---|---|
| 1 | map-timeline | 0.1.0 (DRAFT) | `custom-skills/map-timeline` | Episode dokumenter peta-timeline end-to-end; format v4/v6.4 terkunci; gerbang P0–G5 |
| 2 | script-forge | 2.3.2 | `custom-skills/script-forge` | Naskah terkunci (header, peta beat, tabel baris, naskah bersih TTS); gerbang G2 |
| 3 | story-and-shots | tanpa versi | `universal-video-skills/skills/story-and-shots` | Shot plan (`shot_plan.json`, lint `rencana_cek.py`); pemilik teks rel/panel; gerbang G3, G-teks |
| 4 | video-prompt-craft | tanpa versi | `universal-video-skills/skills/video-prompt-craft` | Brief/prompt per shot (gramatika 8 slot / JSON); hardening + anti-anakronisme |
| 5 | produksi-vo | VERSION 0.2.0; SKILL.md menyebut v0.3.0 (§12) | `custom-skills/produksi-vo` | VO + `vo-manifest.json` v1.0 (penggaris waktu tunggal); gerbang G-VO 7 butir |
| 6 | pencipta-bgm-sfx | tanpa versi | `custom-skills/pencipta-bgm-sfx` | Musik latar + SFX terpilih + audit lisensi; gerbang 0/1/2/3/5 + G-HUMAN |
| 7 | footage-finder | v0.5 (header SKILL.md) | `custom-skills/footage-finder` | Pencarian + pembuktian aset visual per shot; paket + ledger; gerbang G-FOOTAGE |
| 8 | nano-banana-artwork | tanpa versi | `claude-skills/nano-banana-artwork` | Generate artwork/still (Nano Banana Pro = `gemini-3-pro-image-preview`); cek fakta per still |
| 9 | video-creator | tanpa versi | `custom-skills/video-creator` | Produksi video Lane A; gerbang G-SCRIPT-IN → G-FOOTAGE → G-SOUND → G-BIAYA → G-AUTO → G-HUMAN |
| 10 | assembly-and-delivery | tanpa versi | `universal-video-skills/skills/assembly-and-delivery` | Penyambungan klip, finishing, ekspor platform, credit card; gerbang pra-rakit |
| 11 | render-video | tanpa versi | `free_stick_man_video_skill/skills/render-video` | Render engine programmatic (generik); **STUB untuk map-timeline — jangan dipakai sebagai bukti QC** |
| 12 | video-analyzer | 3.9.1 | `custom-skills/video-analyzer` | Bedah video jadi berlapis; salah satu dari tiga lapis G4; mode banding |
| 13 | video-qa | tanpa versi | `universal-video-skills/skills/video-qa` | QC per shot (ship/fix/cut); salah satu dari tiga lapis G4; catatan ≠ lulus |
| 14 | review_kontinuitas | tanpa versi | `custom-skills/review_kontinuitas` | Kewajaran isi frame vs cerita/fakta/shot bersaudara; salah satu dari tiga lapis G4 |
| 15 | explainer-kode | 0.1.0 (DRAFT, belum direview) | `skills/explainer-kode` (Re-documenter) | Dokumenter 16:9 ala channel explainer besar, visual 100% kode; gaya peta-data / case-file; `plan.json` + `align.py` (durasi dari vo-manifest) + `render.py`; gerbang G-GAYA, G-RENDER |

## Catatan

- **explainer-kode** ditambahkan 2026-12-11 di repo Re-documenter, di luar 14 skill yang direview; perlakukan sebagai [T].
- **Satu-satunya versi terkonfirmasi lewat berkas VERSION:** explainer-kode 0.1.0, map-timeline 0.1.0, script-forge 2.3.2, produksi-vo 0.2.0, video-analyzer 3.9.1. footage-finder v0.5 hanya dari header SKILL.md.
- **Diskrepansi produksi-vo:** berkas VERSION 0.2.0, isi SKILL.md sudah menyebut v0.3.0 (§12). Pakai isi SKILL.md sebagai acuan.
- **Diskrepansi footage-finder:** deskripsi skill masih "v0.4", header SKILL.md berkata v0.5. Pakai header sebagai acuan.
- **Rantai gerbang video-creator di atas adalah rantai skill itu sendiri.** Di pipeline redoctrine-video: **G-HUMAN = G5** (hanya sesudah G4) dan **G-BIAYA menyamping** (wajib sebelum panggilan berbayar pertama di tahap mana pun) — SKILL.md §3.
- **Di luar bundel** (dirujuk rancangan §24, tidak diatur orchestrator ini): `audio-analyzer`, `script-analyzer`, `new-video`, `captions-overlay`. `casting-suara`, `character-consistency`, `muse_agent_video_relay`, dan `stickman-by-richy` kini diatur di tabel §2 SKILL.md (baris 5c–5f).
- **Repo upstream (JANGAN push ke sini):** `universal-video-skills` → `github.com/svenkatreddy/universal-video-skills`; `free_stick_man_video_skill` → `github.com/i-amraj/free_stick_man_video_skill`. Publikasi skill ini dan fondasinya ke `github.com/redoctrine-sys` memakai repo baru per skill, di-scrub — bukan push ke upstream tersebut.
