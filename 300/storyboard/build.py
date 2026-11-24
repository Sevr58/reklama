# Собирает лист раскадровки №25 «Триста дней»: 2 страницы по 6 кадров + PDF.
import sys, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
from frames import F

SB = Path(__file__).parent
SK, OUT = SB / "sketch", SB / "out"; OUT.mkdir(exist_ok=True)
D = "/usr/share/fonts/truetype/dejavu/"
B = lambda s: ImageFont.truetype(D + "DejaVuSans-Bold.ttf", s)
R = lambda s: ImageFont.truetype(D + "DejaVuSans.ttf", s)
I = R  # курсива DejaVuSans-Oblique на сервере нет
BG, INK, GREY, ACC, NIGHT = (247, 244, 238), (30, 32, 36), (105, 110, 118), (176, 112, 40), (24, 34, 52)
FW, FH, M, GAP, CAP = 900, 506, 60, 50, 300
COLS, ROWS = 2, 3
W = M * 2 + FW * COLS + GAP * (COLS - 1)
HEAD = 170

def crop169(p):
    im = Image.open(p).convert("RGB"); w, h = im.size; th = int(w * 9 / 16)
    if th > h: tw = int(h * 16 / 9); x = (w - tw) // 2; im = im.crop((x, 0, x + tw, h))
    else: y = (h - th) // 2; im = im.crop((0, y, w, y + th))
    return im.resize((FW, FH), Image.LANCZOS)

def packshot():
    im = Image.new("RGB", (FW, FH), NIGHT); d = ImageDraw.Draw(im)
    lines = [("«Территория жизни»", R(30)), ("ЖК «ЛУГОМЕТРИЯ»", B(52)), ("", R(20)),
             ("Дом сдан на 300 дней раньше срока", B(32)), ("Квартиры с отделкой, кухней и техникой", R(26)),
             ("", R(20)), ("28-28-03 · территорияжизни.рф", R(28))]
    y = 110
    for t, f in lines:
        d.text((FW // 2, y), t, font=f, fill=(250, 236, 205), anchor="mm"); y += 52
    return im

def wrap(d, xy, text, font, fill, width, lh):
    x, y = xy
    for line in textwrap.wrap(text, width):
        d.text((x, y), line, font=font, fill=fill); y += lh
    return y

def page(frames, num, total):
    H = HEAD + M + ROWS * (FH + CAP) + (ROWS - 1) * 30 + M
    pg = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(pg)
    d.text((M, 50), "ЛУГОМЕТРИЯ — «ТРИСТА ДНЕЙ»", font=B(48), fill=INK)
    d.text((M, 115), "Раскадровка · ТВ 20 с · 16:9 · один счастливый зимний день, который случился на 300 дней раньше",
           font=R(24), fill=GREY)
    d.text((W - M, 60), f"{num}/{total}", font=R(28), fill=GREY, anchor="ra")
    for i, f in enumerate(frames):
        cx = M + (i % COLS) * (FW + GAP); cy = HEAD + M + (i // COLS) * (FH + CAP + 30)
        img = packshot() if f.get("pack") else crop169(SK / f"{f['n']:02d}.png")
        pg.paste(img, (cx, cy)); d.rectangle([cx, cy, cx + FW - 1, cy + FH - 1], outline=(200, 196, 188), width=2)
        y = cy + FH + 16
        d.text((cx, y), f"{f['n']}. {f['name'].upper()}", font=B(28), fill=INK)
        d.text((cx + FW, y + 4), f["t"], font=B(24), fill=ACC, anchor="ra"); y += 44
        y = wrap(d, (cx, y), f["a"], R(21), INK, 70, 28) + 6
        y = wrap(d, (cx, y), f"Камера: {f['c']}   ·   Звук: {f['s']}", R(19), GREY, 78, 26) + 6
        if f["vo"]:
            wrap(d, (cx, y), "Закадр: " + f["vo"], I(21), ACC, 70, 28)
    return pg

def main():
    missing = [f["n"] for f in F if not f.get("pack") and not (SK / f"{f['n']:02d}.png").exists()]
    if missing:
        sys.exit(f"Нет эскизов для кадров: {missing}")
    per = COLS * ROWS; chunks = [F[i:i + per] for i in range(0, len(F), per)]
    pages = [page(c, n + 1, len(chunks)) for n, c in enumerate(chunks)]
    for n, p in enumerate(pages, 1):
        p.save(OUT / f"Триста_дней_раскадровка_{n}.jpg", quality=90)
    pages[0].save(OUT / "Лугометрия_Триста_дней_раскадровка.pdf", save_all=True, append_images=pages[1:], resolution=150)
    print("ok", [p.name for p in OUT.iterdir()])

if __name__ == "__main__":
    main()
