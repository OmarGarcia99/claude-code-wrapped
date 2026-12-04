---
name: claude-code-wrapped
description: Make a "Wrapped"-style year-in-review of the user's own Claude Code usage (messages, streaks, peak hours, top tools, most-opened files, catchphrases, models, a creative personality) as animated story cards, and export them as 1080x1920 PNGs for TikTok, Reels or Stories. Use when the user asks for their Claude Wrapped, Claude Code year in review, usage recap, "my wrapped like Spotify", or story images of their Claude stats.
---

# Claude Code Wrapped

Turns the local Claude Code transcripts in `~/.claude/projects/**/*.jsonl` into a 12-card story deck
(dark liquid-light background, acid-lime type) and exports each card as a 1080x1920 PNG.
Everything runs locally; nothing is uploaded.

## Steps

1. **Ask only what you can't infer** (one short question at most): the name to show, their social handle,
   language (`en` or `es`), and the date range (default: everything; for a year use `--since YYYY-01-01`).

2. **Compute the stats** (reads transcripts, takes ~1 min on large histories):

   ```
   python scripts/wrapped_stats.py --name "Ana" --handle "@ana" --lang es --out wrapped/data.json
   ```

   Options: `--since`, `--until` (ISO dates), `--projects-dir` (default `~/.claude/projects`).

3. **Write the story.** Open `wrapped/data.json` and rewrite the narrative fields so they sound like the user,
   in their language, short and humble-cheeky. Use what you know from this conversation and the stats; never invent numbers.
   - `origin.title` – one line about their first message (e.g. "16 September. A keyboard that wouldn't work.").
   - `origin.quote` – trim their first message to ≤ 110 chars; remove anything private (names, paths, keys, emails).
   - `origin.note` – one sentence on how far they've come since.
   - `best_day.note` – what happened that day, if you can tell from the transcripts of that date.
   - `song_note` – what the most-opened file (`files[0]`) is to them.
   - `clock.title` / `clock.text` – optional override of the night-owl/early-bird line.
   - `personality.title` / `personality.text` – a creative archetype that fits their real work
     (the script's guess is a fallback: conductor, explorer, operator, builder, researcher).
   - `words` – drop names of private people, client names, filler and anything embarrassing; keep ~14–16 words.
   - `catchphrases` – the two verbal tics to roast (e.g. "literally", "osea").
   Show the user the narrative lines before rendering if any of them are personal.

4. **Build the page:**

   ```
   python scripts/build.py wrapped/data.json wrapped/index.html
   ```

   Open `wrapped/index.html` in a browser: tap/click or arrow keys move through the cards.

5. **Export images for TikTok / Reels / Stories** (uses local Chrome, Edge or Chromium headless):

   ```
   python scripts/export_png.py wrapped/index.html wrapped/tiktok
   ```

   Produces `wrapped_01.png … wrapped_12.png` at 1080x1920 with margins that stay clear of TikTok's caption and buttons.
   Look at a couple of the PNGs before handing them over (text overflow, private info).
   A single card can be previewed with `index.html?slide=N`.

## Privacy

The deck shows the user's first message, file names and frequent words. Before they post it,
remind them in one line to check those cards, and scrub anything private from `data.json`.

## Files

- `scripts/wrapped_stats.py` – transcript parser → `data.json`
- `scripts/build.py` – injects `data.json` into `assets/template.html`
- `scripts/export_png.py` – headless-browser PNG export
- `assets/template.html` – the card deck (EN/ES strings, `?slide=N` export mode)
- `examples/demo.json` – sample data to try the template without any transcripts
