#!/usr/bin/env python3
"""render.py — plan.json -> MP4 (explainer-kode).

Pemakaian:
  python3 render.py plan.json --cek                 # lint kontrak saja
  python3 render.py plan.json --still s03 --t 1.5   # satu frame PNG untuk review gaya
  python3 render.py plan.json --preview             # setengah resolusi, cepat
  python3 render.py plan.json -o film.mp4           # master (+ audio bila meta.audio ada)
  python3 render.py plan.json --adegan s02,s03      # hanya adegan tertentu

Kode keluar 1 bila lint gagal atau render gagal.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gaya_case_file  # noqa: E402,F401  (mendaftarkan adegan)
import gaya_peta_data  # noqa: E402,F401
from ek_adegan import PALET, REGISTRI, Ctx  # noqa: E402
from ek_core import PenulisVideo, grain, ukuran, vignette  # noqa: E402

KELUARGA = {
    "peta-data": {"judul_bab", "peta_sorot", "peta_rute", "angka_besar", "grafik_garis", "kutipan_sorot", "foto_belah"},
    "case-file": {"berkas_judul", "potongan_objek", "papan_bukti", "angka_tebusan", "kartu_fig", "foto_belah",
                  "kutipan_sorot", "peta_rute"},
}


def lint(plan: dict) -> list[str]:
    err = []
    meta = plan.get("meta", {})
    gaya = meta.get("gaya")
    if gaya not in PALET:
        err.append(f"meta.gaya harus salah satu dari {sorted(PALET)} (dapat: {gaya!r})")
    if meta.get("format", "16:9") not in ("16:9", "9:16"):
        err.append("meta.format harus 16:9 atau 9:16")
    ids = set()
    for i, sc in enumerate(plan.get("adegan", [])):
        tag = sc.get("id", f"#{i}")
        if tag in ids:
            err.append(f"{tag}: id adegan ganda")
        ids.add(tag)
        if sc.get("tipe") not in REGISTRI:
            err.append(f"{tag}: tipe tidak dikenal {sc.get('tipe')!r}")
        elif gaya in KELUARGA and sc["tipe"] not in KELUARGA[gaya]:
            err.append(f"{tag}: tipe {sc['tipe']} bukan milik gaya {gaya} (satu film = satu gaya, SKILL.md L2)")
        if not isinstance(sc.get("durasi"), (int, float)) or sc["durasi"] <= 0:
            err.append(f"{tag}: durasi belum ada/<=0 (jalankan align.py setelah VO terukur, atau isi estimasi)")
        if sc.get("tipe") in ("peta_sorot", "peta_rute") and not sc.get("peta", {}).get("geojson"):
            if not sc.get("peta", {}).get("uji_gaya"):
                err.append(f"{tag}: peta tanpa geojson nyata — isi peta.geojson+bbox, atau tandai peta.uji_gaya=true "
                           "(hanya untuk uji gaya, tidak boleh lolos G-RENDER)")
        if sc.get("tipe") in ("peta_sorot", "angka_besar", "grafik_garis") and not sc.get("sumber"):
            err.append(f"{tag}: angka/data tanpa `sumber` — setiap angka di layar wajib bersumber (L3)")
    if not plan.get("adegan"):
        err.append("adegan[] kosong")
    return err


def buat_ctx(plan: dict, path_plan: str, preview: bool) -> Ctx:
    meta = plan["meta"]
    W, H = ukuran(meta.get("format", "16:9"), preview)
    palet = dict(PALET[meta["gaya"]])
    palet.update(meta.get("palet", {}))
    return Ctx(W=W, H=H, fps=int(meta.get("fps", 30)), gaya=meta["gaya"],
               dasar=os.path.dirname(os.path.abspath(path_plan)), palet=palet)


def frame(sc: dict, t: float, ctx: Ctx):
    img = REGISTRI[sc["tipe"]](sc, t, ctx)
    if ctx.gaya == "peta-data":
        img = grain(img, t, ctx.palet["grain"])
    img = vignette(img, ctx.palet["vignette"])
    return img


def render_potongan(arg) -> str:
    sc, ctx, path, crf = arg
    tulis = PenulisVideo(path, ctx.W, ctx.H, ctx.fps, crf=crf)
    nf = round(sc["durasi"] * ctx.fps)
    for i in range(nf):
        tulis.tulis(frame(sc, i / ctx.fps, ctx))
    tulis.tutup()
    return f"  {sc['id']:>6} {sc['tipe']:<15} {nf:>5} frame"


def mux_audio(video: str, plan: dict, dasar: str, out: str) -> None:
    au = plan["meta"].get("audio") or {}
    vo = au.get("vo")
    if not vo:
        os.replace(video, out)
        return
    p = lambda x: x if os.path.isabs(x) else os.path.join(dasar, x)  # noqa: E731
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", p(vo)]
    lufs = au.get("lufs", -16)
    if au.get("bed"):
        cmd += ["-stream_loop", "-1", "-i", p(au["bed"])]
        fc = (f"[2:a]volume={au.get('bed_db', -22)}dB[b];[1:a][b]amix=inputs=2:duration=first:dropout_transition=2[m];"
              f"[m]loudnorm=I={lufs}:TP=-1.0:LRA=11[a]")
    else:
        fc = f"[1:a]loudnorm=I={lufs}:TP=-1.0:LRA=11[a]"
    cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-ar", "48000", "-shortest", out]
    subprocess.run(cmd, check=True)
    os.remove(video)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("-o", "--out")
    ap.add_argument("--cek", action="store_true", help="lint saja")
    ap.add_argument("--preview", action="store_true", help="setengah resolusi")
    ap.add_argument("--still", help="id adegan untuk satu frame PNG")
    ap.add_argument("--t", type=float, default=1.0, help="detik dalam adegan untuk --still")
    ap.add_argument("--adegan", help="daftar id dipisah koma")
    ap.add_argument("--jobs", type=int, default=1, help="render N adegan paralel (tiap adegan = satu potongan)")
    a = ap.parse_args()

    with open(a.plan, encoding="utf-8") as f:
        plan = json.load(f)
    err = lint(plan)
    if err:
        print("LINT GAGAL:")
        for e in err:
            print("  -", e)
        return 1
    print(f"lint lolos: {len(plan['adegan'])} adegan, total {sum(s['durasi'] for s in plan['adegan']):.1f} dtk")
    if a.cek:
        return 0

    ctx = buat_ctx(plan, a.plan, a.preview)
    adegan = plan["adegan"]
    if a.still:
        sc = next((s for s in adegan if s["id"] == a.still), None)
        if not sc:
            print(f"adegan {a.still} tidak ada")
            return 1
        out = a.out or f"{a.still}_t{a.t:.2f}.png"
        frame(sc, a.t, ctx).convert("RGB").save(out)
        print("still ->", out)
        return 0
    if a.adegan:
        pilih = set(a.adegan.split(","))
        adegan = [s for s in adegan if s["id"] in pilih]

    out = a.out or os.path.splitext(a.plan)[0] + (".preview.mp4" if a.preview else ".mp4")
    tmp = out + ".video.mp4"
    crf = 23 if a.preview else 18
    t0 = time.time()
    n = sum(round(sc["durasi"] * ctx.fps) for sc in adegan)
    if a.jobs <= 1:
        tulis = PenulisVideo(tmp, ctx.W, ctx.H, ctx.fps, crf=crf)
        for sc in adegan:
            nf = round(sc["durasi"] * ctx.fps)
            for i in range(nf):
                tulis.tulis(frame(sc, i / ctx.fps, ctx))
            print(f"  {sc['id']:>6} {sc['tipe']:<15} {nf:>5} frame", flush=True)
        tulis.tutup()
    else:
        # satu adegan = satu potongan; potongan disambung tanpa encode ulang.
        # Frame tiap adegan fungsi murni dari t, jadi hasilnya identik dengan render berurutan.
        with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(out))) as td:
            bagian = [os.path.join(td, f"{i:04d}.mp4") for i in range(len(adegan))]
            with ProcessPoolExecutor(max_workers=a.jobs) as ex:
                for sc, msg in zip(adegan, ex.map(render_potongan, [(sc, ctx, p, crf) for sc, p in zip(adegan, bagian)])):
                    print(msg, flush=True)
            lst = os.path.join(td, "list.txt")
            with open(lst, "w", encoding="utf-8") as f:
                f.writelines(f"file '{p}'\n" for p in bagian)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                            "-c", "copy", tmp], check=True)
    mux_audio(tmp, plan if not a.adegan else {"meta": {}}, ctx.dasar, out)
    print(f"render -> {out}  ({n} frame, {time.time() - t0:.0f} dtk)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
