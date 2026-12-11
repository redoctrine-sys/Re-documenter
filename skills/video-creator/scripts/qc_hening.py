#!/usr/bin/env python3
"""qc_hening.py — pelaksana G-AUTO `hening` video-creator (perbaikan tahap 3 Sonnet B3, 2026-12-03;
doktrin: references/qc-dan-paket-review.md §1 baris "Hening digital" + lane-a-dokumenter.md §6,
perbaikan C4/A6). Menutup lubang P3: deklarasi `hening` di project.json sebelumnya tidak dirujuk
renderer sama sekali (bed tetap berbunyi) dan tidak ada pemeriksa yang menangkapnya.

Aturan (persis doktrin):
  - Rentang hening digital (silencedetect, bawaan noise=-50 dB, dur >= 0,3 dtk) yang TIDAK
    tercakup deklarasi `hening` = FAIL (hening tak terencana).
  - Rentang `hening` TERDEKLARASI (dari --project project.json["hening"] atau --hening berkas):
    wajib terwujud di final sebagai kesenyapan ~-60 dB — level rata-rata (volumedetect) pada
    rentang itu harus <= -45 dB; lebih keras dari itu = FAIL "deklarasi tidak terwujud (bed tetap
    berbunyi)". Level digital zero (-inf) = FAIL juga: hening terancang bukan digital zero.
  - Deklarasi yang terwujud dilaporkan sebagai PASS terdeklarasi (terlihat, bukan PASS diam-diam).
  - Rentang fade master (`audio.master.fade_out` di project.json, bila --project diberikan) adalah
    deklarasi juga: hening digital yang tercakup jendela fade akhir itu dilaporkan sebagai fade
    terdeklarasi, bukan FAIL (ditemukan pada render resmi uji 2026-12-03: ekor fade 1,1 dtk).

Pakai: python3 qc_hening.py --video final.mp4 [--project project.json] [--hening hening.json]
       [--ambang-db -50] [--min-dur 0.3] [--out laporan.json]
Kode keluar: 0 = 0 FAIL · 1 = ada FAIL · 2 = masukan hilang.
Hanya pustaka standar + ffmpeg.
"""
import argparse, json, os, re, subprocess, sys

def run_ff(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats"] + args, capture_output=True, text=True, stdin=subprocess.DEVNULL)

def deteksi_hening(video, ambang_db, min_dur):
    r = run_ff(["-i", video, "-af", f"silencedetect=noise={ambang_db}dB:d={min_dur}", "-f", "null", "-"])
    spans, mulai = [], None
    for baris in r.stderr.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", baris)
        if m: mulai = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+)", baris)
        if m and mulai is not None: spans.append((mulai, float(m.group(1)))); mulai = None
    return spans

def level_rentang(video, a, b):
    """mean_volume (dB) pada [a,b) lewat volumedetect; -inf bila digital zero / tak terukur."""
    r = run_ff(["-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", video, "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"mean_volume: (-?[\d.]+|-inf) dB", r.stderr)
    if not m: return None
    return float("-inf") if m.group(1) == "-inf" else float(m.group(1))

def tumpang(a0, a1, b0, b1): return max(0.0, min(a1, b1) - max(a0, b0))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", required=True); ap.add_argument("--project"); ap.add_argument("--hening")
    ap.add_argument("--ambang-db", type=float, default=-50.0); ap.add_argument("--min-dur", type=float, default=0.3)
    ap.add_argument("--out")
    x = ap.parse_args()
    if not os.path.exists(x.video): print("GAGAL: video tidak ditemukan:", x.video, file=sys.stderr); sys.exit(2)
    deklarasi, fade = [], None
    if x.hening and os.path.exists(x.hening):
        data = json.load(open(x.hening, encoding="utf-8"))
        deklarasi = data.get("hening", []) if isinstance(data, dict) else data
    if x.project and os.path.exists(x.project):
        proj = json.load(open(x.project, encoding="utf-8"))
        if not deklarasi: deklarasi = proj.get("hening", []) or []
        mf = ((proj.get("audio") or {}).get("master") or {}).get("fade_out")
        if mf: fade = (float(mf["start"]), float(mf["start"]) + float(mf["dur"]))
    deklarasi = [(float(d["at"]), float(d["at"]) + float(d["dur"])) for d in deklarasi]
    spans = deteksi_hening(x.video, x.ambang_db, x.min_dur)
    gagal, lolos = [], []
    for a, b in spans:
        tercakup = any(tumpang(a, b, d0, d1) >= 0.5 * (b - a) for d0, d1 in deklarasi)
        if not tercakup and fade and tumpang(a, b, fade[0], fade[1]) >= 0.5 * (b - a):
            lolos.append(f"hening digital {a:.2f}–{b:.2f} dtk tercakup fade master terdeklarasi ({fade[0]:.2f}–{fade[1]:.2f})")
            tercakup = True
        if not tercakup: gagal.append(f"hening digital {a:.2f}–{b:.2f} dtk ({b - a:.2f} dtk) TANPA deklarasi — hening tak terencana")
    for d0, d1 in deklarasi:
        lvl = level_rentang(x.video, d0, d1)
        terdeteksi = any(tumpang(d0, d1, a, b) > 0 for a, b in spans)
        if lvl is None: gagal.append(f"hening terdeklarasi {d0:.2f}–{d1:.2f}: level tidak terukur")
        elif lvl == float("-inf"): gagal.append(f"hening terdeklarasi {d0:.2f}–{d1:.2f}: DIGITAL ZERO — hening terancang harus ~-60 dB, bukan nol digital")
        elif lvl > -45.0: gagal.append(f"hening terdeklarasi {d0:.2f}–{d1:.2f}: level terukur {lvl:.1f} dB — deklarasi TIDAK terwujud di final (bed tetap berbunyi)")
        else: lolos.append(f"hening terdeklarasi {d0:.2f}–{d1:.2f}: terwujud, level {lvl:.1f} dB" + ("" if terdeteksi else " (di bawah ambang deteksi rentang; level terukur yang dipakai)"))
    status = "FAIL" if gagal else "PASS"
    detail = "; ".join(gagal + lolos) or f"tidak ada hening digital >= {x.min_dur} dtk dan tidak ada deklarasi — bersih"
    res = [{"id": "hening", "status": status, "detail": detail,
            "bukti": {"rentang_terdeteksi": [[round(a, 2), round(b, 2)] for a, b in spans], "deklarasi": [[round(a, 2), round(b, 2)] for a, b in deklarasi]}}]
    for r in res: print(f"{r['status']:<6} {r['id']:<16} {r['detail']}")
    if x.out: json.dump({"cek": res}, open(x.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(1 if gagal else 0)

if __name__ == "__main__":
    main()
