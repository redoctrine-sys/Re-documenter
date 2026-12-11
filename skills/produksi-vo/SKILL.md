---
name: produksi-vo
description: "Memproduksi dan mengukur voice-over (VO) dari naskah terkunci: menjalankan TTS per unit dengan suara yang sudah dikunci casting-suara, mengunci pace (kata/dtk) terhadap target, menerapkan leksikon pelafalan per seri, memetakan catatan sutradara (jeda, tempo, emosi) ke parameter TTS, dan menerbitkan vo-manifest.json sebagai SATU-SATUNYA penggaris waktu untuk tahap hilir (timing video-creator A4, subtitle, cue pencipta-bgm-sfx, analyzer). Gunakan saat naskah sudah TERKUNCI dan suara sudah terkunci, dan VO akan dibuat, diukur ulang, atau diperiksa konsistensi batchnya. BUKAN untuk memilih/mengaudisi suara (itu casting-suara), BUKAN untuk menulis atau memangkas naskah demi durasi (script-forge), BUKAN untuk membedah audio referensi (audio-analyzer), BUKAN untuk mixing BGM/SFX atau loudness master."
---

# Produksi VO

Status: **v0.2.0 — [T] sebagian teruji.** Penulis manifest + pemeriksa G-VO **terbukti pada data nyata** (Peraliya, 44 unit Helio: total durasi 372,40 dtk dan pace 2,105 kata/dtk cocok persis dengan catatan produksi; lihat `uji-perbaikan-sonnet/`). Belum teruji: kalibrasi `speed` (efeknya pada pace & artefak Helio belum diukur) dan butir uji dengar G-VO. Perbaikan v0.2.0 = koreksi review Sonnet 2026-12-03 (temuan T4/T5, pemblokir B2): satuan pace diluruskan, basis kata ditetapkan, skala `speed` diselaraskan dengan CLI, dan manifest kini punya penulis + pemeriksa nyata. v0.3.0 (2026-12-08): §12 mengunci pace Peraliya + kewajiban re-record VO pilot 1204 untuk format map-timeline.

VO adalah **jam induk** seluruh timing hilir. Skill ini memberi VO satu pemilik: siapa yang menjamin pace, siapa yang mengukur, dan di berkas mana angkanya hidup.

## 1. Lingkup & antarmuka

**Masuk:** (a) naskah TERKUNCI dari `script-forge`; (b) lembar suara terkunci dari `casting-suara`; (c) target pace (§3).
**Keluar:** berkas VO per unit + `vo-manifest.json` (§2).
**Pembagian kerja:** `casting-suara` *memilih dan mengunci* suara; `produksi-vo` *mengeksekusi dan mengukur*. Skill ini tidak mengganti suara terkunci; bila suara tak sanggup mencapai target, itu dilaporkan, bukan diganti diam-diam.

**Konsumen manifest:** `video-creator` A4 (timing), subtitle, cue `pencipta-bgm-sfx` (cue berjangkar ID baris; detiknya diselesaikan dari manifest), analyzer.

**Alat milik skill ini** (`scripts/`):
- `vo_manifest.py` — **penulis manifest**: dari naskah terkunci + folder VO (+ berkas teks TTS bila ada) menghasilkan `vo-manifest.json` skema §2. Deterministik, stdlib saja (durasi & hening diukur dari WAV via modul `wave`).
- `gvo_cek.py` — **pemeriksa G-VO**: menjalankan butir otomatis §9 atas manifest + folder VO dan mencetak status per butir.

**Alat clipper-ultimate yang dirujuk** (bukan milik skill ini): `tts_batch.py` (sintesis batch + `vo_ukur.json` sebagai *pengukuran antara*, bukan manifest) dan wrapper strip ID3 (`helio_wrap.sh` per produksi; lihat `video-creator/references/lane-a-dokumenter.md` §3). Manifest selalu ditulis `vo_manifest.py` dari berkas + naskah — tidak ada konversi tangan dari `vo_ukur.json`.

## 2. VO manifest — kontrak penggaris waktu

`vo-manifest.json` (skema **versi 1.0** — skema draf 0.1 tidak pernah dihasilkan alat; 1.0 adalah skema pertama yang diimplementasikan) berisi satu entri per unit. **Aturan: tidak ada tahap hilir yang menghitung ulang timing; semuanya membaca manifest.**

Bidang per unit: `id_unit`, `id_baris` (**`S<nn>`/`D<nn>`** — kontrak ID script-forge; contoh lama `B-012` adalah salah dan sudah dibuang), `teks_kanon`, `teks_tts` (setelah leksikon), `suara{penyedia,id,versi}`, `param{speed,pitch,gaya}` (`speed` dalam **skala CLI §3**, bukan pecahan relatif), `take`, `berkas`, `sha256`, `durasi_dtk`, `kata_kanon`, `kata_tts`, `pace`, `laju_naskah`, `jeda_sesudah_rancang` vs `jeda_sesudah_terukur`, `kata_ts` (timestamp per kata dari ASR; `null` bila ASR belum dijalankan).

Blok `agregat` di kepala manifest: total kata kedua basis, total durasi bicara, `pace_agregat`, `laju_naskah_agregat`, total jeda rancang, `estimasi_durasi_film_minimum_dtk` (bicara + jeda rancang), dan `estimasi_wpm_film_batas_atas` (§3).

**Basis kata (KANON — mengikat semua angka skill ini dan konsumennya).** Tokenizer tunggal, sama dengan `script-forge/scripts/naskah_cek.py`: pola `WORD = [^\W_]+(?:['’-][^\W_]+)*` — kata bertanda hubung dihitung satu token ("orang-orang" = 1); kelompok angka berpemisah titik dihitung per kelompok digit ("1.700" = 2 token). `kata_kanon` dihitung dari `teks_kanon`; `kata_tts` dari `teks_tts`. Keduanya selalu dicatat; tidak ada bidang `kata` tanpa label basis (contoh draf 0.1 menghitung 12 kata dari `teks_tts` dan menyajikannya seolah basis kanon — itulah cacat T4).

```json
{
  "versi_manifest": "1.0",
  "target_pace": {"nilai": 2.1, "asal": "kunci terukur produksi sebelumnya", "pita": 0.05, "satuan": "kata/dtk, basis teks_tts"},
  "unit": [
    {
      "id_unit": "u012", "id_baris": "S12",
      "teks_kanon": "Pada 17 Agustus 1945, mereka bersiap.",
      "teks_tts": "Pada tujuh belas Agustus seribu sembilan ratus empat puluh lima, mereka bersiap.",
      "suara": {"penyedia": "helio", "id": "avocado_v2:MAI_03", "versi": "-"},
      "param": {"speed": 100, "pitch": null, "gaya": null},
      "take": 2, "berkas": "S12.wav", "sha256": "<hex>",
      "durasi_dtk": 4.82, "kata_kanon": 6, "kata_tts": 12, "pace": 2.49, "laju_naskah": 1.24,
      "jeda_sesudah_rancang": 0.6, "jeda_sesudah_terukur": 0.0,
      "kata_ts": null
    }
  ]
}
```

Perhatikan contoh itu: baris yang sama menghasilkan **pace 2,49** (12 kata terucap) dan **laju_naskah 1,24** (6 kata kanon) — keduanya benar, untuk keperluan berbeda (§3). Naskah padat angka selalu melebar seperti ini; mencampur keduanya adalah kesalahan anggaran yang nyata.

## 3. Kunci pace

**Satuan baku tunggal: kata per detik, dari ucapan terukur.** Hanya ada dua laju bernama — bedakan selalu, dan jangan pernah mengutip angka laju tanpa label basisnya:

| Laju | Definisi | Dipakai untuk |
|---|---|---|
| `pace` | `kata_tts ÷ durasi_dtk` — laju bicara fisik suara | kalibrasi `speed`, konsistensi batch (§6), target kunci di bawah |
| `laju_naskah` | `kata_kanon ÷ durasi_dtk` | anggaran kata & estimasi durasi di **script-forge §3.1** (rumusnya mengalikan kata *kanon* — memakai `pace` di sana adalah cacat T4) |

**WPM bukan satuan kunci pace.** `wpm_film` = total `kata_kanon` ÷ durasi film jadi (menit) adalah sifat *film utuh* (termasuk hening, musik, dan bidikan tanpa narasi) — angka acuan kanal seperti Fern 133/146/164 adalah `wpm_film`, **bukan** pace unit. Mengunci pace unit ke angka `wpm_film` membuat film mendarat jauh di bawah target sementara gerbang lolos (kasus Juliane-Fern: pace unit 2,03 ≈ 122 WPM-unit vs `wpm_film` 107). Bila target datang sebagai `wpm_film` (clip-on / pita acuan), **konversi dulu**: durasi film tersirat = `kata_kanon_total × 60 ÷ wpm_film`; anggaran bicara = durasi tersirat − jeda rancang − waktu non-bicara dari rencana shot; pace yang dibutuhkan = `kata_tts_total ÷ anggaran bicara`. Bila rencana shot belum ada, pakai rasio bicara produksi pembanding yang terukur dan labeli konversinya **[T]**. Kebenaran konversi dijaga oleh **gerbang durasi total** di G-VO (§9 butir 4).

**Sumber target pace, urutan prioritas:** (1) **kunci terukur suara yang sama** (manifest produksi sebelumnya, ≥20 unit, `speed` sama — lihat tabel riwayat); (2) **clip-on/pita acuan TERUKUR** setelah konversi di atas (angka kelas KESAN tidak boleh jadi target); (3) **keputusan user**. Catat asalnya di manifest (`target_pace.asal`).

**Skala `speed` (CLI nyata, terverifikasi dari `tts speak --help`):** `tts speak --speed <1–200>`, **bawaan 100**. Semua contoh, manifest, dan catatan skill ini memakai skala itu. Nilai pecahan ala penyedia lain (mis. `1.0`) **bukan** nilai skala ini — `1.0` terbaca sebagai 1, nyaris batas bawah. Efek `speed` terhadap pace Helio: pendekatan orde pertama `pace ∝ speed/100` di sekitar 100, tetapi **belum terukur** — setiap perubahan `speed` wajib diikuti ukur ulang pace, dan artefaknya dinilai telinga user di G-VO. **[T]**

**Prosedur kunci:** (1) generate **20 unit pertama** pada `speed` awal (bawaan 100 bila belum ada kunci); (2) ukur pace dengan `vo_manifest.py`; (3) sesuaikan `speed` sampai pace agregat dalam **±5% target**; (4) kunci `speed` itu di manifest, baru jalankan batch penuh. Simpangan sisa dicatat di manifest dan log. **Teks tidak pernah diubah demi pace.** Untuk format map-timeline, `speed` awal dan target pace-nya dikunci §12 (pace Peraliya ≈ speed 80) — bukan bawaan 100.

**Cara meneruskan `speed` ke alat (jujur soal sambungannya):** `tts_batch.py` tidak punya placeholder `{speed}` — placeholder-nya hanya `text, text_file, out, lang, voice, unit`. Karena itu: (a) `speed` **satu nilai untuk seluruh batch** bisa lewat override `--tts-cmd` yang menyisipkan `--speed <n>` pada perintah Helio; (b) `speed` **per unit** (§5) hanya bisa dengan memanggil CLI `tts speak` per unit secara langsung (di luar `tts_batch.py`) — catat `speed` aktual tiap unit di manifest. Wrapper produksi (`helio_wrap.sh`) yang tidak meneruskan `--speed` berarti `speed` = 100; tulis apa adanya.

**Riwayat terukur (BUKAN target; basis wajib terbaca):** Helio `avocado_v2:MAI_03`, id, speed 100 — Peraliya: **pace 2,105 · laju_naskah 2,001** (44 unit, manifes `uji-perbaikan-sonnet/vo-manifest.json`); Tambora **laju_naskah 2,218** dan St. Helens **laju_naskah 2,228** (dipakai sebagai angka anggaran kata kanon; basis pengukuran aslinya tidak tercatat — jangan dikutip sebagai pace); Juliane-Fern pace unit 2,03 (66 unit) dengan `wpm_film` 107 — pasangan angka inilah bukti empiris bahwa pace ≠ wpm_film; Juliane v2 2,543 (56 unit, basis tak tercatat — arsip, jangan jadi kunci tanpa ukur ulang). Asumsi naskah lama 2,3 adalah angka campuran tanpa basis; **pensiun**. Pace adalah sifat naskah + suara + `speed`: suara atau `speed` lain diukur ulang, angka Helio tidak diimpor.

Bila target tak tercapai tanpa artefak pada suara terkunci: laporkan di G-VO, jangan memangkas/menambah kata.

## 4. Leksikon pelafalan per seri

Berkas `leksikon-<seri>.tsv` (kolom: `kanon` → `teks_tts` → `catatan`), per **seri**, bukan per naskah; tumbuh antar produksi. Diterapkan ke teks yang dikirim ke TTS; naskah kanon dan subtitle tetap ejaan kanon.
Verifikasi: ASR tingkat kata pada unit yang memuat entri leksikon. **Target: 0 nama/angka salah lafal.** Kegagalan → perbaiki entri, ulang unit, catat. Di G-VO butir ini berstatus MANUAL: `gvo_cek.py --leksikon <berkas>` mendaftar unit yang memuat entri; putusan lafalnya dicatat manusia/ASR di log produksi.

## 5. Pemetaan catatan sutradara → kontrol TTS

| Catatan di naskah | Kontrol TTS |
|---|---|
| `jeda=` | dibaca `vo_manifest.py` menjadi `jeda_sesudah_rancang`; hening disisipkan pada rakitan dan hasil ukurnya dicatat sebagai `jeda_sesudah_terukur` tahap rakitan (yang di berkas unit, bidang ini = hening ekor berkas, ambang −50 dBFS, lari minimum 0,3 dtk) |
| tempo per baris | `speed` per unit — **hanya lewat panggilan CLI per unit** (§3); `tts_batch.py` tidak mendukungnya |
| emosi dominan / bocor | prompt gaya bila penyedia mendukung |
| selain itu | dicatat `tidak terpetakan` di manifest |

Catatan yang tidak terpetakan dilaporkan di G-VO, tidak dikarang efeknya.

## 6. Konsistensi batch

Bandingkan antar-batch: pace, median pitch [T], energi per unit. Lonjakan di atas ambang (usulan: pace >±5%, pitch/energi menurut baseline 20 unit pertama) menandai **batch campuran** (mis. mesin/versi suara berubah) → periksa sebelum dirakit. `gvo_cek.py` mencetak peringatan untuk unit yang pace-nya menyimpang >15% dari agregat sebagai titik periksa awal.

## 7. Higiene teknis

- Strip header ID3 sebelum berkas dipakai (lihat lane-a §3).
- Sample rate dan jumlah kanal seragam — diperiksa `gvo_cek.py` butir 2.
- Normalisasi per unit.
- `ffprobe` tiap berkas **sebelum** A4 (untuk WAV PCM, `vo_manifest.py` sudah memvalidasi keterbacaan lewat modul `wave`).
- **Angka loudness tidak ditetapkan di sini**; ikuti `script-forge/references/standar-lintas-skill.md` §1.

## 8. Protokol fallback

Dipindahkan secara konsep dari lane-a §3: (a) coba jalurnya dan **buktikan gagal**; (b) catat sebagai **deviasi bernomor** di log + `production.json`; (c) ajukan ke user sebagai butir nilai di **G-HUMAN**. Tanpa ketiganya = pelanggaran. Take TTS nondeterministik: ukur tiap take, jangan mengasumsikan take pertama.

## 9. Gerbang G-VO — daftar periksa yang dapat dieksekusi

Pelaksana butir otomatis: `python3 scripts/gvo_cek.py --manifest <vo-manifest.json> --vo-dir <folder VO> [--jendela-film <min,max>] [--leksikon <berkas>] [--uji-dengar S..,S..,S.. --pendengar user]`. Skrip mencetak status per butir; kode keluar 1 bila ada butir otomatis GAGAL.

| # | Butir | Pelaksana | Syarat lolos |
|---|---|---|---|
| 1 | Kelengkapan & sha256 | `gvo_cek.py` | semua berkas unit ada dan sha256 cocok dengan manifest |
| 2 | Format seragam | `gvo_cek.py` | sample rate/kanal/lebar sampel sama pada semua berkas |
| 3 | Pace dalam pita | `gvo_cek.py` | pace agregat dalam ±pita (bawaan 5%) dari `target_pace`; bila target belum ada, status TERCATAT dan pace terukur menjadi kunci awal — bukan lolos |
| 4 | Gerbang durasi total | `gvo_cek.py --jendela-film` | bicara + jeda rancang ≤ batas atas jendela durasi film target (dari target naskah ± toleransi); anggaran non-bicara yang tersisa dilaporkan. Tanpa jendela: TERCATAT, tidak dinilai |
| 5 | Jeda dua sisi | `gvo_cek.py` | setiap `jeda=` naskah tercatat sebagai `jeda_sesudah_rancang`; `jeda_sesudah_terukur` terisi (rakitan melengkapi ukur jeda sisipan) |
| 6 | Salah lafal leksikon | MANUAL (ASR + konfirmasi) | `gvo_cek.py --leksikon` mendaftar unit memuat entri; ASR tingkat kata pada unit itu: 0 salah lafal, dicatat di log produksi |
| 7 | Uji dengar user | MANUSIA | user mendengar 3 unit sampel — awal (unit pertama), klimaks (unit ber-jeda terbesar / bertanda klimaks), akhir (unit terakhir) — dan hasilnya dicatat; barulah dijalankan ulang dengan `--uji-dengar <3 id> --pendengar user` |

Agen tidak mendengar: "mendengar" = telinga user (atau cross-check Gemini, dilabeli **[INFERENSI]**). Angka (pace, durasi, ASR) adalah bukti agen; kesan suara bukan. **G-VO tidak lolos penuh selama butir 6–7 belum terisi**, sekalipun semua butir otomatis lolos — skrip menyatakannya persis begitu di ringkasan akhir.

## 10. Yang dilarang

- Mengubah teks naskah demi pace atau durasi.
- Menghitung ulang timing di hilir alih-alih membaca manifest.
- Mengimpor pace suara lain tanpa ukur ulang.
- Mengutip angka laju (pace/laju_naskah/wpm_film) tanpa label basis dan satuannya.
- Menetapkan angka loudness di sini.
- Mengganti suara terkunci tanpa jalur casting-suara.
- Fallback tanpa bukti gagal, deviasi bernomor, dan pengajuan G-HUMAN.
- Mengklaim penilaian dengar oleh agen.

## 11. Asal-usul

Dari review Opus 2026-12-03 bidang (d) dan kritik gabungan A7/C5: praktik VO tersebar di script-forge §3.1, lane-a §3, casting-suara, dan audio-analyzer tanpa pemilik target pace.
Perbaikan v0.2.0 (review Sonnet 2026-12-03, T4/T5 → pemblokir B2): (i) satuan pace diluruskan — kata/dtk tunggal dengan dua basis bernama (`pace` basis teks_tts, `laju_naskah` basis teks_kanon), `wpm_film` dipisah sebagai sifat film + prosedur konversi + gerbang durasi total; (ii) basis kata kanon ditetapkan (tokenizer yang sama dengan `naskah_cek.py`) dan kedua hitungan dicatat per unit; (iii) contoh manifest diperbaiki (`S<nn>`, `speed` skala CLI 1–200 bawaan 100, kata contoh konsisten); (iv) sambungan `speed` ke alat ditulis apa adanya (batch lewat `--tts-cmd`, per unit lewat CLI langsung); (v) penulis manifest `scripts/vo_manifest.py` + pemeriksa `scripts/gvo_cek.py` dibangun dan dibuktikan pada set VO Peraliya (44/44 unit identik dengan catatan produksi). **Utang antarmuka yang masih terbuka:** script-forge §3.1 harus membaca `laju_naskah` dari manifest (doktrinnya sudah menyatakan tempo dari vo-manifest; penamaan basisnya perlu diselaraskan di sana — di luar putaran perbaikan skill ini).

## 12. Khusus format map-timeline (World When)

Butir-butir ini **menggantikan default umum di atas** bila produksi memakai skill `map-timeline` (sumber: `map-timeline` §0 L2, §3.6, §6; `vo-manifest.json` pilot 1204). Contoh manifest §2 (`speed` 100, target 2,1) adalah contoh umum, **bukan** default format ini.

- **Pace terkunci: Peraliya 1,994 kata/dtk (basis kanon), ≈ Helio speed 80, ukur ulang dari WAV nyata.** Helio EN speed 100 terukur **2,503 kata/dtk — BUKAN pace format ini**. Prosedur kunci §3 dijalankan dengan `speed` awal **~80** (bukan bawaan 100): generate 20 unit kalibrasi pada speed ~80 — **tersebar di seluruh naskah (≥2 per bab, tanpa unit what-if)**, bukan 20 baris pertama (baris pembuka bukan wakil naskah 350 baris) — ukur dari WAV nyata, sesuaikan sampai **`laju_naskah_agregat` (basis teks_kanon)** dalam ±5% dari 1,994, baru kunci dan jalankan batch penuh. Angka 1,994 berbasis kanon, jadi yang dibandingkan adalah `laju_naskah`, **bukan** `pace` (basis teks_tts); `pace` tetap diukur dan dicatat. Manifest mencatat `target_pace` = `{"nilai": 1.994, "asal": "keputusan Skipper 2026-12-07 (map-timeline §6): pace Peraliya — impor lintas bahasa yang disengaja, bukan kunci terukur suara ini (pengecualian sadar atas §3/§10)", "pita": 0.05, "satuan": "kata/dtk, basis teks_kanon"}`. **Peringatan alat:** `gvo_cek.py` butir 3 membandingkan `pace_agregat` (basis teks_tts). Selama `teks_tts` = `teks_kanon` (pilot EN tanpa leksikon; manifest lama 1.516 = 1.516) hasilnya sama; begitu leksikon mengubah jumlah token (mis. tahun dieja), butir 3 dinilai MANUAL terhadap `laju_naskah_agregat` dan dicatat di log. **Catatan:** speed ~80 untuk Helio EN **BELUM TERUKUR** — 1,994 berasal dari Peraliya (ID, speed 100); sampai ada manifest EN ≥20 unit, kesetaraan speed ~80 ≈ 1,994 adalah asumsi berlabel, bukan kunci terukur.
- **VO pilot 1204 HARUS direkam ulang penuh.** VO pilot yang ada (106 baris, `proyek-pilot/vo/vo-manifest.json`) direkam di **speed 100, pace agregat 2,503**, dengan `target_pace` 2,5 yang asalnya asumsi **[T]** — bukan pace Peraliya. G0 sudah diputuskan Skipper (2026-12-08 18:14: 23 event dinarasikan + 174 entri daftar timeline tanpa narasi) dan naskah sudah diperluas dan dikunci (`naskah/naskah-1204-v3.2-perdalaman.md`: 350 baris, 4.125 kata; G2 LOLOS). Yang direkam ulang adalah **seluruh naskah TERKUNCI terbaru (v3.2)** — bukan "106 baris + baris baru". Skema ID berubah (`S001`–`S350`); ID lama `S01`–`S106` **tidak sepadan** dengan ID baru (S089 lama ≠ S089 v3.2) — jangan mencocokkan berkas lama ke baris baru lewat nomor. Rekam **satu batch, satu suara (Helio), satu setelan speed baru** ke **folder baru `proyek-pilot/vo-v3.2/`**, bukan `vo/`. Unit lama speed 100 **tidak boleh dicampur** dengan unit baru — itu batch campuran (§6). Folder `vo/` + manifest lamanya menjadi arsip (jangan ditimpa/dihapus); manifest baru ditulis `vo_manifest.py` dari `vo-v3.2/` + naskah terkunci.
- **Segmen what-if berlari cepat — wajib uji dengar.** Segmen what-if pilot (naskah lama S98–S106; di naskah v3.2 = S342–S350, 9 baris berpanel `label "What if — spekulasi"` — rujuk lewat panel/bab, bukan nomor lama) terukur **pace agregat 2,93 kata/dtk** pada speed 100 — jauh di atas pace Peraliya. Pada re-record, segmen what-if tetap satu batch dengan narasi lain (satu setelan), **kecuali** telinga Skipper di G-VO butir 7 menilai kecepatannya mengganggu: bila begitu, turunkan `speed` per unit what-if lewat panggilan CLI per unit (§5) atau tambah jeda (jeda = catatan sutradara di naskah terkunci → diubah lewat script-forge, bukan di sini) — keputusan Skipper (map-timeline L10), bukan angka agen. Uji dengar G-VO butir 7 **wajib mencakup ≥1 unit what-if** (selain sampel awal/klimaks/akhir) untuk episode ini.
- **Gerbang G0 mengikat VO.** VO (termasuk re-record) **tidak dieksekusi sebelum daftar event disetujui Skipper** (map-timeline §3.1 G0). Naskah yang belum diperluas + daftar event yang belum disetujui = VO tidak jalan.
- **Manifest tetap penggaris waktu tunggal.** Durasi terukur dari WAV nyata menggantikan estimasi di shot list sebelum frame dirender; subtitle, cue SFX, dan kemunculan panel semuanya membaca manifest ini — tidak ada yang menghitung ulang timing (§2).
- **`kata_ts` TIDAK wajib — turunan pascarekam, bukan syarat rekaman (diputuskan Opus 2026-12-08; PEMBALIKAN aturan lama di atas).** Jangkar sinkronisasi adalah **per baris**, dari `onset_s` terukur + `offset_s` opsional — tidak perlu rekam ulang VO. `onset_s` diukur sekali untuk 350 WAV (`ffmpeg silencedetect` −45 dB, d=0,05 dtk; onset = akhir hening awal) dan disimpan per baris di `proyek-pilot/assets.json` (sudah diukur 2026-12-08: rata-rata 0,094 dtk, maks 0,146 dtk, 18 unit mulai di 0,000). Bila diinginkan, `kata_ts` dibuat pascarekam lewat forced alignment (WhisperX/aeneas terhadap teks naskah yang sudah diketahui) dan dipakai untuk memecah subtitle lebih presisi; subtitle tanpa kata_ts dicek dengan sampel 20 cue acak (lolos bila selisih ≤0,3 dtk; >3 gagal → buat kata_ts). `offset_s` wajib diisi bila kata kunci event muncul >3 dtk setelah onset (dari kata_ts bila ada; bila tidak, estimasi proporsional jumlah karakter, dicek telinga, dibulatkan ke 0,1 dtk). Manifest tetap mencatat `kata_ts: null` bila belum dibuat — itu bukan deviasi.
