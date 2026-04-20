# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "allin1>=1.1.0",
#   "madmom @ git+https://github.com/CPJKU/madmom",
#   "ffmpeg-python>=0.2.0",
#   "librosa>=0.11.0",
#   "numpy>=2.0",
#   "torch",
# ]
# ///
"""Analyze and slice audio into loop-ready WAVs via all-in-one."""

import importlib.util
import pathlib
import shutil

# allin1 uses an old natten API removed in natten 0.21.5. Patch dinat.py with a
# pure-PyTorch replacement before importing allin1.
_spec = importlib.util.find_spec("allin1")
if _spec:
    _dst = pathlib.Path(_spec.origin).parent / "models" / "dinat.py"
    _src = pathlib.Path(__file__).parent / "dinat.py"
    if _src.exists():
        shutil.copy(_src, _dst)

# torchaudio 2.11 replaced its save API with torchcodec, which requires
# libnppicc (CUDA NPP) not present on HF Spaces / Apple Silicon. Patch
# _torchcodec.py on disk so demucs subprocesses also get the fix.
_ta_spec = importlib.util.find_spec("torchaudio")
if _ta_spec:
    _tc_path = pathlib.Path(_ta_spec.origin).parent / "_torchcodec.py"
    if _tc_path.exists():
        _tc_src = _tc_path.read_text()
        _tc_old = (
            "    except ImportError as e:\n"
            "        raise ImportError(\n"
            '            "TorchCodec is required for save_with_torchcodec. " "Please install torchcodec to use this function."\n'
            "        ) from e\n"
        )
        _tc_new = (
            "    except (ImportError, RuntimeError):\n"
            "        import soundfile as _sf_\n"
            "        _wav_ = src.numpy()\n"
            "        if channels_first and _wav_.ndim == 2:\n"
            "            _wav_ = _wav_.T\n"
            "        _sf_.write(str(uri), _wav_, samplerate=sample_rate)\n"
            "        return\n"
        )
        if _tc_old in _tc_src and _tc_new not in _tc_src:
            _tc_path.write_text(_tc_src.replace(_tc_old, _tc_new))

import argparse
import json
import os
import subprocess
import sys

import allin1
import torch

DEVICE = "mps" if torch.backends.mps.is_available() else "cpu"


def analyze(audio_path: str):
    try:
        return allin1.analyze(audio_path, keep_byproducts=False, device=DEVICE)
    except Exception:
        return allin1.analyze(audio_path, keep_byproducts=False, device="cpu")


def main(argv):
    p = argparse.ArgumentParser(prog="slice", description=__doc__)
    p.add_argument("audio", help="Input audio file.")
    p.add_argument("--mode", choices=["beat", "sections"], default="beat")
    p.add_argument("--bars", type=int, default=4, help="Bars per slice in beat mode.")
    p.add_argument("-o", "--output-dir", help="Output directory.")
    args = p.parse_args(argv)

    try:
        result = analyze(args.audio)
    except Exception as e:
        print(json.dumps({"ok": False, "error": f"allin1 analyze failed: {e}"}))
        return 1

    duration = result.segments[-1].end if result.segments else 0.0
    downbeats = list(result.downbeats or result.beats or [])

    if args.mode == "sections":
        timestamps = [
            (float(seg.start), float(seg.end))
            for seg in result.segments
            if seg.end - seg.start > 0.5
        ]
    else:
        if not downbeats:
            print(json.dumps({"ok": False, "error": "No downbeats detected."}))
            return 1
        timestamps = []
        for i in range(0, len(downbeats), args.bars):
            start = float(downbeats[i])
            end = float(downbeats[i + args.bars]) if i + args.bars < len(downbeats) else duration
            if end - start > 0.1:
                timestamps.append((start, end))

    if not timestamps:
        print(json.dumps({"ok": False, "error": "No slices found."}))
        return 1

    base = os.path.splitext(os.path.basename(args.audio))[0]
    out_dir = args.output_dir or os.path.join(os.getcwd(), f"{base}_loops")
    pathlib.Path(out_dir).mkdir(parents=True, exist_ok=True)

    src_wav = os.path.join(out_dir, "_source.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-i", args.audio, "-c:a", "pcm_s16le", src_wav],
        check=True, capture_output=True,
    )

    slices = []
    for i, (start, end) in enumerate(timestamps):
        out_path = os.path.join(out_dir, f"{base}_slice_{i+1:02d}.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-ss", str(start), "-to", str(end),
             "-i", src_wav, "-c:a", "pcm_s16le", out_path],
            check=True, capture_output=True,
        )
        slices.append({"index": i + 1, "start": start, "end": end, "path": out_path})

    os.remove(src_wav)

    print(json.dumps({
        "ok": True,
        "bpm": float(result.bpm) if result.bpm is not None else None,
        "duration": duration,
        "beats": len(result.beats),
        "downbeats": len(result.downbeats or []),
        "slices": slices,
        "output_dir": out_dir,
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
