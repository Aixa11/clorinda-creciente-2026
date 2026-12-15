"""Catálogo para la misión de apoyo en Clorinda, diciembre de 2026.

El recuadro sale del límite municipal de OpenStreetMap (relación 3305974),
ampliado hacia el río Paraguay. No inventa coordenadas.
"""

from __future__ import annotations

import json
from pathlib import Path

import planetary_computer
import pystac_client
import requests

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "datos"
# Municipio de Clorinda, Nominatim / OSM relación 3305974, más margen al este.
BBOX = [-57.77, -25.33, -57.67, -25.26]
DEM_URL = (
    "https://copernicus-dem-30m.s3.amazonaws.com/"
    "Copernicus_DSM_COG_10_S26_00_W058_00_DEM/"
    "Copernicus_DSM_COG_10_S26_00_W058_00_DEM.tif"
)


def descargar_dem() -> None:
    destino = SALIDA / "Copernicus_DSM_COG_10_S26_00_W058_00_DEM.tif"
    if destino.exists() and destino.stat().st_size > 1_000_000:
        print("dem ya existe", destino.stat().st_size)
        return
    print("descargando dem")
    with requests.get(DEM_URL, stream=True, timeout=180) as respuesta:
        respuesta.raise_for_status()
        total = 0
        with destino.open("wb") as archivo:
            for bloque in respuesta.iter_content(1024 * 1024):
                if bloque:
                    archivo.write(bloque)
                    total += len(bloque)
    print("dem bytes", total)


def buscar(coleccion: str, inicio: str, fin: str) -> list[dict]:
    catalogo = pystac_client.Client.open(
        "https://planetarycomputer.microsoft.com/api/stac/v1"
    )
    busqueda = catalogo.search(
        collections=[coleccion],
        bbox=BBOX,
        datetime=f"{inicio}/{fin}",
    )
    filas = []
    for item in busqueda.items():
        props = item.properties
        filas.append(
            {
                "coleccion": coleccion,
                "id": item.id,
                "fecha": props.get("datetime"),
                "plataforma": props.get("platform"),
                "orbita": props.get("sat:orbit_state"),
                "relativa": props.get("sat:relative_orbit"),
                "absoluta": props.get("sat:absolute_orbit"),
                "polarizaciones": props.get("sar:polarizations"),
                "producto": props.get("s1:product_identifier"),
                "nube": props.get("eo:cloud_cover"),
                "tile": props.get("s2:mgrs_tile"),
            }
        )
    return filas


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    descargar_dem()
    s1 = buscar("sentinel-1-rtc", "2026-11-01", "2026-12-15")
    s2 = buscar("sentinel-2-l2a", "2026-11-20", "2026-12-15")
    destino = SALIDA / "catalogo.json"
    destino.write_text(
        json.dumps({"bbox": BBOX, "sentinel1": s1, "sentinel2": s2}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print("s1", len(s1), "s2", len(s2))
    for fila in sorted(s1, key=lambda f: f["fecha"] or ""):
        print(
            "S1",
            fila["fecha"],
            fila["plataforma"],
            fila["orbita"],
            "rel",
            fila["relativa"],
            fila["id"][:48],
        )
    for fila in sorted(s2, key=lambda f: (f["nube"] is None, f["nube"] or 0)):
        if (fila["nube"] or 100) <= 40:
            print("S2", fila["fecha"], "nube", round(fila["nube"] or -1, 2), fila["tile"], fila["id"][:40])
