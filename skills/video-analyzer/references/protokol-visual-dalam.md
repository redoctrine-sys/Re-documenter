# Protokol Visual Dalam — bacaan per frame contoh (Lapis V4)

Protokol baca terstruktur untuk frame contoh (+ ubin) hasil
`ukur_visual.py`. Lapis ukur (V1/V2) memberi angka; lapis ini memberi
bacaan mata yang **terjangkar ke angka itu** — bukan kesan bebas.
Donor metode: checklist per frame + batching + aturan sintesis
adegan adalah saduran **frame-analysis-patterns** (metode ditulis
ulang dengan kata sendiri); blok karakter diagram dan aturan
koreksi label adalah pengembangan di skill ini.

**Status: [T] permanen untuk setiap isian yang bersifat penilaian.**
Isian naik label hanya bila terjangkar ke angka `v1`/`v2` atau
terbaca langsung di frame (aturan label di §6). Protokol ini tidak
memakai alat baru dan tidak memasang apa pun.

---

## 1. Masukan, keluaran, kapan dijalankan

**Masukan** (semua dari folder kerja video yang sama):

- `visual_frames/` — frame contoh per shot (+ `tiles/` bila tingkat
  kedalaman menghasilkan ubin), dari jalan `ukur_visual.py`.
- `visual.json` seksi `v1` (palet, transisi, penanda `diagram`,
  tekstur) dan `v2` (label teknik, skor, cahaya) — jangkar angka
  wajib untuk butir 4, 7, 8, 9.
- `scenes.csv` + `times.txt` — rentang shot dan rujukan waktu.

**Kapan dijalankan:** sesudah `--lapis v1` dan `--lapis v2` pada
folder kerja yang sama, sebelum/seiring penulisan lapis (5) dan (6)
laporan. Menurut tingkat kedalaman jalan ukurnya:

| Tingkat | Cakupan protokol |
|---|---|
| CEPAT | Hanya frame kunci (hook, titik balik, klimaks, penutup) |
| STANDAR (baku) | Semua frame contoh dari shot yang dibedah di lapis (6) |
| DALAM | Semua frame contoh + ubin pada semua frame diagram/teks |

**Keluaran:** catatan per frame dalam format baku §3, tinggal di
**laporan analisis** — diringkas ke lapis (5) ART/VISUAL dan ditulis
per shot di lapis (6) BEDAH VISUAL. Protokol tidak menulis JSON;
satu-satunya berkas yang boleh ia ubah adalah laporan itu sendiri.

## 2. Alur batching (proses berkelompok per shot)

Baca berkelompok, bukan frame lepas acak:

1. **Kelompokkan per shot.** Untuk satu shot, baca ketiga frame
   contohnya (awal/tengah/akhir) sebagai satu kelompok sebelum
   pindah ke shot berikutnya. Isi catatan untuk frame tengah dulu,
   lalu catat perbedaan frame awal/akhir pada baris yang sama
   (kolom `Perubahan dalam shot`).
2. **Bandingkan dengan kelompok sebelumnya** sebelum menulis butir
   Transisi dan butir Sintesis adegan — dua butir itu pada dasarnya
   relasional, tidak bisa diisi dari satu frame.
3. **Naik ke ubin** bila salah satu terpenuhi: shot berpenanda
   `diagram` di `v1`; ada teks yang tidak terbaca tuntas pada frame
   utuh; ada keraguan label yang hanya bisa diputuskan dari detail
   (mis. label diagram kecil). Catat ubin mana yang dibaca
   (mis. `u11`) di kolom `Berkas`.
4. **Frame transisi/kosong** (frame contoh yang jatuh di dalam fade,
   dissolve, atau frame nyaris hitam/putih polos): jangan paksa
   butir Subjek/Komposisi/Cahaya — isi `Kelas frame: transisi`,
   butir isi visual = `[TIDAK TERBACA]` dengan jenis transisinya
   disebut (dari klasifikasi `v1`), dan lanjut. Frame semacam itu
   adalah data ritme, bukan kegagalan baca.
5. **Aturan sintesis adegan (ambang >40%).** Bandingkan warna
   dominan frame contoh berurutan — di dalam shot yang sama maupun
   antar shot. **Kandidat batas adegan** dinyatakan bila warna
   dominan berganti keluarga secara kasar (mis. hitam pekat →
   putih terang, atau hue dominan berpindah keluarga) DAN porsi
   wilayah yang berubah keluarga itu > 40% luas frame. Setiap
   kandidat WAJIB dibandingkan dengan batas shot terukur
   (`scenes.csv` + daftar transisi `v1` termasuk sumber `sapuan`):
   - Kandidat berimpit batas terukur → bukan temuan; adegan memang
     berganti di batas shot.
   - Kandidat di DALAM satu shot terukur → temuan: tulis posisinya,
     lalu jelaskan perbedaannya (penyebab sah yang dikenal: dissolve
     antar still yang lolos dari detektor adegan tetapi tertangkap
     sapuan `v1`; perubahan isi bertahap di dalam satu take;
     kesalahan detektor). Perbedaan yang tidak bisa dijelaskan
     ditulis sebagai perbedaan terbuka — dilarang memilih diam-diam
     antara kandidat protokol dan batas terukur.
   - Perubahan dominan yang penjelasannya adalah transisi
     terklasifikasi `v1` (fade ke hitam/putih di tepi shot, frame
     contoh jatuh di dalam dissolve) BUKAN kandidat adegan — itu
     frame transisi (§2.4). Aturan ini hanya menembak pada perubahan
     ISI, bukan perubahan akibat transisi.

## 3. Format catatan per frame (baku — kolom tidak boleh dikurangi)

Satu baris/blok per frame contoh yang dibaca:

| Kolom | Isi |
|---|---|
| `Frame` | Shot + t (detik) + nama berkas (+ ubin yang dibaca) |
| `Kelas frame` | `hero` / `B-roll` / `UI-tangkapan-layar` / `kartu-grafik` / `dokumen` / `diagram` / `transisi` / `adegan` (kelas isi dominan; boleh ganda, mis. `adegan + diagram diegetik`) |
| `Subjek & penempatan` | Subjek utama + posisinya (sumbu/sepertiga/sisi) + porsi kasar |
| `Kedalaman shot` | `datar` / `sedang` / `dalam` + petunjuk lapisnya (depan/tengah/belakang) |
| `Ruang negatif` | Porsi + posisi wilayah kosong dan fungsinya (menekan/menyeimbangkan/mengisolasi) |
| `Palet (vs v1)` | Bacaan palet mata DISANDINGKAN hex + porsi `v1`: `sepakat` / `beda — penjelasan` |
| `Teks layar & hierarki` | Teks terbaca dikutip persis + urutan hierarki (terbesar→terkecil) + labelnya; yang tak terbaca = `[TIDAK TERBACA]` |
| `Transisi (vs v1)` | Hubungan dengan frame contoh sebelumnya + jenis masuk shot menurut `v1`; `sepakat` / `tidak bisa dinilai dari still` / `beda — penjelasan` |
| `Komposisi naratif (vs v2)` | Bacaan struktur makro + label `v2` di sampingnya: `KONFIRMASI` / `KOREKSI → label baru + alasan tertulis` |
| `Cahaya naratif` | Arah cahaya kunci dari bayangan/sorotan/siluet + kualitasnya; kandidat arah `v2` disebut dan dinyatakan dikonfirmasi/tidak |
| `Perubahan dalam shot` | Perbedaan frame awal/akhir kelompok terhadap frame tengah (gerak, fade, perubahan isi) |
| `Label` | Label bukti baris ini (aturan §6) |

Shot berpenanda/kandidat diagram menambah **blok karakter diagram**
(§5) tepat di bawah catatannya.

## 4. Checklist per frame (9 butir — urutan tetap)

1. **Penempatan subjek.** Siapa/apa subjeknya, di mana ia duduk di
   frame (sumbu tengah, garis sepertiga, sisi, sudut), dan seberapa
   besar porsinya. Subjek informasi (layar, kartu, dokumen) dihitung
   subjek bila ia yang membawa isi shot.
2. **Kedalaman shot.** Nilai lapis ruangnya: `datar` (satu bidang —
   kartu, dokumen, tangkapan layar), `sedang` (dua lapis jelas),
   `dalam` (tiga lapis atau lebih / latar jauh terbaca). Sebutkan
   petunjuknya (tumpang-tindih, skala, bayangan, fokus). Tanpa V3
   ini bacaan protokol murni — jangan menyajikannya sebagai ukur.
3. **Ruang negatif.** Wilayah tanpa isi: porsinya (kasar, %),
   posisinya, dan kerja naratifnya (mengisolasi subjek, memberi
   napas, menekan ke satu titik). Ruang negatif yang tidak sengaja
   (frame transisi) dicatat lewat aturan §2.4, bukan butir ini.
4. **Palet — WAJIB dibandingkan dengan `v1`.** Tulis warna dominan
   bacaan mata, lalu sandingkan hex + porsi klaster `v1` shot itu
   dan saturasi rata-ratanya. `sepakat` bila keluarga warna dan
   urutan dominannya sama; bila beda, jelaskan penyebabnya yang
   bisa ditunjuk (aksen kecil jenuh kalah porsi area di agregat;
   frame contoh bukan frame tengah shot; grade berubah di dalam
   shot). Dilarang menulis palet dari kesan tanpa menyebut angka
   `v1`-nya.
5. **Teks layar + hierarki.** Kutip teks yang terbaca persis
   (ejaan dipertahankan) dan urutkan hierarkinya: elemen teks
   terbesar/dominan → terkecil. Bedakan teks diegetik (di dalam
   dunia adegan), teks kartu/UI, dan subtitle bakar. Yang tidak
   terbaca tuntas pada frame utuh wajib dicoba di ubin sebelum
   dinyatakan `[TIDAK TERBACA]`. OCR adalah masukan wajib bila mesin tersedia (`ukur_teks_layar.py`); tanpa OCR, butir teks layar berstatus `[TIDAK TERUKUR — tanpa OCR]` di Basis bukti; mesin baku = RapidOCR, keputusan D1 Owner (2026-12-03; perbaikan C1/A2). Lihat §7 — tanpa OCR,
   butir ini bacaan mata dan hierarki dilabeli `[INFERENSI]`
   kecuali kutipan teksnya sendiri (`[TERBUKTI-TEKS-LAYAR]`).
6. **Kelas frame.** Satu kelas isi dominan dari kosakata kolom
   `Kelas frame` §3. Kelas menentukan ekspektasi butir lain:
   `UI-tangkapan-layar` dinilai dari keterbacaan antarmukanya,
   `dokumen` dari keterbacaan isinya, `hero` dari kekuatan
   komposisi/cahayanya.
7. **Transisi terhadap frame sebelumnya.** Nyatakan hubungan frame
   ini dengan frame contoh sebelumnya (lanjutan isi / potong topik /
   perubahan grade / pengulangan set) dan sandingkan jenis transisi
   masuk shot menurut klasifikasi `v1` (termasuk kandidat J/L-cut —
   selalu disebut kandidat). Dari still, wujud transisi gradual
   tidak selalu bisa dinilai: tulis `tidak bisa dinilai dari still`
   bila memang begitu, jangan mengarang.
8. **Komposisi naratif — dibandingkan dengan label `v2`, boleh
   dikoreksi.** Baca struktur MAKRO frame (massa subjek, sumbu
   penempatan, arah garis besar, keseimbangan massa), lalu
   sandingkan label `teknik_terdekat` + skor `v2` frame itu:
   - `KONFIRMASI` bila bacaan makro dan label sekelas.
   - `KOREKSI → <label protokol>` bila berbeda, WAJIB dengan alasan
     tertulis yang menunjuk penyebabnya. Penyebab sah yang sudah
     dikenal (dari uji V2, tertulis di `references/visual-dalam.md`):
     (a) subjek besar terpusat — sudut fitur menempel di tepi
     subjek sehingga skor titik pusat/sepertiga runtuh dan label
     jatuh ke kelas garis; (b) garis mikro (baris teks dokumen,
     tekstur lereng/pantai) mengalahkan struktur makro di Hough;
     (c) simetri trivial pada latar datar/nyaris kosong mengangkat
     label `symmetric` padahal penempatan objeknya diagonal/
     terpusat; (d) panel UI vertikal/horizontal di tepi frame
     menggerakkan label menjauhi subjek di dalam viewport-nya.
     Alasan di luar daftar ini boleh, tetapi harus sama konkretnya.
   - Label protokol memakai kosakata yang sama dengan `v2`
     (`center`, `rule_of_thirds`, `symmetric`, `diagonal_dominance`,
     `horizontal_layers`, `vertical_dominance`, `negative_space`,
     `campuran`) supaya bisa dibandingkan dan dikonsumsi hilir.
   - Koreksi TIDAK menimpa `visual.json` — ia hidup di catatan
     protokol; ketidaksepakatan ukur-vs-baca adalah data kalibrasi
     untuk lapis `v2`.
9. **Cahaya naratif.** Baca arah cahaya kunci dari bukti di frame:
   arah jatuhnya bayangan, sisi terang/gelap subjek, siluet
   (cahaya dari depan subjek = backlight dari sudut kamera),
   sorotan layar/perangkat. Nyatakan kualitasnya (keras/lembut,
   low-key/high-key) sebagai bacaan. Sandingkan `arah_cahaya_kandidat`
   `v2` (selalu kandidat [T], diukur pada `wilayah_ukur` yang bisa
   jadi bukan subjek): dinyatakan `dikonfirmasi` bila bacaan
   bayangan searah, `tidak dikonfirmasi` bila berbeda — perbedaan
   dicatat, bukan dihapus. Angka `rasio_kontras`/`suhu_warna` `v2`
   dikutip sebagai jangkar kelas kontras dan suhu, bukan sebagai
   arah.

## 5. Blok karakter diagram

**Pemicu** (blok ini wajib diisi bila salah satu terpenuhi):

- Shot berpenanda `diagram` di `v1` (warna datar ≥ 25% + kepadatan
  tepi ≥ 0,03 pada frame tengah) — penanda adalah KANDIDAT, bukan
  vonis: lanskap berlangit datar luas bisa tertandai padahal bukan
  diagram (positif palsu), dan diagram bergaris tipis di latar
  gelap bisa lolos dari penanda (negatif palsu). Vonis akhir milik
  protokol.
- ATAU mata melihat peta/bagan/grafik/kartu data/diagram teknis di
  frame walau penanda kosong.
- Diagram di dalam dunia adegan (grafik di layar monitor, denah di
  dinding) tetap diblok, dengan kelas `diagram diegetik`.

**Isian blok** (semua wajib; yang tidak ada ditulis "tidak ada"):

| Butir | Cara mengisi |
|---|---|
| `Jenis` | `peta` / `bagan alir` / `diagram potong` / `garis waktu` / `bagan data` (grafik garis/batang/sebar) / `denah` / `diagram relasi` / `tabel` / `kartu grafik` (logo/kutipan, bukan data) |
| `Gaya garis` | Tebal relatif, warna, karakter: geometris-vektor / tangan / garis teknis bertitik; sebutkan elemen garis khusus (busur relasi, garis penghubung, sumbu) |
| `Warna aksen` | Warna jenuh yang dipakai menandai makna (titik, busur, seri data) + apa yang ditandainya; nyatakan bila monokrom total |
| `Konsistensi aksen antar shot` | Bandingkan dengan blok diagram shot lain di video yang sama: aksen yang sama untuk makna yang sama? Sistem kartu yang sama (pita judul, warna judul)? Tulis `konsisten` / `berubah — di shot mana` / `tidak ada pembanding` |
| `Tipografi label` | Keluarga huruf yang TERBACA (serif/sans/mono — itu yang bisa dibaca mata); ukuran relatif label terbesar vs terkecil; hierarki label. **Identifikasi font persis adalah celah tanpa alat — nyatakan terus terang sebagai tidak teridentifikasi, jangan menebak nama font** |
| `Perlakuan latar` | Datar / bertekstur / foto / layar perangkat; ada tidaknya pita/bingkai kartu |
| `Keterbacaan label pada ubin` | Label terkecil yang relevan: terbaca di frame utuh / terbaca hanya di ubin (sebut ubinnya) / tetap tidak terbaca `[TIDAK TERBACA]` |
| `Status verifikasi angka` | `tidak ada angka` / `ada angka — BELUM terverifikasi` (bawaan; verifikasi isi adalah jembatan V5 chart2table) / `terverifikasi` hanya bila sudah dicek ke sumber fakta di luar frame |

## 6. Aturan label bukti

- Isian protokol pada dasarnya **`[INFERENSI]`** — penilaian mata
  terstruktur, status [T] permanen.
- Butir yang terjangkar angka `v1`/`v2` (palet yang sepakat dengan
  klaster terukur, transisi yang dikutip dari klasifikasi, skor
  yang dikutip) boleh memakai label bukti ukurnya
  (`[TERBUKTI-FRAME]` untuk yang terukur dari frame oleh tool)
  dengan angka sumbernya disebut.
- Yang terlihat langsung di frame (kutipan teks, posisi subjek,
  isi diagram) = `[TERBUKTI-FRAME]` / `[TERBUKTI-TEKS-LAYAR]`
  sesuai jenisnya.
- Koreksi label `v2` = `[INFERENSI]` selalu — ia penilaian yang
  menantang ukur, bukan ukur baru.
- Yang tidak terbaca = `[TIDAK TERBACA]`; isi tidak ditebak.

## 7. Slot OCR (keputusan D1 — RapidOCR mesin baku, 2026-12-03)

OCR adalah masukan wajib bila mesin tersedia (`ukur_teks_layar.py`);
tanpa OCR, butir teks layar berstatus `[TIDAK TERUKUR — tanpa OCR]`
di Basis bukti. Mesin baku sudah diputuskan Owner (keputusan D1,
2026-12-03): **RapidOCR** (`rapidocr-onnxruntime`, teruji 1.4.4)
terpasang di `~/venv-analyzer`; jalankan skrip dengan
`~/venv-analyzer/bin/python -I` — interpreter sistem tidak membawa
mesinnya. `pytesseract`+biner tesseract adalah cadangan (biner
tesseract TIDAK terpasang di mesin ini). Model PP-OCRv4 andal untuk
aksara Latin/CJK; aksara lain terbaca sebagai sampah. Bila OCR
tersedia, hasil kotaknya masuk sebagai masukan pada dua tempat —
hierarki teks butir 5 (ukuran kotak = hierarki terukur) dan pemicu
blok diagram §5 — tanpa mengubah butir lain. Protokol ini sendiri
tetap berjalan dengan bacaan mata pada frame/ubin (butir 5); tidak
ada langkah protokol yang menunggu OCR.

## 8. Batas yang dikenal (dari uji penerimaan V4, 2026-12-02)

Rincian angka dan catatan frame uji: berkas uji paket V4 di folder
riset analyzer (`uji-v4.md`).

- Pemicu penanda `diagram` `v1` dua arah salahnya terkonfirmasi di
  lapangan (positif palsu pada lanskap datar; negatif palsu pada
  diagram garis tipis) — karena itu §5 menempatkan vonis di
  protokol, bukan di penanda.
- Palet `v1` tersimpan per shot, bukan per frame contoh: aturan
  sintesis adegan §2.5 bekerja pada perbandingan dominan antar
  frame contoh secara mata + palet shot sebagai jangkar; kandidat
  di dalam shot tidak punya angka palet per frame untuk dikutip —
  dicatat sebagai keterbatasan keluaran `v1` saat ini.
- Koreksi label `v2` di uji V4 terkonsentrasi pada tiga penyebab
  §4.8(a–c) — pola yang sama dengan utang kalibrasi V2; koreksi
  protokol adalah jalur konsumsi yang sah selama utang itu terbuka.
