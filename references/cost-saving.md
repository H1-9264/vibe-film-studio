# 省额度 · 省时间手册（让下一次更快更容易）

> 这次《相对论 · 你的导航》走了弯路：film.js 重写了 3 遍、全片渲了 4 遍、Blender 调了 8 轮材质。
> 下面每条都是"下次能省下来"的。**目标：主会话上下文 ≤ 1 次，总时长 ≤ 90 分钟，全片渲染 ≤ 2 遍。**

---

## 1. 上下文额度（token）怎么省

| 做法 | 省在哪 | 细节 |
|---|---|---|
| **文档先行，代码后写** | 不返工 | plan.md / storyboard.md / design.md 写死再写码；改需求改文档，不重写代码 |
| **film.js 一次写完** | 少 1–2 次全文件重写（~600 行） | 分镜精确到秒、函数签名先想好；一次 `Write` 全片，之后只用 `Edit` 改小段 |
| **用 Edit 不用 Write 重写** | 每次省 5–10k token | 定位用 `grep -n "function shot11"` 读 20 行，不读整文件 |
| **子 agent 做重活** | 它们的上下文不计入主会话 | 派：视觉总监（读 4 份风格 + 写 design.md）、3D 美术（Blender 试错）、素材调查 |
| **一张 sheet 看 6–10 帧** | 比 10 次单帧截图省 80% | `--sheet` 拼图一次看全；可疑才 `--stills` 单看 |
| **不要读大文件全文** | 引擎 500 行以上 | 用 `grep -n` 定位函数再读 ±30 行；参考文档只读需要的 section |
| **别重复下载/重复搜** | 省网络与 token | 素材一次拉齐放 `assets/`；搜索结果直接落 `plan.md` |
| **一次搜索解决一个类** | 20 次搜索变 4 次 | 选题 1 次 deep 搜索 + 事实 1 次 deep + 素材 1 次 |

---

## 2. 时间怎么省

| 阶段 | 省法 |
|---|---|
| P1 事实 | 先写事实表骨架，再补 1 次搜索；不要为每个数字搜一次 |
| P2 音乐 | `analyze_music.py` 一条命令出全部（能量/重音/分段/BPM）；不手算 |
| P4 设计 | 派给视觉总监子 agent，你同时写 film.js 骨架或拉素材 |
| P5 3D | 只做 1 块 Plate；先 1 张静帧验证（~10s），通过再 120 帧（后台）；**别做 B/C/D** |
| P6 写码 | 底层构件先写：`jitter`、`camAt`、`photoCircle`、`earth()`、`plateAt()`——各镜只用现成的 |
| P7 验收 | 3–4 轮封顶；每轮一张 sheet + 批量 Edit；最后一轮才跑 `--sheet 16` |
| P8 渲染 | 静帧全过才渲全片；`--jobs 4`（约 6–8 分钟）；**后台跑，同时写海报/日志** |
| 配乐 | 提前生成 `bgm_once.wav`（一条 ffmpeg）；避免"合成完发现循环回开头"再重来 |
| 海报 | 一次导出干净底图（注释 subs/mark）→ `make_poster.py` 一条命令 |

---

## 3. 渲染次数预算（硬指标）

| 渲染 | 次数 | 说明 |
|---|---|---|
| `--stills` | 每轮 2–6 张 | 像素级检查 |
| `--sheet` | 3–5 次 | **不渲染视频** |
| `--clip` 头 30s | 0–1 次（可选） | 只为看动态，非必需 |
| 全片 `--jobs 4` | **≤ 2 次**（第一次定稿前 1 次 + 最终 1 次） | 每次 6–8 分钟 |
| Blender 静帧 | 2–3 张 | 迭代看质感 |
| Blender 序列 | 1 块 120 帧 | 约 7–14 分钟 |

---

## 4. 一次做对的"检查点"清单（按时间顺序）

1. 写钩子前：确认反转 + 数字链（≤ 5 个主角数字）
2. 写分镜前：确认音乐高潮段起点（自动分段落点）
3. 写码前：确认每个镜头的"动词"和"主角字/数"都定了
4. 写完 film.js：先跑 `--stills 2.5` 看有没有语法/引用报错（30 秒）
5. 每镜开写时：写完 `<a>` `<a>` 临界的透明度公式，**手算 t=a, t=a+1, t=b** 三个值
6. 渲染全片前：`--sheet 16` 扫一遍，没空白、没静止段、没重叠
7. 合成前：`audio/events.json` 数量与时刻核对（无片头突兀音）
8. 交付前：`ffprobe` + `check_audio` + 海报看一眼

---

## 5. 反模式（这次犯过 / 容易犯的）

- ✗ 先写代码再想分镜 → 时间对不上音乐 → 全片重排
- ✗ `film.js` 增量补丁写到 300 行发现结构不对 → 重写（花了 3 次）
- ✗ 对着 `--det` 失败反复排查 → 官方例子也挂，白耗 20 分钟
- ✗ 在 JPEG 拼图上"认字" → 看到"乱码"其实是缩略图糊了，代码里是对的
- ✗ 地球透明度改成 `1 - dim` 且 `dim=0` → 地球消失，查了 3 轮
- ✗ 高潮字被 520px 地球挡住 → 重新调整构图，再渲 2 次
- ✗ 配乐 `stream_loop -1` → 片尾又从头播 → 听完才发现，重合成一次
- ✗ 用 `ffmpeg -ss 134 -i final.mp4 -af volumedetect` 量尾段 → 量错窗口，误判"没停"
- ✗ Blender 材质节点反复试错 8 轮（节点名变了 / 大气球盖地球 / 灯光参数）
  → **下次直接抄 `assets/blender/plate_lib.py`**

---

## 6. 复用的资产（skill 里都带）

| 文件 | 直接拿来干嘛 |
|---|---|
| `scripts/analyze_music.py` | 换首歌直接跑 |
| `scripts/check_audio.py` | 成片音量/静音验收 |
| `scripts/style_search.py` + `assets/styles341/` | 选风格、查提示词（341 种，含 193 张静帧） |
| `scripts/fetch_wikimedia.py` | 搜图/下图/记许可 |
| `scripts/make_poster.py` | 海报排版（改参数即可） |
| `scripts/new_project.py` | 建工程骨架 + 模板 |
| `assets/templates/plan_template.md` `storyboard_template.md` | 填空式文档 |
| `assets/blender/plate_lib.py` `blender_plates.py` `make_earth_grade.py` | 已验证的 Blender 场景库 |
| `references/engine-cheatsheet.md` | 引擎 API + 踩坑速查 |
| 旧工程 `gps-v2/film.js`（参考案例） | 看结构、抄构件（`camAt/jitter/photoCircle/earth/plateAt`） |

> 引擎本体在 `~/.workbuddy/skills/vibe-knowledge-film/`（本 skill 依赖它，不重复造轮子）。
