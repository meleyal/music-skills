#!/usr/bin/env bash
# Shell out to basic-pitch's CLI for polyphonic MIDI transcription.
# Usage: cli.sh <audio-path> [-o <out.mid>]
set -euo pipefail

AUDIO_PATH="${1:?usage: cli.sh <audio-path> [-o <out.mid>]}"
shift || true
OUT_PATH=""
while [[ $# -gt 0 ]]; do
    case "$1" in
        -o|--output) OUT_PATH="$2"; shift 2 ;;
        *) echo "unknown arg: $1" >&2; exit 2 ;;
    esac
done

WORK_DIR=$(mktemp -d -t midi_notes_)

# `setuptools<81` is required because resampy (transitively pulled by basic-pitch)
# imports pkg_resources, which was removed from setuptools 81+.
uv run --with 'basic-pitch[onnx]' --with 'setuptools<81' --python 3.11 \
    basic-pitch --save-midi --model-serialization onnx "$WORK_DIR" "$AUDIO_PATH" >&2

# basic-pitch writes to <output_dir>/<basename>_basic_pitch.mid
BASENAME="$(basename "$AUDIO_PATH")"
BASENAME="${BASENAME%.*}"
MIDI_PATH="$WORK_DIR/${BASENAME}_basic_pitch.mid"

if [[ -n "$OUT_PATH" ]]; then
    cp "$MIDI_PATH" "$OUT_PATH"
    MIDI_PATH="$OUT_PATH"
fi

cat <<EOF
{
  "ok": true,
  "midi_path": "$MIDI_PATH"
}
EOF
