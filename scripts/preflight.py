# -*- coding: utf-8 -*-
"""preflight.py -- 开工前 5 秒体检：依赖 / 自带引擎 / 字体 / ffmpeg / 浏览器 / Blender / 风格库.

用法: python preflight.py [--json]
全部 ✓ → 直接开工。有 ✗ → 按下面的 → 提示安装即可。
跨平台：Windows / macOS / Linux（引擎、字体、风格库都随本仓库自带，不依赖任何外部技能平台）。
"""
import argparse, importlib.util, json, os, platform, shutil, sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SYS = platform.system()
CHROME_CANDIDATES = {
    "Windows": [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ],
    "Darwin": ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"],
    "Linux": ["/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/snap/bin/chromium"],
}.get(SYS, [])
BLENDER_CANDIDATES = [
    r"D:\Program Files\Blender Foundation\Blender 5.3\blender.exe",
    r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe",
    "/Applications/Blender.app/Contents/MacOS/Blender",
    "/usr/bin/blender",
]


def mod_ok(name):
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


def pw_chromium_dirs():
    """Playwright 自带 Chromium 常见安装目录"""
    out = []
    for env in ("PLAYWRIGHT_BROWSERS_PATH",):
        if os.environ.get(env):
            out.append(Path(os.environ[env]))
    if SYS == "Windows":
        out.append(Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright")
    elif SYS == "Darwin":
        out.append(Path.home() / "Library" / "Caches" / "ms-playwright")
    else:
        out.append(Path.home() / ".cache" / "ms-playwright")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rows = []   # (项目, 状态, 说明, 修复建议)

    rows.append(("Python", "OK" if sys.version_info >= (3, 9) else "MISS", f"{sys.version.split()[0]} · {SYS}",
                 "安装 Python 3.9+"))

    for m, pkg, optional in [("playwright", "playwright", False), ("PIL", "Pillow", False),
                             ("numpy", "numpy", False), ("scipy", "scipy", True)]:
        ok = mod_ok(m)
        rows.append((f"python:{pkg}", "OK" if ok else ("WARN" if optional else "MISS"), "已安装" if ok else "未安装",
                     f"pip install {pkg}" + ("   (仅 engine/audio.py 混音需要)" if optional else "")))

    for exe in ("ffmpeg", "ffprobe"):
        p = shutil.which(exe)
        rows.append((exe, "OK" if p else "MISS", p or "不在 PATH", "安装 ffmpeg 并加入 PATH (Windows: winget install Gyan.FFmpeg)"))

    chrome = next((c for c in CHROME_CANDIDATES if c and os.path.exists(c)), None) or shutil.which("google-chrome") or shutil.which("chrome")
    pw_ok = any(d.exists() and any(d.glob("chromium-*")) for d in pw_chromium_dirs() if str(d) not in ("", "."))
    if chrome:
        rows.append(("浏览器", "OK", chrome, ""))
    elif pw_ok:
        rows.append(("浏览器", "OK", "Playwright 自带 Chromium（engine/render.py 会自动回退使用）", ""))
    else:
        rows.append(("浏览器", "MISS", "既没有系统 Chrome/Chromium 也没有 Playwright Chromium",
                     "装 Chrome；或运行 `python -m playwright install chromium`"))

    rp = ROOT / "engine" / "render.py"
    rows.append(("自带引擎 engine/", "OK" if rp.exists() else "MISS", str(ROOT / "engine"),
                 "仓库不完整：请 git clone 整个仓库（engine/ 是随仓库自带的，不是外部依赖）"))
    fonts = ROOT / "engine" / "fonts"
    nfonts = len(list(fonts.glob("*.ttf"))) if fonts.exists() else 0
    rows.append(("引擎字体", "OK" if nfonts >= 5 else "MISS", f"{nfonts} 个 .ttf（Noto SC / Lora / JetBrains Mono …）",
                 "engine/fonts 缺失：重新 git clone 仓库（含 OFL 字体）"))

    nfw = HERE / "new_film.py"
    rows.append(("new_film.py", "OK" if nfw.exists() else "MISS", str(nfw), "scripts/new_film.py 缺失：重新 clone 仓库"))

    blender = next((b for b in BLENDER_CANDIDATES if os.path.exists(b)), None) or shutil.which("blender")
    rows.append(("Blender (可选)", "OK" if blender else "WARN", blender or "未找到（不做 3D 底板可忽略）",
                 "装 Blender 5.x；只有 3D Plate 需要，2D 成片不需要"))

    idx = ROOT / "assets" / "styles341" / "styles_index.json"
    n = 0
    if idx.exists():
        try:
            n = len(json.loads(idx.read_text(encoding="utf-8")))
        except Exception:
            pass
    rows.append(("341 风格库", "OK" if n >= 300 else "WARN", f"{n} 条",
                 "缺失可跑 python scripts/style_search.py --build"))

    scripts = ["analyze_music.py", "check_audio.py", "style_search.py", "fetch_wikimedia.py",
               "make_poster.py", "new_project.py", "preflight.py", "new_film.py"]
    missing = [s for s in scripts if not (HERE / s).exists()]
    rows.append(("scripts/", "OK" if not missing else "MISS", f"{len(scripts) - len(missing)}/{len(scripts)}",
                 "缺失: " + ", ".join(missing)))

    if a.json:
        print(json.dumps([dict(item=i, status=s, detail=d, fix=f) for i, s, d, f in rows], ensure_ascii=False, indent=1))
        return
    w = max(len(r[0]) for r in rows)
    print("Vibe Film Studio · 开工体检（自带引擎，无需任何技能平台）\n" + "-" * 62)
    bad = 0
    for item, st, detail, fix in rows:
        mark = {"OK": "✓", "WARN": "!", "MISS": "✗"}.get(st, "?")
        if st == "MISS":
            bad += 1
        print(f"{mark} {item:<{w}}  {detail}")
        if st == "MISS":
            print(f"    → {fix}")
    print("-" * 62)
    print("全部就绪，开工！" if bad == 0 else f"有 {bad} 项缺失（见上面的 → 提示），补完再开工。")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
