#!/usr/bin/env python3
"""qc_teks_layar.py — pelaksana G-AUTO video-creator untuk tiga cek teks layar (perbaikan tahap 3
Sonnet B3, 2026-12-03; doktrinnya: references/qc-dan-paket-review.md §1, perbaikan C1/A2):

  teks-bocor     kode/frasa kerja internal tampil ke penonton. DUA lapis:
                 (1) grep deterministik atas teks SUMBER yang dilewatkan (--sumber-teks: spec
                     SKEMA/PETA, ASS/SRT, judul bab, draf deskripsi) + teks menghadap-penonton di
                     --project (kunci text/teks/judul/title/label + berkas cards);
                 (2) OCR atas berkas FINAL (mesin RapidOCR video-analyzer, jalur
                     ukur_teks_layar.py) — hit pola pada teks yang benar-benar ter-render.
  tabrakan-zona  dari kotak OCR final, dua bentuk (bertahan >= 2 sampel berurutan = FAIL):
                 (a) kotak teks isi (pusat di atas pita) ber-IoU > 0 dengan kotak di pita subtitle;
                 (b) dua kotak yang sama-sama menghuni pita saling ber-IoU > 0 — pita hanya sah
                     memuat SATU elemen subtitle (baris-barisnya bertumpuk, tidak bertumpang);
                     dua penghuni bertumpang berarti teks isi masuk ke pita dan menabrak subtitle.
                     (Bentuk (b) menutup kebutaan terdokumentasi turunan (b) ukur_teks_layar atas
                     tabrakan sesama penghuni pita; tetap buta bila OCR meleburkan tumpukan jadi
                     satu kotak — batas itu dinyatakan di laporan.)
  margin-aman    kotak OCR MENYENTUH tepi frame (x0<=0,005 / x1>=0,995 / y0<=0,005) pada >= 2 sampel
                 dengan teks sama = bukti teks terpotong/keluar tepi = FAIL (kalibrasi uji tanam
                 2026-12-03: judul terpotong terbaca berakhir di x1=0,997 — ambang harus menangkapnya;
                 judul lebar-penuh by-design berakhir ~0,99 dan hanya kena WARN). Kotak di luar pita
                 aman judul (inset 5% area gambar) tetapi tidak menyentuh tepi = WARN.

Pola kebocoran = daftar kanon qc-dan-paket-review.md §1 (sama dengan POLA_KODE/KATA_KODE
video-analyzer): kata umum "konflik"/"celah" sendirian TIDAK dipola. Pengecualian sah ditulis di
production.json: {"teks_bocor_whitelist": ["<substring>", ...]} -> hit yang memuat substring itu
turun jadi WARN, bukan PASS diam-diam.

Kejujuran ukur (mengikuti putusan review OCR): hit OCR adalah KANDIDAT — vonis FAIL gerbang ini
berarti "berhenti dan konfirmasi mata pada frame yang tercatat", bukan bukti final; 0 hit BUKAN
bukti bersih (salah baca 0<->O / 1<->I dapat menyembunyikan kode). Bila mesin OCR tidak tersedia,
skrip keluar 2 dengan status TIDAK TERUKUR — tidak ada PASS yang dikarang. Bila jalan OCR parsial
(meta.lengkap = false), status keseluruhan SEBAGIAN dan kode keluar 1.

Pakai: python3 qc_teks_layar.py --video final.mp4 [--kerja DIR] [--fps 1] [--dari-json teks-layar.json]
       [--sumber-teks berkas ...] [--project project.json] [--production production.json] [--out laporan.json]
Kode keluar: 0 = 0 FAIL · 1 = ada FAIL / SEBAGIAN · 2 = tidak terukur (mesin/berkas hilang).
Hanya pustaka standar; OCR didelegasikan ke ~/venv-analyzer (RapidOCR) lewat ukur_teks_layar.py.
"""
import argparse, json, os, re, subprocess, sys

POLA_KODE = [r"\b(?:S|D|F|KF|SH|C)-?\d{1,3}\b", r"\bK[1-9]\b", r"\[T\]", r"\bTODO\b"]
KATA_KODE = [r"\bkonflik terbuka\b", r"\btabel konflik\b", r"\bperlakuan konflik\b", r"\bcelah terbuka\b",
             r"\bcelah riset\b", r"\blembar fakta\b", r"\brakitan\b", r"\brekon\b",
             r"\bperlakuan konflik pada lembar fakta\b", r"\bpemakaian lintas-shot\b"]
RE_KODE = [re.compile(p) for p in POLA_KODE]
RE_KATA = [re.compile(p, re.I) for p in KATA_KODE]

def pola_hit(teks):
    return [p.pattern for p in RE_KODE if p.search(teks)] + [p.pattern for p in RE_KATA if p.search(teks)]

def chk(cid, status, detail, **ev):
    return {"id": cid, "status": status, "detail": detail, **({"bukti": ev} if ev else {})}

def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / u if u > 0 else 0.0

def teks_penonton_dari_project(path):
    """Kumpulkan string menghadap-penonton dari project.json (bukan metadata internal seperti _shot)."""
    cfg = json.load(open(path, encoding="utf-8"))
    out = []
    def kumpul(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("text", "teks", "judul", "title", "label") and isinstance(v, str): out.append(v)
                else: kumpul(v)
        elif isinstance(x, list):
            for v in x: kumpul(v)
    kumpul(cfg)
    c = cfg.get("cards")
    if isinstance(c, str) and os.path.exists(c):
        out.append(open(c, encoding="utf-8").read())
    elif isinstance(c, (list, dict)):
        kumpul(c if isinstance(c, list) else [c])
    return out

def grep_sumber(sumber):
    """-> daftar hit (berkas, teks, pola)."""
    hits = []
    for nama, teks in sumber:
        for baris in str(teks).splitlines():
            p = pola_hit(baris)
            if p: hits.append({"dari": nama, "teks": baris.strip()[:120], "pola": p})
    return hits

def jalankan_ocr(video, kerja, fps):
    """Delegasikan OCR ke ukur_teks_layar.py video-analyzer (RapidOCR di ~/venv-analyzer).
    -> (items, meta) atau (None, pesan_gagal)."""
    di_sini = os.path.dirname(os.path.abspath(__file__))
    ukur = os.path.normpath(os.path.join(di_sini, "..", "..", "video-analyzer", "scripts", "ukur_teks_layar.py"))
    if not os.path.exists(ukur): return None, f"ukur_teks_layar.py tidak ditemukan di {ukur}"
    py = os.environ.get("QC_OCR_PYTHON") or os.path.expanduser("~/venv-analyzer/bin/python")
    if not os.path.exists(py): py = sys.executable
    os.makedirs(kerja, exist_ok=True)
    r = subprocess.run([py, "-I", ukur, video, "--out", kerja, "--fps", str(fps)],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    hasil = os.path.join(kerja, "teks-layar.json")
    if not os.path.exists(hasil):
        return None, f"OCR gagal (rc={r.returncode}): {(r.stderr or r.stdout)[-400:]}"
    data = json.load(open(hasil, encoding="utf-8"))
    if isinstance(data, dict): return data.get("items", []), data.get("meta") or {}
    return data, {}

def turunan_layar(items, fps, pita=0.125, ph=0.875):
    """items OCR -> (hit_bocor, rentang_tabrak, fail_margin, warn_margin)."""
    langkah = 1.0 / fps if fps else 0.5
    batas_pita = 1.0 - pita
    def is_sub(it): return (it["box"][1] + it["box"][3]) / 2 >= batas_pita
    bocor = []
    for it in items:
        p = pola_hit(it["teks"])
        if p: bocor.append({"t": it["t"], "teks": it["teks"], "conf": it.get("conf"), "pola": p})
    def tumpang_vertikal(a, b):
        """Fraksi tumpang-tindih vertikal terhadap tinggi kotak yang lebih kecil. Dua BARIS dari satu
        blok teks (mis. subtitle dua baris) hanya bersinggungan di tepinya — kotak OCR berbantalan
        mengangkang ~3–8% (terukur pada final-rapi Peraliya, 6 rentang); dua elemen BERBEDA yang
        bertabrakan menembus jauh lebih dalam (kasus tanam terukur 24%). Ambang 15% memisahkan
        keduanya; di bawahnya pasangan dianggap baris-baris satu elemen, bukan tabrakan."""
        ov = min(a[3], b[3]) - max(a[1], b[1])
        if ov <= 0: return 0.0
        return ov / max(1e-9, min(a[3] - a[1], b[3] - b[1]))
    per_t = {}
    for it in items: per_t.setdefault(it["t"], []).append(it)
    tabrak_t = []
    for t, lst in sorted(per_t.items()):
        band = [i for i in lst if is_sub(i)]; lain = [i for i in lst if not is_sub(i)]
        bentuk_a = any(iou(b["box"], o["box"]) > 0 and tumpang_vertikal(b["box"], o["box"]) > 0.15 for b in band for o in lain)
        bentuk_b = any(iou(band[m]["box"], band[n]["box"]) > 0 and tumpang_vertikal(band[m]["box"], band[n]["box"]) > 0.15
                       for m in range(len(band)) for n in range(m + 1, len(band)))
        if bentuk_a or bentuk_b: tabrak_t.append(t)
    rentang, cur = [], None
    for t in tabrak_t:
        if cur and t - cur[1] <= langkah * 1.5: cur[1] = t; cur[2] += 1
        else:
            if cur: rentang.append(cur)
            cur = [t, t, 1]
    if cur: rentang.append(cur)
    rentang = [r for r in rentang if r[2] >= 2]
    # margin: sentuh tepi (FAIL) vs di luar pita aman 5% area gambar (WARN); kelompokkan per teks.
    # FAIL hanya untuk kotak BERBENTUK BARIS TEKS (tinggi <= 0,10): teks render kita selalu sebaris;
    # kotak tinggi yang menyentuh tepi hampir selalu isi fotografis (papan/aksara di dalam foto arsip,
    # terpotong oleh komposisi foto itu sendiri — terukur pada final-rapi: papan aksara Sinhala
    # tinggi 0,254) dan turun menjadi WARN untuk konfirmasi mata, bukan vonis margin.
    def sentuh_tepi(b): return b[0] <= 0.005 or b[2] >= 0.995 or b[1] <= 0.005
    def luar_aman(b): return b[0] < 0.05 or b[2] > 0.95 or b[1] < 0.05 * ph or b[3] > 0.95 * ph
    def bentuk_baris(b): return (b[3] - b[1]) <= 0.10
    fail_m, warn_m = {}, {}
    for it in items:
        b = it["box"]
        if sentuh_tepi(b) and bentuk_baris(b): fail_m.setdefault(it["teks"], []).append(it["t"])
        elif sentuh_tepi(b) or luar_aman(b): warn_m.setdefault(it["teks"], []).append(it["t"])
    fail_m = {k: v for k, v in fail_m.items() if len(set(v)) >= 2}
    warn_m = {k: v for k, v in warn_m.items() if k not in fail_m}
    return bocor, rentang, fail_m, warn_m

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video"); ap.add_argument("--kerja"); ap.add_argument("--fps", type=float, default=1.0)
    ap.add_argument("--dari-json", help="pakai teks-layar.json yang ada; lewati OCR")
    ap.add_argument("--sumber-teks", nargs="*", default=[], help="berkas teks sumber untuk lapis grep teks-bocor")
    ap.add_argument("--project"); ap.add_argument("--production"); ap.add_argument("--out")
    ap.add_argument("--tanpa-pita", action="store_true", help="area gambar = frame penuh (bukan layout pita 7/8)")
    x = ap.parse_args()
    whitelist = []
    if x.production and os.path.exists(x.production):
        whitelist = [str(w) for w in (json.load(open(x.production, encoding="utf-8")).get("teks_bocor_whitelist") or [])]
    def turun(hit_teks):
        return any(w and w in hit_teks for w in whitelist)
    res = []
    # ---- lapis sumber (grep) untuk teks-bocor
    sumber = []
    for f in x.sumber_teks:
        if os.path.exists(f): sumber.append((f, open(f, encoding="utf-8", errors="replace").read()))
    if x.project and os.path.exists(x.project):
        for t in teks_penonton_dari_project(x.project): sumber.append((x.project, t))
    hits_sumber = grep_sumber(sumber)
    # ---- lapis final (OCR)
    items, meta, gagal_ocr = None, {}, None
    if x.dari_json:
        data = json.load(open(x.dari_json, encoding="utf-8"))
        items = data.get("items", []) if isinstance(data, dict) else data
        meta = (data.get("meta") or {}) if isinstance(data, dict) else {}
    elif x.video:
        kerja = x.kerja or (os.path.splitext(os.path.abspath(x.video))[0] + "-qc-teks")
        items, meta = jalankan_ocr(x.video, kerja, x.fps)
        if items is None: gagal_ocr = meta; meta = {}
    if items is None and not x.dari_json and not x.video:
        gagal_ocr = "butuh --video atau --dari-json"
    ph = 1.0 if x.tanpa_pita else 0.875
    if gagal_ocr:
        res.append(chk("teks-bocor", "TIDAK TERUKUR", f"lapis OCR tidak jalan: {gagal_ocr}"))
        res.append(chk("tabrakan-zona", "TIDAK TERUKUR", "tanpa data OCR"))
        res.append(chk("margin-aman", "TIDAK TERUKUR", "tanpa data OCR"))
        _keluar(res, x.out, 2)
    bocor_ocr, rentang, fail_m, warn_m = turunan_layar(items, x.fps, ph=ph)
    semua_bocor = ([{"dari": "final(OCR)", **h} for h in bocor_ocr] + hits_sumber)
    keras = [h for h in semua_bocor if not turun(h["teks"])]; lunak = [h for h in semua_bocor if turun(h["teks"])]
    if keras:
        res.append(chk("teks-bocor", "FAIL", f"{len(keras)} hit kode/frasa internal (konfirmasi mata pada frame tercatat sebelum vonis final)",
                       hit=keras[:40], whitelist_warn=lunak))
    elif semua_bocor:
        res.append(chk("teks-bocor", "WARN", f"{len(lunak)} hit, semua tercakup whitelist tertulis production.json", hit=lunak[:40]))
    else:
        res.append(chk("teks-bocor", "PASS", "0 hit pada teks sumber + OCR final (0 hit bukan bukti bersih mutlak — salah baca OCR 0<->O dapat menyembunyikan kode; lihat catatan skrip)"))
    if rentang:
        res.append(chk("tabrakan-zona", "FAIL", f"{len(rentang)} rentang tabrakan teks di zona subtitle (isi-vs-pita atau dua penghuni pita bertumpang; IoU > 0, >= 2 sampel)",
                       rentang=[[round(a, 2), round(b, 2)] for a, b, _ in rentang]))
    else:
        res.append(chk("tabrakan-zona", "PASS", "0 rentang tabrakan pada sampel OCR (tetap buta bila OCR meleburkan tumpukan jadi satu kotak — cek mata pada titik subtitle+grafis tetap berlaku)"))
    if fail_m:
        res.append(chk("margin-aman", "FAIL", f"{len(fail_m)} teks menyentuh tepi frame (terpotong/keluar tepi) pada >= 2 sampel",
                       teks={k: [round(t, 2) for t in sorted(set(v))[:6]] for k, v in fail_m.items()}, warn_luar_pita_aman=list(warn_m)[:20]))
    elif warn_m:
        res.append(chk("margin-aman", "WARN", f"tidak ada teks menyentuh tepi; {len(warn_m)} teks di luar pita aman 5% area gambar (triase mata: judul lebar-penuh by-design adalah derau dikenal)",
                       teks=list(warn_m)[:20]))
    else:
        res.append(chk("margin-aman", "PASS", "semua kotak teks di dalam pita aman area gambar; tidak ada yang menyentuh tepi"))
    parsial = meta.get("lengkap") is False
    if parsial:
        for r in res:
            if r["status"] == "PASS": r["status"] = "SEBAGIAN"
        res.append(chk("kelengkapan_ocr", "SEBAGIAN", f"jalan OCR PARSIAL s/d {meta.get('selesai_sampai')} — vonis di atas hanya atas data sebagian; jalankan ulang perintah yang sama untuk melanjutkan"))
    _keluar(res, x.out, 1 if (parsial or any(r["status"] == "FAIL" for r in res)) else 0)

def _keluar(res, out, kode):
    for r in res: print(f"{r['status']:<14} {r['id']:<16} {r['detail']}")
    if out: json.dump({"cek": res}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(kode)

if __name__ == "__main__":
    main()
