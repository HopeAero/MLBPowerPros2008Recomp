# Traspaso — port de Switch (rama `switch-arm64`), 2026-10-31

Estado para la próxima sesión o IA. Se sobrescribe al cerrar cada tanda de trabajo; el historial está en `git log -p docs/traspaso.md`. Las secciones de abajo son notas por fase de sesiones anteriores.

## Peinados de Pawapuro 2026 en 2008 (22 de diciembre de 2026, rama `release-0.2.1`)

- **Fuente:** `PM_D_EDIT.CHK` del volcado del usuario de Pawapuro 2026 (`D:\Power Pros 2026`), copia privada en
  `local/pp2026/chk/`. Formato en `docs/pp2026-partes.md`. 2008 **sí** tiene pelo como pieza aparte (pack Parts `0x686`, 31 modelos,
  dibujable `C+0xF50`, estilo `C+0x1BA8`, color `C+0x1B94` con 14 texturas RGBA8; ver `local/pp2026/astra-hair-render-report.md`).
  Los peinados nuevos van como modelo extra rígido y el pelo original se oculta (si no, asoma: era la franja oscura).
- **Herramientas** (`tools/pp2026/`, pruebas sintéticas pasan): `pp2026_parts.py` (lista y exporta a OBJ/PNG),
  `hair_pj7m.py` (ajuste a la cabeza de 2008 ×10,108, recorte bajo la visera, PJ7M Up/Middle/Long y `_met`, vista
  previa). Salidas en `local/pp2026/out/`.
- **Runtime:** parche `wiicompiled-head-extra` (último de la cadena), `hle/mlb/head_extra.cpp`: envuelve
  `0x80015C10` y, tras dibujar la cabeza de un jugador normal (`C+0x550`), dibuja un modelo con su matriz final
  (`H+0xC0`). Apagado por defecto; `MLBPP_HEAD_EXTRA=1` dibuja la orejera de prueba y
  `MLBPP_HEAD_EXTRA_PJ7M=<ruta>` un peinado de `hair_pj7m.py`. **Comprobado** en el partido automático (60 s, una
  corrida por modo): el modelo sigue la cabeza de bateador, pitcher y fildeadores, 59,8 fps, p95 17,1 ms igual que sin
  él; con `pM_U_hair_001` el pelo sale bajo el casco del bateador. Con el pelo original oculto (`C+0xF50` se salta en
  el mismo envoltorio) desaparece la franja oscura (`local/pp2026/out/hook/nostock.png`).
- **22/12:** estilo y color por jugador. `MLBPP_HEAD_EXTRA_DIR=<carpeta>` con `01.pj7m`…`21.pj7m` (`hair_pj7m.py pack`)
  reemplaza cada peinado del juego; el jugador conserva su color (paletas `HCOL` en el archivo). Los 139 estilos,
  revisados sin manchas negras ni roturas (`local/pp2026/audit_fit.py catalogue`, `audit_report.py`; hojas en
  `local/pp2026/out/fit2008/`). **Comprobado** en el partido automático: 21 reemplazos, 59,8 fps, p95 17,1 ms
  (`local/pp2026/out/hook/set1_zoom.png`).
- **Falta:** la vista previa del editor (`0x805863A8`), Success y MLB Life en el juego; Middle/Long por distancia (hoy
  siempre Up); **agregar** peinados además de los 21 (el objeto de piezas de `0x806EBADC` tiene tamaño fijo y el estilo
  extra se guardaría aparte); empaquetarlo para jugadores (convertidor desde su propio volcado de 2026).

## PORT SETTINGS: los ajustes del launcher dentro del juego (15 de diciembre de 2026, rama `port-settings`, en curso)

- **Diseño y plan:** `docs/superpowers/specs/2026-12-15-ajustes-en-el-juego-design.md` y
  `docs/superpowers/plans/2026-12-15-port-settings.md`. El registro de avance y las decisiones están en
  `.superpowers/sdd/2026-12-15-port-settings/progress.md`.
- **Parche `wiicompiled-port-settings`**, último de la cadena (después de `wiicompiled-tex-copy-filter` y
  `wiicompiled-present-mailbox`):
  - El modelo de opciones del launcher (`SettingsModel` en `launcher.cpp`) lo usan el launcher y la pantalla del
    juego.
  - La pantalla del juego vuelve a incluir `launcher_settings.inc`, con `Art{}` vacío: panel sin marco y con todas
    las pestañas menos HERRAMIENTAS.
  - Se abre con F1, Guide o L3 + R3 (Vista+Menú filtraba un botón al juego) (`port_settings.h`, enganchado en `settings_overlay::HandleEvents`/`Draw`).
  - `port_settings_logic.h` dice cuándo se aplica cada opción (Ahora / Próximo partido / Temporada nueva / Al
    reiniciar); las de «Ahora» las vuelve a leer `settings_overlay::ApplyLiveSettings()`.
  - Al cerrar con cambios que piden reiniciar, ofrece «Reiniciar ahora / Más tarde / Volver».
  - «Volver al launcher» (Vista / F2) relanza el juego con `WIICOMPILED_FORCE_LAUNCHER=1`.
  - El aviso de la primera vez dura 6 s y después escribe `[ui] settings_hint_shown`.
  - Test: `mkw_port_settings_tests` y `mkw_runtime_config_tests`.
- **Probado en PC** (teclas reales; capturas en `local/tmp/season`):
  - Se abre con F1, en el menú y en un partido.
  - FSR y Forzar 16:9 cambian en vivo.
  - Al cambiar MSAA aparece el diálogo de reinicio; también se probó el diálogo de volver al launcher.
  - Cambiar el idioma reconstruye la pantalla en la misma pestaña y fila.
  - El aviso sale una sola vez.
  - El launcher queda igual píxel a píxel (`local/analysis/port-settings/before` y `after3`) y
    `tools/test-launcher.ps1` pasa.
- **Límites:**
  - No hay pausa real: la pantalla y el juego se dibujan en el mismo hilo del invitado, así que solo se bloquea la
    entrada y un partido sigue corriendo detrás.
  - Sombras, público, cámara de jugada y reflejos los lee `gfx_options.cpp` una sola vez, así que van «al
    reiniciar».
  - Guide y Vista+Menú no se probaron con un mando físico.
- **Botón 13 del menú principal** (`hle/mlb/mainmenu_port.cpp`, 10 natives nuevas, máscara de A en `two_way.cpp`):
  - PORT SETTINGS va centrado en una 4.ª fila. Abajo desde la fila 3 entra, arriba vuelve al botón de origen y A
    abre la pantalla.
  - Las filas suben y los botones se escalan a 0,8.
  - La etiqueta es provisional: repinta la celda DISPLAY STYLE del atlas con `season_glyphs.inc`.
  - Probado con capturas en 16:9 y 4:3, entrando y saliendo de Exhibition y Shop. Los detalles están en
    `local/analysis/mainmenu-button/implementacion.md`, y la ingeniería inversa en `docs/ingenieria-inversa.md`
    («Menú principal»).
  - `port_settings::Open()` solo deja una petición, que `Draw()` atiende (un solo hilo).
- **Decomp:** `fn_1_CF4F0` (armado) al 93,6 % y `fn_1_CE758` (cuadro) al 89,4 %, con las paredes clasificadas en la
  base. Se exportaron al repo privado (commit `066bdc2`, rama `decomp-setup-new-device`).
- **Falta:**
  - El arte de Gemini para la etiqueta: el usuario lo deja en `tools/assets/mainmenu_port_settings.png`, y un script
    lo pasa a `mainmenu_port_label.inc`.
  - El brillo periódico y el bamboleo de la etiqueta del botón 13.
  - La revisión final y el commit (con permiso).

## Fondo borroso bajo los carteles y el marcador de outs (14 de diciembre de 2026, sin commit)

- **Causa:** el juego pasa el filtro vertical 10/43/10 a todas sus copias a textura (las de 512 × 480 en cada cuadro
  y las de 128 × 64 de los carteles), y luego las redibuja sobre el campo. «Disable copy filter» (activada por
  defecto) solo llegaba a `GXCopyDisp`.
- **Arreglo:** parche nuevo `wiicompiled-tex-copy-filter` (último de la cadena): `GXCopyTex` respeta la opción, como
  Dolphin. La cadena reconstruida es igual al árbol de trabajo y la comprobación inversa del parche pasa. El partido
  automático corre a 60 FPS.
- **Falta:** que el usuario lo confirme en una jugada con la cámara de fildeo que maneja él (F10 → Graphics →
  «Disable copy filter» para comparar). Después: commit, `roadmap.json` y publicar la página.

## Tearing en pantalla completa (15 de diciembre de 2026, sin commit)

- **Causa:** Aurora nunca activa V-Sync y en D3D12/D3D11 presentaba en `Immediate` (tearing en pantalla completa;
  con `wiicompiled-frame-pacing` la línea de corte queda fija a 7,5 ms del refresco). Reporte de un tester.
- **Arreglo:** parche `wiicompiled-present-mailbox` (último de la cadena): `Mailbox` primero en todo salvo Metal.
  No bloquea (el juego no queda atado al monitor) y muestra el último cuadro entero en cada refresco.
- **Medido** (partido automático, `MLBPP_PRESENTLOG=1`): log «present mode Mailbox», 59,9 FPS, fase 7,6 ± 0,3 ms.
- **Falta:** confirmación visual en pantalla completa (usuario o tester); OpenGL no ofrece Mailbox y sigue en
  `Immediate`.

## Contratos de MLB Life, estadios de mods en Temporada, Success y Arrange siempre activos, códigos AR (12–14 de diciembre de 2026)

- **Cadena:** `wiicompiled-action-replay` (traído de `main`, PR #16) va ahora antes de `wiicompiled-minor-leagues`,
  que se regeneró encima con `local/tmp/regen_patch.sh` (la cadena completa reconstruida = árbol de trabajo, reverse
  check limpio). Natives nuevos o quitados obligan a `emit-build-shards` antes de compilar (ver `docs/trampas.md`).
- **Contratos de MLB Life** (`season_contracts.cpp`, `options_row.cpp`): fila CONTRACTS en el SYSTEM de Life
  (Original / The Show / Modern, `[life] contract_years` / `contract_salary`, diseños de 10 y 14 filas, izquierda y
  derecha como las filas del juego). Renovación y agencia libre hasta 15 años con tope de 65.000 (miles); años según
  edad y rendimiento (`LifeOfferYears`). Probado con las partidas del usuario (copias en
  `local/analysis/life-renewal/nand` casilla 2 y `local/analysis/life-fa/nand` casilla 3). Los natives que envuelven al
  original guardan y devuelven su `r3` (el error de $0 / 0 años).
- **Calendario de Life de noche:** `life_calendar.cpp` (`0x809BAFA4` devuelve 1) deja saltar días con partido o turno
  de noche.
- **Estadios de mods como estadio de casa** (`arrange_stadium.cpp`, `new_stadiums.cpp`, `stadium_banner.cpp`): HOME
  STADIUM de Arrange añade los estadios de los mods activos con su nombre (`mods::StadiumNameRow`, 256 × 32) y su
  foto; la elección del hueco va en el bloque de Arrange de la partida principal (versión 4, `0xD2A00`); al crear la
  temporada el hueco de Temporada guarda el mod en `<partida>.stadiums` y `GetStadiumFiles` carga el mod en los
  partidos de casa. TEAM STADIUM de Original Team muestra el nombre del mod (`0x8059B488`).
- **Equipos de Success** (siempre activos, sin opción en MEJORAS): X Stadium Info en Team Entry abre HOME STADIUM
  para el equipo (hueco falso, elección en `UserData/arrange/success_stadiums.txt`); por defecto Green Apples en el 35
  y Golden Apples en el 36. Icono y nombre correctos en Team Entry y Team Select (`0x80BE1070`, `0x80BE123C`).
- **Marcas y logotipos PNG de Arrange:** siempre activos, sin opción en MEJORAS (el juego crea las carpetas).
- **Decomp** (repo privado subido): `fn_1_63BED8`, `fn_1_69ED24`, `fn_1_5FE4B0`, `fn_1_5FE3E8`, `fn_1_5D4CEC`,
  `fn_1_52E48` al 100 %; notas en la app para las abiertas.
- **Sondas:** `local/analysis/arrange-stadium/` (`boot_arrange.sh`, `pick_polo.sh`, `season_polo.sh`,
  `to_office.sh`, `home_game.sh`, `team_entry.sh`, `success_pick.sh`, `success_season.sh`); `live.py` acepta
  `LIFECONTRACTS=años,sueldo`; el benchmark acepta un número de estadio (`WIICOMPILED_MATCH_BENCH_STADIUM=35`).
- **Falta:** probar el Expansion Team de MLB Life en HOME STADIUM; un partido con códigos AR; la Switch con la
  cadena nueva.

## Ligas AA y A, crecimiento, contratos largos y cabecera (11 de diciembre de 2026)

- **Parche nuevo `wiicompiled-minor-leagues`** (último de `tools/wiicompiled-translate.ps1`; generado sobre la cadena
  limpia sin rebind con `local/tmp/mkpatch.sh`: t0 = cadena, t1 = t0 + rebind; la cadena completa reconstruida desde
  cero deja t1 igual al árbol de trabajo). Archivos: `minor_league.{h,cpp}`, `minor_league_ui.cpp`,
  `minor_labels.inc`, `season_growth.cpp`, `season_contracts.cpp`, `season_header.cpp`, `menu_label.inc`, test
  `mkw_minor_league_tests`, y ganchos en `nand_isfs.cpp`, `nand_api.cpp`, `season_cap.cpp`, `season_schedule.cpp`,
  `season_draft.cpp`, `game_heaps.cpp`, `options_row.cpp`, `runtime_config.h`, `vi.cpp`. Seis immediates nuevos en
  `config/wiicompiled/rl8e54.yml` (contratos): hace falta volver a traducir (`wiicompiled-translate.ps1` sin `-Fresh`,
  ~1 min). `wiicompiled-season-retire.patch` lleva además el arreglo del nivel tras un movimiento (10/12).
- **AA y A** (diseño en `docs/roadmap/aa-a.md`): almacén nativo `<partida>.minors`, draft a A (picks del usuario con
  ids fantasma), la CPU baja a AA en vez de liberar, ascensos y retiros anuales; pantalla de plantilla (264) con
  pares MLB|AAA → AAA|AA → AA|A (L/R, «L R Level Change» en la barra, rótulos AA/A pintados, ficha del jugador y panel
  MLB correctos en todos los pares, ayuda con 3.ª página).
- **Crecimiento:** el juego hace crecer a la CPU (`fn_1_5FB3F0`) y al usuario (`fn_1_688128`), nunca a AA/A. AA y A
  usan la regla de la CPU en el mismo momento (nativo de `fn_1_5FB384`), y `fn_1_5FB9B8` es nativa con sus tres fallos
  corregidos para todos (decisión del usuario). `MLBPP_MINORS_GROW_TEST=N` hace N pasadas al abrir la plantilla.
- **Contratos** (fila CONTRACTS de SEASON SETTINGS: Original 5/30.000, The Show 15/35.000, Modern 15/65.000;
  `[season] contract_years` / `contract_salary`): diálogo hasta 15 años y 65.000 con el botón de años de dos
  casillas, renovación nativa (`fn_1_5C7868`) con tope configurable, tope de MLB Life. La CPU sigue en 1–5 años.
- **Oficina (212):** L alterna la cabecera MLB/AAA ⇄ AA/A («L Change» en la barra); el elemento de Commands dice
  «MLB/AAA/AA/A» (arte de ChatGPT, `tools/menu_label.py`) y la secretaria «Move players between MLB, AAA, AA and A.».
- **Probado** (capturas, sondas a `WIICOMPILED_PROBE_SPEED=4`): draft a A, guardar y recargar `.minors`, movimientos
  entre niveles, ficha, crecimiento de prueba, renovación de 15 años y 65.000 guardada en la tabla A, opciones,
  cabecera, textos. **Falta:** el crecimiento en un cambio de fase real (y que respete PLAYER IMPROVEMENT), MLB Life
  (AA/A, crecimiento, sueldo), un ciclo de temporada seguido, y la Switch (`tools/switch/build-nro.sh` con la cadena
  nueva). Página pública y commit pendientes.
- **Sondas nuevas** (`local/analysis/retire/`): `steps.sh` (teclas con captura), `to_renewal.sh` (renovación del 8/11
  con `goto-date 10-31`), `growth_calendar.sh`, `ui_steps.sh`; `live.py` acepta `CONTRACTS=años,sueldo`.

## Nivel tras un movimiento, contratos en el decomp (10 de diciembre de 2026)

- **Arreglo del juego, siempre activo:** `MLB_MoveLevel_80B9603C` (`season_draft.cpp`, dirección nativa nueva:
  hizo falta `emit-build-shards` antes de compilar). Un jugador fichado o traspasado sube a MLB si el equipo tiene
  menos de 25 y ya 1 pitcher y 9 de posición; antes siempre quedaba en AAA (`fn_1_6209E8`). El pick del draft
  sigue a AAA (marca `g_draftPick` en `MLB_DraftPick_80B57160`). Tope 25 y no el 40 de `fn_1_598A48`: nada vuelve a
  25 al empezar la temporada. Sonda: `local/analysis/retire/move_level.sh` (`DATE=12-01 AFTER=58 ... 362 20`):
  5 a MLB y 2 a AAA del 1/12 al 28/2. **Falta:** probarlo en MLB Life y con un fichaje del usuario.
- **Decomp de contratos** (todo registrado en la app con check y notas, y subido al repo privado): al 100 % el
  diálogo de oferta (`6C46AC`, tope 5 años), renovación, mercado de agentes libres, cupos de la CPU, sueldo (tope
  30.000) y MLB Life. Abiertas con nota: `6C4E80` 90 (campo de años de 1 dígito en `0x80C3A8DC`), `641EC4` 99,
  `5D25F4` 94, `5C74DC` 99. Estudio: `local/analysis/contracts/estudio-contratos.md`.
- **Siguiente:** contratos de hasta 10 años y sueldos hasta 65.535 (fila de Season Settings, también MLB Life);
  después ids atascados y bolsa llena; AA/A.

## Retiros por año y rondas del draft (9 de diciembre de 2026)

- **Pedido:** en SEASON SETTINGS, rondas del draft (el usuario pidió hasta 10), 100 prospectos siempre, y retiros por año con opciones 80-90 (por defecto), Original (no recomendado), 100, 120, 150, 200 y Sin límite; dibujos hechos con IA, no recortados de la fuente del juego. **Decisión del usuario:** reimplementar el draft con un máximo de 4 rondas (10 no caben: la tabla de jugadores de Temporada es de 2000 registros y cada equipo tiene 44 casillas).
- **Cambio del usuario (9/12):** las tres opciones salen del launcher (solo dentro del juego, SEASON SETTINGS; las claves de `Config.toml` siguen) y el draft rotula 1st/2nd/3rd/4th ROUND: la pantalla usa la segunda página para las rondas 2 a 4, así que en la 3.ª y 4.ª sus imágenes (cartel `0x40000464`, píldora `0x400006D8`) apuntan a «3rd»/«4th» pintados en texeles libres del atlas (`tools/draft_ordinals.py`, arte de Antigravity en `tools/assets/draft_*_ordinals.png`).
- **Plantillas y agentes libres (10/12):** el draft no comprobaba el tope de 44 (escribía en el equipo siguiente: la prueba «5 rondas llenas» de antes lo hacía); ahora un equipo de la CPU lleno deja ir a su peor AAA de 30+ y elige, el del usuario pasa; la camada se limita por la bolsa de 500; los no elegidos se dan de baja; en el cierre se retiran agentes libres de 33+ (por edad y salario). Estudio de ampliar la tabla y AA/A: `local/analysis/player-table/estudio.md` + `funciones.c` (la tabla es de 1686, no 2000; AA/A recomendado como almacén lateral nativo). Pendiente: agentes libres jóvenes que nunca firman (la bolsa del tester tiene ~290 jóvenes), decidir con el usuario; el registro por elección está detrás de `MLBPP_DRAFT_PICKLOG`.
- **Arreglos (10/12, reporte del usuario):** la CPU no se veía elegir desde la 3.ª ronda (la pantalla usa la ronda como página; ahora 0/1/2 y 0 solo al armar la lista) y salían prospectos rotos (id 0: la lista de ids libres del juego, `[0x80BA0CD4()]+4`, se agotaba; ahora la camada se limita a ella menos 20 y se descartan los id 0). Comprobado con la partida del tester y 10 rondas configuradas: 186 ids → 166 prospectos, 5 rondas, 145 elecciones distintas, la CPU llena el tablero en cada ronda, rótulos 2nd–5th. La sonda confirma el diálogo mirando la flecha en pantalla (`local/tmp/draft_labels.py`).
- **Hasta 10 rondas (10/12, pedido del usuario):** `kMaxRounds` 10, hasta 320 prospectos; cada draft juega solo las rondas que su camada llena (`prospectos / equipos`, guardado en el gestor) porque la tabla de 2000 jugadores manda (en la partida del tester hay 186 ids libres → 166 prospectos, 5 rondas). Rótulos «3rd» a «10th» (arte de Antigravity en 4 bits + RLE, `draft_ordinals.inc` 212 KB) pintados en un solo hueco del atlas al cambiar de ronda. Riesgo abierto: con 10 rondas entran ~300 novatos por año; los equipos (44 lugares) y la tabla se llenan si los retiros por año no acompañan.
- **Hecho** (parche `wiicompiled-season-retire`, regenerado sobre la cadena limpia; `wiicompiled-save-states` regenerado encima, mismo contenido): renglones RETIRE LIMIT y DRAFT ROUNDS en el juego (`hle/mlb/options_row.cpp`, ayuda propia por renglón), letras de `tools/assets/season_font_sheet.png` (generador de imágenes de Antigravity) cortadas por `tools/season_glyphs.py` en `season_glyphs.inc`; tope anual en `season_retire.cpp` (mitad bateadores, mitad lanzadores; primero los de la edad de retiro); draft de 1 a 4 rondas en `hle/mlb/season_draft.cpp` (detalle en `docs/ingenieria-inversa.md`, «Límites del draft»); claves `[season] retire_limit`, `draft_rounds` (ya no en el launcher). Dos immediates nuevos en `rl8e54.yml` (`0x80B567A0`, `0x80B56228`): hace falta volver a traducir.
- **Probado** con la partida del tester (`local/tmp/draft_test.py 4`, día del draft 14/6/2022): 130 prospectos; el draft termina y vuelve al menú con 120 elecciones (30/30/30/30), todas distintas y con equipo (`[draft] over` en el registro). En la pantalla de elección del usuario, «Exit Without Picking Players» pide confirmar: SÍ está a la izquierda (la sonda necesita ~2 s antes de moverse). Tests `mkw_season_retire_tests`, `mkw_runtime_config_tests`, `mkw_season_cap_tests` pasan.
- **Pendiente:** el resumen del usuario muestra 2 elecciones; ver que los retiros liberan ids para la camada siguiente; MLB Life y Switch sin probar. Sin commit.

## Save states en sesión (9 de diciembre de 2026)

- **Hecho:** parche `wiicompiled-save-states` (último de la cadena): F5 guarda, F7 carga, F6 cambia de ranura (1–3); consola `savestate`/`loadstate`; activo con AJUSTES > INTERFAZ > MODO DESARROLLADOR (`[debug] developer_mode`) o `MLBPP_DEBUG`, que además muestra el menú Developer en F10 (probado con clics reales). Detalle y límites en `docs/depuracion.md` («Estados guardados»). Probado con la partida del tester: menú ↔ Options, en partido, partido ↔ menú, teclas reales.
- **Pendiente:** guardar el estado de los nativos de MLB que viven fuera de la RAM del juego (`season_cap::g_tail`, marcas Arrange) si hace falta cargar entre temporadas archivadas; Linux/macOS/Switch (solo Windows por ahora: usa el bloque `FIBER` de Windows); el estado de la GPU de Aurora.
- **Parche sin commit**; aplica en limpio sobre la cadena y `apply -R --check` pasa en el árbol de trabajo.

## Retiros en partidas largas (8 de diciembre de 2026)

- **Pedido:** jugadores de 58 años que no se retiran (partida del tester, 2022). **Medido:** el juego original retira como mucho 16 por año (dos pasadas por tipo con tope 5/3) y nunca a mayores de 60; en 10 temporadas no se nota, en partidas largas la liga envejece. Detalle en `docs/ingenieria-inversa.md`, «Retiros».
- **Hecho (decisión del usuario):** parche `wiicompiled-season-retire` (último de la cadena): con 20 temporadas o sin límite, tope ×4, sin techo de edad y edad de retiro obligatoria configurable (MEJORAS > EDAD DE RETIRO, `[season] retire_age`, 45 por defecto), también en MLB Life. Test `mkw_season_retire_tests`; `test-launcher.ps1` pasa; captura del launcher revisada. Probado: 218 retiros en el cierre de 2022 de la partida del tester (`local/analysis/retire/season_end.sh`).
- **Renglón en el juego (9/12):** SYSTEM > OPTIONS > SEASON SETTINGS tiene un 15.º renglón RETIRE AGE (35–50, todas las edades; A pasa a la siguiente, OK guarda `[season] retire_age`) en partidas de más de 10 temporadas (`hle/mlb/options_row.cpp`, dentro del parche `wiicompiled-season-retire`, regenerado sobre la cadena limpia). Probado con la partida del tester: aparece con scroll, 45→46→48, OK escribe 48, sin errores de GX. El launcher ofrece las mismas edades (35–50). Se arregló además `wiicompiled-debug-console.patch`, que no aplicaba sobre el árbol limpio (contexto de una línea en blanco final en `ppc_runtime.h`). Las sondas restauran `Config.toml` al salir (`live.py`): para ver lo guardado, leerlo antes de que termine la sonda.
- **Pendiente:** ver que el draft repone las vacantes (la renovación de contratos no se puede saltar con A: hay que procesar cada jugador y salir; `local/analysis/retire/advance.sh` aún no avanza el período); MLB Life sin probar; Switch sin el parche.
- **Ritmo contra el monitor:** en la prueba del usuario la fase quedó en ~15,5 ms (pegada al borde): el retraso del present no es fijo en juego real. Arreglo pendiente: anclar con la hora real del present (`aurora.cpp`) en vez de suponer 7,5 ms.

## Ritmo contra el monitor: tirones en los batazos (8 de diciembre de 2026)

- **Pedido:** «suavizar la cámara» tras batear (sin bajones de fps; Dolphin se ve fluido). **Medido:** la cámara de jugada va pareja a 60 Hz (`MLBPP_CAMLOG`); el problema es la fase de los presents contra el refresco, que deriva y cada ~4,7 min pasa 10–20 s cruzando el vblank (`docs/trampas.md`).
- **Hecho:** parche `wiicompiled-frame-pacing` (último de la cadena): `DisplayLockNudge` en `vi.cpp` (solo Windows), registros `MLBPP_PRESENTLOG` (`aurora.cpp`) y `MLBPP_CAMLOG` (`game_camera.cpp`). Benchmark de 330 s: fase fija 7,5 ms, sin ráfagas, 59,87 fps, 4,26 % CPU. Comprobado con `git apply -R --check` y aplicado sobre la base.
- **Pendiente:** que el usuario lo pruebe jugando; Switch y Linux no lo tienen (sin DWM); con 144/75 Hz no se activa (no son múltiplos de 60).

## Consola de depuración (8 de diciembre de 2026)

- **Fase 1 hecha y en uso** (parche `wiicompiled-debug-console`, último de la cadena; `docs/depuracion.md`, EN `docs/en/debugging.md`): `MLBPP_DEBUG=1`, comandos en `UserData/debug/cmd.txt` (`state`, `peek`, `poke`, `watch`, `date`, `goto-date MM-DD`, `dump`), registro `[debug]` y `UserData/debug/debug.log`, vigilante de cuadros (10 s) y de fecha quieta (60 s). Test `mkw_debug_console_tests` (numeración de días del juego, año bisiesto). Sin funciones nativas nuevas: no hace falta volver a traducir.
- **Bug del tester (simulación trabada el 14/7/2026):** su partida (`local/analysis/sim-stuck/pm3usse0.dat`, White Sox en 9/5/2022, sin paquete) llevada a 2026 con `local/analysis/sim-stuck/to2026.sh` (fecha 25/12 + Daily Progress cuatro veces) y simulada desde el calendario del 12/7 al 29/7: **no se trabó**. El calendario de 2026 se rehace al pasar de año, así que el suyo puede ser otro: pedirle la partida guardada justo antes del cuelgue.
- **Fase 2 hecha (8/12):** trazas por función generadas por el traductor (`translation.trace_entries: true` en `rl8e54.yml`, `MKW_TRACE_ENTER` en `ppc_runtime.h`), comandos `trace`, `trace-group` (`tools/debug/groups.txt` → `UserData/debug/groups.txt`), `untrace`, `trace-stats`, y registro de cada cambio de escena. Costo medido con el benchmark: nulo (4,09 % frente a 4,19 % de CPU). Probado: `trace-group scene` y `trace 8000BBFC` en el arranque. Tests: `TraceEntryTests` (2) y los 17 de `StateFree` pasan. Cuidado: Switch necesita este parche en su cadena (`docs/trampas.md`).
- **Siguiente:** volcados por modo, más grupos, comando para partido rápido.

## Rosters de PowerUp+ en Dolphin (6 de diciembre de 2026)

- **Hecho y probado** (doc: `docs/roster-2008.md` «En Dolphin», EN `docs/en/roster-2008.md` «On Dolphin»): un roster de PowerUp / PowerUp+ se juega en Dolphin con un parche Riivolution que escribe el `game_data.pack` convertido dentro de `/project.bin` (offset `0x892B800`, `resize="false"`, 272 KB). Pedido del usuario: fuera del launcher, en PowerUp+ y como herramienta descargable del repo.
- **Herramienta:** `tools/roster/dolphin_roster.py <disco> <roster> [--out]` (disco = imagen vía DolphinTool o `project.bin`; roster = `.dat`, zip de PowerUp+ o carpeta de mod) → XML + `game_data.pack` + `.json` (*game mod* de Dolphin). Sin clon de PowerUp+: `powerup_to_2008.py` cae a `tools/roster/powerup_fields.py` (`--emit-py`); `convert_save()` es la conversión como función. Prueba sin datos del juego: `tools/roster/test_dolphin_roster.py`.
- **PowerUp+:** *Export Roster → MLB Power Pros 2008 for Dolphin* y CLI `write-game-save --mlb2008-dolphin`; `PowerPros2008Dolphin.cs` (port de `ConvertRoster`) + `Unnamed2008` en `PowerPros2008Fields.cs` (`--emit-cs`). Parche `powerupplus-2008` regenerado (`git diff HEAD` con `git add -N` del archivo nuevo); aplica limpio sobre eb1a2c2.
- **Verificado:** C# == Python == herramienta byte a byte (roster 2025 y uno editado), zip de la interfaz (Playwright, puerto 5124) == CLI; en Dolphin (usuario aislado `-u`), demo con Benintendi / T. Estrada / B. Doyle / Senzatela, y RAM emulada con los registros nuevos usando el `.json` de la herramienta. El usuario también vio las plantillas actualizadas.
- **Pendiente:** probar a mano el menú *Start with Riivolution Patches* con el zip en `Load\Riivolution` (mismo XML que el `.json` probado); el PowerUp+ del Setup se actualiza con el próximo `-Publish`. Sin commit.

## Equipos de Success en Exhibition (4 de diciembre de 2026)

- **Hecho y probado en PC** (parche `wiicompiled-success-teams`, último de `tools/wiicompiled-translate.ps1`; código en `runtime/src/hle/mlb/success_teams.cpp`; RE en `docs/ingenieria-inversa.md` §8 «Equipos de Success en Exhibition»): opción MEJORAS `[exhibition] success_teams` (apagada por defecto, EXPERIMENTAL). Los diez equipos de Success salen en los huecos 23–32 de Arrange libres de la lista de Exhibition; los jugadores se leen de `ScsPlayerData.pack` / `ScsEnemyData1/2.pack` del `project.bin` del jugador y se completan a 25 con genéricos con nombres temáticos. Green Apples contra Colorado se juega con su uniforme.
- **Casillas propias (6 de diciembre, pedido del usuario: que no ocupen huecos de Arrange; la página con L se quitó):** los diez equipos van en una fila después de Arrange 32. La cuadrícula guardaba las casillas en un array fijo de 68 en `+0x4D0`; el traductor ahora acepta sustituciones de inmediatos también en `lwz`/`stw` (desplazamiento del runtime) y `config/wiicompiled/rl8e54.yml` lista los 19 accesos, la reserva (`li r3, 0xD10`) y el bucle del destructor; con la opción, `GridImmediate` (success_teams.cpp, llamado desde `WiicompiledImmediate` en season_cap.cpp) mueve el array a `+0xD10` con lugar para 80. Cambiar el traductor o el yml obliga a volver a traducir (`tools/wiicompiled-translate.ps1 -Build`). Probado: fila nueva, salir y volver, Galaxy Sharks en partido, y con la opción apagada la cuadrícula original.
- **League y Temporada (6 de diciembre):** el gancho de la cuadrícula vale para los modos 0, 1 y 2 de `[0x8104E1D8] + 13` y las listas 3–7. **Temporada funciona (probado en PC):** ENTER ARRANGE TEAM muestra los diez de Success; un equipo de Success que reemplaza a uno de MLB entra con 25 jugadores en MLB, su logo, su nombre corto en la cabecera («Apples», 10 letras máximo, `kShortNames`), su uniforme en el partido, Marvin/Sittch con su aspecto y el estadio del equipo reemplazado de local (Dodger Stadium probado). Ganchos en `success_teams.cpp`: `0x80C05ED0`, `0x80BB1764`, `0x8059E108`, `0x80AE5144`, `0x80B312F0`, `0x80BA6768` y la precarga `0x806EFD34` (copia de la lista con `PWM_success.pack` para cualquier tipo). RE en `docs/ingenieria-inversa.md` §8. **Prueba sin menús:** `local/analysis/green-apples/season_auto.sh <equipo Success> <equipo MLB> <columna>` con `MLBPP_SUCCESS_SEASON=0x48:28` (el equipo MLB se escribe como el de Success al crear la temporada, mismo camino que Team Entry). **Sin probar:** guardar y cargar la temporada, una temporada entera, MLB Life, Expansion Mode (sin gancho), dos equipos de Success a la vez, el cambio real por Team Entry después de estos arreglos (el usuario lo probó antes del código Success). League: inscripción y liga creada; partido sin probar; nombres cortos «No.1»…
- **Panel VS, nombres y caras (mismo día, tarde):** el muñeco del panel lleva el uniforme de su equipo (antes salía el de otro: Green Apples → Monkeys) y el nombre sale grande y en la placa con los packs del juego `env_teamname41..50` (gancho `0x80CD9F68` y la tabla `0x80D38360`, rellenada solo en Exhibition). Marvin, Sittch y los demás salen con su aspecto de Success: conservan su id (4002–4016) y el partido de Exhibition carga además `PWM_success.pack` (gancho `0x806EFD34`, que añade `0xC19` a la lista de modelos del tipo 1). Comprobado con Sittch (pelo naranja, cinta, cara). La segunda copia de Marvin y Sittch (Golden Apples) va con otro id y se ve normal. Los diez equipos probados en partido (`teams_match.sh K`, K = lugar − 54).
- **Límites:** Marvin y Sittch de los Golden Apples sin su aspecto (un registro por id); sin probar un partido entero ni la vuelta al menú con los packs de Success cargados (el terminador de la lista vuelve a 0 en el siguiente partido sin equipos de Success). El punto del mapa solo existe para MLB (igual que Arrange). Si el juego detecta otro tipo de mando usa las listas 5–7 (`0x80CD9FE4`), donde no hay equipos de Success. Estadio por defecto el de la lista.
- **Pendiente:** Switch (regenerar sus parches en `switch-arm64` y probar en la consola); ver de cerca las caras jugando; las piezas, si hiciera falta, cargando lo que carga Success. Sin commit.
- **Sonda:** `local/analysis/green-apples/to_match.sh` (arranque → Exhibition → Green Apples contra Rockies → Play Ball) con `[exhibition] success_teams = true` en `build/UserData/Config.toml` (copia sin la opción en `local/analysis/green-apples/Config.toml.before`).

## MLB Life de dos vías: tienda, Practice Alone y regla de bate (19 de noviembre de 2026)

- **Hecho y probado en el juego** (parche `wiicompiled-two-way-player`, notas en `docs/ingenieria-inversa.md` / `docs/en/reverse-engineering.md`): tienda con dos listas y X (pitcher/bateador), «X Change» en la barra; Practice Alone pregunta Batting/Pitching al rol «Two-way»; un jugador que no es de dos vías ve la tienda y Practice Alone originales. Arreglo de la regla de bate: contacto/poder se leen con `0x8057BDC0` / `0x8057BDB4` del registro empaquetado (antes `+0x72/+0x73`, que ahí son otros bits: casi todo pitcher de MLB Life salía de dos vías).
- **Pendiente (mañana):** comprobar que un material de práctica comprado se usa en Practice Alone con el rol elegido. Tras comprar el Tube, ni el juego original ni el nuestro muestran efecto: el ítem no aparece en las listas que lee la práctica (`0x80A3E440`: lista de casa `[0x8104B5C0] + 22404`, 8 × 4 bytes, si `0x809F1630`; huecos desde el 5 en `+ 22368`). Falta ver cómo pasa un ítem «guardado en casa» a esas listas (¿IMPORTANT ITEMS?). Filtro `0x80A3E50C`: ítems 124–130 solo si no es pitcher (`0x80A2F88C`, que ya responde por el rol elegido). Todd (partida `local/analysis/twoway-rest`) tiene 5 ítems en la lista de casa: buen punto de partida.
- **Sondas:** `boot.sh` / `boot2.sh` / `shot.sh` en el scratchpad de la sesión (NAND de `twoway-rest` o copia de `analysis/arrange/nand`, slot 2 = S. Ohtani día 305 con FREE ACTION). Para un jugador no de dos vías en RAM: registro `0x90DCC864` (id `0x2348`), `poke:90DCC8CC:54153620 poke:90DCC8D0:10DA6506`. Ojo: los tests de dos vías leen el **parche**, no el árbol: regenerar el parche antes de correrlos.
- Sin publicar; rama `release-0.1.8`.

## Actualizaciones desde el launcher (14 de noviembre de 2026; Claude, plan por tareas)

- **Diseño y plan:** `docs/superpowers/specs/2026-11-11-launcher-updates-design.md`, `docs/superpowers/plans/2026-11-14-launcher-updates.md`; registro de tareas e informes en `.superpowers/sdd/2026-11-14-launcher-updates/`. Uso para jugadores: `docs/launcher-controles.md` «Actualizaciones» (EN `docs/en/launcher-controls.md`), `README*`, `docs/linux.md` «Actualizar».
- **Piezas:** `VERSION`; `tools/update_manifest.py` (piezas `core`, `studios`, `translator`, `deps`, `buildtools`, `llvm`, `powerupplus`, `uniform`, `licenses`); `tools/setup/{Make-Payload,Make-Release,LocalBuild,ProgramItems,Update}.ps1`; el Setup deja `<Instalación>\Build` (toolkit + workspace + manifiesto); `tools/linux/{update.sh,make-kits.sh,test_update.sh}`; parche del runtime `tools/patches/wiicompiled-launcher-updates.patch` (último de la lista de `tools/wiicompiled-translate.ps1`). **Nada de esto está en un commit** (VERSION, Update.ps1, ProgramItems.ps1, update_manifest.py, update.sh, sus pruebas y el parche son archivos nuevos sin seguimiento).
- **Probado de punta a punta en Windows (14/11)** con un release falso servido por `MLBPP_UPDATE_URL=file:///D:/pruebas/release-0.1.9/` sobre `D:\pruebas\Pelota Ñ` (instalada con el Setup 0.1.8): aviso una vez (9,3 MB, solo `core`), «No» + marca + BUSCAR ACTUALIZACIONES, actualización completa a 0.1.9 con partidas y mods intactos (~1,5 min de «Sí» a la 0.1.9 abierta: descarga + aplicar ≤ 12 s, traducción ~50 s, 3 trozos del runtime + enlace, cambio 1 s), cerrar el launcher compilando (0.1.8 sigue jugable, «Sí» otra vez termina), error de compilación (mensaje + 0.1.8 jugable), VOLVER A con y sin recuperar partidas. Informe con tiempos y capturas: `.superpowers/sdd/2026-11-14-launcher-updates/task-8-report.md`. `D:\pruebas\release-0.1.9` queda para probar.
- **Revisión final y correcciones (14/11):** `.superpowers/sdd/2026-11-14-launcher-updates/final-review.md` y `final-fix-report.md`. Linux: `update.sh` solo borra archivos que el kit anterior listó en `kit-files.txt` (lo escribe `make-kits.sh`) y rechaza una instalación dentro de la carpeta del kit; `canUpdate` exige `update.sh` (Linux) / `Update.ps1` (Windows); un release sin kit para la plataforma da solo el aviso. Windows: un cambio de versión que falla tras cerrarse el launcher deshace, escribe `Update\last-error.txt` (el launcher lo muestra una vez) y reabre el juego; espera a que se cierren los editores abiertos desde HERRAMIENTAS; REINSTALAR borra `Staging` / `Rollback.tmp`. «Sí» / VOLVER A durante la comprobación ya no dejan la ventana en «Preparando...».
- **Publicar un release (en este orden):**
  1. `VERSION` = `X.Y.Z`, commit y etiqueta `vX.Y.Z`. Crear antes la Discussion del release (ES y, si hay, EN): su URL va en el manifiesto y es el enlace «Novedades».
  2. Kits de Linux (en Linux o WSL): `tools/linux/make-kits.sh X.Y.Z` → `local/release/MLB-Power-Pros-2008-{Linux,SteamDeck}-X.Y.Z.tar.gz` + `SHA256SUMS.txt` (se niega si el `VERSION` del commit no es `X.Y.Z`). Va antes del paso 3 para que el manifiesto lleve las líneas `kit`: si existe `local/release` sin los dos kits de `X.Y.Z`, el paso 3 falla.
  3. `tools/setup/Make-Release.ps1 -Zip -Discussion <url> [-DiscussionEn <url>]` → el Setup (`local\setup-payload\MLB Power Pros 2008 Setup.zip`, se sube como `MLB-Power-Pros-2008-Setup-vX.Y.Z.zip`) y `local\setup-payload\release\` (`MLBPP-X.Y.Z-<pieza>.zip` × 9 + `update-manifest.txt`, unos 330 MB).
  4. Comprobar: `python -I tools/check_no_game_data.py --all`; `update-manifest.txt` dice `version X.Y.Z`, las dos `discussion_*` y las dos líneas `kit`.
  5. Subir al release de GitHub, como borrador: el Setup, **todos** los archivos de `local\setup-payload\release\` (las 9 piezas aunque no cambien: cada jugador baja las que le faltan) y los kits + `SHA256SUMS.txt`. Publicarlo como **Latest**, nunca como pre-release: el launcher lee `releases/latest/download/update-manifest.txt` y GitHub no cuenta los borradores ni los pre-release como «latest».
- **Pendiente:** prueba real en Linux y Steam Deck (kit descargado, `build.sh` de verdad, contenedor; solo hay pruebas con compilación simulada y el launcher contra `update.sh` en WSL); las descargas de verdad por HTTPS de GitHub (solo se probó `file://`); el primer release que lo use (v0.1.8): los jugadores de v0.1.7 reinstalan una vez con el Setup; `Make-Release.ps1 -Zip` no se ha ejecutado entero con el paso nuevo (hay que hacer commit antes). **Fuera de este plan:** las builds del Setup / de una actualización dicen «libpng (PNG::PNG) … Arrange marks and logos are disabled in this build» (el payload trae `libpng16.dll.a` sin objetivo `PNG::PNG`): las marcas y logos propios de Arrange de la v0.1.7 pueden no funcionar en las copias de los jugadores. Switch fuera de alcance.
- **Ganchos de prueba** (solo pruebas): `MLBPP_UPDATE_URL`, `MLBPP_SETUP_INSTALL`, `MLBPP_SETUP_AUTOINSTALL`, `WIICOMPILED_LAUNCHER_ACTION=update-check|update-no|update-yes|rollback|rollback-yes` (no hay uno para «No» en VOLVER A: se probó con el traspaso que hace el launcher, `Update.ps1 -Phase rollback -WaitPid -Relaunch`), en `Update.ps1` `MLBPP_UPDATE_TEST_RELAUNCH` (archivo que anota el arranque en vez de abrir el juego; `!fail` simula que falla) y `-WaitSeconds`, y en `update.sh` `MLBPP_UPDATE_BUILD_CMD` / `MLBPP_UPDATE_TEST_TERM`. Las pruebas del launcher (`WIICOMPILED_LAUNCHER_PROBE`) no miran actualizaciones; una build `dev` tampoco.

## Uniformes importados en Arrange (7 de noviembre de 2026; Claude, plan por tareas)

- **Parche** `tools/patches/wiicompiled-arrange-uniforms.patch`, registrado el último en `tools/wiicompiled-translate.ps1` (después de `wiicompiled-arrange-marks`). Diseño y plan en `docs/superpowers/{specs,plans}/2026-11-07-arrange-imported-uniforms*`; uso y límites en `docs/mods.md` («Uniformes importados (Arrange)»). Siempre activo desde el 9 de noviembre (decisión del usuario: no es una mejora; `ArrangeCustomUniforms()` devuelve `true`, sin interruptor en MEJORAS); las animaciones siguen experimentales y fuera del launcher (rama `experimentos/animaciones`); el bloque `MLBARRMK` pasa a la versión 3 (riesgo de downgrade en `docs/trampas.md`).
- **Cadena de parches:** el parche se regeneró (solo contexto de `game_heaps.cpp` y `launcher.cpp`) para que aplique limpio sobre el árbol fijado más la cadena de `wiicompiled-translate.ps1`; antes llevaba contexto de `experimentos/animaciones`, que no está en la cadena. El `local/wiicompiled-mlb/src` de trabajo tiene ese parche de animaciones y otras diferencias, así que no coincide byte a byte con una cadena nueva. `ctest` (arrange_marks, arrange_uniforms, arrange_marks_save, arrange_marks_texture, runtime_config) pasa.
- **Pendiente:** (1) build de Switch (`tools/switch/build-nro.sh`, `MLB_SWITCH_JOBS=2..3`) y regenerar los parches de Switch; (2) **una** prueba en consola: crear un uniforme en Uniform Studio, ponerlo en `sdmc:/switch/mlbpowerpros2008/UserData/arrange/uniforms/` para un equipo de Arrange, jugar una Exhibición y comprobar por nxlink que no hay errores y que la extensión se guardó; (3) Temporada y MLB Life.
- **9 de noviembre: elección nativa en la ventana LINE TYPE** (el usuario rechazó el panel hecho a mano como «teipe»). Antes se descompiló el framework de pantallas y los menús de Arrange (Ghidra en lote, `tools/ghidra/PowerProsBatchDecompile.java`; resumen en `docs/ingenieria-inversa.md` §8 «Framework de pantallas y menús de Arrange», notas privadas `local/analysis/arrange/ghidra/notas-*.md`). Ahora la lista de la ventana del juego crece a 3 + N y pagina sus 3 celdas; miniatura del `.ppu` (pieza nueva `thumb`, 64 × 64, la hace Uniform Studio al guardar) en los quads del propio SURF del juego, nombre bajo el cursor en la barra. Fuera: panel propio, botón Z (`pad.cpp`) y gancho de columna `0x805CA548`. Ganchos nuevos: `0x805C8CE8`, `0x805C8F28`, `0x805CACC8`, `0x805CB0BC`, `0x805CAF4C`, `0x805CB064`; aplicar el uniforme pasa de `0x806DC9E8` a `0x806DEFAC` (las ranuras se rellenaban después y se perdía; ver §8). Nativos nuevos ⇒ `emit-build-shards`. **Comprobado en PC:** página 0 igual que el juego, páginas de importados con miniatura o nombre, vista previa en vivo, A / B / reabrir en el elegido, el tipo de línea no cambia al pasar, OK y Original Team con el uniforme. **Sin probar:** partido de Exhibición con el uniforme (debería ir mejor con `0x806DEFAC`), ROAD, Switch.
- **9 de noviembre (tarde): Uniform Studio con el muñeco del juego y colores por pieza.** «Crear desde cero: colores por pieza» = la paleta del juego (`0x806BDE24`, puerto exacto en `pieces.cpp`, 70/70 entradas iguales al juego en marcha) sobre los índices del atlas; la vista previa y la miniatura usan el chibi real (`game_doll.py`, esqueleto PJ7M de 19 huesos, pose de pie propia aproximada). Todo lo del juego se lee del `project.bin` del jugador (`[paths] dvd_root`) a cachés en `UserData/arrange/uniform/` (`game_base.bin`, `game_doll.bin`); sin juego, maniquí propio y sin piezas. Comprobado: captura del Studio, `--pieces-selftest`, uniforme «PIEZAS ROJO» en la ventana LINE TYPE del juego con su miniatura. Pendiente: pose exacta (decodificar `Select_motion.pack`, formato «HMP»), muñeco con casco, empaquetar el Studio en el Setup (copiar `projectbin.py`, `game_doll.py`, `pj7m.py`).
- **9 de noviembre (noche): Studio con zonas, asas, zoom, inspector y número.** Zonas del cuerpo calculadas del atlas y del muñeco (`zones.cpp`); asas de tamaño y estiramiento, centrar, zoom y desplazamiento del molde; inspector grande del muñeco; número (NÚMERO, BORDE DEL NÚMERO y dorsal de prueba) con la paleta `0x806BEEF4` y las tablas de `0x806CD258`; gorra con el fondo del color de la gorra (G2). `.ppu` v2 = byte de banderas (bit 0: colores de número): al elegir el uniforme en LINE TYPE, el runtime los escribe en los bytes 8 / 9 del lado. Comprobado en el juego: «AAA NUMERO» deja UNIFORM # 1 / # OUTLINE 22 en HOME. La variante del número del pecho en el Studio (1) es aproximada, vista a ojo.
- **9 de noviembre (final): Studio con dibujo y color libre.** Pestaña Dibujo (`paint.cpp`: pincel, línea, rectángulo, relleno sobre lo que se ve, borrador, cuentagotas, patrones de rayas/diagonales/cuadros, opcionalmente dentro de la máscara de la zona) en una capa `isPaint` del tamaño del atlas (columna 18 de `layer` en `project.txt`). Cada pieza admite un RGB libre (`Pieces::rgb`, línea `rgb` del proyecto); los tonos medio y oscuro salen de la proporción media de los 32 colores del juego y el respaldo es el color del juego más cercano. NÚMERO y BORDE siguen con los 32 (los pinta el juego). Comprobado: `--paint-selftest`, `--pieces-selftest`, `--undo-selftest`, capturas y guardar/reabrir. **Sin probar en el juego** un uniforme con color libre o dibujo (debería verse: el atlas va como imagen en el `.ppu`).
- **Uniform Studio** no compila con `tools/uniform-studio/build.ps1` en este árbol (faltan `Launcher/artifacts/portable-tools`); se compiló en `local/build/uniform-studio2` con `local/tools/llvm-mingw-…`, el `cmake`/`ninja` de Strawberry y SDL/imgui de `local/wiicompiled-mlb/build/_deps`.

## Marcas y logotipos propios en Arrange (6–7 de noviembre de 2026; Claude, plan por tareas)

- **Parche** `tools/patches/wiicompiled-arrange-marks.patch`, último de `tools/wiicompiled-translate.ps1` (después de `wiicompiled-modern-postseason`). Diseño/plan en `docs/superpowers/{specs,plans}/2026-11-06-arrange-custom-marks*`; uso y límites en `docs/mods.md` («Marcas y logotipos propios (Arrange)», EN `docs/en/mods.md`); RE en `docs/ingenieria-inversa.md` (final de «Equipos Arrange»). Evidencia privada: `local/analysis/arrange/` (`hooks.md`, `task8/`, `task9/`) y `.superpowers/sdd/2026-11-06-arrange-custom-marks/`.
- **Qué hace:** PNG de `UserData/arrange/marks` y `UserData/arrange/logos` como marca y logotipo de los equipos de Arrange, elegidos en Team Mark y Logo Text con texturas, fuente y sonidos del juego, guardados en un bloque `MLBARRMK` en `0xD3000` de `pm3usma.dat`. Opción MEJORAS en PC y Switch (`[arrange] custom_marks`), apagada por defecto, EXPERIMENTAL; apagada, el juego es el original y la extensión no se toca.
- **Formato del bloque (versión 2, 7/11, ronda final):** `MLBARRMK`, versión u32 = 2, FNV-1a 32 de los datos, 32 × {marca 32 B, logotipo 32 B, huella u32}: 2192 bytes, `0xD3000`–`0xD3890` (`arrange_marks_save.h`). La huella (`recordFingerprint`) es la FNV-1a del nombre, la inicial y el equipo base del registro, recortados a los bits que guarda la partida (tabla `0x80CEB828`). Se recalcula de los registros vivos en cada guardado y se comprueba una vez tras cada carga en el gancho del desempaquetado de huecos `0x805A263C` (llamado por la carga del arranque `0x80C89A9C`, después del último trozo leído): una elección cuyo hueco está vacío o tiene otra huella se descarta (equipo borrado/sustituido/renombrado con la opción apagada); renombrar con la opción encendida la conserva. El hueco temporal del partido `0x8102D730` solo usa la elección si su registro tiene la huella del hueco. La versión 1 no se publicó y se lee como no válida; un bloque no válido no se reescribe hasta que cambia alguna elección en esa sesión (`StoreResult::KeptInvalid`). Los ganchos NAND usan `SaveHooksEnabled()` (opción y arena reservada).
- **Comprobado en PC** (NAND aislada `local/analysis/arrange/task9/nand`): lista de huecos, pantallas del equipo, cuadrícula y VS, HOME/ROAD, alineación y marcador con la marca propia; COPY/DELETE, PNG ausente, guardar con la opción apagada.
- **Ronda final (huellas), comprobado en PC** (NAND `local/analysis/arrange/final/nand`, capturas `final/shots/`): elegir marca y logotipo, guardar y reiniciar los conserva; renombrar con la opción encendida y guardar los conserva tras reiniciar; con la opción apagada, borrar el equipo y crear otro en su hueco, y al encender: el hueco muestra la marca y la inicial del juego y el log dice `[arrange] slot 2: another team …`; el guardado siguiente deja la fila vacía; un partido de Exhibición Arrange contra Rockies muestra la marca en «X AT Y» y el marcador (registro temporal comprobado) y los Rockies sin cambios; un bloque v1 sobrevive a un guardado sin cambios. Informe: `.superpowers/sdd/2026-11-06-arrange-custom-marks/final-fix-report.md`.
- **Coste en el partido (PC), con sus límites.** Lo que hay:
  - la traza no muestra ninguna llamada por cuadro de los ganchos en 92 s de partido con dos equipos de Arrange: solo al montar widgets;
  - el juego fue a 60 fps.

  Lo que no hay:
  - ni p99 ni medida de tiempo de cuadro: el atajo del benchmark no carga equipos de Arrange;
  - una comparación fina de CPU. La CPU del proceso dio 38,9 % de un núcleo con la opción encendida y 38,4 % apagada, pero esos 0,5 puntos son menos que la variación entre ventanas de 60 s de una misma ejecución (4,6–7,6 puntos), y un partido CPU contra CPU no repite la jugada de forma determinista desde el mismo estado.

  El VS de Exhibición sí llama al gancho del logotipo en cada cuadro, por el camino rápido.
- **Cadena de Switch rota desde e6cab51 y arreglada (7/11):** `wiicompiled-modern-postseason` no aplicaba sin los `wiicompiled-pc-*`: el contexto de tres hunks (`runtime_config.h` ×2 y `launcher.cpp`) eran líneas que añade `pc-gfx-options`, que la cadena de Switch salta. `build-nro.sh` y `mkswitch.sh` fallaban ahí desde ese commit. Arreglo: esos hunks, y los tres equivalentes de `arrange-marks`, llevan ahora solo contexto común a las dos cadenas (3 líneas antes, 1 después; el cambio es el mismo y el árbol de PC sale idéntico byte a byte). Después se regeneraron `wiicompiled-switch*` con `local/tmp/mkswitch.sh`; `switch_edit.py` (copia previa `local/tmp/switch_edit.pre-ARRANGE.py`) cambia un ancla (`modernLeagues.experimental = true;` ya no va seguido de una línea en blanco) y pone MARCAS Y LOGOTIPOS PROPIOS en la pestaña MEJORAS de Switch (`restart = false`). La postemporada de 12 sigue sin opción en el launcher de Switch (en Switch solo con `[season] modern_postseason` o un mod), como antes.
- **El NRO de esta tanda** (`build-nro.sh` desde la cadena reparada) lleva por primera vez en Switch la postemporada de 12 y las marcas de Arrange; la consola no ha ejecutado ninguna de las dos.
- **Pendiente:** la prueba única en consola (pasos abajo); Temporada y Liga muestran la marca del juego (copian el equipo); Home Run sin probar; Z sin efecto visible con logotipo PNG; posible pausa la primera vez que se previsualiza un PNG grande.
- **Trampas del entorno:** [trampas.md](trampas.md) (EN [en/pitfalls.md](en/pitfalls.md)); la de esta tanda es el `local/wiicompiled-mlb/build/UserData/Cache/pipeline_cache.db` envenenado tras un arranque fallido.

### Prueba única en consola (Arrange y un partido de Exhibición)

Nada de esto se ha ejecutado en la consola. El NRO (`local/switch/build/MLBPowerPros2008.nro`) sale de la cadena reparada y lleva **también la postemporada de 12 equipos**, que la Switch no ha ejecutado nunca. En Switch esa postemporada no tiene opción en el launcher y viene apagada; si algo falla en Temporada o MLB Life, apúntalo.

1. **NRO:** en la Switch, menú homebrew (mantén R sobre un juego) y pulsa Y. En el PC: `python tools/switch/nxlink.py 192.168.0.105 local/switch/build/MLBPowerPros2008.nro --wait 300`. Queda en `sdmc:/switch/mlbpowerpros2008/MLBPowerPros2008.nro`. Lo demás de la SD (`Data/` o la ISO, `UserData/`, `dsp_coef.bin`, `cacert.pem`, `initial_pipeline_cache.db`, `wii_bootstrap/`) no se toca.
2. **Opción:** launcher, pestaña MEJORAS, **MARCAS Y LOGOTIPOS PROPIOS (ARRANGE)** = SÍ (EXPERIMENTAL, apagada por defecto). Comprobar que se crean `sdmc:/switch/mlbpowerpros2008/UserData/arrange/marks` y `.../arrange/logos`. En VIDEO, **MOSTRAR FPS**. Cerrar el juego.
3. **PNG:**
   - en `marks`, una o dos marcas y un PNG grande (unos 4000×4000, menos de 8 MiB y 4096×4096 como mucho);
   - en `logos`, un logotipo;
   - nombres de 31 bytes como mucho.

   Volver a lanzar con nxlink.
4. **En el juego:**
   1. Arrange → un equipo → Team Name/Mark → MARK: los PNG van al final de la lista. Anotar cuánto tarda la vista previa del PNG grande la primera vez.
   2. Elegir una marca normal y confirmarla.
   3. Logo Text: la fila entre LETTERS y DELETE; elegir el logotipo y OK.
   4. Guardar el equipo y la partida («overwrite? YES»). Si se puede, lo mismo con un segundo equipo.
   5. Exhibición (WATCH o 1 PLAYER) con el equipo de Arrange. Comprobar que el VS, HOME/ROAD, la alineación y el marcador muestran la marca.
   6. Ver 2–3 entradas: ¿se mantiene a 60 fps?
   7. Cerrar y volver a abrir el juego: la marca y el logotipo deben seguir.
5. **Qué mandar:**
   - el registro de nxlink (`local/switch/logs/nxlink-MLBPowerPros2008-<fecha>.log`). Si es solo un extracto: `[mlb] MEM2 heap …`, `[arrange] custom marks on|off …`, `[arrange] mark/logo '…' loaded (AxB)`, cualquier `[arrange] … skipped|not used|not found|no PNG decoder` y cualquier línea `[nand]` con «Arrange custom marks save extension»;
   - si se cuelga, ESR/FAR/PC y la pila;
   - a ojo: si se crearon las carpetas, los segundos de la primera vista previa, si hubo tirones en la lista y el FPS mínimo del partido.

## Postemporada de 12 equipos (4–5 de noviembre de 2026; Codex y luego Claude)

- **Parche** `tools/patches/wiicompiled-modern-postseason.patch`, último de `tools/wiicompiled-translate.ps1`. Diseño/plan en `docs/superpowers/{specs,plans}/2026-11-04-modern-postseason*`; detalle y resultados en `docs/postemporada-investigacion.md` (EN `docs/en/postseason-research.md`); RE en `docs/ingenieria-inversa.md` (antes de «Datos por año»).
- **Comprobado en Temporada** (NAND aislada `local/analysis/postseason/nand`, mod `build/mods/ZZPostseasonTest`): clasificación de 12 → Wild Card → Divisionales → Campeonatos → Serie Mundial, guardado/carga en ranura 2 y paso a 2009. 18/18 ctest. Cadena de 83 parches aplicada sobre el árbol fijado = código probado.
- **Arreglos de esta tanda:** sin saltar `0x80B8AC38`/`0x80B8AD28` en días Wild Card el juego crasheaba tras el partido (salto a `0x148`); con partidos de tipo de temporada regular la CPU no simulaba los otros cruces (ahora tipo 1, como `0x80B72928`).
- **Sonda:** `bash local/analysis/postseason/probe_wc.sh boot|inject|game` (`inject.py` completa la temporada en RAM y pone `[estado+9] = 4`). La pausa solo abre con el equipo del usuario en el campo; si falla, otro START y FAST GAME (abajo ×5, A, Z). Override nativo nuevo ⇒ `emit-build-shards` antes de compilar o «Stale generated indirect dispatch winner».
- **Cuadro de 12 equipos** (pedido del usuario: un solo cuadro con imágenes del juego): pares Wild Card en los márgenes de pantalla ancha, dibujados con las texturas del cuadro leídas de MEM2; casillas Divisionales invertidas contra el sembrado 2 y sembrados 1-2 visibles con descanso; título POSTSEASON en la ronda Wild Card. Comprobado al inicio, a media ronda y con la postemporada terminada (ranura 2). Sondas: `probe_wc.sh bracket`, `probe_bracket.sh` (ranura 2). Algo externo minimiza la ventana del juego y entonces va a ~1 fps: `probe_wc.sh` la restaura. `0x80B899B8`/`0x80B897F0`/`0x80B88880` son hojas integradas: tras tocarlas, `translate-recursive` + `emit-build-shards`.
- **4:3, calendario y clasificación** (pedido del usuario): en 4:3 el cuadro del juego se encoge al 75 % y los pares Wild Card van a los lados; el calendario muestra WILD CARD el 2–4 de octubre (letras del propio atlas); la clasificación marca 3 DIVISION WINNER y 3 WILD CARD WINNER por liga. Comprobado en el juego en 4:3 y 16:9 y con un partido Wild Card. Para probar 4:3 hacen falta `widescreen = false` **y** `force_16_9 = false` en `[video]`, con el juego cerrado (live.py restaura su copia del Config al salir).
- **MLB Life comprobado** (5/11): de la clasificación a la Serie Mundial, tercer partido Wild Card, calendario, clasificación, cuadro y guardado/carga (ranura 2 de Life). Sonda: `probe_wc.sh life` (`SLOT2=1` carga la ranura 2) y `STOP=<día> probe_wc.sh lifewc`; `mark_sept.py` pone las marcas de septiembre que el día 277 necesita (sin ellas todos los equipos quedan sin MLB). Partidos pendientes: se reponen el 29/9–1/10 si deciden algo, si no se cancelan (`makeups()`); huecos vaciados como `0x80BA0DAC`. Si el juego aborta al arrancar en la inicialización gráfica, el `pipeline_cache.db` estaba corrupto: apartado en `local/analysis/postseason/cache-backup/`.
- **Pendiente:** paso a 2009 dentro de MLB Life; vista de simulación sin ronda Wild Card; temporada simulada real (no inyectada; con resultados inyectados la clasificación sigue en 0–0). Empates de 5+ equipos: pasos de la regla de 4 y sorteo fijo por resultados si se agotan los partidos (6/11, 18/18 ctest; sin build del juego ni prueba en el juego).

## Callnames en Switch (rama `switch-callnames`, 1 de noviembre de 2026)

- **Conflicto resuelto:** `DvdReadContract::Virtual`, el gancho de `ReadExact` del PC y el registro en `DVDInit` vienen ahora de `wiicompiled-callnames` (antes en la cadena). La fase 102 de `switch_edit.py` solo conserva lo propio de Switch: `ReadHostRange` (caché de 8 archivos abiertos) y el `ReadExact` de Switch que sirve archivos virtuales. Copia previa: `local/tmp/switch_edit.pre-CALLNAMES.py`.
- **Otros arreglos de cadena:** la fase 99 se ancla también en `kOpenCallnameStudio` (de `wiicompiled-callname-studio`); `wiicompiled-linux.patch` tenía como contexto la línea siguiente a EDITOR DE TEMPORADA y ya no aplicaba tras `wiicompiled-callname-studio` (rompía `build-nro.sh` y `tools/linux/build.sh`): ahora aplica en la cadena de Switch y en la de escritorio con `pc-*`.
- **Fase 104 (codificador):** en Switch `mods::Apply` corre antes de `aurora_initialize` y del launcher, o sea antes de la primera imagen. La búsqueda DSP-ADPCM ahora multiplica por el inverso (potencia de 2), redondea sin `lround` tras el recorte y corta cada prueba cuando su error alcanza el mejor. Mismos bytes (33 salidas: audios de los mods de prueba y señales sintéticas, `local/analysis/switch-callnames/encode-exact`), así que la caché sigue valiendo. PC: 24,3 → 6,9 ms por segundo de audio.
- **ISO y `Data/`:** el montaje lee `ResolvedDvdRoot()/files/sound/voiceNN.bin` y `project.bin` con `ifstream`/`fopen`/`stat`; con ISO eso es `mlbdisc:/files/...`, que el dispositivo de la fase 103 sirve igual que los demás archivos del disco. No hace falta código propio.
- **Rutas en la SD:** mods en `sdmc:/switch/mlbpowerpros2008/mods/<Mod>/`; caché en `UserData/Cache/mods/callnames` (`encoded/*.adpcm`, `voiceNN.ext`, `env_voice_data.pack`). `rename` de Horizon no reemplaza, pero `switch_posix.cpp` ya lo envuelve.
- **Pruebas en host:** `mkw_callnames_tests` y las 11 variantes de montaje compiladas desde el árbol de Switch con `DVD_READ_CONTRACT_FILE_CACHE` y `MODS_VIRTUAL_PROJECT_BIN` (`local/analysis/switch-callnames/host/build.sh`): 12/12. Los del PC siguen 12/12.
- **Pendiente:** una prueba en consola (pasos en `local/analysis/switch-callnames/report.md`).

## Editor de callnames (rama `callnames`, 1 de noviembre de 2026)

- `tools/callname-studio/` produce `CallnameStudio.exe`: SDL3/ImGui, aspecto y configuración compartidos con Season Studio, ES/EN, mods, alta/edición/borrado, importación WAV/MP3 y reproducción. Enlaza `ToGameText`, `Collect` y `ReadAudio` del runtime; conserva claves desconocidas y comentarios TOML.
- Parche `wiicompiled-callname-studio` después de `wiicompiled-callnames`: AJUSTES → HERRAMIENTAS → EDITOR DE CALLNAMES. Integrado en Make-Payload y LocalBuild. Guías: `docs/callname-studio.md` y `docs/en/callname-studio.md`.
- Corregido el helper común de Config.toml: arrays de mods multilínea con comentarios y temporales exclusivos sin borrar el destino cuando falla el reemplazo. Añadidas regresiones, incluida una symlink temporal fuera del mod.
- Validado: 28 comprobaciones de autoprueba, CLI con audio sintético WAV/MP3, 12/12 tests host, picker/escucha/guardado por GUI, capturas ES/EN, apertura desde el launcher, cadena de 76 parches en clon limpio y empaquetado de la herramienta. Sonda de partido de 90 s: dos nombres cargados, lectura nueva de banco 17 virtual, salida 0. No aumenta la cobertura de recomp.
- Evidencia privada y límites en `local/analysis/callname-studio/report.md`. Sin commit ni push; cambios para revisión. No se reconstruyó el instalador completo ni se hizo evaluación auditiva humana.

## Callnames nuevos (rama `callnames`, 31 de octubre de 2026)

### Revisión de callnames y MP3 (brief local/analysis/callnames-fix)

- Corregidos padding sectorial del índice (5176 frases incluido), dirección final ADPCM, validación de audio antes de reservar, listas solo para audio montado, publicación de offsets solo tras fusionar PROJECT.BIN y conflictos con bancos disc/Riivolution.
- WAV PCM16 y MP3 (dr_mp3 0.7.4, MIT-0/dominio público), mono/estéreo de 8–192 kHz, máximo 5 s; caché por contenido versión 2. PowerUp+ deduplica ids/nombres, lee manifests de un nivel, tolera comentarios/tablas y conserva ids 7223–10239 en 14 bits.
- Validado: juego PC compilado; 12/12 CTest callnames, 34/34 PowerUp+ filtradas y pruebas Python. Tres sondas de 90 s: 7300 y 7223/MP3 leen la extensión del banco 17; sin mods todas las cabeceras pertenecen al índice original.
- Ambos parches regenerados y aplicados en limpio (18 archivos runtime, 40 PowerUp+), comparación ignorando CR correcta; control de datos del juego correcto. Cambios sin commit/push en este worktree. Evidencia privada: `local/analysis/callnames-fix/report.md`.
- Pendientes: GUI/escucha, MLB Life y Switch; diferencias de selección/orden de mods de PowerUp+ y conflictos por mayúsculas en sistemas sensibles a mayúsculas. Hallazgos 9/10/14 no descritos en el brief.

Mods con nombres de jugador nuevos: diseño `docs/superpowers/specs/2026-10-31-callnames-design.md`, plan `docs/superpowers/plans/2026-10-31-callnames.md`, guía `docs/mods.md` («Callnames»), RE en `docs/ingenieria-inversa.md` («Bancos de voz y nombres de jugador»).

- **PC, hecho y probado:** parche `wiicompiled-callnames` (último de la lista de `wiicompiled-translate.ps1`). Con el mod de prueba local `local/tmp/callnames/mod-acuna` (audio Piper `es_MX-ald-medium`, Unlicense; Jeter con `VoiceId` 7300):
  - el banco 17 virtual sirve la frase nueva en el turno de Jeter (`MATCH_BENCH` + `WIICOMPILED_DEBUG_DVD`);
  - «Acuna Jr.» sale en Arrange › VOICE SETUP › Select Type › A, después de Acosta, y queda asignado;
  - sin mods, las lecturas de voz son las de siempre; con el roster en 7300 y sin el mod, silencio y sin cuelgue.
- **Pruebas:** `mkw_callnames_tests` (comparan cada nativo con el original ejecutado en un intérprete PowerPC, para todas las entradas), `tools/test_callnames.py`, `tools/roster/test_voice_passthrough.py`, `PowerPros2008CallnameTests` en PowerUp+.
- **Pendiente:**
  - **Switch:** hecho en la rama `switch-callnames` (sección de arriba); falta la prueba en consola.
  - **Escucha del usuario** de las tres variantes en un partido, y MLB Life (mismo código de comentario; sin sonda propia).
  - Publicar PowerUp+ (`tools/powerupplus.ps1 -Publish`) en la próxima versión.
  - Riesgo visto una vez: una ejecución con traza temporal se quedó colgada al arrancar; no se repitió en tres ejecuciones.

## Dónde estamos

- **Publicado:** Switch v0.1.0 en el repo aparte [MLBPR2008-NX](https://github.com/HopeAero/MLBPR2008-NX) (solo README, LICENSE y releases; el zip trae el NRO con el icono genérico de libnx, los archivos del runtime y `UserData/Config.toml`, nunca datos del juego). Anuncio: [Discussion #8](https://github.com/HopeAero/MLBPowerPros2008Recomp/discussions/8). Empaquetado en `local/release-nx/` (repo/, pkg/, notas). Construido desde 225e9f8 (fases 1–103).
- **Rendimiento (stock, portátil):** frames tarde por CPU 3,6 % con el front end de Aurora repartido (fases 90/92, por defecto desde la 94; `WIICOMPILED_GXF_AURORA=0` lo apaga); 1,3–1,5 % con el perfil Bajo. Nativa exacta de colores de luz (fase 95) y atajo de shader TEV para operandos 1,0 (`WIICOMPILED_DK_EOF_FIX`, modo 1 por defecto). Los pasos 2–3 de GXF (fase 96, `WIICOMPILED_GXF_TEX`/`_STREAM`, opción «Gráficos en paralelo», experimental) quitan ~1,3–1,6 ms al núcleo 0 pero dan tirones en el video de la intro: apagados por defecto.
- **Launcher en Switch** (fases 98–101): siempre se muestra; perfiles Bajo/Medio/Alto; lo que pide reinicio (mods, roster, gráficos en paralelo) se guarda y se aplica la próxima vez (el reinicio por el cargador dejaba pantalla negra).
- **Mods en Switch** (fase 102): `project.bin` virtual en la capa DVD (antes copiaba 406 MB a la SD antes del primer frame: pantalla negra y consola trabada). Probado con PowerUp2025, LogosUniformes, Polo Grounds y otro estadio.
- **ISO directa** (fase 103): sin `Data/`, busca `game.iso` (o un `*.iso` RL8E54), lo monta como `mlbdisc:/`, descifra con AES de libnx y comprueba el contenido una vez (`UserData/DiscImageCheck.txt`). **Probado solo en PC**; con `Data/` en consola sigue igual.
- **Icono propio:** `MLB_SWITCH_ICON=<jpeg 256x256>` en `build-nro.sh` (fase 100). El icono con portada del dueño está en `local/switch/icon/` y nunca va a un release.
- **Opciones gráficas** (fases 91, 93, 97; pestaña VIDEO, `[video]` en Config.toml, `WIICOMPILED_GFX_*`): sombras (jugadores y bate; la pelota se queda), público (casi no pesa), reflejos, campo de visión de la toma de jugada.

## Siguiente

- **ABS** (pedido del dueño): investigación hecha, plan con fases en [docs/roadmap/abs.md](roadmap/abs.md), RE en `docs/ingenieria-inversa.md` §21. Antes de implementar, el dueño decide: ¿error del umpire para que el bateador gane desafíos, o solo zona de reglamento? ¿qué botón?
- Probar la ISO directa en consola. Núcleo 1 con estado sucio si hace falta (`local/tmp/cpu/GXW/`, D1–D9).

## PC: optimizaciones de Switch portadas (rama `pc-switch-optimizations`, 2026-11-01)

Seis parches nuevos, solo de escritorio (Windows, Linux x86-64/Deck, Linux ARM64), al final de la lista de `tools/wiicompiled-translate.ps1`; `tools/switch/build-nro.sh` salta los `wiicompiled-pc-*` porque la Switch ya los lleva en sus parches. Informe completo: `local/analysis/pc-opt/report.md`.

- `wiicompiled-pc-natives`: nativas `__ieee754_sqrt`/`__fill_mem` (fase 21), reverb `0x800BC3AC` (43), esfera de reflejos `0x8000D770` (38) y colores de luz `0x80061220` (95), sin asm ARM ni NEON en x86. `MIXUpdateSettings` (32) **no**: en x86 la nativa es más lenta que la traducción.
- `wiicompiled-pc-dirty-writeback`: write-back de registros solo si están sucios (traductor, fase 87). Re-traduce: tras aplicarlo, `translate-recursive`.
- `wiicompiled-pc-gx-batch` (XF incompleto 76/83, arrays 77), `wiicompiled-pc-dispatch-fast` (79), `wiicompiled-pc-auto-mips` (60), `wiicompiled-pc-gfx-options` (91/93/97: sombras, público, reflejos, cámara de jugada en la pestaña VIDEO; por defecto como el original).
- **Medido** (hilo principal, ms de CPU por cuadro, benchmark de partido 60 s, Ryzen 5 5500): nativas −6 %, write-back sucio −3 %, GX+despacho −3 %, esfera de reflejos dentro del ruido. Cadena entera con y sin los seis parches (árboles `local/pc-opt/wsbase` y `wsfinal`, 4 pares): 6,16 ± 0,40 → 5,38 ± 0,07 ms (−13 %), CPU del proceso 530 → 473 ms/s; el juego sigue a 60 fps con el mismo p50/p95 (está limitado por el VI). Todas las opciones gráficas bajas a la vez: −0,5 a −0,7 ms de CPU más y ~0,15 ms de GPU.
- **Pruebas de exactitud x86** (`local/pc-opt/tests`, `build.py <test>`): traducción del árbol PC contra la nativa compiladas con las banderas del producto; `fork()` sustituido por instantáneas de regiones y páginas escritas (write watch) puestas a cero. Mutantes en `mutants.py`.
- **No portado:** reparto en núcleos/afinidad (decisión del usuario), FIFO asíncrono y offload GX, deko3d (compresión EFB, atajo TEV 1,0, alfa), THP (solo vídeo), nativa de `PSMTXConcat` (0,2 % de muestras), mezcla AX repartida, sondeos/diagnóstico.
- **Trampas x86:** (1) Clang convierte `bits << 1 == 0` de un double en una comparación FP, que con DAZ da cierto para los subnormales: leer los bits del registro como entero. (2) En la traducción de escritorio los carriles paired-single son SSE con FTZ (sin el vaciado previo de NI) y los escalares no: separar `PMul`/`Mul`. (3) Las pruebas deben poner `g_currentCpuContext` y FPSCR[NI] como en el juego, o las llamadas anidadas cambian MXCSR.

## Cómo se trabajó (para repetirlo)

- Cada cambio: un agente edita el árbol de compilación y entrega un snippet en `local/tmp/cpu/*.py` (formato `T2-codegen.py`); se integra con `python local/tmp/cpu/phase-integrate.py <snippet> <n> "<título>"`, luego `local/tmp/mkswitch.sh` y `local/tmp/P11-verify.sh`, y `tools/switch/build-nro.sh --graphics vulkan` (~15 min; ~40 con re-traducción). **Nunca ejecutar `local/tmp/switch_edit.py` sobre el árbol de compilación**: si pasa, `rm src/runtime/include/game_natives_rebound.h` y recompilar (rehace el árbol desde los parches).
- **El dueño no quiere pruebas de diagnóstico en consola:** diagnosticar con los logs existentes y pedir una sola prueba final por tanda. Pruebas por nxlink: `python tools/switch/nxlink.py 192.168.0.105 <nro> --path mlbpowerpros2008/MLBPowerPros2008.nro --wait 300 [VARIABLES]`.

## GX-F1 (2026-10-28): factibilidad, sin cambios de runtime

- Se siguió `local/tmp/codex-gx-brief.md` con tres subagentes **gpt-6-luna / max**.
  Informe integrado: [docs/gx-offload-feasibility.md](gx-offload-feasibility.md).
  Informes privados por ámbito: `local/tmp/cpu/GX-offload-{state,memory,order}-feasibility.md`.
- **Viable con condiciones:** cola ordenada y único dueño Aurora; conservar efectos
  guest/retornos y sombra síncrona. Se confirmó viewport consultado por dos callers
  y scissor inline que lee RAM guest; los anchors MKW `UNBOUND` no identifican targets
  MLB. No se resolvieron todos los getters anónimos/indirectos.
- Bloqueos antes del prototipo amplio: vida e instante de lectura de DL/arrays/texels/
  TLUT; G7 exige un solo hilo dueño; el servicio `sWaitService` asume hilo guest;
  `GX_HLE_MidCommand`, callbacks, CopyDisp y readback EFB necesitan conservar contexto
  y barreras. No basta pasar punteros ni alternar productores tras un drain.
- Primer paso conservador dejando objetos y scan en principal: presupuesto ~2,6 ms
  **brutos**, neto menor y no medido. Objetivo amplio 3–4 ms exige migrar más familias.
  No elegir core 1/2 usando los ~11 ms de decode: incluyen esperas, no CPU pura.
- Reanálisis P18b reproducible: `python local/tmp/cpu/GX-offload-profile.py` pasa
  self-check/asserts; 20 ventanas (70–260 s), media 13,46 ms ocupados/frame. Solo tres
  picos >30 ms tras 60 s; 0/98 muestras con `wait_processed`, sin W ni relojes. No
  atribuirlos a FIFO/GPU ni llamarlo benchmark stock verificado.
- **Sonda en consola completada tras «listo»:** NRO actual P18b, 90 s automáticos con
  PROFILE_GX=1, SPIKES=20/MAX256 y THREADS=5. CPU1020/GPU307/EMC1331 al inicio y final,
  portátil/deko3d. 59,4027 fps, p95 18,4216 / p99 21,7355 ms. 124 picos >20 ms, uno
  >30 (33,5 ms); 2.670 P / 2.669 W, sin agotar el límite. `wait_processed`: 247
  muestras en 90 picos, con decoder/estado/memoria activos en los W cercanos. Espera
  productor 0,274 ms/frame; decode elapsed 11,125. No es ahorro ni A/B de offload.
- Última ventana deko3d: 73 GPU frames >16 ms y p99 GPU 20 ms. Numeración y ventanas
  distintas de las host; no adjudicar cada pico por igualdad de IDs. El traslado HLE
  no asegura por sí solo 60 fps sin bajones. Audio sin cambios.
- Afinidad: 17 deltas útiles de períodos nominales de 5 s dan CPU media principal
  4,272 s (~85%), worker GX core1 2,587 s (~52%), suma de slots fijos core2 0,967 s
  (~19%). No mide toda la carga core2 ni prueba 81% libre; faltan sampler/dumper/OS y
  el principal puede migrar (mask0x7). **Core2 es el primer candidato para probar HLE**.
  Análisis en `local/tmp/cpu/GX-F1-threads.md`, recuentos/medias verificados por el líder.
- Log nuevo `nxlink-MLBPowerPros2008-20261028-170606.log`, símbolos `elf-syms-P18b.txt`;
  informe privado `local/tmp/cpu/GX-F1-console-report.md`. Parsers P11 usan labels
  separados `GX-F1-main` y `GX-F1-worker` porque ambos escriben el mismo prefijo.
  NRO/nxlink terminaron, sin monitores pendientes. No fase 66 ni build nuevo.
- Verificación: `mkswitch.sh` (74 parches + linux + Switch/rebind), `treecheck.sh` y
  ambos `diff -rq` pasan; árbol runtime/Aurora idéntico. Logs:
  `local/switch/logs/GX-offload-feasibility-verify.txt` y `GX-F1-console-verify.txt`.
  Sin push.

## Tanda P11 (2026-10-28): probada en consola; pico GX pendiente

- Fases **56–58** de `local/tmp/switch_edit.py`, integradas en el texto de las fases 22/45/41 para respetar el orden de generación:
  - **56:** FIFO publica el segmento que espera el productor; el worker solo avisa cuando lo alcanza. Mantiene las barreras SC, el mutex y el callback cada 1 ms. Ensayo con código real: 512 segmentos pendientes, 512 avisos → 1; 40 ejecuciones de estrés pasan, con presión del ring, esperas anidadas y visibilidad de memoria.
  - **57:** `GXSetVtxDescRun` deja de comparar cada atributo cuando ya está forzado VCD; reconstruye los bits de normales una vez al final. 200.000 secuencias ordinarias y 500.000 mixtas iguales a las llamadas originales (estado, sondas y contadores); G6/A3 siguen sirviendo para desactivarlo.
  - **58:** handles de `ReadExact` sin búfer de stdio. La biblioteca newlib instalada demuestra rellenos auxiliares de `fseeko`/`fread`; no hay caché de bytes ni cambios de DMA/callbacks. 1.067 comprobaciones pasan. La lectura física sigue siendo síncrona; vigilar el coste de lecturas pequeñas.
- **Sin nativa nueva:** prototipo de cuaterniones `0x806EEDF4` idéntico en 200.000 casos de qemu, pero su ahorro estimado (~0,024 ms/frame) no justifica integrarlo para esta tarea. Queda solo en `local/tmp/cpu/P11-native-test/`.
- Análisis: `local/tmp/cpu/P11-profile-report.md` y `P11-profile-fifo-review.md`. Run23 >5000: 39 picos, 1.270 muestras; espera GX de fin de frame 26,2 %, GX propio 20,9 %, código traducido propio 26,5 %. No hay recuentos de jugadores para calcular ms/jugador. Run23 no imprimió relojes; run12 sí confirma CPU 1020/GPU 307 al inicio y al final. `gx_fifo_decode_ms` mide tiempo transcurrido, incluidas esperas; no CPU pura del worker.
- **Dos benchmarks de 90 s completados en consola**, portátil, CPU 1020/GPU 307/EMC 1331 al inicio y al final. Anterior: 59,3913 FPS, p95 18,6312 ms, p99 22,5669 ms, espera FIFO 0,309 ms/frame; P11: 59,8245 FPS, p95 17,1506 ms, p99 19,6526 ms, espera FIFO 0,187 ms/frame. Sin errores GX. **No es una prueba causal de ahorro:** el autoplay no repite cada frame; la anterior entró en escenas más pesadas al final (73 frames GPU >16 ms frente a 1 en P11). El mismo pico del frame 4115 persiste, 33,1 → 32,5 ms, con 19 muestras de espera GX en ambas y sin E/S/shaders. Logs: `nxlink-P11-baseline-20261028-113902.log` y `nxlink-MLBPowerPros2008-20261028-113447.log`; informes en `local/tmp/cpu/P11-console*`.
- Audio intacto. La NRO anterior está en `local/switch/build/P11-baseline.nro` y la candidata P11 en `P11-candidate.nro`. Enviar cualquiera con `--path mlbpowerpros2008/MLBPowerPros2008.nro` usa el mismo directorio de datos. El benchmark arranca un partido sembrado; no carga un estado guardado ni es una repetición idéntica de controles.
- Verificación: `mkswitch.sh` pasa (74 parches + linux + Switch y rebind), `treecheck.sh` y ambos `diff -rq` confirman runtime/Aurora idénticos. Compilación completa con `MLB_SWITCH_JOBS=4 bash tools/switch/build-nro.sh --graphics vulkan`: éxito, NRO de 114 MiB en `local/switch/build/MLBPowerPros2008.nro`; no cambió ninguno de los 48.223 archivos emitidos por el traductor. Checker de contenido y diff sin errores.
- Registros de esta tanda: `local/switch/logs/P11-{mkswitch,treecheck,build,wake-check,analysis-check}.txt`; símbolos nuevos en `elf-syms-P11.txt`. Ambas pruebas de consola usaron `WIICOMPILED_MATCH_BENCH=1 WIICOMPILED_MATCH_SECONDS=90 WIICOMPILED_SWITCH_PROFILE=1 WIICOMPILED_SWITCH_SPIKES=30 WIICOMPILED_SWITCH_SPIKES_MAX=256`.

## Tanda P13 (2026-10-28): texturas recreadas, probada en consola

- Fases **60** (`auto_mips::build_chain` 2–3× más rápido, idéntico byte a byte) y **61** (caché de texturas por contenido + pool LRU de 96 MiB, solo Switch; `WIICOMPILED_SWITCH_TEXSTATS=1`). Detalle y causa en `docs/ingenieria-inversa.md` (picos de fildeo). Snippets `local/tmp/cpu/P13-*.py`, pruebas en `local/tmp/cpu/P13-mips/` y `P13-test/`.
- Benchmark 90 s stock portátil (1020/307/1331): 59,42 fps, p95 18,22, p99 22,63; **0 picos >30 ms** (base 4, P11 1). Entró en la misma escena final pesada que la base: 193 frames tardíos frente a 231. Esa escena está **limitada por GPU** (73 frames con GPU >16 ms, p99 GPU 20 ms): siguiente frente si se quiere p99 limpio.
- Falta: prueba jugando (fildeo, toma inicial) con `WIICOMPILED_SWITCH_SPIKES=30 WIICOMPILED_SWITCH_SPIKES_MAX=256 WIICOMPILED_SWITCH_TEXSTATS=1`. Vigilar en el log dk `descriptors: all N image slots in use` (el pool ocupa descriptores).
- NRO: `local/switch/build/P13-candidate.nro`; anterior `P12-baseline.nro`.
- **Jugando (P13):** picos >30 ms por ventana frente a run23: menús 62→8, toma inicial 46→31, juego 2/6/4→1/1/3. Lo que queda de la toma inicial es **GPU** (p50 15,75, p95 20,75 ms). P14: barreras descartadas (≤0,25 ms aun sin ninguna). Siguiente: `WIICOMPILED_DK_PASS_TIMES=60 WIICOMPILED_DK_DRAW_TIMES=1 WIICOMPILED_DK_DRAW_PIXELS=2` en la toma inicial para ver qué dibujos/shaders pesan (vértices o píxeles) en las pasadas 0, 57, 58 y las de 188×128.

## Tandas P15–P19 (2026-10-28, Claude con subagentes Sonnet)

- **Fase 62:** `WIICOMPILED_SWITCH_PROFILE_WINDOW=<s>` (con `WIICOMPILED_SWITCH_SPIKES=30` y `WIICOMPILED_SWITCH_PROFILE=1`) imprime cada `<s>` segundos de una partida jugada los histogramas PC/LR del hilo principal (`[pwin]`). Analizador: `python local/tmp/cpu/P15-windows.py <elf-syms> <log> [top]` (ventanas, ms ocupados por frame, crecimiento entre ventanas ligeras y pesadas).
- **Fase 63:** nativas NEON de las IDCT del video THP (`thp_natives.cpp`): la intro pasa de 10,8 a 2,25 ms/frame. **No era el fildeo** (solo aparece en la intro).
- **Fases 64–65:** front-end GX más ligero (`WIICOMPILED_GX_P17=0` lo apaga) y objetos de textura host perezosos (`WIICOMPILED_GX_TEXMEMO=0`). ~0,2–0,3 ms/frame medido (participación GX del hilo principal −4,5%).
- **Descartado:** barreras deko3d (P14, ≤0,25 ms aun sin barreras); nativas de estado gráfico/esqueleto P18 (0,05 ms; crashean al arrancar: `Generated indirect dispatch profile 'base' omits translated winner 0x80045bcc`), código en `local/tmp/cpu/P18-*`.
- **Estado del hilo principal jugando** (perfil por ventanas, stock 1020 MHz): 13–15 ms ocupados de 16,6; código del juego traducido ~5,7–6 ms (plano: 1.132 funciones, la más cara 0,19 ms), **HLE GX + aurora front-end ~4,2–4,7 ms** (repartido en ~100 funciones: display lists 0,94, setters 0,99, texturas 0,95, TLUT 0,32, vtx desc 0,80, stream inmediato 0,58, publicación FIFO 0,27), runtime/llamadas ~2,4, audio ~0,9 (no tocar), nativas ~0,4. Libre: 0,2–0,7 ms.
- **El usuario probó con overclock de CPU a 1224 MHz y aún tiene bajones al fildear.** Por tanto no es solo CPU bruta del hilo principal: sospechar esperas/sincronización entre el hilo del juego y el worker GX (core 1, ~11 ms/frame de decodificación) o el GPU (toma inicial: GPU 20 ms). Medir esto primero.
- Logs: `nxlink-MLBPowerPros2008-20261028-143009.log` (antes, símbolos `elf-syms-P16.txt`) y `-163615.log` (fases 64–65, `elf-syms-P18b.txt`).

## Siguiente paso: sacar el GX entero del hilo del juego (decisión del usuario)

Objetivo: el mayor ahorro posible en el hilo principal (core 0) moviendo la capa HLE GX (lo que hoy hace el juego al llamar a la API GX: setters, display lists, texturas/TLUT, vtx desc, stream inmediato) a otro núcleo, como hacía la Wii con su FIFO por hardware. El juego solo debe encolar registros compactos; un worker (core 2, casi ocioso, o core 1 si cabe) ejecuta la HLE. Ahorro potencial ~3–4 ms/frame.

1. **Factibilidad primero:** qué estado GX lee el juego de vuelta de forma síncrona (`GXGet*`, sombra `__gx`, `GXGetVtxDesc`, escaneo de display lists que necesita el estado actual, `GXReadDrawSync`/tokens, callbacks, `GXDrawDone`, copias EFB que el juego lee, DCFlush/DMA de texturas y TLUT), y qué escrituras guest hace la HLE (objetos `GXTexObj`/`GXTlutObj` en memoria guest). Esas partes deben quedarse síncronas o resolverse con una sombra en el hilo principal; el resto se encola.
2. **Medir antes:** con 1224 MHz siguen los bajones; capturar con `WIICOMPILED_SWITCH_PROFILE_GX=1` (fase 59) y picos a 20 ms cuánto espera el hilo principal al worker GX en los frames de fildeo.
3. Implementar por partes detrás de interruptores, con pruebas diferenciales de host (como `local/tmp/cpu/P17-test/`, `P19-test/`) que comparen los bytes de FIFO/estado aurora generados, y A/B en consola con el perfil por ventanas.
4. Fidelidad intacta: mismo orden de comandos y mismo resultado en pantalla; audio sin tocar.

## GX fase 66: candidata de worker lista para prueba de consola

- `WIICOMPILED_GX_HLE_WORKER=1` activa la cola libnx en core 2. Sin la variable,
  conserva el camino anterior. La NRO Vulkan está en
  `local/switch/build/MLBPowerPros2008.nro` (SHA-256 `93bda05ab39c64953a09a8858a2a555c8a17c919a3266a50e578efc69f8e6a0a`);
  la anterior, `GX-Q66-baseline.nro` (SHA-256 `6d0b1ab24d2082cba079fe13b1577b52fa449a8c03ef9ee1d707f79008e597f2`).
- Encola 91 emisores escalares y tres snapshots de matrices/luz con valor propio;
  mantiene guest stores, parser de listas, objetos G7 y operaciones con punteros o
  resultados en el principal con fence. Es una fase del traslado, no el GX entero.
- Tres revisiones Luna/max cubrieron inventario, cola, snapshots y diferencial.
  El líder corrigió dos wake perdidos y la omisión de `GXEnd`, revisó los resultados
  y repitió las pruebas. Host: cola, wake determinista, negativos de copia y
  diferenciales de RAM/VCD/FIFO/`--wrap`; todos pasan. Build y enlace Switch
  completos con cuatro trabajos, 48.223 archivos traducidos sin cambios.
- `mkswitch.sh`, rebind, `treecheck.sh` y los dos `diff -rq` pasan. Fuente de fase 66:
  `tools/patches/wiicompiled-gx-offload-source.patch`; aplicación integrada en los
  dos parches Switch. El checker de contenido pasa. Los parches generados conservan
  26 líneas de espacios finales heredadas del árbol previo; `git diff --check`
  las señala aunque no son cambios de ejecución.
- Falta ejecutar A/B en hardware con el mismo camino de datos, primero worker=0,
  luego =1, registrando relojes, frames, p95/p99, esperas y GPU. Requiere que el
  usuario vuelva a poner netloader y avise «listo». No prometer 60 fps estables;
  la ventana GPU previa también excedió 16,6 ms en algunas escenas.

## Cómo se trabaja (flujo probado)

- **Patch de Switch:** se genera desde `local/tmp/switch_edit.py`, con fases 1–65 de `sub()` / `write()` y folds de los cambios al texto de fases anteriores.
  - `bash local/tmp/mkswitch.sh` (desde MSYS2) regenera `tools/patches/wiicompiled-switch.patch` y `-2.patch` (dos archivos por el límite de 512 KiB del repo) y valida la cadena sobre un árbol limpio con rebind.
  - `bash local/tmp/treecheck.sh` + `diff -rq local/switch/work/treecheck/runtime local/switch/work/mlb/src/runtime`: el árbol de build debe coincidir 100% con el que generan los patches. Hacerlo antes de cada commit.
- **Agentes:** el brief compartido está en `local/tmp/cpu/BRIEF.md`.
  - Los agentes editan el árbol de build `local/switch/work/mlb/src` y dejan un snippet en `local/tmp/cpu/<stream>.py`, con `FOLD_N` para el texto de fases anteriores.
  - El líder integra el snippet como fase nueva al final de `switch_edit.py` y aplica los folds.
  - **Los agentes nunca compilan el juego completo** (la PC se queda sin RAM).
- **Compilar:** `MLB_SWITCH_JOBS=4 bash tools/switch/build-nro.sh --graphics vulkan`.
  - Con **ccache** (caché en `local/switch/ccache`), los cambios en `.cpp` tardan 2–4 min.
  - Tocar `runtime/include/abi_bridge.h` u otro header que incluya el código traducido recompila todo (~30 min).
- **Probar en la Switch:** el usuario pone el netloader (botón Y en hbmenu, IP 192.168.0.105) y se lanza:
  `python tools/switch/nxlink.py 192.168.0.105 local/switch/build/MLBPowerPros2008.nro --wait 300 <variables>`
  - Benchmark: `WIICOMPILED_MATCH_BENCH=1 WIICOMPILED_MATCH_SECONDS=90`.
  - Diagnóstico de audio: `WIICOMPILED_AUDIO_STATS=1 WIICOMPILED_SOUND_TICK_STATS=1`.
  - Perfil: `WIICOMPILED_SWITCH_PROFILE=1`.
  - Perfil emparejado del worker GX (fase 59, opcional): `WIICOMPILED_SWITCH_PROFILE_GX=1` junto con picos. Añade líneas W de PC/LR con su instante, después de reanudar el principal; no escanea la pila GX. Descarta cruces de frame y cuenta errores. **Diagnóstico, no benchmark de rendimiento:** los SVC extra perturban los tiempos. Analizador: `python local/tmp/cpu/P11-console-worker.py <log> --syms <tabla> --label <salida>`.
  - Picos: `WIICOMPILED_SWITCH_SPIKES=30 WIICOMPILED_SWITCH_SPIKES_MAX=256` (sirve también jugando normal).
  - Archivos: `WIICOMPILED_SWITCH_IO_LOG=1`.
  - **Revisar siempre** `cpu_mhz` / `gpu_mhz` al inicio y al final: el usuario a veces tiene sys-clk con overclock.

## Interruptores de lo nuevo (todos activos por defecto; `=0` los apaga)

| Variable | Qué desactiva | Fase |
|---|---|---|
| `WIICOMPILED_COMPUTE_PREEMPT` | Puntos de revisión seguros en `PSMTXConcat`/`sqrt`/`fill_mem` | 51 |
| `WIICOMPILED_AI_PREEMPT` | Audio atendido cada 3 ms en esos puntos | 55 |
| `WIICOMPILED_AX_SPLIT` | Mezcla de audio repartida entre núcleos | 53 |
| `WIICOMPILED_GX_G7` | Atajos de texturas | 52 |
| `WIICOMPILED_GX_G6` | Listas de dibujo por referencia | 45 |
| `WIICOMPILED_GX_A3` | Ahorros GX de la ronda 3 | 37 |
| `WIICOMPILED_DK_TEV_FAST` / `_TEV_UNIT` / `_HW_CLEARS` / `_TILED_CACHE` | GPU deko3d | deko |

Además: `WIICOMPILED_SWITCH_RENDERER=vulkan` vuelve a Dawn/Vulkan, y `WIICOMPILED_IDLE_RETRACE=1` es opcional y sin probar.

## Trampas aprendidas

- **Heredocs:** en la herramienta Bash, un heredoc convierte `\\n` en un salto de línea real. Para texto con `\n` usar Edit, o `chr(92)` en Python.
- **Hilos en Horizon:** `std::thread::detach()` lanza una excepción y el juego cierra. Usar `threadCreate` de libnx.
- **Preempción:** no hacerla en la entrada de `InvokeIndirectCpu` (SelectThread pisa r3/r4 de la llamada en curso) ni dentro de comandos GX (corrompe el estado). Solo en llamadas `bl` del juego a nativas hoja, con el contexto completo guardado.
- **Caché de pipelines:** uno corrupto en la SD (`UserData/Cache/pipeline_cache.db`) puede tumbar cada arranque. La fase 50 valida las entradas.
- **Script de build:** no editar `build-nro.sh` mientras compila, porque bash lo lee en vivo. Tampoco pasar `-DCMAKE_*_COMPILER_LAUNCHER=` vacío: recompila todo.
- **Subagentes:** un subagente ejecutó `switch_edit.py` contra el árbol de build por accidente. `treecheck.sh` lo detecta.
- **Revertir un header global:** tarda 30 min sin ccache; con ccache, minutos.
- **Shell de verificación en esta PC:** MSYS2 no tiene `diff`; usar el de `C:/Program Files/Git/usr/bin` en el PATH, después de `/usr/bin:/bin` de MSYS2. Sin ese prefijo, `bash` puede resolver al de WSL. `local/tmp/P11-verify.sh` ejecuta `treecheck.sh` y los dos `diff -rq` con fallo real si hay diferencias.

## GX HLE worker experimental, fase 73

`WIICOMPILED_GX_HLE_WORKER=1` sigue siendo optativo y debe quedar apagado para
jugar. La medición de 90 s en Switch dio 45,52 fps frente a 58,86 fps con el
worker apagado, con los mismos relojes 1020/307/1331 MHz y diagnóstico activo.
La NRO Q73 y los logs son privados bajo `local/switch/`; el parche reproducible
está en `tools/patches/wiicompiled-gx-offload-source.patch`. Los tests de cola,
despertar, capturas de matrices/listas, arrays y wrappers pasaron. La equivalencia
visual de un partido completo y 60 fps estables no están demostradas. Análisis,
tabla A/B y siguiente arquitectura en `docs/gx-offload-feasibility.md`.

### Q75: bloque BP retirado (2026-10-29)

La candidata agrupaba ráfagas BP completas de 2–79 registros con cola HLE vacía.
Se retiraron helper/toggle/diagnóstico: en Q76 no ejecutó ningún bloque. Los
cinco sitios estáticos BP puros están en tres funciones que el dispatch Switch
sustituye por HLE (`GXInvalidateTexAll`, `__GXSetTmemConfig`, `GXSetTevColor`).
`gx_fifo.cpp` volvió exactamente al baseline Q73/phase65; se verificó con diff.

Pasaron los dos harness host (cola/captura y orden BP→draw con cuerpos reales
extraídos) y `P11-verify.sh`: runtime y Aurora reconstruidos coinciden exactamente
con el árbol compilado. El test negativo detecta un draw que adelanta al BP si se
omite la barrera existente. Los informes y pruebas están bajo
`local/tmp/cpu/GX-Q75-*`; las auditorías de bloques, guest epoch y el prototipo
Q76 también son privados. Los subagentes Luna/max
agotaron su cuota durante la revisión; el líder terminó los checks locales.
La NRO Q75 compiló (48.223 archivos traducidos sin cambios), SHA-256
`91a30aecf6828ce60830963565959256c8529a57f87ee7a0bc79af1331f7543d`,
guardada como `local/switch/build/GX-Q75-bp.nro`. La captura stock de 90 s dio
45,54 fps, p50/p95/p99 21,97/26,06/28,94 ms, cero errores de decode: sin mejora
apreciable frente a 45,52 fps de Q73. No es un replay bit a bit. Log privado
`nxlink-GX-Q75-bp-20261029-111618.log`. Los contadores iniciales no salieron porque
el benchmark usa `_Exit`; se corrigió el reporte periódico para la siguiente NRO.

### Q76: publicar varios comandos por aviso al worker

La candidata `WIICOMPILED_GX_HLE_BATCH=1` agrupa hasta 16 slots existentes por
publicación. Default off; `WIICOMPILED_GX_HLE_BATCH_PROFILE=1` imprime slots y
publicaciones cada cinco segundos. No usa el primer prototipo de payload combinado:
mantiene el orden de Submit/reentrada y publica antes de esperar una cola llena.
Watermark incluye staged; worker y predicado de sueño solo ven published.
Flush/FlushAll/Stop publican también tails parciales y trabajo de callbacks.

Pasó `GX-Q76-publish-test/run.ps1` con capacidades 16/64 y entorno batch on/off,
Q66 original y Q75-diff normal/`--staged-bp`. Las dos revisiones Luna/max no
encontraron un hueco de orden pendiente en esos casos. El build Switch y
`P11-verify.sh` pasaron; 48.223 archivos traducidos sin cambios. NRO privada
`local/switch/build/GX-Q76-publish.nro`, SHA-256
`444044c9717d02a9f1bd65bf10ec85660dd3fff462d34df6f5aa92e1fa71cf75`.
Batch-on en stock dio 45,9614 fps (4.137 frames/90,0103 s), p50/p95/p99
21,85/26,11/28,43 ms y cero errores GX. Se midieron 12,371 comandos por
publicación en 17 deltas completos dentro de grabación. `Flush` pasó a 18.792
muestras, `Submit` 12.566 de 88.483. La mejora frente a Q75 es pequeña y no se
atribuye causalidad. Log privado
`nxlink-GX-Q76-publish-20261029-113957.log`. Esta agrupación aún deja el scan
HLE, objetos y RAM guest en el principal. La NRO medida conserva el experimento
BP inactivo; el código final lo elimina e incluye `Idle()` solo en tests.
La limpieza recompiló y pasó Q66/Q76 y `P11-verify.sh`. NRO privada
`local/switch/build/GX-Q76-clean.nro`, SHA-256
`0493c0e5327528016e89c17fb9fb6f0ea1eb89ab74eb194ed5041f2f0b37ae8e`.
No se ha lanzado esa limpieza en Switch. El control batch-off usó la NRO
original `GX-Q76-publish.nro` y los mismos argumentos, cambiando solo
`WIICOMPILED_GX_HLE_BATCH=0`: 44,5163 fps, p50/p95/p99 22,55/26,46/29,38 ms,
cero errores GX, una publicación por slot. Log privado
`nxlink-GX-Q76-publish-20261029-115235.log`. La diferencia on/off es ~3,25%,
pero el perfil consulta reloj por publicación y sesga más el modo off; falta
medición sin diagnóstico y no es replay bit a bit. Worker/batch siguen default
off. Siguiente auditoría Luna/max: bloques textura/TLUT con identidad y estado
propios para eliminar barreras, no más ajustes pequeños de publicación.

### Q77: cargas de textura en la cola y contadores de barreras (2026-10-29, Claude + Sonnet) — veredicto: parar

`WIICOMPILED_GX_HLE_TEXTURES=1` encola `GXLoadTexObj` (snapshot por valor, `TrySubmit` con fallback) y `__GXSetSUTexRegs`; `WIICOMPILED_GX_HLE_FENCE_PROFILE=1` cuenta barreras por función y espera (armGetSystemTick). Tests de host Q66–Q77 pasan; árbol verificado. A/B 90 s stock 1020/307/1331, mismo NRO (`local/switch/build/GX-Q77.nro`):

| Config | fps | p50/p95/p99 ms |
|---|---|---|
| worker apagado | 59,35 | 16,67/18,13/22,82 |
| worker + batch | 46,64 | 21,58/25,52/28,67 |
| worker + batch + texturas | 46,64 | 21,54/25,78/28,36 |

Texturas: 100% aceptadas (1.310.720), su barrera desapareció, pero quedan 620–800 barreras/frame (`GXInitTlutObj` 240–300, `GXSetProjection` ~50, `GXSetCopyFilter` 40–60, `GXCopyTex` 20–30; `GXGetCPUFifo` 2/frame de 0,3–0,5 ms cada una) y la espera total en barreras es solo **1,9–2,6 ms/frame**, mientras el frame sube ~5 ms. Aun con cero barreras quedaría ~19 ms > 16,7 sin worker: **encolar llamada por llamada cuesta tanto como ejecutar el HLE** (miles de llamadas GX diminutas por frame). Mover el GX con esta granularidad no puede ganar; el worker queda apagado por defecto y no se debe seguir ajustando. Logs `nxlink-GX-Q77-20261029-1301*.log`, `-1304*`, `-1307*`.

## P20–P23 (2026-10-29, Claude + Sonnet): costo por jugador

- **Overclock del usuario:** 1224 MHz aún tiene bajones al fildear; **1428 MHz no**. Hace falta ~30–40% menos CPU en los frames pesados para stock.
- **Fase 67:** `WIICOMPILED_SWITCH_PROFILE_DL=1` (con picos libres) agrupa las muestras del hilo principal por llamadas a `GX__CallDisplayList` del frame anterior; `python local/tmp/cpu/P20-buckets.py <syms> <log>`. Permite comparar builds a igual carga de dibujo.
- **Mapa del costo por jugador** (`local/tmp/cpu/P21-model-draw-RE.md`): dos pipelines de ~28% cada uno en frames pesados: dibujo de modelos `80060B68`→`800614A8`(vtable)→`80061150` (por material: luces, TLUT `800537B4`, bind `80053464`, TEV `800452E4` de 12 llamadas; por malla: matrices, arrays, DL; ~25–45 llamadas GX por lote, ~294 lotes/frame) y sprites/cuadros `8004A0B0`/`8004ABA4` + matrices `80046030`/`80045DF8` (floats crudos al FIFO: el costo de `HleFifoWrite`).
- **Fase 68:** la cola de Codex (fase 66) hacía pagar a cada llamada GX un `Intercept()` fuera de línea y a cada llamada con puntero un flush + relectura VCD **aun con el worker apagado**. Ahora inline / no-op con la cola inactiva. Picos >30 ms en las mismas escenas (frames 2k–7k): 240 → 62. Log `nxlink-MLBPowerPros2008-20261029-142345.log`.
- **Nativas del juego no pagan:** P23 (bind de textura `800613BC`/`800537B4`/`80053464`, exacta en 400.000 casos qemu) ahorra 0,02–0,05 ms: ~70% de sus instrucciones son accesos a memoria guest que la exactitud conserva, las llamadas HLE ya eran directas y el registro de nativas cuesta ~150–200 instrucciones por llamada. No integrada; código en `local/tmp/cpu/P23-*`. La memoria guest ya es plana en Switch (base + bswap).
- **Regla del perfil de dispatch indirecto** (causa del crash P18): el traductor lee los `REGISTER_NATIVE_FUNCTION[_AS]` con regex sin preprocesador; una registración bajo `#if` falso deja la tabla generada sin el ganador traducido (`omits translated winner`). Registrar siempre sin `#if`.
- **Dónde queda el costo real:** dentro de la capa HLE GX (texturas/TLUT ~1,3 ms a 600 DL) y la toma inicial es **GPU** (~20 ms a 307 MHz).

## HLE1: tanda 1 del pipeline de modelos (2026-10-29)

Candidata implementada en fases 69–71 de `local/tmp/switch_edit.py`, reproducida
en los dos parches Switch. No cambia registros nativos ni headers del traductor.

- `WIICOMPILED_GX_MODEL_TEV=0` desactiva el replay de `GXSetTevOp` cuando sus
  registros vivos ya coinciden con el resultado y la agrupación de canales
  combinados. Conserva todos los bytes BP/XF, `bpSent` y dirty flags; no omite
  escrituras. Grabación de listas usa el camino anterior.
- `WIICOMPILED_GX_MODEL_TEXTURE=0` desactiva el snapshot de descriptor en RAM
  plana y la caché de decodificación que separa el word de usuario. Compara los
  bytes, conserva el valor actual de usuario y no reutiliza texeles ni cargas.
  G7 apagado también desactiva este camino.
- `WIICOMPILED_GX_MODEL_TLUT=0` desactiva el memo por valor de la última identidad
  de paleta. Conserva el contrato A3 de generaciones, la creación de identidades
  al vaciar el mapa de 4096 entradas y la invalidación ante llamadas sin A3.
- `WIICOMPILED_GX_MODEL_PROFILE=1` imprime contadores opcionales de hit/miss
  acumulados, prefijo `[model-hle]`. Worker HLE permanece apagado.

Pruebas privadas en `local/tmp/cpu/HLE1-test/`; `run.ps1` compila cuerpos reales
extraídos y ejecuta la campaña. Pasaron 250.000 pasos TEV/canales comparando
estado y FIFO, 400.000 decodificaciones directas y 800.000 pasos de secuencias de
textura con P19/G7 on/off y dos políticas de mapeo. Las 180.000 operaciones TLUT
comparan identidades/versiones/digest/generación, contadores A3, objetos Aurora,
bytes FIFO y callbacks de reemplazos; incluyen casos dirigidos de límite de
capacidad y ruta legacy. Ocho mutantes deben fallar. Q77 pasó en capacidades
16/64. Son pruebas con entorno host simulado; no demuestran imagen GPU idéntica.

`P11-verify.sh` confirmó `runtime and aurora trees identical`. Encontró restos
privados de P23 en el árbol compilado (archivo de nativas y opciones CMake), que
se preservaron en `HLE1-test/unused-P23-*` y se retiraron del árbol para que el
build corresponda al parche. La compilación Horizon pasó con cuatro jobs y
48.223 archivos traducidos sin cambios. NRO privada:
`local/switch/build/HLE1-model.nro`, SHA-256
`c4734672f83a54380497b0867d8aadcec61084e8c676566f56f0359c1dac4584`.
Símbolos: `local/switch/logs/elf-syms-HLE1.txt`.

Se ejecutaron dos capturas de consola, activa y control TEV/texturas apagados.
TLUT siguió activo en el control pese al argumento; los contadores lo detectaron.
La comparación no demuestra mejora global de fildeo. Resultados, límites y
archivos exactos: [medición HLE1](hle-model-round1.md).

**Revisión posterior, fases 72–73:** se corrigió el hash de descriptores, que
descartaba los bits de dirección al elegir cubeta; las capturas de sombra en RAM
plana pasan de cuatro llamadas escalares a un snapshot big-endian equivalente.
La caché TLUT retiene 128 identidades por valor, conserva invalidación por
capacidad/legacy y toma la generación una sola vez en los fallos. Folds en
37/69/71; el resto queda como fases nuevas reproducibles.

Pasaron diferenciales y build Horizon, sin modificar los 48.223 archivos
traducidos. NRO privada `local/switch/build/HLE1-round2.nro`, SHA-256
`e81cd3c0622ac1822c1124d6b316bac4163794c6692cf7e14047c210973920fa`;
símbolos `local/switch/logs/elf-syms-HLE1-round2.txt`. No atribuirle los números
de consola de la versión inicial.
El usuario pidió priorizar más código y evitar seguir repitiendo pruebas
manuales; se usaron los diferenciales automáticos existentes para esta revisión.

**Medición posterior:** log `nxlink-HLE1-round2-20261029-182140.log`, seis
volcados completos, cierre normal. Usuario confirmó mismos relojes sin
overclock. Aciertos textura/TLUT: 45,9%/75,5% frente a 28,0%/13,4% iniciales.
En cubetas comunes 240–479, CPU ocupada muestreada estandarizada 9,541 →
8,992 ms (−0,549 ms); resultados heterogéneos entre escenas, sin replay idéntico
ni garantía de ahorro causal. No hay errores GX registrados. El usuario nota
una mejoría leve, pero el fildeo sigue sin 60 fps estables. Detalle y límites en
[la actualización del informe](hle-model-round1.md#medición-de-la-revisión-posterior-a-0918d42).

## GX batch2: listas y FIFO, fases 74–76

Implementados y compilados tres atajos: F32 DIRECT escalar/por ráfagas, append de
payload XF incompleto y uso de tablas de scan por referencia para listas simples
cacheadas. Mantienen llamadas/orden, scratch del parser y fallbacks; no se
registran nativas nuevas ni se modifica audio o código generado.

`WIICOMPILED_GX_BATCH_FIFO=0` y `WIICOMPILED_GX_BATCH_DL=0` los apagan por separado;
`WIICOMPILED_GX_BATCH_PROFILE=1` habilita los contadores opcionales `[gx-batch]`.
Detalles y evidencia en [GX batch2](gx-batch2.md). Pasaron diferenciales on/off,
siete controles negativos, regeneración del parche, P11 y build con cuatro jobs.
NRO privada `local/switch/build/GX-batch2.nro`, SHA-256
`4f5031436d6331bc671a4764a78a08b300b9d0d903b58051402b86fe0926fe7c`;
símbolos `local/switch/logs/elf-syms-GX-batch2.txt`.

Pendiente de medición en consola; usar como referencia HLE1-round2 y su log
`nxlink-HLE1-round2-20261029-182140.log`. No se ha enviado esta candidata a la
consola. Mantener las sondas cortas y no repetir partidos para avanzar marcador.

## GX batch3: arrays y VAT, fases 77–78

El usuario pidió continuar programando y probar después; posteriormente confirmó
que estaba en netloader y se envió la candidata. Se mantiene la condición de
medir sin overclock. Esta captura basta para la primera revisión; evitar
repetir partidos para ampliar muestras.

Se añadió resolución de arrays de vértices/XF dentro de páginas RAM con bias
writable válido, evitando Contains más GuestToHostPtr en ese caso. Cruces,
páginas parciales, bias ausente y spans vacíos o con wrap mantienen la ruta
anterior. No retiene punteros entre llamadas. VAT aprovecha la igualdad de filas
ya mantenida por G6/A3, independiente de cambios de generación solo por VCD.
No cambia las publicaciones que emitía la comparación anterior.

`WIICOMPILED_GX_BATCH_PREP=0` desactiva ambos cambios; los contadores opcionales
de batch2 ahora incluyen arrays directos/fallback y filas VAT omitidas.
Pasaron diferenciales activos/apagados, cinco controles negativos, regeneración,
P11 y build Horizon con cuatro jobs. Los 48.223 archivos traducidos siguen sin
cambios. Evidencia y límites en [preparación GX](gx-preparation.md).

Candidata privada `local/switch/build/GX-batch3.nro`, SHA-256
`1a0c2df102e0a3c715623937e997e8153e98234946e52502b5febdcf99433789`;
símbolos `local/switch/logs/elf-syms-GX-batch3.txt`. Incluye batch2. Para una
comparación futura completa, desactivar FIFO, DL y PREP en la misma build;
cada interruptor controla su parte por separado.

**Primera captura GX-batch3:** log `nxlink-GX-batch3-20261029-191939.log`.
El análisis fija una instantánea de las 19:24:44, con siete volcados completos
y otro iniciado. En las cubetas compartidas 240–479, CPU ocupada muestreada
HLE1-round2 → batch3: 8,764 → 8,104 ms (−0,660 ms), heterogénea entre escenas,
sin replay ni ahorro causal probado. FIFO y VAT bajan; arrays no mejora en esa
comparación. Los contadores opcionales añaden aproximadamente 0,194 ms. DK
atribuye los picos a CPU; ninguna ventana de la instantánea tiene GPU >16 ms.
Siguen picos de 30–40 ms o más. Detalles, pesos y limitaciones en
[la medición GX](gx-preparation.md#primera-medición-en-consola).

El usuario recibió indicación de cerrar tras una sonda corta; al tomar la
instantánea la captura seguía abierta y la confirmación visual estaba pendiente.
No confundir esta instantánea con el log completo posterior ni afirmar 60 fps
estables. Archivos de análisis bajo `local/tmp/cpu/GX-prep-test/`.

**Cierre posterior:** conexión terminada normalmente. Doce ventanas DK,
19.519 presents y cero frames GPU >16 ms en todo el log. El análisis CPU
conservador usa once de doce inicios de volcado; `cpu-priorities.txt` conserva
la distribución. Priorizar preparación/envío GX por modelo, despacho indirecto
y origen de asignaciones/copias; el coste está repartido entre muchas funciones.
Los contadores activos tienen coste propio y no cuentan como progreso de juego.
El usuario identificó la CPU como prioridad. Sigue pendiente su confirmación
visual; no se inició otra prueba de consola.

## Fases 79–80 (2026-10-29, Claude + Sonnet) y parche en tres archivos

- **Fase 79 (P25):** `InvokeIndirectCpu` rápido (`runtime/src/abi_dispatch_fast.cpp`, definición fuerte que gana a las copias weak del header; tabla global 2-vías de 2048 entradas): ~33 instrucciones por acierto frente a ~62, fallos de memo 21% → ~1,4%. Solo destinos traducidos sin guardas; nativas/guardas/otros contextos van por el cuerpo original. `WIICOMPILED_DISPATCH_FAST=0` lo apaga. Tras compilar, `nm -C WiiCompiled.elf | grep ' InvokeIndirectCpu('` debe mostrar `T`. 45,7 M llamadas en host sin diferencias.
- **Fase 80 (P24):** asignaciones, locks y copias del hilo principal: bombeo de red/NAND sin deque ni locks cuando no hay nada, lecturas diferidas sin mutex fuera de páginas cubiertas, casco de destinos de copia EFB, índice de texobj por desplazamiento, copia DVD por páginas con `memcpy`, `cpWrites` reutilizado, poll de `GX__Begin` con tick del sistema; fold en la fase 33 (`kDlScanFrontSlots` 1024 → 4096). `WIICOMPILED_ALLOC_FAST=0`, `WIICOMPILED_GX_TEXINDEX_ROTATE=0`, `WIICOMPILED_DVD_FAST_COPY=0`.
- **Tres parches Switch:** ya no caben en dos de 512 KiB; `mkswitch.sh`, `treecheck.sh` y `tools/switch/build-nro.sh` aplican `wiicompiled-switch`, `-2` y `-3`.
- **Medición limpia en consola** (sin contadores que impriman; la captura GX-batch3 de Codex estaba contaminada por ~5.600 líneas `[gx-batch]` desde el hilo principal, que causan picos): log `nxlink-MLBPowerPros2008-20261029-202219.log`, símbolos `elf-syms-P24.txt`. Picos >30 ms ya jugando (frames >7000): 4 en ~9.800 frames (~0,4/1000) frente a ~1,5/1000 en la fase 68; intro + toma inicial (frames 1,8k–7k): 31 frente a 65. Los 50 picos tempranos (<1.737) son cargas con E/S en menús. Nota: **no activar `WIICOMPILED_GX_BATCH_PROFILE`/`WIICOMPILED_GX_MODEL_PROFILE` para medir tiempos.**

## Fases 81–82 + audio (2026-10-29, Claude + Sonnet)

- **Fase 81:** las ventanas `[pwin]` también imprimen el histograma de los frames que pasan de 17 ms (`[pwin] late=` + `Q`); analizador `python local/tmp/cpu/P26-latewin-report.py <syms> <log>`. En frames lentos (dock, stock) ~48% era HLE GX + Aurora, ~30% juego, ~5% audio.
- Interruptores de `GxBatch` (fase 74) leídos una vez al arrancar (fold): `CountHit` costaba 0,7% de los frames lentos con el perfil apagado.
- **Fase 82:** planes de publicación de formato de vértices por contenido, atributos float inmediatos con cachés por generación y memo VCD por contenido (`WIICOMPILED_GX_VTXPLAN`/`_VTXF32`/`_VCDKEY` =0 los apagan). Folds en 22/44/64/74. ~6 M casos de host sin diferencias.
- **Audio (folds en 32 y 43):** la nativa MIX salta tramos de voces ociosas en un bucle corto (52–61% menos instrucciones) y el reverb hace prefetch de las líneas de retardo. `WIICOMPILED_NATIVE_MIX_FAST=0` los apaga. 75.000 casos qemu idénticos; **el usuario confirmó de oído que el narrador suena bien**.
- **Consola (portátil, stock en el partido):** frames tarde por tramo de ~30 s 5–14% (antes 12–22% en dock), casi todos por CPU. Log `nxlink-MLBPowerPros2008-20261029-223358.log`, símbolos `elf-syms-P29.txt`. El inicio de esa corrida tenía overclock; la toma inicial repetida al final, a stock: 945 frames tarde, 944 por GPU (p95 GPU 21 ms).
- **Toma inicial:** en portátil limita el GPU (307 MHz; ~60 pasadas, sombras por jugador, ver P14); en dock limita la CPU. Hacen falta ambos frentes.
- **Ideas pendientes:** portar a PC/Linux/Deck las optimizaciones HLE no exclusivas de Switch (hoy viven en el parche Switch con guardas `__SWITCH__`); listas de dibujo ya traducidas cacheadas (RAM por CPU); mods de callnames (`sound/voiceN.bin`) y animaciones como proyecto posterior.
- Disco C: del usuario casi lleno; `docker_data.vhdx` de 40 GB quedó tras desinstalar Docker (puede tener datos de conch: decide el usuario).

## P30: compresión hardware del EFB (2026-10-29)

El usuario pidió implementar primero, sin esperar una prueba y sin interruptor.
`tools/switch/deko/aurora/dk_objects.cpp` permite compresión hardware en los
render targets de color y profundidad y elimina los dos interruptores anteriores
de compresión. No añade instrumentación. Es código deko versionado directamente;
no cambia runtime/Aurora, fases del parche, audio ni código generado.

Baseline privado conservado en `local/switch/build/P30-before-compression.nro`
(SHA-256 `0cda74e4db56f16cc8222615a53ff0f35366310738ce7da8441047c73cb0ff3d`).
Las dos corridas de rendimiento usaron solo las estadísticas periódicas
existentes. PASS_TIMES/DRAW_TIMES/DRAW_PIXELS/SHOT y perfil CPU/picos apagados;
no se mezclaron capturas o instrumentación por dibujo con esos tiempos.

Build Horizon completado con cuatro jobs: 0 archivos traducidos actualizados,
48.223 sin cambios. Candidata privada `local/switch/build/P30-compression.nro`,
SHA-256 `1677bbf4c0db19b1a928f84bec5625cd96f31ef4b8bf56a2076ea29cdedc6c1a`.
Pasaron `git diff --check` y `tools/check_no_game_data.py --all`. El primer
build dentro del sandbox falló al preparar .NET; el mismo comando fuera del
sandbox compiló correctamente.

Primera corrida limpia enviada tras el «netloader listo» del usuario:
`nxlink-P30-compression-20261029-225915.log`. Arrancó en handheld con
PASS_TIMES/DRAW_TIMES/DRAW_PIXELS/SHOT y perfil CPU/picos apagados. Frames
5119–6709: 53,0 presents/s, GPU p50/p95/p99 16,0/20,0/20,0 ms,
541/1591 frames tarde, los 541 con GPU >16 ms. Ventana siguiente 6710–8501:
59,7 presents/s, GPU 15,75/16,25/16,25 ms y 23/1791 tarde, ninguno por GPU.
No había shaders omitidos/fallidos ni mensajes deko3d.

Control limpio posterior, cerrado normalmente:
`nxlink-P30-before-compression-20261029-230826.log`, handheld y compresión
apagada. Comparación de las ventanas pesadas de 30 s:

| Medida | Control (6654–8232) | Compresión (5119–6709) |
|---|---:|---:|
| Presents/s | 52,6 | 53,0 |
| GPU p50/p95/p99 (ms) | 17,0 / 21,0 / 21,25 | 16,0 / 20,0 / 20,0 |
| Frames tarde (>18 ms entre presents) | 592/1579 (37,5%) | 541/1591 (34,0%) |
| Tarde con GPU >16 ms | 591 | 541 |
| Dibujos por frame | 560,0 | 560,4 |
| Pasadas por frame | 38,2 | 33,9 |

El usuario confirmó la misma configuración, equipos y estadio y no vio ninguna
diferencia gráfica. El indicio es ~1 ms menos GPU en los percentiles pesados;
no es un replay del mismo estado ni una prueba causal aislada: las ventanas
mezclan escenas y el número de pasadas difiere. No quedaron relojes registrados
y no se compararon capturas píxel a píxel. No atribuir estos números a 60 fps
sostenidos, mayor cobertura recomp ni progreso de partido. Ambas conexiones
nxlink terminaron; no queda un monitor corriendo. Tras otra confirmación de
netloader, se reenvió `P30-compression.nro` a
`mlbpowerpros2008/MLBPowerPros2008.nro` con los diagnósticos apagados y
`--no-server`; transferencia completada (exit 0). La SD queda con la versión
modificada, sin iniciar otra captura de rendimiento.

## P31–P32: GPU alfa y CPU FIFO XF (2026-10-29)

El usuario pidió continuar con GPU y luego CPU, manteniendo cambios directos
sin interruptores nuevos y sin diagnósticos adicionales en las mediciones.

- **P31, GPU:** `tev_fast_rewrite` reutiliza `tev_byte_f32` para el byte de la
  comparación alfa. Conserva clamp y redondeo. Semilla de módulos revisada para
  invalidar la variante anterior de caché. Test reproducible sin datos del juego:
  `python tools/switch/deko/test_tev_alpha.py local/tools/llvm-mingw-20260616-ucrt-x86_64/bin/clang++.exe`.
  Pasó para los 1.065.353.217 floats entre 0 y 1, límites del clamp,
  fallback/idempotencia y cambio de clave. El test de reescritura falló antes
  del cambio y pasó después. NRO GPU sola: `local/switch/build/P31-alpha.nro`,
  SHA-256 `77dc8f1a5f683b092e8679666908358e1a50bd69cedcc3ec618e16e4c9d125aa`.
- **P32, CPU:** a partir del perfil P29 existente, se trasladó
  `TryIncompleteXfFifoWord` del parser grande a la entrada pequeña. No cambia
  los bytes, el despacho final ni los callbacks. Prueba local:
  `python local/tmp/cpu/P32-test/run.py`; 4.875.000 operaciones diferenciales,
  3.000 alias y regresión de entradas al parser. Esta regresión falló antes y
  pasó después. Conserva el camino de grabación y los fallbacks existentes.
  Fase 83 registrada con folds en 75/82 por `local/tmp/cpu/P32-fold.py`.
  Regenerados los tres parches (solo `-2.patch` cambió); P11 pasó y confirmó
  runtime/Aurora idénticos al árbol reconstruido.

No se tocaron audio ni código generado (48.223 archivos sin cambios en ambos
builds). P31 y P32 compilaron con cuatro jobs. NRO combinada privada:
`local/switch/build/P32-alpha-xf.nro`, SHA-256
`7688d51094f81a073467e16ab3cb962abeb156cc64636d6c12d4740036aa87e1`.
El ELF AArch64 confirma una entrada de 160 bytes de pila en el parser general,
que ya no se recorre para las palabras XF intermedias (el front usa 32 bytes).
P11, el test GPU final y el control de contenido pasaron; la cadena de patches
conserva las 26 líneas de espacios finales heredadas conocidas. No hay cambios
de espacios finales nuevos en el diff de esta tanda.

**Sonda de consola terminada (2026-10-30):** P32 enviada tras «listo», log privado
`nxlink-P32-alpha-xf-20261029-235853.log`. Handheld, diagnósticos adicionales
apagados; se excluyó el arranque con compilación de caché nueva. Ventanas sin
compilaciones activas, shaders fallidos/omitidos ni mensajes deko3d:

| Frames | Presents/s | GPU p50/p95/p99 ms | Frames tarde (por GPU) |
|---|---:|---:|---:|
| 4962–6548, pesada | 52,9 | 15,75 / 20,75 / 20,75 | 586/1587 (582) |
| 8286–10078, juego | 59,7 | 14,00 / 14,25 / 14,75 | 42/1793 (1) |
| 10079–11854, juego | 59,2 | 12,25 / 14,50 / 15,00 | 107/1776 (4) |
| 11855–13564, juego | 57,0 | 14,75 / 15,50 / 15,50 | 286/1710 (2) |

No hay mejora causal demostrada frente a P30: escenas mezcladas, sin replay ni
control emparejado, y sin relojes registrados. No usar el ~1 ms previo de P30
como resultado de P31/P32. El usuario cerró la captura y pidió continuar CPU;
nxlink terminó normalmente y no queda receptor corriendo. P32 sigue instalada.
La comprobación visual específica de P32 quedó sin respuesta; no se capturaron
píxeles en esta corrida. Prioridad siguiente: CPU, sin más sondas GPU por ahora.

## P33–P34: CPU, publicaciones parciales de vértices (2026-10-30)

El usuario pidió seguir CPU tras cerrar P32. Sin nuevas sondas GPU. Se trabajó
en `aurora-main/lib/dolphin/gx/gx_vtx_plan.inc`: P28 aún retornaba al bucle
atributo por atributo cuando cambiaba parcialmente un VAT/VCD. Ahora los planes
conservan los probes del prefijo sin cambios y agrupan las escrituras de la cola
forzada. VAT usa máscaras por entrada y trata NRM/NBT en orden; VCD usa la
propiedad de bits por entrada y detecta la reparación inicial de bits normales.
Comparten las escrituras finales del VCD forzado. Fallbacks/flags/contadores
conservados; sin interruptores ni diagnósticos nuevos, audio y GPU sin tocar.

Pruebas privadas reproducibles (cuerpos reales extraídos, datos sintéticos):

- `python local/tmp/cpu/P33-test/run.py after`: 160.121 publicaciones aleatorias
  de estado/probes/contadores y 6.144 casos VAT dirigidos; baseline falló la
  regresión de cambios parciales antes de editar.
- `python local/tmp/cpu/P34-test/run.py after`: misma comparación completa y
  17.920 casos VCD dirigidos, incluidos flags normales no booleanos y reparación
  de los bits de normales; baseline también falló antes de editar.
- `python local/tmp/cpu/P33-test/negative.py`: seis implementaciones rotas
  detectadas (prefijo VAT/VCD, dirtyVAT, solapamiento normal, dueño de bit y
  contadores). No se activó instrumentación en consola.

Medianas de cinco tandas de 500.000 llamadas en host, FIFO simulado; las
ejecuciones before/after conservan las mismas entradas y checksum. No extrapolar
estos ns a ms/frame de Switch:

| Caso | Antes (ns/llamada) | Después (ns/llamada) |
|---|---:|---:|
| VAT sin cambios | 29,41 | 29,48 |
| VAT cambio en primera entrada | 71,69 | 21,23 |
| VAT cambio en última entrada | 85,94 | 44,57 |
| VCD ya forzado | 10,10 | 10,21 |
| VCD sin cambios | 22,92 | 23,28 |
| VCD cambio en primera entrada | 37,90 | 15,19 |
| VCD cambio en TEX0 | 64,23 | 21,96 |

Fuentes baseline, resultados y benchmarks en `local/tmp/cpu/P33-test/` y
`P34-test/`. Folds de fases 84/85 sobre el archivo completo de fase 82 mediante
`local/tmp/cpu/P33-P34-fold.py`; `switch_edit.py` validado con `compile()`.
Regenerados los tres parches (solo `wiicompiled-switch.patch` cambió). P11 pasó:
runtime y Aurora idénticos al árbol reconstruido. Build combinado con cuatro
jobs completado: 0 archivos traducidos actualizados, 48.223 intactos. NRO
privada `local/switch/build/P34-partial-vtx.nro`, SHA-256
`8675274bace9d00217bd2eb2aa701112fd1706315fcc7e15883c17be5c455c7a`.
`git diff --check` y el control de contenido pasaron.

**Sonda de consola terminada:** enviada P34 tras «listo ya puedes medir again».
Log privado `nxlink-P34-partial-vtx-20261030-004451.log`; handheld, sin
diagnósticos adicionales, tiempos por pasada/dibujo y contadores de píxeles
apagados. Caché caliente: 151 módulos, cero compilaciones durante las ventanas,
shaders fallidos/omitidos y mensajes deko3d. Se excluyen menús/carga y la
transición de presentación a juego; se saltó el vídeo antes que en P32.

| Frames | Presents/s | GPU p50/p95/p99 ms | Frames tarde (por GPU) |
|---|---:|---:|---:|
| 5364–6963, pesada | 53,3 | 13,25 / 20,75 / 21,00 | 584/1600 (581) |
| 8689–10477, juego | 59,6 | 13,50 / 14,50 / 17,25 | 67/1789 (15) |
| 10478–12258, juego | 59,3 | 14,25 / 14,50 / 14,75 | 75/1781 (2) |
| 12259–14023, juego | 58,8 | 14,00 / 15,00 / 15,00 | 178/1765 (3) |
| 14024–15810, juego | 59,6 | 14,00 / 14,50 / 15,00 | 57/1787 (3) |
| 15811–17584, juego | 59,1 | 14,25 / 15,00 / 15,00 | 80/1774 (2) |

En las cinco ventanas de juego hubo 457/8896 frames tarde, 25 con GPU >16 ms
y 432 clasificados por el runtime del lado CPU. Esto no mide percentiles del
hilo principal ni identifica por sí solo la función causante. La toma pesada
sigue limitada por GPU: p95 20,75 ms, como P32; 53,3 frente a 52,9 fps no
demuestra mejora causal. Sin replay/control emparejado ni relojes registrados,
tampoco se atribuye al cambio la variación de las ventanas de juego. Pendiente
comparación de píxeles y confirmación visual específica de P34. nxlink terminó
normalmente al cerrar la salida; no queda receptor corriendo. P34 queda
instalada. No se revirtió el ahorro de trabajo probado en las rutinas host,
pero no se declara aún una ganancia de fps o ms de CPU en Switch.

## P36: CPU, colores inmediatos y revisión del batazo (2026-10-30)

El usuario pidió seguir optimizando CPU y revisar la pelota después del
batazo, sin más comparaciones manuales por ahora. Pregunta opcional pendiente:
si el bajón es al contacto o durante vuelo/fildeo. No se inició otra captura.

`gx_batch_fifo.inc` añade `TryDirectColorFifoWrite`, llamado por un enrutador
`HleFifoWriteGeneral`; el cuerpo anterior es `HleFifoWriteGeneralSlow`.
La primera versión ponía el color en la entrada y aumentaba su pila AArch64
de 32 a 64 bytes, con más spills en los floats. Se separó ese enrutador para
preservar la entrada original. Reutiliza `ColorByteSize`, `DecodeColorBytes` y la
finalización de atributo existente (renombrada `FinishDirectFifoAttribute`).
Escrituras 0/4, 1 y 2 bytes copian al mismo scratch. Solo consume el color
actual: una escritura que cruza al atributo siguiente, grabación, begin no
iniciado, espacio insuficiente y condiciones rechazadas mantienen el parser.
Sin contadores, logs, estado nuevo ni interruptor; audio y GPU sin cambios.

Pruebas privadas `local/tmp/cpu/P36-test/`:

- `run.py`: cuerpos reales frente al parser pre-batch2; 1.625.000 operaciones
  y 1.000 alias por configuración, más 56.079 estados dirigidos. Se ejecutó con
  FIFO activo, apagado y VTXF32 apagado: 4.875.000 operaciones, 3.000 alias y
  168.237 estados. Compara estado completo, scratch, bytes y orden de llamadas,
  incluido el estado observado en los callbacks. Cubre formatos de color,
  ambos atributos, fragmentos, grabación, colores finales y extremos del ring.
- `bench.py` reproduce el fallo de la regresión en la fuente P34 (una entrada
  al parser general para RGBA) y compara P34/P36 sin el contador de entradas
  del test. Cinco rondas alternadas de 1.000.000 colores, mismo checksum:
  empaquetado 123,731 → 106,604 ns/color; cuatro bytes separados 135,610 →
  115,934. Host con Aurora simulada: no extrapolar a ms/frame de Switch.
- `negative.py`: detecta alfa incorrecto, omitir finalización y aceptar colores
  durante grabación. Resultados en `results.txt`, `before-results.txt`,
  `bench-results.txt` y `negative-results.txt`.

Fase 86 plegada en 74/82 mediante `local/tmp/cpu/P36-fold.py` y `compile()`
validado. `mkswitch.sh` pasó toda la cadena; cambian los parches primero y
segundo. `P11-verify.sh` confirma árboles runtime/Aurora idénticos. Build
Horizon con cuatro jobs pasó: 0 archivos traducidos actualizados y 48.223 sin
cambios. Logs `P36-{mkswitch,verify,build}.txt`. El ensamblado final confirma
32 bytes de pila en `HleFifoWrite`, como P34, frente a los 64 de la primera
colocación del atajo. Archivos `before-HleFifoWrite.asm`,
`after-HleFifoWrite.asm` (intermedio) y `final-HleFifoWrite.asm` en P36-test.
NRO final privada `local/switch/build/P36-direct-color.nro`, SHA-256
`ccfabfc98afb1bd865af62b1ae422aa24eb26b48d9d2fb997fb28df0a561dcff`.
No enviada: P34 sigue instalada. No se atribuye ganancia de fps/CPU por frame
en Switch; pendientes medida limpia e imagen. No quedan capturas abiertas.

**P35 no integrado:** experimento privado de copia XF por bloque, probado y
compilado, pero se retiró al revisar que el emisor caliente `0x8004A0B0`
genera vértices, no matrices. La NRO `P35-matrix-burst.nro` es experimental,
no se envió y no representa la versión final. No atribuirle ahorro al juego.

**Pelota:** revisada la cámara `0x808F1C5C` → `0x80C779D4` (LR `0x808F1CD8`).
Esto no identifica el cálculo físico. `local/tmp/cpu/P35-test/review-profile.py`
reanálisis privado de P29: 3150 muestras Q entre 90–240 s; 77 en parser general,
27 en entrada de ráfagas y 145 en `0x8001EAE0`/`0x8004A0B0`. Q solo observa
lo ejecutado después de 17 ms: no descartar física que acabó antes. El
histograma P de todos los frames sí contiene lógica del partido; las ventanas
mixtas no identifican los instantes de contacto/vuelo. No hay una atribución
causal del bajón a la pelota. Física, colisiones y trayectorias intactas.
