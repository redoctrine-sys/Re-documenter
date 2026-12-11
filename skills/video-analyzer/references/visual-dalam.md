# Visual Dalam — definisi metrik & ambang (Lapis V1 + V2 + V3 + K)

Acuan angka untuk `scripts/ukur_visual.py`, `scripts/ukur_objek_latar.py`,
dan `scripts/keputusan_sumber.py`. Semua ambang di berkas ini
berstatus **[T]** — heuristik awal yang belum terkalibrasi terhadap
penilaian manusia; kalibrasi terjadi lewat uji penerimaan per paket
(catat hasilnya di berkas `uji-<paket>.md` folder riset). Bila ambang
diubah, ubah di sini DAN di kode, dan catat tanggal + alasannya.

Donor metode: klasifikasi transisi dari profil frame-diff adalah
saduran metode **watchutube** (mercyofel247-prog/ab, tanpa berkas
lisensi — DISADUR atas izin Owner 2026-12-02, metode ditulis ulang
dengan kode sendiri). Palet k-means dan metrik tekstur adalah metode
CV klasik umum. `signalstats` adalah filter bawaan ffmpeg.

## Taksonomi jenis transisi

| Nilai | Arti |
|---|---|
| `hard_cut` | Potongan seketika: lonjakan frame-diff terkonsentrasi ≤ 0,25 dtk |
| `fade_dari_ke_hitam` | Luminans jatuh ke nyaris hitam (< 10/255) di sekitar batas lalu pulih (atau sebaliknya di tepi jendela) |
| `fade_dari_ke_putih` | Luminans naik ke nyaris putih (> 245/255) di sekitar batas lalu pulih |
| `dissolve` | Perubahan gradual: frame-diff meninggi berkelanjutan ≥ 0,3 dtk tanpa tenggelam ke hitam/putih |
| `kandidat_wipe` | Perubahan gradual yang wilayah berubahnya menyapu frame (sentroid diff bergerak monoton ≥ 30% lebar) — selalu kandidat, wajib cek mata |

Setiap klasifikasi membawa `keyakinan` (0–1, heuristik di bawah) dan
`detail` berisi angka pendukungnya. Klasifikasi dengan
`detail.sinyal_lemah = true` (puncak diff < 0,05) tidak boleh dikutip
sebagai vonis — itu batas yang sinyalnya tidak cukup.

Bidang `j_l_cut` per batas: `kandidat_j_cut` (lompatan RMS audio
> 0,12 dtk SEBELUM batas visual), `kandidat_l_cut` (lompatan
> 0,12 dtk SESUDAH batas), atau `null` (selaras / tidak ada sinyal /
tidak ada trek audio). Selalu kandidat — heuristik lompatan RMS
bingkai 50 ms, bukan model perubahan adegan audio.

Batas shot punya dua sumber (`detail.sumber`): `scenes.csv` (daftar
dari `ukur_video.py`) dan `sapuan` (kandidat gradual tambahan dari
sapuan profil perubahan-per-0,5-dtk pada sampling 5 fps — dissolve
still-ke-still berprofil landai bisa luput dari detektor adegan
tetapi tertangkap sapuan; profil + recall terukurnya di sub-bab
ambang di bawah).

## Ambang klasifikasi (jendela ±0,5 dtk, sampling 10 fps, 160×90)

- Garis dasar (baseline) = median frame-diff pada 2 frame pertama dan
  2 frame terakhir jendela.
- Ambang meninggi: **relatif terhadap puncak** —
  `baseline + 0,35 × (puncak − baseline)`. (Kalibrasi uji V1,
  2026-12-02: ambang absolut `max(0,035; 3 × baseline + 0,01)` yang
  dipakai draf pertama memotong bahu crossfade pada still ber-zoom —
  baseline diff tidak nol karena zoom — sehingga dissolve 0,5 dtk
  terbaca sebagai lonjakan 1 frame dan salah kelas menjadi hard cut.
  Ambang relatif menangkap lebar bump-nya.)
- Sapuan kandidat gradual berbasis **puncak lokal pada profil
  perubahan-per-0,5-dtk** (kalibrasi 2026-12-03): diff diekstrak
  pada **5 fps**, lalu profil tiap sampel = jumlah diff mentah pada
  jendela 2 langkah terakhir (0,4 dtk) diskala ×1,25 — skala ambang
  2 fps kembali, resolusi waktu naik ke 0,2 dtk. Puncak profil yang
  menonjol ≥ 0,02 di atas median profil ±2 dtk sekitarnya dan
  puncaknya > 0,04 menjadi kandidat, jarak minimum 1,5 dtk antar
  kandidat. (Kalibrasi uji V1: wilayah-di-atas-ambang-tetap menyatu
  antar batas karena diff dasar still ber-zoom tidak pernah turun
  — 29 wilayah menyatu menutupi hanya 33/55 batas produksi Tambora;
  pendekatan puncak memisahkannya per batas. Port mentah 5 fps
  dengan ambang lama justru MENURUNKAN recall — amplitudo diff per
  langkah menyusut ±2,5× — jangan diulang; gerbang tambahan cap
  lebar gradual dan cap baseline lokal juga terbukti gagal
  memisahkan dan jangan diulang.)
- **Recall sapuan terukur (kalibrasi 2026-12-03, kunci jawaban
  segmentasi produksi Tambora, toleransi ±1 dtk): 54/55 (98%),
  FP 0** — naik dari profil lama 40/55 (73%). Verifikasi
  ujung-ke-ujung pada folder bersih: Tambora 54 transisi (4
  jendela + 50 sapuan); pilot-A identik perilaku lama (5 hard cut,
  0 kandidat sapuan). Satu-satunya batas yang tetap meleset:
  185,02 dtk (puncak profil 0,0377, sedikit di bawah ambang
  0,04 — dissolve sangat lembut antar dua grafis mirip; meleset
  yang diketahui dan diterima). **Utang kalibrasi dissolve untuk
  jalur segmentasi-diketahui TERTUTUP** (98% > target 85%).
  **Caveat presisi footage bergerak (terukur, belum
  terputuskan):** pada footage bergerak Fern (pilot-hijack, tanpa
  kunci jawaban) kandidat sapuan naik 14 → 51; ke-14 kandidat lama
  semuanya tertangkap di dalam 51, tetapi presisi 37 tambahannya
  TIDAK terukur — puncak gerak internal render 3D lolos semua
  gerbang yang diuji. Kandidat sapuan berstatus kandidat
  (keyakinan 0,6); pengetatan menunggu kunci jawaban footage
  bergerak.
- Fade hitam: luminans minimum di 40% tengah jendela < 10 dan
  luminans tepi jendela > 45. Fade putih: luminans maksimum tengah
  > 245 dan tepi < 210.
- Hard cut: rentang meninggi ≤ 0,25 dtk dan puncak diff ≥ 0,22.
- Dissolve: rentang meninggi ≥ 0,3 dtk.
- Wipe: selama rentang meninggi, sentroid-x peta diff bergerak
  ≥ 0,30 lebar frame dengan korelasi waktu > 0,8.
- `keyakinan`: hard cut = min(0,95; 0,55 + puncak); fade =
  0,6 + 0,35 × kedalaman tenggelam relatif; dissolve =
  min(0,9; 0,5 + rentang/2); wipe = 0,45 tetap (kandidat);
  sinyal lemah ≤ 0,4.

## Metrik per shot

Frame contoh disimpan di `visual_frames/` (lebar kerja 640 px).
Metrik tekstur dihitung pada frame tengah shot (skala abu-abu,
resolusi kerja):

- **Palet**: k-means k=5 (scikit-learn, `n_init=4`, `random_state=0`)
  atas piksel semua frame contoh shot yang di-downsample ke 128×72;
  keluaran 5 warna `{hex, porsi}` terurut menurun.
- **sat_rata / cerah_rata**: rata-rata `SATAVG` / `YAVG` filter
  `signalstats` ffmpeg atas semua frame sumber di rentang shot
  (skala mentah 0–255).
- **tajam**: varian Laplacian (cv2 `Laplacian`, kernel 3) — makin
  tinggi makin tajam.
- **noise_sigma**: taksiran Immerkær — kernel Laplacian
  `[[1,-2,1],[-2,4,-2],[1,-2,1]]`, σ = √(π/2) · Σ|L| / (6·(W−2)·(H−2)).
- **blok_datar_pct**: persen blok 16×16 dengan simpangan baku
  luminans < 2,0.
- **entropi**: entropi Shannon (bit) histogram luminans 256 bin.
- **kepadatan_tepi**: fraksi piksel tepi Canny (50/150) — dipakai
  penanda diagram dan lapis berikutnya.

**Penanda `diagram`** (pemicu ubin STANDAR dan kandidat blok
karakter diagram V4): `blok_datar_pct ≥ 25` DAN
`kepadatan_tepi ≥ 0,03` pada frame tengah shot.

## Peta tingkat kedalaman (Doktrin Sampel & Ubin)

| Tingkat | Frame contoh per shot | Ubin |
|---|---|---|
| CEPAT | 1 (tengah shot, fraksi 0,5) | 0 |
| STANDAR | 3 (fraksi 0,15 / 0,5 / 0,85) | 3×3 hanya shot berpenanda `diagram` |
| DALAM | 3 per shot + contoh per detik pada shot ≥ 30 dtk (tambahannya dibatasi 300 frame per video) | 3×3 pada semua frame contoh |

`--frame-per-shot N` menimpa jumlah frame (fraksi merata
(2i+1)/2N). `--ubin 0|2|3` menimpa aturan ubin (0 = tanpa ubin;
2/3 = grid N×N pada SEMUA frame contoh). Ubin disimpan di
`visual_frames/tiles/` untuk lapis berikutnya (V2/V3/V4) — V1 tidak
menghitung metrik per ubin.

## Agregat video

- `palet`: k-means k=5 atas piksel gabungan semua frame contoh.
- `kurva_tone_per_menit`: rata-rata YAVG/SATAVG per ember 60 dtk
  dari lintasan `signalstats` yang sama.
- `distribusi_transisi`: cacah per jenis dari semua batas yang
  dilaporkan (kedua sumber).

---

# Lapis V2 — komposisi terukur + cahaya terukur

Donor metode: empat metrik komposisi adalah saduran metode
**cvflix CompositionAnalyzer** (cesarsm24/cvflix_backend — metode
ditulis ulang dengan kode sendiri); metrik cahaya adalah saduran
metode **rea-video** (rasio kontras, kelembutan tepi bayangan, suhu
warna pada wilayah subjek — ditulis ulang). Kosakata label teknik
mengikuti taksonomi cinematic-composition, dibatasi pada kelas yang
punya jalur piksel di lapis ini; teknik lain dari taksonomi itu
tetap wilayah protokol baca (V4), tidak ditebak dari angka.
Semua ambang V2 berstatus **[T]**.

V2 menumpang frame contoh + ubin dari jalan V1 (Doktrin Sampel &
Ubin — parameter kedalaman yang sama, tidak ada sampling baru).
Masukan per frame: berkas di `visual_frames/` sesuai daftar
`frame_contoh` seksi `v1`. Bila seksi `v1` belum ada, skrip gagal
di awal. Keluaran: seksi `visual_dalam.v2` — per frame contoh
(`frame[]`), per shot (`shot[]`: skor median, teknik dominan,
kontras median, suhu/kelembutan dominan), agregat video
(`agregat`: skor median, distribusi teknik per frame dan per shot),
dan `catatan[]` (setiap frame/shot yang terlewat WAJIB tercatat
alasannya di sini — tidak ada shot kosong tanpa alasan).

## Metrik komposisi (per frame contoh, resolusi kerja 640 px)

- **Sudut fitur**: Shi-Tomasi (`goodFeaturesToTrack`, maks 200
  sudut, qualityLevel 0,01, minDistance 8) sebagai proksi fitur
  visual; bobot tiap sudut = respons `cornerMinEigenVal` di titiknya.
- **`thirds`**: kedekatan terbobot sudut ke titik sepertiga terdekat
  (4 titik di perpotongan garis 1/3). Kedekatan satu sudut =
  `max(0, 1 − jarak/0,18)` dengan jarak ternormalisasi diagonal
  frame; radius pengaruh titik = 0,18 × diagonal. Rentang 0–1.
  Skor yang sama ke titik pusat disimpan sebagai `detail.pusat`
  (bahan kelas `center`).
- **`simetri`**: kemiripan cermin kiri–kanan pada skala 160 px:
  `1 − min(1, MAD/64)` dari selisih absolut rata-rata (MAD) antara
  separuh kiri dan separuh kanan yang dibalik. Nilai atas–bawah dan
  kedua MAD mentah disimpan di `detail` (`simetri_atas_bawah`,
  `simetri_mad`). Frame datar/nyaris kosong trivially simetris —
  simetri tinggi pada frame ber-`sudut` kecil harus dibaca dengan
  catatan itu.
- **Garis pemandu**: Canny (50/150) + `HoughLinesP` (ambang 40,
  panjang minimum 15% lebar, celah maks 10). Tiap segmen
  diklasifikasikan dari sudutnya terhadap horizontal: `horizontal`
  (|sudut| ≤ 15°), `vertikal` (≥ 75°), `diagonal_naik` (sudut
  negatif pada koordinat layar), `diagonal_turun` (sudut positif).
  `detail.garis.porsi` = porsi panjang per kelas; `kekuatan` =
  `min(1, panjang total / (2,5 × diagonal))`. `garis_dominan` =
  kelas berporsi ≥ 0,30 (hanya bila segmen ≥ 3).
- **`keseimbangan`**: jumlah intensitas luminans per separuh —
  `kiri_kanan = (Kiri − Kanan)/(Kiri + Kanan)`,
  `atas_bawah = (Atas − Bawah)/(Atas + Bawah)`, rentang −1..1;
  porsi kuadran disimpan di `detail.kuadran`.
- **`skor_komposisi` (0–100)** =
  `100 × (0,35·thirds + 0,25·simetri + 0,20·kekuatan garis +
  0,20·(1 − (|kiri_kanan| + |atas_bawah|)/2))`. Skor mentah semua
  komponen selalu disimpan di samping label kelasnya.

### Pemetaan skor → `teknik_terdekat` (urutan prioritas, semua [T])

| # | Syarat | Label |
|---|---|---|
| 1 | `simetri` ≥ 0,80 | `symmetric` |
| 2 | porsi diagonal (naik+turun) ≥ 0,40, segmen ≥ 3 | `diagonal_dominance` |
| 3 | `thirds` ≥ 0,55 | `rule_of_thirds` |
| 4 | `detail.pusat` ≥ 0,55 | `center` |
| 5 | porsi `horizontal` ≥ 0,50, segmen ≥ 3 | `horizontal_layers` |
| 6 | porsi `vertikal` ≥ 0,50, segmen ≥ 3 | `vertical_dominance` |
| 7 | `blok_datar_pct` (V1) ≥ 60 dan sudut ≤ 10 | `negative_space` |
| 8 | selain itu | `campuran` |

Batas yang dikenal dari uji V2 (2026-12-02, lihat berkas uji
paket V2): kelas `center` kalah pada subjek besar yang terpusat —
sudut fitur menempel di tepi subjek membentuk cincin, jauh dari
titik pusat maupun titik sepertiga, sehingga `pusat` dan `thirds`
sama-sama rendah (kasus close-up wajah pilot-A: pusat 0,112).
Label pada frame semacam itu cenderung jatuh ke kelas garis.
Ini utang kalibrasi [T]: kandidat perbaikan = kedekatan ke
WILAYAH tengah (bukan titik) atau porsi sudut dalam sepertiga
tengah frame. Label ruang kontrol Fern juga tidak stabil antar
frame sekeluarga (simetri 0,75–0,82 mengapit ambang 0,80 →
`symmetric`/`horizontal_layers`/`campuran` bergantian).

**Kalibrasi wilayah (2026-12-03) — pengukuran ditambah, aturan
label TIDAK berubah (dengan bukti).** `metrik_komposisi` kini
juga menyimpan di `detail`: **`pusat_wilayah`** (porsi massa sudut
yang titik acuan Voronoi terdekatnya pusat frame) dan
**`thirds_wilayah_maks`** (porsi terbesar di antara empat sel
titik sepertiga) — sinyal nyata pertama untuk keterpusatan
(dokumen terpusat Tambora 0,33, tertinggi di videonya; wajah
pilot-A 0,116–0,157, tertinggi di videonya). Keduanya terbit
sebagai **detail deskriptif**, bukan masukan label. Aturan label
yang diuji lalu **DITOLAK oleh pengukurannya sendiri**: `center`
bila `pusat_wilayah ≥ 0,28` dan ≥ sel sepertiga terbesar —
Tambora tepat 1 flip membetulkan frame dokumen tegas-salah,
pilot-A 0 flip (wajah di bawah ambang; menurunkannya ikut
membalik frame Fern yang benar), Fern **20 flip** dan semuanya
shot render udara (pesawat kecil dekat tengah lanskap awan —
struktur dominannya lanskap; `center` akan menjadi kesalahan
baru). Menukar 1 perbaikan tegas dengan ±20 kesalahan probable
ditolak; gerbang rasio dan gerbang penanda diagram V1 sama-sama
gagal mengisolasi kasus dokumen dari keluarga render udara.
Keluarga fitur lain yang diuji dan gugur: sentroid massa gradien
Sobel (nyaris selalu di tengah — mengikuti tekstur), porsi massa
sudut per wilayah geometris (wajah close-up tak terbedakan dari
wide), saliency spectral-residual (close-up wajah kalah dari
shot penutup), blob Otsu komponen terbesar ("memuat tengah"
pada hampir semua frame). **Tingkat kesalahan label TIDAK
berubah**: pada baseline hitung-ulang pilot-A 27,8% (5/18),
Tambora 13,3% (2/15), Fern 5,3% (4/76, angka terbit uji V2).
Catatan prosedural: label tersimpan uji V2 menyimpang pada
10/261 frame dari berkas frame di disk hari ini (frame terekstrak
ulang oleh putaran sesudahnya) — angka terbit uji V2 tidak salah
pada masanya, tetapi tidak lagi dapat direproduksi persis dari
berkas hari ini. Jalan berikutnya yang ditunjuk data: aturan
wilayah hanya aman bila digerbang vonis diagram **protokol V4**
(yang memang sudah mengalahkan label V2 di Lapis K), bukan
penanda tekstur V1; `pusat_wilayah` kini tersedia sebagai bahan
vonis itu. Keluarga subjek-besar-terpusat dan garis-kontur-subjek
tetap tidak terjangkau fitur klasik CPU yang diuji.

## Metrik cahaya (per frame contoh, pada `wilayah_ukur`)

**`wilayah_ukur`** — wilayah piksel tempat cahaya diukur, dipilih
dengan aturan tetap dan SELALU dicatat per frame:

1. `wajah_yunet`: bila pemanggil menyebut `--model-yunet <path>`
   dan model termuat, wajah terbesar dari `cv2.FaceDetectorYN`
   diperluas 1,6× di sekitar pusatnya. **Status: jalur ini BELUM
   teruji di paket V2** — satu-satunya salinan model YuNet lokal
   berada di pemasangan clipper yang tersentuh pemeriksaan
   keamanan pada sesi pembangunan, jadi model tidak disalin,
   tidak dimuat, dan path-nya tidak dicatat di sini. Jalur aktif
   hanya dengan berkas model yang diverifikasi pemanggil sendiri.
2. `wilayah_tertajam` (bawaan, selalu aktif tanpa model): blok
   3×3 dengan varian Laplacian tertinggi = taksiran wilayah subjek.
   Kotaknya dicatat di `cahaya.wilayah_kotak`.

Konsekuensi yang harus dibaca bersama angka: wilayah tertajam
memilih blok bergradien tertinggi, jadi `kelembutan` pada wilayah
ini bias ke "keras" (uji V2: 257 dari 261 frame terbaca keras,
termasuk frame lukisan bertepi lembut) — kelembutan hanya bermakna
penuh pada wilayah wajah/subjek. Vonis ukur vs kesan mata ditulis
berdampingan di berkas uji (pola rea-video).

**Status kelembutan (kalibrasi 2026-12-03): DICABUT dari
masukan `brief_create`.** Pengukuran distribusi pada 261 frame
uji (tiga pilihan wilayah: tertajam / seluruh frame / sepertiga
tengah) menunjukkan kejenuhannya **bukan** artefak wilayah:
median lukisan pilot-A 61–75 melawan grafik vektor Fern 59–74 —
rentang bahan yang mata kenal berbeda bertumpang-tindih nyaris
penuh di semua wilayah, dan kelas `keras` tetap menelan hampir
semua frame. Diagnosisnya konstruksi: rata-rata magnitudo Sobel
hanya atas piksel tepi Canny merata-ratakan piksel yang
gradiennya sudah cukup besar untuk terdeteksi sebagai tepi — ia
mengukur *kontras tepi yang terdeteksi*, bukan kelembutan tepi
bayangan; tidak ada ambang yang memisahkan bahannya, jadi
mengkalibrasi ambang hanya mengganti nama kuantil menjadi kelas.
Keputusan: cabut, bukan kalibrasi ulang — `kelas_cahaya` Lapis K
kini murni kontras (lihat sub-bab Lapis K). Angka mentah
`gradien_tepi` tetap terbit di seksi V2 sebagai **statistik
kontras tepi**, tidak lagi menyamar sebagai ciri cahaya.

- **`rasio_kontras`** = `(P95 + 12,75)/(P5 + 12,75)` dari persentil
  luminans wilayah ukur. Kelas: < 1,8 `rendah`; 1,8–3,5 `sedang`;
  > 3,5 `tinggi`. P5/P95 mentah disimpan di `cahaya.persentil`.
- **`kelembutan`** (tepi bayangan): rata-rata magnitudo gradien
  Sobel (diskala /4) pada piksel tepi Canny di dalam wilayah.
  Kelas: < 10 `lembut`; 10–25 `sedang`; > 25 `keras`. Nilai mentah
  di `cahaya.gradien_tepi`. Proksi kasar — tepi subjek dan tekstur
  ikut terhitung, bukan hanya tepi bayangan. **Status sejak
  kalibrasi 2026-12-03: kelas ini tidak lagi masuk
  `kelas_cahaya`/`brief_create` (dicabut — lihat paragraf status
  di atas); baca angka mentahnya sebagai statistik kontras tepi,
  bukan vonis kelembutan.**
- **`suhu_warna`**: indeks `(R − B)/(R + B)` dari rata-rata kanal
  wilayah ukur (R/B mentah di `cahaya.rata_rgb`). Indeks > 0,05
  `hangat`; < −0,05 `dingin`; di antaranya `netral`.
- **`arah_cahaya_kandidat`**: perbandingan luminans sepertiga
  kiri/kanan (lalu atas/bawah) wilayah ukur; selisih relatif
  > 15% menghasilkan kandidat sisi yang lebih terang sebagai arah
  datang cahaya. Selalu berlabel `kandidat_[T]` — heuristik kasar,
  bukan pengukuran arah cahaya yang meyakinkan; pembacaan
  meyakinkannya wilayah protokol (V4).

## GLCM

Keputusan paket V2: **scikit-image TIDAK dipasang.** Tidak ada
metrik V2 yang membutuhkan GLCM — tekstur V1 (Laplacian, σ noise,
blok datar, entropi) sudah mencukupi kebutuhan lapis ini, dan
komposisi/cahaya murni cv2 + numpy yang sudah ada di venv.
GLCM dinilai ulang hanya bila ada kebutuhan tekstur arah yang
terbukti di paket berikutnya.

---

# Lapis K — Keputusan Sumber (penuh, dari v1+v2+V3)

Peran (keputusan Owner 2026-12-02): analyzer yang menentukan cara
memilih footage atau perlu create. Lapis K tidak mengukur apa pun —
ia menurunkan **spesifikasi keputusan sumber per shot** dari keluaran
V1+V2 (+ catatan protokol V4 bila diberikan, + `objek-latar.json`
Lapis V3 bila ada di folder kerja yang sama): ciri terukur pola acuan
→ rekomendasi jalur → ambang kecocokan untuk calon footage → brief
create bila jalur create. Konsumen: **footage-finder** (spesifikasi
ini dasar vonis G-FOOTAGE; kandidat di luar ambang ditolak dengan
ciri yang meleset, bukan alasan bebas) dan **video-creator**
(`brief_create` menjadi brief produksi shot). Mesinnya:
`scripts/keputusan_sumber.py`. Status toleransi bawaan: **baku
kerja — diratifikasi Owner 2026-12-02** (titik keputusan D3
ditutup lewat perintah eksekusi menyeluruh; angkanya tidak
berubah dari bawaan [T] semula dan status ini tetap dapat
direvisi). Tabel aturan keputusan tetap berstatus kalibrasi
berjalan — dikalibrasi dari produksi nyata pertama yang
melewati G-FOOTAGE dengan spesifikasi ini.

**Dua keadaan jalan (K-penuh, v3.8.0):** bila `objek-latar.json`
(keluaran `ukur_objek_latar.py`) ada di folder visual.json acuan
— atau disebut lewat `--objek-latar` — spesifikasi terbit sebagai
**K-penuh**: `objek_wajib` + `latar` terisi dari data V3 (aturan
penurunan di bawah). Tanpa berkas itu perilaku K-minimal berlaku
persis: kedua bidang `null`, tidak dikarang, dan keadaan itu
tertulis di `catatan[]` keluaran. `skala_shot` `null` di KEDUA
keadaan (lihat "Bidang yang masih tertunda").

## CLI

```
keputusan_sumber.py <visual.json acuan> --out <spesifikasi-sumber.json>
    [--shot <daftar-shot-produksi.csv>] [--protokol <catatan.json>]
    [--objek-latar <objek-latar.json acuan>] [--teks-shot <teks-shot.json>]
    [--toleransi <berkas.json>] [--judul <label acuan>]
keputusan_sumber.py --spec <spesifikasi.json> --cek <visual.json kandidat>
    --untuk <id shot> [--out <hasil-cek.json>]
    [--objek-latar <objek-latar.json kandidat>] [--target shot|jangkar]
```

`--objek-latar` menimpa pencarian bawaan (folder yang sama dengan
visual.json yang bersangkutan — acuan pada mode buat, kandidat pada
mode cek); berkas yang disebut eksplisit tetapi hilang/rusak =
gagal di awal (kode keluar 2).

- Tanpa `--shot` (**mode acuan**): satu entri per shot acuan itu
  sendiri (`shot_produksi` = `S<nn>`).
- Dengan `--shot` (**mode produksi**): CSV kolom `id, deskripsi,
  niat_visual, pola_acuan`. `pola_acuan` (nomor shot) disebut
  eksplisit menang; selain itu pola dipilih dengan pencocokan kata
  kunci [T] dari deskripsi/niat (aturan skor di bawah). Niat naskah
  yang meminta gerak parametrik (kata animasi/bergerak/tumbuh/
  parametrik) menaikkan jalur `BUAT prosedural` → `ANIMATE kode`,
  tercatat di `aturan` sebagai `+niat-animasi`.
- Stempel keluaran (perbaikan T9, 2026-12-03): entri + hasil cek
  membawa dua bidang terpisah — `toleransi_status` (ratifikasi D3,
  hanya angka toleransi) dan `aturan_status` (aturan rute =
  kalibrasi berjalan [T], belum diratifikasi; rute adalah saran,
  keputusan akhir di gerbang manusia). Stempel tunggal lama
  ("status: baku kerja — diratifikasi Owner") yang terbaca
  seolah seluruh spesifikasi diratifikasi sudah tidak dipakai;
  judul tabel `.md` memakai varian satu barisnya.
- Keluaran JSON + tabel baca `.md` di sampingnya (ringkasan untuk
  G-FOOTAGE). Format entri mengikuti contoh rencana penerapan §7b,
  diperluas: `shot_produksi, pola_acuan, klaim_narasi,
  ciri_spesifikasi{}, jalur_rekomendasi, alasan, aturan,
  toleransi{}, brief_create, toleransi_status, aturan_status`.
  `klaim_narasi` opsional — `null` bawaan, terisi dari berkas
  `--teks-shot` (lihat sub-bab "Klaim narasi" di bawah). `ciri_spesifikasi` memuat transisi masuk, palet target
  (3 hex teratas + porsi), sat/cerah rata-rata, kelas komposisi +
  sumbernya, skor komposisi + lantai minimumnya, kelas cahaya
  (`kontras_<rendah|sedang|tinggi>` — murni rasio kontras V2;
  akhiran kelembutan DICABUT pada kalibrasi 2026-12-03 karena
  metriknya jenuh secara konstruksi, lihat sub-bab metrik cahaya
  Lapis V2), suhu warna, tekstur mentah, penanda diagram, kelas
  frame protokol, durasi/rentang. **`objek_wajib` + `latar` terisi pada K-penuh**
  (aturan penurunan di sub-bab berikutnya); **`skala_shot` selalu
  `null`** — satu-satunya bidang yang tertunda (lihat "Bidang yang
  masih tertunda").
- Gagal di awal (pola skrip analyzer): visual.json hilang/bukan
  keluaran ukur_visual/seksi `v1` atau `v2` belum ada, CSV tanpa
  `id`, `pola_acuan` bukan nomor/di luar daftar, kelas komposisi
  protokol di luar kosakata v2, `objek-latar.json` yang disebut
  eksplisit hilang atau tidak berbentuk keluaran
  `ukur_objek_latar.py` → pesan jelas, kode keluar 2.

## Bidang K-penuh — penurunan objek wajib & latar (dari V3)

**`objek_wajib`** diturunkan utuh dari inventaris objek shot acuan
di `objek-latar.json`: `{sumber, daftar: [{label, jumlah,
porsi_layar}], catatan}`. Semua label yang lolos ambang deteksi
DINO pada frame jatah shot itu menjadi objek wajib, dengan SATU
penyaringan (kalibrasi 2026-12-03): pada shot berpenanda diagram,
label daftar derau bawaan — `building`, `animal`,
`computer screen` — hanya masuk bila **skor maksimum ≥ 0,50 DAN
hadir di ≥ 2 frame contoh** (kepercayaan + konsistensi antar
frame); label yang gugur tidak dibuang diam-diam melainkan
dicatat di bidang `label_disaring_derau` entri itu. Dasar
ambang: derau pada grafis terukur ≤ 0,47 dan tidak konsisten antar
frame, deteksi asli mencapai 0,72 dan persisten. Konsekuensi
jatah bawaan 1 frame/shot: syarat ≥ 2 frame tidak pernah
terpenuhi, jadi label derau pada grafis gugur semua di tingkat
STANDAR — konservatif dan disengaja; tingkat DALAM (3
frame/shot) memberi jalan lolos bagi objek yang sungguh
persisten. Shot BUKAN diagram tidak disaring. Makna bidangnya persis makna
agregat V3: `jumlah` = cacah maksimum serentak dalam satu frame;
`porsi_layar` = jumlah luas **kotak** deteksi (bukan masker),
**kotak bertumpang tindih dihitung ganda sehingga porsi bisa
> 1** — caveat ini tertulis di bidang `catatan` setiap entri.
Inventaris konten render/UI mengandung derau yang dikenal (satu
kotak multi-label, deteksi semu sepenuh frame — uji V3), jadi
daftar ini dibaca sebagai sinyal keberadaan + dominasi kasar;
gerbang manusia G-FOOTAGE boleh membuang label derau dari daftar
per produksi, tercatat, bukan diam-diam. Shot yang punya entri V3
tetapi inventarisnya kosong menerima `daftar: []` (terukur: tak
ada objek lolos ambang), bukan `null`.

**`latar`** = `{jenis, jenis_skor, places365_teratas,
tidak_berlaku, kedalaman, sumber}`. `jenis` = label Places365
teratas shot itu; pada shot berpenanda diagram `jenis` `null` dan
`tidak_berlaku: "diagram"` (aturan V3 — label adegan grafis tidak
disimpan). **`kedalaman` adalah struktur DESKRIPTIF, bukan
gerbang:** isinya `rerata_rentang`, `rerata_std_ternormalisasi`,
`std_mentah_pita` ({min, maks, rerata} std mentah frame contoh —
dihitung dari seksi frame `objek-latar.json` yang sama), `datar`,
`lapis_jelas`, dan teks `status` yang menyatakan batasnya: pita
std mentah bersifat sementara dan **berlabel utang kalibrasi**
(skala mentah = keluaran model per frame, ambang mentahnya belum
dibakukan), dan **indikator `datar` TIDAK BOLEH menjadi gerbang
lolos/gagal** — bukti uji V3: hanya 1/15 frame grafis rinci
Tambora terbaca datar karena Depth Anything menggambar relief
semu pada grafis. Mode cek TIDAK menilai kedalaman sama sekali.

**Bidang yang masih tertunda — `skala_shot`:** satu-satunya
bidang K-penuh yang belum terisi. Pengisinya adalah kandidat
model skala shot (aslakey/shot_scale) yang antre di paket V5-d;
jalur alternatif framing wajah (V2/YuNet) tidak tersedia di
lintasan ukur ini. Sampai salah satunya lulus uji banding,
`skala_shot` tetap `null` — tidak diisi dari kesan, tidak
diturunkan dari bidang lain.

## Catatan protokol (masukan `--protokol`)

JSON `{"sumber": "...", "shot": {"<nomor>": {kelas_frame,
kelas_komposisi, vonis_diagram, jenis_diagram}}}` — diekstrak dari
catatan protokol V4 (format baku `protokol-visual-dalam.md` §3).
Yang dipakai lapis ini: `kelas_komposisi` mengalahkan label v2
(koreksi protokol adalah vonis bacaan di atas ukur);
`vonis_diagram = bukan_diagram` mematikan penanda v1 (positif palsu
yang dikenal dari uji V4), `diagram`/`diagram_diegetik`
menghidupkannya; `kelas_frame` menggerakkan aturan A0;
`jenis_diagram` menjadi bonus pencocokan mode produksi. Tanpa
berkas protokol, lapis berjalan dari angka mentah — dengan salah
kenal penanda/label yang sudah dikenal (uji V2/V4), dan itu
tertulis di `catatan[]` keluaran.

## Klaim narasi (masukan `--teks-shot`, opsional)

Setiap entri spesifikasi membawa bidang `klaim_narasi`: kalimat
narasi yang dilayani shot itu. Bawaan `null`; terisi bila pemanggil
menyerahkan berkas teks shot JSON —
`{"sumber": ..., "shot": {"<kunci>": {"klaim_narasi": "..."}}}`,
nilai boleh string langsung; kunci = id shot produksi (mode
produksi) atau nomor shot acuan / id `S<nn>` (mode acuan). Berkas
disebut tetapi hilang/rusak/klaim kosong = gagal di awal.

Klaim ini **teks manusia, bukan hasil ukur**, dan lapis ini TIDAK
menilai kecocokannya dengan isi gambar: relevansi narasi↔shot
belum dinilai mesin (temuan T3, review Sonnet 2026-12-03 — pada
produksi Tambora analyzer menangkap drift nada secara penuh
tetapi temuan "klip tidak relevan" lolos total). Bidang ini ada
supaya rantai berikutnya punya klaimnya di berkas yang sama:
footage-finder memasangkannya dengan `bukti_visual` di gerbang
relevansi G-FOOTAGE — gerbang MANUSIA yang menandatangani bahwa
gambar terpilih benar-benar membuktikan klaim shot itu.

## Tabel aturan keputusan (urutan = prioritas; pertama yang cocok menang)

| # | Syarat (ciri pemicu) | Jalur |
|---|---|---|
| A0-dokumen | kelas frame protokol mengandung "dokumen" | **ARSIP-STILL** |
| A0-ui | kelas frame protokol = tangkapan UI | **GENERATE AI** |
| A0-diegetik | kelas frame "diagram diegetik" / vonis `diagram_diegetik` | **GENERATE AI** |
| A0-kartu | kelas frame protokol mengandung "kartu" | **BUAT prosedural** |
| A1-kosong | ketajaman = 0 dan entropi ≤ 0,1 (frame nyaris kosong/transisi) | **BUAT prosedural** |
| A2-adegan | penanda diagram aktif (sesudah koreksi protokol DAN veto grain foto — penanda gugur bila entropi ≥ 6,0 dan noise_sigma ≥ 1,0), entropi ≥ 6,0 dan blok datar < 50% | **GENERATE AI** (adegan render dengan layar diegetik) |
| A2-animate | penanda diagram, durasi 3,5–30 dtk, blok datar ≥ 40%, entropi < 6,0, label frame v2 berubah di dalam shot (bukti isi terbangun) | **ANIMATE kode** |
| A2-diagram | penanda diagram aktif (sesudah koreksi protokol) | **BUAT prosedural** |
| A3-render | sat ≤ 10 dan entropi ≥ 5,5 dan (blok datar ≥ 55% atau ketajaman ≤ 1700) | **GENERATE AI** (rekonstruksi/render spesifik) |
| A4-kartu-datar | blok datar ≥ 60%, entropi < 3,0, kepadatan tepi < 0,02 | **BUAT prosedural** (kartu/grafik datar, penanda luput) |
| A5-arsip | kepadatan tepi ≥ 0,05 (fotografis) dan tanda tangan presentasi still dari bidang `gerak` V3: residu gerak antar frame contoh sesudah penyelarasan geser global ≤ 6,5 dan rasio residu/mentah ≤ 0,30 (kalibrasi 2026-12-03: syarat durasi dihapus; pemicu ini hanya K-penuh — tanpa objek-latar, ARSIP tidak diputuskan di A5) | **ARSIP-STILL** |
| A5-cari | kepadatan tepi ≥ 0,05 | **CARI** |
| A6-belum-putus | tidak ada ciri di atas yang menonjol | **BELUM-PUTUS** — rute tidak diputuskan di lapis ini; wajib catatan protokol V4 atas shot ini, manusia memutuskan di G-FOOTAGE (perbaikan T4, 2026-12-03: A6 lama jatuh ke CARI dengan akurasi 1/10 di produksi — "tidak tahu" tidak lagi diterjemahkan menjadi CARI) |

Setiap entri membawa `alasan` satu baris yang menyebut angka ciri
pemicunya + `aturan` (id tabel ini) — keputusan tanpa ciri yang
bisa ditunjuk tidak sah di lapis ini.

**Kalibrasi A2-animate (uji K-minimal, 2026-12-02):** draf pertama
aturan ini (diagram + durasi ≥ 8 + label frame bervariasi) menembak
pada bundel shot detektor Tambora berisi rangkaian kartu statis
(S1 131,8 dtk, S3 38,8 dtk) — variasi label antar frame contoh pada
bundel panjang berarti bundelnya berisi kartu berbeda-beda, bukan
satu grafik yang terbangun. Syarat diperketat: durasi ≤ 30 dtk +
blok datar ≥ 40% (satu bidang grafik). Bundel > 30 dtk diperlakukan
sebagai rangkaian grafik statis → A2-diagram. Sempitnya proksi ini
dinyatakan: gerak parametrik yang sesungguhnya adalah wilayah
niat naskah (mode produksi) dan V3/V5, bukan angka v1/v2.

**Kalibrasi kelas rute (putaran kalibrasi K, 2026-12-03)** —
empat perubahan aturan dari temuan uji buta Juliane-Fern (semua
ambang baru [T], disetel dari distribusi Fern + Juliane-Fern):
(1) **veto penanda diagram oleh grain foto** di A2: penanda aktif
dengan entropi ≥ 6,0 tetapi noise_sigma ≥ 1,0 (grain sensor =
bukti tekstur foto; render/grafik bersih tidak memilikinya)
diveto dan shot dinilai sebagai foto di A3/A5 — menutup 4 dari 5
positif palsu A2-adegan; sisa 1 (foto kabin gelap berderau
rendah, kembar ciri dengan render sah) adalah kegagalan sisa
yang dikenal. (2) **permukaan A3-render diperketat**: datar
≥ 55% (dari 20%) ATAU tajam ≤ 1700 (dari 1000) — gambar
datar-sedang DAN tajam adalah tekstur foto, bukan render.
(3) **pemicu A5-arsip diganti dari durasi ke isi + presentasi**
(lihat baris tabel): bidang `gerak` baru di objek-latar (residu
antar frame contoh sesudah penyelarasan geser global, dihitung
tanpa model) memisahkan foto yang ditahan dari footage bergerak;
selisih piksel mentah TIDAK memisahkan (still produksi diberi
Ken Burns). (4) **jendela A2-animate diturunkan ke 3,5 dtk**
dengan syarat bukti perubahan isi (label frame v2 berubah)
sebagai pengikat — kelas kini terjangkau secara struktural,
tetapi pada himpunan regresi tetap 0/4: mengendurkan syarat
bukti diukur menangkap mayoritas kolam BUAT yang tak
terpisahkan, dan pembeda sah kelas ini adalah niat naskah (jalur
override mode produksi + vonis protokol V4). Hasil jalan
regresi sesudah kalibrasi: sub-bab "Akurasi rute" di bawah.

**Pencocokan pola mode produksi [T]:** skor per shot acuan —
kata diagram + penanda aktif = 3 (+2 bila `jenis_diagram` protokol
menyebut kata yang sama); kata foto/dokumen + tekstur fotografis
(tepi ≥ 0,05, atau entropi ≥ 7 dan ketajaman ≥ 3000) = 3 + tepi;
kata dokumen + kelas frame protokol dokumen = 4. Skor tertinggi
menang, seri → nomor shot terkecil. Tanpa kata kunci cocok: pola
generik = shot dengan skor komposisi median. Heuristik kasar yang
disengaja transparan; `pola_acuan` eksplisit selalu lebih sah.

## Akurasi rute — dua pengukuran (dalam-sampel vs Juliane-Fern: uji buta → himpunan regresi)

Ketepatan rute Lapis K kini punya DUA angka yang wajib dibaca
berdampingan; mencampur keduanya adalah kesalahan baca.

**Dalam-sampel — 41/56 (73%) vs mayoritas 66%.** Produksi
recreate Tambora (2026-12-02): rute alat dibandingkan dengan
kelas sumber produksi asal. Bahan ini IKUT MEMBENTUK aturan
(seluruh kalibrasi A2/A6 lahir dari bahan uji Tambora/Fern),
dan kelas acuannya adalah pilihan produksi asal sendiri —
angka ini mengukur kesepakatan dengan produksi lama pada bahan
yang dikenal aturan, bukan ketepatan atas bahan asing.

**Uji buta (pengukuran 2026-12-03, kode v3.8.1) — 51,8%
keseluruhan / 62,0% dari yang diputuskan, +14,2 poin di atas
mayoritas 37,6%.** Juliane-Fern (85 shot, sesudah perbaikan T4
A6→BELUM-PUTUS): label rute manusia dibekukan SEBELUM alat
dijalankan (berkas label ber-cap waktu + sha256), atas video
yang saat itu tidak ikut membentuk aturan. Rincian: alat memutuskan 71/85 (CARI 38 · BUAT 25 ·
GENERATE 8) dan tepat pada 44; **BELUM-PUTUS 14/85 (16,5%)**
bekerja sebagaimana dirancang — aturan A6 lama akan membuang
14 shot itu ke CARI dan hanya 2 yang benar. Distribusi label:
BUAT 32 · CARI 31 · ARSIP 17 · ANIMATE 4 · GENERATE 1.
Presisi BUAT 88% (22/25); nol kontaminasi silang BUAT↔CARI.
**Caveat label: label uji buta dibuat oleh agen pembaca, bukan
Owner** — yang terukur adalah kesepakatan alat dengan penilaian
agen atas bahan asing.

**Status himpunan Juliane-Fern sesudah putaran kalibrasi K
(2026-12-03): HIMPUAN REGRESI.** Putaran kalibrasi K menyetel
aturan MEMBACA distribusi 85 shot ini melawan label bekunya,
jadi himpunan ini bukan lagi bahan buta; angka jalan buta di
atas adalah catatan historis pengukuran pada kode v3.8.1, bukan
status himpunan hari ini. Jalan regresi kode hasil kalibrasi
pada himpunan yang sama: **57,6% keseluruhan (49/85), 72,1%
dari yang diputuskan (49/68)**, BELUM-PUTUS 17 — angka REGRESI
dalam-himpunan-kalibrasi (membuktikan aturan baru tidak merusak
dan kelas mati terjangkau), BUKAN akurasi buta. Per kelas pada
jalan regresi: ARSIP-STILL 7/17 (dari 0/17), kesalahan lintas
keluarga foto→GENERATE 8 → 1, ANIMATE tetap 0/4 (lihat catatan
kelas di bawah), ketepatan keluarga rute 67/68 (98,5%) dari
yang diputuskan. Klaim buta berikutnya butuh bahan baru — video
yang tidak ikut membentuk aturan mana pun, dengan label manusia
(bukan agen) dibekukan sebelum alat dijalankan.

**Kelas mati struktural (temuan uji buta, kode v3.8.1):**
- **ARSIP-STILL 0/17** — alat tidak pernah menerbitkan rute ini:
  syarat durasi A5-arsip (≥20 dtk) tidak pernah terpenuhi pada
  tata bahasa shot pendek (shot terpanjang video ini 7,71 dtk);
  16 dari 17 jatuh ke CARI, 1 ke BELUM-PUTUS.
- **GENERATE presisi 0/8** — 5 tembakan lewat A2-adegan: penanda
  diagram positif palsu pada FOTO bertekstur fotografis
  (entropi 6,77–7,52, blok datar 25–33%); 3 lewat A3-render pada
  foto gelap/desaturasi.
- **ANIMATE 0/4** — jendela durasi A2-animate (8–30 dtk) melawan
  diagram bahan ini (3,90–5,99 dtk): 3 jatuh ke BUAT, 1 ke
  BELUM-PUTUS.

**Status ketiga kelas sesudah kalibrasi K (jalan regresi pada
himpunan yang sama, BUKAN jalan buta):** ARSIP-STILL hidup —
7/17 tertangkap (recall 41% adalah plafon sinyal geser-global
pada bahan ini; 10 sisanya still berdissolve internal / zoom
kuat / overlay bergerak, residunya di luar jangkauan tanda
tangan itu). GENERATE salah tembak tinggal 1 — foto kabin gelap
yang kembar ciri dengan render sah di semua sumbu v1/V3 yang
tersedia (kegagalan sisa yang dikenal, dinyatakan bukan
disembunyikan). ANIMATE tetap 0/4 dengan bukti terukur:
mengendurkan syarat bukti perubahan isi menangkap mayoritas
kolam BUAT yang tak terpisahkan pada semua sumbu terukur —
pembeda sah kelas ini adalah niat naskah, dan jalurnya memang
sudah ada (override niat mode produksi + vonis protokol V4);
kelasnya kini terjangkau secara struktural, bukan mati oleh
jendela.

**Lima sasaran kalibrasi** dari uji buta: (1) syarat durasi
A5-arsip untuk tata bahasa shot pendek; (2) penjaga A2-adegan —
penanda diagram tidak boleh menembak pada tekstur fotografis;
(3) penjaga A3-render terhadap foto gelap/desaturasi; (4)
jendela durasi A2-animate; (5) langit-langit kepadatan tepi A4
terhadap pita subtitel bakar. Sasaran (1)–(4) DIKERJAKAN pada
putaran kalibrasi K 2026-12-03 (aturan baru pada tabel di atas,
hasil regresi pada paragraf status himpunan); sasaran (5)
masih terbuka. Uji buta TIDAK bisa diulang pada himpunan ini —
ia sudah menjadi himpunan regresi; klaim buta berikutnya
menunggu bahan baru. Status lapis ini tidak berubah oleh
semua itu: **saran rute bergerbang manusia** — dibaca dua
keluarga (keluarga cari CARI/ARSIP vs keluarga buat
BUAT/ANIMATE/GENERATE), alat tepat pada 63/71 (89%) shot yang
diputuskan pada jalan buta, dan pada jalan regresi sesudah
kalibrasi 67/68 (98,5%) — angka regresi, bukan bukti kenaikan
status.

## Toleransi & cek kandidat

Bawaan hidup di `references/toleransi-sumber-bawaan.json`
(ditimpa per produksi lewat `--toleransi`) — **baku kerja,
diratifikasi Owner 2026-12-02** (keputusan D3; angka sama dengan
bawaan [T] semula, tetap dapat direvisi): `jarak_palet_maks`
12,0 (ΔE76 CIELAB antara warna dominan kandidat dan warna target
terdekat), `sat_toleransi_pct` 20, `cerah_toleransi_pct` 20
(keduanya ±% relatif, skala signalstats — kandidat WAJIB diukur
dengan lintasan ukur yang sama: still dibungkus jadi video pendek
lalu `ukur_visual.py`), `komposisi_harus` = `sama_atau_setara`,
`skor_komposisi_min_delta` 15. Dua kunci mode jangkar menyusul
belakangan dan berstatus [T] (bukan bagian ratifikasi D3):
`jangkar_jarak_palet_maks` 20,0 dan `jangkar_faktor_sebar` 1,0 —
dikalibrasi terhadap himpunan yang diterima Owner 2026-12-03;
lihat "Kalibrasi jangkar" pada sub-bab mode `--target jangkar`
di bawah.

**Lantai absolut [T] (perbaikan T5, 2026-12-03):**
`sat_lantai_absolut` 2,0 dan `cerah_lantai_absolut` 5,0 (satuan
signalstats 0-255). Ambang sat/cerah yang berlaku =
**maks(pita relatif, lantai)**. Dasar: pita ±20% relatif
menyempit sampai di bawah ±1 satuan pada bahan desaturasi
(44/76 shot Fern bersaturasi < 5; 18/56 entri Tambora), sementara
deviasi sampling yang teramati saja (still satu frame melawan
rerata shot-nya sendiri, uji K-penuh) = 1,0 satuan — gerbang lama
menolak kandidat oleh derau sampling. Lantai sat 2,0 = 2× deviasi
itu dan persis = pita relatif pada sat 10, jadi ia hanya
melebarkan pita di wilayah desaturasi; lantai cerah 5,0
konstruksi analog (= pita relatif pada cerah 25). Keduanya [T],
bahan kalibrasi produksi berikutnya.

Kesetaraan kelas komposisi untuk cek (definisi `sama_atau_setara`
pada toleransi baku kerja di atas): sama persis = setara;
`symmetric` ↔ `center` setara; `horizontal_layers` ↔ `campuran`
setara; target `campuran` menerima kelas apa pun.

Mode `--cek` menilai kandidat terhadap satu entri spesifikasi:
tiga pemeriksaan gerbang (jarak palet, sat, cerah — sat/cerah
dengan lantai absolut di atas) + kelas komposisi sebagai
**peringatan** → vonis `LOLOS`/`GAGAL` + daftar `alasan_gagal`
yang menunjuk ciri melesetnya. Untuk entri berjalur create,
vonisnya `TIDAK BERLAKU` — tidak ada kandidat untuk dicek; yang
berlaku `brief_create`-nya. Untuk entri **BELUM-PUTUS** vonisnya
juga `TIDAK BERLAKU`: rute belum diputuskan, kandidat tidak
dinilai sebelum catatan protokol V4 + keputusan manusia.

**Kesamaan kedalaman contoh (perbaikan T5, 2026-12-03).**
Kandidat dan acuan WAJIB terukur pada kedalaman contoh yang
sama (`visual_dalam.kedalaman` kandidat vs `kedalaman_acuan`
yang tercatat di spesifikasi). Berbeda = cek **DITOLAK** sebelum
ciri apa pun dinilai (hasil tertulis ber-vonis `DITOLAK`, kode
keluar 2, pesan menyebut kedua kedalaman + perintah ukur ulang):
angka dari kedalaman berbeda tidak terbandingkan — rerata dan
label bergeser mengikuti jumlah frame contoh. Bila salah satu
berkas tidak mencatat kedalamannya, pemeriksaan ini dilewati
dan pencatatannya tertulis di hasil.

**Komposisi = peringatan, bukan gerbang (perbaikan T5).**
Sejak 2026-12-03 kelas komposisi tidak lagi menggagalkan
kandidat: ketidaksamaan/setara-nya dicatat di daftar
`peringatan` hasil cek. Alasannya terukur: label komposisi
berayun antar kedalaman ukur, dan di produksi recreate berkas
yang **identik** dengan acuannya pernah GAGAL oleh ciri ini
(S30-b). Kesetaraan `sama_atau_setara` tetap dihitung dan
dilaporkan per entri periksa (`gerbang: false`).

**Mode `--target jangkar` (perbaikan T5).** Bawaan
`--target shot`: target = ciri shot pola acuan itu sendiri.
`--target jangkar` menilai nada kandidat terhadap **jangkar
video acuan** — palet agregat video + median sat/cerah seluruh
shot acuan (dihitung dari `visual.json` acuan yang tercatat di
spesifikasi) — untuk shot **pencilan**: shot yang nada
sendirinya menyimpang dari videonya, sehingga menambatkan
kandidat ke nada shot itu justru melestarikan penyimpangannya.
Yang dinilai terhadap jangkar hanya nada (palet/sat/cerah,
lantai absolut berlaku sama); komposisi tidak dinilai pada mode
ini; cek objek wajib tetap berjalan. Hasil membawa blok
`jangkar` (palet + kedua median + sumbernya) dan
`mode_target: "jangkar"`.

**Kalibrasi jangkar (tindak lanjut T5, re-skor 2026-12-03)
[T].** Re-skor mengukur gerbang terhadap 19 aset Commons final
recreate — himpunan yang tonalitasnya DITERIMA mata Owner
(vonis G-HUMAN 2026-12-03) — dan mode jangkar hanya meloloskan
**1/13** entri yang diputuskan: pita ±20% dari satu median
menolak aset yang videonya sendiri terima. Kalibrasi ulang
(kandidat diukur ulang STANDAR, kedalaman sama; parameter baru
berlabel [T] — **dikalibrasi terhadap himpunan yang diterima
Owner 2026-12-03**, bukan bagian ratifikasi D3):
- **Palet jangkar = top-5 agregat** (seluruh warna agregat
  terekam), bukan top-3: top-3 hanya mencakup 77,5% piksel
  video acuan uji — warna ke-4/5 (11,8% + 10,8%) adalah palet
  video itu sendiri. Capnya sendiri: `jangkar_jarak_palet_maks`
  **20,0** ΔE76 (selisih teramati terbesar pada aset diterima
  16,13; mode shot tetap 12,0).
- **Suku sebaran pada ambang sat/cerah**: ambang =
  maks(pita relatif, lantai absolut, `jangkar_faktor_sebar` ×
  IQR ciri itu antar shot acuan), faktor **1,0** — satu lebar
  sebaran tengah distribusi acuan, faktor terkecil yang mencapai
  kesepakatan penuh pada nada (sat acuan uji: IQR 5,95 melawan
  selisih maks 3,65; cerah: IQR 84,83 melawan 59,0 — video acuan
  bimodal, rentang cerah shotnya sendiri 34,9–208,0). Blok
  `jangkar` kini juga mencatat kedua IQR + faktor + cap yang
  dipakai; entri periksa sat/cerah membawa `ambang_sebar`.
- **Lantai absolut TIDAK berubah** (sat 2,0 / cerah 5,0):
  simulasi grid menunjukkan kenaikan lantai sampai 8/20 tidak
  mengubah satu pun vonis pada himpunan ini — kegagalan mode
  shot didominasi palet + cerah relatif terhadap shot lama yang
  menyimpang, dan itu wilayah mode jangkar, bukan lantai.
- **Hasil sesudah**: mode jangkar **11 LOLOS / 2 GAGAL / 6
  TIDAK BERLAKU** — 11/11 entri berkegagalan murni nada lolos;
  2 GAGAL sisa adalah kegagalan **isi** (objek wajib `building`
  tidak hadir: S07-a, S31-b) yang memang harus tetap GAGAL.
  Mode shot tidak berubah (3/10/6, terverifikasi identik per
  entri periksa). Gerbang tetap penasihat di bawah G-FOOTAGE —
  kalibrasi ini menyelaraskan nada gerbang dengan mata Owner
  pada satu himpunan; himpunan produksi berikutnya adalah uji
  lanjutnya.

**Cek objek wajib (K-penuh).** Bila entri spesifikasi memuat
`objek_wajib` ber-`daftar` tak kosong DAN data objek kandidat
tersedia (`objek-latar.json` di folder kandidat, atau disebut
lewat `--objek-latar`), mode cek menambah satu pemeriksaan per
objek wajib: **kehadiran labelnya** pada inventaris objek
kandidat. Objek wajib yang hilang membuat kandidat **GAGAL**
dengan objeknya disebut di `alasan_gagal` ("objek wajib
'airplane' tidak hadir …"); hasil cek membawa blok `cek_objek`
berstatus `dijalankan` + daftar `objek_hilang`. Menilai objek
kandidat berarti menjalankan `ukur_objek_latar.py` pada kandidat
lebih dulu — bebannya mengikuti tingkat kedalaman produksi
(DINO bertingkat 1 frame/shot adalah bawaan ekonomisnya).
**Tanpa data objek kandidat, cek objek DILEWATI dan dicatat
dilewati** (`cek_objek.status: "dilewati"` + catatan alasannya)
— dilewati BUKAN dianggap lolos: vonis keseluruhan hanya dari
pemeriksaan yang benar-benar berjalan, dan catatan "dilewati"
itu yang dibaca gerbang G-FOOTAGE. Keadaan yang sama berlaku
bila inventaris kandidat `null` (frame-nya tidak termasuk jatah
DINO). Entri spesifikasi tanpa `objek_wajib` (K-minimal)
berstatus `tidak_berlaku` untuk cek ini. Yang dicek hanya
kehadiran — ambang `porsi_layar` minimum per objek belum
diberlakukan (angka porsi acuan ikut tercatat di entri periksa
sebagai bahan kalibrasi), dan kedalaman tidak dicek sama sekali
(batas deskriptif di sub-bab bidang K-penuh).

**Aturan kalibrasi cek — kandidat dinilai sebagaimana akan
disajikan (D3; bukti uji K-minimal 2026-12-02).** Target
spesifikasi diukur dari *penyajian final* (aset sudah di-grade,
diletakkan pada latar, dirata-rata di dalam shot), jadi kandidat
footage TIDAK dinilai dari berkas mentahnya: kandidat diukur
sesudah perlakuan penyajian yang diniatkan, atau angka
cerah/saturasi kandidat dinormalisasi ke acuan penyajian
spesifikasi (kecerahan/saturasi target) sebelum dibandingkan.
Bukti angkanya dari uji: sebuah dokumen arsip sebagai aset
mentah ber-cerah 202,7 melawan target penyajian final 66,6
— selisih 136,1, jauh di luar ambang ±20% — dan sebuah foto
arsip meleset saturasi 0,18 di atas pita (kandidat 12,9 vs
target 10,6); kedua aset itu justru yang benar-benar terpilih
di produksi acuan ujinya, jadi cek dari berkas mentah menolak
aset yang benar secara sistematis.

## Batas yang dikenal (dari uji K-minimal + K-penuh, 2026-12-02)

Rincian: berkas uji paket K-minimal (`uji-k.md`) dan K-penuh
(`uji-k-penuh.md`) di folder riset.

- Satuan keputusan adalah **shot detektor** `scenes.csv`, yang bisa
  membundel banyak segmen produksi (Tambora: 5 shot detektor untuk
  56 segmen) — ciri adalah campuran segmen di dalam rentangnya;
  keputusan per segmen produksi menunggu daftar shot yang lebih
  halus atau pemotongan jendela.
- Tanpa catatan protokol, penanda diagram yang positif palsu
  (dokumen berbaris teks, lanskap datar) menggerakkan A2 mentah —
  pada uji, dokumen Tambora S2 jatuh ke BUAT tanpa protokol dan ke
  ARSIP-STILL dengan protokol. Protokol adalah jalur konsumsi yang
  sah selama salah kenal itu terbuka.
- A2-adegan adalah heuristik entropi: grafik lepas yang rinci bisa
  tertukar adegan dan sebaliknya; id aturan selalu tercatat supaya
  vonis bisa diaudit per shot.
- **(K-penuh, uji 2026-12-02)** Derau inventaris V3 merambat ke
  spesifikasi apa adanya: label semu sepenuh frame (mis.
  `computer screen` ±0,98 pada shot render Fern) ikut menjadi
  objek wajib dan ikut dicek kehadirannya — kandidat yang sah
  bisa GAGAL oleh label derau. Mitigasinya manusiawi dan tercatat
  (gerbang G-FOOTAGE membuang label derau per produksi), bukan
  penyaringan diam-diam di lapis ini.
- **(K-penuh, uji 2026-12-02)** Kandidat berupa SATU frame still
  dari shot acuan bisa meleset pita saturasi ±20% terhadap
  rerata shot-nya sendiri (teramati: selisih 1,0 vs ambang 0,94)
  sementara potongan klip dari rentang shot yang sama lolos
  semua ciri — gema pelajaran "dinilai sebagaimana disajikan":
  kandidat untuk shot bergerak dinilai sebagai klip, bukan
  still tunggal, bila memungkinkan. **Tindak lanjut 2026-12-03:**
  kasus persis ini kini LOLOS oleh lantai absolut (ambang
  berlaku 2,0 > selisih 1,0) — lihat "Lantai absolut" di sub-bab
  toleransi; pelajaran klip-vs-still tetap berlaku sebagai
  keutamaan, bukan lagi penentu vonis pada bahan desaturasi.
- **(Perbaikan Sonnet, 2026-12-03)** Tiga perubahan perilaku
  dari review penutup: (1) A6 tidak lagi menghasilkan CARI —
  shot tanpa pemicu aturan positif berstatus BELUM-PUTUS dan
  menunggu catatan protokol V4; pada regenerasi spesifikasi uji,
  Fern 8 shot berubah (S04, S38, S43, S44, S68, S71, S74, S75 —
  termasuk shot yang oleh reviewer dinilai salah rute CARI),
  Tambora 0; rute aturan positif tidak berubah satu pun.
  (2) Gerbang cek D3 diperbaiki (kesamaan kedalaman, lantai
  absolut, komposisi peringatan, mode jangkar) — sub-bab
  toleransi. (3) `ukur_visual.py` menolak folder kerja milik
  video lain (sha256 di `visual.json`; `--paksa` membersihkan)
  — frame basi tidak lagi bisa tercampur antar video (T1).
- **(Tindak lanjut T1 + T4, re-skor 2026-12-03)** Dua penutup
  lanjutan: (1) `--paksa` kini menginvalidasi SEMUA artefak
  turunan folder — penulisan visual.json mulai dari objek kosong
  (seksi v2 video lama tidak terbawa) dan objek-latar.json
  dihapus — karena reproduksi re-skor menunjukkan folder bekas
  `--paksa` masih bisa menerbitkan spesifikasi campuran dua
  video (palet video baru + kelas cahaya dan objek wajib video
  lama). Jalan V2/V3 atas folder bekas `--paksa` wajib diulang.
  (2) `ukur_objek_latar.py` mencatat `sumber.sha_video` dan
  `keputusan_sumber.py` MENOLAK objek-latar yang cap sha-nya
  tidak cocok dengan visual.json yang dibaca (kode keluar 2);
  objek-latar tanpa cap terhadap visual.json bercap juga ditolak
  (asal-usul tak terbukti); visual.json warisan tanpa cap tetap
  diterima dengan catatan tertulis. Batas yang diakui tetap:
  folder warisan 3.6.0 tanpa cap sha dan scenes.csv berdurasi
  sama masih diterima (frame selalu segar; batas shot bisa saja
  milik video lain). Akurasi rute sesudah perbaikan T4 diukur
  ulang pada himpunan Juliane-Fern (jalan buta 2026-12-03;
  himpunan itu kini berstatus himpunan regresi sesudah kalibrasi
  K) — lihat sub-bab "Akurasi rute — dua pengukuran"; angka
  41/56 kini berlabel dalam-sampel.

---

# Lapis V3 — Objek & latar (model, frame contoh)

Mesin: `scripts/ukur_objek_latar.py`, dijalankan dengan
`~/venv-visual/bin/python` (torch 2.15 CPU + transformers 5.25 +
torchvision 0.29 — venv TERPISAH; jangan mencampur pin dengan
venv-analyzer/venv-clipper). Masukan: `visual.json` + `visual_frames/`
dari jalan `ukur_visual.py` — video TIDAK didekode ulang (Doktrin
Sampel & Ubin). Keluaran: berkas sendiri `objek-latar.json` di folder
kerja (pola pemisahan berkas `keputusan_sumber.py`); `visual.json`
tidak diubah. Nama bidang selaras dengan yang dibaca lapis lain:
`shot`, `rentang`, `penanda`, `frame_contoh`/`berkas`, `objek`,
`latar`, `kedalaman`.

Tiga model berjalan SERIAL — satu model pada satu waktu, tiap model
dimuat SEKALI per proses dan dibebaskan sebelum model berikutnya.
Tahap menyiapkan bobot (snapshot HF + bobot Places365) berjalan
TERPISAH sebelum inferensi apa pun (pelajaran probe: jalan DINO
pertama mati SIGTERM pada 356 dtk saat unduh 689 MB dan inferensi
berjalan dalam satu jendela yang sama).

## Anggaran waktu terukur (probe 2026-12-02 + uji paket V3, mesin ini)

| Model | dtk/frame | RAM puncak | Cakupan |
|---|---|---|---|
| Places365 ResNet50 | 0,33 (probe); 0,14–0,15 (uji, sesudah pemanasan) | ±0,54 GB | semua frame contoh |
| Depth Anything V2 Small | 1,6 (probe); 1,3–1,6 (uji) | ±0,67 GB | semua frame contoh |
| Grounding DINO tiny | 25,1 (probe); 24–28 (uji) | ±2,4 GB | **bertingkat: 1 frame/shot** |

Konsekuensi anggaran yang dinyatakan apa adanya: satu video 76 shot
pada tingkat STANDAR ≈ Places365 ±0,5 menit + Depth ±6 menit + DINO
±32–36 menit. DINO adalah satu-satunya penentu biaya lapis ini.
`--frame-per-shot 3` melipatgandakan bagian DINO (±1,6 jam untuk
76 shot) — hanya untuk tingkat DALAM atau perintah eksplisit.
Tahap siapkan bobot juga bisa bermenit-menit bila cache HF perlu
verifikasi/penyegaran jaringan (teramati 200 dtk pada uji pilot-A)
— itu biaya tahap siapkan, bukan inferensi.

## Bidang keluaran (`objek-latar.json`)

- `frame[]` per frame contoh: `{shot, berkas, t, objek, latar,
  kedalaman}`. `objek` = daftar deteksi pada frame jatah DINO,
  `null` pada frame lain (null berarti "tidak dijalankan", BUKAN
  "tidak ada objek").
- `shot[]` per shot: `{shot, rentang, penanda, objek, latar}` —
  agregat objek + latar (aturan agregat di bawah).
- `tahap{}`: waktu siapkan/muat/inferensi per model + RSS puncak
  proses — anggaran lapis selalu bisa diaudit dari keluarannya.
- `parameter{}`: kedalaman, jatah DINO, prompt, ambang — jalan
  selalu bisa direproduksi dari berkasnya.

## Objek — Grounding DINO tiny

- **Prompt bawaan (titik keputusan D4) [T]:** `person . vehicle .
  building . animal .` (orang/kendaraan/bangunan/hewan dari
  rencana). `--prompt` MENGGANTIKAN daftar itu utuh — benda kunci
  genre/naskah (airplane, map, computer screen, …) disebut
  pemanggil lewat argumen ini.
- Ambang skor + ambang teks pasca-proses: 0,25 (sama dengan probe).
- Per deteksi: `label` + `label_mentah`, `skor`, `kotak`
  ternormalisasi 0–1 `[x0, y0, x1, y1]`, `rasio_luas` kotak.
  Pasca-proses transformers 5.25 kadang menggabungkan label
  antarfrasa (probe: "airplane building vehicle") atau memecahnya
  jadi token sebagian ("figure", "stick") — `label` dinormalisasi
  ke frasa prompt terpanjang yang terkandung di dalamnya, label
  aslinya tetap disimpan di `label_mentah` untuk audit.
- Agregat per shot: `jumlah` = cacah maksimum serentak label itu
  dalam SATU frame DINO; `porsi_layar` = jumlah luas kotak label
  itu terbesar dalam satu frame. Kotak bertumpang tindih dihitung
  ganda, jadi `porsi_layar` BISA > 1 pada deteksi bertumpuk
  (teramati pada grafis Tambora: `map` 2,35, `chart` 2,53). Baca
  sebagai sinyal keberadaan + dominasi kasar, bukan tutupan layar
  eksak.
- **Rasio luas berasal dari KOTAK deteksi, bukan masker. SAM 2
  DITUNDA** — penyimpangan sadar dari rencana sintesis: SAM 2
  adalah model terberat di kelasnya (enkoder per frame + memori
  antar frame; perkiraan dokumentasi menempatkan biayanya sekelas
  atau di atas DINO) dan BELUM diprobe di mesin ini. Tanpa masker:
  tidak ada bidang `gerak`, tidak ada porsi layar eksak, tidak ada
  pelacakan antar frame contoh. Bidang itu tidak diisi dan tidak
  dikarang; masuknya SAM 2 menunggu uji muat tersendiri.

## Latar — Places365 (ResNet50, bobot resmi MIT CSAIL)

- Per frame contoh: 3 label teratas + skor softmax. Agregat per
  shot: skor maksimum per label lintas frame contoh shot itu,
  3 teratas.
- **Aturan `tidak_berlaku` (pelajaran probe, mengikat):** shot
  berpenanda `diagram` (v1) → inferensi dilewati, keluaran
  `places365: null, tidak_berlaku: "diagram"`. Label adegan untuk
  grafis tidak bermakna (probe: grafis garis waktu terbaca
  `ice_shelf` 0,54) dan TIDAK disimpan sebagai label adegan.
  Konsekuensi yang dinyatakan: shot yang penanda diagramnya
  positif palsu kehilangan label latar di lapis ini (perbaikannya
  jalur protokol V4, bukan menimpa di sini); sebaliknya shot
  grafik yang LUPUT dari penanda (negatif palsu v1) tetap menerima
  label Places365 yang sama tidak bermaknanya — teramati pada
  Tambora shot 4 (`home_theater` pada shot bagan). Label latar
  selalu dibaca bersama `penanda` + vonis protokol.

## Kedalaman — Depth Anything V2 Small

Statistik per frame dari peta kedalaman relatif model (skala
arbitrer per frame): `min`, `maks`, `rerata`, `rentang`, `std`
mentah, plus dua turunan ternormalisasi — `std_ternormalisasi`
= std/rentang, dan `porsi_pita_dominan` = porsi piksel terbesar
dalam satu dari 10 pita histogram rentang.

- `datar` [T]: `porsi_pita_dominan ≥ 0,60`.
- `lapis_jelas` [T]: `std_ternormalisasi ≥ 0,15` dan tidak datar.
- Agregat per shot: rerata `rentang` + rerata `std_ternormalisasi`
  lintas frame contoh; `datar` = mayoritas frame; `lapis_jelas`
  = salah satu frame.
- **Status kalibrasi (uji V3 — dicatat apa adanya):** indikator
  `datar` LEMAH pada grafis. Depth Anything menggambar relief
  semu pada peta/bagan datar, sehingga hanya 1 dari 15 frame
  Tambora (yang shot-shotnya didominasi grafis datar) terbaca
  `datar`. Pemisah terkuat yang teramati justru `std` MENTAH:
  grafis Tambora 0,36–0,81, ilustrasi pilot-A 1,7–2,2, dan
  frame berlapis probe 1,2–1,5 — tetapi skala mentah adalah
  keluaran model per frame, jadi ambang mentah belum dibakukan.
  Utang kalibrasi: rumuskan indikator datar gabungan (std mentah
  + porsi pita) dan uji ulang pada korpus yang sama sebelum
  status indikator ini naik. `std_ternormalisasi` dan
  `lapis_jelas` tetap sah sebagai pembanding relatif ANTAR
  frame/shot dalam satu video, bukan vonis absolut lintas video.

## Batas keras & gagal-di-awal

- Sisi panjang frame > 768 px diturunkan di memori sebelum
  DINO/Depth (frame contoh V1 sudah 640 px, jadi jalur ini
  jarang aktif).
- Gagal di awal (kode keluar 2, pola skrip analyzer): visual.json
  hilang / bukan keluaran `ukur_visual.py` / seksi `v1` kosong;
  `visual_frames/` atau berkas `frame_contoh` hilang; pustaka
  model tidak termuat (venv salah — pakai `~/venv-visual`);
  `--frame-per-shot` di luar {1, 3}; prompt kosong sesudah
  dipecah; bobot Places365 tidak bisa disiapkan (unduh gagal dan
  tidak ada salinan lokal).


## Riwayat kalibrasi (dipindah dari SKILL.md, efisiensi C9/E-1)

Dipindah verbatim dari SKILL.md video-analyzer pada 2026-12-03 (Tahap 1.5 V1/V2/V3/V4 dan Lapis K). Kalimat/butir yang dibawa utuh dalam bentuk aslinya; "di bawah"/"di atas" mengacu pada letak asal di SKILL.md.

### V1 bukti jalan pertama

- Bukti jalan pertama (2026-12-02, uji paket V1): pilot-A 37,5 dtk →
  5/5 batas terklasifikasi benar saat dicek mata (semua hard cut);
  final Tambora (penuh dissolve antar still; detektor lama hanya
  menemukan 4 cut) → transisi gradual terlaporkan sebagai dissolve
  lewat sapuan; video Fern 716 dtk → palet agregat konsisten dengan
  catatan "abu-abu desaturasi + biru dingin". Angka lengkap +
  kalibrasi ambang yang masih terbuka: berkas uji paket V1 di folder
  riset analyzer.

### V1 kalibrasi sapuan

- **Kalibrasi sapuan (2026-12-03): recall transisi V1 kini 98%
  (54/55, FP 0)** **dalam-sampel** — profil disetel pada bahan yang sama; recall buta belum diukur (perbaikan C8, 2026-12-03) — terhadap kunci jawaban segmentasi produksi
  Tambora — naik dari 73% (40/55) profil lama; profil diganti ke
  perubahan-per-0,5-dtk @5 fps (port mentah 5 fps justru menurunkan
  recall — jangan diulang). Utang kalibrasi dissolve jalur
  segmentasi-diketahui **tertutup** (target >85%). **Caveat
  presisi footage bergerak:** pada Fern kandidat sapuan naik
  14 → 51 dan presisi 37 tambahannya belum terukur (belum ada
  kunci jawaban) — kandidat tetap berstatus kandidat. Satu batas
  tetap meleset (185,02 dtk, dissolve sangat lembut; diterima).

### V2 bukti + kalibrasi komposisi

Bukti jalan pertama (2026-12-02, uji
  paket V2): ketiga klip uji tetap terukur penuh (pilot-A 6/6 shot,
  Tambora 5/5, Fern 76/76); label teknik salah total 5/18 frame
  pilot-A, 2/15 Tambora, 4/76 Fern pada cek mata grid — di bawah
  ambang gagal 30%, dengan dua utang kalibrasi tercatat (kelas
  `center` pada subjek besar terpusat; stabilitas label di sekitar
  ambang simetri). **Kalibrasi komposisi (2026-12-03): tingkat
  kesalahan label TIDAK berubah** — aturan wilayah baru
  (`center` bila `pusat_wilayah ≥ 0,28`) diuji pada 261 frame dan
  **ditolak oleh pengukurannya sendiri** (1 flip membetulkan di
  Tambora melawan 20 flip salah pada render udara Fern); empat
  keluarga fitur klasik lain juga gugur. Pemetaan label tetap;
  jalan berikutnya = aturan wilayah digerbang vonis protokol V4.

### V3 bukti jalan

Bukti jalan pertama (2026-12-02, uji paket
  V3): cakupan Places365 + Depth 100% di ketiga klip uji
  (Fern 76/76 shot — 228/228 frame kedalaman, 29 shot diagram
  bertanda `tidak_berlaku`; Tambora 5/5; pilot-A 6/6); pesawat
  Fern S001 tertangkap DINO (skor 0,84, kotak persis di
  pesawat kecil tengah frame); indikator datar kedalaman
  terbukti LEMAH pada grafis rinci Tambora (utang kalibrasi
  tercatat di referensi — pemisah terkuat yang teramati adalah
  std mentah). Angka lengkap: berkas uji paket V3 di folder
  riset analyzer.

### V4 bukti jalan

Bukti jalan pertama (2026-12-02, uji paket V4):
  11 frame uji (7 Fern + 4 Tambora) terisi penuh — 6 konfirmasi
  dan 5 koreksi label `v2`, 2 blok karakter diagram lengkap,
  aturan sintesis adegan menangkap batas segmen di dalam satu
  shot detektor Tambora yang lolos dari detektor adegan.

### Lapis K bukti (4 bullet)

- Bukti jalan pertama (2026-12-02, uji paket K-minimal): cakupan
  Fern pilot-hijack 76/76 shot + Tambora 5/5; sampel terarah Fern
  8/8 (rekonstruksi/grafik tidak satu pun jatuh ke CARI **pada
  sampel 8 shot itu** — sampel terarah kecil, dan aturannya ikut
  dibentuk dari bahan uji yang sama, jadi angka ini **bukan**
  laju ketepatan atas video penuh: pada jalan penuh Fern, 19 shot
  ber-rute CARI dan review penutup 2026-12-03 menilai beberapa
  rute CARI itu keliru) dan
  Tambora 5/5 dengan catatan protokol (tanpa protokol, dokumen
  arsip Tambora meleset ke BUAT karena positif palsu penanda
  diagram — batas yang tercatat di referensi); mode produksi
  Tambora-5 5/5; satu putaran kalibrasi aturan ANIMATE dari bahan
  uji yang sama. Angka lengkap: berkas uji paket K-minimal di
  folder riset analyzer.
- Bukti jalan K-penuh (2026-12-02, uji paket K-penuh): bidang
  terisi 100% pada shot berdata V3 (Fern 76/76, Tambora 5/5);
  spesifikasi Fern S01 memuat `airplane` sebagai objek wajib;
  cek kandidat berdata objek bekerja dua arah — kandidat yang
  kehilangan objek wajib GAGAL dengan objeknya disebut
  (`airplane`), kandidat lengkap (potongan klip rentang shot
  acuan) LOLOS 6/6 pemeriksaan; tanpa data objek kandidat cek
  tercatat dilewati. Angka lengkap: `uji-k-penuh.md` di folder
  riset analyzer.
- Bukti produksi **dalam-sampel** (recreate Tambora, 2026-12-02):
  rute Lapis K cocok dengan kelas sumber produksi asal pada
  **41/56 shot (73%)**; pembanding tebakan mayoritas "selalu
  BUAT" atas bahan yang sama adalah **66%** — dan kelas acuannya
  adalah pilihan produksi asal sendiri (produksi yang dikritik
  Owner), jadi angka ini mengukur kesepakatan dengan produksi
  lama, bukan kebenaran mutlak. Label **dalam-sampel**: bahan ini
  ikut membentuk aturan yang diukur, jadi angka ini pasangan
  pembanding bagi pengukuran Juliane-Fern di bawah, bukan klaim ketepatan. Pada produksi itu rute tidak mengubah satu
  pun keputusan sumber (15 rute yang berbeda ditimpa disposisi
  tertulis) dan gerbang cek tidak menolak satu pun kandidat yang
  akhirnya dipakai — inilah dasar lapis ini disebut **saran rute
  bergerbang manusia**, bukan gerbang produksi (review penutup
  2026-12-03, temuan T4–T5).
- **Uji buta → himpunan regresi** (Juliane-Fern, 2026-12-03, sesudah perbaikan T4 —
  label rute manusia dibekukan SEBELUM alat dijalankan, atas
  video yang saat itu tidak ikut membentuk aturan): ketepatan rute
  **51,8% keseluruhan (44/85)**, **62,0% dari yang diputuskan
  (44/71)** — **+14,2 poin** di atas tebakan mayoritas bahan itu
  (37,6%). **BELUM-PUTUS 14/85 (16,5%)** bekerja sebagaimana
  dirancang (aturan lama akan membuang 14 shot itu ke CARI dan
  hanya 2 yang benar). Tiga kelas **mati struktural** pada bahan
  ini: **ARSIP-STILL 0/17** (syarat durasi ≥20 dtk aturan arsip
  saat itu tidak pernah terpenuhi — shot terpanjang video ini 7,71 dtk),
  **GENERATE presisi 0/8** (5 lewat positif palsu penanda diagram
  pada foto bertekstur, 3 lewat kelas render pada foto gelap/
  desaturasi), **ANIMATE 0/4** (jendela durasi aturan saat itu 8–30 dtk
  melawan diagram 3,9–6,0 dtk). Presisi BUAT 88% dan nol
  kontaminasi silang BUAT↔CARI. **Caveat label: label uji buta
  dibuat oleh agen pembaca, bukan Owner** — angka ini mengukur
  kesepakatan alat dengan penilaian agen atas bahan asing, bukan
  dengan vonis Owner. Vonis yang berlaku tetap: **Lapis K =
  saran rute bergerbang manusia**. Empat dari lima sasaran
  kalibrasi dari uji ini (durasi arsip untuk tata bahasa shot
  pendek, penjaga A2-adegan terhadap penanda diagram pada
  tekstur fotografis, penjaga A3-render terhadap foto
  gelap/desaturasi, jendela durasi A2-animate) sudah dikerjakan
  pada putaran kalibrasi K 2026-12-03 — dan karena putaran itu
  menyetel aturan MEMBACA himpunan ini, **status himpunan
  Juliane-Fern kini HIMPUAN REGRESI, bukan bahan buta**. Jalan
  regresi kode hasil kalibrasi pada himpunan yang sama:
  **57,6% keseluruhan (49/85), 72,1% dari yang diputuskan
  (49/68)** — angka regresi dalam-himpunan-kalibrasi, BUKAN
  akurasi buta; per kelas: ARSIP-STILL 7/17 (dari 0/17),
  kesalahan foto→GENERATE 8 → 1, ANIMATE tetap 0/4 dengan bukti
  terukur bahwa pembeda sah kelasnya adalah niat naskah. Klaim
  buta berikutnya butuh bahan baru dengan label manusia
  dibekukan sebelum alat dijalankan. Aturan baru + sasaran yang
  masih terbuka (langit-langit tepi A4 terhadap pita subtitel
  bakar) tercatat di `references/visual-dalam.md`.
