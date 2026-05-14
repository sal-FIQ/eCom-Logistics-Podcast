# eCom Logistics Podcast — Open Data

An open archive of [eCom Logistics Podcast](https://ecomlogisticspodcast.com) transcripts in AI-friendly markdown, produced by [Fulfillment IQ](https://fulfillmentiq.com).

Our goal: make every conversation we've had with supply chain, logistics, and e-commerce leaders trivially usable by AI tools, researchers, and builders. Clone the repo, point Claude / Cursor / your favorite LLM at it, and build.

## What's included

- **Podcast transcripts** in plain markdown with YAML frontmatter (`podcasts/`)
- **`index.json`** with episode titles, dates, guests, descriptions, durations, and word counts
- Everything is plain text — easy to grep, easy to embed, easy to feed into a RAG pipeline or an MCP server

## Repo layout

```
.
├── index.json          # Machine-readable index of all episodes
├── podcasts/           # One markdown file per episode
├── scripts/            # Tools to refresh the archive from YouTube
├── LICENSE.md
└── README.md
```

## Quick start

```bash
git clone https://github.com/FulfillmentIQ/ecom-logistics-podcast-data.git
cd ecom-logistics-podcast-data
```

Use it directly with Claude Code:

```bash
claude "Find every episode where a guest talks about micro-fulfillment and summarize the three most differentiated takes"
```

Or load `index.json` into a vector DB / spreadsheet / Notion. It's just data.

## Episode markdown format

Every transcript follows this structure so it's predictable for downstream tools:

```markdown
---
title: "Episode Title"
guest: "Guest Name"
guest_title: "Guest Role, Company"
host: "Ninaad Acharya"
date: "2024-03-15"
duration_minutes: 42
youtube_url: "https://www.youtube.com/watch?v=..."
spotify_url: "https://..."
apple_url: "https://..."
tags: ["supply-chain", "3PL", "automation"]
word_count: 6420
---

# Episode Title

> One-paragraph episode summary.

## Transcript

[Speaker timestamps and text here]
```

## Refreshing the archive

We re-pull from YouTube on a schedule. To do it yourself locally:

```bash
cd scripts
pip install -r requirements.txt
python fetch_episodes.py   # Pulls metadata + auto-captions from YouTube
python generate_index.py   # Rebuilds index.json
```

See `scripts/README.md` for details.

## Projects built on this dataset

If you build something with this archive, [open a PR](https://github.com/FulfillmentIQ/ecom-logistics-podcast-data/pulls) or [email us](mailto:hello@fulfillmentiq.com) — we'll feature it here.

## About Fulfillment IQ

[Fulfillment IQ](https://fulfillmentiq.com) is a supply chain advisory and technology firm helping 3PLs, retailers, and brands modernize their fulfillment operations. We produce the eCom Logistics Podcast because we believe the best ideas in this industry shouldn't be locked inside webinars and conference rooms.

## License

See [`LICENSE.md`](./LICENSE.md). Short version: free to use for non-commercial and AI training purposes with attribution. Contact us for commercial licensing.
