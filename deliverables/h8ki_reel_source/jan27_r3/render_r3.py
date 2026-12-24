"""January 2027 Reel 3 "LEVEL KESULITAN GUDANG H8KI" - five levels from the team's own footage (fragile, long cartons,
a pile taller than the person, a giant box lifted alone, everything into the night truck) with a game-style level
badge and difficulty meter, cut on the beat of "Funkorama" (Kevin MacLeod, CC BY 4.0), WhatsApp end card.
  python3 render_r3.py OUT.mp4 [preview t ...]"""
import sys, subprocess
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw
from gfx import font, paste_layer, draw_text, pop
from common import clamp, lin, ease_io, ease_out, ease_in
from jr1base import (W, H, FPS, GOLD, RED, GREEN, INK, WHITE, src_at, zoom, zoom_blur, pill, stamp, wa_icon,
                     SCRIM_TOP, SCRIM_BOT, VIG)

P = 0.59406
B = lambda n: n * P
OFF = 0.025 + 48 * P                  # Funkorama, start of the third 4-bar block
DUR = B(50)
SHOTS = [(0, 4, "X", 4.0, 6.4), (4, 10, "F", 0.3, 4.6), (10, 16, "G", 0.0, 3.0), (16, 22, "P", 0.2, 4.6),
         (22, 32, "X", 1.5, 7.8), (32, 40, "N", 0.2, 4.8), (40, 42, "N", 4.8, 6.0), (42, 50.1, "N", 6.0, 8.0)]
SHOTS = [(B(a), B(b), s, s0, s1) for a, b, s, s0, s1 in SHOTS]
CUTS = [s[0] for s in SHOTS[1:]]
T_END = B(42)
LEVELS = [(1, B(4), B(10), "Paket FRAGILE", "Tidak boleh dibanting"),
          (2, B(10), B(16), "Kardus panjang", "Jangan sampai tertekuk"),
          (3, B(16), B(22), "Lebih tinggi dari orangnya", "Disusun rapi biar tidak jatuh"),
          (4, B(22), B(32), "Kardus raksasa", "Diangkat & disusun sendiri"),
          (5, B(32), B(40), "Semua masuk truk", "Malam ini juga berangkat")]
METER = [(37, 211, 102), (160, 210, 60), (255, 200, 50), (255, 140, 40), (228, 30, 42)]


def meter(img, n, a, t0, t):
    L = Image.new("RGBA", (560, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(5):
        x = 10 + i * 110
        on = i < n and t >= t0 + 0.12 * i
        col = METER[i] + (255,) if on else (255, 255, 255, 70)
        d.rounded_rectangle((x, 15, x + 96, 55), 14, fill=col)
    paste_layer(img, L, W / 2, 420, a)


def overlays(img, t):
    if t < B(4):
        a, s = stamp(t, 0.05, 0.5)
        if a > 0:
            paste_layer(img, pill("LEVEL KESULITAN", font("xb", 54), RED + (255,), padx=40, h=100), W / 2, 270, a, s)
        a, sc, dy = pop(t, 0.35, 0.5, B(4) - 0.02, 0.25, rise=26)
        draw_text(img, "GUDANG H8KI", font("xb", 110), W / 2, 410 + dy, GOLD, a, sc, shadow=0.95, blur=16)
        a, sc, dy = pop(t, 0.8, 0.5, B(4) - 0.02, 0.25)
        if a > 0:
            paste_layer(img, pill("Kamu kuat sampai level berapa?", font("b", 40), INK + (225,), padx=34, h=90), W / 2, 1520 + dy, a, sc)
    for n, t0, t1, title, sub in LEVELS:
        if t0 <= t < t1:
            a, s = stamp(t, t0 + 0.05, 0.5)
            a *= 1 - ease_in(lin(t, t1 - 0.15, t1))
            if a > 0:
                paste_layer(img, pill(f"LEVEL {n}", font("xb", 72), METER[n - 1] + (255,), fg=INK if n in (2, 3) else WHITE,
                                      padx=48, h=124), W / 2, 280, a, s)
                meter(img, n, a, t0 + 0.2, t)
            a2, s2, dy = pop(t, t0 + 0.35, 0.5, t1 - 0.02, 0.2, rise=24)
            f1 = font("xb", 72 if len(title) < 18 else 60)
            draw_text(img, title, f1, W / 2, 1300 + dy, WHITE, a2, s2, shadow=0.95, blur=16)
            a3, s3, dy = pop(t, t0 + 0.6, 0.5, t1 - 0.02, 0.2, rise=24)
            draw_text(img, sub, font("sb", 46), W / 2, 1400 + dy, GOLD, a3, s3, shadow=0.95, blur=14)
    if B(40) <= t < T_END:
        a, sc, dy = pop(t, B(40) + 0.05, 0.45, T_END - 0.02, 0.15, rise=24)
        draw_text(img, "Level 1 sampai 5, setiap hari.", font("xb", 64), W / 2, 1330 + dy, WHITE, a, sc, shadow=0.95, blur=16)
    if t >= T_END:
        a, s, dy = pop(t, T_END + 0.1, 0.55)
        draw_text(img, "Level berapa yang paling bikin pusing?", font("sb", 50), W / 2, 700 + dy, WHITE, a, s, shadow=0.9, blur=14)
        a, s, dy = pop(t, T_END + 0.35, 0.55)
        draw_text(img, "Tulis di komentar!", font("xb", 76), W / 2, 805 + dy, GOLD, a, s, shadow=0.9, blur=14)
        a, s = stamp(t, T_END + 0.85)
        if a > 0:
            paste_layer(img, pill("0815-3658-7039", font("xb", 64), GREEN + (255,), icon=wa_icon(68), padx=44, h=132), W / 2, 975, a, s)
        a, s, dy = pop(t, T_END + 1.1, 0.5)
        draw_text(img, "Kirim barang besar? Chat WhatsApp atau klik link di bio", font("sb", 34), W / 2, 1090 + dy, WHITE, a, s, shadow=0.9, blur=12)
        a, s, dy = pop(t, T_END + 1.35, 0.5)
        if a > 0:
            paste_layer(img, pill("Follow untuk cerita gudang kami", font("b", 36), INK + (225,), padx=34, h=84), W / 2, 1195 + dy, a, s)
        a, s, dy = pop(t, T_END + 1.55, 0.5)
        draw_text(img, "H8KI Logistik Lionindo", font("sb", 36), W / 2, 1300 + dy, (225, 228, 235), a, s, shadow=0.9, blur=10)


def frame(k):
    t = k / FPS
    sh = next((x for x in SHOTS if x[0] <= t < x[1]), SHOTS[-1])
    t0, t1, seg, s0, s1 = sh
    f = src_at(seg, s0 + (s1 - s0) * clamp((t - t0) / max(t1 - t0, 1e-3)))
    z = 1.0 + 0.06 * ease_io(lin(t, t0, t1))
    near = min(CUTS, key=lambda c: abs(c - t))
    q = 1 - abs(t - near) / 0.12
    f = zoom_blur(f, z * (1 + 0.16 * q * q), 0.09 * q) if (q > 0 and near != T_END) else zoom(f, z)
    if seg == "N":
        f = 255 * (1 - (1 - np.clip(f / 255, 0, 1)) ** 1.3)
    if t >= T_END:
        p = ease_io(lin(t, T_END, T_END + 0.6))
        small = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        bl = cv2.resize(cv2.GaussianBlur(small, (0, 0), 1 + 5 * p), (W, H), interpolation=cv2.INTER_LINEAR)
        f = (f * (1 - p) + bl * p) * (1 - 0.5 * p)
    for n, l0, l1, *_ in LEVELS:                                       # flash on each new level
        fl = max(0.0, 1 - abs(t - l0) / 0.07) * 0.22
        if fl > 0:
            f = f + (255 - f) * fl
    f = f * (1 - 0.62 * SCRIM_TOP) * (1 - 0.6 * SCRIM_BOT) * VIG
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
