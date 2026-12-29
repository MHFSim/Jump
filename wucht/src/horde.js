// Horden mit Yuka: jeder Gegner sucht den Spieler und hält Abstand zu den anderen
import { EntityManager, Vehicle, SeekBehavior, SeparationBehavior, WanderBehavior, Vector3 } from 'yuka';
const em = new EntityManager(), ziel = new Vector3(); export const mobs = [];
export function rufen(o) { const v = new Vehicle(); v.updateOrientation = false; v.updateNeighborhood = true; v.neighborhoodRadius = o.fly ? 46 : 34; v.mass = .5; v.maxSpeed = o.sp; v.maxForce = 900; v.position.set(o.x, o.fly ? o.y : 0, 0);
  const s = new SeekBehavior(ziel), a = new SeparationBehavior(); s.weight = 1; a.weight = o.fly ? 5200 : 3800; v.steering.add(s); v.steering.add(a); if (o.fly) { const w = new WanderBehavior(26, 40, 60); w.weight = .35; v.steering.add(w); }
  em.add(v); const m = Object.assign({ v, x: o.x, y: o.y, vy: 0, vx: 0, t: 0, cl: 0 }, o); mobs.push(m); return m; }
export function weg(m) { const i = mobs.indexOf(m); if (i >= 0) mobs.splice(i, 1); em.remove(m.v); }
export function leeren() { while (mobs.length) weg(mobs[mobs.length - 1]); }
export function lenken(dt, tx, ty) { if (!mobs.length) return; ziel.set(tx, 0, 0); for (const m of mobs) { if (m.fly) { ziel.y = ty; break; } }
  for (const m of mobs) { m.v.active = !m.cl; m.v.position.z = 0; m.v.velocity.z = 0; if (!m.fly) { m.v.position.y = 0; m.v.velocity.y = 0; } }
  em.update(Math.min(dt, .05)); for (const m of mobs) { if (m.cl) continue; m.v.velocity.z = 0; m.v.position.z = 0; m.vx = m.v.velocity.x; m.x = m.v.position.x; if (m.fly) { m.y = m.v.position.y; m.vy = m.v.velocity.y; } } }
