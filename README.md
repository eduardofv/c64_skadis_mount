# Soportes IKEA Skadis para Commodore 64 (breadbin)

Soportes impresos en 3D para colgar una **Commodore 64 "breadbin" original** en un tablero perforado **IKEA Skadis**. La computadora queda **vertical**, con la base contra el tablero y el **teclado mirando al frente**, como pieza de exhibición. El borde delgado (barra espaciadora) va abajo y el borde grueso (puertos) va arriba, así que los cables salen hacia arriba.

Restricción principal: cada pieza debe caber en una impresora con cama de **110 × 110 × 110 mm**.

![Vista general del montaje](docs/renders/01_preview.jpg)

## Contenido

| Archivo | Qué es |
|---|---|
| `c64_skadis_mount.blend` | Archivo entregable de Blender 4.3.2. Colecciones: **Preview** (maqueta: tablero, C64 y soportes montados), **Print** (piezas ya orientadas para imprimir) y **BedRef** (cuadros de 110 mm para comparar con la cama). |
| `c64_skadis.py` | Script generador (bpy + bmesh + numpy). Construye todo el `.blend` a partir de parámetros. También va incrustado en el `.blend` como bloque de texto `c64_skadis.py`. |
| `ref_c64/` | **No incluido.** Carpeta donde el script busca los STL del modelo de referencia de la carcasa ([Commodore 64 case V 2.1 en MakerWorld](https://makerworld.com/en/models/1049608-commodore-64-case-v-2-1)). Ver [Regenerar el modelo](#regenerar-el-modelo). |
| `docs/renders/` | Imágenes de este documento. |
| `c64_skadis_mount-cradle.stl` | Cuna lista para imprimir ×2 (1370 triángulos, 81.0 × 69.3 × 44.4 mm). |
| `c64_skadis_mount-topclip_r.stl` | Retén superior derecho (lado del user port) listo para imprimir ×1 (1092 triángulos, 54.5 × 86.5 × 30.7 mm). |
| `c64_skadis_mount-topclip_l.stl` | Retén superior izquierdo (lado de los joysticks) listo para imprimir ×1 (1120 triángulos, 54.5 × 86.6 × 30.7 mm). |

## Piezas

Hay 4 soportes y 3 diseños distintos.

**Derecha e izquierda** se nombran desde la propia C64, como si mirara al frente. El lado **derecho** es el del user port, que de frente queda a **tu izquierda**. El **izquierdo** es el de los puertos de joystick y el LED de encendido. En las coordenadas del script, el lado derecho es x < 0.

| Pieza | Cantidad | Función | Tamaño de impresión |
|---|---|---|---|
| **Cradle** (cuna inferior) | ×2 (idénticas) | Carga el peso. Una copa conformada abraza la "nariz" delantera redondeada de la C64. | **81.0 × 69.3 × 44.4 mm** |
| **TopClip_R** (retén superior derecho) | ×1 | Evita que la C64 se vaya hacia adelante. Agarra la esquina derecha en los 10.7 mm libres antes del user port. | **54.5 × 86.5 × 30.7 mm** |
| **TopClip_L** (retén superior izquierdo) | ×1 | Espejo del derecho. Agarra 10.7 mm de la esquina superior izquierda, del lado de los joysticks. | **54.5 × 86.6 × 30.7 mm** |

Todas caben en la cama de 110 mm y son un solo sólido cerrado (0 aristas non-manifold). El script lo verifica en cada ejecución.

### Cuna (Cradle)

Tiene una placa trasera contra el tablero, una repisa con cartela triangular de refuerzo y una copa recortada con la forma real de la carcasa. Esta copa sube **23 mm** sobre el asiento y tiene un labio frontal de 4 mm. Abarca exactamente dos ranuras de la misma fila del Skadis (40 mm entre centros) y tiene dos juegos de ganchos.

![Detalle de la cuna, vista lateral](docs/renders/04_cradle_detail.jpg)

### Retenes superiores (TopClip)

Cada retén cuelga de **una sola columna** del Skadis, en x = ±220 mm, justo fuera del ancho de la C64. Los dos retenes son simétricos y miden 30.7 mm de ancho, como en la primera versión del diseño.

- **Placa:** queda toda junto al costado de la C64 y no sube por encima del brazo. El gancho va en la fila 12, junto al brazo, y la espiga dos filas abajo, en la fila 10 (`CL_PEGS_LOW`).
- **Brazo:** pasa sobre el borde superior de la carcasa. Por fuera de la C64 lleva una cartela de refuerzo por debajo.
- **Labio:** baja **45 mm** por la cara del teclado.
- **Perfil:** el brazo y el labio conservan el perfil conformado de la carcasa del modelo actual, incluida la reducción de 4.5 mm en Y.
- **Agarre:** cada retén agarra la esquina en x = 191.5 … 202.2 mm, unos 10.7 mm. Del lado derecho, ese es el espacio libre antes del user port (x = −188.5 mm). Por fuera de la C64, la placa, el brazo y el labio forman un marco cerrado.
- **Impresión:** con un solo juego de ganchos, los dos quedan al ras de la cara que va sobre la cama, así que los retenes no necesitan soportes.

![Detalle del retén, vista lateral](docs/renders/03_clip_detail.jpg)

| Retén derecho (sin la C64) | Retén derecho, vista frontal | Retén izquierdo (sin la C64) |
|---|---|---|
| ![](docs/renders/clipR_iso_noC64.jpg) | ![](docs/renders/clipR_front.jpg) | ![](docs/renders/clipL_iso_noC64.jpg) |

### Corte lateral del montaje

![Corte lateral con rayos X](docs/renders/02_side_xray.jpg)

## Dimensiones consideradas

### Commodore 64 breadbin

| Medida | Valor | Origen |
|---|---|---|
| Ancho (X) | **404 mm** | Medida real; el modelo de referencia ya mide 404 mm. |
| Profundidad (queda vertical, Z) | **216 mm** | Medida real. El modelo mide 206.3 mm y se estira ×1.047. |
| Alto/grosor (queda en Y, hacia el frente) | Perfil del modelo de referencia (máx. 70.6 mm sin patas) **menos 4.5 mm** | La carcasa real es más delgada que el modelo impreso. Ver `Y_REDUCE`. |
| Alto nominal | ~32 mm al frente, ~75 mm atrás (con patas) | Fichas técnicas (ver referencias). |
| Peso | ~1.8 kg | Fichas técnicas. |
| Teclas | empiezan a ~24 mm del borde delantero | Limita la altura del labio de la cuna. |
| Puertos traseros (x en mm, vistos de frente, 0 = centro) | Cassette/user port −188.5 … −116 y −100 … −52; −40 … −24; −8 … 4; 32 … 40; 56 … 64; cartucho 84 … 156.5 | Medidos sobre el modelo de referencia. |
| Pared trasera libre | −202 … −188.5 (der.) y 157 … 202 (izq.) | Ahí agarran los retenes. |

Medidas a verificar en tu C64 con calibrador antes de imprimir: ancho, profundidad, grosor máximo en la parte trasera, grosor a ~23 mm del borde delantero y posición del user port.

### IKEA Skadis

| Medida | Valor |
|---|---|
| Ranuras | 5 × 15 mm |
| Separación horizontal entre columnas | 40 mm |
| Separación vertical entre filas | 20 mm, filas alternas desplazadas 20 mm |
| Grosor del tablero | 5 mm |

### Ganchos (pegs)

- **Gancho superior:** tab de 4.4 mm (holgura en ranura de 5), cuello de 5 × 5.5 mm y un dedo de 3.5 mm que baja 8 mm detrás del tablero.
- **Espiga inferior:** recta, de 6 mm de alto. Evita el giro.
- **Instalación:** se inserta la pieza 8–9 mm más arriba y luego se deja caer.
- **Posiciones:**
  - Cunas: gancho en la fila 0 y espiga dos filas abajo. Cuna izquierda en las columnas x = 140/180 mm; cuna derecha en x = −180/−140 mm.
  - Retenes: una columna cada uno (x = ±220 mm), gancho en la fila 12 y espiga en la fila 10.
  - Con las cunas a ±140/180, el centro de la C64 cae entre dos columnas de la fila de las cunas. Así, en las filas pares (las de las cunas) hay columnas en x = ±20, ±60 … ±220, y en las impares en x = 0, ±40 … ±240 (`GRID_X0 = 20`).

![Vista trasera: ganchos en las ranuras (vista desde atrás, espejada)](docs/renders/06_back.jpg)

### Parámetros principales del script

| Parámetro | Valor | Significado |
|---|---|---|
| `C64_W`, `C64_D` | 404, 216 | Ancho y profundidad de la C64 |
| `CLR` | 1.5 | Holgura entre piezas y carcasa |
| `Y_REDUCE`, `Y_RAMP` | 4.5, 20 | Cuánto se adelgaza la carcasa del modelo (completo a partir de 20 mm de grosor, con una rampa suave cerca de la base) |
| `PLATE_T` | 6 | Grosor de las placas traseras |
| `TAB_W`, `NECK_H`, `FINGER_DROP`, `PIN_H` | 4.4, 5, 8, 6 | Geometría de los ganchos |
| `GRID_X0` | 20 | x de una columna de las filas pares respecto al centro de la C64. Depende de dónde cuelguen las cunas |
| `CR_XT`, `CR_COLS` | 140, 2 | Columna y número de columnas de la cuna |
| `CR_PROFILE_XT` | 80 | Zona de la carcasa que da forma a la copa de la cuna (se dejó en 80 para no cambiar las cunas ya impresas) |
| `CR_LIP_H`, `CR_LIP_T` | 23, 4 | Alto y grosor del labio de la cuna |
| `CL_R_COLS`, `CL_L_COLS` | (−220,), (220,) | Columna de cada retén |
| `CL_R_ARM`, `CL_L_ARM` | (−202.2, −191.5), (191.5, 202.2) | Rango en x del brazo/labio que agarra la carcasa |
| `CL_ARM_T`, `CL_LIP_T`, `CL_LIP_H` | 8, 4, 45 | Brazo y labio de los retenes |
| `C64_DZ` | 9.7 | Cuánto más alta queda la C64 real sobre las cunas que el modelo. Solo mueve el brazo y el labio de los retenes, y la maqueta |
| `CL_PEGS_LOW` | True | Ganchos de los retenes bajo el brazo (espiga abajo). Con `False` la espiga va arriba y la placa sube ~30 mm sobre el brazo |
| `BED` | 110 | Tamaño de la cama (verificación) |

## Exportar e imprimir

![Piezas en orientación de impresión](docs/renders/05_print.jpg)

1. Abre `c64_skadis_mount.blend` y entra en la colección **Print**. Ahí están `PRINT_Cradle_x2`, `PRINT_TopClip_R` y `PRINT_TopClip_L`, ya orientados.
2. Selecciona **una** pieza y usa *File → Export → STL* con **Selection Only** activado. Repite para cada pieza. Imprime la cuna dos veces.
3. **Orientación:** cada pieza se imprime de canto, apoyada sobre la cara donde el primer juego de ganchos queda al ras. Así las capas corren a lo largo del gancho y la carga no las separa.
4. **Soportes:** en la cuna, el segundo juego de ganchos queda en el aire y necesita soportes desde la cama. Los retenes no necesitan soportes.
5. Sugerido: PETG o PLA, 4 perímetros y 30–40 % de relleno. La C64 pesa ~1.8 kg y casi todo lo cargan las cunas.
6. **Montaje:** cuelga primero las dos cunas y apoya la C64 en ellas. Después engancha los retenes desde arriba: se insertan 9 mm más arriba y caen sobre el borde superior.

## Regenerar el modelo

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b -P c64_skadis.py -- c64_skadis_mount.blend [carpeta_renders]
```

El modelo de referencia de la carcasa no se incluye en este repositorio. Para regenerar:

1. Descarga [Commodore 64 case V 2.1](https://makerworld.com/en/models/1049608-commodore-64-case-v-2-1) desde MakerWorld.
2. Extrae los STL ensamblados de la carcasa (`commodore case 2.0 bottom left/right.stl` y `top left/right.stl`) en una carpeta `ref_c64/` junto a `c64_skadis.py`. Solo deben quedar esos STL en la carpeta, porque el script carga todos los `*.stl` que encuentre.
3. Si prefieres otra ubicación, define `C64_REF_DIR=/ruta/a/los/stl` antes de ejecutar Blender.

El script carga esos STL, construye las piezas, verifica que cada una sea manifold y quepa en la cama, guarda el `.blend` y, si se le da una carpeta, renderiza las vistas 01–05. **Cierra Blender antes de regenerar:** si el archivo sigue abierto, Blender puede sobrescribir la versión nueva al guardar.

## Soporte para joystick

Soporte adicional para guardar en el mismo tablero un **joystick arcade** de palanca y dos botones. Queda **vertical**, con la espalda contra el tablero, la palanca al frente y los botones y el cable hacia **abajo**. El joystick no se modifica, se queda conectado y se levanta para sacarlo. Todo está en la carpeta [`joystick/`](joystick/).

![Soporte del joystick montado](joystick/docs/renders/01_preview.jpg)

| Archivo | Qué es |
|---|---|
| `joystick/joystick_skadis.py` | Script generador parametrizado. También va incrustado en el `.blend`. |
| `joystick/joystick_skadis_mount.blend` | Colecciones **Preview**, **Print** y **BedRef** (cama de 115 mm). |
| `joystick/joystick.3mf` | Carcasa del joystick, usada como referencia. Diseño propio, misma licencia que el proyecto (CC BY-NC 4.0). |
| `joystick/joystick_skadis_mount-body.stl` | Cuerpo ×1 (109.0 × 62.5 × 78.0 mm). |
| `joystick/joystick_skadis_mount-rail.stl` | Riel con ganchos ×2 (14.8 × 70.0 × 7.9 mm). |
| `joystick/joystick_skadis_mount-test.stl` | Pieza de prueba, opcional (2 recortes del cuerpo). |

### Piezas

- **Cuerpo:** placa de 8 mm, piso de 6 mm, labio frontal de 4 × 15 mm y topes laterales de la misma altura. Las esquinas interiores siguen la silueta de la carcasa. El labio tiene un recorte alrededor de cada botón (2 mm de holgura) y una ranura central de 17 mm, abierta al frente, para el pasacables.
- **Riel con ganchos:** gancho y espiga con la misma geometría que los soportes de la C64, sobre una espina de sección en L. Entra por debajo en un canal de la placa y topa arriba, así que el peso aprieta la unión.

| Cuerpo | Rieles (vista trasera) | Vista inferior |
|---|---|---|
| ![](joystick/docs/renders/04_body.jpg) | ![](joystick/docs/renders/05_back_rails.jpg) | ![](joystick/docs/renders/06_bottom.jpg) |

### Dimensiones consideradas

| Medida | Valor | Origen |
|---|---|---|
| Carcasa | 99 × 99 × 49 mm | Medida real. La malla mide 100 × 100 × 50 y se escala. |
| Botones | centros a 59.4 mm entre sí y 19.8 mm del borde inferior | Malla escalada. |
| Aro de los botones | 28 mm | Medida real (27–28). |
| Pasacables | Ø14 × 16 mm, a 14.7 mm de la espalda | Diámetro y largo reales; posición de la malla. |
| Holguras | 1 mm por lado, 1.5 mm en el grosor, 0.2 mm por lado en los canales | `CLR_X`, `CLR_Y`, `RAIL_CLR` |

La palanca, los botones y el pasacables de la maqueta son formas aproximadas.

### Imprimir y montar

1. Imprime primero la **pieza de prueba** y **un riel**. Comprueba que el riel entre en el canal y en el Skadis, y que el pasacables y el aro del botón libren.
2. Imprime el **cuerpo** apoyado sobre el piso y los **rieles** acostados, tal como vienen los STL. No necesitan soportes: el único voladizo es el techo de los canales (puente de 8.3 mm). Sugerido: PLA, 4 perímetros.
3. Mete cada riel por debajo hasta el tope. Una gota de pegamento evita que se salga al descolgar el soporte.
4. Cuelga el soporte en dos ranuras de la misma fila separadas 80 mm: se inserta 9 mm más arriba y se deja caer.
5. Para sacar el joystick, levántalo unos 17 mm y jálalo al frente.

Entre la ranura y cada recorte quedan puntas de labio de ~5.9 mm en su borde superior. Si resultan frágiles, `SLOT_FRONT_W = 8` deja la ranura en forma de ojo de cerradura, pero habría que levantar el joystick ~31 mm para sacarlo.

### Regenerar

```bash
cd joystick
/Applications/Blender.app/Contents/MacOS/Blender -b -P joystick_skadis.py -- joystick_skadis_mount.blend docs/renders
```

El script verifica que cada pieza sea cerrada y quepa en 115 mm, y que no haya choques con el joystick (guardado, al levantarlo y al sacarlo), con los rieles ni con el tablero. Si algo falla, no guarda nada.

## Referencias

- Modelo de referencia de la carcasa: [Commodore 64 case V 2.1 en MakerWorld](https://makerworld.com/en/models/1049608-commodore-64-case-v-2-1), remezclado por Ege Özpalamutcu (@Ege_Özpalamutcu), CC BY-NC 4.0. Se basa en [Commodore 64 de biscottone en Thingiverse](https://www.thingiverse.com/thing:3474432) (CC BY-NC 4.0). Es una réplica imprimible de la carcasa breadbin, en STL ensamblados de 404 × 206.3 mm. Se usa solo como forma de referencia para las curvas.
- Ficha técnica de la Commodore 64 (dimensiones y peso): [rigpix.com — Commodore 64](https://rigpix.com/vcomp/commodore_64.htm)
- [Commodore 64 en Wikipedia](https://en.wikipedia.org/wiki/Commodore_64)
- Otras réplicas de carcasa consultadas para comparar formas: [Modular Commodore case (Printables)](https://www.printables.com/model/933610-modular-commodore-case), [Breadbin Commodore 64 enclosure (CGTrader)](https://www.cgtrader.com/3d-print-models/hobby-diy/electronics/breadbin-commodore-64-enclosure-3d-print-model)
- Sistema IKEA Skadis: ranuras de 5 × 15 mm en retícula de 40 × 20 mm escalonada, tablero de 5 mm.
- [Blender 4.3](https://www.blender.org/) (Python API `bpy`, `bmesh`)

## Licencia y atribución

Este proyecto se distribuye bajo [Creative Commons Atribución-NoComercial 4.0 Internacional (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/). Ver [`LICENSE`](LICENSE). Puedes compartirlo y modificarlo dando crédito, pero no usarlo con fines comerciales.

Parte del proyecto se deriva de **"Commodore 64 case V 2.1"**, remezclado por **Ege Özpalamutcu** ([@Ege_Özpalamutcu](https://makerworld.com/en/models/1049608-commodore-64-case-v-2-1)) y publicado en [MakerWorld](https://makerworld.com/en/models/1049608-commodore-64-case-v-2-1) bajo [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). A su vez, es una remezcla de **"Commodore 64"** de **biscottone**, publicado en [Thingiverse](https://www.thingiverse.com/thing:3474432) bajo [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Ninguno de los dos modelos se incluye en el repositorio.

Cambios respecto al original: la geometría se escaló a 404 × 216 mm y se adelgazó en el eje Y (`Y_REDUCE`). Se usa para la maqueta de la C64 en la colección Preview y en los renders, y para calcular el perfil de las copas de la cuna y de los retenes.

La carcasa del joystick (`joystick/joystick.3mf`) es un diseño propio del autor de este repositorio y, junto con su soporte, se distribuye bajo la misma licencia CC BY-NC 4.0. No se deriva de los modelos anteriores.

## Cómo se crearon los soportes (resumen del proceso)

1. **Planeación.** Se definió el modelo (C64 breadbin original), la orientación (vertical, teclado al frente, puertos arriba) y el entregable (`.blend`). El primer diseño tenía 2 cunas y 2 retenes con placa trasera, un gancho Skadis y una espiga, todo parametrizado en un script de Blender ejecutado en modo background. Unidades en mm.
2. **Primera versión con caja simplificada.** La C64 se modeló como una cuña (32 mm al frente, 75 mm atrás). Las piezas se construyeron con perfiles extruidos y booleanos (solver Exact) más bevel. Cada pieza se verifica como manifold y ≤ 110 mm. Las copias de impresión se movieron 400 mm abajo para no encimarse con la maqueta.
3. **Corrección de los retenes.** Estaban mal ubicados. Se recalculó su altura para que el labio cayera exactamente sobre el borde superior y los ganchos en filas válidas del Skadis.
4. **Medidas a verificar.** Se listaron las dimensiones de la C64 que había que confirmar. El usuario confirmó que eran correctas.
5. **Piezas más anchas y estables.** Cunas y retenes se ampliaron a 2 columnas del Skadis, con un segundo juego de ganchos.
6. **Forma real de la carcasa.** La breadbin es muy redondeada abajo y la cuña no la sostenía bien. Se descargó el modelo de MakerWorld y se cargó en el script, escalado a 404 × 216 mm. Con numpy se calcula la envolvente de grosor por altura (secciones de triángulos cada 0.5 mm, dilatada 1.5 mm). De ahí salen dos cortadores:
   - **Cuna:** la unión acumulada de abajo hacia arriba, para que la C64 pueda bajar y asentarse en ella. El resultado es una copa en U conformada a la nariz delantera.
   - **Retenes:** el volumen que barre la carcasa mientras el retén se acerca 9 mm más arriba y cae. Así se garantiza que se pueda instalar.

   Para que los booleanos no fallaran hubo que simplificar perfiles (eliminar astillas de < 0.2 mm) y no triangular las tapas de los prismas.
7. **Ajuste de anchos y retenes.** Las cunas se redujeron para abarcar solo dos ranuras de una misma fila. Los retenes se recortaron, se movieron hacia el centro y su labio se alargó hacia abajo (45 mm). Se mapearon los puertos traseros del modelo para que los retenes agarren solo en pared libre: 42 mm a la izquierda y 10.5 mm a la derecha, antes del user port.
8. **Retén derecho rehecho** (lado del user port). Tenía un brazo de 10.5 mm en voladizo desde una placa corrida hacia el centro. La placa se movió hacia afuera (columnas −240/−200) y, fuera de la C64, el brazo y el labio forman un marco a todo el ancho de la pieza.
9. **Profundidad −4.5 mm.** La carcasa real es más delgada que el modelo. Se añadió `Y_REDUCE = 4.5`, que adelgaza la carcasa de referencia con una rampa suave cerca de la base. Cunas y retenes quedaron 4.5 mm menos profundos y siguen conformados a la curva.
10. **Copa de la cuna más alta.** El labio de la cuna subió de 18 a 23 mm para mayor seguridad. La pieza quedó en 81 × 69.3 × 44.4 mm.
11. **Retenes angostos otra vez.** Los retenes de dos columnas resultaron demasiado anchos. Se volvió al ancho de la primera versión: una sola columna en x = ±220 mm, piezas de 30.7 mm, simétricas. Se conservó el perfil conformado de la carcasa actual. Como la columna queda fuera del ancho de la C64, la placa baja junto al costado (gancho en la fila 11), lo que también redujo la altura de 105 a 85 mm.
12. **Ganchos de los retenes más abajo.** Para ahorrar espacio arriba de la C64, el orden de los ganchos se invirtió, como en la cuna: el gancho queda en la fila 11, justo bajo el brazo, y la espiga en la fila 9, junto al costado. La placa ya no sube por encima del brazo. La parte más alta del retén bajó unos 30 mm (de 40 a 10 mm sobre la carcasa) y la pieza pasó de 85 a 63.5 mm. El parámetro `CL_PEGS_LOW` permite volver a la versión anterior.
13. **Derecha e izquierda desde la C64.** Antes los nombres seguían la vista de frente. Ahora siguen a la propia C64: el retén derecho (`TopClip_R`, `topclip_r.stl`) es el del user port. Se intercambiaron los nombres de los retenes (y de sus STL) y de las cunas; la geometría no cambió.
14. **Cuadrícula del Skadis corregida.** Con las fotos del retén colgado se vio que quedaba una fila (~20 mm) más alto de lo diseñado. Contando ranuras, las cunas cuelgan a ±140/180 mm del centro de la C64, no a ±80/120 como suponía el modelo. Eso desplaza la cuadrícula media columna respecto a la C64, y la ranura x = ±220 de la fila 11 no existía en el tablero real. Se agregó `GRID_X0 = 20` y los retenes pasaron a gancho en la fila 10 y espiga en la 8. La parte superior queda igual, a 9.5 mm sobre la carcasa, y la pieza mide 83.5 mm. Las cunas no cambiaron: su copa se sigue formando con el perfil de x = 80–120 (`CR_PROFILE_XT`).
15. **Altura real de la C64.** Al subir las cunas una fila, el retén quedó demasiado bajo, así que el desfase no era de una fila entera. Con las cunas en su fila original y el retén colgado, el hueco entre el brazo y la carcasa medía 12 mm, contra 21.7 mm esperados. La C64 real queda ~9.7 mm más alta en las cunas que el modelo (`C64_DZ`), probablemente porque la nariz de la carcasa de referencia está estirada y asienta distinto en la copa. Ahora el brazo y el labio de los retenes se calculan a esa altura. El gancho cae en la fila 12 y la espiga en la 10, las mismas ranuras que usaba el retén impreso, y la pieza mide 54.5 mm. Las cunas no cambiaron.

En cada iteración se regeneró el `.blend` y se comprobaron medidas, manifold y renders (vista general, cortes laterales, detalles, vista trasera de ganchos) antes de abrirlo en Blender para revisión.
