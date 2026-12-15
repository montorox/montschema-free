"""MontSchema sound pack: more effects, all synthesized, and music moods. sound.py loads this file when it is present."""
import numpy as np

MOODS = {
    # roots: four chords as semitones. pat: which note of the chord each eighth plays. pluck, bass, pad: levels. lp: brightness.
    'documentary': dict(bpm=96, roots=[[0, 3, 7, 10], [-4, 0, 3, 7], [3, 7, 10, 14], [-2, 2, 5, 9]], pat=[0, 2, 1, 3, 2, 1, 3, 2], pluck=.07, bass=.22, pad=.05, lp=5200, decay=.16),
    'tense': dict(bpm=78, roots=[[0, 3, 7, 8], [0, 3, 6, 10], [-2, 1, 5, 8], [-4, -1, 3, 7]], pat=[0, 0, 2, 0, 1, 0, 3, 0], pluck=.06, bass=.3, pad=.07, lp=3200, decay=.12),
    'curious': dict(bpm=108, roots=[[0, 4, 7, 11], [5, 9, 12, 16], [2, 5, 9, 12], [7, 11, 14, 17]], pat=[0, 2, 3, 2, 1, 3, 2, 1], pluck=.08, bass=.16, pad=.03, lp=6500, decay=.1),
    'warm': dict(bpm=84, roots=[[0, 4, 7, 11], [-3, 0, 4, 7], [5, 9, 12, 16], [7, 11, 14, 17]], pat=[0, 1, 2, 3, 2, 1, 2, 3], pluck=.06, bass=.18, pad=.08, lp=4600, decay=.22),
    'upbeat': dict(bpm=118, roots=[[0, 4, 7, 12], [7, 11, 14, 19], [-3, 0, 4, 9], [5, 9, 12, 17]], pat=[0, 2, 1, 2, 3, 2, 1, 2], pluck=.09, bass=.24, pad=.03, lp=7000, decay=.09),
}

def extra(R, SR, filt, env, noise, sine):
    """Returns (synths, gains). Each synth returns a mono array, and sound.py varies pitch and level per hit."""
    def n(s): return int(s * SR)
    def t_(k): return np.arange(k) / SR
    def click():
        k = n(.03); return filt(noise(k), 'highpass', 2500) * env(k, .0003, .004) * 1.2
    def key():
        k = n(.05); return filt(noise(k), 'bandpass', (900, 5000)) * env(k, .0005, .01) + .4 * sine(180, k) * env(k, .0005, .012)
    def typing():
        k = n(1.1); x = np.zeros(k); p = 0.0
        while p < 1.02:
            s = key(); i = int(p * SR); x[i:i + len(s)] += s[:k - i]; p += R.uniform(.06, .14)
        return x
    def coin():
        k = n(.32); return (sine(3100, k) + .7 * sine(4380, k) + .4 * sine(5900, k)) * env(k, .0005, .07) * .5
    def coins():
        k = n(.8); x = np.zeros(k)
        for _ in range(9):
            s = coin() * R.uniform(.5, 1); i = int(R.uniform(0, .5) * SR); x[i:i + len(s)] += s[:k - i]
        return x
    def cash():
        k = n(.7); x = (sine(1760, k) + .6 * sine(2637, k)) * env(k, .001, .2) * .6; c = coins()[:k]; x[:len(c)] += .5 * c; return x
    def paper():
        k = n(.26); return filt(noise(k), 'bandpass', (1800, 7000)) * np.sin(np.pi * np.linspace(0, 1, k)) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 22 * t_(k)))
    def footstep():
        k = n(.14); return np.tanh(2 * sine(95, k) * env(k, .001, .03)) + .3 * filt(noise(k), 'lowpass', 1600) * env(k, .001, .02)
    def footsteps():
        k = n(1.6); x = np.zeros(k)
        for j in range(4):
            s = footstep(); i = int((j * .38 + .02) * SR); x[i:i + len(s)] += s[:k - i]
        return x
    def knock():
        k = n(.75); x = np.zeros(k)
        for p in (0, .2, .4):
            m = n(.1); s = np.tanh(3 * sine(240, m) * env(m, .0005, .022)); i = int(p * SR); x[i:i + m] += s
        return x
    def door():
        k = n(.45); return np.tanh(2 * sine(70 + 60 * np.exp(-t_(k) * 18), k) * env(k, .002, .14)) + .4 * filt(noise(k), 'bandpass', (300, 1800)) * env(k, .001, .05)
    def ring():
        k = n(1.2); gate = (np.sin(2 * np.pi * 16 * t_(k)) > 0).astype(np.float32); return (sine(440, k) + sine(480, k)) * .5 * gate * np.minimum(1, (k - np.arange(k)) / (.05 * SR))
    def alarm():
        k = n(1.2); return sine(760 + 240 * (np.sin(2 * np.pi * 2.5 * t_(k)) > 0), k) * .6 * np.minimum(1, (k - np.arange(k)) / (.05 * SR))
    def siren():
        k = n(1.8); return sine(800 + 380 * np.sin(2 * np.pi * .9 * t_(k)), k) * np.sin(np.pi * np.linspace(0, 1, k)) ** .4 * .7
    def glass():
        k = n(.7); x = filt(noise(k), 'highpass', 3500) * env(k, .0005, .09)
        for f in (2900, 4100, 5300, 6900): x += .2 * sine(f * R.uniform(.95, 1.05), k) * env(k, .001, .12)
        return x
    def camera():
        k = n(.2); x = np.zeros(k); a = click(); x[:len(a)] += a; b = click(); i = n(.1); x[i:i + len(b)] += b; return x
    def crowd():
        k = n(1.8); return filt(noise(k), 'bandpass', (350, 2300)) * (.7 + .3 * np.sin(2 * np.pi * 3.3 * t_(k))) * np.sin(np.pi * np.linspace(0, 1, k)) ** .6
    def gasp():
        k = n(.45); return filt(noise(k), 'bandpass', (900, 3600)) * np.sin(np.pi * np.linspace(0, 1, k) ** .5) ** 2
    def splash():
        k = n(.8); return filt(noise(k), 'bandpass', (500, 6000)) * env(k, .004, .22)
    def gunshot():
        k = n(.16); return (filt(noise(k), 'lowpass', 5500) * np.exp(-t_(k) / .018) + .8 * sine(90, k) * np.exp(-t_(k) / .045)) * np.minimum(1, t_(k) / .0003)
    def riser():
        k = n(1.4); u = np.linspace(0, 1, k); return filt(noise(k), 'bandpass', (500, 6000)) * u ** 2.2 + .35 * sine(120 + 500 * u ** 2, k) * u ** 2
    def drop():
        k = n(.9); return np.tanh(2.2 * sine(150 * np.exp(-t_(k) * 4) + 34, k) * env(k, .002, .3))
    def clock():
        k = n(1.6); x = np.zeros(k)
        for j in range(4):
            s = click(); i = n(j * .4); x[i:i + len(s)] += s[:k - i]
        return x
    syn = dict(key=key, gunshot=gunshot, click=click, typing=typing, coin=coin, coins=coins, cash=cash, paper=paper, footsteps=footsteps, knock=knock, door=door, ring=ring, alarm=alarm, siren=siren, glass=glass, camera=camera, crowd=crowd, gasp=gasp, splash=splash, riser=riser, drop=drop, clock=clock)
    gain = dict(key=.09, gunshot=.22, click=.14, typing=.12, coin=.14, coins=.16, cash=.22, paper=.16, footsteps=.3, knock=.34, door=.34, ring=.12, alarm=.1, siren=.09, glass=.16, camera=.2, crowd=.12, gasp=.12, splash=.2, riser=.16, drop=.42, clock=.14)
    return syn, gain
