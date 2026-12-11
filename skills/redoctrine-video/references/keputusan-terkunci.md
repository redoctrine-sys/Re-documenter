# Keputusan terkunci yang dirujuk skill ini

Ringkasan keputusan Skipper bertanggal yang dirujuk SKILL.md sebagai
"rancangan #nn" atau "Opus 5–9 #n". Berkas ini dibuat supaya rujukan itu
tidak menggantung di repo publik. Sumber: kertas kerja rancangan skill
end-to-end (wawancara 2026-12-06), konsultasi Opus engine 2026-12-08, dan
keputusan Opus 5–9 yang disetujui Skipper 2026-12-09.

## 2026-12-06 — wawancara & keputusan rancangan

- **Urutan pipeline TERKUNCI:** (1) analisis video — niche dulu, lalu referensi;
  (2) script & dialog dari niche; (3) template dipilih SESUDAH script;
  (4) pilihan tool diatur LIMIT + KONSISTENSI.
- **#7 — template dari story-and-shots:** story-and-shots dulu, baru template
  terkunci dari hasilnya.
- **#8 — template lahir otomatis** dari rantai hulu (niche → referensi →
  script → story-and-shots); bukan dirancang dari pool lalu diuji.
- **#10 — limit controlling SEBELUM delegasi:** cek panel Flow dan hitung
  muat/tidak sebelum tugas didelegasikan; tool tanpa panel memakai laju
  backtest. Berlaku untuk SELURUH pool (video + voice). Model lokal BUKAN
  opsi; Kling dikecualikan (tidak ada kredit).
- **#12 — satu tokoh, satu suara** dari awal sampai akhir. Narator terkunci
  per seri: Helio (Shortwave TTS).
- **#13 — QC v1:** generate tiap shot sekali → rakit v1 apa adanya → Kowalski
  cek + catat TANPA regenerate → Skipper cek berbekal catatan → revisi
  tertarget. Catatan QC ≠ LULUS.
- **#15 — nama:** "Redoctrine video skill" (id: `redoctrine-video`).
- **#17 — gerbang still:** semua still master dibuat dulu, diperiksa sekaligus
  satu paket, baru video digenerate. **Diratifikasi Skipper 2026-12-09.**
- **#18 — story-and-shots mengeluarkan saran template** dari literatur dan
  analisis referensi.
- **#19 — [USUL, menunggu ratifikasi]** doktrin konsistensi: master frame
  image-first sebagai default; satu model per kelompok tokoh.
- **#20 — still master di Nano Banana, disebar antar akun** bila menghantam
  limit; skala prop adalah butir QC tahap still.
- **#21 — SATU VIDEO = SATU MODEL:** Gemini dan Muse memproses judul berbeda;
  hybrid hanya di tingkat slate/portofolio, tidak pernah di dalam satu film.
- **#22 — protokol estafet antar akun:** still master yang disetujui adalah
  jangkar; setelan identik; blok prompt verbatim; QC melawan master terkunci.
- **#23 — peninjauan v1 memakai video-analyzer** (diamendemen Skipper).
- **#24 — peta rakitan:** skill fondasi per tahap; `muse-google-veo-web`
  USANG — orchestrator membawa referensi Flow/Omni baru.
- **#25 — keluaran analisis niche:** daftar pendek niche berperingkat (Skor
  Peluang + hitung target RPM + status risiko kebijakan) WAJIB disertai daftar
  referensi akun/video per niche. Bentuk skor: modul niche v2 membuang Skor
  Peluang tunggal, ganti gerbang gugur + peringkat 4 dimensi.
- **9c — rute I2V:** gambar membawa identitas; prompt hanya gerak/kamera/aksi.
  Kling DITOLAK (tidak ada kredit).
- **9d — spesifikasi gambar konsistensi:** plat terpisah per sudut; still
  master adegan (tokoh sudah di dalam adegan); identitas diverifikasi di still
  sebelum belanja gerak.

## 2026-12-08 — engine & format map-timeline

- **Konsultasi Opus engine:** bangun engine hibrida — kode merakit piksel +
  audio; agen menulis/mengedit data + membaca laporan QC. Sumber kebenaran:
  `project.json` / `shot_plan.json` / `assets.json` + `format/v6.4.json`.
- **Opus keputusan 1–4:** gerak panel Ken Burns bervariasi; rel melangkah per
  event (44 px/400 ms), tanpa thumbnail, event masa depan disembunyikan;
  story-and-shots pemilik teks rel/panel; sinkron jangkar per baris dari onset
  suara terukur.
- **Map v4 + layout v6.4 terkunci; fps 30;** warna = penjelas border, BUKAN
  legenda; tokoh tanpa potret kontemporer tampil dari belakang/jauh/siluet;
  generate TANPA API.

## 2026-12-09 — keputusan Opus 5–9 (disetujui Skipper)

- **#3 — marker lampau:** 22/14/5 px, ambang 6 event, reset tiap bab;
  k = 1 / 0,45 / 0.
- **#6 — loudness map-timeline:** −16 LUFS ±0,5, true peak ≤−1,0 dBTP
  (target sebelum encode −1,5).
- **#7 — transisi:** kilasan lokasi 0,6 dtk DITOLAK; panel geser + cincin
  denyut DISETUJUI; panel ditahan 12 dtk (jangkar 16 dtk) bila gap ≥16 dtk.
- **#8 — teks panel:** kartu fakta ≤120 karakter, rel tanggal+nama 1 baris
  (≤176 px), judul panel = label rel.
- **#9.6 — artefak boleh berwajah** (potret Temujin 1278); aturan tanpa-wajah
  hanya untuk gambar AI.
- **#10 — legenda 3 baris** (capital/city/battle); entri "Approx. border"
  DIHAPUS; kata "approximate" pindah ke label di peta.
- **Panel artefak:** hanya bila narasi menyebut objek sebagai bukti;
  SH149–151, SH168–169, SH228–230 digabung; SH252 jadi AI still.
