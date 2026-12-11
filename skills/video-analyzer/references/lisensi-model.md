# Registry Lisensi — Model, Alat, dan Donor Metode Lapis Visual Dalam

Registry ini menggantikan rujukan lama ke `references/kandidat-sintesis.md`
§7b (seksi itu tidak ada; tabel kandidat hidup di dokumen riset di luar
skill). Setiap status di bawah diverifikasi dari **sumber primer** —
halaman repo resmi / model card resmi / berkas LICENSE di repo resmi —
pada **2026-12-03**. Status yang tidak bisa dibaca dari sumber primer
ditulis **belum terverifikasi** apa adanya; jangan menaikkan status
tanpa membuka sumber primernya lagi (lisensi bisa berubah antar-versi,
dan lisensi kode ≠ lisensi bobot).

## Model & alat yang dijalankan (Lapis V3)

| Item | Peran di skill | Lisensi (sumber primer) | Status |
|---|---|---|---|
| **Grounding DINO** — IDEA-Research (dipakai: varian `grounding-dino-tiny` lewat transformers) | Inventaris objek open-vocabulary, `scripts/ukur_objek_latar.py` | **Apache-2.0** — kode dan bobot. Repo resmi menyatakan Apache-2.0; model card varian tiny yang dipakai menyatakan `license: apache-2.0` | Terverifikasi |
| **Places365** — CSAILVision (dipakai: ResNet50, bobot PyTorch resmi) | Klasifikasi jenis latar/adegan, `scripts/ukur_objek_latar.py` | **Kode: MIT** (berkas LICENSE di repo resmi). **Bobot pretrained: CC BY** (Attribution) — README resmi, bagian "Acknowledgements and License": *"The pretrained places-CNN models can be used under the Creative Common License (Attribution CC BY)"*; hak cipta gambar data tetap milik pemilik gambar | Terverifikasi (kode ≠ bobot) |
| **Depth Anything V2 Small** — DepthAnything (dipakai: varian Small lewat transformers) | Statistik kedalaman latar, `scripts/ukur_objek_latar.py` | **Apache-2.0** — kode dan model Small. README repo resmi: *"Depth-Anything-V2-Small model is under the Apache-2.0 license. Depth-Anything-V2-Base/Large/Giant models are under the CC-BY-NC-4.0 license."* **Peringatan:** menaikkan varian ke Base/Large/Giant mengubah lisensi bobot menjadi CC-BY-NC-4.0 (non-komersial) — jangan diganti tanpa cek ulang registry ini | Terverifikasi |
| **RapidOCR** (`rapidocr_onnxruntime`) — mesin OCR baku untuk `scripts/ukur_teks_layar.py` | OCR teks layar, seluruh video 2 fps (perbaikan C1/A2, 2026-12-03) | **Apache-2.0** (kode); model bawaan dari PaddleOCR — Apache-2.0. Belum dibaca ulang dari sumber primer | Terpasang & teruji (rapidocr-onnxruntime 1.4.4 di `~/venv-analyzer`, 2026-12-03) — mesin baku, keputusan D1 Owner 2026-12-03 |
| **Tesseract / pytesseract** — mesin OCR cadangan untuk `scripts/ukur_teks_layar.py` | OCR teks layar (butuh biner `tesseract`) (perbaikan C1/A2, 2026-12-03) | **Apache-2.0** (Tesseract dan pembungkus pytesseract). Belum dibaca ulang dari sumber primer | Cadangan — belum terpasang; dipakai hanya bila RapidOCR absen (keputusan D1 Owner 2026-12-03) |

Sumber primer yang dibaca:

- Grounding DINO: https://github.com/IDEA-Research/GroundingDINO ·
  https://huggingface.co/IDEA-Research/grounding-dino-tiny/blob/main/README.md
- Places365: https://github.com/CSAILVision ·
  https://raw.githubusercontent.com/CSAILVision/places365/master/README.md
- Depth Anything V2: https://github.com/DepthAnything/Depth-Anything-V2

## Donor metode (disadur — metode ditulis ulang, bukan kode disalin)

| Donor | Dipakai untuk | Lisensi (sumber primer) | Status |
|---|---|---|---|
| **watchutube** — mercyofel247-prog/ab (skill di `.claude/skills/watchutube/`) | Donor metode utama lapis ukur V1: klasifikasi transisi dari frame-diff, palet k-means, gerakan kamera optical flow, OCR prominence | **TANPA LISENSI** — halaman repo resmi (dibaca 2026-12-03): tidak ada berkas LICENSE di akar repo dan tidak ada bidang lisensi pada detail repo. Tanpa lisensi = semua hak dilindungi secara bawaan; saduran metode berjalan atas keputusan Owner yang tercatat, bukan atas izin lisensi | Terverifikasi (tanpa lisensi) |
| **cvflix CompositionAnalyzer** — cesarsm24/cvflix_backend | Donor metode komposisi V2: rule of thirds (Shi-Tomasi), simetri flip, leading lines (Canny+Hough), visual balance → skor 0–100 | **MIT** — halaman repo resmi (dibaca 2026-12-03) menyatakan "License: MIT License (MIT)" dan berkas `LICENSE` ada di akar repo | Terverifikasi |
| **frame-analysis-patterns** — ameenaliu/harness-platform (skill di `plugins/platform-product-video-harness/skills/frame-analysis-patterns/`) | Donor protokol baca V4: checklist per frame + aturan sintesis adegan (pergeseran warna dominan >40% = adegan baru) | **Belum terverifikasi** — berkas `LICENSE` ada di akar repo resmi, tetapi GitHub mengklasifikasikannya "Other (NOASSERTION)" dan teks lisensinya tidak terbaca dari sumber primer pada verifikasi 2026-12-03. Jangan dianggap MIT/Apache sampai teksnya dibaca | **Belum terverifikasi** |

Sumber primer yang dibaca:

- watchutube: https://github.com/mercyofel247-prog/ab
- cvflix: https://github.com/cesarsm24/cvflix_backend
- frame-analysis-patterns: https://github.com/ameenaliu/harness-platform ·
  https://github.com/ameenaliu/harness-platform/blob/HEAD/plugins/platform-product-video-harness/skills/frame-analysis-patterns/SKILL.md

## Aturan memelihara registry ini

1. Item baru (model/alat/donor) masuk registry **sebelum** diserap,
   dengan status dari sumber primer yang dibaca pada hari itu.
2. Perubahan varian model (mis. DINO tiny → base, Depth Small → Large)
   adalah perubahan lisensi potensial — cek ulang sebelum menjalankan.
3. Status "belum terverifikasi" bukan larangan dan bukan izin; ia
   penanda bahwa keputusan pemakaian ada di tangan Owner dengan mata
   terbuka, dan saduran tetap metode-ditulis-ulang, nol salinan kode.
