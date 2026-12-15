#!/usr/bin/env python3
"""Word times from the user's recorded voice-over -> words.json [{"w","s","e"}] for makeCues().
  words.py VO.wav --script script.txt --out src/episodes/<slug>/words.json
Uses the mlx_whisper CLI (large-v3-turbo, Apple GPU) when installed, else faster-whisper. With --script the spelling
comes from the script and the timing from the audio, and every place the recording and the script differ is printed
(read them: the user may have read a screen note aloud or skipped a line)."""
import argparse, difflib, json, os, re, shutil, subprocess, tempfile
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('vo'); ap.add_argument('--script'); ap.add_argument('--out', required=True)
ap.add_argument('--model', default='mlx-community/whisper-large-v3-turbo')
a = ap.parse_args()
heard = []
if shutil.which('mlx_whisper'):
    d = tempfile.mkdtemp(dir=os.path.expanduser('~/Library/Caches') if os.path.isdir(os.path.expanduser('~/Library/Caches')) else None)
    subprocess.run(['mlx_whisper', a.vo, '--model', a.model, '--word-timestamps', 'True', '--output-format', 'json', '--output-dir', d,
                    '--condition-on-previous-text', 'False', '--language', 'en'], check=True, capture_output=True)
    j = json.load(open(os.path.join(d, os.listdir(d)[0]))); shutil.rmtree(d)
    heard = [{'w': w['word'].strip(), 's': round(w['start'], 3), 'e': round(w['end'], 3)} for s in j['segments'] for w in s.get('words', [])]
else:
    from faster_whisper import WhisperModel
    pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', a.vo, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    segs, _ = WhisperModel('small.en', compute_type='int8').transcribe(pcm, word_timestamps=True, vad_filter=False)
    heard = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for s in segs for w in s.words]
norm = lambda x: re.sub(r"[^a-z0-9']", '', x.lower())
words = heard
if a.script:
    script = open(a.script).read().split(); A = [norm(w) for w in script]; B = [norm(w['w']) for w in heard]; words = [None] * len(script)
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False); diffs = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            for k in range(i2 - i1): words[i1 + k] = {'w': script[i1 + k], 's': heard[j1 + k]['s'], 'e': heard[j1 + k]['e']}
        else:
            diffs.append((' '.join(script[i1:i2]), ' '.join(w['w'] for w in heard[j1:j2])))
            if j2 > j1 and i2 > i1:                       # share the heard time span across the script words
                s, e = heard[j1]['s'], heard[j2 - 1]['e']
                for k in range(i2 - i1): words[i1 + k] = {'w': script[i1 + k], 's': round(s + (e - s) * k / (i2 - i1), 3), 'e': round(s + (e - s) * (k + 1) / (i2 - i1), 3)}
    for i in range(len(words)):                           # script words the recording skipped get a zero-length slot
        if words[i] is None:
            prev = words[i - 1]['e'] if i and words[i - 1] else 0
            words[i] = {'w': script[i], 's': prev, 'e': prev}
    for d in diffs: print(f'DIFF script: "{d[0]}"  heard: "{d[1]}"')
    print(f'{len(script)} script words, {len(diffs)} differences')
json.dump(words, open(a.out, 'w'))
print(f'{len(words)} words, ends {words[-1]["e"]:.2f} s -> {a.out}')
