"""INS / SIVIGILA source: municipal cumulative and cases per day, read from the public Power BI report.

Standard library only (Python 3.10+). No ArcGIS libraries, no credentials.

What it returns (see `traer`):
  conteos  municipal cumulative for a season. sum(municipios) + sum(exterior) == total_nacional (validated).
  diario   cases per day and municipality, by symptom-onset date (`ini_sin_`), for the whole season window.
           For every municipality the days add up to its cumulative (validated).

Notes
  * The report key below is the public "publish to web" key embedded in the INS portal page; it is not a secret.
  * Case dates are symptom-onset dates, not notification dates: the last 2-3 days of an open season are incomplete.
  * Codes that are not DIVIPOLA (e.g. "Exterior") cannot be mapped; they are kept under `exterior`.
  * Never use SIVIGILA event 450 as pólvora; this report page ("Lesiones por Pólvora") is the right one.
"""
from __future__ import annotations

import datetime as dt
import gzip
import json
import re
import time
import uuid
from collections import defaultdict
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

CLAVE = "368271f8-b61d-40ee-9ec5-42b6082a42cf"
API = "https://wabi-south-central-us-api.analysis.windows.net/public/reports"
FUENTE = "https://portalsivigila.ins.gov.co/Paginas/datos.aspx?cod=357"
PAGINA = "Lesiones por Pólvora"
COLOMBIA = dt.timezone(dt.timedelta(hours=-5))  # no daylight saving


class ErrorFuente(Exception):
    """The INS source answered with something unusable. Nothing downstream should be written."""


# ---------------------------------------------------------------------------------------------------------
# HTTP + Power BI decoding
# ---------------------------------------------------------------------------------------------------------
def peticion_http(ruta: str, carga: dict | None = None, *, intentos: int = 3, espera: float = 2.0, timeout: int = 40,
                  abrir: Callable = urlopen, dormir: Callable[[float], None] = time.sleep) -> dict:
    """GET (no payload) or POST (JSON payload) against the public report API.
    Retried with growing waits: network errors, HTTP 5xx / 408 / 429, and answers that are not JSON (proxy or error pages).
    Not retried: other 4xx (the request itself is wrong, repeating it will not help)."""
    cabeceras = {
        "X-PowerBI-ResourceKey": CLAVE, "ActivityId": str(uuid.uuid4()), "RequestId": str(uuid.uuid4()),
        "Content-Type": "application/json", "Accept-Encoding": "gzip", "User-Agent": "polvora-actualizador/1.0",
    }
    datos = None if carga is None else json.dumps(carga).encode()
    ultimo: Exception | None = None
    for k in range(intentos):
        try:
            with abrir(Request(API + ruta, data=datos, headers=cabeceras), timeout=timeout) as r:
                cuerpo = r.read()
            return json.loads(gzip.decompress(cuerpo) if cuerpo.startswith(b"\x1f\x8b") else cuerpo)
        except HTTPError as e:
            if e.code < 500 and e.code not in (408, 429):
                raise ErrorFuente(f"El INS rechazó la petición (HTTP {e.code}). Si persiste, el informe pudo cambiar de dirección o de clave.") from e
            ultimo = e
        except (URLError, TimeoutError, ConnectionError, json.JSONDecodeError, UnicodeDecodeError, OSError, EOFError) as e:
            ultimo = e
        if k < intentos - 1:
            dormir(espera * (k + 1))
    raise ErrorFuente(f"No se pudo consultar el INS tras {intentos} intentos: {ultimo}")


def campo(tipo: str, alias: str, nombre: str) -> dict:
    return {tipo: {"Expression": {"SourceRef": {"Source": alias}}, "Property": nombre}}


def decodificar(conjunto: dict):
    """Expands the compressed rows of a Power BI data shape (repeat/null bit masks + value dictionaries)."""
    anterior = None
    esquema = None
    for pagina in conjunto["PH"]:
        for fila in pagina["DM0"]:
            if "S" in fila:
                esquema = fila["S"]
                anterior = [None] * len(esquema)
            if esquema is None:
                raise ErrorFuente("Respuesta del INS sin esquema de columnas")
            valores = iter(fila.get("C", []))
            for i in range(len(esquema)):
                bit = 1 << i
                if esquema[i]["N"] in fila:
                    anterior[i] = fila[esquema[i]["N"]]
                elif fila.get("Ø", 0) & bit:
                    anterior[i] = None
                elif not fila.get("R", 0) & bit:
                    try:
                        anterior[i] = next(valores)
                    except StopIteration:
                        raise ErrorFuente("Fila del INS con menos valores de los que declara su máscara de repetición") from None
            yield [
                conjunto["ValueDicts"][col["DN"]][v] if "DN" in col and type(v) is int else v
                for col, v in zip(esquema, anterior)
            ]


def es_divipola(codigo) -> bool:
    return str(codigo).isdigit() and len(str(codigo)) in (4, 5)


def fecha_utc(ms: int) -> dt.date:
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).date()


# ---------------------------------------------------------------------------------------------------------
# Query
# ---------------------------------------------------------------------------------------------------------
class Consultor:
    """Builds and runs the semantic queries of the report page, applying the page's own filters."""

    def __init__(self, temporada: str, peticion: Callable = peticion_http):
        if not re.fullmatch(r"\d{4}-\d{4}", temporada):
            raise ValueError("La temporada debe tener el formato AAAA-AAAA")
        self.temporada = temporada
        self.peticion = peticion
        meta = peticion(f"/{CLAVE}/modelsAndExploration?preferReadOnlySession=true")
        self.exploracion, self.modelo = meta["exploration"], meta["models"][0]
        documento = json.loads(self.exploracion["explorationContent"]["explorationDocument"])
        try:
            pagina = next(p for p in documento["pages"]["pages"] if p["content"]["displayName"] == PAGINA)
            self.matriz = next(
                i["content"] for i in pagina["visualContainers"]
                if i["content"].get("visual", {}).get("visualType") == "pivotTable"
                and any(q.get("nativeQueryRef") == "Temporada actual"
                        for q in i["content"]["visual"].get("query", {}).get("queryState", {}).get("Values", {}).get("projections", [])))
        except StopIteration:
            raise ErrorFuente("El informe del INS cambió: no se encontró la página o la matriz de pólvora") from None
        self.filtros = [c for it in self.matriz.get("filterConfig", {}).get("filters", [])
                        for c in it.get("filter", {}).get("Where", [])]
        self.filtro_temporada = {"Condition": {"In": {
            "Expressions": [campo("Column", "f", "Temporada")],
            "Values": [[{"Literal": {"Value": f"'{temporada}'"}}]]}}}
        self.fuentes = [{"Name": "c", "Entity": "Calculos", "Type": 0}, {"Name": "f", "Entity": "Fechas", "Type": 0},
                        {"Name": "2", "Entity": "Municipio", "Type": 0}]

    def consultar(self, columnas: list[tuple[str, str]], extra: list | None = None) -> tuple[list[list], str]:
        """columnas: [(alias, nombre)]. Returns (rows, timestamp); the last value of each row is the case count."""
        sel = [{"Name": n, **campo("Column", a, n)} for a, n in columnas] + [{"Name": "Casos", **campo("Measure", "c", "Casos")}]
        orden = {"Query": {"Version": 2, "From": self.fuentes, "Select": sel,
                           "Where": [*self.filtros, *(extra or []), self.filtro_temporada]},
                 "Binding": {"Primary": {"Groupings": [{"Projections": list(range(len(sel)))}]},
                             "DataReduction": {"DataVolume": 4, "Primary": {"Window": {"Count": 30000}}}, "Version": 1},
                 "ExecutionMetricsKind": 1}
        consulta = {"Query": {"Commands": [{"SemanticQueryDataShapeCommand": orden}]}, "CacheKey": "",
                    "ApplicationContext": {"DatasetId": self.modelo["dbName"], "Sources": [
                        {"ReportId": self.exploracion["reportId"], "VisualId": self.matriz["name"]}]}}
        resp = self.peticion("/querydata", {"version": "1.0.0", "modelId": self.modelo["id"], "cancelQueries": [],
                                            "queries": [consulta]})
        datos = resp["results"][0]["result"]["data"]
        if "DS" not in datos.get("dsr", {}):
            raise ErrorFuente(f"Consulta rechazada por el INS: {json.dumps(datos.get('dsr'))[:400]}")
        ds = datos["dsr"]["DS"][0]
        if ds.get("IC") is False:
            raise ErrorFuente("El INS devolvió un resultado incompleto (ventana de filas)")
        return list(decodificar(ds)), datos["timestamp"]


FALLAS_DE_FORMA = (KeyError, IndexError, TypeError, AttributeError, StopIteration, RuntimeError, ValueError, OverflowError, OSError)


def traer(temporada: str, peticion: Callable = peticion_http) -> tuple[dict, dict]:
    """Returns (conteos, diario) for a season. Raises ErrorFuente (and only ErrorFuente) if the source answers something
    unexpected or if anything does not add up: a changed report must stop the run, never leak a raw KeyError."""
    if not re.fullmatch(r"\d{4}-\d{4}", temporada):
        raise ValueError("La temporada debe tener el formato AAAA-AAAA")
    try:
        return _traer(temporada, peticion)
    except ErrorFuente:
        raise
    except FALLAS_DE_FORMA as e:
        raise ErrorFuente(f"El informe del INS devolvió una estructura inesperada ({type(e).__name__}: {e}). "
                          f"Probablemente cambió el tablero; revisar con `python diagnostico.py fuente`.") from e


def _traer(temporada: str, peticion: Callable) -> tuple[dict, dict]:
    q = Consultor(temporada, peticion)
    filas_m, marca = q.consultar([("2", "Departamento"), ("2", "Municipio"), ("2", "CodMunR")])
    nacional, _ = q.consultar([])
    if len(nacional) != 1 or len(nacional[0]) != 1 or not isinstance(nacional[0][0], int):
        raise ErrorFuente(f"Total nacional ilegible: {nacional}")
    total = nacional[0][0]

    municipios, exterior = [], []
    for dpto, mun, cod, n in filas_m:
        if not n:
            continue
        if es_divipola(cod):
            municipios.append({"divipola": str(cod).zfill(5), "municipio": mun, "entidad_reportada": dpto, "lesionados": n})
        else:
            exterior.append({"codigo": str(cod), "entidad": dpto, "municipio": mun, "lesionados": n})
    municipios.sort(key=lambda m: m["divipola"])
    suma = sum(m["lesionados"] for m in municipios) + sum(e["lesionados"] for e in exterior)
    if not municipios:
        raise ErrorFuente("El INS no devolvió municipios con casos")
    if len({m["divipola"] for m in municipios}) != len(municipios):
        raise ErrorFuente("Códigos DIVIPOLA duplicados en la respuesta del INS")
    if suma != total:
        raise ErrorFuente(f"La suma municipal ({suma}) no coincide con el total nacional ({total})")
    conteos = {"temporada": temporada, "consulta_utc": marca, "fuente": FUENTE, "total_nacional": total,
               "municipios": municipios, "exterior": exterior}

    filtro_mun = {"Condition": {"In": {"Expressions": [campo("Column", "2", "CodMunR")],
                                       "Values": [[{"Literal": {"Value": f"'{m['divipola']}'"}}] for m in municipios]}}}
    filas_d, _ = q.consultar([("f", "ini_sin_"), ("2", "CodMunR")], [filtro_mun])
    dias = sorted({fecha_utc(ms) for ms, _, _ in filas_d})
    por_municipio: dict[str, dict[str, int]] = defaultdict(dict)
    for ms, cod, n in filas_d:
        if n:
            por_municipio[str(cod).zfill(5)][fecha_utc(ms).isoformat()] = n
    if not dias:
        raise ErrorFuente("El INS no devolvió fechas para la serie diaria")
    malos = [f"{m['divipola']} {m['municipio']}: días {sum(por_municipio[m['divipola']].values())} != {m['lesionados']}"
             for m in municipios if sum(por_municipio[m["divipola"]].values()) != m["lesionados"]]
    if malos:
        raise ErrorFuente("La serie diaria no coincide con el acumulado municipal (¿cambió la fuente entre consultas?): "
                          + "; ".join(malos[:5]))
    hoy = dt.datetime.fromisoformat(marca.replace("Z", "+00:00")).astimezone(COLOMBIA).date()
    diario = {"consulta_utc": marca, "temporada": temporada, "criterio_fecha": "inicio de síntomas (ini_sin_)",
              "primer_dia": dias[0].isoformat(), "ultimo_dia": dias[-1].isoformat(),
              "dia_corte": min(hoy, dias[-1]).isoformat(), "total": total,
              "total_exterior": sum(e["lesionados"] for e in exterior),
              "municipios": {c: por_municipio[c] for c in sorted(por_municipio)}}
    return conteos, diario
