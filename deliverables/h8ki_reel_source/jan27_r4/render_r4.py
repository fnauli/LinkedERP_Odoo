"""January 2027 Reel 4 "TEBAK: BARANG APA YANG PALING SUSAH DI-PACKING?" - two of the packing team answer in their own
voices (spare parts: wooden crate, 30 kg+; computers/laptops: extra bubble wrap), cut-aways to the real packing,
a closing line, waves, WhatsApp end card. No names on screen (labels by years at H8KI). Music: Pixabay piano.
  python3 render_r4.py OUT.mp4 [preview t ...]"""
import sys, subprocess
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image
from gfx import font, paste_layer, draw_text, pop
from common import clamp, lin, ease_io, ease_out, ease_in
from jr1base import (W, H, FPS, GOLD, RED, GREEN, INK, WHITE, src_at, zoom, zoom_blur, pill, stamp, wa_icon,
                     SCRIM_TOP, SCRIM_BOT, VIG)

DUR, T_END = 31.5, 28.0
SHOTS = [(0.0, 3.0, "T4", 0.0, 3.0), (3.0, 7.6, "N2", 0.0, 4.6), (7.6, 11.1, "X", 0.2, 3.0),
         (11.1, 14.5, "S2", 0.0, 3.4), (14.5, 16.45, "P5", 0.3, 2.3), (16.45, 18.3, "S2", 9.28, 11.0),
         (18.3, 19.5, "T4", 3.0, 4.4), (19.5, 20.7, "H6a", 0.3, 2.3), (20.7, 21.8, "H6b", 0.4, 2.2),
         (21.8, 25.3, "C3", 0.1, 3.6), (25.3, 26.6, "W7a", 0.0, 1.3), (26.6, T_END, "W7b", 0.5, 1.9),
         (T_END, DUR + 0.01, "W7b", 1.9, 3.9)]
CUTS = [s[0] for s in SHOTS[1:]]
# voice pieces: (clip, video start, clip start, clip end)
VOICE = [("N2", 3.0, 0.0, 7.95), ("S2", 11.3, 0.0, 5.05), ("S2", 16.45, 9.28, 10.95), ("C3", 21.9, 0.22, 3.55)]
WN = [("Menurut", 0.00), ("aku", 0.84), ("pengiriman", 1.04), ("paling", 1.60), ("sulit", 1.84), ("itu", 2.10),
      ("spare", 2.42), ("part,", 3.22), ("karena", 3.66), ("dia", 3.94), ("harus", 4.16), ("di-packing", 4.54),
      ("kayu,", 5.40), ("apalagi", 5.90), ("kalau", 6.28), ("berat", 6.42), ("itu", 6.72), ("30", 6.80), ("ke", 7.04),
      ("atas.", 7.38)]
WS1 = [("Di sini", 0.00), ("pengiriman", 0.70), ("yang", 1.22), ("paling", 1.36), ("susah", 1.62), ("itu", 2.02),
       ("komputer,", 2.20), ("karena", 2.96), ("dia", 3.22), ("harus", 3.50), ("extra", 3.76), ("bubble", 4.14), ("wrap,", 4.60)]
WS2 = [("biar", 9.30), ("aman", 9.78), ("laptopnya.", 10.30)]
WC = [("Di sini", 2.76), ("kita", 3.10), ("banyak", 3.22), ("pilihan", 3.56), ("layanannya,", 3.94), ("murah", 4.46),
      ("dan", 5.06), ("cepat.", 5.14), ("Terima", 5.52), ("kasih!", 5.74)]
words = ([(w, 3.0 + s) for w, s in WN] + [(w, 11.3 + s) for w, s in WS1] + [(w, 16.45 + s - 9.28) for w, s in WS2]
         + [(w, 21.9 + s - 2.72) for w, s in WC])
PAGE_LEN = [5, 3, 5, 7, 5, 2, 6, 3, 5, 3, 2]
PAGES, k = [], 0
for n in PAGE_LEN:
    PAGES.append(words[k:k + n]); k += n
assert k == len(words)
KEY = {"sulit", "spare", "part,", "kayu,", "30", "susah", "komputer,", "bubble", "wrap,", "laptopnya.", "banyak", "murah", "cepat."}
SPEAKER = [(3.0, 11.1, "2 tahun di H8KI"), (11.1, 18.3, "1 tahun di H8KI"), (21.8, 25.3, "2 tahun di H8KI")]


def subtitles(img, t):
    for i, pg in enumerate(PAGES):
        st = pg[0][1] - 0.08
        en = PAGES[i + 1][0][1] - 0.08 if i + 1 < len(PAGES) else T_END - 0.3
        en = min(en, pg[-1][1] + 1.4)
        if not (st <= t < en):
            continue
        a_pg = ease_out(lin(t, st, st + 0.12)) * (1 - ease_in(lin(t, en - 0.1, en)))
        f = font("xb", 78); gap = f.getlength(" ")
        ws = [w for w, _ in pg]
        tot = sum(f.getlength(w) for w in ws) + gap * (len(ws) - 1)
        if tot > 960:
            f = font("xb", max(52, int(78 * 960 / tot))); gap = f.getlength(" ")
            tot = sum(f.getlength(w) for w in ws) + gap * (len(ws) - 1)
        x = W / 2 - tot / 2
        for w, ts in pg:
            wd = f.getlength(w); q = ease_out(lin(t, ts - 0.04, ts + 0.14)); said = t >= ts - 0.04
            col = GOLD if (said and w in KEY) else WHITE
            draw_text(img, w, f, x + wd / 2, 1340 - 8 * q, col, a_pg * (0.32 + 0.68 * q), 1 + 0.1 * (1 - q) * said,
                      shadow=0.95, blur=16)
            x += wd + gap


def big_stamp(img, t, t0, txt, col, y, size=84, rot=-4, t_out=None, fg=WHITE):
    a, s = stamp(t, t0, 0.6)
    if t_out is not None:
        a *= 1 - ease_in(lin(t, t_out - 0.2, t_out))
    if a <= 0:
        return
    L = pill(txt, font("xb", size), col + (255,), fg=fg, padx=44, h=int(size * 1.75)).rotate(rot, resample=Image.BICUBIC, expand=True)
    paste_layer(img, L, W / 2, y, a, s)


def overlays(img, t):
    if t < 3.0:
        a, s = stamp(t, 0.05, 0.5)
        if a > 0:
            paste_layer(img, pill("TEBAK!", font("xb", 60), RED + (255,), padx=40, h=104), W / 2, 250, a, s)
        a, sc, dy = pop(t, 0.3, 0.5, 2.98, 0.25, rise=26)
        draw_text(img, "Barang apa yang", font("sb", 62), W / 2, 385 + dy, WHITE, a, sc, shadow=0.95, blur=14)
        a, sc, dy = pop(t, 0.55, 0.5, 2.98, 0.25, rise=26)
        draw_text(img, "PALING SUSAH di-packing?", font("xb", 76), W / 2, 485 + dy, GOLD, a, sc, shadow=0.95, blur=14)
        a, sc, dy = pop(t, 1.2, 0.5, 2.98, 0.25)
        if a > 0:
            paste_layer(img, pill("Tim packing H8KI menjawab", font("b", 40), INK + (225,), padx=34, h=90), W / 2, 1520 + dy, a, sc)
    for t0, t1, lab in SPEAKER:
        if t0 <= t < t1:
            a, sc, dy = pop(t, t0 + 0.1, 0.45, t1 - 0.02, 0.2, rise=20)
            if a > 0:
                paste_layer(img, pill(lab, font("b", 40), INK + (220,), padx=34, h=88), W / 2, 260 + dy, a, sc)
    big_stamp(img, t, 3.0 + 2.42, "SPARE PART", RED, 1080, t_out=11.1)
    a, sc, dy = pop(t, 3.0 + 5.2, 0.45, 11.08, 0.2)
    if a > 0:
        paste_layer(img, pill("Packing kayu  ·  30 kg ke atas", font("xb", 46), GOLD + (255,), fg=INK, padx=38, h=100), W / 2, 1210 + dy, a, sc)
    big_stamp(img, t, 11.3 + 2.2, "KOMPUTER & LAPTOP", INK, 1080, size=72, t_out=18.3)
    a, sc, dy = pop(t, 11.3 + 4.1, 0.45, 18.28, 0.2)
    if a > 0:
        paste_layer(img, pill("Extra bubble wrap", font("xb", 46), GOLD + (255,), fg=INK, padx=38, h=100), W / 2, 1210 + dy, a, sc)
    if 18.3 <= t < 21.8:
        a, sc, dy = pop(t, 18.4, 0.5, 21.78, 0.2, rise=26)
        draw_text(img, "Beda barang, beda cara packing.", font("sb", 56), W / 2, 360 + dy, WHITE, a, sc, shadow=0.95, blur=14)
        a, sc, dy = pop(t, 18.8, 0.5, 21.78, 0.2, rise=26)
        draw_text(img, "Biar sampai aman.", font("xb", 84), W / 2, 465 + dy, GOLD, a, sc, shadow=0.95, blur=14)
    subtitles(img, t)
    if t >= T_END:
        a, s, dy = pop(t, T_END + 0.1, 0.55)
        draw_text(img, "Paketmu di tangan yang tepat.", font("xb", 64), W / 2, 760 + dy, GOLD, a, s, shadow=0.9, blur=14)
        a, s = stamp(t, T_END + 0.6)
        if a > 0:
            paste_layer(img, pill("0815-3658-7039", font("xb", 64), GREEN + (255,), icon=wa_icon(68), padx=44, h=132), W / 2, 920, a, s)
        a, s, dy = pop(t, T_END + 0.85, 0.5)
        draw_text(img, "Cek ongkir via WhatsApp atau klik link di bio", font("sb", 38), W / 2, 1035 + dy, WHITE, a, s, shadow=0.9, blur=12)
        a, s, dy = pop(t, T_END + 1.1, 0.5)
        if a > 0:
            paste_layer(img, pill("Follow untuk kenal tim kami", font("b", 36), INK + (225,), padx=34, h=84), W / 2, 1145 + dy, a, s)
        a, s, dy = pop(t, T_END + 1.3, 0.5)
        draw_text(img, "H8KI Logistik Lionindo", font("sb", 36), W / 2, 1250 + dy, (225, 228, 235), a, s, shadow=0.9, blur=10)


def frame(k):
    t = k / FPS
    sh = next((x for x in SHOTS if x[0] <= t < x[1]), SHOTS[-1])
    t0, t1, seg, s0, s1 = sh
    f = src_at(seg, s0 + (s1 - s0) * clamp((t - t0) / max(t1 - t0, 1e-3)))
    z = 1.0 + 0.04 * ease_io(lin(t, t0, t1))
    near = min(CUTS, key=lambda c: abs(c - t))
    q = 1 - abs(t - near) / 0.1
    f = zoom_blur(f, z * (1 + 0.1 * q * q), 0.06 * q) if (q > 0 and near != T_END) else zoom(f, z)
    if seg == "X":
        f = 255 * (1 - (1 - np.clip(f / 255, 0, 1)) ** 1.25)
    if t >= T_END:
        p = ease_io(lin(t, T_END, T_END + 0.6))
        small = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        bl = cv2.resize(cv2.GaussianBlur(small, (0, 0), 1 + 5 * p), (W, H), interpolation=cv2.INTER_LINEAR)
        f = (f * (1 - p) + bl * p) * (1 - 0.5 * p)
    f = f * (1 - 0.6 * SCRIM_TOP) * (1 - 0.55 * SCRIM_BOT) * VIG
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
           "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "film", "-pix_fmt", "yuv420p", out + ".master.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(frame_bytes, range(n), chunksize=4):
            p.stdin.write(b)
    p.stdin.close(); p.wait()
    print("master", out)
