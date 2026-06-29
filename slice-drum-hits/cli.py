# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "librosa",
#   "numpy",
#   "soundfile",
# ]
# ///
"""Slice a drum loop into per-hit WAVs using librosa onset detection."""

import argparse
import json
import sys
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

PRE_ROLL_SEC = 0.005
WAV_PASSTHROUGH_SUBTYPES = {"PCM_16", "PCM_24", "PCM_32", "FLOAT", "DOUBLE", "PCM_U8"}


def slice_hits(audio_path: str, out_dir: Path):
    audio, sr = librosa.load(audio_path, sr=None, mono=False)
    mono = audio if audio.ndim == 1 else librosa.to_mono(audio)
    total_samples = mono.shape[-1]

    try:
        src_subtype = sf.info(audio_path).subtype
    except Exception:
        src_subtype = None
    out_subtype = src_subtype if src_subtype in WAV_PASSTHROUGH_SUBTYPES else "PCM_24"

    onsets = librosa.onset.onset_detect(
        y=mono, sr=sr, units="samples", backtrack=True
    )

    # librosa can't pick an onset at frame 0; if the file starts with audible
    # signal (loops usually begin exactly on the first hit), prepend it.
    head = mono[: int(0.02 * sr)] if mono.shape[-1] else mono
    head_rms = float(np.sqrt(np.mean(head ** 2))) if head.size else 0.0
    overall_rms = float(np.sqrt(np.mean(mono ** 2))) if mono.size else 0.0
    if (
        overall_rms > 0
        and head_rms > 0.1 * overall_rms
        and (len(onsets) == 0 or onsets[0] > int(0.01 * sr))
    ):
        onsets = np.concatenate([[0], onsets])

    if len(onsets) == 0:
        return None, "No onsets detected."

    pre_roll = int(PRE_ROLL_SEC * sr)
    starts = np.maximum(0, onsets - pre_roll)
    ends = np.concatenate([starts[1:], [total_samples]])

    out_dir.mkdir(parents=True, exist_ok=True)
    width = max(3, len(str(len(starts))))

    hits = []
    index = 0
    for s, e in zip(starts, ends):
        if e <= s:
            continue
        index += 1
        slice_audio = audio[..., s:e]
        # soundfile expects (frames,) for mono and (frames, channels) for stereo.
        if slice_audio.ndim == 2:
            slice_audio = slice_audio.T
        path = out_dir / f"hit_{index:0{width}d}.wav"
        sf.write(str(path), slice_audio, sr, subtype=out_subtype)
        hits.append(
            {
                "index": index,
                "start": float(s) / sr,
                "end": float(e) / sr,
                "path": str(path.resolve()),
            }
        )

    if not hits:
        return None, "All detected onsets collapsed to zero-length slices."

    return {
        "ok": True,
        "output_dir": str(out_dir.resolve()),
        "sample_rate": int(sr),
        "duration": float(total_samples) / sr,
        "count": len(hits),
        "hits": hits,
    }, None


def main(argv):
    p = argparse.ArgumentParser(prog="slice-drum-hits", description=__doc__)
    p.add_argument("audio", help="Input audio file.")
    p.add_argument("-o", "--output-dir", help="Output directory for hit WAVs.")
    args = p.parse_args(argv)

    audio_path = Path(args.audio)
    if args.output_dir:
        out_dir = Path(args.output_dir)
    else:
        out_dir = Path.cwd() / f"{audio_path.stem}_hits"

    result, error = slice_hits(str(audio_path), out_dir)
    if error is not None:
        print(json.dumps({"ok": False, "error": error}))
        return 1

    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
