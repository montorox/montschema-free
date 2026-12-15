# MontSchema Free

Make clean AI and tech explainer videos with Claude Code or Codex: your voice-over's key words appear as serif chips on cream dot-grid paper, light up red as you say them, and get connected with arcs, scored with bars and counted up, so the idea is clear even with the sound off. 16:9 films of any length.

Everything is drawn and animated by code on your own computer. No image generator, no video generator, no account to pay for. Use your own voice or any AI voice.

Want 9:16 Shorts with captions, yourself on camera in the video, real photos and drawn portraits with credits, whip transitions, a new music piece for every video and an end card with your channel name? That's MontSchema Pro, in [Chris Ife Studio on Skool](https://dub.sh/chrisifestudio). Stuck, or want to see what others are making? Join us there too.

## What you need

- A Mac or a Windows PC
- Claude Code or Codex
- Node 22 or newer, FFmpeg and uv. Your agent installs them for you and asks first.

## Install

Open Claude Code or Codex and say:

> Read https://github.com/montorox/montschema-free and install the skill for me. Set up anything that's missing.

Click Yes if Windows asks. Restart your agent when it's done.

If anything looks off or a command fails on your computer, tell your agent. It reads the error and fixes it.

## Make your first video

Say this to your agent:

> Use MontSchema. Write a 3-minute explainer about how a spam filter decides. Show me the script first.

Or give it your own topic or script. Then make the voice-over in whichever way you like:

- **Record it:** read the script on your phone or microphone.
- **Use any AI voice tool:** export the audio from it.

Drag the audio file into your agent. It times every word, builds the scenes, shows you a contact sheet, and renders the video.

Want to see one first? Say:

> Use MontSchema. Show me the keyboard example as a contact sheet.

Your videos go in `~/MontSchemaStudio`.

## For AI agents

Install by copying the `montschema` folder from this repository into the skills folder of the agent you are running in: `~/.claude/skills/` for Claude Code, and for Codex `~/.agents/skills/` if it exists, otherwise `~/.codex/skills/`. Check that Node, FFmpeg and uv exist, and ask before installing what's missing. Then run `bash <skills folder>/montschema/setup.sh`. On Windows, run commands in Git Bash. To confirm it works: in `~/MontSchemaStudio` run `python3 tools/newep.py keyboard-guess`, copy `examples/keyboard-guess/Film.tsx` over `src/episodes/keyboard-guess/Film.tsx` and `examples/keyboard-guess/words.json` into `public/keyboard-guess/audio/`, then `node tools/stills.mjs KeyboardGuess /tmp/ms-test 15 28` and open `/tmp/ms-test/sheet.jpg`: red and white word chips and score bars on cream paper. If a command fails on this computer, read the error and fix it, including in the skill's own files, rather than handing it back to the user. Tell the user to restart their agent.

## Licence

MIT. See `LICENSE` and `NOTICE.md`.
