# Ajustes dentro del juego (diseño)

Fecha: 2026-12-15. Estado: listo para aprobar.

## Intención

Un tester pidió poder volver al launcher después de jugar para cambiar mods y ajustes. Lo que quiere en realidad es
lo que ofrecen los ports de Zelda, Mario Galaxy o Dragon Ball: cambiar gráficos, mejoras y mods **sin salir del
juego**. Tiene que ser fácil de encontrar para cualquier jugador, con mando y sin teclado, y en español o inglés.

Hoy esos ajustes viven en el launcher (`runtime/src/launcher.cpp`). Dentro del juego solo está la barra F10
(`settings_overlay.cpp`), que es de desarrollo: solo en inglés, se abre con teclado y tiene aspecto técnico.

## Objetivos

- Una pantalla AJUSTES dentro del juego con las pestañas del launcher: VIDEO, AUDIO, CONTROLES, INTERFAZ, MEJORAS y
  MODS. Mismas opciones, mismos textos (ES/EN según `[ui] language`) y mismo estilo visual que el launcher.
- Dos formas de abrirla:
  1. **Nativa, en el menú principal (decisión del usuario):** un renglón nuevo en SYSTEM > OPTIONS del menú
     principal (escena 0x12D), con su nombre pintado como los del juego. Con A se abre la pantalla.
  2. **Botón, dentro de los modos (decisión del usuario):** en MLB Life, Temporada, Exhibición, Success y el
     resto de modos, incluido el partido, se entra con el botón HOME (Guide en Xbox / PS en PlayStation /
     Home del Wii Remote), con Vista+Menú (Back+Start) a la vez como alternativa, y con F1 en el teclado.
- Mientras está abierta, el juego queda en pausa y no recibe la entrada.
- Cada opción indica cuándo se aplica: **ahora**, **próximo partido** o **al reiniciar**. Si hay cambios que piden
  reiniciar, al cerrar se ofrece «Reiniciar ahora» (avisando de que se pierde lo no guardado) o «Más tarde».
- Un botón **Volver al launcher**, que cierra el juego y abre el launcher, con el mismo aviso.
- Un aviso breve la primera vez que se juega: «HOME / F1: ajustes».

## Fuera de alcance

- HERRAMIENTAS (los estudios, el editor de plantillas, las actualizaciones): se quedan en el launcher.
- La barra F10 de desarrollo sigue como está.
- Switch: en otra rama. El diseño no debe impedirlo (ImGui, mando), pero no se porta ahora.

## Lo que no puede pasar

- Que el launcher cambie de comportamiento o de aspecto por la refactorización.
- Que haya dos listas de opciones que se desincronicen: una opción nueva en el launcher tiene que aparecer sola dentro
  del juego.
- Que la pantalla imite pantallas del juego con ImGui: se ve como el launcher, no como una copia del juego. Lo único
  con aspecto del juego es el renglón de SYSTEM > OPTIONS, pintado en su atlas.
- Usar material del juego en el repositorio: el nombre del renglón sale de una imagen original.
- Cambiar una opción en vivo que deje el juego en un estado roto: ante la duda, se marca «al reiniciar».

## Enfoques considerados

- **A. Todo nativo en los menús del juego:** cada opción como renglón del juego, pintada y maquetada. Muy costoso
  para unas 30 opciones, con pocas por pantalla y frágil. Descartado.
- **B. La pantalla del launcher dentro del juego, abierta con un botón:** barata y sin duplicar opciones, pero no se
  encuentra desde los menús del juego.
- **C. Mezcla (elegido por el usuario):** B más un renglón nativo en SYSTEM > OPTIONS que abre la misma pantalla. Se
  encuentra donde el jugador la busca, y todo el contenido sale de un solo sitio.

## Diseño

### 1. Separar el modelo de opciones del launcher

`launcher::Run()` construye las opciones (`Option`, `Tab`), las aplica (`apply`) y las dibuja dentro de una sola
función de unas 1000 líneas. Se separa en `launcher_settings.{h,cpp}`:

- `BuildTabs()`: las pestañas y opciones con su valor actual de `Config.toml`.
- `ApplyOption(tab, index)`: escribe en `Config.toml` y, si la opción es en vivo, la aplica (las mismas llamadas que
  hoy usan `settings_overlay`, `main.cpp` y `InitializeRuntimeSettings`).
- `DrawSettingsPanel(...)`: las pestañas, la lista, la ayuda y la navegación con mando y teclado.

El launcher pasa a usar estas piezas sin cambiar nada visible. La verificación es comparar capturas antes y después
(`tools/test-launcher.ps1` + `tools/probe/winshot.py`).

### 2. Cuándo se aplica cada opción

`Option::restart` (bool) pasa a ser `Option::applies` = `Now | NextMatch | NewSeason | Restart`. Punto de partida:

- **Ahora:** lo que hoy ya tiene `restart = false` (pantalla, resolución, aspecto, FPS, volumen, silencio, FSR,
  filtrado, calidad, rellenar, interpolación, mipmaps), más el resto de AUDIO y lo que `settings_overlay` ya cambia
  en vivo.
- **Próximo partido:** sombras, público y opciones de cámara de VIDEO. Hay que confirmarlo una a una.
- **Temporada nueva** (cuarta categoría): las MEJORAS de temporada (seasons, universalDh, modernLeagues,
  modernPostseason, twoWay), que se aplican al crear una temporada, igual que en el launcher. Hay que comprobar que
  ninguna se lea en vivo durante una temporada cargada; si alguna se lee, queda bloqueada (gris, con su motivo)
  mientras haya una temporada o una partida de MLB Life cargada. *(Decisión mía.)*
- **Al reiniciar:** API gráfica, Wii Remote, idioma, MSAA, mods de estadios y de plantillas, y cualquier opción
  sin comprobar.

### 3. La pantalla dentro del juego

- Qué filas entran *(decisión mía)*: todas las de valor. De las acciones, entra CÓDIGOS ACTION REPLAY (con su editor;
  los códigos marcados «al reiniciar» salvo que se compruebe que se aplican en vivo). Las que abren carpetas o
  programas externos (PARTIDAS EN USO, abrir la carpeta de mods) se ocultan dentro del juego. HERRAMIENTAS queda
  fuera entera, incluido JUGADORES DEL ROSTER. `BuildTabs()` marca cada fila como «solo launcher» o no, y la pantalla
  del juego filtra por esa marca.

- Se dibuja con ImGui sobre el juego, con las fuentes y el estilo del launcher (`LoadFonts()` ya se llama dentro del
  juego para los botones de contraseña), encima de un fondo oscurecido y desenfocado de la imagen del juego.
- Pausa: el juego no avanza mientras está abierta (el mecanismo que use F10 o los estados guardados para detener al
  invitado; lo decide quien lo construya) y la entrada no llega al juego.
- B o Escape cierran. Al cerrar con cambios «al reiniciar» pendientes: diálogo «Reiniciar ahora» / «Más tarde».
- **Volver al launcher:** igual que `Relaunch()` pero sin `WIICOMPILED_SKIP_LAUNCHER`.

### 4. El renglón nativo en SYSTEM > OPTIONS

- Se usa el mecanismo de `hle/mlb/options_row.cpp`: un renglón propio con su nombre pintado en el atlas del pack
  0x139. Este renglón no tiene valor: con A abre la pantalla.
- Pestaña: la que tenga una fila libre. La de Temporada ya está llena (18/18); según la tabla de cantidades
  {18, 17, 14}, la pestaña 1 tiene una. Una pestaña general vale, porque es un ajuste general *(decisión mía)*.
- Solo hace falta en el menú principal. MLB Life (escena 353) no lleva renglón: allí y en los demás modos se entra
  con el botón o la tecla (decisión del usuario). Si la escena 0x12D también se abre desde dentro de un modo, el
  renglón puede aparecer ahí sin problema.
- Texto del renglón: **PORT SETTINGS** (decisión del usuario: nada que diga «PC», para que sirva en otras consolas). El juego está en inglés. La pantalla lleva el mismo título.

### 5. Material gráfico

No hace falta ninguna imagen nueva *(decisión mía)*: el nombre PORT SETTINGS se pinta con `season_glyphs.inc`, el
juego de letras original con el que ya se pintan CONTRACTS, RETIRE AGE y los demás renglones propios, así que
combina con ellos. La pantalla usa el estilo del launcher, que también es material propio. Si más adelante hace
falta un gráfico (por ejemplo, un icono para el aviso), se pide a Gemini Nano Banana con fondo magenta y se procesa
como `tools/menu_label.py`.

### 6. Aviso la primera vez

Un cartel pequeño en una esquina durante unos 6 s en la primera partida: «HOME / F1: ajustes». Se guarda en
`[ui] settings_hint_shown`.

## Lo que queda a quien lo construya

- El mecanismo de pausa del invitado y de corte de la entrada.
- En qué pestaña de SYSTEM > OPTIONS va el renglón, y cómo se engancha el A.
- La lista definitiva de «próximo partido», comprobando cada opción con una sonda corta.
- Qué botón queda libre en cada esquema de mando: HOME no debe estar asignado a nada del juego; si lo está, se usa
  solo Vista+Menú.

## Verificación

- Launcher: capturas antes y después, idénticas; `tools/test-launcher.ps1`.
- Dentro del juego: abrir con HOME, F1 y el renglón de OPTIONS, en el menú y en un partido; cambiar una opción en
  vivo (FSR), una de próximo partido (sombras) y una de reinicio (un mod), y comprobar cada una. Volver al launcher.
  Capturas con PrintWindow.
- Menú principal: el renglón aparece y abre la pantalla. MLB Life, Temporada y un partido: HOME, Vista+Menú y F1 la abren.
