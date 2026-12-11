#!/usr/bin/env python3
"""ukur_video.py — mesin ukur video-analyzer (Tahap 1): metadata, deteksi adegan, pacing, frame dedup, grid kontak.

Dipanen dari pipeline ukur produksi Fern (2026-12-02, terbukti pada 3 video) dan dibersihkan dari bagian unduh/transkrip:
bahan masuk adalah berkas video LOKAL. Semua timestamp berasal dari tool (ffprobe/ffmpeg), tidak pernah dari pembacaan model.

Pakai: python3 -I ukur_video.py <video> --out <folder-kerja> [--threshold 0.35] [--max-frames 130] [--detector ffmpeg|scenedetect]
Menghasilkan di <folder-kerja>: meta.txt · scenes.csv · pacing.txt · frames/frame_XXXX.jpg + frames/times.txt · grids/grid_XX.jpg
Butuh: ffmpeg/ffprobe di PATH; Python 3 dengan Pillow + imagehash (pip install Pillow imagehash).
Skrip memeriksa semua prasyarat itu di AWAL dan berhenti dengan pesan jelas bila ada yang kurang.
Mode --detector scenedetect memakai PySceneDetect (BSD-3-Clause) ContentDetector (ambang 27,0, skala HSV 0–255):
format keluaran sama dengan mode ffmpeg, tetapi angka cut boleh berbeda. PySceneDetect OPSIONAL —
hanya diperiksa (dan dituntut terpasang) bila mode itu dipilih; mode ffmpeg adalah baku dan keluarannya tidak berubah.
Keluaran teks (meta/pacing/scenes/times) deterministik: dua kali jalan pada berkas yang sama menghasilkan berkas yang sama.
"""
import argparse, json, math, os, re, shutil, statistics, subprocess, sys

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

SD_THRESHOLD = 27.0  # ambang ContentDetector PySceneDetect (skala HSV 0-255; nilai default pustaka)

def detect_cuts_scenedetect(video, dur):
    """Daftar waktu cut dari PySceneDetect ContentDetector — format sama dengan jalur ffmpeg."""
    from scenedetect import SceneManager, open_video
    from scenedetect.detectors import ContentDetector
    vid = open_video(video)
    sm = SceneManager()
    sm.add_detector(ContentDetector(threshold=SD_THRESHOLD))
    sm.detect_scenes(vid)
    starts = [start.seconds for start, _end in sm.get_scene_list()]
    return sorted(set(round(c, 2) for c in starts[1:] if 0.05 < c < dur - 0.05))

def dist_lines(gaps):
    """Distribusi panjang shot (perbaikan C8/V-2): baris teks untuk pacing.txt. Stdlib saja, deterministik."""
    if not gaps: return []
    g = sorted(gaps)
    def pct(q):  # persentil interpolasi linear
        k = (len(g) - 1) * q; lo = int(k); hi = min(lo + 1, len(g) - 1)
        return g[lo] + (g[hi] - g[lo]) * (k - lo)
    p10, p50, p90 = pct(.1), pct(.5), pct(.9)
    mu = statistics.mean(g); cv = (statistics.pstdev(g) / mu) if mu else 0.0
    out = [f"shots <1s: {sum(x < 1 for x in g)}", f"shots >=10s: {sum(x >= 10 for x in g)}",
           f"shots >=20s: {sum(x >= 20 for x in g)}", f"shot length p10/p50/p90: {p10:.2f}/{p50:.2f}/{p90:.2f}s",
           f"cv shot length: {cv:.2f}"]
    out.append(f"bimodality p90/p10: {p90 / p10:.2f}" if p10 > 0 else "bimodality p90/p10: n/a (p10=0)")
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--out", required=True)
    ap.add_argument("--threshold", type=float, default=0.35, help="ambang deteksi adegan ffmpeg (default 0,35 — nilai terbukti pipeline Fern)")
    ap.add_argument("--max-frames", type=int, default=130)
    ap.add_argument("--detector", choices=["ffmpeg", "scenedetect"], default="ffmpeg",
                    help="mesin deteksi adegan: ffmpeg = baku (keluaran tidak berubah); scenedetect = PySceneDetect ContentDetector (opsional, format sama, angka cut boleh beda)")
    a = ap.parse_args()
    video = os.path.abspath(a.video)
    if not os.path.exists(video):
        print("GAGAL: berkas video tidak ditemukan:", video, file=sys.stderr); sys.exit(2)
    # ---------- prasyarat (gagal awal, sebelum kerja apa pun) ----------
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            print(f"GAGAL: {tool} tidak ditemukan di PATH — pasang ffmpeg dulu.", file=sys.stderr); sys.exit(2)
    try:
        import imagehash  # noqa: F401
        from PIL import Image  # noqa: F401
    except ImportError as e:
        print("GAGAL: butuh Pillow + imagehash (pip install Pillow imagehash):", e, file=sys.stderr); sys.exit(2)
    if a.detector == "scenedetect":
        try:
            import scenedetect  # noqa: F401
        except ImportError as e:
            print("GAGAL: mode --detector scenedetect butuh PySceneDetect (pip install scenedetect):", e, file=sys.stderr); sys.exit(2)
    WORK = a.out; FRAMES = os.path.join(WORK, "frames"); GRIDS = os.path.join(WORK, "grids")
    os.makedirs(FRAMES, exist_ok=True); os.makedirs(GRIDS, exist_ok=True)
    TH = a.threshold

    # ---------- metadata (ffprobe) ----------
    probe = run(["ffprobe", "-v", "error", "-show_entries",
                 "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate", "-of", "json", video])
    meta = json.loads(probe.stdout)
    dur = float(meta["format"]["duration"])
    vstream = next(s for s in meta["streams"] if s["codec_type"] == "video")
    with open(os.path.join(WORK, "meta.txt"), "w") as f:
        f.write(f"file: {os.path.basename(video)}\nduration_s: {dur:.2f}\n"
                f"resolution: {vstream['width']}x{vstream['height']}\nfps: {vstream['r_frame_rate']}\n"
                f"codec: {vstream['codec_name']}\nscene_threshold: {SD_THRESHOLD if a.detector == 'scenedetect' else TH}\n")
        if a.detector == "scenedetect":
            f.write("detector: scenedetect (PySceneDetect ContentDetector)\n")
    print(f"meta ok: {dur:.0f}s | {vstream['width']}x{vstream['height']}")

    # ---------- deteksi adegan -> cuts ----------
    if a.detector == "scenedetect":
        cuts = detect_cuts_scenedetect(video, dur)
    else:
        raw = os.path.join(WORK, "cuts_raw.txt")
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", video,
             "-vf", f"select='gt(scene,{TH})',metadata=print:file={raw}", "-an", "-f", "null", "-"])
        cuts = []
        if os.path.exists(raw):
            for line in open(raw):
                m = re.search(r"pts_time:([0-9.]+)", line)
                if m: cuts.append(float(m.group(1)))
        cuts = sorted(set(round(c, 2) for c in cuts if 0.05 < c < dur - 0.05))
    print(f"cuts terdeteksi: {len(cuts)}")

    # ---------- pacing.txt (format tetap skill; spesifikasi references/breakdown-pacing.md) ----------
    bounds = [0.0] + cuts + [dur]
    gaps = [round(bounds[i + 1] - bounds[i], 2) for i in range(len(bounds) - 1)]
    avg = statistics.mean(gaps) if gaps else 0.0
    med = statistics.median(gaps) if gaps else 0.0
    li = gaps.index(max(gaps)) if gaps else 0
    flags = []
    if dur >= 5 and (not cuts or cuts[0] > 3): flags.append("slow-open: no visual change in the first 3s")
    if gaps and avg > 4: flags.append("static or slow pace: few cuts")
    if gaps and avg < 0.7: flags.append("very fast cuts: may feel frantic")
    if not cuts: flags.append("no cuts detected: single continuous shot")
    with open(os.path.join(WORK, "pacing.txt"), "w") as f:
        f.write(f"PACING (cut rhythm from {'PySceneDetect ContentDetector' if a.detector == 'scenedetect' else 'ffmpeg scene detection'}; heuristic, not a true motion read)\n")
        f.write(f"duration: {dur:.1f}s\ncuts detected: {len(cuts)}\n")
        f.write(f"first cut at: {cuts[0]}s\n" if cuts else "first cut at: none\n")
        f.write(f"avg time between cuts: {avg:.2f}s\nmedian gap: {med:.2f}s\n")
        f.write(f"cuts per minute: {len(cuts) / (dur / 60):.1f}\n")
        if gaps:
            f.write(f"longest static stretch: {max(gaps):.2f}s (from {bounds[li]:.1f}s to {bounds[li + 1]:.1f}s)\n")
            f.write(f"shortest gap: {min(gaps):.2f}s\n")
        for l in dist_lines(gaps): f.write(l + "\n")
        f.write("flags: " + ("; ".join(flags) if flags else "none, pacing looks normal") + "\n")
    with open(os.path.join(WORK, "scenes.csv"), "w") as f:
        f.write("shot,start_s,end_s,duration_s\n")
        for i in range(len(bounds) - 1):
            f.write(f"{i + 1},{bounds[i]:.2f},{bounds[i + 1]:.2f},{bounds[i + 1] - bounds[i]:.2f}\n")

    # ---------- titik sampling frame: 0 + tiap cut (+0,15 dtk masuk shot baru); fallback interval bila cut sedikit ----------
    points = [0.0] + [min(c + 0.15, dur - 0.1) for c in cuts]
    if len(cuts) < 10:
        t = 5.0
        while t < dur:
            points.append(t); t += 10.0
        points = sorted(set(round(p, 2) for p in points))
    raw_frames = []
    for i, t in enumerate(points):
        out = os.path.join(FRAMES, f"raw_{i:04d}.jpg")
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", video,
             "-frames:v", "1", "-q:v", "4", out])
        if os.path.exists(out): raw_frames.append((t, out))

    # ---------- dedup dhash (Hamming < 6 dari frame tersimpan sebelumnya) ----------
    try:
        import imagehash
        from PIL import Image, ImageDraw
    except ImportError as e:
        print("GAGAL: butuh Pillow + imagehash untuk dedup/grid:", e, file=sys.stderr); sys.exit(2)
    kept, last_hash, dropped = [], None, 0
    for t, path in raw_frames:
        try: h = imagehash.dhash(Image.open(path))
        except Exception: continue
        if last_hash is not None and (h - last_hash) < 6:
            dropped += 1; os.remove(path); continue
        kept.append((t, path)); last_hash = h
    print(f"frame sesudah dedup: {len(kept)} (dibuang {dropped})")
    if len(kept) > a.max_frames:
        step = len(kept) / a.max_frames
        idx = sorted(set(int(i * step) for i in range(a.max_frames)))
        keep_set = set(idx); new_kept = []
        for j, (t, p) in enumerate(kept):
            if j in keep_set: new_kept.append((t, p))
            else: os.remove(p)
        print(f"cap {a.max_frames}: {len(kept)} -> {len(new_kept)}")
        kept = new_kept
    final = []
    for i, (t, p) in enumerate(kept):
        dst = os.path.join(FRAMES, f"frame_{i:04d}.jpg")
        os.rename(p, dst); final.append((t, dst))
    with open(os.path.join(FRAMES, "times.txt"), "w") as f:
        for i, (t, _) in enumerate(final):
            f.write(f"frame_{i:04d}.jpg {t:.2f}\n")

    # ---------- grid kontak 4x4 bertlabel waktu ----------
    CELL_W, CELL_H, COLS, ROWS = 384, 216, 4, 4
    per = COLS * ROWS
    for g in range(math.ceil(len(final) / per)):
        chunk = final[g * per:(g + 1) * per]
        sheet = Image.new("RGB", (COLS * CELL_W, ROWS * (CELL_H + 18)), "black")
        d = ImageDraw.Draw(sheet)
        for j, (t, p) in enumerate(chunk):
            im = Image.open(p).convert("RGB"); im.thumbnail((CELL_W, CELL_H))
            x, y = (j % COLS) * CELL_W, (j // COLS) * (CELL_H + 18)
            sheet.paste(im, (x, y + 18))
            mm, ss = divmod(int(t), 60)
            d.text((x + 4, y + 3), f"{mm:02d}:{ss:02d}  frame_{g * per + j:04d}", fill=(255, 255, 0))
        sheet.save(os.path.join(GRIDS, f"grid_{g:02d}.jpg"), quality=82)
    print(f"grids: {math.ceil(len(final) / per)}")
    print(f"SELESAI: frames={len(final)} cuts={len(cuts)} -> {WORK}")

if __name__ == "__main__":
    main()
