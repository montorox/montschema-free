// Render many stills of one composition with a single bundle, then a labelled contact sheet.
//   node tools/stills.mjs <CompId> <outDir> <sec> [sec ...]    (seconds, film time)
// Sheet: <outDir>/sheet.jpg (4 columns, each frame 480x270 with its time).
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path';
const [id, out, ...secs] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts'), onProgress: () => {} });
process.on('exit', () => { try { fs.rmSync(serveUrl, { recursive: true, force: true }); } catch {} });
const composition = await selectComposition({ serveUrl, id });
const files = [];
for (const s of secs.map(Number)) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(s * 30));
  const f = path.join(out, `t${s.toFixed(2).padStart(7, '0')}.jpg`);
  await renderStill({ composition, serveUrl, output: f, frame, imageFormat: 'jpeg', jpegQuality: 80, scale: 0.5 });
  files.push([f, s]);
}
// contact sheet with ffmpeg: scale each to 480x270, label with time, tile 4 wide
const lab = files.map(([f, s], i) => {
  const o = path.join(out, `_l${i}.jpg`);
  execFileSync('python3', ['-c', `
from PIL import Image, ImageDraw
im=Image.open(${JSON.stringify(f)}).convert('RGB').resize((480,270)); d=ImageDraw.Draw(im)
d.rectangle((0,0,92,22),fill='black'); d.text((5,5),'${s.toFixed(1)}s',fill='white'); im.save(${JSON.stringify(o)})`]);
  return o;
});
execFileSync('python3', ['-c', `
from PIL import Image
fs=${JSON.stringify(lab)}; n=len(fs); c=4; r=(n+c-1)//c
sh=Image.new('RGB',(c*480,r*270),'white')
for i,f in enumerate(fs): sh.paste(Image.open(f),((i%c)*480,(i//c)*270))
sh.save(${JSON.stringify(path.join(out, 'sheet.jpg'))},quality=82)`]);
lab.forEach((f) => fs.unlinkSync(f));
fs.rmSync(serveUrl, { recursive: true, force: true });   // bundles copy public/ (~1 GB): never leave them in TMPDIR
console.log('sheet', path.join(out, 'sheet.jpg'));
