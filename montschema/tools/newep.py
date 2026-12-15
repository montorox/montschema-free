#!/usr/bin/env python3
"""Make an episode folder and register its compositions.
  newep.py <slug>        (run in the studio)
Project data lives in public/<slug>/ (P for words.py, host.py, mix.py): audio/vo.wav, audio/words.json, script.txt, art/.
Code: src/episodes/<slug>/Film.tsx. The composition is added to src/Root.tsx (1920x1080);
its duration comes from words.json, so re-running words.py is enough. 9:16 Shorts are in MontSchema Pro."""
import json, os, re, sys
slug = sys.argv[1]; short = False
if not re.fullmatch(r'[a-z0-9-]+', slug): sys.exit('slug: lowercase letters, digits and dashes')
E = f'src/episodes/{slug}'; os.makedirs(E, exist_ok=True)
def proj(P):
    for d in ('art', 'audio'): os.makedirs(f'{P}/{d}', exist_ok=True)
    if not os.path.exists(f'{P}/audio/words.json'): json.dump([{'w': 'placeholder', 's': 0, 'e': 1}], open(f'{P}/audio/words.json', 'w'))
proj(f'public/{slug}')
cid = ''.join(p.capitalize() for p in slug.split('-'))
FILM = f'''// {slug}: the film. Every beat sits on a spoken word: at('phrase') = start of that phrase (minus a 0.08 s lead).
import React from 'react';
import {{ AbsoluteFill, Audio, staticFile }} from 'remotion';
import {{ Scenes, SceneDef }} from '../../engine/Stage';
import {{ makeCues, Word }} from '../../engine/cues';
import words from '../../../public/{slug}/audio/words.json';

const {{ at }} = makeCues(words as Word[]);
const VO_END = (words as Word[]).slice(-1)[0].e;
export const DUR = VO_END + 2.5;   // + a short music tail (mix.py --tail 2.5)

const scenes: SceneDef[] = [
  // {{ id: 'open', t0: 0, t1: at('...'), bg: 'cream', dots: 1, cam: [[0, 960, 540, 1]], render: (t) => ({{ html: <>...</> }}) }},
];

export const Film: React.FC = () => (
  <AbsoluteFill>
    <Scenes scenes={{scenes}} />
    <Audio src={{staticFile('{slug}/audio/mix.wav')}} />
  </AbsoluteFill>
);
'''
if not os.path.exists(f'{E}/Film.tsx'): open(f'{E}/Film.tsx', 'w').write(FILM)
R = open('src/Root.tsx').read(); add = []
if f"./episodes/{slug}/Film'" not in R:
    R = R.replace("loadFonts();", f"import {{ Film as {cid}Film, DUR as {cid}DUR }} from './episodes/{slug}/Film';\nloadFonts();")
    add.append(f'    <Composition id="{cid}" component={{{cid}Film}} durationInFrames={{Math.round({cid}DUR * 30)}} fps={{30}} width={{1920}} height={{1080}} />')
if add:
    i = R.rindex('  </>'); R = R[:i] + '\n'.join(add) + '\n' + R[i:]
open('src/Root.tsx', 'w').write(R)
print(f'episode {slug}: {E}/Film.tsx' + (f', {E}/short/Short.tsx' if short else '') + f'; voice-over -> public/{slug}/audio/vo.wav, art -> public/{slug}/art/; composition id {cid}')
