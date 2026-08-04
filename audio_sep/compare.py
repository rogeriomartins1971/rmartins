#!/usr/bin/env python3
"""Metricas de diagnostico para comparar as separacoes."""
import sys, os
import numpy as np, soundfile as sf
from scipy.signal import stft
from scipy.ndimage import median_filter

ORIG = "/root/.claude/uploads/09a1c458-b7ed-5904-86b3-e2214bf9eb83/ed713b97-stefanini_bricks_HERO_trilhasonora.wav"


def spec(y, sr, n=1024):
    f, t, Z = stft(y, sr, nperseg=n, noverlap=n * 3 // 4)
    return f, t, np.abs(Z)


def tonalidade(V, f, sr, hop):
    """Fracao da energia que e' harmonica/sustentada (HPSS)."""
    H = median_filter(V, size=(1, 21), mode='nearest') ** 2
    P = median_filter(V, size=(31, 1), mode='nearest') ** 2
    m = H / (H + P + 1e-12)
    return float((m * V ** 2).sum() / (V ** 2).sum() + 1e-20)


def main(pairs):
    xo, sr = sf.read(ORIG, always_2d=True)
    o = xo.mean(1)
    f, t, Vo = spec(o, sr)
    hop = 256
    hi = f > 9000
    e = Vo[hi].mean(0)
    flux = np.diff(np.concatenate([[e[0]], e])); flux[flux < 0] = 0
    click = flux > np.percentile(flux, 97)
    base_contrast = (Vo[hi][:, click] ** 2).mean() / (Vo[hi][:, ~click] ** 2).mean()
    # quadros "limpos": longe o bastante de qualquer ataque para nao pegar a cauda do clique
    from scipy.ndimage import binary_dilation
    perto = binary_dilation(click, np.ones(2 * 40 + 1, bool))   # +-40 quadros ~ +-213 ms
    limpo = ~perto
    print(f"  quadros limpos (>213 ms de qualquer clique): {limpo.sum()} de {len(limpo)}")
    print(f"ORIGINAL: contraste de clique (>9kHz) = {base_contrast:.2f}x | tonalidade = {tonalidade(Vo,f,sr,hop):.3f}\n")

    print(f"{'metodo':<22} {'contraste':>10} {'reducao':>9} {'brilho':>8} {'tonal.SFX':>10} {'nivelSFX':>9}")
    print("-" * 74)
    for nome, mp, sp in pairs:
        m = sf.read(mp, always_2d=True)[0][:len(o)].mean(1)
        s = sf.read(sp, always_2d=True)[0][:len(o)].mean(1)
        _, _, Vm = spec(m, sr); _, _, Vs = spec(s, sr)
        c = (Vm[hi][:, click] ** 2).mean() / (Vm[hi][:, ~click] ** 2).mean()
        # brilho: agudos preservados nos quadros LIMPOS (so' musica), vs original
        brilho = (Vm[hi][:, limpo] ** 2).sum() / (Vo[hi][:, limpo] ** 2).sum()
        print("%-22s %9.2fx %8.0f%% %7.0f%% %9.3f %8.1f dB" % (
            nome, c, 100 * (1 - (c - 1) / (base_contrast - 1)), 100 * brilho,
            tonalidade(Vs, f, sr, hop),
            20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-12)))
    print("\ncontraste = energia HF nos quadros de clique / fora deles no stem de MUSICA")
    print("            (original 8,9x; quanto mais perto de 1x, menos clique sobrou)")
    print("reducao   = quanto do excesso de clique foi removido da trilha")
    print("brilho    = agudos preservados na trilha fora dos cliques (100% = intacto)")
    print("tonal.SFX = quanto do stem de efeitos e' harmonico (baixo = pouco vazamento de musica)")


if __name__ == "__main__":
    a = sys.argv[1:]
    main([(a[i], a[i + 1], a[i + 2]) for i in range(0, len(a), 3)])
