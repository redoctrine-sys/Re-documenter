# Contoh Kerja — Rencana Shot St. Helens (Mode Dokumenter)

Penerapan planner mode dokumenter pada beat-beat St. Helens yang bermasalah
di produksi 2026-12-03. Berkas yang di-lint:
`references/contoh-shot-plan-st-helens.json` — potongan rencana (9 baris
naskah, 11 shot); rencana produksi penuh mendaftar **semua** baris terkunci
di `naskah.baris`. Naskah acuan: `dokumenter-st-helens/naskah-st-helens.md`
(TERKUNCI).

## Rencana

| Shot | Baris | Jenis | Kelas (rute) | Metode (pengeksekusi) | Keputusan |
|---|---|---|---|---|---|
| SH01 | S01 | LOKASI | PETA (`buat`) | PETA-GERAK (`agen-produksi`) | Pembuka berbentuk lokasi + pengukuran → peta Washington, posisi gunung + garis ukur lereng utara. |
| SH02 | S02 | ADEGAN | ARSIP-STILL (`arsip`) | ARSIP-STILL (`footage-finder`) | Momen letusan terdokumentasi → foto arsip asli kolom letusan USGS, apa adanya. |
| SH05 | S05 | LOKASI | PETA (`buat`) | PETA-GERAK (`agen-produksi`) | Klaimnya posisi di Pegunungan Cascade → peta, bukan foto gunung. |
| SH06 | S06 | DATA | ARTEFAK-DATA (`berkas-asli`) | ARTEFAK-DATA-ASLI (`agen-produksi`) | **Seismogram asli.** Perbaikan langsung atas kegagalan produksi: kemarin citra ini digambar ulang menjadi ilustrasi yang salah. |
| SH07 | S06 | RANGKAIAN | SKEMA (`buat`) | SKEMA-GERAK (`agen-produksi`) | Baris yang sama, shot kedua: perangkat **TL-1980** diperkenalkan — penanda 20 Mar menyala. |
| SH08 | S07 | RANGKAIAN | ARSIP-STILL (`arsip`) | ARSIP-STILL (`footage-finder`) | Event baru (ledakan uap 27 Mar) → foto arsip USGS **dan** TL-1980 kembali, progres ke penanda 27 Mar. |
| SH19 | S19 | RANGKAIAN | SKEMA (`buat`) | SKEMA-GERAK (`agen-produksi`) | TL-1980 kembali di akhir pekan 17–18 Mei; ironi jadwal rombongan terbaca dari garis waktu yang sama. |
| SH21 | S21 | DATA | ARTEFAK-DATA (`berkas-asli`) | ARTEFAK-DATA-ASLI (`agen-produksi`) | Gempa 08.32 → rekaman seismograf aslinya lagi; TL-1980 mencapai titik letusan. |
| SH22 | S22 | RANGKAIAN | ARSIP-STILL (`arsip`) | ARSIP-STILL (`footage-finder`) | Runtuhnya lereng → rangkaian foto Rosenquist detik per detik (still arsip sebagai urutan); TL-1980 menandai momen runtuh. |
| SH32A | S32 | LOKASI | PETA (`buat`) | PETA-GERAK (`agen-produksi`) | Beat Danau Spirit dibuka sebagai lokasi: peta danau + posisi penginapan + arah longsoran, sebelum tokohnya tampil. |
| SH32B | S32 | TOKOH | ARSIP-STILL (`arsip`) | ARSIP-STILL (`footage-finder`) | Truman adalah tokoh nyata → foto arsip penginapannya; tidak ada wajah generate untuk orang yang diklaim nyata. |

Perangkat terdaftar: **TL-1980** "Garis waktu kebangkitan St. Helens 1980"
— diperkenalkan di SH07, kemunculan SH07 · SH08 · SH19 · SH21 · SH22,
masing-masing dengan status progres. Kemarin timeline produksi tampil tidak
konsisten dan tidak kembali pada event-event berikutnya; di rencana ini
setiap beat RANGKAIAN sesudah pengenalan wajib memuatnya, dan lint
menegakkannya.

## Ritme & gerak (perbaikan C2/A1-A3-A4, 2026-12-03)

Berkas JSON-nya kini `"versi_skema": 2` dengan `gerak`, `peran_ritme`, dan kartu beat per shot (§3a mode-dokumenter). Ritmenya tetap jujur seragam — 11 shot, 3,6–10,0 dtk, rata-rata 6,6 dtk, p90/p10 ≈ 2,3 — dan videonya terlalu pendek (<300 dtk) untuk target hold/montase; contoh ini mendemonstrasikan kolomnya, bukan ritme bimodal yang dituju, dan lint hanya memberi peringatan `gerak-kosong`/`ritme-seragam` bila ambangnya terlampaui.

## Bukti lint

Contoh benar:

```
$ python3 -I scripts/rencana_cek.py lint references/contoh-shot-plan-st-helens.json
# shot: 11 · baris tercakup: 9/9 · total durasi: 73.1 dtk
# pelanggaran: 0 · peringatan: 0
RENCANA: LOLOS
```

Contoh yang sama dengan dua cacat produksi kemarin dimasukkan kembali
(seismograf → ILUSTRASI-GENERATE ber-rute `generate`, artefak S21 ber-rute
`generate`, TL-1980 tidak kembali di SH19/SH22) — lint menolaknya:

```
SH06  [data-digambar-ulang]    beat DATA direncanakan sebagai ILUSTRASI-GENERATE — …
SH21  [artefak-bukan-asli]     kelas ARTEFAK-DATA dengan rute 'generate' — …
SH19  [timeline-tidak-kembali] beat RANGKAIAN sesudah perangkat timeline (TL-1980) diperkenalkan tidak memuat kemunculannya — …
SH22  [timeline-tidak-kembali] beat RANGKAIAN sesudah perangkat timeline (TL-1980) diperkenalkan tidak memuat kemunculannya — …
# pelanggaran: 4 · peringatan: 0
RENCANA: GAGAL
```

Dua kegagalan termahal produksi itu — data digambar ulang dan timeline
yang hilang — sekarang tertangkap di meja rencana, sebelum satu berkas pun
dicari.
