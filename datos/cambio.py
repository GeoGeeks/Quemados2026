"""Sale con 0 si las cifras cambiaron frente al último commit (la hora de consulta no cuenta) y con 1 si no.
Con --titulo escribe el corte y el total."""
import json, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; F = "web/comun/datos.json"
n = json.loads((R / F).read_text(encoding="utf-8"))
if "--titulo" in sys.argv: print(f"corte {n['corte']}, {n['total']} casos"); sys.exit()
r = subprocess.run(["git", "show", f"HEAD:{F}"], cwd=R, capture_output=True, encoding="utf-8")
if r.returncode: sys.exit(0)
v = json.loads(r.stdout); v.pop("consulta", 0); n.pop("consulta", 0)
sys.exit(0 if v != n else 1)
