#!/usr/bin/env python3
"""align.py — isi durasi tiap adegan dari VO TERUKUR (bukan dari tebakan).

Dua mode:

1) Manifest (utama, mengikuti kontrak repo): adegan memuat `baris` = daftar
   ID baris naskah (S01, S02, ...). Durasi adegan = jumlah (durasi_dtk + jeda
   sesudah) semua unit miliknya di vo-manifest.json, ditambah `napas` opsional
   (detik tanpa narasi yang dianggarkan shot list). Juga merakit satu trek VO
   `vo-rakit.wav` dengan hening sesuai jeda, lalu menulisnya ke meta.audio.vo.

     python3 align.py plan.json --manifest vo-manifest.json --vo-dir vo/

2) Satu berkas VO (cepat, untuk draf): adegan memuat `narasi` (teks). Durasi
   VO dibagi proporsional jumlah kata narasi tiap adegan. Hasilnya PERKIRAAN —
   ditandai `durasi_asal: "proporsional-kata"` dan tidak boleh lolos G-RENDER
   untuk master.

     python3 align.py plan.json --vo film.wav

Menulis plan.aligned.json (atau --out). Tidak menghitung ulang timing lain:
manifest adalah satu-satunya penggaris waktu (redoctrine-video §4 butir 3).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile


def durasi_audio(path: str) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                          "default=nw=1:nk=1", path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def jeda_unit(u: dict) -> float:
    for k in ("jeda_sesudah_terukur", "jeda_sesudah_rancang"):
        v = u.get(k)
        if isinstance(v, (int, float)) and v > 0:
            return float(v)
    return 0.0


def mode_manifest(plan: dict, manifest: dict, vo_dir: str, dasar: str) -> list[str]:
    catatan = []
    unit = {u["id_baris"]: u for u in manifest["unit"]}
    dipakai = set()
    urutan = []
    for sc in plan["adegan"]:
        total = 0.0
        for b in sc.get("baris", []):
            if b not in unit:
                raise SystemExit(f"{sc['id']}: ID baris {b} tidak ada di manifest")
            if b in dipakai:
                raise SystemExit(f"{sc['id']}: ID baris {b} dipakai dua adegan")
            dipakai.add(b)
            u = unit[b]
            total += float(u["durasi_dtk"]) + jeda_unit(u)
            urutan.append((u, jeda_unit(u)))
        napas = float(sc.get("napas", 0))
        if napas:
            urutan.append((None, napas))
        if total + napas <= 0:
            raise SystemExit(f"{sc['id']}: tidak punya baris maupun napas — durasi tidak bisa ditentukan")
        sc["durasi"] = round(total + napas, 3)
        sc["durasi_asal"] = "vo-manifest"
    sisa = [b for b in unit if b not in dipakai]
    if sisa:
        catatan.append(f"PERINGATAN: {len(sisa)} baris manifest tidak dipetakan ke adegan: {', '.join(sisa[:10])}")
    # rakit trek VO: unit + hening sesuai jeda/napas, urut adegan
    rakit = os.path.join(dasar, "vo-rakit.wav")
    with tempfile.TemporaryDirectory() as td:
        daftar = []
        for i, (u, jeda) in enumerate(urutan):
            if u is not None:
                daftar.append(os.path.abspath(os.path.join(vo_dir, u["berkas"])))
            if jeda > 0:
                sil = os.path.join(td, f"sil{i}.wav")
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                                "anullsrc=r=48000:cl=mono", "-t", f"{jeda:.3f}", sil], check=True)
                daftar.append(sil)
        lst = os.path.join(td, "list.txt")
        with open(lst, "w", encoding="utf-8") as f:
            for p in daftar:
                f.write(f"file '{p}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                        "-ar", "48000", "-ac", "1", rakit], check=True)
    plan["meta"].setdefault("audio", {})["vo"] = os.path.basename(rakit)
    total_plan = sum(s["durasi"] for s in plan["adegan"])
    total_vo = durasi_audio(rakit)
    catatan.append(f"total adegan {total_plan:.2f} dtk vs trek VO {total_vo:.2f} dtk (selisih {total_vo - total_plan:+.2f})")
    return catatan


def mode_proporsional(plan: dict, vo: str) -> list[str]:
    dur = durasi_audio(vo)
    kata = [len(sc.get("narasi", "").split()) for sc in plan["adegan"]]
    napas = [float(sc.get("napas", 0)) for sc in plan["adegan"]]
    bicara = dur - sum(napas)
    if sum(kata) == 0 or bicara <= 0:
        raise SystemExit("mode proporsional butuh `narasi` per adegan dan VO lebih panjang dari total napas")
    for sc, k, n in zip(plan["adegan"], kata, napas):
        sc["durasi"] = round(bicara * k / sum(kata) + n, 3)
        sc["durasi_asal"] = "proporsional-kata"
    plan["meta"].setdefault("audio", {})["vo"] = vo
    return [f"PERKIRAAN: VO {dur:.2f} dtk dibagi per kata. Untuk master, ukur VO per baris (produksi-vo) "
            "lalu jalankan mode --manifest."]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--manifest")
    ap.add_argument("--vo-dir")
    ap.add_argument("--vo")
    ap.add_argument("--out")
    a = ap.parse_args()
    with open(a.plan, encoding="utf-8") as f:
        plan = json.load(f)
    dasar = os.path.dirname(os.path.abspath(a.plan))
    if a.manifest:
        with open(a.manifest, encoding="utf-8") as f:
            man = json.load(f)
        catatan = mode_manifest(plan, man, a.vo_dir or os.path.dirname(os.path.abspath(a.manifest)), dasar)
    elif a.vo:
        catatan = mode_proporsional(plan, a.vo)
    else:
        ap.error("pakai --manifest (utama) atau --vo (draf)")
    out = a.out or os.path.splitext(a.plan)[0] + ".aligned.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
    for c in catatan:
        print(c)
    print("->", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
