# Pola Hook & CTA — taksonomi dan template

Disintesis ke `video-analyzer` v2 (2026-12-02) dari pendekatan skill
`video-analyze` (Mharis-code/videoanalyzer, MIT) — kerangkanya ditulis
ulang dan disesuaikan dengan sistem label bukti skill ini; tidak ada
teks atau kode yang disalin. File ini adalah rujukan lapis (7)
SKILL.md.

## Prinsip

Hook dan CTA dianalisis sebagai POLA: diberi kategori dari taksonomi
tetap, dibuktikan dengan kutipan/timestamp, lalu diabstraksikan jadi
template yang bisa dipakai ulang. Kategori tanpa bukti bukan
analisis. Untuk video tanpa pola (naratif tuntas tanpa CTA, dsb.),
ketiadaannya adalah temuan — tulis dengan label buktinya.

## Tiga lapis hook (selalu pisahkan)

| Lapis | Yang dicatat | Bukti |
|---|---|---|
| Hook lisan | Kata-kata persis 0–5 detik pertama | `[TERBUKTI-TRANSKRIP]` — wajib transkrip; tanpa transkrip tulis "tidak tersedia", jangan parafrase dari ingatan |
| Hook visual | Yang tampil di frame pertama / 0–3 detik | `[TERBUKTI-FRAME]` — rujuk frame @ timestamp |
| Hook teks | Caption bakar / teks layar pertama | `[TERBUKTI-TEKS-LAYAR]` |

**Keselarasan hook (hook alignment):** nilai apakah ketiga lapis
saling menguatkan (pesan sama, saling membuktikan), melengkapi
(teks menambah yang tak diucapkan), atau bertabrakan (visual tidak
menepati janji lisan). Keselarasan adalah klaim `[INFERENSI]` —
nyatakan bukti pendukungnya dari tiga lapis di atas.

## Kategori hook (taksonomi tetap)

| Kategori | Ciri |
|---|---|
| Authority | Klaim kredensial/hasil dulu ("Saya sudah X, dan...") |
| Question | Pertanyaan langsung yang jawabannya ditahan |
| Pattern Interrupt | Pembuka yang mematahkan ekspektasi format/konten |
| Shock | Fakta/pernyataan mengejutkan, angka ekstrem, pengakuan |
| Promise | Janji hasil/manfaat eksplisit bila menonton sampai titik tertentu |
| Story Open | Langsung masuk adegan cerita tanpa konteks (in medias res) |
| Curiosity Gap | Menyebut ada sesuatu tanpa menunjukkannya; celahnya disadari penonton |

Satu hook boleh dua kategori (utama + pendamping) — sebutkan
keduanya dan mana yang dominan.

## Template madlib (hasil abstraksi hook)

Setelah kategori ditetapkan, tulis ulang hook sebagai template
berlubang yang mempertahankan RANGKA kalimatnya, bukan isinya:

> "[Kategori otoritas] seperti [contoh spesifik] mengalahkan
> segalanya. Ini [kata sifat] [kerangka/sistem] untuk
> [hasil yang dijanjikan]."

Aturan madlib:
- Lubang diisi label jenis isinya (angka, nama domain, hasil),
  bukan contoh dari video acuan.
- Rangka harus tetap masuk akal untuk topik lain di niche yang sama;
  kalau hanya cocok untuk video itu sendiri, itu kutipan, bukan
  template — tulis ulang.
- Madlib adalah bahan recreate: simpan di lapis (7), pakai di
  playbook pelaporan.

## Pattern interrupt (inventaris)

Catat setiap patahan yang disengaja untuk menarik kembali perhatian,
dengan timestamp:

- **Visual:** ganti angle/shot ekstrem, zoom mendadak, teks layar
  besar, b-roll tak terduga, perubahan grade.
- **Audio:** jeda hening mendadak, efek suara, perubahan musik/tempo.
- **Struktural:** pertanyaan ke penonton di tengah, pengakuan,
  "tapi tunggu—", pengulangan hook di tengah video.

Frekuensi pattern interrupt per menit adalah data ritme retensi —
pasangkan dengan pacing terukur (lihat `breakdown-pacing.md`):
interrupt yang efektif biasanya menunggangi atau mematahkan ritme
cut yang sedang berjalan.

## Pola CTA

| Aspek | Yang dicatat |
|---|---|
| Isi ajakan | Persis yang diminta (komentar kata X, follow, klik tautan, DM, share, simpan) |
| Penempatan | Timestamp + posisi (awal / tengah / akhir) + alasan strategis yang terbaca dari struktur |
| Mekanik engagement | comment bait · link in bio · DM trigger · follow hook · share bait · lead magnet · reciprocal offer |
| Lead magnet | Ada/tidak; bila ada: apa yang ditukar dengan aksi penonton |
| Kekuatan | Pasif (disebut sepintas) · tegas (ajakan eksplisit) · keras (eksplisit + urgensi/timbal balik) |

CTA tengah video adalah temuan struktural penting (banyak kreator
menaruhnya sebelum penonton memutuskan pergi) — selalu periksa
rentang tengah, jangan hanya 30 detik terakhir.

## Sudut (angle) — pasangan pola isi

Di Intisari laporan, catat juga reframing topiknya:

- **Topik:** subjek dalam bahasa polos.
- **Angle:** cara kreator membuat topik familiar terasa baru.
- **Keyakinan umum yang ditantang:** "Kebanyakan orang mengira..."
- **Realitas tandingannya:** "Yang sebenarnya terjadi..."

Angle yang tidak bisa dirumuskan dari bukti = tulis "angle datar /
tanpa reframe" sebagai temuan, jangan dipaksakan ada.
