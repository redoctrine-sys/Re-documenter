---
name: footage-finder
description: "Mencari dan membuktikan footage/aset visual (foto arsip, klip stok, gambar dokumen) per shot untuk produksi video ber-shot-list (dokumenter K9, stickman, naratif lain) dengan gerbang G-FOOTAGE: set kandidat berperingkat, lantai kualitas, verifikasi lisensi per berkas, tangga strategi celah. Masukan: shot_plan.json atau shot naskah TERKUNCI + daftar putih lisensi + format; keluaran: paket aset siap-ledger + laporan celah. Pemicu: cari/pilih/audit footage atau aset visual untuk produksi. BUKAN untuk merakit video (clipper/video-creator) dan BUKAN studi gaya (§9). Status [T] v0.4, belum tervalidasi."
---

# Footage Finder

**Status [T]** — v0.2: kerangka dari pelajaran dua produksi Juliane + serapan open-source 2026-12-02 (§11); serapan metode bukan validasi — skill ini belum pernah menjalankan produksi nyata dan belum tervalidasi (efisiensi C9/EC-8, 2026-12-03). v0.3 (2026-12-03): rute **REKONSTRUKSI** bernama di §3.5 (mesin PARALLAX-2.5D + THREEJS-3D) — temuan A1 kritik gabungan tiga kacamata (film Juliane-Fern nol rekonstruksi); status tetap [T], belum ada produksi yang memakai rute ini. v0.4 (2026-12-04): bab **§13 Hak-pakai saduran** ditanam dari riset hak cipta tiga putaran (perintah Owner 2026-12-04) — lapisan hak-pakai di samping verifikasi lisensi per berkas §4.2: prinsip dua lapis (sah hukum ≠ aman klaim), matriks putusan per jenis sumber, daftar periksa hak-pakai, atribusi baku, batas porsi internal, daftar hitam + mitos yang ditolak, dan dua standar perlakuan Owner (kelas POTONGAN-KORAN; tulisan sumber kecil); pendalamannya di `references/hak-cipta-saduran.md`; status tetap [T]. v0.5 (2026-12-08): **§14 Khusus format map-timeline** — urutan pencarian §5 map-timeline, satu gaya Delacroix, larangan potret Maimonides/Fibonacci, lantai panel ≥1.280 px, satu gambar per event.

Skill ini **mencari dan membuktikan** gambar: untuk setiap shot di daftar shot, ia mengantarkan berkas visual yang (a) benar subjeknya, (b) benar era/variannya, (c) cukup resolusinya, dan (d) lolos daftar putih lisensi proyek pemakai — atau menyatakan secara tertulis bahwa shot itu celah dan strategi apa yang dipilih untuk menutupnya. Ia tidak merakit video, tidak menulis naskah, dan tidak memutuskan shot ada atau tidak — keluarannya adalah paket aset siap-ledger + laporan celah (§7), menjadi masukan tahap produksi (§8).

Skill ini lahir dari vonis user atas dua produksi dokumenter Juliane (v2, 2026-12-01; versi Fern, 2026-12-02): **naskah bagus, pemilihan footage kurang bagus** — karena sourcing selalu improvisasi di tengah produksi: foto subjek gugur lisensi baru ketahuan saat shot diisi, foto di bawah lantai resolusi tetap dipakai, niat visual diganti grafis darurat tanpa keputusan yang terlihat. Skill ini memindahkan semua keputusan itu ke **sebelum** produksi, di gerbangnya sendiri.

Seluruh aturan lisensi di skill ini tunduk pada proyek pemakai. Untuk konsumen utama (clipper K9), daftar putih dan daftar hitam yang berlaku adalah `references/K9-edutainment.md` §4 di skill `clipper-ultimate`, dan format metadata keluaran adalah format ledger K9 §8 di dokumen yang sama. **Skill ini tidak membuat daftar putih atau format ledger saingan** — proyek lain menyerahkan daftar putihnya sendiri sebagai masukan (§1.1); bila proyek tidak punya, daftar putih K9 dipakai sebagai bawaan dan dicatat sebagai pinjaman.

Prinsip yang mengikat seluruh skill:

1. **Cari dulu, produksi kemudian.** Sourcing adalah tahap tersendiri yang selesai sebelum produksi dibuka. Tidak ada pencarian aset di tengah render; tidak ada substitusi diam-diam (§6, gerbang G-FOOTAGE).
2. **Gerbang lisensi mengalahkan kecocokan visual.** Foto yang sempurna subjeknya tetapi di luar daftar putih = gugur. Pelajaran Juliane: seluruh foto Juliane Koepcke di Commons berlisensi CC BY-SA **2.0** — di luar daftar putih K9 (hanya SA 4.0/3.0) — dan foto LANSA Electra berlisensi GFDL; keduanya gugur betapapun tepatnya.
3. **Lisensi per berkas, bukan per situs.** Wikimedia Commons dan Internet Archive memuat banyak berkas bukan-bebas di samping yang bebas. Yang berlaku adalah lisensi yang tertulis di **halaman berkas itu**, dibaca pada hari unduh — bukan cuplikan hasil pencarian, bukan reputasi situsnya.
4. **Setiap shot terisi atau keputusannya terlihat.** Shot yang tidak terisi bukan kegagalan yang disembunyikan — ia celah dengan strategi tertulis yang bisa dilihat user di laporan celah (§6). Yang dilarang adalah menambalnya diam-diam dengan gambar seadanya.
5. **Kualitas dilaporkan apa adanya.** Resolusi berkas dicatat dari berkasnya. Berkas kecil yang diperbesar tetap berkas kecil — upscale tidak menaikkan status kualitasnya (§5).
6. **Referensi ≠ produksi.** Footage untuk studi gaya tidak pernah masuk video dan tidak tunduk gerbang lisensi produksi; footage produksi tidak pernah lolos tanpa gerbang itu. Keduanya tidak dicampur folder maupun aturannya (§9).

## 1. Posisi & antarmuka

### 1.1 Masukan wajib

- **`shot_plan.json`** (story-and-shots mode dokumenter) adalah masukan utama bila ada: shot ber-rute cari/arsip/berkas-asli dicarikan; `klaim_narasi` dan `bukti_visual` (tuntutan) dirujuk by ID, tidak ditulis ulang. Niat visual naskah hanya dipakai bila rencana belum ada (efisiensi C9/EC-4, 2026-12-03).
- **Daftar shot / niat visual** (bila `shot_plan.json` belum ada) dari naskah **TERKUNCI** (script-forge, kolom Niat visual per ID) atau scene plan produksi — per shot: ID, niat visual, konteks narasi yang ditutup shot itu.
- **Daftar putih lisensi proyek pemakai** (untuk K9: K9-edutainment.md §4, termasuk daftar hitam domain dan kelas sumber sah). Penambahan lisensi/domain ke daftar putih adalah keputusan tertulis pemilik proyek, bukan agen.
- **Spesifikasi format** proyek: resolusi frame target (bawaan 1920×1080), rasio, fps — menentukan lantai kualitas §5. Untuk format map-timeline: 1280×720; lantai gambar panel §14 (lebar ≥1.280 px).
- Opsional: daftar fakta/lembar subjek proyek (nama orang, tempat, varian alat/kendaraan, rentang era) — bahan cek silang §4.3.
- Opsional: **spesifikasi Lapis K dari `video-analyzer`** — berkas `spesifikasi-sumber.json` (+ tabel `.md` pendampingnya) yang diterbitkan `scripts/keputusan_sumber.py` video-analyzer dari bedah video acuan, bila produksi mengacu pada video yang sudah dianalisis. Per shot ia membawa `jalur_rekomendasi`, `ciri_spesifikasi`, dan `toleransi`; cara melampirkan dan memperlakukannya diatur di §1.4. Skill ini menerima berkasnya — menjalankan analyzer bukan urusan skill ini.

### 1.2 Keluaran

1. **Paket aset per shot** (§7.2): berkas terpilih + berkas cadangan, dinamai sistematis, dengan sha256.
2. **Metadata siap-ledger** (§7.3): satu entri per berkas dalam format `aset_ledger.json` clipper — produksi menyalinnya, bukan mengetik ulang.
3. **Dokumen `footage-<slug>.md`** (§7.1): tabel keputusan per shot, tabel penolakan, laporan celah, status gerbang.

### 1.3 Konsumen

- **Clipper K9** (konsumen utama): paket masuk folder `aset/` produksi; metadata masuk `aset_ledger.json`; gerbang G-FOOTAGE berdiri sebelum G-SHOT/G-LISENSI clipper — clipper tetap memeriksa ledger-nya sendiri, skill ini yang membuat isinya benar sejak awal.
- **Produksi stickman:** referensi visual, latar, dan aset pendukung ber-shot-list.
- **Produksi lain ber-shot-list** yang menyerahkan daftar putih + spesifikasi formatnya.

### 1.4 Gerbang G-FOOTAGE

**Produksi tidak mulai sebelum setiap shot berstatus TERISI atau CELAH-TERPUTUSKAN** — celah yang strateginya tertulis di laporan celah dan terlihat user. Status gerbang dicatat di dokumen keluaran: `G-FOOTAGE: LOLOS / LOLOS DENGAN CELAH (n) / BELUM`. Produksi yang dibuka di atas status BELUM, atau yang mengganti aset terpilih di tengah jalan tanpa kembali ke skill ini, melanggar gerbang — penggantian di tengah produksi adalah persis kegagalan yang membuat skill ini ada.

**Peran spesifikasi Lapis K (bila dilampirkan, §1.1).** Spesifikasi video-analyzer adalah **saran rute + pita toleransi terukur, bukan vonis** — Lapis K sendiri menyatakannya saran rute bergerbang manusia, dan gerbang manusianya di rantai ini adalah gerbang ini. Perlakuannya per rute:

- **CARI / ARSIP-STILL** — dicarikan skill ini seperti biasa; `ciri_spesifikasi` + `toleransi` dari spesifikasi menjadi **mistar penerimaan terukur** di samping kriteria §3.2: kandidat terpilih diukur dengan `ukur_visual.py` video-analyzer dan dicek terhadap spesifikasinya (mode cek `keputusan_sumber.py --cek`). Ciri yang meleset dari toleransi dicatat di tabel keputusan (§7.1) — sebagai alasan turun peringkat/gugur, atau sebagai penyimpangan yang diterima sadar dengan alasan tertulis (penyimpangan menuju jangkar nada produksi adalah contoh yang sah).
- **BUAT prosedural / GENERATE AI / ANIMATE kode** — bukan dicarikan di sini. Shot diperlakukan sebagai celah anak tangga 4/5 (§6), dan bidang **`brief_create`** dari spesifikasi diteruskan **utuh** ke paket keluaran (§7) sebagai brief produksi shot itu untuk `video-creator` — skill ini tidak menulis ulang brief-nya.
- **BELUM-PUTUS** — rute bawaan Lapis K bila ciri terukur tidak cukup untuk memutuskan. Shot ini **tidak bisa diputuskan oleh spesifikasi**: sebelum bisa berstatus TERISI atau CELAH-TERPUTUSKAN, ia wajib dilengkapi catatan protokol V4 video-analyzer atas shot acuannya atau keputusan manusia yang tertulis di laporan celah. Membuka produksi di atas shot BELUM-PUTUS yang belum diputuskan sama statusnya dengan membuka di atas BELUM.
- **Gerbang relevansi (MANUSIA)** — setiap shot wajib punya dua kolom terisi di tabel keputusan §7.1: **`klaim_narasi`** (kalimat narasi yang dilayani shot itu) dan **`bukti_terlihat`** (apa di gambar berkas terpilih yang membuktikan klaim itu — pengamatan manusia; di `shot_plan.json` `bukti_visual` = bukti yang *dituntut*, di sini `bukti_terlihat` = apa yang *dilihat* manusia; kolom ini dulu bernama `bukti_visual`, diganti agar tidak bentrok (efisiensi C9/EC-4, 2026-12-03)), dan pasangan kolom itu **ditandatangani** di blok status gerbang dokumen keluaran (nama/peran + tanggal). Kolom kosong = shot **belum bisa berstatus TERISI** — ia CELAH tertulis sampai manusia mengisinya, apa pun status berkasnya. Gerbang ini sengaja manusia: mesin belum menilai relevansi narasi↔shot (temuan T3, review Sonnet 2026-12-03) — pada produksi Tambora, analyzer menangkap temuan Owner soal nada tak senada secara penuh, tetapi temuan "klip tidak relevan" **lolos total dan tidak terperbaiki**, karena tidak ada lapis yang membandingkan isi shot dengan narasinya (dokumen pembandingnya: `dokumenter-tambora/recreate/analisis/perbandingan-analyzer-vs-owner.md`). Spesifikasi Lapis K dapat membawa `klaim_narasi` per shot (dari berkas teks shot produksi, `--teks-shot` di video-analyzer) — itu mengisi kolom klaim, **bukan** menggantikan vonis bukti: `bukti_terlihat` selalu ditulis manusia yang benar-benar melihat berkas terpilih.
- **Penimpaan saran** — saran rute boleh ditimpa oleh bukti pencarian skill ini atau keputusan manusia, dan penimpaannya dicatat di tabel keputusan per shot beserta alasannya. Yang dilarang adalah menimpa diam-diam (§10 butir 5).

### 1.5 Efisiensi tanpa menurunkan mutu

Tunduk pada `workspace/rencana-efisiensi-redundansi.md` (definisi umum redundansi sia-sia vs pengaman dirujuk dari sana, tidak diulang) (efisiensi C9/EC-6, 2026-12-03). Dua butir khusus skill ini:

- **Registry lisensi per sumber adalah PRIOR, bukan bukti** — mengurutkan pencarian saja (§11, `references/sumber-terbukti.md`); halaman berkas kandidat terpilih **dan cadangan** tetap dibuka dan lisensinya dibaca (§4.2 utuh), karena lisensi melekat pada berkas.
- **Brief terstruktur tidak menggantikan dokumen utuh.** Spesifikasi Lapis K dan berkas terstruktur lain adalah antarmuka kerja antar-tahap (§1.1, §1.4), bukan pengganti dokumen sumbernya — bila ada aturan yang meragukan atau ambigu (daftar putih proyek, syarat lisensi, varian subjek), yang dibuka dan dibaca adalah dokumen utuhnya, dan keraguan tidak pernah diselesaikan dari ringkasan.

## 2. Tahap 0 — Gerbang masuk: bekukan daftar shot

1. Terima daftar shot dari naskah terkunci/scene plan. Daftar shot yang masih bergerak (naskah BELUM terkunci) **tidak dicarikan** — pencarian di atas niat visual yang akan berubah adalah pekerjaan yang dibuang; kembalikan ke pemilik naskah.
2. Untuk tiap shot, tulis ulang niat visualnya menjadi **spesifikasi cari** satu baris: subjek · era/rentang tahun · varian yang membedakan (corak, seragam, geografi, model) · medium yang dicari (§3.3) · konteks narasi satu frasa. Niat visual yang tidak bisa ditulis ulang begini terlalu kabur untuk dicari — tanyakan/nyatakan, jangan ditebak.
3. Catat daftar putih + spesifikasi format proyek di kepala dokumen keluaran. Semua penilaian tahap berikutnya merujuk dua hal ini.

**Gerbang 0:** daftar shot beku + spesifikasi cari per shot + daftar putih tercatat. Tanpa itu, pencarian tidak dibuka.

## 3. Tahap 1 — Set kandidat per shot

### 3.1 Kewajiban set kandidat

Setiap shot dicarikan **minimal 3 kandidat berperingkat** bila pasokan memungkinkan. Bila pasokan kurang dari 3, jumlah yang benar-benar ada dicatat apa adanya ("pasokan: 1 kandidat di semua sumber di peta") — kekurangan pasokan adalah fakta laporan, bukan alasan menurunkan lantai §5 tanpa keputusan.

Dari set itu dipilih: **satu TERPILIH + satu CADANGAN**. Cadangan wajib ada untuk shot yang pasokannya tipis atau lisensinya rapuh (mis. satu-satunya berkas dari satu pengunggah) — bila berkas terpilih gugur di pemeriksaan produksi, cadangan menggantikan tanpa membuka pencarian baru.

### 3.2 Kriteria peringkat (urut bobot)

1. **Kesesuaian subjek** — yang digambar berkas benar-benar subjek shot (orang/tempat/benda/peristiwa itu), bukan kerabatnya.
2. **Kesesuaian era/varian** — corak/livery, seragam, model kendaraan/alat, geografi, dan rentang tahun cocok dengan era subjek. Foto Lockheed L-188 Electra milik FAA (PD-US-Gov) lolos subjek dan lisensi untuk shot pesawat Juliane, tetapi **bukan corak LANSA** — ia terpilih dengan catatan varian tertulis, dan narasi tidak boleh mengklaim corak itu (§4.3).
3. **Resolusi** terhadap lantai §5.1.
4. **Medium** — gerak vs diam sesuai keputusan §3.3.
5. **Lisensi** — di dalam daftar putih; di antara yang setara, dahulukan beban paling ringan (domain publik/CC0 → CC-BY → CC-BY-SA dengan WARN share-alike sadar akibatnya).

### 3.3 Keputusan medium per shot (dicatat)

Footage bukan cuma stills. Untuk tiap shot diputuskan dan dicatat `medium: gerak / diam` + alasannya:

- **Gerak** untuk beat aksi dan kehidupan: kendaraan bergerak, air mengalir, kerumunan, cuaca, proses — di sinilah klip stok/arsip video dicari (sumber video di `references/peta-sumber.md` ditandai eksplisit).
- **Diam sah** untuk bukti dan dokumen: foto peristiwa, potret, dokumen, peta, objek — diam di sini bukan kekurangan; produksi yang menggerakkannya (Ken Burns) urusan tahap produksi.
- Keputusan medium diambil dari beat narasi, bukan dari apa yang kebetulan tersedia; bila medium yang diputuskan tidak tersedia, itu celah (§6), bukan alasan mengganti medium diam-diam.

### 3.4 Shot pahlawan (hero)

Shot pembuka, shot klimaks, dan shot yang memikul identitas subjek boleh dibuatkan **grid pratinjau**: lembar kontak kandidat (thumbnail berdampingan + ID kandidat + lisensi + resolusi) untuk dipilih manusia. Pilihan manusia atas grid dicatat sebagai keputusan di dokumen keluaran. Shot biasa diputuskan agen dengan kriteria §3.2.

Untuk kandidat **klip**, lembar kontaknya adalah contact sheet per klip — 6 frame dalam grid 3×2 yang merentang durasi klip (serapan Melvynx, §11) — karena satu thumbnail awal klip tidak mewakili isinya; frame tengah dan akhir klip stok/arsip sering berbeda subjek dari frame pertamanya. Contact sheet yang sama dipakai lagi untuk tagging di pengemasan (§7.2).

### 3.5 Kelas visual terbuka, artefak data asli, dan beat lokasi

Tiga aturan sumber yang lahir dari vonis G-HUMAN St. Helens (2026-12-03) — produksi itu dinilai terlalu terpaku pada footage dan membatasi diri hanya pada 2 sumber, padahal kelas visualnya jauh lebih luas:

- **Kelas visual tidak dipersempit secara artifisial.** Footage gerak, potongan video, still arsip, potongan koran/media cetak, ilustrasi (termasuk ilustrasi generated AI), peta, skema/diagram, dan artefak data adalah kelas visual yang sama-sama sah, dan pilihan kelas per shot mengikuti beat narasi serta bentuk isi shot itu — bukan kebiasaan terpaku pada footage. Jumlah dan jenis sumber yang dipakai juga tidak dibatasi tanpa alasan tertulis di dokumen keluaran; pembatasan yang tidak bisa dijelaskan adalah cacat pencarian, bukan disiplin. **Batasnya:** ilustrasi generated AI sah untuk isi yang bersifat ilustratif; ia TIDAK BOLEH menyamar sebagai bukti — artefak data, dokumen, dan potongan koran yang dihadirkan sebagai bukti harus berkas aslinya, bukan hasil generate.
- **Artefak data asli dipakai APA ADANYA — tidak pernah digambar ulang.** Seismogram, grafik instrumen, dokumen, dan tabel data adalah bukti, bukan bahan ilustrasi: berkas aslinya dipakai apa adanya (sebagai kartu arsip bila tampilannya perlu dibingkai), dan menggambar ulangnya dilarang — menggambar ulang data membuang waktu dan menimbulkan kesalahan faktual. Pelajaran St. Helens: citra seismograf digambar ulang menjadi ilustrasi yang salah, padahal artefak aslinya tersedia dan lebih benar.
- **Beat berbentuk lokasi: peta adalah bawaan pertama.** Bila isi shot adalah lokasi — di mana sesuatu berada, menyebar, atau bergerak — dan peta bisa menyampaikannya, yang dicari/dibuat pertama adalah peta, bukan foto atau ilustrasi lokasi itu. Foto lokasi hanya dipilih bila peta tidak bisa membawa klaim narasinya, dan alasannya dicatat. **Pengecualian format map-timeline:** untuk gambar panel, butir ini diganti §14 — foto lokasi modern yang merusak satu gaya tidak dipilih sebagai gambar panel.
- **Standar eksekusi PETA (bila peta dibuat, bukan ditemukan)** (efisiensi C9/EC-1, 2026-12-03). Peta yang *dibuat* memenuhi kelas PETA hanya bila memenuhi standar PETA (+PETA-GERAK) di story-and-shots mode-dokumenter; aturan keras: hanya dari data geo asli + baris sumber. Peta *temuan* diperlakukan seperti still arsip (lisensi per berkas).

**Rute REKONSTRUKSI — rute bernama untuk kejadian yang dibangun ulang** (rekonstruksi v1, 2026-12-03). Lahir dari temuan A1 kritik gabungan tiga kacamata: film Juliane-Fern kita **nol rekonstruksi** padahal kanal acuannya (Fern) bertumpu pada rekonstruksi 3D sinematik — akarnya, rantai kita tidak punya rute bernama untuk membangun ulang kejadian, jadi beat klimaks selalu jatuh ke still diam atau stok generik.

- **Posisi: bukan kelas baru.** Kosakata kelas di atas tidak berubah (sembilan kelas terkunci). REKONSTRUKSI adalah **rute pengisian bernama** untuk shot yang isinya kejadian/mekanisme/ruang yang harus *dibangun ulang* karena rekaman aslinya tidak ada, tidak terjangkau, atau tidak sah dipakai. Ia diisi oleh dua mesin dengan posisi berbeda terhadap kelas:
  - **PARALLAX-2.5D** — mesin untuk **bahan datar** (foto, ilustrasi, dokumen bergambar). Kelas shot-nya tetap kelas still-nya (ARSIP-STILL / ILUSTRASI-GENERATE); rekonstruksi hidup sebagai perlakuan geraknya (`gerak=parallax` di rencana). Bahan dasarnya dicari dan digerbangi skill ini persis seperti still biasa — lisensi per berkas (§4.2), lantai resolusi (§5.1) — **ditambah syarat ruang gerak: still untuk parallax wajib beresolusi ≥ 1,15× luas tampilnya**, karena push-in dan geser lapis memangkas tepi; still pas-pasan untuk frame penuh gugur untuk rute ini (turun peringkat, dicatat). Pemisahan lapis dan geraknya adalah produksi (video-creator Lane A §5a).
  - **THREEJS-3D** — mesin untuk **adegan ruang/aksi**. Shot-nya berkelas **ANIMASI** dengan `rute: buat`. Tidak ada berkas yang dicari untuk shot-nya sendiri; yang dicari skill ini adalah **bahan acuan pemodelan** — foto tempat/kendaraan/objek aslinya untuk menjaga akurasi model — dan bahan acuan itu berstatus **REFERENSI** (§9): digerbangi lisensi untuk *dilihat*, tidak tampil di video, tidak masuk paket aset. Bila acuan tidak ada atau tidak lolos, kekurangan akurasi model dicatat di laporan celah; unsur yang mengklaim fakta (varian kendaraan, tata ruang, arah geografi) **tidak dimodelkan dari ingatan**.
- **Aturan pemilihan mesin (dari bentuk beat, diputuskan di rencana — story-and-shots mode-dokumenter):**
  - Bahan datar yang sah sudah ada dan kamera hanya perlu mendekat/menggeser di atasnya → **PARALLAX-2.5D**.
  - Kejadian/mekanisme terjadi *di dalam ruang* — kamera harus bergerak menembus atau mengitari, objek harus berakting (bagian bergerak, pintu membuka, figur berpindah tempat), atau sudut pandang harus berubah selama shot → **THREEJS-3D**. Memakai parallax untuk kebutuhan ini **dilarang** (larangan kerasnya tertulis di video-creator Lane A §5a dan di mode-dokumenter).
  - Beat DATA / DOKUMEN → **tidak pernah** rekonstruksi: artefak dan dokumen asli dipakai apa adanya (aturan artefak data di atas mengalahkan rute ini).
  - Tokoh nyata sebagai subjek → figur rekonstruksi **tanpa wajah atau siluet** (selaras Standar eksekusi ILUSTRASI di story-and-shots); rekonstruksi tidak pernah mengklaim sebagai rekaman orang itu.
- **Syarat bukti visual rute ini:** (a) shot dinyatakan di `shot_plan.json` beserta mesinnya (bidang `rekonstruksi`, story-and-shots mode-dokumenter); (b) **label kejujuran medium wajib** — rekonstruksi tidak pernah menyamar sebagai rekaman asli; label layar `REKONSTRUKSI` dipasang produksi dan pengungkapannya mengikuti aturan proyek pemakai, sejajar perlakuan generate AI anak tangga 5; (c) loop QC still sebelum animasi/render penuh dilewati di produksi; (d) gerbang relevansi manusia §1.4 berlaku utuh — `bukti_terlihat` untuk shot rekonstruksi diisi sesudah hasil rekonstruksinya benar-benar dilihat, bukan dari niatnya.
- **Posisi di tangga celah (§6):** shot THREEJS-3D adalah bentuk bernama dari anak tangga 4 (buatan sendiri) — ia tidak melompati anak tangga 1–3, dan keputusan memakai rute ini + mesinnya ditulis di laporan celah seperti strategi lain. Untuk PARALLAX-2.5D, bahan dasarnya menaiki tangga seperti still biasa; perlakuan parallax-nya diputuskan di rencana, bukan strategi celah.

**Gerbang 1:** setiap shot punya set kandidat berperingkat + terpilih + cadangan (atau catatan pasokan), dan keputusan medium tertulis.

## 4. Tahap 2 — Pencarian & verifikasi

Peta sumber lengkap ada di `references/peta-sumber.md` — per sumber: kekuatan subjek, lisensi lazim, rute akses, jebakan. Tahap ini adalah kerajinan menjalankan peta itu.

### 4.1 Formulasi query

- **Sinonim subjek:** nama resmi + nama populer + nama era ("LANSA" + "Líneas Aéreas Nacionales"; "Lockheed L-188 Electra" + "Electra turboprop").
- **Istilah era:** tahun/rentang eksplisit di query ("1971", "1970s", "Peru 1971") menyaring arsip jauh lebih baik daripada nama subjek saja.
- **Varian bahasa:** EN sebagai bahasa utama arsip, ID untuk subjek Indonesia, dan bahasa setempat untuk subjek lokal (Peru → ES: "Pucallpa", "aeropuerto", "selva"). Nama tempat dieja persis ejaan setempat — jebakan nama mirip (kota/lokasi lain bernama sama di negara lain) disaring lewat cek §4.3.
- **Jalur kategori:** di Commons, hasil cari terbaik sering datang dari menelusuri **kategori** dan subkategorinya, bukan dari kotak pencarian; satu berkas bagus membuka kategori berisi berkas se-zaman dari pengunggah yang sama.
- **Query stok 4 dimensi** (serapan find-footage, §11): untuk sumber stok, rumuskan query dari subjek · gaya (sinematik, aerial, close-up, timelapse…) · orientasi (sesuai format proyek) · mood — dan minta hasil dalam set kecil per putaran (mis. 5) supaya setiap putaran benar-benar ditinjau, bukan ditumpuk. Lantai ukuran API dipakai sebagai saringan awal (video minimal setara Full HD; foto ukuran besar) sebelum kandidat masuk peringkat §3.2.
- **Sintaks query Internet Archive** (saduran skill `ia`, §11): pencarian IA memakai field ala Lucene — `subject:"…"`, `collection:<nama>`, `creator:"…"`, `mediatype:movies|image`, rentang `date:[1971-01-01 TO 1971-12-31]`, digabung AND/OR/NOT. Untuk API `advancedsearch.php`, minta field secara eksplisit lewat `fl[]` (identifier, title, creator, date, licenseurl, downloads) dan ingat pelajaran terukurnya: field metadata yang terisi **tidak sama dengan** field yang berkualitas — verifikasi §4.2–§4.3 tetap yang memutuskan.
- Setiap query yang menghasilkan kandidat dicatat ringkas (sumber + kata kunci) di dokumen keluaran — pencarian yang tidak tercatat tidak bisa diaudit atau diulang.

### 4.2 Verifikasi lisensi — di halaman berkas, selalu

1. Buka **halaman berkas** kandidat. Baca blok lisensinya persis: nama + versi (CC BY-SA **2.0** ≠ 4.0 — untuk daftar putih K9, 2.0 gugur), nama pemegang hak, syarat atribusi.
2. Catat `halaman_lisensi_url` + `tanggal_baca_lisensi` pada hari unduh. Lisensi stok bisa berubah; lisensi dibaca ulang pada hari unduh, bukan dari ingatan atau dari kunjungan proyek sebelumnya.
3. Cuplikan hasil pencarian (termasuk label lisensi di grid hasil) **bukan** bukti — ia hanya penunjuk ke halaman berkas.
4. Berkas tanpa pernyataan lisensi yang bisa ditunjuk = lisensi tidak jelas = **gugur untuk produksi** (daftar hitam K9: hak cipta penuh/tidak jelas/tidak diketahui).

**Lapisan kedua — hak-pakai saduran (§13).** Verifikasi di bab ini membuktikan lisensi berkas yang dipilih. Pola memakai materi pihak lain yang tidak atau belum berlisensi — kutipan pers, halaman koran, klip berita, footage amatir/UGC, arsip agensi — dinilai terpisah di §13: **sah menurut hukum** dan **aman dari klaim platform** adalah dua uji berbeda, dan aset harus lulus keduanya. §13 menambah lapisan itu; ia tidak mengubah daftar putih proyek maupun aturan bab ini.

### 4.3 Cek silang label subjek

Label berkas di arsip bisa salah — oleh pengunggah, oleh pewaris metadata, oleh penerjemah otomatis. Untuk kandidat terpilih:

- Buka berkas pada ukuran penuh; cocokkan isi gambar dengan deskripsi halaman (subjek, tempat, tanggal, penangkap gambar).
- Cocokkan **varian yang membedakan** dengan lembar fakta proyek: corak pesawat, seragam, papan nama/aksara di gambar, geografi (vegetasi, arsitektur, sisi jalan). Beda varian yang material = turun peringkat atau gugur (§5), atau terpilih-dengan-catatan seperti kasus Electra FAA — dengan syarat narasi tidak mengklaim varian yang tidak ada.
- **Jebakan nama tempat/orang:** nama yang sama untuk tempat berbeda (kabupaten/kota kembar lintas negara), orang bernama sama beda era. Tanggal berkas dan konteks kategori adalah penyaringnya.
- **Kecurigaan arsip palsu:** foto "arsip" yang ternyata hasil generate AI (anatomi/teks latar mustahil, gaya terlalu bersih untuk era yang diklaim, pengunggah massal tanpa provenance) — perlakukan sebagai §5 kode AIP; provenance pengunggah dan riwayat berkas adalah buktinya.

**Gerbang 2:** setiap kandidat terpilih + cadangan sudah diverifikasi lisensinya di halaman berkas dan lolos cek silang subjek; yang gugur masuk tabel penolakan (§5.3).

## 5. Tahap 3 — Lantai kualitas & taksonomi penolakan

### 5.1 Lantai resolusi

- **Frame penuh 1920×1080:** still terpilih minimal **1920 px di sisi lebar** (atau 1080 px di sisi tinggi untuk potret yang memang mengisi frame) — di bawah itu berkas ditandai `di_bawah_lantai: true` + catatan risiko upscale (lunak, artefak) di dokumen keluaran. Berkas di bawah lantai hanya boleh TERPILIH lewat keputusan yang terlihat: tidak ada padanan di atas lantai di semua sumber peta + alasannya tertulis. Pelajaran Juliane: foto jalan Lima 1970 (PD, 706×528) tetap dipakai dan memang tampil lunak — dengan skill ini keputusan itu diambil di sini, tertulis, sebelum produksi — bukan ditemukan sesudah render.
- **Klip video:** minimal 1080p untuk frame penuh; klip di bawahnya sama perlakuannya dengan still di bawah lantai. Durasi klip sumber ≥ durasi shot yang ditutupnya (atau strategi potongnya dicatat).
- **Sisipan/panel sebagian frame:** lantai diskalakan proporsional terhadap luas tampilnya, dicatat per berkas.
- **Format map-timeline:** lantai gambar panel = lebar **≥1.280 px** (§14) — menggantikan lantai 1.920 px frame penuh di atas, karena tidak ada gambar panel full-screen di format ini.

### 5.2 Taksonomi penolakan

Setiap kandidat yang gugur dicatat dengan satu kode:

| Kode | Sebab | Contoh nyata |
|---|---|---|
| `LIS` | Lisensi di luar daftar putih proyek (NC/ND, tidak jelas, GFDL untuk K9, versi tak tercantum) | Foto Juliane di Commons (CC BY-SA 2.0, daftar putih K9 hanya SA 4.0/3.0); foto LANSA Electra (GFDL 1.2) |
| `RES` | Resolusi di bawah lantai §5.1 tanpa keputusan terlihat | Foto 706×528 untuk frame penuh |
| `ERA` | Era/varian salah secara material (corak, seragam, model, geografi) | Electra bukan corak LANSA — untuk shot yang menuntut corak itu |
| `SUB` | Subjek salah label / bukan subjek shot | Berkas berjudul tempat X, isinya tempat kembarannya |
| `WM` | Watermark / pratinjau berbayar / stempel agensi | Hasil stok premium tanpa lisensi |
| `AIP` | "Arsip palsu" bergaya AI — generate menyamar rekaman era | Foto "1971" hasil AI diunggah sebagai arsip |
| `DUP` | Duplikat berkas yang sudah terpilih (sha256 sama) | Unggahan ulang berkas yang sama |
| `ULG` | Berkas yang sama (sha) atau hampir sama (dhash Hamming <6) sudah terpilih untuk 2 shot di produksi ini (perbaikan C3/A5, 2026-12-03) | Kartu karakter / foto gerbong yang sama dipilih untuk shot ketiga — Peraliya 3×, Juliane-Fern 6 klip stok + 1 foto 3× |

**Anggaran tampil aset (perbaikan C3/A5, 2026-12-03).** Ledger/pemilihan mencatat per aset `tampil_di: [ID shot]`. Satu aset (sha sama, atau hampir sama: dhash Hamming <6) boleh tampil di **paling banyak 2 shot** per produksi; kandidat yang akan menjadi tampil ke-3 ditolak dengan `ULG`. Tampil ke-3 dan seterusnya hanya sah bila shot itu memakai crop/detail yang jelas berbeda (`crop_detail` tertulis) **dan** membawa klaim narasi berbeda — pengecualian ini ditulis di ledger/`production.json`. Perangkat berulang yang disengaja dan terdaftar di shot_plan (mis. garis waktu progres) dikecualikan karena sudah terdaftar. Status G-FOOTAGE melaporkan aset dengan ≥3 tampil beserta pengecualian tertulisnya. `ULG` melengkapi `DUP` (yang hanya membandingkan sha antar-kandidat); jaga tiga penjaga (rencana, sourcing, perakitan) — jangan digabung. Dihitung dengan potongan python pendek (foto: PIL; klip: ambil satu frame dengan `ffmpeg -ss 1 -i klip.mp4 -frames:v 1 f.png` lalu dhash yang sama; `imagehash` tidak terpasang di mesin ini, jadi dhash ditulis dengan PIL+numpy):

```python
from PIL import Image; import numpy as np
def dhash(path, n=8):
    g = np.asarray(Image.open(path).convert("L").resize((n+1, n), Image.LANCZOS), dtype=int)
    return (g[:, 1:] > g[:, :-1]).flatten()          # 64 bit
ham = lambda a, b: int((a != b).sum())               # ULG bila ham < 6
```

### 5.3 Tabel penolakan

Dokumen keluaran memuat tabel penolakan: kandidat · sumber · kode · alasan satu baris. Tabel ini bukan formalitas — ia bukti bahwa yang terpilih memang menang atas alternatif nyata, dan ia mencegah kandidat gugur yang sama dicari ulang di produksi berikutnya.

**Gerbang 3:** tidak ada berkas terpilih yang melanggar satu pun kode di atas tanpa catatan keputusan yang terlihat user.

## 6. Tahap 4 — Tangga strategi celah

Shot yang set kandidatnya kosong atau seluruhnya gugur adalah **celah**. Celah ditutup dengan menaiki tangga ini **berurutan**, dan anak tangga yang dipakai + alasannya ditulis di laporan celah. Untuk gambar panel format map-timeline, tangga ini diganti urutan §5 map-timeline — lihat §14:

1. **Arsip lain** — perluas pencarian: sumber lain di peta, kategori tetangga, varian bahasa/query lain (§4.1). Anak tangga ini wajib benar-benar dijalankan sebelum naik.
2. **Stok** — padanan stok gratis (foto/video) untuk subjek generik yang tidak menuntut berkas peristiwa aslinya.
3. **Reframing subjek terkait** — ganti sudut ke subjek yang sah dan tersedia tanpa mengubah makna narasi: tempatnya hari ini, alat sejenis seera dengan catatan varian, detail/bagian dari subjek (bukan keseluruhannya). Reframing yang mengubah klaim narasi **tidak sah** di sini — itu anak tangga 6.
4. **Grafis buatan sendiri** — peta, diagram, kartu, ilustrasi grafis; **wajib berlabel** sesuai aturan proyek (mis. label "ILUSTRASI GRAFIS" seperti praktik Juliane untuk baris kursi di hutan dan sandal). Pelajaran Juliane: grafis darurat di tengah produksi itu sah isinya tetapi salah tempatnya — di skill ini ia keputusan anak tangga 4 yang tertulis, bukan tambalan. Ilustrasi yang dibuat di anak tangga 4/5 wajib memenuhi "Standar eksekusi ILUSTRASI" di story-and-shots `references/mode-dokumenter.md` (kunci gaya, geografi/elemen mustahil, kekhususan, parallax) (perbaikan C6/A1, 2026-12-03). **Rekonstruksi THREEJS-3D adalah bentuk bernama anak tangga ini** untuk kejadian/mekanisme/ruang yang dibangun ulang sebagai adegan 3D (§3.5 Rute REKONSTRUKSI) (rekonstruksi v1, 2026-12-03).
5. **Generate AI** — mengikuti aturan proyek pemakai (untuk K9: blok `ai` di ledger, keputusan `ai.realistis` oleh manusia, label layar + pengungkapan YouTube bila realistis; wajah/tubuh orang nyata realistis = risiko tertinggi, hindari). Berkas AI tidak pernah menyamar sebagai arsip (bandingkan kode `AIP` — yang dilarang adalah penyamarannya, bukan AI-nya).
6. **Usulan ubah/hapus shot** — dikembalikan ke pemilik naskah/produksi sebagai usulan tertulis (shot diganti niat visualnya, digabung, atau dihapus). Keputusan di anak tangga ini **bukan milik skill ini** — skill hanya mengusulkan dengan bukti celahnya.

**Gerbang 4 (menyatu dengan G-FOOTAGE §1.4):** setiap celah punya anak tangga + alasan tertulis; laporan celah adalah bagian dokumen keluaran yang dibaca user sebelum produksi dibuka.

## 7. Tahap 5 — Pengemasan & format keluaran

### 7.1 Dokumen `footage-<slug>.md`

Satu dokumen per produksi, susunannya:

```
# Footage: <judul produksi>
Proyek pemakai: <K9 / stickman / …> · Daftar putih: <rujukan> · Format: <1920×1080, …>
Daftar shot sumber: <nama berkas + status TERKUNCI>

## Keputusan per shot
| Shot | Spesifikasi cari | Klaim narasi | Bukti terlihat | Medium | Kandidat (peringkat) | Terpilih | Cadangan | Berkas | Lisensi |
|---|---|---|---|---|---|---|---|---|---|---|
| S06 | potret subjek di lokasi X, 2004 | "…" (kalimat narasi yang dilayani shot) | … (yang terlihat di gambar terpilih dan membuktikan klaim) | diam | 3 | … | … | S06__….jpg | CC BY-SA 3.0 |

## Penolakan
| Kandidat | Sumber | Kode | Alasan |
|---|---|---|---|

## Laporan celah
| Shot | Anak tangga | Strategi | Alasan |
|---|---|---|---|

## Status gerbang
G-FOOTAGE: LOLOS / LOLOS DENGAN CELAH (n) / BELUM — <catatan>
Relevansi per shot (klaim_narasi ↔ bukti_terlihat) diperiksa & ditandatangani: <nama/peran> — <tanggal>
Aset tampil ≥3 (anggaran tampil, perbaikan C3/A5, 2026-12-03): <aset → shot-shot + crop_detail & klaim berbeda / "tidak ada">
```

Dua kolom relevansi di tabel keputusan bersifat **wajib per shot** (gerbang relevansi §1.4): `klaim_narasi` adalah kalimat narasi yang dilayani shot itu — diambil dari naskah terkunci atau dari bidang `klaim_narasi` spesifikasi Lapis K bila dilampirkan — dan `bukti_terlihat` adalah pengamatan manusia atas berkas terpilih: unsur gambar yang membuat klaim itu benar di layar (subjek, tindakan, tempat, angka pada diagram). Baris dengan salah satu kolom kosong tidak boleh dihitung TERISI; ia masuk laporan celah sebagai celah relevansi dengan strategi "menunggu pemeriksaan manusia", dan baris tanda tangan di status gerbang adalah bukti pemeriksaan itu terjadi. Untuk shot ber-rute create (anak tangga 4/5), `bukti_terlihat` diisi sesudah berkas jadinya ada dan dilihat — gerbangnya berlaku sama, waktunya mengikuti ketersediaan gambarnya.

### 7.2 Paket aset

- Folder paket satu per produksi (bawaan: `footage-paket/` di folder proyek, atau langsung folder `aset/` produksi pemakai bila produksinya sudah ada) — isinya hanya berkas **terpilih + cadangan**; berkas kandidat yang gugur tidak ikut (jejaknya cukup di tabel penolakan).
- **Brief create yang diteruskan (dari spesifikasi Lapis K, §1.4):** shot ber-rute BUAT prosedural / GENERATE AI / ANIMATE kode tidak punya berkas aset di paket; bidang `brief_create` spesifikasinya disalin **utuh** ke dokumen keluaran (§7.1) pada baris shot itu, supaya `video-creator` menerimanya dari paket yang sama dan tidak perlu membuka berkas analyzer sendiri.
- **Nama berkas sistematis:** `<ID-shot>__<slug-deskriptif>.<ext>` (mis. `S06__panguana-2004.jpg`, `S24__electra-faa-pd.jpg`); cadangan memakai akhiran `__cadangan`. Nama berkas = nilai `berkas` di metadata ledger — tidak diganti sesudah serah terima.
- Setiap berkas dihitung **sha256** pada saat pengemasan; sha dicatat di metadata dan tidak berubah sesudahnya (berkas yang berubah = berkas baru, dicari ulang gerbangnya).
- **Rendisi terdekat, bukan selalu original** (serapan find-footage): bila sumber menyediakan beberapa rendisi/ukuran, unduh rendisi yang resolusinya terdekat di atas kebutuhan tampil shot-nya — original raksasa diunduh hanya bila shot memang menuntutnya (frame penuh + ruang gerak produksi). Resolusi berkas yang dicatat tetap resolusi rendisi yang benar-benar diunduh.
- **Sidecar lisensi per berkas** (saduran stock-footage-sourcer): selain entri ledger terpusat (§7.3), setiap berkas boleh disertai berkas pendamping `<nama-berkas>.lisensi.json` berisi sumber, lisensi, URL asal, halaman lisensi, dan atribusi — jejak kertas yang menempel ke berkasnya bila paket berpindah folder atau dipakai ulang produksi lain dan ledger terpusatnya tertinggal.
- **Indeks paket `indeks-aset.md`** (serapan Melvynx): satu baris per berkas dalam paket — ID shot · nama berkas · subjek satu frasa · medium · durasi/orientasi (dari ffprobe, untuk klip) · lisensi · dipakai-di. Indeks ini yang dibaca agen produksi untuk menemukan aset tanpa membuka berkas satu per satu, dan kolom dipakai-di yang terus diisi adalah bahan pakai-ulang antar-produksi (pola yang terbukti pada Juliane Fern, lihat registry). Untuk klip, indeks juga memuat **tag isi** (judul, deskripsi, mood, kata kunci — ditulis dari contact sheet §3.4, bukan dari nama berkas) dan, untuk klip yang jauh lebih panjang dari shot-nya, **rentang momen terbaik** dalam detik (saduran watchgabe) supaya produksi memotong dari rentang yang sudah dinilai, bukan menebak.
- Berkas di dalam paket tidak diubah isinya sesudah pengemasan (tidak di-encode ulang, tidak dipangkas di skill ini) — pemotongan dan perlakuan adalah tahap produksi; sha256 di atas adalah jaminannya.

### 7.3 Metadata siap-ledger

Satu entri JSON per berkas, persis format `aset_ledger.json` clipper K9 (§8 dokumen K9) — produksi menyalin entri ini, bukan mengetik ulang:

| Kunci | Isi dari skill ini |
|---|---|
| `id`, `jenis` (`still`/`clip`) | id aset + jenis berkas |
| `berkas` | nama berkas §7.2, relatif ke folder aset produksi |
| `sumber_kelas` | `publik_arsip` / `cc` / `stock_gratis` / `buatan_sendiri` / `ai` (kelas sumber sah K9 §4) |
| `sumber_url`, `halaman_lisensi_url`, `tanggal_baca_lisensi` | dari verifikasi §4.2 |
| `lisensi` | string persis daftar putih (mis. `CC-BY-SA-3.0`, `PD-US-Gov`, `buatan-sendiri`) — string yang tidak persis pernah menggagalkan G-LISENSI Juliane-Fern pada putaran pertama; samakan ejaannya dengan ledger proyek |
| `pembuat`, `atribusi_teks` | teks atribusi persis dari halaman berkas, siap diekspor produksi ke deskripsi video |
| `sha256` | dari §7.2 |
| `tampil_di` (perbaikan C3/A5, 2026-12-03) | daftar ID shot tempat aset ini dipakai (anggaran tampil ≤2; ≥3 butuh `crop_detail` + klaim berbeda, tertulis) |
| `ai.*` (bila anak tangga 5) | `ai_generated: true` + `tool`, `tanggal`, `prompt_ref`; `ai.realistis` dan `ai.label_layar` **dikosongkan untuk diputuskan manusia** di gerbang lisensi produksi — skill ini tidak mengisi keputusan manusia itu (pengecualian: format map-timeline, `ai.label_layar` diisi `"AI generated"` sejak serah terima, §14) |

**Gerbang 5:** paket + dokumen + metadata konsisten satu sama lain (nama berkas, sha, lisensi) — ketidakcocokan diperbaiki di skill ini, bukan ditemukan produksi.

## 8. Antarmuka

Masukan skill ini:

- **Dari skill naskah** (`script-forge` / tahap naskah produksi): naskah TERKUNCI atau scene plan — sumber daftar shot §2.
- **Dari `video-analyzer`:** berkas `spesifikasi-sumber.json` Lapis K (`keputusan_sumber.py`) dari bedah video acuan — saran rute + `ciri_spesifikasi` + `toleransi` per shot, dan bidang `brief_create` untuk shot ber-rute create. Cara melampirkan dan memperlakukannya: §1.4.
- **Dari proyek pemakai:** daftar putih lisensi + spesifikasi format + lembar fakta subjek (§1.1).

Keluaran skill ini menjadi masukan bagi:

- **Tahap produksi** (clipper K9, stickman, lainnya): paket aset (§7.2) untuk folder aset produksi + entri metadata (§7.3) untuk ledger — produksi mengisi kolom produksinya sendiri (`aset` di shot_plan, `narasi_menambah`, label layar) di atas berkas yang sudah terbukti.
- **Gerbang lisensi produksi** (G-LISENSI clipper): ledger yang isinya sudah diverifikasi per berkas sejak dari skill ini.
- **User:** dokumen `footage-<slug>.md` (§7.1) — tempat keputusan celah dan grid hero dibaca dan disahkan sebelum produksi.

Yang **bukan** urusan skill ini: menulis/mengubah naskah (anak tangga 6 hanya mengusulkan), merakit dan me-render video, memutuskan pengungkapan AI final (keputusan manusia di produksi), dan mengunduh footage untuk ditonton/dipelajari (§9).

## 9. Referensi vs produksi — pemisahan tegas

| | Footage REFERENSI | Footage PRODUKSI |
|---|---|---|
| Tujuan | Studi gaya, komposisi, gerak (mis. mempelajari video Fern) | Masuk ke video yang diterbitkan |
| Sumber | Apa pun yang bisa ditonton, termasuk YouTube/Invidious | Hanya yang lolos daftar putih + verifikasi §4.2 |
| Lisensi | Tidak digerbangi (tidak diterbitkan ulang) | Gerbang penuh skill ini |
| Folder | Folder studi/referensi proyek, terpisah fisik | Paket aset §7.2 |
| Cara ambil | Tautan/tangkapan layar studi; unduhan studi ditandai REFERENSI | Unduh berkas penuh + sha256 + metadata |

Mencampur keduanya — memakai berkas studi sebagai aset, atau menyimpan aset produksi di folder studi — adalah pelanggaran skill. YouTube/Invidious secara khusus: sah sebagai jendela studi, **bukan** sumber footage produksi (hak cipta + domainnya di daftar hitam K9).

## 10. Yang dilarang

1. **Mengunduh dari sumber tanpa lisensi jelas untuk produksi** — termasuk arsip pers (AP/Reuters/Getty dan sejenisnya) yang fotonya umumnya **bukan** bebas pakai, dan klip kreator lain/film/TV/trailer (daftar hitam K9 §4 berlaku utuh untuk konsumen K9).
2. **Memakai cuplikan lisensi dari hasil pencarian** tanpa membuka halaman berkas (§4.2) — label di grid hasil bukan bukti lisensi.
3. **Menaikkan resolusi berkas kecil lalu melaporkannya sebagai kualitas asli** — upscale boleh sebagai perlakuan produksi, tetapi status berkas di dokumen tetap resolusi aslinya (§5.1).
4. **Memakai yt-dlp atau pengunduh sejenis untuk footage produksi** — dari platform mana pun. (Unduhan studi gaya adalah wilayah §9 dengan aturannya sendiri dan tidak pernah menyeberang ke produksi.)
5. **Substitusi diam-diam** — mengganti berkas terpilih, menurunkan lantai, atau menutup celah tanpa mencatatnya di dokumen keluaran; dan membuka produksi di atas status G-FOOTAGE BELUM (§1.4).
6. **Mengarang metadata** — atribusi, pembuat, tanggal baca lisensi, atau sha256 yang tidak berasal dari berkas dan halaman berkasnya.
7. **Menyalin daftar putih/format saingan** — daftar putih dan format ledger adalah milik proyek pemakai (K9 §4/§8); skill ini mengkonsumsinya, tidak menerbitkannya ulang sebagai versi sendiri.
8. **Unduh massal/scraping** yang melanggar ketentuan sumber — unduh per berkas dengan provenance tercatat, mengikuti batas dan ketentuan tiap sumber di peta.
9. **Mengisi slot dengan kandidat tangensial** (saduran stock-footage-sourcer) — bila tidak ada kandidat yang benar-benar cocok dari sumber berlisensi, jawabannya adalah celah yang dilaporkan (§6), bukan berkas yang "lumayan mirip" dipaksakan masuk. Slot yang terisi salah lebih buruk daripada slot yang jujur kosong.
10. **Mengabaikan etika akses sumber** (serapan fuzheado IA): permintaan otomatis ke arsip memakai User-Agent deskriptif dan pacing yang wajar; batas laju dan sinyal 429/Retry-After sumber dipatuhi, bukan diakali. Sumber yang diblokir karena perilaku agen adalah sumber yang hilang untuk semua produksi berikutnya.
11. **Fallback berbayar tanpa keputusan user** (saduran stock-footage-sourcer): sumber stok berbayar hanya dipakai bila kredensialnya milik user sendiri dan sudah terkonfigurasi, dan pemakaiannya untuk produksi itu diputuskan user — skill tidak mendaftarkan akun berbayar atas nama siapa pun.

## 11. Sumber, rujukan, dan registry

- **Doktrin lisensi + format ledger (milik proyek pemakai, dirujuk penuh):** `references/K9-edutainment.md` di skill `clipper-ultimate` — daftar putih/hitam §4, pengungkapan AI §6, format ledger §8, gerbang §14. Skill ini menyuapi §4 dan §8 itu; ia tidak mengubahnya.
- **Pola struktur skill:** `pencipta-bgm-sfx` — analog audio dari skill ini (tahap bergerbang, jalur pilih-dulu, registry pelajaran kasus). Kedua skill berbagi doktrin: gerbang mengalahkan selera, keputusan tercatat, telinga/mata user gerbang terakhir.
- **Peta sumber:** `references/peta-sumber.md` — sumber per jenis subjek dengan rute akses dan jebakannya.
- **Registry sumber terbukti:** `references/sumber-terbukti.md` — hanya sumber yang benar-benar pernah mengantarkan aset lolos gerbang yang boleh masuk; entri awalnya adalah pelajaran nyata dua produksi Juliane.
- **Doktrin hak-pakai saduran:** §13 di skill ini + `references/hak-cipta-saduran.md` — ditanam dari riset hak cipta tiga putaran 2026-12-04 (perintah Owner). §13 adalah lapisan hak-pakai di samping daftar putih proyek pemakai: daftar putih (§4 di atas, milik proyek) tetap yang berlaku untuk lisensi berkas; §13 menilai pola pakai materi pihak lain dan kelas sumber yang tidak diatur daftar putih.
- **Donor open-source (diserap/disadur 2026-12-02, perintah user; dokumen riset: `workspace/riset-video-creator/kandidat-footage-finder.md`):**
  - **Melvynx/video-agent-skills — broll** (MIT — DISERAP): disiplin pustaka aset — contact sheet 6 frame per klip (§3.4), indeks satu-baris-per-berkas + metadata teknis ffprobe + tagging isi + kolom dipakai-di (§7.2).
  - **DojoCodingLabs/remotion-superpowers — find-footage** (MIT — DISERAP): query stok 4 dimensi + set hasil kecil per putaran + lantai ukuran API (§4.1), rendisi terdekat ke kebutuhan tampil (§7.2).
  - **fuzheado/Internet-Archive-AI-Skills — internet-archive-api** (MIT — DISERAP): pola field `advancedsearch.php` per mediatype + peringatan field-terisi ≠ berkualitas (§4.1), User-Agent deskriptif + disiplin rate limit (§10 butir 10).
  - **hsassman/hyperframes-skills — stock-footage-sourcer** (tanpa lisensi — DISADUR, metode ditulis ulang, nol salinan): sidecar lisensi per berkas (§7.2), larangan mengisi slot tangensial (§10 butir 9), fallback berbayar hanya berkredensial user (§10 butir 11); tangga prioritas stoknya menyatu dengan urutan peta sumber kami, bukan menggantikannya.
  - **brewsterkahle/internet-archive-skills — ia** (AGPL-3.0 — DISADUR metode saja): sintaks query field IA (§4.1). Instruksi pemasangan alat di dalam repo donor dicatat di dokumen riset dan tidak diikuti.
  - **watchgabe/claude-broll-library** (tanpa lisensi — DISADUR satu gagasan): rentang momen terbaik per klip panjang di indeks paket (§7.2).
  - Status serapan: metode-metode ini memperkaya tahap yang ada; tidak satu pun mengubah gerbang, daftar putih, atau format ledger — dan serapan **bukan** validasi (status [T] skill tidak berubah oleh serapan).

## 12. Kasus nyata — dua produksi Juliane (bukti kebutuhan, bukan validasi) (efisiensi C9/EC-7, 2026-12-03)

Skill ini belum pernah menjalankan satu produksi pun; dua produksi Juliane (v2, 2026-12-01; versi Fern, 2026-12-02) adalah alasan ia ada dan pembanding saat pemakaian pertamanya dinilai. Kegagalannya: lisensi ditarik sesudah terlanjur dipilih (CC BY-SA 2.0, GFDL — kini §4.2), foto di bawah lantai (706×528 — kini §5.1), foto subjek gugur total dan grafis darurat di tengah produksi (kini §6 anak tangga 3-4), varian salah (corak LANSA — kini §4.3). Vonis user: **naskah bagus, pemilihan footage kurang bagus** — perbaikannya adalah tahap, bukan nasihat.
Rincian kasus dan pelajaran per sumber: `references/sumber-terbukti.md` (termasuk pemakaian ulang paket aset byte-identik, sha256 ledger sama).

## 13. Hak-pakai saduran — hak cipta materi pihak lain (ditanam 2026-12-04, perintah Owner)

Bab ini ditanam dari riset hak cipta tiga putaran (4 Desember 2026): `workspace/riset-hak-cipta-saduran-20261204.md` (kerangka UU 28/2014 + matriks + aturan pakai v1), `workspace/riset-hak-cipta-lanjutan-20261204.md` (internasional + playbook v2 + mitos yang ditolak), `workspace/riset-hak-cipta-operasional-20261204.md` (putusan operasional + rute per jenis + jalur UGC + rute tertutup). Pendalaman — peta yurisdiksi dan masa berlaku, kategori praktik industri, rute arsip & lisensi, rute tertutup, respons insiden — ada di `references/hak-cipta-saduran.md`.

**Posisi bab ini.** Bab ini adalah **lapisan hak-pakai di samping** lapisan lisensi-berkas yang sudah ada: §4.2 membuktikan lisensi berkas yang dipilih terhadap daftar putih proyek, dan daftar putih itu tetap berlaku utuh. Bab ini menilai pertanyaan yang berbeda — *pola memakai* materi pihak lain yang tidak atau belum berlisensi (kutipan, halaman koran, klip berita, footage amatir) dan kelas sumber yang tidak diatur daftar putih (agensi pers, agensi UGC, arsip berita, pemerintah asing). Ia tidak melonggarkan satu pun gerbang yang ada: aset yang gugur di §4.2/§5 tetap gugur, dan aset yang lolos §13 tetap wajib lolos gerbang G-FOOTAGE, verifikasi per berkas, dan gerbang relevansi §1.4.

> **Penafian.** Bab ini panduan risiko produksi internal — **bukan nasihat hukum formal** dan bukan pengganti konsultasi advokat/praktisi HKI. Untuk aset bernilai tinggi, sengketa nyata, atau pola di luar yang dibahas di sini: telaah ulang tiga laporan riset di atas dan konsultasikan kasusnya secara khusus sebelum rilis.

### 13.1 Prinsip dua lapis: sah menurut hukum ≠ aman dari klaim platform

Setiap aset pihak lain dinilai pada **dua uji yang terpisah**, dan harus lulus keduanya:

1. **Sah menurut hukum?** — ada dasar undang-undang/putusan yang nyata untuk pola pakai ini.
2. **Aman dari klaim platform?** — Content ID, klaim manual, dan teguran YouTube dapat tetap datang *walaupun* pemakaian kita sah; klaim bukan teguran, tetapi sengketa tanpa dasar tertulis dapat naik menjadi teguran (3 teguran aktif dalam 90 hari = kanal dapat diterminasi). **Tidak ada jalur — termasuk fair use, izin, dan Creative Commons — yang menjamin bebas klaim** (ditegaskan YouTube sendiri). Untuk produksi berbahasa Inggris/distribusi lebih luas ada lapis ketiga: **diterima praktik industri** (asuransi E&O/broadcaster menuntut *clearance log*; lihat `references/hak-cipta-saduran.md` §A).

Fakta hukum yang mengikat penilaian:

- **Indonesia tidak punya fair use terbuka.** UU No. 28/2014 Bab VI adalah daftar **tertutup** (Pasal 43–49). Jangkar terdekat untuk dokumenter: **Pasal 44 ayat (1) huruf a** (penggunaan untuk pendidikan/penelitian/laporan/kritik/tinjauan — syarat kumulatif: **sumber disebutkan lengkap** + **tidak merugikan kepentingan yang wajar** pemegang hak) dan **Pasal 48** (penggandaan/komunikasi **untuk tujuan informasi** atas artikel yang sudah diumumkan, laporan peristiwa aktual, atau **kutipan singkat** — dengan sumber dan nama pencipta lengkap). Dua jebakan yang menggugurkan: **Pasal 43 huruf d khusus nonkomersial** — kanal monetisasi tidak boleh bersandar padanya; **Pasal 46 hanya kepentingan pribadi** — mengunggah ke publik keluar darinya sepenuhnya.
- **Fakta tidak dilindungi; ekspresi dilindungi.** Ide, temuan, dan data/fakta bebas diceritakan ulang dengan kata-kata sendiri (Pasal 41 UU HC; Konvensi Berne Art. 2(8)). Yang dilindungi adalah ekspresi orang lain tentang fakta itu: teks, foto, footage, tata letak. Foto, potret, karya sinematografi, dan perwajahan karya tulis dilindungi **50 tahun sejak pertama kali diumumkan** (Pasal 59 ayat (1)) — materi 2004 hidup sampai ±2054; hak terkait lembaga penyiaran (20 tahun) yang berakhir untuk siaran 2004 hanyalah lapis tertipis dari tumpukan haknya (`references/hak-cipta-saduran.md` §B).
- **Rezim operatif YouTube adalah hukum AS.** YouTube memproses penghapusan di bawah DMCA untuk semua pengunggah, dan Content ID tidak membaca undang-undang negara mana pun — maka **fair use AS (17 U.S.C. §107) adalah doktrin kerja utama** di platform, apa pun bahasa produksinya; untuk produksi berbahasa Inggris bobotnya penuh. Rancang pemakaian agar lolos di rezim paling ketat di antara pasar utama (AS untuk platform; Inggris/UE untuk pengecualian; Indonesia sebagai tempat produksi).
- **Potret orang yang dikenali adalah lapis tersendiri** (Pasal 12 UU HC): pemakaian komersial atas potret tanpa persetujuan tertulis orang yang dipotret/ahli warisnya dilarang (pidana denda s.d. Rp500 juta, Pasal 115; kaidah MA No. 262 K/Pdt.Sus-HKI/2016). Izin keluarga menutup lapis sosok ini — **bukan** hak atas fotonya; dua lapis, dua izin berbeda. Thumbnail bersifat promosi lebih dekat ke "reklame" daripada isi film — nilai thumbnail sebagai karya promosi tersendiri.
- **Atribusi adalah syarat, bukan pengganti izin.** Di UU HC (Pasal 44/48), Berne Art. 10(3), UE, Kanada, dan Inggris, atribusi lengkap adalah syarat yang menggugurkan bila absen; di AS, memberi kredit tidak mengubah pemakaian non-transformatif menjadi fair use. Menulis "no copyright intended / fair use" di deskripsi **tidak mempunyai kekuatan hukum apa pun**.

### 13.2 Matriks putusan per jenis sumber

Legenda: **YA** = rute sah terbuka, jalankan · **YA-BERSYARAT** = hanya bila semua syarat di barisnya terpenuhi dan terdokumentasi · **PERLU LISENSI** = jangan pakai sebelum lisensi/izin tertulis di tangan · **TIDAK** = jangan pakai dalam pola apa pun di kanal monetisasi.

| Jenis sumber | Putusan | Syarat & catatan kunci |
|---|---|---|
| **Koran — fakta & judul berita** | **YA** | Fakta/data tidak dilindungi (Pasal 41; Berne 2(8)); judul sebagai frasa pendek faktual umumnya bukan ciptaan tersendiri. Ceritakan ulang dengan kata-kata sendiri; sebut nama media + tanggal sebagai atribusi faktual. Perlakuan layarnya: §13.7 butir (a) |
| **Koran — kutipan teks artikel** | **YA-BERSYARAT** | Kutipan **singkat** untuk tujuan informasi/laporan/tinjauan (Pasal 48(a) + 44(1)(a)): sumber + nama pencipta lengkap; jangan mengutip panjang atau menjadikan kutipan pengganti membaca artikel aslinya (uji kepentingan wajar). Patokan porsi internal: §13.5 |
| **Koran — halaman depan sebagai gambar** | **YA-BERSYARAT** | Tampil **2–5 detik** sebagai **artefak yang dibahas** narasi, dengan 6 syarat: (1) durasi singkat, satu halaman per momen, bukan montase dekorasi; (2) narasi/keterangan membahas halaman itu; (3) nama koran + tanggal terbaca di layar atau disebut narasi + atribusi lengkap di deskripsi; (4) tidak dipangkas/diperbesar dengan cara menyiratkan dukungan media itu; (5) **bukan thumbnail**; (6) jangan di-zoom ke foto beritanya (itu mengubahnya menjadi foto pers) + asal salinan dicatat di ledger. Pijakan berlapis: Pasal 48(b) + 44(1)(a) + fair use AS (*Bill Graham Archives* — karya grafis utuh diperkecil sebagai artefak sejarah). Alternatif nol-risiko: reka ulang tipografi judulnya (§13.7 butir (a)) |
| **Koran — halaman depan/potongan sebagai B-roll atau tampil lama** | **TIDAK** | Bukan lagi kutipan yang dibahas; izin penerbit hanya realistis untuk pemakaian besar |
| **Foto pers & agensi (AFP/AP/Reuters/pers lokal)** | **PERLU LISENSI** — tanpa lisensi = **TIDAK** | Foto jurnalistik berhak cipta penuh; tidak ada pengecualian yang menolong satu foto utuh sebagai ilustrasi di kanal komersial (uji kepentingan wajar gugur: foto utuh adalah jantung ekonomi agensi; Inggris s.30(2) mengecualikan foto secara eksplisit). **Jebakan cakupan:** lisensi editorial standar web/cetak sering **mengecualikan broadcast/streaming/VOD/film** — lisensi wajib tertulis mencakup *video daring/YouTube, seluruh dunia, selama video tayang, termasuk monetisasi*. Biaya kualitatif: orde ratusan USD per foto; cakupan video bisa negosiasi langsung. **Contoh putusan (kasus nyata):** foto Karunatilleke (kepala kondektur Samudra Devi) hanya ada di arsip AFP → PERLU LISENSI; jalur yang diambil produksi — kartu nama/kutipan + pendamping visual suasana berlisensi bebas, atau ilustrasi generik tanpa wajah beliau berlabel "AI generated" — adalah pengganti yang sah; izin keluarga hanya menutup lapis Pasal 12 |
| **Foto/video tertanam di artikel berita daring** | **TIDAK** tanpa lisensi | Sama dengan foto pers: artikelnya yang boleh dikutip, fotonya tidak ikut bebas. **Embed resmi ≠ hak mengunduh** — di dalam berkas video yang dirender tidak ada "embed", setiap frame adalah salinan. Tangkapan layar artikel mengikuti logika halaman depan (singkat, dibahas, tidak di-zoom ke fotonya) |
| **Foto/video media sosial (X/Instagram/Threads/Facebook/TikTok)** | **PERLU LISENSI** dari pemilik/pengunggah | Syarat layanan memberi lisensi kepada *platform*, bukan kepada pihak ketiga untuk mengunduh & menerbitkan ulang. Kredit "@username" **bukan** izin. Pengecualian sempit: kutipan singkat yang dibahas bila unggahan itu sendiri adalah beritanya (akun + platform + tanggal disebut; izin tertulis tetap jalur teraman — DM/email izin singkat yang tersimpan). Preseden: kasus *Morel* — AFP/Getty membayar US$1,2 juta atas foto Twitter yang diambil tanpa izin |
| **Klip siaran berita TV (arsip agensi)** | **YA-BERSYARAT** lewat lisensi | Beli dari meja lisensi arsip: **AP Archive** (2 juta+ cerita sejak 1895), **Reuters Connect/Screenocean** (1 juta+ klip, termasuk Visnews), **Getty/ITN** — ketiganya menjual ke produser independen. Ratusan–ribuan USD per klip, negosiasi. Cakupan tertulis wajib: video daring/YouTube, seluruh dunia, selama video tayang, termasuk monetisasi; pastikan rantai hak dibersihkan penjual. Risiko klaim rendah **sesudah** lisensi |
| **Klip berita TV / klip YouTube lisensi standar sebagai bahan gambar** | **TIDAK** sebagai jalur bawaan | Lisensi standar YouTube hanya memberi hak menonton; mengunduh + mengunggah ulang = penggandaan tanpa izin. Kategori risiko Content ID **tertinggi** (stasiun/agensi adalah pendaftar paling aktif). Pengecualian bertahan yang sempit — bukan rute memperoleh: klip ≤ ±10 detik yang **dianalisis sebagai klip itu sendiri** oleh narasi, lolos gerbang pengecualian §13.3, dengan ekspektasi dinyatakan di muka bahwa klaim monetisasi mungkin datang; detik paling ikonik adalah "jantung karya" — paling berisiko, bukan paling aman |
| **Video YouTube berlisensi CC BY** | **YA-BERSYARAT** | (1) Verifikasi lisensi **di halaman video itu sendiri** — filter pencarian CC hanya alat menemukan kandidat, bukan bukti; simpan tangkapan layar bertanggal. (2) Pengunggah harus pemilik asli — label CC dari bukan-pemilik **nol secara hukum**. (3) Periksa isinya: musik/footage pihak ketiga di dalamnya tidak ikut bersih. (4) Atribusi format CC (§13.4) di deskripsi + kredit akhir. (5) Jangan memotong dengan cara menyesatkan isi aslinya (hak moral) |
| **Footage amatir / UGC peristiwa berita** | **YA-BERSYARAT** lewat agensi UGC | Pemiliknya adalah perekamnya. Agensi terverifikasi: **Jukin** (self-serve US$49/149/299 per klip; monetisasi mulai Basic Pro; **editorial saja**; **masa lisensi hanya 1 tahun** — jebakan untuk video evergreen: catat tanggal kedaluwarsa lisensi di ledger), **Newsflare** (rights-managed via akun pembeli, harga per pemakaian), **ViralHog** (meja lisensi per klip), **Storyful** (katalog 35.000+ video + jasa *bespoke clearance* ±US$500/hari, min. 5 hari, hanya biaya pencarian). **Materi pra-era-web (mis. tsunami 2004):** rak self-serve agensi UGC **tidak terbukti ada** (perusahaannya lahir sesudah 2004) — rutenya arsip agensi (baris klip berita di atas), **lisensi langsung dari perekam teridentifikasi** (cetak biru: *Tsunami: Caught on Camera*, Channel 4, 2009 — cek eksklusivitas kontrak lama perekam), jasa clearance, atau footage resmi domain publik (DVIDS) |
| **Stock footage gratis (Pexels/Pixabay/Coverr/Mixkit-Free)** | **YA** | Komersial + monetisasi YouTube boleh menurut lisensi situsnya. Jebakan: (i) dilarang mendistribusikan klip **apa adanya** (*standalone*) — video naratif kita bukan itu; (ii) lisensi menanggung footage-nya, **bukan** orang yang dikenali/logo/merek di dalamnya; (iii) periksa label per klip (Mixkit punya lapis *Restricted* non-komersial; Pixabay memuat unggahan AI berlabel); (iv) simpan bukti unduhan + tanggal — klaim keliru tetap mungkin dan bukti itu amunisi sengketanya. Verifikasi per berkas §4.2 tetap berlaku |
| **Stock footage berbayar (Pond5/Shutterstock/Adobe Stock/dll.)** | **YA** | Beli kelas lisensi yang mencakup YouTube komersial (Pond5 Individual: semua media, seluruh dunia, selamanya; Shutterstock Standard membawa **batas ukuran audiens** — kanal besar naik Enhanced). Label **"Editorial Use Only"**: sah untuk isi dokumenter/informatif, **dilarang untuk iklan, endorsement, merchandise, dan thumbnail promosi**, dan tidak disertai izin atas wajah/privasi orang di dalamnya. Fallback berbayar tetap tunduk §10 butir 11 (kredensial user + keputusan user) |
| **Footage kreator YouTube lain (non-berita)** | **YA-BERSYARAT** | Tiga rute: (i) CC BY terverifikasi (baris CC BY di atas); (ii) **izin tertulis langsung** dari kreatornya — simpan persetujuannya yang menyebut cakupan (video apa, untuk apa, monetisasi boleh, selamanya?); (iii) beli footage-nya sebagai stok bila ia menjualnya di marketplace. Izin lisan tidak cukup — sistem kreator itu tetap bisa mengklaim |
| **Arsip lembaga (museum, arsip nasional, perpustakaan)** | **YA-BERSYARAT** | Tidak ada aturan seragam — **ketentuan di halaman koleksi itu yang berlaku, bukan nama lembaganya**: sebagian melepas PD/CC/OGL (unduh & pakai + atribusi), sebagian meja lisensi per klip (British Pathé: per detik, minimum 60 dtk; koleksinya berhenti 1978; embed gratisnya bukan berkas untuk montase). Prelinger Archives: **hanya per item** yang membawa dedikasi CC-PD di halaman itemnya — FAQ resminya sendiri menolak anggapan koleksi-umum domain publik. Internet Archive TV News Archive: alat **riset** saja, bukan sumber hak pakai |
| **Karya pemerintah AS federal (NASA/NOAA/USGS/NARA/militer)** | **YA** | 17 U.S.C. §105: karya pegawai federal dalam tugas resmi tidak dilindungi (domain publik di AS). Tambang teraman untuk bencana: **DVIDS** — liputan militer AS atas operasi bantuan tsunami 2004 (Unified Assistance) adalah footage peristiwa nyata yang sah & gratis; syaratnya penafian non-endorsement ("appearance of DoW visual information does not imply endorsement") + kredit pembuat/unit. Perhatian: karya **kontraktor**, pemerintah negara bagian/lokal, dan materi pihak ketiga yang disisipkan **tidak** ikut bebas — verifikasi per item tetap berlaku |
| **Karya tanpa hak cipta — Pasal 42 UU HC** | **YA** | Peraturan perundang-undangan, putusan pengadilan/penetapan hakim, pidato kenegaraan/pejabat pemerintah, hasil rapat terbuka lembaga negara, kitab suci/simbol keagamaan. Cantumkan sumber demi akurasi |
| **Karya pemerintah RI (BNPB/BMKG/kementerian/pemda)** | **YA-BERSYARAT** | Pasal 43 huruf b: materi yang dilaksanakan oleh/atas nama pemerintah bukan pelanggaran dipakai, **kecuali dinyatakan dilindungi** (peraturan, atau pernyataan pada karya itu/saat pengumumannya). Syarat kerja: periksa karya spesifiknya (ada pernyataan ©/larangan → hormati, statusnya menjadi PERLU LISENSI); atribusi instansi + tautan selalu. Ini pembatasan hukum Indonesia, bukan dedikasi domain publik formal — risiko global kecil tetapi bukan nol. **Data mentah** (angka, katalog gempa) adalah fakta — bebas; **visualisasi jadi** buatan instansi adalah karya — pakai datanya, gambar ulang dengan gaya kita bila ragu |
| **Karya pemerintah asing lain (Inggris OGL; Komisi Eropa)** | **YA-BERSYARAT** | Inggris **Open Government Licence**: salin/adaptasi/eksploitasi komersial boleh, seluruh dunia, tanpa royalti — syarat atribusi + tidak menyiratkan endorsement resmi; **hak pihak ketiga, data pribadi, dan logo tidak ikut terlisensikan**. Komisi Eropa (Audiovisual Service): **CC BY 4.0** — tetapi **orang privat yang dapat dikenali tidak ikut terlisensikan** (hak citra dibersihkan sendiri), begitu pula materi pihak ketiga & merek |
| **Wikimedia Commons** | per tier | **PD/CC0: YA** (tetap kreditkan; cek catatan non-hak-cipta di halaman berkas — potret → lapis Pasal 12, logo → merek). **CC BY: YA** (atribusi lengkap §13.4). **CC BY-SA: YA-BERSYARAT** — kewajiban ShareAlike menempel pada *adaptasi atas berkas itu*, bukan otomatis pada seluruh film, tetapi areanya abu-abu: kredit lengkap + tautan lisensi + catat sebagai BY-SA di ledger; aset BY-SA yang menjadi visual utama/berdurasi panjang → keputusan Owner dulu. **CC BY-NC / NC-SA / ND: TIDAK** untuk kanal monetisasi (NC gugur secara definisi; ND dilanggar oleh potong/gerak/warna ulang) — tier ini tidak ada di Commons tetapi ditemui di Flickr/situs lain. **"Bebas pakai" tanpa nama lisensi formal: TIDAK** sampai terbukti |
| **Footage drone milik orang lain** | **YA-BERSYARAT** | Tidak ada rezim khusus — karya perekamnya seperti footage kamera mana pun: beli di stok atau lisensikan langsung dari pilotnya. Beredar di grup/forum/media sosial bukan lisensi; viral ≠ bebas |
| **Footage CCTV / kamera publik yang beredar** | **TIDAK** untuk salinan liar | Pemiliknya operator kamera (instansi/perusahaan/orang); rekaman bocor/viral tidak memindahkan hak apa pun, dan ada lapis privasi orang yang terekam. Rute sah: lisensi dari operatornya — marketplace UGC (Newsflare) memang melisensikan CCTV/dashcam **dari pemiliknya**. Feed kamera publik yang ditayangkan instansi adalah layanan *melihat*, bukan izin mengunduh-unggah, kecuali lisensi terbuka dinyatakan |
| **Rekaman layar siaran/streaming** | **TIDAK**, titik | Merekam tidak menciptakan hak apa pun dan tidak membersihkan apa pun; mengakali DRM melanggar larangan pengelakan (DMCA §1201 + padanannya) dan ketentuan platform. Satu-satunya pengecualian: siaran/stream milik sendiri, atau tangkapan yang memang dilisensikan |
| **Generate AI dari foto orang nyata** | **TIDAK** untuk wajah yang dikenali | Dilarang dua lapis: (1) foto sumbernya berhak cipta — meng-generate "versi lukisan dari foto ini" adalah pengubahan karya tanpa izin (Pasal 9); label AI tidak mencuci haknya; (2) sosoknya membawa lapis Pasal 12. Yang boleh tetap yang sudah diatur §6 anak tangga 5: ilustrasi generik **tanpa wajah orang nyata tertentu**, dari prompt teks sendiri, berlabel layar "AI generated" (§13.7 butir (b)). Status hak cipta atas hasil generate itu sendiri di Indonesia belum pasti — jangan klaim kepemilikan penuh atasnya |

### 13.3 Daftar periksa hak-pakai per aset + gerbang pengecualian

Setiap aset pihak lain wajib terjawab di dokumen keluaran/ledger **sebelum** berstatus TERISI. Daftar periksa ini berjalan di samping verifikasi §4.2, bukan menggantikannya:

1. **Identitas karya:** judul/deskripsi aset, pencipta, pemegang hak, tahun pertama diumumkan. Tidak tahu pemiliknya = tidak lolos.
2. **Kelas haknya** (satu, tertulis): ☐ karya sendiri ☐ domain publik (dasar disebut: Pasal 42 / §105 AS / dedikasi CC-PD per item / kedaluwarsa — lapis mana persisnya) ☐ CC (varian + versi disebut) ☐ karya pemerintah RI Pasal 43(b) (sudah dicek tidak ada pernyataan dilindungi) ☐ berlisensi berbayar (nomor lisensi/invoice terlampir) ☐ izin tertulis pemilik (berkas terlampir) ☐ pengecualian terdokumentasi (lewat gerbang pengecualian di bawah) ☐ **tidak jelas → TOLAK**.
3. **Bukti lisensi:** tangkapan layar halaman lisensi/berkas **bertanggal** tersimpan di folder produksi (untuk CC di YouTube/Commons: halaman video/berkasnya, bukan halaman hasil pencarian).
4. **Porsi yang dipakai:** durasi/luas tampil vs keseluruhan karya dicatat. Untuk aset tanpa lisensi: aset hanya boleh tampil sebagai **objek bahasan** — bila tidak dibahas narasi, tolak.
5. **Atribusi terpasang:** string atribusi (§13.4) sudah masuk kredit akhir + deskripsi sebelum rakit final, dan tulisan sumber kecil (§13.7 butir (b)) terpasang pada visualnya.
6. **Lapis tambahan tercek:** wajah orang dikenali (Pasal 12) ☐ · musik di dalam klip ☐ · logo/merek sebagai unsur dominan ☐ · watermark pihak ketiga (dilarang menghapusnya) ☐ · tanggal kedaluwarsa lisensi terbatas (mis. Jukin 1 tahun) ☐.
7. **Penilaian risiko platform:** rendah/sedang/tinggi + **rencana respons klaim yang ditulis sebelum tayang** (pemilik klaim yang mungkin, dasar sengketa kita, atau keputusan menerima klaim sejak awal). Aset risiko tinggi tanpa dasar sengketa tertulis = tolak.

**Gerbang pengecualian (untuk setiap aset tanpa lisensi yang diklaim sebagai kutipan/fair use).** Semua butir terisi tertulis di ledger sebelum rakit; satu gugur = aset ditolak atau naik tangga ke lisensi/rekonstruksi:

- Dipetakan ke **satu** dasar: kategori Statement of Best Practices 1/2/4 (objek kritik / kutipan untuk argumen / materi sekuens sejarah — kategori dan batasnya di `references/hak-cipta-saduran.md` §C) atau dasar kutipan Berne 10(1) / InfoSoc 5(3)(d) / Kanada s.29.1–29.2 / Pasal 44(1)(a) / Pasal 48 UU HC — sebutkan yang mana.
- **Analisis empat faktor fair use** dalam 4–6 baris, termasuk jawaban faktor 4: pasar lisensi apa yang ada untuk aset ini, dan mengapa pemakaian kita bukan substitusinya.
- **Uji *Warhol*:** apakah tujuan pemakaian kita sama dengan tujuan karya asli (foto untuk menunjukkan sosoknya; klip untuk menunjukkan peristiwanya)? Bila sama → justifikasi tambahan apa (komentar/pembuktian atas materi itu sendiri)? Bila tidak ada → **tolak**.
- Bukan **"jantung karya"** bila ada alternatif yang setara.
- Porsi seminimal yang dibenarkan tujuan (§13.5 berlaku sebagai disiplin).
- Rencana respons klaim (butir 7) sudah diputuskan — bukan diputuskan saat panik. Respons insiden (klaim/takedown/somasi) mengikuti `references/hak-cipta-saduran.md` §H.

**Tangga sumber (urutan wajib sebelum turun kelas)** untuk shot yang belum terisi: (1) karya sendiri/rekonstruksi → (2) domain publik terverifikasi per item → (3) CC terverifikasi di halaman sumber → (4) karya pemerintah RI/institusi terbuka per aset → (5) lisensi berbayar bercakupan tertulis → (6) pengecualian terdokumentasi lewat gerbang di atas → di luar tangga ini: **tidak dipakai** (celah dilaporkan, §6).

### 13.4 Redaksi atribusi baku

Atribusi lengkap masuk **deskripsi + kredit akhir**; tulisan sumber kecil di layar (§13.7 butir (b)) tidak menggantikannya.

- **CC BY / CC BY-SA:** `[Judul karya] — [Nama Pencipta], [tautan sumber], dilisensikan di bawah CC BY [versi] / CC BY-SA [versi] ([tautan lisensi]). [Diubah: dipangkas / disesuaikan warna / dsb., bila ada.]`
- **Domain publik pemerintah AS:** `Courtesy of [Nama Lembaga AS] — karya Pemerintah AS, domain publik.` (untuk DVIDS tambahkan penafian non-endorsement sesuai syaratnya.)
- **Pemerintah RI (Pasal 43(b)):** `Sumber: [Nama Instansi] ([tautan]) — materi pemerintah, digunakan sesuai Pasal 43 huruf b UU No. 28 Tahun 2014.`
- **Karya pemerintah Inggris (OGL):** kredit sumber sesuai syarat OGL + tautan lisensinya.
- **Berlisensi agensi:** ikuti format kredit yang disyaratkan lisensinya **persis** (biasanya `[Nama Fotografer]/[Agensi]`) — jangan diubah redaksinya.
- **Kutipan pers (Pasal 44/48):** di layar atau narasi: nama media + tanggal terbit; di deskripsi: `Kutipan singkat dari [nama media], [tanggal], ditampilkan untuk tujuan informasi/laporan dengan sumber disebutkan lengkap sesuai Pasal 44/48 UU No. 28 Tahun 2014.`
- **Ilustrasi AI:** label layar `AI generated` (aturan Owner) + bila menyangkut tokoh/suasana nyata: `Ilustrasi — bukan rekaman/foto peristiwa sebenarnya.`

### 13.5 Batas porsi internal — aturan risiko internal, BUKAN ambang hukum

> **Tegasan:** hukum **tidak mengenal** angka persen/detik yang otomatis aman — tidak ada aturan "di bawah 30 detik / 10% pasti aman" di undang-undang atau putusan mana pun (mitos, §13.6). Angka-angka di bawah ini adalah **disiplin risiko internal produksi kita**, dipakai untuk konsistensi keputusan, dan tidak pernah boleh dikutip sebagai dasar hukum.

- Foto pihak ketiga **berlisensi/PD/CC**: boleh tampil penuh sesuai lisensinya.
- Foto/halaman pihak ketiga **tanpa lisensi, sebagai objek bahasan saja**: satu gambar, ≤ ±5 detik, tidak di-zoom ke detail berhak cipta lain di dalamnya, tidak untuk thumbnail.
- Klip video pihak ketiga **tanpa lisensi**: bawaan = **nol detik**. Pengecualian objek-kritik lewat gerbang §13.3: ≤ 10 detik per sumber, hanya bagian yang sedang dibahas kalimat itu, total kutipan pihak ketiga ≤ 5% durasi film, keputusan + dasarnya tertulis sebelum rakit. Bila ragu: lisensi, rekonstruksi, atau ganti sumber.
- Teks artikel: kutip seperlunya untuk dibahas — patokan internal maksimal ±2 kalimat per artikel per momen, selalu atribusi lengkap; sisanya parafrasa.
- Musik komersial: tidak ada batas detik yang membuatnya aman. **Nol**, kecuali berlisensi (aturan musik rantai berlaku).

### 13.6 Daftar hitam — yang tidak pernah boleh

**Tindakan:**

1. Foto agensi pers (AFP/AP/Reuters/pers lokal) tanpa lisensi tertulis yang mencakup video daring.
2. Mengunduh foto/video dari media sosial lalu menerbitkannya — kredit @username bukan izin.
3. Klip YouTube/TV lisensi standar sebagai B-roll/ilustrasi pengisi; rekaman layar siaran/streaming sebagai sumber footage.
4. Materi berlisensi **NC** apa pun di kanal monetisasi; materi **ND** yang diubah/dipotong/digerakkan/diwarnai ulang.
5. Menghapus/menutupi watermark, atau memotong kredit bawaan aset.
6. Generate AI yang meniru wajah orang nyata dari foto pihak lain; wajah tokoh nyata tanpa foto berlisensi/izin.
7. Bersandar pada Pasal 43(d) (nonkomersial) atau Pasal 46 (kepentingan pribadi) untuk konten yang diunggah publik dan dimonetisasi.
8. Menulis disclaimer "no copyright intended / fair use" sebagai pengganti dasar hak.
9. Sengketa/banding/*counter-notification* Content ID tanpa dasar tertulis yang sudah disiapkan. *Counter-notification* adalah pernyataan bersumpah + identitas diteruskan ke penggugat + persetujuan yurisdiksi federal AS; mengajukannya untuk materi yang memang melanggar adalah penyalahgunaan proses — dilarang.
10. Memakai aset yang pemilik/lisensinya tidak dapat diidentifikasi. "Tidak tahu" = tidak pakai.
11. Mengambil footage dari pool/pertukaran berita antarstasiun (Eurovision EVN, ENEX, feed wire) — keanggotaannya tertutup untuk lembaga penyiaran; tidak ada kategori kreator independen.
12. Salinan liar footage CCTV/drone yang viral — viralitas tidak memindahkan hak; lisensikan dari operator/perekamnya.
13. Menganggap lisensi UGC berlaku selamanya tanpa membaca masanya (Jukin: 1 tahun) atau menganggap lisensi editorial stok mencakup thumbnail promosi/iklan.

**Dalih dan mitos yang ditolak** (tertulis eksplisit supaya bab ini tidak dikutip sepotong-sepotong):

1. "Di bawah 30 detik / 10% pasti aman" — **mitos**; tidak ada ambang resmi (§13.5).
2. "Sudah 20 tahun, hak siarannya habis, footage-nya bebas" — salah baca lapis; yang habis hanya hak siaran Indonesia, hak cipta footage-nya hidup s.d. 2054–2099 tergantung yurisdiksi.
3. "Ambil dari negara yang masa perlindungannya pendek" — AS tidak menerapkan jangka terpendek, dan negara asal Peraliya (Sri Lanka) justru melindungi audiovisual 70 tahun.
4. "Semua isi Internet Archive/Prelinger domain publik" — ditolak FAQ Prelinger sendiri: per item.
5. "Embed = bebas pakai" — embed menampilkan di tempatnya; mengunduh berkasnya adalah penggandaan baru.
6. "Kredit nama pemilik membuat pemakaian jadi sah" — atribusi adalah syarat di banyak pengecualian, tidak pernah pengganti izin.
7. "De minimis — cuma tampil sekilas" — tidak menolong pemakaian yang disengaja dan menonjol.
8. "Pemiliknya tidak akan tahu/menagih" — Content ID bekerja otomatis; agensi menagih retroaktif dan menggugat (kasus *Morel*, US$1,2 juta).
9. "Video CC dari akun siapa pun boleh dipakai" — label CC dari bukan-pemilik tidak melisensikan apa pun.
10. "Foto berita boleh karena ini film dokumenter" — "dokumenter" bukan kategori pengecualian di undang-undang mana pun; yang dinilai adalah tujuan pemakaian per aset. Inggris mengecualikan foto dari pengecualian beritanya secara eksplisit.
11. "Stasiunnya sudah bubar, footage-nya bebas" — pembubaran memindahkan hak: UPITN/WTN → AP Archive; Visnews → Reuters/Screenocean; ITN → Getty. Yang benar-benar yatim hanya punya satu skema resmi: lisensi karya yatim IPO Inggris (*diligent search*, non-eksklusif maks. 7 tahun, komersial boleh, basis wilayah UK) — pengurang risiko, bukan izin global; Indonesia tidak punya skema karya yatim.
12. "Pemiliknya tidak ketemu, jadi boleh" di luar skema UK itu — tidak ada jalan setara di Indonesia/UE/AS untuk kreator komersial.

### 13.7 Standar perlakuan Owner (2026-12-04)

**(a) Kelas POTONGAN-KORAN — perlakuan baku.** Kelas ini sudah sah di kosakata kelas §3.5; yang ditetapkan di sini adalah perlakuan layarnya:

- **Isi berita disampaikan lewat SUARA.** Narasi menceritakan ulang beritanya dengan kata-kata sendiri — fakta tidak dilindungi (§13.1), jadi jalur suara selalu aman dan menjadi bawaan pertama kelas ini.
- **Bila tampil visual, bentuknya halaman koran utuh** bergaya era beritanya. **Pilihan utama: reka ulang tipografi kita sendiri** — judul dan fakta beritanya nyata, teks kolom pengisi adalah susunan kita dan **tidak diklaim sebagai artikel asli** (fakta + judul tidak dilindungi, Pasal 41). Halaman depan **asli** hanya tampil lewat rute YA-BERSYARAT §13.2 (2–5 detik, dibahas, 6 syarat).
- **Highlight bergerak pada bagian yang sedang dibahas** narasi (judul/potongan yang relevan menyala/bergerak masuk), dan **seluruh area lain di-BLUR**. Blur bekerja tiga lapis: mengarahkan mata ke satu-satunya bagian yang relevan; memastikan teks pengisi tidak terbaca sebagai laporan asli; dan pada halaman asli, hanya potongan yang dikutip yang terbaca — postur "artefak yang sedang dibahas" yang membuat kutipannya kuat.
- Tulisan sumber kecil terpasang sesuai butir (b).

**(b) Tulisan sumber kecil pada setiap visual bersumber.** Setiap visual yang berasal dari sumber luar (foto arsip, footage, peta, halaman koran, artefak) membawa **tulisan sumber kecil di area gambar** — nama sumber/pemegang hak, dan lisensinya bila relevan — terbaca tetapi tidak mendominasi frame. Standar ini melanjutkan standar baris sumber peta di story-and-shots mode-dokumenter (peta selalu membawa baris sumbernya) ke semua kelas visual. Dua konsekuensi keras:

- Untuk **peta satelit**, kredit lisensi citranya (Sentinel-2 cloudless by EOX, CC BY 4.0) adalah bagian dari tulisan sumber dan **tidak bisa dimatikan** dari spec render — gerbang `cek` peta_gerak menolak spec satelit yang baris sumbernya tidak memuat kredit itu.
- Tulisan sumber kecil **tidak menggantikan** atribusi lengkap di deskripsi + kredit akhir (§13.4) dan tidak menggantikan catatan lisensi di ledger — ketiganya lapisan berbeda: pengakuan di layar, atribusi formal, dan bukti administratif.

Kaitan label kejujuran medium: tulisan sumber kecil adalah label *asal-usul*; label `AI generated` untuk ilustrasi generate (§13.4) dan label `REKONSTRUKSI` untuk adegan 3D (§3.5) adalah label *medium* — ketiganya kategori berbeda, tidak saling menggantikan, dan shot yang memenuhi lebih dari satu kategori membawa semuanya.

## 14. Khusus format map-timeline (World When)

Butir-butir ini **menggantikan §3.5/§5.1/§6 untuk gambar panel** bila produksi memakai skill `map-timeline` (sumber: `map-timeline` §0 L6–L7, §4, §5; `proyek-pilot/gambar-event.md`). Full-screen **DICABUT** di format ini — tidak ada gambar panel full-screen; panel pop-up ala CK 830×467 (gambar kiri + info kanan 2:1, slot gambar ±553×467).

- **Masukan untuk episode ini.** `proyek-pilot/shot_plan.json` yang ada masih memuat struktur full-screen lama (21 kemunculan "full-screen" saat dicek 2026-12-08; map-timeline §8 butir (i)) — **jangan dicarikan** sampai shot plan ditulis ulang dan lolos lint (Gerbang 0 §2). Kolom `Panel:` di naskah v3.2 adalah *niat visual*, bukan keputusan sumber: entri yang menunjuk gambar di luar satu gaya (potret Yuan 1278, foto Qutb Minar, miniatur Jami' al-Tawarikh, "Les Bouches inutiles", f124r, tanda tangan MS Hunt 80, koin Ali Mardan/Bakhtiyar, bulla Post miserabile, halaman Tabaqat-i-Nasiri) dicari sebagai kandidat **ARTEFAK-DATA** atau referensi visual, **bukan** gambar panel — konfliknya dilaporkan ke pemilik naskah/shot plan di laporan celah, tidak diputuskan diam-diam.
- **Rantai keputusan gambar panel.** shot plan (story-and-shots, ditulis ulang) menyatakan slot panel per event → skill ini memutuskan rute (asli / generate / kartu teks) dan menulis brief → `nano-banana-artwork` mengeksekusi → gerbang per gambar (map-timeline §3.8 / review_kontinuitas) → Skipper di G4. Tidak ada mata rantai yang melompati yang sebelumnya.
- **Urutan pencarian gambar panel (map-timeline §5) — menggantikan tangga §6 untuk slot ini:**
  1. **Naskah/gambar sejarah asli yang GAYANYA COCOK** — domain publik, asal-usul terverifikasi. Hanya yang cocok dengan satu gaya di bawah. Lukisan Delacroix asli dipakai **hanya untuk event yang memang digambarkannya** (pilot: *Entry of the Crusaders in Constantinople*, 1840, flat scan WGA6202 — bukan foto dinding Louvre). Lukisan Delacroix bersubjek lain — termasuk adegan Maroko/Aljazair abad ke-19 — TIDAK dipakai sebagai "suasana" event 1198–1210: itu anakronisme tanpa label (map-timeline L6).
  2. **Foto lokasi/artefak** — foto masa kini atas tempat/benda yang masih ada, **HANYA bila tidak merusak satu gaya**; bila merusak, lewati ke langkah 3 (foto itu gugur untuk slot panel, kode `GAYA` di bawah — bukan `RES`/`ERA`). Untuk gaya Delacroix, foto modern **dianggap merusak** satu gaya kecuali Skipper menyatakan lain per berkas. Mengubah foto menjadi "lukisan" lewat filter atau style-transfer AI tidak membuatnya lolos langkah 2: hasilnya adalah still AI (langkah 3, label "AI generated"), dan untuk foto CC BY-SA atau foto berwajah tunduk §13.2 (adaptasi; baris "Generate AI dari foto orang nyata").
  3. **Generate (Nano Banana) — hanya bila 1 dan 2 tidak ada yang layak**, dalam satu gaya di bawah, dengan cek fakta sejarah + label "AI generated".
  4. **Fallback terakhir:** panel memakai peta + kartu teks (tanpa gambar) — dicatat sebagai celah, bukan kegagalan produksi.
  Pencarian naskah berjalan **paralel** dengan verifikasi tanggal (fase 1 map-timeline), bukan sesudahnya.
- **SATU gaya per episode (map-timeline §4): lukisan asli Delacroix + still AI ala Delacroix** (lukisan minyak Romantis, palet oker/emas hangat). **JANGAN bergantian memakai lukisan asli yang beda gaya sebagai gambar panel** — miniatur abad pertengahan, Tintoretto, Tattegrain, ukiran abad ke-19 yang ditemukan dalam pencarian **bukan** gambar panel: ia tampil sebagai artefak data di shot kelas ARTEFAK-DATA (nama kelas di story-and-shots / rencana_cek.py — ejaan "DATA-ARTIFACT" di map-timeline §5 akan ditolak lint), atau sebagai referensi visual untuk still AI (map-timeline §5 langkah 1). Crop/zoom berbeda dari lukisan yang sama TIDAK cukup sebagai gambar beda.
- **Foto modern sebagai gambar panel: TIDAK, bila merusak satu gaya.** Skill ini sebelumnya akan mengembalikan foto modern lewat anak tangga 2 §6 ("Stok") dan §3.5 ("foto lokasi bila peta tidak bisa membawa klaim") — untuk slot panel map-timeline, foto modern yang merusak satu gaya **tidak dikembalikan sebagai kandidat panel** (kode penolakan baru **`GAYA`**: gaya tidak cocok dengan satu gaya terkunci episode). Foto itu tetap boleh dicatat di laporan sebagai kandidat yang gugur dengan kode `GAYA` + alasan satu baris (§5.3).
- **Larangan wajah: JANGAN kembalikan atau generate gambar yang memperlihatkan wajah Maimonides atau Fibonacci — dan JANGAN wajah tokoh nyata mana pun tanpa potret sezaman (±40 tokoh bernama, diputuskan Skipper 2026-12-08).** Tokoh tampil **dari belakang / dari jauh / sebagai siluet — wajah TIDAK PERNAH terlihat.** **Isi slot panel mereka (diputuskan Skipper 2026-12-08): still AI adegan dengan tokoh dari belakang** (mis. Fustat untuk Maimonides; Bugia/Pisa untuk Fibonacci), dalam satu gaya Delacroix. Naskah/tanda tangan bukan gambar panel (bertentangan dengan satu gaya, map-timeline §5 langkah 1); tanda tangan MS Hunt 80 (Wellcome, CC BY 4.0) dan *Liber Abaci* f124r tetap dicari/diunduh sebagai kandidat **ARTEFAK-DATA**. Larangan yang sama berlaku untuk generate potret tokoh dari foto orang nyata (§13.2).
- **Lantai resolusi panel: lebar file ≥1.280 px DAN area crop yang benar-benar dipakai ≥553×467 px piksel asli.** Angka 1.280 berasal dari syarat full-screen lama (`gambar-event.md` §8) — full-screen sudah dicabut, angka dipertahankan sebagai lantai konservatif; syarat area crop ditambahkan karena berkas vertikal (mis. Tintoretto 2.073×4.000) atau lebar-pendek bisa lolos syarat lebar padahal crop-nya di bawah slot. Berkas di bawah itu = `RES` dengan keputusan terlihat (§5.1).
- **Spesifikasi still untuk Ken Burns + panel jangkar (diputuskan Opus 2026-12-08).** Brief generate meminta rasio **4:3 atau 5:4**, sisi pendek minimal **960 px (4:3) / 1.024 px (5:4)**, subjek utama tidak menempel tepi (margin aman ±15 %). Panel jangkar (±12–15, maks 1 per segmen) butuh dua lapis: plate latar (still yang tokohnya dihapus lewat edit) + cutout foreground ber-alpha, tiap lapis minimal 1,25× ukuran slot secara linear (melampaui syarat parallax ≥1,15× di §3.5). Artefak asli tidak pernah diparallax. Gerak Ken Burns diterapkan mesin (zoom 0,3–0,6 %/dtk, skala 1,04–1,10, pan maks 6 % lebar slot, sine in-out; dua panel berurutan beda jenis gerak; panel >24 dtk wajib reframe crop detail 1,4–1,6× dari still yang sama). **Diputuskan Skipper 2026-12-08 (naikkan sisi pendek):** lantai lebar ≥1.280 px dipertahankan.
- **Satu gambar per event — tanpa pakai ulang.** Gambar panel **HARUS beda tiap event** (map-timeline §4): satu aset tidak boleh dipakai untuk dua event — ini **lebih ketat** dari anggaran tampil ULG ≤2 di §5.2, dan menggantikannya untuk slot panel. Pengecualian ULG (crop/detail berbeda + klaim berbeda) **tidak berlaku** untuk gambar panel format ini.
- **Label anakronisme + label AI.** Lukisan anakronistik yang dipakai sebagai gambar panel wajib dilabeli tanggal sebenarnya di layar (mis. Delacroix "1840"). Potret Yuan c. 1278 dan foto Qutb ("puncak dari 1368") **bukan** gambar panel di bawah satu gaya; bila tampil sebagai shot ARTEFAK-DATA, label anakronisme yang sama tetap wajib. Gambar generate dilabeli **"AI generated"** di layar — metadata `ai.*` §7.3 (`ai_generated: true`, tool, tanggal, prompt_ref) wajib terisi, dan untuk episode ini **`ai.label_layar` diisi `"AI generated"` sejak serah terima** (terkunci map-timeline L6/L7 — bukan keputusan manusia per aset); yang tetap diputuskan manusia hanya `ai.realistis`.
- **Handoff generate (siapa memutuskan).** Bila langkah 1–2 kosong, shot dinyatakan celah dengan strategi generate + **brief generate tertulis** (event, periode, wilayah, fakta dari lembar fakta, anchor gaya Delacroix) dan diteruskan ke `nano-banana-artwork` — skill ini tidak meng-generate sendiri, dan nano-banana tidak memutuskan sendiri gambar panel mana yang digenerate. Brief itu masuk dokumen keluaran §7.1 pada baris shot itu (sejajar `brief_create` §1.4/§7.2). Brief WAJIB memuat tahun + wilayah eksplisit dan larangan anakronisme eksplisit (butir di bawah).
- **Anti-anakronisme di brief generate — WAJIB (aturan Skipper 2026-12-08).** Setiap brief generate WAJIB menyebut periode (tahun) + wilayah secara eksplisit dan membawa larangan anakronisme eksplisit: tidak ada benda, kendaraan, pakaian, material, atau teknologi dari sesudah tahun itu (tanpa listrik, mesin, kaca modern, plastik, teks tercetak — jangan sampai ada motor listrik di zaman Konstantinopel). Fakta latar brief berasal dari lembar acuan visual / lembar fakta — JANGAN dari tebakan model. Still yang memuat benda anakronistik = **GAGAL**, bukan catatan (cek fakta nano-banana, map-timeline §3.8).
- **Gerbang G0 mengikat gambar panel.** Gambar panel tidak dieksekusi final sebelum daftar event disetujui Skipper (map-timeline §3.1 G0) — pencarian boleh jalan paralel dengan verifikasi, penetapan final menunggu G0.
