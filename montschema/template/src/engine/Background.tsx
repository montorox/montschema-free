import React from 'react';
import { AbsoluteFill, useVideoConfig } from 'remotion';
import { C } from './theme';
import { rnd } from './anim';

export type BgKind = 'cream' | 'charcoal' | 'burgundy' | 'red';

const PAL: Record<BgKind, { bg: string; dot: string; trace: string; traceOp: number; vignette: string }> = {
  cream: { bg: C.cream, dot: '#ADADA6', trace: C.trace, traceOp: 0.9, vignette: 'rgba(0,0,0,0)' },
  charcoal: { bg: '#151719', dot: '#3E4042', trace: '#2C2E31', traceOp: 1, vignette: 'rgba(0,0,0,0.35)' },
  burgundy: { bg: '#3B0E15', dot: '#5A1D26', trace: '#5A1B25', traceOp: 1, vignette: 'rgba(0,0,0,0.5)' },
  red: { bg: '#B8232C', dot: '#D8434D', trace: '#C5333C', traceOp: 0.8, vignette: 'rgba(0,0,0,0)' },
};

// One bundle of PCB traces: n parallel lines that run straight, bend 45 degrees, run on, and end in round pads.
const bundle = (seed: number, x: number, y: number, flip: boolean, n: number) => {
  const gap = 15;
  const a = 60 + rnd(seed) * 160; // first straight
  const b = 40 + rnd(seed + 1) * 120; // diagonal length
  const c = 30 + rnd(seed + 2) * 140; // second straight
  const dir = flip ? -1 : 1;
  const paths: string[] = [];
  const pads: [number, number][] = [];
  for (let i = 0; i < n; i++) {
    const x0 = x + i * gap;
    const y0 = y;
    const y1 = y0 + a + i * gap * 0.41 * dir;
    const x2 = x0 + b * dir;
    const y2 = y1 + b;
    const y3 = y2 + c - i * gap * 0.6;
    paths.push(`M${x0},${y0} L${x0},${y1} L${x2},${y2} L${x2},${y3}`);
    pads.push([x2, y3]);
  }
  return { paths, pads };
};

// Big canvas of traces so a moving camera keeps finding new ones. Centre band kept quieter.
const Traces: React.FC<{ color: string; seed: number }> = ({ color, seed }) => {
  const { width: W, height: H } = useVideoConfig();
  const items: React.ReactNode[] = [];
  let k = 0;
  for (let gx = -2; gx < 5; gx++) {
    for (let gy = -2; gy < 4; gy++) {
      const s = seed * 1000 + gx * 37 + gy * 101;
      if (rnd(s) < 0.42) continue;
      const x = gx * 620 + rnd(s + 3) * 400 - 200;
      const y = gy * 520 + rnd(s + 4) * 300 - 150;
      // keep the middle of the first frame calmer
      const cx = x - W / 2, cy = y - H / 2;
      if (Math.abs(cx) < 420 && Math.abs(cy) < 260 && rnd(s + 5) < 0.8) continue;
      const n = 2 + Math.floor(rnd(s + 6) * 4);
      const rot = [0, 90, 180, 270][Math.floor(rnd(s + 7) * 4)];
      const { paths, pads } = bundle(s, 0, 0, rnd(s + 8) < 0.5, n);
      items.push(
        <g key={k++} transform={`translate(${x},${y}) rotate(${rot})`}>
          {paths.map((d, i) => (
            <path key={i} d={d} fill="none" stroke={color} strokeWidth={2.2} strokeLinejoin="round" />
          ))}
          {pads.map(([px, py], i) => (
            <circle key={'p' + i} cx={px} cy={py} r={5.5} fill="none" stroke={color} strokeWidth={2.2} />
          ))}
        </g>,
      );
    }
  }
  return <g>{items}</g>;
};

// camera: the background layers move with the camera too (parallax 1 for dots, 1 for traces).
export const Background: React.FC<{ kind: BgKind; cam?: { x: number; y: number; z: number }; dots?: number; traces?: number; seed?: number }> = ({
  kind,
  cam = { x: 0, y: 0, z: 1 },
  dots = 1,
  traces = 1,
  seed = 1,
}) => {
  const { width: W, height: H } = useVideoConfig();
  const p = PAL[kind];
  const sp = 47.5; // screen-space dot lattice: the pitch never changes with zoom (measured)
  const r = kind === 'cream' ? 3.6 : 3;
  return (
    <AbsoluteFill style={{ background: p.bg, overflow: 'hidden' }}>
      {(kind === 'charcoal' || kind === 'burgundy') && (
        <AbsoluteFill style={{ background: `radial-gradient(ellipse 55% 60% at 50% 50%, ${kind === 'charcoal' ? '#33191F' : '#4A121C'} 0%, rgba(0,0,0,0) 70%)` }} />
      )}
      <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <pattern id={`dots-${kind}`} width={sp} height={sp} patternUnits="userSpaceOnUse" x={sp / 2} y={sp / 2}>
            <circle cx={sp / 2} cy={sp / 2} r={r} fill={p.dot} />
          </pattern>
        </defs>
        {traces > 0 && (
          <g opacity={traces * p.traceOp} transform={`translate(${W / 2},${H / 2}) scale(${cam.z}) translate(${-cam.x},${-cam.y})`}>
            <Traces color={p.trace} seed={seed} />
          </g>
        )}
        {dots > 0 && <rect width={W} height={H} fill={`url(#dots-${kind})`} opacity={dots} />}
      </svg>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, ${p.vignette} 100%)` }} />
    </AbsoluteFill>
  );
};
