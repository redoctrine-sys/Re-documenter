# Lane A — Resep operasional dokumenter/edutainment 16:9

Detail pelaksanaan Lane A di `video-creator`. Sumber resep: saduran `references/K9-edutainment.md` di `clipper-ultimate` (disebut "dokumen K9" di bawah) + log dua produksi nyata Juliane. Bila dokumen K9 dan berkas ini berbeda, dokumen K9 adalah rujukan mesinnya — berkas ini adalah generalisasinya; konflik dicatat dan dilaporkan, tidak dipilih diam-diam.

Tanda: **[D]** terbukti di produksi nyata kami · **[T]** butuh tes · **[A]** asumsi/pedoman luar.

## 1. Folder produksi

Satu folder per produksi (di luar folder skill), isinya mengikuti pola K9:

```
naskah-<slug>.md            (salinan naskah TERKUNCI; sha256 dicatat di log)
conv/                       naskah.txt · naskah_index.json · script_cards.json ·
                            shot_plan.json · konversi_laporan.json · cards.json
vo/                         <unit>.wav per unit suara + vo_ukur.json + tts_texts.txt
aset/                       paket footage-finder + grafis buatan sendiri + bed/sfx
aset_ledger.json            ledger gabungan (entri footage-finder + entri produksi)
project.json · production.json
qc_frames/                  frame cek mata dari berkas final
final.mp4 · <slug>.srt · <slug>.vtt · chapters.txt
deskripsi-draf.md · review-sheet.md · production-log.md
```

Render panjang dijalankan **terlepas dari sesi** (pola clipper: `setsid nohup … &` di Linux) dan **diserialkan** — satu render berat pada satu waktu; TMPDIR diarahkan ke disk kerja, bukan tmpfs kecil. Teks `reason`/keputusan di `project.json` **tidak diubah sesudah render** (mengubahnya membuat berkas ≠ yang dirender).

## 2. Konversi naskah → rencana (A1 + A4)

Alat: `naskah_to_clipper.py` (clipper). Urutan yang benar, jangan dibalik:

1. **Konversi estimasi** (tanpa `--vo-dir`): menghasilkan unit suara, kerangka `shot_plan.json` dari kolom **Niat visual**, chapter dari peta beat. Peringatan konverter (bagian "Naskah bersih untuk TTS" ≠ kolom Narasi; kolom Kata ≠ hitungan) dicatat — **tabel naskah adalah kanon**.
2. VO dibuat (§3).
3. **Konversi ulang dengan `--vo-dir vo`**: durasi **terukur**; offset kartu, batas shot, dan chapter dihitung ulang dari VO nyata. Semua keluaran tahap 1 yang menyangkut waktu **dibuang**.

Aturan penguraian niat visual (dari dokumen K9 §7): `;` memisahkan shot; frasa "bila tidak, …" adalah **fallback** shot sebelumnya, bukan shot baru; kata gerak ("zoom pelan", "pan", "tanpa wajah") adalah catatan gerak, bukan shot. **Pelajaran produksi [D]:** adaptor dapat menghasilkan fragmen semu dari catatan gerak (kasus Juliane v2: potongan "gerak: zoom masuk perlahan." sempat terbaca sebagai shot) — produser **membaca ulang shot_plan baris per baris** dan menggabungkan fragmen ke shot induknya sebelum gerbang berikutnya; unit > 8 dtk yang memang panjang tetap dipecah menjadi shot-shot **bervisual berbeda**.

## 3. VO (A3)

**Pemilik prosedur VO: skill `produksi-vo`** (perbaikan C5/A7, 2026-12-03). Kunci pace, leksikon pelafalan per seri, `vo-manifest.json` sebagai satu-satunya penggaris waktu, dan gerbang G-VO hidup di sana. A3 menjalankan skill itu; butir di bawah tetap berlaku sebagai catatan alat dan kasus [D] Lane A.

- Satu berkas per unit: `vo/<unit>.wav`, dibuat `tts_batch.py` (clipper). Perintah TTS dapat diatur (CLI → env `CLIPPER_TTS_CMD(_JSON)` → `project.json` `vo.tts_cmd` → bawaan Helio bila binernya ada).
- **Suara kanonik narasi: Helio** (`avocado_v2:MAI_03`, bahasa id) — keputusan user di clipper (lock #45). **Suara lain = override tercatat:** alasan + tanggal di `production.json`, pace **diukur ulang** untuk suara itu (angka Helio tidak diimpor), status [T] sampai G-HUMAN.
- **Pace:** diukur dari `vo_ukur.json`; sah sebagai angka kerja bila ≥ 20 unit [D: Juliane v2 2,543 kata/dtk dari 56 unit; Juliane-Fern 2,03 dari 66 unit]. Angka pace adalah sifat naskah+suara — durasi final mengikuti pace terukur, dan selisihnya terhadap taksiran naskah **dicatat sebagai deviasi**, bukan diperbaiki dengan mengubah teks. **Sejak C5:** pace tidak lagi dibiarkan jatuh di mana saja. Target pace dikunci di `produksi-vo` §3 (kalibrasi `speed` pada 20 unit pertama sampai ±5% target), dan yang dicatat sebagai deviasi hanya sisa yang tak tercapai tanpa artefak. Teks tetap tidak diubah (perbaikan C5/A7, 2026-12-03).
- **Pelafalan:** daftar pelafalan dari naskah (nama, tempat, tanggal, angka) diterapkan ke **teks yang dikirim ke TTS** (`vo/tts_texts.txt`: ejaan fonetik, angka/tanggal dieja penuh). Naskah kanon tidak berubah; kartu/SRT memakai ejaan kanon.
- **Jebakan teknis [D]:** WAV keluaran Helio membawa header ID3v2 yang ditolak ffprobe ("invalid start code ID3 in RIFF header") — wrapper produksi men-strip header itu (ukuran synchsafe) sebelum berkas dipakai. Periksa keluaran TTS dengan ffprobe **sebelum** konversi terukur; kegagalan strip = kegagalan senyap di hilir.
- **Suara dialog:** mengikuti lembar casting proyek. Satu tokoh = satu suara/tool yang konsisten. **Fallback tercatat [D]:** pada Juliane-Fern, tool casting yang direncanakan (Fish Audio, Cartesia) tidak punya akses API/konektor di lingkungan produksi → dialog dialihkan ke keluarga suara narator yang berbeda (Maria: varian berbeda; Ayah: varian + speed/pitch disesuaikan). Yang membuat ini sah: (a) dicoba dulu jalurnya dan kegagalannya dibuktikan, (b) dicatat sebagai deviasi bernomor di log + `production.json`, (c) diajukan ke user sebagai butir nilai di G-HUMAN. Fallback tanpa tiga hal itu = pelanggaran.
- Take TTS bersifat nondeterministik: ukur tiap take, pilih yang masuk anggaran; jangan mengasumsikan take pertama.

## 4. Rencana shot terisi (A2)

Per shot di `shot_plan.json`, produser mengisi:

| Kolom | Aturan |
|---|---|
| `aset` | id entri di `aset_ledger.json` — berkasnya datang dari paket footage-finder (atau grafis buatan sendiri §5) |
| `narasi_menambah` | **Wajib ≥ 3 kata** dan bukan pengulangan niat visual: informasi yang ditambah narasi atas gambar (angka, sebab, atribusi, konteks, keraguan). Cek mekanis `k9_tools coverage`; penilaian sungguhan di G-HUMAN |
| `gerak` | **Diwarisi dari shot_plan (story-and-shots), bukan diputuskan di A2:** `diam` (wajib `alasan_diam`) · `kamera` · `isi` · `bangun` · `parallax`. `peran_ritme` ∈ `biasa`/`hold`/`montase` juga diwarisi. Ken Burns (pola bergantian: zoom masuk · pan kiri→kanan · zoom keluar · pan kanan→kiri) adalah **implementasi `kamera`**, bukan bawaan semua shot. `isi` = footage bergerak dari footage-finder. `bangun` = klip yang dirender menurut standar PETA-GERAK/SKEMA-GERAK story-and-shots. `parallax` [T]: pisahkan lapisan dengan Depth Anything V2 Small (Apache-2.0, sudah dipakai video-analyzer V3); latar depan dan latar belakang digeser berbeda selama 3–4 dtk; status [T], belum teruji di produksi. (perbaikan C2/A1-A3, 2026-12-03) |
| `label_layar` | wajib bila aset AI realistis (mis. `REKONSTRUKSI AI` / `ILUSTRASI AI`, terbaca ≥ 2 dtk) |
| (ILUSTRASI) | Aset ILUSTRASI/AI mengikuti "Standar eksekusi ILUSTRASI" di story-and-shots `references/mode-dokumenter.md`; render `parallax`/I2V-nya juga tunduk pada standar itu, tanpa mengubah aturan `label_layar` di atas (perbaikan C6/A1, 2026-12-03) |
| `src_in` | untuk shot klip video: titik masuk di berkas sumber |

Batas bentuk (dokumen K9 §5, heuristik kami): **durasi shot ≤8 dtk kecuali shot berperan `hold` di shot_plan** (≤120 dtk, wajib `gerak` ≠ `diam` atau narasi menambah tiap ≤8 dtk; video ≥5 menit tanpa satu pun `hold` = WARN `tanpa-hold`); shot <1 dtk diizinkan hanya dalam run `montase` (≥5 shot) yang direncanakan di shot_plan (target bimodal: story-and-shots mode-dokumenter §3a, [T]) (perbaikan C2/A1-A3, 2026-12-03); **visual tanpa narasi beruntun maks 8 dtk**; deret satu jenis shot > 5 beruntun = WARN; satu aset (sha sama atau dhash Hamming <6) > 2× pemakaian = **FAIL `aset-ulang`** kecuali pengecualian tertulis di `production.json`: shot ke-3+ memakai crop/detail jelas berbeda (`crop_detail`) DAN klaim narasi berbeda; perangkat berulang yang terdaftar di shot_plan dikecualikan (perbaikan C3/A5, 2026-12-03). Deret satu jenis shot > 5 tetap WARN yang diterima hanya dengan alasan tertulis di `production.json`. (Dulu: aset > 2× = WARN beralasan, dengan kasus "jangkar visual" diagram jatuh dan foto pesawat Juliane-Fern 3×; kasus itu kini hanya sah lewat pengecualian tertulis tadi — 3× dengan gambar utuh yang sama adalah temuan reviewer A5.)

Hook & premis (waktu saja, isi milik script-forge): produser menetapkan `hook_akhir_id` + `premis_akhir_id`; cek `coverage`: **hook selesai ≤ 15 dtk, premis ≤ 30 dtk** pada rencana **terukur**. Gagal = naskah kembali ke script-forge, bukan timing digeser. Penetapan ID penutup yang tidak jujur (menunjuk unit awal padahal taruhan baru tuntas belakangan) harus disertai catatan transparan di shot_plan — kasus Juliane-Fern dicatat persis begitu.

### Fungsi shot & routing sumber visual (saduran metode OpenVideo, 2026-12-02)

Setiap shot di `shot_plan.json` diberi **satu label fungsi** — pekerjaan editorialnya terhadap kalimat yang sedang diucapkan:

| Fungsi | Pekerjaan shot |
|---|---|
| `bukti` | "Ini nyata" — membuktikan kalimat (dokumen, foto sumber, tangkapan layar, angka) |
| `mekanisme` | "Begini cara kerjanya" — menunjukkan proses/sebab-akibat |
| `akibat` | "Ini mengapa penting" — menunjukkan konsekuensi/dampak |
| `aksi` | "Ini yang dilakukan" — menunjukkan tindakan/langkah |
| `transisi` | "Kita pindah gagasan" — jembatan antar-beat |

Shot yang tidak bisa diberi satu fungsi = pengisi; **potong atau ganti**, jangan dipertahankan karena "gambarnya bagus". Dua shot berurutan berlabel sama dari sumber yang sama hanya sah bila shot kedua membuktikan detail yang berbeda.

**Routing: footage nyata lebih dulu daripada generate, per fungsi beat.** Urutan memilih sumber visual untuk satu beat: (1) aset nyata dari paket footage-finder (arsip/stok/dokumen asli) → (2) grafis/diagram buatan sendiri yang menjelaskan beat → (3) generate AI sebagai **jalan terakhir**, dengan seluruh pagar AI K9 (label layar + pengungkapan + keputusan `ai.realistis` manusia). Khusus fungsi `bukti`: **tidak pernah** diganti render/generate — bukti yang digambar bukan bukti; bila aset nyatanya tidak ada, beat-nya kembali ke footage-finder/script-forge, bukan diisi gambar buatan. Setiap aset dalam satu video memegang **satu tugas editorial unik**: aset yang sama tampil lagi harus menjawab pertanyaan yang berbeda dari penampilan sebelumnya (selaras aturan pakai-ulang §5).

**Beat lebih panjang daripada klipnya:** dilarang me-loop klip di dalam beat (snap loop lebih mengganggu daripada hampir semua alternatif). Pilih: (a) bagi beat menjadi dua visual pendamping, (b) tahan frame akhir klip ≤ ±2 dtk (`tpad` clone) untuk luapan kecil, atau (c) potong silang ke still Ken Burns. Dan perubahan visual jatuh pada **jeda kalimat** narasi, bukan di tengah frasa — setiap beat terbaca sebagai satu pasangan "gambar + pikiran".

## 5. Aset produksi sendiri & ledger

Yang boleh dibuat produksi sendiri (bukan wilayah footage-finder): **grafis/kartu/diagram/peta buatan sendiri** dan komposit sederhana dari aset berlisensi — semuanya masuk ledger sebagai `buatan-sendiri` dengan berkas pembuatnya (skrip grafis) disimpan di folder produksi. Pelajaran string [D]: nilai `lisensi` harus **persis** string daftar putih (`buatan-sendiri`, bukan "Buatan sendiri (PIL)") — ketidakpersisan ejaan menggagalkan G-LISENSI Juliane-Fern pada putaran pertama.

Ledger gabungan diperiksa alat proyek (`k9_tools ledger` untuk konsumen K9): 0 FAIL, sha256 cocok dengan berkas, atribusi diekspor ke berkas atribusi untuk deskripsi. Aturan daftar putih/hitam, blok `ai.*`, dan pengungkapan: dokumen K9 §4/§6/§8 berlaku utuh dan **tidak diterbitkan ulang di sini**. Keputusan `ai.realistis` selalu manusia; ragu = anggap realistis.

**Pakai-ulang antar-produksi [D]:** aset dari produksi sebelumnya boleh dipakai ulang **byte-identik** (sha256 sama → entri ledger disalin, bukan dibuat ulang) — pola Juliane-Fern memakai ulang 27 berkas v2. Pakai-ulang tetap dicatat di log produksi baru, dan variasi antar-video dijaga (ledger produksi lalu dibandingkan; > 25% aset sama = WARN, dokumen K9 §5.4).

## 5a. Rute produksi REKONSTRUKSI [T] (rekonstruksi v1, 2026-12-03)

Rute produksi untuk shot **Rute REKONSTRUKSI** (direncanakan di story-and-shots mode-dokumenter, diisi rutenya di footage-finder §3.5): kejadian/mekanisme/ruang yang dibangun ulang karena rekaman aslinya tidak ada atau tidak terjangkau. Lahir dari temuan A1 kritik gabungan tiga kacamata — Juliane-Fern nol rekonstruksi, klimaksnya jatuh ke still diam dan stok generik. Seluruh bagian ini **[T]**: kemampuan v1 terbukti pada klip uji pendek (`workspace/uji-rekonstruksi/`), belum pada produksi yang lolos G-HUMAN.

Dua mesin, dipilih di rencana (bukan di sini — produksi mengeksekusi pilihan planner):

### PARALLAX-2.5D — bahan datar yang diberi kedalaman

Untuk foto/ilustrasi/dokumen bergambar (kelas still-nya tetap; `gerak=parallax`).

1. **Pemisahan lapis.** Dua jalur: (a) **pita kedalaman** — Depth Anything V2 Small (Apache-2.0; model sudah ter-cache lokal, alat yang sama dengan video-analyzer V3) menghasilkan peta kedalaman still dasar, yang dipotong menjadi **3–5 pita lapis** (jauh → dekat); lubang di belakang lapis depan diisi dari versi blur still yang sama (bukan dari gambar lain); (b) **mask manual** untuk ilustrasi grafis berlapis jelas (langit/objek/tanah digambar terpisah sejak awal — selaras aturan lapis objek bergerak: objek yang bergerak dan tampil sejak awal frame adalah lapisnya sendiri sejak awal). Berkas lapis disimpan per shot di `aset/rekonstruksi/<SH>/lapis-*.png` dan masuk ledger `buatan-sendiri` dengan menunjuk id aset still dasarnya.
2. **Anggaran kedalaman [T].** Selisih geser total antara lapis terdekat dan terjauh pada frame gerak maksimum ≤ **6% lebar frame**; geser tiap lapis sebanding dengan kedalaman pitanya; push-in total ≤ **1,15×** (still dasarnya wajib sudah memenuhi syarat ruang gerak 1,15× dari footage-finder §3.5). Angka ini titik awal kalibrasi, bukan hukum — penyimpangan dicatat di log dengan alasannya.
3. **Gerak kamera yang sah:** push-in, pan, dan drift pelan — **sudut pandang tidak berubah**. Dilarang mensimulasikan orbit, dolly menyamping yang "melihat" sisi objek, atau gerak apa pun yang menyiratkan geometri yang tidak ada di gambar datar; kebutuhan itu = threejs (larangan keras di mode-dokumenter dan footage-finder §3.5).
4. **Partikel.** Hujan/salju/debu/abu adalah **lapis overlay prosedural sendiri** di depan lapis terdekat: digambar per frame dari seed deterministik (fungsi nomor frame, bukan acak jam), arah konsisten dengan angin adegan, dan anggarannya tidak menutupi subjek kunci/label — partikel adalah cuaca, bukan subjek. Kedip cahaya sesaat (petir) boleh sebagai perubahan terang global ≤ 2 frame, bukan elemen baru.
5. **Bentuk keluaran.** Klip 3–6 dtk khas (mengikuti anggaran durasi shot rencana); **berakhir pada frame diam yang terbaca** ditahan ≥ 0,5 dtk [T]; tepi pada frame gerak maksimum wajib lolos loop QC still (butir QC di bawah) — robekan/ghosting tepi = render ulang dengan anggaran kedalaman diturunkan, bukan diterima.

### THREEJS-3D — adegan ruang yang dibangun

Untuk klimaks kejadian dan mekanisme di dalam ruang (kelas ANIMASI, `rute: buat`, `gerak=isi`). Kerajinan adegannya milik skill `threejs-scenes` (§6–§7 di sana); yang diatur di sini adalah kontrak produksinya:

1. **Panggung terkunci per seri.** Satu definisi panggung — palet, fog, lantai/grid, rig cahaya, register figur — dinyatakan **sekali per seri/produksi** di `production.json` (`panggung_3d: {id, rujukan berkas definisi}`) sebelum adegan pertama dibangun, dan semua shot threejs produksi itu memakainya (pasangan 3D dari template panggung arsip §7a). Adegan per shot adalah berkas scene yang merujuk definisi panggung itu; gaya tidak dinegosiasikan ulang per shot.
2. **Figur: monokrom tanpa wajah.** Figur manusia adalah manekin/clay monokrom tanpa wajah atau siluet (register acuan Fern), digerakkan sederhana (berpindah, menunjuk, terjatuh sebagai satu benda kaku). Wajah realistis — apalagi wajah tokoh nyata — dilarang (selaras Standar ILUSTRASI butir 5 di story-and-shots).
3. **Koreografi kamera bernama.** Setiap gerak kamera dinyatakan di spec scene shot itu dengan nama bakunya: `dolly-in/out`, `orbit-terbatas` (≤ ±30° dari sumbu yang dinyatakan [T]), `tracking`/`fly-along` (mengikuti objek), `crane` (naik/turun busur). Kamera tidak pernah menembus objek/panggung — lintasan diperiksa pada frame kunci. Gerak tanpa nama di spec = tidak dirender.
4. **Fog & atmosfer adalah bagian panggung**, bukan improvisasi shot: kabut eksponensial/lapis kabut + genangan cahaya dari rig terkunci; awan/partikel besar dibangun dari gugus primitif ber-shading datar mengikuti palet panggung.
5. **Render deterministik.** Keadaan adegan adalah **fungsi murni nomor frame** (fixed-step; tanpa loop animasi jam dinding, tanpa fisika tak ber-seed): scene yang sama + nomor frame yang sama = gambar yang sama, dan render ulang menghasilkan klip identik. Jalur render di lingkungan ini: Chromium headless + tangkapan CDP per frame dari halaman scene (three.js UMD) → rangkaian PNG → ffmpeg. Keluaran: **MP4 1920×1080, 30 fps, konten dikomposisikan di area gambar 1920×945** pada tata letak pita subtitle (SKILL.md §4) — adegan dirender pada bidang area gambar, pita terbawah tetap bidang tinta polos.
6. **Semua geometri prosedural/primitif di v1.** Berkas model/tekstur eksternal hanya masuk lewat ledger seperti aset lain (sumber + lisensi + sha256); tanpa baris ledger = tidak dipakai (hukum skill §2.4 berlaku utuh).

### Kejujuran, ledger, QC (kedua mesin)

- **Label `REKONSTRUKSI` wajib** di area gambar, terbaca ≥ 2 dtk (perluasan aturan `label_layar` §4 untuk aset AI realistis — rekonstruksi diperlakukan realistis sampai terbukti sebaliknya). Rekonstruksi **tidak pernah** di-grade, diberi label, atau dipotong agar lolos sebagai footage arsip; fungsi shot `bukti` tidak pernah diisi rekonstruksi (routing §4 berlaku).
- **Ledger:** satu entri `buatan-sendiri` per shot rekonstruksi — berkas pembuatnya (berkas lapis + skrip parallax, atau berkas scene + definisi panggung) disimpan di folder produksi dan dirujuk entri itu, sejajar perlakuan grafis buatan sendiri §5.
- **Loop QC still sebelum encode** (kedua mesin): render still pada frame awal, frame gerak maksimum, dan frame akhir; periksa dengan mata: register konsisten dengan panggung/§7a, tidak ada elemen mustahil (anatomi, teks semu, geografi salah arah — daftar periksa Standar ILUSTRASI butir 10), label terbaca dan di dalam margin aman. Lolos still dulu, baru encode.
- **Baris QC G-AUTO:** cek `rekonstruksi` di `qc-dan-paket-review.md` §1 (label terpasang, panggung cocok, register terukur, tepi parallax bersih).

## 6. Audio: bed, SFX, loudness (A6)

- **Paket suara** datang dari `pencipta-bgm-sfx`: dokumen keputusan + berkas + blok `musik`/`sfx`. Skill ini menempatkan: bed diputar di bawah **seluruh** video (mencegah hening digital pada jeda naskah), ducking sidechain terhadap VO, SFX pada waktu cue tercatat (item SFX dapat ditambahkan manual ke `project.json`: `role: sfx`, `at`, `gain_db` — pola [D] Juliane: petir di awal unit badai, −6 dB).
- **Bed jalur dokumenter (perbaikan C4/A6, 2026-12-03):** bed = trek musik dari paket `pencipta-bgm-sfx` (gerbang lisensi + uji dengar user), bukan dipilih di sini. **Room tone sintetis tier 1 (resep doktrin musik clipper: brown noise → lowpass → volume rendah) tidak lagi default dan tidak lagi lolos sebagai bed**: ia hanya sah sebagai **lantai teknis di bawah musik** (mengisi celah teknis, bukan menjadi suasananya). G-SOUND = `LOLOS` hanya bila paket pencipta-bgm-sfx berstatus SELESAI atau ada keputusan user tertulis "tanpa musik" (dicatat di `production.json`). Selain itu status G-SOUND = **`PLACEHOLDER`**: butir pertama di review sheet (`qc-dan-paket-review.md` §4) dan menahan status final di G-HUMAN — video boleh dirakit sebagai draf, tidak boleh dinyatakan final.
- **Hening terancang (perbaikan C4/A6, 2026-12-03):** `project.json` boleh memuat `hening: [{at, dur}]` — bed diturunkan ke ≈ −60 dB (bukan digital zero) pada rentang itu; `at`/`dur` dihitung dari VO terukur dan jangkar ID baris dari paket suara (bukan detik dari naskah). QC menerima rentang ini sebagai pengecualian deklaratif. Target [T]: ≥ 1 hening 1–2 dtk pada engsel babak per video ≥ 5 menit (angka dikalibrasi dari ukuran audio-analyzer atas referensi). **Pelaksana (perbaikan tahap 3 Sonnet B3, 2026-12-03):** `k9_tools project` meneruskan `hening` (dari `--hening` / `plan["hening"]`) ke `project.json`; `render.py` v5.1 menurunkannya pada master audio **sesudah loudnorm** (volume eval per frame, faktor 0,001 — penempatan di mix terbukti ditelan loudnorm dinamis); pemeriksa G-AUTO-nya `scripts/qc_hening.py` (video-creator) — deklarasi yang tidak terwujud di final kini FAIL terukur, bukan lolos senyap.
- **Loudness:** angka proyek dari G-SCRIPT-IN ditulis ke `project.json` (`loudness`) dan diteruskan ke render (`k9_tools project --lufs … --tp …`) + QC (`qc_all --target-lufs … --tp-max …`). Dua produksi Juliane memakai **−16 LUFS / TP −1,5** (keputusan proyek, alasan di dokumen K9 §9). Catatan terukur [D]: TP akhir dapat bergeser sesudah encode AAC (−1,37 dan −1,10 pada dua produksi terhadap target −1,5) — laporkan angka **terukur**, nilai terhadap kriteria QC proyek, jangan menulis target sebagai hasil.
- Tanpa hening digital: `qc_all` menggagalkan ≥ 0,3 dtk digital silence; jeda naskah `[HENING]` ditutup bed, bukan kekosongan — **kecuali** rentang `hening` yang dideklarasikan di `project.json` (turun ke ≈ −60 dB, tetap bukan digital zero; deklarasi = pengecualian tertulis) (perbaikan C4/A6, 2026-12-03).

## 7. Subtitle & teks layar (A5)

- **Bawaan jalur dokumenter: berkas SRT + VTT** (bukan burned-in) — dapat diaktifkan/diterjemahkan penonton dan tidak menutup visual. Alur: `vo_track` dari offset script_cards → `pause_anchor --mode span-prop` → kartu → `k9_tools srt --max-chars 42` (dijalankan terpisah untuk SRT dan VTT).
- Aturan kartu (hukum skill §2.2): ≤ 42 karakter/baris; teks = naskah kanon; dialog: penanda penutur (`MARIA: `, `AYAH: `) ditempel ke kartu pertama grup dialog dan **terhitung** dalam batas; belahan otomatis alat diperiksa batas frasanya (kasus [D]: kartu 8 kata lolos alat tetapi ditandai untuk dibaca user di G-HUMAN — alat meloloskan bukan berarti frasa benar).
- **Burned-in = lintasan terpisah sesudah master** bila produksi memintanya (kasus Juliane-Fern [D]): master dirender tanpa subtitle, lalu lintasan ASS (SRT → ASS, font terbaca di 1080p, bawah-tengah) dibakar dengan audio copy. Master tanpa subtitle **disimpan** — ia adalah berkas yang QC-nya dilaporkan; final terbakar diverifikasi ulang (durasi + sha256 berubah dan dicatat).
- Bahasa ganda: satu SRT per bahasa dari naskah kanon masing-masing (naskah EN dibuat di script-forge — terjemahan mesin atas SRT tanpa baca ulang dilarang).

## 7a. Panggung & register penyatu [T] (perbaikan C7, 2026-12-03)

**Mengapa.** Kritik Gemini atas Juliane-Fern: identitas visual terbelah —
slide gelap berdampingan dengan stok tropis terang tanpa grade penyatu —
dan Fern menaruh materi arsip pada satu "panggung" grid gelap yang
konsisten. Retone Peraliya (embrio) adalah cikal bakal langkah ini.
Seluruh bagian ini **[T]** (belum ada bukti produksi); dikerjakan sesudah
aset tersedia dan sebelum A6 (§8).

1. **Retone/grading penyatu sebelum rakit.** Satu LUT/grade per film
   (mis. ffmpeg `colorbalance`/`curves`/`eq`, plus grain film opsional)
   diterapkan ke **semua** sumber fotografis — arsip, stok, ilustrasi —
   agar berbagi satu register. Ukur sebelum/sesudah per aset dengan
   `signalstats` (YAVG dan saturasi rata-rata) dan laporkan sebaran
   (min–maks, simpangan) di review sheet. Grain dihitung sebagai biaya
   bitrate dan satu bagian dari hitungan encode lossy (`qc-dan-paket-review.md`
   §1: intermediate near-lossless, komposit dalam satu lintasan final).
2. **Template panggung arsip.** Dokumen/foto arsip ditempatkan di satu
   latar konsisten (mis. grid gelap atau tekstur kertas) dengan margin
   tetap di dalam area gambar 7/8, bayangan/bingkai seragam — bukan
   full-bleed dengan tampilan campur aduk. Template didefinisikan **sekali
   per film** (satu sumber, seperti perangkat berulang) dan dirender dari
   definisi itu.
3. **QC.** Cek `register-visual` (WARN) di `qc-dan-paket-review.md` §1.

## 8. Render (A6)

- `k9_tools project` membangun `project.json`: 1920×1080, 30 fps, segmen per shot, bed + ducking, loudness proyek. Lalu `render.py --config project.json` (**argumen `--config` wajib** — tanpanya render gagal argumen; kegagalan sepele seperti ini tetap dicatat di log [D]).
- **`still_fast`**: still diskala sekali lalu di-loop (frame setara jalur lama, ±2× lebih cepat per still pada uji clipper).
- **`chunk_segments: 8`** untuk video panjang: render per kelompok segmen lalu concat stream-copy; di batas kelompok, xfade diganti **potong keras** — frame batas kelompok wajib termasuk cek mata G-AUTO/G-HUMAN. Satu perintah ffmpeg raksasa untuk puluhan segmen terbukti mati OOM pada uji clipper (±52 dtk/51 shot di VM 7 GB) — jangan kembali ke render tunggal untuk video panjang.
- **Preflight:** semua berkas masukan (segmen, audio, font) harus ada sebelum render; berkas hilang = berhenti dengan daftar, bukan error ffmpeg di tengah.
- Pra-potong still ke 16:9 bila rasio sangat berbeda; teks kunci/wajah diperiksa marginnya pada frame **awal dan akhir** gerakan Ken Burns (gerbang crop ringkas).

## 9. Chapter, deskripsi, thumbnail (A8)

- **Chapter** dari shot_plan **terukur** (`k9_tools chapters`): baris pertama `0:00`, ≥ 3 chapter, tiap chapter ≥ 10 dtk [A — syarat platform, verifikasi ulang berkala]. Judul chapter tidak membocorkan twist/akhir. Timestamp dari estimasi **tidak sah** untuk keluaran.
- **Deskripsi draf:** ringkasan jujur + chapter + teks atribusi dari ledger + sumber fakta (lembar fakta script-forge) + catatan ilustrasi AI bila ada. Kredit yang hanya di dalam video tidak cukup untuk lisensi yang menuntut kredit di deskripsi.
- **Thumbnail:** daftar periksa dokumen K9 §12 berlaku (1280×720, satu fokus, teks ≤ 4 kata, hanya menjanjikan isi video, asetnya masuk ledger, tanpa wajah orang nyata dari AI realistis). Thumbnail **di luar keluaran tahap produksi** kecuali diminta — dua produksi Juliane berhenti tanpanya dan menyatakannya terbuka di review sheet; menirulah kejujuran itu, bukan kelalaiannya: tulis statusnya, jangan biarkan hilang.

## 10. Pelajaran insiden (dari log nyata — jangan diulangi)

1. **Skrip pembangun rencana dijalankan dua kali = timeline bergeser ganda** [D Juliane-Fern]: sisipan kartu label + geseran offset terjadi dua kali; terdeteksi karena waktu kartu tidak cocok. Obatnya: bangun ulang dari konversi bersih, jalankan skrip **satu kali**, verifikasi ujung-ke-ujung (jumlah shot, posisi sisipan, akhir VO unit terakhir = durasi total) **sebelum** keluaran hilir dibangun. Skrip pembangun rencana harus idempoten atau dijalankan dari keadaan bersih — nyatakan yang mana di log.
2. **QC tanpa konteks proyek memberi vonis format yang salah** [D Juliane-Fern]: `qc_all` tanpa `--project` mengasumsikan potret dan menggagalkan video 16:9 yang benar. QC jalur ini selalu dijalankan **dengan** `--project project.json`; vonis alat dibaca terhadap konteksnya, dan kebenaran format dibuktikan ffprobe.
3. **Aset gugur lisensi ditemukan di tengah produksi** adalah kegagalan tahap, bukan nasib: itulah alasan G-FOOTAGE berdiri di depan (lihat `footage-finder` §12 untuk daftar kasus Juliane v2). Bila terulang, catat sebagai pelanggaran gerbang, bukan sebagai "penyesuaian produser".
