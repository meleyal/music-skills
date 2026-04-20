---
name: separate-stems
description: Separate a full mix into drums, bass, vocals, and other stems using htdemucs. Use when the user wants to isolate vocals, extract an a cappella, pull drums out of a song, or get stems from a reference track. Input is a full-mix audio file; output is four WAV files.
argument-hint: <audio-path> [out-dir]
---

# separate-stems — mix → separated stems (htdemucs)

## Invocation

`cli.sh` is a sibling of this SKILL.md. Run it from this skill's directory:

```bash
./cli.sh <audio-path> [out-dir]
```

Thin wrapper around demucs's own CLI: `uv run --with demucs demucs -n htdemucs --device <mps|cpu> -o <out-dir> <audio-path>`. `uv` bootstraps demucs into a cached ephemeral env on first run; first run also downloads the htdemucs weights (~80MB).

Device is auto-selected: MPS on Apple Silicon (darwin-arm64), CPU elsewhere. Override by editing `cli.sh` if you want to force a specific device or add CUDA.

- `<audio-path>` — any audio file demucs can read.
- `out-dir` — optional positional arg. Defaults to `./stems` in the current working directory.

## Output

JSON on stdout (demucs's own progress log goes to stderr):

```json
{
  "ok": true,
  "device": "mps",
  "stems": {
    "drums":  "./stems/<basename>/drums.wav",
    "bass":   "./stems/<basename>/bass.wav",
    "other":  "./stems/<basename>/other.wav",
    "vocals": "./stems/<basename>/vocals.wav"
  }
}
```

Output layout is `<out-dir>/<input-basename>/<stem>.wav` — the script collapses demucs's extra `htdemucs/` subdir after separation. If demucs fails (bad input, no model weights downloadable), the script exits non-zero via `set -e` and the demucs error surfaces on stderr.

## Pairing

- Pipe `vocals.wav` into `convert-voice` for RVC voice conversion of the lead vocal.
- Pipe `drums.wav` into `drums-to-midi` to turn the drum pattern into MIDI.
- Pipe any stem into `audio-to-vital-patch` to sound-match it in Vital.
