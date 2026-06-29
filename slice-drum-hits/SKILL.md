---
name: slice-drum-hits
description: Slice a drum loop into per-hit WAV files using librosa onset detection. Use when the user wants to chop a drum loop into individual hits, extract one-shots from a break, build a sample folder from a loop, or get isolated drum hits from a recording. Input is a drum loop audio file; output is one WAV per detected hit.
argument-hint: <audio-path> [-o <out-dir>]
---

# slice-drum-hits — drum loop → per-hit WAVs

## Invocation

`cli.py` is a sibling of this SKILL.md. Run it from the directory where you want the output to land (it uses cwd for the default output dir):

```bash
uv run <skill-dir>/cli.py <audio-path> [-o <out-dir>]
```

Self-contained PEP 723 script. `uv` reads the dependency block at the top of `cli.py` and bootstraps a cached venv on first run (30–90s cold start; subsequent runs fast).

- `<audio-path>` — any librosa-readable audio file (wav, mp3, flac, …).
- `-o` / `--output-dir` — optional. Defaults to `./<audio-basename>_hits/` in the current working directory.

Each slice runs from one detected onset to the next, with a 5ms pre-roll before the onset so the leading edge of the transient is preserved (no clicks). The final slice runs to the end of the file. Sample rate, bit depth, and channel count of the source are preserved.

## Output

JSON on stdout (ignore stderr warnings from librosa). Shape:

```json
{
  "ok": true,
  "output_dir": "/abs/path/to/loop_hits",
  "sample_rate": 44100,
  "duration": 4.0,
  "count": 16,
  "hits": [
    {"index": 1, "start": 0.000, "end": 0.247, "path": "/abs/path/.../hit_001.wav"},
    {"index": 2, "start": 0.247, "end": 0.495, "path": "/abs/path/.../hit_002.wav"}
  ]
}
```

Files are named `hit_001.wav`, `hit_002.wav`, … with zero-padding wide enough that lexical sort matches numeric sort.

On failure (e.g. no onsets detected): `{"ok": false, "error": "..."}` and exit code 1.

## Pairing

- Run `drums-to-midi` on the same loop to get a classified MIDI transcription; align its `hits[].time` with this skill's `hits[].start` to label each WAV by drum type (kick/snare/hi-hat/…).
- Pipe the output directory into a sampler (e.g. drag the `*_hits/` folder into Ableton's Drum Rack).
