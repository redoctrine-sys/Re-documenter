# QC G-AUTO & Paket Review — video-creator

Berlaku untuk Lane A dan Lane B. Prinsipnya satu: **QC dijalankan pada berkas final, dengan konteks proyek, dan hasilnya dilaporkan sebagai angka terukur — bukan sebagai target, bukan dari ingatan.**

## 1. Pemeriksaan G-AUTO

| Cek | Alat / cara | Lolos |
|---|---|---|
| Format | `qc_all --project project.json` + dibuktikan `ffprobe` | codec H.264 + AAC, resolusi & fps sesuai proyek (Lane A: 1920×1080, 30 fps; map-timeline: 1280×720, 30 fps (diputuskan Skipper 2026-12-08), dicatat di `production.json` — lihat SKILL.md A6), pix_fmt yuv420p |
| Durasi | ffprobe pada final | sama dengan rencana terukur (selisih < 1 frame dijelaskan) |
| Loudness | pengukuran loudnorm pada final | I dan TP **terukur** terhadap keputusan proyek yang tercatat (mis. −16 / −1,5); TP bergeser pasca-encode dilaporkan apa adanya dan dinilai terhadap kriteria QC proyek (pola K9: `--tp-max -1.0`), bukan disembunyikan |
| Hening digital | **`scripts/qc_hening.py`** (video-creator; `silencedetect` + `volumedetect` per rentang) atas berkas final + deklarasi `hening` dari `project.json` | tidak ada digital silence ≥ 0,3 dtk (kecuali pengecualian tertulis beralasan → WARN, bukan PASS diam-diam). Rentang `hening: [{at, dur}]` yang dideklarasikan di `project.json` = **pengecualian tertulis**: diterima sebagai hening terancang bila levelnya ≈ −60 dB (**bukan digital zero** — digital zero tetap FAIL) dan tiap rentang dilaporkan di review sheet; hening tak terdeklarasi tetap FAIL (perbaikan C4/A6, 2026-12-03). Deklarasi yang **tidak terwujud** di final (bed tetap berbunyi, level > −45 dB) juga FAIL — renderer kini menghormati deklarasi (`render.py` v5.1) dan skrip ini membuktikannya (perbaikan tahap 3 Sonnet B3, 2026-12-03) |
| Frame hitam | `blackdetect` dua tahap (kandidat → kecerahan per rentang) | tidak ada hitam murni tak terdeklarasi; gelap-berkonten yang disengaja dideklarasikan + diperiksa matanya |
| Subtitle = naskah | `sub_voice_check` lapis A (+ lapis L layout bila tersedia) | cakupan 100% unit naskah; 0 kartu > 42 karakter; penanda penutur terhitung; belahan frasa yang meragukan ditandai untuk G-HUMAN |
| Cakupan shot (Lane A) | `k9_tools coverage --tahap final` | semua shot punya aset; `narasi_menambah` terisi; tanpa-narasi beruntun ≤ 8 dtk; hook ≤ 15 dtk & premis ≤ 30 dtk pada rencana terukur; **laporan ritme (bukan gerbang)** di lembar review sebagai angka: sebaran durasi shot (p10/p50/p90, jumlah <1 dtk, jumlah ≥10 dtk) dan % durasi per nilai `gerak` (perbaikan C2/A1-A3, 2026-12-03) |
| Ledger | pemeriksa ledger proyek (`k9_tools ledger`) | 0 FAIL; sha256 entri = sha256 berkas; atribusi terekspor lengkap |
| Bitrate | `qc_all --bitrate` | rendah pada konten dominan stills = **WARN yang wajar**, bukan FAIL dan bukan alasan melonggarkan ambang |
| Cek mata | frame dari final pada titik-titik kunci | kartu label/teks terbaca; frame awal-akhir Ken Burns tidak memotong teks kunci/wajah; batas kelompok `chunk_segments` bersih; kartu dialog tampil dengan penanda yang benar |
| Pra-QC sumber (footage nyata & klip masukan) | `ffprobe` metadata warna + `signalstats` + cek peak audio sumber — metode dari eliftforlife/claude-video-editing-skills (MIT, DISERAP 2026-12-02) | **HDR terdeteksi eksplisit**: `color_transfer` HLG (`arib-std-b67`) atau PQ (`smpte2084`) = HDR — diperlakukan sebagai SDR akan tampak datar/kelabu; putuskan di langkah pertama: tone-map sekali ke SDR BT.709 atau catat sebagai penolakan sumber. **Range**: `color_range` full (`pc`) vs limited (`tv`) dicatat; konversi range dilakukan **sekali, eksplisit**, bukan dibiarkan filter menebak (hitam/putih hancur atau cuci). **Luma rata-rata terukur** (YAVG): ruang redup terbaca sebagai angka, bukan kesan — perbaiki cahaya/sumbernya, jangan ditimpa grade penggelap. **Peak audio sumber 0 dBFS** = mikrofon kliping; tidak bisa diperbaiki edit — dicatat sebagai cacat sumber |
| Hitung encode lossy | rantai berkas dari sumber → final (dari log) | jumlah encode lossy **dihitung dan dilaporkan**; intermediate dijaga near-lossless (x264 CRF ≤ 10, 10-bit bila ada grading); komposit grafik dalam **satu** lintasan final; dilarang round-trip bingkai lewat JPEG; grain animasi yang ditambahkan dihitung sebagai biaya bitrate (berubah jadi bercak sesudah encode platform) |
| QA baca-ulang transkrip final | transkripsikan **trek suara berkas final** (ASR word-level), baca dari atas ke bawah, bandingkan dengan teks kanon (naskah terkunci Lane A / teks VO Lane B / EDL Lane C) — metode dari eliftforlife (MIT, DISERAP 2026-12-02) | 0 selisih material: kata pertama terpotong, frasa terulang, suku kata nyasar, angka/nama berubah — semua yang lolos dengar tertangkap di sini. Selisih material = FAIL (diperbaiki di sumber segmennya), bukan dicatat sebagai catatan kaki. Cek ini memeriksa **audio aktual hasil render**, melengkapi `sub_voice_check` yang memeriksa kartu |
| `teks-bocor` (perbaikan C1/A2, 2026-12-03) | **`scripts/qc_teks_layar.py`** (video-creator): (1) grep deterministik atas **semua** sumber teks yang tampil ke penonton **sebelum render/rakit**: berkas spec SKEMA/PETA, teks kartu/label di `project.json`, berkas ASS/SRT, judul bab, draf deskripsi — terhadap daftar pola kode internal; (2) lapis OCR atas berkas **final** (RapidOCR video-analyzer) menangkap yang lolos dari sumber. Daftar kanon: larangan script-forge (SKILL §11 butir 14). Pola contoh: regex `\b(S\|D\|F\|KF\|SH\|C)-?\d{1,3}\b`, `\bK[1-9]\b`; khusus map-timeline juga `\bM[1-5]\b` (tambalan peta), `\bJ[1-6]\b` (jendela), `\bP[0-9]\b` (panel), `\bTier [A-D]\b`; frasa kerja `konflik terbuka`, `tabel konflik`, `perlakuan konflik`, `celah terbuka`, `celah riset`, `lembar fakta`, `rakitan`, `rekon`, `[T]`, `TODO` — kata umum "konflik"/"celah" sendirian TIDAK dipola karena sah dalam narasi | 0 hit. Hit apa pun = **FAIL**, diperbaiki di teks sumbernya (bukan ditambal di render). Pengecualian sah (mis. nama diri asli yang kebetulan cocok pola) harus di-whitelist tertulis di `production.json`. Hit lapis OCR adalah kandidat: frame tercatatnya wajib dikonfirmasi mata sebelum vonis final (putusan review OCR). Insiden: kartu "KONFLIK TERBUKA (K1)" dan "C-09" tercetak di layar |
| `tabrakan-zona` (perbaikan C1/A2, 2026-12-03) | **`scripts/qc_teks_layar.py`** dari kotak OCR final: IoU antara kotak teks isi dan kotak di pita subtitle pada sampel yang sama, **plus** IoU antara dua kotak sesama penghuni pita (pita hanya sah memuat satu elemen subtitle) (pelaksana ukur); peta zona §1a tetap menjadi pencegahan di hulu (data layout) | IoU = 0 untuk semua pasangan. IoU > 0 antara dua elemen teks pada waktu yang sama, bertahan ≥ 2 sampel berurutan = **FAIL**. Kalibrasi tahap 3 (2026-12-03): pasangan yang tumpang-tindih vertikalnya ≤ 15% dari tinggi kotak terkecil dianggap baris-baris satu elemen (subtitle dua baris terbaca OCR bertumpang 3–8% — 6 rentang positif-palsu pada final-rapi sebelum kalibrasi; kasus tabrakan tanam terukur 24% dan tetap FAIL). Batas jujur: buta terhadap tumpukan yang melebur jadi satu kotak OCR — 0 temuan bukan bukti bersih; cek mata pada titik subtitle+grafis tetap berlaku |
| `aset-ulang` (perbaikan C3/A5, 2026-12-03; satuan diperbaiki tahap 3 Sonnet P4, 2026-12-03) | **`scripts/qc_aset_ulang.py`** dari segmen `project.json`. **Satuan hitung = isi yang tampil, bukan berkas**: still dihitung per kelompok gambar-sama (sha256 sama atau dhash frame pertama Hamming <6); **klip dihitung per (sha256, rentang waktu sumber)** — rentang berbeda dari satu berkas video panjang yang sah adalah satuan berbeda dan TIDAK dihukum; rentang yang sama dipakai ulang yang dihitung. Pengecualian dibaca dari `production.json`; perangkat terdaftar dibaca dari `shot_plan.json` | tiap **satuan** ≤ 2 shot. Satuan ke-3+ tanpa pengecualian tertulis (`crop_detail` berbeda + klaim narasi berbeda) = **FAIL**; perangkat berulang terdaftar di shot_plan dikecualikan. Insiden: kartu karakter, foto gerbong, dan klip sama 3× (Peraliya); 6 klip stok + 1 foto 3× (Juliane-Fern) |
| `margin-aman` (perbaikan C1/A2, 2026-12-03) | **`scripts/qc_teks_layar.py`** dari kotak OCR final (pelaksana ukur) + data layout §1a dan cek mata pada frame saat teks pertama tampil utuh (pencegahan di hulu) | setiap boks teks (kartu, label peta, judul peta, teks panel) seluruhnya di dalam area aman judul (bawaan inset 5% dari tiap tepi area gambar; pada layout pita subtitle 7/8 + 1/8, area gambar = 7/8 atas) dan tidak ada glyph terpotong. Kotak OCR **menyentuh tepi frame** pada ≥ 2 sampel = bukti terpotong = **FAIL** — kalibrasi tahap 3 (2026-12-03): FAIL hanya untuk kotak berbentuk baris teks (tinggi ≤ 0,10); kotak tinggi penyentuh tepi (isi fotografis, mis. papan aksara di dalam foto arsip yang terpotong oleh komposisi foto itu sendiri) = WARN triase mata. Kotak di luar pita aman tanpa menyentuh tepi = WARN untuk triase mata (judul lebar-penuh by-design adalah derau dikenal). Insiden: judul peta "PUERTO INCA" ter-render "PUERTO IN" |
| `register-visual` [T] (perbaikan C7, 2026-12-03) | `signalstats` (YAVG, saturasi rata-rata) per aset fotografis (arsip, stok, ilustrasi) **sesudah** retone penyatu (`lane-a-dokumenter.md` §7a); hitung sebaran antar-aset | sebaran YAVG/saturasi melampaui ambang [T] (usulan awal: rentang YAVG > 40 atau saturasi > 0,15 pada skala 0–1; dikalibrasi dari produksi) = **WARN** dengan alasan tertulis (aset mana yang menyimpang); bukan FAIL. Insiden: slide gelap vs stok tropis terang tanpa grade penyatu (Juliane-Fern) |
| `rekonstruksi` [T] (rekonstruksi v1, 2026-12-03) | untuk setiap segmen shot Rute REKONSTRUKSI (`lane-a-dokumenter.md` §5a): (1) label layar `REKONSTRUKSI` tampil di area gambar ≥ 2 dtk (cek mata pada frame segmen); (2) entri ledger `buatan-sendiri` menunjuk berkas lapis/scene + sha256 cocok; (3) khusus THREEJS-3D: `panggung_3d.id` segmen = panggung terkunci di `production.json`, dan figur tanpa wajah (cek mata frame kunci); (4) khusus PARALLAX-2.5D: frame gerak maksimum diperiksa matanya — tidak ada robekan/ghosting tepi lapis; (5) klip rekonstruksi **ikut dihitung** dalam sebaran `register-visual` di atas | label hilang/tertutup atau sha tak cocok = **FAIL**; panggung menyimpang dari kunci seri, wajah pada figur, atau tepi lapis robek pada frame gerak maksimum = **FAIL** (render ulang, bukan diterima); loop QC still sebelum encode tidak tercatat di log = **WARN** beralasan. Belum ada insiden produksi — cek ini lahir dari temuan A1 (Juliane-Fern nol rekonstruksi), bukan dari kegagalan render |

Aturan membaca hasil:

- **QC tanpa `--project` tidak sah** untuk video 16:9 (asumsi bawaan pemeriksa adalah potret — vonis formatnya salah, terbukti di produksi Juliane-Fern). Selalu sertakan konteks proyek.
- WARN diterima hanya dengan alasan tertulis di `production.json`; FAIL tidak pernah "diterima" — ia diperbaiki atau produksinya berhenti dan dilaporkan.
- Angka yang dilaporkan ke user adalah angka **terukur dari final** (contoh format jujur: "I = −16,10 LUFS, TP = −1,10 dBTP terhadap keputusan −16/−1,5").
- **True peak diukur pada final, bukan diasumsikan dari limiter.** Limiter berbasis sample-peak saja masih bisa overshoot sesudah encode AAC; bila TP melampaui kriteria, perbaikannya adalah limiting dengan oversampling pada master, lalu ukur ulang — bukan menurunkan angka laporan.

## 1a. QC layout aset — SEBELUM rakit (saduran metode OpenVideo, 2026-12-02)

Aset visual tidak lolos hanya karena berhasil dirender/ditemukan. Sebelum komposisi master, setiap aset b-roll/still yang akan tampil diperiksa lewat **contact sheet / frame tinjau dengan overlay zona**: pita caption (band bawah), zona elemen lain yang berbagi layar (PiP, label, lencana), dan margin aman tepi. Tetapkan **peta zona** lebih dulu: setiap elemen layar punya wilayahnya, dan dua elemen tidak boleh berbagi wilayah yang sama pada waktu yang sama — tabrakan zona adalah cacat layout nomor satu dan dicegah di sini, bukan ditemukan di final. Peta zona **wajib memuat zona margin aman judul** (inset 5% area gambar); teks yang terpotong di tepi berarti vonis **gagal** untuk aset itu (perbaikan C1/A2, 2026-12-03; cek `margin-aman` di §1).

Setiap aset dinilai satu dari: **lolos · edit-crop · edit-layout · render-ulang · ganti**. Gagal bila: teks/wajah penting masuk pita caption atau tertutup elemen lain; konten kunci terlalu rapat ke tepi; spasi/komposisi jelas salah; atau **fungsi shot-nya tidak terbaca** (lihat taksonomi fungsi di Lane A reference §4).

Perbaiki dengan **urutan termurah**: (1) crop/reframe (scale-to-fill, geser titik crop, zoom awal-akhir) → (2) edit layout/still-nya → (3) render/generate ulang dengan prompt/spesifikasi terkoreksi → (4) ganti shot. "Hampir benar" dengan spasi yang jelas salah tidak diterima — kesalahan spasi adalah kesalahan rasa, dan rasa adalah isi video dokumenter.

Hasil penilaian per aset dicatat di log/`production.json` (id aset → vonis → perbaikan), supaya G-AUTO di §1 memeriksa final yang asetnya sudah lolos tahap ini.

## 2. Verifikasi berkas (sebelum paket diserahkan)

Dilakukan oleh yang menyerahkan, pada berkas di disk — bukan mempercayai ringkasan pelaksana:

1. `ffprobe` final: resolusi, fps, durasi, codec.
2. `sha256sum` final dicatat; cocokkan dengan yang tertulis di log/`production.json` (contoh terverifikasi: Juliane v2 `243dac6b…`, 372,899 dtk; Juliane-Fern `4498e3a3…`, 429,733 dtk).
3. QC §1 dijalankan (atau dijalankan ulang) pada berkas yang sama dengan sha256 itu.
4. Buka beberapa frame QC dengan mata sendiri (awal, tengah, akhir, titik dialog, titik SFX).

## 3. Paket review (keluaran A8 / akhir Lane B)

Folder produksi menyerahkan, dalam satu keadaan konsisten:

- `final.mp4` (terverifikasi §2)
- `<slug>.srt` + `<slug>.vtt` (dan master tanpa subtitle bila ada lintasan burn-in)
- `chapters.txt` (dari rencana terukur)
- `deskripsi-draf.md` (ringkasan + chapter + atribusi ledger + pengungkapan AI bila berlaku)
- `review-sheet.md` (§4)
- `production.json` + `production-log.md` (§5)
- `aset_ledger.json`

Status yang dinyatakan pada paket: **SIAP TINJAU (berhenti di G-HUMAN)**. Tidak ada berkas yang diunggah oleh skill ini.

## 4. Review sheet — format

Mengikuti urutan G-HUMAN clipper (persetujuan tidak sah selama pertanyaan terbuka belum diajukan):

```
# Review: <judul>
Final: <berkas> · <durasi> · sha256 <…>
Keputusan proyek: loudness <…> · suara <…> · bahasa <…>

## 0. Status G-SOUND (butir pertama)
<LOLOS (paket pencipta-bgm-sfx SELESAI / keputusan user "tanpa musik") atau
PLACEHOLDER — bed musik/SFX belum ada; PLACEHOLDER menahan status final di G-HUMAN>
<daftar hening terdeklarasi: at, dur, level terukur> (perbaikan C4/A6, 2026-12-03)

## 1. Hasil QC G-AUTO
<angka terukur per cek §1, termasuk WARN + alasannya>

## 2. Deviasi dari rencana
<fallback suara, aset di bawah lantai, WARN yang diterima, selisih durasi —
masing-masing bernomor dan menunjuk catatan log>

## 2a. Pertanyaan dengar / lihat untuk user [T]
<butir yang hanya telinga/mata user bisa putuskan, dengan detiknya:
level SFX, bacaan frasa kartu hasil belah otomatis, nilai suara fallback, …>

## 3. Butir keputusan yang masih terbuka
<bed musik final, pengecualian lisensi tertulis, thumbnail, …>

## 4. Persetujuan
[ ] Setuju — lanjut G-FINAL / unggah manual
[ ] Revisi — catat arahnya (pola revisi: maks 2 penolakan, lalu berhenti + laporan)
```

## 5. Production log — format & disiplin

Satu `production-log.md` per produksi, ditulis **berurutan selama produksi berjalan** (bukan direkonstruksi di akhir):

- Kepala: produksi, tanggal, jalur + versi skill yang dipakai, naskah + sha256-nya, folder, keputusan proyek.
- **Log generate/render bernomor:** setiap pemanggilan alat yang menghasilkan berkas — perintah/alat, masukan, keluaran, angka terukur (pace, durasi, ukuran), **termasuk kegagalan dan pengulangannya** (TTS gagal karena flag, render gagal argumen, QC putaran 1 vs 2 — semuanya masuk).
- **Bagian deviasi:** setiap penyimpangan dari rencana/keputusan, bernomor, dengan alasan dan siapa yang memutuskan; deviasi yang sama dirujuk dari `production.json` dan review sheet.
- **Status gerbang:** gerbang terakhir yang lolos + yang menunggu, dinyatakan apa adanya (termasuk status validasi jalur yang jujur — pola log Juliane v2 menutup dengan kejujuran status [T]-nya; tiru itu).
- sha256 final + ledger dicatat di log.

Log adalah bukti utama audit produksi. Klaim apa pun tentang produksi yang tidak bisa ditunjuk di log + berkas terverifikasi dianggap belum terjadi.
