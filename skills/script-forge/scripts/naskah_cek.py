#!/usr/bin/env python3
"""naskah_cek.py — lint, ukur, dan uji kontras untuk naskah script-forge v2.

Subperintah:
  lint     <naskah.md> [--bahasa id|en]            tandai kata untuk keputusan manusia (batas kata, bukan auto-gagal)
  ukur     <naskah.md> [--bahasa id|en] [--tempo N] [--mode DOKUMENTER|DRAMATIS]
  kontras  <A.md> <B.md> [--bahasa id|en]          uji kontras mode (SKILL §7.3, references/mode-tutur.md §4)
  --tampilkan-daftar  (global) cetak daftar kata lint
Kategori `bocor-internal` (perbaikan C1/A2, 2026-12-03): lint juga memindai teks yang tampil ke penonton
(`## Label dan deskripsi` + teks kartu/label/judul di kolom Niat visual) terhadap ID internal dan istilah kerja.
Pengecualian sah (nama diri yang kebetulan cocok pola): tulis `bocor-ok` di baris yang sama beserta alasannya.

Hanya stdlib. Membaca tabel baris (kolom `ID | Bab | Narasi / Dialog | Catatan sutradara | ...`)
dan bagian `## Naskah bersih untuk TTS` (baris `S01 | teks`). Header dan tabel lain tidak dilint.
Jalankan dengan `python3 -I scripts/naskah_cek.py ...`.
"""
import argparse
import re
import sys

WORD = re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*", re.UNICODE)
ID_RE = re.compile(r"^[SD]\d+$")
LOOK = re.compile(r"\(\?[<!=][^)]*\)")

LINT = {
    "id": {
        "sambung baku/AI": [r"merupakan", r"dengan demikian", r"hal ini menunjukkan", r"selain itu",
                            r"tak hanya itu", r"sejatinya", r"perlu diketahui bahwa"],
        "penilaian sebagai kesimpulan": [r"mahal", r"berharga", r"menyakitkan", r"luar biasa",
                                         r"menginspirasi", r"tak ternilai", r"mengharukan", r"(?<!rumah )sakit(?! hati)"],
        "totalitas/negasi (cocokkan lembar fakta)": [r"selalu", r"tidak pernah", r"semua", r"satu-satunya",
                                                    r"pertama kali", r"seluruh"],
    },
    "en": {
        "sambung baku/AI": [r"moreover", r"furthermore", r"it is worth noting", r"in conclusion", r"delve",
                            r"tapestry", r"testament to"],
        "penilaian sebagai kesimpulan": [r"heartbreaking", r"incredible", r"unbelievable", r"inspiring",
                                         r"priceless", r"tragic"],
        "totalitas/negasi (cocokkan lembar fakta)": [r"always", r"never", r"everyone", r"nobody",
                                                    r"the only", r"first ever"],
    },
}

ATRIB = {
    "id": r"(?<!\w)(menurut|tercatat|dicatat|mencatat|catatan|kata (?:penyelidik|ibunya|ayahnya|sumber|dia|ia)|disebut|"
          r"menyebut|menyimpulkan|dituturkan|penuturan|menulis|mengaku|riwayat|laporan|sumber|diyakini|dugaan|"
          r"menduga|konon|versi)(?!\w)",
    "en": r"(?<!\w)(according to|says|said|wrote|writes|recalled|recalls|reported|records show|accounts?|"
          r"by her own|by his own|investigators|concluded|believed|claims?|claimed|sources?|testimony|memoir)(?!\w)",
}
PAST_ID = r"(?<!\w)(sudah|telah|pernah|waktu itu|kala itu|dulu|saat itu)(?!\w)"
PAST_EN = r"(?<!\w)(was|were|had|did|went|came|fell|saw|heard|felt)(?!\w)"
IMAJIN = {"id": r"(?<!\w)bayangkan(?!\w)", "en": r"(?<!\w)imagine(?!\w)"}


SENSORIK = {
    "id": r"cahaya|putih|gelap|hening|sunyi|bunyi|suara|angin|menderu|menetes|hujan|bersahutan|berputar|memburam|dingin|basah|lumpur|"
          r"menjerit|menangis|berhamburan|berguncang|berkedip|kilat|menjulang|gemetar|napas|langkah|kabut",
    "en": r"light|white|dark|silence|silent|sound|voice|wind|roars?|drips?|rain|hum|spins?|blurs?|cold|wet|mud|scream|cry|"
          r"tumble|shake|flickers?|towers?|tremb|breath|footsteps|fog",
}
TANGGAL = r"\b(1[89]\d\d|20\d\d)\b|\b\d{1,2} (?:Januari|Februari|Maret|April|Mei|Juni|Juli|Agustus|September|Oktober|November|Desember)\b|" \
          r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}\b|\b\d{1,2} (?:January|December)\b|" \
          r"\b(?:January|December) (?:third|twenty-fourth)\b"


# bocor-internal (perbaikan C1/A2, 2026-12-03): ID internal & istilah kerja tidak boleh tampil ke penonton.
BOCOR_KODE = re.compile(r"\b(?:S|D|F|KF|SH|C)-?\d{1,3}\b|\bK[1-9]\b|\[T\]|\bTODO\b")
BOCOR_KATA = re.compile(r"\b(?:konflik terbuka|tabel konflik|perlakuan konflik|celah terbuka|celah riset|lembar fakta|rakitan|rekon)\b", re.I)  # frasa kerja, bukan kata umum "konflik"/"celah" (koreksi review Opus C1)
VISUAL_PENANDA = re.compile(r"(?:kartu|label|teks layar|judul|keterangan|caption|lower-third)\b[^:\"“]*[:\"“]?(.*)$", re.I)


def bocor_internal(path):
    """Pindai bagian yang tampil ke penonton; kembalikan list (no_baris, sumber, pola, cuplikan)."""
    lines = read(path)
    hits, in_label, cols = [], False, None
    for no, ln in enumerate(lines, 1):
        s = ln.strip()
        if s.startswith("## "):
            in_label = s.lower().startswith("## label dan deskripsi")
            cols = None
            continue
        targets = []
        if in_label:
            targets.append(("label/deskripsi", s))
        elif s.startswith("|"):
            cells = split_row(s)
            if cells and cells[0] == "ID" and "Niat visual" in cells:
                cols = cells.index("Niat visual")
            elif cols is not None and cells and ID_RE.match(cells[0]) and cols < len(cells):
                cell = cells[cols]
                parts = re.findall(r"[\"“]([^\"”]+)[\"”]", cell)
                m = VISUAL_PENANDA.search(cell)
                if m:
                    parts.append(m.group(1))
                targets += [("niat visual", t) for t in parts]
        if "bocor-ok" in s:
            continue
        for src, t in targets:
            for rx in (BOCOR_KODE, BOCOR_KATA):
                for m in rx.finditer(t):
                    if not any(h[0] == no and h[2] == m.group(0) for h in hits):
                        hits.append((no, src, m.group(0), t.strip()[:80]))
    return hits


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read().splitlines()


def split_row(line):
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return cells


def parse(path):
    """Kembalikan (rows, clean). rows: list dict(id, bab, teks, cat, tags). clean: dict id->teks."""
    lines = read(path)
    rows, clean = [], {}
    cols = None
    in_clean = False
    for ln in lines:
        s = ln.strip()
        if s.startswith("## "):
            in_clean = s.lower().startswith("## naskah bersih untuk tts")
            cols = None
            continue
        if in_clean:
            m = re.match(r"^([SD]\d+)\s*\|\s*(.+)$", s)
            if m:
                clean[m.group(1)] = m.group(2).strip()
            continue
        if s.startswith("|"):
            cells = split_row(s)
            if cells and cells[0] == "ID" and "Narasi / Dialog" in cells:
                cols = {name: i for i, name in enumerate(cells)}
                continue
            if cols and cells and ID_RE.match(cells[0]):
                def g(name):
                    i = cols.get(name)
                    return cells[i] if i is not None and i < len(cells) else ""
                teks = g("Narasi / Dialog").strip().replace("\\|", "|")
                if len(teks) > 1 and teks[0] in '"“' and teks[-1] in '"”':
                    teks = teks[1:-1]
                cat = g("Catatan sutradara")
                rows.append({"id": cells[0], "bab": g("Bab"), "teks": teks, "cat": cat, "tags": tags_of(cat)})
    return rows, clean


def tags_of(cat):
    m = re.match(r"^\s*\[([^\]]*)\]", cat)
    out = {}
    if m:
        for part in m.group(1).split(";"):
            if "=" in part:
                k, v = part.split("=", 1)
                out[k.strip().lower()] = v.strip().upper() if k.strip().lower() != "jeda" else v.strip()
    return out


def words(t):
    return WORD.findall(t)


def sentences(t):
    parts = re.split(r"(?<=[.!?…])\s+", t.strip())
    return [p for p in parts if words(p)]


def texts(rows, clean):
    """Teks dasar pengukuran: naskah bersih bila ada dan lengkap, jika tidak kolom narasi."""
    if clean and all(r["id"] in clean for r in rows):
        return [(r, clean[r["id"]]) for r in rows]
    return [(r, r["teks"]) for r in rows]


def metrics(path, bahasa, tempo):
    rows, clean = parse(path)
    pairs = texts(rows, clean)
    n = len(pairs)
    allw = sum(len(words(t)) for _, t in pairs)
    sents = [s for _, t in pairs for s in sentences(t)]
    sl = [len(words(s)) for s in sents]
    frag = sum(1 for x in sl if x <= 4)
    tag = lambda r, k: r["tags"].get(k, "")
    narr = [(r, t) for r, t in pairs]
    n_pres = sum(1 for r, _ in narr if tag(r, "kala") == "PRESEN")
    n_adeg = sum(1 for r, _ in narr if tag(r, "jenis") == "ADEGAN")
    n_cliff = sum(1 for r, _ in narr if tag(r, "kait") == "CLIFF")
    n_jel = sum(1 for r, _ in narr if tag(r, "jelaskan") == "YA")
    n_dlg = sum(1 for r, _ in narr if r["id"].startswith("D"))
    n_rekon12 = sum(1 for r, _ in narr if tag(r, "rekon") in ("LINGKUNGAN", "TINDAKAN"))
    n_rekon3 = sum(1 for r, _ in narr if tag(r, "rekon") == "BATIN-SENDIRI")
    attr = sum(len(re.findall(ATRIB[bahasa], t, re.I)) for _, t in narr)
    babs = []
    for r, _ in narr:
        if r["bab"] not in babs:
            babs.append(r["bab"])
    first3 = narr[:3]
    cold = (len(first3) == 3 and all(tag(r, "jenis") == "ADEGAN" and tag(r, "kala") == "PRESEN" for r, _ in first3)
            and any(tag(r, "putar") == "YA" for r, _ in narr[3:]))
    # jarak_loop_maks (perbaikan C2/A1-A3, 2026-12-03): jarak terpanjang antar baris ber-kait (CLIFF/PERTANYAAN)
    gap_max, cur = 0, 0
    for r, t in narr:
        cur += len(words(t))
        if tag(r, "kait") in ("CLIFF", "PERTANYAAN"):
            gap_max, cur = max(gap_max, cur), 0
    gap_max = max(gap_max, cur)
    jeda = 0.0
    for r, _ in narr:
        try:
            jeda += float(r["tags"].get("jeda", "0").replace(",", "."))
        except ValueError:
            pass
    sens = sum(len(re.findall(r"(?<!\w)(?:" + SENSORIK[bahasa] + r")", t, re.I)) for _, t in narr)
    tgl = sum(len(re.findall(TANGGAL, t, re.I)) for _, t in narr)
    long_lines = [(r["id"], len(words(t))) for r, t in pairs if len(words(t)) > 25]
    dur_bicara = allw / tempo if tempo else 0
    pct = lambda a: 100.0 * a / n if n else 0.0
    return {
        "baris": n, "kata": allw, "kalimat": len(sents),
        "kata/kalimat": (sum(sl) / len(sl)) if sl else 0.0,
        "fragmen<=4 (%)": 100.0 * frag / len(sl) if sl else 0.0,
        "baris>25 kata": long_lines,
        "durasi bicara (dtk)": dur_bicara, "jeda tertulis (dtk)": jeda, "napas antar bab (dtk)": 1.5 * max(len(babs) - 1, 0), "durasi total (mnt)": (dur_bicara + jeda + 1.5 * max(len(babs) - 1, 0)) / 60,
        "K1 kala-kini (%)": pct(n_pres), "K2 adegan (%)": pct(n_adeg), "K3 cold open": cold,
        "K4 atribusi/100 kata": 100.0 * attr / allw if allw else 0.0,
        "jarak_loop_maks (kata)": gap_max, "jarak_loop_maks (dtk)": gap_max / tempo if tempo else 0.0,
        "K5 cliffhanger": n_cliff, "K6 penjelas (%)": pct(n_jel), "K7 baris dialog D": n_dlg,
        "info: sensorik/100 kata (leksikon [T], bebas-tag)": 100.0 * sens / allw if allw else 0.0,
        "info: tahun/tanggal/100 kata (bebas-tag)": 100.0 * tgl / allw if allw else 0.0,
        "rekon lapis 1-2 tak bersumber (%)": pct(n_rekon12), "rekon lapis 3 batin-sendiri (%)": pct(n_rekon3), "bab": len(babs),
        "_pairs": pairs, "_rows": rows, "_clean": clean,
    }


def lint(path, bahasa):
    rows, clean = parse(path)
    pairs = texts(rows, clean)
    found = 0
    for r, t in pairs:
        for kat, pats in LINT[bahasa].items():
            for p in pats:
                if re.search(r"(?<!\w)" + p + r"(?!\w)", t, re.I):
                    shown = LOOK.sub("", p)
                    print(f"{r['id']}\t[{kat}]\t{shown}\t{t[:80]}")
                    found += 1
        if re.search(r"\([^)]*\)", t) or re.search(r"\[[^\]]*\]", t) or re.search(r"\*[^*]+\*", t):
            print(f"{r['id']}\t[arahan panggung di teks baris]\t-\t{t[:80]}")
            found += 1
        for q in re.findall(r"[\"“]([^\"”]+)[\"”]", t):
            if len(words(q)) >= 15:
                print(f"{r['id']}\t[kutipan >=15 kata]\t-\t{q[:80]}")
                found += 1
        if len(sentences(t)) > 2:
            print(f"{r['id']}\t[baris >2 kalimat]\t{len(sentences(t))}\t{t[:80]}")
            found += 1
        if len(words(t)) > 25:
            print(f"{r['id']}\t[baris >25 kata]\t{len(words(t))}\t{t[:80]}")
            found += 1
    n_im = sum(len(re.findall(IMAJIN[bahasa], t, re.I)) for _, t in pairs)
    if n_im > 1:
        print(f"-\t[bayangkan/imagine lebih dari 1x]\t{n_im}\t-")
        found += 1
    if clean:
        for r in rows:
            if r["id"] in clean and clean[r["id"]] != r["teks"]:
                print(f"{r['id']}\t[naskah bersih tidak identik dengan kolom narasi]\t-\t-")
                found += 1
    else:
        print("-\t[bagian '## Naskah bersih untuk TTS' tidak ditemukan]\t-\t-")
        found += 1
    for no, src, pola, cup in bocor_internal(path):
        print(f"baris {no}\t[bocor-internal: {src}]\t{pola}\t{cup}")
        found += 1
    print(f"# temuan: {found} (ditandai untuk keputusan manusia, bukan auto-gagal; bocor-internal = pelanggaran SKILL §11 butir 14)")


def pita(m, mode):
    if mode == "DOKUMENTER":
        return {"K1 kala-kini (%)": m["K1 kala-kini (%)"] <= 10, "K2 adegan (%)": m["K2 adegan (%)"] <= 25,
                "K3 cold open": not m["K3 cold open"], "K4 atribusi/100 kata": m["K4 atribusi/100 kata"] >= 4.0,
                "K5 cliffhanger": m["K5 cliffhanger"] <= 1, "K6 penjelas (%)": m["K6 penjelas (%)"] >= 12,
                "K7 baris dialog D": m["K7 baris dialog D"] == 0}
    return {"K1 kala-kini (%)": m["K1 kala-kini (%)"] >= 45, "K2 adegan (%)": m["K2 adegan (%)"] >= 55,
            "K3 cold open": m["K3 cold open"], "K4 atribusi/100 kata": m["K4 atribusi/100 kata"] <= 2.5,
            "K5 cliffhanger": m["K5 cliffhanger"] >= 3 and m["K5 cliffhanger"] >= m["bab"] - 1,
            "K6 penjelas (%)": m["K6 penjelas (%)"] <= 4, "K7 baris dialog D": m["K7 baris dialog D"] >= 2,
            "rekon lapis 1-2 (<=15%)": m["rekon lapis 1-2 tak bersumber (%)"] <= 15}


def ngrams(m, n=5):
    s = set()
    for r, t in m["_pairs"]:
        if r["id"].startswith("D") or r["tags"].get("jenis") == "KUTIPAN":
            continue
        w = [x.lower() for x in words(t)]
        for i in range(len(w) - n + 1):
            s.add(tuple(w[i:i + n]))
    return s


def fmt(v):
    if isinstance(v, bool):
        return "ya" if v else "tidak"
    if isinstance(v, float):
        return f"{v:.2f}"
    return str(v)


def cmd_ukur(a):
    m = metrics(a.berkas[0], a.bahasa, a.tempo)
    for k, v in m.items():
        if not k.startswith("_"):
            print(f"{k}: {fmt(v)}")
    if a.mode:
        print(f"-- pita {a.mode} --")
        for k, ok in pita(m, a.mode).items():
            print(f"{k}: {'dalam pita' if ok else 'DI LUAR PITA'}")


def cmd_kontras(a):
    A = metrics(a.berkas[0], a.bahasa, a.tempo)
    B = metrics(a.berkas[1], a.bahasa, a.tempo)
    pa, pb = pita(A, "DOKUMENTER"), pita(B, "DRAMATIS")
    ga, gb = ngrams(A), ngrams(B)
    ov = max(len(ga & gb) / len(ga) if ga else 0, len(ga & gb) / len(gb) if gb else 0) * 100
    thr = {"K1 kala-kini (%)": 35, "K2 adegan (%)": 30, "K4 atribusi/100 kata": 1.5, "K5 cliffhanger": 3,
           "K6 penjelas (%)": 8, "K7 baris dialog D": 2}
    print("| Metrik | A (DOKUMENTER) | B (DRAMATIS) | selisih | ambang | pita A | pita B | lolos |")
    print("|---|---|---|---|---|---|---|---|")
    lolos = 0
    for k in ["K1 kala-kini (%)", "K2 adegan (%)", "K3 cold open", "K4 atribusi/100 kata", "K5 cliffhanger",
              "K6 penjelas (%)", "K7 baris dialog D"]:
        if k == "K3 cold open":
            ok = A[k] != B[k]
            sel, amb = "berbeda" if ok else "sama", "berbeda"
        else:
            d = abs(B[k] - A[k])
            sel, amb = f"{d:.2f}", f">= {thr[k]}"
            ok = d >= thr[k]
        ok = ok and pa[k] and pb[k]
        lolos += ok
        print(f"| {k} | {fmt(A[k])} | {fmt(B[k])} | {sel} | {amb} | {'ya' if pa[k] else 'tidak'} | {'ya' if pb[k] else 'tidak'} | {'YA' if ok else 'tidak'} |")
    for k in ["info: sensorik/100 kata (leksikon [T], bebas-tag)", "info: tahun/tanggal/100 kata (bebas-tag)", "kata/kalimat", "fragmen<=4 (%)"]:
        print(f"| {k} | {fmt(A[k])} | {fmt(B[k])} | {abs(B[k]-A[k]):.2f} | informasi | - | - | - |")
    print(f"| K8 tumpang-tindih 5-gram (maks dua arah, %) | - | - | {ov:.1f} | <= 20 | - | - | {'YA' if ov <= 20 else 'tidak'} |")
    verdict = lolos >= 5 and ov <= 20
    print(f"\nK1-K7 lolos: {lolos}/7 · K8: {ov:.1f}% · KONTRAS: {'LOLOS' if verdict else 'GAGAL'}")
    print(f"Kata A={A['kata']} B={B['kata']} · durasi A={A['durasi total (mnt)']:.1f} mnt B={B['durasi total (mnt)']:.1f} mnt")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("perintah", choices=["lint", "ukur", "kontras"], nargs="?")
    p.add_argument("berkas", nargs="*")
    p.add_argument("--bahasa", choices=["id", "en"], default="id")
    p.add_argument("--tempo", type=float, default=2.3, help="kata/dtk (ID 2.3; EN 2.5 [T])")
    p.add_argument("--mode", choices=["DOKUMENTER", "DRAMATIS"])
    p.add_argument("--tampilkan-daftar", action="store_true")
    a = p.parse_args()
    if a.tampilkan_daftar:
        for b, d in LINT.items():
            print(b, d)
        return 0
    if not a.perintah or not a.berkas:
        p.print_help()
        return 2
    if a.perintah == "lint":
        lint(a.berkas[0], a.bahasa)
    elif a.perintah == "ukur":
        cmd_ukur(a)
    else:
        if len(a.berkas) != 2:
            print("kontras butuh dua berkas")
            return 2
        cmd_kontras(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
