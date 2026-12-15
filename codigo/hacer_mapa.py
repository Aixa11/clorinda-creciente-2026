"""Lámina del proyecto propio: Clorinda, creciente de diciembre de 2026."""

import json
from pathlib import Path

from qgis.core import (
    QgsApplication,
    QgsColorRampShader,
    QgsCoordinateReferenceSystem,
    QgsFillSymbol,
    QgsLayoutExporter,
    QgsLayoutItemLabel,
    QgsLayoutItemMap,
    QgsLayoutItemMapGrid,
    QgsLayoutItemPicture,
    QgsLayoutItemScaleBar,
    QgsLayoutItemShape,
    QgsLayoutMeasurement,
    QgsLayoutPoint,
    QgsLayoutSize,
    QgsLineSymbol,
    QgsMarkerSymbol,
    QgsPrintLayout,
    QgsProject,
    QgsRasterLayer,
    QgsRasterShader,
    QgsRectangle,
    QgsSingleBandPseudoColorRenderer,
    QgsTextBufferSettings,
    QgsTextFormat,
    QgsUnitTypes,
    QgsVectorLayer,
)
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QFont

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "resultados"
ENTREGA = RAIZ / "entrega"
VECTOR = RESULTADOS / "vector"
ROSA = RAIZ / "datos" / "rosa_vientos.svg"

QgsApplication.setPrefixPath(r"C:\Program Files\QGIS 3.44.14\apps\qgis-ltr", True)
qgs = QgsApplication([], False)
qgs.initQgis()
proyecto = QgsProject.instance()
crs = QgsCoordinateReferenceSystem("EPSG:5348")
wgs = QgsCoordinateReferenceSystem("EPSG:4326")
proyecto.setCrs(crs)


def formato(tamano, color="#1a1a1a", buffer=False, negrita=False):
    fuente = QFont("Arial", int(tamano))
    fuente.setBold(negrita)
    texto = QgsTextFormat()
    texto.setFont(fuente)
    texto.setSize(float(tamano))
    texto.setColor(QColor(color))
    if buffer:
        borde = QgsTextBufferSettings()
        borde.setEnabled(True)
        borde.setSize(0.6)
        borde.setColor(QColor("white"))
        texto.setBuffer(borde)
    return texto


def etiqueta(layout, texto, x, y, ancho, alto, tamano=8, color="#1a1a1a", negrita=False, fondo=None, alineacion=Qt.AlignLeft):
    item = QgsLayoutItemLabel(layout)
    item.setText(texto)
    item.setTextFormat(formato(tamano, color, negrita=negrita))
    item.setHAlign(alineacion)
    item.setVAlign(Qt.AlignVCenter)
    if fondo:
        item.setBackgroundEnabled(True)
        item.setBackgroundColor(QColor(fondo))
    item.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    item.attemptResize(QgsLayoutSize(ancho, alto, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(item)
    return item


def coma(valor, decimales=0):
    return f"{valor:,.{decimales}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def caja(layout, x, y, ancho, alto, relleno, borde="12,48,84,255", grosor="0.3"):
    forma = QgsLayoutItemShape(layout)
    forma.setShapeType(QgsLayoutItemShape.Rectangle)
    forma.setSymbol(
        QgsFillSymbol.createSimple({"color": relleno, "outline_color": borde, "outline_width": grosor})
    )
    forma.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    forma.attemptResize(QgsLayoutSize(ancho, alto, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(forma)


def fijar(mapa, ancho, alto, extension):
    tamanio = QgsLayoutSize(ancho, alto, QgsUnitTypes.LayoutMillimeters)
    mapa.attemptResize(tamanio)
    mapa.setFixedSize(tamanio)
    mapa.zoomToExtent(extension)


def rampa(capa, items):
    shader = QgsRasterShader()
    funcion = QgsColorRampShader()
    funcion.setColorRampType(QgsColorRampShader.Interpolated)
    funcion.setClip(True)
    funcion.setColorRampItemList(
        [QgsColorRampShader.ColorRampItem(valor, QColor(color), rotulo) for valor, color, rotulo in items]
    )
    shader.setRasterShaderFunction(funcion)
    render = QgsSingleBandPseudoColorRenderer(capa.dataProvider(), 1, shader)
    render.setClassificationMin(items[0][0])
    render.setClassificationMax(items[-1][0])
    capa.setRenderer(render)


def poligono(archivo, nombre, color):
    capa = QgsVectorLayer(str(VECTOR / archivo), nombre, "ogr")
    if not capa.isValid():
        raise RuntimeError(nombre)
    capa.renderer().setSymbol(
        QgsFillSymbol.createSimple({"color": "0,0,0,0", "outline_color": color, "outline_width": "0.6"})
    )
    return capa


def trazo(archivo, nombre, color, grosor):
    capa = QgsVectorLayer(str(VECTOR / archivo), nombre, "ogr")
    if not capa.isValid():
        raise RuntimeError(nombre)
    capa.renderer().setSymbol(QgsLineSymbol.createSimple({"color": color, "width": grosor}))
    return capa


def grilla(mapa):
    retícula = mapa.grid()
    retícula.setEnabled(True)
    retícula.setCrs(wgs)
    retícula.setIntervalX(0.02)
    retícula.setIntervalY(0.02)
    retícula.setAnnotationEnabled(True)
    retícula.setAnnotationPrecision(0)
    retícula.setAnnotationFormat(QgsLayoutItemMapGrid.DegreeMinute)
    retícula.setAnnotationFrameDistance(0.6)
    for lado in (
        QgsLayoutItemMapGrid.Top,
        QgsLayoutItemMapGrid.Bottom,
        QgsLayoutItemMapGrid.Left,
        QgsLayoutItemMapGrid.Right,
    ):
        retícula.setAnnotationPosition(QgsLayoutItemMapGrid.InsideMapFrame, lado)
        ocultar = lado in (QgsLayoutItemMapGrid.Top, QgsLayoutItemMapGrid.Right)
        retícula.setAnnotationDisplay(
            QgsLayoutItemMapGrid.HideAll if ocultar else QgsLayoutItemMapGrid.ShowAll, lado
        )
    retícula.setFrameStyle(QgsLayoutItemMapGrid.ExteriorTicks)
    retícula.setAnnotationTextFormat(formato(5.2, "#10233f", buffer=True))
    retícula.setLineSymbol(QgsLineSymbol.createSimple({"color": "16,35,63,80", "width": "0.12"}))


def rosa(layout, x, y):
    if not ROSA.exists():
        return
    imagen = QgsLayoutItemPicture(layout)
    imagen.setPicturePath(str(ROSA))
    imagen.setResizeMode(QgsLayoutItemPicture.Zoom)
    imagen.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    imagen.attemptResize(QgsLayoutSize(14, 14, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(imagen)


def barra(layout, mapa, x, y):
    escala = QgsLayoutItemScaleBar(layout)
    escala.setLinkedMap(mapa)
    escala.setStyle("Single Box")
    escala.setUnits(QgsUnitTypes.DistanceKilometers)
    escala.setUnitsPerSegment(1)
    escala.setNumberOfSegments(2)
    escala.setUnitLabel("km")
    escala.setTextFormat(formato(6, "#10233f"))
    escala.setFillColor(QColor("white"))
    escala.setFillColor2(QColor(12, 48, 84))
    escala.setLineWidth(0.2)
    escala.setBackgroundEnabled(True)
    escala.setBackgroundColor(QColor(255, 255, 255, 230))
    escala.setFrameEnabled(True)
    escala.setFrameStrokeColor(QColor(12, 48, 84))
    escala.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    escala.attemptResize(QgsLayoutSize(42, 8, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(escala)


elevacion = QgsRasterLayer(str(RESULTADOS / "dem_elevacion_m.tif"), "Elevación", "gdal")
diferencia = QgsRasterLayer(str(RESULTADOS / "vv_diferencia_lectura_db.tif"), "Diferencia VV", "gdal")
mndwi = QgsRasterLayer(str(RESULTADOS / "mndwi_20261213.tif"), "MNDWI 13 dic 2026", "gdal")
for capa in (elevacion, diferencia, mndwi):
    if not capa.isValid():
        raise RuntimeError(capa.name())

rampa(
    elevacion,
    [(54.0, "#f7f4ec", "54 m"), (61.8, "#d7c4a3", "61,8"), (65.2, "#8c6239", "65,2 m")],
)
rampa(
    diferencia,
    [(-4.0, "#2166ac", "−4 dB"), (0.0, "#f7f7f7", "0"), (4.0, "#b2182b", "+4 dB")],
)
rampa(
    mndwi,
    [(-0.40, "#f6e8c3", "−0,40"), (0.0, "#f7f7f7", "0"), (0.40, "#2166ac", "0,40")],
)

municipio = poligono("municipio.geojson", "Municipio de Clorinda", "7,48,84,255")
rio = trazo("rio.geojson", "Ríos", "29,78,137,255", "0.55")
rutas = trazo("rutas.geojson", "Rutas primarias y secundarias", "40,40,40,255", "0.45")
formosa = poligono("formosa.geojson", "Formosa", "12,48,84,255")
formosa.renderer().setSymbol(
    QgsFillSymbol.createSimple({"color": "198,216,232,255", "outline_color": "12,48,84,255", "outline_width": "0.35"})
)
punto = QgsVectorLayer(str(VECTOR / "punto.geojson"), "Clorinda", "ogr")
punto.renderer().setSymbol(
    QgsMarkerSymbol.createSimple(
        {"name": "circle", "size": "2.6", "color": "180,30,30,255", "outline_color": "255,255,255,255", "outline_width": "0.4"}
    )
)
recuadro = poligono("recuadro.geojson", "Recuadro de trabajo", "180,30,30,255")

for capa in (recuadro, punto, formosa, rutas, rio, municipio, mndwi, diferencia, elevacion):
    proyecto.addMapLayer(capa)

layout = QgsPrintLayout(proyecto)
layout.initializeDefaults()
layout.setName("Clorinda creciente 2026")
layout.pageCollection().pages()[0].setPageSize(QgsLayoutSize(420, 297, QgsUnitTypes.LayoutMillimeters))
proyecto.layoutManager().addLayout(layout)

caja(layout, 0, 0, 420, 16, "12,48,84,255", "12,48,84,255", "0")
etiqueta(layout, "Agua y tránsito en Clorinda, creciente de diciembre de 2026", 6, 0.4, 400, 8, 13, "white", True)
etiqueta(
    layout,
    "Misión de apoyo a la emergencia hídrica  ·  Formosa  ·  Elevación, diferencia VV y agua óptica",
    6, 8.6, 400, 6, 8, "#d6e4f0",
)

extension = QgsRectangle(diferencia.extent())
ancho_mm = 158.0
alto_mm = ancho_mm * extension.height() / extension.width()
x1, x2 = 6.0, 6.0 + ancho_mm + 5.0
y1 = 18.0
y2 = 18.0 + alto_mm + 4.0
contornos = [municipio, rio, rutas]


def panel(capas, x, y, titulo, funcion):
    mapa = QgsLayoutItemMap(layout)
    mapa.setLayers(capas)
    mapa.setCrs(crs)
    mapa.setKeepLayerSet(True)
    mapa.setFrameEnabled(True)
    mapa.setFrameStrokeColor(QColor(12, 48, 84))
    mapa.setFrameStrokeWidth(QgsLayoutMeasurement(0.35, QgsUnitTypes.LayoutMillimeters))
    mapa.setBackgroundColor(QColor("#f4f1ea"))
    mapa.attemptMove(QgsLayoutPoint(x, y, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(mapa)
    grilla(mapa)
    fijar(mapa, ancho_mm, alto_mm, QgsRectangle(extension))
    etiqueta(layout, titulo, x + 2, y + 2, 46, 5, 6.2, "#10233f", True, fondo="#ffffff")
    etiqueta(layout, funcion, x + ancho_mm - 52, y + 2, 50, 5, 5.4, "#0c3054", True, fondo="#ffffff", alineacion=Qt.AlignHCenter)
    barra(layout, mapa, x + 3, y + alto_mm - 16)
    rosa(layout, x + 3, y + 8)
    return mapa


mapa_elev = panel(contornos + [elevacion], x1, y1, "ELEVACIÓN", "Tránsito y obstáculo")
mapa_radar = panel(contornos + [diferencia], x2, y1, "DIFERENCIA VV", "Detección de cambios")
mapa_agua = panel(contornos + [mndwi], x1, y2, "MNDWI 13 DIC", "Dónde hay agua")

caja(layout, x2, y2, ancho_mm, alto_mm, "255,255,255,255")
lectura = etiqueta(
    layout,
    "APOYO A LA MISIÓN\n\n"
    "Elevación. El ejido queda más alto que la franja del río:\n"
    "63,1 m y 59,6 m. Pendiente mediana del ejido: 0,91°.\n"
    "El modelo no mide la altura del agua.\n\n"
    "Radar. Del 25 nov al 7 dic la mediana baja 0,57 dB\n"
    "en el ejido y 0,79 dB junto al río. Dentro del ejido\n"
    "la variación es de 2,69 dB.\n\n"
    "Óptica del 13 dic. MNDWI positivo: 30 % de la franja\n"
    "del río, 0,1 % del ejido y 2 % de las rutas.\n\n"
    "La línea del municipio no es el borde del agua.\n"
    "El 8 dic la óptica está cubierta de nubes.",
    x2 + 4, y2 + 4, ancho_mm - 10, alto_mm - 52, 7, "#1a1a1a",
)
lectura.setVAlign(Qt.AlignTop)

etiqueta(layout, "FORMOSA", x2 + 4, y2 + alto_mm - 42, 40, 4, 6, "#0c3054", True)
localizador = QgsLayoutItemMap(layout)
localizador.setLayers([punto, recuadro, formosa])
localizador.setCrs(wgs)
localizador.setKeepLayerSet(True)
localizador.setFrameEnabled(True)
localizador.setFrameStrokeColor(QColor(12, 48, 84))
localizador.setBackgroundColor(QColor("#e7eef5"))
localizador.attemptMove(QgsLayoutPoint(x2 + ancho_mm - 58, y2 + alto_mm - 44, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(localizador)
caja_formosa = formosa.extent()
caja_formosa.scale(1.15)
fijar(localizador, 52, 36, caja_formosa)

pie = etiqueta(layout, "", 6, 272, 408, 23, 5.8, "#1a1a1a")
pie.setVAlign(Qt.AlignTop)
denominador = mapa_elev.extent().width() / (mapa_elev.sizeWithUnits().width() / 1000.0)
for mapa in (mapa_elev, mapa_radar, mapa_agua):
    print(
        "ajuste m",
        round(abs(mapa.extent().width() - extension.width()), 2),
        round(abs(mapa.extent().height() - extension.height()), 2),
    )
pie.setText(
    "Proyección: POSGAR 2007 / Argentina Faja 6 (EPSG:5348). "
    f"Escala 1:{coma(denominador, 0)} en los tres recuadros. Retícula geográfica cada 0,02°. El recuadro coincide con el ráster.\n"
    "Elevación: Copernicus DEM GLO-30, tesela S26 W058, 30 m, de 54,0 m a 65,2 m, sin exagerar el relieve. "
    "Radar: Sentinel-1C, órbita relativa 68, 25 nov 2026 y 7 dic 2026; diferencia VV en dB, mediana de 5×5 solo para leer. "
    "Agua: Sentinel-2C, 13 dic 2026, MNDWI con B03 y B11. Azul del municipio: OpenStreetMap, relación 3305974. "
    "Ríos y rutas: OpenStreetMap. Provincia: Natural Earth.\n"
    "La franja de 200 m y el ancho de 40 m sobre las rutas se usaron para las cifras, no como límite legal. "
    "Autora: Aixa Benitez. Proyecto propio, con el método de la diplomatura. No es la entrega del trabajo final."
)

ENTREGA.mkdir(parents=True, exist_ok=True)
exportador = QgsLayoutExporter(layout)
pdf = QgsLayoutExporter.PdfExportSettings()
pdf.dpi = 140
exportador.exportToPdf(str(ENTREGA / "mapa_clorinda.pdf"), pdf)
imagen = QgsLayoutExporter.ImageExportSettings()
imagen.dpi = 120
exportador.exportToImage(str(ENTREGA / "mapa_clorinda.png"), imagen)
exportador.exportToImage(str(ENTREGA / "mapa_clorinda.jpg"), imagen)

destino = RAIZ / "proyecto_clorinda.qgz"
proyecto.setFileName(str(destino))
proyecto.writeEntryBool("Paths", "/Absolute", False)
proyecto.write()
print("escala", round(denominador), "marco", round(ancho_mm, 1), round(alto_mm, 1))
print("MAPA LISTO")
qgs.exitQgis()
