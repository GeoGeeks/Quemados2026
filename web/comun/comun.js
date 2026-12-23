// Datos y textos del sitio. Ninguna cifra del INS se escribe a mano.
const base = new URL('.', import.meta.url);
export const D = await (await fetch(new URL('datos.json', base), { cache: 'no-cache' })).json();
export const pais = () => fetch(new URL('pais.json', base)).then(r => r.json());
export const f = n => n >= 10000 ? n.toLocaleString('es-CO') : String(n).replace(/\B(?=(\d{3})+$)/g, '.');
const MES = ['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'];
export const fecha = (iso, anio) => { const [a, m, d] = iso.split('-').map(Number); return `${d} de ${MES[m - 1]}${anio ? ' de ' + a : ''}`; };
export const pct = (a, b) => (100 * a / b).toFixed(1).replace('.', ',') + ' %';
const act = D.dias.filter(d => d[1] !== null), sig = D.dias.filter(d => d[1] === null);
const de = md => D.dias.find(d => d[0].slice(5) === md);
export const manana = sig[0]?.[0];
const lista = Object.entries(D.munis).map(([cod, m]) => ({ cod, ...m }));
export const top = lista.filter(m => m.n).sort((a, b) => b.n - a.n);
export const V = {
  total: f(D.total), nmun: f(D.nmun), boletin: D.boletin, corte: fecha(D.corte), corteA: fecha(D.corte, 1), anio: D.corte.slice(0, 4),
  hora: D.hora === '14:00' ? '2:00 p. m.' : D.hora, menores: f(D.menores), menoresP: pct(D.menores, D.total), peques: f(D.edad['1. Primera infancia (0 a 5 años)'] || 0),
  mirando: f(D.actividad.Observador), mirandoP: pct(D.actividad.Observador, D.total), manipulaba: f(D.actividad['Manipulación']),
  hospital: f(Object.entries(D.hospital).find(([k]) => /spital/i.test(k))?.[1] || 0), amput: f(D.lesion['Amputación']), quem: f(D.lesion.Quemadura), lacer: f(D.lesion['Laceración']),
  contu: f(D.lesion['Contusión']), ocular: f(D.lesion['Daño ocular']), oido: f(D.lesion['Daño auditivo']), fract: f(D.lesion.Fracturas), totes: f(D.artefacto.Totes),
  velitas: f(de('12-07')[1] + de('12-08')[1]), velitasP: pct(de('12-07')[1] + de('12-08')[1], D.total), unos: f(top.filter(m => m.n === 1).length),
  alcM: f(D.menoresConAdultoAlcohol), alcA: f(D.adultosAlcohol), cero: D.fallecidosConteo ? f(D.fallecidosConteo) : 'cero', ndep: f(Object.entries(D.deps).filter(([c, d]) => c !== '11' && d.n).length), antHoy: f(D.antHoy), antTotal: f(D.antTotal),
  falta: f(sig.reduce((s, d) => s + d[2], 0)), manana: manana ? fecha(manana) : '', ene1: f(de('01-01')[2]), dic31: f(de('12-31')[2]), nav: f(de('12-24')[2] + de('12-25')[2]),
  ene: D.corte.slice(5) >= '12-01' ? `El 1 de enero fueron ${f(de('01-01')[2])}.` : '',
  loque: D.corte.slice(5) >= '12-01' && D.corte.slice(5) < '12-25' ? 'Falta Navidad y falta Año Nuevo.' : D.corte.slice(5) >= '12-25' ? 'Falta Año Nuevo.' : 'La temporada todavía no termina.',
  fosN: f(D.fosforo.muertes.length), fosC: f(D.fosforo.casos), fosQ: D.fosforo.muertes.map(([e, u, x]) => `${x === 'Mujer' ? 'una niña' : 'un niño'} de ${e} ${String(u).toLowerCase()}`).join(' y ').replace(/^./, c => c.toUpperCase()) + '.',
  amputP: Math.round(100 * D.lesion['Amputación'] / D.total) + ' %', quemP: Math.round(100 * D.lesion.Quemadura / D.total) + ' %', lacerP: Math.round(100 * D.lesion['Laceración'] / D.total) + ' %', ocularP: Math.round(100 * D.lesion['Daño ocular'] / D.total) + ' %', manipP: pct(D.actividad['Manipulación'], D.total), d7: f(de('12-07')[1]), d8: f(de('12-08')[1]),
  mujeres: f(D.sexo.Femenino), hombres: f(D.sexo.Masculino), hospitalP: pct(Object.entries(D.hospital).find(([k]) => /spital/i.test(k))?.[1] || 0, D.total), alcAP: pct(D.adultosAlcohol, D.total - D.menores), adultos: f(D.total - D.menores),
  exterior: f(D.antExterior), consulta: new Date(D.consulta).toLocaleString('es-CO', { timeZone: 'America/Bogota', day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit' }),
  top1: `${top[0].nom.replace(/, D\. C\.$/, '')}, ${top[0].n}`, top2: `${top[1].nom}, ${top[1].n}`, top3: `${top[2].nom}, ${top[2].n}`,
};
export const llena = (raiz = document) => raiz.querySelectorAll('[data-v]').forEach(e => { if (!(e.dataset.v in V)) throw Error('Falta ' + e.dataset.v); e.textContent = V[e.dataset.v]; });
export const tablaDias = () => `<table><caption>Casos por día, según el tablero del INS</caption><thead><tr><th scope="col">Día</th><th scope="col">Esta temporada</th><th scope="col">La anterior</th></tr></thead><tbody>${D.dias.map(d => `<tr><th scope="row">${fecha(d[0])}</th><td>${d[1] ?? 'Sin dato aún'}</td><td>${d[2]}</td></tr>`).join('')}</tbody></table>`;
export async function comparte(titulo, texto, boton) {
  const url = location.href;
  try { if (navigator.share && matchMedia('(pointer:coarse)').matches) return await navigator.share({ title: titulo, text: texto, url }); await navigator.clipboard.writeText(`${texto} ${url}`); const t = boton.textContent; boton.textContent = 'Copiado'; setTimeout(() => boton.textContent = t, 1800); } catch (e) { if (e.name !== 'AbortError') boton.textContent = 'No se pudo copiar'; }
}
