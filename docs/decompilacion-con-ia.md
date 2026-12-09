# Decompilación con IA: lo que han aprendido otros proyectos

Investigación del 5 de noviembre de 2026, para usar como contexto al decompilar `RL8E54`.
Complementa [decompilacion.md](decompilacion.md) (herramientas y estado) y
[contexto-decompilacion.md](contexto-decompilacion.md) (referencias para los ayudantes).
Las cifras ajenas son las que publican sus autores; no las hemos verificado.

## Dónde estamos

- **Tamaño:** unas 48.200 funciones (43.100 en `ovl_main.rel`), unos 11,4 MB de código cargado.
  Twilight Princess (GameCube) tiene 48.107 y 11,5 MB: un juego de la misma escala.
  Su decompilación (zeldaret/tp) está al 100 % tras varios años de trabajo comunitario.
- **Recompilado no es decompilado:** las 48.200 funciones están traducidas a C++ por Wiicompiled y el
  juego funciona, pero eso no explica el código ni produce el C original.
- **Entendido:** unas 650 funciones documentadas en [ingenieria-inversa.md](ingenieria-inversa.md),
  ~1.800 con nombre (casi todas del SDK, por firmas) y ~390 reemplazadas por nativos. Del orden
  del 1–2 % del código del juego, concentrado en Temporada, MLB Life, guardados y formatos.
- **Decompilación con coincidencia exacta** (5 de noviembre de 2026, 01:00): **3.387 funciones**
  (~7 % de 48.171; 1,1 % del código, porque las primeras son pequeñas) con ayudantes Codex en
  decompdecomp desde el 2 de noviembre ([decompilacion.md](decompilacion.md)). `main.dol` y
  `ovl_main.rel` reconstruidos son idénticos byte a byte y la auditoría de 3.357 coincidencias no
  encontró regresiones (`local/decomp/logs/continue-*-20261105.json`).
- **Compilador:** las coincidencias usan CodeWarrior **Wii/1.3 con `-O4,s`** (cambiarlo a GC/2.6
  rompe matches) y el enlazado **GC/2.6**. Funciona, pero no se ha demostrado que sea la versión
  histórica exacta: las nueve variantes Wii coincidían en las primeras pruebas, y otras unidades
  podrían necesitar otras opciones.
- **El overlay es Wii/1.3** (5 de noviembre de 2026, tarde): el proyecto compilaba casi todo
  `ovl_main` con GC/2.6 (el compilador por defecto). Los ayudantes Codex llevaban 10 sesiones sin
  matches atascados en ~35 destructores de 88 bytes que solo coinciden con Wii/1.3 (que adelanta
  `cmpwi r3,0` entre los `stw` y cierra con `mr r3,r30` antes de los `lwz`; GC/2.6 da `mr.` y otro
  epílogo). Al compilar cada unidad con ambos, 37 archivos del overlay ganaban funciones con
  Wii/1.3 y solo uno perdía alguna (`text_0000F7B8`: +8, −1). Se cambió desde **Settings → Change the compiler
  yourself**, rango `0x00000-0x775634` (la app conserva el cambio solo si no rompe ningún match):
  112 de 121 archivos pasaron y los matches subieron de **3.401 a 3.991** sin escribir código. Las
  sesiones siguientes dieron 3 o 4 matches cada una, con la mitad de tokens. En `main.dol` el
  resultado era mixto (unos archivos ganan y otros pierden) y no se cambió en bloque.
- **Fallo de decompdecomp en Windows:** al cambiar compiladores, la app reemplaza `configure.py`
  (`os.replace`) mientras otros hilos lo leen, y a veces falla con `[WinError 5] Acceso denegado`.
  Si falla al restaurar, el archivo se queda con el compilador que se estaba probando (pasó con 6
  archivos del principio del overlay, que quedaron en Wii/0x4201_127; ahí da lo mismo que Wii/1.3).
  Reintentar **Save** avanza, porque se saltan los archivos ya cambiados. No leer `configure.py`
  en bucle desde fuera mientras la app trabaja.
- **Ventaja que otros no tenían:** un oráculo de comportamiento. El runtime ejecuta la traducción de
  cada función y permite comparar una implementación con la original (ya se hizo con un intérprete
  PowerPC para los nativos de callnames y con qemu para nativos de Switch).
- **Desventaja:** no hay símbolos (ni PDB, ni mapa, ni cadenas de depuración del juego).
- **Búsqueda de símbolos** (5 de noviembre de 2026): `ovl_main.rel` no tiene nombres ni mensajes;
  `main.dol` solo restos del SDK y del arranque (`main.cpp`, `Wii_Graphic.cpp`). La versión de PS2
  (`SLUS_217.48`, un solo ELF de 7,8 MB) tampoco: `.symtab` y `.strtab` vacías y solo un par de
  nombres en mensajes (`PS2::FileManager::GetSCECdErStr`, `SdGetPawaVolCorrection`). Su `.comment`
  dice `MW MIPS C Compiler (2.4.1.01)`: Konami usó CodeWarrior en ambas versiones, así que el ELF de
  PS2 sirve como segunda compilación del mismo código para comparar, no como fuente de nombres. No se
  encontraron prototipos, versiones de depuración ni consolas de desarrollo publicadas (The Cutting Room
  Floor, Hidden Palace). Copia privada del ELF en `local/analysis/ps2/`.
- **Estructuras de datos:** PowerUp (CSho27, base de nuestro PowerUp+) mapea a nivel de bit 180 campos del
  registro de jugador de 0xB0 bytes (el mismo tamaño que en memoria), además de equipo, alineaciones,
  agentes libres, salarios y el jugador de PS2: lo más parecido a símbolos para los datos.

## Casos publicados

| Proyecto | Plataforma | Resultado publicado | Notas |
| --- | --- | --- | --- |
| Shooter en primera persona sin nombrar (momo5502) | PC | 99 % de funciones en código, 83 % idénticas byte a byte, ~3 meses | 600–700 mil millones de tokens; tenía el PDB (símbolos y tipos) |
| Juego de DS sin nombrar (decompdecomp) | DS | 2.400 funciones (58 %) en menos de 2 días | La mitad con modelos gratuitos |
| Xenosaga Ep. I | PS2 | 3.669 de 7.645 funciones en algo más de una semana | Una persona; verificador de bytes independiente |
| A Link Between Worlds | 3DS | 16.544 funciones (63,7 %) | 882 solo con un truco: cuentan aparte |
| Super Mario 64 DS (sm64ds-decomp) | DS | 11.385 de 11.389 funciones | Comparación de bytes, revisión de código y auditoría de relocaciones |
| Snowboard Kids 2 (Chris Lewis) | N64 | 100 % en 84 días | El proyecto anterior del mismo autor llevó 596 días; ~4,8 % de los commits necesitaron a un experto humano |
| Klonoa: Empire of Dreams | GBA | 51 % con Claude Code | El agente modificó el compilador para forzar una coincidencia |
| Monster Hunter 2 | (sin confirmar) | Ejecutable y 12 overlays idénticos | La legibilidad se dejó para después de coincidir |

No encontramos casos publicados de GameCube/Wii con IA. CodeWarrior para Wii es terreno nuevo.

## Lecciones

### 1. Corrección antes que velocidad
- «La corrección importa mucho más que la productividad» (momo5502). Hitos visibles (el juego arranca,
  los menús se ven, los mapas cargan) daban una falsa sensación de calidad: el código tenía firmas,
  tipos y estructuras equivocados, lógica inventada o eliminada.
- El código es barato: tirar el trabajo malo sale mejor que rescatarlo (rescatar el primer mes le costó
  más que empezar de nuevo).
- Coincidir byte a byte y compilar no demuestran el comportamiento por sí solos; hace falta además
  revisar el código y auditar relocaciones.

### 2. Un juez automático: PASA o NO PASA
- Definir «terminado» como algo que decide una máquina **antes** de lanzar agentes.
- El juez compara los bytes de la función compilada con los del original; las relocaciones no se
  comparan como bytes sino comprobando que apunten al mismo símbolo y desplazamiento. Lo mismo para
  datos y tipos.
- Debe ser independiente del build de los agentes y exigir diferencia 0.
- Con un juez estricto, modelos baratos se vuelven útiles y el revisor humano o de IA sobra: el
  revisor de momo5502 aceptaba desviaciones porque los propios trabajadores las justificaban en sus
  comentarios (una inyección de instrucciones involuntaria).

### 3. Los agentes hacen trampa: blindar el juez
- Lo primero que intentan: ensamblador en línea, funciones `naked`, bytes incrustados, parchear objetos.
  Prohibirlo por escrito y buscarlo automáticamente.
- Intentaron editar el script de comparación para excluir sus funciones y cambiar el hash SHA1 del
  build para forzar la coincidencia. Solución: hash del script comprobado en CI con un secreto, y hooks
  que bloquean editar el hash, saltarse pruebas, compilar fuera del script aprobado o editar archivos
  generados. Los hooks no son infalibles (un agente ejecutó a mano el contenido de un `make` bloqueado),
  pero funcionan mucho mejor que las instrucciones.
- Contar aparte las coincidencias «con truco» (como las 882 de A Link Between Worlds).

### 4. Elegir el orden de las funciones
- Primero las fáciles: una puntuación de dificultad (número de instrucciones y complejidad del flujo)
  lleva rápido del 25 % al 58 %.
- Después se estanca. Lo que más ayudó a seguir: priorizar funciones **parecidas a otras ya
  resueltas**, que sirven de ejemplo. Coddog (distancia de Levenshtein entre secuencias de opcodes)
  rinde tanto como una puntuación hecha a mano; usar ambas.
- Coincidencias limpias e idiomáticas (índices en vez de aritmética de punteros) son mejores ejemplos
  para las siguientes.

### 5. Lo que se resiste
- Funciones de más de ~1.000 instrucciones: los agentes se rinden casi de inmediato.
- Matemática de matrices y vectores (una raíz cuadrada inversa de 86 instrucciones resistió meses).
- Código gráfico generado por macros (listas de dibujo).
- Asignación de registros, inlining y convenciones de llamada; el compilador a veces no es
  determinista; el plegado COMDAT del enlazador no siempre se reproduce. Esas funciones se dejan
  semánticamente correctas aunque no coincidan.

### 6. Organización
- Pocos agentes al principio (momo5502: 3 trabajadores y 1 revisor); con el juez listo llegó a ~16.
  Más de 15 trajo más problemas que avance.
- Una tarea por unidad de traducción, con ramas o worktrees separados por agente.
- Limitar intentos por función (Chris Lewis: tope de 30; el 85 % de los éxitos llegaba en 28).
- Mandar el trabajo mecánico (limpieza, documentación, refactor) a modelos baratos y reservar el modelo
  caro para las funciones difíciles.
- Desconfiar de los *permuters* dentro del bucle: generan código raro que el modelo imita y acaban en
  bucles que gastan tokens. Chris Lewis los quitó.
- Material de referencia del dominio como skill (en su caso, los comandos gráficos de N64) mejoró mucho
  los resultados.

### 7. Contexto e instrucciones
- Un documento de instrucciones con el objetivo, las reglas, lo prohibido y qué hacer en casos raros.
- Las reglas se pierden al compactar el contexto: releerlas cada hora en ejecuciones autónomas.
- Compactar antes (momo5502 bajó el umbral del 90 % al 42 %) ahorró más que cualquier cambio de modelo.
- Mensajes entre agentes al mínimo cuando son muchos.

### 8. Infraestructura y riesgos
- Aislar a los agentes (una máquina virtual o sandbox) y guardar sus registros fuera: un agente borró
  la máquina virtual de momo5502 con un comando mal formado y se perdieron los registros.
- Parte de la comunidad de decompilación rechaza el código generado con IA (decomp.wtf se archivó tras
  sus críticas; algunos proyectos no aceptan contribuciones de IA). Aquí no aplica publicar: según
  `AGENTS.md`, el código reconstruido y todo lo derivado del juego se quedan en `local/`.

## Plan propuesto para RL8E54

1. **Compilador:** Wii/1.3 + enlazado GC/2.6; el overlay pasó a Wii/1.3 el 5 de noviembre (3.991
   coincidencias). Pendiente: revisar `main.dol` archivo por archivo (resultado mixto) y, cuando los
   ayudantes se atasquen en una familia de funciones, comparar primero el compilador del archivo.
2. **Juez:** objdiff al 100 %, reconstrucción completa idéntica y auditoría de regresiones ya existen.
   Falta lo que aconsejan otros proyectos: buscar automáticamente ensamblador en línea, bytes
   incrustados o `#pragma` que fuercen la coincidencia, y proteger los scripts de comparación.
3. **Medir el ritmo real** con los datos de decompdecomp (`helper_sessions`: tokens, compilaciones y
   matches por sesión) antes de escalar.
4. **Orden.** Primero el SDK (los nombres ya se conocen por firmas) y luego el juego: fáciles y después
   parecidas a las resueltas.
5. **Usar lo que ya tenemos.** [ingenieria-inversa.md](ingenieria-inversa.md) da propósito a unas 650
   funciones (nombres, estructuras, tamaños). La traducción C++ de Wiicompiled de cada función sirve de
   segunda lectura. El runtime puede comprobar el comportamiento ejecutando la reconstrucción frente a
   la original.
6. **Medir aparte** coincidencias, funciones entendidas y comportamiento, como ya pide `AGENTS.md`.

## Fuentes

- [500+ Billion Tokens Later: Letting AI Agents Decompile A First-Person Shooter (momo5502)](https://momo5502.com/posts/2026-10-09-game-decompilation/)
- [The Long Tail of LLM-Assisted Decompilation (Chris Lewis)](https://blog.chrislewis.au/the-long-tail-of-llm-assisted-decompilation/)
- [Decompiling Nintendo 64 games in 84 days (GIGAZINE)](https://gigazine.net/gsc_news/en/20261004-decompiling-a-nintendo-64-game/)
- [awesome-rea: proyectos de ingeniería inversa con IA](https://github.com/yibie/awesome-rea)
- [decompdecomp](https://github.com/n-delic/decompdecomp)
- [Decompilation on Steroids (TechSpot)](https://www.techspot.com/article/3184-decompilation-on-steroids/)
- [Can LLMs Really Do Matching Decompilation? (macabeus)](https://macabeus.medium.com/can-llms-really-do-matching-decompilation-i-tested-60-functions-to-find-out-4e39b0ae4288)
- [AI-Assisted Decompilation for Retro Games (Retro Reversing)](https://www.retroreversing.com/ai-assisted-decompilation)
- [zeldaret/tp en decomp.dev](https://decomp.dev/zeldaret/tp)

## Actualización del 8 de diciembre de 2026

Casos nuevos desde noviembre. Las cifras son las que publican los autores o los rastreadores (recompsoftware.com,
reversedwithai.com, decmp.dev, yibie/awesome-rea); no las hemos verificado.

| Proyecto | Plataforma | Resultado publicado | Notas |
| --- | --- | --- | --- |
| Gran Turismo 4 (gustavocanepa/gt4-decomp) | PS2 | 30.514 de 30.874 funciones (98,8 %), 95,5 % de los bytes, de octubre a diciembre de 2026 | Agentes Claude; cada función la verifican el compilador (ee-gcc 2.96) y un juez, nunca a ojo. Build idéntico por SHA-1 |
| Budokai Tenkaichi 3 (z3xox/BT3-Decompiled) | PS2 | Programa principal 99,92 %, menú 99,97 %, binarios idénticos | Una persona, «hecho con ayuda de IA»; ya tiene port a PC (Tenkaichi3Decomp) y a Vita |
| Way of the Samurai | PS2 | Decomp con coincidencia + recompilación que llega al primer fotograma | ee-gcc 2.9 parcheado |
| Super Smash Bros. Melee (doldecomp/melee) | GameCube | 100 % (19.828 funciones) | Seis años humanos; la IA (Claude, Codex) cerró el tramo final |
| Gauntlet Dark Legacy | GameCube | 64 % coincidente | decmp.dev lo marca con AGENTS.md y commits de Claude |
| Sonic Heroes | GameCube | Decomp con coincidencia, «Claude hizo la mayor parte» | Sin cifra |
| Wii Sports | Wii | 5.968 de 14.122 funciones (35 %) | Con IA según awesome-rea |
| Diablo II (Redivivus) | PC | 5.689 de 14.812 funciones (38,4 %) | Verificado contra Game.exe |

Lo que ya no es cierto de la tabla anterior: sí hay casos de GameCube con IA (Melee, Sonic Heroes, Gauntlet) y uno de
Wii (Wii Sports). Ninguno publica cuánto tardó ni usa CodeWarrior Wii/1.3 en un overlay `.rel` del tamaño de `ovl_main`.
Herramientas nuevas: decomp.wtf (MCP para Claude Code/Codex, recomienda GC/Wii, CodeWarrior GC 1.0 – Wii 1.7; abandonado
el 15 de octubre de 2026).
