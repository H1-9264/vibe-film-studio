# 341 风格提示词库 · 怎么查、怎么挑、怎么用

> 来源：用户提供的《代码动画 · 341 种风格提示词》（免费开源，禁止包装成付费课程/付费 skills 出售）。
> 整库已随本 skill 放在 `assets/styles341/`，可离线用：双击 `assets/styles341/风格挑选.html`（按类别筛、看静帧、看提示词、导出清单）。
> 原文件：`assets/styles341/说明.md`、`许可与来源.md`、`第三方许可/`。

---

## 1. 库里有什么

| 类别 | 数量 | 是什么 |
|---|---|---|
| **A–G 代码样片** | 26 | 字（A1 字雨、A3 大字冲击…）、粒子与光尘（B1–B5）、线与墨（C1–C4）、光与天气（D1–D4）、图形与纸（E1–E3）、讲解（F1 图表生长、F2 关系图、F3 分屏对比）、质感（G1 老胶片、G2 信号故障）——**每种带可直接抄的 Canvas 2D 参考实现**（`S.A3(c,w,h,t,s)`）+ 193 张静帧 |
| **M 动态风格** | 40 | 整段片"怎么动、怎么剪、怎么讲"：M18 3Blue1Brown 式讲解、M21 原理拆解、M23 五幕讲解、M4 一个元素串全片、M5 一镜到底、M33 从一个点拉远到宇宙、M9 情绪弧线、M32 竖屏快节奏… |
| **K 卡通画风** | 38 | 角色/画面长什么样（粉笔黑板、手绘、黏土…） |
| **Z 中国风** | 15 | 水墨、工笔、剪纸、皮影、敦煌、青花、木版画、书法… |
| **H 现成版式** | 12 | 配色 + 字体的整套版式（Biennale Yellow、Blue Professional、Bold Poster…） |
| **L Lemo-Opuscar** | 59 | 开源项目 Lemo-Opuscar 的 59 种完整做法（如 L10 工程方案比较墙） |
| **V mg-styles-15** | 15 | 开源项目 mg-styles-15 的动态风格（V5 3D 渲染、V10 极光与毛玻璃、V14 液态流动、V15 综艺花字…） |
| **X code-video** | 31 | 开源项目 code-video 的 31 种风格（X10 粒子、X12 霓虹、X14 CRT、X17 蓝图、X21 突发新闻…） |
| **R 照参考学来的** | 7 | 赛博朋克等（霓虹雨夜…） |
| **O 奥斯卡 98 部** | 98 | 98 部奥斯卡最佳影片，每部一种画风 |

---

## 2. 检索命令（`scripts/style_search.py`）

```bash
python <skill>/scripts/style_search.py --q 星空 粒子 光 --limit 15    # 关键词（多词 OR 排序）
python <skill>/scripts/style_search.py --cat AG --limit 26            # 26 个带参考实现的代码样片
python <skill>/scripts/style_search.py --cat M                        # 动态风格
python <skill>/scripts/style_search.py --show A3                      # 看完整提示词 + 参考 JS + 静帧路径
python <skill>/scripts/style_search.py --random --cat AG              # 随机抽一条找灵感
python <skill>/scripts/style_search.py --q 讲解 --has-still           # 只搜带静帧的
```
- 类别参数：`A B C D E F G`（单字母）或 `AG`（全部样片）/ `M / K / Z / H / L / V / X / R / O`
- 索引：`assets/styles341/styles_index.json`（341 条：id / 名称 / 长什么样 / 适合 / 关键词 / 路径 / 静帧路径）
- 静帧：`assets/styles341/风格提示词/<分类目录>/<id>_<名>.jpg`

---

## 3. 按用途挑（本 skill 的精选捷径）

| 你想做 | 推荐组合（ID） |
|---|---|
| **科普 · 机制讲解（本 skill 主路线）** | `A3 大字冲击`（砸字）+ `B2 萤火光尘`（金点母题）+ `C4 涟漪`（冲击波）+ `M18 3Blue1Brown 式`（讲解结构）+ `M21 原理拆解` + `M33 从一个点拉远到宇宙`（开场） |
| **开场钩子（前 10 秒）** | `M33 从一点拉远到宇宙`、`A3 大字冲击`、`B3 粒子聚形`、`A5 字散了再聚`、`D4 天亮` |
| **数字/数据解说** | `F1 图表生长`、`F3 分屏对比`、`K.odometer` 滚数 + `M24 四段式发布片`、`X25 天气预报`、`X27 体育直播`（数据条风格） |
| **金句 / 情绪爆发** | `A1 字雨`、`A2 光标打字`、`A4 字的隧道`、`G2 信号故障`、`B5 呼吸的圆`、`M9 情绪弧线` |
| **产品 / 科技发布** | `M6 苹果发布会风`、`H3 Blue Professional`、`V10 极光与毛玻璃`、`X17 蓝图`、`V8 赛博朋克 HUD` |
| **历史 / 时间线** | `M20 时间线·历史`、`X19 纪录片`、`G1 老胶片`、`E2 剪纸层叠`、`X21 突发新闻` |
| **中国风** | `Z1 水墨`、`Z5 剪纸`、`Z7 皮影`、`Z10 木版画`、`Z8 敦煌` + `M30 东方意境` |
| **竖屏短视频** | `M32 竖屏快节奏 POV`、`V15 综艺花字`、`M7 极简卡点`、`A3` |
| **温馨 / 教育 / 儿童** | `K` 卡通画风、`E1 极简几何`、`E2 剪纸层叠`、`V3 扁平矢量`、`X23 绘本` |
| **一镜到底 / 连续世界** | `M5 一镜到底`、`M4 一个元素串全片`、`M38 一个形状变到底`、`M36 破框` |

> 用法：**先挑 1 个"主视觉基调" + 1–2 个"动效语法" + 0–1 个"版式/配色"**，不要多于 4 个。
> 每个风格只借 1 个招式（比如只借 A3 的"逐词砸入 + 背景随击打闪亮"，不要连它的文案/配色一起搬）。

---

## 4. 怎么把风格提示词接到本引擎上

- 库里 A–G 的参考实现是**自包含 Canvas 2D**：`S.A3 = (c, w, h, t, s) => {...}`，`c` 是 `canvas.getContext('2d')`。
  在本引擎的镜头函数里可以直接调：`S.A3(fr.x, W, H, t, state)`（`fr.x` 就是 2D context），或把核心几行动效逻辑抄进你的镜头里（更可控，推荐）。
- 它们用到的小工具（`rng / clamp / mixHex / glowDot / PARENT / SERIF / SANS`）在同目录 `A-G_代码样片/_公共函数.js`。
- M / K / Z / H / V / X / L / O 类是"文字描述型提示词"：把它的提示词当**设计指令**读，把要点翻成 `aesthetics.md` 的语法（色彩/字体/镜头/节奏），不要整段塞进代码。
- 风格库与本引擎的对应关系：
  - 底色 → `fr.look.bgo` / `fr.look.under`
  - 字 → `fr.text / fr.chars`（字体键 `serif* / sans* / latin* / lora / mono / type`）
  - 粒子/光 → `fr.spark / fr.comet / fr.glow`
  - 划像/故障 → `fr.look.post` + `K.sepia / K.noiseOverlay`
  - 节奏 → `SUBS` 的时间 + `T` 表

---

## 5. 许可与署名

- `assets/styles341/许可与来源.md`：整理/自制的部分 **免费使用、转发也请免费分享；禁止包装成课程、付费 skills 或收费产品出售**。
- L / V / X 类来自开源项目，各自许可见 `assets/styles341/第三方许可/`（Lemo-Opuscar_LICENSE.txt / code-video_LICENSE.txt / mg-styles-15_LICENSE.txt）——如果成片大量使用其风格，建议在片尾或说明里注明来源项目名。
- 本 skill 只是把该库打包进个人本地工作流，不对外售卖。

---

## 6. 延伸参考（做片时可再翻）

| 资源 | 有什么可取 |
|---|---|
| `github.com/henrychen8888/vibe-knowledge-open` | 官方 Vibe 知识大赏开源版：44 套风格 / 25 个画面组件 / GLSL 着色器与后期 / OCR 回读质检；本地副本 `D:/Users/admin/Desktop/Work/2work/vibe-knowledge-open/`（`styles/starfield`、`keynote`、`aurora`、`darkmath` 等） |
| `github.com/bangtutorial/bang-motion` | 「反 PPT」动效方法：push-through 纵深、巨大裁切字、文字砸进画框、镜头真的移动、连续世界不切场 |
| 本地旧工程 `gps-v2/`（成品） | `film.js`（完整 592 行）、`design.md`（视觉设计书 672 行）、`storyboard.md`、`plate_lib.py` 可直接对照 |
| 本地 `gps-relativity/` | 一版旧稿与 `overview.md` 事实表、`analyze_music.py` 早期版本（对照用） |
