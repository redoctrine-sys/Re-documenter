---
name: video-analyzer
description: >-
  Bedah video jadi (URL atau file lokal) menjadi laporan analisis presisi
  berlapis: storyline, naskah, dialog, voice/audio, art/visual, pola hook
  & CTA, bedah visual per adegan, prompt rekreasi, dan replication
  playbook — timestamp dan pacing dari output tool, transkrip
  terverifikasi, label bukti di setiap klaim. Use when the user says
  "analisis video ini", "bedah video", "analyze this video", "teardown
  video", "deconstruct", "pelajari video acuan ini", "kenapa video ini
  berhasil", "bedah per lapis", or pastes a video URL/file and wants to
  understand how it is built. BUKAN untuk membuat video. Untuk karya
  sendiri, hanya dalam mode banding terhadap acuan; QC rilis tetap
  gerbang G-AUTO video-creator / video-qa.
---

# Video Analyzer

Video masuk, laporan bedah keluar. Skill ini adalah sintesis donor
metode (ditulis ulang, bukan salinan kode) yang disusun berurutan dari
breakdown ke pola ke pelaporan, lalu diperluas untuk video panjang dan
cross-check gerak. Sumber provenans + lisensi: `references/lisensi-model.md`
dan `references/kandidat-sintesis.md` (efisiensi C9/E-2, 2026-12-03).

| Donor | Lapisan yang diberi | Status lisensi | Rujukan |
|---|---|---|---|
| video-scene-deconstructor | lapis (6) + (8): 7 blok bedah visual + prompt rekreasi | skill lokal pemilik | `kandidat-sintesis.md` |
| Format berlapis A1 (story-analysis-core v1.1) | lapis (1)–(5), 1 file per video, label bukti | internal | `kandidat-sintesis.md` |
| video-breakdown (naticorrea-03) | peta frame→waktu + pacing | MIT | `breakdown-pacing.md`, `kandidat-sintesis.md` |
| video-analyze (Mharis-code) | taksonomi hook/CTA, intisari, playbook | MIT | `pola-hook-cta.md`, `kandidat-sintesis.md` |
| youtube-video-analyzer (dmazumdar186) | video panjang: dedup, tiling, dry-run | **abu-abu — lisensi belum jelas**, disadur atas izin Owner 2026-12-02 | `video-panjang.md`, `kandidat-sintesis.md` |
| claude-vision (mikefutia) | cross-check gerak Gemini | **abu-abu — lisensi belum jelas**, disadur atas izin Owner 2026-12-02 | `cross-check-gemini.md`, `kandidat-sintesis.md` |
| watchutube (mercyofel247-prog/ab) | metode lapis ukur V1 | **tanpa lisensi**, disadur atas keputusan Owner | `lisensi-model.md` |
| cvflix CompositionAnalyzer | komposisi V2 | MIT | `lisensi-model.md` |
| frame-analysis-patterns (ameenaliu) | protokol baca V4 | **belum terverifikasi** (jangan anggap MIT/Apache) | `lisensi-model.md` |
| rea-video | metrik cahaya V2 | lihat berkas rujukan | `visual-dalam.md` bagian Lapis V2 |

Yang ditambahkan skill ini di atas para donor: **pipeline presisi
berbasis tool**. Timestamp, batas adegan, dan angka dasar datang dari
output tool (deteksi adegan, ffprobe, ASR) — bukan dari tebakan model
melihat frame. Model membaca frame dan transkrip yang sudah disejajarkan
timestamp-nya, lalu menulis analisisnya.

Prinsipnya satu kalimat: **klaim tanpa bukti yang bisa ditunjuk bukan
analisis — itu karangan.**

---

## Aturan presisi (KERAS — tidak bisa ditawar)

1. **Timestamp dari tool.** Batas adegan/shot diambil dari output deteksi
   adegan (PySceneDetect atau ffmpeg scene-select) atau peta frame
   ber-timestamp (pts_time). Dilarang mengarang timestamp dari kesan
   menonton. Kalau hanya sampling interval yang tersedia, tulis
   resolusinya apa adanya (mis. "sampling 10 detik — batas shot adalah
   perkiraan dalam rentang itu").
2. **Transkrip diverifikasi.** Utamakan caption resmi/manual dari sumber
   (yt-dlp VTT). ASR (faster-whisper / whisper.cpp) adalah fallback dan
   wajib dilabeli sebagai ASR. Spot-check ASR terhadap audio di minimal
   3 titik (awal, tengah, akhir); catat salah dengar yang ditemukan.
   Celah transkrip (rentang tanpa baris) dicatat eksplisit — jangan
   diisi parafrase.
3. **Label bukti di setiap klaim faktual.** Pakai sistem label di bawah.
   Klaim tanpa label dianggap belum ditulis.
4. **Jangan mengarang detail.** Yang tidak terlihat di frame = tidak
   ditulis sebagai fakta. Yang tidak terdengar/tertulis di transkrip =
   tidak dikutip sebagai ucapan. Frame tak terbaca → `[TIDAK TERBACA]`,
   isi tidak ditebak. Nama tokoh hanya dari transkrip/teks di layar,
   bukan dari tebakan wajah.
5. **Angka dasar terukur, bukan kesan.** Jumlah kata, WPM, jumlah shot,
   durasi per shot, rasio baris musik, hitungan kata kunci — semua
   dihitung dari file hasil pipeline, dan sumber hitungannya disebut.
6. **Keterbatasan diwarisi terbuka.** Setiap laporan membuka dengan
   basis bukti + batasannya (resolusi sampling, sumber transkrip,
   bagian yang tidak terjangkau). Pembaca harus tahu seberapa kuat
   laporan ini sebelum membaca isinya.

### Label bukti

| Label | Arti |
|---|---|
| `[TERBUKTI-TRANSKRIP]` | Ada di teks transkrip; kutip dengan timestamp |
| `[TERBUKTI-FRAME]` | Terlihat di frame hasil ekstraksi; kutip nomor frame/timestamp-nya |
| `[TERBUKTI-TEKS-LAYAR]` | Teks terbaca di dalam frame (title card, caption bakar, OCR) |
| `[TERBUKTI-OCR]` | Teks terbaca mesin OCR pada timestamp tertentu; conf dicatat (`ukur_teks_layar.py`) (perbaikan C1/A2, 2026-12-03) |
| `[TERBUKTI-AUDIO]` | Terdengar/terukur dari trek audio (musik, jeda, loudness) |
| `[TERBUKTI-METADATA]` | Dari metadata tool (judul, durasi, resolusi, uploader) |
| `[INFERENSI]` | Simpulan dari pola bukti — nyatakan pola pendukungnya |
| `[BP]` | Berdasarkan pola (dipakai di mode katalog: isi video belum dibedah langsung) |
| `[TIDAK TERBACA]` | Frame/bagian tak terbaca — isi TIDAK dikarang |

---

## Mode banding (acuan vs karya) (perbaikan C8, 2026-12-03)

**Kapan:** membandingkan produksi kita sendiri dengan satu/lebih video
acuan. Ini satu-satunya jalur analyzer menyentuh karya sendiri; ia
mengukur jarak ke acuan, bukan meluluskan rilis (gerbang rilis tetap
G-AUTO video-creator / video-qa). Alasan: analyzer yang hanya mengukur
karya terhadap aturan sendiri ("dalam pita mode") tidak melihat bahwa
karya "patuh" bisa tetap jauh tertinggal dari produksi acuan.

**Label asal angka (WAJIB, tiap angka di tabel banding):**
`[UKUR SESI INI]` = diukur alat pada sesi ini · `[BERKAS <nama>]` =
dikutip dari berkas yang sudah ada. Keduanya tidak dicampur dalam satu
sel; angka tanpa label tidak boleh masuk tabel.

**Tabel banding (baris tetap, kolom: karya · acuan 1..n):**
durasi · WPM · CPM (cuts per minute dari batas v1 bila ada) ·
p10/p50/p90 panjang shot · shot <1 dtk · shot ≥10 dtk · % durasi
gerak-isi / kamera / statis (dari V3 `gerak` bila ada) · % durasi
kartu-grafik · detik teks/menit + kebocoran kode (`ukur_teks_layar.py`,
OCR) · aset berulang (lapis v1 `aset_berulang`) · jeda VO ≥1,5 dtk
struktural · % durasi bermusik · SFX/menit · LUFS/TP. Baris tanpa data
ditulis **TIDAK ADA DATA** — tidak pernah ditaksir.

**Blok "pita acuan":** per metrik, rentang teramati di seluruh video
acuan (min–maks), berlabel **[T]** sampai ada ≥3 video acuan. Blok ini
adalah bentuk yang dibaca skill create sebagai target (clip-on
TERUKUR / story-and-shots §3a / target tempo produksi-vo). Konvensi
berkas: `pita-acuan-<kanal>.json`, tiap entri berfield
`{metrik, min, maks, n_video, sumber[], label}`:

```json
[
  {"metrik": "p50_shot_s", "min": 2.1, "maks": 3.4, "n_video": 2,
    "sumber": ["fern-pilot-hijack/pacing-v1.txt", "fern-trump-shooting/pacing-v1.txt"],
    "label": "T"},
  {"metrik": "wpm", "min": 138, "maks": 151, "n_video": 3,
    "sumber": ["a/ukur_audio", "b/ukur_audio", "c/ukur_audio"], "label": "terukur"}
]
```

Metrik yang tidak terukur pada suatu acuan: acuan itu tidak dihitung
di `n_video` untuk metrik tersebut.

### Mode QC map-timeline (World When — G4)

**Kapan:** QC v1 episode map-timeline (map-timeline §3.11 G4). Ini
pengecualian dari aturan "untuk karya sendiri, hanya dalam mode banding":
untuk episode map-timeline, analyzer adalah salah satu dari tiga lapis QC
v1 (bersama video-qa dan review_kontinuitas) — ia menguji karya sendiri
terhadap layout v6.4 dan peta v4 yang terkunci, bukan meluluskan rilis
sendirian (vonis akhir tetap G-HUMAN/Skipper).

**Daftar cek (tiap cek = TEMUAN bila gagal; catatan ≠ lulus):**

- **Layout v6.4:** rel timeline di KANAN 224 px penuh atas-bawah; event
  aktif DIPATOK di slot bawah dan sesuai dengan yang dinarasikan; event
  masa depan TIDAK tampil di rel; panel CK 830×467 (gambar kiri + info
  kanan 2:1); subtitle band 97 px tepi-ke-tepi terpotong di rel; ticker
  kiri atas mengikuti jendela aktif (bukan statis); legenda di bawah rel
  dengan simbol warna jenuh; font Alegreya. Rel melangkah naik 44 px/400
  ms ease-out cubic lalu diam; tanpa thumbnail (strip warna wilayah 4 px
  di kiri tiap entri).
- **Peta v4:** peta dasar TANPA garis batas polity (border hanya untuk
  polity event aktif + tetangga langsungnya); 7 wilayah event masing-masing
  satu warna bold BERBEDA; M1/M2 sembunyi default; laut = kertas tanpa
  warna; tanpa bingkai piano-key dan tanpa garis tepi globe.
- **Sinkronisasi panel–timeline–narasi:** teks panel = baris narasi dari
  naskah ATAU kutipan bersumber dengan atribusi; panel, rel, dan narasi
  menunjukkan event yang sama pada waktu yang sama. Tidak sinkron =
  TEMUAN (cacat v4 yang paling merusak). Toleransi diputuskan Opus
  2026-12-08: panel↔rel↔ticker 0 frame; awal transisi visual ↔ onset
  suara target −0,20 dtk (diterima −0,40 s.d. +0,10 s); panel masuk
  onset_s + offset_s − 0,20 dtk, ditahan min 6 dtk.
- **Teks panel vs footer:** teks panel tidak boleh tumpang tindih footer/
  band subtitle; wilayah event berwarna tanpa label nama polity kecil di
  peta = TEMUAN (warna event TIDAK butuh entri legenda — diputuskan Skipper
  2026-12-08; warna memperjelas border, identitas negara dari label nama di
  peta, map-timeline §4).
- **Gambar panel:** SATU gaya (Delacroix asli + AI ala Delacroix), beda
  tiap event; generate berlabel "AI generated" di layar; tidak ada
  pergantian gaya lukisan asli.
- **Marker:** marker event tetap di lokasi sesudah panel memudar; warna
  isi marker sama dengan legenda (bintang emas, kotak biru, X merah).
- Tulis tiap temuan dengan timestamp + nomor frame `[TERBUKTI-FRAME]`,
  seperti lapis (6). Aturan marker lampau mengecil (usulan Opus, belum
  diputuskan Skipper) TIDAK dipakai sebagai gerbang — bila terlihat
  janggal, catat sebagai pertanyaan untuk Skipper, bukan sebagai TEMUAN.

## Pipeline

### Tahap 0 — Ingest & metadata

- Input: file lokal (.mp4/.mov/.webm/dll) — jalur utama — atau URL
  (YouTube/TikTok/IG/X/apa pun yang didukung yt-dlp).
- URL → unduh dengan `yt-dlp` (Unlicense) sekalian subtitle-nya
  (manual dulu, baru auto-caption) — **hanya dengan izin user**:
  mengunduh bukan langkah default; minta persetujuan user untuk
  URL itu sebelum unduhan pertama, dan hormati hak serta syarat
  sumbernya. Tanpa izin, berhenti dan minta berkas lokalnya.
  File lokal → pakai apa adanya.
- `ffprobe`: durasi, resolusi, fps, codec, ada/tidaknya trek audio.
  Catat sebagai `[TERBUKTI-METADATA]`.
- Buat folder kerja per video: `frames/`, `frames/times.txt`,
  `pacing.txt`, `transcript.txt`, `scenes.csv`, `meta.txt`,
  `audio-metrics.txt`, `visual_frames/`, `visual.json`. (`times.txt` dan `pacing.txt` adalah keluaran
  wajib lapisan breakdown — lihat Tahap 1; `visual_frames/` dan
  `visual.json` adalah keluaran Lapis Visual Dalam, dan
  `objek-latar.json` keluaran Lapis V3-nya — lihat Tahap 1.5.)
- **Mesin ukur resmi:** `scripts/ukur_video.py <video> --out
  <folder-kerja>` menghasilkan `meta.txt`, `scenes.csv`, `pacing.txt`,
  `frames/` + `times.txt`, dan `grids/` dalam satu jalan — dipanen dari
  pipeline ukur produksi Fern yang terbukti (ambang adegan 0,35, dedup
  dhash Hamming <6, grid 4×4 bertlabel waktu). **Prasyarat keras:** ffmpeg/ffprobe di PATH + Python 3 dengan
  `Pillow` dan `imagehash` terpasang (`pip install Pillow imagehash`);
  skrip memeriksanya di awal dan berhenti dengan pesan jelas bila ada
  yang kurang. Bukti jalan pertama (2026-12-02): video referensi
  Fern "How a Pilot Hijacked a Plane" (716 dtk) → 75 cut, 75 frame
  sesudah dedup, 5 grid; dua kali jalan menghasilkan berkas teks yang
  identik. Opsi `--detector ffmpeg|scenedetect`: `ffmpeg` adalah
  baku (keluaran mode ini tidak berubah); `scenedetect` memakai
  PySceneDetect (BSD-3-Clause) ContentDetector dengan format
  keluaran yang sama — angka cut boleh berbeda, dan skrip gagal
  di awal dengan pesan jelas bila pustakanya belum terpasang.
  Pengukuran audio pendampingnya ada di skill audio-analyzer
  (`scripts/ukur_audio.py`).

### Tahap 1 — Deteksi adegan & sampling frame (berbasis tool)

Urutan preferensi:

1. **Mesin ukur resmi** `scripts/ukur_video.py` dengan salah satu
   detektor: `--detector ffmpeg` (baku — ffmpeg scene-select →
   daftar cut + `pts_time` tiap frame sebagai peta frame→waktu;
   keluaran mode ini tidak berubah) atau `--detector scenedetect`
   (PySceneDetect ContentDetector, content-aware → daftar adegan
   dengan timecode presisi; format keluaran sama, angka cut boleh
   berbeda; butuh paket `scenedetect` terpasang — skrip gagal di
   awal bila tidak ada).
2. **Fallback interval** untuk video statis/talking-head (deteksi adegan
   hampir kosong): sampling berkala (default 5–10 detik) — dan labeli
   resolusinya di laporan.

- Kelompokkan frame menjadi **shot**: kelompok frame berurutan dengan
  visual yang tidak berubah signifikan = 1 shot (pola shot list A1:
  Semeru 29 shot/168 frame, Bank Gaib 65/232, Mermaids 51/147,
  SOSOK TUA 34/318 — contoh angka dari korpus analisis internal
  pemilik skill; berkas korpusnya tidak diterbitkan di repo ini dan
  angka ini hanya ilustrasi pola pengelompokan, bukan acuan target).
- Montase sangat cepat (cut < 1 detik): kelompokkan sebagai satu
  "montage sequence", deskripsikan polanya, jangan berpura-pura membaca
  tiap frame.
- Dedup frame nyaris identik (imagehash) untuk video panjang supaya
  budget baca frame tidak habis di frame kembar.
- Opsional: contact sheet bertlabel waktu untuk membaca banyak frame
  sekaligus.
- Cap wajar: ±80–120 frame per video; video > 30 menit boleh lebih,
  tapi nyatakan cap-nya.

### Peta waktu & pacing (WAJIB — lapisan breakdown)

Dua keluaran ukur harus selalu dihasilkan di tahap ini; spesifikasi
penuh di `references/breakdown-pacing.md`:

- **`times.txt`** — peta frame→waktu dari `pts_time` ffmpeg: setiap
  frame yang dibaca model bisa dirujuk sebagai "frame NNN @ MM:SS".
  Tanpa peta ini, kutipan timestamp visual tidak sah.
- **`pacing.txt`** — ritme potongan TERHITUNG dari daftar waktu cut:
  jumlah cut, waktu cut pertama, jeda rata-rata + median, rentang
  statis terpanjang + posisinya, CPM (cut per menit), dan flag
  otomatis (`slow-open` bila 3 detik pertama tanpa perubahan visual;
  `static/slow` bila jeda rata-rata > 4 dtk; `very-fast` bila
  < 0,7 dtk; `single-shot` bila 0 cut). Catat ambang deteksi yang
  dipakai (default scene 0.3–0.4).
- Pacing adalah heuristik POTONGAN, bukan bacaan gerak di dalam
  shot — jangan pernah menyajikannya sebagai analisis gerak.
- Jendela analisis sebagian (mis. hanya menit 5–10) diperbolehkan:
  potong dulu dengan ffmpeg (`-ss`/`-to`) lalu jalankan tahap ini
  pada jendelanya, dan labeli rentangnya di laporan.

### Tahap 1.4 — Lapis Teks Layar (ukur_teks_layar.py) (perbaikan C1/A2, 2026-12-03)

Pemeriksa kedua teks layar (pemeriksa utama ada di skill create): OCR
atas SELURUH video pada 2 fps, lalu empat turunan terukur.
- **Perintah:** `~/venv-analyzer/bin/python -I scripts/ukur_teks_layar.py
  <video> --out <folder-kerja>` (opsi `--pita-bawah 0.125 --margin 0.02
  --ambang-kartu 0.05`); ulang turunan atas OCR yang ada:
  `--dari-json teks-layar.json`. Jalan video berjalan **bertahap
  sebagai perilaku bawaan**: hasil per frame ditulis ke
  `teks-layar.frame.jsonl` dan jalan yang terbunuh dilanjutkan
  otomatis oleh perintah yang sama (ikatan sha256 video + fps +
  konf-min + mesin; keadaan yang tidak cocok ditolak). Mode lama
  sekali-jalan tetap tersedia lewat `--sekali-jalan`.
- **Prasyarat:** mesin OCR — keputusan D1 Owner (2026-12-03):
  **RapidOCR** (`rapidocr-onnxruntime`, teruji 1.4.4, terpasang di
  `~/venv-analyzer`) sebagai mesin baku; `pytesseract`+biner
  tesseract sebagai cadangan. Jalankan selalu dengan interpreter
  venv di atas — `python3` sistem tidak membawa mesinnya. Model
  PP-OCRv4 andal untuk aksara Latin/CJK; aksara lain (mis. Sinhala)
  terbaca sebagai sampah dan menjadi derau turunan (c). Tanpa
  mesin: kode keluar 2, pesan "mesin OCR tidak terpasang — lapis
  teks layar [TIDAK TERUKUR — tanpa OCR]".
- **Keluaran:** `teks-layar.json` ({meta: sha256 video, fps,
  konf-min, mesin, status lengkap/parsial; items: {t, box 0–1,
  teks, conf}}), `teks-layar.frame.jsonl` (keadaan bertahap per
  frame), dan `teks-layar-ringkas.txt`: kebocoran_kode (kode kerja
  seperti `K1`, `C-09`, frasa kerja `konflik terbuka`/`tabel
  konflik`/`perlakuan konflik`/`celah terbuka`/`celah riset`/
  `lembar fakta`/`rakitan`/`rekon`), tabrakan_teks (teks vs pita
  subtitle ≥0,5 dtk), margin (kandidat teks terpotong),
  detik_teks_per_menit + kartu_beruntun_terpanjang. Label:
  `[TERBUKTI-OCR]`. Turunan hanya terbit bila data lengkap, atau
  berlabel **PARSIAL s/d mm:ss** bila jalan terputus.
- **Aturan:** satu hit kebocoran_kode = kandidat **TEMUAN MERAH** —
  dinyatakan final hanya sesudah konfirmasi mata atas frame-nya
  (lihat Catatan batas). Tanpa OCR, butir teks layar di Basis
  bukti ditulis `[TIDAK TERUKUR — tanpa OCR]`.
- **Catatan batas terukur (2026-12-03):** (b) tabrakan_teks hanya
  melihat irisan kotak non-subtitle × subtitle — tabrakan TIDAK
  terdeteksi bila teks isi berpusat di dalam pita (terklasifikasi
  subtitle) atau bila tumpukan meleburkan bacaan OCR jadi satu
  kotak; 0 rentang pada film pra-pita BUKAN bukti bersih. (a) dapat
  berpositif-palsu — pada artefak data berlabel mikro padat (mis.
  kode stasiun seismogram, conf rendah) maupun pada teks sah
  berkeyakinan tinggi yang kebetulan cocok pola (mis. "Jet F-16
  dan C-130") — karena itu **setiap** hit (a) wajib dikonfirmasi
  mata sebelum TEMUAN MERAH dinyatakan final. Sebaliknya 0 hit
  (a) BUKAN bukti bersih: salah baca 0↔O dan 1↔I dapat
  menyembunyikan kode, dan `[T]`/`TODO` belum dipola. (c) tidak
  memeriksa tepi bawah; kandidatnya mencakup derau tetap: judul
  lebar-penuh by-design, kredit bergulir, dan papan aksara
  non-Latin yang salah baca — triase mata wajib.
- **Status [T]:** SUDAH dijalankan pada video nyata (2026-12-03,
  RapidOCR 1.4.4) — dengan catatan jalur: Peraliya final-bersih
  (770 frame) dan Juliane-Fern final (859 frame) diproses lewat
  **driver bertahap di luar skill**, dan turunan resmi dijalankan
  atas hasilnya lewat `--dari-json`; jalur resmi ujung-ke-ujung
  dalam satu proses skrip baru selesai pada video sintetis 4 dtk.
  Terbukti: turunan (a) menangkap kode betulan pada **teks
  sintetis** (di dua film nyata tidak ada kebocoran asli untuk
  ditangkap); turunan (c) menangkap cacat tepi yang diketahui.
  Terbatas: turunan (b) GAGAL pada lima jendela tabrakan
  terdokumentasi; presisi (c) rendah. Laporan:
  `uji-rapidocr-20261203.md`. Sejak perbaikan tahap 3
  rantai malam (2026-12-03), mode bertahap itu menjadi perilaku
  bawaan skrip sendiri. Status tetap [T].
- **Map-timeline (v6.4):** jalankan dengan `--pita-bawah 0.135` (97/720),
  bukan bawaan 0.125. Skrip belum mengenal rel kanan 224 px: teks rel,
  legenda, dan ticker menghasilkan WARN margin (derau dikenal — triase
  mata), dan label peta yang masuk zona rel TIDAK terdeteksi (cek mata
  wajib di setiap pull-back). Teks panel CK yang tumpang tindih
  footer/band subtitle = TEMUAN MERAH sesudah konfirmasi mata; teks isi
  yang berpusat di dalam pita subtitle tetap diklasifikasi subtitle
  (batas (b) di atas berlaku).

### Tahap 1.5 — Lapis Visual Dalam (ukur_visual.py)

Lapisan ukur visual per shot dan per batas shot — transisi
terklasifikasi, palet/tone, dan tekstur — semuanya dari tool, semua
berstatus **[T]** (terukur alat, belum terkalibrasi terhadap
penilaian manusia). Definisi metrik, taksonomi transisi, dan semua
ambang: `references/visual-dalam.md`. Metode klasifikasi transisi
dari profil frame-diff adalah saduran **watchutube**
(mercyofel247-prog/ab, tanpa berkas lisensi — DISADUR atas izin
Owner 2026-12-02, ditulis ulang dengan kode sendiri).

- **Mesinnya:** `scripts/ukur_visual.py <video> --out <folder-kerja>
  --lapis v1 [--kedalaman CEPAT|STANDAR|DALAM] [--frame-per-shot N]
  [--ubin 0|2|3] [--detector ffmpeg|scenedetect]`, dijalankan dengan
  `~/venv-analyzer/bin/python`. Menulis seksi `visual_dalam.v1` ke
  `visual.json` di folder kerja (seksi lapis lain tidak disentuh) dan
  frame contoh + ubin ke `visual_frames/` untuk lapis berikutnya.
- **Prasyarat keras:** ffmpeg/ffprobe di PATH + numpy, Pillow,
  opencv (cv2), scikit-learn (semua sudah ada di `~/venv-analyzer`;
  tanpa pin baru). Skrip memeriksa di awal dan berhenti dengan pesan
  jelas bila ada yang kurang. Ia membaca daftar shot dari
  `scenes.csv` folder kerja — bila berkas itu belum ada, skrip gagal
  di awal ("jalankan ukur_video.py dulu"), kecuali `--detector`
  disebut eksplisit untuk deteksi di tempat lewat jalur yang sama
  dengan `ukur_video.py`.
- **Isi seksi `v1`:** per batas shot — jenis transisi
  (`hard_cut`/`fade_dari_ke_hitam`/`fade_dari_ke_putih`/`dissolve`/
  `kandidat_wipe`) + `keyakinan` + angka pendukung + kandidat J/L-cut
  dari lompatan RMS audio; batas punya dua sumber: `scenes.csv` dan
  `sapuan` (kandidat gradual tambahan dari sapuan profil
  perubahan-per-0,5-dtk pada sampling 5 fps — dissolve antar still
  yang luput dari detektor adegan). Per shot —
  palet k-means (hex + porsi), saturasi/kecerahan rata-rata
  (`signalstats`), tekstur klasik (ketajaman Laplacian, σ noise,
  % blok datar, entropi, kepadatan tepi) + penanda `diagram`. Agregat
  — palet keseluruhan, kurva tone per menit, distribusi transisi.
- **`aset_berulang` (perbaikan C3/A5 / usulan V-4, 2026-12-03):** `v1.aset_berulang` = `[{frame, muncul_di:[t…], jumlah, status}]` — semua frame contoh di-dhash; gambar sama/hampir sama (Hamming <6) yang muncul di shot **tak bersebelahan** dikelompokkan (shot berurutan dilebur jadi satu kemunculan). ≥3 kemunculan = `TEMUAN`, 2 = `info`. Ini pemeriksa kedua bagi anggaran tampil aset (≤2 shot per produksi) yang dijaga di rencana, sourcing, dan perakitan; dedup dhash `ukur_video.py` hanya membandingkan dengan frame sebelumnya sehingga tidak menangkapnya. Terukur dari frame contoh, jadi pengulangan di antara sampel yang luput tidak terlihat [T].
- **Doktrin Sampel & Ubin:** beban = frame contoh × ubin, bukan
  durasi video. CEPAT = 1 frame/shot tanpa ubin; STANDAR (baku) =
  3 frame/shot + ubin 3×3 hanya pada shot berpenanda `diagram`;
  DALAM = 3 frame/shot + contoh per detik pada shot ≥ 30 dtk
  (dibatasi 300 frame) + ubin pada semua frame contoh.
- **Cara memakai di laporan:** angka `v1` adalah bahan lapis (5)
  ART/VISUAL dan (6) BEDAH VISUAL — kutip sebagai `[TERBUKTI-FRAME]`
  dengan status [T]-nya dinyatakan; klasifikasi berkeyakinan rendah
  atau `detail.sinyal_lemah = true` tidak boleh disajikan sebagai
  vonis. Kandidat J/L-cut selalu disebut kandidat.
- Bukti jalan V1 (3 klip uji, transisi terklasifikasi benar pada cek mata): narasi per klip dipindah ke `references/visual-dalam.md` bagian "Riwayat kalibrasi" (efisiensi C9/E-1, 2026-12-03).
- **Kalibrasi sapuan (2026-12-03): recall transisi V1 kini 98% (54/55, FP 0)** **dalam-sampel** — profil disetel pada bahan yang sama; recall buta belum diukur (perbaikan C8, 2026-12-03). Pada footage bergerak (Fern) presisi kandidat sapuan tambahan belum terukur — kandidat tetap berstatus kandidat. Narasi kalibrasi lengkap: `references/visual-dalam.md` bagian "Riwayat kalibrasi" (efisiensi C9/E-1, 2026-12-03).
- **Lapis V2 — komposisi + cahaya terukur** (paket V2, v3.4.0):
  perluasan mesin yang sama, `ukur_visual.py <video> --out
  <folder-kerja> --lapis v2 [--model-yunet <path>]` — atau
  `--lapis semua` untuk V1+V2 satu jalan. V2 menumpang frame contoh
  + seksi `v1` dari jalan V1 (parameter kedalaman yang sama, tidak
  ada sampling baru); bila seksi `v1` belum ada, skrip gagal di
  awal. Isi seksi `visual_dalam.v2`: per frame contoh — komposisi
  terukur saduran metode cvflix (`thirds` dari sudut Shi-Tomasi,
  `simetri` flip, garis pemandu Canny+Hough per kelas sudut,
  `keseimbangan` intensitas) → `skor_komposisi` 0–100 + label
  `teknik_terdekat` dari kosakata taksonomi komposisi (skor mentah
  selalu disimpan di samping labelnya); cahaya terukur saduran
  rea-video pada `wilayah_ukur` (`rasio_kontras` persentil,
  `kelembutan` tepi, `suhu_warna` dari rasio kanal, arah cahaya
  hanya sebagai kandidat berlabel [T]). Agregat per shot + per
  video (skor median, distribusi teknik). `wilayah_ukur` selalu
  dicatat per frame: `wajah_yunet` bila pemanggil menyebut
  `--model-yunet` dengan berkas model yang ia verifikasi sendiri
  (jalur ini belum teruji — model tidak disalin ke skill ini),
  selain itu `wilayah_tertajam` (blok Laplacian tertinggi) sebagai
  taksiran — pada wilayah taksiran ini `kelembutan` bias ke
  "keras", baca dengan catatan di `references/visual-dalam.md`.
  **Status kelembutan (kalibrasi 2026-12-03): DICABUT dari
  `kelas_cahaya`/`brief_create`** — distribusinya jenuh secara
  konstruksi di semua pilihan wilayah (ia mengukur kontras tepi
  yang terdeteksi, bukan kelembutan bayangan); angka mentah
  `gradien_tepi` tetap terbit sebagai statistik kontras tepi, dan
  `kelas_cahaya` Lapis K kini murni `kontras_<rendah|sedang|tinggi>`.
  Metrik komposisi juga bertambah dua detail deskriptif wilayah
  (`pusat_wilayah`, `thirds_wilayah_maks`) — bukan masukan label.
  Definisi metrik, rumus skor, dan aturan pemetaan label: berkas
  yang sama, bagian Lapis V2. Bukti jalan + kalibrasi komposisi (2026-12-03): label teknik masih salah pada sebagian frame cek mata (di bawah ambang gagal 30%); kalibrasi TIDAK mengubah tingkat kesalahan — pemetaan label tetap, aturan wilayah usulan ditolak oleh pengukurannya sendiri. Angka per klip: `references/visual-dalam.md` bagian "Riwayat kalibrasi" (efisiensi C9/E-1, 2026-12-03).
  Rincian: `references/visual-dalam.md` bagian Lapis V2.
- **Lapis V3 — objek & latar (model)** (paket V3, v3.7.0):
  mesin BARU `scripts/ukur_objek_latar.py <visual.json> [--out
  <objek-latar.json>] [--kedalaman CEPAT|STANDAR|DALAM]
  [--frame-per-shot 1|3] [--prompt "frasa . frasa ."]
  [--dir-model <folder>]`, dijalankan dengan
  `~/venv-visual/bin/python` (venv TERPISAH: torch CPU +
  transformers + torchvision — jangan venv-analyzer). Menumpang
  frame contoh + seksi `v1` dari jalan V1 (video TIDAK didekode
  ulang) dan menulis berkas keluaran SENDIRI `objek-latar.json`
  di folder kerja — `visual.json` tidak diubah. Tiga model
  berjalan SERIAL, tiap model dimuat SEKALI per proses, dan
  tahap menyiapkan bobot berjalan TERPISAH sebelum inferensi
  (pelajaran probe: jalan DINO pertama mati SIGTERM saat unduh
  + inferensi berjalan bersamaan): **Places365** ResNet50
  (jenis latar per frame contoh, semua frame contoh,
  ±0,3 dtk/frame) + **Depth Anything V2 Small** (statistik
  kedalaman latar per frame contoh — rerata/rentang/indikator
  datar, semua frame contoh, ±1,6 dtk/frame) + **Grounding
  DINO tiny** (inventaris objek open-vocabulary per frame —
  label, skor, kotak, rasio luas — ±25 dtk/frame sehingga
  **bertingkat: bawaan 1 frame per shot** (frame tengah);
  `--frame-per-shot 3` hanya untuk tingkat DALAM / perintah
  eksplisit; anggaran satu video 76 shot STANDAR ≈ 36 menit
  dan hampir seluruhnya DINO). Aturan mengikat dari probe:
  label Places365 pada shot berpenanda `diagram` ditandai
  `tidak_berlaku: "diagram"` dan TIDAK disimpan sebagai label
  adegan. Prompt objek bawaan (titik keputusan D4) berstatus
  [T] — `person . vehicle . building . animal .` — dan diganti
  utuh lewat `--prompt` (benda kunci disebut pemanggil). Rasio
  luas objek berasal dari KOTAK deteksi, bukan masker:
  **SAM 2 ditunda** (model terberat, belum diprobe) — belum ada
  masker, gerak objek, atau porsi layar eksak di lapis ini.
  Definisi bidang, anggaran waktu terukur, dan status
  kalibrasi indikator datar: `references/visual-dalam.md`
  bagian Lapis V3. Bukti jalan V3: cakupan 100% di tiga klip uji; **indikator datar kedalaman terbukti LEMAH** pada grafis rinci (utang kalibrasi — pemisah terkuat adalah std mentah; indikator datar bukan gerbang). Angka per klip: `references/visual-dalam.md` bagian "Riwayat kalibrasi" (efisiensi C9/E-1, 2026-12-03).
- **Lapis V4 — protokol baca visual-dalam** (paket V4, v3.5.0):
  lapis penilaian mata terstruktur di atas keluaran ukur —
  BUKAN skrip. Protokol penuh: `references/protokol-visual-dalam.md`
  (checklist 9 butir per frame contoh + blok karakter diagram +
  aturan batching per shot + aturan sintesis adegan). Dijalankan
  sesudah `--lapis v1` dan `--lapis v2` pada folder kerja yang
  sama, sebelum/seiring penulisan lapis (5) dan (6). Cakupan
  mengikuti tingkat kedalaman jalan ukurnya: CEPAT = hanya frame
  kunci; STANDAR (baku) = semua frame contoh shot yang dibedah;
  DALAM = ditambah ubin pada semua frame diagram/teks. Isiannya
  terjangkar ke angka `v1`/`v2` (palet wajib dibandingkan, label
  teknik `v2` dikonfirmasi atau dikoreksi dengan alasan tertulis,
  arah cahaya dibaca dari bayangan) dan berstatus **[T] permanen**
  untuk yang bersifat penilaian. Hasilnya adalah catatan per frame
  dalam format baku protokol, tinggal di **laporan analisis**
  (diringkas ke lapis (5), ditulis per shot di lapis (6)) — bukan
  JSON, dan koreksinya tidak menimpa `visual.json`. Protokol
  berjalan dengan bacaan mata pada frame/ubin; kotak OCR dari
  `ukur_teks_layar.py` (RapidOCR — mesin baku keputusan D1 Owner,
  2026-12-03) adalah masukan terukur opsional. Bukti jalan V4: 11 frame uji terisi penuh (konfirmasi + koreksi label `v2` dengan alasan). Rincian: `references/visual-dalam.md` bagian "Riwayat kalibrasi" (efisiensi C9/E-1, 2026-12-03).

### Lapis K — Spesifikasi Keputusan Sumber (keputusan_sumber.py)

Lapis keluaran (paket K-penuh, v3.8.0; K-minimal v3.6.0 adalah
keadaannya tanpa data V3): menurunkan **saran rute
sumber per shot** dari keluaran lapis ukur — peran yang diputuskan
Owner 2026-12-02: analyzer yang mengusulkan cara memilih footage
atau perlu create. Ia tidak mengukur apa pun; ia menerapkan tabel
aturan eksplisit di atas ciri terukur. **Lapis ini pemberi saran,
bukan gerbang produksi:** keputusan akhir sumber per shot milik
manusia lewat gerbang konsumennya (G-FOOTAGE di footage-finder /
produser di video-creator); saran boleh ditimpa dengan disposisi
tertulis, dan akurasi rutenya terbatas — lihat butir status
akurasi di bawah (narasi uji: `references/visual-dalam.md` "Riwayat
kalibrasi") sebelum memperlakukannya sebagai vonis.
Definisi aturan, ambang, format masukan/keluaran, dan batasnya:
`references/visual-dalam.md` bagian "Lapis K".

- **Mesinnya:** `scripts/keputusan_sumber.py <visual.json> --out
  <spesifikasi-sumber.json> [--shot <daftar-shot-produksi.csv>]
  [--protokol <catatan-protokol.json>] [--objek-latar
  <objek-latar.json>] [--teks-shot <teks-shot.json>]
  [--toleransi <berkas.json>] [--judul <label>]`, dijalankan dengan `~/venv-analyzer/bin/python`
  (hanya pustaka standar). Prasyarat keras: `visual.json` dengan
  seksi `v1` DAN `v2` — kurang satu, skrip gagal di awal.
  `objek-latar.json` Lapis V3 dicari otomatis di folder visual.json
  (atau disebut lewat `--objek-latar`): ada → spesifikasi K-penuh,
  tidak ada → perilaku K-minimal. Mode cek
  kandidat: `--spec <spesifikasi.json> --cek <visual.json kandidat>
  --untuk <id shot>` (kandidat diukur `ukur_visual.py` lebih dulu;
  still dibungkus jadi video pendek supaya lintasan ukurnya sama)
  — plus **cek kehadiran objek wajib** bila data objek kandidat
  (`objek-latar.json` kandidat) tersedia: objek wajib yang hilang
  = GAGAL dengan objeknya disebut; tanpa data itu cek objek
  dilewati dan tercatat dilewati, bukan dianggap lolos.
- **Isi spesifikasi** (JSON + tabel baca `.md` di sampingnya): per
  shot — `klaim_narasi` (opsional: kalimat narasi yang dilayani
  shot, teks manusia dari berkas `--teks-shot`; `null` bawaan —
  lapis ini tidak menilai kecocokannya dengan gambar, T3; ia
  diteruskan ke gerbang relevansi G-FOOTAGE footage-finder),
  `ciri_spesifikasi` (transisi masuk, palet target, sat/
  cerah, kelas komposisi — label protokol V4 mengalahkan label `v2`
  bila catatan `--protokol` diberikan — kelas cahaya, tekstur,
  penanda diagram, durasi), `jalur_rekomendasi` (salah satu dari
  **CARI** footage / **ARSIP-STILL** / **BUAT prosedural** /
  **GENERATE AI** / **ANIMATE kode**), `alasan` satu baris yang
  menunjuk angka ciri pemicunya + id aturannya, `toleransi`
  (bawaan di `references/toleransi-sumber-bawaan.json` —
  **baku kerja, diratifikasi Owner 2026-12-02**, keputusan D3;
  tetap dapat direvisi — yang diratifikasi D3 adalah **angka
  toleransi ini**; tabel aturan rute di bawahnya tetap
  **kalibrasi berjalan [T]**, belum diratifikasi), dan `brief_create`
  (terisi hanya pada jalur create). Pada K-penuh, `objek_wajib`
  (label + jumlah + porsi layar kotak dari DINO — porsi bisa > 1
  karena tumpang tindih, caveat tertulis di bidangnya) dan
  `latar` (jenis Places365 + struktur kedalaman **deskriptif** —
  pita std mentah berlabel utang kalibrasi, indikator `datar`
  bukan gerbang) terisi dari `objek-latar.json`; tanpa berkas itu
  keduanya `null` seperti K-minimal. `skala_shot` tetap `null` —
  satu-satunya bidang tertunda, pengisinya antre di paket V5-d.
- **Konsumen:** berkas spesifikasi dilampirkan ke paket
  **footage-finder** sebagai dasar **G-FOOTAGE** (diatur di
  footage-finder §1.4 dan §8: kandidat rute CARI/ARSIP-STILL
  diterima bila ciri terukurnya dalam toleransi, penolakan
  menunjuk ciri yang meleset, rute create diteruskan sebagai
  brief, dan rute **BELUM-PUTUS** wajib diputuskan catatan
  protokol V4 atau manusia sebelum gerbang lolos), dan
  `brief_create`-nya menjadi brief produksi shot di
  **video-creator** bila tidak ada kandidat yang lolos (dikonsumsi
  di Lane A langkah A2; diatur di video-creator §6).
- **Status akurasi & vonis (ringkas) (efisiensi C9/E-1, 2026-12-03):** Lapis K = **saran rute bergerbang manusia**, bukan gerbang produksi; rute **BELUM-PUTUS wajib protokol/manusia** (tidak pernah dibuang diam-diam ke CARI). Bukti produksi **dalam-sampel** (Tambora): cocok 41/56 shot (73%) vs tebakan mayoritas 66%, dan tidak mengubah satu pun keputusan sumber. Uji buta Juliane-Fern (2026-12-03, sebelum kalibrasi): 62,0% dari yang diputuskan (44/71), +14,2 poin atas tebakan mayoritas — **label agen, bukan user** (label uji buta dibuat oleh agen pembaca, bukan Owner; mengukur kesepakatan alat dengan penilaian agen, bukan vonis Owner). Setelah kalibrasi himpunan itu berstatus **HIMPUNAN REGRESI, bukan bahan buta**: 72,1% dari yang diputuskan (49/68), angka regresi dalam-himpunan-kalibrasi, BUKAN akurasi buta. Kelas lemah: **ARSIP-STILL, GENERATE, ANIMATE** (ANIMATE 0/4; pembeda sah kelasnya adalah niat naskah); BUAT presisi tinggi (88%), nol kontaminasi silang BUAT↔CARI. Klaim buta berikutnya butuh bahan baru dengan label manusia dibekukan sebelum alat dijalankan. Narasi uji (K-minimal, K-penuh, produksi Tambora, uji buta, aturan baru + sasaran terbuka): `references/visual-dalam.md` bagian "Riwayat kalibrasi" (efisiensi C9/E-1, 2026-12-03).

### Video panjang (dedup, tiling, dry-run)

Untuk video > ±30 menit atau batch besar, jalankan lapisan video
panjang SEBELUM membaca frame — spesifikasi penuh di
`references/video-panjang.md`:

- Salinan kerja 360p untuk ekstraksi frame (sumber asli utuh).
- **Dedup dhash:** buang frame berjarak Hamming < 6 dari frame
  tersimpan sebelumnya; jumlah yang dibuang dicatat, rentang
  waktunya tetap di `scenes.csv`.
- **Grid tiling:** frame lolos dedup disusun ke grid bertlabel waktu
  untuk pemetaan struktur; shot kunci tetap dibaca frame tunggal.
- **Deep dry-run** sebelum analisis betulan: pipeline penuh tanpa
  pembacaan model → angka frame/grid nyata + estimasi biaya
  terkalibrasi; laporkan ke user bila biayanya material.

### Tahap 2 — Transkrip

1. Caption sumber (VTT dari yt-dlp) → bersihkan jadi segmen
   bertimestamp `[MM:SS] baris`.
2. Tidak ada caption → ASR lokal: **faster-whisper** (word-level
   timestamps) atau **whisper.cpp** (on-device, tanpa API key).
   Labeli sumbernya: manual / auto-caption / ASR + modelnya.
   **Mesin transkrip resmi:** `scripts/transkrip_video.py <media>
   [--out transkrip.txt] [--model base] [--language id]` —
   faster-whisper (SYSTRAN, MIT) menulis `transkrip.txt` berisi
   baris `[MM:SS] teks` per segmen + blok ringkasan berkomentar
   `#` (jumlah kata, WPM kasar) — format yang dikonsumsi
   script-analyzer dan `ukur_audio.py` audio-analyzer. whisper.cpp
   tetap alternatif on-device bila faster-whisper tidak tersedia.
3. Verifikasi: spot-check 3 titik terhadap audio; catat salah dengar;
   catat celah (rentang waktu tanpa baris) dan baris non-ucapan
   (mis. `[musik]`) — baris musik dihitung, bukan dibuang: rasionya
   adalah data lapis audio.
4. Hitung: total kata, kata per menit (WPM), jumlah baris, hitungan
   kata/frasa kunci yang relevan (nama, maksim, sapaan penonton).

### Tahap 3 — Metrik audio

Dari trek audio dengan ffmpeg:

- **Loudness** (ebur128/loudnorm analysis): integrated LUFS + true
  peak — angka, bukan kesan "keras/pelan".
- **Silencedetect**: peta jeda — jeda panjang adalah beat naratif
  (di A1: celah 80 detik hanya musik = beat transformasi).
- Dinamika kasar (astats): bedakan narasi datar vs dinamis bila perlu.

Audio yang tidak bisa diukur (mis. hanya katalog, tanpa file) →
lapis voice/audio berlabel `[BP]` atau dinyatakan gelap, seperti
perlakuan batch 1 A1.

### Tahap 3.5 — Cross-check video native (OPSIONAL — Gemini)

**Langkah wajib sebelum jalur ini dipakai: izin user.** Mengunggah
video/segmen ke Gemini berarti mengirim berkas ke layanan eksternal.
Minta persetujuan user secara eksplisit untuk berkas itu sebelum
unggah pertama; tanpa izin, lewati tahap ini dan catat di Basis
bukti bahwa cross-check tidak dijalankan karena izin.

Bila klaim gerak/transisi penting untuk recreate tetapi frame tidak
memutuskannya (shot hero, montase sub-detik, transisi tak lazim),
periksa silang dengan Gemini yang menonton video/segmen secara
native. Protokol penuh + pagar anti-karang:
`references/cross-check-gemini.md`. Aturan kerasnya: timestamp
Gemini hanya indikatif dan tidak pernah mengalahkan timestamp tool;
temuan cross-check berlabel `[INFERENSI]` kecuali dikuatkan bukti
primer kita; ketidaksepakatan dicatat terbuka di Celah, dan bukti
frame/tool yang menang. Kegagalan jalur Gemini tidak menggagalkan
analisis — catat di Basis bukti dan lanjut.

### Tahap 4 — Analisis berlapis

Tulis per lapis, urutan tetap (a–g). Detail tiap lapis ada di bagian
"Format laporan" di bawah.

### Tahap 5 — Laporan

- **1 file per video**: `analisis-<slug>.md`.
- Struktur mengikuti format A1 (lihat bawah). Akhiri dengan Temuan
  kunci (maks ±6), Celah & yang tidak bisa diputuskan, Daftar sumber.
- Mode batch/akun: 1 file per akun berisi beberapa video boleh, tapi
  lapis yang belum berbasis bedah isi wajib `[BP]` dan caveat-nya
  ditulis di kepala file — jangan biarkan bedah katalog menyamar
  sebagai bedah isi (pelajaran batch 1 A1: transkrip 0/13 = lapis
  naskah/dialog/voice sebagian besar `[BP]`).
- **Profil kreator:** bila ≥ 3 video dari kanal yang sama sudah
  dianalisis, distilasi profil kreatornya (gaya hook, pacing khas,
  gaya visual, CTA langganan) sebagai satu file per kanal, segarkan
  tiap +5 video; analisis berikutnya mencatat yang mengikuti vs
  menyimpang dari profil. Detail: `references/video-panjang.md`.

---

## Format laporan

```markdown
# Analisis — <judul video> (<kanal/sumber>)

- **Video:** <judul> — <kanal> (<jumlah subscribers bila diketahui>)
- **Sumber:** <URL / path file> — durasi <mm:ss> (<detik> dtk)
  [TERBUKTI-METADATA]
- **Tanggal analisis:** <tanggal>
- **Sifat:** MURNI ANALISA (kecuali user minta lain)

## Basis bukti & cara baca
- Transkrip: <sumber: manual/auto/ASR + model> — cakupan <rentang>,
  celah: <rentang tanpa baris>
- Frame: <metode deteksi> — <N frame → M shot>, resolusi sampling <…>
- Cross-check native: <segmen yang diperiksa / tidak dijalankan —
  alasan>; hasil: <N klaim gerak diperiksa, M sepakat, K berbeda —
  dirinci di Celah>
- Label bukti yang dipakai: <daftar>
- Teks layar (OCR): <dijalankan: mesin + jumlah kotak / `[TIDAK TERUKUR — tanpa OCR]`>
- Batasan: <apa yang tidak terjangkau>

## Angka dasar (terukur)
- Kata: <N> — <WPM> WPM [sumber hitung]
- Shot: <M> — durasi shot rata-rata/terpanjang <…>
- Pacing: <N> cut — <CPM> cut/menit; jeda rata-rata <…> dtk /
  median <…> dtk; cut pertama <…>; rentang statis terpanjang
  <…> dtk @ <posisi>; flag: <slow-open/static/very-fast/single-shot/
  tidak ada> [dari pacing.txt, ambang scene <…>]
- Baris caption: <N>; baris musik murni: <N> (<persen>%)
- Kata kunci dominan: <kata> <N>×
- Loudness: <LUFS> / TP <dB> (bila terukur)

## Intisari format & sudut
- Kategori format: <edukasi/tutorial/listicle/cerita/komentar/
  review/how-to/campuran> — flavor eksekusinya: <satu kalimat>
- Kenapa format ini bekerja: <alasan struktural/psikologisnya>
  [INFERENSI dari pola bukti di lapis-lapis bawah]
- Topik: <subjek, bahasa polos> — Angle: <reframe-nya>
- Keyakinan umum yang ditantang: <…> vs realitas tandingannya: <…>
  (atau "angle datar / tanpa reframe" sebagai temuan)

## (1) STORYLINE — alur, struktur babak, titik balik, cliffhanger
## (2) NASKAH — pembuka/hook, penempatan premis, eskalasi, penutup
## (3) DIALOG — register, diksi, pola kalimat, maksim/kutipan menempel
## (4) VOICE / AUDIO — suara, tempo, musik, jeda
## (5) ART / VISUAL — gaya, palet, teks di layar, sintesis style
## (6) BEDAH VISUAL PER ADEGAN — shot list + blok deconstructor
## (7) HOOK, POLA & CTA — kategori hook, madlib, pattern interrupt, mekanik CTA
## (8) PROMPT REKREASI per adegan
## Replication playbook — 3–5 gerakan yang bisa ditiru dari video ini
## Celah & yang tidak bisa diputuskan
## Temuan kunci (ringkasan)
## Daftar sumber
```

### Isi tiap lapis

**(1) Storyline.** Peta babak dengan rentang waktu per babak; titik
balik (bisa lebih dari satu — sebutkan jamnya); cliffhanger: ada/tidak,
buktinya; pola berulang (mis. "setiap solusi melahirkan masalah
berikutnya"); dan sub-bagian eksplisit **"Yang tidak ada di storyline"**
— absensi yang terbukti (0× sapaan penonton, tanpa subplot, dst.) sama
berharganya dengan temuan positif.

**(2) Naskah.** Hook: kutip kalimat pertama persis + timestamp; kapan
premis ditanam dan dalam bentuk apa (pernyataan/pertanyaan tokoh/
kontras visual); eskalasi: gelombang rintangan dan kenaikannya;
penutup: bagaimana ditutup (tuntas/menggantung/etimologi/CTA).
Title card dan teks pembuka dicatat posisinya terhadap hook
(sebelum/sesudah).

**(3) Dialog.** Register (formal/santai/campur kode — buktikan dengan
kutipan), diksi khas (kosakata domain yang berulang, dihitung),
pola kalimat khas pencerita, maksim/kutipan yang menempel —
**maksim wajib diverifikasi dua arah**: dikutip dari transkrip DAN
dihitung kemunculannya (pelajaran Bank Gaib: maksim "0 hit" adalah
temuan, bukan kegagalan).

**(4) Voice / audio.** Dari Tahap 3 + transkrip: tempo (WPM), karakter
suara (dari yang terdengar — jangan mengarang identitas penutur),
musik: porsi baris musik, posisi jeda musik panjang dan beat apa yang
diiringinya, SFX yang teridentifikasi, sinkronisasi audio-visual
(beat drop = cut, dst.).

**(5) Art / visual (sintesis).** Gaya gambar keseluruhan (medium,
render style), palet dominan 3–4 warna, teks di layar (subtitle bakar,
logo, watermark, title card — posisi & konsistensi), konsistensi gaya
antar-shot. Ini lapis sintesis; bedah per-shot-nya ada di lapis (6).
Bila `visual.json` tersedia: palet dan tone dikutip dari seksi `v1`,
dan karakter komposisi/cahaya keseluruhan (distribusi teknik, skor
median, kelas kontras dominan) dikutip dari seksi `v2` — angka
terukur menggantikan kesan bebas untuk butir yang terukur. Bila
protokol baca V4 dijalankan (Tahap 1.5), bacaannya ikut menjadi
bahan sintesis lapis ini: konsistensi sistem kartu/aksen diagram
antar shot, hierarki teks layar, dan pola kelas frame.
Aturan sintesis (perbaikan C3/A5, 2026-12-03): `aset_berulang` ≥3 = temuan — laporkan aset dan waktu kemunculannya sebagai temuan lapis ini (pelanggaran anggaran tampil aset ≤2 shot); 2 kemunculan hanya dicatat sebagai info. Untuk episode map-timeline, tambahkan Mode QC map-timeline (di atas): konsistensi satu gaya gambar panel antar shot, warna event vs label nama polity di peta, dan sinkronisasi panel–timeline–narasi.

**(6) Bedah visual per adegan.** Shot list bernomor mengikuti Tahap 1.
Per shot: rentang waktu + rentang frame + judul singkat, lalu blok
deconstructor yang dipadatkan:

- **Visual** — environment & setting; subjek & performa (penampilan,
  posisi frame, gerak); palet shot ini
- **Kamera** — shot type, angle, movement + speed, lens character, DOF
- **Lighting & grade** — sumber, arah, kualitas; temperatur, saturasi,
  gaya grade, kontras. Bila `visual.json` seksi `v2` tersedia, angka
  komposisi shot ini (`skor_komposisi`, `teknik_terdekat`, thirds/
  simetri/garis dominan) dan cahaya terukurnya (`rasio_kontras`,
  `kelembutan`, `suhu_warna`, `wilayah_ukur`) dikutip dari sana
  sebagai jangkar terukur blok ini — kesan mata hanya untuk yang
  tidak terukur, dan perbedaan ukur-vs-mata dicatat, bukan dipilih
  diam-diam
- **Transisi** — cara masuk/keluar shot, catatan pacing
- **Teks di layar** — subtitle/teks yang terbaca di frame shot ini

Bila catatan protokol V4 (`references/protokol-visual-dalam.md`)
ada untuk shot ini, cantumkan vonis protokolnya di blok shot:
kelas frame, serta konfirmasi/koreksi label teknik `v2` beserta
alasannya — koreksi dicatat di samping angka ukurnya, tidak
menimpanya; shot diagram/kartu memuat blok karakter diagramnya.

Untuk video panjang, shot minor boleh diringkas 2–3 baris; shot kunci
(hook, titik balik, klimaks, penutup) wajib blok penuh. Jangan
mengarang detail yang tidak terbaca di frame — `[TIDAK TERBACA]`.

**(7) Hook, pola & CTA.** Taksonomi dan template lengkap:
`references/pola-hook-cta.md`. Ringkasnya:
- **Tiga lapis hook, selalu dipisah:** lisan (kata persis 0–5 detik,
  wajib transkrip — tanpa transkrip tulis "tidak tersedia"), visual
  (frame pertama/0–3 detik), teks (caption bakar pertama). Lalu nilai
  **keselarasannya**: saling menguatkan, melengkapi, atau
  bertabrakan `[INFERENSI + bukti pendukung]`.
- **Kategori hook** dari taksonomi tetap: Authority / Question /
  Pattern Interrupt / Shock / Promise / Story Open / Curiosity Gap
  (boleh utama + pendamping).
- **Template madlib:** abstraksikan hook jadi rangka kalimat
  berlubang yang bisa dipakai ulang untuk topik lain di niche yang
  sama — kalau hanya cocok untuk video itu sendiri, itu kutipan,
  bukan template.
- **Pattern interrupt:** inventaris patahan visual/audio/struktural
  yang disengaja, bertimestamp; frekuensinya per menit dipasangkan
  dengan pacing terukur dari Tahap 1.
- **CTA:** isi ajakan persis, penempatan (timestamp + awal/tengah/
  akhir — periksa juga rentang tengah, bukan hanya penutup),
  mekanik engagement (comment bait / link in bio / DM trigger /
  follow hook / share bait / lead magnet / reciprocal offer),
  lead magnet bila ada, dan kekuatan ajakannya (pasif/tegas/keras).
- Untuk video naratif tanpa CTA (mis. dongeng tuntas), tulis
  ketiadaannya sebagai temuan `[TERBUKTI-TRANSKRIP]`, bukan sebagai
  kekurangan. Berlaku sama untuk hook: kategori yang tidak ada
  buktinya tidak dipaksakan.

**(8) Prompt rekreasi per adegan.** Satu prompt padat siap-tempel per
adegan kunci (atau per adegan, bila video pendek), format donor
deconstructor:

```
[Shot type + camera angle], [subject + pose/action], [environment],
[lighting], [camera movement + speed], [color grade + mood],
[lens/DOF]. [Duration]s.
```

**Bila Lapis K dijalankan (efisiensi C9/E-8, 2026-12-03):** prompt rekreasi hanya untuk shot yang dirutekan GENERATE AI / ANIMATE kode, atau atas permintaan platform eksplisit user; untuk rute BUAT / CARI / ARSIP-STILL, `brief_create` / spesifikasi K adalah brief hilirnya (jangan duplikasi). Tanpa Lapis K, lapis (8) tetap seperti di atas.

Sesuaikan dengan platform target bila disebut user (Seedance: sintaks
kamera native, < 250 kata, gerakan dulu; Kling: paragraf padat +
"cinematic"/"8K" + aspect ratio; Veo: bahasa natural, busur temporal).

**Replication playbook (penutup laporan).** 3–5 gerakan paling bisa
ditindaklanjuti dari video INI untuk konten kita — spesifik dan
konkret, bukan nasihat generik ("pakai hook authority dengan grid
6 contoh sukses sebagai visual — klaim jadi kredibel sebelum satu
kata terucap", bukan "buatlah hook yang menarik"). Setiap butir
menunjuk bukti lapisnya (madlib dari lapis (7), target pacing dari
Angka dasar, beat struktural dari lapis (1)/(2)). Playbook adalah
jembatan ke produksi: konsumennya skill penulisan naskah dan
pipeline recreate, jadi tulis sebagai instruksi yang bisa
dieksekusi, bukan kesan.

---

## Workflow ringkas

1. Ingest + ffprobe (Tahap 0) — berhenti dan laporkan bila video tidak
   bisa didapat; jangan analisis dari thumbnail/judul saja sambil
   mengaku bedah isi.
2. Deteksi adegan + frame (Tahap 1) dan transkrip (Tahap 2) — dua
   jalur ini sejajar; sejajarkan lewat timestamp.
3. Metrik audio (Tahap 3); cross-check gerak Gemini (Tahap 3.5)
   hanya bila ada klaim gerak yang tidak diputuskan frame.
4. Baca frame + transkrip bersamaan per shot; tulis lapis (1)–(8).
5. Tutup dengan temuan kunci, celah, daftar sumber. Verifikasi file
   tertulis di disk (ukuran/jumlah kata) sebelum mengklaim selesai.

## Serapan alat open-source (alat, bukan donor metode)

Dipakai sebagai dependensi yang dijalankan — kodenya tidak disalin ke
skill ini. Registry lisensi model: `references/lisensi-model.md`
(efisiensi C9/E-2, 2026-12-03).

| Alat | Lisensi | Dipakai untuk |
|---|---|---|
| PySceneDetect | BSD-3-Clause | detektor adegan opsional `ukur_video.py --detector scenedetect`; mode ffmpeg tetap baku |
| faster-whisper | MIT | mesin transkrip Tahap 2 (`transkrip_video.py`) |
| yt-dlp | Unlicense | unduh intake Tahap 0 (URL) — hanya dengan izin user, bukan langkah default |
| signalstats (ffmpeg) | LGPL/GPL mengikuti build ffmpeg | luminans/saturasi per frame, V1; filter dipanggil, tak ada kode disalin |
| OpenCV (cv2) klasik | (pustaka terpasang) | komposisi + cahaya V2; YuNet (`--model-yunet`) BELUM diserap — jalur wajah belum aktif/teruji |
| Places365 ResNet50 | kode MIT, bobot CC BY | jenis latar V3 (`~/venv-visual`); bobot diunduh sekali ke folder model di luar skill |
| Depth Anything V2 Small | Apache-2.0 (Base/Large/Giant CC-BY-NC-4.0 — jangan ganti varian tanpa cek ulang) | statistik kedalaman V3 |
| Grounding DINO tiny | Apache-2.0 (kode + bobot) | inventaris objek V3, 1 frame/shot; SAM 2 BELUM diserap (ditunda) |

## Hubungan dengan skill lain

(Donor metode tidak didaftar di sini — lihat tabel donor di pembuka dan `references/lisensi-model.md`; efisiensi C9/E-2, 2026-12-03.)

- **script-analyzer** — padanan teks dari keluarga analyzer yang
  sama: membedah naskah/transkrip video (bukan videonya). Transkrip
  bertimestamp hasil Tahap 2 skill ini adalah masukan sahnya, dan
  klasifikasi sumbunya memakai alat ukur script-forge.
- **audio-analyzer** — pendalaman lapis suara dari keluarga yang
  sama: membedah VO, BGM, dan SFX video dengan angka ukur audio
  (loudness, peta hening, tempo bicara) dan resep rekreasi per lapis.
  Lapis voice/audio skill ini adalah ringkasan; angka putusannya ada
  di audio-analyzer.
- **video-qa** — QC video produksi SENDIRI; jangan tertukar: analyzer
  membedah video acuan/orang, QA menilai klip kita sebelum rilis.
- **transcribe-recordings** — mesin transkrip chunked untuk rekaman
  panjang; pakai bila Tahap 2 butuh resume per potongan.
- **story-and-shots / script-forge** — konsumen
  hasil analisis: temuan storyline/naskah/dialog dari sini adalah
  bahan baku golden rules dan penulisan naskah baru.
- **review_kontinuitas** — pelengkap saat frame hasil generate perlu
  dicek terhadap acuan yang sudah dibedah di sini.
- **footage-finder** — konsumen spesifikasi Lapis K: berkas
  `spesifikasi-sumber.json` dari `keputusan_sumber.py` dilampirkan
  ke paketnya sebagai dasar vonis **G-FOOTAGE** — kandidat footage
  diterima bila ciri terukurnya berada dalam `toleransi`
  spesifikasi, ditolak dengan ciri yang meleset sebagai alasannya.
  Perlakuan lengkapnya (rute create diteruskan sebagai brief,
  rute BELUM-PUTUS diputuskan protokol/manusia) diatur di
  footage-finder §1.4 dan §8.
- **video-creator** — konsumen `brief_create` Lapis K: bila tidak
  ada kandidat yang lolos G-FOOTAGE, spesifikasi create per shot
  (jalur BUAT prosedural / GENERATE AI / ANIMATE kode + palet
  target, kelas komposisi, kelas cahaya) menjadi brief produksi
  shot itu di jalur produksinya — dikonsumsi di Lane A langkah
  A2, diatur di video-creator §6.
- Kandidat open-source yang masih antre untuk sintesis berikutnya
  (cross-check Gemini-native, dedup/tiling lanjutan): lihat
  `references/kandidat-sintesis.md`.
