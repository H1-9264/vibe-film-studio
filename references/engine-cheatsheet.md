# 引擎速查 · 自带 2D 引擎（`engine/`）

> 位置：`<SKILL>/engine/`（`<SKILL>` = 本仓库根目录，下面所有命令里的 `$SKILL` 都是它）。引擎随仓库自带（源自 MIT 许可的 vibe-knowledge-film，见 `engine/PROVENANCE.md`），工程里只需 `index.html` + `film.js`。
> 画面是 `t` 的**纯函数**（`seek(t)` 可任意跳），所以能只渲一段、只截几帧、乱序截。

---

## 1. 命令

```bash
R="$SKILL/engine/render.py"
python "$R" <工程>                              # 全片 → renders/raw.mp4（无声）
python "$R" <工程> --jobs 4                     # 全片 4 路并行（长片必用）
python "$R" <工程> --stills 2.5 8.5 17          # 截几帧 → review/s_0002.50.png
python "$R" <工程> --sheet 16                   # 均匀 16 帧拼一张 → review/sheet.jpg
python "$R" <工程> --sheet 2.5 8.5 17.5 30      # 指定时刻拼一张
python "$R" <工程> --motion 8.2 10.6            # 一段内 12 帧 → review/motion_8.2-10.6.jpg（看转场）
python "$R" <工程> --clip 0 30 head             # 只渲一段 → renders/head.mp4
python "$R" <工程> --events                     # 导出音效事件表 → audio/events.json
python "$R" <工程> --det                        # 确定性自检（本环境 flaky，见 qa.md）
python "$R" <工程> --serve                      # 本地预览 http://127.0.0.1:8765/?play

A="$SKILL/engine/audio.py"
python "$A" <工程>                              # 读 events.json → audio/score.wav → renders/final.mp4
python "$A" <工程> --bgm 曲子.mp3 [-8]          # 配乐垫底（默认 -8 dB）+ 事件音
python "$A" <工程> --bgm audio/bgm_once.wav -8  # 一次性配乐（不循环）
python "$A" <工程> --wav-only                   # 只出 wav

python "$SKILL/scripts/new_film.py" <工程> --world C   # 建骨架（C 夜曲 / B 寓言）；或 scripts/new_project.py
```
> 用本 skill 的 `scripts/new_project.py <工程> --world C` 更省事：它顺便建好 `assets/ audio/ renders/ renders/plates/ review/ poster/` 并拷入 `plan.md` / `storyboard.md` 模板。

---

## 2. 全局工具（来自 `vk.js`，在 film.js 里可直接用）

```js
const { W, H, clamp, lerp, seg, smooth, ss, E, fade, hash, rng, rgba, mix, noise1 } = VK;
const K = VKit, P = K.PAL.night;
```
| 名字 | 作用 |
|---|---|
| `ss(t, a, b)` | **最常用**：t 在 [a,b] 内平滑 0→1（进场/退场/进度） |
| `seg(t, a, b)` | 线性 0→1 |
| `fade(t, a, b, fin=.5, fout=.5)` | [a,b] 窗口内淡入淡出（带包络） |
| `E.out3(x) / E.outExpo(x) / E.outBack(x, s=1.4) / E.lin(x)` | 缓动（砸入用 outBack/outExpo，拉出用 out3） |
| `hash(n)` / `rng(seed)` | 确定性随机（**永远别用 Math.random**，否则 --det 与并行渲染不一致） |
| `mix('#a','#b',k)` / `rgba('#hex', a)` | 混色 / 带透明色 |

`VK.film({ dur, theme:'night', meta:{}, draw(fr, t){...} })`：入口。`fr` 是画框对象，`t` 是当前秒。

---

## 3. `fr` 画框 API

### 3.1 分组 / 变换
| 调用 | 说明 |
|---|---|
| `fr.g({ a, add, blend, at, rot, s, blur, clip }, () => {...})` | 包一层 save/restore。`a` 透明度，`at:[x,y]` **平移原点**（不是缩放中心！），`s` 缩放（数组或单值），`blur` 像素模糊，`add` 加法混合 |
| `fr.layer({ a, add, blur, s, at, rot, cx, cy }, () => {...})` | 先画到临时画布再整体合成（整组一起淡/糊/缩；缩放中心是 `cx,cy` 默认画面中心） |
| 原生 ctx | `fr.x` 是 CanvasRenderingContext2D；需要绕中心缩放就 `x.translate(cx,cy); x.scale(z,z); x.translate(-cx,-cy)` |

### 3.2 光
| 调用 | 说明 |
|---|---|
| `fr.glow(x, y, r, color, a)` | 径向光晕 |
| `fr.spark(x, y, r, color, a)` | 光点（白核 + 两层色晕，金点母题用这个） |
| `fr.comet(x, y, len, r, color, a, ang)` | 带彗尾的光点（卫星尾迹/信号光束） |
| `fr.flash(a, color)` | 全屏叠色（通常在 `K.flash` 里用） |

### 3.3 线与形（`o` 通用字段：`color, w, a, fill, add, glow, glowA, grad, dash, cap`）
| 调用 | 说明 |
|---|---|
| `fr.line(x1, y1, x2, y2, o)` | 直线（`dash:[6,8]` 虚线） |
| `fr.poly(pts, o)` | 折线/多边形；`o.k` 0..1 只画前面一段（线条"长出来"） |
| `fr.path(d, o)` | SVG path 字符串 |
| `fr.circle(cx, cy, r, o)` / `fr.ellipse(cx, cy, rx, ry, o)` | 圆/椭圆（`o.fill` 填充，`o.color` 描边，`o.r0/r1` 无；`o.a0/o.a1` 角度范围同上） |
| `fr.arc(cx, cy, r, a0, a1, o)` | 弧线（进度环、钟面刻度） |
| `fr.rect(x, y, w, h, o)` | 矩形（`o.r` 圆角） |
| `fr.grad(x0,y0,x1,y1, [[k,'#c'],...])` | 线性渐变对象（给 `fill` 用） |
| `fr.rgrad(cx,cy,r0,r1, [[k,'#c'],...])` | 径向渐变对象（给 `fill` 用） |
| `fr.along(pts, k)` | 折线上 k 处的 `[x, y, angle]` |

> `_paint` 规则：`o.fill` 先填，`o.color`/`o.stroke` 再描；`o.a` 同时作用于两者；`o.add` 加法混合（发光叠层）。

### 3.4 字
`fr.text(str, x, y, o)`：`o = { font, size, color, a, track, align:'c'|'l'|'r', grad, glow, glowA, glowColor, blur, shadow, shadowBlur, shadowY, stroke, strokeW, add }` → 返回宽度。
`fr.chars(str, x, y, o, per)`：逐字画；`per(i, c) → { a, blur, dy, color, glow, s }`（逐字显影/打字/高亮）。
`fr.measure(str, o)` / `fr.layout(str, x, o)`：量宽 / 取每个字的位置。
`font` 键：`serif serifm serifr serifl serifx serifh`｜`sans sansm sansr sansh`｜`latin latinl latinm latini latinim`｜`lora lorar`｜`mono type`。
> 字在 `y` 方向是 `middle` 基线（`base` 可改）。

### 3.5 声音
`fr.sfx(时刻, 事件名, {gain, root, dur, ...})`：只在 `--events` 时被收集。
事件名：`tick / soft / chord / bloom / rise / thud / tock / stamp / shimmer / hush`。
`VK.film` 的 `meta`：`{ title, root, noise:[[起,止,强度]], silence:[[起,止]], drone:0..1 }`。

### 3.6 `fr.look`（每帧可改的背景/后期）
```js
fr.look.bloom = .6;                                // 辉光 0..1（夜曲 0.5–0.7）
fr.look.grain = .05;                               // 颗粒
fr.look.bgo = { stars: .25 + 1.0*st, tint:'#0A1730', core: 1 };  // 夜空底
fr.look.under = x => { /* 画在底之上、内容之下：地球 / Plate / 底部压暗 */ };
fr.look.post = (out, t) => { /* 全幅后期 */ };
```

---

## 4. `VKit`（`K.*`）套件

| 调用 | 说明 |
|---|---|
| `K.subs(fr, t, SUBS, 'night')` | 字幕（**永远最后画**）。`SUBS` 每项 `{a, b, zh, en}`；`zh` 里 `{词}` 金色、`{!词}` 玫瑰色。night 样式：`serifr 41px / track .12 / y 939`，英文 `lora italic 29px / y 995` |
| `K.chapterMark(fr, t, MARKS, end)` | 左上章节标 `MARKS = [{t, no:'00', zh:'序', en:'PROLOGUE'}, ...]` |
| `K.titleNight(fr, lt, { zh, sub, en, a, cy })` | 星光聚字片名卡。**自带时间轴：0.5–3.3s 聚字，4.6s 副题，5.2s 英文** → 窗口 < 5.5s 就 `lt * 1.8` 加速喂 |
| `K.odometer(fr, x, y, from, to, k, { size, grad })` | 数字滚轮（11 位频率数字变化神器） |
| `K.hudYear(fr, t, chapters, end)` | 右下 HUD 年份 |
| `K.flash(fr, t, t0, { fall, color, peak })` | **以 t0 为中心的白闪**（自动衰减） |
| `K.ripple(fr, t, t0, cx, cy, { r0, r1, dur, color })` | 从 t0 开始的冲击波环（加法混合） |
| `K.seal / K.rays / K.dustText / K.titleGilt / K.numberLine / K.gauge / K.die / K.meander / K.bellPts` | 鎏金/寓言世界用（夜曲一般用不到） |
| `K.PAL.night` | `{ ink, sub, en, label, gold, goldLo, ice, iceHi, iceLo, rose, crimson, deep, violet }` |
| `K.track(keys, t)` | 关键帧插值 `keys=[[t,v],...]` |
| `K.dips(t, times, half)` | 在若干时刻压暗（配合 `fr.look.bloom`） |
| `K.sepia / K.noiseOverlay` | 全幅后期（旧片/故障） |

---

## 5. 最小 film.js 模板

```js
(function () {
'use strict';
const { W, H, clamp, lerp, seg, smooth, ss, E, fade, hash, rng, rgba, mix } = VK;
const K = VKit, P = K.PAL.night;
const GOLD = '#FFC857', ICE = '#59E0FF', ROSE = '#FF3D6E', INK = '#F3F6FC', DIM = '#8C97B5';

const T = { open: 0.4, title: 9.8, titleEnd: 13.6, boom: 70, end: 133 };

const SUBS = [
  { a: 0.8, b: 4.2, zh: '你以为是卫星在导航，', en: 'You think it\'s the satellites.' },
];
const MARKS = [
  { t: 0, no: '00', zh: '序', en: 'PROLOGUE' },
  { t: 13.6, no: '01', zh: '测时间', en: 'TIME' },
];

const SHOTS = [[0, 4.5], [4.5, 9.8], [9.8, 13.6], [13.6, 133]];
function camAt(t) {
  let i = 0; while (i < SHOTS.length - 1 && t >= SHOTS[i][1]) i++;
  const a = SHOTS[i][0], b = SHOTS[i][1], u = clamp((t - a) / (b - a));
  let z = 1 + 0.05 * u; const k = t - a;
  if (k >= 0 && k < .6) z += .045 * Math.exp(-k / .13);
  return z;
}

function drawScene(fr, t) { /* ... 各镜 ... */ }

VK.film({
  dur: T.end, theme: 'night', meta: { title: '片名' },
  draw(fr, t) {
    fr.look.bloom = .6;
    fr.look.bgo = { stars: .25 + 1.0 * ss(t, .1, 1.2), tint: '#0A1730', core: 1 };
    fr.look.under = x => { /* 底部压暗 / 3D Plate / 地球 */ };

    const x = fr.x; x.save();
    const camZ = camAt(t);
    x.translate(960, 540); x.scale(camZ, camZ); x.translate(-960, -540);
    drawScene(fr, t);
    x.restore();

    K.flash(fr, t, T.boom, { fall: .5, color: '#FFE7B0', peak: .3 });
    K.chapterMark(fr, t, MARKS, T.end);
    fr.sfx(T.boom, 'thud', { gain: .85 });
    K.subs(fr, t, SUBS, 'night');
  },
});
})();
```

---

## 6. 踩过的坑（血泪，务必看）

| 坑 | 现象 | 正解 |
|---|---|---|
| `titleNight` 自带 5.2s 时间轴 | 4 秒窗口里只有星点在转、没字 | 窗口给 ≥ 5.5s，或 `lt * 1.8` |
| `fr.g` 的 `at` 是平移原点 | 缩放跑偏 | 绕中心缩放用原生 `translate/scale/translate` |
| 透明度写反 | `globalAlpha = 1 - earthDim` 但 `earthDim` 全是 1 → 地球消失 | 用 `--sheet` 眼见为实；透明度公式写完自测边界（t=0, t=∞） |
| 异步图片 | 同一时刻两次截图不同（一次有图一次没图） | 顶层 `new Image()`，画时 `if (im.complete && im.naturalWidth)` 否则走矢量回退 |
| `--det` 报 NOT deterministic | 官方例子 `fold_C` 也挂 → 环境 flaky | 别阻塞；用 `--sheet` 目视 |
| 片段时间缝 | 两镜 `[a,b)` 有 0.5s 没人画 → 空白帧 | 时间统一放 `T`，每镜区间写 `t >= T.x && t < T.xOut + .5` |
| 高潮字被地球挡 | 地球 R=520 在画面中间 | 高潮镜把地球缩到角落或直接不画，让字成唯一主角 |
| 字在亮底上看不清 | 字幕灰白压亮地球 | `look.under` 里加底部 390px 渐变压暗 |
| 字幕被 `x.save` 的 transform 影响 | 字幕跟着镜头缩放/抖 | `K.subs` 在 `x.restore()` 之后调用 |
| `K.flash` 语法 | 写成 `fr.flash(...)` 不生效 | 是 `K.flash(fr, t, t0, {...})` / `K.ripple(fr, t, t0, cx, cy, {...})` |
| 逐帧状态 | 画面依赖上一帧 → 并行渲染/跳转截图错乱 | 所有动画只依赖 `t` |
| 字幕里 `{}` | 想显示大括号 | 会变金色标记；确实要字面量就避免 |
| 字体大小写 | `font:'Serifl'` 无效 → 回退 serif | 键全小写：`serifl` 等 |
