"""Sound for Reel #7: the team member's own voice (denoised with noisereduce, levelled), soft piano (Pixabay,
already in Hoki's library) ducked under the voice and swelling on "salam kompak selalu"."""
import wave
import numpy as np
import render_r7 as V

SR, DUR = 48000, V.DUR
N = int(SR * DUR)
mix = np.zeros((N, 2))


def rd(p):
    w = wave.open(p)
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    return x.reshape(-1, w.getnchannels())


def hp(x, fc):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / np.sqrt(1 + (fc / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X * (m[:, None] if x.ndim == 2 else m), len(x), axis=0)


def lp(x, fc):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / np.sqrt(1 + (f / fc) ** 4)
    return np.fft.irfft(X * (m[:, None] if x.ndim == 2 else m), len(x), axis=0)


# voice: each piece levelled to the same loudness, gentle compression, short fades
v = rd("../aud/v3_clean.wav")[:, 0]
duck = np.zeros(N)
for t0, s0, s1 in V.VOICE:
    a = v[int((s0 - 0.12) * SR):int((s1 + 0.15) * SR)].copy()
    a = lp(hp(a, 110), 7500)
    a *= 0.14 / (np.sqrt((a ** 2).mean()) + 1e-9)
    a = np.tanh(a * 2.2) / 2.2 * 1.6
    f = int(0.06 * SR); env = np.ones(len(a)); env[:f] = np.linspace(0, 1, f); env[-f:] = np.linspace(1, 0, f)
    a *= env
    i = int((t0 - 0.12) * SR)
    mix[i:i + len(a)] += np.stack([a, a], 1)[:N - i]
    duck[i:i + len(a)] = 1
# smooth the duck envelope
k = int(0.25 * SR)
duck = np.convolve(duck, np.ones(k) / k, mode="same")

# piano
trk = rd("../music/piano.wav")
seg = trk[int(V.OFF * SR):int(V.OFF * SR) + N].copy()
tt = np.arange(len(seg)) / SR
g = np.interp(tt, [0, 0.3, V.T_SWELL - 0.5, V.T_SWELL, DUR - 2.0, DUR], [0, 0.55, 0.55, 0.85, 0.85, 0.0])
g = g * (1 - 0.6 * duck[:len(seg)])
mix[:len(seg)] += seg * g[:, None] * 0.6

mix = np.tanh(mix * 1.2) / 1.2
mix *= 0.89 / np.abs(mix).max()
w = wave.open("audio_r7.wav", "wb")
w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes())
w.close()
print("audio_r7.wav", DUR)
