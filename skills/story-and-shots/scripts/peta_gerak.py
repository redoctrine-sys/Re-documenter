#!/usr/bin/env python3
"""peta_gerak.py — renderer PETA-GERAK deterministik (story-and-shots).

Mengimplementasikan "Standar eksekusi PETA" + "Perlakuan PETA-GERAK"
(references/mode-dokumenter.md): peta bergerak dirender dari SATU berkas
spec JSON dan data geografis asli (Natural Earth + OpenStreetMap), dengan
tema terkunci per seri. Gerak adalah interpolasi atas larik `beats` di
spec — kamera, garis rute, pin, dan redup semuanya fungsi murni nomor
frame (deterministik: spec yang sama -> video yang sama).

Komponen gerak v1: fly-to (diakhiri marker drop), route animation
(garis menggambar diri dari geometri rel/jalan ASLI di data OSM —
bukan garis lurus antar-kota), fly-along (kamera menyusuri tepi depan
garis), spotlight dimming (fokus 1,0; konteks 0,35-0,55 dari spec),
marker drop, label callout. Keluaran: MP4 1920x1080 30fps; peta hidup
di area gambar 1920x945 (tata letak pita subtitle 7/8 + 1/8); pita
bawah dibiarkan polos berwarna tinta tema (wilayah subtitle narasi).

Alas peta dipilih spec lewat field `alas`: "vektor" (bawaan — dasar
vektor Natural Earth/OSM seperti di atas) atau "satelit" — citra
satelit georeferensi (grid bujur/lintang linier) digambar sebagai
dasar dan overlay vektor yang sama (rel konteks, rute, pin, label,
spotlight) hidup di atasnya. Cache citra disiapkan oleh
scripts/siapkan_satelit.py (mosaik Sentinel-2 cloudless EOX 2016,
CC BY 4.0); baris atribusi citra ikut tercetak pada baris sumber dan
tidak bisa dimatikan dari spec.

Pemakaian:
  python3 peta_gerak.py cek    spec.json
  python3 peta_gerak.py render spec.json -o keluar.mp4 [--dir-frame DIR]

Hanya memakai pustaka standar + Pillow; video dienkode lewat ffmpeg.
Dokumentasi format spec: references/peta-gerak.md.
"""
import argparse, json, math, os, re, subprocess, sys, heapq

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("peta_gerak: Pillow tidak ditemukan (pip install Pillow)")

# ---------------------------------------------------------------- kanvas
W, H = 1920, 1080          # kanvas tayang
PIC_H = 945                # area gambar (7/8 atas); pita subtitle 135 px
FPS = 30
AMAN_X = round(0.05 * W)   # margin aman teks: inset 5% area gambar
AMAN_Y = round(0.05 * PIC_H)
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

# ---------------------------------------------------------------- tema
# Tema pertama: "krem-peraliya" — palet yang sama dengan renderer peta
# diam produksi Peraliya (buat_peta.py), agar satu seri satu register.
TEMA = {
    "krem-peraliya": {
        "laut": "#B7CCC5", "darat": "#DED6C3", "tepi_darat": "#8A8272",
        "pantai": "#5E7A72", "rel_konteks": "#3A444C", "tinta": "#22303A",
        "aksen": "#A33327", "label_latar": "#E8E2D4", "label_teks": "#22303A",
        "sumber_teks": "#44525B", "redup_latar": "#46524B", "pita": "#22303A",
        "teks_laut": "#3D5A54",
        "sumber": "Data peta: © OpenStreetMap contributors (ODbL) · Natural Earth (domain publik)",
    },
}

POLA_KODE_INTERNAL = re.compile(
    r"\b(F|K|KC|KF|SH|C)-\d+\b|\b(SH|F|K)\d{1,3}\b|lembar fakta|versi rakitan|"
    r"lintas[- ]shot|celah C-", re.IGNORECASE)


def hx(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def font(nama, ukuran):
    path = os.path.join(FONT_DIR, nama)
    if os.path.exists(path):
        return ImageFont.truetype(path, ukuran)
    return ImageFont.load_default()


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_inout_cubic(p):
    p = clamp(p)
    return 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2


def ease_out_cubic(p):
    p = clamp(p)
    return 1 - (1 - p) ** 3


def smooth(p):
    p = clamp(p)
    return p * p * (3 - 2 * p)


EASING = {"halus": ease_inout_cubic, "linier": lambda p: clamp(p)}


# ---------------------------------------------------------------- geo
def hav(a, b):
    R = 6371000.0
    p1, p2 = math.radians(a[1]), math.radians(b[1])
    dp = p2 - p1
    dl = math.radians(b[0] - a[0])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def muat_data(spec):
    """Muat cincin daratan Natural Earth + way pantai/rel OSM."""
    d = spec["data"]
    land = json.load(open(d["natural_earth_land"]))
    rings = []
    for f in land["features"]:
        g = f.get("geometry") or {}
        if g.get("type") == "Polygon":
            rings.append(g["coordinates"][0])
        elif g.get("type") == "MultiPolygon":
            rings.extend(p[0] for p in g["coordinates"])
    osm = json.load(open(d["osm"]))
    rail, coast = [], []
    for e in osm.get("elements", []):
        if e.get("type") != "way" or "geometry" not in e:
            continue
        pts = [(g["lon"], g["lat"]) for g in e["geometry"]]
        t = e.get("tags", {})
        if t.get("railway") == "rail":
            rail.append(pts)
        elif t.get("natural") == "coastline":
            coast.append(pts)
    return rings, rail, coast


def saring_bbox(pts_list, ext):
    """Buang fitur yang bbox-nya di luar extent dunia (+margin)."""
    out = []
    for pts in pts_list:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        if max(xs) < ext[0] or min(xs) > ext[1] or max(ys) < ext[2] or min(ys) > ext[3]:
            continue
        out.append(pts)
    return out


def _di_dalam(p, ext):
    return ext[0] <= p[0] <= ext[1] and ext[2] <= p[1] <= ext[3]


def potong_garis(ways, ext):
    """Potong way garis ke extent: simpan titik di dalam extent plus satu
    tetangga di tiap ujung run (agar segmen yang melintasi tepi tetap
    tergambar sampai tepi). Extent selalu lebih luas dari semua pandangan
    kamera, jadi pemotongan tidak mengubah apa pun yang terlihat — ia
    hanya membuang kerja gambar di luar layar."""
    hasil = []
    for w in ways:
        dalam = [_di_dalam(p, ext) for p in w]
        simpan = [d or (i > 0 and dalam[i - 1]) or (i < len(w) - 1 and dalam[i + 1])
                  for i, d in enumerate(dalam)]
        run = []
        for p, s in zip(w, simpan):
            if s:
                run.append(p)
            else:
                if len(run) >= 2:
                    hasil.append(run)
                run = []
        if len(run) >= 2:
            hasil.append(run)
    return hasil


def _titik_di_poligon(pt, ring):
    """Ray casting: apakah titik berada di dalam cincin?"""
    x, y = pt
    dalam = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            dalam = not dalam
        j = i
    return dalam


def potong_cincin(rings, ext):
    """Potong cincin poligon daratan ke extent. Mengembalikan
    (cincin_terpotong, latar_darat): latar_darat True bila seluruh extent
    berada di dalam satu cincin raksasa tanpa titik di dalam extent
    (kasus pandangan di tengah daratan) — cincin itu diganti persegi
    latar berwarna darat. Kord penutup cincin terpotong selalu jatuh di
    pita margin extent, di luar semua pandangan kamera."""
    tengah = ((ext[0] + ext[1]) / 2, (ext[2] + ext[3]) / 2)
    hasil, latar = [], False
    for ring in saring_bbox(rings, ext):
        kept = [p for p in ring if _di_dalam(p, ext)]
        if len(kept) == len(ring):
            hasil.append(ring)
        elif kept:
            if len(kept) >= 3:
                hasil.append(kept)
        elif _titik_di_poligon(tengah, ring):
            latar = True
    return hasil, latar


def bangun_graf(rail_ways):
    def key(p):
        return (round(p[0], 6), round(p[1], 6))
    g = {}
    for w in rail_ways:
        for a, b in zip(w, w[1:]):
            ka, kb = key(a), key(b)
            g.setdefault(ka, []).append(kb)
            g.setdefault(kb, []).append(ka)
    return g


def cari_rute(graf, dari, ke):
    """A* di atas graf rel OSM: geometri rute = geometri jalur aslinya."""
    def snap(p):
        return min(graf.keys(), key=lambda k: hav(k, p))
    s, gnode = snap(dari), snap(ke)
    snap_dari, snap_ke = hav(s, dari), hav(gnode, ke)
    openh = [(0.0, s)]
    came, cost = {s: None}, {s: 0.0}
    while openh:
        _, cur = heapq.heappop(openh)
        if cur == gnode:
            break
        for nb in graf[cur]:
            nc = cost[cur] + hav(cur, nb)
            if nb not in cost or nc < cost[nb]:
                cost[nb] = nc
                came[nb] = cur
                heapq.heappush(openh, (nc + hav(nb, gnode), nb))
    if gnode not in came:
        return None, snap_dari, snap_ke
    path, cur = [], gnode
    while cur is not None:
        path.append(cur)
        cur = came[cur]
    return path[::-1], snap_dari, snap_ke


def kumulatif(path):
    cum = [0.0]
    for a, b in zip(path, path[1:]):
        cum.append(cum[-1] + hav(a, b))
    return cum  # meter


def titik_pada(path, cum, frac):
    """Posisi (lon,lat) pada jarak frac * total di sepanjang rute."""
    target = clamp(frac) * cum[-1]
    lo, hi = 0, len(cum) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if cum[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    i = max(1, lo)
    seg = cum[i] - cum[i - 1]
    f = 0.0 if seg == 0 else (target - cum[i - 1]) / seg
    a, b = path[i - 1], path[i]
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)


def fraksi_titik(path, cum, pt):
    """Fraksi jarak titik acuan terdekat pada rute (untuk pemicu pin)."""
    best_i, best_d = 0, float("inf")
    for i, p in enumerate(path):
        dd = hav(p, pt)
        if dd < best_d:
            best_d, best_i = dd, i
    return cum[best_i] / cum[-1] if cum[-1] else 0.0, best_d


# ---------------------------------------------------------------- spec
def muat_spec(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def titik_spec(spec, nama):
    for t in spec.get("titik", []):
        if t["nama"] == nama:
            return (t["lon"], t["lat"])
    return None


def validasi(spec):
    """Kembalikan (galat[], peringatan[], info{}). Mengikuti standar PETA:
    yang gagal dicocokkan dilaporkan, tidak ditebak."""
    galat, peringatan = [], []
    tema_nama = spec.get("tema")
    if tema_nama not in TEMA:
        galat.append(f"tema tidak dikenal: {tema_nama!r} (tersedia: {', '.join(TEMA)})")
    redup = spec.get("redup_konteks", 0.35)
    if not (0.35 <= redup <= 0.55):
        galat.append(f"redup_konteks {redup} di luar rentang kerja doktrin 0,35-0,55")
    alas = spec.get("alas", "vektor")
    if alas not in ("vektor", "satelit"):
        galat.append(f"alas tidak dikenal: {alas!r} (pilihan: vektor, satelit)")
    if alas == "satelit":
        sat = spec.get("satelit") or {}
        lapisan = sat.get("lapisan") or []
        if not lapisan:
            galat.append("alas satelit wajib punya satelit.lapisan "
                         "(cache citra georeferensi)")
        for i, lap in enumerate(lapisan):
            bb = lap.get("bbox") or []
            if not lap.get("berkas"):
                galat.append(f"satelit.lapisan {i}: berkas citra kosong")
            if len(bb) != 4 or not (bb[0] < bb[2] and bb[1] < bb[3]):
                galat.append(f"satelit.lapisan {i}: bbox tidak sah {bb!r} "
                             "(perlu [lon0, lat0, lon1, lat1])")
        if not (sat.get("kredit") or "").strip():
            galat.append("alas satelit wajib punya satelit.kredit (atribusi citra; "
                         "baris atribusi tidak bisa dimatikan)")
        # T9 (review Sonnet, diperbaiki tahap 3 2026-12-03): saklar sumber_teks
        # tidak boleh membuang kredit satelit — penggantian baris sumber pada
        # alas satelit hanya sah bila kredit citra tetap termuat di dalamnya.
        st = spec.get("sumber_teks")
        if isinstance(st, str) and st.strip():
            kredit = (sat.get("kredit") or "").strip()
            if kredit and kredit not in st:
                galat.append("sumber_teks mengganti baris sumber tanpa memuat kredit "
                             "citra satelit — baris atribusi satelit tidak bisa "
                             "dimatikan/dikosongkan dari spec (risiko lisensi)")
    beats = spec.get("beats")
    if not beats:
        galat.append("larik beats kosong — spec PETA-GERAK wajib punya beats")
    for i, b in enumerate(beats or []):
        if b.get("durasi", 0) <= 0:
            galat.append(f"beat {i}: durasi harus > 0")
        if b.get("tahan", 0) < 0:
            galat.append(f"beat {i}: tahan tidak boleh negatif")
        kj = (b.get("kamera") or {}).get("jenis")
        if kj not in ("fly-to", "fly-along", "tetap"):
            galat.append(f"beat {i}: kamera.jenis tidak dikenal: {kj!r}")
        if kj == "fly-to":
            k = b["kamera"]
            if "pusat" not in k or "rentang_lon" not in k:
                galat.append(f"beat {i}: fly-to wajib punya pusat + rentang_lon")
        if kj == "fly-along" and not b.get("rute"):
            galat.append(f"beat {i}: fly-along wajib menyusuri segmen rute (field rute)")
        if b.get("rute") and not spec.get("rute"):
            galat.append(f"beat {i}: memakai rute tetapi spec tidak mendefinisikan rute")
        for pin in b.get("pin", []):
            nama = pin.get("titik")
            if nama and titik_spec(spec, nama) is None and ("lon" not in pin):
                galat.append(f"beat {i}: pin menunjuk titik tak dikenal: {nama!r} "
                             "(dilaporkan, tidak ditebak posisinya)")
    r = spec.get("rute")
    if r:
        for ujung in ("dari", "ke"):
            if titik_spec(spec, r[ujung]) is None:
                galat.append(f"rute.{ujung} menunjuk titik tak dikenal: {r[ujung]!r}")
    # larangan kode internal pada teks penonton (standar PETA butir 8)
    teks = [spec.get("judul") or ""]
    for b in beats or []:
        for pin in b.get("pin", []):
            teks.append(pin.get("label") or "")
    for t in teks:
        if t and POLA_KODE_INTERNAL.search(t):
            peringatan.append(f"teks penonton terindikasi kode internal: {t!r}")
    return galat, peringatan


# ---------------------------------------------------------------- garis waktu
class GarisWaktu:
    """Semua keadaan visual sebagai fungsi murni waktu t (detik)."""

    def __init__(self, spec, rute_path=None, rute_cum=None):
        self.spec = spec
        self.path, self.cum = rute_path, rute_cum
        self.beats = []
        t = 0.0
        cam = self._cam_dari(spec["kamera_awal"])
        for b in spec["beats"]:
            mulai = t
            gerak_selesai = mulai + b["durasi"]
            selesai = gerak_selesai + b.get("tahan", 0.0)
            target = self._target_kamera(b, cam)
            self.beats.append({
                "spec": b, "mulai": mulai, "gerak_selesai": gerak_selesai,
                "selesai": selesai, "cam_awal": cam, "cam_target": target,
            })
            cam = self._cam_akhir(b, target)
            t = selesai
        self.total = t
        # interval sorot (spotlight) untuk redup yang halus
        self.interval_sorot = [(x["mulai"], x["selesai"]) for x in self.beats
                               if x["spec"].get("sorot")]
        # pemicu pin: (waktu, pin, titik lonlat, fraksi rute)
        self.pin = []
        for x in self.beats:
            b = x["spec"]
            for pin in b.get("pin", []):
                pt = self._titik_pin(pin)
                if pt is None:
                    continue
                if b.get("rute") and self.path:
                    frac, _ = fraksi_titik(self.path, self.cum, pt)
                    # waktu saat tepi depan garis melewati fraksi ini
                    seg = b["rute"]
                    if seg["ke"] > seg["dari"]:
                        f = (frac - seg["dari"]) / (seg["ke"] - seg["dari"])
                    else:
                        f = 0.0
                    waktu = x["mulai"] + clamp(f) * b["durasi"]
                else:
                    waktu = x["gerak_selesai"] - 0.05
                self.pin.append({"waktu": waktu, "pin": pin, "titik": pt})

    def _cam_dari(self, k):
        return {"pusat": tuple(k["pusat"]), "rentang": float(k["rentang_lon"])}

    def _target_kamera(self, b, cam_awal):
        k = b.get("kamera") or {}
        if k.get("jenis") == "fly-to":
            return {"pusat": tuple(k["pusat"]), "rentang": float(k["rentang_lon"])}
        if k.get("jenis") == "fly-along":
            return {"pusat": cam_awal["pusat"], "rentang": float(k["rentang_lon"])}
        return dict(cam_awal)

    def _cam_akhir(self, b, target):
        k = b.get("kamera") or {}
        if k.get("jenis") == "fly-along" and b.get("rute") and self.path:
            ujung = titik_pada(self.path, self.cum, b["rute"]["ke"])
            return {"pusat": ujung, "rentang": target["rentang"]}
        return dict(target)

    def _titik_pin(self, pin):
        if "lon" in pin and "lat" in pin:
            return (pin["lon"], pin["lat"])
        return titik_spec(self.spec, pin.get("titik"))

    def _beat_pada(self, t):
        for x in self.beats:
            if t <= x["selesai"]:
                return x
        return self.beats[-1]

    def kamera(self, t):
        x = self._beat_pada(t)
        b = x["spec"]
        k = b.get("kamera") or {}
        ez = EASING.get(b.get("easing", "halus"), ease_inout_cubic)
        if t <= x["mulai"]:
            return dict(x["cam_awal"])
        if t >= x["gerak_selesai"]:
            return self._cam_akhir(b, x["cam_target"])
        p = (t - x["mulai"]) / b["durasi"]
        a, tg = x["cam_awal"], x["cam_target"]
        rentang = a["rentang"] + (tg["rentang"] - a["rentang"]) * ez(p)
        if k.get("jenis") == "fly-along" and b.get("rute") and self.path:
            kepala = titik_pada(self.path, self.cum, self.terungkap(t))
            campur = smooth(min(1.0, (t - x["mulai"]) / 1.0))
            pusat = (a["pusat"][0] + (kepala[0] - a["pusat"][0]) * campur,
                     a["pusat"][1] + (kepala[1] - a["pusat"][1]) * campur)
            return {"pusat": pusat, "rentang": rentang}
        pusat = (a["pusat"][0] + (tg["pusat"][0] - a["pusat"][0]) * ez(p),
                 a["pusat"][1] + (tg["pusat"][1] - a["pusat"][1]) * ez(p))
        return {"pusat": pusat, "rentang": rentang}

    def terungkap(self, t):
        """Fraksi rute yang sudah tergambar pada waktu t."""
        nilai = 0.0
        for x in self.beats:
            seg = x["spec"].get("rute")
            if not seg:
                continue
            if t <= x["mulai"]:
                break
            if t >= x["gerak_selesai"]:
                nilai = seg["ke"]
            else:
                p = (t - x["mulai"]) / x["spec"]["durasi"]
                nilai = seg["dari"] + (seg["ke"] - seg["dari"]) * p
                break
        return nilai

    def faktor_redup(self, t, redup_konteks):
        """1,0 = konteks penuh; redup_konteks = konteks diredupkan (sorot)."""
        RAMP = 0.45
        val = 1.0
        for (a, b) in self.interval_sorot:
            if a - RAMP <= t <= b + RAMP:
                if t < a:
                    f = redup_konteks + (1 - redup_konteks) * (1 - (t - (a - RAMP)) / RAMP)
                elif t > b:
                    f = redup_konteks + (1 - redup_konteks) * ((t - b) / RAMP)
                else:
                    f = redup_konteks
                val = min(val, f)
        return val


# ---------------------------------------------------------------- render
class Perender:
    def __init__(self, spec):
        self.spec = spec
        self.tema = TEMA[spec["tema"]]
        self.warna = {k: hx(v) for k, v in self.tema.items()
                      if isinstance(v, str) and v.startswith("#")}
        rings, rail, coast = muat_data(spec)
        # rute asli dari data OSM (graf dibangun dari SEMUA way rel di
        # berkas data, bukan hanya yang tersaring extent gambar)
        self.path, self.cum = None, None
        self.info_rute = None
        if spec.get("rute"):
            graf = bangun_graf(rail)
            dari = titik_spec(spec, spec["rute"]["dari"])
            ke = titik_spec(spec, spec["rute"]["ke"])
            path, sd, sk = cari_rute(graf, dari, ke)
            if path is None:
                raise SystemExit("peta_gerak: rute tidak ditemukan di graf rel OSM "
                                 "(dilaporkan, tidak diganti garis lurus)")
            self.path, self.cum = path, kumulatif(path)
            self.info_rute = {"panjang_km": self.cum[-1] / 1000.0,
                              "snap_dari_m": sd, "snap_ke_m": sk}
            maks = spec["rute"].get("snap_maks_m", 2000)
            if sd > maks or sk > maks:
                raise SystemExit(
                    f"peta_gerak: titik ujung rute terlalu jauh dari rel OSM "
                    f"(dari {sd:.0f} m, ke {sk:.0f} m; batas {maks} m) — dilaporkan, tidak ditebak")
        # extent dunia = gabungan semua pandangan kamera + bbox rute +
        # bantalan; geometri lalu DIPOTONG ke extent ini (kerja gambar
        # per frame hanya untuk yang mungkin terlihat)
        ext = self._extent_dunia(spec)
        self.ext = ext
        self.rings, self.latar_darat = potong_cincin(rings, ext)
        self.rail = potong_garis(rail, ext)
        self.coast = potong_garis(coast, ext)
        self.lat_ref = math.radians((ext[2] + ext[3]) / 2)
        self.gw = GarisWaktu(spec, self.path, self.cum)
        self.f_judul = font("DejaVuSans-Bold.ttf", 33)
        self.f_label = font("DejaVuSans-Bold.ttf", 30)
        self.f_label_kecil = font("DejaVuSans-Bold.ttf", 25)
        self.f_sumber = font("DejaVuSans.ttf", 20)
        self.f_laut = font("DejaVuSans-Oblique.ttf", 30)
        # --- alas satelit: muat cache citra + uji cakupan jendela ---
        self.alas = spec.get("alas", "vektor")
        self.lapisan_satelit = []
        self.info_satelit = None
        if self.alas == "satelit":
            self._muat_satelit()
        # --- baris sumber final; fontnya dikecilkan sampai muat area
        # aman (baris atribusi satelit panjang) — sama seperti judul:
        # dikecilkan, tidak pernah keluar tepi ---
        self.teks_sumber = self._teks_sumber()
        ukuran = 20
        while ukuran > 12:
            f = font("DejaVuSans.ttf", ukuran)
            lebar = ImageDraw.Draw(Image.new("RGB", (8, 8))).textlength(
                self.teks_sumber, font=f)
            if lebar <= W - 2 * AMAN_X:
                break
            ukuran -= 1
        self.f_sumber = font("DejaVuSans.ttf", ukuran)

    def _extent_dunia(self, spec):
        kotak = []
        def tambah(pusat, rentang):
            lat_span = rentang * math.cos(math.radians(pusat[1])) * PIC_H / W
            kotak.append((pusat[0] - rentang / 2, pusat[0] + rentang / 2,
                          pusat[1] - lat_span / 2, pusat[1] + lat_span / 2))
        tambah(spec["kamera_awal"]["pusat"], spec["kamera_awal"]["rentang_lon"])
        for b in spec["beats"]:
            k = b.get("kamera") or {}
            if k.get("jenis") == "fly-to":
                tambah(k["pusat"], k["rentang_lon"])
        for t in spec.get("titik", []):
            kotak.append((t["lon"], t["lon"], t["lat"], t["lat"]))
        # fly-along: jendela kamera berpusat di titik-titik sepanjang
        # rute — sertakan bbox rute diperluas setengah rentang terbesar
        if self.path:
            xs = [p[0] for p in self.path]
            ys = [p[1] for p in self.path]
            rentang_maks = max([spec["kamera_awal"]["rentang_lon"]] +
                               [(b.get("kamera") or {}).get("rentang_lon", 0)
                                for b in spec["beats"]])
            lat_span_maks = rentang_maks * PIC_H / W
            kotak.append((min(xs) - rentang_maks / 2, max(xs) + rentang_maks / 2,
                          min(ys) - lat_span_maks / 2, max(ys) + lat_span_maks / 2))
        x0 = min(k[0] for k in kotak); x1 = max(k[1] for k in kotak)
        y0 = min(k[2] for k in kotak); y1 = max(k[3] for k in kotak)
        mx = (x1 - x0) * 0.10 + 0.05
        my = (y1 - y0) * 0.10 + 0.05
        return (x0 - mx, x1 + mx, y0 - my, y1 + my)

    def _teks_sumber(self):
        """Baris sumber yang tercetak. Pada alas satelit, kredit citra
        dari spec selalu ikut tercetak dan TIDAK bisa dimatikan dari
        spec: `cek` menggagalkan spec yang `sumber_teks`-nya membuang
        kredit (T9), dan fungsi ini secara defensif menempelkan kembali
        kredit bila baris pengganti tidak memuatnya."""
        if self.spec.get("sumber_teks"):
            teks = self.spec["sumber_teks"]
            if self.alas == "satelit":
                kredit = (self.spec.get("satelit") or {}).get("kredit") or ""
                if kredit and kredit not in teks:
                    teks = teks + " · Citra satelit: " + kredit
            return teks
        if self.alas == "satelit":
            return (self.tema["sumber"] + " · Citra satelit: "
                    + self.spec["satelit"]["kredit"])
        return self.tema["sumber"]

    def _jendela(self, pusat, rentang):
        """Persegi bujur/lintang jendela kamera (pusat, rentang_lon) —
        rumus yang sama dengan proyeksi(): tinggi jendela diturunkan
        dari rentang bujur lewat cos(lat_ref) dan rasio area gambar."""
        clon, clat = pusat
        lat_span = rentang * math.cos(self.lat_ref) * PIC_H / W
        return (clon - rentang / 2, clat - lat_span / 2,
                clon + rentang / 2, clat + lat_span / 2)

    def _lapisan_untuk(self, jendela):
        """Lapisan satelit tertajam yang menutupi PENUH jendela ini
        (satu lapisan per jendela — tidak ada jahitan di dalam frame)."""
        calon = [l for l in self.lapisan_satelit
                 if l["bbox"][0] <= jendela[0] and l["bbox"][1] <= jendela[1]
                 and l["bbox"][2] >= jendela[2] and l["bbox"][3] >= jendela[3]]
        if not calon:
            return None
        return min(calon, key=lambda l: l["m_per_px"])

    def _muat_satelit(self):
        sat = self.spec["satelit"]
        for lap in sat["lapisan"]:
            berkas = lap["berkas"]
            if not os.path.exists(berkas):
                raise SystemExit(
                    f"peta_gerak: berkas citra satelit tidak ditemukan: {berkas} "
                    "(dilaporkan, tidak diganti alas lain)")
            img = Image.open(berkas).convert("RGB")
            img.load()
            bb = tuple(lap["bbox"])
            lebar_m = hav((bb[0], bb[1]), (bb[2], bb[1]))
            self.lapisan_satelit.append(
                {"img": img, "bbox": bb, "m_per_px": lebar_m / img.width})
        # uji cakupan SEBELUM render: setiap jendela kamera yang akan
        # dipakai (awal, tiap target fly-to, contoh jendela fly-along
        # di sepanjang rute) harus tertutup penuh oleh satu lapisan
        jendela = [self._jendela(self.spec["kamera_awal"]["pusat"],
                                 self.spec["kamera_awal"]["rentang_lon"])]
        for b in self.spec["beats"]:
            k = b.get("kamera") or {}
            if k.get("jenis") == "fly-to":
                jendela.append(self._jendela(k["pusat"], k["rentang_lon"]))
            elif k.get("jenis") == "fly-along" and self.path:
                for fr in (0.0, 0.25, 0.5, 0.75, 1.0):
                    jendela.append(self._jendela(
                        titik_pada(self.path, self.cum, fr), k["rentang_lon"]))
        kurang = [j for j in jendela if not self._lapisan_untuk(j)]
        if kurang:
            raise SystemExit(
                f"peta_gerak: cache satelit tidak menutupi {len(kurang)} jendela "
                f"kamera, mis. {kurang[0]} — dilaporkan, tidak diganti alas "
                "vektor diam-diam")
        self.info_satelit = [
            {"bbox": l["bbox"], "m_per_px": round(l["m_per_px"], 1),
             "px": (l["img"].width, l["img"].height)}
            for l in self.lapisan_satelit]

    def _gambar_satelit(self, cam):
        """Potong jendela kamera dari lapisan satelit tertajam yang
        menutupinya. Grid citra cache linier terhadap bujur/lintang —
        proyeksi yang sama dengan proyeksi() — sehingga potong + skala
        ke area gambar sudah tepat georeferensinya."""
        jendela = self._jendela(cam["pusat"], cam["rentang"])
        lap = self._lapisan_untuk(jendela)
        if lap is None:
            raise SystemExit(
                f"peta_gerak: tidak ada lapisan satelit menutupi jendela "
                f"{jendela} — render dihentikan, tidak ditebak")
        img, bb = lap["img"], lap["bbox"]
        iw, ih = img.size
        x0 = (jendela[0] - bb[0]) / (bb[2] - bb[0]) * iw
        x1 = (jendela[2] - bb[0]) / (bb[2] - bb[0]) * iw
        y0 = (bb[3] - jendela[3]) / (bb[3] - bb[1]) * ih
        y1 = (bb[3] - jendela[1]) / (bb[3] - bb[1]) * ih
        kotak = (max(0, int(math.floor(x0))), max(0, int(math.floor(y0))),
                 min(iw, int(math.ceil(x1))), min(ih, int(math.ceil(y1))))
        return img.crop(kotak).resize((W, PIC_H), Image.LANCZOS)

    # proyeksi lon/lat -> piksel layar untuk keadaan kamera tertentu
    def proyeksi(self, cam):
        clon, clat = cam["pusat"]
        span = cam["rentang"]
        # lebar jendela dalam derajat terproyeksi (x dikoreksi cos lat)
        def ke_layar(lon, lat):
            x = (lon - clon) * math.cos(self.lat_ref) / span * W + W / 2
            lat_span = span * math.cos(self.lat_ref) * PIC_H / W
            y = (clat - lat) / lat_span * PIC_H + PIC_H / 2
            return (x, y)
        return ke_layar

    def gambar_dasar(self, cam, faktor_redup):
        """Peta dasar (konteks) satu frame. Alas vektor: daratan,
        pantai, rel konteks, label laut. Alas satelit: citra georeferensi
        sebagai dasar (daratan & garis pantai adalah citranya sendiri,
        jadi poligon daratan dan garis pantai vektor tidak digambar),
        rel konteks + label laut tetap digambar di atasnya. Keduanya
        diredupkan menuju warna latar redup saat sorot aktif."""
        proy = self.proyeksi(cam)
        if self.alas == "satelit":
            img = self._gambar_satelit(cam)
            dr = ImageDraw.Draw(img)
        else:
            img = Image.new("RGB", (W, PIC_H), self.warna["laut"])
            dr = ImageDraw.Draw(img)
            if self.latar_darat:
                dr.rectangle([0, 0, W, PIC_H], fill=self.warna["darat"])
            for ring in self.rings:
                pts = [proy(lon, lat) for lon, lat in ring]
                dr.polygon(pts, fill=self.warna["darat"], outline=self.warna["tepi_darat"], width=1)
            for w_ in self.coast:
                dr.line([proy(*p) for p in w_], fill=self.warna["pantai"], width=2)
        for w_ in self.rail:
            pts = [proy(*p) for p in w_]
            if self.alas == "satelit":
                # standar kontras satelit (story-and-shots butir 8 sub-
                # aturan): garis jalur di atas tekstur satelit wajib
                # mencolok — halasi gelap + inti oranye terang; garis
                # putih/kelam tipis tenggelam di tekstur dan tidak lulus
                dr.line(pts, fill=(23, 34, 43), width=7, joint="curve")
                dr.line(pts, fill=(255, 122, 51), width=3, joint="curve")
            else:
                dr.line(pts, fill=(255, 255, 255), width=4, joint="curve")
                dr.line(pts, fill=self.warna["rel_konteks"], width=2, joint="curve")
        for lab in self.spec.get("label_laut", []):
            x, y = proy(lab["lon"], lab["lat"])
            if self.alas == "satelit":
                # halo krem di belakang huruf agar label tetap terbaca
                # di atas citra yang ramai (standar kontras teks layar)
                dr.multiline_text((x, y), lab["teks"], font=self.f_laut,
                                  fill=self.warna["teks_laut"], spacing=2,
                                  stroke_width=4,
                                  stroke_fill=self.warna["label_latar"])
            else:
                dr.multiline_text((x, y), lab["teks"], font=self.f_laut,
                                  fill=self.warna["teks_laut"], spacing=2)
        if faktor_redup < 1.0:
            latar = Image.new("RGB", (W, PIC_H), self.warna["redup_latar"])
            img = Image.blend(latar, img, faktor_redup)
        return img

    def _kotak_teks(self, dr, xy, teks, fon, isian, teks_warna, alpha=235, hindari=None):
        """Label callout: kotak membulat di belakang teks, dijepit ke area
        aman. `hindari` = persegi (x0,y0,x1,y1) yang tidak boleh ditimpa
        (spanduk judul): label digeser ke bawahnya bila bertabrakan."""
        x0t, y0t, x1t, y1t = dr.textbbox((0, 0), teks, font=fon)
        tw, th = x1t - x0t, y1t - y0t
        pad_x, pad_y = 14, 8
        x, y = xy
        x = clamp(x, AMAN_X, W - AMAN_X - tw - 2 * pad_x)
        y = clamp(y, AMAN_Y, PIC_H - AMAN_Y - th - 2 * pad_y)
        if hindari:
            hx0, hy0, hx1, hy1 = hindari
            if (x < hx1 and x + tw + 2 * pad_x > hx0
                    and y < hy1 and y + th + 2 * pad_y > hy0):
                y = clamp(hy1 + 6, AMAN_Y, PIC_H - AMAN_Y - th - 2 * pad_y)
        layer = Image.new("RGBA", (W, PIC_H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        dl.rounded_rectangle([x, y, x + tw + 2 * pad_x, y + th + 2 * pad_y],
                             radius=8, fill=isian + (alpha,))
        dl.text((x + pad_x - x0t, y + pad_y - y0t), teks, font=fon, fill=teks_warna + (255,))
        return layer

    def _gambar_pin(self, layer, x, y_tip, gaya, alpha):
        dr = ImageDraw.Draw(layer)
        aksen = self.warna["aksen"] + (alpha,)
        putih = (255, 255, 255, alpha)
        tinta = self.warna["tinta"] + (alpha,)
        if gaya == "bintang":
            R, r = 27, 11.5
            pts = []
            for i in range(10):
                ang = -math.pi / 2 + i * math.pi / 5
                rad = R if i % 2 == 0 else r
                pts.append((x + rad * math.cos(ang), y_tip + rad * math.sin(ang)))
            dr.polygon([(px, py + 3) for px, py in pts], fill=putih)
            dr.polygon(pts, fill=aksen)
        elif gaya == "titik":
            r = 8
            dr.ellipse([x - r - 2, y_tip - r - 2, x + r + 2, y_tip + r + 2], fill=putih)
            dr.ellipse([x - r, y_tip - r, x + r, y_tip + r], fill=tinta)
        else:  # pin tetesan
            r = 17
            cy = y_tip - 34
            dr.polygon([(x - r * 0.72, cy + r * 0.55), (x + r * 0.72, cy + r * 0.55), (x, y_tip)],
                       fill=putih)
            dr.ellipse([x - r - 2.5, cy - r - 2.5, x + r + 2.5, cy + r + 2.5], fill=putih)
            dr.polygon([(x - r * 0.66, cy + r * 0.5), (x + r * 0.66, cy + r * 0.5), (x, y_tip - 2)],
                       fill=aksen)
            dr.ellipse([x - r, cy - r, x + r, cy + r], fill=aksen)
            dr.ellipse([x - 6, cy - 6, x + 6, cy + 6], fill=putih)

    def frame(self, t):
        spec = self.spec
        stutter = spec.get("stutter12", False)
        tg = math.floor(t * 12) / 12 if stutter else t  # waktu lapisan grafis
        cam = self.gw.kamera(t)
        redup = self.gw.faktor_redup(t, spec.get("redup_konteks", 0.35))
        img = self.gambar_dasar(cam, redup)
        proy = self.proyeksi(cam)
        lapis = Image.new("RGBA", (W, PIC_H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(lapis)
        # --- persegi judul dihitung lebih dulu: label callout wajib
        # menghindarinya (label tertutup spanduk = teks tak terbaca) ---
        judul = spec.get("judul")
        rect_judul, fon_judul = None, None
        if judul:
            ukuran = 33
            while ukuran > 18:
                fon_judul = font("DejaVuSans-Bold.ttf", ukuran)
                if dr.textlength(judul, font=fon_judul) + 28 <= W - 2 * AMAN_X:
                    break
                ukuran -= 2
            tw_j = dr.textlength(judul, font=fon_judul)
            rect_judul = (AMAN_X, AMAN_Y, AMAN_X + tw_j + 28, AMAN_Y + ukuran + 20)
        # --- rute menggambar diri (geometri asli) ---
        if self.path:
            frac = self.gw.terungkap(tg)
            if frac > 0:
                kepala_pt = titik_pada(self.path, self.cum, frac)
                # titik-titik jalur sampai kepala
                target = frac * self.cum[-1]
                pts = []
                for i, c in enumerate(self.cum):
                    if c <= target:
                        pts.append(self.path[i])
                    else:
                        break
                pts.append(kepala_pt)
                layar = [proy(*p) for p in pts]
                if len(layar) >= 2:
                    if self.alas == "satelit":
                        # standar kontras satelit: halasi gelap + inti
                        # merah-oranye terang agar rute terbaca seketika
                        dr.line(layar, fill=(23, 34, 43, 255), width=11, joint="curve")
                        dr.line(layar, fill=(255, 74, 31, 255), width=6, joint="curve")
                    else:
                        dr.line(layar, fill=(255, 255, 255, 255), width=9, joint="curve")
                        dr.line(layar, fill=self.warna["aksen"] + (255,), width=5, joint="curve")
                hx_, hy_ = proy(*kepala_pt)
                if self.alas == "satelit":
                    dr.ellipse([hx_ - 8, hy_ - 8, hx_ + 8, hy_ + 8], fill=(255, 74, 31, 255),
                               outline=(23, 34, 43, 255), width=3)
                else:
                    dr.ellipse([hx_ - 7, hy_ - 7, hx_ + 7, hy_ + 7], fill=self.warna["aksen"] + (255,),
                               outline=(255, 255, 255, 255), width=2)
        # --- pin + label callout ---
        for entri in self.gw.pin:
            pin, pt = entri["pin"], entri["titik"]
            gaya = pin.get("gaya", "pin")
            if tg < entri["waktu"]:
                continue
            x, y = proy(*pt)
            # titik di luar layar: pin & labelnya tidak digambar sama
            # sekali (label yang dijepit ke area aman tanpa titiknya
            # akan mengambang dan menyesatkan)
            if not (-60 <= x <= W + 60 and -60 <= y <= PIC_H + 60):
                continue
            if gaya == "titik":
                q = clamp((tg - entri["waktu"]) / 0.25)
                alpha = int(255 * q)
                if alpha:
                    self._gambar_pin(lapis, x, y, gaya, alpha)
                label_mulai = entri["waktu"] + 0.15
            else:
                q = clamp((tg - entri["waktu"]) / 0.55)
                y_tip = y - (1 - ease_out_cubic(q)) * 52
                alpha = int(255 * min(1, q * 1.8))
                if alpha:
                    self._gambar_pin(lapis, x, y_tip, gaya, alpha)
                label_mulai = entri["waktu"] + 0.5
            teks_label = pin.get("label")
            if teks_label and tg >= label_mulai:
                la = clamp((tg - label_mulai) / 0.3)
                fon = self.f_label if gaya != "titik" else self.f_label_kecil
                pos = pin.get("label_pos", "kanan")
                dx = {"kanan": 22, "kiri": -22, "atas": 0, "bawah": 0}[pos]
                dy = {"kanan": -16, "kiri": -16, "atas": -58, "bawah": 18}[pos]
                if pos == "kiri":
                    tw = dr.textlength(teks_label, font=fon)
                    dx = -22 - tw - 28
                kotak = self._kotak_teks(dr, (x + dx, y + dy), teks_label, fon,
                                         self.warna["label_latar"],
                                         self.warna["label_teks"],
                                         alpha=int(235 * la),
                                         hindari=rect_judul)
                lapis.alpha_composite(kotak)
        img.paste(Image.alpha_composite(img.convert("RGBA"), lapis).convert("RGB"), (0, 0))
        dr2 = ImageDraw.Draw(img, "RGBA")
        # --- judul (perseginya sudah dihitung di atas) ---
        if judul and rect_judul:
            dr2.rounded_rectangle(list(rect_judul),
                                  radius=8, fill=self.warna["label_latar"] + (242,),
                                  outline=self.warna["tepi_darat"] + (255,), width=1)
            dr2.text((AMAN_X + 14, AMAN_Y + 8), judul, font=fon_judul,
                     fill=self.warna["tinta"])
        # --- baris sumber wajib (di dalam area aman) ---
        sumber = self.teks_sumber
        if self.alas == "satelit":
            # pelat krem tembus pandang di belakang baris sumber agar
            # atribusi tetap terbaca di atas citra apa pun di bawahnya
            bb_s = dr2.textbbox((0, 0), sumber, font=self.f_sumber)
            dr2.rounded_rectangle(
                [AMAN_X - 8, PIC_H - AMAN_Y - 30,
                 AMAN_X + (bb_s[2] - bb_s[0]) + 8, PIC_H - AMAN_Y + 4],
                radius=6, fill=self.warna["label_latar"] + (205,))
        dr2.text((AMAN_X, PIC_H - AMAN_Y - 24), sumber, font=self.f_sumber,
                 fill=self.warna["sumber_teks"])
        # --- susun ke kanvas penuh: pita bawah polos tinta ---
        kanvas = Image.new("RGB", (W, H), self.warna["pita"])
        kanvas.paste(img, (0, 0))
        return kanvas

    def render(self, keluar, dir_frame=None):
        total_frame = int(round(self.gw.total * FPS))
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
               "-preset", "medium", "-movflags", "+faststart", keluar]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        if dir_frame:
            os.makedirs(dir_frame, exist_ok=True)
        for i in range(total_frame):
            t = i / FPS
            fr = self.frame(t)
            proc.stdin.write(fr.tobytes())
            if dir_frame and i % FPS == 0:
                fr.save(os.path.join(dir_frame, f"detik-{i // FPS:03d}.png"))
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise SystemExit(f"peta_gerak: ffmpeg gagal (rc={rc})")
        return total_frame


# ---------------------------------------------------------------- CLI
def main():
    ap = argparse.ArgumentParser(description="Renderer PETA-GERAK deterministik")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_cek = sub.add_parser("cek", help="validasi spec + laporkan resolusi data")
    p_cek.add_argument("spec")
    p_ren = sub.add_parser("render", help="render spec menjadi MP4")
    p_ren.add_argument("spec")
    p_ren.add_argument("-o", "--keluar", required=True)
    p_ren.add_argument("--dir-frame", default=None,
                       help="simpan juga 1 PNG per detik ke folder ini")
    args = ap.parse_args()
    spec = muat_spec(args.spec)
    galat, peringatan = validasi(spec)
    for g in galat:
        print("GALAT:", g)
    for p in peringatan:
        print("PERINGATAN:", p)
    if galat:
        sys.exit(1)
    r = Perender(spec)
    if r.info_rute:
        ir = r.info_rute
        print(f"rute: {ir['panjang_km']:.1f} km dari geometri rel OSM "
              f"(snap dari {ir['snap_dari_m']:.0f} m, ke {ir['snap_ke_m']:.0f} m)")
    if r.info_satelit:
        print(f"alas: satelit ({len(r.info_satelit)} lapisan citra)")
        for li in r.info_satelit:
            print(f"  lapisan bbox {li['bbox']} · {li['px'][0]}x{li['px'][1]} px · "
                  f"±{li['m_per_px']} m/px")
    print(f"durasi total: {r.gw.total:.2f} dtk ({int(round(r.gw.total * FPS))} frame @ {FPS}fps)")
    print(f"pin terpemicu: {len(r.gw.pin)}; interval sorot: {len(r.gw.interval_sorot)}")
    if args.cmd == "render":
        n = r.render(args.keluar, args.dir_frame)
        print(f"SELESAI: {args.keluar} ({n} frame)")


if __name__ == "__main__":
    main()
