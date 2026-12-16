#!/usr/bin/env python3
"""MontSchema sound: the voice over an original music bed that never stops, a few soft SFX, a music-only end card, -14 LUFS.
  mix.py --voice vo.wav --out mix.wav --id <episode-slug> [--mood curious] [--tail 2.5] [--events sfx.json] [--music-level 0.35] [--new-music]

What good explainers in this format do (measured): a soft bed runs under the whole film and is never silent (LRA about 2), the voice sits
15+ dB above it. Our default is quieter (--music-level 0.35, the voice about 24-28 dB over the bed and 20+ in pauses).
 The music lifts a little in pauses and comes up for the music-only end card. One piece per video:
musicbed.pick registers it under --id, so a re-mix keeps the same piece and a new video gets a different one.
sfx.json (optional): [{"t": 12.4, "k": "pop"}, ...]; k = pop | tick | whoosh | thud. Keep SFX rare and quiet: only on
visible impacts (a stamp, a big number landing, a whip), never on every chip.
"""
import argparse, json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import musicbed, soundpack  # noqa: E402

SR = musicbed.SR
ap = argparse.ArgumentParser()
ap.add_argument('--voice', required=True); ap.add_argument('--out', required=True); ap.add_argument('--id', required=True)
ap.add_argument('--mood', default='curious'); ap.add_argument('--tail', type=float, default=2.5); ap.add_argument('--events')
ap.add_argument('--music-level', type=float, default=0.35); ap.add_argument('--new-music', action='store_true'); ap.add_argument('--seed', type=int)
a = ap.parse_args()
if a.mood not in soundpack.MOODS: sys.exit('moods: ' + ', '.join(soundpack.MOODS))
M = soundpack.MOODS[a.mood]

def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)

voice = load(a.voice); vdur = len(voice) / SR; dur = vdur + a.tail; N = int(dur * SR)
v = np.zeros(N); v[:len(voice)] = voice; v /= (np.abs(v).max() + 1e-6) / 0.85

# speech envelope (30 ms attack, 0.3 s hold, 0.45 s release), vectorised
fr = int(0.01 * SR); rms = np.sqrt(np.convolve(v ** 2, np.ones(fr) / fr, 'same')); sp = rms > 0.02
cs = np.concatenate(([0], np.cumsum(sp, dtype=np.int64))); hold = int(0.3 * SR)
held = (cs[1:] - cs[np.maximum(0, np.arange(N) + 1 - hold)]) > 0
step = int(0.005 * SR); hs = held[::step].astype(float); g = np.zeros_like(hs); cur = 0.0
ua, ur = step / (0.03 * SR), step / (0.45 * SR)
for i, h in enumerate(hs):
    cur = min(1.0, cur + ua) if h else max(0.0, cur - ur); g[i] = cur
duck = np.interp(np.arange(N), np.arange(len(g)) * step, g)

d = musicbed.design(1000 + list(soundpack.MOODS).index(a.mood), a.mood, M)   # Free: one piece per mood. MontSchema Pro writes a new piece for every video.
print(f"music: {a.id} -> {d.get('keyname')} {d.get('bpm'):.0f} bpm, {d.get('prog', d.get('progression', ''))}")
bed = musicbed.render(d, M, dur, duck)[:N]
bed = np.pad(bed, (0, max(0, N - len(bed))))
# level: under the voice 0.05, in pauses only +0.035 (a big swell in every pause reads as loud music), end card 0.25,
# a 2.5 s fade at the very end (never silent before it)
lvl = (0.05 + 0.035 * (1 - duck)) * a.music_level
tail0 = int(vdur * SR); ramp = np.clip((np.arange(N) - tail0) / (0.8 * SR), 0, 1)
lvl = lvl * (1 - ramp) + 0.25 * a.music_level * ramp
fade = np.clip((N - np.arange(N)) / (2.5 * SR), 0, 1)
music = bed / (np.abs(bed).max() + 1e-6) * lvl * fade * 1.6

R = np.random.default_rng(7)
def filt(x, kind, f): return sosfilt(butter(2, f, kind, fs=SR, output='sos'), x)
def env(n, at, de): t = np.arange(n) / SR; return np.minimum(t / at, 1) * np.exp(-t / de)
def sine(f, n): return np.sin(2 * np.pi * np.cumsum(np.full(n, f) if np.isscalar(f) else f) / SR)
def noise(n): return R.standard_normal(n)
SFX = {
    'pop': lambda: (lambda n: sine(480 * np.exp(-np.arange(n) / SR * 18) + 260, n) * env(n, .001, .04))(int(.12 * SR)),
    'tick': lambda: (lambda n: filt(noise(n), 'bandpass', (1800, 6500)) * env(n, .0005, .006))(int(.03 * SR)),
    'whoosh': lambda: (lambda n: filt(noise(n), 'bandpass', (500, 3500)) * np.sin(np.linspace(0, np.pi, n)) ** 2 * .5)(int(.4 * SR)),
    'thud': lambda: (lambda n: np.tanh(2 * sine(120 * np.exp(-np.arange(n) / SR * 9) + 45, n) * env(n, .001, .09)))(int(.3 * SR)),
    # record scratch (comedy stinger): a pitch that whips down then up, with grit, ~0.4 s
    'scratch': lambda: (lambda n: np.tanh(3 * (sine(np.interp(np.arange(n), [0, n * .45, n], [1400, 160, 900]), n) * .6
                         + filt(noise(n), 'bandpass', (700, 4200)) * .5)) * env(n, .002, .12) * .9)(int(.42 * SR)),
}
fx = np.zeros(N)
if a.events:
    for e in json.load(open(a.events)):
        s = SFX[e['k']](); i = int(e['t'] * SR); L = min(len(s), N - i)
        if L > 0: fx[i:i + L] += s[:L] * e.get('gain', 0.12)

mix = v + music + fx
tmp = a.out + '.tmp.wav'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'pan=stereo|c0=c0|c1=c0', tmp],
               input=mix.astype(np.float32).tobytes(), check=True)
def lufs(p):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(e[e.rfind('I:'):].split()[1])
af = f"volume={-14 - lufs(tmp):.2f}dB,alimiter=limit=0.86:attack=2:release=60:level=disabled"
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', af, '-ar', str(SR), a.out], check=True); os.remove(tmp)
vb = 20 * np.log10((np.sqrt(np.mean(v[sp] ** 2)) + 1e-9) / (np.sqrt(np.mean(music[sp] ** 2)) + 1e-9))
ps = ~held; ps[tail0:] = False
pb = 20 * np.log10((np.sqrt(np.mean(v[sp] ** 2)) + 1e-9) / (np.sqrt(np.mean(music[ps] ** 2)) + 1e-9)) if ps.any() else vb
print(f'wrote {a.out}: {lufs(a.out):.1f} LUFS, {dur:.1f} s, voice {vb:.0f} dB over the bed, {pb:.0f} dB over it in pauses (want 20+ and 15+)')
