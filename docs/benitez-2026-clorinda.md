# Agua, relieve y tránsito en Clorinda durante la creciente de diciembre de 2026

Aixa Benitez

Estudio independiente. Diciembre de 2026.

El método que uso acá lo practiqué en la Diplomatura en Geomática de la Facultad de Ingeniería del Ejército (UNDEF). Este manuscrito no es la entrega de ese trabajo final. El caso, las escenas y las cifras son de Clorinda.

## Resumen

Durante la creciente del río Paraguay de diciembre de 2026 me pregunté si el límite del municipio de Clorinda sirve como borde del agua, y si las rutas principales de un recorte de unos 10 km por 8 km quedan como superficie de agua. Comparé tres observaciones a la escala del pueblo. El Copernicus DEM GLO-30, a 30 m, pone la mediana del ejido en 63,14 m y la de una franja de 200 m alrededor de los ríos en 59,60 m. Dos escenas Sentinel-1C de la misma órbita relativa 68, del 25 de noviembre y del 7 de diciembre, bajan 0,57 dB en el ejido y 0,79 dB en esa franja. Esa distancia es menor que el rango intercuartil del ejido, de 2,69 dB. El 13 de diciembre, con una escena Sentinel-2C casi sin nubes, el índice MNDWI es positivo en el 30,4 % de la franja del río, en el 2,0 % de las rutas y en el 0,1 % del ejido. La clase de agua de la clasificación de escena repite el lugar. Con estas fechas, la línea municipal no es la orilla, y las rutas de la ventana no quedan cubiertas de agua el 13 de diciembre. El radar del 7 de diciembre no alcanza para decir qué pasó en las calles el día del máximo informado.

**Palabras clave:** geomática, Sentinel-1, Sentinel-2, modelo digital de elevación, MNDWI, inundación, Clorinda.

## 1. Introducción

Una creciente se gestiona con un parte, un hidrómetro y un mapa. El riesgo de geomática aparece cuando una de esas tres cosas se usa en el lugar de otra. El límite de un municipio es una jurisdicción. La cota de un puerto es la altura del río en una regla. Un modelo global de 30 m es la altura del terreno, con una exactitud que hay que leer antes de convertir una diferencia de metros en una decisión.

En diciembre de 2026 el litoral argentino estaba bajo El Niño. El 10 de diciembre, Infobae recogió partes de inundación en cinco provincias y citó lecturas de la Prefectura Naval Argentina por encima del nivel de evacuación en tramos del Paraná y del Paraguay (Infobae, 2026). El 14 de diciembre, La Nación describió Clorinda y el puerto Pilcomayo: 3,29 m el 26 de noviembre, 5,49 m el 5 de diciembre y 6,39 m el 10 de diciembre, con un nivel de evacuación informado en 6 m (La Nación, 2026). Esas cifras las cito como contexto. No las medí yo y no salen del modelo de elevación.

La pregunta del estudio es local. En el recorte de Clorinda, ¿el agua que puedo ver con radar y con una imagen óptica coincide con el polígono del municipio y con las rutas, o está en el río y en el bajo de afuera?

La lectura que busco es la de un apoyo a la emergencia. Elevación para decir si hay un terreno más alto por donde seguir. Radar para ver si el cambio de esas dos mañanas dibuja un borde. Óptica para decir dónde hay agua el día en que el cielo deja ver. Si las tres no coinciden con la línea del municipio, esa línea no se usa como orilla.

## 2. Área de estudio

El ejido es el polígono de OpenStreetMap correspondiente a la relación 3305974, leído por Nominatim. El centroide de ese polígono está en 25° 17' S y 57° 44' O, en el departamento Pilcomayo, provincia de Formosa.

El recuadro de trabajo es

\[
[-57{,}77;\ -57{,}67]\ \text{de longitud},\quad [-25{,}33;\ -25{,}26]\ \text{de latitud}.
\]

Lo amplié hacia el este del ejido para que el río entre en la ventana. Sobre los cursos marcados como río calculé una franja de 200 m a cada lado. Sobre las vías `primary`, `secondary` y `trunk` calculé un ancho de lectura de 40 m. Los dos anchos son una regla de muestreo. No son la línea de ribera ni el dominio de una ruta.

Definí cuatro zonas: el ejido, la franja del río, las rutas y el resto del recuadro. Se superponen. Las filas de las tablas no se suman.

Las superficies en metros están en POSGAR 2007 / Argentina Faja 6 (EPSG:5348). El meridiano del área cae entre 58° 30' O y 55° 30' O, que es el huso de esa faja. El localizador de la provincia queda en coordenadas geográficas.

## 3. Datos

### 3.1. Modelo de elevación

Usé el Copernicus DEM GLO-30, tesela `Copernicus_DSM_COG_10_S26_00_W058_00_DEM`, distribuida por el programa Copernicus. El archivo original está en coordenadas geográficas, con un paso de un segundo de arco, unos 30 m. Lo reproyecté a EPSG:5348 con un píxel de 30 m y un remuestreo bilineal.

El Product Handbook especifica una exactitud vertical absoluta menor a 4 m al 90 % (error lineal) y una exactitud relativa menor a 2 m al 90 % en pendientes de hasta 20 %, como error de punto a punto dentro de un área de 1° × 1°. Es una especificación global y admite desvíos locales (Copernicus Data Space, ficha COP-DEM).

### 3.2. Radar

Las dos escenas son Sentinel-1C, modo IW, banda C, polarización VV, órbita relativa 68, pasada descendente, las dos a las 09:12 UTC.

| Fecha | Identificador | Órbita absoluta |
| --- | --- | --- |
| 25 de noviembre de 2026 | `S1C_IW_GRDH_1SDV_20261125T091201_20261125T091226_010491_014F88_A901` | 10491 |
| 7 de diciembre de 2026 | `S1C_IW_GRDH_1SDV_20261207T091200_20261207T091225_010666_015558_1D6C` | 10666 |

El producto es el gamma0 RTC de la colección `sentinel-1-rtc` de Microsoft Planetary Computer. Según la ficha de esa colección, el proceso parte del GRD de la Agencia Espacial Europea, calibra la intensidad con la nota ESA-EOPG-CSCOP-TN-0002 y aplica corrección radiométrica de terreno. La grilla de origen está en EPSG:32721, a 10 m. La reproyecté a la faja 6, también a 10 m.

Elegí esa pareja porque coinciden la plataforma, la órbita relativa y la pasada. El 25 de noviembre es anterior al salto que el parte de Pilcomayo ubica el 26 de noviembre. El 7 de diciembre es la mañana previa a las evacuaciones que se informaron para el 8. No es el día del máximo citado el 10 de diciembre. Hay otra escena el 12 de diciembre, de la órbita relativa 141. No la mezclé: otra geometría de observación no se resta como si fuera la misma.

### 3.3. Imagen óptica

El 8 de diciembre, el día en que se informaron las evacuaciones, las escenas Sentinel-2 de los tiles que cubren la ventana tienen cerca del 99 % y del 100 % de nube. No las usé.

La escena clara es del 13 de diciembre de 2026, 13:47 UTC, Sentinel-2C, nivel 2A, órbita relativa 24:

- `S2C_MSIL2A_20261213T134731_R024_T21JVN_20261213T165004`, 0,003 % de nube en la escena;
- `S2C_MSIL2A_20261213T134731_R024_T21JVM_20261213T165004`, 1,03 % de nube en la escena.

Leí el verde (B03, 10 m), el infrarrojo de onda corta (B11, 20 m) y la clasificación de escena (SCL). Las dos escenas se completan donde una no cubre el recorte.

### 3.4. Vectores de referencia

El municipio sale de OpenStreetMap, relación 3305974. Los ríos y las rutas salen de Overpass, con la etiqueta `waterway=river` y las clases de vía ya dichas. El contorno de Formosa, solo para ubicar, sale de Natural Earth, capa administrativa de países divididos, escala 10 m. Ninguna de esas capas es un catastro ni un parte de evacuación.

## 4. Métodos

### 4.1. De potencia lineal a decibelios

El gamma0 RTC llega en potencia lineal. Lo pasé a decibelios solo donde el valor es positivo:

\[
VV_{\mathrm{dB}} = 10 \log_{10}(\gamma^{0}).
\]

La diferencia de la pareja, en decibelios, es

\[
\Delta VV = VV_{\mathrm{7\,dic}} - VV_{\mathrm{25\,nov}}.
\]

Un valor negativo es una bajada del retorno. Las medianas y los percentiles salen de este ráster, sin filtro. Para la lámina apliqué una mediana móvil de 5×5, y ese archivo se llama `vv_diferencia_lectura_db.tif`. No entra en las tablas.

### 4.2. Pendiente

Sobre la grilla de 30 m calculé la pendiente con el gradiente numérico. Si \(z\) es la elevación y \(h = 30\,\mathrm{m}\),

\[
s = \arctan\left(\sqrt{\left(\frac{\partial z}{\partial x}\right)^{2} + \left(\frac{\partial z}{\partial y}\right)^{2}}\right),
\]

y el valor que informo está en grados. Los píxeles sin dato no entran en la mediana. Para calcular el gradiente rellené esos huecos con la mediana de la ventana, y después los volví a enmascarar.

### 4.3. Índice de agua

Usé el índice de diferencia normalizada modificada de Xu (2006), con el verde y el infrarrojo de onda corta:

\[
\mathrm{MNDWI} = \frac{B_{03} - B_{11}}{B_{03} + B_{11}}.
\]

Xu asocia el signo positivo al agua abierta. Conté como agua óptica los píxeles con \(\mathrm{MNDWI} > 0\). Antes puse en sin dato las clases SCL 0, 1, 3, 8, 9 y 10: sin dato, saturación, sombra, nube media, nube alta y cirrus. La clase 6, que la clasificación de escena reserva para agua, la conté aparte, como control, no como sustituto del índice.

B11 va a 20 m. Lo llevé a la grilla de 10 m del radar con remuestreo bilineal. La SCL, con el vecino más próximo, para no inventar clases intermedias.

### 4.4. Estadística por zona

En cada zona informo la mediana y los percentiles 25 y 75. La mediana evita que un píxel de speckle corra el número. El rango intercuartil del ejido en \(\Delta VV\) es

\[
\mathrm{IQR}_{\mathrm{ejido}} = P_{75} - P_{25} = 2{,}69\,\mathrm{dB}.
\]

Con esa magnitud marqué una bajada fuerte: un píxel cuenta si

\[
\Delta VV < -\max(\mathrm{IQR}_{\mathrm{ejido}},\ 1\,\mathrm{dB}).
\]

El piso de 1 dB evita un umbral nulo si una zona no varía. Acá mandó el rango del ejido, y el umbral quedó en −2,69 dB. Es una regla de lectura contra la variación interna del pueblo. No es un umbral físico de agua.

El perfil de elevación sigue el paralelo del centroide, de oeste a este, con una muestra cada 30 m.

### 4.5. Lámina

La lámina está hecha en QGIS 3.44, en EPSG:5348, hoja A3 horizontal. Los tres recuadros usan la extensión del ráster de diferencia, sin margen de más, así la retícula geográfica de 0,02° cae sobre el dato. La escala común es 1:64.051. Cada recuadro tiene norte, escala gráfica en kilómetros y el nombre de la lectura: tránsito y obstáculo, detección de cambios, dónde hay agua. El color de la elevación va del percentil 2 al percentil 98 del recorte, 54,0 m a 65,2 m, sin exagerar el relieve. La diferencia de VV está dibujada entre −4 dB y +4 dB. El MNDWI, entre −0,40 y +0,40, con el cero en el medio.

## 5. Resultados

### 5.1. Relieve

| Zona | Elevación (m) | Pendiente (°) |
| --- | ---: | ---: |
| Ejido de Clorinda | 63,14 | 0,91 |
| Franja del río, 200 m | 59,60 | 1,27 |
| Rutas, ancho 40 m | 62,11 | 0,86 |
| Afuera del ejido | 61,30 | 0,70 |

El ejido queda 3,54 m por encima de la franja del río. Las rutas quedan del lado del ejido. El perfil oeste-este pasa de 54,0 m a 65,1 m. En toda la ventana, el percentil 2, la mediana y el percentil 98 son 54,0 m, 61,75 m y 65,24 m.

Esos 3,54 m están ordenados: el río abajo, el pueblo arriba. Superan la exactitud relativa que el manual fija en menos de 2 m al 90 % para pendiente baja, y entran en el orden de la exactitud absoluta, menor a 4 m al 90 %. Los leo como un desnivel del terreno entre el pueblo y la franja del río, no como la altura del agua y no como una cota de obra.

### 5.2. Radar

Medianas de VV, en dB, sin el filtro de 5×5.

| Zona | 25 nov | 7 dic | Diferencia |
| --- | ---: | ---: | ---: |
| Ejido de Clorinda | −6,25 | −6,85 | −0,57 |
| Franja del río, 200 m | −7,82 | −8,49 | −0,79 |
| Rutas, ancho 40 m | −8,10 | −8,48 | −0,43 |
| Afuera del ejido | −8,21 | −8,48 | −0,36 |

El ejido ya era más brillante que la franja del río el 25 de noviembre. Las dos fechas bajan, y la bajada del pueblo (0,57 dB) y la del río (0,79 dB) quedan adentro de los 2,69 dB que el propio ejido recorre entre el percentil 25 y el 75.

En toda la ventana, el percentil 2 de la diferencia es −7,90 dB, la mediana −0,40 dB y el percentil 98 +4,78 dB. Hay bajadas locales fuertes. La fracción que supera el umbral de −2,69 dB es 15,5 % en el ejido, 24,4 % en la franja del río, 16,2 % en las rutas y 19,3 % afuera. El río concentra un poco más de bajadas fuertes. No arma un borde que entre al pueblo.

### 5.3. Agua óptica del 13 de diciembre

| Zona | MNDWI, mediana | MNDWI > 0 | Clase SCL 6 |
| --- | ---: | ---: | ---: |
| Ejido de Clorinda | −0,27 | 0,1 % | 0 % |
| Franja del río, 200 m | −0,17 | 30,4 % | 26,7 % |
| Rutas, ancho 40 m | −0,25 | 2,0 % | 0,3 % |
| Afuera del ejido | −0,21 | 17,4 % | 14,7 % |

La mediana del MNDWI sigue siendo negativa en las cuatro zonas. La franja de 200 m incluye costa, no solo cauce, y por eso su mediana queda en −0,17 aunque casi un tercio de los píxeles sea positivo. Los dos criterios, el signo del índice y la clase 6, ponen el agua en el mismo lugar: la franja del río y el afuera del ejido. Dentro del pueblo el índice positivo es el 0,1 % y la clase de agua no aparece. En las rutas, el 2,0 % y el 0,3 %.

![Lámina del estudio. Elevación, diferencia de VV y MNDWI, con el municipio, los ríos y las rutas.](../entrega/mapa_clorinda.png)

*Figura 1. Lámina A3. Los tres recuadros comparten la extensión del ráster y la escala 1:64.051. POSGAR 2007 / Argentina Faja 6.*

## 6. Discusión

La misión de apoyo necesitaba tres respuestas distintas, y cada sensor contesta una.

La elevación dice por dónde está el terreno más alto. El pueblo y las rutas de esta ventana están por encima de la franja del río. Eso orienta el tránsito en términos de terreno. No dice si una calle tenía agua el 10 de diciembre, porque el modelo no mide el pelo de agua y su exactitud vertical no es la de una regla de puerto.

El radar dice si entre el 25 de noviembre y el 7 de diciembre apareció un borde nuevo. No apareció. La bajada es chica, está en todas las zonas y es menor que la variación interna del ejido. Un pelo de agua de unos decímetros sobre asfalto o tierra puede no mover la mediana de un píxel de 10 m, que además conserva speckle. Por eso no convierto la ausencia de un borde en un certificado de calle seca.

La óptica del 13 de diciembre es la que separa el agua del pueblo. Llega seis días después del 7 de diciembre y cinco después del máximo que el parte ubica el 10. Entre el 8 y el 13 el río pudo moverse. Lo que sí puedo afirmar con esa escena es que, ese día, el agua que el índice y la clasificación marcan está en la franja del río y afuera del ejido, no adentro del polígono municipal ni sobre las rutas de la muestra.

Ahí se activa la geomática de defensa en este mapa. No en un plan de movimiento, sino en la negativa a usar una línea administrativa como si fuera la orilla. Quien evacua o corta una ruta necesita saber si el agua medida está en el río o en el pueblo. En estas escenas está en el río y en el bajo de afuera. El recuadro de la lámina que se llama «Apoyo a la misión» deja esa lectura al lado de los tres mapas, en la misma escala y con la retícula hasta el borde del dato, para que se pueda ubicar y repetir.

## 7. Conclusiones

Medí el mismo recorte con un modelo de 30 m, una pareja de radar de la misma órbita y una escena óptica despejada. El ejido de Clorinda queda más alto que la franja del río. El cambio de VV entre el 25 de noviembre y el 7 de diciembre no dibuja un ingreso de agua al pueblo. El 13 de diciembre, el agua óptica ocupa cerca de un tercio de la franja del río y casi nada del ejido ni de las rutas principales.

El límite municipal, en estas fechas, no sirve como borde del agua ni como criterio para dar una ruta por anegada. La altura del hidrómetro de Pilcomayo sigue siendo otra medición. La escena del 8 de diciembre no entra porque está cubierta de nubes, y el radar del 7 no reemplaza el parte del 10.

## 8. Cómo repetir el cálculo

El código está en `codigo/`. `buscar_datos.py` baja el tile del DEM y escribe el catálogo. `procesar.py` calcula la elevación, la pendiente, el VV en decibelios, la diferencia, el MNDWI y las tablas, y guarda `resultados/resumen.json`. `informe.py` arma la nota técnica. `hacer_mapa.py` arma la lámina y necesita QGIS 3.44, lanzado con el Python de QGIS. Los identificadores de las escenas están fijos en `procesar.py` y también en `datos/catalogo.json`.

El contorno de Formosa que ya está en `resultados/vector/formosa.geojson` alcanza para abrir el proyecto. Para volver a generarlo hace falta la capa administrativa de Natural Earth a 10 m, en `datos/naturalearth/`.

## Referencias

Copernicus Data Space Ecosystem. Copernicus DEM, ficha COP-DEM. Exactitud vertical absoluta menor a 4 m (90 % de error lineal) y exactitud relativa menor a 2 m al 90 % en pendientes de hasta 20 %. https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM

European Space Agency. Sentinel-1 Product Specification, nota de calibración ESA-EOPG-CSCOP-TN-0002, citada en la ficha de la colección `sentinel-1-rtc` de Planetary Computer.

Infobae (2026). Inundaciones en Argentina dejan tres muertos y unos 4.000 evacuados en cinco provincias. 10 de diciembre de 2026. https://www.infobae.com/america/agencias/2026/12/10/inundaciones-en-argentina-dejan-tres-muertos-y-unos-4000-evacuados-en-cinco-provincias/

La Nación (2026). Un temporal golpeó Formosa: ráfagas de 100 km/h, inundaciones y evacuados bajo la amenaza de El Niño. 14 de diciembre de 2026. https://www.lanacion.com.ar/sociedad/un-temporal-golpeo-a-formosa-rafagas-de-hasta-100-kmh-inundaciones-y-evacuados-por-la-crecida-del-nid13122026/

Microsoft Planetary Computer. Colección `sentinel-1-rtc` y colección `sentinel-2-l2a`. https://planetarycomputer.microsoft.com/

OpenStreetMap. Relación 3305974, Municipio de Clorinda, y vías obtenidas por Overpass. © colaboradores de OpenStreetMap.

Small, D. (2011). Flattening gamma: Radiometric terrain correction for SAR imagery. *IEEE Transactions on Geoscience and Remote Sensing*. Método citado por la ficha RTC de Planetary Computer.

Xu, H. (2006). Modification of normalised difference water index (NDWI) to enhance open water features in remotely sensed imagery. *International Journal of Remote Sensing*, 27(14), 3025–3033.
