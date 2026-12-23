"""Polygons for municipalities that first show up after the layer was published.

Source: third-party hosted copy of the DANE MGN (vintage 2021), the same one `fetch-geometrias.mjs` uses.
Municipalities created after 2021 have no polygon there; they are reported as pending, never invented.
Standard library only.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://gis.audubon.org/server/rest/services/Hosted/VectorLayers/FeatureServer/12/query"
MINUSCULAS = {"de", "del", "la", "las", "los", "y"}


def nombre_propio(s: str) -> str:
    palabras = s.lower().split(" ")
    return " ".join(w if (i and w in MINUSCULAS) else w[:1].upper() + w[1:] for i, w in enumerate(palabras))


def _consultar_servicio(codigos: list[str]) -> list[dict]:
    cuerpo = urlencode({
        "where": "mpio_cdpmp IN (" + ",".join(f"'{c}'" for c in codigos) + ")",
        "outFields": "mpio_cdpmp,mpio_cnmbr,dpto_ccdgo,dpto_cnmbr", "outSR": "4326", "f": "json",
        "returnGeometry": "true", "maxAllowableOffset": "0.002", "geometryPrecision": "4"}).encode()
    try:
        with urlopen(Request(BASE, data=cuerpo, headers={"User-Agent": "polvora-actualizador/1.0"}), timeout=60) as r:
            j = json.loads(r.read())
    except (URLError, TimeoutError, ConnectionError, json.JSONDecodeError) as e:
        raise ConnectionError(f"Fuente de geometrías no disponible: {e}") from e
    if "error" in j:
        raise ConnectionError(f"Fuente de geometrías: {j['error']}")
    return j.get("features", [])


def desde_archivo(ruta: Path) -> Callable[[list[str]], list[dict]]:
    """Offline source for tests: an Esri JSON file like datos/municipios-afectados.json."""
    features = json.loads(Path(ruta).read_text(encoding="utf-8"))["features"]
    return lambda codigos: [f for f in features if f["attributes"]["mpio_cdpmp"] in set(codigos)]


def obtener(codigos: list[str], fuente: Callable[[list[str]], list[dict]] = _consultar_servicio) -> tuple[dict, list[str]]:
    """Returns ({code: {municipio, departamento, cod_dpto, rings}}, pending_codes). Never raises for a missing source."""
    if not codigos:
        return {}, []
    try:
        features = fuente(list(codigos))
    except ConnectionError:
        return {}, list(codigos)
    hallados = {}
    for f in features:
        a, g = f["attributes"], f.get("geometry") or {}
        if g.get("rings"):
            hallados[a["mpio_cdpmp"]] = {"municipio": nombre_propio(a["mpio_cnmbr"]), "departamento": nombre_propio(a["dpto_cnmbr"]),
                                         "cod_dpto": a["dpto_ccdgo"], "rings": g["rings"]}
    return hallados, [c for c in codigos if c not in hallados]


def punto_interior(rings: list[list[list[float]]]) -> tuple[float, float]:
    """A point guaranteed to be inside the polygon (centroid when it is, otherwise a grid search)."""
    def dentro(x, y):
        c = False
        for anillo in rings:
            for (x1, y1), (x2, y2) in zip(anillo, anillo[1:] + anillo[:1]):
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                    c = not c
        return c  # even-odd rule: holes (inner rings) are excluded

    area = cx = cy = 0.0
    for anillo in rings:
        for (x1, y1), (x2, y2) in zip(anillo, anillo[1:] + anillo[:1]):
            cruz = x1 * y2 - x2 * y1
            area += cruz; cx += (x1 + x2) * cruz; cy += (y1 + y2) * cruz
    if area:
        cx, cy = cx / (3 * area), cy / (3 * area)
        if dentro(cx, cy):
            return cx, cy
    xs = [p[0] for a in rings for p in a]; ys = [p[1] for a in rings for p in a]
    n = 40
    mejor = None
    for i in range(1, n):
        for j in range(1, n):
            x, y = min(xs) + (max(xs) - min(xs)) * i / n, min(ys) + (max(ys) - min(ys)) * j / n
            if dentro(x, y):
                d = abs(x - (min(xs) + max(xs)) / 2) + abs(y - (min(ys) + max(ys)) / 2)
                if mejor is None or d < mejor[0]:
                    mejor = (d, x, y)
    if mejor is None:
        raise ValueError("No se encontró un punto dentro del polígono")
    return mejor[1], mejor[2]
