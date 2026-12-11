# Breakdown & Pacing — spesifikasi pengukuran

Disintesis ke `video-analyzer` v2 (2026-12-02) dari pendekatan skill
`video-breakdown` (naticorrea-03/claude-code-skills, MIT) — metodenya
ditulis ulang di sini dengan kata-kata sendiri; tidak ada kode yang
disalin. File ini adalah rujukan Tahap 0–1 SKILL.md.

## Prinsip

Model tidak menebak waktu. Setiap frame yang dibaca model harus bisa
dijawab "ini detik ke berapa" dari file peta waktu, dan ritme potongan
video harus berupa angka hasil hitungan — bukan kesan "videonya cepat".

Dua file ukur yang WAJIB dihasilkan pipeline:

1. **`times.txt`** — peta frame → waktu. Satu baris per frame:
   nomor/nama frame + `pts_time`-nya dari ffmpeg. Inilah yang membuat
   klaim visual bisa dikutip presisi: "frame 041 @ 03:12".
2. **`pacing.txt`** — ringkasan ritme cut (lihat metrik di bawah).

Keduanya heuristik dari deteksi adegan ffmpeg/PySceneDetect:
pacing mengukur *potongan*, bukan gerak di dalam shot. Jangan pernah
menyajikan angka pacing sebagai bacaan gerak.

## Cara memperoleh (konsep, bukan skrip)

- Deteksi adegan: ffmpeg `select='gt(scene,0.3)'` (ambang 0.3–0.4;
  naikkan untuk video dengan grade warna ekstrem, turunkan untuk
  video statis) dengan `metadata=print` untuk memanen `pts_time`
  setiap frame yang lolos seleksi. Alternatif preferensi pertama
  tetap PySceneDetect (content-aware) bila tersedia.
- `pts_time` tiap frame terpilih = daftar waktu cut + waktu frame.
- Dari daftar waktu cut + durasi total (ffprobe), hitung metrik di
  bawah dengan skrip kecil (Python stdlib cukup).

## Metrik pacing (definisi baku)

Batas segmen = [0, ...waktu cut..., durasi]. Jeda = selisih dua batas
berurutan (= durasi shot hasil deteksi).

| Metrik | Definisi |
|---|---|
| Jumlah cut | Banyaknya waktu cut yang terdeteksi |
| Cut pertama | Waktu cut pertama (detik); "tidak ada" bila kosong |
| Jeda rata-rata | Rata-rata semua jeda (detik) |
| Jeda median | Nilai tengah jeda — lebih tahan outlier daripada rata-rata |
| Rentang statis terpanjang | Jeda terbesar + posisi awal–akhirnya |
| CPM | Cuts per minute = jumlah cut / durasi (menit) |
| Distribusi jeda | Jeda terpendek & terpanjang; bila perlu per babak |
| `shots_lt_1s` | Jumlah shot < 1 dtk (perbaikan C8, 2026-12-03) |
| `shots_ge_10s` / `shots_ge_20s` | Jumlah shot ≥ 10 dtk / ≥ 20 dtk (perbaikan C8, 2026-12-03) |
| p10 / p50 / p90 | Persentil panjang shot (interpolasi linear) (perbaikan C8, 2026-12-03) |
| `cv_shot_length` | Simpangan baku (populasi) / rata-rata panjang shot (perbaikan C8, 2026-12-03) |
| `bimodality` (p90/p10) | Rasio p90 terhadap p10; besar = campuran shot sangat pendek dan sangat panjang (perbaikan C8, 2026-12-03) |

Aturan batas (v1) (perbaikan C8, 2026-12-03): bila `visual.json` punya seksi `v1`, hitung
ulang pacing dari **gabungan** batas `scenes.csv` + batas sapuan
(sapuan) ke `pacing-v1.txt`. `pacing.txt` dari detektor saja diberi
flag `artefak-dissolve?` bila sapuan menemukan >2× batas detektor
(still + dissolve lolos ambang — mis. Tambora: 4 vs 55). Status:
`ukur_video.py` kini menulis baris distribusi di atas ke `pacing.txt`;
penulisan `pacing-v1.txt` + flag `artefak-dissolve?` **belum
diimplementasi** (butuh pembacaan `visual.json`, di luar `ukur_video.py`).

### Flag otomatis (ambang baku)

| Flag | Syarat | Makna |
|---|---|---|
| `slow-open` | Durasi ≥ 5 dtk dan (tanpa cut atau cut pertama > 3 dtk) | 3 detik pertama tanpa perubahan visual — hook visual lemah/berisiko |
| `static/slow` | Jeda rata-rata > 4 dtk | Ritme lambat; video bertumpu pada isi, bukan potongan |
| `very-fast` | Jeda rata-rata < 0,7 dtk | Potongan sangat cepat; risiko terasa frantic |
| `single-shot` | 0 cut terdeteksi | Satu shot kontinu (atau deteksi gagal — cek silang sampling interval) |
| — | Tidak ada flag yang kena | "pacing normal" menurut heuristik ini |

Flag adalah sinyal untuk dibaca manusia, bukan vonis. Flag yang
bertentangan dengan isi (mis. `static/slow` pada video meditasi)
dicatat sebagai kesesuaian genre, bukan cacat.

## Pemakaian di laporan

- **Angka dasar:** jumlah cut, CPM, jeda rata-rata/median, cut
  pertama, rentang statis terpanjang, flag yang aktif.
- **Lapis (6) bedah visual:** kolom transisi/pacing per shot merujuk
  angka ini; klaim "ritme mempercepat di babak 3" wajib menunjuk
  perubahan jeda antar-babak, bukan kesan.
- **Recreate:** pacing referensi adalah target terukur untuk hasil
  recreate — CPM dan jeda rata-rata acuan ditulis ke playbook
  (lihat Format laporan) supaya perbandingan acuan vs recreate bisa
  diangka, bukan dirasa. Ini pasangan ukur dari aturan rumah:
  keluhan "kurang alus/kurang cepat" selalu soal angka gerak/ritme
  yang bisa ditunjuk.

## Batasan

- Deteksi adegan melewatkan dissolve/fade lambat dan bisa memicu
  palsu pada kilatan cahaya/strobe — spot-check 3 titik seperti
  transkrip.
- Video talking-head statis: daftar cut hampir kosong adalah HASIL
  yang sah (fallback sampling interval yang berjalan), bukan error.
- Ambang scene memengaruhi semua angka; catat ambang yang dipakai
  di `meta.txt` dan di Basis bukti laporan.
