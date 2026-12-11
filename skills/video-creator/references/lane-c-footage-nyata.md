# Lane C — Editing footage nyata

Jalur `video-creator` untuk **footage nyata mentah**: talking head, wawancara, tutorial terekam, rekaman perjalanan/acara, montase beberapa take. Di lane ini keputusan potong lahir dari **ucapan dan bunyi di dalam footage itu sendiri** — bukan dari naskah script-forge (itu Lane A) dan bukan dari klip yang sudah jadi tinggal urut (itu Lane B).

Sumber metode: **freecut** (Moh4696/freecut, MIT — DISERAP 2026-12-02: alur transkrip→EDL→render per segmen + self-eval) dan **clipify** (louisedesadeleer/clipify, MIT — DISERAP 2026-12-02: deteksi momen transien + verifikasi frame kandidat). Semua ditulis ulang dengan kata sendiri; tidak ada teks/kode donor yang disalin.

**Status: [T] — belum ada produksi pembuktian di pipeline kami.** Lane C tidak mewarisi bukti Lane A maupun Lane B.

**Batas dengan tetangga:** klip campaign TikTok dari video bicara panjang adalah wilayah `clipper-ultimate` (K3/K4) — jangan dikerjakan di sini. Dokumenter dari naskah terkunci = Lane A. Lane C untuk footage nyata yang tujuannya video umum/dokumenter tanpa naskah terkunci.

## 1. Alur

### C0 · Inventaris & transkrip word-level

- `ffprobe` setiap berkas sumber; catat resolusi, fps, durasi, metadata warna (metadata warna juga masukan pra-QC sumber di `qc-dan-paket-review.md` §1).
- Transkripsikan dengan ASR **word-level verbatim** (faster-whisper lokal atau setara). Dua larangan bentuk: (a) jangan memakai keluaran SRT/frasa — ia membuang data jeda sub-detik yang menjadi bahan keputusan potong; (b) jangan menormalisasi filler ("ehm", pengulangan) — filler adalah sinyal editorial, bukan kotoran.
- Transkrip **di-cache per berkas sumber** (kunci: hash berkas). Sumber tidak berubah = transkrip tidak dibuat ulang, berapa pun sesi revisinya.
- Padatkan transkrip menjadi tampilan baca tingkat frasa: baris-baris frasa dengan rentang waktu `[mulai–akhir]`, frasa pecah pada hening ≥ 0,5 dtk atau pergantian penutur. Inilah artefak yang dibaca saat memilih potongan — bukan JSON mentah.

### C1 · Pra-pindai masalah

Satu lintasan membaca tampilan frasa untuk mencatat: selip verbal, kata salah ucap, frasa yang harus dihindari, take duplikat dari beat yang sama. Daftar polos ini masuk brief keputusan potong (C3), supaya masalah diketahui **sebelum** memilih, bukan ditemukan di render.

### C2 · Strategi dikonfirmasi (gerbang mini)

Sebelum menyentuh potongan, rumuskan strategi dalam bahasa biasa — bentuk akhir, take mana untuk beat mana, arah potong, gaya subtitle, perkiraan durasi — dan **tunggu persetujuan user**. Ini padanan G-SCRIPT-IN untuk lane tanpa naskah: persetujuan strategi + daftar sumber beku menggantikan naskah terkunci, dan berperan juga sebagai gerbang teks pada G-BIAYA (§3 SKILL.md) bila ada generate berbayar di hilir. Mengedit sebelum strategi disetujui = pelanggaran lane ini.

### C3 · EDL — keputusan potong sebagai artefak

Keputusan potong ditulis sebagai berkas `edl.json`, bukan dilakukan langsung di timeline:

```json
{ "sumber": { "C0103": "path/ke/berkas" },
  "segmen": [ { "sumber": "C0103", "in": 2.42, "out": 6.85,
                "beat": "HOOK", "kutipan": "…", "alasan": "…" } ],
  "total_durasi_s": 87.4 }
```

Aturan tepi potong (kebenaran produksi, bukan selera):

- **Potong tidak pernah di tengah kata.** Setiap tepi menempel ke batas kata dari transkrip word-level.
- **Setiap tepi diberi padding 30–200 ms.** Timestamp ASR bergeser ±50–100 ms; padding menyerap geseran itu. Tempo cepat → ujung rapat; sinematik/dokumenter → ujung longgar.
- Target hening: jeda **≥ 400 ms** adalah titik potong terbersih; **150–400 ms** (batas frasa) boleh dipakai dengan cek visual; **< 150 ms** tidak aman (tengah frasa).
- Pemilihan segmen adalah **penilaian pembaca atas transkrip** (take terbersih, beat terlengkap, selip tercatat di `alasan`) — jangan menggantinya dengan fungsi skor momen buatan tangan; heuristik skor terbukti memilih lebih buruk daripada pembacaan langsung.
- Bila total melebihi anggaran durasi: revisi di EDL (buang beat / pangkas ekor), hitung ulang total, baru render.

### C4 · Deteksi momen mode aksi (footage tanpa dominasi ucapan)

Untuk footage yang momennya adalah **bunyi tumbukan berulang** — kapak, palu, pukulan, drum, langkah — transkrip tidak membantu; yang dipakai deteksi transien audio:

- Hitung **fluks spektral** pada pita frekuensi sesuai jenis bunyi: kayu/logam/kaca ± **1–6 kHz**; debuk berat (bass drum, hantaman tubuh) ± **200–2000 Hz**; desis/cetakan tinggi (peluit, denting, snare) ± **4–10 kHz**. Pita yang salah = detektor menangkap bunyi yang salah.
- Dua parameter diatur per materi: **ambang fluks** (tumbukan nyata jauh di atas lantai bunyi ambient/angin; terlalu banyak positif palsu → naikkan ambang, terlalu sedikit → turunkan atau periksa pita dulu) dan **jarak minimum antar-tumbukan** (irama cepat butuh jarak lebih rapat).
- Jendela potong per tumbukan: mulai ± **0,4 dtk sebelum** tumbukan (ayunan/ancang terlihat) dan berakhir ± **0,5 dtk sesudah** (tumbukan + tindak lanjut singkat) — ±0,9 dtk per beat.
- **Mode hibrida** sah: bagian bicara diputuskan dari transkrip (C3), bagian aksi dari transien, diseling dalam satu EDL.

### C5 · Verifikasi frame kandidat — WAJIB sebelum render

Deteksi audio menemukan **bunyi** peristiwa, bukan **gambarnya**. Kamera bisa saja tidak menangkap peristiwa itu. Maka: contohkan satu frame pada setiap waktu kandidat (dari EDL maupun transien) dan **baca frame-nya**; buang kandidat bila:

- subjek keluar frame, membungkuk/tertutup halangan, atau tidak terlihat;
- sumber bunyinya ternyata benda lain (pintu dibanting, alat jatuh) yang memicu detektor;
- ada cacat tangkapan yang hanya terlihat oleh mata (jari di lensa, blur gerak berat).

Melewatkan langkah ini adalah penyebab klasik klip "memotong pada bunyi yang pelakunya tidak terlihat". Verifikasi murah: satu panggilan ffmpeg per kandidat + satu bacaan gambar berkelompok.

### C6 · Render per segmen

Urutan rantai bersifat kebenaran produksi — menyimpang menghasilkan kegagalan senyap:

1. **Ekstrak per segmen → concat lossless (`-c copy`) → overlay → subtitle TERAKHIR.** Merender satu lintasan filtergraph untuk banyak segmen berarti encode ulang berlapis; membakar subtitle sebelum overlay berarti overlay menutupinya.
2. **Fade audio 30 ms di setiap batas segmen** (masuk dan keluar). Tanpa fade, setiap potongan berbunyi pop.
3. Overlay digeser titik-nol PTS-nya ke awal jendela tampilnya (`setpts=PTS-STARTPTS+…`); tanpa geser, yang terlihat adalah bagian tengah animasi overlay.
4. **Subtitle master memakai offset linimasa keluaran**: `waktu_keluar = waktu_kata − awal_segmen + offset_segmen`. Memakai waktu sumber sesudah concat = subtitle bergeser di semua segmen kecuali yang pertama.
5. Grade (bila diminta) diterapkan **per segmen saat ekstraksi**, bukan sesudah concat.

### C7 · Self-eval visual atas hasil render — MAKS 3 putaran

Sebelum preview ditunjukkan ke user, periksa **berkas hasil render** (bukan sumber) dengan filmstrip + waveform:

- di **setiap batas potong** (jendela ±1,5 dtk): diskontinuitas visual / flash / lompatan gambar; lonjakan waveform di batas (pop yang lolos dari fade 30 ms); subtitle tertutup overlay; overlay salah frame atau salah waktu;
- sampel tambahan: 2 dtk pertama, 2 dtk terakhir, 2–3 titik tengah — konsistensi grade, keterbacaan subtitle, koherensi keseluruhan;
- `ffprobe` hasil: durasi cocok dengan total EDL.

Gagal → perbaiki penyebabnya → render ulang → nilai lagi. **Batas keras 3 putaran**: masalah yang masih tersisa sesudah putaran ke-3 **dilaporkan ke user apa adanya**, bukan diloop sampai hilang atau disembunyikan. Preview hanya ditunjukkan sesudah self-eval lolos (atau sesudah sisa masalah dilaporkan).

### C8 · QC & paket

G-AUTO dan paket review persis `qc-dan-paket-review.md` — termasuk **QA baca-ulang transkrip final** (§1 berkas itu), yang di lane ini berfungsi ganda: membuktikan tidak ada kata terpotong/frasa berulang yang lolos dari EDL. Berhenti di G-HUMAN, sama seperti lane lain.

## 2. Pustaka b-roll saat merakit (jembatan ke footage-finder)

Metode dirujuk dari disiplin pustaka b-roll **Melvynx/video-agent-skills** (MIT — DISERAP SEBAGIAN 2026-12-02), ditulis ulang sebagai **antarmuka**, bukan duplikasi:

- Bila produksi memakai klip milik sendiri berulang kali (b-roll pribadi/stok internal), perlakukan ia sebagai **pustaka yang dipindai sekali**: setiap klip punya **contact sheet** (grid frame merata sepanjang klip), **tag** tertulis (judul, deskripsi isi, mood, kata kunci, siapa terlihat, penanda kualitas seperti blur/goyang/gelap, titik mulai bersih), dan keduanya masuk **indeks teks satu baris per klip yang bisa dicari dengan grep** (kata benda/keadaan yang terlihat di gambar, bukan tafsir).
- Saat merakit: cari kandidat dari indeks dengan kata kunci kalimat yang sedang diucapkan, **baca contact sheet 3 kandidat terbaik** sebelum memilih (tag menemukan, mata memvalidasi), dan catat klip terpilih sebagai **sudah terpakai** di produksi itu supaya produksi berikutnya mengutamakan yang segar. Klip yang ditolak pemilik ditandai ditolak dan tidak muncul lagi di pencarian — berkasnya sendiri tidak pernah dihapus.
- **Kepemilikan tegas:** membangun dan merawat pustaka/registry itu sendiri (folder pustaka, skema tag, penambahan klip) adalah ranah `footage-finder`. Skill ini hanya **mengkonsumsi** indeks + contact sheet-nya saat perakitan dan menulis kembali catatan pemakaian. Bila indeks belum ada dan produksi membutuhkannya, minta lewat gerbang footage-finder — jangan membangun registry tandingan di folder produksi.

## 3. Batas Lane C

- Tidak ada naskah terkunci → tidak ada klaim cakupan naskah; yang dibuktikan adalah cakupan EDL (setiap segmen EDL muncul sekali di hasil, total durasi cocok).
- Keputusan artistik (grade, gaya subtitle, struktur beat) adalah penilaian atas materi — yang dikunci lane ini hanyalah aturan kebenaran produksinya (tepi kata, padding, urutan rantai render, self-eval).
- Revisi sesudah penolakan G-HUMAN: ubah EDL/strategi, render ulang, pola penolakan yang sama (maks 2, lalu berhenti + laporan).
