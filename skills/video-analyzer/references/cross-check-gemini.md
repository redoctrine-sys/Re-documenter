# Cross-Check Video Native (Gemini) — protokol & pagar

Disadur ke `video-analyzer` v3 (2026-12-02, atas izin Owner untuk
calon berlisensi abu-abu) dari pendekatan skill `video-analyzer`
(mikefutia/claude-vision; README mengklaim MIT, tanpa file LICENSE) —
protokolnya ditulis ulang di sini dengan kata-kata sendiri; tidak
ada kode yang disalin atau dijalankan. Rujukan untuk Tahap 3.5
SKILL.md.

## Kenapa lapisan ini ada

Analisis berbasis frame itu buta gerak: dari still, model
menyimpulkan gerak — dan simpulan itu kelas cacat nomor satu dalam
pekerjaan recreate kita. Model video native (Gemini) menonton
geraknya langsung: arah gerak subjek, gerakan kamera, jenis
transisi, kontinuitas aksi antar-cut. Dipakai sebagai PEMERIKSA
SILANG klaim gerak/transisi dari analisis frame — bukan sebagai
sumber utama, dan tidak pernah menggantikan pipeline tool.

## Kapan dijalankan

- Klaim gerak penting untuk recreate (shot hero, adegan aksi,
  tarian, transformasi) dan frame tidak memutuskannya.
- Montase sangat cepat (cut < 1 detik) yang di Tahap 1 hanya dibaca
  sebagai pola — cross-check membaca isinya.
- Transisi tidak lazim (morph, whip, match-cut gerak) yang jenisnya
  menentukan prompt rekreasi.
- TIDAK perlu untuk: video statis/talking-head, klaim yang sudah
  diputuskan bukti frame/transkrip, atau sekadar "biar lengkap".

## Cara menjalankan

- **Izin user dulu (WAJIB):** video/segmen akan diunggah ke layanan
  eksternal (Gemini). Minta persetujuan user secara eksplisit untuk
  berkas itu sebelum unggah pertama; tanpa izin, protokol ini tidak
  dijalankan dan ketidakhadirannya dicatat di Basis bukti laporan.
- Kirim video utuh bila pendek (< ±20 menit) atau segmen yang
  dipersengketakan saja (potong dengan ffmpeg dari sumber asli)
  bila panjang. Jalur rumah: Gemini dengan akun Google AI Pro user
  (video diunggah ke Gemini) — jalur API key bersifat opsional dan
  hanya bila user menyediakannya.
- Minta laju sampling frame lebih rapat (fps lebih tinggi) untuk
  segmen berpotongan sub-detik.
- Ajukan pertanyaan TERSTRUKTUR dan sempit, per segmen, hanya soal
  gerak/transisi/kontinuitas — contoh kerangka:
  1. Apa yang bergerak di segmen ini, ke arah mana, secepat apa?
  2. Kamera bergerak atau diam? Jenis gerakannya?
  3. Bagaimana shot ini masuk dan keluar (jenis transisi)?
  4. Aksi apa yang berlanjut melintasi cut di detik ±X?
  5. Teks/narasi apa yang terdengar persis di rentang ini?
- Larangan di dalam prompt cross-check (pagar anti-karang, warisan
  donor): dilarang mengarang narator/penutur/suara yang tidak ada;
  bila audio hening/ambient saja, jawab persis itu; dilarang
  menamai orang dari wajah; bila tidak yakin, jawab tidak tahu.

## Aturan bukti (KERAS)

1. **Timestamp model native TIDAK berwibawa.** Semua timestamp dari
   Gemini adalah indikatif (± beberapa detik); klaim yang masuk
   laporan tetap memakai timestamp tool (`times.txt`/`pacing.txt`).
   Bila Gemini menyebut peristiwa di "detik 45", verifikasi ke frame
   @ sekitar detik itu sebelum ditulis.
2. **Status label:** temuan cross-check masuk laporan sebagai
   `[INFERENSI]` dengan catatan "(cross-check Gemini)" — KECUALI
   bila dikuatkan bukti frame/transkrip/audio kita sendiri, maka
   klaimnya naik memakai label bukti primernya dan cross-check
   disebut sebagai penguat.
3. **Ketidaksepakatan adalah temuan.** Bila Gemini dan bukti frame
   berbeda soal gerak/transisi: bukti tool/frame MENANG, dan
   perbedaannya dicatat terbuka di bagian Celah laporan ("cross-check
   menyebut X, frame @ MM:SS menunjukkan Y"). Jangan diam-diam
   memilih salah satu.
4. **Kegagalan cross-check bukan kegagalan analisis.** Bila jalur
   Gemini tidak tersedia (unggah gagal, kuota, format ditolak),
   catat di Basis bukti dan lanjut — laporan tetap sah dari pipeline
   utama.

## Pencatatan di laporan

Basis bukti laporan menambah satu baris:

- Cross-check native: <dijalankan pada segmen … / tidak dijalankan —
  alasan>; hasil: <N klaim gerak diperiksa, M sepakat, K berbeda
  (dirinci di Celah)>.

Dan di lapis (6), klaim gerak yang lolos cross-check boleh diberi
penanda "(terkonfirmasi cross-check)" sesudah label buktinya.
