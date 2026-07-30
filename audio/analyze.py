#!/usr/bin/env python3
"""Inventory, segment and visualise voice-over takes.

Given a directory of audio files, this produces for each file:
  * a technical inventory row (duration, sample rate, channels, loudness)
  * speech segments derived from silence detection
  * per-segment acoustic stats (pitch range, intensity, pace proxy)
  * a PNG showing waveform + pitch contour with numbered segment boundaries

The PNG is the point: it is how the takes get judged for intonation and
"acting" without being able to listen to them.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import parselmouth

AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".opus", ".mp4", ".wma", ".aif", ".aiff"}

# Silence detection: anything quieter than NOISE_DB for at least MIN_SIL seconds
# separates two segments. Voice-over rooms are quiet, so -35 dB is generous.
NOISE_DB = -35
MIN_SIL = 0.35

# Seconds of audio per plotted row, so one second stays visually resolvable.
ROW_SECONDS = 30


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    out = run([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,bit_rate:stream=codec_name,sample_rate,channels",
        "-of", "json", str(path),
    ])
    if out.returncode != 0:
        return None
    data = json.loads(out.stdout)
    stream = (data.get("streams") or [{}])[0]
    fmt = data.get("format", {})
    return {
        "codec": stream.get("codec_name"),
        "sample_rate": int(stream["sample_rate"]) if stream.get("sample_rate") else None,
        "channels": stream.get("channels"),
        "duration": float(fmt["duration"]) if fmt.get("duration") else None,
        "bit_rate": int(fmt["bit_rate"]) if fmt.get("bit_rate") else None,
    }


def loudness(path):
    """Integrated loudness / true peak via ffmpeg's EBU R128 meter."""
    out = run([
        "ffmpeg", "-nostats", "-hide_banner", "-i", str(path),
        "-af", "loudnorm=print_format=json", "-f", "null", "-",
    ])
    match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", out.stderr, re.S)
    if not match:
        return {}
    blob = json.loads(match.group(0))
    return {
        "lufs": float(blob["input_i"]),
        "true_peak": float(blob["input_tp"]),
        "lra": float(blob["input_lra"]),
    }


def to_wav(path, dest):
    """Mono 16 kHz copy for analysis. Cuts always come from the original."""
    run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", str(dest)])
    return dest


def speech_segments(path, duration):
    """Invert ffmpeg silencedetect output into spoken spans."""
    out = run([
        "ffmpeg", "-nostats", "-hide_banner", "-i", str(path),
        "-af", f"silencedetect=noise={NOISE_DB}dB:d={MIN_SIL}", "-f", "null", "-",
    ])
    starts = [float(m) for m in re.findall(r"silence_start: (-?[\d.]+)", out.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end: (-?[\d.]+)", out.stderr)]

    silences = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else duration
        silences.append((max(0.0, s), min(duration, e)))

    segments, cursor = [], 0.0
    for s, e in silences:
        if s - cursor > 0.20:          # ignore slivers shorter than a syllable
            segments.append((cursor, s))
        cursor = max(cursor, e)
    if duration - cursor > 0.20:
        segments.append((cursor, duration))
    return segments


def segment_stats(snd, pitch, intensity, start, end):
    times = pitch.xs()
    f0 = pitch.selected_array["frequency"].copy()
    f0[f0 == 0] = np.nan

    mask = (times >= start) & (times <= end)
    seg_f0 = f0[mask]
    voiced = seg_f0[~np.isnan(seg_f0)]

    itimes = intensity.xs()
    imask = (itimes >= start) & (itimes <= end)
    seg_int = intensity.values[0][imask]
    seg_int = seg_int[np.isfinite(seg_int)]

    stats = {
        "start": round(start, 3),
        "end": round(end, 3),
        "duration": round(end - start, 3),
        "voiced_ratio": round(float(len(voiced) / max(1, len(seg_f0))), 3),
    }

    if len(voiced) >= 5:
        p5, p50, p95 = np.percentile(voiced, [5, 50, 95])
        stats.update({
            "f0_median": round(float(p50), 1),
            "f0_p5": round(float(p5), 1),
            "f0_p95": round(float(p95), 1),
            # Range in semitones is the readable measure of expressiveness:
            # ~4 st is flat//corporate, ~8 st is animated, >12 st is theatrical.
            "f0_range_st": round(float(12 * np.log2(p95 / p5)), 2),
        })
    if len(seg_int) >= 5:
        stats.update({
            "int_mean_db": round(float(np.mean(seg_int)), 1),
            "int_p95_db": round(float(np.percentile(seg_int, 95)), 1),
            "int_dynamic_db": round(float(np.percentile(seg_int, 95) - np.percentile(seg_int, 5)), 1),
        })
    return stats


def plot(name, snd, pitch, intensity, segments, out_png):
    duration = snd.get_total_duration()
    rows = max(1, int(np.ceil(duration / ROW_SECONDS)))

    fig, axes = plt.subplots(rows, 1, figsize=(20, 3.1 * rows), squeeze=False)
    samples = snd.values[0]
    sr = snd.sampling_frequency
    t_wave = np.arange(len(samples)) / sr

    times = pitch.xs()
    f0 = pitch.selected_array["frequency"].copy()
    f0[f0 == 0] = np.nan

    for r in range(rows):
        ax = axes[r][0]
        lo, hi = r * ROW_SECONDS, min((r + 1) * ROW_SECONDS, duration)

        wmask = (t_wave >= lo) & (t_wave <= hi)
        ax.plot(t_wave[wmask], samples[wmask], lw=0.4, color="#b9c6d6", zorder=1)
        ax.set_ylim(-1, 1)
        ax.set_xlim(lo, hi)
        ax.set_ylabel("wave", fontsize=8)

        for i, (s, e) in enumerate(segments, start=1):
            if e < lo or s > hi:
                continue
            ax.axvspan(max(s, lo), min(e, hi), color="#f2c14e", alpha=0.16, zorder=0)
            ax.axvline(s, color="#e07a1f", lw=1.0, zorder=3)
            ax.axvline(e, color="#7a3fbf", lw=1.0, ls="--", zorder=3)
            if lo <= s <= hi:
                ax.text(s, 0.86, f"#{i} {s:.2f}", fontsize=8, color="#c2410c",
                        rotation=90, va="top", ha="right", zorder=4)

        axp = ax.twinx()
        pmask = (times >= lo) & (times <= hi)
        axp.plot(times[pmask], f0[pmask], ".", ms=2.6, color="#1f77b4", zorder=5)
        axp.set_ylim(60, 340)
        axp.set_ylabel("F0 Hz", fontsize=8, color="#1f77b4")
        axp.tick_params(axis="y", labelsize=7, colors="#1f77b4")

        ax.set_xticks(np.arange(np.floor(lo), np.ceil(hi) + 0.01, 1.0))
        ax.tick_params(axis="x", labelsize=7)
        ax.grid(axis="x", alpha=0.25, lw=0.5)
        if r == 0:
            ax.set_title(f"{name} — segments shaded, orange=start, dashed purple=end", fontsize=11)

    axes[-1][0].set_xlabel("seconds", fontsize=9)
    fig.tight_layout()
    fig.savefig(out_png, dpi=105)
    plt.close(fig)


def main():
    indir = Path(sys.argv[1])
    outdir = Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "wav").mkdir(exist_ok=True)
    (outdir / "png").mkdir(exist_ok=True)

    files = sorted(p for p in indir.iterdir() if p.suffix.lower() in AUDIO_EXTS)
    if not files:
        print(f"no audio files under {indir}")
        return

    report = []
    for path in files:
        info = probe(path)
        if not info or not info.get("duration"):
            print(f"!! unreadable: {path.name}")
            continue
        info |= loudness(path)

        wav = to_wav(path, outdir / "wav" / f"{path.stem}.wav")
        snd = parselmouth.Sound(str(wav))
        pitch = snd.to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=320)
        intensity = snd.to_intensity(minimum_pitch=70, time_step=0.01)

        segs = speech_segments(wav, info["duration"])
        stats = [segment_stats(snd, pitch, intensity, s, e) for s, e in segs]
        plot(path.name, snd, pitch, intensity, segs, outdir / "png" / f"{path.stem}.png")

        report.append({"file": path.name, "info": info, "segments": stats})
        print(f"{path.name}: {info['duration']:.2f}s, {len(segs)} segments, "
              f"{info.get('lufs', float('nan')):.1f} LUFS")

    (outdir / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"\nwrote {outdir/'report.json'} and {len(report)} plots")


if __name__ == "__main__":
    main()
