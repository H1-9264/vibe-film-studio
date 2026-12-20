# Vibe Film Studio · Full Workflow (English guide for coding agents)

> Companion to [`SKILL.md`](SKILL.md) (Chinese). Same pipeline, same files — written in English so any agent or human can run it.
> **What it does**: turns a one-sentence idea into a `"Vibe Knowledge Award"`-style code-animated short film (no voice-over; one line of subtitles at the bottom; the screen acts out each sentence) — plus a cover poster and end credits with references.
> **Core loop**: music first → 7-beat narrative → "Deep-Space Instrument" aesthetics → write `film.js` once → cheap screenshot QA → mix music → poster + delivery.

`<SKILL>` = repo root (`git clone https://github.com/H1-9264/vibe-film-studio.git`, e.g. `~/vibe-film-studio`). Engine, fonts, templates, style library and example are all inside; **no external platform required**.

---

## When to use

- A science / knowledge short film (subtitle-driven, no voice-over)
- Any other code-animation use case: data story, history timeline, product launch, emotional one-liner, tutorial, Chinese-style, vertical short — same skeleton, swap the narrative shell and style (`references/use-cases.md`)
- Cover poster, reference/credit end-card, music-sync plan
- User says: "make an animated explainer with code", "vibe video", "like the Vibe Knowledge Award film", "make a science short"

## Dependencies (clone-and-run; everything bundled)

| Dependency | Where / how | Used for |
|---|---|---|
| **2D engine (bundled)** | `<SKILL>/engine/` (`render.py` `audio.py` `vk.js` `vk-kit.js` `index.html` `fonts/`) | frame rendering, subtitle kit, mixing |
| Python packages | `pip install -r requirements.txt` (playwright Pillow numpy scipy) | rendering / images / music analysis / mixing |
| Browser | system Chrome/Chromium; else `python -m playwright install chromium` (engine auto-falls back) | headless rendering |
| ffmpeg / ffprobe | on PATH | encoding, probing, `apad` |
| Blender 5.x (optional) | on PATH or common install path | 3D plates only (skip for pure 2D) |
| 341-style library (bundled) | `<SKILL>/assets/styles341/` | style picking (offline searchable) |

Health check:
```bash
SKILL=<repo root>
python $SKILL/scripts/preflight.py                                # all ✓ → go
python $SKILL/scripts/new_project.py  <project dir> --world C     # scaffold + 4 templates (plan / storyboard / design / credits)
python $SKILL/scripts/analyze_music.py "<bgm.mp3>" --seg 10        # music report → plan.md §2
python $SKILL/scripts/style_search.py --q 星空 粒子 --limit 12      # pick styles (Chinese keywords work; IDs are universal)
```

---

## The 9-phase pipeline (what to read / do / produce / gate)

Full commands and details: `references/workflow.md` (SOP, Chinese). Phase summary:

### P0 Kick-off (2 min) → `references/workflow.md §P0`
Decide: purpose / duration / 16:9 or vertical / voice-over or subtitle-only / world (`night` = deep-space mechanism films, `flat` = paper-like fables) / 2–4 style IDs (`style_search.py`).
**Gate**: a ≤20-character hook with a reversal ("you think X, actually Y").

### P1 Facts & assets (5–10 min) → `workflow.md §P1`
Find authoritative sources (Nature / Science / PNAS / DOI / NASA / NIST). Build a **fact table** (every number has a source); pick ≤5 hero numbers forming a conversion chain. Fetch **real, hi-res, reusable** photos with `scripts/fetch_wikimedia.py` and log licenses into `assets/CREDITS.md`.
**Gate**: every number sourced; every image licensed.

### P2 Music first (3 min) → `references/music.md`
`scripts/analyze_music.py <file> --seg 10` → copy into `plan.md §2`: energy table (7 segments), accent hits (cut/emphasis points), spectral centroid (brightness), BPM autocorrelation (beat-driven vs breathing), auto segmentation. Film length = music length (+ silent credits tail).
**Gate**: climax lands in the loudest section (usually 50–80% of the track).

### P3 Narrative chain & storyboard (5–10 min) → `references/narrative.md`
7 beats: hook → title → setup → twist 1 → twist 2 → net effect / climax → landing + closing line. Fill `storyboard.md`: per shot `time | subtitle zh/en | what moves on screen | hero words/numbers | sfx`. Subtitle rules: ≤20 CJK chars per line, on screen ≥ chars/5 + 0.8 s, `{word}` gold, `{!word}` rose (≤4 uses).
**Gate**: every subtitle can be paired with a verb; every accent has a landing point.

### P4 Visual design (parallelizable; can be delegated to a sub-agent art director) → `references/aesthetics.md`
Produce `design.md`: 7-color palette with one meaning per color, type roles, camera grammar, per-shot beat-by-beat motion, 2–3 "showstopper" shots, anti-v1 checklist.
**Gate**: one color = one meaning; every shot moves; showstoppers align with music peaks.

### P5 Assets (parallel with P6)
Real photos/textures to `assets/`; 3D plate to a sub-agent "3D artist" (`references/blender.md` + `assets/blender/` reference rig) — **only 1 seamless 4-second looping plate (120 frames / 30 fps / 1080p / black / no text)**.
**Gate**: every asset has a known shot.

### P6 Write `film.js` (in one pass) → `references/engine-cheatsheet.md`
Fixed structure: constants → `T` time table → `SUBS` → `MARKS` → `SHOTS/camAt` (5% push per shot + cut bounce) → `jitter` → plate frame getter (with fallback) → asset preload → private draw helpers (earth/satellite/clock/photoCircle/photoCard) → per-shot `shotN(fr,t)` → `credits` → `VK.film`. Every animation is a pure function of `t`.
**Gate**: no TODOs; `engine/render.py <project> --stills 2.5` runs without errors.

### P7 Screenshot QA loop (3–4 rounds, one contact sheet each) → `references/qa.md`
`python engine/render.py <project> --sheet 2.5 8.5 17.5 30 63 76 89 107 131` → list all issues at once → batch `Edit` → re-check affected frames with `--stills`. Final sweep `--sheet 16`. Note: `--det` is flaky in some environments (fails even on the engine's own example) — ignore it.
**Gate**: no blank frames / overlaps / typos / static-long shots; subtitles readable.

### P8 SFX + final film (5–8 min, background) → `references/music.md §4–5`
`fr.sfx` 5–10 events (nothing jarring in the first 1–2 s); one-shot BGM via `ffmpeg -af "apad=whole_dur=<film length>" audio/bgm_once.wav`; then `--events` → `--jobs 4` → `audio.py --bgm audio/bgm_once.wav -8`; verify with `scripts/check_audio.py`.
**Gate**: `ffprobe` shows 1080p h264+aac and correct duration; tail is silent.

### P9 Delivery + poster → `workflow.md §P9`
Clean plate (temporarily comment out `K.subs` / `K.chapterMark` → `--stills <best frame>` → restore) → `scripts/make_poster.py` for a 1920×1080 cover; deliver `renders/final.mp4` + poster; write `LOG.md`.

---

## Three tracks

| You want | Track |
|---|---|
| **Vibe science short** (default) | Full pipeline above; `world=night`; 7-color Deep-Space palette; ~2 min music; Blender plate for opening + return |
| **Any-other-style code animation** | Same pipeline, but pick a template from `references/use-cases.md`; design with `references/styles-341.md` picks; keep the 2D engine (swap palette/fonts); Blender optional |
| **Poster only / edit one shot / 3D only** | Read only: `aesthetics.md §6` + `workflow.md §P9` (poster); `workflow.md §P7` (edit); `blender.md` (3D) |

---

## Aesthetics in seven laws

1. **One color, one meaning** (gold = answer, ice = mechanism, rose = cost, rose used ≤4 times)
2. **Giant subject** (fill/overflow the frame: Earth diameter ≥1000 px, giant numerals 150–300 px, title 160 px)
3. **Motion in every frame** (5% push-in per shot + 0.13 s cut bounce + screen shake on hits)
4. **Real material beats vector icons** (NASA textures / real photos / Blender plate)
5. **One showstopper per chapter** (SLAM type + white flash + shockwave + shake, on the loudest accent)
6. **Continuous world, no hard cuts** (recurring motif + fades)
7. **Type is the protagonist** (900-weight giant type for quotes/numbers; 390 px bottom scrim behind subtitles)

Details + copyable code: `references/aesthetics.md`.

---

## Save tokens (next time is faster)

- Lock docs first (`plan` / `storyboard` / `design`), then write `film.js` in **one** `Write`; afterwards only small `Edit`s
- QA with `--sheet` (6–10 frames per look); **full-film render ≤ 2 times**; only render after stills pass
- Delegate heavy work to sub-agents (art director / 3D artist / asset scout) so it doesn't eat the main context
- Reuse: `analyze_music.py`, `make_poster.py`, `style_search.py`, `assets/blender/*`, `examples/relativity/film.js`
- Full checklist & anti-patterns: `references/cost-saving.md`

---

## Resource map

```
<SKILL>/
├── SKILL.md / SKILL.en.md         ← entry (9-phase routing, 3 tracks, 7 laws)
├── README.md (+ 7 translations)
├── engine/                        ← bundled 2D engine: render.py audio.py vk.js vk-kit.js index.html fonts/ (OFL)
├── references/                    ← workflow / aesthetics / narrative / use-cases / engine-cheatsheet /
│                                    music / blender / qa / cost-saving / styles-341   (Chinese)
├── scripts/                       ← preflight / new_project / new_film / analyze_music / check_audio /
│                                    style_search / fetch_wikimedia / make_poster
├── assets/                        ← templates/ (plan, storyboard, design, credits) · blender/ · styles341/
└── examples/relativity/           ← real finished film text archive (film.js 592 lines, design.md 724 lines, …)
```

**Reference case**: `examples/relativity/`. When stuck, read how that `film.js` is written.
