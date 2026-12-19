# -*- coding: utf-8 -*-
"""new_project.py -- 一键建一个新片工程 (目录 + 2D 引擎骨架 + 空文件夹 + 模板).

用法:
  python new_project.py <工程目录> [--world C] [--force]

做的事:
  1) 调 vibe-knowledge-film/scripts/new_film.py 生成 index.html + film.js 骨架 (--world C = 夜曲, B = 寓言)
  2) 建 assets/ audio/ renders/ renders/plates/ review/ poster/
  3) 把 templates/plan_template.md、storyboard_template.md 拷进工程 (已存在则不覆盖)
引擎路径: 环境变量 VK_HOME 或默认 ~/.workbuddy/skills/vibe-knowledge-film
"""
import argparse, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
VK = Path(os.environ.get("VK_HOME", Path.home() / ".workbuddy" / "skills" / "vibe-knowledge-film"))
if not VK.exists():
    # 常见备选
    for cand in [Path("C:/Users/admin/.workbuddy/skills/vibe-knowledge-film")]:
        if cand.exists():
            VK = cand; break


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proj")
    ap.add_argument("--world", default="C", choices=["C", "B"])
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    proj = Path(a.proj).resolve()
    proj.mkdir(parents=True, exist_ok=True)
    new_film = VK / "scripts" / "new_film.py"
    if not new_film.exists():
        print("找不到 new_film.py:", new_film, "→ 设 VK_HOME 指向 vibe-knowledge-film 技能目录"); sys.exit(1)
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


if __name__ == "__main__":
    main()
