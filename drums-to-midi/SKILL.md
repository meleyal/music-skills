---
name: drums-to-midi
description: Extract a MIDI drum pattern from an audio drum loop using ADTOF-pytorch. Use when the user wants to transcribe drums from a recording, turn a drum loop into MIDI, detect drum hits in audio, or extract a drum pattern from a sample. Input is an audio file; output is a .mid file plus detected hits and tempo.
argument-hint: <audio-path> [-o <out.mid>]
---

# drums-to-midi — drum loop → MIDI

## Invocation

`cli.py` is a sibling of this SKILL.md. Run it from this skill's directory:

```bash
uv run cli.py <audio-path> [-o <out.mid>]
```

Self-contained PEP 723 script. `uv` reads the dependency block at the top of `cli.py` and bootstraps a cached venv on first run (30–90s cold start; subsequent runs fast).

- `<audio-path>` — any librosa-readable audio file (wav, mp3, flac, …).
- `-o` / `--output` — optional. Defaults to a temp path; copy to the final location yourself if omitted.

## Output

JSON on stdout (ignore stderr warnings from librosa/torch). Shape:

```json
{
  "ok": true,
  "midi_path": "/path/to/out.mid",
  "summary": "**Tempo:** 112.3 BPM  \n**Kick:** 8  **Snare:** 4  \n**Total:** 12 hits",
  "hits": [{"time": 0.123, "instrument": "Kick"}, ...]
}
```

On failure: `{"ok": false, "error": "..."}` and exit code 1.

Instrument names come from GM drum map pitches: Kick (35/36), Snare (38), Hi-Hat (42), Tom (47), Cymbal (49). Unknown pitches are returned as the raw MIDI pitch number.

## Pairing with ableton-cli

To drop the extracted MIDI into the current Live set:

```bash
uv run ableton-cli clip notes add <track> <clip> --notes-file <midi-as-notes.json>
```

`ableton-cli` expects notes-json, not raw MIDI — convert via `pretty_midi` if needed, or use `ableton-cli clip notes import-browser` for files Live can import directly.
