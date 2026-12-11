# Anggaran Jam & Gerbang

Referensi untuk anggaran dan gerbang skill `map-timeline`. Semua angka jam di bawah adalah **anggaran rencana pilot** (2026-12-07) — bukan hasil ukur. Jam aktual dicatat apa adanya di `BUILD-LOG.md` dan menggantikan angka ini sesudah produksi nyata.

## 1. Anggaran jam pilot (total batas 12 jam — DALAM REVISI, lihat catatan di bawah tabel)

| Fase | Jam | Catatan |
|---|---|---|
| Verifikasi tanggal + lembar fakta | 0,75 | Uji 2026-12-07 sudah memverifikasi sebagian besar tanggal — fase ini melengkapi + menyusun lembar fakta |
| Naskah (script-forge + gerbang) | 2,00 | Termasuk 3 pembuka + peta beat + audit fakta; TIDAK termasuk waktu tunggu persetujuan Skipper |
| Tes 90 detik (gate mesin) | 1,00 | Bagian dari fase mesin; dijalankan dini; GAGAL >1,5 jam → berhenti & hitung ulang |
| VO Helio + manifest | 0,75 | Batch TTS + ukur pace + manifest; belum termasuk uji dengar Skipper |
| Mesin peta + data | 2,00 | Download + snapshot + tambalan M1–M5 + renderer frame offline (pendekatan preview sudah terbukti — bukan bangun dari nol) |
| Frame peta + still event | 1,50 | Render frame per jendela + cari 5 gambar panel pop-up (naskah asli dulu) |
| BGM/SFX | 0,50 | Pilih + potong + lisensi; termasuk SFX pop-up event |
| Perakitan + subtitle | 1,50 | Rakit + subtitle + loudness −16 LUFS + export |
| QC v1 + catatan revisi | 1,00 | Tiga lapis QC; catatan saja, tanpa regenerate |
| **Buffer** | 1,00 | Cadangan slippage |
| **TOTAL** | **12,00** | **Batas keras — menembus → BERHENTI dan laporkan** |

Catatan anggaran: spec §8 Tes 2 mengizinkan biaya mesin + dataset sekali pakai dicatat terpisah dengan cap ≤8 jam. Anggaran di atas **lebih ketat**: mesin dihitung DI DALAM 12 jam (target 3,00 jam termasuk Tes 90 detik), sehingga cap ≤8 jam spec tetap berlaku sebagai batas luar. Jam dicatat per fase di `BUILD-LOG.md`; jam aktual dilaporkan apa adanya.

**CATATAN 2026-12-07 21:57: batas 12 jam DALAM REVISI** — episode pilot ±40 mnt (keputusan Skipper 21:03); anggaran baru menyusul sesudah naskah diperluas. Jangan pakai angka baru sebelum dihitung.

**Biaya uang: hampir nol.** Tidak ada biaya generate video (frame dari data + kode, bukan generatif); data peta gratis (Cliopatria CC BY 4.0, Natural Earth domain publik, SVG Wikimedia CC BY-SA); musik bebas royalti. Yang keluar adalah **waktu**, bukan kredit. Satu-satunya biaya yang belum dicek: Helio (Shortwave TTS) — cek sebelum fase VO; bila berbayar dan tidak disetujui, laporkan sebagai blocker (jangan pakai suara lain diam-diam).

## 2. Gerbang (ringkas — detail di SKILL.md §3.1)

P0 rencana disetujui → G1 lembar fakta → G2 naskah TERKUNCI (Skipper) → G3 shot list (lint lolos) → G-ENGINE Tes 90 detik → G-VO → G4 rough cut v1 → G5 final (Skipper). Maks 2 ronde revisi per gerbang.

**Gerbang persetujuan naskah (G2) adalah kunci terakhir sebelum video dibuat.** Naskah yang lolos semua cek internal tetap belum terkunci sebelum ditunjukkan ke user dan disetujui. Verdict user mengalahkan metrik.

## 3. Tes falsifikasi format (sebelum / selama produksi)

### Tes 1 — Uji sementara-itu (±1 jam, tanpa produksi apa pun)

Tulis 6 jendela + 5 kalimat transisi antar-jendela. **LULUS:** ≥4 dari 5 transisi menyambung lewat fakta bersumber (sebab-akibat, geografi bersama, atau benang), dan tidak ada yang berbunyi "sementara itu, di tempat lain…". **GAGAL:** ≥2 transisi terpaksa memakai "sementara itu" → episode antologi; buang jendela yang tidak tersambung, atau pindah pilot. Pilot 1204: urutan asli GAGAL 3/5; urutan baru LULUS 4/5 (satu sendi lemah Fibonacci → Philip).

### Tes 2 — Uji waktu 90 detik (G-ENGINE)

Kerjakan hanya segmen terberat: pecahnya Bizantium 1204 (data batas + animasi + 2 kartu peristiwa + narasi kasar). **LULUS:** ≤1 jam. **Kuning:** 1–1,5 jam (pangkas wilayah/durasi dulu). **GAGAL:** >1,5 jam → hitung ulang sebelum menulis naskah. Jalankan sedini mungkin — idealnya sebelum/selama fase naskah, karena hasilnya menentukan apakah mesin muat di anggaran.

### Tes 3 — Uji rantai bukti kertas (untuk video ke-2, ≤2 jam)

Susun simpul penyebaran (tempat, tanggal, jenis sumber, status: terdokumentasi/diperdebatkan/legenda). **LULUS:** ≥6 simpul bersumber ilmiah, tidak ada jeda tanpa simpul yang memakan >60 detik layar. **GAGAL:** <6 simpul tervalidasi, atau >⅓ simpul hanya bersumber artikel populer/legenda, atau lewat 2 jam.

### Tes D — Cakupan 10 episode (formal, bila diperintahkan)

Untuk tiap tahun pilot, kata kunci peristiwanya (bukan angka tahunnya) harus punya ≥1 video dari kanal <500 rb subs dengan ≥20.833 views; **≥7 dari 10 tahun lolos** = permintaan topik berlaku untuk seluruh pilot. Daftar 10 tahun yang diusulkan (pre-check ringan 10/10, **bukan** Tes D formal): 1204, 1206, 1212, 1219, 1223, 1241, 1258, 1260, 1271, 1291; cadangan #1 1215 Magna Carta lolos lemah (hanya via re-upload BBC). Pre-check ≠ Tes D formal: pencarian relevansi 5 teratas, subs per 2026-12-07; "GAGAL" = tidak ditemukan di teratas, bukan bukti tidak ada.

### Tes T1–T6 (Opus, perbandingan vs Ollie Bye — masing-masing ≤2 jam, perkiraan)

| # | Tes | Hasil yang memfalsifikasi |
|---|---|---|
| T1 | Isi kanal Ollie Bye: bandingkan median views video di bawah 8 menit dengan di atas 8 menit, dan video penyebaran dengan video wilayah/periode. Juga cek apakah ada video bernarasi. (±1 jam) | Kalau video panjang atau bernarasi di kanalnya tidak kalah, klaim bahwa narasi tidak menembus melemah. Kalau penyebaran tidak dominan, argumen soal Ide 7 gugur. |
| T2 | Kumpulkan pengungkapan RPM publik dari kreator animasi peta musik saja vs sejarah bernarasi. (±2 jam) | Kalau RPM musik saja ≥$3, ambang 41,7 rb salah dan meniru Ollie membaik. |
| T3 | Skrip penghitung perubahan entitas Cliopatria per jendela ±6 tahun untuk 10 kandidat tahun. Ini Tes D versi objektif. (±2 jam, data sudah ada) | Kalau <7/10 tahun memenuhi ambang N, skalabilitas format runtuh sebelum produksi dimulai. |
| T4 | Grafik "Most replayed" di 3–5 video "Every Year" milik Ollie Bye dan Cottereau: apakah puncaknya mengumpul di tahun dramatis tertentu? (±1 jam) | Kalau puncaknya merata dan tidak ada tahun jangkar, premis "tahun padat menarik perhatian" melemah. Kalau mengumpul, format menguat. |
| T5 | Dua animatik 60 detik (chrome CK vs versi de-gaming) ditunjukkan ke 5–10 orang yang mirip audiens target. **Ini menghadap keluar, jadi user yang memilih respondennya.** (±2 jam dari mockup yang ada) | Kalau versi CK menang ≥7/10, rekomendasi de-gaming terbalik. |
| T6 | Render otomatis sapuan 1198–1210 tahun demi tahun dari Cliopatria, lalu catat jam kerjanya. Ini bagian dari Tes B. (≤2 jam) | Kalau lebih dari 2 jam untuk 12 tahun, biaya hibrida tidak muat di batas 12 jam. |

## 4. Aturan stop & gerbang pasca-video-1

- **Aturan stop di video ke-10:** proyeksi jam tayang mencapai syarat YPP (4.000 jam tayang publik + 1.000 subscriber dalam 12 bulan) dalam ≤12 bulan **DAN** median views pilot ≥25% dari kebutuhan (Sejarah EN: **≥20.833 views/video** pada jangkar $3).
- **Gerbang pasca-video-1 (asumsi Opus — ganti dengan data nyata):** rata-rata durasi tonton ±4 menit dari video 12 menit (asumsi lama — pilot kini ±40 mnt, ukur AVD absolut + persentase) → butuh ±60.000 views/12 bulan → ±6.000/video → median ≥1.500 views/video. Kalau rata-rata durasi tonton <25%, masalah retensi terbukti — perbaiki struktur sebelum mengejar views.
- **Jam tayang bukan kendala yang mengikat [perkiraan Opus]:** 18 mnt × AVD 35% × 20.833 × 10 video ≈ 21.900 jam; gaya Ollie 4,5 mnt × 55% × 20.833 × 10 ≈ 8.600 jam — keduanya jauh di atas 4.000 jam. **Yang menentukan lolos atau tidaknya adalah median views.** Bergantung pada AVD tebakan 35%/55% dan views yang terkumpul dalam 12 bulan — bila views baru datang belakangan, proyeksi YPP ≤12 bulan bisa gagal walau median akhirnya lolos.
- **Jalur ke peringkat 1 (Opus addendum):** Jalur 1 MATI (Tes A = 0 penembus; butuh ≥2 penembus independen). Jalur 2: Tes B lulus + Tes D ≥7/10 + K2 gagal tes mid-roll/TTS. **Tambahan Opus (perbandingan vs Ollie Bye):** K7 naik hanya bila diredefinisi sebagai hibrida K7-sweep (sapuan ±60–100 tahun + 4–6 jeda tahun jangkar bernarasi, 10–14 mnt) — dalam bentuk satu tahun murni, Opus tidak melihat jalur naik. K7 turun ke #4 bila T1/T4 menunjukkan video sumbu penyebaran konsisten mengalahkan video satu periode, dan hibrida tidak bisa diproduksi dalam 12 jam.
