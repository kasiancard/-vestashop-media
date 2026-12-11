#!/usr/bin/env python3
"""Build a silent 25-second VestaShop vertical launch reel from real product photos."""
import json, os, subprocess, textwrap
from pathlib import Path
from io import BytesIO

import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
WORK = ROOT / "build" / "reel"
OUT.mkdir(exist_ok=True)
WORK.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920
BG = "#FFF7FA"
PINK = "#D96F9B"
DARK = "#38333A"
MUTED = "#756C73"
WHITE = "#FFFFFF"
LINE = "#F0DCE5"
SITE = "myvestashop.ir"

FONT_PATH = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"
FONT_BOLD_PATH = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
if not Path(FONT_PATH).exists():
    FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
if not Path(FONT_BOLD_PATH).exists():
    FONT_BOLD_PATH = FONT_PATH

def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD_PATH if bold else FONT_PATH, size)

def fa(s):
    return get_display(arabic_reshaper.reshape(s))

def center_text(draw, y, value, fnt, fill, max_width=940, spacing=12):
    shaped = fa(value)
    box = draw.textbbox((0, 0), shaped, font=fnt)
    draw.text(((W - (box[2] - box[0])) / 2, y), shaped, font=fnt, fill=fill, direction="rtl", language="fa", spacing=spacing)

def rounded(draw, box, radius=30, fill=WHITE, outline=LINE, width=3):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def load_manifest():
    p = ROOT / "manifest.json"
    if not p.exists():
        raise FileNotFoundError("manifest.json not found at repository root")
    data = json.loads(p.read_text(encoding="utf-8"))
    return {int(x["id"]): x for x in data if x.get("id") and x.get("image_url")}

def fetch_image(item, cache):
    key = str(item["id"])
    path = cache / f"{key}.img"
    if path.exists():
        try:
            return Image.open(path).convert("RGB")
        except Exception:
            path.unlink(missing_ok=True)
    url = item.get("image_url")
    if not url:
        return None
    try:
        r = requests.get(url, timeout=25, headers={"User-Agent": "VestaShop-Reel-Builder/1.0"})
        r.raise_for_status()
        im = Image.open(BytesIO(r.content)).convert("RGB")
        im.save(path, format="JPEG", quality=92)
        return im
    except Exception as e:
        print(f"Skipping product {key} ({item.get('name')}): {e}")
        return None

def fit_image(im, size):
    tw, th = size
    im = im.copy()
    im.thumbnail((tw, th), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", size, WHITE)
    canvas.paste(im, ((tw-im.width)//2, (th-im.height)//2))
    return canvas

def base_slide():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.ellipse((-170, -160, 360, 370), fill="#FBE8F0")
    d.ellipse((820, 1510, 1260, 1950), fill="#FBE8F0")
    d.rounded_rectangle((56, 60, W-56, H-60), radius=42, outline=LINE, width=3)
    return im, d

def add_brand_footer(draw):
    center_text(draw, 1770, SITE, font(43, True), PINK)

def render_intro(path):
    im, d = base_slide()
    center_text(d, 450, "وستاشاپ", font(112, True), PINK)
    d.rounded_rectangle((250, 625, 830, 638), radius=7, fill="#E8B4C9")
    center_text(d, 770, "یه تجربه تازه از خرید اقتصادی!", font(58, True), DARK)
    center_text(d, 920, "فروشگاه آنلاین وستاشاپ افتتاح شد", font(42), MUTED)
    center_text(d, 1480, "تنوع • انتخاب • قیمت مناسب", font(39, True), PINK)
    add_brand_footer(d)
    im.save(path, quality=95)

def render_category(path, title, subtitle, items, cache):
    im, d = base_slide()
    center_text(d, 180, title, font(76, True), DARK)
    center_text(d, 295, subtitle, font(39), MUTED)
    usable = []
    for item in items:
        pic = fetch_image(item, cache)
        if pic is not None:
            usable.append((item, pic))
    if not usable:
        center_text(d, 850, "تصاویر این دسته دریافت نشدند", font(42), MUTED)
    else:
        cols = 2 if len(usable) > 1 else 1
        rows = (len(usable) + cols - 1) // cols
        card_w, card_h = (450, 520) if cols == 2 else (780, 760)
        gap_x, gap_y = 32, 34
        total_h = rows * card_h + (rows-1) * gap_y
        start_y = max(440, (H-total_h)//2 - 30)
        start_x = (W - (cols*card_w + (cols-1)*gap_x))//2
        for idx, (item, pic) in enumerate(usable):
            row, col = divmod(idx, cols)
            x = start_x + col*(card_w+gap_x)
            y = start_y + row*(card_h+gap_y)
            rounded(d, (x, y, x+card_w, y+card_h), 30)
            fitted = fit_image(pic, (card_w-34, card_h-115))
            im.paste(fitted, (x+17, y+17))
            label = item.get("name", "")
            if len(label) > 30:
                label = label[:29] + "…"
            shaped = fa(label)
            bb = d.textbbox((0,0), shaped, font=font(28, True))
            d.text((x+(card_w-(bb[2]-bb[0]))/2, y+card_h-82), shaped, font=font(28, True), fill=DARK, direction="rtl", language="fa")
    add_brand_footer(d)
    im.save(path, quality=95)

def render_end(path):
    im, d = base_slide()
    center_text(d, 520, "وستاشاپ", font(112, True), PINK)
    center_text(d, 720, "خرید مقرون‌به‌صرفه و اقتصادی", font(52, True), DARK)
    rounded(d, (130, 980, 950, 1195), 42, WHITE, "#E8B4C9", 5)
    center_text(d, 1030, SITE, font(72, True), PINK)
    center_text(d, 1370, "همین حالا به ما سر بزن", font(48), MUTED)
    center_text(d, 1460, "myvestashop.ir", font(44, True), DARK)
    add_brand_footer(d)
    im.save(path, quality=95)

def make_clip(image_path, seconds, output):
    vf = (
        "zoompan=z='min(zoom+0.00018,1.025)':"
        "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d=1:s={W}x{H}:fps=30,"
        f"fade=t=in:st=0:d=0.22,fade=t=out:st={max(0, seconds-0.28):.2f}:d=0.28,"
        "format=yuv420p"
    )
    cmd = ["ffmpeg","-y","-loop","1","-i",str(image_path),"-t",str(seconds),
           "-vf",vf,"-r","30","-an","-c:v","libx264","-preset","veryfast",
           "-crf","20",str(output)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

def main():
    products = load_manifest()
    cache = WORK / "cache"
    cache.mkdir(exist_ok=True)
    chosen = {
        "socks": [1343, 1337, 1319, 1316],
        "accessories": [1057, 1058, 1054, 1049],
        "beauty": [1078, 1074, 1020, 692],
    }
    def get(ids, category):
        selected = [products[i] for i in ids if i in products]
        if len(selected) < 2:
            selected += [x for x in products.values() if x.get("category") == category and x not in selected][:4-len(selected)]
        return selected[:4]

    slides = [
        ("intro", 3, lambda p: render_intro(p)),
        ("socks", 6, lambda p: render_category(p, "انواع جوراب", "تنوعی برای هر سلیقه", get(chosen["socks"], "جوراب"), cache)),
        ("accessories", 5, lambda p: render_category(p, "اکسسوری‌های جذاب", "جزئیات کوچیک، جذابیت بیشتر", get(chosen["accessories"], "اکسسوری"), cache)),
        ("beauty", 5, lambda p: render_category(p, "آرایشی و بهداشتی", "زیبایی و مراقبت، با انتخاب اقتصادی", get(chosen["beauty"], "لوازم آرایشی و بهداشتی"), cache)),
        ("end", 6, lambda p: render_end(p)),
    ]
    clips = []
    for name, duration, renderer in slides:
        png = WORK / f"{name}.jpg"
        mp4 = WORK / f"{name}.mp4"
        renderer(png)
        make_clip(png, duration, mp4)
        clips.append(mp4)
        print(f"Rendered {name}: {duration}s")

    concat_file = WORK / "concat.txt"
    concat_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8")
    final = OUT / "VestaShop-Opening-Reel-25s.mp4"
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat_file),
                    "-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p",
                    "-r","30","-an","-movflags","+faststart",str(final)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    print(f"Created {final} ({final.stat().st_size} bytes)")
    print("Audio: none (silent cut). Duration target: 25 seconds. Aspect ratio: 9:16.")

if __name__ == "__main__":
    main()
