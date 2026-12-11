---
name: redoctrine-video
description: Orchestrator video end to end Redoctrine — urutan pipeline terkunci, kontrak handoff per tahap, katalog gerbang, limit controlling sebelum delegasi, doktrin konsistensi dan QC v1. Pakai saat memulai atau melanjutkan produksi video lintas skill. BUKAN untuk menulis naskah, mencari aset, atau merakit sendiri.
---

# redoctrine-video — Orchestrator Video End-to-End

Skill mandiri yang menghubungkan semua skill video end to end — dari analisis niche/referensi sampai produksi dan QC — **tanpa improvisasi antar tahap**. Setiap tahap mengonsumsi keluaran TERKUNCI tahap sebelumnya, dan hanya melanjutkan bila gerbang keluarnya lolos.

- **Status:** v0.1.0 [T] — belum pernah menjalankan produksi. Fondasi: 14 skill yang sudah direview Opus dan diperbaiki, plus `explainer-kode` v0.1.0 [T] yang ditambahkan 2026-12-11 dan belum direview (lihat `references/daftar-skill.md`).
- **Nama konsep:** Skipper menamai skill gabungan/orchestration ini **"Redoctrine video skill"** (id: `redoctrine-video`) — rancangan #15 (KEPUTUSAN Skipper 2026-12-06). Goal internal: `pipeline-skill` (goal_f8d3ef1b979e).
- **Bentuk:** satu inti (`SKILL.md`) + berkas referensi terpisah — mengikuti usul rancangan #14. Spesifikasi template TIDAK diduplikasi di sini; masing-masing hidup di skill pemiliknya.

## §0 Tujuan & cakupan

**Memiliki:** urutan pipeline, kontrak handoff antar tahap (berkas + format), katalog gerbang, limit controlling, doktrin konsistensi, doktrin QC v1, dan aturan penguncian template + pilihan tool.

**TIDAK memiliki / di luar cakupan:** skill ini TIDAK menulis naskah (itu `script-forge`), TIDAK menulis shot plan (itu `story-and-shots`), TIDAK mencari/generate aset (itu `footage-finder` / `nano-banana-artwork`), TIDAK memproduksi VO (itu `produksi-vo`), TIDAK memilih musik/SFX (itu `pencipta-bgm-sfx`), TIDAK merakit/render video (itu `video-creator` / `assembly-and-delivery`), TIDAK meng-QC shot (itu `video-analyzer` / `video-qa` / `review_kontinuitas`). Orchestrator memutuskan URUTAN dan SYARAT PINDAH TAHAP — bukan isi kerja tiap tahap.

**Aturan gerbang umum (map-timeline §3.1):** berhenti di setiap gerbang, tunjukkan bahannya, lanjut hanya dengan persetujuan jelas; **maks 2 ronde revisi per gerbang** (juga script-forge §7.4, story-and-shots quality gates); sesudahnya berhenti dan beri user pilihan.

## §1 Urutan pipeline TERKUNCI (Skipper, 2026-12-06)

Urutan ini dikoreksi langsung oleh Skipper (rancangan §1). Versi sebelumnya "pool → template → produksi" SALAH urutan.

1. **Analisis video** — dari analisis niche dan/atau analisis referensi. Analisis niche dulu → dari niche muncul beberapa referensi → referensi itu dianalisis (rancangan jawaban #1). Keluaran: niche yang sedang menarik. Keluaran analisis niche WAJIB disertai daftar referensi akun/video per niche (rancangan #25): daftar pendek niche berperingkat (peringkat per rencana modul niche v2 + hitung target RPM + status risiko kebijakan; bentuk skor menunggu konfirmasi Skipper karena #25 masih menyebut Skor Peluang) + bukti referensinya — bukan peringkat saja.
2. **Script & dialog** — lahir dari niche terpilih. Setiap adegan di script WAJIB memuat heading, deskripsi latar/suasana, perkenalan tokoh, baris terucap bertipe (DIALOG / SOUNDBITE / NARASI), dan ≥1 beat visual/suara non-ucapan (rancangan #4, dari studi literatur). Dialog WAJIB bila: fiksi/tokoh dramatisasi, pengalaman orang nyata adalah subjeknya, atau titik balik/klimaks harus disaksikan. Narasi saja SAH bila: ekspositori/esai/argumentasi tanpa pertemuan yang bisa didramatisasi DAN info tak bisa disampaikan gambar/wawancara — dengan uji non-duplikasi dan anti wall-to-wall. Mode gagal bernama: "illustrated radio", redundansi "say cow see cow", narasi wall-to-wall. Pemilik penegakan: **G2**. Sampai script-forge memuat aturan ini (dependensi, §11), orchestrator memeriksanya sebagai butir G2 tambahan: tiap adegan diperiksa terhadap lima unsur di atas. Untuk tokoh nyata, 'dialog' = SOUNDBITE/KUTIPAN bersumber saja (script-forge §11.4, map-timeline L6) — dialog karangan tetap dilarang. Pemetaan tipe: DIALOG = `D<nn>`; SOUNDBITE = `jenis=KUTIPAN`; NARASI = `S<nn>` selain itu.
3. **Template** — dipilih SESUDAH script ada. Template menentukan story-and-shots-nya seperti apa dan pendekatan gerak per shot (still+transisi / motion generative / dll.). Penguncian template diturunkan dari script: story-and-shots DULU, baru template — bedah cerita & shot (termasuk mood dan kebutuhan geraknya) dikerjakan lebih dulu, dan template terkunci dari hasilnya (rancangan #7). Template dengan begitu adalah konfigurasi produksi beku (mood + strategi tool + pendekatan gerak). Template terbukti bisa dipakai ulang sebagai konfigurasi awal untuk script sejenis. Template lahir OTOMATIS dari rantai hulu (rancangan #8): analisa niche → analisa referensi → script → story-and-shots → dari situ template muncul dengan sendirinya. Bukan dirancang dari pool lalu diuji.
4. **Pilihan tool** — muncul dari template. Yang wajib diperhatikan: **LIMIT** (kredit/persen limit/waktu — kapasitas pool vs kebutuhan produksi) dan **KONSISTENSI** visual dan audio. Strategi pemakaian tool per JUDUL: **1 tool multi-account** atau **1 tool 1 account** (dicicil harian). **Hybrid hanya di tingkat slate/portofolio** — Gemini dan Muse memproses judul berbeda; tidak pernah dua model video dalam satu film (keputusan Skipper #21, §9.1). Setiap script punya kecondongan model: cerita fantasi → idealnya generatif; dokumenter → condong ke footage (rancangan #6). Template mengikuti kecondongan script.

**Urutan produksi (tahap §2)** adalah perwujudan empat fase di atas untuk satu judul. Untuk episode map-timeline, urutan nyatanya adalah pipeline map-timeline §3: 0 inventaris event → 1 verifikasi tanggal + lembar fakta [G1] → 2 naskah [G2] → 3 story-and-shots → shot list + map beat [G3] → [G-ENGINE: sedini mungkin, paling lambat sebelum VO] → 4 VO Helio [G-VO] → 5 mesin peta + data → 6 frame peta + still event → 7 BGM/SFX → 8 perakitan + subtitle → 9 QC v1 [G4] → 10 review Skipper [G5] → revisi tertarget.

## §2 Tabel tahap — pemilik, input, output, gerbang, handoff

| # | Tahap | Pemilik | Input (berkas persis) | Output (berkas persis) | Gerbang keluar | Handoff ke |
|---|---|---|---|---|---|---|
| 0 | Analisis niche & referensi | `video-analyzer` (+ `audio-analyzer`, `script-analyzer` opsional — aturan di skill masing-masing) | URL/file video referensi; daftar pendek niche berperingkat + daftar referensi per niche | `analisis-<slug>.md`; `pita-acuan-<kanal>.json`; `spesifikasi-sumber.json` (Lapis K) | — (bahan masuk; tidak ada gerbang bernama di skill ini) | script-forge (cara menyajikan); footage-finder (Lapis K → G-FOOTAGE) |
| 1 | Lembar fakta / story bible | `map-timeline` §3.2–3.3 (episode); `script-forge` §2 (umum) | Direktori event per negara + bobot D×I×V (map-timeline, G0 dulu); sumber | `lembar-fakta-<slug>.md` (FAKTA, ≥2 sumber independen per fakta atau bertanda SATU SUMBER (rumusan berjarak); konflik tertulis) atau `story-bible-<slug>.md` (FIKSI) | **G1** lembar fakta; **G0** direktori event disetujui Skipper SEBELUM naskah/VO dieksekusi | script-forge |
| 2 | Naskah & dialog | `script-forge` v2.3.2 | `lembar-fakta-<slug>.md` / `story-bible-<slug>.md`; intake (topik, kanal, bahasa, durasi, jenis, mode, register) | `naskah-<slug>.md` (§10: header, peta beat, tabel baris, setup→payoff, momen dialog, naskah bersih TTS, daftar pelafalan, label & deskripsi, hasil gerbang) | **G2** naskah TERKUNCI (persetujuan Skipper, §7.4) | story-and-shots |
| 3 | Story-and-shots + brief | `story-and-shots`; `video-prompt-craft` (brief per shot) | `naskah-<slug>.md` TERKUNCI; durasi estimasi (`Est. dtk` naskah); `produksi-<slug>/gaya-panel.md` (teks lensa, map-timeline) | `shot_plan.json` (lint `rencana_cek.py` wajib lolos); brief per shot (gramatika 8 slot / JSON); `catatan_rencana.saran_template` di `shot_plan.json` (WAJIB; dependensi: story-and-shots perlu amandemen — lihat §11) | **G3** shot list; **G-teks** teks rel/panel (`sumber_baris` wajib) | footage-finder; produksi-vo; video-prompt-craft → adapter model |
| 4 | Template + pilihan tool | **Orchestrator (titik keputusan ini)** | `shot_plan.json` + saran template dari story-and-shots (rancangan #18) | `template-<slug>.md` + blok `template` di `production.json`: `{nama, asal (terbukti|baru), mood, pendekatan_gerak, model_tunggal, strategi_akun (1-tool-multi-akun|1-tool-1-akun), pool_suara, hasil_G-LIMIT, disetujui_oleh, tanggal}` | **G-LIMIT** (+ G-BIAYA bila ada panggilan berbayar) | Semua tahap hilir |
| 5 | Aset visual (cari) | `footage-finder` v0.5 | `shot_plan.json` (lint lolos); daftar putih lisensi; `spesifikasi-sumber.json` Lapis K (opsional) | Paket aset per shot (`aset/` (footage-finder §1.3); nama `<ID-shot>__<slug>.<ext>` + sha256); `aset_ledger.json`; `footage-<slug>.md`; `indeks-aset.md` | **G-FOOTAGE** (LOLOS / LOLOS DENGAN CELAH / BELUM) + gerbang relevansi MANUSIA (kolom `klaim_narasi` + `bukti_terlihat` ditandatangani) | video-creator A2; `brief_create` → nano-banana-artwork |
| 5b | Still generate | `nano-banana-artwork` | Brief tertulis dari `footage-finder` (+ lembar acuan visual `proyek-pilot/acuan-visual/<id-shot>.md` untuk map-timeline) | Still panel + entri ledger `ai_generated: true` + satu baris di `log-usage.md` | Cek fakta sejarah per still (GAGAL bila anakronisme, bukan catatan) | Perakitan (label layar "AI generated") |
| 5c | Still master + sheet | `nano-banana-artwork` + `character-consistency` | `shot_plan.json`; sheet per sudut (§7.3) | still master per adegan + `lembar-kontak-<slug>.png` + entri ledger | **G-STILL** (Skipper, satu paket) | 5d |
| 5d | Generate video (satu model/judul) | Gemini: referensi Flow/Omni orchestrator (`references/flow-omni.md`); Muse: `muse_agent_video_relay` | still master lolos G-STILL; blok prompt beku; anggaran G-LIMIT | klip per shot + `log-usage.md` (akun alias, kredit sebelum/sesudah) | — (generate sekali; tanpa gerbang per shot, §8.1) | 8 (Lane B) |
| 5e | Template STICKMAN | `stickman-by-richy` | naskah TERKUNCI | sesuai skill itu | gerbang skill itu | 8 |
| 5f | Kunci suara | `casting-suara` | naskah TERKUNCI (daftar tokoh + narator) | lembar suara terkunci (narator default Helio; tokoh dari pool ElevenLabs/Fish/Cartesia) | G-LIMIT voice + persetujuan Skipper | 6 |
| 6 | VO | `produksi-vo` (VERSION 0.2.0; SKILL.md menyebut v0.3.0 — lihat §11) | `naskah-<slug>.md` TERKUNCI; lembar suara terkunci (`casting-suara`); target pace | Berkas WAV per unit + **`vo-manifest.json` v1.0** (SATU-SATUNYA penggaris waktu hilir) | **G-VO** (7 butir: `gvo_cek.py` 1–5 otomatis, 6 leksikon manual, 7 uji dengar user) | video-creator A4; subtitle; cue `pencipta-bgm-sfx` |
| 6b | Rekonversi terukur | `video-creator` A4 (Lane A) / `story-and-shots` (map-timeline: `durasi_narasi` di `catatan_rencana`) | `shot_plan.json` + `vo-manifest.json` lolos G-VO | `shot_plan.json` dengan durasi terukur (versi naik, estimasi dibuang) | Tidak ada frame/render final sebelum langkah ini | 6, 8 |
| 7 | BGM/SFX | `pencipta-bgm-sfx` | Naskah terkunci / daftar beat; durasi target | `bgm-sfx-<slug>.md`; blok `musik`/`sfx` di `production.json`; berkas audio terpilih | **Gerbang 5** (audit lisensi + uji dengar tercatat; telinga user = gerbang terakhir tahap ini — bukan G-HUMAN pipeline, lihat §3) | video-creator A6 (penempatan dari jangkar ID baris + VO terukur) |
| 8 | Produksi / rakit / render | `video-creator` (Lane A) + `assembly-and-delivery` | Naskah terkunci; `shot_plan.json`; `vo-manifest.json`; paket aset + ledger; `bgm-sfx-<slug>.md` + audio | v1 mp4 + SRT/VTT + chapters + deskripsi draf; `production.json`; `production-log.md`; `review-sheet.md` | **G-SCRIPT-IN → G-FOOTAGE → G-SOUND → G-AUTO** (video-creator §3) + gerbang pra-rakit assembly-and-delivery. Status keluar: SIAP TINJAU (bukan selesai). | Paket review → QC v1 |
| 9 | QC v1 | `video-analyzer` v3.9.1 + `video-qa` + `review_kontinuitas` (tiga lapis) | v1 mp4; `shot_plan.json` + map-timeline §0/§4 (map-timeline); kalimat klaim per shot | `catatan-v1-<slug>.md`: satu baris per temuan `{id_shot, timestamp, lapis (analyzer|qa|kontinuitas|g-auto), kelas cacat, status GAGAL | keputusan-Skipper, tahap_pemilik (2|3|5|5c|5d|6|7|8), usul perbaikan satu variabel}` + `klaim-shot-<slug>.md` (satu kalimat klaim per shot, dipakai ketiga lapis — video-qa) | **G4** — catatan SAJA, tanpa regenerate/render ulang | G5 (Skipper) |
| 10 | Review Skipper | **Skipper** | v1 + catatan revisi | Persetujuan eksplisit / revisi tertarget | **G5** final | Revisi tertarget → kembali ke tahap pemilik butir catatan |

**Catatan tahap 0:** modul analisis niche BELUM DIBANGUN. Dasar kerjanya `rencana-modul-analisis-niche-v2.md` (gerbang gugur + peringkat 4 dimensi; Skor Peluang tunggal dibuang). Sampai modul itu menjadi `references/modul-analisis-niche.md`, keluaran tahap 0 dibuat manual dan diserahkan sebagai `shortlist-niche-<tanggal>.md` (peringkat + hitung target RPM + status risiko kebijakan + daftar referensi akun/video per niche, rancangan #25). Tahap 0 tidak berlaku untuk episode map-timeline (niche dan format sudah terkunci).

**Catatan tahap 3:** bila story-and-shots dijalankan, kerangka A1 (`naskah_to_clipper.py`, Lane A) tidak dipakai; `shot_plan.json` story-and-shots adalah satu-satunya rencana (video-creator §6).

**Catatan tahap 5f:** bila tanpa dialog tokoh, lembar suara = `{narator: Helio, terkunci per seri}` dicatat di G-SCRIPT-IN — tidak perlu casting-suara.

**Catatan tahap 3–8 (explainer-kode):** story-and-shots menulis `plan.json` explainer-kode (bukan `shot_plan.json` Lane A) — blok explainer-kode di story-and-shots; G-GAYA (still per tipe adegan, disetujui user) wajib sebelum VO dirakit ke render penuh; perakitan oleh `explainer-kode/scripts/render.py` (renderer PIL, tanpa headless browser), BUKAN `render-video`; QC berkas final = G-AUTO video-creator §3 + tiga lapis G4, bukan laporan render. Subtitle (§9 butir 4) tetap wajib: SRT/VTT dari naskah lewat video-creator A5; renderer explainer-kode tidak membakar subtitle.

**Catatan tahap 8 (map-timeline):** perakitan episode map-timeline TIDAK lewat `k9_tools project`/`render.py` dan TIDAK lewat `render-video` — frame di-composite satu pass oleh renderer PIL proyek (`proyek-pilot/peta/render_90s_v4.py` + `build_audio_v4.py`); `scripts/concat.py` hanya menyambung render segmen yang codec/ukuran/fps/pix_fmt-nya sama. `render-video` adalah **STUB** untuk map-timeline (`chunk_render.py` tidak merender apa pun; `qc_verifier.py` hanya membandingkan durasi lalu mencetak "ALL CRITICAL CHECKS PASSED" tanpa mengukur apa pun) — keluarannya BUKAN bukti QC dan tidak boleh dikutip sebagai lulus. QC eksekusi map-timeline adalah G-AUTO `video-creator` §3 pada berkas final; cek G-AUTO yang butuh `project.json` dan tidak punya input di jalur ini dilaporkan **TIDAK TERUKUR, bukan PASS**.

## §3 Katalog gerbang

Setiap gerbang: apa yang dicek, siapa yang meloloskan. Tidak ada gerbang di luar daftar ini yang boleh dipakai sebagai syarat pindah tahap — bila sebuah skill menyebut "gerbang" lain, itu gerbang internal tahap tersebut, bukan gerbang orchestrator.

| Gerbang | Dicek | Pelolos |
|---|---|---|
| **P0** (map-timeline) | Rencana episode disetujui: judul, tahun jangkar + rentang, 6 jendela, benang, bahasa, register, anggaran jam | Skipper |
| **G0** | Direktori event per negara + bobot D×I×V disetujui; naskah/VO TIDAK dieksekusi sebelum daftar disetujui (juga mengikat script-forge §2, §3.1a dan produksi-vo §12) | Skipper |
| **G1** | Lembar fakta (≥2 sumber independen **atau bertanda SATU SUMBER (rumusan berjarak)**; konflik tertulis; V1–V7 selesai atau dinyatakan TERBUKA dengan alasannya) | Skipper |
| **G2** | Naskah + header register/diksi + audit fakta + lint script-forge + persetujuan Skipper; naskah bersih TTS identik dengan kolom narasi | Skipper (§7.4 script-forge: verdict user mengalahkan metrik) |
| **G-LIMIT** (orchestrator, §6) | Sebelum delegasi tugas generate APA PUN (still, video, voice): kebutuhan (unit × biaya/laju) vs sisa pool per akun/provider — panel Flow dibaca; Muse memakai laju backtest ±3,5–4%/10 dtk/akun; voice memakai kuota masing-masing. Tidak muat = tidak didelegasikan (cicil harian, bukan ganti model — §9.1) | Agen menghitung; Skipper menyetujui rencana belanja |
| **G3** | `shot_plan.json` — lint `rencana_cek.py` lolos; tiap shot punya kelas sumber visual + metode + pengeksekusi; objek `mt` diperiksa mata (map-timeline) | Lint + pemeriksaan mata + **Skipper** |
| **G-ENGINE** (map-timeline) | Tes 90 detik segmen terberat — LULUS ≤1 jam; kuning 1–1,5 jam (pangkas dulu); GAGAL >1,5 jam → hitung ulang, jangan lanjut | Jam terukur + **Skipper** (keputusan pangkas/hitung ulang) |
| **G-VO** | 7 butir (`gvo_cek.py`): 1 kelengkapan & sha256; 2 format seragam; 3 pace dalam pita ±5% dari `target_pace`; 4 durasi total; 5 jeda dua sisi; 6 salah lafal leksikon (MANUAL); 7 uji dengar user (3 unit sampel: awal, klimaks, akhir). **G-VO tidak lolos penuh selama butir 6–7 belum terisi**, sekalipun semua butir otomatis lolos | Butir 1–5: `gvo_cek.py`; butir 6: ASR + manusia; butir 7: telinga user |
| **G-teks** (map-timeline) | Teks rel/panel ditulis story-and-shots di `shot_plan.json`; `sumber_baris` wajib; nama polity cocok daftar 134 polity peta v4; tanggal ticker cocok tanggal rel; teks rel ≤1 baris; tidak ada fakta di teks layar yang tidak ada di baris sumber naskah | Pemeriksaan agen per entri + persetujuan Skipper bersama G3. Cek otomatis BELUM ADA di `rencana_cek.py` — laporkan TIDAK TERUKUR, bukan LOLOS. |
| **G-FOOTAGE** | Setiap shot TERISI atau CELAH-TERPUTUSKAN; paket + dokumen + metadata konsisten (nama berkas, sha, lisensi); gerbang relevansi manusia: kolom `klaim_narasi` + `bukti_terlihat` ditandatangani (nama/peran + tanggal) — kolom kosong = shot belum bisa TERISI | Agen (kriteria §3.2/§4/§5 footage-finder); manusia untuk relevansi + anak tangga 6 (ubah/hapus shot) + `ai.realistis` |
| **G-STILL** (§7.2) [KEPUTUSAN Skipper #17 — diratifikasi 2026-12-09] | Semua still master satu produksi dalam satu lembar kontak per tokoh/adegan, diperiksa melawan sheet/registry, termasuk skala prop (rancangan #20) | Skipper — satu paket, sebelum delegasi video |
| **G-SCRIPT-IN** (video-creator §3) | Naskah TERKUNCI; bahasa ditetapkan; suara VO + keputusan loudness proyek dicatat; hook ≤15 dtk, premis ≤30 dtk | script-forge → video-creator menerima |
| **G-SOUND** (video-creator §3) | VO per unit selesai + pace terukur; paket BGM/SFX lolos audit lisensi + uji dengar tercatat. LOLOS hanya bila paket `pencipta-bgm-sfx` berstatus SELESAI atau keputusan user tertulis "tanpa musik" | `pencipta-bgm-sfx` + tahap VO |
| **G-BIAYA** (video-creator §3) | Gerbang teks + biaya sebelum panggilan berbayar pertama (dan sebelum rencana biaya berubah material): teks final terkunci + rencana biaya tertulis disetujui. G-BIAYA menyamping: wajib sebelum panggilan berbayar pertama di tahap mana pun (video-creator §3). | User menyetujui; skill mencatat |
| **G-AUTO** (video-creator §3) | 0 FAIL pada berkas final: format, durasi, loudness vs keputusan proyek, hening digital, frame hitam, cakupan shot/narasi, subtitle = naskah, timing kartu subtitle, tiga cek teks-layar FAIL (`teks-bocor`, `tabrakan-zona`, `margin-aman`). Di jalur v1, FAIL G-AUTO hanya diperbaiki bila perbaikannya non-generatif (loudnorm, render ulang dari data); selain itu masuk catatan v1. | Mesin (`qc_teks_layar.py`, `qc_aset_ulang.py`, `qc_hening.py`, `qc_all`, `sub_voice_check`, `k9_tools coverage`, `kartu_lint` milik clipper). Untuk map-timeline, `qc_aset_ulang.py` = TIDAK TERUKUR (assembly-and-delivery). |
| **G4** (map-timeline §3.11) | QC v1 tiga lapis (video-analyzer + video-qa + review_kontinuitas) atas layout v6.4 + peta v4 + sinkron panel–timeline–narasi. Tiap cek gagal = TEMUAN; **catatan ≠ lulus** (§8) | QC tiga lapis (mencatat; tidak meluluskan) |
| **G-HUMAN** | Ditonton/dinilai user; pertanyaan dengar/lihat terbuka diajukan SEBELUM meminta persetujuan; persetujuan eksplisit tercatat. Sesudah 2 penolakan: berhenti + laporan iterasi. **Di pipeline ini G-HUMAN = G5** dan hanya dijalankan sesudah G4. | User |
| **G5** (map-timeline) | Video + laporan QC + biaya/jam aktual + cacat tersisa yang disebut jujur + persetujuan Skipper | Skipper |

Gerbang internal tahap (bukan gerbang orchestrator, tetapi mengikat di dalam tahapnya): gerbang masuk §2 script-forge (lembar fakta/story bible); gerbang 0–5 footage-finder; gerbang 0/1/2/3/5 pencipta-bgm-sfx; quality gates story-and-shots; G-LISENSI (ledger lisensi, footage-finder handoff).

## §4 Kontrak handoff — tanpa improvisasi

1. **Hanya keluaran TERKUNCI yang berpindah.** Tahap hilir membaca berkas keluaran tahap hulu apa adanya; ia tidak menebak, menambal, atau menulis ulang isinya. Bila berkas hulu tidak ada / tidak lolos gerbangnya, tahap hilir TIDAK dibuka.
2. **ID baris adalah kontrak.** ID `S<nn>` (narasi) / `D<nn>` (dialog) dari script-forge dipakai semua tahap hilir (vo-manifest `id_baris`, cue BGM/SFX berjangkar ID baris, subtitle, shot plan). `Est. dtk = kata ÷ tempo`. Naskah bersih TTS identik dengan kolom narasi.
3. **Satu penggaris waktu.** `vo-manifest.json` adalah SATU-SATUNYA penggaris waktu untuk tahap hilir — tidak ada tahap hilir yang menghitung ulang timing; semuanya membaca manifest. Durasi terukur dari WAV nyata menggantikan estimasi di shot list sebelum frame dirender.
4. **Shot plan adalah satu-satunya dokumen yang dibaca saat produksi berjalan** (map-timeline §2). Setiap keputusan per shot harus tertulis di sana. Rencana tanpa metode di shot mana pun = tidak lengkap. Untuk map-timeline: rencana WAJIB membawa `"format": "map-timeline"` di tingkat atas.
5. **Perubahan sesudah terkunci hanya lewat pengulangan penuh.** Naskah yang sudah TERKUNCI hanya diubah lewat pengulangan §7 script-forge penuh; gerbang yang sudah lolos tidak dibuka ulang diam-diam. Deviasi apa pun dicatat bernomor di log + `production.json` dan diajukan ke user sebagai butir nilai di G-HUMAN (produksi-vo §8).
6. **Teks layar bukan handoff naskah.** Teks non-narasi (teks rel/panel map-timeline) pemiliknya story-and-shots di `shot_plan.json`; naskah hanya memuat kata-kata yang diucapkan.
7. **Tidak ada unggahan tanpa perintah.** Berhenti di paket review (video-creator A8); unggahan/publikasi hanya atas perintah eksplisit Skipper (§10).

## §5 Template — dari story-and-shots, bukan dari pool

1. **Story-and-shots dulu, template kemudian** (rancangan #7). Story-and-shots juga mengeluarkan SARAN gaya visual / template yang disarankan — dasarnya literatur dan analisis referensi dari tahap sebelumnya (rancangan #18). Saran inilah yang kemudian dikunci menjadi template produksi.
2. **Template terbukti** (boleh dipakai ulang sebagai konfigurasi awal untuk script sejenis):

| Template | Bukti | Skill penggerak |
|---|---|---|
| DOKUMENTER | Peraliya (v2 final, −16,14 LUFS) | `video-creator` Lane A + `footage-finder` |
| STICKMAN | Oscar Darmawan (sheet v4 terkunci) | `stickman-by-richy` (di luar bundel ini — lihat §11) |
| MAP-TIMELINE (engine) | Pilot 1204 (naskah v3.2 G2 LOLOS, VO v3.2 disetujui) | `map-timeline` — kode merakit piksel+audio |
| EXPLAINER-KODE (engine) [T] | Belum ada produksi; hanya 2 film contoh di `explainer-kode/contoh/` (2026-12-11) | `explainer-kode` — dokumenter 16:9 ala channel explainer besar, gaya `peta-data` atau `case-file`, kode merakit piksel+audio |

3. **Template engine map-timeline:** kode merakit piksel + audio; agen menulis/mengedit data + membaca laporan QC, bukan merakit video manual (keputusan Opus engine 2026-12-08). Sumber kebenaran: **`project.json` / `shot_plan.json` / `assets.json` + `format/v6.4.json`** (skema dari konsultasi Opus engine; map-timeline SKILL.md sendiri hanya menyebut `shot_plan.json`, `vo-manifest.json`, `format/v6.4.json`, dan `assets.json` sebagai tempat `onset_s` — lihat §11). Renderer v4 TERKUNCI = Python/PIL + proyeksi Robinson hand-coded, tanpa D3/Leaflet/tile, tanpa server; mesin frame memadukan lapisan render per frame pada 30 fps; GeoJSON tidak diproyeksikan ulang per frame; BUKAN video generatif — nol kredit AI video.
3a. **Template engine explainer-kode [T]:** seperti map-timeline, kode merakit piksel + audio dari `plan.json` (kontrak: `explainer-kode/references/kontrak-plan.md`); durasi adegan hanya dari `vo-manifest.json` lewat `align.py`. Satu film = satu gaya (explainer-kode L2). Masih [T]: bukan "template terbukti" sampai satu produksi lolos G5; dipilih di tahap 3 bila naskah berbentuk ekspositori/kasus dan visualnya grafis (peta, angka, bukti), bukan footage.
4. **Template baru** lahir dari produksi berikutnya dan ditambahkan sebagai berkas baru tanpa operasi ke inti (rancangan #14). Template tidak pernah dirancang dari pool lalu diuji (rancangan #8).

## §6 Limit controlling — SEBELUM delegasi, pool-wide

Sumber: rancangan #10 + perluasan Skipper 2026-12-06. Gerbang anggaran ada dan letaknya SEBELUM delegasi tugas.

1. **Cek dulu, delegasi kemudian.** Untuk tool yang limitnya TERLIHAT (panel kredit Flow): wajib cek panel dan hitung muat/tidak sebelum tugas didelegasikan. Untuk tool yang limitnya TIDAK terlihat (video bawaan Muse — tidak ada panel sisa): kendalinya memakai laju konsumsi hasil BACKTEST yang sudah diketahui — **±3,5–4% limit mingguan Free per generate 10 detik per akun** (baseline Perahu Kertas) — dianggarkan kumulatif per akun dan berhenti di anggaran.
2. **Seluruh pool.** Pengecekan limit berlaku untuk SELURUH pool, bukan hanya generator video Gemini dan Muse — termasuk model provider lain untuk video dan untuk voice (kuota/panel/laju backtest masing-masing).
3. **Bukan opsi:** model LOKAL (WanGP/FreeVideo/FramePack di PC) BUKAN opsi di skill ini — Skipper mempertimbangkannya nanti; jangan ditawarkan atau dimasukkan pool. Kling DIKECUALIKAN — tidak punya kredit.
4. **Pencatatan:** catat tiap generate (attempt, model, kredit Flow, durasi/hasil) di `log-usage.md` per proyek (map-timeline L11). Untuk judul Gemini: catat kredit per akun (akun mana membuat shot apa, saldo sebelum/sesudah) — akun hanya dompet kredit dan sesi, bukan pembawa kontinuitas (rancangan #22). `log-usage.md` = log generate (map-timeline L11); `production-log.md` = log render/rakit (video-creator). Keduanya wajib; jangan digabung diam-diam. Akun dicatat dengan **alias** (A1…A5), tidak pernah email/kata sandi. Kredensial hanya di Secure Vault; login/OAuth/CAPTCHA dikerjakan Skipper (video-creator §2 butir 7).

## §7 Doktrin konsistensi

Sumber: rancangan #19–#22, studi konsistensi 2026-12-06, doktrin produksi.

1. **Tidak ada model yang menjamin konsistensi; konsistensi = suplai ulang anchor visual yang sama tiap shot.** [USUL #19 — menunggu ratifikasi] Rute terkuat = image-first: sheet karakter terkunci → image-editing model susun still adegan DISETUJUI → I2V. Still master adegan: tokoh SUDAH di dalam adegan, skala & cahaya adegan, kontak fisik dengan tanah — inilah start frame-nya. Identitas diverifikasi di still (murah/gratis) SEBELUM belanja gerak.
2. **Gerbang still murah, gerbang video mahal** [KEPUTUSAN Skipper #17 — diratifikasi 2026-12-09]: semua still master satu produksi dibuat lebih dulu (gambar Gemini 0 kredit), disusun jadi lembar kontak per tokoh/adegan, diperiksa melawan sheet/registry, lalu diajukan ke Skipper sebagai SATU paket persetujuan SEBELUM delegasi video apa pun. Gerbang video hanya dibuka sesudah still lulus.
3. **Sheet terpisah per sudut** [9d — studi literatur konsistensi 2026-12-06]: pak master berupa gambar TERPISAH per sudut — depan, ¾, profil, belakang, full-body, close-up wajah; satu sudut per berkas, latar bersih, cahaya datar netral. Sheet gabungan hanya untuk referensi manusia/desain.
4. **Rantai last-frame→first-frame maks 2 tautan; re-anchor tiap ganti adegan** [Studi konsistensi 2026-12-06]. Di dalam adegan maks 2 sambungan; ganti adegan = potong keras ke still jangkar baru. Deskripsi verbatim beku = perlu, tidak cukup. Seed TIDAK menjamin identitas.
5. **Satu model per kelompok tokoh + blok beku verbatim** [USUL #19 — menunggu ratifikasi] tetap sebagai pengali. Tokoh dirujuk dengan deskriptor pendek yang kata-katanya IDENTIK di setiap prompt; pisahkan LOCK (identitas) vs VARY (aksi/kamera/cahaya). Banyak tokoh: ikat slot spasial (kiri/kanan kamera) atau shot terpisah. Untuk I2V (Flow/Omni): gambar membawa identitas; prompt hanya membawa gerak/kamera/aksi — **jangan mengulang deskripsi penampilan** (rancangan 9c). Blok tokoh beku verbatim berlaku sebagai pembawa estafet Muse dan deskriptor pendek identik, bukan deskripsi penampilan panjang.
6. **Protokol estafet antar akun (judul Gemini)** [Rancangan #22; sebar antar akun = KEPUTUSAN #20]: still master yang disetujui adalah jangkar — berkas yang SAMA diunggah sebagai start frame di akun mana pun; setelan identik di semua akun (model sama, mode sama, durasi diverifikasi eksplisit, rasio sama); blok prompt verbatim disalin persis (yang berubah hanya baris aksi per shot plan, tanpa parafrase antar sesi/akun); QC diukur melawan MASTER terkunci, bukan melawan keluaran akun sebelumnya. Proyek Flow per akun TIDAK dijadikan pembawa kontinuitas — pembawanya adalah brief + berkas di folder produksi. Untuk estafet Muse: teks keadaan-akhir + JPG frame terakhir + blok tokoh beku + still master Nano Banana sebagai benih shot pertama.
7. **Pengecualian map-timeline** [KEPUTUSAN Skipper 2026-12-08]: ketidakkonsistenan karakter antar still panel DILONGGARKAN (tiap panel adegan berbeda; bukan cacat) — keputusan Skipper 2026-12-08. Aturan tanpa-wajah tetap berlaku untuk gambar AI (tokoh dari belakang/jauh/siluet); artefak sejarah boleh berwajah (potret Temujin 1278, keputusan Opus 5–9 #9.6, disetujui Skipper).

## §8 Doktrin QC — v1 dulu, catatan bukan lulus

Sumber: rancangan #13 + #23; video-qa; review_kontinuitas; map-timeline §3.11.

0. **Doktrin v1 mengalahkan loop per shot di skill fondasi untuk SEMUA judul** (bukan hanya map-timeline). Loop regenerate video-qa/review_kontinuitas hanya sah di dua tempat: (a) gerbang still G-STILL (murah, pra-video); (b) revisi tertarget sesudah G5, per butir catatan. Di G4, vonis PERBAIKI/GAGAL/fix/cut hanya ditulis ke catatan v1.

1. **Alur v1 (KEPUTUSAN Skipper 2026-12-06):** pemeriksaan di AKHIR, sesudah film terakit penuh. Setiap shot digenerate SEBISA MUNGKIN 1 KALI, lalu dirakit APA ADANYA menjadi versi pertama (v1). Kowalski mengecek v1 tetapi TIDAK me-regenerate apa pun dulu — semua bagian yang perlu revisi DICATAT lengkap. Skipper ikut mengecek v1 dengan berbekal catatan Kowalski. Regenerasi/revisi hanya sesudah peninjauan bersama itu, terarah ke butir catatan — tujuannya MENGIRIT token/kredit generatif. (Menggeser model lama "gerbang per shot sebelum lanjut".)
2. **Peninjauan v1 memakai `video-analyzer`** (rancangan #23) sebagai salah satu dari tiga lapis G4, bersama `video-qa` dan `review_kontinuitas`. Ketiganya sepakat: G4 = catatan saja. Untuk judul non-map-timeline, lapis video-analyzer di G4 berjalan dalam **mode banding** terhadap `pita-acuan-<kanal>.json` dari tahap 0 (perintah Skipper #23); mode QC karya sendiri di luar map-timeline belum ada di skill fondasi — status [T].
3. **Catatan QC ≠ LULUS.** Cacat yang ditulis di catatan QC adalah FAIL/GAGAL sampai diperbaiki — atau user/Skipper menerimanya secara eksplisit, dicatat sebagai **keputusan user, bukan lulus QC**. Jangan pernah menulis cacat lalu menandai klip SHIP/LULUS.
4. **Uji klaim mendahului QC teknis** (video-creator §3): satu kalimat klaim per shot; klaim tidak terbukti atau gambar tidak wajar secara internal = GAGAL, bukan catatan. Gerak subjek I2V wajib searah hadap (hidung memimpin; ekor-dulu = GAGAL; flip horizontal tidak memperbaiki gerak mundur).
5. **Tiga gerbang pelengkap (review_kontinuitas):** audit piksel mengukur WARNA dan mood; gerbang konsistensi mengukur IDENTITAS tokoh utama terhadap sheet terkunci; review kontinuitas mengukur apakah isi gambar MASUK AKAL untuk adegannya. Ketiganya saling melengkapi, bukan menggantikan satu sama lain. Setiap kegagalan baru yang tertangkap harus melahirkan kunci di hulu (keputusan scene plan / panel lineup / blok kunci prompt), bukan sekadar item cek baru.
6. Berlaku saat revisi tertarget sesudah G5: **Cacat LENGKET:** kelas cacat yang muncul lagi pada generate ulang berapa pun kunci diperketat — jangan ulang lemparan yang sama dan jangan andalkan patch piksel buta; DESAIN ULANG shot untuk menghilangkan permukaan gagal.
7. Berlaku saat revisi tertarget sesudah G5: **Dua strike lalu replan (video-qa):** klip gagal dua kali berarti masalahnya di shot, bukan prompt — sederhanakan, pendekkan, ganti ke image-to-video, atau potong. Perbaikan: tepat satu variabel per fix.

## §9 Satu video = satu model; suara; VO; subtitle

1. **SATU VIDEO = SATU MODEL** (KEPUTUSAN Skipper 2026-12-06, rancangan #21 — menggantikan bentuk hybrid di dalam film). Gemini dan Muse memproses JUDUL YANG BERBEDA; hybrid hanya di tingkat slate/portofolio produksi, tidak pernah di dalam satu film. Di dalam satu judul, model boleh disebar antar akun (Gemini) atau antar agen (estafet Muse).
2. **Satu tokoh, satu suara, dari awal sampai akhir** (rancangan #12). Mau semua dari 1 provider atau berbeda-beda antar tokoh, tidak masalah. Narator terkunci per seri: **Helio (Shortwave TTS) = suara clipper kanonik**. Suara tokoh dari pool ElevenLabs / Fish Audio / Cartesia (rancangan #19) — kunci per tokoh, cek kuota sebelum delegasi (§6).
3. **VO dibuat terpisah** — sesudah naskah TERKUNCI (produksi-vo §1), mengikuti shot list estimasi; durasi terukur dari WAV menggantikan estimasi di shot plan (tahap 6b) sebelum frame dirender. VO adalah jam induk timing hilir (§4 butir 3).
4. **Subtitle wajib tiap video.** Map-timeline: burn-in TERKUNCI (band 97 px bagian bingkai v6.4); SRT/VTT tetap dihasilkan sebagai pendamping. Batas subtitle **map-timeline** (video-creator §4): maks 42 karakter/baris, 2 baris/cue, ≤20 karakter/detik, durasi cue 1,0–7 dtk. Batas **umum**: 42 karakter/baris kartu, ditambatkan ke jeda nyata (video-creator §2 butir 2).
5. **Loudness mengikuti keputusan proyek di G-SCRIPT-IN** (video-creator mengonsumsi, tidak menetapkan). Nilai terkunci per template: map-timeline **−16 LUFS ±0,5, true peak ≤−1,0 dBTP** (target sebelum encode −1,5) — keputusan Opus 5–9 #6, disetujui Skipper 2026-12-09. Clipper K1–K8 −18 LUFS / TP −3,5; Juliane −16 LUFS / TP −1,5 (video-creator §2 butir 3). Kartu kredit penutup = standar tetap semua produksi (disusun dari ledger; produksi tanpa kartu kredit = paket belum lengkap di G5 (G-HUMAN)).

## §10 Aturan mengikat

1. **Vonis mata/telinga Skipper mengalahkan semua audit** (script-forge §7.4, map-timeline L10). Override dicatat sebagai keputusan user, bukan pengukuran.
2. **Jangan publish/upload tanpa perintah eksplisit Skipper** (map-timeline L9; video-creator A8 berhenti di paket review).
3. **Kredensial mentah TIDAK PERNAH di chat, memory, atau file biasa — Secure Vault saja.** Jangan minta password di chat. (Aturan berdiri proyek.)
4. **Teknik boleh menyusun ulang fakta, tidak boleh mengubahnya** (map-timeline L6). Tanggal ditulis jujur; dialog karangan dilarang (kutipan bersumber saja, sitasi di layar); ilustrasi hasil generate dilabeli "AI generated" di layar.
5. **Peta hanya dari data geografi akurat** (bukan sketsa); batas perkiraan wajib garis putus-putus + label. (Map-timeline L6; review_kontinuitas cek map-timeline.)

## §11 Dependensi & ketidaksesuaian yang diketahui

Daftar lengkap 14 skill fondasi (nama, versi, jalur asli, peran): `references/daftar-skill.md`.

**Ketidaksesuaian yang diketahui — dicatat di sini supaya orchestrator tidak mengulanginya sebagai fakta:**

1. **Versi:** 11 dari 14 skill tidak punya berkas VERSION (hanya map-timeline 0.1.0, script-forge 2.3.2, produksi-vo 0.2.0, video-analyzer 3.9.1 yang berversi; footage-finder v0.5 hanya di header SKILL.md). Orchestrator tidak mengasumsikan nomor versi untuk yang tidak berversi.
2. **produksi-vo:** berkas VERSION 0.2.0, isi SKILL.md sudah menyebut v0.3.0 (§12). Pakai isi SKILL.md sebagai acuan; selisih ini dicatat, bukan diselesaikan diam-diam.
3. **True peak map-timeline:** `pencipta-bgm-sfx` §12 masih menulis TIDAK JELAS (menunggu Skipper), sementara keputusan Opus 5–9 #6 (disetujui Skipper 2026-12-09) menetapkan **≤−1,0 dBTP, target sebelum encode −1,5**. Nilai yang diputuskan yang berlaku (§9 butir 5); teks `pencipta-bgm-sfx` §12 kedaluwarsa pada poin ini.
4. **Angka pilot di map-timeline SKILL.md kedaluwarsa:** masih menulis 117 event / 48 negara (§0 L5, §6). Angka G0 yang berlaku: **198 event (197 masuk), 68 negara, 23 dinarasikan + 174 timeline-only** (seleksi Skipper 2026-12-08 18:14; `direktori-event.md`).
5. **Skema sumber kebenaran engine** (project.json / shot_plan.json / assets.json + format/v6.4.json) berasal dari konsultasi Opus engine 2026-12-08, BUKAN dari map-timeline SKILL.md — SKILL.md hanya menyebut `shot_plan.json`, `vo-manifest.json`, `format/v6.4.json`, dan `assets.json` (untuk `onset_s`). Orchestrator memakai skema Opus; bila map-timeline SKILL.md diperbarui, selaraskan.
6. **Catatan footage-finder §14** tentang 21 kemunculan "full-screen" di `shot_plan.json` adalah kondisi SEBELUM tulis ulang shot plan v2 (2026-12-08 20:36, lalu regenerasi 2026-12-09 06:53, lint LOLOS 0 pelanggaran). Orchestrator memakai shot plan v2.
7. **Di luar bundel ini** (dirujuk rancangan §24, tidak diatur orchestrator ini): `audio-analyzer`, `script-analyzer`, `new-video`, `captions-overlay`. `casting-suara`, `character-consistency`, `muse_agent_video_relay`, dan `stickman-by-richy` kini diatur di tabel §2 (baris 5c–5f). Bila produksi memakai skill di luar bundel, aturan main mereka tetap berlaku di tahapnya masing-masing; orchestrator tidak menduplikasi isinya.
8. **Anggaran jam map-timeline** (maks 12 jam/video, L8) DALAM REVISI — jangan pakai angka baru sebelum dihitung (map-timeline §0 L8).
9. **Aturan basi di skill fondasi (map-timeline):** sampai skill-skill itu diselaraskan, cek G4/G-teks memakai map-timeline §0/§4/§8 (urutan kebenaran map-timeline §2); butir basi TIDAK dipakai sebagai GAGAL. Pemilik lensa Joos: [usul — lapis video-analyzer (1)/(7)] menunggu penetapan Skipper.

   | Skill fondasi | Teks basi | Yang berlaku (map-timeline) |
   |---|---|---|
   | video-qa (sinkron panel), video-analyzer (mode QC map-timeline), video-creator §3 butir 5 | "teks panel = baris narasi dari naskah ATAU kutipan" | Kartu fakta ≤120 karakter/≤4 baris, tanpa urutan 6+ kata yang sama dengan baris terucap. Panel yang benar akan divonis GAGAL. |
   | video-qa, review_kontinuitas ("Legend honesty"), video-creator §4 | "batas perkiraan = garis putus oranye sesuai legenda" | Entri "Approx. border" dihapus (#10) |
   | video-qa, review_kontinuitas, video-analyzer, story-and-shots | marker lampau / kilasan / panel pindah "belum diputuskan, bukan gerbang" | Sudah diputuskan (#3, #7) |
   | story-and-shots, script-forge §3.1a | G-teks "teks rel ≤2 baris"; "isi panel menunggu Skipper" | ≤1 baris, ≤176 px; kartu fakta |
   | video-qa | lensa retensi Joos "Owner: UNCLEAR" | Belum ditetapkan; orchestrator harus menunjuk pemilik atau menanyakannya |
10. **`map-timeline/references/orkestrator.md` kedaluwarsa** pada: pemilik fase 0, G-SOUND, render-video sebagai perakit, render final sesudah G4. Untuk urutan dan kontrak antar skill, **redoctrine-video yang berlaku**; berkas itu perlu diselaraskan atau dipangkas menjadi rujukan ke skill ini.
11. **Dependensi amandemen skill fondasi:** (a) story-and-shots — `catatan_rencana.saran_template` di `shot_plan.json` (WAJIB, §2 baris 3) belum didefinisikan sebagai keluaran; (b) script-forge — aturan adegan §1 butir 2 (lima unsur + pemetaan tipe DIALOG/SOUNDBITE/NARASI) belum ada di v2.3.2; sampai dimuat, orchestrator memeriksanya sebagai butir G2 tambahan.

## §12 Cara menjalankan produksi (checklist)

1. P0/G0: rencana episode + direktori event disetujui Skipper — jangan eksekusi naskah/VO sebelumnya.
2. G1: lembar fakta (≥2 sumber/fakta atau bertanda SATU SUMBER (rumusan berjarak); konflik tertulis).
3. G2: naskah TERKUNCI via script-forge (lint + ukur + persetujuan Skipper).
4. G3 + G-teks: story-and-shots menulis `shot_plan.json` (lint lolos) + teks rel/panel (`sumber_baris` wajib).
5. Kunci template (dari hasil story-and-shots) + strategi tool; cek limit pool SEBELUM delegasi (§6).
6. G-FOOTAGE: footage-finder mengisi tiap shot (atau celah terputuskan tertulis + relevansi ditandatangani manusia); still generate via nano-banana-artwork atas brief tertulis, lolos cek fakta per still. Untuk judul generatif: still master lolos **G-STILL** (Skipper, satu paket) sebelum generate video (tahap 5c–5e).
7. G-VO: produksi-vo merekam + `gvo_cek.py` + uji dengar Skipper (butir 6–7 wajib terisi).
8. BGM/SFX: pencipta-bgm-sfx sampai Gerbang 5 + uji dengar.
9. Produksi: video-creator Lane A (G-SCRIPT-IN → G-FOOTAGE → G-SOUND → G-AUTO) + assembly-and-delivery (gerbang pra-rakit; master + credit card). G-BIAYA menyamping: wajib sebelum panggilan berbayar pertama di tahap mana pun (video-creator §3).
10. G4: QC v1 tiga lapis — catatan lengkap, TANPA regenerate.
11. G5: Skipper meninjau v1 → revisi tertarget per butir catatan → v1.1 → G5 ulang bila perlu.
12. Selesai hanya bila G5 lolos. Tidak ada unggahan tanpa perintah Skipper.
