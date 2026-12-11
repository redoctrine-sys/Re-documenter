#!/usr/bin/env python3
"""qc_aset_ulang.py — pelaksana G-AUTO `aset-ulang` video-creator (perbaikan tahap 3 Sonnet B3 + P4,
2026-12-03; doktrin: references/qc-dan-paket-review.md §1 baris `aset-ulang`, perbaikan C3/A5).

SATUAN HITUNG (perbaikan P4): satuan pemakaian BUKAN berkas, melainkan ISI yang tampil:
  - still  : satu satuan per kelompok gambar-sama (sha256 sama ATAU dhash frame Hamming < 6);
             tiap segmen still = 1 pemakaian satuan itu.
  - klip   : satu satuan per (sha256, rentang waktu sumber) — rentang [src_in, src_in+dur) yang
             TUMPANG TINDIH dari berkas yang sama = satuan yang sama; rentang BERBEDA dari satu
             berkas video panjang yang sah adalah satuan BERBEDA (tidak dihukum). Tiap segmen
             dalam satu satuan rentang = 1 pemakaian satuan itu.
FAIL bila satu satuan tampil di > 2 segmen, KECUALI:
  - pengecualian tertulis di production.json: "aset_ulang_pengecualian":
    [{"sha256": "<hex>", "crop_detail": true, "klaim_berbeda": true}] (kedua bendera wajib true), atau
  - segmen adalah kemunculan perangkat berulang TERDAFTAR di shot_plan (perangkat[].kemunculan).
Pengecualian/perangkat tidak menghapus temuan — ia menurunkannya ke WARN yang terlihat di laporan.

Pakai: python3 qc_aset_ulang.py --project project.json [--production production.json]
       [--shot-plan shot_plan.json] [--out laporan.json]
Kode keluar: 0 = 0 FAIL · 1 = ada FAIL · 2 = masukan hilang.
Hanya pustaka standar + ffmpeg/ffprobe (ekstraksi frame untuk dhash).
"""
import argparse, hashlib, json, os, subprocess, sys, tempfile

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def dhash_berkas(path, src_in=0.0, is_clip=False):
    """dhash 64-bit dari frame pertama (still: gambarnya; klip: frame di src_in), lewat ffmpeg mentah 9x8 abu."""
    with tempfile.TemporaryDirectory() as td:
        png = os.path.join(td, "f.png")
        if is_clip:
            r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{src_in:.3f}", "-i", path,
                                "-frames:v", "1", png], capture_output=True, text=True, stdin=subprocess.DEVNULL)
            if r.returncode or not os.path.exists(png): return None
            src = png
        else:
            src = path
        r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
                            "-vf", "scale=9:8,format=gray", "-f", "rawvideo", "-"], capture_output=True, stdin=subprocess.DEVNULL)
        raw = r.stdout
        if len(raw) < 72: return None
        bits = 0
        for y in range(8):
            for x in range(8):
                bits = (bits << 1) | (1 if raw[y * 9 + x] > raw[y * 9 + x + 1] else 0)
        return bits

def hamming(a, b): return bin(a ^ b).count("1")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True); ap.add_argument("--production"); ap.add_argument("--shot-plan"); ap.add_argument("--out")
    x = ap.parse_args()
    if not os.path.exists(x.project): print("GAGAL: project tidak ditemukan:", x.project, file=sys.stderr); sys.exit(2)
    proj = json.load(open(x.project, encoding="utf-8"))
    prod = json.load(open(x.production, encoding="utf-8")) if x.production and os.path.exists(x.production) else {}
    pengecualian = {str(e.get("sha256") or "").lower(): e for e in prod.get("aset_ulang_pengecualian", [])}
    perangkat_shots = set()
    if x.shot_plan and os.path.exists(x.shot_plan):
        plan = json.load(open(x.shot_plan, encoding="utf-8"))
        for p in plan.get("perangkat", []) or []:
            perangkat_shots.update(p.get("kemunculan") or [])
    segs = []
    sha_cache, dh_cache = {}, {}
    for i, s in enumerate(proj.get("segments", [])):
        t = s.get("type")
        if t == "color": continue
        if t == "parallax":
            src = (s.get("layers") or [{}])[0].get("src"); is_clip = False
        else:
            src = s.get("src"); is_clip = t in ("clip", "freeze")
        if not src or not os.path.exists(src):
            print(f"GAGAL: segmen {i} src hilang: {src}", file=sys.stderr); sys.exit(2)
        if src not in sha_cache: sha_cache[src] = sha256_file(src)
        key_dh = (src, float(s.get("src_in", 0.0)) if is_clip else 0.0)
        if key_dh not in dh_cache: dh_cache[key_dh] = dhash_berkas(src, key_dh[1], is_clip)
        segs.append({"i": i, "shot": s.get("_shot"), "type": t, "src": src, "sha": sha_cache[src],
                     "dhash": dh_cache[key_dh], "src_in": float(s.get("src_in", 0.0)), "dur": float(s.get("dur", 0.0)),
                     "perangkat": s.get("_shot") in perangkat_shots})
    # ---- satuan still: kelompokkan (sha sama / dhash < 6), abaikan segmen perangkat
    stills = [s for s in segs if s["type"] not in ("clip", "freeze")]
    groups = []   # [{sha_utama, dhash, anggota:[idx segmen], shas:set}]
    for s in stills:
        if s["perangkat"]: continue
        g = next((g for g in groups if s["sha"] in g["shas"] or (s["dhash"] is not None and g["dhash"] is not None and hamming(s["dhash"], g["dhash"]) < 6)), None)
        if g is None: g = {"sha_utama": s["sha"], "dhash": s["dhash"], "anggota": [], "shas": set()}; groups.append(g)
        g["anggota"].append(s["i"]); g["shas"].add(s["sha"])
    # ---- satuan klip: per sha, kelompokkan rentang tumpang tindih
    clips = {}
    for s in segs:
        if s["type"] not in ("clip", "freeze") or s["perangkat"]: continue
        clips.setdefault(s["sha"], []).append(s)
    satuan = []   # {jenis, kunci, n, segmen:[i], shas}
    for g in groups: satuan.append({"jenis": "still", "kunci": g["sha_utama"][:12], "n": len(g["anggota"]), "segmen": g["anggota"], "shas": g["shas"]})
    for sha, lst in clips.items():
        lst.sort(key=lambda s: s["src_in"]); clusters = []
        for s in lst:
            a, b = s["src_in"], s["src_in"] + s["dur"]
            c = next((c for c in clusters if a < c["akhir"] - 1e-6 and b > c["awal"] + 1e-6), None)
            if c is None: c = {"awal": a, "akhir": b, "anggota": []}; clusters.append(c)
            c["anggota"].append(s["i"]); c["awal"] = min(c["awal"], a); c["akhir"] = max(c["akhir"], b)
        for c in clusters:
            satuan.append({"jenis": "klip", "kunci": f"{sha[:12]}@{c['awal']:.1f}-{c['akhir']:.1f}s", "n": len(c["anggota"]), "segmen": c["anggota"], "shas": {sha}})
    gagal, peringatan = [], []
    for u in satuan:
        if u["n"] <= 2: continue
        exc = next((pengecualian[sh] for sh in u["shas"] if sh in pengecualian and pengecualian[sh].get("crop_detail") and pengecualian[sh].get("klaim_berbeda")), None)
        baris = f"satuan {u['jenis']} {u['kunci']}: {u['n']}x tampil (segmen {u['segmen']}) — batas 2x"
        (peringatan if exc else gagal).append(baris + (" — tercakup pengecualian tertulis (crop_detail + klaim berbeda)" if exc else ""))
    n_perangkat = sum(1 for s in segs if s["perangkat"])
    status = "FAIL" if gagal else ("WARN" if peringatan else "PASS")
    detail = "; ".join(gagal + peringatan) or f"{len(satuan)} satuan isi, semua <= 2x tampil ({len(segs)} segmen diperiksa, {n_perangkat} segmen perangkat terdaftar dikecualikan)"
    res = [{"id": "aset-ulang", "status": status, "detail": detail,
            "bukti": {"satuan": [{"jenis": u["jenis"], "kunci": u["kunci"], "n": u["n"], "segmen": u["segmen"]} for u in satuan if u["n"] > 1]}}]
    for r in res: print(f"{r['status']:<6} {r['id']:<16} {r['detail']}")
    if x.out: json.dump({"cek": res}, open(x.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(1 if gagal else 0)

if __name__ == "__main__":
    main()
