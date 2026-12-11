---
name: pencipta-bgm-sfx
description: Memilih musik latar (bed) dan efek suara (SFX) untuk produksi video — dokumenter, klip kasus clipper (K1–K7), dan format stickman. Berdiri di atas doktrin musik/SFX clipper-ultimate (references/musik-sfx.md, lock #38–#44) sebagai gerbang lisensi yang tidak bisa ditawar: masukannya naskah/daftar beat + kasus produksi, keluarannya dokumen keputusan bgm-sfx-<slug>.md (keputusan perlu/tidak, daftar cue dari beat, trek bed terpilih, catatan lisensi per aset) + blok musik/sfx di production.json, siap dipakai tahap perakitan. Memuat hukum urutan jalur pilih-dulu (pustaka → generate → sintesis), metode cue dari beat, tabel kata kunci pencarian pustaka, audit lisensi ala C14/C21, dan gerbang uji dengar user. Gunakan saat diminta memilih, mencari, atau mengaudit musik latar dan SFX untuk sebuah produksi. Status pembangunan: TAHAP 1 — hanya jalur pustaka (tier 2) yang aktif; jalur generate, jalur sintesis, dan tahap mixing TERKUNCI (lihat §7).
---

# Pencipta BGM/SFX

Skill ini **memilih dan membuktikan** suara: musik latar (bed) dan efek suara (SFX). Ia tidak mencampur (mixing), tidak memproduksi suara, dan tidak merakit video — keluarannya adalah keputusan suara yang tercatat dan teraudit (§6), menjadi masukan tahap perakitan (§8).

Seluruh aturan lisensi dan angka di skill ini tunduk pada doktrin sumber: `references/musik-sfx.md` di skill `clipper-ultimate` (lock #38–#44). Bila ada pertentangan antara skill ini dan doktrin sumber, doktrin sumber yang berlaku dan konfliknya dilaporkan ke user. Mekanik yang diimpor dari sumber luar ditandai asal-usulnya di tempatnya; hanya mekanik berlisensi MIT yang diangkat sebagai mekanik — sumber tanpa lisensi hanya diambil konsepnya dan ditulis ulang dengan kata sendiri (daftar lengkap di §10).

Prinsip yang mengikat seluruh skill:

1. **Pilih dulu, buat kemudian.** Setiap kebutuhan suara dijawab dulu dengan pertanyaan: adakah rekaman nyata berlisensi yang pas? Urutan jalurnya adalah hukum: **pustaka (P) → generate (G) → sintesis (S)** — tidak boleh dibalik, tidak boleh dilompati tanpa alasan tertulis (konflik doktrin #1 di dokumen sintesis).
2. **Gerbang lisensi mengalahkan selera.** Sumber di luar tabel terverifikasi doktrin sumber = BELUM TERVERIFIKASI = tidak dipakai, betapapun cocoknya. "Bebas royalti" bukan "bebas klaim": setiap aset membawa URL + lisensi + sha256 yang tercatat (§5).
3. **Musik dan SFX adalah dua jalur terpisah dalam satu pipeline.** Musik diputuskan per *mood segmen*; SFX diputuskan per *cue beat*. Keduanya tidak digabung jadi satu "tahap audio" yang kabur.
4. **Sunyi adalah hasil yang sah.** Bila pemetaan kasus melarang suara tambahan, atau tidak ada SFX yang pas di pustaka, skill berhenti dengan catatan — bukan memaksakan suara yang salah. Bedakan **ketiadaan bunyi** (tidak ada bed/SFX karena belum disediakan atau tidak ada yang pas — hasil, bukan desain) dari **hening terancang** (cue `HENING`, §2.1: peristiwa yang direncanakan, berjangkar, 1–2 dtk); yang kedua bagian dari karya dan wajib ditempatkan, bukan sisa ketiadaan suara (perbaikan C4/A6, 2026-12-03).
5. **Telinga user adalah gerbang terakhir.** Tidak ada trek yang dinyatakan layak pakai sebelum lolos uji dengar user (G-HUMAN, §5.2). Tier 2 **belum tervalidasi** di produksi nyata (T-M2 masih terbuka) — skill ini tidak boleh mengklaim sebaliknya.
6. **Loudness mengikuti peta kanon.** Standar loudness mengikuti `script-forge/references/standar-lintas-skill.md` §1 dan keputusan proyek di G-SCRIPT-IN; skill ini **tidak menetapkan angka**. Angka loudness/parameter mixing dari donor tidak diimpor (perbaikan C4/A6, 2026-12-03). Untuk format map-timeline, angkanya **−16 LUFS** terintegrasi (map-timeline L1) — lihat §12; angka ini dipin oleh map-timeline L1 — **bukan** diambil dari peta kanon (baris −16 di peta kanon adalah baris clipper K9 "keputusan per proyek", dan peta itu belum memuat baris map-timeline); bukan −18 (stickman / clipper K1–K8) dan bukan −14 (normalisasi platform YouTube).

## 1. Tahap 0 — Gerbang masuk: perlu suara atau tidak?

Skill tidak mulai memilih sebelum pertanyaan ini dijawab dan dicatat.

### 1.1 Masukan wajib

- Kasus produksi: kasus clipper (K1–K7), dokumenter, atau stickman.
- Naskah terkunci atau daftar beat (dari skill naskah, §8) + durasi target.
- Brief produksi (untuk kasus yang keputusannya tergantung brief).

### 1.2 Pemetaan kasus (dari `musik-sfx.md` §4 — doktrin sumber, berlaku utuh)

- **K1 (trailer):** musik datang bersama trailer — **jangan tambah musik di atas dialog trailer** (sudah terbukti gagal). Bila trailer bisu/tanpa musik, bed tier 1 saja (wilayah tahap mixing/bed sintetis, di luar jalur aktif skill ini — §7).
- **K2 (statis + VO):** bed di bawah VO dibolehkan; aturan pemilihannya di §4 skill ini.
- **K3 (pembicara tunggal):** audio sumber adalah konten — musik tambahan **hanya bila brief mengizinkan**. Tanpa izin brief, berhenti di sini untuk jalur musik.
- **K4 (dialog):** seperti K1 — jangan tambah musik di atas dialog.
- **K7 (brand/UGC):** musik dari footage asli, atau bed tier 1/2. Musik tambahan tanpa sumber = dilarang.
- **Dokumenter / stickman:** mengikuti logika yang sama — bed di bawah narasi dibolehkan; musik di atas dialog tidak.

### 1.3 Keluaran tahap 0

Keputusan tercatat per jalur: **perlu bed / perlu SFX / sunyi**, masing-masing dengan alasan per kasus. Bila hasilnya "tanpa musik dan tanpa SFX" (mis. produksi yang memang dites tanpa voice/musik atas perintah user), skill **berhenti di sini dengan catatan** — itu hasil yang sah, bukan kegagalan.

**Gerbang 0:** keputusan + alasan tertulis. Tanpa itu, tahap 1 tidak dibuka.

## 2. Tahap 1 — Daftar cue dari beat

Daftar cue dibuat **dari potongan/beat, bukan dari perasaan** (metode cue dari skill `sound-effects` Barty-Bart, MIT — sudah diakui di `musik-sfx.md` §5 dan diangkat di sini dengan atribusi itu).

### 2.1 Cara menyusun

1. Baca naskah/daftar beat dari awal ke akhir; tandai setiap momen yang memicu suara:
   - transisi panel/adegan, ganti lokasi;
   - reveal angka/fakta, kartu akhir/CTA;
   - klimaks/twist, pertanyaan/misteri sebelum jawaban;
   - peristiwa dunia yang terlihat di gambar (petir, langkah, pintu, kendaraan).
2. Setiap cue ditulis sebagai satu baris: **jangkar (ID baris naskah + offset, mis. `S07+0,4`) · pemicu di beat · jenis (bed/SFX/`HENING`) · deskripsi bunyi satu kalimat**. Cue **tidak** ditulis dalam detik: VO belum ada saat cue disusun; detik dihitung `video-creator` (A4) dari VO terukur (perbaikan C4/A6, 2026-12-03).
3. Untuk cue SFX, deskripsi bunyinya ditulis supaya bisa dipakai langsung sebagai kata kunci pencarian (§3.2) — satu kalimat konkret ("satu dentum petir jauh, bergulung, tanpa hujan"), bukan kata sifat kosong ("suara seram").
4. **Satu cue = satu suara.** Tidak ada cue "mungkin" — cue yang pemicunya tidak bisa ditunjuk di beat dibuang.
5. **Jenis cue `HENING`** (perbaikan C4/A6, 2026-12-03): bed + SFX turun, VO berhenti, 1–2 dtk — peristiwa terancang (bukan ketiadaan suara), berjangkar ke ID baris. Bentuk di `project.json`: `hening: [{at, dur}]` (bed ≈ −60 dB, bukan digital zero; lihat `video-creator` lane-a §6). Satu cue `HENING` = satu hening.
6. **Masukan Tahap 1 dari naskah:** bila tersedia, baca tag `bunyi=` pada kolom Niat visual naskah `script-forge` sebagai **kandidat cue** (format tag `bunyi=` adalah usulan script-forge SF-6, **belum ada** di script-forge — tanpa tag, cue disusun dari beat seperti biasa); kandidat tetap lolos Gerbang 1 (pemicu bisa ditunjuk) (perbaikan C4/A6, 2026-12-03).

### 2.2 Kendala pemilihan (berlaku sejak daftar cue disusun)

- Hierarki suara yang menjadi kendala semua pilihan di skill ini: **VO dominan, SFX menandai, bed dirasakan bukan didengar** (konsep dari skill `sound-design` mrpaidsocial — tanpa lisensi, ditulis ulang dengan kata sendiri; di sini ia hanya kendala pemilihan, bukan prosedur mixing).
- Aturan jumlah dari taksonomi `musik-sfx.md` §5 — **batas per klip berlaku untuk kasus clipper (K1–K7)**; untuk **dokumenter** batas per klip diganti **kepadatan per menit [T]** (SFX/menit per jenis, dikalibrasi dari ukuran `audio-analyzer` atas referensi; belum ada angka — jangan memakai angka klip pada video panjang) (perbaikan C4/A6, 2026-12-03):
  - whoosh transisi: 1 per transisi panel, **maks 2 per klip** (clipper);
  - pop/ding kartu: **1 per klip, di kartu akhir saja** (clipper) — jangan per kartu; **pengecualian format map-timeline: 1 per kartu event yang muncul, lihat §12** — aturan "1 per klip" ini MATI untuk map-timeline;
  - sub-bass drop / impact klimaks: 1–2 per klip, hanya bila materi sumber belum punya;
  - typewriter / cash register untuk reveal angka: sinkron dengan angka di kartu;
  - tension riser / reverse cymbal: sebelum reveal jawaban.
- Bed bukan cue per momen: kebutuhan bed dicatat sebagai keputusan per segmen di tahap 0/§4, bukan sebagai cue SFX.

**Gerbang 1:** daftar cue dibaca ulang terhadap naskah — setiap cue punya pemicu yang bisa ditunjuk; cue tanpa pemicu dibuang sebelum pencarian dimulai.

## 3. Tahap 2 — Jalur pustaka (Jalur P) — SATU-SATUNYA JALUR AKTIF

Setiap cue dan setiap kebutuhan bed dipenuhi dari pustaka tier 2 terverifikasi terlebih dahulu. Jalur G dan Jalur S ada di §7 sebagai tahap terkunci — tidak dijalankan di tahap pembangunan ini.

### 3.1 Sumber yang boleh dicari (dari `musik-sfx.md` §2a/§2d — pilihan utama, tanpa atribusi)

| Kebutuhan | Sumber | Lisensi | Catatan kunci |
|---|---|---|---|
| Musik | **Pixabay Music** (pixabay.com/music) | Pixabay Content License | Dilarang jual/distribusi standalone. Sebagian trek terdaftar di Content ID — lihat §4.2. |
| Musik | **Mixkit Music** (mixkit.co) | Stock Music Free License | Dilarang unduh massal pakai bot/scraper; dilarang daftarkan ke rights-management service. |
| SFX | **Pixabay SFX** (pixabay.com/sound-effects) | Pixabay Content License | Aturan sama dengan musik Pixabay. |
| SFX | **Mixkit SFX** (mixkit.co) | Sound Effects Free License (TERPISAH dari lisensi musiknya) | Jangan pindahkan izin SFX ke musik atau sebaliknya. |

Sumber tier 2 dengan atribusi (`musik-sfx.md` §2b/§2e — Incompetech, Uppbeat free, Bensound free, Zapsplat free, Freesound CC0/CC-BY) hanya dipakai bila kreditnya muat dan kewajibannya sanggup dipenuhi persis seperti tertulis di doktrin sumber; **mekanisme pemenuhannya (keputusan Owner 2026-12-04): kartu kredit penutup film + deskripsi video** (standar di video-creator §4) — baris kredit persis sumber itu wajib masuk data kredit yang disusun dari ledger sebelum perakitan, tanpa itu sumber ber-atribusi tidak lolos audit §5.1; sumber per-trek (§2c) hanya dengan cek lisensi per trek pada hari unduh. Sumber di luar §2 doktrin sumber seluruhnya = BELUM TERVERIFIKASI (§9 butir 2).

### 3.2 Tabel kata kunci pencarian

Diangkat dari skill `pixabay-audio` (myusp/image-video-gen-agent, **MIT**) dengan atribusi — tabel strategi pencariannya, diterjemahkan dan disesuaikan ke pemetaan mood doktrin sumber:

**Musik — mood segmen → kata kunci:**

| Mood segmen | Kata kunci |
|---|---|
| Sinematik, dramatis | `cinematic orchestral`, `epic trailer`, `dramatic tension` |
| Gelap, menegangkan | `dark suspense`, `horror tension`, `mystery thriller` |
| Emosional, sedih | `emotional piano`, `sad violin`, `melancholy` |
| Tenang, damai | `calm ambient`, `peaceful piano`, `relaxing nature` |
| Gembira, ringan | `happy upbeat`, `fun cheerful`, `positive energy` |
| Aksi, berenergi | `action rock`, `energetic drums`, `fast-paced` |
| Teknologi, modern | `electronic technology`, `digital futuristic`, `tech corporate` |

**SFX — isi adegan/cue → kata kunci:**

| Isi cue | Kata kunci |
|---|---|
| Transisi, whoosh | `whoosh transition`, `swoosh` |
| Benturan, pukulan | `impact hit`, `boom`, `punch` |
| Alam (angin, hujan, laut, burung) | `wind`, `rain`, `ocean waves`, `birds` |
| Notifikasi, UI | `notification ding`, `pop click`, `bell` |
| Reveal dramatis | `dramatic reveal`, `tension riser`, `build up` |

Untuk peristiwa dunia yang spesifik (petir, langkah, pintu), kata kuncinya diturunkan dari deskripsi bunyi cue di tahap 1 — tabel ini titik berangkat, bukan daftar tertutup.

### 3.3 Cara mengambil aset (perilaku default: unduh manual)

Dari `musik-sfx.md` §2f — berlaku utuh:

1. **Unduh manual per aset (tangan), bukan scraping massal/bot.** Banyak situs melarang bot/scraper di ketentuannya (Mixkit eksplisit). Agen mencatat provenance; manusia mengunduh.
2. Setiap aset yang diambil langsung dicatat (§5.1): URL halaman aset, lisensi, sha256 berkas — pada hari unduh, karena lisensi bisa berubah.
3. Berkas disimpan di folder audio proyek dan dirujuk dari dokumen keluaran (§6), bukan disebar sebagai berkas mentah standalone.

**Alat bantu cari (bukan jalur unduh aktif):** picker API resmi — pola skill `pixabay-audio` (MIT): pencarian lewat API key resmi, hasil dicache 24 jam sesuai ketentuan API, berkas selalu diunduh lokal (hotlink dilarang), batas 100 permintaan per 60 detik per kunci. Statusnya di skill ini: **alat bantu menemukan kandidat**; unduh lewat API resmi **menunggu verifikasi** (apakah kuncinya gratis, batas unduhannya, dan apakah provenance tercatat otomatis — konflik doktrin #5 di dokumen sintesis). Sampai verifikasi itu selesai, unduh manual per §3.3 adalah satu-satunya jalur ambil yang aktif. Catatan teknis dari sumber yang sama: Pixabay tidak menyediakan endpoint pencarian audio khusus — picker menemukan kandidat, halaman aset tetap rujukan lisensinya.

**Verifikasi jalur API Pixabay (satu sesi, menunggu Owner)** (perbaikan C4/A6, 2026-12-03) — status: **belum diverifikasi** (menunggu sejak 2026-12-01; tidak ada trek yang pernah tiba lewat jalur ini). Urutan butir; berhenti di butir 1 bila jawabannya tidak:
1. **Apakah API mengembalikan audio/musik sama sekali?** (dokumentasi resmi menyebut gambar/video; endpoint audio khusus tidak ada). Bila tidak, butir 2–5 gugur dan **jalur default = batch unduh manusia satu duduk (di bawah)** — tulis hasilnya di sini.
2. Kunci API gratis? (daftar akun, tanpa kartu) — catat syarat penggunaan terbaru + tanggal baca.
3. Batas laju (acuan dokumen: 100 permintaan/60 dtk/kunci) dan ketentuan cache 24 jam — cocokkan dengan halaman resmi hari itu.
4. Unduh berkas lewat API diizinkan, atau hanya tautan halaman? Apakah URL halaman aset + lisensi ikut tercatat otomatis (provenance)?
5. Apakah penanda Content ID terbaca dari respons, atau hanya dari halaman trek (§4.2)?
Hasil verifikasi ditulis di sini dengan tanggal; sampai ada tanggalnya, status tetap "belum diverifikasi".

**HASIL VERIFIKASI (2026-12-04, sesi Owner): JAWABAN BUTIR 1 = TIDAK — agenda berhenti di butir 1.** Kunci API Owner diuji langsung: endpoint gambar dan video resmi menjawab data nyata (kunci sah; header batas laju terbaca langsung: X-RateLimit-Limit 100 per 60 dtk — cocok dengan butir 3). Jalur audio TIDAK ADA: dokumentasi resmi hanya mencakup gambar & video, dan probe ke jalur audio tak-terdokumentasi ditolak (403). Konsekuensi sesuai agenda: butir 2–5 gugur untuk audio; **API Pixabay tidak bisa memasok musik/SFX** — jalur ambil audio tetap batch unduh manusia satu duduk (§3.3). Kunci API tetap berguna untuk penemuan kandidat GAMBAR & VIDEO footage (pageURL terbawa di setiap hasil = provenance otomatis; verifikasi lisensi per halaman berkas tetap wajib). Pembungkus API audio TIDAK resmi dari pihak ketiga (relay/scraper, kunci publik berbagi) DITOLAK: di luar tabel sumber terverifikasi dan tanpa jaminan provenance.

**Jalur default yang bisa dijalankan sekarang: batch unduh manusia satu duduk** (perbaikan C4/A6, 2026-12-03) — unduh manual (butir 1–3 di atas) dikerjakan sebagai satu sesi terjadwal, bukan per cue satu-satu:
1. **Agen menyiapkan daftar kandidat berperingkat**: per segmen bed/bab (§4.3) dan per cue SFX, **maks 3 kandidat** (peringkat 1 = pilihan, 2–3 = cadangan); total sesi **maks 12 trek musik + 15 SFX** (naikkan hanya atas keputusan Owner). Tiap baris: peringkat · URL halaman aset · judul · durasi · penanda Content ID (bila terbaca) · alasan cocok ke mood/jangkar.
2. **Owner mengunduh sekali duduk** dari URL daftar itu (tangan, bukan bot — larangan §9.3 tetap), ke folder `workspace/<produksi>/audio/masuk/`.
3. **Penamaan berkas:** `<slug>_<jenis>_<peringkat>_<id-pixabay>.mp3` — mis. `tambora_bed-bab2_1_123456.mp3`, `tambora_sfx-S07_1_654321.mp3`; `jenis` = `bed-bab<N>` atau `sfx-<jangkar>`.
4. **Agen mencatat provenance + sha256** segera sesudah unduh (§5.1: sumber, url, lisensi, sha256, format, durasi), memeriksa nama berkas terhadap daftar, dan menandai yang hilang/tidak cocok; cek Content ID per §4.2 untuk yang terpilih.
5. Hasil sesi = paket kandidat bersha untuk G-HUMAN (§5.2); bukan "terpilih" sebelum uji dengar user.

**Gerbang 2:** setiap cue punya tepat satu aset terpilih dari §3.1 (atau dinyatakan kosong secara tertulis), dan setiap kebutuhan bed punya kandidat trek untuk tahap 3. Cue yang kosong **tidak** otomatis naik ke Jalur G/S — kenaikannya adalah keputusan terpisah (§7).

## 4. Tahap 3 — Pilih trek bed (musik)

### 4.1 Aturan memilih (dari `musik-sfx.md` §4)

- **Satu trek per klip/segmen** — jangan gonta-ganti mood di tengah. Untuk **dokumenter, "segmen" = bab**, bukan seluruh video (§4.3) (perbaikan C4/A6, 2026-12-03).
- **Mood mengikuti beat:** muram = dingin, tegang = ritme lambat-berat, hangat = terang. Jangan pakai trek ceria untuk adegan sedih.
- **Tanpa vokal yang bersaing dengan VO.** Bila ragu sebuah trek punya vokal, trek itu gugur untuk produksi ber-VO.
- **Durasi trek ≥ durasi segmen** yang ditutupnya; pengulangan (loop) hanya dipotong di zero-crossing (eksekusi potongnya di tahap perakitan/mixing).
- Tempo trek tidak mengalahkan VO. Bila ragu antara dua trek, pilih yang lebih sederhana.

### 4.2 Cek Content ID + sertifikat perisai (dari `musik-sfx.md` §2a + pelajaran kasus Juliane)

"Bebas royalti" bukan "bebas klaim" — sebagian trek Pixabay terdaftar di Content ID.

1. Sebelum trek dipilih, **periksa penanda "Content ID Registered" di halaman trek**.
2. Trek tanpa penanda didahulukan atas trek bertanda yang setara mutunya (pelajaran kandidat dokumenter Juliane: trek utama dipilih antara lain karena halamannya tanpa penanda, cadangan yang bertanda disisihkan).
3. Bila trek bertanda tetap dipilih, **simpan sertifikat lisensi Pixabay sebagai perisai klaim** bersama catatan aset (§5.1): URL trek + nama berkas + sertifikat.
4. Aturan yang sama berlaku hati-hati untuk SFX dari pustaka yang suaranya bisa didaftarkan pihak lain (doktrin sumber §2e untuk Freesound): simpan URL + lisensi per suara.

### 4.3 Peta musik dokumenter (perbaikan C4/A6, 2026-12-03)

Untuk kasus dokumenter, keluaran Tahap 3 adalah **peta penempatan per bab**, bukan satu trek:

- Per bab: `masuk` · `naik` · `turun` · `keluar`, masing-masing berjangkar **ID baris naskah** (mis. `masuk S12+0`, `turun S19+1,2`) — bukan detik (§2.1 butir 2).
- **Maks 2–3 trek per video**, berganti di **engsel bab** (pergantian babak/mood), bukan di tengah bab. "Satu trek per segmen" (§4.1) berlaku **per bab**, bukan per video.
- **≥ 1 hening terancang 1–2 dtk (cue `HENING`) sebelum reveal terbesar**, berjangkar ke satu ID baris. Video ≥ 5 menit tanpa satu pun = temuan terbuka di dokumen keluaran.
- Bab tanpa musik dinyatakan eksplisit ("bab 3: tanpa bed — alasan"), bukan dikosongkan.

**Gerbang 3:** trek bed terpilih + URL + lisensi + durasi + hasil cek Content ID tercatat sebelum dokumen keluaran ditulis. Trek yang belum lolos cek ini belum boleh dinyatakan terpilih.

## 5. Tahap 5 — Audit lisensi + uji dengar (gerbang akhir)

(Tahap 4 — mixing — terkunci di tahap pembangunan ini; lihat §7. Penomoran tahap mengikuti rancangan yang disetujui supaya tidak bergeser saat Tahap 4 diaktifkan.)

### 5.1 Audit lisensi (ala C14 untuk musik, C21 untuk SFX — dari `musik-sfx.md` §7)

Setiap aset — musik maupun SFX — dicatat di `production.json` proyek, per aset:

`sumber` · `url` · `lisensi` · `atribusi` (teks persis + di mana diletakkan) · `sha256` · `format` · `durasi_dtk`

- Musik masuk blok `musik` (audit C14), SFX masuk blok `sfx` (audit C21). Aset tanpa sumber/lisensi/sha256 = **FAIL** — produksi tidak lanjut ke perakitan dengan aset itu.
- Bukti lisensi disimpan: URL halaman lisensi + tanggal baca + sertifikat lisensi/teks atribusi yang dipakai (per jenis sumber mengikuti doktrin sumber §7).
- Atribusi yang wajib ditulis: di caption (bila muat) dan **SELALU** di `production.json`. Kredit yang hanya ada di dalam video tidak cukup untuk lisensi yang menuntut kredit di deskripsi.

### 5.2 Gerbang uji dengar (G-HUMAN)

Audit kertas tidak menggantikan telinga. Sebelum aset dinyatakan layak pakai:

- User mendengar trek bed di bawah materi segmennya: mood cocok dengan beat, tidak ada vokal mengganggu, bed tidak menutupi VO.
- User mendengar setiap SFX pada konteks cue-nya: bunyinya benar untuk pemicunya, dan puncaknya di bawah VO (pemeriksaan level finalnya di berkas ekspor adalah urusan tahap perakitan/mixing — di sini yang dinilai kecocokan bunyinya).
- **Kejujuran T-M2:** tier 2 belum pernah tervalidasi di produksi nyata + G-HUMAN; uji dengar pertama adalah gerbang yang belum dilewati siapa pun. Hasil uji dengar dicatat apa adanya (lolos/gagal + catatan user) di dokumen keluaran — skill tidak menulis "tervalidasi" untuk tier 2 sebelum ada produksi nyata yang lolos.

**Gerbang 5:** audit §5.1 lengkap tanpa FAIL + hasil uji dengar tercatat. Dokumen keluaran (§6) baru berstatus SELESAI sesudah gerbang ini.

## 6. Format keluaran

### 6.1 Dokumen `bgm-sfx-<slug>.md`

Satu dokumen per produksi, susunannya:

```
# BGM/SFX: <judul produksi>
Kasus: <K1–K7 / dokumenter / stickman>  ·  Durasi target: <dtk/menit>
Naskah/beat sumber: <nama berkas>

## Keputusan tahap 0
Bed: perlu / tidak — <alasan per kasus>
SFX: perlu / tidak — <alasan per kasus>

## Daftar cue (tahap 1)
| # | Jangkar | Pemicu di beat | Jenis | Deskripsi bunyi | Jalur | Aset terpilih |
|---|---|---|---|---|---|---|
| C01 | S07+0,4 | kilatan petir pertama di gambar | SFX | satu dentum petir jauh, bergulung | P | <berkas / belum> |
| C02 | S31+0 | sebelum reveal terbesar | HENING | bed + SFX turun, VO berhenti 1–2 dtk | — | — |

(Jangkar = ID baris naskah + offset; detik dihitung `video-creator` A4 dari VO terukur; perbaikan C4/A6, 2026-12-03.)

## Trek bed (tahap 3) — dokumenter: peta per bab (§4.3: masuk/naik/turun/keluar berjangkar)
| Segmen (bab) | Trek | Sumber | Lisensi | Durasi trek | Cek Content ID | Catatan |
|---|---|---|---|---|---|---|

## Hasil gerbang
Audit lisensi (C14/C21): LULUS / GAGAL — <butir yang menggantung>
Uji dengar (G-HUMAN): <tanggal, hasil, catatan user>
Status: SELESAI / BELUM
```

### 6.2 Blok `production.json`

Per aset mengikuti §5.1: blok `musik` untuk trek bed, blok `sfx` untuk efek — masing-masing per aset dengan `sumber`, `url`, `lisensi`, `atribusi`, `sha256`, `format`, `durasi_dtk`. Dokumen §6.1 merujuk berkas asetnya; `production.json` adalah bukti lisensinya. Keduanya harus konsisten — bila berbeda, `production.json` yang diperbaiki lebih dulu, lalu dokumen diselaraskan.

## 7. Tahap terkunci & syarat aktivasi

Tahap-tahap ini **ditulis supaya urutan dan syaratnya tidak hilang**, bukan untuk dijalankan. Menjalankannya sebelum syarat aktivasinya dipenuhi = pelanggaran skill (§9).

### 7.1 Jalur G — generate (ElevenLabs) — TERKUNCI, berbayar

- Isi tahapnya (belum aktif): bila Jalur P kosong setelah pencarian tercatat, SFX/bed di-generate dari deskripsi gaya, lalu loop generate → audit hasil (buang yang nyaris senyap) → retry → normalisasi.
- **Syarat aktivasi:** keputusan user **per pemakaian** — jalur ini berbayar (API key + kredit), bertabrakan dengan perintah user "utamakan free dan tidak kena copyright" (2026-11-23). Pemakaian kreditnya dicatat dan dilaporkan seperti kredit Flow. Tidak ada generate diam-diam; tidak ada aktivasi sekali untuk selamanya.
- Mekaniknya terinspirasi konsep skill `sound-design` (mrpaidsocial, tanpa lisensi) — konsep saja, tidak ada rumusan yang disalin; bedah isi penuh wajib dilakukan ulang sebelum aktivasi dirancang.

### 7.2 Jalur S — sintesis ffmpeg — TERKUNCI, belum teruji

- Isi tahapnya (belum aktif): SFX sintetis cadangan (whoosh = noise + bandpass sweep; pop = burst sinus pendek — resep dari `musik-sfx.md` §5).
- **Syarat aktivasi:** resepnya masih **[T] T-M3** — wajib uji dengar + ukur dulu dan dinyatakan lolos oleh user sebelum boleh jadi jalur. Aturan doktrin sumber tetap berlaku: jangan sintesis bunyi bila ada rekaman nyata di pustaka.

### 7.3 Tahap 4 — mixing — TERKUNCI sebagai rujukan

- Angka dan praktik mixing (ducking sidechain, gain bed, fade, mastering loudnorm) **hidup di doktrin sumber** `musik-sfx.md` §6 dan praktik kasus K2 — skill ini tidak menggandakannya sebagai prosedur.
- Yang mengikat dari tahap ini untuk skill ini hanyalah: loudness mengikuti `script-forge/references/standar-lintas-skill.md` §1 + keputusan proyek G-SCRIPT-IN (§prinsip 6; skill ini tidak menetapkan angka) dan hierarki pemilihan di §2.2 (perbaikan C4/A6, 2026-12-03).
- **Syarat aktivasi:** penahapan berikutnya dari rancangan yang disetujui — tahap ini diaktifkan sebagai prosedur sesudah ada uji terukur di satu produksi nyata dan keputusan user.

### 7.4 Catatan terbuka lain (dari doktrin sumber §10, memengaruhi skill ini)

- **T-M2** (uji dengar pertama tier 2) — gerbang §5.2; terbuka.
- **T-M5** (pustaka lokal Sonniss GDC Bundle, unduhan besar satu kali) — keputusan ruang disk user; bila diambil, ia menjadi tambahan sumber Jalur P lewat §2d doktrin sumber, bukan jalur baru.

## 8. Antarmuka

Masukan skill ini:

- **Dari skill naskah** (`script-forge` / tahap naskah `stickman-by-richy`): naskah terkunci + peta beat — sumber daftar cue §2 dan mood segmen §4.
- **Dari produksi clipper/dokumenter/stickman:** kasus produksi + brief + durasi target — bahan gerbang masuk §1.

Keluaran skill ini menjadi masukan bagi:

- **Tahap perakitan** (skill produksi masing-masing): berkas audio terpilih + dokumen `bgm-sfx-<slug>.md` (§6.1) — perakitan menempatkan bed, SFX, dan hening pada waktu yang dihitung dari jangkar ID baris cue + VO terukur (perbaikan C4/A6, 2026-12-03).
- **Audit produksi:** blok `musik`/`sfx` di `production.json` (§6.2) untuk audit C14/C21.
- **Tahap mixing** (saat diaktifkan, §7.3): trek + cue yang sudah teraudit lisensi dan uji dengar.

Yang **bukan** urusan skill ini: produksi VO, pemilihan trek untuk tier 1 (bed sintetis) dan tier 3 (musik in-app TikTok CML) — keduanya diatur doktrin sumber langsung; mixing dan mastering; penempatan final di timeline.

## 9. Yang dilarang

1. **Membalik urutan jalur.** Menjalankan generate atau sintesis untuk cue yang belum dicari di pustaka — atau menjalankan Jalur G/S selagi terkunci (§7).
2. **Memakai sumber BELUM TERVERIFIKASI** — sumber apa pun di luar tabel §2 doktrin sumber, atau mengklaim "bebas royalti"/"bebas hak cipta" tanpa bukti lisensi di `production.json`.
3. **Mengunduh massal dengan bot/scraper** — termasuk melewati unduh manual §3.3 dengan dalih efisiensi; unduh API resmi pun belum aktif sebelum verifikasinya selesai (§3.3).
4. **Menambah musik di atas dialog** (kasus K1/K4 dan padanannya) — sudah terbukti gagal di doktrin sumber.
5. **Menyatakan tier 2 tervalidasi** — atau menyatakan aset apa pun "layak pakai" sebelum audit §5.1 lengkap dan uji dengar §5.2 tercatat.
6. **Mengimpor angka loudness atau parameter mixing dari donor/skill lain sebagai standar** — loudness mengikuti peta kanon script-forge + keputusan proyek (§prinsip 6), skill ini tidak menetapkan angka; parameter mixing tidak digandakan di sini (§7.3) (perbaikan C4/A6, 2026-12-03).
7. **Meredistribusi berkas mentah** (standalone), atau mendaftarkan trek/SFX ke Content ID / rights-management service.
8. **Memakai SFX yang salah karena "lebih baik daripada sunyi"** — doktrin sumber §5: bila tidak ada yang pas, sunyi yang benar.
9. **Menyalin teks/rumusan donor tanpa lisensi** — donor tanpa lisensi hanya boleh menginspirasi konsep dengan kata sendiri; impor mekanik hanya dari sumber MIT dan wajib ditandai di tempatnya (§10).

## 10. Sumber, impor, dan atribusi

- **Doktrin sumber (milik user, dirujuk penuh):** `references/musik-sfx.md` di skill `clipper-ultimate` — tier sumber §2a/§2d/§2f, pemetaan kasus §4, aturan SFX + metode cue §5, audit C14/C21 §7, lock #38–#44. Rancangan dan penahapan skill ini: `riset-bgm-sfx/sintesis-skill-bgm-sfx-creator-20261201.md` (disetujui user 2026-12-01, tahap 1).
- **Impor MIT (mekanik diangkat, ditandai di tempatnya):**
  - Tabel kata kunci mood→BGM dan isi adegan→SFX + disiplin picker API (cache 24 jam, unduh lokal tanpa hotlink, batas 100 permintaan/60 detik) — dari skill `pixabay-audio`, repo `myusp/image-video-gen-agent` (MIT). Dipakai di §3.2 dan §3.3.
  - Metode cue (daftar cue dari beat, satu suara per cue) — dari skill `sound-effects` Barty-Bart (MIT), sebagaimana sudah diakui di `musik-sfx.md` §5. Dipakai di §2.
- **Konsep saja (tanpa lisensi — ditulis ulang dengan kata sendiri, tidak ada rumusan disalin):** hierarki "VO dominan, SFX menandai, bed dirasakan bukan didengar" dan gagasan loop generate→audit→retry — terinspirasi skill `sound-design` (mrpaidsocial). Dipakai sebagai kendala pemilihan di §2.2 dan sebagai isi tahap terkunci §7.1.
- **Tidak diangkat:** picker multi-pustaka `stock-assets` (tanpa lisensi — konsepnya tidak dipakai di tahap ini), `sound-fx` dan `sfx-design` (belum dibedah isinya), angka loudness donor mana pun.
- Lisensi donor wajib dicek ulang pada hari adopsi berikutnya — lisensi bisa berubah, dan bagian ini bukan nasihat hukum.

## 11. Kasus uji pertama (contoh penerapan — bukan klaim selesai)

Dokumenter Juliane versi panjang adalah antrean nyata pertama skill ini:

- **Musik (Tahap 3):** trek utama **sudah dipilih** 2026-12-01 — "Serious Documentaries" (Sub_Clair, Pixabay, 3:56), dipilih antara lain karena halaman treknya **tanpa penanda Content ID**; cadangan "A Documentary" (danyvin) bertanda Content ID dan disisihkan. Status jujur: berkas **belum diunduh** (§3.3 belum dijalankan), catatan §5.1 belum dibuat, **uji dengar belum terjadi**.
- **SFX (Tahap 1–2):** cue petir untuk beat 54–63 detik (2 kilatan) **belum dipilih**. Jalurnya sudah jelas dari skill ini: satu cue per kilatan di daftar cue (§2), dicari di Pixabay SFX tier 2 (§3.1) dengan deskripsi bunyi dari beatnya, satu one-shot dentum petir sebagai asetnya.
- **Gerbang yang akan dilewati proyek ini:** uji dengar pertama tier 2 (T-M2) + G-HUMAN — telinga user yang memutuskan, dan hasilnya dicatat di dokumen `bgm-sfx-` proyek ini apa adanya.

## 12. Khusus format map-timeline (World When)

Butir-butir ini **menggantikan aturan clipper di atas** bila produksi memakai skill `map-timeline` (sumber: `map-timeline` §0 L1, §3.9, §4; `script-forge/references/standar-lintas-skill.md` §1).

- **Loudness terkunci: −16 LUFS terintegrasi** pada berkas final ter-encode (map-timeline L1). Angka ini dipin map-timeline L1. Baris −16 di peta loudness standar-lintas-skill §1 adalah milik clipper K9 ("keputusan per proyek … bukan standar umum", TP −1,5) — **jangan dirujuk sebagai sumber** dan jangan meminjam TP −1,5 darinya. **BUKAN** −18 (stickman / clipper K1–K8) dan **BUKAN** −14 (normalisasi platform YouTube — pembanding, bukan target produksi). True peak untuk format ini: **TIDAK JELAS** (L1 tidak menyebutnya) — menunggu keputusan Skipper. Skill ini tetap tidak menetapkan angka umum (§prinsip 6); untuk format ini angkanya dipin oleh map-timeline L1.
- **Musik: bebas royalti saja — JANGAN Hans Zimmer / musik berhak cipta (Content ID).** Sumber hanya dari §3.1 — tabel utama (Pixabay/Mixkit, tanpa atribusi) atau tier ber-atribusi di paragraf bawah tabel (mis. Incompetech CC BY 4.0 — sah dengan atribusi persis di kartu kredit penutup + deskripsi video, §5.1). Trek Pixabay tetap wajib cek penanda Content ID (§4.2). Musik berhak cipta apa pun, termasuk trek trailer film, tidak dicari dan tidak dipakai — gerbang lisensi §1.2 tetap berlaku, dan klaim Content ID atas trek berhak cipta adalah kegagalan, bukan risiko yang diterima.
- **SFX wajib untuk episode ini (map-timeline §3.9, §4):**
  1. **SFX pop-up event — 1 per kartu event yang muncul** (jumlah = jumlah kemunculan panel di shot list terkunci — **bukan** angka 117 lama; sesudah G0 final 2026-12-08 18:14 pilot = 23 event dinarasikan + 174 entri daftar timeline tanpa narasi; apakah entri timeline-only memicu pop-up: TIDAK JELAS — menunggu Skipper) — **pelan, tidak menutupi narasi** (puncak di bawah VO). Aturan §2.2 "pop/ding 1 per klip, di kartu akhir saja" **MATI** untuk format ini. Kata kunci pencarian: `pop click`, `notification ding`, `bell` (§3.2).
  2. **SFX sapuan tahun** — 1 per sapuan tahun antarjendela (mesin progresi 10–20 dtk).
  3. **SFX pergantian peta/zoom** — bila relevan dengan shot-nya.
  4. **Ambience per wilayah (bed) + room tone di bawah seluruh cut** — sunyi digital dilarang. Level ambience/room tone **tidak** ditetapkan di sini (§7.3, urusan perakitan/mixing); angka ≈ −60 dB di §2.1 butir 5 hanya lantai bed saat cue `HENING`, bukan level ambience umum. **Ambience wajib masuk akal untuk periode + wilayah:** tanpa unsur modern yang terdengar (lalu lintas, mesin, sirene, pesawat, percakapan bahasa modern yang tertangkap, musik rekaman di latar); kandidat yang memuatnya gugur dan dicatat alasannya di daftar kandidat.
- **Sinkronisasi pop-up dengan panel.** Cue pop-up berjangkar **ID baris naskah yang sama dengan shot panel-nya** di shot list (map-timeline §3.5); detiknya dihitung `video-creator` (A4) dari VO terukur di `vo-manifest.json` — cue tetap tidak ditulis dalam detik (§2.1 butir 2). Satu cue = satu suara (§2.1 butir 4): satu kemunculan panel = satu pop-up.
- **Hierarki §2.2 berlaku penuh dan diuji dengar.** VO dominan, SFX menandai, bed dirasakan bukan didengar. Uji dengar G-HUMAN (§5.2) untuk episode ini **wajib mendengar pop-up di bawah narasi nyata** (bukan bunyi mentah) sebelum pop-up dinyatakan layak pakai — pop-up yang menutupi narasi = GAGAL, bukan catatan. Uji dengar ini memakai VO re-record pace Peraliya (`produksi-vo` §12), **bukan** VO speed 100 lama di `proyek-pilot/vo/`.

## 13. Khusus jalur explainer-kode — [T] (2026-12-11)

Untuk produksi `explainer-kode` (dokumenter 16:9 yang visualnya dirender dari kode):

- **Sumber tetap §3.1** (tanpa atribusi lebih dulu; ber-atribusi hanya dengan kartu kredit penutup + deskripsi). "Visual 100% kode" **tidak** membuka Jalur S: sintesis ffmpeg tetap TERKUNCI (§7.2) sampai syarat aktivasinya dipenuhi.
- **Keluaran untuk renderer:** satu berkas bed yang sudah dipotong/di-fade sesuai peta bab, ditulis ke `meta.audio.bed` di `plan.aligned.json`. Renderer menurunkan bed relatif terhadap VO (`meta.audio.bed_db`, bawaan −22 dB) lalu loudnorm ke `meta.audio.lufs`. Angka loudness bukan milik skill ini (§prinsip 6); renderer memakai keputusan proyek di G-SCRIPT-IN.
- **SFX** dijangkarkan ke ID adegan/baris seperti biasa (§2.1 butir 2, tanpa detik). Renderer v0.1.0 belum memasang SFX per cue — SFX diletakkan ke dalam berkas bed atau dicampur di assembly-and-delivery; catat mana yang dipakai. Gaya peta-data: SFX hemat (whoosh pelan saat peta bergerak, tik saat angka berhenti). Gaya case-file: ketikan, cap stempel, kertas, hujan — semuanya one-shot dari §3.1.
- Uji dengar G-HUMAN (§5.2) di bawah VO nyata tetap wajib.
