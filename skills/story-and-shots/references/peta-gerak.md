# Renderer PETA-GERAK — `scripts/peta_gerak.py`

Mesin render untuk **Perlakuan PETA-GERAK** (lihat
`mode-dokumenter.md`, sub-bab "Standar eksekusi PETA" dan "Perlakuan
PETA-GERAK" — dokumen ini adalah *cara pakai alatnya*; doktrinnya tetap
di sana). Status: **v1, [T]** — renderer terbukti jalan pada render
bukti Peraliya (2026-12-03), tetapi PETA-GERAK tetap berstatus [T]
sampai ada produksi peta-gerak yang lolos G-HUMAN.

Satu spec JSON per peta → satu MP4 1920×1080 30fps. Peta hidup di area
gambar 1920×945 (tata letak pita: 7/8 gambar + 1/8 pita subtitle);
pita bawah dibiarkan polos berwarna tinta tema — subtitle narasi
ditambahkan tahap perakitan (video-creator), bukan oleh renderer ini.

```bash
python3 scripts/peta_gerak.py cek    spec.json
python3 scripts/peta_gerak.py render spec.json -o keluar.mp4 [--dir-frame DIR]
```

`cek` memvalidasi spec dan melaporkan resolusi datanya (panjang rute
dari geometri asli, jarak snap ujung rute, total durasi, jumlah pin).
`--dir-frame` menyimpan 1 PNG per detik untuk loop QC still.
Ketergantungan: Python 3 + Pillow + ffmpeg. Renderer sendiri tanpa
jaringan dan tanpa ubin peta pihak ketiga; alas yang dipilih spec
(`alas: "vektor"` bawaan, atau `"satelit"` — citra georeferensi dari
cache lokal yang disiapkan sekali di muka, lihat sub-bab "Alas
satelit").

## Format spec

```json
{
  "id": "SH05-GERAK",
  "tema": "krem-peraliya",
  "data": {
    "natural_earth_land": "path/ne_10m_land.geojson",
    "osm": "path/osm_kawasan.json"
  },
  "sumber_teks": null,
  "redup_konteks": 0.35,
  "stutter12": false,
  "judul": "JALUR PESISIR · KOLOMBO — MATARA · ±160 km",
  "kamera_awal": {"pusat": [80.55, 7.30], "rentang_lon": 2.9},
  "titik": [
    {"nama": "KOLOMBO", "lon": 79.850, "lat": 6.934},
    {"nama": "MATARA",  "lon": 80.548, "lat": 5.947}
  ],
  "rute": {"nama": "Jalur Pesisir", "dari": "KOLOMBO", "ke": "MATARA",
           "snap_maks_m": 2000},
  "label_laut": [{"teks": "SAMUDRA\nHINDIA", "lon": 79.68, "lat": 5.98}],
  "beats": [ ... ]
}
```

- `tema` — tema terkunci per seri. Tema pertama: `krem-peraliya`
  (palet yang sama dengan peta diam produksi Peraliya: laut `#B7CCC5`,
  darat `#DED6C3`, tinta `#22303A`, aksen `#A33327`). Tema baru =
  entri baru di tabel `TEMA` skrip, dikunci sebelum peta pertama seri
  itu dibuat (standar PETA butir 3).
- `data` — berkas data geografis asli: poligon daratan Natural Earth
  (GeoJSON) + ekstrak OpenStreetMap format Overpass JSON (way bertanda
  `railway=rail` dan `natural=coastline` beserta `geometry`).
- `sumber_teks` — baris sumber yang tercetak di peta; `null` memakai
  bawaan tema. Baris sumber **wajib tampil** (standar PETA butir 4) —
  tidak ada cara mematikannya dari spec. Pada alas `satelit`,
  `sumber_teks` pengganti wajib tetap memuat `satelit.kredit`
  (lihat butir `satelit.kredit` di bawah; ditegakkan `cek`, T9).
- `redup_konteks` — kadar opacity konteks saat spotlight aktif;
  wajib di rentang doktrin **0,35–0,55**, dipilih sekali per produksi
  (PETA-GERAK butir 4). Di luar rentang itu `cek` menggagalkan spec.
- `stutter12` — keputusan register seri untuk stutter 12 fps pada
  lapisan grafis (PETA-GERAK butir 9); dicatat di spec, konsisten satu
  produksi.
- `judul` — opsional; spanduk judul di kiri-atas area aman. Judul yang
  terlalu panjang **dikecilkan otomatis** sampai muat (standar PETA
  butir 8), tidak pernah keluar tepi.
- `kamera_awal` — keadaan kamera sebelum beat pertama:
  `pusat` [lon, lat] dan `rentang_lon` (lebar pandangan dalam derajat
  bujur; tinggi pandangan diturunkan dari rasio area gambar).
- `titik` — daftar titik bernama (lon/lat eksplisit dari data/fakta
  produksi). Pin dan ujung rute merujuk titik lewat `nama`. Nama yang
  tidak ditemukan **dilaporkan sebagai galat**, tidak ditebak
  posisinya (standar PETA butir 5).
- `rute` — opsional. `dari`/`ke` adalah nama titik. Geometrinya
  **diselesaikan dari graf way rel OSM** (pencarian jalur A* antar
  simpul rel terdekat): garis yang digambar adalah geometri jalur
  aslinya, bukan penghubung lurus (standar PETA butir 6, PETA-GERAK
  butir 7). Bila ujung titik menyimpang dari rel lebih dari
  `snap_maks_m` (bawaan 2000 m), atau tidak ada jalur di graf, render
  **gagal dengan laporan** — tidak pernah diganti garis lurus diam-diam.
- `label_laut` — label konteks yang digambar pada peta dasar (ikut
  diredupkan saat spotlight aktif).
- `alas` — `"vektor"` (bawaan) atau `"satelit"`. Pada `"satelit"`
  wajib ada blok `satelit` (lihat sub-bab "Alas satelit"); spec lama
  tanpa field ini tetap sah dan berperilaku persis seperti sebelumnya.

### Larik `beats`

Sumber kebenaran gerak (PETA-GERAK butir 3). Setiap beat:

```json
{
  "nama": "rute menggambar diri",
  "kamera": {"jenis": "fly-along", "rentang_lon": 0.62},
  "durasi": 4.6,
  "tahan": 0.6,
  "rute": {"dari": 0.0, "ke": 1.0},
  "pin": [{"titik": "KOLOMBO", "gaya": "titik", "label": "KOLOMBO"}],
  "sorot": true,
  "easing": "halus"
}
```

- `kamera.jenis`:
  - `fly-to` — kamera terbang ke `pusat` + `rentang_lon` beat ini;
    beat diakhiri marker drop untuk pin-pinnya (pin jatuh tepat saat
    kamera tiba).
  - `fly-along` — kamera menyusuri rute mengikuti tepi depan garis
    yang sedang terungkap, pada `rentang_lon` beat ini. Wajib disertai
    field `rute` pada beat yang sama.
  - `tetap` — kamera diam di keadaan akhir beat sebelumnya (untuk
    push-in pelan pakai `fly-to` ke pusat yang sama dengan rentang
    lebih kecil + `easing: "linier"`).
- `durasi` — detik gerak beat; `tahan` — detik frame akhir beat
  ditahan untuk dibaca (PETA-GERAK butir 8: setiap gerakan berakhir
  pada frame diam yang terbaca).
- `rute` — segmen rute yang digambar pada beat ini, sebagai fraksi
  jarak `dari`–`ke` (0.0 = titik `dari`, 1.0 = titik `ke`). Garis
  menggambar diri secara linier mengikuti durasi beat.
- `pin` — pin yang jatuh pada beat ini:
  `{"titik": <nama>, "gaya": "pin"|"bintang"|"titik",
    "label": <teks>, "label_pos": "kanan"|"kiri"|"atas"|"bawah"}`.
  Pada beat ber-`rute`, pin terpemicu **saat tepi depan garis melewati
  posisi titik itu di rute** (urutan tampil = urutan narasi,
  PETA-GERAK butir 8). `gaya: "titik"` muncul memudar tanpa jatuh;
  `pin`/`bintang` jatuh (marker drop) lalu label callout-nya muncul.
  Label selalu dijepit ke dalam area aman dan digeser menghindar dari
  spanduk judul bila bertabrakan; pin yang titiknya di luar layar
  tidak digambar sama sekali (label tanpa titik menyesatkan).
- `sorot` — `true` mengaktifkan spotlight dimming selama beat ini
  (termasuk masa tahannya): peta dasar (konteks) diredupkan ke
  `redup_konteks`, garis rute + pin + label + judul + baris sumber
  tetap opacity penuh. Transisi redup dihaluskan 0,45 dtk.
- `easing` — `"halus"` (bawaan, ease-in-out kubik) atau `"linier"`.

Semua teks penonton di spec (judul, label) diperiksa terhadap pola
kode internal (standar PETA butir 8): temuan dilaporkan sebagai
peringatan oleh `cek`.

## Alas satelit

Spec dapat memilih dasar citra satelit georeferensi alih-alih dasar
vektor:

```json
{
  "alas": "satelit",
  "satelit": {
    "kredit": "Sentinel-2 cloudless - https://s2maps.eu by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016 & 2017), CC BY 4.0",
    "lapisan": [
      {"berkas": "cache/s2cloudless-lebar.jpg",  "bbox": [78.8, 5.15, 82.3, 8.35]},
      {"berkas": "cache/s2cloudless-dekat.jpg",  "bbox": [79.98, 6.08, 80.2, 6.25]}
    ]
  }
}
```

- `satelit.lapisan` — satu atau lebih berkas citra cache, masing-masing
  dengan `bbox` [lon0, lat0, lon1, lat1] georeferensinya (grid
  bujur/lintang linier / equirectangular — proyeksi yang sama dengan
  renderer, jadi tidak ada warping). Per jendela kamera renderer
  memakai **satu lapisan tertajam yang menutupi penuh** jendela itu
  (tidak ada jahitan antarlapisan di dalam frame). Sebelum render,
  `cek`/render menguji cakupan semua jendela kamera (awal, target
  fly-to, contoh sepanjang fly-along): jendela yang tidak tertutup
  membuat proses **gagal dengan laporan** — tidak pernah diganti alas
  vektor diam-diam.
- `satelit.kredit` — atribusi citra, **wajib dan tidak bisa
  dimatikan**: pada alas satelit baris sumber yang tercetak selalu
  memuat kredit ini (digabung dengan baris sumber tema). Penggantian
  baris lewat `sumber_teks` tetap sah **hanya bila kredit ini termuat
  di dalamnya** — `cek` menggagalkan spec yang `sumber_teks`-nya
  membuang kredit, dan renderer menempelkannya kembali secara
  defensif bila lolos (T9, diperbaiki tahap 3 2026-12-03; sebelumnya
  `sumber_teks: "."` bisa membuang atribusi CC BY tanpa satu pun
  gerbang menangkapnya).
- Di atas citra, yang digambar hanya lapisan anotasi kita: rel
  konteks, rute aksen, pin + label callout (kotak di belakang teks),
  label laut (dengan halo krem agar terbaca di atas citra), judul, dan
  baris sumber. Poligon daratan dan garis pantai vektor **tidak**
  digambar — geografinya adalah citranya sendiri. Spotlight bekerja
  sama seperti alas vektor (citra diredupkan menuju latar redup).

### Sumber citra & lisensi

Cache disiapkan dengan `scripts/siapkan_satelit.py`, yang mengunduh
ubin WMTS mosaik **Sentinel-2 cloudless buatan EOX, edisi 2016**
(layer `s2cloudless_3857`), menjahitnya, dan memproyeksi ulang ke grid
equirectangular; keluarannya JPEG + berkas pendamping `.json` (bbox,
resolusi m/px, sumber, string kredit persis untuk `satelit.kredit`,
tanggal pengambilan).

- Edisi **2016** berlisensi **CC BY 4.0** — boleh dipakai komersial
  dengan atribusi persis: *"Sentinel-2 cloudless - https://s2maps.eu
  by EOX IT Services GmbH (Contains modified Copernicus Sentinel data
  2016 & 2017)"*. Data Copernicus Sentinel di bawahnya bebas &
  terbuka. (Diverifikasi 2026-12-03 dari halaman lisensi EOX.)
- **PERINGATAN LISENSI**: edisi EOX **2018 dan sesudahnya**
  berlisensi CC BY-NC-SA (**non**komersial) — jangan dipakai untuk
  produksi. `siapkan_satelit.py` sengaja mengunci layer 2016.
- Google Maps / Google Earth **tidak** dipakai sebagai sumber citra
  (ketentuan layanannya melarang pemakaian ulang untuk konten
  komersial/promosi) — sesuai doktrin PETA-GERAK.

```bash
python3 scripts/siapkan_satelit.py --bbox 78.8 5.15 82.3 8.35 \
    --zoom 11 --keluar cache/s2cloudless-lebar.jpg
```

Zoom menentukan resolusi tanah (zoom 11 ≈ 76 m/px pada contoh di
atas; zoom 14 ≈ 9,5 m/px). Siapkan lapisan lebar untuk konteks dan
lapisan dekat untuk bidikan akhir; ubin yang gagal diunduh membuat
skrip gagal dengan laporan, tidak diisi tebakan.

### Memilih alas per niat beat

- **Satelit** untuk beat **locator / konteks wilayah**: penonton perlu
  mengenali tempat aslinya (garis pantai, tutupan lahan, posisi jalur
  terhadap laut) dan rasa "terbang di atas tempat kejadian".
- **Vektor** untuk beat **ukur / kejelasan data**: angka, perbandingan
  jarak, dan diagram di atas peta — dasar krem polos menjaga kontras
  dan keterbacaan data; citra satelit yang ramai mengaburkan klaim
  ukuran.
- Campuran dalam satu peta diperbolehkan antar-beat hanya bila
  perpindahan alasnya disengaja dan tercatat di spec produksi; bawaan
  yang aman adalah satu alas per peta.

### Catatan jujur alas satelit

- Mosaiknya citra **2016**: perubahan lahan sesudahnya (bangunan baru,
  perpanjangan rel) tidak tampak — geometri rute/pin tetap dari data
  OSM produksi yang berlaku, jadi garis anotasi bisa lebih baru
  daripada citra di bawahnya. Untuk cerita masa kini periksa
  kesesuaiannya per kasus.
- Laut lepas pada mosaik EOX diisi biru polos dengan tepi poligon
  lurus (masker laut bawaan mosaik) dan jahitan ubin samar dapat
  terlihat pada frame yang didominasi laut — karakter citra sumber,
  bukan galat georeferensi. Komposisi yang didominasi laut lebih aman
  di alas vektor.
- Rel konteks (semua way rel OSM) digambar dengan casing putih di
  kedua alas; di atas citra gelap pada zoom lebar casing itu terbaca
  lebih keras daripada di alas krem.
- Resolusi lapisan dekat contoh (9,5 m/px) cukup untuk konteks
  pesisir, tetapi rel itu sendiri tidak terlarut sebagai objek —
  yang menyampaikan informasi tetap garis rute yang digambar.

## Determinisme & kinerja

Kamera, fraksi rute, pemicu pin, dan faktor redup adalah fungsi murni
nomor frame — tidak ada acak, tidak ada jam dinding; spec yang sama
menghasilkan video yang sama. Geometri dipotong ke extent gabungan
semua pandangan kamera sebelum digambar per frame (pemotongan hanya
membuang yang tidak mungkin terlihat). Acuan kinerja v1 di VM
produksi: spec bukti vektor 13 detik / 390 frame dirender dalam
±2 menit; spec bukti satelit 9,9 detik / 297 frame dalam ±3 menit
(potong + skala citra per frame lebih berat daripada gambar vektor).

## Batasan v1 (jujur)

- **Satu tema** (`krem-peraliya`). Tema kedua belum dibuat; menambah
  tema = menambah entri tabel `TEMA`.
- **Rute hanya dari graf rel OSM** (`railway=rail`). Rute jalan/sungai
  dari way OSM bertanda lain belum diselesaikan sebagai graf.
- **Peta ukur presisi bukan di sini** — peta yang klaimnya ukuran tetap
  programatik terpisah sesuai standar PETA butir 7; renderer ini tidak
  menggambar garis ukur/batang skala.
- **Label konteks pada peta dasar minim**: hanya `label_laut`. Label
  tempat konteks (kota yang tidak dipin) belum didukung — tempat yang
  perlu label diberi pin.
- **Fly-along sederhana**: kamera mengikuti titik kepala garis dengan
  peleburan 1 detik dari keadaan sebelumnya; tidak ada antisipasi
  belokan atau penyesuaian rentang otomatis di tengah beat.
- **Tanpa audio dan tanpa subtitle** — keluaran adalah lapisan gambar;
  VO, subtitle (di pita bawah), dan perakitan adalah tahap
  video-creator.
- **Alas satelit bergantung cache manual** — citra harus disiapkan
  dulu per kawasan dengan `siapkan_satelit.py`; belum ada unduhan
  otomatis dari spec, dan satu-satunya sumber yang diverifikasi
  lisensinya adalah mosaik EOX 2016 (lihat "Alas satelit").
- Teks memakai DejaVu Sans (bawaan sistem); mengganti tipografi tema
  berarti mengganti berkas font di skrip.

## Contoh

`references/contoh-spec-peta-gerak-peraliya.json` — spec render bukti
2026-12-03: fly-to ke Sri Lanka selatan → rute rel Kolombo–Matara
menggambar diri (156,6 km dari geometri OSM) dengan fly-along dan
spotlight → fly-to Peraliya diakhiri marker drop bintang. Data:
berkas GIS produksi Peraliya (`gis/ne_10m_land.geojson`,
`gis/osm_sw_lanka.json`).

Render bukti alas satelit (2026-12-03): spec yang sama di atas cache
EOX 2016 dua lapisan (lebar ±76 m/px + dekat Peraliya ±9,5 m/px) —
`uji-peta-gerak/spec-peraliya-satelit.json` →
`uji-peta-gerak/bukti-peraliya-satelit.mp4` (9,9 dtk),
dengan laporan QC di `peta-satelit-20261203.md`.
