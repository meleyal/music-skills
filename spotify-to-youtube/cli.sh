#!/usr/bin/env bash
# Resolve a Spotify track URL/ID to the top YouTube search result.
# No Spotify API credentials needed — parses the public track page's OG tags.
# Usage: cli.sh <spotify-url-or-id>
set -euo pipefail

INPUT="${1:?usage: cli.sh <spotify-url-or-id>}"

# Normalize to a 22-char Spotify track ID.
if [[ "$INPUT" =~ ^spotify:track:([A-Za-z0-9]{22})$ ]]; then
    ID="${BASH_REMATCH[1]}"
elif [[ "$INPUT" =~ open\.spotify\.com/track/([A-Za-z0-9]{22}) ]]; then
    ID="${BASH_REMATCH[1]}"
elif [[ "$INPUT" =~ ^[A-Za-z0-9]{22}$ ]]; then
    ID="$INPUT"
else
    echo 'error: expected a Spotify track URL (open.spotify.com/track/...), URI (spotify:track:...), or 22-char ID' >&2
    exit 2
fi

SPOTIFY_URL="https://open.spotify.com/track/$ID"

# Fetch the public track page. A browser-like UA is enough to get OG tags;
# no Spotify API credentials required.
HTML=$(curl -sL -A "Mozilla/5.0" "$SPOTIFY_URL")

TITLE=$(printf '%s' "$HTML" | grep -oE '<meta property="og:title" content="[^"]*"' | head -1 | sed -E 's/.*content="([^"]*)".*/\1/')
DESC=$(printf '%s' "$HTML" | grep -oE '<meta property="og:description" content="[^"]*"' | head -1 | sed -E 's/.*content="([^"]*)".*/\1/')

if [[ -z "$TITLE" || -z "$DESC" ]]; then
    echo "error: could not parse Spotify metadata from $SPOTIFY_URL" >&2
    exit 1
fi

# og:description format: "Artist · Album · Song · Year"
ARTIST=$(printf '%s' "$DESC" | awk -F ' · ' '{print $1}')
QUERY="$ARTIST $TITLE"

# Search YouTube; --print webpage_url gives the watchable URL for the top hit.
YOUTUBE_URL=$(yt-dlp --quiet --no-warnings --no-playlist --print webpage_url "ytsearch1:$QUERY" 2>/dev/null || true)

if [[ -z "$YOUTUBE_URL" ]]; then
    echo "error: no YouTube search result for \"$QUERY\"" >&2
    exit 1
fi

# Build JSON safely via env vars; python3 handles any quoting edge cases.
export SPOTIFY_URL TITLE ARTIST QUERY YOUTUBE_URL
python3 -c '
import json, os
print(json.dumps({
    "ok": True,
    "spotify_url": os.environ["SPOTIFY_URL"],
    "title": os.environ["TITLE"],
    "artist": os.environ["ARTIST"],
    "query": os.environ["QUERY"],
    "youtube_url": os.environ["YOUTUBE_URL"],
}))
'
