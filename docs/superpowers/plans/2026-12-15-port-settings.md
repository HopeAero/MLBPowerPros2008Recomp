# PORT SETTINGS (ajustes dentro del juego): plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Objetivo:** una pantalla PORT SETTINGS dentro del juego con las pestañas del launcher. Se abre desde un renglón
nativo en SYSTEM > OPTIONS del menú principal y, en cualquier modo, con HOME, Vista+Menú o F1.

**Arquitectura:** el modelo de opciones del launcher (`Option`, `Tab`, construir, aplicar, dibujar el panel) sale de
`launcher::Run()` a `launcher_settings.{h,cpp}`. El launcher y la pantalla nueva (`port_settings.{h,cpp}`) lo
comparten. La pantalla se dibuja con ImGui en el estilo del launcher y la engancha `settings_overlay.cpp`. El
renglón nativo usa el mecanismo de `hle/mlb/options_row.cpp`.

**Tecnología:** C++20, SDL3, Dear ImGui (el de Aurora), runtime Wiicompiled. Todo el código va en un parche nuevo,
`tools/patches/wiicompiled-port-settings.patch`, al final de la cadena de `tools/wiicompiled-translate.ps1`.

**Diseño:** `docs/superpowers/specs/2026-12-15-ajustes-en-el-juego-design.md`

## Restricciones globales

- Nombre del renglón y título de la pantalla: `PORT SETTINGS` (en inglés, como el juego; nada de «PC»).
- Textos de la pantalla en ES/EN con `Tr(es, en)` y `[ui] language`, como el launcher.
- Momentos de aplicación, textos exactos: Ahora / Now, Próximo partido / Next game, Temporada nueva / New season,
  Al reiniciar / On restart.
- Teclas de apertura: `SDL_GAMEPAD_BUTTON_GUIDE`; `SDL_GAMEPAD_BUTTON_BACK` + `SDL_GAMEPAD_BUTTON_START` a la vez;
  teclado `SDL_SCANCODE_F1`. F10 sigue abriendo la barra de desarrollo.
- Aviso de la primera vez: «HOME / F1: PORT SETTINGS» durante 6 s; se guarda en `[ui] settings_hint_shown`.
- El launcher no cambia ni de aspecto ni de comportamiento: sus capturas antes y después tienen que ser iguales.
- Ningún material del juego en el repositorio: el nombre del renglón se pinta con `season_glyphs.inc`.
- El código del runtime vive en `local/wiicompiled-mlb/src/runtime` (árbol de trabajo de la cadena). Lo que se
  entrega es el `.patch`, regenerado con `bash local/tmp/regen_patch.sh wiicompiled-port-settings`.
- Compilar: `cmake --build local/wiicompiled-mlb/build --target <objetivo>`. Correr solo los tests nuevos y los que
  toca el cambio (regla del usuario: nada de la suite completa).
- Nada de commits sin permiso del usuario (tarea 6).

## Puntos de revisión

1. **Un cambio «al reiniciar» y cerrar con B:** el diálogo «Reiniciar ahora / Más tarde» tiene que salir siempre.
   Con «Más tarde» el cambio queda guardado en `Config.toml`, sin aplicarse. → test en la tarea 3.
2. **Vista+Menú con la entrada del juego:** el juego no debe recibir Menos y Más (abriría su menú de pausa). El
   detector consume la segunda pulsación y bloquea la entrada en ese mismo cuadro. → test del detector en la tarea 3.
3. **Abrir PORT SETTINGS con la barra F10 o la ventana de salir abiertas:** no se apilan dos capas que capturan la
   entrada. PORT SETTINGS cierra la barra F10 al abrirse, y ESC/B cierran solo la capa de arriba. → tarea 3, paso 7.
4. **Opciones de temporada con una temporada o MLB Life cargada:** si una opción de `NewSeason` se lee en vivo, se
   muestra en gris con su motivo. → tarea 2, paso 6.
5. **Idioma cambiado dentro del juego:** la pantalla se reconstruye en el idioma nuevo y vuelve a la misma pestaña
   y fila (lo mismo que hace el launcher con `g_resume`). → tarea 3, paso 7.

---

### Tarea 1: Sacar el modelo de opciones del launcher

**Archivos:**
- Crear: `runtime/include/launcher_settings.h`, `runtime/src/launcher_settings.cpp`
- Modificar: `runtime/src/launcher.cpp` (`Option` 307–315, `Tab` 582–586, construcción de opciones ~1110–1470,
  `apply` ~1538–1660, dibujo de pestañas y lista dentro del bucle ~1660–2061)
- Modificar: `runtime/CMakeLists.txt` (añadir `launcher_settings.cpp` a WiiCompiled)

**Interfaces que produce:**
```cpp
namespace launcher_settings {
enum class Applies { Now, NextMatch, NewSeason, Restart };
enum class Context { Launcher, InGame };
struct Option {            // el Option actual, más `key` y `applies`/`launcherOnly`
    const char* label; const char* help; std::vector<std::string> choices; int value = 0;
    Applies applies = Applies::Restart; int mod = -1; bool experimental = false;
    bool launcherOnly = false;   // abre carpetas o programas externos
    const char* key = nullptr;   // "seccion.clave" de Config.toml; nullptr en filas de acción
};
struct Tab { const char* name; std::vector<Option> options; const char* footer = nullptr; bool launcherOnly = false; };
struct Model { std::vector<Tab> tabs; /* + lo que hoy usa apply: apis, mods, índices de presets y de AR */ };
struct ApplyResult { bool needsRestart = false; bool languageChanged = false; bool openActionReplay = false; };
struct PanelState { int tab = 0; int row = 0; float scroll = 0.f; };

Model Build(Context context);                       // valores actuales de Config.toml; InGame omite launcherOnly
ApplyResult Apply(Model& model, int tab, int row);  // escribe Config.toml y aplica en vivo lo que es Now
void DrawPanel(Model& model, PanelState& state, float x, float y, float w, float h, float u);
bool IsVisibleIn(const Option& option, Context context);
const char* AppliesLabel(Applies applies);          // Tr("Ahora","Now") ...
}
```

- [ ] **Paso 1: Capturas del launcher antes del cambio**
  Correr `tools/test-launcher.ps1` y sacar capturas con `tools/probe/winshot.py` de cada pestaña (VIDEO, AUDIO,
  CONTROLES, INTERFAZ, MEJORAS, MODS, HERRAMIENTAS), en ES y en EN, en `local/analysis/port-settings/before/`.
- [ ] **Paso 2: Mover `Option`/`Tab` y la construcción de opciones a `launcher_settings::Build`**
  Se mueve tal cual. `restart = true/false` pasa a `applies = Restart/Now` sin cambiar ningún valor todavía. Las
  filas con `mod == kOpenModsFolder`, `kOpenSavesFolder` y los `kOpen*Studio` llevan `launcherOnly = true`;
  HERRAMIENTAS lleva `Tab::launcherOnly = true`. Cada fila de valor recibe su `key` (`"video.fsr"`,
  `"season.universal_dh"`…) con la misma sección y clave que ya escribe `apply`.
- [ ] **Paso 3: Mover `apply` a `launcher_settings::Apply`**
  Devuelve `ApplyResult` en vez de tocar las variables locales `restart`/`languageChanged`/`openActionReplay`.
  `needsRestart` = la opción tiene `applies == Restart`.
- [ ] **Paso 4: Mover el dibujo de pestañas, lista y ayuda a `launcher_settings::DrawPanel`**
  `Run()` sigue dibujando el fondo, el menú principal, la ventana de actualizaciones y la de mods; para la lista
  llama a `DrawPanel`.
- [ ] **Paso 5: Compilar y comparar**
  Run: `cmake --build local/wiicompiled-mlb/build --target WiiCompiled` y después el paso 1 a `after/`.
  Esperado: compila; las capturas de `after/` son idénticas píxel a píxel a las de `before/`
  (`python -I` con PIL `ImageChops.difference(...).getbbox() is None` en cada par).
- [ ] **Paso 6: Navegación del launcher**
  Run: `tools/test-launcher.ps1` (incluye `launcher_nav_probe.inc` y `launcher_controls_probe.inc`).
  Esperado: pasa igual que antes.

### Tarea 2: Clasificar cada opción por momento de aplicación

**Archivos:**
- Modificar: `runtime/src/launcher_settings.cpp` (tabla de clasificación)
- Crear: `runtime/tests/launcher_settings_tests.cpp`; Modificar: `runtime/CMakeLists.txt` (objetivo
  `mkw_launcher_settings_tests`, como `mkw_runtime_config_tests`)

**Interfaces:**
- Consume: `Applies`, `Option::key` (tarea 1)
- Produce: `Applies AppliesForKey(std::string_view key)`, que es la fuente única; `Build` asigna `applies` con ella.

- [ ] **Paso 1: Test que falla**
```cpp
// launcher_settings_tests.cpp
assert(AppliesForKey("video.fsr") == Applies::Now);
assert(AppliesForKey("video.resolution") == Applies::Now);
assert(AppliesForKey("audio.volume") == Applies::Now);
assert(AppliesForKey("video.shadows") == Applies::NextMatch);
assert(AppliesForKey("video.crowd") == Applies::NextMatch);
assert(AppliesForKey("season.universal_dh") == Applies::NewSeason);
assert(AppliesForKey("graphics.api") == Applies::Restart);
assert(AppliesForKey("video.msaa") == Applies::Restart);
assert(AppliesForKey("ui.language") == Applies::Restart);
assert(AppliesForKey("unknown.key") == Applies::Restart);   // lo no comprobado se reinicia
```
  (Las claves exactas son las que la tarea 1 sacó de `apply`; el test usa esas.)
- [ ] **Paso 2: Correr y ver que falla**
  Run: `cmake --build local/wiicompiled-mlb/build --target mkw_launcher_settings_tests && local/wiicompiled-mlb/build/mkw_launcher_settings_tests`
  Esperado: no compila (`AppliesForKey` no existe).
- [ ] **Paso 3: Implementar `AppliesForKey` como tabla estática `{key, Applies}`**
  - **Now:** las de `restart = false` de hoy (pantalla, resolución, aspecto, FPS, volumen, silencio, FSR, filtrado,
    calidad, rellenar, interpolación, mipmaps).
  - **NextMatch:** sombras, público, FOV de juego, reflejos.
  - **NewSeason:** seasons, universal_dh, modern_leagues, modern_postseason, two_way.
  - **Restart:** el resto, y cualquier clave que no esté en la tabla.
- [ ] **Paso 4: Correr el test**: pasa.
- [ ] **Paso 5: Comprobar las de NextMatch y NewSeason en el juego**
  Con una sonda corta desde un estado guardado (F5/F7, `MLBPP_DEBUG`): cambiar sombras con el juego abierto y ver
  que el partido siguiente las usa. Para cada opción de NewSeason, buscar dónde la lee el runtime
  (`grep RuntimeConfigFile::<Getter>`). Si alguna se lee fuera de la creación de la temporada, anotarla para el
  paso 6. Lo que no se confirme pasa a `Restart` en la tabla y en el test.
- [ ] **Paso 6: Bloqueo de NewSeason con una temporada cargada**
  Añadir `bool LockedNow(const Option&)`: es `NewSeason`, la opción está en la lista del paso 5 y hay una temporada
  o una partida de MLB Life cargada (el estado que ya usa `debug_console` con `state`). `DrawPanel` la muestra en
  gris con la ayuda «Se cambia sin una temporada cargada» / «Change it with no season loaded». Test: una `Option`
  con esa clave y el indicador de temporada cargada → `LockedNow` es true.

### Tarea 3: La pantalla PORT SETTINGS dentro del juego

**Archivos:**
- Crear: `runtime/include/port_settings.h`, `runtime/src/port_settings.cpp`
- Modificar: `runtime/src/settings_overlay.cpp` (`HandleEvents` ~1665, `ApplyInputBlockState` 1598, el dibujo por
  cuadro donde se llama `DrawTopBar`)
- Modificar: `runtime/src/launcher.cpp` + `launcher.h` (`RelaunchToLauncher()`)
- Modificar: `runtime/include/runtime_config.h` (`SettingsHintShown(bool)` / `SetSettingsHintShown(bool)`, `[ui]
  settings_hint_shown`)
- Test: `runtime/tests/launcher_settings_tests.cpp` (combo y cierre), `runtime/tests/runtime_config_tests.cpp`
  (indicador del aviso)

**Interfaces:**
- Consume: `launcher_settings::Build(Context::InGame)`, `Apply`, `DrawPanel`, `AppliesLabel` (tareas 1 y 2)
- Produce:
```cpp
namespace port_settings {
void Open(); void Close(); bool IsOpen();
void HandleSdlEvent(const SDL_Event& e);   // F1, GUIDE, BACK+START; B/ESC cierran
void Draw();                               // panel + diálogos + aviso de la primera vez
// pura, para test: true cuando la segunda tecla de la combinación baja con la primera sostenida
bool ComboFired(bool backHeld, bool startHeld, bool backDownNow, bool startDownNow);
enum class CloseChoice { None, RestartNow, Later };
bool CloseNeedsPrompt(bool anyRestartPending);   // = anyRestartPending
}
namespace launcher { bool RelaunchToLauncher(); }  // como Relaunch() pero sin WIICOMPILED_SKIP_LAUNCHER
```

- [ ] **Paso 1: Tests que fallan**
```cpp
assert(port_settings::ComboFired(true, false, false, true));   // Back sostenido, Start baja
assert(port_settings::ComboFired(false, true, true, false));   // al revés
assert(!port_settings::ComboFired(false, false, false, true)); // solo Start: es del juego
assert(port_settings::CloseNeedsPrompt(true));
assert(!port_settings::CloseNeedsPrompt(false));
```
  Y en `runtime_config_tests.cpp`: escribir `SetSettingsHintShown(true)`, volver a cargar y leer true; sin la clave,
  `SettingsHintShown(false)` devuelve false.
- [ ] **Paso 2: Correr y ver que fallan** (`mkw_launcher_settings_tests`, `mkw_runtime_config_tests`): no compilan.
- [ ] **Paso 3: Implementar `port_settings`**
  - `Open()` construye `Build(Context::InGame)`, cierra la barra F10 si estaba abierta y llama a
    `ApplyInputBlockState()`.
  - `Draw()` pinta encima de la imagen del juego un velo oscuro y el panel del launcher (`DrawPanel`), con el título
    PORT SETTINGS y, en la línea de ayuda, el `AppliesLabel` de la fila elegida.
  - Abajo, dos botones: «Volver al launcher» y «Cerrar».
  - Al aplicar una fila se acumula `needsRestart`. Al cerrar con algo pendiente, diálogo «Reiniciar ahora» /
    «Más tarde» / «Volver». «Reiniciar ahora» y «Volver al launcher» avisan antes: «Se perderá lo que no hayas
    guardado».
  - `languageChanged`: se reconstruye el modelo y se conserva `PanelState`.
  - `openActionReplay`: abre el `g_actionReplayBrowser` que ya existe.
- [ ] **Paso 4: Pausa**
  La entrada se bloquea siempre (`ApplyInputBlockState` incluye `port_settings::IsOpen()`). Para que el juego no
  avance, buscar si existe un punto donde detener al invitado al final del cuadro (el que usa `save_state` para
  guardar entre cuadros). Si existe, mantenerlo detenido mientras la pantalla esté abierta. Si no, entregar solo el
  bloqueo de entrada y anotarlo en el traspaso como pendiente. No inventar un mecanismo nuevo de hilos en esta tarea.
- [ ] **Paso 5: Enganchar en `settings_overlay`**
  En `HandleEvents`, antes de pasar el evento al juego: `port_settings::HandleSdlEvent(ev->sdl)` para F1, GUIDE y
  BACK+START, con `ComboFired` sobre el estado de los botones de SDL. En el dibujo por cuadro: `port_settings::Draw()`
  después de `DrawTopBar()`.
- [ ] **Paso 6: Aviso de la primera vez**
  Si `!SettingsHintShown(false)`, el primer cuadro con el invitado en marcha muestra 6 s el cartel «HOME / F1: PORT
  SETTINGS» abajo a la derecha, en el estilo del launcher, y llama a `SetSettingsHintShown(true)`.
- [ ] **Paso 7: Correr los tests (pasan) y probar en el juego**
  Run: los dos objetivos de test; después `cmake --build ... --target WiiCompiled`.
  Probar con capturas PrintWindow (`tools/probe/winshot.py`) y las teclas de verdad (memoria: mouse_event/SendKeys):
  - F1 abre y ESC cierra.
  - Con la barra F10 abierta, F1 la cierra y abre PORT SETTINGS; ESC cierra solo PORT SETTINGS.
  - Cambiar FSR: cambia al momento.
  - Cambiar el idioma: la pantalla vuelve en inglés, en la misma fila.
  - Cambiar un mod y cerrar: sale el diálogo; «Más tarde» deja `Config.toml` escrito.
  - «Volver al launcher» abre el launcher.
  - El aviso sale una sola vez.
  - F1 y Vista+Menú la abren en MLB Life, en Temporada y en pleno partido (un estado guardado de cada uno). En el
    partido, el juego no abre su pausa por la combinación.
  - Con un mando Xbox, Guide puede abrir la Xbox Game Bar de Windows. Si la abre, se anota en la ayuda de la
    pantalla y en el traspaso que en Xbox se usa Vista+Menú; no se intenta desactivar la Game Bar.

### Tarea 4: Renglón nativo PORT SETTINGS en SYSTEM > OPTIONS (menú principal)

**Archivos:**
- Modificar: `runtime/src/hle/mlb/options_row.cpp` (y su registro de natives)
- Modificar: `docs/ingenieria-inversa.md` («Opciones de la temporada»: la pestaña elegida y cómo se engancha el A)

**Interfaces:**
- Consume: `port_settings::Open()` (tarea 3)
- Produce: nada para otras tareas.

- [ ] **Paso 1: Investigar (rea + decomp)**
  - Cantidades por pestaña: `0x80D2ADA8` = {18, 17, 14}, con 18 de capacidad. La pestaña 1 tiene una fila libre.
  - Confirmar qué pestaña es la 1, que la escena 0x12D del menú principal la muestra, y qué función maneja A sobre
    una fila (vecina de `0x80BC57B0` / `0x80C15240`).
  - Anotarlo en `docs/ingenieria-inversa.md`.
- [ ] **Paso 2: Añadir la fila**
  Igual que CONTRACTS: entrada en `lbl_1_rodata_42240` para la pestaña 1, nombre «PORT SETTINGS» pintado con
  `season_glyphs.inc` en la zona libre del atlas del pack 0x139. Fila sin valor: no dibuja valor; Izquierda y
  Derecha no hacen nada.
- [ ] **Paso 3: A sobre la fila → `port_settings::Open()`**
  Mientras la pantalla está abierta, el menú del juego no recibe la entrada (ya lo garantiza la tarea 3).
- [ ] **Paso 4: Catálogo de natives**
  Run: `python -I tools/native_catalog.py`. Esperado: regenera `docs/funciones-nativas.md` y
  `docs/en/native-functions.md`; `--check` pasa.
- [ ] **Paso 5: Probar en el juego**
  Menú principal > SYSTEM > OPTIONS: la fila aparece con el nombre limpio, A abre PORT SETTINGS y, al cerrar,
  OPTIONS sigue funcionando (OK guarda, las otras filas cambian). La pestaña Season (18 filas) no cambia. Capturas
  PrintWindow.

### Tarea 5: Parche, comprobaciones y documentación

**Archivos:**
- Modificar: `tools/wiicompiled-translate.ps1` (añadir `'wiicompiled-port-settings'` al final de la cadena)
- Crear: `tools/patches/wiicompiled-port-settings.patch`
- Modificar: `docs/traspaso.md`, `docs/en/...` (espejos que toque), `tools/site/roadmap.json` (entrada `doing`, ES y EN,
  para jugadores)

- [ ] **Paso 1: Regenerar el parche**
  Run: `bash local/tmp/regen_patch.sh wiicompiled-port-settings`. Esperado: «full chain == working tree» y
  «reverse check ok».
- [ ] **Paso 2: Comprobación de datos del juego**
  Run: `python -I tools/check_no_game_data.py --all`. Esperado: sale con 0.
- [ ] **Paso 3: Documentación**
  En el traspaso, una sección nueva con qué se hizo, cómo se abre, qué falta (la pausa, si quedó pendiente; Switch)
  y las sondas usadas. Explicar la pantalla para jugadores en `docs/` y su espejo `docs/en/`, si existe una página
  de controles del launcher (`docs/en/launcher-controls.md` y su versión ES). Añadir al roadmap «PORT SETTINGS:
  ajustes dentro del juego».
- [ ] **Paso 4: Página pública**
  Run: `python -I tools/site/build.py` y revisar `local/site/index.html`. Publicar (`--publish`) solo junto con el
  commit, en la tarea 6.

### Tarea 6: Commit (con permiso del usuario)

- [ ] **Paso 1:** Preguntar al usuario. Con su permiso: commit del parche, la cadena, los docs y el roadmap; los
  parches pendientes `wiicompiled-tex-copy-filter` y `wiicompiled-present-mailbox` van en commits aparte, si
  para entonces el usuario los confirmó. Después, `python -I tools/site/build.py --publish`.
