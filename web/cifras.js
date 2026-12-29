import { D, V, f, fecha, pct, pais, tablaDias, comparte, manana } from './base.js?v=1798561422';
const $ = i => document.getElementById(i), esc = s => s.replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
$('tabla').innerHTML = tablaDias();
const plano = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9ñ ]/g, '');
const TODO = { cod: '', nom: 'Colombia', n: D.total, ant: D.antTotal, antHoy: D.antHoy, dif: D.total - D.antHoy };
const lugares = [...Object.entries(D.deps).filter(([c]) => c !== '11').map(([cod, d]) => ({ cod, tipo: 'Departamento', ...d })), ...Object.entries(D.munis).map(([cod, d]) => ({ cod, tipo: cod === '11001' ? 'Distrito Capital' : D.deps[d.dep].nom, ...d }))].map(l => ({ ...l, k: plano(l.nom), dif: l.n - l.antHoy }));
let sel = TODO, modo = 'n', mapa = null;
const cas = n => n === 1 ? 'caso' : 'casos', sg = n => n > 0 ? '+' + f(n) : n < 0 ? '−' + f(-n) : '0', val = l => modo === 'dif' ? sg(l.dif) : f(l[modo]);
// ---------- ficha ----------
function ficha() {
  const l = sel, F = []; let sub;
  if (modo === 'ant') { sub = `${cas(l.ant)} en toda la temporada pasada`; F.push(`Hasta el ${V.corte} iban <b>${f(l.antHoy)}</b>. Esta temporada, a esa fecha, <b>${f(l.n)}</b>.`); }
  else if (modo === 'dif') { sub = l.dif ? `${Math.abs(l.dif) === 1 ? 'caso' : 'casos'} ${l.dif > 0 ? 'más' : 'menos'} que hace un año a esta fecha` : 'Igual que hace un año a esta fecha'; F.push(`Van <b>${f(l.n)}</b>. En la temporada pasada iban <b>${f(l.antHoy)}</b>.`); }
  else { sub = `${cas(l.n)} esta temporada`; if (l.cod && l.n) F.push(`Es el <b>${pct(l.n, D.total)}</b> del total del país.`); F.push(`En la temporada pasada, a esta fecha, ${l.antHoy === 1 ? 'iba' : 'iban'} <b>${f(l.antHoy)}</b>${l.ant ? ` y al cierre fueron <b>${f(l.ant)}</b>` : ''}.`); }
  const dd = l.cod ? l.dias : D.dias.map(d => d[1]), ve = dd && ['12-07', '12-08'].reduce((s, md) => s + (dd[D.dias.findIndex(d => d[0].slice(5) === md)] || 0), 0);
  if (modo === 'n' && ve) F.push(`El 7 y el 8 de diciembre ${ve === 1 ? 'fue' : 'sumaron'} <b>${f(ve)}</b>.`);
  $('ficha').innerHTML = `<p class="lugar">${esc(l.nom)}${l.tipo && l.tipo !== 'Departamento' ? ', ' + esc(l.tipo) : ''}</p><p class="num">${modo === 'dif' && l.dif ? f(Math.abs(l.dif)) : val(l)}</p><p>${sub}</p><p class="comp">${F.join(' ')}</p><button class="ir" id="comp">Compartir este dato</button>`;
  $('comp').onclick = e => comparte('¿Y en mi municipio?', `${l.nom}: ${f(l.n)} ${cas(l.n)} de lesiones por pólvora esta temporada, según el INS, con corte del ${V.corte}.`, e.currentTarget);
}
// ---------- lista ----------
let grupo = 'dep', radio = n => 2.6 + 2.5 * Math.sqrt(n);   // la leyenda usa la misma escala que el mapa
const leyenda = () => $('leyenda').innerHTML = modo === 'dif' ? '<span class="mas">Más casos que hace un año</span><span class="men">Menos</span>' : [1, 20, 90].map(n => `<span class="ci"><i style="width:${radio(n)}px;height:${radio(n)}px"></i>${n}</span>`).join('') + '<span>casos por municipio</span>';
function lista() {
  const L = [...lugares.filter(l => grupo === 'dep' ? l.cod.length === 2 || l.cod === '11001' : l.cod.length === 5 && (sel.cod.length !== 2 || l.dep === sel.cod))].filter(l => l[modo] || (modo === 'dif' && l.n)).sort((a, b) => b[modo] - a[modo] || a.nom.localeCompare(b.nom)), mx = Math.max(...L.map(l => Math.abs(l[modo])));
  $('rank').innerHTML = L.map(l => `<li><button data-c="${l.cod}" ${l.cod === sel.cod ? 'aria-current="true"' : ''}><span>${esc(l.nom)}</span><b>${val(l)}</b><i class="${l[modo] < 0 ? 'neg' : ''}" style="width:${100 * Math.abs(l[modo]) / mx}%"></i></button></li>`).join('');
  $('rank').querySelector('[aria-current]')?.scrollIntoView?.call && ($('rank').scrollTop = Math.max(0, $('rank').querySelector('[aria-current]').offsetTop - 90));
  leyenda();
}
$('rank').onclick = e => { const b = e.target.closest('button'); if (b) { const l = lugares.find(x => x.cod === b.dataset.c); elige(l === sel ? TODO : l); $('rank').querySelector(`[data-c="${b.dataset.c}"]`)?.focus({ preventScroll: true }); } };
document.querySelectorAll('.pes button').forEach(b => b.onclick = () => { grupo = b.dataset.g; document.querySelectorAll('.pes button').forEach(o => o.setAttribute('aria-pressed', o === b)); lista(); $('rank').scrollTop = 0; });
$('tablam').innerHTML = `<table><caption>Casos por municipio. La temporada pasada, a la misma fecha y al cierre.</caption><thead><tr><th scope="col">Municipio</th><th scope="col">Departamento</th><th scope="col">Esta temporada</th><th scope="col">A la misma fecha</th><th scope="col">Al cierre</th></tr></thead><tbody>${lugares.filter(l => l.cod.length === 5).sort((a, b) => b.n - a.n || a.nom.localeCompare(b.nom)).map(l => `<tr><th scope="row">${esc(l.nom)}</th><td>${esc(l.tipo)}</td><td>${l.n}</td><td>${l.antHoy}</td><td>${l.ant}</td></tr>`).join('')}</tbody></table>`;
// ---------- serie diaria ----------
function serie() {
  const g = $('graf'), hay = !sel.cod || sel.dias; $('tserie').textContent = `${sel.nom}, por día de inicio de síntomas`; document.querySelector('.ley .b').hidden = !!sel.cod;
  if (!hay) { g.innerHTML = `<p class="aviso">${sel.n ? 'Con menos de 10 casos no mostramos las fechas: podrían señalar a alguien.' : 'No hay casos registrados esta temporada.'}</p>`; return; }
  const dat = sel.cod ? sel.dias.map((n, i) => [D.dias[i][0], n, null]) : D.dias, w = g.clientWidth, h = g.clientHeight, b = 24, t = 20, mx = Math.max(...dat.map(d => Math.max(d[1] ?? 0, d[2] ?? 0))), cw = w / dat.length, y = n => (h - b - t) * n / mx, an = Math.min(26, cw * .72);
  const rec = (x, n, cl) => n ? `<path d="M${x - an / 2},${h - b}v${-Math.max(0, y(n) - 3)}q0,-3 3,-3h${an - 6}q3,0 3,3v${Math.max(0, y(n) - 3)}z" ${cl}/>` : '';
  const marca = md => ['12-01', '12-08', '12-24', '01-01', '01-16'].includes(md) || (sel.cod && +md.slice(3) % 7 === 1) || (sel.cod && md === D.corte.slice(5));
  let s = `<svg role="img" aria-label="Casos por día. La tabla completa del país está al final de la página.">`;
  if (!sel.cod && manana) {
    const i = D.dias.findIndex(d => d[0] === manana), x0 = i * cw; s += `<rect x="${x0}" y="0" width="${w - x0}" height="${h - b}" fill="#1f1815"/>`;
    // El aviso va en el primer hueco donde no tape una barra ni su cifra; si no hay, no se pone.
    const an2 = 172, alto = 60, choca = X => dat.some((d, k) => { const m = Math.max(d[1] ?? 0, d[2] ?? 0), c = cw * (k + .5); return c + 16 > X && c - 16 < X + an2 && h - b - y(m) - (m === mx ? 20 : 0) < alto; });
    let X = Math.min(x0 + 10, w - an2); while (X <= w - an2 && choca(X)) X += 4;
    if (w > 800 && X <= w - an2) s += `<text x="${X}" y="18" style="fill:#f7f1ea;font-weight:600">Todavía sin datos</text><text x="${X}" y="36">En la temporada pasada,</text><text x="${X}" y="53">estos días sumaron ${V.falta}</text>`;
  }
  dat.forEach((d, i) => { const x = cw * (i + .5), md = d[0].slice(5); s += rec(x, d[2], 'fill="none" stroke="#a08f86" stroke-width="1.3"') + rec(x, d[1], 'fill="#ff6a3d" fill-opacity=".92"'); if (marca(md)) s += `<text x="${x}" y="${h - 6}" text-anchor="${i === 0 ? 'start' : i === dat.length - 1 ? 'end' : 'middle'}" ${i === 0 ? `dx="${-an / 2}"` : ''}>${+md.slice(3)} ${md[0] === '0' ? 'ene' : 'dic'}</text>`; if (Math.max(d[1] ?? 0, d[2] ?? 0) === mx) s += `<text x="${x}" y="${h - b - y(mx) - 6}" text-anchor="middle" style="fill:#f7f1ea;font-weight:600">${f(mx)}</text>`; });
  g.innerHTML = s + `<line x1="0" x2="${w}" y1="${h - b + .5}" y2="${h - b + .5}" stroke="#5a463d"/></svg>`;
  const glo = document.createElement('div'); glo.className = 'glo'; glo.hidden = true; g.append(glo);
  g.onpointermove = e => { const r = g.getBoundingClientRect(), i = Math.min(dat.length - 1, Math.max(0, Math.floor((e.clientX - r.left) / cw))), d = dat[i]; glo.hidden = false; glo.innerHTML = `<b>${fecha(d[0])}</b><br>${d[1] === null ? 'Sin datos aún' : `${f(d[1])} esta temporada`}${d[2] === null ? '' : `<br>${f(d[2])} la temporada pasada`}`; glo.style.left = Math.min(w - 95, Math.max(95, cw * (i + .5))) + 'px'; glo.style.top = Math.max(4, h - b - y(Math.max(d[1] ?? 0, d[2] ?? 0)) - 24) + 'px'; }; g.onpointerleave = () => glo.hidden = true;
}
function elige(l, mover = true) { sel = l; $('busca').value = l.cod ? l.nom : ''; $('todo').hidden = !l.cod; cierra(); ficha(); lista(); serie(); history.replaceState(null, '', l.cod ? '#' + l.cod : location.pathname); mapa?.elige(l, mover); }
// ---------- buscador ----------
const inp = $('busca'), ops = $('ops'); let act = 0, res = [];
const cierra = () => { ops.hidden = true; inp.setAttribute('aria-expanded', 'false'); inp.removeAttribute('aria-activedescendant'); };
function marcaOp() { [...ops.children].forEach((e, i) => e.setAttribute('aria-selected', i === act)); if (res.length) { inp.setAttribute('aria-activedescendant', 'op' + act); ops.children[act].scrollIntoView({ block: 'nearest' }); } }
function busca() { const q = plano(inp.value).trim(); if (!q) return cierra(); res = lugares.filter(l => l.k.includes(q)).sort((a, b) => (b.k.startsWith(q) - a.k.startsWith(q)) || b.n - a.n).slice(0, 30); act = 0; ops.innerHTML = res.length ? res.map((l, i) => `<li role="option" id="op${i}">${esc(l.nom)}<small>${esc(l.tipo)}</small></li>`).join('') : '<li>Sin registros en estas dos temporadas</li>'; ops.hidden = false; inp.setAttribute('aria-expanded', 'true'); marcaOp(); }
inp.oninput = busca; inp.onfocus = () => { inp.select(); };
inp.onkeydown = e => { if (e.key === 'Escape') return cierra(); if (ops.hidden || !res.length) return; if (e.key === 'ArrowDown') act = (act + 1) % res.length; else if (e.key === 'ArrowUp') act = (act - 1 + res.length) % res.length; else if (e.key === 'Enter') { elige(res[act]); return; } else return; e.preventDefault(); marcaOp(); };
ops.onpointerdown = e => { e.preventDefault(); const li = e.target.closest('[role=option]'); if (li) elige(res[+li.id.slice(2)]); }; inp.onblur = cierra; $('todo').onclick = () => { elige(TODO); inp.focus(); };
document.querySelectorAll('.modo button').forEach(b => b.onclick = () => { modo = b.dataset.m; document.querySelectorAll('.modo button').forEach(o => o.setAttribute('aria-pressed', o === b)); ficha(); lista(); mapa?.modo(); });
// ---------- quiénes ----------
const bloque = (t, o, nota, orden, tot = D.total) => { let e = Object.entries(o).filter(x => x[1]); if (!orden) e.sort((a, b) => (/^(Otros?|Sin dato)$/.test(a[0]) - /^(Otros?|Sin dato)$/.test(b[0])) || b[1] - a[1]); const mx = Math.max(...e.map(x => x[1])); return `<div><h3>${t}</h3>${e.map(([k, n]) => `<div class="fila"><span>${k === 'J.Pirotécnico exhibición/evento' ? 'Juego pirotécnico de evento' : k[0] === '6' ? '60 años o más' : /^\d/.test(k) ? k.match(/\((.*)\)/)[1].replace(/^./, c => c.toUpperCase()) : k}<b>${f(n)}<small>${pct(n, tot)}</small></b></span><i style="width:${100 * n / mx}%"></i></div>`).join('')}${nota ? `<p class="nota">${nota}</p>` : ''}</div>`; };
$('quien').innerHTML = bloque('Edad', D.edad, `${V.menores} son menores de 18 años.`, 1) + bloque('Sexo', D.sexo) + bloque('Actividad', D.actividad) + bloque('Artefacto', { ...D.artefacto, 'Sin dato': (D.artefacto['Sin dato'] || 0) - D.artefactoVacio }, D.artefactoVacio ? `Otros ${D.artefactoVacio} casos no tienen este campo y el INS no los cuenta en el porcentaje.` : '', 0, D.total - D.artefactoVacio);
elige(lugares.find(l => l.cod === location.hash.slice(1)) || TODO, false); addEventListener('resize', serie); document.fonts.ready.then(serie);
addEventListener('hashchange', () => elige(lugares.find(l => l.cod === location.hash.slice(1)) || TODO));
// ---------- mapa ArcGIS ----------
try {
  for (let i = 0; !window.$arcgis && i < 150; i++) await new Promise(r => setTimeout(r, 100));
  const [EMap, MapView, GL, Graphic, Basemap, TileLayer, Extent, RU, Point] = await window.$arcgis.import(['@arcgis/core/Map.js', '@arcgis/core/views/MapView.js', '@arcgis/core/layers/GraphicsLayer.js', '@arcgis/core/Graphic.js', '@arcgis/core/Basemap.js', '@arcgis/core/layers/TileLayer.js', '@arcgis/core/geometry/Extent.js', '@arcgis/core/core/reactiveUtils.js', '@arcgis/core/geometry/Point.js']);
  const sr = { wkid: 4326 }, capaD = new GL(), capaM = new GL(), geo = {}; for (const [id, , d] of await pais()) geo[id] = { type: 'polygon', spatialReference: sr, rings: d.split('M').filter(Boolean).map(r => { const a = r.replace('Z', '').trim().split(' ').map(p => { const [x, y] = p.split(',').map(Number); return [(x - 440) / 50 - 72.929, 4.1135 - (y - 460) / 50]; }); a.push(a[0]); return a; }) };
  const view = new MapView({ container: 'mapa', map: new EMap({ basemap: new Basemap({ baseLayers: [new TileLayer({ url: 'https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer', opacity: .5 })] }), layers: [capaD, capaM] }), extent: new Extent({ xmin: -79.4, ymin: -4.4, xmax: -66.6, ymax: 12.8, spatialReference: sr }), constraints: { minZoom: 4, maxZoom: 10, snapToZoom: false, rotationEnabled: false }, popupEnabled: false, padding: { top: matchMedia('(max-width:860px)').matches ? 0 : 58 }, background: { color: '#0f0c0b' }, ui: { components: ['zoom'] } });
  view.ui.move('zoom', 'bottom-right'); const lejos = () => !(view.zoom > 6.6), R = n => lejos() ? 2.6 + 2.5 * Math.sqrt(n) : 6 + 3.4 * Math.sqrt(n), depto = id => id === '11' ? '25' : id, gD = {}, gM = {};
  // Rótulos en HTML: los del SDK se cortan en el borde de sus teselas.
  let rot = []; const caja = document.createElement('div'); caja.className = 'rotulos'; caja.setAttribute('aria-hidden', 'true'); $('mapa').after(caja);
  const ubica = () => rot.forEach(({ e, x, iz, d }) => { const p = view.ready && view.toScreen(new Point({ longitude: x.xy[0], latitude: x.xy[1] })); e.hidden = !p; if (p) e.style.transform = `translate(${p.x + (iz ? -d : d)}px,${p.y}px) translate(${iz ? '-100%' : '0'},-50%)`; });
  RU.watch(() => view.extent, ubica); view.when(ubica);
  const tono = v => modo === 'dif' ? (v === 0 ? [40, 32, 28, .8] : v > 0 ? [255, 106, 61, .16 + .5 * Math.min(1, v / 30)] : [120, 170, 200, .12 + .4 * Math.min(1, -v / 30)]) : v === 0 ? [22, 16, 14, .9] : [255, 96, 48, .1 + .5 * Math.min(1, Math.sqrt(v / 110))];
  radio = R; mapa = { modo() { leyenda(); capaD.removeAll(); capaM.removeAll(); 
      for (const [id, g] of Object.entries(geo)) { const e = D.deps[id], v = !e ? 0 : modo === 'dif' ? e.n - e.antHoy : e[modo], s = sel.cod === id; capaD.add(gD[id] = new Graphic({ geometry: g, attributes: { cod: id === '11' ? '11001' : id }, symbol: { type: 'simple-fill', color: modo === 'ant' ? tono(v / 2.4) : tono(v), outline: { color: s ? [255, 235, 215, 1] : [255, 160, 120, .4], width: s ? 2.2 : .7 } } })); }
      const l = lugares.filter(x => x.cod.length === 5 && (x[modo] || x.cod === sel.cod)).sort((a, b) => Math.abs(b[modo]) - Math.abs(a[modo]));
      capaM.addMany(l.map(x => { const s = x.cod === sel.cod; return new Graphic({ geometry: { type: 'point', longitude: x.xy[0], latitude: x.xy[1] }, attributes: { cod: x.cod }, symbol: { type: 'simple-marker', size: R(Math.abs(x[modo])) * (s ? 1.15 : 1) + 'px', color: x[modo] < 0 ? [140, 190, 220, s ? 1 : .75] : x[modo] ? [255, 190, 130, s ? 1 : .78] : [0, 0, 0, 0], outline: { color: s ? '#fff' : [70, 22, 10, .9], width: s ? 2.4 : .8 } } }); }));
      const dp = sel.cod.length === 2, r = []; for (const x of dp ? l.filter(o => o.dep === sel.cod) : l) { if (r.length === 5) break; if (r.every(o => Math.abs(o.xy[1] - x.xy[1]) > (dp ? .22 : .75) || Math.abs(o.xy[0] - x.xy[0]) > (dp ? 1.4 : 4))) r.push(x); } const el = sel.cod.length === 5 && l.find(x => x.cod === sel.cod); if (el) { for (let q = r.length; q--;) if (Math.abs(r[q].xy[1] - el.xy[1]) < .3 && Math.abs(r[q].xy[0] - el.xy[0]) < 1.2) r.splice(q, 1); r.push(el); } rot = [...new Set(r)].map(x => { const e = document.createElement('span'); e.textContent = `${x.nom.replace(/, D\. C\.$/, '')} ${val(x)}`; return { e, x, iz: x.xy[0] < -75.3 && x.nom !== 'Barranquilla', d: R(Math.abs(x[modo])) * .67 + 6 }; }); caja.replaceChildren(...rot.map(o => o.e)); ubica(); },
    elige(l, mover) { this.modo(); if (!mover) return; const o = { animate: !matchMedia('(prefers-reduced-motion:reduce)').matches, duration: 900 }; view.goTo(!l.cod ? new Extent({ xmin: -79.4, ymin: -4.4, xmax: -66.6, ymax: 12.8, spatialReference: sr }) : l.cod.length === 5 ? { center: l.xy, zoom: 8 } : gD[l.cod].geometry.extent.expand(1.25), o).catch(() => {}); } };
  mapa.elige(sel, false); view.when(() => sel.cod && mapa.elige(sel, true));
  let k = lejos(); RU.watch(() => view.stationary, q => { if (q && k !== lejos()) { k = lejos(); mapa.modo(); } });
  view.on('click', async e => { const h = await view.hitTest(e, { include: [capaM, capaD] }); const c = h.results[0]?.graphic?.attributes?.cod, l = lugares.find(x => x.cod === c); if (l) elige(l, l.cod.length === 2 || view.zoom < 6.5); });
  const glo = document.createElement('div'); glo.className = 'glo mg'; glo.hidden = true; $('mapa').append(glo); let turno = 0;
  if (matchMedia('(hover:hover)').matches) view.on('pointer-move', async e => { const t = ++turno, h = await view.hitTest(e, { include: [capaM, capaD] }); if (t !== turno) return; const l = lugares.find(x => x.cod === h.results[0]?.graphic?.attributes?.cod); view.container.style.cursor = l ? 'pointer' : ''; glo.hidden = !l; if (!l) return; glo.innerHTML = `<b>${esc(l.nom)}</b><br>${f(l.n)} ${cas(l.n)} esta temporada<br>${f(l.antHoy)} hace un año, a esta fecha`; glo.style.left = Math.min(view.width - 115, Math.max(115, e.x)) + 'px'; glo.style.top = (e.y < 110 ? e.y + 96 : e.y - 14) + 'px'; });
  view.on('pointer-leave', () => { turno++; glo.hidden = true; });
  if (matchMedia('(pointer:coarse)').matches) view.navigation.browserTouchPanEnabled = false;
  view.navigation.actionMap && (view.navigation.actionMap.mouseWheel = matchMedia('(max-width:860px)').matches ? 'none' : 'zoom'); window.VISTA = view;
} catch (e) { console.error('mapa', e); $('falla').hidden = false; }
