"""Informe del proyecto propio. No reemplaza la entrega del trabajo final."""

from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

PDF = Path(__file__).resolve().parents[1] / "entrega" / "informe_clorinda.pdf"
AZUL = HexColor("#0c3054")


def estilos():
    return {
        "h": ParagraphStyle("h", fontName="Times-Bold", fontSize=12, textColor=AZUL, spaceBefore=3 * mm, spaceAfter=1.5 * mm),
        "cuerpo": ParagraphStyle("cuerpo", fontName="Times-Roman", fontSize=10, leading=13, alignment=TA_JUSTIFY, spaceAfter=2 * mm),
        "pie": ParagraphStyle("pie", fontName="Times-Italic", fontSize=8, leading=10, textColor=HexColor("#333333"), spaceAfter=2 * mm),
        "titulo": ParagraphStyle("titulo", fontName="Times-Bold", fontSize=14, leading=17, textColor=AZUL, spaceAfter=1 * mm),
    }


def tabla(est):
    filas = [
        ["Zona", "Elevación (m)", "Pendiente (°)", "VV 25 nov", "VV 7 dic", "Diferencia", "MNDWI 13 dic"],
        ["Ejido de Clorinda", "63,14", "0,91", "−6,25", "−6,85", "−0,57", "−0,27"],
        ["Franja del río, 200 m", "59,60", "1,27", "−7,82", "−8,49", "−0,79", "−0,17"],
        ["Rutas, ancho 40 m", "62,11", "0,86", "−8,10", "−8,48", "−0,43", "−0,25"],
        ["Afuera del ejido", "61,30", "0,70", "−8,21", "−8,48", "−0,36", "−0,21"],
    ]
    tabla_datos = Table(filas, colWidths=[38 * mm, 24 * mm, 24 * mm, 22 * mm, 22 * mm, 22 * mm, 24 * mm])
    tabla_datos.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), AZUL),
                ("TEXTCOLOR", (0, 0), (-1, 0), white),
                ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.3, HexColor("#c5d0dc")),
                ("BACKGROUND", (0, 1), (-1, 1), HexColor("#f4f7fb")),
                ("BACKGROUND", (0, 3), (-1, 3), HexColor("#f4f7fb")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    return tabla_datos


def pie(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(AZUL)
    canvas.rect(0, A4[1] - 12 * mm, A4[0], 12 * mm, fill=1, stroke=0)
    canvas.setFillColor(white)
    canvas.setFont("Times-Roman", 8)
    canvas.drawString(16 * mm, A4[1] - 7.5 * mm, "Proyecto propio  ·  Clorinda, Formosa  ·  Aixa Benitez")
    canvas.setFillColor(HexColor("#333333"))
    canvas.setFont("Times-Roman", 8)
    canvas.drawCentredString(A4[0] / 2, 10 * mm, str(doc.page))
    canvas.restoreState()


def main():
    est = estilos()
    historia = [
        Paragraph("Agua, relieve y tránsito en Clorinda durante la creciente de diciembre de 2026", est["titulo"]),
        Paragraph("Autora: Aixa Benitez. Proyecto propio. No es la entrega del trabajo final.", est["pie"]),
        Paragraph("Objetivo", est["h"]),
        Paragraph(
            "La misión de apoyo, en esta creciente, necesita saber si el agua está en el río, si entra en el ejido "
            "y si las rutas de acceso quedan como superficie de agua. El límite municipal es una línea de jurisdicción. "
            "Este estudio pregunta si esa línea coincide con un contraste de relieve, de retrodispersión o de agua óptica, "
            "o si el agua está en otro lado. No se reemplaza el parte de evacuación ni la lectura del hidrómetro.",
            est["cuerpo"],
        ),
        Paragraph("Por qué este lugar y estas fechas", est["h"]),
        Paragraph(
            "El 10 de diciembre de 2026 Infobae recogió partes de inundación en Chaco, Formosa, Corrientes, Santa Fe y Entre Ríos, "
            "y citó alturas de Prefectura por encima del nivel de evacuación en el Paraná y en el Paraguay en Formosa. "
            "La Nación, el 14 de diciembre, describió la situación de Clorinda y del puerto Pilcomayo: el 26 de noviembre el río figuraba en 3,29 m, "
            "el 5 de diciembre en 5,49 m y el 10 de diciembre en 6,39 m, por encima de un nivel de evacuación informado en 6 m. "
            "Esas alturas son del hidrómetro. No salen del modelo de elevación de este trabajo. "
            "Clorinda es un recorte local, del tamaño en el que un radar de 10 m y un modelo de 30 m pueden separarse de una celda regional.",
            est["cuerpo"],
        ),
        Paragraph("Área", est["h"]),
        Paragraph(
            "El ejido es el polígono de OpenStreetMap, relación 3305974, obtenido por Nominatim. "
            "El centro de ese polígono está en 25° 17' S y 57° 44' O, dentro del departamento Pilcomayo, Formosa. "
            "El recuadro de trabajo va de 57° 46' O a 57° 40' O y de 25° 20' S a 25° 16' S, para incluir el río al este del ejido. "
            "La franja del río es un ancho de lectura de 200 m a cada lado de los cursos marcados como río en OpenStreetMap. "
            "Las rutas son las vías primary, secondary y trunk de OpenStreetMap, con un ancho de lectura de 40 m. "
            "Ninguno de esos anchos es un límite legal. El sistema de las cifras en metros es POSGAR 2007 / Argentina Faja 6 (EPSG:5348), "
            "porque el meridiano del área cae entre 58° 30' O y 55° 30' O.",
            est["cuerpo"],
        ),
        Paragraph("Datos", est["h"]),
        Paragraph(
            "<b>Relieve.</b> Copernicus DEM GLO-30, tesela Copernicus_DSM_COG_10_S26_00_W058_00_DEM, reproyectado a la faja 6 con píxel de 30 m. "
            "La pendiente sale del gradiente de esa grilla, en grados. El Product Handbook del Copernicus DEM especifica una exactitud vertical absoluta "
            "menor a 4 m al 90 % y una exactitud relativa menor a 2 m al 90 % en pendientes de hasta 20 %. Es una especificación global.",
            est["cuerpo"],
        ),
        Paragraph(
            "<b>Radar.</b> Dos escenas Sentinel-1C, modo IW, órbita relativa 68, pasada descendente, las dos a las 09:12 UTC. "
            "La del 25 de noviembre de 2026 es S1C_IW_GRDH_1SDV_20261125T091201_20261125T091226_010491_014F88_A901, órbita absoluta 10491. "
            "La del 7 de diciembre de 2026 es S1C_IW_GRDH_1SDV_20261207T091200_20261207T091225_010666_015558_1D6C, órbita absoluta 10666. "
            "El archivo es el gamma0 RTC de Planetary Computer. Los valores se pasaron a decibelios con 10·log10(gamma0). "
            "Se eligió esa pareja porque la plataforma, la órbita y la pasada coinciden, y porque el 25 de noviembre es anterior al salto que el parte ubica a fin de noviembre, "
            "y el 7 de diciembre es la mañana previa a las evacuaciones informadas para el 8. No es el día del máximo citado el 10 de diciembre.",
            est["cuerpo"],
        ),
        Paragraph(
            "<b>Agua óptica.</b> Sentinel-2C, nivel 2A, 13 de diciembre de 2026, 13:47 UTC. "
            "Las escenas son S2C_MSIL2A_20261213T134731_R024_T21JVN_20261213T165004, con 0,003 % de nube, "
            "y S2C_MSIL2A_20261213T134731_R024_T21JVM_20261213T165004, con 1,03 % de nube. "
            "El índice es el MNDWI de Xu (2006): (verde − infrarrojo de onda corta) / (verde + infrarrojo de onda corta), con las bandas B03 y B11. "
            "Se enmascararon nube, sombra, cirrus, saturación y sin dato de la clasificación de escena. "
            "La escena del 8 de diciembre, el día de las evacuaciones informadas, tiene cerca del 99 % y del 100 % de nube en esos tiles: no se usó.",
            est["cuerpo"],
        ),
        Paragraph("Metodología", est["h"]),
        Paragraph(
            "Sobre el ejido, la franja del río, las rutas y el resto del recuadro se calculó la mediana y los percentiles 25 y 75. "
            "La diferencia de radar es el VV del 7 de diciembre menos el VV del 25 de noviembre. "
            "Las cifras salen del ráster sin filtrar. El mapa de la diferencia muestra una mediana de 5×5 solo para leer el patrón. "
            "Un píxel se contó como agua óptica si el MNDWI es positivo, que es el signo que Xu asocia al agua, "
            "y, por separado, si la clasificación de escena lo marca con la clase 6. "
            "La lámina está en QGIS 3.44, en la faja 6, con tres recuadros a la misma extensión del ráster y a la misma escala, "
            "retícula cada 0,02°, escala gráfica, norte y fuentes. El color de la elevación es la altura medida, sin exageración vertical.",
            est["cuerpo"],
        ),
        Paragraph("Resultados", est["h"]),
        Paragraph(
            "Las filas no se suman. La franja del río y las rutas se cruzan con el ejido y con el afuera. "
            "VV está en decibelios. El MNDWI no tiene unidad.",
            est["cuerpo"],
        ),
        tabla(est),
        Spacer(1, 2 * mm),
        Paragraph(
            "Medianas. Elevación y pendiente: Copernicus DEM GLO-30, 30 m. Radar: gamma0 en dB, grilla de 10 m, sin el filtro de lectura. "
            "MNDWI del 13 de diciembre, en píxeles libres de nube.",
            est["pie"],
        ),
        Paragraph(
            "El ejido queda 3,54 m por encima de la franja del río en la mediana del modelo (63,14 m contra 59,60 m). "
            "Las rutas quedan en 62,11 m, del lado del ejido y no del cauce. "
            "Un perfil oeste-este por el centro del ejido recorre de 54,0 m a 65,1 m. "
            "En el recuadro, el percentil 2, la mediana y el percentil 98 de la elevación son 54,0 m, 61,75 m y 65,24 m. "
            "La pendiente mediana sigue siendo baja: 0,91° en el ejido y 1,27° en la franja del río. "
            "Esos 3,54 m están organizados, el río abajo y el ejido arriba, y superan la exactitud relativa especificada para pendiente baja. "
            "Siguen dentro del orden de la exactitud vertical absoluta del modelo, menor a 4 m al 90 %. "
            "No son la altura del agua en el hidrómetro y no ubican el pelo de agua del 7 ni del 10 de diciembre.",
            est["cuerpo"],
        ),
        Paragraph(
            "En VV, el ejido ya era más brillante que la franja del río el 25 de noviembre: −6,25 dB contra −7,82 dB. "
            "El 7 de diciembre las medianas son −6,85 dB y −8,49 dB. La bajada es de 0,57 dB en el ejido, de 0,79 dB en la franja del río, "
            "de 0,43 dB en las rutas y de 0,36 dB afuera. "
            "Entre el percentil 25 y el 75 del ejido hay 2,69 dB, más que la distancia entre el ejido y el río. "
            "El percentil 2 y el 98 de la diferencia, en todo el recuadro, son −7,90 dB y +4,78 dB: hay bajadas locales fuertes, "
            "y no se ordenan como un borde que entre al ejido. "
            "La parte del ejido con una bajada mayor que esos 2,69 dB es el 15,5 %. En la franja del río es el 24,4 %. En las rutas, el 16,2 %.",
            est["cuerpo"],
        ),
        Paragraph(
            "El 13 de diciembre el MNDWI mediano sigue siendo negativo en las cuatro zonas. "
            "El agua, leída como MNDWI positivo, ocupa el 30,4 % de la franja del río, el 17,4 % de lo que está afuera del ejido, "
            "el 2,0 % de las rutas y el 0,1 % del ejido. "
            "La clase 6 de la clasificación de escena repite el lugar: 26,7 % de la franja del río, 14,7 % afuera, 0,3 % de las rutas y 0 % del ejido. "
            "La franja de 200 m incluye costa y no solo cauce, por eso su mediana de MNDWI queda en −0,17 aunque casi un tercio de sus píxeles sea positivo.",
            est["cuerpo"],
        ),
        Paragraph("Conclusiones", est["h"]),
        Paragraph(
            "Para esta misión, el dato que sí separa el agua del pueblo es el del 13 de diciembre, no la línea del municipio. "
            "El agua óptica está en la franja del río y en el bajo de afuera. Dentro del ejido casi no aparece, "
            "y en las rutas primarias y secundarias de esta ventana queda en el 2 % del MNDWI y en el 0,3 % de la clase de agua. "
            "El relieve acompaña esa lectura: el ejido y las rutas están más altos que la franja del río. "
            "El radar del 25 de noviembre al 7 de diciembre baja un poco en toda la ventana y no dibuja un ingreso de agua al ejido. "
            "La variación interna del ejido es más grande que la distancia entre zonas.",
            est["cuerpo"],
        ),
        Paragraph(
            "Eso no dice que el 10 de diciembre las calles hayan estado secas. La escena de radar es del 7 a las 09:12 UTC, "
            "antes del máximo que el parte ubica el 10, y un pelo de agua de unos decímetros sobre una calle no tiene por qué cambiar la mediana de un píxel de 10 m. "
            "La óptica del 8 de diciembre no se puede usar: está cubierta de nubes. La que se puede usar es la del 13. "
            "Tampoco dice que el modelo haya medido los 6,39 m del hidrómetro. Una cifra es terreno; la otra es altura de río. "
            "El límite municipal no sirve, en estas escenas, como borde del agua ni como criterio para dar una ruta por anegada.",
            est["cuerpo"],
        ),
        Paragraph(
            "La lámina que va con este informe pone las tres lecturas juntas, a 1:64.051 y hasta el borde de la retícula: "
            "elevación para el tránsito y el obstáculo, diferencia de VV para el cambio, y MNDWI para decir dónde hay agua. "
            "El recuadro de Formosa solo ubica el trabajo. Los polígonos son OpenStreetMap, no un catastro ni un parte de evacuación.",
            est["cuerpo"],
        ),
    ]
    PDF.parent.mkdir(parents=True, exist_ok=True)
    documento = SimpleDocTemplate(
        str(PDF), pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=18 * mm, bottomMargin=16 * mm,
        title="Agua, relieve y tránsito en Clorinda durante la creciente de diciembre de 2026",
        author="Aixa Benitez",
    )
    documento.build(historia, onFirstPage=pie, onLaterPages=pie)
    print("pdf", PDF, PDF.stat().st_size)


if __name__ == "__main__":
    main()
