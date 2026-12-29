// Wucht-Modul für Boinkies JUMP: Trümmer (Rapier), Blut/Feuer/Funken (three.quarks auf three), Horden (Yuka), Töne (ZzFX), Wackeln (FastNoiseLite)
import { WebGLRenderer, Scene, OrthographicCamera, CanvasTexture, InstancedBufferGeometry, InstancedBufferAttribute, BufferAttribute, RawShaderMaterial, Mesh, MeshBasicMaterial, NormalBlending, AdditiveBlending, DynamicDrawUsage, Matrix4, Vector4, DoubleSide, NoColorSpace, LinearSRGBColorSpace } from 'three';
import { BatchedRenderer, ParticleSystem, ConstantValue, IntervalValue, ConstantColor, ColorRange, ApplyForce, SizeOverLife, PiecewiseBezier, Bezier, PointEmitter, RenderMode, Vector3, Vector4 as V4, ColorOverLife, Gradient } from 'three.quarks';
import RAPIER from '@dimforge/rapier2d-compat';
import FastNoiseLite from 'fastnoise-lite';
import { makeAtlas, makeDots, TILE } from './atlas.js';
import * as Horde from './horde.js';
import { ton, vorbereiten } from './ton.js';

const MAX = 170, U = 1 / 40, R = Math.random, hex = h => [parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255];
const nz = new FastNoiseLite(7); nz.SetFrequency(.9);
const W = { ok: false, gl: false, phys: false, horde: Horde, ton, vorbereiten, TILE, view: { x: 0, y: 0, w: 400, h: 800 } };
let ren, scene, cam, batch, geo, aPos, aTile, aCol, world, sys = {}, m4 = new Matrix4(), acc = 0; const bods = [], stat = new Map(), kin = new Map();

function initGL() {
  const c = document.createElement('canvas'); ren = new WebGLRenderer({ canvas: c, alpha: true, antialias: false, premultipliedAlpha: true, depth: false, stencil: false, powerPreference: 'high-performance' });
  ren.setClearColor(0, 0); ren.outputColorSpace = LinearSRGBColorSpace; ren.sortObjects = true; ren.autoClear = true; ren.setPixelRatio(1);
  c.addEventListener('webglcontextlost', e => { e.preventDefault(); W.gl = false; }); c.addEventListener('webglcontextrestored', () => { W.gl = true; });
  scene = new Scene(); cam = new OrthographicCamera(0, 1, 1, 0, -100, 100); cam.position.z = 10;
  const at = new CanvasTexture(makeAtlas()), dt = new CanvasTexture(makeDots()); at.colorSpace = dt.colorSpace = NoColorSpace;
  // Trümmer: ein Zeichenaufruf für alle
  geo = new InstancedBufferGeometry(); geo.setAttribute('position', new BufferAttribute(new Float32Array([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0]), 3)); geo.setIndex([0, 1, 2, 0, 2, 3]);
  aPos = new InstancedBufferAttribute(new Float32Array(MAX * 4), 4); aTile = new InstancedBufferAttribute(new Float32Array(MAX), 1); aCol = new InstancedBufferAttribute(new Float32Array(MAX * 4), 4);
  for (const [n, a] of [['iPos', aPos], ['iTile', aTile], ['iCol', aCol]]) { a.setUsage(DynamicDrawUsage); geo.setAttribute(n, a); } geo.instanceCount = 0;
  const mat = new RawShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, side: DoubleSide, uniforms: { map: { value: at } },
    vertexShader: 'precision highp float;uniform mat4 projectionMatrix,viewMatrix;attribute vec3 position;attribute vec4 iPos;attribute float iTile;attribute vec4 iCol;varying vec2 vU;varying vec4 vC;void main(){float s=sin(iPos.z),c=cos(iPos.z);vec2 p=position.xy*iPos.w;p=vec2(p.x*c-p.y*s,p.x*s+p.y*c)+iPos.xy;vec2 t=vec2(mod(iTile,4.),3.-floor(iTile/4.));vU=(t+position.xy+.5)/4.;vC=iCol;gl_Position=projectionMatrix*viewMatrix*vec4(p,0.,1.);}',
    fragmentShader: 'precision mediump float;uniform sampler2D map;varying vec2 vU;varying vec4 vC;void main(){vec4 t=texture2D(map,vU);if(t.a<.02)discard;gl_FragColor=vec4(t.rgb*vC.rgb,t.a*vC.a);}' });
  const mesh = new Mesh(geo, mat); mesh.frustumCulled = false; mesh.renderOrder = 2; scene.add(mesh);
  // Partikel: je Wirkung ein dauerhaftes System, gespeist mit spawn()
  batch = new BatchedRenderer(); scene.add(batch);
  const pm = add => new MeshBasicMaterial({ map: dt, transparent: true, depthTest: false, depthWrite: false, blending: add ? AdditiveBlending : NormalBlending, side: DoubleSide, toneMapped: false });
  const curve = (a, b, c2, d) => new SizeOverLife(new PiecewiseBezier([[new Bezier(a, b, c2, d), 0]])), fade = k => new ColorOverLife(new Gradient([[new Vector3(1, 1, 1), 0], [new Vector3(1, 1, 1), 1]], [[1, 0], [1, k], [0, 1]]));
  const mk = (o) => { const s = new ParticleSystem({ duration: 1e6, looping: true, worldSpace: true, emissionOverTime: new ConstantValue(0), shape: new PointEmitter(), startSpeed: new ConstantValue(0), uTileCount: 4, vTileCount: 1, ...o }); s.emitter.frustumCulled = false; scene.add(s.emitter); batch.addSystem(s); return s; };
  const down = g => new ApplyForce(new Vector3(0, -1, 0), new ConstantValue(g)), col = (a, b) => new ColorRange(new V4(...hex(a), 1), new V4(...hex(b), 1));
  sys.blutRand = mk({ material: pm(0), renderOrder: 3, startLife: new IntervalValue(.45, 1.05), startSize: new IntervalValue(9, 25), startColor: new ConstantColor(new V4(.12, 0, .02, 1)), startTileIndex: new ConstantValue(0), behaviors: [down(1500), curve(1, 1, .8, .1)] });
  sys.blut = mk({ material: pm(0), renderOrder: 4, startLife: new IntervalValue(.4, 1), startSize: new IntervalValue(7, 21), startColor: col('#d3001f', '#8d0016'), startTileIndex: new ConstantValue(0), behaviors: [down(1500), curve(1, 1, .8, .1)] });
  sys.nebel = mk({ material: pm(0), renderOrder: 1, startLife: new IntervalValue(.3, .65), startSize: new IntervalValue(46, 110), startColor: new ColorRange(new V4(.72, 0, .06, .5), new V4(.5, 0, .05, .35)), startTileIndex: new ConstantValue(2), startRotation: new IntervalValue(0, 6), behaviors: [curve(.5, 1, 1.3, 1.5), fade(.2)] });
  sys.rauch = mk({ material: pm(0), renderOrder: 1, startLife: new IntervalValue(.5, 1.2), startSize: new IntervalValue(40, 110), startColor: new ColorRange(new V4(.36, .33, .36, .7), new V4(.66, .62, .6, .55)), startTileIndex: new ConstantValue(2), startRotation: new IntervalValue(0, 6), behaviors: [down(-90), curve(.5, 1, 1.3, 1.6), fade(.25)] });
  sys.feuer = mk({ material: pm(1), renderOrder: 5, startLife: new IntervalValue(.22, .6), startSize: new IntervalValue(50, 130), startColor: col('#ff8a1f', '#ff3b0a'), startTileIndex: new ConstantValue(1), behaviors: [down(-260), curve(1, .9, .5, 0)] });
  sys.funken = mk({ material: pm(1), renderOrder: 6, renderMode: RenderMode.StretchedBillBoard, rendererEmitterSettings: { speedFactor: .035, lengthFactor: 1 }, startLife: new IntervalValue(.2, .6), startSize: new IntervalValue(5, 11), startColor: col('#fff0a0', '#ff9a1f'), startTileIndex: new ConstantValue(1), behaviors: [down(1100), curve(1, 1, .7, 0)] });
  W.gl = true;
}
// n Teilchen ab (x,y); dir/breite in Bogenmaß, v von–bis
function spritz(s, n, x, y, dir, br, v0, v1, st = 8) { if (!W.gl || !s) return; if (s.particleNum > 420) n = Math.min(n, 4); m4.makeTranslation(x, y, 0); const a = s.particleNum; s.spawn(Math.round(n), s.emissionState, m4); for (let i = a; i < s.particleNum; i++) { const p = s.particles[i], w = dir + (R() - .5) * br, v = v0 + R() * (v1 - v0); p.velocity.set(Math.cos(w) * v, Math.sin(w) * v, 0); p.startSpeed = v; p.position.x += (R() - .5) * st; p.position.y += (R() - .5) * st; } }
W.blut = (x, y, n = 14, dir = Math.PI / 2, br = 6.3, v = 620) => { spritz(sys.blutRand, n * .6, x, y, dir, br, v * .2, v); spritz(sys.blut, n, x, y, dir, br, v * .2, v); spritz(sys.nebel, Math.min(6, 1 + n / 7), x, y, dir, br, 20, v * .22, 22); };
W.funken = (x, y, n = 14, dir = Math.PI / 2, br = 6.3, v = 760) => spritz(sys.funken, n, x, y, dir, br, v * .3, v);
W.rauch = (x, y, n = 7, v = 150) => spritz(sys.rauch, n, x, y, Math.PI / 2, 6.3, 20, v, 34);
W.feuer = (x, y, n = 16, v = 360) => { spritz(sys.feuer, n, x, y, Math.PI / 2, 6.3, 20, v, 26); W.funken(x, y, n * .8); W.rauch(x, y, n * .4, 210); };

async function initPhys() { await RAPIER.init(); world = new RAPIER.World({ x: 0, y: -1750 * U }); world.timestep = 1 / 60; W.phys = true; }
const rad = s => Math.max(.06, s * .34 * U);
// Trümmer werfen: art = Feldname oder Liste, vx/vy Grundtempo, st Streuung
W.truemmer = (o) => { if (!W.phys || !W.gl) return; const arts = Array.isArray(o.art) ? o.art : [o.art]; for (let i = 0; i < o.n; i++) { if (bods.length >= MAX) frei(0); const art = arts[i % arts.length], g = (o.g || 26) * (.72 + R() * .56), x = o.x + (R() - .5) * (o.w || 20), y = o.y + (R() - .5) * (o.h || 20), a = R() * 6.28, s = (o.st ?? 300) * R();
    const b = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(x * U, y * U).setRotation(R() * 6.28).setLinvel(((o.vx || 0) * (.5 + R()) + Math.cos(a) * s) * U, ((o.vy ?? 260) * (.5 + R()) + Math.sin(a) * s) * U).setAngvel((R() - .5) * 26).setLinearDamping(.12).setAngularDamping(.4));
    const flat = art === 'ziegel' || art === 'holz' || art === 'splitter' || art === 'knochen' || art === 'arm', d = flat ? RAPIER.ColliderDesc.cuboid(g * .36 * U, Math.max(.05, g * .16 * U)) : RAPIER.ColliderDesc.ball(rad(g));
    const weich = /fleisch|darm|auge|arm/.test(art); world.createCollider(d.setRestitution(weich ? .22 : .38).setFriction(weich ? .9 : .6).setDensity(1).setCollisionGroups(0x00020005), b);
    bods.push({ b, g, tile: TILE[art] ?? 1, col: o.col && (art === 'farbe' || art === 'arm' || o.alle) ? hex(o.col) : [1, 1, 1], t: 0, life: (o.life || 4.5) * (.7 + R() * .6), nass: weich, tr: 0 }); } };
function frei(i) { const q = bods[i]; world.removeRigidBody(q.b); bods.splice(i, 1); }
// Druckwelle schleudert liegende Trümmer weg
W.welle = (x, y, r = 170, f = 900) => { if (!W.phys) return; for (const q of bods) { const p = q.b.translation(), dx = p.x / U - x, dy = p.y / U - y, d = Math.hypot(dx, dy) || 1; if (d > r) continue; const k = (1 - d / r) * f * U; q.b.setLinvel({ x: q.b.linvel().x + dx / d * k, y: q.b.linvel().y + (dy / d * .5 + .8) * k }, true); q.b.setAngvel((R() - .5) * 34, true); } };
// feste Welt: Liste aus [Schlüssel, x0, y0, x1, y1, Tiefe]
W.boden = (list) => { if (!W.phys) return; const da = new Set(); for (const [k, x0, y0, x1, y1, t] of list) { da.add(k); if (stat.has(k)) continue; const pts = new Float32Array([x0 * U, y0 * U, x1 * U, y1 * U, x1 * U, (Math.min(y0, y1) - t) * U, x0 * U, (Math.min(y0, y1) - t) * U]), d = RAPIER.ColliderDesc.convexHull(pts); if (d) stat.set(k, world.createCollider(d.setFriction(.8).setCollisionGroups(0x00010002))); }
  for (const [k, c] of stat) if (!da.has(k)) { world.removeCollider(c, true); stat.delete(k); } };
// bewegte Körper (Spieler, Boss) schieben die Trümmer
W.schieber = (id, x, y, w, h) => { if (!W.phys) return; let q = kin.get(id); if (!q) { const b = world.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation(x * U, y * U)); world.createCollider(RAPIER.ColliderDesc.cuboid(w / 2 * U, h / 2 * U).setCollisionGroups(0x00040002), b); q = { b }; kin.set(id, q); } q.t = 0; const p = q.b.translation(); if (Math.hypot(p.x - x * U, p.y - y * U) > 4) q.b.setTranslation({ x: x * U, y: y * U }, true); else q.b.setNextKinematicTranslation({ x: x * U, y: y * U }); };
W.leeren = () => { while (bods.length) frei(bods.length - 1); for (const c of stat.values()) world.removeCollider(c, false); stat.clear(); for (const q of kin.values()) world.removeRigidBody(q.b); kin.clear(); Horde.leeren(); for (const k in sys) { sys[k].particleNum = 0; } if (W.direkt && ren) ren.clear(); };
W.zahl = () => ({ truemmer: bods.length, teilchen: Object.values(sys).reduce((a, s) => a + s.particleNum, 0), horde: Horde.mobs.length, boden: stat.size, calls: ren ? ren.info.render.calls : 0 });
W.wackel = (t, k) => nz.GetNoise(t * 9, k * 37.7);
W.schritt = (dt) => { if (W.phys) { acc = Math.min(acc + dt, .05); let st = false; while (acc >= 1 / 60) { world.step(); acc -= 1 / 60; st = true; } const v = W.view;
    for (let i = bods.length - 1; i >= 0; i--) { const q = bods[i], p = q.b.translation(); q.t += dt; if (q.t > q.life || p.y / U < v.y - 160 || p.x / U < v.x - 260 || p.x / U > v.x + v.w + 420) { frei(i); continue; }
      if (q.nass && q.t < 1.1 && (q.tr -= dt) < 0) { q.tr = .05; if (Math.hypot(q.b.linvel().x, q.b.linvel().y) > 5) spritz(sys.blut, 1, p.x / U, p.y / U, 0, 6.3, 0, 40, 4); } }
    for (const [id, q] of kin) if ((q.t += dt) > .3) { world.removeRigidBody(q.b); kin.delete(id); } } };
W.malen = (ctx, x, y, w, h, pw, ph, dt) => { if (!W.gl) return; const n = bods.length; let alive = n; for (const k in sys) alive += sys[k].particleNum; if (!alive) { if (W.direkt && W.voll) { W.voll = false; ren.clear(); } return; } W.voll = true; const t0 = performance.now();
  pw = Math.max(2, Math.round(pw)); ph = Math.max(2, Math.round(ph)); const c = ren.domElement; if (c.width !== pw || c.height !== ph) ren.setSize(pw, ph, false);
  const v = W.view; cam.left = v.x; cam.right = v.x + v.w; cam.bottom = v.y; cam.top = v.y + v.h; cam.updateProjectionMatrix();
  for (let i = 0; i < n; i++) { const q = bods[i], p = q.b.translation(), e = Math.min(1, (q.life - q.t) * 2.5), s = q.g * 1.18 * (q.t < .06 ? .5 + q.t * 8 : 1); aPos.setXYZW(i, p.x / U, p.y / U, q.b.rotation(), s); aTile.setX(i, q.tile); aCol.setXYZW(i, q.col[0], q.col[1], q.col[2], e); }
  geo.instanceCount = n; if (n) for (const a of [aPos, aTile, aCol]) a.needsUpdate = true; batch.update(Math.min(dt, .05)); ren.render(scene, cam); if (W.direkt) return; ctx.drawImage(c, x, y, w, h); W.ms = (W.ms || 2) * .96 + (performance.now() - t0) * .04; if (W.ms > 7 && ++W.lahm > 90) W.umschalten(); };
W.lahm = 0; W.umschalten = () => { W.direkt = true; const c = ren.domElement, b = document.getElementById('cv'); c.style.cssText = 'position:fixed;left:0;top:0;width:100vw;height:' + (b.style.height || '100%') + ';pointer-events:none;z-index:1'; b.after(c); };
W.start = async () => { try { initGL(); } catch (e) { W.fehler = 'GL: ' + e; } try { await initPhys(); } catch (e) { W.fehler = (W.fehler || '') + ' PHYS: ' + e; } W.ok = true; return W; };
window.WUCHT = W;
