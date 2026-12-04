"""Reel #8 "BEDA BARANG, BEDA CARA PACKING" - one night walk through the outlet, turned into four packing methods
and why each is used (shipping-label cards), cut on the beat of "Life of Riley" (Kevin MacLeod, CC BY 4.0),
ending on the night stacks and a WhatsApp end card.  python3 render_r8.py OUT.mp4 [preview t ...]"""
import sys, os, math, subprocess
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from gfx import font, paste_layer, draw_text, text_size, check_icon, pop
from common import clamp, lin, ease_io, ease_out, ease_in

W, H, FPS = 1080, 1920, 24
P = 0.58824
B = lambda n: n * P
OFF = 0.0235 + 48 * 4 * P            # track time of video 0: bar 48 of "Life of Riley" (new phrase)
DUR = B(44)
GOLD, RED, GREEN, INK, WHITE = (255, 200, 50), (228, 30, 42), (37, 211, 102), (12, 16, 28), (255, 255, 255)
PRE = "../pre/"
NFR = {k: len(os.listdir(PRE + k)) for k in os.listdir(PRE)}
# (t0, t1, seg, src0, src1, zoom anchor y or None)
SHOTS = [
    (B(0), B(6), "H", 0.8, 4.4, None),
    (B(6), B(12), "W1", 0.8, 4.4, None),
    (B(12), B(18), "W2", 0.0, 2.4, None),
    (B(18), B(24), "W3", 0.0, 2.6, 1920),      # crop the top (sign corner)
    (B(24), B(30), "W4", 1.0, 4.6, None),
    (B(30), B(36), "N", 1.2, 4.6, None),
    (B(36), DUR + 0.01, "E", 0.2, 2.6, None),
]
METHODS = [  # number, title, reason, t0
    (1, "Wrap hitam + lakban FRAGILE", "Barang besar: tahan debu & air, isi tidak terlihat", B(6)),
    (2, "Peti kayu", "Elektronik: kayu menahan benturan di perjalanan", B(12)),
    (3, "Tabung karton", "Barang panjang: tidak bengkok, ujung tertutup rapat", B(18)),
    (4, "Kardus + bubble wrap", "Barang kecil: kardus pas + pengisi, tidak bergoyang", B(24)),
]
T_PAY, T_END = B(30), B(36)
CUTS = [s[0] for s in SHOTS[1:]]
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


def zoom_blur(img, z, amt, cy=H / 2):
    acc = zoom(img, z, cy=cy)
    for k in range(1, 4):
        acc = acc + zoom(img, z * (1 + amt * k / 3), cy=cy)
    return acc / 4


yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
SCRIM_TOP = (np.clip((860 - yy) / 860, 0, 1) ** 1.5)[..., None]
SCRIM_BOT = (np.clip((yy - 950) / 970, 0, 1) ** 1.4)[..., None]
y_, x_ = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.28 * np.clip(np.sqrt(((x_ - W / 2) / (W * 0.62)) ** 2 + ((y_ - H / 2) / (H * 0.62)) ** 2), 0, 1.4) ** 2.2)[..., None]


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
    return min(1, (t - t0) / 0.08 + (1 if t0 < 0 else 0)), s


_tags = {}


def label_tag(n, title, reason):
    """A shipping-label card: red header band with 'CARA n/4', big title, reason line, barcode stripes."""
    key = n
    if key in _tags:
        return _tags[key]
    w, h = 920, 330
    L = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    sh = Image.new("L", L.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((30, 40, 30 + w, 40 + h), 26, fill=170)
    L.putalpha(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((30, 30, 30 + w, 30 + h), 26, fill=(250, 250, 247, 255))
    d.rounded_rectangle((30, 30, 30 + w, 30 + 78), 26, fill=RED + (255,))
    d.rectangle((30, 30 + 50, 30 + w, 30 + 78), fill=RED + (255,))
    d.text((64, 44), f"CARA {n}/4", font=font("xb", 38), fill=WHITE)
    d.text((64 + 300, 50), "H8KI LOGISTIK LIONINDO", font=font("b", 28), fill=(255, 225, 225))
    ft = font("xb", 58)
    while ft.getlength(title) > w - 80 and ft.size > 40:
        ft = font("xb", ft.size - 2)
    d.text((64, 130), title, font=ft, fill=INK)
    fr = font("sb", 34)
    while fr.getlength(reason) > w - 80 and fr.size > 24:
        fr = font("sb", fr.size - 1)
    d.text((64, 222), reason, font=fr, fill=(70, 76, 90))
    for k in range(34):                                    # little barcode
        bw = 3 if k % 3 else 6
        d.rectangle((64 + k * 9, 295, 64 + k * 9 + bw, 330), fill=(40, 40, 46, 255))
    _tags[key] = L
    return L


def hook(img, t):
    a, s = stamp(t, -1)
    draw_text(img, "Kenapa paket di sini", font("xb", 76), W / 2, 390, WHITE, a, s * (1 + 0.01 * t), shadow=0.9, blur=18)
    a, s = stamp(t, 0.5)
    if a > 0:
        draw_text(img, "dibungkus beda-beda?", font("xb", 78), W / 2, 505, GOLD, a, s, shadow=0.9, blur=18)
    a, s = stamp(t, 1.25)
    if a > 0:
        L = pill("4 cara, 4 alasan", font("xb", 52), RED + (255,), padx=40, h=104).rotate(-3, resample=Image.BICUBIC, expand=True)
        paste_layer(img, L, W / 2, 660, a, s)


def methods(img, t):
    for n, title, reason, t0 in METHODS:
        t1 = t0 + 6 * P
        if not (t0 <= t < t1):
            continue
        a, s, dy = pop(t, t0 + 0.05, 0.5, t1, 0.18, rise=40)
        rot = -2.0 * (1 - ease_out(lin(t, t0, t0 + 0.4)))
        L = label_tag(n, title, reason)
        if abs(rot) > 0.05:
            L = L.rotate(rot, resample=Image.BICUBIC, expand=True)
        paste_layer(img, L, W / 2, 470 + dy, a, s)
    if B(6) <= t < T_PAY:                                  # progress dots
        cur = [n for n, _, _, t0 in METHODS if t >= t0][-1]
        a = ease_out(lin(t, B(6), B(6) + 0.3)) * (1 - ease_io(lin(t, T_PAY - 0.2, T_PAY)))
        D = Image.new("RGBA", (4 * 56, 40), (0, 0, 0, 0)); dd = ImageDraw.Draw(D)
        for k in range(4):
            r = 13 if k + 1 == cur else 9
            dd.ellipse((28 + k * 56 - r, 20 - r, 28 + k * 56 + r, 20 + r), fill=(GOLD + (255,)) if k + 1 <= cur else (255, 255, 255, 90))
        paste_layer(img, D, W / 2, 1560, a)


def caption(img, t, l1, l2, t1, t2, t_out, y=360, s1=62, s2=82, col2=GOLD):
    a, sc, dy = pop(t, t1, 0.55, t_out, 0.3, rise=30)
    draw_text(img, l1, font("sb", s1), W / 2, y + dy, WHITE, a, sc, shadow=0.9, blur=14)
    a, sc, dy = pop(t, t2, 0.55, t_out, 0.3, rise=30)
    draw_text(img, l2, font("xb", s2), W / 2, y + 105 + dy, col2, a, sc, shadow=0.9, blur=14)


def wa_icon(size):
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((S * 0.1, S * 0.08, S * 0.92, S * 0.9), outline=WHITE, width=int(S * 0.09))
    d.polygon([(S * 0.12, S * 0.95), (S * 0.2, S * 0.66), (S * 0.36, S * 0.82)], fill=WHITE)
    return im.resize((size, size), Image.LANCZOS)


def closing(img, t):
    a, s, dy = pop(t, T_END + 0.1, 0.55)
    draw_text(img, "Bingung packing barangmu?", font("sb", 62), W / 2, 760 + dy, WHITE, a, s, shadow=0.9, blur=14)
    a, s, dy = pop(t, T_END + 0.4, 0.55)
    draw_text(img, "Tanya dulu di WhatsApp", font("xb", 80), W / 2, 870 + dy, GOLD, a, s, shadow=0.9, blur=14)
    a, s = stamp(t, T_END + 0.85)
    if a > 0:
        paste_layer(img, pill("Chat WhatsApp  ·  link di bio", font("xb", 46), GREEN + (255,), icon=wa_icon(56), padx=40, h=110), W / 2, 1030, a, s)
    a, s, dy = pop(t, T_END + 1.3, 0.5)
    if a > 0:
        paste_layer(img, pill("Follow untuk tips kirim lainnya", font("b", 36), INK + (225,), padx=34, h=84), W / 2, 1160 + dy, a, s)
    a, s, dy = pop(t, T_END + 1.5, 0.5)
    draw_text(img, "H8KI Logistik Lionindo", font("sb", 36), W / 2, 1270 + dy, (225, 228, 235), a, s, shadow=0.9, blur=10)


def flash(t, t0, d=0.08):
    return max(0.0, 1 - abs(t - t0) / d)


def frame(k):
    t = k / FPS
    sh = next((x for x in SHOTS if x[0] <= t < x[1]), SHOTS[-1])
    t0, t1, seg, s0, s1, anchor = sh
    f = src_at(seg, s0 + (s1 - s0) * clamp((t - t0) / (t1 - t0)))
    cy = anchor if anchor else H / 2
    zbase = 1.25 if anchor else 1.0
    z = zbase * (1 + 0.04 * (1 - ease_out(lin(t, t0, t0 + 0.3))))
    if t0 == 0:
        z = 1.0 + 0.10 * ease_io(lin(t, 0, B(6)))
    if t0 == T_END:
        z = 1.0 + 0.05 * ease_io(lin(t, T_END, DUR))
    near = min(CUTS, key=lambda c: abs(c - t))
    q = 1 - abs(t - near) / 0.12
    if q > 0 and near != T_END:
        f = zoom_blur(f, z * (1 + 0.16 * q * q), 0.09 * q, cy=cy)
    else:
        f = zoom(f, z, cy=cy)
    if t >= T_END:                                          # closing: soften and dim
        p = ease_io(lin(t, T_END, T_END + 0.7))
        small = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        bl = cv2.resize(cv2.GaussianBlur(small, (0, 0), 1 + 5 * p), (W, H), interpolation=cv2.INTER_LINEAR)
        f = (f * (1 - p) + bl * p) * (1 - 0.5 * p)
    f = 255 * (1 - (1 - np.clip(f / 255, 0, 1)) ** 1.2)    # lift the night footage
    f = f * (1 - 0.6 * SCRIM_TOP) * (1 - 0.55 * SCRIM_BOT) * VIG
    fl = flash(t, T_PAY, 0.08) * 0.25 + flash(t, B(6), 0.06) * 0.15
    if fl > 0:
        f = f + (255 - f) * fl
    img = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert("RGBA")
    if t < B(6):
        hook(img, t)
    methods(img, t)
    if T_PAY <= t < T_END:
        caption(img, t, "Beda barang, beda cara.", "Semua siap berangkat malam ini.", T_PAY + 0.1, T_PAY + 0.5, T_END - 0.05, s2=58)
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
           "-i", "-", "-i", "audio_r8.wav", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "film",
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
