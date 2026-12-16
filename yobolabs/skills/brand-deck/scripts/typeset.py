"""Set a headline in type on a REAL photo. No generation, nothing redrawn.

Use this instead of image generation when the photo shows people (makeup artist, salon, clinic, trainer, any service
where the customer's face or body is the work), or when a generated image came back wrong twice.

    python typeset.py <photo> <out.jpg> --head "Cek tanggalmu" [--sub "dari sekarang"] [--label "NIKAH SETELAH LEBARAN?"]
                      [--handle "@brand"] [--before <photo>] [--before-label BEFORE --after-label AFTER]
                      [--ax 0.5 --ay 0.2] [--font head.ttf] [--font2 sub.ttf] [--tint 18,12,8] [--sub-color 250,226,205]
                      [--logo logo.png]

  -> 1080x1350 (4:5) JPEG. The photo fills the frame (--ax/--ay choose which part is kept: 0 = left/top, 1 = right/bottom),
     the lower part is darkened, then: small spaced label, big headline, second line, handle or logo.
  --before  makes a before / after pair: that photo on the left, <photo> on the right.
  Fonts: pass .ttf files that suit the brand (download from Google Fonts into <run>/fonts/). Without them a system serif is used.
"""
import argparse, pathlib, sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
SYSTEM_FONTS = [r"C:\Windows\Fonts\georgiab.ttf", r"C:\Windows\Fonts\georgia.ttf", "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
                "/System/Library/Fonts/Supplemental/Georgia.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf", r"C:\Windows\Fonts\arialbd.ttf",
                "/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def font_path(p):
    if p:
        if not pathlib.Path(p).exists():
            sys.exit(f"font not found: {p}")
        return p
    for c in SYSTEM_FONTS:
        if pathlib.Path(c).exists():
            return c
    sys.exit("no font found: pass --font <file.ttf>")


def cover(im, w, h, ax=0.5, ay=0.5):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = round((im.width - w) * ax), round((im.height - h) * ay)
    return im.crop((x, y, x + w, y + h))


def darken(im, tint, start=0.46, power=1.25, top=232):
    g = Image.new("L", (1, im.height), 0)
    for y in range(im.height):
        t = max(0, (y / im.height - start) / (1 - start))
        g.putpixel((0, y), int(top * t ** power))
    im.paste(Image.new("RGB", im.size, tint), (0, 0), g.resize(im.size))
    return im


def fit(d, text, path, size, maxw, floor=40):
    while True:
        f = ImageFont.truetype(path, size)
        if d.textlength(text, font=f) <= maxw or size <= floor:
            return f
        size -= 4


def spaced(d, text, y, path, size=27, track=9, fill=(255, 255, 255), rules=True, cx=W / 2):
    f = ImageFont.truetype(path, size)
    w = sum(d.textlength(c, font=f) + track for c in text) - track
    x = x0 = cx - w / 2
    for c in text:
        d.text((x, y), c, font=f, fill=fill)
        x += d.textlength(c, font=f) + track
    if rules:
        ym = y + size * 0.72
        d.line((max(70, x0 - 150), ym, x0 - 26, ym), fill=fill, width=2)
        d.line((x0 + w + 26, ym, min(W - 70, x0 + w + 150), ym), fill=fill, width=2)
    return w


def rgb(s):
    """'R,G,B' or a hex colour ('#e79e42')."""
    s = s.strip()
    if s.startswith("#") and len(s) == 7:
        return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
    return tuple(int(x) for x in s.split(","))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("photo"); ap.add_argument("out")
    ap.add_argument("--head", required=True); ap.add_argument("--sub", default=""); ap.add_argument("--label", default="")
    ap.add_argument("--handle", default=""); ap.add_argument("--logo", default="")
    ap.add_argument("--before", default=""); ap.add_argument("--before-label", default="BEFORE"); ap.add_argument("--after-label", default="AFTER")
    ap.add_argument("--ax", type=float, default=0.5); ap.add_argument("--ay", type=float, default=0.2)
    ap.add_argument("--bx", type=float, default=0.5); ap.add_argument("--by", type=float, default=0.2)
    ap.add_argument("--font", default=""); ap.add_argument("--font2", default="")
    ap.add_argument("--tint", default="18,12,8"); ap.add_argument("--sub-color", default="250,226,205")
    a = ap.parse_args()
    f1 = font_path(a.font); f2 = font_path(a.font2 or a.font)
    tint = rgb(a.tint)

    if a.before:
        im = Image.new("RGB", (W, H))
        im.paste(cover(Image.open(a.before).convert("RGB"), W // 2 - 3, H, a.bx, a.by), (0, 0))
        im.paste(cover(Image.open(a.photo).convert("RGB"), W // 2 - 3, H, a.ax, a.ay), (W // 2 + 3, 0))
        ImageDraw.Draw(im).rectangle((W // 2 - 3, 0, W // 2 + 2, H), fill=(250, 246, 240))
        im = darken(im, tint, 0.56)
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(f1, 24)
        for cx, t in ((W // 4, a.before_label), (3 * W // 4, a.after_label)):
            tw = sum(d.textlength(c, font=f) + 7 for c in t) - 7
            d.rounded_rectangle((cx - tw / 2 - 20, 44, cx + tw / 2 + 20, 96), 26, fill=tint)
            spaced(d, t, 55, f1, 24, 7, rules=False, cx=cx)
    else:
        im = darken(cover(Image.open(a.photo).convert("RGB"), W, H, a.ax, a.ay), tint)
        d = ImageDraw.Draw(im)

    if a.label:
        spaced(d, a.label.upper(), 1012, f1)
    y_head = 1118 if a.sub else 1160
    d.text((W / 2, y_head), a.head, font=fit(d, a.head, f1, 92, 960), fill=(255, 255, 255), anchor="mm")
    if a.sub:
        d.text((W / 2, 1222), a.sub, font=fit(d, a.sub, f2, 84, 940), fill=rgb(a.sub_color), anchor="mm")
    if a.logo:
        lg = Image.open(a.logo).convert("RGBA")
        lw = 150
        lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
        im.paste(lg, (W - lw - 48, 44), lg)
    if a.handle:
        d.text((W / 2, 1306), a.handle, font=ImageFont.truetype(f1, 24), fill=(235, 225, 215), anchor="mm")
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    im.save(a.out, quality=92)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
