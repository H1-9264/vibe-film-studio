# Vibe Film Studio · 代碼動畫短片全流程（開源工作流 / Skill）

[简体中文](README.md) · [English](README.en.md) · **繁體中文** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

> 把一句話想法，變成一條 **「Vibe 知識大賞」風格**的代碼動畫成片 + 封面海報 + 片尾文獻。
> 無旁白、讀底部一行字幕、屏上把每句話「演」出來。適用於：**科普 / 數據解說 / 歷史時間線 / 產品發布 / 情緒金句 / 教學 / 國風 / 直式短影音**——同一套流水線，換敘事殼與風格即可。
>
> 方法論來自真實成品《相對論 · 你的導航》（139 秒科普短片，17 鏡，2D 引擎 + Blender 3D 混合，見 [`examples/relativity/`](examples/relativity/)）。

**下載即可用，不依賴任何平台**：渲染引擎（含 6 套 OFL 字型）、9 份手冊、8 個腳本、4 份模板、341 風格庫、範例全都放在本倉庫裡。任何讀得懂 `SKILL.md` 的程式設計 Agent（Claude Code / Codex / Cursor / WorkBuddy / …）或你自己，都能照它做片。

---

## ✨ 它有什麼

| 你得到的 | 內容 |
|---|---|
| **9 階段流水線** | 立項 → 事實與素材 → 音樂先行 → 七拍敘事與分鏡 → 視覺設計 → 資產（真實圖／Blender Plate）→ 一次寫完 `film.js` → 截圖驗收 → 配樂合成 → 海報與交付 |
| **審美系統**「深空儀表」 | 一色一義 7 色盤、字型角色、五層視差、每鏡 5% 緩推＋切鏡回彈、SLAM 砸字、白閃＋衝擊波＋震屏、反「沒衝擊」12 條清單（附可抄程式碼） |
| **敘事與字幕手冊** | 七拍敘事鏈、主角數字換算鏈（5 個以內）、字幕硬規則（一行 ≤20 字、停留 ≥ 字數/5+0.8 秒、`{金}`/`{!玫瑰}` ≤4 次） |
| **自帶 2D 引擎** `engine/` | `render.py` 逐幀渲染 + `audio.py` 混音 + `vk.js / vk-kit.js`（`VK / fr / VKit` API）+ 字型；速查與踩坑表見 `references/engine-cheatsheet.md` |
| **音樂分析方法** | 一條指令輸出：能量七段／重音踩點／頻譜質心／BPM 類型（節拍型 vs 呼吸型）／自動分段；如何把高潮釘在音樂最響段；配樂一次性（`apad`）不循環 |
| **Blender 3D 管線** | 只做 1 塊 4 秒無縫循環 Plate（1920×1080／30fps／120 幀／純黑底／無字／無 bloom）；Blender 5.3 七個坑、接入 `film.js` 與回退、給子 agent 的任務書 |
| **驗收協議** | 一張 sheet 看 6–10 幀；每輪列全問題再批量改；`ffprobe`／`check_audio.py` 驗收規格與尾部靜音；哪些「失敗」其實是環境 flaky |
| **341 種代碼動畫風格提示詞庫** | 隨倉庫附帶的離線風格庫（A–G 帶參考實作／M 動態風格／K 卡通／Z 中國風／H 版式／L／V／X／R／O 奧斯卡 98 部），帶檢索腳本與「按用途精選」 |
| **8 種片子模板** | 科普、數據、時間線、產品發布、金句 MV、教學、國風、直式短影音——各自的敘事殼／時長／色盤／風格／引擎件 |
| **8 個腳本** | 開工體檢／建工程／音樂分析／音訊驗收／風格檢索／維基搜圖下圖記許可／海報排版／新片骨架 |
| **省額度手冊** | 文件先行、`film.js` 一次寫完、渲染 ≤2 遍、重活派子 agent、反模式清單 |

---

## 🚀 安裝（clone 即用，無需任何技能平台）

需求：**Python 3.9+、ffmpeg、Chrome 或 Chromium**。macOS／Linux／Windows 皆可。

```bash
git clone https://github.com/H1-9264/vibe-film-studio.git
cd vibe-film-studio
pip install -r requirements.txt          # playwright Pillow numpy scipy
# 瀏覽器：系統已有 Chrome／Chromium 即可；沒有就裝 Playwright 自帶的：
#   python -m playwright install chromium
# ffmpeg：Windows `winget install Gyan.FFmpeg` ｜ macOS `brew install ffmpeg` ｜ Linux `sudo apt install ffmpeg`

python scripts/preflight.py              # 5 秒體檢：全部 ✓ 就開工
```

`preflight.py` 逐項檢查並給修復指令：Python、playwright/Pillow/numpy/scipy、ffmpeg/ffprobe、瀏覽器、自帶 `engine/` 與字型、Blender（選配）、341 風格庫、腳本完整性。
渲染時 `engine/render.py` 會先用系統 Chrome，啟動失敗自動回退 Playwright Chromium；可用環境變數 `FILM_BROWSER=chrome|chromium` 強制指定。

> **選配**：如果你在用 WorkBuddy，可把倉庫放到 `~/.workbuddy/skills/vibe-film-studio` 當技能用；不放也能獨立執行。

---

## ⚡ 快速開始

```bash
SK=.                                   # 或 SK=/path/to/vibe-film-studio（倉庫根目錄）

python $SK/scripts/preflight.py                                  # 體檢
python $SK/scripts/new_project.py  ~/films/my-film --world C     # 建工程：index.html + film.js 骨架 + plan.md／storyboard.md／design.md／credits.md 模板
python $SK/scripts/style_search.py --q 星空 粒子 --limit 12      # 從 341 風格庫挑 2–4 個
python $SK/scripts/analyze_music.py "my-bgm.mp3" --seg 10        # 音樂分析（片長／能量段／重音／BPM）
python $SK/scripts/fetch_wikimedia.py search "GPS satellite"     # 搜真實可商用圖（並記許可）
```

然後按 [`SKILL.md`](SKILL.md)（英文版 [`SKILL.en.md`](SKILL.en.md)）的 P0–P9 九階段走。每一步該讀哪份參考、過什麼閘門、敲什麼指令都寫好了。
**任何程式設計 Agent 都能接**：把倉庫指給它說「讀 SKILL.md，照 vibe-film-studio 流程做一條關於 XX 的 2 分鐘科普短片，配樂用這份檔案」即可。

渲染指令速記（`$SK` = 倉庫根目錄）：

```bash
python $SK/engine/render.py ~/films/my-film --sheet 16          # 16 幀拼圖（驗收）
python $SK/engine/render.py ~/films/my-film --jobs 4            # 全片 4 路並行 → renders/raw.mp4
python $SK/engine/render.py ~/films/my-film --events            # 匯出音效事件表
python $SK/engine/audio.py  ~/films/my-film --bgm bgm_once.wav -8   # 合成配樂 → renders/final.mp4
```

---

## 📁 目錄結構

```
vibe-film-studio/
├── SKILL.md / SKILL.en.md         ← 入口（九階段路由 + 三條主線 + 7 條審美鐵律）
├── README.md                      ← 主頁（簡體）＋多語言 README.{en,zh-TW,ja,ko,es,fr,de}.md
├── LICENSE / requirements.txt
├── engine/                        ← 自帶 2D 引擎（克隆即用，無需外部技能）
│   ├── render.py                  逐幀 seek→截圖→ffmpeg；--stills/--sheet/--motion/--clip/--jobs/--events/--serve
│   ├── audio.py                   事件音效 + 配樂合成
│   ├── vk.js / vk-kit.js          Canvas 2D 引擎 API（VK / fr / VKit）
│   ├── index.html                 新工程模板
│   ├── fonts/                     6 套字型（Noto SC / Lora / JetBrains Mono / Cormorant / Courier Prime，OFL）
│   └── PROVENANCE.md / LICENSE    來源與許可（源自 MIT 的 vibe-knowledge-film，已內聯並做跨平台瀏覽器回退）
├── references/
│   ├── workflow.md                ← 九階段 SOP：指令／產出／閘門／返工點對照表
│   ├── aesthetics.md              ← 深空儀表審美：色盤／字型／運鏡／SLAM／反 v1 清單 + 程式碼
│   ├── narrative.md               ← 七拍敘事／數字鏈／字幕規則／事實與出處
│   ├── use-cases.md               ← 8 種片子模板（科普／數據／時間線／產品／金句／教學／國風／直式）
│   ├── engine-cheatsheet.md       ← 引擎 API 速查（VK / fr / VKit）+ 踩坑表 + 最小模板
│   ├── music.md                   ← 音樂分析／對齊／可商用來源／混音／一次性配樂
│   ├── blender.md                 ← Plate 規格／指令／Blender 5.3 踩坑／接入／子 agent 任務書
│   ├── qa.md                      ← 驗收節奏／檢查清單／問題→修法／規格驗收
│   ├── cost-saving.md             ← 省額度與省時間手冊（token／渲染次數預算、反模式）
│   └── styles-341.md              ← 341 風格庫：分類／檢索／按用途精選／接入／許可
├── scripts/
│   ├── preflight.py               ← 開工體檢（依賴／引擎／字型／瀏覽器／Blender／風格庫）
│   ├── new_project.py             ← 一鍵建工程（調 new_film.py + 目錄 + 4 份模板）
│   ├── new_film.py                ← 產生 index.html + film.js 骨架
│   ├── analyze_music.py           ← 音樂：能量表／重音／質心／BPM／自動分段
│   ├── check_audio.py             ← 逐秒響度（驗收配樂停點、尾部靜音）
│   ├── style_search.py            ← 341 風格庫檢索（--q/--cat/--show/--random）
│   ├── fetch_wikimedia.py         ← Wikimedia Commons 搜圖／下圖／記許可
│   └── make_poster.py             ← 1920×1080 封面排版（金色漸層標題 + 鉤子 + credits）
├── assets/
│   ├── templates/                 ← plan／storyboard／design／credits 四份填空模板
│   ├── blender/                   ← 驗證過的 Blender 場景庫：plate_lib.py／blender_plates.py／make_earth_grade.py
│   └── styles341/                 ← 341 種風格提示詞庫（md + 193 張靜幀 + 離線挑選頁 + 許可）
└── examples/
    └── relativity/                ← 真實成品《相對論 · 你的導航》：film.js／design.md／plan.md／storyboard.md／overview.md
```

> 註：`references/` 內的參考手冊以中文撰寫；英文版流程見 [`SKILL.en.md`](SKILL.en.md)。

---

## 🎬 範例：一條 139 秒科普短片是怎麼來的

`examples/relativity/` 是《相對論 · 你的導航》的完整文字資料（成片 139 秒，1080p）：

- **選題**：GPS 為什麼離不開相對論？——衛星鐘每天慢 7μs（狹義）、快 45μs（廣義）→ 淨快 38μs → × 光速 ≈ 每天漂 11 公里 → 工程師把鐘調慢 4.57 mHz
- **音樂**：《Ambient Cinematic》（NastelBom，Pixabay）133.3 秒；分析後劃 7 段，高潮段 70–105 秒正好壓住「38 微秒 × 光速 = 11 公里／天」
- **視覺**：「深空儀表」7 色盤；NASA 阿波羅 17 號「藍色彈珠」貼圖巨地球；SLAM 砸字 + 白閃 + 衝擊波 + 震屏；片中出現愛因斯坦 1921 肖像、GPS 衛星照片、NIST-F2 原子鐘照片
- **3D**：Blender 5.3 + OptiX 渲染 1 塊 4 秒無縫循環 Plate（120 幀）用於開場與回場金句
- **片尾**：4 條參考文獻（含 Ashby 2003 DOI）+ 4 條圖片來源 + 音樂署名 + 「示意・非按比例」
- **產物**：`film.js`（592 行）、`design.md`（724 行設計書）、`plan.md`、`storyboard.md`、`overview.md`（事實表）

---

## 🎨 341 風格庫說明與許可

- `assets/styles341/` 來自使用者提供的開源合集《代碼動畫 · 341 種風格提示詞》（`風格挑選.html` 可雙擊離線瀏覽）。
- 用法：`python scripts/style_search.py --q 關鍵詞` 或 `--show A3` 看完整提示詞與參考實作；按用途精選見 `references/styles-341.md`。
- **許可**：原創整理部分免費使用、可免費轉發；**禁止包裝成課程／付費 skills／任何收費產品出售**。來自開源專案的部分（L／V／X 類）保留各自許可，見 `assets/styles341/許可與來源.md` 與 `assets/styles341/第三方許可/`。
- 本倉庫中該庫僅作免費分享；若你二次分發，請保留 `assets/styles341/` 下的說明與許可檔案。

## 許可

- 本倉庫原創部分（SKILL 文件、scripts、templates、blender 場景庫、範例程式碼與文件）：**MIT**，見 [`LICENSE`](LICENSE)。
- `engine/`：MIT（源自 vibe-knowledge-film），見 `engine/LICENSE`；`engine/fonts/` 為 SIL OFL，見 `fonts/OFL-*.txt`。
- `assets/styles341/`：遵循其自身許可（見上），不適用 MIT。

## 致謝

- 2D 渲染引擎：`vibe-knowledge-film`（MIT，已隨本倉庫內聯於 `engine/`）
- 參考靈感：`vibe-knowledge-open`（Vibe 知識大賞開源版）、`bang-motion`（反 PPT 動效方法）
- 素材：NASA（阿波羅 17 號 Blue Marble）、Wikimedia Commons、NIST（均公有領域／CC，片尾署名）
- 風格庫作者與開源專案：見 `assets/styles341/許可與來源.md`
