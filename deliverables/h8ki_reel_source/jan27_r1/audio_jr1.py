"""Sound for January Reel 1: \"Funkorama\" by Kevin MacLeod (incompetech.com, CC BY 4.0, credit in the caption) from the full groove,
plus unpitched stamps, whooshes and pops on the graphics. No clip audio (people talking in the background)."""
import wave
import numpy as np
import render_jr1 as V

SR, DUR = 48000, V.DUR
N = int(SR * DUR)
rng = np.random.default_rng(101)
mix = np.zeros((N, 2))


def T(d):
    return np.arange(int(d * SR)) / SR


def put(sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0:
        return
    if sig.ndim == 1:
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        sig = np.stack([sig * l, sig * r], 1) * 1.414
    sig = sig[:N - i]
    mix[i:i + len(sig)] += sig * g


def lp(x, fc):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * (1 / np.sqrt(1 + (f / fc) ** 4)), len(x), axis=0)


def hp(x, fc):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * (1 / np.sqrt(1 + (fc / np.maximum(f, 1)) ** 4)), len(x), axis=0)


def noise(d):
    return rng.standard_normal(int(d * SR))


def thump(f0=55, d=0.35, dec=9):
    tt = T(d)
    return lp(np.sin(2 * np.pi * f0 * tt * (1 + 0.6 * np.exp(-tt * 30))) * np.exp(-tt * dec), 260)


def click(d=0.03):
    return hp(noise(d), 2200) * np.exp(-T(d) * 180)


def whoosh(d):
    tt = T(d)
    return hp(lp(noise(d), 6000), 600) * (tt / d) ** 2


def pop_snd():
    return lp(hp(noise(0.05), 800), 3200) * np.exp(-T(0.05) * 90)


def sparkle(d):
    tt = T(d)
    return hp(noise(d), 6000) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * tt)) * np.exp(-tt * 5)


w = wave.open("../music/funk.wav")
trk = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float64) / 32768
seg = trk[int(V.OFF * SR):int(V.OFF * SR) + N].copy()
tt = np.arange(len(seg)) / SR
g = np.interp(tt, [0, 0.015, DUR - 1.5, DUR], [0, 0.95, 0.95, 0.0])
put(seg * g[:, None], 0.0)

for t0, gg in ((0.0, 1.0), (0.45, 0.85)):
    put(thump(52), t0 + 0.01, 0.34 * gg); put(click(), t0 + 0.01, 0.1 * gg)
for c in V.CUTS:
    put(whoosh(0.22), c - 0.22, 0.07)
for t0, t1, seg, s0, s1, clk, cap in V.SHOTS[1:-1]:
    for k in range(4):                                   # clock ticks while the time rolls forward
        put(click(0.02), t0 + k * 0.11, 0.09, 0.2)
    if cap:
        put(pop_snd(), t0 + 0.22, 0.1, -0.15)
for d0 in (0.1, 0.4):
    put(pop_snd(), V.T_END + d0, 0.12)
put(thump(52), V.T_END + 0.92, 0.3); put(click(), V.T_END + 0.92, 0.1)
for d0 in (1.3, 1.5):
    put(pop_snd(), V.T_END + d0, 0.1)

mix = np.tanh(mix * 1.4) / 1.4
mix *= 0.89 / np.abs(mix).max()
o = wave.open("audio_jr1.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close()
print("audio_jr1.wav", DUR)
