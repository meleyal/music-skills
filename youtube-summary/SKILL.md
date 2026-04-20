---
name: youtube-summary
description: Summarize a YouTube music/production tutorial — extract techniques, gear, settings, workflow tips. Takes a YouTube URL.
argument-hint: <youtube-url>
allowed-tools: Bash, Read, Write
---

# youtube-summary

Invoke as `/youtube-summary <youtube-url>`. Summarize the YouTube video at: $ARGUMENTS

This is a music production tutorial. The user cares about **actionable knowledge**, not general overview. Skip intros, outros, sponsor reads, and filler.

## Workflow

### 1. Get a transcript

Use a temp dir for working files:

```bash
WORK=$(mktemp -d)
cd "$WORK"
```

**Try YouTube captions first** (fast, free):

```bash
yt-dlp --write-auto-sub --write-sub --sub-lang en --sub-format vtt \
  --skip-download --no-playlist \
  -o "transcript.%(ext)s" "<URL>"
```

Also grab metadata (title, channel, duration) — useful for the summary header:

```bash
yt-dlp --skip-download --no-playlist --print-json --no-warnings "<URL>" \
  | head -c 50000 > meta.json
```

If a `.vtt` file was produced, read it and move on.

**Fallback to mlx-whisper** when: no captions file was written, OR the captions look obviously broken (lots of `[Music]` / empty / gibberish for a tutorial that clearly has speech).

```bash
# Download audio only
yt-dlp -f bestaudio -x --audio-format mp3 --no-playlist \
  -o "audio.%(ext)s" "<URL>"

# Transcribe via uv — ephemeral env, no global install needed
uv run --with mlx-whisper python -m mlx_whisper audio.mp3 \
  --model mlx-community/whisper-large-v3-mlx \
  --output-format vtt --output-dir .
```

If `uv` is missing (`brew install uv`) or the machine isn't Apple Silicon, tell the user and stop — don't fall back silently.

### 2. Parse the transcript

Read the `.vtt` file. Strip WEBVTT headers, cue IDs, and styling. Keep timestamp → text pairs. You don't need every line in context — if the transcript is huge (>2000 lines), read it in chunks or sample strategically, but **always preserve timestamps for citations**.

### 3. Produce the summary

Output inline in chat. Use this exact structure:

```
# <Video Title>
<Channel> · <duration> · <url>

## TL;DR
<2-3 sentences — the core thesis or technique being taught>

## Key techniques
- **<Technique name>** [MM:SS] — what it does, why it works, when to use it
- ...

## Gear / plugins / tools mentioned
- <Plugin/hardware name> — role in the workflow, any specific settings called out
- ...

## Settings & parameters
Concrete values the tutorial specified (Hz, dB, ms, ratios, %, BPM). Include context.
- <Parameter> = <value> [MM:SS] — <what it's for>
- ...

## Workflow tips
Non-technique advice — decision-making, mindset, signal flow, arrangement moves.
- <Tip> [MM:SS]
- ...

## Skip / skim
Sections that are filler (sponsor reads, long intros, tangents) with timestamps, so the user can rewatch selectively.
- [MM:SS–MM:SS] <what it is>
```

Omit any section that genuinely has no content — don't pad. If the video is not actually a music tutorial (wrong link, music video, interview with no production content), say so clearly and stop.

### 4. Clean up

```bash
rm -rf "$WORK"
```

## Notes

- Timestamps must be real — pull them from the transcript, never invent.
- Prefer specificity: "sidechain compressor, 4:1 ratio, 10ms attack on the pad bus at 0:42" beats "uses compression."
- If the tutorial references a specific plugin preset, sample pack, or project file, capture the name exactly.
- Don't editorialize quality ("great tip!"). The user wants the information, not your enthusiasm.
