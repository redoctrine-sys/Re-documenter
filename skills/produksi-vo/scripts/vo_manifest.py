#!/usr/bin/env python3
"""vo_manifest.py v1.0 — penulis vo-manifest.json (skill produksi-vo).

Menghasilkan SATU-SATUNYA penggaris waktu hilir dari: naskah TERKUNCI (tabel baris
script-forge) + berkas VO per unit di folder VO (+ opsional berkas teks TTS yang
benar-benar dikirim ke mesin). Deterministik, stdlib saja: durasi & hening ekor
diukur dari WAV dengan modul `wave`; tidak ada stempel waktu dan tidak ada jalur
absolut di keluaran (folder_vo dicatat persis seperti argumen diberikan).

Basis kata (KANON, lihat SKILL.md §2-§3): tokenizer yang sama dengan
script-forge/scripts/naskah_cek.py —
  WORD = [^\\W_]+(?:['’-][^\\W_]+)*   (kata bertanda hubung = 1 token;
  "1.700" = 2 token: "1" dan "700")
- kata_kanon dihitung dari teks_kanon; kata_tts dari teks_tts.
- pace        = kata_tts   / durasi_dtk  (laju bicara fisik suara)
- laju_naskah = kata_kanon / durasi_dtk  (untuk anggaran kata script-forge §3.1)

jeda_sesudah_rancang dibaca dari catatan sutradara baris (`jeda=2`, `jeda=1,5`).
jeda_sesudah_terukur = hening ekor berkas pada ambang -50 dBFS dengan konvensi
lari minimum 0,3 dtk (lari lebih pendek dicatat 0,0 — konvensi yang sama dengan
pengukuran vo_ukur.json produksi kita; ekor pudar alami TTS 0,03-0,12 dtk bukan jeda).

Pakai:
  python3 vo_manifest.py --naskah naskah-x.md --vo-dir produksi/vo \
      [--tts-texts produksi/vo/tts_texts.txt] \
      [--penyedia helio] [--suara-id avocado_v2:MAI_03] [--bahasa id] \
      [--speed 100] [--take 1] \
      [--target-pace 2.10 --target-asal "kunci produksi sebelumnya"] [--pita 0.05] \
      --keluar produksi/vo/vo-manifest.json
"""
import argparse, hashlib, json, os, re, struct, sys, wave

WORD = re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*", re.UNICODE)
ID_BARIS = re.compile(r"^[SD]\d+$")
JEDA = re.compile(r"jeda\s*=\s*(\d+(?:[.,]\d+)?)")
AMBANG_DBFS = -50.0
LARI_MIN_DTK = 0.3


def hitung_kata(teks):
    return len(WORD.findall(teks))


def parse_naskah(path):
    """Baca tabel baris script-forge -> [(id_baris, teks_kanon, jeda_rancang|None)]."""
    lines = open(path, encoding="utf-8").read().splitlines()
    cols = None
    rows = []
    for line in lines:
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if "Narasi / Dialog" in cells:
            cols = {name: i for i, name in enumerate(cells)}
            continue
        if cols is None or not cells or not ID_BARIS.match(cells[0]):
            continue
        def g(name):
            i = cols.get(name)
            return cells[i] if i is not None and i < len(cells) else ""
        teks = g("Narasi / Dialog").strip().replace("\\|", "|")
        if len(teks) > 1 and teks[0] in '"“' and teks[-1] in '"”':
            teks = teks[1:-1]
        m = JEDA.search(g("Catatan sutradara"))
        jeda = float(m.group(1).replace(",", ".")) if m else None
        rows.append((cells[0], teks, jeda))
    if not rows:
        sys.exit("tidak ada baris S<nn>/D<nn> terbaca dari tabel naskah (kolom 'Narasi / Dialog' tidak ditemukan?)")
    return rows


def ukur_wav(path):
    """-> (durasi_dtk, hening_ekor_dtk|None, (rate, kanal, lebar_sampel))"""
    w = wave.open(path, "rb")
    rate, kanal, lebar = w.getframerate(), w.getnchannels(), w.getsampwidth()
    n = w.getnframes()
    raw = w.readframes(n) if lebar == 2 else b""
    w.close()
    durasi = n / rate
    hening = None
    if lebar == 2 and n:
        if kanal == 1:
            sampel = struct.unpack(f"<{n}h", raw)
        else:
            semua = struct.unpack(f"<{n * kanal}h", raw)
            sampel = [max(abs(semua[i * kanal + c]) for c in range(kanal)) for i in range(n)]
        ambang = 32768 * 10 ** (AMBANG_DBFS / 20.0)
        ekor = 0
        for x in reversed(sampel):
            if abs(x) <= ambang:
                ekor += 1
            else:
                break
        hening = round(ekor / rate, 3) if ekor / rate >= LARI_MIN_DTK else 0.0
    return round(durasi, 3), hening, (rate, kanal, lebar)


def main():
    ap = argparse.ArgumentParser(description="Penulis vo-manifest.json (produksi-vo)")
    ap.add_argument("--naskah", required=True)
    ap.add_argument("--vo-dir", required=True)
    ap.add_argument("--tts-texts", help="berkas teks yang dikirim ke TTS (baris ke-n = unit ke-n); default: teks_kanon")
    ap.add_argument("--penyedia", default="helio")
    ap.add_argument("--suara-id", default="avocado_v2:MAI_03")
    ap.add_argument("--bahasa", default="id")
    ap.add_argument("--speed", type=int, default=100, help="skala CLI tts 1-200 (bawaan 100)")
    ap.add_argument("--take", type=int, default=1)
    ap.add_argument("--target-pace", type=float)
    ap.add_argument("--target-asal", default="")
    ap.add_argument("--pita", type=float, default=0.05)
    ap.add_argument("--keluar", required=True)
    a = ap.parse_args()
    if not 1 <= a.speed <= 200:
        sys.exit("--speed di luar skala CLI tts (1-200)")

    rows = parse_naskah(a.naskah)
    tts_lines = None
    if a.tts_texts:
        tts_lines = open(a.tts_texts, encoding="utf-8").read().rstrip("\n").split("\n")
        if len(tts_lines) != len(rows):
            sys.exit(f"tts-texts ({len(tts_lines)} baris) tidak cocok dengan naskah ({len(rows)} baris)")

    units, hilang, format_set = [], [], set()
    tot_kanon = tot_tts = 0
    tot_dur = 0.0
    tot_jeda = 0.0
    for i, (id_baris, teks_kanon, jeda) in enumerate(rows):
        nama = id_baris + ".wav"
        path = os.path.join(a.vo_dir, nama)
        if not os.path.exists(path):
            hilang.append(nama)
            continue
        teks_tts = tts_lines[i] if tts_lines else teks_kanon
        durasi, hening, fmt = ukur_wav(path)
        format_set.add(fmt)
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
        kk, kt = hitung_kata(teks_kanon), hitung_kata(teks_tts)
        tot_kanon += kk; tot_tts += kt; tot_dur += durasi
        jr = jeda if jeda is not None else 0.0
        tot_jeda += jr
        units.append({
            "id_unit": f"u{i + 1:03d}", "id_baris": id_baris,
            "teks_kanon": teks_kanon, "teks_tts": teks_tts,
            "suara": {"penyedia": a.penyedia, "id": a.suara_id, "versi": "-"},
            "param": {"speed": a.speed, "pitch": None, "gaya": None},
            "take": a.take, "berkas": nama, "sha256": sha,
            "durasi_dtk": durasi, "kata_kanon": kk, "kata_tts": kt,
            "pace": round(kt / durasi, 3) if durasi else None,
            "laju_naskah": round(kk / durasi, 3) if durasi else None,
            "jeda_sesudah_rancang": jr, "jeda_sesudah_terukur": hening,
            "kata_ts": None,
        })
    if hilang:
        sys.exit("berkas VO hilang: " + ", ".join(hilang))

    tot_dur = round(tot_dur, 3)
    minimum_film = round(tot_dur + tot_jeda, 3)
    manifest = {
        "versi_manifest": "1.0",
        "bahasa": a.bahasa,
        "folder_vo": a.vo_dir,
        "suara": {"penyedia": a.penyedia, "id": a.suara_id, "versi": "-"},
        "target_pace": {
            "nilai": a.target_pace,
            "asal": a.target_asal or ("belum ditetapkan — pace terukur manifest ini menjadi kunci awal suara ini"
                                      if a.target_pace is None else ""),
            "pita": a.pita, "satuan": "kata/dtk, basis teks_tts",
        },
        "agregat": {
            "n_unit": len(units),
            "total_kata_kanon": tot_kanon, "total_kata_tts": tot_tts,
            "total_durasi_dtk": tot_dur,
            "pace_agregat": round(tot_tts / tot_dur, 3) if tot_dur else None,
            "laju_naskah_agregat": round(tot_kanon / tot_dur, 3) if tot_dur else None,
            "total_jeda_rancang_dtk": round(tot_jeda, 3),
            "estimasi_durasi_film_minimum_dtk": minimum_film,
            "estimasi_wpm_film_batas_atas": round(tot_kanon / (minimum_film / 60.0), 1) if minimum_film else None,
            "format_wav": [list(f) for f in sorted(format_set)],
        },
        "catatan": [
            "kata_ts null: ASR per kata belum dijalankan pada set ini.",
            "jeda_sesudah_terukur = hening ekor berkas (ambang -50 dBFS, lari minimum 0,3 dtk); jeda tertulis yang disisipkan pada rakitan diukur di tahap rakitan, bukan di berkas unit.",
        ],
        "unit": units,
    }
    with open(a.keluar, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    ag = manifest["agregat"]
    print(f"manifest tertulis: {a.keluar}")
    print(f"unit {ag['n_unit']} · kata kanon {ag['total_kata_kanon']} · kata tts {ag['total_kata_tts']} · "
          f"durasi {ag['total_durasi_dtk']} dtk · pace {ag['pace_agregat']} · laju_naskah {ag['laju_naskah_agregat']} kata/dtk")


if __name__ == "__main__":
    main()
