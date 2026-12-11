---
name: render-video
description: >-
  Chunk rendering and Quality Control (QC) pipeline for programmatic video engines.
  Use this skill to divide long video compositions into parallel render chunks, execute headless
  frame capture via virtual clock, assemble seamless MP4 exports with FFmpeg, and perform rigorous
  automated QC (audio drift checks, black frame detection, subtitle safe-zone linter, and zero white-flash verification).
---

# Video Rendering & QC Engine (`render-video`)

The robust render engine for programmatic videos: split compositions into parallel chunks, eliminate rendering stalls, capture deterministic frames, and verify broadcast quality standards.

---

## 1. Chunked Rendering Architecture

Rather than rendering a 60-second video as a single monolithic browser session (which risks memory leaks and browser GPU crashes), `render-video` divides the timeline into **independent scene chunks**:

```mermaid
flowchart TD
    A["Master Timeline (e.g. 45s / 1350 frames @ 30fps)"] --> B["Split into Scene Chunks"]
    B --> C["Chunk 1: Frames 0–300 (Scene 1)"]
    B --> D["Chunk 2: Frames 301–750 (Scene 2)"]
    B --> E["Chunk 3: Frames 751–1350 (Scene 3)"]
    C & D & E --> F["Headless Browser Frame Capture (Virtual Clock)"]
    F --> G["Parallel FFmpeg Video Part Encoding"]
    G --> H["Lossless Concat + Master Audio Mux"]
    H --> I["Automated QC Verification Gate"]
```

---

## 2. Rendering Commands

### Fast Preview Render (Low Res / Fast Turnaround)
```bash
python scripts/chunk_render.py --project ./ --preset preview --fps 30 --scale 0.5
```

### Production Master 1080x1920 60fps Render
```bash
python scripts/chunk_render.py --project ./ --preset production --fps 60 --width 1080 --height 1920 --crf 17
```

### Explainer-kode — JANGAN render atau QC lewat skill ini
Dokumenter `explainer-kode` dirender oleh renderernya sendiri
(`skills/explainer-kode/scripts/render.py`, Python/PIL → ffmpeg, frame
deterministik, chunk paralel per adegan). Alasan sama dengan map-timeline
di bawah: skrip di skill ini STUB, dan laporan qc_verifier.py bukan bukti
QC. QC berkas final explainer-kode = G-AUTO video-creator §3 + G4.

### Map-timeline (World When) — JANGAN render atau QC lewat skill ini
Status 2026-12-08: `scripts/chunk_render.py` dan `scripts/qc_verifier.py`
adalah STUB. chunk_render tidak merender apa pun dan tidak mengenal
`--preset`. qc_verifier hanya membandingkan durasi (WARN pada 0,15 dtk)
lalu mencetak "ALL CRITICAL CHECKS PASSED" tanpa mengukur loudness, frame
hitam/putih, zona aman, maupun format. Arsitektur skill ini (headless
browser + virtual clock GSAP) juga bertentangan dengan map-timeline §3.7
(renderer PIL, tanpa headless Chromium). Untuk episode map-timeline:
render memakai renderer PIL proyek (lihat assembly-and-delivery, blok
map-timeline), dan G-AUTO memakai perangkat QC video-creator §3 pada
berkas final. Keluaran qc_verifier.py BUKAN bukti QC dan tidak boleh
dikutip sebagai lulus.

---

## 3. Headless Virtual Clock Capture Loop

To guarantee deterministic animation without frame drops, animations use a virtual tick counter (`window.advanceToFrame(n)`):

```javascript
// Virtual clock hooked into GSAP
window.seekVirtualFrame = function(frameNumber, fps = 30) {
  const targetTime = frameNumber / fps;
  if (window.mainTimeline) {
    window.mainTimeline.time(targetTime);
  }
};
```

---

## 4. Automated QC (Quality Control) Checks

Run the automated QC test suite before final delivery:
```bash
python scripts/qc_verifier.py --video output/final_master.mp4 --audio audio/master.mp3
```

### The 5 QC Gates:
The 5 gates below are a SPEC. `scripts/qc_verifier.py` currently checks
only gate 1 (as a WARN at ±0.15 s) and prints PASS for everything else
without measuring it. Do not cite its output as a pass for any gate.
For map-timeline episodes the variants below are reference text only;
the executing QC is video-creator G-AUTO.
1. **Audio-Video Length Match**: Video duration and master audio duration must match within **±0.05 seconds**.
2. **Zero Black/White Flash**: Detects any single frame drop or opacity gap at scene seams.
3. **9:16 Vertical Safe Zones**:
   - Top 15% (1080x288): Avoid key text (header/search UI).
   - Bottom 20% (1080x384): Avoid captions collision with YouTube Shorts description / audio pill.
   - Right 12% (130px): Avoid like/comment/share icon overlays.
   - **Map-timeline variant (layout v6.4, replaces the 9:16 zones above):**
     right rail 224 px (timeline, full height) — no map label, image, or
     panel text may sit under it; the subtitle band stops AT the rail
     (it does not run under it); subtitle band 97 px at the
     bottom, edge-to-edge, cut off at the rail; date ticker top-left;
     legend below the rail. Panel text overlapping the footer, or subtitle
     text running under the rail, is a FAIL.
4. **Loudness Standards**: Integrated audio must measure **-14.0 LUFS (±1.0 LUFS)** with true peak `< -1.0 dBTP`. **Map-timeline exception: −16 LUFS integrated** (map-timeline §0 L1) — the −14.0 LUFS default does NOT apply to map-timeline episodes.
5. **Color Range**: Output encoded with `bt709` color primaries and `yuv420p` pixel format for universal mobile playback.

