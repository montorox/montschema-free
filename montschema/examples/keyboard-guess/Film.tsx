// Example film: "How your keyboard guesses the next word" (about 40 s). Every beat sits on a spoken word: at('phrase').
// Record script.txt yourself (or with any AI voice), then: words.py -> mix.py -> render. See README.md in this folder.
import React from 'react';
import { AbsoluteFill, Audio, staticFile } from 'remotion';
import { Scenes, SceneDef } from '../../engine/Stage';
import { makeCues, Word } from '../../engine/cues';
import { C, F } from '../../engine/theme';
import { useT, vis, pop, landScale, landOp, countUp, prog, outCubic } from '../../engine/anim';
import { layoutChips, ChipRow, StepDisc, Label, Big, DarkPill, Capsule, Arc, VBar, Curve } from '../../engine/elements';
import words from '../../../public/keyboard-guess/audio/words.json';

const WD = words as Word[];
const { at, end } = makeCues(WD);
const VO_END = WD.slice(-1)[0].e;
export const DUR = VO_END + 2.5;

// cue times (all from the voice-over)
const T = {
  type: at('Type'), phone: at('on your phone'), three: at('three words'), notRandom: at('Not random'), guesses: at('Guesses'),
  how: at('Here is how'), s1: at('Step one'), splits: at('splits'), tokens: at('called tokens'),
  see: at('See', at('called tokens')), you: at('You', at('called tokens')), atW: at('At', at('called tokens')), the: at('The', at('called tokens')),
  s2: at('Step two'), looks: at('looks back'), matter: at('matter most'), next: at('next word'), atLot: at('a lot'), seeLittle: at('matters a little'),
  s3: at('Step three'), every: at('every word it knows'), office: at('Office'), party: at('Party'), gym: at('Gym'), top: at('top three'),
  pick: at('if you pick'), remembers: at('it remembers'), tomorrow: at('Tomorrow'), climbs: at('climbs to the top'),
  mind: at("isn't reading"), habits: at('counting your habits'),
};

const TYPED = ['see', 'you', 'at', 'the'];
const typedAt = [at('see'), at('you'), at('at', at('see')), at('the', at('see'))];

// scene 1: a text field with the typed words, and three suggestion slots waiting
const SlotBar: React.FC<{ t0: number; fill?: (i: number, t: number) => string }> = ({ t0, fill }) => {
  const t = useT();
  return (
    <>
      {[0, 1, 2].map((i) => {
        const p = pop(t, t0 + i * 0.12);
        if (p <= 0) return null;
        const x = 960 + (i - 1) * 330;
        const txt = fill ? fill(i, t) : '';
        return (
          <div key={i} style={{ position: 'absolute', left: x - 145, top: 680, width: 290, height: 96, borderRadius: 48, background: '#E2E5E3',
            border: `3px solid ${C.ink}`, opacity: landOp(p), transform: `scale(${landScale(p)})`, display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontFamily: F.serif, fontSize: 56, color: txt === '?' ? C.grey : C.ink }}>{txt}</div>
        );
      })}
    </>
  );
};

const s1: SceneDef = {
  id: 'field', t0: 0, t1: T.s1, bg: 'cream', dots: 1, cam: [[0, 960, 540, 1], [T.how - 0.4, 960, 560, 1.06, 1.2]],
  render: (t) => {
    const boxes = layoutChips(TYPED, 92, 960, 460);
    return {
      svg: <rect x={470} y={380} width={980} height={160} rx={32} fill="none" stroke={C.ink} strokeWidth={3} opacity={vis(t, T.type - 0.2)} />,
      html: (
        <>
          <Label x={480} y={330} text="your phone" t0={T.phone} size={44} color={C.grey} anchor="left" />
          <ChipRow words={TYPED} boxes={boxes} size={92} state={(i, tt) => ({ show: tt >= typedAt[i] - 0.05 ? 1 : 0, red: i === 3 && tt < T.three ? 1 : 0, ghost: 0 })} />
          <SlotBar t0={T.three} fill={(i, tt) => (tt < T.guesses ? '?' : ['office', 'party', 'gym'][i])} />
          <Capsule x={960} y={880} w={360} text="not random" t0={T.notRandom} t1={T.guesses - 0.1} />
          <Label x={960} y={900} text="guesses" t0={T.guesses} size={110} color={C.red} />
          <Label x={960} y={220} text="how does it pick?" t0={T.how} size={84} />
        </>
      ),
    };
  },
};

// scene 2: step one, tokens light up as they are spoken
const tokBoxes = layoutChips(TYPED, 120, 960, 520);
const tokRed = [T.see, T.you, T.atW, T.the];
const s2: SceneDef = {
  id: 'tokens', t0: T.s1 - 0.3, t1: T.s2, bg: 'cream', dots: 0, traces: 1, inFx: 'whip', cam: [[0, 960, 540, 1]],
  render: (t) => ({
    html: (
      <>
        <StepDisc x={190} y={170} n={1} t0={T.s1} label="tokens" labelT={T.tokens} />
        <ChipRow words={TYPED} boxes={tokBoxes} size={120} state={(i, tt) => ({ show: tt >= T.splits + i * 0.12 ? 1 : 0, red: tt >= tokRed[i] - 0.05 ? 1 : 0, ghost: 0, read: tt > tokRed[i] + 0.6 ? 1 : 0 })} />
        {tokBoxes.map((b, i) => (
          <Label key={i} x={b.cx} y={700} text={`#${[812, 345, 290, 262][i]}`} t0={T.tokens + 0.1 + i * 0.1} size={46} color={C.grey} italic={false} family={F.mono} type={false} />
        ))}
      </>
    ),
  }),
};

// scene 3: step two, the next word looks back at every token (attention arcs)
const attWords = [...TYPED, '?'];
const attBoxes = layoutChips(attWords, 110, 960, 640);
const qx = attBoxes[4].cx;
const s3: SceneDef = {
  id: 'attention', t0: T.s2 - 0.3, t1: T.s3, bg: 'cream', dots: 1, inFx: 'whip', cam: [[0, 960, 540, 1]],
  render: (t) => ({
    svg: (
      <>
        {[1, 3].map((i) => <Arc key={i} x1={qx} x2={attBoxes[i].cx} y={attBoxes[i].top - 6} h={110 + (4 - i) * 40} t0={T.looks + 0.1 * i} width={3} color={C.greyBar} />)}
        <Arc x1={qx} x2={attBoxes[0].cx} y={attBoxes[0].top - 6} h={260} t0={T.looks} width={t > T.seeLittle ? 5 : 3} color={t > T.seeLittle ? C.redHi : C.greyBar} dots={t > T.seeLittle ? 1 : 0} />
        <Arc x1={qx} x2={attBoxes[2].cx} y={attBoxes[2].top - 6} h={170} t0={T.looks + 0.2} width={t > T.atLot ? 9 : 3} color={t > T.atLot ? C.red : C.greyBar} dots={t > T.atLot ? 2 : 0} />
      </>
    ),
    html: (
      <>
        <StepDisc x={190} y={170} n={2} t0={T.s2} label="attention" labelT={T.matter} />
        <ChipRow words={attWords} boxes={attBoxes} size={110} state={(i, tt) => ({ show: i < 4 || tt >= T.looks - 0.15 ? 1 : 0, red: (i === 4 && tt >= T.next) || (i === 2 && tt >= T.atLot) ? 1 : 0, ghost: i === 4 ? 1 : 0 })} />
        <Label x={attBoxes[2].cx} y={820} text="a lot" t0={T.atLot + 0.3} size={64} color={C.red} />
        <Label x={attBoxes[0].cx} y={820} text="a little" t0={T.seeLittle + 0.3} size={56} color={C.grey} />
      </>
    ),
  }),
};

// scene 4: step three, every known word gets a score; the top three show; your pick changes tomorrow's order
const VOCAB = ['office', 'party', 'gym', 'airport', 'game', 'station', 'end', 'beach', 'top', 'door', 'hospital', 'corner'];
const BASE = 880, MAXH = 520;
const bar = (t: number, i: number) => {
  const t0 = [T.office, T.party, T.gym][i];
  const v0 = [31, 12, 8][i];
  const v1 = [24, 10, 38][i];
  const a = countUp(t, t0, 0.55, v0);
  return t < T.climbs ? a : countUp(t, T.climbs - 0.1, 0.7, v1, v0);
};
const s4: SceneDef = {
  id: 'scores', t0: T.s3 - 0.3, t1: T.mind, bg: 'cream', dots: 0, traces: 1, inFx: 'whip', cam: [[0, 960, 540, 1], [T.pick - 0.3, 1000, 540, 1.04, 0.9]],
  render: (t) => {
    const fade = 1 - vis(t, T.office - 0.3, 1e9, 0.4);
    return {
      html: (
        <>
          <StepDisc x={190} y={170} n={3} t0={T.s3} label="scores" labelT={T.every - 0.2} />
          {VOCAB.map((w, i) => (
            <Label key={w} x={420 + (i % 6) * 220} y={330 + Math.floor(i / 6) * 90} text={w} t0={T.every + i * 0.05} size={50} color={C.grey} italic={false} type={false} opacity={fade} />
          ))}
          {[0, 1, 2].map((i) => {
            const t0 = [T.office, T.party, T.gym][i];
            if (t < t0 - 0.1) return null;
            const v = bar(t, i); const h = (v / 40) * MAXH; const x = 700 + i * 260;
            const red = (i === 0 && t < T.pick) || (i === 2 && t >= T.pick);
            return (
              <React.Fragment key={i}>
                <VBar x={x} y={BASE - h} h={h} w={120} color={red ? C.red : C.greyBar} label={['office', 'party', 'gym'][i]} labelColor={C.ink} labelSize={46} />
                <Big x={x} y={BASE - h - 70} text={`${Math.round(v)}%`} t0={t0} size={72} color={red ? C.red : C.ink} />
              </React.Fragment>
            );
          })}
          {t > T.top && t < T.pick && (
            <div style={{ position: 'absolute', left: 540, top: 250, width: 840, height: 740, borderRadius: 40, border: `5px solid ${C.red}`, opacity: vis(t, T.top, T.pick - 0.1, 0.12), transform: `scale(${landScale(pop(t, T.top))})` }} />
          )}
          <Label x={960} y={190} text="top three" t0={T.top} t1={T.pick - 0.1} size={70} color={C.red} />
          <DarkPill x={1220} y={300} text="you pick it" t0={T.pick + 0.25} t1={T.tomorrow - 0.1} size={44} />
          <Label x={1500} y={460} text="remembered" t0={T.remembers} t1={T.tomorrow - 0.1} size={64} color={C.red} />
          <Label x={960} y={190} text="tomorrow" t0={T.tomorrow} size={90} />
        </>
      ),
    };
  },
};

// scene 5: the turn, on charcoal
const s5: SceneDef = {
  id: 'habits', t0: T.mind - 0.3, t1: DUR, bg: 'charcoal', inFx: 'dip', cam: [[0, 960, 540, 1], [T.habits + 0.5, 960, 560, 1.08, 2.6]],
  render: (t) => {
    const strike = outCubic(prog(t, end('mind') + 0.05, 0.3));
    return {
      svg: strike > 0 ? <Curve d="M 560 440 L 1360 440" t0={end('mind') + 0.05} color={C.redHi} width={10} dur={0.3} /> : null,
      html: (
        <>
          <Label x={960} y={430} text="reading your mind" t0={T.mind} size={110} color={C.white} cps={30} />
          <Label x={960} y={660} text="counting your habits" t0={T.habits} size={130} color="#FC4042" cps={30} />
        </>
      ),
    };
  },
};

export const Film: React.FC = () => (
  <AbsoluteFill>
    <Scenes scenes={[s1, s2, s3, s4, s5]} />
    <Audio src={staticFile('keyboard-guess/audio/mix.wav')} />
  </AbsoluteFill>
);
