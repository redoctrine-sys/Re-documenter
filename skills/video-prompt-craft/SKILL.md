---
name: video-prompt-craft
description: Write text-to-video and image-to-video prompts that hold up in real generation. Shot-brief grammar, JSON prompting, negative prompts, and failure-mode hardening. Use when drafting, reviewing, or fixing a video generation prompt for any model.
---

# Video Prompt Craft

Most bad AI video comes from bad prompts, not bad models. The usual failure is
vagueness: "a beautiful cinematic shot of a woman walking in Paris." That
sentence asks the model to invent the shot, the walk, the light, and the city.
It will invent all of them differently every time.

This skill teaches one habit: **say what the camera sees, beat by beat, and say
what it must not do.** Everything else is commentary.

## The workflow

1. **Brief it.** Write the prompt in the shot-brief grammar
   (`references/prompt-grammar.md`). Eight slots, no more. If a slot is empty,
   that's a decision you're handing to the model. Do it on purpose or fill it.
   For image-to-video, subtract instead: `references/i2v-prompting.md`.
2. **Consider JSON.** For pipelines, revisions, or multi-shot work, write the
   brief as JSON instead of prose (`references/json-prompting.md`). Same
   information, but diffable and harder to silently change between drafts.
3. **Harden it.** Add the negative prompt (`references/negative-prompts.md`)
   and walk the failure-mode list (`references/failure-modes.md`). Restrictions
   are cheap; reshoots are not.
4. **Adapt it.** Run the finished prompt through the target model's adapter
   (`../model-adapters/SKILL.md`). The grammar is universal; every model has
   quirks.

## Rules that don't bend

- **Concrete verbs beat adjectives.** "She strides" beats "she walks
  beautifully." "Rain hammers the awning" beats "a moody rainy atmosphere."
- **Counts and positions are load-bearing.** "Three seagulls, left to right"
  beats "some birds." Models drop or multiply anything you don't pin down.
- **One variable at a time.** When a result is wrong, change one slot and
  regenerate. Changing three things teaches you nothing.
- **Reuse character descriptions verbatim.** Paraphrasing a face between shots
  is how you get two different people. Copy-paste, don't rewrite. (Full
  discipline: `../character-consistency/SKILL.md`.)
- **Time the beats.** A 10-second clip needs its action budgeted in seconds,
  not vibes. If you can't split the action into timed chunks, the prompt isn't
  ready.

## Map-timeline ("World When") panel stills — MENGIKAT (2026-12-08)

When the brief is for a map-timeline episode panel still (skill
`map-timeline`), the style lens is **locked**, not a creative choice. (If anything here differs from map-timeline, map-timeline wins.)

- **One style per episode: original Delacroix paintings + AI stills in the manner of Delacroix** (Romantic oil painting, warm ochre/gold palette). Write the style into the brief's Setting/Preserve slots verbatim for every panel still, so the style cannot drift shot to shot. **Never** substitute another painting style, a modern photograph, or a photorealistic look for a panel image — a period manuscript/miniature whose style does not match is not a panel image either (it is a data artifact, or a visual reference for the AI still — never the panel itself).
- **Never show the face of Maimonides or Fibonacci — or of any real person without a contemporary portrait** (locked prohibition, map-timeline L6; decided by Skipper 2026-12-08). Figures, when needed, are shown **from behind, from a distance, or as a silhouette — never a visible face.** Write it into the brief explicitly, e.g. `Avoid: visible face, front-facing portrait, facial features of [name]`.
- **Fact-check is part of the brief.** Costume, architecture, objects, and atmosphere must match the period and region of the event, checked against the fact sheet; an anachronism fails the still. Put the period/region facts in the brief, and put anything the image must NOT claim in `Avoid:` (e.g. `Avoid: modern clothing, modern architecture, ...`).
- **Anti-anachronism in the prompt — MANDATORY (Skipper's rule 2026-12-08).** Every prompt MUST state the period (year) + region explicitly and carry an explicit anti-anachronism ban: no objects, vehicles, clothing, materials, or technology from after that year (e.g. no electricity, engines, modern glass, plastic, printed text — no electric motor in the age of Constantinople). The prompt's setting facts come from the visual reference sheet / fact sheet — NEVER from the model's guess. A still containing an anachronistic object = **FAIL**, not a note (fact-check in `nano-banana-artwork`, map-timeline §3.8). Mandatory sentence (EN): "Depict [region] in [year] exactly as specified below. Do NOT include any object, vehicle, clothing, material, or technology from after [year] — no electricity, engines, modern glass, plastic, or printed text."
- **Label.** Every generated still is labelled **"AI generated"** on screen (map-timeline L6) — the label is composited in assembly, but the brief must note `label_layar: AI generated` so the shot plan carries it.
- **No designed characters.** The map-timeline pilot has no designed characters (map-timeline L6) — do not invent a recurring character description for panel stills; the "reuse verbatim" rule above applies to the *style lens*, not to a person.
- **Footage is not required.** A still is enough; do not write a brief that demands footage or motion where a still panel is the plan (map-timeline L7).
- **Panel stills are stills, not shots.** Drop the Duration, Camera-movement, Beats and Audio slots; write `Single still frame.` instead. **Aspect = the panel's image area, not 16:9:** the image sits left in an 830×467 panel split image:info = 2:1, i.e. ≈553×467 px (≈1.18:1, before border/padding — measure the v6.4 mockup). Generate at the nearest ratio the model supports and frame the subject inside the central area so the crop loses nothing that carries the claim.
- **Stills are made for Ken Burns (decided by Opus 2026-12-08).** Generate at **4:3 or 5:4**, short side minimum **960 px (4:3) / 1,024 px (5:4)**; keep the main subject off the edges — leave a **±15 % safe margin** for pan and crop. The engine applies slow Ken Burns (zoom 0.3–0.6 %/s, total scale 1.04–1.10, pan max 6 % of slot width, sine in-out easing, two consecutive panels must differ in motion type; a panel shown >24 s must cut to a 1.4–1.6× detail crop of the same still). ±12–15 anchor panels (max 1 per segment) use two-layer parallax: background plate (the still with the figure edited out) + foreground cutout with alpha, each layer at least 1.25× the slot size linearly. Original artifacts are never parallaxed. **Diputuskan Skipper 2026-12-08 (naikkan sisi pendek):** lantai lebar ≥1.280 px dipertahankan.
- **Canonical style text.** The Delacroix lens is one text block stored in `produksi-<slug>/gaya-panel.md`, fixed at the style proof (story-and-shots, map-timeline override of ILUSTRASI rule 1). Copy it verbatim; never paraphrase it per brief.
- **Style from Delacroix, content from the fact sheet.** The lens governs brushwork, palette, light and composition only. Costume, arms, architecture, landscape and people come from the fact sheet for that period and region — not from Delacroix's 19th-century Orientalist imagination. Add to `Avoid:` for non-European events: `19th-century Orientalist costume and props, generic "exotic" décor`.
- **No text in the image.** Always include in `Avoid:` `signature, artist's signature, inscription, lettering, caption, watermark, frame`. A generated still that carries a "Delacroix" signature is a false attribution and fails.

## When this skill is not enough

- Camera language (angles, moves, lenses): `../cinematic-direction/SKILL.md`
- Multi-shot structure, storyboards, review gates: `../story-and-shots/SKILL.md`
- Dialogue, voiceover, subtitles, mixing: `../dialogue-and-audio/SKILL.md`
- Stitching clips and exporting: `../assembly-and-delivery/SKILL.md`
- Checking the result: `../video-qa/SKILL.md`
