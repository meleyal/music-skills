---
name: youtube-to-mp3
description: Download a YouTube video as an MP3 via yt-dlp. Use when the user wants to grab the audio from a YouTube URL as an MP3 file. Input is a YouTube URL; output is an MP3 in the current working directory (or a specified output dir).
argument-hint: <youtube-url> [output-dir]
allowed-tools: Bash
---

# youtube-to-mp3 — YouTube → MP3

Invoke as `/youtube-to-mp3 <youtube-url> [output-dir]`. Download the video at: $ARGUMENTS

## Command

```bash
yt-dlp --quiet --extract-audio --audio-format mp3 --audio-quality 0 \
  --no-playlist \
  -o "%(title)s.%(ext)s" \
  "<URL>"
```

If the user passed an output directory as the second argument, `cd` into it first (or use `-o "<dir>/%(title)s.%(ext)s"`). Otherwise the file lands in the current working directory.

`--audio-quality 0` is yt-dlp's best-quality setting. `--no-playlist` prevents accidentally downloading a whole playlist when the URL has a `&list=` param.

## After download

Print the resulting filename so the user can see what was produced. `yt-dlp --quiet` suppresses progress — use `yt-dlp --print after_move:filepath` or list the cwd to discover the exact output path.
