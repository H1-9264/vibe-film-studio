---
name: vibe-film-studio
description: 用代码做「Vibe 知识大赏」风格的短片（无旁白、读字幕、屏上把每句话演出来），以及任意主题/风格/用途的代码动画成片。覆盖从选题、找权威资料与可商用图片、音乐分析踩点、叙事链与分镜、视觉设计（深空仪表审美）、2D 引擎写码、Blender 3D 底板、截图验收、配乐合成到海报与片尾文献的完整工作流；附 341 种代码动画风格提示词库与可复用脚本（音乐分析、风格检索、维基下图、海报排版、音频检查）。当用户要做科普动画、知识短片、概念讲解、数据解说、情绪金句片、发布会/产品短片、竖屏短片，或提到 vibe 视频、动画分镜、配乐踩点、Blender 镜头、视频封面海报时使用。
agent_created: true
---

# Vibe Film Studio · 代码动画短片全流程

一个把「一句话想法」变成成片 + 封面的**可复用工作流**。核心方法论来自《相对论 · 你的导航》（139 秒科普短片）：**音乐先行 → 七拍叙事 → 深空仪表审美 → 2D 引擎一次写码 → 截图极简验收 → 配乐合成 → 海报与文献**。

## 何时用

- 做**科普/知识短片**（无旁白、底部一行字幕、屏上把每句话"演"出来）
- 做**其它用途的代码动画**：数据解说、历史时间线、情绪金句、产品/发布会、竖屏短视频 —— 流程骨架相同，换"叙事壳"和"风格"即可
- 需要**视频封面海报**、片尾参考文献/图片来源、配乐踩点方案
- 用户说"用代码做动画"、"vibe 视频"、"像 Vibe知识大赏那样"、"做个科普短片"

## 依赖（克隆即用：引擎 / 字体 / 风格库都在本仓库）

`<SKILL>` = 本仓库根目录（`git clone` 的目录，如 `~/vibe-film-studio`）。本仓库不依赖任何外部技能平台；
`SKILL.md` 既可给任意编程 Agent（Claude Code / Codex / Cursor / WorkBuddy…）读，也可由人照着敲命令。

| 依赖 | 位置/安装 | 用途 |
|---|---|---|
| **2D 引擎（自带）** | `<SKILL>/engine/`（`render.py` `audio.py` `vk.js` `vk-kit.js` `index.html` `fonts/`） | 逐帧渲染、字幕套件、混音；见 `engine/PROVENANCE.md` |
| Python 包 | `pip install -r requirements.txt`（playwright Pillow numpy scipy） | 渲染/图像/音乐分析/混音 |
| 浏览器 | 系统 Chrome/Chromium；没有则 `python -m playwright install chromium`（引擎自动回退） | 无头渲染 |
| ffmpeg / ffprobe | PATH | 转码、探测、apad |
| Blender 5.x（可选） | PATH 或常见安装位置 | 3D 底板（有独显才开；纯 2D 成片不需要） |
| 341 风格库（自带） | `<SKILL>/assets/styles341/` | 选风格（离线可搜） |

> 选配：如果你在用 WorkBuddy，可把仓库放到 `~/.workbuddy/skills/vibe-film-studio` 当技能用；其它平台克隆到任意目录即可。

---

## 快速开始（4 条命令）

```bash
SKILL=<本仓库根目录>                                               # 如 ~/vibe-film-studio
python $SKILL/scripts/preflight.py                                # 开工体检（依赖/引擎/字体/浏览器/Blender/风格库）
python $SKILL/scripts/new_project.py  <工程目录> --world C         # 建工程+4 份模板
python $SKILL/scripts/analyze_music.py "<配乐.mp3>" --seg 10        # 音乐分析→plan.md §2
python $SKILL/scripts/style_search.py --q 星空 粒子 --limit 12      # 从 341 风格库挑风格
```
之后按下面 9 阶段走。**不是科普？** 先读 `references/use-cases.md`（8 种片子模板），换叙事壳/时长/色板/风格即可。

---

## 九阶段工作流（每阶段的"读什么 / 做什么 / 产出 / 闸门"）

> 完整命令与细节：`references/workflow.md`（SOP 主文档，先读它）。

### P0 立项（2 分钟）→ 读 `references/workflow.md §P0`
定：目的 / 时长 / 横竖 / 有无旁白 / world（`night` 夜曲=深空机制，`flat` 平涂=纸感寓言）/ 2–4 个风格 ID（`style_search.py`）。
**闸门**：一句话钩子 ≤ 20 字，含反转。

### P1 选题与事实（5–10 分钟）→ `workflow.md §P1`
搜权威出处（Nature/Science/PNAS/DOI/NASA/NIST 官网）；建**事实表**（每个数字带出处）；挑 3–5 个"主角数字"能形成换算链；用 `scripts/fetch_wikimedia.py` 找**真实、高清、可商用**图片并记许可（`assets/CREDITS.md`）。
**闸门**：每个数字有出处；图片许可齐。

### P2 音乐先行（3 分钟）→ 读 `references/music.md`
`scripts/analyze_music.py <曲> --seg 10` → 把"能量七段 / 重音表 / 呼吸型 vs 节拍型 / 频谱质心"写进 `plan.md §2`。定片长 = 配乐时长（+片尾静音）。
**闸门**：高潮落在音乐最强段（通常 50–80% 处）。

### P3 叙事链 + 分镜（5–10 分钟）→ 读 `references/narrative.md`
七拍：钩子→片名→铺垫→反转一→反转二→净效应/高潮→落地+金句。填 `storyboard.md`（模板已拷进工程）：每镜 `时间|字幕 zh/en|屏上怎么动|主角字/数|音效`。字幕规则：一行 ≤ 20 字，停留 ≥ 字数/5+0.8 秒，`{词}` 金、`{!词}` 玫瑰（≤4 次）。
**闸门**：每句字幕都能配一个"动词"；重音都有落点。

### P4 视觉设计（可并行，派子 agent）→ 读 `references/aesthetics.md`
产出 `design.md`：一色一义 7 色板、字体角色、运镜语法、每镜逐拍运动、2–3 个王炸镜头、反 v1 清单。
**闸门**：每色一义；每镜都在动；王炸对齐音乐峰值。

### P5 资产（与 P6 并行）
真实照片/贴图进 `assets/`；3D 底板交给子 agent「3D 美术」（`references/blender.md` + `assets/blender/` 参考实现）——**只做 1 块 4s 无缝循环 Plate（120 帧/30fps/1080p/纯黑底/无字）**。
**闸门**：每个素材知道用在哪一镜。

### P6 写 `film.js`（一次写完）→ 读 `references/engine-cheatsheet.md`
结构固定：常量 → `T` 时间表 → `SUBS` → `MARKS` → `SHOTS/camAt`（每镜 5% 缓推 + 切镜回弹）→ `jitter` → Plate 取帧（带回退）→ 素材预加载 → 私有画法（earth/satellite/clock/photoCircle/photoCard）→ 逐镜 `shotN(fr,t)` → `credits` → `VK.film`。所有动画是 `t` 的纯函数。
**闸门**：无 TODO；跑 `--stills` 无报错。

### P7 验收迭代（3–4 轮，每轮一张 sheet）→ 读 `references/qa.md`
`--sheet 2.5 8.5 17.5 30 63 76 89 107 131` → 一眼列全问题 → 批量 Edit → `--stills` 复验受影响帧。全片 `--sheet 16` 复检。`--det` 在本环境 flaky，忽略。
**闸门**：无空白/重叠/错字/静止长镜；字幕都清晰。

### P8 音效 + 成片（后台 5–8 分钟）→ `references/music.md §4–5`
`fr.sfx` 5–10 条（片头 1–2 秒别放突兀音）；配乐一次性 `ffmpeg -af "apad=whole_dur=<片长>" audio/bgm_once.wav`；`--events` → `--jobs 4` → `audio.py --bgm audio/bgm_once.wav -8`；`check_audio.py` 验收尾部静音与响度。
**闸门**：`ffprobe` 1080p h264+aac 时长正确；尾段静音。

### P9 交付 + 海报 → 见 `workflow.md §P9`
干净底图（临时注释 `K.subs` / `K.chapterMark` → `--stills <最佳帧>` → 还原）→ `scripts/make_poster.py` 出 1920×1080 封面；`present_files` 交付 `final.mp4` + 海报；写项目日志。

---

## 三条主线（选一条走）

| 用户想要 | 走法 |
|---|---|
| **Vibe 科普短片**（默认） | 全流程如上；`world=night`；7 色深空仪表色板；音乐 2 分钟；Blender Plate 开场+回场 |
| **任意风格的代码动画**（不是科普） | 同流程，先读 `references/use-cases.md` 选模板（数据/时间线/产品/金句/教程/国风/竖屏）；P3 换叙事壳；P4 从 `styles-341.md` 的精选表选风格；2D 引擎照用（换色板/字体即可）；Blender 可省 |
| **只做海报 / 只改某段 / 只做 3D** | 只读对应参考：`aesthetics.md §6` + `workflow.md §P9`（海报）；`workflow.md §P7`（改片）；`blender.md`（3D） |

---

## 审美一句话（记住这 7 条就够用）

1. **一色一义**（金=答案，冰蓝=机制，玫瑰=代价且 ≤4 次）
2. **巨物**（主体大到溢出画框：地球直径 ≥1000px、巨字 150–300px、标题 160px）
3. **每帧都在动**（每镜 5% 缓推 + 切镜 0.13s 回弹 + 落点震屏）
4. **真实材质 > 矢量图标**（NASA 贴图 / 真照片 / Blender Plate）
5. **每章一个王炸**（砸字 + 白闪 + 冲击波 + 震屏，对准最响重音）
6. **连续世界不硬切**（母题贯穿 + 淡入淡出）
7. **字是主角**（金句/关键数 900 字重巨字；底部 390px 压暗托字幕）

细节与代码：`references/aesthetics.md`。

---

## 省额度（下次更快）

- 文档先定死（plan/storyboard/design），**film.js 一次 Write 写完**，之后只 `Edit` 小段
- 验收用 `--sheet` 一张看 6–10 帧；**全片渲染 ≤ 2 遍**；静帧全过才渲
- 重活派子 agent（视觉总监 / 3D 美术 / 素材调查），不占主会话上下文
- 复用：`analyze_music.py`、`make_poster.py`、`style_search.py`、`assets/blender/*`、旧工程 `gps-v2/film.js`
- 完整清单与反模式：`references/cost-saving.md`

---

## 资源地图

```
vibe-film-studio/
├── SKILL.md                       ← 本文件（路由）
├── SKILL.en.md                    ← English guide for coding agents（同一流程的英文版）
├── README.md · README.{en,zh-TW,ja,ko,es,fr,de}.md   ← 8 种语言说明页
├── LICENSE / requirements.txt
├── engine/                        ← 自带 2D 引擎（克隆即用）：render.py / audio.py / vk.js / vk-kit.js / index.html / fonts/(OFL)
│   └── PROVENANCE.md              ← 来源与许可（源自 MIT 的 vibe-knowledge-film，已内联 + 跨平台浏览器回退）
├── references/
│   ├── workflow.md                ← 九阶段 SOP + 命令 + 返工点（先读）
│   ├── aesthetics.md              ← 深空仪表：色板/字体/运镜/王炸/反 v1 清单 + 代码
│   ├── narrative.md               ← 七拍叙事、数字链、字幕规则、检查表
│   ├── use-cases.md               ← 8 种片子模板：科普/数据/时间线/产品/金句/教程/国风/竖屏
│   ├── engine-cheatsheet.md       ← 2D 引擎 API 速查 + 踩坑表 + 最小模板
│   ├── music.md                   ← 音乐分析/对齐/来源/混音/apad 一次性配乐
│   ├── blender.md                 ← Plate 规格/命令/Blender5.3 踩坑/接入 film.js/子agent任务书
│   ├── qa.md                      ← 验收节奏、检查清单、问题→修法、规格验收
│   ├── cost-saving.md             ← token/时间预算、反模式、可复用资产
│   └── styles-341.md              ← 341 风格库：分类/检索/按用途精选/接入方式/许可
├── scripts/
│   ├── preflight.py               ← 开工体检（依赖/引擎/字体/浏览器/Blender/风格库）
│   ├── new_project.py             ← 建工程（调 new_film.py + 目录 + 4 份模板）
│   ├── new_film.py                ← 生成 index.html + film.js 骨架
│   ├── analyze_music.py           ← 音乐结构/能量/重音/质心/BPM/自动分段
│   ├── check_audio.py             ← 逐秒响度（验收配乐停点、尾部静音）
│   ├── style_search.py            ← 检索 341 风格库（--q/--cat/--show/--random）
│   ├── fetch_wikimedia.py         ← Commons 搜图/下图/记许可（--tlsv1.2 兜底）
│   └── make_poster.py             ← 封面排版（金色渐变标题/钩子/credits）
├── assets/
│   ├── templates/                 ← plan / storyboard / design / credits 四份模板
│   ├── blender/                   ← plate_lib.py / blender_plates.py / make_earth_grade.py（已验证）
│   └── styles341/                 ← 341 风格提示词（md+jpg）、styles_index.json、风格挑选.html、许可
└── examples/relativity/           ← 真实成品《相对论 · 你的导航》：film.js / design.md / plan.md / storyboard.md / overview.md
```

**参考案例（真实成品，仓内）**：`examples/relativity/`（`film.js` 592 行、`design.md` 724 行、`renders/final.mp4` 未随仓库分发）。卡住时看它怎么写。
