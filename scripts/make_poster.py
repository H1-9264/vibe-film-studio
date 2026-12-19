# -*- coding: utf-8 -*-
"""make_poster.py -- 用成片的一帧「干净底图」+ Pillow 排一张 1920x1080 视频封面.

流程 (两步):
  1) 出干净底图 (关掉字幕/章节标, 只渲一帧):
       在 film.js 里临时把  K.subs(...)  和  K.chapterMark(...)  两行注释掉
       python .../vibe-knowledge-film/engine/render.py <工程> --stills 131
       把 review/s_0131.00.png 存成 review/poster_base.png  (之后记得把 film.js 还原)
  2) 排版:
       python make_poster.py --base review/poster_base.png --out poster/cover_1920x1080.png \
         --title 相对论 --sub 你的导航 --en "RELATIVITY · IN YOUR POCKET" \
         --hook "每天 38 微秒  →  漂 11 公里" --credit "ASHBY 2003 · NASA APOLLO 17 · WIKIMEDIA · NIST"

设计规则 (深空仪表 / 夜曲 风格):
  * 标题左上, 金色渐变 (从 #FFF3D6 → #FFD978 → #FFC857 → #F59A3C), 宋体 900, 带同色柔光
  * sub 用白色宋体 600 紧跟在 title 后面; en 用等宽小字 24px 字距 3, 放在标题字形底部之下 (按 bbox 动态避让, 不要按固定行高!)
  * 底部一条压暗 scrim (880→1080, 0→205/255) 托住信息条; 左下 hook, 右下 credit (等宽 16px 雾色)
  * 画面里的 3D 主体 / 金色大字 不要被文字盖住: 放之前先看底图留白
字体取引擎自带 (NotoSerifSC-VF / NotoSansSC-VF / JetBrainsMono), 支持可变字重 set_variation_by_axes.
"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
FONT_DIRS = [
    r"C:/Users/admin/.workbuddy/skills/vibe-knowledge-film/engine/fonts/",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts") + "/",
]
GOLD_STOPS = [(0, (255, 243, 214)), (0.35, (255, 217, 120)), (0.7, (255, 200, 87)), (1, (245, 154, 60))]
WHITE = (243, 246, 252)
MIST = (140, 151, 181)


def font_file(name):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name + " not found in " + str(FONT_DIRS))


def F(name, size, w=None):
    f = ImageFont.truetype(font_file(name), size)
    if w:
        try:
            f.set_variation_by_axes([w])
        except Exception as e:
            print("warn variation:", e)
    return f


def scrim(y0, y1, a0, a1, rgb=(2, 5, 12)):
    t = np.clip((np.arange(H) - y0) / max(1, (y1 - y0)), 0, 1)
    al = (a0 + (a1 - a0) * t).astype(np.uint8)
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = rgb
    arr[..., 3] = al[:, None]
    return Image.fromarray(arr, "RGBA")


def text_mask(text, font, xy, spacing=0.0):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=255)
        x += d.textlength(ch, font=font) + spacing
    return m, x


def color_layer(mask, color):
    lay = Image.new("RGBA", (W, H), tuple(color) + (0,))
    lay.putalpha(mask)
    return lay


def grad_layer(mask, stops):
    bbox = mask.getbbox()
    if not bbox:
        return Image.new("RGBA", (W, H), (0, 0, 0, 0))
    y0, y1 = bbox[1], bbox[3]
    tt = np.clip((np.arange(H) - y0) / max(1, (y1 - y0 - 1)), 0, 1)
    arr = np.zeros((H, W, 3), np.float32)
    for i in range(3):
        arr[:, :, i] = np.interp(tt, [s[0] for s in stops], [s[1][i] for s in stops])[:, None]
    lay = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
    lay.putalpha(mask)
    return lay


def paint(img, text, xy, font, spacing=0, fill=None, stops=None, glow=None, glow_r=18, glow_a=0.5):
    mask, xend = text_mask(text, font, xy, spacing)
    if glow is not None:
        gm = mask.filter(ImageFilter.GaussianBlur(glow_r)).point(lambda v: int(min(255, v * glow_a)))
        img = Image.alpha_composite(img, color_layer(gm, glow))
    lay = grad_layer(mask, stops) if stops else color_layer(mask, fill or WHITE)
    img = Image.alpha_composite(img, lay)
    return img, xend


def measure(text, font, spacing=0):
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    return sum(d.textlength(ch, font=font) + spacing for ch in text) - spacing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="干净底图 png")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="", help="金色大字标题 (左上)")
    ap.add_argument("--sub", default="", help="白色副题, 跟在 title 右边")
    ap.add_argument("--en", default="", help="等宽英文小字, 放在标题下方")
    ap.add_argument("--hook", default="", help="左下信息条正文")
    ap.add_argument("--hook-en", default="", help="左下第二行小字 (可选)")
    ap.add_argument("--credit", default="", help="右下等宽小字")
    ap.add_argument("--x", type=int, default=64)
    ap.add_argument("--y", type=int, default=40)
    ap.add_argument("--title-size", type=int, default=52)
    ap.add_argument("--scrim", type=float, default=205, help="底部压暗最大 alpha 0..255; 0=不加")
    a = ap.parse_args()

    img = Image.open(a.base).convert("RGB")
    if img.size != (W, H):
        img = img.resize((W, H), Image.LANCZOS)
    img = img.convert("RGBA")
    if a.scrim > 0:
        img = Image.alpha_composite(img, scrim(880, 1080, 0, int(a.scrim)))

    # ---- 左上：标题 ----
    if a.title:
        ft = F("NotoSerifSC-VF.ttf", a.title_size, 900)
        img, tx = paint(img, a.title, (a.x - 2, a.y), ft, spacing=max(2, a.title_size * 0.06), stops=GOLD_STOPS,
                        glow=(255, 200, 87), glow_r=14, glow_a=0.45)
        tb = a.y + ft.getbbox(a.title)[3]
        if a.sub:
            fs = F("NotoSerifSC-VF.ttf", int(a.title_size * 0.62), 600)
            img, _ = paint(img, a.sub, (tx + a.title_size * 0.14, a.y + a.title_size * 0.52), fs, spacing=3, fill=WHITE)
            tb = max(tb, a.y + a.title_size * 0.52 + fs.getbbox(a.sub)[3])
        if a.en:
            fe = F("JetBrainsMono.ttf", 15)
            img, _ = paint(img, a.en, (a.x + 4, tb + 10), fe, spacing=2.5, fill=MIST)

    # ---- 左下：hook ----
    if a.hook:
        fh = F("NotoSansSC-VF.ttf", 31, 600)
        img, _ = paint(img, a.hook, (a.x, 992), fh, spacing=2, fill=WHITE)
    if a.hook_en:
        fh2 = F("JetBrainsMono.ttf", 14)
        img, _ = paint(img, a.hook_en, (a.x + 2, 1036), fh2, spacing=2, fill=MIST)

    # ---- 右下：credit ----
    if a.credit:
        fc = F("JetBrainsMono.ttf", 16)
        cw = measure(a.credit, fc, 1.5)
        img, _ = paint(img, a.credit, (W - a.x - cw, 1006), fc, spacing=1.5, fill=(150, 160, 186))

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    img.convert("RGB").save(a.out)
    print("saved", a.out, img.size)


if __name__ == "__main__":
    main()
