# Piezas de edición de Pawapuro 2026

[English](en/pp2026-parts.md)

Ejecuta la herramienta desde la raíz del repositorio con Python 3.12, NumPy y Pillow con soporte para BC7. Usa el archivo `PM_D_EDIT.CHK` ya extraído, descifrado y descomprimido. Mantén en privado el archivo y las exportaciones.

```powershell
python -I tools/pp2026/pp2026_parts.py list local/pp2026/chk/PM_D_EDIT.CHK
python -I tools/pp2026/pp2026_parts.py export local/pp2026/chk/PM_D_EDIT.CHK local/pp2026/out/hair_low --kind hair --head 0 --lod low --limit 20
python -I tools/pp2026/test_pp2026_parts.py
```

El inventario muestra una línea por modelo o textura. Los filtros son opcionales y exactos. El límite se aplica después de filtrar, en el orden del contenedor. Usa `hair` para los peinados normales, `hair_L`, `hair_R` y `hair_met` para las variantes y `hair_ring` para los aros. Las cabezas van de 0 a 4. La herramienta llama `low` al grupo `s_` y `high` al otro. La mayoría de los pares tienen la misma geometría. Queda por confirmar qué función cumple `s_` en el juego.

La exportación solo admite `local/pp2026/out/` y sus subdirectorios. Si se repite, reemplaza los archivos del mismo nombre. Deja juntos el OBJ, el MTL y el PNG. Importa el OBJ en Blender y activa la previsualización de materiales. Las posiciones conservan las coordenadas originales. El PNG contiene el mapa base. El tinte, la iluminación y los ajustes de transparencia del juego quedan fuera de la conversión.

## Estructura de CHK

Los desplazamientos se indican en hexadecimal. Los enteros son u32 en orden little-endian salvo indicación contraria. Las observaciones corresponden al archivo de edición con 3980 modelos y 3185 texturas.

| Posición en el archivo | Campo |
|---|---|
| `00`, `0C` | Firma CHK con espacio final, tamaño total del archivo |
| `10`, `14`, `18` | Primer registro de descriptor, primer bloque de datos, cantidad de registros |
| `1C` | Un tamaño de bloque por registro. La suma de los tamaños anteriores da la posición relativa al primer bloque. |

Cada registro empieza con un ordinal decimal de ocho dígitos ASCII. En `+08` figura el tamaño con relleno y en `+0C` el tamaño del descriptor con un byte marcador final. El descriptor empieza en `+10`. Un registro CHUNKEND de 16 bytes separa los descriptores de los datos.

## GEOX

Las posiciones se miden desde GEOX. En `+04` figura el tamaño del descriptor, en `+08` la posición de GADR y en `+0C` el formato. Seis valores float32 en `+14` definen las esquinas de la caja envolvente en orden (X máx., Y mín., Z mín.), (X mín., Y máx., Z máx.). El byte en `+2F` indica la longitud del nombre ASCII que empieza en `+30`. El nombre puede ocupar todo el campo sin terminador.

GADR `+1C` indica el desplazamiento en bytes de los índices **dentro del bloque de datos de la pieza**. Los vértices empiezan en la posición cero del bloque.

| Formato | Tamaño por vértice | Campos |
|---|---|---|
| P | 12 bytes | XYZ float32 en `00` |
| PVUD | 32 bytes | XYZ float32 en `00`, normal XYZ float16 en `0C`, UV float16 en `14`. La herramienta omite los últimos ocho bytes. |

Cada sección indica su tamaño en `+04`. Se avanza hasta EOGE. VTX y STRP guardan sus cantidades en `+08`. La suma de los VTX da el total de vértices. Cada STRP es una tira independiente de índices uint16 sobre el conjunto de vértices. El orden se alterna en cada paso, incluso con índices repetidos, y después se descartan los triángulos de área cero. No se observó un índice de reinicio. Para los rostros con LODI se usa el primer par (inicio, cantidad) en `+18`, en unidades de índice, para evitar superponer niveles. El peinado 095 de la cabeza 1 tiene dos grupos MAT/VTX/STRP. Ambos usan el mismo mapa de previsualización.

Para P se buscan los vértices PVUD por orden y posición. El peinado 054 coincide con el tramo inicial. Algunas barbas coinciden exactamente con la cabeza 0. Las piezas laterales del peinado 096 de la cabeza 1 conservan los índices pero cambian de posición. Se reutilizan sus UV y se recalculan las normales ponderadas por área. El exportador normaliza las normales y escribe las coordenadas de textura OBJ como (U, 1−V). Solo se encontraron normales nulas en vértices sin uso en los triángulos finales.

## Superficie NX y selección del color

Las posiciones se miden desde `NX  SUR `. El valor de `+0C` aparece como ocho caracteres hexadecimales en `+10`. El nombre restante en `+18` puede perder caracteres iniciales. La herramienta reconstruye el prefijo común `EDIT_tex_` a partir del sufijo conservado.

| Posición | Campo |
|---|---|
| `30`, `34`, `38` | Ancho, alto, cantidad de niveles mip |
| `44`, `60` | Código de formato, tamaño de datos con todos los niveles |
| `88` | Tabla de posiciones de los niveles dentro del bloque de datos. El nivel cero empieza en cero. |
| `CC` | Logaritmo en base 2 de la altura del bloque en GOB |

Los 1063 mapas base usan `0x4B` (BC7). Solo se decodifica el nivel cero. Cada bloque de 4×4 píxeles ocupa 16 bytes. Un GOB de 64 bytes por 8 filas contiene 4×8 bloques. Cada columna de GOB apila la cantidad indicada por la altura y las columnas avanzan de izquierda a derecha. Dentro de cada GOB, los bits de dirección del bloque de mayor a menor peso son X1, Y2, Y1, X0, Y0, seguidos por cuatro bits de dirección de byte. Pillow decodifica los bloques ordenados por filas a RGBA.

Los campos MAT no identifican la textura. Para el pelo se usa el ID de peinado con el sufijo `bsm` en todas las cabezas y variantes. También se admite `dfs`, ausente en este archivo. Para las demás piezas se busca el nombre correspondiente, la piel para el rostro y el primer ID para acc_eikan. La selección de expresiones de ojos y cejas y de algunas monturas y lentes compartidas es ambigua. En esos casos se emite un aviso y el MTL indica qué mapa se usó como muestra. Falta confirmar esas selecciones ajenas al pelo en el juego.

## Ajuste del pelo a la cabeza de 2008

Ejecuta los comandos desde la raíz del repositorio con el archivo EDIT en `local/pp2026/chk/` y los packs de personajes extraídos en `local/analysis/animations/character/`. Las pruebas usan datos sintéticos. Guarda los modelos, el ajuste y las vistas previas en `local/pp2026/out/`.

```powershell
python -I tools/pp2026/hair_pj7m.py fit
python -I tools/pp2026/hair_pj7m.py build 001 local/pp2026/out/pM_U_hair_001.pj7m
python -I tools/pp2026/hair_pj7m.py build 045 --met --lod middle local/pp2026/out/pM_M_hair_045_met.pj7m
python -I tools/pp2026/hair_pj7m.py preview 001 --met --stock-hair 15 local/pp2026/out/render_fix_001.png
python -I tools/pp2026/test_hair_pj7m.py
```

Tanto `build` como `preview` aceptan `--lod up|middle|long` y `--met`. Up usa PVUD de la cabeza 0. Middle y Long toman las posiciones e índices de `s_` y los datos de sombreado de PVUD. Estas geometrías suelen coincidir, así que al elegir Middle puede mantenerse la cantidad de triángulos. La opción de casco elige su malla específica cuando existe. Los peinados 001–010 carecen de ella y se usa el pelo normal con un aviso. La vista previa vuelve a leer el modelo y lo dibuja con la cabeza correspondiente, una cara de muestra, gorra o casco en gris y un búfer de profundidad.

### Ajuste en el espacio de la cabeza

`fit` guarda `fit.json`. Cada conversión vuelve a calcular la misma transformación. Ambos modelos usan +Y hacia arriba y +Z hacia delante. Se compara `EDIT_model_face_0.geo` con la malla 0 de `pM_U_head_cap`, sin visera ni contornos. El ancho en X da una escala uniforme de 7,591 / 0,751003 ≈ **10,107821**. Se alinean los mínimos de la barbilla y los puntos medios de los límites en Z, con X centrado. La fórmula es **p′ = 10,107821 p + (X = 0, Y = 0,049663, Z = −0,024707)**. La pieza recibe la matriz final de la cabeza. Aplicar de nuevo la rotación del nodo 17 giraría el pelo dos veces.

La malla 2 da una base de doce lados centrada en Z ≈ 0,045 con apotema 3,846. Para 001 el conversor divide los triángulos en Y = 0,10 y 1,17 para cubrir el pelo original. Ajusta la parte alta al interior de la copa en Y = 1,32 (1,27 en Long) con una holgura de 0,03. Este peinado prescinde del estiramiento por sectores, de la proyección aproximada sobre la piel y del contorno negro.

### Origen de la franja oscura

El juego de 2008 dibuja la cabeza en el desplazamiento `+0x550` del personaje y el pelo en `+0xF50`, ambos con la misma pose ordinaria. El selector de `0x806D8F7C` usa el peinado de `+0x1BA8` y una variante según el equipo de la cabeza. Ocultar la cabeza deja el pelo visible. Al añadir `pM_hair15` de `PWM_mdl_main_Parts.pack` a la prueba de profundidad sin ejecutar el juego se reprodujeron las muescas del modelo 001 anterior. Usa `--stock-hair 15` para incluir esa malla oscura en la comparación. El nuevo ajuste cubre los peinados 15–18 en las vistas traseras probadas. En algunos ángulos oblicuos aún asoma el pelo original. Para eliminar esa dependencia habría que omitir su dibujo al sustituirlo. El runtime sigue intacto.

### Sombreado del pelo

En EDIT, 001 tiene un mapa gris BC7 `bsm` (128×128, todos los valores alfa a 255) y dos mapas BC5 (32×32, `nrm` RG = 126,126 y `spe` RG = 255,217). El formato NVN de +0x7C es 0x4D o 0x4B respectivamente. No se encontró una máscara aparte. El cargador de `0x7102B0F090` lee el dígito de MAT0 como ranura 0. La configuración de `player_sl_n_p_bns_hair_vs_fs` en caché descarta las caras traseras, escribe la profundidad y desactiva la mezcla con el fondo. El shader multiplica el RGB base por una mezcla de los dos colores de edición. El alfa base da el peso del primero. En 001 solo contribuye el primero. La malla forma una sola superficie abierta.

### PJ7M independiente

La cabecera big-endian empieza en cero. Antes de dibujar hay que resolver cada referencia `0x40000000 | desplazamiento` respecto al inicio del archivo. La raíz de tipo 9 lleva a un solo nodo rígido, una escena con indicadores `0x37` y tablas separadas de texturas y paletas con terminadores a cero. Las listas de dibujo y los atributos se alinean a 32 bytes. Los triángulos GX (`0x90`) usan el byte de matriz 0 y cuatro índices u16 para posición y normal float32, blanco RGBA8 y UV float32 con origen arriba. El material y el mapa de textura proceden de la ranura 0 de la gorra Up con las dimensiones ajustadas. En los demás peinados Up y Middle conservan el contorno invertido de 0,09 con el material 4 de la gorra. El escritor puede dividir cada capa en varias mallas.

La textura C8 usa bloques de 8×4 y una paleta RGB5A3 opaca integrada. `--colour` y `--colour2` eligen texturas de pelo de Parts de 2008 del 0 al 13. Por defecto se usa el castaño 7 y se repite para el segundo color. El conversor aproxima cada tinte con la mediana RGB de los píxeles opacos, mezcla los tintes antes de cuantizar y deja la iluminación a GX. Las 14 texturas RGBA8 empiezan en `0x483E0` de Parts con paso `0x4040`. El juego las elige con `+0x1B94` en `0x806DE848`. Las tablas de Common que selecciona `0x806C3498` colorean las expresiones, incluidas las cejas. Sustituir la paleta integrada por una de cara alteraría los colores. La vista previa usa iluminación sencilla y prueba alfa. Falta comprobar el resultado en el juego.
