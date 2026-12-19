# -*- coding: utf-8 -*-
"""fetch_wikimedia.py -- 从维基共享资源 (Wikimedia Commons) 搜图/下图并记录许可 (免费可商用素材来源).

为什么用它: NASA / 政府作品多为公有领域; Commons 上每张图的许可都可查、可商用, 比搜索引擎图片安全.

用法:
  python fetch_wikimedia.py search "GPS satellite" --limit 10
  python fetch_wikimedia.py get "File:GPS Satellite NASA art-iif.jpg" --out assets --name gps_sat.jpg
  python fetch_wikimedia.py special "Sputnik_asm.jpg" --out assets --name sputnik_1.jpg   # 已知文件名时用 Special:FilePath
  加 --meta assets/CREDITS.md 会把 文件/许可/作者/来源链接 追加成一行 markdown 表

环境注意 (Windows):
  * 走代理时 Windows 自带 schannel 的 TLS 协商会卡住 → 本脚本统一用 curl --tlsv1.2 --tls-max 1.2
  * API 偶尔返回 "too busy" (限流) → 稍等重试即可
  * upload.wikimedia.org 下载也要带 User-Agent
  * NASA images-api (images-api.nasa.gov) / images-assets.nasa.gov 的 CDN 常 403, Commons 更稳
"""
import argparse, json, os, subprocess, sys, urllib.parse
from datetime import datetime
from pathlib import Path

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) VibeFilmStudio/1.0"
API = "https://commons.wikimedia.org/w/api.php"


def curl(url, binary=False, timeout=60, retries=4):
    import time
    last = None
    for k in range(retries):
        cmd = ["curl", "-sS", "-L", "-m", str(timeout), "--tlsv1.2", "--tls-max", "1.2", "-A", UA, url]
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if r.returncode == 0 and len(r.stdout) > 0:
            return r.stdout if binary else r.stdout.decode("utf-8", "replace")
        last = r.stderr.decode("utf-8", "replace")[:200]
        time.sleep(0.8 + k)
    raise RuntimeError("curl failed: " + (last or "empty"))


def api(params):
    params = dict(params, format="json")
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            txt = curl(url)
            d = json.loads(txt)
            if "error" in d:
                raise RuntimeError(str(d["error"])[:200])
            return d
        except Exception as e:
            if attempt == 2:
                raise
            print("retry:", e, file=sys.stderr)


def cmd_search(a):
    d = api({"action": "query", "generator": "search",
             "gsrsearch": f"{a.query} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": a.limit,
             "prop": "imageinfo", "iiprop": "url|size|extmetadata"})
    pages = (d.get("query") or {}).get("pages") or {}
    if not pages:
        print("没有结果 (可能被限流, 重试一次)")
        return
    for p in sorted(pages.values(), key=lambda x: x.get("index", 0)):
        ii = p["imageinfo"][0]
        md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "?")
        print(f"[{lic}] {ii['width']}x{ii['height']} | {p['title']}")
        print(f"    {ii['url']}")


def meta_row(title, md):
    lic = md.get("LicenseShortName", {}).get("value", "?")
    artist = md.get("Artist", {}).get("value", "")
    import re
    artist = re.sub(r"<[^>]+>", "", artist).strip()[:60]
    page = "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
    return f"| {title.replace('File:', '')} | {lic} | {artist} | {page} |"


def cmd_get(a, special=False):
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if special:
        url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(a.title)
        data = curl(url, binary=True)
        if len(data) < 2000:
            print("下载失败或文件太小:", len(data)); return
    else:
        q = a.title if a.title.startswith("File:") else "File:" + a.title
        d = api({"action": "query", "titles": q, "prop": "imageinfo", "iiprop": "url|size|extmetadata"})
        pages = d["query"]["pages"]
        page = next(iter(pages.values()))
        if "imageinfo" not in page:
            print("没找到:", q)
            # 兜底: Special:FilePath
            url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(q.replace("File:", ""))
            data = curl(url, binary=True)
        else:
            ii = page["imageinfo"][0]
            url = ii["url"]
            data = curl(url, binary=True)
            if a.meta:
                Path(a.meta).parent.mkdir(parents=True, exist_ok=True)
                if not Path(a.meta).exists():
                    Path(a.meta).write_text("| 文件 | 许可 | 作者 | 来源 |\n|---|---|---|---|\n", encoding="utf-8")
                with open(a.meta, "a", encoding="utf-8") as f:
                    f.write(meta_row(q, ii.get("extmetadata", {})) + "\n")
    name = a.name or os.path.basename(urllib.parse.unquote(a.title)).replace(" ", "_")
    dst = out / name
    dst.write_bytes(data)
    head = data[:8].hex()
    print(f"saved {dst}  {len(data)/1024:.0f} KB  head={head}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("search"); s1.add_argument("query"); s1.add_argument("--limit", type=int, default=10)
    s2 = sub.add_parser("get"); s2.add_argument("title"); s2.add_argument("--out", default="assets"); s2.add_argument("--name", default=""); s2.add_argument("--meta", default="")
    s3 = sub.add_parser("special"); s3.add_argument("title"); s3.add_argument("--out", default="assets"); s3.add_argument("--name", default=""); s3.add_argument("--meta", default="")
    a = ap.parse_args()
    if a.cmd == "search":
        cmd_search(a)
    elif a.cmd == "get":
        cmd_get(a, special=False)
    else:
        cmd_get(a, special=True)


if __name__ == "__main__":
    main()
