# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "syntheon @ git+https://github.com/meleyal/syntheon.git@meleyal.python312-fixes",
#   "soundfile",
#   "torch",
#   "torchaudio",
#   "scipy",
#   "numpy",
#   "librosa",
#   "resampy",
#   "mir_eval",
#   "pretty_midi",
#   "onnxruntime",
# ]
# ///
"""Generate a Vital synth patch from an audio stem via Syntheon."""

import argparse
import json
import os
import shutil
import sys
import tempfile
import threading
from pathlib import Path

_syntheon_lock = threading.Lock()


def sf_load(audio_path: str):
    import soundfile as sf
    import torch
    data, sr = sf.read(audio_path, always_2d=True)
    wav = torch.from_numpy(data.T).float()
    return wav, sr


def pad_or_trim_to_4s(audio_path: str, session_dir: str) -> str:
    """Syntheon expects exactly 4s at 16kHz (64000 samples)."""
    import soundfile as sf
    import torch
    import torchaudio

    TARGET_SR = 16_000
    TARGET_SAMPLES = 4 * TARGET_SR

    wav, sr = sf_load(audio_path)
    if sr != TARGET_SR:
        wav = torchaudio.functional.resample(wav, sr, TARGET_SR)
    if wav.shape[-1] < TARGET_SAMPLES:
        wav = torch.nn.functional.pad(wav, (0, TARGET_SAMPLES - wav.shape[-1]))
    else:
        wav = wav[..., :TARGET_SAMPLES]

    out_path = str(Path(session_dir) / "stem_16k_4s.wav")
    sf.write(out_path, wav.numpy().T, TARGET_SR)
    return out_path


def generate_vital_patch(stem_path: str, session_dir: str) -> str:
    from syntheon import infer_params

    padded_path = pad_or_trim_to_4s(stem_path, session_dir)
    work_dir = Path(session_dir) / "vital_work"
    work_dir.mkdir(exist_ok=True)

    original_cwd = os.getcwd()
    with _syntheon_lock:
        try:
            os.chdir(str(work_dir))
            out_fname, _ = infer_params(padded_path, "vital", enable_eval=False)
            dest = Path(session_dir) / f"{Path(stem_path).stem}.vital"
            shutil.copy2(str(work_dir / out_fname), str(dest))
        finally:
            os.chdir(original_cwd)

    return str(dest)


def main(argv):
    p = argparse.ArgumentParser(prog="patch", description=__doc__)
    p.add_argument("audio", help="Input stem audio file.")
    p.add_argument("-o", "--output", help="Output .vital path.")
    args = p.parse_args(argv)

    session_dir = tempfile.mkdtemp(prefix="patch_")
    try:
        vital_path = generate_vital_patch(args.audio, session_dir)
    except Exception as e:
        print(json.dumps({"ok": False, "error": str(e)}))
        return 1

    if args.output:
        shutil.copy(vital_path, args.output)
        vital_path = args.output

    print(json.dumps({"ok": True, "vital_path": vital_path}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
