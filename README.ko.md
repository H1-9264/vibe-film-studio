# Vibe Film Studio · 코드 애니메이션 단편 제작 전체 워크플로 (오픈소스 Skill)

[简体中文](README.md) · [English](README.en.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · **한국어** · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

> 한 문장 아이디어를 **「Vibe 지식 대전」 스타일**의 코드 애니메이션 단편 + 커버 포스터 + 출처 크레딧으로 바꿔 줍니다.
> 내레이션 없음. 화면 아래 한 줄 자막을 읽고, 화면이 문장마다 「연기」합니다. **과학 해설 / 데이터 스토리 / 역사 타임라인 / 제품 발표 / 감성 한 줄 / 튜토리얼 / 중국풍 / 세로형 숏폼**까지 — 같은 파이프라인에서 이야기 껍데기와 스타일만 바꾸면 됩니다.
>
> 방법론은 실제 완성작 《상대성이론 · 당신의 내비게이션》(139초 과학 단편, 17샷, 2D 엔진 + Blender 3D 하이브리드)에서 나왔습니다 — [`examples/relativity/`](examples/relativity/).

**클론하면 바로 실행, 플랫폼 종속 없음**: 렌더링 엔진(OFL 폰트 6종 포함), 핸드북 9권, 스크립트 8개, 템플릿 4종, 341 스타일 프롬프트 라이브러리, 예제까지 모두 이 저장소 안에 있습니다. `SKILL.md`를 읽을 수 있는 코딩 에이전트(Claude Code / Codex / Cursor / WorkBuddy / …)든, 당신이든 바로 영상을 만들 수 있습니다(영문 가이드: [`SKILL.en.md`](SKILL.en.md)).

---

## ✨ 무엇이 들어 있나

| 얻는 것 | 내용 |
|---|---|
| **9단계 파이프라인** | 기획 → 사실·소재 → 음악 우선 → 7박자 서사·스토리보드 → 비주얼 디자인 → 소재(실사 사진 / Blender Plate) → `film.js` 한 번에 작성 → 스크린샷 검수 → 믹스 → 포스터·납품 |
| **미학 시스템 「딥스페이스 인스트루먼트」** | 한 색에 한 의미인 7색 팔레트, 폰트 역할, 5층 패럴랙스, 모든 샷 5% 푸시인 + 컷 바운스, SLAM 거대 타이포, 화이트 플래시 + 충격파 + 화면 흔들림, 「왜 밋밋해 보이는가」 12개 체크리스트(복붙 가능한 코드 포함) |
| **서사·자막 핸드북** | 7박자 이야기 구조, 최대 5개의 주인공 숫자 변환 체인, 자막 하드 룰(한 줄 20자 이내, 노출 ≥ 글자수/5 + 0.8초, `{금}` 최대 4회) |
| **내장 2D 엔진** `engine/` | `render.py` 프레임별 렌더 + `audio.py` 믹스 + `vk.js / vk-kit.js`(`VK / fr / VKit` API) + 폰트. 치트시트와 함정은 `references/engine-cheatsheet.md` |
| **음악 우선 분석** | 명령 하나로: 7개 에너지 구간 / 액센트 타점 / 스펙트럼 중심 / BPM 유형(비트형 vs 호흡형) / 자동 구간 분할. 클라이맥스를 가장 센 박자에 맞추는 법. `apad`로 원샷 BGM(루프 안 됨) |
| **Blender 3D 파이프라인** | 4초 무결점 루프 Plate 1장만(1920×1080 / 30fps / 120프레임 / 순수 검정 / 글자 없음 / bloom 없음). Blender 5.3의 7가지 함정, `film.js` 통합과 폴백, 서브 에이전트용 작업 지시서 템플릿 |
| **검수 프로토콜** | 콘택트 시트 1장으로 6–10프레임 확인. 문제를 전부 나열한 뒤 일괄 수정. `ffprobe` / `check_audio.py`로 규격과 끝부분 무음 검증. 환경 때문에 생기는 flaky 실패 구분법 |
| **341 스타일 프롬프트 라이브러리** | 오프라인 내장(A–G는 레퍼런스 구현 포함 / M 모션 / K 카툰 / Z 중국풍 / H 레이아웃 / L / V / X / R / O 아카데미 98작) + 검색 스크립트 + 용도별 추천 |
| **8가지 영상 템플릿** | 과학 / 데이터 / 타임라인 / 제품 / 명언 MV / 튜토리얼 / 중국풍 / 세로 숏폼 — 각각 서사 껍데기·길이·팔레트·스타일·엔진 부품 명시 |
| **스크립트 8개** | 사전 점검 / 프로젝트 생성 / 음악 분석 / 오디오 검수 / 스타일 검색 / Wikimedia 이미지 검색·다운로드·라이선스 기록 / 포스터 조판 / 신규 프로젝트 뼈대 |
| **토큰 절약 플레이북** | 문서 먼저 고정, `film.js`는 한 번에 작성, 전체 렌더는 최대 2회, 무거운 작업은 서브 에이전트로, 안티패턴 모음 |

---

## 🚀 설치 (클론 후 바로 실행, 스킬 플랫폼 불필요)

요구 사항: **Python 3.9+, ffmpeg, Chrome 또는 Chromium**. macOS / Linux / Windows 모두 가능.

```bash
git clone https://github.com/H1-9264/vibe-film-studio.git
cd vibe-film-studio
pip install -r requirements.txt          # playwright Pillow numpy scipy
# 브라우저: 시스템 Chrome/Chromium이면 충분. 없으면 Playwright Chromium 설치:
#   python -m playwright install chromium
# ffmpeg: Windows `winget install Gyan.FFmpeg` ｜ macOS `brew install ffmpeg` ｜ Linux `sudo apt install ffmpeg`

python scripts/preflight.py              # 5초 사전 점검: 전부 ✓면 시작
```

`preflight.py`가 Python, playwright/Pillow/numpy/scipy, ffmpeg/ffprobe, 브라우저, 내장 `engine/`과 폰트, Blender(선택), 341 스타일 라이브러리, 스크립트 무결성을 점검하고 수정 명령을 알려 줍니다.
렌더링 시 `engine/render.py`는 시스템 Chrome을 먼저 시도하고, 실패하면 Playwright Chromium으로 자동 폴백합니다. `FILM_BROWSER=chrome|chromium`으로 강제 지정 가능.

> **선택 사항**: WorkBuddy를 쓰고 있다면 저장소를 `~/.workbuddy/skills/vibe-film-studio`에 두면 스킬로도 쓸 수 있습니다(두지 않아도 독립 실행 가능).

---

## ⚡ 빠른 시작

```bash
SK=.                                   # 또는 SK=/path/to/vibe-film-studio (저장소 루트)

python $SK/scripts/preflight.py                                  # 사전 점검
python $SK/scripts/new_project.py  ~/films/my-film --world C     # 프로젝트 생성: index.html + film.js 뼈대 + plan.md / storyboard.md / design.md / credits.md
python $SK/scripts/style_search.py --q 星空 粒子 --limit 12      # 341 스타일 라이브러리에서 2–4개 고르기
python $SK/scripts/analyze_music.py "my-bgm.mp3" --seg 10        # 음악 분석(길이 / 에너지 / 액센트 / BPM)
python $SK/scripts/fetch_wikimedia.py search "GPS satellite"     # 실사 상업 이용 가능 이미지 검색(라이선스 기록)
```

그다음 [`SKILL.md`](SKILL.md)(영문 [`SKILL.en.md`](SKILL.en.md))의 P0–P9 9단계를 따라가면 됩니다. 각 단계에서 읽을 문서, 통과할 게이트, 실행할 명령이 모두 적혀 있습니다.
**어떤 코딩 에이전트든 받아들입니다**: 저장소를 가리키며 「SKILL.md를 읽고 vibe-film-studio 흐름으로 XX에 대한 2분 과학 해설 영상을 만들어라. 음악은 이 파일」이라고 말하면 됩니다.

렌더링 명령 요약(`$SK` = 저장소 루트):

```bash
python $SK/engine/render.py ~/films/my-film --sheet 16          # 16프레임 콘택트 시트(검수)
python $SK/engine/render.py ~/films/my-film --jobs 4            # 전체 4병렬 렌더 → renders/raw.mp4
python $SK/engine/render.py ~/films/my-film --events            # 효과음 이벤트 표 내보내기
python $SK/engine/audio.py  ~/films/my-film --bgm bgm_once.wav -8   # 음악 + 효과음 믹스 → renders/final.mp4
```

---

## 📁 디렉터리 구조

```
vibe-film-studio/
├── SKILL.md / SKILL.en.md         ← 진입점(9단계 라우팅 + 3개 트랙 + 7가지 미학 법칙)
├── README.md                      ← 메인 문서(간체) + 다국어 README.{en,zh-TW,ja,ko,es,fr,de}.md
├── LICENSE / requirements.txt
├── engine/                        ← 내장 2D 엔진(클론 즉시 사용, 외부 스킬 불필요)
│   ├── render.py                  프레임별 seek → 스크린샷 → ffmpeg; --stills/--sheet/--motion/--clip/--jobs/--events/--serve
│   ├── audio.py                   효과음 이벤트 + 음악 믹스
│   ├── vk.js / vk-kit.js          Canvas 2D 엔진 API(VK / fr / VKit)
│   ├── index.html                 신규 프로젝트 템플릿
│   ├── fonts/                     폰트 6종(Noto SC / Lora / JetBrains Mono / Cormorant / Courier Prime, OFL)
│   └── PROVENANCE.md / LICENSE    출처와 라이선스(MIT vibe-knowledge-film 내장 + 크로스플랫폼 브라우저 폴백)
├── references/
│   ├── workflow.md                ← 9단계 SOP: 명령 / 산출물 / 게이트 / 재작업 표
│   ├── aesthetics.md              ← 딥스페이스 인스트루먼트: 팔레트 / 폰트 / 카메라 / SLAM / 반 v1 체크리스트 + 코드
│   ├── narrative.md               ← 7박자 서사 / 숫자 체인 / 자막 규칙 / 사실과 출처
│   ├── use-cases.md               ← 영상 템플릿 8종
│   ├── engine-cheatsheet.md       ← 엔진 API 치트시트 + 함정 + 최소 템플릿
│   ├── music.md                   ← 음악 분석 / 정렬 / 상업 이용 가능 음원 / 믹스 / 원샷 BGM
│   ├── blender.md                 ← Plate 규격 / 명령 / Blender 5.3 함정 / 통합 / 서브 에이전트 지시서
│   ├── qa.md                      ← 검수 리듬 / 체크리스트 / 문제 → 해법 / 규격 검증
│   ├── cost-saving.md             ← 토큰·시간 절약(렌더 횟수 예산, 안티패턴)
│   └── styles-341.md              ← 341 스타일 라이브러리: 분류 / 검색 / 용도별 추천 / 통합 / 라이선스
├── scripts/
│   ├── preflight.py               ← 사전 점검
│   ├── new_project.py             ← 원클릭 프로젝트 생성(new_film.py + 폴더 + 템플릿 4종)
│   ├── new_film.py                ← index.html + film.js 뼈대 생성
│   ├── analyze_music.py           ← 음악: 에너지 표 / 액센트 / 중심 / BPM / 자동 구간 분할
│   ├── check_audio.py             ← 초당 라우드니스(음악 정지점, 끝부분 무음 검증)
│   ├── style_search.py            ← 341 스타일 검색(--q/--cat/--show/--random)
│   ├── fetch_wikimedia.py         ← Wikimedia Commons 검색 / 다운로드 / 라이선스 기록
│   └── make_poster.py             ← 1920×1080 커버 조판(금색 그라데이션 제목 + 훅 + 크레딧)
├── assets/
│   ├── templates/                 ← plan / storyboard / design / credits 작성 템플릿 4종
│   ├── blender/                   ← 검증된 Blender 씬 라이브러리: plate_lib.py / blender_plates.py / make_earth_grade.py
│   └── styles341/                 ← 341 스타일 프롬프트(md + 스틸 193장 + 오프라인 선택 페이지 + 라이선스)
└── examples/
    └── relativity/                ← 실제 완성작 《상대성이론 · 당신의 내비게이션》: film.js / design.md / plan.md / storyboard.md / overview.md
```

> 참고: `references/`의 핸드북은 중국어로 작성되어 있습니다. 영문 흐름은 [`SKILL.en.md`](SKILL.en.md)를 보세요.

---

## 🎬 예시: 139초 과학 단편은 어떻게 만들어졌나

`examples/relativity/`는 《상대성이론 · 당신의 내비게이션》의 전체 문서 아카이브입니다(완성 139초, 1080p):

- **주제**: GPS는 왜 상대성이론 없이는 안 되는가 — 위성 시계는 하루 7μs 느리고(특수상대론), 45μs 빠르다(일반상대론) → 합쳐서 +38μs → × 광속 ≈ 하루 11km 오차 → 엔지니어는 시계를 4.57mHz 느리게 맞춘다
- **음악**: 「Ambient Cinematic」(NastelBom, Pixabay) 133.3초. 분석으로 7구간을 나눠 가장 센 70–105초를 「38마이크로초 × 광속 = 하루 11km」에 맞춤
- **비주얼**: 딥스페이스 인스트루먼트 7색 팔레트, NASA 아폴로 17호 「블루 마블」 거대 지구, SLAM 타이포 + 화이트 플래시 + 충격파 + 화면 흔들림, 아인슈타인 1921년 초상·GPS 위성·NIST-F2 원자시계 실사 사진
- **3D**: Blender 5.3 + OptiX로 4초 무결점 루프 Plate(120프레임) 1장을 렌더해 오프닝과 마무리 인용에 사용
- **크레딧**: 참고문헌 4건(Ashby 2003, DOI 10.12942/lrr-2003-1 포함) + 이미지 출처 4건 + 음악 크레딧 + 「도식·축척 아님」
- **산출물**: `film.js`(592줄), `design.md`(724줄 디자인 문서), `plan.md`, `storyboard.md`, `overview.md`(사실 표)

---

## 🎨 341 스타일 라이브러리와 라이선스

- `assets/styles341/`는 오픈 컬렉션 《코드 애니메이션 · 341가지 스타일 프롬프트》에서 왔습니다(`风格挑选.html`을 더블클릭하면 오프라인 열람 가능, UI는 중국어).
- 사용법: `python scripts/style_search.py --q <키워드>` 또는 `--show A3`로 전체 프롬프트와 레퍼런스 구현을 봅니다. 용도별 추천은 `references/styles-341.md`.
- **라이선스**: 정리한 부분은 무료 사용·무료 재배포 가능. **강의·유료 Skill·유료 제품으로 포장해 판매하는 것은 금지**. 오픈소스 프로젝트에서 온 부분(L / V / X 계열)은 각자의 라이선스를 따릅니다 — `assets/styles341/许可与来源.md`와 `assets/styles341/第三方许可/` 참고.
- 이 저장소에서는 무료 공유 목적으로만 포함했습니다. 재배포 시 라이선스 파일을 남겨 주세요.

## 라이선스

- 이 저장소의 자체 제작 부분(SKILL 문서, scripts, templates, Blender 씬 라이브러리, 예제 코드·문서): **MIT**([`LICENSE`](LICENSE)).
- `engine/`: MIT(vibe-knowledge-film에서 유래, `engine/LICENSE`). `engine/fonts/`는 SIL OFL(`fonts/OFL-*.txt`).
- `assets/styles341/`: 위 자체 라이선스를 따르며 MIT가 적용되지 않습니다.

## 감사

- 2D 렌더링 엔진: `vibe-knowledge-film` (MIT, `engine/`에 내장)
- 영감: `vibe-knowledge-open`(Vibe 지식 대전 오픈소스판), `bang-motion`(반 PPT 모션 메서드)
- 소재: NASA(아폴로 17호 Blue Marble), Wikimedia Commons, NIST(퍼블릭 도메인/CC, 본편 크레딧 표기)
- 스타일 라이브러리 저자 및 오픈소스 프로젝트: `assets/styles341/许可与来源.md` 참고
