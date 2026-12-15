"""Apoyo a la emergencia hídrica de Clorinda, diciembre de 2026.

DEM Copernicus GLO-30, gamma0 RTC de Sentinel-1C (órbita relativa 68) y
MNDWI de Sentinel-2C. Las cifras zonales salen del ráster sin filtro.
La mediana de 5x5 queda solo en el ráster de lectura del radar.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

os.environ["PROJ_LIB"] = (
    r"C:\Users\HP\AppData\Local\Programs\Python\Python311\Lib\site-packages\rasterio\proj_data"
)
os.environ["PROJ_DATA"] = os.environ["PROJ_LIB"]

import geopandas as gpd
import numpy as np
import planetary_computer
import pystac_client
import rasterio
import requests
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import reproject, transform_bounds
from rasterio.windows import Window, from_bounds
from scipy.ndimage import median_filter
from shapely.geometry import LineString, box, mapping, shape
from shapely.ops import unary_union

RAIZ = Path(__file__).resolve().parents[1]
DEM_ORIGEN = RAIZ / "datos" / "Copernicus_DSM_COG_10_S26_00_W058_00_DEM.tif"
SALIDA = RAIZ / "resultados"
VECTOR = SALIDA / "vector"
CRS = "EPSG:5348"
BBOX = (-57.77, -25.33, -57.67, -25.26)
PASO_SAR = 10.0
PASO_DEM = 30.0
ESCENAS = {
    "20261125": "S1C_IW_GRDH_1SDV_20261125T091201_20261125T091226_010491_014F88_rtc",
    "20261207": "S1C_IW_GRDH_1SDV_20261207T091200_20261207T091225_010666_015558_rtc",
}
OPTICA = "S2C_MSIL2A_20261213T134731_R024_T21JVN_20261213T165004"
OPTICA_EXTRA = "S2C_MSIL2A_20261213T134731_R024_T21JVM_20261213T165004"
MASCARA_SCL = {0, 1, 3, 8, 9, 10}


def grilla(minx, miny, maxx, maxy, paso):
    minx = np.floor(minx / paso) * paso
    miny = np.floor(miny / paso) * paso
    maxx = np.ceil(maxx / paso) * paso
    maxy = np.ceil(maxy / paso) * paso
    ancho = int(round((maxx - minx) / paso))
    alto = int(round((maxy - miny) / paso))
    return from_origin(minx, maxy, paso, paso), ancho, alto, (minx, miny, maxx, maxy)


def escribir(ruta: Path, datos: np.ndarray, transform, nodata: float) -> None:
    perfil = {
        "driver": "GTiff",
        "height": datos.shape[0],
        "width": datos.shape[1],
        "count": 1,
        "dtype": "float32",
        "crs": CRS,
        "transform": transform,
        "nodata": nodata,
        "compress": "deflate",
        "tiled": True,
    }
    with rasterio.open(ruta, "w", **perfil) as dst:
        dst.write(datos.astype("float32"), 1)


def reproyectar(datos, transform, crs_origen, transform_destino, ancho, alto, resampling):
    destino = np.full((alto, ancho), np.nan, dtype="float32")
    reproject(
        source=np.where(np.isfinite(datos), datos, np.nan).astype("float32"),
        destination=destino,
        src_transform=transform,
        src_crs=crs_origen,
        dst_transform=transform_destino,
        dst_crs=CRS,
        resampling=resampling,
        src_nodata=np.nan,
        dst_nodata=np.nan,
    )
    return destino


def pendiente(elevacion: np.ndarray, paso_m: float) -> np.ndarray:
    valida = np.isfinite(elevacion)
    relleno = np.where(valida, elevacion, np.nanmedian(elevacion))
    dy, dx = np.gradient(relleno, paso_m, paso_m)
    grados = np.degrees(np.arctan(np.hypot(dx, dy))).astype("float32")
    grados[~valida] = np.nan
    return grados


def leer_ventana(href: str, caja_5348):
    with rasterio.open(href) as src:
        izquierda, abajo, derecha, arriba = transform_bounds(CRS, src.crs, *caja_5348, densify_pts=21)
        ventana = from_bounds(izquierda, abajo, derecha, arriba, src.transform)
        ventana = Window(
            int(np.floor(ventana.col_off)) - 2,
            int(np.floor(ventana.row_off)) - 2,
            int(np.ceil(ventana.width)) + 4,
            int(np.ceil(ventana.height)) + 4,
        )
        datos = src.read(1, window=ventana, boundless=True).astype("float32")
        if src.nodata is not None:
            datos[datos == src.nodata] = np.nan
        return datos, src.window_transform(ventana), src.crs


def a_db(lineal: np.ndarray) -> np.ndarray:
    decibelios = np.full_like(lineal, np.nan)
    validos = np.isfinite(lineal) & (lineal > 0)
    decibelios[validos] = 10 * np.log10(lineal[validos])
    return decibelios


def resumen_valores(valores: np.ndarray) -> dict:
    if valores.size == 0:
        return {"pixeles": 0}
    return {
        "pixeles": int(valores.size),
        "mediana": round(float(np.median(valores)), 2),
        "p25": round(float(np.percentile(valores, 25)), 2),
        "p75": round(float(np.percentile(valores, 75)), 2),
    }


def zonal(ruta: Path, geometrias: dict) -> dict:
    with rasterio.open(ruta) as src:
        imagen = src.read(1)
        salida = {}
        for nombre, geometria in geometrias.items():
            mascara = rasterize(
                [(mapping(geometria), 1)],
                out_shape=imagen.shape,
                transform=src.transform,
                fill=0,
                dtype="uint8",
                all_touched=True,
            )
            valores = imagen[mascara == 1]
            valores = valores[np.isfinite(valores)]
            if src.nodata is not None:
                valores = valores[valores != src.nodata]
            salida[nombre] = resumen_valores(valores)
        return salida


def fraccion(ruta: Path, geometrias: dict, regla) -> dict:
    with rasterio.open(ruta) as src:
        imagen = src.read(1)
        salida = {}
        for nombre, geometria in geometrias.items():
            mascara = rasterize(
                [(mapping(geometria), 1)],
                out_shape=imagen.shape,
                transform=src.transform,
                fill=0,
                dtype="uint8",
                all_touched=True,
            )
            valores = imagen[mascara == 1]
            valores = valores[np.isfinite(valores)]
            if src.nodata is not None:
                valores = valores[valores != src.nodata]
            if valores.size == 0:
                salida[nombre] = {"pixeles": 0, "fraccion": None}
            else:
                salida[nombre] = {
                    "pixeles": int(valores.size),
                    "fraccion": round(float(np.mean(regla(valores))), 3),
                }
        return salida


def guardar(nombre: str, geometria, crs="EPSG:4326") -> None:
    gpd.GeoDataFrame({"nombre": [nombre]}, geometry=[geometria], crs=crs).to_file(
        VECTOR / f"{nombre}.geojson", driver="GeoJSON"
    )


def lineas_overpass(elementos: list[dict]) -> list:
    trazos = []
    for elemento in elementos:
        if elemento.get("type") != "way" or "geometry" not in elemento:
            continue
        coords = [(punto["lon"], punto["lat"]) for punto in elemento["geometry"]]
        if len(coords) >= 2:
            trazos.append(LineString(coords))
    return trazos


def traer_vectores():
    cabecera = {"User-Agent": "Proyecto-Clorinda-Aixa-Benitez/1.0"}
    municipio_json = requests.get(
        "https://nominatim.openstreetmap.org/lookup",
        params={"osm_ids": "R3305974", "format": "geojson", "polygon_geojson": 1},
        headers=cabecera,
        timeout=60,
    )
    municipio_json.raise_for_status()
    municipio = shape(municipio_json.json()["features"][0]["geometry"])
    consulta = """
    [out:json][timeout:90];
    (
      way["waterway"="river"](-25.33,-57.77,-25.26,-57.67);
      way["highway"~"primary|secondary|trunk"](-25.33,-57.77,-25.26,-57.67);
    );
    out geom;
    """
    respuesta = None
    for servidor in (
        "https://overpass.openstreetmap.fr/api/interpreter",
        "https://overpass-api.de/api/interpreter",
    ):
        try:
            candidato = requests.post(
                servidor, data={"data": consulta}, headers=cabecera, timeout=120
            )
            candidato.raise_for_status()
            if "json" not in (candidato.headers.get("content-type") or ""):
                raise requests.RequestException(candidato.headers.get("content-type"))
            respuesta = candidato
            print("overpass", servidor)
            break
        except requests.RequestException as error:
            print("overpass fallo", servidor, error)
    if respuesta is None:
        raise RuntimeError("ningun servidor de Overpass respondio")
    elementos = respuesta.json()["elements"]
    rios = []
    rutas = []
    for elemento in elementos:
        tags = elemento.get("tags") or {}
        trazo = lineas_overpass([elemento])
        if not trazo:
            continue
        if "waterway" in tags:
            rios.extend(trazo)
        if "highway" in tags:
            rutas.extend(trazo)
    if not rios or not rutas:
        raise RuntimeError(f"overpass rio={len(rios)} rutas={len(rutas)}")
    return municipio, unary_union(rios), unary_union(rutas)


def perfil(elevacion, transform, linea) -> list[dict]:
    puntos = []
    distancia = 0.0
    while distancia <= linea.length:
        punto = linea.interpolate(distancia)
        columna, fila = ~transform * (punto.x, punto.y)
        columna = int(round(columna))
        fila = int(round(fila))
        valor = None
        if 0 <= fila < elevacion.shape[0] and 0 <= columna < elevacion.shape[1]:
            muestra = float(elevacion[fila, columna])
            if np.isfinite(muestra):
                valor = round(muestra, 2)
        puntos.append({"distancia_m": round(distancia, 1), "elevacion_m": valor})
        distancia += 30
    return puntos


def main() -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    VECTOR.mkdir(parents=True, exist_ok=True)
    municipio_4326, rio_4326, rutas_4326 = traer_vectores()
    ventana_4326 = box(*BBOX)
    municipio_m = gpd.GeoSeries([municipio_4326], crs="EPSG:4326").to_crs(CRS).iloc[0]
    rio_m = gpd.GeoSeries([rio_4326], crs="EPSG:4326").to_crs(CRS).iloc[0].buffer(200)
    rutas_m = gpd.GeoSeries([rutas_4326], crs="EPSG:4326").to_crs(CRS).iloc[0].buffer(40)
    recuadro_m = gpd.GeoSeries([ventana_4326], crs="EPSG:4326").to_crs(CRS).iloc[0]
    afuera = recuadro_m.difference(municipio_m)
    geometrias = {
        "municipio": municipio_m,
        "franja_rio_200m": rio_m.intersection(recuadro_m),
        "rutas_40m": rutas_m.intersection(recuadro_m),
        "afuera_del_ejido": afuera,
    }
    guardar("municipio", municipio_4326)
    guardar("rio", rio_4326)
    guardar("rutas", rutas_4326)
    guardar("recuadro", ventana_4326)
    provincias = gpd.read_file(
        RAIZ / "datos" / "naturalearth" / "ne_10m_admin_1_states_provinces.shp"
    )
    formosa = provincias[provincias["name"].str.contains("Formosa", case=False, na=False)]
    formosa.to_crs("EPSG:4326").to_file(VECTOR / "formosa.geojson", driver="GeoJSON")
    centro = municipio_m.centroid
    punto = gpd.GeoSeries([centro], crs=CRS).to_crs("EPSG:4326")
    gpd.GeoDataFrame({"nombre": ["Clorinda"]}, geometry=punto, crs="EPSG:4326").to_file(
        VECTOR / "punto.geojson", driver="GeoJSON"
    )

    transform_sar, ancho_sar, alto_sar, caja = grilla(*recuadro_m.bounds, PASO_SAR)
    transform_dem, ancho_dem, alto_dem, _ = grilla(*recuadro_m.bounds, PASO_DEM)

    with rasterio.open(DEM_ORIGEN) as src:
        oeste, sur, este, norte = transform_bounds(CRS, src.crs, *caja, densify_pts=21)
        ventana = from_bounds(oeste, sur, este, norte, src.transform)
        crudo = src.read(1, window=ventana).astype("float32")
        transform_crudo = src.window_transform(ventana)
        crs_dem = src.crs
        print("dem ventana", crudo.shape, "crs", crs_dem)
    elevacion = reproyectar(
        crudo, transform_crudo, crs_dem, transform_dem, ancho_dem, alto_dem, Resampling.bilinear
    )
    grados = pendiente(elevacion, PASO_DEM)
    escribir(SALIDA / "dem_elevacion_m.tif", elevacion, transform_dem, -9999)
    escribir(SALIDA / "dem_pendiente_grados.tif", grados, transform_dem, -9999)

    catalogo = pystac_client.Client.open(
        "https://planetarycomputer.microsoft.com/api/stac/v1"
    )
    coleccion_sar = catalogo.get_collection("sentinel-1-rtc")
    vv = {}
    metadatos = {}
    for clave, item_id in ESCENAS.items():
        item = planetary_computer.sign(coleccion_sar.get_item(item_id))
        lineal, transform_src, crs_src = leer_ventana(item.assets["vv"].href, caja)
        decibelios = a_db(
            reproyectar(lineal, transform_src, crs_src, transform_sar, ancho_sar, alto_sar, Resampling.bilinear)
        )
        vv[clave] = decibelios
        escribir(SALIDA / f"vv_{clave}_db.tif", decibelios, transform_sar, -9999)
        metadatos[clave] = {
            "item": item.id,
            "fecha": item.properties.get("datetime"),
            "plataforma": item.properties.get("platform"),
            "orbita_relativa": item.properties.get("sat:relative_orbit"),
            "orbita_absoluta": item.properties.get("sat:absolute_orbit"),
            "pasada": item.properties.get("sat:orbit_state"),
            "modo": item.properties.get("sar:instrument_mode"),
            "identificador": item.properties.get("s1:product_identifier"),
            "proyeccion_original": item.properties.get("proj:code"),
        }
        print("sar", clave, "mediana", round(float(np.nanmedian(decibelios)), 2))

    diferencia = vv["20261207"] - vv["20261125"]
    escribir(SALIDA / "vv_diferencia_db.tif", diferencia, transform_sar, -9999)
    lectura = median_filter(np.where(np.isfinite(diferencia), diferencia, 0), size=5).astype("float32")
    lectura[~np.isfinite(diferencia)] = np.nan
    escribir(SALIDA / "vv_diferencia_lectura_db.tif", lectura, transform_sar, -9999)

    coleccion_s2 = catalogo.get_collection("sentinel-2-l2a")
    verde = None
    swir = None
    scl = None
    transform_verde = crs_verde = None
    for item_id in (OPTICA, OPTICA_EXTRA):
        item = planetary_computer.sign(coleccion_s2.get_item(item_id))
        try:
            datos_b03, transform_b03, crs_b03 = leer_ventana(item.assets["B03"].href, caja)
        except Exception as error:
            print("sin cruce", item_id, error)
            continue
        if not np.isfinite(datos_b03).any():
            print("vacio", item_id)
            continue
        datos_b11, transform_b11, crs_b11 = leer_ventana(item.assets["B11"].href, caja)
        datos_scl, transform_scl, crs_scl = leer_ventana(item.assets["SCL"].href, caja)
        b03 = reproyectar(datos_b03, transform_b03, crs_b03, transform_sar, ancho_sar, alto_sar, Resampling.bilinear)
        b11 = reproyectar(datos_b11, transform_b11, crs_b11, transform_sar, ancho_sar, alto_sar, Resampling.bilinear)
        scl_item = reproyectar(datos_scl, transform_scl, crs_scl, transform_sar, ancho_sar, alto_sar, Resampling.nearest)
        if verde is None:
            verde, swir, scl = b03, b11, scl_item
            metadatos["optica"] = {
                "item": item.id,
                "fecha": item.properties.get("datetime"),
                "plataforma": item.properties.get("platform"),
                "nube_escena": item.properties.get("eo:cloud_cover"),
                "tile": item.properties.get("s2:mgrs_tile"),
            }
        else:
            faltan = ~np.isfinite(verde) & np.isfinite(b03)
            verde[faltan] = b03[faltan]
            swir[faltan] = b11[faltan]
            scl[faltan] = scl_item[faltan]
            metadatos["optica"]["item_extra"] = item.id
            metadatos["optica"]["nube_extra"] = item.properties.get("eo:cloud_cover")
        print("optica", item_id, "nube", item.properties.get("eo:cloud_cover"))

    suma = verde + swir
    mndwi = np.full_like(verde, np.nan)
    validos = np.isfinite(verde) & np.isfinite(swir) & (np.abs(suma) > 1)
    mndwi[validos] = (verde[validos] - swir[validos]) / suma[validos]
    invalido = np.isin(np.round(scl), list(MASCARA_SCL)) | ~np.isfinite(scl)
    mndwi[invalido] = np.nan
    escribir(SALIDA / "mndwi_20261213.tif", mndwi, transform_sar, -9999)
    agua_scl = (np.round(scl) == 6) & np.isfinite(scl)
    escribir(SALIDA / "scl_agua_20261213.tif", agua_scl.astype("float32"), transform_sar, -9999)

    estadisticas = {
        "elevacion_m": zonal(SALIDA / "dem_elevacion_m.tif", geometrias),
        "pendiente_grados": zonal(SALIDA / "dem_pendiente_grados.tif", geometrias),
        "vv_20261125_db": zonal(SALIDA / "vv_20261125_db.tif", geometrias),
        "vv_20261207_db": zonal(SALIDA / "vv_20261207_db.tif", geometrias),
        "vv_diferencia_db": zonal(SALIDA / "vv_diferencia_db.tif", geometrias),
        "mndwi_20261213": zonal(SALIDA / "mndwi_20261213.tif", geometrias),
    }
    iqr_ejido = (
        estadisticas["vv_diferencia_db"]["municipio"]["p75"]
        - estadisticas["vv_diferencia_db"]["municipio"]["p25"]
    )
    umbral = -max(iqr_ejido, 1.0)
    partes = {
        "caida_mayor_que_el_iqr_del_ejido": fraccion(
            SALIDA / "vv_diferencia_db.tif", geometrias, lambda valores: valores < umbral
        ),
        "mndwi_positivo": fraccion(
            SALIDA / "mndwi_20261213.tif", geometrias, lambda valores: valores > 0
        ),
        "scl_clase_agua": fraccion(
            SALIDA / "scl_agua_20261213.tif", geometrias, lambda valores: valores > 0.5
        ),
    }
    linea = LineString([(recuadro_m.bounds[0], centro.y), (recuadro_m.bounds[2], centro.y)])
    traza = perfil(elevacion, transform_dem, linea)
    validos_perfil = [punto["elevacion_m"] for punto in traza if punto["elevacion_m"] is not None]
    resumen = {
        "crs": CRS,
        "bbox": BBOX,
        "umbral_caida_db": round(float(umbral), 2),
        "iqr_diferencia_ejido_db": round(float(iqr_ejido), 2),
        "fuentes_vector": {
            "municipio": "OpenStreetMap, relación 3305974, vía Nominatim",
            "rio_y_rutas": "OpenStreetMap, vía Overpass. Franja de 200 m y rutas con 40 m de ancho de lectura.",
            "provincia": "Natural Earth admin-1, 10 m",
        },
        "escenas": metadatos,
        "estadisticas": estadisticas,
        "fracciones": partes,
        "perfil": traza,
        "perfil_min_m": min(validos_perfil),
        "perfil_max_m": max(validos_perfil),
        "diferencia_recorte": {
            "p2": round(float(np.nanpercentile(diferencia, 2)), 2),
            "p50": round(float(np.nanpercentile(diferencia, 50)), 2),
            "p98": round(float(np.nanpercentile(diferencia, 98)), 2),
        },
        "elevacion_recorte": {
            "p2": round(float(np.nanpercentile(elevacion, 2)), 2),
            "p50": round(float(np.nanpercentile(elevacion, 50)), 2),
            "p98": round(float(np.nanpercentile(elevacion, 98)), 2),
        },
    }
    (SALIDA / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print("umbral", resumen["umbral_caida_db"])
    print(json.dumps(estadisticas["vv_diferencia_db"], ensure_ascii=False, indent=2))
    print(json.dumps(partes, ensure_ascii=False, indent=2))
    print("LISTO")


if __name__ == "__main__":
    main()
