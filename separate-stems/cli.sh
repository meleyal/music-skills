#!/usr/bin/env bash
# Shell out to demucs's own CLI; auto-selects MPS on Apple Silicon, CPU elsewhere.
# Usage: cli.sh <audio-path> [out-dir]
set -euo pipefail

AUDIO_PATH="${1:?usage: cli.sh <audio-path> [out-dir]}"
OUT_DIR="${2:-$PWD/stems}"
mkdir -p "$OUT_DIR"

DEVICE=cpu
if [[ "$(uname -s)" == "Darwin" && "$(uname -m)" == "arm64" ]]; then
    DEVICE=mps
fi

# `uv run --with demucs` bootstraps demucs into a cached ephemeral env on first run.
uv run --with demucs --with torchcodec demucs -n htdemucs --device "$DEVICE" -o "$OUT_DIR" "$AUDIO_PATH" >&2

# Demucs writes to <out-dir>/htdemucs/<basename>/. Collapse the htdemucs/ level.
BASENAME="$(basename "$AUDIO_PATH")"
BASENAME="${BASENAME%.*}"
STEM_DIR="$OUT_DIR/$BASENAME"
rm -rf "$STEM_DIR"
mv "$OUT_DIR/htdemucs/$BASENAME" "$STEM_DIR"
rmdir "$OUT_DIR/htdemucs" 2>/dev/null || true

cat <<EOF
{
  "ok": true,
  "device": "$DEVICE",
  "stems": {
    "drums":  "$STEM_DIR/drums.wav",
    "bass":   "$STEM_DIR/bass.wav",
    "other":  "$STEM_DIR/other.wav",
    "vocals": "$STEM_DIR/vocals.wav"
  }
}
EOF
