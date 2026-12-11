# Mode Dokumenter — Planner Shot untuk Rantai Dokumenter

Mode kedua skill ini, di samping mode generate-AI di berkas-berkas lain.
Dipakai bila sumber visualnya **dicari dan dirakit**, bukan di-generate per
prompt: dokumenter arsip/data seperti produksi K9 Lane A. Kegagalan yang
melahirkan mode ini (St. Helens, 2026-12-03): kelas visual diputuskan *di
tengah pencarian* sehingga rencana condong ke footage, citra seismograf
digambar ulang sebagai ilustrasi padahal artefak aslinya ada, dan diagram
timeline tampil sekali lalu tidak kembali. Ketiga kegagalan itu adalah
kegagalan *rencana* — mode ini memindahkan keputusannya ke tempat yang benar:
**kelas visual setiap shot dikunci di rencana, sebelum footage-finder
bergerak.**

## 1. Posisi dalam rantai

```
script-forge (naskah TERKUNCI) → MODE INI (rencana shot) → footage-finder → video-creator Lane A
```

- **Masukan:** naskah terkunci dari script-forge, dirujuk per ID baris
  (`S01`, `S02`, …). Planner tidak menulis ulang isi naskah.
- **Pembanding, bukan penentu:** spesifikasi Lapis K dari video-analyzer
  boleh dibaca sebagai pembanding — misalnya untuk memeriksa apakah kelas
  yang direncanakan masuk akal terhadap video acuan. Ia **tidak** menentukan
  kelas: kelas diputuskan planner dari jenis beat + tabel pemetaan di §3.
  Bila rencana dan Lapis K berbeda, yang berlaku adalah rencana, dan
  perbedaannya dicatat di `catatan` shot terkait.
- **Keluaran:** satu berkas `shot_plan.json` berkontrak (§5) + tabel manusia
  yang dirender dari berkas yang sama. footage-finder mengonsumsi JSON itu
  untuk mengisi shot ber-rute `cari` / `arsip` / `berkas-asli`;
  video-creator Lane A mengonsumsinya untuk shot ber-rute `buat` /
  `generate` dan untuk perangkat berulang. Rencana yang belum LOLOS lint
  tidak turun ke tahap berikutnya.

## 2. Langkah 1 — Tanda jenis beat

Setiap baris/beat naskah diberi satu **jenis beat** menurut bentuk isinya —
bukan fungsi ceritanya (hook/jembatan/kutipan adalah urusan mode tutur
script-forge, bukan planner). Kosakatanya kecil dan tertutup (tujuh jenis):

| Jenis | Definisi | Contoh (St. Helens) |
|---|---|---|
| **LOKASI** | Isi beat adalah tempat: di mana sesuatu berada, menyebar, atau bergerak. | "St. Helens adalah kerucut di Pegunungan Cascade…" (S05) |
| **PERJALANAN** | Isi beat adalah gerak menempuh jalur: seseorang/sesuatu berpindah dari titik ke titik (rute, penyebaran sepanjang lintasan). Bawaan: PETA + `gerak=bangun` (route animation). Ditambahkan (perbaikan C2/A1-A3-A4, 2026-12-03) karena Perlakuan PETA-GERAK sudah memakainya. | Rombongan ilmuwan naik dari kota ke pos pengamatan (contoh ilustratif) |
| **DATA** | Isi beat adalah pengukuran: angka, catatan instrumen, atau hasil ukur yang bisa ditunjuk rekamannya. | "Gempa 4,2 tercatat 20 Maret 1980…" (S06) |
| **RANGKAIAN** | Isi beat adalah satu kejadian dalam urutan kejadian yang lebih besar. | "27 Maret, ledakan uap merobek puncak…" (S07) |
| **ADEGAN** | Isi beat adalah momen yang terjadi di depan mata, tidak terikat urutan dan bukan pengukuran. | Kolom letusan pagi 18 Mei sebagai momen pembuka (S02) |
| **TOKOH** | Isi beat adalah seseorang: siapa dia, apa yang ia lakukan atau alami. | Harry Truman di tepi Danau Spirit (S32) |
| **DOKUMEN** | Isi beat adalah isi sebuah dokumen/liputan: yang tertulis di dalamnya adalah klaimnya. | "Menurut catatan surat kabar The Columbian…" (S34) |

Satu baris bisa dicakup lebih dari satu shot (satu beat DATA + satu beat
RANGKAIAN dari baris yang sama sah — lihat contoh SH06/SH07). Yang wajib:
setiap baris terkunci tercakup minimal satu shot, dan setiap shot menyatakan
jenis beat-nya sendiri.

## 3. Langkah 2 — Keputusan kelas visual, dikunci saat rencana

Kelas memakai kosakata `footage-finder` §3.5 persis (istilah disamakan,
tidak diciptakan ulang di sini):

| Kelas | Arti |
|---|---|
| **FOOTAGE** | Rekaman gerak yang dicari apa adanya (footage stok/arsip bergerak). |
| **POTONGAN-VIDEO** | Potongan dari video/siaran yang sudah ada, dipakai sebagai cuplikan. |
| **ARSIP-STILL** | Foto/gambar arsip diam, dipakai apa adanya (kartu arsip bila perlu dibingkai). |
| **POTONGAN-KORAN** | Potongan koran/media cetak asli, ditampilkan sebagai bukti liputan. |
| **ARTEFAK-DATA** | Berkas data asli: seismogram, grafik instrumen, dokumen data, tabel — dipakai apa adanya. |
| **PETA** | Peta: dibuat dari data peta atau diambil dari sumber peta, membawa posisi/jarak/arah. |
| **SKEMA** | Diagram yang digambar dari angka/fakta di lembar fakta: bagan, penampang, diagram alur. |
| **ILUSTRASI-GENERATE** | Ilustrasi hasil generate AI, untuk isi yang sifatnya ilustratif dan dilabeli sebagai ilustrasi. |
| **ANIMASI** | Grafis bergerak non-data: judul, transisi, ilustrasi bergerak. Animasi *data/mekanisme* (bagan menggambar dirinya, hitungan berjalan) BUKAN ANIMASI — itu SKEMA dengan `gerak=bangun` (Perlakuan SKEMA-GERAK). (perbaikan C2/A1-A3-A4, 2026-12-03) |

**Pemetaan jenis beat → kelas.** Kolom "bawaan" adalah keputusan tanpa
pikir panjang; menyimpang ke kolom "alternatif" sah hanya dengan
`alasan_penyimpangan` tertulis di shot itu.

| Jenis beat | Kelas bawaan | Alternatif yang sah | Catatan |
|---|---|---|---|
| PERJALANAN | **PETA** (`gerak=bangun`: route animation) | FOOTAGE, ARSIP-STILL | Aturan lint sama dengan LOKASI: bukan-PETA tanpa `alasan_penyimpangan` = gagal. (perbaikan C2/A1-A3-A4, 2026-12-03) |
| LOKASI | **PETA** | FOOTAGE, ARSIP-STILL | Foto lokasi hanya bila peta tidak bisa membawa klaimnya (footage-finder §3.5). Lint menggagalkan LOKASI bukan-PETA tanpa alasan. |
| DATA | **ARTEFAK-DATA** (rute `berkas-asli`) | SKEMA (`gerak=bangun`) | SKEMA sah untuk *angka* yang digambar dari lembar fakta; animasi data = SKEMA `bangun`, bukan ANIMASI. ILUSTRASI-GENERATE tidak pernah sah untuk beat DATA. |
| RANGKAIAN | Kelas mengikuti isi event-nya (FOOTAGE / POTONGAN-VIDEO / ARSIP-STILL) **+ perangkat timeline kembali** (§4) | SKEMA (`gerak=bangun`: draw-on/count-up), ANIMASI (hanya untuk grafis non-data) | Untuk event yang tidak terdokumentasi: tampilkan sebagai skema/animasi berlabel, jangan paksakan footage kejadian lain. |
| ADEGAN | **FOOTAGE / POTONGAN-VIDEO / ARSIP-STILL** | ILUSTRASI-GENERATE | Generate hanya bila tidak ada rekaman dan adegannya bukan bukti; wajib berlabel ilustratif. |
| TOKOH | **ARSIP-STILL** (foto orangnya), **POTONGAN-KORAN** (liputan tentangnya) | ILUSTRASI-GENERATE | Tokoh nyata: foto arsip adalah bawaannya. Generate tidak pernah menyamar sebagai foto orang nyata. |
| DOKUMEN | **ARTEFAK-DATA** (dokumen aslinya), **POTONGAN-KORAN** (bila dokumennya liputan media) | — | Keduanya berkas asli; tidak ada alternatif gambar ulang untuk isi dokumen. |

**Aturan kejujuran yang mengikat** (dari footage-finder §3.5 dan doktrin
bukti yang disadur — lihat catatan saduran):

1. **ARTEFAK-DATA selalu berkas asli** — tidak pernah digambar ulang, tidak
   pernah di-generate ulang, dengan alasan apa pun. Bila tampilannya perlu
   dibingkai, ia menjadi kartu arsip; isinya tidak berubah.
2. **Bukti lemah ditampilkan jujur sebagai bukti lemah.** Bila rekaman suatu
   kejadian tidak ada atau tidak terbukti, shot-nya dialihkan ke diagram,
   dokumen sumber, atau kartu era yang menyebut tempat/waktu apa adanya —
   bukan ke footage kejadian lain yang mirip, dan bukan ke generate
   fotorealistis yang menyamar sebagai rekaman.
3. **Ilustrasi generate tidak menyamar sebagai bukti.** Ia sah untuk isi
   ilustratif dan dilabeli ilustrasi; ia gugur sebagai kelas begitu shot-nya
   berfungsi sebagai bukti (data, dokumen, koran, foto tokoh nyata).

### Rute REKONSTRUKSI — kejadian yang dibangun ulang (rekonstruksi v1, 2026-12-03)

**[T] — belum ada produksi pembuktian yang lolos G-HUMAN dengan shot rekonstruksi.** Bukti kemampuan v1 ada di `workspace/uji-rekonstruksi/` (satu klip parallax + satu klip threejs); render bukti bukan produksi pembuktian.

Kelas visual di §3 tidak bertambah. **REKONSTRUKSI adalah rute bernama**
(rute pengisiannya hidup di footage-finder §3.5) untuk beat yang isinya
kejadian/mekanisme/ruang yang harus *dibangun ulang* karena rekaman
aslinya tidak ada atau tidak terjangkau — bentuk bernama dari "animasi
berlabel" yang selama ini hanya disebut sepintas di baris RANGKAIAN §3.
Dua mesin, dipilih dari **bentuk isi beat**:

| Bentuk isi beat | Mesin | Kelas & gerak di rencana |
|---|---|---|
| Momen yang bahan datarnya ada (foto/ilustrasi peristiwa/tempatnya) dan kamera cukup mendekat/menggeser di atasnya | **PARALLAX-2.5D** | Kelas still-nya (ARSIP-STILL / ILUSTRASI-GENERATE); `gerak=parallax` |
| Klimaks kejadian di ruang yang tak terjangkau footage (kabin pesawat di dalam badai, ruang tertutup, bawah air/tanah) | **THREEJS-3D** | ANIMASI, `rute: buat`, `gerak=isi` |
| Mekanisme di dalam ruang: cara kerja alat/kunci/sistem, sebab-akibat yang bagian-bagiannya bergerak | **THREEJS-3D** | ANIMASI, `rute: buat`, `gerak=isi` |
| Gerak menembus ruang / perjalanan yang sudut pandangnya harus berubah selama shot | **THREEJS-3D** | ANIMASI, `rute: buat`, `gerak=isi` |
| Angka, dokumen, rekaman instrumen | **dilarang** | ARTEFAK-DATA / SKEMA (aturan kejujuran 1–3) |

**Larangan keras pemilihan mesin.** Parallax adalah gerak *di atas gambar
datar*: sudut pandang tidak berubah dan tidak ada objek yang berakting.
Beat yang menuntut kamera mengorbit/melihat sisi lain objek, menembus
ruang, atau objek/figur bergerak di dalam ruang **tidak boleh**
direncanakan sebagai parallax — itu wilayah THREEJS-3D, dan memaksakan
parallax di sana menghasilkan persis kegagalan "slide bergerak" yang
dikritik pada film Juliane-Fern. Sebaliknya, beat yang bahan datarnya
kuat tidak dinaikkan ke threejs tanpa alasan: threejs adalah mesin
termahal di rute ini dan pemilihannya beralasan tertulis di `catatan`
shot (biaya G-BIAYA di video-creator berlaku).

**Spesifikasi rencana.** Shot yang memakai rute ini memuat bidang
`rekonstruksi` (kontrak §5):

```json
"rekonstruksi": {
  "mesin": "parallax-2.5d | threejs-3d",
  "acuan_ref": "id aset still dasar (parallax) / bahan acuan pemodelan (threejs)",
  "panggung_ref": "id panggung 3D terkunci seri (khusus threejs; null untuk parallax)",
  "label_layar": "REKONSTRUKSI"
}
```

Aturan yang mengikat perencana:

1. **Klimaks kejadian yang tak terjangkau footage direncanakan sebagai
   rekonstruksi sejak rencana** — bukan ditemukan sebagai celah di tengah
   pencarian. Beat ADEGAN/RANGKAIAN yang momen puncaknya tidak mungkin
   punya rekaman (detik-detik kecelakaan, mekanisme gagal, momen di
   ruang tertutup) adalah kandidat bawaan rute ini.
2. **Label kejujuran medium dikunci di rencana.** `label_layar` wajib
   terisi untuk setiap shot rekonstruksi; rekonstruksi tidak pernah
   menyamar sebagai rekaman asli (selaras aturan kejujuran 2 di atas dan
   perlakuan generate AI di footage-finder).
3. **Figur manusia dalam rekonstruksi tanpa wajah atau siluet** —
   termasuk figur 3D (register manekin monokrom, lihat video-creator
   Lane A §5a). Tokoh nyata tidak dimodelkan berwajah.
4. **Akurasi dibangun dari acuan, bukan ingatan.** `acuan_ref` menunjuk
   bahan yang digerbangi footage-finder (still dasar untuk parallax;
   foto acuan pemodelan untuk threejs). Varian kendaraan, tata ruang,
   dan arah geografi adegan mengikuti acuan itu; yang tidak ada acuannya
   dinyatakan di `catatan` sebagai zona rekonstruksi bebas, bukan fakta.
5. **Gerak threejs adalah `isi`, bukan `bangun`.** Klip threejs bergerak
   di dalam isinya seperti footage; yang membedakannya dari FOOTAGE
   adalah kelasnya (ANIMASI), rutenya (`buat`), dan bidang
   `rekonstruksi`-nya. Parallax tetap `gerak=parallax` (§3a).

### Sadar-alat — metode eksekusi konkret per shot (perintah Owner, 2026-12-03 21:51)

Kelas visual menjawab *jenis gambar apa*; ia tidak menjawab *dibuat
dengan alat apa dan oleh siapa*. Planner mode ini **sadar-alat secara
eksplisit**: setiap shot menamai **metode eksekusi konkretnya** dari
inventaris kemampuan yang benar-benar kita miliki — bukan metode yang
dibayangkan ada. Shot tanpa metode bernama adalah rencana yang belum
lengkap (lint `tanpa-metode`, §5).

Kosakata metode (tertutup; metode di luar daftar ini tidak sah):

| `metode` | Alat konkret | `pengeksekusi` bawaan | Melayani |
|---|---|---|---|
| `FOOTAGE-CARI` | Pencarian footage-finder (stok/arsip daring, gerbang G-FOOTAGE) | `footage-finder` | FOOTAGE / POTONGAN-VIDEO, `rute: cari` |
| `FOOTAGE-ARSIP-LOKAL` | Berkas footage yang sudah ada di arsip lokal produksi (tanpa pencarian baru) | `agen-produksi` | FOOTAGE / POTONGAN-VIDEO, `rute: arsip` (nama resmi ditambahkan tahap 3, 2026-12-03 — temuan Sonnet T2) |
| `POTONGAN-VIDEO-ARSIP` | Potong dari video panjang/arsip yang sudah di tangan (EDL + potong) | `agen-produksi` | POTONGAN-VIDEO, `rute: arsip` |
| `ARSIP-STILL` | Foto/dokumen gambar arsip (footage-finder atau arsip lokal) | `footage-finder` | ARSIP-STILL / POTONGAN-KORAN |
| `ARTEFAK-DATA-ASLI` | Berkas asli apa adanya (grafik instrumen, dokumen, tangkapan data) | `agen-produksi` | ARTEFAK-DATA, `rute: berkas-asli` |
| `PETA-VEKTOR` | Renderer `scripts/peta_gerak.py` (peta garis dari data geo asli) | `agen-produksi` | PETA |
| `PETA-GERAK` | Renderer yang sama, mode bangun gerak (fly-to / route build) | `agen-produksi` | PETA dengan `gerak=bangun` |
| `PETA-SATELIT` | Alas citra satelit terbuka pada renderer yang sama (`alas: satelit`; ekstensi selesai & terbukti pada render bukti Peraliya, 2026-12-03 — cache citra bersifat lokal per lingkungan, lihat aturan 4) | `agen-produksi` | PETA yang klaimnya menuntut citra permukaan asli |
| `PETA-V4` | Renderer peta map-timeline `proyek-pilot/peta/render_peta_dunia_1204_v4.py` + mesin v4 (base 3840×2160, wash cat air, border aktif + tetangga, M1/M2) — BUKAN `peta_gerak.py` | `skrip-renderer` | PETA map-timeline (rencana ber-`format: "map-timeline"`) |
| `SKEMA` | Pembangun skema produksi (skrip grafis produksi) | `agen-produksi` | SKEMA diam (wajib `alasan_diam`) |
| `SKEMA-GERAK` | Pembangun skema yang sama, mode bangun bertahap | `agen-produksi` | SKEMA dengan `gerak=bangun` |
| `PARALLAX-2.5D` | Jalur parallax Lane A (peta kedalaman + lapis + komposit) | `agen-produksi` | Still/ilustrasi dengan `gerak=parallax` (Rute REKONSTRUKSI) |
| `THREEJS-3D` | Adegan threejs-scenes + render headless deterministik | `agen-produksi` | ANIMASI rekonstruksi ruang/aksi (Rute REKONSTRUKSI) |
| `ANIMASI-2D` | Grafis bergerak 2D non-data/non-3D (Remotion/komposit kode: judul bergerak, grafis penjelas non-skema) | `agen-produksi` | ANIMASI, `rute: buat` (nama resmi ditambahkan tahap 3, 2026-12-03 — temuan Sonnet T2) |
| `ILUSTRASI-PROSEDURAL` | Ilustrasi digambar prosedural dengan kode (bukan generate AI), berlabel ilustrasi | `agen-produksi` | ILUSTRASI-GENERATE, `rute: buat` (nama resmi ditambahkan tahap 3, 2026-12-03 — temuan Sonnet T2; pola substitusi berlabel pada St. Helens v2 C2-02) |
| `GEMINI-GENERATE` | Gemini web — gambar diam (generate AI) | **`kowalski-browser`** | ILUSTRASI-GENERATE, `rute: generate` |
| `I2V` | Image-to-video dari still yang disetujui (Flow/Veo lewat browser Kowalski) — untuk beat klimaks ilustrasi (Standar eksekusi ILUSTRASI butir 7) | **`kowalski-browser`** | ILUSTRASI-GENERATE, `rute: generate`, `gerak=isi` (nama resmi ditambahkan tahap 3, 2026-12-03 — temuan Sonnet T2) |

Aturan memilih (dari niat beat, sesudah kelas dikunci):

1. **Metode mengikuti kelas + rute + gerak**, sesuai kolom "Melayani".
   Kombinasi yang tidak konsisten (mis. ARTEFAK-DATA dengan metode
   generate, PETA diam dengan metode PETA-GERAK) = lint
   `metode-tak-sesuai-kelas`.
2. **`pengeksekusi` dicatat per shot, tidak diasumsikan.** Nilai sah:
   `agen-produksi` · `footage-finder` · `kowalski-browser` ·
   `skrip-renderer`. Bawaan tabel boleh diganti hanya bila penggantinya
   benar-benar memegang alatnya, dan penggantian itu terlihat di rencana.
3. **GEMINI-GENERATE dan I2V selalu ber-`pengeksekusi: kowalski-browser`.**
   Generate gambar diam dan generate klip I2V hanya bisa dieksekusi
   tangan browser Kowalski — agen produksi tidak memegang aksesnya
   (tembok C-09/C2-02: shot GENERATE mati dua kali di dalam sesi agen
   produksi pada St. Helens v1/v2). Menulis pengeksekusi lain untuk
   metode ini = lint `generate-salah-pengeksekusi`. Dengan pengeksekusi
   tercatat di rencana, jeda delegasi antar-tahap (bentuk orkestrasi
   rantai) mengarahkan shot itu ke Kowalski pada titik delegasinya,
   bukan menemukannya gagal di tengah produksi.
4. **PETA-SATELIT dirujuk dengan sadar statusnya.** Ekstensi renderernya
   selesai dan terbukti (render bukti Peraliya di atas citra Sentinel-2
   cloudless, 2026-12-03); tetapi cache citranya bersifat lokal per
   lingkungan — planner mencatat di `catatan` fallback-nya (PETA-VEKTOR)
   bila lingkungan produksi tidak memegang cache wilayah shot itu.
5. **Metode baru masuk kosakata hanya lewat perubahan skill ini** —
   planner tidak mengarang nama metode di rencana; kemampuan yang belum
   punya nama di tabel ini belum bisa direncanakan.
6. **Shot dua langkah ditulis sebagai dua langkah.** Shot yang
   eksekusinya bertahap — bawaan: still di-generate lalu diberi gerak
   parallax — menulis `metode` dan `pengeksekusi` sebagai **list sama
   panjang**, berpasangan per posisi: `"metode": ["GEMINI-GENERATE",
   "PARALLAX-2.5D"], "pengeksekusi": ["kowalski-browser",
   "agen-produksi"]`. Bentuk ini menjaga ketergantungan pada Kowalski
   tetap terlihat di rencana (ia tidak boleh tenggelam ke dalam satu
   kolom tunggal). Setiap langkah diperiksa lint satu per satu:
   kosakata, konsistensi kelas/rute/gerak, dan aturan pengeksekusi
   generate berlaku per langkah.
7. **Pengecualian map-timeline (2026-12-08, MENGIKAT).** Rencana
   ber-`format: "map-timeline"` (rencana ditulis ulang memakai
   map-timeline §0/§4/§5/§6) memakai metode `PETA-V4` untuk semua shot
   PETA — **PETA-SATELIT DILARANG** (citra satelit modern = anakronisme
   untuk 1204) dan `PETA-VEKTOR`/`PETA-GERAK` JANGAN ditulis untuk shot
   map-timeline (alatnya berbeda: base peta v4, bukan `peta_gerak.py`).
   Keadaan peta v4 dicatat di `catatan` per shot (`panel_ck`,
   `polity_aktif`, `border_tampak`, `m1_m2`) + `catatan_rencana`
   sampai skema diperluas dengan field resmi; lint `rencana_cek.py`
   menolak `PETA-SATELIT` pada rencana map-timeline.

### Standar eksekusi PETA

Kelas dikunci di rencana (§3); cara peta itu *dibuat* diatur di sini, dan
standar yang sama berlaku di footage-finder §3.5. Peta yang tidak memenuhi
standar ini **tidak memenuhi kelas PETA**, betapapun miripnya ia dengan
peta.

1. **Hanya dari data geografis asli.** Peta dirender dari data Natural
   Earth / OpenStreetMap (atau sumber data geo terbuka yang setara):
   garis pantai dan batas mengikuti datanya, label bersih dan terbaca
   pada resolusi tayang. Peta sketsa tangan, peta hasil generate gambar,
   dan peta yang digambar dari ingatan **bukan** kelas PETA — vonis
   G-HUMAN atas peta kawasan St. Helens v2 (2026-12-03) adalah
   pelajarannya: coretan yang "mirip peta" gugur sebagai peta.
2. **Satu spec terstruktur per peta.** Setiap peta dinyatakan dulu sebagai
   spec tertulis: jenisnya (rute / titik / lokator), daftar pemberhentian
   atau titiknya, wilayah cakupannya, dan temanya. Spec adalah artefak
   rencana — dirujuk dari `shot_plan.json` dan disimpan bersama berkas
   produksi, bukan tersebar di kode gambar ad hoc per peta.
3. **Renderer deterministik, tema terkunci.** Peta dirender dari spec-nya
   oleh prosedur yang sama setiap kali: spec yang sama menghasilkan peta
   yang sama. Gaya peta (palet, tipografi label, bobot garis) dinyatakan
   sebagai **tema yang dikunci per seri/produksi** sebelum peta pertama
   dibuat, dan semua peta dalam satu produksi memakai tema itu.
4. **Baris sumber wajib.** Setiap peta memuat baris sumber datanya (mis.
   "Data: Natural Earth · © OpenStreetMap contributors") di frame atau
   pada kartu pendampingnya — peta tanpa sumber yang bisa ditunjuk tidak
   turun ke produksi.
5. **Yang gagal dicocokkan dilaporkan, bukan ditebak.** Tempat, label,
   atau fitur yang tidak ditemukan di data dilaporkan tertulis di catatan
   produksi (dan di `catatan` shot terkait). Mengarang posisi tempat agar
   peta tampak lengkap dilarang.
6. **Geometri rute adalah geometri aslinya.** Bila peta menampilkan jalur
   — rel, jalan, lintasan — jalurnya wajib digambar dari geometri asli
   jalur itu (trek GeoJSON/GPX, atau way jalur itu dari data OSM), bukan
   garis penghubung lurus antar-kota. Pada jalur pesisir, garis lurus
   antar-pemberhentian memotong teluk dan daratan: itu bukan soal rapi,
   itu salah. Garis penghubung lurus hanya sah bila peta dinyatakan
   eksplisit di spec-nya sebagai diagram rute skematis yang tidak
   mengklaim geometri.
7. **Peta ukur presisi tetap programatik.** Peta yang klaimnya adalah
   ukuran (strip kawasan dengan ukur jarak, penampang berskala) digambar
   programatik langsung dari data dengan skala yang dinyatakan — bukan
   dari template peta umum dan bukan dari pola spec rute/titik di atas.

8. **Margin aman teks dan larangan kode internal.** (perbaikan C1/A2,
   2026-12-03) Semua teks pada peta — judul, label, callout, baris
   keterangan/sumber — berada di dalam area aman judul (inset 5% dari area
   gambar 7/8 atas, di atas pita subtitle 1/8); label panjang dibungkus
   atau dikecilkan, tidak dibiarkan keluar tepi. Loop QC still memeriksa
   glyph terpotong (insiden: judul peta "PUERTO INCA" ter-render "PUERTO
   IN"). Setiap field teks di spec PETA (judul, label, keterangan) juga
   tunduk pada larangan ID internal dan istilah kerja (script-forge
   SKILL §11 butir 14; video-creator cek `teks-bocor`): catatan kaki
   Peraliya "perlakuan konflik K1 pada lembar fakta" adalah contoh yang
   tidak boleh terulang.

Pengemasan butir 2–5 adalah saduran pola kerja skill peta berbasis data
yang dinilai pada riset 2026-12-03
(`riset-peta-diagram-data/riset-skill-peta-ilustrasi.md`): metodenya
ditulis ulang di sini dengan kata sendiri; tidak ada teks atau kode donor
yang disalin.

### Perlakuan PETA-GERAK

**[T] — belum ada produksi pembuktian yang lolos G-HUMAN dengan peta/skema bergerak.** Standar ini hipotesis terarah, bukan praktik terbukti. (perbaikan C2/A1-A3-A4, 2026-12-03)

Bawaan (perbaikan C2/A1-A3-A4, 2026-12-03): peta untuk beat LOKASI/PERJALANAN memakai `gerak=bangun` (fly-to / route animation); `diam` sah hanya dengan `alasan_diam`.

Standar eksekusi PETA di atas mengatur peta sebagai gambar; sub-bab ini
mengatur peta sebagai *gerakan*. Perlakuan gerak adalah lapisan di atas
standar itu — ia tidak melonggarkan satu pun syarat datanya. Peta yang
bergerak tetap dirender dari data geografis asli, dari spec yang sama,
dengan tema terkunci yang sama; yang ditambah hanyalah perilaku kamera
dan elemennya dari waktu ke waktu.

1. **Gerak diputuskan per maksud beat, dan dicatat di spec.** Tidak
   semua peta bergerak; jenis geraknya mengikuti apa yang sedang
   dilakukan narasi pada beat itu:
   - Beat **PERJALANAN** → *route animation*: garis jalur menggambar
     dirinya sendiri mengikuti arah perjalanan yang diceritakan, dan
     kamera menyusuri jalur itu.
   - Beat **LOKASI** → *fly-to*: kamera terbang/menggeser dan
     memperbesar dari cakupan sebelumnya ke titik lokasi, diakhiri
     *marker drop* pada titik itu.
   - Beat **DATA/UKUR** → paling jauh *push-in* pelan (dorongan kamera
     perlahan ke wilayah ukur). Presisi baca tidak pernah dikorbankan
     demi gerak: peta yang klaimnya angka tidak dianimasikan melampaui
     dorongan ini.
   - Peta lokator pembuka boleh membuka dengan zoom dari cakupan lebar
     (negara/kawasan) masuk ke wilayah cerita.
2. **Komponen bernama.** Perlakuan ini dirakit dari komponen-komponen
   bernama baku: *fly-to* (kamera terbang ke fokus), *fly-along* atau
   *route tracking* (kamera menyusuri jalur mengikuti tepi depan garis
   yang sedang terungkap), *route animation* (garis menggambar diri),
   *spotlight dimming* (redup focus + context), *marker drop* (pin jatuh
   pada titiknya), dan *label callout* (label yang muncul terkunci ke
   titiknya sesudah pin mendarat). Spec peta menyebut komponen mana saja
   yang dipakai shot itu — shot yang spec-nya tidak menyebut komponen
   gerak **ditolak lint kecuali `alasan_diam` ditulis** (sebelumnya: dirender diam). (perbaikan C2/A1-A3-A4, 2026-12-03)
3. **Spec diperluas dengan larik `beats`.** Bila sebuah peta
   diperlakukan PETA-GERAK, spec-nya (standar PETA butir 2) memuat satu
   larik `beats` — urutan ketukan cerita di atas peta itu, sejajar
   *story-map beats* dalam praktik peta animasi. Setiap beat menyatakan:
   **target kamera** (jenis geraknya — *fly-to* ke titik, atau
   *fly-along* menyusuri segmen jalur — beserta titik/segmen tujuannya),
   **durasi hold** (berapa lama frame akhir beat itu ditahan untuk
   dibaca), **pin dan label** yang jatuh pada beat itu, dan **segmen
   rute** yang digambar pada beat itu. Gerak peta adalah **interpolasi
   atas larik ini** — kamera, garis, pin, dan redup semuanya diturunkan
   dari beat yang sedang berjalan — bukan berkas animasi terpisah dan
   bukan keyframe yang diatur di luar spec. Mengganti isi larik `beats`
   menghasilkan urutan gerak yang baru dari peta yang sama; mengedit
   gerak selalu berarti mengedit larik ini lalu render ulang.
4. **Spotlight dimming (focus + context).** Elemen yang sedang dibahas
   — jalur, titik, atau wilayah fokus — tampil pada **opacity penuh
   (1,0)** dan tersorot; seluruh isi peta di luar fokus diredupkan.
   Kadar redupnya satu ketentuan: nilai rujukan bakunya adalah konteks
   pada **opacity ±0,35** dari tampil normal, dengan rentang kerja yang
   diterima **0,35–0,55** — nilai persisnya dipilih sekali per produksi,
   dinyatakan di spec, dan konsisten dalam satu produksi itu. Redup
   tidak boleh mengaburkan label yang masih dirujuk narasi pada beat
   itu: yang masih disebut, tetap terbaca.
5. **Rupa peta daring populer, data tetap data terbuka.** Tampilan yang
   dituju adalah rupa yang penonton kenal dari peta daring populer —
   jalan bertingkat, garis pantai bersih, label rapi — tetapi rupa itu
   dibangun dengan menstyling data OpenStreetMap / Natural Earth kita
   sendiri. Ubin peta Google tidak dipakai (lisensi), dan baris sumber
   tetap wajib tampil seperti pada peta diam (standar PETA butir 4).
6. **Google Earth Studio bukan jalur produksi.** Betapapun
   sinematiknya hasil kamera di atas citra Earth, jalur itu tertutup di
   sini: syarat pemakaian Google atas konten Earth melarang tujuan
   komersial/promosi, mewajibkan atribusi yang tidak boleh diubah, dan
   meminta persetujuan untuk pemakaian film — zona yang tidak bisa
   dipegang kanal yang berpotensi termonetisasi. Fotorealisme peta
   bukan kebutuhan kelas ini; bila ada usulan memakai Earth Studio
   (atau hasil rendernya) untuk shot PETA, usulan itu ditolak dengan
   merujuk butir ini, dan kebutuhan visualnya dipenuhi dari data
   terbuka menurut butir 5.
7. **Geometri gerak adalah geometri asli.** *Route animation*
   menyusuri geometri jalur yang sesungguhnya — way/trek yang sama yang
   diwajibkan standar PETA butir 6. Garis yang menggambar diri tetap
   tidak boleh memotong teluk atau daratan; aturan geometri rute berlaku
   penuh untuk geraknya, bukan hanya untuk gambar akhirnya.
8. **Keterbacaan di atas gerak.** Setiap gerakan berakhir pada frame
   diam yang terbaca: kamera berhenti, dan label serta penanda pada
   frame akhir mendapat waktu baca yang cukup sebelum shot berganti.
   Durasi gerak proporsional terhadap durasi shot dan tidak memakan
   waktu baca itu. Pin dan label muncul **berurutan mengikuti urutan
   narasi** — titik yang disebut belakangan muncul belakangan — bukan
   tampil serentak di awal shot.
9. **Stutter 12 fps pada lapisan grafis (opsional).** Ciri gerak grafis
   explainer yang dikenal penonton adalah lapisan grafisnya — pin,
   garis rute, label — digerakkan tersentak pada **12 fps** di dalam
   edit yang berjalan mulus, sementara gerakan kamera dan peta dasar
   tetap halus. Perlakuan ini boleh diambil bila register seri
   menginginkannya: keputusannya (ambil / tidak) dicatat di spec per
   produksi dan berlaku konsisten untuk semua peta gerak produksi itu
   — tidak dicampur per shot. Stutter tidak pernah diterapkan pada
   angka atau label yang sedang harus dibaca presisi.
10. **Peta hidup di area gambar.** Perlakuan gerak berlangsung di dalam
   area gambar pada tata letak pita subtitle (7/8 tinggi frame; pita
   terbawah khusus subtitle narasi). Gerakan kamera peta mengubah apa
   yang terlihat *di dalam* area itu dan tidak mengubah komposisi di
   luar area gambar.

Perlakuan ini ditetapkan dari arahan Owner (2026-12-03) atas keluarga
*map animation* dalam praktik dokumenter; komponennya dinamai di sini
agar dapat dirujuk persis dari spec peta dan rencana shot. Pengemasan
butir 3 (larik `beats` sebagai sumber kebenaran gerak), nilai rujukan
focus + context pada butir 4, kosakata komponen pada butir 2, dan ciri
stutter 12 fps pada butir 9 adalah saduran metode skill *map-animation*
(iart-ai) yang dinilai pada riset 2026-12-03
(`riset-peta-diagram-data/riset-skill-peta-animasi.md`): metodenya
ditulis ulang dengan kata sendiri; skill-nya adalah resep tanpa mesin
render dan tidak diadopsi sebagai alat — renderer peta gerak tetap
dibangun di atas renderer peta deterministik kita menurut standar
PETA.

**Renderer: `scripts/peta_gerak.py`** (dibangun 2026-12-03, keputusan
Owner). Renderer bernama untuk perlakuan ini: satu spec JSON per peta
(termasuk larik `beats` butir 3 dan `redup_konteks` butir 4) dirender
deterministik menjadi MP4 1920×1080 di area gambar pita, dari data
Natural Earth + OSM, dengan tema terkunci per seri (tema pertama:
`krem-peraliya`). **Pengecualian map-timeline: renderer ini BUKAN
renderer map-timeline — peta map-timeline dirender oleh
`proyek-pilot/peta/render_peta_dunia_1204_v4.py` + mesin v4
(metode `PETA-V4`, aturan 7 di atas).** Komponen v1: fly-to + marker drop, route animation
dari geometri jalur asli (diselesaikan dari graf way OSM — bukan
garis lurus), fly-along, spotlight dimming, label callout; semua teks
dijepit ke area aman butir 8 standar PETA dan baris sumber selalu
tampil. Cara pakai, format spec lengkap, dan batasan v1:
`references/peta-gerak.md`; contoh spec yang sudah dirender:
`references/contoh-spec-peta-gerak-peraliya.json`. Status perlakuan
ini tetap **[T]** sampai ada produksi peta-gerak yang lolos G-HUMAN —
render bukti renderer bukan produksi pembuktian.

### Standar eksekusi SKEMA

Skema — diagram, garis waktu, kartu data — dibangun dengan disiplin
sumber-teks, bukan digambar bebas per produksi.

1. **Sumber teks adalah satu-satunya kebenaran.** Setiap skema ditulis
   dulu sebagai sumber teks terstruktur (Mermaid, DOT, atau DSL
   deklaratif sejenis) yang menyatakan isinya: simpul, urutan, angka,
   label. Sumber teks itulah yang di-review, di-version, dan disimpan;
   gambar tayang adalah render darinya. Menggambar skema langsung sebagai
   gambar, atau mengedit gambar hasilnya tanpa mengubah sumber teksnya,
   dilarang — gambar dan sumber yang berpisah akan berbeda pada produksi
   berikutnya.
2. **Render deterministik.** Sumber yang sama, dirender dengan prosedur
   yang sama, menghasilkan skema yang sama. Perbaikan selalu lewat sumber
   teks lalu render ulang — tidak pernah lewat menambal gambar hasil.
3. **Jenis diagram dipilih dari maksud beat, bukan kebiasaan.** Tabel
   keputusannya:

   | Maksud beat | Bentuk skema |
   |---|---|
   | Rangkaian kejadian menurut waktu | Garis waktu (timeline sekuens) |
   | Sebab → akibat, mekanisme, alur proses | Diagram alir berpanah |
   | Perbandingan atau besaran angka | Kartu data / chart dari angka lembar fakta |
   | Struktur, susunan, bagian-dari | Diagram susunan / hierarki |
   | Isi yang rekaman datanya ada | Bukan skema — itu ARTEFAK-DATA (aturan kejujuran 1 di atas) |

4. **Penyampaian data: angka tinggal di field nilai.** Bila skema
   menyampaikan data (kartu data, chart, garis waktu berangka), ia
   dinyatakan dalam pola deklaratif: sebuah **template** (garis waktu
   sekuens, kartu data grid, dsb.) + **field terstruktur per item**
   (label, nilai, keterangan) + **blok tema yang dikunci satu film**
   (palet dan font dinyatakan sekali, dipakai semua skema produksi itu).
   Angka ditulis satu kali di field nilainya dan dirender oleh prosedur
   dari field itu; **angka tidak pernah digambar bebas** sebagai teks
   karangan pada gambar. Atribusi sumber angka tinggal di field
   keterangan itemnya dan tampil bersama angkanya.
5. **Perangkat berulang dari satu berkas sumber.** Garis waktu progres
   dan perangkat SKEMA berulang lain (§4) dibangun dari **satu berkas
   sumber** yang memuat seluruh penanda/rangkaiannya; setiap kemunculan
   adalah render dari sumber yang sama dengan **status penanda per
   kemunculan** dinyatakan di sumber itu (penanda mana yang aktif/maju
   pada kemunculan ke-n). Menulis ulang garis waktu per kemunculan —
   sembilan berkas untuk sembilan kali tampil — dilarang: di situlah
   progres dan gaya berdrift antar-kemunculan.
6. **Loop QC skema wajib sebelum rakit.** Setiap skema melewati: render →
   periksa visual hasilnya (label terpotong? tumpang tindih? angka
   terbaca pada resolusi tayang? arah alur benar?) → perbaiki di sumber
   teks → render ulang. Skema yang belum melewati loop ini tidak masuk
   perakitan.

7. **Margin aman teks dan larangan kode internal.** (perbaikan C1/A2,
   2026-12-03) Semua teks skema — judul, label, callout, keterangan/baris
   sumber — berada di dalam area aman judul (inset 5% dari area gambar
   7/8 atas); label panjang dibungkus atau dikecilkan, tidak keluar tepi,
   dan loop QC butir 6 memeriksa glyph terpotong (insiden "PUERTO INCA"
   → "PUERTO IN"). Setiap field teks di spec SKEMA (judul, label,
   keterangan) tunduk pada larangan ID internal dan istilah kerja
   (script-forge SKILL §11 butir 14; video-creator cek `teks-bocor`);
   catatan kaki Peraliya "perlakuan konflik K1 pada lembar fakta" adalah
   contoh yang tidak boleh terulang.

Butir 1–3 adalah saduran prinsip sumber-teks diagram dan tabel keputusan
jenis diagram; butir 4 adalah saduran pola DSL deklaratif + template +
blok tema dari mesin infografik yang dinilai pada riset yang sama
(`riset-peta-diagram-data/riset-skill-diagram-data.md`); butir 6 adalah
saduran loop periksa-sendiri render → periksa visual → perbaiki. Semua
ditulis ulang sebagai metode; alat dan kode donornya tidak diadopsi dan
tidak disalin.

### Perlakuan SKEMA-GERAK

**[T] — belum ada produksi pembuktian yang lolos G-HUMAN dengan peta/skema bergerak.** (perbaikan C2/A1-A3-A4, 2026-12-03)

Bawaan (perbaikan C2/A1-A3-A4, 2026-12-03): SKEMA untuk beat RANGKAIAN/DATA memakai `gerak=bangun` (draw-on / count-up); `diam` sah hanya dengan `alasan_diam`.

Standar eksekusi SKEMA di atas mengatur skema sebagai gambar; sub-bab
ini mengatur skema sebagai *gerakan* — pasangan gerak kelas SKEMA,
sejajar Perlakuan PETA-GERAK untuk kelas PETA. Ia adalah lapisan di
atas standar itu: disiplin datanya tidak berubah (angka tetap tinggal
di field nilai, atribusi tetap tampil bersama angkanya, tema tetap
terkunci satu film); yang ditambah hanyalah perilaku elemennya dari
waktu ke waktu. Keluarganya dalam praktik adalah *animated data
visualization* dan *motion infographic* untuk data, serta *draw-on
schematic* untuk skematik.

1. **Komponen bernama.** Perlakuan ini dirakit dari komponen-komponen
   bernama baku: *draw-on* (garis/elemen menggambar dirinya sendiri),
   *count-up* atau *number ticker* (angka menghitung naik ke
   nilainya), *bar grow* dan *line reveal* (batang tumbuh dari sumbu,
   garis terungkap mengikuti sumbu waktu), *staggered cascade reveal*
   (elemen saudara muncul berjenjang satu kurva masuk), *flowing dash*
   dan *traveling dots* (garis putus mengalir dan titik berjalan pada
   panah/konektor), *marker pop-in* (penanda muncul di posisinya),
   *highlight & grey-out* (satu seri tersorot, sisanya abu — gerak
   perhatian, bukan gerak objek), dan **sinkronisasi beat narasi**
   (gerak dikunci ke beat yang sedang dinarasikan, bukan berjalan
   bebas). Spec skema menyebut komponen mana yang dipakai tiap elemen.
2. **Disiplin determinisme: nilai adalah fungsi frame.** Setiap nilai
   visual pada setiap saat — posisi, panjang goresan, angka yang
   tampil, opacity — adalah **fungsi murni dari nomor frame**. Animasi
   yang bergantung pada jam dinding, timer pustaka, atau loop animasi
   bawaan alat dilarang: render ulang dari spec yang sama wajib
   menghasilkan gerak yang identik, dan gerak harus bisa diinspeksi
   frame per frame. Inilah yang membuat loop QC butir 6 mungkin.
3. **Kontrak spec: blok `gerak` + daftar `kemunculan[]`.** Spec SKEMA
   statis (standar SKEMA butir 4) diperluas dua hal. Pertama, satu blok
   **`gerak`** yang menyatakan per elemen: komponen geraknya (butir 1),
   durasinya, dan urutannya terhadap elemen lain — urutan bangun skema
   adalah bagian dari spec, bukan improvisasi saat render. Kedua, untuk
   perangkat berulang (§4), daftar **`kemunculan[]`** yang menyatakan
   status progres pada setiap kemunculan (penanda mana sudah selesai,
   mana aktif, mana belum) — pola yang sama dengan larik `beats` pada
   spec peta: satu berkas sumber, dan setiap kemunculan adalah render
   dari sumber itu dengan statusnya.
4. **Resep baku.** Beberapa gerak punya resep yang tidak dinegosiasikan
   per produksi:
   - *Count-up* berjalan **1,2–1,6 detik**, melambat ke akhir
     (ease-out), dan **berhenti persis di nilai teratribusi** dari
     field nilainya — angka selama menghitung adalah perantara;
     satu-satunya angka yang boleh ditahan di layar adalah nilai
     akhirnya.
   - Chart dibangun **mengikuti urutan baca**: bingkai dan sumbu lebih
     dulu, garis referensi menyusul, data menggambar masuk, lalu satu
     anotasi — penonton tidak pernah disodori chart jadi sebelum
     kerangkanya terbaca.
   - Hierarki reveal infografik: **ikon pop → angka count-up →
     konektor draw-on** — elemen penjelas muncul sesudah yang
     dijelaskannya, dan satu angka bergerak pada satu waktu.
   - **Garis sumber/atribusi wajib ikut tampil** bersama data yang
     bergerak, pada frame akhir dan selama data itu dibahas — gerak
     tidak pernah memisahkan angka dari sumbernya.
5. **Mesin: Remotion lokal; mesin kedua tidak diambil.** Lapisan gerak
   ini dibangun di **Remotion** — mesin yang sudah terbukti di rantai
   kita dan yang memang bekerja dengan nilai-fungsi-frame. Mesin
   skematik khusus (Manim) dan mesin tersinkron-narasi (Motion Canvas)
   dinilai pada riset dan **tidak diambil**: menambah mesin kedua untuk
   kelas yang sama membeli sedikit kemampuan dengan harga rantai baru.
   Yang diserap dari Manim hanyalah **kosakata draw-on-nya** — nama
   beat seperti menggambar garis, menulis label, dan menyorot elemen —
   sebagai kosakata blok `gerak` untuk beat skematik, diwujudkan
   sebagai draw-on SVG di dalam komposisi Remotion.
6. **Loop QC: still dulu → inspeksi → encode.** Sebelum skema gerak
   di-encode ke video, render **still pada frame-frame kunci** (awal,
   tengah gerak, frame akhir) dan inspeksi: apakah angka akhir persis
   nilai teratribusi, label tidak tertutup elemen yang sedang bergerak,
   urutan bangun sesuai blok `gerak`, frame akhir utuh dan terbaca.
   Perbaikan selalu lewat spec/sumber teks lalu render ulang — roh yang
   sama dengan loop QC skema statis (standar SKEMA butir 6), diterapkan
   pada gerak.

Butir 1–4 dan 6 adalah saduran metode paket skill *data-animation*
(iart-ai, berbasis Remotion) — disiplin nilai-fungsi-frame, resep
count-up, hierarki reveal, dan loop still → inspeksi → encode — digabung
urutan-baca chart dari doktrin data HyperFrames lokal dan kosakata
draw-on Manim untuk beat skematik; semuanya dinilai pada riset
2026-12-03 (`riset-peta-diagram-data/riset-skill-motion-data.md`) dan
ditulis ulang dengan kata sendiri. Tidak ada paket yang diadopsi sebagai
dependensi: kontrak spec lintas-jenisnya (blok `gerak` +
`kemunculan[]`) adalah kontrak kita, memperluas standar SKEMA di atas.

### Standar eksekusi ILUSTRASI [T] (perbaikan C6/A1, 2026-12-03)

ILUSTRASI-GENERATE adalah satu-satunya kelas visual yang dulu tanpa standar
eksekusi (PETA dan SKEMA punya). Gejala: Tambora memakai 8 "ilustrasi
suasana" generik; ilustrasi statis Peraliya tanpa parallax terbaca sebagai
slide; di Juliane-Fern kano di pantai pasir putih mengilustrasikan
penyelamatan di sungai Amazon (elemen/geografi mustahil). Standar ini
**[T] — belum ada bukti produksi**; berlaku bagi setiap shot kelas
ILUSTRASI-GENERATE.

1. **Lensa gaya dikunci per film.** Palet, medium, dan tingkat realisme
   dinyatakan sekali per film; bawaan **non-fotorealistis**. Sebelum
   ilustrasi ke-3 diproduksi, wajib uji gaya: 1 gambar lebar + 1 gambar
   dekat lolos (impor Gate 2 — style proof, `quality-gates.md`).
2. **Brief per ilustrasi diturunkan dari shot_plan.** Brief memuat
   `klaim_narasi` shot itu **dan** daftar apa yang TIDAK boleh diklaim
   gambar. Detail di luar lembar fakta = zona rekonstruksi: tidak
   dilukis sebagai fakta.
3. **Geografi & arah pandang adegan.** Medan, vegetasi, perairan (sungai
   vs laut), cuaca, era, serta arah gerak/pandang tokoh sesuai lembar
   fakta dan konsisten antar-ilustrasi dalam satu adegan. Elemen mustahil
   (mis. pantai pasir putih untuk penyelamatan di sungai Amazon) = gugur.
4. **Audit kekhususan.** Ilustrasi yang bisa dipindah ke film lain tanpa
   kehilangan apa pun = gugur. Wajib memuat >=1 unsur spesifik dari
   lembar fakta (tempat, alat, atau era).
5. **Orang nyata.** Tanpa wajah, atau siluet. Wajah fotorealistis orang
   nyata dilarang.
6. **Label "ILUSTRASI" di area gambar**, dengan posisi dan durasi tetap
   per film. Mengikuti aturan kejujuran yang sudah ada (§3, footage-finder
   anak tangga AI, video-creator `label_layar`) — dirujuk, tidak digandakan
   di sini.
7. **ILUSTRASI bergerak.** Bawaan `gerak=parallax` (2,5D, Depth Anything V2
   Small; kosakata §3a). Untuk beat klimaks boleh I2V (image-to-video)
   dengan label yang sama dan cek elemen mustahil per frame. Diam hanya
   dengan `alasan_diam`.
8. **Pengulangan** mengikuti anggaran tampil aset (§3a, "Anggaran tampil
   aset").
9. **Ledger** per ilustrasi: tool, `prompt_ref`, seed, `ai.realistis`.
10. **Loop QC still sebelum gerak.** Inspeksi still: tangan, teks semu,
    anakronisme, elemen mustahil — lulus dulu, baru dianimasikan.

Lint (`rencana_cek.py`): pada rencana `"versi_skema": 2`, shot kelas
ILUSTRASI-GENERATE tanpa `label_layar` atau `brief` non-kosong =
pelanggaran `ilustrasi-tanpa-label-brief`.

## 3a. Ritme & gerak rencana (perbaikan C2/A1-A3-A4, 2026-12-03)

**Mengapa.** Kritik A1/A3/A4 atas dokumenter kita: statis (100% still,
hanya Ken Burns), ritme seragam (setiap shot 4,4–8,4 dtk; 0 hold >=10 dtk;
tak ada montase sub-detik), dan peta/bagan muncul utuh alih-alih dibangun
seirama narasi. Video acuan (Fern) **bimodal**: semburan sub-detik *dan*
hold penjelas 28–115 dtk yang bergerak di dalamnya. Contoh St. Helens kita
11 shot / 73,1 dtk = rata-rata 6,6 dtk, seragam. Akar di doktrin: mode
dokumenter tidak merencanakan ritme maupun gerak; kartu beat anti-slideshow
hanya ada di mode generate (`quality-gates.md`).

**Dua kolom baru per shot** (kosakata yang sama dengan video-creator):

| Kolom | Nilai |
|---|---|
| `gerak` | `diam` · `kamera` (Ken Burns/pan pada still) · `isi` (footage dengan gerak di dalam isinya) · `bangun` (PETA-GERAK/SKEMA-GERAK: dibangun progresif) · `parallax` (pemisahan lapisan 2,5D) |
| `peran_ritme` | `biasa` · `hold` (tahanan penjelas panjang) · `montase` (semburan shot sangat pendek) |

Opsional: `alasan_diam` (**wajib** bila `gerak=diam` pada PETA/SKEMA),
`benda_bergerak_utama` dan `keadaan_awal_akhir` (kartu beat, SS-2 di bawah).

**Target rencana [T]** (hipotesis; bila klip-on gaya terpasang, target
TERUKUR miliknya menggantikan angka di bawah; bila ada `pita-acuan-<kanal>.json`
dari mode banding video-analyzer, rentangnya menjadi target berikutnya, dan
label [T]-nya ikut terbawa (perbaikan C8, 2026-12-03)):

- Video >=5 menit: >=1 `hold` >=20 dtk pada mekanisme terberat. Hold harus
  `gerak` != `diam`, atau narasinya menambah sesuatu minimal tiap <=8 dtk.
- Video >=5 menit: >=1 `montase` berisi >=5 shot berurutan masing-masing
  <1 dtk, ditaruh di klimaks.
- `gerak=diam` <=30% dari total durasi.
- Kartu teks statis beruntun <=2 shot / <=12 dtk.

**Kartu beat (SS-2).** Diwarisi dari kartu beat anti-slideshow di
`quality-gates.md` (asalnya hanya mode generate): setiap beat >=8 dtk wajib
memuat `benda_bergerak_utama` (apa yang bergerak) dan `keadaan_awal_akhir`
(keadaan awal -> akhir) di rencana shot. Kosong = pelanggaran lint
(`beat-card-kosong`), berlaku hanya untuk rencana ber-`"versi_skema": 2`.

**Penegakan lint.** Pelanggaran: `gerak-tak-sah`, `diam-tanpa-alasan`,
`beat-card-kosong` (hanya versi_skema 2). Peringatan (jadi pelanggaran
setelah kalibrasi): `ritme-seragam`, `tanpa-hold`, `tanpa-montase`,
`diam-dominan`, `gerak-kosong`, `kartu-beruntun`. Lihat §5.

**Anggaran tampil aset (perbaikan C3/A5, 2026-12-03).** Kritik A5: kartu
karakter, foto gerbong, dan klip yang sama tampil 3x dalam satu video
(Peraliya); enam klip stok + satu foto 3x (Juliane-Fern). Aturan: satu aset
(sha sama, atau hampir sama: dhash Hamming <6) tampil di **paling banyak 2
shot** per produksi. Tampil ke-3+ sah hanya bila shot itu memakai crop/detail
yang jelas berbeda (`crop_detail` tertulis) **dan** membawa klaim narasi
berbeda; pengecualian ini ditulis di rencana. Perangkat berulang yang
didaftarkan di rencana (§4, mis. garis waktu progres) dikecualikan karena
sudah terdaftar. Ini penjaga pertama dari tiga (rencana, sourcing di
footage-finder kode `ULG`, perakitan di video-creator `aset-ulang`) —
redundansi yang disengaja. Lint: `aset-ulang` (§5).

**Bawaan gerak (SS-3).** PETA untuk LOKASI/PERJALANAN -> `gerak=bangun`
(fly-to / route animation). SKEMA untuk RANGKAIAN/DATA -> `gerak=bangun`
(draw-on / count-up). `diam` hanya sah dengan `alasan_diam`. Shot
REKONSTRUKSI threejs -> `gerak=isi`; shot rekonstruksi parallax ->
`gerak=parallax` (sub-bab Rute REKONSTRUKSI, §3) (rekonstruksi v1,
2026-12-03).

## 4. Langkah 3 — Perangkat berulang

Diagram rangkaian — timeline dan sejenisnya — adalah **perangkat bernama**,
bukan sisipan. Selaras dengan aturan Lane A di `video-creator` (perangkat
diagram berulang dicatat di `shot_plan.json` sebagai perangkat yang sama
dengan status progres per beat), planner wajib:

1. **Mendaftarkan perangkatnya** di daftar `perangkat` kontrak: id, nama,
   shot pengenal (`diperkenalkan_di`), dan daftar semua kemunculannya.
2. **Merencanakan semua kemunculannya sejak awal** — bukan ditambahkan
   belakangan. Setiap beat event baru dalam rangkaian yang sama memuat
   kemunculan perangkat itu dengan `progres` yang menyatakan posisi
   rangkaian saat itu ("27 Mar — ledakan uap (penanda 2)").
3. Perangkat yang tampil sekali lalu hilang adalah pelanggaran rencana;
   lint menegakkannya (kode `timeline-tidak-kembali`).

Perangkat lain (daftar bukti berjalan, peta kawasan yang kembali diisi,
kartu era) mengikuti pola yang sama bila dipakai sebagai struktur berulang.

## 5. Langkah 4 — Kontrak keluaran + lint

Keluaran planner adalah `shot_plan.json` — satu-satunya antarmuka
terstruktur mode ini. Per shot wajib ada:

| Kolom | Isi |
|---|---|
| `id` | ID shot unik (`SH01`, `SH02`, …) |
| `baris` | ID baris naskah terkunci yang dicakup shot ini |
| `jenis_beat` | Jenis beat (§2) |
| `kelas` | Kelas visual terkunci (§3) |
| `rute` | Cara kelas diisi: `cari` · `arsip` · `berkas-asli` · `buat` · `generate` |
| `klaim_narasi` | Klaim yang dibawa baris itu — ditulis **sekali** di sini |
| `bukti_visual` | Bukti yang wajib terlihat di frame untuk membuktikan klaim itu |
| `perangkat` | `null`, atau `{ref, progres}` untuk kemunculan perangkat berulang |
| `durasi` | Anggaran durasi shot (detik) |
| `alasan_penyimpangan` | Wajib terisi bila kelas menyimpang dari bawaan jenis beat-nya |
| `gerak`, `peran_ritme` | Opsional (wajib praktis pada `versi_skema` 2): enumerasi §3a. Nilai di luar enumerasi = gagal. (perbaikan C2/A1-A3-A4, 2026-12-03) |
| `alasan_diam`, `benda_bergerak_utama`, `keadaan_awal_akhir` | Opsional; wajib sesuai §3a (PETA/SKEMA diam; beat >=8 dtk pada `versi_skema` 2) |
| `aset_ref`, `crop_detail` | Opsional: `aset_ref` = id/path aset yang dimaksud; `crop_detail` = crop/detail yang jelas berbeda dari pemakaian lain aset itu. Wajib sesuai anggaran tampil aset §3a (perbaikan C3/A5, 2026-12-03) |
| `label_layar`, `brief` | Wajib (non-kosong) pada shot ILUSTRASI-GENERATE bila `versi_skema` 2: `label_layar` = teks label "ILUSTRASI" di layar; `brief` = brief gambar turunan klaim_narasi + daftar yang tidak boleh diklaim (Standar eksekusi ILUSTRASI) (perbaikan C6/A1, 2026-12-03) |
| `rekonstruksi` | Opsional; **wajib** bila shot memakai Rute REKONSTRUKSI: `{mesin: parallax-2.5d \| threejs-3d, acuan_ref, panggung_ref (threejs saja), label_layar}` — bentuk lengkap dan aturannya di sub-bab Rute REKONSTRUKSI (§3). Penegakan lint untuk bidang ini belum ada — statusnya [T], diperiksa manual di gerbang rencana sampai `rencana_cek.py` diperluas (rekonstruksi v1, 2026-12-03) |
| `metode`, `pengeksekusi` | **Wajib pada setiap shot** (sadar-alat, perintah Owner 2026-12-03 21:51): `metode` = metode eksekusi konkret dari kosakata tertutup di sub-bab Sadar-alat (§3) — string untuk satu langkah, atau list string untuk shot dua langkah (berpasangan posisi dengan `pengeksekusi`); `pengeksekusi` = siapa yang benar-benar mengeksekusinya (`agen-produksi` · `footage-finder` · `kowalski-browser` · `skrip-renderer`). GEMINI-GENERATE dan I2V wajib ber-pengeksekusi `kowalski-browser`. **Ditegakkan `rencana_cek.py`** dengan tiga kode di bawah (penegakan dipasang tahap 3 rantai malam, 2026-12-03, menutup temuan Sonnet T1/T2) |

Validasi: `python3 -I scripts/rencana_cek.py lint shot_plan.json`
(`skema` mencetak ringkasan kontrak). Lint **GAGAL** — dan rencana tidak
turun ke footage-finder — bila:

- ada shot tanpa kelas yang sah;
- kelas ARTEFAK-DATA ber-rute bukan `berkas-asli`, beat DATA direncanakan
  sebagai ILUSTRASI-GENERATE, atau POTONGAN-KORAN ber-rute buat/generate;
- beat LOKASI berkelas bukan PETA tanpa alasan penyimpangan tertulis;
- perangkat timeline yang sudah diperkenalkan tidak kembali pada beat
  RANGKAIAN sesudahnya, atau daftar kemunculannya tidak konsisten;
- ada baris naskah terkunci yang tidak tercakup shot mana pun;
- `aset-ulang`: `aset_ref` non-kosong yang sama muncul di >2 shot, kecuali tiap shot ke-3+ punya `crop_detail` non-kosong dan klaim_narasi berbeda (perangkat terdaftar dikecualikan) (perbaikan C3/A5, 2026-12-03);
- (`gerak`/`peran_ritme` bernilai di luar enumerasi: `gerak-tak-sah`; PETA/SKEMA/ILUSTRASI-GENERATE `gerak=diam` tanpa `alasan_diam`: `diam-tanpa-alasan` (ILUSTRASI ditambahkan C6/A1, 2026-12-03); beat >=8 dtk tanpa kartu beat pada rencana `"versi_skema": 2`: `beat-card-kosong`; beat PERJALANAN bukan-PETA tanpa alasan: `lokasi-bukan-peta`) (perbaikan C2/A1-A3-A4, 2026-12-03);
- `ilustrasi-tanpa-label-brief`: shot ILUSTRASI-GENERATE tanpa `label_layar` atau `brief` non-kosong, hanya pada rencana `"versi_skema": 2` (perbaikan C6/A1, 2026-12-03);
- `tanpa-metode`: ada shot tanpa `metode` dari kosakata tertutup sub-bab Sadar-alat (§3) atau tanpa `pengeksekusi` yang sah — rencana belum lengkap dan tidak turun ke tahap berikutnya; `metode-tak-sesuai-kelas`: metode tidak konsisten dengan kelas/rute/gerak shot-nya; `generate-salah-pengeksekusi`: metode GEMINI-GENERATE atau I2V dengan pengeksekusi selain `kowalski-browser` (perintah Owner 2026-12-03 21:51; ketiganya **ditegakkan `rencana_cek.py`** sejak tahap 3 rantai malam 2026-12-03 — berlaku untuk semua rencana, tidak digerbang `versi_skema`);
- skema kontrak dilanggar (kolom wajib kosong, nilai tak dikenal, ID ganda).

Contoh kerja lengkap: `references/contoh-st-helens.md` +
`references/contoh-shot-plan-st-helens.json` (LOLOS lint).

## 6. Efisiensi

Tunduk pada `workspace/rencana-efisiensi-redundansi.md` (definisi umum redundansi sia-sia vs pengaman dirujuk dari sana, tidak diulang) (efisiensi C9/EC-6, 2026-12-03). Butir khusus mode ini:

1. **`shot_plan.json` adalah antarmuka terstruktur tunggal antar-tahap.**
   footage-finder dan video-creator mengonsumsi JSON ini apa adanya.
   `klaim_narasi` dan `bukti_visual` ditulis **satu kali** oleh planner;
   tahap sesudahnya **merujuknya by ID shot/baris** dan tidak menulis ulang
   klaim atau tuntutan bukti dari naskah. Satu fakta, satu sumber kebenaran,
   satu tempat menulisnya.
2. **Pemeriksaan mekanis hidup di `rencana_cek.py`, bukan di penilaian
   agen.** Semua aturan mode ini yang mistarnya terkodifikasi — kelas
   terkunci, artefak asli, peta-untuk-lokasi, timeline kembali, cakupan
   baris — diperiksa skrip secara deterministik. Pemeriksaan yang bisa
   di-lint **tidak boleh digantikan** penilaian agen yang diulang di tiap
   produksi; penilaian manusia dicadangkan untuk yang belum terkodifikasi
   (apakah peta ini *bagus*, apakah foto ini *layak*).
3. **Planner tidak menurunkan ulang hasil tahap lain.** Naskah terkunci
   dirujuk per ID baris, bukan dibaca ulang untuk ditafsir ulang;
   spesifikasi Lapis K dirujuk sebagai pembanding, bukan dibaca penuh untuk
   diturunkan menjadi kelas — kelas diputuskan dari jenis beat + tabel
   pemetaan §3. Yang sudah diputuskan tahap lain dan tercatat, dipakai,
   bukan dikerjakan ulang.
4. **Batasnya — yang TIDAK dipangkas mode ini:** gerbang relevansi manusia
   di footage-finder (apakah aset terpilih sungguh membuktikan klaimnya) dan
   verifikasi lisensi per berkas di halaman berkas adalah **redundansi
   pengaman** — pengulangan yang menangkap kesalahan. Mode ini tidak
   melemahkan, menggantikan, atau memberi jalan pintas pada keduanya;
   `shot_plan.json` yang LOLOS lint bukan bukti relevansi dan bukan bukti
   lisensi.

## Catatan saduran

Mode ini ditulis sendiri di atas tulang punggung story-and-shots. Tiga
metode disadur — ditulis ulang dengan kata sendiri, tanpa menyalin teks
atau kode — dari skill berlisensi MIT (menurut laporan riset
`riset-shot-planner/perbandingan-shot-planner.md`):

- **dungnotnull/documentary-storyboard-archival-finder** — gagasan taksonomi
  shot berorientasi arsip dan kolom keputusan sumber per shot di daftar
  shot. Di sini kosakatanya diperluas ke sembilan kelas §3 dan keputusannya
  dikunci saat rencana, bukan biner arsip/original.
- **ANVEAI/motion-pack (story-script)** — pola keluaran sebagai kontrak
  JSON berskema yang diperiksa skrip lint dan menjadi gerbang sebelum tahap
  berikutnya bergerak. `rencana_cek.py` adalah penulisan sendiri pola itu
  untuk kontrak mode ini.
- **calesthio/generative-media-skills (documentary-montage-production)** —
  doktrin kejujuran bukti: taksonomi tipe sumber, larangan menyamarkan
  generate sebagai bukti, dan aturan mengalihkan bukti lemah ke diagram,
  dokumen, atau kartu era yang jujur.

Jenis beat isi (§2) dan perencanaan perangkat berulang (§4) tidak ditemukan
di satu pun kandidat riset; keduanya dibangun di sini dari vonis G-HUMAN
St. Helens dan aturan perangkat berulang Lane A di `video-creator`.
