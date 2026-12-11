# Registry Sumber Terbukti — footage-finder

Registry ini mencatat **hanya** sumber yang benar-benar pernah mengantarkan aset lolos gerbang (dipakai produksi dan lulus pemeriksaan lisensi proyek). Sumber yang baru "kelihatannya bagus" tidak masuk — tempatnya di `peta-sumber.md` sebagai sumber terpeta, dan ia naik ke registry ini sesudah bukti pertamanya.

## Aturan menambah entri

1. Syarat masuk: sumber mengantarkan ≥ 1 berkas yang (a) terpilih untuk shot, (b) lolos verifikasi lisensi §4.2, dan (c) lolos gerbang lisensi produksi pemakai (untuk K9: `k9_tools ledger` 0 FAIL atas entri itu).
2. Isi entri: sumber · tanggal bukti · produksi · yang diantarkan (subjek/jenis, jumlah) · rute ambil persis · lisensi yang terbaca · catatan jebakan yang terbukti, bukan yang diduga.
3. Sumber yang **gagal dengan cara yang instruktif** (terblokir, semua pasokannya gugur) boleh dicatat di bagian "Bukti negatif" — dengan statusnya ditulis apa adanya, tidak dihapus, supaya produksi berikutnya tidak mengulang jalan buntu yang sama.
4. Entri tidak kedaluwarsa otomatis, tetapi lisensi tetap dibaca ulang pada hari unduh (SKILL.md §4.2) — registry membuktikan *rute*, bukan membekukan *lisensi*.

Format entri:

```
### <Sumber> — TERBUKTI <tanggal>
- Produksi: <nama> · Diantarkan: <subjek, jumlah berkas>
- Rute: <API/web/manual, persis>
- Lisensi terbaca: <string persis>
- Catatan: <jebakan yang terbukti>
```

## Bukti positif

### Wikimedia Commons (API) — TERBUKTI 2026-12-01

- Produksi: dokumenter Juliane v2 (K9) · Diantarkan: 30 berkas foto arsip (hutan, sungai, lokasi, pesawat, peta dasar) — tulang punggung visual produksi.
- Rute: API Commons, unduh **satu per satu** dengan metadata lisensi direkam per berkas (`aset/meta_unduh.json` di folder produksi); ledger akhir 64 entri, `k9_tools ledger` 0 FAIL, 22 baris atribusi wajib terekspor.
- Lisensi terbaca: campuran CC BY-SA 4.0/3.0, CC BY 3.0, PD-US-Gov, NASA-Media — semua di dalam daftar putih K9.
- Catatan (jebakan yang terbukti, dua kali): **versi lisensi menentukan hidup-mati berkas** — 6 aset awal berlisensi CC BY-SA **2.0** ditarik sesudah terpilih (daftar putih K9 hanya memuat SA 4.0/3.0), dan **seluruh** foto Juliane Koepcke di Commons berlisensi 2.0 sehingga subjek utama produksi tidak bisa difoto dari sumber ini sama sekali; foto LANSA Electra berlisensi **GFDL 1.2** gugur dengan sebab yang sama. Baca string lisensi persis di halaman berkas sebelum kandidat diranking, bukan sesudah.

### NASA Media (via Commons) — TERBUKTI 2026-12-01

- Produksi: dokumenter Juliane v2 (K9) · Diantarkan: foto NASA sebagai basis komposit shot pembuka (menggantikan basis awal berlisensi SA 2.0 yang ditarik).
- Rute: berkas NASA yang tersimpan di Wikimedia Commons, diunduh via rute Commons di atas.
- Lisensi terbaca: `NASA-Media` (daftar putih K9; tanpa kesan dukungan NASA).
- Catatan: mengambil NASA lewat Commons memberi metadata lisensi yang seragam dengan berkas lain di ledger; rute images.nasa.gov langsung belum pernah dibuktikan di produksi kami.

### Arsip pemerintah AS / PD-US-Gov (via Commons) — TERBUKTI 2026-12-01

- Produksi: dokumenter Juliane v2 (K9) · Diantarkan: foto Lockheed L-188 Electra milik FAA (pengganti foto LANSA yang gugur GFDL); juga foto sungai Hoh dari NPS.
- Rute: Commons, rute yang sama.
- Lisensi terbaca: `PD-US-Gov`.
- Catatan (jebakan varian yang terbukti): berkas FAA ini **lolos lisensi dan subjek, gagal varian** — pesawatnya benar, corak LANSA-nya tidak ada. Ia terpilih dengan catatan varian tertulis dan narasi tidak mengklaim corak. Inilah pola keputusan `ERA` yang benar: bukan gugur otomatis, bukan lolos diam-diam — tercatat. (Di skill ini keputusan seperti itu diambil di Tahap 2–3, sebelum produksi.)

### Pemakaian ulang paket aset antar-produksi — TERBUKTI 2026-12-02

- Produksi: Juliane versi Fern (K9) · Diantarkan: 27 berkas aset + 19 grafis dari produksi v2 dipakai ulang **byte-identik** — sha256 ledger sama, tanpa pencarian ulang.
- Catatan: paket aset yang rapi (nama sistematis + sha256 + metadata lisensi per berkas) adalah aset itu sendiri; produksi berikutnya dari subjek yang sama mulai dari paket, bukan dari nol. Inilah alasan format keluaran §7 SKILL.md dibuat ketat.

## Bukti negatif (jalan buntu yang sudah dibuktikan — jangan diulang diam-diam)

### Pixabay (domain) — TERBLOKIR di lingkungan VM ini, tercatat 2026-12-01

- Kejadian: bed musik tier-2 Pixabay untuk Juliane v2 tidak bisa diambil — **domain pixabay.com diblokir kebijakan pengambilan di lingkungan eksekusi agen**; jalur SFX Pixabay terblokir oleh domain yang sama. Tidak ada berkas yang diambil dari luar tier sebagai gantinya.
- Status: **bukan** sumber terbukti untuk rute unduh agen langsung. Opsi yang sah dan tercatat: (a) **unduh manual oleh user** di perambannya sendiri, berkas diserahkan ke folder proyek, lalu diverifikasi §4.2 seperti berkas lain (halaman berkas tetap dibuka untuk membaca lisensi); (b) lewati Pixabay dan pakai sumber lain di peta.
- Catatan: blokir ini sifatnya lingkungan, bukan lisensi — lisensi Pixabay sendiri ada di daftar putih K9. Bila suatu hari rute agen ke domain itu terbuka dan satu aset lolos gerbang, entri ini dipindah ke bukti positif dengan tanggal barunya.

### YouTube / Invidious — REFERENSI SAJA, bukan sumber produksi

- Kejadian: video-video Fern dipelajari lewat rute tonton/unduh studi (termasuk cermin Invidious) untuk analisis gaya — sah sebagai studi (SKILL.md §9).
- Status: **tidak akan pernah** menjadi entri bukti positif registry ini. Domainnya di daftar hitam K9, hak cipta kreator berlaku, dan "bisa diunduh" bukan "boleh dipakai". Berkas studi tidak menyeberang ke folder produksi dalam keadaan apa pun.
