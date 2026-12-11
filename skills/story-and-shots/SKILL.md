---
name: story-and-shots
description: "Plan video like a production: beats, shot lists, storyboards, review gates, and a fast-track for simple jobs. Two modes: AI-generation planning, and a documentary mode that locks each shot's visual source class (archive still, data artifact, map, schema, generated illustration) from a locked script before footage search begins. Use when a video needs more than one shot, or when generations keep drifting off-story."
---

# Story and Shots

A single good prompt makes a good clip. A good video needs something else:
structure. AI generators make shots; they don't make sequences. The sequence
is your job, and it gets planned before anyone touches a prompt.

## The workflow

1. **Beat it out.** Break the story into beats: one line each, each a change
   in the story (`references/beats-and-shot-lists.md`). If you can't list the
   beats, you don't have a story yet.
2. **Shot-list every beat.** One beat is usually one to three shots. Each shot
   gets a shot-brief (`../video-prompt-craft/`). No shot exists without a
   brief; no brief exists without a beat.
3. **Board it (for anything complex).** Sketch the sequence visually
   (`references/storyboard.md`). Storyboards catch screen-direction flips and
   pacing problems that text hides.
4. **Gate it.** Run the quality gates (`references/quality-gates.md`): style
   proof first, asset lock before generation, beat cards that each carry one
   clear visual change. Max two revision rounds per gate, then move on.
5. **Fast-track the simple stuff.** One product shot, one establishing clip?
   Skip the ceremony (`quality-gates.md` has the short path). Process should
   scale down, not just up.

## Documentary mode

When the video's visuals are **sourced and assembled** rather than generated
shot by shot — archive/data documentaries in the script-forge →
footage-finder → video-creator chain — plan with
`references/mode-dokumenter.md` instead of the generation workflow above.
The difference is one decision, made earlier: every shot's **visual source
class is locked in the plan**, from the narration line's content type
(location, data, event sequence, scene, person, document), before any
footage search starts. Data artifacts are always the original file, never
redrawn; location beats default to maps; recurring diagrams (timelines)
are registered devices that return with progress at every new event.

Output is a single `shot_plan.json` contract, gated by
`scripts/rencana_cek.py` (`lint` must pass before footage-finder sees it).
Worked example: `references/contoh-st-helens.md`.

### Documentary mode for explainer-kode — [T] (2026-12-11)

Bila produksi memakai skill `explainer-kode`, rencananya adalah **`plan.json` explainer-kode** (kontrak: `explainer-kode/references/kontrak-plan.md`), bukan `shot_plan.json` Lane A; `rencana_cek.py` tidak memeriksanya — lint-nya `explainer-kode/scripts/render.py --cek`. Yang tetap berlaku dari mode dokumenter ini: beat dulu baru adegan, satu perubahan visual per informasi baru, lokasi → peta, perangkat berulang kembali dengan kemajuan.

- **Gaya dipilih sekali per film** (`meta.gaya` = `peta-data` atau `case-file`, explainer-kode L2) dari bedah referensi tahap 1 — catat alasannya di `meta.catatan`.
- **Tiap beat → satu tipe adegan** dari katalog explainer-kode §4 dan pemetaan di `explainer-kode/references/tata-bahasa-adegan.md` §4. Adegan mengikat ID baris naskah lewat `baris` (wajib untuk master); `napas` untuk detik tanpa narasi yang memang dirancang.
- **Durasi di rencana adalah ESTIMASI** sampai `align.py --manifest` mengisinya dari `vo-manifest.json`; jangan menulis detik final di sini.
- **Teks layar** (angka, label, tag, kutipan, `sumber`) pemiliknya skill ini, sama seperti teks rel/panel map-timeline: tidak ada fakta di layar yang tidak ada di baris naskah sumbernya; setiap angka/grafik membawa `sumber` yang sama dengan sumber naskah.
- **Peta** = `peta.geojson` nyata + `bbox`; `peta.uji_gaya` hanya untuk still G-GAYA.
- **Gerbang:** G3 (rencana) lalu **G-GAYA** (still satu per tipe adegan, disetujui user) sebelum render penuh.

### Documentary mode for map-timeline ("World When") — MENGIKAT (2026-12-08)

Bila produksi memakai skill `map-timeline`, aturan map-timeline §0 L1–L13, §4, §5, dan §6 **mengalahkan** aturan umum mode ini bila bertentangan. Angka di butir-butir di bawah adalah RINGKASAN; bila berbeda dengan map-timeline, map-timeline yang berlaku dan ringkasan ini dianggap basi:

- **Bukan full-screen.** Struktur lama "Ketuk 1 full-screen still/dokumen + Ketuk 2 peta" **MATI** — tiap event mendapat **dua ketuk ala CK3**: (1) panel pop-up CK **830×467** (gambar kiri + info kanan 2:1) di atas peta, teks panel = baris narasi dari naskah ATAU kutipan bersumber; (2) segmen peta — zoom ke wilayah, border muncul untuk polity aktif + tetangganya. Transisi: panel → garis dot ke lokasi → panel mengecil/memudar → marker tetap. Usulan Opus (kilasan lokasi 0,6 dtk sebelum panel; panel berpindah kiri/kanan) **BELUM diputuskan Skipper — bukan aturan**.
- **Layout v6.4 terkunci:** timeline di **KANAN**, rel 224 px, event aktif **dipatok di slot bawah** (list bergeser ke atas, event terlama hilang bila terdesak, event masa depan tidak tampil); subtitle 97 px tepi-ke-tepi terpotong di rel; ticker kiri atas; legenda simbol warna jenuh di bawah rel; font Alegreya. Output video tetap **1280×720** (map-timeline L1). **Perilaku rel — DIPUTUSKAN Opus 2026-12-08:** langkah naik 44 px/400 ms ease-out cubic lalu diam; tanpa thumbnail (strip warna wilayah 4 px di kiri tiap entri); entri baru slide naik + fade in di slot bawah mulai 3 frame setelah langkah dimulai; event rapat ≥2 dalam ≤1,2 dtk = satu langkah n×44 px dalam 500 ms; entri teratas fade 1→0 melewati masker gradien 44 px di atas.
- **Base peta v4 terkunci:** peta dirender dari data Cliopatria (base 3840×2160, wash cat air hijau zaitun + relief SR_50M, laut = kertas tanpa warna, tanpa bingkai piano-key dan tanpa garis tepi globe); **border polity TIDAK tampil di peta dasar** — muncul hanya untuk polity event aktif + tetangga langsungnya; M1/M2 sembunyi default; rumus mesin k = 1 aktif / 0,45 lampau / 0 masa depan. Shot peta episode ini dirender oleh renderer v4 map-timeline (`render_peta_dunia_1204_v4.py`) — **bukan** `scripts/peta_gerak.py` (1920×1080).
- **Gambar panel satu gaya:** SATU gaya per episode = lukisan asli Delacroix + still AI ala Delacroix (beda tiap event); generate dilabeli "AI generated"; **JANGAN** bergantian lukisan beda gaya; **JANGAN** generate wajah Maimonides/Fibonacci atau wajah tokoh nyata mana pun tanpa potret sezaman — tokoh tampil dari belakang / dari jauh / sebagai siluet, wajah TIDAK PERNAH terlihat (diputuskan Skipper 2026-12-08); footage TIDAK wajib. Naskah/manuskrip sezaman yang gayanya tidak cocok bukan gambar panel — ia tampil sebagai artefak data (kelas ARTEFAK-DATA) atau acuan visual still AI.
- **Standar eksekusi ILUSTRASI (`references/mode-dokumenter.md` §3) untuk panel map-timeline — yang ditimpa:** butir 6 — `label_layar` = **"AI generated"** (map-timeline L6), ditaruh di baris kredit panel; label "ILUSTRASI" TIDAK dipakai (lint `ilustrasi-tanpa-label-brief` cukup dipenuhi dengan `label_layar: "AI generated"`). Butir 1 (uji gaya) BERLAKU: lensa ala Delacroix dibuktikan dengan 1 still lebar + 1 still dekat yang disetujui Skipper sebelum still AI ke-3; teks lensa yang lolos disimpan di `produksi-<slug>/gaya-panel.md` dan disalin verbatim ke setiap brief (video-prompt-craft). Butir 7 (bawaan `gerak=parallax`) **DIPUTUSKAN Opus 2026-12-08 (delegasi Skipper; prinsip: tidak membosankan + menarik visual)**: semua panel memakai **Ken Burns pelan arah bervariasi** — zoom 0,3–0,6 %/dtk, skala total 1,04–1,10, pan maks 6 % lebar slot (±33 px), easing sine in-out; dua panel berurutan tidak boleh sama `gerak.jenis` (`push_in|pull_out|pan_kiri|pan_kanan|pan_atas|pan_bawah|parallax_2L`), `push_in` maks 40 %; panel tampil >24 dtk WAJIB dipotong ke crop detail 1,4–1,6× dari still yang sama (masuk di awal baris berikutnya setelah ±12 dtk); ±12–15 panel jangkar (maks 1 per segmen) memakai parallax dua lapis (background zoom 1,04→1,08, foreground geser ≤3 % lebar slot, 1,6× laju background, feather tepi cutout 2 px); artefak asli (Delacroix asli, koin, manuskrip) TIDAK PERNAH diparallax (boleh pan pelan menyusuri detail); transisi antar-panel crossfade 12 frame (400 ms). `gerak: "diam"` + `alasan_diam` MATI untuk panel map-timeline. Butir 5 (wajah orang nyata) **DIPUTUSKAN Skipper 2026-12-08**: tidak ada still yang menggambar wajah tokoh nyata — tokoh tampil dari belakang / dari jauh / sebagai siluet; pengecualian hanya wajah yang sudah ada di lukisan asli.
- **Teks rel + panel: PEMILIKNYA skill ini (story-and-shots)** — diputuskan Opus 2026-12-08 (delegasi Skipper; **PEMBALIKAN** perbaikan 19:36 yang menaruh teks layar di naskah script-forge — sub-bagian `### Entri daftar timeline` dan `### Teks panel` dihapus dari kontrak naskah). Teks ditulis di shot_plan.json pada entri baris tempat event masuk: `event.rel.tanggal`, `event.rel.teks`, `event.ticker`, `event.panel.judul`, `event.panel.teks`, `event.sumber_baris` (nomor baris naskah sumber fakta — **WAJIB**). Diperiksa gerbang **G-teks** sebelum render (otomatis: `sumber_baris` ada; nama polity cocok daftar 134 polity peta v4; tanggal ticker cocok tanggal rel; teks rel ≤2 baris pada lebar 224 px. Dibaca agen: tidak ada fakta di teks layar yang tidak ada di baris sumber naskah — naskah v3.2 patokan fakta, G-teks tidak menambah fakta baru). **Isi teks panel MASIH menunggu keputusan Skipper** (salinan baris narasi `panel.teks = "=naskah"` vs deskripsi pendek tersendiri) — kepemilikan tidak berubah di kedua skenario; bila salinan narasi, G-teks hanya memeriksa panjangnya. `klaim_narasi` TETAP berisi klaim shot untuk uji klaim QC (map-timeline §3.11) — bukan teks panel.
- **Metode peta:** semua shot PETA memakai metode **`PETA-V4`** dengan `pengeksekusi: skrip-renderer` (`references/mode-dokumenter.md` §3, tabel metode + aturan 7; dikenali `rencana_cek.py`). `PETA-VEKTOR`/`PETA-GERAK` (= `scripts/peta_gerak.py`, 1920×1080) dan `PETA-SATELIT` tidak dipakai. **Rencana WAJIB membawa `"format": "map-timeline"` di tingkat atas** — tanpa kunci itu `rencana_cek.py` tidak menerapkan pengecualian map-timeline (penolakan PETA-SATELIT tidak aktif).
- **Bidang map-timeline per shot (objek `mt`, menggantikan catatan teks bebas).** Sampai `references/mode-dokumenter.md` §5 + `scripts/rencana_cek.py` mengesahkan dan memeriksanya, tiap shot peta/panel membawa objek `mt` (lint saat ini tidak memeriksanya — diperiksa mata di G3, dan itu dicatat di `catatan_rencana`):
  `"mt": {"event": "<ID direktori>", "ketuk": "panel|peta", "panel": {"judul": "<teks>", "teks": "<teks|=naskah>", "sumber_baris": <nn>, "aset_ref": "<berkas>", "asal": "delacroix-asli|ai-ala-delacroix|kartu-teks", "kredit": "<teks>", "label_ai": true|false, "gerak": {"jenis": "push_in|pull_out|pan_kiri|pan_kanan|pan_atas|pan_bawah|parallax_2L", "skala": [a, b], "fokus": [x, y], "easing": "sine_in_out"}, "reframe": null} | null, "ticker": "APRIL 1204", "rel": {"aktif": "<ID direktori>", "tampil": ["<ID>", …], "warna_wilayah": "W1–W7", "strip_px": 4}, "polity_aktif": ["<polity>"], "border_tampak": ["<polity aktif + tetangga dari garis-v4/indeks.json>"], "k": {"<polity>": 1 | 0.45 | 0}, "m1_m2": "sembunyi|M1|M2", "marker": [{"jenis": "capital|city|battle", "lokasi": "<nama>", "keadaan": "aktif|lampau"}], "sfx_popup": true|false}`
  Ticker wajib mengikuti jendela aktif; legenda hanya memuat entri yang benar-benar digambar di shot itu (map-timeline §4).
- **Dua ketuk = dua shot per event [T, diuji di G-ENGINE].** Shot ketuk-1 (`mt.ketuk: "panel"`) berkelas sesuai gambar panelnya — `ARSIP-STILL` (Delacroix asli), `ILUSTRASI-GENERATE` (AI ala Delacroix, `GEMINI-GENERATE` + `kowalski-browser`), atau `PETA` untuk fallback kartu teks (map-timeline §5 butir 4) — dan dikomposit di atas frame peta. Shot ketuk-2 (`mt.ketuk: "peta"`) berkelas `PETA`, metode `PETA-V4`. Transisi CK3 dicatat di `transisi_ke_berikut` shot ketuk-1: `ck3: garis-dot ke <lokasi> → panel mengecil ±1 dtk → memudar; garis dot memudar <dtk>; marker tetap` — transisi antar-panel crossfade 12 frame (400 ms), panel masuk pada `onset_s + offset_s − 0,20 dtk` (diputuskan Opus 2026-12-08); durasi pudar garis dot tetap ukuran G-ENGINE, jangan dikarang. Usulan Opus (kilasan lokasi, panel berpindah) tidak direncanakan sampai Skipper memutuskan.
- **Anggaran waktu tanpa narasi milik shot list.** Sapuan tahun, momen napas, dan transisi panel dianggarkan di sini; `catatan_rencana` mencatat `durasi_narasi` (dari vo-manifest), `durasi_tanpa_narasi`, dan `durasi_episode` = jumlahnya.

Documentary mode also plans **rhythm and motion** (§3a of
`references/mode-dokumenter.md`): each shot carries `gerak` (diam / kamera /
isi / bangun / parallax) and `peran_ritme` (biasa / hold / montase); maps and
schemas default to being built in step with narration (`bangun`), and static
is legal only with a written reason. PETA-GERAK / SKEMA-GERAK are [T]
(hypotheses, not yet proven in a production that passed G-HUMAN); classes,
devices and lint are proven on St. Helens. (perbaikan C2/A1-A3-A4, 2026-12-03)

Documentary mode also plans **reconstructions** (Rute REKONSTRUKSI in
`references/mode-dokumenter.md`): beats whose event, mechanism, or space
must be rebuilt because no footage of it exists or can be reached are
planned as named reconstruction shots with one of two engines —
PARALLAX-2.5D for flat material (photos/illustrations) or THREEJS-3D for
scenes in space (orbiting camera, acting objects) — with a locked honesty
label and a per-shot `rekonstruksi` spec field. The route is [T]:
capability-proven on short test clips, not yet in a production that
passed G-HUMAN. (rekonstruksi v1, 2026-12-03)

Documentary planning is **tool-aware** (Sadar-alat in
`references/mode-dokumenter.md`): every shot names its concrete execution
method from the chain's real capability inventory (`metode`: FOOTAGE-CARI,
PETA-VEKTOR / PETA-GERAK / PETA-SATELIT, SKEMA-GERAK, PARALLAX-2.5D,
THREEJS-3D, GEMINI-GENERATE, …) and who actually executes it
(`pengeksekusi`) — GEMINI-GENERATE is always executed by Kowalski's
browser hand, never assumed to be runnable by a production agent. A plan
with an unnamed method on any shot is incomplete (lint `tanpa-metode`).
(Owner order, 2026-12-03 21:51)

Documentary mode also binds five **map and schema execution standards**
(Owner decisions, 2026-12-04, from the Peraliya v2 G-HUMAN review; they
continue the same rule set whose items 1–3 live in video-creator §3,
"Uji klaim & disiplin catatan QC"):

4. **SKEMA radius/zona — titik pusat wajib.** Any graphic that shows a
   radius or a zone must mark and label its **centre point** — the anchor
   the geometry refers to. Geometry without a marked centre anchor does
   not pass.
5. **PETA-GERAK / PETA-V4 — zoom order checked on every map shot.** The
   wide → close zoom sequence (region first, then descend to the site)
   is verified on **every** map shot, not only the first map shot of a
   production. A map shot that opens on an in-between framing — regional
   context unreadable, subject not yet readable — is a deviation.
6. **SKEMA — uji baca (the read test).** A procedural schema must pass
   the **read test**: a viewer who sees only the diagram, without the
   narration, can state what it depicts. Every drawn element corresponds
   to a named part of the mechanism; empty or decorative elements = fail.
7. **SKEMA range/comparison charts — staggered labels.** Labels of
   neighbouring values on a range or comparison graphic must be
   staggered (two heights and/or leader lines); colliding labels = not
   deliverable. Honest note: the automated `tabrakan-zona` gate
   currently has a blind spot (OCR merges stacked text into a single
   box), so an **eye check on every data graphic remains mandatory**
   until that gate is fixed.
8. **PETA — satellite base by default (dokumenter masa kini/kontemporer saja).** The satellite base
   (Sentinel-2 cloudless by EOX, CC BY 4.0, its credit line always
   on screen) is the **default base** for location beats and map
   shots. A diagram-vector base is used only when (a) the satellite
   view at the needed zoom is too noisy or unreadable, or (b) the
   shot's content is itself schematic (radius, cross-section,
   diagram) — a schematic overlay may still sit on top of the
   satellite base when it stays readable. Google Maps/Earth tiles
   are **never** used (licence).
   **Sub-rule — satellite contrast for routes.** On a satellite
   base, route lines and motion markers along a route use a
   **striking colour that contrasts against the ground** (bright
   red-orange, with a dark edge/halo where needed) — the route
   must read instantly. Thin white or muted lines over satellite
   texture do not pass.

   **Pengecualian map-timeline:** **DIBALIK untuk episode map-timeline ("World When"):** alas peta adalah peta vektor data Cliopatria v4 yang terkunci (map-timeline L12) — citra satelit modern adalah anakronisme untuk peta 1204 dan **PETA-SATELIT dilarang** di sana (lihat "Documentary mode for map-timeline" di atas).

## Rules that don't bend

- **Story first, prompts second.** A shot list written before any generation
  beats ten brilliant prompts generated in random order.
- **Every shot earns its place.** If removing a shot changes nothing, remove
  it. AI video tempts you to keep generating; editing is the skill.
- **Plan the joins.** Shots don't just sit next to each other. They cut.
  Note the transition or match cut per join in the shot list, or the assembly
  stage inherits a mess.
- **Budget the seconds.** Total runtime divided by shot count is your
  per-shot budget. A 60-second video at 8 seconds a clip is eight shots max.
  Plan eight, not fifteen.
- **Lock assets before generating.** Characters, products, key props get
  registered (`../character-consistency/`) before the first generation, not
  after the third reshoot.
