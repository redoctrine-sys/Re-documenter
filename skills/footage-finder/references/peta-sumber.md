# Peta Sumber — footage-finder

Sumber per jenis subjek. Kolom **Lisensi lazim** adalah titik berangkat, bukan bukti — lisensi yang berlaku selalu yang terbaca di halaman berkas pada hari unduh (SKILL.md §4.2). Kolom **Video** menandai sumber yang menyediakan footage **bergerak**; footage bukan cuma stills (SKILL.md §3.3).

Aturan membaca peta: sumber di luar peta ini = BELUM TERPETA — boleh dijelajahi, tetapi temuannya diperlakukan sebagai kandidat dari sumber tak dikenal (verifikasi penuh §4.2 + §4.3) dan sumbernya baru masuk peta/registry sesudah mengantarkan aset lolos gerbang (lihat `sumber-terbukti.md`).

## Arsip publik & commons

| Sumber | Kekuatan subjek | Lisensi lazim | Video | Rute akses | Jebakan |
|---|---|---|---|---|---|
| **Wikimedia Commons** (commons.wikimedia.org) | Hampir semua subjek arsip: foto peristiwa, potret, tempat, alat/kendaraan era, peta; juga setoran arsip nasional banyak negara | Per berkas: CC0, PD, CC BY (wajib atribusi), CC BY-SA (WARN share-alike) — **versi menentukan** (untuk K9: SA hanya 4.0/3.0; 2.0 dan GFDL gugur) | Sebagian (webm arsip, jumlah terbatas) | API `commons.wikimedia.org/w/api.php` (generator=search / categorymembers, prop=imageinfo + extmetadata untuk lisensi & resolusi); telusur kategori sering lebih subur daripada kotak cari | Label subjek bisa salah; unggahan AI menyamar arsip makin umum (kode `AIP`); satu situs memuat berkas bebas dan bukan-bebas berdampingan |
| **Internet Archive** (archive.org) | Film arsip (koleksi Prelinger), berita era, rekaman siaran, buku/peta terpindai | Per item: banyak PD/CC, tetapi banyak juga **tidak dinyatakan** — tak dinyatakan = gugur untuk produksi | **Ya** — kekuatan utamanya | Web + API `archive.org/advancedsearch.php` / metadata API per item. Kerajinan hasil serapan 2026-12-02 (SKILL.md §4.1 + §11): query field ala Lucene (`collection:`, `mediatype:`, rentang `date:[.. TO ..]`), field `fl[]` diminta eksplisit, User-Agent deskriptif + pacing wajar (batas laju sumber dipatuhi) | Lisensi item sering absen atau ditulis pengunggah tanpa wewenang; periksa siapa pengunggahnya (arsip resmi vs akun acak); field metadata yang terisi tidak menjamin kualitasnya |
| **NASA** (images.nasa.gov) | Antariksa, bumi dari udara, cuaca/iklim, penerbangan | `NASA-Media` — umumnya bebas pakai, tanpa kesan dukungan NASA | **Ya** | API images.nasa.gov; juga koleksi NASA di Commons | Materi pihak ketiga di dalam koleksi NASA (mis. foto APOD, foto agensi mitra) bisa berhak cipta — baca kredit per berkas |
| **Library of Congress** (loc.gov) | Foto sejarah AS (FSA/OWI dll.), peta, cetakan era | Banyak PD; sebagian "no known restrictions" | Terbatas | API JSON `loc.gov/<format>/?fo=json`; halaman item untuk status hak | "No known restrictions" **bukan** domain publik pasti — baca advisory hak di halaman item sebelum memakai |
| **DVIDS** (dvidshub.net) | Militer AS: operasi, alat, upacara, wilayah konflik dari sisi AS | Umumnya `PD-US-Gov` | **Ya** | Web + API DVIDS | Hanya subjek militer; karya kontraktor/embedded kadang berstatus beda — cek kredit per berkas |
| **Arsip nasional via Commons** | Setoran resmi: Nationaal Archief (Belanda), Bundesarchiv (Jerman), arsip nasional negara lain — foto peristiwa & potret era negaranya | Per setoran: Bundesarchiv umumnya CC BY-SA 3.0 DE; setoran lain beda-beda | Jarang | Kategori Commons per lembaga (mis. `Category:Images from the German Federal Archive`) | Versi lisensi mengikuti setoran, bukan lembaga hari ini; deskripsi sering hanya bahasa lembaga (DE/NL) — query ikut bahasa itu |

## Museum open access

| Sumber | Kekuatan subjek | Lisensi lazim | Video | Rute akses | Jebakan |
|---|---|---|---|---|---|
| **Met Open Access** (metmuseum.org) | Karya seni & objek museum: artefak, kostum, alat era | `CC0` untuk yang ditandai Open Access | Tidak | API `collectionapi.metmuseum.org` (tanpa kunci) | Hanya foto objek berlatar studio — bukan foto peristiwa/tempat; tidak semua koleksi berstatus OA |
| **Smithsonian Open Access** | Koleksi lintas museum: sejarah AS, alam, teknologi, potret | `CC0` untuk yang ditandai Open Access | Terbatas | API `api.si.edu` (perlu kunci gratis) | Tidak semua unit/objek CC0 — status per objek; foto orang dari koleksi bisa punya batasan publisitas |
| **Rijksmuseum** (rijksmuseum.nl) | Seni & sejarah Belanda, peta era kolonial | PD/CC0 untuk koleksi digitalnya | Tidak | API Rijksmuseum (perlu kunci) | Fokus seni — untuk subjek peristiwa Indonesia era kolonial berguna, di luar itu sempit |

## Stok gratis (foto + video)

| Sumber | Kekuatan subjek | Lisensi lazim | Video | Rute akses | Jebakan |
|---|---|---|---|---|---|
| **Pexels** (pexels.com) | Stok modern: gaya hidup, alam, kota, kerja, detail benda | `Pexels` (lisensi situs, tanpa atribusi wajib) | **Ya** — video stok kuat | Web + API resmi (kunci gratis) | Subjek sejarah/arsip/potret orang nyata spesifik hampir tidak ada; sebagian konten kini hasil AI |
| **Pixabay** (pixabay.com) | Stok umum sangat luas: alam, kota, hewan, ilustrasi | `Pixabay` Content License | **Ya** | Web + API resmi — **tetapi domain TERBLOKIR dari lingkungan VM ini** (lihat `sumber-terbukti.md`): rute ambil = unduh manual oleh user, atau lewati | Sebagian trek/berkas terdaftar Content ID (ranah audio pelajarannya; untuk visual tetap baca halaman berkas); konten AI bercampur tanpa label mencolok |
| **Mixkit** (mixkit.co) | Klip video stok pendek, transisi, suasana | Stock Video Free License untuk yang bertanda free | **Ya** — fokus video | Web, unduh manual (ketentuan melarang bot/scraper) | Katalog mencampur free dan premium — periksa penanda lisensi per klip; lisensi SFX-nya terpisah dari lisensi videonya |
| **Coverr** (coverr.co) | Klip video pendek: suasana, alam, kota, tekstur gerak | Coverr License | **Ya** — hanya video | Web | Katalog kecil; subjek spesifik cepat habis |

## Yang BUKAN sumber produksi

| Sumber | Status | Alasan |
|---|---|---|
| **Arsip pers** (AP, Reuters, Getty, AFP, arsip foto koran) | **Bukan sumber** kecuali lisensi eksplisit tertulis | Foto pers umumnya hak cipta penuh berbayar; tampil di hasil pencarian bukan berarti bebas pakai — jebakan paling umum dalam pencarian footage |
| **YouTube / Vimeo / media sosial** | Referensi studi saja (SKILL.md §9) | Hak cipta kreator + domainnya di daftar hitam K9; lisensi "standar YouTube" bukan izin pakai |
| **Poster/cuplikan film & TV** | Dilarang untuk K9 | Hak cipta penuh; kartu "poster film" dari niat visual diganti buatan sendiri/AI non-realistis (K9 §4) |
| **Hasil pencarian gambar umum** (Google Images dll.) | Hanya penunjuk | Ia menemukan *halaman*, bukan lisensi; setiap temuan wajib diverifikasi di halaman berkas sumber aslinya (§4.2) |

## Catatan pemilihan cepat

- **Peristiwa/orang/tempat nyata era lampau** → Commons (kategori + setoran arsip nasional) → Internet Archive → LOC/DVIDS sesuai geografi subjek.
- **Alam, kota, kehidupan hari ini, beat aksi generik** → stok video dulu (Pexels → Mixkit → Coverr → Pixabay via rute manual), medium gerak diutamakan (§3.3).
- **Objek/artefak/dokumen era** → museum open access + Commons.
- **Antariksa/cuaca/bumi** → NASA dulu, selalu.
- Bila tiga jalur di atas kosong untuk subjek spesifik, itu sinyal celah (§6 SKILL.md) — naik tangga secara tertulis, bukan mengendurkan verifikasi.
