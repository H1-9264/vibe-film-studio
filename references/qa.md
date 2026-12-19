# 质量验收 · QA 协议

> 原则：**用最少的截图看清最多的问题；一轮把所有问题列齐，一次改完。**
> 不要边看边改、不要为一个元素反复重渲。

---

## 1. 验收节奏（4 步）

| 步 | 命令 | 看什么 |
|---|---|---|
| ① 关键帧拼图 | `--sheet 2.5 8.5 17.5 30 63 76 89 107 131` | 全部主镜有没有画面、有没有大错 |
| ② 针对性单帧 | `--stills <怀疑的时刻>` | 字/数字/贴图/重叠的细节（拼图缩略图会糊，**别靠它认字**） |
| ③ 转场 | `--motion 8.2 10.6` | 切入切出是否卡顿/闪空/突兀 |
| ④ 全片扫一遍 | `--sheet 16` | 均匀 16 帧，有没有漏掉的空白/静止段 |

全片渲染完成后：抽 2–3 帧成片帧复核（`ffmpeg -y -i renders/final.mp4 -ss 8.4 -frames:v 1 review/x.png`），并 `check_audio.py` 看声音。

---

## 2. 逐帧检查清单（照着勾）

**画面**
- [ ] 有没有空白帧 / 纯黑帧（时间缝、映射写错）
- [ ] 主体够不够大（巨物原则）：地球直径 ≥ 1000px？主角字 ≥ 150px？
- [ ] 每镜是否有运动（缓推/元素入场/辉光呼吸）——把相邻两帧对比，别是静止画
- [ ] 有没有元素重叠打架（字压字、字压脸、字被地球挡）
- [ ] 文字是否清晰可读（亮底上是否够对比；底部压暗够不够）
- [ ] 颜色语义是否守规矩（金=答案，冰蓝=机制，玫瑰=代价且 ≤4 次）
- [ ] 照片是否清晰、比例正常、有描边/说明
- [ ] 3D Plate 是否生效（开场/回场是 3D 而不是 2D 回退）

**时间**
- [ ] 每句字幕停留 ≥ 字数/5 + 0.8 秒；无字幕的"空窗"≤ 1.5s
- [ ] 关键数字出现时刻对准重音
- [ ] 片名卡副题/英文是否出来（`titleNight` 时间够不够）
- [ ] 总时长对（`ffprobe` 检查）

**内容**
- [ ] 每个数字与事实表一致（尤其小数点、单位：微秒 vs 毫秒、mHz vs MHz）
- [ ] 字幕无错别字、无中英混排空格问题
- [ ] 片尾：文献 ≥ 3 条（含 DOI/链接）、图片来源 + 许可、音乐署名、"示意"注记

**声音**
- [ ] `audio/events.json` 条数合理（5–10），无片头突兀音
- [ ] 配乐在预定位置停（`check_audio.py --from 126 --to 139`）
- [ ] 峰值不削波（峰值 ≤ -1 dBFS）

---

## 3. 常见问题 → 定位 → 修法

| 现象 | 先查 | 修法 |
|---|---|---|
| 某时刻空白 | `T` 表里两镜区间是否有缝；`if (t >= a && t < b)` 条件 | 统一用 `T`；区间 `a` 到 `bOut + .5` 留重叠 |
| 元素消失/半透明 | 透明度公式（`1 - x` 写反）；`ss` 的起止时间 | 打印/手算边界值；用 `--stills` 看多个时刻 |
| 贴图没出来 | 文件路径、`complete && naturalWidth` 回退 | 等图加载（顶层 Image）+ 回退分支；`--stills` 看是不是矢量版本 |
| 字被挡/跑偏 | 坐标系统（是否在 `x.restore()` 之前画了字；`fr.g at` 平移原点） | 字幕放最后；用绝对坐标排字 |
| 数字动画错乱 | `slice` 逻辑、`odometer` 的 `from/to` 位数 | 用 `K.odometer`；或 `to.slice(0, n)` 且位数一致 |
| 片名卡只有事件没字 | `titleNight` 需要 5.2s | 窗口加长或 `lt * 1.8` |
| 一段特别暗 | 忘了 `fr.look.bloom` 被改小；叠了太多压暗 | 检查 `look.bloom` 与 `look.under` 的 alpha |
| 全片"平" | 读 `aesthetics.md` 反 v1 清单逐条对照 | 加缓推/回弹/震屏/闪白/冲击波/巨字 |
| `--det` 报 NOT deterministic | 本环境 flaky（官方例子 `fold_C` 也挂） | 忽略；改用目视 + `--stills` 重复截同一时刻确认 |
| 渲染报错 `xxx is not defined` | 重写时漏了函数（如 `jitter`） | 跑 `--stills` 看控制台报错，补函数 |
| 渲染很慢 | 单路渲染；贴图太大 | 用 `--jobs 4`；静帧检查用 `--stills`/`--sheet` 而不是整片 |

---

## 4. 确定性自检（`--det`）说明

`--det` 会随机取 12 个时刻截两次（乱序）逐字节比。**在本环境里它本身 flaky**：同一份代码重跑，失败时刻会变；官方的 `examples/fold_C` 也会挂；把 NASA 贴图换成不存在的文件（强制走矢量回退）它仍然挂。结论：**不是你的代码问题，别为它返工**。如果要自查确定性，就固定几个时刻连截两次比一下即可。

---

## 5. 成片规格验收（`ffprobe`）

期望输出：
```
duration=139.0s  size=~40MB
codec_type=video  codec_name=h264  width=1920  height=1080
codec_type=audio  codec_name=aac
```
```bash
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height -of default=noprint_wrappers=1 renders/final.mp4
python <skill>/scripts/check_audio.py renders/final.mp4 --from 128 --to 139
```

---

## 6. 交付前最后一眼

- [ ] `final.mp4` 在工程 `renders/` 下；`poster/cover_1920x1080.png` 在 `poster/` 下
- [ ] 海报文字没压住主体；标题/英文/信息条不重叠
- [ ] `plan.md` / `storyboard.md` / `design.md` / `assets/CREDITS.md` 都在工程里（下次可复用）
- [ ] 项目日志已追加（`.workbuddy/memory/YYYY-MM-DD.md`）
- [ ] 用 `present_files` 交付：final.mp4 放第一位
