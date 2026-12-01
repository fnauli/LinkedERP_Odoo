"""Reel 7 credit patch: the voice is the owner, Gunardi Minah (approved). The raw clips are no longer available,
so the finished video is patched: an opaque title card over the hook text (0-2.95 s) and an opaque credit pill
exactly over the old "Suara asli tim lapangan kami" pill, both on the original timing. Audio is copied as is.
  python3 patch_r7.py IN.mp4 OUT.mp4"""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from gfx import font, paste_layer, draw_text, text_size, pop
from common import lin, ease_io, ease_out

W, H, FPS = 1080, 1920, 24
GOLD, INK, WHITE = (255, 200, 50), (12, 16, 28), (255, 255, 255)
T_END = 21.9


def pill(txt, f, bg, fg=WHITE, padx=40, h=None, icon=None):
    tw, th, b = text_size(txt, f)
    h = h or int(f.size * 2.1)
    iw = icon.width + 14 if icon is not None else 0
    w = int(tw + 2 * padx + iw)
    L = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("L", L.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + w, 26 + h), h // 2, fill=160)
    L.putalpha(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), h // 2, fill=bg)
    x = 20 + padx
    if icon is not None:
        L.alpha_composite(icon, (x, 20 + (h - icon.height) // 2))
        x += iw
    d.text((x - b[0], 20 + (h - th) // 2 - b[1]), txt, font=f, fill=fg)
    return L


def mic_icon(size):
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((S * 0.36, S * 0.06, S * 0.64, S * 0.6), S * 0.14, fill=(255, 80, 80))
    d.arc((S * 0.24, S * 0.3, S * 0.76, S * 0.74), 0, 180, fill=WHITE, width=int(S * 0.06))
    d.line([(S * 0.5, S * 0.74), (S * 0.5, S * 0.9)], fill=WHITE, width=int(S * 0.06))
    d.line([(S * 0.36, S * 0.92), (S * 0.64, S * 0.92)], fill=WHITE, width=int(S * 0.06))
    return im.resize((size, size), Image.LANCZOS)


CREDIT = pill("Suara asli Gunardi Minah, Owner HLL", font("b", 36), INK + (255,), icon=mic_icon(46), padx=34, h=92)


def card():
    L = Image.new("RGBA", (1040, 300), (0, 0, 0, 0))
    sh = Image.new("L", L.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((20, 28, 1020, 288), 40, fill=150)
    L.putalpha(sh.filter(ImageFilter.GaussianBlur(12)))
    ImageDraw.Draw(L).rounded_rectangle((20, 20, 1020, 280), 40, fill=INK + (255,))
    return L


CARD = card()


def patch(img, t):
    if t < 3.04:                                   # hook title card: solid until the old text has gone (2.95 s)
        a = 1 - ease_io(lin(t, 2.95, 3.04))
        paste_layer(img, CARD, W / 2, 380, a)
        a1, s1, d1 = pop(t, -0.3, 0.5, None, rise=20)
        draw_text(img, "Malam itu, saat truk dimuat,", font("sb", 52), W / 2, 330 + d1, WHITE, a1 * a, s1, shadow=0.6, blur=10)
        a2, s2, d2 = pop(t, 0.7, 0.55, None, rise=20)
        draw_text(img, "Owner kami bilang satu hal:", font("xb", 66), W / 2, 428 + d2, GOLD, a2 * a, s2, shadow=0.6, blur=10)
    if t >= T_END + 1.25:                          # end card: replace the brand line (HLL, no Lion Parcel)
        arr = np.asarray(img).astype(np.float32)
        y0, y1, x0, x1 = 1125, 1245, 60, 1020
        top, bot = arr[y0 - 1, x0:x1], arr[y1, x0:x1]
        w = np.linspace(0, 1, y1 - y0)[:, None, None]
        arr[y0:y1, x0:x1] = top[None] * (1 - w) + bot[None] * w
        img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
        a3, s3, d3 = pop(t, T_END + 1.3, 0.5)
        draw_text(img, "HLL  ·  H8KI Logistik Lionindo  ·  Tangerang", font("m", 32), W / 2, 1170 + d3,
                  (220, 225, 235), a3, s3, shadow=0.9, blur=10)
    a = ease_out(lin(t, 2.9, 3.3)) * (1 - ease_io(lin(t, T_END - 0.3, T_END)))
    if a > 0:
        paste_layer(img, CREDIT, W / 2, 260, a)


def main(src, out):
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "12",
                            "-pix_fmt", "yuv420p", "-c:a", "copy", out + ".master.mp4"], stdin=subprocess.PIPE)
    k = 0
    n = W * H * 3
    while True:
        buf = dec.stdout.read(n)
        if len(buf) < n:
            break
        img = Image.frombytes("RGB", (W, H), buf).convert("RGBA")
        patch(img, k / FPS)
        enc.stdin.write(img.convert("RGB").tobytes())
        k += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    for ps in (1, 2):                              # upload encode, same settings as the other Reels (< 30 MB)
        c = ["ffmpeg", "-v", "error", "-y", "-i", out + ".master.mp4", "-c:v", "libx264", "-preset", "veryslow",
             "-b:v", "7500k", "-maxrate", "9500k", "-bufsize", "15000k", "-pix_fmt", "yuv420p", "-pass", str(ps),
             "-passlogfile", out + ".p2"]
        c += (["-an", "-f", "mp4", "/dev/null"] if ps == 1 else ["-c:a", "copy", "-movflags", "+faststart", out])
        subprocess.run(c, check=True)
    print("frames", k)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
