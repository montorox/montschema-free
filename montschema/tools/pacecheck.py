#!/usr/bin/env python3
"""Flag stretches where the ANIMATION goes still (a good explainer never holds a frame: a new beat every ~1-2 s).
The user's camera windows are masked out, so a talking take never counts as movement: the scene under it must move too.
  pacecheck.py out.mp4 [--cam public/<slug>/host/cam.json] [--max 2.5]
Prints every still stretch longer than --max seconds -> add a beat there (new element, state change, camera move)."""
import argparse, json, subprocess, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--cam'); ap.add_argument('--max', type=float, default=2.5)
a = ap.parse_args(); FPS = 6
w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', a.video],
                               capture_output=True, text=True).stdout.split()[0].strip(',').split(','))
sw = 192; sh = round(sw * h / w); k = sw / w
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.video, '-vf', f'fps={FPS},scale={sw}:{sh},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, sh, sw).astype(np.int16)
GEO = {'host': (1110, 60, 720, 960), 'corner': (1490, 470, 380, 540), 'left': (50, 470, 380, 540), 'full': (600, 60, 720, 960)}
cams = json.load(open(a.cam)) if a.cam else []
def mask(t):
    m = np.ones((sh, sw), bool)
    for c in cams:
        if c['t0'] - 0.5 <= t <= c['t0'] + c['dur'] + 1.8:
            if h > w: m[:round(1260 * k), :] = False        # 9:16: the card + caption seam
            else:
                x, y, ww, hh = GEO.get(c['mode'], GEO['corner']); m[round((y - 20) * k):round((y + hh + 20) * k), round((x - 20) * k):round((x + ww + 20) * k)] = False
    if h > w: m[round(1480 * k):round(1600 * k), :] = False      # bottom caption chip
    return m
still, start, out = 0, 0.0, []
for i in range(1, len(F)):
    t = i / FPS; m = mask(t)
    moving = (np.abs(F[i] - F[i - 1])[m] > 6).sum() >= 3
    if moving:
        if still / FPS > a.max: out.append((start, t))
        still = 0
    else:
        if still == 0: start = (i - 1) / FPS
        still += 1
if still / FPS > a.max: out.append((start, len(F) / FPS))
if not out: print(f'pace ok: the animation never holds still longer than {a.max}s')
for s, e in out: print(f'STILL {s:6.2f}-{e:6.2f}s ({e - s:.1f}s): nothing moves outside the camera -> add a beat on the words spoken here')
