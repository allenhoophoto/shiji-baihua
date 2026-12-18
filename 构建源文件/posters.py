# -*- coding: utf-8 -*-
"""《史記》白話 · 宣传海报排版（PIL 精确排版，色彩取自 App 主题变量）"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ROOT = "/Users/hdx/Doubao/chats/2026-11-28/new-chat"
OUT = os.path.join(ROOT, "海报-v3")
os.makedirs(OUT, exist_ok=True)

# ---------- 主题色（与 app 的 :root 变量一一对应）----------
INK  = (14, 12, 10)        # --bg   #0e0c0a
INK2 = (21, 18, 16)        # --bg2  #151210
PAPER = (234, 226, 210)    # day --bg  #eae2d2
TX   = (216, 205, 183)     # --tx   #d8cdb7
TX2  = (154, 141, 119)     # --tx2  #9a8d77
TX3  = (102, 92, 77)       # --tx3  #665c4d
ZHU  = (160, 61, 41)       # --zhu  #a03d29
JIN  = (184, 150, 79)      # --jin  #b8964f
DARKTX = (43, 36, 29)      # day --tx  #2b241d
DARKTX2 = (107, 95, 80)    # day --tx2 #6b5f50

FONT = "/System/Library/Fonts/Supplemental/Songti.ttc"
F_TC_B = lambda s: ImageFont.truetype(FONT, s, index=2)   # Songti TC Bold
F_SC_K = lambda s: ImageFont.truetype(FONT, s, index=0)   # Songti SC Black
F_SC_B = lambda s: ImageFont.truetype(FONT, s, index=1)   # Songti SC Bold
F_SC_L = lambda s: ImageFont.truetype(FONT, s, index=3)   # Songti SC Light
F_SC_R = lambda s: ImageFont.truetype(FONT, s, index=6)   # Songti SC Regular

W, H = 1080, 1440
M = 84


def canvas(bg=INK, grain=2.2):
    """纯 PIL：底色 + 温和暗角（中心亮、四角微暗）"""
    im = Image.new("RGB", (W, H), bg)
    g = Image.radial_gradient("L").resize((W, H), Image.BILINEAR)
    mask = g.point(lambda v: 255 - int(v * 0.11 * (1 if grain < 3 else 0.6)))
    im = ImageChops.multiply(im, Image.merge("RGB", (mask, mask, mask)))
    return im


def sp_text(d, xy, s, font, fill, sp=0.0, anchor="la"):
    """带字距的逐字绘制，anchor: la(左) / ma(中) / ra(右)"""
    widths = [d.textlength(ch, font=font) for ch in s]
    total = sum(widths) + sp * (len(s) - 1)
    x = xy[0]
    if anchor == "ma":
        x -= total / 2
    elif anchor == "ra":
        x -= total
    an = "ls" if anchor.endswith("s") else "la"
    for ch, w in zip(s, widths):
        d.text((x, xy[1]), ch, font=font, fill=fill, anchor=an)
        x += w + sp
    return total


def v_text(d, xy, s, font, fill, sp=0.0):
    """竖排：逐字向下"""
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=font, fill=fill)
        y += font.size + sp
    return y


def line_h(d, y, x0=M, x1=W - M, color=(42, 36, 30), w=1):
    d.line([(x0, y), (x1, y)], fill=color, width=w)


def shot(path, width, crop=None, radius=26, shadow=1.0):
    """截图切片：等比缩放 / 裁切 / 圆角 / 细描边 / 投影"""
    im = Image.open(path).convert("RGB")
    if crop:  # (left,top,right,bottom) 以原图坐标为比例
        l, t, r, b = [int(v) for v in crop]
        im = im.crop((l, t, r, b))
    w, h = im.size
    im = im.resize((width, int(h * width / w)), Image.LANCZOS)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1],
                                           radius=radius, fill=255)
    # 投影
    if shadow:
        sh = Image.new("L", (im.size[0] + 120, im.size[1] + 120), 0)
        sh.paste(mask, (60, 60 + 14))
        sh = sh.filter(ImageFilter.GaussianBlur(30))
        sh = sh.point(lambda v: int(v * 0.55 * shadow))
        base = Image.new("RGBA", sh.size, (0, 0, 0, 255))
        base.putalpha(sh)
        im = im.convert("RGBA")
        im.putalpha(mask)
        layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        layer.alpha_composite(base)
        layer.alpha_composite(im, (60, 60))
        # 描边
        dd = ImageDraw.Draw(layer)
        dd.rounded_rectangle([60, 60, 60 + im.size[0] - 1, 60 + im.size[1] - 1],
                             radius=radius, outline=(216, 205, 183, 34), width=1)
        return layer
    im = im.convert("RGBA")
    im.putalpha(mask)
    return im



def stitch(path, width, segs, gap=26, radius=22):
    """把同一张截图的若干横段按顺序拼接，段间留缝（编辑式省略）"""
    im = Image.open(path).convert("RGB")
    pieces = [im.crop((0, a, im.size[0], b)) for a, b in segs]
    total_h = sum(p.size[1] for p in pieces) + gap * (len(pieces) - 1)
    canvas_ = Image.new("RGB", (im.size[0], total_h), INK)
    y = 0
    for i, pc in enumerate(pieces):
        canvas_.paste(pc, (0, y))
        y += pc.size[1]
        if i < len(pieces) - 1:
            y += gap
    w, h = canvas_.size
    canvas_ = canvas_.resize((width, int(h * width / w)), Image.LANCZOS)
    mask = Image.new("L", canvas_.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, canvas_.size[0] - 1, canvas_.size[1] - 1],
                                           radius=radius, fill=255)
    sh = Image.new("L", (canvas_.size[0] + 120, canvas_.size[1] + 120), 0)
    sh.paste(mask, (60, 74))
    sh = sh.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * 0.55))
    base = Image.new("RGBA", sh.size, (0, 0, 0, 255))
    base.putalpha(sh)
    img = canvas_.convert("RGBA")
    img.putalpha(mask)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.alpha_composite(base)
    layer.alpha_composite(img, (60, 60))
    dd = ImageDraw.Draw(layer)
    dd.rounded_rectangle([60, 60, 60 + img.size[0] - 1, 60 + img.size[1] - 1],
                         radius=radius, outline=(216, 205, 183, 34), width=1)
    return layer


def paste_shot(base, s, xy):
    base.alpha_composite(s, xy)


def seal(d, xy, size, text, bg=ZHU, fg=(240, 232, 216), fs=None):
    """朱红方印"""
    box = [xy[0], xy[1], xy[0] + size, xy[1] + size]
    d.rounded_rectangle(box, radius=4, fill=bg)
    f = F_TC_B(fs or int(size * 0.55))
    sp_text(d, (xy[0] + size / 2, xy[1] + size / 2 - f.size / 2 * 1.0), text, f, fg,
            sp=0, anchor="ma")


TOTAL = 6


def header(d, idx, dark=False):
    c = TX if not dark else DARKTX
    c2 = TX3 if not dark else DARKTX2
    sp_text(d, (M, 74), "史記", F_TC_B(26), c, sp=6)
    sp_text(d, (W - M, 78), "NO.%02d / %02d" % (idx, TOTAL), F_SC_L(19), c2, sp=3, anchor="ra")


def footer(d, s, dark=False):
    line_h(d, H - 116, color=(42, 36, 30) if not dark else (204, 194, 176))
    sp_text(d, (M, H - 96), s, F_SC_L(20), TX3 if not dark else DARKTX2, sp=2)


# ---------------- 01 封面 ----------------
def p01():
    im = canvas().convert("RGBA")
    d = ImageDraw.Draw(im)
    header(d, 1)

    seal(d, (M, 210), 76, "史", fs=38)

    sp_text(d, (W / 2, 410), "史記", F_TC_B(246), TX, sp=18, anchor="ma")
    line_h(d, 766, x0=W / 2 - 130, x1=W / 2 + 130, color=JIN, w=2)
    sp_text(d, (W / 2, 808), "白话　一百三十篇", F_SC_L(31), TX2, sp=9, anchor="ma")

    line_h(d, 958, x0=W / 2 - 150, x1=W / 2 + 150, color=(44, 38, 32))
    sp_text(d, (W / 2, 992), "一百三十篇　·　五十二万六千五百字　·　七百七十五则典故",
            F_SC_L(23), TX2, sp=4, anchor="ma")

    sp_text(d, (W / 2, 1180), "本纪十二　表十　书八　世家三十　列传七十",
            F_SC_L(20), (126, 114, 96), sp=6, anchor="ma")

    footer(d, "ANDROID　·　《史記》白话读本　·　v1.0")
    im.convert("RGB").save(os.path.join(OUT, "01-封面.png"), optimize=True)


# ---------------- 02 同屏对照 ----------------
def p02():
    im = canvas().convert("RGBA")
    d = ImageDraw.Draw(im)
    header(d, 2)

    sp_text(d, (M, 200), "对照", F_SC_L(21), JIN, sp=10)
    sp_text(d, (M - 3, 246), "原文在上，白话在下", F_SC_K(56), TX, sp=3)
    sp_text(d, (M, 356), "同一段话，繁体原句用一道朱线标出，简体译文紧跟其后。", F_SC_L(22), TX2, sp=1)
    sp_text(d, (M, 394), "读不通的地方，眼睛不用跳页。", F_SC_L(22), TX2, sp=1)

    s = stitch("/tmp/u1.png", 580, [(0, 556), (1156, 2000)], gap=24, radius=22)
    paste_shot(im, s, (int(W / 2 - 580 / 2 - 60), 466))

    footer(d, "原文 · 繁体　│　白话 · 简体　│　逐段一一对应")
    im.convert("RGB").save(os.path.join(OUT, "02-对照.png"), optimize=True)


# ---------------- 03 查得到 ----------------
def p03():
    im = canvas().convert("RGBA")
    d = ImageDraw.Draw(im)
    header(d, 3)

    sp_text(d, (M, 186), "索引", F_SC_L(21), JIN, sp=10)
    sp_text(d, (M - 6, 232), "查得到", F_SC_K(98), TX, sp=8)

    s = shot(os.path.join(ROOT, "截图/人物页-左栏等分.png"), 470,
             crop=(0, 0, 1080, 1080), radius=22)
    paste_shot(im, s, (W - 84 - 470 - 60, 200))

    rows = [("人物", "按人名聚合，落到每一段出处"),
            ("时代", "十二本纪串成一条时间轴"),
            ("专题", "散在各篇的同题，重编成一组"),
            ("典故", "成语名句，七百七十五条")]
    y = 752
    for i, (k, v) in enumerate(rows):
        if i:
            line_h(d, y - 40, color=(34, 29, 24))
        sp_text(d, (M, y), k, F_SC_B(33), TX, sp=6)
        sp_text(d, (M + 170, y + 29), v, F_SC_L(21), TX2, sp=1, anchor="ls")
        y += 122

    footer(d, "人物　·　时代　·　专题　·　典故　　｜　　四套索引，皆可直达原文")
    im.convert("RGB").save(os.path.join(OUT, "03-索引.png"), optimize=True)


# ---------------- 04 卷外 ----------------
def p04():
    im = canvas().convert("RGBA")
    d = ImageDraw.Draw(im)
    header(d, 4)

    v_text(d, (M, 232), "太史公的一生", F_TC_B(54), TX, sp=8)
    sp_text(d, (M, 668), "卷一 · 十四幕", F_SC_L(22), JIN, sp=5)
    sp_text(d, (M, 712), "报任安书", F_SC_L(22), TX2, sp=5)
    sp_text(d, (M, 782), "一个被夺走尊严的人，", F_SC_L(18), TX3, sp=2)
    sp_text(d, (M, 810), "和他留下的那部书。", F_SC_L(18), TX3, sp=2)

    s = shot(os.path.join(ROOT, "截图/卷外-无标题直接序幕-v62.png"), 520,
             crop=(0, 0, 1080, 1900), radius=24)
    paste_shot(im, s, (W - 84 - 520 - 54, 232))

    footer(d, "卷外　│　序 幕：一部没有署名的书")
    im.convert("RGB").save(os.path.join(OUT, "04-卷外.png"), optimize=True)


# ---------------- 05 离线 ----------------
def p05():
    im = canvas(PAPER, grain=1.2).convert("RGBA")
    d = ImageDraw.Draw(im)
    header(d, 5, dark=True)

    sp_text(d, (W / 2, 268), "离线", F_SC_K(246), DARKTX, sp=34, anchor="ma")
    line_h(d, 610, x0=W / 2 - 120, x1=W / 2 + 120, color=(138, 108, 52), w=2)
    sp_text(d, (W / 2, 654), "8.8 MB 单文件　·　飞行模式照读", F_SC_L(26), DARKTX2,
            sp=3, anchor="ma")
    sp_text(d, (W / 2, 708), "没有接口，没有缓存，没有首屏白屏", F_SC_L(21), (118, 105, 88),
            sp=3, anchor="ma")

    s = shot("/tmp/n1.png", 380, crop=(0, 0, 1080, 1400), radius=22)
    paste_shot(im, s, (W - 84 - 380 - 40, 800))

    seal(d, (M, 900), 84, "史", fs=42)
    sp_text(d, (M, 1030), "ANDROID", F_SC_L(19), DARKTX2, sp=8)
    sp_text(d, (M, 1074), "一百三十篇　·　七百七十五则典故", F_SC_L(19), DARKTX2, sp=2)

    line_h(d, H - 116, color=(204, 194, 176))
    sp_text(d, (M, H - 96), "《史記》白话读本　│　v1.0", F_SC_L(20), DARKTX2, sp=2)
    im.convert("RGB").save(os.path.join(OUT, "05-离线.png"), optimize=True)




# ---------------- 06 题词 ----------------
def p06():
    im = canvas(PAPER, grain=1.2).convert("RGBA")
    d = ImageDraw.Draw(im)
    header(d, 6, dark=True)

    f = F_TC_B(62)
    v_text(d, (W - M - 62, 276), "史家之绝唱", f, DARKTX, sp=14)
    v_text(d, (W - M - 62 - 108, 276), "无韵之离骚", f, DARKTX, sp=14)

    line_h(d, 742, x0=M, x1=W - M, color=(204, 194, 176))
    sp_text(d, (W - M, 774), "—— 鲁迅《汉文学史纲要》", F_SC_L(21), DARKTX2, sp=2, anchor="ra")

    sp_text(d, (M, 774), "两千年前的一部书，", F_SC_L(19), (128, 114, 96), sp=2)
    sp_text(d, (M, 807), "现在可以逐段读懂了。", F_SC_L(19), (128, 114, 96), sp=2)

    seal(d, (M, 860), 88, "史", fs=44)
    sp_text(d, (M, 986), "《史記》白话读本", F_SC_L(19), DARKTX2, sp=3)
    sp_text(d, (M, 1022), "一百三十篇　·　全离线", F_SC_L(19), DARKTX2, sp=2)

    line_h(d, H - 116, color=(204, 194, 176))
    sp_text(d, (M, H - 96), "《史記》白话读本　│　ANDROID　│　v1.0", F_SC_L(20), DARKTX2, sp=2)
    im.convert("RGB").save(os.path.join(OUT, "06-题词.png"), optimize=True)

for i, fn in enumerate([p01, p02, p03, p04, p05, p06], 1):
    fn()
print("done")
