// Word cues: every visual beat is placed on the spoken word that triggers it (never on guessed seconds).
export type Word = { w: string; s: number; e: number };
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9%']/g, '');

export const makeCues = (words: Word[], offset = 0) => {
  const W = words.map((x) => ({ n: norm(x.w), s: x.s - offset, e: x.e - offset }));
  // start time of `phrase` (first match at or after `after` seconds); `end` gives the end of its last word
  const find = (phrase: string, after = 0) => {  // default: only words inside this clip
    // match on the joined letters, so "75%" finds whisper's "75" + "%" and "didn't" finds "didn" + "'t"
    const P = phrase.split(/\s+/).map(norm).join('');
    for (let i = 0; i < W.length; i++) {
      if (W[i].s < after || !W[i].n || !P.startsWith(W[i].n)) continue;
      let acc = '';
      for (let j = i; j < W.length && acc.length < P.length; j++) {
        acc += W[j].n;
        if (!P.startsWith(acc)) break;
        if (acc === P) return { s: W[i].s, e: W[j].e };
      }
    }
    throw new Error(`cue not found: "${phrase}" after ${after}`);
  };
  const at = (phrase: string, after = 0, lead = 0.08) => find(phrase, after).s - lead;
  const end = (phrase: string, after = 0) => find(phrase, after).e;
  return { at, end, find };
};
