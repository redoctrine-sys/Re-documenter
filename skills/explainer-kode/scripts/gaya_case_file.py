"""Gaya B — case file (dokumenter kasus / misteri gaya kolase kertas).

Adegan:
  berkas_judul    map berkas masuk, judul diketik, stempel merah, tag FIG
  potongan_objek  objek potongan kertas (halftone + outline putih + bayangan)
                  bergerak di atas karton bertekstur, jejak putus-putus,
                  awan, hujan, tag "FIG. 04 <lokasi>"
  papan_bukti     polaroid ditusuk pin muncul satu per satu, benang merah
                  menyambung pin sesuai urutan
  angka_tebusan   angka/kata ala surat tebusan: tiap karakter potongan kertas
                  berbeda font, warna, dan rotasi
  kartu_fig       kartu FIG besar: judul + isi diketik + garis spidol

Objek bawaan (`objek.bentuk`): pesawat, menara, awan, rumah, mobil, gedung,
sosok, koper. Atau `objek.path` = PNG transparan milikmu (foto arsip yang
sudah dipotong, ikon domain publik) — tetap diberi perlakuan potongan kertas.
"""
from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw, ImageFilter

from ek_adegan import Ctx, adegan
from ek_core import (berkas_cahaya, clamp, ease_in_out_cubic, ease_out_back, ease_out_cubic, fade_io, font,
                     garis_putus, grain, halftone, hujan, kurva, lerp, potong_polyline, potongan_kertas, progress,
                     rgba, tekstur_kertas, teks, tempel)

# ------------------------------------------------------------------ bentuk

def _halftone_isi(mask: Image.Image, sel: int, warna_isi: str, warna_titik: str, arah_gelap: str = "bawah"):
    """Isi mask dengan warna + bayangan halftone (makin gelap ke arah tertentu)."""
    w, h = mask.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    isi = Image.new("RGBA", (w, h), rgba(warna_isi))
    out.paste(isi, (0, 0), mask)
    grad = Image.linear_gradient("L").resize((w, h))
    if arah_gelap == "atas":
        grad = grad.transpose(Image.FLIP_TOP_BOTTOM)
    grad = grad.point(lambda v: int(clamp((v - 90) / 165) * 255))
    out.alpha_composite(halftone(mask, sel, warna_titik, 25, grad))
    return out


def _outline(mask: Image.Image, lebar: int, warna: str) -> Image.Image:
    tepi = mask.filter(ImageFilter.MaxFilter(lebar * 2 + 1))
    tepi = Image.composite(tepi, Image.new("L", mask.size, 0), tepi)
    inti = mask
    garis = Image.new("RGBA", mask.size, rgba(warna))
    m = Image.eval(tepi, lambda v: v)
    m.paste(0, (0, 0), inti)
    garis.putalpha(m)
    return garis


def bentuk(nama: str, w: int, h: int, sel: int = 6) -> Image.Image:
    """Gambar objek bawaan sebagai RGBA (belum diberi tepi potongan kertas)."""
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    detail = []   # (fungsi gambar di atas isi)
    if nama == "pesawat":
        d.rounded_rectangle((w * 0.08, h * 0.42, w * 0.95, h * 0.62), radius=int(h * 0.1), fill=255)
        d.polygon([(w * 0.95, h * 0.44), (w, h * 0.52), (w * 0.95, h * 0.6)], fill=255)          # hidung
        d.polygon([(w * 0.08, h * 0.44), (w * 0.0, h * 0.18), (w * 0.12, h * 0.18), (w * 0.2, h * 0.44)], fill=255)  # ekor
        d.polygon([(w * 0.42, h * 0.58), (w * 0.3, h * 0.92), (w * 0.4, h * 0.92), (w * 0.58, h * 0.6)], fill=255)  # sayap
        d.ellipse((w * 0.14, h * 0.3, w * 0.3, h * 0.42), fill=255)                                   # mesin ekor

        def jendela(im):
            dd = ImageDraw.Draw(im)
            for i in range(26):
                x = w * 0.24 + i * w * 0.026
                dd.ellipse((x, h * 0.47, x + w * 0.012, h * 0.51), fill=rgba("#2a2a2a", 0.85))
            dd.line((w * 0.9, h * 0.45, w * 0.9, h * 0.57), fill=rgba("#2a2a2a", 0.8), width=max(1, w // 300))
        detail.append(jendela)
        isi, titik = "#ecebe7", "#3a3a3a"
    elif nama == "menara":
        d.polygon([(w * 0.42, h * 0.32), (w * 0.58, h * 0.32), (w * 0.62, h), (w * 0.38, h)], fill=255)
        d.polygon([(w * 0.2, h * 0.16), (w * 0.8, h * 0.16), (w * 0.7, h * 0.32), (w * 0.3, h * 0.32)], fill=255)
        d.rectangle((w * 0.47, 0, w * 0.53, h * 0.16), fill=255)

        def kaca(im):
            dd = ImageDraw.Draw(im)
            for i in range(5):
                x = w * (0.26 + i * 0.1)
                dd.rectangle((x, h * 0.19, x + w * 0.07, h * 0.27), fill=rgba("#9fb3c0", 0.9))
        detail.append(kaca)
        isi, titik = "#3d3f44", "#111111"
    elif nama == "awan":
        for (x0, y0, x1, y1) in [(0.0, 0.35, 0.42, 1.0), (0.22, 0.0, 0.7, 0.75), (0.5, 0.2, 0.92, 0.9),
                                 (0.68, 0.45, 1.0, 1.0), (0.1, 0.55, 0.9, 1.0)]:
            d.ellipse((w * x0, h * y0, w * x1, h * y1), fill=255)
        isi, titik = "#55585e", "#1e1f22"
    elif nama == "rumah":
        d.polygon([(w * 0.1, h * 0.45), (w * 0.5, h * 0.05), (w * 0.9, h * 0.45)], fill=255)
        d.rectangle((w * 0.18, h * 0.45, w * 0.82, h), fill=255)

        def pintu(im):
            dd = ImageDraw.Draw(im)
            dd.rectangle((w * 0.44, h * 0.66, w * 0.58, h), fill=rgba("#2a2a2a", 0.9))
            dd.rectangle((w * 0.24, h * 0.56, w * 0.36, h * 0.7), fill=rgba("#f0d77a", 0.9))
        detail.append(pintu)
        isi, titik = "#d9d4c7", "#3a3a3a"
    elif nama == "gedung":
        d.rectangle((w * 0.2, 0, w * 0.8, h), fill=255)

        def jendela_g(im):
            dd = ImageDraw.Draw(im)
            for r in range(10):
                for c in range(4):
                    x, y = w * (0.26 + c * 0.13), h * (0.05 + r * 0.09)
                    dd.rectangle((x, y, x + w * 0.07, y + h * 0.05), fill=rgba("#2a2a2a", 0.8))
        detail.append(jendela_g)
        isi, titik = "#cfcac0", "#333333"
    elif nama == "mobil":
        d.rounded_rectangle((w * 0.02, h * 0.45, w * 0.98, h * 0.82), radius=int(h * 0.12), fill=255)
        d.polygon([(w * 0.22, h * 0.46), (w * 0.34, h * 0.12), (w * 0.7, h * 0.12), (w * 0.82, h * 0.46)], fill=255)
        for cx in (0.24, 0.76):
            d.ellipse((w * (cx - 0.1), h * 0.66, w * (cx + 0.1), h), fill=255)
        isi, titik = "#c9c3b6", "#2e2e2e"
    elif nama == "sosok":
        d.ellipse((w * 0.36, 0, w * 0.64, h * 0.2), fill=255)
        d.rounded_rectangle((w * 0.22, h * 0.21, w * 0.78, h * 0.62), radius=int(w * 0.18), fill=255)
        d.rectangle((w * 0.3, h * 0.55, w * 0.47, h), fill=255)
        d.rectangle((w * 0.53, h * 0.55, w * 0.7, h), fill=255)
        isi, titik = "#3b3d42", "#101010"
    elif nama == "koper":
        d.rounded_rectangle((w * 0.05, h * 0.22, w * 0.95, h), radius=int(h * 0.06), fill=255)
        d.rounded_rectangle((w * 0.36, 0, w * 0.64, h * 0.26), radius=int(h * 0.05), outline=255, width=max(2, w // 25))
        isi, titik = "#7a5a3a", "#2b1d10"
    else:
        raise ValueError(f"bentuk tidak dikenal: {nama}")
    out = _halftone_isi(m, sel, isi, titik)
    for fn in detail:
        fn(out)
    out.alpha_composite(_outline(m, max(2, w // 220), "#1b1b1b"))
    return out


def _objek(sc_obj: dict, ctx: Ctx, w: int, h: int) -> Image.Image:
    if sc_obj.get("path"):
        src = ctx.aset(sc_obj["path"])
        k = min(w / src.width, h / src.height)
        src = src.resize((max(1, int(src.width * k)), max(1, int(src.height * k))), Image.LANCZOS)
    else:
        src = bentuk(sc_obj.get("bentuk", "pesawat"), w, h, sel=max(4, ctx.px(7)))
    return potongan_kertas(src, tepi=ctx.px(7), bayangan=ctx.px(16), sudut_bayangan=(ctx.px(8), ctx.px(12)))


# ------------------------------------------------------------------ props

def latar_karton(ctx: Ctx, sc: dict, t: float) -> Image.Image:
    img = tekstur_kertas(ctx.W, ctx.H, ctx.warna("latar", sc), 0.07, seed=sc.get("seed", 7)).copy()
    berkas_cahaya(img, t, 0.08)
    return img


def tag_fig(img: Image.Image, ctx: Ctx, xy, nomor: str, judul: str, alpha: float, rot: float = -2):
    """Tag kertas kecil: 'FIG. 04' kuning di atas, judul serif di bawah."""
    f1, f2 = font("mono", ctx.px(16)), font("serif", ctx.px(34))
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lw = max(tmp.textlength(judul, font=f2), ctx.px(120)) + ctx.px(48)
    lh = ctx.px(86)
    kartu = tekstur_kertas(int(lw), int(lh), ctx.warna("kertas"), 0.05, seed=5).copy()
    d = ImageDraw.Draw(kartu)
    d.rectangle((ctx.px(14), ctx.px(10), ctx.px(14) + tmp.textlength(nomor, font=f1) + ctx.px(12), ctx.px(32)),
                fill=rgba(ctx.warna("aksen2")))
    teks(kartu, (ctx.px(20), ctx.px(21)), nomor, f1, "#1b1b1b", 1, anchor="lm")
    teks(kartu, (ctx.px(20), ctx.px(58)), judul, f2, "#1b1b1b", 1, anchor="lm")
    kartu = potongan_kertas(kartu, tepi=0, bayangan=ctx.px(10), sudut_bayangan=(ctx.px(4), ctx.px(6)))
    tempel(img, kartu, xy[0] + kartu.width / 2, xy[1] + kartu.height / 2, 1, rot, alpha)


def ketik(isi: str, t: float, mulai: float, cps: float = 28) -> str:
    n = int(max(0, t - mulai) * cps)
    return isi[:n]


def polaroid(ctx: Ctx, foto: Image.Image | None, w: int, label: str, seed: int) -> Image.Image:
    h = int(w * 1.18)
    kartu = tekstur_kertas(w, h, "#f3f0e8", 0.03, seed=seed).copy()
    m = int(w * 0.07)
    fw, fh = w - 2 * m, int(w * 0.86)
    if foto is None:
        ph = Image.new("RGBA", (fw, fh), (60, 62, 66, 255))
        mask = Image.new("L", (fw, fh), 255)
        grad = Image.radial_gradient("L").resize((fw, fh))
        ph.alpha_composite(halftone(mask, max(4, fw // 40), "#1a1a1a", 20, grad))
        foto = ph
    else:
        k = max(fw / foto.width, fh / foto.height)
        foto = foto.resize((int(foto.width * k) + 1, int(foto.height * k) + 1), Image.LANCZOS)
        foto = foto.crop(((foto.width - fw) // 2, (foto.height - fh) // 2,
                          (foto.width - fw) // 2 + fw, (foto.height - fh) // 2 + fh)).convert("LA").convert("RGBA")
    kartu.alpha_composite(foto, (m, m))
    if label:
        teks(kartu, (w / 2, m + fh + (h - m - fh) / 2), label, font("mono", max(12, int(w * 0.075))), "#1b1b1b", 1)
    return potongan_kertas(kartu, tepi=0, bayangan=ctx.px(12), sudut_bayangan=(ctx.px(5), ctx.px(9)))


def pin(img: Image.Image, ctx: Ctx, x: float, y: float, alpha: float, warna: str):
    r = ctx.px(11)
    d = ImageDraw.Draw(img)
    d.ellipse((x - r + ctx.px(3), y - r + ctx.px(5), x + r + ctx.px(3), y + r + ctx.px(5)), fill=(0, 0, 0, int(90 * alpha)))
    d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(warna, alpha))
    d.ellipse((x - r * 0.45, y - r * 0.55, x - r * 0.05, y - r * 0.15), fill=rgba("#ffffff", 0.6 * alpha))


def benang(img: Image.Image, ctx: Ctx, p0, p1, frac: float, alpha: float, warna: str):
    if frac <= 0:
        return
    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + math.dist(p0, p1) * 0.06)   # sedikit melendut
    pts = [((1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * mid[0] + s ** 2 * p1[0],
            (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * mid[1] + s ** 2 * p1[1]) for s in (i / 40 for i in range(41))]
    bag = potong_polyline(pts, frac)
    lap = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.line([(x + ctx.px(2), y + ctx.px(4)) for x, y in bag], fill=(0, 0, 0, int(80 * alpha)), width=ctx.px(4))
    d.line(bag, fill=rgba(warna, alpha), width=ctx.px(4))
    img.alpha_composite(lap)


# ------------------------------------------------------------------ adegan

def _akhir(img: Image.Image, ctx: Ctx, t: float) -> Image.Image:
    return grain(img, t, ctx.palet["grain"])


@adegan("berkas_judul")
def berkas_judul(sc, t, ctx: Ctx):
    dur = sc["durasi"]
    img = latar_karton(ctx, sc, t)
    a = fade_io(t, dur, 0.3, 0.4)
    # map berkas
    fw, fh = int(ctx.W * (0.82 if ctx.vertikal else 0.6)), int(ctx.H * (0.42 if ctx.vertikal else 0.66))
    mapb = tekstur_kertas(fw, fh, "#d9c39a", 0.06, seed=9).copy()
    d = ImageDraw.Draw(mapb)
    d.rectangle((0, 0, fw * 0.32, ctx.px(40)), fill=rgba("#cdb487"))
    nomor = sc.get("nomor_berkas", "FILE 001")
    teks(mapb, (ctx.px(30), ctx.px(80)), nomor, font("mono", ctx.px(26)), "#3b2f1d", 1, anchor="lm")
    judul = ketik(sc.get("judul", ""), t, 0.8, sc.get("cps", 22))
    teks(mapb, (fw / 2, fh * 0.5), judul, font("serif", ctx.px(76)), "#1b1b1b", 1)
    if sc.get("sub"):
        teks(mapb, (fw / 2, fh * 0.5 + ctx.px(80)), sc["sub"], font("mono", ctx.px(28)), "#3b2f1d",
             progress(t, 1.6, 0.4))
    mapb = potongan_kertas(mapb, tepi=0, bayangan=ctx.px(20), sudut_bayangan=(ctx.px(8), ctx.px(14)))
    masuk = ease_out_cubic(progress(t, 0, 0.8))
    tempel(img, mapb, ctx.W / 2, lerp(ctx.H * 1.2, ctx.H / 2, masuk), 1, lerp(-6, -1.5, masuk), a)
    # stempel
    st = progress(t, sc.get("stempel_detik", 2.2), 0.18)
    if st > 0 and sc.get("stempel", "CLASSIFIED"):
        s_img = Image.new("RGBA", (ctx.px(520), ctx.px(140)), (0, 0, 0, 0))
        ds = ImageDraw.Draw(s_img)
        ds.rectangle((ctx.px(6), ctx.px(6), s_img.width - ctx.px(6), s_img.height - ctx.px(6)),
                     outline=rgba(ctx.warna("aksen", sc), 0.85), width=ctx.px(8))
        teks(s_img, (s_img.width / 2, s_img.height / 2), sc.get("stempel", "CLASSIFIED"), font("display", ctx.px(70)),
             ctx.warna("aksen", sc), 0.85)
        skala = lerp(1.5, 1.0, ease_out_cubic(st))
        tempel(img, s_img, ctx.W * 0.62, ctx.H * 0.66, skala, 12, a * st)
    if sc.get("fig"):
        tag_fig(img, ctx, (ctx.px(60), ctx.px(50)), sc["fig"].get("nomor", "FIG. 01"), sc["fig"].get("judul", ""),
                a * progress(t, 0.4, 0.3))
    return _akhir(img, ctx, t)


@adegan("potongan_objek")
def potongan_objek(sc, t, ctx: Ctx):
    dur = sc["durasi"]
    img = latar_karton(ctx, sc, t)
    a = fade_io(t, dur)
    if sc.get("hujan", False):
        hujan(img, t, jumlah=int(160 * ctx.s), alpha=0.16)
    # awan (parallax lambat)
    for i, aw in enumerate(sc.get("awan", [])):
        o = _objek({"bentuk": "awan"}, ctx, ctx.px(aw.get("lebar", 420)), ctx.px(aw.get("lebar", 420) * 0.5))
        x = aw["xy"][0] * ctx.W + math.sin(t * 0.3 + i) * ctx.px(12) - t * ctx.px(6)
        tempel(img, o, x, aw["xy"][1] * ctx.H, 1, 0, a)
    ob = sc.get("objek", {"bentuk": "pesawat"})
    ow = ctx.px(ob.get("lebar", 700))
    oh = int(ow * ob.get("rasio", 0.35))
    obj = _objek(ob, ctx, ow, oh)
    p0 = (sc.get("dari", [0.2, 0.75])[0] * ctx.W, sc.get("dari", [0.2, 0.75])[1] * ctx.H)
    p1 = (sc.get("ke", [0.62, 0.45])[0] * ctx.W, sc.get("ke", [0.62, 0.45])[1] * ctx.H)
    jalur = kurva(p0, p1, sc.get("tekuk", -0.12))
    x = ease_in_out_cubic(progress(t, 0.2, dur - 0.4))
    bag = potong_polyline(jalur, x)
    if sc.get("jejak", True) and len(bag) > 1:
        lap = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ekor = bag[: max(2, len(bag) - 3)]
        garis_putus(ImageDraw.Draw(lap), ekor, rgba("#1b1b1b", 0.8 * a), ctx.px(3), ctx.px(16), ctx.px(11))
        img.alpha_composite(lap)
    ex, ey = bag[-1]
    arah = math.degrees(math.atan2(-(jalur[-1][1] - jalur[0][1]), jalur[-1][0] - jalur[0][0])) if ob.get("ikut_arah", True) else 0
    goyang = math.sin(t * 2.2) * 1.2
    tempel(img, obj, ex + ow * 0.05, ey - oh * 0.1, 1, arah * ob.get("ikut_arah_faktor", 0.5) + goyang, a)
    if sc.get("fig"):
        tag_fig(img, ctx, (ctx.px(40), ctx.px(36)), sc["fig"].get("nomor", "FIG. 04"), sc["fig"].get("judul", ""),
                a * progress(t, 0.3, 0.3))
    if sc.get("teks"):
        teks(img, (ctx.W * 0.5, ctx.H * 0.18), ketik(sc["teks"], t, 0.6), font("serif", ctx.px(60)),
             "#1b1b1b", a)
    return _akhir(img, ctx, t)


@adegan("papan_bukti")
def papan_bukti(sc, t, ctx: Ctx):
    dur = sc["durasi"]
    img = latar_karton(ctx, {**sc, "warna": {"latar": sc.get("warna", {}).get("latar", "#6b5a45")}}, t)
    a = fade_io(t, dur)
    items = sc["bukti"]
    jeda = (dur - 1.5) / max(1, len(items))
    pins = []
    for i, it in enumerate(items):
        mulai = 0.2 + i * jeda
        k = progress(t, mulai, 0.35)
        rng = random.Random(i * 31 + 7)
        foto = ctx.aset(it["path"]) if it.get("path") else None
        pw = ctx.px(it.get("lebar", 300))
        pol = polaroid(ctx, foto, pw, it.get("label", ""), seed=i)
        cx, cy = it["xy"][0] * ctx.W, it["xy"][1] * ctx.H
        rot = it.get("rot", rng.uniform(-7, 7))
        if k > 0:
            tempel(img, pol, cx, cy + (1 - ease_out_cubic(k)) * ctx.px(-40), lerp(1.15, 1.0, ease_out_cubic(k)), rot, a * k)
        pins.append(((cx, cy - pol.height * 0.40), mulai))
    # benang merah menyambung pin sesuai urutan `sambung`
    for j, (i0, i1) in enumerate(sc.get("sambung", [[i, i + 1] for i in range(len(items) - 1)])):
        mulai = max(pins[i0][1], pins[i1][1]) + 0.35
        benang(img, ctx, pins[i0][0], pins[i1][0], ease_in_out_cubic(progress(t, mulai, 0.7)), a, ctx.warna("aksen", sc))
    for (p, mulai) in pins:
        if t >= mulai:
            pin(img, ctx, p[0], p[1], a, ctx.warna("aksen", sc))
    if sc.get("fig"):
        tag_fig(img, ctx, (ctx.px(40), ctx.px(36)), sc["fig"].get("nomor", "FIG. 07"), sc["fig"].get("judul", ""), a)
    return _akhir(img, ctx, t)


_KERTAS_TEBUSAN = ["#f2eee4", "#1b1b1b", "#e9cf4f", "#d8d2c4", "#b3262d", "#ffffff", "#c9d6df"]
_FONT_TEBUSAN = ["display", "serif", "mono", "sans", "serif-italic"]


@adegan("angka_tebusan")
def angka_tebusan(sc, t, ctx: Ctx):
    """Angka/kata ala surat tebusan: tiap karakter potongan berbeda."""
    dur = sc["durasi"]
    img = latar_karton(ctx, sc, t)
    a = fade_io(t, dur)
    isi = sc["teks"]
    rng = random.Random(sc.get("seed", 4))
    ukuran = ctx.px(sc.get("ukuran", 150))
    potongan = []
    total_w = 0
    for ch in isi:
        if ch == " ":
            potongan.append(None)
            total_w += ukuran * 0.35
            continue
        bg = rng.choice(_KERTAS_TEBUSAN)
        fg = "#ffffff" if bg in ("#1b1b1b", "#b3262d") else "#1b1b1b"
        f = font(rng.choice(_FONT_TEBUSAN), int(ukuran * rng.uniform(0.8, 1.08)))
        tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        l, tp, r, b = tmp.textbbox((0, 0), ch, font=f)
        cw, chh = int(r - l + ukuran * 0.28), int(b - tp + ukuran * 0.28)
        kp = tekstur_kertas(max(8, cw), max(8, chh), bg, 0.05, seed=rng.randint(0, 99)).copy()
        teks(kp, (cw / 2, chh / 2), ch, f, fg, 1)
        kp = potongan_kertas(kp, tepi=0, bayangan=ctx.px(8), sudut_bayangan=(ctx.px(3), ctx.px(5)))
        potongan.append((kp, rng.uniform(-9, 9), rng.uniform(-0.12, 0.12)))
        total_w += kp.width * 0.82
    x = ctx.W / 2 - total_w / 2
    cy = ctx.H / 2
    per = max(0.05, min(0.18, (dur - 1.5) / max(1, len(isi))))
    for i, p in enumerate(potongan):
        if p is None:
            x += ukuran * 0.35
            continue
        kp, rot, dy = p
        k = progress(t, 0.3 + i * per, 0.12)
        if k > 0:
            tempel(img, kp, x + kp.width * 0.41, cy + dy * ukuran, lerp(1.4, 1.0, ease_out_back(k)), rot, a * k)
        x += kp.width * 0.82
    if sc.get("bawah"):
        teks(img, (ctx.W / 2, cy + ukuran * 1.1), sc["bawah"], font("mono", ctx.px(34)), "#f2eee4",
             a * progress(t, 0.6 + len(isi) * per, 0.4), bayangan=3)
    return _akhir(img, ctx, t)


@adegan("kartu_fig")
def kartu_fig(sc, t, ctx: Ctx):
    dur = sc["durasi"]
    img = latar_karton(ctx, sc, t)
    a = fade_io(t, dur)
    kw, kh = int(ctx.W * (0.86 if ctx.vertikal else 0.62)), int(ctx.H * (0.4 if ctx.vertikal else 0.58))
    k = tekstur_kertas(kw, kh, ctx.warna("kertas", sc), 0.05, seed=3).copy()
    d = ImageDraw.Draw(k)
    nomor = sc.get("nomor", "FIG. 02")
    f1 = font("mono", ctx.px(22))
    d.rectangle((ctx.px(30), ctx.px(26), ctx.px(30) + d.textlength(nomor, font=f1) + ctx.px(16), ctx.px(58)),
                fill=rgba(ctx.warna("aksen2", sc)))
    teks(k, (ctx.px(38), ctx.px(42)), nomor, f1, "#1b1b1b", 1, anchor="lm")
    fj = font("serif", ctx.px(64))
    teks(k, (ctx.px(36), ctx.px(120)), sc.get("judul", ""), fj, "#1b1b1b", 1, anchor="lm")
    # garis spidol di bawah judul, tergambar progresif
    lebar = d.textlength(sc.get("judul", ""), font=fj) * ease_out_cubic(progress(t, 0.6, 0.6))
    if lebar > 0:
        y = ctx.px(166)
        pts = [(ctx.px(30) + s * lebar, y + math.sin(s * 9) * ctx.px(3)) for s in (i / 30 for i in range(31))]
        d.line(pts, fill=rgba(ctx.warna("aksen", sc), 0.85), width=ctx.px(9), joint="curve")
    isi = ketik(sc.get("isi", ""), t, 1.0, sc.get("cps", 30))
    teks(k, (ctx.px(36), ctx.px(210)), _bungkus(isi, font("mono", ctx.px(30)), kw - ctx.px(72)),
         font("mono", ctx.px(30)), "#2a2a2a", 1, anchor="la", spasi=ctx.px(12), align="left")
    k = potongan_kertas(k, tepi=0, bayangan=ctx.px(18), sudut_bayangan=(ctx.px(7), ctx.px(12)))
    masuk = ease_out_cubic(progress(t, 0, 0.6))
    tempel(img, k, ctx.W / 2, lerp(ctx.H * 0.56, ctx.H / 2, masuk), 1, sc.get("rot", -1.5), a)
    return _akhir(img, ctx, t)


def _bungkus(isi: str, f, maks: int) -> str:
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    out, baris = [], ""
    for w in isi.split(" "):
        uji = (baris + " " + w).strip()
        if tmp.textlength(uji, font=f) > maks and baris:
            out.append(baris)
            baris = w
        else:
            baris = uji
    out.append(baris)
    return "\n".join(out)
