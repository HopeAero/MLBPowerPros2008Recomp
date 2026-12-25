# MLB Power Pros 2008 (Wii) — Referencia de ingeniería inversa

*English version: [en/reverse-engineering.md](en/reverse-engineering.md)*

Lo que se sabe del juego por dentro, ordenado por sistema: direcciones, estructuras, formatos de archivo, hilos y el flujo de escenas. Sale del trabajo del proyecto de recompilación nativa y está pensado para la comunidad de mods y para futuros desarrolladores.

- **Versión:** `RL8E54` (EE. UU., NTSC-U). Todas las direcciones son de esta versión.
  - `main.dol` SHA-256 `789c208f1611c4b150d272eb32cbd461d24aebbc5d7c11a420102d868ff1c5f7`
  - `ovl_main.rel` SHA-256 `dcc37a1a4824702feff5bcaa6aae7cefdedfc3b5d832fbf3de92b982a59b4edc`
- **Qué no es:** no es una decompilación. El juego está recompilado entero (traducido de PowerPC a C++), pero casi todo su código sigue sin nombre (`func_8003A248`…). Lo de aquí se descubrió al arreglar fallos concretos o al construir herramientas (mods, roster, benchmark).
- **Fiabilidad:** cada dato indica de dónde sale. "Desensamblado" y "ejecución" están comprobados en el binario o en el juego corriendo. "Observado" es comportamiento visto sin leer el código que lo produce.
- **Sin contenido del juego:** este documento no incluye bytes, recursos ni código del juego, solo descripciones.
- **Cómo generar el PDF:** `python tools/build_re_pdf.py` (lo escribe en `local/docs/`).

## Acceso rápido

Qué buscas y dónde está:

| Busco… | Ir a |
|---|---|
| Modo Temporada: fecha, año, temporadas, tablas por año | [Modo Temporada](#9-modo-temporada) |
| Calendario de partidos (tabla, números de equipo, generador) | [Calendario de partidos](#calendario-de-partidos) |
| Partida de Temporada (`.dat`) | [Partida guardada de Temporada](#partida-guardada-de-temporada) |
| Jugadores y roster (`game_data.pack`) | [Roster: `game_data.pack` y formato de jugador](#7-roster-game_datapack-y-formato-de-jugador) |
| Estadios (modelos, colisión, añadir estadios) | [Estadios: modelos `PJ7M` y tabla `tbl`](#6-estadios-modelos-pj7m-y-tabla-tbl) |
| Texturas y packs (`PACKWII`) | [Formato `PACKWII`](#formato-packwii) |
| Archivos del disco (`project.bin`) | [Disco y `project.bin`](#5-disco-y-projectbin) |
| Menús y escenas | [Escenas, menús y preparación de un partido](#8-escenas-menús-y-preparación-de-un-partido) |
| Comentarista y sonido | [Motor de sonido y comentarista](#4-motor-de-sonido-y-comentarista) |
| Cámara del partido | [Cámara del partido](#cámara-del-partido) |
| Mandos | [Mandos](#11-mandos) |
| Partidas guardadas, NAND | [Partidas guardadas, NAND, SYSCONF y ES](#12-partidas-guardadas-nand-sysconf-y-es) |
| Portar el juego: lo que hay que respetar | [Peculiaridades del juego que importan al portarlo](#14-peculiaridades-del-juego-que-importan-al-portarlo) |
| Herramientas y cómo seguir investigando | [Cómo seguir investigando](#15-cómo-seguir-investigando) |

## Índice

1. [Ejecutable y mapa de memoria](#1-ejecutable-y-mapa-de-memoria)
2. [Arranque y sistema operativo](#2-arranque-y-sistema-operativo)
3. [Hilos y ritmo](#3-hilos-y-ritmo)
4. [Motor de sonido y comentarista](#4-motor-de-sonido-y-comentarista)
    [Hilos](#hilos) · [Canales y voces AX](#canales-y-voces-ax) · [Streams del comentarista](#streams-del-comentarista) · [Bancos de voz y nombres](#bancos-de-voz-y-nombres-de-jugador-callnames)
5. [Disco y `project.bin`](#5-disco-y-projectbin)
    [Formato `PACKWII`](#formato-packwii)
6. [Estadios: modelos `PJ7M` y tabla `tbl`](#6-estadios-modelos-pj7m-y-tabla-tbl)
    [Modelo `PJ7M`](#modelo-pj7m) · [Tabla `tbl`](#tabla-tbl) · [Árboles A y B](#árboles-a-y-b) · [Escribir la colisión](#escribir-la-colisión) · [Escribir estadios](#escribir-estadios) · [Meter un modelo externo](#meter-un-modelo-externo) · [Inventario de campos para escribir packs desde cero](#inventario-de-campos-para-escribir-packs-desde-cero) · [Escribir packs desde cero](#escribir-packs-desde-cero) · [Qué hacen los campos, probado en el visor](#qué-hacen-los-campos-probado-en-el-visor) · [Estadio desde cero en el juego](#estadio-desde-cero-en-el-juego) · [Lista de estadios del juego](#lista-de-estadios-del-juego) · [Pendiente](#pendiente) · [Herramientas](#herramientas)
7. [Roster: `game_data.pack` y formato de jugador](#7-roster-game_datapack-y-formato-de-jugador)
8. [Escenas, menús y preparación de un partido](#8-escenas-menús-y-preparación-de-un-partido)
9. [Modo Temporada](#9-modo-temporada)
    [Pantallas y menús](#pantallas-y-menús) · [Estado, fecha y año](#estado-fecha-y-año) · [Calendario de partidos](#calendario-de-partidos) · [Paso de año y número de temporadas](#paso-de-año-y-número-de-temporadas) · [Datos por año](#datos-por-año) · [Partida guardada de Temporada](#partida-guardada-de-temporada)
10. [Gráficos (GX y VI)](#10-gráficos-gx-y-vi)
    [Cámara del partido](#cámara-del-partido)
11. [Mandos](#11-mandos)
12. [Partidas guardadas, NAND, SYSCONF y ES](#12-partidas-guardadas-nand-sysconf-y-es)
13. [Bibliotecas y funciones identificadas](#13-bibliotecas-y-funciones-identificadas)
14. [Peculiaridades del juego que importan al portarlo](#14-peculiaridades-del-juego-que-importan-al-portarlo)
15. [Cómo seguir investigando](#15-cómo-seguir-investigando)

---

## 1. Ejecutable y mapa de memoria

El juego es un DOL pequeño y un módulo REL grande con casi todo el juego.

| | Archivo | Texto | Datos | BSS |
|---|---:|---:|---:|---:|
| `sys/main.dol` | 2.299.840 | 1.200.448 | 1.099.136 | 954.200 |
| `files/ovl_main.rel` | 11.229.928 | 7.820.936 | 1.806.784 | 154.196 |

- **Entrada:** `__start` en `0x8000403C`; `main` en `0x8005E4C4`.
- **Funciones:** el REL tiene el 87 % del código. Hay 48.177 funciones en el mapa: 5.065 en el DOL y 43.112 en el REL. Solo 1.794 tienen nombre (casi todas del SDK, en el DOL).
- **Áreas de datos pequeños:** `r13` (`_SDA_BASE_`) = `0x80322060` y `r2` (`_SDA2_BASE_`) = `0x80323940`. Las fija `__init_registers` (`0x800041A8`).
- **REL `ovl_main.rel`:**
  - Módulo 1, formato de REL versión 3.
  - Cargado en `0x80575580`, con su BSS en `0x8102B0C0`.
  - `_prolog` `0x80AA0718`, `_epilog` `0x80AA0794`, `_unresolved` `0x80AA07DC`.
- **Detalle del BSS del REL** (ejecución):
  - El REL ocupa un hueco libre entero de `0xAB5B20` bytes en el montón principal y termina en `0x8102B0A0`.
  - El BSS va justo después, tras una cabecera de bloque de `0x20` bytes: en `0x8102B0C0`.
  - Si el BSS queda `0x20` más abajo, sus últimas variables pisan la cabecera del bloque siguiente y rompen la lista libre del montón.
- **Tope de la arena:** `0x817FFD40`. Dolphin coloca el FST (`0x2C0` bytes) arriba del todo de MEM1.
  - El juego dimensiona su montón principal con toda la arena y lo llena casi al byte.
  - Con una arena más baja, una carga de 278 KB devuelve NULL. Entonces el juego copia un paquete `PACKWII` a `0x80000000` y destruye las variables globales del sistema.
- **Montón principal** (desensamblado de `0x80051474`):
  - Objeto en `0x802B57A8`; búsqueda first-fit por la lista libre (`+0x10`).
  - Cabecera de bloque de `0x20` bytes antes de los datos:

| Offset | Campo |
|---|---|
| `+0x00` | banderas (`0x80000000` libre, `0x40000000` usado) |
| `+0x08` | tamaño de datos |
| `+0x0C` / `+0x10` | enlaces de la lista libre |
| `+0x14` / `+0x18` | bloque anterior / siguiente en memoria |

- **Montones del juego** (los crea `0x8005AF78` al arrancar; asignan con `0x8005A804` desde la cabeza, `0x8005A9DC` desde la cola y liberan con `0x8005ABAC`, el handle en `r3`):
  - `0x802B57A8`, MEM1: toda la arena de MEM1 (a partir de `0x8032EAE0`, que el juego fija) hasta `0x81800000`.
  - `0x802B57C8`, MEM2: un tamaño **fijo** de `0x033E0000 - 0x800` bytes desde el inicio de la arena de MEM2, es decir `0x90000800`–`0x933E0000`, la arena retail entera. No mira el tope de la arena.
  - En la cola de MEM2 van, entre otros, búferes de 1 y 2 MB (`0x800329A4`) y el pack de gráficos del estadio (`0x800434B8`). Si una reserva falla, `0x800434B8` la repite sin fin: es el cuelgue en «Preparando partido» con un pack de 32 MB (comprobado con trazas el 18 de octubre de 2026).
  - El recomp sustituye `0x8005AF78` por una versión nativa (`hle/mlb/game_heaps.cpp`, parche `wiicompiled-mlb-mem2-heap`) que da al montón de MEM2 toda la arena: 125,7 MB con los 128 MB de MEM2 del runtime.
- **Objetos únicos del juego**, punteros dentro del BSS del REL:
  - `0x81033268`: gestor de escenas ([sección 8](#8-escenas-menús-y-preparación-de-un-partido))
  - `0x8104E1D8`: configuración del partido
  - `0x8103D118`: datos comunes del partido

Fuentes: `docs/phase0-report.md`, `config/wiicompiled/rl8e54.yml`, `tools/patches/wiicompiled-mlb-overlay-loader.patch`, `wiicompiled-rel-bss-address.patch`, `wiicompiled-match-benchmark.patch`.

## 2. Arranque y sistema operativo

**Secuencia:**
1. `__start` llama a `__init_registers` y a `__init_cpp` (`0x800A8730`), y luego a `main`.
2. `main` carga `ovl_main.rel` del DVD, lo enlaza (`OSLink`) y llama a su `_prolog`.
3. Pantallas: aviso de la correa del Wii Remote (pide A), "NOW LOADING" (mientras carga el REL y lee más de `project.bin`), comprobación de memoria ("The Wii system memory is being checked."), logo de 2K Sports, vídeo de introducción, menú principal.

**Cargador del REL, `0x80051474`** (reconstruido en `hle/mlb/rel_loader.cpp`):
- Recibe el índice de módulo en `r4` y devuelve 1 si lo carga bien.
- Tabla de módulos en `0x8020B920`, entradas de `0x28` bytes:

| Offset | Campo |
|---|---|
| `+0x0C` | puntero al nombre de archivo |
| `+0x10` | contador de usos |
| `+0x14` | dirección del módulo; si no es 0, ya está cargado y solo suma un uso |
| `+0x18` | tamaño |
| `+0x1C` | dirección del BSS |
| `+0x20` | tamaño del BSS |

- Pasos de la carga:
  1. `DVDOpen` `0x800A9764`
  2. reserva con `HeapAlloc` `0x8005A804` (alineado a `0x20`)
  3. `memset` + `DCFlushRange` `0x8009C488`
  4. `DVDReadPrio` `0x800A9CDC` con prioridad 2
  5. `DVDClose` `0x800A9A10`
  6. reserva el BSS
  7. `OSLink` `0x800A1678`
  8. llama a `_prolog` (cabecera del módulo `+0x34`)
- Si algo falla libera con `HeapFree` `0x8005A76C`.

**Memoria baja:** la cabecera de disco en `0x80000000` lleva `RL8E` + `54`. El juego la sobrescribe una vez en marcha, así que el código de juego no se puede leer de ahí después del arranque.

**SYSCONF:**
- `OSInit` (`0x8009AA90`) espera mientras `SCCheckStatus` (`0x800D1AB0`) devuelve "ocupado"; la lectura la lanza `SCInit` (`0x800D1A10`).
- Estado del trabajo en `0x8031B788` (1 ocupado, 3 lectura terminada, 0 listo).
- Bloque de control en `0x802D3E40` y búfer de SYSCONF en `0x802D3FE0` (`0x4000` bytes).
- Si el SYSCONF no es válido (lo comprueba `0x800D2064`), el juego crea uno vacío con las marcas `SCv0` y `SCed` y arranca con valores por defecto.

**STM:** `__OSInitSTM` (`0x800A5B6C`) guarda su bandera de inicio en `r13-0x6DDC` (`0x8031B284`). En `+4` y `+8` van los descriptores de `/dev/stm/immediate` y `/dev/stm/eventhook`.

**Variables globales del SDK localizadas:**

| Dirección | Qué es |
|---|---|
| `0x802B6CD0` | `__OSErrorTable` (en `+0x40`, la de coma flotante) |
| `0x802B7078` | `DefaultThread` |
| `0x802B7390` | `RunQueue` |
| `0x802B7490` | `IdleThread` |
| `0x8031B1F0` | cola de alarmas (`r13-0x6E70`) |
| `0x8031B248` | puntero a la tabla de interrupciones |
| `0x8031B268` | contador de `OSDisableScheduler` |
| `0x8031A5D8` | `SwitchThreadCallback` |
| `0x8031B290` / `0x8031B298` | aviso y callback del botón de apagado |
| `0x8031B740`, `0x8031B744` | IPC: inicializado, búfer bajo/alto |
| `0x80308898` | `btm_cb` (Bluetooth) |

**Objeto de hilo (`OSThread`):** `+0x2C8` estado (u16), `+0x2CC` suspensiones, `+0x2D0` prioridad, `+0x2DC` cola de espera.

Fuentes: `docs/wiicompiled-feasibility.md`, `config/wiicompiled/rl8e54-data.csv`, `hle/mlb/sc_check_status.cpp`, `wiicompiled-mlb-stm-sda.patch`, `wiicompiled-mlb-bringup.patch`.

## 3. Hilos y ritmo

- **El juego va a 60 fotogramas por segundo** y espera al retrazo vertical (`VIWaitForRetrace`, `0x800B327C`). No dibuja fotogramas de más.
- **Hilos de sonido:** el juego tiene un hilo temporizador que despierta al hilo de sonido cada 5 ms (sección 4). Mide el tiempo en vueltas: cada vuelta vale 5 ms.
- **El hilo principal casi nunca se bloquea:**
  - Durante "NOW LOADING" gira en un bucle que no se bloquea. En consola, los otros hilos avanzan porque la interrupción de VI da paso al hilo de más prioridad listo.
  - Al empezar un partido, mientras los jugadores van a sus posiciones, calcula 17-20 ms seguidos (un fotograma entero) sin ceder.
- **Interrupciones:** el código del juego llama a menudo a `OSDisableInterrupts` (`0x800A0944`), `OSEnableInterrupts` (`0x800A0958`) y `OSRestoreInterrupts` (`0x800A096C`). En consola, una interrupción pendiente (por ejemplo, un temporizador vencido) se atiende justo al reactivarlas.
- **Funciones de hilos del SDK:**

| Función | Dirección |
|---|---|
| `OSCreateThread` | `0x800A4448` |
| `OSResumeThread` | `0x800A4B50` |
| `OSInitThreadQueue` | `0x800A3E90` |
| `SelectThread` | `0x800A41CC` |
| `OSSleepThread` | `0x800A4F7C` |
| `OSWakeupThread` | `0x800A5068` |
| `OSSleepTicks` | `0x800A526C` |

- **Espera de la biblioteca de Miis (RFL):** `RFLWaitAsync` (`0x800876A0`) gira sobre `RFLiIsWorking` (`0x80087B94`), que lee el indicador `+0x1B34` del gestor (puntero en `0x8031B168`). Hasta el 14 de octubre de 2026 el HLE de `RFLiIsWorking` leía el puntero en la dirección de Mario Kart Wii (`0x80386298`, memoria libre en MLB); ahora usa la de MLB (parche `wiicompiled-mlb-disc-identity`).
- **IPC:** `IPCCltInit` (`0x800CC534`) solo inicializa una vez: comprueba y pone a 1 la bandera `r13-26876` (`0x8031B764`), llama a `IPCInit` (`0x800CC038`) y reserva `0x1000` bytes desde el búfer bajo (`r13-26908`; el alto está en `r13-26904`). Desensamblado, `RL8E54`.
- **El bucle de fotograma solo espera si va adelantado:** `func_800472B4` compara `VIGetRetraceCount` (`0x800B442C`) con la cuenta guardada en `+0x1E94` de su objeto y solo llama a `VIWaitForRetrace` si no ha pasado ningún retrazo (`0x800472F8`-`0x80047308`). Si el fotograma llega tarde, no se bloquea. En consola sobra tiempo; en un equipo que no llega a 60 FPS, con hilos cooperativos, los hilos de menos prioridad no reciben turno. Así se quedaba sin ejecutar el cargador de arranque (prioridad 24, entrada `0x80051A7C`), que lee `project.bin`, y la intro no terminaba (visto en los núcleos lentos de un teléfono ARM, 25 de octubre de 2026). Arreglo en `wiicompiled-aarch64`: `VIGetRetraceCount` espera un retrazo si un hilo de menos prioridad lleva 100 ms listo sin ejecutarse; es un arreglo del planificador del host, no algo que pase en consola.
- **Espera activa del DSP al iniciar el audio:** `__AXOutInitDSP` (`0x800BA458`) gira, tras `DSPAddTask`, en `while (*(r13-27264) == 0)` (`0x8031B5E0`, en `0x800BA520`), y nada dentro del bucle puede poner la bandera: la pone el callback de inicio de la tarea (`0x800BA3E4`, en `task+0x28`), que en consola llama `__DSPHandler` cuando el DSP avisa de que la tarea arrancó. El `DSPAddTask` del runtime nunca lo llamaba. En x86 la lectura del invitado es una carga simple y clang borra el bucle sin efectos (regla de progreso de C++), así que no se notaba; en ARM64 con la comprobación del tamaño de página en tiempo de ejecución el bucle se quedaba y giraba para siempre. Arreglo en `wiicompiled-aarch64`: `DSPAddTask` llama al callback de inicio de la tarea que arranca.
- **Para portarlo:** el juego da por hecho que los temporizadores llegan a tiempo y que las interrupciones cortan cualquier cálculo. Con hilos cooperativos hay que ofrecer puntos de cambio (tras `GXCopyDisp` y al reactivar interrupciones) y recuperar los periodos perdidos.

Fuentes: desensamblado de `0x80027A54`/`0x80027BF8`, `0x800472B4` y `0x800BA458`; volcados de hilos en un teléfono ARM; `wiicompiled-preemption-point.patch`, `wiicompiled-periodic-sleep.patch`, `wiicompiled-aarch64.patch`, `docs/wiicompiled-feasibility.md`.

## 4. Motor de sonido y comentarista

Investigado en octubre de 2026 para arreglar el petardeo del comentarista (desensamblado, puntos de vigilancia de memoria y ejecución). Las funciones AX sin nombre se identificaron por su comportamiento, no por firma.

**Archivos de sonido en el disco:**

| Archivo | Contenido |
|---|---|
| `sound/SeData.bin` | "KSS SE Link Data" |
| `sound/TrSeData.bin` | "KSS BGM Link Data" |
| `sound/WaveData.bin` | "KSS Wave Link Data" |
| `sound/strbgm.bin` | música en stream (321.687.552 bytes) |
| `sound/voice0.bin` … `voice17.bin` | 18 bancos de voz del comentarista |

- "KSS" es la etiqueta que aparece en los archivos; no está confirmado de qué middleware viene.
- En el REL también hay JAudio2/JASystem (`JAS*`, `JAU*`).
- La salida del juego va en bloques de 3 ms a 32 kHz.

### Hilos

| Dirección | Qué es | Prioridad |
|---|---|---|
| `0x80027A54` | **Hilo de sonido.** Bucle: trabajo de sonido y `OSSleepThread(r13-0x7378)` hasta el siguiente aviso. Objeto de hilo en `0x80242888` | 4 |
| `0x80027BF8` | **Temporizador de sonido.** Bucle: `OSSleepTicks(5 ms)` y `OSWakeupThread(r13-0x7378)` | 3 |

- Se crean juntos con `OSCreateThread`, pilas de `0x1000` bytes, y se arrancan con `OSResumeThread`.
- El periodo sale del reloj del bus: `[0x800000F8] / 4 / 1000 × 5` ticks = 5 ms (303.750 ticks a 243 MHz).
- **El juego cuenta el tiempo en vueltas, no con un reloj:** en consola son 200 vueltas por segundo, y si llegan tarde el audio que depende de ellas se alarga.
- Cada vuelta, en orden:
  1. `0x800329BC`, `0x80027CD4`, `0x80028290`, `0x80027F60`, `0x8002809C`, `0x80027EAC`
  2. `0x8002F660`
  3. el gestor de streams `0x80038E50`
  4. `0x80035A3C`
  5. el proceso de canales `0x8002C604`
- Cada 4 vueltas llama además a `0x80007360` y `0x800073B0`. El contador de vueltas está en `r13-0x73C0`.

### Canales y voces AX

- **55 canales** en `0x80236930`, de 596 (`0x254`) bytes cada uno. El puntero a la voz AX (`AXVPB`) está en `+584`.
- El comentarista usa el **canal 19**.
- **Cola de órdenes de sonido** en `0x80297C20`: entradas de 28 bytes (tipo, canal, valor).
  - El tipo 8 cambia el ratio de remuestreo; ratio 0 = pausa.
  - Despachador: `0x8002D038`.
- `0x8002C480(canal, modo)`: 0 consulta, 1 reserva, 2 libera. La parada sigue la cadena `0x8002C480` → `0x8002C310` → `AXSetVoiceState`.
- **Funciones AX localizadas:**

| Función | Dirección |
|---|---|
| `AXSetVoiceSrc` | `0x800BBD38` |
| `AXSetVoiceSrcRatio` | `0x800BBDBC` |
| `AXSetVoiceState` | `0x800BB99C` |
| `AXSetVoiceAddr` | `0x800BBB08` |
| `AXAcquireVoice` | `0x800B8CC0` |
| `AXFreeVoice` | `0x800B8C44` |
| `__AXSetupDsp` | `0x800BA458` |

- Tarea DSP de AX en `0x802C12A0`; imagen del microcódigo en `0x80225E00`.
- Callbacks de la tarea: init `0x800BA3E4`, resume `0x800BA3F0`, done `0x800BA444`, request `0x800BA454`.

### Mezclador MIX y reverb (coste de CPU)

Medido en octubre de 2026 con el perfilador de la Switch (partido de prueba) y comprobado con el código traducido, `RL8E54`.

- **El callback de AX del juego está vacío:** `0x80027BF4` es un `blr`, registrado en `0x800278EC` con `AXRegisterCallback` (`0x800BA740`). El trabajo de mezcla no va por ahí.
- **La mezcla la mueve el hilo de sonido:** en cada vuelta de 5 ms, `0x8002D768` recorre los 55 canales y, por cada canal que arranca o cambia de volumen, llama a `MIXSetFader` (`0x800BFAE8`) y a `MIXUpdateSettings` (`0x800BFB24`).
  - `MIXUpdateSettings` recorre **todas** las voces AX y llama por cada una a `__MIXRmtUpdateSettings` (`0x800C1264`).
  - `__MIXGetVolume` (`0x800BE098`) pasa decibelios ×10 a volumen con la tabla de `0x802290B0`.
  - El coste crece con canales en fundido × voces; en la Wii era igual, no lo infla el recomp.
- **Reverb:** `0x800BC3AC` es el proceso de la reverb AXFX ReverbHi. `AXFXReverbHiCallback` (`0x800BC0E8`) es un solo salto a ella. La llama `__AXOutNewFrame` (`0x800BA0D4`) desde el callback de DMA de audio (`0x800BA3F0`). Cada bloque de DMA son `0x180` bytes = 96 muestras = 3 ms, así que corre 333 veces por segundo (unas 5,6 por fotograma).
  - El juego registra `0x800BC0E8` con `0x800B958C` (guarda callback y contexto del bus auxiliar) en `0x8002C260` y `0x8002DD54` (contexto `r31+0x6508`) y en `0x80069500` (contexto `r30+0x634`, tras iniciarlo con `0x800BBFFC`).
  - Entrada: `r3` apunta a 3 punteros a búferes `int32` de 96 muestras (L, R, S), que reescribe en el sitio; `r4` es el área de trabajo. Es una hoja: no llama a nada. Marco de pila de 112 bytes (`r25`-`r31` en `+84`).
  - Si `+0x10C` no es 0, borra su bit 1 y vuelve sin procesar.
  - Por muestra y canal: `x = (float)(entrada + bus de entrada)` (suma `int32`, convertida con el double `0x4330000080000000` de `r2-30248`). Luego 3 tomas tempranas, predelay opcional, 3 peines en paralelo, 2 all-pass, un paso bajo de un polo y un all-pass final propio del canal.
  - Tras los 3 canales: mezcla cruzada `L' = L + (R+S)·k` (igual para R y S), `fctiwz(· × +0x140)` a la salida y, si hay bus de salida, `fctiwz(· × +0x144)` al bus.
  - Constantes en `r2-30268`..`r2-30256`: `0,0`, `1,0`, `0,6` (por `+0x134`) y `0,5` (por `+0x12C`, da `k`).
  - Cada índice avanza 1 por muestra y vuelve a 0 al llegar a su longitud (comparación sin signo).

| Desplazamiento | Contenido del área de trabajo de la reverb |
|---|---|
| `+0x00` | 3 punteros: línea temprana de cada canal |
| `+0x0C` | 3 índices de la línea temprana: lee en los tres y escribe `x` en el tercero |
| `+0x18` | longitud de la línea temprana |
| `+0x20` | 3 coeficientes de las tomas tempranas |
| `+0x2C` | 3 punteros: línea de predelay de cada canal |
| `+0x38` / `+0x3C` | índice / longitud del predelay (longitud 0 = sin predelay) |
| `+0x44` | 9 punteros: peines, 12 bytes por canal (canal × peine) |
| `+0x68` / `+0x74` | 3 índices / 3 longitudes de los peines |
| `+0x8C` | 3 coeficientes de realimentación de los peines |
| `+0x98` | 6 punteros: all-pass, 8 bytes por canal (canal × etapa) |
| `+0xB0` / `+0xB8` | 2 índices / 2 longitudes de los all-pass |
| `+0xC8` / `+0xD4` / `+0xE0` | 3 punteros / 3 índices / 3 longitudes del all-pass final de cada canal |
| `+0xF8` | coeficiente de los all-pass |
| `+0xFC` | 3 estados del paso bajo |
| `+0x108` | coeficiente del paso bajo |
| `+0x10C` | palabra de bypass (ver arriba) |
| `+0x12C` | mezcla cruzada |
| `+0x134` | ganancia de la cola reverberante |
| `+0x138` / `+0x13C` | descriptor del bus de entrada / salida (3 punteros) o 0 |
| `+0x140` / `+0x144` | ganancia de salida / de envío al bus |

- En el port de Switch, `MIXUpdateSettings` con sus dos llamadas internas es un nativo idéntico bit a bit (`runtime/src/hle/mlb/mix_natives.cpp`, fase 32 del parche de Switch).
- En el port de Switch, `0x800BC3AC` también es un nativo idéntico bit a bit (`runtime/src/hle/mlb/reverb_natives.cpp`). Una llamada que guardaría un NaN se deshace y la corre la traducción.

### Streams del comentarista

- **Tabla de 4 objetos de stream** en `0x802A1A78`. `0x80038E50` recorre los 4 y llama al gestor `0x80038F08` para cada uno válido.
- Un objeto es válido si tiene `0x5A5A5A5A` en `+0x824` y `0x8A8A8A8A` en `+0x1960`. `+0x820` es su índice.
- **Estado en `+0x828`.** El gestor salta por la tabla `0x801559E0` y guarda lo que devuelve cada caso como estado siguiente:

| Estado | Destino | Qué hace |
|---|---|---|
| 0 | `0x80038F4C` | limpia el stream (libera lo apuntado por `+0x898`, `+0x8A0`, `+0x89C`, `+0x894`) |
| 1 | `0x800398BC` | carga; depende de `+0x848` (petición de DVD) mediante `0x8003B398` |
| 2 | `0x80039B94` | lee la cabecera de la frase y prepara su reloj; devuelve 3 |
| 3 | `0x8003A048` | arranca la reproducción |
| 4 | `0x8003A248` | reproduce: avanza el reloj; devuelve 4 o 5 |
| 5 | `0x800392E8` | fin de frase |
| 6 | `0x800392E0` | salida sin cambios |
| 7 | `0x800391C0` | `+0x8C0 = 5000`, pasa a 8 |
| 8 | `0x800391D4` | `+0x8C0 = 5000`, pasa a 3 |

- **Voces:** DSP-ADPCM mono a 22.050 Hz. Se remuestrean a 32 kHz con interpolación lineal; el ratio AX es la frecuencia × 2,048 (`0xB066` para 22.050 Hz).
- Hay **dos voces de stream** que se alternan, cada una con su búfer circular de 64 KB, y se reproduce una voz por frase o nombre.
- **Cabecera de frase** (bloque de `0x800` bytes antes de los datos):

| Offset | Contenido |
|---|---|
| `+0x00` | bytes de datos de la frase |
| `+0x04` | `(0xB4 o 0x78) << 16 \| 22050`: banderas y frecuencia |
| `+0x10` | **duración en milisegundos** (p. ej. `0x0A0F` = 2.575 ms) |
| `+0x88` | longitud en nibbles ADPCM |
| `+0xB0` | escala de predicción inicial |

- **Reloj de cada frase:**
  - `0x80039B94` (estado 2) copia la duración a `+0x858`; si es 0, la calcula con `0x80038430`. La ajusta por `+0x8F8`/`+0x8FA` (`(x + 0x100) >> 8`) y la guarda en `+0x874` (duración total) y `+0x85C`. Después pone `+0x858 = 0` y `+0x8C0 = 5000`.
  - `0x8003A248` (estado 4) **suma 5 a `+0x858` en cada vuelta**. Al llegar a `+0x874 − 10`, para la voz con `0x8002C7CC(+0x834)` y pasa al estado 5.
  - `0x8003A248` también avanza las posiciones del búfer (`+0x888`, `+0x8AC`, `+0x8B8`) según `+0x904` y `+0x8FC`.
  - `0x80038358(índice)` devuelve los ms que le quedan a la frase (`max(0, +0x874 − +0x858)`) en estado 4, `0xFFFF` en otros estados y 0 si el stream no existe.
  - Tras cada vuelta del estado 4, el gestor llama a `0x8002670C` con `+0x854`. Es un stub vacío (`blr`).
- **Cómo para el juego una frase:** pausa (ratio 0) y después libera y reasigna la voz. Lo hace 2-4 bloques (6-12 ms) después de que se acaben los datos, mientras el decodificador ADPCM mantiene su último nivel. Por eso el DSP original aplica una rampa a cero (*depop*).
- **Saturación:** las frases del comentarista llegan a ±32767 en los propios datos del disco: 11 de 12 frases decodificadas por separado saturan. No es un fallo de la recompilación.

**Fallo encontrado y su causa (para portadores):** si el temporizador de 5 ms no despierta 200 veces por segundo, el reloj de las frases va lento. Entonces la frase se para entre 1,2 y 1,7 veces tarde: suena el relleno de ceros y el principio de la frase siguiente, y luego se corta. Se oye como chasquidos y palabras cortadas.

**Lo mismo con la ventana oculta en Windows 11** (19 de octubre de 2026): Windows 11 deja de respetar `timeBeginPeriod(1)` mientras la ventana del programa está minimizada o tapada del todo, y los temporizadores vuelven a 15,6 ms. Medido con un programa de prueba de `Sleep(5)`: 135 despertares/s con la ventana visible y 64/s minimizada. A ese ritmo el temporizador de 5 ms va a un tercio y el comentario se rompe mientras dure (un jugador: unos 15 segundos en la séptima entrada). El runtime pide la exención con `SetProcessInformation(ProcessPowerThrottling)` (`PROCESS_POWER_THROTTLING_IGNORE_TIMER_RESOLUTION` y `EXECUTION_SPEED`): 171-177/s también minimizada. Parche `wiicompiled-timers-when-hidden`.

Fuentes: desensamblado (`0x80027A54`, `0x80027BF8`, `0x80038E50`-`0x8003A41C`); `wiicompiled-periodic-sleep.patch`, `wiicompiled-audio-depop.patch`, `config/wiicompiled/rl8e54-data.csv`, `docs/wiicompiled-feasibility.md`.

### Bancos de voz y nombres de jugador (callnames)

Investigado el 31 de octubre de 2026 para poder añadir nombres nuevos (desensamblado y lecturas de disco de un partido con `WIICOMPILED_DEBUG_DVD=1`).

**Tabla de bancos:** en `0x80153950` hay 18 descriptores de `0x14` bytes, uno por `voiceN.bin`. `0x80025708` la registra con `0x80032E50(tabla, 18)`, y `0x80032C74` abre los archivos.

| Campo del descriptor | Contenido |
|---|---|
| `+0x00` | puntero al nombre (`"voice0.bin"`…) |
| `+0x04` | desplazamiento inicial dentro del archivo (siempre 0) |
| `+0x08` | tamaño del archivo |
| `+0x0C` | `entrynum` del DVD, o -1 si no existe |

- Accesores: `0x80032DDC` (nombre), `0x80032E00` (`+0x04`), `0x80032E28` (`+0x10`), `0x80032EDC` (`+0x0C`).

**Formato de `voiceN.bin`** (todo en sectores de `0x800` bytes):

| Parte | Contenido |
|---|---|
| Sector 0 | cabecera: `0x005A8AAB`, sector del índice, número de frases, bytes del índice (= frases × 4), número de frases otra vez, `0x80` |
| Sectores 1… | frases: cada una es 1 sector de cabecera (formato en [Streams del comentarista](#streams-del-comentarista)) y sus datos ADPCM, rellenos hasta el siguiente sector |
| Sector del índice | `u16 sector[frases]` y después `u16 duración_ms[frases]` (la misma duración que `+0x10` de la cabecera de frase) |

- El índice virtual se rellena con ceros hasta el siguiente sector de `0x800` antes de copiar la cola original: el juego redondea sus lecturas del índice a sectores completos. La cabecera de frase nueva lleva `+0x88 = 2 × bytes_ADPCM − 1` (dirección final, no cantidad de nibbles).
- El juego lee el sector 0 y el índice de los 18 bancos al arrancar (visto en las lecturas de disco); durante el partido solo lee cabecera + datos de cada frase.
- Las frases vacías apuntan a una frase de relleno de 3 muestras (9 ms). Las primeras 3 de cada banco son de relleno.
- Cabecera de frase, más detalle: `+0x04` lleva en el byte alto `0xB4`, `0xC8`, `0x96` o `0xD2` según el banco y en los 16 bits bajos la frecuencia (22.050 Hz, o 10.000/44.100 en el relleno). Ese byte alto parece el volumen, sin confirmar. `+0x8C` es la dirección inicial (2), `+0x90` los 16 coeficientes DSP-ADPCM, `+0xB0` ganancia, `+0xB2` escala inicial, y siguen los históricos.

**Id de frase → banco y sector:**

- `0x8003B398(id)` devuelve el banco y `0x8003B530(id)` el índice local (`id − base`). Los rangos están escritos en el código:

| Banco | Base del id | Frases |
|---|---|---|
| 0 | `0x4000` | 995 |
| 1 | `0x4800` | 1619 |
| 2 | `0x5000` | 2400 |
| 3 | `0x6000` | 1902 |
| 4 | `0x6800` | 2765 |
| 5 | `0x7800` | 2741 |
| 6 | `0x8800` | 6186 |
| 7 | `0xA800` | 4661 |
| 8 | `0xC800` | 874 |
| 9 | `0xD000` | 1585 |
| 10 | `0xD800` | 2431 |
| 11 | `0xE800` | 1659 |
| 12 | `0xF000` | 2593 |
| 13 | `0x10000` | 2737 |
| 14 | `0x11000` | 5175 |
| 15 | `0x13000` | 3650 |
| 16 | `0x15000` | 820 |
| 17 | `0x16000` | 3650 |

- `0x8003ACF0(id)` devuelve el sector de la frase: `índice[local] + (k << 16)`. La tabla de sectores de cada banco está en `0x8029C1A0 + banco × 12` (puntero, número de frases), y `k` sale de 32 umbrales por banco en `0x8029C2D8 + banco × 0x80` (24 bits bajos) para bancos de más de 65.536 sectores. Ningún banco del disco llega.
- `0x8003A648` lee la cabecera de la frase en `sector × 0x800` y los datos a partir de ahí. Si la tabla del banco no está cargada, `0x8003AEB8` lee el sector del índice que toca.

**Nombres de jugador:**

- El jugador lleva su voz en `VoiceId` (14 bits en `0x92.2` del registro, ver `docs/roster-2008.md`). En el roster de 2008 va de 2051 a 4789: 1004 voces distintas.
- **Índice local = `VoiceId − 0x800`** en los bancos de nombres. Comprobado en un partido Yankees: la primera frase del banco 17 fue el índice 260 (`VoiceId` 2308, Derek Jeter). Ningún `VoiceId` del roster cae en un hueco del índice (locales `0x5F6`-`0x5F7`, `0x63E`-`0x63F`, `0x9BC`-`0x9BD`) ni fuera de `3..0xE3C`.
- **Bancos con nombres:** 14, 15 y 17 tienen grabado un nombre por `VoiceId` (locales `3..0xE3C`, 3636 nombres; 15 y 17 tienen exactamente 3650 frases). El banco 6 tiene la misma disposición, pero entero es relleno de 9 ms (ninguna frase real).
  - Duraciones de Jeter: banco 14, 396 ms; banco 15, 431 ms; banco 17, 1310 ms.
  - Escuchado (31 de octubre de 2026, Jeter):

| Banco | Quién | Qué dice |
|---|---|---|
| 14 | comentarista principal | el apellido en tono normal ("Jeter") |
| 15 | comentarista principal | el apellido emocionado, subiendo el tono ("¡Jeter!") |
| 17 | comentarista de fondo | el nombre completo ("Derek Jeter") |
- Huecos libres: los locales `0xE3D`-`0xE41` de los bancos 15 y 17 están dentro del rango del código pero no tienen frase real. Para más de 5 nombres nuevos hay que ampliar los rangos de `0x8003B398`/`0x8003B530`: entre `0x13E42` y `0x14FFF` ningún banco responde.
- Los conversores aceptan claves de callnames solo si el local está dentro del índice ampliado del banco destino; sin extensión conservan el resultado original. WAV PCM16 y MP3 (dr_mp3 0.7.4, licencia MIT-0/dominio público) comparten mezcla a mono, remuestreo a 22.050 Hz y límite previo de 5 s.
- **Implementado** (parche `wiicompiled-callnames`, `docs/mods.md`): `VoiceId` 7223-10239 de los mods, con nativos de los rangos, de los cuatro conversores y de los lectores de la lista del editor, comparados con el original (ejecutado en un intérprete PowerPC) para todas las entradas.
- **De `VoiceId` a id de frase** (localizado el 31 de octubre de 2026 con una traza de la pila del guest en el nativo de `0x8003B398`): el objeto del jugador en el partido guarda su **clave** = `0x8000 + VoiceId` en `+0xA4` (`0x8058256C`), y el comentario la pasa por cuatro conversores con rangos escritos en el código:

| Función | Qué devuelve | Para |
|---|---|---|
| `0x80659DE8` | clave + `0x8800` (banco 14, apellido normal); un id del banco 7 + `0x8800` (banco 15); 0 para `0x963F-0x9A31`; cualquier otro, sin cambiar | locutor principal |
| `0x80659C98` | x + `0x2000`: de clave a id del banco 7 (todo relleno), y de id del banco 14 a id del banco 15 (apellido emocionado); 0 fuera de rango | principal, emocionado |
| `0x80659F70` | clave + `0xD800` (banco 17, nombre completo); 0 fuera de rango | comentarista de fondo (`0x807A9390`: `0x807A9AFC` → `0x80659F70`) |
| `0x8065A14C(clave, otro)` | solo lista B: `0x80659DE8(clave) + 0xE3E` (la **cuarta grabación**, banco 14 locales `0xE41-0x1433`; Jeter, 743 ms) u, con `otro`, clave + `0x1231` (banco 6, relleno) | variante |

  - Rangos de clave aceptados: `0x8803-0x8DF5`, `0x8DF8-0x8E3D`, `0x8E40-0x91BB`, `0x91BE-0x963C`, `0x963F-0x9A31`, y los mismos + `0x8800`. Una clave fuera de ellos no tiene nombre: el comentario se lo salta.
  - El emocionado se pide como `0x80659C98(0x80659DE8(clave))` (`0x806F91E8`). El comentario guarda ids de 16 bits y suma `0x10000` al reproducir (`0x119C` → `0x1119C`).
  - Por eso un `VoiceId` nuevo necesita nativos de estas cuatro funciones, y no solo bancos más grandes.

**Lista de nombres del editor (`env_voice_data.pack`, archivo 3081 de `project.bin`):**

- La lee un grupo de funciones del REL en `0x807EDF4C`-`0x807EE354`, con `0x8000BBFC(3081, 0x40000000 | desplazamiento)` (puntero dentro del pack).
- La **clave** de cada nombre es `0x8000 + VoiceId` (= id del banco 6 con el mismo índice local). Las funciones también aceptan la clave + `0x8800` (= id del banco 14).
- Los nombres son de 15 caracteres u16 (30 bytes, `0xFFFF` al final) con la tabla de caracteres del roster.

| Lista | Claves | Nombres | Entradas | Contenido |
|---|---|---|---|---|
| A | `+0x20` | `+0x1E0C` | 1915 (`0x77B`) | apellidos genéricos en mayúsculas, por orden alfabético (`AARDSMA`…`ZUNIGA`); claves `0x8E40`-`0x963C` |
| B | `+0xFEB4` | `+0x10ED0` | 970 (`0x3CA`) | jugadores de MLB (`Jeter`, `K.Jimenez`…), agrupados por la inicial; `0xFEFE` separa las letras; claves `0x8803`-`0x8DF6` |
| C | `+0x10DDC` | `+0x1807C` | 61 (`0x3D`) | leyendas (`VoiceId` 4466-4789) |

- `+0xFE80`: 26 `s16`, la posición en la lista B donde empieza cada letra (-1 = ninguna, la X).
- `0x8065A0D4(clave)` decide si se busca en la lista B (`0x8803`-`0x8DF5`) y `0x8065A110`, si se busca primero en la C (`0x8E40`-`0x91BB`); si no aparece, se busca en la A.
- `0x807EDF4C(clave)` devuelve el nombre; `0x807EE0C8(clave)`, la lista (1 = B o C, 2 = A, 0 = ninguna); `0x807EE2D0(i)`/`0x807EE310(i)`, clave y nombre de la entrada i de la A; `0x807EE240`/`0x807EE288`, lo mismo en la B; `0x807EE280` devuelve 970; `0x807EE200(letra)`, el inicio de la letra.
- El número de entradas de cada lista está escrito en el código (`0x77B`, `0x3CA`, `0x3D`). Para añadir nombres a la lista hay que cambiar esas funciones.
- El mismo jugador puede estar en dos listas: David Aardsma tiene `VoiceId` 2052 (lista B) y además hay un `AARDSMA` genérico en la A (clave `0x91BE`).
- **Ojo:** el banco 14 tiene otras 1523 frases a partir del índice local `0xE41`. Un `VoiceId` nuevo por encima de `0x1640` no puede ir al final del banco 14 sin pisarlas.

**Lo que usa el editor** (comprobado el 31 de octubre de 2026 en Arrange › un equipo › VOICE SETUP › un jugador):

- **Select Type** («Choose a voice from the players used during a game»): rejilla de iniciales (la X, sin nombres, sale en otro color) y después la lista de esa letra con el nombre de la **lista B** («A», «Aardsma», «B.Abreu», «T.Abreu», «Accardo»…). Aardsma tiene la clave `0x8804` = `0x8000` + su `VoiceId` 2052.
- **Search Type**: se teclea el nombre con las letras A-Z, `-` y `.`, y se busca en la **lista A** (mayúsculas).
- Funciones de la interfaz que leen las listas (por quién llaman): lista A `0x807E5494`, `0x807E5A24`, `0x807E5C18`, `0x807E65C0`, `0x807E7480`, `0x807E7614`, `0x807E772C`; lista B `0x807E78B8`, `0x807E84DC`, `0x807E85F0` (número + letras), `0x807E867C`, `0x807E8EC0`, `0x807E974C`, `0x807E97F8`; nombre por clave `0x80581A68`, `0x807E57A8`, `0x807E5890`, `0x807E60A4`, `0x807E8B38`, `0x807EB8B8`, `0x807EBCBC`, `0x807ED7D8`.
- Los tamaños solo están escritos en el lector: `0x77B` en `0x807EDF4C`, `0x807EE0C8` y `0x807EE358` (devuelve el número de la A, llamado desde `0x807E7480`, `0x807E7614` y `0x807E772C`); `0x3CA` en `0x807EDF4C`, `0x807EE0C8` y `0x807EE280`; `0x3D` en `0x807EDF4C` y `0x807EE0C8`. Hay otros `0x3CA` en `0x80754C3C`/`0x80754CB8` que comprueban `+0xF4 − 1` de otro objeto (sin relación comprobada).

**Índices de los bancos en memoria** (leídos en el menú):

- `0x8029C1A0 + banco × 12` = {puntero al índice, número de frases, sector del índice}. Los índices están en el montón de MEM2, seguidos (banco 0 en `0x97D84500` … banco 17 en `0x97DB5500`), cada uno de los bytes del índice redondeados a `0x1000`. El montón de MEM2 tiene unos 125 MB (parche `wiicompiled-mlb-mem2-heap`), así que un índice más grande cabe.
- `0x8029C2D8 + banco × 0x80`: la primera palabra es `0x80000000` y las 31 siguientes, `0xFFFFFFFF`, sin umbrales: con sectores por debajo de `0x10000`, `k` = 0.

Fuentes: desensamblado (`0x80025708`, `0x80032C74`-`0x80032F28`, `0x80659C98`-`0x8065A1C0`, `0x807A9390`, `0x8065A0D4`, `0x807EDF4C`-`0x807EE354`, `0x8003A648`, `0x8003ACF0`, `0x8003AEB8`, `0x8003B220`, `0x8003B398`, `0x8003B530`); lecturas de `voiceN.bin` de un partido de prueba; roster de `game_data.pack`.

## 5. Disco y `project.bin`

- **Disco:** `RL8E54`, título interno `MLB Power Pros`. El FST tiene 28 archivos, sin `.map`, `.sym` ni `.elf`. Los principales:
  - `sys/main.dol`, `files/ovl_main.rel`
  - `files/project.bin` (406.388.736 bytes)
  - `files/sound/*`
  - `files/movie/*.thp` (3 vídeos)
  - `opening.bnr`

**`project.bin`** (todo big-endian; verificado sobre sus 2.424 entradas):

| Offset | Contenido |
|---|---|
| `0x00` | versión = 2 |
| `0x04` | tamaño de sector = `0x800` |
| `0x0C` | huecos de la tabla hash = `0x1211` |
| `0x10` | tabla hash, en `0x40` |
| `0x14` | tabla de registros, en `0x6000` |
| `0x28` | tabla de orden, en `0x26000` |
| `0x2C` | tabla de nombres, en `0x2B000` |
| `0x34` | inicio de los datos, en `0x3D800` (el archivo acaba justo en `0x18390000`) |

- **Registros** de `0x1C` bytes: 0, offset del nombre, tamaño en sectores, alineación (`0x800`), 0, 0, tamaño en bytes.
- **Tabla de orden:** está dividida en **cubos**. Lo confirma el código del juego: montaje `0x80059E7C`, índice `0x8005A334`, búsqueda `0x800599E4`.
  - Las posiciones de los cubos dentro de la tabla de orden están en la tabla de `[0x18]` (`0x5800`); su número, en `[0x20]` (2).
  - Cada cubo es: u32 número de entradas, u32 0 y los pares (número de archivo, sector de inicio relativo a `0x3D800`), ordenados por sector.
  - El disco tiene un cubo vacío en `+0` y otro en `+8` con los 2.423 archivos.
  - `tools/projectbin.py` lee la cabecera de ese cubo, (2423, 0), como un primer par sin nombre. Es inofensivo para listar, extraer y reconstruir.
  - **Añadir archivos exige subir el contador del último cubo.** Sin eso, el juego no encuentra el archivo nuevo y lee desde el sector 0 (comprobado).
- **Tabla de números de archivo** (`0x800`, [`0x0C`] = 4.625 huecos):
  - La casilla i guarda la posición del registro i − 1 en la tabla de registros.
  - El juego la indexa con número + 1, así que el archivo número n es el registro n.
  - El juego pide los archivos por número, nunca por nombre: no hay nombres de archivo en el ejecutable.
- **Nombres:** rutas terminadas en NUL que empiezan por `/`.
- **Tipos:**
  - `.pack`: 2.356 empiezan por `PACKWII ` y 2 por `PACKPS2` (`team_logo.pack`, little-endian). Formato abajo.
  - `.dat`: 60 `PCD`, 2 `TCD` y 1 `SID`, little-endian: comentarios de las cartas de jugador y de equipo, y de la tienda. Empiezan por la etiqueta y un NUL, un `float` 1.0, el número de textos y sus posiciones. El texto va en u16 con una tabla de caracteres propia, aún sin decodificar.
  - `.arc`: 2 archivos U8 de Nintendo (`RFLRes01`, `SpeakerSe`).
- **Montaje:** `0x800431E8` monta `/PROJECT.BIN` (cadena en `0x80155DD0`) llamando a `0x80059E7C`.
- **Gestor de recursos de DVD:** `0x80042C28` solo procesa su cola cuando `DVDGetDriveStatus` dice que la unidad está libre. Al arrancar, el juego lanza `DVDInquiryAsync` y luego consulta el estado.
- **Entradas conocidas:**
  - `/game_data.pack` (roster, [sección 7](#7-roster-game_datapack-y-formato-de-jugador))
  - `/ClaimTheTitle.pack`, `team_logo.pack`
  - `env_title_logo`, `env_mainmenu`, `env_teamnameNN`
  - `PWM_mdl_uniform_MLB_<equipo>_<n>.pack`: uniformes. Cambiar el de CHC por el de NYY pone la gorra "NY" a los Cubs.
- **Para mods:** un `project.bin` reconstruido solo cambia los tamaños de los registros (`+0x08` sectores, `+0x18` bytes) y los sectores de inicio. La cabecera, la tabla hash y los nombres no cambian (`tools/projectbin.py`).

### Formato `PACKWII`

Big-endian, un grafo de objetos con punteros. Verificado sobre las 2.356 entradas.

- **Cabecera:** `"PACKWII "`, u32 0, u32 número de entradas (`+0x0C`), puntero a la tabla (`+0x10`), u32 `0x20` (tamaño de la cabecera).
- **Puntero:** `0x40000000 | posición en el archivo` (base 0).
- **Tabla:** entradas de 12 bytes {u32 0, u32 id, puntero}. Solo 19 packs la tienen; el resto llega a sus objetos desde una estructura raíz en `+0x20`.
- **Etiquetas en `+0x20`:**
  - `1MPP`: movimientos de lanzador (263 packs).
  - `1MBP`: movimientos de bateador (249).
  - `PJ7M`: modelos (8).
  - Otras: `1HMP`, `1UAP`, `1LMP`, `pM_U`.
  - 1.822 no tienen etiqueta: interfaces `env_*` (`pM2`), modelos, estadios, temporadas.
- **`SURF`:** capa 2D de las interfaces. Tamaño `0x2C`, nombre, escala 100/100 y punteros.

**Texturas** (comprobadas decodificándolas; `tools/packwii.py`):

| Tipo | Cabecera |
|---|---|
| Modelo | u16 **alto**, u16 **ancho**, u8 tipo (`0x80` RGBA8, `0x81` RGB5A3, `0x82` C8, `0x84` C4), `+0x08` puntero a los píxeles, cuatro palabras `0x82000000`. En C4/C8 la cabecera de paleta va en `+0x24`. |
| Interfaz | u16 **alto**, u16 **ancho**, u32 formato GX, `+0x08` píxeles, `+0x14` 1, `+0x18` 1, `+0x24` u16 entradas de paleta, `+0x28` u32 formato de paleta (2 = RGB5A3), `+0x2C` puntero a la paleta (0 si está en otro sitio). |
| Paleta | u16 entradas (16 o 256), u16 0, u8 `0x81`, u8 0, u16 `0x6000`, `+0x08` puntero a los colores RGB5A3. |

- **Conjuntos de texturas:** {u32 n, → n texturas, u32 m, → m paletas}. Hay una paleta para todas o una por textura.
- **Píxeles:** en el orden por bloques de GX (C4 8×8, C8 8×4, RGB5A3 y RGBA8 4×4; RGBA8 guarda AR y GB en dos mitades de 32 bytes por bloque).
- **Cobertura:** 11.292 texturas en 1.637 packs; 10.769 de las 11.200 con paleta quedan emparejadas.
  - Por puntero: cabecera de interfaz, conjuntos de texturas, modelo con paleta en `+0x24`.
  - Por posición: los colores de la paleta van justo después de los píxeles. La cabecera de paleta que hay justo antes de una textura es la de la textura anterior, no la suya.
  - Las demás reciben la paleta de otro pack.
- **Comprobado contra el juego** (14 de octubre de 2026, volcado de texturas del runtime hasta el menú principal):
  - El hash XXH64 de los píxeles calculado desde el pack coincide con el del juego: el juego usa los bytes del pack tal cual. Con la orientación corregida (abajo), Texture Studio calcula el nombre exacto de 37 de los 39 volcados que vienen de packs.
  - De 38 texturas del pack vistas con paleta, 36 tienen la misma paleta que la emparejada aquí. Las otras dos: una paleta suelta de `env_common.pack` sin puntero conocido, y `env_mainmenu.pack` `0x163A0`, que el juego dibuja con una paleta distinta de la que apunta su cabecera (cambio de paleta en ejecución).
  - El resto del volcado no viene de packs: fotogramas de vídeo THP (I8 de 512×448 y 256×224) y unas pocas texturas de tamaño no potencia de dos (texto generado en ejecución, por confirmar).
- **Atlas de etiquetas del menú principal:** `env_mainmenu.pack` `0x2A920` (512×512, C8) tiene las 12 etiquetas en sus colores; la mitad superior es la normal y la inferior la seleccionada. Un recuadro pintado sobre «Exhibition» se ve en el juego.
- **Al importar** `packwii.py` deja fija la paleta de las texturas emparejadas por posición y conserva el índice exacto de los píxeles no editados, porque el juego puede dibujar una textura con otra paleta.
- **Alto antes que ancho** (14 de octubre de 2026): las cabeceras de textura guardan primero el alto y luego el ancho.
  - Los 19 volcados no cuadrados del menú tienen las dimensiones al revés de lo que se leía (por ejemplo `env_mainmenu.pack` `0x12140`: el juego la usa como 256×64).
  - Medido además por suavidad de la imagen en 1.600 texturas no cuadradas de packs: 1.585 se ven bien leyendo alto y ancho, también las de modelo.
  - Era la causa de las texturas «rayadas» de `env_mainmenu.pack` (`0x12140`, `0x9B6E0`, `0xBB940`): ahora se decodifican bien (`0x9B6E0` es el arte del menú del Wii Remote).

**Funciones DVD:**

| Función | Dirección |
|---|---|
| `DVDInit` | `0x800A9F7C` |
| `DVDOpen` | `0x800A9764` |
| `DVDClose` | `0x800A9A10` |
| `DVDReadPrio` | `0x800A9CDC` |
| `DVDLowInquiry` | `0x800B0F40` |
| `DVDLowRead` | `0x800B1840` |
| `DVDLowSeek` | `0x800B19F0` |

- Respuesta de unidad comercial que espera el juego: `+0` = `0x00000002`, `+4` = `0x20060526`, `+8` = `0x41000000`.

Fuentes: `docs/phase0-report.md`, `docs/mods.md`, `tools/projectbin.py`, `tools/packwii.py`, `wiicompiled-dvd-low-completion.patch`.

## 6. Estadios: modelos `PJ7M` y tabla `tbl`

Cada estadio son dos entradas de `project.bin`:
- `stadium_<código>.pack`: los gráficos. Entre 50 y 100 modelos `PJ7M` y sus texturas, unos 1,1 MB.
- `stadium_<código>tbl.pack`: la colocación de cada modelo y la malla de colisión.

Los códigos son los de los equipos (`col` = Coors Field, `nyy` = Yankee Stadium…), más `org01`–`org06`, `ml01`, `bullpen`, `bullpen2` y `season`. Hay además `stadium_sky_*` (cielos, sin tabla), `stadium_common`, `stadium_hanabi` y `stadium_debug`.

Verificado (14 de octubre de 2026):
- `tools/stadium_re.py check` recorre los 47 packs de estadio y cumplen las invariantes de abajo.
- Cuatro cambios en una copia de Coors Field, cargada como mod en un partido, se ven en el juego (ver «Comprobado en el juego»).

### Modelo `PJ7M`

Big-endian, punteros `0x40000000 | posición`.

| Estructura | Contenido |
|---|---|
| Cabecera (`0x28`) | `'PJ7M'`, u32 `0x28`, → nombre (va justo antes), → raíz, 0, 0, u32 texturas, u32 posiciones (suma de todas las mallas), u32 triángulos, 0 |
| Raíz | u32 9, → escena, → tabla de texturas, → tabla de paletas, ceros, `+0x40` → `"_Wmodel_<nombre>"` |
| Escena | {1, → nodo}, {1, → ?}, {n, → texmaps}, {n, → materiales}, u32 `0x37` |
| Nodo (`0x0C`) | u16 número de mallas, u16 0, → lista de mallas, → nombre del nodo de Maya (`pPlane650`…) |
| Lista de mallas | entradas de 8 bytes: u16 material, u16 1, → malla |
| Malla (`0x1C`) | u32 0, u32 tamaño de la display list, → display list, → POS, → NRM, → CLR0, → TEX0 |
| Material (`0x34`) | u16 3, u16 primer texmap (`0xFFFF` sin textura), 3 colores RGBA8, `+0x1C` 8 ranuras u16 de texmap (`0xFFFF` = libre; siempre se usa una) |
| Texmap (`0x4C`) | u16 índice de textura, `+0x0C` u16 ancho − 1 y alto − 1, `+0x1C` u16 y `+0x1E` u16 cuántas veces se repite la textura en U y en V; los bytes `+2..+0x0C` son iguales en las 11.281 de todos los estadios |
| Tablas de texturas y paletas | entradas de 8 bytes {→ cabecera, 0}, en paralelo. Las cabeceras son las de textura de modelo de la tabla de texturas de arriba. Sin paleta, el puntero es 0. |

- **Vértices:** sin cuantizar.
  - POS y NRM en f32 xyz, CLR0 en RGBA8, TEX0 en f32 uv.
  - Las UV llegan hasta 32: las texturas se repiten.
  - **Repeticiones del texmap** (`+0x1C` U, `+0x1E` V): en las mallas de los 43 packs de estadio, siempre `≥` el mayor `|u|` y `|v|` de las mallas que lo usan (normalmente su redondeo hacia arriba; hasta 280). Con 1 el juego no repite la textura en esa dirección y estira el borde: color plano con 1/1, rayas con 1 en una sola dirección. Visto el 18 de octubre de 2026 en el visor con el Polo Grounds sobre AT&T Park (UV de SketchUp de hasta ±1.600, plantillas 1/1 y 1/2): gradas grises y torres a rayas; con los campos bien puestos, igual que en Blender.
  - Cada array mide lo que pide el índice más alto de su display list; no hay campo de tamaño.
  - Unas pocas normales valen (0, 0, 0).
- **Display lists:**
  - Alineadas a 32 bytes y rellenas con NOP.
  - Solo usan `0x98` (strip, 182.126) y `0x90` (triángulos, 3.647), siempre con VAT 0.
  - Cada vértice ocupa 9 bytes: u8 índice de matriz (`PNMTXIDX`: 0, o 3/6/9/12 solo en cielos y `common`) y u16 de POS, NRM, CLR0 y TEX0.
- **Triángulos de la cabecera:** cuentan n − 2 por strip, degenerados incluidos (450 de 450 modelos comprobados).
- **Sentido de los triángulos:** horario visto de frente (como GX). La normal geométrica es opuesta a la guardada en 11.093 de los 11.109 triángulos de Coors Field.
- **Unidades:** decímetros. Y hacia arriba, el plato en el origen, −Z hacia el center field y +X hacia el right field.
  - La goma del lanzador mide 6 (61 cm) y está a z ≈ −190.
- **El campo es fijo; el estadio se adapta a él** (14 de octubre de 2026):
  - en la colisión de todos los estadios salvo Toronto, el montículo (superficie 8) tiene el centro a 18,51 m del plato y 5,64 m de diámetro;
  - el estadio no tiene ningún dato con la posición de las bases, la caja de bateo o la defensa: sus gráficos solo las dibujan;
  - por eso un modelo propio tiene que ponerse en ese marco (plato en el origen, bases a 90 pies), para que lo dibujado coincida con donde el juego pone a los jugadores;
  - sin comprobar: de dónde saca la defensa la distancia a las vallas, si de la colisión o de datos del estadio base.
  - La valla del left field está a unos 1.085 (108 m).
- **Texturas:** C4, C8, RGB5A3 y RGBA8.
  - Se comparten entre modelos del mismo pack; Coors Field tiene 115.
  - Las piezas `*_ALP_*` llevan texturas con alfa: manchas sobre el césped, tierra y luces.
- **Sin transformación en el modelo:** casi todo está en coordenadas del mundo. Las piezas repetidas (banderas, fuentes) están en coordenadas locales y se colocan con la tabla.
- **Nombres de pieza:** `DP_ground`, `DP_MIP_turf`, `DP_stand_L1`…`R3`, `DP_fence_L/R`, `DP_score`, `DP_auroravision`, `DP_Audience*`, `DP_FLG_flagNN`, `DP_*_lumine_*`, `DP_EVC_NOUPCAM_outside_*`…

### Tabla `tbl`

- **Raíz:** es el último objeto del archivo: u32 número de modelos y 11 punteros. Se encuentra buscando desde el final el número seguido del puntero a `0x20`.
- **Punteros de la raíz, por orden:**
  1. colocaciones;
  2. árbol A: nodos de plano que reparten las colocaciones (ver «Árboles A y B»);
  3. listas u16 del árbol A (índices de colocación);
  4. árbol B: nodos de plano que reparten los triángulos de colisión;
  5. listas u16 del árbol B (índices de triángulo);
  6. vértices de colisión;
  7. cabecera de colisión;
  8. registros de posición más dirección (`0x18` bytes, sin identificar; van justo detrás de los vértices de colisión);
  9. dos pares {→, 7} sin identificar;
  10. lista de texturas del pack de gráficos;
  11. sin identificar.
- **Colocación** (`0x54` bytes, una por modelo): → cabecera `PJ7M` en el pack de gráficos, traslación xyz, rotación xyz en radianes, escala xyz, caja (mín. y máx.), esfera (centro y radio), u32 flags.
  - Solo 12 de las 2.925 colocaciones de todos los estadios giran en X o Z. El orden de los ejes no está comprobado; el importador usa XYZ.
- **Colisión:** u16 número de triángulos, u16 número de vértices, u32 0; luego triángulos de cuatro u16 (a, b, c, superficie) y vértices f32 xyz.
  - Coors Field tiene 2.922 triángulos y 2.133 vértices.
  - **Sentido:** la normal (b − a) × (c − a) apunta al lado que golpea la pelota. Todos los suelos (5, 6, 8) miran hacia arriba y casi todas las paredes (0, 1, 2, 9, 15) hacia el plato. En las gradas (11) hay de los dos sentidos.

### Árboles A y B

14 de octubre de 2026; `tools/stadium_re.py check` los comprueba en los 47 packs.
- **Nodo de `0x1C` bytes**, en preorden y con el nodo 0 como raíz:

| Offset | Contenido |
|---|---|
| `+0x00` | plano: nx, ny, nz, d (f32) |
| `+0x10` / `+0x12` | u16 hijo del lado H / del lado L (0 = el lado es una hoja) |
| `+0x14` / `+0x16` | u16 inicio de la lista del lado H / L |
| `+0x18` / `+0x19` | u8 número de entradas de la lista del lado H / L |
| `+0x1A` | u16 0 |

- **Lado H:** lo que llega a n·p + d < 0. **Lado L:** lo que llega a n·p + d > 0. Lo que cruza el plano está en los dos.
  - En los 47 packs, cada triángulo (por sus vértices) y cada colocación (por su caja y su esfera) está en el lado correcto de todos los planos por encima.
  - Desde la raíz se llega a todos los triángulos y a todas las colocaciones.
- **Árbol A:** reparte las colocaciones por su caja. En AT&T Park, Coors Field y Yankee Stadium usa planos diagonales; en todos los packs tiene como mucho 32 por hoja. El juego lo usa para **recortar por cámara**: ver «Escribir packs desde cero».
- **Árbol B:** reparte los triángulos de colisión. Usa planos alineados con los ejes, profundidad ≤ 13, hojas de 11 a 15 triángulos de media y como mucho 111.
- **Recorrido:** `0x80C860E4` y `0x80C862EC` son recursivas (índice × 28). Llaman a `0x80CCB438` con el plano para decidir qué lados visitan. En cada hoja ponen a 1 `banderas[índice]` en un array de un byte por elemento: no hay un búfer de tamaño fijo.
  - **Leen el número de la hoja con signo** (`lbz` + `extsb`): una hoja con más de 127 entradas no se recorre.
  - Las dos reciben un volumen de 8 esquinas (`+0x90`, cada `0x10`); `0x80CCB438` devuelve 1 si todas dan n·p + d > 0, −1 si ninguna, y 0 si cruza. `0x80C86068` vacía las banderas (a `0xFF`) y llama a una u otra según un byte de `bss`. En un partido, todos sus recorridos fueron del árbol A (13 de noviembre de 2026).
  - **La pelota usa un tercer recorrido**, `0x80C700A4` (`fn_1_6FAA50`): un segmento (dos puntos) contra el árbol B. Lado L si los dos extremos dan ≥ 0, lado H si los dos dan ≤ 0, y si no, los dos. Estado: `+8` nodos, `+0xC` lista, `+0x18` banderas.
  - **Límite de la lista:** el inicio es u16, así que una lista acaba en 65.535 + 127 entradas. Un triángulo que cruza un plano va en las dos ramas: 60.000 triángulos de un parque de OOTP piden 131.081 entradas. Hojas más grandes (90.400) o solapar las listas de hojas vecinas (78.757) no bastan. Un plano NaN tampoco fuerza «los dos lados»: `ble` salta cuando la comparación no está ordenada.
  - **En el recomp** (parche `wiicompiled-stadium-limits`, `hle/mlb/collision_tree.cpp`), los tres recorridos son nativos y leen `+0x1A` (H) y `+0x1B` (L) como byte alto del inicio. Ese u16 vale 0 en los 47 estadios del juego, así que con ellos se recorre igual. Comprobado en un partido con la lista del árbol B desplazada 70.000 entradas (todas las hojas por encima de 65.535): 425.231 marcas desde esas hojas y juego normal, a 60 FPS. `WIICOMPILED_DEBUG_COLLTREE=1` imprime los contadores.

### Escribir la colisión

14 de octubre de 2026, `tools/blender/powerpros_stadium/tbl_write.py`.
- **Sitio de los datos:** la colisión, los vértices y los dos árboles nuevos van detrás de la raíz, y se repuntan sus campos. La raíz no se mueve: la tabla de estadios del juego apunta a ella, y el runtime la sigue encontrando al buscar desde el final.
- **Construcción de los árboles:** planos alineados con los ejes y, en cada nodo, el corte que mejor reparte sin duplicar mucho; hojas de como mucho 127.
  - Con los triángulos de Coors Field sale un árbol de 240 nodos y 6.450 entradas; el del juego tiene 1.086 nodos y 13.047 entradas.
- El exportador de Blender rehace el árbol A cuando una pieza cambia de caja, y escribe la colisión cuando se edita su malla.
- **Comprobado fuera del juego:** ida y vuelta en Blender (`tools/blender/test_export.py`) y las mismas comprobaciones que los packs del juego.
- **Comprobado en el juego** (14 de octubre de 2026): estadio nuevo «Polo Grounds», hecho con un modelo de SketchUp convertido con el complemento, con base AT&T Park, 7,8 MB de gráficos y colisión generada de 7.116 triángulos.
  - El partido del benchmark carga y se juega a 60 FPS.
  - El plato, la caja de bateo, las bases y el montículo del modelo coinciden con los jugadores.
  - Un rodado recorre el campo nuevo con normalidad, y no faltan caras ni se ven las traseras.
  - Comprobado por el usuario (15 de octubre): los batazos chocan con las vallas y los home runs cuentan. Pero la colisión generada no seguía al modelo visible en todas partes: en algunos sitios la bola debía caer en las gradas que se ven y en cambio rebotaba contra una pared que no se ve. Lo que ve el jugador no siempre es con lo que choca el juego; el generador de colisión necesita trabajo.
  - Hay 3 triángulos degenerados o repetidos.
- **IDs de superficie** (por geometría en Coors Field y Yankee Stadium; su efecto en el juego está sin comprobar):

| ID | Geometría | Probable |
|---|---|---|
| 0, 1, 2 | paredes verticales de 70 m, alrededor del campo | límites invisibles |
| 5 | suelo a altura 0, del plato al fondo | césped |
| 6, 7 | suelo a altura 0 | tierra y pista de aviso |
| 8 | 25 m² a 16–21 m del plato, apenas elevado | montículo |
| 9 | paredes bajas (hasta 4 m) | vallas y muros del campo |
| 11 | lo más numeroso, de 40 a 170 m del plato, hasta 34 m de alto | gradas |
| 13 | superficies horizontales elevadas | gradas y techos |
| 14 | verticales a unos 108 m, hasta 25 m de alto | postes de foul |
| 15 | pared a 15–16 m (Coors) o 25 m (Yankee) del plato | backstop |
| 17, 18 | pocas caras | sin identificar (18 en Coors: plano a 138 m, ¿la fuente?) |

**Comprobado en el juego** (14 de octubre de 2026): una copia modificada de `stadium_col.pack` y `stadium_coltbl.pack` en `project/` de un mod, en un partido del benchmark en Coors Field.
- Subir 15 m las posiciones de `DP_stand_C` sube las gradas centrales.
- Poner azul el color de vértice de `DP_ground` vuelve azul la tierra del infield.
- Pasar a rojo el segundo color del material de `DP_MIP_turf` no cambia nada: el estadio se dibuja sin la luz de los materiales.
- Cambiar la traslación de las colocaciones de `DP_FLG_*` pone las banderas en fila sobre el césped del center field. El juego usa la tabla, aunque la caja y la esfera de la colocación sigan en el sitio viejo.
- Las banderas (`0x500`) son tela que el juego anima desde la colocación, no desde la malla de la pieza: con la pieza vacía siguen ondeando en su sitio. Se dibujan sin prueba de profundidad: bajadas 100 m bajo el campo se veían a través del suelo. Con la escala de la colocación a `1e-4` desaparecen (18 de octubre de 2026).
- **Pack de menú por estadio:** `env_stadium_menuNN.pack`, con NN el número del estadio (orden de `kStadiumCodes`, Coors Field = 27). Dos texturas C8 con paleta propia de 256 colores: la foto (512 × 256, píxeles en `0x60`) y «Home of…» (512 × 64). Un pack con el mismo tamaño y las dos texturas recodificadas funciona como menú de un estadio nuevo.

### Escribir estadios

Comprobado en partidos de Coors Field, 14 de octubre de 2026.
- **Datos nuevos al final del pack:** los acepta, con punteros nuevos (`0x40000000 | posición`). Una malla repuntada a una display list nueva de triángulos sueltos (`0x90`) en vez de strips, y a arrays nuevos, se dibuja bien. No hay tabla de reubicación que actualizar.
- **Tamaño:** un `stadium_col.pack` de 9,5 MB y uno de 21 MB cargan y el partido se juega. Uno de 31,5 MB o de 43 MB se queda en «Preparando partido»: no cabe en el montón de MEM2 (sección 1). Con el montón ampliado (parche `wiicompiled-mlb-mem2-heap`), uno de 32 MB y uno de 80 MB cargan y el partido se juega; con 96 MB el pack se lee, pero el partido no empieza.
- **Tablas de texturas y paletas:** acaban con una entrada de 8 bytes a cero, en los 82 modelos de Coors Field. El juego las recorre hasta esa entrada: al copiarlas a otro sitio sin ella, las texturas con paleta del modelo salen blancas. Ampliar el array de texmaps o el de materiales (que usan su contador de la escena) funciona. **Límite de texmaps por pieza:** ninguna pieza de los 47 packs pasa de 30. Cada material lleva en `+0` (s16) un índice que `0x800613BC` pasa a `0x800537B4`, que lo usa en una tabla de ranuras de `0x78` bytes; con 82 texmaps en una pieza (un modelo descargado convertido, 18 de octubre de 2026) los índices se salían: `GXLoadTexObj: invalid tex map id`, objetos TLUT corruptos, vallas sin dibujar y lecturas fuera de memoria desde `0x8069CF38` hasta cerrar el juego. Repartidas en piezas de 30 como mucho, el partido va bien. **La tabla tiene 64 ranuras** (13 de noviembre de 2026): `0x80053174` la vacía (`memset` de `0x1E00` = 64 × `0x78`) y `0x8005326C` copia en ella la tabla de texturas del modelo hasta su entrada a cero, sin comprobar cuántas caben. El índice que usa `0x800613BC` es el de la textura del texmap (`+0`). Una pieza con 60 texturas distintas se ve entera en un partido, sin errores de `GXLoadTexObj`. El complemento ya admite 64 por pieza.
- **No hay límite de mallas por pieza en el juego:** el dibujo de modelos (`0x8000CD0C`) recorre nodos y mallas con contadores s16. Las piezas de muchas mallas que salían incompletas (181 y 353 mallas en un parque de OOTP) eran del recomp. Con el búfer de vértices de Aurora de 3 MB por lote, una pieza de 426 mallas (125.000 triángulos) lo llenaba: 1.478 divisiones de lote por partido, y en cada frame faltaban trozos distintos. Con 16 MB de vértices, 4 MB de índices y 16 MB de almacenamiento (parche `wiicompiled-stadium-limits`), sale entera: 0 divisiones, 701 dibujos, 60 FPS. Uso medido: 7,7 MB de vértices, 1,9 MB de índices, 5,1 MB de almacenamiento. Sin encontrar: por qué la división del lote pierde dibujos.
- **Lista de texturas del `tbl`:** entradas {→ textura, → paleta, u32, u32}. Los dos u32 (`0xAC800`, `0xB2540`…) parecen direcciones de TMEM: texturas precargadas. Sin comprobar.

### Meter un modelo externo

Polo Grounds de SketchUp, 14 y 15 de octubre de 2026; partidos del benchmark.
- **Tamaños de los estadios del juego**, en los 47 packs:
  - como mucho 24.768 bytes de display list, 573 vértices por llamada de dibujo, 1.303 posiciones por malla y 29 mallas por modelo;
  - texturas de 32 a 256 píxeles, casi todas de un solo nivel (las piezas `MIP`, como el césped, usan también niveles más pequeños: ver «Inventario de campos…»): 8.135 CI4, 3.130 CI8, 77 RGBA8 y 33 RGB5A3 (`tools/stadium_re.py stats`). El recomp les genera mipmaps al cargarlas (parche `wiicompiled-auto-mipmaps`).
  El exportador trocea las mallas a 600 triángulos, 1.300 posiciones y 570 vértices por llamada, y reduce las texturas nuevas a 256 píxeles. Sin trocear, lo que faltaba en pantalla se explicó luego por las superficies pegadas, no por el tamaño: el troceado es por prudencia.
- **Profundidad:** superficies paralelas a 0–2 cm (ventanas sobre una pared, una textura de asientos sobre la grada, las dos caras de una pared) parpadean o se tapan a 100–150 m; en Blender se ven bien. Separarlas o dejar una sola cara lo arregla. El recomp dibuja con profundidad `Depth32Float` y Z invertida (aurora, `UseReversedZ`), mucho más precisa que la de 24 bits del Wii: el parpadeo de las caras a 0 cm es inevitable, pero a 2 cm no debería darse. Sin comprobar con una prueba aislada.
- **Caras traseras:** el modelo, con las dos caras de cada pared en el mismo sitio, mostraba la de atrás tapando la buena. Con una sola cara mirando al campo se ve bien. No está comprobado si el juego descarta caras traseras en los estadios.
- **Texturas grandes** (512 px o más) a 100 m se ven ruidosas: casi ninguna textura de estadio trae mipmaps (solo las de las piezas `MIP`).
- **`0x80047874`** no dibuja modelos. Pone `GXSetZMode(1, GX_ALWAYS, …)`, cambia la escritura de color y alfa y dibuja un cuadrado: es un borrado de pantalla.
- **Público del estadio:**
  - `DP_AudienceF_*` son caras casi horizontales sobre las gradas (normal z ≈ 0,95), con texturas de 128 × 64 que se repiten cada 6 m de ancho y 4 m de alto;
  - `DP_AudienceS_*` son carteles verticales que se repiten cada 6 × 3 m;
  - las gradas usan una textura de asientos de 128 × 128 cada 25 m.
  - Caras nuevas en esas piezas, con sus materiales, se ven en Blender, pero en el partido de prueba no aparecieron. Sin resolver.
- **Una textura con paleta de otra pieza:** reutilizarla en una pieza distinta (tablas de textura y paleta ampliadas) la dibujó negra. Convertida a RGB5A3 se ve.
- **Orden de las piezas:** reconstruir el árbol A como una sola hoja en el orden de la tabla no cambió nada visible.

### Inventario de campos para escribir packs desde cero

18 de octubre de 2026; recorrido de los 43 packs gráficos y 40 tablas por campo de 2 o 4 bytes.
- **Modelo `PJ7M`:** todo lo que varía es puntero, contador o tamaño, que se calcula al escribir, salvo:
  - la segunda lista de la escena `{1, → ?}`: apunta a un puntero a la palabra `0x01000000`, igual en los 2.925 modelos de estadio con tabla (lo que se leía detrás eran ceros de relleno y el comienzo de una display list). Solo un modelo de `stadium_common` lleva otra palabra y campos en `+0x10..+0x3C` de la raíz;
  - el material: `+0x00` vale 3 (11.239) o 4 (6); los tres colores RGBA8 de `+0x04` casi siempre son `000000FF`, `CCCCCCFF`/`FFFFFFFF` y `000000FF` (sin efecto visible comprobado); `+0x32` vale 1 (7.567) o 0 (3.678), sin descifrar;
  - el texmap: además del índice, el tamaño y las repeticiones, todo constante;
  - la cabecera de textura: `+0x06` vale `0x2000` en C4, `0x0000` en C8/RGBA8 y `0x6000` en RGB5A3;
  - la pantalla grande (`DP_auroravision`) usa una textura RGB5A3 de 8 × 8 con una cabecera de paleta «hueco»: 0xFFFF entradas, formato `0x4000` y sin colores (puntero 0); parece el sitio donde el juego pone la imagen de la pantalla;
  - texturas sin usar: varios packs traen cabeceras de textura (con su paleta en `+0x24`) a las que no apunta nada, ni los modelos ni la tabla;
  - detrás de los píxeles de algunas texturas van sus **mipmaps**: en la textura C4 de 32 × 64 de Arizona, los niveles de 16 × 32 y 8 × 16. La tabla de texturas del modelo dice qué nivel usa cada entrada: el segundo u32 de cada entrada {→ cabecera, nivel} vale 0, 1 o 2 (176 entradas no son 0). Las piezas `MIP` repiten la misma textura con los niveles 2, 1 y 0 (`DP_ALP_MIP_line` en Arizona);
  - el texmap tiene su propio tamaño (`+0x0C`): en 129 texmaps no es el de su textura. En las piezas de público, una textura de 8 × 8 va declarada de 128 × 64: parece que el juego la cambia en marcha por los fotogramas del público.
- **El código del juego no busca piezas por nombre:** ni `main.dol` ni `ovl_main.rel` contienen `DP_`, `Audience`, `FLG` o `auroravision`. El papel de cada pieza lo dan los **flags de colocación**.
- **Flags de colocación según la pieza** (por los nombres de los modelos que los llevan; hipótesis por comprobar en el juego):
  - **byte `0x0000FF00`, tipo de pieza:** `0x01` marcador, `0x02` pantalla (`auroravision`), `0x04` montículo y líneas (`BCL`), `0x05` banderas (sin prueba de profundidad), `0x06` sombras, `0x08` luces (`lumine`), `0x09` focos encendidos, `0x0A` parasoles de focos, `0x11` vallas, `0x12` red de detrás del plato, `0x15` público C, `0x16` público F (tumbado), `0x17` público S (vertical), `0x18` fuentes, `0x19` césped `MIP`, `0x1A` césped con alfa; `0x00` gradas y resto;
  - **byte `0x00FF0000`, cómo se dibuja:** `0x06` con alfa (`ALP`), `0x0A`/`0x0F` aditivo (`ADD`), `0x81`/`0x87`/`0x90`/`0x93` suelo, `0x20` `LOF`;
  - **bits altos:** `0x40000000` gradas altas detrás del plato (`2F`), `0x20000000` `EVC`, `0x80000000` `NOUPCAM`; `0x04000000`/`0x08000000` acompañan al suelo y al césped.
- **Bloques de la tabla sin descifrar** (Coors Field):
  - `unk_20`: grupos de `0x20` bytes {→ lista de puntos, u32 n, caja mín. xyz, máx. xyz} terminados por un grupo a ceros; cada punto son `0x18` bytes {posición xyz, rotación xyz}. Coors Field tiene 4 grupos (32, 50, 50 y 25 puntos) a unos 50 m de altura y Yankee Stadium 2 (150 y 144); Arizona, `bullpen`, `bullpen2` y `season`, ninguno. Por la cantidad y la rotación, parece público colocado en 3D;
  - `unk_24`: dos pares {→ lista, u32 n} de registros de `0x1C` bytes {posición xyz, escala xyz = 1, ángulo}; en Coors, 7 por lista, a 24 m a cada lado del plato y 0,64 m bajo el suelo: parecen los asientos de los banquillos. `bullpen`, `bullpen2` y `season` tienen un solo par {0, 0} y la raíz justo detrás;
    - cada estadio trae los suyos (13 de noviembre de 2026): la lista 0 en el lado de primera (+X) y la 1 en el de tercera, en fila desde la altura del plato hacia el jardín, cada uno con su propio ángulo. Coors Field de 24 a 33 m del plato a 0,64 m bajo el suelo; Yankee Stadium de 28 a 35 m a 0,94 m; Arizona de 27 a 37 m a 0,51 m; Fenway solo 6 por lado, de 33 a 42 m y con escala 0,85. Por eso parecen sitios de personas (jugadores en la banca), no del banco;
    - sin comprobar en el juego qué los usa; la animación de un jugador que sale de la banca (por ejemplo tras una lesión) sería la candidata;
    - buscado sin éxito (13 de noviembre de 2026): en el desensamblado, ninguna función lee registros de `0x1C` con floats en `+0`/`+8` y `+0x18` desde la tabla (las que lo hacen leen tablas fijas de cámaras, `fn_1_7505AC`…`fn_1_750858`). En el benchmark (Coors Field) la tabla queda en MEM1 con la lista de primera en `0x81223C40` y el `n` del primer par en `0x81223DCC`. Un watchpoint de lectura por registros de depuración (`Dr7` RW = 11) cierra el juego al armarse, aunque se arme 30 s después de la carga, así que esa vía no sirve con el runtime actual;
    - los estadios desde cero del complemento de Blender los escribían vacíos hasta el 13 de noviembre de 2026; ahora (`scratch.bench_spots`) llevan los del estadio base, con su separación y sus ángulos, trasladados y girados a las bancas de referencia (o a las del generador de campo), a la altura de su suelo. Comprobado: un estadio así carga y juega 90 s en el benchmark;
  - `textures` (puntero 10): entradas de `0x10` bytes {→ cabecera de textura, → paleta, u32, u32}, con los dos u32 como direcciones de TMEM (texturas precargadas);
  - `unk_2c`: {u32 n, n × u32 orden} (siempre 8 y 0 a 7) seguido de la lista de texturas, que acaba con una entrada {0, 0, u32, 0}; ese u32 va de `0x692800` a `0x703280` según el estadio (sin descifrar). En `bullpen`, algunas entradas no apuntan a ninguna textura.

### Escribir packs desde cero

18 de octubre de 2026; `tools/blender/powerpros_stadium/stadium_model.py`, `stadium_read.py` y `stadium_write.py`.
- **Descripción:** un estadio como datos (texturas, paletas, modelos, colocaciones, colisión, árbol A y los bloques de la tabla), con índices en lugar de posiciones. El lector la saca de los dos packs del juego; el escritor escribe los dos packs desde búferes vacíos, sin leer ningún pack.
- **Comprobado fuera del juego** (`tools/test_stadium_writer.py`, 45 s):
  - el lector cubre todos los bytes distintos de cero de los 40 estadios con tabla;
  - cada estructura escrita es igual byte a byte a la del juego, puestos a cero sus punteros (salvo el árbol B, que se reconstruye);
  - leer, escribir y volver a leer da lo mismo en los 40, y lo escrito pasa `stadium_re.py check`;
  - una descripción pasada a listas, números y texto hexadecimal escribe los mismos bytes: el escritor no usa nada más.
- **Comprobado en el juego:**
  - un **estadio mínimo inventado** (`tools/stadium_minimal.py`: suelo a cuadros, valla, grada y colisión, sin leer nada del juego, con los bloques de la tabla vacíos) se ve en el visor a los 7,6 s y se juega un partido de 2 minutos en él, a 60 FPS y sin accesos fuera de memoria;
  - **Coors Field, AT&T Park y Yankee Stadium reconstruidos** (`tools/stadium_rebuild.py`, como estadios nuevos) se ven en el visor igual que sus originales, cargados por la misma vía, desde la vista del bateador y dos cámaras libres: diferencia media por píxel de 0 a 0,003 sobre 255. Un partido de 2 minutos con cada uno, sin accesos fuera de memoria.
- **El árbol A recorta por cámara:** reconstruido como una sola hoja (como hace el exportador del complemento), Coors Field visto desde fuera dibujaba las gradas detrás del plato y otras piezas que el original no dibuja desde ahí; desde la vista del bateador no cambiaba nada. El juego recorre ese árbol con la posición de la cámara y descarta las colocaciones de los lados que no visita (`0x80CCB438` decide los lados). Por eso la descripción conserva el árbol A del juego.
- **Pendiente** (fase 2): qué hace cada flag de colocación, los bloques `unk_20` y `unk_24`, las texturas precargadas, los campos del material y cómo construir un árbol A propio que recorte bien.

### Qué hacen los campos, probado en el visor

Fase 2, 18 de octubre de 2026. Método: Coors Field reconstruido con el escritor, con un solo dato cambiado, comparado en el visor con el reconstruido sin cambios desde las mismas cámaras (`exp.py` del agente, capturas a los 17 y 19 s para ver lo que se anima).
- **Flags de colocación, byte `+0x52` (tipo de pieza).** El código lo lee en `0x80C600C8`, que trata aparte el 17 (vallas) y el 18 (red de detrás del plato). Quitando el tipo (a 0):
  - `0x16` y `0x17` (público tumbado y vertical): el público **deja de animarse** (la diferencia entre dos capturas baja de 1,44 a 0,25 en una escala de 0 a 255) y sigue dibujado;
  - `0x01` (marcador): desaparece lo que el juego dibuja encima en vivo (las filas de resultados salen como bloques negros);
  - `0x02` (pantalla grande): la pantalla sale negra: el juego pinta su imagen en la textura «hueco»;
  - `0x05` (banderas): las banderas pasan a dibujarse como piezas normales y quietas. Con su tipo no las dibuja el estadio sino un sistema de banderas propio que cuelga del árbol de estados del partido: **en el visor, con el partido quieto, no salen** (las de un estadio escrito desde cero sí salen en el visor: ver «Estadio desde cero en el juego»);
  - `0x11` (vallas): ningún cambio visible: su efecto es de juego, no de dibujo.
- **Flags de colocación, byte `+0x51` (grupo de dibujo).** `0x80C600C8` lo busca en una lista de grupos del objeto escena (`+1528`, entradas con su número en `+4`). Cambiándolo:
  - `0x06` (piezas `ALP`) a 0: las manchas y líneas del campo pasan de transparencia suave a recorte con bordes duros: `0x06` es el grupo con mezcla alfa;
  - el `0x81` del suelo a 0: el césped atraviesa la tierra del cuadro: `0x81` es la capa de fondo, que se dibuja antes que el resto. Dentro de ella no cuenta la profundidad, sino el orden: en el Polo Grounds desde cero, la tierra del cuadro a la altura 0 no se veía porque el plano de césped de 4 cm más abajo se dibujaba después; dibujando las capas de abajo arriba se ve (19 de octubre de 2026);
  - `0x06` puesto en una grada: los anuncios de su valla se vuelven semitransparentes: el grupo afecta a toda la pieza.
- **Bits altos:** sin `0x80000000` (`NOUPCAM`), desde una cámara alta fuera del estadio aparecen los edificios y árboles de alrededor que el original esconde: esconde la pieza cuando la cámara está arriba. También la esconde en la vista del bateador (comprobado en la fase 3, en el visor y en un partido). Quitar `0x40000000` o `0x20000000` no cambió nada desde las vistas probadas (bateador, aérea, gradas); dependen de otras cámaras del partido.
- **`0x40000000` («2F», 14 de noviembre de 2026):** en los 35 estadios MLB del juego lo llevan las gradas altas alrededor del plato (`DP_stand_R1_2F`, `DP_stand_L1_2F`, su público y sus piezas `ALP`; empiezan a 0–15 m de altura y van de unos 100 m detrás del plato a unos 100 m por las líneas). `0x80C5D520`, `0x80C5D740` y `0x80C5BE48` escriben escena `+1973` y, si vale distinto de 0, apagan esas piezas en la tabla de visibilidad; `0x80C5D740` lo llama `0x80C77AD8` (director de cámaras, desde `0x808C3F1C`/`0x808C418C`). La cámara de jugada pone el ojo dentro de esa grada (Coors: (32,9; 18,5; 10,3 detrás) m, dentro de la caja de `DP_stand_R1_2F`). Un estadio propio que deja esa zona en una pieza sin el bit tapa la cámara en los fouls detrás del receptor (Marlins de OOTP, una sola pieza): el complemento separa las caras a más de 8 m de altura y a menos de 60 m del plato hacia el central en una pieza con el bit. Sin medir aún dónde queda la cámara del foul detrás del plato (registro temporal `UserData/Logs/foulcam.txt`).
- **`unk_20`:** vaciarlo no cambia nada de día. Sus puntos están dentro de las cajas de las piezas `lumine`, a 46-57 m de altura y girados hacia el campo, un grupo por torre (Coors: 32, 50, 50 y 25): casi seguro son los focos, uno a uno, para la noche. Sin comprobar en un partido de noche.

### Estadio desde cero en el juego

Fase 3, 19 de octubre de 2026; `tools/blender/powerpros_stadium/scratch.py`. Una colección de prueba con un objeto por papel, escrita sin estadio base y abierta en el visor y en un partido:
- **Banderas (tipo `0x05`):** todas las banderas del juego son el mismo plano de 10 vértices (5 columnas × 2 filas, mástil en x = 0, tela hacia +x, 32,64 × 23,78 unidades antes de escalar), una pieza por bandera, con la rotación a 0: el sistema de banderas la gira con el viento. Las cuatro banderas de prueba juntas en una pieza de 16 vértices hacían que el sistema escribiera fuera de memoria (6 accesos por pieza; `lr` `0x8005D5A0`, `0x8005BA60`, `0x8005D364`) y el estadio no llegaba a estar listo. Una pieza por bandera carga bien, con el plano del juego o con un rectángulo de 4 vértices; con el plano, la tela se pliega.
- **Público (tipos `0x16`/`0x17`):** el juego lo anima a través de las **texturas precargadas**. La lista de precarga (`textures` y `unk_2c` de la tabla) tiene siempre 8 entradas con papel fijo, en los 37 estadios con precarga: 0 a 2 marcador (C4), 3 pantalla (el «hueco» RGB5A3 de 8 × 8), 4 y 5 público vertical, 6 y 7 público tumbado (C8 de 128 × 64, o de 8 × 8 en dos estadios, siempre declarado 128 × 64 en el texmap). Las piezas de público que usan esas texturas muestran a las personas del juego y cambian de postura cada pocos segundos, sea cual sea la imagen de la textura (con texturas propias en esas entradas se ven las mismas personas). Sin precarga, Coors Field deja de animar su público; una pieza de público con una textura no precargada se dibuja quieta con su imagen.
- **`0x80C5DA4C`:** recorre las colocaciones y, según el tipo (`0x13`/`0x17`, `0x14`/`0x16`, `0x15`), escribe en una tabla de visibilidad por pieza (escena `+1720`) tres valores distintos; la pieza con `0x40000000` usa otro (escena `+1973`). Parece la cantidad de público según la asistencia.
- **Luces (tipo `0x08`, `lumine`):** con `0x000A0800` (como las piezas `ADD_lumine` del juego) un brillo de prueba no se dibuja de día; con `0x000A0000` se dibuja sumando luz (247 sobre un cielo de 98). El tipo `0x08` es lo que se enciende de noche; sin comprobar de noche.
- **`NOUPCAM`:** un edificio de prueba con `0x80000000` no sale ni desde la vista del bateador, en el visor y en el partido; sin el bit, sí.
- **Sin explicar:** con una cámara libre del visor justo delante del edificio de prueba, a 150 m del plato, no se dibuja ni sin `NOUPCAM`; movido 150 m hacia el campo, sí.

### Lista de estadios del juego

14 de octubre de 2026, por los datos del REL; para añadir estadios.
- **Números de archivo:** el juego no guarda nombres de archivo. Pide las entradas de `project.bin` por número de registro: Coors Field = 75, su tabla = 76. Hay 4.681 registros, de los que 2.424 tienen nombre: quedan 2.256 libres para archivos nuevos.
- **Tabla de estadios:** `ovl_main.rel` `+0x92A450` (en memoria `0x80E9F9D0`, sección 5). Son 40 entradas de 12 bytes: {u32 número del pack gráfico, u32 número del `tbl`, puntero a la raíz del `tbl` (`0x40000000 | posición`)}.
  - El juego no busca la raíz del `tbl`: la lee de aquí. Un `tbl` reconstruido debe dejarla en el mismo sitio o actualizar esta tabla.
  - **Orden:** el de los equipos de MLB por división: BAL, BOS, NYY, TB, TOR, CWS, CLE, DET, KC, MIN, LAA, OAK, SEA, TEX, ATL, FLA, NYM, PHI, WSH, CHC, CIN, HOU, MIL, PIT, STL, ARI, COL, LAD, SD, SF. Siguen `org01`–`org06`, `ml01`, `bullpen`, `bullpen2` y `season`.
  - Justo después hay una vtable: la tabla no se puede alargar en su sitio.
- **`0x80C7AF48`** (`GetStadiumFiles`, nombre propio): copia `tabla[(número − 1) × 12]` a su primer argumento. El número de estadio va de 1 a 40 y no se comprueba. Es la única referencia a la tabla en el código.
- **Las pantallas de elección de estadio son dos:**
  - **Exhibición:** constructor en `0x80CD29xx`, sin el widget de lista genérico.
    - Lista de números en `+0x296C`, número de entradas en `+0x2968` y cursor en `+0x2938`, con sitio para 38 entradas. Detrás vienen campos en uso.
    - La lista se construye con los 30 de MLB (vía `0x807A8BE8(equipo)`) más `org01`–`org06` y `ml01` si están desbloqueados (`0x805C719C(0x2E..0x34)`) o son el estadio de casa.
    - El cursor se mueve dentro de la función de actualización: +1 o −1, dando la vuelta con el número de entradas.
    - `0x80CD3F6C` (`ShowStadium`) muestra la entrada tras cada movimiento:
      - pide una vez el pack de menú del estadio (`0x80EA23D8[número]`, marca en `+0x2941 + número`);
      - cuando está cargado lo dibuja con `0x807A8EBC` en los dos objetos de vista de `+0x2A18` (modo 1) y `+0x2A1C` (modo 2);
      - guarda el estadio mostrado en `+0x293C`.
  - **La otra pantalla** (vtable `0x80D3DE58`, constructor `0x805C6DC4`, lista en `+0x5250` y widget de lista en `+0x5538`) no es la de Exhibición: no se usa al elegir estadio en Exhibición (comprobado con un registro). Probablemente es la de Arrange o Temporada.
- **`0x807A8EBC(vista, modo, estadio)`:** dibuja las texturas del pack de menú del estadio.
  - Usa la tabla `0x80D99E38` (28 bytes por estadio: pack de menú y punteros a sus texturas).
  - Guarda en caché el último (modo, estadio) en `+0xDC`/`+0xE0`.
- **Imágenes del menú de estadios:** `ovl_main.rel` `+0x7C8814` (`0x80D3DD94`) guarda 37 números de archivo `env_stadium_menu01`…`36` y `100`. Lo usan funciones de `0x805C6DDC` a `0x805C8660` (pantalla de elección de estadio), con la base en `0x80D3DD90`.
- **`env_order_stadiumNN`:** `ovl_main.rel` `+0x7DCD0C` (`0x80D5228C`), entradas de 20 bytes {número de archivo, cuatro punteros dentro del pack}. Lo usan `0x80672F20` a `0x8067312C`.
- **Estadios nuevos** (hecho el 14 de octubre de 2026; parche `wiicompiled-new-stadiums`, `runtime/src/hle/mlb/new_stadiums.cpp`):
  - Un mod declara `[[stadium]]` en `mod.toml` y trae `project/stadium_<código>.pack` y `stadium_<código>tbl.pack`, y opcionalmente `env_stadium_menu_<código>.pack`.
  - El runtime da a esos archivos números libres desde 4388 (el mayor del juego es 4387) y los añade al último cubo del `project.bin` con mods.
  - **`ShowStadium` sustituida:**
    - pone los estadios nuevos en los huecos libres de la lista, como una ventana que se desplaza (pasar el último hueco muestra el siguiente), así que no hay límite;
    - el hueco lleva el número del estadio base, así que medidas, partidas y el resto del juego ven un estadio que conocen;
    - muestra el pack de menú del estadio nuevo cambiando por un momento la entrada de `0x80D99E38`.
  - **`GetStadiumFiles` sustituida:** devuelve los archivos del estadio nuevo cuando era el elegido y el partido es de Exhibición.
  - **Comprobado:**
    - en el carrusel de Exhibición, izquierda desde Fenway muestra la entrada nueva con su imagen;
    - al confirmarla, el partido carga «Coors Field 2» desde sus archivos 4389/4390;
    - con dos mods de estadio a la vez, el benchmark carga cualquiera de los dos (`WIICOMPILED_MATCH_BENCH_STADIUM=<código>`).
  - **Rótulo con el nombre** (hecho el 14 de octubre de 2026, `runtime/src/stadium_banner.cpp`):
    - el rótulo no sale del pack de menú del estadio, sino del pack común `env_stadium_menu.pack` (archivo `0x8E2`), a través de las tablas `0x80EA2490` (textura) y `0x80EA2528` (paleta);
    - la pantalla lo guarda en `+0x2A24` (textura) y `+0x2A28` (paleta) en el fotograma del movimiento, y el sprite lee esas casillas;
    - la tabla de dibujo `0x80D99E38` tiene, por estadio: el pack de menú, el rótulo (común `+4`, 512 × 64) con su paleta (común `+8`), la foto (512 × 256) con su paleta y «Home of…» (512 × 64) con su paleta. Estos dos últimos están en el pack del estadio;
    - resolutores: `0x8000C330(id, puntero)` da la textura y `0x8000C3E0` la paleta;
    - formato del rótulo del juego:
      - cabecera {u16 alto 64, u16 ancho 512, u32 formato 9 (C8), → píxeles, 0, 0, 1, 1}, con los píxeles en `+0x40` y los colores de la paleta detrás;
      - cabecera de la paleta: {256, 0, `0x81`, 0, `0x6000`, →};
      - el texto ocupa las filas 4 a 37;
    - un estadio nuevo usa `project/env_stadium_name_<código>.pack` si el mod lo trae. Si no, el runtime dibuja uno con una fuente del sistema (nunca con datos del juego) y lo guarda en la caché, `mods/banners/`;
    - en cada fotograma, la pantalla escribe ese rótulo en `+0x2A24`/`+0x2A28` mientras el estadio nuevo está a la vista;
    - **comprobado:** «Coors Field 2» y «Coors Field 3» salen con su rótulo propio (primera versión del dibujo). La versión actual, más parecida al estilo del juego, solo está vista decodificada.
  - **Pendiente:**
    - la línea «Home of the…» sigue siendo la del estadio base;
    - la otra pantalla de elección de estadio;
    - Temporada, Liga y MLB Life eligen estadio por equipo.
- **Lo que hacía falta (cumplido arriba salvo lo pendiente):**
  - poder añadir archivos nuevos a `project.bin`;
  - sustituir `GetStadiumFiles` y las funciones que leen las otras dos tablas por versiones nativas con entradas extra;
  - encontrar en la pantalla de elección el número de estadios (36 más «aleatorio»);
  - revisar si hay más tablas por estadio y si las partidas guardan el número de estadio.

### Pendiente

- los flags de la colocación (`0x500`, `0x1700`, `0x40000000`…);
- qué elige la mezcla aditiva de las piezas `*_ADD_*`;
- los bytes del texmap y del material que no varían;
- para qué usa el juego el árbol A (¿qué piezas se dibujan?) y qué decide `0x80CCB438`;
- el efecto en el juego de cada ID de superficie. Hipótesis: la 1 marca el home run, la 0 el foul a las gradas y la 2 el límite exterior. Se comprobará con el Polo Grounds.

### Herramientas

- `tools/stadium_re.py` (`info`, `check`, `stats`);
- el complemento de Blender `tools/blender/powerpros_stadium` (`docs/stadiums.md`).

## 7. Roster: `game_data.pack` y formato de jugador

- **`/game_data.pack`** (dentro de `project.bin`, 278.176 bytes): `PACKWII ` + cabecera de `0x20` + **bloque de roster de `0x43E80` bytes**.
  - Es el mismo bloque que guarda MLB Power Pros 2007 en su partida (`pm2maus.dat`, offset `0x68C74`).
  - **Todos los modos lo leen al arrancar**, MLB Life incluido. En 2008 el roster base no está en la partida guardada.
  - Lo cambiado en el modo Edit no llega a MLB Life. Observado: el juego deja fuera de MLB Life a los jugadores marcados como editados.

**Bloque de roster:**

| Offset | Contenido |
|---|---|
| `0x00000` | 1.500 jugadores × `0xB0` (2008 usa 1.007) |
| `0x40740` | 32 alineaciones × `0x48`: 18 entradas de 4 bytes (u16 jugador; nibble alto del byte 2 = posición) |
| `0x41040` | 200 agentes libres × 8 bytes (2008 usa 25) |
| `0x41680` | 32 equipos × `0x140` (30 franquicias + All-Star AL y NL): 40 entradas × 8 bytes |

- Entradas vacías y huecos sin jugador: llevan un registro "vacío" fijo, no ceros.
- Agentes libres: vacío = `00000000000f1400`; usado = id + `000000001400`.
- Los All-Star apuntan al mismo registro que el equipo normal.
- El número de jugador decide su hueco y su salario.

**Registro de jugador (`0xB0` bytes).** Los bits se cuentan desde el más significativo del inicio. Hay dos notaciones: `0x50.3` es byte `0x50`, bit 3; `0x283` sin punto es el número de bit (el mismo sitio: `0x283` = `0x50 × 8 + 3`). "`/ 9`" indica el ancho en bits.

| Campo | Posición |
|---|---|
| ID de jugador | u16 en `0x00` (0 = hueco vacío) |
| ID de nombre especial | u16 en `0x02`; `≥ 0xF00` = nombre largo, y el juego no lee `0x04`-`0x15` |
| Apellido / nombre | `0x16` y `0x32`, 14 caracteres u16 cada uno (tabla de caracteres de 2007) |
| Necesarios para la alineación | bits `0x4E.1`, `0x4E.2`, `0x4F.0`, `0x92.0` = 1 en todo jugador de 2008. Sin ellos, la pantalla de alineación sale vacía y todos como "P" |
| No editado / editado | bits `0x50.3` = 1 y `0x50.4` = 0 en los jugadores originales |
| Cara | bit `0x2A4`, 8 bits |
| Piel y ojos | bit `0x2AC`, 4 bits |
| Forma de bateo / lanzamiento | `0x2E4` / 9 y `0x2ED` / 9 (eran 8 en 2007) |
| Posición principal, capacidad P/C | `0x2F6` / 4, `0x2FA` / 3, `0x2FD` / 3 |
| Roles de lanzador (abridor, relevo, cerrador) | `0x62.5`, `0x63.0`, `0x63.3`, 3 bits cada uno |
| Fecha de nacimiento | año `0x414` / 11 (2008 = año de 2007 + 1), mes `0x420` / 4, día `0x424` / 5 |
| Años en las mayores, AVG, RBI, HR | `0x42A` / 5, `0x42F` / 10, `0x440` / 10, `0x44A` / 10 |
| ERA | `0x460` / 14 |
| Voz | bit `0x492`, 14 bits (misma posición que 2007, numeración nueva; ver "Voces renumeradas") |
| Repertorio | `0x4A0`-`0x4FF`: 12 lanzamientos de 5 bits de tipo + 3 de movimiento |

**Cambios respecto a 2007:**
- Los bytes `0x00`-`0x5B` y `0x60`-`0x6E` son iguales, salvo la cara.
- El segundo campo "contra zurdos" (`0x6F.5`) desaparece: los bits de 2007 de `0x380` a `0x3BE` se mueven 3 posiciones atrás.
- 2008 añade un bit en `0x77.4`: los bits de `0x3BF` a `0x41A` se mueven 2 atrás.
- La frontera −3/−2 está en `0x77.7` (bateador de tirón).
- Habilidades confirmadas con jugadores reales:
  - "push hitter" `0x71.0` (Ichiro, Mauer, Helton…)
  - "free swinger" `0x71.7` (Soriano, Guillén…)
  - "pull hitter" `0x77.7` (42 jugadores: Giambi, A-Rod…)
- **Caras renumeradas:** +0 / +1 / +2 / +7 / +12 para las caras de 2007 por debajo de 28 / 106 / 161 / 177 / resto. Coinciden 707 de 729 jugadores compartidos.
- **Piel y ojos:** 2008 inserta un tono en la posición 2, y los ojos marrones suman 6 (en 2007, 5).
- **Nombres largos nuevos** (IDs especiales): Van Benschoten 3867, Pignatiello 3893, E. Patterson 3895, Saltalamacchia 3896, Sonnanstine 3897, Chamberlain 3899, S. Rodriguez 3900, Lillibridge 3901.
- La tabla completa de unos 140 campos está en `kRosterFields` (`wiicompiled-mods.patch`) y en `PowerPros2008Fields.cs` (PowerUp+ parcheado). Los 127 bits que PowerUp no nombra (incluido el rasgo oculto) están en `kRosterUnnamedRuns`, en tramos.

**Getters del registro en el código (desensamblado).** El juego lee cada campo con una función pequeña: `lwz rX, D(r3)` + extracción del campo + `blr`, una tras otra desde `0x8082B000` (`ovl_main.rel` + `0x2B5A80`) en el orden del registro. Es la lista de campos tal como la ve el juego, con posición, ancho y signo:
- Coinciden con la tabla de arriba la forma de bateo y la de lanzamiento (9 bits), clutch `0x6F.5`/3, ánimo `0x70.1`/2, todas las habilidades de bateo de `0x70.3` a `0x73.0` (push hitter `0x71.0`, free swinger `0x71.7`…), las de defensa y las de lanzador hasta `0x80.7`, y el nacimiento.
- **"Table setter" `0x70.0` sigue vivo en 2008:** getter `0x8082B068` (`srwi 31`), setter por ID de jugador en `0x8085EF74` (limita a 0–1; no es un editor: Arrange no edita habilidades) y dos funciones de juego que lo leen junto a "rally hitter": `0x80985E4C` y `0x80A30C54`. Ningún jugador de 2008 lo tiene, pero funciona si se le da a uno.
- Algunos campos que PowerUp trata como un solo bit son de **2 bits** para el juego. El otro bit viaja como "bit sin nombre", así que el conversor conserva el valor completo:
  - `0x73.5`/2 (deslizarse de cabeza): solo aparecen 0 y 2; el bit que modela PowerUp es el correcto.
  - `0x75.4`/2 con signo ("cannon arm" para PowerUp): +1 en 96 jugadores (Carpenter, Randy Johnson, Dye…) y −1 en 11 (Furcal, Rollins, Eckstein…). No aparece en la ficha del jugador: es un rasgo oculto.
  - `0x77.0`/2 y `0x77.2`/2 con signo (corredor y defensor agresivos): solo 0 y +1.
  - `0x78.4`/2 con signo: **habilidad nueva de 2008, partido nocturno** (Gd/Pr Night Game). +1 en 11 (Figgins, Cora, Easley…), −1 en 16 (Giambi, Kendall, Dellucci…).

**Comprobado en pantalla** (Arrange → un equipo → Fielder Select → stick C, "Player ABL"; capturas de Cora, Varitek, Casey, J.D. Drew, Eckstein y Rios cruzadas con sus bits):

| Bits de 2008 | Lo que muestra el juego | En PowerUp |
|---|---|---|
| `0x73.5`/2 | HD 1st Slide (valor 2) | WillSlideHeadFirst, bien |
| `0x73.7` | Tough Runner | IsToughRunner, bien |
| `0x74.4` | **Cannon Arm** (en los mensajes de MLB Life, "Laser Beam") | lo llama CanBarehandCatch (corregido para 2008) |
| `0x75.2` | Gd Block | IsGoodBlocker, bien |
| `0x75.4`/2 con signo | **nada en ninguna pestaña**: rasgo oculto. +1 en pitchers potentes y bateadores corpulentos, −1 en infielders pequeños; podría ser la complexión (sin confirmar) | **mal:** lo llama HasCannonArm |
| `0x76.2`/2 | Slugger (+1) / Slap Hitter (−1) | SlugOrSlap, bien |
| `0x76.4`/2 | Aggressive (+1) / Patient Hitter (−1) | bien |
| `0x76.6`/2 | Aggressive (+1) / Cautious Stealer (−1) | bien |
| `0x77.0`/2 | Aggressive Runner (+1) | IsAggressiveBaserunner, bien |
| `0x77.2`/2 | Aggressive Fielder (+1) | IsAggressiveFielder, bien |
| `0x77.4` | **Gd Eye**, bit nuevo de 2008 | no existe |
| `0x77.5` | **Barehand Catch** | sin nombre (Bit_77_7); en 2008 lo recibe CanBarehandCatch |
| `0x78.0`/2, `0x78.2`/2 | Gd/Pr Day Game, Gd/Pr Rain | bien |
| `0x78.4`/2 | **Gd (+1) / Pr (−1) Night Game**, nueva de 2008 | no existe |

- Los mismos jugadores tienen estos bits en 2007, así que en 2007 PowerUp también se equivoca de nombre.
- **Para 2008 se corrige por significado, y 2007 se deja como está.** Los rosters que genera PowerUp ya usan las casillas por su nombre (su roster 2025 marca "Cannon arm" a Tatis, Arenado, Salvador Pérez y Betts). Por eso la tabla de 2008 (`MOVED` en `powerup_to_2008.py`) lleva "Barehand catch" a `0x77.5` y "Cannon arm" a `0x74.4`. El rasgo oculto se conserva del registro de 2008, o vale 0 en un jugador nuevo, y los restos de la partida base de 2007 ya no se copian.
- Resultado con el roster 2025: antes, 0 brazos cañón, 117 barehand al azar y 100 rasgos ocultos basura; ahora, los 4 brazos cañón reales y nada más.
- En PowerUp+, un roster de 2008 importado de nuevo muestra cada casilla con su habilidad real (Rios: Cannon Arm; Eckstein: Barehand). La ida y vuelta sigue idéntica byte a byte. Los rosters de 2008 importados antes de este cambio hay que importarlos de nuevo.
- **Gd Eye y Night Game se editan en PowerUp+** (sección General, marcadas "(2008)"). Una importación de 2008 los lee del registro original.
  - La exportación de 2008 los escribe en dos huecos del formato de 2007 que la conversión ya no usa (`MOD_2008`: `0x77.7` → `0x77.4` y `0x78.6`/2 → `0x78.4`/2).
  - El conversor del juego solo los toma de un mod con `roster_ids = "2008"`. Un `.dat` genérico de 2007 se convierte igual que antes.
  - La exportación de 2007 los deja vacíos, así que una partida de 2007 se escribe bit a bit como antes.
- Comprobado: Payton (Pr Night Game) cambiado en el editor a Gd Night Game y Gd Eye, guardado, exportado y convertido. En el roster del juego cambian exactamente esos bits; el runtime da lo mismo que Python.
- Al copiar un jugador (necesario para editar uno importado), PowerUp no copiaba Day Game, Rain, la fecha de nacimiento, la edad, los años en las mayores ni las estadísticas. Sin fecha, la exportación fallaba. Ahora se copian.
- La ficha se abre en el juego desde Arrange → crear equipo → Fielder Select (o Pitcher Select) → stick C. Para automatizarlo, `WIICOMPILED_PAD_SCRIPT` acepta los bits `0x10000`–`0x80000` como stick C (parche `wiicompiled-pad-script-cstick`).

**Voces renumeradas.** 2008 conserva el orden de las voces de 2007, pero inserta y quita algunas. Entre dos jugadores presentes en ambos juegos cuyos huecos miden lo mismo, las voces se corresponden una a una, salvo que un nombre conocido de 2008 lo contradiga. Así se ubican 810 de las 968 voces de PowerUp, en 206 tramos (`VOICE_RUNS`). Ocultando el 10 % de los jugadores de referencia, los 739 casos caen en su voz real. Ryan Braun y dos "Great" tienen su voz regrabada en otro sitio.

Fuentes: `docs/roster-2008.md`, `tools/roster/powerup_to_2008.py`, `tools/roster/align_2007_2008.py --voices`, `wiicompiled-mods.patch`, `wiicompiled-roster-flags.patch`, `wiicompiled-roster-voices.patch`, desensamblado de `ovl_main.rel`.

**Habilidades por ID y modo Arrange** (6 de noviembre de 2026; desensamblado, volcados de MEM1 y pantallas del juego):

*Funciones de acceso*
- Además de los getters por registro (`0x8082AF38`–`0x8082D63C`) hay getters y setters por ID de jugador (`0x8085E820`–`0x80860990`).
- Pasan por `0x80862314`, que convierte el ID en el registro por rangos: 1–1300 son MLB; desde 4001, otros grupos.
- El partido no lee el registro: `0x8082A02C` lo copia a la estructura de jugador del partido, con las habilidades comprimidas en `+0x7C`.

*Habilidades por ID*
- Hay 131. Las 1–17 tienen grado, con tablas de funciones en `0x80DA704C`/`0x80DA7008`; las 18–131 son booleanas (`0x80DA7090`).
- La consulta es `0x807FBCF4 (jugador, id, grado)`.
- Con ID y leídas en el partido, pero sin ningún jugador de 2008:
  - 30 (`0x70.0`, table setter);
  - 87/88 (`0x70.1` ±1);
  - 28 (`0x70.6`), 38 (`0x72.7`), 71 (`0x7D.2`), 72 (`0x7D.3`), 52 (`0x7F.1`) y 85 (`0x80.6`).

*Campos sin ID que el partido sí lee*
- `0x75.4`/2 (11 funciones, por ejemplo `0x8095DAE0`; ponen `+0x228D` del partido a 2/1/0).
- `0x75.6`/1 (Delgado, Helton, Hunter, Kent, Thome, Chávez e Ichiro; lo leen `0x808B1E0C`, `0x809623C8` y `0x809597B8`).

*Tabla de 33 habilidades obtenibles* (`0x80E8D278`, copia en `0x80E8F700`)
- Entradas de 20 bytes: {getter, setter, índice, ID, bandera aleatoria}.
- El 33 está fijo en `0x80B72330`, `0x80BB0F24`, `0x80BB0FFC` y `0x80BB1120`. Probablemente Success o MLB Life (sin comprobar).

*Modo Arrange* (visto en el juego)
- Menú de un equipo: Original Team, Pitcher Select, Fielder Select, Role Setup, Voice Setup, Uniform Number y Save. No hay editor de habilidades.
- 32 huecos, cada uno parte de un equipo base MLB o AAA. Se cambian:
  - nombre, ciudad e inicial;
  - marca: 38 dibujos con colores A–D;
  - logotipo: hasta 7 letras, 3 subrayados y 12 colores;
  - estadio;
  - uniformes de casa y visitante: 10 piezas, paleta de 32 colores.
- Sin cambios usa la marca, el logotipo y el uniforme del equipo base. Al cambiar un color pasa al uniforme genérico de Arrange, con la inicial en la gorra.
- Registro del equipo (copia de trabajo en `0x8106D84E`):

| Offset | Contenido |
|---|---|
| `+0x00` | nombre, 10 caracteres de 2 bytes |
| `+0x16` | ciudad |
| `+0x17` | marca |
| `+0x18` | color de la marca |
| `+0x19` | color del logotipo |
| `+0x1B` | banderas: `0x01` nombre, `0x02` marca, `0x04` uniforme propio, `0x10` logotipo, `0x20` ciudad, `0x40` inicial (detalle abajo) |
| `+0x1C`–`0x25` | uniforme de casa (gorra en `+0x21`) |
| `+0x26`–`0x2F` | uniforme de visitante |
| `+0x30`… | letras del logotipo |

*Recursos de Arrange*
- Marcas: `env_arrange_logo01`–`38.pack`, C8 de 256×256 con 4 paletas.
- Iconos y letras: `env_arrange_teamflag` y `env_arrange_teamlogo`.
- Letras de gorra y pecho: `PWM_arrange_uniform`, 52 texturas de 64×32.
- Los uniformes MLB (`PWM_mdl_uniform_MLB_*`, ~6,9 KB) traen una tabla de colores y 2–3 texturas de 64×32. El cuerpo se compone por personaje en `0x806CC2EC`.

*Equipos Arrange en memoria, en la partida y en pantalla* (6 de noviembre de 2026; desensamblado y ejecución con NAND aislada, cambios en memoria y capturas)
- **Huecos:** el bloque de la partida principal está en `[0x8104E1D8]`; el hueco i (0..31) en `+0x3AC + i × 0x2448`: `+0` en uso, `+1` índice del hueco, `+2` equipo base, `+0x42` registro del equipo (`0x37` bytes), `+0x7C` jugadores. Los equipos Arrange tienen los ids `0x21`–`0x40` (`0x80C88E18`); `0x8059E108(id)` y `0x8059E134(i)` dan el hueco. El editor trabaja sobre el hueco real (`[0x8102B2C8]`; `0x8059E1F4` da su registro). Visto en ejecución.
- **Registro, más campos:** `+0x14` subrayado del logotipo (0..2), `+0x15` inicial (0..25 = A..Z), `+0x1A` equipo base, letras del logotipo en `+0x30`–`0x36` (1..26 = A..Z, `0xFF` fin). Banderas `+0x1B` (por quién las pone o lee, desensamblado): `0x01` el nombre (`0x805C07A4`; `0x805BA770` pone el nombre por defecto), `0x02` la confirmación de Team Mark (`0x805BD1E4`), `0x04` el uniforme propio (lo copia `0x805CB1F4`; lo miran `0x806C07C8`/`0x806C0878` al componer el uniforme), `0x10` Logo Text (`0x805B87CC`) y Logo Color (`0x805B969C`), `0x20` la ciudad (`0x805B5104`), `0x40` la inicial (`0x805B71A0`); «Reset to Base Team» (`0x805BC394`) lo pone a 0. `0x805BFB64` trata `+0x1B != 0` como «equipo personalizado»: con cualquier bandera, el icono pasa del logo del equipo base a marca + inicial. Valores vistos en ejecución: `0x03` y `0x13`.
- **Partida:** `pm3usma.dat` (`0xD4000` bytes; `"PAWAMAJOR3"` en 0, comprobación u32 en `0x50`). No es copia del bloque: está empaquetada por bits (unos `0x1B58` bytes por hueco desde ≈`0x21A1A`; las letras van en 5 bits). Guardar un equipo solo cambió la comprobación y los bytes de su registro; al cargar, el registro vuelve igual. El juego no escribe a partir de `0xD0060` (fin esperado de sus datos: `0x50` + `0xD0000`): marcas cambiadas en disco en `0xD0060`, `0xD0410`, `0xD2000` y `0xD3F00` con el juego ya cargado siguieron ahí tras guardar, y el resto del archivo no cambió. Visto en ejecución. La comprobación de `0x50` no es suma de bytes, u16 ni u32; su función no se ha localizado (sin probar qué hace el juego con un valor erróneo).
- **Lista Team Mark** (vtable `0x80D3D4B0`): construye 38 entradas fijas (`0x805BD300`: celdas en `pantalla + 0x3050 + i × 0x100`, etiquetas en `+0x5650`), 12 filas visibles × 2 columnas; posición → marca por la tabla `0x80CEDE44`; refresco `0x805BDCE0`, cursor `0x805BD240`/`0x805BD28C`. Los nombres son imágenes del pack `env_arrange_original_common` (tabla SURF `0x80CEB658`), no texto; la etiqueta (`0x8059A9D0`) trae además un marcador numérico en `+0xF4` (`0x8065AC44`; `0x8065B0F4` escribe números, no textos). Los colores A–D solo valen para las marcas 0–23. Cambiar la tabla SURF en memoria cambió el nombre en la lista y bajo MARK (visto en ejecución).
- **Marca:** packs por marca en `0x80D3D590` (`0x805BE740`); widget `0x805BE408`/`0x805BE664` (solo recibe el índice de marca); equipo → pack en `0x807B3250(id)` (en el partido, `0x80612434`); icono de 64×64 `0x805BEFB8` (pack `env_arrange_teamflag`, tabla `0x80CEDF00`). Cambiar `0x80D3D590[0]` en memoria dibujó el LION en lugar de DOG (visto en ejecución). Solo `0x805BE408`/`0x805BE664` montan la textura; `0x807B3250`, `0x80B2F1C4`, `0x80924BE8` y las precargas de las pantallas Original Team (`0x805BADE8`) y Team Name/Mark (`0x805C1250`) solo piden cargar el pack.
- **Logotipo de letras:** `0x807B4740` (widget de logotipo; equipo `0x92` + registro = letras), entradas por hueco `0x807B5118`/`0x807B5184`, compositor `0x807B2054` (pack `env_arrange_teamlogo`). Letras puestas en memoria salieron en TEAM LOGO y en el VS de Exhibición (visto en ejecución).
- **Inicial:** el icono de equipo (`0x805BFA58`/`0x805BFB74`) pinta el icono de la marca y encima la inicial (`0x805BF9C0`); la letra roja suelta es la clase `0x805B76E4` (`0x805B7940`, atlas del pack `env_arrange_teamflag`). Despachador por modo: `0x807B34FC(icono, hueco)` / `0x807B336C(icono, registro)`.
- **Texto con la fuente del juego:** el nombre del equipo es un widget de texto (`0x805C28D4(padre, 0, estilo)`, vtable `0x80D3DB98`) que dibuja una cadena u16 de memoria: vtable `+0x40` = `0x805C2684(texto, cadena)` (hasta 10 caracteres) → `0x807B3E3C`. Al poner «Leones CCS» en el nombre de un hueco en memoria, TEAM NAME lo mostró con la fuente del juego (visto en ejecución).
- **COPY / DELETE:** `0x8059E2E8(origen, destino)` copia el hueco entero salvo su índice; `0x8059EC78(hueco)` lo pone a cero salvo el índice. Ambos marcan «hay cambios» (`0x8102FBE8`). Visto en ejecución.

*Marcas y logotipos propios: lo averiguado al implementarlos* (7 de noviembre de 2026; desensamblado, trazas `WIICOMPILED_ARRANGE_TRACE` y capturas con NAND aislada; parche `wiicompiled-arrange-marks`, guía de uso en `docs/mods.md`)
- **Nodos de pantalla** (clase base, vtable `0x80146A88`): `+0x14` padre, `+0x18` siguiente hermano, `+0x20` primer hijo; visible = bit `0x40` del byte `+0x24` (vt `+0x10` = `0x800127F0`); posición `+0x40/+0x44` (`fn_8001A7B0`), escala `+0x60/+0x64` (`fn_8001ABA0`). Nodo nuevo: `fn_8005B060(0x100)` + `fn_8001E9BC(nodo)` + `8057A180(nodo, padre)`; se borra con vt `+0x08(nodo, 1)`. El destructor base `fn_8001305C` solo borra los hijos con el bit `0x80` del byte `+4`, que no tienen los nodos creados así: los nodos propios se borran desde el destructor de su padre. Visto en ejecución.
- **Widget de texto `0x805C28D4`:** glifos en `[+0x130]`, `0x1C` bytes cada uno (`+4` x0, `+8` x1, u16), número en `+0x10A`; el espacio no tiene glifo; la letra mide 34 de alto. Color con `807B4090(w, c)`: 0 rosa, 1 azul (nombres de la lista), 2 verde (nombre del equipo), 3 y 4 pálidos. Anima su propia escala `+0x60`: para escalarlo hace falta un nodo padre (la lista usa 0,45).
- **Textura de una marca (`env_arrange_logoNN`):** descriptor `{0x01000100, 9 (C8), texels, 0, 0, 1, 1}` (`0x40` bytes, texels justo después) y paleta `{0x01000000, 2 (RGB5A3), datos}` (`0x200` bytes de datos justo antes). El widget de marca solo dibuja los texels `(0, 0)-(158, 190)` (rectángulo `0x9E × 0xBE` de `fn_8000ABBC` en `0x805BE408`). En el widget: `+0xE4` textura, `+0xE8..+0xF4` las cuatro paletas, y `fn_8000A77C(material, 1, w+0xE4)` / `fn_8000A790(material, 4, w+0xE8)`.
- **Lista Team Mark:** 24 dibujos + 14 banderas (24 UNITED STATES … 37 SOUTH AFRICA). La confirmación con A pasa por vt `+0xB8` (`0x805BD1AC`, siempre 1) y vt `+0xDC` (`0x805BD1E4`). En Team Name/Mark el rótulo «COLOR» lo crea la construcción (`0x805C1840`) solo si `+0x17 ≤ 0x17`; la letra A–D es `pantalla+0x3940` y su par `[pantalla+0x3DC4]`; la CANCEL del juego solo refresca (`0x805C2340`).
- **Copias de «Cancel» del registro editado** (`0x8102FB78 + i × 0x38`): guardar `0x8059EE10`, restaurar `0x8059EFE0`, «¿cambió?» `0x8059EF94`.
- **Pantalla Logo Text** (vtable `0x80D3CEC8`, constructor `0x805B7BD8`, base = teclado `0x8063F7A8`): vt `+0x24` `0x805B7ED0` conjunto de packs (`0x8064FEB0(0x8064ED54(), lista, 1)` copia los ids a un conjunto; lo que falta se descarga), `+0x38` `0x805B7FEC` entrada, `+0xE8` `0x805B8838` construir widgets, `+0xEC` `0x805B8CE4` arranque, `+0xF0` `0x805B8E98` cursor lateral, `+0xF4` `0x805B87CC` confirmar, `+0x08`/`+0x18` destructor y liberar. Columna lateral: LETTERS, DELETE (`0x805B85AC`), CANCEL = deshacer (`0x805B6FFC` compara 7 letras), OK; entre LETTERS y DELETE hay un hueco libre. Z (`0x805B86CC`) escribe el subrayado `rec+0x14` en el acto, no al confirmar.
- **Widget de letras** (`0x805BA65C`, `0x300` bytes, vtable `0x80D3D378`, destructor `0x805B9F14`): `+0x210` contenedor (posición por modo, `0x805BA61C`: 0 → (0, 0), 1 → (−79, −43)) con el subrayado en `+0xE0` y el compositor de letras en `[+0xDC]`. Ocultar `+0x210` oculta letras y subrayado, y nada del juego lo vuelve a mostrar.
- **Clase sprite** (constructor `fn_8001D098`, `0x110` bytes, vtable `0x80146A48`): `fn_8001D25C(sprite, desc)` monta un descriptor `SPRD` (`0x1C` bytes: `"SPRD"`, `0x1C`, textura, paleta, s16 pivote x/y, origen u/v, ancho/alto en texeles). Las UV dividen por la potencia de dos ≥ lado: lados en potencias de dos.
- **Unidades 2D en 16:9:** no son cuadradas (≈ 3,2–3,5 px por unidad en horizontal y 2,3 en vertical a 1920 × 1080). Todo el 2D del juego se estira así, sus marcas también: un PNG se ve ~1,5 veces más ancho que el archivo. Recuadro TEAM LOGO de Logo Text ≈ 160 × 87 unidades.
- **Bandera de equipo** (clase `0x80D3D960`, destructor `0x805BE7FC` = vt `+0x08`): `+0x3E0` nodo imagen con la marca (pack `0x219`), `+0x4E0` lista de paletas, `+0x4EC` la letra (clase `0x805B76E4`), `+0x4FC` logo MLB. `0x805BFC04(b, modo)`: modo 0 marca + letra (la letra se oculta en las marcas 24–37, las banderas), modo 1 logo MLB.
- **Envoltorios de los montones** (código traducido; los montones, en «Montones del juego» al principio): `fn_8005B060(tamaño)` reserva del montón MEM1 (`0x802B57A8`); `fn_8005B1B8(tamaño, r4)` usa ese mismo MEM1 con `r4 = 0` y el montón MEM2 (`0x802B57C8`) con cualquier otro valor; los dos pasan por `0x8005A804(montón, tamaño, 32)`. `fn_8005B088(p)` libera de cualquiera de los dos: mira si `p` está en `[+0, +0 + [+4])` del MEM1 y si no del MEM2, y llama `0x8005ABAC` con el que toque (un puntero que no es de ninguno no hace nada). El bloque propio de `0x60` bytes de cada bandera (SURF, quad y listas de textura y paleta) se pide con `fn_8005B1B8(0x60, 1)` y se libera **después** del destructor `0x805BE7FC`: hasta entonces el nodo imagen `+0x3E0` de la bandera lo apunta en `+0xDC` y el dibujo lo lee.
- **Nodo imagen** (`fn_8001E9BC`): `+0xDC` descriptor SURF, `+0xE0` lista de texturas {n, ptr}, `+0xE4` lista de paletas. SURF: `+0x14` u16 modo (bit 0: paleta por fila), `+0x16` número de quads, `+0x18` quads, `+0x1C` texturas, `+0x20` paletas. Quad (`0x1C`): `+4..+A` s16 x0, y0, x1, y1; `+C..+12` s16 u0, v0, u1, v1 en texeles; `+18` índice de textura, `+19` de paleta. El dibujo lee el SURF en cada cuadro. Las marcas LION (2) y UNITED STATES (24) tienen el mismo quad (0,0)-(35,38).
- **Campo de inicial** (clase `0x805C6898`, TEAM FLAG y marcador): `+0x300` sprite de letra (`0x140` bytes, SPRD en `+0x110`: pivote `+0x120`, celda `+0x128`/`+0x12A`, p. ej. 26 × 34). `0x805C6A98(campo, letra, color)` pone letra y paleta; `0x805C6B58(campo, hueco)` → `0x805C6BCC(campo, registro)`.
- **Widget de logotipo `0x807B4740`:** `+0xDC` modo; 0, 1 y 3 dibujan letras en `+0x7D0`, el 2 (el de «X AT Y») solo la imagen `+0x3D0`. `+0xE4/E8/EC/F4` guardan la última llamada.
- **Sitios donde se ven marca e inicial** (traza en el juego): lista de huecos y cuadrícula de Exhibición `0x807B34FC` modo 1 (LR `0x807B95F8`); VS de Exhibición `0x807B5118` desde `0x80CDB1DC`, **en cada cuadro**; HOME/ROAD `0x80CDADFC` → `0x807B34FC` modo 2; «X AT Y» `0x80638678` → `0x807B34FC` modo 2; alineación titular `0x8063A400` → modo 1; **marcador `0x80624840`** → `0x807B34FC` modo 3 → campo `0x805C6B58`. En el partido, el registro es el del hueco temporal `0x8102D730` (registro `0x8102D772`, índice del hueco en `+1`). Temporada y Liga copian el equipo a su tabla (`[0x8104B5F8]`, hueco en `+0x3C`, registro en `+0x40`, `0x80924674`).
- **Marca en el partido sin widget** (10 de noviembre de 2026; traza `WIICOMPILED_ARRANGE_TRACE` + desensamblado): las banderas del estadio y la cortinilla de las repeticiones no pasan por los widgets de marca ni por los iconos (en la traza de un partido, los iconos de modo 1, 3 y 4 sí salían con la marca propia y estas no). Leen la marca del pack del equipo: `0x80612C64` carga los packs de los dos equipos en `0x81032978` / `0x8103297C` (`0x80612434(equipo)`: copia del registro en `[0x8103D118] + equipo × 0x89C + 0x6D8` → `0x807B3250`), `0x80612AF8` los vuelve a pedir y las repeticiones los cargan otra vez con `0x80877E18` (`0x80E5B908` / `0x80E5B90C`, lista `0x80E5B8F0`). La textura y las paletas salen de los lectores genéricos `0x8000C330(pack, id)` / `0x8000C3E0(pack, id)` con los mismos ids que el widget (`0x80D3D590[m]` pack, `0x80D3D628[m]` textura, `0x80D3D6C0[m × 4 + 0..3]` paletas). Escena del partido: gestor `[0x81033268]` `+0x408 == 409`. **Confirmado en el juego el 11 de noviembre de 2026:** en una Exhibición con un equipo de Arrange, la traza `match-texture` sirvió la marca propia 26 veces (llamadores `0x805BE48C` y `0x805BE6A0`, packs `0xF05` y `0x158`, id `0x40000020`) y la cortinilla de la repetición la mostró. Un PNG que no se carga (por ejemplo, con un nombre de más de 31 bytes) deja también ahí la marca del juego.
- **Lado de la pantalla Uniform** (`+0x487C`): es un `int` (`stw`/`lwz` en `0x805EF5F4` / `0x805EF564`), 0 HOME y 1 ROAD; sus diez bytes, `pantalla + lado × 10 + 0x4881` (`0x805CC298`). Leído como byte, el byte alto siempre da HOME.
- **Extensión de la partida (versión 2):** bloque `MLBARRMK` (versión u32 = 2, FNV-1a 32 de los datos, 32 huecos × {marca 32 bytes, logotipo 32 bytes, huella u32}; 2192 bytes, de `0xD3000` a `0xD3890`) en `pm3usma.dat`, en la cola libre que el juego no escribe (sus datos acaban en `0xD0050`; un guardado conservó marcas puestas a mano en `0xD0060`, `0xD0410`, `0xD2000` y `0xD3F00`). La versión 1 (sin huellas, 2064 bytes) no se publicó y se lee como no válida. Un bloque no válido (otra versión, suma mal, escritura a medias) se ignora y no se reescribe hasta que se cambia alguna elección en esa sesión. La **huella** es la FNV-1a 32 de la identidad del registro del equipo tal como la conserva la partida: los 10 códigos del nombre (`+0x00`, 13 bits; `0x1FFF` o más se lee `0xFFFF`), la inicial (`+0x15`, 5 bits) y el equipo base (`+0x1A`, 6 bits). Se calcula de los registros vivos en cada guardado (renombrar con la opción encendida conserva la elección) y se comprueba una vez tras cada carga: la elección de un hueco vacío o con otra huella (equipo borrado, sustituido o cambiado con la opción apagada) se descarta. El hueco temporal del partido (`0x8102D730`) solo toma la elección del hueco de su `+1` si su registro tiene la misma huella. La carga del juego lee el archivo desde 0 en trozos de 16 KB y para en `0xD0000`: el trozo que llega a `0xD0000` es el momento de leer el bloque. **Al guardar, NANDSafeOpen copia antes el archivo original** (lectura en modo 1 que cruza `0xD0050`) a `/tmp/sys/pm3usma.dat`: esa lectura no debe recargar el bloque, o se pierden las elecciones aún sin guardar. Con el bloque presente, el juego original carga y guarda la partida igual.
- **Empaquetado de los huecos en la partida:** `0x805A25D4(buffer)` empaqueta los 32 huecos (`0x805A2738` por hueco, `0x1B58` bytes cada uno en el archivo) y `0x805A263C(buffer)` los desempaqueta: por hueco `0x805A31EC(buffer, hueco)` lee la cabecera y el registro, luego los 40 jugadores (`0xE4`), y pone `+0x01` = índice. Los llama la tabla de secciones de la partida principal (`0x805A3E94` / `0x805A3EB0`, que hacen `lwz r3, 0x68(r3)` y saltan; tabla en `0x80D3BE98`) y, `0x805A263C`, también `0x80839700` y la carga del arranque `0x80C89A9C`.
- **Campos y anchos en el archivo:** `0x805A31EC` decodifica con `0x8080C0C8(origen, destino, tabla)`, un lector de campos de bits (un byte de salida por campo, el ancho de cada uno en la tabla, `0xFF` fin). Tabla de cabecera y registro `0x80CEB828` (162 campos): `+0x00` en uso 2 bits, `+0x01` índice 5, `+0x02` equipo base 7, … `+0x5D` (= registro `+0x1B`, banderas) **5 bits: las banderas `0x20` y `0x40` no se guardan**; nombre 10 × (5 + 8) = 13 bits; `+0x14` subrayado 2, inicial 5, ciudad 8, marca 6, color de marca 2, color del logotipo 4, equipo base del registro (`+0x1A`) 6; letras `+0x30..+0x36` 5 bits cada una (por eso `0xFF` vuelve como `0x1F`). Un valor más ancho que su campo vuelve con sus bits bajos.
- **Carga del arranque** `0x80C89A9C` (traza en el juego): reserva `0xD0000` en el montón MEM2, lee la partida y, por cada sección (`0x805DA828(i)`, válida si `0x805D54D4` da 0), la desempaqueta; si no es válida, valores por defecto (`0x8059CD60` para los huecos de Arrange). El último trozo leído (`0xD0000`) llega antes que el desempaquetado: en ese momento los huecos de `[0x8104E1D8] + 0x3AC` aún están vacíos (`+0x00` = 0), y justo después de `0x805A263C` ya tienen los equipos de la partida, antes de que nada los dibuje.

*Uniforme importado: ganchos verificados G1–G4* (7 de noviembre de 2026; desensamblado + ejecución con NAND aislada, cambios en memoria y capturas; detalle en `local/analysis/arrange/uniform/re.md` y `spike/spike.md`)
- **G1 — Cuerpo propio por personaje, aislado del atlas global.** El cuerpo se compone por personaje en `0x806CC2EC` desde las ranuras del personaje: la de textura del cuerpo es `char+0x8C` {tipo `0x80D617B8`, pack `0x6A1`, id `0x4000D800`, **puntero resuelto en `+0xC`**} y la de paleta `char+0x9C`. El puntero resuelto por defecto, `0x977A2720` (descriptor de 36 bytes con los texels en `+0x08`), es **global**: lo comparten todos los personajes, por eso en el spike casa y visitante salían iguales. **Aislamiento:** apuntar `char+0x8C+0xC` a un descriptor propio (copia de los 36 bytes con `+0x08` → texels propios en MEM2) solo cambia ese personaje y deja el global intacto; la paleta ya es por modelo (objetos `0x8114E940` casa / `0x8114E968` visitante, datos en `0x8119E6E0` / `0x8119ED40`). Prueba [JUEGO]: en el editor Uniform, casa con un atlas (negro, «Aguilas») y visitante con otro (blanco, «Leones») a la vez, con `0x977A2720` sin tocar (seguía apuntando a `0x977A2960`). El compositor lee `char+0x8C` cada cuadro pero no re-resuelve: el puntero propio persiste hasta el siguiente `0x806DC9E8`. En el partido cada jugador tiene su `char+0x8C` (lo llena `0x806DC9E8` por jugador desde `0x806C0E88`/`0x806C05D8`): el mismo redirigido aísla local de visitante [INF del CÓDIGO; integración de partido completa pendiente].
- **G2 — Logo de gorra/casco/pecho sin recuadro e inicial suprimida.** La letra de gorra (`desc+0x0C` → struct `0x974A2F80`) y la de pecho (`desc+0x1C` → `0x974B3C20`) se componen como decals 64×32 (tipo 1, `0x806CC9DC`) sobre la cara frontal de la gorra y el pecho. **Corrección al plan:** apuntar el decal de la gorra a texels transparentes **no** quita la inicial, deja un recuadro negro, porque el compositor del decal parte de un objetivo 64×32 negro y el alfa no deja ver la tela (el decal del pecho sí tolera transparente sin recuadro). **Solución limpia:** sustituir el decal de la gorra por un 64×32 **opaco** = relleno del color de la gorra (navy) + el escudo centrado; se compone como lo hacía la «L» original, sin recuadro. El decal de pecho se deja transparente (paleta compartida con la gorra: entrada 0 = alfa 0, 1 = navy, 2.. = escudo). Prueba [JUEGO]: las dos gorras muestran el escudo CBC sobre navy, sin recuadro ni «L»; el pecho muestra el rótulo horneado sin «L». Alternativa (hornear el escudo dentro del atlas de la gorra): la cara frontal de la copa es solo **atlas x112–128, y0–28** (≈16 px de ancho, medido con sondas de cuadrantes), demasiado pequeña; el decal opaco 64×32 da más resolución.
- **G3 — Mapa (gestor, idx) → (hueco, lado).** El gestor de uniformes es `[0x81033438]`; sus descriptores están en `gestor+0x2908 + idx×0x44`. En el editor idx0 = casa e idx1 = visitante [JUEGO]: el personaje de casa tiene `char+0x1BC0 = 0x81150730` (descriptor idx0) y el de visitante `0x81150774` (idx1). Quién llena el idx desde el registro del hueco: `0x805A83F0(registro)` (idx 0/1), `0x806C10FC(idx, bytes, inicial)` y sus cuatro llamadores (`0x806C05D8`, `0x806C0774`, `0x806C07C8`, `0x806C0878`), y `0x80BC1558` (Temporada). Limpieza del gestor: `0x806BD974(g, modo)` (carga) y `0x806BD8D0` (destructor) [CÓDIGO].
- **G4 — El número del dorsal se conserva al sustituir el cuerpo.** El número usa otras ranuras: `char+0xAC`/`char+0xBC` (texturas, pack `0x6A1`, ids `0x4002A7C0`/`0x40026580`) y `char+0xCC`/`char+0xDC` (paletas), que `0x806DEFAC` llena desde `desc+0x24..+0x30` y que `0x806CD258` dibuja sobre la base. Cambiar solo la textura del cuerpo (`char+0x8C+0xC`) no toca esas ranuras. Prueba [JUEGO]: tras redirigir el cuerpo, `char+0xAC` seguía {`0x80D617B8`, `0x6A1`, `0x4002A7C0`, `0x977BF6E0`} y `char+0xBC` {…, `0x977BB4A0`} en los dos modelos; el número va en la espalda, no visible en la vista frontal del editor.

## 8. Escenas, menús y preparación de un partido

**Gestor de escenas** (puntero en `0x81033268`; objeto con vtable `0x80D4EB88`):

| Offset | Campo |
|---|---|
| `+0x400` | objeto de la escena actual (su fase en `+0x38`, un campo de control en `+0x48`) |
| `+0x404` | ID de la escena siguiente |
| `+0x408` | ID de la escena actual |
| `+0x40C` | ID de la escena anterior |
| `+0x410` | u8: hay petición de cambio (corregido el 9/11/2026; antes «transición en curso») |
| `+0x412` | u8: sustituir la cima del historial |
| `+0x413` | u8: no tocar el historial (antes «confirmar el cambio»; el benchmark pone `+0x410` y `+0x413`) |
| `+0x418` | mapa id de escena → cursor guardado (`0x8064F988` guarda, `0x8064F9E4` recupera) |
| `+0x428` | historial de ids de escena (lista enlazada; «atrás» = id `0x1A1`) |

Detalle del cambio de escena, las fábricas y el framework de pantallas: «Framework de pantallas y menús de Arrange», al final de esta sección.

**IDs de escena conocidos:**

| ID | Escena |
|---|---|
| 1, 2 | pantallas de arranque y correa (fases 5 y 6 esperan una pulsación) |
| 3 | vídeo de apertura (`+0x48 = 3` lo cierra limpiamente) |
| 4 | pantalla de título ("Press +"; sin pulsar nada arranca la demo CPU contra CPU) |
| 409 | el campo: partido en juego en Exhibición; 411 Temporada, 412 Liga, 413 MLB Life, 415 Success (el gestor, `0x8064F1E0`, carga el campo de 409..413 y 415 en la misma rama, según el modo `config+0xD`) |
| 419 | escena previa al arranque (aparece en los registros antes de la 1) |

**Preparar un partido desde código** (como hace el benchmark: Yankees contra Colorado en Coors Field, CPU contra CPU):
1. Escribir `0x4D4C4208` ("MLB\x08") en `r13-32744`.
2. Llamar a `0x80C8BAF0`, el inicializador de partidos del juego.
3. `config = *(0x8104E1D8)`, `common = *(0x8103D118)`.
4. Equipos: `config+19 = 3` (Yankees), `config+20 = 27` (Rockies).
5. Para cada lado (0, 1): escribir el ID del equipo en `common+1752+lado·2204` y `common+1753+lado·2204`, y llamar a `0x80973828(lado, equipo)`. Cada lado ocupa 2.204 (`0x89C`) bytes.
6. `0x807A8BE8(27)` devuelve el estadio del equipo (Coors Field); se escribe en `config+31` y `common+4`.
7. `config+18 = 0`, `config+13 = 0` (Exhibition), `config+14 = 0` (ningún mando humano), `config+26 = 3`, `config+27 = 3`, `common+976 = 0` (u16), `common+978 = 0` (u8).
8. Siguiente escena = 409 y `+0x413 = 1`.

**Puntos de código ligados a menús:**
- **Home Run (Practice):** `0x8057BEEC`, tabla de saltos de 10 entradas acotada con `cmplwi r3, 9`.
- **Vista de fildeo:** `0x8092F450`, tabla de 9 entradas indexada por un byte, sin comparación previa.
- **Exhibition → LINEUP:** `0x80663264` llama por `bctrl` a `0x80664C30`.
  - En `0x80664C18` hay cinco funciones seguidas que dtk tomó por una sola. `C20`, `C28` y `C30` son getters de dos instrucciones llamados solo desde la vtable `0x80D5183C`.
  - Quedan unos 450 candidatos parecidos sin revisar.
- **Mandos por modo:** Exhibition, Home Run y otros modos piden Nunchuk o mando Clásico. Sin Nunchuk se ofrece "Power Pros via Wii Remote".

**Modo Temporada, recorrido con el mando** (19 de octubre de 2026; mando de GameCube por guion, `WIICOMPILED_PAD_SCRIPT`):
- **Arranque hasta el menú principal:** aviso de la correa (dos A) → «Loading data» → logos de Konami, 2K Sports, licencias y Power Pros Production (se saltan con Start) → título hacia los 32 s → pantalla de mandos («You can use the following Controllers»), que espera una pulsación → menú principal.
- **Menú principal:** 12 opciones en 3 filas: Exhibition, Success, Home Run, Practice / MLB Life, Season, League, Arrange / Wii Remote, Shop, Baseball Cards, My Data. El cursor empieza en Exhibition. Al cambiar de mando sale «1P Nintendo GameCube Controller detected».
  - **Cómo está hecho** (15 de diciembre de 2026; análisis estático, decomp y el botón PORT SETTINGS del recomp).
    El detalle completo está en `local/analysis/mainmenu-button/informe.md` e `implementacion.md`.
    - **Escena y fases:**
      - Escena 5, en C++: fábrica `0x80643330` (objeto de `0x8120` bytes), constructor `0x806433A4`, destructor
        `0x806437BC`, vtable `0x80D4D8CC`.
      - Entrada `0x80643CFC`, que llama al armado `0x80644B44`.
      - Cuadro `0x80643DAC`.
      - Botón elegido `0x80645EE0`, cada cuadro: la escala sube de 1,05 a 1,2, z pasa a −199 y la imagen pasa a la
        mitad «seleccionada».
      - Fundidos `0x80646690` y `0x80646718`.
    - **Tablas:**
      - `0x80D4D790`: botón → modo.
      - `0x80D4D7F0`: posiciones 3D. x = ±83 y ±249; y = 190, 65 y −60. Se aplican una sola vez, al armar.
      - `0x80D4D610`: por modo, escena siguiente, textura y rectángulos normal/seleccionado.
      - `0x80D4D880`: modo → texto de ayuda. Los textos son cadenas u16 de la rodata (`0x80D4D9A8`), no mensajes.
    - **Cada botón:**
      - 5 nodos de `0xF0`, 4 mallas de óvalo y un prisma de 4 caras con la etiqueta, que gira al elegirlo.
      - Las etiquetas están en el atlas `env_mainmenu.pack 0x2A920`, en celdas de 166 × 64 con la versión
        seleccionada en v + 256.
      - El juego trae una etiqueta sin usar, **DISPLAY STYLE** (0,128), con su texto de ayuda n.º 7 («Change the
        display settings!»).
    - **Cursor:** genérico de rejilla en `+0x293C`, con cuenta 12 y ancho 4. El índice elegido está en `+0x2964`;
      `+0x2938` es un equipo al azar, el del dibujo del recuadro de ayuda.
    - **A:** guarda el modo y pasa al estado `0xF`. El aviso del mando (`0x806446B0`) cambia de escena.
    - **Todo da por hecho 12 botones:** arrays empaquetados en el objeto y una decena de bucles con `cmpwi 0xc`.
    - **Botón 13 del recomp** (`hle/mlb/mainmenu_port.cpp`):
      - Vive en un bloque propio y repite el cuerpo del bucle del armado.
      - Filas en y = 204, 113 y 22; el botón 13 en (0, −69). Escala 0,8 sobre el nodo de la primera malla, porque
        la capa visible cuelga de R y no de A.
      - El destello es 2D: se escala y se recoloca aparte.
      - La entrada propia y la máscara de los mandos (`0x805EF2D8`–`0x805EF2F8`) actúan mientras corre el cuadro.
      - `fn_80023E30` recibe esquinas (u0, v0, u1, v1), no ancho y alto.
- **Pantallas del modo Temporada** (entrar, temporada nueva, menú, MLB Data): en [Modo Temporada › Pantallas y menús](#pantallas-y-menús).
- **Para los guiones:** los tiempos varían de un arranque a otro (la charla de presentación empezó entre los 84 y los 160 s), así que un guion de tiempos fijos se descuadra; mejor pulsar L repetidamente hasta pasar la charla.

Fuentes: `wiicompiled-match-benchmark.patch` (`match_benchmark.cpp`), `docs/wiicompiled-feasibility.md`.

### Framework de pantallas y menús de Arrange

9 de noviembre de 2026. Análisis estático: pseudo-C de Ghidra de unas 4.250 funciones (Arrange, el framework y lo que llaman), sacado de un volcado de MEM1 tomado en Arrange con `tools/ghidra/PowerProsBatchDecompile.java`, más el desensamblado y el volcado para vtables y tablas. **Nada de esto se ha comprobado en ejecución todavía.** Notas completas (privadas): `local/analysis/arrange/ghidra/notas-framework.md`, `notas-menus.md` y `notas-uniform-listas.md`.

**Toda pantalla es una tarea con máquina de estados.** Clase raíz vtable `0x80D4DCB8`, despachador por cuadro `0x8064BC4C` según el estado `+0x38` (`0x80588710` lo cambia): 1 → vt `+0x24` pedir packs; 2 → `+0x28` esperar la carga; 4 → `+0x30` **construir** y luego `+0x60` compilar las listas de imágenes de cada capa; 5 → `+0x34` transición de entrada; 6 → `+0x38` **bucle de entrada**; 7 → `+0x3C` transición de salida; 8 → terminada; 9–11 modales. Las 404 vtables de pantalla del juego tienen esta raíz. La base de menús es `0x80D99490` (ctor `0x807A5570`): 14 capas de diseño en `+0xC70 + k × 0xE0` (`0x805862FC(pantalla, k)`), listas de imágenes estáticas en `+0x28F0[k]`. Encima, `0x80D4F270` añade `+0xD0` (configuración en `+0x2929`; el byte `+0x292A` enciende la barra de botones estándar: pack `0x647`, `0x400775D0`, capa 7). `+0x1A70`/`+0x1A8C` son los animadores de transición de las capas, no la barra de ayuda.

**Qué sobrescribe una pantalla derivada:** `+0x24` (sus packs, `PackSet_add 0x8064FEB0`), `+0x30` (sus widgets, después de la base), `+0x38` (entrada), `+0xB8(índice)` (A: elige la escena siguiente; devuelve ≠ 0 para salir), `+0xBC` (B: la base pide «atrás»), `+0x8C` (refresco tras la entrada), `+0x94`/`+0xB0` (añadir nodos propios a las animaciones de entrada/salida), `+0x18` (liberar). Las imágenes estáticas (`0x807A642C` / `0x807A64F4(pantalla, pack, id, capa)`) solo se pueden añadir dentro de `+0x30`: `+0x60` compila esas listas una sola vez justo después.

**Una pantalla no crea a la siguiente: pide un id de escena.** En A, la derivada llama `vt+0xC0(this, id, modo)` (`0x807A6160`: guarda `+0x1AE4` = id, `+0x1AE8` = modo; no es un id de mensaje) y pasa al estado 7. Al acabar la salida, `+0xC8` (`0x807A616C`) entrega el id al gestor (`0x8061459C`: `+0x404` = id, `+0x410` = 1). El gestor (`0x8064F1E0`) mata la pantalla actual, anota el id en el historial y llama a la **fábrica** de la tabla `0x80D4DDE8[id]` (8 bytes por id; lectura `0x8064E160`), que reserva, construye y cuelga la pantalla con `0x80062254(pantalla, gestor, −1)`. **Atrás** es el id `0x1A1`: el gestor saca la cima del historial y **reconstruye** la pantalla anterior desde su fábrica (no hay pila de objetos vivos); para volver a la misma fila, la pantalla guarda su cursor antes de salir con `0x8064F988(gestor, id, índice)` y lo recupera con `0x8064F9E4`.

**Escenas de Arrange** (ids `0x4E`–`0x6A`, de la tabla; comprobado en el volcado): `0x51` menú Arrange (`0x80D3C0A8`, abre `0x53`, `0x5E`, `0x5D`, `0x62`, `0x4B`, `0x69`, `0x52`), `0x53` Original Team (`0x80D3D3B8`: OK, TEAM NAME/MARK, UNIFORM, HOME STADIUM, RESET TO BASE TEAM; abre `0x54`, `0x5B`, `0x5C`), `0x54` Team Name/Mark (`0x80D3DAB0`, abre `0x55`–`0x5A`), `0x58` lista Team Mark (`0x80D3D4B0`), `0x59` Logo Text (`0x80D3CEC8`), `0x5B` **Uniform** (fábrica `0x805C9BF8`, `0x80D3E1E0`), `0x5C` Home Stadium (`0x80D3DE58`), `0x6A` teclado genérico (`0x80D991F0`). **El id `0x68` no tiene fábrica** y nadie del REL lo pide. La clase de Original Team también la usa MLB Life (Expansion Team, escena `0xC2`): tocarla afecta a los dos modos.

**Menús: no hay tabla de opciones, hay cuentas fijas en el código.** Cada menú crea N botones en bucles con N escrito (7 el menú del equipo, 5 Original Team, 8 Team Name/Mark); los dibujos salen de tablas pequeñas (`0x80CEB9E8[7]`, `0x80CEDD10[2][5]`, `0x80CEE2C0[8]`) y el cursor es la lista genérica preparada con `0x805F76BC(lista, N, orientación, 0)`. La opción → escena es una cadena de `if` en `+0xB8` (Original Team `0x805BB3F0`: 0 → `0x1A1`, 1 → `0x54`, 2 → `0x5B`, 3 → `0x5C`). En Original Team el 5 aparece en 12 sitios (fábricas con tamaño `0x74B0`, arrays del ctor y del destructor, bucles de construcción, la lista, la tabla de dibujos, el cursor, la cadena de escenas), y los arrays no pueden crecer en su sitio.

**Posiciones: salen del pack, no del código.** Cada dibujo del pack trae su posición y su escala, que `Node_setPackImage` (`0x8001DFB8`) aplica al nodo; además hay localizadores (posición s16 x, y) que se leen con `0x80020CA0(&vec, pack, id)`. Team Mark calcula el paso entre filas restando localizadores (`0x400736B8`/`BC`/`C0`); Original Team pone sus filas en x = 24, y = 85 + 39·i, que vienen de los dibujos. Un elemento nuevo se puede colocar a partir de los existentes (posición de la fila vecina + paso) en lugar de con coordenadas inventadas.

**Lista genérica** (ctor `0x805F75BC`, `0x6C` bytes; preparar `0x805F76BC`): solo guarda el índice, no dibuja. Número de entradas, entradas por línea, cuatro modos de borde, desplazamiento continuo o por páginas, filas/columnas visibles y entradas deshabilitadas; `0x805F7A60` = índice actual, `0x805F77E8` = ponerlo. El resalte lo dibuja cada pantalla (en Uniform, una caja animada `0x805E934C` en `+0x2938`, colocada en el nodo de la fila por `0x805CB528`). La pantalla de estadio de Arrange (`0x80D3DE58`) es el ejemplo del juego con número de entradas variable, desplazamiento animado y barra.

**Pantalla Uniform:** las 12 filas se crean en `0x805CB8FC` con los dibujos del pack `0x94C` (tabla `0x80CEE578`; el rótulo viene pintado en el dibujo), sin ninguna posición escrita en el código. El cursor de la columna da la vuelta (OK ↔ CANCEL). Los nodos de `+0x35C0` marcan filas no disponibles (tabla `0x80CEE534`). `0x805CBD04` no es una función (es parte de `0x805CBA8C`, paneles HOME/ROAD). Las ventanas LINE TYPE (`+0x4860`) y de colores (`+0x4864`) comparten la base `0x805C8880`; la pantalla las abre y cierra con sus modos 1–3 a través de `+0x4868`. El 12 está escrito en unos 10 sitios.

**Uniformes importados en la ventana LINE TYPE** (9 de noviembre de 2026, parche `wiicompiled-arrange-uniforms`; visto en ejecución): la ventana (`0x805C8AD8`, objeto `0x480`) se construye en `0x805C8CE8` y se refresca en `0x805C8F28` (también desde el thunk de su interfaz `0x805CCF70`). Su lista `+0x1F0` admite más entradas que celdas: con `0x805F77D0`/`0x805F77D8(lista, 3 + N)` la entrada del juego (`0x805CA8A4`) recorre y da la vuelta sola. Las tres celdas (`+0x470..`, panel `0x807127FC`) tienen el origen en su **esquina superior izquierda**. El nodo `+0x270` dibuja **un solo SURF de 4 quads**: el quad 0 es la palabra «LINE» de la barra (textura 0) y los 1–3 los tres tipos de línea (70 × 64, textura 1); el nombre del tipo es el nodo `+0x370` (pack `0x93B`), cuyo origen es el **centro superior** del dibujo. Mover (`0x805CB0BC`) y A (`0x805CAF4C`) escriben el tipo = índice; al abrir (`0x805CACC8`) el juego copia los 10 bytes del lado en `pantalla + 0x486D` (tipo en `+4`) y B (`0x805CB064`) los restaura.
**Ranuras del uniforme, carga diferida:** `0x806DC9E8(personaje, desc)` solo guarda `desc` en `personaje + 0x1BC0`; si el personaje aún no está listo (`+0x1BD5 == 0`) marca `+0x1BC6 = 1` y las ranuras las rellena después `0x806DEFAC(personaje)` desde otro camino (`0x806BF728`, `0x806BFA18`, `0x806DCFB4`). Lo escrito en las ranuras justo después de `0x806DC9E8` se pierde (visto: Original Team mostraba el uniforme del juego tras OK); hay que escribir después de `0x806DEFAC`.
**Paleta del cuerpo por piezas, exacta** (9 de noviembre de 2026; comparada entrada a entrada con el juego en marcha: 70 de 70 en casa y visitante): `0x806BDE24(gestor, idx)` parte de la plantilla `PWM_arrange_uniform.pack` `+0x20` (256 RGB5A3) y escribe con `0x8001614C` el claro / medio / oscuro de cada pieza (colores de `PWM_arrange_color.pack`: «1UAP» en `+0x20`, 32 entradas de 12 bytes desde `+0x24`, claro `+0`, medio `+4`, oscuro `+8`) y mezclas `0x806BF3F8(a, i0, b, i1, i)` = `a·(1 − t) + b·t` con `t = (i − i0)/(i1 − i0)`, en coma flotante simple, productos y suma redondeados por separado (sin FMA) y truncado. `0x8001614C` guarda un color opaco como RGB555 y si no (alfa < 255) como RGB4A3: las mezclas de 1/3 dan alfa 254 (p. ej. visera `0x52`, `0x5B`). La mezcla del pantalón relee la entrada `0x71` ya cuantizada (`0x80016264`). Implementado en `tools/uniform-studio/pieces.cpp`; el atlas del cuerpo son los índices C8 de `PWM_mdl_main_Common.pack` `+0xDA40`.
**El número del uniforme** (9 de noviembre de 2026; desensamblado y tablas del volcado de MEM1): `0x806CD258` lo dibuja encima del cuerpo compuesto, como quads con posiciones y UV en píxeles de unas tablas de MEM1. Dorsal (textura C8 de 128 × 128, `PWM_mdl_main_Common.pack` texels en `0x267C0`): 1 cifra en x 80–112, 2 cifras en 64–96 / 96–128, 3 cifras en 64–85 / 85–106 / 106–127, todas en y 88–120 del atlas del cuerpo; glifos de 32 × 32 (`0x810339E8`) o de 16 × 32 para 3 cifras (`0x81033948`). Número pequeño del pecho (textura de 64 × 64, texels en `0x2AA00`, glifos de 16 × 16 en `0x810338A8`): 8 variantes de posición (`0x810334A8`–`0x81033728`, celdas de 8–12 × 12 hacia x 2–62, y 28–59). Paleta (`0x806BEEF4`, sobre la plantilla `PWM_arrange_uniform.pack` `+0x240`): entrada 3 = claro del color UNIFORM # (`gestor + 0x708`), 4–30 mezcla hacia el claro de # OUTLINE (`+0x808`) con `t = (i − 3)/28`, 31 = borde, 32 = borde con alfa 0, 33–51 el borde con alfa de 0 a 255 (`t = (i − 32)/20`) y 52 = borde opaco, con la misma mezcla que el cuerpo. Uniform Studio lo reproduce (`pieces.cpp`). **Estilo de número por uniforme:** `0x806DEFAC` pasa `desc + 0x3C` (estilo 0..13) por dos tablas: `0x80D73A1C[estilo]` → `info + 0xB4` (`info` = `personaje + 0x44`; −1 sin número en el pecho, 0..7 posición) y `0x80D73A58[estilo]` → `info + 0x128`. Estilos: 0–2 y 7 sin pecho, 3–5 posición 0, 6 posición 7, 8–13 posiciones 1–6. Arrange usa el 9 (posición 2; visto en el gestor). `0x806CD258(compose)` lee el número en `[compose + 4] = info` (llamada real desde `0x806CC2EC`); el runtime de los uniformes importados cambia `info + 0xB4` tras `0x806DEFAC` y desplaza las tablas de posición solo durante esa llamada.
**El muñeco (pawapurokun) por piezas** (9 de noviembre de 2026; `tools/uniform-studio/game_doll.py`): `PWM_mdl_main_Up.pack` trae el cuerpo `pM_U_pawapurokun` (con los zapatos), `pM_U_head_cap` / `pM_U_head_helmet` y `pM_U_hand_R/L` en PJ7M. El esqueleto está en el propio PJ7M del cuerpo: raíz `+0x10` traslaciones locales (19 × 16 B), `+0x14` escalas, `+0x1C` matrices de bind inversas (3 × 4), `+0x20` envolventes `{u8 hueso, s8 %} × 2` (el segundo peso en negativo), `+0x2C` 19 huesos, `+0x30` 16 envolventes. La entrada de malla es `{u16 material, u16 submallas, →}`; cada submalla elige con su primer u16 una lista de matrices de la escena (`+0x08`/`+0x0C`) y PNMTXIDX / 3 es la posición en esa lista (id < 19 hueso, si no envolvente − 19). Los vértices están en espacio de modelo en la pose de reposo (una T). `0x806DAF80` pone la cabeza en el hueso 17 y las manos en el 11 (derecha) y el 16 (izquierda) con `W[j] · rot(IB[j])` (`[personaje + 0x250]`: 19 matrices de modelo posadas). Los materiales con el segundo color negro son las cáscaras de contorno. La pose de pie del menú viene de una animación comprimida (`Select_motion.pack`, sin decodificar); el Studio usa una pose aproximada propia.

**Lados en espejo y muñequeras** (10 de noviembre de 2026; medido en la malla de `game_doll.bin`): en el cuerpo, los triángulos del atlas de 128 × 128 de la mitad derecha y de la izquierda caen casi en las mismas celdas de UV (172 de 204 celdas de 4 × 4 px; las piernas, todas). Mangas, pantalón y lados de la gorra comparten píxeles, así que lo pintado ahí sale en los dos lados, en espejo; solo pecho y espalda son únicos. Las muñequeras son dos materiales del propio cuerpo, cada uno con su textura de 32 × 16 (roja en el menú), que no salen del atlas del uniforme; debajo, el brazo sigue con el color de la manga. Ese antebrazo (256 triángulos por los dos brazos) tiene todas sus UV en un solo punto del atlas, `(61, 86)` en píxeles: es de un color liso y no admite dibujo. Cada muñequera tiene su propia cáscara de contorno (una pieza de 96 triángulos que solo la rodea a ella).

**Glifo de un botón del mando:** `0x805D4D90(botón, 0)` (4 = A, 5 = B) devuelve la imagen ya resuelta y luego `Node_setPackImage(nodo, 0x1F, imagen)`; lo usa el juego en más de 40 sitios. `0x8055F810` no existe en este volcado (memoria a cero). Barra propia de Uniform y Team Mark: glifo y rótulo con `0x805CFDCC(padre, tipo 0..10)`, colocados con localizadores que cambian con el tipo de mando (`0x805F44A0`). Mando: los botones lógicos se traducen por la tabla `0x80D41EB8`; arriba, abajo y laterales con repetición (`0x805EEE30`), A y B solo al pulsar (`0x805EEB70`).

### Equipos de Success en Exhibition

(4 de diciembre de 2026; desensamblado, pruebas en vivo con el canal de la sonda y puntos de vigilancia; parche `wiicompiled-success-teams`, opción `[exhibition] success_teams`.)

- **Ids de equipo** (clasificadores `0x80C88xxx`): 1–`0x20` MLB y All-Star (`0x80C88DB4`), `0x21`–`0x40` Arrange (`0x80C88E18`), `0x43`–`0x4C` los diez de Success (`0x80C88F90`), `0x4D`–`0x50` Mii (`0x80C88FB0`), `0x5D`–`0x7A` los AAA de MLB Life (`0x80C88FD0`). Según los logos `env_scs_teamlogo01..10` (`0x807B3250`): `0x43` Golden Apples, `0x44` Gigantes, `0x45` Guava Strawberrys, `0x46` Mon Mon Monkeys, `0x47` Galaxy Sharks, `0x48` Green Apples, `0x49` Burgers, `0x4A` Mach Socks, `0x4B` Aegis, `0x4C` Wild Jokers.
- **Lista de equipos de Exhibition:** `0x807BA280(tipo, índice)` → id y `0x807BA47C(tipo, id)` → índice; 8 tipos de lista (salto en `0x80D9D348`), cuentas en `0x80D9D2E8`, ids en `0x80D9D148` (+0 los 30 MLB, +0x78 MLB con All-Star, +0x120 Arrange `0x21`…, y +0xF8/+0x108/+0x114 los Mii). Exhibition usa el tipo 3 (64: 32 MLB/All-Star y 32 Arrange). La cuadrícula (constructor `0x807B8D5C`, cuenta en `+0x60`) guarda un puntero por casilla en un array fijo de **68** (`this + 0x4D0`; el constructor limpia 2 × 32 + 4, el destructor `0x807B90EC` recorre 68: es el tamaño de la lista 5, con los Mii): una lista más larga pisa el objeto (probado con 74: cuelgue al dibujar). El objeto mide `0xD10` y lo reserva un solo sitio, `0x807B8CA0` (`li r3, 0xD10` en `0x807B8CD8`, luego `0x8005B1B8` y el constructor). Solo 19 instrucciones de siete funciones usan el array (constructor, destructor, `0x807B933C` que crea las casillas, y los lectores `0x807BA118`, `0x807BA14C`, `0x807BA1E8`, `0x807BB494`). **Casillas propias para Success** (6 de diciembre de 2026): con la opción, el runtime responde a esas instrucciones (sustituciones de inmediatos del traductor, ahora también en `lwz`/`stw`) con el array en `+0xD10` de un objeto de `0xD10 + 80 × 4` bytes y el bucle del destructor en 80; mientras se construye la cuadrícula, las cuentas de las listas 3 y 5–7 suben 10 y los lugares nuevos son los diez de Success. Sin la opción, los valores originales. Cambiar en memoria un id de la tabla de Arrange por `0x43` ya muestra el equipo de Success con su logo y su uniforme en la cuadrícula, el VS y HOME/ROAD.
- **Tablas por rango de id (en `0x8103CF88`):** registros de jugador de `0xB0` bytes (`[+4]` tamaño): ids 1–1300 en `[+8]` (MLB), **4001–5000 en `[+0xC]` (Success)**, 5001–5320 `[+0x10]`, 5321–5520 `[+0x14]`, 6001–7000 `[+8]`, 7001–9000 `[+0x1C]`, 9001–12000 `[+0x20]` (MLB Life); lector `0x808621F4`. Rosters por equipo (`0x8103CFB8`: 8 bytes por entrada, 40 por equipo): MLB en `[+0x10]`, `0x41`–`0x42` en `[+0x14]`, **Success en `[+0x18]`**, Arrange en `[+0x1C]`; lector `0x808623CC`. Alineaciones guardadas (`0x8103CFDC`, `0x48` bytes: dos juegos de 9 entradas {u16 id, posición en el nibble alto del byte 2}, sin DH con la casilla 9 vacía y con DH): MLB `[+0x2C]`, **Success `[+0x34]`**; lector `0x80862538`. Fuera de Success los punteros de Success valen 0; al entrar a un modo los ponen a cero `0x8092B4FC` y `0x80B86734`.
- **Armado de los dos equipos del partido:** `0x8067275C` mira el tipo de id de cada lado (`0x805F0FA0(lado)`): MLB → `0x80973828(lado, equipo)` (de ahí `0x80973664`, que solo usa los lectores genéricos de arriba), Arrange → `0x80672CDC`, Mii → `0x80650AD8`. **Los ids de Success no tienen rama** y el equipo queda vacío (alineación de 9 «P» sin nombre). Llamar a `0x80973828` con el id de Success, con las tablas puestas, da el roster y la alineación.
- **Rama Mii del armado y la función más grande del REL** (4 de diciembre de 2026, solo estático): `0x80650AD8` → `0x80650BCC` → `0x806562E8` → `0x80652CFC` (`fn_1_DD6A8` del decomp, 0x35EC bytes, un `switch` grande con tabla de saltos en el propio cuerpo). `0x806562E8` saca tres valores de un gestor (`0x806CEECC`, lectores `0x806CF3A0`/`0x806CF344`/`0x806CF32C`) y llama a `0x80652CFC(this+0xC, …)`. `0x8067275C` es la ranura `+0xD8` del vtable `0x80D52190`, la escena **`0x0B`** (fábrica `0x80672598`, ctor `0x806725F8`). Base de texto del REL en memoria `0x80575654`, de datos `0x80D39080` (decomp `.text:X` → `0x80575654 + X`).
- **`0x809DAF8C`** (`fn_1_465938`, 0x42D0 bytes): su único llamador es `0x809FDE40`, la ranura `+0xB8` (opción elegida) de la escena **`0x194`** (vtable `0x80E74BC0`, fábrica `0x809FDD18`, ctor `0x809FDD78`). Corre si el bit 1 de la palabra devuelta por `0x809A9890` es 0; luego pide la escena que devuelve `0x80A0E460` con `vt+0xC0`. Hace unas 490 escrituras en un estado global del REL con `0x809D9DA0(i, a, b)` (324 llamadas) y `0x809D9FD8(i, v)` (164). En la otra rama (antes) la escena pide `0x191`.
- **Jugadores de Success en el disco:** `ScsPlayerData.pack` tiene registros de `0xB0` completos (sin tabla; se encuentran por el id 4001–5000 y el nombre). La primera mitad (antes de `0x4C0`) es el equipo AA, Green Apples: Marvin Lesman (4002, CF), Sittch W (4005, P), Frank Henry (4006, LF) y Tom Osam (4007, C). La segunda es el AAA, Golden Apples: Marvin, Sittch, Joey (4008, SS) y Terry Cooper (4009, 1B). `ScsEnemyData1.pack` y `ScsEnemyData2.pack` traen los rivales en bloques de 10 (la estrella y P C 1B 2B 3B SS LF CF RF genéricos con nombres temáticos): Walter Hudson (4011, Burgers), Slow Jim (4013, Mach Socks), Wall Rocky (4012, Aegis), Jonathan Diamond (4004, Wild Jokers), Rugged Morgan (4014, Gigantes), Matt Bell (4015, Strawberrys), Scott Pithecus (4016, Monkeys), Gilgamesh Star (4003, Sharks) y otra vez los Sharks con Sittch (4010). El resto de un roster de Success lo genera el modo.
- **Campos del registro:** posición principal `(+0x5C >> 6) & 15` (`0x8057BD3C`); **equipo en el bit `0x285`, 8 bits** (el id: `0x48` en los de Green Apples, `0x49` en los de Burgers…). El uniforme de un jugador de Success sale de ese campo: un genérico clonado de otro equipo juega con el uniforme de ese equipo.
- **Personajes especiales:** `0x806C11EC(registro)` toma el id (`+0x4C` del registro desempaquetado, `0x805C64F8`): 4001–4016 → un índice propio (salto en `0x80D56C40`), 4017–4056 → `0xF`, el resto → -1. Esos personajes llevan cara (campo de cara 0) y piezas propias que solo carga Success. En Exhibition, con sus ids, el partido se cuelga en «NOW LOADING» o se cae al dibujar: el material de un modelo vale `0x80D5F748`, la vtable del objeto de 6 piezas de `char + 0x44`; lo asignan `0x806DF138` → `0x806D8800` → `0x800157E0`. Con otro id (≥ 4201) juegan como jugadores normales, con su nombre y sus estadísticas. Las caras de partido `PWM_mdl_face_success*` están en la tabla de caras `0x80D57C28` (`0x54` bytes por entrada, 247; índices 225–245; `0x806C347C`).
- **Uniformes:** descriptores de `0x44` bytes, 14 por equipo (`0x3B8`): MLB y AAA desde `0x80D617C8` (`0x806F0670`; 0–29 MLB, 30–59 AAA), especiales desde `0x80D6F6E8` (UMPIRE, JAPAN, FREE, AL, NL, KONAMI, CAMERAMAN, GM) y Success desde `0x80D714A8` (`0x806F06C4`; `SUCCESS_01..10`, solo la variante 0). Para un id de Success el uniforme sale de la tabla `0x80D56A60` (`0x806BFE4C`); para MLB, de `0x80D569E8` con la primera variante disponible de {10, 12, 0} (local, `0x806F06EC`) o {11, 12, 1} (visitante, `0x806F075C`; -1 si no hay).
- **Uniformes especiales y el de JAPAN** (4 de diciembre de 2026): la tabla `0x80D6F6E8` (`0x806F06A8(i, variante)`) tiene 0 UMPIRE (`0xB60`), 1 JAPAN (`0xB5E`), 2 FREE (`0xB5D`), 3 AL (`0xB5C`), 4 NL (`0xB5F`), 5 KONAMI con tres variantes (`0xB03`, `0xB04`, `0xD56`), 6 CAMERAMAN (`0xB02`) y 7 GM (`0x1014`). El uniforme de un jugador lo elige `0x806BFBAC` por su equipo: 0 → FREE, 1–`0x1D` → MLB, `0x4D`–`0x50` (Mii) → KONAMI (variante por equipo; también en el panel VS), `0x5D`–`0x7A` → AAA, `0x43`–`0x4C` → Success y **cualquier otro → JAPAN** (`0x806BFE80`, único uso). Los únicos otros ids, `0x41`–`0x42`, son los equipos de expansión de MLB Life (datos de Arrange, `0x80A86878`) y reciben su uniforme antes, así que JAPAN no lo lleva nadie. **Visto en el juego** forzando el equipo de los Green Apples a `0x51`: gorra azul marino con una «J» roja y camiseta blanca con la misma J; el partido se juega.
- **Comprobado** (PC, 4 de diciembre de 2026): con la opción, los diez equipos salen en los huecos 23–32 de Arrange que estén libres, con sus logos; con L, los diez aunque esos huecos tengan equipo Arrange (probado con un equipo Arrange en el hueco 23: se cambia de página en las dos direcciones, el panel VS se actualiza y se arma el equipo elegido). Green Apples contra Colorado da la alineación Marvin CF, Frank LF, Tom C, Sittch P y genéricos, y el partido se juega con el uniforme de Green Apples en todos los jugadores. Los diez equipos entran en un partido (sonda `local/analysis/green-apples/teams_match.sh K`, 4 de diciembre): Golden Apples, Burgers, Mach Socks, Aegis, Wild Jokers, Gigantes, Strawberrys, Monkeys y Sharks, cada uno con su uniforme y el juego abierto tras «WARMING UP». Sin probar: Switch.
- **Comprobado con casillas propias** (PC, 6 de diciembre de 2026; sustituye a la página con L, que se quitó): los diez equipos salen en una fila después de Arrange 32 (lugares 64–73 de la lista 3) y los 32 huecos de Arrange siguen; salir de la selección y volver a entrar (destructor con 80) no falla; Galaxy Sharks (lugar 73) contra Colorado da su alineación (Gil de P) y el partido arranca con su uniforme. Sin la opción, la cuadrícula es la original (64 lugares, el cursor da la vuelta tras la última fila).
- **Equipos de Success en Temporada** (6 de diciembre de 2026; mismo parche, comprobado en PC con `local/analysis/green-apples/season_auto.sh`): Temporada › Major League Mode › ENTER ARRANGE TEAM usa la lista 4 de la cuadrícula (los 32 Arrange), así que los diez de Success salen después de Arrange 32. Al crear la temporada, `0x80C05ED0(this, hueco, equipo, liga, división)` escribe cada equipo: un id Arrange va por `0x80BB1404` (marca Arrange del hueco `0x80BA6510`, 8 bytes desde el hueco +0x39 con `0x80B2D08C`, registro con `0x80BA6630`, lista de importación `obj + 0x14` con `0x80BB14D0`; `obj` = `0x80BB13A8()`), un id MLB con `0x80BB14A4` y cualquier otro recibe el código 0x92 (sin jugadores). Después `0x80C14378` llama a `0x80BB152C`, que empareja cada equipo Arrange con un MLB que salió y `0x80BB1764(obj, equipo que sale, hueco)` copia los jugadores del bloque del hueco (`0x8059E108`) sobre el roster de la temporada (base `0x80C47CB0() + 0xA0000 − 0x266C`, 0x2C entradas de 8 bytes por hueco; estado MLB/AAA en los bits 16..17, de `+0x55 & 3` del jugador desempaquetado, 1 = MLB) y pone como código del hueco el `+2` del bloque. El parche arma para cada equipo de Success un bloque de hueco Arrange (jugadores desempaquetados con `0x8082A02C`, alineaciones con y sin DH en `+0x1E` / `+3`, registro sin editar con su nombre corto y `+0x1A` = id de Success) y responde por él en `0x8059E108`; el código del hueco pasa a ser el id de Success, del que salen logo y uniforme del partido. El nombre de la cabecera lo dibuja `0x80B312F0(cabecera, equipo, ?, registro)`: imagen para MLB, texto del registro para Arrange y expansión, nada para Success (se le da la rama Arrange). El estadio de casa de un hueco Arrange es el `+0x1A` del registro (`0x80BA6768`; los números de equipo MLB son números de estadio): con un id de Success daba el estadio 0 y el partido de local se caía en `0x80C77424` (tabla de fábricas por estadio `0x80E9ED98`). Ahora juega en el del equipo reemplazado, guardado en el registro en `+0x30`. Los modelos de los personajes (Marvin, Sittch…) necesitan `PWM_success.pack` también en los menús de Temporada (lista de precarga tipo 4): sin él, la charla de bienvenida se caía en `0x806DF138`. Las listas por tipo están en `0x80CFDEC0` (+0, +0x30, +0x58, +0x80, +0xA0, +0xC0, +0xE8, +0x118), y `0x80658970(modelos + 0x10 + tipo × 4, lista)` las encola. El marcador del partido muestra para Green Apples una «A» verde, igual que en Exhibition (es su propio icono). La pantalla de nombres de la liga de League, en cambio, pone «No.1»…
- **Equipos Arrange al crear la temporada, decompilado byte a byte** (13 de diciembre de 2026; `fn_1_63BED8` y `fn_1_69ED24` al 100 %, `fn_1_69087C` al 98,15 %): `0x80C14378` (con la expansión encendida, byte `+0x113`) mete primero las dos expansiones con `0x80C1450C` (0x41 en el hueco 0x1E, 0x42 en el 0x1F) y recorre la lista de equipos de `+0x11C` (entradas con el código en `+0`, la liga en `+8`, la división en `+0xC` y otro valor en `+0x14`): numera los huecos 0, 1, 2… en orden, salvo las entradas 0x41 / 0x42, que van a 0x1E / 0x1F con el código que da `0x80C14690`. Cada equipo pasa por `0x80C05ED0` (que recibe un sexto argumento que no usa) y al final `0x80C05EA8` llama a `0x80BB152C`; después rehace las listas de la temporada `+0x108` (`0x80BA680C`, `0x80BA68D4`, `0x80BA6928`) y `0x80B719EC`. El objeto de `0x80BB13A8` guarda tres listas: en `+0x4`, un conjunto con los 30 equipos MLB del que `0x80BB14A4` quita cada MLB que entra (por `0x80BB1F5C`), así que queda con los que salen; en `+0x14`, los huecos dados a un Arrange (`0x80BB14D0`), y en `+0xB4` los huecos de expansión 0x1E / 0x1F dados a un Arrange (`0x80BB1500`; los separa `0x80BB1404`). `0x80BB152C` recorre a la vez el conjunto de MLB que salen y la lista `+0x14`, y llama a `0x80BB1764(obj, MLB que sale, hueco)`: el Arrange del hueco hereda los ids y el sitio de ese MLB. Para cada hueco de `+0xB4` pasa 0x41 (hueco 0x1E) o 0x42 como «equipo que sale», es decir, las plantillas por defecto de la expansión.
- **Estadio de casa en Temporada y pantalla HOME STADIUM de Arrange** (13 de diciembre de 2026; decompilado: `0x80B73B04`, `0x80B73A3C`, `0x80B4A340` y `0x805C849C` al 100 %, el resto de la pantalla al 99–99,95 %; notas en `local/analysis/season-stadium/` y `local/analysis/arrange-stadium/`). **Números de estadio 31–40:** `org01`–`org06`, `ml01`, `bullpen`, `bullpen2`, `season`; **35 (`org05`) es el GreenApples Stadium y 36 (`org06`) el GoldenApples Stadium**; 31–34 y 37 son los del Success anterior. Los siete juegan un partido (benchmark con `WIICOMPILED_MATCH_BENCH_STADIUM=<número>`). **Partido de Temporada:** `0x80B6F00C` pone `+0x1F = 0x80B73B04(hueco)`; `0x80B73B04` recibe el hueco (0..0x1F, o 0x21/0x25 para los dos equipos del All-Star): en pretemporada el de la zona (Cactus → Chase Field, Grapefruit → Tropicana o Dolphin), si no `0x80BA6D2C(hueco)`: hueco Arrange → registro `+0x1A` (`0x80BA6768`), MLB → su número, All-Star → el estadio del año (2008 Yankee Stadium, 2009 Busch, después al azar), otro → 0. El calendario no guarda el estadio: se recalcula en cada partido; la lluvia (`0x80BA220C` → `0x80B73A3C(estadio)`, tabla hasta el 37) se sortea por estadio y queda en la casilla. MLB Life usa el mismo camino para los partidos de MLB (`0x80975060` / `0x80975508` → `0x80B6ECA0` → `0x80B6F00C`); los de AAA ponen `ml01` fijo (`0x80974C50`). **Pantalla HOME STADIUM** (escena `0x5C`, vtable `0x80D3DE58`, constructor `0x805C6DC4`): toma el estadio actual (Arrange: `[0x8102B2C8] + 0x5C` = registro `+0x1A`; MLB Life: `0x805C714C()[3]`), lista los 30 de MLB con `0x807A8BE8(0x807BA280(0, i))` y `org01`–`ml01` si están desbloqueados (`0x805C719C(0x2E + k)`) o son el actual; cuadrícula de 2 columnas, widget en `+0x5538`, 38 casillas, cuenta en `+0x2BA8`. Al confirmar (`0x805C783C`) Arrange escribe el número en el registro `+0x1A`; MLB Life (Expansion Team, escena `0xC2`) lo escribe en el partido y en su equipo. El cursor solo empieza en el estadio actual si se viene de la escena `0x53`. La foto la pide `0x805C861C` (pack `0x80D3DD90[estadio]`, dibujo `0x807A8EBC`) y las medidas `0x805C849C`. Límites para añadir estadios: con todo desbloqueado queda una casilla libre, y las marcas de carga (`+0x52E8`) y la tabla de nombres solo llegan al 37.
- **Estadios de mods como estadio de casa de un equipo Arrange en Temporada** (13 de diciembre de 2026; `runtime/src/hle/mlb/arrange_stadium.cpp`, comprobado en PC: un Arrange con el Polo Grounds juega allí su primer partido de casa de una Temporada nueva). **HOME STADIUM:** tras el constructor (`0x805C6DC4`) los estadios de los mods activos ocupan las casillas libres (como mucho 8 = 38 − 30) con el número de su estadio base, y `0x805F77D0` da la nueva cuenta al widget de lista. Cada nombre de fila es una imagen propia del pack `0x93B` (ids en `0x80CEB770`): textura C8 de 256 × 32 con su paleta, texto en un cuadro de 217 × 32; el SURF lleva el rectángulo en `+0x18`, {n, lista de texturas} en `+0x1C` y {n, lista de paletas} en `+0x20`, y `0x8001DFB8` los pasa por `0x8000C330` / `0x8000C3E0`. Cargar otra imagen en un nodo ya cargado lo deja sin dibujar, así que el juego monta solo sus filas (cuenta bajada durante `0x805C7D78`) y las de mod se montan igual que él: botón `0x8063F3E0(pantalla, nodo de lista)` con la imagen `0x40000D8C` del pack `0x959` (`0x8063F3D0`), nodo de nombre colgado del nodo de lista (`0x8057A180`), posiciones de `+0x2B98` y el localizador `0x40000120`. La foto (`0x805C861C`) usa el pack de menú del mod cambiando un momento la entrada del estadio base en `0x80D99E38`, como en Exhibición. Al confirmar (`0x805C783C`) el registro guarda el número base y la elección del mod va en el bloque de Arrange de la partida principal (versión 4, `0xD2A00`). **Temporada:** `0x80BB1764` (importar un Arrange a un hueco) anota hueco → mod en `<partida>.stadiums`; `GetStadiumFiles` (`0x80C7AF48`), en un partido de Temporada o MLB Life (configuración `+0x0D` = 1 u 11) cuyo local (`+0x13`, o `+0x14` si `+0x18`) tiene mod y cuyo estadio es el base del mod, da los archivos del mod. En la creación de la temporada los Arrange se importan antes del aviso de partida nueva (`season_schedule.cpp`). La línea TEAM STADIUM de Original Team la pone `0x8059B488(widget, estadio)` (su único llamador, `0x805BBD84`, pasa el registro `+0x1A` del hueco que se edita): borra el nodo de nombre (`+0xE8`, `0x8001DF2C`) y carga la imagen del pack `0x93B`; con `0x8001DF2C` antes, volver a cargar un nodo sí funciona.
- **Estadio de casa de los equipos de Success en Temporada** (13 de diciembre de 2026; `arrange_stadium.cpp` y `success_teams.cpp`, comprobado en PC). **Números de estadio:** 35 = GreenApples Stadium, 36 = GoldenApples Stadium (benchmark con `WIICOMPILED_MATCH_BENCH_STADIUM=35/36`). **Team Entry** (escena `0xC5` = 197, vtable `0x80E94988`, clase de `text_0064F41C`): la entrada `0x80BE0830` arma la pantalla; la cuadrícula de abajo (`+0x3228`) recorre los Arrange y detrás los de Success (lista 4, lugar 32 = el primero); su navegación es `0x80BE0C48` (A elige el equipo `0x807B9FE8(cuadrícula, 0)`, lo guarda en `+0x2D80` como hueco) y `0x80BE1070` lo pone en el lugar bajo el cursor de la cuadrícula de la liga (`+0x2BA8`); los cambios quedan en `+0x2C80 + lugar × 4` (hueco + 1). La barra de ayuda está en `+0x2930` y `0x8065A6C8(escena, botón, etiqueta)` añade una entrada: botones 4 = L, 5 = R, 9 = X (por mando, tablas de `0x80D3F648`); etiquetas = 21 imágenes del pack `0x1F` (`0x80D3F560`): 0 Advance, 1 Back, 2 Next, 3 Player ABL, 4 Move CRS, 5 Change, 6 Random Select, 7 Replay, 8 Team Data, 9 Arrange Team, 10 Rival Record, 11 Cancel, 12 Team Select, 13 Group Select, 14 Help, 15 Player Move, 16 Scroll, 17 Switch ABL Display, 18 Switch Info, 19 Stadium Info, 20 Delete (la imagen Switch Page del atlas no tiene entrada). **Lo añadido:** «X Stadium Info» en la barra; X sobre un equipo de Success abre HOME STADIUM como lo hace Original Team (`escena->vfC0(0x5C, 0)` y estado 7) con un hueco falso en `[0x8102B2C8]` (`+0x5C` = el estadio); al volver Team Entry se construye de nuevo y los cambios hechos se repiten con `0x80BE1070`. La elección va en `UserData/arrange/success_stadiums.txt` (número y código del mod). Al crear la temporada el registro del equipo guarda el estadio elegido en `+0x31` (`+0x30` es el MLB reemplazado) y `0x80BA6768` lo devuelve; un estadio de mod pasa por el mismo camino que un Arrange. Por defecto: Green Apples en el 35, Golden Apples en el 36, los demás en el del MLB reemplazado. **Icono del equipo de Success en Team Entry y Team Select:** `0x80BE1070` (poner el equipo elegido en el lugar) lee el bloque del hueco con `0x8059E134` (en línea en el código generado; solo huecos 0–31) y el OK `0x80BE123C` escribe la liga desde la tabla de bloques `+0x2D00` (32 entradas): para un hueco de Success (0x22–0x2B) salía un icono vacío y, en Team Select, el nombre de otro equipo. El parche hace esos pasos con el bloque propio del equipo de Success (registro `+0x10`, código base `+4`, hueco `+0x18` de la entrada de la liga).
- **Pantalla de selección de equipos** (página con L): `0x80CD7A78(pantalla)` lee los botones cada cuadro: A, B, la cruceta, Z (al azar, `0x805EF8EC`, índice lógico `0xC`), Y (datos del equipo) y el conmutador de `+0x2974` (`0x805EF46C` / `0x805EF4E8`). **L no se usa** (`0x805EF5F4`; índices lógicos 4 / 2 / 7 según el mando). Lado que elige: `[pantalla + 0x2964]`; con un jugador hay una cuadrícula por lado (`[pantalla + 0x36B0]`, `[+0x36B4]`) y cursor 0, con dos una sola con un cursor por lado (`[0x8104E1D8] + 0xE` = jugadores). El equipo bajo el cursor es `0x807B9FE8(cuadrícula, cursor)`; al moverse el cursor, el juego guarda el equipo en `[pantalla + 0x2954 + lado × 4]`, pone `[pantalla + 0x295C + lado × 4]` según `[pantalla + 0x296C]` y rehace el panel VS con `0x80CD9F68(pantalla, lado, equipo, [+0x295C + lado × 4], [+0x296C], 0)`, `0x80CDB0C8(pantalla, lado, equipo)` y `0x80CDB338(pantalla)` (`0x80CD7FDC`–`0x80CD8074`).
- **Casillas de la cuadrícula:** `0x807B933C` crea una por lugar con `0x807B176C(this + 0x3F0, equipo, 1)` (objeto de `0x100` bytes, vtable `0x80D9A860`; `+0xE8` tipo, `+0xEC` equipo, `+0xF0` bandera; `+0x5C` arma el logo en `+0xE4`). Para Arrange la crea con equipo 0 y luego llama `+0x40` (los datos del hueco, `0x8059E108(equipo)`) y `+0x44` (el equipo). **`+0x44` cambia el equipo de una casilla ya hecha** (elige el color de liga y llama a `0x807B30BC(logo, equipo)`, que borra el escudo propio y rehace el logo): así se cambia de página sin rehacer la cuadrícula.
- **Cara de los personajes especiales** (4 de diciembre de 2026): `0x806BFE98(registro)` elige la cara. Con índice especial ≤ 14 la toma del descriptor del personaje, `0x806F059C(i)` = `0x80D60F08 + i × 0x94` (estático en el DOL): `+0x80` cara por defecto, `+0x8C`/`+0x90` tabla de variantes (solo Gil), `+0x74..+0x7C` las piezas (`0x10`–`0x12` en Marvin). Con -1 (jugador normal) la cara es el campo del registro (`0x80586368`, bit `0x2A4`, 8 bits) y entra a la tabla `0x80D57C28`; cada entrada es un pack de cara normal (cara 0 → `0x728`, 225 → `0xC48`). Caras por id según la tabla de saltos `0x80D56C40` (cada caso `li r3, i`): 4002 Marvin 225, 4003 Gil 226, 4004 Jonathan 232, 4005 Sittch 233, 4006 Frank 234, 4007 Tom 235, 4008 Joey 236, 4009 Terry 237, 4010 Sittch (Sharks) 244, 4011 Walter 238, 4012 Wall 239, 4013 Slow 240, 4014 Morgan 241, 4015 Bell 242, 4016 Scott 243 (4001 → índice 16, sin descriptor). En el disco su campo de cara vale 0. El parche, al darles otro id, escribe esa cara en el campo: llevan su cara y no pasan por las piezas (`0x806DCE34`), que son lo que cuelga fuera de Success. Comprobado con un registro temporal en `0x806BFE98`: el juego elige esas caras (4201 → 225, 4202 → 233…) y el partido se juega, pero en pantalla (captura del usuario) siguen viéndose como jugadores normales: lo que los distingue son las piezas. El gestor de piezas (`0x806BF558`, `[0x81033440]`, vtable `0x80D569C0`) se crea en todo partido (`0x8062DE6C`); falta ver qué carga Success para los modelos de las piezas.
- **Piezas de los personajes especiales** (4 de diciembre de 2026): la cabeza y las piezas de un personaje con descriptor salen de `PWM_success.pack` (recurso `0xC19`): `0x806DEB34` arma el modelo con `0x806EB734(char + 0x1C0, 0xC19, descriptor + 0x84)` (Marvin `0x4006AAC0`). El partido precarga sus packs de modelos con `0x806EFD34(gestor, tipo)`, listas terminadas en 0 desde `0x80CFDEC0` (salto en `0x80D5FE10`): Exhibition pide el tipo 1 (`0x80877BAC`; `0x80CFDEF0`: `PWM_mdl_main_Common` `0x6A1`, Middle `0x685`, Parts `0x686`, Up `0x681`, Long `0x684`, `PWM_light_desc` `0xBFF`, `PWM_arrange_uniform` `0xBFD`, `PWM_arrange_color` `0xBFE`, 0, y un 0 de sobra antes de la lista del tipo 2) y el tipo 0 añade `PWM_mdl_main_Extra` `0xBF8`, `PWM_success` y `PWM_mylife` `0xF7B` (unos 930 KB). Sin `PWM_success`, el modelo de un especial deja en `+0xF4` un puntero a la vtable `0x80D5F748` (la de la clase de piezas, constructor `0x806E2E90`) y el destructor `0x800159B4` salta a 0 (LR `0x80015A4C`): era el cuelgue. El parche pone `0xC19` en el terminador de la lista del tipo 1 (`0x80CFDF10`; el 0 de sobra la cierra) cuando juega un equipo de Success, y los personajes 4002–4016 conservan su id: **comprobado**, Sittch de los Green Apples sale con su pelo naranja, su cinta y su cara, y el partido se juega. La copia de Marvin y Sittch en el segundo equipo (un registro por id) sigue con otro id.
- **Panel VS de la selección** (`0x80CD9F68(pantalla, lado, equipo, variante, uniforme, …)`): el muñeco es `[pantalla + 0xC9A0 + lado × 4]`. Para un equipo que no es Arrange ni Mii toma el uniforme `0x806F0670(equipo − 1, variante)`, la tabla de MLB; con un id de Success cae en los descriptores de Success (desde el índice 68) pero corrido cuatro equipos (Green Apples salía con el de los Monkeys). El parche le pone después el del partido: `0x80D56A60[equipo − 0x43]` → `0x806F06C4(uniforme, 0)` → `0x806DC9E8(muñeco, descriptor)`. **El nombre del equipo** (grande y en la placa) lo dibuja el widget `[pantalla + 0x45A0 + lado × 4]` con `0x807B51F8(widget, equipo)`, que ya tiene rama para los ids de Success (`0x80C88F90`), pero solo si está cargado el pack del nombre: `0x80D38360[equipo − 1]` (`env_teamname01..32` = recursos `0x83`–`0xA4`, Mii `0xDA0`…; la pantalla los precarga en `0x80CD5704` y `0x80CDB0C8` lo pide). Para los diez de Success vale 0, aunque los packs existen: `env_teamname41`–`50`, y la tabla del juego `0x80CF44E0[equipo − 0x40]` da `0xD27`, `0xD28`, `0x49E`–`0x4A5`. Solo la selección lee `0x80D38360`; el parche la rellena mientras está en Exhibition y la deja en 0 fuera. El punto en el mapa (`0x80CDB338`) solo existe para los 30 de MLB (`equipo − 1 ≤ 0x1D`); tampoco sale con un equipo Arrange.
- **Códigos AR de la comunidad** (hilo de PROMAKER95 en mlbppworld, 2021): ninguno carga caras fuera de Success. Los «Teammates Abilities and Face» escriben bytes de habilidades de compañeros en la partida de Success (`0x81037D45`…), y los «Batter N» ponen el id de un personaje (Marvin = `0FA2` = 4002, Gil `0FA3`… Scott `0FB0`) en un compañero; el autor avisa que «solo funciona en Success, en cualquier otro modo el juego se congela», el mismo cuelgue de los ids 4001–4056 descrito arriba.
- **Otros detalles vistos:** Exhibition ya tiene la opción nativa de clima (Game Settings › Weather). La tienda vende los estadios GreenApples Stadium y GoldenApples Stadium.

## 9. Modo Temporada

Todo lo encontrado sobre el modo Temporada (Season): fecha y año, calendario de partidos, paso de año y número de temporadas, tablas por año y la partida guardada. Investigado del 19 al 20 de octubre de 2026 con el código traducido, la sonda del runtime `wiicompiled-season-probe` (fija la fecha y el año, pulsa botones y vuelca la memoria) y partidas de prueba en un mod aparte.

- **Notación:** P = `[0x8104B5AC]`, X = `[0x8104B5A0]`, Q = `[0x8104B59C]` + 1344. Son punteros del BSS del REL al bloque de datos del modo; X + n es una posición dentro de ese bloque.
- **Herramientas:** `tools/season_save.py` (compara partidas y volcados), `tools/season_cap_sites.py` (busca en el código las comparaciones y sumas con el año).

### Pantallas y menús

- **Entrar en Season:** pantalla negra unos segundos y una ventana de ayuda («Starting Play», se cierra con B). Al entrar, el juego intenta abrir `pm3usse0.dat`, `pm3usse1.dat` y `pm3usse2.dat` en la carpeta de partidas: en una partida nueva no existen. Parecen tres huecos de partida del modo Temporada, aparte de `pm3usma.dat`.
- **Pantallas de una temporada nueva:** From Beginning / Continue → Quick Start / Start → elegir equipo (30 equipos, con estadísticas de 2007 y salario) → opciones (Game Setup, Controller Setup, Season Settings) → aviso de que mejoras, agentes libres, draft y traspasos solo se cambian en ciertos momentos de la pretemporada → charla de presentación con la secretaria (A avanza, L salta, R historial de la charla). Empieza el lunes 24 de marzo de 2008.
- **Opciones de la temporada** (SYSTEM › OPTIONS; 8 de diciembre de 2026, consola de depuración, volcados y trazas): escena **`0x12D`** (301), fábrica `0x80BC4A20` (reserva `0x2E60`, ctor `0x80BC4A70`, base `0x80AEC5B4`), vtable `0x80E914DC`: `+0x30` construir `0x80BC4C58`, `+0x38` entrada `0x80BC4CE4` → `0x80BC4E3C`. Pestañas Game Setup / Controller Setup / Season Settings con L/R (`0x80BC57B0`, rehace con `0x80BC5A6C` / `0x80BC59CC`); A → `0x80BC5110` → `0x80BC54A0`. **Valores:** una matriz de u32 en `pantalla + 0x2B98` y la copia de entrada en `+ 0x2CCC`; `0x80BC54A0` compara 3 × 2 × 9 palabras (bloques de 72 y 36 bytes) para encender OK/CANCEL (`0x80AB49C8`). Season Settings son los índices 36–53 (18 lugares para 14 renglones; cambiar RECORDS BROKEN INFO movió el índice 43 de 0 a 1), y cada renglón codifica su valor a su manera (hay 0, 1 y 2 con todos en ON). Los renglones grises (mejoras, draft, traspasos, agentes libres) solo se cambian en la pretemporada. **Decomp:** fábrica, ctor, `+0x30`, `+0x38` y `0x80BC4DA0` están al 100 % (`src/auto/ovl_main/text_00646588.c`); los constructores de las listas (`0x80BC5C6C` `fn_1_650618`, `0x80BC57B0`, `0x80BC5A6C`, `0x80BC69CC`, `0x80BC54A0`) no.
  - **Cómo se arma y cómo cambia un renglón** (8 de diciembre de 2026, decompilado en el repo privado del decomp): `0x80BC5C6C` (`fn_1_650618`) crea **siempre 18 widgets de renglón** (`pantalla + 0x2E08`, `0x80C14C24`/`fn_1_69F5D0`) y los mete en la lista con `fn_1_5455C0(cursor, …, 0x10, 18, 2 columnas)`; los ids de imagen salen de tablas locales del paquete `0x139` (flechas, 15 cuadros por pestaña, piezas de la lista). `0x80BC57B0` (`fn_1_65015C`) llena la pestaña: cuántos renglones muestra cada una sale de `{18, 17, 14}` (`lbl_1_rodata_3FED8`, en ejecución `0x80D2ADA8`), y cada renglón recibe `fn_1_69F8A8(widget, i, valor, pestaña)`. Esa función lee `lbl_1_rodata_42240[pestaña × 18 + i]` (`0x80D2D110`, 12 bytes: índice, **tipo de valor**, **imagen del nombre** en el paquete `0x139`); los lugares libres son `{0, −1, 0}` (Controller 17; Season 14–17). El valor se guarda en `widget + 0xE8` (`fn_1_69FBB0`) y se dibuja con `fn_1_69FBEC`: `lbl_1_data_15F990 + 0x338` tiene, por tipo de valor, una lista `{color, imagen}` por valor (el color es un índice en `+0x408`); la cantidad de valores de un tipo es `lbl_1_data_15FD30[tipo]` (`fn_1_69FBD4`), que también suma las ayudas (`pantalla + 0x2C84`). A sobre un renglón (`0x80BC5110`, `fn_1_64FABC`) pide el valor siguiente al widget (`fn_1_69F940`) y lo guarda; en Season, cambiar el renglón 3 pone en 0 y apaga los 4 y 5, y el 4 hace lo mismo con el 5 (salvo con `pantalla + 0x2DEC`); en Controller, el renglón 1 es el tipo de mando y los nombres de los valores de los demás salen de `lbl_1_data_158288[mando][renglón]` (3 = el valor tal cual). **Para un renglón nuevo en Season** basta, en principio, con: la cantidad de Season en 15, la entrada 14 de `lbl_1_rodata_42240` (tipo de valor e imagen del nombre) y, si los valores son números, un tipo de valor con sus imágenes.
  - **Renglón RETIRE AGE en el recomp** (9 de diciembre de 2026, `hle/mlb/options_row.cpp`, partidas de más de 10 temporadas): cantidad de Season en 15, entrada 14 = {14, tipo 26, nombre propio}. El tipo 26 no existe (`sets[26]` cae sobre la primera palabra de las cantidades, `0x80E98DB0`), así que su cantidad, su valor siguiente y su dibujo son nativos; el dibujo llama al original de `0x80C15240` con `sets[26]` apuntando un momento a una tabla propia `{color, imagen}`, porque después de poner la imagen el original aplica el **color** del valor (`0x8001E624`, la paleta `+0x408[color]`; en el tipo 1 el color 0 es el naranja de OFF y el 1 el verde de ON) y la **posición** (`0x8001A778`). Las imágenes se pintan en la parte libre de los atlas (x ≥ 640; el de nombres está relleno con el color 3, el de valores con 0) con cifras y mayúsculas de la hoja de fuente del texto (C4 512 × 1024, en `0x96EAB300` con MEM2 de **128 MB**: buscarla solo hasta `0x94000000` falla). En el pack cada imagen es un **quad de `0x1C` bytes seguido de su SURF de `0x2C`** (el campo `+4` del SURF es su tamaño); una copia que no lleve el quad entero deja basura en `+0x18` (índice de textura) y el dibujo toma `lista[1]`, que es la lista de paletas contigua: `GXInitTexObj` con ancho 0, alto 256 y formato 2 (la cabecera de la paleta) y el dispositivo se pierde. Los nombres del juego están guardados ~1,5 veces más estrechos de lo que se ven. La lista con cursor llega sola al renglón 15 (columna izquierda, con desplazamiento). A guarda `cur[pestaña][cursor] = widget + 0xE8` (`pantalla + 0x2B98 + pestaña × 0x48 + cursor × 4`).
  - **La escena OPTIONS por dentro** (15 de diciembre de 2026, para PORT SETTINGS; el detalle completo está en
    `local/analysis/port-settings/escena-informe.md`):
    - **Vtable `0x80E914DC`:**
      - `+0x30` construir `0x80BC4C58`. El título es la píldora `0x40002200` del pack `0x139` (`fn_1_E4F88`). `vfF4`
        lee los ajustes en `cur[3][18]` (`+0x2B98`), `0x80BC69CC` hace la copia de entrada (`+0x2CCC`) y solo se
        llama una vez por pantalla.
      - `+0x38` cuadro `0x80BC4CE4`, que pasa al estado `0x80BC4E3C`.
      - `+0xB8` OK `0x80BC4D60`: `0x80AECF68(escena, 1, 1)` y luego aplica con `0x80BC6B84`.
      - `+0xC0` cambiar de escena `0x807A6160`: guarda la siguiente en `+0x1AE4` y su argumento en `+0x1AE8`.
    - **Botones:** CANCEL `0x80BC55C0` copia `+0x2CCC` sobre `+0x2B98` y rellena la pestaña. B sale sin guardar
      (`0x80AECF68(escena, 0, 1)`).
    - **Cursor:** la pestaña es `0x80AB4628(0x80BC7EA4(escena + 0x2E04))` y el renglón `0x80B107C8(*(escena + 0x2DF0))`.
    - **Relleno** `0x80BC57B0`: la lista va en 2 columnas por filas (renglón par a la izquierda). El dibujo de valores
      `0x80C15240` tiene un caso propio para pestaña 1, índice 2 (tipo de mando).
    - **Atlas de nombres:** `0x400959A0`, celdas de 158 × 30.
    - **PORT SETTINGS del recomp** (`hle/mlb/options_port.cpp`): abre esta misma escena desde el botón 13 del menú
      principal con un modo propio. Repinta el título y las pestañas, pone renglones y valores propios, y al pulsar
      OK escribe `Config.toml` en lugar de los ajustes del juego. Fuera de ese modo, OPTIONS no cambia.
    - **Texturas propias en una imagen del juego** (15 de diciembre de 2026, letras en alta resolución de PORT
      SETTINGS; informe en `local/analysis/port-settings/letras-hd-informe.md`):
      - El bucle de quads del dibujo de imágenes (`0x8001EAE0`) toma la textura de la lista del nodo (`+0xE0`, el
        conjunto `+0x1C` del SURF: {n, lista}) con el índice `+0x18` del quad, y `0x80053464` llama a
        `GXInitTexObjCI` solo para C4, C8 y C14X2 (tabla de saltos por el formato de la cabecera) y a
        `GXInitTexObj` para cualquier otro: una cabecera RGB5A3 (5) o RGBA8 (6) se dibuja sin más. Las u y v del
        quad están en téxeles de esa textura (se dividen por el ancho `+2` y el alto `+0` de la cabecera).
      - `0x8000C330` (textura) vuelve a traducir el formato con la tabla `0x80129EE0` (códigos `0x8xxxxxxx` del
        archivo → formato GX) y deja pasar cualquier otro valor; `0x8000BBFC` deja pasar punteros. Una cabecera
        propia sobrevive a que el juego vuelva a cargar la imagen.
      - Las etiquetas de las pestañas no se dibujan desde sus SURF: cada pestaña (`fn_1_5B210C`, `0x80B27760`) mete
        sus 15 imágenes en dos listas de dibujo (`0x8000838C`, objeto de `0x1DC`, vtable `0x80145E80`) con
        `0x80008DC4`; `0x80009708` las combina **una vez** en un SURF propio (`[lista + 0x1D8] + 0x1C`, con sus
        arreglos de texturas y paletas de 64 en `+0x1D0` / `+0x1D4`) y vacía la lista (`+0x1CD` pide volver a
        combinar, pero nadie lo vuelve a llamar en esta pantalla). Las pestañas: `0x80BC7EA4(escena + 0x2E04)`,
        `+0x284` construidas, cada una `0x80B2783C(pestañas + 0x160, i)`, nodos `+0x10` (fondo, marco y etiqueta
        elegida) y `+0x14` (etiqueta sin elegir), listas en un vector por bloques (`+0xE0` cuántas, primer bloque
        `+0xEC`, entradas desde `+0xC`).
    - **Entrada de cada cuadro y selección de la lista** (15 de diciembre de 2026, pantalla CONTROLS; informe en
      `local/analysis/port-settings/controles-informe.md`):
      - El estado 0 del cuadro (`0x80BC4E3C`, `fn_1_64F7E8`, llamado como puntero a miembro desde `+0x2C74`) hace,
        en este orden: evento del cursor (`vf4C`: 4/2 ayuda de botones, 1 ayuda de renglón, `fn_1_650418`); si el
        cursor está ocupado (`vf3C`) nada; L `fn_1_79F10(0)` → pestañas `vf48` + relleno, R `fn_1_79FA0(0)` →
        `vf44` + relleno; START `fn_1_7AB64` → ayuda general `fn_1_577D70`; en la lista (`vf38` ≠ 0) A
        `0x805EF2F8(0)` → `0x80BC5110` (sonido 0x1003/0x1001) y otro botón `fn_1_79E18` → `fn_1_69FAD8`; en los
        botones, OK: A → `vfB8`, B (`0x805EF300(0)`) → salir sin guardar `0x80AECF68(escena, 0, 1)`; CANCEL: A →
        `0x80BC55C0` salvo que esté apagado (`fn_1_54BCEC`). El B dentro de la lista (llevar el cursor a OK) no está
        aquí: lo hace el propio cursor.
      - El estado 1 (`fn_1_64FDBC`) es un diálogo sí/no en `+0x2C70` que abre `fn_1_65A224` (subclase
        `lbl_1_data_1590A0`, 0x2E60 bytes).
      - Selección de la lista: el cursor (`*(escena + 0x2DF0)`) guarda su renglón en el objeto de `+0x38` (`+0x28`,
        anterior en `+0x2C`); `0x805F77E8(cursor + 0x38, renglón)` (`fn_1_82194`) lo fija y recalcula el
        desplazamiento.
  - **Decomp de Temporada para mods** (9 de diciembre de 2026, repo privado del decomp; fn_1_X = `0x80575654 + X`). Al 100 %: la selección de retiros `0x80B97624` (`fn_1_621FD0`), el arranque del día `0x80B5C4D4` (`fn_1_5E6E80`), la configuración de cada partido de Temporada `0x80B6F00C` (`fn_1_5F99B8`) y el A de OPTIONS `0x80BC5110` (`fn_1_64FABC`); el mes del calendario `0x80B9C4C0` (`fn_1_626E6C`) está al 99,1 % (solo reparto de registros) y el armado de OPTIONS `fn_1_650618` al 98,5 % (depende del `.rodata` de las funciones anteriores de la unidad; marco 0x230 contra 0x220).
    - **Retiros:** tabla `0x80E8E7A0` = 2 reglas de 24 bytes {grupo, edad mínima, clave de orden, valor máximo, tirada 1, tirada 2}. Objeto: `+0x38` lista de candidatos (su virtual +8 da la cantidad), `+0x3C` lista de retirados, tres arreglos de 32 contadores por equipo en `+0xDC` (total), `+0x15C` y `+0x1DC`, que llena `0x80B9759C`. Elegibilidad: `0x80B97830` pide `+0x15C[equipo] > 9` y `0x80B97880` pide `+0x1DC[equipo] > 1`. `0x80B97294` = (`0x80B972BC` ≥ 0), y `0x80B972BC` es un margen de plantilla: 500 − (suma de las plantillas + 70…). La edad sale de la virtual +0xC del objeto de jugadores.
    - **Arranque del día:** eventos 4 y 13 crean la tarea `+0x3C` (`0x80B57A20`); el 24, solo con índice de temporada < tope − 1 (`lbl_1_bss_2096C[0]`), la `+0x38` (`0x80B3C430`); el 11 reinicia sistemas y crea la `+0x40` (`0x80B96BB0`, arranca con su virtual +0x20); noticias de los eventos 1–10 y 12 por `0x80B41D84` (tabla `lbl_1_rodata_3D918`), 13–17 por `0x80B41E88` (`lbl_1_rodata_3D944`) y el 12 además por `0x80B427D8`; el 55 son las plantillas de septiembre (`0x80B8CC80`).
    - **Partido de Temporada** (`*lbl_1_bss_23118`): `+0x04` u16 equipo A en casa, `+0x10` DH (byte = `0x80BA1D2C(local) == 0`), `+0x13`/`+0x14` equipos A y B, `+0x18`/`+0x19` lados, `+0x1F` estadio = `0x80B73B04(local)`, que `0x80B6F00C` pisa con 0x21 (`org03`) o 0x25 (`ml01`) al azar en la pretemporada (`0x80B4CD70()`: del 1 al 18 de marzo); en `+0x14C` bits desde el alto: 9, 10 y 13 de tres consultas, 11–12 = `0x80BA22B4(fecha, local)`, 16–18 = 0 el día del evento 7 y si no 3, 22–23, 24 y 27–28 de otras tres; el resto en 0.
    - **Calendario:** `0x80B9B5F8(casilla, etiqueta, rival, flag)` pone la etiqueta del día; el mes pinta en gris lo anterior al inicio (consulta `0x80B4AA38` y `0x80B4A8F4`) y dibuja cada día de tres maneras (fuera de temporada: meses < 3 o > 10; día pasado; día por jugar). El calendario oficial (`0x80B97EA4`) recorre 245 días × 16 huecos con `0x80B98240(día, hueco)` y escribe cada partido con `0x80BA0E00(0x80B73DF4(día), hueco, buffer)`. La clasificación (`0x80BAF2B4`) rellena hasta 32 con 0x2C (equipo vacío); rangos de liga y división de `0x80BA2510` / `0x80BA25DC`. Esas tres (y `0x80BB1764`, equipos Arrange) usan contenedores tipo STL: falta declararlos para el decomp.
- **Menú del modo Temporada:** a la izquierda, siete pastillas: Daily Progress, Practice, Management, Commands, MLB Data, System, Exit; a la derecha, la clasificación de la división. Arriba, el equipo, la fecha, jugadores en MLB y AAA, puntos del dueño y salario total. Abajo, la barra de ayudas: Start (ayuda), Y (calendario), R (historial), Z (cambiar información).
- **MLB Data:** pestañas «◄ 2008 ►» (el año, que se cambia con L/R), All-Time/Career y Honors. Dentro de un año: Player Stats (Season Stats, Player Records), Team Stats (Team Stats, Team Records), Schedule (Standings, Matchup Chart, Postseason) y Roster (Player List, Transactions).

### Estado, fecha y año

- **Estado:** `[0x8104B5A8]` apunta al estado de la temporada. En +4 está el día de hoy (u16, día del año desde el 1 de enero: 0x54 = 25/3), en +6 el día anterior y en +8 el **índice del año** (byte con signo; año = 2008 + índice). `0x80B74BCC` lee el índice, `0x80B4A888` devuelve el año, `0x80B74BA4` lo fija y `0x80B74BB4` le suma 1.
- **Modo Temporada o MLB Life:** los dos ponen `[0x8104B5A8]` y `[0x8104B59C]` en su propio bloque. Los distingue el primer número de jugador, el u16 de `[0x8104B608]`: 7001 en Temporada (`0x80C48344`) y 9001 en MLB Life (`0x80A556E0`). El número de temporadas lo lee además `0x80C0C50C` (con `0x80BA0878`, hacia `[0x8104BA2C]`) al entrar en el modo, antes de que se escriba el 7001.
- **Tramos del año:** tramos de días en `0x80D2A700` (8 bytes por tramo: primer y último día del año). Los tramos 17 a 28 son los meses; `0x80B4AA38` devuelve el mes de hoy. Tramos de la temporada: regular 19/3–1/10, postemporada 2/10–31/10, pretemporada 1/11–14/2. Días de eventos en `0x80D2A7F0` (u32 por evento; el 57 es el 1/11).
- **Día de la semana:** `0x80B4DADC` lo calcula con una fórmula a partir del año, el mes y el día, así que también vale para años después de 2017.
- **El año en pantalla y el calendario:** `0x80B4A888` (2008 + índice) se llama siempre (53 sitios). Suman 2008 o 2007 al índice sin llamarla `0x80B4A730` (año de una fecha, como mínimo 2008), `0x8087B668`, `0x8087E224` y `0x80ADC620` (2008 + el año elegido en un selector). El calendario usa el año de dos cifras, índice + 8 (`0x80B74C00`), que el traductor copiaba dentro de 32 funciones; en diez de ellas (`0x80B4AEE4` a `0x80B4CB84`) se limita a 8..28 antes de la fórmula del día de la semana (`li 28` y `cmpwi 28`), y ese límite solo protege la fórmula. Una función reemplazada en el runtime deja de copiarse dentro de otras (el traductor no copia lo que tiene sustituto nativo).
- **Fechas de eventos y año del calendario** (20 de octubre de 2026): las fechas de los eventos de la temporada (`0x80BAFB8C`, `0x80BAFCC4`, `0x80BAFE40`, `0x80BAFFE8`, y `0x80A38494`) usan la temporada de una fecha (`0x80B4A7DC`) + 8, sin pasar por `0x80B74C00`: 13 sitios más del año (`tools/season_cap_sites.py --years` los busca: `addi r3, 8/2007/2008` justo después de una llamada que da el índice). El título del calendario (Y) es una imagen: `0x80B9D450` (pantalla, índice, mes) pone la del año de una tabla de 20 (`0x80E8EB40`, 2008–2027) y la del mes (`0x80E8EB90`) con `0x8001DFB8` (panel, 1696 = `season_schedule.pack`, imagen). Cada imagen es un `SURF` de `0x48` bytes en el pack, de 2007 a 2028 seguidas, con su rectángulo de 86 × 37 en un atlas C8 de 512 × 512. El pack se carga en MEM2 al abrir el calendario. Con años archivados, un reemplazo nativo pone la imagen del año real hasta 2028 y, pasado 2028, repinta la de 2007 (que el modo Temporada no enseña) con el año compuesto de las imágenes del juego por celdas: «20» de cualquier año, la cifra de las unidades de 2010 + d y la misma cifra una celda (19 columnas) a la izquierda para las decenas. Probado: abril y mayo de 2029, marzo de 2030, y marzo de 2008 con 10 temporadas sin cambios. Se encontró con un watchpoint de lectura sobre el índice al abrir el calendario (única lectura nueva: `0x80B9C034`). Las tablas de años de `0x80D29D18` (1998–2028) y `0x80E65DC4` no son el título.

### Calendario de partidos

- **Calendario de partidos** (20 de octubre de 2026; código traducido y volcados de memoria y partidas): tabla de 245 días × 16 huecos de 16 bytes en X + 10192 (62.720 bytes), que va dentro de la partida (archivo 0x2B8C8). El día 0 es el 1 de marzo (día del año 60). La casilla la da `0x80BA0444` (base, día del año, hueco): base + 10192 + (día − 60) × 256 + hueco × 16, o 0 fuera de los 245 días. Cada partido: u32 local, u32 visitante, u32 hora de inicio en hora del Este (horas × 400 + minutos × 4: 13:05 = 0x1464; al jugarse guarda otros datos), u32 banderas (`0x8000` = nocturno: lo llevan todos los que empiezan a partir de las 18:00 y ninguno antes; en 2008 el resto vale `0x00A06700`). Hueco vacío: equipos 44 y 44. El All-Star de 2008 (15/7, día 136) enfrenta a los equipos 33 y 37.
  - **Números de equipo** (por división, en el orden de la clasificación final de 2007; sale al comparar los días de cada equipo con el calendario real de 2008, coincidencia de 0,98 a 1,0 en los 30): AL Este 0 BOS, 1 NYY, 2 TOR, 3 BAL, 4 TB; AL Central 5 CLE, 6 DET, 7 MIN, 8 CWS, 9 KC; AL Oeste 10 LAA, 11 SEA, 12 OAK, 13 TEX; NL Este 14 PHI, 15 NYM, 16 ATL, 17 WSH, 18 FLA; NL Central 19 CHC, 20 MIL, 21 STL, 22 HOU, 23 CIN, 24 PIT; NL Oeste 25 ARI, 26 COL, 27 SD, 28 LAD, 29 SF.
  - **2008 es el calendario oficial:** 2.431 partidos (162 por equipo y el All-Star): el calendario publicado antes de la temporada, sin los cambios por aplazamientos (212 de los 245 días tienen el mismo número de partidos que el calendario jugado; los demás difieren por partidos aplazados). Empieza con Athletics–Red Sox en Tokio el 25 y el 26/3 (12 y 0; Oakland era el local designado) y Nationals–Braves el 30/3 (17 y 16).
  - **Los años siguientes los genera el juego:** al pasar al 1/1, `0x80B4E564` llama a `0x80B97D68`, que vacía las 245 × 16 casillas (`0x80BA0DAC`). `0x80B97DC4` monta el calendario: vacía, consulta `0x80B97E08` y, si da 1, llama a `0x80B97EA4` (carga el calendario oficial desde datos del REL en `0x80E8E8B8`, que no están en bruto) y si da 0 a `0x80B98320` (el generador, que usa los días de la semana); luego llama a `0x80B98294`, `0x80B73E2C` y `0x80B9890C`. `0x80B97E08` solo da 1 con el índice del año en 0 y las seis divisiones iguales a la tabla de `0x80D29060`: el calendario oficial solo vale para 2008 con las divisiones originales (en una partida nueva de 2008 se carga el oficial, comprobado con el registro del parche de abajo). Los calendarios generados tienen 2.491 partidos (166 por equipo; unos 60 llevan otras banderas, `0x00A40000` y parecidas) y cambian cada año (2009 y 2027 solo comparten 7 emparejamientos). Si se salta con la fecha el día en que se genera, el año se queda sin calendario (partidas de prueba de 2017 a 2020 con 0 partidos).
- **Partidos de exhibición de marzo:** no van en esta tabla. El calendario (Y) los marca como «EXHIBITION» los días 1, 4, 13 y 18 de marzo de 2008 aunque la tabla esté vacía esos días; salen de los eventos de la temporada.
- **Calendario desde un mod** (20 de octubre de 2026; parche `wiicompiled-season-schedule`, `runtime/src/hle/mlb/season_schedule.cpp`, formato en `docs/mods.md`): una sustitución nativa de `0x80B97DC4` hace las mismas llamadas y, entre el relleno y `0x80B98294`, cambia los partidos por los de `schedule/<año>.csv` del primer mod activo que lo tenga. Conserva el All-Star del juego en su día y las casillas vacías tal como las dejó el juego. Los partidos nuevos llevan las banderas de 2008 (`0x00A06700`, más `0x8000` desde las 18:00).
  - **Comprobado en el juego:** temporada nueva de 2008 con el calendario de 2026 como `2008.csv` (`tools/season_schedule.py`). El 25/3 se juega Giants–Yankees en AT&T Park (el partido inaugural de 2026), «Game Results» de ese día solo trae ese partido, y en el calendario de marzo los Yankees juegan el 27 y 28 en San Francisco y el 30 y 31 en Seattle, como en 2026. Registro: `[season] schedule 2008: 2429 games from mod "…" replace the official one (1 dropped: more than 16 on a day)`; el que no cabe es del 25/9/2026, con 17 partidos.
  - **La herramienta reproduce el calendario del juego:** con la respuesta de la API de MLB para 2008, `tools/season_schedule.py` da 2.429 de los 2.430 partidos de la tabla oficial en el mismo día (uno se movió un día en la versión publicada; el CSV trae además el desempate White Sox–Twins) y la misma hora en 2.249.
- **El Juego de Estrellas** (21 de octubre de 2026; parche `wiicompiled-season-studio`): lo pone `0x80B98294` después del calendario, en el hueco 0 del día que calcula `0x80B4CA10` (su único llamador): el tercer martes de julio del año (15/7 en 2008 y 2025, 21/7 en 2026), con los equipos de `0x80B3BBCC` (índice del año) escritos por `0x80B72B8C`. El hueco lo da `0x80B7385C` (día del año, hueco). Con un calendario real eso pisaba un partido si el parón de ese año no caía el tercer martes: en 2026 (parón real del 13 al 15/7) se perdía un Guardians–Twins del 21/7 y quedaban 2.429. El Juego de Estrellas real se juega el segundo o el tercer martes de julio (Wikipedia, lista de 2002 a 2026: del 9/7 al 19/7), el día después del Home Run Derby, sin partidos de lunes a miércoles; el tercer martes del juego acierta en 9 de 24 años. Un reemplazo nativo de `0x80B98294` hace lo mismo con el calendario del juego; con el calendario de un mod lo pone en el segundo día del tramo sin partidos más cercano (tres semanas a cada lado; `AllStarBreakDay` en `season_schedule.h`), así que sigue al parón aunque el juego haya corrido la temporada unos días: en 2026 el 14/7, en 2009 (corrida 5 días) el 9/7 del juego, en 2025 (corrida 1 día) el 16/7 del juego. Simulado con los calendarios reales de 2002 a 2026 (sin 2020): los 24 años caen en el día del Juego de Estrellas real, corrido lo mismo que la temporada, y sin partidos ese día. El generador 15/15 deja el parón alrededor del día de `0x80B4CA10`. Comprobado en el juego: temporada nueva en 2025 con un mod (`start_year = 2025`, `2025.csv` y `2026.csv`), fecha puesta en el 25/12 y «Daily Progress» al 1/1/2026: el juego carga `2026.csv` (2.430 partidos, 162 por equipo, Houston en la AL West) y pone el Juego de Estrellas el 14/7. Al pasar de año el juego enseña «0/0/<año>» en el aviso de las finanzas del 1/1 también sin mods: es del juego original.

### Paso de año y número de temporadas

- **Paso de año:** `0x80B4E564` se llama al avanzar de día; si el día nuevo cae en enero, suma 1 al índice y prepara la temporada nueva (`0x80B962E8`, `0x80B71B1C`, `0x80B97D68`). Se puede provocar sin jugar: desde el menú de pretemporada, día = 25/12 y «Daily Progress» lleva al 1/1 del año siguiente («These are last year's financials»). Comprobado de 2008 a 2009 y de 2009 a 2010.
- **El tope de 10 temporadas es una variable:** `[0x8104BA2C]` = 10. La leen `0x80B40580`, `0x80B4065C` (temporadas que quedan, en pantalla), `0x80B4DB78`, `0x80B50948` y `0x80B5C4D4`, que comparan el índice con 10 − 1. Además hay comparaciones fijas con 9 o 10: `0x80BB4A40` (en 9, mensaje 141), `0x80BF24B4`, dos en `0x80BF4BD4` (mensaje 140), `0x80C0CB54`, `0x80BECF40` (lista de años) y `0x80C0D4F8` (bucle de 10 años de las finanzas).
- **Las comparaciones fijas, instrucción por instrucción** (`tools/season_cap_sites.py`, que busca `bl 0x80B74BCC` seguido de `cmpwi` con 9 o 10 en el código cargado): `0x80BB4A6C` (índice == 9, mensaje 141), `0x80BF2530` (índice < 9, llama a `0x80BF619C`), `0x80BF51BC` y `0x80BF52D0` (eventos de pretemporada si índice < 9), `0x80C0CC0C` (índice < 10). Además hay dos bucles de 10 años con un contador: `0x80BECF8C` recorre una lista de interfaz con 10 huecos (`obj + 11184`, 4 bytes cada uno; no se puede ampliar sin más) y `0x80C0D584` inicializa los 10 años de finanzas.
- **Final de la temporada 10** (probado con el índice puesto en 9 y la fecha en 25/12): al pasar al 1/1 el índice llega a 10 (en pantalla 2018), sale la despedida («Take care, now»), el resumen de clasificaciones, premios y postemporada (vacío, porque lee el hueco del año 10), los créditos, «Save as Arrange Team» y se guarda. Al cargar esa partida se repite el final. Ni con 10 ni con 20 llega antes: el 1/11 de 2017 (índice 9) solo trae los premios y las retiradas, y el final sale con el paso al 1/1 (probado).
- **Partida terminada:** el bit 0x20 de `[estado + 0x104]` marca que el modo acabó; una partida con él repite el final al cargarla (comprobado poniéndolo en una partida de 2019). `0x80C0D438` lo lee, pero la comprobación al cargar va por otro camino. La partida lleva suma de control: cambiar ese byte en el archivo la deja «corrupted».
- **Hasta 20 temporadas** (parche `wiicompiled-season-cap`, opción del launcher): `0x80C06534` (devuelve 10) da el número de temporadas, del que sale `[0x8104BA2C]`; las cinco comparaciones fijas pasan por el runtime (`translation.immediate_overrides` del traductor); las funciones de finanzas por año (`0x80C0D614`, `0x80C0D658`, `0x80C0D6D0`, `0x80C0D758`, `0x80C0D818`, `0x80C0D85C`) se reemplazan y guardan los años 11 a 20 aparte; la marca de terminado de un final anterior se borra en memoria una sola vez, justo después de cargar una partida de Temporada. El número de temporadas se fija al empezar o cargar (opción, o la partida ya jugada con 20: lleva la cola propia o pasa del índice 10), nunca desde el índice en vivo, que pasa por 10 camino del final original. Con 10, las finanzas van siempre a las direcciones del original. Probado: 2016 → 2017 → 2018 sin final, menú y días de la semana de 2018 y 2019, final tras la temporada 20, partida terminada del original seguida en 2018, y con 10 todo igual que antes.
- **Sin límite de temporadas** (opción «Sin límite», `[season] max_seasons = 0`): el juego sigue con sus 20 años de tablas. Al pasar al 1/1 después de la temporada 20, `0x80B74BB4` (índice + 1, llamado por `0x80B4E564`) no suma: todas las tablas por año bajan un año, el año más antiguo se guarda en la cola de la partida (caben unos 34; luego se descarta el más viejo) y un desfase de años, también en la cola, hace que `0x80B4A888`, `0x80B74C00` y los sitios de año den el año real. Los días de la semana salen del año real (probado: sábado 1/1/2028, lunes 1/1/2029, sábado 8/1/2028). El hueco nuevo de cada tabla queda como un año sin jugar: clasificados a 44, series sin equipos ni victorias, la fila 20 de las clasificaciones (que nunca se juega), el equipo del año que sale, y finanzas y registros a cero. «Annual Results» muestra los 10 últimos años; las imágenes de título solo existen para 2008–2017 y los demás años salen sin título.
- **Una temporada simulada con «Sin límite»** (2029, desde la partida de 2027 + 2): exhibiciones con Fast Game (pausa > FAST GAME > Z, unos 12 s por partido), temporada regular con el calendario (Y, elegir el último día del mes, «Skip to the end of …?»: un mes en unos 20 s), postemporada y Serie Mundial con Fast Game. Bien: días de la semana, MVP semanales, votaciones del All-Star, draft, clasificación final (162 partidos), cuadro de postemporada, informe del 1/1/2030 (ingresos 114.461 P, saldo +37.281 P, impuesto 0), «Annual Results» de 2029 después del desplazamiento (2010 archivado), y guardar y cargar en 2030 (desfase 3, 3 años archivados).

- **Año inicial de un paquete de temporada** (20 de octubre de 2026; parche `wiicompiled-season-start-year`, formato en `docs/mods.md`, «Paquetes de temporada»): `start_year` en el `mod.toml` de un mod activo. Al montar el calendario con el índice 0 (partida nueva), la sustitución de `0x80B97DC4` fija un desfase de años `start_year` − 2008 que se suma al de «Sin límite» en todo lo que muestra el año (`0x80B4A888`, `0x80B74C00`, los sitios del año y las imágenes del calendario); el umbral del impuesto de lujo sigue el índice. Va en la cola de la partida, versión 3 («PPSEASON», u32 3, desfase de «Sin límite», desfase inicial, u32 banderas con 1 = pasada la temporada 10, y lo de la versión 2); la versión 2 se sigue leyendo.
  - **Jugadores de la partida:** el modo Temporada tiene su propia copia de los jugadores, 1.500 registros de `0xB0` en `[0x8104B59C]` + `0x3564` (números 7001 a 8500; en la partida, 1.209), en el mismo sitio en todos los volcados de 2008 a 2028. La edad sale del año que se ve y la fecha de nacimiento (`0x80B861B0`: `0x80B4A888`, y el año de nacimiento, 11 bits desde el bit 1 del word `+0x80`, que lee `0x8082B544`; luego `0x80B05E2C` resta y ajusta por mes y día). Por eso, al empezar en otro año, el año de nacimiento de esos jugadores se adelanta lo mismo.
  - **Retiros** (8 de diciembre de 2026; partida de un tester en 2022, índice 14, con `local/analysis/retire/season_end.sh`, trazas de la consola y un watchpoint de escritura): se deciden al cierre de la temporada, entre el 31/10 y el 1/11. Un objeto con máquina de estados (`0x80B96C40`, pasos con `0x80129758`) llama dos veces a `0x80B97624(objeto, tipo)` (desde `0x80B96CD8` y `0x80B96D2C`), que elige con la tabla `0x80E8E7A0` (24 bytes por tipo; tipo 0 = `1, 35, 31, 200, 80, 30`, tipo 1 = `2, 38, 32, 200, 80, 30`). Por tipo: filtra con `0x80AFFFEC` (primer valor, probablemente bateadores o lanzadores), deja las edades de 35 (o 38) a 60 con `0x80AFE2A0(lista, mínimo, 60)`, ordena con `0x80B04398` (tercer valor) y recorre con dos tiradas `random(100)` contra 80 y 30, más un corte en edad < 45. **Tope:** `r30` = 5 o 3 según `0x80B97294()`; cada pasada se corta cuando el contador lo supera, y hay dos pasadas por tipo: **16 retiros por año** (medido igual con el índice 8 y con el 14: 16 jugadores de 38–53 y de 45–59 años). Después `0x80B97004` recorre la lista (`objeto + 60`) y borra cada registro con `0x80B9710C` → `0x80B9587C` (los `0xB0` bytes a cero). En partidas largas la liga envejece: en esa partida, en 2022, la franja más poblada es 40–44 años (345 de 1.328), con 36 jugadores de 50 o más y solo 102 menores de 25. Un jugador de más de 60 años nunca entra en la lista.
  - **Crecimiento de jugadores y estrellas del draft** (11 de diciembre de 2026; decompilación byte a byte de `fn_1_5FB3F0`, `fn_1_688128` y, al 99,15 %, `fn_1_644F18`, más volcados de la partida del tester). Habilidades del registro de 0xB0 (bits big-endian): contacto 0x357/4, poder 0x360/8, velocidad 0x368/4, brazo 0x36C/4, fildeo 0x370/4, error 0x374/4, velocidad de lanzamiento en km/h 0x3C6/8, control 0x3CE/8, resistencia 0x3D6/8; posición principal 0x2F6/4 (`fn_1_66E8`, 1 = pitcher). **Estrellas (potencial):** rango de 3 bits en la palabra 4 de la tabla A, bits 20–22 como bateador (`fn_1_62A9A8` `0x80B9FFFC`, se fija con `fn_1_62A9D0`) y 17–19 como pitcher (`fn_1_62AA08` `0x80BA005C`, `fn_1_62A970`). Se asignan al crear la clase del draft (`fn_1_5E10F4`) con `fn_1_5E1700(edad)`: 30 o más → 0; 28–29 → 0/1; 24–27 → 0–2; 21–23 → 0–3; 20 o menos → 0–4 (4 con un 5 %). La fila del draft (`fn_1_644F18`) enciende `rango + 1` de sus 5 estrellas (rango 0 = 1 estrella), además de mano/lado de bateo, edad, piel y el gráfico de 5 habilidades. **Crecimiento de la CPU** (`fn_1_5FB3F0(objeto, equipo)`, por `fn_1_5FB384` para cada equipo menos el del usuario, desde `fn_1_5D8AD8` en las fases 4–9 de `fn_1_5D53E4`): por jugador del plantel, puntaje = estrellas + 2 si el bit de `fn_1_4A40` + edad (≤ 22 → 5; 23–24 → 4; 25–29 → 3; 30–34 → 2; 35+ → 1), y luego `random(suma + 1)`; ordena de mayor a menor y pasa los 3 primeros con bandera 0, o los 4 o 5 con bandera 1 (según `vf10(equipo)` > 0, = 0, < 0), por `fn_1_5FB9B8` (`0x80B7100C`), que sube una sola habilidad: `r = random(100)`; bateador: r < 40 → poder + random(4), si no el selector elige entre contacto, velocidad, brazo, fildeo y error (+1, tope 15); pitcher: r < 25 → un lanzamiento +1 nivel (ranuras 1–11, getter `fn_1_4E55DC`, setter `fn_1_4E5668`, byte `0x93+k`: 5 bits de tipo y 3 de nivel; tope 7, ranura 7 tope 3; bandera 0 el de menor nivel, 1 el de mayor), si no r < 60 → velocidad +1 km/h (tope 165), si no control o resistencia + random(4). Selectores `fn_1_5FBDA8` (bandera 0, el menor) y `fn_1_5FB698` (bandera 1, el mayor). **Tres fallos del original** (decompilación, 99,6–99,94 %: solo difieren nombres de símbolos): los selectores dividen la habilidad entre su tope en enteros (0 o 1), así que con bandera 1 eligen una habilidad ya al tope o ninguna (no sube nada al 60 % de los bateadores y al 40 % de los pitchers) y con bandera 0 siempre la primera bajo el tope; poder, control y resistencia solo comprueban < 255 y suman 0–3 en un byte (253 + 3 = 0); la ranura 1 no tiene caso y la 12 nunca se prueba. El recomp lo corrige siempre (nativo de `fn_1_5FB9B8`): bandera 1 = la habilidad más alta bajo su tope, bandera 0 = la más baja, suma con tope, ranuras 2–12. **Crecimiento del equipo del usuario** (`fn_1_688128` sobre el objeto de `fn_1_688070`): cada jugador del roster (MLB y AAA) acumula puntos en 27 categorías de dos fuentes (`+0x2C58` y `+0x2C5C`, según las banderas 2 y 4 de `+0x2C60`); `fn_1_6882FC(estrellas)` da, si su edad está en la franja de sus estrellas, una probabilidad (0: 30–35, 10 %→1 %; 1: 28–33, 15 %→3 %; 2: 24–29, 20 %→5 %; 3: 21–28, 25 %→10 %; 4: 18–28, 35 %→15 %, lineal) de multiplicar por 1,5 los puntos de una categoría al azar; luego `fn_1_68A530` suma los puntos a cada habilidad y arma la lista de resultados, y `fn_1_68A46C` escribe los valores (`fn_1_685384`). En los volcados del cierre (31/10 → 8/11) solo bajan jugadores de 37 años o más, y en el cambio de año nada: el crecimiento ocurre durante la temporada.
  - **Contratos: sueldo, años y sus topes** (11 de diciembre de 2026; código, volcados y la plantilla del disco; detalle en `local/analysis/contracts/contratos.md`). En la tabla A (0x18 bytes por id, `fn_1_5C22B8` `0x80B3790C`): **sueldo actual** u16 en +0x02 (`fn_1_62A784`/`fn_1_62A7B4`), **sueldo pedido o siguiente** u16 en +0x04 (`fn_1_62A7D8`/`fn_1_62A808`; pasa a +0x02 al firmar, `fn_1_5C740C`), **años que quedan** en los bits 7..1 de la palabra +0x0C (`fn_1_62A82C`, 128 o más guarda 1; `fn_1_62A8E0`; `fn_1_62A880` resta 1 al cerrar la temporada desde `fn_1_60DCA0`, y con 0 se renueva en `fn_1_5D25F4`), días de servicio en +0x06 (172 = 1 año, 516 arbitraje, 1032 agencia libre). **Unidad: miles de dólares** (Santana 22.920, A. Rodríguez 27.000 × 10 años en la plantilla `season_stats_data.pack`; mínimo 390; impuesto de lujo en `0x80D2F9B8`: 155.000, 162.000, 170.000 y +8.000 por año, sin tope de nómina), así que el máximo representable es 65.535 (65,5 M$). **Topes del original:** el diálogo de oferta del usuario (renovación y agentes libres, `fn_1_6C46AC` `0x80C39D00`) ofrece 1–5 años (`li r4, 5` en `0x80C39D24`) y 390–30.000 (`0x80C39D40`), con el campo de años de 1 dígito (`li r5, 1` en `0x80C3A8DC`, `fn_1_6C4E80`); la renovación recorta a 30.000 (`fn_1_5C7868` `0x80B3CEBC`, con un `subfic`, y `fn_1_5C7348` `0x80B3CA28`); la tabla de tramos de la subida (`lbl_1_data_150438` `0x80E894B8`, 6 filas {desde, hasta, escala desde, escala hasta}) acaba en 20.000–30.000; el filtro de búsqueda (`fn_1_59E480`) en 30.000; MLB Life guarda el sueldo de su jugador ×100 $ con tope 30 M$ (`fn_1_40145C`, `lis 5` + `subi 0x6C20` en `0x80976C00`/`0x80976C04`); la CPU firma 1–5 años (`fn_1_5CAF2C`, 6 cupos fijos en objeto+0x92FC). El recomp lo abre con la opción de Temporada **Contracts** (`[season] contract_years` / `contract_salary`; Original 5 años y 30.000, The Show 15 y 35.000, Modern 15 y 65.000): esas constantes pasan por el runtime (`immediate_overrides`), `fn_1_5C7868` es nativa con el tope configurable, la última fila de tramos llega al tope, y la CPU no cambia.
  - **Cabecera de la oficina, textos y ayuda de la plantilla** (11 de diciembre de 2026; código y packs, comprobado con capturas; detalle en `local/analysis/season-header/hallazgos.md`). **Cabecera** (escena 212): objeto `fn_1_6912E8` (`0x80C0693C`, 0x150 bytes, en `menú + 0x2BD0`), rellenado por `fn_1_6923E4` (`0x80C07A38`); las cuentas salen de `fn_1_6924C4` (`0x80C07B18`: nivel 1 MLB, cualquier otro AAA) y se escriben con `fn_1_69208C`/`fn_1_6920A0` (`0x80C076E0`/`0x80C076F4`) en los widgets `+0x10C`/`+0x110`; los rótulos «MLB» y «AAA» son imágenes 48 × 20 del atlas C8 512 × 256 del pack 0x7A (`si_member_mlb` uv (312,99), `si_member_aaa` uv (360,99)); no hay sitio para más filas. El recomp la alterna con L (la oficina no lee L ni R físicos; L se lee en `fn_1_657820` `0x80BCCE74`, que corre en cada cuadro del menú, y la barra de la oficina, lista 22 desde su vt+0xE4 `0x80BCBDAC` y vtable `0x80E91B60`, gana «L Change»: «Level Change» no cabe) entre MLB/AAA y AA/A: números con los setters del juego y rótulos copiando texels («AA» y «A» son el «AAA» del juego sin una o dos letras). Z (`fn_1_656CFC`) solo rota los paneles de abajo. El rótulo del elemento («MLB/AAA SWITCH», `tab_09` `0x4002A160` del pack 0x7A, 110 × 26 en uv (0,208) de un atlas C8 256 × 512) pasa a «MLB/AAA/AA/A»: arte propio (`tools/menu_label.py`) pintado con los colores de la paleta del rótulo. **Textos:** la descripción del 1.er elemento de Commands es el texto 0x15:7 de `season_pawa_code.pack` («Change MLB / AAA registration.»), leído por `fn_1_57CA8C(grupo, id)` (`0x80AF20E0`); codificación u16 del juego: «A» 0xDC, «a» 0xFC, «0» 0xCB, espacio 0, «.» 4, «,» 3, «/» 0x1E, «-» 0x1D, «'» 0x26, salto 0x1FFE, fin 0xFFFF. **Ayuda** (START/PAUSE): tabla de temas `lbl_1_data_15ED20` (`0x80E97DA0`, un registro {id, →títulos, →cuerpos, páginas} por tema); título `fn_1_68EA00` (`0x80C04054`) y cuerpo `fn_1_68EA24` (`0x80C04078`) por (tema, página); las páginas las lee una hoja (`fn_1_68E9E8`, que el traductor pone en línea) del campo +0xC del registro. La plantilla (264) es el tema 21, de 2 páginas; un encabezado de página es `0xD02D 0x0060 … 0xD032`. El recomp pone 3 páginas en el registro y responde la 3.ª («About AA and A»). **Diálogo de contrato:** las casillas de los números están pintadas en los botones del pack 0x8E1 (atlas C8 512 × 256: `button_salary` uv (0,0) con 5 casillas, `button_years` uv (0,45) con 1); el campo solo dibuja los dígitos alineados a la derecha, 20 px por dígito (`fn_1_57B5B8`); con 10 años o más el recomp copia dos casillas del sueldo al botón de años y corre su texto 8 px.
    **En el recomp** (parche `wiicompiled-season-retire`, `hle/mlb/season_retire.cpp`): con 10 temporadas, la selección original. Con 20 o sin límite (también en MLB Life, por la misma opción), la misma selección en nativo con las funciones del juego, más: tope por pasada ×4 (20 o 12), candidatos hasta 99 años, y todo candidato elegible de `[season] retire_age` años o más (45 por defecto) se retira sin tiradas ni tope. La elegibilidad (`0x80B97830` bateadores: el equipo tiene más de 9 en `objeto + 348`; `0x80B97880` lanzadores, `+ 476`) se respeta, y cada retiro resta en los contadores, así que ningún equipo baja de su mínimo. Medido con la misma partida: 218 retiros en 2022 (166 de 45 a 59 años por la edad, 52 de 37 a 44 por tiradas) frente a 16; solo quedan 8 de 45, que aún tienen 44 a fecha 1/11. Falta comprobar el draft de esa temporada (si repone las vacantes).
- **Draft** (9 de diciembre de 2026; partida del tester, 14/6/2022, con estados guardados, cobertura y trazas): el 14/6 el juego abre la pantalla DRAFT (escenas 233/234; el tablero es `fn_1_647118` y `fn_1_644DEC`). Cobertura del día del draft contra el salto de mayo: 1.079 funciones solo del draft. La camada se **genera al azar durante el draft** (en la mañana del 14/6 los registros nuevos todavía están vacíos y dos corridas dan nombres distintos): `0x80B56748` (`fn_1_5E10F4`, llamada por `fn_1_5E09B0`) sortea con `random(5)` y `random(70)`, arma cada jugador con el generador `0x80B7519C` (`fn_1_5FFB48`), lo ajusta con `fn_1_5E1324`, lo inserta con `fn_1_61FCBC` / `fn_1_61FFB4` y lo registra con `0x80B9FFC4` (`fn_1_62A970(id, 0, 0x3E24)`); el id entra a una tabla por `0x80B01AB0` / `0x80B02078`. La CPU elige con `0x80B56288` (`fn_1_5E0C34`, que llama `fn_1_5E0E38`) y la elección se confirma con `0x80B57160` (`fn_1_5E1B0C(gestor, id, equipo, …)`); el draft automático es `fn_1_5E0A50`. En 2022 entraron **56 jugadores** (registros desde el índice 1029, ids `0x1F5E`…, nacidos de 1997 a 2002; cada uno con potencial en estrellas y una frase de biografía en la pantalla). El mismo generador lo usan `0x80975728` (`fn_1_4000D4`) y `0x80A34F50` (`fn_1_4BF8FC`), y la inserción también `fn_1_4C33E8` (MLB Life). Consecuencia para los retiros: con unas 56 altas al año, los 218 retiros de 2022 con la regla de partidas largas vacían la liga.
  - **Cómo se genera la camada** (decomp, 9 de diciembre de 2026; `fn_1_5E1700` al 100 %, `5E1F10` 98,7 %, `5E2058` 98,6 %, `5E10F4` 97,6 %, `5E18F8` 96,5 %; el resto leído con m2c). `fn_1_5E09B0` genera solo con la opción DRAFT activa (`gen+0x36`). **70 prospectos por año** (`li r5, 0x46` en `fn_1_5E10F4`). Posiciones: 4 grupos con pesos en `0x80D284B0` (lanzadores 45 %, receptores 10 %, cuadro 25 %, jardineros 20 %), cada uno ±10 % al azar (`fn_1_5E1A2C`); dentro del grupo 1B/2B/3B/SS y LF/CF/RF por turno (`fn_1_5E1810`). **Nivel** 0 (peor) a 4 (mejor) con pesos por **índice de temporada** (`[0x8104B5A8]+8`; 5 floats por año desde `0x80D284C0`): año 0 = 20/25/35/19/1, años 8–9 = 0/5/15/70–71/9–10; **solo hay 10 filas**: desde el índice 10 lee fuera de la tabla (según el decomp, ceros: reparto parejo). MLB Life usa el índice ÷ 2. Habilidades al azar entre mínimo y máximo por posición y nivel (bateadores `0x80D29260`, filas de 7 bytes, índice posición×10 + nivel×2; lanzadores `lbl_1_rodata_3E650`, filas de 11; velocidad 80–170 km/h); aptitudes por posición en `lbl_1_rodata_3E808` (7 la principal, 2–3 las vecinas). Potencial = 5 − nivel + ajuste por edad (`fn_1_601F6C`: < 20 años +0..4, 20–21 −1..+3, 22–23 −2..+2, 24–25 −3..+1, 26+ −4..0), de 1 a 5. Edad 19–28 con pesos 3,4,5,6,7,6,5,4,3,2 (`lbl_1_rodata_3E368`, base 19 en `fn_1_600B4C`). Nacionalidad de {1,2,6,7,8,9,11,10,3,0} con pesos {2,1,1,6,4,3,2,1,2,40} (`+0x1B0`/`+0x1D8`; el 0 sale el 65 %), que elige el pool de nombres (`fn_1_862DC` / `fn_1_860C4`, sin repetir). 0–4 habilidades especiales (`random(5)`, tablas por posición `lbl_1_data_154530`…`154630`). 1 de cada 70 pasa por `fn_1_5E1324` (especialista: una habilidad en el rango del mejor nivel). Probable bug del original: el tipo de lanzador recibe el peso (50/20/30) en vez del índice, así que ningún lanzador del draft recibe la aptitud 7 de rol. **Draft:** 2 rondas de tantas elecciones como equipos (`fn_1_5E1EA8`, `cmpwi r0, 2`); la CPU busca lanzador o bateador según lo que le falta (`fn_1_5B6134` / `5B62D0` / `5B6544`), toma el mejor disponible y amplía la búsqueda con plantillas de menos de 30 / 38; `fn_1_5E1B0C` asigna equipo y contrato. Entrada del draft: 8 bytes desde `gestor+8` (id en +0xC, equipo en +0x10). Registro del jugador: `+0x5C` bits 6–9 posición principal; `+0x80` bits 1–11 año de nacimiento, bits 15–17 (bateador) / 12–14 (lanzador) potencial; `+0x84` mes (bits 28–31) y día (23–27); `+0x8C` bits 13–17 nacionalidad; habilidades en `+0x6C` (bateador) y `+0x78` (lanzador). `fn_1_5FF578` da el índice de temporada; `fn_1_295F80` el modo (`bss_23118+0xD`, 11 = MLB Life).
  - **Límites del draft y versión de 1–10 rondas** (9 de diciembre de 2026; análisis estático y parche `wiicompiled-season-retire`, `hle/mlb/season_draft.cpp`). El gestor (`[objeto + 0x35FC]`, 0x2CC bytes del montón MEM1, `0x80B56718`; constructor `0x80B56658`) guarda 70 entradas de 8 bytes desde +0xC (id u16, equipo s32; 0x20 = sin equipo), el tablero u16 [2][32] en +0x23C, ronda +0x2BC, elección +0x2C0, las elecciones del usuario u16 [2] en +0x2C4 y su cuenta +0x2C8. `0x80B5732C` lo vacía; `0x80B56748` escribe la camada él mismo (70 por `li r5, 0x46` en `0x80B567A0`); `0x80B57140` da una entrada, `0x80B57150` el tablero, `0x80B57160` hace la elección (contrato con `fn_1_46A63C` / `fn_1_6206C8` y la anota; devuelve la elección nueva, que la pantalla usa), `0x80B57318` la ronda, `0x80B574FC` el fin (elección ≥ equipos y ronda ≥ 2, `cmpwi r0, 2` en `0x80B5752C`), `0x80B57554` una elección del usuario. La pantalla (escenas 233/234) solo conoce ronda 0 (primera), 1 (última) y 2 (terminado): lee el tablero con `0x80B57150(i)` en la primera y `(i + 0x20)` en la última, y su lista de prospectos es de 70 filas con los datos de cada uno en un arreglo estático de 70 × 0x70 (`lbl_1_bss_209F0`, que solo usan `fn_1_646354` y `fn_1_644F18`). La tabla de jugadores de Temporada tiene 1686 registros (capacidad 0x696 en `fn_1_6D2CF0`; ids de 7001 a 9000, pero ningún registro pasa de 8686; MLB Life: 1498, ids 9001–12000); un registro libre es el que `fn_1_4E5EF0` da por libre (`+2` = 0xFFFF o los 4 bits altos de `+0x50` a 0); un registro nuevo sale de una lista de ids libres (`fn_1_61FD00`, que da id 0 si está vacía); cada equipo tiene 44 casillas (`fn_1_6210CC`). **La versión del recomp**, con más de 10 temporadas: el gestor se reserva más grande y su parte nueva (tras los 0x2CC bytes, marcada «DRFT») guarda hasta 320 entradas, un tablero de 10 rondas, 10 elecciones del usuario y las rondas de este draft; la camada es de `max(100, rondas × equipos + 10)` (menos si quedan pocos registros libres, y entonces se juegan solo `prospectos / equipos` rondas), hecha en tandas de 70 con la función original (el immediate de `0x80B567A0` da el tamaño de la tanda) y copiada a la parte nueva; las entradas se entregan en un orden de vista (los disponibles primero, rehecho al armar la lista de cada ronda que no es la última), así la lista de 70 filas siempre muestra elegibles; las listas de la CPU (`0x80B561AC`, su recorrido por el immediate de `0x80B56228`) los tienen todos; la elección original corre con la ronda y la cuenta del usuario que su objeto aguanta y el runtime anota las verdaderas; la pantalla recibe 0 hasta la última ronda, 1 en la última y 2 al terminar. Comprobado con la partida del tester (14/6/2022): 130 prospectos para 4 rondas (248 registros libres); el draft termina y vuelve al menú con 120 elecciones (30 por ronda), todas distintas y con equipo (registro `[draft] over`). Los rótulos de la 3.ª y 4.ª ronda: entrada siguiente.
  - **Rótulos de ronda del draft** (9 de diciembre de 2026; desensamblado y volcado de la pantalla). La pantalla tiene dos páginas de tablero (objetos en +0x2BF4 y +0x2BF8 de la pantalla, creados por `fn_1_6797B0` con el índice de página; `+0x2BB4` dice cuál se ve) y pasa a la segunda una sola vez, para la 2.ª ronda (`fn_1_646F74`; después, con `+0x2BB4` = 1, sigue en ella), así que con más de 2 rondas la 3.ª y la 4.ª dirían «2nd». La configuración de página (`fn_1_679C74`, método +0x3C) pone su rótulo con `fn_1_542CA4(objeto + 0xE0, 0x369, {0x40000690, 0x400006D8}[página])` y su cartel con los diseños `0x400000C8` / `0x400000CC` (+0xE4 / +0xE8). Todo vive en el pack 0x369, en un atlas C8 de 512 × 512 (paleta tras los texeles): ordinales del cartel «1st» `0x400004AC` y «2nd» `0x40000464` (154 × 62), «ROUND» `0x4000041C`, píldoras `0x40000690` / `0x400006D8` (82 × 30); libres x 154..462 y 395..457 y x 0..200 y 460..512. Desde la 3.ª ronda el runtime pinta ahí el ordinal de la ronda, de «3rd» a «10th» (cartel: imágenes originales de `tools/draft_ordinals.py`; píldora: la de «2nd» con el ordinal cambiado) y apunta las coordenadas de textura del rectángulo de las imágenes de la segunda página (`0x40000464`, `0x400006D8`) a él; en las rondas 1 y 2 les devuelve las suyas. Lo hace al leer la ronda y en la comprobación de fin (`0x80B574FC`), que la pantalla llama justo después de avanzar la ronda y antes de mostrar el cartel. Los colores: el cartel y las píldoras se ven en otros colores que los de la paleta del atlas (naranja en vez de rosa; azul en vez de verde), porque se recolorean solo las entradas que usan esas imágenes; los ordinales nuevos se pintan con esas mismas entradas.
  - **Ids de los prospectos y página del tablero** (10 de diciembre de 2026; desensamblado y partida del tester). Cada jugador nuevo toma su id de la lista de ids libres de los datos de Temporada (`fn_1_62B680` = `0x80BA0CD4` devuelve los datos; `+4` es la cuenta de la lista; `fn_1_61FD00` saca el último y da id 0 si está vacía). La lista se llena con los retiros, no con los registros vacíos de la tabla: en la partida del tester había 186 ids libres con 248 registros vacíos, y una camada de 208 dejó 22 prospectos con id 0 (nombre roto, «PR», edad 2022). El runtime pide como mucho `ids libres − 20` prospectos, descarta los que salgan con id 0 y juega `prospectos / equipos` rondas. La pantalla usa la ronda (`0x80B57318`) también como índice de página (`fn_1_647118` escribe la elección en la página `[pantalla + 0x2BF4 + 4 × ronda]`): el runtime da 0 en la 1.ª ronda, 1 desde la 2.ª y 2 al terminar, y 0 hasta la última solo mientras la pantalla arma su lista (`0x80BBB9A8`, donde 0 quiere decir «con los datos de cada uno»).
  - **Plantillas, bolsa de agentes libres y retiro de agentes libres** (10 de diciembre de 2026; desensamblado, estudio en `local/analysis/player-table/estudio.md` y partida del tester). Cada equipo tiene 44 casillas de 8 bytes (`0x805F5554(equipo, casilla)`; id = palabra >> 16, nivel = (palabra >> 14) & 3: 1 MLB, 2 AAA); `0x80642800(equipo)` cuenta las ocupadas (MLB y AAA juntos; equipo 0x20 = la bolsa de agentes libres, de 500). La camada del draft entra en la bolsa, y la elección del juego (`0x80B57160`) pone al jugador en la casilla que nombra la cuenta **sin comprobar 44**: con un equipo lleno escribe en el equipo siguiente. Con la bolsa en 500 el juego borra al agente libre más antiguo sin devolver su id. En la partida del tester (14/6/2022) había 1597 jugadores: 1206 en equipos (unos 40 por equipo) y 303 agentes libres, casi todos jóvenes. La función de valores `0x80AF9130(clave, id)` (tabla `lbl_1_data_14BB40`, claves 0–46) da clave 2 = posición (1 lanzador), 3 = salario, 23 = edad; 31 y 32 son estadísticas de la temporada (las que usa el retiro original para ordenar). **En el recomp:** la camada se limita además a `500 − agentes libres − 20`; un equipo de la CPU lleno en su turno deja ir a su peor jugador de AAA de 30 años o más (menor salario, luego el más viejo) con la baja del juego (`0x80B9587C`, que libera la casilla y devuelve el id) y elige; sin candidato, o si es el equipo del usuario, pasa (id 0). Al terminar, los prospectos sin elegir se dan de baja igual. En el cierre de temporada, con el primer tipo de retiro, cada agente libre de 33 años o más se retira con 30/50/70/90 % (33/34/35/36+), por 0,6 si su salario está en la mitad alta de los jugadores con equipo y por 0,25 en el quinto más alto; no cuenta para RETIRE LIMIT. Comprobado con 10 rondas configuradas: 5 rondas, 145 elecciones distintas, 35 cortes de veteranos de AAA (30–48 años), ningún equipo pasa de 44; al 31/10, 6 de 12 agentes libres de 33+ se retiraron.
  - **Nivel tras un traspaso y la casilla de plantilla** (10 de diciembre de 2026; decompilación byte a byte de `fn_1_6209E8`, `fn_1_6206C8`, `fn_1_61FFB4`, `fn_1_62092C`). `fn_1_6209E8` (`0x80B9603C`), que tras un movimiento deja al jugador en MLB si cabe, mira el grupo de posición en el registro del jugador movido y no en el de cada casilla, así que la condición «al menos 1 de un grupo y 9 del otro» nunca se cumple: **un jugador movido siempre termina en AAA** (error del juego original). **Arreglado en el recomp** (`MLB_MoveLevel_80B9603C`, `season_draft.cpp`, siempre activo): cuenta el jugador de cada casilla, como quiere el juego; un pick del draft sigue yendo a AAA, y el cupo de MLB se limita a 25 porque `fn_1_598A48` da 40 en septiembre y en la temporada baja y nada en el juego vuelve a 25 al empezar la temporada (`fn_1_6CDC18` solo sube). Probado del 1/12 al 28/2 en la partida del tester: 5 fichajes de la CPU a MLB (equipos con 23-24) y 2 a AAA (con 25); `MLBPP_MOVELOG=1` los registra. En la casilla de 8 bytes, los bits 18–25 de la primera palabra son el equipo (los escribe `fn_1_5F27D0`).
  - **Pantallas de plantilla, traspasos y relleno de la CPU** (10 de diciembre de 2026; decompilación byte a byte). `fn_1_65D0CC` arma la lista de liberar o traspasar: una sola lista con MLB y AAA, filas de 0x18 bytes con un byte = 1 si el nivel es 2; las marcadas se liberan con `fn_1_620228` o se mueven con `fn_1_6203AC`. `fn_1_664194` llena la lista de asignación MLB/AAA (AAA sí/no; bloqueado si el jugador está en un orden al bate o en la lista de +0x50) y al confirmar `fn_1_664398` escribe nivel 1 o 2: **el punto principal para agregar AA y A**. `fn_1_672B34` arma los dos órdenes al bate de 9 solo con jugadores de nivel 1 (0xFF en la casilla del pitcher). `fn_1_620F14` intercambia dos casillas: cada una recibe el id y los datos del otro jugador, queda en nivel 2 y guarda en su campo de equipo el equipo de donde viene. `fn_1_6CDC18` (la CPU arma su MLB) toma dos grupos fijos de 9 casillas de su alineación (`fn_1_5B7AC4`, `fn_1_5B7B38`), busca cada id y sube a nivel 1 con `fn_1_591848(casilla, 1)` al que no lo está; los puntos a tocar para niveles nuevos son ese 1, la comparación «distinto de 1» y los 9 fijos.
  - **Comprobado en el juego:** con `start_year = 2026` y el calendario de 2026, la temporada nueva empieza el «TUESDAY 3/24/2026», el menú del 25/3 dice «WEDNESDAY» y el rival de hoy, Giants a las 8:05 PM. Max Fried (31 años en el roster de prueba, hecho para 2025) sale nacido el 18/1/1995. Guardada, cerrado el juego y vuelta a cargar, sigue en 2026 (`[season] season 1 loaded; our tail, year offset 0, start shift 18`), la lista de partidas también muestra 2026, y una partida antigua de 2018 sin cola carga en 2018 sin heredar el desfase.

- **DH en ambas ligas** (20 de octubre de 2026; parches `wiicompiled-translator-store-overrides` y `wiicompiled-season-universal-dh`): las reglas del partido son un bloque en `[0x8104E1D8]` (`0x8106D460` en el BSS del REL); el DH es el byte `+0x10` (getter `0x805F0F1C`, setter `0x805F0F0C`; muchas funciones lo leen directamente). Exhibición lo copia de su pantalla de ajustes. Un partido del modo Temporada pasa por `0x80B6ECA0`, que llama a `0x80B6F00C`: este guarda en `+0x10` `(0x80BA1D2C(equipo local) == 0)` con el `stb` de `0x80B6F210` (DH solo si el local es de la Liga Americana). `0x80B6EEAC`, otro montaje de partido de Temporada, pone 1 o un `li r0, 0` en `0x80B6EF88`.
- **Jugador de dos vías, la «regla Ohtani»** (22 de octubre de 2026; parche `wiicompiled-two-way-player`): la alineación de un partido está por equipo en `0x8103D090` + equipo × 12: {`+0` casillas, `+4` jugadores, `+8` grupos}. Cada casilla son 6 bytes: `[1]` índice en el roster, `[2]` posición (1 P … 9 RF, 10 DH), `[3]` en el roster de MLB, `[4]` titular, `[5]` turno al bate (0 para el P); 44 casillas, `grupos + 0x16` en uso (40). Los jugadores son `0x2C` bytes por índice (`+0xC` el registro; registro `+0x62` == 1 en los pitchers). El bloque de grupos (`0x17` bytes, el del local en `0x8106D563`) guarda dónde empiezan y acaban titulares, banca de jugadores, banca de pitchers y ligas menores; `0x808863E0` / `0x808866FC` lo rehacen desde las casillas y `0x8088A090` las ordena (comparadores en `0x80D11060`). Todo cambio de alineación pasa por `0x80886C08` (equipo, i, j, ordenar), que intercambia el índice de dos casillas: poner al DH de abridor los intercambia y el abridor anterior queda de DH. La pantalla PITCHER trabaja con una copia de 40 casillas + los grupos en `[pantalla + 0x2B30]` (se llena en `0x8066CCA0`); B la restaura (`0x8066CE48`, casillas con `0x80886BBC`, grupos con `0x805F10A4`). El nativo de `0x80886C08` deja al jugador en las dos casillas y le da al abridor desplazado una casilla nueva en la banca, tras los pitchers (41 en uso), y deja que el juego ordene y rehaga los grupos; si un jugador ocupa las dos, un cambio que lo pondría en la banca quita esa casilla. La lista de la pantalla PITCHER (`0x8066D754`) ofrece a todo titular que sea pitcher (`0x80579DF8`, registro `+0x62`) además del P, así que un DH que ya abría salía dos veces: un nativo de `0x80579DF8` responde 0 para él cuando lo llama esa lista (retorno `0x8066D844`). La copia de la pantalla PITCHER solo guarda 40 casillas, así que nativos de `0x8066CD74` (copiar los grupos) y `0x805F10A4` (poner los grupos) guardan y devuelven también las casillas a partir de la 40: B tras un cambio restaura las 44 casillas y los grupos exactos (comprobado). El modo Temporada guarda una copia igual de 40 casillas de los dos equipos en `[[0x8104B7E0] + equipo × 0x1E24 + 8]` (`0x80B6BC64` la guarda y pide los grupos con `0x805F1040`; `0x80B6C4E4` la restaura); un nativo de `0x805F1040` guarda las casillas extra cuando lo llama esa función. **Comprobado en el modo Temporada** (temporada 2025 nueva, roster de PowerUp+, Dodgers en Wrigley): Ohtani de DH en LINEUP y luego de abridor en PITCHER (es el n.º 2 de la rotación); Yamamoto pasa a la banca, el partido jugado con Fast Game (pausa › FAST GAME y luego Z) acaba 2–0 con cambios de pitcher de la CPU (Wroblewski, T. Scott) y Ohtani sigue de DH al final; la alineación del partido siguiente vuelve a ser la del equipo (25 casillas, Rojas de DH, Ohtani en la banca, nadie repetido). **Comprobado:** Dodgers (PowerUp+ 2025) con DH: Ohtani batea 1.º de DH y abre de P, Yamamoto está en el bullpen del partido (pausa › PITCHER) sin nadie repetido, y Ohtani batea en su turno de DH (lo vio el usuario). Un cambio de pitcher durante el partido necesita un relevista calentado en pausa › BULLPEN durante una entrada (casillas en `0x810541D8`, estado de calentamiento en `0x8106D6EE`); aún sin probar.
- **Pitcher de dos vías en MLB Career** (22 de octubre de 2026; mismo parche): el registro del jugador en memoria guarda la posición principal en `+0x5C` (4 bits, 1 P … 9 RF) y una aptitud por posición, 3 bits cada una desde el bit `0x2FA` (P, C, y 1B…RF desde el bit `0x300`; 7 la principal, setter `0x80A5B1F4`). La creación de MLB Life nunca pide más de una posición; el S. Ohtani de Success es «P RF» (RF 5). El panel «Select Fielding Position» (vtable `0x80E77830`) guarda sus botones en `+0xB44` y el cursor en `+0xB6C`; su actualización `0x80A364E4` pregunta a `0x805EF2F8` por A (retorno `0x80A36630`) y a `0x805EF300` por B (`0x80A36688`); mover el cursor o A llama a `0x80A367A0`, que pone la posición principal con `0x8082C8C4`. Luego una carrera nueva pone la aptitud principal a 7 en `0x80A210D0` y, o deja el resto (instituto, `0x80A22554`), o las rellena de una tabla por posición principal en `0x80D18EC8` (`0x80A233E8`). Con la regla activa, A en Pitcher vuelve a preguntar en el mismo panel por una segunda posición, que recibe aptitud 5. Los dibujos del panel están en el pack 4003 (`0xFA3`), un atlas C8 de 512 × 256 con una paleta de 256 colores RGB5A3 justo después de los texels: el título de 384 × 28 en 0, 0 (`0x400934E4`), los botones de 138 × 30 de tres en fila desde y 28 (`0x40093550` + `0x48` cada uno) y después las etiquetas cortas. Mientras está la pregunta, el atlas se repinta en memoria con sus propias letras («Select Second Position» con columnas del propio título; «None» con letras de «Second Baseman» sobre el fondo del botón Pitcher, con los colores de la paleta de la etiqueta Pitcher) y se restaura después; nada de eso se guarda fuera del juego en marcha. **Comprobado:** un pitcher nuevo (instituto, Red Sox) con jardinero derecho de segunda posición tiene P 7 y RF 5 en su registro de carrera.
- **Alineaciones automáticas con jugadores de dos vías** (22 de octubre de 2026; mismo parche): `0x80887900` (casillas, jugadores, 44, reglas) arma una alineación sobre copias de trabajo (`0x808879D0` las prepara, `0x80887C48` elige el abridor, `0x80887F68` los jugadores por el orden de posiciones de `0x80D10E98`, el DH solo si `reglas[0]`, `0x808880FC` los mejora y luego el orden al bate de `0x80D10EA4` con `0x808881CC`); quienes la llaman, `0x80973664` (dos sitios) y `0x80650B10`, la ordenan (`0x8088A090`) y la copian al juego (`0x808869CC`). La estructura de jugador guarda en `+0x24` una posición fija (bit `0x00800000`, posición en `0x0F000000`). Registros desempaquetados: `+0x62` posición principal, `+0x63`…`+0x6B` aptitud P, C, 1B … RF. Un nativo de `0x80887900` la repite y, con la regla activa y DH, pone a un pitcher de dos vías (principal P y aptitud ≥ 4 en el campo, o bateo de bateador: contacto `+0x72` ≥ 5 y poder `+0x73` ≥ 100; todo otro pitcher tiene 1 y 16, el Ohtani de PowerUp+ 2025, solo P, tiene 9 y 238) de DH cuando no abre, o también de DH cuando abre (el DH pasa a una casilla libre: una de jugador vacío, registro `+0x51` == 0, que es lo que mira `0x808863E0` al rehacer los grupos; el orden del que llama la pone en la banca). `0x808881CC` da el turno al bate a la primera casilla de un jugador con orden fijo, que en un abridor de dos vías es la de P: el turno se pasa a la casilla de DH y la de P queda con 0. **Comprobado en MLB Life:** un pitcher de dos vías nuevo (P, RF 5) en los Red Sox batea 9.º de DH en su primer partido de pretemporada y el partido se juega entero («In today's game, I broke my own bat»). **Comprobado su día de abridor en Temporada** (Dodgers en Wrigley, con un pitcher marcado de dos vías solo para la prueba): Yamamoto abre de P y batea 1.º de DH; el partido con Fast Game llega a la 10.ª (1–0), él tiene 4 turnos y los relevistas entran sin que pierda el DH; en el otro equipo un pitcher de dos vías que no abre batea 4.º de DH. La alineación pasa de 25 a 26 casillas en uso (el DH desplazado en la banca) sin nadie repetido. **Comprobado por el usuario** con el roster de PowerUp+ 2025 sin cambios: en Temporada con los Dodgers, Ohtani batea de DH y el día que le toca abrir es P y DH a la vez. Sigue sin probar en MLB Life el día que abre el jugador del usuario. El entrenamiento de un pitcher en MLB Life solo ofrece ejercicios de pitcheo.
  - Encontrado comparando volcados con el DH de Exhibición encendido, apagado y encendido otra vez, y con watchpoints en el byte (`WIICOMPILED_DEBUG_WATCH`).
  - **El cambio:** los `immediate_overrides` del traductor ya cubrían `cmpwi`/`cmplwi`/`addi`/`li`; ahora también un `stb` de la lista guarda su registro OR el valor del runtime (`expect: 0`, que deja el original). Con la opción o con `dh = "both"`, las dos direcciones dan 1.
  - **Comprobado en el juego:** Yankees en San Francisco el 25/3/2026 (AT&T Park). Sin la opción batean Fried y Verlander; con `dh = "both"` en el mod y, aparte, con `[season] universal_dh = true` sin el mod, Stanton y D. Smith van de DH y el partido se juega entero (Fast Game, 1–0). En Exhibición, con el DH apagado en su pantalla y la opción encendida, siguen bateando los pitchers.

- **Divisiones de un paquete de temporada** (20 de octubre de 2026; parche `wiicompiled-season-divisions`): cada equipo tiene un word en `X + 128 + equipo × 4` con la división en los bits 31..28 (0 Este, 1 Central, 2 Oeste) y la liga en los bits 27..24 (0 Americana, 1 Nacional, 2 los equipos del All-Star); `0x80BA1D2C` devuelve la liga. `0x80B719EC` rehace a partir de esos words las listas por división (`X + 256 + liga × 4968 + división × 48`: claves de orden u16, hasta 7 equipos u32 en `+16` y el número de equipos en el byte `+44`; lo lee `0x80BA1C64`). La tabla de clasificación por año (`X + 0x11CD0 + año × 336`; la fila 20 es la temporada en curso) guarda 7 entradas de 4 bytes por división y 21 por liga, y la monta `0x80BAF2B4` (con `0x80BA2510`/`0x80BA25DC`) desde esas listas.
  - **El orden importa:** una partida nueva pasa por `0x80BB0B78` (`0x80B86AE0`, `0x80B7AF8C`, `0x80BAF2B4`, `0x80BB0BE0`…) antes de montar el calendario (`0x80B97DC4`). Cambiar las divisiones en `0x80B97DC4` dejaba las listas bien pero la clasificación con la distribución vieja (la AL West salía con una fila vacía, «Indians» sin logo). La sustitución nativa de `0x80BB0B78` cambia los words y llama a `0x80B719EC` justo antes de `0x80BAF2B4`.
  - **El editor del juego (Custom League)** (21 de octubre de 2026; parche `wiicompiled-season-custom-league`): Temporada › Start › Major League Mode › equipo. El objeto de la pantalla tiene 42 huecos de `0x24` bytes en `+0x2FD8` (7 por división, liga × 3 + división): en `+0` el código del equipo (0 = vacío), en `+8` la liga, en `+0xC` la división; en `+0x35C0` una copia de cómo empezó. `0x80BB8AEC` los rellena desde la lista de ligas del juego (objeto de `0x80C12F20`, entradas con `0x80C142A0`) y llama a `0x80BB8FC4`, que se llama también tras cada cambio (`0x80BB8CAC`). `0x80BB8FC4` es la validación: cada división necesita al menos 4 equipos y la Liga Americana un número par; si no, apaga OK (`0x80AB49C8` sobre `[pantalla + 0x3BC4]`) y, si es impar, enseña el aviso «There are an odd number of total teams in the League, please make it an even number» (virtual `+0x10` de `[pantalla + 0x3C78]`). Al confirmar, `0x80BB8994` pasa los huecos a la lista y `0x80C14378` escribe cada equipo con `0x80C05ED0` → `0x80BA0794` y rehace las listas con `0x80B719EC`. Con divisiones distintas de las originales, `0x80B97E08` da 0 y el juego genera el calendario.
  - **Códigos de equipo:** el word de cada equipo guarda en los bits 23..8 un código fijo del juego (1..30, por división y en orden alfabético dentro de ella: 1 BAL, 2 BOS, 3 NYY, 4 TB, 5 TOR, 6 CWS, 7 CLE, 8 DET, 9 KC, 10 MIN, 11 LAA, 12 OAK, 13 SEA, 14 TEX, 15 ATL, 16 FLA, 17 NYM, 18 PHI, 19 WSH, 20 CHC, 21 CIN, 22 HOU, 23 MIL, 24 PIT, 25 STL, 26 ARI, 27 COL, 28 LAD, 29 SD, 30 SF). Los huecos de Custom League llevan el mismo código. **Al confirmar Custom League el juego renumera los equipos** en el orden de la pantalla (liga, división, hueco): con Houston en la AL West, HOU pasa a ser el número 14 y los de la NL se corren uno. Quick Start deja el orden de 2008 (los números de arriba). El runtime busca a cada equipo por su código (`TeamSlots`, `kCodeTeam` en `season_schedule.h`) para los calendarios de un mod, el generador 15/15 y las divisiones de un paquete.
  - **Lo que cambia el runtime:** `0x80BB8FC4` tiene un reemplazo nativo que hace lo mismo, pero acepta 15 y 15 si hay divisiones de un paquete o la mejora LIGAS 15 Y 15. Llamado desde el arranque de la pantalla (vuelta a `0x80BB8C44`), primero coloca los equipos en esas divisiones y los vuelve a dibujar (`0x80BB8E6C` por hueco, `0x80BB8EF8` por división), así que la pantalla se abre ya en 15/15. Las divisiones del paquete o de la mejora solo se aplican en `0x80BB0B78` si las ligas siguen como en 2008: una distribución confirmada en Custom League se respeta. Comprobado en el juego: la pantalla se abre con Houston en la AL West, OK activo y sin aviso; al confirmar sale `divisions … not used: the leagues were set in Custom League` y el generador da 2.430 partidos, con Houston (número 14) jugando 13 contra cada equipo de la AL West y Yankees–Mets 4. Con Quick Start el orden queda el de 2008 y se obtienen los mismos cruces.
  - **Comprobado en el juego:** paquete con `al_west = ["HOU", …]` y el calendario de 2026. Registro: `divisions from mod "…": 15 American League teams, 15 National League`. La clasificación muestra a los Astros en la AL West (5 equipos) y la NL Central con 5. Simulado hasta el 30/4/2026 desde el calendario: la AL West va Mariners 20–12, Astros 17–14, Athletics, Rangers y Angels, sin cuelgues. En el calendario de los Yankees los partidos contra Miami salen como interliga y los de Houston no.

- **Paquetes de temporada en MLB Life** (21 de octubre de 2026; parche `wiicompiled-mlb-life-packs`): MLB Life usa el mismo bloque de temporada (`[0x8104B5A8]`, `[0x8104B5A0]`…) y el mismo montaje de partida nueva: su vtable (`0x80E7A4C8`) tiene `0x80BB0B78` directamente en el hueco 8, donde la de Temporada (`0x80E9C180`) tiene `0x80C48100`, que lo llama. La carrera se crea con el índice 0 y vuelve enseguida a −1: empieza el 8/11 del año anterior, en la temporada baja.
  - **Jugadores de MLB Life:** los suyos (números desde 9001, `[0x8104B608]`) están en `[0x8104B59C]` + `0x68E4`, no en `+ 0x3564` como los de Temporada; el runtime busca la tabla por sus tres primeros números.
  - **Su partida:** `pm3usmy<hueco>.dat`, `0xF8000` bytes, también copia del bloque con `0x8C` de cabecera: el índice del año está en el archivo en `0x47EE8` y los datos acaban en `0xF22EB` (la carga lee hasta el trozo de 16 KB que acaba en `0xF4000`). El año inicial va en una cola propia en `0xF7FC0`: «PPLIFE01» y u32 desfase. El juego la acepta al cargar (comprobado escribiéndola a mano en una partida vieja) y la conserva al guardar.
  - **Comprobado en el juego:** carrera nueva (Dream Player, Crochet) con el paquete de `start_year = 2026`: «SAT. 11/8/2025», edad 25 como en el roster, 1.210 jugadores ajustados, divisiones 15/15 y el calendario de 2026; en febrero, «WED. 2/18/2026». Guardada en el hueco 2, la lista de partidas la muestra como «WED. 2/18/2026» y, tras cerrar el juego, se carga en 2026 (`start shift 18`). Una temporada nueva de Temporada sigue igual con el cambio. **DH en MLB Life** (carrera de Freeman, amistoso Tigers en casa de los Dodgers): con `dh = "both"` los Dodgers juegan con DH y Yamamoto fuera del orden de bateo; sin él, Snell y Mize batean noveno. Pasa por el mismo montaje de partido que Temporada.

- **MLB Life con un jugador de dos vías** (23 de octubre de 2026; parche `wiicompiled-two-way-player`): todo el modo decide por la posición principal de su jugador. `0x80A2F88C` responde si es pitcher (135 llamadas; con `[0x81048D84]` lee el registro empaquetado con `0x80A2F738` y `0x8057BD3C`, si no por su id con `0x80B06888`) y `0x8057BD3C` lee la posición principal del registro empaquetado (word `+0x5C`, bits 6..9; 132 llamadas). El id del jugador de MLB Life es `[[0x8104B5C0]]` (u16, `0x80A16F38`) y en las entradas de jugadores de un partido (0x2C bytes) va en `+0`. `0x80A5B160` (registro, 1 P … 9 RF) lee la aptitud por posición. Con eso se eligen la lista de entrenamiento (`0x80A372C0` la rellena, pregunta volviendo a `0x80A37330`), el comentario después del partido («I didn't make an appearance» / «went hitless in 3 at-bats», `0x809E01CC`, `0x809E022C`), el panel de crecimiento (`0x80A007F0`, `0x80A009E0`, `0x80A00ED4`, `0x80A00528`, `0x809FFF7C`) y el panel del menú (`0x809A8B38`, ERA/K o AVG/HR). Cambiando en memoria la posición principal a RF todo pasa a bateador. Con la regla activa, para un pitcher con segunda posición (aptitud ≥ 4), nativos de `0x80A2F88C` y `0x8057BD3C` (solo en esos sitios y para su registro) responden según un rol: en el entrenamiento el elegido en la lista (X, botón 8 de `0x805EEB70`, leído en el nativo de `0x805EF2F8`; vuelve a llamar a `0x80A372C0`), y fuera de él pitcher si ese día es el P de la alineación de su partido (`0x80887900` o un cambio por `0x80886C08`) y bateador en su segunda posición si no. **Comprobado** con el S. Ohtani de Success (P, RF 5) en los Dodgers: X cambia la lista a Practice Swinging / Push-Up / Throwing…, «I worked on Bat Control!», se mantiene al día siguiente, y tras un partido de DH «Today, I went hitless in 3 at-bats» con el panel de crecimiento de bateador. La elección de X no se guarda en la partida. **Su turno de abridor** (23 de octubre de 2026): `0x80887C48` elige como abridor al pitcher descansado con mejor valoración (`0x808899E8` por la tabla `0x80D10FA4`, primero entre las casillas ya titulares), y un pitcher nuevo de MLB Life casi nunca lo es; además MLB Life marca antes de `0x80887900` a su P del día y a sus nueve bateadores (casillas titulares, solo el P con posición). Como DH diario, el jugador nunca salía a lanzar: un DH no entra de relevo. Ahora tiene su turno en la rotación: abre cada 5.º partido de su equipo contado en el calendario de la temporada, que va en la partida (`[0x8104B5A0]` + 10192, desde el día 60, pretemporada incluida; su equipo es `[[0x8104B59C]]`, u32, con la numeración del calendario: 28 los Dodgers), así que los días libres no cuentan y un turno en que está lesionado (fuera del roster) se salta; tras el calendario (postemporada) cada día cuenta como partido. Antes era cada 5.º día del año, que podía caer en un día libre. Las barras Vit. y Ftg. del menú son `[[0x8104B5C0]] + 4` y `+ 5` (0–100), pero no cambian al lanzar en pretemporada, así que no sirven para el descanso. Las alineaciones guardadas de los equipos (`[0x8103CFE0 + 4]`, 0x48 bytes por equipo, dos juegos de 9 huecos de 4 bytes; leídos por `0x8086261C`) no traen al P: el abridor del día lo marca otra parte del juego (sin localizar). Su día: cuando el juego termina su alineación, toma la casilla del P y el P la suya, y la regla lo pone también de DH. Sacar antes al P del juego no sirve: `0x808880FC` lo vuelve a meter en el campo (de cátcher), y dos P titulares (11 en `grupos + 0x0D`, `0x805F1188`) cuelgan la pantalla del partido en `0x80669B38`, que llama a un objeto de jugador que no existe. `NoteLifePitcher` mira todas sus casillas (P y DH). **Comprobado** con el S. Ohtani de Success (Dodgers, 2/3/2025, día 60): batea 3.º de DH y lanza la baja del 1.º y del 2.º, Kershaw al bullpen, sin cuelgue; el partido se juega entero (sigue de DH tras el relevo, 4.º turno en la 9.ª), después sale el panel de crecimiento de pitcher, y el siguiente partido (día 63) es DH 3.º con Snell de abridor. Sin DH (`universal_dh` apagado) también abre, de P bateando 3.º; los días que no abre sin DH queda en la banca. **El panel de stats del menú** (23 de octubre de 2026): `0x809A8974` construye el menú de MLB Life una vez (`this` en `r27`); su panel de stats está en `this + 0x2BB0` (`0x809AB504` lo lee, `0x809AB510` lo reemplaza borrando el anterior), lo crea `0x80A4D2BC` (800 bytes, constructor `0x80A4D34C`) desde el diseño en `this + 11 × 224 + 3184` (`0x805862FC`) con la variante 0 (ERA, W-L, K, SV) o 1 (AVG, HR, RBI, SB) según `0x8057BD3C` (retorno `0x809A8B38`), y lo rellena `0x80A4D850` con 7 palabras: `0x80A178D4`, `0x80A17C34` y las stats 35, 33, 34, 40, 49 (pitcher) o 15, 6, 7, 11 (bateador), de la temporada con `0x80A4B590` (k, año `0x80B74BCC`) cuando `0x80B06CD0`(id) lo dice, si no con `0x80A4B618`(k). Su virtual `+0x3C` (variante) cambia el diseño en el mismo panel. Crear otro panel no sirve: queda al final de la lista de hijos de su nodo padre (`+0x14` padre, `+0x18` siguiente, `+0x1C` anterior, `+0x20` primer hijo) y tapa la cara del jugador, que es un nodo hermano. Con el menú quieto, este pregunta por A en `0x809A9B80` (`r31` = el menú, también con el desplegable de My Data abierto). Con la regla activa y un jugador de dos vías, X ahí llama a `+0x3C` con la otra variante y vuelve a rellenar el panel; la elección se mantiene hasta que cambia el día (`[0x8104B5A8] + 4`) aunque el menú se rehaga al volver de un submenú, y la barra de ayuda muestra «X Change» tras «R History» (los mismos atlas que en el entrenamiento). **Comprobado:** cambia en los dos sentidos con la cara intacta, sigue igual al volver de Profile, y «X Change» no sale en Profile ni con el diálogo de salir. **El panel de habilidades del entrenamiento**: el objeto en `pantalla + 11168` (`0x8098BAF8`) tiene tres subpaneles en `+376`, `+380` y `+384`; `0x8097DEFC` (objeto, n) muestra el n (0 pitcher, 1 bateador, 2 pitcher con otro ejercicio, según `0x8097C710` entre 9 y 32) y oculta los otros con su virtual `+0x10`. Al crearlo elige con `0x80A2F88C` (retorno `0x8097D650`), y la actualización de cada cuadro de la pantalla (`0x8098B860`) vuelve a elegir con `0x80B06888` (id; `0x8085E988` == 1, retorno `0x8098B994`), que no pasaba por el rol. Un nativo de `0x80B06888` responde ahí según los ejercicios elegidos con X (nativo nuevo: hace falta volver a traducir, si no el enlazador da «duplicate symbol: func_80B06888»). **Comprobado:** con X el panel pasa al de bateador (TRJ, CON, PWR, RUN, ARM, FLD, E.RES y zona de strike) y vuelve. **Las charlas de MLB Life** (24 de octubre de 2026; investigación con Codex en `local/analysis/coach-role/`): FREE › CHAT › FRIENDS (escena 344, `0x809C9940`) guarda el contacto elegido en `0x810487A8` y `0x809EE488` arma la charla; con el mánager encola el guion 249 (consejo / retirarse / nada) o 250 (consejo / nada) del banco 1 (`mylife_event2.pack`; `0x809EE598` / `0x809EE5A8`), con el coach el 251 (pitcher: cambiar de rol) o el 261 (bateador: orden al bate). El cambio de rol del coach (guion 252: abridor, preparador, cerrador) exige confianza ≥ 60 (byte +18 del contacto) y una vez al año (bit `0x08000000` de `[0x8104B5C0] + 0x68C0`), y escribe las aptitudes de rol del registro empaquetado (`0x80A39D38`, palabra +0x60). Los guiones son palabras u32 para un intérprete (vtable `0x80E732D0`; +0x40 código, +0x48 palabra actual, +0x4C PC en palabras, +0x50 guion, +0x54 banco); cada opcode tiene un número fijo de operandos (tabla `0x80E8B1B8`, 36 bytes por opcode, número en +24): 19 hablante, texto (línea); 24 esperar A; 34 … 35 25 lista de opciones con filas 36 texto seguidas de su rama; 33 salto absoluto; 44 llamada nativa; 29 fin. `0x80B5C0E4` resuelve el guion (descriptor del banco por la virtual +0x20, `0x8000BBFC`), `0x80B599F0` el texto por id (`0x80B5BEB8`) y `0x80B5C334` salta. Los textos son u16 de la fuente del juego: ASCII + 0x9B en letras y dígitos, 0 espacio, 3 coma, 4 punto, 8 interrogación, 0x1D guion, 0x26 apóstrofo, 0xD000 salto de línea, 0xFFFF fin. Ojo: el fin de una fila se busca recorriendo palabras hasta el siguiente 36 o 35, así que ningún operando de la lista puede valer 35 o 36 (un salto a la palabra 35 hizo que se eligiera otra opción). **La charla de rol**: con la regla activa y un pitcher de dos vías, nativos de esas tres funciones dan al mánager una copia del guion (en la parte alta de MEM2 que reserva el IOS, sin usar aquí) con una fila más, «About my two-way role.», que pregunta Two-way player / Batter only / Pitcher only con su retrato y su fuente; la respuesta se toma cuando la copia salta a ella y se guarda en el relleno de la cabecera de MLB Life, `[0x8104B59C]` + 13..15 (marca 0x7A, rol, versión 1), que va en la partida (`0x80A55970` copia `0xF21A8` bytes desde el objeto + 80). Solo bateador: DH todos los días y panel, entrenamiento y crecimiento de bateador; solo pitcher: abre en su turno sin DH y no juega los demás días. **Comprobado** con una partida de pruebas guardada en la noche del 1/3/2025: las tres respuestas, el guardado y la recarga (bytes `7A 01 01`), DH 3.º en el día 63 con dos vías y solo bateador, y fuera de la alineación con solo pitcher. Sin probar: el día de abridor con solo pitcher. **Quién puede ser de dos vías** (14 de noviembre de 2026): jugadores traídos de Success no veían la charla porque su segunda posición tenía aptitud 3. Ahora la fila sale para todo pitcher de MLB Life; puede batear (y elegir rol) con aptitud ≥ 3 en alguna posición del campo, o sin ella con algo de bate: contacto ≥ 4 o poder ≥ 60, leídos del registro empaquetado de 0xB0 bytes que da `0x80862314`(id) (tablas por rango de id; 9001… los de MLB Life) con los lectores del juego: contacto `0x8057BDC0` (`(+0x68 >> 5) & 15`), poder `0x8057BDB4` (`+0x6C >> 24`); `0x8082A02C`(destino, registro) los pasa al formato desempaquetado de los jugadores de un partido (`+0xC`: contacto `+0x72`, poder `+0x73`). Hasta el 19/11 se leían `+0x72`/`+0x73` en el registro empaquetado, que ahí son otros bits, y casi todo pitcher de MLB Life contaba como de dos vías. Sin eso, el mánager le dice que mejore con el bate y no hay lista. La regla de los rosters (aptitud ≥ 4, o contacto ≥ 5 y poder ≥ 100) sigue igual para los demás. Prueba sintética `tools/test_two_way_life_rule.py`; sin probar aún en el juego con un jugador así. **Bateadores de dos vías** (mismo día): un bateador de posición principal con aptitud de P ≥ 3 también lo es. La tabla del juego por posición principal (`0x80A233E8`, rodata del REL en el archivo `0x7A3970`: 10 palabras por posición, P, C, 1B … RF) da 0 en P a todo bateador y 0 en el campo a todo pitcher, así que esa aptitud solo la ponen Success o un editor. `LifeAbility` reúne posición principal, dónde batea (el pitcher, su segunda posición; el bateador, la suya) y si lanza, y los nativos de `0x80A2F88C`, `0x8057BD3C` y `0x80B06888` responden por el rol en los dos sentidos (el entrenamiento empieza con los ejercicios de su posición principal). Su turno en la rotación: como ya está en la alineación de campo, toma la casilla del P, el suplente con más aptitud para su posición ocupa la suya y el abridor va a la banca; con «solo pitcher», los días que no abre ese suplente juega en su lugar. La charla sale para todo jugador de MLB Life; sin dos vías el mánager dice qué falta (bate al pitcher, brazo al bateador). Pruebas sintéticas `tools/test_two_way_life_rule.py` y `tools/test_two_way_creation.py`; un partido del benchmark con la regla activa se juega igual. Sin probar aún en MLB Life con un bateador así. La barra de ayuda de abajo (A Advance, cruz Move CRS) la dibuja la escena del juego desde su layout; sus imágenes están en dos atlas en MEM2: los botones (128 × 128 C8: L, Z, C, A, B, R, Y, X, START, cruces) y las etiquetas (dos de 128 × 512 C4, 23 filas de 22 px: Advance, Back, Next, Player ABL, Move CRS, Change, … / Yearly Schedule, Map, Schedule, …, Forward, Fast Display, History, Skip), cada uno con una cabecera 0x40 bytes antes de los texels ({alto << 16 | ancho, formato, texels}) y su paleta RGB5A3 justo detrás. Mientras la lista está abierta, el runtime busca esas cabeceras, reconoce los atlas por el XXH64 de sus texels (el hash de reemplazo de aurora), los decodifica y dibuja «X Change» detrás de Move CRS con esas mismas imágenes (nada sale del juego en marcha). Ojo: MEM2 mide aquí 128 MB (hasta `0x98000000`).
- **Los días de descanso del jugador de dos vías en MLB Life** (17 de noviembre de 2026; parche `wiicompiled-two-way-player`; desensamblado y ejecución con la partida de un jugador): tras su primera apertura de temporada regular, el juego simulaba todos los partidos de su equipo hasta su siguiente turno. En pretemporada no pasa, porque lanzar no cansa. Dos cosas lo dejan fuera. **Sus días hasta el próximo turno**, `0x80A3D574`(1): `0x80BAEBB8` (rotación, id) lo busca en la rotación de su equipo (`0x80B2D000`) y cuenta desde el puesto de hoy (`0x80B2D068`); da -1 para un bateador (`0x80B06860`, lo primero que pregunta) o un pitcher fuera de la rotación, como antes de su primera apertura. `0x80973664`, que reúne los jugadores de cada equipo para un partido, deja fuera al jugador de MLB Life mientras sea mayor que 0 (`0x80974DB0`). **Su estado del día**: los 4 bits altos de la palabra +8 de su entrada en el mapa de `0x81049E90` (`0x80B2D27C`(id), `0x80B36D70`): 1 lesionado, 2 descansando (unos días tras una apertura). `0x80AF33E8`(id) da 0 para los dos y `0x80AF3354`(id) los distingue: 6 lesionado, 5 descansando. Con ese estado el plan del día (`0x80A3D0FC`: estructura {modo de la franja de día, modo de la de noche, marca}, modo 2 juega / 3 se simula, en `r28`; pregunta a `0x80A2F88C` al final, con retorno a `0x80A3D22C`) da 3 a su partido, y `0x80973664` no lo marca disponible (bit `0x20000000`, `0x80974E6C`). Solución: para un jugador de dos vías que no sea «solo pitcher», el nativo de `0x80B06888` responde «bateador» cuando lo pregunta `0x80B06860` para `0x80BAEBB8` (su dirección de retorno, `0x80BAEBE8`, está en la pila de `0x80B06860`, +20), y en la pregunta del plan se borra el estado de descanso. Ya descansado, MLB Life lo hace su P del día; sacarlo antes de que el juego termine la alineación lo devuelve al campo de cátcher (`0x808880FC`), así que, una vez hecha, el juego elige otro abridor sin él (`0x80887C48`, con su casilla fuera del roster) y se intercambian las casillas, y la regla lo pone de DH. **Ojo:** el campo de bits 14–15 de la palabra +0 de su casilla del roster (`0x80A2F7B4`, `0x805F457C`) también lo excluye (`0x80974D84` salta a los que tienen 1), pero borrarlo lo manda a las ligas menores (ese día juega un partido de AAA). **Comprobado** con la partida del jugador (Red Sox, día 93, el siguiente a su apertura): Todd DH 1.º en el Rogers Centre, T. Guerrero de abridor, el partido carga; los días 93 y 94 juega de DH (batea) y el 95, su turno (cada 5.º partido), con el rol «Two-way» abre de P y es DH 1.º en Fenway y el partido carga en modo pitcher; con «Batter only» ese día B. Bello abre y él juega 2B, su segunda posición. El menú de MLB Life arma sus botones con un salto por tabla (`0x809A9C44`, 20 entradas en `0x80E6EC98`). **«X Change» para todos**: el cambio del panel del menú y de los ejercicios con X ya no depende de ser de dos vías ni del rol; a quien no es de dos vías solo le cambia el menú y la práctica (un pitcher sin posición sale como RF).
- **Practice Alone y la tienda del jugador de dos vías en MLB Life** (18 y 19 de noviembre de 2026; parche `wiicompiled-two-way-player`; desensamblado y ejecución con la partida de un jugador). **PRACTICE ALONE** (FREE, acción 16 del salto por tabla del menú, caso en `0x809AA1A0`): primero `0x809DFA0C` mira el cansancio (si toca, encola el guion 3:217 y resta 30 con `0x80A16F48`); después `0x809DF54C` (sin argumentos; su único llamador vuelve a `0x809AA1A8`) lo calcula todo en el momento de elegir, antes de mostrar texto: pregunta a `0x80A2F88C` cuatro veces (retornos `0x809DF560` los guiones, `0x80A3E54C` el material de práctica, `0x80A3DBEC` y `0x80A3E0DC` las ganancias), aplica las mejoras y encola sus guiones del banco 3 (3:211 «I ran my own practice»; 3:212 solo con material). Luego el menú abre la escena 355, que reproduce la cola y vuelve a mirarla al terminar cada guion, así que un guion encolado mientras suena otro se reproduce detrás. Encolar en el banco 3: `0x809D9F74`(guion, 0). Con la regla activa y el rol «Two-way», un nativo de `0x809DF54C` solo encola una pregunta propia (guion 1000 del banco 3, que no está en la tabla del banco: el nativo de `0x80B5C0E4` le da su código) con el retrato del jugador: «Practice on my own today. What should I work on?» y las filas Batting / Pitching. Al saltar a una respuesta (`0x80B5C334`) se ejecuta el original con ese rol y sus guiones salen detrás de la pregunta; el rol se mantiene hasta su siguiente partido, como la elección de la lista de ejercicios (así también el panel de crecimiento). Con «Batter only» o «Pitcher only» decide el rol, sin pregunta. **Comprobado:** Batting sube PWR, RUN SPD y ARM STR con el panel de bateador; Pitching muestra la escena y el panel de pitcher. **La tienda** (PURCHASE, acción 9, caso `0x809A9FB4`, escena 347, constructor `0x809BB9C4`, vtable `0x80E71518`): al abrir, `0x809BC870` arma el stock en `escena + 15044` con `0x80A3E79C` (retorno `0x809BC890`), al azar con la semilla del día. Maestro de ítems en `0x80D17B70`, 16 bytes cada uno: +0 precio (`0x80A08F7C`), +6 rango de tienda, +8 texto, +12 marcas (`0x80A08FC8`; 0x4 material de práctica); no hay campo pitcher/bateador: el reparto va en el código por grupos de id, y el material y los manuales preguntan a `0x80A2F88C` (retornos `0x80A3F8B4` y `0x80A3FE00`). El stock es una lista por bloques de id u32: +4 cuenta, +8 bloques, +16 su nodo (+20 siguiente, +24 anterior; él mismo con un solo bloque), +28 los id, 64 por bloque, 288 bytes. `0x809BCB48` crea un icono por ítem (`0x809BD510`; los iconos en `escena + 15636`, el i-ésimo con `0x809BE1BC`, su ítem con `0x80A092F0`), la rejilla en `escena + 16736` se dimensiona con `0x805F76D0`(rejilla, cuenta, 7, 1, 0) y `0x809BD278` (retorno `0x809BC8A8`) llena la pestaña; `0x809BE1C0` rehace cursor, descripción y barra. La lista pregunta por A en `0x805EF2F8` con retorno `0x809BD994` y la escena en `r31`; la visibilidad de un nodo es su virtual +0x10. Con un jugador de dos vías se arman las dos listas (33 ítems de pitcher y 34 de bateador en la prueba), se crean los iconos de la más larga, abre con la del rol del día y X cambia de lista (sonido 4100), con «X Change» en la barra de ayuda. Lo agotado no va en el stock: un ítem comprado sigue «SOLD OUT» tras cambiar de lista y volver. **Comprobado:** compra del Tube (pitcher, 2.500 $) desde la lista cambiada. **Un jugador que no es de dos vías** (comprobado con S. Ohtani, pitcher sin posición de campo, con contacto 1 y poder 16 puestos en memoria): la tienda abre con la lista original y X no hace nada; Practice Alone no pregunta y practica de pitcher.
- **Historial de MLB Life con paquete de temporada** (23 de octubre de 2026; parche `wiicompiled-life-history-year`): la pantalla History de MLB Life (`0x809AD06C`) lee las entradas del historial de la carrera (registros de 12 bytes desde `[0x8104B5C0]` + `0x1294`, `0x80A18268`; primer word: bits 31..24 año − 1900, 23..20 mes, 19..15 día) y elige la columna con año − 2007 (`addi r19, r3, -0x6B` en `0x809AD3AC`), sobre una tabla de solo dos objetos de texto en `[pantalla + 0x2BCC]`. Con un paquete las entradas están en sus años (la carrera empieza el 8/11/2024 con `start_year = 2025`), así que la columna salía 17 y la llamada virtual por ese hueco saltaba a 0 (crash). Ahora es un sitio de inmediato (`rl8e54.yml`) que resta también el desfase del año inicial. Comprobado por el usuario: History abre sin crash en una carrera con el paquete 2025.
- **Año del roster y familia de MLB Life** (21 de octubre de 2026; parche `wiicompiled-season-roster-year`): `roster_year` en el `mod.toml` hace que los jugadores nazcan `roster_year` − 2008 años más tarde (por defecto `start_year`): con `roster_year = 2025` y `start_year = 2026`, Ohtani (30 en el roster) sale con 31. La familia de MLB Life (esposa e hijos) son registros de `0x20` bytes desde `[0x8104B59C]` + `0x678C`; el primer word lleva la fecha de nacimiento: bits 31..24 año − 1900, 23..20 mes, 19..15 día. Se crea con fechas de 2007 (esposa nacida el 29/7/1983, 24 años; los hijos de 2003 a 2007): el paquete los mueve el desfase del año inicial. Encontrado comparando volcados antes y después de la pantalla «Family Settings». Comprobado: «MLB Life: 6 family birth dates moved 18 years», esposa nacida en 2001 en memoria.
- **Otras fechas de MLB Life** (21 de octubre de 2026; parche `wiicompiled-season-studio`): se buscaron en el código las fechas con el formato de la familia (año − 1900 en el byte alto) y las comparaciones con 2007–2009. Resultado:
  - **Historial de la carrera** (`[0x8104B5C0]` + `0x1290`: número de entradas u16; entradas de 12 bytes desde `+0x1294`, la primera palabra es la fecha): una carrera nueva de MLB Career o Created Player guarda «draft» con la fecha fija 7/6/2007 (`0x80A02F40`, `li 107`), escrita al crearla (`0x80A247C4`), antes de que se fije el desfase de años. Ahora sigue al año inicial del paquete: con `start_year = 2026`, 7/6/2025. Las demás entradas usan el año en pantalla (`0x80A02C60` y parecidas, con `0x80B4A888`).
  - **Pagas de MLB Life** (`0x80980348`, del menú diario): comparan el año en pantalla con 2008 (el primero, en `0x809803B0` y `0x80980634`) para el cobro especial del primer año; ahora con 2008 + el desfase.
  - **Selector de fecha de nacimiento de MLB Career** (`0x80979E88`, vtable `0x80E6BB00`): años de 1968 a 1989 (como año − 1900), por defecto 1/1/1989 (`0x80A1811C` al crear el jugador, `0x8097A170` al restablecerlo). Pinta el siglo «19» aparte (`[pantalla + 0x340]`) y una ruleta de dos cifras (`[pantalla + 0x34C]`, rango por defecto 0..99: el juego pone el valor antes que el rango). El jugador que se crea está en `0x81048B00` (`0x80A180A8`) y al empezar la carrera entra en la tabla de jugadores y se corre con todos. Con un paquete, el selector ofrece los años de la carrera (1968 + desfase hasta 1989 + desfase; por defecto 1989 + desfase): reemplazos nativos de `0x8082B544` (leer el año: corrido para la ruleta, `0x80979EAC`, y la ficha, `0x809B54F0` / `0x809B5ECC`), `0x8082D6D0` (guardarlo: sin correr, desde `0x80979F8C` / `0x8097A024`) y `0x80AF15EC` (la ruleta: «20» y dos cifras desde 2000, y sin recortar el año que pone `0x80979F3C` antes de su rango). Así la fecha guardada sigue en los años del juego y la carrera la corre una vez. Comprobado: con `start_year = 2026` la ruleta va de 1986 a 2007, pasa de 1999 a 2000 y la ficha dice «1/1/2000»; nacido el 1/1/2000, edad 25 el 8/11/2025; sin paquete, 1/1/1989 como el original. Created Player Mode usa jugadores ya creados en Arrange, con su propia fecha.
  - **Tabla de 6 fechas en `[0x8104B5C0]` + `0x58C4`** (8 bytes: marca, dos bytes, fecha): se rellena y se vacía con `0x80A18830` / `0x80A18898` durante la partida, con fechas del día; no lleva fechas fijas.
  - **Novias, amistades y demás personajes de la historia:** no se encontraron fechas de nacimiento suyas; en la partida salen como acontecimientos y contadores. No se probó una boda ni el nacimiento de un hijo en una carrera corrida.
  - **Jugadores de Success** (21 de octubre de 2026): la pantalla «Create Player» de Success no pide fecha ni edad. El jugador empieza nacido en 1988 (`0x80731A00`) y al guardarlo el año queda 2007 − su edad (`0x8074A3B8`, edad de 19 a 50, 22 por defecto), siempre en los años del juego. **Contraseñas de jugador** (My Data › Password Input): 156 caracteres (8 filas de 18 y una de 12) en un búfer de u16 en `0x811169B8`, con su número en `0x811169B6` (vacío = `0xFFFF`). Cada carácter es su código de la paleta, una tabla de 84 u16 en `0x80DAC500` en el orden de la pantalla (A–Z `0xDC`–`0xF5`, a–z `0x20FC`–`0x2115`, 1–9 `0x40CC`–`0x40D4`, luego + − % ± ÷ = ≠ < > ◎ $ △ # & ◇ ♪ ? ! □ ▽ ☆ ⇒ ⇔). Escribiendo el búfer con la sonda y pulsando OK, el juego acepta la contraseña: con la de una foto de un jugador sale «S. Ohtani» (Dodgers, P, 102 mph) y se guarda en la partida principal. Elegido en MLB Life › Created Player Mode: 23 años el 8/11/2007 sin paquete y 23 el 8/11/2025 con `start_year = 2026`, así que el desfase de la carrera también cubre a los jugadores de Success. **Copiar y pegar** (parche `wiicompiled-player-passwords`, `player_password.h`): la pantalla Password Input tiene vtable `0x80DAC73C` (su actualización, hueco 14, es `0x8083F9E4`: según el estado en `+0x2938` llama a una de 14 funciones; 1 = escribiendo, `0x8083FCC8`); los caracteres en `+0x3FB8` (u16), su número en `+0x3FB4` (u32) y el objeto de texto de cada casilla en `+0x3B10` + casilla × 4, que se redibuja con su virtual `+0x3C` (objeto, &código, 1). Un reemplazo nativo de `0x8083F9E4` pone ahí el texto pegado (Ctrl+V) antes del paso 1. La rejilla de Password Display la hace `0x8067A764` (rejilla, jugador): copia el jugador con `0x80677CB8` y lo codifica en `rejilla + 0x1E0` (u16, el código de la paleta sin los bits de color: `& 0x1FFF`, `0xFFFF` tras el último). Un reemplazo nativo de `0x80677CB8` guarda la rejilla para que Ctrl+C lea esa contraseña, y en `r31` la pantalla que la llama: la de jugadores (vtable `0x80DAC8F0`) tiene la página en `+0x5620` (10 = Password Display) y la rejilla en `+0x3230`. Con eso los botones COPY / PASTE / IMPORT / EXPORT solo salen mientras esa pantalla está abierta. El segundo argumento de `0x8067A764` / `0x80677CB8` es el registro del jugador (`0x8058CCD0` lo copia campo a campo a `obj + 0x548`); su primer campo es el nombre: hasta 10 u16 con los mismos códigos de fuente que la contraseña (sin bits de color), `0` = espacio, `4` = punto, `0xFFFF` tras el último («S. Ohtani» = `EE 04 00 EA 103 10F FC 109 104`). Export lo usa para el nombre del archivo. Los botones X / Y del mando se leen en `PADRead` (`0x800B76BC`) antes que el juego, que no los usa en estas pantallas. Comprobado: copiar la contraseña de S. Ohtani, pegarla en Password Input y OK da el mismo jugador.

- **Ligas 15 y 15 como mejora y calendario para ligas impares** (21 de octubre de 2026; parche `wiicompiled-season-modern-leagues`): la opción `[season] modern_leagues` mueve a Houston a la AL West en las partidas nuevas (si ningún paquete trae `[divisions]`). Con ligas de 15, el generador del juego (`0x80B98320`) da calendarios desiguales: en una prueba, 2.286 partidos y de 142 a 162 por equipo, mientras que con 14 y 16 da 162 exactos (2.430). Por eso, si no hay `schedule/<año>.csv` y las ligas son de 15, el runtime pone su propio calendario (`GenerateOddLeagues`) con el formato de las Grandes Ligas desde 2023: 13 partidos contra cada rival de división, 6 o 7 contra el resto de la liga, 3 contra cada equipo de la otra liga y 4 contra el rival natural (162). Las series (de 2, 3 y 4) se reparten en rondas en las que juegan todos los equipos, por búsqueda en profundidad con el equipo más restringido primero; con ligas impares alguna ronda lleva una serie más corta. Casa y fuera se equilibran invirtiendo parejas enteras. Del 25/3 a finales de septiembre, con un día libre cada 4 rondas y la pausa del All-Star. Comprobado en tests (20 años) y en el juego: 2.430 partidos, 162 por equipo, local entre 80 y 83, Astros–Rangers 13, Yankees–Mets 4; calendario de los Yankees con series de división e interliga marcada; simulado hasta el 18/4 sin cuelgues.

- **Postemporada de 12 equipos** (4 de noviembre de 2026; parche `wiicompiled-modern-postseason`, detalle en `docs/postemporada-investigacion.md`): `[estado + 9]` (u8, `0x80B74C38` lo escribe, `0x80B74C48` lo lee) es cuántos partidos de postemporada hay hoy: al pasar de día lo pone `0x80BA1FD4` (cuenta los partidos de tipo 1 del día con `0x80B72A84`). El simulador de la pantalla del cuadro (`0x80BA40F4`, objeto de 0x74 bytes, vtable `0x80E8F1A8`, estados en `0x80E8F160`) solo simula si ese número no es 0. `0x80B985DC` escribe los partidos de postemporada con `0x80B72928` (casa, visita, hora 0x708 = 18:00, tipo 1 en los bits 17–19 de `+0xC`) y `0x80BA0E00`. La ronda guardada es `[P + 640]` (`0x80B88880`); tras un partido, `0x80B8B514` llama a `0x80B8AC38`, que anima cada partido del día (`0x80B8AD28`, también desde `0x80B8AF30`) como serie «primera de la ronda + hueco» y busca a sus equipos entre los ocho del cuadro con `0x80B898FC` (−1 si no está; entonces `0x80B89A84` usa `[obj + 292 − 4]` y salta a basura). **Comprobado** en Temporada de la clasificación a la Serie Mundial, guardado/carga y paso a 2009. **Cuadro:** `0x80B8A250` (pantalla, constructor `0x80B89E58` con el modo en `+2044`: 0 cuadro, 1 simulación) crea el widget `0x80B89368` en `+0x7B8` (equipos de las 8 casillas en `+0x164`, `0x80B898FC` busca su posición) y lo rellena con `0x80B8A584`, que por serie llama a `0x80B899B8` (marcadores) y `0x80B897F0` (casillas), ambos (widget, serie, lado 0, lado 1) con el lado 1 a la izquierda; con ronda 3 se salta el relleno. El título de MLB DATA lo elige `0x80B52240` por `0x80B88880`. Son hojas pequeñas que el traductor integra: un nativo nuevo exige volver a traducir. **Calendario y clasificación** (mismo parche): `0x80B9C4C0` arma un mes de 37 casillas (`[[pantalla + 0x44] + 0xE0 + 4k]`, domingo primero); `0x80B9C938` marca los días de evento de `0x80D2A7F0` con `0x80B9B5F8(casilla, etiqueta, rival, amarillo)`; etiquetas `[casilla + 0xF4 + 4i]` (0 EXHIBITION, 1 DRAFT, 2 ALL-STAR, 3 DIVISION, 4 LEAGUE, 5 WORLD, 6 WIN, 7 LOSE, 8 DRAW, 9 RETIREMENT), imagen en `[nodo + 0xDC]` (cambiarla se ve al momento); una SURF apunta en `+0x18` a un rectángulo {0, 0, ancho·alto mostrado, u0·v0, u1·v1, −1, 0} y en `+0x1C` a {1, → cabecera de textura}. La clasificación decide sus distintivos con `0x80B8D69C`/`0x80B8D6F4` (posiciones `liga·4 + división` y `liga·4 + 3`, vía `0x80B8CE9C`) y los pinta `0x80B7C62C` (paneles `+0x110` comodín, `+0x114` división). **Plantillas de septiembre:** la noche del 1/9 (`0x80B5C46C`, víspera del evento 58) `0x80B8CBD8` marca a todo jugador que no está en AAA (bit `0x02` del registro `+0x16`, `0x80BA029C`); el evento 55 (día 277), desde el arranque del día `0x80B5C4D4`, llama a `0x80B8CC80`, que para los 30 equipos sube a MLB los marcados que estén en AAA y baja a AAA los no marcados de MLB (estado 1 MLB, 2 AAA, `0x80B06D90`); `0x80B8CB44` borra las marcas el 31/10. Plantillas: cabecera en `0x8103CFB8`, palabra de casilla = id << 16 | estado en los bits 14–15.

### Datos por año

- **Datos por año del modo Temporada** (P = `[0x8104B5AC]`, X = `[0x8104B5A0]`, Q = `[0x8104B59C]` + 1344; confirmados en volcados de memoria):

  | Datos | Dónde | Por año | Sitio |
  |---|---|---|---|
  | Clasificados de postemporada (8 equipos; 44 = vacío) | P + año × 32 | 32 bytes | 20 años |
  | Series de postemporada (8 series de 20 bytes) | P + 648 + año × 160 | 160 bytes | 20 años |
  | Clasificación de las ligas | X + 0x11CD0 + año × 336 | 336 bytes | 21 años |
  | Un equipo por año, sorteado al crear la partida | X + 0x159A0 + año × 2 | 2 bytes | 20 años |
  | Valor anual de finanzas | Q + 4 + año × 4 | 4 bytes | **10 años** |
  | Resumen anual de finanzas (10 conceptos y saldo) | Q + 44 + año × 44 | 44 bytes | **10 años** (detrás va la tabla mensual) |
  | Registros de los equipos (8 × 16 bytes) | `[0x8104B59C]` + 60 + año × 128 | 128 bytes | **10 años** (detrás van las finanzas) |

  Casi todo tiene sitio para 20 años; solo las finanzas y los registros de los equipos tienen 10. Con el índice en 10, `0x80C0D658` escribe en el saldo del primer mes. El significado exacto de algunos campos es una suposición: las partidas probadas no tienen resultados jugados.
- **Registros de los equipos por año, otra tabla de 10 años** (20 de octubre de 2026): `[0x8104B59C]` + 60 + año × 128 + k × 16 (8 registros de 16 bytes con campos de bits por año), justo antes de las finanzas (`+ 1344`). La dirección la da `0x80C41BA8` (año, k); escribe `0x80C417A8` (lo llama `0x80C342B4`, desde `0x80BB4A40`, con el índice) y leen doce funciones (`0x80C41800` a `0x80C41B5C`, enteros o multiplicados por el `float` de `0x80D2F7D0`), que usa la pantalla con selector de año `0x80ADC620`. Al crear la partida los 10 años vienen rellenos. Con 20 temporadas, desde la 11 se escribía encima de las finanzas: ahora los años 11 a 20 van aparte, como las finanzas. `0x80BB4A40` no se disparó con los saltos de fecha probados (31/10, 25/12, febrero–marzo).
- **Impuesto de lujo, una tabla fija de 10 años** (20 de octubre de 2026): `0x80C4764C` calcula el impuesto del mes: (nómina, `0x80C475A4`) − (umbral del año), por una tasa de `0x80D2F9E0` (0,225, 0,30 o 0,40 según `0x80C41CFC`, de 0 a 2; parece el número de años seguidos por encima); `0x80C47720` lo apunta como gasto 9 («Luxury Tax»). El umbral lo da la hoja `0x80C4762C` con la temporada de hoy (`0x80B4A7DC`) de una tabla de 10 en el ejecutable, `0x80D2F9B8`: 155.000, 162.000, 170.000 y luego +8.000 por año hasta 226.000 (2017). Pasado 2017 el juego lee lo que sigue a la tabla (las tasas como enteros, luego otros datos): sin impuesto en 2018–2020 y, desde 2021, un umbral de 0 o negativo. Probado: el informe del 1/2/2029 restaba 480.304.640 P de impuesto. Con más de 10 temporadas el umbral sigue con el último paso de la tabla (+8.000 por año); con 10, igual que el original. También la leen `0x80BC3C3C` y `0x80C4113C` (dos veces). Un barrido de las lecturas de tablas fijas con el índice del año (`0x80B74BCC`, `0x80B4A7DC`, `0x80B4A888`, `0x80B74C00`) no encontró otra.
- **«Annual Results» (Management):** la monta `0x80BECE70`, con 10 páginas (`[pantalla + 11184]`, una por año) y el título de cada año como imagen (tabla de 10 en `0x80E98850`, de 2008 a 2017, que pone `0x80C10424`). `0x80BECF40` rellena los años pasados y pone el cursor en la página del índice, que pasada la temporada 10 cae fuera de las 10 (el juego se colgaba). `0x80BECFD0` cambia de página. «Monthly Results» (`0x80BCEF7C`) también pone la imagen del año del índice.
- **No son del modo Temporada:** la tabla de 428 bytes por año de `[0x8104B5C4]` y la de 176 bytes son de MLB Life (sus punteros valen 0 en Temporada). (año + 1) × 10 + 390 en `0x80B3C99C` y (año + 1) × 3 en `0x80BF54BC` son cálculos, no tablas.
- **Sin encontrar todavía:** un historial de premios o de estadísticas de jugadores por año.

### Partida guardada de Temporada

- **La partida de Temporada** (`pm3usse<hueco>.dat`, 1.179.648 bytes) es una copia de un bloque de memoria; un desplazamiento del archivo es la posición dentro del bloque + 0x8C. El índice del año está en el archivo en 0x47E8C. Cambiar el día en memoria y guardar mueve la fecha de la partida.
- **Sitio libre en el archivo, no en memoria:** los datos de la partida ocupan 0x119910 bytes; el archivo se rellena con ceros hasta 0x120000 (26.352 bytes libres). Al cargar, el juego lee el archivo a un búfer aparte y copia solo esos datos, así que lo que haya en la cola del archivo no llega a memoria ni impide cargar (probado escribiendo una marca en 0x11F000). La memoria que sigue a los datos la usa otra cosa.
- **Cargar y guardar una partida de Temporada:** la carga lee el archivo en trozos de 16 KB hasta el trozo que pasa del final de los datos (0x11C000), sin llegar al final del archivo. Al guardar, el juego lee entero el archivo viejo de la ranura, escribe el nuevo y lo vuelve a leer entero para comprobarlo. Por eso el runtime lee la cola por su cuenta cuando una lectura llega al final de los datos, y la descarta si las lecturas siguen más allá.

Fuentes: `wiicompiled-season-probe.patch`, `tools/season_save.py`, volcados en `local/tmp/season/`, `docs/superpowers/specs/2026-10-19-season-archive-findings.md`.

## 10. Gráficos (GX y VI)

- **Panorámico nativo:** el juego consulta `SCGetAspectRatio` (`0x800D3374`) desde `0x8004D994`, `0x80055928`, `0x80062D24` y, en el REL, `0x807AB5D4` y `0x80CCAE3C`, y adapta la imagen a 16:9 (los objetos redondos siguen redondos). Código traducido y observación, `RL8E54`. **Hasta el 17 de octubre de 2026 no se activaba en el recomp:** la respuesta propia de Wiicompiled a `SCGetAspectRatio` lleva la dirección de Mario Kart Wii y no se enganchaba, y la función original lee `IPL.AR` de un SYSCONF que la instalación no tiene, así que devolvía 4:3 y «Forzar 16:9» solo estiraba una imagen 4:3 (lo notó un jugador). Arreglo: nativo `hle/mlb/sc_aspect_ratio.cpp` en `0x800D3374` (parche `wiicompiled-mlb-widescreen`), que contesta según los ajustes de vídeo. Comprobado en el partido de prueba: el juego registra `SCGetAspectRatio -> 16:9`, la bola sale redonda y el texto del HUD con sus proporciones.
- **Borde negro de la imagen:** el juego configura el VI con 640x480 (`VIConfigure` `0x800B37FC`, `viXOrigin` 40, `viYOrigin` 0) y su copia de pantalla toma las 480 líneas, pero dibuja dentro de un borde negro de 16 líneas arriba y abajo (448 líneas útiles, también en los menús); la línea contigua sale medio oscura. Medido en capturas del partido de prueba y del menú de estadios, `RL8E54`. En una tele el overscan lo escondía; en un monitor eran dos franjas negras (lo pidió un jugador). Opción «Llenar pantalla» (`[video] crop_black_borders`, activada por defecto): la copia de pantalla deja fuera 17 líneas arriba y abajo (`aurora_set_display_crop_lines`, parche `wiicompiled-mlb-fill-screen`) y la imagen ocupa la ventana; en 16:9 queda un 8 % más alta (480/446). Comprobado: sin franjas ni filo oscuro y con el HUD completo.
- `GXInit` `0x800C25CC`, `GXCopyDisp` `0x800C61F8`.
- Variables globales de GX:
  - `FifoObj` `0x802D2AC0`
  - `gxData` `0x802D2B40` (el puntero `__GXData` está en `0x8031C398`)
  - FIFO de la GPU `0x802D3140`, de la CPU `0x802D3164`, de listas de pantalla `0x802D3188`
  - cola de `GXDrawDone` `0x8031B6F8`
- Variables globales de VI:
  - inicializado `0x8031B400`
  - formato de TV `0x8031B470`
  - callbacks post/pre retrazo `0x8031B47C` / `0x8031B480`
  - cola de `VIWaitForRetrace` `0x8031B488`
  - contador de retrazos `0x8031B4AC`
  - `HorVer` `0x802BD070` (`+0x30` = siguiente framebuffer)
- **Cómo dibuja:**
  - Todo el 3D va por listas de pantalla (display lists); la interfaz escribe directo en el FIFO.
  - Los modelos con esqueleto usan `GX_VA_PNMTXIDX` directo, con POS/NRM/CLR0/TEX0 en `GX_INDEX16` (vértices de 9 bytes).
- **Carga por fotograma:**
  - Menús: 200-450 dibujos.
  - Partido: de 208 a 1.012.
  - Vista de fildeo: 650-990.
  - Unas 35 copias EFB por fotograma en partido; unas 17 van a texturas ya leídas en el mismo fotograma.
- **Pantalla de la correa:** compone la imagen, la copia con `GXCopyTex` a `0x90000840` en 512×480 y la dibuja como textura de 512×512 sobre un quad de pantalla completa. El hardware no comprueba el tamaño, así que la copia rellena las filas de arriba.
- **TLUT:** el juego vuelve a inicializar el mismo objeto TLUT en cada dibujo, sin destruirlo.
- **Mapa de entorno en la CPU:** `0x8000D770(modelo)` (único llamador `0x8000CD0C`) calcula por vértice las coordenadas de un mapa esférico. Es la función del juego que más CPU gasta en un partido (~4,1 % del hilo principal en la Switch, más ~0,8 % en la raíz que llama por vértice). Medido con el perfilador de la Switch y leído en el ejecutable, `RL8E54`.
  - Entrada: `r3` = modelo; `[modelo+0x18]` = forma (si es 0 no hace nada), `[modelo+0x20]` = tabla de punteros a los índices de matriz por malla (modelos con esqueleto).
  - Primero cambia de búfer de UV: `0x80058B98(forma)` hace `[forma+0x18] = [forma+0x18] + 1`, o 0 si llega a `[forma+0x1C]` (doble búfer).
  - Matriz M = matriz de cámara `gfx+0x1F5C` × copia de la matriz del modelo `gfx+0x1FCC` (`0x8005FA84` = `PSMTXConcat` con los argumentos girados), en la pila (`gfx` = `[r13-0x759C]`). R = M con la columna de traslación puesta a la constante `r2-0x7F90` (0,0).
  - `0x80046610(gfx, &paleta, &otro)`: si el byte `gfx+0x2030` es distinto de 0 devuelve la paleta de matrices de piel (`gfx+0x2034`) y `gfx+0x2038`; si no, ceros. Con paleta, cada vértice usa la matriz `paleta + 48·índice` (un byte por vértice) para posición (`PSMTXMultVec`) y normal (`PSMTXMultVecSR`); sin ella, M para la posición y R para la normal.
  - Mallas: `[forma+0x24]` mallas (`0x80059278`); la entrada de la malla i es `[forma+0x20] + ([forma+0x18]·[forma+0x24] + i)·0x1C`; `+8` posiciones (`0x800592CC`), `+0xC` normales (`0x800592F0`), vértices = (`[+0xC]` − `[+8]`)/12 (`0x80059314`: las normales siguen a las posiciones), búfer de UV = `[[entrada]+0x18]` si el bit 3 del byte `+0x18` está puesto, si no 0 (`0x80059290`).
  - Por vértice: p = M·pos, n = R·nrm, p normalizado (`PSVECNormalize` `0x800635B4`: `frsqrte` y un paso de Newton con 0,5 y 3,0; si |p|² es 0 no cambia), r = p − 2(p·n)n, r.z += 1, s = 0,5/√(r·r) (raíz `0x80128FD0` → `__ieee754_sqrt` `0x80126AE8`; si la raíz es 0 usa 1e-7, `r2-0x7F88`), u = su·(0,5 − r.x·s), v = sv·(0,5 − r.y·s) con su y sv iniciados a 1,0 en la pila; dos floats por vértice en el búfer de UV.
  - Al final `0x80059350(forma)` vacía la caché de datos de los búferes de UV (`DCFlushRange`) y llama a `GXInvalidateVtxCache`.
  - En el port de Switch es un nativo (`runtime/src/hle/mlb/envmap_natives.cpp`): la misma aritmética en precisión simple del anfitrión, idéntica bit a bit a la traducción (comprobado en qemu-aarch64), con las escrituras de pila una vez por malla.
- `PSMTXConcat` está en `0x800A890C`; `0x80053174` borra una tabla de `0x1E00` bytes y prepara 64 registros.
- **Color en float a `GXColor`:** `0x8005643C(rgba)` convierte 4 floats en un `GXColor` (`(int)(c·255 + 0,5)` por canal, `fmuls`/`fadds`/`fctiwz`, constantes en `r2-0x7988` y `r2-0x798C`) y devuelve los 4 bytes en `r3`. La llaman 19 funciones del montaje de luces y materiales (p. ej. `0x80045BCC` antes de `GXInitLightColor`); ~0,9 % del hilo principal en la Switch.
- **Saltos con máscara:** el juego usa tablas de saltos acotadas con `rlwinm` en vez de `cmplwi` (p. ej. `0x80031218`).

Fuentes: `config/wiicompiled/rl8e54-data.csv`, `docs/wiicompiled-feasibility.md`, `wiicompiled-aurora-partial-efb-copy.patch`, `wiicompiled-tlut-reinit-cache.patch`.

### Picos de fildeo en Switch: modelos, GX y disco

**Sonda GX-F1 en consola (28 de octubre de 2026, RL8E54/P18b, sin traslado HLE):** benchmark sembrado de 90,0128 s con perfil emparejado GX y picos a 20 ms; portátil/deko3d, CPU1020/GPU307/EMC1331 verificados al principio y final. 59,4027 fps, p95 host 18,4216 y p99 21,7355 ms; 124 picos, uno >30 ms. `wait_processed` aparece en 247/2.670 muestras de picos, en 90 frames; los W cercanos muestran trabajo decoder/estado/memoria, sin identificar una única causa. Última ventana deko3d: GPU p99 20 ms, 73 frames >16 ms; sus IDs/ventanas no equivalen a los host del sampler. Hay motivos para liberar el principal y una carga GPU que también puede superar el presupuesto: mover HLE no garantiza por sí solo 60 fps estables. Captura instrumentada, no medición de ahorro ni replay idéntico. Fuente privada: `nxlink-MLBPowerPros2008-20261028-170606.log`, `elf-syms-P18b.txt`, `local/tmp/cpu/GX-F1-console-report.md`.

**Factibilidad de separar GX (28 de octubre de 2026, RL8E54; inspección estática del port):** el estado del SDK en RAM guest, `g_hleGxState` y el `__gx` privado de Aurora son distintos. `GXGetViewportv` tiene dos callers directos traducidos y devuelve seis floats guest; además, el scan de listas consulta VCD de Aurora. `GXInitTexObj*`/LOD escribe los 32 bytes guest inmediatamente; el wrapper de `GXInitTlutObj` mantiene metadata/objeto host y no escribe una estructura TLUT guest. Los objetos conservan punteros a texels/paletas que se leen más tarde; DC flush/DMA notifica cambios sin capturar esos bytes ni esperar al decoder. G7 exige un solo hilo dueño de los mapas. Por ello, la separación requiere sombra/efectos guest síncronos, ownership y orden explícitos, no una cola de punteros. Los wrappers `UNBOUND` con nombres MKW no prueban que falte un getter MLB. El log P18b posterior a 60 s contiene tres picos y ninguna muestra de `wait_processed` en ellos, sin muestras W ni relojes: no demuestra la causa de los bajones actuales. Informe, rutas y límites: [factibilidad GX](gx-offload-feasibility.md). No se cambió runtime ni se midió ahorro nuevo.

Investigación del 28 de octubre de 2026, `RL8E54`. Fuentes privadas: `nxlink-run23.txt` y sus símbolos (solo frames > 5000), `nxlink-run12.txt`, código del runtime y traducción; análisis reproducible en `local/tmp/cpu/P11-profile*`.

- **La espera mayor es GX:** en los 39 picos capturados (30,2–48,7 ms), 333 de 1.270 muestras (26,2 %) incluyen `wait_processed`, dentro del drenaje GX de fin de fotograma. Son muestras de tiempo transcurrido, no de uso de CPU. GX del productor tiene otro 20,9 % de muestras propias y el código traducido 26,5 %. No hay recuentos de jugadores, huesos ni vértices: estas capturas no permiten calcular ms por jugador. Run23 tampoco registra relojes; run12 sí confirma CPU 1020/GPU 307 MHz al inicio y al final.
- **Qué espera el productor:** `shared.processed >= target` en `aurora-main/lib/gx/fifo_async.inc`. Antes se bloqueaba y notificaba al productor después de cada segmento mientras este esperaba, aunque faltaran muchos para su objetivo. La fase 56 publica el objetivo y notifica cuando lo alcanza, conservando el protocolo secuencialmente consistente, el mutex y el servicio de temporizadores cada 1 ms. El ensayo de concurrencia con el código real compara orden y visibilidad de los datos, carreras de sueño/despertar y espera anidada desde el callback; la mejora en consola sigue pendiente de medición.
- **No confundir decodificación con CPU:** los 11,026 ms/fotograma de `gx_fifo_decode_ms` en run12 incluyen esperas y bloqueos del worker. `end_frame` espera que termine el worker de presentación antes del drenaje observado; el perfil del hilo principal no identifica por qué quedó trabajo GX pendiente. Tampoco se deben sumar vistas inclusivas de la misma espera.
- **Publicación de vértices:** cuando `GXSetVtxDescRun` ya tiene forzada la publicación de VCD (bit 8), ningún elemento restante necesita una comparación con el estado anterior ni una sonda al decodificador. La fase 57 conserva los cambios de atributos y calcula los bits finales de normales una vez al acabar. Comparación del código real con las llamadas individuales: 200.000 secuencias ordinarias y 500.000 con listas vacías y atributos repetidos, sin diferencias en estado, sondas ordenadas ni contadores. Conserva los interruptores G6/A3 existentes.
- **Límite de una nativa pequeña:** `0x806EEDF4` multiplica en sitio el cuaternión de cuatro floats de `r3` por el de `r4`; la llaman `0x806E8760`, `0x806E8DC4`, `0x806EE574` y `0x806EE99C` al componer transformaciones del esqueleto. Un prototipo privado pasó 200.000 comparaciones en qemu de contexto completo, memoria y accesos, pero su presupuesto propio en run12 es solo ~0,077 ms/fotograma. Se dejó fuera: menos instrucciones por llamada no demuestra una mejora suficiente de los picos.
- **Disco:** run23 acumula 36,73 ms de aperturas/lecturas del hilo principal en 14 de esos 39 picos; parte del IPC muestreado pertenece al registro de nxlink. En run14, las voces muestran grupos de 4 lecturas/66 KiB. El `newlib` instalado confirma que el `fseeko` con búfer puede rellenar 1 KiB y que `fread` puede dividir la lectura final. La fase 58 abre los ocho handles existentes de `ReadExact` sin búfer de stdio; mantiene las lecturas físicas síncronas y el orden de DMA/callbacks. 1.067 comprobaciones de rangos, errores, expulsión de handles y truncado pasan. No modifica el audio ni añade una caché de voces.

Las fases 56–58 quedan reproducidas en los parches de Switch, con los cambios a texto anterior integrados en las fases 22, 45 y 41 respectivamente. Las pruebas locales de corrección no sustituyen una comparación desde el mismo estado guardado y con relojes stock en la consola.

**Prueba en consola de P11:** dos arranques sembrados del benchmark, 90 s cada uno, portátil, CPU 1020/GPU 307/EMC 1331 MHz confirmados al inicio y al final. NRO anterior: 59,3913 FPS, p95 18,6312 ms, p99 22,5669 ms, espera FIFO 0,309 ms/fotograma. P11: 59,8245 FPS, p95 17,1506 ms, p99 19,6526 ms, espera FIFO 0,187 ms/fotograma; cero errores GX en ambas. La partida automática no es una repetición idéntica: la anterior entró en otras fases al final y su última ventana tuvo 73 fotogramas con GPU >16 ms frente a 1 en P11. Por tanto, esas diferencias no prueban por sí solas un ahorro del parche. El mismo pico del frame 4115 persiste: 33,1 ms antes y 32,5 ms con P11, con 19 muestras que incluyen la espera GX en ambas; no hubo E/S ni compilación de shaders en ese pico. Hace falta observar también al decodificador. Fuentes: `nxlink-P11-baseline-20261028-113902.log`, `nxlink-MLBPowerPros2008-20261028-113447.log` y sus símbolos, análisis `local/tmp/cpu/P11-console*`.

**Muestreo del worker GX (fase 59):** `WIICOMPILED_SWITCH_PROFILE_GX=1` junto con la captura de picos añade líneas `[spike] W` de PC/LR, con su propio instante. El hilo principal se reanuda antes de pausar GX; si cambia el frame se descarta la asociación. No lee la pila de GX ni añade otro hilo de muestreo, y cuenta por separado los fallos de pausa/lectura/reanudación. Apagado por defecto. Las 18 comprobaciones del código extraído incluyen errores y carreras de cambio de frame; la fuente compila para AArch64. Es diagnóstico: los SVC adicionales perturban los tiempos, y PC/LR de una espera genérica pueden no identificar el mutex o su dueño.

**Texturas recreadas en pleno partido (P13, fases 60–61):** el worker GX pasaba ~la mitad de las esperas del hilo principal en `auto_mips::build_chain`, `convert_texture_palette` y XXH3. Causa: la caché de texturas estáticas de aurora se indexa por **dirección** guest (`StaticTextureKey`: puntero, tamaño, mips, formato, versión), y el hash solo valida. MLB reinicializa sus paletas (TLUT) y objetos de textura constantemente; `tlutDataVersion` solo crece, así que una paleta que vuelve a bytes anteriores es una clave nueva y re-convierte cada textura CI que la usa (más su cadena de mips, porque salen como RGBA8 sin mips). Además, al llegar a 512/256 entradas se borra todo lo no referenciado y el memo por objeto se poda tras ~20 frames sin uso, así que un jugador fuera de cámara pierde sus texturas y vuelven a crearse todas al reaparecer. Fase 60: `build_chain` 2–3× más rápido con salida idéntica byte a byte (408.832 casos). Fase 61 (solo Switch): caché por contenido (XXH3 de texels y paleta + dimensiones/formato) y pool LRU de texturas retiradas (96 MiB / 768; `WIICOMPILED_SWITCH_TEXRETAIN_MB`, `_ENTRIES`, `WIICOMPILED_SWITCH_TEXCONTENT=0`), con `WIICOMPILED_SWITCH_TEXSTATS=1`. Consola, benchmark 90 s stock: 292 creaciones, 103 evitadas por contenido, mips 62 ms en total; 0 picos >30 ms (base 4) y 193 frames tardíos frente a 231 en la misma escena final, limitada por GPU (73 frames >16 ms). Log `nxlink-MLBPowerPros2008-20261028-121420.log`.

**Toma inicial limitada por GPU (P14):** con `WIICOMPILED_DK_PASS_TIMES` la toma que muestra a todos los jugadores cuesta ~21 ms de GPU a 307 MHz en 60 pasadas sobre el EFB de 939×528: pasada 0 (244 dibujos, 5,6 ms), 28 pares de pasadas pequeñas por jugador (2–11 dibujos + conversión 188×128 o 94×32; ~5 ms en total), escena principal (275 dibujos, 5,8 ms) y un efecto a pantalla completa (2,3 ms). Un A/B en consola de barreras (saltar vaciados del tiled cache, lean barriers, y una sonda sin barreras de fin de pasada) dio ≤0,25 ms: el costo es dibujo real, no sincronización. Cambios descartados; diff en `local/tmp/cpu/P14-deko-barriers-rejected.diff`. Log `nxlink-MLBPowerPros2008-20261028-124207.log`.

**Video THP (P16, fase 63):** el juego reproduce THP (Dolphin SDK THPDec). `0x80084A30`/`0x8008559C`/`0x800857EC` son `__THPDecompressiMCURow` (512×448, 640×480…): por MCU, seis decodificaciones Huffman (`0x80085A48` ×4 Y, `0x800860A4` U, `0x8008672C` V; lector de bits en `ctx+0x69C/0x6A0/0x6A4`) y seis IDCT 8×8: `0x80084C7C` `__THPInverseDCTNoYPos(s16 coef[64], u32 xPos)` ×4 y `0x80085108` `__THPInverseDCTY8` ×2 (8 filas más abajo). Descuantizan con 64 singles en `*(r13-28672)`, transforman por filas a un workspace de 64 floats en `0x802B6860`, luego por pares de columnas, y guardan u8 con GQR6 `0x3D043D04` (x/8, 0..255) en `*(r13-28608)` con stride `*(r13-28640)`. Nativas NEON bit a bit idénticas (`thp_natives.cpp`, `WIICOMPILED_NATIVE_THPIDCT=0` para desactivar); 300.000 casos en qemu sin diferencias. En consola: IDCT del video de introducción 10,8 → 2,25 ms/frame. **No es el costo del fildeo:** solo aparece en la intro.

**Hilo principal en juego (P15/P16, perfil por ventanas):** en ventanas de juego el hilo principal tiene 0,2–0,7 ms libres por frame: código traducido ~6 ms, HLE GX + aurora ~5, runtime/llamadas/memoria ~2,2, audio ~0,9, nativas ~0,5. No hay una función dominante; con más jugadores en cámara crecen a la vez el código del juego y el GX.

### Cámara del partido

Encontrada el 18 de octubre de 2026 para la vista previa de estadios (`runtime/src/hle/mlb/game_camera.cpp`, parche `wiicompiled-stadium-viewer`). Métodos: volcados de MEM1 cada 3 s (`WIICOMPILED_DEBUG_MEM1`) buscando pares ojo/objetivo plausibles; watchpoint de escritura sobre el ojo (`WIICOMPILED_DEBUG_WATCH`) resuelto con `llvm-nm`; envoltorios temporales en los shards.

- **Objeto cámara** (clase del DOL, vtable `0x801568AC`, bloques de `0x2C0` bytes en el montón de MEM1; su dirección cambia entre ejecuciones):

| Offset | Campo |
|---|---|
| `+0x40` | ojo (x, y, z, 1), en decímetros, Y arriba, segunda base hacia −Z |
| `+0x60` | objetivo (x, y, z, 1) |
| `+0x70` | vector arriba (0, 1, 0, 1) |
| `+0x8C` | puntero a su función de vista (`0x80055D24`) |
| `+0x90` | puntero a su función de proyección (`0x80054B1C`) |
| `+0x94` | cot de la mitad del ángulo **horizontal** de la proyección: 2,206 en la vista del bateador (48,8° de ancho; 28,6° de alto en 16:9). Comprobado al dibujar la colisión en el visor: leído como ángulo vertical, todo salía 16/9 veces más cerca del centro de la imagen |
| `+0x154` | matriz de vista 3×4 |
| `+0x184` | dirección de la vista |

- **`0x80055D24`** reconstruye la vista en cada fotograma: `LookAt` propio del juego (`0x80055620`, firma como `C_MTXLookAt`: matriz, ojo, arriba, objetivo) en `+0x154`; luego `objetivo − ojo` (`0x8006327C`) guardado con `0x80060588` en `+0x184`. El partido **no** usa `C_MTXLookAt` del SDK (`0x800A8DC4`); sí lo usa el render de Miis (`0x80090AF8`).
- **Director de cámaras** del partido: objeto apuntado desde `0x81050810` (BSS). `0x80C779D4(director, fuente)` copia una cámara fuente en la principal con `0x80055300` (copia de cámara, 633 bytes desde `+0x40`); la principal la da `0x80061CF8([[director+60]+732], 0)`; después marca el bit 1 del byte `+128`, llama al virtual `+24` de la cámara, a `0x80C6217C([director+60]+64)` y al virtual `+116` de `[director+60]`. Solo actúa con `[director+64] == 5`.
- **Tomas** (cámaras fuente, una por toma, cada una con su propio controlador; vistas en 2 minutos de partido automático):

| Quién llama al director | Toma | Ojo → objetivo de muestra |
|---|---|---|
| `0x80CC5BE8` | detrás del bateador (cambia de lado con la mano del bateador) | (±2,1, 15,5, 59,6) → (∓9, −1,7, −229) |
| `0x808F1CD8` | jugada, alta y lateral tras el batazo (cot 3,51 ≈ 31,8°) | (±328,6, 184,8, 102,7) → (0, 0, −120,1) |
| `0x80AA0BA4` | lejana; varía: (−570,5, 200, −560,5) → (−4,8, 5, −189,1) o (0, 51,3, 154) | — |
| `0x808962AC` | presentación (al empezar) | (0, 50, 0) → (0, 699, −1200) |

  No apareció una cámara aparte para lanzar: con la IA, el lanzamiento se ve desde la del bateador.
  Al empezar, un vuelo de presentación mueve la cámara principal por el estadio sin pasar por el director (escribir su ojo y objetivo antes del `LookAt` no lo frena). Aplicar una toma con `0x80C779D4` lo termina.
- **Lo que no sigue a esta cámara:** los jugadores, la pelota y el cursor de la zona de strike se dibujan con la matriz de vista (`+0x154`) de las cámaras fuente, no con la de la principal; el HUD es ortográfico. El estadio, el público y las banderas sí siguen a la principal.
- **Actualización del partido por fotograma:** `0x808816C8(partido)` llama a `0x8088175C(partido)` (máquina de estados propia vía `0x80882E84`) y después a `0x808661BC(partido)`, que salta a `0x80866EA4`: el árbol de estados del partido. Es una máquina de estados jerárquica: `0x8086C980(nodo, ptmf, evento)` apila el estado (`[nodo+16]` es la profundidad; `+4`, `+20`, `+32` y `+44` por nivel) y llama al manejador con `0x80129758` (llamada a puntero a miembro). Del árbol cuelgan el lanzamiento, el bateo, la defensa y el director de cámaras: la pila de una toma de bateador es `0x80CC5BE8` ← `0x80CAD398` ← `0x80867A74` ← `0x8086C980` ← … ← `0x80866EA4` ← `0x808816C8` ← `0x80022438`. El público animado y las banderas del estadio se actualizan fuera de ese árbol: sin él siguen moviéndose (comprobado en el estadio original).
  El slot `+0x18` (`0x808816FC`) del vtable `0x80E5E350` no se llamó ni en 60 s de partido normal: no es esta actualización.
- **El recomp** sustituye `0x80055D24` y `0x80C779D4` por versiones nativas idénticas. Con la vista previa activa, la primera escribe el ojo y el objetivo de la cámara libre en la cámara principal antes del `LookAt`, y la segunda aprende cada cámara fuente por quién la aplica, para mostrar esas tomas. Partido normal comprobado sin cambios: mismas tomas en el mismo orden.
  Con la cámara libre, las cámaras fuente miran a otro lado (desde 10 km bajo el campo) para sacar de pantalla jugadores, pelota y cursor; su ojo, objetivo y vector arriba se guardan y se reponen al elegir una toma. `0x808816C8` también es nativa: en la vista previa, con el estadio ya en pantalla, se salta `0x808661BC` y el partido queda quieto (2 minutos sin accesos fuera de memoria; el partido normal sigue jugando).
- **Movimiento por fotograma de la toma de jugada** (8/12/2026, `MLBPP_CAMLOG=1`, 90 s de partido automático): en cada fotograma `0x80055D24` reconstruye la cámara principal **tres** veces (objetivo del fotograma anterior; objetivo nuevo; `cot` nuevo) y una vez la cámara fuente de la toma, con el mismo objetivo y el `cot` un fotograma atrasado. El objetivo cambia una sola vez por fotograma, a 60 Hz, sin fotogramas repetidos (1.339 de 1.351 intervalos de 16–17 ms). El paneo sube y baja de forma pareja (0, 1, 2… 34 px por fotograma a 1920 px y vuelve a bajar). Durante la jugada el `cot` va de 3,5 a 14,6 (unos 8° de ancho con `fielding_fov = 80`). La trayectoria no necesita suavizado; los tirones que se ven en los batazos vienen de la presentación (ver `docs/trampas.md`, ritmo contra el monitor).

## 11. Mandos

- **Mando de GameCube:**
  - `PADRead` `0x800B76BC`; las llamadas del juego a `PADInit`/`PADRead` están en `0x80040B14` / `0x80040BC8`.
  - El juego divide el stick principal entre **88** y el C-stick entre **64**. Las guías reales llegan a ~87 y ~74, así que un ±127 completo se satura al ~69 % del recorrido.
- **Movimiento del fildeador (comprobado en el juego, 15 de octubre):**
  - El paquete de entrada de cada puerto está en `common+992+puerto·368` (`common = *(0x8103D118)`); `+12`/`+14` son los ejes del stick en s16.
  - El decodificador de fildeo `0x8088540C` (llamado desde `0x80884FE4`) solo acepta la entrada mientras un humano mueve a un fildeador. Copia esos ejes a `field+656`/`+658` (`field = *(0x8103E708)`) y devuelve `field`; las salidas tempranas devuelven el paquete.
  - `0x8096A690` lee ese vector: guarda el ángulo en `field+676` y pone `field+672 = 1` si algún eje pasa de 8 (stick inclinado).
  - Una diagonal a fondo de un stick redondo, `(60, 61)` tras la puerta de GameCube, hace caminar; el teclado, `(87, 87)`, hace correr. Ampliar solo `+12`/`+14` durante el decodificador, y restaurarlos después, no bastó: el fildeador siguió caminando.
  - **Solución:** el runtime marca el puerto cuando el decodificador acepta la entrada, y en la siguiente lectura de `PADRead` convierte el stick principal de ese puerto en cuadrado: misma dirección y el radio en cada eje. Así `(90, 90)` sin escalar pasa a `(127, 127)`, como el teclado. Con capturas cada 1,5 s en un partido de prueba con fildeo manual, la marca solo se enciende en la vista de fildeo; al pitchear y al batear queda apagada.

- **Objetos de entrada:** son clases C++ con vtable. Con `base` = búfer de `PADRead` − 1648: mando GC en `base+1104`, KPAD en `base+560`, entrada combinada en `base+16`. Cada uno guarda un anillo de muestras.
- **Entero a coma flotante:** `0x80040268` convierte con el truco de CodeWarrior. Usa la constante `0x4330000080000000` de `r2-31664` (`0x8031BD90`); si esa constante se corrompe, todas las conversiones con signo fallan.
- **KPAD/WPAD:** enlazados igual que en Mario Kart Wii.
  - `KPADRead` `0x80104C4C`, `KPADInitEx` `0x80105378`
  - callback de muestreo `0x801056A4`
  - `WPADiInitSub` `0x80108ABC`, `WPADInit` `0x80108CCC`
- **Bits:** Wii Remote A = `0x800`; Nunchuk C = `0x4000`, Z = `0x2000`; GC A = `0x100`, A+Start = `0x1100`.

### Iconos de las ayudas de botones (15 de diciembre de 2026)

Investigación en `local/analysis/button-prompts/informe.md`; implementación en `hle/mlb/button_icons.cpp` (opción
`[ui] button_icons`).

- **Un solo elector:** `0x805D4DE0` (`fn_1_5F78C`, `r3` botón lógico 0..22, `r4` tipo de mando, `r5` alt) devuelve
  `fn_8001D980(0x1F, id)` en salto final. Sus tres llamadores (`0x805D4D90` con 45 llamadas, `0x805D4D00` con 26,
  `0x805D4BF4`) lo llaman con `InvokeDirectCpu`, así que un nativo registrado en esa dirección cubre todas las barras de
  ayuda y glifos que pasan por la tabla (menús, Temporada, MLB Life, Arrange, partido).
- **Canal y tipo:** el llamador saca el canal con `fn_1_7D7E4` (`0x805F2E38`) sobre el u16 `common + 6`
  (`common = *(0x8104E1D8)`) y el tipo es el byte `common + 0x2B8 + canal`. Un mando del PC es para el juego un mando
  de GameCube (tipo 3); el byte no se toca (tiene 210 lecturas y cambia controles).
- **Tabla** `0x80D3F648`, 4 × 23 u32 (columna del tipo 3 primero, luego 2, 1 y 0). Columna del tipo 3: 0 A, 1 B,
  2 Y, 3 X, 4–7 L R L R, 8/9 Y2/X2 (Y y X más anchos), 10/11 L R, 12 Z, 13 START/PAUSE, 14 cruz, 15 cruz ←→,
  16 cruz ↑↓, 17 stick, 18 C, 19 Z, 20 L, 21 R, 22 START/PAUSE.
- **El atlas de PS2 sigue en el disco:** `env_common.pack` `0xA2EE0` (128 × 128 C8) con sus 26 SURF
  `0x400A271C`–`0x400A2E24` (L L1 L2 R R1 R2 △ ○ □ ✕ SELECT START L3 R3, cruces, stick, «R1», «+»); devolver
  `fn_8001D980(0x1F, id_PS2)` dibuja el icono de PS2 sin cambiar nada más.
- **SURF propios:** `fn_8001D980` resuelve el id con `0x8000BBFC`, que deja pasar un puntero (solo traduce ids
  `0x4…`/`0x6…`), y vuelve a resolver los campos `+0x08`, `+0x18`, `+0x1C` y cada textura (los punteros pasan), así
  que acepta la dirección de un SURF nuestro en lugar del id. Cuadro del SURF (`+0x18`): `+4` x0, `+6` y0, `+8` x1,
  `+0xA` y1 en unidades de pantalla (0, 0, ancho, 25), `+0xC`..`+0x12` u0 v0 u1 v1 en téxeles de la textura, `+0x18`
  índice de textura del juego `+0x1C`. Las celdas del atlas PS2 miden 20 × 25 (botones redondos), 28 × 25
  (hombros y gatillos), 36/33 × 25 (SELECT/START con su palabra), 19 × 25 (sticks), 22 × 25 («R1») y 11 × 25 («+»);
  la de GC START/PAUSE mide 72.
- **Comprobado en el PC** (capturas en `local/analysis/button-prompts/implementacion.md`): con el nativo, la barra del
  menú principal, MY DATA y PORT SETTINGS muestran ✕ ○ cruz START △ (PS2 del disco) o A B cruz MENU Y (SURF propios
  RGB5A3 en MEM2); los iconos L/R de las pestañas de la escena OPTIONS (`0x12D`) también salen de este elector (pasan
  a L2/R2 o LT/RT). Con Wii, la misma barra vuelve a los iconos de GameCube en cuanto la pantalla se rehace. El
  rótulo de la barra se coloca tras el ancho del icono: START (33) en lugar de START/PAUSE (72) acerca «HELP».
- **Fuera del elector** (siguen con el arte del juego): los dibujos de mandos del menú principal (`env_mainmenu`
  `0x12140`), Controller Setup (`env_controller`), las tablas propias de Success (`ScsButton.pack`), los glifos Ⓐ Ⓑ de
  las fuentes en textos corridos y los avisos de pantallas concretas (`env_game_remopawa`, `W_defense_shift_gc`).
- **Recuadros de corredores (18 de diciembre de 2026):** el botón que tira a cada base, en el recuadro del corredor,
  tampoco pasa por el elector. `fn_1_934EC` (`0x80608B40`) arma el HUD del partido y, para la base i (primera,
  segunda, tercera), pone el icono con `fn_8001DFB8(nodo, 0x1F, lbl_1_data_9A08[0xC8 + tipo × 0xC + i × 4])`,
  tipo = `fn_1_7EE24(0)` (el del canal 0). `lbl_1_data_9A08` está en `0x80D42A88`; la fila de GameCube (tipo 3,
  `0x80D42B74`) lleva X, Y, B (`0x400A84C0`, `0x400A8478`, `0x400A8430`). El nativo `MLB_MatchHud_80608B40`
  (`button_icons.cpp`, parche `wiicompiled-port-controls`) pone en esa fila los iconos del mando (SURF de PS2 o los
  propios de Xbox) mientras corre la función y deja los del juego al terminar; B y X van por posición como en el
  partido. En un partido real esa función no dibuja los recuadros de corredor (19 de diciembre, registro del juego
  sin su línea).
- **Recuadros de corredor al lanzar (19 de diciembre de 2026):** los pone `fn_1_B9BFC` (`0x8062F250`, llamada por
  puntero). Para cada base, `{pack, id} = tabla + tipo × 0xF0 + base × 0x50 + (fn_1_79B98(canal) ? 0x20 : 0x10)`,
  con `tabla` = `lbl_1_data_FCE0` (`0x80D48D60`) o `lbl_1_data_F920` (`0x80D489A0`) según una marca del partido y
  `tipo` = `fn_1_7EE24` del canal que defiende (el mismo cálculo que FIELDING SHIFT). La fila de GameCube usa sus
  propios botones redondos grandes: X, Y, B = `0x400A8748`, `0x400A8790`, `0x400A87D8` (variante `+0x20`:
  `0x400A8820`, `0x400A8868`, `0x400A88B0`). El nativo `MLB_RunnerBoxes_8062F250` pone ahí `{0x1F, icono del mando}`
  mientras corre la función.
  Los mismos recuadros salen al batear, y la función sigue preguntando por el canal que defiende (23 de diciembre de
  2026): contra la CPU ese canal no tiene mando, así que el nativo usa los iconos del jugador que sí tiene uno.

### Botones en el partido (25 de diciembre de 2026)

Del código decompilado (`0x80CA3C1C`, `0x80962EBC` al 100 %) y del ensamblador de `0x80CBDF88`, `0x80885074` y `0x8088540C`; botones del mando de GameCube:

- **Defensa, tiro a la base** (`0x8088540C`, `campo+0x294`): X 1.ª, Y 2.ª, B 3.ª, A home. Con `common+0x6C1` activo, A más una dirección.
- **Pickoff** (`0x80CBDF88` arma las señales `big+0x377F8`: `0x100` / `0x200` / `0x400` = 1.ª / 2.ª / 3.ª; `0x807D5EBC` elige la base si hay corredor): X, Y y B. En el otro ajuste del lanzador, B más una dirección.
- **Corredores con la bola en juego** (`0x80885074` → `campo+0x288`): Y todos avanzan (`0x80962EBC`), X todos vuelven (`0x80962F90`), B más una dirección avanza uno, A más una dirección vuelve uno.

### Bases por posición y dibujos de mando (15 de diciembre de 2026)

- **Botones frontales y bases.** En el partido el juego lee los botones de GameCube por su sitio: X (derecha) tira a
  primera, B (izquierda) a tercera, Y (arriba) a segunda. Los mandos modernos de aurora llevan B en el botón este y X
  en el oeste (Círculo = B, Cuadrado = X), así que con un mando de PlayStation primera y tercera salían cambiadas.
  El runtime cambia B y X en `PADRead` solo en la escena del partido (gestor de escenas `[0x81033268]`, vtable
  `0x80D4EB88`, escena actual en `+0x408` = 409, 411, 412, 413 o 415 según el modo; hasta la v0.2.0 solo 409) y solo con la asignación de B y X por defecto; en los menús Círculo
  sigue siendo B (volver). Las pantallas de cambios (DEFENSIVE, etc.) son otra escena: usan la disposición de menús.
- **Panel FIELDING SHIFT.** `fn_1_96F60` (`0x8060C5B4`) arma el panel de ayuda del cambio defensivo al cargar el
  partido: canal del que defiende = `(sides[3] ^ sides[2]) ^ 1`, con `sides = *0x8103D118` (`lbl_1_bss_12058`), y
  según `fn_1_7EE24(canal)` carga en el nodo `+0xF0` con `fn_8001DFB8(nodo, 0x78, SURF)` uno de tres dibujos enteros
  de `env_game.pack` (tabla `lbl_1_data_9CD0 + 0x20`): tipo 3 `0x4006B4A4` (GameCube: Y X B A y una píldora Z), tipo 2
  `0x4006B438` (Classic), otro `0x4006B3CC` (Wii Remote). Los tres son 256 × 299 en una textura C8 256 × 512. El de
  Classic tiene los cuatro botones en rombo con el par de jardines arriba y a la derecha y el de cuadro a la izquierda
  y abajo, igual que Y, X / B, A del de GameCube; su botón «−» está donde el de GameCube tiene Z.
- **Paneles de mando de `env_controller.pack` (`0x12D`).** `fn_1_2B3758` (`0x80828DAC`) arma un panel de mando (objeto
  de `0x1250` bytes: `+0xDC` jugador, `+0xEC` tipo de mando, `+0x1E4` su juego de sprites); lo usan el aviso «mando
  detectado» y la pantalla CONTROLLER del menú de pausa. Para el tipo 3 añade el SURF `0x40000C6C` (mando de
  GameCube, 126 × 105, textura `0x1960`); tipo 2 `0x400E7DB4` (Classic); si no, seis piezas del Wii Remote. Lo añade
  con `fn_80008DC4(juego, 0x12D, SURF)`, que lo resuelve con `fn_8001D980`, y `fn_80009708` arma el dibujo en ese
  momento: cambiar el SURF solo mientras corre la función basta (comprobado). El DualShock 2 del PS2 sigue en la textura
  `0x21BC0` del mismo pack, téxeles 0..132 × 0..99, con la paleta del SURF `0x4005405C`. El aviso se crea en tres
  copias por jugador (`fn_1_2B22FC`) que `fn_1_2B3204` muestra según `fn_8003E434` (extensión del Wii Remote: 1, 2,
  3) y `fn_8003E4D8` (mando de GameCube conectado).
- **Píldora Z de la ficha de jugador** (`env_ability_block.pack`, `0x134`): cinco piezas por variante (`p1/p2/p3/y1/
  y2/y3_select_CG_Z_button_01/02/03/02000/04`, p. ej. `0x40001580`…`0x400016A0`, textura `0x17E0`, la Z en `67..93 ×
  93..112`), referidas por el diseño del propio pack (lista en `0x16D0`), no por código. La pantalla CONTROLLER tiene
  otra (SURF `etc_mini_R`/Z de `env_controller`).
- **Estructuras** (comprobado en memoria): un SURF lleva en `+0x1C` `{n, →lista de texturas}` y en `+0x20` `{m, →lista
  de paletas}`, contiguos; la cabecera de paleta es `{u16 colores, …, +8 →datos RGB5A3}`; la de textura `{u16 alto,
  u16 ancho, u32 formato, +8 →téxeles}`; el cuadro del SURF tiene el tamaño en unidades en `+0x08/+0x0A` y el uv en
  téxeles en `+0x0C..+0x12`.

Fuentes: `wiicompiled-mlb-pad-stick-range.patch`, `config/wiicompiled/rl8e54-data.csv`, `docs/wiicompiled-feasibility.md`.

## 12. Partidas guardadas, NAND, SYSCONF y ES

- **Título:** `00010000/524c3845` (título de disco). La partida es `title/00010000/524c3845/data/pm3usma.dat`.
- **IOS:** el TMD del disco pide IOS33 (`tmd.bin` `+0x184` = `0x0000000100000021`). El juego imprime la versión en su `OSReport` de arranque («Firmware: 33.14.24»).
- **Cabecera del disco en memoria baja:** `0x80000000` = `RL8E`, `0x80000004` = `0x35340001` (editor «54», disco 0, versión 1). El runtime escribía el editor «01» y el disco 1 de Mario Kart Wii, y usaba «RMCP» como código de respaldo; desde el parche `wiicompiled-mlb-disc-identity` usa los de MLB.
- MLB Life, Season y League escriben partida.
- **NAND:** el juego usa las bibliotecas NAND/ISFS del SDK sobre IOS.
  - `NANDInit` `0x800D0640`, `libState` `0x8031B778`.
  - El directorio propio (`0x802D3AE0`) lo pide a `ESP_GetDataDir` (`0x80064044`).
- **Peticiones a ES (`/dev/es`):**
  - ioctlv 22 `ES_GetConsumption`: un título de disco no tiene entradas.
  - ioctlv 29 `ES_GetTitleDir`: `"/title/%08x/%08x/data"`.
  - ioctlv 27 `ES_DIGetTicketView`: `0xD8` bytes. `+0x0C` ID de consola, `+0x10`/`+0x14` ID de título, `+0x18` máscara de acceso `0xFFFF`.
- **SYSCONF:** sección 2.
- **Partida del modo Temporada** (`pm3usse<hueco>.dat`): formato, sitio libre, carga y guardado en [Modo Temporada › Partida guardada de Temporada](#partida-guardada-de-temporada).
Fuentes de la sección: `wiicompiled-mlb-nand-es.patch`, `hle/mlb/sc_check_status.cpp`, `docs/mods.md`.

## 13. Bibliotecas y funciones identificadas

**Fechas de compilación de los módulos del SDK** (etiquetas en el binario):

| Módulos | Fecha |
|---|---|
| THP, EXI, SI, DVD, VI, AI, AX, DSP, SC, ENC, KPAD | 8 ago 2007 |
| RFL | 5 sep 2007 |
| PAD | 3 oct 2007 |
| GX, NAND | 11 dic 2007 |
| OS | 30 ene 2008 |
| HBM (menú HOME) | 7 feb 2008 |

- **Compilador:** Metrowerks CodeWarrior (hay identificadores de su runtime y de MetroTRK); la versión exacta no está identificada.
- **Bibliotecas presentes:**
  - JSystem de Nintendo: J3D, J2D, JAudio2/JAS, JStudio, JMessage, JGadget
  - menú HOME (`homebutton::*` desde `0x80064248`, `nw4hbm`)
  - pila Bluetooth de Broadcom
  - MetroTRK
  - SDK RVL
- **Ausentes:** no hay NHTTP, DWC/GameSpy ni sockets (no se encontraron sus cadenas), ni reverb AXFX.
- **Cómo se nombraron las 1.794 funciones** (`config/wiicompiled/rl8e54-functions.map`, formato `<dirección> <nombre>`):
  1. Firmas de la base de Dolphin (`totaldb.dsy`), aceptando solo coincidencias únicas: 1.375 funciones, entre ellas `gx.a` 108, `os.a` 105 y `dvd.a` 63.
  2. Alineación del orden de enlace con el mapa de Mario Kart Wii entre anclas comunes: 118 más (≈97 % de precisión en pruebas de ocultación).
  3. Nombres de dtk.
- **Equivalencias con Mario Kart Wii** (útiles para portar código o ganchos de MKW): `InsertAlarm` `0x8009B448`, `OSSaveContext` `0x8009CCD8`, `__OSThreadInit` `0x800A3C0C`, `__OSTimeToSystemTime` `0x800A53A4`, `OSLoadContext` `0x8009CD58`. `config/wiicompiled/rl8e54-data.csv` traduce 65 direcciones de datos de MKW a MLB, cada una con la instrucción que lo demuestra.
- **Sin dirección todavía:** `VIInit`/`VIConfigure`, `PADInit`, `OSInitAudioSystem`, `__OSInterruptInit`, `OSGetCurrentThread` y algunas más. Algunas pueden no existir porque el enlazador las eliminó.

## 14. Peculiaridades del juego que importan al portarlo

| Peculiaridad | Consecuencia |
|---|---|
| El sonido mide el tiempo en vueltas de 5 ms | Si el temporizador se retrasa, el comentarista se corta y suenan chasquidos (sección 4) |
| El hilo principal no cede durante cálculos largos ni en "NOW LOADING" | Con hilos cooperativos, los demás se quedan sin turno; hacen falta puntos de cambio |
| El montón ocupa toda la arena casi al byte | El tope de la arena tiene que ser `0x817FFD40`, y el BSS del REL tiene que quedar en `0x8102B0C0` |
| El juego borra el código de juego de la memoria baja | No sirve para saber qué juego corre después del arranque |
| Copia 512×480 sobre una textura de 512×512 | Una copia parcial es válida; el emulador no debe rechazarla |
| Tablas de saltos sin comparación previa | Un traductor estático debe reconocer el índice acotado con `rlwinm` |
| Getters dentro de otras funciones, llamados por vtable (`0x80664C20`-`0x80664C38`) | Hay que añadirlos al mapa de funciones o el salto indirecto falla |
| Stick de GC dividido entre 88/64 | Un mando moderno necesita escalar el recorrido |
| `OSInit` espera al SYSCONF y `RFLWaitAsync` gira en bucle | Los callbacks de IOS deben llegar mientras el juego espera |
| El bucle de fotograma solo espera a VI si va adelantado | Por debajo de 60 FPS el hilo principal no se bloquea y los hilos de menos prioridad, como el cargador, se quedan sin turno (sección 3) |
| `__AXOutInitDSP` espera al DSP en un bucle vacío | El HLE del DSP tiene que llamar al callback de inicio de la tarea; en x86 el compilador borraba el bucle y escondía que faltaba (sección 3) |

## 15. Cómo seguir investigando

- **Mapa de funciones:** `config/wiicompiled/rl8e54-functions.map`. Añadir un nombre al mapa lo lleva al código traducido la próxima vez que se traduce.
- **Datos del SDK de MKW a MLB:** `config/wiicompiled/rl8e54-data.csv`, con la prueba de cada fila.
- **Herramientas** (`docs/reverse-engineering-tools.md`):
  - `tools/identify_sdk_functions.py`
  - `tools/align_sdk_by_anchors.py`
  - `tools/function_data_refs.py`
  - `tools/projectbin.py` (lee y reconstruye `project.bin`)
  - `tools/packwii.py` (exporta e importa las texturas de un `.pack`)
  - `tools/stadium_re.py` (comprueba los estadios: modelos `PJ7M` y tabla `tbl`) y el complemento de Blender `tools/blender/powerpros_stadium`
  - `tools/roster/` (convierte rosters)
- **Puntos de vigilancia en el juego recompilado:** `WIICOMPILED_DEBUG_WATCH=<dirección>` informa de cada escritura en esa dirección, con la pila de llamadas. Así se encontró el reloj de las frases.
- **Diagnóstico de audio:** `WIICOMPILED_AUDIO_DUMP=<archivo>` guarda la mezcla final para medir chasquidos.
- **Pendiente de investigar:**
  - objetos de los `.pack` aparte de las texturas y los estadios: modelos de jugadores, capas `SURF`/`SURG` y movimientos
  - lo pendiente de los estadios (flags de colocación, árboles de planos, efecto de cada superficie)
  - texto de los `.dat` `PCD`/`TCD`/`SID`
  - estructura de los equipos y las alineaciones más allá de lo mapeado
  - lógica de MLB Life
  - los ~450 candidatos de getters en mitad de funciones
  - nombres de las funciones del REL (43.088 sin nombre)

Al añadir algo a este documento, indica de dónde sale (desensamblado, ejecución u observación) y la versión `RL8E54`.

## 16. Ráfagas GX del traductor (RL8E54, auditoría 2026-10-29)

El árbol generado actual contiene 51 llamadas a `GX_HLE_FIFO_WriteBurst` en 33
funciones. La inspección de la construcción de sus buffers identifica cinco
sitios BP puros: `0x800C7114` (2 registros), `0x800C7DC0` (3) y tres caminos de
`0x800C745C` (16 cada uno). Un tamaño múltiplo de cinco no basta para reconocer
BP: otros sitios contienen atributos de draw. Es evidencia estática, sin conteo
de ejecución por frame. Q75 intentó agrupar paquetes `0x61`, pero se retiró:
el dispatch Switch selecciona nativos HLE para esos tres targets, antes de sus
cuerpos generados. En 17 intervalos completos de la prueba Q76 hubo cero
candidatos y cero bloques BP enviados. Fuentes: `native_cpu_calls.inc`,
`abi_bridge.h`, `hle_stubs.h` y la captura privada Q76.

La auditoría del runtime encontró stores RAM ordinarios que no notifican el epoch
de `GxGuestWrite`; DCFlush/DMA no cubren por sí solos todos los escritores. Ese
epoch no demuestra que una lista guest permanezca inmutable mientras otro hilo
la lee. Fuentes: `runtime/include/memory_access.h`, `memory.cpp`,
`gx_guest_write.h` y `gx_dl.cpp` del árbol Switch fijado; informe privado
`local/tmp/cpu/GX-Q74-guest-epoch.md`.

## 17. Presets de materiales y descriptores GX (RL8E54, HLE1, 2026-10-29)

Fuentes: lectura del código traducido `800452E4`, `80044B7C`, `80053464` y
del runtime/Aurora fijados; pruebas diferenciales de host privadas en
`local/tmp/cpu/HLE1-test/`. Esto describe efectos observados en código y pruebas,
no una validación de imagen en GPU.

El preset texturado de `800452E4` aplica `GXSetTevOp(GX_MODULATE)` a una etapa
y configura otra con setters de entradas/operaciones. En Aurora, `GXSetTevOp`
emite cuatro registros BP en orden color/alpha/color/alpha. Cuando los registros
vivos `tevc` y `teva` ya coinciden con el resultado del mismo preset, cada valor
intermedio coincide con el final. Es posible reutilizar ese resultado y juntar
las cuatro escrituras conservando exactamente sus bytes y `bpSent=1`. El último
argumento por sí solo no demuestra equivalencia: otra llamada puede modificar
esos registros. La grabación de listas conserva la ruta anterior para respetar
sus escrituras parciales al desbordar. Los canales combinados `COLOR0A0/1A1`
emiten dos controles XF iguales; se puede calcular el control una vez y conservar
ambas escrituras y `bpSent=0`.

La decodificación guest de `GXTexObj` depende solo de sus 32 bytes. El word de
usuario en `+16` se puede separar de la clave del descriptor y devolver su valor
actual; sigue siendo cero en metadatos inválidos. La caché de HLE1 compara el
descriptor completo restante, sin usar generaciones para demostrar su igualdad.
Solo toma snapshots directos en páginas RAM completamente escribibles; los
cruces de página y las demás rutas conservan los accesos escalares originales.
No reutiliza texeles, objetos host ni resultados de carga: P19/G7, los flags de
upload y las invalidaciones por DCFlush/DMA siguen decidiendo esas operaciones.

La identidad TLUT de Aurora depende de puntero de datos, formato y número de
entradas; su versión cambia con el digest. A3 permite evitar el digest mientras
coincida una generación rastreable. La primera versión de HLE1 recordaba por
valor la última respuesta; la revisión retiene 128 identidades para soportar
paletas alternantes bajo el mismo contrato. No guarda punteros a elementos del mapa Abseil, que
puede moverlos al crecer. Al alcanzar 4096 identidades, la ruta anterior vacía el
mapa incluso si la siguiente clave ya existía: ese caso debe invalidar también
el atajo. Las llamadas por la ruta sin A3 invalidan el memo, pues pueden cambiar
versiones sin notificación de generación. `GXInitTlutObj`, el registro de
reemplazos y `GXLoadTlut` siguen ejecutándose.

La revisión captura también las sombras de descriptor mediante lectura directa
de 32 bytes en páginas RAM planas, devolviendo los mismos cuatro words
big-endian. El hash de la caché de decodificación mezcla la dirección antes del
desplazamiento que selecciona la cubeta; la primera fórmula descartaba sus bits
antes de que pudieran influir en esa selección. Evidencia: lectura de las fases
69/72 y diferenciales host; mediciones iniciales y límites en
[el informe HLE1](hle-model-round1.md).

Corrección del mapa P21, confirmada por P23: el contador de texcoords que
incrementa `80044B7C` está en `gfx+8592`; `80044B54` lo reinicia y
`GXSetNumTexGens` recibe los ocho bits bajos. `800613BC` también limpia
`gfx+8588`. En `80053464`, `gfx+8283 != 0` selecciona filtros lineales; si es
cero selecciona nearest. El campo de precarga `slot+124` se solapa con el `+4`
del siguiente slot; el código solo consulta su signo.

## 18. FIFO de geometría y listas cacheadas (RL8E54, 2026-10-29)

Fuentes: `gx_fifo.cpp`, `gx_stream_common.h`, `gx_dl.cpp` y el código traducido
de los quads/matrices descritos en P21; diferenciales host en
`local/tmp/cpu/GX-batch2-test/`. F32 se convierte mediante copia de bits sin
escalado por `frac`. El parser consume componentes antes de `SubmitAttribute`,
dejando el último word en el scratch del ring; al terminar un vértice actualiza
los flags antes de llamar a `GXEnd`. Un atajo debe conservar también esos
estados observables en los puntos de llamada, no solo los valores finales.

En XF, el parser no despacha hasta tener `5 + 4*(countWords+1)` bytes. La
última palabra debe conservar el orden `GXCallDisplayList`, `GXMarkFrameWork`
y consumo. Los registros de scan de listas simples ya contienen los límites
de índices y formatos requeridos para preparar arrays. Se pueden consultar
directamente en el recorrido síncrono sin CP/flatten; el worker HLE mantiene
el recorrido con copias por sus callbacks de espera. Véase [GX batch2](gx-batch2.md).

## 19. Preparación de arrays y filas VAT (RL8E54, 2026-10-29)

Fuentes: `gx_dl.cpp`, `gx_stream_common.h`, `memory_access.h` y el llenado de
tablas en `memory.cpp`. Un bias coarse writable distinto de cero prueba una
página RAM completa sin código ejecutable. Si el span cabe dentro de ella,
el puntero `(bias-1)+base` coincide con el obtenido por Contains/GetPointer.
Se debe consultar el bias actual y conservar la ruta general fuera de ese
caso, especialmente para cruces y páginas parciales. Los arrays XF y de
vértices conservan sus cálculos distintos de span y sus reglas de stride.

La generación global de estado de vértices cambia también al modificar solo
VCD. Las filas VAT pueden seguir iguales. El mirror G6/A3 ya registra hash y
validez por fila: solo una fila válida con hash HLE limpio e idéntico permite
evitar sus comparaciones sin cambiar las publicaciones. Una fila parcialmente
publicada invalida ese bit aunque conserve un hash antiguo. Evidencia local y
límites en [preparación GX](gx-preparation.md); sin nueva medición de consola.

### Compresión de memoria de render targets (P30, 2026-10-29)

`dk_objects.cpp` permite compresión hardware directamente en los render targets
de color y profundidad, sin interruptores de entorno. No cambia sus formatos,
resolución, shaders ni regiones dibujadas. El objetivo es reducir tráfico de
memoria del EFB compartido entre las ~60 pasadas de la toma inicial.
En la dependencia deko3d fijada, `dkImageLayoutInitialize` selecciona el tipo de
memoria y redondea tamaño/alineación a páginas grandes; el allocator existente
respeta ambos, y `dkImageInitialize` configura el mapeo correspondiente.
La compresión es de almacenamiento, sin cuantización adicional de los texels.
Dos corridas limpias en portátil, con igual configuración y equipos/estadio
confirmados por el usuario: en las ventanas pesadas, GPU p50/p95/p99 pasó de
17,0/21,0/21,25 ms (control) a 16,0/20,0/20,0 ms (compresión). Presents/s:
52,6 → 53,0; tarde: 592/1579 → 541/1591. Es un indicio de ~1 ms menos GPU,
no una comparación de frames idénticos: las ventanas mezclan escenas y tienen
distinta cantidad de pasadas; los relojes no quedaron registrados. El usuario
no vio diferencias gráficas. No se hizo comparación píxel a píxel ni se
demostraron 60 fps sostenidos. Logs privados: `nxlink-P30-before-compression-20261029-230826.log`
y `nxlink-P30-compression-20261029-225915.log`; detalle en `docs/traspaso.md`.

### Conversión alfa y entrada FIFO XF (P31–P32, 2026-10-29)

P31 reutiliza `tev_byte_f32` para cuantizar la comparación alfa de los shaders
GX de deko3d, en lugar de otra secuencia `round` + conversión flotante/entero.
Conserva el clamp y el byte resultante; cambia la semilla `kTevFastSeed` para
que los módulos antiguos no oculten el cambio. El test host extrae la función
real de reescritura y comprueba todos los 1.065.353.217 floats positivos entre
0 y 1, los límites del clamp, el fallback y la idempotencia. La sonda combinada
P32 en consola, sin diagnósticos adicionales, no demuestra mejora frente a P30:
la ventana pesada dio 52,9 fps y GPU p95 20,75 ms. En dos ventanas de juego dio
59,7/59,2 fps y GPU p95 14,25/14,50 ms. Sin shaders fallidos ni omitidos; faltan
control emparejado y comparación de imagen. Log y límites en `docs/traspaso.md`.

P32 responde a `HleFifoWriteGeneral` (~2–4% de muestras tardías en P29): el
atajo existente que añade una palabra de una matriz XF incompleta estaba
dentro del parser grande y pagaba su entrada/salida por cada palabra. Ahora
se ejecuta en `HleFifoWrite`, antes de entrar en ese parser. La última palabra,
las listas en grabación, escrituras cortas y casos rechazados conservan el
parser anterior. Folds en fases 75/82 y registro de fase 83; solo cambia el
parche Switch. Pasaron 4.875.000 operaciones diferenciales y 3.000 casos de
alias, con FIFO/VTXF32 activos y apagados, más la regresión que comprueba que
las palabras intermedias no entran en el parser general. P11 confirmó runtime
y Aurora idénticos al árbol reproducido. No hay interruptores ni instrumentación
nuevos; no se atribuye aún una mejora de fps o ms de CPU.

### Cambios parciales de vértices por planes (P33–P34, 2026-10-30)

Los planes de P28 aceleraban publicaciones ya forzadas o sin cambios, pero
volvían a `GXSetVtxAttrFmtRun`/`GXSetVtxDescRun` cuando cambiaba una sola entrada.
P33/P34 encuentran la primera entrada que cambia el estado, encolan únicamente
el prefijo de comprobaciones anterior y aplican la cola forzada con máscaras
precalculadas. Conservan la secuencia lógica de probes, contadores, dirty bits
y los efectos intermedios NRM/NBT, incluso cuando el valor final coincide.
Entradas inseguras y modos ajenos a A3 conservan el fallback. Folds en fase 82,
registrados como fases 84/85; sin interruptores ni instrumentación nuevos.

En host, con FIFO simulado y llamadas emparejadas, VAT parcial pasó de 72–86 a
21–45 ns/llamada y VCD parcial de 38–64 a 15–22; los casos sin cambios/forzados
quedaron casi iguales. No son tiempos de Switch ni ahorro por frame.
Pasaron 160.121 publicaciones diferenciales, 24.064 casos dirigidos de
máscaras/normales/flags y seis controles negativos; P11 confirmó los árboles.
La sonda P34 en consola, sin diagnósticos adicionales y con caché caliente,
dio 53,3 fps en la toma pesada (GPU p50/p95/p99 13,25/20,75/21,00 ms;
584/1600 frames tarde, 581 con GPU >16 ms). Cinco ventanas de juego dieron
58,8–59,6 fps y 457/8896 frames tarde, 25 con GPU >16 ms. Sin shaders
fallidos/omitidos ni mensajes deko3d. No demuestra una mejora causal de fps o
tiempo de CPU: faltan control emparejado y replay. La captura terminó
normalmente; P34 queda instalada. Tabla y límites en `docs/traspaso.md`.

### Colores de vértice fuera del parser general (P36, 2026-10-30)

El FIFO inmediato ya aceleraba atributos float, pero los colores seguían
entrando en `HleFifoWriteGeneral` por cada escritura. P36 usa el mismo decoder
de color y la misma finalización de atributo desde un enrutador separado; el
cuerpo anterior queda en `HleFifoWriteGeneralSlow`. Así evita aumentar la pila
de la entrada de floats. Admite
palabras completas y fragmentos de uno/dos bytes que no cruzan el final del
color; mantiene scratch, offset y estado observado por cada callback. Cruces,
falta de espacio, grabación y casos rechazados conservan el parser general.
No añade estado, contadores, logs ni interruptores.

Pasaron 4.875.000 operaciones diferenciales, 3.000 alias y 168.237 estados
dirigidos entre tres configuraciones. La regresión detecta el paso por el
parser grande en P34 y pasa con P36; tres mutantes de alfa, finalización y
grabación fueron detectados. En host con Aurora simulada, la mediana pasó de
123,731 a 106,604 ns/color empaquetado y de 135,610 a 115,934 ns/color enviado
byte a byte. Son tiempos de la rutina en PC, no ms/frame ni fps de Switch.
P11 y el build Horizon pasaron; el ensamblado final conserva la entrada de
32 bytes de pila para floats. P36 todavía no se ha enviado a consola.

**Batazo y pelota:** se revisó la aplicación de la cámara de jugada
(`0x808F1C5C` → `0x80C779D4`, retorno `0x808F1CD8`). Esto no identifica la
física de la pelota. Los perfiles Q anteriores contienen preparación de
modelos y FIFO, pero muestrean después de 17 ms: no permiten descartar física
ejecutada antes en el mismo frame. Las ventanas mixtas no tienen marcas de
contacto/vuelo. Sigue sin atribuirse cuánto aporta la pelota frente a defensa,
cámara y dibujo; no se cambian trayectorias, colisiones ni simulación.

## 20. Opciones gráficas ligeras (GFXOPT, fase 1, 2026-10-30)

`RL8E54`; análisis estático (asm de dtk y traducción). REA no abre PowerPC. Perfil: `nxlink-MLBPowerPros2008-20261029-223358.log` con `elf-syms-P29.txt`; scripts en `local/tmp/cpu/GFXOPT/`.

- **Coste por dibujo (medido, correlación):** en 9 tramos de 30 s de partido, de 165 a 425 llamadas a display list por fotograma frente a 6,4–14,4 ms de hilo principal: 28,7 µs por llamada (juego 12,3, GX 13,7, resto 2,8). Es el coste total por malla dibujada, no solo el del dibujo.
- **Sombras de los jugadores:** son sombras proyectadas de verdad.
  - El personaje (constructor `0x806D83F0`, vtable `0x80D5EFF8`) tiene el cuerpo en `+0x3E0` (`0x806E2704`), 13 piezas en `+0x550`..`+0x13D0`, una sombra redonda en `+0x14F0` y tres proyectores de sombra en `+0x1600`, `+0x17D0` y `+0x19A0` (clase `0x80146308`, constructor `0x8000EC70`).
  - El proyector guarda la dirección de la luz en `+0x150` (por defecto (0, −1, 0)) y la matriz de aplanado en `+0x194`, con filas (1, −Lx/Ly, 0, 0), (0, 0, 0, 0) y (0, −Lz/Ly, 1, 0). Sigue el esqueleto del modelo de `+0x160`. Dibuja con `0x8000F400` y carga las matrices con `0x8000F574` → `0x80046198`.
- **Modo de sombra:** `0x806DA22C(personaje, modo)` desengancha las cuatro sombras y guarda el modo en `+0x3A8`: 0 sin sombra; 1 sombra redonda (`PWM_mdl_main_Common.pack` `+0x38`, 4 triángulos); 2 y 3 sombra proyectada del cuerpo (`+0x4E8`, 690 triángulos, con esqueleto) y de dos objetos (`+0x52D4`/`+0x6514` o `+0x5BF4`/`+0x6ED4`, de 72 a 80 triángulos); el 3 activa el bit 7 de `+0x148` (`0x8000EB54`). Solo leen `+0x3A8` `0x806DA4E8` (visibilidad) y `0x806DAF80` (colocación de las sombras). Ningún llamador usa el valor devuelto.
- **Las 28 pasadas pequeñas por jugador no son sombras:** `0x806CE608` (objeto en cuerpo `+0x148`) compone en 2D las texturas de cada personaje con `0x806CC2EC`/`0x806CC9DC` y las copia a 128 × 128 (RGBA8 y luego RGB565).
- **Por qué no se veía el público de los estadios propios** (14 de noviembre de 2026): en el visor y en el benchmark la escena está en **nivel 0**, que oculta el público tumbado (`0x16`) y deja el vertical (`0x17`); en Coors Field igual (tabla de visibilidad `+0x6B8`: sus `0x17` a 1, sus `0x16` a 0). Todas las pruebas usaban público tumbado. Con público vertical, las gradas del Marlins (OOTP) muestran a la gente del juego **animada** desde la vista del bateador (diferencia entre dos capturas a 4 s: 4,76 en las gradas, 0,0 en una zona de control). Sin piezas de público, `escena + 0x6B0` es 0 y el nivel es 2; con ellas, `+0x6B0` apunta a un objeto y el nivel es 0. Descartado como causa (variantes en el visor): caras dobles, tamaño de la pieza, número de vértices, repeticiones de textura, tiras frente a triángulos sueltos. **Efecto secundario sin resolver:** con la pieza de público, parte del suelo del cuadro del Marlins se dibuja con otra textura (se ve el cielo), aunque su entrada de visibilidad sigue a 1; con el campo generado no pasa. Sospecha: choque con las texturas precargadas en TMEM que el público usa cada fotograma. **Descartado por ahora** (decisión del usuario): los parques OOTP siguen con la imagen fija de la gente del juego.
- **Público:** `0x80C5DA4C(escena, nivel)` no depende de la asistencia.
  - El nivel queda en `+0x7B8` y es 2 si escena `+0x6B0` vale 0. Nivel 0: oculta los tipos `0x14`/`0x16` (F); nivel 1: oculta `0x13`/`0x17` (S); nivel 2: oculta todo el público; 3 o más: lo muestra todo.
  - Con `config+0xD == 3` (`0x8080B548`), `0x80C5EC94` pone el nivel 2: estadio vacío.
  - Cada fotograma, `0x80C60A94` decide cada colocación: árbol A (`0x80C86068`), tabla `+0x6B8` y esfera en el frustum (`0x80CCB2F4`), y lo aplica con el virtual `+0x10` del nodo (`+0x5F0`). Otras funciones escriben entradas fijas de la tabla (`0x80C5D520`, `0x80C60D2C`, `0x80C782D8`…).
  - En los 40 estadios con tabla: de 28 a 45 mallas de público por estadio (S 469, F 421 y C 246 en total). Las piezas de sombra del estadio (`0x06`) son 68 mallas en total.
- **Efectos:** `game_effect.pack` (registro `0x461`, lo carga `0x80877D98`) contiene 6 modelos de una malla. Clase de efecto `0x80145F08` (`0x8000B040`, reserva `0x8000AD2C`, preparación `0x8000AF28`). Los 21 creadores de efectos (`0x8088FBF8`..`0x80892CB0`) preguntan primero a `0x8088FBC0`, que devuelve 0 si `common+0x22` está activo y `config+0xD != 3`. `common+0x22` es un indicador general del partido (unos 70 lectores). `0x80AA4650` lo borra un momento para forzar `0x80891A50`. `0x80891520` no pregunta.
- **Cámara:** `0x80054BEC(cámara, grados)` fija el campo de visión (`+0x1D8`, focal `+0x1C4`, bit `+0x80 |= 2`). La toma de jugada `0x808F1C5C` lo calcula una vez por toma a partir de `[0x8103E708]+0x6C` y la copia `0x80055300` lo pasa a la cámara principal. Sin determinar: qué toma se usa en los fouls y elevados detrás del receptor.
- **Motor:** `0x80022840` encola nodos por prioridad (`0x8031ABD8`) y `0x80023188` los dibuja (virtual `+0x1C`). Dibujo de modelo genérico: `0x80015C10`; por malla: `0x800614A8` → `0x80061150`. Colores por malla: `0x80061220`, con el indicador `0x8031AFD0` de `0x80060C60`. `0x8001EAE0` dibuja la clase 2D/sprite (`0x80146A88`; ortográfica en `0x80048D74`).
- **Aleatoriedad:** generador LCG `0x41C64E6D` en `0x8001926C`..`0x800195E4` y `0x8012466C`; no se alcanza (llamadas directas, 4 niveles) desde el código de sombras, público ni efectos.

### Sombras del bate y de la pelota (GFXOPT3, 2026-10-30)

- **Bate** (constructor `0x806E4BC0`, vtable `0x80D5F8B0`, `0x654` bytes): modelos en `+0x40`/`+0x150` de `PWM_mdl_main_Common.pack` (`0x6A1`): `pM_bat_R`/`pM_bat_L`, agrietado (`pM_bat_crack_*`) o roto en dos (`pM_breakbat_root_*` y `pM_breakbat_ahead_*`), según el tipo en `+0x284` (0, 2, 1) y el lado en `+0x288`. Tiene sus propios proyectores de sombra (`0x80146308`) en `+0x2A0` (`pM_bat_shadow`, 128 triángulos, o `breakbat_root_shadow`, 110) y `+0x470` (`breakbat_ahead_shadow`, 90).
  - El del bateador va en el personaje `+0x1C20` (subclases `0x806E4248`, `0x806E2938`) o `+0x1C30` (`0x806E5810`); otro en `+0x70` del conjunto de jugadores del partido (`0x80894694`), que `0x80895194` engancha al personaje de la posición 9. Sigue el hueso `0x12` de la mano (`0x806E43A8`, `0x80894BEC`).
- **Interruptor de la sombra del bate:** el byte `+0x640` (1 al construirlo). `0x806E5070(bate, v)` lo guarda y llama a la visibilidad `0x806E4DBC` (hueco `+0x10`, solo por la vtable), que muestra los proyectores solo con `+0x640` activo. El juego lo pone a 0 en `0x806E29F0` y `0x807A1608`. La visibilidad del personaje con objeto (`0x806E45A4`, `0x806E2C64`, `0x806E5AB8`) también lo cambia y luego llama a `0x806DCB24`, que guarda la visibilidad de las sombras en `+0x1BC8`.

- **Tipo de bate del jugador** (3 de diciembre de 2026, análisis estático; punto de partida: códigos AR de PROMAKER95, `0105CEE7 0000000x` y siguientes cada `0xE4`): byte `+0x57` del registro desempaquetado (`0xE4` bytes; lector `0x80582574`). Valores 0–`C`; según esos códigos, 7 metal plateado, 8 metal rojo, 9 metal azul, `A` metal negro, `B` madera rosa, `C` madera de práctica de fildeo (0–6 sin nombre, madera).
  - **Aspecto:** `0x806E4F24(bate, tipo)` guarda el tipo en `+0x28C`, busca la textura en `PWM_mdl_main_Common.pack` (`0x6A1`) por la tabla de 13 posiciones `0x80D5F878` y, para los tipos 7–10, pone en los dos modelos del bate (`+0x644`, `+0x648`, campos `+0x10`/`+0x14`) otro par de materiales (`0x400576A0`/`0x400576C4` en lugar de `0x40058EE0`/`0x40058F04`): el metal tiene material propio. Lo llaman `0x806F0B30` y `0x80C159A8` (vía `0x806C0504`, tabla identidad `0x80D56A88`).
  - **Sonido del golpe:** `0x80C937D4` (al hacer contacto, bateador `[[0x8103D118] + 0x1E000 + ...]`) pone el efecto `8211` (`0x808A04B0`) si el tipo está entre 7 y 10 y el `8210` si no: los bates de metal suenan distinto.
  - **Rotura del bate:** `0x80C94210` (llamada desde `0x80C90DA8`) calcula la probabilidad de romper el bate: `0,001 + 2e-6 × (velocidad − 80)²` (velocidad del lanzamiento), más un término de `0x80776694`, `− 0,0005 × (contacto − …)` (registro `+0x72`) y `+0,005` si la diferencia de `+0x803` entre los equipos es menor que −4. Con el modo `[0x8104E1D8] + 13` == 4 la multiplica por la tabla `0x80D31A2C` / 100 (por tipo: 0, 105, 104, 103, 102, 101, 100, y 0 de 7 en adelante). Para tipos ≥ 7 la probabilidad pasa a 0 salvo que `0x80CBACB4` (modo 11 o `0x80A2FF50`) diga lo contrario: los bates de metal (y los `B`, `C`) no se rompen. `0x807D567C` tira el dado.
  - **Bateo:** ninguna otra lectura del tipo en el motor del partido; no se encontró efecto en contacto, poder ni vuelo de la pelota. Otras lecturas: menús de edición/creación (`0x80820080`, `0x80823CB0`, `0x80589098`, `0x805863A8`), empaquetado (`0x8082B818`) y MLB Life (`0x80A722F0`, `0x80A730A0`, `0x80A8659C`, este último escribe `+0x149` según si el tipo es 6).
  - **Prueba en el juego** (4 de diciembre de 2026, Arrange, escribiendo `+0x57` = 7–10 en los 40 registros de cada equipo desde `0x8105AAC8` y `0x8105CE90` por el canal en vivo): el partido arranca, los bates salen de metal con colores y el golpe suena distinto.
- **Clima del partido:** byte `0x8106D5AD` (código AR de PROMAKER95 `0106D5AD 000000xx`): `0x69` lluvia, `0x61` despejado. Escrito antes de empezar un partido de Arrange, el partido se juega con lluvia (probado el 4 de diciembre de 2026).
- **Sombras de manos y guantes:** son los proyectores `+0x17D0`/`+0x19A0` del personaje (`pM_U_hand_R/L_shadow`, `pM_U_glove_R/L_shadow`), según `+0x60`/`+0x64` (0, 6, 7, `0xB`, `0xD` = mano). El casco no tiene sombra propia.
- **Sombra de la pelota:** no es un proyector, sino un modelo normal (`0x80015940`, dibujo `0x80015C10`) de `model_game.pack` (`0xC`) `+0x3400`: 1 malla, 74 vértices, 144 triángulos, la malla de la pelota aplastada (escala x = z = 0,94, o 1,72 con `config+0xD == 8`; y = 0). La pelota en juego y su sombra las crea `0x808EEE44` con `0x808F0200` (sombra en `[obj+0x98]`, pelota `+0x45E0`). La misma sombra está en `0x80AA5464` (`+0x114`), `0x80895FCC` (`+0x1A50`, escena de inicio del partido) y `0x80823238`. Coste: un dibujo por fotograma (unos 15–29 µs).
- **`0x806DBF20`:** pelota de `PWM_season.pack` (`pM_ball`) con proyector `pM_ball_shadow` en `+0x110`; solo en el modo Temporada (`0x807D05E8`, `0x80C1575C`).
- **Opción `shadows`:** con `off` o `simple`, un nativo de `0x806E4DBC` ejecuta la original con `+0x640` = 0 y lo restaura después; la sombra de la pelota no cambia. Es una dirección nativa nueva: hay que volver a traducir (si no, la tabla de despacho indirecto generada aún tiene la traducción y el runtime no arranca: «Stale generated indirect dispatch winner»).

### Costes visuales por fotograma (GFXOPT4, 2026-10-31)

`RL8E54`; análisis estático y registros existentes (perfil P29, tiempos por pasada de la Switch del 2026-10-27). Scripts en `local/tmp/cpu/GFXOPT4/`.

- **Compositor de texturas del personaje:** el nodo de cuerpo `+0x148` (constructor `0x806CE458`, vtable `0x80D5E960`) cuelga del conjunto de texturas del modelo (clase `0x80016378`, vtable `0x801467D8`). `0x80016654` enlaza las texturas en cada dibujo: llama al virtual `+0xC` de cada nodo (`0x806CE608`) con las tablas `+0x2C`/`+0x30`, después a `0x8005326C` y por último al virtual `+0x10` (`0x806CEBB4`). El tipo está en el nodo `+0x10` y lo pone `0x806CE5F4`: `0x806E27B8` da el 0 al cuerpo y `0x806E2DE8` da del 1 al `0xE` a las piezas de `0x806DA6D8`.
  - Tipo 0: `0x806CC2EC` compone 128×128 RGB565 (uniforme y dorsal, cifras en `+0xA8`/`+0xAC`/`+0xB0`, estilo en `+0xB4`). Tipo 1 (pieza `+0x550`): `0x806CC9DC` compone 64×32. Tipos 7 y 8 (`+0xBF0`/`+0xD10`): `0x806CD0B0` solo apunta al texobj `0x81033AF0`. Los demás tipos solo eligen texturas.
  - **Búferes compartidos:** el objeto único `0x81033468` guarda las tablas de rectángulos (`0x806CDB94`), un contador de referencias en `+0x680`, el búfer de guardado de 64 KiB (`+0x684`), el texobj de 128×128 (`+0x688`, imagen en `+0x6AC`) y el de 64×32 (`+0x6B0`, imagen en `+0x6D4`). Los reserva `0x806CC1B8` y los libera `0x806CC0E4`. Ningún código de la CPU los lee. Como todos los personajes comparten destino, el juego recompone en cada dibujo de cada personaje, en cada fotograma.
  - **Secuencia:** copia la esquina de 128×128 del EFB en RGBA8 con borrado (la Z no se actualiza: no se borra la profundidad); dibuja las partes (base sin mezcla `0x806CD120`, números `0x806CD258`, `0x806CD764`); copia de salida RGB565; `0x806CD8D8` redibuja lo guardado y el contexto se restaura. Quedan cambiados la caché de material (`0x80053174`), la mezcla, la actualización de alfa y el byte `ctx+0x205B`.
  - **Coste:** 4 pasadas por personaje; en la vista de lanzamiento, con 7 personajes, 1,54 ms de GPU en las pasadas de composición más ~0,25 ms de copias (Switch, portátil). En la CPU (P29), 0,17–0,54 ms por fotograma. `0x8004ABA4` solo lo usan el compositor y `0x8004BB54`.
- **Mapa de entorno (reflejos):** el manejador `0x8000C8E0` (vtable `0x80146018`, `0x28` bytes) tiene 2 pasadas: `0x8000DC70` devuelve 2. La pasada actual está en `0x8031AFC0` (`0x80060DD0`/`0x80060DDC`). `0x8000C968` hace el dibujo normal en la pasada 0 (`0x80060B68`); en la pasada 1 llama a `0x8000CD0C`: UV de `0x8000D770` y un segundo dibujo aditivo (mezcla 1, 4, 1).
  - Lo crea `0x806DB730` para la pieza `+0x550` si el personaje `+0x50` vale 0, 3, 4 o `0x10`, para `+0xBF0` si `+0x68 == 0` y para `+0xD10` si `+0x6C == 0` (texturas de `PWM_mdl_main_Common.pack`, `0x6A1`), y `0x806E529C` para el bate. Las demás piezas usan `0x80060ABC`. Coste: de 0 a 0,6 ms por fotograma.
- **Fin de fotograma:** `0x800472B4`/`0x800477F8` llaman a `0x8004BB54`, que copia 512×480 del EFB a `ctx+0x1E80` con borrado y lo redibuja como un quad de 512×512. En la Switch son las pasadas 29 y 30: 0,44 ms de copia y 2,1 ms de pasada, de los que 1,4 ms son un solo quad.
- **Estadio animado:** su código cuesta ~0 ms. Mallas por estadio (media de 40): banderas 6,4, torres de luz 13, lámparas 2,1, pantallas de lámpara 1,8, fuentes 1,9, videomarcador 0,8 y marcador 7.
- **Clase 2D (`0x8001EAE0`):** por sprite guarda el contexto, pone la ortográfica (`0x80048D74`), reinicia la caché de material (`0x80053174`, memset de `0x1E00` bytes), dibuja el quad (`0x8004A0B0`/`0x8004A554`) y restaura el contexto. Coste: 0,3–1,3 ms por fotograma.
- **Colores de luz por malla:** `0x80061220` solo actúa con `0x8031AFD0` activo; lee el ambiente (bytes `+4..+6`) y dos colores de luz (`+8..+B`) y llama a `0x800459DC` y `0x80045BCC`, que comparan con la caché `ctx+0x20C0` (`0x80056328`) antes de llamar a `GXInitLightColor`/`GXLoadLightObjImm`.

## 21. Bola o strike, cuenta y ventana tras el canto (ABS, fase 1, 2026-10-31)

Análisis estático; sin pruebas en consola. `common = *(0x8103D118)`, `big = *(0x81050A68)`. Notas y scripts en `local/tmp/cpu/ABS/`.

- **Cuenta:** `common+0x1A` strikes, `+0x1B` bolas, `+0x1C` outs. `+0x18` es el lado del bateador (0 diestro, 1 zurdo): los ambidiestros lo cambian con los botones 8 y 9 en `0x80869DA4`, y la cámara del bateador invierte x en `0x80CC5C00`. `+0x3B` guarda la jugada de corredores tras el lanzamiento (3/6 wild pitch o passed ball, 5/7 tercer strike no atrapado).
- **Pelota:** la 3D está en `big+0x375E8/EC/F0` (velocidad en `+0x375F4…`) y la integra `0x807D5714`; `0x37644` son los fotogramas hasta el plato. El punto 2D sobre el plano de la zona es `0x37750` (x) / `0x37754` (y), con velocidad en `0x37758/5C` y aceleración en `0x37760/64`; solo se mueve en los últimos `0x3764C` fotogramas, el quiebre. Al llegar al plato, x/y de la pelota 3D se copian a `0x37C40/44`.
- **El canto lo hace `0x80CA9A14`.** Lo llaman la pelota en vuelo `0x80CAEFF4` (cuando z > 14,09), `0x80C9B38C` y `0x807FC3B8`: es la misma función en Exhibición, Temporada y MLB Life. Solo compara el punto 2D con un rectángulo: x entre `0x80CBEDAC()` y `0x80CBEDD8()` (diestro [−5,25, +6,27674], zurdo [−6,27674, +5,25]); y entre 4,31739 y 16,21739 (`0x80D32838`/`0x80D3283C`); el borde cuenta como strike. Dentro, strike (`0x80CA94E4`); fuera, strike si bateó (`0x3767A` ≠ 0), si no bola (`0x80CA9548`).
- **El árbitro no se equivoca al azar.** No usa aleatoriedad, dificultad, árbitro ni ajustes. El azar de `0x80CA9A14` solo decide jugadas de corredores: `0x80CA96C0` (`random(1000)`, wild pitch / passed ball) y el tercer strike no atrapado.
- **Bordes asimétricos:** el borde de afuera tiene 1,02674 de margen; el de dentro, el alto y el bajo, ninguno. La tabla `0x80D32F9C` guarda la caja y la caja con margen (±5,25/±6,27674, 4,31739/3,29065, 16,21739/17,24413). Probablemente el margen es el radio de la pelota (sin confirmar).
- **Clase de ubicación `0x37714`:** 1 = strike a menos de 0,6 del borde (contador en `common+0x1A116`, `0x80CBAA18`); 3 = bola a menos de 0,5; 2 = bola a más de 1,5; 0 = el resto. Las clases 1 y 3 lanzan reacciones de «canto ajustado» (`0x806F2E00` → `0x806BA040`, `0x80CAB79C(7)`, `0x80CAAC98(0x19)`). Con el margen oculto, es lo más probable detrás de la impresión de que el árbitro falla en las líneas.
- **El mismo criterio sin efectos:** `0x80CA93E4` (predicado puro; además da bola si la pelota botó antes del plato, bit 0 de `0x37715`). Otras funciones usan ±5,25 simétrico, sin margen: `0x807DE3C0`/`3FC`/`390`/`3A8`, que usa el evaluador de 465 condiciones `0x80703A74` (probablemente los comentarios).
- **No hay medio swing.** El swing es el bit 0 de `0x3767A`; 4 es toque mostrado sobre el plato; `0x20`/`0x40`/`0x80` son pelotazo (`0x80CA9DC0`).
- **Partido simulado sin ubicación:** `0x80C95980` decide bola (`0x80C95E7C`) o strike (`0x80C96394`) con `random(850)` contra un umbral.
- **Sumar strike / bola:** `0x80CA94E4` (strikes++, voz `0x80CBD430`, gesto `0x80CC51A4(3)`, historial `0x80CAA6EC(1)`); `0x80CA9548` (bolas++, contador de bolas del pitcher en el halfword `+6` de `*(common+0x19FAC)`, voces `0x2021`/`23`/`25` y cuarta bola `0x2095`/`0x20B0`, gesto `0x80CC51A4(2)`). Gestos del árbitro: `0x807A5454` sobre `*(0x81050A70)+0x108`; 2 bola, 3 strike, 4 ponche, 6 pelotazo, 7 base por bolas.
- **Estados del turno:** `0x80CB0FC0`, tabla `0x80EA1330`; estado en `big+0x37568`, fotogramas en `0x3756A`. Cambian el estado `0x80CBED20(n)`, `0x80CBED50(n)` (solo si `0x37569` está activo) y `0x80CBECA4` (n+1). Estados: 0x0D pelota hacia el plato, 0x0E canto, 0x11 tras el canto (`0x80CAFAA4`), 0x14 pelotazo, 0x17 base por bolas, 0x1F canto con corredores en marcha.
- **Ventana tras el canto:** en el estado 0x11 el ponche (outs++, cuenta a cero, evento 0x6D/0x6E, voz 0x2028) y la base por bolas (gesto 7, voz 0x202A, evento 0x1F/0x23) **solo se aplican después del fotograma 0x40** (~1,07 s); antes solo han cambiado los bytes de la cuenta. Se entra por `0x80CB2748` cuando `+0x3B` no trae jugada de corredores; esas jugadas van al estado 0x1F.
- **Registro de lanzamientos:** `0x80CB86F4` (x, y−10,267, tipo, casilla), entradas en +0x4FE0 del bloque de cada equipo; el código de resultado en +0x4FE6 lo pone `0x80CB8668` (0x89 strike cantado, 0x8A strike tirando, 0x8B bola).
- **Pantalla:** la cuenta se lee con getters virtuales (`0x80626A64`/`A88`/`AAC`; inferido). `0x8063ABCC` solo se refresca si cambia bolas + strikes + outs, y entonces usa el generador aleatorio. `0x8060AADC` coloca un marcador en `0x37C40/44` × 0,5139 y lo hace parpadear en el estado 5.
- **Aleatoriedad:** un único generador global, estado `0x8031A078` (SDA), sembrado con el reloj en `0x8001926C`. `0x8080B214(n)` da 0..n.

## 22. Coste del hilo principal en PC y nativas de Switch en x86 (2026-11-01)

Medido con el benchmark de partido (Yankees–Colorado, CPU contra CPU, escala 1, D3D12) en un Ryzen 5 5500, árbol privado `local/wiicompiled-pcopt`. Muestreo del hilo principal con `tools/sample_host_thread.cpp`; tiempos por llamada con los arneses x86 de `local/pc-opt/tests` (TSC, caché caliente).

- **Reparto del hilo principal (base):** ocupado ~36 % del tiempo (~6 ms de CPU por cuadro de 16,7 ms; el resto espera el VI). De lo ocupado: código del juego traducido ~34 %, Aurora (decodificación FIFO, pipelines, uniforms) ~23 %, despacho/ABI de llamadas ~10 %, audio HLE ~5 %.
- **Funciones del juego más caras en PC** (porcentaje de todas las muestras del hilo): `0x800BB218` 1,5 % y su callee `0x800BACC8` 1,0 % (biblioteca AX; la llama `__AXOutNewFrame` `0x800BA0D4`; en Switch pesan ~0,05 ms, aquí más: no tienen nativa en ninguna plataforma), reverb `0x800BC3AC` 1,1 %, `__ieee754_sqrt` `0x80126AE8` 0,7 %, esfera de reflejos `0x8000D770` 0,5 %, `memcpy` `0x8000626C` 0,4 %, `__fill_mem` `0x80006508` 0,35 %, colores de luz `0x80061220` 0,25 %, `MIXUpdateSettings` `0x800BFB24` 0,2 %, `PSMTXConcat` `0x800A890C` 0,2 %.
- **Coste por llamada en x86 (traducción → nativa):** `__ieee754_sqrt` 268 → 93 ciclos; `__fill_mem` 1.883 → 562 (tamaños variados); reverb 134.000 → 94.000 (casos mezclados, incluidos los que la nativa devuelve a la traducción). `MIXUpdateSettings`: 6.100 → 7.500, **la nativa es más lenta en x86** (el salto de voces ociosas ayuda en ARM, no aquí), por eso no se portó.
- **Aritmética de la traducción de escritorio:** las operaciones paired-single (`ps_mul`, `ps_sum0`, `ps_muls0`) son SSE empaquetado con FTZ, sin el vaciado previo al redondeo de FPSCR[NI]; las escalares (`fmuls`, `fadds`…) sí lo aplican (`PpcForceSingleValueInline`). Las dos solo pueden diferir en un resultado ±FLT_MIN que viene de un valor exacto subnormal con NI activo. `ps_madd` es un FMA simple con un solo redondeo.
- **Traducción con write-back sucio (fase 87 de Switch en PC):** de 48.223 funciones cambian 30.288 y lo único que cambia es la eliminación de 1.321.171 líneas de write-back de registros. 48.150 funciones quedan idénticas byte a byte a la traducción del build de Switch; las 73 restantes son llamadoras de nativas que solo existen en Switch.

## 23. Pickoffs de la CPU (2026-12-17)

Análisis estático del ensamblador del REL (`ovl_main.rel`, texto en `0x80575654`, rodata en `0x80CEAED0`); sin pruebas en el juego. `big = *(0x81050A68)`, `common` = el bloque `lbl_1_bss_12058`.

- **Dónde decide:** `0x80CA397C` (lo llaman `0x80CA3B1C` y `0x80CA86EC`) prepara cada lanzamiento de la CPU: los fotogramas de espera antes de lanzar en `big+0x37858` (`random(n)` con `0x80658238` más una base; con corredores y nivel ≥ 2, 25 + `random(0x9C)`) y la base a la que tira en `big+0x378B6` (0 ninguna, 1–3). `0x80CA3C1C` convierte ese número en botones (tabla `0x80D323C8`) y los añade a la entrada del pitcher (`big+0x377F8`/`0x377FC`). En el estado 0x0A del turno (`0x80CAE354`) esos botones con `big+0x37733` llevan al tiro (`0x80CB25D8` → estado 0x18, `0x80CB2628` → 0x19) y suman 1 a `big+0x375CF` (pickoffs en este turno al bate) y al contador del corredor (`+0x37BB6` / `BDE` / `C06` para 1.ª, 2.ª y 3.ª). `0x80CB0C04` y `0x80961908` ponen `0x375CF` a 0.
- **La decisión, `0x80CA3DB4`** (devuelve la base; tabla de constantes en `0x80D323A0`): (1) con la probabilidad de `0x80D323E0`[`common+0x6CF`] = {0,95, 0,8, 0,5, 0,2, 0} no tira (probablemente el nivel de la CPU; en el más alto nunca se salta este paso); (2) mira un permiso por equipo en `[lbl_1_bss_23118] + 0x2B8`; (3) con una ventaja de más de 4 carreras (`0x80CBDEA4`, diferencia de `+0x803` de los dos equipos) puede no tirar (`0x8080B3A0(diferencia + 90)`); (4) según los corredores (`0x80CA34C0`, casos 1–6), outs (`common+0x1C`) y cuenta (`+0x1A` / `+0x1B`) elige una base y una fuerza `n`: a 3.ª n = 10 (juego cerrado, menos de 2 outs, con `big+0x3768C` < 70); a 2.ª n = 5 si la suma de cuatro habilidades del corredor pasa de 13; a 1.ª n = 2 × (esa suma + una tabla por cuenta en `0x80D323F4` / `0x80D32400`).
- **La probabilidad, `0x80CA3CC0(n)`:** p = n × 0,84^k %, con k = `big+0x375CF`, nunca menos del 1 % (`0x807D567C(p)` es «verdadero con probabilidad p»). **No hay tope:** con un corredor rápido n puede pasar de 100, así que los primeros tiros son seguros y luego bajan despacio (×0,84 cada uno). Eso explica las rachas de 10 tiros seguidos a 1.ª en el nivel alto. La regla de MLB de 2023 (dos desenganches por turno) cabría en un nativo de `0x80CA3DB4` que devuelva 0 cuando `big+0x375CF` ≥ 2.

## 24. Modelo del jugador: cabeza, piezas y esqueleto (2026-12-18)

Decompilado al 100 % en el decomp (helpers `codex-gpt-6.3-astra-high`); código en la base del decomp (`local/decomp`), sin pruebas en el juego.

- **La cabeza, `0x806DEB34`** (objeto del jugador en `r3`): pone la cara en la ranura `+0x1B0` y el pelo o la gorra en `+0x1C0`, cada una con (pack, desplazamiento dentro del pack) por `0x806F0620` y `0x806EB734`. La cara sale de una tabla por número de cara (`+0x1BBC`, `0x806C347C`): {pack, 8 desplazamientos de expresión, pieza de pelo por defecto}; la expresión es `+0x1BB4` (0–13): 0–6 y 13 son modelos de la propia cara; 7–12 usan para las caras normales piezas comunes de `PWM_mdl_main_Common` (`0x6A1`, desplazamientos `0x40007880` … `0x4000ABC0`). El pelo (`+0x1BB8`, −1 = el de la cara) sale de su propia tabla (desplazamiento `0x806C3498`, pack `0x806C3490`), o de otra para Arrange (`+0x1BD4`, `0x806EB3AC` / `0x806EB3A4`). Los especiales de Success (`+0x1BCC` ≤ 14) toman la cabeza de `PWM_success` (`0xC19`) desde su descriptor (`+0x84`, o variantes en `+0x8C`/`+0x90`); las caras 225–244 no llevan pieza de pelo. **Una cara nueva** sería un pack con la cabeza y sus expresiones y una entrada más en la tabla (el campo de cara tiene 8 bits: 226 caras usadas).
- **Las piezas del cuerpo y del equipo, `0x806EBADC`:** carga una lista fija (posición en el objeto y desplazamiento en el pack escritos en el código) desde `Up` (`0x681`), `Middle` (`0x685`), `Long` (`0x684`), `Extra` (`0xBF8`), `PWM_mylife` (`0xF7B`) y `PWM_success` (`0xC19`, 16 de ellas desde una tabla). `0x806EC6D4` fija la variante de cada una (unas 100 llamadas sobre `+0x280`). Piezas de equipo nuevas exigirían ampliar esa lista con un nativo, no solo una tabla.
- **El esqueleto:** huesos de `0xE0` bytes en el objeto del modelo (`[+8]`), con la rotación (cuaternión) en `+0x90` y la posición en `+0xD0`. `0x806ED2DC` gira dos cadenas de 5 huesos (desde `+0x620` y `+0xA80`) hacia una dirección (cinemática inversa: ángulo entre los vectores antes y después y giro alrededor de su producto vectorial), y `0x806EE574` gira dos pares de huesos (`+0xE0`/`+0x1C0` y `+0x2A0`/`+0x380`) sobre el eje vertical según un valor de giro. Las piezas se cuelgan de esos huesos: un modelo nuevo tiene que respetar la jerarquía.
- **La pantalla de apariencia** (2026-12-18, decompilada al 100 %): un solo editor para Success (constructor llamado desde `0x80730C04`), MLB Life (`0x809B3960`) y un tercer modo (`0x80A710E8`, sin identificar). Constructor `0x80584E20` (vtable `0x80D3AF30`), preparación `0x80584FCC`, actualización `0x805863A8` (páginas en `m->page`, fila en `m->row`). Diez filas sobre el registro del jugador: 0 la cara (`+0xE0`, lista de 208 en una rejilla de 6 columnas; la fila 3 elige la fila de la rejilla), 1 y 2 listas de 22 y 29, 4 y 5 listas de 14 y 4, 6–9 los bytes `+0x57` (tope 12), `+0x58` (tope 6; otra lista según el tipo de jugador), `+0x59` y `+0x5A` (tope 10). Con cada cambio actualiza la vista previa (`0x806DC920` y vecinas, sobre el modelo). Al guardar, `0x8082B818` empaqueta el registro: la cara en un campo de 12 bits de la palabra `+0x54` (`0x8082C720`) y el resto en campos de 1–4 bits (`0x8082C7E4` … `0x8082C870`). Ampliar opciones choca con esos anchos; la cara admite hasta 4096 valores. Los nombres de cada fila (sus textos) siguen sin leer.

### Modelo y dibujo de la cabeza (2026-12-18)

Comprobado en el código, las tablas reubicadas y los packs de RL8E54. `C` es el personaje, `S = [C+0x40]` el conjunto compartido y `H = C+0x550` el objeto que dibuja la cabeza. Índices en decimal.

- **Corrección al primer párrafo.** Las expresiones de `C+0x1B0` son texturas (`0x806F0620` → `0x8000C330`). La ranura del «pelo» de `C+0x1C0` es de paleta (`0x806EB734` → `0x8000C3E0`). Los punteros resueltos están en `+0x1BC` y `+0x1CC`. Las paletas de Common que elige `0x806C3498` en `0x80D5CD38` / `0x80D5CD78` tienen 256 colores RGB5A3 cada una. `0x806DEB34` vacía ambas ranuras para las caras 225–244 en la ruta normal. Cambiar el color no añade geometría.
- **Modelo por personaje.** `0x806DC638` → `0x806D86AC` deja `[C+0x48] = S+0x280`. `0x806DA6D8` prepara H con `0x806E2DE8` y elige el 6 directamente en `0x806DABEC`. `0x806D8800(C, i)` sale si el índice no cambia, guarda el nuevo en `C+0x50` y oculta H con −1. Para un índice válido, `0x806E34E4` devuelve `S+0x2FC+0x14×i`. Cada entrada de modelo (`0x806E1C9C`) tiene pack, id, PJ7M resuelto e índice de estado de dibujo en `+4/+8/+0xC/+0x10`. `0x800156C4` guarda el puntero al PJ7M en **`H+0xF0 = C+0x640`**. Los datos del modelo siguen compartidos.
- **Gorra o casco.** `0x806DC6AC` fija el nivel de detalle en `+0x1B70`, `0x806DC6BC` el rol en `+0x1B74`. Ambos activan el byte `+0x1BC4`. `0x806DCFB4` llama a `0x806DD140` para los personajes normales (tabla por rol `0x80D5F230`). En orden Up / Middle / Long / Long2, los roles 0, 1 y 4 eligen **casco 0/5/10/10**, los roles 2, 5, 7, 8, 11 y 12 **gorra 1/6/11/15** (15 es la cabeza genérica `pM_L2_head`). Los roles 3 y 6 pasan por `0x806DE6B4` según el tipo de receptor en `+0x1B84`. Los roles 9 y 10 usan la cabeza del camarógrafo 2 o la 15 en Long2.
  - **Partido.** `0x80895194` → `0x8089513C` (tabla `0x80E5E830`) convierte la posición 9, el bateador, en el rol 1. En `0x80895294`, virtual `+0x58` de `0x80E5E670` → `0x8088F324` → virtual `+0x64` → `0x8088F370` → `0x806DC6BC`, y después `0x8088F324` llama a `0x806DD140`.
  - **Vista previa.** `0x8067B8B8` elige el personaje en `+0x25A0` o `+0x4830` de la vista y llama a `0x806E4470` con rol 1 o 2. El puntero activo de `+0x6AC0` queda en `+0x14190` de la pantalla de apariencia. `0x806DC920` actualiza la selección de color y marca `+0x1BC5` para refrescarla.
  - **Otras ramas de `0x806DCFB4`.** Con `[C+0x248]` distinto de cero, `0x806E05A8` puede ocultar H o elegir la máscara Mii 25. Para los especiales de Success, `0x806DF138` toma los índices 16/17/18 (helmet01/cap/helmet02) del descriptor `+0x70/74/78` y elige una cabeza aparte en `C+0x670` por `0x806D88B8`. En la rama restante, con `[C+0x1BD0] != −1`, `0x806E0168` toma la primera palabra del descriptor de MLB Life (`0x806EB390`).
- **Matriz.** `0x806DCFB4` → `0x806DAED4` → `0x806DAF80`. En `0x806DB0E8/F4` se multiplica la matriz del cuerpo por la del hueso 17 (`[C+0x250]+0x330`, paso `0x30`) y por la corrección de `0x81033D28` que prepara `0x806DB9EC`. Con el byte `C+0x345` activo, H recibe además la transformación de `C+0x348`. `0x80014B38` escribe el resultado en `H+0x90`. El dibujo usa `H+0xC0` tras recorrer la escena (`0x80014F30` prepara la matriz, `0x80015D60` → `0x800155CC` → `0x80046030`).
- **Dibujo.** H cuelga de `S+0x100`. Su vtable `0x80D5F708` da `0x80014E38` para el recorrido. Tras encolarlo (`0x80022840`), `0x80023188` → virtual `+0x1C` → `0x80012F3C` → ruta normal `+0x30` → **`0x80015C10`**. El callback de `H+0x104` tiene tipo 1 en `H+0x114` y apunta a `C+0x44` en `H+0x11C`. `0x80016654` → `0x806CE608` coloca la textura y la paleta de la cara en el índice de `0x806E4088` (casco Middle 1, gorra Middle 2, demás gorras y cascos normales 0) antes de `0x806CC9DC`.
- **Contorno y reflejos.** `0x80060B68` → `0x800614A8` → `0x80061150` dibuja las mallas, incluidas las negras del contorno (materiales desde cero, Up gorra 1/4, casco 3/4, Middle gorra 2/3, casco 0/1). Long y Long2 las omiten. `0x806DB730` elige el manejador de dos pasadas de `0x8000C8E0` para los índices 0, 3, 4 y 16. Su segunda pasada (`0x8000C968` → `0x8000CD0C`) dibuja los reflejos. El manejador por defecto de `0x80060ABC` tiene una pasada.
- **Sombra.** `0x806DA22C` usa una sombra redonda o los proyectores del cuerpo y las manos o guantes (`0x8000F400`). La segunda submalla de la sombra del cuerpo de Common (`0x400004E8`) usa el hueso 17. H no tiene proyector propio. Queda sin probar en el juego el dibujo de otro PJ7M con la matriz y la paleta de la cabeza.

### Ficha de apariencia y piezas intercambiables (2026-12-22)

Decompilado al 100 % (salvo lo marcado) y nombres leídos en los packs; sin pruebas en el juego.

- **La ficha, `0x806DCB98`** (personaje, puntero a 21 enteros): aplica todo el aspecto de una vez. Orden: rol, lado, equipo de receptor, `+0x1B88`, `+0x1B8C`, `+0x1B90`, color de pelo, color de barba, color de gafas, lado del arete, color del arete, peinado, barba, gafas, una paleta (`+0x1BB8`, probablemente piel y ojos), cara, uniforme, tres enteros del número (`+0xEC`..`+0xF4`) y el Mii. `0x806DCD60` hace lo contrario: lee la ficha del personaje.
- **Peinado (`+0x1BA8`):** 21 modelos (`pM_hair01`..`21`, −1 = ninguno) por 4 formas: libre, casco con orejera derecha (`_earR`), izquierda (`_earL`) y máscara de receptor (`_hockey`). Solo 07, 08, 09 y 12 tienen formas propias; el resto repite el mismo modelo. `0x806DE784` elige la forma por rol y lado de bateo. **Barba (`+0x1BAC`):** 28 modelos (`pM_beard01`..`28`). Pelo y barba tienen 14 colores cada uno (textura y paleta).
- **Gafas (`+0x1BB0`):** 14 (`pM_eyepaint01`..`02` y `pM_glasses01`..`12`), con 15 paletas. **Aretes:** uno por oreja (`pM_earring_R`/`L`), lado en `+0x1BA0` (0 ninguno, 1 derecho, 2 izquierdo, 3 ambos) y 10 colores; al batear, `0x806DE8DC` solo muestra el que el casco no tapa.
- **El juego de piezas compartido (`S+0x280`)**, entradas de `0x14` bytes: 6 cuerpos (`+0x04`), 26 cabezas (`+0x7C`), 16 cabezas de Success (`+0x284`), 1 máscara de Success (`+0x3C4`), 14 manos derechas (`+0x3D8`) y 14 izquierdas (`+0x4F0`), 3 orejeras por lado (`+0x608`, `+0x644`), 8 piezas de pecho (`+0x680`), pelo [21][4] (`+0x720`), barba (`+0xDB0`), gafas (`+0xFE0`) y aretes (`+0x10F8`, `+0x110C`). Un peinado nuevo necesita una fila más en las tablas del cargador `0x806EBADC` y en este objeto, que tiene el tamaño fijo.
- **Actualización, `0x806DCFB4`:** aplica solo lo que cambió (`+0x1BC4` piezas, `+0x1BC5` cara, `+0x1BC6` uniforme) y elige quién viste al personaje: Mii (`0x806E05A8`), Success (`0x806DF138`), MLB Life (`0x806E0168`, con permisos por personaje para pelo, barba, gafas y aretes) o normal (`0x806DD140`).
- **Brillo:** `0x806DB730` da el estilo con reflejo a los cascos (cabezas 0, 3, 4 y 16) y a las orejeras cercanas; gorras y pelo no brillan.
- **Colocación, `0x806DAF80`:** con la matriz del cuerpo y los huesos (`+0x250`, `0x30` bytes cada uno) calcula cabeza (17), mano derecha (11), izquierda (16) y cadera (6), y cuelga de la cabeza casco, orejeras, pelo, barba, gafas y aretes. En Success la gorra y la máscara llevan además su propio ajuste (`+0x348`, `+0x378`); en los Mii la cara va aparte (`+0x790`).
- **El uniforme, `0x806CC2EC`:** guarda todo el estado de dibujo, pinta sobre un lienzo de 128 × 128 la camiseta (`0x806CD120`), el número y un adorno, probablemente el parche (una de cuatro posiciones, `+0x128` del aspecto), copia el resultado a una textura en memoria propia y devuelve el estado. `0x806CC9DC` hace lo mismo con la gorra o el casco, en 64 × 32, con su propio parche. Hay **una sola** textura de camiseta y otra de gorra de trabajo: se reutilizan en cada personaje. La memoria (tres bloques de 64 KB) la reserva `0x806CC1B8` y la suelta el último en usarla (`0x806CC0E4`).
- **Rectángulo con textura, `0x8004ABA4`:** (dibujante, lugar, profundidad, zona de la textura, color, indicador).
- **El número, `0x806CD258`:** pinta en la textura del uniforme las cifras (unidades `+0xA8`, decenas `+0xAC`, centenas `+0xB0`), con sitios distintos para una, dos o tres cifras; el del pecho usa el lugar `+0xB4` (−2 sin número, negativo solo espalda).
- **Bate:** `0x806E529C` lo prepara y `0x806E55B4` cambia el modelo por estado (`+0x284`: 0 entero, 1 roto en dos, 2 astillado) y mano (`+0x288`).
- **Aviso:** `fn_1_169060` y `fn_1_16912C` son una sola función; dtk cortó el `blr` final.

### Control de animaciones del personaje y su visor (2026-12-22)

Decompilado al 100 % salvo lo marcado; sin pruebas en el juego.

- **El control** (`0xE8` bytes, constructor `0x806E5ECC`) tiene cuatro canales, y cada canal dos animaciones: `[1]` pelvis y piernas (huesos 0–4) y `[0]` tronco, brazos y cabeza (5–18). Cada una guarda archivo, índice, datos, fotograma y el indicador de espejo. `0x806E6464` pone una animación (parte 0 arriba, 1 piernas, 2 las dos) y la primera vez convierte en direcciones los desplazamientos del archivo.
- **Avance:** `0x806E78E0` suma los fotogramas, da la vuelta o se detiene, y dice si llegó al final; `0x806E779C` la coloca en un fotograma. `0x806E6C88` lleva el fundido entre la animación anterior (canal 1) y la nueva (canal 0): peso `1 − pasado / total`.
- **Pose, `0x806E8760`:** lee los huesos de cada canal activo, los mezcla (`0x806EA210`), añade una inclinación (`+0xC4`) y un giro (`+0xD0`) al hueso 17 (la cabeza) y deja las 19 matrices.
- **Zurdos, `0x806EA3C8`:** no hay animaciones aparte; se refleja la pose. Intercambia los huesos de los dos lados (1–3 y 2–4 en las piernas; 7–12, 8–13, 9–14, 10–15 y 11–16 en brazos y manos) e invierte el giro de cada uno.
- **Jerarquía (`0x806E8DC4`):** padre de cada hueso: −1, 0, 1, 0, 3, 0, 5, 6, 7, 7, 9, 9, 6, 12, 12, 14, 14, 6, 0. La cabeza (17) cuelga del 6.
- **Giros comprimidos (`0x806EA888`, le falta el orden de una lectura):** 32 bits: 10 y 10 para dos partes del eje, 10 para el ángulo y 2 para los signos.
- **Visor de un personaje solo** (`0x806C21B4` lo monta): cámara a 100 unidades y 10 de altura con 22 grados de apertura, dos luces leídas de un pack (`0xBFF`), el modelo y cinco capas de dibujo. `0x806C2480` lo encuadra en su marco. `0x806C2E04` suelta el bate y `0x806C3120` lo hace volar girando y cayendo hasta pasar de 100 unidades.

### Equipos de Miis (2026-12-22)

- **El gestor** (`0x806510F8`) usa las fuentes de la biblioteca RFL: 0 la consola (hasta 100 Miis), 2 y 3 los mandos 1 y 2 (hasta 10 cada uno), 6 los predeterminados y 7 los creados al azar, estos en tres grupos (hasta 40, 40 y 20) según el parámetro de origen de RFL. Tiene 40 plazas.
- **Armado:** dos equipos (`+0x38` y `+0xD4`, `0x9C` bytes) de **12 Miis** cada uno. `0x806CF0D4` elige de dónde salen: 1 consola, 2 mando 1, 3 mando 2, 4 al azar. Con los de la consola, `0x806CF5AC` pone por un lado los marcados como favoritos y por otro el resto, y baraja las dos listas; `0x806CF6F8` baraja los creados al azar.
- **Proceso:** `0x806D03C4` es una máquina de 39 pasos; `0x806D27DC` y `0x806D3228` llenan cada equipo con la lista del otro, y `0x806D4040`, `0x806D4C20`, `0x806D5800` y `0x806D63E0` con los Miis guardados en los mandos.

### Pieza rígida después de la cabeza (2026-12-18)

- En `0x806EBADC`, el protector derecho se carga en `S+0x888` (Up, pack `0x681`, id `0x400806D0`), `S+0x89C` (Middle, `0x685`, `0x4002F010`) y `S+0x8B0` (Long, `0x684`, `0x40023850`) si está disponible el pack. La variante Up tiene dos mallas, una textura C8 y una paleta de 256 colores. El bit `0x40` del byte `H+0x24` habilita el recorrido en `0x80014E38`. El bit `0x80` lleva a la ruta alternativa en `0x80012F3C`.
- El inicializador `0x80015A98` obtiene el manejador de una pasada de `0x80060ABC` (puntero en `r13−0x70AC`, vtable `0x80168A08`) y el contexto de materiales de `0x8005EFE4` (`r13−0x70D8`, vtable `0x80168960`). `0x8005F0BC` usa las tablas de textura y paleta de la raíz del modelo en `+8/+0xC`. `0x8005F110` suelta la raíz temporal del contexto. Para un PJ7M independiente también hay que convertir los códigos del archivo a los formatos de ejecución, como hace `0x8000BE08`.
- **Prueba aislada de `wiicompiled-head-extra`.** Con personajes simulados de roles 1, 2 y 5, las funciones traducidas enviaron las cinco listas de la cabeza Up y luego las dos del protector, con una sola llamada al reflejo del casco. Con el gancho apagado coincidieron la secuencia de llamadas y los registros de retorno con los del original. Se comprobó el envío de las listas de 63 PJ7M del conversor con la matriz de `H+0xC0`. La prueba sustituyó las llamadas gráficas por contadores. Quedan por comprobar en partida la posición visible, los colores, el rendimiento y la estabilidad.

### Los jugadores alrededor del plato (2026-12-22)

Decompilado casi entero (`0x806F07F4`–`0x806F7334`, un solo archivo del juego; 127 de 130 funciones exactas); nombres deducidos del código, sin pruebas en el juego. El objeto lleva bateador (`+0`, control `+0x7730`), lanzador (`+0x22A0`, control `+0x77D8`), cátcher (`+0x3ED0`, control `+0x783C`) y árbitro (`+0x5B00`, control `+0x78A4`). Unidades: 10,26739 por metro (el montículo está a −189,33 = 18,44 m, el cátcher a 20,53 y el árbitro a 30,53).

- **Un cuadro del bateador, `0x806F1108`; del lanzador, `0x806F1900`; del cátcher, `0x806F1C98`.** El reparto de los mensajes de la jugada está en `0x806F2B3C` (lanzador y los demás) y `0x806F2E00` (árbitro).
- **Manos:** `0x806F21EC` (bateador, según su animación y su lado) y `0x806F264C` (lanzador; al lanzar elige el agarre por tipo de lanzamiento, manos 12 a 15).
- **Ritmo del swing:** `0x806F3AFC` da la velocidad (1,125 a 1,75 veces) cuando `big+0x376A8` es negativo, hasta −0,1 s; `0x806F3C0C` da los fotogramas que se saltan (1 a 6) cuando es positivo. Fuera de ±0,1 s no se ajusta nada.
- **El guante del cátcher:** `0x806F5814` elige una de diez zonas por el sitio de la bola, `0x806F5A5C` y `0x806F5C98` dicen cuánto se mete en ella (0 a 1, en horizontal y en vertical) y `0x806F620C` mueve el guante, solo si cambió la zona o más de 0,02. Los puntos del alcance son tres tablas de nueve en `lbl_1_bss_90F0` (centro, bajo y estirado). `0x806F5FF8` elige dónde se coloca antes del lanzamiento.
- **El lanzador mira a un corredor, `0x806F53E4`:** un número al azar (400) menos el doble de una habilidad del corredor (`+0x74`) contra un límite que depende de las bases ocupadas y los outs.
- **Celebración del jonrón, `0x806F6BE4`:** por `common+0x3AE` (1 a 4), entrada, marcador y corredores; distingue el que gana el juego, el que empata o da ventaja y el resto.
- **El bate suelto:** `0x806F30B0` lo separa de las manos y `0x806F3250` lo mueve cada cuadro con la jugada (`big+0x37C18`, `+0x37C24`, `+0x37C30`, giro `+0x37C3C`).
- **Aviso:** `fn_1_17D7AC` y `fn_1_17D878` son una sola función; dtk cortó el `blr` final (hay unas 25 parejas así en el juego).
