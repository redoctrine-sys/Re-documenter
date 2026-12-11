# Referensi Flow/Omni — jalur generatif Gemini (redoctrine-video)

Referensi orchestrator untuk tahap 5d (generate video, judul Gemini). Menggantikan
`muse-google-veo-web` yang **USANG / superseded** (Ingredients, satu akun Pro, tanpa
Omni) — skill lama itu jangan dipakai sebagai acuan aktif.

Harga dan aturan pool di bawah ini terverifikasi 2026-12-06. Jangan pakai angka
lain sebelum dicek ulang di panel. Akun dicatat dengan **alias** (A1…A5), tidak
pernah email/kata sandi; kredensial hanya di Secure Vault.

## 1. Model & harga

| Model | Harga |
|---|---|
| Omni 1.2 Flash | 24 kredit / 8 dtk |
| Veo 3.1 Lite | 10 kredit |
| Veo 3.1 Fast | 20 kredit |
| Veo 3.1 Quality | 100 kredit |

- **Verifikasi durasi eksplisit sebelum submit.** Default 4 dtk = 12 kredit (Omni).
- Still/gambar (Nano Banana): 0 kredit.
- Satu judul, satu model (keputusan #21): di dalam satu judul pilih satu tier
  (Omni ATAU Veo); model boleh disebar antar akun. Hybrid hanya di tingkat
  slate/portofolio — Gemini dan Muse memproses judul berbeda.

## 2. Pool & urutan belanja

- Jatah harian per akun: 50 kredit, refresh di generate pertama hari itu,
  **tidak roll over**.
- Cadangan bulanan Plus: 200 kredit per akun Plus.
- **Urutan belanja: jatah harian semua akun dulu, cadangan bulanan terakhir.**
- Topi 50/80 TIDAK BERLAKU untuk jatah harian gratis.
- G-LIMIT (§6 SKILL.md) berlaku sebelum delegasi: hitung kebutuhan
  (unit × biaya) vs sisa pool; tidak muat = tidak didelegasikan (cicil harian,
  bukan ganti model).

## 3. Frames-to-Video (Omni)

- Omni Frames-to-Video hanya terima **SATU start frame** — yaitu still master
  yang sudah lolos G-STILL.
- Setelan identik di semua akun: model sama, mode sama, durasi diverifikasi
  eksplisit, rasio sama.
- Blok prompt verbatim disalin persis; yang berubah hanya baris aksi per shot
  plan, tanpa parafrase antar sesi/akun.
- QC diukur melawan **master terkunci**, bukan melawan keluaran akun sebelumnya.
- Proyek Flow per akun TIDAK dijadikan pembawa kontinuitas — pembawanya adalah
  brief + berkas di folder produksi; akun-akun adalah eksekutor yang bisa
  saling menggantikan.

## 4. Aturan prompt I2V (rancangan 9c)

Gambar membawa identitas; prompt hanya membawa gerak/kamera/aksi — **jangan
mengulang deskripsi penampilan** (deskripsi berlebih yang bertabrakan dengan
gambar justru memicu drift). Blok tokoh beku verbatim berlaku sebagai pembawa
estafet Muse dan deskriptor pendek identik, bukan deskripsi penampilan panjang.

## 5. Jalur Muse (alternatif satu judul)

- `muse_agent_video_relay`: teks keadaan-akhir + JPG frame terakhir + blok
  tokoh beku + still master Nano Banana sebagai benih shot pertama.
- Laju backtest: ±3,5–4% limit mingguan Free per generate 10 dtk/akun.
- Vonis konsistensi (2026-12-06): video bawaan agen Muse > Flow/Veo; masalah
  tersisa jalur Muse adalah skala (limit mingguan).

## 6. Gerbang & pencatatan

- **G-STILL dulu, baru generate video.** Gerbang video (mahal) hanya dibuka
  sesudah still lulus (keputusan #17, diratifikasi 2026-12-09).
- Generate sekali per shot (§8.1); rakit v1 apa adanya; tanpa gerbang per shot.
- Catat tiap generate di `log-usage.md` per proyek: attempt, model, akun alias,
  kredit sebelum/sesudah, durasi/hasil.
- **Status bukti jujur:** Omni + still master yang disetujui BELUM TERUJI
  (belum terbukti, bukan terbukti buruk). Yang teruji bagus: gerak Omni;
  yang gagal di Perahu Kertas Flow adalah konsistensi identitas di bawah
  metode start-frame latar kosong — metode itu sudah ditinggalkan.

## 7. Dikecualikan

- **Kling DIKECUALIKAN** — tidak punya kredit.
- **Model lokal DIKECUALIKAN** (WanGP/FreeVideo/FramePack di PC) — bukan opsi
  di skill ini; Skipper mempertimbangkannya nanti.
