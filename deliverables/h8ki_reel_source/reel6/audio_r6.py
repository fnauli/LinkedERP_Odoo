"""Sound for Reel #6: "Funkorama" by Kevin MacLeod (incompetech.com, CC BY 4.0, credit in the caption) from the bar
where its groove starts, the real outlet sound underneath, and unpitched stamps / whooshes / pops on the graphics."""
import wave
import numpy as np
import render_r6 as V

SR, DUR = 48000, V.DUR
N = int(SR * DUR)
rng = np.random.default_rng(11)
NO_VOICES = True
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
    m = 1 / np.sqrt(1 + (f / fc) ** 4)
    return np.fft.irfft(X * (m[:, None] if x.ndim == 2 else m), len(x), axis=0)


def hp(x, fc):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / np.sqrt(1 + (fc / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X * (m[:, None] if x.ndim == 2 else m), len(x), axis=0)


def noise(d):
    return rng.standard_normal(int(d * SR))


def wavread(p):
    w = wave.open(p)
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float64) / 32768


# music
trk = wavread("../music/Funkorama.wav")
i0 = int(V.OFF * SR)
seg = trk[i0:i0 + N].copy()
tt = np.arange(len(seg)) / SR
g = np.interp(tt, [0, 0.015, DUR - 1.4, DUR], [0, 0.95, 0.95, 0.0])
put(seg * g[:, None], 0.0)

# the real place underneath
CLIP = {v: wavread(f"../aud/{v}.wav") for v in ("v1", "v2", "v3")}
SRC = {"K": ("v3", 46.0), "C": ("v1", 22.3), "B": ("v1", 5.0), "D": ("v1", 40.5), "A": ("v1", 0.0),
       "E2b": ("v2", 0.0), "G": ("v3", 31.0), "H": ("v3", 6.0), "I": ("v3", 53.5)}
for t0, t1, segn, s0, s1 in ([] if NO_VOICES else V.SHOTS):   # v2: no outlet sound (people talking)
    v, base = SRC[segn]
    d = min(t1, DUR) - t0 + 0.08
    a = CLIP[v][int((base + s0) * SR):int((base + s0) * SR) + int(d * SR)].copy()
    if len(a) < 100:
        continue
    a = hp(a, 120)
    a *= 0.025 / (np.sqrt((a ** 2).mean()) + 1e-9)
    f = int(0.04 * SR); env = np.ones(len(a)); env[:f] = np.linspace(0, 1, f); env[-f:] = np.linspace(1, 0, f)
    put(a * env[:, None], t0 - 0.04, 0.5)


def thump(f0=55, d=0.35, dec=9):
    tt = T(d)
    return lp(np.sin(2 * np.pi * f0 * tt * (1 + 0.6 * np.exp(-tt * 30))) * np.exp(-tt * dec), 260)


def click(d=0.03, fc=2200):
    return hp(noise(d), fc) * np.exp(-T(d) * 180)


def whoosh(d, rise=True, lo=500, hi=4500):
    tt = T(d)
    env = (tt / d) ** 2 if rise else np.sin(np.pi * tt / d) ** 2
    return hp(lp(noise(d), hi), lo) * env


def sparkle(d, rate=23):
    tt = T(d)
    return hp(noise(d), 6000) * (0.5 + 0.5 * np.sin(2 * np.pi * rate * tt)) * np.exp(-tt * 5)


def pop_snd():
    return lp(hp(noise(0.05), 800), 3200) * np.exp(-T(0.05) * 90)


# hook stamps
for t0, gg in ((0.0, 1.0), (0.45, 0.9), (1.15, 0.8)):
    put(thump(52), t0 + 0.01, 0.4 * gg)
    put(click(), t0 + 0.01, 0.12 * gg)
put(pop_snd(), 1.92, 0.1)
# each cut: whoosh in; each item: badge stamp + tag pop
for c in V.CUTS:
    put(whoosh(0.22, True, 600, 6000), c - 0.22, 0.07)
for n, name, tag, t0 in V.ITEMS:
    put(thump(58 if n > 1 else 44, 0.4 if n > 1 else 0.9, 9 if n > 1 else 4), t0 + 0.01, 0.35 if n > 1 else 0.5)
    put(click(), t0 + 0.01, 0.1)
    put(pop_snd(), t0 + 0.44, 0.14, 0.2)
    put(sparkle(0.4), t0 + 0.46, 0.025, 0.2)
# riser into #1
tt = T(1.2)
put(hp(noise(1.2), 2500) * (tt / 1.2) ** 3, V.B(22) - 1.2, 0.07)
put(sparkle(1.4, 17), V.B(22) + 0.02, 0.05)
# night + closing
put(thump(46, 0.6, 6), V.T_NIGHT, 0.25)
for k, d0 in enumerate((0.1, 0.35)):
    put(pop_snd(), V.T_END + d0, 0.12)
put(thump(52), V.T_END + 0.81, 0.3)
put(click(), V.T_END + 0.81, 0.1)
for d0 in (1.3, 1.55):
    put(pop_snd(), V.T_END + d0, 0.11)

mix = np.tanh(mix * 1.4) / 1.4
mix *= 0.89 / np.abs(mix).max()
w = wave.open("audio_r6.wav", "wb")
w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes())
w.close()
print("audio_r6.wav", DUR)
