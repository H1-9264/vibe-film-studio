# -*- coding: utf-8 -*-
"""preflight.py -- 开工前 5 秒体检：依赖 / 引擎 / 字体 / ffmpeg / 浏览器 / Blender / 风格库.

用法: python preflight.py [--json]
全部 ✓ → 直接开工。有 ✗ → 按最后一列提示安装即可。
"""
import argparse, importlib.util, json, os, shutil, sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VK_DEFAULT = Path.home() / ".workbuddy" / "skills" / "vibe-knowledge-film"
CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"D:\Program Files\Google\Chrome\Application\chrome.exe",
]
BLENDER_CANDIDATES = [
    r"D:\Program Files\Blender Foundation\Blender 5.3\blender.exe",
    r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe",
]


def mod_ok(name):
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rows = []   # (项目, 状态, 说明, 修复建议)

    msg = sys.version.split()[0]
    rows.append(("Python", "OK" if sys.version_info >= (3, 9) else "MISS", msg, "安装 Python 3.9+"))

    for m, pkg, optional in [("playwright", "playwright", False), ("PIL", "Pillow", False),
                             ("numpy", "numpy", False), ("scipy", "scipy", True)]:
        ok = mod_ok(m)
        rows.append((f"python:{pkg}", "OK" if ok else ("WARN" if optional else "MISS"), "已安装" if ok else "未安装",
                     f"pip install {pkg}" + ("   (仅 audio.py 混音需要)" if optional else "")))

    for exe in ("ffmpeg", "ffprobe"):
        p = shutil.which(exe)
        rows.append((exe, "OK" if p else "MISS", p or "不在 PATH", "安装 ffmpeg 并加入 PATH"))

    chrome = next((c for c in CHROME_CANDIDATES if os.path.exists(c)), None) or shutil.which("chrome")
    rows.append(("Chrome", "OK" if chrome else "MISS", chrome or "未找到 chrome.exe", "装 Chrome；playwright 用 channel='chrome'"))

    vk = Path(os.environ.get("VK_HOME", VK_DEFAULT))
    rp = vk / "engine" / "render.py"
    rows.append(("引擎 vibe-knowledge-film", "OK" if rp.exists() else "MISS", str(vk),
                 "需要 ~/.workbuddy/skills/vibe-knowledge-film（含 engine/ 与 scripts/new_film.py）"))
    fonts = vk / "engine" / "fonts"
    nfonts = len(list(fonts.glob("*"))) if fonts.exists() else 0
    rows.append(("引擎字体", "OK" if nfonts >= 5 else "MISS", f"{nfonts} 个字体文件", "缺引擎字体，重新安装 vibe-knowledge-film 技能"))

    nfw = vk / "scripts" / "new_film.py"
    rows.append(("new_film.py", "OK" if nfw.exists() else "MISS", str(nfw), "随 vibe-knowledge-film 提供"))

    blender = next((b for b in BLENDER_CANDIDATES if os.path.exists(b)), None) or shutil.which("blender")
    rows.append(("Blender (可选)", "OK" if blender else "WARN", blender or "未找到（不做 3D 底板可忽略）",
                 "装 Blender 5.x；只有 3D Plate 需要"))

    idx = ROOT / "assets" / "styles341" / "styles_index.json"
    n = 0
    if idx.exists():
        try:
            d = json.loads(idx.read_text(encoding="utf-8"))
            n = len(d)
        except Exception:
            pass
    rows.append(("341 风格库", "OK" if n >= 300 else "WARN", f"{n} 条", "index 缺失可跑 python scripts/style_search.py --build"))

    scripts = ["analyze_music.py", "check_audio.py", "style_search.py", "fetch_wikimedia.py", "make_poster.py", "new_project.py", "preflight.py"]
    missing = [s for s in scripts if not (HERE / s).exists()]
    rows.append(("skill 脚本", "OK" if not missing else "MISS", "7/7" if not missing else "缺: " + ", ".join(missing), "重新解压 skill 包"))

    if a.json:
        print(json.dumps([dict(item=i, status=s, detail=d, fix=f) for i, s, d, f in rows], ensure_ascii=False, indent=1))
        return
    w = max(len(r[0]) for r in rows)
    print("Vibe Film Studio · 开工体检\n" + "-" * 60)
    bad = 0
    for item, st, detail, fix in rows:
        mark = {"OK": "✓", "WARN": "!", "MISS": "✗"}.get(st, "?")
        if st == "MISS":
            bad += 1
        print(f"{mark} {item:<{w}}  {detail}")
        if st == "MISS":
            print(f"    → {fix}")
    print("-" * 60)
    print("全部就绪，开工！" if bad == 0 else f"有 {bad} 项缺失（见上面的 → 提示），补完再开工。")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
