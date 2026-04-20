---
name: audio-to-vital-patch
description: Generate a Vital synth patch (.vital preset) from an audio stem using Syntheon. Use when the user wants to recreate a sound in Vital, reverse-engineer a synth patch from a sample, or get a starting-point preset from a reference timbre. Input is a short audio stem; output is a .vital file ready to load in Vital.
argument-hint: <audio-path> [-o <out.vital>]
---

# audio-to-vital-patch — audio stem → Vital synth patch (Syntheon)

## Invocation

`cli.py` is a sibling of this SKILL.md. Run it from this skill's directory:

```bash
uv run cli.py <audio-path> [-o <out.vital>]
```

Self-contained PEP 723 script; `uv` bootstraps deps on first run. Syntheon is pulled from a pinned git fork (`meleyal/syntheon@meleyal.python312-fixes`).

- `<audio-path>` — a short stem, ideally isolated single-instrument audio (bass, pad, lead, etc.). The tool pads/trims to exactly 4 seconds at 16 kHz before inference.
- `-o` / `--output` — optional. Defaults to a temp path.

## Output

JSON on stdout:

```json
{"ok": true, "vital_path": "/path/to/patch.vital"}
```

Load the `.vital` file into Vital. Syntheon serialises calls via a process-wide CWD lock — don't try to parallelise invocations.

## Usage notes

- Results are best on clean, sustained single-instrument audio. Drums / polyphonic mixes won't produce useful patches — run `separate-stems` first if needed.
- The 4-second window matters. Pick a representative slice.
