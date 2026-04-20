---
name: notes-to-midi
description: Extract polyphonic MIDI from any audio file using Basic Pitch. Use when the user wants to transcribe melody/chords from a recording, convert audio to MIDI notes, or get MIDI from vocals, piano, or any melodic instrument. Input is audio; output is a .mid file.
argument-hint: <audio-path> [-o <out.mid>]
---

# notes-to-midi — pitched audio → MIDI (Basic Pitch)

## Invocation

`cli.sh` is a sibling of this SKILL.md. Run it from this skill's directory:

```bash
./cli.sh <audio-path> [-o <out.mid>]
```

Thin wrapper around basic-pitch's own CLI: `uv run --with 'basic-pitch[onnx]' --with 'setuptools<81' basic-pitch --save-midi --model-serialization onnx <out-dir> <audio>`. `uv` bootstraps basic-pitch into a cached ephemeral env on first run; first run also downloads the Basic Pitch ONNX model.

The `setuptools<81` pin works around a `pkg_resources` import in resampy (transitively pulled by basic-pitch) — setuptools 81+ removed it.

- `<audio-path>` — any audio file (wav, mp3, flac, …).
- `-o` / `--output` — optional. Defaults to the .mid basic-pitch writes into a temp dir.

## Output

JSON on stdout:

```json
{"ok": true, "midi_path": "/path/to/out.mid"}
```

On failure: `{"ok": false, "error": "..."}` and exit code 1.

## When to prefer `drums-to-midi`

Basic Pitch is polyphonic / pitched — good for melody, chords, bass, vocals. It does a poor job on drums. For drum loops use the `drums-to-midi` skill (ADTOF), which maps hits to GM drum pitches.
