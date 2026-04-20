---
name: extract-loops
description: Auto-detect bar-aligned loops in a song and extract each as its own WAV, using all-in-one. Use when the user wants to pull loops out of a track, chop a song into bar-aligned loop files, extract sections (intro/verse/chorus/drop) as separate files, or get beat/downbeat/BPM analysis. Input is audio; output is per-loop WAV files plus structural metadata.
argument-hint: <audio-path> [--mode beat|sections] [--bars N] [-o <out-dir>]
---

# extract-loops — auto-detect and extract bar-aligned loops (all-in-one)

## Invocation

`cli.py` is a sibling of this SKILL.md. Run it from the directory where you want the output to land (it uses cwd for the default output dir):

```bash
uv run <skill-dir>/cli.py <audio-path> \
  [--mode beat|sections] [--bars N] [-o <out-dir>]
```

Self-contained PEP 723 script; `uv` bootstraps deps on first run. First run also downloads all-in-one's model. Requires `ffmpeg` on PATH.

- `--mode beat` (default) — slice every N downbeats. Use `--bars` to set N (default 4).
- `--mode sections` — slice at structural boundaries (intro, verse, chorus, drop, outro) detected by all-in-one.
- `-o` / `--output-dir` — optional. Defaults to `./<audio-basename>_loops/` in the current working directory.

**Note:** `cli.py` monkey-patches installed `allin1` and `torchaudio` files at import time to work around upstream compatibility issues (natten API drift, torchcodec missing on non-CUDA). The `dinat.py` replacement lives next to `cli.py` — keep them together.

## Output

JSON on stdout:

```json
{
  "ok": true,
  "bpm": 128.0,
  "duration": 210.5,
  "beats": 420,
  "downbeats": 105,
  "slices": [
    {"index": 1, "start": 0.0, "end": 7.5, "path": "./track_loops/track_slice_01.wav"},
    ...
  ],
  "output_dir": "./track_loops"
}
```

## Pairing

- Pipe individual loops into `separate-stems` for per-loop stem separation.
- Use BPM from the output to drive Ableton tempo: `uv run ableton-cli transport tempo set <bpm>`.
