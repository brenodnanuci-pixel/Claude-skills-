# claude-skills

Claude Code skills, kept in `.claude/skills/` so they load automatically in any
Claude Code session (cloud, desktop or mobile) opened with this repository.

| Skill | What it does | Source | License |
|---|---|---|---|
| `seecut` | Turns a talking-head rough cut into a motion-graphics short (Chinese instructions) | [YeJe-cpu/SeeCut](https://github.com/YeJe-cpu/SeeCut) | PolyForm Noncommercial 1.0.0 |
| `shorts` | Extracts vertical short clips from long videos, with animated captions | [AgriciDaniel/claude-shorts](https://github.com/AgriciDaniel/claude-shorts) | MIT |
| `openverse-sfx` | Searches Openverse/Freesound for free sound effects with attribution | [oeaf/openverse-sfx](https://github.com/oeaf/openverse-sfx) | MIT |

Each skill keeps its original license file in its folder. `seecut` is licensed
for **noncommercial use only**.

## Changes from the originals

- `openverse-sfx/SKILL.md`: added the YAML header (`name`, `description`) that
  Claude Code needs to list the skill.
- `shorts`: `setup.sh` and `requirements.txt` copied into the skill folder.
- `shorts/SKILL.md`: also looks for the skill inside this repository, and runs
  the render from the `remotion` folder so Remotion finds its cached browser.
- `shorts/requirements.txt`: pins `av<16` and `mediapipe<0.10.30` (newer
  versions break transcription and face reframing). Use Python 3.12.

## Dependencies (not installed by Claude Code)

- **shorts:** in Claude Code cloud sessions, the `claude-skills` environment's
  setup script installs everything. Elsewhere: create `~/.shorts-skill` with
  Python 3.12, `pip install -r .claude/skills/shorts/requirements.txt`, then
  `npm install` and `npx remotion browser ensure` in `.claude/skills/shorts/remotion`.
  Needs ffmpeg and jq. PyTorch is optional (only used to detect a GPU).
- **seecut:** ffmpeg, Node ≥ 22, `faster-whisper`, `hyperframes` via npx, and the
  agy (Antigravity) CLI logged in.
- **openverse-sfx:** network access to `api.openverse.org` and `cdn.freesound.org`.
