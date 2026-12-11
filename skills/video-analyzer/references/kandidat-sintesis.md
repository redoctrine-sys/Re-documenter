# Kandidat Sintesis — Video Analyzer

Daftar kandidat open-source untuk memperkuat pipeline `video-analyzer`.
Disusun 2026-12-02 dari pencarian web/GitHub; lisensi dan isi dicek
sekilas lewat teks mentah (raw GitHub / GitHub API) — **read-only**:
tidak ada repo yang di-clone, diinstal, atau dieksekusi.

**Status entri: per entri — video-breakdown dan Mharis DISERAP v2;
dmazumdar186 dan mikefutia DISADUR v3 (izin Owner 2026-12-02);
insta-reel-research masih calon.** Adopsi selalu berupa metode yang
ditulis ulang, mengikuti aturan rumah: repo pihak ketiga adalah
teks bacaan, bukan kode untuk dijalankan.

## Sudah diserap (donor)

| Donor | Sumber | Yang diserap |
|---|---|---|
| video-scene-deconstructor | Skill lokal pemilik (dari tmh7387; foldernya tidak diterbitkan di repo ini) | 7 blok bedah visual per adegan + format prompt rekreasi per platform |
| Format berlapis A1 / story-analysis-core v1.1 | Proyek storyline creator (skill asli hanya di Project Claude); direkonstruksi dari file analisis internal pemilik (bedah-mendalam-*.md, shot-list-*.md; tidak diterbitkan di repo ini) | Lapis storyline · naskah · dialog · voice/audio · art/visual; label bukti `[TERBUKTI-*]`/`[INFERENSI]`/`[TIDAK TERBACA]`/`[BP]`; 1 file per video; bagian "Celah & yang tidak bisa diputuskan" |
| video-breakdown (naticorrea-03, MIT) | https://github.com/naticorrea-03/claude-code-skills | **DISERAP v2 (2026-12-02):** lapisan breakdown — peta frame→waktu `times.txt` (pts_time) + metrik pacing terhitung `pacing.txt` (jumlah cut, cut pertama, jeda rata-rata/median, flag slow-open/static/very-fast/single-shot). Metode ditulis ulang di `references/breakdown-pacing.md`; tidak ada kode disalin |
| video-analyze (Mharis-code, MIT) | https://github.com/Mharis-code/videoanalyzer | **DISERAP v2 (2026-12-02):** lapisan pola & pelaporan — taksonomi kategori hook + template madlib, mekanik & kekuatan CTA, pattern interrupt, intisari format & sudut (angle), replication playbook. Kerangka ditulis ulang di `references/pola-hook-cta.md`; tidak ada teks/kode disalin |
| youtube-video-analyzer (dmazumdar186) | https://github.com/dmazumdar186/deb-antigravity-claude-workspace | **DISADUR v3 (2026-12-02, izin Owner untuk lisensi abu-abu):** lapisan video panjang — salinan 360p, dedup dhash (Hamming < 6), grid tiling, dry-run dua tingkat, profil kreator. Metode ditulis ulang di `references/video-panjang.md`; tidak ada kode disalin/dijalankan |
| claude-vision (mikefutia) | https://github.com/mikefutia/claude-vision | **DISADUR v3 (2026-12-02, izin Owner untuk lisensi abu-abu):** cross-check gerak Gemini-native (Tahap 3.5) + pagar anti-karang; timestamp model diperlakukan indikatif, ketidaksepakatan dicatat di Celah. Protokol ditulis ulang di `references/cross-check-gemini.md`; tidak ada kode disalin/dijalankan |

## Calon skill (pipeline analisis video)

### 1. Mharis-code/videoanalyzer — skill `video-analyze`
- **URL:** https://github.com/Mharis-code/videoanalyzer
- **Lisensi:** MIT (terverifikasi dari file LICENSE, cek 2026-12-02)
- **Isi:** Pipeline URL → laporan intelijen konten: yt-dlp download,
  ekstraksi frame ffmpeg, transkrip dari caption atau Whisper API
  (Groq/OpenAI) sebagai fallback. Laporan: format breakdown, topic &
  angle, hook analysis + template madlib hook, struktur storytelling
  bertimestamp, CTA analysis, visual notes, replication playbook.
- **Kontribusi unik untuk presisi:** struktur hook/CTA paling lengkap
  di antara calon (termasuk template hook yang bisa dipakai ulang) dan
  kerangka "replication playbook" — penguat lapis (7) Hook & CTA.
- **Status:** DISERAP v2 (2026-12-02) — lihat tabel donor di atas.

### 2. naticorrea-03/claude-code-skills — skill `video-breakdown`
- **URL:** https://github.com/naticorrea-03/claude-code-skills/blob/HEAD/skills/video-breakdown/SKILL.md
- **Lisensi:** MIT (terverifikasi via GitHub API, cek 2026-12-02)
- **Isi:** yt-dlp + ffmpeg saja, semua lokal. Frame di-rip di setiap
  scene change (fallback sampling interval untuk talking-head, cap
  ±80 frame), transkrip dari caption; fallback whisper.cpp lokal
  (tanpa API key) bila tanpa caption. Output per video: `frames/`,
  `times.txt` (peta frame→pts_time), `transcript.txt`, `pacing.txt`,
  `meta.txt`.
- **Kontribusi unik untuk presisi:** `times.txt` — peta frame→timestamp
  dari pts_time ffmpeg (jantung aturan "timestamp dari tool"), dan
  `pacing.txt` — metrik ritme potongan (jumlah cut, cut pertama,
  rata-rata jeda cut, flag slow-open/static/fast) yang dihitung, bukan
  dikesankan. Penguat Tahap 1 + Angka dasar.
- **Status:** DISERAP v2 (2026-12-02) — lihat tabel donor di atas.

### 3. dmazumdar186 — skill `youtube-video-analyzer`
- **URL:** https://github.com/dmazumdar186/deb-antigravity-claude-workspace/blob/HEAD/.claude/skills/youtube-video-analyzer/SKILL.md
- **Lisensi:** BELUM TERVERIFIKASI — repo tidak terjangkau via GitHub
  API saat cek 2026-12-02 (404); isi dikenal dari indeks pencarian.
  Wajib cek lisensi sebelum adopsi apa pun.
- **Isi:** Pipeline PySceneDetect + dedup frame (imagehash) + tiling
  frame ke grid; tiga tier analisis: Claude murah/premium, atau Gemini
  membaca URL YouTube secara native (tanpa ekstraksi frame). Ada mode
  dry-run penuh (pipeline jalan, panggilan AI dilewati) untuk kalibrasi
  biaya/token.
- **Kontribusi unik untuk presisi:** dedup frame nyaris identik dan
  grid tiling = efisiensi budget baca frame untuk video panjang;
  dry-run = estimasi biaya sebelum analisis betulan. Penguat
  Tahap 1 untuk video > 30 menit; plus profil kreator untuk mode
  batch (distilasi pola kanal dari ≥ 3 video).
- **Status:** DISADUR v3 (2026-12-02) atas izin Owner — lihat tabel
  donor di atas. (Repo tetap tidak terjangkau via API; saduran
  didasarkan pada deskripsi publiknya di indeks pencarian.)

### 4. mikefutia/claude-vision — skill `video-analyzer`
- **URL:** https://github.com/mikefutia/claude-vision
- **Lisensi:** README menyatakan MIT, tetapi tidak ada file LICENSE
  (GitHub API: license null, cek 2026-12-02) — perlakukan sebagai
  belum jelas sampai ada LICENSE resmi.
- **Isi:** Video utuh dikirim ke Gemini API (pemahaman video native,
  bukan frame) → laporan markdown: ringkasan, bedah per adegan
  bertimestamp, transkrip audio, detail visual, momen kunci. Punya
  guardrail anti-halusinasi eksplisit (dilarang mengarang narator/
  penutur yang tidak ada).
- **Kontribusi unik untuk presisi:** jalur pembanding "video native"
  (model menonton gerak, bukan menyimpulkan dari still) — berguna
  sebagai cross-check lapis gerak/transisi yang lemah di analisis
  berbasis frame; guardrail anti-karang sejalan dengan aturan presisi
  skill ini.
- **Status:** DISADUR v3 (2026-12-02) atas izin Owner — lihat tabel
  donor di atas.

### 5. dawoodabdullah010/insta-reel-research — skill `reel`
- **URL:** https://github.com/dawoodabdullah010/insta-reel-research
- **Lisensi:** MIT (terverifikasi dari file LICENSE, cek 2026-12-02)
- **Isi:** Khusus video pendek (Reel/TikTok/Shorts/X): download →
  probe → deteksi cut → 1 frame per cut → ekstrak audio → transkrip
  faster-whisper lokal → video & audio sumber DIHAPUS setelah
  ekstraksi. Output: tabel shot-by-shot (waktu, durasi, lokasi,
  teks di layar, isi frame), naskah caption terbakar berurutan,
  statistik editing.
- **Kontribusi unik untuk presisi:** disiplin "satu frame per cut"
  untuk format pendek dan tabel shot terstruktur dengan kolom teks
  layar — calon penguat mode video pendek di Tahap 1 + lapis (6);
  pola hapus-setelah-ekstrak relevan untuk hygiene file (catatan:
  perilaku auto-fire skill ini TIDAK ikut diserap — pemicu skill kita
  tetap atas permintaan user).
- **Status:** calon sintesis — belum diadopsi.

## Calon tool presisi (non-skill, dipakai pipeline)

| Tool | URL | Lisensi | Peran presisi |
|---|---|---|---|
| PySceneDetect | https://github.com/Breakthrough/PySceneDetect | BSD-3-Clause (terverifikasi) | Deteksi adegan content-aware; daftar adegan + timecode presisi (Tahap 1, preferensi pertama) |
| ffmpeg / ffprobe | https://ffmpeg.org | LGPL-2.1+ (komponen GPL opsional mengubah build jadi GPL) | Scene-select + pts_time, loudness ebur128, silencedetect, astats, ekstraksi frame/audio (Tahap 0–3) |
| faster-whisper | https://github.com/SYSTRAN/faster-whisper | MIT (terverifikasi) | ASR cepat dengan timestamp per kata (Tahap 2 fallback) |
| whisper.cpp | https://github.com/ggml-org/whisper.cpp | MIT (terverifikasi) | ASR on-device tanpa API key (Tahap 2 fallback) |
| yt-dlp | https://github.com/yt-dlp/yt-dlp | Unlicense (terverifikasi) | Ingest URL + unduh subtitle VTT manual/auto (Tahap 0 & 2) |
| Tesseract OCR | https://github.com/tesseract-ocr/tesseract | Apache-2.0 (terverifikasi) | Membaca teks terbakar di frame (title card, caption bakar) sebagai bukti `[TERBUKTI-TEKS-LAYAR]` |
| imagehash | https://github.com/JohannesBuchner/imagehash | BSD-2-Clause (terverifikasi) | Dedup frame nyaris identik pada video panjang (Tahap 1) |

## Catatan evaluasi

- Semua calon dievaluasi dari teks (SKILL.md/README/LICENSE) saja.
  Tidak ada kode calon yang dijalankan atau disalin ke skill ini.
- Dua calon (dmazumdar186, mikefutia/claude-vision) lisensinya belum
  bersih — keduanya DISADUR v3 (2026-12-02) setelah Owner menyatakan
  calon berlisensi abu-abu boleh disadur. Saduran = metode ditulis
  ulang dengan kata-kata sendiri; tetap tidak ada kode yang disalin
  atau dijalankan dari kedua repo itu.
- Sintesis yang SUDAH dikerjakan: (1) `pacing.txt` + peta pts_time
  dari video-breakdown — DISERAP v2; (2) hook/CTA madlib +
  replication playbook dari Mharis videoanalyzer — DISERAP v2;
  (3) cross-check Gemini-native dari claude-vision — DISADUR v3;
  (4) dedup + grid tiling + dry-run + profil kreator dari
  youtube-video-analyzer — DISADUR v3. Sisa antrean: hanya
  insta-reel-research sebagai cadangan mode video pendek.
