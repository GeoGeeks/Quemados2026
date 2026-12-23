// Historias, Impacto, Qué hacer y Acerca.
import { D, V, f, pct } from './base.js?v=1798045716';
const $ = i => document.getElementById(i);
const puntos = gs => gs.map(([n, c]) => `<i class="${c}"></i>`.repeat(n)).join('');
if ($('alcohol')) $('alcohol').innerHTML = puntos([[D.menoresConAdultoAlcohol, 'a'], [D.menores - D.menoresConAdultoAlcohol, 'b']]);
if ($('animales')?.classList.contains('tresan')) document.querySelectorAll('#animales [data-g]').forEach(e => { e.querySelector('.pts').innerHTML = puntos(e.dataset.g.split(',').map(g => g.split(':')).map(([n, c]) => [+n, c])); e.querySelector('.pts').setAttribute('aria-hidden', 'true'); });
if ($('grado')) {
  const g = [['Uno', D.grado['Grado Uno']], ['Dos', D.grado['Grado Dos']], ['Tres', D.grado['Grado Tres']]], t = g.reduce((s, x) => s + x[1], 0);
  $('ngrado').textContent = f(t); $('grado').innerHTML = g.map(([k, n], i) => `<div style="flex:${n}" class="g${i}"><b>${pct(n, t)}</b><span>Grado ${k.toLowerCase()}</span></div>`).join('');
}
if ($('campo')) {
  const cv = $('campo'), x = cv.getContext('2d'), N = D.total, L = Object.entries(D.lesion).filter(l => l[1]).sort((a, b) => b[1] - a[1]), quieto = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const P = n => Math.round(100 * n / N) || '<1'; let sel = 0, luz = new Float32Array(N), w, cols, c, vivo = false;
  $('lesiones').innerHTML = L.map(([k, n], i) => `<button aria-pressed="${!i}" data-i="${i}"><span>${k}</span><b>${P(n)} %</b><i style="width:${100 * n / N}%"></i></button>`).join('');
  const mide = () => { const d = Math.min(2, devicePixelRatio || 1); w = cv.parentElement.clientWidth; cols = 31; c = w / cols; const h = Math.ceil(N / cols) * c; cv.style.height = h + 'px'; cv.width = w * d; cv.height = h * d; x.setTransform(d, 0, 0, d, 0, 0); };
  const pinta = () => { x.clearRect(0, 0, w, 9999); let mueve = false; for (let i = 0; i < N; i++) { const o = i < L[sel][1] ? 1 : 0, dl = o - luz[i]; luz[i] = quieto || Math.abs(dl) < .01 ? o : luz[i] + dl * .13; if (luz[i] !== o) mueve = true; const v = luz[i]; x.fillStyle = `rgb(${58 + 197 * v},${42 + 64 * v},${36 + 25 * v})`; x.beginPath(); x.arc(c * (i % cols + .5), c * (Math.floor(i / cols) + .5), c * (.24 + .1 * v), 0, 7); x.fill(); } vivo = mueve; if (mueve) requestAnimationFrame(pinta); };
  const elige = i => { sel = i; $('lesiones').querySelectorAll('button').forEach((b, j) => b.setAttribute('aria-pressed', j === i)); $('pie').innerHTML = `<b>${L[i][0]}:</b> ${f(L[i][1])} de ${V.total} casos`; cv.setAttribute('aria-label', `${L[i][0]}: ${L[i][1]} de ${N} casos`); if (!vivo) { vivo = true; requestAnimationFrame(pinta); } };
  $('lesiones').onclick = e => { const b = e.target.closest('button'); if (b) elige(+b.dataset.i); };
  mide(); elige(0); addEventListener('resize', () => { mide(); pinta(); });
}
