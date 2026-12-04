# Claude Code Wrapped

Your year with Claude Code, as story cards: messages, streaks, peak hours, top tools,
your most-opened file ("song of the year"), your catchphrases, the models you used and your creative personality.
Exports 1080×1920 PNGs ready for TikTok, Reels and Stories.

![Preview](examples/preview.png)

*Preview made with the sample data in `examples/demo.json`.*

Everything runs on your computer: it reads your local Claude Code transcripts
(`~/.claude/projects`) and never uploads anything.

## Use it as a Claude Code skill

```bash
# personal skill (all projects)
git clone https://github.com/OmarGarcia99/claude-code-wrapped ~/.claude/skills/claude-code-wrapped
```

On Windows (PowerShell):

```powershell
git clone https://github.com/OmarGarcia99/claude-code-wrapped "$env:USERPROFILE\.claude\skills\claude-code-wrapped"
```

Then ask Claude Code: **"make my Claude Wrapped"** (or *"hazme mi Wrapped de Claude"*).
Claude computes the stats, writes the story lines in your voice, builds the deck and exports the images.

## Run it by hand

Needs Python 3.9+ and Chrome, Edge or Chromium (for the PNG export).

```bash
python scripts/wrapped_stats.py --name "Ana" --handle "@ana" --lang en --out wrapped/data.json
# optional: edit the narrative fields in wrapped/data.json
python scripts/build.py wrapped/data.json wrapped/index.html
python scripts/export_png.py wrapped/index.html wrapped/tiktok
```

Try it without transcripts:

```bash
python scripts/build.py examples/demo.json demo.html
```

Options for `wrapped_stats.py`: `--since 2026-01-01`, `--until 2026-12-31`, `--lang en|es`, `--projects-dir PATH`.

## The 12 cards

1. Cover · 2. "Your Wrapped is here" · 3. Where it started (your first message) · 4. Messages ·
5. Creative clock · 6. Biggest day · 7. Streak · 8. Top tools · 9. Song of the year (most-opened file) ·
10. Your words · 11. Your team (models, tokens, agents) · 12. Creative personality

## Privacy

Cards 3, 9 and 10 show your first message, file names and frequent words.
Check them (or edit `data.json`) before you post.

Not affiliated with Anthropic or Spotify. MIT license.
