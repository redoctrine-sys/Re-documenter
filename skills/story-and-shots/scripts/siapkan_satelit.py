#!/usr/bin/env python3
"""siapkan_satelit.py — siapkan cache citra satelit georeferensi untuk
alas `satelit` renderer PETA-GERAK (scripts/peta_gerak.py).

Mengunduh ubin WMTS Web Mercator dari mosaik Sentinel-2 cloudless
buatan EOX (layer `s2cloudless_3857` = mosaik 2016), menjahitnya, lalu
MEMPROYEKSI ULANG ke grid bujur/lintang linier (equirectangular,
EPSG:4326) yang sama dengan proyeksi renderer — sehingga renderer
cukup memotong + mengubah ukuran jendela kamera dari berkas cache,
tanpa warping per frame.

LISENSI (diverifikasi 2026-12-03 dari halaman lisensi EOX di
eox.at/2022/05/sentinel-2-cloudless-2021 dan blog rilis mosaik 2016):
mosaik 2016 berlisensi **CC BY 4.0** — boleh dipakai komersial dengan
atribusi: "Sentinel-2 cloudless - https://s2maps.eu by EOX IT Services
GmbH (Contains modified Copernicus Sentinel data 2016 & 2017)".
PERHATIAN: mosaik EOX tahun 2018+ berlisensi CC BY-NC-SA (NONkomersial)
— JANGAN dipakai untuk produksi; skrip ini sengaja mengunci layer 2016.
Data Copernicus Sentinel sendiri bebas & terbuka (Ketentuan Data
Sentinel Copernicus: pemakaian bebas termasuk komersial, dengan
atribusi data Copernicus).

Pemakaian:
  python3 siapkan_satelit.py --bbox 78.8 5.15 82.3 8.35 --zoom 11 \
      --keluar s2cloudless-lebar.jpg
Keluaran: berkas JPEG + berkas pendamping `<keluar>.json` (bbox,
resolusi m/px, sumber, kredit atribusi persis untuk field
`satelit.kredit` di spec peta_gerak, tanggal pengambilan).

Hanya memakai pustaka standar + Pillow; unduhan lewat curl (opsi -k
dapat ditambah lewat --curl-tidak-aman bila proxy menghalangi TLS —
hanya untuk unduhan data publik ini). Ubin yang gagal diunduh membuat
skrip GAGAL dengan laporan — tidak pernah diisi/ditebak diam-diam.
"""
import argparse, json, math, os, subprocess, sys, datetime

try:
    from PIL import Image
except ImportError:
    sys.exit("siapkan_satelit: Pillow tidak ditemukan (pip install Pillow)")

LAPIS = "s2cloudless_3857"           # mosaik 2016 — CC BY 4.0 (lihat docstring)
MATRIXSET = "g"
URL_POLA = ("https://tiles.maps.eox.at/wmts/1.0.0/{lapis}/default/"
            "{ms}/{z}/{baris}/{kolom}.jpg")
KREDIT = ("Sentinel-2 cloudless - https://s2maps.eu by EOX IT Services GmbH "
          "(Contains modified Copernicus Sentinel data 2016 & 2017), CC BY 4.0")
SUMBER = ("EOX Sentinel-2 cloudless (mosaik 2016), ubin WMTS "
          "tiles.maps.eox.at layer s2cloudless_3857")


def ubin_x(lon, z):
    return (lon + 180.0) / 360.0 * (2 ** z)


def ubin_y(lat, z):
    """Koordinat ubin y pecahan (Web Mercator / slippy)."""
    phi = math.radians(lat)
    return (1.0 - math.log(math.tan(phi) + 1.0 / math.cos(phi)) / math.pi) / 2.0 * (2 ** z)


def unduh(url, tujuan, tidak_aman):
    cmd = ["curl", "-s", "--fail", "--max-time", "90"]
    if tidak_aman:
        cmd.append("-k")
    cmd += [url, "-o", tujuan]
    for percobaan in range(2):
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0 and os.path.getsize(tujuan) > 0:
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description="Siapkan cache citra satelit (EOX Sentinel-2 cloudless 2016, CC BY 4.0)")
    ap.add_argument("--bbox", nargs=4, type=float, required=True,
                    metavar=("LON0", "LAT0", "LON1", "LAT1"),
                    help="kotak georeferensi keluaran (derajat WGS84)")
    ap.add_argument("--zoom", type=int, required=True, help="zoom ubin sumber (Web Mercator)")
    ap.add_argument("--keluar", required=True, help="berkas JPEG keluaran")
    ap.add_argument("--dir-ubin", default=None,
                    help="folder cache ubin mentah (bawaan: di samping keluaran)")
    ap.add_argument("--curl-tidak-aman", action="store_true",
                    help="tambah -k pada curl (hanya bila TLS terhalang proxy; data publik)")
    args = ap.parse_args()
    lon0, lat0, lon1, lat1 = args.bbox
    if not (lon0 < lon1 and lat0 < lat1):
        sys.exit("siapkan_satelit: bbox tidak sah (perlu lon0<lon1, lat0<lat1)")
    z = args.zoom
    dir_ubin = args.dir_ubin or os.path.join(
        os.path.dirname(os.path.abspath(args.keluar)), "ubin-mentah")
    os.makedirs(dir_ubin, exist_ok=True)

    # --- rentang ubin yang menutupi bbox ---
    tx0, tx1 = int(math.floor(ubin_x(lon0, z))), int(math.floor(ubin_x(lon1, z)))
    ty0, ty1 = int(math.floor(ubin_y(lat1, z))), int(math.floor(ubin_y(lat0, z)))
    nx, ny = tx1 - tx0 + 1, ty1 - ty0 + 1
    print(f"zoom {z}: {nx} x {ny} = {nx * ny} ubin (x {tx0}..{tx1}, y {ty0}..{ty1})")

    # --- unduh + jahit mosaik Web Mercator ---
    mosaik = Image.new("RGB", (nx * 256, ny * 256))
    gagal = []
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            berkas = os.path.join(dir_ubin, f"{LAPIS}_{z}_{tx}_{ty}.jpg")
            if not (os.path.exists(berkas) and os.path.getsize(berkas) > 0):
                url = URL_POLA.format(lapis=LAPIS, ms=MATRIXSET, z=z, baris=ty, kolom=tx)
                if not unduh(url, berkas, args.curl_tidak_aman):
                    gagal.append((tx, ty))
                    continue
            try:
                ub = Image.open(berkas).convert("RGB")
            except Exception:
                gagal.append((tx, ty))
                continue
            mosaik.paste(ub, ((tx - tx0) * 256, (ty - ty0) * 256))
        print(f"  baris ubin y={ty} selesai ({ty - ty0 + 1}/{ny})", flush=True)
    if gagal:
        sys.exit(f"siapkan_satelit: {len(gagal)} ubin GAGAL diunduh/dibaca: {gagal[:10]}"
                 " — dilaporkan, tidak diisi tebakan")

    # --- potong mosaik tepat ke bbox (x linier terhadap bujur) ---
    dunia_px = 256.0 * (2 ** z)
    mx0 = (ubin_x(lon0, z) - tx0) * 256
    mx1 = (ubin_x(lon1, z) - tx0) * 256
    my0 = (ubin_y(lat1, z) - ty0) * 256
    my1 = (ubin_y(lat0, z) - ty0) * 256
    mosaik = mosaik.crop((int(round(mx0)), int(round(my0)),
                          int(round(mx1)), int(round(my1))))

    # --- ukuran keluaran: resolusi tanah sumber dipertahankan ---
    lat_tengah = math.radians((lat0 + lat1) / 2)
    lebar_m = (lon1 - lon0) * 111320.0 * math.cos(lat_tengah)
    tinggi_m = (lat1 - lat0) * 110540.0
    m_per_px_sumber = 40075016.686 * math.cos(lat_tengah) / dunia_px
    out_w = max(2, int(round(lebar_m / m_per_px_sumber)))
    out_h = max(2, int(round(tinggi_m / m_per_px_sumber)))
    print(f"mosaik terpotong {mosaik.width}x{mosaik.height} px -> keluaran "
          f"{out_w}x{out_h} px (±{m_per_px_sumber:.1f} m/px)")

    # --- proyeksi ulang Mercator -> equirectangular ---
    # x sudah linier terhadap bujur pada kedua proyeksi; yang berubah
    # hanya pemetaan baris: baris keluaran untuk lintang phi mengambil
    # baris mosaik pada y-Mercator(phi), dicampur linier dua baris
    # tetangga, lalu lebar diskalakan sekali di akhir.
    H_m, W_m = mosaik.height, mosaik.width
    keluar = Image.new("RGB", (out_w, out_h))
    for j in range(out_h):
        lat = lat1 - (j + 0.5) / out_h * (lat1 - lat0)
        # posisi y pecahan lintang ini di mosaik terpotong:
        y_merc = (ubin_y(lat, z) - ty0) * 256 - my0
        y0i = int(math.floor(y_merc))
        frac = y_merc - y0i
        y0i = max(0, min(H_m - 2, y0i))
        strip_a = mosaik.crop((0, y0i, W_m, y0i + 1)).resize((out_w, 1), Image.LANCZOS)
        strip_b = mosaik.crop((0, y0i + 1, W_m, y0i + 2)).resize((out_w, 1), Image.LANCZOS)
        baris = Image.blend(strip_a, strip_b, frac) if frac > 0 else strip_a
        keluar.paste(baris, (0, j))
        if j % 500 == 0:
            print(f"  proyeksi ulang baris {j}/{out_h}", flush=True)

    keluar.save(args.keluar, quality=90)
    info = {
        "berkas": os.path.abspath(args.keluar),
        "bbox": [lon0, lat0, lon1, lat1],
        "proyeksi": "equirectangular (bujur/lintang linier, EPSG:4326)",
        "ukuran_px": [out_w, out_h],
        "resolusi_m_per_px": round(m_per_px_sumber, 2),
        "zoom_ubin_sumber": z,
        "sumber": SUMBER,
        "lisensi": "CC BY 4.0 (mosaik EOX 2016); data dasar Copernicus Sentinel bebas & terbuka",
        "kredit_untuk_spec": KREDIT,
        "diambil": datetime.date.today().isoformat(),
    }
    pendamping = args.keluar + ".json"
    with open(pendamping, "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2, ensure_ascii=False)
    print(f"SELESAI: {args.keluar} ({out_w}x{out_h}) + {pendamping}")
    print(f"kredit untuk spec: {KREDIT}")


if __name__ == "__main__":
    main()
