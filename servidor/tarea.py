"""Tarea programada: trae las cifras del INS y las deja en el sitio publicado.

Uso: python3 servidor/tarea.py --sitio RUTA_DE_LA_CARPETA_PUBLICADA
Reintenta tres veces, no corre dos veces a la vez y escribe servidor/registro/tarea.log.
Sale con 0 si todo fue bien (o si no es temporada) y con 1 si falló: el sitio sigue con las cifras anteriores.
Solo biblioteca estándar, Python 3.9 o posterior, Windows o Linux.
"""
import argparse, datetime as dt, json, logging, logging.handlers, os, subprocess, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BLOQUEO_VIEJO = 30 * 60   # segundos: un bloqueo más viejo es de una corrida que murió

a = argparse.ArgumentParser(description="Actualiza las cifras del INS en el sitio publicado.")
a.add_argument("--sitio", type=Path, required=True, help="carpeta que publica el servidor web")
a.add_argument("--registro", type=Path, default=RAIZ / "servidor" / "registro", help="carpeta del registro (fuera del sitio)")
a.add_argument("--intentos", type=int, default=3)
a.add_argument("--espera", type=int, default=45, help="segundos entre intentos")
a.add_argument("--siempre", action="store_true", help="corre también fuera de diciembre y enero")
o = a.parse_args()

o.registro.mkdir(parents=True, exist_ok=True)
log = logging.getLogger("tarea"); log.setLevel(logging.INFO)
for h in (logging.handlers.RotatingFileHandler(o.registro / "tarea.log", maxBytes=500_000, backupCount=5, encoding="utf-8"), logging.StreamHandler(sys.stderr)):
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s")); log.addHandler(h)


def lee(p):
    d = json.loads(p.read_text(encoding="utf-8")); return f"corte {d['corte']}, {d['total']} casos"


def corre():
    datos = o.sitio.resolve() / "comun" / "datos.json"
    if not datos.parent.is_dir():
        log.error("No existe %s. Publique primero el sitio con servidor/publicar.py", datos.parent); return 1
    for i in range(1, o.intentos + 1):
        try:
            r = subprocess.run([sys.executable, str(RAIZ / "datos" / "actualizar.py"), "--salida", str(datos)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               timeout=300, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            if r.returncode == 0:
                log.info("Cifras al día: %s", lee(datos)); return 0
            causa = (r.stdout.strip().splitlines() or ["sin mensaje"])[-1]
        except subprocess.TimeoutExpired:
            causa = "pasaron 5 minutos sin terminar"
        log.warning("Intento %d de %d: %s", i, o.intentos, causa[:500])
        if i < o.intentos: time.sleep(o.espera)
    log.error("No se pudieron traer las cifras. El sitio sigue con las anteriores."); return 1


def principal():
    if dt.date.today().month not in (12, 1) and not o.siempre:
        log.info("Fuera de temporada: no se consulta."); return 0
    bloqueo = o.registro / "tarea.bloqueo"
    if bloqueo.exists() and time.time() - bloqueo.stat().st_mtime > BLOQUEO_VIEJO:
        log.warning("Se retira un bloqueo viejo"); bloqueo.unlink()
    try:
        os.close(os.open(bloqueo, os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        log.warning("Ya hay otra corrida en curso"); return 0
    try:
        return corre()
    except Exception:
        log.exception("Error inesperado"); return 1
    finally:
        bloqueo.unlink()


sys.exit(principal())
