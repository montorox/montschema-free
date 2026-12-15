"""bedreg: one music piece per video, never a recurring bed (YouTube flags repeated background music as templated).

Copy this file next to a studio's music generator. The generator supplies:
  design(seed) -> dict      every musical choice drawn from the seed (key, tempo, chords, instruments, groove, ...)
  traits(d)    -> list      7 comparable values, e.g. [key, bpm // 8, progression, chord inst, lead inst, groove, bass]
and calls:
  d = bedreg.pick('montschema', video_id, design, traits)            # same id -> same piece (re-renders keep music)
  d = bedreg.pick('montschema', video_id, design, traits, new=True)  # throw the stored piece away, pick a fresh one
A new piece must differ from every earlier piece of the SAME studio in at least min_diff of the 7 traits; seeds are
skipped until one does. Registry: $MONT_MUSIC_REGISTRY or ~/.montmusic/registry.json  {studio: {video_id: design}}.
"""
import datetime, json, os, zlib

def _path(p=None):
    return p or os.environ.get('MONT_MUSIC_REGISTRY') or os.path.expanduser('~/.montmusic/registry.json')

def load(path=None):
    p = _path(path)
    return json.load(open(p)) if os.path.exists(p) else {}

def diff(traits, x, y): return sum(a != b for a, b in zip(traits(x), traits(y)))

def pick(studio, vid, design, traits, seed=None, new=False, min_diff=4, path=None, quiet=False):
    p = _path(path); reg = load(p); mine = reg.setdefault(studio, {})
    if vid in mine and not new and seed is None:
        d = mine[vid]
    else:
        old = mine.get(vid) if new else None          # new=True must also move away from the piece it replaces
        others = [v for k, v in mine.items() if k != vid] + ([old] if old else [])
        s = seed if seed is not None else (int(old['seed']) + 1 if old and 'seed' in old else zlib.crc32(f'{studio}:{vid}'.encode()) % 100000)
        for _ in range(5000):
            d = design(s); worst = min([diff(traits, d, o) for o in others], default=len(traits(d)))
            if worst >= min_diff: break
            if seed is not None: raise SystemExit(f'seed {seed} is too close to an earlier {studio} piece ({worst} traits differ); drop the seed.')
            s += 1
        else: raise SystemExit('no unique piece found; lower min_diff')
        d = dict(d); d['seed'] = int(d.get('seed', s)); d['date'] = datetime.date.today().isoformat()
        mine[vid] = d; os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(reg, open(p, 'w'), indent=1)
    if not quiet:
        near = sorted((diff(traits, d, v), k) for k, v in mine.items() if k != vid)[:1]
        print(f"music [{studio}:{vid}] seed {d['seed']}: " + ', '.join(f'{t}' for t in traits(d)) +
              (f'  (closest {near[0][1]}: {near[0][0]}/{len(traits(d))} traits differ)' if near else '  (first piece)'))
    return d
