---
name: convert-voice
description: Convert vocals to a different voice using an RVC (Retrieval-based Voice Conversion) model via rvc-python. Use when the user wants to apply a voice model to existing vocals, do an AI vocal cover, or swap the singer on a recording. Input is a vocal audio file plus an RVC .pth model (and optional .index file); output is converted WAV.
argument-hint: <audio-path> --model <model.pth> [--index <index.pth>] [--pitch N] [-o <out.wav>]
---

# convert-voice — RVC voice conversion (rvc-python)

## Invocation

`cli.py` is a sibling of this SKILL.md. Run it from this skill's directory:

```bash
uv run cli.py <audio-path> \
  --model <model.pth> [--index <model.index>] \
  [--pitch 0] [--f0-method rmvpe] [--index-rate 0.75] [--protect 0.5] \
  [-o <out.wav>]
```

Self-contained PEP 723 script; `uv` bootstraps [rvc-python](https://pypi.org/project/rvc-python/) on first run. First run also pulls RVC pretrained weights (hubert/rmvpe/etc.) into rvc-python's cache — slow but one-time.

- `<audio-path>` — vocals to convert (ideally clean, isolated vocals — run `separate-stems` first if needed).
- `--model` — RVC voice model file (`.pth`).
- `--index` — optional RVC index file (`.index`). Improves timbre match. If not next to the `.pth`, it's staged into a temp dir alongside the model so rvc-python auto-discovers it.
- `--pitch` — semitone shift (default `0`). Use negative for male→female, positive reverse.
- `--f0-method` — `rmvpe` (default), `harvest`, `crepe`, or `pm`.
- `--index-rate` — feature-index blend (default `0.75`).
- `--protect` — voiceless-consonant protection (default `0.5`).
- `-o` / `--output` — optional. Defaults to a temp path.

## Output

JSON on stdout:

```json
{"ok": true, "output_path": "/path/to/out.wav"}
```

On failure: `{"ok": false, "error": "..."}` and exit code 1.

## Usage notes

- Runs on CPU by default for portability. Swap `device="cpu"` to `"cuda:0"` / `"mps"` in `cli.py` if you have accelerated hardware worth targeting.
- `KMP_DUPLICATE_LIB_OK=TRUE` and `OMP_NUM_THREADS=1` are set to avoid OpenMP conflicts between PyTorch and faiss on macOS.
- Get RVC models from community hubs (weights.gg, rvcmodels, Hugging Face). Drop the `.pth` and optional `.index` into any accessible path.

## Divergence from the old Applio-based setup

The previous skill used Applio's `VoiceConverter` with `embedder=contentvec` and a long list of post-processing knobs. rvc-python is a different fork with a slimmer surface. Core conversion quality is comparable; exact timbre may differ. If bit-identical Applio output matters, use `~/Development/music-hf/voice/app.py` directly instead.
