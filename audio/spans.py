#!/usr/bin/env python3
"""Turn clustered segments into per-sentence candidate spans.

A sentence can be split across several detected segments (an internal pause
long enough to trip silence detection), so consecutive segments carrying the
same sentence are merged back into one span. Two takes fuse neighbouring
sentences with no pause between them; those are emitted as joint spans and can
only be used as a unit.
"""

import json
from pathlib import Path

import numpy as np
import parselmouth

OUT = Path("out")

CAL = {2, 1, 3}                      # calibration phrase, whole or split
CLUSTER_TO_SENTENCE = {
    9: ["S1"], 15: ["S2"], 7: ["S3"], 16: ["S4"], 19: ["S5"],
    17: ["S6"], 13: ["S7"], 18: ["S8"], 6: ["S9"],
    11: ["S7"], 5: ["S9"], 4: ["S9"],          # tail fragments of their sentence
    21: ["S5"], 20: ["S5"], 14: ["S7"], 12: ["S7"],
    10: ["S1", "S2"], 8: ["S3", "S4"],         # fused, unusable individually
}


def stats(stem, start, end):
    snd = parselmouth.Sound(str(OUT / "wav" / f"{stem}.wav")).extract_part(
        from_time=start, to_time=end, preserve_times=True)
    pitch = snd.to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=320)
    f0 = pitch.selected_array["frequency"]
    voiced = f0[f0 > 0]
    inten = snd.to_intensity(minimum_pitch=70, time_step=0.01).values[0]
    inten = inten[np.isfinite(inten)]
    if len(voiced) < 5:
        return {}
    p5, p50, p95 = np.percentile(voiced, [5, 50, 95])
    return {
        "f0": round(float(p50), 1),
        "range_st": round(float(12 * np.log2(p95 / p5)), 2),
        "int": round(float(np.mean(inten)), 1),
    }


def main():
    clusters = json.loads((OUT / "clusters.json").read_text())
    seg2cl = {(m["file"], m["seg"]): c["cluster"]
              for c in clusters for m in c["members"]}
    report = json.loads((OUT / "report.json").read_text())

    candidates = {}
    for entry in report:
        name = entry["file"]
        stem = Path(name).stem
        spans = []
        for idx, seg in enumerate(entry["segments"], start=1):
            cl = seg2cl.get((name, idx))
            if cl in CAL or cl not in CLUSTER_TO_SENTENCE:
                spans.append(None)
                continue
            key = "+".join(CLUSTER_TO_SENTENCE[cl])
            if spans and spans[-1] and spans[-1][0] == key:
                spans[-1][2] = seg["end"]          # merge continuation
            else:
                spans.append([key, seg["start"], seg["end"]])

        for span in spans:
            if not span:
                continue
            key, a, b = span
            candidates.setdefault(key, []).append(
                {"file": name, "stem": stem, "start": round(a, 3),
                 "end": round(b, 3), "dur": round(b - a, 2), **stats(stem, a, b)})

    (OUT / "candidates.json").write_text(json.dumps(candidates, indent=2, ensure_ascii=False))

    for key in sorted(candidates, key=lambda k: (len(k), k)):
        rows = sorted(candidates[key], key=lambda r: r.get("range_st", 0))
        print(f"\n=== {key}  ({len(rows)} takes) ===")
        print(f"  {'dur':>6}{'F0':>7}{'range_st':>10}{'int_dB':>8}  arquivo")
        for r in rows:
            short = r["file"].replace("ElevenLabs_2026-07-", "")[:42]
            print(f"  {r['dur']:>6.2f}{r.get('f0',0):>7.1f}{r.get('range_st',0):>10.2f}"
                  f"{r.get('int',0):>8.1f}  {short}")


if __name__ == "__main__":
    main()
