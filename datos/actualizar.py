"""Rehace web/comun/datos.json con el tablero público del INS. El sitio lee solo ese archivo.

Uso: python3 actualizar.py [--salida RUTA]     (solo biblioteca estándar; no usa credenciales ni toca ArcGIS)
Con --salida escribe en esa ruta y no toca nada del repositorio: así lo usa servidor/tarea.py.
Si algo no cuadra se detiene y conserva el archivo anterior.
"""
import argparse, datetime as dt, json, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))   # el Python portátil de Windows no busca junto al script
import geometria, ins_fuente as f   # noqa: E402
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # en Windows la consola no es UTF-8
_a = argparse.ArgumentParser(); _a.add_argument("--salida", type=Path); SALIDA = _a.parse_args().salida

ACTUAL, ANTERIOR, MINIMO_FECHAS = "2026-2027", "2025-2026", 10   # con menos de 10 casos no se publican fechas
q = f.Consultor(ACTUAL)


def pide(cols, medida=("Calculos", "Casos"), donde=(), propios=True):
    al = {"Municipio": "2", "Fechas": "f", "Calculos": "c"}
    for e, *_ in [*cols, medida, *donde]:
        al.setdefault(e, f"x{len(al)}")
    sel = [{"Name": n, **f.campo("Column", al[e], n)} for e, n in cols] + [{"Name": "M", **f.campo("Measure", al[medida[0]], medida[1])}]
    extra = [{"Condition": {"In": {"Expressions": [f.campo("Column", al[e], n)], "Values": [[{"Literal": {"Value": v}}] for v in vs]}}} for e, n, vs in donde]
    o = {"Query": {"Version": 2, "From": [{"Name": a, "Entity": e, "Type": 0} for e, a in al.items()], "Select": sel, "Where": [*(q.filtros if propios else []), *extra, q.filtro_temporada]},
         "Binding": {"Primary": {"Groupings": [{"Projections": list(range(len(sel)))}]}, "DataReduction": {"DataVolume": 4, "Primary": {"Window": {"Count": 3000}}}, "Version": 1}, "ExecutionMetricsKind": 1}
    r = q.peticion("/querydata", {"version": "1.0.0", "modelId": q.modelo["id"], "cancelQueries": [], "queries": [{"Query": {"Commands": [{"SemanticQueryDataShapeCommand": o}]}, "CacheKey": "",
        "ApplicationContext": {"DatasetId": q.modelo["dbName"], "Sources": [{"ReportId": q.exploracion["reportId"], "VisualId": q.matriz["name"]}]}}]})
    return [x for x in f.decodificar(r["results"][0]["result"]["data"]["dsr"]["DS"][0]) if x[-1] not in (0, None)]


MENORES = ["'1. Primera infancia (0 a 5 años)'", "'2. Infancia (6 a 11 años)'", "'3. Adolescencia (12 a 17 años)'"]
ADULTOS = ["'4. Juventud (18 a 28 años)'", "'5. Adultez (29 a 59 años)'", "'6. Adulto mayor de 60 años'"]
ALC = "Polvora_Minas"
with ThreadPoolExecutor(6) as ex:
    t = {"a": ex.submit(f.traer, ACTUAL), "b": ex.submit(f.traer, ANTERIOR),
         "edad": ex.submit(pide, [("2Edad", "Ciclo de vida")]), "act": ex.submit(pide, [("2ActividadPolvora", "Actividad")]),
         "art": ex.submit(pide, [("2Artefacto", "Artefacto Explosivo")]), "les": ex.submit(pide, [("Lesiones", "Lesion")], ("Calculos", "PorcentajeLesion")),
         "fin": ex.submit(pide, [(ALC, "con_fin_")]), "hos": ex.submit(pide, [(ALC, "pac_hos_ (grupos)")]),
         "sex": ex.submit(pide, [("2Género", "Sexo")]), "gra": ex.submit(pide, [(ALC, "cla_gra (grupos)")]),
         "alcm": ex.submit(pide, [(ALC, "con_alc_ac")], donde=[("2Edad", "Ciclo de vida", MENORES)]),
         "alca": ex.submit(pide, [(ALC, "con_alc_le")], donde=[("2Edad", "Ciclo de vida", ADULTOS)]),
         "diaA": ex.submit(pide, [("Fechas", "Mes_Día")], ("Calculo tendencias", "Año Actual")), "diaB": ex.submit(pide, [("Fechas", "Mes_Día")], ("Calculo tendencias", "TemporadaAnterior")),
         "fos": ex.submit(pide, [("Fosforo", c) for c in ("Edad", "Unidad edad", "Sexo", "Condición final", "Entidad territorial de procedencia")], ("CalculosMetaFosfo", "CasosF"), (), False),
         "bol": ex.submit(pide, [("Boletin fecha hora", "Boletín "), ("Boletin fecha hora", "Fecha "), ("Boletin fecha hora", "Hora corte")])}
    t = {k: v.result() for k, v in t.items()}

(ca, da), (cb, db) = t["a"], t["b"]
total = ca["total_nacional"]
for k in ("edad", "act", "art", "fin", "hos", "sex"):
    assert sum(x[-1] for x in t[k]) == total, (k, t[k], total)
boletin, fecha, hora = t["bol"][0][:3]
corte = f.fecha_utc(int(fecha)).isoformat()
print("boletín", boletin, corte, hora, "| hospital", t["hos"], "| final", t["fin"], "| alcohol", t["alcm"], t["alca"])

ma, mb = da["municipios"], db["municipios"]
mismo = str(int(corte[:4]) - 1) + corte[4:]   # la misma fecha, un año antes (también en enero)
serie = lambda ms: Counter({k: n for k, n in sum((Counter(m) for m in ms), Counter()).items()})
hasta = lambda m: sum(n for d, n in m.items() if d <= mismo)

cache = AQUI / "puntos.json"
pts = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
faltan = sorted((set(ma) | set(mb)) - set(pts))
if faltan:
    g, sin = geometria.obtener(faltan)
    for c, v in g.items():
        x, y = geometria.punto_interior(v["rings"]); pts[c] = [v["municipio"], v["departamento"], round(x, 4), round(y, 4)]
    if sin: print("sin ubicación:", sin)
    if not SALIDA: cache.write_text(json.dumps(pts, ensure_ascii=False), encoding="utf-8")
for m in [*ca["municipios"], *cb["municipios"]]:   # municipio sin geometría: punto medio de su departamento, sin guardarlo
    c = m["divipola"]; h = [p for k, p in pts.items() if k[:2] == c[:2]]
    if c not in pts and h: pts[c] = [m["municipio"], h[0][1], round(sum(p[2] for p in h) / len(h), 4), round(sum(p[3] for p in h) / len(h), 4)]; print("ubicación aproximada:", c, m["municipio"])
assert not set(ma) - set(pts), ("municipios con casos y sin punto", set(ma) - set(pts))
nombre = {"Bogotá, D.c.": "Bogotá, D. C.", "Bogotá D.c.": "Bogotá, D. C.", "Santiago De Cali": "Cali", "San José De Cúcuta": "Cúcuta", "Cartagena De Indias": "Cartagena", "San Andrés De Tumaco": "Tumaco", "Quindio": "Quindío",
          "Archipiélago De San Andrés, Providencia Y Santa Catalina": "San Andrés y Providencia"}
URBANO = {"11001": (-74.10, 4.65)}   # el centro geométrico de Bogotá cae en Sumapaz
def nm(s):
    if "Tumaco" in s: return "Tumaco"
    if s.lower().startswith("cartagena de ind"): return "Cartagena"
    if "José" in s and "Cúcuta" in s: return "Cúcuta"
    if "Archip" in s: return "San Andrés y Providencia"
    s = nombre.get(s, s)
    for a in (" De ", " Del ", " La ", " Las ", " Los ", " El ", " Y "):
        s = s.replace(a, a.lower() if a in (" De ", " Del ", " Y ") else a)
    return "Bogotá, D. C." if s.lower().startswith("bogot") else s

dias_eje = []
d = dt.date(int(corte[:4]) if corte[5:7] == "12" else int(corte[:4]) - 1, 12, 1); ini = d
# Nacional: la misma tabla diaria que muestra el tablero (incluye casos del exterior y termina el 16 de enero).
def oficial(k): return {f"{ini.year + (x[0][:3] == 'ene')}-{'01' if x[0][:3] == 'ene' else '12'}-{x[0][4:]}": x[-1] for x in t[k]}
sa, sb = oficial("diaA"), oficial("diaB")
while d <= dt.date(ini.year + 1, 1, 16):
    k = d.isoformat(); dias_eje.append([k, sa.get(k, 0) if k <= corte else None, sb.get(k, 0)]); d += dt.timedelta(1)
assert sum(x[1] or 0 for x in dias_eje) == total and sum(x[2] for x in dias_eje) == sum(sb.values()) > 0

def ficha(ms_a, ms_b):
    a, b = serie(ms_a), serie(ms_b); n = sum(a.values()); r = {"n": n, "ant": sum(b.values()), "antHoy": hasta(b)}
    if n >= MINIMO_FECHAS: r["dias"] = [a.get(x[0], 0) for x in dias_eje if x[1] is not None]
    return r
muni = {c: {"nom": nm(pts[c][0]), "dep": c[:2], "xy": list(URBANO.get(c, pts[c][2:])), **ficha([ma.get(c, {})], [mb.get(c, {})])} for c in sorted(set(ma) | set(mb)) if c in pts}
deps = {}
for c in sorted({c[:2] for c in {**ma, **mb}}):
    deps[c] = {"nom": nm(next(v[1] for k, v in pts.items() if k[:2] == c)), **ficha([v for k, v in ma.items() if k[:2] == c], [v for k, v in mb.items() if k[:2] == c])}
def s(k):
    c = Counter()   # suma: el INS trae a la vez «sin dato» vacío y escrito
    for x in t[k]: c[(str(x[0]).strip() if x[0] is not None else "") or "Sin dato"] += x[-1]
    return dict(c)
uno = lambda k: next((x[-1] for x in t[k] if str(x[0]) == "1"), 0)
edad = s("edad")
out = {"boletin": str(boletin), "corte": corte, "hora": str(hora)[11:16], "consulta": ca["consulta_utc"], "total": total, "nmun": len(ma),
       "menores": sum(edad.get(k.strip("'"), 0) for k in MENORES), "edad": edad, "actividad": s("act"), "artefacto": s("art"),
       "artefactoVacio": sum(x[-1] for x in t["art"] if not str(x[0] or "").strip()), "sexo": s("sex"), "grado": s("gra"), "lesion": {x[0]: round(float(x[1]) * total) for x in t["les"]}, "hospital": s("hos"), "fallecidosConteo": next((x[-1] for x in t["fin"] if str(x[0]) == "2"), 0),
       "menoresConAdultoAlcohol": uno("alcm"), "adultosAlcohol": uno("alca"), "antTotal": cb["total_nacional"], "antExterior": db["total_exterior"],
       "antHoy": sum(x[2] for x in dias_eje if x[1] is not None), "fosforo": {"casos": sum(x[-1] for x in t["fos"]), "muertes": [x[:3] for x in t["fos"] if x[3] == "Muerto"]}, "dias": dias_eje, "deps": deps, "munis": muni}
assert all("dias" not in m or m["n"] >= MINIMO_FECHAS for m in [*muni.values(), *deps.values()])
destino = SALIDA or AQUI.parent / "web" / "comun" / "datos.json"
tmp = destino.with_suffix(".tmp"); tmp.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"); tmp.replace(destino)
print({k: v for k, v in out.items() if k not in ("dias", "deps", "munis")})
