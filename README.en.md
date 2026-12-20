# Vibe Film Studio · Full Workflow for Code-Animated Short Films (Open-Source Skill)

[**简体中文**](README.md) · **English** · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

> Turn a one-sentence idea into a **"Vibe Knowledge Award"-style** code-animated short film + cover poster + end credits with references.
> No voice-over: the audience reads one line of subtitles at the bottom while the screen *acts out* every sentence. Works for **science explainers / data stories / history timelines / product launches / emotional one-liners / tutorials / Chinese-style / vertical shorts** — same pipeline, different narrative shell and style.
>
> The methodology comes from a real film: *Relativity · Your Navigation* (139 s science short, 17 shots, 2D engine + Blender 3D hybrid — see [`examples/relativity/`](examples/relativity/)).

**Clone and run — zero platform lock-in**: the rendering engine (with 6 OFL font families), 9 handbooks, 8 scripts, 4 templates, a 341-style prompt library and the example are all inside this repo. Any coding agent that can read `SKILL.md` (Claude Code / Codex / Cursor / WorkBuddy / …) — or you — can make a film with it. (English agent-facing guide: [`SKILL.en.md`](SKILL.en.md).)

---

## ✨ What you get

| You get | What it is |
|---|---|
| **9-phase pipeline** | Kick-off → facts & assets → music first → 7-beat narrative & storyboard → visual design → assets (real photos / Blender Plate) → write `film.js` in one go → screenshot QA → mix → poster & delivery |
| **Aesthetic system "Deep-Space Instrument"** | 7-color palette where each color means one thing; type roles; 5-layer parallax; a 5% push-in on every shot + cut bounce; SLAM giant-type; white flash + shockwave + screen shake; a 12-item "why it feels flat" checklist (with copyable code) |
| **Narrative & subtitle handbook** | 7-beat story chain, a chain of at most 5 hero numbers, hard subtitle rules (≤20 CJK chars per line, on screen ≥ chars/5 + 0.8 s, `{gold}` up to 4 uses) |
| **Bundled 2D engine** `engine/` | `render.py` frame-by-frame renderer + `audio.py` mixer + `vk.js / vk-kit.js` (`VK / fr / VKit` API) + fonts. Cheat sheet & gotchas in `references/engine-cheatsheet.md` |
| **Music-first analysis** | One command prints: 7 energy segments / accent hits / spectral centroid / BPM type (beat-driven vs breathing) / auto segmentation. How to land the climax on the loudest bar; one-shot BGM via `apad` so it never loops |
| **Blender 3D pipeline** | Only 1 seamless 4-second looping Plate (1920×1080 / 30 fps / 120 frames / pure black / no text / no bloom); seven Blender 5.3 pitfalls; how to drop it into `film.js` with fallback; sub-agent brief template |
| **QA protocol** | One contact sheet shows 6–10 frames; list every issue before batch-fixing; `ffprobe` / `check_audio.py` verify specs & tail silence; which "failures" are just environment flakiness |
| **341-style code-animation prompt library** | Bundled offline library (A–G with reference implementations / M motion styles / K cartoon / Z Chinese style / H layouts / L / V / X / R / O 98 Oscar films) with a search script and curated picks by use case |
| **8 film templates** | Science, data, timeline, product launch, quote MV, tutorial, Chinese-style, vertical shorts — each with narrative shell / duration / palette / style / engine parts |
| **8 scripts** | Preflight / new project / music analysis / audio QA / style search / Wikimedia fetch with license log / poster layout / film skeleton |
| **Token-saving playbook** | Docs first, write `film.js` in one shot, render the full film at most twice, delegate heavy work to sub-agents, anti-pattern list |

---

## 🚀 Install (clone and run — no skill platform required)

Requirements: **Python 3.9+, ffmpeg, Chrome or Chromium**. macOS / Linux / Windows all work.

```bash
git clone https://github.com/H1-9264/vibe-film-studio.git
cd vibe-film-studio
pip install -r requirements.txt          # playwright Pillow numpy scipy
# Browser: a system Chrome/Chromium is enough; otherwise install Playwright's Chromium:
#   python -m playwright install chromium
# ffmpeg: Windows `winget install Gyan.FFmpeg` ｜ macOS `brew install ffmpeg` ｜ Linux `sudo apt install ffmpeg`

python scripts/preflight.py              # 5-second health check: all ✓ → start making films
```

`preflight.py` checks every dependency and prints the fix command: Python, playwright/Pillow/numpy/scipy, ffmpeg/ffprobe, browser, bundled `engine/` + fonts, Blender (optional), the 341-style library and script integrity.
At render time `engine/render.py` tries system Chrome first and falls back to Playwright's Chromium automatically; force one with `FILM_BROWSER=chrome|chromium`.

> **Optional**: if you happen to be on WorkBuddy, you may drop the repo into `~/.workbuddy/skills/vibe-film-studio` and use it as a skill; it runs standalone just fine without that.

---

## ⚡ Quick start

```bash
SK=.                                   # or SK=/path/to/vibe-film-studio (repo root)

python $SK/scripts/preflight.py                                  # health check
python $SK/scripts/new_project.py  ~/films/my-film --world C     # scaffold: index.html + film.js skeleton + plan.md / storyboard.md / design.md / credits.md
python $SK/scripts/style_search.py --q night sky particles --limit 12   # pick 2–4 styles from the 341-style library
python $SK/scripts/analyze_music.py "my-bgm.mp3" --seg 10        # music report (duration / energy / accents / BPM)
python $SK/scripts/fetch_wikimedia.py search "GPS satellite"     # find real reusable photos (with license log)
```

Then follow phases P0–P9 in [`SKILL.md`](SKILL.md) (or the English [`SKILL.en.md`](SKILL.en.md)). Each phase tells you which handbook to read, which gate to pass and which command to run.
**Any coding agent can pick it up**: point it at the repo and say "Read SKILL.md, make a 2-minute science explainer about XX following the vibe-film-studio workflow; here is the music file."

Render cheat sheet (`$SK` = repo root):

```bash
python $SK/engine/render.py ~/films/my-film --sheet 16          # 16-frame contact sheet (QA)
python $SK/engine/render.py ~/films/my-film --jobs 4            # full film in 4 parallel jobs → renders/raw.mp4
python $SK/engine/render.py ~/films/my-film --events            # export SFX event table
python $SK/engine/audio.py  ~/films/my-film --bgm bgm_once.wav -8   # mix music + SFX → renders/final.mp4
```

---

## 📁 Repository layout

```
vibe-film-studio/
├── SKILL.md / SKILL.en.md         ← entry point (9-phase routing + 3 tracks + 7 aesthetic laws)
├── README.md                      ← this file (简体中文) + README.{en,zh-TW,ja,ko,es,fr,de}.md
├── LICENSE / requirements.txt
├── engine/                        ← bundled 2D engine (clone and run, no external skill needed)
│   ├── render.py                  frame-by-frame seek → screenshot → ffmpeg; --stills/--sheet/--motion/--clip/--jobs/--events/--serve
│   ├── audio.py                   SFX events + music mixdown
│   ├── vk.js / vk-kit.js          Canvas 2D engine API (VK / fr / VKit)
│   ├── index.html                 new-project template
│   ├── fonts/                     6 font families (Noto SC / Lora / JetBrains Mono / Cormorant / Courier Prime, OFL)
│   └── PROVENANCE.md / LICENSE    origin & license (MIT vibe-knowledge-film, inlined + cross-platform browser fallback)
├── references/
│   ├── workflow.md                ← 9-phase SOP: commands / outputs / gates / rework table
│   ├── aesthetics.md              ← Deep-Space Instrument: palette / type / camera / SLAM / anti-v1 list + code
│   ├── narrative.md               ← 7-beat story / number chain / subtitle rules / facts & sources
│   ├── use-cases.md               ← 8 film templates (science/data/timeline/product/quote/tutorial/Chinese-style/vertical)
│   ├── engine-cheatsheet.md       ← engine API (VK / fr / VKit) + pitfalls + minimal template
│   ├── music.md                   ← music analysis / alignment / commercial-safe sources / mixing / one-shot BGM
│   ├── blender.md                 ← Plate spec / commands / Blender 5.3 pitfalls / integration / sub-agent brief
│   ├── qa.md                      ← QA cadence / checklist / issue → fix / spec verification
│   ├── cost-saving.md             ← token & time budget playbook (render budget, anti-patterns)
│   └── styles-341.md              ← 341-style library: categories / search / curated picks / integration / license
├── scripts/
│   ├── preflight.py               ← health check (deps / engine / fonts / browser / Blender / style library)
│   ├── new_project.py             ← one-command scaffold (calls new_film.py + folders + 4 templates)
│   ├── new_film.py                ← generates index.html + film.js skeleton (C Night / B Fable)
│   ├── analyze_music.py           ← music: energy table / accents / centroid / BPM / auto segmentation
│   ├── check_audio.py             ← per-second loudness (verify music stop point, tail silence)
│   ├── style_search.py            ← search the 341-style library (--q/--cat/--show/--random)
│   ├── fetch_wikimedia.py         ← Wikimedia Commons search / download / license log
│   └── make_poster.py             ← 1920×1080 cover layout (gold gradient title + hook + credits)
├── assets/
│   ├── templates/                 ← plan / storyboard / design / credits fill-in templates
│   ├── blender/                   ← battle-tested Blender scene library: plate_lib.py / blender_plates.py / make_earth_grade.py
│   └── styles341/                 ← 341 style prompts (md + 193 stills + offline picker + licenses)
└── examples/
    └── relativity/                ← real film "Relativity · Your Navigation": film.js / design.md / plan.md / storyboard.md / overview.md
```

> Note: the reference handbooks under `references/` are written in Chinese (the working language of this workflow). The English [`SKILL.en.md`](SKILL.en.md) covers the whole workflow and points to the same files.

---

## 🎬 Example: how a 139-second science short was made

`examples/relativity/` holds the full text archive of *Relativity · Your Navigation* (finished film: 139 s, 1080p):

- **Topic**: why GPS cannot work without relativity — satellite clocks run 7 μs/day slow (special relativity) and 45 μs/day fast (general relativity) → net +38 μs → × c ≈ 11 km/day drift → engineers slow the clock by 4.57 mHz
- **Music**: "Ambient Cinematic" (NastelBom, Pixabay) 133.3 s; analysed into 7 segments; the loudest 70–105 s lands exactly on "38 microseconds × speed of light = 11 km/day"
- **Visuals**: Deep-Space Instrument 7-color palette; giant Earth textured with NASA Apollo 17 "Blue Marble"; SLAM type + white flash + shockwave + screen shake; real photos of Einstein (1921), a GPS satellite and the NIST-F2 atomic clock
- **3D**: one 4-second seamless looping Blender 5.3 + OptiX Plate (120 frames) used for the opening and the closing quote
- **Credits**: 4 references (incl. Ashby 2003, DOI 10.12942/lrr-2003-1) + 4 image credits + music credit + "illustrative, not to scale"
- **Artifacts**: `film.js` (592 lines), `design.md` (724-line design doc), `plan.md`, `storyboard.md`, `overview.md` (fact sheet)

---

## 🎨 About the 341-style library & its license

- `assets/styles341/` comes from the open collection *Code Animation · 341 Style Prompts* (double-click `风格挑选.html` for an offline picker; the UI text is Chinese).
- Use it via `python scripts/style_search.py --q <words>` or `--show A3` to read a full prompt + reference implementation; curated picks by use case are in `references/styles-341.md`.
- **License**: the curated parts are free to use and free to forward; **reselling as courses / paid skills / paid products is prohibited**. Portions from open-source projects (L / V / X categories) keep their own licenses — see `assets/styles341/许可与来源.md` and `assets/styles341/第三方许可/`.
- The library is shared here for free only; keep the license files if you redistribute.

## License

- Original parts of this repo (SKILL docs, scripts, templates, blender scene library, example code/docs): **MIT**, see [`LICENSE`](LICENSE).
- `engine/`: MIT (derived from vibe-knowledge-film) — see `engine/LICENSE`; `engine/fonts/` is SIL OFL, see `fonts/OFL-*.txt`.
- `assets/styles341/`: under its own license (above), not MIT.

## Credits

- 2D rendering engine: `vibe-knowledge-film` (MIT, bundled in `engine/`)
- Inspiration: `vibe-knowledge-open` (open-source Vibe Knowledge Award), `bang-motion` (anti-PPT motion method)
- Assets: NASA (Apollo 17 Blue Marble), Wikimedia Commons, NIST (public domain / CC, credited in the film)
- Style library authors & open-source projects: see `assets/styles341/许可与来源.md`
