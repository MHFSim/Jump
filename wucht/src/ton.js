// Schwere Geräusche mit ZzFX: einmal berechnet, dann über den Ton-Weg des Spiels abgespielt
import { ZZFX } from 'zzfx';
try { ZZFX.audioContext.close(); } catch (e) {}
//        Lautst. Streu Freq  An   Halt Aus  Form Kurve Gleit . . . Wdh Rausch Mod Bit Verz Halt Abf Trem Filter
const D = {
  schlag:  [2.2, .08, 95,  0,   .03, .16, 4, 2.2, -4,  0, 0, 0, 0, 1.4, 0, .1, 0, .6, .03],
  wumms:   [2.8, .05, 48,  0,   .1,  .5,  4, 1.5, -1.2,0, 0, 0, 0, 1.8, 0, .3, .02,.7, .08],
  matsch:  [1.9, .2,  190, .01, .05, .22, 4, .6,  -7,  0, 0, 0, .02,2.6, 9, .1, 0, .6, .05],
  knochen: [1.6, .2,  620, 0,   .01, .07, 2, 2.6, -18, 0, -260,.02,.03,.5,0, .1, 0, .7, .02],
  mauer:   [2.4, .1,  72,  0,   .08, .42, 4, 1.1, -.6, 0, 0, 0, .04,2.2, 0, .4, .03,.6, .1],
  holz:    [1.8, .15, 230, 0,   .02, .15, 3, 1.8, -9,  0, 0, 0, .03,1.1, 0, .2, 0, .6, .03],
  metall:  [1.3, .1,  820, 0,   .03, .34, 2, 2.2, -1,  0, 140,.03,.02,.2, 31,.1, .02,.5, .06],
  bruell:  [2.6, .06, 74,  .08, .42, .42, 2, 2.8, -.5, .1,0, 0, .05,1.2, 7, .2, .03,.8, .1, .45],
  quiek:   [.7,  .35, 760, .01, .03, .1,  2, 1.6, 9,   -3,0, 0, 0,  .3, 12, .1, 0, .6, .02],
  biss:    [1.1, .25, 300, 0,   .01, .06, 4, 1.4, -12, 0, 0, 0, 0,  1,  0,  .2, 0, .6, .02],
  boss:    [3.2, .02, 36,  .01, .5,  1.4, 4, 1.2, -.12,0, 0, 0, .09,2.4, 0, .5, .08,.8, .3]
};
const S = {}, last = {}, buf = {};
export function vorbereiten() { for (const k in D) if (!S[k]) { S[k] = [0, 1].map(() => Float32Array.from(ZZFX.buildSamples(...D[k]))); return true; } return false; }
export function ton(ac, out, k, vol = 1, rate = 1) {
  if (!ac || ac.state !== 'running' || !D[k]) return; const t = ac.currentTime; if (t - (last[k] ?? -1) < .045) return; last[k] = t;
  try { if (!S[k]) while (!S[k] && vorbereiten()); const i = Math.random() * 2 | 0, key = k + i; if (!buf[key] || buf[key].ac !== ac) { const b = ac.createBuffer(1, S[k][i].length, ZZFX.sampleRate); b.getChannelData(0).set(S[k][i]); buf[key] = { ac, b }; }
    const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = buf[key].b; s.playbackRate.value = rate * (.92 + Math.random() * .16); g.gain.value = .3 * vol; s.connect(g); g.connect(out); s.start(); } catch (e) {}
}
