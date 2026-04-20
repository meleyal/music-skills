---
name: spotify-to-youtube
description: Resolve a Spotify track URL, URI, or ID to the top YouTube search result. Use when the user shares a Spotify link and wants the corresponding YouTube URL (typically to feed into youtube-to-mp3 or youtube-summary). No Spotify API credentials needed — parses the public track page.
argument-hint: <spotify-url-or-id>
allowed-tools: Bash
---

# spotify-to-youtube — Spotify track → YouTube URL

## Invocation

`cli.sh` is a sibling of this SKILL.md. Run it from this skill's directory:

```bash
./cli.sh <spotify-url-or-id>
```

Accepts any of:
- Full URL: `https://open.spotify.com/track/6rqhFgbbKwnb9MLmUQDhG6`
- Spotify URI: `spotify:track:6rqhFgbbKwnb9MLmUQDhG6`
- Bare 22-char ID: `6rqhFgbbKwnb9MLmUQDhG6`

Needs `curl`, `yt-dlp`, and `python3` on PATH. No Spotify credentials required.

## How it works

1. Normalizes input to a canonical `open.spotify.com/track/<id>` URL.
2. `curl`s the public page (browser UA) and parses `og:title` (song name) and `og:description` (which has format `Artist · Album · Song · Year`).
3. Searches YouTube with `yt-dlp "ytsearch1:<artist> <title>"` and returns the top hit's `webpage_url`.

## Output

JSON on stdout:

```json
{
  "ok": true,
  "spotify_url": "https://open.spotify.com/track/...",
  "title": "Speak To Me - 2011 Remastered Version",
  "artist": "Pink Floyd",
  "query": "Pink Floyd Speak To Me - 2011 Remastered Version",
  "youtube_url": "https://www.youtube.com/watch?v=..."
}
```

Errors print to stderr and exit non-zero. Most common failures: unrecognized input format, Spotify page parse (title/desc missing), or no YouTube search result.

## Pairing

- Chain with `/youtube-to-mp3 <url>` to grab the audio as MP3.
- Chain with `/youtube-summary <url>` if the track has a related tutorial.
- Feed the resulting MP3 through `separate-stems`, `extract-loops`, or other audio skills.

## Caveats

- Top search result isn't always the official upload. For official music videos, prefer `ytsearch1:<artist> <title> official` — you can edit `cli.sh` to add `official` to the query if you want that bias.
- Spotify's OG tags can change format. If parsing breaks, look for `og:description` in the page source and adjust the `awk -F ' · '` split.
