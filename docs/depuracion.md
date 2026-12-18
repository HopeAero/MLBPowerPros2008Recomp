# Depuración del juego

Herramientas para encontrar fallos en cualquier modo (Exhibition, Temporada, MLB Life, League, Arrange, Success) sin depender de pulsar menús a ciegas. Parche `wiicompiled-debug-console` (código en `runtime/src/hle/mlb/debug_console.cpp`).

## Consola de depuración

Apagada por defecto. Se enciende con **AJUSTES > INTERFAZ > MODO DESARROLLADOR** en el launcher (`[debug] developer_mode = true`, sin variables: así un tester puede mandar su registro) o con la variable de entorno `MLBPP_DEBUG=1` al arrancar el juego. Además de `UserData/debug/debug.log`, cada partida deja su salida completa (versión, mensajes de cada parche como `[two-way]`) en `UserData/Logs/<producto>_<hora>_pid<pid>/console.log` (instalación portable) o en `%LOCALAPPDATA%\WiiCompiled\Logs`; se borran a los 4 días.

- **Comandos:** se escriben en `<datos del usuario>\debug\cmd.txt`, uno por línea (en la build de desarrollo, `local\wiicompiled-mlb\build\UserData\debug\cmd.txt`). El juego los ejecuta en el cuadro siguiente y borra el archivo.
- **Resultados:** en la consola (líneas `[debug]`) y en `<datos del usuario>\debug\debug.log`.

| Comando | Qué hace |
|---|---|
| `help` | lista los comandos |
| `state` | modo de juego, escena actual / siguiente / anterior y su fase, fecha de Temporada o MLB Life |
| `peek ADDR N` | N bytes (1–256) desde la dirección ADDR (hex) |
| `poke ADDR HEX` | escribe bytes desde ADDR |
| `watch ADDR N [NOMBRE]` | registra cada cambio de esos bytes (se comprueba en cada cuadro); `unwatch ADDR` lo quita |
| `date` | fecha de Temporada / MLB Life |
| `goto-date MM-DD` | mueve la fecha de Temporada / MLB Life dentro del mismo año (hoy y el día anterior) |
| `dump NOMBRE` | MEM1 y MEM2 a `debug\NOMBRE.mem1` / `.mem2` |
| `trace ADDR...` | traza esas funciones: cada entrada con r3–r7 y LR (las 40 primeras y luego 1 de cada 1000) |
| `trace-group NOMBRE` | traza un grupo de `debug\groups.txt` (plantilla en `tools/debug/groups.txt`) |
| `untrace ADDR` / `untrace all` | quita trazas |
| `trace-stats` | llamadas contadas por función trazada |
| `cover on` / `cover off` / `cover dump NOMBRE` | cobertura: con `on`, cada función traducida que se ejecuta marca su bit (todas, no solo 256); `dump` escribe `debug\NOMBRE.cover` con una dirección por línea. Dos corridas comparadas dicen qué funciones solo corren en una (así se encontró el draft) |

Además, cada **cambio de escena** queda en el registro (`scene A -> B`, con la fecha), sin comandos.

## Trazas por función

El traductor (`translation.trace_entries: true` en `config/wiicompiled/rl8e54.yml`) pone al principio de cada función `MKW_TRACE_ENTER(dirección, ctx)` (`ppc_runtime.h`): mira un byte de una tabla de 64 K entradas (`g_wiicompiled_trace_bits`, índice `(dirección >> 2) & 0xFFFF`) que vale 0 mientras nadie traza, así que no cuesta nada medible. **Medido** con el benchmark del partido (Yankees–Colorado, 40 s, D3D12, x4): sin trazas 59,88 fps y 4,19 % de CPU del proceso; con las comprobaciones en las 48.223 funciones, 59,90 fps y 4,09 % (ruido). Encender una traza no obliga a volver a traducir ni a compilar.

- Las copias *state-free* de 1.731 funciones hoja también se trazan, pero sin registros (no tienen `CpuContext`).
- No se trazan: las hojas que el traductor **copia dentro** de quien las llama (las que se ven como `// inline leaf 0x…`) ni las funciones que el runtime **reemplaza** por una nativa (`REGISTER_NATIVE_FUNCTION_AS`).
- Cambiar el traductor o `trace_entries` obliga a traducir de nuevo (`tools/wiicompiled-translate.ps1 -Build`).
- **Switch:** el yml es común; la cadena de parches de Switch tiene que incluir `wiicompiled-debug-console` (define la tabla y `WiicompiledTraceEnter`) o el enlace falla.

## Detección automática

Con la consola encendida, sin comandos:
- **Sin cuadros durante 10 s** (un hilo aparte): registra el estado. Sirve para cuelgues en los que el juego deja de dibujar.
- **Fecha quieta 60 s** con Temporada o MLB Life abiertos: registra el estado una vez por escena y día. Para «la simulación se quedó trabada».

## Ritmo de cuadros y cámara

Sin la consola, con variables de entorno (salida en stderr; el benchmark del partido la guarda en `UserData\Benchmarks\monitor-*\*.stderr.log`):
- `MLBPP_PRESENTLOG=1`: una línea `[present]` por cuadro presentado, con la hora, el último vblank de DWM, la fase dentro del refresco y su período (solo Windows). Fase estable lejos de 0 y de 16,7 ms = un cuadro por refresco. Análisis: contar presents por refresco (0 o 2 = tirón).
- `MLBPP_CAMLOG=1`: una línea `[cam]` por reconstrucción de vista (`0x80055D24`), con la toma (`view`, 1 = jugada), la cámara, si es la principal, ojo, objetivo y `cot`.
- `MLBPP_VBLANK_LOCK=0`: apaga el anclaje del VI al refresco del monitor (`docs/trampas.md`), para comparar.

## Escenas vistas en Temporada

Leídas con `state` (8/12/2026): 212 menú de la temporada, 213 charla de inicio de mes, 214 avisos, 220 previa del partido, 411 partido, 222/223/226/227/228 pantallas de después del partido, 239 calendario, 240 simulación desde el calendario.

## Ejemplo: el cuelgue del 14/7/2026

Partida de un tester (White Sox, 2022, simulada hasta 2026). Con la consola: llevarla a 2026, en el menú `goto-date 07-12`, `watch <estado+4> 2 day`, y en el calendario «Skip to the end of 7/16». El registro muestra cada día de la simulación (`00C1 -> 00C2 … -> 00C6`, escena 240) y, después, del 22 al 29/7 pasando el Juego de Estrellas del 21/7. **En esta máquina no se trabó**; el calendario de 2026 se rehace en cada temporada nueva, así que el de su partida puede ser otro. Falta su partida guardada justo antes del cuelgue.

## Estados guardados (save states)

Como en un emulador, pero dentro de la misma sesión (parche `wiicompiled-save-states`, `src/save_state.cpp`): **F5** guarda, **F7** carga y **F6** cambia de ranura (1–3). En la consola: `savestate [N]` y `loadstate [N]`. Se activa con **AJUSTES > INTERFAZ > MODO DESARROLLADOR** en el launcher (`[debug] developer_mode = true`) o con la consola de depuración (`MLBPP_DEBUG`); si no, las teclas no hacen nada, así que un jugador no carga un estado sin querer. Con el modo activo, la barra de F10 tiene un menú **Developer** con las tres ranuras (vacía o la hora en que se guardó; un clic la elige), guardar, cargar y «Clear all slots», que libera la memoria. El aviso sale arriba a la izquierda.

- **Cómo funciona:** los hilos del juego son fibers de un solo hilo del PC. En `GXCopyDisp` (cuadro terminado, worker de Aurora parado) todos menos el que dibuja esperan en un cambio de fiber; un fiber aparte copia MEM1, MEM2, la zona Kamek y el locked cache, el bloque `FIBER` y la pila comprometida de cada hilo, la tabla de fibers, el `CpuContext` compartido y el estado de los módulos (temporizadores de sleep como tiempo restante, el time base, VI, AI, interrupciones). Cargar lo escribe todo y vuelve al fiber que guardó, que despierta dentro de su propio guardado; luego se invalidan las cachés de texturas y listas de GX y la ventana de muestras del audio.
- **Medido** (partida del tester, 9/5/2022): guardar 26–36 ms, cargar 12–18 ms, 5 hilos y unos 4 MB de pilas; cada ranura ocupa unos 160 MB de RAM. Probado: menú de Temporada ↔ Options, dentro de un partido (warm-up y después de una jugada), de partido a menú y de menú a partido, con F5/F6/F7 reales.
- **Límites:** solo vale mientras el juego siga abierto. Si un hilo del juego terminó después de guardar, la carga se niega («no longer matches the game's threads»); los hilos creados después se destruyen. Con un archivo de NAND abierto el guardado espera (hasta unos 5 s). El estado de la GPU de Aurora no se guarda: el primer cuadro tras cargar puede salir con algo del anterior. Los cachés de los nativos de MLB (marcas Arrange, `season_cap`) no se guardan: no cargar un estado de otra temporada archivada.

## Próximas fases

1. Más grupos por modo (draft, finanzas, Success, partido) a medida que se documenten funciones.
2. Volcados de estado por modo (`dump season`, `dump match`…) con los campos conocidos.
3. Un comando para jugar un partido en modo rápido sin pasar por el menú de pausa.
