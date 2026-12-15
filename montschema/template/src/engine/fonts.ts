import { continueRender, delayRender, staticFile } from 'remotion';

const FACES: [string, string, FontFaceDescriptors][] = [
  ['Instrument Serif', 'fonts/InstrumentSerif-Regular.ttf', { style: 'normal' }],
  ['Instrument Serif', 'fonts/InstrumentSerif-Italic.ttf', { style: 'italic' }],
  ['Inter Tight', 'fonts/InterTight.ttf', { weight: '100 900' }],
  ['JetBrains Mono', 'fonts/JetBrainsMono.ttf', { weight: '100 800' }],
];

let started = false;
export const loadFonts = () => {
  if (started || typeof document === 'undefined') return;
  started = true;
  const h = delayRender('fonts', { timeoutInMilliseconds: 120000, retries: 2 });
  Promise.all(
    FACES.map(([fam, url, d]) => {
      const f = new FontFace(fam, `url(${staticFile(url)})`, d);
      return f.load().then((ff) => document.fonts.add(ff));
    }),
  )
    .then(() => continueRender(h))
    .catch((e) => {
      console.error(e);
      continueRender(h);
    });
};

// text width in px, measured with the real font (fonts are loaded before any frame renders)
const cache = new Map<string, number>();
let ctx: CanvasRenderingContext2D | null = null;
export const measure = (text: string, font: string) => {
  const k = font + '|' + text;
  const c = cache.get(k);
  if (c !== undefined) return c;
  if (!ctx) ctx = document.createElement('canvas').getContext('2d');
  ctx!.font = font;
  const w = ctx!.measureText(text).width;
  if (document.fonts.check(font)) cache.set(k, w);
  return w;
};
