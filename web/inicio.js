import { D, V, f, fecha, pais, top, comparte } from './base.js?v=1798561177';
document.getElementById('comparte').onclick = e => comparte('Diciembre en cenizas', `${V.total} casos de lesiones por pólvora en Colombia, según el INS, con corte del ${V.corte}.`, e.currentTarget);
if (!D.dias.some(d => d[1] === null)) { const t = document.querySelector('#falta .t'); t.querySelector('h2').innerHTML = `Del 1 de diciembre<br><em>al ${V.corte}</em>`; t.querySelector('p').innerHTML = `El INS registró <b>${V.total}</b> casos. En la temporada pasada, a la misma fecha, fueron <b>${V.antHoy}</b>.`; }
const cv = document.getElementById('c'), x = cv.getContext('2d'), quieto = matchMedia('(prefers-reduced-motion:reduce)').matches;
let s0 = 11; const R = () => (s0 = s0 * 16807 % 2147483647) / 2147483647;
const baraja = n => { const a = [...Array(n).keys()]; for (let i = n; i-- > 1;) { const j = Math.floor(R() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const N = D.total, sig = D.dias.filter(d => d[1] === null), G = sig.reduce((s, d) => s + d[2], 0), T = N + G;
// Cada escena usa su propio orden barajado: una brasa no conserva su municipio al pasar al calendario.
const oMapa = baraja(N), oDia = baraja(N), oEdad = baraja(N), oMira = baraja(N), fase = Float32Array.from({ length: T }, () => R() * 6.283), dem = Float32Array.from({ length: T }, () => R());
const azar = Float32Array.from({ length: N * 2 }, () => R());
const deps = (await pais()).map(([id, , d]) => [id, new Path2D(d)]);
const proy = ([lo, la]) => { let X = 440 + (lo + 72.929) * 50, Y = 460 - (la - 4.1135) * 50; if (lo < -80) { X += 150; Y += 60; } return [X, Y]; };
const brillo = (c1, c2, nucleo) => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), h = g.createRadialGradient(32, 32, 0, 32, 32, 32); h.addColorStop(0, c1); h.addColorStop(.22, c1); h.addColorStop(.3, c2); h.addColorStop(1, 'rgba(255,60,10,0)'); g.fillStyle = h; g.fillRect(0, 0, 64, 64); return c; };
const S = [brillo('#ffe3b8', 'rgba(255,110,40,.42)'), brillo('#ff8a4c', 'rgba(255,80,20,.34)'), brillo('#e8482a', 'rgba(255,50,10,.28)')];
const vacio = document.createElement('canvas'); vacio.width = vacio.height = 32; { const g = vacio.getContext('2d'); g.strokeStyle = '#d9b8a6'; g.lineWidth = 4; g.beginPath(); g.arc(16, 16, 11, 0, 7); g.stroke(); }
const EDADES = Object.entries(D.edad).filter(e => /^\d/.test(e[0])).sort().map(([k, n]) => [k[0] === '6' ? '60 años o más' : k.match(/\((.*)\)/)[1], n, +k[0] < 4]); const sinEdad = N - EDADES.reduce((s, e) => s + e[1], 0); if (sinEdad) EDADES.push(['Sin dato', sinEdad, false]);
const ACTIV = [['Observador', D.actividad.Observador, true], ['Manipulación', D.actividad['Manipulación'], false]]; ACTIV.push(['Transporte, venta, almacenamiento y otras', N - ACTIV[0][1] - ACTIV[1][1], false]);
document.getElementById('tedades').textContent = EDADES.map(e => `${e[0]}: ${e[1]}`).join('. ');
let W, H, m, esc = [], M, zona, ejes = {};
const secs = [...document.querySelectorAll('main .p')], I = Object.fromEntries(secs.map((s, i) => [s.dataset.e, i])), txt = secs.map(s => s.querySelector('.t'));
function columnas(dias, area) { // dias: [cantidad], devuelve posiciones por persona
  const [X, Y, w, h] = area, cw = w / dias.length, mx = Math.max(...dias); let k = 1, c; for (; k < 60; k++) { c = cw * .86 / k; if (Math.ceil(mx / k) * c <= h) break; } c = Math.min(c, 13);
  const out = [], tope = []; dias.forEach((n, d) => { const cx = X + cw * (d + .5); for (let j = 0; j < n; j++) { const fi = Math.floor(j / k), en = Math.min(k, n - fi * k); out.push([cx + (j % k - (en - 1) / 2) * c, Y + h - c * (fi + .5), c * .34]); } tope.push([cx, Y + h - Math.ceil(n / k) * c]); });
  return { out, tope, cw, base: Y + h };
}
const disco = (n, cx, cy, sep) => Array.from({ length: n }, (_, i) => { const r = sep * Math.sqrt(i + .5), a = i * 2.39996; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; });
function arma() {
  const d = Math.min(devicePixelRatio || 1, 2); W = innerWidth; H = innerHeight; cv.width = W * d; cv.height = Math.round(cv.clientHeight * d); x.setTransform(d, 0, 0, d, 0, 0); m = W <= 760;
  zona = m ? [16, 86, W - 32, H * .46] : [W * .44, 60, W * .54, H - 100];
  const [zx, zy, zw, zh] = zona, cx = zx + zw / 2, cy = zy + zh / 2, e = Math.min(zw / 640, zh / 860); M = { e, x: cx - 432 * e, y: cy - 456 * e };
  const nueva = () => { const a = new Float32Array(T * 5); for (let i = N; i < T; i++) { a[i * 5] = W * dem[i]; a[i * 5 + 1] = H + 60; } return a; }; // x, y, radio, alfa, temblor
  const pon = (a, i, X, Y, r, al, t = 1) => { a[i * 5] = X; a[i * 5 + 1] = Y; a[i * 5 + 2] = r; a[i * 5 + 3] = al; a[i * 5 + 4] = t; };
  const E = secs.map(nueva);
  for (let i = 0; i < N; i++) { const u = azar[i * 2], v = azar[i * 2 + 1]; pon(E[I.inicio], i, W * (m ? .05 : .3) + u * W * (m ? .9 : .68), H * 1.05 - v * v * H * .9, 1.1 + 1.5 * dem[i], .75 * dem[i], 9);
    }
  const puntos = []; top.forEach(t => { const [px, py] = proy(t.xy); disco(t.n, px, py, t.n > 1 ? 2.75 : 0).forEach(p => { puntos.push(p); }); });
  const r = Math.max(1.15, 1.75 * e); oMapa.forEach((i, k) => { const X = M.x + puntos[k][0] * e, Y = M.y + puntos[k][1] * e; pon(E[I.mapa], i, X, Y, r, 1, .3); });
  const act = D.dias.filter(q => q[1] !== null), area = k => { const u = txt[k].lastElementChild, y = Math.max(H * (m ? .42 : .4), u.offsetTop + u.offsetHeight + 46), b = H * (k === I.falta ? (m ? .79 : .83) : .88); return m ? [16, y, W - 32, b - y] : [W * .05, y, W * .9, b - y]; };
  let q = columnas(act.map(z => z[1]), area(I.dias)); ejes[I.dias] = { ...q, dias: act.map(z => [z[0], z[1]]) }; oDia.forEach((i, k) => { const [X, Y, rr] = q.out[k], pico = Y; pon(E[I.dias], i, X, Y, rr, 1, .15); });
  // Filas de puntos: una por grupo, con las encendidas a plena luz.
  const filas = (e, orden, gs) => { const [zx, zy, zw, zh] = m ? zona : [W * .5, 104, W * .45, H - 150], mx = Math.max(...gs.map(g => g[1])), hueco = m ? 21 : 34; let c = 0, K = 1; for (let k = 1; k < 24; k++) { const t = Math.min(13, zw / Math.ceil(mx / k), (zh / gs.length - hueco) / k); if (t > c) { c = t; K = k; } }
    const alto = gs.length * (K * c + hueco), y0 = zy + (zh - alto) / 2; let q = 0; ejes[e] = { filas: [] }; gs.forEach(([nom, n, on], g) => { const y = y0 + g * (K * c + hueco); ejes[e].filas.push([nom, n, on, zx, y + hueco - 9]); for (let j = 0; j < n; j++) pon(E[e], orden[q++], zx + c * (Math.floor(j / K) + .5), y + hueco + c * (j % K + .5), c * .33, on ? 1 : .2, .15); }); };
  filas(I.edades, oEdad, EDADES); filas(I.actividad, oMira, ACTIV);
  for (let i = 0; i < N; i++) { const o = E[I.actividad]; pon(E[I.fosforo], i, o[i * 5], o[i * 5 + 1] + H * .1 * dem[i], 1, 0, 4); pon(E[I.animales], i, W * azar[i * 2], H * (.2 + azar[i * 2 + 1]), 1, 0, 4); }
  const b = Math.min(zw, zh) * .24, nm = D.fosforo.muertes.length; for (let k = 0; k < nm; k++) { const g = nm > 1 ? 2 * k / (nm - 1) - 1 : 0; pon(E[I.fosforo], k, cx + b * g, cy - b * .5 * g, m ? 3.6 : 5, 1, 1.5); }
  q = columnas(D.dias.map(z => z[1] ?? z[2]), area(I.falta)); ejes[I.falta] = { ...q, dias: D.dias.map(z => [z[0], z[1] ?? z[2], z[1] === null]) }; const viv = q.out.slice(0, N), fut = q.out.slice(N);
  oDia.forEach((i, k) => pon(E[I.falta], i, ...viv[k].slice(0, 3), 1, .15)); fut.forEach(([X, Y, rr], k) => { const i = N + k; pon(E[I.falta], i, X, Y, rr * 1.15, .95, 0); });
  esc = E; medir();
}
let centros = []; const medir = () => centros = secs.map(s => { const r = s.getBoundingClientRect(); return r.top + scrollY + r.height / 2; });
const suave = t => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);
function meta() { const y = scrollY + innerHeight / 2; let i = 0; while (i < centros.length - 1 && y > centros[i + 1]) i++; if (i === centros.length - 1 || y <= centros[0]) return y <= centros[0] ? 0 : i; return i + suave(((y - centros[i]) / (centros[i + 1] - centros[i]) - .28) / .44); }
let pos = 0, antes = 0;
const cerca = i => Math.max(0, 1 - Math.abs(pos - i) * 2.6);
function rotulo(t, X, Y, al, peso = 500, tam = 14, alinea = 'center', color = '247,241,234') { x.font = `${peso} ${tam}px 'Avenir Next', Figtree, sans-serif`; x.textAlign = alinea; x.fillStyle = `rgba(${color},${al})`; x.fillText(t, X, Y); }
function pinta(t) {
  const dt = Math.min(60, t - antes); antes = t; const z = meta(); pos = quieto ? Math.round(z) : pos + (z - pos) * (1 - Math.exp(-dt / 110)); if (Math.abs(z - pos) < .0005) pos = z;
  txt.forEach((e, i) => { const o = i === 0 && scrollY < 5 ? 1 : Math.max(0, Math.min(1, 1.75 - Math.abs(pos - i) * 4)); e.style.opacity = o; e.style.visibility = o < .02 ? 'hidden' : ''; });
  x.clearRect(0, 0, W, cv.clientHeight);
  const al = cerca(I.mapa);
  if (al > 0) { x.save(); x.translate(M.x, M.y); x.scale(M.e, M.e); x.lineWidth = .9 / M.e; x.strokeStyle = `rgba(255,150,110,${.34 * al})`; x.fillStyle = `rgba(60,24,14,${.5 * al})`; for (const [id, p] of deps) { x.save(); if (id === '88') x.translate(150, 60); x.fill(p); x.stroke(p); x.restore(); } x.restore(); }
  const i0 = Math.floor(pos), i1 = Math.min(i0 + 1, esc.length - 1), fr = pos - i0, A = esc[i0], B = esc[i1]; x.globalCompositeOperation = 'lighter';
  for (let i = 0; i < T; i++) { const k = i * 5; if (!A[k + 3] && !B[k + 3]) continue; const u = suave((fr - dem[i] * .35) / .65), a = A[k + 3] + (B[k + 3] - A[k + 3]) * u; if (a < .01) continue;
    const tm = quieto ? 0 : A[k + 4] + (B[k + 4] - A[k + 4]) * u, r = A[k + 2] + (B[k + 2] - A[k + 2]) * u; let X = A[k] + (B[k] - A[k]) * u + Math.sin(t / 900 + fase[i]) * tm, Y = A[k + 1] + (B[k + 1] - A[k + 1]) * u + Math.cos(t / 1100 + fase[i] * 2) * tm - Math.sin(u * 3.1416) * 40 * dem[i];
    if (i0 === 0 && !quieto) { const sube = (1 - u) * ((t / 38 * (.4 + dem[i]) + fase[i] * 200) % (H * 1.1)); Y = Y - sube; if (Y < -10) Y += H * 1.1; }
    if (i < N) { x.globalAlpha = a * (quieto ? 1 : .84 + .16 * Math.sin(t / 420 + fase[i] * 5)); const q = r * 6.4; x.drawImage(S[dem[i] > .72 ? 0 : dem[i] > .3 ? 1 : 2], X - q / 2, Y - q / 2, q, q); }
    else { x.globalAlpha = a; const q = r * 2.9; x.drawImage(vacio, X - q / 2, Y - q / 2, q, q); } }
  x.globalAlpha = 1; x.globalCompositeOperation = 'source-over';
  const c2 = cerca(I.mapa); if (c2 > 0) top.filter(c => c.nom !== 'Ibagué').slice(0, m ? 4 : 5).forEach(c => { const [px, py] = proy(c.xy), izq = px < 360 && c.nom !== 'Barranquilla' ? -1 : 1, dx = (c.n > 50 ? 32 : 20) * M.e + 7; rotulo(`${c.nom.replace(/, D\. C\.$/, '')} ${c.n}`, M.x + px * M.e + izq * dx, M.y + py * M.e + 5, c2, 600, m ? 13 : 16, izq < 0 ? 'right' : 'left'); });
  for (const k of [I.edades, I.actividad]) { const o = cerca(k); if (o) ejes[k].filas.forEach(([nom, n, on, X, Y]) => { rotulo(nom, X, Y, o * (on ? 1 : .7), 500, m ? 13 : 16, 'left'); const w = x.measureText(nom).width; rotulo(f(n), X + w + 10, Y, o * (on ? 1 : .8), 600, m ? 13 : 16, 'left', on ? '255,138,102' : '201,189,180'); }); }
  for (const k of [I.dias, I.falta]) { const o = cerca(k); if (!o) continue; const q = ejes[k]; q.dias.forEach(([iso, n, fut], i) => { const [cx, ty] = q.tope[i], md = iso.slice(5), sal = Math.ceil(q.dias.length / (m ? 4 : 23)); const marca = k === I.dias ? i % sal === 0 || (sal < 8 && i === q.dias.length - 1 && (i % sal) * q.cw > 48) : ['12-01', '12-08', '12-25', '01-01', '01-16'].includes(md) && !(m && md === '01-16');
      if (marca) rotulo(k === I.dias && !m && sal === 1 ? String(+iso.slice(8)) : `${+iso.slice(8)} ${md[0] === '0' ? 'ene' : 'dic'}`, cx, q.base + 24, .75 * o, 500, m ? 12 : 14, i === 0 && k === I.falta ? 'left' : 'center', '201,189,180');
      if (n >= (k === I.dias ? 150 : 165) && !(k === I.falta && md === '12-08')) rotulo(f(n), k === I.dias && (m || q.cw < 40) && (md === '12-07' || md === '12-08') ? cx + (md === '12-07' ? -9 : 9) : cx, ty - 12, o, 600, m ? 14 : 18); }); }
  requestAnimationFrame(pinta);
}
await document.fonts.ready; arma(); addEventListener('resize', arma); addEventListener('load', medir); new ResizeObserver(medir).observe(document.body); pos = meta(); requestAnimationFrame(pinta);
