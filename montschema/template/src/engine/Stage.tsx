// Camera + scenes. A scene = one background + one world (canvas) + camera keyframes.
// Inside a scene the camera glides over the canvas (no cuts); between scenes: whip (blurred fast slide), cut, or fade.
import React from 'react';
import { AbsoluteFill, useVideoConfig } from 'remotion';
import { Background, BgKind } from './Background';
import { useT, kf, Key, prog, inOutCubic, clamp } from './anim';

export type Cam = { x: number; y: number; z: number };
export const CamCtx = React.createContext<Cam>({ x: 960, y: 540, z: 1 });

// cam keys: [t, x, y, z] or [t, x, y, z, dur]
export const camAt = (t: number, keys: Key[]): Cam => {
  const [x, y, z] = kf(t, keys, 0.9);
  return { x, y, z };
};

export const World: React.FC<{ cam: Cam; svg?: React.ReactNode; children?: React.ReactNode; blur?: number }> = ({ cam, svg, children, blur = 0 }) => {
  const { width: W, height: H } = useVideoConfig();
  const tf = `translate(${W / 2}px, ${H / 2}px) scale(${cam.z}) translate(${-cam.x}px, ${-cam.y}px)`;
  return (
    <AbsoluteFill style={{ filter: blur > 0.3 ? `blur(${blur}px)` : undefined }}>
      <div style={{ position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: '0 0', transform: tf }}>
        <svg width={W} height={H} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
          {svg}
        </svg>
        {children}
      </div>
    </AbsoluteFill>
  );
};

export type SceneDef = {
  id: string;
  t0: number; // scene becomes visible
  t1: number; // scene ends (next scene takes over)
  bg: BgKind;
  cam: Key[];
  inFx?: 'whip' | 'dip' | 'dissolve' | 'cut' | 'zoom';
  traces?: number; // circuit-trace texture (cream 'CC' scenes); dots and traces alternate between cream scenes
  dots?: number;
  seed?: number;
  render: (t: number, cam: Cam) => { svg?: React.ReactNode; html?: React.ReactNode };
};

// Scene changes, measured:
//  'whip'     the new scene enters from the right with strong HORIZONTAL motion blur, 0.27-0.43 s (same topic family)
//  'dip'      0.17-0.3 s cross-dissolve into a new background colour (red for history, dark for reveals)
//  'dissolve' 0.33-0.5 s S-curve cross-dissolve, the old content blurring out under the new
//  'cut'      rare (illustrations)
// MontSchema Free: 'whip' and 'dip' play as dissolves. The measured whip and dip transitions are in MontSchema Pro.
const free = (fx?: string) => (!fx || fx === 'whip' || fx === 'dip' ? 'dissolve' : fx);
const DUR: Record<string, number> = { whip: 0.36, dip: 0.24, dissolve: 0.42, cut: 0, zoom: 0.4 };

const HBlur: React.FC<{ id: string; amt: number }> = ({ id, amt }) => (
  <svg width={0} height={0} style={{ position: 'absolute' }}>
    <filter id={id} x="-20%" y="0" width="140%" height="100%">
      <feGaussianBlur stdDeviation={`${amt} 0`} />
    </filter>
  </svg>
);

// host: the on-camera items (host/cam.json). While a big 'host' window is up (right side, x 1110+), the scene camera slides
// so the composition sits in the left 1050 px; corner/left windows leave the scene alone (keep the bottom corners clear).
export const hostShift = (t: number, host: { mode: string; t0: number; dur: number }[] = []) => {
  let v = 0;
  for (const h of host) if (h.mode === 'host') {
    const a = h.t0 - 0.15, b = h.t0 + h.dur + 1.0; const sm = (x: number) => { x = clamp(x); return x * x * (3 - 2 * x); };
    v = Math.max(v, Math.min(sm((t - a + 0.4) / 0.5), sm((b + 0.3 - t) / 0.5)));
  }
  return v;
};

export const Scenes: React.FC<{ scenes: SceneDef[]; host?: { mode: string; t0: number; dur: number }[] }> = ({ scenes, host }) => {
  const { width: W, height: H } = useVideoConfig();
  const t = useT();
  const out: React.ReactNode[] = [];
  scenes.forEach((s, i) => {
    const next = scenes[i + 1];
    const nfx = free(next?.inFx);
    const nd = next ? DUR[nfx] : 0;
    const tEnd = next ? next.t0 + nd : s.t1;
    if (t < s.t0 || t > tEnd) return;
    const c0 = camAt(t, s.cam); const hs = hostShift(t, host);
    const cam = hs > 0 ? { ...c0, x: c0.x + (430 * hs) / c0.z } : c0;
    const fx = free(s.inFx);
    let op = 1, blur = 0, dx = 0, hb = 0, z = 1;
    if (i > 0 && t < s.t0 + DUR[fx]) {
      const p = inOutCubic(prog(t, s.t0, DUR[fx] || 1e-3));
      if (fx === 'whip') { dx = (1 - p) * W; hb = 60 * Math.sin(Math.PI * p); }
      else if (fx === 'zoom') { op = p; z = 0.94 + 0.06 * p; }
      else if (fx !== 'cut') op = p;
    }
    if (next && nd > 0 && t >= next.t0) {
      const p = inOutCubic(prog(t, next.t0, nd));
      if (nfx === 'whip') { dx = -p * W; hb = 60 * Math.sin(Math.PI * p); }
      else if (nfx === 'dissolve') blur = 14 * p;
    }
    const { svg, html } = s.render(t, cam);
    const fid = `hb-${s.id}`;
    out.push(
      <AbsoluteFill key={s.id} style={{ opacity: op, transform: `translateX(${dx}px)${z !== 1 ? ` scale(${z})` : ''}`, zIndex: i,
        filter: hb > 0.5 ? `url(#${fid})` : undefined }}>
        {hb > 0.5 && <HBlur id={fid} amt={hb} />}
        <Background kind={s.bg} cam={cam} dots={s.dots ?? (s.bg === 'cream' ? 1 : 1)} traces={s.traces ?? 0} seed={s.seed ?? i + 1} />
        <CamCtx.Provider value={cam}>
          <World cam={cam} svg={svg} blur={blur}>
            {html}
          </World>
        </CamCtx.Provider>
      </AbsoluteFill>,
    );
  });
  // isolation: scene zIndex = its index, so a film with 60+ scenes would otherwise climb over HostCam (60) and EndCard (50)
  return <AbsoluteFill style={{ background: '#000', isolation: 'isolate', zIndex: 0 }}>{out}</AbsoluteFill>;
};
