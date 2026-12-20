# Vibe Film Studio · Kompletter Workflow für code-animierte Kurzfilme (Open-Source-Skill)

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · **Deutsch**

> Verwandle eine Ein-Satz-Idee in einen **code-animierten Kurzfilm im „Vibe Knowledge Award“-Stil** + Cover-Poster + Abspann mit Quellen.
> Ohne Sprecher: Das Publikum liest eine Untertitelzeile unten, während der Bildschirm jeden Satz *vorspielt*. Geeignet für **Wissenschafts-Erklärer / Datenstories / historische Zeitleisten / Produkt-Launches / emotionale Einzeiler / Tutorials / chinesische Optik / vertikale Shorts** — dieselbe Pipeline, nur Erzählhülle und Stil wechseln.
>
> Die Methode stammt aus einem echten Film: *Relativität · Deine Navigation* (139 s Wissenschafts-Kurzfilm, 17 Einstellungen, 2D-Engine + Blender 3D — siehe [`examples/relativity/`](examples/relativity/)).

**Klonen und loslegen – ohne Plattformbindung**: Render-Engine (mit 6 OFL-Schriftfamilien), 9 Handbücher, 8 Skripte, 4 Vorlagen, eine Bibliothek mit 341 Stil-Prompts und das Beispiel liegen alle in diesem Repository. Jeder Coding-Agent, der `SKILL.md` lesen kann (Claude Code / Codex / Cursor / WorkBuddy / …) – oder du selbst – kann damit einen Film machen. (Englischer Agenten-Leitfaden: [`SKILL.en.md`](SKILL.en.md).)

---

## ✨ Was du bekommst

| Du bekommst | Inhalt |
|---|---|
| **9-Phasen-Pipeline** | Kick-off → Fakten & Material → Musik zuerst → 7-Takt-Erzählung & Storyboard → Visual Design → Material (echte Fotos / Blender Plate) → `film.js` in einem Zug schreiben → Screenshot-QA → Mix → Poster & Lieferung |
| **Ästhetik-System „Deep-Space-Instrument“** | 7-Farben-Palette, jede Farbe mit genau einer Bedeutung; Typo-Rollen; 5-Schichten-Parallaxe; 5 % Push-in pro Einstellung + Schnitt-Bounce; SLAM-Riesentypo; Weißblitz + Schockwelle + Bildschirmwackeln; 12-Punkte-Liste „warum wirkt es flach“ (mit kopierbarem Code) |
| **Erzähl- & Untertitel-Handbuch** | 7-Takt-Kette, Kette aus höchstens 5 Heldenzahlen, harte Untertitelregeln (≤20 Zeichen pro Zeile, auf dem Schirm ≥ Zeichen/5 + 0,8 s, `{Gold}` bis 4-mal) |
| **Mitgelieferte 2D-Engine** `engine/` | `render.py` Frame-für-Frame-Renderer + `audio.py` Mixer + `vk.js / vk-kit.js` (`VK / fr / VKit` API) + Schriften. Spickzettel & Fallen in `references/engine-cheatsheet.md` |
| **Musik-zuerst-Analyse** | Ein Befehl liefert: 7 Energie-Segmente / Akzent-Treffer / Spektraler Schwerpunkt / BPM-Typ (Beat-getrieben vs. atmend) / Auto-Segmentierung. Wie der Höhepunkt auf den lautesten Takt fällt; Einmal-BGM per `apad`, damit sie nie loopt |
| **Blender-3D-Pipeline** | Nur 1 nahtloser 4-Sekunden-Loop-Plate (1920×1080 / 30 fps / 120 Frames / reines Schwarz / kein Text / kein Bloom); sieben Blender-5.3-Fallen; Einbau in `film.js` mit Fallback; Briefing-Vorlage für Sub-Agenten |
| **QA-Protokoll** | Ein Kontaktbogen zeigt 6–10 Frames; erst alle Probleme sammeln, dann in einem Rutsch beheben; `ffprobe` / `check_audio.py` prüfen Spezifikation und Stille am Ende; welche „Fehlschläge“ nur Umgebungs-Flakiness sind |
| **341-Stil-Prompt-Bibliothek** | Mitgeliefert offline (A–G mit Referenz-Implementierung / M Bewegungsstile / K Cartoon / Z chinesische Optik / H Layouts / L / V / X / R / O 98 Oscar-Filme) mit Suchskript und kuratierten Empfehlungen nach Anwendungsfall |
| **8 Film-Vorlagen** | Wissenschaft, Daten, Zeitleiste, Produkt-Launch, Zitat-MV, Tutorial, chinesische Optik, vertikale Shorts — jeweils mit Erzählhülle / Dauer / Palette / Stil / Engine-Bausteinen |
| **8 Skripte** | Vorab-Check / neues Projekt / Musikanalyse / Audio-QA / Stilsuche / Wikimedia-Abruf mit Lizenzprotokoll / Poster-Layout / Film-Skelett |
| **Token-Spar-Playbook** | Erst Dokumente, `film.js` in einem Schuss, ganzen Film höchstens zweimal rendern, schwere Arbeit an Sub-Agenten, Anti-Pattern-Liste |

---

## 🚀 Installation (klonen und loslegen — keine Skill-Plattform nötig)

Voraussetzungen: **Python 3.9+, ffmpeg, Chrome oder Chromium**. macOS / Linux / Windows.

```bash
git clone https://github.com/H1-9264/vibe-film-studio.git
cd vibe-film-studio
pip install -r requirements.txt          # playwright Pillow numpy scipy
# Browser: System-Chrome/Chromium genügt; sonst Playwright-Chromium installieren:
#   python -m playwright install chromium
# ffmpeg: Windows `winget install Gyan.FFmpeg` ｜ macOS `brew install ffmpeg` ｜ Linux `sudo apt install ffmpeg`

python scripts/preflight.py              # 5-Sekunden-Check: alles ✓ → los geht's
```

`preflight.py` prüft jede Abhängigkeit und nennt den Fix-Befehl: Python, playwright/Pillow/numpy/scipy, ffmpeg/ffprobe, Browser, mitgeliefertes `engine/` + Schriften, Blender (optional), die 341-Stil-Bibliothek und die Vollständigkeit der Skripte.
Beim Rendern versucht `engine/render.py` zuerst System-Chrome und fällt automatisch auf Playwright-Chromium zurück; erzwingbar mit `FILM_BROWSER=chrome|chromium`.

> **Optional**: Wenn du WorkBuddy nutzt, kannst du das Repo nach `~/.workbuddy/skills/vibe-film-studio` legen und als Skill verwenden; eigenständig läuft es auch ohne.

---

## ⚡ Schnellstart

```bash
SK=.                                   # oder SK=/pfad/zu/vibe-film-studio (Repo-Wurzel)

python $SK/scripts/preflight.py                                  # Vorab-Check
python $SK/scripts/new_project.py  ~/films/my-film --world C     # Projekt anlegen: index.html + film.js-Skelett + plan.md / storyboard.md / design.md / credits.md
python $SK/scripts/style_search.py --q 星空 粒子 --limit 12      # 2–4 Stile aus der 341-Stil-Bibliothek wählen
python $SK/scripts/analyze_music.py "my-bgm.mp3" --seg 10        # Musikanalyse (Dauer / Energie / Akzente / BPM)
python $SK/scripts/fetch_wikimedia.py search "GPS satellite"     # echte, wiederverwendbare Fotos suchen (mit Lizenzprotokoll)
```

Dann folge den Phasen P0–P9 in [`SKILL.md`](SKILL.md) (oder dem englischen [`SKILL.en.md`](SKILL.en.md)). Jede Phase nennt das zu lesende Handbuch, das Gate und die Befehle.
**Jeder Coding-Agent kann übernehmen**: Zeig ihm das Repo und sag „Lies SKILL.md und mach nach dem vibe-film-studio-Workflow einen 2-Minuten-Erklärfilm über XX; die Musik ist diese Datei“.

Render-Spickzettel (`$SK` = Repo-Wurzel):

```bash
python $SK/engine/render.py ~/films/my-film --sheet 16          # 16-Frame-Kontaktbogen (QA)
python $SK/engine/render.py ~/films/my-film --jobs 4            # ganzer Film in 4 parallelen Prozessen → renders/raw.mp4
python $SK/engine/render.py ~/films/my-film --events            # SFX-Ereignistabelle exportieren
python $SK/engine/audio.py  ~/films/my-film --bgm bgm_once.wav -8   # Musik + SFX mischen → renders/final.mp4
```

---

## 📁 Repository-Struktur

```
vibe-film-studio/
├── SKILL.md / SKILL.en.md         ← Einstieg (9-Phasen-Routing + 3 Spuren + 7 Ästhetik-Gesetze)
├── README.md                      ← diese Datei (简体中文) + README.{en,zh-TW,ja,ko,es,fr,de}.md
├── LICENSE / requirements.txt
├── engine/                        ← mitgelieferte 2D-Engine (klonen und starten, kein externer Skill nötig)
│   ├── render.py                  Frame-für-Frame-Seek → Screenshot → ffmpeg; --stills/--sheet/--motion/--clip/--jobs/--events/--serve
│   ├── audio.py                   SFX-Ereignisse + Musikmix
│   ├── vk.js / vk-kit.js          Canvas-2D-Engine-API (VK / fr / VKit)
│   ├── index.html                 Vorlage für neue Projekte
│   ├── fonts/                     6 Schriftfamilien (Noto SC / Lora / JetBrains Mono / Cormorant / Courier Prime, OFL)
│   └── PROVENANCE.md / LICENSE    Herkunft & Lizenz (MIT vibe-knowledge-film, eingebunden + plattformübergreifender Browser-Fallback)
├── references/
│   ├── workflow.md                ← 9-Phasen-SOP: Befehle / Ergebnisse / Gates / Rework-Tabelle
│   ├── aesthetics.md              ← Deep-Space-Instrument: Palette / Typo / Kamera / SLAM / Anti-v1-Liste + Code
│   ├── narrative.md               ← 7-Takt-Erzählung / Zahlenkette / Untertitelregeln / Fakten & Quellen
│   ├── use-cases.md               ← 8 Film-Vorlagen
│   ├── engine-cheatsheet.md       ← Engine-API (VK / fr / VKit) + Fallen + Minimalvorlage
│   ├── music.md                   ← Musikanalyse / Ausrichtung / frei nutzbare Quellen / Mix / Einmal-BGM
│   ├── blender.md                 ← Plate-Spezifikation / Befehle / Blender-5.3-Fallen / Einbau / Sub-Agent-Briefing
│   ├── qa.md                      ← QA-Rhythmus / Checkliste / Problem → Fix / Spezifikationsprüfung
│   ├── cost-saving.md             ← Token- & Zeitbudget (Render-Budget, Anti-Patterns)
│   └── styles-341.md              ← 341-Stil-Bibliothek: Kategorien / Suche / kuratierte Auswahl / Einbau / Lizenz
├── scripts/
│   ├── preflight.py               ← Vorab-Check (Abhängigkeiten / Engine / Schriften / Browser / Blender / Stile)
│   ├── new_project.py             ← Projekt in einem Befehl (new_film.py + Ordner + 4 Vorlagen)
│   ├── new_film.py                ← erzeugt index.html + film.js-Skelett (C Nacht / B Fabel)
│   ├── analyze_music.py           ← Musik: Energietabelle / Akzente / Schwerpunkt / BPM / Auto-Segmentierung
│   ├── check_audio.py             ← Lautheit pro Sekunde (Musik-Stopp, Stille am Ende prüfen)
│   ├── style_search.py            ← Suche in der 341-Stil-Bibliothek (--q/--cat/--show/--random)
│   ├── fetch_wikimedia.py         ← Wikimedia-Commons-Suche / Download / Lizenzprotokoll
│   └── make_poster.py             ← 1920×1080-Cover-Layout (Goldverlauf-Titel + Hook + Credits)
├── assets/
│   ├── templates/                 ← Vorlagen zum Ausfüllen: plan / storyboard / design / credits
│   ├── blender/                   ← erprobte Blender-Szenenbibliothek: plate_lib.py / blender_plates.py / make_earth_grade.py
│   └── styles341/                 ← 341 Stil-Prompts (md + 193 Standbilder + Offline-Auswahl + Lizenzen)
└── examples/
    └── relativity/                ← echter Film „Relativität · Deine Navigation“: film.js / design.md / plan.md / storyboard.md / overview.md
```

> Hinweis: Die Handbücher in `references/` sind auf Chinesisch (Arbeitssprache des Workflows). Der englische [`SKILL.en.md`](SKILL.en.md) deckt den ganzen Ablauf ab und verweist auf dieselben Dateien.

---

## 🎬 Beispiel: Wie ein 139-Sekunden-Wissenschafts-Kurzfilm entstand

`examples/relativity/` enthält das vollständige Textarchiv von *Relativität · Deine Navigation* (fertiger Film: 139 s, 1080p):

- **Thema**: Warum GPS ohne Relativität nicht funktioniert — die Satellitenuhr geht 7 μs/Tag langsamer (spezielle Relativität) und 45 μs/Tag schneller (allgemeine) → netto +38 μs → × c ≈ 11 km/Tag Drift → Ingenieure stellen die Uhr um 4,57 mHz langsamer
- **Musik**: „Ambient Cinematic“ (NastelBom, Pixabay) 133,3 s; in 7 Segmente analysiert; die lautesten 70–105 s treffen genau „38 Mikrosekunden × Lichtgeschwindigkeit = 11 km/Tag“
- **Bild**: Deep-Space-Instrument-Palette mit 7 Farben; riesige Erde mit NASA-Apollo-17-„Blue Marble“-Textur; SLAM-Typo + Weißblitz + Schockwelle + Bildschirmwackeln; echte Fotos von Einstein (1921), einem GPS-Satelliten und der NIST-F2-Atomuhr
- **3D**: ein nahtloser 4-Sekunden-Loop-Plate unter Blender 5.3 + OptiX (120 Frames) für Opening und Schlusszitat
- **Credits**: 4 Quellen (u. a. Ashby 2003, DOI 10.12942/lrr-2003-1) + 4 Bildnachweise + Musiknachweis + „schematisch, nicht maßstabsgetreu“
- **Artefakte**: `film.js` (592 Zeilen), `design.md` (724-zeiliges Design-Dokument), `plan.md`, `storyboard.md`, `overview.md` (Faktentabelle)

---

## 🎨 Zur 341-Stil-Bibliothek & Lizenz

- `assets/styles341/` stammt aus der offenen Sammlung *Code-Animation · 341 Stil-Prompts* (Doppelklick auf `风格挑选.html` → Offline-Auswahl; die Oberfläche ist chinesisch).
- Nutzung: `python scripts/style_search.py --q <Wörter>` oder `--show A3` zeigt den ganzen Prompt + Referenzimplementierung; kuratierte Auswahl nach Anwendungsfall in `references/styles-341.md`.
- **Lizenz**: kuratierte Teile frei nutzbar und frei weiterzugeben; **der Verkauf als Kurs / Bezahl-Skill / Bezahlprodukt ist untersagt**. Teile aus Open-Source-Projekten (Kategorien L / V / X) behalten ihre eigenen Lizenzen — siehe `assets/styles341/许可与来源.md` und `assets/styles341/第三方许可/`.
- Die Bibliothek wird hier nur kostenlos geteilt; behalte die Lizenzdateien bei Weitergabe.

## Lizenz

- Eigene Teile dieses Repos (SKILL-Dokumente, Skripte, Vorlagen, Blender-Szenenbibliothek, Beispielcode und -dokumente): **MIT**, siehe [`LICENSE`](LICENSE).
- `engine/`: MIT (abgeleitet von vibe-knowledge-film) — siehe `engine/LICENSE`; `engine/fonts/` unter SIL OFL, siehe `fonts/OFL-*.txt`.
- `assets/styles341/`: unter eigener Lizenz (siehe oben), nicht MIT.

## Danksagung

- 2D-Render-Engine: `vibe-knowledge-film` (MIT, in `engine/` eingebunden)
- Inspiration: `vibe-knowledge-open` (Open-Source-Version des Vibe Knowledge Award), `bang-motion` (Anti-PPT-Bewegungsmethode)
- Material: NASA (Apollo 17 Blue Marble), Wikimedia Commons, NIST (Gemeinfreiheit / CC, im Film genannt)
- Autoren der Stil-Bibliothek & Open-Source-Projekte: siehe `assets/styles341/许可与来源.md`
