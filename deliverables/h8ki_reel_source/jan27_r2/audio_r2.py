"""Sound for January Reel 2: "Life of Riley" (Kevin MacLeod, CC BY 4.0, credit in the caption) ducked under the
staff's two real lines ("Aduh..." and the volume-weight rule, denoised), stamps, ticks and whooshes."""
import wave
import numpy as np
import render_r2 as V

SR, DUR = 48000, V.DUR
N = int(SR * DUR)
rng = np.random.default_rng(202)
mix = np.zeros((N, 2)); duck = np.zeros(N)


def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    return x.reshape(-1, w.getnchannels())


def filt(x, lo, hi):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(X * (m[:, None] if x.ndim == 2 else m), len(x), axis=0)


def T(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))


def put(sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    if sig.ndim == 1:
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        sig = np.stack([sig * l, sig * r], 1) * 1.414
    sig = sig[:N - i]; mix[i:i + len(sig)] += sig * g


def thump(f0=55, d=0.35, dec=9):
    tt = T(d); return filt(np.sin(2 * np.pi * f0 * tt * (1 + 0.6 * np.exp(-tt * 30))) * np.exp(-tt * dec), 20, 260)
def click(d=0.03): return filt(noise(d), 2200, 16000) * np.exp(-T(d) * 180)
def whoosh(d): tt = T(d); return filt(noise(d), 600, 6000) * (tt / d) ** 2
def pop_snd(): return filt(noise(0.05), 800, 3200) * np.exp(-T(0.05) * 90)


def voice(path, t0, s0, s1):
    v = rd(path)[:, 0]
    a = filt(v[int(s0 * SR):int(s1 * SR)].copy(), 110, 7500)
    a *= 0.17 / (np.sqrt((a ** 2).mean()) + 1e-9)
    a = np.tanh(a * 2.2) / 2.2 * 1.6
    f = int(0.04 * SR); env = np.ones(len(a)); env[:f] = np.linspace(0, 1, f); env[-f:] = np.linspace(1, 0, f)
    a *= env; i = int(t0 * SR)
    mix[i:i + len(a)] += np.stack([a, a], 1)[:N - i]; duck[i:i + len(a)] = 1


voice("../aud_H_dn.wav", 0.0, 0.0, 0.75)                           # "Aduh..."
voice("../aud_V_dn.wav", V.V_OFF + 0.4, 0.4, 5.1)                  # the rule
k = int(0.2 * SR); duck = np.convolve(duck, np.ones(k) / k, mode="same")

trk = rd("../music/riley.wav")
seg = trk[int(V.OFF * SR):int(V.OFF * SR) + N].copy()
tt = np.arange(len(seg)) / SR
g = np.interp(tt, [0, 0.02, DUR - 1.5, DUR], [0, 0.9, 0.9, 0.0]) * (1 - 0.85 * duck[:len(seg)])
put(seg * g[:, None], 0.0)

B = V.B
for c in V.CUTS:
    put(whoosh(0.2), c - 0.2, 0.06)
for t0, gg in ((0.05, 0.8), (0.9, 0.6), (1.15, 0.6)):
    put(thump(60, 0.3, 11), t0, 0.26 * gg); put(pop_snd(), t0 + 0.02, 0.12 * gg)
for t0 in (B(11), B(15), B(20), B(31), V.T_REVEAL + 1.1, V.T_END + 0.05, V.T_END + 1.0):
    put(thump(50, 0.45, 8), t0, 0.32); put(click(), t0, 0.1)
for t0 in (B(22.6), B(24.3), B(26.3)):
    for j in range(3):
        put(click(0.02), t0 + j * 0.07, 0.08, 0.2)

mix = np.tanh(mix * 1.3) / 1.3
mix *= 0.89 / np.abs(mix).max()
o = wave.open("audio_r2.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close()
print("audio_r2.wav", DUR)
