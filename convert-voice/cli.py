# /// script
# requires-python = ">=3.10,<3.11"
# dependencies = ["rvc-python"]
# ///
"""Convert vocals using an RVC voice model via rvc-python."""

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path


def main(argv):
    p = argparse.ArgumentParser(prog="voice", description=__doc__)
    p.add_argument("audio", help="Input vocals audio file.")
    p.add_argument("--model", required=True, help="RVC model file (.pth).")
    p.add_argument("--index", help="Optional RVC index file (.index). If not next to the .pth, it's copied alongside for rvc-python to pick up.")
    p.add_argument("--pitch", type=int, default=0, help="Pitch shift in semitones (default 0).")
    p.add_argument("--f0-method", default="rmvpe", choices=["rmvpe", "harvest", "crepe", "pm"], help="Pitch extraction method (default rmvpe).")
    p.add_argument("--index-rate", type=float, default=0.75, help="Feature index blend ratio (default 0.75).")
    p.add_argument("--protect", type=float, default=0.5, help="Voiceless-consonant protection (default 0.5).")
    p.add_argument("-o", "--output", help="Output .wav path. Defaults to a temp path.")
    args = p.parse_args(argv)

    model_path = Path(args.model).expanduser().resolve()
    if not model_path.exists():
        print(json.dumps({"ok": False, "error": f"Model not found: {model_path}"}))
        return 1

    # rvc-python auto-loads a .index file sitting next to the .pth. If the user
    # pointed at one elsewhere, stage both in a temp dir so auto-discovery works.
    staged_model = model_path
    staged_dir = None
    if args.index:
        index_path = Path(args.index).expanduser().resolve()
        if not index_path.exists():
            print(json.dumps({"ok": False, "error": f"Index not found: {index_path}"}))
            return 1
        if index_path.parent != model_path.parent:
            staged_dir = Path(tempfile.mkdtemp(prefix="voice_model_"))
            staged_model = staged_dir / model_path.name
            shutil.copy(model_path, staged_model)
            shutil.copy(index_path, staged_dir / index_path.name)

    output_path = args.output or str(Path(tempfile.mkdtemp(prefix="voice_")) / f"{Path(args.audio).stem}_converted.wav")

    # Prevent OpenMP runtime conflicts (PyTorch + faiss) on macOS.
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    os.environ.setdefault("OMP_NUM_THREADS", "1")

    try:
        from rvc_python.infer import RVCInference
        rvc = RVCInference(device="cpu")
        rvc.load_model(str(staged_model))
        # Best-effort tuning: rvc-python's Python API exposes set_params on recent versions.
        if hasattr(rvc, "set_params"):
            rvc.set_params(
                f0method=args.f0_method,
                f0up_key=args.pitch,
                index_rate=args.index_rate,
                protect=args.protect,
            )
        rvc.infer_file(args.audio, output_path)
    except Exception as e:
        print(json.dumps({"ok": False, "error": str(e)}))
        return 1
    finally:
        if staged_dir:
            shutil.rmtree(staged_dir, ignore_errors=True)

    print(json.dumps({"ok": True, "output_path": output_path}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
