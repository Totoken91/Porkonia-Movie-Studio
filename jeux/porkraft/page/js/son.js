// Tous les sons sont fabriqués à la volée, rien n'est enregistré.
export class Son {
  constructor() { this.vol = .6; this.c = null; this.boucles = {}; }
  ouvre() { if (this.c) { this.c.resume?.(); return; } try { const C = this.c = new (window.AudioContext || window.webkitAudioContext)(); this.g = C.createGain(); this.g.gain.value = this.vol; const k = C.createDynamicsCompressor(); this.g.connect(k); k.connect(C.destination); const n = C.sampleRate * 2, b = this.bb = C.createBuffer(1, n, C.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; this.boucle('vent', 300, .5, 0); this.boucle('ruisseau', 1100, .7, 0); this.boucle('fuite', 2600, .8, 0); this.boucle('robinet', 760, 3, 0); this.boucle('chaudron', 210, 5, 0); } catch { this.c = null; } }
  volume(v) { this.vol = v; if (this.g) this.g.gain.value = v; }
  boucle(n, f, q, v) { const C = this.c, s = C.createBufferSource(); s.buffer = this.bb; s.loop = true; const b = C.createBiquadFilter(); b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q; const g = C.createGain(); g.gain.value = v; s.connect(b); b.connect(g); g.connect(this.g); s.start(0, Math.random()); this.boucles[n] = g; }
  niveau(n, v) { const g = this.boucles[n]; if (g) g.gain.setTargetAtTime(v, this.c.currentTime, .15); }
  bruit(f, q, d, v, t = 0, type = 'bandpass', f2) { const C = this.c; if (!C) return; const t0 = C.currentTime + t, s = C.createBufferSource(); s.buffer = this.bb; const b = C.createBiquadFilter(); b.type = type; b.frequency.setValueAtTime(f, t0); if (f2) b.frequency.exponentialRampToValueAtTime(f2, t0 + d); b.Q.value = q; const g = C.createGain(); g.gain.setValueAtTime(v, t0); g.gain.exponentialRampToValueAtTime(.001, t0 + d); s.connect(b); b.connect(g); g.connect(this.g); s.start(t0, Math.random() * 1.5, d + .05); }
  note(f, d, v, t = 0, type = 'triangle', f2) { const C = this.c; if (!C) return; const t0 = C.currentTime + t, o = C.createOscillator(); o.type = type; o.frequency.setValueAtTime(f, t0); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t0 + d); const g = C.createGain(); g.gain.setValueAtTime(.0001, t0); g.gain.exponentialRampToValueAtTime(v, t0 + .006); g.gain.exponentialRampToValueAtTime(.0005, t0 + d); o.connect(g); g.connect(this.g); o.start(t0); o.stop(t0 + d + .05); }
  cuivre(n = 0) { const b = 520 * 2 ** ((n % 8) * 2 / 12); for (const [k, v, d] of [[1, .2, .28], [2.76, .12, .2], [5.4, .07, .12]]) this.note(b * k, d, v, 0, 'sine'); this.bruit(3200, 2, .05, .35); }
  bois() { this.note(190, .09, .3, 0, 'triangle', 120); this.bruit(900, 1.5, .07, .5); this.bruit(700, 2, .05, .3, .09); }
  pierre() { this.bruit(420, 1, .13, .9); this.bruit(1800, 2, .05, .25, .02); this.note(95, .12, .3, 0, 'sine', 60); }
  tuile() { this.note(880, .06, .12, 0, 'triangle', 640); this.bruit(2400, 3, .06, .4); }
  pelle() { this.bruit(700, .8, .16, .8, 0, 'bandpass', 320); this.bruit(2600, 1, .05, .2); }
  tasse() { this.bruit(240, .8, .14, 1, 0, 'lowpass', 90); this.note(80, .1, .35, 0, 'sine', 50); }
  non() { this.note(150, .12, .14, 0, 'square', 110); }
  choix() { this.note(620, .035, .06, 0, 'square'); }
  prend(n = 0) { this.note(520 * 2 ** (Math.min(14, n) / 12), .08, .13, 0, 'triangle'); }
  epi() { this.bruit(3600, 1, .07, .22); }
  piece(n = 1) { for (let k = 0; k < Math.min(3, n); k++) { this.note(1320, .07, .08, k * .07, 'square'); this.note(1760, .16, .08, k * .07 + .05, 'square'); } }
  pas(d) { d === 'pave' ? this.bruit(1300, 1.4, .05, .16) : d === 'bois' ? this.bruit(520, 2, .07, .28) : this.bruit(380, .9, .08, .2); }
  coule() { for (let k = 0; k < 9; k++) this.note(260 + Math.random() * 420, .09, .1, k * .07 + Math.random() * .03, 'sine', 500 + Math.random() * 500); }
  fanfare(g = 0) { const M = g ? [[0, 0], [4, .1], [7, .2], [12, .3], [7, .45], [12, .55], [16, .7], [19, .85]] : [[0, 0], [4, .09], [7, .18], [12, .29]]; for (const [n, t] of M) { const f = 392 * 2 ** (n / 12); this.note(f, .3, .12, t, 'sawtooth'); this.note(f * 1.006, .3, .1, t, 'square'); this.note(f / 2, .3, .1, t, 'triangle'); } }
  groin(h = 1) { const C = this.c; if (!C) return; const t = C.currentTime, o = C.createOscillator(), g = C.createGain(), f = C.createBiquadFilter(); o.type = 'sawtooth'; o.frequency.setValueAtTime(105 * h, t); o.frequency.linearRampToValueAtTime(165 * h, t + .08); o.frequency.linearRampToValueAtTime(85 * h, t + .24); f.type = 'bandpass'; f.frequency.value = 620 * h; f.Q.value = 2.5; const l = C.createOscillator(), lg = C.createGain(); l.frequency.value = 34; lg.gain.value = .22; l.connect(lg); lg.connect(g.gain); g.gain.setValueAtTime(.3, t); g.gain.setTargetAtTime(0, t + .17, .04); o.connect(f); f.connect(g); g.connect(this.g); o.start(t); l.start(t); o.stop(t + .4); l.stop(t + .4); }
  alerte() { for (let k = 0; k < 2; k++) { this.note(740, .14, .12, k * .32, 'square'); this.note(560, .14, .12, k * .32 + .15, 'square'); } }
  bip(f = 660, d = .12) { this.note(f, d, .18, 0, 'square'); }
  oiseau() { const f = 2400 + Math.random() * 1400; for (let k = 0; k < 3 + Math.random() * 3; k++) this.note(f, .07, .025, k * .11, 'sine', f * (1.1 + Math.random() * .25)); }
  grillon() { for (let k = 0; k < 4; k++) this.note(4200, .03, .018, k * .055, 'sine'); }
}
