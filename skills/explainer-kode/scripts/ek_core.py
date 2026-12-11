"""ek_core — fondasi renderer explainer-kode.

Semua visual digambar lewat kode (Pillow + numpy). Tidak ada gambar AI,
tidak ada headless browser. Satu frame = fungsi murni dari (adegan, t),
jadi render deterministik dan bisa dipotong per adegan.

Isi modul:
- easing + helper waktu (progress, stagger)
- tekstur: kertas, grain film, halftone, hujan, vignette
- teks: pencarian font lintas OS, teks dengan bayangan, count-up angka
- gambar vektor: garis putus-putus beranimasi, lingkaran putus-putus,
  bentuk "potongan kertas" (outline putih + bayangan)
- penulis video: pipa frame ke ffmpeg
"""
from __future__ import annotations

import math
import os
import random
import shutil
import subprocess
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------- format

FORMAT = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "16:9-preview": (960, 540),
    "9:16-preview": (540, 960),
}


def ukuran(fmt: str, preview: bool = False) -> tuple[int, int]:
    key = f"{fmt}-preview" if preview else fmt
    if key not in FORMAT:
        raise ValueError(f"format tidak dikenal: {fmt} (pakai 16:9 atau 9:16)")
    return FORMAT[key]


# ---------------------------------------------------------------- waktu

def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return max(a, min(b, x))


def progress(t: float, mulai: float, durasi: float) -> float:
    """0 sebelum mulai, 1 sesudah mulai+durasi, linear di antaranya."""
    if durasi <= 0:
        return 1.0 if t >= mulai else 0.0
    return clamp((t - mulai) / durasi)


def ease_out_cubic(x: float) -> float:
    return 1 - (1 - x) ** 3


def ease_in_out_cubic(x: float) -> float:
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out_back(x: float, s: float = 1.6) -> float:
    x -= 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def lerp(a: float, b: float, x: float) -> float:
    return a + (b - a) * x


def fade_io(t: float, dur: float, masuk: float = 0.35, keluar: float = 0.35) -> float:
    """Opasitas adegan: naik di awal, turun di akhir."""
    return clamp(min(progress(t, 0, masuk), 1 - progress(t, dur - keluar, keluar)))


# ---------------------------------------------------------------- warna

def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def rgba(h: str, a: float = 1.0) -> tuple[int, int, int, int]:
    r, g, b = hex_rgb(h)
    return (r, g, b, int(255 * clamp(a)))


# ---------------------------------------------------------------- font

_FONT_CANDIDATES = {
    "sans": ["Inter-SemiBold.otf", "Inter", "Arial Bold", "arialbd.ttf", "DejaVuSans-Bold.ttf", "DejaVu Sans:bold"],
    "sans-regular": ["Inter-Regular.otf", "Inter", "Arial", "arial.ttf", "DejaVuSans.ttf", "DejaVu Sans"],
    "display": ["InterDisplay-Black.otf", "Inter Display:black", "Arial Black", "ariblk.ttf", "DejaVuSans-Bold.ttf"],
    "serif": ["DejaVuSerif.ttf", "Georgia", "georgia.ttf", "Liberation Serif", "Times New Roman"],
    "serif-italic": ["DejaVuSerif-Italic.ttf", "Georgia Italic", "georgiai.ttf", "Liberation Serif:italic"],
    "mono": ["SpecialElite-Regular.ttf", "Courier Prime", "DejaVuSansMono.ttf", "cour.ttf", "Courier New", "DejaVu Sans Mono"],
}


def _fc_match(pattern: str) -> str | None:
    if not shutil.which("fc-match"):
        return None
    try:
        out = subprocess.run(["fc-match", "-f", "%{family}\t%{file}", pattern], capture_output=True, text=True,
                             timeout=5)
        fam, _, path = out.stdout.strip().partition("\t")
        # fc-match selalu mengembalikan SESUATU; terima hanya bila keluarganya memang yang diminta
        diminta = pattern.split(":")[0].split("-")[0].replace(".ttf", "").replace(".otf", "").lower()
        if diminta.replace(" ", "") not in fam.lower().replace(" ", ""):
            return None
        return path if path and os.path.exists(path) else None
    except (OSError, subprocess.SubprocessError):
        return None


@lru_cache(maxsize=None)
def font_path(peran: str, override: str | None = None) -> str | None:
    """Cari berkas font untuk peran (sans, display, serif, mono...).

    Urutan: override (path atau nama) -> folder fonts/ proyek (env EK_FONTS)
    -> nama yang dikenal Pillow (Windows/macOS) -> fc-match (Linux).
    """
    kandidat = ([override] if override else []) + _FONT_CANDIDATES.get(peran, _FONT_CANDIDATES["sans"])
    folder = os.environ.get("EK_FONTS")
    for k in kandidat:
        if not k:
            continue
        if os.path.exists(k):
            return k
        if folder and os.path.exists(os.path.join(folder, k)):
            return os.path.join(folder, k)
        try:
            ImageFont.truetype(k, 10)
            return k
        except OSError:
            pass
        found = _fc_match(k)
        if found:
            return found
    return None


@lru_cache(maxsize=256)
def font(peran: str, size: int, override: str | None = None) -> ImageFont.FreeTypeFont:
    path = font_path(peran, override)
    if path is None:
        return ImageFont.load_default(size)
    return ImageFont.truetype(path, size)


def teks(img: Image.Image, xy, isi: str, f, warna="#ffffff", alpha: float = 1.0,
         anchor: str = "mm", bayangan: float = 0.0, spasi: int = 6, align: str = "center"):
    """Gambar teks di atas img (RGBA) dengan bayangan lembut opsional."""
    if alpha <= 0:
        return
    lapis = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lapis)
    if bayangan > 0:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).multiline_text((xy[0] + 3, xy[1] + 5), isi, font=f, fill=(0, 0, 0, int(200 * alpha)),
                                          anchor=anchor, spacing=spasi, align=align)
        sh = sh.filter(ImageFilter.GaussianBlur(bayangan))
        img.alpha_composite(sh)
    d.multiline_text(xy, isi, font=f, fill=rgba(warna, alpha), anchor=anchor, spacing=spasi, align=align)
    img.alpha_composite(lapis)


def format_angka(nilai: float, awalan: str = "", akhiran: str = "", desimal: int = 0) -> str:
    s = f"{nilai:,.{desimal}f}"
    return f"{awalan}{s}{akhiran}"


# ---------------------------------------------------------------- tekstur

def _rng(seed) -> np.random.Generator:
    return np.random.default_rng(abs(hash(str(seed))) % (2 ** 32))


@lru_cache(maxsize=32)
def tekstur_kertas(w: int, h: int, warna: str, kekuatan: float = 0.10, seed: int = 7) -> Image.Image:
    """Latar kertas/karton: warna dasar + serat halus + noda besar."""
    rng = _rng(("kertas", w, h, seed))
    base = np.array(hex_rgb(warna), dtype=np.float32)
    halus = rng.normal(0, 1, (h, w)).astype(np.float32)
    kasar = rng.normal(0, 1, (h // 24 + 1, w // 24 + 1)).astype(np.float32)
    kasar_img = Image.fromarray(((kasar - kasar.min()) / (np.ptp(kasar) + 1e-6) * 255).astype(np.uint8))
    kasar = np.asarray(kasar_img.resize((w, h), Image.BICUBIC), dtype=np.float32) / 255 - 0.5
    var = (halus * 0.35 + kasar * 1.6) * kekuatan * 255
    arr = np.clip(base[None, None, :] + var[..., None], 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").filter(ImageFilter.GaussianBlur(0.6)).convert("RGBA")


def grain(img: Image.Image, t: float, kekuatan: float = 0.06) -> Image.Image:
    """Grain film yang berganti tiap frame (deterministik per t)."""
    if kekuatan <= 0:
        return img
    w, h = img.size
    rng = _rng(("grain", round(t * 1000)))
    n = rng.normal(0, 255 * kekuatan, (h // 2, w // 2)).astype(np.float32)
    n_img = Image.fromarray(np.clip(n + 128, 0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    arr += (np.asarray(n_img, dtype=np.float32) - 128)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def vignette(img: Image.Image, kekuatan: float = 0.45) -> Image.Image:
    w, h = img.size
    y, x = np.ogrid[:h, :w]
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    mask = np.clip(1 - kekuatan * np.clip(r - 0.35, 0, None) ** 1.6, 0, 1)
    arr = np.asarray(img.convert("RGB"), dtype=np.float32) * mask[..., None]
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


def halftone(mask: Image.Image, sel: int = 7, warna: str = "#2b2b2b", sudut: float = 20,
             gelap: Image.Image | None = None) -> Image.Image:
    """Isi area `mask` (L) dengan titik-titik halftone.

    `gelap` (L, opsional) mengatur ukuran titik: makin gelap, titik makin besar.
    """
    w, h = mask.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    g = np.asarray(gelap, dtype=np.float32) / 255 if gelap is not None else None
    m = np.asarray(mask, dtype=np.uint8)
    a = math.radians(sudut)
    ca, sa = math.cos(a), math.sin(a)
    diag = int(math.hypot(w, h))
    col = rgba(warna)
    for i in range(-diag, diag, sel):
        for j in range(-diag, diag, sel):
            x = w / 2 + i * ca - j * sa
            y = h / 2 + i * sa + j * ca
            xi, yi = int(x), int(y)
            if 0 <= xi < w and 0 <= yi < h and m[yi, xi] > 127:
                v = 0.55 if g is None else float(g[yi, xi])
                r = sel * 0.5 * math.sqrt(clamp(v, 0.05, 1.0))
                d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    return out


def hujan(img: Image.Image, t: float, jumlah: int = 140, warna: str = "#ffffff", alpha: float = 0.18,
          sudut: float = 12, kecepatan: float = 900, seed: int = 3) -> None:
    w, h = img.size
    rng = random.Random(seed)
    lapis = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lapis)
    dx = math.tan(math.radians(sudut))
    for _ in range(jumlah):
        x0, y0, pj = rng.uniform(-w * 0.2, w), rng.uniform(0, h), rng.uniform(18, 46)
        y = (y0 + t * kecepatan * rng.uniform(0.8, 1.2)) % (h + 60) - 30
        x = x0 + y * dx
        d.line((x, y, x + pj * dx, y + pj), fill=rgba(warna, alpha * rng.uniform(0.5, 1)), width=1)
    img.alpha_composite(lapis)


def berkas_cahaya(img: Image.Image, t: float, alpha: float = 0.10) -> None:
    """Sorot cahaya diagonal yang bergeser pelan (suasana case file)."""
    w, h = img.size
    lapis = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(lapis)
    cx = w * (0.15 + 0.1 * math.sin(t * 0.35))
    d.polygon([(cx, -h * 0.1), (cx + w * 0.22, -h * 0.1), (cx + w * 0.55, h * 1.1), (cx + w * 0.18, h * 1.1)],
              fill=int(255 * alpha))
    lapis = lapis.filter(ImageFilter.GaussianBlur(w * 0.04))
    putih = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    putih.putalpha(lapis)
    img.alpha_composite(putih)


# ---------------------------------------------------------------- vektor

def titik_polyline(pts: list[tuple[float, float]]) -> tuple[list[float], float]:
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    return seg, sum(seg)


def potong_polyline(pts, frac: float):
    """Bagian awal polyline sampai `frac` (0..1) dari panjangnya."""
    if frac >= 1:
        return list(pts)
    seg, total = titik_polyline(pts)
    target = total * clamp(frac)
    out = [pts[0]]
    acc = 0.0
    for i, s in enumerate(seg):
        if acc + s >= target:
            r = (target - acc) / s if s else 0
            out.append((lerp(pts[i][0], pts[i + 1][0], r), lerp(pts[i][1], pts[i + 1][1], r)))
            return out
        acc += s
        out.append(pts[i + 1])
    return out


def kurva(p0, p1, tekuk: float = 0.25, n: int = 64):
    """Kurva kuadratik dari p0 ke p1 yang melengkung ke samping (jalur penerbangan)."""
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    cx, cy = mx - dy * tekuk, my + dx * tekuk
    return [((1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * cx + s ** 2 * p1[0],
             (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * cy + s ** 2 * p1[1]) for s in (i / (n - 1) for i in range(n))]


def garis_putus(d: ImageDraw.ImageDraw, pts, warna, lebar: int = 3, pjg: float = 14, jeda: float = 10,
                geser: float = 0.0):
    """Garis putus-putus sepanjang polyline. `geser` menggerakkan pola (marching ants)."""
    seg, total = titik_polyline(pts)
    if total == 0:
        return
    pola = pjg + jeda
    s = -(geser % pola)
    while s < total:
        a, b = max(s, 0), min(s + pjg, total)
        if b > a:
            pa = potong_polyline(pts, a / total)[-1]
            pb_list = potong_polyline(pts, b / total)
            sub = [pa] + [p for p in pb_list[len(potong_polyline(pts, a / total)):]]
            if len(sub) < 2:
                sub = [pa, pb_list[-1]]
            d.line(sub, fill=warna, width=lebar, joint="curve")
        s += pola


def lingkaran_putus(img: Image.Image, cx, cy, r, warna="#e0313b", lebar: int = 5, frac: float = 1.0,
                    putar: float = 0.0, n_putus: int = 28, alpha: float = 1.0, glow: bool = True):
    """Lingkaran putus-putus ala sorotan peta; `frac` menggambar sebagian lingkaran."""
    lapis = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lapis)
    langkah = 360 / n_putus
    batas = 360 * clamp(frac)
    a = 0.0
    while a < batas:
        a0 = putar + a
        a1 = putar + min(a + langkah * 0.6, batas)
        d.arc((cx - r, cy - r, cx + r, cy + r), a0, a1, fill=rgba(warna, alpha), width=lebar)
        a += langkah
    if glow:
        g = lapis.filter(ImageFilter.GaussianBlur(lebar * 2.2))
        img.alpha_composite(g)
    img.alpha_composite(lapis)


def potongan_kertas(bentuk: Image.Image, tepi: int = 6, warna_tepi="#f4f1ea", bayangan: int = 14,
                    sudut_bayangan=(8, 12), alpha_bayangan: float = 0.55) -> Image.Image:
    """Ubah gambar RGBA jadi 'potongan kertas': outline putih tebal + bayangan jatuh."""
    a = bentuk.getchannel("A")
    pad = tepi + bayangan * 2 + max(sudut_bayangan)
    w, h = bentuk.size
    kanvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    a_pad = Image.new("L", kanvas.size, 0)
    a_pad.paste(a, (pad, pad))
    tebal = a_pad.filter(ImageFilter.MaxFilter(tepi * 2 + 1))
    sh = Image.new("RGBA", kanvas.size, (0, 0, 0, 0))
    sh.putalpha(tebal.point(lambda v: int(v * alpha_bayangan)))
    sh = sh.filter(ImageFilter.GaussianBlur(bayangan / 2))
    kanvas.alpha_composite(sh, sudut_bayangan)
    putih = Image.new("RGBA", kanvas.size, rgba(warna_tepi))
    putih.putalpha(tebal)
    kanvas.alpha_composite(putih)
    kanvas.alpha_composite(bentuk, (pad, pad))
    return kanvas


def tempel(img: Image.Image, obj: Image.Image, cx: float, cy: float, skala: float = 1.0,
           rot: float = 0.0, alpha: float = 1.0) -> None:
    """Tempel obj berpusat di (cx, cy) dengan skala, rotasi (derajat), dan opasitas."""
    if alpha <= 0 or skala <= 0:
        return
    o = obj
    if skala != 1.0:
        o = o.resize((max(1, int(o.width * skala)), max(1, int(o.height * skala))), Image.LANCZOS)
    if rot:
        o = o.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = o.getchannel("A").point(lambda v: int(v * alpha))
        o = o.copy()
        o.putalpha(a)
    img.alpha_composite(o, (int(cx - o.width / 2), int(cy - o.height / 2)))


def gerak_kamera(img: Image.Image, t: float, dur: float, zoom_awal=1.0, zoom_akhir=1.06,
                 fokus=(0.5, 0.5)) -> Image.Image:
    """Ken Burns pelan: zoom dari zoom_awal ke zoom_akhir menuju titik fokus (0..1)."""
    x = ease_in_out_cubic(progress(t, 0, dur))
    z = lerp(zoom_awal, zoom_akhir, x)
    if abs(z - 1.0) < 1e-4:
        return img
    w, h = img.size
    cw, ch = w / z, h / z
    fx, fy = fokus[0] * w, fokus[1] * h
    x0 = clamp(fx - cw / 2, 0, w - cw)
    y0 = clamp(fy - ch / 2, 0, h - ch)
    return img.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BICUBIC)


# ---------------------------------------------------------------- tulis video

class PenulisVideo:
    """Pipa frame RGB ke ffmpeg -> mp4 H.264 yuv420p."""

    def __init__(self, path: str, w: int, h: int, fps: int, crf: int = 18):
        if not shutil.which("ffmpeg"):
            raise RuntimeError("ffmpeg tidak ditemukan di PATH")
        self.proc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
             "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", path],
            stdin=subprocess.PIPE)

    def tulis(self, img: Image.Image) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(img.convert("RGB").tobytes())

    def tutup(self) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.close()
        if self.proc.wait() != 0:
            raise RuntimeError("ffmpeg gagal menulis video")
