# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "adtof-pytorch @ git+https://github.com/xavriley/ADTOF-pytorch.git",
#   "librosa",
#   "numpy",
#   "pretty_midi",
# ]
# ///
"""Extract a MIDI drum pattern from an audio loop via ADTOF-pytorch."""

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

import librosa
import numpy as np
import pretty_midi
from adtof_pytorch import transcribe_to_midi

DRUM_NAMES = {35: "Kick", 36: "Kick", 38: "Snare", 42: "Hi-Hat", 47: "Tom", 49: "Cymbal"}


def transcribe(audio_path: str):
    out_path = str(Path(tempfile.mkdtemp()) / f"{Path(audio_path).stem}.mid")
    transcribe_to_midi(audio_path, out_path)

    pm = pretty_midi.PrettyMIDI(out_path)
    all_notes = [n for inst in pm.instruments for n in inst.notes]
    if not all_notes:
        return None, None, "No drum hits detected."

    y, sr = librosa.load(audio_path, sr=None, mono=True)
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    tempo = float(np.atleast_1d(tempo)[0])
    if not (40 < tempo < 300):
        tempo = 120.0

    out_pm = pretty_midi.PrettyMIDI(initial_tempo=tempo)
    drum_inst = pretty_midi.Instrument(program=0, is_drum=True, name="Drums")
    drum_inst.notes = sorted(all_notes, key=lambda n: n.start)
    out_pm.instruments.append(drum_inst)
    out_pm.write(out_path)

    counts: dict[str, int] = {}
    hits = []
    for n in drum_inst.notes[:300]:
        name = DRUM_NAMES.get(n.pitch, str(n.pitch))
        counts[name] = counts.get(name, 0) + 1
        hits.append({"time": float(n.start), "instrument": name})

    summary = (
        f"**Tempo:** {tempo:.1f} BPM  \n"
        + "  ".join(f"**{k}:** {v}" for k, v in counts.items())
        + f"  \n**Total:** {sum(counts.values())} hits"
    )
    return out_path, hits, summary


def main(argv):
    p = argparse.ArgumentParser(prog="drums", description=__doc__)
    p.add_argument("audio", help="Input audio file.")
    p.add_argument("-o", "--output", help="Output .mid path.")
    args = p.parse_args(argv)

    midi_path, hits, summary = transcribe(args.audio)
    if midi_path is None:
        print(json.dumps({"ok": False, "error": summary}))
        return 1

    if args.output:
        shutil.copy(midi_path, args.output)
        midi_path = args.output

    print(json.dumps({"ok": True, "midi_path": midi_path, "summary": summary, "hits": hits}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
