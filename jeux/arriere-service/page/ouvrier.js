// Calcule les morceaux du niveau à côté de l'affichage, pour que l'image ne saccade pas.
import { Monde } from './monde.js';
let M; onmessage = ({ data: d }) => { if (d.graine !== undefined) { M = new Monde(d.graine); return } const o = M.morceau(d.cx, d.cz); o.n = d.n; postMessage(o, [o.A.buffer, o.B.buffer, o.E.buffer]); if (Math.random() < .05) M.oublier(d.cx, d.cz, 16) };
