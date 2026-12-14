# Launcher y controles

*English version: [en/launcher-controls.md](en/launcher-controls.md)*

La build local conserva el fondo, los colores y los botones brillantes del launcher original. Vídeo, Audio, Controles e Interfaz se abren mediante sus pestañas; Mods y Herramientas conservan su entrada desde el menú principal.

## Diseño adaptable

El panel de ajustes usa el marco dibujado del fondo solo cuando la ventana tiene una proporción cercana a 16:9. Con otras proporciones (ventanas estrechas, altas o 4:3) el panel ocupa la ventana sobre el fondo desenfocado, en lugar de quedar encajonado. Las listas largas se desplazan y la paginación se recalcula al cambiar el tamaño. Las ventanas emergentes se centran al abrirse.

## Uso con mando

- **Menú principal:** cruceta o stick para elegir, Cruz/A para entrar.
- **Listas de ajustes (Vídeo, Audio, Interfaz, Mods):** arriba/abajo eligen la fila (resaltada en naranja); izquierda/derecha o Cruz cambian su valor; L1/R1 cambian de pestaña; L2/R2 pasan de página; Círculo/B vuelve. En ventanas estrechas, Triángulo/Y abre la explicación del ajuste. La barra inferior muestra estas teclas.
- **Controles:** la cruceta mueve el foco por la cuadrícula; Cruz asigna; L1/R1 y Círculo igual que arriba.
- Aceptar y Volver no se repiten al mantenerlos, así que entrar en una pantalla con Cruz no cambia también el primer ajuste.
- El launcher escucha todos los mandos conectados, no solo el primero que lista SDL (DS4Windows expone el mando físico y su gemelo Xbox virtual).
- Con teclado: flechas o WASD, Enter para cambiar, Q/E para pestañas, Esc para volver.

## Controles (estilo Dolphin)

`Ajustes > Controles` es una sola pantalla con grupos, como el diálogo de mando de GameCube de Dolphin:

- **Cabecera:** Jugador (1–4), Dispositivo (mandos conectados o Teclado y ratón), Nombres de botones (automático, PlayStation o Xbox) y Predeterminado. Se reparte en 4, 2 o 1 columnas según el ancho.
- **Grupos:** Botones (A, B, X, Y, Z, START), Cruceta, Stick principal, Stick C, Gatillos (L, R, L analógico, R analógico) y Opciones. Se reparten en 4, 3, 2 o 1 columnas según el ancho; si no caben, la zona se desplaza.
- **Asignar:** clic (o Cruz/A/Enter) en una asignación. El botón se vuelve naranja y espera a que se suelte la entrada anterior; después acepta la nueva. Esc, otro clic en el mismo botón o 8 segundos sin entrada cancelan sin cambiar nada. Clic derecho quita la asignación de un botón o tecla.
- Los botones del juego aceptan botones, gatillos o direcciones de stick del mando. Las direcciones de los sticks y los gatillos analógicos aceptan un eje o un botón. Con Teclado y ratón, también teclas y botones del ratón. Los duplicados entre botones principales se intercambian.
- **Sticks:** cada grupo muestra una puerta octogonal con la zona muerta y la señal que recibe MLB, usando `PADRead` y la misma conversión a los rangos de GameCube del port (87/74, normalizados por MLB entre 88/64). Debajo, zona muerta y sensibilidad. Una sensibilidad menor de 1 suaviza la respuesta cerca del centro; una mayor de 1 la acelera. Ambas conservan el recorrido completo.
- **Probar sticks** (en Opciones) evita que los sticks muevan el menú mientras se prueban; Esc u OPTIONS termina.

### Diagonales al fildear

Un stick moderno es redondo: a fondo en diagonal da unos `(60, 61)` en la escala de GameCube, y con eso el fildeador camina. El teclado (por ejemplo W + D) da `(87, 87)` y corre. Mientras controlas a un fildeador, el runtime lee el stick principal de ese mando como un cuadrado: misma dirección, y en cada eje el recorrido total del stick. Una diagonal a fondo llega así igual que con el teclado, y el fildeador corre. Las direcciones rectas y la inclinación parcial no cambian, así que se puede seguir caminando.

Solo se aplica mientras el juego usa el control de fildeo de ese mando. Al batear, al pitchear y en los menús el stick sigue igual, y **Probar sticks** muestra la señal normal. Parche `tools/patches/wiicompiled-mlb-fielding-diagonals.patch`; prueba `mlb_fielding_stick_tests`. Detalles en `docs/ingenieria-inversa.md` (sección 9, «Mandos»).

## Volver y cierres

Volver (Esc, Retroceso, K o Círculo/B) solo cuenta en el fotograma en que se pulsa y nunca se repite. Así, la pulsación que cierra un desplegable o cancela una captura no cierra también la página de ajustes. Antes, mantenerla un instante provocaba esos cierres en cadena.

## Idioma

El launcher está en español o en inglés. Por defecto usa el idioma de Windows: español si Windows está en español e inglés en cualquier otro caso. Para cambiarlo: **AJUSTES > INTERFAZ > IDIOMA / LANGUAGE** (Automático, Español o English). El cambio se ve al momento y se guarda en `Config.toml` (`[ui] language = "auto" | "es" | "en"`); el Setup y el Texture Studio usan el mismo ajuste.

**AJUSTES > INTERFAZ > MODO DESARROLLADOR** (No por defecto) muestra herramientas para probar: el menú **Developer** en la barra de F10 (ranuras de estados guardados con su hora, guardar, cargar y liberar la memoria) y las teclas **F5** (guardar estado), **F7** (cargar) y **F6** (cambiar de ranura, 1–3). Un estado guardado solo dura mientras el juego siga abierto. Se aplica al momento y se guarda en `Config.toml` (`[debug] developer_mode`). Detalle en `docs/depuracion.md` («Estados guardados»).

## Mejoras

**AJUSTES > MEJORAS** reúne lo que el juego de la Wii no tiene: cambios en cómo se juega o en lo que ofrece. Lo gráfico (FSR, filtrado, MSAA) se queda en VIDEO porque no cambia el juego, solo cómo se ve.

- Cada mejora empieza como en la Wii: apagada, o en su valor original, hasta que la cambies.
- Las que todavía están probando los jugadores llevan la etiqueta **EXPERIMENTAL**, y su ayuda pide avisar en GitHub Discussions o en un issue si algo falla. Cuando se hayan probado bastante, pierden la etiqueta y se quedan aquí.

## Temporadas (modo Temporada)

**AJUSTES > MEJORAS > TEMPORADAS** (experimental) decide cuánto dura el modo Temporada: **10 (original)**, que acaba tras la temporada de 2017 como en la Wii; **20**, que sigue hasta 2027; o **Sin límite**, que no acaba nunca. Se guarda en `Config.toml` (`[season] max_seasons = 10 | 20 | 0`; 0 es sin límite).

- Con 20 o sin límite, una partida que el juego original ya dio por terminada (tras la temporada 10, que repite el final al cargarla) sigue en 2018.
- Una partida que ya pasó del tope elegido sigue igual, para no estropearla: una de más de 10 temporadas sigue con 20, y una de después de 2027 sigue sin límite.
- El juego guarda 10 años de finanzas y de registros de los equipos; los años 11 a 20 van en la parte libre del final del archivo de la partida (`pm3usse<hueco>.dat`). Con 10, la partida queda igual byte a byte que la del original.
- **Sin límite:** las tablas del juego guardan 20 años. Al acabar cada temporada a partir de 2027, el año más antiguo sale de ellas y se guarda en un archivo de temporadas viejas dentro de la misma partida (caben unas 34; después se descarta la más antigua). Las pantallas del juego muestran los 20 años más recientes, con el año real y los días de la semana de ese año.
- El texto de la despedida del final dice «10 years» aunque hayan pasado 20.

**Retiros y draft en partidas largas** (más de 10 temporadas, en Temporada y en MLB Life) no están en el launcher: se cambian dentro del juego, en SYSTEM > OPTIONS > SEASON SETTINGS. RETIRE AGE (35 a 50, **45** por defecto): todo jugador de esa edad o más se retira al acabar la temporada, hasta el tope de RETIRE LIMIT. RETIRE LIMIT (**80-90** por defecto, Original (no recomendado), 100, 120, 150, 200 o No Limit): cuántos se retiran por año, la mitad bateadores y la mitad lanzadores, primero los que tienen la edad de retiro y luego el sorteo del juego; con «80-90» el tope se sortea cada año, y con Original se retira como en la Wii (16-24, sin edad de retiro). Ningún equipo baja de su mínimo de bateadores o lanzadores (lo decide el juego). DRAFT ROUNDS (1 a 10, **3** por defecto): rondas del draft de junio (el original tiene 2; la pantalla rotula de 1st a 10th ROUND); la camada tiene al menos 100 prospectos (rondas × equipos + 10). Cada novato necesita un id libre del juego, y esos ids los devuelven los retiros: si hay pocos, la camada es menor y se juegan solo las rondas que alcanza a llenar (para 10 rondas, unos 300 novatos por año, hacen falta unos 300 retiros por año: RETIRE LIMIT en 200 o No Limit). Se guardan en `Config.toml` (`[season] retire_age`, `retire_limit` = 90, 0 original, 1 sin límite o el número, `draft_rounds`).

Detalles en `docs/ingenieria-inversa.md` («Año de la temporada») y `docs/superpowers/plans/2026-10-19-season-20-build.md`.

## DH en ambas ligas (Temporada y MLB Life)

**AJUSTES > MEJORAS > DH EN AMBAS LIGAS** (experimental): el bateador designado en todos los partidos del modo Temporada y de MLB Life, como en las Grandes Ligas desde 2022. El juego original solo lo usa en los estadios de la Liga Americana; en los de la Nacional batea el pitcher. Se guarda en `Config.toml` (`[season] universal_dh = true`).

- Solo cambia el modo Temporada y MLB Life. Exhibición tiene su propio ajuste de DH y lo respeta.
- Un paquete de temporada con `dh = "both"` en su `mod.toml` lo activa aunque aquí esté en No (`docs/mods.md`).
- Vale para la partida que se esté jugando: no se guarda en ella.

Detalles en `docs/ingenieria-inversa.md` («DH en ambas ligas»).

## Ligas 15 y 15 (Temporada y MLB Life)

**AJUSTES > MEJORAS > LIGAS 15 Y 15** (experimental): Houston pasa a la División Oeste de la Liga Americana, como desde 2013, y las dos ligas quedan con 15 equipos. Se guarda en `Config.toml` (`[season] modern_leagues = true`).

**AJUSTES > MEJORAS > REGLA OHTANI** (experimental): con DH, un pitcher abridor también puede ser el bateador designado y seguir bateando cuando deja el montículo, como en las Grandes Ligas desde 2022. En la alineación, en **PITCHER**, pon de abridor al jugador que está de DH (por ejemplo Ohtani): queda en los dos puestos y el abridor que tenía el equipo pasa al bullpen. Al cambiar luego de pitcher, el jugador sigue de DH. Sirve en todos los modos con DH. Además, al crear un pitcher en MLB Career, al elegir **Pitcher** el panel pregunta **Select Second Position**: elige una posición del campo (o **None**) y el jugador nace con esa segunda posición (aptitud 5 de 7), como los jugadores de dos vías de Pawapuro. Cuando el juego arma la alineación solo (modo Temporada, MLB Life, los equipos de la CPU), un pitcher de dos vías (aptitud 4 o más en alguna posición del campo, o con bateo de bateador, como el Ohtani de los rosters actualizados) sale de **DH** los días que no abre, y de P y DH a la vez el día que abre. En MLB Life, con tu jugador de dos vías (pitcher con segunda posición), en la lista de entrenamiento **X** cambia entre los ejercicios de pitcher y los de bateador (la barra de abajo lo indica: «X CHANGE»); los días que pitcheas el juego te evalúa y te hace crecer como pitcher, y los días que solo bateas, como bateador. Abres cada cinco partidos de tu equipo según su calendario (los días libres no cuentan; si estás lesionado, ese turno se salta), también sin DH bateando de pitcher, y los demás partidos eres el DH. En el menú de MLB Life, **X** cambia el panel de abajo entre tus números de pitcher (ERA, W-L, K, SV) y los de bateador (AVG, HR, RBI, SB); la elección dura hasta el día siguiente. En el entrenamiento, el panel de abajo muestra tus habilidades de bateador cuando eliges los ejercicios de bateo. Para cambiar de rol, habla con el mánager (FREE › CHAT › STAFF › MLB Manager › **About my two-way role.**): **Two-way player**, **Batter only** (DH todos los partidos, nunca lanza) o **Pitcher only** (abre cada cinco partidos sin batear y no juega los demás). Se guarda en la partida y se puede cambiar cuantas veces quieras. Se guarda en `Config.toml` (`[season] two_way_player = true`).

- Vale para las temporadas nuevas del modo Temporada y las carreras nuevas de MLB Life; las partidas ya empezadas siguen como estaban.
- Con 15 y 15 el generador de calendarios del juego deja calendarios desiguales (de 142 a 162 partidos por equipo), así que el runtime usa uno propio con el formato de las Grandes Ligas desde 2023: 162 partidos por equipo, 13 contra cada rival de división (52), 6 o 7 contra el resto de la liga (64) y 46 de interliga (3 contra cada equipo de la otra liga y 4 contra el rival natural: Yankees–Mets, Cubs–White Sox, Dodgers–Angels…), en series de 2 a 4 partidos, unos 81 en casa, del 25 de marzo a finales de septiembre. Las fechas y los cruces no son los del calendario real de un año: para eso, un paquete de temporada con `schedule/<año>.csv`.
- Un paquete de temporada con `[divisions]` usa sus divisiones aunque aquí esté en No (`docs/mods.md`).
- Con Start (en vez de Quick Start), la pantalla Custom League se abre ya en 15/15 y deja confirmar 15 y 15 (el juego original solo admite ligas pares). Si cambias ahí la distribución y la confirmas, se juega la tuya; la mejora solo cambia las ligas de 2008 tal cual.

**Equipos de Success en Exhibition y Temporada** (siempre activos desde el 13 de diciembre de 2026; antes era la opción AJUSTES > MEJORAS > EQUIPOS DE SUCCESS EN EXHIBITION): los diez equipos del modo Success (Green Apples, Golden Apples, Burgers, Mach Socks, Aegis, Wild Jokers, Gigantes, Guava Strawberrys, Mon Mon Monkeys y Galaxy Sharks) se pueden elegir en Exhibition, con su logo, su nombre, su uniforme y los jugadores del disco: Marvin, Sittch, Frank y Tom en Green Apples, la estrella de cada rival y sus compañeros; el resto del roster (hasta 25) son genéricos con nombres del tema de cada equipo. Salen en una fila propia al final de la cuadrícula, después de las 32 casillas de Arrange, así que no ocupan ningún hueco de Arrange. También salen en **Temporada** (Start › Major League Mode › ENTER ARRANGE TEAM, después de Arrange 32: se cambian por un equipo de MLB como un equipo Arrange y juegan con su nombre corto, logo, uniforme y jugadores, en su estadio: Green Apples en el GreenApples Stadium, Golden Apples en el GoldenApples Stadium y los demás en el del equipo reemplazado; en Team Entry, **X Stadium Info** sobre uno de ellos abre HOME STADIUM para elegir otro, también los de mods) y en la inscripción de **League**. Marvin, Sittch y los demás personajes salen con su aspecto de Success (peinado, cara y accesorios): el partido carga para eso el pack de modelos de Success. Si Marvin o Sittch están en los dos equipos de las Apples, en el segundo salen como jugadores normales. `[exhibition] success_teams` de `Config.toml` ya no se lee. Las marcas y logotipos PNG propios de Arrange (`UserData/arrange/marks` y `logos`) y los uniformes importados también están siempre activos; `[arrange] custom_marks` ya no se lee.

## Editor de temporada (HERRAMIENTAS)

**HERRAMIENTAS > EDITOR DE TEMPORADA** abre el Editor de temporada en su propia ventana (`docs/season-studio.md`). Desde ahí se ve qué usará una partida nueva del modo Temporada o de MLB Life, se ajusta cada mod (año de inicio, edades del roster, DH y ligas, con «Original» para dejarlo como el juego), se descargan calendarios reales y se ven mes a mes. El pie de **MEJORAS** resume en una línea con qué empezará la próxima partida nueva, porque lo que trae un mod manda sobre esas opciones.

## Actualizaciones (desde v0.1.8)

Al abrirse, el launcher mira en segundo plano si hay una versión nueva en GitHub (el `update-manifest.txt` del último release). Sin conexión o si falla, no pasa nada: **JUGAR** funciona igual.

- **El aviso sale una sola vez por versión:** «Nueva versión vX.Y.Z», la versión que tienes, cuánto se descarga y si es una **actualización rápida** (se vuelve a traducir el juego y se recompila solo lo que cambió: un par de minutos) o **completa** (se vuelve a traducir y compilar todo el juego, como al instalar). **Novedades** abre las notas del release (su Discussion).
- **Sí:** descarga solo las partes que cambiaron, compila la versión nueva al lado de la instalada y, al terminar, el launcher se cierra, cambia de versión y el juego se abre solo en la nueva. Tus partidas, ajustes y mods no se mueven. Mientras tanto se ven el paso, los MB descargados y una barra; **Cancelar** (o cerrar el launcher) lo para todo y deja jugable la versión de antes. Solo en los últimos segundos, cuando ya cambia de carpeta, deja de ofrecer **Cancelar**.
- **Si algo falla** (descarga, comprobación o compilación) se ve el error con **Reintentar**; la versión instalada no se tocó. El registro completo queda en `Update\update.log` de la instalación.
- **Antes de decir Sí, cierra el Editor de texturas, de temporada, de callnames y de uniformes** si los abriste desde HERRAMIENTAS: siguen abiertos aunque se cierre el launcher y tienen archivos del juego en uso. Si el cambio de versión no puede hacerse (un editor abierto, un archivo en uso), no se toca nada o se deshace lo hecho: el juego se vuelve a abrir en la versión que tenías y el launcher muestra el error una vez. El registro del cambio es `Update\swap.log` (`Update\rollback.log` para VOLVER A).
- **No:** guarda `[update] notified = "X.Y.Z"` en `Config.toml` y deja una marca naranja «Nueva versión vX.Y.Z» junto a la versión, abajo a la derecha. Al pulsarla se abre el aviso otra vez; **HERRAMIENTAS > BUSCAR ACTUALIZACIONES** vuelve a mirar y lo abre aunque ya hayas dicho que no.
- **HERRAMIENTAS > VOLVER A vX.Y.Z** (aparece tras la primera actualización) vuelve a la versión anterior. Antes pregunta si también quieres **recuperar las partidas de antes de actualizar** (Sí: vuelven las de entonces y lo jugado en la versión nueva se pierde; No: sigues con las de ahora). El launcher se cierra, cambia de versión y se abre solo. Después, la opción pasa a ser **CAMBIAR A vX.Y.Z** (la versión nueva que dejaste, sin pregunta sobre las partidas) y el aviso de esa versión no vuelve a salir solo: queda la marca.
- **Si se cortó la luz a mitad de un cambio de versión**, **REINSTALAR** con el Setup deja el juego completo otra vez (partidas y mods se conservan) y borra lo que quedó a medias (`Staging`, `Rollback.tmp`), así que las actualizaciones vuelven a funcionar.
- **Espacio:** la instalación guarda unos 2 GB para poder actualizarse: la carpeta `Build` (el código fuente del runtime y las herramientas para recompilarlo) y `Previous` (la versión anterior, para VOLVER A). Durante una actualización hacen falta unos cientos de MB más (la descarga y la versión nueva en `Staging`).
- **v0.1.7 y anteriores** no se actualizan solas: instala la v0.1.8 una vez con su Setup (**REINSTALAR** conserva partidas y mods); desde ahí actualiza el launcher. Lo mismo si el aviso dice que esta copia no puede actualizarse sola (botón **Descargar el Setup**).
- **Linux y Steam Deck:** solo se actualizan desde el launcher las instalaciones hechas con un kit en ese mismo equipo (`kit.txt` junto al ejecutable y la carpeta del kit presente): el launcher descarga el kit nuevo y ejecuta `tools/linux/update.sh` (ver `docs/linux.md`). Una copia compilada desde un clon de git, o copiada desde otro PC, ofrece **Descargar el kit**. Registros: `<instalación>.download/update.log` y `<kit>/local/analysis/update-build.log`.

## Guardado

Se mantienen los archivos de mapeo existentes y la sección `[controller]` de `Config.toml`. Los ajustes adicionales se guardan bajo `UserData` en instalaciones portátiles:

- `stick_response.txt`: sensibilidad de ambos sticks por jugador; archivo versionado, con valores predeterminados de 1 si falta o no es válido.
- `launcher_prompts.txt`: familia de nombres de botones elegida.

No se cambia el formato binario de los mapeos existentes. Una dirección de stick asignada a un botón usa el campo `nativeButton` que ya existía en el mapeo de ejes. El parche reproducible es `tools/patches/wiicompiled-launcher-controls.patch`, aplicado después de los parches existentes por `tools/wiicompiled-translate.ps1`.

## Verificación

`tools/test-launcher.ps1` crea una copia portátil privada bajo `local/analysis/launcher-tests/` y ejecuta una prueba breve con un mando virtual SDL. Comprueba:

- cambios de nombres de botones y rechazo del ruido pequeño del stick;
- sensibilidad aplicada por `PADRead` con el recorrido completo;
- captura en el propio botón e intercambio de duplicados;
- dirección de stick asignada a un botón;
- cancelación con Esc;
- desconexión del mando;
- lectura de los ajustes en un proceso nuevo;
- en una tercera pasada, la lista de ajustes con el mando: una fila por pulsación, cambiar con derecha, Cruz mantenida que cambia una sola vez y R1 para la siguiente pestaña.

No inicia una partida ni modifica los ajustes de la instalación del usuario.

El target `mkw_stick_response_tests` comprueba centro, borde de zona muerta, diagonales, respuesta monótona, sensibilidad y extremos. La interfaz se revisó a 640×480, 800×1061, 1280×720 y 1920×1061. Esto no sustituye una comprobación física con el mando del usuario.
