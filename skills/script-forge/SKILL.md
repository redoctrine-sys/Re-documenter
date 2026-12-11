---
name: script-forge
description: Menulis naskah narasi YouTube (voice-over / TTS, kanal faceless) dalam Bahasa Indonesia atau Inggris, dari riset sampai naskah bersih siap TTS. Memutuskan tiga sumbu di depan — JENIS (fakta, fiksi murni, fiksi berbasis nyata), MODE TUTUR untuk fakta (dokumenter vs dramatis, berbeda secara struktur, bukan cuma gaya bahasa), dan REGISTER (formal, semi-santai, santai) — lalu membangun lembar fakta atau story bible, menulis hook, bab, dan baris, dan mengunci lewat gerbang terukur. Mengkonsumsi clip-on style seri Video Creator Clip-On Style bila terpasang (§1.5): target struktur dan angka clip-on menjadi target penulisan, dengan aturan konflik yang tegas. Gunakan saat diminta menulis script YouTube, narasi, voice over, dokumenter, storytelling, kisah nyata, cerita horor/fiksi, naskah Shorts, atau memperbaiki/mengubah gaya naskah yang sudah ada.
---

# Script Forge (v2.3.2)

Skill ini membentuk **naskah**: dokumen terkunci berisi header keputusan, peta beat, tabel baris, dan **naskah bersih untuk TTS**. Ia tidak memproduksi suara, gambar, atau video — keluarannya menjadi masukan skill produksi (§9). Skill ini **mandiri**: tidak membutuhkan skill atau berkas lain untuk dijalankan; rujukan ke skill lain di §9 bersifat opsional.

Doktrin dasar (aturan keras fakta, register sebelum diksi, gerbang humanize, emosi campuran dominan/bocor, ritme terukur, gerbang persetujuan user) diwarisi dari v1.0.0, yang asalnya tahap naskah sebuah skill produksi stickman. Penambahan v2: tiga sumbu, prosedur riset, mode tutur yang berbeda struktur, jalur fiksi, etika/kebijakan, anggaran panjang, naskah bersih TTS, dukungan Inggris, dan skrip ukur (`scripts/naskah_cek.py`). Penambahan v2.1.0 (2026-12-02): sumbu tempel **CLIP-ON STYLE** (§1.5) — skill ini mengkonsumsi target struktur dan angka dari clip-on seri Video Creator Clip-On Style yang terpasang, di bawah aturan konflik yang tegas. Perapian v2.1.1 (2026-12-02): berkas `VERSION` dan riwayat README diselaraskan dengan versi skill (pada rilis v2.1.0 keduanya tertinggal di 2.0.0). Penambahan v2.2.0 (2026-12-02): **standar lintas skill kanonik** (`references/standar-lintas-skill.md` — peta loudness, dua arti "42 karakter", peta gerbang, glosarium tabrakan istilah), **titik masuk laporan analisis** di §9 + kolom header `Referensi analisis:` (§1.4), dan **contoh naskah lengkap** (`examples/naskah-lentera-terakhir.md`) yang lolos gerbang dan terbaca konverter clipper. Perbaikan v2.3.0 (2026-12-03, review Opus + kritik gabungan tiga kacamata): ruang nama konflik `KF<nn>` + larangan ID internal di teks penonton + lint `bocor-internal` (C1); hook hasil-dulu DOKUMENTER, re-hook ±90 dtk + metrik `jarak_loop_maks`, fragmen penekan FORMAL, visual bergerak sebagai tujuan (C2); tag Niat visual `[beat=…; bunyi=…]` (C4); tempo tertambat pada vo-manifest `produksi-vo` + butir §7.1 `tempo-asumsi` (C5); `rancangan-router-kasus.md` dipindah ke `riset-naskah/` (C9/EC-2). Rincian: `perbaikan-skill-opus-20261203.md`. Penambahan v2.3.1 (2026-12-05, adopsi Owner atas review pola naskah Peraliya `review-pola-naskah-peraliya-20261204.md` Bagian B): 13 aturan pola ditanam — H-1 uji pembeda, H-2 pertanyaan terucap + ukur dari teks, H-3 apa–di mana–kapan, H-4 kepadatan komposisi pembuka (§4.1–§4.3, §6.6); F-1 kekuatan atribusi, F-2 kesetiaan parafrase, F-3 hitungan rumusan berjarak (§6.3, §7.1); A-1 pita & posisi atribusi (§6.3 + `references/mode-tutur.md` §4), A-2 larangan atribusi hampa (§6.3); S-1 kalimat poros (§5.1, §7.1), S-2 penempatan penjelas (§5.2), S-3 angka sama rujukan berbeda (§6.2), S-4 pembayaran janji ruang lingkup (§4.3) — dengan cermin cek singkat di script-analyzer lapis (1)/(3)/(4)/(6). Perbaikan v2.3.2 (2026-12-08, alignment map-timeline v4/v6.4): §3.1a (durasi based on event, pace Peraliya 1,994, kombinasi terkunci map-timeline, what-if 60–90 dtk, G0), format `episode` di §1.4/§3.1, tempo EN terukur di §3.1 (2,503 speed 100; Peraliya 1,994); perbaikan lanjutan atas review Opus pipeline-depan (F1–F7: kontrak format §10 mengikat map-timeline, bahasa/register per episode, tempo EN speed ~80 belum terukur, hook ±30 kata, durasi narasi vs episode, audit baris SPEKULASI, Niat visual tidak memilih gambar panel, teks layar non-narasi di naskah, `Est. dtk = kata ÷ tempo`).

Empat prinsip yang mengikat seluruh skill:

1. **Bahan menentukan gerbang.** FAKTA hanya memakai isi lembar fakta; FIKSI hanya memakai isi story bible; tidak ada bahan dari ingatan, karangan yang menyamar fakta, atau "kebenaran puitis".
2. **Keputusan diambil di depan.** Jenis, mode tutur, register, bahasa, dan diksi diputuskan dan dicatat sebelum satu baris pun ditulis.
3. **Naskah dikunci lewat gerbang.** Belum jadi sebelum lolos §7, termasuk uji kontras mode bila ada dua versi atas fakta yang sama.
4. **Verdict user adalah kunci terakhir.** Naskah yang lolos semua cek internal tetap belum terkunci sebelum ditunjukkan ke user dan disetujui (§7.4); penilaian user mengalahkan metrik.

## 0. Alur kerja (ringkas)

1. **Intake** — tanya/catat: topik, kanal, bahasa, durasi, jenis, mode, register, tersedia/tidaknya riset (§1).
2. **Riset → lembar fakta** (FAKTA) atau **story bible** (FIKSI) — §2, `references/lembar-fakta.md`, `references/fiksi.md`.
3. **Etika & kebijakan** dicek dari bahan (§8, `references/etika-kebijakan.md`).
4. **Cek panjang vs fakta** (§3.2), lalu **header keputusan** (§1.4).
5. **Peta beat** → **hook** → **tabel baris** → **naskah bersih TTS** (§4–§6, §10).
6. **Gerbang** (§7): `python3 scripts/naskah_cek.py lint|ukur|kontras <berkas>`; uji baca-keras; persetujuan user.

Untuk Shorts ≤60 dtk dan segmen kecil, pakai jalur ringan §3.3 (lembar fakta 3 kolom, tanpa peta beat bertabel).

## 1. Tiga sumbu keputusan (dicatat di header sebelum menulis)

Tiga sumbu **independen**: jenis tidak menentukan register; mode tidak menentukan register. Kombinasi apa pun sah selama gerbang jenisnya dipenuhi. Tambahan sumbu pencatat: **bahasa** (ID atau EN).

### 1.1 Sumbu JENIS — menentukan gerbang bahan

| Jenis | Bahan | Gerbang bahan | Yang boleh | Label wajib |
|---|---|---|---|---|
| **FAKTA** | Peristiwa/tokoh nyata | Lembar fakta ≥2 sumber independen per fakta (§2) | Susun ulang urutan, ritme, sensorik umum bertanda | Sumber di deskripsi; "rekonstruksi" bila DRAMATIS |
| **FIKSI-MURNI** | Karangan penuh | Story bible: aturan dunia, tokoh, kronologi, konsistensi (`references/fiksi.md`) | Dialog, isi batin, narator orang pertama, kejadian rekaan | "Cerita fiksi" di 15 dtk pertama atau deskripsi |
| **FIKSI-BERBASIS-NYATA** | Karangan yang terinspirasi kejadian nyata ("inspired by") | Story bible + catatan **anonimisasi** (nama, tempat, waktu, ciri diubah) | Seperti fiksi murni, **dengan** pagar pencemaran nama baik | **Disclaimer wajib** di naskah (baris awal) dan di deskripsi; tidak pernah disajikan sebagai benar |

Aturan fakta penuh (lembar fakta, dua sumber, tak ada isi batin karangan sebagai fakta, kutipan terdokumentasi saja) berlaku **penuh hanya untuk FAKTA**. FIKSI-BERBASIS-NYATA bukan jalan pintas untuk menyajikan klaim tentang orang nyata tanpa bukti: konten tidak boleh mencemarkan atau dapat dikenali sebagai tuduhan terhadap orang/korban nyata (`references/fiksi.md` §3). Bila yang dimaui adalah cerita tentang orang nyata yang bisa dikenali, itu FAKTA, bukan fiksi.

### 1.2 Sumbu MODE TUTUR — hanya untuk FAKTA

Dua mode yang **berbeda struktur**, bukan sekadar register. Detail, tabel kontras, dan checklist terukur: `references/mode-tutur.md`.

| | **DOKUMENTER** | **DRAMATIS** |
|---|---|---|
| Hook | Pertanyaan / taruhan (pernyataan fakta tajam) | **Cold open**: adegan puncak in medias res, lalu putar balik |
| Urutan | Kronologis **dengan konteks**; bab per tema/waktu | Adegan demi adegan; sesudah cold open → mundur → maju |
| Kala | Lampau (kini hanya untuk bingkai) | Kini untuk adegan rekonstruksi |
| Eksposisi | Berhenti dan menjelaskan mekanisme/sebab | Minimal, dijahit ke dalam adegan |
| Sumber | **Atribusi dalam kalimat** (padat) | Di label layar + deskripsi; dalam kalimat hanya untuk isi batin/klaim rawan |
| Kutipan | Dibaca narator dengan atribusi | Dirender sebagai **dialog** bertanda penutur (kutipan terdokumentasi saja) |
| Pov | Narator analis, jarak | Orang ketiga dekat pada tokoh (kamera di bahunya) |
| Akhir bab | Jembatan: taruhan/pertanyaan bab berikut | **Cliffhanger** tiap bab |
| Sensorik | Secukupnya | Inti penulisan adegan |

**Dramatisasi bertanda (DRAMATIS saja, tokoh nyata).** Hanya tiga lapis yang boleh, semuanya diberi tag `rekon` di kolom catatan dan dihitung — lapis 1–2 (tak bersumber) **maks 15% baris**; lapis 3 bersumber, tiap barisnya menunjuk ID fakta dan memakai frasa kepemilikan:
1. **Lingkungan plausibel** — cuaca, cahaya, bunyi, tekstur yang konsisten dengan sumber (musim hujan → hujan di dedaunan). Bukan fakta baru tentang orang.
2. **Tindakan kecil konsisten sumber** — gerak yang mengikuti keadaan terdokumentasi (terikat di kursi → "tangannya meraba sabuk"). Tidak menambah keputusan, kata, atau akibat.
3. **Keadaan batin hanya dari catatan tokoh itu sendiri** (memoar/wawancara), dirumuskan sebagai miliknya: "Ia kelak menulis bahwa…", "Menurut penuturannya, …". Tidak dikarang, tidak diraba.

**Dilarang:** dialog karangan; isi batin sebagai fakta; motif/niat yang tak tercatat; tokoh sampingan bernama baru; waktu, warna, merek, nomor kursi yang tak ada di lembar fakta; adegan yang bisa dituduh menyalahkan pihak nyata. Label wajib: kartu layar **"Rekonstruksi dramatis berdasarkan kesaksian dan sumber yang tercantum"** di awal setelah cold open + kalimat yang sama di deskripsi.

### 1.3 Sumbu REGISTER — tingkat bahasa

ID: **formal · semi-santai · santai**. EN: **formal · conversational · casual**. Tiap register membawa kata ganti, kepadatan slang, target panjang kalimat, pola hook, dan contoh baris — profil lengkap di `references/profil-register.md` (angka tak terukur ditandai **[T]**). Register mengikat **seluruh** naskah; register break yang disengaja tepat satu (puncak) atau nol. "Begundalan" (ceplas-ceplos) dipindah ke lampiran profil-register: **tidak** dipakai untuk tragedi nyata atau korban.

Register diputuskan **sebelum** diksi, dan tidak menentukan jenis atau mode: DOKUMENTER santai dan DRAMATIS formal sama-sama sah.

### 1.4 Header keputusan (wajib; dicatat sebelum menulis)

```
# Naskah: <judul>
JENIS: FAKTA | FIKSI-MURNI | FIKSI-BERBASIS-NYATA
MODE TUTUR: DOKUMENTER | DRAMATIS | — (fiksi)      REGISTER: formal | semi-santai | santai   BAHASA: ID | EN
Format target: shorts | segmen (1–5 mnt) | mid-form (5–10 mnt) | panjang (10–20 mnt) | episode (map-timeline — durasi mengikuti event, tanpa patokan menit; lihat §3.1a)
Durasi target: <mnt> · Anggaran kata: <n> (tempo <x> kata/dtk [asal tempo]; jeda +<y>%)
  # Tempo = pace terukur suara narator terkunci (dari vo-manifest produksi sebelumnya, ≥20 unit; skill produksi-vo). 2,3 hanya bila suara belum pernah diukur, dan gerbang §7.1 menandainya `tempo-asumsi`. (perbaikan C5/A7, 2026-12-03)
  # Map-timeline: durasi target BERASAL dari bobot event (kedalaman × pentingnya × validitas, map-timeline §6) — bukan dari tabel format §3.1; tempo = pace Peraliya 1,994 kata/dtk (§3.1a). Tulis DUA angka: `Durasi narasi: <dtk> (bicara <dtk> + jeda <y>%)` dan `Durasi episode: ditetapkan shot list (G3)`.
Diksi: kata ganti …; slang …; kalimat …; hindari …
POV/kala: <mis. orang ketiga jarak, lampau | orang ketiga dekat, kini | orang pertama, lampau>
Hook: <pertanyaan | cold open | pengakuan | …> (§4)
Narator (antarmuka, dikunci per seri): <suara>   Penutur & penanda: <bila berdialog>
Clip-On: <nama clip-on + mode terpilih + kelas bukti (§1.5)> | —
Meteran / objek loop: <bila ada>
Bahan: lembar-fakta-<slug>.md (lolos §2 tgl …) | story-bible-<slug>.md
Referensi analisis: <berkas laporan video-analyzer / script-analyzer / audio-analyzer + temuan yang dipakai (§9)> | —
Etika/kebijakan: <ringkasan §8: label AI, label rekonstruksi/fiksi, pagar>
Status: BELUM | TERKUNCI
```

Mengubah keputusan di tengah penulisan hanya dengan mencatat alasannya di header.

### 1.5 Sumbu tempel: CLIP-ON STYLE (opsional)

Selain tiga sumbu, sebuah produksi boleh memasang **satu clip-on style** dari seri Video Creator Clip-On Style (skill `video-creator-clip-on-style` + satu folder `video-creator-clip-on-<nama>` per gaya; tersedia: fern, johnny-harris, kurzgesagt, vox). Clip-on dipilih oleh user/produksi dan dicatat di header (§1.4, baris `Clip-On:`). Tanpa clip-on, skill ini berjalan persis seperti sebelumnya — clip-on adalah tempelan, bukan syarat.

**Yang dikonsumsi skill ini dari clip-on** (sisi naskah saja; sisi visual/pacing/thumbnail adalah urusan video-creator):

- **Mode terpilih + target angka** dari spektrum mode clip-on: WPM sasaran menjadi masukan tempo di header (dicatat asalnya: "tempo dari clip-on <nama>"); CPM/porsi beat menjadi sasaran kepadatan adegan dan pembagian bab di peta beat (§5).
- **Target struktur**: urutan beat, pola hook, dan aturan tutup clip-on menjadi batasan peta beat dan varian hook — dipilih **di antara pola yang sah menurut §4**; doktrin hook §4 tetap berlaku penuh, clip-on tidak menciptakan pengecualian.
- **Rumus judul** clip-on (bila ada) dipakai di §10 butir 7 (Label dan deskripsi).

**Kelas bukti mengatur apa yang boleh menjadi target** (kelas dinyatakan di tiap clip-on): **TERUKUR / CAMPURAN** — angka boleh menjadi target penulisan dan dibandingkan di `## Hasil gerbang` (deviasi dicatat dengan alasan). **KESAN** — hanya pola kualitatif (struktur, teknik, tells) yang boleh dipakai; **angka kanal KESAN dilarang menjadi target**, dan slot `[BELUM TERUKUR]` pada clip-on tetap kosong di naskah ini — jangan diisi dari kesan.

**Aturan konflik (urutan menang):** aturan fakta (§1.1, §2) → gerbang persetujuan user (§7.4) → keputusan JENIS/MODE TUTUR/REGISTER skill ini (§1.1–1.3) → clip-on. Clip-on **tidak pernah** mengubah fakta, menambah bahan, atau memutuskan mode/register menggantikan §1; bila sebuah clip-on menyiratkan mode atau register tertentu, catat sebagai **usulan** di header — keputusan tetap lewat proses §1. Bila clip-on menuntut WPM yang berbeda dari pace suara, keputusannya adalah mengubah `speed` TTS di `produksi-vo`, bukan menambah/mengurangi kata (perbaikan C5/A7, 2026-12-03). Target clip-on berstatus **[T]** sampai sebuah produksi yang memakainya lolos gerbang dan angkanya dibandingkan.

## 2. Gerbang masuk: lembar fakta (FAKTA) atau story bible (FIKSI)

Naskah **tidak mulai** sebelum bahan lolos gerbangnya. Prosedur riset lengkap, templat, definisi "independen", dan perlakuan konflik: **`references/lembar-fakta.md`**. Laporan analisis (§9) **bukan** bahan gerbang ini — ia tidak menggantikan lembar fakta dan tidak pernah menjadi sumber fakta. Ringkasan kunci:

- **Hierarki sumber:** (1) primer — memoar, wawancara langsung, laporan resmi/pengadilan/investigasi, arsip; (2) jurnalisme bereputasi dengan reportase sendiri; (3) sekunder — ringkasan, ensiklopedia, agregator. Fakta penting wajib bertumpu pada ≥1 sumber tingkat 1–2.
- **"Independen"** = dua sumber yang tidak saling menyalin dan tidak berasal dari satu rantai kutipan. Dua artikel yang sama-sama merujuk satu memoar = satu rantai (hitung satu); wikipedia + salinannya = satu. Memoar + laporan resmi = dua.
- **Konflik** (angka **dan peristiwa**: siapa, kapan, urutan, penyebab): jangan pilih diam-diam. Pilihan berurutan: kisaran/kualitatif → atribusi per sumber ("sumber A menyebut…, sumber B…") → buang dari naskah. Konflik dicatat di tabel konflik.
- **SATU SUMBER** hanya masuk dengan rumusan berjarak; kerapatan dibatasi (§6.3).
- **Palet sensorik & zona rekonstruksi** (untuk DRAMATIS): detail indra yang **dilaporkan tokoh sendiri** dicatat sebagai fakta bersumber; detail plausibel lain ditandai **BUKAN FAKTA** dan dipakai konsisten.
- **Fiksi:** story bible, bukan lembar fakta (`references/fiksi.md`): aturan dunia, tokoh, kronologi, aturan konsistensi, larangan.
- **Mode ringan** (naskah <10 mnt atau Shorts): tabel 3 kolom `# | Fakta | Sumber(×2) | Status` + tabel konflik; templat lengkap hanya untuk ≥10 mnt.

Gerbang masuk lolos bila: setiap fakta ≥2 sumber independen atau bertanda SATU SUMBER; konflik tertulis; data visual (bila tokoh nyata digambar) bertanda BUKAN FAKTA untuk yang tak disebut sumber; cek §8 selesai. Satu butir gagal → perbaiki bahan dulu. Menulis di atas bahan yang belum lolos = dilarang (§10).

**Produksi map-timeline — gerbang G0.** Selain lembar fakta di atas, naskah map-timeline tidak mulai sebelum **direktori event disetujui Skipper (gerbang G0 map-timeline §3.1)** — daftar event per negara beserta bobot D×I×V ditunjukkan dan disetujui dulu; naskah/VO tidak dieksekusi sebelum daftar disetujui. Naskah hanya memakai event yang lolos seleksi L5 map-timeline ("tidak ada perubahan yang terlihat di peta, berarti tidak masuk").

## 3. Format dan anggaran panjang

### 3.1 Anggaran kata

`kata = durasi_dtk × tempo × (1 − jeda)`; **Tempo = pace terukur suara narator terkunci** (dari vo-manifest produksi sebelumnya, ≥20 unit; skill `produksi-vo`); 2,3 hanya bila suara belum pernah diukur, dan gerbang §7.1 menandainya `tempo-asumsi` (perbaikan C5/A7, 2026-12-03). Tempo acuan **ID 2,3 kata/dtk** (terukur pada satu narator TTS di proyek sebelumnya: 0,431 dtk/kata) dan **EN: Helio speed 100 terukur 2,503 kata/dtk; pace Peraliya (Helio ID, speed 100) 1,994 kata/dtk** — untuk produksi map-timeline tempo yang dipakai adalah pace Peraliya **1,994 kata/dtk** (≈ speed ~80, ukur ulang dari WAV nyata), BUKAN 2,5 (lihat §3.1a); jeda dirancang +10–15% (`[HENING]`, napas antar bab). Suara lain: **ukur** dari rekaman jadi (Σ durasi bicara ÷ Σ kata, ≥20 baris) dan hitung ulang; sebelum rekaman, pakai acuan dan catat asalnya di header. Suara TTS yang dilambatkan (−5%) memotong kata ±5%.

| Format | Durasi | Kata ID / EN (jeda 12%) | Struktur | Fakta berumus minimum* |
|---|---|---|---|---|
| **Shorts** | ≤60 dtk | 110–125 / 120–135 | Hook ≤3 dtk → taruhan → 2–3 beat → payoff; tanpa bab; 1 gagasan | 5–7 |
| **Segmen** | 1–5 mnt | 280–560 / 300–600 | 1–2 bab; hook + 1–2 beat + penutup | 14–28 |
| **Mid-form** | 5–10 mnt | 600–1.200 / 650–1.300 | 3–5 bab ±1,5–2 mnt | 30–60 |
| **Panjang** | 10–20 mnt | 1.200–2.400 / 1.300–2.600 | 5–8 bab ±2–4 mnt (±300–550 kata) | 60–120 |
| **Episode (map-timeline)** | mengikuti event (§3.1a) | kata = durasi NARASI (dari bobot D×I×V event yang dinarasikan) × tempo header × (1 − jeda) | 6 jendela + event yang G0 tetapkan untuk DINARASIKAN; event inventaris lain hanya entri daftar timeline (ditulis story-and-shots di shot_plan.json, bukan jadi baris narasi); tanpa patokan menit | semua event yang G0 tetapkan untuk dinarasikan |

\*Heuristik **[T]**: ±20 kata per fakta berumus (DOKUMENTER dengan segmen konteks: ±18). Perkiraan, bukan kuota.

### 3.1a Anggaran kata untuk produksi map-timeline ("World When") — MENGIKAT

Untuk episode map-timeline, **durasi BUKAN patokan tetap** — durasi mengikuti event (map-timeline §6, keputusan Skipper 2026-12-07): bobot tiap event = kedalaman × pentingnya × validitas; durasi tiap jendela sebanding dengan bobotnya; total durasi = jumlahnya. **Patokan ±12 menit MATI** — jangan pernah menulis naskah map-timeline menuju target 12 menit, dan jangan memakai baris "Panjang (10–20 mnt)" tabel §3.1 sebagai batas atas episode (pilot 1204: ±40 menit).

- **Tempo:** sasaran pace = pace Peraliya **1,994 kata/dtk** (Helio ID, speed 100 — basis kanon, map-timeline §6). Narasi EN: Helio speed 100 terukur **2,503 kata/dtk**; pace disamakan dengan menurunkan `speed` di produksi-vo (≈80), BUKAN dengan menambah kata (§1.5). **Pace Helio EN pada speed ~80 belum pernah diukur** — sampai ada vo-manifest EN (≥20 unit), header mencatat `tempo 1,994 [asal: Peraliya ID speed 100; Helio EN speed ~80 BELUM TERUKUR]` dan §7.1 menandai butir tempo `tempo-asumsi`. Anggaran kata = durasi narasi × tempo header × (1 − jeda). Angka 2,5 hanya pace EN speed 100 dan **bukan** tempo map-timeline. Ukur dengan `--tempo 1.994` (bawaan skrip 2,3 TIDAK berlaku untuk map-timeline).
- **Kombinasi map-timeline:** JENIS FAKTA dan MODE DOKUMENTER (map-timeline §3.4); narator Helio (dikunci per seri, map-timeline L2). **Bahasa dan register TIDAK dikunci format** — diputuskan per episode di P0 sebelum naskah ditulis dan dicatat di header (map-timeline L2: EN/ID setara). Pilot 1204: EN, formal (Skipper 2026-12-07). Mode DRAMATIS (termasuk tiga lapis dramatisasi bertanda §1.2 dan tag `rekon=`) **tidak dipakai** untuk map-timeline — doktrin fakta map-timeline L6 melarang dialog karangan dan sifat tokoh tanpa atribusi.
- **What-if:** hanya segmen penutup **60–90 detik, berlabel jelas sebagai spekulasi, di luar narasi faktual** (map-timeline L4) — tidak pernah seri sendiri selama mode faktual belum lolos aturan stop. Segmen what-if ditulis sebagai bab penutup terpisah. Baris yang mengucapkan labelnya bertag `[jenis=DISCLAIMER; ...]`; baris isi what-if bertag sesuai fungsinya (EKSPOSISI/JEMBATAN) dengan kolom Sumber `SPEKULASI — premis: <ID fakta>`. Audit fakta §7.1 memeriksa baris SPEKULASI dengan dua syarat: (a) premisnya menunjuk ID lembar fakta; (b) kalimatnya berbentuk pengandaian (EN: would / might / could have; ID: seandainya / mungkin) — tidak ada kalimat indikatif yang menyatakan kejadian rekaan sebagai fakta, dan tidak ada ID fakta yang ditempel pada kalimat rekaan. Durasi what-if dihitung terpisah dari narasi faktual dan harus jatuh di 60–90 dtk pada tempo header. Label layarnya dicatat di §10 butir 7.
- **Seleksi event (L5):** hanya event yang lolos "tidak ada perubahan yang terlihat di peta, berarti tidak masuk" yang masuk peta beat (§5.1) — event yang tidak menghasilkan perubahan batas atau panah/jejak tidak ditulis menjadi bab.
- **§3.2 untuk map-timeline:** bila fakta tidak menopang durasi, langkah 3 ("pendekkan target") diganti **seleksi event di gerbang G0** — durasi mengikuti event yang disetujui, bukan target menit yang dipotong.
- **Kontrak format §10 berlaku penuh — map-timeline tidak punya format naskah sendiri.** Setiap naskah map-timeline, termasuk naskah perluasan/perdalaman atas naskah yang sudah disetujui, memakai header §1.4 dan susunan §10 apa adanya: judul bagian persis (`## Peta beat`, `## Tabel baris`, `## Tabel setup → payoff`, `## Naskah bersih untuk TTS`, `## Daftar pelafalan`, `## Label dan deskripsi`, `## Hasil gerbang` — tanpa nomor di depan, tanpa keterangan di belakang), kolom tabel baris persis `ID | Bab | Narasi / Dialog | Catatan sutradara | Niat visual | Sumber | Kata | Est. dtk`, ID `S<nn>`, dan tag hanya dari kosakata §6.6 (hook ditandai di peta beat, bukan dengan tag `jenis=HOOK`). Perluasan atas naskah terkunci adalah pengulangan §7 penuh (§9), bukan dokumen lepas. `naskah_cek.py lint` dan `ukur` WAJIB dijalankan dan keluarannya ditulis di `## Hasil gerbang`; lint/ukur yang membaca 0 baris berarti format salah, BUKAN lolos.
- **Nama gerbang mengikuti map-timeline §3.1** (P0, G0 inventaris, G1 lembar fakta, G2 naskah, G3 shot list, G-ENGINE, G-VO, G4 rough cut, G5 final). Naskah tidak menomori ulang gerbang; status gerbang di `## Hasil gerbang` memakai nama-nama itu.
- **Naskah menganggarkan durasi NARASI saja (bicara + jeda tertulis).** Waktu tanpa narasi — sapuan tahun 10–20 dtk antarjendela, momen napas peta, transisi panel → peta — dianggarkan story-and-shots dan dijumlahkan di shot list menjadi durasi episode. Bila target menit dari Skipper tidak menyebut apakah ia durasi narasi atau durasi episode, TANYAKAN sebelum menulis — jangan pilih diam-diam.
- **Niat visual dan kartu layar TIDAK memilih gambar panel.** Gambar panel map-timeline diputuskan di story-and-shots menurut map-timeline §4–§5 (satu gaya: lukisan asli Delacroix + still AI ala Delacroix). Kolom Niat visual hanya menulis `[beat=…; bunyi=…]` + apa yang harus terlihat (wilayah, panah/jejak, marker, benda) — tanpa menamai lukisan, foto, atau manuskrip tertentu. Label layar untuk gambar di §10 butir 7 disusun SESUDAH shot list G3, dari gambar yang benar-benar dipakai; sebelum itu bagian itu hanya memuat label non-gambar (garis perkiraan, catatan data peta, label what-if).
- **Teks layar non-narasi BUKAN ditulis di naskah — pemiliknya story-and-shots** (diputuskan Opus 2026-12-08 atas delegasi Skipper; **PEMBALIKAN** perbaikan 19:36 yang menambahkan sub-bagian `### Entri daftar timeline` dan `### Teks panel` ke `## Label dan deskripsi` — kedua sub-bagian itu **DIHAPUS** dari kontrak naskah map-timeline). Naskah hanya memuat kata-kata yang diucapkan. Teks rel/panel ditulis story-and-shots di shot_plan.json pada entri baris tempat event masuk (`event.rel.tanggal/teks`, `event.ticker`, `event.panel.judul/teks`, `event.sumber_baris` wajib) dan diperiksa gerbang G-teks sebelum render (otomatis: `sumber_baris` ada; nama polity cocok daftar 134 polity peta v4; tanggal ticker cocok tanggal rel; teks rel ≤2 baris pada lebar 224 px. Dibaca agen: tidak ada fakta di teks layar yang tidak ada di baris sumber naskah — naskah v3.2 patokan fakta, G-teks tidak menambah fakta baru). **Isi teks panel MASIH menunggu keputusan Skipper** (salinan baris narasi vs deskripsi pendek tersendiri) — kepemilikan tidak berubah di kedua skenario. Kredit gambar dan label "AI generated" diisi story-and-shots sesudah gambar dipilih. Panjang maksimum label rel dan judul panel mengikuti mockup v6.4 (rel 224 px, judul Alegreya 25 bold) — ukur dari mockup bila belum tercatat; jangan dikarang.

### 3.2 Aturan panjang vs fakta (tidak ada padding)

Bila lembar fakta tidak mampu menopang durasi target, urutan tindakan **wajib**:

1. **Riset tambahan** — cari fakta baru bersumber (§2) yang memang relevan.
2. **Segmen konteks / penjelas** (DOKUMENTER) — latar, mekanisme, "mengapa begitu", perbandingan; **setiap segmen konteks wajib bersumber** dan dicatat di lembar fakta sebagai fakta konteks.
3. **Pendekkan target** — turunkan durasi/format, dan catat di header.

**Dilarang:** pengulangan, ringkasan berulang, sensorik karangan, rekayasa adegan, atau klaim baru demi mengisi waktu. DRAMATIS tidak boleh memanjang lewat adegan rekaan; ia hanya bisa memanjang lewat palet sensorik terdokumentasi (tidak lewat langkah 2 dokumenter, kecuali konteks ringkas di bab awal).

### 3.3 Jalur ringan (Shorts dan segmen)

Lembar fakta 3 kolom; header ringkas (jenis, mode, register, bahasa, durasi, hook); tanpa peta beat bertabel — cukup baris satu `Hook → Taruhan → Beat1..3 → Payoff` dengan fakta ID tiap beat; tabel baris + naskah bersih TTS tetap wajib. Hook Shorts mengikuti §4.4. Shorts tanpa kilas balik visual.

## 4. Doktrin hook (satu doktrin untuk semua mode)

### 4.1 Prinsip

Hook = **15 detik pertama** (≈ 15 × tempo header kata: ±35 pada 2,3; ±38 pada 2,5; **±30 pada pace map-timeline 1,994**) memuat (a) subjek dan (b) taruhan/pertanyaan yang belum terjawab; (c) **janji** yang akan dibayar menyusul paling lambat di 30 detik pertama. Tidak ada: sapaan panjang, ucapan terima kasih, "di video ini kita akan…", ajakan subscribe, biografi datar ("Di [kota], lahir seorang…"). Satu kalimat sapaan boleh hanya bila register santai dan disusul taruhan dalam kalimat berikut. **"Hook tidak boleh turun"** diukur: tidak ada baris dalam 30 detik pertama yang lebih datar (tanpa taruhan/gambar/pertanyaan) daripada baris pertama.

**Kepadatan komposisi pembuka (H-4, ditanam 2026-12-05 dari review pola Peraliya).** Kepadatan hook diukur pada komposisi, bukan jumlah kata: (i) tiap baris dalam 30 detik pertama menambah DIMENSI baru — peristiwa, skala, sebab, akibat, atau pertanyaan; baris yang menyatakan ulang dimensi baris sebelumnya dari sisi komplementernya (mis. "1.700 di atasnya" → "150 selamat") dihitung pengulangan dimensi, bukan fakta baru; (ii) NOL baris meta di 3 baris pertama — baris yang isinya metode, daftar jenis sumber, atau janji ruang lingkup tanpa objek bukti ("dari catatan resmi, laporan penyelidikan, dan penuturan…") dilarang di posisi itu; janji ruang lingkup ditulis sebagai daftar OBJEK BUKTI yang akan dilihat penonton; (iii) angka taruhan atau faktor pembeda tidak ditaruh di ekor kalimat sesudah klausa sebab + frasa tempat kabur — ia membuka baris pertama atau paruh pertamanya. Penegakan: (ii) FAIL; (i) dan (iii) masing-masing WARN, keduanya terlanggar = FAIL. Kasus kanonik: baris janji Peraliya lama memakai 30% katanya untuk daftar jenis sumber tanpa satu pun fakta peristiwa.

### 4.2 Hook per mode

- **DOKUMENTER → pertanyaan/taruhan, atau hasil-dulu.** Satu fakta anomali konkret (angka+tempat+waktu) → pertanyaan yang belum dijawab → janji ruang lingkup. Hasil-dulu: 1–3 baris hasil/akibat terdokumentasi dalam kala lampau, lalu pertanyaan "bagaimana". Tanpa adegan kala kini rekaan (itu cold open) (perbaikan C2/A1-A3, 2026-12-03). Contoh bentuk: *"Dari sembilan puluh dua orang di pesawat itu, satu yang hidup. Bagaimana?"*
  - **Apa–di mana–kapan lengkap (H-3, ditanam 2026-12-05 dari review pola Peraliya).** Dalam 30 detik pertama, teks terucap wajib menjawab tiga soal: APA — peristiwa beserta agennya dinamai (kata "tsunami", bukan "laut datang mengambilnya"); DI MANA — nama tempat spesifik subjek (bukan frasa umum "di tepi laut"); KAPAN — tanggal/tahun, atau penanda era yang tidak ambigu. Menahan satu unsur hanya sah sebagai misteri yang DITANDAI: satu unsur ditahan, dua lainnya tertambat, dan penahanannya dicatat di peta beat. Menahan ketiganya sekaligus adalah cacat, bukan misteri. FAIL di §7.1. Kasus kanonik: pembuka Peraliya lama menahan semuanya — subjek anonim "sebuah kereta", tanggal baru di baris ke-4, nama Peraliya baru di baris ke-8.
  - **Pertanyaan terucap: pengamin & pengait (H-2, ditanam 2026-12-05 dari review pola Peraliya).** Pembuka DOKUMENTER memuat ≥1 pertanyaan TERUCAP — pengamin (anggapan lazim/aman yang penonton amini, lalu teks mematahkannya) atau pengait (pertanyaan poros yang jawabannya adalah isi film). Di luar pembuka, tiap bab diakhiri atau dibuka dengan ≥1 pertanyaan terucap atau ketegangan terbuka yang bernama; pertanyaan tidak ditanam menempel sesudah kalimat simpulan kutipan tokoh (beri hening), dan pertanyaan di dekat korban tidak boleh terdengar menyalahkan korban. Cara ukurnya di §6.6; penegakannya di §7.1. Kasus kanonik: naskah Peraliya lama memuat 6 tag `kait=PERTANYAAN` tetapi 0 kalimat tanya terucap dalam 44 baris.
- **DRAMATIS → cold open.** 2–5 baris adegan puncak, kala kini, langsung ke aksi/indra; dipotong tepat sebelum jawaban; lalu **putar balik** (penanda eksplisit: judul/kartu + satu kalimat "sehari sebelumnya"/"Untuk memahami…") dan baris janji.
- **FIKSI:** pengakuan + identitas minimal + anomali pertama (orang pertama), atau cold open adegan (orang ketiga). Disclaimer FIKSI-BERBASIS-NYATA di 15 dtk pertama (§1.1) — pendek, tidak mengubah tensi.
- **"Bayangkan…" / "Imagine…"** (orang kedua imersif) adalah **satu pilihan** untuk mode apa pun, bukan kewajiban dan **bukan** default; pakai sekali per video; jangan untuk korban yang masih hidup bila terdengar menjadikan penderitaan hiburan.

### 4.3 Tiga pembuka

Tulis **3 pembuka berbeda** (format berbeda) dan catat dua yang tak terpilih di bawah naskah sebagai varian; pilih yang paling kuat lewat **uji taruhan** (bila subjek bisa diam saja tanpa akibat, taruhannya lemah — cari lain dari fakta). Tulis payoff dulu, hook sesudahnya: janji hook = apa yang dibayar di akhir. Clickbait (janji lebih besar dari isi) dilarang.

**Uji pembeda (H-1, ditanam 2026-12-05 dari review pola Peraliya).** Sebelum memilih pembuka, tuliskan satu kalimat dari lembar fakta — "yang membuat peristiwa ini berbeda dari peristiwa sekelasnya" (superlatif terdokumentasi, anomali yang tidak dimiliki peristiwa sejenis, atau kontras terdokumentasi). Pembuka terpilih wajib memuat faktor pembeda itu, atau turunannya yang konkret, di dalam 15 detik pertama. Bila faktor pembeda berupa klaim berperingkat ("paling … dalam sejarah"), rumusan berjaraknya dari lembar fakta ikut serta ("disebut sebagai …"). Pembuka yang bisa dipindahkan ke peristiwa sekelas lain tanpa berubah satu kata pun gugur pada uji ini. FAIL di §7.1. Kasus kanonik: superlatif Peraliya ("disebut sebagai bencana kereta api paling mematikan dalam sejarah") muncul 0 kali dalam 44 baris naskah lamanya.

**Janji ruang lingkup dibayar tepat waktu dan utuh (S-4, ditanam 2026-12-05 dari review pola Peraliya).** Setiap unsur yang disebut dalam janji ruang lingkup (suara manusia, dokumen, tempat) wajib pertama kali dibayar pada ≤50% durasi naskah [T], dalam bentuk dan jumlah yang dijanjikan. Janji tidak boleh lebih besar dari bahannya: satu suara terdokumentasi dijanjikan sebagai satu suara, bukan "penuturan orang-orang yang selamat". WARN di gerbang; FAIL bila unsur janji tidak dibayar sama sekali. Kasus kanonik: janji "penuturan orang-orang yang selamat" (jamak) di Peraliya lama baru dibayar pada 80,8% kata naskah, oleh satu suara yang separuhnya diparafrase narator.

### 4.4 Konsistensi dengan skill lain (K2 vs K9)

Doktrin ini adalah **rujukan hook video panjang** (mid-form/panjang, mode apa pun). Skill clipper-ultimate untuk klip pendek statis (K2) memiliki larangan sendiri atas pembuka sapaan (lock #34) — cakupannya **hanya** klip K2. Skill ini mengikuti larangan itu pada **Shorts ≤60 dtk**: kalimat pertama = subjek + taruhan, tanpa sapaan. Untuk video panjang, sapaan tidak dilarang tetapi tidak dianjurkan; kalau dipakai, maks satu kalimat.

## 5. Struktur

### 5.1 Peta beat (wajib sebelum menulis, kecuali jalur ringan)

Satu baris per bab/segmen:
`Tekanan masuk | Peristiwa (satu) | Harga | Tekanan keluar (harus berubah) | Detail sensorik | Benda subteks | Kait keluar`. Biografi/fakta tambah: `Meteran | Taruhan bab`. Tiap bab mengubah tekanan, **dan** meteran atau taruhan; bab yang tidak mengubah apa pun dipotong atau digabung. Peta beat DOKUMENTER dan DRAMATIS atas fakta yang sama **harus berbeda** dalam unit bab (tema/waktu vs adegan), kait keluar (jembatan vs cliff), dan urutan (§1.2, `references/mode-tutur.md`). Untuk produksi map-timeline, peta beat hanya memuat event yang lolos seleksi L5 (lihat §3.1a).

**Kalimat poros (S-1, ditanam 2026-12-05 dari review pola Peraliya).** Peta beat menuliskan satu kalimat POROS — klaim sebab-akibat pusat film ("X gagal dijangkau, sehingga Y"). Kalimat poros, atau padanannya yang setia, wajib muncul sebagai TEKS TERUCAP; rangkaian baris yang hanya menyiratkannya tidak cukup. Detail pembanding yang membuat poros terlihat (yang lolos vs yang tidak, yang terhubung vs yang tidak) tidak boleh dibuang bila tersedia di lembar fakta. FAIL di §7.1. Kasus kanonik: naskah Peraliya lama tidak pernah mengucapkan bahwa kereta itu *gagal dijangkau* — dan detail tertajamnya (telepon tak terangkat sampai kereta berangkat; empat kereta lain yang terhubung lolos) ikut terbuang.

### 5.2 Kaidah umum

- **Meteran**: satu ukuran yang berubah (hari, uang, jarak, umur) dari lembar fakta; disebut ≥3 kali, tiap kemunculan punya insert visual; frekuensi: ±30 dtk di segmen pendek, minimal sekali per bab di mid/panjang.
- **Objek loop**: objek/angka pembuka kembali di penutup; setup di tengah; **kalimat penutup bisa dikutip**; bukan ringkasan moral.
- **Tabel setup → payoff** wajib: tiap payoff menunjuk baris setup.
- **Kurva tekanan**: ≥1 lembah tensi dan ≥1 beat bantal sesudah puncak; skala 1–5 buatan sendiri dicatat.
- **Fakta yatim**: pindahkan ke adegannya atau buang. Rantai = penempatan, bukan perataan bahasa.
- **Penempatan baris penjelas terhadap adegan puncak (S-2, ditanam 2026-12-05 dari review pola Peraliya)**: baris penjelas (`jelaskan=ya`) tidak membuka bab bertekanan 5 dan tidak menyela di antara baris kedatangan ancaman dan baris hantamannya. Tempatnya: akhir bab sebelumnya (sebelum adegan mulai) atau sesudah hantaman pertama. Kuota penjelas (K6) berlaku untuk naskah utuh, bukan per bab — bab puncak justru bab dengan kerapatan penjelas terendah. Di dalam bab puncak, urutan baris mengikuti kronologi akibat; penjelasan mekanisme yang bergerak mundur ditulis sebelum titik baliknya (ayat panduan). FAIL bila penjelas membuka bab bertekanan 5; WARN untuk sisipan di antara kedatangan dan hantaman. Kasus kanonik: di Peraliya lama, 3 dari 6 baris penjelas berada di bab puncak — satu membuka babnya, satu menyela di antara gelombang datang dan hantamannya.
- **Narasi tidak mengulang gambar**: narasi memasok yang tak bisa ditunjukkan (tanggal, sebab, angka, taruhan). Kilas balik visual hanya bila narasi tak sanggup; default Shorts dan ≤5 mnt tanpa kilas balik.
- **Teknik suasana** (pilih, catat): ironi dramatis · beat bantal · lembah tensi · teror→horor→jijik · subteks · suara dulu · klimaks di luar panggung · engsel waktu · jejak lingkungan · callback · memadatkan lalu melompat · masuk telat/keluar cepat · fakta kunci diisolasi · kalimat putaran · penutup paralel. **Audit generik:** bila suasana bisa diganti "kabut + cahaya lembut + ruangan sunyi" tanpa kehilangan, belum spesifik. Fabrikasi demi "kebenaran puitis" ditolak untuk FAKTA.
- **Mesin survival untuk biografi** (diangkat dari v1): pinjam meteran, engsel waktu, keputusan nyata, harga terukur, penutup paralel **hanya** dengan bahan lembar fakta; orang kedua tak boleh menyatakan isi batin tokoh nyata.

Rincian struktur per mode (bab, contoh peta beat, rewind, cliff): `references/mode-tutur.md`.

## 6. Penulisan baris

### 6.1 Granularitas baris (kontrak dengan TTS dan clipper)

**Satu ID = 1–2 kalimat, ≤ ~25 kata** (ID dan EN), satu napas bicara; tidak melintasi bab; dialog = satu ucapan. Nama/angka dalam ejaan benar di teks; ejaan-ucap hanya di daftar pelafalan. Baris >25 kata dipecah (kecuali kutipan terdokumentasi yang tak boleh dipotong — beri alasan di catatan).

### 6.2 Mesin kalimat

1. Satu ide per kalimat, rantai sebab-akibat; tulis untuk telinga, hindari klausa bersarang >2.
2. **Ritme mengatur tekanan**: kalimat memendek saat tekanan naik; penerapan penuh menambah ±20–35% kata — hitung di anggaran. Fragmen pendek sebagai pukulan (≤±1/3 kalimat per segmen, di puncak).
3. Satu detail sensorik konkret per adegan. DOKUMENTER: secukupnya; DRAMATIS: inti. Biografi: sensorik tidak boleh menciptakan fakta biografis.
4. Subteks benda: emosi dibawa benda, tidak diumumkan.
5. **Larangan kata penilaian sebagai kesimpulan emosi** ("mahal", "berharga", "menyakitkan"; EN: "heartbreaking", "incredible", "priceless") — ganti dengan akibat terukur/terlihat.
6. Dilema dua pilihan buruk **hanya** bila keduanya tercatat di sumber.
7. Hening tertulis: reveal/payoff ditandai di kolom catatan `jeda=1` (bukan di teks baris).
8. Target panjang kalimat dan kepadatan slang per register: `references/profil-register.md`. Angka v1 (7–11 kata/kalimat) hanya cek kewajaran untuk register santai/narasi pendek, bukan kuota global.
9. **Angka yang sama, rujukan berbeda (S-3, ditanam 2026-12-05 dari review pola Peraliya)**: bila satu angka muncul dengan ≥2 rujukan berbeda (orang, jarak, jumlah korban), kemunculan kedua dan seterusnya membawa penanda rujukannya di kalimat yang sama. Bila dua angka berujukan berbeda dapat dibaca penonton sebagai bertentangan (korban melebihi isi kendaraan), naskah menjelaskan celahnya di tempat angka kedua muncul — satu kalimat cukup — bukan membiarkannya menggantung sampai bab perdebatan, dan bukan menghapus salah satunya. WARN; FAIL bila pasangan angkanya dapat dibaca sebagai kontradiksi faktual. Kasus kanonik: "1.700" di Peraliya lama = orang di atas kereta, kilometer, dan korban meninggal — tanpa satu pun penanda rujukan.

### 6.3 Atribusi dan klaim satu sumber

SATU SUMBER masuk hanya dengan rumusan berjarak. **Variasikan** frasa atribusi (ID: "menurut penuturannya", "tercatat dalam…", "ia sendiri kelak menulis", "sumber lain menyebut"; EN: "by her own account", "records show", "she later wrote") dan **batasi kerapatan**: untuk DOKUMENTER, atribusi dalam kalimat adalah **PITA, bukan lantai (A-1, ditanam 2026-12-05 dari review pola Peraliya)**: 4,0–7,0 per 100 kata [T] DAN baris yang memuat penanda atribusi ≤ 1/3 jumlah baris [T]. K4 di bawah lantai menandakan klaim rawan kurang berjarak; di atas plafon menandakan narator membaca catatan kaki — keduanya penyimpangan; baris ber-atribusi >50% = FAIL. Posisi: atribusi MENGIKUTI klaimnya (klaim dulu, sumber sesudahnya atau pindah ke kartu layar/deskripsi); baris yang DIBUKA formula atribusi maksimal 1 dari 5 baris [T], dan tidak pernah di dalam jendela hook, kecuali atribusinya sendiri adalah beritanya. DRAMATIS memindahkan sumber ke label layar dan deskripsi, dan memakai atribusi dalam kalimat hanya untuk isi batin dan klaim rawan (≤2,5/100 kata). Bedakan SATU SUMBER yang tak kontroversial (jabatan, gelar) dari yang rawan; yang rawan wajib berjarak.

**Kekuatan atribusi tidak melebihi tingkat sumber (F-1, ditanam 2026-12-05 dari review pola Peraliya).** Rumusan atribusi tidak boleh menyatakan otoritas lebih tinggi daripada status sumber di lembar fakta: sumber tingkat 3/ensiklopedia/satu rantai tidak menjadi "catatan resmi"; reportase yang mengutip sebuah dokumen tidak menjadi dokumennya ("laporan penyelidikan" hanya bila laporan itu sendiri tercantum sebagai sumber); satu rantai tidak menjadi jamak ("para sejarawan" untuk satu penulis). Atribusi yang menaikkan sumber adalah penyimpangan fakta, sejajar fakta di luar lembar. FAIL (kelas fakta) di §7.1. Kasus kanonik: Peraliya lama menyebut "catatan resmi" untuk fakta bersumber satu rantai ensiklopedia, dan "laporan penyelidikan" untuk reportase koran yang mengutip bukti penyelidikan.

**Atribusi harus menunjuk sumber yang bisa diperiksa (A-2, ditanam 2026-12-05 dari review pola Peraliya).** Frasa atribusi wajib menamai sumber yang terdaftar di lembar fakta — lembaga, orang, atau dokumen yang benar-benar ada di daftar sumber. Frasa berbentuk "catatan <peristiwa> itu", "catatan resmi" tanpa nama, dan sejenisnya adalah atribusi hampa dan dilarang: ia berbunyi hati-hati tanpa bisa diperiksa. Bila sumbernya satu rantai ensiklopedia, tuliskan apa adanya atau pindahkan ke deskripsi. WARN; menjadi FAIL bila frasa hampa menopang klaim SATU SUMBER atau klaim rawan. Kasus kanonik: enam frasa "catatan … itu" berbeda di Peraliya lama, tak satu pun menunjuk sumber yang bisa diperiksa.

### 6.4 Kutipan

Kutipan lisan terdokumentasi berbahasa asing **diterjemahkan** tanpa menambah nada, motif, atau penekanan; teks asli dan sumber dicatat di audit. **Batas: satu kutipan <15 kata per sumber**; tidak membacakan artikel/transkrip pihak lain; sisanya parafrase dengan kata sendiri. Mengarang kutipan dilarang. DOKUMENTER: kutipan dibaca narator dengan atribusi. DRAMATIS: kutipan terdokumentasi menjadi baris dialog `D<nn>` bertanda penutur — bukan dialog baru.

### 6.5 Nuansa per baris dan dialog (ringkas)

Baris membawa catatan sutradara dengan kosakata tetap: `emosi-batin · suasana · emosi · tempo · tekanan · jeda · volume · token-suara`; **emosi campuran = dominan + bocor** (`dominan: pasrah-sedih · bocor: takut (lewat getar suara)`). Untuk tokoh nyata, emosi batin hanya sebagai *tafsir akting* di kolom catatan dan konsisten dengan fakta; tak pernah di teks narasi/subtitle sebagai fakta. Tabel momen dialog, token suara, penanda penutur subtitle, dan kartu teks tanpa-suara: `references/dialog-subtitle-kartu.md`.

### 6.6 Tag baris (mesin-bacaan, di awal kolom catatan)

Format: `[jenis=…; kala=…; kait=…; putar=ya; rekon=…; jelaskan=ya; jeda=…]`.
`jenis`: ADEGAN · EKSPOSISI · ATRIBUSI · KUTIPAN · JEMBATAN · DISCLAIMER; `kala`: PRESEN · LAMPAU · NETRAL; `kait`: CLIFF · PERTANYAAN · — (DOKUMENTER: kait ulang `PERTANYAAN` minimal tiap ±90 dtk waktu ucap [T], boleh di tengah bab (perbaikan C2/A1-A3, 2026-12-03)); `putar`: ya pada baris yang memutar balik sesudah cold open; `rekon`: LINGKUNGAN · TINDAKAN (lapis 1–2, tak bersumber) · BATIN-SENDIRI (lapis 3, bersumber) — hanya DRAMATIS, dan hanya untuk detail yang **bukan** fakta bersumber (fakta bersumber tidak diberi `rekon`); `jelaskan`: ya (baris yang menjelaskan mekanisme/sebab); `jeda`: detik sesudah baris. Tag dihitung `scripts/naskah_cek.py ukur`. Tag adalah penilaian penulis dan bisa ditinjau user; metrik bebas-tag (atribusi, sensorik, tumpang-tindih 5-gram, jumlah baris D) dilaporkan berdampingan agar tag tidak menjadi satu-satunya bukti. **Ukur pertanyaan dari teks, bukan dari tag (H-2, ditanam 2026-12-05 dari review pola Peraliya):** tag `kait=PERTANYAAN` hanya sah bila baris itu sendiri memuat kalimat tanya, atau baris sisipan yang menempel padanya memuatnya; tag PERTANYAAN tanpa teks tanya dalam baris yang sama = temuan lint. `jarak_loop_maks` dilaporkan dalam dua angka — berbasis tag dan berbasis teks terucap; angka yang mengikat gerbang §7.1 adalah yang berbasis teks.

## 7. Gerbang kualitas

### 7.1 Daftar cek (semua lolos, hasil dicatat di akhir dokumen)

- [ ] **Header lengkap** (§1.4): jenis, mode, register, bahasa, format, diksi, hook, narator.
- [ ] **Audit fakta per baris**: tiap baris FAKTA menunjuk ID lembar fakta; 0 fakta di luar lembar; SATU SUMBER berjarak (dihitung sebagai n dari m baris berjarak, dari cek script-analyzer lapis (6) — F-3, ditanam 2026-12-05); tak ada klaim totalitas/negasi di luar lembar. **Kesetiaan parafrase (F-2, ditanam 2026-12-05 dari review pola Peraliya)** — audit per baris memeriksa empat hal: (a) cakupan ID; (b) RUJUKAN — kata ganti dan frasa penunjuk menunjuk objek yang sama dengan fakta sumbernya; (c) CAKUPAN — tempat, kuantifier, dan syarat di baris tidak lebih luas dari fakta sumbernya; (d) PENANDA — penanda perkiraan/turunan pada fakta ("±", "sekitar", "perkiraan", turunan aritmetika) tidak gugur di baris, dan angka turunan tidak ditulis sebagai angka terukur. **Kekuatan atribusi (F-1)**: label atribusi di teks tidak melebihi tingkat/status sumbernya di lembar fakta (§6.3). FIKSI: tiap baris konsisten dengan story bible; FIKSI-BERBASIS-NYATA: cek anonimisasi + disclaimer ada.
- [ ] **Hook** memenuhi §4 untuk modenya; 3 pembuka ditulis; janji hook dibayar di akhir; **uji pembeda H-1** lolos (faktor pembeda hadir di 15 dtk pertama); **apa–di mana–kapan H-3** lengkap di 30 dtk pertama (atau penahanan satu unsur tertanda di peta beat); DOKUMENTER: ≥1 **pertanyaan terucap H-2** di pembuka dan `jarak_loop_maks` berbasis teks ≤ ±90 dtk [T]; **nol baris meta H-4** di 3 baris pertama.
- [ ] **Register konsisten**; register break 0 atau 1 di puncak.
- [ ] **Mode terpenuhi** (§7.3): metrik mode di dalam pita masing-masing.
- [ ] **Humanize** (§7.2) lulus uji baca-keras (dilakukan manusia/ASR; agen menandai TIDAK TERUKUR bila tak bisa).
- [ ] **Ritme**: total kata cocok durasi target ±10% pada tempo §3.1; panjang kalimat dalam pita register; ≥1 fragmen per segmen di pukulan/penutup (FORMAL: ≥1 fragmen penekan per bab di titik puncak, 8–18% kalimat [T], plafon ≤1/3 kalimat per segmen (perbaikan C2/A1-A3, 2026-12-03)).
- [ ] **Tempo tertambat**: tempo header = pace terukur suara narator terkunci (vo-manifest, ≥20 unit; skill `produksi-vo`). Bila belum pernah diukur dan 2,3 dipakai, butir ini ditandai **`tempo-asumsi`** di `## Hasil gerbang` — lolos bersyarat, dan G-SCRIPT-IN/produksi-vo wajib mengukur ulang sebelum timing dikunci (perbaikan C5/A7, 2026-12-03).
- [ ] **Granularitas**: semua baris ≤ ~25 kata dan ≤2 kalimat (lint menandai keduanya).
- [ ] **Peta beat, setup→payoff, kurva tekanan** lengkap (kecuali jalur ringan); **kalimat poros S-1** tertulis di peta beat dan padanannya muncul sebagai teks terucap.
- [ ] **Nuansa terisi** untuk baris puncak; 0 kalimat menamai emosi sebagai kesimpulan.
- [ ] **Etika/kebijakan** (§8): label AI/rekonstruksi/fiksi/disclaimer ada; 0 detail grafis; 0 pembacaan verbatim.
- [ ] **Naskah bersih TTS** ada, identik dengan kolom narasi, tanpa arahan panggung; daftar pelafalan terpisah.
- [ ] **Clip-On** (bila terpasang, §1.5): nama + mode + kelas bukti tercatat di header; target angka kelas TERUKUR/CAMPURAN dibandingkan di `## Hasil gerbang` dengan deviasi beralasan; 0 target angka berasal dari clip-on kelas KESAN; 0 fakta/mode/register diubah oleh clip-on.

### 7.2 Humanize dan lint

Uji baca-keras; bersihkan kata sambung baku/AI, kalimat seragam, pembuka eksposisi datar. Lint **ditandai untuk keputusan manusia, bukan auto-gagal**, dan dijalankan oleh skrip dengan **batas kata** dan hanya pada kolom narasi + bagian naskah bersih (header dan tabel tidak dilint):

```
python3 scripts/naskah_cek.py lint naskah-<slug>.md --bahasa id|en
python3 scripts/naskah_cek.py ukur naskah-<slug>.md --bahasa id|en --tempo <tempo header>   # map-timeline: --tempo 1.994; bawaan skrip 2.3 hanya untuk suara ID yang belum diukur
python3 scripts/naskah_cek.py kontras naskah-A.md naskah-B.md --bahasa id
```

Daftar kata ID dan EN ada di skrip (`--tampilkan-daftar`) dan dirangkum di `references/profil-register.md`. Kata penilaian, klaim totalitas ("selalu", "semua", "satu-satunya", "pertama kali"; EN: "always", "never", "everyone", "first ever") wajib cocok dengan lembar fakta; "rumah sakit" tidak lagi ditandai "sakit".

### 7.3 Uji kontras mode (bila ada dua versi atas fakta yang sama, atau untuk memeriksa satu naskah)

Metrik terukur, pita, dan ambang kontras ada di `references/mode-tutur.md` §4 (K1 kala-kini %, K2 % adegan, K3 cold open ya/tidak, K4 atribusi per 100 kata, K5 cliffhanger, K6 baris penjelas, K7 baris dialog, K8 tumpang-tindih 5-gram). **Dua versi dinyatakan berbeda** hanya bila ≥5 dari 7 selisih memenuhi ambang **dan** tumpang-tindih 5-gram ≤20%; bila tidak, tulis ulang versi yang menyimpang — bukan dengan mengganti kosakata, tetapi dengan mengubah **struktur** (unit bab, urutan, kala, kait).

### 7.4 Gerbang persetujuan user (kunci terakhir)

Tunjukkan: naskah + header + tabel setup→payoff + audit fakta + hasil lint + hasil ukur/kontras + label etika. Status **TERKUNCI** hanya dengan persetujuan yang jelas. Verdict user mengalahkan metrik. **Maks 2 ronde revisi** per gerbang; sesudahnya beri pilihan (sederhanakan, potong, ubah rute), bukan ronde ketiga diam-diam. Sesi tanpa user: berhenti sebelum gerbang ini, status **BELUM**, laporkan butir yang menggantung.

## 8. Etika dan kebijakan (ringkas; rincian di `references/etika-kebijakan.md`)

- **Tragedi nyata:** hormati korban; tanpa sensasionalisasi penderitaan; tanpa detail grafis kematian/cedera (iklan terbatas); tidak menyebut identitas korban privat tanpa dasar publik; keluarga korban dipertimbangkan.
- **Penyintas hidup & yang masih anak/remaja saat kejadian:** gunakan sumber yang ia sendiri bagikan; tanpa isi batin karangan; visual tanpa wajah hasil AI untuk orang nyata; hindari detail yang membuka privasi (alamat, anak, kesehatan di luar yang ia publikasikan).
- **Tuduhan** terhadap perusahaan/orang nyata: hanya yang ada di putusan/laporan resmi, dengan atribusi ("penyelidik menyimpulkan…"); bukan opini tersembunyi.
- **Pengungkapan AI:** visual fotorealistis yang mengubah atau merekonstruksi peristiwa/orang nyata → aktifkan label "AI use" di Studio dan sebut di deskripsi; lebih aman: ilustrasi non-realistis, siluet, grafik. TTS dan bantuan naskah tidak wajib diungkap.
- **Konten tak autentik:** tiap video wajib punya sudut dan riset sendiri; jangan templat massal (variasikan hook, urutan beat, panjang, sudut); jangan membacakan artikel/transkrip orang (sintesis ≥3 sumber + sudut sendiri; satu kutipan <15 kata per sumber).
- **Label wajib:** FAKTA-DRAMATIS → kartu + deskripsi rekonstruksi; FIKSI → "cerita fiksi"; FIKSI-BERBASIS-NYATA → disclaimer (naskah + deskripsi).
- Ringkasan kebijakan platform bertanggal 2026-11-30 (dapat berubah — verifikasi ulang sebelum rilis).

## 9. Antarmuka

Masukan opsional: **clip-on style** (§1.5) — seri `video-creator-clip-on-style`; pada gerbang G-SCRIPT-IN produksi video-creator, clip-on menyuplai mode terpilih + target struktur + target WPM, dan skill ini menulis naskah terhadap target itu.
Masukan opsional: **laporan analisis** — playbook dari **video-analyzer**, temuan dari **script-analyzer**, dan resep dari **audio-analyzer** boleh masuk sebagai **bahan penulisan** (pola struktur, target angka terukur, resep suara) dan dicatat di header baris `Referensi analisis:`. Kedudukannya tegas: bahan analisis **tunduk pada lembar fakta / story bible** — ia menyuplai *cara menyajikan*, tidak pernah menjadi sumber fakta baru, tidak menambah klaim, dan tidak mengubah keputusan §1. Angka dari laporan analisis hanya boleh menjadi target bila kelas buktinya mengizinkan (prinsip yang sama dengan §1.5: TERUKUR/CAMPURAN boleh, KESAN kualitatif saja).
Standar bersama lintas skill (peta loudness, dua arti "42 karakter", peta gerbang naskah-terkunci, glosarium istilah yang bertabrakan): **`references/standar-lintas-skill.md`** — berkas kanonik; angka produksi di skill lain dibaca lewat peta itu, bukan ditebak.
Keluaran (§10) menjadi masukan: **clipper-ultimate** (jalur K9 video panjang mendelegasikan doktrin hook video panjang ke skill ini; konverter `scripts/naskah_to_clipper.py` membaca kolom tabel `ID | Bab | Narasi / Dialog | Catatan sutradara | Niat visual | Sumber | Kata | Est. dtk` dan bagian `## Naskah bersih untuk TTS` — **nama kolom dan judul bagian tidak boleh diubah**); skill produksi stickman/dokumenter/faceless mana pun (opsional). Bukan urusan skill ini: casting dan produksi suara (satu sumber suara per tokoh, kunci per seri), pelafalan final, produksi visual, timing subtitle, perakitan, dan QC. Perubahan sesudah terkunci hanya lewat pengulangan §7.

## 10. Format keluaran: `naskah-<slug>.md`

Susunan berkas (urutan dan judul bagian). Contoh lengkap yang lolos gerbang dan terbaca konverter clipper: **`examples/naskah-lentera-terakhir.md`** (fiksi murni, 13 baris, jeda tertulis 4,0 dtk).

1. **Header** (§1.4) + status.
2. `## Peta beat` — tabel §5.1 (jalur ringan: satu baris alur).
3. `## Tabel baris` — **kolom persis**: 

| ID | Bab | Narasi / Dialog | Catatan sutradara | Niat visual | Sumber | Kata | Est. dtk |
|---|---|---|---|---|---|---|---|
| S01 | 1 | "Dua puluh jam sesudah langit…" | [jenis=ADEGAN; kala=PRESEN; kait=—; jeda=1] dominan: tenang-berat | foto arsip dermaga, zoom pelan | F1 | 9 | 3,9 |

   ID narasi `S<nn>`, dialog `D<nn>`, berurutan; dipakai semua tahap hilir. `Est. dtk = kata ÷ tempo` (tempo dalam kata/dtk; contoh: 9 ÷ 2,3 = 3,9) (jeda tertulis dan napas antar bab ±1,5 dtk dihitung terpisah di kaki tabel: total kata, total dtk, +jeda, deviasi dari target). Niat visual wajib untuk dokumenter/faceless; untuk FIKSI boleh ringkas. **Tag opsional di awal sel Niat visual** (perbaikan C4/A6, 2026-12-03; usulan SF-6): `[beat=LOKASI|PERJALANAN|DATA|RANGKAIAN|ADEGAN|TOKOH|DOKUMEN; bunyi=<peristiwa bunyi konkret atau —>] <deskripsi>`. `bunyi=` dibaca pencipta-bgm-sfx sebagai kandidat cue, sehingga peristiwa bunyi naskah tidak hilang. `beat=` adalah usulan jenis beat untuk story-and-shots, sedangkan planner tetap yang memutuskan. Nama kolom tidak berubah, jadi konverter tidak terdampak.
4. `## Tabel setup → payoff`; `## Tabel momen dialog` (bila berdialog; `references/dialog-subtitle-kartu.md`).
5. **`## Naskah bersih untuk TTS`** — **wajib**, satu baris per ID, format `S01 | teks persis kolom narasi`. Tanpa arahan panggung, tanpa `[HENING]`, tanpa tanda kurung penonton; judul bab sebagai baris `### Bab n` (diabaikan pembaca ID). Jeda hidup di tag `jeda=` pada tabel. Teks **identik** dengan kolom narasi.
6. `## Daftar pelafalan` — terpisah: nama, angka, istilah asing, singkatan → ejaan-ucap + bahasa asal (hanya untuk input TTS; naskah dan subtitle tetap ejaan benar).
7. `## Label dan deskripsi` — kartu layar (rekonstruksi/fiksi/disclaimer), teks deskripsi (sumber, label AI, disclaimer), daftar bab dengan penanda waktu, judul alternatif. **Semua isinya teks tampil: bebas ID internal dan istilah kerja (§11 butir 14; dicek lint `bocor-internal`)** (perbaikan C1/A2, 2026-12-03).
8. `## Hasil gerbang` — tanggal, cek §7.1, metrik `ukur`, deviasi beralasan, 2 varian hook tak terpilih, status.

## 11. Yang dilarang

1. Mengubah fakta demi struktur, ketegangan, atau "kebenaran puitis" (FAKTA). Teknik hanya boleh mengubah ritme, pemenggalan, dan urutan penyajian.
2. Menulis FAKTA tanpa lembar fakta yang lolos §2; menulis FIKSI tanpa story bible.
3. Memulai diksi sebelum jenis, mode, register, bahasa diputuskan dan dicatat.
4. Mengarang kutipan atau dialog tokoh nyata; menerjemahkan kutipan dengan tambahan nada/motif.
5. Menyatakan isi batin tokoh nyata sebagai fakta; dramatisasi di luar tiga lapis §1.2.
6. Menyajikan FIKSI atau FIKSI-BERBASIS-NYATA sebagai benar ("kisah nyata"), atau melewatkan disclaimer/label.
7. Menyamakan DOKUMENTER dan DRAMATIS lewat penggantian kosakata saja; lolos tanpa uji kontras bila dua versi diminta.
8. Padding demi durasi (§3.2); membacakan artikel/transkrip pihak lain.
9. Detail grafis kematian/cedera; menjadikan penderitaan korban hiburan.
10. Narasi yang mendeskripsikan yang sudah terlihat di gambar; penutup ringkasan moral.
11. Mencampur register tanpa alasan cerita atau lebih dari satu break; arahan panggung, penanda penutur, atau ejaan fonetis di teks baris.
12. Meloloskan gerbang dengan butir menggantung tanpa mencatatnya di `## Hasil gerbang`.
13. Memakai angka clip-on kelas KESAN sebagai target penulisan, atau membiarkan clip-on mengubah fakta, menambah bahan, atau memutuskan JENIS/MODE TUTUR/REGISTER menggantikan §1 (§1.5).
14. Teks yang tampil ke penonton (kartu, label layar, keterangan, judul bab, deskripsi, thumbnail) tidak pernah memuat ID internal (`S/D/F/KF/SH/C-nn`, `K1–K9`) atau istilah kerja (frasa `konflik terbuka`/`tabel konflik`/`perlakuan konflik`, `celah terbuka`/`celah riset`, `lembar fakta`, `rakitan`, `rekon`, `[T]`; kata umum "konflik"/"celah" dalam narasi tetap sah). ID boleh hidup di metadata, bukan di teks tampil; `naskah_cek.py lint` kategori `bocor-internal` memindainya (perbaikan C1/A2, 2026-12-03).
