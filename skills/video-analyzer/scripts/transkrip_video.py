#!/usr/bin/env python3
"""transkrip_video.py — mesin transkrip video-analyzer (Tahap 2): ASR lokal faster-whisper (SYSTRAN, MIT).

Masukan berkas video/audio LOKAL → transkrip bertimestamp yang dikonsumsi script-analyzer dan
ukur_audio.py (audio-analyzer): satu baris `[MM:SS] teks` per segmen, diikuti blok ringkasan
berawalan `#` (jumlah kata, WPM kasar, model, bahasa, durasi) yang tidak mengganggu parser timestamp.
Timestamp berasal dari keluaran ASR (tool), tidak pernah dari pembacaan model.
Unduh model terjadi pada jalan pertama (cache Hugging Face); sesudah itu lokal penuh, tanpa API key.

Pakai: python3 -I transkrip_video.py <media> [--out transkrip.txt] [--model base] [--language id]
Butuh: faster-whisper (pip install faster-whisper). Skrip memeriksanya di AWAL dan berhenti
dengan pesan jelas bila belum terpasang. WPM adalah perkiraan kasar: total kata dibagi rentang
segmen pertama–terakhir; segmen terakhir tidak dihitung durasinya.
"""
import argparse, os, sys

def mmss(t):
    t = int(t)
    return f"{t // 60:02d}:{t % 60:02d}"

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("media")
    ap.add_argument("--out", default="transkrip.txt", help="berkas keluaran (default: transkrip.txt)")
    ap.add_argument("--model", default="base", help="model faster-whisper (default: base)")
    ap.add_argument("--language", default="id", help="kode bahasa (default: id)")
    a = ap.parse_args()
    media = os.path.abspath(a.media)
    if not os.path.exists(media):
        print("GAGAL: berkas media tidak ditemukan:", media, file=sys.stderr); sys.exit(2)
    # ---------- prasyarat (gagal awal, sebelum kerja apa pun) ----------
    try:
        from faster_whisper import WhisperModel
    except ImportError as e:
        print("GAGAL: butuh faster-whisper (pip install faster-whisper):", e, file=sys.stderr); sys.exit(2)

    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(media, language=a.language, vad_filter=True)
    segs = [(s.start, s.end, s.text.strip()) for s in segments if s.text.strip()]
    if not segs:
        print("GAGAL: tidak ada segmen ucapan terbaca dari berkas ini.", file=sys.stderr); sys.exit(1)

    words = sum(len(t.split()) for _, _, t in segs)
    span_min = (segs[-1][1] - segs[0][0]) / 60.0
    wpm = words / span_min if span_min > 0 else 0.0
    lines = [f"[{mmss(st)}] {tx}" for st, _en, tx in segs]
    lines += ["",
              "# --- ringkasan (baris komentar; bukan segmen) ---",
              f"# sumber: {os.path.basename(media)}",
              f"# mesin: faster-whisper · model {a.model} · bahasa {a.language} (deteksi: {info.language})",
              f"# segmen: {len(segs)} · kata: {words} · durasi media: {info.duration:.1f} dtk",
              f"# tempo bicara: {wpm:.0f} WPM (perkiraan kasar — kata / rentang segmen pertama–terakhir)"]
    out = "\n".join(lines) + "\n"
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"tertulis: {a.out}")
    print(f"segmen: {len(segs)} · kata: {words} · tempo: {wpm:.0f} WPM (kasar)")

if __name__ == "__main__":
    main()
