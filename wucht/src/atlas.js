// Bildtafel für Trümmer: alles selbst gezeichnet, 4 x 4 Felder zu je 128 Punkten
export const TILE = { ziegel: 0, stein: 1, holz: 2, splitter: 3, metall: 4, glas: 5, fleisch: 6, fleisch2: 7, knochen: 8, rippe: 9, auge: 10, arm: 11, schaedel: 12, zahn: 13, darm: 14, farbe: 15 };
export function makeAtlas() {
  const S = 128, cv = document.createElement('canvas'); cv.width = cv.height = S * 4; const c = cv.getContext('2d');
  const T = (n, f) => { c.save(); c.translate((n % 4) * S + S / 2, (n >> 2) * S + S / 2); c.lineWidth = 9; c.lineJoin = c.lineCap = 'round'; c.strokeStyle = '#000'; f(); c.restore(); };
  const poly = (p, col, st = 1) => { c.beginPath(); p.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); c.fillStyle = col; c.fill(); if (st) c.stroke(); };
  const ell = (x, y, a, b, col, st = 1, r = 0) => { c.beginPath(); c.ellipse(x, y, a, b, r, 0, 7); c.fillStyle = col; c.fill(); if (st) c.stroke(); };
  T(0, () => { poly([[-52, -26], [44, -28], [52, -8], [48, 28], [-30, 28], [-52, 12]], '#c8553a'); poly([[-46, -20], [42, -22], [44, -10], [-46, -8]], '#ec8a63', 0); c.fillStyle = 'rgba(0,0,0,.22)'; c.fillRect(-26, 14, 68, 9); });
  T(1, () => { poly([[-44, 6], [-24, -38], [22, -44], [48, -8], [32, 38], [-18, 44]], '#8f98ab'); poly([[-24, -32], [20, -38], [36, -12], [-6, -8]], '#c5cddb', 0); });
  T(2, () => { poly([[-54, -15], [40, -17], [54, -3], [36, 3], [50, 17], [-54, 15]], '#b0713a'); c.strokeStyle = 'rgba(60,28,8,.6)'; c.lineWidth = 4; c.beginPath(); c.moveTo(-44, -4); c.lineTo(30, -6); c.moveTo(-44, 6); c.lineTo(26, 7); c.stroke(); });
  T(3, () => { poly([[-52, -5], [10, -13], [54, 0], [8, 9]], '#d9a063'); });
  T(4, () => { poly([[-40, -30], [30, -38], [46, 6], [14, 36], [-36, 26]], '#aab6c8'); poly([[-34, -24], [28, -31], [32, -18], [-34, -10]], '#eef4fb', 0); ell(-14, 10, 7, 7, '#3b4354', 0); ell(16, 4, 7, 7, '#3b4354', 0); });
  T(5, () => { c.lineWidth = 6; poly([[-40, 28], [-6, -46], [42, 22]], 'rgba(170,235,255,.85)'); poly([[-18, 14], [-4, -24], [6, 10]], 'rgba(255,255,255,.9)', 0); });
  const meat = (a) => { poly(a, '#b3122a'); c.fillStyle = '#e8485a'; c.beginPath(); c.ellipse(-8, -10, 24, 12, -.4, 0, 7); c.fill(); c.fillStyle = 'rgba(255,205,205,.85)'; c.beginPath(); c.ellipse(-14, -14, 9, 4, -.4, 0, 7); c.fill(); };
  T(6, () => { meat([[-46, -6], [-26, -36], [12, -40], [44, -14], [38, 24], [2, 40], [-36, 28]]); ell(16, 14, 13, 13, '#fff3e0'); ell(16, 14, 5, 5, '#c0364a', 0); });
  T(7, () => { meat([[-40, 10], [-34, -26], [4, -34], [40, -22], [46, 10], [14, 32], [-18, 28]]); c.strokeStyle = '#6d0616'; c.lineWidth = 5; c.beginPath(); c.moveTo(4, 8); c.lineTo(28, 2); c.moveTo(0, 18); c.lineTo(20, 16); c.stroke(); });
  const bone = (w) => { c.beginPath(); c.moveTo(-w, -8); c.arc(-w - 6, -14, 12, .6, 4.2, true); c.arc(-w - 6, 14, 12, 2.2, 5.6, true); c.lineTo(w, 8); c.arc(w + 6, 14, 12, 3.7, 1, true); c.arc(w + 6, -14, 12, 5.3, 2.6, true); c.closePath(); };
  T(8, () => { for (const [l, col] of [[26, '#000'], [13, '#fff3dc']]) { c.strokeStyle = c.fillStyle = col; c.lineWidth = l; c.beginPath(); c.moveTo(-32, 0); c.lineTo(32, 0); c.stroke(); const r = l === 26 ? 18 : 11; for (const x of [-38, 38]) for (const y of [-10, 10]) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } } });
  T(9, () => { for (const [l, col] of [[24, '#000'], [11, '#fff3dc']]) { c.strokeStyle = col; c.lineWidth = l; c.beginPath(); c.arc(0, 26, 44, 3.5, 5.9); c.stroke(); } });
  T(10, () => { c.strokeStyle = '#000'; c.lineWidth = 17; c.beginPath(); c.moveTo(-20, 6); c.quadraticCurveTo(-40, 30, -52, 14); c.stroke(); c.strokeStyle = '#d3283f'; c.lineWidth = 8; c.stroke(); c.lineWidth = 9; c.strokeStyle = '#000'; ell(6, 0, 34, 34, '#fff'); ell(16, -2, 16, 16, '#2fa8e0', 0); ell(18, -2, 8, 8, '#000', 0); ell(8, -14, 6, 6, '#fff', 0); });
  T(11, () => { c.lineWidth = 9; c.beginPath(); c.roundRect(-34, -17, 66, 34, 17); c.fillStyle = '#fff'; c.fill(); c.stroke(); ell(38, 0, 21, 21, '#fff'); ell(-38, 0, 12, 18, '#b3122a'); ell(-40, 0, 5, 7, '#fff3dc', 0); });
  T(12, () => { c.beginPath(); c.arc(0, -8, 42, 2.6, .55); c.lineTo(24, 42); c.lineTo(-24, 42); c.closePath(); c.fillStyle = '#fff3dc'; c.fill(); c.stroke(); ell(-16, -4, 12, 14, '#000', 0); ell(17, -4, 12, 14, '#000', 0); poly([[0, 10], [-7, 22], [7, 22]], '#000', 0); c.lineWidth = 5; c.beginPath(); for (const x of [-10, 0, 10]) { c.moveTo(x, 28); c.lineTo(x, 40); } c.stroke(); });
  T(13, () => { poly([[-22, -30], [22, -30], [4, 42]], '#fffbe8'); });
  T(14, () => { const p = () => { c.beginPath(); c.moveTo(-46, 10); c.bezierCurveTo(-30, -50, -10, 50, 6, 0); c.bezierCurveTo(18, -44, 34, 34, 48, -8); }; for (const [l, col] of [[32, '#000'], [19, '#e06a78'], [6, '#f9b7bd']]) { c.strokeStyle = col; c.lineWidth = l; p(); c.stroke(); } });
  T(15, () => { c.beginPath(); c.roundRect(-40, -30, 80, 60, 20); c.fillStyle = '#fff'; c.fill(); c.stroke(); c.fillStyle = 'rgba(0,0,0,.18)'; c.fillRect(-34, 8, 68, 16); });
  return cv;
}
// weiche Partikelbilder: Tropfen, Glut, Rauch, Strich
export function makeDots() {
  const S = 64, cv = document.createElement('canvas'); cv.width = S * 4; cv.height = S; const c = cv.getContext('2d');
  c.fillStyle = '#fff'; c.beginPath(); c.arc(32, 32, 22, 0, 7); c.fill();
  let g = c.createRadialGradient(96, 32, 2, 96, 32, 30); g.addColorStop(0, '#fff'); g.addColorStop(.35, 'rgba(255,255,255,.85)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(64, 0, 64, 64);
  for (const [x, y, r] of [[150, 34, 15], [168, 26, 16], [172, 40, 13], [158, 42, 13], [156, 24, 12]]) { c.fillStyle = 'rgba(255,255,255,.75)'; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }
  g = c.createLinearGradient(194, 0, 254, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(1, '#fff'); c.fillStyle = g; c.beginPath(); c.moveTo(194, 32); c.lineTo(250, 27); c.arc(250, 32, 5, -1.6, 1.6); c.closePath(); c.fill();
  return cv;
}
