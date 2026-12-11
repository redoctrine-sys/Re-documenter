#!/usr/bin/env python3
"""rencana_cek.py — lint kontrak rencana shot mode dokumenter story-and-shots.

Subperintah:
  lint   <shot_plan.json>   validasi rencana shot terhadap skema + aturan kejujuran kelas visual
  skema                     cetak ringkasan skema kontrak shot_plan.json

Hanya stdlib. Ritme & gerak (perbaikan C2/A1-A3-A4, 2026-12-03): pelanggaran gerak-tak-sah,
diam-tanpa-alasan, beat-card-kosong, ilustrasi-tanpa-label-brief (hanya bila "versi_skema": 2); peringatan
(sementara, jadi pelanggaran setelah kalibrasi) ritme-seragam, tanpa-hold,
tanpa-montase, diam-dominan, gerak-kosong, kartu-beruntun. Sadar-alat (perintah Owner 2026-12-03 21:51;
penegakan dipasang tahap 3 rantai malam 2026-12-03, menutup temuan Sonnet T1/T2): pelanggaran
tanpa-metode, metode-tak-sesuai-kelas, generate-salah-pengeksekusi — berlaku untuk SEMUA rencana
(tidak digerbang versi_skema). Kontrak dan aturan lengkapnya di `references/mode-dokumenter.md`.
Lint ini GERBANG, bukan penasihat: pelanggaran = GAGAL (exit 1), rencana tidak
boleh turun ke footage-finder sebelum LOLOS. Jalankan dengan
`python3 -I scripts/rencana_cek.py lint <berkas>`.
"""
import argparse
import json
import sys

JENIS_BEAT = ["LOKASI", "PERJALANAN", "DATA", "RANGKAIAN", "ADEGAN", "TOKOH", "DOKUMEN"]  # PERJALANAN (perbaikan C2/A1-A3-A4, 2026-12-03)
KELAS = ["FOOTAGE", "POTONGAN-VIDEO", "ARSIP-STILL", "POTONGAN-KORAN",
         "ARTEFAK-DATA", "PETA", "SKEMA", "ILUSTRASI-GENERATE", "ANIMASI"]
# Ritme & gerak (perbaikan C2/A1-A3-A4, 2026-12-03) — kosakata sama dengan video-creator.
GERAK = ["diam", "kamera", "isi", "bangun", "parallax"]
PERAN_RITME = ["biasa", "hold", "montase"]

RUTE = ["cari", "arsip", "berkas-asli", "buat", "generate"]
RUTE_ASLI = ["cari", "arsip", "berkas-asli"]  # rute yang mengantarkan berkas yang sudah ada

# Sadar-alat (perintah Owner 2026-12-03 21:51; kosakata ditutup + ditegakkan tahap 3, 2026-12-03):
# metode eksekusi konkret per shot dari inventaris kemampuan yang benar-benar dimiliki rantai.
# I2V, ANIMASI-2D, ILUSTRASI-PROSEDURAL, FOOTAGE-ARSIP-LOKAL adalah nama resmi yang ditambahkan
# tahap 3 (temuan Sonnet T2: kasus yang diwajibkan skill sendiri sebelumnya tak punya nama).
METODE = ["FOOTAGE-CARI", "FOOTAGE-ARSIP-LOKAL", "POTONGAN-VIDEO-ARSIP", "ARSIP-STILL",
          "ARTEFAK-DATA-ASLI", "PETA-VEKTOR", "PETA-GERAK", "PETA-SATELIT", "PETA-V4",
          "SKEMA", "SKEMA-GERAK", "PARALLAX-2.5D", "THREEJS-3D", "ANIMASI-2D",
          "ILUSTRASI-PROSEDURAL", "GEMINI-GENERATE", "I2V"]
PENGEKSEKUSI = ["agen-produksi", "footage-finder", "kowalski-browser", "skrip-renderer"]
# Metode generate yang hanya bisa dieksekusi tangan browser Kowalski (tembok C-09/C2-02).
METODE_KOWALSKI = ["GEMINI-GENERATE", "I2V"]


def cek_konsistensi_metode(m, s):
    """Kembalikan string masalah bila metode m tidak konsisten dengan kelas/rute/gerak
    shot s, selain itu None. kelas/rute shot diasumsikan sudah sah (diperiksa pemanggil)."""
    kelas, rute, gerak = s.get("kelas"), s.get("rute"), s.get("gerak")
    if m == "FOOTAGE-CARI":
        if kelas not in ("FOOTAGE", "POTONGAN-VIDEO") or rute != "cari":
            return "FOOTAGE-CARI hanya melayani FOOTAGE/POTONGAN-VIDEO ber-rute 'cari'"
    elif m == "FOOTAGE-ARSIP-LOKAL":
        if kelas not in ("FOOTAGE", "POTONGAN-VIDEO") or rute != "arsip":
            return "FOOTAGE-ARSIP-LOKAL hanya melayani FOOTAGE/POTONGAN-VIDEO ber-rute 'arsip' (berkas sudah di tangan)"
    elif m == "POTONGAN-VIDEO-ARSIP":
        if kelas != "POTONGAN-VIDEO" or rute != "arsip":
            return "POTONGAN-VIDEO-ARSIP hanya melayani POTONGAN-VIDEO ber-rute 'arsip'"
    elif m == "ARSIP-STILL":
        if kelas not in ("ARSIP-STILL", "POTONGAN-KORAN") or rute not in ("cari", "arsip"):
            return "ARSIP-STILL hanya melayani ARSIP-STILL/POTONGAN-KORAN ber-rute 'cari'/'arsip'"
    elif m == "ARTEFAK-DATA-ASLI":
        if kelas != "ARTEFAK-DATA" or rute != "berkas-asli":
            return "ARTEFAK-DATA-ASLI hanya melayani ARTEFAK-DATA ber-rute 'berkas-asli'"
    elif m == "PETA-VEKTOR":
        if kelas != "PETA" or gerak not in (None, "diam", "kamera"):
            return "PETA-VEKTOR hanya melayani PETA diam/kamera (PETA ber-gerak=bangun memakai PETA-GERAK)"
    elif m == "PETA-GERAK":
        if kelas != "PETA" or gerak != "bangun":
            return "PETA-GERAK hanya melayani PETA ber-gerak=bangun"
    elif m == "PETA-SATELIT":
        if kelas != "PETA" or gerak not in (None, "diam", "kamera", "bangun"):
            return "PETA-SATELIT hanya melayani kelas PETA (alas citra satelit renderer peta)"
    elif m == "PETA-V4":
        if kelas != "PETA":
            return "PETA-V4 hanya melayani kelas PETA map-timeline (renderer render_peta_dunia_1204_v4.py + mesin v4)"
    elif m == "SKEMA":
        if kelas != "SKEMA" or gerak not in (None, "diam", "kamera"):
            return "SKEMA hanya melayani SKEMA diam/kamera (SKEMA ber-gerak=bangun memakai SKEMA-GERAK)"
    elif m == "SKEMA-GERAK":
        if kelas != "SKEMA" or gerak != "bangun":
            return "SKEMA-GERAK hanya melayani SKEMA ber-gerak=bangun"
    elif m == "PARALLAX-2.5D":
        if kelas not in ("ARSIP-STILL", "ILUSTRASI-GENERATE") or gerak != "parallax":
            return "PARALLAX-2.5D hanya melayani still/ilustrasi (ARSIP-STILL/ILUSTRASI-GENERATE) ber-gerak=parallax"
    elif m == "THREEJS-3D":
        if kelas != "ANIMASI" or rute != "buat" or gerak not in (None, "isi"):
            return "THREEJS-3D hanya melayani ANIMASI ber-rute 'buat' ber-gerak=isi (Rute REKONSTRUKSI)"
    elif m == "ANIMASI-2D":
        if kelas != "ANIMASI" or rute != "buat":
            return "ANIMASI-2D hanya melayani ANIMASI non-3D ber-rute 'buat' (grafis bergerak non-data)"
    elif m == "ILUSTRASI-PROSEDURAL":
        if kelas != "ILUSTRASI-GENERATE" or rute != "buat":
            return "ILUSTRASI-PROSEDURAL hanya melayani ILUSTRASI-GENERATE ber-rute 'buat' (ilustrasi digambar kode, berlabel)"
    elif m == "GEMINI-GENERATE":
        if kelas != "ILUSTRASI-GENERATE" or rute != "generate":
            return "GEMINI-GENERATE hanya melayani ILUSTRASI-GENERATE ber-rute 'generate'"
    elif m == "I2V":
        if kelas != "ILUSTRASI-GENERATE" or rute != "generate" or gerak not in (None, "isi"):
            return "I2V hanya melayani ILUSTRASI-GENERATE ber-rute 'generate' ber-gerak=isi (Standar eksekusi ILUSTRASI butir 7)"
    return None


def langkah_shot(s):
    """Normalisasi metode/pengeksekusi shot menjadi daftar langkah (metode, pengeksekusi).
    Bentuk sah: keduanya string (satu langkah), atau keduanya list sama panjang (banyak
    langkah — mis. generate lalu parallax, dua pengeksekusi dalam satu shot).
    Kembalikan (langkah, pesan_galat): tepat satu yang None."""
    m, p = s.get("metode"), s.get("pengeksekusi")
    if isinstance(m, list) or isinstance(p, list):
        if not (isinstance(m, list) and isinstance(p, list)):
            return None, "metode dan pengeksekusi harus sama-sama string atau sama-sama list"
        if not m:
            return None, "metode list kosong"
        if len(m) != len(p):
            return None, f"metode ({len(m)} langkah) dan pengeksekusi ({len(p)}) tidak sama panjang — tiap langkah wajib pengeksekusinya sendiri"
        return list(zip(m, p)), None
    if m is None or p is None:
        return None, "metode/pengeksekusi hilang"
    return [(m, p)], None

SKEMA_SHOT = {
    "id": "string, unik (mis. SH01)",
    "baris": "list id baris naskah yang dicakup shot ini (mis. [\"S06\"])",
    "jenis_beat": "salah satu JENIS_BEAT",
    "kelas": "salah satu KELAS — keputusan kelas visual, dikunci saat rencana",
    "rute": "salah satu RUTE — cara kelas itu diisi",
    "klaim_narasi": "klaim yang dibawa baris naskah (satu sumber kebenaran, dirujuk by ID)",
    "bukti_visual": "bukti yang wajib terlihat di frame untuk membuktikan klaim itu",
    "perangkat": "null, atau {ref: id perangkat, progres: status progres pada kemunculan ini}",
    "durasi": "angka > 0 — anggaran durasi shot (detik)",
    "alasan_penyimpangan": "string bila kelas menyimpang dari bawaan jenis beat-nya; selain itu null/kosong",
    "catatan": "string bebas (opsional)",
    "gerak": "opsional: diam | kamera | isi | bangun | parallax (nilai lain = pelanggaran gerak-tak-sah)",
    "peran_ritme": "opsional: biasa | hold | montase (nilai lain = pelanggaran gerak-tak-sah)",
    "alasan_diam": "wajib (tak kosong) bila kelas PETA/SKEMA ber-gerak=diam, selain itu opsional",
    "benda_bergerak_utama": "kartu beat: apa yang bergerak; wajib bila durasi >= 8 dan versi_skema == 2",
    "keadaan_awal_akhir": "kartu beat: keadaan awal -> akhir; wajib bila durasi >= 8 dan versi_skema == 2",
    "label_layar": "teks label ILUSTRASI di layar; wajib non-kosong bila kelas ILUSTRASI-GENERATE dan versi_skema == 2 (perbaikan C6/A1, 2026-12-03)",
    "brief": "brief gambar (klaim_narasi + yang TIDAK boleh diklaim); wajib non-kosong bila kelas ILUSTRASI-GENERATE dan versi_skema == 2 (perbaikan C6/A1, 2026-12-03)",
    "aset_ref": "opsional: id/path aset yang dimaksud; aset sama muncul di >2 shot = pelanggaran aset-ulang kecuali shot ke-3+ ber-crop_detail (perbaikan C3/A5, 2026-12-03)",
    "crop_detail": "opsional: crop/detail yang jelas berbeda dari pemakaian lain aset yang sama + klaim_narasi berbeda; wajib pada shot ke-3+ pemakai aset_ref yang sama (perbaikan C3/A5, 2026-12-03)",
    "metode": "WAJIB (sadar-alat): metode eksekusi konkret dari kosakata tertutup METODE — string (satu langkah) atau list string (banyak langkah, mis. generate lalu parallax); hilang/di luar kosakata = pelanggaran tanpa-metode",
    "pengeksekusi": "WAJIB (sadar-alat): siapa yang benar-benar mengeksekusi (agen-produksi | footage-finder | kowalski-browser | skrip-renderer) — string, atau list sama panjang dengan metode bila banyak langkah; GEMINI-GENERATE/I2V wajib kowalski-browser (generate-salah-pengeksekusi)",
}


def muat(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def lint(path):
    try:
        plan = muat(path)
    except OSError as e:
        print(f"# berkas tidak terbaca: {e}")
        print("RENCANA: GAGAL")
        return 1
    except json.JSONDecodeError as e:
        print(f"# JSON tidak sah: {e}")
        print("RENCANA: GAGAL")
        return 1

    temuan = []   # (penunjuk, kode, detail) — pelanggaran, menggagalkan
    catatan = []  # (penunjuk, detail) — peringatan, tidak menggagalkan

    def salah(sid, kode, detail):
        temuan.append((sid, kode, detail))

    if not isinstance(plan, dict):
        salah("-", "skema", "akar berkas harus objek JSON")
        plan = {}
    naskah = plan.get("naskah") or {}
    baris_sah = naskah.get("baris")
    if not isinstance(baris_sah, list) or not baris_sah:
        salah("-", "skema", "naskah.baris harus list id baris naskah terkunci (cakupan diperiksa terhadap daftar ini)")
        baris_sah = []
    shots = plan.get("shots")
    if not isinstance(shots, list) or not shots:
        salah("-", "skema", "shots harus list berisi minimal satu shot")
        shots = []
    perangkat = plan.get("perangkat") or []
    # Pengecualian map-timeline (2026-12-08): rencana ber-format "map-timeline"
    # memakai metode PETA-V4 untuk semua shot PETA; PETA-SATELIT dilarang
    # (citra satelit modern = anakronisme untuk 1204).
    is_map_timeline = plan.get("format") == "map-timeline"

    # --- skema per shot + aturan kelas ---
    ids = set()
    tercakup = set()
    for i, s in enumerate(shots):
        if not isinstance(s, dict):
            salah(f"shots[{i}]", "skema", "shot harus objek")
            continue
        sid = s.get("id") or f"shots[{i}]"
        if not s.get("id"):
            salah(sid, "skema", "id shot hilang")
        elif s["id"] in ids:
            salah(sid, "skema", "id shot ganda")
        ids.add(s.get("id"))

        baris = s.get("baris")
        if not isinstance(baris, list) or not baris:
            salah(sid, "skema", "baris harus list berisi minimal satu id baris naskah")
            baris = []
        for b in baris:
            if b not in baris_sah:
                salah(sid, "skema", f"baris {b} tidak ada di naskah.baris")
            tercakup.add(b)

        jenis = s.get("jenis_beat")
        if jenis not in JENIS_BEAT:
            salah(sid, "skema", f"jenis_beat {jenis!r} tidak dikenal (pilihan: {', '.join(JENIS_BEAT)})")

        kelas = s.get("kelas")
        if kelas not in KELAS:
            salah(sid, "tanpa-kelas", f"kelas {kelas!r} kosong/tidak dikenal — setiap shot wajib punya kelas visual terkunci "
                                      f"(pilihan: {', '.join(KELAS)})")
        rute = s.get("rute")
        if rute not in RUTE:
            salah(sid, "skema", f"rute {rute!r} tidak dikenal (pilihan: {', '.join(RUTE)})")

        if not (s.get("klaim_narasi") or "").strip():
            salah(sid, "skema", "klaim_narasi kosong — klaim ditulis sekali di sini, tahap sesudahnya merujuk, tidak menulis ulang")
        if not (s.get("bukti_visual") or "").strip():
            salah(sid, "skema", "bukti_visual kosong — tuntutan bukti harus dinyatakan saat rencana, bukan ditemukan saat pencarian")
        dur = s.get("durasi")
        if not isinstance(dur, (int, float)) or isinstance(dur, bool) or dur <= 0:
            salah(sid, "skema", f"durasi {dur!r} harus angka > 0")

        alasan = (s.get("alasan_penyimpangan") or "").strip()

        # Aturan kejujuran kelas (mode-dokumenter.md §3)
        if kelas == "ARTEFAK-DATA" and rute in RUTE and rute != "berkas-asli":
            salah(sid, "artefak-bukan-asli",
                  f"kelas ARTEFAK-DATA dengan rute {rute!r} — artefak data selalu berkas asli (rute 'berkas-asli'), "
                  "tidak pernah digambar atau di-generate ulang")
        if jenis == "DATA" and kelas == "ILUSTRASI-GENERATE":
            salah(sid, "data-digambar-ulang",
                  "beat DATA direncanakan sebagai ILUSTRASI-GENERATE — data adalah bukti: pakai berkas aslinya "
                  "(ARTEFAK-DATA) atau gambar ulang angkanya sebagai SKEMA dari lembar fakta")
        if kelas == "POTONGAN-KORAN" and rute in RUTE and rute not in RUTE_ASLI:
            salah(sid, "data-digambar-ulang",
                  f"kelas POTONGAN-KORAN dengan rute {rute!r} — potongan koran yang dihadirkan sebagai bukti harus berkas aslinya")
        if jenis == "LOKASI" and kelas in KELAS and kelas != "PETA" and not alasan:
            salah(sid, "lokasi-bukan-peta",
                  f"beat LOKASI berkelas {kelas} tanpa alasan_penyimpangan — peta adalah bawaan pertama untuk beat lokasi; "
                  "menyimpang boleh, alasannya wajib tertulis")

        if jenis == "PERJALANAN" and kelas in KELAS and kelas != "PETA" and not alasan:
            salah(sid, "lokasi-bukan-peta",
                  f"beat PERJALANAN berkelas {kelas} tanpa alasan_penyimpangan — peta (route animation) adalah bawaan; "
                  "menyimpang boleh, alasannya wajib tertulis")

        # Ritme & gerak (perbaikan C2/A1-A3-A4, 2026-12-03)
        gerak = s.get("gerak")
        if gerak is not None and gerak not in GERAK:
            salah(sid, "gerak-tak-sah", f"gerak {gerak!r} tidak dikenal (pilihan: {', '.join(GERAK)})")
        peran = s.get("peran_ritme")
        if peran is not None and peran not in PERAN_RITME:
            salah(sid, "gerak-tak-sah", f"peran_ritme {peran!r} tidak dikenal (pilihan: {', '.join(PERAN_RITME)})")
        if gerak == "diam" and kelas in ("PETA", "SKEMA", "ILUSTRASI-GENERATE") and not (s.get("alasan_diam") or "").strip():
            salah(sid, "diam-tanpa-alasan",
                  f"kelas {kelas} ber-gerak=diam tanpa alasan_diam — peta/skema/ilustrasi statis hanya sah dengan alasan tertulis "
                  "(bawaan: PETA/SKEMA gerak=bangun, ILUSTRASI gerak=parallax)")
        # Kartu beat: hanya untuk rencana versi_skema 2 supaya rencana lama tidak rusak.
        if plan.get("versi_skema") == 2 and isinstance(dur, (int, float)) and not isinstance(dur, bool) and dur >= 8:
            kosong = [k for k in ("benda_bergerak_utama", "keadaan_awal_akhir") if not (str(s.get(k) or "")).strip()]
            if kosong:
                salah(sid, "beat-card-kosong",
                      f"durasi {dur} dtk >= 8 tanpa kartu beat lengkap — kolom kosong: {', '.join(kosong)}")

        # (perbaikan C6/A1, 2026-12-03) Standar eksekusi ILUSTRASI: label_layar + brief; hanya versi_skema 2.
        if plan.get("versi_skema") == 2 and kelas == "ILUSTRASI-GENERATE":
            kosong = [k for k in ("label_layar", "brief") if not (str(s.get(k) or "")).strip()]
            if kosong:
                salah(sid, "ilustrasi-tanpa-label-brief",
                      f"kelas ILUSTRASI-GENERATE tanpa kolom wajib: {', '.join(kosong)} — lihat Standar eksekusi ILUSTRASI (mode-dokumenter.md)")

        pr = s.get("perangkat")
        if pr is not None:
            if not isinstance(pr, dict) or not pr.get("ref"):
                salah(sid, "skema", "perangkat harus null atau {ref, progres}")
            elif not (pr.get("progres") or "").strip():
                salah(sid, "skema", f"perangkat {pr['ref']}: status progres pada kemunculan ini kosong")

        # Sadar-alat (perintah Owner 2026-12-03 21:51; penegakan dipasang tahap 3, menutup
        # temuan Sonnet T1/T2): setiap shot wajib menamai metode eksekusi konkretnya dari
        # kosakata tertutup + pengeksekusi yang benar-benar memegang alatnya. Berlaku untuk
        # SEMUA rencana (kewajiban kontrak §5 tidak digerbang versi_skema).
        langkah, galat_langkah = langkah_shot(s)
        if galat_langkah:
            salah(sid, "tanpa-metode",
                  f"{galat_langkah} — setiap shot wajib menamai metode eksekusi konkretnya dari kosakata "
                  f"tertutup sub-bab Sadar-alat (mode-dokumenter.md §3) dan pengeksekusi yang memegang alatnya; "
                  "rencana tanpa itu belum lengkap dan tidak turun ke tahap berikutnya")
        else:
            for m, p in langkah:
                if m not in METODE:
                    salah(sid, "tanpa-metode",
                          f"metode {m!r} tidak dikenal — kosakata metode tertutup: {', '.join(METODE)}; "
                          "metode baru masuk hanya lewat perubahan skill")
                if p not in PENGEKSEKUSI:
                    salah(sid, "tanpa-metode",
                          f"pengeksekusi {p!r} tidak dikenal (pilihan: {', '.join(PENGEKSEKUSI)})")
                if m in METODE and kelas in KELAS and rute in RUTE:
                    masalah = cek_konsistensi_metode(m, s)
                    if masalah:
                        salah(sid, "metode-tak-sesuai-kelas",
                              f"metode {m} tidak konsisten dengan shot ini (kelas {kelas}, rute {rute}, "
                              f"gerak {gerak}): {masalah}")
                if m in METODE_KOWALSKI and p in PENGEKSEKUSI and p != "kowalski-browser":
                    salah(sid, "generate-salah-pengeksekusi",
                          f"metode {m} ber-pengeksekusi {p!r} — generate gambar/klip hanya bisa dieksekusi "
                          "tangan browser Kowalski (tembok C-09/C2-02); tulis pengeksekusi 'kowalski-browser' "
                          "agar jeda delegasi mengarahkannya sejak rencana")
                if is_map_timeline and m == "PETA-SATELIT":
                    salah(sid, "satelit-dilarang-map-timeline",
                          "metode PETA-SATELIT pada rencana map-timeline — citra satelit modern adalah "
                          "anakronisme untuk 1204; pakai PETA-V4 (base peta v4)")

    # --- perangkat berulang ---
    urutan = {s.get("id"): i for i, s in enumerate(shots) if isinstance(s, dict)}
    dev_by_id = {}
    for d in perangkat:
        if isinstance(d, dict) and d.get("id"):
            dev_by_id[d["id"]] = d
    for s in shots:
        if isinstance(s, dict):
            pr = s.get("perangkat")
            if isinstance(pr, dict) and pr.get("ref") and pr["ref"] not in dev_by_id:
                salah(s.get("id") or "-", "skema", f"perangkat {pr['ref']} tidak terdaftar di daftar perangkat")

    intro = {}  # id perangkat timeline -> indeks shot pengenal
    for d in perangkat:
        if not isinstance(d, dict) or d.get("jenis") != "timeline":
            continue
        did = d.get("id")
        di = d.get("diperkenalkan_di")
        if di not in urutan:
            salah(did or "-", "skema", f"perangkat timeline {did}: diperkenalkan_di {di!r} tidak menunjuk shot mana pun")
        else:
            intro[did] = urutan[di]
        muncul = [s.get("id") for s in shots
                  if isinstance(s, dict) and isinstance(s.get("perangkat"), dict)
                  and s["perangkat"].get("ref") == did]
        if set(muncul) != set(d.get("kemunculan") or []):
            salah(did or "-", "perangkat-tak-konsisten",
                  f"daftar kemunculan perangkat {did} {d.get('kemunculan')} tidak sama dengan shot yang merujuknya {muncul}")
        if di and di not in muncul:
            salah(did or "-", "perangkat-tak-konsisten",
                  f"shot pengenal {di} tidak merujuk perangkat {did} itu sendiri")

    for i, s in enumerate(shots):
        if not isinstance(s, dict) or s.get("jenis_beat") != "RANGKAIAN":
            continue
        aktif = [did for did, ii in intro.items() if ii <= i]
        if not aktif:
            continue
        ref = (s.get("perangkat") or {}).get("ref") if isinstance(s.get("perangkat"), dict) else None
        if ref not in aktif:
            salah(s.get("id") or "-", "timeline-tidak-kembali",
                  f"beat RANGKAIAN sesudah perangkat timeline ({', '.join(aktif)}) diperkenalkan tidak memuat kemunculannya — "
                  "diagram rangkaian wajib kembali dengan progres pada setiap beat event baru")

    # --- anggaran tampil aset (perbaikan C3/A5, 2026-12-03) ---
    # Aset (aset_ref sama) maksimal 2 shot; shot ke-3+ wajib crop_detail tak kosong DAN klaim_narasi
    # berbeda dari pemakai lain aset itu. Perangkat berulang terdaftar (shot ber-perangkat atau
    # aset_ref = id perangkat) dikecualikan karena sudah terdaftar.
    id_perangkat = {d.get("id") for d in perangkat if isinstance(d, dict)}
    pakai = {}
    for s in shots:
        if not isinstance(s, dict):
            continue
        ar = s.get("aset_ref")
        if not isinstance(ar, str) or not ar.strip() or isinstance(s.get("perangkat"), dict) or ar in id_perangkat:
            continue
        pakai.setdefault(ar.strip(), []).append(s)
    for ar, lst in pakai.items():
        for k, s in enumerate(lst):
            if k < 2:
                continue
            cd = s.get("crop_detail")
            beda = all(s.get("klaim_narasi") != o.get("klaim_narasi") for o in lst[:k])
            if not (isinstance(cd, str) and cd.strip()) or not beda:
                salah(s.get("id") or "-", "aset-ulang",
                      f"aset_ref {ar!r} tampil ke-{k + 1} (anggaran maks 2 shot): shot ke-3+ wajib crop_detail terisi "
                      "(crop/detail jelas berbeda) DAN klaim_narasi berbeda; atau daftarkan sebagai perangkat berulang")

    # --- cakupan naskah ---
    for b in baris_sah:
        if b not in tercakup:
            salah(b, "baris-tak-tercakup", "baris naskah terkunci ini tidak dicakup shot mana pun")

    # --- peringatan (tidak menggagalkan) ---
    total = sum(s["durasi"] for s in shots
                if isinstance(s, dict) and isinstance(s.get("durasi"), (int, float))
                and not isinstance(s.get("durasi"), bool))
    target = plan.get("target_durasi")
    if isinstance(target, (int, float)) and target > 0 and abs(total - target) > 0.10 * target:
        catatan.append(("-", f"total anggaran durasi {total:.1f} dtk menyimpang >10% dari target {target} dtk"))
    for s in shots:
        if isinstance(s, dict) and s.get("kelas") == "PETA" and s.get("rute") == "generate":
            catatan.append((s.get("id") or "-", "peta ber-rute generate: peta data spasial lazimnya dibuat (rute 'buat') "
                                                "dari data peta, bukan di-generate sebagai gambar"))

    # --- peringatan ritme & gerak (perbaikan C2/A1-A3-A4, 2026-12-03) ---
    # CATATAN KALIBRASI: kode di bawah masih PERINGATAN (tidak menggagalkan). Setelah
    # ambang dikalibrasi pada beberapa rencana produksi, ia dinaikkan menjadi pelanggaran.
    # Target ber-[T]; target TERUKUR klip-on gaya (bila terpasang) menggantikan ambang ini.
    sh = [s for s in shots if isinstance(s, dict)]
    durs = [(s, s["durasi"]) for s in sh
            if isinstance(s.get("durasi"), (int, float)) and not isinstance(s.get("durasi"), bool) and s["durasi"] > 0]
    if len(durs) >= 8:
        v = sorted(d for _, d in durs)
        def pct(q):
            k = (len(v) - 1) * q
            lo = int(k)
            hi = min(lo + 1, len(v) - 1)
            return v[lo] + (v[hi] - v[lo]) * (k - lo)
        p10, p90 = pct(0.10), pct(0.90)
        if p10 > 0 and p90 / p10 < 2:
            catatan.append(("-", f"[ritme-seragam] p90/p10 durasi shot = {p90 / p10:.2f} (<2, {len(v)} shot) — "
                                 "ritme seragam; acuan bimodal: semburan sub-detik + hold panjang"))
    if total >= 300:
        if not any(s.get("peran_ritme") == "hold" and isinstance(s.get("durasi"), (int, float))
                   and not isinstance(s.get("durasi"), bool) and s["durasi"] >= 20 for s in sh):
            catatan.append(("-", f"[tanpa-hold] total {total:.0f} dtk >= 300 tanpa shot peran_ritme=hold berdurasi >= 20 dtk"))
        run = best = 0
        for s in sh:
            d = s.get("durasi")
            if s.get("peran_ritme") == "montase" and isinstance(d, (int, float)) and not isinstance(d, bool) and d < 1:
                run += 1
                best = max(best, run)
            else:
                run = 0
        if best < 5:
            catatan.append(("-", f"[tanpa-montase] total {total:.0f} dtk >= 300 tanpa 5+ shot berurutan <1 dtk bertanda montase "
                                 f"(terpanjang: {best})"))
    tanpa_gerak = [s.get("id") or "-" for s in sh if s.get("gerak") is None]
    if tanpa_gerak:
        catatan.append(("-", f"[gerak-kosong] gerak belum diisi pada {len(tanpa_gerak)} shot: {', '.join(tanpa_gerak)} "
                             "— pangsa diam tidak dihitung"))
    elif total > 0:
        diam = sum(s["durasi"] for s, _ in durs if s.get("gerak") == "diam")
        if diam / total > 0.30:
            catatan.append(("-", f"[diam-dominan] gerak=diam {diam / total:.0%} dari durasi (>30%)"))
    # Tidak ada kelas "kartu teks" di KELAS; kartu statis = SKEMA ber-gerak=diam.
    run, ids_run = 0, []
    for s in sh:
        if s.get("kelas") == "SKEMA" and s.get("gerak") == "diam":
            run += 1
            ids_run.append(s.get("id") or "-")
            if run == 3:
                catatan.append((s.get("id") or "-", f"[kartu-beruntun] >2 shot SKEMA diam berurutan ({', '.join(ids_run)}...)"))
        else:
            run, ids_run = 0, []

    for sid, kode, detail in temuan:
        print(f"{sid}\t[{kode}]\t{detail}")
    for sid, detail in catatan:
        print(f"{sid}\t[catat]\t{detail}")  # detail ritme sudah memuat [kode]
    print(f"# shot: {len(shots)} · baris tercakup: {len(tercakup & set(baris_sah))}/{len(baris_sah)} · "
          f"total durasi: {total:.1f} dtk")
    print(f"# pelanggaran: {len(temuan)} · peringatan: {len(catatan)}")
    print(f"RENCANA: {'GAGAL' if temuan else 'LOLOS'}")
    return 1 if temuan else 0


def cmd_skema():
    print("shot_plan.json — kontrak mode dokumenter (references/mode-dokumenter.md)")
    print("akar: {proyek, naskah: {berkas, baris: [id baris terkunci]}, perangkat: [...], shots: [...], target_durasi (opsional)}")
    print("perangkat: {id, jenis: 'timeline', nama, diperkenalkan_di: id shot, kemunculan: [id shot]}")
    print("per shot:")
    for k, v in SKEMA_SHOT.items():
        print(f"  {k}: {v}")
    print("akar opsional: versi_skema (2 = kartu beat wajib untuk shot berdurasi >= 8 dtk)")
    print(f"METODE: {', '.join(METODE)}")
    print(f"PENGEKSEKUSI: {', '.join(PENGEKSEKUSI)}")
    print(f"GERAK: {', '.join(GERAK)}")
    print(f"PERAN_RITME: {', '.join(PERAN_RITME)}")
    print(f"JENIS_BEAT: {', '.join(JENIS_BEAT)}")
    print(f"KELAS: {', '.join(KELAS)}")
    print(f"RUTE: {', '.join(RUTE)}")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("perintah", choices=["lint", "skema"], nargs="?")
    p.add_argument("berkas", nargs="*")
    a = p.parse_args()
    if not a.perintah:
        p.print_help()
        return 2
    if a.perintah == "skema":
        return cmd_skema()
    if not a.berkas:
        print("lint butuh satu berkas shot_plan.json")
        return 2
    return lint(a.berkas[0])


if __name__ == "__main__":
    sys.exit(main())
