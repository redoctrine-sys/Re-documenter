#!/usr/bin/env python3
"""keputusan_sumber.py — Lapis K (penuh) video-analyzer: spesifikasi keputusan sumber per shot.

Menurunkan keputusan sumber dari keluaran Lapis Visual Dalam (visual.json seksi v1+v2,
ditambah catatan protokol V4 bila diberikan, ditambah objek-latar.json Lapis V3 bila
ada di folder kerja yang sama) TANPA mengukur apa pun sendiri:
untuk tiap shot dikeluarkan ciri terukurnya, rekomendasi jalur sumber
(CARI footage / ARSIP-STILL / BUAT prosedural / GENERATE AI / ANIMATE kode),
ambang kecocokan (toleransi) untuk calon footage, dan brief create bila jalur
create yang disarankan. Shot yang tidak memicu aturan positif apa pun TIDAK lagi
jatuh ke CARI secara bawaan (perbaikan T4, review Sonnet 2026-12-03): ia berjalur
BELUM-PUTUS (aturan A6-belum-putus) — wajib catatan protokol V4 atas shot itu
sebelum manusia memutuskan jalur sumbernya di G-FOOTAGE. Tabel aturan keputusan
yang eksplisit — bukan logika tersembunyi — ada di references/visual-dalam.md
bagian "Lapis K".
Konsumen: footage-finder (dasar vonis G-FOOTAGE) dan video-creator (brief create).
Toleransi bawaan berstatus baku kerja — diratifikasi Owner 2026-12-02 (keputusan D3;
angka tidak berubah dari bawaan [T] semula, tetap dapat direvisi); aturan keputusan
dikalibrasi dari produksi nyata pertama yang melewati G-FOOTAGE.

Pakai (mode buat):
  python3 -I keputusan_sumber.py <visual.json> --out <spesifikasi-sumber.json>
      [--shot <daftar-shot-produksi.csv>] [--protokol <catatan-protokol.json>]
      [--toleransi <berkas-toleransi.json>] [--judul <label-acuan>]
      [--objek-latar <objek-latar.json>] [--teks-shot <teks-shot.json>]
  teks-shot.json (opsional) memuat klaim narasi per shot dari teks produksi:
  {"shot": {"<id produksi atau nomor shot acuan>": {"klaim_narasi": "..."}}}
  (nilai boleh string langsung). Bila diberikan, bidang klaim_narasi entri
  spesifikasi TERISI dari berkas itu; tanpa berkas, bidang itu null di semua
  entri dan keluaran selain itu identik. Klaim narasi adalah teks MANUSIA —
  kalimat narasi yang dilayani shot — dan lapis ini TIDAK menilai kecocokannya
  dengan gambar (relevansi narasi<->shot belum dinilai mesin, temuan T3 review
  Sonnet 2026-12-03); bidangnya ada supaya gerbang relevansi manusia di
  G-FOOTAGE (footage-finder) menerima klaimnya di berkas yang sama.
  objek-latar.json (keluaran ukur_objek_latar.py, Lapis V3) dicari otomatis di folder
  yang sama dengan visual.json acuan; --objek-latar menimpanya. Cap sha video
  sumbernya (sumber.sha_video) WAJIB cocok dengan sha_video visual.json yang dibaca:
  tidak cocok — atau objek-latar tanpa cap sedangkan visual.json bercap — ditolak
  (kode keluar 2); spesifikasi campuran dua video tidak diterbitkan (tindak lanjut
  T1, re-skor Sonnet 2026-12-03). Bila ada, bidang
  objek_wajib + latar pada spesifikasi TERISI dari datanya (Lapis K-penuh); bila tidak
  ada, bidang itu tetap null seperti K-minimal — tidak dikarang. skala_shot tetap null
  di kedua keadaan: pengisinya antre di paket V5-d.
  Tanpa --shot: satu entri spesifikasi per shot acuan itu sendiri (mode acuan).
  Dengan --shot: satu entri per baris CSV produksi (kolom: id, deskripsi,
  niat_visual, pola_acuan opsional) — pola acuan dipilih dari shot visual.json
  (kolom pola_acuan menang; selain itu pencocokan kata kunci [T], terdokumentasi).

Pakai (mode cek kandidat):
  python3 -I keputusan_sumber.py --spec <spesifikasi-sumber.json>
      --cek <visual.json kandidat> --untuk <id-shot-di-spec> [--out <hasil-cek.json>]
      [--objek-latar <objek-latar.json kandidat>] [--target shot|jangkar]
  Kandidat diukur dengan ukur_visual.py (still dibungkus jadi video pendek dulu oleh
  pemanggil, supaya lintasan ukurnya identik). Vonis LOLOS/GAGAL per ciri dengan
  selisih terukurnya — penolakan selalu menunjuk ciri yang meleset. Bila entri
  spesifikasi memuat objek_wajib DAN data objek kandidat tersedia (objek-latar.json
  di folder kandidat, atau --objek-latar), kehadiran tiap objek wajib ikut dicek:
  objek wajib yang hilang membuat kandidat GAGAL dengan objeknya disebut. Tanpa data
  objek kandidat, cek objek DILEWATI dan dicatat dilewati — bukan dianggap lolos.
  Struktur kedalaman pada spesifikasi bersifat deskriptif dan TIDAK dicek sebagai
  gerbang (indikator datar V3 berutang kalibrasi — lihat references/visual-dalam.md).
  Perbaikan gerbang cek (T5, review Sonnet 2026-12-03):
  - kandidat dan acuan WAJIB terukur pada kedalaman contoh yang sama; berbeda =
    cek DITOLAK (hasil tertulis + kode keluar 2) sebelum ciri apa pun dinilai;
  - toleransi saturasi/kecerahan punya LANTAI ABSOLUT [T] (sat_lantai_absolut /
    cerah_lantai_absolut): ambang berlaku = maks(pita relatif, lantai) — pita
    relatif menyempit di bawah deviasi sampling pada bahan desaturasi;
  - kelas komposisi TURUN dari vonis menjadi PERINGATAN (label komposisi berayun
    antar kedalaman ukur — penolakan palsu atas berkas identik di produksi);
  - --target jangkar menilai nada kandidat terhadap JANGKAR video acuan (palet
    agregat + median sat/cerah seluruh shot acuan) — untuk shot pencilan yang
    nada shot-nya sendiri menyimpang dari videonya; bawaan --target shot =
    perilaku lama (target = ciri shot pola acuan). Kalibrasi 2026-12-03
    (tindak lanjut T5): palet jangkar = seluruh warna agregat terekam (top-5)
    dengan cap sendiri jangkar_jarak_palet_maks 20,0 [T], dan ambang sat/cerah
    jangkar = maks(pita relatif, lantai, jangkar_faktor_sebar 1,0 [T] x IQR
    antar-shot acuan) — dikalibrasi terhadap himpunan yang diterima Owner
    2026-12-03 (mode jangkar 1/13 -> 11/13 diputuskan; 2 sisa = gagal isi).
Kalibrasi kelas rute mati (uji buta Juliane-Fern, 2026-12-03; laporan
kalibrasi-lapis-k.md): (1) ARSIP-STILL tidak lagi dipicu durasi >= 20 dtk —
pemicunya kelas isi fotografis + presentasi still dari bidang `gerak`
objek-latar (residu + rasio gerak kamera global); tanpa data gerak kelas ini
tidak diputuskan di A5. (2) GENERATE dijaga bukti foto: penanda diagram
diveto bila noise_sigma >= NOISE_FOTO_MIN (grain foto), dan permukaan A3
diperketat (sangat datar ATAU lembut — foto gelap bertajam tinggi bukan
render). (3) Jendela A2-animate dilebarkan ke 3,5–30 dtk mengikuti distribusi
durasi diagram kedua himpunan uji. (4) objek_wajib menyaring label derau
bawaan pada shot diagram (kepercayaan + konsistensi antar frame DINO).

Prasyarat diperiksa di AWAL; kekurangan berhenti dengan pesan jelas + kode keluar 2
(pola skrip analyzer lain). Tanpa dependensi di luar pustaka standar.
"""
import argparse, csv, json, math, os, sys

def gagal(msg):
    print("GAGAL:", msg, file=sys.stderr); sys.exit(2)

# ---------- ambang aturan (references/visual-dalam.md bagian Lapis K; kalibrasi berjalan) ----------
SAT_RENDER_MAKS = 10.0        # saturasi rata-rata maksimum pola render (skala signalstats 0-255)
ENTROPI_RENDER_MIN = 5.5      # entropi minimum pola render (render Fern rinci, bukan kartu datar)
DATAR_RENDER_MIN = 55.0       # [T kalibrasi 2026-12-03] blok datar minimum jalur render-A: permukaan
                              # render flat-shaded yang meyakinkan itu SANGAT datar. Pita lama 20%
                              # menelan foto gelap bertekstur (uji buta Juliane-Fern: 3 foto
                              # malam/petir bertajam 3134–4757 lolos A3 sebagai "render")
TAJAM_RENDER_MAKS = 1700.0    # [T kalibrasi 2026-12-03] ketajaman Laplacian maksimum jalur render-B
                              # (render lembut). Render Fern terukur <= 1648 kecuali satu pencilan
                              # tajam (7343, gugur ke CARI — biaya tercatat di laporan kalibrasi)
ENTROPI_ADEGAN_DIAGRAM_MIN = 6.0  # diagram berentropi ini = adegan dengan layar diegetik
DATAR_ADEGAN_DIAGRAM_MAKS = 50.0
NOISE_FOTO_MIN = 1.0          # [T kalibrasi 2026-12-03] noise_sigma >= ini = bukti tekstur foto
                              # (grain sensor): memveto penanda diagram untuk A2-adegan. Render
                              # Fern terukur <= 0,83; foto yang salah tembak A2 bernoise 1,47–3,19
DATAR_KARTU_MIN = 60.0        # kartu/grafis datar: blok datar minimum
ENTROPI_KARTU_MAKS = 3.0
TEPI_KARTU_MAKS = 0.02
TEPI_FOTO_MIN = 0.05          # kepadatan tepi minimum pola fotografis
RESIDU_STILL_MAKS = 6.5       # [T kalibrasi 2026-12-03] residu gerak (skala 0–255, dari bidang
                              # gerak objek-latar) maksimum presentasi still — pemicu ARSIP baru
RASIO_GERAK_GLOBAL_MAKS = 0.30  # [T kalibrasi 2026-12-03] residu/mentah <= ini = gerak didominasi
                              # gerak kamera global atas still, bukan gerak lokal isi
DURASI_ANIMATE_MIN = 3.5      # [T kalibrasi 2026-12-03] diagram selama ini + isi bervariasi = grafik
                              # terbangun. Jendela lama 8 dtk membuat kelas mati pada tata bahasa
                              # shot pendek: durasi diagram Tambora 3,88–7,91 dtk (semua < 8) dan
                              # diagram beranimasi Juliane-Fern 3,90–5,99 dtk
DURASI_ANIMATE_MAKS = 30.0    # di atas ini shot detektor = bundel kartu statis, bukan satu grafik
DATAR_ANIMATE_MIN = 40.0      # blok datar minimum: satu bidang grafik, bukan bundel adegan
LABEL_DERAU = ("building", "animal", "computer screen")  # label prompt bawaan yang terbukti
                              # berderau pada grafis (uji V3/K-penuh: building/animal pada puluhan
                              # grafis Tambora; "computer screen" pada 69/76 shot Fern)
SKOR_DERAU_MIN = 0.50         # [T] kepercayaan minimum label derau pada shot diagram: derau grafis
                              # terukur <= 0,47 (building); deteksi asli mencapai 0,72
FRAME_DERAU_MIN = 2           # [T] label derau pada shot diagram wajib hadir di >= sekian frame
                              # DINO (konsistensi antar frame contoh). Pada jatah bawaan 1
                              # frame/shot syarat ini tidak pernah terpenuhi -> label gugur:
                              # konservatif dan disengaja (konsistensi tak terbukti = derau)

JALUR_CREATE = ("BUAT prosedural", "GENERATE AI", "ANIMATE kode")
KOSAKATA_KOMPOSISI = {"symmetric", "diagonal_dominance", "rule_of_thirds", "center",
                      "horizontal_layers", "vertical_dominance", "negative_space", "campuran"}
# kelas komposisi yang dianggap setara untuk cek kandidat (definisi sama_atau_setara)
SETARA = [{"symmetric", "center"}, {"horizontal_layers", "campuran"}]

TOLERANSI_BAWAAN = {
    "jarak_palet_maks": 12.0,      # ΔE76 warna dominan kandidat ke warna target terdekat
    "sat_toleransi_pct": 20,       # ±% relatif terhadap sat_rata target
    "cerah_toleransi_pct": 20,     # ±% relatif terhadap cerah_rata target
    # Lantai absolut [T] (perbaikan T5): ambang sat/cerah = maks(pita relatif, lantai).
    # Bukti: pita ±20% menyempit sampai < ±1 satuan pada bahan desaturasi (Fern 44/76
    # shot bersat < 5); deviasi sampling teramati still-vs-rerata-shot = 1,0 satuan sat.
    # Lantai sat 2,0 = 2x deviasi itu, dan = pita relatif tepat pada sat 10 — hanya
    # melebarkan pita di wilayah desaturasi. Lantai cerah 5,0 konstruksi analog
    # (= pita relatif pada cerah 25; ±2% skala penuh 0-255).
    "sat_lantai_absolut": 2.0,     # [T] satuan signalstats 0-255
    "cerah_lantai_absolut": 5.0,   # [T] satuan signalstats 0-255
    # Kalibrasi mode jangkar [T] (tindak lanjut T5, re-skor 2026-12-03 —
    # dikalibrasi terhadap himpunan 19 aset Commons final recreate yang
    # tonalitasnya DITERIMA Owner 2026-12-03): target jangkar adalah KELUARGA
    # nada satu video, bukan satu shot — palet target = seluruh warna agregat
    # terekam (top-5; top-3 lama hanya mencakup 77,5% piksel video acuan uji)
    # dengan cap ΔE sendiri, dan ambang sat/cerah = maks(pita relatif, lantai,
    # faktor_sebar x IQR ciri itu antar shot acuan). Faktor 1,0 = satu lebar
    # sebaran tengah distribusi acuan; faktor terkecil yang membuat gerbang
    # sependapat dengan penerimaan Owner pada seluruh entri nada himpunan
    # kalibrasi (selisih teramati terbesar: sat 3,65 vs pita 5,95; cerah 59,0
    # vs pita 84,83). Mode shot tidak berubah (cap 12 + target shot sendiri).
    "jangkar_jarak_palet_maks": 20.0,  # [T] ΔE76 ke warna agregat terdekat (top-5)
    "jangkar_faktor_sebar": 1.0,       # [T] pengali IQR acuan untuk pita sat/cerah jangkar
    "komposisi_harus": "sama_atau_setara",
    "skor_komposisi_min_delta": 15,
}

def versi_skill():
    """Versi skill dibaca dari berkas VERSION di folder skill (bukan konstanta —
    perbaikan T9: konstanta basi 3.8.0/3.7.0 tertinggal sesudah naik versi)."""
    try:
        return open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                                 "VERSION")).read().strip()
    except Exception:
        return None

# Stempel keluaran (redaksi usulan perbaikan sambungan butir 3e, dari temuan T9):
# stempel tunggal "diratifikasi Owner" terbaca seolah SELURUH spesifikasi diratifikasi,
# padahal ratifikasi D3 hanya mencakup ANGKA TOLERANSI — aturan rute tetap kalibrasi
# berjalan. Keluaran JSON membawa dua bidang terpisah; tempat yang hanya menampung
# satu string (judul tabel .md) memakai varian satu baris.
STEMPEL_TOLERANSI = ("baku kerja — angka toleransi diratifikasi Owner 2026-12-02 "
                     "(keputusan D3); tetap dapat direvisi")
STEMPEL_ATURAN = ("aturan rute: kalibrasi berjalan [T], belum diratifikasi — rute "
                  "adalah saran; keputusan akhir di gerbang manusia "
                  "(G-FOOTAGE footage-finder)")
STEMPEL_SATU_BARIS = ("Spesifikasi saran rute Lapis K [T] — toleransi: baku kerja, "
                      "diratifikasi Owner 2026-12-02 (D3); aturan rute: kalibrasi "
                      "berjalan, belum diratifikasi.")

# ---------- util warna: hex -> Lab (D65) untuk ΔE76 ----------

def hex_ke_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))

def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_ke_lab(h):
    r, g, b = (_lin(c) for c in hex_ke_rgb(h))
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 1.00000
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))

def delta_e76(hex1, hex2):
    l1, l2 = hex_ke_lab(hex1), hex_ke_lab(hex2)
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(l1, l2)))

# ---------- pemuatan & validasi masukan ----------

def muat_json(path, sebutan):
    if not os.path.exists(path):
        gagal(f"{sebutan} tidak ditemukan: {path}")
    try:
        with open(path) as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        gagal(f"{sebutan} tidak bisa dibaca sebagai JSON ({path}): {e}")

def ambil_visual_dalam(path):
    d = muat_json(path, "visual.json")
    vd = d.get("visual_dalam")
    if not isinstance(vd, dict):
        gagal(f"{path} tidak punya objek 'visual_dalam' — bukan keluaran ukur_visual.py")
    for seksi in ("v1", "v2"):
        if seksi not in vd:
            gagal(f"visual.json belum punya seksi '{seksi}' — jalankan ukur_visual.py --lapis semua dulu "
                  f"(Lapis K menurunkan keputusan dari v1+v2)")
    if not vd["v1"].get("shot"):
        gagal("seksi v1 tidak berisi daftar shot — visual.json tidak lengkap")
    return vd

def muat_toleransi(path):
    tol = dict(TOLERANSI_BAWAAN)
    sumber = "bawaan skrip (baku kerja — diratifikasi Owner 2026-12-02)"
    if path:
        mentah = muat_json(path, "berkas toleransi")
        for k in TOLERANSI_BAWAAN:
            if k in mentah:
                tol[k] = mentah[k]
        sumber = f"berkas {path}"
    else:
        baku = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                            "references", "toleransi-sumber-bawaan.json")
        if os.path.exists(baku):
            mentah = muat_json(baku, "berkas toleransi bawaan")
            for k in TOLERANSI_BAWAAN:
                if k in mentah:
                    tol[k] = mentah[k]
            sumber = "references/toleransi-sumber-bawaan.json (baku kerja — diratifikasi Owner 2026-12-02)"
    return tol, sumber

def muat_protokol(path):
    """Catatan protokol V4 dalam JSON: {"shot": {"3": {kelas_frame, kelas_komposisi,
    vonis_diagram, jenis_diagram}}}. Mengembalikan dict {int: dict} + sumber label."""
    if not path:
        return {}, None
    d = muat_json(path, "berkas catatan protokol")
    mentah = d.get("shot", d)
    if not isinstance(mentah, dict):
        gagal("berkas catatan protokol harus berisi objek 'shot' berisi entri per nomor shot")
    hasil = {}
    for k, v in mentah.items():
        try:
            n = int(k)
        except (TypeError, ValueError):
            gagal(f"kunci shot pada catatan protokol bukan nomor: {k!r}")
        if not isinstance(v, dict):
            gagal(f"entri protokol shot {k} harus objek")
        kk = v.get("kelas_komposisi")
        if kk is not None and kk not in KOSAKATA_KOMPOSISI:
            gagal(f"kelas_komposisi protokol shot {k} di luar kosakata v2: {kk!r}")
        hasil[n] = v
    return hasil, d.get("sumber", path)

def muat_teks_shot(path):
    """Muat berkas teks shot (JSON): {"sumber": ..., "shot": {"<kunci>":
    {"klaim_narasi": "..."} atau "<teks langsung>"}}. Kunci = id shot produksi
    (mode produksi) atau nomor shot acuan / id S<nn> (mode acuan); pencocokan
    dilakukan pemanggil. Mengembalikan (dict {kunci: teks}, sumber).
    Tanpa path: ({}, None) — klaim_narasi semua entri null (perilaku lama).
    Berkas disebut tetapi hilang/rusak/klaim kosong = gagal di awal, mengikuti
    pola muat_protokol/muat_objek_latar."""
    if not path:
        return {}, None
    d = muat_json(path, "berkas teks shot")
    mentah = d.get("shot", d)
    if not isinstance(mentah, dict):
        gagal("berkas teks shot harus berisi objek 'shot' berisi entri per shot")
    hasil = {}
    for k, v in mentah.items():
        if isinstance(v, str):
            teks = v
        elif isinstance(v, dict):
            teks = v.get("klaim_narasi")
        else:
            gagal(f"entri teks shot {k!r} harus string atau objek berkunci klaim_narasi")
        if not isinstance(teks, str) or not teks.strip():
            gagal(f"klaim_narasi entri teks shot {k!r} kosong atau bukan string")
        hasil[str(k)] = teks.strip()
    return hasil, d.get("sumber", path)

def muat_objek_latar(path_eksplisit, visual_json_path, sebutan="acuan"):
    """Muat objek-latar.json (keluaran ukur_objek_latar.py, Lapis V3).

    Dicari di folder yang sama dengan visual.json, kecuali path_eksplisit disebut.
    Mengembalikan (peta_shot, pita_std, sumber_path, catatan_sha, stats_label):
      peta_shot: {nomor_shot: entri shot objek-latar} atau None bila berkas tidak ada
      pita_std:  {nomor_shot: {"min","maks","rerata"}} dari std MENTAH per frame
                 (dihitung dari seksi frame berkas yang sama — bukan ukuran baru)
      sumber_path: path berkas yang dipakai (None bila tidak ada)
      catatan_sha: catatan verifikasi cap sha (hanya terisi bila visual.json
                 tidak membawa cap sha sehingga verifikasi tidak bisa berjalan)
      stats_label: {nomor_shot: {label: {"skor_maks","n_frame"}}} dari deteksi
                 per frame (untuk saringan derau objek_wajib pada shot diagram)
    Berkas disebut eksplisit tetapi hilang/rusak strukturnya = gagal di awal;
    berkas bawaan yang tidak ada BUKAN kegagalan (perilaku K-minimal berlaku).

    VERIFIKASI CAP SHA (tindak lanjut T1, re-skor Sonnet 2026-12-03): objek-latar
    wajib terbukti milik video yang sama dengan visual.json yang dibaca —
    sumber.sha_video objek-latar dibandingkan dengan visual_dalam.sha_video:
      - keduanya ada dan BERBEDA -> gagal (kode keluar 2): objek-latar video lain;
      - objek-latar tanpa cap sedangkan visual.json bercap -> gagal: asal-usul
        tidak terbukti, jalan ukur_objek_latar.py wajib diulang;
      - visual.json tanpa cap (berkas lama) -> diterima DENGAN catatan tertulis."""
    if path_eksplisit:
        path = path_eksplisit
        if not os.path.exists(path):
            gagal(f"objek-latar.json {sebutan} yang disebut eksplisit tidak ditemukan: {path}")
    else:
        path = os.path.join(os.path.dirname(os.path.abspath(visual_json_path)),
                            "objek-latar.json")
        if not os.path.exists(path):
            return None, {}, None, None, {}
    d = muat_json(path, f"objek-latar.json {sebutan}")
    if not isinstance(d, dict) or not isinstance(d.get("shot"), list):
        gagal(f"{path} tidak punya daftar 'shot' — bukan keluaran ukur_objek_latar.py")
    # --- verifikasi cap sha terhadap visual.json yang dibaca ---
    sumber_ol = d.get("sumber")
    ol_sha = sumber_ol.get("sha_video") if isinstance(sumber_ol, dict) else None
    vis_sha = None
    try:
        with open(visual_json_path, encoding="utf-8") as f:
            vis_sha = (json.load(f).get("visual_dalam") or {}).get("sha_video")
    except Exception:
        vis_sha = None
    catatan_sha = None
    if ol_sha and vis_sha and ol_sha != vis_sha:
        gagal(f"objek-latar.json {sebutan} ({path}) mencatat sha video sumber "
              f"{ol_sha[:12]}… tetapi visual.json yang dibaca ({visual_json_path}) "
              f"mencatat sha_video {vis_sha[:12]}… — objek-latar itu milik video "
              "LAIN; menolak menurunkan keluaran campuran dua video (T1). "
              "Jalankan ukur_objek_latar.py pada visual.json ini.")
    if not ol_sha and vis_sha:
        gagal(f"objek-latar.json {sebutan} ({path}) tidak mencatat sha video "
              "sumber (dibuat sebelum cap sha Lapis V3) sedangkan visual.json "
              f"yang dibaca mencatat sha_video {vis_sha[:12]}… — asal-usul "
              "objek-latar tidak bisa dibuktikan milik video yang sama; "
              "jalankan ulang ukur_objek_latar.py pada visual.json ini (T1).")
    if not vis_sha:
        catatan_sha = ("cap sha objek-latar tidak terverifikasi: visual.json "
                       f"{visual_json_path} tidak mencatat sha_video (berkas "
                       "lama) — objek-latar diterima dengan catatan ini (T1)")
    peta = {}
    for e in d["shot"]:
        if not isinstance(e, dict) or not isinstance(e.get("shot"), int):
            gagal(f"entri shot pada {path} tidak berbentuk objek bernomor shot — berkas rusak")
        peta[e["shot"]] = e
    pita = {}
    for f in d.get("frame") or []:
        if not isinstance(f, dict):
            continue
        std = (f.get("kedalaman") or {}).get("std")
        if isinstance(f.get("shot"), int) and isinstance(std, (int, float)):
            pita.setdefault(f["shot"], []).append(std)
    pita_std = {n: {"min": round(min(v), 3), "maks": round(max(v), 3),
                    "rerata": round(sum(v) / len(v), 3)}
                for n, v in pita.items()}
    # statistik label per shot dari seksi frame (untuk saringan derau objek_wajib):
    # {nomor_shot: {label: {"skor_maks", "n_frame"}}} — n_frame = cacah frame DINO
    # (frame yang inventarisnya terisi) tempat label itu hadir; skor dari deteksi
    # per frame berkas yang sama, bukan ukuran baru.
    stats = {}
    for f in d.get("frame") or []:
        if not isinstance(f, dict) or not isinstance(f.get("objek"), list):
            continue
        per = stats.setdefault(f.get("shot"), {})
        for lab in {det.get("label") for det in f["objek"] if isinstance(det, dict)}:
            if lab is None:
                continue
            e = per.setdefault(lab, {"skor_maks": 0.0, "n_frame": 0})
            e["n_frame"] += 1
        for det in f["objek"]:
            if isinstance(det, dict) and isinstance(det.get("skor"), (int, float)):
                e = per.setdefault(det.get("label"), {"skor_maks": 0.0, "n_frame": 0})
                e["skor_maks"] = max(e["skor_maks"], det["skor"])
    return peta, pita_std, path, catatan_sha, stats

# ---------- penurunan ciri per shot acuan ----------

def kelas_kontras(rasio):
    if rasio is None:
        return None
    return "rendah" if rasio < 1.8 else ("sedang" if rasio <= 3.5 else "tinggi")

def transisi_masuk(v1, mulai):
    if mulai <= 0.01:
        return {"jenis": "awal_video", "keyakinan": None}
    dekat = [t for t in v1.get("transisi", []) if abs(t["t"] - mulai) <= 1.0]
    if not dekat:
        return {"jenis": None, "keyakinan": None,
                "catatan": "tidak ada batas terklasifikasi v1 dalam ±1 dtk dari awal shot"}
    t = max(dekat, key=lambda x: x.get("keyakinan") or 0)
    return {"jenis": t["jenis"], "keyakinan": t.get("keyakinan"),
            "sumber": t.get("detail", {}).get("sumber")}

CAVEAT_OBJEK = ("inventaris dari deteksi Grounding DINO pada frame contoh jatah DINO "
                "(bawaan 1 frame/shot, ukur_objek_latar.py): jumlah = cacah maksimum "
                "serentak dalam satu frame; porsi_layar = jumlah luas KOTAK deteksi "
                "(bukan masker — SAM 2 ditunda), kotak bertumpang tindih dihitung ganda "
                "sehingga porsi_layar BISA > 1. Satu kotak bisa membawa beberapa label "
                "dan konten render/UI memancing deteksi semu sepenuh frame — baca "
                "inventaris ini sebagai sinyal keberadaan + dominasi kasar, bukan "
                "tutupan layar eksak (uji V3, 2026-12-02).")

STATUS_KEDALAMAN = ("DESKRIPTIF — bukan gerbang lolos/gagal. Pita std mentah bersifat "
                    "sementara dan berlabel utang kalibrasi: skala std mentah adalah "
                    "keluaran model per frame dan ambang mentahnya belum dibakukan; "
                    "indikator datar TIDAK dipakai menilai kandidat (bukti uji V3: "
                    "hanya 1/15 frame grafis rinci terbaca datar — Depth Anything "
                    "menggambar relief semu pada grafis). std_ternormalisasi + "
                    "lapis_jelas sah sebagai pembanding relatif dalam satu video.")

def objek_wajib_dari_v3(v3, diagram=False, stats=None):
    """Bangun bidang objek_wajib dari entri shot objek-latar.json (None bila shot
    tidak punya entri V3). Entri V3 ada tetapi inventaris kosong -> daftar kosong
    (terukur: tidak ada objek yang lolos ambang deteksi), BUKAN null.

    SARINGAN DERAU (kalibrasi 2026-12-03): pada shot berpenanda diagram, label
    dari daftar derau bawaan (LABEL_DERAU) hanya masuk bila kepercayaannya
    tinggi (skor_maks >= SKOR_DERAU_MIN) DAN konsisten antar frame contoh
    (hadir di >= FRAME_DERAU_MIN frame DINO) menurut statistik per frame
    objek-latar; selain itu label dicatat di "label_disaring_derau", tidak
    dibuang diam-diam. Pada jatah bawaan 1 frame/shot syarat konsistensi tidak
    pernah terpenuhi — label derau pada grafis gugur semua (disengaja)."""
    if v3 is None:
        return None
    daftar, disaring = [], []
    for o in (v3.get("objek") or []):
        lab = o["label"]
        if diagram and lab in LABEL_DERAU:
            st = (stats or {}).get(lab) or {}
            if not (st.get("skor_maks", 0.0) >= SKOR_DERAU_MIN
                    and st.get("n_frame", 0) >= FRAME_DERAU_MIN):
                disaring.append(lab)
                continue
        daftar.append({"label": lab, "jumlah": o["jumlah"],
                       "porsi_layar": o["porsi_layar"]})
    hasil = {"sumber": "objek-latar.json (Lapis V3 — Grounding DINO tiny)",
             "daftar": daftar, "catatan": CAVEAT_OBJEK}
    if disaring:
        hasil["label_disaring_derau"] = disaring
    return hasil

def latar_dari_v3(v3, pita):
    """Bangun bidang latar dari entri shot objek-latar.json (None bila shot tidak
    punya entri V3): jenis Places365 (atau tidak_berlaku) + struktur kedalaman
    deskriptif. pita = pita std mentah per shot dari muat_objek_latar."""
    if v3 is None:
        return None
    lat = v3.get("latar") or {}
    teratas = lat.get("places365") or []
    ked = lat.get("kedalaman") or {}
    return {
        "jenis": teratas[0]["label"] if teratas else None,
        "jenis_skor": teratas[0]["skor"] if teratas else None,
        "places365_teratas": teratas,
        "tidak_berlaku": lat.get("tidak_berlaku"),
        "kedalaman": {
            "rerata_rentang": ked.get("rerata_rentang"),
            "rerata_std_ternormalisasi": ked.get("rerata_std_ternormalisasi"),
            "std_mentah_pita": pita,
            "datar": ked.get("datar"),
            "lapis_jelas": ked.get("lapis_jelas"),
            "status": STATUS_KEDALAMAN,
        },
        "sumber": "objek-latar.json (Lapis V3 — Places365 + Depth Anything V2 Small)",
    }

def ciri_shot(vd, shot_v1, v2_shot, v2_frames, prot, tol, v3=None, pita=None,
              stats=None):
    """Turunkan ciri_spesifikasi + bahan aturan dari satu shot acuan.
    v3/pita/stats: entri shot + pita std mentah + statistik label per frame dari
    objek-latar.json (Lapis K-penuh); tanpa ketiganya objek_wajib/latar/gerak
    tetap null (perilaku K-minimal)."""
    n = shot_v1["shot"]
    a2 = v2_shot or {}
    label_v2 = a2.get("teknik_dominan")
    label = label_v2
    sumber_label = "v2 (teknik dominan per shot)"
    if prot and prot.get("kelas_komposisi"):
        label = prot["kelas_komposisi"]
        sumber_label = "protokol V4 (koreksi/konfirmasi atas label v2)"
    skor = a2.get("skor_median")
    kontras = a2.get("rasio_kontras_median")
    kelas_cahaya = None
    if kontras is not None:
        # Kelembutan DICABUT dari kelas_cahaya (kalibrasi 2026-12-03, laporan
        # kalibrasi-v1v2.md): distribusi gradien_tepi pada 261 frame uji
        # jenuh di kelas "keras" pada SEMUA pilihan wilayah ukur (tertajam/seluruh
        # frame/sepertiga tengah — median 59-156 melawan ambang keras 25), karena
        # rata-rata gradien Sobel pada piksel tepi Canny mengukur kontras tepi yang
        # memang terdeteksi, bukan kelembutan tepi bayangan. Mengkalibrasi ulang
        # ambang dari distribusi itu hanya mengganti nama kuantil. Angka mentah
        # gradien_tepi tetap terbit di seksi v2 sebagai statistik kontras tepi;
        # ia tidak lagi menyamar sebagai ciri cahaya di brief_create.
        kelas_cahaya = f"kontras_{kelas_kontras(kontras)}"
    diagram = "diagram" in (shot_v1.get("penanda") or [])
    if prot:
        if prot.get("vonis_diagram") == "bukan_diagram":
            diagram = False
        elif prot.get("vonis_diagram") in ("diagram", "diagram_diegetik"):
            diagram = True
    ciri = {
        "transisi_masuk": transisi_masuk(vd["v1"], shot_v1["rentang"][0]),
        "palet_target": [p["hex"] for p in shot_v1["palet"][:3]],
        "palet_porsi": [p["porsi"] for p in shot_v1["palet"][:3]],
        "sat_rata": shot_v1["sat_rata"],
        "cerah_rata": shot_v1["cerah_rata"],
        "kelas_komposisi": label,
        "kelas_komposisi_v2": label_v2,
        "sumber_kelas_komposisi": sumber_label if label else None,
        "skor_komposisi": skor,
        "skor_komposisi_min": (max(0, skor - tol["skor_komposisi_min_delta"])
                               if skor is not None else None),
        "kelas_cahaya": kelas_cahaya,
        "rasio_kontras": kontras,
        "suhu_warna": a2.get("suhu_dominan"),
        "tekstur": {"tajam": shot_v1["tajam"], "blok_datar_pct": shot_v1["blok_datar_pct"],
                    "kepadatan_tepi": shot_v1["kepadatan_tepi"], "entropi": shot_v1["entropi"],
                    "noise_sigma": shot_v1["noise_sigma"]},
        "penanda_diagram": diagram,
        "kelas_frame": (prot or {}).get("kelas_frame"),
        "jenis_diagram": (prot or {}).get("jenis_diagram"),
        "durasi_dtk": round(shot_v1["rentang"][1] - shot_v1["rentang"][0], 2),
        "rentang": shot_v1["rentang"],
        "skala_shot": None,
        "objek_wajib": objek_wajib_dari_v3(v3, diagram=diagram, stats=stats),
        "latar": latar_dari_v3(v3, pita),
        "gerak": (v3.get("gerak") if isinstance(v3, dict) else None),
    }
    # variasi label frame v2 di dalam shot (proksi isi terbangun/bergerak parametrik)
    labels = [f["teknik_terdekat"] for f in v2_frames]
    ciri["_label_frame_beda"] = len(set(labels)) >= 2
    return ciri

# ---------- tabel aturan keputusan (urutan = prioritas; cerminkan references/visual-dalam.md) ----------

def putuskan(ciri, prot):
    """Mengembalikan (jalur, alasan, id_aturan). Alasan WAJIB menunjuk ciri pemicunya."""
    t = ciri["tekstur"]
    kf = (ciri.get("kelas_frame") or "").lower()
    # A0 — vonis kelas frame protokol (bacaan mata terjangkar; mengalahkan penanda mentah)
    if prot:
        if "dokumen" in kf:
            return ("ARSIP-STILL",
                    "kelas frame protokol = dokumen: pola dokumen arsip yang memang still — "
                    "dicari berkas arsipnya, bukan dibuat ulang", "A0-dokumen")
        if "ui" in kf or "tangkapan" in kf:
            return ("GENERATE AI",
                    "kelas frame protokol = tangkapan UI spesifik: bukan arsip dan bukan stok — "
                    "direkreasi sebagai shot generate", "A0-ui")
        if "diegetik" in kf or (prot.get("vonis_diagram") == "diagram_diegetik"):
            return ("GENERATE AI",
                    "diagram berada DI DALAM adegan (diegetik): polanya adegan rekonstruksi "
                    "dengan layar, bukan grafik lepas — jalur generate", "A0-diegetik")
        if "kartu" in kf:
            return ("BUAT prosedural",
                    "kelas frame protokol = kartu grafik: kartu datar berteks dibuat prosedural "
                    "mengikuti sistem kartu acuan", "A0-kartu")
    # A1 — frame nyaris kosong / transisi
    if t["tajam"] == 0 and t["entropi"] <= 0.1:
        return ("BUAT prosedural",
                "frame contoh nyaris kosong (ketajaman 0, entropi ≈ 0): pola kartu hitam/transisi — "
                "tidak ada isi yang bisa dicari", "A1-kosong")
    # Veto penanda diagram oleh bukti foto (kalibrasi 2026-12-03): penanda v1
    # positif-palsu pada foto berstruktur tepi kuat (entropi tinggi) — grain
    # sensor (noise_sigma) adalah bukti tekstur foto yang tidak dimiliki
    # render/grafik bersih. Penanda diveto -> shot dinilai sebagai foto di
    # A3/A5, bukan adegan diegetik di A2. (Vonis protokol V4 sudah lebih dulu
    # diterapkan pada ciri.penanda_diagram di ciri_shot.)
    diagram = ciri["penanda_diagram"]
    veto_diagram = False
    if (diagram and t["entropi"] >= ENTROPI_ADEGAN_DIAGRAM_MIN
            and t["noise_sigma"] >= NOISE_FOTO_MIN):
        diagram = False
        veto_diagram = True
    # A2 — diagram/grafik (penanda v1 sesudah koreksi protokol + veto bukti foto)
    if diagram:
        if t["entropi"] >= ENTROPI_ADEGAN_DIAGRAM_MIN and t["blok_datar_pct"] < DATAR_ADEGAN_DIAGRAM_MAKS:
            return ("GENERATE AI",
                    f"penanda diagram aktif tetapi entropi tinggi ({t['entropi']}) dan blok datar "
                    f"{t['blok_datar_pct']}% < {DATAR_ADEGAN_DIAGRAM_MAKS:.0f}%: cirinya adegan render "
                    "dengan layar/grafik diegetik, bukan grafik datar lepas — jalur generate", "A2-adegan")
        if (DURASI_ANIMATE_MIN <= ciri["durasi_dtk"] <= DURASI_ANIMATE_MAKS
                and ciri["_label_frame_beda"] and t["entropi"] < ENTROPI_ADEGAN_DIAGRAM_MIN
                and t["blok_datar_pct"] >= DATAR_ANIMATE_MIN):
            return ("ANIMATE kode",
                    f"diagram datar (blok datar {t['blok_datar_pct']}%) selama "
                    f"{ciri['durasi_dtk']} dtk dengan label frame yang berubah di dalam shot: "
                    "pola grafik terbangun parametrik — dianimasikan dengan kode mengikuti "
                    "karakter acuan", "A2-animate")
        return ("BUAT prosedural",
                f"penanda diagram v1 aktif (blok datar {t['blok_datar_pct']}%, kepadatan tepi "
                f"{t['kepadatan_tepi']}): diagram/peta/bagan berkarakter datar sederhana — "
                "dibuat prosedural mengikuti karakter terukurnya", "A2-diagram")
    # A3 — render 3D spesifik (desaturasi + permukaan SANGAT datar ATAU render
    # lembut; ambang permukaan dikalibrasi ulang 2026-12-03 — lihat konstanta)
    if (ciri["sat_rata"] <= SAT_RENDER_MAKS and t["entropi"] >= ENTROPI_RENDER_MIN
            and (t["blok_datar_pct"] >= DATAR_RENDER_MIN or t["tajam"] <= TAJAM_RENDER_MAKS)):
        pemicu = (f"blok datar {t['blok_datar_pct']}%" if t["blok_datar_pct"] >= DATAR_RENDER_MIN
                  else f"ketajaman rendah {t['tajam']:.0f}")
        return ("GENERATE AI",
                f"ciri render: saturasi {ciri['sat_rata']} (≤ {SAT_RENDER_MAKS:.0f}), entropi "
                f"{t['entropi']}, {pemicu}: pola rekonstruksi/animasi spesifik yang tidak ada "
                "arsipnya — jalur generate", "A3-render")
    # A4 — kartu/grafis datar yang luput dari penanda diagram
    if (t["blok_datar_pct"] >= DATAR_KARTU_MIN and t["entropi"] < ENTROPI_KARTU_MAKS
            and t["kepadatan_tepi"] < TEPI_KARTU_MAKS):
        return ("BUAT prosedural",
                f"blok datar {t['blok_datar_pct']}% dengan entropi {t['entropi']} dan tepi "
                f"{t['kepadatan_tepi']}: kartu/grafik vektor datar (penanda diagram luput) — "
                "dibuat prosedural", "A4-kartu-datar")
    # A5 — fotografis: tekstur foto kaya tepi. ARSIP dipicu kelas isi +
    # presentasi (kalibrasi 2026-12-03), BUKAN durasi: syarat lama >= 20 dtk
    # membuat kelas mati struktural pada tata bahasa shot pendek (shot
    # terpanjang himpunan uji buta 7,71 dtk; 0/17 label ARSIP terjangkau).
    # Presentasi still terbaca dari bidang gerak Lapis V3 (objek-latar):
    # residu kecil + rasio residu/mentah kecil = gerak antar frame contoh
    # nyaris seluruhnya gerak kamera global atas foto yang ditahan. Tanpa
    # data gerak (K-minimal) ARSIP tidak diputuskan di cabang ini.
    if t["kepadatan_tepi"] >= TEPI_FOTO_MIN:
        g = ciri.get("gerak") or {}
        if (isinstance(g.get("residu"), (int, float))
                and isinstance(g.get("rasio"), (int, float))
                and g["residu"] <= RESIDU_STILL_MAKS
                and g["rasio"] <= RASIO_GERAK_GLOBAL_MAKS):
            return ("ARSIP-STILL",
                    f"kepadatan tepi {t['kepadatan_tepi']} (fotografis) dan gerak "
                    f"antar frame contoh nyaris seluruhnya gerak kamera global "
                    f"(residu {g['residu']}, rasio {g['rasio']}): pola foto/still "
                    "yang ditahan sebagai presentasi — dicari berkas "
                    "arsip/still-nya", "A5-arsip")
        alasan_cari = (f"kepadatan tepi {t['kepadatan_tepi']} (tekstur fotografis): "
                       "pola generik yang bisa dipenuhi stok/arsip bergerak")
        if veto_diagram:
            alasan_cari += (f"; penanda diagram diveto oleh bukti foto "
                            f"(noise_sigma {t['noise_sigma']} >= {NOISE_FOTO_MIN})")
        return ("CARI", alasan_cari, "A5-cari")
    # A6 — bawaan (perbaikan T4): "tidak tahu" TIDAK lagi diterjemahkan menjadi CARI.
    # Akurasi A6-bawaan lama 1/10 di produksi (9 grafis jatuh ke CARI) — vonis jatuh ke
    # BELUM-PUTUS: wajib catatan protokol V4 sebelum manusia memutuskan di G-FOOTAGE.
    return ("BELUM-PUTUS",
            "tidak ada ciri create yang menonjol pada angka v1/v2 shot ini: pola generik "
            "tanpa pemicu aturan positif — rute TIDAK diputuskan di lapis ini; wajib "
            "catatan protokol V4 (bacaan mata terjangkar atas shot ini) sebelum manusia "
            "memutuskan jalur sumbernya di G-FOOTAGE", "A6-belum-putus")

def buat_brief(ciri, jalur, pola_label):
    ringkas = (f"{jalur} mengikuti pola {pola_label}: palet target "
               f"{', '.join(ciri['palet_target'])} (sat {ciri['sat_rata']}, cerah "
               f"{ciri['cerah_rata']}), komposisi {ciri['kelas_komposisi']}, "
               f"cahaya {ciri['kelas_cahaya']}, transisi masuk "
               f"{ciri['transisi_masuk'].get('jenis')}, durasi ±{ciri['durasi_dtk']} dtk.")
    brief = {"ringkasan": ringkas,
             "palet_target": ciri["palet_target"],
             "kelas_komposisi": ciri["kelas_komposisi"],
             "kelas_cahaya": ciri["kelas_cahaya"],
             "transisi_masuk": ciri["transisi_masuk"].get("jenis"),
             "durasi_target_dtk": ciri["durasi_dtk"],
             "skala_shot": None}
    ow = ciri.get("objek_wajib")
    if isinstance(ow, dict):
        brief["objek_wajib"] = [o["label"] for o in ow["daftar"]]
    lat = ciri.get("latar")
    if isinstance(lat, dict):
        brief["latar_jenis"] = lat["jenis"]
        brief["latar_tidak_berlaku"] = lat["tidak_berlaku"]
    if isinstance(ow, dict) or isinstance(lat, dict):
        brief["catatan"] = ("objek/latar dari V3 (K-penuh). skala_shot satu-satunya bidang "
                            "yang masih null: pengisinya (kandidat model skala shot) antre "
                            "di paket V5-d; framing wajah tidak tersedia di lintasan ini — "
                            "tidak dikarang.")
    else:
        brief["catatan"] = ("skala/objek/latar menunggu V3 (K-penuh); brief ini hanya "
                            "dari v1+v2 [T]")
    return brief

def entri_spesifikasi(shot_produksi, pola_label, ciri, tol, prot, klaim=None):
    jalur, alasan, aturan = putuskan(ciri, prot)
    ciri_keluar = {k: v for k, v in ciri.items() if not k.startswith("_")}
    return {
        "shot_produksi": shot_produksi,
        "pola_acuan": pola_label,
        "klaim_narasi": klaim,
        "ciri_spesifikasi": ciri_keluar,
        "jalur_rekomendasi": jalur,
        "alasan": alasan,
        "aturan": aturan,
        "toleransi": {"jarak_palet_maks": tol["jarak_palet_maks"],
                      "sat_toleransi_pct": tol["sat_toleransi_pct"],
                      "cerah_toleransi_pct": tol["cerah_toleransi_pct"],
                      "sat_lantai_absolut": tol["sat_lantai_absolut"],
                      "cerah_lantai_absolut": tol["cerah_lantai_absolut"],
                      "jangkar_jarak_palet_maks": tol["jangkar_jarak_palet_maks"],
                      "jangkar_faktor_sebar": tol["jangkar_faktor_sebar"],
                      "komposisi_harus": tol["komposisi_harus"]},
        "brief_create": buat_brief(ciri, jalur, pola_label) if jalur in JALUR_CREATE else None,
        "toleransi_status": STEMPEL_TOLERANSI,
        "aturan_status": STEMPEL_ATURAN,
    }

# ---------- pencocokan pola untuk mode produksi ----------

KATA_DIAGRAM = ("peta", "diagram", "bagan", "grafik", "kartu", "garis waktu", "denah", "tabel", "chart")
KATA_FOTO = ("foto", "lukisan", "potret", "satelit", "gambar")
KATA_DOKUMEN = ("dokumen", "arsip", "manuskrip", "halaman", "surat", "daftar kata")
KATA_ANIMASI = ("animasi", "bergerak", "tumbuh", "berjalan", "animasi", "parametrik")

def skor_pola(teks, ciri):
    skor = 0.0
    t = ciri["tekstur"]
    if any(k in teks for k in KATA_DIAGRAM) and ciri["penanda_diagram"]:
        skor += 3
        jenis = (ciri.get("jenis_diagram") or "").lower()
        if jenis and any(k in teks for k in KATA_DIAGRAM if k in jenis):
            skor += 2  # jenis diagram protokol menyebut kata yang sama (mis. "peta")
    if any(k in teks for k in KATA_FOTO + KATA_DOKUMEN):
        if t["kepadatan_tepi"] >= TEPI_FOTO_MIN or (t["entropi"] >= 7.0 and t["tajam"] >= 3000):
            skor += 3 + t["kepadatan_tepi"]  # seri dipecah kepadatan tepi (tekstur foto terkuat)
    if any(k in teks for k in KATA_DOKUMEN) and "dokumen" in (ciri.get("kelas_frame") or "").lower():
        skor += 4  # kelas dokumen protokol adalah sinyal terkuat untuk niat dokumen/arsip
    return skor

def pilih_pola(teks, semua_ciri):
    """semua_ciri: list (nomor_shot, ciri). Mengembalikan nomor shot pola."""
    dinilai = [(skor_pola(teks, c), n) for n, c in semua_ciri]
    maks = max(s for s, _ in dinilai)
    if maks > 0:
        return min(n for s, n in dinilai if s == maks)
    # tanpa kata kunci cocok: pola generik = shot dengan skor komposisi median
    terurut = sorted(semua_ciri, key=lambda nc: (nc[1]["skor_komposisi"] is None,
                                                 nc[1]["skor_komposisi"] or 0))
    return terurut[len(terurut) // 2][0]

# ---------- mode cek kandidat ----------

def komposisi_setara(target, kandidat):
    if target is None or kandidat is None:
        return None
    if target == kandidat or target == "campuran":
        return True
    return any(target in g and kandidat in g for g in SETARA)

def cek_objek_kandidat(a, e, nomor_shot_kandidat):
    """Cek kehadiran objek wajib spesifikasi pada inventaris objek kandidat (V3).

    Mengembalikan (periksa_tambahan, ringkasan). Tiga keadaan:
    - spesifikasi tanpa objek_wajib -> tidak berlaku (bukan kegagalan, bukan lolos);
    - data objek kandidat tidak ada / inventarisnya null -> DILEWATI, dicatat
      dilewati (BUKAN dianggap lolos), tanpa entri periksa;
    - data ada -> satu entri periksa per objek wajib; yang hilang ber-lolos False
      dan disebut namanya di alasan_gagal oleh pemanggil."""
    ow = e["ciri_spesifikasi"].get("objek_wajib")
    if not isinstance(ow, dict) or not ow.get("daftar"):
        return [], {"status": "tidak_berlaku",
                    "catatan": "entri spesifikasi ini tidak memuat objek_wajib "
                               "(spesifikasi K-minimal atau shot tanpa data V3) — "
                               "tidak ada cek objek untuk shot ini"}
    if a.objek_latar:
        path = a.objek_latar
        if not os.path.exists(path):
            gagal(f"objek-latar.json kandidat yang disebut eksplisit tidak ditemukan: {path}")
    else:
        path = os.path.join(os.path.dirname(os.path.abspath(a.cek)), "objek-latar.json")
        if not os.path.exists(path):
            return [], {"status": "dilewati",
                        "catatan": "objek-latar.json kandidat tidak ada di folder "
                                   "kandidat — cek objek DILEWATI (bukan dianggap lolos); "
                                   "jalankan ukur_objek_latar.py pada kandidat untuk "
                                   "mengaktifkannya"}
    peta, _pita, _sumber, _catatan_sha, _stats = muat_objek_latar(path, a.cek, sebutan="kandidat")
    entri_k = peta.get(nomor_shot_kandidat) if peta else None
    if entri_k is None and peta:
        entri_k = peta[sorted(peta)[0]]
    inv = (entri_k or {}).get("objek")
    if not inv:
        return [], {"status": "dilewati", "sumber": path,
                    "catatan": "entri shot kandidat di objek-latar.json tidak memuat "
                               "inventaris objek (objek null/kosong — frame tidak "
                               "termasuk jatah DINO atau tak ada deteksi) — cek objek "
                               "DILEWATI (bukan dianggap lolos)"}
    label_k = {o["label"] for o in inv}
    periksa, hilang = [], []
    for o in ow["daftar"]:
        hadir = o["label"] in label_k
        periksa.append({"ciri": f"objek_wajib:{o['label']}",
                        "target": {"jumlah": o["jumlah"], "porsi_layar": o["porsi_layar"]},
                        "kandidat": "hadir" if hadir else "tidak hadir",
                        "selisih": None,
                        "ambang": "objek wajib hadir pada inventaris objek kandidat (V3)",
                        "lolos": hadir})
        if not hadir:
            hilang.append(o["label"])
    ringkasan_objek = {"status": "dijalankan", "sumber": path,
                       "inventaris_kandidat": sorted(label_k), "objek_hilang": hilang}
    if _catatan_sha:
        ringkasan_objek["catatan_sha"] = _catatan_sha
    return periksa, ringkasan_objek

def mode_cek(a):
    spec = muat_json(a.spec, "berkas spesifikasi")
    entri = [e for e in spec.get("spesifikasi", []) if e.get("shot_produksi") == a.untuk]
    if not entri:
        gagal(f"shot {a.untuk!r} tidak ada di spesifikasi {a.spec} "
              f"(ada: {[e.get('shot_produksi') for e in spec.get('spesifikasi', [])][:20]})")
    e = entri[0]
    if e["jalur_rekomendasi"] in JALUR_CREATE:
        hasil = {"shot_produksi": a.untuk, "jalur_rekomendasi": e["jalur_rekomendasi"],
                 "vonis": "TIDAK BERLAKU",
                 "catatan": "jalur shot ini create — tidak ada kandidat footage untuk dicek; "
                            "yang berlaku brief_create-nya"}
        keluarkan(hasil, a.out)
        return
    if e["jalur_rekomendasi"] == "BELUM-PUTUS":
        hasil = {"shot_produksi": a.untuk, "jalur_rekomendasi": "BELUM-PUTUS",
                 "vonis": "TIDAK BERLAKU",
                 "catatan": "jalur shot ini BELUM-PUTUS (aturan A6-belum-putus): rute sumber "
                            "belum diputuskan — wajib catatan protokol V4 atas shot ini dan "
                            "keputusan manusia di G-FOOTAGE sebelum kandidat footage dinilai",
                 "toleransi_status": STEMPEL_TOLERANSI,
                 "aturan_status": STEMPEL_ATURAN}
        keluarkan(hasil, a.out)
        return
    vd = ambil_visual_dalam(a.cek)
    kv1 = vd["v1"]["shot"][0]
    kv2 = (vd["v2"].get("shot") or [{}])[0]
    c = e["ciri_spesifikasi"]; tol = e["toleransi"]
    # (a) kedalaman contoh kandidat WAJIB sama dengan kedalaman acuan spesifikasi (T5):
    # angka dari kedalaman berbeda tidak terbandingkan (label komposisi + rerata bergeser).
    ked_ref = (spec.get("sumber_acuan") or {}).get("kedalaman_acuan")
    ked_kand = vd.get("kedalaman")
    info_kedalaman = {"acuan": ked_ref, "kandidat": ked_kand}
    if ked_ref and ked_kand and ked_ref != ked_kand:
        pesan = (f"kedalaman contoh kandidat ({ked_kand}) != kedalaman acuan spesifikasi "
                 f"({ked_ref}) — kandidat dan acuan wajib diukur pada kedalaman yang sama; "
                 f"ukur ulang kandidat dengan --kedalaman {ked_ref} (perbaikan T5)")
        hasil = {"shot_produksi": a.untuk, "pola_acuan": e["pola_acuan"],
                 "jalur_rekomendasi": e["jalur_rekomendasi"],
                 "kandidat_visual_json": a.cek, "vonis": "DITOLAK",
                 "kedalaman": info_kedalaman, "alasan_gagal": [pesan],
                 "toleransi_status": STEMPEL_TOLERANSI,
                 "aturan_status": STEMPEL_ATURAN}
        keluarkan(hasil, a.out)
        gagal(pesan)
    if not ked_ref or not ked_kand:
        info_kedalaman["catatan"] = ("kedalaman acuan/kandidat tidak tercatat di salah satu "
                                     "berkas — pemeriksaan kesamaan kedalaman dilewati, dicatat")
    # target nilai: ciri shot pola (bawaan) atau jangkar nada video acuan (--target jangkar)
    mode_target = getattr(a, "target", "shot") or "shot"
    jangkar = None
    if mode_target == "jangkar":
        path_ref = (spec.get("sumber_acuan") or {}).get("visual_json")
        if not path_ref or not os.path.exists(path_ref):
            gagal(f"--target jangkar butuh visual.json acuan dari spesifikasi "
                  f"(sumber_acuan.visual_json = {path_ref!r}) — berkas tidak ditemukan; "
                  "terbitkan ulang spesifikasi atau pakai --target shot")
        vd_ref = ambil_visual_dalam(path_ref)
        shots_ref = vd_ref["v1"]["shot"]
        def median(vals):
            vals = sorted(v for v in vals if v is not None)
            if not vals:
                return None
            m = len(vals) // 2
            return vals[m] if len(vals) % 2 else (vals[m - 1] + vals[m]) / 2.0
        def persentil(vals, q):
            vals = sorted(v for v in vals if v is not None)
            if not vals:
                return None
            pos = q * (len(vals) - 1); lo = int(pos); hi = min(lo + 1, len(vals) - 1)
            return vals[lo] + (vals[hi] - vals[lo]) * (pos - lo)
        def iqr(vals):
            q1, q3 = persentil(vals, 0.25), persentil(vals, 0.75)
            return None if q1 is None or q3 is None else q3 - q1
        # palet jangkar = SELURUH warna agregat terekam (top-5 kmeans), bukan
        # top-3: top-3 hanya mencakup 77,5% piksel video acuan uji kalibrasi —
        # warna ke-4/5 adalah palet video itu sendiri (kalibrasi 2026-12-03).
        palet_j = [p["hex"] for p in (vd_ref["v1"].get("agregat", {}).get("palet") or [])[:5]]
        if not palet_j:
            gagal("visual.json acuan tidak punya palet agregat — --target jangkar tidak bisa dihitung")
        jangkar = {"palet": palet_j,
                   "sat_median": median([s["sat_rata"] for s in shots_ref]),
                   "cerah_median": median([s["cerah_rata"] for s in shots_ref]),
                   "sat_iqr": iqr([s["sat_rata"] for s in shots_ref]),
                   "cerah_iqr": iqr([s["cerah_rata"] for s in shots_ref]),
                   "faktor_sebar": tol.get("jangkar_faktor_sebar",
                                           TOLERANSI_BAWAAN["jangkar_faktor_sebar"]),
                   "jarak_palet_maks": tol.get("jangkar_jarak_palet_maks",
                                               TOLERANSI_BAWAAN["jangkar_jarak_palet_maks"]),
                   "sumber": path_ref}
        target_palet = palet_j
        target_sat = jangkar["sat_median"]; target_cerah = jangkar["cerah_median"]
    else:
        target_palet = c["palet_target"]; target_sat = c["sat_rata"]; target_cerah = c["cerah_rata"]
    periksa = []
    # palet: ΔE76 warna dominan kandidat ke warna target terdekat; mode jangkar
    # memakai capnya sendiri (targetnya keluarga warna satu video, top-5 agregat)
    cap_palet = jangkar["jarak_palet_maks"] if jangkar else tol["jarak_palet_maks"]
    dom_k = kv1["palet"][0]["hex"]
    jarak = min(delta_e76(dom_k, h) for h in target_palet)
    periksa.append({"ciri": "jarak_palet", "target": target_palet, "kandidat": dom_k,
                    "selisih": round(jarak, 2), "ambang": cap_palet,
                    "gerbang": True,
                    "lolos": jarak <= cap_palet})
    # sat/cerah: ambang = maks(pita relatif, lantai absolut [T]) — perbaikan T5;
    # mode jangkar menambah suku sebaran: faktor_sebar x IQR ciri itu antar shot
    # acuan (kalibrasi 2026-12-03 — pita ±20% dari SATU median terlalu sempit
    # untuk video yang nada shot-shotnya sendiri menyebar lebar/bimodal)
    lantai = {"sat_rata": tol.get("sat_lantai_absolut", TOLERANSI_BAWAAN["sat_lantai_absolut"]),
              "cerah_rata": tol.get("cerah_lantai_absolut", TOLERANSI_BAWAAN["cerah_lantai_absolut"])}
    sebar = {"sat_rata": None, "cerah_rata": None}
    if jangkar:
        for kunci, iq in (("sat_rata", jangkar["sat_iqr"]), ("cerah_rata", jangkar["cerah_iqr"])):
            if iq is not None:
                sebar[kunci] = jangkar["faktor_sebar"] * iq
    nilai_target = {"sat_rata": target_sat, "cerah_rata": target_cerah}
    for ciri_nama, kunci_tol in (("sat_rata", "sat_toleransi_pct"), ("cerah_rata", "cerah_toleransi_pct")):
        target = nilai_target[ciri_nama]; kand = kv1[ciri_nama]
        relatif = abs(target) * tol[kunci_tol] / 100.0
        batas = max(relatif, lantai[ciri_nama])
        if sebar[ciri_nama] is not None:
            batas = max(batas, sebar[ciri_nama])
        entri_periksa = {"ciri": ciri_nama, "target": target, "kandidat": kand,
                        "selisih": round(abs(kand - target), 2),
                        "ambang": round(batas, 2), "ambang_relatif": round(relatif, 2),
                        "lantai_absolut": lantai[ciri_nama], "gerbang": True,
                        "lolos": abs(kand - target) <= batas}
        if sebar[ciri_nama] is not None:
            entri_periksa["ambang_sebar"] = round(sebar[ciri_nama], 2)
        periksa.append(entri_periksa)
    # kelas komposisi: PERINGATAN, bukan gerbang (perbaikan T5 — label berayun antar
    # kedalaman ukur; di produksi berkas identik pernah GAGAL oleh ciri ini)
    peringatan = []
    if mode_target == "jangkar":
        periksa.append({"ciri": "kelas_komposisi", "target": None,
                        "kandidat": kv2.get("teknik_dominan"), "selisih": None,
                        "ambang": "tidak dinilai pada mode --target jangkar (jangkar hanya "
                                  "menambatkan nada: palet/sat/cerah)",
                        "gerbang": False, "lolos": None})
    else:
        setara = komposisi_setara(c["kelas_komposisi"], kv2.get("teknik_dominan"))
        periksa.append({"ciri": "kelas_komposisi", "target": c["kelas_komposisi"],
                        "kandidat": kv2.get("teknik_dominan"), "selisih": None,
                        "ambang": tol["komposisi_harus"], "gerbang": False,
                        "lolos": bool(setara) if setara is not None else None})
        if setara is not True:
            peringatan.append(
                f"kelas komposisi kandidat ({kv2.get('teknik_dominan')}) tidak sama/setara "
                f"dengan target ({c['kelas_komposisi']}) — sejak perbaikan T5 ini PERINGATAN, "
                "bukan kegagalan: label komposisi berayun antar kedalaman ukur")
    # cek objek wajib (K-penuh): hanya berjalan bila spesifikasi memuat objek_wajib
    # DAN data objek kandidat tersedia; selain itu tercatat dilewati/tidak berlaku.
    tambahan, ringkasan_objek = cek_objek_kandidat(a, e, kv1["shot"])
    periksa.extend(tambahan)
    gagal_ciri = [p["ciri"] for p in periksa if p.get("gerbang", True) and p["lolos"] is False]
    alasan = []
    for g in gagal_ciri:
        if g.startswith("objek_wajib:"):
            alasan.append(f"objek wajib '{g.split(':', 1)[1]}' tidak hadir pada "
                          "inventaris objek kandidat — kandidat kehilangan objek "
                          "yang diwajibkan pola acuan")
        else:
            alasan.append(f"ciri {g} meleset dari ambang terukur (lihat periksa)")
    hasil = {"shot_produksi": a.untuk, "pola_acuan": e["pola_acuan"],
             "jalur_rekomendasi": e["jalur_rekomendasi"],
             "kandidat_visual_json": a.cek,
             "mode_target": mode_target,
             "kedalaman": info_kedalaman,
             "vonis": "LOLOS" if not gagal_ciri else "GAGAL",
             "periksa": periksa,
             "peringatan": peringatan,
             "cek_objek": ringkasan_objek,
             "alasan_gagal": alasan,
             "toleransi_status": STEMPEL_TOLERANSI,
             "aturan_status": STEMPEL_ATURAN}
    if jangkar:
        hasil["jangkar"] = jangkar
    keluarkan(hasil, a.out)

def keluarkan(hasil, out):
    teks = json.dumps(hasil, ensure_ascii=False, indent=2)
    if out:
        with open(out, "w") as f:
            f.write(teks + "\n")
        print(f"tertulis: {out}")
    else:
        print(teks)

# ---------- mode buat ----------

def mode_buat(a):
    vd = ambil_visual_dalam(a.visual_json)
    tol, sumber_tol = muat_toleransi(a.toleransi)
    protokol, sumber_prot = muat_protokol(a.protokol)
    teks_shot, sumber_teks = muat_teks_shot(a.teks_shot)
    peta_v3, pita_v3, sumber_v3, catatan_sha_v3, stats_v3 = muat_objek_latar(a.objek_latar, a.visual_json)
    v2_shot = {s["shot"]: s for s in vd["v2"].get("shot", [])}
    v2_frame = {}
    for f in vd["v2"].get("frame", []):
        v2_frame.setdefault(f["shot"], []).append(f)
    judul = a.judul or os.path.basename(os.path.dirname(os.path.abspath(a.visual_json))) or "acuan"
    semua = []
    for s in vd["v1"]["shot"]:
        n = s["shot"]
        c = ciri_shot(vd, s, v2_shot.get(n), v2_frame.get(n, []), protokol.get(n), tol,
                      v3=(peta_v3 or {}).get(n), pita=pita_v3.get(n),
                      stats=(stats_v3 or {}).get(n))
        semua.append((n, c, s))
    peta = {n: c for n, c, _ in semua}
    entri = []
    if a.shot:
        if not os.path.exists(a.shot):
            gagal(f"daftar shot produksi tidak ditemukan: {a.shot}")
        with open(a.shot, newline="") as f:
            baris = list(csv.DictReader(f))
        if not baris:
            gagal(f"daftar shot produksi kosong: {a.shot}")
        for b in baris:
            sid = (b.get("id") or "").strip()
            if not sid:
                gagal("setiap baris daftar shot wajib punya kolom 'id'")
            pola_ref = (b.get("pola_acuan") or "").strip()
            if pola_ref:
                try:
                    n_pola = int(pola_ref)
                except ValueError:
                    gagal(f"pola_acuan baris {sid} bukan nomor shot: {pola_ref!r}")
                if n_pola not in peta:
                    gagal(f"pola_acuan baris {sid} = shot {n_pola} tidak ada di visual.json acuan")
                cara = "disebut eksplisit di daftar shot"
            else:
                teks = ((b.get("deskripsi") or "") + " " + (b.get("niat_visual") or "")).lower()
                if not teks.strip():
                    gagal(f"baris {sid} tanpa pola_acuan wajib punya deskripsi/niat_visual untuk dicocokkan")
                n_pola = pilih_pola(teks, [(n, c) for n, c, _ in semua])
                cara = "pencocokan kata kunci [T] dari deskripsi/niat"
            c = peta[n_pola]
            rentang = next(s["rentang"] for n2, _, s in semua if n2 == n_pola)
            label = f"shot {n_pola} ({judul}, {rentang[0]:.1f}–{rentang[1]:.1f} dtk)"
            klaim = teks_shot.get(sid) or teks_shot.get(str(n_pola))
            e = entri_spesifikasi(sid, label, c, tol, protokol.get(n_pola), klaim=klaim)
            e["pencocokan_pola"] = cara
            # niat gerak parametrik dari naskah menimpa BUAT -> ANIMATE (aturan produksi, dicatat)
            teks = ((b.get("deskripsi") or "") + " " + (b.get("niat_visual") or "")).lower()
            if e["jalur_rekomendasi"] == "BUAT prosedural" and any(k in teks for k in KATA_ANIMASI):
                e["jalur_rekomendasi"] = "ANIMATE kode"
                e["alasan"] += " Niat visual naskah meminta gerak parametrik — jalur dinaikkan " \
                               "dari BUAT prosedural ke ANIMATE kode."
                e["aturan"] += "+niat-animasi"
                e["brief_create"] = buat_brief(c, "ANIMATE kode", label)
            entri.append(e)
    else:
        for n, c, s in semua:
            label = f"shot {n} ({judul}, {s['rentang'][0]:.1f}–{s['rentang'][1]:.1f} dtk)"
            klaim = teks_shot.get(f"S{n:02d}") or teks_shot.get(str(n))
            entri.append(entri_spesifikasi(f"S{n:02d}", label, c, tol, protokol.get(n),
                                           klaim=klaim))
    if sumber_v3:
        tanpa_v3 = [n for n, _c, _s in semua if n not in peta_v3]
        catatan = [
            "Lapis K-penuh: objek_wajib + latar TERISI dari objek-latar.json Lapis V3 "
            f"({sumber_v3}) — inventaris objek Grounding DINO + jenis latar Places365 + "
            "struktur kedalaman Depth Anything (deskriptif, bukan gerbang; indikator "
            "datar berutang kalibrasi — lihat status pada bidang latar.kedalaman).",
            "skala_shot adalah satu-satunya bidang yang masih null: pengisinya (kandidat "
            "model skala shot aslakey/shot_scale) antre di paket V5-d dan framing wajah "
            "tidak tersedia di lintasan ini — tidak dikarang.",
        ]
        if tanpa_v3:
            catatan.append(f"{len(tanpa_v3)} shot acuan tidak punya entri di "
                           f"objek-latar.json (shot {tanpa_v3[:10]}) — objek_wajib/latar "
                           "shot itu tetap null, bukan dikarang.")
        if catatan_sha_v3:
            catatan.append(catatan_sha_v3 + f" (objek-latar: {sumber_v3})")
    else:
        catatan = [
            "Lapis K-minimal: spesifikasi hanya dari v1+v2 — objek_wajib, latar, dan "
            "skala_shot bernilai null (menunggu jalan ukur_objek_latar.py / K-penuh), "
            "bukan dikarang.",
        ]
    catatan.append(f"Toleransi dari {sumber_tol}; angka toleransi baku kerja — "
                   "diratifikasi Owner 2026-12-02 (keputusan D3), tetap dapat direvisi.")
    if sumber_teks:
        terisi_klaim = sum(1 for e in entri if e.get("klaim_narasi"))
        catatan.append(f"klaim_narasi terisi dari berkas teks shot ({sumber_teks}) pada "
                       f"{terisi_klaim}/{len(entri)} entri; entri lain null. Klaim adalah "
                       "teks manusia untuk gerbang relevansi G-FOOTAGE (footage-finder) — "
                       "lapis ini tidak menilai kecocokan klaim dengan gambar (T3).")
    if sumber_prot:
        catatan.append(f"Catatan protokol V4 dipakai dari: {sumber_prot} — kelas komposisi "
                       "protokol mengalahkan label v2 pada shot yang tercatat.")
    else:
        catatan.append("Tanpa catatan protokol V4: kelas komposisi = label v2 mentah dan "
                       "penanda diagram = vonis v1 (keduanya punya salah kenal yang dikenal — "
                       "lihat uji V2/V4).")
    hasil = {
        "lapis": "K-penuh" if sumber_v3 else "K-minimal",
        "versi_skill": versi_skill(),
        "toleransi_status": STEMPEL_TOLERANSI,
        "aturan_status": STEMPEL_ATURAN,
        "sumber_acuan": {"visual_json": a.visual_json, "judul": judul,
                         "jumlah_shot_acuan": len(semua),
                         "kedalaman_acuan": vd.get("kedalaman")},
        "mode": "produksi (--shot)" if a.shot else "acuan (per shot acuan)",
        "catatan": catatan,
        "spesifikasi": entri,
    }
    with open(a.out, "w") as f:
        json.dump(hasil, f, ensure_ascii=False, indent=2)
        f.write("\n")
    # tabel baca di samping JSON (untuk G-FOOTAGE)
    md = os.path.splitext(a.out)[0] + ".md"
    nama_lapis = "K-penuh" if sumber_v3 else "K-minimal"
    with open(md, "w") as f:
        f.write(f"# Spesifikasi Keputusan Sumber — {judul} (Lapis {nama_lapis})\n\n")
        f.write(STEMPEL_SATU_BARIS + "\n\n")
        f.write("Keluaran `keputusan_sumber.py` — dasar vonis G-FOOTAGE (footage-finder) "
                "dan brief create (video-creator). Angka lengkap per shot ada di berkas JSON "
                "sebelahnya; tabel ini ringkasannya.\n\n")
        f.write("| Shot | Pola acuan | Jalur | Transisi masuk | Palet target | Komposisi | Objek wajib | Latar | Alasan |\n")
        f.write("|---|---|---|---|---|---|---|---|---|\n")
        for e in entri:
            c = e["ciri_spesifikasi"]
            ow = c.get("objek_wajib")
            ow_teks = (", ".join(o["label"] for o in ow["daftar"])
                       if isinstance(ow, dict) else "—")
            lat = c.get("latar")
            if isinstance(lat, dict):
                lat_teks = lat["jenis"] or (f"tidak berlaku ({lat['tidak_berlaku']})"
                                            if lat["tidak_berlaku"] else "—")
            else:
                lat_teks = "—"
            f.write(f"| {e['shot_produksi']} | {e['pola_acuan']} | {e['jalur_rekomendasi']} | "
                    f"{c['transisi_masuk'].get('jenis')} | {', '.join(c['palet_target'])} | "
                    f"{c['kelas_komposisi']} | {ow_teks} | {lat_teks} | {e['alasan']} |\n")
        f.write("\nCatatan:\n\n")
        for ctn in catatan:
            f.write(f"- {ctn}\n")
    print(f"tertulis: {a.out} ({len(entri)} entri) + {md}")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("visual_json", nargs="?", help="visual.json acuan (mode buat)")
    ap.add_argument("--out", help="berkas spesifikasi keluaran (mode buat) / hasil cek (mode cek, opsional)")
    ap.add_argument("--shot", help="daftar shot produksi CSV (mode produksi)")
    ap.add_argument("--protokol", help="catatan protokol V4 (JSON per shot)")
    ap.add_argument("--objek-latar", help="objek-latar.json Lapis V3 (mode buat: milik acuan; "
                                          "mode cek: milik kandidat). Bawaan: dicari di folder "
                                          "visual.json yang bersangkutan")
    ap.add_argument("--teks-shot", help="berkas teks shot JSON {shot: {kunci: {klaim_narasi}}} "
                                        "(mode buat): mengisi bidang klaim_narasi entri "
                                        "spesifikasi; tanpa berkas ini bidang itu null")
    ap.add_argument("--toleransi", help="berkas toleransi JSON penimpa bawaan")
    ap.add_argument("--judul", help="label karya acuan untuk kolom pola_acuan")
    ap.add_argument("--spec", help="berkas spesifikasi (mode cek)")
    ap.add_argument("--cek", help="visual.json kandidat yang dicek (mode cek)")
    ap.add_argument("--untuk", help="id shot_produksi yang dicek (mode cek)")
    ap.add_argument("--target", choices=["shot", "jangkar"], default="shot",
                    help="mode cek: target nada kandidat — 'shot' (bawaan: ciri shot pola "
                         "acuan) atau 'jangkar' (palet agregat + median sat/cerah video "
                         "acuan; untuk shot pencilan)")
    a = ap.parse_args()
    if a.cek or a.spec:
        if not (a.spec and a.cek and a.untuk):
            gagal("mode cek butuh --spec, --cek, dan --untuk sekaligus")
        mode_cek(a)
        return
    if not a.visual_json:
        gagal("sebutkan visual.json acuan (mode buat) atau --spec + --cek + --untuk (mode cek)")
    if not a.out:
        gagal("--out wajib pada mode buat")
    mode_buat(a)

if __name__ == "__main__":
    main()
