// Sirve el sitio publicado en un puerto. Node 18 o posterior, sin paquetes que instalar.
//
// Uso: node servidor/servidor.mjs [--sitio RUTA] [--puerto 3050] [--host 127.0.0.1]
// También lee SITIO, PORT y HOST. Sin --sitio sirve la carpeta web/ del repositorio.
// Solo entrega los tipos de la lista: web.config y cualquier otro archivo responden 404.
import { createServer } from 'node:http';
import { readFile, realpath, stat } from 'node:fs/promises';
import { extname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const arg = n => { const i = process.argv.indexOf('--' + n); return i > 0 ? process.argv[i + 1] : undefined; };
const pedido = resolve(arg('sitio') || process.env.SITIO || fileURLToPath(new URL('../web', import.meta.url)));
const PUERTO = Number(arg('puerto') || process.env.PORT || 3050);
const HOST = arg('host') || process.env.HOST || '127.0.0.1';
const TIPOS = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.jpg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon', '.woff2': 'font/woff2',
};

const salir = m => { console.error(m); process.exit(1); };
if (!Number.isInteger(PUERTO) || PUERTO < 1 || PUERTO > 65535) salir('El puerto no es válido.');
const SITIO = await realpath(pedido).catch(() => salir(`No existe ${pedido}. Publique primero el sitio con servidor/publicar.py`));
await stat(join(SITIO, 'index.html')).catch(() => salir(`${SITIO} no tiene index.html. Publique primero el sitio con servidor/publicar.py`));

const texto = (res, codigo, m, extra = {}) => {
  res.writeHead(codigo, { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store', ...extra });
  res.end(res.req.method === 'HEAD' ? undefined : m);
};

async function atiende(req, res) {
  if (req.method !== 'GET' && req.method !== 'HEAD') return texto(res, 405, 'Método no permitido', { Allow: 'GET, HEAD' });
  let ruta;
  try { ruta = decodeURIComponent(req.url.split('?')[0]); } catch { return texto(res, 400, 'Dirección no válida'); }
  if (ruta.endsWith('/')) ruta += 'index.html';
  const tipo = TIPOS[extname(ruta).toLowerCase()];
  if (!tipo || /[\0\\:]|\/\./.test(ruta)) return texto(res, 404, 'No encontrado');
  let archivo, datos, info;
  try {
    archivo = await realpath(join(SITIO, ruta));   // realpath: tampoco se sale por un enlace
    if (!archivo.startsWith(SITIO + sep)) return texto(res, 404, 'No encontrado');
    info = await stat(archivo);
    if (!info.isFile()) return texto(res, 404, 'No encontrado');
    const etag = `"${info.size.toString(16)}-${Math.trunc(info.mtimeMs).toString(16)}"`;
    const cab = { 'Content-Type': tipo, 'Cache-Control': 'no-cache', ETag: etag, 'X-Content-Type-Options': 'nosniff' };
    const conocidas = (req.headers['if-none-match'] || '').split(',').map(x => x.trim().replace(/^W\//, ''));
    if (conocidas.includes(etag)) { res.writeHead(304, cab); return res.end(); }
    datos = await readFile(archivo);
    res.writeHead(200, { ...cab, 'Content-Length': datos.length });
    res.end(req.method === 'HEAD' ? undefined : datos);
  } catch (e) {
    if (['ENOENT', 'ENOTDIR', 'ENAMETOOLONG'].includes(e.code)) return texto(res, 404, 'No encontrado');
    throw e;
  }
}

const servidor = createServer((req, res) => atiende(req, res).catch(e => {
  console.error(new Date().toISOString(), req.url, e.message);
  if (res.headersSent) res.destroy(); else texto(res, 500, 'Error del servidor');
}));
servidor.on('error', e => salir(e.code === 'EADDRINUSE' ? `El puerto ${PUERTO} ya está ocupado.` : e.message));
servidor.listen(PUERTO, HOST, () => console.log(`Sitio en http://${HOST}:${PUERTO}/ desde ${SITIO}`));
for (const s of ['SIGINT', 'SIGTERM', 'SIGBREAK']) process.on(s, () => { servidor.close(() => process.exit(0)); servidor.closeAllConnections?.(); });
