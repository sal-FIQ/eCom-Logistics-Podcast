#!/usr/bin/env python3
"""
generate_index.py — Rebuild index.json by scanning all markdown files in ../podcasts/

Reads YAML frontmatter from each .md file and produces a single index.json
that downstream tools (RAG pipelines, MCP servers, dashboards) can consume.

Usage:
  python generate_index.py
"""

from __future__ import annotations
import json
import sys
from datetime import date
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.stderr.write("Missing dependency: PyYAML. Run `pip install -r requirements.txt`.\n")
    sys.exit(1)

ROOT = Path(__file__).resolve().parent.parent
PODCASTS_DIR = ROOT / "podcasts"
INDEX_PATH = ROOT / "index.json"


def parse_frontmatter(md_path: Path) -> dict | None:
    text = md_path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None
    try:
        fm = yaml.safe_load(parts[1])
    except yaml.YAMLError as e:
        sys.stderr.write(f"  ! YAML error in {md_path.name}: {e}\n")
        return None
    return fm or {}


def main() -> None:
    files = sorted(PODCASTS_DIR.glob("*.md"))
    episodes = []
    skipped = 0

    for md in files:
        fm = parse_frontmatter(md)
        if not fm:
            skipped += 1
            continue

        ep = {
            "id": fm.get("slug") or md.stem,
            "title": fm.get("title"),
            "slug": fm.get("slug"),
            "filename": f"podcasts/{md.name}",
            "date": str(fm.get("date")) if fm.get("date") else None,
            "host": fm.get("host"),
            "guest": fm.get("guest"),
            "guest_title": fm.get("guest_title"),
            "duration_minutes": fm.get("duration_minutes"),
            "word_count": fm.get("word_count"),
            "youtube_url": fm.get("youtube_url"),
            "youtube_id": fm.get("youtube_id"),
            "spotify_url": fm.get("spotify_url"),
            "apple_url": fm.get("apple_url"),
            "tags": fm.get("tags") or [],
            "has_transcript": fm.get("has_transcript", False),
        }
        # Drop nulls
        ep = {k: v for k, v in ep.items() if v not in (None, [], "")}
        episodes.append(ep)

    # Sort newest first
    episodes.sort(key=lambda e: e.get("date") or "0000-00-00", reverse=True)

    index = {
        "$schema": "./schema.json",
        "name": "eCom Logistics Podcast Open Dataset",
        "description": "Transcripts and metadata from the eCom Logistics Podcast by Fulfillment IQ.",
        "publisher": "Fulfillment IQ",
        "homepage": "https://ecomlogisticspodcast.com",
        "repository": "https://github.com/FulfillmentIQ/ecom-logistics-podcast-data",
        "license": "CC BY-NC 4.0",
        "last_updated": date.today().isoformat(),
        "total_episodes": len(episodes),
        "episodes": episodes,
    }

    INDEX_PATH.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {INDEX_PATH} with {len(episodes)} episodes ({skipped} files skipped).")


if __name__ == "__main__":
    main()
