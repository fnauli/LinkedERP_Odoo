"""Reel #7 "PESAN DARI LAPANGAN" - a team member's own words, recorded on his phone while the truck was loaded
at night: "Dalam bekerja, perjuangan dan konsistensi itu paling penting..." Real voice (denoised), the footage
filmed at that same moment, word-by-word subtitles, soft piano (Pixabay, already in Hoki's library) swelling on
"salam kompak selalu", and an ask to tag a co-worker.
  python3 render_r7.py OUT.mp4 [preview t ...]"""
import sys, os, math, subprocess
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from gfx import font, paste_layer, draw_text, text_size, pop
from common import clamp, lin, ease_io, ease_out, ease_in

W, H, FPS = 1080, 1920, 24
GOLD, INK, WHITE, GREEN = (255, 200, 50), (12, 16, 28), (255, 255, 255), (37, 211, 102)
PRE = "../pre/"
NFR = {k: len(os.listdir(PRE + k)) for k in os.listdir(PRE)}

# voice pieces: (video start, v3 source start, v3 source end)
VOICE = [(3.0, 15.55, 23.10), (11.5, 54.35, 61.95), (19.4, 63.90, 66.30)]
T_SWELL = 19.4
TRACK_SWELL = 50.74
OFF = TRACK_SWELL - T_SWELL
T_END = 21.9
DUR = 25.5


def v2t(vs):
    """v3 source time -> video time."""
    for t0, s0, s1 in VOICE:
        if s0 - 0.3 <= vs <= s1 + 0.3:
            return t0 + vs - s0
    raise ValueError(vs)


# (t0, t1, seg, src0, src1); R1 starts at v3 12.5, R2 at v3 52.5 -> the picture is the moment of the voice
SHOTS = [
    (0.0, 3.0, "K", 1.5, 4.5),
    (3.0, 11.5, "R1", 3.05, 11.55),
    (11.5, 19.4, "R2", 1.85, 9.75),
    (19.4, T_END, "R2", 11.4, 13.9),
    (T_END, DUR + 0.01, "J", 0.6, 2.4),
]

KEY = {"perjuangan", "konsistensi", "penting.", "mencoba", "kompak"}
# pages of subtitle words: [(word, v3 start)], shown until the next page starts
PAGES = [
    [("Dalam", 15.67), ("bekerja,", 16.15)],
    [("perjuangan", 16.83), ("dan", 18.73), ("konsistensi", 18.97)],
    [("itu", 20.09), ("paling", 20.87), ("penting.", 22.49)],
    [("Gampang", 54.46), ("diucapkan,", 54.96)],
    [("tapi", 55.94), ("kadang", 56.22), ("susah", 58.30), ("dipraktekkan.", 59.22)],
    [("Tapi", 59.90), ("paling", 60.82), ("nggak...", 61.06)],
    [("mencoba", 61.20), ("lah.", 61.52)],
    [("Salam", 64.00), ("sehat", 64.30), ("semua,", 64.46)],
    [("salam", 65.24), ("kompak", 65.50), ("selalu.", 65.80)],
]
PAGE_T = [[(w, v2t(s)) for w, s in p] for p in PAGES]
PAGE_END = []
for k, p in enumerate(PAGE_T):
    nxt = PAGE_T[k + 1][0][1] if k + 1 < len(PAGE_T) else T_END
    last = p[-1][1]
    PAGE_END.append(min(nxt, last + 1.6) if nxt - last > 0.9 else nxt)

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


def footage(t):
    for t0, t1, c, s0, s1 in SHOTS:
        if t0 <= t < t1:
            return src_at(c, s0 + (s1 - s0) * (t - t0) / (t1 - t0)), t0, t1
    t0, t1, c, s0, s1 = SHOTS[-1]
    return src_at(c, s1), t0, t1


yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
SCRIM_TOP = (np.clip((700 - yy) / 700, 0, 1) ** 1.5)[..., None]
SCRIM_BOT = (np.clip((yy - 800) / 1120, 0, 1) ** 1.3)[..., None]
_vig = None


def vignette():
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x - W / 2) / (W * 0.6)) ** 2 + ((y - H / 2) / (H * 0.6)) ** 2)
        _vig = (1 - 0.26 * np.clip(r, 0, 1.4) ** 2)[..., None]
    return _vig


def pill(txt, f, bg, fg=WHITE, padx=40, h=None, icon=None):
    tw, th, b = text_size(txt, f)
    h = h or int(f.size * 2.1)
    iw = icon.width + 14 if icon is not None else 0
    w = int(tw + 2 * padx + iw)
    L = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("L", L.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + w, 26 + h), h // 2, fill=140)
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


def subtitles(img, t):
    for k, p in enumerate(PAGE_T):
        t0, t1 = p[0][1] - 0.08, PAGE_END[k]
        if not (t0 <= t < t1):
            continue
        a_page = ease_out(lin(t, t0, t0 + 0.15)) * (1 - ease_in(lin(t, t1 - 0.12, t1)))
        f = font("xb", 92)
        words = [w for w, _ in p]
        gap = f.getlength(" ")
        widths = [f.getlength(w) for w in words]
        # wrap into lines no wider than 940 px
        lines, cur, cw = [], [], 0
        for w, wd in zip(p, widths):
            if cur and cw + gap + wd > 940:
                lines.append(cur); cur, cw = [], 0
            cur.append((w, wd)); cw += (gap if len(cur) > 1 else 0) + wd
        lines.append(cur)
        y0 = 1230 - (len(lines) - 1) * 60
        for li, line in enumerate(lines):
            tot = sum(wd for _, wd in line) + gap * (len(line) - 1)
            x = W / 2 - tot / 2
            for (w, ts), wd in line:
                said = t >= ts - 0.04
                q = ease_out(lin(t, ts - 0.04, ts + 0.14))
                col = GOLD if w.lower().strip(",.") in {k_.strip(",.") for k_ in KEY} or w in KEY else WHITE
                alpha = a_page * (0.32 + 0.68 * q)
                sc = 1 + 0.12 * (1 - q) * said
                draw_text(img, w, f, x + wd / 2, y0 + li * 120 - 8 * q, col if said else WHITE, alpha, sc,
                          shadow=0.95, blur=16)
                x += wd + gap


def hook(img, t):
    a, s, dy = pop(t, -0.3, 0.5, 2.95, 0.3, rise=26)
    draw_text(img, "Malam itu, sambil loading truk,", font("sb", 54), W / 2, 330 + dy, WHITE, a, s, shadow=0.9, blur=14)
    a, s, dy = pop(t, 0.7, 0.55, 2.95, 0.3, rise=26)
    draw_text(img, "tim kami bilang satu hal:", font("xb", 74), W / 2, 430 + dy, GOLD, a, s, shadow=0.9, blur=14)


def closing(img, t):
    a, s, dy = pop(t, T_END + 0.2, 0.6)
    draw_text(img, "Tag teman kerja", font("sb", 70), W / 2, 760 + dy, WHITE, a, s, shadow=0.9, blur=14)
    a, s, dy = pop(t, T_END + 0.5, 0.6)
    draw_text(img, "yang paling konsisten.", font("xb", 84), W / 2, 870 + dy, GOLD, a, s, shadow=0.9, blur=14)
    a, s, dy = pop(t, T_END + 1.0, 0.5)
    if a > 0:
        paste_layer(img, pill("Follow untuk cerita tim kami", font("b", 40), INK + (225,), padx=36, h=92), W / 2, 1060 + dy, a, s)
    a, s, dy = pop(t, T_END + 1.3, 0.5)
    draw_text(img, "H8KI Logistik Lionindo · Lion Parcel Cabang Airport", font("m", 32), W / 2, 1170 + dy,
              (220, 225, 235), a, s, shadow=0.9, blur=10)


def frame(k):
    t = k / FPS
    f, t0, t1 = footage(min(t, DUR - 1e-3))
    z = 1.0 + 0.06 * ease_io(lin(t, t0, t1))                          # slow push through each shot
    f = zoom(f, z)
    if t >= T_END:                                                     # closing: soften and dim
        p = ease_io(lin(t, T_END, T_END + 0.8))
        small = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        bl = cv2.resize(cv2.GaussianBlur(small, (0, 0), 1 + 5 * p), (W, H), interpolation=cv2.INTER_LINEAR)
        f = (f * (1 - p) + bl * p) * (1 - 0.5 * p)
    # gentle crossfades between shots
    for c in (3.0, 11.5, 19.4):
        q = 1 - abs(t - c) / 0.2
        if q > 0:
            f = f * (1 - 0.35 * q)
    top = 1.0 if t < 3.0 else 0.75
    f = f * (1 - 0.55 * top * SCRIM_TOP) * (1 - 0.5 * SCRIM_BOT) * vignette()
    f = f * np.array([1.03, 1.0, 0.96], np.float32)                   # warm
    f = 255 * (1 - (1 - np.clip(f / 255, 0, 1)) ** 1.25)              # lift the dark night footage
    img = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert("RGBA")
    if t < 3.0:
        hook(img, t)
    a = ease_out(lin(t, 2.9, 3.3)) * (1 - ease_io(lin(t, T_END - 0.3, T_END)))
    if a > 0:
        paste_layer(img, pill("Suara asli tim lapangan kami", font("b", 36), INK + (215,), icon=mic_icon(46), padx=30, h=84),
                    W / 2, 260, a)
    subtitles(img, t)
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
           "-i", "-", "-i", "audio_r7.wav", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "film",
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
