# -*- coding: utf-8 -*-
"""new_project.py -- 一键建一个新片工程 (目录 + 2D 引擎骨架 + 空文件夹 + 模板).

用法:
  python new_project.py <工程目录> [--world C] [--force]

做的事:
  1) 调本仓库自带的 scripts/new_film.py 生成 index.html + film.js 骨架 (--world C = 夜曲, B = 寓言)
  2) 建 assets/ audio/ renders/ renders/plates/ review/ poster/
  3) 把 assets/templates/ 里的 plan / storyboard / design / credits 模板拷进工程 (已存在则不覆盖)

引擎随仓库自带 (./engine)，不依赖 WorkBuddy：
  渲染:  python engine/render.py <工程> --sheet 16
  混音:  python engine/audio.py  <工程> --bgm 曲子.mp3 -8
"""
import argparse, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
VK = HERE if (HERE / "new_film.py").exists() else SKILL


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proj")
    ap.add_argument("--world", default="C", choices=["C", "B"])
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    proj = Path(a.proj).resolve()
    proj.mkdir(parents=True, exist_ok=True)
    new_film = VK / "new_film.py"
    if not new_film.exists():
        print("找不到 new_film.py:", new_film, "→ 确认仓库完整（scripts/new_film.py + engine/ 都应在）"); sys.exit(1)
    cmd = [sys.executable, str(new_film), str(proj), "--world", a.world]
    if a.force:
        cmd.append("--force")
    subprocess.run(cmd, check=True)
    for d in ["assets", "audio", "renders", "renders/plates", "review", "poster"]:
        (proj / d).mkdir(parents=True, exist_ok=True)
    for tpl in ["plan_template.md", "storyboard_template.md", "design_template.md", "credits_template.md"]:
        src = SKILL / "assets" / "templates" / tpl
        dst = proj / tpl.replace("_template", "")
        if src.exists() and (not dst.exists()):
            shutil.copy(src, dst)
    print("工程就绪:", proj)
    print("目录: assets/ audio/ renders/ review/ poster/  文件: index.html film.js plan.md storyboard.md design.md credits.md")
    print("下一步: 读 plan.md / storyboard.md 模板，按 SKILL.md 的 P1–P9 走；改完 film.js 后用 engine/render.py --sheet 看效果。")


if __name__ == "__main__":
    main()
