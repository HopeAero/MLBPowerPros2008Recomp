# PORT SETTINGS v2: capa en partido y escena nativa (diseño)

Fecha: 2026-12-15. Sustituye el aspecto de la pantalla de `2026-12-15-ajustes-en-el-juego-design.md`. Ese diseño
sigue valiendo para el modelo de opciones, cuándo se aplica cada una, la vuelta al launcher y el botón del menú
principal.

## Por qué

El panel actual (el del launcher dentro del juego) funciona, pero al usuario no le gusta su estilo dentro del juego.
Decisiones del usuario:

- **Menús:** una escena nativa con el estilo de OPTIONS del juego.
- **Partido:** una capa propia translúcida, para ver al momento cómo afecta cada cambio.

## Parte 1: la capa (se abre con L3 + R3, Guide o F1 en cualquier momento)

### Aspecto

Maqueta de referencia: `local/analysis/port-settings/mock/partido_v2.png`.

- **Panel:** lateral derecho, unos 600 px a 1080p, a escala con la ventana.
  - Fondo azul marino translúcido (alfa ≈ 0,55), sin oscurecer ni desenfocar el juego.
  - Esquinas redondeadas, borde fino claro y franja dorada a la izquierda.
- **Cabecera:** «PORT SETTINGS» y la etiqueta roja «EN PARTIDO / IN GAME». Esa etiqueta sale solo en un partido; en
  los menús no lleva etiqueta.
- **Pestañas IMAGEN · AUDIO · CONTROL**, en píldoras; L/R (o Q/E) cambian de pestaña.
- **Renglones nombre / valor.** El elegido va resaltado en dorado, con ◀ ▶ alrededor del valor.
  - Izquierda/derecha cambian el valor y lo aplican al instante: no hay OK.
- **Sin textos de ayuda** (decisión del usuario: no caben). Abajo solo las pistas de botones: cambiar, sección y
  cerrar (B / ESC).
- **Idioma:** el del launcher (ES/EN), con tildes; la fuente es la del launcher. Estilo propio, sin arte del juego.

### Contenido (todo se aplica al momento)

- **IMAGEN:**
  - Resolución interna, Calidad, Escalado (FSR 1), Filtrado de texturas, Mipmaps.
  - Forzar 16:9, Llenar pantalla, Interpolación, Pantalla (ventana / sin bordes / completa).
  - Filtro de copia y Mostrar FPS.
  - Si se pueden releer sin peligro, también Sombras, Público, Cámara de jugada y Reflejos. Hoy
    `hle/mlb/gfx_options.cpp` los lee una sola vez; investigarlo, y si alguno no es seguro en vivo, queda fuera de la
    capa.
- **AUDIO:**
  - Volumen general, Música, Efectos, Interfaz y Voces (0–100 %, de 10 en 10).
  - Silenciar.
  - Bajar la música con otro reproductor.
- **CONTROL:**
  - Un renglón por cada acción del juego con el botón del mando asignado, por ejemplo «A → Cruz».
  - Con A sobre un renglón: «Pulsa el botón nuevo…». La captura no deja pasar la pulsación al juego ni a la capa, y
    se cancela sola a los ~5 s.
  - Al final: Restablecer (la asignación por defecto) y Vibración Sí/No.
  - Abrir (L3 + R3, Guide) y cerrar (B / ESC) la capa no cambian aunque se reasignen esos botones.
  - Usar el mismo mecanismo de reasignación que ya funciona en vivo en F10 (`settings_overlay.cpp`: `BeginRebind`,
    `CompleteRebind`, `InputBindings`).

### Comportamiento

- Mientras está abierta, la entrada no llega al juego. El juego sigue corriendo: no hay pausa real (ver el diseño
  anterior).
- Se conserva lo ya resuelto:
  - Esperar a que se suelte la tecla que la abrió.
  - No dejar pasar al juego la tecla que la cierra.
  - No abrirse sobre el diálogo de salida.
  - El B o el HOME de un Wii Remote real la cierran.
- Los valores se guardan en `Config.toml` al cambiarlos, con los mismos setters que el launcher.

## Parte 2: la escena nativa (más adelante; desde los menús)

- **Qué es:** una copia de OPTIONS (escena `0x12D`): título PORT SETTINGS, OK/CANCEL, pestañas con L/R
  (VIDEO · AUDIO · CONTROLS · ENHANCEMENTS · MODS), renglones de dos columnas y la ayuda abajo.
- **Contenido:** todo lo del launcher, incluidas las opciones que piden reiniciar. CONTROLS lleva un renglón que abre
  la capa en su pestaña CONTROL.
- **Cómo se abre:** desde el botón 13 del menú principal, y con la combinación cuando se está en un menú.
- **Idioma:** inglés (el juego está en inglés y su fuente seguramente no tiene tildes). El usuario puede cambiarlo.
- **Al guardar:** se aplica con OK, y si hace falta reiniciar se pregunta.
- **Mientras tanto,** el botón 13 sigue abriendo el panel completo actual.

## Parte 3: iconos de botones del juego (decisión del usuario, 2026-12-15)

- **Qué cambia:** las ayudas del juego («Ⓐ ADVANCE Ⓑ BACK…») muestran los iconos del mando del jugador. Cada icono es
  el botón físico al que está asignada esa acción.
- **Un solo enganche:** `0x805D4DE0`, que elige el icono para todo el juego. La investigación está en
  `local/analysis/button-prompts/informe.md`.
- **Iconos por tipo:**
  - **PlayStation:** el atlas de PS2 que ya está en el disco (`env_common` `0xA2EE0`).
  - **Xbox:** iconos propios hechos con `tools/assets/buttons_xbox.png`, en el mismo orden que el atlas de PS2.
  - **Wii:** los iconos originales del juego.
- **Opción nueva «Iconos de botones / Button icons»:** Automático (según el mando conectado; con teclado o mando de
  Nintendo, los originales) / PlayStation / Xbox / Wii (originales).
  - Se guarda en `[ui] button_icons = "auto" | "playstation" | "xbox" | "wii"`.
  - Va en el launcher (CONTROLES), en la escena nativa (AUDIO/CONTROL) y en la capa (CONTROL).
  - Se aplica al momento.
- **Corregir:** el nombre de los botones por defecto del launcher pasa a ser «Automático».
