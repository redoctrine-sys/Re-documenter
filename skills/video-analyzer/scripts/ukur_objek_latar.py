#!/usr/bin/env python3
"""ukur_objek_latar.py — Lapis V3 (objek & latar) video-analyzer.

Menjalankan tiga model pada FRAME CONTOH yang sudah diekstrak ukur_visual.py
(bukan pada video — Doktrin Sampel & Ubin: beban = frame contoh, bukan durasi):

  - Places365 (ResNet50, bobot resmi MIT CSAIL) — jenis latar per frame contoh
    di semua frame contoh (0,33 dtk/frame terukur probe 2026-12-02).
  - Depth Anything V2 Small (HF) — statistik kedalaman latar per frame contoh
    di semua frame contoh (1,6 dtk/frame).
  - Grounding DINO tiny (HF) — inventaris objek open-vocabulary, BERTINGKAT:
    bawaan 1 frame per shot (frame tengah contoh) karena 25,1 dtk/frame
    terukur probe; --frame-per-shot 3 hanya untuk tingkat DALAM / perintah
    eksplisit. SAM 2 TIDAK dipakai lapis ini (ditunda — belum diprobe,
    terberat; lihat references/visual-dalam.md bagian Lapis V3).
  - Gerak antar frame contoh (TANPA model, numpy/PIL) — per shot: selisih
    piksel mentah + residu sesudah penyelarasan geser global (bidang `gerak`
    pada entri shot keluaran). Sinyal presentasi still (foto ditahan + gerak
    kamera) vs gerak isi; dikonsumsi Lapis K sebagai pemicu ARSIP-STILL
    (kalibrasi uji buta 2026-12-03).

Aturan probe yang mengikat (probe-v3.md, folder riset):
  - Label Places365 TIDAK BERLAKU untuk shot berpenanda `diagram` (v1):
    keluaran ditandai tidak_berlaku="diagram" dan label adegan TIDAK disimpan.
  - Tahap unduh/muat model DIPISAH dari inferensi (jalan DINO pertama pada
    probe mati SIGTERM saat unduh+inferensi berjalan bersamaan): skrip ini
    menyiapkan semua bobot lebih dulu, lalu memuat tiap model SEKALI per
    proses dan menjalankannya serial — satu model pada satu waktu, model
    dibebaskan sebelum model berikutnya dimuat.

Pakai:
  ~/venv-visual/bin/python ukur_objek_latar.py <visual.json> \
      [--out <objek-latar.json>] [--kedalaman CEPAT|STANDAR|DALAM] \
      [--frame-per-shot 1|3] [--prompt "person . airplane . ..."] \
      [--dir-model <folder-bobot-places365>]

  <visual.json>  : keluaran ukur_visual.py; foldernya wajib berisi
                   visual_frames/ dengan berkas frame_contoh tiap shot v1.
  --out          : berkas keluaran lapis ini sendiri (pola pemisahan berkas
                   keputusan_sumber.py). Bawaan: objek-latar.json di folder
                   yang sama dengan visual.json. visual.json TIDAK diubah.
                   Keluaran mencatat cap sha video sumbernya (sumber.sha_video,
                   disalin dari visual.json) — keputusan_sumber.py MENOLAK
                   objek-latar yang cap sha-nya tidak cocok dengan visual.json
                   yang dibaca (tindak lanjut T1, re-skor 2026-12-03).
  --kedalaman    : baku dibaca dari visual.json (STANDAR bila tidak ada);
                   hanya memengaruhi bawaan --frame-per-shot DINO.
  --frame-per-shot: 1 (bawaan CEPAT/STANDAR) atau 3 (bawaan DALAM).
  --prompt       : daftar frasa objek Grounding DINO, format "frasa . frasa ."
                   MENGGANTIKAN bawaan D4 [T]: "person . vehicle . building .
                   animal ." (orang/kendaraan/bangunan/hewan rencana +
                   benda kunci disebut pemanggil lewat argumen ini).
  --dir-model    : folder bobot Places365 (resnet50_places365.pth.tar +
                   categories_places365.txt). Bawaan netral:
                   ~/.cache/video-analyzer/places365 (timpa lewat env VA_DIR_MODEL
                   atau argumen ini); bila kosong, skrip menyalin dari aset probe
                   (~/.cache/video-analyzer/probe-v3, env VA_DIR_PROBE) atau
                   mengunduh dari CSAIL.

Prasyarat diperiksa di AWAL; kekurangan berhenti dengan pesan jelas + kode
keluar 2 (pola skrip analyzer lain). Jalan dengan ~/venv-visual/bin/python
(torch + transformers + torchvision) — BUKAN venv-analyzer.
"""
import argparse, gc, json, os, resource, shutil, sys, time, urllib.request

def gagal(msg):
    print("GAGAL:", msg, file=sys.stderr); sys.exit(2)

# ---------- konstanta (references/visual-dalam.md bagian Lapis V3; semua [T]) ----------
MODEL_PLACES = "resnet50_places365 (bobot resmi MIT CSAIL)"
MODEL_DEPTH = "depth-anything/Depth-Anything-V2-Small-hf"
MODEL_DINO = "IDEA-Research/grounding-dino-tiny"
URL_PLACES_BOBOT = "http://places2.csail.mit.edu/models_places365/resnet50_places365.pth.tar"
URL_PLACES_KATEGORI = ("https://raw.githubusercontent.com/CSAILVision/places365/"
                       "master/categories_places365.txt")
# Jalur bawaan netral (perbaikan T9 — dulu tertanam tmp/* milik mesin ini):
# env override menang, selain itu cache per-pengguna.
DIR_PROBE = os.environ.get("VA_DIR_PROBE") or os.path.expanduser("~/.cache/video-analyzer/probe-v3")
DIR_MODEL_BAWAAN = os.environ.get("VA_DIR_MODEL") or os.path.expanduser("~/.cache/video-analyzer/places365")

def versi_skill():
    """Versi skill dibaca dari berkas VERSION di folder skill (bukan konstanta —
    perbaikan T9: konstanta basi tertinggal sesudah naik versi)."""
    try:
        return open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                                 "VERSION")).read().strip()
    except Exception:
        return None
PROMPT_BAWAAN = "person . vehicle . building . animal ."
AMBANG_DINO = 0.25            # ambang skor + teks pasca-proses DINO (sama dengan probe)
SISI_MAKS = 768               # batas keras rencana: sisi panjang maks frame untuk model
PITA_DATAR_MIN = 0.60         # porsi pita kedalaman dominan >= ini -> indikator datar [T]
STD_NORM_LAPIS_MIN = 0.15     # std ternormalisasi >= ini (dan tidak datar) -> lapis jelas [T]

def pecah_prompt(teks):
    """'person . airplane .' -> ['person', 'airplane'] (huruf kecil, tanpa frasa kosong)."""
    return [p.strip().lower() for p in teks.split(".") if p.strip()]

def pilih_frame_dino(frame_contoh, n):
    """Pilih n frame contoh untuk DINO: 1 = tengah; 3 = awal/tengah/akhir (atau semua bila <= 3)."""
    if n >= len(frame_contoh):
        return list(frame_contoh)
    if n == 1:
        return [frame_contoh[len(frame_contoh) // 2]]
    idx = sorted({0, len(frame_contoh) // 2, len(frame_contoh) - 1})
    return [frame_contoh[i] for i in idx]

def normalisasi_label(label, frasa_prompt):
    """Perbaiki label DINO yang tergabung antarfrasa (kekhasan transformers 5.25
    pada probe: satu label terbaca 'airplane building vehicle'). Bila label persis
    satu frasa prompt -> pakai; bila memuat tepat/paling panjang satu frasa -> pakai
    frasa terpanjang yang terkandung; selain itu label mentah disimpan apa adanya."""
    l = label.strip().lower()
    if l in frasa_prompt:
        return l
    cocok = [p for p in frasa_prompt if p and p in l]
    if cocok:
        return max(cocok, key=len)
    return l

def hitung_gerak(daftar_path):
    """Gerak antar frame contoh satu shot, TANPA model (numpy + PIL saja):
    selisih piksel mentah dan residu sesudah penyelarasan geser global
    (korelasi fase) antar frame contoh berurutan — grayscale 320x180, wilayah
    atas 80% (pita subtitel bakar dibuang). Presentasi still yang ditahan
    (foto + gerak kamera pan/zoom) terbaca residu kecil dengan rasio
    residu/mentah kecil: geraknya dijelaskan satu geseran global. Gerak isi
    (footage bergerak) menyisakan residu besar. Mengembalikan
    {"mentah", "residu", "rasio"} atau None bila frame contoh < 2."""
    import numpy as np
    from PIL import Image
    ims = []
    for p in daftar_path:
        im = Image.open(p).convert("L").resize((320, 180))
        ims.append(np.asarray(im, dtype=np.float32))
    if len(ims) < 2:
        return None
    potong = int(ims[0].shape[0] * 0.80)
    mentah, residu = [], []
    for i in range(len(ims) - 1):
        a = ims[i][:potong]; b = ims[i + 1][:potong]
        mentah.append(float(np.abs(a - b).mean()))
        Fa = np.fft.rfft2(a - a.mean()); Fb = np.fft.rfft2(b - b.mean())
        R = Fa * np.conj(Fb); R /= (np.abs(R) + 1e-8)
        c = np.fft.irfft2(R, s=a.shape)
        y, x = np.unravel_index(np.argmax(c), c.shape)
        if y > a.shape[0] // 2: y -= a.shape[0]
        if x > a.shape[1] // 2: x -= a.shape[1]
        bs = np.roll(np.roll(b, y, axis=0), x, axis=1)
        residu.append(float(np.abs(a - bs).mean()))
    m = float(np.mean(mentah)); r = float(np.mean(residu))
    return {"mentah": round(m, 2), "residu": round(r, 2),
            "rasio": round(r / m, 3) if m > 0 else 0.0}

def statistik_kedalaman(d):
    """Statistik peta kedalaman relatif (numpy array 2D) -> dict bidang V3."""
    import numpy as np
    d = d.astype("float64")
    mn, mx = float(d.min()), float(d.max())
    rentang = mx - mn
    std = float(d.std())
    if rentang > 0:
        hist, _ = np.histogram(d, bins=10, range=(mn, mx))
        porsi_dominan = float(hist.max()) / float(d.size)
        std_norm = std / rentang
    else:
        porsi_dominan, std_norm = 1.0, 0.0
    datar = porsi_dominan >= PITA_DATAR_MIN
    return {
        "min": round(mn, 3), "maks": round(mx, 3),
        "rerata": round(float(d.mean()), 3),
        "rentang": round(rentang, 3), "std": round(std, 3),
        "std_ternormalisasi": round(std_norm, 3),
        "porsi_pita_dominan": round(porsi_dominan, 3),
        "datar": bool(datar),
        "lapis_jelas": bool((std_norm >= STD_NORM_LAPIS_MIN) and not datar),
    }

def rss_mb():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)

# ---------------------------------------------------------------- masukan ----
def baca_masukan(path_visual):
    if not os.path.isfile(path_visual):
        gagal(f"visual.json tidak ditemukan: {path_visual}")
    try:
        with open(path_visual, encoding="utf-8") as f:
            d = json.load(f)
    except Exception as e:
        gagal(f"visual.json tidak bisa dibaca ({e})")
    vd = d.get("visual_dalam")
    if not isinstance(vd, dict) or "v1" not in vd:
        gagal(f"{path_visual} tidak punya seksi visual_dalam.v1 — bukan keluaran "
              "ukur_visual.py, atau lapis v1 belum dijalankan")
    shots = vd["v1"].get("shot") or []
    if not shots:
        gagal("seksi v1 tidak punya daftar shot")
    folder = os.path.dirname(os.path.abspath(path_visual))
    dir_frames = os.path.join(folder, "visual_frames")
    if not os.path.isdir(dir_frames):
        gagal(f"folder visual_frames/ tidak ada di samping visual.json ({dir_frames})")
    hilang = []
    for s in shots:
        for nama in s.get("frame_contoh") or []:
            if not os.path.isfile(os.path.join(dir_frames, nama)):
                hilang.append(nama)
    if hilang:
        gagal(f"{len(hilang)} berkas frame_contoh hilang dari visual_frames/ "
              f"(contoh: {hilang[0]}) — jalankan ulang ukur_visual.py")
    return d, vd, shots, folder, dir_frames

# ------------------------------------------------------- tahap siapkan bobot --
def siapkan_places(dir_model):
    """Pastikan bobot + kategori Places365 ada; kembalikan (path_bobot, path_kategori, sumber)."""
    p_bobot = os.path.join(dir_model, "resnet50_places365.pth.tar")
    p_kat = os.path.join(dir_model, "categories_places365.txt")
    if os.path.isfile(p_bobot) and os.path.isfile(p_kat):
        return p_bobot, p_kat, "dir-model"
    os.makedirs(dir_model, exist_ok=True)
    for nama, url in (("resnet50_places365.pth.tar", URL_PLACES_BOBOT),
                      ("categories_places365.txt", URL_PLACES_KATEGORI)):
        tujuan = os.path.join(dir_model, nama)
        if os.path.isfile(tujuan):
            continue
        salinan_probe = os.path.join(DIR_PROBE, nama)
        if os.path.isfile(salinan_probe):
            shutil.copyfile(salinan_probe, tujuan)
            print(f"[siapkan] {nama}: disalin dari aset probe", flush=True)
        else:
            print(f"[siapkan] {nama}: mengunduh dari {url}", flush=True)
            try:
                urllib.request.urlretrieve(url, tujuan)
            except Exception as e:
                gagal(f"unduh {nama} gagal ({e}) — letakkan berkasnya manual di {dir_model}")
    return p_bobot, p_kat, "dir-model (dilengkapi tahap siapkan)"

def siapkan_hf(repo):
    """Unduh bobot HF ke cache (tahap siapkan, TERPISAH dari muat/inferensi)."""
    from huggingface_hub import snapshot_download
    print(f"[siapkan] snapshot {repo} ...", flush=True)
    try:
        snapshot_download(repo_id=repo)
    except Exception as e:
        gagal(f"snapshot_download {repo} gagal ({e})")
    print(f"[siapkan] snapshot {repo} siap", flush=True)

# ------------------------------------------------------------------- model ----
def jalan_places(frames, p_bobot, p_kat):
    """frames: list dict {shot, berkas, path, diagram}. Kembalikan (hasil per berkas, info tahap)."""
    import torch
    import torch.nn as nn
    from PIL import Image
    from torchvision import models, transforms
    kelas = []
    with open(p_kat, encoding="utf-8") as f:
        for line in f:
            kelas.append(line.strip().split(" ")[0][3:])
    if len(kelas) != 365:
        gagal(f"categories_places365.txt berisi {len(kelas)} kelas, bukan 365")
    t0 = time.time()
    model = models.resnet50(weights=None)
    model.fc = nn.Linear(model.fc.in_features, 365)
    sd = torch.load(p_bobot, map_location="cpu", weights_only=True)
    if isinstance(sd, dict) and "state_dict" in sd:
        sd = sd["state_dict"]
    sd = {k.replace("module.", ""): v for k, v in sd.items()}
    model.load_state_dict(sd)
    model.eval()
    t_muat = time.time() - t0
    pre = transforms.Compose([
        transforms.Resize((256, 256)), transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    hasil, dilewati = {}, 0
    t_inf = 0.0
    with torch.no_grad():
        for fr in frames:
            if fr["diagram"]:
                hasil[fr["berkas"]] = {"places365": None, "tidak_berlaku": "diagram"}
                dilewati += 1
                continue
            img = Image.open(fr["path"]).convert("RGB")
            x = pre(img).unsqueeze(0)
            t1 = time.time()
            probs = torch.softmax(model(x), dim=1)[0]
            t_inf += time.time() - t1
            top = torch.topk(probs, 3)
            hasil[fr["berkas"]] = {
                "places365": [{"label": kelas[i], "skor": round(float(p), 4)}
                              for p, i in zip(top.values, top.indices)],
                "tidak_berlaku": None,
            }
    info = {"model": MODEL_PLACES, "muat_dtk": round(t_muat, 2),
            "inferensi_dtk": round(t_inf, 2), "frame_dijalankan": len(frames) - dilewati,
            "frame_tidak_berlaku_diagram": dilewati, "rss_mb_sesudah": rss_mb()}
    del model
    gc.collect()
    return hasil, info

def jalan_depth(frames):
    import numpy as np
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    t0 = time.time()
    proc = AutoImageProcessor.from_pretrained(MODEL_DEPTH)
    model = AutoModelForDepthEstimation.from_pretrained(MODEL_DEPTH)
    model.eval()
    t_muat = time.time() - t0
    hasil, t_inf = {}, 0.0
    with torch.no_grad():
        for fr in frames:
            img = Image.open(fr["path"]).convert("RGB")
            if max(img.size) > SISI_MAKS:
                img.thumbnail((SISI_MAKS, SISI_MAKS))
            inputs = proc(images=img, return_tensors="pt")
            t1 = time.time()
            pred = model(**inputs).predicted_depth
            t_inf += time.time() - t1
            hasil[fr["berkas"]] = statistik_kedalaman(pred.squeeze().numpy())
    info = {"model": MODEL_DEPTH, "muat_dtk": round(t_muat, 2),
            "inferensi_dtk": round(t_inf, 2), "frame_dijalankan": len(frames),
            "rss_mb_sesudah": rss_mb()}
    del model, proc
    gc.collect()
    return hasil, info

def jalan_dino(frames_dino, frasa_prompt):
    import torch
    from PIL import Image
    from transformers import AutoModelForZeroShotObjectDetection, AutoProcessor
    torch.set_num_threads(2)
    teks = " . ".join(frasa_prompt) + " ."
    t0 = time.time()
    proc = AutoProcessor.from_pretrained(MODEL_DINO)
    model = AutoModelForZeroShotObjectDetection.from_pretrained(MODEL_DINO)
    model.eval()
    t_muat = time.time() - t0
    hasil, t_inf = {}, 0.0
    with torch.no_grad():
        for i, fr in enumerate(frames_dino, 1):
            img = Image.open(fr["path"]).convert("RGB")
            if max(img.size) > SISI_MAKS:
                img.thumbnail((SISI_MAKS, SISI_MAKS))
            w, h = img.size
            inputs = proc(images=img, text=teks, return_tensors="pt")
            t1 = time.time()
            outputs = model(**inputs)
            dt = time.time() - t1
            t_inf += dt
            res = proc.post_process_grounded_object_detection(
                outputs, inputs.input_ids, threshold=AMBANG_DINO,
                text_threshold=AMBANG_DINO, target_sizes=[img.size[::-1]])[0]
            dets = []
            for lab, skor, kotak in zip(res["text_labels"], res["scores"], res["boxes"]):
                x0, y0, x1, y1 = (float(v) for v in kotak)
                dets.append({
                    "label": normalisasi_label(str(lab), frasa_prompt),
                    "label_mentah": str(lab),
                    "skor": round(float(skor), 3),
                    "kotak": [round(x0 / w, 4), round(y0 / h, 4),
                              round(x1 / w, 4), round(y1 / h, 4)],
                    "rasio_luas": round(max(0.0, (x1 - x0) * (y1 - y0)) / (w * h), 4),
                })
            dets.sort(key=lambda d: -d["skor"])
            hasil[fr["berkas"]] = dets
            print(f"[dino] {i}/{len(frames_dino)} {fr['berkas']} "
                  f"{dt:.1f} dtk, {len(dets)} deteksi", flush=True)
    info = {"model": MODEL_DINO, "muat_dtk": round(t_muat, 2),
            "inferensi_dtk": round(t_inf, 2), "frame_dijalankan": len(frames_dino),
            "prompt": frasa_prompt, "ambang": AMBANG_DINO, "rss_mb_sesudah": rss_mb()}
    del model, proc
    gc.collect()
    return hasil, info

# -------------------------------------------------------------------- main ----
def main():
    ap = argparse.ArgumentParser(description="Lapis V3 video-analyzer: objek & latar dari frame contoh")
    ap.add_argument("visual_json", help="path visual.json keluaran ukur_visual.py")
    ap.add_argument("--out", default=None, help="berkas keluaran (bawaan: objek-latar.json di folder visual.json)")
    ap.add_argument("--kedalaman", choices=["CEPAT", "STANDAR", "DALAM"], default=None)
    ap.add_argument("--frame-per-shot", type=int, choices=[1, 3], default=None,
                    help="frame DINO per shot (bawaan: 3 bila DALAM, selain itu 1)")
    ap.add_argument("--prompt", default=None,
                    help='daftar frasa objek DINO "frasa . frasa ." — menggantikan bawaan D4')
    ap.add_argument("--dir-model", default=DIR_MODEL_BAWAAN)
    a = ap.parse_args()

    try:
        import torch, transformers, torchvision  # noqa: F401
    except Exception as e:
        gagal(f"pustaka model tidak termuat ({e}) — jalankan dengan "
              "~/venv-visual/bin/python, bukan venv-analyzer")

    d, vd, shots, folder, dir_frames = baca_masukan(a.visual_json)
    kedalaman = a.kedalaman or vd.get("kedalaman") or "STANDAR"
    fps_dino = a.frame_per_shot if a.frame_per_shot is not None else (3 if kedalaman == "DALAM" else 1)
    frasa = pecah_prompt(a.prompt if a.prompt is not None else PROMPT_BAWAAN)
    if not frasa:
        gagal("--prompt kosong sesudah dipecah — beri minimal satu frasa objek")
    out_path = a.out or os.path.join(folder, "objek-latar.json")

    # daftar frame contoh (selaras bidang v1: shot, frame_contoh, penanda)
    frames, per_shot = [], {}
    for s in shots:
        nomor = s["shot"]
        diagram = "diagram" in (s.get("penanda") or [])
        daftar = []
        for nama in s.get("frame_contoh") or []:
            t = None
            try:
                t = float(nama.rsplit("_t", 1)[1].rsplit(".jpg", 1)[0])
            except Exception:
                pass
            fr = {"shot": nomor, "berkas": nama,
                  "path": os.path.join(dir_frames, nama), "t": t, "diagram": diagram}
            frames.append(fr); daftar.append(fr)
        per_shot[nomor] = {"info": s, "frames": daftar, "diagram": diagram}
    frames_dino = []
    for nomor in sorted(per_shot):
        frames_dino.extend(pilih_frame_dino(
            [f["berkas"] for f in per_shot[nomor]["frames"]], fps_dino))
    berkas_dino = set(frames_dino)
    frames_dino = [f for f in frames if f["berkas"] in berkas_dino]
    print(f"[v3] {len(shots)} shot, {len(frames)} frame contoh; "
          f"DINO pada {len(frames_dino)} frame ({fps_dino}/shot); prompt: {frasa}",
          flush=True)

    # ---- tahap siapkan bobot (TERPISAH dari muat/inferensi — pelajaran probe) ----
    t_siapkan = time.time()
    p_bobot, p_kat, sumber_places = siapkan_places(a.dir_model)
    siapkan_hf(MODEL_DEPTH)
    siapkan_hf(MODEL_DINO)
    info_siapkan = {"dtk": round(time.time() - t_siapkan, 2),
                    "places365_sumber": sumber_places, "dir_model": a.dir_model}

    # ---- inferensi serial: satu model pada satu waktu, dimuat sekali ----
    print("[v3] tahap Places365 ...", flush=True)
    hasil_places, info_places = jalan_places(frames, p_bobot, p_kat)
    print("[v3] tahap Depth Anything V2 ...", flush=True)
    hasil_depth, info_depth = jalan_depth(frames)
    print("[v3] tahap Grounding DINO ...", flush=True)
    hasil_dino, info_dino = jalan_dino(frames_dino, frasa)

    # ---- susun keluaran ----
    frame_out = []
    for fr in frames:
        frame_out.append({
            "shot": fr["shot"], "berkas": fr["berkas"], "t": fr["t"],
            "objek": hasil_dino.get(fr["berkas"]),   # null bila frame tidak dijalankan DINO
            "latar": hasil_places[fr["berkas"]],
            "kedalaman": hasil_depth[fr["berkas"]],
        })
    shot_out = []
    for nomor in sorted(per_shot):
        ps = per_shot[nomor]
        # objek per shot: jumlah = cacah maksimum serentak dalam satu frame DINO;
        # porsi_layar = porsi total terbesar label itu dalam satu frame
        agg_obj = {}
        for fr in ps["frames"]:
            dets = hasil_dino.get(fr["berkas"])
            if dets is None:
                continue
            per_label = {}
            for det in dets:
                per_label.setdefault(det["label"], []).append(det["rasio_luas"])
            for lab, luas in per_label.items():
                entri = agg_obj.setdefault(lab, {"label": lab, "jumlah": 0, "porsi_layar": 0.0})
                entri["jumlah"] = max(entri["jumlah"], len(luas))
                entri["porsi_layar"] = max(entri["porsi_layar"], round(sum(luas), 4))
        objek_shot = sorted(agg_obj.values(), key=lambda e: -e["porsi_layar"]) or None
        # latar per shot: label Places365 diagregat dari skor maksimum per frame
        if ps["diagram"]:
            latar_shot = {"places365": None, "tidak_berlaku": "diagram",
                          "kedalaman": None}
        else:
            skor_label = {}
            for fr in ps["frames"]:
                for entri in hasil_places[fr["berkas"]]["places365"] or []:
                    skor_label[entri["label"]] = max(
                        skor_label.get(entri["label"], 0.0), entri["skor"])
            top = sorted(skor_label.items(), key=lambda kv: -kv[1])[:3]
            latar_shot = {"places365": [{"label": l, "skor": s} for l, s in top],
                          "tidak_berlaku": None, "kedalaman": None}
        # kedalaman per shot: rerata statistik frame contohnya
        stats = [hasil_depth[fr["berkas"]] for fr in ps["frames"]]
        latar_shot["kedalaman"] = {
            "rerata_rentang": round(sum(x["rentang"] for x in stats) / len(stats), 3),
            "rerata_std_ternormalisasi": round(
                sum(x["std_ternormalisasi"] for x in stats) / len(stats), 3),
            "datar": sum(1 for x in stats if x["datar"]) * 2 >= len(stats),
            "lapis_jelas": any(x["lapis_jelas"] for x in stats),
        }
        shot_out.append({
            "shot": nomor, "rentang": ps["info"].get("rentang"),
            "penanda": ps["info"].get("penanda") or [],
            "objek": objek_shot, "latar": latar_shot,
            "gerak": hitung_gerak([f["path"] for f in ps["frames"]]),
        })

    keluaran = {
        "lapis": "v3",
        "versi_skill": versi_skill(),
        "status": "[T] — terukur alat (probe + uji paket V3), belum terkalibrasi manusia",
        "sumber": {"visual_json": os.path.abspath(a.visual_json),
                   "kedalaman_visual": vd.get("kedalaman"),
                   "versi_skill_sumber": vd.get("versi_skill"),
                   "sha_video": vd.get("sha_video")},
        "parameter": {"kedalaman": kedalaman, "frame_per_shot_dino": fps_dino,
                      "prompt_objek": frasa, "ambang_dino": AMBANG_DINO,
                      "sisi_maks_px": SISI_MAKS,
                      "ambang_datar_porsi_pita": PITA_DATAR_MIN,
                      "ambang_lapis_jelas_std_norm": STD_NORM_LAPIS_MIN},
        "tahap": {"siapkan_bobot": info_siapkan, "places365": info_places,
                  "depth": info_depth, "dino": info_dino,
                  "rss_puncak_mb": rss_mb()},
        "frame": frame_out,
        "shot": shot_out,
        "catatan": [
            "rasio luas objek dari KOTAK deteksi (bukan masker) — SAM 2 ditunda, belum diprobe",
            "label Places365 pada shot berpenanda diagram tidak disimpan (tidak_berlaku)",
            "objek null pada frame = frame tidak termasuk jatah DINO tingkat ini, bukan 'tidak ada objek'",
            "gerak per shot dihitung TANPA model dari frame contoh (selisih piksel mentah + residu sesudah penyelarasan geser global, wilayah atas 80%, abu-abu 320x180): sinyal presentasi still vs gerak isi untuk Lapis K (pemicu ARSIP); null bila frame contoh shot < 2",
        ] + (["sumber.sha_video kosong: visual.json sumber tidak mencatat cap sha "
              "(berkas lama sebelum cap sha T1) — keputusan_sumber menerima berkas "
              "ini hanya terhadap visual.json yang juga tanpa cap, dengan catatan"]
             if not vd.get("sha_video") else []),
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(keluaran, f, ensure_ascii=False, indent=1)
    total = (info_places["inferensi_dtk"] + info_depth["inferensi_dtk"]
             + info_dino["inferensi_dtk"])
    print(f"[v3] SELESAI -> {out_path}")
    print(f"[v3] inferensi total {total:.1f} dtk "
          f"(places {info_places['inferensi_dtk']:.1f} + depth {info_depth['inferensi_dtk']:.1f} "
          f"+ dino {info_dino['inferensi_dtk']:.1f}); RSS puncak {rss_mb()} MB")

if __name__ == "__main__":
    main()
