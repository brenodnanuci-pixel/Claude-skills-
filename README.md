# claude-skills

Claude Code skills, kept in `.claude/skills/` so they load automatically in any
Claude Code session (cloud, desktop or mobile) opened with this repository.

| Skill | What it does | Source | License |
|---|---|---|---|
| `seecut` | Turns a talking-head rough cut into a motion-graphics short (Chinese instructions) | [YeJe-cpu/SeeCut](https://github.com/YeJe-cpu/SeeCut) | PolyForm Noncommercial 1.0.0 |
| `shorts` | Extracts vertical short clips from long videos, with animated captions | [AgriciDaniel/claude-shorts](https://github.com/AgriciDaniel/claude-shorts) | MIT |
| `openverse-sfx` | Searches Openverse/Freesound for free sound effects with attribution | [oeaf/openverse-sfx](https://github.com/oeaf/openverse-sfx) | MIT |
| `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling`, `figma`, `slideshow`, `remotion-to-hyperframes` | HyperFrames: write a video as HTML and render it to MP4 locally (reels, explainers, captions, motion graphics) | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) (skills v0.10.4) | Apache 2.0 |

Each skill keeps its original license file in its folder. `seecut` is licensed
for **noncommercial use only**.

## Changes from the originals

- `openverse-sfx/SKILL.md`: added the YAML header (`name`, `description`) that
  Claude Code needs to list the skill.
- `shorts`: `setup.sh` and `requirements.txt` copied into the skill folder.

## Dependencies (not installed by Claude Code)

- **shorts:** run `bash .claude/skills/shorts/setup.sh` (Python venv with
  PyTorch, faster-whisper, mediapipe, opencv; `npm install` for Remotion; needs
  ffmpeg and jq).
- **seecut:** ffmpeg, Node ≥ 22, `faster-whisper`, `hyperframes` via npx, and the
  agy (Antigravity) CLI logged in.
- **hyperframes:** Node ≥ 22, FFmpeg and Chrome. Run the CLI as
  `node .claude/skills/hyperframes/scripts/plugin-cli.mjs <command>` from the
  project folder; `doctor` checks the machine.
- **openverse-sfx:** network access to `api.openverse.org` and `cdn.freesound.org`.

## Reels

`reels/primeiro-reel/` is a first 15-second 1080×1920 reel made with the
HyperFrames skills (hook, three topics, comment CTA). Edit the text in
`compositions/*.html`, then from that folder run `check` and
`render -q delivery`. The MP4 is in `renders/`.
