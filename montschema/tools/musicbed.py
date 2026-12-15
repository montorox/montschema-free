"""musicbed: the house "documentary pulse" bed, drawn fresh for every video (MontSchema).

Why: YouTube checks background music and can tag a recurring bed as repetitive, templated content, so no two videos may
share a bed . The old bed only moved the key +-2 semitones and reordered the same 4 chords.

  design(seed, mood, M) -> dict   every musical choice: key (all 12), tempo (+-15% of the mood), one of 10 progressions
                                  for the mood, arpeggio pattern, texture (pluck timbre / pad / swing), bass rhythm,
                                  harmonic rhythm, brightness and a short motif that recurs and mutates.
  traits(d)                       the 7 values bedreg compares: key, bpm//8, progression, arpeggio, texture, bass, motif.
  render(d, M, dur, duck=None)    the bed as float64 at SR, scaled to the classic bed's loudness (use it as is; do not
                                  peak-normalize it). M supplies the mood's levels. duck (speech envelope 0..1) keeps the
                                  motif out of the way of the voice.
  pick(studio, project, ...)      id + registry lookup via bedreg: same id -> same piece, new id -> a unique piece.
  classic(dur, M, seed, bpm)      the pre-Dec-2026 bed, bit for bit, for re-mixing a video that was already delivered.
"""
import os, sys
import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bedreg; sys.path.pop(0)   # sits next to this file
SR = 48000
NOTE = ['A', 'Bb', 'B', 'C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab']          # key k = semitones above A
Q = {'m7': [0, 3, 7, 10], 'M7': [0, 4, 7, 11], '7': [0, 4, 7, 10], 'm': [0, 3, 7, 12], 'M': [0, 4, 7, 12], 'sus': [0, 5, 7, 10],
     'hd': [0, 3, 6, 10], 'madd9': [0, 3, 7, 14], 'add9': [0, 4, 7, 14], 'M6': [0, 4, 7, 9], 'mb6': [0, 3, 8, 12]}
# progressions: name, [(root semitones above the tonic, quality)] x 4
MINOR = [('i-VI-III-VII', [(0, 'm7'), (8, 'M7'), (3, 'M7'), (10, 'M7')]), ('i-iv-VII-III', [(0, 'm7'), (5, 'm7'), (10, '7'), (3, 'M7')]),
         ('i-VI-iv-V', [(0, 'm7'), (8, 'M7'), (5, 'm7'), (7, '7')]), ('i-VII-VI-VII', [(0, 'm'), (10, 'M'), (8, 'M7'), (10, 'sus')]),
         ('i-iv-i-VI', [(0, 'madd9'), (5, 'm7'), (0, 'm7'), (8, 'M7')]), ('i-III-VII-iv', [(0, 'm7'), (3, 'M7'), (10, 'M'), (5, 'm7')]),
         ('VI-VII-i-i', [(8, 'M7'), (10, '7'), (0, 'm7'), (0, 'madd9')]), ('i-v-VI-III', [(0, 'm7'), (7, 'm7'), (8, 'M7'), (3, 'M7')]),
         ('i-iio-v-i', [(0, 'm7'), (2, 'hd'), (7, 'm7'), (0, 'madd9')]), ('iv-i-VII-VI', [(5, 'm7'), (0, 'm7'), (10, 'sus'), (8, 'M7')])]
MAJOR = [('I-IV-vi-ii', [(0, 'M7'), (5, 'M7'), (9, 'm7'), (2, 'm7')]), ('I-V-vi-IV', [(0, 'add9'), (7, 'M'), (9, 'm7'), (5, 'M7')]),
         ('I-vi-IV-V', [(0, 'M7'), (9, 'm7'), (5, 'M7'), (7, '7')]), ('I-IV-I-V', [(0, 'M'), (5, 'add9'), (0, 'M7'), (7, 'sus')]),
         ('vi-IV-I-V', [(9, 'm7'), (5, 'M7'), (0, 'add9'), (7, 'M')]), ('I-iii-IV-V', [(0, 'M7'), (4, 'm7'), (5, 'M7'), (7, '7')]),
         ('IV-I-V-vi', [(5, 'M7'), (0, 'M'), (7, 'sus'), (9, 'm7')]), ('I-vi-ii-V', [(0, 'M6'), (9, 'm7'), (2, 'm7'), (7, '7')]),
         ('I-V-IV-IV', [(0, 'add9'), (7, 'M'), (5, 'M7'), (5, 'M6')]), ('I-ii-iii-IV', [(0, 'M7'), (2, 'm7'), (4, 'm7'), (5, 'M7')])]
TENSE = [('i-bII-i-bvii', [(0, 'm7'), (1, 'M7'), (0, 'm7'), (10, 'm7')]), ('i-iio-i-V', [(0, 'm'), (2, 'hd'), (0, 'mb6'), (7, '7')]),
         ('i-bVI-iio-V', [(0, 'm7'), (8, 'M7'), (2, 'hd'), (7, '7')]), ('i-bVI-bII-i', [(0, 'm'), (8, 'M'), (1, 'M7'), (0, 'm7')]),
         ('i-v-bVI-iio', [(0, 'm7'), (7, 'm7'), (8, 'M7'), (2, 'hd')]), ('i-bII-bVI-V', [(0, 'm7'), (1, 'M'), (8, 'M7'), (7, '7')]),
         ('i-iv-iio-i', [(0, 'm7'), (5, 'm'), (2, 'hd'), (0, 'mb6')]), ('i-bVII-bVI-V', [(0, 'm'), (10, 'M'), (8, 'M7'), (7, '7')]),
         ('i-i-iv-bII', [(0, 'm7'), (0, 'mb6'), (5, 'm7'), (1, 'M7')]), ('iio-i-bII-i', [(2, 'hd'), (0, 'm7'), (1, 'M7'), (0, 'm')])]
# which chord tone each eighth plays (index into the voicing, low to high); -1 rests
PATS = [('weave', [0, 2, 1, 3, 2, 1, 3, 2]), ('rise', [0, 1, 2, 3, 2, 1, 2, 3]), ('pendulum', [0, 2, 3, 2, 1, 2, 3, 2]),
        ('sparse', [0, -1, 2, -1, 3, -1, 2, 1]), ('pedal', [0, 0, 2, 0, 1, 0, 3, 0]), ('broken', [0, 3, 1, 2, 0, 3, 2, -1]),
        ('skip', [1, -1, 3, 2, -1, 0, 2, -1])]
# bass hits per bar: (eighth, 'r' root / 'f' fifth / 'o' octave up), and the note decay in seconds
BASS = [('quarters', [(0, 'r'), (2, 'r'), (4, 'r'), (6, 'r')], .14), ('halves', [(0, 'r'), (4, 'r')], .32),
        ('root-fifth', [(0, 'r'), (2, 'f'), (4, 'r'), (6, 'f')], .16), ('dotted', [(0, 'r'), (3, 'r'), (6, 'f')], .2),
        ('octave', [(0, 'r'), (2, 'o'), (4, 'r'), (6, 'o')], .13), ('drone', [(0, 'r')], .9)]
TIMBRES = ['sine', 'glass', 'reed', 'muted', 'marimba']
PADS = ['on', 'thin', 'swell']
SCALE = {'minor': [0, 2, 3, 5, 7, 8, 10], 'major': [0, 2, 4, 5, 7, 9, 11]}


def filt(x, kind, f, order=2): return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x)


def mode_of(mood, M):
    if mood == 'tense': return 'tense'
    return 'major' if M['roots'][0][1] == 4 else 'minor'          # follows the mood's own first chord


def _voice(prog):
    """Root position for the first chord, then the inversion/octave nearest the previous chord (smooth, no jumps)."""
    out, roots, prev = [], [], None
    for root, q in prog:
        r = (root + 5) % 12 - 5; base = [r + s for s in Q[q]]; cands = []
        for inv in range(4):
            v = sorted(base[inv:] + [s + 12 for s in base[:inv]])
            for sh in (-12, 0, 12):
                w = [s + sh for s in v]
                if min(w) >= -7 and max(w) <= 19: cands.append(w)
        v = base if prev is None else min(cands, key=lambda w: (sum(abs(p - q_) for p, q_ in zip(prev, w)), abs(np.mean(w) - 5)))
        out.append(v); roots.append(r); prev = v
    return out, roots


def design(seed, mood, M):
    r = np.random.default_rng(seed); mode = mode_of(mood, M)
    pool = dict(minor=MINOR, major=MAJOR, tense=TENSE)[mode]
    key = int(r.integers(12)); pi = int(r.integers(len(pool))); name, prog = pool[pi]; chords, roots = _voice(prog)
    ai = int(r.integers(len(PATS))); bi = int(r.integers(len(BASS)))
    timbre = str(r.choice(TIMBRES)); pad = str(r.choice(PADS)); swing = 0.0 if mode == 'tense' else float(r.choice([0.0, 0.0, 0.1]))
    scale = 'major' if mode == 'major' else 'minor'
    ln = int(r.integers(3, 6)); deg = [int(r.choice([0, 2, 4]))]; dur = []
    for _ in range(ln - 1): deg.append(int(np.clip(deg[-1] + r.choice([-2, -1, 1, 1, 2, 3]), -2, 7)))
    for _ in range(ln): dur.append(int(r.choice([1, 2, 2, 3])))
    while sum(dur) > 8: dur[int(np.argmax(dur))] -= 1
    period = int(r.choice([6, 8, 8])); phase = int(r.integers(2, period))
    return dict(seed=int(seed), mood=mood, key=key, keyname=NOTE[key] + ('' if mode == 'major' else 'm'), keyoff=(key + 5) % 12 - 5,
                bpm=int(round(M['bpm'] * r.uniform(.85, 1.15))), prog=name, chords=chords, roots=roots, hr=int(r.choice([1, 1, 2])),
                arp=PATS[ai][0], pattern=PATS[ai][1], timbre=timbre, pad=pad, swing=swing, bass=BASS[bi][0],
                bass_hits=[list(h) for h in BASS[bi][1]], bass_decay=BASS[bi][2], scale=scale,
                motif=dict(deg=deg, dur=dur, period=period, phase=phase), lp=int(M['lp'] * r.uniform(.85, 1.12)))


def traits(d):
    return [d['keyname'], int(d['bpm']) // 8, d['prog'], d['arp'], f"{d['timbre']}/{d['pad']}/{'swing' if d['swing'] else 'straight'}",
            d['bass'], '.'.join(str(x) for x in d['motif']['deg'])]


def _pluck(kind, f, tq, decay):
    w = 2 * np.pi * f * tq
    if kind == 'glass': return .8 * np.sin(w + 1.1 * np.exp(-tq / .08) * np.sin(3.5 * w)) * np.exp(-tq / (decay * 1.4))
    if kind == 'reed': return (np.sin(w) + .28 * np.sin(3 * w) + .1 * np.sin(5 * w)) * np.exp(-tq / (decay * .9))
    if kind == 'muted': return 1.2 * (np.sin(w) + .5 * np.sin(2 * w) * np.exp(-tq / .02)) * np.exp(-tq / (decay * .55))
    if kind == 'marimba': return (np.sin(w) + .25 * np.sin(4 * w) * np.exp(-tq / .03)) * np.exp(-tq / (decay * .8))
    return (np.sin(w) + .3 * np.sin(2 * w)) * np.exp(-tq / decay)                      # 'sine': the classic pluck


def _deg(scale, k):
    s = SCALE[scale]; return 12 * (k // 7) + s[k % 7]


def render(d, M, dur, duck=None):
    """Documentary pulse, rebuilt per design: pad, plucked arpeggio, bass pulse, a sparse recurring motif."""
    n = int(dur * SR) + SR; x = np.zeros(n); beat = 60 / d['bpm']; e8 = beat / 2; keyf = 110 * 2 ** (d['keyoff'] / 12)
    chords, roots, hr = d['chords'], d['roots'], d['hr']; pat = d['pattern']; bars = int(dur / (beat * 4)) + 2
    rng = np.random.default_rng(d['seed'] + 7); mo = d['motif']; occ = 0
    padlv = M['pad'] * dict(on=1, thin=.3, swell=1.25)[d['pad']]
    for b in range(bars):
        ci = (b // hr) % len(chords); ch = chords[ci]; t0 = b * 4 * beat; i0 = int(t0 * SR)
        if i0 >= n: break
        if b % hr == 0:                                                                    # pad, one per chord
            L = min(int(beat * (4 * hr + .4) * SR), n - i0); tt = np.arange(L) / SR; pad = np.zeros(L)
            for st in ch:
                f = keyf * 2 * 2 ** (st / 12); pad += np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.003 * tt)
            shape = np.minimum(1, tt / .5) * np.minimum(1, (L / SR - tt) / .6)
            if d['pad'] == 'swell': shape = shape * (.35 + .65 * np.sin(np.pi * np.minimum(1, tt / (L / SR))) ** 2)
            x[i0:i0 + L] += padlv * pad * shape
        breath = b % 16 == 15                                                              # every 16 bars the arpeggio rests a bar
        for s in range(8):
            idx = pat[s]
            if idx < 0 or (breath and s not in (0, 4)): continue
            j = int((t0 + s * e8 + (d['swing'] * e8 if s % 2 else 0)) * SR)
            if j >= n: break
            Ln = min(int(.5 * SR), n - j); tq = np.arange(Ln) / SR; f = keyf * 4 * 2 ** (ch[idx] / 12)
            x[j:j + Ln] += M['pluck'] * _pluck(d['timbre'], f, tq, M['decay']) * (1 if s % 2 == 0 else .7)
        for step, kind in d['bass_hits']:
            j = int((t0 + step * e8) * SR)
            if j >= n: break
            Ln = min(int((d['bass_decay'] * 5 + .1) * SR), n - j); tq = np.arange(Ln) / SR
            fb = keyf * .5 * 2 ** ((roots[ci] + dict(r=0, f=7, o=12)[kind]) / 12); lv = .7 if kind == 'o' else 1
            x[j:j + Ln] += M['bass'] * lv * (np.sin(2 * np.pi * fb * tq) + .15 * np.sin(4 * np.pi * fb * tq)) * np.exp(-tq / d['bass_decay'])
        if b >= mo['phase'] and (b - mo['phase']) % mo['period'] == 0 and b < bars - 2:   # the motif: recurs, never the same twice
            deg, du = list(mo['deg']), list(mo['dur']); m = occ % 4 if occ < 4 else int(rng.integers(4)); occ += 1
            if m == 1: deg = [k + 2 for k in deg]                                           # a third up
            elif m == 2: deg = [deg[0] - (k - deg[0]) for k in deg]                         # mirrored
            elif m == 3: deg[-1] += 1; du[-1] = min(4, du[-1] * 2)                          # new ending, held
            tn = t0
            for k, dd in zip(deg, du):
                j = int(tn * SR); tn += dd * e8
                if j >= n: break
                Ln = min(int(1.1 * SR), n - j); tq = np.arange(Ln) / SR; f = keyf * 4 * 2 ** (_deg(d['scale'], k) / 12)
                lv = M['pluck'] * .85 * (1 - .65 * float(duck[min(j, len(duck) - 1)]) if duck is not None and len(duck) else 1)
                x[j:j + Ln] += lv * (np.sin(2 * np.pi * f * tq) + .15 * np.sin(4 * np.pi * f * tq)) * np.minimum(1, tq / .025) * np.exp(-tq / .45)
    x = filt(x, 'lowpass', d['lp']); c = crest(M)
    return x / (np.sqrt((x ** 2).mean()) * 10 ** (c / 20) + 1e-12)                       # loudness of the classic bed, see crest()


_CREST = {}
def crest(M):
    """Peak-to-RMS (dB) of the classic bed for this mood. sound.py peak-normalizes a classic bed; a new bed is scaled so its
    loudness equals that (its own peaks may land a little higher or lower), so every piece sits at the old level."""
    k = (M['bpm'], M['pluck'], M['bass'], M['pad'], M['lp'], M['decay'], str(M['roots']), str(M['pat']))
    if k not in _CREST:
        x = classic(30, M); _CREST[k] = float(20 * np.log10(np.abs(x).max() / np.sqrt((x ** 2).mean())))
    return _CREST[k]


def video_id(project, names=()):
    """Project folder name, plus ':short' when the voice or output file says short (a Short made in the same folder)."""
    base = os.path.basename(os.path.abspath(project).rstrip('/'))
    return base + (':short' if any('short' in os.path.basename(x or '').lower() for x in names) else '')


def pick(studio, project, mood, M, vid=None, seed=None, new=False, names=()):
    vid = vid or video_id(project, names); old = bedreg.load().get(studio, {}).get(vid)
    if old and old.get('mood') != mood and not new and seed is None:
        print(f"music: {vid} was made in mood {old.get('mood')}, now {mood}: drawing a new piece"); new = True
    return bedreg.pick(studio, vid, lambda s: design(s, mood, M), traits, seed=seed, new=new)


def classic(dur, MOOD, seed=3, bpm=None):
    """The bed every video had before 4 Dec 2026 (seed 3 by default). Only for re-mixing a delivered video."""
    RM = np.random.default_rng(seed + 1000)
    n = int(dur * SR) + SR; x = np.zeros(n); beat = 60 / (bpm or MOOD['bpm']); roots = MOOD['roots']
    keyf = 110 * 2 ** (RM.integers(-2, 3) / 12); order = RM.permutation(4)
    bars = int(dur / (beat * 4)) + 2
    for b in range(bars):
        ch = roots[order[b % 4]]; t0 = b * 4 * beat; i0 = int(t0 * SR); L = int(beat * 4.4 * SR)
        if i0 >= n: break
        L = min(L, n - i0); tt = np.arange(L) / SR; pad = np.zeros(L)
        for st in ch:
            f = keyf * 2 * 2 ** (st / 12)
            pad += np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.003 * tt)
        x[i0:i0 + L] += MOOD['pad'] * pad * np.minimum(1, tt / .5) * np.minimum(1, (L / SR - tt) / .6)
        for s in range(8):
            tn = t0 + s * beat / 2; j = int(tn * SR)
            if j >= n: break
            Ln = min(int(.5 * SR), n - j); tq = np.arange(Ln) / SR; st = ch[MOOD['pat'][s]]
            f = keyf * 4 * 2 ** (st / 12)
            x[j:j + Ln] += MOOD['pluck'] * (np.sin(2 * np.pi * f * tq) + .3 * np.sin(4 * np.pi * f * tq)) * np.exp(-tq / MOOD['decay']) * (1 if s % 2 == 0 else .7)
            if s % 2 == 0:
                fb = keyf * .5 * 2 ** (ch[0] / 12); x[j:j + Ln] += MOOD['bass'] * np.sin(2 * np.pi * fb * tq) * np.exp(-tq / .14)
    return filt(x, 'lowpass', MOOD['lp'])
