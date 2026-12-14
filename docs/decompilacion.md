# Decompilación de Wii: inicio y estado

Inicio: 2 de noviembre de 2026. Copia de trabajo: `D:\MLBPowerPros2008Recomp`.
Objetivo: reconstruir C/C++ que produzca el mismo código PowerPC de `RL8E54`.
Esto se mide aparte del código traducido por Wiicompiled y del rendimiento del port de Switch.

Lecciones de otros proyectos de decompilación con IA y plan propuesto: [decompilacion-con-ia.md](decompilacion-con-ia.md).

## Herramientas

- [decompdecomp](https://github.com/n-delic/decompdecomp), `v1.0.9-alpha.3`,
  commit `e112ea1168a0ca53f6df9f34ca194af909a40254`, en `local/vendor/decompdecomp`.
- Entorno Python 3.12 en su `.venv`, instalado con `uv sync --frozen`.
- Herramientas fijadas por el registro de esa versión en `local/tools/decompdecomp`:
  dtk 1.8.4, binutils 2.42-2, objdiff-cli 3.8.2, sjiswrap 1.2.2, dtk-template,
  m2c y el paquete de compiladores CodeWarrior.
- El usuario aceptó explícitamente instalar y usar CodeWarrior el 2 de noviembre.
  Esa aceptación no se presupone para otras instalaciones.

Abrir la aplicación desde la raíz del proyecto:

```powershell
.\tools\decomp.ps1
```

El launcher usa `local/decomp` como `DECOMP_HOME` y las herramientas locales.
Restaura las variables de entorno al salir. No instala paquetes ni inicia agentes por sí mismo.
La aplicación conserva su edición de desarrollo y su puerto separado del de una instalación global.
Con este home explícito no limpia las configuraciones MCP del usuario.

## Archivos y comprobaciones

Los originales usados son `local/disc/DATA/sys/main.dol` y
`local/disc/DATA/files/ovl_main.rel`. Sus SHA-256 se comprobaron contra el análisis inicial.
La importación parte de `local/images/MLB Power Pros 2008 (USA).iso` e incluye el REL.
La consistencia de estos ejecutables no demuestra que el disco expandido sea un dump Redump;
ver [informe de fase 0](phase0-report.md).

Todo el proyecto generado está en `local/decomp/RL8E54`.
La importación terminó: 183 archivos de trabajo cubren el DOL y el REL.
La aplicación lo registra como `rl8e54`, actualmente con diez funciones coincidentes.
Se desactivó el commit automático inicial: este proyecto no tiene `.git` propio.
Las fuentes reconstruidas, objetos y resultados permanecen privados, excluidos de Git.
No añadir un repositorio Git a ese directorio: la aplicación intenta hacer commits de los matches.

Primeras comprobaciones independientes contra los bytes del DOL:

| Función | Bytes | Resultado |
| --- | ---: | --- |
| `fn_8000A7EC` | 32 | idéntica |
| `fn_8000A80C` | 32 | idéntica |
| `fn_8000AB2C` | 48 | idéntica con `-O4,s` |

Las nueve variantes Wii del paquete coinciden en estas pruebas: **la versión exacta del
compilador sigue sin identificar**. Las dos primeras también coinciden con `-O4,p`;
el bucle de la tercera difiere con esa opción. No extrapolar sus flags a todo el juego.
No tienen relocaciones externas; se compararon sus instrucciones completas, incluidos los
saltos internos. Una variante con un campo incorrecto fue rechazada como control negativo.

Repetir las pruebas privadas:

```powershell
& .\local\vendor\decompdecomp\.venv\Scripts\python.exe .\local\decomp\probes\compiler-survey.py
```

Resultados: `local/decomp/probes/compiler-survey.json`.
Las tres funciones también están en `src/auto/text_80007360.c` dentro del proyecto privado:
compiladas con `-O4,s`, objdiff confirma un 100 % para cada una usando el flujo de
decompdecomp. Resultado: `local/decomp/logs/integrated-matches.json`.
El archivo sigue `NonMatching`, porque sus demás funciones aún no están escritas.
Estas coincidencias no están enlazadas en el ejecutable del port.

El enlazador y el compilador de cada archivo se configuran por separado. Para la
reconstrucción se verificó **GC/2.6 como enlazador**, con objetos de dtk en formato
`.comment` 11. El archivo de los primeros matches conserva explícitamente
**Wii/1.3 y `-O4,s` como compilador**: cambiarlo a GC/2.6 rompe el match del bucle.
Estas son herramientas compatibles demostradas; no identifican de forma única
las versiones históricas con que se compiló cada parte del juego.

## Reparaciones de importación

1. La tabla de punteros del REL en `.data:0x0012752C` se había agrupado con los datos
   posteriores. Se limitó a `0x34` bytes (13 entradas) y se separó el rango siguiente
   en `.data:0x00127560`, tamaño `0x4C`. No se modificó el REL original.
2. El dispatch del switch en `.text:0x003B9DFC` se había separado de sus casos.
   Se declaró hasta `0x003BA570` y se quitaron las falsas funciones interiores en
   `0x003B9E2C` y `0x003B9E30`. Los saltos y la tabla del propio juego sustentan esa unión.
3. El reparador de overlaps de decompdecomp escribía siempre los símbolos del DOL,
   incluso cuando el error procedía de un REL. El parche
   `tools/patches/decompdecomp-rel-overlap.patch` selecciona el módulo correcto e incluye
   un test sintético; no contiene código ni datos del juego.
   También evita reescribir una configuración de análisis idéntica al cambiar de
   enlazador, para no repetir todo el análisis del DOL y REL.

Para reproducir el parche sobre el commit fijado:

```powershell
git -C local/vendor/decompdecomp apply --check D:/MLBPowerPros2008Recomp/tools/patches/decompdecomp-rel-overlap.patch
git -C local/vendor/decompdecomp apply D:/MLBPowerPros2008Recomp/tools/patches/decompdecomp-rel-overlap.patch
```

No aplicarlo otra vez a la instalación actual. La prueba de regresión falló antes del
arreglo; después pasaron los 12 tests de `tests/test_dtksplits.py` y el linter de ambos
archivos modificados.

Después se ejecutó la suite completa de decompdecomp: **1.003 tests pasan, 365 se
omiten y ninguno falla**, en 212,92 segundos. Los omitidos no se cuentan como
compatibilidad validada. Log: `local/decomp/forensics/pytest-full.log`.

Los logs de importación y las copias anteriores de los símbolos están en `local/decomp`.

## Reconstrucción completa verificada

La configuración inicial con enlazadores modernos perdía una entrada de constructores
(`__init_cpp_exceptions`) y desplazaba secciones del DOL. GC/2.6 conserva esa entrada
y reproduce el DOL original. Esto se verificó comparando archivos completos.

En el REL, dtk infería dos relocaciones condicionales hacia el inicio de la propia
función, en `.text:0x0031D80C` y `.text:0x0031D844`. La tabla original tiene 200.212
relocaciones; la reconstruida tenía dos adicionales, sin entradas originales ausentes.
Son saltos internos de la misma sección, cuya distancia no cambia al cargar el REL.
Se excluyeron solo esas dos inferencias mediante `block_relocations`, conservando las
instrucciones originales y todas las demás relocaciones.

Con esos cambios, **ambos archivos reconstruidos son idénticos byte por byte**:

| Archivo | Bytes | SHA-1 verificado contra el original |
| --- | ---: | --- |
| `main.dol` | 2.299.840 | `b759c1ae3aac79cf51b41f2e17cbe1841323670e` |
| `ovl_main.rel` | 11.229.928 | `b64d63327297a1c08304930395b198e6732e982b` |

También coinciden los SHA-256. La comprobación compara los archivos enteros, sin
enmascarar campos ni aceptar diferencias. Evidencia:
`local/decomp/forensics/verified-rebuild.json` y
`local/decomp/forensics/blocked-relocations-build.log`.
La aplicación y `local/decomp/logs/import-result.json` reflejan la reconstrucción idéntica.

La reparación está guardada en `tools/patches/decompdecomp-rl8e54-project.patch`.
Se aplica **al proyecto privado generado en el estado anterior de esta sesión**, después
de las reparaciones de símbolos y de incorporar los tres matches descritos arriba:

```powershell
git apply --directory=local/decomp/RL8E54 --check tools/patches/decompdecomp-rl8e54-project.patch
git apply --directory=local/decomp/RL8E54 tools/patches/decompdecomp-rl8e54-project.patch
```

Ejecutar desde la raíz del repositorio; no volver a aplicarlo a la instalación actual.
El parche contiene únicamente configuración de herramientas y metadatos.
Se probó sobre una copia del estado anterior y reprodujo los tres archivos de
configuración actuales. La reconstrucción usa los objetos del código original para
las funciones pendientes: **esa verificación inicial tenía diez funciones decompiladas;
no representa el juego entero pasado a C/C++**. No se modificó ni midió el rendimiento del port de Switch.

## Continuación y panel visible

Se abrió la ventana `decompdecomp dev` con el proyecto `MLB Power Pros 2008 (Wii USA)`.
Esta versión sirve la interfaz web dentro de su propia ventana; no necesita una
pestaña del navegador. **Overview** contiene el mapa y **Functions → Matched** lista
las coincidencias. **Start agents** configura los ayudantes automáticos; el trabajo
de esta sesión se verificó directamente con el mismo compilador y objdiff del proyecto.

La segunda tanda añadió siete funciones del mismo bloque: dos pares de escrituras,
dos setters de 16 bits, un setter de cuatro campos y dos bucles similares al primero.
Las diez funciones, incluidas las tres anteriores, tienen 100 % en objdiff y suman
320 bytes de código coincidente. Registro: `local/decomp/logs/round2-matches.json`.
La base de datos y `local/decomp/logs/project-measures.json` reflejan ese recuento.
Las fuentes permanecen en `local/`; el archivo aún es `NonMatching` porque contiene
otras funciones pendientes, por lo que este avance no añade código C enlazado al port.


## Autopilot con Luna y Sol

**Configuración vigente, 3 de noviembre:** por petición del usuario, Luna fue
detenida y sustituida por Sol. Quedan tres ayudantes `gpt-6.1-sol#high` más Autopilot.
Los intentos de Luna se conservan. El reparto descrito debajo es el historial inicial.

Activado el 2 de noviembre por petición del usuario, con un ayudante de cada modelo:

- `gpt-6-luna#max`: funciones sencillas, `easiest`, hasta cuatro claims por tanda.
- `gpt-6.1-sol#high`: intentos cercanos al original, `closest`, una función a la vez.
- Autopilot continúa en paralelo. Los ayudantes tienen tandas de cuatro funciones;
  la aplicación gestiona su continuidad y las pausas por límites.

Luna comenzó con esfuerzo medio y se cambió a máximo por petición del usuario.
El ayudante anterior se detuvo antes de iniciar el nuevo; sus intentos siguen guardados.

Ambos ayudantes se comprobaron mediante llamadas reales a `compile_and_diff`:
Luna completó dos coincidencias exactas en la primera tanda y Sol compiló ajustes
sobre una función cercana. El panel ya superó las 324 funciones coincidentes durante
el arranque; consultar **Overview** para el recuento actual. Ese contador de funciones
verificadas es distinto de las métricas de la última reconstrucción completa, que
pueden seguir mostrando el estado anterior. No se ha validado comportamiento nuevo
ni rendimiento del port de Switch con estas funciones.

Las instrucciones del proyecto prohíben publicar o hacer commits del código del
juego y piden conservar los matches y la configuración validada. El reparto por modelo
se comunica mediante `tools/patches/decompdecomp-helper-model.patch`, que añade el
modelo configurado al prompt. Se aplica al mismo commit fijado de decompdecomp;
no debe aplicarse de nuevo a esta instalación. Sus 51 tests de ayudantes y el linter
pasaron; la suite completa citada arriba precede a este pequeño parche.

La copia previa al arranque está en `local/decomp/before-autopilot-20261102-215940`.
Los registros y la base de datos permanecen bajo `local/decomp`. **Agents** muestra
el trabajo de cada ayudante. La ventana puede cerrarse mientras trabajan; para detener
la aplicación y sus ayudantes se usa `./tools/decomp.ps1 stop`. Las sesiones de Codex
consumen la cuota de la cuenta, aunque el panel no calcule un importe en dólares.

## Reanudación del 3 de noviembre

Se repararon declaraciones privadas en ocho archivos generados: tipos locales que
faltaban, un typedef duplicado y dos prototipos usados antes de declararse.
Las copias previas están en `local/decomp/repair-backup-20261103`.
`ninja -k 0 all_source` terminó con código 0. Objdiff conservó al 100 % las 2.376
funciones marcadas como matches exactos antes de la reparación, sin regresiones;
el inventario del panel incluye además otros estados y se mide por separado.
La comparación completa del DOL y el REL reconstruidos contra los originales pasó
byte por byte. Evidencia privada: `local/decomp/logs/repair-match-audit-20261103.json`
y `local/decomp/logs/post-repair-rebuild-20261103.json`.

Se reactivaron Autopilot y los ayudantes Luna (`max`) y Sol (`high`). Las instrucciones
ahora distinguen funciones diferentes de llamadas al compilador y piden leer las
notas antes de repetir un intento fallido. No se probó gameplay ni rendimiento.

## Copia privada para continuar en otra máquina

Desde el 10 de noviembre, por decisión explícita del usuario, el estado completo se guarda
en el repositorio **privado** `HopeAero/MLBPowerPros2008-decomp`. Contiene el proyecto,
el volcado de la base de datos de la app y el parche local de decompdecomp.
Es una excepción a la regla de no subir código derivado del juego, y solo para ese repo:
este repositorio sigue sin código del juego. Copia de trabajo: `local/decomp-repo`.
Guardar con `sync.py export --push`; los pasos de restauración están en su `README.md`.

## Reanudación del 9 de noviembre

Los ayudantes se pararon el 8 de noviembre por el límite de uso de cinco horas de
Claude. Antes de reanudarlos se midió el proyecto sin nadie escribiendo:

- `text_80055620.c` no compilaba: `fn_8005B060` estaba declarada como `s32` en un
  ámbito de bloque y como `void *` en otro y en su definición (error 10563). Se dejó
  `void *` con un cast en la llamada.
- **Una unidad que no compila reabre sus funciones.** La primera medición reabrió 16
  coincidencias de ese archivo; al corregirlo volvieron y aparecieron 6 más que no se
  habían contado. Ante una bajada brusca del recuento, mirar primero `FAILED` en el
  registro de `/api/fork/check`.
- Resultado: **13.224 de 45.081 funciones del juego, 8,11 % del código**. Quedan fuera
  3.090 funciones de bibliotecas de Nintendo apartadas. `main.dol` y `ovl_main.rel`
  reconstruidos siguen siendo idénticos, pero los archivos `NonMatching` se enlazan con
  sus objetos originales: esa igualdad no valida el C de esas unidades.
- Búsqueda de trampas en `src/`: sin `asm`, `opword` ni datos de código incrustados.
  Los 30 usos de `__declspec` o `__attribute__` en los fuentes coincidentes no se
  revisaron uno a uno; los vistos eran `aligned(16)` y `section ".data"`.
- Nueve funciones con coincidencia antigua siguen abiertas (siete de 16 bytes en
  `text_8001A740` y `text_8001D980`, además de `fn_8004E598` y `fn_80056328`).
  Causa sin investigar.

Se reanudaron `claude-opus-high-1` y `claude-sonnet-medium-1` y `-2`: 21 coincidencias
en 440 s, sin reaperturas. Una ventana tan corta no fija un ritmo sostenido.

Conocimiento compartido: ninguna propuesta está aceptada, así que el prompt de los
ayudantes solo muestra propuestas abiertas. Las #5, #6 y #28 esperan la decisión del
usuario en la aplicación. No se probó gameplay ni rendimiento.

## Tabla de jugadores de Temporada (10 de diciembre de 2026)

Para la tabla virtual de jugadores (estudio en `local/analysis/player-table/estudio.md`) se
decompilaron byte a byte, fuera de la aplicación (compilación privada con las banderas de cada
unidad y `objdiff-cli diff` contra el objeto original; `local/analysis/player-table/verify.py`):

- Sonnet, `text_002DEA34.c`: `fn_1_2ECBA0` (id → índice), `fn_1_2ECCC0` (id → registro, antes
  28,7 %) y `fn_1_2ECD78` (dirección de una casilla de plantilla), con definiciones K&R para
  no tocar las más de 150 llamadas sin prototipo; `text_006C2B94.c`: `fn_1_6D2CF0` (descriptor
  de la tabla, capacidad 0x696).
- Opus, `text_0060CA80.c`: `fn_1_61FD00` (alta de agente libre), `fn_1_61FE98` (meter en la
  bolsa), `fn_1_620228` (baja definitiva), `fn_1_61148C` (borra registros sin casilla); la
  unidad pasa de 1552 a 1556 funciones al 100 %, sin bajas, con tipos corregidos en vecinas.

Las ocho comprobadas al 100 % con una compilación propia (y las vecinas tocadas). Sin commit en
el repositorio privado; `fn_1_2ECE5C` sigue en 86 %, como antes. Registros:
`local/analysis/player-table/worklog-sonnet.md` y `worklog-opus.md`.

Segunda tanda (mismo día, mismo método): al 100 % `fn_1_6D2B38` (guardar el bloque),
`fn_1_4E008C` (reparto de MLB Life), `fn_1_5FA058` (antes 99,8 %), `fn_1_62B224` (caché del
modo), `fn_1_62042C` (mover entre equipos) y `fn_1_621C68` (antes 99,6 %). Sin llegar:
`fn_1_5F3884` 98,3 % (antes 96,6; falta un `mr` antes de un `subi`), `fn_1_5FA15C` 97 %
(antes 96,6; asignación de registros en la unión de dos llamadas virtuales), `fn_1_61109C`
85 % sin cambios (orden de cargas y guardados de una copia de 8 campos), y dos nuevas que
no se instalaron: `fn_1_683834` 99,38 % y `fn_1_63C110` 97,53 % (intentos en
`local/analysis/player-table/attempts/`). Detalle en `worklog-opus.md` y `worklog-sonnet.md`.

`fn_1_61109C` (copia del descriptor de la tabla) pasó de 85 % a 100 % con Opus. Primero se
descartó el compilador: las 14 versiones Wii y las banderas cercanas dan lo mismo, así que el
Wii/1.1p1 de la unidad es correcto. La causa era el modelo: con locales, la propagación de
copias baja la primera carga hasta su único uso y la deja al final. **Patrón reutilizable:**
una copia que carga todos los campos antes de guardarlos es una asignación de struct C++
(`dst->desc = *desc;`) con el tipo declarado bajo `#pragma cplusplus on` y el origen `const`
(en modo C queda en 77 %; sin `const`, cargas y guardados se intercalan). Sin regresiones en
la unidad (1560 de 1877 al 100 %).

Tercera tanda: al 100 % `fn_1_61FFB4` (mover a un equipo), `fn_1_6206C8` (contrato del draft),
`fn_1_6209E8` (nivel tras un movimiento), `fn_1_62092C` (antes 99,71 %) y `fn_1_5A3FC4` (equipo
→ id interno, antes 82,9 %; la comparación `>= 32 && > 32` no era código real). `text_0060CA80`
queda en 1564 de 1877 al 100 %. Sin llegar: `fn_1_583ADC` (valores del jugador) 53,8 %, intento en
`attempts/`: el original conserva copias de argumentos y un `blr` muerto tras un salto, como
código sin optimizar o dos inline sin limpiar; `fn_1_583B20`, al lado, tiene el mismo patrón (58 %).

`fn_1_583ADC` (valores del jugador) y `fn_1_583B20` cerraron al 100 % partiendo sus símbolos.
**Patrón:** cada una salta al final (`b`) a una función auxiliar `static` que el compilador
emite justo detrás y no inserta en línea porque se define después de su llamador; dtk las
había registrado como una sola función (0x44 = 0x30 + 0x14, 0x3C = 0x24 + 0x18). Por eso el
original parecía tener copias de argumentos sin optimizar y un `blr` muerto. Arreglo:
`config/RL8E54/rels/ovl_main/symbols.txt` con el llamador más corto y la auxiliar como símbolo
`scope:local` del mismo nombre que en el C (respaldo `symbols.before-583-split.txt`); al volver
a partir solo cambió el objeto original de `text_0057C428`, y en esa unidad ninguna función
bajó. `fn_1_583A9C` (74 %) y `fn_1_583ABC` (72 %) tienen el mismo patrón (auxiliares en
0x583AB4 y 0x583AD4).

Permutador (decomp-permuter en WSL `Ubuntu-24.04`, `local/analysis/player-table/permuter/`,
13 min por función con 2 hilos): no cerró ninguna de las cuatro cercanas. `fn_1_683834` y
`fn_1_5FA15C` sin mejora; `fn_1_63C110` a 98,98 % y `fn_1_5F3884` a 99,26 %, pero con código
artificial (un local falso, una asignación partida) que las reglas no aceptan.

Cuarta tanda (para AA/A y la ampliación de plantillas): al 100 % `fn_1_63C110` (Arrange a
Temporada, antes 97,53 %), `fn_1_620F14` (traspasos), `fn_1_683834` (antes 99,38 %),
`fn_1_664194` y `fn_1_672B34` (pantallas), `fn_1_6CDC18` (la CPU rellena su MLB), y
`fn_1_583A9C` / `fn_1_583ABC` (74 %) con el mismo corte de símbolos que `583ADC` (auxiliares
`Unk14BB40_GetUnk9` en 0x583AB4 y `Unk14BB40_GetUnk8` en 0x583AD4, 0x8 cada una; respaldo
`symbols.before-583a9c-split.txt`). **Patrones nuevos:**
- Una llamada anidada en los argumentos de otra (`f(g(), x->y->z)`) hace que MWCC no invalide
  las cargas de memoria a través de `g()` y reutilice una lectura anterior; el original guarda
  `obj = g();` en una sentencia aparte (`fn_1_63C110`).
- Variables declaradas en su primer uso, estilo C++, y un índice propio por bucle fijan los
  registros donde las declaraciones al principio no llegan (`fn_1_683834`).
- `#pragma use_lmw_stmw on` hizo falta para el prólogo de `fn_1_6CDC18`.
**Límite de objdiff:** en `text_00646588` ninguna función con conversión entero → flotante llega
a 100 %: la constante de la conversión es `@NNNN` en nuestro objeto y el global
`lbl_1_rodata_40300` en el original (afecta a `fn_1_65D0CC` 99,93 %, con instrucciones
idénticas; también `fn_1_6835A8`, `fn_1_650618`, `fn_1_679364`). Intento en
`local/analysis/player-table/attempts/fn_1_65D0CC.c`.

Quinta tanda: al 100 % `fn_1_5F3884` (antes 98,28 %) y `fn_1_5FA15C` (antes 97 %), sin código
artificial. `5F3884` usa una struct C++ con miembros y declara los locales `a` y `c` antes del
puntero propio; en `5FA15C` el resultado de `vf0C` se descarta y las llamadas van solo en la rama
de `vf14`. `text_005ED614` queda en 821 de 966. De las funciones del estudio de AA/A solo queda
`fn_1_65D0CC` (99,93 %, instrucciones idénticas): necesita partir `.rodata` por unidad en
`splits.txt`, una tarea de configuración de todo el proyecto, no de la función.

Las funciones que el recomp reemplaza por nativas están en `docs/funciones-nativas.md`
(generado por `tools/native_catalog.py`), con su nombre en el decomp y su porcentaje.

Sexta tanda (draft y contratos, 10 de diciembre de 2026): al 100 % `fn_1_5E1B0C` (pick del draft;
devuelve el número de pick nuevo, como su vecina `5E1CB0`), `fn_1_5C8F04` (tope de subida de
sueldo: 500 % hasta 2000, 150 % desde 12000), `fn_1_5F1A4C` y `fn_1_5F1CD0` (mercado de agentes
libres), `fn_1_4594F4` (contratos de MLB Life), `fn_1_64185C` y `fn_1_640D9C` (renovación),
`fn_1_5CAF04`, `fn_1_5CB008`, `fn_1_5CB310` (cupos y mercado de la CPU), `fn_1_5C7868`,
`fn_1_5C7970` y `fn_1_5C7B3C` (cálculo de sueldo). **Patrones nuevos:**
- Palabras y bitfields mezclados: si una función enmascara varias palabras con todas las cargas
  antes de los stores, son campos de bits; las tres primeras de `fn_1_5F3B54` son `u32` con
  `&= 0xF` y las cuatro siguientes bitfields (de 77,9 a 95,05 %; el permutador solo cierra
  repitiendo `x6 = 0`, trampa).
- Prototipos en cadena: el id viaja como `u16` sin `extsh`; una función que recibe `int` y compara
  `(u16)arg != 0` da el `clrlwi.` explícito (`fn_1_5F2930`); eso cerró `fn_1_5F1CD0`.
- Índices de bucle `int` y no `s32` (`long`): con `long` MWCC convierte el índice en puntero.
- Búferes de texto como struct de 16 bytes alineada, no `u8[16]` (`fn_1_6C4E80`, de 67 a 90 %).

Abiertas, con nota en la app (`decomp.db`): `fn_1_65D0CC` 99,93, `fn_1_5E10F4` 96,5 y
`fn_1_641EC4` 99,2 (constantes de `.rodata` externas: falta partir `.rodata` por unidad);
`fn_1_6C4E80` 90,4 (lo mismo en `.data`); `fn_1_5F3B54` 95,05; `fn_1_60C988` 99,5 y `fn_1_5D22BC`
99,35 (registros); `fn_1_5C74DC` 98,9 (un `nop` de alineación: el split empieza en 0x5C6D04);
`fn_1_5D25F4` 94,1 (cierra con `opt_common_subs off`, sin pruebas de que el original lo usara).
Estudio y worklogs: `local/analysis/contracts/`.

Séptima tanda (equipos Arrange en Temporada, 13 de diciembre de 2026): al 100 % `fn_1_63BED8` (empareja cada Arrange con un MLB que sale) y `fn_1_69ED24` (crea la temporada); `fn_1_63C110` ya estaba. `fn_1_69087C` sigue en 98,15 %, solo registros: el permutador (`local/analysis/player-table/permuter/fn_1_69087C`, `gen.py` ahora acepta otro compilador por función) cierra únicamente tomando la dirección de una copia de `arg1`, que es código falso. Nota en la app. **Patrones nuevos:**
- `&obj->campo` en vez de `(u8 *)obj + off`: MWCC recalcula la dirección de un miembro en cada uso, pero guarda en un registro la aritmética de punteros repetida (`fn_1_63BED8`, de 81,7 a 97,2 %).
- Un iterador que se copia y cuyo resultado se usa (`mr r4, r3` tras la copia) es un `operator=` que devuelve el destino: declarar la copia como `void *f(void *dst, void *src)` con `return dst` no cambia sus bytes (`fn_1_69E42C`).
- Las variables de pila salen en el orden inverso al de su declaración (`fn_1_63BED8`, `fn_1_69ED24`).
- En esta configuración las funciones `inline`, `__inline` o con `#pragma always_inline` no se expanden (queda el `bl`), ni en C ni en C++.

Octava tanda (estadios en Temporada, 13 de diciembre de 2026; dos subagentes en paralelo, cada uno con su unidad): al 100 % `fn_1_5FE4B0` (estadio de casa de un hueco), `fn_1_5FE3E8` (lluvia por estadio), `fn_1_5D4CEC` (estaba al 96,7 % con la lógica de los tramos que cruzan el año al revés) y `fn_1_52E48` (medidas del estadio en HOME STADIUM); `fn_1_521E8` cuenta en la app (99,95 % en objdiff: solo el nombre de un literal de `.rodata`). Abiertas con nota: `fn_1_51770` 99,86 (orden de `li` en un bucle), `fn_1_51E6C` 99,85 y `fn_1_52724` 99,81 (`.rodata` sin partir), `fn_1_51B6C` 99,05 (solo con `optimize_for_size` y `opt_common_subs off` en ese destructor, sin pruebas de que el original lo usara). Worklogs: `local/analysis/season-stadium/` y `local/analysis/arrange-stadium/`.

**Registro:** lo que se decompila a mano o con subagentes fuera de la app se registra después:
check (`POST /api/fork/check`) para que cuenten los matches, y una nota por función abierta con
`add_note` desde una conexión MCP manual (`POST /api/manual-mcp`, crear y revocar).
