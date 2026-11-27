"""Reel #6 "5 KIRIMAN PALING RIBET" - a countdown of the hardest items the Hoki outlet shipped, from the team's
own phone clips (stabilised, upscaled, graded by prep.py). The hook teases #1, every item lands on the beat of
"Funkorama" (Kevin MacLeod, CC BY 4.0, 101 bpm), the night loading pays it off and the end asks a question.
  python3 render_r6.py OUT.mp4 [preview t ...]"""
import sys, os, math, subprocess
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from gfx import font, paste_layer, draw_text, text_size, check_icon, pop
from common import clamp, lin, ease_io, ease_out, ease_in

W, H, FPS = 1080, 1920, 24
P = 0.59406                                  # one beat
OFF = 0.01584 + 3 * 4 * P                    # track time of video 0 = bar 3, where the groove starts
DUR = 46 * P                                 # 27.3 s
GOLD, RED, GREEN, INK, WHITE = (255, 200, 50), (228, 30, 42), (37, 211, 102), (12, 16, 28), (255, 255, 255)
PRE = "../pre2/"
NFR = {k: len(os.listdir(PRE + k)) for k in os.listdir(PRE)}

B = lambda n: n * P
# (t0, t1, seg, src0, src1)
SHOTS = [
    (B(0), B(6), "K", 2.6, 5.2),        # hook: the team heaves a tall boxed dispenser
    (B(6), B(10), "C", 0.8, 3.2),       # #5 spare parts
    (B(10), B(14), "B", 0.2, 2.6),      # #4 road bike
    (B(14), B(18), "D", 0.5, 2.9),      # #3 fragile
    (B(18), B(22), "A", 0.3, 2.7),      # #2 dispenser in a wooden crate
    (B(22), B(28), "E2b", 0.6, 5.0),     # #1 the giant crates (a man beside them for scale)
    (B(28), B(32), "G", 0.3, 2.7),      # weighed and checked
    (B(32), B(40), "H", 6.0, 12.6),     # night: the truck is loaded
    (B(40), DUR + 0.01, "I", 0.0, 4.6), # the full truck, the question
]
ITEMS = [  # number, name, tag, t0
    (5, "Spare part motor", "Dikemas rapi", B(6)),
    (4, "Sepeda balap", "Aman dalam dus", B(10)),
    (3, "Barang pecah belah", "Wrap + stiker FRAGILE", B(14)),
    (2, "Dispenser", "Packing kayu", B(18)),
    (1, "Peti kayu RAKSASA", "Diangkut truk", B(22)),
]
T_NIGHT, T_END = B(32), B(40)

_cache = {}


def src_frame(seg, i):
    i = int(clamp(i, 0, NFR[seg] - 1))
    key = (seg, i)
    if key not in _cache:
        if len(_cache) > 40:
            _cache.clear()
        _cache[key] = cv2.cvtColor(cv2.imread(f"{PRE}{seg}/f{i + 1:04d}.jpg"), cv2.COLOR_BGR2RGB).astype(np.float32)
    return _cache[key]


def src_at(seg, s):
    f = s * 30
    i0 = int(math.floor(f)); a = f - i0
    return src_frame(seg, i0) * (1 - a) + src_frame(seg, i0 + 1) * a


def zoom(img, z, cx=W / 2, cy=H / 2):
    if abs(z - 1) < 1e-3:
        return img
    M = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def zoom_blur(img, z, amt):
    acc = zoom(img, z)
    for k in range(1, 4):
        acc = acc + zoom(img, z * (1 + amt * k / 3))
    return acc / 4


def footage(t):
    for t0, t1, c, s0, s1 in SHOTS:
        if t0 <= t < t1:
            return src_at(c, s0 + (s1 - s0) * (t - t0) / (t1 - t0)), t0, t1
    t0, t1, c, s0, s1 = SHOTS[-1]
    return src_at(c, s1), t0, t1


yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
SCRIM_TOP = (np.clip((820 - yy) / 820, 0, 1) ** 1.5)[..., None]
SCRIM_BOT = (np.clip((yy - 950) / 970, 0, 1) ** 1.4)[..., None]
_vig = None


def vignette():
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
        _vig = (1 - 0.32 * np.clip(r, 0, 1.4) ** 2.2)[..., None]
    return _vig


def pill(txt, f, bg, fg=WHITE, padx=40, h=None, icon=None, outline=None):
    tw, th, b = text_size(txt, f)
    h = h or int(f.size * 2.1)
    iw = icon.width + 16 if icon is not None else 0
    w = int(tw + 2 * padx + iw)
    L = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("L", L.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + w, 26 + h), h // 2, fill=140)
    L.putalpha(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), h // 2, fill=bg, outline=outline, width=3 if outline else 0)
    x = 20 + padx
    if icon is not None:
        L.alpha_composite(icon, (x, 20 + (h - icon.height) // 2))
        x += iw
    d.text((x - b[0], 20 + (h - th) // 2 - b[1]), txt, font=f, fill=fg)
    return L


def stamp(t, t0, big=0.45):
    if t < t0:
        return 0, 1
    x = lin(t, t0, t0 + 0.28)
    s = 1.0 + big * (1 - ease_out(x)) - 0.06 * math.sin(math.pi * x) * (x < 1)
    return min(1, (t - t0) / 0.08 + (1 if t0 < 0 else 0)), s


def badge(n, size=190):
    S = size * 2
    L = Image.new("RGBA", (S + 60, S + 60), (0, 0, 0, 0))
    sh = Image.new("L", L.size, 0)
    ImageDraw.Draw(sh).ellipse((30, 40, 30 + S, 40 + S), fill=170)
    L.putalpha(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(L)
    d.ellipse((30, 30, 30 + S, 30 + S), fill=GOLD if n > 1 else RED, outline=WHITE, width=10)
    f = font("xb", int(S * 0.5))
    txt = f"#{n}"
    tw, th, b = text_size(txt, f)
    d.text((30 + S / 2 - tw / 2 - b[0], 30 + S / 2 - th / 2 - b[1] - S * 0.02), txt, font=f, fill=INK if n > 1 else WHITE)
    return L.resize((L.width // 2, L.height // 2), Image.LANCZOS)


def item_overlay(img, t):
    for n, name, tag, t0 in ITEMS:
        t1 = t0 + (6 if n == 1 else 4) * P
        if not (t0 <= t < t1):
            continue
        out = lin(t, t1 - 0.18, t1)
        a, s = stamp(t, t0, 0.6 if n == 1 else 0.45)
        if n == 1:                                   # #1: a little shake as it lands
            sh = 14 * math.exp(-(t - t0) * 7) * math.sin((t - t0) * 70)
        else:
            sh = 0
        paste_layer(img, badge(n, 210 if n == 1 else 180), W / 2 + sh, 260, a * (1 - out), s)
        a2, s2, dy = pop(t, t0 + 0.12, 0.5, t1, 0.18, rise=24)
        draw_text(img, name, font("xb", 86 if n == 1 else 78), W / 2, 470 + dy, GOLD if n == 1 else WHITE, a2, s2,
                  shadow=0.9, blur=16)
        a3, s3, dy = pop(t, t0 + 0.42, 0.45, t1, 0.18, rise=18)
        if a3 > 0:
            paste_layer(img, pill(tag, font("b", 40), INK + (225,), icon=check_icon(50), padx=26, h=84,
                                  outline=GREEN + (255,)), W / 2, 590 + dy, a3, s3)
    # countdown dots: which of the five we are on
    if ITEMS[0][3] <= t < B(28):
        cur = [n for n, _, _, t0 in ITEMS if t >= t0][-1]
        a = ease_out(lin(t, B(6), B(6) + 0.3)) * (1 - ease_io(lin(t, B(28) - 0.2, B(28))))
        L = Image.new("RGBA", (5 * 56, 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        for k in range(5):
            n = 5 - k
            on = n >= cur
            r = 13 if n == cur else 9
            cx = 28 + k * 56
            d.ellipse((cx - r, 20 - r, cx + r, 20 + r), fill=(GOLD if n > 1 else RED) + (255,) if on else (255, 255, 255, 90))
        paste_layer(img, L, W / 2, 1560, a)


def hook(img, t):
    a, s = stamp(t, -1)
    draw_text(img, "5 KIRIMAN", font("xb", 120), W / 2, 390, WHITE, a, s * (1 + 0.012 * t), shadow=0.9, blur=18)
    a, s = stamp(t, 0.45)
    if a > 0:
        draw_text(img, "PALING RIBET", font("xb", 128), W / 2, 535, GOLD, a, s, shadow=0.9, blur=18)
    a, s = stamp(t, 1.15)
    if a > 0:
        L = pill("#1 bikin kaget", font("xb", 58), RED + (255,), padx=44, h=112)
        L = L.rotate(-3, resample=Image.BICUBIC, expand=True)
        paste_layer(img, L, W / 2, 705, a, s)
    a, sc, dy = pop(t, 1.9, 0.5, B(6), 0.2, rise=20)
    draw_text(img, "di outlet kami", font("sb", 50), W / 2, 1450 + dy, WHITE, a, sc, shadow=0.9, blur=12)


def caption(img, t, l1, l2, t1, t2, t_out, y=330, s1=60, s2=78, col2=GOLD):
    a, sc, dy = pop(t, t1, 0.55, t_out, 0.3, rise=30)
    draw_text(img, l1, font("sb", s1), W / 2, y + dy, WHITE, a, sc, shadow=0.9, blur=14)
    if l2:
        a, sc, dy = pop(t, t2, 0.55, t_out, 0.3, rise=30)
        draw_text(img, l2, font("xb", s2), W / 2, y + 100 + dy, col2, a, sc, shadow=0.9, blur=14)


def wa_icon(size):
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((S * 0.1, S * 0.08, S * 0.92, S * 0.9), outline=WHITE, width=int(S * 0.09))
    d.polygon([(S * 0.12, S * 0.95), (S * 0.2, S * 0.66), (S * 0.36, S * 0.82)], fill=WHITE)
    return im.resize((size, size), Image.LANCZOS)


def closing(img, t):
    a, s, dy = pop(t, T_END + 0.1, 0.55)
    draw_text(img, "Barang paling ribet", font("sb", 64), W / 2, 330 + dy, WHITE, a, s, shadow=0.9, blur=14)
    a, s, dy = pop(t, T_END + 0.35, 0.55)
    draw_text(img, "yang pernah kamu kirim?", font("xb", 72), W / 2, 430 + dy, GOLD, a, s, shadow=0.9, blur=14)
    a, s = stamp(t, T_END + 0.8)
    if a > 0:
        paste_layer(img, pill("Tulis di komentar", font("xb", 50), RED + (255,), padx=40, h=100), W / 2, 570, a, s)
    a, s, dy = pop(t, T_END + 1.3, 0.5)
    if a > 0:
        paste_layer(img, pill("Kirim barang besar? Chat WA · link di bio", font("b", 36), GREEN + (255,), icon=wa_icon(44),
                              padx=30, h=88), W / 2, 1400 + dy, a, s)
    a, s, dy = pop(t, T_END + 1.55, 0.5)
    if a > 0:
        paste_layer(img, pill("Follow untuk cerita tim kami", font("b", 34), INK + (225,), padx=32, h=80), W / 2, 1515 + dy, a, s)


def flash(t, t0, d=0.08):
    return max(0.0, 1 - abs(t - t0) / d)


CUTS = [s[0] for s in SHOTS[1:]]


def frame(k):
    t = k / FPS
    f, t0, t1 = footage(min(t, DUR - 1e-3))
    z = 1 + 0.045 * (1 - ease_out(lin(t, t0, t0 + 0.3)))           # punch-in on every cut
    if t0 == 0:
        z = 1.0 + 0.10 * ease_io(lin(t, 0, B(6)))
    if t0 == B(22):
        z = 1.0 + 0.12 * ease_io(lin(t, B(22), B(28)))              # slow push on #1
    if t0 == B(40):
        z = 1.0 + 0.06 * ease_io(lin(t, B(40), DUR))
    # whip into each item: zoom blur either side of the cut
    near = min(CUTS, key=lambda c: abs(c - t))
    q = 1 - abs(t - near) / 0.12
    if q > 0 and near != B(40):
        f = zoom_blur(f, z * (1 + 0.18 * q * q), 0.1 * q)
    else:
        f = zoom(f, z)
    night = t >= T_NIGHT
    top = 1.0 if (t < B(28) or t >= T_END) else 0.7
    bot = 0.8 if (t < B(6) or t >= T_END or B(6) <= t < B(28)) else 0.3
    f = f * (1 - 0.6 * top * SCRIM_TOP) * (1 - 0.6 * bot * SCRIM_BOT) * vignette()
    fl = flash(t, B(22), 0.12) * 0.45 + flash(t, B(6), 0.06) * 0.2 + flash(t, T_NIGHT, 0.08) * 0.25
    if fl > 0:
        f = f + (255 - f) * fl
    img = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert("RGBA")
    if t < B(6):
        hook(img, t)
    item_overlay(img, t)
    caption(img, t, "Semua ditimbang,", "dicek & dikemas aman.", B(28) + 0.1, B(28) + 0.4, B(32) - 0.05, s2=72)
    caption(img, t, "Malam ini,", "semuanya berangkat.", T_NIGHT + 0.15, T_NIGHT + 0.5, T_END - 0.05, s2=80)
    if t >= T_END:
        closing(img, t)
    return np.asarray(img.convert("RGB"))


def frame_bytes(k):
    return frame(k).tobytes()


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        for tt in map(float, sys.argv[2:]):
            Image.fromarray(frame(int(round(tt * FPS)))).save(f"{out}_{tt:05.2f}.jpg", quality=90)
        sys.exit()
    n = int(round(DUR * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", "audio_r6.wav", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "film",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-shortest", out + ".master.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(frame_bytes, range(n), chunksize=4):
            p.stdin.write(b)
    p.stdin.close(); p.wait()
    for ps in (1, 2):
        c = ["ffmpeg", "-v", "error", "-y", "-i", out + ".master.mp4", "-c:v", "libx264", "-preset", "veryslow",
             "-b:v", "7500k", "-maxrate", "9500k", "-bufsize", "15000k", "-pix_fmt", "yuv420p", "-pass", str(ps),
             "-passlogfile", out + ".p2"]
        c += (["-an", "-f", "mp4", "/dev/null"] if ps == 1 else ["-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out])
        subprocess.run(c, check=True)
    print("done", out)
