#!/usr/bin/env python3
"""
Inferencia do BandIt Plus (treinado no dataset Divide-and-Remaster) para separar
fala / musica / efeitos sonoros. Roda so' o necessario para inferencia --
as dependencias que o repositorio usa apenas no treino sao substituidas por stubs.
"""
import os, sys, types, argparse
import numpy as np
import soundfile as sf

REPO = "/home/user/rmartins/audio_sep/msst"
sys.path.insert(0, REPO)

# --- stubs para dependencias exclusivas de treino (asteroid) ---
if "asteroid" not in sys.modules:
    ast = types.ModuleType("asteroid")
    losses = types.ModuleType("asteroid.losses")

    class _Missing:
        def __init__(self, *a, **k):
            raise RuntimeError("asteroid nao instalado (so' necessario no treino)")

    def _getattr(name):
        if name.startswith("__"):                    # nao interferir na introspeccao
            raise AttributeError(name)
        return _Missing

    losses.__getattr__ = _getattr
    losses.__file__ = "<stub>"
    ast.__getattr__ = _getattr
    ast.__file__ = "<stub>"
    ast.losses = losses
    sys.modules["asteroid"] = ast
    sys.modules["asteroid.losses"] = losses

import torch
from ml_collections import ConfigDict
import yaml


def load_model(cfg_path, ckpt_path, device):
    with open(cfg_path) as fh:
        config = ConfigDict(yaml.load(fh, Loader=yaml.FullLoader))
    from models.bandit.core.model import MultiMaskMultiSourceBandSplitRNNSimple
    model = MultiMaskMultiSourceBandSplitRNNSimple(**config.model)
    state = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    if isinstance(state, dict) and "state_dict" in state:
        state = state["state_dict"]
    missing, unexpected = model.load_state_dict(state, strict=False)
    print(f"  pesos: {len(state)} tensores | faltando {len(missing)} | inesperados {len(unexpected)}")
    if missing:
        print("    ex. faltando:", missing[:3])
    model.to(device).eval()
    return model, config


@torch.inference_mode()
def demix(model, config, mix, device, overlap=4):
    """Inferencia por blocos com janela triangular (overlap-add)."""
    C = config.audio.chunk_size
    step = C // overlap
    stems = list(config.model.stems)

    fade = np.ones(C, dtype=np.float32)
    ramp = np.linspace(0, 1, step, dtype=np.float32)
    fade[:step] = ramp
    fade[-step:] = ramp[::-1]

    n = mix.shape[1]
    pad = C
    x = np.pad(mix, ((0, 0), (pad, pad + C)), mode="constant")
    acc = {s: np.zeros((mix.shape[0], x.shape[1]), dtype=np.float64) for s in stems}
    wsum = np.zeros(x.shape[1], dtype=np.float64)

    starts = list(range(0, x.shape[1] - C + 1, step))
    for i, st in enumerate(starts):
        seg = x[:, st:st + C]
        batch = torch.from_numpy(seg[None].astype(np.float32)).to(device)
        out = model(batch)                            # (1, n_stems, C, T)
        out = out[0].cpu().numpy().astype(np.float64)
        for k, s in enumerate(stems):
            acc[s][:, st:st + C] += out[k] * fade
        wsum[st:st + C] += fade
        if i % 10 == 0:
            print(f"    bloco {i+1}/{len(starts)}", flush=True)

    wsum[wsum < 1e-8] = 1e-8
    return {s: (acc[s] / wsum)[:, pad:pad + n] for s in stems}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--outdir", default="bandit_out")
    ap.add_argument("--config", default="/home/user/rmartins/audio_sep/bandit/config_dnr_bandit_bsrnn_multi_mus64.yaml")
    ap.add_argument("--ckpt", default="/home/user/rmartins/audio_sep/bandit/model_bandit_plus_dnr_sdr_11.47.chpt")
    ap.add_argument("--overlap", type=int, default=4)
    args = ap.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.set_num_threads(os.cpu_count() or 4)
    print(f"  dispositivo: {device}")

    model, config = load_model(args.config, args.ckpt, device)
    model_sr = int(config.audio.sample_rate)

    x, sr = sf.read(args.input, always_2d=True)
    x = x.T.astype(np.float64)                       # (C, N)
    orig_sr, orig_n = sr, x.shape[1]

    if sr != model_sr:                               # o modelo espera 44.1 kHz
        import scipy.signal as ss
        g = np.gcd(model_sr, sr)
        x = ss.resample_poly(x, model_sr // g, sr // g, axis=1)
        print(f"  reamostrado {orig_sr} -> {model_sr} Hz")

    print(f"  entrada: {x.shape[1]/model_sr:.1f}s, {x.shape[0]} canais")
    stems = demix(model, config, x, device, overlap=args.overlap)

    os.makedirs(args.outdir, exist_ok=True)
    for name, y in stems.items():
        if orig_sr != model_sr:                      # volta pra taxa original
            import scipy.signal as ss
            g = np.gcd(model_sr, orig_sr)
            y = ss.resample_poly(y, orig_sr // g, model_sr // g, axis=1)
        y = y[:, :orig_n]
        if y.shape[1] < orig_n:
            y = np.pad(y, ((0, 0), (0, orig_n - y.shape[1])))
        sf.write(os.path.join(args.outdir, f"{name}.wav"), y.T, orig_sr, subtype="PCM_24")
        print(f"  {name}: rms {np.sqrt((y**2).mean()):.5f}  pico {np.abs(y).max():.3f}")


if __name__ == "__main__":
    main()
