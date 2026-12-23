"""January 2027 Reel 2 "TEBAK: MANA YANG ONGKIRNYA LEBIH MAHAL?" - volume weight as a quiz with the team's real
footage: box A (big, 0,65 kg) vs box B (small, 3,28 kg); measure A (66 x 26 x 26 cm), 44.616 / 6.000 = 7,44 kg,
so A costs more; the staff member's own sentence; a formula card to save; WhatsApp end card.
Music: "Life of Riley" (Kevin MacLeod, CC BY 4.0).  python3 render_r2.py OUT.mp4 [preview t ...]"""
import sys, math, subprocess
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw
from gfx import font, paste_layer, draw_text, pop
from common import clamp, lin, ease_io, ease_out, ease_in
from jr1base import (W, H, FPS, GOLD, RED, GREEN, INK, WHITE, src_at, zoom, zoom_blur, pill, stamp, wa_icon,
                     SCRIM_TOP, SCRIM_BOT, VIG)

P = 0.58824
B = lambda n: n * P
OFF = 0.0235 + 32 * 4 * P             # "Life of Riley", bar 32
DUR = B(56)
# (beat0, beat1, seg, src0, src1)
SHOTS = [(0, 6, "H", 0.0, 3.55), (6, 10, "L", 0.3, 3.8), (10, 14, "A", 0.3, 3.65), (14, 18, "W", 1.0, 4.8),
         (18, 22, "Q", 0.0, 3.9), (22, 24, "M1", 0.3, 2.9), (24, 26, "M2", 0.6, 3.4), (26, 28, "M3", 0.6, 3.6),
         (28, 34, "K", 0.4, 8.0), (34, 40, "L", 3.0, 3.9), (40, 48, "V", 0.2, 4.9), (48, 56.1, "V", 4.9, 6.4)]
SHOTS = [(B(a), B(b), s, s0, s1) for a, b, s, s0, s1 in SHOTS]
CUTS = [s[0] for s in SHOTS[1:]]
T_REVEAL, T_VOICE, T_END = B(34), B(40), B(48)
V_OFF = T_VOICE - 0.2                 # video time of V source 0
VOICE_WORDS = [("Ongkir", 0.50), ("dihitung", 1.34), ("dari", 1.80), ("berat", 2.18), ("asli", 2.56), ("atau", 2.96),
               ("berat", 3.18), ("volume,", 3.54), ("mana", 4.08), ("yang", 4.20), ("lebih", 4.34), ("besar.", 4.54)]
PAGES = [[0, 1, 2, 3, 4], [5, 6, 7], [8, 9, 10, 11]]
KEYW = {"asli", "volume,", "besar."}


def tag(img, letter, x, y, a, s, col=RED):
    L = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.ellipse((20, 26, 180, 186), fill=(0, 0, 0, 90))
    d.ellipse((20, 20, 180, 180), fill=col + (255,), outline=WHITE + (255,), width=8)
    f = font("xb", 92); tw = f.getlength(letter); bb = f.getbbox(letter)
    d.text((100 - tw / 2, 100 - (bb[1] + bb[3]) / 2), letter, font=f, fill=WHITE)
    paste_layer(img, L, x, y, a, s)


def big_stamp(img, t, t0, txt, col, y, size=96, rot=-4, t_out=None):
    a, s = stamp(t, t0, 0.6)
    if t_out is not None:
        a *= 1 - ease_in(lin(t, t_out - 0.2, t_out))
    if a <= 0:
        return
    L = pill(txt, font("xb", size), col + (255,), padx=46, h=int(size * 1.75))
    L = L.rotate(rot, resample=Image.BICUBIC, expand=True)
    paste_layer(img, L, W / 2, y, a, s)


def two(img, t, l1, l2, t1, t2, t_out, y=330, s1=58, s2=80, col2=GOLD):
    a, sc, dy = pop(t, t1, 0.5, t_out, 0.25, rise=26)
    draw_text(img, l1, font("sb", s1), W / 2, y + dy, WHITE, a, sc, shadow=0.95, blur=14)
    if l2:
        a, sc, dy = pop(t, t2, 0.5, t_out, 0.25, rise=26)
        draw_text(img, l2, font("xb", s2), W / 2, y + 100 + dy, col2, a, sc, shadow=0.95, blur=14)


def card(img, rows, a, y0):
    """Dark rounded card with rows of (text, font, colour)."""
    w, h = 940, sum(r[1].size * 1.55 for r in rows) + 70
    L = Image.new("RGBA", (w + 40, int(h) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), 36, fill=(12, 16, 28, 225), outline=(255, 255, 255, 60), width=3)
    y = 55
    for txt, f, col in rows:
        tw = f.getlength(txt)
        d.text((20 + w / 2 - tw / 2, y), txt, font=f, fill=col)
        y += f.size * 1.55
    paste_layer(img, L, W / 2, y0, a)


def overlays(img, t):
    if t < B(6):                                                       # hook
        a, s = stamp(t, 0.05, 0.5)
        if a > 0:
            paste_layer(img, pill("TEBAK!", font("xb", 60), RED + (255,), padx=40, h=104), W / 2, 250, a, s)
        two(img, t, "Mana yang ongkirnya", "lebih mahal?", 0.35, 0.6, B(6) - 0.02, y=380, s1=64, s2=96)
        for L_, x, y, t0 in (("A", 190, 830, 0.9), ("B", 880, 960, 1.15)):
            a, s = stamp(t, t0, 0.5)
            if a > 0:
                tag(img, L_, x, y, a * (1 - ease_in(lin(t, B(6) - 0.2, B(6)))), s)
        a, s, dy = pop(t, 1.6, 0.5, B(6) - 0.02, 0.25)
        if a > 0:
            paste_layer(img, pill("Jawab di komentar: A atau B?", font("b", 40), INK + (225,), padx=34, h=90), W / 2, 1520 + dy, a, s)
    if B(6) <= t < B(10):
        two(img, t, "Kardus A: besar...", "tapi ringan!", B(6) + 0.15, B(6) + 0.6, B(10) - 0.02)
    if B(10) <= t < B(14):
        two(img, t, "Berat asli kardus A", None, B(10) + 0.1, 0, B(14) - 0.02)
        big_stamp(img, t, B(11), "A = 0,65 kg", RED, 520, t_out=B(14))
    if B(14) <= t < B(18):
        two(img, t, "Berat asli kardus B", None, B(14) + 0.1, 0, B(18) - 0.02)
        big_stamp(img, t, B(15), "B = 3,28 kg", INK, 520, t_out=B(18))
    if B(18) <= t < B(22):
        two(img, t, "Jadi B yang lebih mahal?", None, B(18) + 0.1, 0, B(22) - 0.02, s1=64)
        big_stamp(img, t, B(20), "BELUM TENTU!", RED, 560, size=104, rot=-6, t_out=B(22))
    if B(22) <= t < B(28):
        two(img, t, "Ada yang namanya", "BERAT VOLUME", B(22) + 0.1, B(22) + 0.4, B(28) - 0.02)
        dims = [("66", B(22.6)), ("26", B(24.3)), ("26", B(26.3))]
        shown = [d for d, t0 in dims if t >= t0]
        if shown:
            txt = "  ×  ".join(shown) + " cm"
            a, s = stamp(t, max(t0 for d, t0 in dims if t >= t0), 0.15)
            paste_layer(img, pill(txt, font("xb", 72), GOLD + (255,), fg=INK, padx=44, h=128), W / 2, 600, 1, s)
        a, s, dy = pop(t, B(22.6), 0.5, B(28) - 0.02, 0.2)
        draw_text(img, "panjang × lebar × tinggi kardus A", font("sb", 40), W / 2, 715 + dy, WHITE, a, s, shadow=0.95, blur=12)
    if B(28) <= t < B(34):
        two(img, t, "Berat volume kardus A", None, B(28) + 0.1, 0, B(34) - 0.02)
        a, s, dy = pop(t, B(28.5), 0.5, B(34) - 0.02, 0.2)
        if a > 0:
            paste_layer(img, pill("44.616 ÷ 6.000", font("xb", 72), INK + (230,), padx=44, h=128), W / 2, 500 + dy, a, s)
        big_stamp(img, t, B(31), "= 7,44 kg", RED, 660, size=96, rot=-3, t_out=B(34))
        a, s, dy = pop(t, B(29.5), 0.5, B(34) - 0.02, 0.2)
        draw_text(img, "6.000 = angka pembagi berat volume", font("sb", 38), W / 2, 1560 + dy, WHITE, a, s, shadow=0.95, blur=12)
    if T_REVEAL <= t < T_VOICE:
        a = ease_out(lin(t, T_REVEAL + 0.05, T_REVEAL + 0.35)) * (1 - ease_in(lin(t, T_VOICE - 0.2, T_VOICE)))
        f1, f2 = font("xb", 50), font("sb", 40)
        card(img, [("KARDUS A", f1, GOLD), ("berat asli 0,65 kg", f2, WHITE), ("berat volume 7,44 kg", f2, WHITE),
                   ("dihitung 7,44 kg", f1, GOLD)], a, 640)
        card(img, [("KARDUS B", f1, (190, 200, 220)), ("berat asli 3,28 kg", f2, WHITE), ("berat volume 2,52 kg", f2, WHITE),
                   ("dihitung 3,28 kg", f1, (190, 200, 220))], a, 1130)
        big_stamp(img, t, T_REVEAL + 1.1, "A LEBIH MAHAL!", RED, 330, size=88, rot=-4, t_out=T_VOICE)
    if T_VOICE <= t < T_END:                                           # her own sentence, word by word
        for pg in PAGES:
            st = V_OFF + VOICE_WORDS[pg[0]][1]
            nxt = [p for p in PAGES if V_OFF + VOICE_WORDS[p[0]][1] > st]
            en = V_OFF + VOICE_WORDS[nxt[0][0]][1] if nxt else T_END - 0.1
            if not (st - 0.08 <= t < en):
                continue
            words = [VOICE_WORDS[i] for i in pg]
            f = font("xb", 80); gap = f.getlength(" ")
            tot = sum(f.getlength(w) for w, _ in words) + gap * (len(words) - 1)
            x = W / 2 - tot / 2
            if tot > 960:
                f = font("xb", int(80 * 960 / tot)); gap = f.getlength(" ")
                tot = sum(f.getlength(w) for w, _ in words) + gap * (len(words) - 1); x = W / 2 - tot / 2
            for w, ws in words:
                wd = f.getlength(w); q = ease_out(lin(t, V_OFF + ws - 0.04, V_OFF + ws + 0.14))
                said = t >= V_OFF + ws - 0.04
                col = GOLD if (said and w in KEYW) else WHITE
                draw_text(img, w, f, x + wd / 2, 1330 - 8 * q, col, 0.32 + 0.68 * q, 1 + 0.1 * (1 - q) * said, shadow=0.95, blur=16)
                x += wd + gap
        a, s, dy = pop(t, T_VOICE + 0.1, 0.5, T_END - 0.05, 0.2)
        if a > 0:
            paste_layer(img, pill("Aturan ongkir", font("b", 40), INK + (220,), padx=34, h=88), W / 2, 260 + dy, a, s)
    if t >= T_END:                                                     # save card + WhatsApp
        a, s = stamp(t, T_END + 0.05, 0.4)
        if a > 0:
            paste_layer(img, pill("SIMPAN VIDEO INI", font("xb", 44), RED + (255,), padx=40, h=96), W / 2, 420, a, s)
        a, s, dy = pop(t, T_END + 0.3, 0.5)
        if a > 0:
            card(img, [("Berat volume =", font("sb", 46), WHITE), ("P × L × T ÷ 6.000", font("xb", 70), GOLD),
                       ("Ongkir pakai yang lebih besar:", font("sb", 40), WHITE), ("berat asli atau berat volume", font("sb", 40), WHITE)],
                 a, 700 + dy)
        a, s = stamp(t, T_END + 1.0)
        if a > 0:
            paste_layer(img, pill("0815-3658-7039", font("xb", 64), GREEN + (255,), icon=wa_icon(68), padx=44, h=132),
                        W / 2, 1060, a, s)
        a, s, dy = pop(t, T_END + 1.25, 0.5)
        draw_text(img, "Cek ongkir via WhatsApp atau klik link di bio", font("sb", 38), W / 2, 1175 + dy, WHITE, a, s, shadow=0.9, blur=12)
        a, s, dy = pop(t, T_END + 1.5, 0.5)
        draw_text(img, "H8KI Logistik Lionindo", font("sb", 36), W / 2, 1265 + dy, (225, 228, 235), a, s, shadow=0.9, blur=10)


def frame(k):
    t = k / FPS
    sh = next((x for x in SHOTS if x[0] <= t < x[1]), SHOTS[-1])
    t0, t1, seg, s0, s1 = sh
    f = src_at(seg, s0 + (s1 - s0) * clamp((t - t0) / max(t1 - t0, 1e-3)))
    z = 1.0 + 0.05 * ease_io(lin(t, t0, t1))
    near = min(CUTS, key=lambda c: abs(c - t))
    q = 1 - abs(t - near) / 0.12
    f = zoom_blur(f, z * (1 + 0.14 * q * q), 0.08 * q) if (q > 0 and near not in (T_END,)) else zoom(f, z)
    dim = 0.0
    if T_REVEAL <= t < T_VOICE or t >= T_END:                          # card backgrounds: soften and dim
        t0b = T_REVEAL if t < T_VOICE else T_END
        p = ease_io(lin(t, t0b, t0b + 0.5))
        small = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        bl = cv2.resize(cv2.GaussianBlur(small, (0, 0), 1 + 5 * p), (W, H), interpolation=cv2.INTER_LINEAR)
        f = (f * (1 - p) + bl * p); dim = 0.45 * p
    f = f * (1 - dim)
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
           "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "film", "-pix_fmt", "yuv420p", out + ".master.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(frame_bytes, range(n), chunksize=4):
            p.stdin.write(b)
    p.stdin.close(); p.wait()
    print("master", out)
