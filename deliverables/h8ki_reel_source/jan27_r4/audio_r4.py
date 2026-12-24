"""Sound for January Reel 4: the two team members' own voices (denoised, levelled), soft piano (Pixabay, no credit
needed) ducked under the voices and rising on the end card, light pops on the stamps."""
import wave
import numpy as np
import render_r4 as V

SR, DUR = 48000, V.DUR
N = int(SR * DUR)
rng = np.random.default_rng(404)
mix = np.zeros((N, 2)); duck = np.zeros(N)


def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    return x.reshape(-1, w.getnchannels())


def filt(x, lo, hi):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(X * (m[:, None] if x.ndim == 2 else m), len(x), axis=0)


def put(sig, t, g=1.0):
    i = int(t * SR)
    if sig.ndim == 1: sig = np.stack([sig, sig], 1)
    sig = sig[:N - i]; mix[i:i + len(sig)] += sig * g


for clip, t0, s0, s1 in V.VOICE:
    v = rd(f"../aud_{clip}_dn.wav")[:, 0]
    a = filt(v[int(s0 * SR):int(s1 * SR)].copy(), 110, 7500)
    a *= 0.16 / (np.sqrt((a ** 2).mean()) + 1e-9)
    a = np.tanh(a * 2.2) / 2.2 * 1.6
    f = int(0.05 * SR); env = np.ones(len(a)); env[:f] = np.linspace(0, 1, f); env[-f:] = np.linspace(1, 0, f)
    put(a * env, t0); i = int(t0 * SR); duck[i:i + len(a)] = 1
k = int(0.3 * SR); duck = np.convolve(duck, np.ones(k) / k, mode="same")

OFF = 50.74 - V.T_END
trk = rd("../music/piano.wav")
seg = trk[int(OFF * SR):int(OFF * SR) + N].copy()
tt = np.arange(len(seg)) / SR
g = np.interp(tt, [0, 0.3, V.T_END - 0.4, V.T_END, DUR - 1.8, DUR], [0, 0.7, 0.7, 1.0, 1.0, 0.0]) * (1 - 0.8 * duck[:len(seg)])
put(seg * g[:, None] * 0.55, 0.0)


def pop_snd():
    n = rng.standard_normal(int(0.05 * SR)); return filt(n, 800, 3200) * np.exp(-np.arange(len(n)) / SR * 90)


for t0 in (0.05, 3.0 + 2.42, 3.0 + 5.2, 11.3 + 2.2, 11.3 + 4.1, V.T_END + 0.6):
    put(pop_snd(), t0, 0.1)

mix = np.tanh(mix * 1.2) / 1.2
mix *= 0.89 / np.abs(mix).max()
o = wave.open("audio_r4.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close()
print("audio_r4.wav", DUR)
