# claude-skills

Claude Code skills, kept in `.claude/skills/` so they load automatically in any
Claude Code session (cloud, desktop or mobile) opened with this repository.

| Skill | What it does | Source | License |
|---|---|---|---|
| `seecut` | Turns a talking-head rough cut into a motion-graphics short (Chinese instructions) | [YeJe-cpu/SeeCut](https://github.com/YeJe-cpu/SeeCut) | PolyForm Noncommercial 1.0.0 |
| `shorts` | Extracts vertical short clips from long videos, with animated captions | [AgriciDaniel/claude-shorts](https://github.com/AgriciDaniel/claude-shorts) | MIT |
| `openverse-sfx` | Searches Openverse/Freesound for free sound effects with attribution | [oeaf/openverse-sfx](https://github.com/oeaf/openverse-sfx) | MIT |
| `ponytail` (+ `ponytail-review`, `-audit`, `-debt`, `-gain`, `-help`) | "Lazy senior dev" mode: smallest change that solves the task; reviews and audits for over-engineering. Skills only, without the plugin's hooks | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | MIT |
| `ig-reel`, `ig-viral`, `ig-caption`, `ig-carousel`, `ig-story`, `ig-profile`, `ig-plan`, `ig-human`, `ig-comment`, `ig-reply`, `ig-dm`, `ig-repurpose`, `ig-audit` | Instagram agent: Reel scripts with scored hooks and beat sheets, niche research, captions, carousels, stories, profile score, weekly plan, comments/replies/DMs, repurposing, audits, and a humanizer. Writes only, never posts | [Jakeschincariol/instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) | MIT |

## Agents

- `instagram` (`.claude/agents/instagram.md`): one agent that routes every
  Instagram request to the right `ig-*` skill, chains them (viral → plan →
  reel/carousel → caption), and runs every text through `ig-human`. Posts a
  Reel only through `ig-publish`, after the user approves it. Start a session as this agent with
  `claude --agent instagram`, or ask Claude to "use the instagram agent".
- `seo-vila-lorenzi` (`.claude/agents/seo-vila-lorenzi.md`): SEO, website and
  Google Business Profile agent for Vila Lorenzi. Publishes only after the user approves it.

Each skill keeps its original license file in its folder. `seecut` is licensed
for **noncommercial use only**.

## Changes from the originals

- `openverse-sfx/SKILL.md`: added the YAML header (`name`, `description`) that
  Claude Code needs to list the skill.
- `shorts`: `setup.sh` and `requirements.txt` copied into the skill folder.
- `shorts/SKILL.md`: also looks for the skill inside this repository, and runs
  the render from the `remotion` folder so Remotion finds its cached browser.
- `seecut/scripts` (`agy_judge.py`, `agy_read.sh`, `preflight.sh`): agy model
  `gemini-3.8-flash-high` no longer exists; now `--model gemini-4-hydrogen --effort high`.
- `shorts/requirements.txt`: pins `av<16` and `mediapipe<0.10.30` (newer
  versions break transcription and face reframing). Use Python 3.12.

- `ig-*`: each folder gets a copy of the repo's `LICENSE`; the voice profile
  template (`templates/voice.md`) is at `ig-reel/voice-template.md`. Only the
  skills were copied, not the plugin manifest. `ig-human/slop.json`: the
  hashtag-wall fix text said LinkedIn (left over from the sibling repo).
- `ig-*` **Brazilian Portuguese**: the five tools detect Portuguese and use
  Portuguese word lists (hook scorer, beat sheet, caption asks, slop lexicon and
  structural tells in `slop.json` marked `"lang": "pt"`, and a `match_pt`
  pattern for each of the 26 formulas in `hooks.json`). English output is
  unchanged, except that the humanizer no longer leaves a stray "!" or "And" on
  a line whose clauses it deleted, and a weak opener such as "so" no longer
  matches words that start with it ("someone"). The Portuguese lists are
  translations and have not been measured on real Portuguese hooks.
- `ig-viral`: `swipe.py` reports in Portuguese when most hooks are, reads counts
  as Instagram shows them ("12,5 mil", "1,2 mi", "12.5K", "412.000"; before,
  "12.5K" became 125) and accepts a Portuguese header. New `ytshorts.py` turns
  YouTube Shorts listings and original-language captions (`pt-orig`) into
  rows for `swipe.py`. `hooks.json` has a Portuguese name (`name_pt`) per formula.

## Dependencies (not installed by Claude Code)

- **shorts:** in Claude Code cloud sessions, the `claude-skills` environment's
  setup script installs everything. Elsewhere: create `~/.shorts-skill` with
  Python 3.12, `pip install -r .claude/skills/shorts/requirements.txt`, then
  `npm install` and `npx remotion browser ensure` in `.claude/skills/shorts/remotion`.
  Needs ffmpeg and jq. PyTorch is optional (only used to detect a GPU).
- **seecut:** in cloud sessions the `claude-skills` environment installs zsh,
  faster-whisper, playwright-core, the agy CLI and HyperFrames, and sets
  `JIANJI_CHROME`. agy authenticates with `GEMINI_API_KEY` (set in the
  environment's variables; host `generativelanguage.googleapis.com` allowed). The
  models available with an API key may differ from `gemini-4-hydrogen`: check
  with `agy -p "OK" --model x` (the error lists valid models) and update
  `agy_judge.py`, `agy_read.sh` and `preflight.sh`. Without a key, run `agy`
  once, choose Google OAuth, open the link and paste the code back.
- **openverse-sfx:** network access to `api.openverse.org` and `cdn.freesound.org`.
- **ig-publish** (written for this repo): publishes an approved Reel through
  the Instagram Graph API (Facebook Login, resumable upload). Needs a
  Professional account linked to a Facebook Page and `IG_USER_ID` /
  `IG_ACCESS_TOKEN` in `~/.claude/instagram/.env`; see
  `.claude/skills/ig-publish/setup.md`. Network access to `graph.facebook.com`
  and `rupload.facebook.com`.
- **ig-\*:** Python 3 only, no packages, no network. The skills read and write
  `~/.claude/instagram/` (`voice.md`, `swipe.md`, `log.md`); in cloud sessions
  that folder is lost when the container is reclaimed, so keep `voice.md`
  somewhere durable and paste it back. `ig-viral` needs a browser tool for
  Instagram, and `pip install yt-dlp` plus access to `www.youtube.com` for the
  YouTube Shorts path. From a cloud session YouTube sometimes asks to confirm
  you are not a bot; then run those commands on your own computer.
