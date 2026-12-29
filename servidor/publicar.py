"""Copia web/ a la carpeta que publica el servidor.

Uso: python3 servidor/publicar.py --sitio RUTA [--iis] [--direccion URL]
Conserva las cifras del servidor si son más nuevas que las del repositorio. No borra nada: avisa si sobran archivos.
Con --iis copia también web.config. Con --direccion, la imagen al compartir usa esa dirección pública.
Se niega a escribir en una carpeta con contenido que no sea este sitio.
"""
import argparse, json, re, shutil, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
WEB = RAIZ / "web"
DATOS = Path("comun") / "datos.json"
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")

a = argparse.ArgumentParser(description="Publica el sitio en una carpeta del servidor.")
a.add_argument("--sitio", type=Path, required=True, help="carpeta que publica el servidor web")
a.add_argument("--iis", action="store_true", help="copia también web.config")
a.add_argument("--direccion", help="dirección pública del sitio, por ejemplo https://servidor/quemados/")
o = a.parse_args()
if o.direccion and not o.direccion.startswith(("https://", "http://")): a.error("--direccion debe empezar por https://")
sitio = o.sitio.resolve()

if sitio == RAIZ or RAIZ in sitio.parents or sitio in RAIZ.parents:
    sys.exit(f"{sitio} contiene el repositorio o está dentro de él. Use una carpeta aparte.")
if sitio.exists() and any(sitio.iterdir()):
    portada = sitio / "index.html"
    if not (sitio / DATOS).is_file() or not portada.is_file() or "Diciembre en cenizas" not in portada.read_text(encoding="utf-8", errors="replace"):
        sys.exit(f"{sitio} tiene archivos que no son de este sitio. Use una carpeta vacía.")


def consulta(p):
    try: return json.loads(p.read_text(encoding="utf-8"))["consulta"]
    except (OSError, ValueError, KeyError): return ""


archivos = [p.relative_to(WEB) for p in WEB.rglob("*") if p.is_file() and not p.name.startswith(".") and p.suffix != ".tmp"]
if consulta(sitio / DATOS) > consulta(WEB / DATOS):
    archivos.remove(DATOS); print("Se conservan las cifras del servidor: son más nuevas.")
pares = [(WEB / r, sitio / r) for r in sorted(archivos, key=lambda r: (r.suffix == ".html", str(r)))]   # las páginas, al final
if o.iis: pares.insert(0, (RAIZ / "servidor" / "web.config", sitio / "web.config"))
for de, a_ in pares:
    a_.parent.mkdir(parents=True, exist_ok=True)
    tmp = a_.with_name(a_.name + ".tmp"); shutil.copyfile(de, tmp)
    if o.direccion and de.suffix == ".html":
        t, n = re.subn(r'(property="og:image" content=")[^"]*?(img/)', lambda m: m[1] + o.direccion.rstrip("/") + "/" + m[2], de.read_text(encoding="utf-8"))
        if n != 1: sys.exit(f"{de.name}: no se encontró la imagen para compartir")
        tmp.write_bytes(t.encode("utf-8"))
    tmp.replace(a_)
print(f"{len(pares)} archivos publicados en {sitio}")
sobran = sorted(str(p.relative_to(sitio)) for p in sitio.rglob("*") if p.is_file() and not (WEB / p.relative_to(sitio)).exists() and p != sitio / "web.config")
if sobran: print("Ya no son del sitio; bórrelos si quiere:", ", ".join(sobran))
