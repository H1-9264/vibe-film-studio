# -*- coding: utf-8 -*-
"""style_search.py -- 检索随 skill 附带的「341 风格提示词」库.

用法:
  python style_search.py --build                      重建索引 assets/styles341/styles_index.json
  python style_search.py --list                       列出全部（按类别分组, 紧凑格式）
  python style_search.py --cat M                      按类别列: A B C D E F G 或 M K Z H L V X R O（也接受 大类前缀: AG/M/K/Z/H/L/V/X/R/O）
  python style_search.py --q 星空 粒子 光              关键词检索（多词 AND, 匹配 名称/长什么样/适合/关键词）
  python style_search.py --show A3                    打印某条的完整提示词（原 md）
  python style_search.py --random --cat AG            随机抽一条
  python style_search.py --has-still                  只看带静帧的（可在任意命令后加）
说明:
  静帧位于 assets/styles341/风格提示词/<分类目录>/<id>_<名>.jpg；离线挑选页 assets/styles341/风格挑选.html 可双击打开。
  许可: 免费使用、可转发；禁止包装为付费课程/付费 skills 出售（见 assets/styles341/许可与来源.md）。
"""
import argparse, json, random, re, sys
from pathlib import Path

try:  # Windows 控制台默认 GBK, 统一转 UTF-8 防止中文乱码
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STYLES = ROOT / "assets" / "styles341" / "风格提示词"
INDEX = ROOT / "assets" / "styles341" / "styles_index.json"


def parse_md(p: Path):
    txt = p.read_text(encoding="utf-8", errors="replace")
    title = ""
    m = re.search(r"^#\s+(.+)$", txt, re.M)
    if m:
        title = m.group(1).strip()
    sid = p.stem.split("_")[0]
    fields = {}
    for key in ("分类", "长什么样", "适合", "关键词", "风格", "年份"):
        mm = re.search(r"^-\s*%s[：:]\s*(.+)$" % key, txt, re.M)
        if mm:
            fields[key] = mm.group(1).strip()
    prompt = ""
    pm = re.search(r"##\s*风格提示词\s*\n(.+)", txt, re.S)
    if pm:
        prompt = pm.group(1).strip()
    return {
        "id": sid,
        "title": title or p.stem,
        "name": re.sub(r"^%s\s+" % re.escape(sid), "", title or p.stem).strip(),
        "cat": fields.get("分类", ""),
        "look": fields.get("长什么样", ""),
        "fit": fields.get("适合", ""),
        "kw": fields.get("关键词", ""),
        "prompt_head": prompt[:160].replace("\n", " "),
        "path": str(p.relative_to(ROOT)).replace("\\", "/"),
        "still": str(p.with_suffix(".jpg").relative_to(ROOT)).replace("\\", "/") if p.with_suffix(".jpg").exists() else "",
    }


def cat_letter(item):
    c = item.get("cat", "")
    m = re.match(r"([A-Z])", c)
    if m:
        return m.group(1)
    sid = item["id"]
    return re.match(r"([A-Z]+)", sid).group(1)[0] if re.match(r"([A-Z]+)", sid) else "?"


def build():
    items = [parse_md(p) for p in sorted(STYLES.rglob("*.md"))]
    items.sort(key=lambda x: (x["id"][0], int(re.sub(r"\D", "", x["id"]) or 0), x["id"]))
    INDEX.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    return items


def load(refresh=False):
    if refresh or not INDEX.exists():
        return build()
    return json.loads(INDEX.read_text(encoding="utf-8"))


def fmt(it, n=None):
    line = f"{it['id']:>4}  {it['name']}  —  {it['look'] or it['prompt_head'][:48]}"
    if it["fit"]:
        line += f"  〔适合: {it['fit']}〕"
    if it["still"]:
        line += "  [有静帧]"
    return (line[: n] if n else line)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--cat", default="")
    ap.add_argument("--q", nargs="+", default=[])
    ap.add_argument("--show", default="")
    ap.add_argument("--random", action="store_true")
    ap.add_argument("--has-still", action="store_true")
    ap.add_argument("--limit", type=int, default=60)
    a = ap.parse_args()

    if a.build:
        items = build()
        print("indexed", len(items), "styles ->", INDEX)
        return
    items = load()
    if a.has_still:
        items = [i for i in items if i["still"]]

    if a.show:
        sid = a.show.upper()
        hit = next((i for i in items if i["id"].upper() == sid), None)
        if not hit:
            print("not found:", sid); sys.exit(1)
        md = (ROOT / hit["path"]).read_text(encoding="utf-8", errors="replace")
        print(md)
        if hit["still"]:
            print("\n[still]", ROOT / hit["still"])
        return

    if a.random:
        if a.cat:
            pool = [i for i in items if i["id"].startswith(a.cat.upper()) or cat_letter(i) == a.cat.upper()[0]]
            items = pool or items
        hit = random.choice(items)
        print(fmt(hit)); return

    if a.cat:
        c = a.cat.upper()
        if c == "AG":
            items = [i for i in items if i["id"][0] in "ABCDEFG"]
        elif len(c) == 1:
            items = [i for i in items if cat_letter(i) == c or i["id"].startswith(c)]
        else:
            items = [i for i in items if i["id"].startswith(c)]
    if a.q:
        qs = [q.lower() for q in a.q]

        def score(i):
            hay = (i["name"] + " " + i["title"] + " " + i["look"] + " " + i["fit"] + " " + i["kw"] + " " + i["prompt_head"]).lower()
            return sum(1 for q in qs if q in hay)

        scored = [(score(i), i) for i in items]
        items = [i for s, i in sorted(scored, key=lambda x: -x[0]) if s > 0]

    if not a.list and not a.cat and not a.q:
        ap.print_help(); return
    print(f"共 {len(items)} 条（显示前 {min(len(items), a.limit)}）")
    for it in items[: a.limit]:
        print(fmt(it))


if __name__ == "__main__":
    main()
