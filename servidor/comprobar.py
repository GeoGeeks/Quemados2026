"""Comprueba que una dirección entrega el sitio completo, archivo por archivo.

Uso: python3 servidor/comprobar.py --sitio RUTA --url https://servidor/quemados/
Compara el contenido y no solo el código: hay servidores que responden 200 con una página genérica si el archivo no existe.
Sale con 0 si todo coincide y con 1 si algo falla.
"""
import argparse, json, sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TIPOS = {".html": "text/html", ".css": "text/css", ".js": "javascript", ".json": "application/json", ".jpg": "image/jpeg", ".woff2": "font/woff2"}

a = argparse.ArgumentParser(description="Compara el sitio publicado con lo que entrega el servidor.")
a.add_argument("--sitio", type=Path, required=True, help="carpeta publicada")
a.add_argument("--url", required=True, help="dirección del sitio")
o = a.parse_args()
base, fallas, n = o.url.rstrip("/") + "/", [], 0


def pide(ruta):
    with urlopen(Request(base + ruta, headers={"Cache-Control": "no-cache", "User-Agent": "quemados-comprobar/1.0"}), timeout=30) as r:
        return r.read(), r.headers.get("Content-Type", "")


archivos = [p for p in sorted(o.sitio.rglob("*")) if p.is_file() and p.suffix in TIPOS]
if not (o.sitio / "index.html").is_file(): sys.exit(f"{o.sitio} no tiene el sitio publicado.")
for ruta, p in [("", o.sitio / "index.html"), *((p.relative_to(o.sitio).as_posix(), p) for p in archivos)]:
    n += 1
    try:
        cuerpo, tipo = pide(ruta)
        if cuerpo != p.read_bytes(): fallas.append(f"/{ruta}: el contenido no es el publicado ({len(cuerpo)} bytes, {tipo})")
        elif TIPOS[p.suffix] not in tipo: fallas.append(f"/{ruta}: llega con el tipo «{tipo}»")
    except OSError as e:
        fallas.append(f"/{ruta}: {e}")
try:
    if b"<configuration" in pide("web.config")[0]: fallas.append("/web.config: queda a la vista")
except HTTPError: pass
except OSError as e: fallas.append(f"/web.config: {e}")

for f in fallas: print("FALLA", f)
d = json.loads((o.sitio / "comun" / "datos.json").read_text(encoding="utf-8"))
print(f"{n} direcciones revisadas, {len(fallas)} fallas. Cifras: corte {d['corte']}, {d['total']} casos, consulta {d['consulta']}")
sys.exit(1 if fallas else 0)
