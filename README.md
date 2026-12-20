# Vibe Film Studio · 代码动画短片全流程（开源工作流 / Skill）

[**简体中文**](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

> 把一句话想法，变成一条 **「Vibe 知识大赏」风格**的代码动画成片 + 封面海报 + 片尾文献。
> 无旁白、读底部一行字幕、屏上把每句话「演」出来。适用于：**科普 / 数据解说 / 历史时间线 / 产品发布 / 情绪金句 / 教程 / 国风 / 竖屏短视频**——同一套流水线，换叙事壳与风格。
>
> 方法论来自真实成品《相对论 · 你的导航》（139 秒科普短片，17 镜，2D 引擎 + Blender 3D 混合，见 [`examples/relativity/`](examples/relativity/)）。

**克隆即用，不依赖任何平台**：渲染引擎（含 6 套 OFL 字体）、9 份手册、8 个脚本、4 份模板、341 风格库、示例全部在本仓库里。英文版流程指南见 [`SKILL.en.md`](SKILL.en.md)。任何读得懂 `SKILL.md` 的编程 Agent（Claude Code / Codex / Cursor / WorkBuddy / …）或你自己，都能直接照它做片。

---

## ✨ 它是什么

一个开源技能包（`SKILL.md` + 参考手册 + 可执行脚本 + 自带引擎 + 风格库），也是一套**高质量代码动画的制作 SOP**：

| 你得到的 | 内容 |
|---|---|
| **9 阶段流水线** | 立项 → 事实与素材 → 音乐先行 → 七拍叙事与分镜 → 视觉设计 → 资产（真实图/Blender Plate）→ 一次写完 `film.js` → 截图验收 → 配乐合成 → 海报与交付 |
| **审美系统**「深空仪表」 | 一色一义 7 色板、字体角色、五层视差、每镜 5% 缓推+切镜回弹、SLAM 砸字、白闪+冲击波+震屏、反「没冲击」12 条清单（附可抄代码） |
| **叙事与字幕手册** | 七拍叙事链、主角数字换算链（5 个以内）、字幕硬规则（一行 ≤20 字、停留 ≥ 字数/5+0.8s、`{金}`/`{!玫瑰}` ≤4 次） |
| **自带 2D 引擎** `engine/` | `render.py` 逐帧渲染 + `audio.py` 混音 + `vk.js / vk-kit.js`（`VK / fr / VKit` API）+ 字体；速查与踩坑表见 `references/engine-cheatsheet.md` |
| **音乐分析方法** | 一条命令输出：能量七段 / 重音踩点 / 频谱质心 / BPM 类型（节拍型 vs 呼吸型）/ 自动分段；如何把高潮钉在音乐最响段；配乐一次性（`apad`）不循环 |
| **Blender 3D 管线** | 只做 1 块 4 秒无缝循环 Plate（1920×1080/30fps/120 帧/纯黑底/无字/无 bloom）；Blender 5.3 七个坑、接入 `film.js` 与回退、给子 agent 的任务书 |
| **验收协议** | 一张 sheet 看 6–10 帧；每轮列全问题再批量改；`ffprobe`/`check_audio.py` 验收规格与尾部静音；哪些「失败」其实是环境 flaky |
| **341 种代码动画风格提示词库** | 随仓库附带的离线风格库（A–G 带参考实现 / M 动态风格 / K 卡通 / Z 中国风 / H 版式 / L / V / X / R / O 奥斯卡 98 部），带检索脚本与「按用途精选」 |
| **8 种片子模板** | 科普、数据、时间线、产品发布、金句 MV、教程、国风、竖屏——各自的叙事壳 / 时长 / 色板 / 风格 / 引擎件 |
| **8 个脚本** | 开工体检 / 建工程 / 音乐分析 / 音频验收 / 风格检索 / 维基搜图下图记许可 / 海报排版 / 新片骨架 |
| **省额度手册** | 文档先行、`film.js` 一次写完、渲染 ≤2 遍、重活派子 agent、反模式清单 |

---

## 🚀 安装（克隆即用，无需任何技能平台）

要求：**Python 3.9+、ffmpeg、Chrome 或 Chromium**。macOS / Linux / Windows 均可。

```bash
git clone https://github.com/H1-9264/vibe-film-studio.git
cd vibe-film-studio
pip install -r requirements.txt          # playwright Pillow numpy scipy
# 浏览器：系统装有 Chrome/Chromium 即可；没有就装一个 Playwright 自带的：
#   python -m playwright install chromium
# ffmpeg：Windows `winget install Gyan.FFmpeg` ｜ macOS `brew install ffmpeg` ｜ Linux `sudo apt install ffmpeg`

python scripts/preflight.py              # 5 秒体检：全部 ✓ 就开工
```

`preflight.py` 逐项检查并给修复命令：Python、playwright/Pillow/numpy/scipy、ffmpeg/ffprobe、浏览器、自带 `engine/` 与字体、Blender（可选）、341 风格库、脚本完整性。
渲染时 `engine/render.py` 会先用系统 Chrome，启动失败自动回退 Playwright Chromium；可用环境变量 `FILM_BROWSER=chrome|chromium` 强制指定。

> **可选**：如果你在用 WorkBuddy，可以把仓库放到 `~/.workbuddy/skills/vibe-film-studio` 当技能用；不放也能独立运行。

---

## ⚡ 快速开始

```bash
SK=.                                   # 或 SK=/path/to/vibe-film-studio（仓库根目录）

python $SK/scripts/preflight.py                                  # 体检
python $SK/scripts/new_project.py  ~/films/my-film --world C     # 建工程：index.html + film.js 骨架 + plan.md/storyboard.md/design.md/credits.md 模板
python $SK/scripts/style_search.py --q 星空 粒子 --limit 12      # 从 341 风格库里挑 2–4 个
python $SK/scripts/analyze_music.py "my-bgm.mp3" --seg 10        # 音乐分析（片长/能量段/重音/BPM）
python $SK/scripts/fetch_wikimedia.py search "GPS satellite"     # 搜真实可商用图（并记许可）
```

然后按 [`SKILL.md`](SKILL.md) 的 P0–P9 九阶段走。每一步该读哪份参考、过什么闸门、敲什么命令都写好了。
**任意编码 Agent 都能接**：把仓库指给它说「读 SKILL.md，按 vibe-film-studio 流程做一条关于 XX 的 2 分钟科普短片，配乐用这份文件」即可。

渲染命令速记（`$SK` = 仓库根目录）：

```bash
python $SK/engine/render.py ~/films/my-film --sheet 16          # 16 帧拼图（验收）
python $SK/engine/render.py ~/films/my-film --jobs 4            # 全片 4 路并行 → renders/raw.mp4
python $SK/engine/render.py ~/films/my-film --events            # 导出音效事件表
python $SK/engine/audio.py  ~/films/my-film --bgm bgm_once.wav -8   # 合成配乐 → renders/final.mp4
```

---

## 📁 目录结构

```
vibe-film-studio/
├── SKILL.md / SKILL.en.md         ← 入口（九阶段路由 + 三条主线 + 7 条审美铁律；英文版指南）
├── README.md · README.{en,zh-TW,ja,ko,es,fr,de}.md   ← 8 种语言说明
├── LICENSE / requirements.txt
├── engine/                        ← 自带 2D 引擎（克隆即用，无需外部技能）
│   ├── render.py                  逐帧 seek→截图→ffmpeg；--stills/--sheet/--motion/--clip/--jobs/--events/--serve
│   ├── audio.py                   事件音效 + 配乐合成
│   ├── vk.js / vk-kit.js          Canvas 2D 引擎 API（VK / fr / VKit）
│   ├── index.html                 新工程模板
│   ├── fonts/                     6 套字体（Noto SC / Lora / JetBrains Mono / Cormorant / Courier Prime，OFL）
│   └── PROVENANCE.md / LICENSE    来源与许可（源自 MIT 的 vibe-knowledge-film，已内联并做跨平台浏览器回退）
├── references/
│   ├── workflow.md                ← 九阶段 SOP：命令 / 产出 / 闸门 / 返工点对照表
│   ├── aesthetics.md              ← 深空仪表审美：7 色板 / 字体 / 运镜 / SLAM / 反 v1 清单 + 代码
│   ├── narrative.md               ← 七拍叙事 / 数字链 / 字幕规则 / 事实与出处
│   ├── use-cases.md               ← 8 种片子模板（科普/数据/时间线/产品/金句/教程/国风/竖屏）
│   ├── engine-cheatsheet.md       ← 引擎 API 速查（VK / fr / VKit）+ 踩坑表 + 最小模板
│   ├── music.md                   ← 音乐分析 / 对齐 / 可商用来源 / 混音 / 一次性配乐
│   ├── blender.md                 ← Plate 规格 / 命令 / Blender 5.3 踩坑 / 接入 / 子 agent 任务书
│   ├── qa.md                      ← 验收节奏 / 检查清单 / 问题→修法 / 规格验收
│   ├── cost-saving.md             ← 省额度与省时间手册（token/渲染次数预算、反模式）
│   └── styles-341.md              ← 341 风格库：分类 / 检索 / 按用途精选 / 接入 / 许可
├── scripts/
│   ├── preflight.py               ← 开工体检（依赖/引擎/字体/浏览器/Blender/风格库）
│   ├── new_project.py             ← 一键建工程（调 new_film.py + 目录 + 4 份模板）
│   ├── new_film.py                ← 生成 index.html + film.js 骨架（C 夜曲 / B 寓言）
│   ├── analyze_music.py           ← 音乐：能量表/重音/质心/BPM/自动分段
│   ├── check_audio.py             ← 逐秒响度（验收配乐停点、尾部静音）
│   ├── style_search.py            ← 341 风格库检索（--q/--cat/--show/--random）
│   ├── fetch_wikimedia.py         ← Wikimedia Commons 搜图/下图/记许可
│   └── make_poster.py             ← 1920×1080 封面排版（金色渐变标题 + 钩子 + credits）
├── assets/
│   ├── templates/                 ← plan / storyboard / design / credits 四份填空模板
│   ├── blender/                   ← 验证过的 Blender 场景库：plate_lib.py / blender_plates.py / make_earth_grade.py
│   └── styles341/                 ← 341 种风格提示词库（md + 193 张静帧 + 离线挑选页 + 许可）
└── examples/
    └── relativity/                ← 真实成品《相对论 · 你的导航》：film.js / design.md / plan.md / storyboard.md / overview.md
```

---

## 🎬 示例：一条 139 秒科普短片是怎么来的

`examples/relativity/` 是《相对论 · 你的导航》的完整文字资料（成片 139s，1080p）：

- **选题**：GPS 为什么离不开相对论？——卫星钟每天慢 7μs（狭义）、快 45μs（广义）→ 净快 38μs → × 光速 ≈ 每天漂 11 公里 → 工程师把钟调慢 4.57 mHz
- **音乐**：《Ambient Cinematic》（NastelBom，Pixabay）133.3s；分析后划 7 段，高潮段 70–105s 正好压住「38 微秒 × 光速 = 11 公里/天」
- **视觉**：「深空仪表」7 色板；NASA 阿波罗 17 号「蓝色弹珠」贴图巨地球；SLAM 砸字 + 白闪 + 冲击波 + 震屏；片中出现爱因斯坦 1921 肖像、GPS 卫星照片、NIST-F2 原子钟照片
- **3D**：Blender 5.3 + OptiX 渲染 1 块 4 秒无缝循环 Plate（120 帧）用于开场与回场金句
- **片尾**：4 条参考文献（含 Ashby 2003 DOI）+ 4 条图片来源 + 音乐署名 + 「示意·非按比例」
- **产物**：`film.js`（592 行）、`design.md`（724 行设计书）、`plan.md`、`storyboard.md`、`overview.md`（事实表）

---

## 🎨 341 风格库说明与许可

- `assets/styles341/` 来自用户提供的开源合集《代码动画 · 341 种风格提示词》（`风格挑选.html` 可双击离线浏览）。
- 用法：`python scripts/style_search.py --q 关键词` 或 `--show A3` 看完整提示词与参考实现；按用途精选见 `references/styles-341.md`。
- **许可**：原创整理部分免费使用、可免费转发；**禁止包装成课程 / 付费 skills / 任何收费产品出售**。来自开源项目的部分（L / V / X 类）保留各自许可，见 `assets/styles341/许可与来源.md` 与 `assets/styles341/第三方许可/`。
- 本仓库中该库仅作免费分享；若你二次分发，请保留 `assets/styles341/` 下的说明与许可文件。

## 许可

- 本仓库原创部分（SKILL 文档、scripts、templates、blender 场景库、示例代码与文档）：**MIT**，见 [`LICENSE`](LICENSE)。
- `engine/`：MIT（源自 vibe-knowledge-film），见 `engine/LICENSE`；`engine/fonts/` 为 SIL OFL，见 `fonts/OFL-*.txt`。
- `assets/styles341/`：遵循其自身许可（见上），不适用 MIT。

## 致谢

- 2D 渲染引擎：`vibe-knowledge-film`（MIT，已随本仓库内联于 `engine/`）
- 参考灵感：`vibe-knowledge-open`（Vibe 知识大赏开源版）、`bang-motion`（反 PPT 动效方法）
- 素材：NASA（阿波罗 17 号 Blue Marble）、Wikimedia Commons、NIST（均公有领域/CC，片尾署名）
- 风格库作者与开源项目：见 `assets/styles341/许可与来源.md`
