---
name: montschema
description: Make a clean "schema" explainer for AI and technical topics (MontSchema Free), as a 16:9 film of any length, in a calm cream-and-red look. Serif word chips that light red as they are spoken, red step discs, dark pills, curved attention arcs with travelling dots, score bars and count-ups, note cards and real logos in white pills, on cream dot-grid, circuit-trace, charcoal and red backgrounds, joined by soft dissolves. Every beat lands on a word of the voice-over. Code only (Remotion), no image or video generator, no account. Use when the user says MontSchema, or asks for an AI or tech explainer with word chips, arcs and bars on cream paper.
---

# MontSchema

A finished explainer film in the MontSchema look: a calm cream canvas where the narration's key words appear as serif chips, light up red as they are spoken, and get connected, scored, counted and moved, so a viewer with the sound off can still follow the idea. Remotion (React) renders every frame as a pure function of time; beats are placed on word times from the user's voice-over.

**MontSchema Free** makes 16:9 films of any length. 9:16 Shorts in the split layout with captions, the user on camera (their own filmed takes in windows), real photos and drawn portraits with licence credits, whip and dip transitions, a new music piece for every video, the end card, the edge check and the script-writing guide are in MontSchema Pro, in Chris Ife Studio Premium: https://dub.sh/chrisifestudio. If the user asks for one of those, say so plainly and make the best film you can instead.

`<skill>` = the folder holding this file. **Studio** = `$MONTSCHEMA_HOME`, else `~/MontSchemaStudio`. First run: `bash <skill>/setup.sh` (installs Remotion and the Python tools into the studio).

**Looking at frames.** Open the contact sheets and look at them (Read the JPEG). Passing tsc is never enough.

## Read first (every video)
1. `references/style.md`: the look: tokens, components, motion, transitions, pace, sync rules. Non-negotiable numbers.
2. `references/api.md`: the engine: scenes, camera, cues, every component.
3. `examples/keyboard-guess/`: a 40-second film that uses most of the kit. Copy its patterns, not its content.

## Pipeline
1. **Topic + script.** Research with sources; full dates with the year; flag any wrong or unverified line before the voice-over. Write for the eye: one running example the film keeps returning to, each idea a visible operation on it (light it, connect it, score it, count it), about 150 words a minute. Every video gets its own structure; never fill in a fixed list of sections.
2. **Episode folder**: in the studio `python3 tools/newep.py <slug>` → `src/episodes/<slug>/Film.tsx`; data in `public/<slug>/`.
3. **Voice-over** → `public/<slug>/audio/vo.wav` (the user records it or uses any AI voice; convert with ffmpeg). Words: `.venv/bin/python tools/words.py public/<slug>/audio/vo.wav --script public/<slug>/script.txt --out public/<slug>/audio/words.json`. Read every DIFF it prints (a skipped line, a screen note read aloud); fix before building.
4. **Beat plan** (`src/episodes/<slug>/beats.md`): one row per visual beat: trigger phrase → what appears or changes → component. Aim at the pace in style.md: something new every ~1.5 s, a scene reset every ~13-14 s, a background change every 15-25 s, one visual gag every 60-90 s that the narration never mentions.
5. **Logos**: `.venv/bin/python tools/source.py logo <name>` (Simple Icons) → `LogoPill`. Draw everything else in code (SVG in the palette, flat, ink outlines).
6. **Build scenes** in `Film.tsx` with `at('phrase')` cues only (never guessed seconds). Type-check: `npx tsc --noEmit -p .`.
7. **Look at it**: `node tools/stills.mjs <CompositionId> <outDir> <sec> <sec> ...` → a labelled contact sheet. Check scale (chips ~64-100 px in a row spanning ~80% of the width), overlaps and timing (an entrance lands 0-0.3 s before its word).
8. **Sound**: `.venv/bin/python tools/mix.py --voice public/<slug>/audio/vo.wav --out public/<slug>/audio/mix.wav --id <slug> --mood curious|documentary|warm|tense|upbeat` → a music bed under the voice (20+ dB below it), -14 LUFS.
9. **Pace**: render, then `.venv/bin/python tools/pacecheck.py out.mp4`: any stretch where the picture stays still for more than 2.5 s gets a new beat.
10. **Render** in the background with a log: `npx remotion render src/index.ts <Id> out.mp4 --concurrency=4 > render.log 2>&1`. A 0-byte or tiny mp4 means it failed: read the log.
11. **Deliver**: the mp4 and a description with one-line sources. Delete scratch renders.

## Long films
- Split a film of 5+ minutes at its chapter turns into `partA.tsx`, `partB.tsx` ..., each `export const partX = (): SceneDef[]` with its cues computed inside the function, plus a shared `kit.tsx`. Search cues from the part's start (`at(p, PART_START)`), or a phrase said earlier matches first.
- `stills.mjs` makes one bundle per call; Remotion copies `public/` into a temp folder for it. Keep `public/` to what the render reads.
- Render long films in silent chunks (`--frames=a-b --muted`), join them with `ffmpeg -f concat -c copy`, then add `mix.wav` once: a failed chunk re-renders alone.

## Hard rules
- **Every beat lands on its word**: entrances 0-0.3 s BEFORE the word; labels 0.3-0.5 s after; count-ups finish ON the spoken number; scene changes start 0.3-0.6 s before the new section's first keyword.
- **Keywords on screen, never captions.** 1-3 word labels.
- **Entrances land, they don't bounce**: `pop()` + `landScale/landOp` (arrive ~1.35x, settle in 2-4 frames). `spring()` only for small badges.
- **Camera mostly still**; recompose by moving and scaling elements. Zooms only for reveals.
- **One running example** per film that the visuals keep returning to, with a callback at the end.
- **Humour is visual**: a gag every 60-90 s that the narration never mentions.
- **Never show money for a non-money cost**: a number on screen must be the thing the line talks about.
- **Logos only to talk about the brand**, never to suggest it endorses the video.
