# Standar Lintas Skill — angka, gerbang, dan istilah yang dipakai bersama

> **Status: berkas KANONIK.** Angka dan pemetaan di sini adalah satu-satunya rujukan bersama untuk skill script-forge, clipper-ultimate, stickman-by-richy, dan trio analyzer. Bila kelak pipeline dibuat sebagai skill sendiri, berkas ini diangkat utuh ke sana dan semua skill menunjuk ke sana. Pemilik berkas saat ini: script-forge. Mengubah angka di sini = mengubah standar semua skill — hanya atas keputusan user, dan kunci bernomor di tiap skill (mis. L3 stickman) tetap tidak berubah oleh berkas ini; berkas ini MEMETAKAN kunci-kunci itu, bukan menimpanya.

## 1. Peta loudness — empat angka, empat konteks

| Target | Milik | Berlaku kapan |
|---|---|---|
| **−18 LUFS / TP ≤ −3 dBTP**, toleransi QC ±0,7 | stickman-by-richy (kunci L3) | Final video produksi stickman/dokumenter stickman |
| **−18 LUFS / TP −3,5**, toleransi QC ±1,0 | clipper-ultimate (lock K1–K8) | Final klip jalur VOD K1–K8 |
| **−16 LUFS / TP −1,5** | clipper-ultimate K9 — **keputusan per proyek** | Hanya proyek K9 yang mencatatnya di `production.json`-nya; bukan standar umum |
| **−14 LUFS** | Normalisasi platform (YouTube) — **bukan target produksi** | Pembanding bernama di laporan analyzer ("jarak dari normalisasi platform") |

Aturan pakai: vonis loudness selalu menyebut konteksnya (standar pembanding + target produksi berkas itu). Berkas yang ditargetkan −18 dinilai terhadap −18 lebih dulu; jaraknya dari −14 adalah fakta normalisasi platform, bukan vonis FAR. `qc_all.py` ada dua dan toleransinya beda (stickman ±0,7 / TP −3 · clipper ±1,0) — sebut skill-nya bila merujuk hasil QC.

## 2. "42 karakter" — dua arti, dua konteks

| Arti | Dipakai oleh | Kapan berlaku |
|---|---|---|
| **Per kartu, satu baris** (penanda penutur termasuk hitungan) | stickman-by-richy + script-forge (`references/dialog-subtitle-kartu.md`) | Kartu subtitle burn-in pada video produksi (dokumenter/stickman/faceless) |
| **Per baris, maks 2 baris per kartu** | clipper-ultimate (`caption_layout.py`, layer L `sub_voice_check.py`) | Kartu hasil pemotongan VOD jalur K1–K8 |

Keduanya sah di konteksnya masing-masing. Jangan mencampur keduanya dalam satu produksi, dan jangan menilai kartu satu jalur dengan aturan jalur lain.

## 3. Peta gerbang — satu gerbang "naskah terkunci"

Gerbang persetujuan naskah hanya ada **satu**, dengan tiga nama:

| Nama | Skill | Peran |
|---|---|---|
| **§7.4 gerbang persetujuan user** | script-forge | **Pemilik** — di sinilah user menyetujui dan status menjadi TERKUNCI |
| **G2** | stickman-by-richy | Pemeriksa — produksi mulai hanya bila status TERKUNCI |
| **G-SCRIPT-IN / gerbang masuk K9** | clipper-ultimate | Pemeriksa — konverter `naskah_to_clipper.py` menolak naskah BELUM TERKUNCI |

Skill pemeriksa tidak pernah memberi persetujuan sendiri dan tidak membuka kunci; perubahan naskah sesudah terkunci hanya lewat pengulangan §7 script-forge.

## 4. Glosarium tabrakan istilah

- **"mode"** — dua arti: di stickman-by-richy = mode genre/POV (orang pertama, orang ketiga, dsb.); di script-forge = **MODE TUTUR** (DOKUMENTER vs DRAMATIS, hanya untuk FAKTA). Di dokumen lintas skill, tulis lengkap: "MODE TUTUR" atau "mode genre/POV" — jangan "mode" telanjang.
- **register** — himpunan nilai sama di script-forge dan stickman (ID: formal · semi-santai · santai; EN: formal · conversational · casual), **kecuali `begundalan`**: di script-forge ia turun ke lampiran etika dan **dilarang untuk tragedi nyata**; di stickman ia tersedia sebagai register produksi. Untuk naskah FAKTA tentang tragedi nyata, aturan script-forge yang menang.
- **jeda** — bentuk kanonik: tag `jeda=<dtk>` di blok tag kolom Catatan sutradara (script-forge §6.6, §10); konverter clipper membacanya ke `jeda_sesudah_dtk`. `[HENING …]` di dalam teks baris adalah **warisan** format stickman/v1 — konverter masih membacanya demi naskah lama, tetapi naskah baru tidak menulisnya.
- **tiga "buku catatan" yang berbeda fungsi** — jangan tertukar: **lembar fakta** (script-forge; sumber kebenaran isi naskah) · **`aset_ledger.json`** (clipper; lisensi per berkas aset) · **registry identitas / sheet karakter terkunci** (stickman; acuan konsistensi karakter). Ketiganya berkas berbeda untuk tiga pertanyaan berbeda: "apa yang benar", "bolehkah berkas ini dipakai", "apakah tokoh ini masih orang yang sama".
