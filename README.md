# Vibe Film Studio · 代码动画短片工作流（Skill）

> 把一句话想法，变成一条 **「Vibe 知识大赏」风格**的代码动画成片 + 封面海报 + 片尾文献。
> 无旁白、读底部一行字幕、屏上把每句话「演」出来。适用于：**科普 / 数据解说 / 历史时间线 / 产品发布 / 情绪金句 / 教程 / 国风 / 竖屏短视频**——同一套流水线，换叙事壳与风格。
>
> 方法论来自真实成品《相对论 · 你的导航》（139 秒科普短片，17 镜，Blender 3D + 2D 引擎混合，见 [`examples/relativity/`](examples/relativity/)）。

---

## ✨ 它是什么

一个 WorkBuddy / Agent 技能（`SKILL.md` + 参考手册 + 可执行脚本 + 风格库），同时也是一个**高质量代码动画的制作 SOP**：

| 你得到的 | 内容 |
|---|---|
| **9 阶段流水线** | 立项 → 事实与素材 → 音乐先行 → 七拍叙事与分镜 → 视觉设计 → 资产（真实图/Blender Plate）→ 一次写完 `film.js` → 截图验收 → 配乐合成 → 海报与交付 |
| **审美系统**「深空仪表」 | 一色一义 7 色板、字体角色、五层视差、每镜 5% 缓推+切镜回弹、SLAM 砸字、白闪+冲击波+震屏、反「没冲击」12 条清单（附可抄代码） |
| **叙事与字幕手册** | 七拍叙事链、主角数字换算链（5 个以内）、字幕硬规则（一行 ≤20 字、停留 ≥ 字数/5+0.8s、`{金}`/`{!玫瑰}` ≤4 次） |
| **2D 引擎速查** | vibe-knowledge-film 的 `VK / fr / VKit` 全套 API、命令行、踩坑表（`titleNight` 5.2s 时间轴、`fr.g` at 是平移原点、透明度写反…） |
| **音乐分析方法** | 一条命令输出：能量七段 / 重音踩点 / 频谱质心 / BPM 类型（节拍型 vs 呼吸型）/ 自动分段；如何把高潮钉在音乐最响段；配乐一次性（`apad`）不循环 |
| **Blender 3D 管线** | 只做 1 块 4 秒无缝循环 Plate（1920×1080/30fps/120 帧/纯黑底/无字/无 bloom）；Blender 5.3 七个坑、接入 `film.js` 与回退、给子 agent 的任务书 |
| **验收协议** | 一张 sheet 看 6–10 帧；每轮列全问题再批量改；`ffprobe`/`check_audio.py` 验收规格与尾部静音；哪些「失败」其实是环境 flaky |
| **341 种代码动画风格提示词库** | 随包附带的离线风格库（A–G 带参考实现 / M 动态风格 / K 卡通 / Z 中国风 / H 版式 / L / V / X / R / O 奥斯卡 98 部），带检索脚本与「按用途精选」 |
| **8 种片子模板** | 科普、数据、时间线、产品发布、金句 MV、教程、国风、竖屏——各自的叙事壳 / 时长 / 色板 / 风格 / 引擎件 |
| **7 个脚本** | 建工程 / 音乐分析 / 音频验收 / 风格检索 / 维基搜图下图记许可 / 海报排版 / 开工体检 |
| **省额度手册** | 文档先行、`film.js` 一次写完、渲染 ≤2 遍、重活派子 agent、反模式清单（把这次走过的弯路写成规则） |

---

## 🚀 安装

```bash
# 1) 放到 WorkBuddy 的用户技能目录
git clone https://github.com/H1-9264/vibe-film-studio.git ~/.workbuddy/skills/vibe-film-studio

# 2) 装依赖（渲染引擎 vibe-knowledge-film + Python 包 + ffmpeg + Chrome）
#    vibe-knowledge-film：~/.workbuddy/skills/vibe-knowledge-film（含 engine/render.py、audio.py、vk.js、fonts/）
pip install playwright Pillow numpy scipy

# 3) 体检（5 秒）
python ~/.workbuddy/skills/vibe-film-studio/scripts/preflight.py
```

`preflight.py` 会逐项显示 ✓/✗ 与修复命令：Python、playwright/Pillow/numpy/scipy、ffmpeg/ffprobe、Chrome、引擎与字体、Blender（可选）、341 风格库。

> 引擎 `vibe-knowledge-film` 是另一个独立技能（提供 2D 逐帧渲染与混音），本 skill 通过 `~/.workbuddy/skills/vibe-knowledge-film/` 或环境变量 `VK_HOME` 引用它，不重复打包字体与引擎。

---

## ⚡ 快速开始

```bash
SK=~/.workbuddy/skills/vibe-film-studio

python $SK/scripts/preflight.py                                  # 体检
python $SK/scripts/new_project.py  ~/films/my-film --world C     # 建工程：index.html + film.js 骨架 + plan.md/storyboard.md/design.md/credits.md 模板
python $SK/scripts/style_search.py --q 星空 粒子 --limit 12      # 从 341 风格库里挑 2–4 个
python $SK/scripts/analyze_music.py "my-bgm.mp3" --seg 10        # 音乐分析（片长/能量段/重音/BPM）
python $SK/scripts/fetch_wikimedia.py search "GPS satellite"     # 搜真实可商用图（并记许可）
```

然后按 [`SKILL.md`](SKILL.md) 的 P0–P9 九阶段走；每阶段该读的参考、要过的闸门、要敲的命令都写好了。

**在 WorkBuddy 里可以直接说**：
> “用 vibe-film-studio 做一条关于「XX」的 2 分钟科普短片，配乐用 〈我给的文件〉。”

---

## 📁 目录结构

```
vibe-film-studio/
├── SKILL.md                       ← 技能入口（九阶段路由 + 三条主线 + 7 条审美铁律）
├── README.md                      ← 本文件
├── LICENSE                        ← MIT（原创部分）
├── references/
│   ├── workflow.md                ← 九阶段 SOP：命令 / 产出 / 闸门 / 返工点对照表
│   ├── aesthetics.md              ← 深空仪表审美：7 色板 / 字体 / 运镜 / SLAM / 反 v1 清单 + 代码
│   ├── narrative.md               ← 七拍叙事 / 数字链 / 字幕规则 / 事实与出处
│   ├── use-cases.md               ← 8 种片子模板（科普/数据/时间线/产品/金句/教程/国风/竖屏）
│   ├── engine-cheatsheet.md       ← 2D 引擎 API 速查（VK / fr / VKit）+ 踩坑表 + 最小模板
│   ├── music.md                   ← 音乐分析 / 对齐 / 可商用来源 / 混音 / 一次性配乐
│   ├── blender.md                 ← Plate 规格 / 命令 / Blender 5.3 踩坑 / 接入 / 子 agent 任务书
│   ├── qa.md                      ← 验收节奏 / 检查清单 / 问题→修法 / 规格验收
│   ├── cost-saving.md             ← 省额度与省时间手册（token/渲染次数预算、反模式）
│   └── styles-341.md              ← 341 风格库：分类 / 检索 / 按用途精选 / 接入 / 许可
├── scripts/
│   ├── preflight.py               ← 开工体检（依赖/引擎/字体/浏览器/Blender/风格库）
│   ├── new_project.py             ← 一键建工程（调 new_film.py + 目录 + 模板）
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
- **产物**：`film.js`（592 行）、`design.md`（724 行设计书）、`plan.md`、`storyboard.md`、`overview.md`（事实表）、`credits`

---

## 🎨 341 风格库说明与许可

- `assets/styles341/` 来自用户提供的开源合集《代码动画 · 341 种风格提示词》（`风格挑选.html` 可双击离线浏览）。
- 用法：`python scripts/style_search.py --q 关键词` 或 `--show A3` 看完整提示词与参考实现；按用途精选见 `references/styles-341.md`。
- **许可**：原创整理部分免费使用、可免费转发；**禁止包装成课程 / 付费 skills / 任何收费产品出售**。来自开源项目的部分（L / V / X 类）保留各自许可，见 `assets/styles341/许可与来源.md` 与 `assets/styles341/第三方许可/`。
- 本仓库中该库仅作免费分享；若你二次分发，请保留 `assets/styles341/` 下的说明与许可文件。

## 许可

- 本仓库原创部分（SKILL 文档、scripts、templates、blender 场景库、示例代码与文档）：**MIT**，见 [`LICENSE`](LICENSE)。
- `assets/styles341/`：遵循上文其自身许可，不适用 MIT。

## 致谢

- 渲染引擎：[vibe-knowledge-film](https://github.com)（WorkBuddy 技能，2D 逐帧引擎与混音）
- 参考灵感：`vibe-knowledge-open`（Vibe 知识大赏开源版）、`bang-motion`（反 PPT 动效方法）
- 素材：NASA（阿波罗 17 号 Blue Marble）、Wikimedia Commons、NIST（均公有领域/CC，片尾署名）
- 风格库作者与开源项目：见 `assets/styles341/许可与来源.md`
