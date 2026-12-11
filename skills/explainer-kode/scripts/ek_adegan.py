"""ek_adegan — konteks render, palet gaya, dan registri adegan.

Setiap jenis adegan adalah fungsi `gambar(sc, t, ctx) -> Image RGBA`
yang didaftarkan dengan dekorator @adegan("nama"). `sc` adalah satu
entri `adegan[]` dari plan.json; `t` detik sejak adegan mulai.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

from PIL import Image

PALET = {
    # Gaya A — peta-data (Vox / Johnny Harris / Finn): gelap, satu warna aksen merah.
    "peta-data": {
        "latar": "#0d1015",
        "teks": "#ffffff",
        "sekunder": "#aab3c0",
        "aksen": "#e0313b",
        "aksen2": "#f2c14e",
        "laut": "#0a1724",
        "panel": "#161b22",
        "grain": 0.035,
        "vignette": 0.55,
    },
    # Gaya B — case file (Bruce): karton abu, kertas krem, tinta hitam, benang merah.
    "case-file": {
        "latar": "#5b5f66",
        "teks": "#1b1b1b",
        "sekunder": "#3c3c3c",
        "aksen": "#b3262d",
        "aksen2": "#e9cf4f",
        "kertas": "#efe9dc",
        "tinta": "#1b1b1b",
        "grain": 0.06,
        "vignette": 0.6,
    },
}

REGISTRI: dict[str, callable] = {}


def adegan(nama: str):
    def deco(fn):
        REGISTRI[nama] = fn
        return fn
    return deco


@dataclass
class Ctx:
    W: int
    H: int
    fps: int
    gaya: str
    dasar: str = "."            # folder plan.json; path aset relatif terhadap ini
    palet: dict = field(default_factory=dict)

    @property
    def s(self) -> float:
        """Faktor skala: 1.0 pada sisi pendek 1080 px."""
        return min(self.W, self.H) / 1080

    @property
    def vertikal(self) -> bool:
        return self.H > self.W

    def px(self, v: float) -> int:
        return max(1, int(round(v * self.s)))

    def warna(self, kunci: str, sc: dict | None = None) -> str:
        if sc and kunci in sc.get("warna", {}):
            return sc["warna"][kunci]
        return self.palet.get(kunci, "#ffffff")

    def aset(self, path: str | None) -> Image.Image | None:
        if not path:
            return None
        p = path if os.path.isabs(path) else os.path.join(self.dasar, path)
        if not os.path.exists(p):
            raise FileNotFoundError(f"aset tidak ditemukan: {p}")
        return Image.open(p).convert("RGBA")


def kanvas(ctx: Ctx, warna: str | None = None) -> Image.Image:
    return Image.new("RGBA", (ctx.W, ctx.H), warna or ctx.palet["latar"])
