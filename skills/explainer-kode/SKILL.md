---
name: explainer-kode
description: Produksi dokumenter/explainer 16:9 yang visualnya 100% digambar lewat kode (tanpa gambar AI, tanpa stock) dalam dua gaya terkunci — peta-data (peta relief/satelit, lingkaran sorot, angka besar, grafik, sorotan kata ala Vox/Johnny Harris) dan case-file (kolase potongan kertas, halftone, kartu FIG, polaroid, benang merah, angka tebusan untuk kisah kasus/misteri). Topik → naskah bersumber → VO terukur → adegan disinkronkan ke VO → MP4. Pakai saat user ingin video dokumenter bergaya channel explainer besar yang dirender dari kode. BUKAN untuk episode map-timeline (punya renderer sendiri) dan bukan untuk video berbasis footage/generate.
---

# explainer-kode — dokumenter yang digambar lewat kode (DRAFT v0.1.0)

Skill ini membuat **satu film dokumenter/explainer** yang setiap pikselnya digambar oleh kode Python (Pillow + numpy → ffmpeg). Tidak ada gambar hasil generate, tidak ada headless browser. Satu frame = fungsi murni dari (adegan, detik), jadi render deterministik, bisa diulang, dan bisa dipecah paralel.

**Asal-usul (2026-12-11, permintaan user):** sintesis dua pendekatan publik yang user tunjukkan, dibangun ulang dengan kode sendiri:
- **Gaya A peta-data** — dari post @finnardley (kit "finn-vox-maps": peta satelit miring 3D, arsiran relief ala atlas cetak, foto arsip dibelah, sorotan kata per kata, blueprint adegan, renderer FFmpeg 1080p) dan bingkai contohnya (peta + lingkaran merah putus-putus + "$10 trillion" + tag lembaga + label sumber).
- **Gaya B case-file** — dari post @Bruceisrich (kit "case-file-story": topik → naskah riset bersumber → user rekam VO → adegan disinkron ke VO → MP4; 100% digambar kode, 0 gambar AI, SFX CC0; potongan kertas, angka surat tebusan, benang merah, polaroid, pin, selotip, kartu FIG) dan bingkai contohnya (karton abu, hujan, awan potongan, pesawat halftone, jalur putus-putus, tag "FIG. 04 Seattle").
- **Kode kedua kit TIDAK dibaca dan TIDAK disalin.** Yang dipakai hanya deskripsi halaman kit dan screenshot post. Semua kode di `scripts/` ditulis baru.

**Status jujur:** v0.1.0 [T]. Teruji 2026-12-11 di Linux: lint, still per adegan, render 2 film contoh (`contoh/`), `align.py` dua mode dengan audio pengganti (nada sinus, bukan VO nyata), mux audio + loudnorm. **Belum teruji:** VO nyata dari `produksi-vo`, GeoJSON nyata berukuran besar, pencarian font di Windows/macOS, film >1 menit. Kecepatan terukur: 1080p, 4 core, `--jobs 4` ≈ **5,4 frame/dtk** (930 frame dalam 172 dtk) → film 10 menit @30fps ≈ 55 menit render [T, diekstrapolasi].

Detail pendukung di `references/` — baca hanya bagian yang dibutuhkan tahap yang sedang berjalan.

## §0 Keputusan terkunci

Hanya user yang boleh mengubah butir ini, secara eksplisit.

- **L1 Format:** master **landscape 16:9, 1920×1080, 30 fps**, mp4 H.264 yuv420p, AAC 48 kHz. 9:16 (1080×1920) tersedia untuk potongan Shorts, **bukan format utama** (keputusan user 2026-12-11: dokumenter ala channel besar). Loudness mengikuti keputusan proyek di G-SCRIPT-IN; bawaan renderer −16 LUFS, true peak −1,0 dBTP (`meta.audio.lufs`).
- **L2 Satu film = satu gaya.** `meta.gaya` = `peta-data` ATAU `case-file`; lint menolak adegan dari keluarga gaya lain (redoctrine-video §7 doktrin konsistensi). Tipe bersama (`foto_belah`, `kutipan_sorot`, `peta_rute`) boleh di case-file, tapi palet tetap palet film.
- **L3 Visual 100% kode, data nyata.**
  1. Tidak ada gambar hasil generate di jalur ini (itu yang membedakannya dari `nano-banana-artwork`).
  2. **Peta = garis pantai nyata** dari GeoJSON domain publik (mis. Natural Earth) lewat `peta.geojson` + `peta.bbox`. Daratan prosedural hanya untuk uji gaya (`peta.uji_gaya: true`) dan **tidak boleh lolos G-RENDER**.
  3. **Setiap angka/grafik di layar wajib `sumber`** — lint menolak tanpa itu. Sumber di layar harus sama dengan sumber di naskah script-forge.
  4. Foto arsip (`foto_belah`, polaroid, objek PNG) hanya dari `footage-finder` dengan lisensi terverifikasi di ledger; kredit tampil di layar bila lisensinya meminta.
- **L4 Doktrin fakta** (sama dengan map-timeline L6): teknik boleh menyusun ulang fakta, tidak boleh mengubahnya. Khusus case-file: kisah nyata tentang orang nyata — **tidak ada dialog/kutipan karangan**, tersangka yang tidak terbukti disebut "diduga"/"tersangka" sesuai sumber, korban diperlakukan hormat, dan rekonstruksi (objek potongan, jalur) dilabeli rekonstruksi bila bisa disangka bukti.
- **L5 Tidak ada unggahan tanpa perintah.** Skill berhenti di paket review (MP4 + plan + catatan QC). Login, unggah, publikasi = tangan user.
- **L6 Bukan tiruan merek.** Gaya "ala" Vox/Johnny Harris/kasus, dengan desain sendiri: tidak memakai logo, nama, font berlisensi tertutup, atau aset dari channel mana pun maupun dari kit Finn/Bruce.

## §1 Kapan dipakai

Pakai bila: user ingin dokumenter/explainer bergaya channel besar (geopolitik, ekonomi, sejarah, sains, kasus/misteri), visualnya grafis (peta, angka, grafik, kolase), dan narasi adalah tulang punggungnya.

Jangan pakai bila: episode map-timeline ("World When") → `map-timeline`; video yang butuh footage nyata bergerak → `video-creator` Lane C; still/klip generate → `nano-banana-artwork` / `video-prompt-craft`.

## §2 Alur (mengikuti urutan terkunci redoctrine-video §1)

| # | Tahap | Pemilik | Keluaran / gerbang |
|---|---|---|---|
| 1 | Niche + referensi | `video-analyzer` | Bedah 3–5 video acuan dari channel besar di niche itu (lihat `references/tata-bahasa-adegan.md` §1) → catatan pacing terukur |
| 2 | Naskah bersumber | `script-forge` | Naskah terkunci dengan ID baris `S<nn>`; setiap angka punya sumber; G2 |
| 3 | Rencana adegan | `story-and-shots` (blok explainer-kode) | Tiap beat → tipe adegan dari katalog §4; `plan.json` dengan `baris` per adegan; durasi estimasi |
| 4 | Gerbang gaya **G-GAYA** | skill ini | `render.py --still` satu frame per tipe adegan yang dipakai → user setuju gaya **sebelum** render penuh |
| 5 | VO | `produksi-vo` | VO per baris + `vo-manifest.json` (penggaris waktu tunggal); G-VO |
| 6 | Sinkron | `scripts/align.py --manifest` | `plan.aligned.json` (durasi dari VO terukur) + `vo-rakit.wav` |
| 7 | Audio | `pencipta-bgm-sfx` (§13 blok explainer-kode) | Bed + SFX berlisensi bebas; `meta.audio.bed` |
| 8 | Render | `scripts/render.py --jobs N` | MP4 master; **G-RENDER** (§7) |
| 8b | Subtitle | `video-creator` A5 | SRT/VTT dari naskah (wajib, redoctrine-video §9 butir 4); renderer ini tidak membakar subtitle |
| 9 | QC | `video-qa` + `review_kontinuitas` + `video-analyzer` (G4), lalu G5 user | Catatan ≠ lulus (redoctrine-video §8) |

Jalan cepat untuk draf (bukan master): naskah → VO satu berkas → `align.py --vo` (bagi proporsional kata, ditandai PERKIRAAN) → `render.py --preview`.

## §3 Gaya

- **peta-data** — latar hampir hitam, satu warna aksen merah (#e0313b), kuning sekunder untuk jalur, teks putih sans tebal, grain tipis, vinyet. Peta: `tampilan: satelit` (laut gelap, relief hijau-cokelat ber-hillshade) atau `atlas` (laut pucat, relief krem, garis pantai tinta). Detail: `references/gaya-peta-data.md`.
- **case-file** — karton abu bertekstur, sorot cahaya bergeser, grain lebih kasar; kertas krem, tinta hitam, merah stempel/benang (#b3262d), kuning tag FIG (#e9cf4f); judul serif, catatan mesin tik (mono). Detail: `references/gaya-case-file.md`.

Palet bisa ditimpa per film (`meta.palet`) atau per adegan (`warna`), tapi perubahan palet = perubahan gaya → lewat G-GAYA lagi.

## §4 Katalog adegan

| Tipe | Gaya | Fungsi naratif | Kunci utama |
|---|---|---|---|
| `judul_bab` | peta-data | Kartu bab | `nomor`, `judul` |
| `peta_sorot` | peta-data | "Di sini" + angka yang dipertaruhkan | `peta`, `fokus`, `titik`, `radius`, `angka`, `label`, `sumber` |
| `peta_rute` | keduanya | Pergerakan/rute/penyebaran | `peta`, `titik[{xy,nama}]`, `tekuk` |
| `angka_besar` | peta-data | Satu angka yang harus diingat | `angka`, `atas`, `bawah`, `sumber` |
| `grafik_garis` | peta-data | Tren | `data[[x,y]]`, `y_min/max`, `awalan/akhiran`, `sumber` |
| `kutipan_sorot` | keduanya | Klaim/kutipan bersumber, kata kunci distabilo | `teks`, `sorot[]`, `atribusi` |
| `foto_belah` | keduanya | Sebelum/sesudah, A vs B | `foto[{path,keterangan,kredit}]` |
| `berkas_judul` | case-file | Pembuka kasus | `judul`, `sub`, `nomor_berkas`, `stempel`, `fig` |
| `potongan_objek` | case-file | Objek/kendaraan bergerak di latar | `objek{bentuk|path,lebar,rasio}`, `dari`, `ke`, `awan`, `hujan`, `fig` |
| `papan_bukti` | case-file | Menyambung bukti/tokoh | `bukti[{xy,label,path}]`, `sambung` |
| `angka_tebusan` | case-file | Angka/kata yang harus menghantam | `teks`, `bawah` |
| `kartu_fig` | case-file | Ringkasan "yang kita tahu" | `nomor`, `judul`, `isi` |

Semua koordinat relatif layar (0–1). Bentuk bawaan `potongan_objek`: pesawat, menara, awan, rumah, gedung, mobil, sosok, koper. Kontrak lengkap: `references/kontrak-plan.md`. Contoh siap render: `contoh/peta-data.json`, `contoh/case-file.json`.

**Menambah tipe adegan:** tulis fungsi `gambar(sc, t, ctx)` berdekorator `@adegan("nama")` di modul gaya, tambahkan ke `KELUARGA` di `render.py`, tambahkan baris di tabel ini, lalu lewat G-GAYA. Satu tipe = satu fungsi naratif; jangan membuat tipe yang hanya beda dekorasi.

## §5 Perintah

```bash
cd skills/explainer-kode/scripts
python3 render.py ../contoh/case-file.json --cek                    # lint
python3 render.py plan.json --still s03 --t 2.0 -o s03.png          # G-GAYA: satu frame
python3 align.py plan.json --manifest vo/vo-manifest.json --vo-dir vo/   # durasi dari VO terukur
python3 render.py plan.aligned.json --preview --jobs 4              # draf setengah resolusi
python3 render.py plan.aligned.json --jobs 4 -o film.mp4            # master
```

Butuh: Python 3.10+, Pillow, numpy, ffmpeg/ffprobe di PATH. Font: taruh berkas font berlisensi terbuka di satu folder dan set `EK_FONTS=<folder>` (disarankan: Inter, Special Elite atau Courier Prime untuk mesin tik, serif seperti Libre Baskerville). Tanpa itu renderer mencari font sistem lalu jatuh ke font bawaan Pillow — hasilnya jauh lebih jelek, dan itu harus tertangkap di G-GAYA.

## §6 Aturan menulis adegan (ringkas; lengkap di `references/tata-bahasa-adegan.md`)

1. **Satu kalimat narasi yang membawa informasi baru = satu perubahan visual.** Bukan satu adegan per kalimat, tapi sesuatu di layar harus berubah (angka muncul, jalur bergerak, pin tertusuk).
2. **Lokasi → peta dulu.** Angka → `angka_besar`/`peta_sorot`, bukan teks di bawah narasi. Urutan kejadian → `peta_rute` atau `papan_bukti`.
3. **Yang dikatakan narasi = yang tampil.** Angka di layar sama persis dengan naskah (pembulatan sama, satuan sama).
4. **Sumber di layar** untuk setiap angka/grafik; atribusi untuk setiap kutipan.
5. **Adegan tanpa narasi dianggarkan** (`napas`), bukan sisa waktu.

## §7 Gerbang

- **G-GAYA (wajib, sebelum render penuh):** satu still per tipe adegan yang dipakai film, di resolusi master, ditunjukkan ke user. Lanjut hanya dengan persetujuan jelas; maks 2 ronde revisi (redoctrine-video §0).
- **G-RENDER (otomatis, sebelum master):** `render.py --cek` lolos; tidak ada `peta.uji_gaya`; semua adegan `durasi_asal: vo-manifest`; `meta.audio.vo` ada; total durasi adegan = durasi trek VO (selisih ≤0,1 dtk dari laporan `align.py`).
- **QC berkas final:** perangkat `video-qa` / video-creator §3 — **bukan** `render-video/scripts/qc_verifier.py` (stub, lihat render-video §2).

## §8 Yang dilarang

- Menyalin kode, aset, atau teks kit Finn/Bruce, atau aset/merek channel acuan (L6).
- Angka tanpa sumber; peta prosedural di master; foto tanpa ledger lisensi.
- Dua gaya dalam satu film (L2).
- Menghitung ulang timing di luar `vo-manifest.json` (redoctrine-video §4 butir 3).
- Menyatakan QC lulus dari laporan render.
