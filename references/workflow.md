# 完整工作流 SOP · 从一句话需求到成片 + 海报

> 目标：**又快又省额度**地做出「Vibe 知识大赏」级别的代码动画短片。
> 原则：**先定死（plan/storyboard/design），再一次性写码，再用截图小步验收，最后只渲一遍全片。**
> 任何一步返工都要回到文档层改，不要在代码里盲改。
> 路径约定：`<SKILL>` = 本仓库根目录（如 `~/vibe-film-studio`）；引擎在 `<SKILL>/engine/`，字体、风格库、模板都在仓库内，克隆即用。

---

## 0. 路线图总览（一条 2 分钟片 ≈ 9 个阶段）

| 阶段 | 产出 | 谁做 | 典型耗时 | 省额度要点 |
|---|---|---|---|---|
| P0 立项 | 一句话定位 / 选风格 | 主 agent | 2 分钟 | 用 `style_search.py` 3 次内定风格 |
| P1 选题与事实 | 事实表 + 出处 + 素材清单 | 主 agent（可 WebSearch） | 5–10 分钟 | 只搜 2–3 轮；每数字都有出处 |
| P2 音乐先行 | `audio/` + plan.md §2 能量表 | 主 agent + `analyze_music.py` | 3 分钟 | 一条命令输出全部分析 |
| P3 叙事 + 分镜 | `storyboard.md` | 主 agent | 5–10 分钟 | 模板填空，不写废话 |
| P4 视觉设计 | `design.md`（色板/运镜/分镜细化） | 可派子 agent「视觉总监」 | 并行 | 子 agent 独立上下文，不占主会话额度 |
| P5 资产 | `assets/` 真实图 + 贴图 + `renders/plates/` | 主 agent + 子 agent「3D 美术」 | 并行 | 3D 只渲 1 块 4s 循环板 |
| P6 写码 | `film.js`（整个文件一次写完） | 主 agent | 10–15 分钟 | 一次 Write，不增量拼 |
| P7 验收迭代 | `review/*.png` → 修 → 再截图 | 主 agent | 3–4 轮 × 2 分钟 | 一张 sheet 看 6–10 帧，问题攒齐一次改 |
| P8 成片 | `renders/final.mp4` | 主 agent | 5–8 分钟后台 | 全片只渲 2 次以内；`--jobs 4` |
| P9 交付 | final + 海报 + 日志 | 主 agent | 3 分钟 | 海报脚本一条命令 |

**总预算目标：一条片 < 90 分钟、主会话 < 1 次上下文。** 超出说明某阶段在返工。

---

## P0 · 立项与分流（2 分钟）

问清 / 默认设定（用户没说就按默认，不要卡住问）：

| 维度 | 选项 | 默认 |
|---|---|---|
| 目的 | 科普知识 / 产品发布 / 情绪金句 / 数据解说 / 历史时间线 | 科普知识 |
| 时长 | 30s / 60s / 120–140s / 更长（拆章） | 跟随配乐长度（约 2:10） |
| 画幅 | 1920×1080 横屏 / 1080×1920 竖屏 | 横屏 |
| 说话方式 | 无旁白读字幕（Vibe 风格）/ 有旁白 + 字幕 | 无旁白，底下一行字幕 |
| 外观 world | `night` 夜曲（深空、发光、抽象机制）/ `flat` 平涂（纸感、寓言、生活） | 科普选 night；情绪/故事选 flat |
| 配乐 | 用户给 / 自己选可商用曲 | 用户给就先用；没有就 Pixabay |

**选风格**（可选，2 分钟内）：
```bash
python <SKILL>/scripts/style_search.py --q 星空 粒子 光 --limit 15
python <SKILL>/scripts/style_search.py --cat AG --limit 26      # 26 个带参考实现代码的样片
python <SKILL>/scripts/style_search.py --show A3                 # 看完整提示词 + 参考 JS
```
从结果挑 **2–4 个**，写进 plan.md：`主视觉基调 1 个 + 动效语法 1–2 个 + 版式/配色 0–1 个`。
例如：`A3 大字冲击（砸字）+ B2 萤火光尘（金点母题）+ M18 3Blue1Brown（讲解节奏）+ H 暗底金（版式）`。

**闸门 G0**：能用 ≤ 20 字写出一句「钩子」并含一个反转（"你以为…其实…"）。

---

## P1 · 选题与事实（5–10 分钟）

### 找选题（没给定主题时）
- 搜索词方向：`Nature 2025 冷门 日常`、`PNAS 2025 surprising everyday`、`搞笑诺贝尔奖 2025`、`PRL 2026 首次观测`、`GitHub physics simulation visualization`
- 选标准：**10 秒内能出现象 + 有反转 + 有硬数字 + 有 DOI/官方出处 + 几乎没人做过动画**
- 生成 5–8 个候选后按"反转强度 / 可视化难度 / 出处硬度"打分，挑 1 个。

### 事实表（写进 `plan.md §1`）
- 3–5 个「主角数字」，每个都要能换算成画面上能演的东西。
  例：`7 μs/天（狭义）`、`45 μs/天（广义）` → `净 38 μs/天` → `× c = 11 km/天` → `调慢 4.57 mHz`。
- 每个数字后面写出处（作者 年份，期刊，DOI/官网链接）。
- 找 1–3 个**真实事件/人物**做落地（年份 + 一句话）。
- 明确哪些是「示意」（片尾标注 `示意动画 · 非按比例`）。

### 素材（真实、高清、可商用）
```bash
python <SKILL>/scripts/fetch_wikimedia.py search "GPS satellite" --limit 10
python <SKILL>/scripts/fetch_wikimedia.py get "File:GPS Satellite NASA art-iif.jpg" --out assets --name gps_sat.jpg --meta assets/CREDITS.md
```
- 来源优先级：**Wikimedia Commons（公有领域 / CC）> NASA / ESA / NIST 官网 > 自己渲染**
- 每张图记录：文件名 / 许可 / 作者 / 链接 → `assets/CREDITS.md`（片尾要用）
- 别在图片搜索 API 上耗时间：**Commons 直链 + Special:FilePath 兜底**最稳；NASA images CDN 常 403。
- 一张好底图 > 十张普通图：地球用 NASA 阿波罗 17 号「蓝色弹珠」这种一眼认得的。

**闸门 G1**：事实表每个数字有出处；能用 30 秒对朋友讲明白；素材许可全部记下。

---

## P2 · 音乐先行（3 分钟）

> 音乐不是"背景"，是**时间骨架**。先分析音乐，再决定片长、段落和踩点。

```bash
python <SKILL>/scripts/analyze_music.py "曲子.mp3" --seg 10
```
把输出抄进 `plan.md §2`：
1. **时长** → 片长（片尾字幕若加 6s，可把配乐 `apad` 成一次性 139s，见 P8）
2. **每 10s 能量表** + **自动分段建议** → 划 7 段叙事（引子/铺垫/反转一/反转二/高潮/落地/收尾）
3. **重音列表** → 踩点锚点表（画面切换、数字砸落、闪光都往这上面落）
4. **BPM 自相关** → 节拍型（可卡点）还是呼吸型（顺能量与乐句，**不要硬卡鼓点**）
5. **频谱质心** → 明暗变化（低=沉/神秘，高=亮/宏大）

配乐来源（可商用）：

| 来源 | 许可 | 署名 | 备注 |
|---|---|---|---|
| Pixabay Music | Pixabay 协议 | 否 | 首选；搜 `ambient cinematic` / `space documentary` / `cinematic ambient` |
| Mixkit | 免费可商用 | 否 | 按 documentary/cinematic 分类 |
| Incompetech (Kevin MacLeod) | CC BY 4.0 | 要 | 片尾写 曲名+作者+协议链接 |
| Free Music Archive / Musopen | 逐曲看 | 看 | 公有领域古典首选 Musopen |

避坑：看到 `NC` 立刻划走；"免费"要落到协议文字；**把曲名/作者/来源/许可写进片尾 credits**。

**闸门 G2**：`plan.md §2` 有能量七段表 + 重音表；高潮段落落在音乐最强区间（通常是全长的 50–80%）。

---

## P3 · 叙事链 + 分镜（5–10 分钟）

用 `assets/templates/plan_template.md` 与 `storyboard_template.md` 填空（`new_project.py` 会自动拷进工程）。

七拍叙事（对齐音乐七段）：
1. **钩子**（0–10s，最安静的引子）：一句反常识 + 观众"自己试一下"的动作
2. **片名**（落在第一个重音）：中文大字 + 副题 + 英文
3. **铺垫**：把问题变成可计算的东西（定位 = 测时间 × 光速）
4. **反转一**（第一次渐强）：机制 A（狭义：飞得快→钟慢 7μs）
5. **反转二**（更亮）：机制 B 反打（广义：引力弱→钟快 45μs）
6. **净效应 → 高潮**（最响段）：两个数字合成 → 换算成一个巨大代价（38μs×c=11km/天）→ 工程师解法（调慢 4.57mHz）
7. **落地 + 收尾**：真实历史事件（1983/2000）→ 手机里的它 → 金句 → 片尾文献/图片来源

分镜规则：
- 2 分钟片 ≈ **15–18 镜**，每镜 **3–8 秒**；每个镜头都必须有一个动词（推、砸、拉出、裂开、扫描、升起）
- 每句字幕能配一个"屏上动作"，做不到就改文案
- 字幕：一行 ≤ 20 汉字；阅读速度 4–5 字/秒，所以 `b - a ≥ 字数/5 + 0.8`；`{词}` 金色，`{!词}` 玫瑰色（全片 ≤ 4 次）
- 高潮镜 = 全片最大视觉（巨型字 + 闪光 + 冲击波 + 震屏），时间对准音乐最响的重音

**闸门 G3**：`storyboard.md` 每行都填满；字幕表直接能贴进 film.js 的 `SUBS`；每个重音都有落点。

---

## P4 · 视觉设计（可并行，派子 agent「视觉总监」）

产出 `design.md`（参考模板见本 skill 的 `aesthetics.md`）。子 agent 任务书写法：
> 你是本片视觉总监。读 `assets/styles341` 里这几条（A3/B2/M18）、读 `plan.md`/`storyboard.md`/`aesthetics.md`。
> 产出 `design.md`：7 色语义色板（每色一个含义）、字体角色、运镜语法、每镜"怎么动"的逐拍描述、3 个王炸镜头（对齐重音）、反 v1 清单。
> 不要写代码。最后 5 行总结。

设计书必须给的硬参数（工程师直接抄）：
- 色板：底 / 白 / 雾 / 金（答案）/ 冰蓝（机制 A）/ 玫瑰（代价）/ 辅色，各带 hex 与用途
- 字体：巨数 / 动能汉字 / 鎏金宋（片名金句）/ 仪表等宽
- 每个重音对应哪一镜、哪个动作
- "王炸镜头"清单（2–3 个，必须落在音乐峰值段）

**闸门 G4**：设计书里每个颜色只有一个含义；每镜都写了"怎么动"；有 ≥ 2 个王炸镜头。

---

## P5 · 资产（与 P6 并行）

```bash
python <SKILL>/scripts/new_project.py <工程目录> --world C     # 骨架 + 空目录 + 模板
```
然后：
- 把 P1 的图片拷进 `assets/`，写好 `assets/CREDITS.md`
- 地球等大贴图：量出圆盘在方图里的位置（PIL/numpy bbox），2D 用 `clip` 圆裁 + 投影
- **3D 镜头（可选）**：把「3D 美术」任务派给子 agent（见 `references/blender.md`）
  - 只做 **1 块** 4 秒无缝循环的 Plate（120 帧 @30fps，1920×1080，纯黑底、无字、无 bloom）
  - 目标落点：开场 0.4–4.5s 与结尾回场（或片名卡背景）
  - 子 agent 先渲 1 张静帧自检 2 轮再渲动画；你拿到后看 1 张 → 通过就用
- 把参考脚本 `assets/blender/`（plate_lib.py / blender_plates.py / make_earth_grade.py）拷进工程

**闸门 G5**：`assets/` 里的每个文件都知道用在哪一镜；许可已记。

---

## P6 · 写 film.js（一次写完，10–15 分钟）

### 文件骨架（顺序固定）
```js
// 1. 解构与常量
const { W, H, clamp, lerp, seg, smooth, ss, E, fade, hash, rng, rgba, mix } = VK;
const K = VKit, P = K.PAL.night;
const GOLD='#FFC857', ICE='#59E0FF', ROSE='#FF3D6E', INK='#F3F6FC', DIM='#8C97B5';

// 2. 时间表 T（所有关键时刻只写这里，挪时间只改一处）
const T = { title: 9.8, ... , end: 133 };

// 3. 字幕 SUBS[]  +  章节 MARKS[]

// 4. 镜头运动：SHOTS[[a,b],...] + camAt(t)（每镜 1.05 缓推 + 切镜回弹）
// 5. 震屏 jitter(t, t0, amp, dur)
// 6. 3D Plate 取帧（PLATE[] 预加载 + plateAt(lt) + 回退）
// 7. 素材：照片预加载 MIMG、地球贴图 ETEX
// 8. 私有画法：earth() / satellite() / clock() / cover() / photoCircle() / photoCard()
// 9. 逐镜函数 shotN(fr, t)  （每镜一个函数，自己管进场退场，用 ss()/fade() 算透明度）
// 10. 片尾 credits(fr, t)
// 11. VK.film({ dur, theme:'night', meta, draw(fr,t){ ... } })
```

### 写作要点
- **所有动画都是 `t` 的纯函数**（不要用帧间状态），这样 `--stills/--sheet/--clip` 任意时刻可截、可乱序渲。
- 用 `ss(t,a,b)`（平滑 0→1）做进出场；`fade(t,a,b,fin,fout)` 做窗口内淡入淡出；`E.outBack/E.outExpo/E.out3` 做砸入。
- 砸字（SLAM）：`lerp(2.0,1,E.outBack(k))` 缩放 + `blur: (1-k)*10` + `a: clamp(k*2.5)`。
- 每镜必动：`camAt(t)` 给整镜 1.03–1.06 的缓推；切镜瞬间 0.13s 的回弹（见 `aesthetics.md` 代码）。
- 图片：模块顶层 `new Image(); im.src='assets/x.jpg'`，画的时候 `if (im.complete && im.naturalWidth) drawImage(...) else 回退矢量`。
- 3D Plate：120 张 `renders/plates/plateA_0001.png` 预加载成数组；取帧 `plateAt(lt) = arr[(i%120)]`；取不到就返回 null 回退 2D。
- 字幕永远最后画：`K.subs(fr, t, SUBS, 'night')`；章节标 `K.chapterMark(fr, t, MARKS, T.end)`。
- 片名卡：`K.titleNight(fr, t - T.title, { zh, sub, en, a, cy })` —— 它自带 0.5→3.3s 聚字、4.6s 副题、5.2s 英文的节奏；**窗口不到 5.5s 就按倍速喂时间**（`(t - T.title) * 1.8`），否则副题出不来。

**闸门 G6**：代码写完整片（含片尾），没有 TODO；`node --check` 式语法自检（或直接跑 `--stills` 看报错）。

---

## P7 · 验收迭代（3–4 轮，每轮 ≤ 2 分钟）

```bash
# 一轮：先拼一张 sheet 看 6–10 个关键时刻（最省额度）
python <SKILL>/engine/render.py <工程> --sheet 2.5 8.5 17.5 30 63 76 89 107 131
```
- 看 sheet 时**一次把所有问题列出来**（编号），然后一批 Edit 改完，再只重截涉及的时刻：`--stills 43 75`。
- 重点检查 5 件事（详见 `references/qa.md`）：① 字幕压不压主体/清不清 ② 有没有空白帧或时间缝 ③ 数字/文字对不对 ④ 每镜有没有在动 ⑤ 有没有元素重叠/跑偏。
- 需要看转场时：`--motion 8.2 10.6`（12 帧拼图）。
- 合成 JPG 缩略图里的字会糊，**别靠 OCR 认字**，可疑就单独 `--stills` 看原图。
- `--det`（确定性自检）在本环境对官方示例也 flaky（随机时刻失败），**不要拿它当阻塞项**（见 qa.md）。
- 全部静帧过关后，可先渲头 30 秒 `--clip 0 30 head` 看动态（可选）。

**闸门 G7**：均匀 `--sheet 16` 全片复检通过；无空白/重叠/错字/静止长镜。

---

## P8 · 音效 + 混音 + 成片（5–8 分钟，后台）

1. **音效事件**（稀疏，5–10 条；别在片头 1–2 秒放突兀音）：
   ```js
   fr.sfx(T.boom, 'thud', { gain: .85 });     // 重物落地
   fr.sfx(T.net + 2.6, 'tock', { gain: .6 }); // 数字/钟"嗒"
   ```
   事件名：`tick / soft / chord / bloom / rise / thud / tock / stamp / shimmer / hush`（详见 `music.md`）
2. **配乐一次性**（避免循环回开头）：
   ```bash
   ffmpeg -y -i "曲子.mp3" -af "apad=whole_dur=139.2" -ar 48000 -c:a pcm_s16le audio/bgm_once.wav
   ```
   配乐自然播完（约 133s）后到 139s（片尾）是静音。
3. **导出事件表 + 全片渲染 + 合成**（一条链，后台）：
   ```bash
   R=<SKILL>/engine
   python $R/render.py <工程> --events
   python $R/render.py <工程> --jobs 4
   python $R/audio.py <工程> --bgm audio/bgm_once.wav -8
   ```
4. **验收**：
   ```bash
   ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height -of default=noprint_wrappers=1 renders/final.mp4
   python <SKILL>/scripts/check_audio.py renders/final.mp4 --from 128 --to 139   # 配乐停没停、尾部静不静
   ```
   - 抽 2–3 帧成片帧复核（`ffmpeg -y -i renders/final.mp4 -ss 8.4 -frames:v 1 review/x.png`）
   - 响度：平均约 -14 ~ -18 dBFS 合理；不要削波（峰值 > -0.5 dB 要压）

**闸门 G8**：`final.mp4` 时长对、1080p、h264+aac、片尾静音、关键帧都正确。

---

## P9 · 交付 + 海报 + 归档（3 分钟）

1. **封面海报**（两步，见 `scripts/make_poster.py` 头部注释）：
   - 临时注释 `film.js` 里的 `K.subs(...)` 与 `K.chapterMark(...)` → `--stills <最佳帧>` → 存 `review/poster_base.png` → **还原 film.js**
   - `python <SKILL>/scripts/make_poster.py --base review/poster_base.png --out poster/cover_1920x1080.png --title … --en … --hook … --credit …`
   - 看一次图：文字别压主体；标题下方英文按字形 bbox 避让
2. **交付清单**（`present_files`）：`renders/final.mp4`（第一）、`poster/cover_1920x1080.png`、可选 `plateA.mp4`、文档
3. **写日志**：在工程里 `LOG.md`（或所用 Agent 平台的工作区笔记）追加 6–10 行（选题/事实/音乐/设计/成片/踩坑/待办）

---

## 附：常见返工点（提前避免）

| 症状 | 根因 | 预防 |
|---|---|---|
| 地球/主体全透明 | 透明度算式写反（`1 - earthDim` 当 dim 恒 0） | 屏幕上看 sheet 验证 |
| 元素全消失 | 贴图异步未加载 / 回退分支没写 | `if (img.complete && img.naturalWidth)` 否则矢量回退 |
| 片名卡只有"点"没字 | `titleNight` 需要 5.2s 才出完副题 | 窗口 ≥ 5.5s，或按 1.8x 喂时间 |
| 高潮字被地球挡住 | 镜头没给主体让位 | 高潮镜缩地球到角落 / 去掉卫星，让数字当唯一主角 |
| 空白帧 | 两镜时间有缝 / 映射写错 | 用 `T` 统一时间；`--sheet 16` 必扫一遍 |
| 字幕看不清 | 亮底上灰字、缺底部压暗 | 底部 200px 渐变 scrim（`rgba(2,5,12,0) → .86`） |
| 整片"平"、"没冲击" | 元素小 / 无运镜 / 色暗淡 / 缺王炸 | 读 `aesthetics.md` 的反 v1 清单 |
| 音频尾段还有声 | 配乐 `stream_loop -1` 循环 | 用 `bgm_once.wav`（apad 到片长） |
| 量静音量出 -15dB | `-ss` 写在 `-i` 前面量错窗口 | 用 `check_audio.py` |
| 字幕/数字被 OCR 认错 | sheet 缩略图糊 | 可疑时看单帧 `--stills` |
