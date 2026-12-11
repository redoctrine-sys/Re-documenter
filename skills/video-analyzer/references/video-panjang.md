# Video Panjang — dedup, tiling, dry-run, profil kreator

Disadur ke `video-analyzer` v3 (2026-12-02, atas izin Owner untuk
calon berlisensi abu-abu) dari pendekatan skill
`youtube-video-analyzer` (dmazumdar186/deb-antigravity-claude-workspace;
lisensi repo tidak terverifikasi, repo tidak terjangkau API) —
metodenya ditulis ulang di sini dengan kata-kata sendiri dari
deskripsi publiknya; tidak ada kode yang disalin atau dijalankan.
Rujukan untuk Tahap 0–1 dan mode batch SKILL.md.

## Masalah yang diselesaikan

Video panjang (30 menit – 2 jam+) menghasilkan ratusan frame hasil
deteksi adegan. Membaca semuanya menghabiskan budget konteks dan
waktu, padahal sebagian besar frame nyaris identik (screencast,
slide, talking-head). Lapisan ini membuat analisis video panjang
tetap presisi tanpa meledakkan biaya baca.

## 1. Salinan analisis resolusi rendah

- Untuk video sumber > 720p, buat salinan kerja 360p untuk ekstraksi
  frame (model baca tidak butuh 4K untuk membaca isi frame). File
  sumber asli tidak diubah; metrik audio dan transkrip tetap dari
  sumber asli.
- Frame hasil ekstraksi boleh diperkecil (mis. lebar ±384 px) selama
  teks di layar yang relevan masih terbaca; bila lapis teks layar
  penting (tutorial/screencast), uji keterbacaan 3 frame dulu —
  gagal baca = naikkan resolusi frame, catat di Basis bukti.

## 2. Deteksi adegan untuk konten statis

- PySceneDetect ContentDetector dengan ambang sekitar 27 (skala
  PySceneDetect) terbukti lebih akurat daripada filter scene ffmpeg
  pada konten tutorial/slide/screencast.
- 0 adegan terdeteksi pada konten kamera statis adalah hasil yang
  sah: fallback sampling tetap 1 frame / 10 detik berjalan otomatis,
  dan fallback-nya DICATAT (bukan disembunyikan) di `meta.txt`.

## 3. Dedup frame (perceptual hash)

- Hitung dhash tiap frame hasil ekstraksi; buang frame yang jarak
  Hamming-nya < 6 dari frame tersimpan SEBELUMNYA (bukan dari semua
  frame — urutan waktu dipertahankan).
- Yang dibuang dicatat jumlahnya (`dedup: N frame dibuang dari M`),
  dan frame yang dibuang tidak hilang dari peta waktu: rentang
  shot-nya tetap ada di `scenes.csv`, hanya tidak dibaca visualnya.
- Ambang < 6 adalah bawaan saduran; untuk konten dengan perubahan
  halus yang penting (animasi minimalis, perubahan angka di layar)
  turunkan ke < 4 atau matikan dedup — keputusan + alasannya dicatat.

## 4. Grid tiling

- Frame yang lolos dedup disusun ke grid bertlabel waktu (mis. 4×4
  per lembar, tiap sel berlabel `MM:SS` dari `times.txt`) dan dibaca
  per lembar, bukan per frame.
- Tiling adalah mode BACA CEPAT untuk memetakan struktur; shot kunci
  (hook, titik balik, klimaks, penutup) tetap dibaca sebagai frame
  tunggal resolusi penuh di lapis (6). Jangan menulis detail halus
  (ekspresi, teks kecil) dari sel grid — labeli `[TIDAK TERBACA]`
  dan baca frame tunggalnya bila detail itu penting.
- Cap frame untuk video sangat panjang (> 1 jam): batasi frame yang
  dibaca (bawaan saduran ±24–120 tergantung mode; nyatakan cap-nya
  di Basis bukti) — dedup berjalan SEBELUM cap, supaya cap memotong
  frame yang sudah unik.

## 5. Dry-run (kalibrasi sebelum analisis betulan)

Dua tingkat, dipakai sebelum analisis video panjang/batch:

- **Dry-run dangkal:** tanpa unduh, tanpa pipeline — cetak rencana
  konfigurasi (sumber, tier baca, cap frame) + estimasi kasar jumlah
  frame/biaya dari metadata saja (durasi × kepadatan cut tipikal).
  Untuk cek cepat dan monitoring.
- **Deep dry-run:** pipeline PENUH berjalan (unduh, deteksi adegan,
  ekstraksi, dedup, tiling) tetapi pembacaan model DILEWATI. Hasil:
  angka nyata — jumlah adegan, frame sebelum/sesudah dedup, jumlah
  lembar grid — dan estimasi biaya baca yang terkalibrasi. Pakai ini
  sebelum analisis video > 30 menit atau batch besar, dan laporkan
  estimasinya ke user bila biayanya material.

## 6. Profil kreator (mode batch/akun)

- Bila ≥ 3 video dari kanal yang sama sudah dianalisis, distilasi
  **profil kreator**: gaya hook yang berulang, pacing khas (dari
  angka `pacing.txt` antar-video), gaya visual, topik berulang,
  mekanik CTA langganan. Simpan sebagai satu file per kanal di
  samping file-file analisisnya.
- Segarkan profil setiap +5 video berikutnya dari kanal itu.
- Analisis video baru dari kanal berprofil WAJIB mencatat di lapis
  terkait: bagian mana yang MENGIKUTI profil dan mana yang MENYIMPANG
  — penyimpangan dari pola sendiri adalah temuan (sering = eksperimen
  kreator atau momen viral yang tidak biasa).
- Profil adalah sintesis `[INFERENSI]` dari analisis-analisis
  berlabel bukti; jangan biarkan profil menjadi sumber klaim tentang
  video yang belum dibedah (itu mode `[BP]`, tetap dilarang menyamar
  sebagai bedah isi).
