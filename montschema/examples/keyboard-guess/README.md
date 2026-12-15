# Example: how your keyboard guesses the next word (about 40 seconds)

A short film that shows the whole look: word chips that light red as they are spoken, numbered steps, attention arcs, score bars that count up on the spoken number, and a dark ending. Every beat sits on a word of the voice-over, so it follows YOUR recording, whatever your pace.

To make it:
1. In the studio: `python3 tools/newep.py keyboard-guess`, then copy `Film.tsx` over `src/episodes/keyboard-guess/Film.tsx`.
2. Record `script.txt` (phone, microphone or any AI voice tool) and save it as `public/keyboard-guess/audio/vo.wav` (any format works: convert with `ffmpeg -i your-file public/keyboard-guess/audio/vo.wav`).
3. `.venv/bin/python tools/words.py public/keyboard-guess/audio/vo.wav --script <skill>/examples/keyboard-guess/script.txt --out public/keyboard-guess/audio/words.json`
4. `.venv/bin/python tools/mix.py --voice public/keyboard-guess/audio/vo.wav --out public/keyboard-guess/audio/mix.wav --id keyboard-guess --tail 2.5`
5. `npx remotion render src/index.ts KeyboardGuess keyboard-guess.mp4`

**The 9:16 Short (MontSchema Pro):** run `python3 tools/newep.py keyboard-guess --short`, copy `Short.tsx` over `src/episodes/keyboard-guess/short/Short.tsx` (it uses the same voice-over), and render `KeyboardGuessShort`.

`words.json` here is a sample timing, so you can look at stills before you record (copy it to `public/keyboard-guess/audio/`). Your agent does all of this for you if you say "Use MontSchema. Make the keyboard example."
