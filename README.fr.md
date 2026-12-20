# Vibe Film Studio · Workflow complet pour court-métrages animés en code (Skill open source)

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · **Français** · [Deutsch](README.de.md)

> Transformez une idée d'une phrase en un **court animé en code façon « Vibe Knowledge Award »** + affiche de couverture + crédits de fin avec références.
> Sans voix off : le spectateur lit une ligne de sous-titres en bas pendant que l'écran *joue* chaque phrase. Vaut pour **vulgarisation scientifique / histoires de données / frises chronologiques / lancements produit / phrases émotionnelles / tutoriels / style chinois / shorts verticaux** — même pipeline, on change seulement la coque narrative et le style.
>
> La méthode vient d'un vrai film : *Relativité · Ta navigation* (139 s, 17 plans, moteur 2D + Blender 3D — voir [`examples/relativity/`](examples/relativity/)).

**Cloner et lancer — aucune dépendance à une plateforme** : le moteur de rendu (avec 6 familles de polices OFL), 9 manuels, 8 scripts, 4 modèles, une bibliothèque de 341 styles de prompts et l'exemple sont dans le dépôt. N'importe quel agent de code capable de lire `SKILL.md` (Claude Code / Codex / Cursor / WorkBuddy / …) — ou vous — peut s'en servir. (Guide anglais pour agents : [`SKILL.en.md`](SKILL.en.md).)

---

## ✨ Ce que vous obtenez

| Vous obtenez | Contenu |
|---|---|
| **Pipeline en 9 phases** | Cadrage → faits et ressources → musique d'abord → récit en 7 temps et storyboard → direction artistique → ressources (vraies photos / Blender Plate) → écrire `film.js` d'un bloc → QA par captures → mixage → affiche et livraison |
| **Système esthétique « Instrument d'espace profond »** | Palette de 7 couleurs où chaque couleur a un seul sens ; rôles typographiques ; parallaxe sur 5 couches ; poussée de 5 % sur chaque plan + rebond de coupe ; typographie géante SLAM ; flash blanc + onde de choc + tremblement ; liste de 12 « pourquoi ça paraît plat » (avec code à copier) |
| **Manuel récit et sous-titres** | Chaîne en 7 temps, chaîne de 5 chiffres héros maximum, règles strictes de sous-titre (≤20 caractères par ligne, à l'écran ≥ caractères/5 + 0,8 s, `{or}` jusqu'à 4 fois) |
| **Moteur 2D intégré** `engine/` | `render.py` rendu image par image + `audio.py` mixage + `vk.js / vk-kit.js` (API `VK / fr / VKit`) + polices. Aide-mémoire et pièges dans `references/engine-cheatsheet.md` |
| **Analyse musicale d'abord** | Une commande affiche : 7 segments d'énergie / accents / centroïde spectral / type de BPM (battu vs respirant) / segmentation auto. Comment faire tomber le climax sur la mesure la plus forte ; BGM à lecture unique via `apad` pour qu'elle ne boucle jamais |
| **Pipeline 3D Blender** | Un seul Plate de 4 s en boucle sans raccord (1920×1080 / 30 i/s / 120 images / noir pur / sans texte / sans bloom) ; sept pièges de Blender 5.3 ; intégration dans `film.js` avec repli ; modèle de brief pour sous-agent |
| **Protocole de QA** | Une planche contact montre 6–10 images ; lister tous les problèmes avant de corriger en lot ; `ffprobe` / `check_audio.py` vérifient les specs et le silence final ; quels « échecs » ne sont que des aléas d'environnement |
| **Bibliothèque de 341 styles d'animation en code** | Bibliothèque hors ligne intégrée (A–G avec implémentations de référence / M styles de mouvement / K cartoon / Z style chinois / H mises en page / L / V / X / R / O 98 films aux Oscars) avec script de recherche et sélection par usage |
| **8 modèles de film** | Science, données, chronologie, lancement produit, MV de phrase, tutoriel, style chinois, shorts verticaux — chacun avec coque narrative / durée / palette / style / pièces du moteur |
| **8 scripts** | Vérification préalable / nouveau projet / analyse musicale / QA audio / recherche de styles / téléchargement Wikimedia avec licence / mise en page d'affiche / squelette de film |
| **Guide d'économie de tokens** | Docs d'abord, écrire `film.js` en une passe, rendre le film complet au plus deux fois, déléguer le gros œuvre à des sous-agents, liste d'anti-patterns |

---

## 🚀 Installation (cloner et lancer — sans plateforme de skills)

Prérequis : **Python 3.9+, ffmpeg, Chrome ou Chromium**. macOS / Linux / Windows.

```bash
git clone https://github.com/H1-9264/vibe-film-studio.git
cd vibe-film-studio
pip install -r requirements.txt          # playwright Pillow numpy scipy
# Navigateur : un Chrome/Chromium système suffit ; sinon installer le Chromium de Playwright :
#   python -m playwright install chromium
# ffmpeg : Windows `winget install Gyan.FFmpeg` ｜ macOS `brew install ffmpeg` ｜ Linux `sudo apt install ffmpeg`

python scripts/preflight.py              # diagnostic de 5 s : tout ✓ → c'est parti
```

`preflight.py` vérifie chaque dépendance et donne la commande de correction : Python, playwright/Pillow/numpy/scipy, ffmpeg/ffprobe, navigateur, `engine/` intégré + polices, Blender (optionnel), la bibliothèque de 341 styles et l'intégrité des scripts.
Au rendu, `engine/render.py` essaie d'abord le Chrome système puis bascule automatiquement sur le Chromium de Playwright ; forcez-le avec `FILM_BROWSER=chrome|chromium`.

> **Optionnel** : si vous utilisez WorkBuddy, vous pouvez placer le dépôt dans `~/.workbuddy/skills/vibe-film-studio` pour l'utiliser comme skill ; il fonctionne aussi seul sans cela.

---

## ⚡ Démarrage rapide

```bash
SK=.                                   # ou SK=/chemin/vers/vibe-film-studio (racine du dépôt)

python $SK/scripts/preflight.py                                  # diagnostic préalable
python $SK/scripts/new_project.py  ~/films/my-film --world C     # squelette : index.html + film.js + plan.md / storyboard.md / design.md / credits.md
python $SK/scripts/style_search.py --q 星空 粒子 --limit 12      # choisir 2–4 styles dans la bibliothèque de 341
python $SK/scripts/analyze_music.py "my-bgm.mp3" --seg 10        # analyse musicale (durée / énergie / accents / BPM)
python $SK/scripts/fetch_wikimedia.py search "GPS satellite"     # photos réelles réutilisables (avec journal de licence)
```

Puis suivez les phases P0–P9 de [`SKILL.md`](SKILL.md) (ou le guide anglais [`SKILL.en.md`](SKILL.en.md)). Chaque phase indique quel manuel lire, quelle porte franchir et quelle commande lancer.
**N'importe quel agent de code peut prendre le relais** : pointez-le vers le dépôt et dites « Lis SKILL.md et fais un court de vulgarisation de 2 minutes sur XX avec le workflow vibe-film-studio ; la musique est ce fichier ».

Aide-mémoire de rendu (`$SK` = racine du dépôt) :

```bash
python $SK/engine/render.py ~/films/my-film --sheet 16          # planche contact de 16 images (QA)
python $SK/engine/render.py ~/films/my-film --jobs 4            # film complet en 4 processus → renders/raw.mp4
python $SK/engine/render.py ~/films/my-film --events            # exporter la table d'événements sonores
python $SK/engine/audio.py  ~/films/my-film --bgm bgm_once.wav -8   # mixer musique + SFX → renders/final.mp4
```

---

## 📁 Structure du dépôt

```
vibe-film-studio/
├── SKILL.md / SKILL.en.md         ← entrée (routage en 9 phases + 3 pistes + 7 lois esthétiques)
├── README.md                      ← ce fichier (简体中文) + README.{en,zh-TW,ja,ko,es,fr,de}.md
├── LICENSE / requirements.txt
├── engine/                        ← moteur 2D intégré (cloner et lancer, aucun skill externe)
│   ├── render.py                  seek image par image → capture → ffmpeg ; --stills/--sheet/--motion/--clip/--jobs/--events/--serve
│   ├── audio.py                   événements sonores + mixage musique
│   ├── vk.js / vk-kit.js          API du moteur Canvas 2D (VK / fr / VKit)
│   ├── index.html                 modèle de nouveau projet
│   ├── fonts/                     6 familles (Noto SC / Lora / JetBrains Mono / Cormorant / Courier Prime, OFL)
│   └── PROVENANCE.md / LICENSE    origine et licence (vibe-knowledge-film MIT, intégré + repli navigateur multiplateforme)
├── references/
│   ├── workflow.md                ← SOP en 9 phases : commandes / sorties / portes / tableau de reprise
│   ├── aesthetics.md              ← Instrument d'espace profond : palette / typo / caméra / SLAM / anti-v1 + code
│   ├── narrative.md               ← récit en 7 temps / chaîne de chiffres / règles de sous-titre / faits et sources
│   ├── use-cases.md               ← 8 modèles de film
│   ├── engine-cheatsheet.md       ← API du moteur (VK / fr / VKit) + pièges + modèle minimal
│   ├── music.md                   ← analyse / alignement / sources libres de droits / mixage / BGM unique
│   ├── blender.md                 ← spécification du Plate / commandes / pièges Blender 5.3 / intégration / brief sous-agent
│   ├── qa.md                      ← rythme de QA / checklist / problème → correction / vérification des specs
│   ├── cost-saving.md             ← économie de tokens et de temps (budget de rendus, anti-patterns)
│   └── styles-341.md              ← bibliothèque de 341 styles : catégories / recherche / sélection / intégration / licence
├── scripts/
│   ├── preflight.py               ← vérification préalable (dépendances / moteur / polices / navigateur / Blender / styles)
│   ├── new_project.py             ← squelette en une commande (new_film.py + dossiers + 4 modèles)
│   ├── new_film.py                ← génère index.html + squelette de film.js (C Nuit / B Fable)
│   ├── analyze_music.py           ← musique : table d'énergie / accents / centroïde / BPM / segmentation auto
│   ├── check_audio.py             ← sonorité par seconde (vérifier l'arrêt de la musique, le silence final)
│   ├── style_search.py            ← recherche dans la bibliothèque de 341 styles (--q/--cat/--show/--random)
│   ├── fetch_wikimedia.py         ← recherche / téléchargement / journal de licence Wikimedia Commons
│   └── make_poster.py             ← mise en page de couverture 1920×1080 (titre dégradé or + accroche + crédits)
├── assets/
│   ├── templates/                 ← modèles à remplir : plan / storyboard / design / credits
│   ├── blender/                   ← bibliothèque de scènes Blender éprouvée : plate_lib.py / blender_plates.py / make_earth_grade.py
│   └── styles341/                 ← 341 prompts de style (md + 193 images fixes + sélecteur hors ligne + licences)
└── examples/
    └── relativity/                ← film réel « Relativité · Ta navigation » : film.js / design.md / plan.md / storyboard.md / overview.md
```

> Note : les manuels de `references/` sont en chinois (langue de travail du flux). Le guide anglais [`SKILL.en.md`](SKILL.en.md) couvre tout le processus et renvoie aux mêmes fichiers.

---

## 🎬 Exemple : comment a été fabriqué un court de vulgarisation de 139 secondes

`examples/relativity/` contient l'archive texte complète de *Relativité · Ta navigation* (film fini : 139 s, 1080p) :

- **Sujet** : pourquoi le GPS ne fonctionne pas sans la relativité — l'horloge du satellite retarde de 7 μs/jour (relativité restreinte) et avance de 45 μs/jour (générale) → net +38 μs → × c ≈ 11 km/jour de dérive → les ingénieurs ralentissent l'horloge de 4,57 mHz
- **Musique** : « Ambient Cinematic » (NastelBom, Pixabay) 133,3 s ; analysée en 7 segments ; les 70–105 s les plus fortes tombent pile sur « 38 microsecondes × vitesse de la lumière = 11 km/jour »
- **Visuel** : palette 7 couleurs « Instrument d'espace profond » ; Terre géante texturée NASA Apollo 17 « Blue Marble » ; typo SLAM + flash blanc + onde de choc + tremblement ; vraies photos d'Einstein (1921), d'un satellite GPS et de l'horloge atomique NIST-F2
- **3D** : un Plate en boucle parfaite de 4 s sous Blender 5.3 + OptiX (120 images) pour l'ouverture et la citation finale
- **Crédits** : 4 références (dont Ashby 2003, DOI 10.12942/lrr-2003-1) + 4 crédits d'image + crédit musique + « schématique, pas à l'échelle »
- **Artefacts** : `film.js` (592 lignes), `design.md` (document de design de 724 lignes), `plan.md`, `storyboard.md`, `overview.md` (table des faits)

---

## 🎨 À propos de la bibliothèque de 341 styles et de sa licence

- `assets/styles341/` provient de la collection ouverte *Animation en code · 341 prompts de style* (double-cliquez sur `风格挑选.html` pour un sélecteur hors ligne ; l'interface est en chinois).
- Utilisation : `python scripts/style_search.py --q <mots>` ou `--show A3` pour lire le prompt complet et l'implémentation de référence ; la sélection par usage est dans `references/styles-341.md`.
- **Licence** : les parties organisées sont libres d'usage et de transmission ; **la revente en formation / skills payants / produit payant est interdite**. Les parties issues de projets open source (catégories L / V / X) gardent leur licence propre — voir `assets/styles341/许可与来源.md` et `assets/styles341/第三方许可/`.
- La bibliothèque n'est partagée ici que gratuitement ; conservez les fichiers de licence en cas de redistribution.

## Licence

- Parties originales de ce dépôt (docs SKILL, scripts, modèles, bibliothèque de scènes Blender, code et docs de l'exemple) : **MIT**, voir [`LICENSE`](LICENSE).
- `engine/` : MIT (dérivé de vibe-knowledge-film) — voir `engine/LICENSE` ; `engine/fonts/` est sous SIL OFL, voir `fonts/OFL-*.txt`.
- `assets/styles341/` : sous sa propre licence (ci-dessus), pas MIT.

## Crédits

- Moteur de rendu 2D : `vibe-knowledge-film` (MIT, intégré dans `engine/`)
- Inspirations : `vibe-knowledge-open` (version open source de Vibe Knowledge Award), `bang-motion` (méthode de mouvement anti-PPT)
- Ressources : NASA (Apollo 17 Blue Marble), Wikimedia Commons, NIST (domaine public / CC, crédités dans le film)
- Auteurs de la bibliothèque de styles et projets open source : voir `assets/styles341/许可与来源.md`
