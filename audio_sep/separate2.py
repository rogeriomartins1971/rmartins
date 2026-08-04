#!/usr/bin/env python3
"""
Separacao trilha sonora x efeitos (tijolos de LEGO) - v2.

Melhorias sobre a v1:
  * quantil (nao mediana) no modelo da musica -- os cliques sao densos demais
    para a hipotese de esparsidade do REPET classico;
  * casamento de molduras em duas passadas (a 2a usa a musica ja estimada,
    entao os cliques nao contaminam a busca por similaridade);
  * deteccao explicita de transientes de banda larga para reforcar a mascara;
  * protecao harmonica e de graves com pesos ajustaveis.
"""
import argparse, os
import numpy as np
import soundfile as sf
from scipy.signal import stft, istft
from scipy.ndimage import median_filter, gaussian_filter, uniform_filter1d, maximum_filter1d


def frame_features(V, freqs, lo=120.0, hi=5000.0, nb=48, smooth=5):
    band = (freqs >= lo) & (freqs <= hi)
    Vb = np.log1p(V[band] / (V[band].mean() + 1e-12))
    idx = np.linspace(0, Vb.shape[0], nb + 1).astype(int)
    feat = np.stack([Vb[idx[i]:idx[i + 1]].mean(0) for i in range(nb)])
    feat = uniform_filter1d(feat, size=smooth, axis=1)
    return feat / (np.linalg.norm(feat, axis=0, keepdims=True) + 1e-12)


def music_model(V, feat, sr, hop, n_sim=24, quant=0.35, min_lag_s=0.25, ds=2,
                neigh_lo_s=0.30, neigh_hi_s=1.20, n_neigh=10):
    """Quantil baixo sobre as molduras mais parecidas -> estimativa do 'piso' musical."""
    F, T = V.shape
    fc = feat[:, ::ds]
    Tc = fc.shape[1]
    S = fc.T @ fc
    lag = max(1, int(round(min_lag_s * sr / hop / ds)))
    ii = np.arange(Tc)
    S[np.abs(ii[:, None] - ii[None, :]) <= lag] = -np.inf

    K = min(n_sim, Tc - 1)
    best = np.argpartition(-S, K, axis=1)[:, :K]

    nlo = int(round(neigh_lo_s * sr / hop))
    nhi = int(round(neigh_hi_s * sr / hop))
    offs = np.linspace(nlo, nhi, max(1, n_neigh // 2)).astype(int)
    offs = np.concatenate([-offs, offs])

    model = np.empty((F, Tc), dtype=np.float32)
    for c in range(Tc):
        cand = np.concatenate([best[c] * ds, c * ds + offs])
        np.clip(cand, 0, T - 1, out=cand)
        model[:, c] = np.quantile(V[:, cand], quant, axis=1)

    xc = np.arange(Tc) * ds
    tt = np.arange(T)
    return np.stack([np.interp(tt, xc, model[f]) for f in range(F)]).astype(np.float32)


def harmonic_mask(V, sr, hop, n_fft, t_win_s=0.25, f_win_hz=700.0, power=2.0):
    lt = max(3, int(round(t_win_s * sr / hop)) | 1)
    lf = max(3, int(round(f_win_hz / (sr / n_fft))) | 1)
    H = median_filter(V, size=(1, lt), mode='nearest') ** power
    P = median_filter(V, size=(lf, 1), mode='nearest') ** power
    return H / (H + P + 1e-12)


def transient_weight(V, freqs, sr, hop, lo=2000.0, attack_s=0.012, decay_s=0.12):
    """Realce nos instantes de ataque de banda larga (assinatura do tijolo)."""
    sel = freqs >= lo
    e = V[sel].mean(0)
    base = median_filter(e, size=max(3, int(round(0.35 * sr / hop)) | 1), mode='nearest')
    flux = np.diff(np.concatenate([[e[0]], e]))
    flux[flux < 0] = 0
    on = flux / (base + np.percentile(base, 60) + 1e-9)
    on = maximum_filter1d(on, size=max(1, int(round(attack_s * sr / hop))))
    # cauda exponencial: o clique decai, nao corta seco
    tail = np.zeros_like(on)
    a = np.exp(-hop / (decay_s * sr))
    acc = 0.0
    for i in range(len(on)):
        acc = max(on[i], acc * a)
        tail[i] = acc
    return tail


def lf_weight(freqs, f0=200.0, f1=900.0):
    w = (np.log(np.maximum(freqs, 1.0)) - np.log(f0)) / (np.log(f1) - np.log(f0))
    return np.clip(w, 0.0, 1.0)


def separate(x, sr, args):
    n_fft, hop = args.n_fft, args.hop
    nover = n_fft - hop
    Z = []
    for ch in range(x.shape[1]):
        f, _, z = stft(x[:, ch], sr, nperseg=n_fft, noverlap=nover,
                       window='hann', boundary='zeros', padded=True)
        Z.append(z)
    Z = np.stack(Z)
    V = np.sqrt((np.abs(Z) ** 2).mean(0)).astype(np.float32)

    harm = harmonic_mask(V, sr, hop, n_fft)
    lw = lf_weight(f, args.lf0, args.lf1)[:, None]

    feat = frame_features(V, f)
    Vsfx = None
    for it in range(args.passes):
        model = music_model(V, feat, sr, hop, n_sim=args.n_sim, quant=args.quant)
        Vsfx = np.maximum(V - np.minimum(V, model * args.gain), 0.0)
        Vsfx *= (1.0 - args.harm_protect * harm)
        Vsfx *= lw
        if it < args.passes - 1:                       # refina o casamento de molduras
            feat = frame_features(np.maximum(V - Vsfx, 0.0), f)

    if args.trans_boost > 0:                            # reforca ataques de banda larga
        tw = transient_weight(V, f, sr, hop)
        boost = 1.0 + args.trans_boost * np.clip(tw, 0, 3)
        Vsfx = np.minimum(Vsfx * boost[None, :], V)
        Vsfx *= (1.0 - args.harm_protect * harm)
        Vsfx *= lw

    Vmus = np.maximum(V - Vsfx, 0.0)
    p = args.wiener_p
    Msfx = (Vsfx ** p) / (Vsfx ** p + Vmus ** p + 1e-12)
    if args.smooth > 0:
        Msfx = gaussian_filter(Msfx, sigma=(args.smooth, args.smooth))
    Msfx = np.clip(Msfx * args.sfx_gain, 0.0, 1.0)

    out = {}
    for name, M in (("sfx", Msfx), ("music", 1.0 - Msfx)):
        chans = []
        for c in range(Z.shape[0]):
            _, y = istft(Z[c] * M, sr, nperseg=n_fft, noverlap=nover,
                         window='hann', boundary=True)
            chans.append(y[:len(x)])
        out[name] = np.stack(chans, axis=1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--outdir", default=".")
    ap.add_argument("--tag", default="")
    ap.add_argument("--n_fft", type=int, default=1024)
    ap.add_argument("--hop", type=int, default=256)
    ap.add_argument("--n_sim", type=int, default=24)
    ap.add_argument("--quant", type=float, default=0.35)
    ap.add_argument("--passes", type=int, default=2)
    ap.add_argument("--gain", type=float, default=1.0)
    ap.add_argument("--harm_protect", type=float, default=0.6)
    ap.add_argument("--trans_boost", type=float, default=1.0)
    ap.add_argument("--lf0", type=float, default=200.0)
    ap.add_argument("--lf1", type=float, default=900.0)
    ap.add_argument("--wiener_p", type=float, default=2.0)
    ap.add_argument("--smooth", type=float, default=0.7)
    ap.add_argument("--sfx_gain", type=float, default=1.0)
    args = ap.parse_args()

    x, sr = sf.read(args.input, always_2d=True)
    out = separate(x.astype(np.float64), sr, args)

    os.makedirs(args.outdir, exist_ok=True)
    sf.write(os.path.join(args.outdir, f"trilha_musica{args.tag}.wav"), out["music"], sr, subtype='PCM_24')
    sf.write(os.path.join(args.outdir, f"efeitos_lego{args.tag}.wav"), out["sfx"], sr, subtype='PCM_24')
    n = min(len(x), len(out["music"]))
    r = x[:n] - (out["music"][:n] + out["sfx"][:n])
    print("  reconstrucao: %.1f dB | musica %.1f dBFS | efeitos %.1f dBFS" % (
        20 * np.log10(np.sqrt((r ** 2).mean()) / np.sqrt((x[:n] ** 2).mean()) + 1e-20),
        20 * np.log10(np.sqrt((out["music"] ** 2).mean()) + 1e-12),
        20 * np.log10(np.sqrt((out["sfx"] ** 2).mean()) + 1e-12)))


if __name__ == "__main__":
    main()
