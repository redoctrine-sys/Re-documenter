---
name: video-qa
description: "Review AI-generated clips like a QC department: per-shot checklists, frame evidence, continuity across joins, and honest verdicts. Use when deciding whether a clip ships, gets fixed, or gets cut."
---

# Video QA

Every AI clip gets reviewed before it ships. Not watched, but reviewed: against
its brief, frame by frame where it matters, with a written verdict. The
review is short, but it's written down, because "looked fine" is how bad
shots survive into the final cut.

## The workflow

1. **Check against the brief.** The shot-brief is the spec
   (`references/qa-checklist.md`). The clip either does its story job or it
   doesn't. Everything else is secondary. Name failures from the taxonomy
   (`references/failure-taxonomy.md`) so each defect maps to its fix. For
   map-timeline (World When), the brief is `shot_plan.json` + map-timeline
   §0/§4 (layout v6.4, peta v4). Where a shot-plan row conflicts with
   §0/§4 (e.g. "full-screen", timeline left, thumbnails), §0/§4 wins and
   the row is reported as a stale-plan defect. Do not pass a shot because
   it matches a stale row.
2. **Pull frame evidence.** Contact sheets at clip boundaries and key beats
   (`references/frame-evidence.md`, `scripts/contact_sheet.py`). For volume,
   run the embedding triage first (`references/automated-identity-qa.md`,
   `scripts/identity_score.py`). Humans review the failures plus a sample
   of passes. Eyes miss drift that stills catch.
3. **Check the joins.** Continuity across every cut
   (`references/continuity.md`): geography, light, wardrobe, screen
   direction.
4. **Write the verdict.** Ship, fix (with the one variable to change), or
   cut. No fourth option, no "maybe it'll work in the edit."

## Rules that don't bend

- **The brief is the spec.** "It's a nice clip" is not a pass. Does it do
  what the shot list row says? That's the only question.
- **Check the tails.** AI clips degrade toward their ends. The last two
  seconds get the hardest look, not the first two.
- **One variable per fix.** A failed clip goes back with exactly one slot
  changed. Two failures with two different changes teach you nothing.
- **Two strikes, then replan.** If a clip fails twice, the problem is the
  shot, not the prompt: simplify it, shorten it, switch to image-to-video,
  or cut it.
- **Map-timeline G4 = notes only.** At QC v1 (map-timeline §3.11 G4) the
  verdict "fix" or "cut" is written into the revision notes. Nothing is
  regenerated or re-rendered until Skipper reviews v1 at G5. The
  fix-and-regenerate loop above applies only to pre-assembly asset review.
- **Write it down.** Clip ID, verdict, what was wrong, what changed. This log
  becomes your project's failure-mode list. The most valuable document you
  own by the end.
- **A note is not a pass.** A defect written in the QC notes is a FAIL until
  fixed — or the user accepts it explicitly, recorded as a user decision,
  not as a QC pass (map-timeline §3.11). Never write a defect down and then
  mark the clip SHIP.

## QC map-timeline (World When)

Per-shot checklist on top of the workflow above, for map-timeline episodes
(map-timeline §3.11 G4; layout v6.4, peta v4). Each item is a FAIL, not a
note, when it misses.

- **Claim test (per shot).** One claim sentence per shot, from narration +
  shot intent (video-creator §3). Unproven claim or internally implausible
  frame = FAIL.
  Write the sentences to one file in the project (one row per shot id) so
  the other two QC layers check against the same claims.
- **Joos retention lens** (map-timeline §3.11,
  `map-timeline/references/lensa-retensi-joos.md`) is part of G4 and must
  appear in the G4 report. Owner: UNCLEAR until Skipper assigns.
- **Panel–timeline–narration sync.** Panel text = a narration line from the
  locked script OR a sourced quote with on-screen attribution (invented
  quotes = FAIL); the rail's pinned-bottom active event and the narration
  show the same event at the same time.
- **Layout v6.4.** Rail on the RIGHT, 224 px, full height; active event
  pinned bottom; no future events in the rail; CK panel 830×467 (image left
  + info right 2:1); subtitle band 97 px edge-to-edge cut at the rail;
  ticker top-left following the active window; legend below the rail with
  saturated-color symbols; Alegreya fonts. Full-screen panels and
  timeline-left are FAILs, not variants.
- **Map v4.** Base map shows NO polity borders (borders only for the active
  polity + its direct neighbors); 7 event regions in 7 different bold
  colors; M1/M2 hidden by default; sea = uncolored paper; no piano-key
  frame, no globe edge line.
- **Panel images.** One style only (original Delacroix + Delacroix-style
  AI); a different image per event; generated images labeled
  "AI generated" on screen; no alternating original-painting styles.
- **Panel text vs footer.** Panel text must not overlap the footer/subtitle
  band. Event colors need NO legend entry (decided by Skipper 2026-12-08):
  colors clarify borders, not a country legend; each colored region must
  carry its small polity-name label directly on the map (map-timeline §4) —
  a colored region without its name label = FAIL.
- **Markers.** Event marker stays at its location after the panel fades;
  marker fill colors match the legend.
- **Sync sampling plan (mandatory).** For every event change, pull 4
  frames: (1) the moment the rail shifts; (2) panel fully open;
  (3) end of the panel shrink/fade; (4) mid-point of the narration line
  that names the event. In all four, the panel title, the rail's
  pinned-bottom event, the ticker date and the subtitle must refer to the
  same event. Record the timestamps. Allowed offset (diputuskan Opus
  2026-12-08): panel↔rel↔ticker **0 frame** (satu cue yang sama — bila
  tidak sama = GAGAL keras); awal transisi visual ↔ onset suara baris
  jangkar target **−0,20 dtk** (diterima −0,40 s.d. +0,10 s — di luar itu
  GAGAL keras); visual ↔ kata kunci event (bila `offset_s` dipakai)
  ±0,5 dtk = peringatan. Panel masuk pada `onset_s + offset_s − 0,20
  dtk`, crossfade 400 ms, ditahan min 6 dtk. Report the measured offset
  in seconds and do not round it to a pass.
- **Map state over time.** Active region full colour; past regions diluted
  (k = 0.45); future-event regions NOT coloured (plain land). Borders only
  for the active polity + direct neighbours, and gone once the event is
  past.
- **Rail content.** Rail shows 10–20 events once filled (never sparse
  after ±4 min); no future events. Rail starts from 1 line and fills
  gradually — a sparse rail in the first minutes is correct, not a
  defect (future events hidden, decided by Opus 2026-12-08).
- **Legend honesty.** No legend entry for a symbol that is not drawn.
  Approximate borders are dashed orange matching the legend.
- **Labels vs rail.** No map label inside or touching the 224 px rail
  zone, especially at pull-backs (v4 defect "Adrianople").
- **Panel credit line.** Original paintings carry painter + year
  (e.g. Delacroix, 1840) in the panel credit line; generated stills carry
  "AI generated".
- **Reference warning.** `proyek-pilot/peta/tes-90-detik-v4.mp4` is NOT the
  locked map v4 / layout v6.4. Never compare against it.
- Verdict per shot: ship / fix (one variable) / cut — same as above. The
  marker-shrink rule for past events (Opus proposal, not yet decided by
  Skipper) is NOT a gate; do not fail a shot on it.
