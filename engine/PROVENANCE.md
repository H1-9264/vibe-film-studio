# engine/ 来源与许可

`engine/` 是本仓库自带的 2D 逐帧渲染引擎（原先来自同名技能 `vibe-knowledge-film`，MIT 许可，见 `engine/LICENSE`），
为了让使用者从 GitHub 克隆本仓库后**无需安装任何外部技能平台**即可直接出片：

| 文件 | 作用 |
|---|---|
| `render.py` | 逐帧 seek+截图→ffmpeg；`--stills/--sheet/--motion/--clip/--jobs/--events/--serve` |
| `audio.py` | 事件音效 + 配乐 → `final.mp4`（scipy/numpy 合成） |
| `vk.js` / `vk-kit.js` | Canvas 2D 引擎 API（`VK`、`fr`）与套件（`VKit`：字幕/片名卡/章节标/闪白/冲击波…） |
| `index.html` | 工程骨架模板（`new_film.py` 复制给新工程） |
| `fonts/` | Noto Serif SC / Noto Sans SC / Lora / JetBrains Mono / Cormorant Garamond / Courier Prime，均为 SIL OFL，许可文件在 `fonts/OFL-*.txt` |

本仓库对 `render.py` 做了一处小改动：浏览器启动改为「先系统 Chrome，失败自动回退 Playwright 自带 Chromium」，跨平台可用。
