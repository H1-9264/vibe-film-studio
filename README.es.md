# Vibe Film Studio · Flujo completo para cortos animados con código (Skill de código abierto)

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Español** · [Français](README.fr.md) · [Deutsch](README.de.md)

> Convierte una idea de una frase en un **corto animado con código estilo «Vibe Knowledge Award»** + póster de portada + créditos finales con referencias.
> Sin locución: el espectador lee una línea de subtítulos abajo mientras la pantalla *representa* cada frase. Sirve para **divulgación científica / historias de datos / líneas de tiempo históricas / lanzamientos de producto / frases emocionales / tutoriales / estilo chino / shorts verticales** — mismo pipeline, solo cambia la cáscara narrativa y el estilo.
>
> La metodología nace de un corto real: *Relatividad · Tu navegación* (139 s, 17 planos, motor 2D + Blender 3D — ver [`examples/relativity/`](examples/relativity/)).

**Clona y ejecuta — sin dependencia de ninguna plataforma**: el motor de render (con 6 familias tipográficas OFL), 9 manuales, 8 scripts, 4 plantillas, una biblioteca de 341 estilos de prompts y el ejemplo están dentro del repositorio. Cualquier agente de programación capaz de leer `SKILL.md` (Claude Code / Codex / Cursor / WorkBuddy / …) — o tú mismo — puede hacer un corto con él. (Guía en inglés para agentes: [`SKILL.en.md`](SKILL.en.md).)

---

## ✨ Qué incluye

| Lo que obtienes | Qué es |
|---|---|
| **Pipeline de 9 fases** | Arranque → hechos y recursos → música primero → narrativa de 7 golpes y guion gráfico → diseño visual → recursos (fotos reales / Blender Plate) → escribir `film.js` de una vez → QA por capturas → mezcla → póster y entrega |
| **Sistema estético «Instrumento de espacio profundo»** | Paleta de 7 colores donde cada color significa una cosa; roles tipográficos; parallax en 5 capas; un 5 % de push-in por plano + rebote de corte; tipografía gigante SLAM; flash blanco + onda de choque + temblor de pantalla; lista de 12 «por qué se ve plano» (con código copiable) |
| **Manual de narrativa y subtítulos** | Cadena de 7 golpes, cadena de como máximo 5 cifras protagonistas, reglas duras de subtítulo (≤20 caracteres por línea, en pantalla ≥ caracteres/5 + 0,8 s, `{oro}` hasta 4 veces) |
| **Motor 2D incluido** `engine/` | `render.py` renderizador fotograma a fotograma + `audio.py` mezclador + `vk.js / vk-kit.js` (API `VK / fr / VKit`) + fuentes. Chuleta y trampas en `references/engine-cheatsheet.md` |
| **Análisis de música primero** | Un comando imprime: 7 segmentos de energía / golpes acentuados / centroide espectral / tipo de BPM (rítmico vs respiración) / segmentación automática. Cómo hacer caer el clímax en el compás más fuerte; BGM de un solo uso con `apad` para que nunca se repita |
| **Pipeline 3D con Blender** | Solo 1 Plate de 4 segundos en bucle perfecto (1920×1080 / 30 fps / 120 fotogramas / negro puro / sin texto / sin bloom); siete trampas de Blender 5.3; cómo integrarlo en `film.js` con respaldo; plantilla de encargo para subagentes |
| **Protocolo de QA** | Una hoja de contacto muestra 6–10 fotogramas; enumerar todos los problemas antes de corregir en lote; `ffprobe` / `check_audio.py` verifican especificaciones y silencio final; qué «fallos» son solo inestabilidad del entorno |
| **Biblioteca de 341 estilos de animación con código** | Biblioteca offline incluida (A–G con implementaciones de referencia / M estilos de movimiento / K caricatura / Z estilo chino / H maquetas / L / V / X / R / O 98 películas Óscar) con script de búsqueda y selección curada por uso |
| **8 plantillas de vídeo** | Ciencia, datos, línea de tiempo, lanzamiento de producto, MV de frase, tutorial, estilo chino, shorts verticales — cada una con cáscara narrativa / duración / paleta / estilo / piezas del motor |
| **8 scripts** | Chequeo previo / nuevo proyecto / análisis musical / QA de audio / búsqueda de estilos / descarga de Wikimedia con registro de licencia / maquetación de póster / esqueleto de película |
| **Manual para ahorrar tokens** | Documentos primero, escribir `film.js` de una sola vez, renderizar el corto completo como máximo dos veces, delegar trabajo pesado a subagentes, lista de antipatrones |

---

## 🚀 Instalación (clona y ejecuta — sin plataforma de skills)

Requisitos: **Python 3.9+, ffmpeg, Chrome o Chromium**. Funciona en macOS / Linux / Windows.

```bash
git clone https://github.com/H1-9264/vibe-film-studio.git
cd vibe-film-studio
pip install -r requirements.txt          # playwright Pillow numpy scipy
# Navegador: basta con Chrome/Chromium del sistema; si no, instala el Chromium de Playwright:
#   python -m playwright install chromium
# ffmpeg: Windows `winget install Gyan.FFmpeg` ｜ macOS `brew install ffmpeg` ｜ Linux `sudo apt install ffmpeg`

python scripts/preflight.py              # chequeo de 5 segundos: todo ✓ → a crear
```

`preflight.py` revisa cada dependencia e imprime el comando de arreglo: Python, playwright/Pillow/numpy/scipy, ffmpeg/ffprobe, navegador, `engine/` incluido + fuentes, Blender (opcional), la biblioteca de 341 estilos y la integridad de los scripts.
Al renderizar, `engine/render.py` intenta primero el Chrome del sistema y, si falla, usa automáticamente el Chromium de Playwright; fuerza uno con `FILM_BROWSER=chrome|chromium`.

> **Opcional**: si usas WorkBuddy, puedes poner el repositorio en `~/.workbuddy/skills/vibe-film-studio` y usarlo como skill; también funciona de forma independiente sin eso.

---

## ⚡ Inicio rápido

```bash
SK=.                                   # o SK=/ruta/a/vibe-film-studio (raíz del repo)

python $SK/scripts/preflight.py                                  # chequeo previo
python $SK/scripts/new_project.py  ~/films/my-film --world C     # esqueleto: index.html + film.js + plan.md / storyboard.md / design.md / credits.md
python $SK/scripts/style_search.py --q 星空 粒子 --limit 12      # elige 2–4 estilos de la biblioteca de 341
python $SK/scripts/analyze_music.py "my-bgm.mp3" --seg 10        # análisis musical (duración / energía / acentos / BPM)
python $SK/scripts/fetch_wikimedia.py search "GPS satellite"     # fotos reales reutilizables (con registro de licencia)
```

Después sigue las fases P0–P9 de [`SKILL.md`](SKILL.md) (o la guía inglesa [`SKILL.en.md`](SKILL.en.md)). Cada fase indica qué manual leer, qué puerta pasar y qué comando ejecutar.
**Cualquier agente de programación puede continuar**: señálale el repo y di «Lee SKILL.md y haz un corto divulgativo de 2 minutos sobre XX con el flujo de vibe-film-studio; la música es este archivo».

Chuleta de render (`$SK` = raíz del repo):

```bash
python $SK/engine/render.py ~/films/my-film --sheet 16          # hoja de contacto de 16 fotogramas (QA)
python $SK/engine/render.py ~/films/my-film --jobs 4            # corto completo en 4 procesos → renders/raw.mp4
python $SK/engine/render.py ~/films/my-film --events            # exportar tabla de eventos de sonido
python $SK/engine/audio.py  ~/films/my-film --bgm bgm_once.wav -8   # mezclar música + SFX → renders/final.mp4
```

---

## 📁 Estructura del repositorio

```
vibe-film-studio/
├── SKILL.md / SKILL.en.md         ← entrada (routing de 9 fases + 3 vías + 7 leyes estéticas)
├── README.md                      ← este archivo (简体中文) + README.{en,zh-TW,ja,ko,es,fr,de}.md
├── LICENSE / requirements.txt
├── engine/                        ← motor 2D incluido (clona y ejecuta, sin skill externo)
│   ├── render.py                  seek fotograma a fotograma → captura → ffmpeg; --stills/--sheet/--motion/--clip/--jobs/--events/--serve
│   ├── audio.py                   eventos de sonido + mezcla de música
│   ├── vk.js / vk-kit.js          API del motor Canvas 2D (VK / fr / VKit)
│   ├── index.html                 plantilla de nuevo proyecto
│   ├── fonts/                     6 familias (Noto SC / Lora / JetBrains Mono / Cormorant / Courier Prime, OFL)
│   └── PROVENANCE.md / LICENSE    origen y licencia (vibe-knowledge-film MIT, incrustado + respaldo de navegador multiplataforma)
├── references/
│   ├── workflow.md                ← SOP de 9 fases: comandos / salidas / puertas / tabla de retrabajo
│   ├── aesthetics.md              ← Instrumento de espacio profundo: paleta / tipo / cámara / SLAM / anti-v1 + código
│   ├── narrative.md               ← narrativa de 7 golpes / cadena de cifras / reglas de subtítulo / hechos y fuentes
│   ├── use-cases.md               ← 8 plantillas de vídeo
│   ├── engine-cheatsheet.md       ← API del motor (VK / fr / VKit) + trampas + plantilla mínima
│   ├── music.md                   ← análisis / alineación / fuentes con licencia comercial / mezcla / BGM de un uso
│   ├── blender.md                 ← especificación del Plate / comandos / trampas de Blender 5.3 / integración / encargo
│   ├── qa.md                      ← ritmo de QA / checklist / problema → arreglo / verificación de especificación
│   ├── cost-saving.md             ← ahorro de tokens y tiempo (presupuesto de renders, antipatrones)
│   └── styles-341.md              ← biblioteca de 341 estilos: categorías / búsqueda / selección curada / integración / licencia
├── scripts/
│   ├── preflight.py               ← chequeo previo (dependencias / motor / fuentes / navegador / Blender / estilos)
│   ├── new_project.py             ← esqueleto en un comando (new_film.py + carpetas + 4 plantillas)
│   ├── new_film.py                ← genera index.html + esqueleto de film.js (C Noche / B Fábula)
│   ├── analyze_music.py           ← música: tabla de energía / acentos / centroide / BPM / segmentación automática
│   ├── check_audio.py             ← sonoridad por segundo (verificar parada de música, silencio final)
│   ├── style_search.py            ← búsqueda en la biblioteca de 341 estilos (--q/--cat/--show/--random)
│   ├── fetch_wikimedia.py         ← búsqueda / descarga / registro de licencia de Wikimedia Commons
│   └── make_poster.py             ← maquetación de portada 1920×1080 (título degradado oro + gancho + créditos)
├── assets/
│   ├── templates/                 ← plantillas para rellenar: plan / storyboard / design / credits
│   ├── blender/                   ← biblioteca de escenas Blender probada: plate_lib.py / blender_plates.py / make_earth_grade.py
│   └── styles341/                 ← 341 prompts de estilo (md + 193 fotogramas + selector offline + licencias)
└── examples/
    └── relativity/                ← corto real «Relatividad · Tu navegación»: film.js / design.md / plan.md / storyboard.md / overview.md
```

> Nota: los manuales de `references/` están en chino (el idioma de trabajo del flujo). La guía inglesa [`SKILL.en.md`](SKILL.en.md) cubre todo el proceso y apunta a los mismos archivos.

---

## 🎬 Ejemplo: cómo se hizo un corto divulgativo de 139 segundos

`examples/relativity/` guarda el archivo de texto completo de *Relatividad · Tu navegación* (corto terminado: 139 s, 1080p):

- **Tema**: por qué el GPS no funciona sin relatividad — el reloj del satélite se atrasa 7 μs/día (relatividad especial) y se adelanta 45 μs/día (general) → neto +38 μs → × c ≈ 11 km/día de deriva → los ingenieros atrasan el reloj 4,57 mHz
- **Música**: «Ambient Cinematic» (NastelBom, Pixabay) 133,3 s; analizada en 7 segmentos; los 70–105 s más fuertes caen exactamente en «38 microsegundos × velocidad de la luz = 11 km/día»
- **Visual**: paleta de 7 colores «Instrumento de espacio profundo»; Tierra gigante con textura NASA Apolo 17 «Blue Marble»; tipografía SLAM + flash blanco + onda de choque + temblor; fotos reales de Einstein (1921), un satélite GPS y el reloj atómico NIST-F2
- **3D**: un Plate de bucle perfecto de 4 s en Blender 5.3 + OptiX (120 fotogramas) para la apertura y la cita final
- **Créditos**: 4 referencias (incl. Ashby 2003, DOI 10.12942/lrr-2003-1) + 4 créditos de imagen + crédito musical + «ilustrativo, no a escala»
- **Artefactos**: `film.js` (592 líneas), `design.md` (documento de diseño de 724 líneas), `plan.md`, `storyboard.md`, `overview.md` (tabla de hechos)

---

## 🎨 Sobre la biblioteca de 341 estilos y su licencia

- `assets/styles341/` proviene de la colección abierta *Animación con código · 341 prompts de estilo* (haz doble clic en `风格挑选.html` para un selector offline; la interfaz está en chino).
- Úsala con `python scripts/style_search.py --q <palabras>` o `--show A3` para leer el prompt completo y la implementación de referencia; la selección curada por uso está en `references/styles-341.md`.
- **Licencia**: las partes curadas son de uso libre y reenvío libre; **se prohíbe revenderlas como cursos / skills de pago / productos de pago**. Las partes de proyectos de código abierto (categorías L / V / X) mantienen su propia licencia — ver `assets/styles341/许可与来源.md` y `assets/styles341/第三方许可/`.
- La biblioteca se comparte aquí solo de forma gratuita; conserva los archivos de licencia si la redistribuyes.

## Licencia

- Partes originales de este repositorio (documentación SKILL, scripts, plantillas, biblioteca de escenas Blender, código y docs del ejemplo): **MIT**, ver [`LICENSE`](LICENSE).
- `engine/`: MIT (derivado de vibe-knowledge-film) — ver `engine/LICENSE`; `engine/fonts/` es SIL OFL, ver `fonts/OFL-*.txt`.
- `assets/styles341/`: bajo su propia licencia (arriba), no MIT.

## Créditos

- Motor de render 2D: `vibe-knowledge-film` (MIT, incluido en `engine/`)
- Inspiración: `vibe-knowledge-open` (versión open source de Vibe Knowledge Award), `bang-motion` (método de movimiento anti-PPT)
- Recursos: NASA (Apolo 17 Blue Marble), Wikimedia Commons, NIST (dominio público / CC, acreditados en el corto)
- Autores de la biblioteca de estilos y proyectos open source: ver `assets/styles341/许可与来源.md`
