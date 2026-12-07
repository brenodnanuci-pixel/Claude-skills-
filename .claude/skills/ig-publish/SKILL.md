---
name: ig-publish
description: >-
  Publish an approved Reel to the user's Instagram through the Instagram Graph
  API, only after the user explicitly approves that exact video and caption.
  Use when the user says "posta", "publica", "pode subir", "aprovado", or
  approves a Reel that is ready, or asks how to set up publishing.
---

# ig-publish

The only skill in this pack that changes anything outside the conversation. A
post is public the moment it goes out, so it runs only on the user's explicit
approval of the final video and caption.

## Before publishing

1. You need a video file (MP4 or MOV, H.264, 9:16, 3 s to 15 min, under
   300 MB) and the caption already run through `/ig-caption` and `/ig-human`.
2. Save the caption to `~/.claude/instagram/caption.txt`.
3. Dry run, which checks the token, the file and the 24 h quota, and posts nothing:

   ```bash
   python3 .claude/skills/ig-publish/publish.py <video> --caption-file ~/.claude/instagram/caption.txt
   ```

4. Show the user the video path, the full caption and the quota, and ask:
   "Posso publicar este Reel agora?" Wait for a clear yes in their own message.
   A yes for an earlier draft, a plan or a different caption does not count.
   If they change anything, show it again and ask again.

## Publishing

Only after that yes, run the same command with `--confirm`. It creates the
container, uploads the file, waits for Instagram to process it, publishes,
prints the link and appends it to `~/.claude/instagram/log.md`. Give the user
the link. Optional: `--thumb-offset <ms>` picks the cover frame, `--cover-url`
uses a public image.

Run it once. If it fails, show the error and do not retry without asking: a
retry after a failure late in the run can post the Reel twice.

## If it is not set up

When the script says `IG_USER_ID` or `IG_ACCESS_TOKEN` is missing, point the
user to `setup.md` in this folder. Never ask for the token in the chat; the
user writes it to `~/.claude/instagram/.env` themselves.
