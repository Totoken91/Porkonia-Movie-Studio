// Conduite : vitesse, direction, tranchées qui secouent. Aucun affichage.
import { VEHICULES } from './donnees.js'; import { deplace } from './pose.js';
export function avance(m, c, gaz, dir, dt) {
  const V = VEHICULES[c.t], q = Math.round(c.z) * (m.n + 1) + Math.round(c.x), route = m.terre[q] > .5 || m.pave[q] > .3 || m.pontY(c.x, c.z) !== null, trou = m.troue(c.x, c.z), eau = m.eau(c.x, c.z) && m.pontY(c.x, c.z) === null;
  const veut = (gaz < 0 ? gaz * .45 : gaz) * V.v * (route ? 1 : .74) * (trou ? .35 : 1) * (eau ? .4 : 1); c.v += (veut - c.v) * Math.min(1, dt * (gaz * c.v < 0 || !gaz ? 3 : 1.5)); if (!gaz && Math.abs(c.v) < .15) c.v = 0;
  c.a -= dir * V.tourne * dt * Math.max(-1, Math.min(1, c.v / 3.5)); c.dir = (c.dir || 0) + (dir - (c.dir || 0)) * Math.min(1, dt * 8); const x = c.x, z = c.z; c.y0 = c.y; deplace(m, c, -Math.sin(c.a) * c.v * dt, -Math.cos(c.a) * c.v * dt, V.r);
  const d = Math.hypot(c.x - x, c.z - z), veutD = Math.abs(c.v) * dt; if (veutD > .01 && d < veutD * .5) { c.choc = Math.abs(c.v); c.v *= .35; } else c.choc = 0;
  const y = m.appui(c.x, c.z, c.y, .9); c.y += (y - c.y) * Math.min(1, dt * 12); const s = Math.sin(c.a), k = Math.cos(c.a), h = e => m.appui(c.x - s * e, c.z - k * e, c.y + .4, .9); c.tang = (c.tang || 0) + (Math.atan2(h(.8) - h(-.8), 1.6) - (c.tang || 0)) * Math.min(1, dt * 9); c.trou = trou; return d;
}
