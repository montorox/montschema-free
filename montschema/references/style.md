# MontSchema look (1080p30)

Engine values in parentheses.

## Palette (theme.ts `C`)
| role | hex |
|---|---|
| cream bg | #F2F3EC (C.cream), grain ±3 |
| cream dots | #ADADA6, ~8 px dots, 47.5 px pitch, SCREEN-space (never zooms) |
| circuit traces on cream | very low contrast grey, clusters at edges, calm centre |
| brand red | #B8232C (chips #BF232E; C.red #B8232F), hot red on dark #FC4042 |
| charcoal bg | #151719 + burgundy radial glow #2F1A1F behind the focal object |
| red bg | #B8232C + lighter red dots #D8434D/#E7555F |
| UI charcoal (pills, K squares, matrix) | #282A2A, cells #3C3E40 |
| chip white | #FCFEFB, outline ink #151616 3-4 px, white sticker halo, soft shadow |
| read/inactive chip | fill #DADFE0, grey text |
| grey bars | #BEC5C6 |
Only red is a hue. Green once (the correct answer), yellow once (warning). Red = focus/new/correct/hero; grey = past/other; dark = "the machine"/big reveal; red background = dates/history.

## Type
- **Instrument Serif** (condensed high-contrast): chips, sentences, names, card text, title stacks.
- **Instrument Serif italic, red**: every concept word (token, attention, softmax, value...), typed at 25-30 cps, finishing on the spoken word; big italic numerals (12, 2, 96).
- **Inter Tight 800**: years (2017), counters, pill labels (Transformer, RNN, MLP), chart labels, Q/K/V. On red: cream with drop shadow, slightly rotated.
- **JetBrains Mono**: Short captions, kickers, credits, tiny overlines.

## Components (elements.tsx; see api.md)
Token chip row (spans ~80% width, chips 40-100 px depending on count; red = focus, grey = read, ghost = not yet spoken), ID chips, Q/K/V squares stacked under chips, step disc (red, white ring, top-left) + italic red label, question capsule (red, typed) tied by a curve, note card (white, outline, 2 lines), dark pill/tag (Transformer, RNN speech tag, softmax box), arcs (red 6-8 px strong, grey 2-3 px weak, height grows with span, dots travel), score bars + percentages, embedding plot (wobbly axes, live coordinates), layer stack (dark slabs with white cells, active = red), paper card (tilted 3-5°), postcard (B/W print, white border, handwritten caption, -8°), logo pill (white, real logo, ±3°), stickers (engraved sepia + ONE red part, white die-cut edge), portraits (inked, cropped flat at the bottom), red X stamp, recap tiles.

## Motion (anim.ts)
| motion | spec |
|---|---|
| entrance (default) | arrive 1.15-1.6x and 60-80% opacity, settle to 1.0 in 2-4 frames, strong ease-out, NO overshoot (`pop` + `landScale/landOp`) |
| springy badge | only small badges (`spring`) |
| card | fade + scale 0.85→1 in 4-6 frames (`soft`) |
| stagger | chips 0.10-0.13 s, Q squares 0.05-0.07 s, icons 0.08 s |
| type-on | 25-30 cps, no cursor |
| highlight | white → red in 0-2 frames; groups fade to grey over ~6 frames |
| arcs | draw 0.3-0.5 s source→target, dots ~1 arc / 0.6 s |
| count-up | ease-out, lands on the spoken number |
| reframe | titles shrink+move in 0.33 s; rows slide 0.3 s |
| strike / X | strike draws L→R 0.25 s; X stamps in |

## Transitions (Stage.tsx `inFx`; whip and dip are MontSchema Pro)
- `whip`: new scene from the right, strong horizontal motion blur, 0.27-0.43 s (0.36). Inside a topic, same background family.
- `dip`: 0.17-0.3 s (0.24) dissolve into a new background colour: red for history beats, charcoal for big reveals, back to cream after.
- `dissolve`: 0.33-0.5 s (0.42) S-curve, old content blurs out under the new.
- `cut`: only into a full-frame illustration.
- Camera: nearly static (0-3 px/s). Zoom only for reveals (logo ring pull-out, push-in on an illustration).

## Pace (a 12-minute film)
- ~157 wpm; a new element every 1-2 s (median gap 1.47 s); a medium change every ~2.6 s, a big one every ~8.7 s.
- ~45 compositions; background family changes every 15-25 s; dark/red interstitials are 3-10 s punctuation beats (one big word or number).
- 3-12 elements on screen, peaks ~50 in a long build (a 78 s continuous build is fine if something is added constantly).
- 47% of frames completely still: calm, not busy.

## Structure traits
Cold open of ~15 s that reaches the subject through pictures before any explanation; one running example (a sentence, a robot, a photo) reused in every section; chaptering by step discs, big italic numerals and coloured interstitials (no chapter cards); a recap of tiles that replay each section's key image; callback to the opening at the end; end card on charcoal with the channel mark, sparks along traces, music only, no call to action.

## Sound
Continuous soft music bed (never silent), voice 15+ dB above, LRA ~2, -14 to -16 LUFS, music-only end card ~7-10 s. SFX rare and soft, only on visible impacts.
