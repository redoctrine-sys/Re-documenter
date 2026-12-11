#!/usr/bin/env python3
"""ukur_visual.py — Lapis Visual Dalam video-analyzer: V1 klasifikasi transisi, palet/tone, tekstur klasik;
V2 komposisi terukur + cahaya terukur.

Saduran metode watchutube (klasifikasi transisi dari profil frame-diff) ditulis ulang dengan kode sendiri;
palet k-means + signalstats ffmpeg + metrik tekstur CV klasik. V2: metode komposisi cvflix (thirds
Shi-Tomasi, simetri flip, garis pemandu Canny+Hough, keseimbangan intensitas) dan metrik cahaya rea-video
(rasio kontras, kelembutan tepi, suhu warna) — keduanya ditulis ulang dengan kode sendiri.
Definisi metrik & ambang: references/visual-dalam.md.
Semua keluaran berstatus [T] — terukur alat, belum terkalibrasi terhadap penilaian manusia.

Pakai: python3 -I ukur_visual.py <video> --out <folder-kerja> [--lapis v1|v2|semua]
       [--kedalaman CEPAT|STANDAR|DALAM] [--frame-per-shot N] [--ubin 0|2|3]
       [--detector ffmpeg|scenedetect] [--model-yunet <path.onnx>]
V1 membaca daftar shot dari <folder-kerja>/scenes.csv (keluaran ukur_video.py). Bila scenes.csv belum ada,
skrip GAGAL di awal — kecuali --detector disebut eksplisit, maka deteksi dijalankan di sini dengan jalur
yang sama seperti ukur_video.py dan scenes.csv ditulis ke folder kerja.
V2 menumpang frame contoh + seksi v1 dari jalan V1 di folder kerja yang sama; bila seksi v1 belum ada,
skrip GAGAL di awal ("jalankan --lapis v1 dulu"). --lapis semua = V1 lalu V2 dalam satu jalan.
Menulis <folder-kerja>/visual.json (seksi visual_dalam.v1 / .v2; seksi lapis lain tidak disentuh) dan
<folder-kerja>/visual_frames/ (frame contoh + ubin untuk lapis berikutnya).
KEPEMILIKAN FOLDER KERJA (perbaikan T1, review Sonnet 2026-12-03): sha256 video dicatat di
visual.json (bidang visual_dalam.sha_video). Jalan V1 pada folder yang visual.json-nya menyebut
sha video LAIN gagal di awal (kode keluar 2) — frame/scenes basi video lain tidak pernah dipakai
diam-diam. --paksa menimpa: frame contoh + ubin lama dibersihkan dan scenes.csv milik video lama
dibuang (deteksi ulang lewat --detector). Ekstraksi frame selalu memakai ffmpeg -y.
INVALIDASI TURUNAN (tindak lanjut T1, re-skor Sonnet 2026-12-03): --paksa yang membuang milik
video lain (sha berbeda, atau scenes.csv dibuang karena durasinya tak cocok) juga menginvalidasi
SEMUA artefak turunan folder itu — penulisan visual.json mulai dari objek kosong (seksi v2 dan
seksi lain milik video lama TIDAK dibawa) dan objek-latar.json dihapus. Jalan V2/V3 atas folder
itu wajib diulang; spesifikasi campuran dua video tidak bisa terbit dari folder bekas --paksa.
Di sisi konsumen, keputusan_sumber.py menolak objek-latar yang cap sha-nya tidak cocok dengan
visual.json yang dibaca.
PENGULANGAN ASET (perbaikan C3/A5 / usulan V-4, 2026-12-03): V1 juga men-dhash semua frame contoh dan menulis
visual_dalam.v1.aset_berulang = [{frame, muncul_di:[t...], jumlah, status}] — gambar yang sama/hampir sama
(Hamming <6) muncul di shot tak bersebelahan; >=3 kemunculan = TEMUAN, 2 = info. Kedua kali dipakai sebagai
pemeriksa kedua di samping gerbang rencana/sourcing/perakitan (anggaran tampil aset <=2 shot per produksi).
Butuh: ffmpeg/ffprobe di PATH (V1); Python 3 dengan numpy, Pillow, opencv (cv2), scikit-learn
(semua tersedia di ~/venv-analyzer). Skrip memeriksa prasyarat di AWAL dan berhenti dengan pesan jelas.
"""
import argparse, csv, hashlib, json, math, os, re, shutil, struct, subprocess, sys, tempfile, wave

def run(cmd, **kw):
    kw.setdefault("stdin", subprocess.DEVNULL)  # cegah ffmpeg/ffprobe terblokir membaca stdin warisan
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

def gagal(msg):
    print("GAGAL:", msg, file=sys.stderr); sys.exit(2)

# ---------- ambang (references/visual-dalam.md; semua [T]) ----------
DIFF_NAIK_MIN = 0.035      # lantai ambang frame-diff "meninggi" (diff ternormalisasi 0-1)
PUNCAK_HARD = 0.22         # puncak diff minimum untuk hard cut
RENTANG_HARD_MAKS = 0.25   # dtk — rentang meninggi maksimum hard cut
RENTANG_DISSOLVE_MIN = 0.30  # dtk — rentang meninggi minimum dissolve
FADE_HITAM_LUMA = 10.0     # luminans (0-255) di bawah ini = tenggelam ke hitam
FADE_PUTIH_LUMA = 245.0
SINYAL_LEMAH = 0.05        # puncak diff di bawah ini -> sinyal_lemah
SAPU_PUNCAK_MIN = 0.04
SAPU_TONJOL_MIN = 0.02     # tonjolan puncak sapuan di atas median profil sekitarnya (kalibrasi uji V1)
SAPU_FPS = 5               # laju sampling sapuan (kalibrasi 2026-12-03: profil perubahan per 0,5 dtk
                           # dari sampling 5 fps — recall Tambora 40/55 (73%) -> 54/55 (98%), FP tetap 0;
                           # laporan: kalibrasi-v1v2.md)
SAPU_JARAK_MIN = 1.5       # dtk — jarak minimum antar kandidat sapuan terpilih
SAPU_JARAK_BOUND = 0.8     # dtk — kandidat sapuan dalam jarak ini dari batas scenes.csv dibuang
JL_GESER = 0.12            # dtk — geser minimum lompatan RMS untuk kandidat J/L-cut
KERJA_W = 640              # lebar frame contoh (px)
KECIL_W, KECIL_H = 160, 90  # resolusi jendela transisi & sapuan

FRAKSI = {"CEPAT": [0.5], "STANDAR": [0.15, 0.5, 0.85], "DALAM": [0.15, 0.5, 0.85]}

def deteksi_cuts_ffmpeg(video, dur, threshold=0.35):
    """Jalur yang sama dengan ukur_video.py mode ffmpeg."""
    with tempfile.TemporaryDirectory() as td:
        raw = os.path.join(td, "cuts_raw.txt")
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", video,
             "-vf", f"select='gt(scene,{threshold})',metadata=print:file={raw}", "-an", "-f", "null", "-"])
        cuts = []
        if os.path.exists(raw):
            for line in open(raw):
                m = re.search(r"pts_time:([0-9.]+)", line)
                if m: cuts.append(float(m.group(1)))
    return sorted(set(round(c, 2) for c in cuts if 0.05 < c < dur - 0.05))

def deteksi_cuts_scenedetect(video, dur):
    try:
        from scenedetect import SceneManager, open_video
        from scenedetect.detectors import ContentDetector
    except ImportError as e:
        gagal(f"mode --detector scenedetect butuh PySceneDetect (pip install scenedetect): {e}")
    vid = open_video(video)
    sm = SceneManager(); sm.add_detector(ContentDetector(threshold=27.0)); sm.detect_scenes(vid)
    starts = [s.seconds for s, _e in sm.get_scene_list()]
    return sorted(set(round(c, 2) for c in starts[1:] if 0.05 < c < dur - 0.05))

def tulis_scenes_csv(path, cuts, dur):
    bounds = [0.0] + cuts + [dur]
    with open(path, "w") as f:
        f.write("shot,start_s,end_s,duration_s\n")
        for i in range(len(bounds) - 1):
            f.write(f"{i + 1},{bounds[i]:.2f},{bounds[i + 1]:.2f},{bounds[i + 1] - bounds[i]:.2f}\n")

def baca_scenes(path):
    shots = []
    with open(path) as f:
        for row in csv.DictReader(f):
            shots.append({"shot": int(row["shot"]), "start": float(row["start_s"]),
                          "end": float(row["end_s"]), "dur": float(row["duration_s"])})
    return shots

def ekstrak_frame(video, t, out, width=KERJA_W):
    # -y WAJIB (perbaikan T1): tanpa -y, ffmpeg menolak menimpa berkas yang sudah ada dan
    # frame basi jalan sebelumnya terbaca sebagai frame video ini.
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", video,
         "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "4", out])
    return out if os.path.exists(out) else None

def sha256_video(path):
    """sha256 isi berkas video (dibaca mengalir) — cap kepemilikan folder kerja (T1)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blok in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(blok)
    return h.hexdigest()

def bersihkan_frame_lama(vfr):
    """Hapus frame contoh + ubin sisa jalan sebelumnya di folder kerja (T1).
    Frame adalah artefak turunan yang selalu dibuat ulang oleh jalan ini; membiarkannya
    berarti frame video lain (atau kedalaman lain) bisa terbaca sebagai milik jalan ini.
    Mengembalikan jumlah berkas yang dihapus."""
    n = 0
    if os.path.isdir(vfr):
        for nama in os.listdir(vfr):
            if nama.endswith(".jpg"):
                os.remove(os.path.join(vfr, nama)); n += 1
        tiles = os.path.join(vfr, "tiles")
        if os.path.isdir(tiles):
            for nama in os.listdir(tiles):
                p = os.path.join(tiles, nama)
                if os.path.isfile(p):
                    os.remove(p); n += 1
    return n

def jendela_frames(video, t0, durasi, fps=10):
    """Frame kecil 160x90 pada fps tetap mulai t0; kembalikan list (t, array abu-abu float)."""
    import cv2, numpy as np
    with tempfile.TemporaryDirectory() as td:
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t0:.2f}", "-i", video,
             "-t", f"{durasi:.2f}", "-vf", f"fps={fps},scale={KECIL_W}:{KECIL_H}", "-q:v", "6",
             os.path.join(td, "f%03d.jpg")])
        out = []
        for i, name in enumerate(sorted(os.listdir(td))):
            im = cv2.imread(os.path.join(td, name), cv2.IMREAD_GRAYSCALE)
            if im is not None:
                out.append((t0 + (i + 0.5) / fps, im.astype(np.float32)))
        return out

def klasifikasi_transisi(frames):
    """frames: list (t, gray float 0-255) pada 10 fps di jendela +-0,6 dtk sekitar batas.
    Kembalikan (jenis, keyakinan, detail)."""
    import numpy as np
    if len(frames) < 4:
        return "hard_cut", 0.3, {"sinyal_lemah": True, "alasan": "jendela terlalu pendek"}
    lumas = np.array([im.mean() for _t, im in frames])
    diffs = np.array([np.abs(frames[i + 1][1] - frames[i][1]).mean() / 255.0
                      for i in range(len(frames) - 1)])
    tdiff = np.array([frames[i + 1][0] for i in range(len(frames) - 1)])
    basis = float(np.median(np.concatenate([diffs[:2], diffs[-2:]]))) if len(diffs) >= 4 else float(np.median(diffs))
    puncak = float(diffs.max()); ipuncak = int(diffs.argmax())
    # ambang relatif terhadap puncak (kalibrasi uji V1: ambang absolut 3x baseline memotong
    # bahu crossfade pada still ber-zoom sehingga dissolve terbaca sebagai lonjakan 1 frame)
    ambang = basis + 0.35 * (puncak - basis)
    naik = diffs > ambang
    # rentang meninggi yang memuat puncak
    lo = ipuncak
    while lo > 0 and naik[lo - 1]: lo -= 1
    hi = ipuncak
    while hi < len(diffs) - 1 and naik[hi + 1]: hi += 1
    rentang = float(tdiff[hi] - tdiff[lo] + 0.1) if naik[ipuncak] else 0.0
    tengah = slice(len(lumas) // 2 - 2, len(lumas) // 2 + 3)
    luma_tengah_min = float(lumas[tengah].min()); luma_tengah_maks = float(lumas[tengah].max())
    luma_tepi = float(np.concatenate([lumas[:2], lumas[-2:]]).mean())
    detail = {"puncak_diff": round(puncak, 4), "ambang_naik": round(ambang, 4),
              "durasi_gradual_dtk": round(rentang, 2),
              "luma_min_tengah": round(luma_tengah_min, 1), "luma_maks_tengah": round(luma_tengah_maks, 1),
              "luma_tepi": round(luma_tepi, 1), "profil": "landai" if rentang >= RENTANG_DISSOLVE_MIN else "lonjakan"}
    if puncak < SINYAL_LEMAH:
        detail["sinyal_lemah"] = True
        jenis = "dissolve" if rentang >= RENTANG_DISSOLVE_MIN else "hard_cut"
        return jenis, 0.35, detail
    if luma_tengah_min < FADE_HITAM_LUMA and luma_tepi > 45:
        dalam = 1.0 - luma_tengah_min / max(luma_tepi, 1.0)
        return "fade_dari_ke_hitam", round(min(0.95, 0.6 + 0.35 * dalam), 2), detail
    if luma_tengah_maks > FADE_PUTIH_LUMA and luma_tepi < 210:
        dalam = 1.0 - (255.0 - luma_tengah_maks) / max(255.0 - luma_tepi, 1.0)
        return "fade_dari_ke_putih", round(min(0.95, 0.6 + 0.35 * dalam), 2), detail
    if rentang >= RENTANG_DISSOLVE_MIN:
        # uji wipe: sentroid-x peta diff bergerak monoton selama rentang meninggi
        import cv2
        sentroid = []
        for i in range(lo, hi + 1):
            d = np.abs(frames[i + 1][1] - frames[i][1])
            tot = d.sum()
            if tot <= 0: continue
            xs = np.arange(d.shape[1], dtype=np.float32)
            sentroid.append(float((d.sum(axis=0) * xs).sum() / tot) / d.shape[1])
        if len(sentroid) >= 3:
            gerak = max(sentroid) - min(sentroid)
            korr = float(np.corrcoef(np.arange(len(sentroid)), sentroid)[0, 1]) if len(sentroid) > 2 else 0.0
            detail["sentroid_gerak"] = round(gerak, 3); detail["sentroid_korelasi"] = round(korr, 2)
            if gerak >= 0.30 and abs(korr) > 0.8:
                return "kandidat_wipe", 0.45, detail
        return "dissolve", round(min(0.9, 0.5 + rentang / 2.0), 2), detail
    if puncak >= PUNCAK_HARD:
        return "hard_cut", round(min(0.95, 0.55 + puncak), 2), detail
    return "hard_cut", 0.5, detail

def kandidat_jl_cut(video, t, ada_audio):
    """Lompatan RMS audio terbesar pada jendela +-1,5 dtk (bingkai 50 ms) -> kandidat J/L-cut atau None."""
    if not ada_audio:
        return None
    import numpy as np
    with tempfile.TemporaryDirectory() as td:
        wavp = os.path.join(td, "w.wav")
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{max(0.0, t - 1.5):.2f}", "-i", video,
             "-t", "3.0", "-ac", "1", "-ar", "8000", "-f", "wav", wavp])
        if not os.path.exists(wavp):
            return None
        try:
            with wave.open(wavp) as w:
                n = w.getnframes(); data = w.readframes(n)
            x = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
        except Exception:
            return None
    if len(x) < 800:
        return None
    bingkai = 400  # 50 ms @ 8 kHz
    nb = len(x) // bingkai
    rms = np.array([np.sqrt((x[i * bingkai:(i + 1) * bingkai] ** 2).mean()) for i in range(nb)])
    if nb < 4 or rms.max() < 0.02:
        return None
    lompat = np.abs(np.diff(rms)); il = int(lompat.argmax())
    if lompat[il] < 0.35 * rms.max():
        return None
    t_lompat = max(0.0, t - 1.5) + (il + 1) * 0.05
    geser = t_lompat - t
    if geser < -JL_GESER: return "kandidat_j_cut"
    if geser > JL_GESER: return "kandidat_l_cut"
    return None

def sapuan_gradual(video, dur, batas_dikenal):
    """Sapuan seluruh video: puncak lokal profil perubahan yang menonjol dari lingkungan
    sekitarnya dan bukan batas scenes.csv -> kandidat batas gradual (dissolve/fade).
    Berbasis puncak (bukan wilayah-di-atas-ambang) karena still ber-zoom membuat diff dasar
    tidak pernah turun di bawah ambang tetap — kalibrasi uji V1 pada Tambora.
    Profil (kalibrasi 2026-12-03, laporan kalibrasi-v1v2.md): sampling SAPU_FPS
    (5 fps), lalu profil perubahan-per-0,5-dtk = jumlah diff mentah pada jendela 2 langkah
    terakhir (0,4 dtk) diskala x1,25. Port mentah 5 fps dengan ambang lama justru menurunkan
    recall (amplitudo per langkah menyusut); profil jendela mengembalikan skala ambang 2 fps
    sambil menahan resolusi waktu 0,2 dtk sehingga dissolve rapat terpisah. Hasil terukur
    Tambora: recall 54/55 (98%), presisi bersih (0 kandidat di luar +-2 dtk batas produksi);
    pilot-A tetap 0 kandidat tambahan. Ambang SAPU_PUNCAK_MIN/SAPU_TONJOL_MIN kini berlaku
    pada profil jendela, bukan diff mentah.
    CAVEAT terukur: pada footage bergerak (Fern pilot-hijack, tanpa kunci jawaban) jumlah
    kandidat naik 14 -> 51 — ke-14 kandidat lama semuanya tertangkap, tetapi presisi
    tambahan 37-nya TIDAK terukur (puncak gerak internal render lolos semua gerbang yang
    diuji: tonjolan, lebar, baseline lokal). Kandidat sapuan berkeyakinan 0,6 memang
    berstatus kandidat; pengetatan menunggu kunci jawaban footage bergerak.
    Kembalikan list dict transisi."""
    import numpy as np
    hasil = []
    with tempfile.TemporaryDirectory() as td:
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", video,
             "-vf", f"fps={SAPU_FPS},scale={KECIL_W}:{KECIL_H}", "-q:v", "6", os.path.join(td, "s%05d.jpg")])
        names = sorted(os.listdir(td))
        import cv2
        grays = []
        for name in names:
            im = cv2.imread(os.path.join(td, name), cv2.IMREAD_GRAYSCALE)
            if im is not None: grays.append(im.astype(np.float32))
        if len(grays) < 6:
            return hasil
        diffs = np.array([np.abs(grays[i + 1] - grays[i]).mean() / 255.0 for i in range(len(grays) - 1)])
        # profil perubahan per 0,5 dtk (jendela 2 langkah terakhir @5 fps, diskala ke 0,5 dtk)
        prof = np.zeros_like(diffs)
        for i in range(len(diffs)):
            seg = diffs[max(0, i - 1):i + 1]
            prof[i] = seg.sum() * (0.5 / (len(seg) / SAPU_FPS))
        w = int(round(2.0 * SAPU_FPS))  # jendela tonjolan: median profil +-2 dtk
        kandidat = []
        for i in range(1, len(prof) - 1):
            if prof[i] < prof[i - 1] or prof[i] < prof[i + 1]:
                continue
            sekitar = np.concatenate([prof[max(0, i - w):i], prof[i + 1:i + 1 + w]])
            dasar = float(np.median(sekitar)) if len(sekitar) else 0.0
            tonjol = float(prof[i] - dasar)
            if prof[i] > SAPU_PUNCAK_MIN and tonjol >= SAPU_TONJOL_MIN:
                kandidat.append((i, tonjol))
        kandidat.sort(key=lambda x: -x[1])
        dipilih = []
        for i, tonjol in kandidat:
            t = (i + 1) / SAPU_FPS
            if any(abs(t - (j + 1) / SAPU_FPS) < SAPU_JARAK_MIN for j, _u in dipilih):
                continue
            dipilih.append((i, tonjol))
        for i, tonjol in sorted(dipilih):
            t = (i + 1) / SAPU_FPS
            if any(abs(t - b) <= SAPU_JARAK_BOUND for b in batas_dikenal):
                continue
            if not (0.3 < t < dur - 0.3):
                continue
            # lebar gradual: rentang di sekitar puncak yang profilnya di atas dasar + 50% tonjolan
            dasar = float(np.median(np.concatenate([prof[max(0, i - w):i], prof[i + 1:i + 1 + w]])))
            amb = dasar + 0.5 * tonjol
            lo = i
            while lo > 0 and prof[lo - 1] > amb: lo -= 1
            hi = i
            while hi < len(prof) - 1 and prof[hi + 1] > amb: hi += 1
            luma_seg = [grays[k].mean() for k in range(max(0, i - 1), min(len(grays), i + 3))]
            jenis = "dissolve"
            if min(luma_seg) < FADE_HITAM_LUMA: jenis = "fade_dari_ke_hitam"
            elif max(luma_seg) > FADE_PUTIH_LUMA: jenis = "fade_dari_ke_putih"
            hasil.append({"t": round(t, 2), "jenis": jenis, "keyakinan": 0.6,
                          "detail": {"sumber": "sapuan", "profil": "landai",
                                     "puncak_diff": round(float(prof[i]), 4),
                                     "tonjolan": round(tonjol, 4),
                                     "durasi_gradual_dtk": round((hi - lo + 1) / SAPU_FPS, 2)},
                          "j_l_cut": None})
    return hasil

def palet_kmeans(piksel_rgb, k=5):
    """piksel_rgb: array N x 3 float 0-255 -> list {hex, porsi} terurut menurun."""
    import numpy as np
    from sklearn.cluster import KMeans
    if len(piksel_rgb) < k * 10:
        k = max(1, len(piksel_rgb) // 10)
    km = KMeans(n_clusters=k, n_init=4, random_state=0).fit(piksel_rgb)
    _unik, cacah = np.unique(km.labels_, return_counts=True)
    urut = np.argsort(-cacah)
    out = []
    for idx in urut:
        c = km.cluster_centers_[idx]
        out.append({"hex": "#%02X%02X%02X" % tuple(int(round(v)) for v in c),
                    "porsi": round(float(cacah[idx]) / len(piksel_rgb), 3)})
    return out

def metrik_tekstur(gray):
    """gray: array uint8 resolusi kerja -> dict tekstur klasik + kepadatan tepi."""
    import cv2, numpy as np
    g = gray.astype(np.float32)
    tajam = float(cv2.Laplacian(gray, cv2.CV_32F, ksize=3).var())
    kern = np.array([[1, -2, 1], [-2, 4, -2], [1, -2, 1]], dtype=np.float32)
    lap = cv2.filter2D(g, -1, kern)
    h, w = gray.shape
    noise = float(math.sqrt(math.pi / 2) * np.abs(lap).sum() / (6 * (w - 2) * (h - 2))) if w > 2 and h > 2 else 0.0
    blok = 16; total = 0; datar = 0
    for y in range(0, h - blok + 1, blok):
        for x in range(0, w - blok + 1, blok):
            total += 1
            if gray[y:y + blok, x:x + blok].std() < 2.0: datar += 1
    blok_pct = 100.0 * datar / total if total else 0.0
    hist = np.bincount(gray.ravel(), minlength=256).astype(np.float64)
    p = hist[hist > 0] / hist.sum()
    entropi = float(-(p * np.log2(p)).sum())
    tepi = float((cv2.Canny(gray, 50, 150) > 0).mean())
    return {"tajam": round(tajam, 1), "noise_sigma": round(noise, 2),
            "blok_datar_pct": round(blok_pct, 1), "entropi": round(entropi, 2),
            "kepadatan_tepi": round(tepi, 4)}

def lintasan_signalstats(video):
    """Satu lintasan ffprobe signalstats -> list (t, YAVG, SATAVG)."""
    esc = video.replace("\\", "\\\\").replace("'", "\\'").replace(":", "\\:")
    p = run(["ffprobe", "-v", "error", "-f", "lavfi", "-i", f"movie='{esc}',scale=320:-2,signalstats",
             "-show_entries", "frame=pts_time:frame_tags=lavfi.signalstats.YAVG,lavfi.signalstats.SATAVG",
             "-of", "json"])
    try:
        frames = json.loads(p.stdout).get("frames", [])
    except Exception:
        return []
    out = []
    for fr in frames:
        tags = fr.get("tags", {})
        try:
            out.append((float(fr.get("pts_time", 0.0)), float(tags["lavfi.signalstats.YAVG"]),
                        float(tags["lavfi.signalstats.SATAVG"])))
        except (KeyError, ValueError):
            continue
    return out

# ---------- Lapis V2: komposisi terukur + cahaya terukur (references/visual-dalam.md; semua [T]) ----------
# Metode saduran cvflix (komposisi) + rea-video (cahaya), ditulis ulang dengan kode sendiri.
GARIS_BIN = ("horizontal", "vertikal", "diagonal_naik", "diagonal_turun")
JARI_TITIK = 0.18          # radius pengaruh titik acuan komposisi, dalam fraksi diagonal frame
WILAYAH_PUSAT_ACUAN = 0.28  # nilai acuan diagnostik pusat_wilayah (BUKAN ambang label):
                           # dokumen terpusat Tambora terukur 0,33 pada kalibrasi 2026-12-03;
                           # aturan label berbasis nilai ini DITOLAK oleh pengukuran yang sama
                           # (20 frame render udara Fern ikut berbalik) — lihat kalibrasi-v1v2.md
SIMETRI_SKALA = 64.0       # skala MAD luminans untuk skor simetri (0-255)
KONTRAS_GESER = 12.75      # geser rasio kontras (5% dari 255) — gaya rasio (P95+g)/(P5+g)
SUHU_AMBANG = 0.05         # |indeks (R-B)/(R+B)| di atas ini = hangat/dingin

def _kedekatan_titik(xy, bobot, target, diag):
    """Skor kedekatan sudut fitur ke satu titik acuan (0-1), terbobot respons sudut."""
    import numpy as np
    if len(xy) == 0:
        return 0.0
    d = np.sqrt(((xy - np.array(target, dtype=np.float64)) ** 2).sum(axis=1)) / diag
    dekat = np.clip(1.0 - d / JARI_TITIK, 0.0, 1.0)
    return float((dekat * bobot).sum() / bobot.sum()) if bobot.sum() > 0 else float(dekat.mean())

def metrik_komposisi(gray, blok_datar_pct):
    """gray: uint8 resolusi kerja. Kembalikan dict komposisi + detail mentah.
    blok_datar_pct diambil dari metrik V1 shot yang sama (untuk kelas negative_space)."""
    import cv2, numpy as np
    h, wdt = gray.shape
    diag = float(np.hypot(wdt, h))
    # --- sudut Shi-Tomasi sebagai proksi fitur ---
    pts = cv2.goodFeaturesToTrack(gray, maxCorners=200, qualityLevel=0.01, minDistance=8, blockSize=3)
    if pts is not None and len(pts):
        xy = pts.reshape(-1, 2).astype(np.float64)
        resp = cv2.cornerMinEigenVal(gray, blockSize=3, ksize=3)
        bobot = np.array([resp[min(h - 1, int(round(y))), min(wdt - 1, int(round(x)))] for x, y in xy],
                         dtype=np.float64)
        titik3 = [(wdt / 3, h / 3), (2 * wdt / 3, h / 3), (wdt / 3, 2 * h / 3), (2 * wdt / 3, 2 * h / 3)]
        d3 = np.min(np.stack([np.sqrt(((xy - np.array(t)) ** 2).sum(axis=1)) for t in titik3]), axis=0) / diag
        dekat3 = np.clip(1.0 - d3 / JARI_TITIK, 0.0, 1.0)
        thirds = float((dekat3 * bobot).sum() / bobot.sum()) if bobot.sum() > 0 else float(dekat3.mean())
        pusat = _kedekatan_titik(xy, bobot, (wdt / 2.0, h / 2.0), diag)
        n_sudut = int(len(xy))
        # --- keterpusatan berbasis WILAYAH (kalibrasi 2026-12-03): porsi massa sudut yang
        # titik acuan terdekatnya adalah pusat frame (sel Voronoi pusat dari 5 titik acuan),
        # dan porsi terbesar di antara empat sel titik sepertiga. Skor titik gagal pada
        # subjek besar terpusat (sudut membentuk cincin jauh dari kelima titik); porsi
        # wilayah tetap terbaca pada dokumen/kartu terpusat (Tambora 0,33 = tertinggi di
        # videonya). Nilai ini DIAGNOSTIK (detail), TIDAK dipakai pemetaan label: aturan
        # label berbasis nilai ini memperbaiki 1 frame terjudge tetapi membalik 20 frame
        # render udara Fern (pesawat kecil di tengah lanskap awan) — ditolak oleh
        # pengukuran yang sama. Empat keluarga fitur lain (momen massa gradien, saliency
        # spectral-residual, blob Otsu, porsi wilayah geometris) juga diuji dan tidak
        # memisahkan keluarga subjek-terpusat dari lanskap bertekstur. Lihat
        # kalibrasi-v1v2.md; keluarga itu tetap wilayah protokol V4.
        titik5 = np.array([(wdt / 2.0, h / 2.0)] + titik3, dtype=np.float64)
        d5 = np.sqrt(((xy[:, None, :] - titik5[None, :, :]) ** 2).sum(axis=2))
        sel = d5.argmin(axis=1)
        tot_b = float(bobot.sum())
        vor = [float(bobot[sel == i].sum() / tot_b) if tot_b > 0 else 0.0 for i in range(5)]
        pusat_wilayah, thirds_wilayah_maks = vor[0], max(vor[1:])
    else:
        thirds, pusat, n_sudut = 0.0, 0.0, 0
        pusat_wilayah, thirds_wilayah_maks = 0.0, 0.0
    # --- simetri flip (skala kecil 160 px) ---
    kh_target = max(2, int(160 * h / wdt))
    kecil = cv2.resize(gray, (160, kh_target)).astype(np.float32)
    kh, kw = kecil.shape
    m = kw // 2
    mad_kk = float(np.abs(kecil[:, :m] - np.fliplr(kecil[:, kw - m:])).mean())
    n2 = kh // 2
    mad_ab = float(np.abs(kecil[:n2, :] - np.flipud(kecil[kh - n2:, :])).mean())
    sim_kk = 1.0 - min(1.0, mad_kk / SIMETRI_SKALA)
    sim_ab = 1.0 - min(1.0, mad_ab / SIMETRI_SKALA)
    # --- garis pemandu: Canny + Hough ---
    tepi = cv2.Canny(gray, 50, 150)
    seg = cv2.HoughLinesP(tepi, 1, np.pi / 180.0, threshold=40,
                          minLineLength=max(20, int(0.15 * wdt)), maxLineGap=10)
    porsi = {b: 0.0 for b in GARIS_BIN}
    tot_panjang = 0.0; nseg = 0
    if seg is not None:
        for x1, y1, x2, y2 in seg.reshape(-1, 4):
            L = float(np.hypot(x2 - x1, y2 - y1))
            ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
            a = abs(ang)
            if a <= 15: b = "horizontal"
            elif a >= 75: b = "vertikal"
            elif ang < 0: b = "diagonal_naik"   # y layar ke bawah: sudut negatif = naik ke kanan
            else: b = "diagonal_turun"
            porsi[b] += L; tot_panjang += L; nseg += 1
    if tot_panjang > 0:
        porsi = {b: round(v / tot_panjang, 3) for b, v in porsi.items()}
    kekuatan_garis = min(1.0, tot_panjang / (2.5 * diag)) if tot_panjang else 0.0
    garis_dominan = sorted([b for b in GARIS_BIN if porsi[b] >= 0.30], key=lambda b: -porsi[b]) if nseg >= 3 else []
    # --- keseimbangan visual: jumlah intensitas per separuh + kuadran ---
    lum = gray.astype(np.float64)
    Lk = lum[:, :wdt // 2].sum(); Rk = lum[:, wdt - wdt // 2:].sum()
    kk = float((Lk - Rk) / (Lk + Rk)) if (Lk + Rk) > 0 else 0.0
    Ta = lum[:h // 2, :].sum(); Ba = lum[h - h // 2:, :].sum()
    ab = float((Ta - Ba) / (Ta + Ba)) if (Ta + Ba) > 0 else 0.0
    quad = [lum[:h // 2, :wdt // 2].sum(), lum[:h // 2, wdt - wdt // 2:].sum(),
            lum[h - h // 2:, :wdt // 2].sum(), lum[h - h // 2:, wdt - wdt // 2:].sum()]
    tot_q = sum(quad)
    kuadran = [round(float(q / tot_q), 3) for q in quad] if tot_q > 0 else [0.25] * 4
    seimbang = 1.0 - (abs(kk) + abs(ab)) / 2.0
    skor = int(round(100 * (0.35 * thirds + 0.25 * sim_kk + 0.20 * kekuatan_garis + 0.20 * seimbang)))
    # --- kelas komposisi dominan (aturan pemetaan di references/visual-dalam.md) ---
    if sim_kk >= 0.80:
        teknik = "symmetric"
    elif porsi["diagonal_naik"] + porsi["diagonal_turun"] >= 0.40 and nseg >= 3:
        teknik = "diagonal_dominance"
    elif thirds >= 0.55:
        teknik = "rule_of_thirds"
    elif pusat >= 0.55:
        teknik = "center"
    elif porsi["horizontal"] >= 0.50 and nseg >= 3:
        teknik = "horizontal_layers"
    elif porsi["vertikal"] >= 0.50 and nseg >= 3:
        teknik = "vertical_dominance"
    elif blok_datar_pct >= 60 and n_sudut <= 10:
        teknik = "negative_space"
    else:
        teknik = "campuran"
    return {"skor_komposisi": skor, "thirds": round(thirds, 3), "simetri": round(sim_kk, 3),
            "garis_dominan": garis_dominan,
            "keseimbangan": {"kiri_kanan": round(kk, 3), "atas_bawah": round(ab, 3)},
            "teknik_terdekat": teknik,
            "detail": {"sudut": n_sudut, "pusat": round(pusat, 3),
                       "pusat_wilayah": round(pusat_wilayah, 3),
                       "thirds_wilayah_maks": round(thirds_wilayah_maks, 3),
                       "simetri_atas_bawah": round(sim_ab, 3),
                       "simetri_mad": {"kiri_kanan": round(mad_kk, 1), "atas_bawah": round(mad_ab, 1)},
                       "garis": {"segmen": nseg, "kekuatan": round(kekuatan_garis, 3), "porsi": porsi},
                       "kuadran": kuadran}}

def wilayah_subjek(gray, warna_bgr, detektor):
    """Pilih wilayah ukur cahaya -> (x0, y0, x1, y1, nama).
    Wajah YuNet bila detektor diberikan dan wajah ditemukan; selain itu blok 3x3 tertajam
    (varian Laplacian tertinggi) sebagai taksiran — nama pilihannya selalu dicatat."""
    import cv2, numpy as np
    h, wdt = gray.shape
    if detektor is not None:
        try:
            detektor.setInputSize((wdt, h))
            _rc, wajah = detektor.detect(warna_bgr)
            if wajah is not None and len(wajah):
                wj = max(wajah, key=lambda f: f[2] * f[3])
                cx, cy = wj[0] + wj[2] / 2.0, wj[1] + wj[3] / 2.0
                hw, hh = wj[2] * 0.8, wj[3] * 0.8   # perluas 1,6x di sekitar pusat wajah
                x0 = int(max(0, cx - hw)); x1 = int(min(wdt, cx + hw))
                y0 = int(max(0, cy - hh)); y1 = int(min(h, cy + hh))
                if x1 - x0 >= 8 and y1 - y0 >= 8:
                    return x0, y0, x1, y1, "wajah_yunet"
        except Exception:
            pass  # jatuh ke taksiran tertajam; kegagalan detektor tidak menggagalkan lapis
    terbaik = None
    for r in range(3):
        for c in range(3):
            x0, x1 = c * wdt // 3, (c + 1) * wdt // 3
            y0, y1 = r * h // 3, (r + 1) * h // 3
            blok = gray[y0:y1, x0:x1]
            v = float(cv2.Laplacian(blok, cv2.CV_32F, ksize=3).var()) if blok.size else 0.0
            if terbaik is None or v > terbaik[0]:
                terbaik = (v, x0, y0, x1, y1)
    _v, x0, y0, x1, y1 = terbaik
    return x0, y0, x1, y1, "wilayah_tertajam"

def metrik_cahaya(gray, warna_bgr, box):
    """Metrik cahaya rea-video (ditulis ulang) pada wilayah box. warna_bgr: frame warna cv2 (BGR)."""
    import cv2, numpy as np
    x0, y0, x1, y1 = box
    reg = gray[y0:y1, x0:x1].astype(np.float32)
    regw = warna_bgr[y0:y1, x0:x1].astype(np.float32)
    p5, p95 = [float(v) for v in np.percentile(reg, [5, 95])]
    kontras = (p95 + KONTRAS_GESER) / (p5 + KONTRAS_GESER)
    kelas_kontras = "rendah" if kontras < 1.8 else ("sedang" if kontras <= 3.5 else "tinggi")
    gx = cv2.Sobel(reg, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(reg, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy) / 4.0
    tep = cv2.Canny(reg.astype(np.uint8), 50, 150) > 0
    grad_tepi = float(mag[tep].mean()) if tep.any() else 0.0
    kelembutan = "lembut" if grad_tepi < 10 else ("sedang" if grad_tepi <= 25 else "keras")
    mb, mg, mr = float(regw[:, :, 0].mean()), float(regw[:, :, 1].mean()), float(regw[:, :, 2].mean())
    indeks_suhu = (mr - mb) / (mr + mb) if (mr + mb) > 0 else 0.0
    suhu = "hangat" if indeks_suhu > SUHU_AMBANG else ("dingin" if indeks_suhu < -SUHU_AMBANG else "netral")
    rh, rw = reg.shape
    kiri = float(reg[:, :max(1, rw // 3)].mean()); kanan = float(reg[:, rw - max(1, rw // 3):].mean())
    atas = float(reg[:max(1, rh // 3), :].mean()); bawah = float(reg[rh - max(1, rh // 3):, :].mean())
    arah = None
    if (kiri + kanan) > 0 and abs(kiri - kanan) / ((kiri + kanan) / 2.0) > 0.15:
        arah = "dari_kiri" if kiri > kanan else "dari_kanan"
    elif (atas + bawah) > 0 and abs(atas - bawah) / ((atas + bawah) / 2.0) > 0.15:
        arah = "dari_atas" if atas > bawah else "dari_bawah"
    return {"rasio_kontras": round(kontras, 2), "kelas_kontras": kelas_kontras,
            "kelembutan": kelembutan, "gradien_tepi": round(grad_tepi, 1),
            "suhu_warna": suhu, "indeks_suhu": round(float(indeks_suhu), 3),
            "persentil": {"p5": round(p5, 1), "p95": round(p95, 1)},
            "rata_rgb": [round(mr, 1), round(mg, 1), round(mb, 1)],
            "arah_cahaya_kandidat": ({"arah": arah, "status": "kandidat_[T]"} if arah else None)}

def aset_berulang(rencana, ambang=6):
    """Pengulangan aset lintas shot (perbaikan C3/A5 / usulan V-4, 2026-12-03).
    dhash 64-bit semua frame contoh; kelompokkan frame dengan Hamming < ambang terhadap
    wakil kelompok. Frame dari shot-shot BERURUTAN dilebur jadi satu kemunculan (itu satu
    tampilan, bukan pengulangan); kemunculan dihitung dari run shot yang terputus.
    Keluaran: [{frame, muncul_di:[t...], jumlah, status}] — >=3 kemunculan = 'TEMUAN',
    2 = 'info'. rencana = [(shot_dict, t, path)]."""
    import cv2, numpy as np
    daftar = []  # (shot, t, path, hash)
    for s, t, p in rencana:
        g = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
        if g is None:
            continue
        k = cv2.resize(g, (9, 8), interpolation=cv2.INTER_AREA).astype(int)
        daftar.append((s["shot"], t, p, (k[:, 1:] > k[:, :-1]).flatten()))
    klp = []  # tiap kelompok: {"wakil": hash, "anggota": [(shot, t, path)]}
    for sh, t, p, h in daftar:
        for kl in klp:
            if int((kl["wakil"] != h).sum()) < ambang:
                kl["anggota"].append((sh, t, p)); break
        else:
            klp.append({"wakil": h, "anggota": [(sh, t, p)]})
    hasil = []
    for kl in klp:
        ang = sorted(kl["anggota"], key=lambda x: x[1])
        muncul, shot_akhir = [], None
        for sh, t, _p in ang:
            if shot_akhir is None or sh - shot_akhir > 1:
                muncul.append(round(t, 2))  # kemunculan baru (tidak bersebelahan)
            shot_akhir = sh
        if len(muncul) >= 2:
            hasil.append({"frame": os.path.basename(ang[0][2]), "muncul_di": muncul,
                          "jumlah": len(muncul), "status": "TEMUAN" if len(muncul) >= 3 else "info"})
    hasil.sort(key=lambda x: -x["jumlah"])
    return hasil


def jalan_v2(WORK, a):
    """Lapis V2: baca seksi v1 + frame contoh di folder kerja, tulis seksi visual_dalam.v2."""
    import cv2, numpy as np
    from collections import Counter
    VFR = os.path.join(WORK, "visual_frames")
    vpath = os.path.join(WORK, "visual.json")
    if not os.path.exists(vpath):
        gagal(f"visual.json tidak ada di {WORK} — jalankan ukur_visual.py --lapis v1 dulu.")
    try:
        data = json.load(open(vpath))
    except Exception as e:
        gagal(f"visual.json tidak terbaca di {WORK}: {e}")
    vd = data.get("visual_dalam", {})
    v1 = vd.get("v1")
    if not v1 or not v1.get("shot"):
        gagal(f"seksi visual_dalam.v1 belum ada di {vpath} — jalankan ukur_visual.py --lapis v1 dulu.")
    detektor = None
    catatan = []
    if getattr(a, "model_yunet", None):
        if not os.path.exists(a.model_yunet):
            print(f"PERINGATAN: berkas model YuNet tidak ditemukan: {a.model_yunet} — wilayah ukur memakai taksiran tertajam.", file=sys.stderr)
            catatan.append(f"model YuNet tidak ditemukan di path yang disebut ({a.model_yunet}); semua frame memakai wilayah_tertajam")
        else:
            try:
                detektor = cv2.FaceDetectorYN.create(a.model_yunet, "", (320, 320), 0.9, 0.3, 5000)
            except Exception as e:
                print(f"PERINGATAN: model YuNet gagal dimuat ({e}) — wilayah ukur memakai taksiran tertajam.", file=sys.stderr)
                catatan.append(f"model YuNet gagal dimuat: {e}; semua frame memakai wilayah_tertajam")
    else:
        catatan.append("tanpa model YuNet pada jalan ini (--model-yunet tidak disebut): wilayah ukur cahaya = wilayah_tertajam untuk semua frame")
    frame_hasil = []; per_shot_v2 = {}
    for s in v1["shot"]:
        entri_frame = []
        for berkas in s.get("frame_contoh", []):
            path = os.path.join(VFR, berkas)
            if not os.path.exists(path):
                catatan.append(f"shot {s['shot']}: frame contoh hilang di disk: {berkas}")
                continue
            img = cv2.imread(path)
            if img is None:
                catatan.append(f"shot {s['shot']}: frame contoh tidak terbaca: {berkas}")
                continue
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            mt = re.search(r"t([0-9]+(?:\.[0-9]+)?)\.jpg$", berkas)
            t = float(mt.group(1)) if mt else round((s["rentang"][0] + s["rentang"][1]) / 2.0, 2)
            kom = metrik_komposisi(gray, s.get("blok_datar_pct", 0.0))
            x0, y0, x1, y1, nama_wil = wilayah_subjek(gray, img, detektor)
            cah = metrik_cahaya(gray, img, (x0, y0, x1, y1))
            cah["wilayah_ukur"] = nama_wil
            cah["wilayah_kotak"] = [x0, y0, x1, y1]
            entri = {"shot": s["shot"], "t": t, "berkas": berkas}
            entri.update(kom); entri["cahaya"] = cah
            entri_frame.append(entri); frame_hasil.append(entri)
        if not entri_frame:
            catatan.append(f"shot {s['shot']}: tanpa frame contoh yang bisa diukur — skor v2 kosong untuk shot ini")
            continue
        skor_shot = [e["skor_komposisi"] for e in entri_frame]
        per_shot_v2[s["shot"]] = {
            "shot": s["shot"], "n_frame": len(entri_frame),
            "skor_median": int(np.median(skor_shot)),
            "teknik_dominan": Counter(e["teknik_terdekat"] for e in entri_frame).most_common(1)[0][0],
            "rasio_kontras_median": round(float(np.median([e["cahaya"]["rasio_kontras"] for e in entri_frame])), 2),
            "suhu_dominan": Counter(e["cahaya"]["suhu_warna"] for e in entri_frame).most_common(1)[0][0],
            "kelembutan_dominan": Counter(e["cahaya"]["kelembutan"] for e in entri_frame).most_common(1)[0][0]}
    if not frame_hasil:
        gagal("tidak ada frame contoh yang bisa diukur untuk lapis v2 — periksa visual_frames/ di folder kerja.")
    distribusi = dict(Counter(e["teknik_terdekat"] for e in frame_hasil))
    distribusi_shot = dict(Counter(v["teknik_dominan"] for v in per_shot_v2.values()))
    try:
        versi = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "VERSION")).read().strip()
    except Exception:
        versi = vd.get("versi_skill")
    vd["versi_skill"] = versi
    vd["v2"] = {"frame": frame_hasil,
                "shot": [per_shot_v2[k] for k in sorted(per_shot_v2)],
                "agregat": {"skor_median": int(np.median([e["skor_komposisi"] for e in frame_hasil])),
                            "distribusi_teknik": distribusi,
                            "distribusi_teknik_per_shot": distribusi_shot},
                "catatan": catatan}
    with open(vpath, "w") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print(f"SELESAI v2: {len(frame_hasil)} frame, {len(per_shot_v2)} shot terukur -> {vpath}")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--out", required=True)
    ap.add_argument("--lapis", choices=["v1", "v2", "v3", "semua"], default="v1",
                    help="lapis yang dijalankan (baku: v1; v3 hidup di skrip terpisah ukur_objek_latar.py — gagal di awal dengan petunjuk; v2 menumpang keluaran v1; semua = v1 lalu v2)")
    ap.add_argument("--paksa", action="store_true",
                    help="timpa cap kepemilikan folder kerja: bila visual.json/scenes.csv di --out milik video lain (sha berbeda), bersihkan frame + scenes lama, invalidasi semua artefak turunan (seksi v2 visual.json + objek-latar.json dibuang — jalan V2/V3 wajib diulang), dan lanjut (bawaan: gagal di awal, kode keluar 2)")
    ap.add_argument("--model-yunet", default=None,
                    help="path berkas model YuNet (.onnx) untuk wilayah subjek cahaya V2; tanpa ini wilayah ukur = wilayah tertajam (selalu dicatat per frame)")
    ap.add_argument("--kedalaman", choices=["CEPAT", "STANDAR", "DALAM"], default="STANDAR")
    ap.add_argument("--frame-per-shot", type=int, default=None, help="menimpa jumlah frame contoh per shot bawaan tingkat kedalaman")
    ap.add_argument("--ubin", type=int, choices=[0, 2, 3], default=None,
                    help="menimpa aturan ubin bawaan (0=tanpa ubin; 2/3=grid NxN pada semua frame contoh)")
    ap.add_argument("--detector", choices=["ffmpeg", "scenedetect"], default=None,
                    help="hanya dipakai bila scenes.csv belum ada di folder kerja: deteksi shot di sini lewat jalur yang sama dengan ukur_video.py")
    a = ap.parse_args()
    if a.lapis == "v3":
        gagal("lapis v3 tidak tinggal di skrip ini — ia skrip terpisah scripts/ukur_objek_latar.py "
              "(Lapis V3: objek & latar, sejak v3.7.0). Jalankan: ~/venv-visual/bin/python "
              "scripts/ukur_objek_latar.py <visual.json>. Di skrip ini pakai --lapis v1, v2, atau semua.")
    if a.lapis == "v2":
        # V2 menumpang keluaran V1 di folder kerja — video sumber tidak perlu ada.
        try:
            import cv2  # noqa: F401
            import numpy as np  # noqa: F401
            from PIL import Image  # noqa: F401
        except ImportError as e:
            gagal(f"butuh numpy + Pillow + opencv di venv (~/venv-analyzer): {e}")
        jalan_v2(os.path.abspath(a.out), a)
        return
    video = os.path.abspath(a.video)
    if not os.path.exists(video):
        gagal(f"berkas video tidak ditemukan: {video}")
    # ---------- prasyarat (gagal awal) ----------
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            gagal(f"{tool} tidak ditemukan di PATH — pasang ffmpeg dulu.")
    try:
        import cv2  # noqa: F401
        import numpy as np  # noqa: F401
        from PIL import Image  # noqa: F401
        from sklearn.cluster import KMeans  # noqa: F401
    except ImportError as e:
        gagal(f"butuh numpy + Pillow + opencv + scikit-learn di venv (~/venv-analyzer): {e}")
    WORK = a.out; VFR = os.path.join(WORK, "visual_frames")
    os.makedirs(VFR, exist_ok=True)

    # ---------- metadata ----------
    probe = run(["ffprobe", "-v", "error", "-show_entries",
                 "format=duration:stream=codec_type", "-of", "json", video])
    meta = json.loads(probe.stdout)
    dur = float(meta["format"]["duration"])
    ada_audio = any(s.get("codec_type") == "audio" for s in meta.get("streams", []))
    print(f"meta ok: {dur:.1f}s | audio: {'ada' if ada_audio else 'tidak ada'}")

    # ---------- kepemilikan folder kerja (perbaikan T1) ----------
    # visual.json yang menyebut sha video lain = folder ini milik video lain: berhenti,
    # kecuali --paksa (frame + scenes lama dibuang, bukan dipakai ulang diam-diam).
    video_sha = sha256_video(video)
    vpath_awal = os.path.join(WORK, "visual.json")
    sha_lama = None
    if os.path.exists(vpath_awal):
        try:
            sha_lama = json.load(open(vpath_awal)).get("visual_dalam", {}).get("sha_video")
        except Exception:
            sha_lama = None
    paksa_beda_video = False
    if sha_lama and sha_lama != video_sha:
        if not a.paksa:
            gagal(f"folder kerja {WORK} milik video lain (visual.json mencatat sha_video "
                  f"{sha_lama[:12]}…, video ini {video_sha[:12]}…) — menolak memakai ulang "
                  "frame/scenes basi (T1). Pakai folder --out lain, atau --paksa untuk "
                  "membersihkan folder ini dan mengukur ulang dari nol.")
        paksa_beda_video = True
        print("PERINGATAN: --paksa — folder kerja milik video lain; frame + scenes lama dibuang.")
    # Invalidasi turunan (tindak lanjut T1, re-skor 2026-12-03): setiap pembuangan
    # milik video lain di bawah --paksa juga membatalkan SEMUA artefak turunan
    # folder (seksi v2/seksi lain visual.json + objek-latar.json) — dieksekusi
    # sesudah pembersihan frame dan pada penulisan visual.json di bawah.
    invalidasi_turunan = paksa_beda_video
    scenes_path = os.path.join(WORK, "scenes.csv")
    if paksa_beda_video and os.path.exists(scenes_path):
        os.remove(scenes_path)
        print("scenes.csv lama dibuang (milik video lain) — deteksi ulang lewat --detector.")
    elif os.path.exists(scenes_path):
        # scenes.csv tanpa cap sha: kewarasan terakhir = akhir shot terakhir ≈ durasi video ini
        try:
            akhir_scenes = baca_scenes(scenes_path)[-1]["end"]
        except Exception:
            akhir_scenes = None
        if akhir_scenes is not None and abs(akhir_scenes - dur) > 1.5:
            if not a.paksa:
                gagal(f"scenes.csv di {WORK} berakhir di {akhir_scenes:.2f} dtk tetapi video ini "
                      f"{dur:.2f} dtk — scenes.csv diduga milik video lain (T1). Jalankan "
                      "ukur_video.py untuk video ini, sebut --detector, atau --paksa untuk "
                      "membuang scenes.csv lama.")
            os.remove(scenes_path)
            print("PERINGATAN: --paksa — scenes.csv lama (durasi tak cocok) dibuang.")
            invalidasi_turunan = True
    n_bersih = bersihkan_frame_lama(VFR)
    if n_bersih:
        print(f"frame lama dibersihkan dari folder kerja: {n_bersih} berkas (T1)")
    if invalidasi_turunan:
        ol_path = os.path.join(WORK, "objek-latar.json")
        if os.path.exists(ol_path):
            os.remove(ol_path)
            print("objek-latar.json lama dibuang (artefak turunan video lain — "
                  "jalan ukur_objek_latar.py wajib diulang; tindak lanjut T1).")
        print("PERINGATAN: --paksa menginvalidasi artefak turunan: seksi v2/seksi "
              "lain visual.json lama tidak dibawa ke hasil baru; jalan V2/V3 atas "
              "folder ini wajib diulang.")

    # ---------- daftar shot ----------
    if not os.path.exists(scenes_path):
        if a.detector is None:
            gagal(f"scenes.csv tidak ada di {WORK} — jalankan ukur_video.py dulu, atau sebut --detector ffmpeg|scenedetect.")
        cuts = deteksi_cuts_scenedetect(video, dur) if a.detector == "scenedetect" else deteksi_cuts_ffmpeg(video, dur)
        tulis_scenes_csv(scenes_path, cuts, dur)
        print(f"scenes.csv dibuat lewat --detector {a.detector}: {len(cuts)} cut")
    shots = baca_scenes(scenes_path)
    batas = [s["start"] for s in shots[1:]]
    print(f"shot: {len(shots)} | batas: {len(batas)}")

    # ---------- frame contoh per shot ----------
    import cv2, numpy as np
    fraksi = FRAKSI[a.kedalaman] if a.frame_per_shot is None else [(2 * i + 1) / (2 * a.frame_per_shot) for i in range(a.frame_per_shot)]
    rencana = []  # (shot_dict, t, path)
    anggaran_per_detik = 300  # batas tambahan contoh per detik tingkat DALAM (references/visual-dalam.md)
    for s in shots:
        ts = []
        for f in fraksi:
            t = s["start"] + f * s["dur"]
            if s["dur"] > 0.2:
                t = min(max(t, s["start"] + 0.05), s["end"] - 0.05)
            ts.append(round(t, 2))
        if a.kedalaman == "DALAM" and s["dur"] >= 30 and anggaran_per_detik > 0:
            ekstra = [round(s["start"] + k, 2) for k in range(1, int(s["dur"]))]
            ekstra = ekstra[:anggaran_per_detik]
            anggaran_per_detik -= len(ekstra)
            ts = sorted(set(ts + ekstra))
        for i, t in enumerate(ts):
            out = os.path.join(VFR, f"S{s['shot']:03d}_{i:02d}_t{t:.2f}.jpg")
            if ekstrak_frame(video, t, out):
                rencana.append((s, t, out))
    print(f"frame contoh: {len(rencana)}")

    # ---------- signalstats (satu lintasan) ----------
    stats = lintasan_signalstats(video)
    print(f"signalstats: {len(stats)} frame terukur")

    def ringkas_stats(t0, t1):
        sel = [(y, s) for (t, y, s) in stats if t0 <= t < t1]
        if not sel: return None, None
        return (round(float(np.mean([y for y, _s in sel])), 1),
                round(float(np.mean([s for _y, s in sel])), 1))

    # ---------- metrik per shot ----------
    per_shot = {}
    piksel_semua = []
    for s in shots:
        fr = [(t, p) for (ss, t, p) in rencana if ss["shot"] == s["shot"]]
        if not fr:
            continue
        piksel = []
        for _t, p in fr:
            im = Image.open(p).convert("RGB"); im.thumbnail((128, 72))
            piksel.append(np.asarray(im, dtype=np.float64).reshape(-1, 3))
        piksel = np.concatenate(piksel) if piksel else np.zeros((0, 3))
        if len(piksel): piksel_semua.append(piksel[::7])
        tengah = min(fr, key=lambda x: abs(x[0] - (s["start"] + s["end"]) / 2.0))[1]
        gray = cv2.imread(tengah, cv2.IMREAD_GRAYSCALE)
        tek = metrik_tekstur(gray) if gray is not None else {"tajam": 0, "noise_sigma": 0, "blok_datar_pct": 0, "entropi": 0, "kepadatan_tepi": 0}
        cerah, sat = ringkas_stats(s["start"], s["end"])
        penanda = []
        if tek["blok_datar_pct"] >= 25 and tek["kepadatan_tepi"] >= 0.03:
            penanda.append("diagram")
        per_shot[s["shot"]] = {
            "shot": s["shot"], "rentang": [round(s["start"], 2), round(s["end"], 2)],
            "palet": palet_kmeans(piksel) if len(piksel) >= 50 else [],
            "sat_rata": sat, "cerah_rata": cerah,
            "tajam": tek["tajam"], "noise_sigma": tek["noise_sigma"],
            "blok_datar_pct": tek["blok_datar_pct"], "entropi": tek["entropi"],
            "kepadatan_tepi": tek["kepadatan_tepi"], "penanda": penanda,
            "frame_contoh": [os.path.basename(p) for _t, p in fr]}

    # ---------- ubin ----------
    if a.ubin is not None:
        mode_ubin = a.ubin; hanya_diagram = False
    elif a.kedalaman == "CEPAT":
        mode_ubin = 0; hanya_diagram = False
    elif a.kedalaman == "STANDAR":
        mode_ubin = 3; hanya_diagram = True
    else:
        mode_ubin = 3; hanya_diagram = False
    n_ubin = 0
    if mode_ubin:
        tiles_dir = os.path.join(VFR, "tiles"); os.makedirs(tiles_dir, exist_ok=True)
        for s, t, p in rencana:
            if hanya_diagram and "diagram" not in per_shot.get(s["shot"], {}).get("penanda", []):
                continue
            im = Image.open(p).convert("RGB"); w, h = im.size
            for r in range(mode_ubin):
                for c in range(mode_ubin):
                    box = (c * w // mode_ubin, r * h // mode_ubin,
                           (c + 1) * w // mode_ubin, (r + 1) * h // mode_ubin)
                    nama = f"{os.path.splitext(os.path.basename(p))[0]}_u{r}{c}.jpg"
                    im.crop(box).save(os.path.join(tiles_dir, nama), quality=85)
                    n_ubin += 1
    print(f"ubin: {n_ubin} (mode {mode_ubin}{' hanya-diagram' if hanya_diagram and mode_ubin else ''})")

    # ---------- transisi pada batas scenes.csv ----------
    transisi = []
    for t in batas:
        frames = jendela_frames(video, max(0.0, t - 0.6), 1.2)
        jenis, yakin, detail = klasifikasi_transisi(frames)
        detail["sumber"] = "scenes.csv"
        transisi.append({"t": round(t, 2), "jenis": jenis, "keyakinan": yakin,
                         "detail": detail, "j_l_cut": kandidat_jl_cut(video, t, ada_audio)})
    print(f"transisi batas scenes.csv: {len(transisi)}")

    # ---------- sapuan kandidat gradual tambahan ----------
    sapuan = sapuan_gradual(video, dur, batas)
    for s in sapuan:
        s["j_l_cut"] = kandidat_jl_cut(video, s["t"], ada_audio)
    transisi.extend(sapuan)
    transisi.sort(key=lambda x: x["t"])
    print(f"kandidat sapuan: {len(sapuan)}")

    # ---------- pengulangan aset lintas shot (C3/A5, V-4) ----------
    berulang = aset_berulang(rencana)
    n_temuan = sum(1 for x in berulang if x["status"] == "TEMUAN")
    print(f"aset_berulang: {len(berulang)} kelompok ({n_temuan} TEMUAN >=3 kemunculan, sisanya info 2x)")

    # ---------- agregat ----------
    distribusi = {}
    for tr in transisi:
        distribusi[tr["jenis"]] = distribusi.get(tr["jenis"], 0) + 1
    kurva = []
    if stats:
        ember = {}
        for (t, y, sv) in stats:
            ember.setdefault(int(t // 60), []).append((y, sv))
        for m in sorted(ember):
            sel = ember[m]
            kurva.append({"menit": m + 1, "cerah": round(float(np.mean([y for y, _s in sel])), 1),
                          "sat": round(float(np.mean([s for _y, s in sel])), 1)})
    agregat = {"palet": palet_kmeans(np.concatenate(piksel_semua)) if piksel_semua else [],
               "kurva_tone_per_menit": kurva, "distribusi_transisi": distribusi}

    # ---------- tulis visual.json (gabung, seksi lain tidak disentuh) ----------
    # Pengecualian invalidasi turunan: bila --paksa membuang milik video lain,
    # penulisan mulai dari objek KOSONG — seksi lama (v2 dsb.) milik video lain
    # tidak boleh terbawa ke video ini (reproduksi campuran re-skor Sonnet).
    vpath = os.path.join(WORK, "visual.json")
    data = {}
    if os.path.exists(vpath) and not invalidasi_turunan:
        try: data = json.load(open(vpath))
        except Exception: data = {}
    vd = data.setdefault("visual_dalam", {})
    try:
        versi = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "VERSION")).read().strip()
    except Exception:
        versi = None
    vd["versi_skill"] = versi; vd["kedalaman"] = a.kedalaman
    vd["sha_video"] = video_sha; vd["video"] = os.path.basename(video)  # cap kepemilikan folder (T1)
    vd["v1"] = {"transisi": transisi,
                "shot": [per_shot[k] for k in sorted(per_shot)],
                "agregat": agregat,
                "aset_berulang": berulang}
    with open(vpath, "w") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print(f"SELESAI: {len(transisi)} transisi, {len(per_shot)} shot terukur -> {vpath}")
    if a.lapis == "semua":
        jalan_v2(WORK, a)

if __name__ == "__main__":
    main()
