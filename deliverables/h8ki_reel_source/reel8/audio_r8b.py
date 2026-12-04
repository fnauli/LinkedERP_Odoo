"""Sound for Reel #8B: Pak Gunardi Minah's own voice from the raw clip (denoised, levelled, cut into the clear
sentences), soft piano (Pixabay) ducked under the voice and swelling on the thank-you."""
import wave
import numpy as np
import render_r8b as V

SR, DUR = 48000, V.DUR
N = int(SR * DUR)
mix = np.zeros((N, 2))


def rd(p):
    w = wave.open(p)
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    return x.reshape(-1, w.getnchannels())


def filt(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))


v = rd("../raw48_dn.wav")[:, 0]
duck = np.zeros(N)
for t0, s0, s1 in V.VOICE:
    a = filt(v[int(s0 * SR):int(s1 * SR)].copy(), 110, 7500)
    a *= 0.14 / (np.sqrt((a ** 2).mean()) + 1e-9)
    a = np.tanh(a * 2.2) / 2.2 * 1.6
    fi, fo = int(0.03 * SR), int(0.06 * SR)
    env = np.ones(len(a)); env[:fi] = np.linspace(0, 1, fi); env[-fo:] = np.linspace(1, 0, fo)
    a *= env
    i = int(t0 * SR)
    mix[i:i + len(a)] += np.stack([a, a], 1)[:N - i]
    duck[i:i + len(a)] = 1
k = int(0.25 * SR)
duck = np.convolve(duck, np.ones(k) / k, mode="same")

trk = rd("../music/piano.wav")
seg = trk[int(V.OFF * SR):int(V.OFF * SR) + N].copy()
tt = np.arange(len(seg)) / SR
g = np.interp(tt, [0, 0.3, V.T_SWELL - 0.5, V.T_SWELL, DUR - 2.0, DUR], [0, 0.55, 0.55, 0.85, 0.85, 0.0])
g = g * (1 - 0.6 * duck[:len(seg)])
mix[:len(seg)] += seg * g[:, None] * 0.6

mix = np.tanh(mix * 1.2) / 1.2
mix *= 0.89 / np.abs(mix).max()
w = wave.open("audio_r8b.wav", "wb")
w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes())
w.close()
print("audio_r8b.wav", DUR)
