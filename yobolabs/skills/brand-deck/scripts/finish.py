"""Finish generated assets so they are ready for the deck. No generation here, only local edits.

    python finish.py image  <in.png|jpg> <out.jpg> [--logo logo.png] [--pos br|bl|tr|tl|bc] [--logo-w 0.16]
        -> 1080x1350 (4:5) JPEG, or 1080x1920 when the source is a 9:16 still; real logo pasted in the corner the prompt left empty
    python finish.py video  <in.mp4> <out.mp4> [--logo logo.png] [--pos tl] [--end "Order at brand.com"]
        -> 1080x1920, H.264, no audio, web-ready; real logo on top; optional 1.5 s end card with one line of text
    python finish.py poster <in.mp4> <out.jpg>
        -> still frame at 0.5 s, used as the video thumbnail in the deck
"""
import argparse, pathlib, subprocess, sys

from PIL import Image


def ff(args):
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + args, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg failed: " + r.stderr[-600:])


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def place(W, H, lw, lh, pos, m):
    x = {"l": m, "r": W - lw - m, "c": (W - lw) // 2}[pos[1]]
    y = {"t": m, "b": H - lh - m}[pos[0]]
    return x, y


def image(a):
    src = Image.open(a.src).convert("RGB")
    H = 1920 if src.width / src.height < 0.6 else 1350   # a Reel start still keeps its top and bottom
    im = cover(src, 1080, H)
    if a.logo:
        lg = Image.open(a.logo).convert("RGBA")
        lw = round(1080 * a.logo_w)
        lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
        im.paste(lg, place(1080, H, lg.width, lg.height, a.pos, 48), lg)
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    im.save(a.out, "JPEG", quality=90, optimize=True)
    print("wrote", a.out, im.size)


def video(a):
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30"
    ins, fc = ["-i", a.src], f"[0:v]{vf}[v0]"
    last = "v0"
    if a.logo:
        lw = round(1080 * a.logo_w)
        x, y = {"tl": ("56", "72"), "tr": (f"W-w-56", "72"), "bl": ("56", "H-h-72"), "br": ("W-w-56", "H-h-72"), "bc": ("(W-w)/2", "H-h-72")}[a.pos]
        ins += ["-i", a.logo]
        fc += f";[1:v]scale={lw}:-1[lg];[v0][lg]overlay={x}:{y}[v1]"
        last = "v1"
    main = out.with_suffix(".main.mp4") if a.end else out
    ff(ins + ["-filter_complex", fc, "-map", f"[{last}]", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(main)])
    if a.end:
        card = out.with_suffix(".card.png")
        bg = Image.new("RGB", (1080, 1920), a.end_bg)
        from PIL import ImageDraw, ImageFont
        d = ImageDraw.Draw(bg)
        try:
            font = ImageFont.truetype(a.font or "arialbd.ttf", 64)
        except OSError:
            font = ImageFont.load_default()
        words, lines, cur = a.end.split(), [], ""
        for w in words:
            if d.textlength((cur + " " + w).strip(), font=font) > 900:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        y = 1040
        for ln in lines:
            d.text(((1080 - d.textlength(ln, font=font)) / 2, y), ln, font=font, fill=a.end_ink); y += 84
        if a.logo:
            lg = Image.open(a.logo).convert("RGBA")
            lg = lg.resize((360, round(lg.height * 360 / lg.width)), Image.LANCZOS)
            bg.paste(lg, ((1080 - 360) // 2, 960 - lg.height - 60), lg)
        bg.save(card)
        ff(["-i", str(main), "-loop", "1", "-t", "1.5", "-r", "30", "-i", str(card), "-filter_complex",
            "[1:v]format=yuv420p,setsar=1[c];[0:v][c]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)])
        main.unlink(); card.unlink()
    print("wrote", out, f"{out.stat().st_size / 1e6:.1f} MB")


def poster(a):
    ff(["-ss", "0.5", "-i", a.src, "-frames:v", "1", "-q:v", "3", a.out])
    print("wrote", a.out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["image", "video", "poster"])
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--logo"); ap.add_argument("--pos", default=None, choices=["br", "bl", "tr", "tl", "bc"])
    ap.add_argument("--logo-w", type=float, default=0.16)
    ap.add_argument("--end"); ap.add_argument("--end-bg", default="#121110"); ap.add_argument("--end-ink", default="#f6eddc"); ap.add_argument("--font")
    a = ap.parse_args()
    a.pos = a.pos or ("br" if a.cmd == "image" else "tl")
    {"image": image, "video": video, "poster": poster}[a.cmd](a)


if __name__ == "__main__":
    main()
