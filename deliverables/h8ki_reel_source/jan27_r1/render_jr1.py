"""January 2027 Reel 1 "SATU HARI DI H8KI" - the team's own phone footage from opening to the night truck, a clock
that rolls forward at every cut (09.00 -> 20.30), a day-progress line, cut on the beat of "Funkorama"
(Kevin MacLeod, incompetech.com, CC BY 4.0), WhatsApp end card.  python3 render_jr1.py OUT.mp4 [preview t ...]"""
import sys, os, math, subprocess
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from gfx import font, paste_layer, draw_text, text_size, pop
from common import clamp, lin, ease_io, ease_out, ease_in

W, H, FPS = 1080, 1920, 24
P = 0.59406
B = lambda n: n * P
OFF = 0.025 + 16 * P                  # track time of video 0: the full groove after the intro
DUR = B(52)
GOLD, RED, GREEN, INK, WHITE = (255, 200, 50), (228, 30, 42), (37, 211, 102), (12, 16, 28), (255, 255, 255)
PRE = "../pre2/"
NFR = {k: len(os.listdir(PRE + k)) for k in os.listdir(PRE)}
# (beat0, beat1, seg, src0, src1, clock "HH.MM", caption)
SCENES = [
    (0, 4, "P", 0.3, 2.7, "09.00", None),
    (4, 10, "D", 1.0, 5.6, "09.00", "Outlet buka"),
    (10, 16, "C", 0.4, 4.9, "10.00", "Paket pelanggan diterima"),
    (16, 20, "S", 0.2, 2.25, "11.00", "Ditimbang dengan teliti"),
    (20, 26, "T", 0.4, 4.9, "13.00", "Disusun rapi"),
    (26, 30, "K", 2.0, 5.4, "14.00", "Kurir berangkat jemput paket"),
    (30, 34, "O", 0.0, 2.0, "15.00", "Disortir per tujuan"),
    (34, 38, "M", 0.7, 2.55, "17.00", "Dimuat ke mobil"),
    (38, 44, "N", 5.0, 8.0, "20.30", "Malam: siap berangkat"),
]
SHOTS = [(B(a), B(b), s, s0, s1, clk, cap) for a, b, s, s0, s1, clk, cap in SCENES]
SHOTS.append((B(44), DUR + 0.01, "N", 8.0, 8.0, "20.30", None))
CUTS = [s[0] for s in SHOTS[1:-1]]
T_END = B(44)
NIGHT = {"M": 0.0, "N": 1.0}
_cache = {}


def src_frame(seg, i):
    i = int(clamp(i, 0, NFR[seg] - 1))
    if (seg, i) not in _cache:
        if len(_cache) > 40:
            _cache.clear()
        _cache[(seg, i)] = cv2.cvtColor(cv2.imread(f"{PRE}{seg}/f{i + 1:04d}.jpg"), cv2.COLOR_BGR2RGB).astype(np.float32)
    return _cache[(seg, i)]


def src_at(seg, s):
    f = s * 30; i0 = int(math.floor(f)); a = f - i0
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


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
SCRIM_TOP = (np.clip((760 - yy) / 760, 0, 1) ** 1.5)[..., None]
SCRIM_BOT = (np.clip((yy - 1300) / 620, 0, 1) ** 1.4)[..., None]
VIG = (1 - 0.26 * np.clip(np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2), 0, 1.4) ** 2.2)[..., None]


def pill(txt, f, bg, fg=WHITE, padx=40, h=None, icon=None):
    tw, th, b = text_size(txt, f)
    h = h or int(f.size * 2.1)
    iw = icon.width + 16 if icon is not None else 0
    w = int(tw + 2 * padx + iw)
    L = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("L", L.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + w, 26 + h), h // 2, fill=140)
    L.putalpha(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), h // 2, fill=bg)
    x = 20 + padx
    if icon is not None:
        L.alpha_composite(icon, (x, 20 + (h - icon.height) // 2)); x += iw
    d.text((x - b[0], 20 + (h - th) // 2 - b[1]), txt, font=f, fill=fg)
    return L


def stamp(t, t0, big=0.45):
    if t < t0:
        return 0, 1
    x = lin(t, t0, t0 + 0.28)
    s = 1.0 + big * (1 - ease_out(x)) - 0.06 * math.sin(math.pi * x) * (x < 1)
    return min(1, (t - t0) / 0.08), s


def wa_icon(size):
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((S * 0.1, S * 0.08, S * 0.92, S * 0.9), outline=WHITE, width=int(S * 0.09))
    d.polygon([(S * 0.12, S * 0.95), (S * 0.2, S * 0.66), (S * 0.36, S * 0.82)], fill=WHITE)
    return im.resize((size, size), Image.LANCZOS)


def clock_icon(size, col=INK):
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((S * 0.08, S * 0.08, S * 0.92, S * 0.92), outline=col, width=int(S * 0.1))
    d.line([(S * 0.5, S * 0.5), (S * 0.5, S * 0.24)], fill=col, width=int(S * 0.09))
    d.line([(S * 0.5, S * 0.5), (S * 0.68, S * 0.6)], fill=col, width=int(S * 0.09))
    return im.resize((size, size), Image.LANCZOS)


def mins(c):
    h, m = c.split(".")
    return int(h) * 60 + int(m)


def clock_value(t):
    """Clock minutes at time t: rolls from the previous scene's time to the new one in the 0.45 s after a cut."""
    prev = mins(SHOTS[0][5])
    for t0, t1, s, s0, s1, clk, cap in SHOTS:
        cur = mins(clk)
        if t < t0:
            break
        if t < t0 + 0.45:
            return prev + (cur - prev) * ease_io(lin(t, t0, t0 + 0.45)), True
        prev = cur
    return prev, False


_clock_cache = {}


def clock_chip(m):
    m = int(round(m))
    if m not in _clock_cache:
        txt = f"{m // 60:02d}.{m % 60:02d}"
        _clock_cache[m] = pill(txt, font("xb", 76), GOLD + (255,), fg=INK, padx=38, h=128, icon=clock_icon(64))
    return _clock_cache[m]


def day_bar(img, t):
    """Thin line from 08.00 to 21.00 with a dot at the clock time."""
    m, _ = clock_value(t)
    u = clamp((m - 8 * 60) / (13 * 60))
    a = ease_out(lin(t, B(4), B(4) + 0.4)) * (1 - ease_io(lin(t, T_END - 0.3, T_END)))
    if a <= 0:
        return
    L = Image.new("RGBA", (W, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x0, x1, y = 120, W - 120, 60
    d.line([(x0, y), (x1, y)], fill=(255, 255, 255, 110), width=6)
    xd = x0 + (x1 - x0) * u
    d.line([(x0, y), (xd, y)], fill=GOLD + (255,), width=8)
    d.ellipse((xd - 16, y - 16, xd + 16, y + 16), fill=GOLD + (255,), outline=WHITE + (255,), width=4)
    f = font("sb", 30)
    d.text((x0 - 10, y + 24), "Pagi", font=f, fill=(255, 255, 255, 220))
    tw = f.getlength("Malam")
    d.text((x1 - tw + 10, y + 24), "Malam", font=f, fill=(255, 255, 255, 220))
    paste_layer(img, L, W / 2, 1640, a)


def overlays(img, t):
    if t < B(4):                                                     # hook
        a, s, dy = pop(t, 0.0, 0.5, B(4) - 0.05, 0.25, rise=30)
        draw_text(img, "Satu hari di H8KI", font("xb", 96), W / 2, 1330 + dy, WHITE, a, s, shadow=0.95, blur=16)
        a, s, dy = pop(t, 0.45, 0.5, B(4) - 0.05, 0.25, rise=30)
        draw_text(img, "dari buka sampai paket berangkat", font("sb", 50), W / 2, 1440 + dy, GOLD, a, s, shadow=0.95, blur=14)
    if B(4) <= t < T_END:
        m, rolling = clock_value(t)
        a = ease_out(lin(t, B(4), B(4) + 0.3)) * (1 - ease_io(lin(t, T_END - 0.3, T_END)))
        sc = 1.0 + (0.06 if rolling else 0.0)
        paste_layer(img, clock_chip(m), W / 2, 300, a, sc)
        for t0, t1, seg, s0, s1, clk, cap in SHOTS:
            if cap and t0 <= t < t1:
                a2, s2, dy = pop(t, t0 + 0.2, 0.45, t1 - 0.02, 0.2, rise=24)
                draw_text(img, cap, font("xb", 64 if len(cap) < 22 else 56), W / 2, 445 + dy, WHITE, a2 * a, s2,
                          shadow=0.95, blur=16)
    day_bar(img, t)
    if t >= T_END:                                                   # end card
        a, s, dy = pop(t, T_END + 0.1, 0.55)
        draw_text(img, "Setiap hari, setiap paket,", font("sb", 54), W / 2, 700 + dy, WHITE, a, s, shadow=0.9, blur=14)
        a, s, dy = pop(t, T_END + 0.4, 0.55)
        draw_text(img, "kami jaga sampai berangkat.", font("xb", 60), W / 2, 805 + dy, GOLD, a, s, shadow=0.9, blur=14)
        a, s = stamp(t, T_END + 0.9)
        if a > 0:
            paste_layer(img, pill("0815-3658-7039", font("xb", 64), GREEN + (255,), icon=wa_icon(68),
                                  padx=44, h=132), W / 2, 985, a, s)
        a, s, dy = pop(t, T_END + 1.15, 0.5)
        draw_text(img, "Chat WhatsApp atau klik link di bio", font("sb", 40), W / 2, 1100 + dy, WHITE, a, s, shadow=0.9, blur=12)
        a, s, dy = pop(t, T_END + 1.4, 0.5)
        if a > 0:
            paste_layer(img, pill("Follow untuk cerita tim kami", font("b", 36), INK + (225,), padx=34, h=84), W / 2, 1210 + dy, a, s)
        a, s, dy = pop(t, T_END + 1.6, 0.5)
        draw_text(img, "H8KI Logistik Lionindo", font("sb", 36), W / 2, 1315 + dy, (225, 228, 235), a, s, shadow=0.9, blur=10)


def frame(k):
    t = k / FPS
    sh = next((x for x in SHOTS if x[0] <= t < x[1]), SHOTS[-1])
    t0, t1, seg, s0, s1 = sh[:5]
    f = src_at(seg, s0 + (s1 - s0) * clamp((t - t0) / max(t1 - t0, 1e-3)))
    z = 1.0 + 0.05 * ease_io(lin(t, t0, t1))
    near = min(CUTS, key=lambda c: abs(c - t))
    q = 1 - abs(t - near) / 0.12
    if q > 0:
        f = zoom_blur(f, z * (1 + 0.14 * q * q), 0.08 * q)
    else:
        f = zoom(f, z)
    if seg == "N":                                                   # night footage: lift
        f = 255 * (1 - (1 - np.clip(f / 255, 0, 1)) ** 1.3)
    if t >= T_END:
        p = ease_io(lin(t, T_END, T_END + 0.7))
        small = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        bl = cv2.resize(cv2.GaussianBlur(small, (0, 0), 1 + 5 * p), (W, H), interpolation=cv2.INTER_LINEAR)
        f = (f * (1 - p) + bl * p) * (1 - 0.5 * p)
    f = f * (1 - 0.6 * SCRIM_TOP) * (1 - 0.5 * SCRIM_BOT) * VIG
    img = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert("RGBA")
    overlays(img, t)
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
           "-i", "-", "-i", "audio_jr1.wav", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "film",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-shortest", out + ".master.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(frame_bytes, range(n), chunksize=4):
            p.stdin.write(b)
    p.stdin.close(); p.wait()
    print("master", out)
