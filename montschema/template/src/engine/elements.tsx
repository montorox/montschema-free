// MontSchema element library. Every element sits in WORLD coordinates (the camera frames the world).
// Times are seconds on the episode clock. Elements are pure functions of time: no state.
import React from 'react';
import { Img, staticFile } from 'remotion';
import { C, F, SHADOW } from './theme';
import { useT, pop, soft, landScale, landOp, vis, prog, outCubic, outBack, clamp, lerp, typed, inOutCubic } from './anim';
import { measure } from './fonts';

const abs = (x: number, y: number, extra: React.CSSProperties = {}): React.CSSProperties => ({
  position: 'absolute',
  left: x,
  top: y,
  ...extra,
});

// ---------- token chips ----------
export type ChipBox = { x: number; w: number; cx: number; y: number; h: number; top: number; bottom: number };
export const chipFont = (size: number) => `${size}px "Instrument Serif"`;
export const layoutChips = (words: string[], size: number, x: number, y: number, align: 'left' | 'center' = 'center', gapK = 0.1) => {
  const padX = size * 0.3;
  const gap = size * gapK;
  const h = size * 1.62;
  const ws = words.map((w) => measure(w, chipFont(size)) + padX * 2);
  const total = ws.reduce((a, b) => a + b, 0) + gap * (words.length - 1);
  let cx = align === 'center' ? x - total / 2 : x;
  return ws.map((w) => {
    const b: ChipBox = { x: cx, w, cx: cx + w / 2, y, h, top: y - h / 2, bottom: y + h / 2 };
    cx += w + gap;
    return b;
  });
};

export type ChipState = { show: number; red: number; ghost: number; text?: string; pulse?: number; read?: number };
export const Chip: React.FC<{ box: ChipBox; text: string; size: number; st: ChipState }> = ({ box, text, size, st }) => {
  if (st.show <= 0) return null;
  const s = st.show;
  const red = clamp(st.red);
  const g = clamp(st.ghost);
  const rd = clamp(st.read || 0);
  const bg = red > 0 ? mix(C.chip, C.red, red) : mix(C.chip, '#D9DEDF', rd);
  const fg = red > 0.5 ? '#FFF' : mix(mix(C.ink, '#B9B9B3', g), '#8E9192', rd);
  const border = red > 0 ? mix(C.ink, C.redDeep, red) : mix(mix(C.ink, '#C9C9C3', g), '#8E9192', rd);
  const sc = landScale(s, 1.3) * (1 + 0.08 * (st.pulse || 0));
  return (
    <div
      style={abs(box.x, box.top, {
        width: box.w,
        height: box.h,
        borderRadius: size * 0.26,
        background: bg,
        border: `${Math.max(3, size * 0.062)}px solid ${border}`,
        boxShadow: g > 0.5 ? 'none' : SHADOW,
        boxSizing: 'border-box',
        opacity: landOp(s),
        transform: `scale(${sc})`,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontFamily: F.serif,
        fontSize: size,
        color: fg,
        lineHeight: 1,
        paddingBottom: size * 0.08,
      })}
    >
      {st.text ?? text}
    </div>
  );
};

export const mix = (a: string, b: string, p: number) => {
  const h = (s: string) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16));
  const A = h(a), B = h(b);
  return '#' + A.map((v, i) => Math.round(lerp(v, B[i], clamp(p))).toString(16).padStart(2, '0')).join('');
};

// Row of chips with a per-chip state function (the episode decides highlights, ghosts, swaps).
export const ChipRow: React.FC<{
  words: string[];
  boxes: ChipBox[];
  size: number;
  state: (i: number, t: number) => ChipState;
}> = ({ words, boxes, size, state }) => {
  const t = useT();
  return (
    <>
      {words.map((w, i) => (
        <Chip key={i} box={boxes[i]} text={w} size={size} st={state(i, t)} />
      ))}
    </>
  );
};

// small square letter badge (Q / K / V)
export const Badge: React.FC<{ x: number; y: number; letter: string; color: string; s: number; size?: number; outline?: boolean }> = ({ x, y, letter, color, s, size = 48, outline = false }) => {
  if (s <= 0) return null;
  const w = size * 1.45, h = size * 1.22;
  return (
    <div
      style={abs(x - w / 2, y - h / 2, {
        width: w,
        height: h,
        borderRadius: size * 0.24,
        background: color,
        color: outline ? C.ink : '#fff',
        border: outline ? `3px solid ${C.ink}` : 'none',
        boxSizing: 'border-box',
        fontFamily: F.sans,
        fontWeight: 800,
        fontSize: size * 0.9,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        transform: `scale(${landScale(s)})`, opacity: landOp(s),
        boxShadow: '0 3px 6px rgba(0,0,0,0.18)',
      })}
    >
      {letter}
    </div>
  );
};

// numbered step disc: red disc, white ring, white heavy numeral; label in red italic serif
export const StepDisc: React.FC<{ x: number; y: number; n: number | string; t0: number; t1?: number; r?: number; label?: string; labelT?: number; fade?: number }> = ({
  x, y, n, t0, t1 = 1e9, r = 62, label, labelT, fade = 1,
}) => {
  const t = useT();
  const s = pop(t, t0) * (t > t1 ? 1 - outCubic(prog(t, t1, 0.3)) : 1);
  if (s <= 0) return null;
  return (
    <>
      <div
        style={abs(x - r, y - r, {
          width: r * 2, height: r * 2, borderRadius: r, background: C.red, border: `${r * 0.11}px solid #fff`,
          boxSizing: 'border-box', boxShadow: '0 4px 10px rgba(0,0,0,0.25)', display: 'flex', alignItems: 'center',
          justifyContent: 'center', color: '#fff', fontFamily: F.sans, fontWeight: 800, fontSize: r * 1.15,
          transform: `scale(${landScale(s)})`, opacity: fade * landOp(s),
        })}
      >
        {n}
      </div>
      {label && (
        <Label x={x + r + 22} y={y} text={label} t0={labelT ?? t0 + 0.2} size={r * 0.95} color={C.red} anchor="left" t1={t1} />
      )}
    </>
  );
};

// italic serif label (terms like "query", "attention pattern"), typed on
export const Label: React.FC<{
  x: number; y: number; text: string; t0: number; t1?: number; size?: number; color?: string; anchor?: 'left' | 'center' | 'right';
  italic?: boolean; type?: boolean; cps?: number; weight?: number; family?: string; opacity?: number;
}> = ({ x, y, text, t0, t1 = 1e9, size = 64, color = C.ink, anchor = 'center', italic = true, type = true, cps = 26, family = F.serif, weight = 400, opacity = 1 }) => {
  const t = useT();
  const o = vis(t, t0, t1, 0.12, 0.3) * opacity;
  if (o <= 0) return null;
  const shown = type ? typed(t, t0, text, cps) : text;
  const tx = anchor === 'center' ? '-50%' : anchor === 'right' ? '-100%' : '0';
  return (
    <div
      style={abs(x, y, {
        transform: `translate(${tx}, -55%)`, whiteSpace: 'nowrap', fontFamily: family, fontStyle: italic ? 'italic' : 'normal',
        fontSize: size, color, opacity: o, lineHeight: 1, fontWeight: weight,
      })}
    >
      <span>{shown}</span>
      <span style={{ visibility: 'hidden' }}>{text.slice(shown.length)}</span>
    </div>
  );
};

// big heavy-sans text (numbers, years, "= 100%")
export const Big: React.FC<{ x: number; y: number; text: string; t0: number; t1?: number; size?: number; color?: string; anchor?: 'left' | 'center' | 'right' }> = ({
  x, y, text, t0, t1 = 1e9, size = 120, color = C.red, anchor = 'center',
}) => {
  const t = useT();
  const s = pop(t, t0, 0.15);
  const o = vis(t, t0, t1, 0.06, 0.3);
  if (o <= 0) return null;
  const tx = anchor === 'center' ? '-50%' : anchor === 'right' ? '-100%' : '0';
  return (
    <div style={abs(x, y, { transform: `translate(${tx}, -50%) scale(${landScale(s, 1.25)})`, fontFamily: F.sans, fontWeight: 800, fontSize: size, color, opacity: o, letterSpacing: -size * 0.03, whiteSpace: 'nowrap', lineHeight: 1 })}>
      {text}
    </div>
  );
};

// dark rounded pill with heavy white sans text ("Transformer", "RNN", "softmax")
export const DarkPill: React.FC<{ x: number; y: number; text: string; t0: number; t1?: number; size?: number; color?: string; w?: number; h?: number; textColor?: string; family?: string; italic?: boolean; scaleIn?: boolean }> = ({
  x, y, text, t0, t1 = 1e9, size = 40, color = C.dark, w, h, textColor = '#fff', family = F.sans, italic = false, scaleIn = true,
}) => {
  const t = useT();
  const s = scaleIn ? pop(t, t0) : 1;
  const o = vis(t, t0, t1, 0.12, 0.3);
  if (o <= 0) return null;
  const ww = w ?? measure(text, `${family === F.sans ? 700 : 400} ${size}px ${family === F.sans ? '"Inter Tight"' : '"Instrument Serif"'}`) + size * 1.4;
  const hh = h ?? size * 2.1;
  return (
    <div
      style={abs(x - ww / 2, y - hh / 2, {
        width: ww, height: hh, borderRadius: size * 0.22, background: color, color: textColor, fontFamily: family,
        fontWeight: family === F.sans ? 700 : 400, fontStyle: italic ? 'italic' : 'normal', fontSize: size, display: 'flex',
        alignItems: 'center', justifyContent: 'center', boxShadow: '0 5px 0 rgba(0,0,0,0.08), 0 8px 18px rgba(0,0,0,0.22)',
        border: '2px solid rgba(255,255,255,0.08)', transform: `scale(${scaleIn ? landScale(s, 1.25) : 1})`, opacity: o, whiteSpace: 'nowrap',
      })}
    >
      {text}
    </div>
  );
};

// white note card with serif text, typed on (the key's "I'm a living thing.")
export const NoteCard: React.FC<{ x: number; y: number; w: number; h: number; lines: string[]; t0: number; textT?: number; t1?: number; size?: number; ghost?: number }> = ({
  x, y, w, h, lines, t0, textT, t1 = 1e9, size = 34, ghost = 0,
}) => {
  const t = useT();
  const s = 0.85 + 0.15 * soft(t, t0);
  const o = vis(t, t0, t1, 0.15, 0.3);
  if (o <= 0) return null;
  let start = textT ?? t0 + 0.3;
  return (
    <div
      style={abs(x, y, {
        width: w, height: h, borderRadius: 14, background: C.chip, border: `3px solid ${mix(C.ink, '#C9C9C3', ghost)}`,
        boxShadow: SHADOW, transform: `scale(${s})`, transformOrigin: 'top left', opacity: o, display: 'flex',
        flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: F.serif, fontSize: size,
        color: mix(C.ink, '#BDBDB7', ghost), lineHeight: 1.15,
      })}
    >
      {lines.map((l, i) => {
        const st = start;
        start += l.length / 30 + 0.25;
        return <div key={i}>{typed(t, st, l, 30)}<span style={{ visibility: 'hidden' }}>{l.slice(typed(t, st, l, 30).length)}</span></div>;
      })}
    </div>
  );
};

// red speech capsule (the query's question)
export const Capsule: React.FC<{ x: number; y: number; w: number; text: string; t0: number; t1?: number; size?: number; fade?: number }> = ({ x, y, w, text, t0, t1 = 1e9, size = 40, fade = 1 }) => {
  const t = useT();
  const grow = outCubic(prog(t, t0, 0.35));
  const o = vis(t, t0, t1, 0.15, 0.35) * fade;
  if (o <= 0) return null;
  const h = size * 1.75;
  return (
    <div
      style={abs(x - w / 2, y - h / 2, {
        width: w, height: h, borderRadius: h / 2, background: mix('#E9B7BC', C.red, grow), boxShadow: SHADOW, opacity: o,
        display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#fff', fontFamily: F.serif, fontSize: size,
        transform: `scaleX(${0.85 + 0.15 * grow})`,
      })}
    >
      {typed(t, t0 + 0.3, text, 22)}
      <span style={{ opacity: 0.35 }}>{text.slice(typed(t, t0 + 0.3, text, 22).length)}</span>
    </div>
  );
};

// postcard: real photo (already treated with tools/treat.py print) on a cream card, tilted, label + ruled lines
export const Postcard: React.FC<{ x: number; y: number; w: number; src: string; label: string; t0: number; t1?: number; rot?: number; photoAspect?: number }> = ({
  x, y, w, src, label, t0, t1 = 1e9, rot = -4, photoAspect = 0.55,
}) => {
  const t = useT();
  const p = outBack(prog(t, t0, 0.5), 1.4);
  const o = vis(t, t0, t1, 0.1, 0.3);
  if (o <= 0) return null;
  const pad = w * 0.035;
  const ph = (w - pad * 2) * photoAspect;
  return (
    <div
      style={abs(x - w / 2, y, {
        width: w, padding: pad, background: C.postcard, boxShadow: '0 8px 20px rgba(40,30,20,0.25)', borderRadius: 4,
        transform: `rotate(${rot + (1 - p) * 8}deg) translateY(${(1 - p) * 40}px) scale(${0.85 + 0.15 * p})`, opacity: o,
        backgroundImage: 'linear-gradient(135deg, rgba(255,255,255,0.25), rgba(0,0,0,0.04))',
      })}
    >
      <Img src={staticFile(src)} style={{ width: '100%', height: ph, objectFit: 'cover', display: 'block', filter: 'contrast(1.05)' }} />
      <div style={{ display: 'flex', alignItems: 'center', gap: w * 0.04, marginTop: pad * 0.6 }}>
        <div style={{ fontFamily: F.serif, fontSize: w * 0.085, color: '#2a2622', lineHeight: 1.1 }}>{label}</div>
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: w * 0.018 }}>
          {[1, 0.8, 0.6].map((k, i) => (
            <div key={i} style={{ height: 2, width: `${k * 100}%`, background: 'rgba(60,50,40,0.25)' }} />
          ))}
        </div>
      </div>
    </div>
  );
};

// sticker: cutout art (portrait, object) with white edge + soft shadow; gentle land
export const Sticker: React.FC<{ x: number; y: number; w: number; src: string; t0: number; t1?: number; edge?: number; rot?: number; fade?: number; from?: 'up' | 'pop' }> = ({
  x, y, w, src, t0, t1 = 1e9, edge = 7, rot = 0, fade = 1, from = 'pop',
}) => {
  const t = useT();
  const p = from === 'pop' ? pop(t, t0, 0.45) : outCubic(prog(t, t0, 0.6));
  const o = vis(t, t0, t1, 0.12, 0.35) * fade;
  if (o <= 0) return null;
  const d = `drop-shadow(0 0 ${edge * 0.5}px #fff)`;
  return (
    <Img
      src={staticFile(src)}
      style={abs(x - w / 2, y, {
        width: w, opacity: o,
        transform: from === 'pop' ? `scale(${landScale(p, 1.2)}) rotate(${rot}deg)` : `translateY(${(1 - p) * 60}px) rotate(${rot}deg)`,
        transformOrigin: 'bottom center',
        filter: `${d} ${d} ${d} ${d} drop-shadow(0 6px 10px rgba(30,20,10,0.28))`,
      })}
    />
  );
};

// brand pill: white rounded card, real logo + bold name (OpenAI, Claude...)
export const LogoPill: React.FC<{ x: number; y: number; logo: string; name: string; t0: number; t1?: number; size?: number; fade?: number }> = ({
  x, y, logo, name, t0, t1 = 1e9, size = 40, fade = 1,
}) => {
  const t = useT();
  const s = pop(t, t0);
  const o = vis(t, t0, t1, 0.1, 0.3) * fade;
  if (o <= 0) return null;
  const w = measure(name, `700 ${size}px "Inter Tight"`) + size * 2.9;
  const h = size * 2.2;
  return (
    <div
      style={abs(x - w / 2, y - h / 2, {
        width: w, height: h, borderRadius: size * 0.28, background: '#FDFDFB', boxShadow: '0 4px 0 rgba(0,0,0,0.05), 0 8px 18px rgba(40,30,20,0.18)',
        display: 'flex', alignItems: 'center', justifyContent: 'center', gap: size * 0.3, transform: `scale(${landScale(s, 1.25)}) rotate(-1deg)`, opacity: o,
        fontFamily: F.sans, fontWeight: 700, fontSize: size, color: C.ink, letterSpacing: -size * 0.02,
      })}
    >
      <Img src={staticFile(logo)} style={{ width: size * 1.15, height: size * 1.15 }} />
      {name}
    </div>
  );
};

// SVG overlay in world space for strokes (arcs, connectors, axes)
export const Arc: React.FC<{ x1: number; x2: number; y: number; h: number; t0: number; t1?: number; width?: number; color?: string; dots?: number; dotsT?: number; drawDur?: number; fade?: number }> = ({
  x1, x2, y, h, t0, t1 = 1e9, width = 4, color = C.red, dots = 0, dotsT = 0, drawDur = 0.6, fade = 1,
}) => {
  const t = useT();
  const p = outCubic(prog(t, t0, drawDur));
  const o = vis(t, t0, t1, 0.01, 0.3) * fade;
  if (p <= 0 || o <= 0) return null;
  const d = `M${x1},${y} C${x1},${y - h * 1.33} ${x2},${y - h * 1.33} ${x2},${y}`;
  const len = Math.abs(x2 - x1) * 1.6 + h * 1.2;
  const pts: React.ReactNode[] = [];
  if (dots > 0 && t > dotsT) {
    for (let i = 0; i < dots; i++) {
      const u = ((t - dotsT) * 0.45 + i / dots) % 1;
      const q = bez(x1, x2, y, h, u);
      pts.push(<circle key={i} cx={q[0]} cy={q[1]} r={7} fill="#FFF8EE" stroke={C.ink} strokeWidth={2.4} />);
    }
  }
  return (
    <g opacity={o}>
      {width > 5 && <path d={d} fill="none" stroke={C.redDeep} strokeWidth={width + 3} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - p)} />}
      <path d={d} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - p)} />
      {pts}
    </g>
  );
};
const bez = (x1: number, x2: number, y: number, h: number, u: number) => {
  const P = [[x1, y], [x1, y - h * 1.33], [x2, y - h * 1.33], [x2, y]];
  const m = 1 - u;
  const c = [m * m * m, 3 * m * m * u, 3 * m * u * u, u * u * u];
  return [P.reduce((a, p, i) => a + p[0] * c[i], 0), P.reduce((a, p, i) => a + p[1] * c[i], 0)];
};

// connector curve (S-bend) drawn on
export const Curve: React.FC<{ d: string; t0: number; t1?: number; color?: string; width?: number; len?: number; dur?: number; dash?: string; fade?: number }> = ({
  d, t0, t1 = 1e9, color = C.red, width = 3.5, len = 800, dur = 0.5, dash, fade = 1,
}) => {
  const t = useT();
  const p = outCubic(prog(t, t0, dur));
  const o = vis(t, t0, t1, 0.01, 0.3) * fade;
  if (p <= 0 || o <= 0) return null;
  return dash ? (
    <path d={d} fill="none" stroke={color} strokeWidth={width} strokeDasharray={dash} opacity={o * p} strokeLinecap="round" />
  ) : (
    <path d={d} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - p)} opacity={o} />
  );
};

// vertical attention/probability bar + value label
export const VBar: React.FC<{ x: number; y: number; h: number; w?: number; color: string; label?: string; labelColor?: string; o?: number; labelSize?: number }> = ({
  x, y, h, w = 46, color, label, labelColor = C.grey, o = 1, labelSize = 40,
}) => {
  if (o <= 0) return null;
  const hh = Math.max(h, 7);
  return (
    <>
      <div style={abs(x - w / 2, y, { width: w, height: hh, borderRadius: Math.min(w / 2, hh / 2, 12), background: color, opacity: o })} />
      {label && (
        <div style={abs(x, y + hh + labelSize * 0.25, { transform: 'translateX(-50%)', fontFamily: F.sans, fontWeight: 800, fontSize: labelSize, color: labelColor, opacity: o, whiteSpace: 'nowrap' })}>
          {label}
        </div>
      )}
    </>
  );
};

export { outCubic, prog, inOutCubic, clamp, lerp, pop, vis, outBack };
