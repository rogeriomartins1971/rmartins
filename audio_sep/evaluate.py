#!/usr/bin/env python3
"""Compara original x stems: espectrogramas + metricas objetivas."""
import sys, os
import numpy as np, soundfile as sf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import stft

ORIG = "/root/.claude/uploads/09a1c458-b7ed-5904-86b3-e2214bf9eb83/ed713b97-stefanini_bricks_HERO_trilhasonora.wav"


def spec(y, sr, n=1024):
    f, t, Z = stft(y, sr, nperseg=n, noverlap=n * 3 // 4)
    return f, t, np.abs(Z)


def main(music_p, sfx_p, png, zoom=(33.4, 35.2)):
    xo, sr = sf.read(ORIG, always_2d=True)
    xm, _ = sf.read(music_p, always_2d=True)
    xs, _ = sf.read(sfx_p, always_2d=True)
    n = min(len(xo), len(xm), len(xs))
    o, m, s = xo[:n].mean(1), xm[:n].mean(1), xs[:n].mean(1)

    f, t, Vo = spec(o, sr); _, _, Vm = spec(m, sr); _, _, Vs = spec(s, sr)

    # --- metricas ---
    hi = f > 9000
    env_o = Vo[hi].mean(0); env_m = Vm[hi].mean(0); env_s = Vs[hi].mean(0)
    flux = np.diff(np.concatenate([[env_o[0]], env_o])); flux[flux < 0] = 0
    click = flux > np.percentile(flux, 97)

    def band_rms(V, sel): return np.sqrt((V[sel] ** 2).mean())
    print(f"\n=== {os.path.basename(music_p)} / {os.path.basename(sfx_p)} ===")
    print("  nivel   musica %.1f dBFS   efeitos %.1f dBFS" % (
        20 * np.log10(np.sqrt((m ** 2).mean()) + 1e-12),
        20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-12)))
    print("  energia nos quadros de clique (>9kHz): musica %.2f%%  efeitos %.2f%%" % (
        100 * (Vm[hi][:, click] ** 2).sum() / ((Vo[hi][:, click] ** 2).sum() + 1e-20),
        100 * (Vs[hi][:, click] ** 2).sum() / ((Vo[hi][:, click] ** 2).sum() + 1e-20)))
    print("  energia FORA dos cliques (>9kHz):      musica %.2f%%  efeitos %.2f%%" % (
        100 * (Vm[hi][:, ~click] ** 2).sum() / ((Vo[hi][:, ~click] ** 2).sum() + 1e-20),
        100 * (Vs[hi][:, ~click] ** 2).sum() / ((Vo[hi][:, ~click] ** 2).sum() + 1e-20)))
    for lo, hi_ in [(0, 250), (250, 1000), (1000, 4000), (4000, 9000), (9000, 24000)]:
        sel = (f >= lo) & (f < hi_)
        print("  %5d-%5d Hz  musica %5.1f%%  efeitos %5.1f%% da energia original" % (
            lo, hi_, 100 * band_rms(Vm, sel) ** 2 / (band_rms(Vo, sel) ** 2 + 1e-20),
            100 * band_rms(Vs, sel) ** 2 / (band_rms(Vo, sel) ** 2 + 1e-20)))
    # crest factor: efeitos devem ser bem mais transientes que a musica
    def crest(y): return 20 * np.log10(np.abs(y).max() / (np.sqrt((y ** 2).mean()) + 1e-12))
    print("  crest factor  original %.1f dB  musica %.1f dB  efeitos %.1f dB" % (crest(o), crest(m), crest(s)))

    # --- figura ---
    fig, ax = plt.subplots(3, 2, figsize=(24, 13))
    i0 = np.searchsorted(t, zoom[0]); i1 = np.searchsorted(t, zoom[1])
    for r, (V, nome) in enumerate([(Vo, "ORIGINAL"), (Vm, "MUSICA"), (Vs, "EFEITOS")]):
        ax[r, 0].pcolormesh(t, f / 1000, 20 * np.log10(V + 1e-8), vmin=-90, vmax=-10,
                            shading='auto', cmap='magma')
        ax[r, 0].set_title(nome + " (completo)"); ax[r, 0].set_ylabel("kHz")
        ax[r, 1].pcolormesh(t[i0:i1], f / 1000, 20 * np.log10(V[:, i0:i1] + 1e-8),
                            vmin=-90, vmax=-10, shading='auto', cmap='magma')
        ax[r, 1].set_title(nome + f" (zoom {zoom[0]}-{zoom[1]}s)")
    plt.tight_layout(); plt.savefig(png, dpi=80)
    print("  -> " + png)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
