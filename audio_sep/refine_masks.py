#!/usr/bin/env python3
"""
Transfere a decisao do BandIt (que roda a 44.1 kHz) de volta para o audio
original a 48 kHz, via mascaras tempo-frequencia.

Vantagens sobre usar a saida do modelo direto:
  * sem perda por reamostragem 48 -> 44.1 -> 48 kHz;
  * mantem a banda acima de 22 kHz que o modelo nao enxerga;
  * trilha + efeitos somam exatamente o original (util pra remixar depois).
"""
import argparse, os
import numpy as np
import soundfile as sf
from scipy.signal import stft, istft
from scipy.ndimage import gaussian_filter


def analyse(y, sr, n_fft, hop):
    Z = []
    for ch in range(y.shape[1]):
        f, _, z = stft(y[:, ch], sr, nperseg=n_fft, noverlap=n_fft - hop,
                       window='hann', boundary='zeros', padded=True)
        Z.append(z)
    return f, np.stack(Z)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original")
    ap.add_argument("--stems_dir", default="bandit_out")
    ap.add_argument("--outdir", default="final")
    ap.add_argument("--n_fft", type=int, default=2048)
    ap.add_argument("--hop", type=int, default=512)
    ap.add_argument("--smooth", type=float, default=0.6)
    ap.add_argument("--power", type=float, default=1.0, help="expoente aplicado a mascara")
    ap.add_argument("--speech_to", default="efeitos", choices=["efeitos", "musica", "proprio"])
    args = ap.parse_args()

    x, sr = sf.read(args.original, always_2d=True)
    n_fft, hop = args.n_fft, args.hop
    f, Zx = analyse(x, sr, n_fft, hop)

    mags = {}
    for name in ("music", "effects", "speech"):
        p = os.path.join(args.stems_dir, f"{name}.wav")
        y, sr2 = sf.read(p, always_2d=True)
        assert sr2 == sr, f"{name}: {sr2} != {sr}"
        if len(y) < len(x):
            y = np.pad(y, ((0, len(x) - len(y)), (0, 0)))
        _, Zy = analyse(y[:len(x)], sr, n_fft, hop)
        mags[name] = np.sqrt((np.abs(Zy) ** 2).mean(0))
        print("  %-8s rms %.5f (%.1f dBFS)" % (
            name, np.sqrt((y ** 2).mean()), 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-12)))

    if args.speech_to == "efeitos":
        mags["effects"] = np.sqrt(mags["effects"] ** 2 + mags["speech"] ** 2)
    elif args.speech_to == "musica":
        mags["music"] = np.sqrt(mags["music"] ** 2 + mags["speech"] ** 2)
    mags.pop("speech")

    tot = sum(m ** 2 for m in mags.values()) + 1e-12
    Msfx = (mags["effects"] ** 2) / tot
    if args.power != 1.0:
        Msfx = Msfx ** args.power
    if args.smooth > 0:
        Msfx = gaussian_filter(Msfx, sigma=(args.smooth, args.smooth))

    # o modelo nao ve acima de 22.05 kHz: repete a decisao da ultima banda valida
    kmax = np.searchsorted(f, 21500.0)
    Msfx[kmax:] = Msfx[kmax - 1]
    Msfx = np.clip(Msfx, 0.0, 1.0)

    os.makedirs(args.outdir, exist_ok=True)
    outs = {}
    for name, M in (("efeitos_lego", Msfx), ("trilha_musica", 1.0 - Msfx)):
        chans = []
        for c in range(Zx.shape[0]):
            _, yy = istft(Zx[c] * M, sr, nperseg=n_fft, noverlap=n_fft - hop,
                          window='hann', boundary=True)
            chans.append(yy[:len(x)])
        y = np.stack(chans, axis=1)
        outs[name] = y
        sf.write(os.path.join(args.outdir, f"{name}.wav"), y, sr, subtype='PCM_24')

    n = min(len(x), *(len(v) for v in outs.values()))
    r = x[:n] - sum(v[:n] for v in outs.values())
    print("  reconstrucao: %.1f dB" % (20 * np.log10(
        np.sqrt((r ** 2).mean()) / np.sqrt((x[:n] ** 2).mean()) + 1e-20)))
    for k, v in outs.items():
        print("  %-14s %.1f dBFS  pico %.3f" % (
            k, 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12), np.abs(v).max()))


if __name__ == "__main__":
    main()
