#!/usr/bin/env python3
"""gvo_cek.py v1.0 — pelaksana butir OTOMATIS gerbang G-VO (skill produksi-vo §9).

Membaca vo-manifest.json + folder VO dan mencetak daftar periksa per butir dengan
status eksplisit: LOLOS / GAGAL / TERCATAT / MANUAL / MENUNGGU. Butir manusia
(uji dengar user, verifikasi lafal ASR) TIDAK pernah ditandai lolos oleh skrip
ini — skrip hanya mencatatnya bila dibuktikan lewat argumen (--uji-dengar +
--pendengar) atau menandainya MENUNGGU/MANUAL dengan saran sampel yang konkret.

Kode keluar: 1 bila ada butir otomatis GAGAL; 0 selain itu (MENUNGGU/MANUAL tidak
menggagalkan proses, tetapi tercetak di ringkasan akhir — G-VO belum lolos penuh
selama butir manusia belum terisi).

Pakai:
  python3 gvo_cek.py --manifest produksi/vo/vo-manifest.json --vo-dir produksi/vo \
      [--jendela-film 324,396] [--leksikon leksikon-<seri>.tsv] \
      [--uji-dengar S01,S24,S44 --pendengar user]
"""
import argparse, hashlib, json, os, sys, wave

GAGAL = []


def baris(status, teks):
    print(f"[{status}] {teks}")
    if status == "GAGAL":
        GAGAL.append(teks)


def main():
    ap = argparse.ArgumentParser(description="Pemeriksa G-VO atas vo-manifest.json (produksi-vo)")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--vo-dir", required=True)
    ap.add_argument("--jendela-film", help="jendela durasi film target, detik: 'min,max' (dari target naskah ± toleransi)")
    ap.add_argument("--leksikon", help="berkas leksikon-<seri>.tsv (kolom kanon<TAB>teks_tts<TAB>catatan)")
    ap.add_argument("--uji-dengar", help="3 id baris yang sudah diuji dengar, mis. S01,S24,S44")
    ap.add_argument("--pendengar", help="siapa yang menguji dengar (mis. user)")
    a = ap.parse_args()

    m = json.load(open(a.manifest, encoding="utf-8"))
    units = m["unit"]
    ag = m.get("agregat", {})
    ids = [u["id_baris"] for u in units]
    print(f"G-VO atas {a.manifest}: {len(units)} unit")

    # 1. Kelengkapan + sha256
    cocok = 0
    for u in units:
        p = os.path.join(a.vo_dir, u["berkas"])
        if not os.path.exists(p):
            baris("GAGAL", f"kelengkapan: berkas hilang {u['berkas']}")
            continue
        if hashlib.sha256(open(p, "rb").read()).hexdigest() != u["sha256"]:
            baris("GAGAL", f"sha256 tidak cocok: {u['berkas']}")
            continue
        cocok += 1
    if cocok == len(units):
        baris("LOLOS", f"kelengkapan & sha256: {cocok}/{len(units)} berkas cocok dengan manifest")

    # 2. Keseragaman format WAV
    fmt = set()
    for u in units:
        p = os.path.join(a.vo_dir, u["berkas"])
        if os.path.exists(p):
            w = wave.open(p, "rb")
            fmt.add((w.getframerate(), w.getnchannels(), w.getsampwidth()))
            w.close()
    if len(fmt) == 1:
        r, k, l = next(iter(fmt))
        baris("LOLOS", f"format seragam: {r} Hz, {k} kanal, {l * 8}-bit pada semua berkas")
    elif fmt:
        baris("GAGAL", f"format tidak seragam: {sorted(fmt)}")

    # 3. Pace terhadap target (agregat; per-unit hanya peringatan)
    pace_ag = ag.get("pace_agregat")
    target = (m.get("target_pace") or {}).get("nilai")
    pita = (m.get("target_pace") or {}).get("pita", 0.05)
    if pace_ag is not None:
        if target is None:
            baris("TERCATAT", f"pace agregat {pace_ag} kata/dtk (basis teks_tts) — belum ada target; angka ini kunci awal suara. "
                              f"laju_naskah agregat {ag.get('laju_naskah_agregat')} kata/dtk (basis teks_kanon)")
        else:
            dev = abs(pace_ag - target) / target
            status = "LOLOS" if dev <= pita else "GAGAL"
            baris(status, f"pace agregat {pace_ag} vs target {target} kata/dtk (deviasi {dev * 100:.1f}%, pita ±{pita * 100:.0f}%)")
        for u in units:
            if u.get("pace") and pace_ag and abs(u["pace"] - pace_ag) / pace_ag > 0.15:
                print(f"  [PERINGATAN] pace unit {u['id_baris']} {u['pace']} menyimpang >15% dari agregat (variasi alami mungkin; periksa batch campuran §6)")

    # 4. Gerbang durasi total
    tot_bicara = ag.get("total_durasi_dtk")
    tot_jeda = ag.get("total_jeda_rancang_dtk", 0.0)
    minimum = ag.get("estimasi_durasi_film_minimum_dtk")
    if minimum is not None:
        if a.jendela_film:
            lo, hi = (float(x) for x in a.jendela_film.split(","))
            anggaran = (round(lo - minimum, 1), round(hi - minimum, 1))
            if anggaran[1] < 0:
                baris("GAGAL", f"durasi total: bicara {tot_bicara} + jeda rancang {tot_jeda} = {minimum} dtk sudah melewati jendela film {lo}-{hi} dtk "
                               f"sebelum waktu non-bicara apa pun — target durasi tidak tercapai pada pace terukur (laporkan; teks tidak diubah)")
            else:
                baris("LOLOS", f"durasi total: bicara {tot_bicara} + jeda rancang {tot_jeda} = {minimum} dtk; jendela film {lo}-{hi} dtk "
                               f"menyisakan anggaran non-bicara {anggaran[0]} s/d {anggaran[1]} dtk")
        else:
            baris("TERCATAT", f"durasi total: bicara {tot_bicara} + jeda rancang {tot_jeda} = {minimum} dtk (durasi film minimum); "
                              f"wpm_film batas atas {ag.get('estimasi_wpm_film_batas_atas')} — tanpa --jendela-film gerbang durasi tidak dinilai")

    # 5. Jeda tertulis tercatat dua sisi
    berpausa = [u for u in units if (u.get("jeda_sesudah_rancang") or 0) > 0]
    if all(u.get("jeda_sesudah_terukur") is not None for u in units):
        baris("LOLOS", f"jeda: {len(berpausa)} unit ber-jeda tertulis ({', '.join(u['id_baris'] + '=' + str(u['jeda_sesudah_rancang']) for u in berpausa)}); "
                       f"jeda_sesudah_terukur terisi pada semua unit (pengukuran rakitan menyusul di tahap rakitan)")
    else:
        baris("GAGAL", "jeda: ada unit tanpa jeda_sesudah_terukur")

    # 6. Leksikon — butir ASR, tidak pernah lolos otomatis
    if a.leksikon:
        entri = []
        for line in open(a.leksikon, encoding="utf-8"):
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2 and parts[0].strip():
                entri.append(parts[0].strip())
        kena = [u["id_baris"] for u in units if any(e.lower() in u["teks_kanon"].lower() for e in entri)]
        baris("MANUAL", f"leksikon: {len(entri)} entri; unit memuat entri: {', '.join(kena) if kena else 'tidak ada'} — "
                        f"verifikasi lafal = ASR tingkat kata pada unit itu + konfirmasi; catat hasilnya di log produksi (target 0 salah lafal)")
    else:
        baris("MANUAL", "leksikon: tidak ada berkas leksikon diteruskan — bila seri ini punya leksikon, jalankan ulang dengan --leksikon; verifikasi lafal tidak dinilai di sini")

    # 7. Uji dengar user — butir manusia
    if a.uji_dengar and a.pendengar:
        sampel = [s.strip() for s in a.uji_dengar.split(",") if s.strip()]
        if len(sampel) == 3 and sampel[0] == ids[0] and sampel[-1] == ids[-1]:
            baris("LOLOS", f"uji dengar oleh {a.pendengar}: {', '.join(sampel)} (awal, tengah/klimaks, akhir)")
        else:
            baris("GAGAL", f"uji dengar tidak sah: harus 3 unit termasuk unit pertama ({ids[0]}) dan terakhir ({ids[-1]}); diterima: {sampel}")
    else:
        berpausa_sorted = sorted(berpausa, key=lambda u: (-u["jeda_sesudah_rancang"], ids.index(u["id_baris"])))
        klimaks = next((u["id_baris"] for u in berpausa_sorted if u["id_baris"] != ids[-1]), ids[len(ids) // 2])
        baris("MENUNGGU", f"uji dengar user pada 3 unit BELUM tercatat — saran sampel: {ids[0]} (awal), {klimaks} (klimaks/jeda terbesar), {ids[-1]} (akhir). "
                          f"Setelah user mendengar, jalankan ulang dengan --uji-dengar {ids[0]},{klimaks},{ids[-1]} --pendengar user")

    print()
    if GAGAL:
        print(f"G-VO: GAGAL pada {len(GAGAL)} butir otomatis.")
        return 1
    print("G-VO: semua butir OTOMATIS lolos/tercatat. G-VO penuh tetap menunggu butir MANUAL/MENUNGGU di atas (telinga user adalah pemutus).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
