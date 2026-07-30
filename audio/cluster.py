#!/usr/bin/env python3
"""Group segments across takes by what is actually spoken in them.

Transcription is unavailable in this environment, so content identity is
recovered acoustically: the same sentence, read by the same synthetic voice,
produces a near-identical MFCC trajectory regardless of take. DTW absorbs the
tempo differences between takes, and agglomerative clustering over the DTW
distance matrix turns that into sentence groups.
"""

import json
import sys
from pathlib import Path

import librosa
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
THRESHOLD = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0

SR = 16000
HOP = 512
N_MFCC = 13


def features(y):
    """MFCC + deltas, mean/variance normalised so level and timbre drift cancel."""
    m = librosa.feature.mfcc(y=y, sr=SR, n_mfcc=N_MFCC, hop_length=HOP)
    m = (m - m.mean(axis=1, keepdims=True)) / (m.std(axis=1, keepdims=True) + 1e-8)
    d = librosa.feature.delta(m)
    return np.vstack([m, d]).astype(np.float32)


def main():
    report = json.loads((OUT / "report.json").read_text())

    items = []
    for entry in report:
        stem = Path(entry["file"]).stem
        wav = OUT / "wav" / f"{stem}.wav"
        y, _ = librosa.load(wav, sr=SR)
        for idx, seg in enumerate(entry["segments"], start=1):
            a, b = int(seg["start"] * SR), int(seg["end"] * SR)
            chunk = y[a:b]
            if len(chunk) < SR * 0.4:          # too short to identify reliably
                continue
            items.append({
                "file": entry["file"],
                "seg": idx,
                "start": seg["start"],
                "end": seg["end"],
                "dur": seg["duration"],
                "feat": features(chunk),
            })

    n = len(items)
    print(f"{n} segments to compare")

    cache = OUT / "dist.npy"
    meta = OUT / "dist_meta.json"
    key = [{k: it[k] for k in ("file", "seg")} for it in items]

    if cache.exists() and meta.exists() and json.loads(meta.read_text()) == key:
        dist = np.load(cache)
        print("  reusing cached distance matrix")
    else:
        dist = np.zeros((n, n), dtype=np.float64)
        for i in range(n):
            for j in range(i + 1, n):
                D, wp = librosa.sequence.dtw(items[i]["feat"], items[j]["feat"], metric="euclidean")
                # Normalising by path length keeps long sentences from looking
                # more distant than short ones purely because they have more frames.
                dist[i, j] = dist[j, i] = D[-1, -1] / len(wp)
            print(f"\r  row {i+1}/{n}", end="", flush=True)
        print()
        np.save(cache, dist)
        meta.write_text(json.dumps(key))

    off = dist[np.triu_indices(n, k=1)]
    print("  distance percentiles:", {p: round(float(np.percentile(off, p)), 1)
                                      for p in (1, 5, 10, 25, 50, 75)})

    link = linkage(squareform(dist, checks=False), method="average")
    labels = fcluster(link, t=THRESHOLD, criterion="distance")

    groups = {}
    for item, lab in zip(items, labels):
        groups.setdefault(int(lab), []).append(item)

    out = []
    for lab in sorted(groups, key=lambda k: -len(groups[k])):
        members = sorted(groups[lab], key=lambda m: m["dur"])
        durs = [m["dur"] for m in members]
        out.append({
            "cluster": lab,
            "count": len(members),
            "dur_mean": round(float(np.mean(durs)), 2),
            "dur_min": round(float(np.min(durs)), 2),
            "dur_max": round(float(np.max(durs)), 2),
            "members": [{k: m[k] for k in ("file", "seg", "start", "end", "dur")} for m in members],
        })

    (OUT / "clusters.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))

    print(f"\n{len(out)} clusters (threshold {THRESHOLD})")
    print(f"{'id':>4}{'n':>5}{'dur_med':>9}{'min':>7}{'max':>7}")
    for c in out:
        print(f"{c['cluster']:>4}{c['count']:>5}{c['dur_mean']:>9.2f}{c['dur_min']:>7.2f}{c['dur_max']:>7.2f}")


if __name__ == "__main__":
    main()
