# Engine API (studio `src/engine/`)

All times are film seconds (clip-relative). World coordinates: 1920x1080; the camera maps world → frame.

## Timing — cues.ts
```ts
const { at, end, find } = makeCues(words as Word[], offset = 0);
at('phrase', after = 0, lead = 0.08)   // start of the first match at/after `after`, minus lead
end('phrase', after)                   // end of its last word
```
Matching is on joined letters ("75%" finds "75" + "%", "didn't" finds "didn" + "'t"). Use `after` to pick a later repeat: `at('the decoder', at('The other half'))`. Throws if missing: fix the phrase, never guess seconds.

## Scenes and camera — Stage.tsx
```ts
type SceneDef = { id; t0; t1; bg: 'cream'|'charcoal'|'burgundy'|'red'; cam: Key[]; inFx?: 'whip'|'dip'|'dissolve'|'cut'|'zoom';
                  dots?: 0|1; traces?: 0|1; seed?; render: (t, cam) => ({ svg?, html? }) };
<Scenes scenes={[...]} />
```
- `cam` keys: `[time, x, y, zoom, moveDur?]` — (x, y) is the world point at frame centre. Hold still; move only to reframe.
- `inFx` is how THIS scene comes in: dissolve (default), cut or zoom. (whip and dip are in MontSchema Pro; in Free they play as dissolves.)
- Cream scenes alternate dot grid (`dots: 1`) and circuit traces (`dots: 0, traces: 1`).
- `render` returns an svg layer (arcs, curves, axes) and an html layer (chips, cards, pills), both under the camera.

## Animation — anim.ts
`useT()`, `prog(t, t0, d)`, `pop(t, t0, d=0.13)` + `landScale(p, from=1.35)` + `landOp(p)` (default entrance), `spring` (badges only), `soft(t, t0, 0.18)` (card fade), `vis(t, t0, t1, fadeIn, fadeOut)`, `kf(t, keys)` (keyframed values), `countUp(t, t0, d, to, from)`, `typed(t, t0, text, cps=28)`, easing `outCubic/outQuint/inOutCubic/outBack`, `lerp`, `clamp`, `rnd(seed)`.

## Components — elements.tsx
| component | use |
|---|---|
| `layoutChips(words, size, cx, y, align?, gap?)` → boxes; `<ChipRow words boxes size state={(i,t)=>ChipState}>` | sentence rows; `ChipState {show, red, ghost, read, pulse, text}` |
| `<Chip box text size st>` | single chip |
| `<Badge x y letter color s size outline?>` | Q/K/V squares (red Q, dark K, outlined white V) |
| `<StepDisc x y n t0 t1? r? label? labelT?>` | red step disc + italic red label |
| `<Label x y text t0 size color anchor italic type cps>` | typed italic concept word or plain serif label |
| `<Big x y text t0 t1 size color anchor>` | heavy sans year / number |
| `<DarkPill x y text t0 t1 size w h color>` | Transformer / RNN / softmax boxes |
| `<NoteCard x y w h lines t0 textT size ghost>` | white note card |
| `<Capsule x y w text t0 size>` | red question capsule (typed) |
| `<Postcard x y w src label t0 t1 rot>` | treated photo as a printed postcard |
| `<Sticker x y w src t0 t1 edge rot from>` | portrait / engraved object with white edge |
| `<LogoPill x y logo name t0 t1 size>` | real logo in a white pill |
| `<Arc x1 x2 y h t0 width color dots drawDur>` | attention arc with travelling dots |
| `<Curve d t0 color width dur dash>` | any drawn path |
| `<VBar x y h w color label>` | score bar |
Build new drawn props (books, layer slabs, paper, a magnifier) per script the same way (SVG + the palette), keep them flat with ink outlines.

## Backgrounds — Background.tsx
`cream` (dots or traces), `charcoal` (#151719 + burgundy glow), `burgundy`, `red` (red dots). Dots are screen-space.

## Tools (studio `tools/`)
`newep.py` scaffold · `words.py` word times · `source.py logo` real logos · `mix.py` music + loudness · `pacecheck.py` still-frame check · `stills.mjs` contact sheets.
