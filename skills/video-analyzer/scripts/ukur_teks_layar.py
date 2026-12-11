#!/usr/bin/env python3
"""ukur_teks_layar.py — Lapis Teks Layar video-analyzer: OCR atas SELURUH video (2 fps) lalu empat turunan
terukur — kebocoran kode internal, tabrakan teks dengan subtitle, teks mepet tepi, ritme kartu teks.
(perbaikan C1/A2, 2026-12-03: video dokumenter mencetak kode kerja internal "KONFLIK TERBUKA (K1)" dan
"C-09" di layar, subtitle bertabrakan dengan caption, teks terpotong tepi frame; analyzer jadi pemeriksa kedua.)

Mesin OCR = ketergantungan OPSIONAL yang dapat ditukar. Urutan coba: rapidocr_onnxruntime (Apache-2.0),
lalu pytesseract (Apache-2.0, butuh biner tesseract). Bila tak satu pun tersedia, skrip berhenti dengan
kode keluar 2 dan pesan jujur — tidak ada hasil yang dikarang. Mesin baku = RapidOCR, keputusan D1 Owner
(2026-12-03; rapidocr-onnxruntime 1.4.4 teruji, terpasang di ~/venv-analyzer — jalankan skrip dengan
interpreter venv itu). STATUS: [T] — SUDAH dijalankan pada video nyata (2026-12-03, RapidOCR 1.4.4)
dengan catatan jalur: Peraliya final-bersih (770 frame) dan Juliane-Fern final (859 frame) diproses
lewat driver bertahap di luar skill dan turunan resmi dijalankan atas hasilnya lewat --dari-json; jalur
resmi ujung-ke-ujung dalam satu proses skrip baru selesai pada video sintetis 4 dtk. Terbukti: (a)
menangkap kode betulan pada teks sintetis (di dua film nyata tidak ada kebocoran asli untuk ditangkap);
(c) menangkap cacat tepi yang diketahui. Terbatas: (b) GAGAL pada lima jendela tabrakan terdokumentasi;
presisi (c) rendah. Laporan: uji-rapidocr-20261203.md. Sejak perbaikan tahap 3 rantai malam
(2026-12-03) mode bertahap di bawah ini adalah perilaku bawaan skrip sendiri. Status tetap [T].

Jalan video = BERTAHAP secara bawaan: hasil per frame ditulis ke teks-layar.frame.jsonl di folder --out
segera sesudah frame itu selesai (flush per frame), terikat sha256 berkas video + fps + konf-min + mesin.
Perintah yang sama atas video yang sama MELANJUTKAN jalan yang terbunuh (frame selesai tidak di-OCR
ulang); ikatan yang berbeda DITOLAK (kode keluar 2) — hapus berkas .jsonl itu untuk mulai dari nol.
teks-layar.json terbit sebagai {meta, items} dengan status lengkap/parsial di meta; turunan hanya terbit
bila data lengkap, atau berlabel "PARSIAL s/d mm:ss" bila jalan terputus (SIGTERM/SIGINT ditangani
dengan anggun). Mode lama sekali-jalan (OCR semua di memori, keluaran hanya di akhir, teks-layar.json
daftar polos) tetap tersedia lewat --sekali-jalan.

Pakai: ~/venv-analyzer/bin/python -I ukur_teks_layar.py <video> --out <folder-kerja> [--fps 2]
       [--pita-bawah 0.125] [--margin 0.02] [--ambang-kartu 0.05] [--konf-min 0.5] [--sekali-jalan]
       ~/venv-analyzer/bin/python -I ukur_teks_layar.py --dari-json <teks-layar.json>
       [--out <folder-kerja>] [--durasi <dtk>]
Keluaran di <folder-kerja>: teks-layar.json ({meta: {video, sha256, fps, konf_min, mesin, lengkap,
frame_selesai, frame_total, durasi}, items: [{t, box:[x0,y0,x1,y1] ternormalisasi 0-1, teks, conf}]}),
teks-layar.frame.jsonl (keadaan bertahap; hanya mode bawaan), dan teks-layar-ringkas.txt (juga dicetak).
--dari-json menjalankan ulang turunan atas OCR yang sudah ada (tanpa mesin, tanpa video) dan menerima
format {meta, items} maupun daftar items polos (format lama); bila --out tak diberikan, ringkasan
ditulis di sebelah berkas json.
Turunan: (a) kebocoran_kode — pola kode kerja; SATU hit = kandidat TEMUAN MERAH, final hanya sesudah
konfirmasi mata atas frame-nya (positif palsu terbukti: artefak data berlabel mikro padat pada conf
rendah, dan teks sah berkeyakinan tinggi yang kebetulan cocok pola; sebaliknya 0 hit BUKAN bukti bersih
— salah baca 0<->O / 1<->I dapat menyembunyikan kode, dan pola [T]/TODO belum dipola). (b) tabrakan_teks
— kotak non-subtitle beririsan (IoU>0) dengan kotak pita subtitle pada sampel sama, bertahan >=0,5 dtk
(>=2 sampel berurutan pada 2 fps); BUTA terhadap tabrakan sesama penghuni pita dan tumpukan yang
meleburkan bacaan OCR jadi satu kotak — 0 rentang pada film pra-pita bukan bukti bersih.
(c) margin — kotak menyentuh <= --margin dari tepi kiri/kanan/atas = kandidat teks terpotong (tepi
bawah TIDAK diperiksa; kandidat memuat derau tetap: judul lebar-penuh by-design, kredit bergulir,
papan aksara non-Latin yang salah baca — triase mata wajib).
(d) detik_teks_per_menit dan kartu_beruntun_terpanjang (rentetan sampel berurutan terpanjang saat teks
non-subtitle menutup > --ambang-kartu luas frame).
Pita subtitle = kotak yang pusat vertikalnya berada di --pita-bawah bagian bawah frame (default 0,125).
Butuh: ffmpeg/ffprobe di PATH (jalur video); Pillow + numpy untuk rapidocr/pytesseract. Prasyarat diperiksa di AWAL.
"""
import argparse, glob, hashlib, json, os, re, shutil, signal, subprocess, sys, tempfile

def gagal(msg):
    print("GAGAL:", msg, file=sys.stderr); sys.exit(2)

POLA_KODE = [r"\b(?:S|D|F|KF|SH|C)-?\d{1,3}\b", r"\bK[1-9]\b"]          # sensitif huruf besar (kode)
KATA_KODE = [r"\bkonflik terbuka\b", r"\btabel konflik\b", r"\bperlakuan konflik\b", r"\bcelah terbuka\b", r"\bcelah riset\b", r"\blembar fakta\b", r"\brakitan\b", r"\brekon\b"]  # tak peka huruf; frasa kerja, bukan kata umum (koreksi review Opus C1)
RE_KODE = [re.compile(p) for p in POLA_KODE]
RE_KATA = [re.compile(p, re.I) for p in KATA_KODE]

def cari_mesin():
    try:
        from rapidocr_onnxruntime import RapidOCR
        eng = RapidOCR()
        def ocr(path):
            hasil, _ = eng(path)
            out = []
            for pts, teks, conf in (hasil or []):
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                out.append((min(xs), min(ys), max(xs), max(ys), teks, float(conf)))
            return out
        return "rapidocr_onnxruntime", ocr
    except Exception:
        pass
    try:
        import pytesseract
        if shutil.which("tesseract"):
            from PIL import Image
            def ocr(path):
                d = pytesseract.image_to_data(Image.open(path), output_type=pytesseract.Output.DICT)
                out = []
                for i, tk in enumerate(d["text"]):
                    if tk.strip() and float(d["conf"][i]) >= 0:
                        x, y, w, h = d["left"][i], d["top"][i], d["width"][i], d["height"][i]
                        out.append((x, y, x + w, y + h, tk, float(d["conf"][i]) / 100.0))
                return out
            return "pytesseract", ocr
    except Exception:
        pass
    return None, None

def _cek_alat_dan_mesin():
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool): gagal(f"{tool} tidak ditemukan di PATH — pasang ffmpeg dulu.")
    nama, ocr = cari_mesin()
    if ocr is None:
        print("mesin OCR tidak terpasang — lapis teks layar [TIDAK TERUKUR — tanpa OCR]\n"
              "(dicoba: rapidocr_onnxruntime, pytesseract+biner tesseract; mesin baku = RapidOCR,\n"
              "keputusan D1 Owner 2026-12-03 — jalankan dengan ~/venv-analyzer/bin/python)", file=sys.stderr)
        sys.exit(2)
    return nama, ocr

def _durasi(video):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                                capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.strip() or 0)

def _ekstrak_frame(video, fps, td):
    r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", video, "-vf", f"fps={fps}",
                        os.path.join(td, "f_%06d.png")], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    frames = sorted(glob.glob(os.path.join(td, "f_*.png")))
    if not frames: gagal("ffmpeg tidak menghasilkan frame: " + r.stderr[-300:])
    return frames

def _kotak_dari_ocr(ocr, fp, konf_min):
    from PIL import Image
    w, h = Image.open(fp).size
    out = []
    for x0, y0, x1, y1, teks, conf in ocr(fp):
        if conf < konf_min or not teks.strip(): continue
        out.append({"box": [round(max(0, x0 / w), 4), round(max(0, y0 / h), 4),
                            round(min(1, x1 / w), 4), round(min(1, y1 / h), 4)],
                    "teks": teks.strip(), "conf": round(conf, 3)})
    return out

def sha256_berkas(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for potong in iter(lambda: f.read(1 << 20), b""):
            h.update(potong)
    return h.hexdigest()

def ocr_video_sekali_jalan(video, fps, konf_min):
    """Mode lama (--sekali-jalan): OCR semua frame di memori; keluaran ditulis pemanggil di akhir."""
    nama, ocr = _cek_alat_dan_mesin()
    dur = _durasi(video)
    items = []
    with tempfile.TemporaryDirectory() as td:
        for i, fp in enumerate(_ekstrak_frame(video, fps, td)):
            t = round(i / fps, 2)
            for k in _kotak_dari_ocr(ocr, fp, konf_min):
                items.append({"t": t, **k})
    return items, dur or None, nama, None

def ocr_video_bertahap(video, out, fps, konf_min):
    """Perilaku bawaan: hasil per frame ditulis ke teks-layar.frame.jsonl (flush per frame) sehingga
    jalan yang terbunuh dapat DILANJUTKAN oleh perintah yang sama. Keadaan terikat sha256 berkas
    video + fps + konf-min + mesin; ikatan yang berbeda DITOLAK. SIGTERM/SIGINT menghentikan loop
    dengan anggun -> status parsial terbit berlabel, bukan hasil hilang.
    Mengembalikan (items, dur, mesin, meta); meta memuat ikatan + status lengkap/parsial."""
    nama, ocr = _cek_alat_dan_mesin()
    dur = _durasi(video)
    sha = sha256_berkas(video)
    os.makedirs(out, exist_ok=True)
    jalur_state = os.path.join(out, "teks-layar.frame.jsonl")
    ikatan = {"sha256": sha, "fps": fps, "konf_min": konf_min, "mesin": nama}
    selesai = {}
    if os.path.exists(jalur_state) and os.path.getsize(jalur_state) > 0:
        with open(jalur_state) as f:
            for baris in f:
                baris = baris.strip()
                if not baris: continue
                try: rec = json.loads(baris)
                except ValueError: continue  # baris terakhir tertulis sebagian saat proses terbunuh
                if "meta" in rec:
                    for k, v in ikatan.items():
                        if rec["meta"].get(k) != v:
                            gagal(f"keadaan bertahap {jalur_state} terikat {k}={rec['meta'].get(k)!r}, "
                                  f"jalan ini {v!r} — hapus berkas itu untuk mulai dari nol.")
                elif "t" in rec:
                    selesai.setdefault(rec["t"], rec["kotak"])
    berhenti = {"ya": False}
    def _tangani(sig, frm): berhenti["ya"] = True
    sig_lama = {s: signal.signal(s, _tangani) for s in (signal.SIGTERM, signal.SIGINT)}
    total = 0
    try:
        with tempfile.TemporaryDirectory() as td:
            frames = _ekstrak_frame(video, fps, td)
            total = len(frames)
            tulis_meta = not (os.path.exists(jalur_state) and os.path.getsize(jalur_state) > 0)
            with open(jalur_state, "a") as jf:
                if tulis_meta:
                    jf.write(json.dumps({"meta": {**ikatan, "video": video}}) + "\n"); jf.flush()
                for i, fp in enumerate(frames):
                    if berhenti["ya"]: break
                    t = round(i / fps, 2)
                    if t in selesai: continue
                    kotak = _kotak_dari_ocr(ocr, fp, konf_min)
                    selesai[t] = kotak
                    jf.write(json.dumps({"t": t, "kotak": kotak}, ensure_ascii=False) + "\n"); jf.flush()
    finally:
        for s, h in sig_lama.items(): signal.signal(s, h)
    items = []
    for t in sorted(selesai):
        for k in selesai[t]: items.append({"t": t, **k})
    lengkap = total > 0 and len(selesai) >= total and not berhenti["ya"]
    meta = {**ikatan, "video": video, "durasi": dur or None,
            "frame_selesai": len(selesai), "frame_total": total, "lengkap": lengkap}
    if selesai: meta["selesai_sampai"] = max(selesai)
    return items, dur or None, nama, meta

def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / u if u > 0 else 0.0

def mmss(t): return f"{int(t // 60):02d}:{t % 60:05.2f}"

def rentang(ts, langkah):
    """Gabung waktu sampel berurutan jadi daftar (awal, akhir, jumlah sampel)."""
    ts = sorted(set(ts)); out = []
    for t in ts:
        if out and t - out[-1][1] <= langkah * 1.5: out[-1][1] = t; out[-1][2] += 1
        else: out.append([t, t, 1])
    return out

def turunan(items, fps, pita, margin, ambang_kartu, dur):
    langkah = 1.0 / fps
    pita_batas = 1.0 - pita
    def subtitle(it): return (it["box"][1] + it["box"][3]) / 2 >= pita_batas
    baris = []; merah = False
    # (a)
    hit = []
    for it in items:
        alasan = [p.pattern for p in RE_KODE if p.search(it["teks"])] + [p.pattern for p in RE_KATA if p.search(it["teks"])]
        if alasan: hit.append((it, alasan))
    baris.append(f"(a) kebocoran_kode: {len(hit)} hit" + (" — kandidat TEMUAN MERAH (final hanya sesudah konfirmasi mata)" if hit else " — 0 hit (bukan bukti bersih; lihat catatan batas)"))
    for it, al in hit:
        baris.append(f"    {mmss(it['t'])}  \"{it['teks']}\"  (conf {it['conf']})  pola: {'; '.join(al)}")
    merah = bool(hit)
    # (b)
    per_t = {}
    for it in items: per_t.setdefault(it["t"], []).append(it)
    tabrak = []
    for t, lst in per_t.items():
        band = [i for i in lst if subtitle(i)]; lain = [i for i in lst if not subtitle(i)]
        if any(iou(b["box"], o["box"]) > 0 for b in band for o in lain): tabrak.append(t)
    rg = [r for r in rentang(tabrak, langkah) if r[2] >= 2]
    baris.append(f"(b) tabrakan_teks: {len(rg)} rentang (>=0,5 dtk, >=2 sampel berurutan)")
    for a, b, n in rg: baris.append(f"    {mmss(a)}–{mmss(b + langkah)}  ({n} sampel)")
    # (c)
    cand = [i for i in items if i["box"][0] <= margin or i["box"][2] >= 1 - margin or i["box"][1] <= margin]
    baris.append(f"(c) margin (<= {margin} dari tepi kiri/kanan/atas): {len(cand)} kandidat teks terpotong")
    seen = {}
    for i in cand: seen.setdefault(i["teks"], []).append(i["t"])
    for teks, ts in seen.items():
        r = rentang(ts, langkah)
        baris.append(f"    \"{teks}\"  " + ", ".join(f"{mmss(a)}–{mmss(b + langkah)}" for a, b, _ in r))
    # (d)
    non = {t for t, lst in per_t.items() if any(not subtitle(i) for i in lst)}
    total = dur if dur else (max(per_t) + langkah if per_t else 0)
    dtk = len(non) * langkah
    dpm = dtk / (total / 60) if total else 0
    luas = {}
    for t, lst in per_t.items():
        luas[t] = sum((i["box"][2] - i["box"][0]) * (i["box"][3] - i["box"][1]) for i in lst if not subtitle(i))
    kartu = sorted(t for t, a in luas.items() if a > ambang_kartu)
    run = 0; best = 0; prev = None
    for t in kartu:
        run = run + 1 if prev is not None and abs(t - prev - langkah) < 1e-6 else 1
        best = max(best, run); prev = t
    baris.append(f"(d) detik_teks_per_menit: {dpm:.1f} ({dtk:.1f} dtk teks non-subtitle / {total / 60:.2f} menit)")
    baris.append(f"    kartu_beruntun_terpanjang: {best} sampel = {best * langkah:.1f} dtk (luas > {ambang_kartu})")
    return baris, merah

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?"); ap.add_argument("--out")
    ap.add_argument("--dari-json", help="pakai teks-layar.json yang ada; lewati ffmpeg+OCR")
    ap.add_argument("--fps", type=float, default=2.0)
    ap.add_argument("--pita-bawah", type=float, default=0.125, help="pecahan tinggi bawah frame = pita subtitle")
    ap.add_argument("--margin", type=float, default=0.02)
    ap.add_argument("--ambang-kartu", type=float, default=0.05)
    ap.add_argument("--konf-min", type=float, default=0.5, help="buang bacaan OCR dengan conf di bawah ini")
    ap.add_argument("--sekali-jalan", action="store_true", help="mode lama: OCR semua di memori, keluaran hanya di akhir (bawaan sekarang: bertahap, dapat dilanjutkan)")
    ap.add_argument("--durasi", type=float, help="durasi video (dtk) untuk --dari-json; default dari sampel terakhir")
    a = ap.parse_args()
    meta = None
    if a.dari_json:
        if not os.path.exists(a.dari_json): gagal("berkas tidak ditemukan: " + a.dari_json)
        mentah = json.load(open(a.dari_json))
        if isinstance(mentah, dict): items = mentah.get("items", []); meta = mentah.get("meta")
        else: items = mentah  # format lama: daftar items polos
        dur = a.durasi; mesin = "dari-json"
        out = a.out or os.path.dirname(os.path.abspath(a.dari_json))
    else:
        if not a.video or not a.out: gagal("butuh <video> dan --out (atau --dari-json)")
        video = os.path.abspath(a.video)
        if not os.path.exists(video): gagal("berkas video tidak ditemukan: " + video)
        if a.sekali_jalan:
            items, dur, mesin, meta = ocr_video_sekali_jalan(video, a.fps, a.konf_min)
        else:
            items, dur, mesin, meta = ocr_video_bertahap(video, a.out, a.fps, a.konf_min)
        out = a.out
    os.makedirs(out, exist_ok=True)
    if not a.dari_json:
        if meta is not None:
            json.dump({"meta": meta, "items": items}, open(os.path.join(out, "teks-layar.json"), "w"), ensure_ascii=False, indent=1)
        else:
            json.dump(items, open(os.path.join(out, "teks-layar.json"), "w"), ensure_ascii=False, indent=1)
    baris, merah = turunan(items, a.fps, a.pita_bawah, a.margin, a.ambang_kartu, dur)
    kepala = [f"# teks-layar-ringkas — mesin: {mesin}; {len(items)} kotak teks; status [T] (terukur alat)",
              "# label bukti: [TERBUKTI-OCR] (teks terbaca mesin OCR pada timestamp; conf tercatat)"]
    if meta:
        kepala.append(f"# video: {meta.get('video')} — sha256 {meta.get('sha256')}")
        if meta.get("lengkap"):
            kepala.append(f"# status jalan: LENGKAP ({meta.get('frame_selesai')}/{meta.get('frame_total')} frame)")
        elif meta.get("lengkap") is False:
            kepala.append(f"# STATUS: PARSIAL s/d {mmss(meta.get('selesai_sampai', 0))} "
                          f"({meta.get('frame_selesai')}/{meta.get('frame_total')} frame) — turunan atas data sebagian; "
                          "jalankan ulang perintah yang sama untuk melanjutkan")
    if merah: kepala.append("# KANDIDAT TEMUAN MERAH: kode kerja internal terdeteksi di layar — final hanya sesudah konfirmasi mata")
    teks = "\n".join(kepala + baris) + "\n"
    open(os.path.join(out, "teks-layar-ringkas.txt"), "w").write(teks)
    print(teks, end="")

if __name__ == "__main__":
    main()
