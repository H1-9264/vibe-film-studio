# Vibe Film Studio · コードアニメーション短編の制作ワークフロー（オープンソース Skill）

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · **日本語** · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

> ひと言のアイデアを、**「Vibe知識大賞」風のコードアニメーション短編**＋カバーポスター＋出典クレジットに変換するワークフロー。
> ナレーションなし。画面下の 1 行字幕を読み、画面が 1 文ずつ「演技」します。**科学解説 / データ解説 / 歴史年表 / プロダクト発表 / 感情の一節 / チュートリアル / 中国風 / 縦型ショート**まで、同じパイプラインでナラティブの型とスタイルを入れ替えるだけ。
>
> 手法は実際の作品『相対性理論 · あなたのナビ』（139 秒の科学短編、17 ショット、2D エンジン＋Blender 3D のハイブリッド。詳細は [`examples/relativity/`](examples/relativity/)）から生まれました。

**クローンするだけ。プラットフォーム依存ゼロ**：レンダリングエンジン（OFL フォント 6 ファミリー同梱）、9 冊のハンドブック、8 本のスクリプト、4 つのテンプレート、341 種のスタイルプロンプト集、サンプル作品のすべてがこのリポジトリに入っています。`SKILL.md` が読めるコーディング Agent（Claude Code / Codex / Cursor / WorkBuddy / …）でも、あなた自身でも、すぐに動画を作れます（英語版ガイド：[`SKILL.en.md`](SKILL.en.md)）。

---

## ✨ できること

| 得られるもの | 内容 |
|---|---|
| **9 フェーズのパイプライン** | 企画 → 事実・素材 → 音楽ファースト → 7 拍の物語と絵コンテ → ビジュアルデザイン → 素材（実写真／Blender Plate）→ `film.js` を一括で書く → スクショ検収 → ミックス → ポスター＆納品 |
| **美学システム「深宇宙インストゥルメント」** | 1 色 1 意味の 7 色パレット、タイプの役割、5 層パララックス、全ショット 5% のプッシュイン＋カットのバウンス、SLAM 巨大文字、白フラッシュ＋衝撃波＋画面揺れ、12 項目の「平坦に見える原因」チェックリスト（コピペ可能なコード付き） |
| **物語・字幕ハンドブック** | 7 拍の物語構成、主役数字は最大 5 個の換算チェーン、字幕の厳格ルール（1 行 20 文字以内、表示時間 ≥ 文字数/5＋0.8 秒、`{金}` は最大 4 回） |
| **同梱 2D エンジン** `engine/` | `render.py` フレームごとのレンダリング＋`audio.py` ミックス＋`vk.js / vk-kit.js`（`VK / fr / VKit` API）＋フォント。早見表と落とし穴は `references/engine-cheatsheet.md` |
| **音楽ファースト解析** | コマンド 1 本で：7 つのエネルギー区間／アクセントの打点／スペクトル重心／BPM タイプ（ビート型 vs 呼吸型）／自動区間分割。クライマックスを一番大きな拍に乗せる方法。`apad` によるワンショット BGM（ループしない） |
| **Blender 3D パイプライン** | 4 秒のシームレスループ Plate を 1 枚だけ（1920×1080 / 30fps / 120 フレーム / 純黒背景 / 文字なし / bloom なし）。Blender 5.3 の 7 つの罠、`film.js` への組み込みとフォールバック、サブエージェント用の指示書テンプレート |
| **検収プロトコル** | コンタクトシート 1 枚で 6〜10 フレームを確認。問題を全部挙げてから一括修正。`ffprobe` / `check_audio.py` で仕様と末尾の無音を検証。環境由来の flaky な失敗の見分け方 |
| **341 種のコードアニメーションプロンプト集** | オフライン同梱（A–G はリファレンス実装付き／M モーション／K カートゥーン／Z 中国風／H レイアウト／L／V／X／R／O アカデミー賞 98 作品）。検索スクリプトと用途別の厳選リスト付き |
| **8 種の動画テンプレート** | 科学／データ／年表／プロダクト／名言 MV／チュートリアル／中国風／縦型ショート。それぞれ物語の型・尺・パレット・スタイル・エンジン部品を記載 |
| **8 本のスクリプト** | 事前診断／プロジェクト作成／音楽解析／音声検証／スタイル検索／Wikimedia 画像取得とライセンス記録／ポスター組版／新規プロジェクトの骨組み |
| **トークン節約プレイブック** | ドキュメント先行、`film.js` は一発で書く、全編レンダリングは最大 2 回、重い作業はサブエージェントへ、アンチパターン集 |

---

## 🚀 インストール（クローンしてすぐ実行、プラットフォーム不要）

必要環境：**Python 3.9+、ffmpeg、Chrome または Chromium**。macOS / Linux / Windows で動作。

```bash
git clone https://github.com/H1-9264/vibe-film-studio.git
cd vibe-film-studio
pip install -r requirements.txt          # playwright Pillow numpy scipy
# ブラウザ：システムの Chrome/Chromium があれば OK。なければ Playwright 同梱版を：
#   python -m playwright install chromium
# ffmpeg：Windows `winget install Gyan.FFmpeg` ｜ macOS `brew install ffmpeg` ｜ Linux `sudo apt install ffmpeg`

python scripts/preflight.py              # 5 秒の事前診断：すべて ✓ なら開始
```

`preflight.py` は Python、playwright/Pillow/numpy/scipy、ffmpeg/ffprobe、ブラウザ、同梱 `engine/` とフォント、Blender（任意）、341 スタイル集、スクリプトの整合性を点検し、修正コマンドを表示します。
レンダリング時、`engine/render.py` はまずシステムの Chrome を試し、失敗すると Playwright の Chromium に自動でフォールバックします。`FILM_BROWSER=chrome|chromium` で固定可能。

> **任意**：WorkBuddy を使っている場合はリポジトリを `~/.workbuddy/skills/vibe-film-studio` に置けば Skill としても使えます（置かなくても単独で動作）。

---

## ⚡ クイックスタート

```bash
SK=.                                   # または SK=/path/to/vibe-film-studio（リポジトリのルート）

python $SK/scripts/preflight.py                                  # 事前診断
python $SK/scripts/new_project.py  ~/films/my-film --world C     # プロジェクト作成：index.html + film.js の骨組み + plan.md / storyboard.md / design.md / credits.md
python $SK/scripts/style_search.py --q 星空 粒子 --limit 12      # 341 種スタイル集から 2〜4 個選ぶ
python $SK/scripts/analyze_music.py "my-bgm.mp3" --seg 10        # 音楽解析（尺／エネルギー／アクセント／BPM）
python $SK/scripts/fetch_wikimedia.py search "GPS satellite"     # 実写の商用利用可能画像を検索（ライセンスも記録）
```

あとは [`SKILL.md`](SKILL.md)（英語版 [`SKILL.en.md`](SKILL.en.md)）の P0–P9 に沿って進めるだけ。各フェーズで読む資料・通過すべきゲート・打つコマンドが書かれています。
**どのコーディング Agent でも扱えます**：リポジトリを指して「SKILL.md を読んで、vibe-film-studio の流れで XX について 2 分の科学解説動画を作って。音楽はこのファイル」と言うだけ。

レンダリングコマンド早見（`$SK` = リポジトリのルート）：

```bash
python $SK/engine/render.py ~/films/my-film --sheet 16          # 16 フレームのコンタクトシート（検収）
python $SK/engine/render.py ~/films/my-film --jobs 4            # 全編を 4 並列で → renders/raw.mp4
python $SK/engine/render.py ~/films/my-film --events            # 効果音イベント表を出力
python $SK/engine/audio.py  ~/films/my-film --bgm bgm_once.wav -8   # 音楽＋効果音をミックス → renders/final.mp4
```

---

## 📁 ディレクトリ構成

```
vibe-film-studio/
├── SKILL.md / SKILL.en.md         ← 入口（9 フェーズのルーティング＋3 トラック＋7 つの美学法則）
├── README.md                      ← メイン読み物（簡体字）＋多言語 README.{en,zh-TW,ja,ko,es,fr,de}.md
├── LICENSE / requirements.txt
├── engine/                        ← 同梱 2D エンジン（クローン即用、外部 Skill 不要）
│   ├── render.py                  逐フレーム seek → スクショ → ffmpeg；--stills/--sheet/--motion/--clip/--jobs/--events/--serve
│   ├── audio.py                   効果音＋音楽ミックス
│   ├── vk.js / vk-kit.js          Canvas 2D エンジン API（VK / fr / VKit）
│   ├── index.html                 新規プロジェクトのテンプレート
│   ├── fonts/                     6 ファミリー（Noto SC / Lora / JetBrains Mono / Cormorant / Courier Prime、OFL）
│   └── PROVENANCE.md / LICENSE    出自とライセンス（MIT の vibe-knowledge-film を内蔵＋クロスプラットフォーム用のブラウザフォールバック）
├── references/
│   ├── workflow.md                ← 9 フェーズ SOP：コマンド／成果物／ゲート／手戻り一覧
│   ├── aesthetics.md              ← 深宇宙インストゥルメント：パレット／フォント／カメラ／SLAM／反 v1 リスト＋コード
│   ├── narrative.md               ← 7 拍の物語／数字チェーン／字幕ルール／事実と出典
│   ├── use-cases.md               ← 8 種の動画テンプレート
│   ├── engine-cheatsheet.md       ← エンジン API 早見表＋落とし穴＋最小テンプレート
│   ├── music.md                   ← 音楽解析／整列／商用可能な音源／ミックス／ワンショット BGM
│   ├── blender.md                 ← Plate 仕様／コマンド／Blender 5.3 の罠／組み込み／サブエージェント指示書
│   ├── qa.md                      ← 検収の手順／チェックリスト／問題 → 修正／仕様検証
│   ├── cost-saving.md             ← トークン・時間の節約術（レンダリング回数の予算、アンチパターン）
│   └── styles-341.md              ← 341 スタイル集：分類／検索／用途別厳選／組み込み方／ライセンス
├── scripts/
│   ├── preflight.py               ← 事前診断
│   ├── new_project.py             ← ワンコマンドでプロジェクト作成（new_film.py＋フォルダ＋4 テンプレート）
│   ├── new_film.py                ← index.html と film.js の骨組みを生成
│   ├── analyze_music.py           ← 音楽：エネルギー表／アクセント／重心／BPM／自動区間分割
│   ├── check_audio.py             ← 秒ごとのラウドネス（音楽の停止位置・末尾の無音を検証）
│   ├── style_search.py            ← 341 スタイル集の検索（--q/--cat/--show/--random）
│   ├── fetch_wikimedia.py         ← Wikimedia Commons の検索／取得／ライセンス記録
│   └── make_poster.py             ← 1920×1080 カバー組版（金グラデ見出し＋フック＋クレジット）
├── assets/
│   ├── templates/                 ← plan／storyboard／design／credits の記入テンプレート 4 種
│   ├── blender/                   ← 実戦済み Blender シーンライブラリ：plate_lib.py／blender_plates.py／make_earth_grade.py
│   └── styles341/                 ← 341 種スタイルプロンプト（md＋静止画 193 枚＋オフライン選択ページ＋ライセンス）
└── examples/
    └── relativity/                ← 実作『相対性理論 · あなたのナビ』：film.js／design.md／plan.md／storyboard.md／overview.md
```

> 注：`references/` のハンドブックは中国語で書かれています。英語版の流れは [`SKILL.en.md`](SKILL.en.md) を参照。

---

## 🎬 作例：139 秒の科学短編がどう生まれたか

`examples/relativity/` は『相対性理論 · あなたのナビ』の全文書アーカイブ（完成尺 139 秒、1080p）：

- **テーマ**：GPS はなぜ相対性理論なしに成り立たないのか——衛星の時計は 1 日 7μs 遅れ（特殊相対論）、45μs 進む（一般相対論）→ 差し引き +38μs → × 光速 ≈ 1 日 11km ずれる → 技術者は時計を 4.57mHz 遅らせる
- **音楽**：「Ambient Cinematic」（NastelBom、Pixabay）133.3 秒。解析で 7 区間に分割し、最も大きい 70–105 秒を「38 マイクロ秒 × 光速 = 1 日 11 キロ」に合わせた
- **ビジュアル**：深宇宙インストゥルメントの 7 色パレット、NASA アポロ 17 号「ブルーマーブル」の巨大地球、SLAM 文字＋白フラッシュ＋衝撃波＋揺れ、アインシュタイン 1921 年の肖像・GPS 衛星・NIST-F2 原子時計の実写真
- **3D**：Blender 5.3＋OptiX で 4 秒シームレスループの Plate（120 フレーム）を 1 枚レンダリングし、オープニングとラストの引用に使用
- **クレジット**：参考文献 4 件（Ashby 2003、DOI 10.12942/lrr-2003-1 を含む）＋画像クレジット 4 件＋音楽クレジット＋「模式図・縮尺は正確ではない」
- **成果物**：`film.js`（592 行）、`design.md`（724 行のデザイン書）、`plan.md`、`storyboard.md`、`overview.md`（ファクト表）

---

## 🎨 341 スタイル集について・ライセンス

- `assets/styles341/` はオープンなコレクション『コードアニメーション · 341 種スタイルプロンプト』に由来します（`风格挑选.html` をダブルクリックでオフライン閲覧可、UI は中国語）。
- 使い方：`python scripts/style_search.py --q <キーワード>` または `--show A3` でプロンプト全文とリファレンス実装を表示。用途別の厳選は `references/styles-341.md`。
- **ライセンス**：オリジナル整理部分は無料で利用・無料で再配布可。**講座・有料 Skill・有料製品としての販売は禁止**。オープンソース由来の部分（L / V / X 系）は各ライセンスに従います——`assets/styles341/许可与来源.md` と `assets/styles341/第三方许可/` を参照。
- 本リポジトリでは無料共有のみ。再配布時はライセンスファイルを残してください。

## ライセンス

- 本リポジトリのオリジナル部分（SKILL 文書、scripts、templates、Blender シーンライブラリ、作例のコード・文書）：**MIT**（[`LICENSE`](LICENSE)）。
- `engine/`：MIT（vibe-knowledge-film 由来、`engine/LICENSE`）。`engine/fonts/` は SIL OFL（`fonts/OFL-*.txt`）。
- `assets/styles341/`：上記の独自ライセンスに従い、MIT は適用されません。

## 謝辞

- 2D レンダリングエンジン：`vibe-knowledge-film`（MIT、`engine/` に同梱）
- インスピレーション：`vibe-knowledge-open`（Vibe知識大賞 オープンソース版）、`bang-motion`（反 PPT モーションメソッド）
- 素材：NASA（アポロ 17 号 Blue Marble）、Wikimedia Commons、NIST（パブリックドメイン／CC、本編クレジットに記載）
- スタイル集の作者・オープンソースプロジェクト：`assets/styles341/许可与来源.md` を参照
