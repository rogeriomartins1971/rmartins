#!/usr/bin/env python3
"""Assemble the final voice-over from chosen per-sentence takes.

Cuts come from the original MP3s, never from the 16 kHz analysis copies. Each
span is level-matched on its speech content, fades are applied at the joins to
kill clicks, and the pauses between sentences are set by rhetorical role: a
claim and its proof sit close together, a new pillar gets room to breathe.
"""

import json
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

SRC = Path("src")
OUT = Path("out")
SR = 44100

PAD_BEFORE = 0.08          # keep the first phoneme's attack intact
PAD_AFTER = 0.12           # let the final consonant decay
FADE = 0.015               # 15 ms, inaudible but enough to stop clicks

# (sentence, take identifier). One entry per sentence, in script order.
SELECTION = [
    ("S1", "12_52_23"),
    ("S2", "13_34_47"),
    ("S3", "13_36_15__s0_v3."),
    ("S4", "13_38_12__s0_v3-2"),
    ("S5", "13_38_12__s0_v3-3"),
    ("S6", "13_41_22__s0_v3-2"),
    ("S7", "12_52_23"),
    ("S8", "13_43_45"),
    ("S9", "13_43_45"),
]

# Silence inserted *before* each sentence. A proof follows its claim quickly;
# a new pillar, and the closing signature, get a longer beat.
PAUSE_BEFORE = {
    "S2": 0.55, "S3": 0.34,
    "S4": 0.55, "S5": 0.34,
    "S6": 0.55, "S7": 0.34,
    "S8": 0.55, "S9": 0.60,
}

TARGET_LUFS = -16.0
TARGET_TP = -1.5


def fade(x):
    n = int(FADE * SR)
    if len(x) < 2 * n:
        return x
    ramp = np.linspace(0.0, 1.0, n, dtype=np.float32)
    x = x.copy()
    x[:n] *= ramp
    x[-n:] *= ramp[::-1]
    return x


def speech_rms(x):
    """RMS over the loud half of the span, so padding silence doesn't skew it."""
    frame = int(0.02 * SR)
    frames = x[:len(x) // frame * frame].reshape(-1, frame)
    energy = np.sqrt((frames ** 2).mean(axis=1))
    loud = energy[energy > np.percentile(energy, 50)]
    return float(loud.mean()) if len(loud) else float(np.sqrt((x ** 2).mean()))


def main():
    candidates = json.loads((OUT / "candidates.json").read_text())
    cache = {}
    picked = []

    for sentence, tag in SELECTION:
        options = candidates[sentence]
        match = [o for o in options if tag in o["file"]]
        if len(match) != 1:
            sys.exit(f"{sentence}/{tag}: expected 1 match, got {len(match)}")
        take = match[0]

        path = SRC / take["file"]
        if path.name not in cache:
            cache[path.name], _ = librosa.load(str(path), sr=SR, mono=True)
        y = cache[path.name]

        a = max(0, int((take["start"] - PAD_BEFORE) * SR))
        b = min(len(y), int((take["end"] + PAD_AFTER) * SR))
        core = y[int(take["start"] * SR):int(take["end"] * SR)]
        picked.append({"sentence": sentence, "take": take,
                       "audio": y[a:b].astype(np.float32), "rms": speech_rms(core)})

    # Level-match every span to the median before concatenating, so no single
    # sentence jumps out; absolute level is set by the loudnorm pass afterwards.
    target = float(np.median([p["rms"] for p in picked]))
    pieces = []
    for p in picked:
        gain = target / max(p["rms"], 1e-9)
        gain = float(np.clip(gain, 0.5, 2.0))
        pad = PAUSE_BEFORE.get(p["sentence"], 0.0)
        if pad:
            pieces.append(np.zeros(int(pad * SR), dtype=np.float32))
        pieces.append(fade(p["audio"] * gain))
        p["gain_db"] = round(20 * np.log10(gain), 2)

    mix = np.concatenate(pieces)
    raw = OUT / "assembled_raw.wav"
    sf.write(raw, mix, SR)

    # Two-pass EBU R128: measure, then correct with the measured values.
    probe = subprocess.run(
        ["ffmpeg", "-nostats", "-hide_banner", "-i", str(raw), "-af",
         f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA=11:print_format=json",
         "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(probe[probe.rindex("{"):probe.rindex("}") + 1])

    final = OUT / "stefanini_locucao_final.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
        f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA=11:"
        f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:linear=true",
        "-ar", "44100", "-ac", "1", "-b:a", "192k", str(final)], check=True)

    print(f"{'frase':>6}{'dur':>7}{'ganho':>8}  take")
    for p in picked:
        t = p["take"]
        print(f"{p['sentence']:>6}{t['dur']:>7.2f}{p['gain_db']:>7.1f}dB  "
              f"{t['file'].replace('ElevenLabs_2026-07-','')[:44]}")
    print(f"\npré-normalização: {m['input_i']} LUFS / {m['input_tp']} dBTP")
    print(f"escrito: {final}")


if __name__ == "__main__":
    main()
