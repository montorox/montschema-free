import { useCurrentFrame, useVideoConfig } from 'remotion';

export const useT = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f / fps;
};

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;

// easings
export const outCubic = (p: number) => 1 - Math.pow(1 - clamp(p), 3);
export const outQuint = (p: number) => 1 - Math.pow(1 - clamp(p), 5);
export const inOutCubic = (p: number) => {
  p = clamp(p);
  return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
};
export const outBack = (p: number, s = 1.7) => {
  p = clamp(p) - 1;
  return 1 + (s + 1) * p * p * p + s * p * p;
};

// progress 0..1 of a window starting at t0 lasting d
export const prog = (t: number, t0: number, d: number) => clamp((t - t0) / d);

// entrance measured in elements arrive at ~1.35x and settle to 1.0 in 2-4 frames, fast ease-out, no bounce.
// pop() returns a 0..1 progress; use landScale(p) for the scale and landOp(p) for opacity.
export const pop = (t: number, t0: number, d = 0.13) => (t < t0 ? 0 : outCubic(prog(t, t0, d)));
export const landScale = (p: number, from = 1.35) => (p <= 0 ? from : from + (1 - from) * p);
export const landOp = (p: number) => clamp(p * 2.5);
// springy variant
export const spring = (t: number, t0: number, d = 0.3) => (t < t0 ? 0 : outBack(prog(t, t0, d), 2.2));
// card entrance: fade + scale 0.85 -> 1 in ~5 frames, ease-out, no overshoot
export const soft = (t: number, t0: number, d = 0.18) => (t < t0 ? 0 : outCubic(prog(t, t0, d)));
// fade in/out window: 1 between t0..t1
export const vis = (t: number, t0: number, t1 = 1e9, fi = 0.25, fo = 0.3) =>
  t < t0 ? 0 : t > t1 + fo ? 0 : Math.min(outCubic((t - t0) / fi), t > t1 ? 1 - outCubic((t - t1) / fo) : 1);

export type Key = [number, ...number[]]; // [time, v1, v2, ...] ; move with dur
// keyframes: each key starts a move at its time that lasts `d` seconds (inOutCubic). Values hold between moves.
export const kf = (t: number, keys: Key[], d = 0.7, ease = inOutCubic): number[] => {
  if (!keys.length) return [];
  let cur = keys[0].slice(1) as number[];
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (t < k[0]) break;
    const dd = (k as number[]).length > cur.length + 1 ? (k[k.length - 1] as number) : d;
    const target = k.slice(1, cur.length + 1) as number[];
    const p = ease(prog(t, k[0], dd));
    cur = cur.map((v, j) => lerp(v, target[j], p));
  }
  return cur;
};

// number count-up helper
export const countUp = (t: number, t0: number, d: number, to: number, from = 0) =>
  lerp(from, to, outCubic(prog(t, t0, d)));

// type-on: how many characters of text are visible
export const typed = (t: number, t0: number, text: string, cps = 28) =>
  t < t0 ? '' : text.slice(0, Math.ceil((t - t0) * cps));

// deterministic pseudo-random
export const rnd = (seed: number) => {
  const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
