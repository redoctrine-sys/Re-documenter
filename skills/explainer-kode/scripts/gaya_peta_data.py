"""Gaya A — peta-data (dokumenter peta ala Vox / Johnny Harris).

Adegan:
  judul_bab      kartu bab: nomor + judul besar + garis aksen
  peta_sorot     peta relief/satelit + dorongan kamera + lingkaran putus-putus
                 + angka besar count-up + label sumber (bingkai "$10 trillion")
  peta_rute      peta + jalur putus-putus beranimasi antar titik + titik bergerak
  angka_besar    satu angka penuh layar dengan konteks dan sumber
  grafik_garis   grafik garis yang tergambar dari kiri ke kanan
  kutipan_sorot  kutipan/klaim dengan sorotan kata per kata
  foto_belah     dua foto arsip berdampingan (sebelum/sesudah, A vs B)

Peta: bila `peta.geojson` diberi (mis. Natural Earth, domain publik), garis
pantai nyata diproyeksikan equirectangular ke `peta.bbox`. Tanpa itu,
dipakai daratan prosedural (hanya untuk uji gaya — WAJIB diganti data nyata
sebelum produksi, lihat SKILL.md L3).
"""
from __future__ import annotations

import json
import math
import os
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from ek_adegan import Ctx, adegan, kanvas
from ek_core import (clamp, ease_in_out_cubic, ease_out_back, ease_out_cubic, fade_io, font,
                     format_angka, garis_putus, gerak_kamera, hex_rgb, kurva, lerp, lingkaran_putus,
                     potong_polyline, progress, rgba, teks)

# ------------------------------------------------------------------ medan

def _noise_fraktal(w: int, h: int, seed: int, oktaf: int = 9) -> np.ndarray:
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, total = 1.0, 0.0
    for o in range(oktaf):
        gw, gh = max(2, int(3 * 2 ** o * w / max(w, h))), max(2, int(3 * 2 ** o * h / max(w, h)))
        g = rng.random((gh, gw)).astype(np.float32)
        layer = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC),
                           np.float32) / 255
        out += layer * amp
        total += amp
        amp *= 0.55
    return out / total


def _mask_geojson(path: str, bbox, w: int, h: int) -> np.ndarray:
    lon0, lat0, lon1, lat1 = bbox
    with open(path, encoding="utf-8") as f:
        gj = json.load(f)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)

    def proj(c):
        return ((c[0] - lon0) / (lon1 - lon0) * w, (lat1 - c[1]) / (lat1 - lat0) * h)

    feats = gj["features"] if gj.get("type") == "FeatureCollection" else [gj]
    for ft in feats:
        geom = ft.get("geometry", ft)
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            for i, ring in enumerate(poly):
                d.polygon([proj(c) for c in ring], fill=255 if i == 0 else 0)
    return np.asarray(m, np.float32) / 255


@lru_cache(maxsize=8)
def peta_dasar(w: int, h: int, tampilan: str, seed: int, geojson: str | None, bbox: tuple | None,
               laut: str) -> Image.Image:
    """Render peta relief ber-hillshade. tampilan: 'satelit' atau 'atlas'."""
    ww, hh = int(w * 1.25), int(h * 1.25)   # ruang ekstra untuk gerak kamera & tilt
    n = _noise_fraktal(ww, hh, seed)
    if geojson:
        darat = _mask_geojson(geojson, bbox, ww, hh)
        darat = np.asarray(Image.fromarray((darat * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)),
                           np.float32) / 255
        tinggi = darat * (0.35 + 0.65 * n)
    else:
        yy, xx = np.mgrid[0:hh, 0:ww]
        r = np.hypot((xx - ww * 0.55) / (ww * 0.42), (yy - hh * 0.5) / (hh * 0.55))
        bentuk = np.clip(1.15 - r, 0, 1) + (n - 0.5) * 0.9
        darat = np.clip((bentuk - 0.35) * 12, 0, 1)
        tinggi = darat * n
    # hillshade dari gradien
    # detail halus pegunungan: ridged noise di atas daratan
    ridge = 1 - np.abs(_noise_fraktal(ww, hh, seed + 1) * 2 - 1)
    tinggi = tinggi + darat * ridge ** 4 * 0.22
    t_max = float(tinggi.max()) or 1.0
    t16 = Image.fromarray((tinggi / t_max * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    tinggi = np.asarray(t16, np.float32) / 255 * t_max
    gy, gx = np.gradient(tinggi * 150)
    az, alt = math.radians(315), math.radians(40)
    slope = np.arctan(np.hypot(gx, gy))
    aspek = np.arctan2(-gx, gy)
    shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspek)
    shade = np.clip(shade, 0, 1)
    if tampilan == "atlas":
        rendah, tinggi_c = np.array([196, 205, 170]), np.array([150, 120, 85])
        laut_c = np.array(hex_rgb(laut if laut != "#0a1724" else "#cfdde3"))
    else:
        rendah, tinggi_c = np.array([46, 64, 38]), np.array([120, 104, 78])
        laut_c = np.array(hex_rgb(laut))
    t3 = np.clip(tinggi, 0, 1)[..., None]
    warna_darat = rendah * (1 - t3) + tinggi_c * t3
    warna_darat = warna_darat * (0.35 + 0.95 * shade[..., None])
    # laut: sedikit gelap di dekat pantai (efek kedalaman)
    jauh = np.asarray(Image.fromarray((darat * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(ww / 60)),
                      np.float32)[..., None] / 255
    warna_laut = laut_c * (0.85 + 0.35 * jauh)
    d3 = darat[..., None]
    arr = np.clip(warna_laut * (1 - d3) + warna_darat * d3, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, "RGB")
    if tampilan == "atlas":   # garis pantai tinta tipis ala atlas cetak
        tepi = Image.fromarray((darat * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)
        tinta = Image.new("RGB", img.size, (70, 60, 50))
        img.paste(tinta, (0, 0), tepi.point(lambda v: 160 if v > 40 else 0))
    return img.convert("RGBA")


def _peta_frame(sc: dict, t: float, dur: float, ctx: Ctx) -> Image.Image:
    p = sc.get("peta", {})
    geo = p.get("geojson")
    if geo and not os.path.isabs(geo):
        geo = os.path.join(ctx.dasar, geo)
    bbox = tuple(p["bbox"]) if p.get("bbox") else None
    if geo and not bbox:
        raise ValueError("peta.geojson butuh peta.bbox [lon_min, lat_min, lon_max, lat_max]")
    base = peta_dasar(ctx.W, ctx.H, p.get("tampilan", "satelit"), int(p.get("seed", 11)), geo, bbox,
                      ctx.warna("laut", sc))
    fx, fy = sc.get("fokus", [0.5, 0.5])
    # potong ke ukuran layar di sekitar fokus, lalu dorong kamera
    bw, bh = base.size
    x0 = clamp(fx * bw - ctx.W / 2, 0, bw - ctx.W)
    y0 = clamp(fy * bh - ctx.H / 2, 0, bh - ctx.H)
    img = base.crop((x0, y0, x0 + ctx.W, y0 + ctx.H))
    if p.get("miring"):   # tilt 3D sederhana: perspektif trapesium
        k = 0.18 * ease_in_out_cubic(progress(t, 0, min(2.5, dur)))
        W, H = ctx.W, ctx.H
        img = img.transform((W, H), Image.QUAD,
                            (W * k, 0, 0, H, W, H, W * (1 - k), 0), Image.BICUBIC)
    zoom = sc.get("zoom", [1.0, 1.12])
    img = gerak_kamera(img, t, dur, zoom[0], zoom[1], (0.5, 0.5))
    return img


def _titik_layar(ctx: Ctx, xy) -> tuple[float, float]:
    return xy[0] * ctx.W, xy[1] * ctx.H


def _label_sumber(img: Image.Image, ctx: Ctx, sc: dict, alpha: float):
    src = sc.get("sumber")
    if not src:
        return
    teks(img, (ctx.px(40), ctx.px(34)), f"Sumber: {src}" if not src.lower().startswith(("source", "sumber"))
         else src, font("sans-regular", ctx.px(24)), "#e9edf2", alpha * 0.95, anchor="la", bayangan=5)


def _tag_lembaga(img: Image.Image, ctx: Ctx, xy, isi: str, alpha: float):
    """Tag kecil putih-merah ala label lembaga di bingkai referensi."""
    f = font("sans", ctx.px(26))
    d = ImageDraw.Draw(img)
    l, tp, r, b = d.textbbox(xy, isi, font=f, anchor="lm")
    pad = ctx.px(8)
    lap = img.copy()
    ImageDraw.Draw(lap).rectangle((l - pad, tp - pad, r + pad, b + pad), fill=rgba("#f5f5f5", 1))
    img.paste(Image.blend(img, lap, alpha))
    teks(img, xy, isi, f, ctx.warna("aksen"), alpha, anchor="lm")


# ------------------------------------------------------------------ adegan

@adegan("judul_bab")
def judul_bab(sc, t, ctx: Ctx):
    dur = sc["durasi"]
    img = kanvas(ctx)
    a = fade_io(t, dur)
    x = ease_out_cubic(progress(t, 0.1, 0.8))
    cx, cy = ctx.W / 2, ctx.H / 2
    if sc.get("nomor"):
        teks(img, (cx, cy - ctx.px(110)), str(sc["nomor"]).upper(), font("sans", ctx.px(30)),
             ctx.warna("aksen", sc), a * x, bayangan=0)
    teks(img, (cx, cy + ctx.px(10) + (1 - x) * ctx.px(30)), sc.get("judul", ""), font("display", ctx.px(96)),
         ctx.warna("teks", sc), a * x, bayangan=8)
    lebar = ctx.px(220) * ease_out_cubic(progress(t, 0.5, 0.7))
    d = ImageDraw.Draw(img)
    d.rectangle((cx - lebar / 2, cy + ctx.px(90), cx + lebar / 2, cy + ctx.px(96)), fill=rgba(ctx.warna("aksen", sc), a))
    return img


@adegan("peta_sorot")
def peta_sorot(sc, t, ctx: Ctx):
    """Bingkai inti peta-data: peta + lingkaran putus-putus + angka besar."""
    dur = sc["durasi"]
    img = _peta_frame(sc, t, dur, ctx)
    # gelapkan sedikit agar teks terbaca
    img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * sc.get("redup", 0.25)))))
    a = fade_io(t, dur, 0.4, 0.4)
    cx, cy = _titik_layar(ctx, sc.get("titik", [0.5, 0.5]))
    r = ctx.px(sc.get("radius", 260))
    lingkaran_putus(img, cx, cy, r, ctx.warna("aksen", sc), ctx.px(6),
                    frac=ease_in_out_cubic(progress(t, 0.6, 1.2)), putar=t * 6, alpha=a)
    ang = sc.get("angka")
    if ang:
        x = ease_out_cubic(progress(t, 1.0, 1.6))
        nilai = ang["nilai"] * x if ang.get("hitung", True) else ang["nilai"]
        s = format_angka(nilai, ang.get("awalan", ""), ang.get("akhiran", ""), ang.get("desimal", 0))
        pop = 0.85 + 0.15 * ease_out_back(progress(t, 1.0, 0.6))
        teks(img, (cx, cy), s, font("display", int(ctx.px(ang.get("ukuran", 120)) * pop)), ctx.warna("teks", sc),
             a * progress(t, 1.0, 0.25), bayangan=10)
    if sc.get("label"):
        _tag_lembaga(img, ctx, (cx + r * 0.55, cy - r * 0.62), sc["label"], a * progress(t, 1.8, 0.4))
    _label_sumber(img, ctx, sc, a)
    return img


@adegan("peta_rute")
def peta_rute(sc, t, ctx: Ctx):
    dur = sc["durasi"]
    img = _peta_frame(sc, t, dur, ctx)
    img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * sc.get("redup", 0.15)))))
    a = fade_io(t, dur)
    titik = [_titik_layar(ctx, p["xy"]) for p in sc["titik"]]
    jalur = []
    for i in range(len(titik) - 1):
        seg = kurva(titik[i], titik[i + 1], sc.get("tekuk", 0.2))
        jalur += seg if not jalur else seg[1:]
    x = ease_in_out_cubic(progress(t, 0.5, max(0.5, dur - 1.5)))
    lap = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    bagian = potong_polyline(jalur, x)
    if len(bagian) > 1:
        garis_putus(d, bagian, rgba(ctx.warna("aksen2", sc), a), ctx.px(5), ctx.px(18), ctx.px(12), geser=-t * 40)
    for i, (p, pt) in enumerate(zip(sc["titik"], titik)):
        muncul = progress(t, 0.3 + i * (dur - 1.5) / max(1, len(titik) - 1), 0.3)
        rr = ctx.px(11) * ease_out_back(muncul)
        if rr > 0:
            d.ellipse((pt[0] - rr, pt[1] - rr, pt[0] + rr, pt[1] + rr), fill=rgba("#ffffff", a),
                      outline=rgba(ctx.warna("aksen", sc), a), width=ctx.px(4))
        if p.get("nama") and muncul > 0:
            teks(lap, (pt[0], pt[1] - ctx.px(34)), p["nama"], font("sans", ctx.px(30)), "#ffffff", a * muncul,
                 bayangan=4)
    if len(bagian) > 1 and x < 1:
        ex, ey = bagian[-1]
        d.ellipse((ex - ctx.px(8), ey - ctx.px(8), ex + ctx.px(8), ey + ctx.px(8)), fill=rgba(ctx.warna("aksen", sc), a))
    img.alpha_composite(lap)
    _label_sumber(img, ctx, sc, a)
    return img


@adegan("angka_besar")
def angka_besar(sc, t, ctx: Ctx):
    dur = sc["durasi"]
    img = kanvas(ctx)
    a = fade_io(t, dur)
    x = ease_out_cubic(progress(t, 0.2, 1.4))
    ang = sc["angka"]
    nilai = ang["nilai"] * x if ang.get("hitung", True) else ang["nilai"]
    s = format_angka(nilai, ang.get("awalan", ""), ang.get("akhiran", ""), ang.get("desimal", 0))
    cx, cy = ctx.W / 2, ctx.H / 2
    if sc.get("atas"):
        teks(img, (cx, cy - ctx.px(150)), sc["atas"], font("sans-regular", ctx.px(40)), ctx.warna("sekunder", sc), a)
    teks(img, (cx, cy), s, font("display", ctx.px(ang.get("ukuran", 200))), ctx.warna("aksen", sc), a, bayangan=6)
    if sc.get("bawah"):
        teks(img, (cx, cy + ctx.px(150)), sc["bawah"], font("sans", ctx.px(44)), ctx.warna("teks", sc),
             a * progress(t, 1.2, 0.4))
    _label_sumber(img, ctx, sc, a)
    return img


@adegan("grafik_garis")
def grafik_garis(sc, t, ctx: Ctx):
    dur = sc["durasi"]
    img = kanvas(ctx)
    a = fade_io(t, dur)
    data = sc["data"]                       # [[label_x, nilai], ...]
    xs = list(range(len(data)))
    ys = [v for _, v in data]
    lo, hi = sc.get("y_min", min(ys)), sc.get("y_max", max(ys))
    m = ctx.px(140)
    L, R, T, B = m, ctx.W - m, m + ctx.px(60), ctx.H - m
    d = ImageDraw.Draw(img)
    for i in range(5):     # grid
        y = lerp(B, T, i / 4)
        d.line((L, y, R, y), fill=rgba("#ffffff", 0.08 * a), width=1)
        des = sc.get("desimal", 1 if (hi - lo) <= 20 else 0)
        teks(img, (L - ctx.px(16), y), format_angka(lerp(lo, hi, i / 4), sc.get("awalan", ""), sc.get("akhiran", ""), des),
             font("sans-regular", ctx.px(20)), ctx.warna("sekunder", sc), a, anchor="rm")
    pts = [(lerp(L, R, i / max(1, len(xs) - 1)), lerp(B, T, (v - lo) / ((hi - lo) or 1))) for i, v in zip(xs, ys)]
    x = ease_in_out_cubic(progress(t, 0.4, max(0.5, dur - 1.6)))
    bag = potong_polyline(pts, x)
    if len(bag) > 1:
        d.line(bag, fill=rgba(ctx.warna("aksen", sc), a), width=ctx.px(6), joint="curve")
        ex, ey = bag[-1]
        d.ellipse((ex - ctx.px(9), ey - ctx.px(9), ex + ctx.px(9), ey + ctx.px(9)), fill=rgba("#ffffff", a))
    for (lab, _), (px_, _py) in zip(data, pts):
        teks(img, (px_, B + ctx.px(30)), str(lab), font("sans-regular", ctx.px(20)), ctx.warna("sekunder", sc), a)
    if sc.get("judul"):
        teks(img, (L, ctx.px(90)), sc["judul"], font("sans", ctx.px(44)), ctx.warna("teks", sc), a, anchor="la")
    _label_sumber(img, ctx, sc, a)
    return img


@adegan("kutipan_sorot")
def kutipan_sorot(sc, t, ctx: Ctx):
    """Teks dengan sorotan stabilo kata per kata (word-by-word highlight)."""
    dur = sc["durasi"]
    img = kanvas(ctx)
    a = fade_io(t, dur)
    kata = sc["teks"].split()
    sorot = set(i for i, w in enumerate(kata) if w.strip(".,;:!?\"'").lower() in
                {s.lower() for s in sc.get("sorot", [])})
    f = font("serif", ctx.px(sc.get("ukuran", 64)))
    maks = ctx.W - ctx.px(320)
    baris, cur = [], []
    d = ImageDraw.Draw(img)
    for w in kata:
        uji = " ".join(cur + [w])
        if d.textlength(uji, font=f) > maks and cur:
            baris.append(cur)
            cur = [w]
        else:
            cur.append(w)
    baris.append(cur)
    tinggi = f.size * 1.45
    y = ctx.H / 2 - tinggi * (len(baris) - 1) / 2
    idx = 0
    per_kata = max(0.08, (dur - 1.4) / max(1, len(kata)))
    lap = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    for br in baris:
        lebar = d.textlength(" ".join(br), font=f)
        x = ctx.W / 2 - lebar / 2
        for w in br:
            ww = d.textlength(w, font=f)
            mulai = 0.4 + idx * per_kata
            if idx in sorot:
                k = ease_out_cubic(progress(t, mulai, 0.35))
                dl.rectangle((x - ctx.px(6), y - f.size * 0.42, x - ctx.px(6) + (ww + ctx.px(12)) * k, y + f.size * 0.48),
                             fill=rgba(ctx.warna("aksen", sc), 0.9 * a))
            tampak = 0.35 + 0.65 * progress(t, mulai, 0.2)
            teks(lap, (x, y), w, f, ctx.warna("teks", sc), a * tampak, anchor="lm")
            x += ww + d.textlength(" ", font=f)
            idx += 1
        y += tinggi
    img.alpha_composite(lap)
    if sc.get("atribusi"):
        teks(img, (ctx.W / 2, y + ctx.px(30)), f"— {sc['atribusi']}", font("serif-italic", ctx.px(32)),
             ctx.warna("sekunder", sc), a * progress(t, dur * 0.5, 0.5))
    return img


def _placeholder_foto(w: int, h: int, label: str) -> Image.Image:
    im = Image.new("RGBA", (w, h), (40, 44, 50, 255))
    d = ImageDraw.Draw(im)
    d.line((0, 0, w, h), fill=(70, 74, 80, 255), width=3)
    d.line((0, h, w, 0), fill=(70, 74, 80, 255), width=3)
    teks(im, (w / 2, h / 2), label, font("sans", max(14, w // 14)), "#ffffff", 0.8)
    return im


@adegan("foto_belah")
def foto_belah(sc, t, ctx: Ctx):
    """Dua foto arsip berdampingan, masuk dari sisi berlawanan."""
    dur = sc["durasi"]
    img = kanvas(ctx)
    a = fade_io(t, dur)
    gap = ctx.px(16)
    if ctx.vertikal:
        fw, fh = ctx.W, (ctx.H - gap) // 2
    else:
        fw, fh = (ctx.W - gap) // 2, ctx.H
    for i, item in enumerate(sc["foto"][:2]):
        src = ctx.aset(item.get("path")) if item.get("path") else _placeholder_foto(fw, fh, "FOTO ARSIP")
        sk = max(fw / src.width, fh / src.height) * lerp(1.0, 1.06, progress(t, 0, dur))
        f = src.resize((int(src.width * sk), int(src.height * sk)), Image.LANCZOS)
        f = f.crop(((f.width - fw) // 2, (f.height - fh) // 2, (f.width - fw) // 2 + fw, (f.height - fh) // 2 + fh))
        if item.get("hitam_putih", True):
            f = f.convert("LA").convert("RGBA")
        x = ease_out_cubic(progress(t, 0.15 + i * 0.25, 0.8))
        if ctx.vertikal:
            px_, py = 0, int(i * (fh + gap) + (1 - x) * (-1 if i == 0 else 1) * fh * 0.3)
        else:
            px_, py = int(i * (fw + gap) + (1 - x) * (-1 if i == 0 else 1) * fw * 0.3), 0
        f.putalpha(f.getchannel("A").point(lambda v, k=a * x: int(v * k)))
        img.alpha_composite(f, (px_, py))
        if item.get("keterangan"):
            cx = px_ + fw / 2
            cy = py + fh - ctx.px(60)
            teks(img, (cx, cy), item["keterangan"], font("sans", ctx.px(32)), "#ffffff", a * x, bayangan=6)
        if item.get("kredit"):
            teks(img, (px_ + ctx.px(20), py + fh - ctx.px(20)), item["kredit"], font("sans-regular", ctx.px(16)),
                 "#cccccc", a * x, anchor="lb")
    return img
