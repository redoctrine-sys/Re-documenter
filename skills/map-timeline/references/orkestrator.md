# Komposisi Orkestrator

Referensi untuk peran tiap skill dalam pipeline `map-timeline`. Skill ini **mengorkestrasi** — ia tidak menulis naskah sendiri, tidak merekam suara sendiri, tidak merender peta sendiri. Tiap tahap dikerjakan skill pemiliknya; skill ini memegang keputusan terkunci, urutan fase, dan gerbangnya.

## 1. Peta fase → skill pemilik

| Fase (SKILL.md §3) | Skill pemilik | Keluaran fase | Gerbang |
|---|---|---|---|
| 0 Inventaris event per negara | `script-forge` §2 (prosedur riset) | Inventaris per negara + skor kedalaman × pentingnya | Masuk lembar fakta |
| 1 Verifikasi tanggal + lembar fakta | `script-forge` §2 | `lembar-fakta-<slug>.md` (V1–V7) | **G1** |
| 2 Naskah | `script-forge` (JENIS FAKTA, MODE DOKUMENTER) | `naskah-<slug>.md` TERKUNCI | **G2** (Skipper) |
| 3 Shot list + map beat + template | `story-and-shots` (mode dokumenter) | `shot_plan.json` | **G3** (lint lolos) |
| — Gate mesin | (tes produksi) | Segmen Bizantium 90 detik + jam terukur | **G-ENGINE** |
| 4 VO | `produksi-vo` | VO per unit + `vo-manifest.json` | **G-VO** |
| 5 Mesin peta + data | (skrip offline; pendekatan preview) | Snapshot GeoJSON + tambalan M1–M5 + renderer frame | — |
| 6 Frame peta + still event | `footage-finder` (cari) + `nano-banana-artwork` (fallback generate) | Frame per shot + still event lolos gerbang gambar | Gerbang per gambar |
| 7 BGM/SFX | `pencipta-bgm-sfx` | Bed + SFX (termasuk SFX pop-up event) + dokumen keputusan | **G-SOUND** (bagian dari G4) |
| 8 Perakitan + subtitle | `assembly-and-delivery` / `render-video` (+ aturan `video-creator` Lane A) | mp4 final + SRT/VTT + kartu kredit | — |
| 9 QC v1 | `video-analyzer` + `video-qa` + `review_kontinuitas` | Laporan QC + catatan revisi lengkap | **G4** |
| 10 Review Skipper | (user) | Persetujuan / revisi tertarget | **G5** |

## 2. Peran tiap skill (eksplisit)

### script-forge — naskah + lembar fakta

Menulis naskah narasi (JENIS: FAKTA; MODE TUTUR: DOKUMENTER; register + bahasa diputuskan di depan, dicatat di header). Membangun lembar fakta (≥2 sumber independen per fakta) dan menjalankan gerbangnya (lint, ukur, audit fakta, persetujuan user). Yang disuplai skill ini ke script-forge: lembar fakta + taksonomi event + aturan seleksi + benang + hasil uji sementara-itu + anggaran kata dari durasi based on event. Script-forge **tidak** memutuskan judul, sumbu, atau benang — itu keputusan terkunci skill ini (§0). Aturan pola Peraliya (13 aturan H/F/A/S) berlaku penuh di sini. Naskah yang belum TERKUNCI tidak boleh dipakai render.

### story-and-shots — shot list per jendela (fase 3, eksplisit)

**Ini fase yang berdiri sendiri di antara naskah dan VO/frame — bukan sub-langkah naskah dan bukan sub-langkah perakitan.** `story-and-shots` mode dokumenter mengembangkan naskah terkunci menjadi daftar shot per jendela:

- **Tiap jendela dipecah menjadi beat, tiap beat menjadi 1–3 shot.** Satu beat = satu perubahan cerita; shot yang tidak membawa perubahan tidak masuk daftar.
- **Map beat (wajib direncanakan di sini, bukan di fase mesin):** tiap shot peta membawa gerak kamera yang dinamai — **zoom in** (dunia → wilayah event), **zoom out** (wilayah → dunia), **sapuan tahun** (tahun demi tahun 10–20 dtk antarjendela), dan **transisi antarjendela** (satu kalimat transisi per perpindahan, dari uji sementara-itu). Urutan zoom diperiksa di setiap shot peta (wide → close).
- **Saran gaya visual/template:** story-and-shots menyarankan template visual episode (untuk format ini: template DOKUMENTER — peta data + still naskah + label minimal); template dikunci dari hasil fase ini, bukan dipilih sesudah frame dirender.
- **Keluaran: satu `shot_plan.json` kontrak** — tiap shot mengunci kelas sumber visual (peta data / still naskah / still generate / skema) dan metode eksekusinya beserta pengeksekusinya; lint `rencana_cek.py` harus lolos sebelum VO dan frame dikerjakan. Shot yang tanpa metode bernama = rencana belum lengkap.
- **Shot list per jendela adalah penggaris waktu untuk VO, frame peta, dan still event.** VO direkam mengikuti shot list; frame peta dirender mengikuti shot list; still event dicari/digenerate mengikuti shot list. Durasi estimasi di shot list memakai tempo terukur narator; durasi terukur VO (fase 4) memperbarui shot list sebelum frame dirender.
- Tiap shot membawa `gerak` (diam / kamera / isi / bangun / parallax) dan `peran_ritme` (biasa / hold / montase); peta dan skema dibangun seiring narasi (`bangun`); statis hanya sah dengan alasan tertulis.
- **Pengecualian yang dicatat untuk format ini:** standar story-and-shots "satelit sebagai base default" **tidak** berlaku — base peta di sini adalah vektor data (Cliopatria), karena isi shot adalah perbatasan historis yang bersifat skematis; citra satelit modern untuk peta 1204 adalah anakronisme. Standar lain (zoom order, read test skema, label renggang, pusat zona wajib) berlaku penuh.

### video-creator — aturan rakitan + QC makna

Menyuplai hukum rakitan Lane A yang dipakai fase 8–9: VO dibuat terpisah lalu di-mux (durasi video mengikuti VO terukur); subtitle wajib (maks 42 karakter per baris kartu, ditambatkan ke jeda ucapan nyata); ledger lisensi wajib (0 baris tanpa sumber); klaim selesai hanya dari berkas terverifikasi (ffprobe + sha256); **uji klaim** (satu kalimat klaim per shot + kewajaran internal — GAGAL, bukan catatan); **catatan ≠ lulus**; framing beda rasio wajib penuh bingkai (scale-to-fill / latar blur); kartu kredit penutup disusun dari ledger. Video-creator **tidak** menulis naskah, tidak mencari footage, tidak memilih musik — ia menerima masukan yang sudah lolos gerbang pemiliknya.

### footage-finder — cari gambar/footage asli

Mencari naskah/gambar/footage asli (domain publik / berlisensi jelas) untuk still event dan bahan arsip — **sebelum** generate dipertimbangkan (L7). Menyerahkan paket aset + entri metadata siap-ledger + laporan celah (G-FOOTAGE). Celah yang belum terputuskan = kembali ke footage-finder, bukan dicari sendiri di tengah produksi. Aturan keras PETA (§13): hanya dari data geo asli + baris sumber.

### produksi-vo — VO Helio

Memproduksi VO mengikuti skill `produksi-vo`: narator terkunci per seri (Helio); satu batch, satu suara + setelan yang sama untuk seluruh narasi episode; satu berkas per unit; pace diukur dari hasil nyata; `vo-manifest.json` dibaca semua tahap timing; gerbang G-VO (cek dengar) sebelum perakitan. Suara tokoh (ElevenLabs/Fish/Cartesia) hanya bila ada dialog berkutipan bersumber — pilot tidak punya dialog tokoh, jadi tidak dipakai.

### pencipta-bgm-sfx — BGM/SFX (termasuk SFX pop-up event)

Memilih bed musik & SFX + dokumen keputusan + audit lisensi + uji dengar. Daftar SFX yang harus disiapkan untuk episode ini: **SFX pop-up event** (tiap kali jendela/kartu event muncul di layar — pelan, tidak menutupi narasi); SFX transisi sapuan tahun; SFX pergantian peta/zoom bila relevan; ambience per wilayah (bed) + room tone di bawah seluruh cut. Musik bebas royalti — **JANGAN Hans Zimmer / musik berhak cipta (Content ID)**. Room tone sintetis tidak lagi lolos sebagai bed (hanya lantai teknis di bawah musik).

### assembly-and-delivery / render-video — perakitan

Merakit mengikuti shot list: komposisi, hard cut default, subtitle, loudness −16 LUFS, export mp4 1280×720. Kartu kredit penutup disusun dari ledger. Render preview boleh sesudah G3; render final sesudah G4.

### video-analyzer — bedah referensi + QC

Membedah video referensi (Ollie Bye, Cottereau, Kings and Generals) dan menjalankan QC atas v1: format, durasi, loudness, hening digital, frame hitam, cakupan shot/narasi, subtitle = naskah. Temuan analisis dicatat di header naskah (baris `Referensi analisis:`) bila dipakai — analisis menyuplai cara menyajikan, tidak pernah menjadi sumber fakta baru.

### video-qa + review_kontinuitas — QC lapis manusia

`video-qa`: QC teknis dan mutu atas berkas final. `review_kontinuitas`: periksa kewajaran isi frame hasil generate terhadap cerita, lembar fakta, dan shot bersaudara — seragam dan usia figuran, sizing relatif (lineup check), kondisi lingkungan, kebocoran aksesoris khas, register render dunia, teks karangan generator. Dipakai sebelum perakitan, melengkapi audit piksel dan gerbang konsistensi karakter.

### nano-banana-artwork — still generate (fallback saja)

Menggenerate still event di Nano Banana (0 kredit Flow) — **hanya bila pencarian naskah asli gagal** (L7), dan hanya dengan cek fakta sejarah + label "AI generated" di layar. Semua still generate masuk satu paket, direview sekaligus, dan disetujui Skipper **sebelum** kredit/jam video dibelanjakan. Still yang tidak lolos cek fakta = gagal, bukan catatan.

### video-prompt-craft — brief shot

Menulis brief per shot (dari shot list fase 3) untuk still generate: satu event terlihat per brief, gaya visual terkunci, tanpa dialog bawaan. Brief tidak menggantikan shot list — shot list yang memutuskan, brief yang merumuskan.

### casting-suara — hanya bila berdialog

Memilih suara per tokoh (satu tokoh = satu suara sepanjang seri). Pilot tidak berdialog — skill ini tidak dipakai di pilot; dicatat di sini supaya episode berdialog di masa depan tidak memilih suara ad hoc.

### character-consistency — tidak dipakai di pilot

Doktrin konsistensi karakter (sheet terkunci → still adegan disetujui → I2V) **tidak berlaku di pilot** karena pilot tidak mendesain karakter (L6: token peta + naskah sezaman). Bila episode mendatang memakai tokoh yang didesain, doktrin ini masuk sebagai fase tersendiri sebelum frame — jangan mengimprovisasinya di tengah produksi.

## 3. Yang TIDAK dipakai di skill ini (dan kenapa)

| Skill / tool | Status di sini |
|---|---|
| `muse_agent_video_relay` | **Tidak dipakai** — relay agen untuk klip video generatif; format ini merender peta dari kode, bukan menggenerate klip. |
| `muse-google-veo-web` | **SUPERSEDED — jangan dipakai.** Digantikan jalur code-render + Nano Banana still. |
| `stickman-by-richy` | Tidak dipakai — gaya stickman bukan gaya format ini. |
| `faceless-shorts` / `clipper-ultimate` | Tidak dipakai — format ini long-form dokumenter, bukan Shorts atau klip campaign. |
| Model lokal (WanGP / FramePack) | **DIKECUALIKAN** (keputusan Skipper 2026-12-06) — bukan opsi. |
| Kling | **DIKECUALIKAN** — tidak ada kreditnya. |
| Flow / Veo | **Tidak dipakai** — frame peta dari data + kode (0 kredit AI video); still dari Nano Banana (0 kredit). |

## 4. Aturan orkestrasi

- **Masukan datang dari gerbang pemiliknya.** Tahap berikutnya bekerja dari berkas tahap sebelumnya (lembar fakta, naskah TERKUNCI, `shot_plan.json`, `vo-manifest.json`, ledger) — bukan mengulang pekerjaannya dan bukan membaca ulang seluruh riwayat produksi.
- **Satu video = satu model** (keputusan Skipper 2026-12-06): tidak relevan di sini karena tidak ada video generatif; bila episode mendatang memakai satu model generatif, model itu dipakai untuk seluruh episode itu — hybrid hanya di tingkat slate/portofolio.
- **Revisi berarti mengubah data lalu merender ulang** — bukan mengutak-atik keluaran.
- **Dua gerbang terakhir tidak bisa dilewati mesin:** QC otomatis membuktikan berkas sehat; manusia (G5) membuktikan video layak. Tidak ada status "selesai" tanpa persetujuan eksplisit user.
- **Lanjutkan dari bukti, jangan mengulang yang sudah diterima.** Job yang terinterupsi dilanjutkan dari tahap terakhir yang buktinya ada.
