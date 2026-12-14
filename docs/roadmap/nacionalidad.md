# Nacionalidad de los jugadores (análisis, sin programar)

Estado: análisis del 11 de diciembre de 2026. Nada implementado. EN: `docs/en/roadmap/nationality.md`.

## Objetivo
Un país por jugador. Primero para **mostrarlo** (bandera en la ficha del jugador y en la lista del draft); después
para **filtrar y buscar** por país, darle país a los **jugadores generados** y, más adelante, un **modo tipo WBC**
(selecciones por país).

Decisiones del usuario: el país de los jugadores reales sale de **PowerUp+**; la bandera se muestra en la **ficha del
jugador** y en la **lista del draft**.

## Dónde guarda el juego a los jugadores
- **Registro de 0xB0 bytes** por jugador (nombre, número, posición, mano/lado, apariencia, habilidades, lanzamientos,
  nacimiento, años en mayores, estadísticas de la carta), campos de pocos bits. `fn_1_2ECBA0` (`0x808621F4`) da el
  registro por id. Bloques de ids: 1–1300 roster base, 4001–5000 Success, 7001–9000 Temporada, 9001–12000 MLB Life.
- **Tablas por id:** A (0x18: equipo, sueldo, estrellas, banderas), B (0xA0), C (0x84; 0x44 en MLB Life) y la ficha
  (mapa, `0x80B2D27C`).
- En disco: la partida (`pm3usse0.dat` en Temporada); el roster de fábrica en `game_data.pack`.
- **No hay campo de país.** El registro no se puede agrandar (0xB0 fijo en juego, partidas y `game_data.pack`); los
  bits sin nombre no están probados como libres y PowerUp+ podría pisarlos.
- **Decisión:** campo propio del recomp, fuera del registro.

## PowerUp+
- Ya conoce el país de nacimiento: al generar rosters desde estadísticas consulta la API de MLB
  (`Fetchers/MLBStatsApi/PeopleResults.BirthCountry`, `PlayerGenerationData.BirthCountry`), pero solo lo usa para
  adivinar el tono de piel (`ComplexionGuesser` con `CountryAndComplexion_Library.csv`) y lo descarta.
- `Entities/Players/Player.cs` no tiene campo de país.
- Haría falta (en `tools/patches/powerupplus-2008.patch`, GPLv3):
  - campo `Nationality` en `Player`, guardado en su base de datos;
  - el generador lo llena desde `BirthCountry`;
  - selector en el editor;
  - autocompletar el roster 2008 importado (que llega sin país) con el buscador por nombre que ya tiene
    (`MLBLookupService`), revisando homónimos;
  - export: un archivo extra en el zip «MLB Power Pros 2008 Mod» (p. ej. `nationality.json` por jugador del roster),
    sin tocar el `.dat` (formato de la partida de 2007, sin espacio).

## Recomp
- **Al cargar el mod:** el runtime ya convierte el `.dat` al arrancar; ahí se lee el archivo de países y se asocia a
  los ids del roster base (1–1300).
- **Ingeniería inversa pendiente:** cómo pasan esos ids a Temporada (7001–9000) y MLB Life (9001–12000) al empezar
  una partida (desplazamiento fijo o copia con otro orden).
- **Durante la partida:** archivo junto a la partida (como `.minors`) que siga al jugador en cada cambio de id:
  bajadas/subidas de AA/A (ya controladas), draft (al generado se le da país), retiros (el juego reutiliza el id).
- **Prospectos generados:** país asignado en `fn_1_5E10F4` (decompilada) con un reparto parecido al de la MLB (EE. UU.,
  Rep. Dominicana, Venezuela, Puerto Rico, Cuba, México, Japón, Corea…).
- Debe funcionar igual en MLB Life.

## Mostrarlo
- **Ficha:** `fn_1_5772C4` → `fn_1_D0C8` (decompiladas). **Fila del draft:** `fn_1_644F18` (99 %): edad, mano/lado
  (dibujo `[lanza*3 + batea]` en +0x37D0), 5 estrellas (+0x37D4), piel (+0x37E8), gráfico de habilidades.
- Ninguna tiene lugar para una bandera. Interfaz nativa (sin ventanas encima): reutilizar un nodo del layout u otro
  oculto, con la bandera como dibujo de atlas (como los rótulos AA/A). Falta ingeniería inversa del layout.
- **Banderas:** arte propio generado (nunca de un juego), unos 20 países para MLB y 16–20 para un WBC; del alto de una
  estrella. Sin país: sin bandera.

## Después
- Filtros y búsqueda por país: directo una vez exista el campo.
- **WBC:** el campo es la base (selecciones = filtrar por país). El modo (formato, grupos, uniformes, estadios, menús)
  es un proyecto aparte. De MLB Power Pros 2009 no se puede incluir nada (código, arte ni datos); a lo sumo leer
  datos del disco de 2009 del propio jugador, a estudiar.

## Riesgos
- Cambios de id: si se escapa un camino de alta, baja o reutilización, el país queda en otro jugador.
- Rosters viejos o de otros modders sin país: la interfaz debe tolerarlo.

## Orden propuesto
1. Ingeniería inversa: ids base → Temporada / MLB Life; layout de la ficha y de la fila del draft.
2. PowerUp+: campo, autocompletado, editor, export.
3. Recomp: lectura del mod, archivo de la partida, seguimiento de ids, país de los generados.
4. Banderas y su dibujo en ficha y draft.
5. Filtros y búsqueda; después el WBC.
