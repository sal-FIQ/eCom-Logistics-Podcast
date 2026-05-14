# Setup Guide — From Zero to Repo in ~30 Minutes

A practical, step-by-step guide to get this repo live and populated.

## 1. Create the GitHub repo (5 min)

1. On GitHub, click **New repository**
2. Owner: your `FulfillmentIQ` org (or your personal account first if you want to iterate)
3. Name: `ecom-logistics-podcast-data` (recommended — mirrors Lenny's naming convention)
4. Visibility: **Public**
5. Description: *"Open archive of eCom Logistics Podcast transcripts in AI-friendly markdown."*
6. **Do not** initialize with README, .gitignore, or license — this scaffold already has them

## 2. Push the scaffold (3 min)

```bash
cd ecom-logistics-podcast-data    # the unzipped folder
git init
git add .
git commit -m "Initial scaffold"
git branch -M main
git remote add origin https://github.com/FulfillmentIQ/ecom-logistics-podcast-data.git
git push -u origin main
```

## 3. Run the fetch script locally (10–20 min)

```bash
cd scripts
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python fetch_episodes.py
python generate_index.py
```

This pulls every episode currently on YouTube into `podcasts/` and rebuilds `index.json`.

## 4. Commit the data (2 min)

```bash
cd ..
git add podcasts/ index.json
git commit -m "Add initial podcast archive"
git push
```

## 5. (Optional) Enable the weekly auto-refresh

The GitHub Actions workflow at `.github/workflows/refresh.yml` will:
- Run every Monday at 6:00 UTC
- Pull new episodes
- Open a PR for you to review before merging

Nothing extra to configure — it works out of the box once pushed.

## 6. Launch checklist

Before you publicize the repo:

- [ ] Spot-check 3–5 transcripts for obvious errors (especially guest names and FIQ brand mentions)
- [ ] Replace the example episode (`2025-03-15-example-episode-slug.md`) — it's a placeholder, delete it
- [ ] Update `LICENSE.md` if you want different commercial terms
- [ ] Update the `README.md`:
  - [ ] Replace `FulfillmentIQ/ecom-logistics-podcast-data` URLs if your repo lives elsewhere
  - [ ] Replace `hello@fulfillmentiq.com` with your preferred contact
- [ ] Add a `CITATION.cff` file if you want academic-style attribution (optional)

## 7. Announce it

Where to share, in roughly the order Lenny did:

1. **LinkedIn post** from Ninaad's, Dan's, and Harshida's accounts (highest signal — your existing audience)
2. **A short newsletter / email blast** to your existing list
3. **Twitter/X post** tagging tools like Claude, Cursor, Perplexity — the AI-tools crowd loves new datasets
4. **Hacker News** if (and only if) you're confident the dataset is genuinely useful — HN can be brutal on thin posts
5. **r/LocalLLaMA, r/supplychain** — niche communities where this is genuinely valuable

## 8. What to track

Set up a simple weekly check:
- Repo stars / forks (vanity, but useful baseline)
- Inbound LinkedIn DMs / sales-qualified leads citing the repo (the real KPI)
- Mentions of FIQ in AI tool outputs (try asking Claude / Perplexity / ChatGPT supply-chain questions monthly and see if FIQ surfaces)

## Troubleshooting

**`fetch_episodes.py` finds 0 episodes.**
YouTube occasionally changes its page structure. Update yt-dlp: `pip install --upgrade yt-dlp`.

**Captions are blank or terrible.**
YouTube auto-captions vary in quality. For your top 20 episodes, consider paying for clean transcripts via Rev, Otter, or running Whisper locally on the audio (yt-dlp can extract audio).

**A guest is misidentified.**
Edit the YAML frontmatter manually in the markdown file. Re-run `python generate_index.py` to update the index.
