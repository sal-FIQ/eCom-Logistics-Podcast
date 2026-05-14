#!/usr/bin/env python3
"""
fetch_episodes.py — Pull eCom Logistics Podcast episodes from YouTube and
generate one markdown file per episode in ../podcasts/

Requires:
  - yt-dlp                    (episode metadata + video listing)
  - youtube-transcript-api    (captions/transcripts)
  - python-slugify            (clean filenames)
  - PyYAML                    (frontmatter)

Usage:
  python fetch_episodes.py                  # fetch all episodes
  python fetch_episodes.py --limit 5        # fetch only the most recent 5
  python fetch_episodes.py --since 2024-01-01
"""

from __future__ import annotations
import argparse
import json
import re
import sys
from datetime import datetime, date
from pathlib import Path

try:
    import yaml
    import yt_dlp
    from youtube_transcript_api import YouTubeTranscriptApi
    from youtube_transcript_api._errors import (
        TranscriptsDisabled,
        NoTranscriptFound,
        VideoUnavailable,
    )
    from slugify import slugify
except ImportError as e:
    sys.stderr.write(
        f"Missing dependency: {e.name}. Run `pip install -r requirements.txt` first.\n"
    )
    sys.exit(1)


CHANNEL_URL = "https://www.youtube.com/@ecomlogisticspod/podcasts"
PODCASTS_DIR = Path(__file__).resolve().parent.parent / "podcasts"
HOSTS = ["Ninaad Acharya", "Dan Coll", "Harshida"]


# ---------- 1. Get the list of episodes (metadata only, fast) ----------

def fetch_episode_list(limit: int | None = None) -> list[dict]:
    """Use yt-dlp in flat mode to enumerate every episode on the channel."""
    ydl_opts = {
        "extract_flat": True,
        "quiet": True,
        "skip_download": True,
        "playlistend": limit if limit else None,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(CHANNEL_URL, download=False)
    entries = info.get("entries") or []
    # When yt-dlp returns nested playlists, flatten one level
    if entries and "entries" in entries[0]:
        flat = []
        for sublist in entries:
            flat.extend(sublist.get("entries") or [])
        entries = flat
    return entries


# ---------- 2. Get full metadata + transcript for a single episode ----------

def fetch_episode_details(video_id: str) -> dict:
    """Get full metadata for a single video."""
    ydl_opts = {"quiet": True, "skip_download": True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        return ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=False)


def fetch_transcript(video_id: str) -> tuple[str, bool]:
    """Return (transcript_text, success_flag). Falls back gracefully."""
    try:
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id, languages=["en"])
        lines = []
        for snippet in transcript:
            ts = format_timestamp(snippet.start)
            text = snippet.text.replace("\n", " ").strip()
            if text:
                lines.append(f"[{ts}] {text}")
        return "\n".join(lines), True
    except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable):
        return "", False
    except Exception as e:
        sys.stderr.write(f"  ! Transcript error for {video_id}: {e}\n")
        return "", False


def format_timestamp(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


# ---------- 3. Parse title for guest/host (best-effort heuristic) ----------

GUEST_PATTERNS = [
    re.compile(r"\bwith\s+([A-Z][a-zA-Z'-]+(?:\s+[A-Z][a-zA-Z'-]+){1,3})", re.IGNORECASE),
    re.compile(r"\bfeaturing\s+([A-Z][a-zA-Z'-]+(?:\s+[A-Z][a-zA-Z'-]+){1,3})", re.IGNORECASE),
    re.compile(r"\bft\.\s+([A-Z][a-zA-Z'-]+(?:\s+[A-Z][a-zA-Z'-]+){1,3})", re.IGNORECASE),
]


def guess_guest(title: str) -> str | None:
    for pat in GUEST_PATTERNS:
        m = pat.search(title)
        if m:
            return m.group(1).strip()
    return None


# ---------- 4. Build the markdown file ----------

def build_markdown(meta: dict, transcript: str) -> tuple[str, str]:
    """Return (filename, full_markdown_content)."""
    video_id = meta["id"]
    title = meta.get("title", "Untitled")
    upload_date_raw = meta.get("upload_date")  # 'YYYYMMDD'
    if upload_date_raw:
        upload_date = f"{upload_date_raw[:4]}-{upload_date_raw[4:6]}-{upload_date_raw[6:]}"
    else:
        upload_date = "1970-01-01"

    duration = meta.get("duration") or 0
    duration_min = round(duration / 60) if duration else None

    description = (meta.get("description") or "").strip()
    summary = description.split("\n\n")[0][:500] if description else ""

    guest = guess_guest(title)

    slug = slugify(title)[:80]
    filename = f"{upload_date}-{slug}.md"

    word_count = len(transcript.split()) if transcript else 0

    frontmatter = {
        "title": title,
        "slug": slug,
        "date": upload_date,
        "host": "Ninaad Acharya",  # default; edit manually if Dan or Harshida hosted
        "guest": guest,
        "duration_minutes": duration_min,
        "youtube_url": f"https://www.youtube.com/watch?v={video_id}",
        "youtube_id": video_id,
        "tags": meta.get("tags") or [],
        "word_count": word_count,
        "has_transcript": bool(transcript),
    }
    # Strip None values for cleaner YAML
    frontmatter = {k: v for k, v in frontmatter.items() if v is not None}

    yaml_block = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True).strip()

    body = f"""---
{yaml_block}
---

# {title}

> **Summary:** {summary or "_No description available._"}

## Description

{description if description else "_No description available._"}

## Transcript

{transcript if transcript else "_No transcript available for this episode. YouTube auto-captions may be disabled, or the episode may not yet be processed._"}

---

*Transcribed automatically from YouTube auto-captions. Errors may exist. For authoritative quotes, refer to the original audio at the YouTube URL above.*
"""
    return filename, body


# ---------- 5. Main ----------

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=None, help="Only fetch the N most recent episodes")
    parser.add_argument("--since", type=str, default=None, help="Only fetch episodes published on or after YYYY-MM-DD")
    parser.add_argument("--force", action="store_true", help="Overwrite existing markdown files")
    args = parser.parse_args()

    since_date = None
    if args.since:
        since_date = datetime.strptime(args.since, "%Y-%m-%d").date()

    PODCASTS_DIR.mkdir(parents=True, exist_ok=True)

    print(f"[1/3] Listing episodes from {CHANNEL_URL} ...")
    entries = fetch_episode_list(limit=args.limit)
    print(f"      Found {len(entries)} entries.")

    written, skipped, errors = 0, 0, 0

    for i, entry in enumerate(entries, 1):
        video_id = entry.get("id")
        title_preview = entry.get("title", "?")[:80]
        if not video_id:
            continue

        print(f"[2/3] ({i}/{len(entries)}) {title_preview}")

        try:
            meta = fetch_episode_details(video_id)
        except Exception as e:
            print(f"      ! Failed to fetch metadata: {e}")
            errors += 1
            continue

        upload_date_raw = meta.get("upload_date")
        if since_date and upload_date_raw:
            ep_date = date(int(upload_date_raw[:4]), int(upload_date_raw[4:6]), int(upload_date_raw[6:]))
            if ep_date < since_date:
                continue

        transcript, ok = fetch_transcript(video_id)
        if not ok:
            print(f"      - No transcript available")

        filename, content = build_markdown(meta, transcript)
        out_path = PODCASTS_DIR / filename

        if out_path.exists() and not args.force:
            skipped += 1
            continue

        out_path.write_text(content, encoding="utf-8")
        written += 1

    print(f"\n[3/3] Done. Written: {written}  Skipped: {skipped}  Errors: {errors}")
    print(f"      Next: run `python generate_index.py` to refresh index.json")


if __name__ == "__main__":
    main()
