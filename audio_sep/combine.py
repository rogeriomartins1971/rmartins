#!/usr/bin/env python3
"""
Combina a decisao do BandIt com o detector de transientes do DSP.

O BandIt preserva muito bem o timbre da musica, mas deixa passar parte dos
cliques. O DSP acerta os ataques de banda larga e erra no resto. A uniao suave
  M = Mb + (1 - Mb) * Md * w
tira o clique que sobrou sem mexer no que o BandIt ja' deu como musica.
"""
import argparse, os, sys
import numpy as np
import soundfile as sf
from scipy.signal import stft, istft
from scipy.ndimage import gaussian_filter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from separate2 import frame_features, music_model, harmonic_mask, lf_weight, transient_weight


def analyse(y, sr, n_fft, hop):
    Z = []
    for ch in range(y.shape[1]):
        f, _, z = stft(y[:, ch], sr, nperseg=n_fft, noverlap=n_fft - hop,
                       window='hann', boundary='zeros', padded=True)
        Z.append(z)
    return f, np.stack(Z)


def mag(y, sr, n_fft, hop, n):
    if len(y) < n:
        y = np.pad(y, ((0, n - len(y)), (0, 0)))
    _, Z = analyse(y[:n], sr, n_fft, hop)
    return np.sqrt((np.abs(Z) ** 2).mean(0))


def dsp_mask(V, f, sr, hop, n_fft, args):
    harm = harmonic_mask(V, sr, hop, n_fft)
    lw = lf_weight(f, 200.0, 900.0)[:, None]
    feat = frame_features(V, f)
    for it in range(2):
        model = music_model(V, feat, sr, hop, n_sim=24, quant=0.35)
        Vsfx = np.maximum(V - np.minimum(V, model), 0.0) * (1.0 - 0.6 * harm) * lw
        if it == 0:
            feat = frame_features(np.maximum(V - Vsfx, 0.0), f)
    tw = transient_weight(V, f, sr, hop)
    Vsfx = np.minimum(Vsfx * (1.0 + np.clip(tw, 0, 3))[None, :], V)
    Vsfx *= (1.0 - 0.6 * harm) * lw
    Vmus = np.maximum(V - Vsfx, 0.0)
    return (Vsfx ** 2) / (Vsfx ** 2 + Vmus ** 2 + 1e-12)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original")
    ap.add_argument("--stems_dir", default="bandit_out")
    ap.add_argument("--outdir", default="ens")
    ap.add_argument("--n_fft", type=int, default=1024)
    ap.add_argument("--hop", type=int, default=256)
    ap.add_argument("--weights", default="0.0,0.3,0.5,0.8")
    ap.add_argument("--smooth", type=float, default=0.6)
    ap.add_argument("--mode", default="repet", choices=["repet", "residual"])
    args = ap.parse_args()

    x, sr = sf.read(args.original, always_2d=True)
    n = len(x)
    n_fft, hop = args.n_fft, args.hop
    f, Zx = analyse(x, sr, n_fft, hop)
    V = np.sqrt((np.abs(Zx) ** 2).mean(0))

    Vm = mag(sf.read(os.path.join(args.stems_dir, "music.wav"), always_2d=True)[0], sr, n_fft, hop, n)
    Ve = mag(sf.read(os.path.join(args.stems_dir, "effects.wav"), always_2d=True)[0], sr, n_fft, hop, n)
    Vs = mag(sf.read(os.path.join(args.stems_dir, "speech.wav"), always_2d=True)[0], sr, n_fft, hop, n)
    Ve = np.sqrt(Ve ** 2 + Vs ** 2)                    # fala e' silencio aqui, mas por seguranca

    Mb = (Ve ** 2) / (Ve ** 2 + Vm ** 2 + 1e-12)
    kmax = np.searchsorted(f, 21500.0)
    Mb[kmax:] = Mb[kmax - 1]                           # o modelo nao ve acima de 22 kHz

    if args.mode == "repet":
        Md = dsp_mask(V, f, sr, hop, n_fft, args)
    else:
        # residual: procura o clique que SOBROU no stem de musica do BandIt e
        # ataca so' aquele instante -- nao mexe no resto da trilha
        tw = transient_weight(Vm, f, sr, hop, lo=6000.0, attack_s=0.010, decay_s=0.050)
        harm = harmonic_mask(Vm, sr, hop, n_fft)
        lw = lf_weight(f, 400.0, 1500.0)[:, None]
        Md = np.clip(tw, 0, 1)[None, :] * lw * (1.0 - 0.5 * harm)

    os.makedirs(args.outdir, exist_ok=True)
    for w in [float(s) for s in args.weights.split(",")]:
        M = Mb + (1.0 - Mb) * Md * w
        if args.smooth > 0:
            M = gaussian_filter(M, sigma=(args.smooth, args.smooth))
        M = np.clip(M, 0.0, 1.0)
        tag = f"_w{w:g}"
        for name, MM in ((f"efeitos_lego{tag}", M), (f"trilha_musica{tag}", 1.0 - M)):
            chans = []
            for c in range(Zx.shape[0]):
                _, yy = istft(Zx[c] * MM, sr, nperseg=n_fft, noverlap=n_fft - hop,
                              window='hann', boundary=True)
                chans.append(yy[:n])
            sf.write(os.path.join(args.outdir, name + ".wav"), np.stack(chans, 1), sr, subtype='PCM_24')
        print(f"  w={w:g} gerado")


if __name__ == "__main__":
    main()
