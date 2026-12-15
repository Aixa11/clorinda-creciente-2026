<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-1c1f24?style=flat-square" alt="Python 3.11" />
  <img src="https://img.shields.io/badge/QGIS-3.44-1c1f24?style=flat-square" alt="QGIS 3.44" />
  <img src="https://img.shields.io/badge/CRS-EPSG%3A5348-1c1f24?style=flat-square" alt="EPSG:5348" />
  <img src="https://img.shields.io/badge/licencia-MIT-1c1f24?style=flat-square" alt="MIT" />
</p>

<h1 align="center">Clorinda, creciente de diciembre de 2026</h1>

<p align="center">
  <strong>Mide el terreno · Compara la misma órbita · Marca el agua donde el cielo deja ver · No usa el límite municipal como orilla</strong>
</p>

<p align="center">
  <a href="./docs/benitez-2026-clorinda.md">Artículo</a>
  ·
  <a href="./entrega/informe_clorinda.pdf">Nota técnica</a>
  ·
  <a href="./entrega/mapa_clorinda.pdf">Lámina</a>
  ·
  <a href="./CITATION.cff">Citación</a>
  ·
  <a href="./LICENSE">Licencia</a>
</p>

## Qué es este estudio

Estudio replicable de geomática para el apoyo a una emergencia hídrica. El caso es Clorinda, Formosa, en la creciente del río Paraguay de diciembre de 2026. La pregunta es si el polígono del municipio y las rutas principales coinciden con el agua, o si el agua está en el río y en el bajo de afuera.

El método lo practiqué en la Diplomatura en Geomática de la Facultad de Ingeniería del Ejército (UNDEF). Este repositorio no es la entrega de ese trabajo final. El caso, las escenas y las cifras son de Clorinda.

Autora: Aixa Benitez.

## La pregunta, en tres lecturas

Cada sensor contesta una cosa distinta. Juntarlos sirve para no pedirle al mapa una respuesta que no tiene.

| Recuadro | Qué activa | Qué quedó medido |
| --- | --- | --- |
| Elevación | Tránsito y obstáculo | El ejido está en 63,14 m y la franja del río en 59,60 m. Las rutas, en 62,11 m. |
| Diferencia VV | Detección de cambios | Del 25 de noviembre al 7 de diciembre la bajada es de 0,57 dB en el ejido y de 0,79 dB junto al río. Dentro del ejido la variación es de 2,69 dB. |
| MNDWI, 13 de diciembre | Dónde hay agua | El índice positivo ocupa el 30,4 % de la franja del río, el 2,0 % de las rutas y el 0,1 % del ejido. |

La defensa, en esta lámina, se activa en esa tabla. Quien corta una ruta o evacua un sector necesita saber si el agua medida está en el río o en el pueblo. En estas escenas está en la franja del río y afuera del ejido. La línea del municipio no es la orilla.

<p align="center">
  <img src="./entrega/mapa_clorinda.png" alt="Lámina de Clorinda. Elevación, diferencia de VV y MNDWI, con el municipio, los ríos y las rutas." width="100%" />
</p>

<p align="center">
  <em>Lámina A3, escala 1:64.051. Los tres recuadros comparten extensión. El texto de la derecha es la lectura para el terreno.</em>
</p>

## Qué incluye

- El artículo, con fórmulas, escenas, tablas y la discusión: [`docs/benitez-2026-clorinda.md`](docs/benitez-2026-clorinda.md).
- La nota técnica en PDF: [`entrega/informe_clorinda.pdf`](entrega/informe_clorinda.pdf).
- La lámina A3, a 1:64.051, en PDF, PNG y JPG.
- El proyecto QGIS [`proyecto_clorinda.qgz`](proyecto_clorinda.qgz), con rutas relativas.
- Los ráster derivados, las zonas vectoriales y `resultados/resumen.json`, que guarda cada mediana.
- El código para bajar el catálogo, calcular y volver a armar el informe y la lámina.

## Qué no hace

- No reemplaza el parte de evacuación ni la lectura del hidrómetro de Pilcomayo.
- No afirma que las calles hayan estado secas el 10 de diciembre. El radar es del 7 a las 09:12 UTC. La óptica clara es del 13. El 8 de diciembre la escena óptica está cubierta de nubes y no se usó.
- No convierte los metros del Copernicus DEM en la altura del río. Una cifra es terreno. La otra es una regla de puerto.
- No mezcla la órbita relativa 141 del 12 de diciembre con la pareja de la órbita 68.
- No trata el ancho de 200 m ni el de 40 m como un límite legal. Son reglas de muestreo.

## Escenas

| Sensor | Fecha | Identificador | Para qué entra |
| --- | --- | --- | --- |
| Sentinel-1C, órbita 68 | 25 nov 2026, 09:12 UTC | `S1C_IW_GRDH_1SDV_20261125T091201_20261125T091226_010491_014F88_A901` | Estado anterior al salto informado a fin de noviembre |
| Sentinel-1C, órbita 68 | 7 dic 2026, 09:12 UTC | `S1C_IW_GRDH_1SDV_20261207T091200_20261207T091225_010666_015558_1D6C` | Mañana previa a las evacuaciones informadas para el 8 |
| Sentinel-2C | 13 dic 2026, 13:47 UTC | `S2C_MSIL2A_20261213T134731_R024_T21JVN_20261213T165004` | Agua óptica, 0,003 % de nube |
| Sentinel-2C | 13 dic 2026, 13:47 UTC | `S2C_MSIL2A_20261213T134731_R024_T21JVM_20261213T165004` | Completa el recorte, 1,03 % de nube |
| Copernicus DEM GLO-30 | tesela S26 W058 | `Copernicus_DSM_COG_10_S26_00_W058_00_DEM` | Terreno a 30 m |

El sistema de las cifras en metros es POSGAR 2007 / Argentina Faja 6 (EPSG:5348).

## Estructura

```text
codigo/          búsqueda, cálculo, nota técnica y lámina
datos/           catálogo STAC y rosa de los vientos
docs/            artículo
entrega/         PDF, PNG y JPG para leer sin abrir QGIS
resultados/      ráster derivados, zonas y resumen.json
proyecto_clorinda.qgz
```

## Reproducción

Hace falta Python 3.11, las librerías de `requirements.txt` y, solo para la lámina, QGIS 3.44. El DEM crudo no está en el repositorio: pesa unos 45 MB y se vuelve a descargar. Los ráster ya calculados sí están, y alcanzan para abrir el proyecto.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python codigo/buscar_datos.py
python codigo/procesar.py
python codigo/informe.py
```

`procesar.py` espera el tile en `datos/` y, si se quiere regenerar el contorno de Formosa, la capa administrativa de Natural Earth a 10 m en `datos/naturalearth/ne_10m_admin_1_states_provinces.shp`. El archivo `resultados/vector/formosa.geojson` ya está calculado.

La lámina se arma con el Python que trae QGIS, no con el del entorno virtual:

```powershell
& "C:\Program Files\QGIS 3.44.14\bin\python-qgis-ltr.bat" codigo/hacer_mapa.py
```

Si QGIS está en otra carpeta, hay que cambiar el prefijo al inicio de `codigo/hacer_mapa.py`.

Antes de correr `rasterio` en Windows, `PROJ_LIB` tiene que apuntar al `proj_data` de rasterio. Un `proj.db` de otra instalación, por ejemplo PostGIS, hace fallar la reproyección. `procesar.py` lo asigna para el intérprete de Python 3.11 usado en este estudio. Si el tuyo está en otra ruta, corregí esa línea.

## Fórmulas que usa el cálculo

Potencia lineal del radar, en decibelios. Solo entra el gamma0 mayor que cero.

$$
VV_{dB} = 10 \log_{10}(\gamma^0)
$$

Diferencia de la pareja. Un valor negativo es una bajada del retorno.

$$
\Delta VV = VV_{7\,dic} - VV_{25\,nov}
$$

Pendiente sobre la grilla de 30 m. El resultado se informa en grados.

$$
s = \arctan\left(\sqrt{\left(\frac{\partial z}{\partial x}\right)^2 + \left(\frac{\partial z}{\partial y}\right)^2}\right)
$$

Agua óptica, índice de Xu (2006). El signo positivo es agua abierta.

$$
MNDWI = \frac{B_{03} - B_{11}}{B_{03} + B_{11}}
$$

El desarrollo, las máscaras y el umbral de −2,69 dB están en el [artículo](docs/benitez-2026-clorinda.md).

## Cómo citar

Benitez, A. (2026). *Agua, relieve y tránsito en Clorinda durante la creciente de diciembre de 2026.* Repositorio de estudio. https://github.com/Aixa11/clorinda-creciente-2026

El archivo `CITATION.cff` tiene los mismos datos.

## Licencias de los datos

El código y este texto van bajo MIT. Ver [LICENSE](LICENSE).

Los datos no son míos y conservan la licencia de quien los publica:

- Copernicus DEM: programa Copernicus.
- Sentinel-1 y Sentinel-2: Agencia Espacial Europea, leídos por Planetary Computer.
- OpenStreetMap: © colaboradores de OpenStreetMap, ODbL.
- Natural Earth: dominio público.

Las alturas de río citadas en el artículo salen de notas de Infobae (10 de diciembre de 2026) y La Nación (14 de diciembre de 2026), que a su vez citan lecturas de Prefectura. No las volví a medir.

## Autoría

Aixa Benitez. El cálculo, la lámina y el texto de este repositorio son el estudio independiente de la creciente de Clorinda.
