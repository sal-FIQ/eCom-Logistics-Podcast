# Scripts

Tools to fetch episodes from YouTube and rebuild the index.

## Setup (one-time)

You need Python 3.10 or newer.

```bash
cd scripts
python -m venv .venv
source .venv/bin/activate   # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Fetch all episodes (first run)

```bash
python fetch_episodes.py
```

This will:
1. Enumerate every video on the `@ecomlogisticspod` YouTube channel
2. For each one, pull metadata (title, date, duration, description) and auto-generated captions
3. Write one markdown file per episode to `../podcasts/`

It will take ~5–10 minutes the first time depending on how many episodes exist. YouTube rate-limits aggressive scrapers, so the script is intentionally not parallelized.

## Refresh weekly (incremental)

```bash
python fetch_episodes.py --since 2025-01-01
```

By default, existing files are not overwritten. Use `--force` to refresh them.

## Rebuild the index

After any fetch run:

```bash
python generate_index.py
```

This scans every markdown file under `../podcasts/`, reads the YAML frontmatter, and writes a fresh `../index.json`.

## Manual cleanup tips

YouTube auto-captions are noisy. After the first fetch, plan to do one manual pass per episode to:

- **Fix the guest name** in frontmatter (the regex guesses, but is wrong ~30% of the time)
- **Add `guest_title`** (the script can't infer this — pull it from the episode description or YouTube card)
- **Add `tags`** (the script imports YouTube's tags, but they're often empty or generic; consider adding semantic tags like `micro-fulfillment`, `wms`, `ai-in-warehouses`)
- **Add `spotify_url`** and `apple_url` (these aren't on YouTube; pull from the respective platforms)

You can probably automate ~80% of this with an LLM pass — see the optional `enrich_metadata.py` idea in the parent README.

## Known limitations

- **Captions can be missing.** If a video has captions disabled, `has_transcript: false` will be set and the transcript section will be a placeholder. You'd need to use a paid transcription service (Whisper API, AssemblyAI, Deepgram) to fill those in.
- **Title-based guest inference is imperfect.** Best-effort regex looks for "with X", "featuring X", "ft. X". Manual review recommended.
- **Auto-captions have errors.** Brand names, technical terms, and acronyms are frequently mis-transcribed. Lenny's published transcripts are professionally cleaned — yours will look rougher unless you invest in a cleanup pass.

## GitHub Actions

See `../.github/workflows/refresh.yml` — runs the fetch + index scripts on a weekly schedule and opens a PR if anything changed.
