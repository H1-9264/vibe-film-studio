# Blender 3D 镜头（Plate）· 只做 1 块，做精

> 结论先行：**2D 引擎是主体，Blender 只做 1 块 3–5 秒的"电影感底板"**（开场 + 结尾回场用），
> 不要让 Blender 承担全片（渲染慢、风格难统一）。本 skill 附带一套已验证的参考实现：
> `assets/blender/plate_lib.py`（场景库）+ `blender_plates.py`（驱动）+ `make_earth_grade.py`（贴图烘焙）。

---

## 1. 什么时候值得上 Blender

| 值得 | 不值得 |
|---|---|
| 开场/回场需要一个"真实感、有体积、有光照"的太空/地球/产品镜头 | 字幕、数字、图表、时间线（2D 引擎更快更准） |
| 画面主体是 3D 物件（卫星、芯片、分子、星球） | 抽象概念、流程、对比（2D 更清楚） |
| 预算 ≥ 15 分钟、有独显（RTX 3050 及以上） | 没有 GPU 或时间紧 → 用真实贴图 + 2D 合成 |

经验：**一块 4 秒无缝循环 Plate（120 帧 @30fps）** 就够让全片质感上一个档：
- 用在开场 0.4–4.5s（"你的手机定位，靠的是天上的卫星"）
- 用在结尾回场 129–133s（金句压在 3D 地球上，加 42% 压暗）
- 可直接循环给更长的回场段：`plateAt((t - tStart) % 4.0)`

---

## 2. 环境

```
Blender 5.3:  "D:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
GPU:          RTX 3050 8GB（Cycles OptiX；启动时 HIPEW 警告可忽略）
```
- `scene.render.engine = 'CYCLES'`；`scene.cycles.device = 'GPU'`；`scene.cycles.use_denoising = True`（OIDN）
- 采样 **16–20 spp**（+OIDN 降噪就够干净）；`view_transform = 'AgX'`，`look = 'AgX - Punchy'`
- 分辨率 1920×1080，**30 fps**
- **第一次渲染会卡几分钟编译 shader**（正常）；之后 16 spp 约 **3.5–8 s/帧**（120 帧 ≈ 7–14 分钟）

---

## 3. 交付规格（Plate 契约）

- 1920×1080 PNG 序列：`renders/plates/plateA_0001.png … plateA_0120.png`（120 帧 = 4.0s），另出 `plateA.mp4`
- **纯黑底**（四角 0–1/255，方便 screen/lighter 叠）；**无字、无 bloom、无颗粒、无暗角**（后期统一加）
- **首尾无缝循环**：帧 120 ↔ 帧 1 姿态一致（相机/卫星/自转都回到起点）
- 构图留安全区：主体（卫星）在上方/左侧，画面中下 1/3 留给字幕；地球大弧线切满左右缘
- 文件时间表：`plate t = (帧号 − 1) / 30`；交给 2D 层的取用偏移写进设计书

---

## 4. 参考实现怎么用

把 `assets/blender/` 里的三个脚本 + 贴图拷到工程：
```
<工程>/blender_plates.py   # 驱动：PLATE=A|C, 帧范围, 机位
<工程>/plate_lib.py        # 场景库：地球(贴图+大气+云)、卫星(金箔+太阳翼)、星空、灯光、AgX
<工程>/make_earth_grade.py # 从 阿波罗17号 蓝弹珠 反投影烘出 earth_equirect/day/lights
<工程>/assets/earth_equirect.jpg  等
```
命令：
```bash
BL="D:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
cd <工程>
# 1) 先渲 1 张静帧看（约 10s）
"$BL" -b -P blender_plates.py -f 84 -o "//renders/plates/_stillA_"
# 2) 通过后渲 120 帧（约 7–14 分钟，后台跑）
"$BL" -b -P blender_plates.py -a -o "//renders/plates/plateA_"
# 3) 合成 mp4（可选，给交付/预览）
ffmpeg -y -framerate 30 -i renders/plates/plateA_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 13 renders/plates/plateA.mp4
```
可选环境变量：`HERO_QUICK=1`（960×540/12 spp 快看）、`PLATE_SPP=20`、`SPIN0=-50`（选地球正面经度）、`PLATE=C`（夜面近景板）。

> 自己从零写场景也行，但**先读 `plate_lib.py` 里的踩坑注释**，能省 8 轮试错。

---

## 5. Blender 5.3 踩坑清单（上一版全部踩过）

| 坑 | 现象 | 正解 |
|---|---|---|
| 默认材质节点树里没有名叫 `Principled BSDF` 的节点 | `nodes.get('Principled BSDF')` 返回 None，材质无色/全黑 | `tree.nodes.clear()` → `new('ShaderNodeBsdfPrincipled')` + `new('ShaderNodeOutputMaterial')` → **必须 `links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])`** |
| 大气壳层透明材质没连 Output | 变成不透明灰球，**把地球整个盖住**（看起来"没贴图"） | 透明壳也要完整连 BSDF→Output，并设 `Alpha` + `blend_method`（或干脆用 emission+fresnel 做边光） |
| `bpy.ops.object.light_add(..., energy=3)` | 参数不识别报错，灯没建对 → 全黑 | 先建灯，再 `bpy.context.object.data.energy = 3` |
| 相机没设给场景 | 渲染视角不对/空 | 显式 `scene.camera = cam` |
| 贴图不显示 | `image.load` 路径/UV 问题 | UV 球 `primitive_uv_sphere_add(..., calc_uvs=True)`；贴图用等距柱状 `earth_equirect.jpg`；**渲一帧看 PNG 确认**；不行再退回程序化 Noise+ColorRamp |
| 首次渲染极慢 | 以为卡死 | 首次编译 shader 正常；后续帧 3.5–8s |
| 光太暗/太亮 | 地球发灰或过曝 | 太阳光（SUN）+ 环境光弱一点；view_transform='AgX'，look='AgX - Punchy'；看静帧调 |
| 地球贴图只有半球 | 大角度自转露背面 | 用 `make_earth_grade.py` 烘 4096×2048 等距柱状图；或限制自转 ±0.6° |
| 渲染出来的画面有噪点闪烁 | 采样低 | 16 spp + OIDN；开 `use_denoising` |
| 风格不统一 | 3D 写实拼进 2D 扁平 → 突兀 | 3D 只当"底"：上面叠压暗/颗粒/bloom 由 2D 引擎统一处理；或者把 2D 里同题材的镜头也换成贴图风 |

---

## 6. 怎么把 Plate 接进 film.js

```js
// 模块顶层：预加载 120 帧
const PLATE = (() => { const a = []; for (let i = 1; i <= 120; i++) { const im = new Image(); im.src = 'renders/plates/plateA_' + String(i).padStart(4, '0') + '.png'; a.push(im); } return a; })();
function plateAt(lt) {
  const fi = Math.min(119, Math.max(0, Math.floor(lt * 30)));
  const im = PLATE[fi];
  return (im && im.complete && im.naturalWidth > 0) ? im : null;   // 取不到 → null → 走 2D 回退
}

// draw() 里
const pA = (t >= T.open && t < T.ein) ? plateAt(t - T.open) : null;          // 开场
const pB = (t >= T.final && t < T.credits) ? plateAt((t - T.final) % 4.0) : null;  // 回场循环

fr.look.under = x => {
  if (pA) x.drawImage(pA, 0, 0, 1920, 1080);
  if (!pA) { /* 2D 地球回退 */ }
  if (pB) { x.drawImage(pB, 0, 0, 1920, 1080); x.fillStyle = 'rgba(2,5,12,0.42)'; x.fillRect(0, 0, 1920, 1080); }
  /* 底部压暗 */
};
```
要点：
- **回退分支必须有**（渲染到一半/缺帧时仍可出片）
- 字幕、章节标、金句全部在 `x.restore()` 之后由 2D 叠上去
- 压暗层保证字可读（回场 0.42；开场 0.0–0.25）
- 片段映射写进设计书（例：`shot t = plate t + 1.95`）

---

## 7. 给子 agent「3D 美术」的任务书模板

> 你是 3D 美术。目标：为科普短片《…》做 **1 块** 4 秒无缝循环的 Blender 底板 (Plate A)，1920×1080 / 30fps / 120 帧 / 纯黑底 / 无字 / 无 bloom。
> 环境：Blender 5.3 路径…；RTX 3050 用 Cycles OptiX；参考实现 `<工程>/plate_lib.py` + `blender_plates.py`（先读，里面有已踩过的坑）。
> 素材：`assets/earth_equirect.jpg`（Apollo 17 反投影）、卫星参考图…
> 流程：先渲 1 张静帧（`-f 84 -o "//renders/plates/_stillA_"`）→ 用看图工具自检（构图/贴图/光照/卫星质感）→ 最多迭代 2 轮 → 通过后渲 120 帧（后台，约 10 分钟）→ 出 `plateA.mp4` 与帧时间表。
> 构图要求：地球大弧线占下半+两侧（直径≈3000px），左下 30% 夜面暖金灯火；卫星金箔机身+太阳翼，从右缘入画、停左上 (≈580,304)、翼展≈490px，最后从右缘出画；主光从右；首尾姿态一致。
> 交付：脚本路径、静帧路径、帧数/耗时、3 行质量自评（如实说瑕疵）。
> 预算：只做 Plate A；不要做 B/C/D（除非另有指令）。
