// Encabezado, cifras y compartir: lo común a las seis páginas.
export * from './comun/comun.js?v=1798045716';
import { V, llena, comparte } from './comun/comun.js?v=1798045716';
llena();
const b = document.getElementById('menu'), n = document.getElementById('nav');
const abre = s => { b.setAttribute('aria-expanded', s); document.body.classList.toggle('abierto', s); };
b.onclick = () => abre(b.getAttribute('aria-expanded') !== 'true');
addEventListener('keydown', e => { if (e.key === 'Escape' && document.body.classList.contains('abierto')) { abre(false); b.focus(); } });
n.addEventListener('focusout', e => { if (e.relatedTarget && !n.contains(e.relatedTarget) && e.relatedTarget !== b) abre(false); });
addEventListener('pageshow', () => abre(false));
const c = document.getElementById('comparte');
if (c) c.onclick = () => document.body.classList.contains('prevencion') ? comparte('Qué hacer con la pólvora', 'Qué hacer ante una quemadura por pólvora o si un niño la ingiere.', c) : comparte('Diciembre en cenizas', `${V.total} casos de lesiones por pólvora en Colombia, según el INS, con corte del ${V.corte}.`, c);
