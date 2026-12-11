# Lane B — Rakitan umum dari klip jadi

Jalur ringkas `video-creator` untuk video yang bahannya **klip yang sudah jadi**: hasil generate AI (lokal/cloud), rekaman sendiri, atau klip stok yang dipilih untuk produksi ini. Tidak ada naskah script-forge dan tidak ada rencana shot dari niat visual — yang ada adalah daftar urutan.

**Status: [T] — belum ada produksi pembuktian.** Lane B tidak mewarisi bukti Lane A; jangan meminjam angkanya.

## 1. Masukan & gerbang pengganti

| Lane A | Lane B |
|---|---|
| Naskah TERKUNCI (G-SCRIPT-IN) | **Daftar urutan beku**: daftar klip berurutan + satu baris maksud per klip + teks VO final per segmen (teks VO tetap satu sumber kanon untuk subtitle) |
| Paket footage-finder (G-FOOTAGE) | **Pemeriksaan lisensi per klip**: setiap klip masuk ledger proyek (sumber, lisensi, sha256) sebelum dirakit; klip generate AI dicatat alat + tanggalnya dan dinilai realistis/tidak oleh manusia (aturan pengungkapan proyek berlaku); klip tanpa asal jelas tidak dipakai |
| Paket pencipta-bgm-sfx (G-SOUND) | Sama persis dengan Lane A (SKILL §3 G-SOUND): bed/SFX dari paket `pencipta-bgm-sfx` berstatus SELESAI, atau keputusan user tertulis "tanpa musik"; **selain itu status = `PLACEHOLDER` dan menahan status final** — TIDAK ada celah bed pengganti di Lane B: final yang bed-nya hanya room tone sintetis berstatus PLACEHOLDER, bukan lolos (perbaikan tahap 3 Sonnet P5, 2026-12-03 — frasa lama "atau bed tier-1 tercatat" dicabut karena bertentangan dengan SKILL §3); VO per segmen diukur pace-nya seperti Lane A |

Folder produksi mengikuti pola yang sama (`production.json`, `production-log.md`, ledger, review sheet) — kerapian tidak turun hanya karena jalurnya ringkas.

## 2. Langkah

1. **Inventaris & probe.** Setiap klip di-probe (resolusi, fps, durasi, codec, ada/tidak audio). Klip yang rusak atau tanpa provenance jelas dikeluarkan di sini, bukan di tengah rakit.
2. **Normalisasi.** Seragamkan ke spesifikasi proyek (bawaan 1920×1080, 30 fps, H.264): skala/crop/pad per klip dicatat pilihannya; fps diseragamkan; level audio bawaan klip diturunkan/dibuang kecuali memang bagian dari desain suara (keputusan tertulis — audio bawaan generate sering berisi musik/ucapan tak terduga; **dengar setiap klip**, jangan mengasumsikan senyap).
3. **Urutan & transisi.** Rakit sesuai daftar urutan beku. Transisi sederhana saja: potong keras sebagai bawaan; dissolve pendek (≤ 0,5 dtk) hanya di pergantian bab/mood. Tidak ada transisi dekoratif berlapis di jalur ini.
4. **VO & suara.** VO dibuat terpisah per segmen, diukur, di-mux di atas bed dengan ducking (hukum skill §2.1/§2.3 — angka loudness tetap keputusan proyek tercatat).
5. **Subtitle.** Wajib, aturan penuh hukum §2.2: teks dari teks VO kanon, jangkar jeda, ≤ 42 karakter, penanda penutur terhitung. Keluaran SRT/VTT; burn-in lintasan terpisah seperti Lane A bila diminta.
6. **QC & paket.** G-AUTO + paket review persis `qc-dan-paket-review.md` (cakupan shot diganti cakupan daftar urutan: setiap klip daftar muncul sekali, durasi total = jumlah segmen ± transisi).
7. **Berhenti di G-HUMAN.** Sama seperti Lane A.

## 3. Batas Lane B

- Klip yang perlu dicari/dipilih dari arsip atau stok dalam jumlah terstruktur per shot → itu pekerjaan `footage-finder` lalu Lane A, bukan Lane B.
- Materi campaign TikTok, stickman, dan faceless shorts → skill pemiliknya (peta rute SKILL.md §1), bukan Lane B.
- Komposisi yang digerakkan kode per frame (animasi parametrik, data-driven) → `remotion-video`/`hyperframes`.
- Revisi sesudah penolakan G-HUMAN mengikuti pola yang sama: ubah data (daftar urutan/normalisasi), render ulang, maks 2 penolakan lalu berhenti + laporan.
