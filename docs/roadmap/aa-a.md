# Ligas menores: AA y A

*English: [../en/roadmap/minor-leagues.md](../en/roadmap/minor-leagues.md)*

**Estado:** en curso; ingeniería inversa de la fase 1 empezada el 10 de diciembre de 2026 · [Roadmap](../../ROADMAP.es.md)

Pedido del dueño del proyecto (2026-12-10). Cada organización tiene, además de MLB y AAA, un equipo **AA** y uno **A** de 30 jugadores cada uno, en Temporada y en MLB Life, visibles y manejables dentro del juego con su propia interfaz.

## Por qué
- **Realismo:** el juego solo conoce MLB y AAA en 44 casillas por equipo. Los drafteados ocupan esas casillas y la CPU tiene que soltar jugadores para hacer sitio.
- **Límite de ids:** la tabla de jugadores tiene 1686 registros (ids 7001–9000; MLB Life 1498, 9001–12000). Cada camada del draft (hasta 320 prospectos) gasta ids, y las partidas largas se quedan sin ids libres: aparecen prospectos rotos con id 0.

## Decisiones (10 de diciembre de 2026)
- **Almacén nativo, no la tabla del juego.** El juego sigue viendo MLB + AAA en sus 44 casillas y su bloque de guardado no cambia. Los jugadores de AA y A viven en un almacén del runtime con su propio archivo junto a la partida (`<partida>.minors`): no ocupan ids, no los borra la recogida de huérfanos (`fn_1_61148C`) y no cuentan en los márgenes de plantilla. Detalle y alternativas descartadas: `local/analysis/player-table/estudio.md` §5.
- **El draft va a A.** El drafteado sale de la tabla y entra en A de su organización; su id vuelve a la lista de ids libres. Es lo que más ids libera.
- **30 en AA y 30 en A** por organización (unos 1800 jugadores; archivo de ~1 MB).
- **Interfaz dentro del juego desde la primera versión**, con las escenas, listas y texturas del juego (no superposiciones).
- **Paridad con MLB Life:** todo lo que funcione en Temporada tiene que funcionar en MLB Life.

## Fases
1. **Datos** (en curso).
   - Exportar un jugador del juego al almacén: registro de 0xB0 + tabla A (0x18) + B (0xA0) + C (0x84; 0x44 en MLB Life), y darlo de baja con el camino del juego (`0x80B9587C`), que devuelve su id.
   - Importarlo de vuelta como AAA con un id nuevo, con el camino del propio juego (alta, casilla, equipo, contrato).
   - Archivo `.minors` al guardar y al cargar; partida nueva = almacén vacío; una partida sin archivo carga como la original.
   - Ingeniería inversa: `local/analysis/player-table/export-import.md`.
2. **Reglas.** El draft envía a A. Al final de la temporada: ascensos (A → AA → AAA cuando hay hueco en las 44), descensos (los peores de AAA a AA), maduración y retiro por edad en AA y A, y la CPU usando todo eso.
   - **Maduración** (11/12/2026, hecha): el juego hace crecer durante la temporada a los equipos de la CPU (`fn_1_5FB3F0`, fases 4–9) y a los del usuario (puntos, `fn_1_688128`), nunca a AA ni A. AA y A usan la regla de la CPU en el mismo momento (nativo de `fn_1_5FB384`): por organización y nivel, puntaje = estrellas + 2 por una bandera del registro + edad (≤ 22: 5 … 35+: 1), sorteo `random(puntaje + 1)`, y mejoran los 3, 4 o 5 primeros según cómo le va al club, una habilidad cada uno (`fn_1_5FB9B8`, con sus tres fallos corregidos para todos: CPU de MLB/AAA incluida). La organización del usuario también. `MLBPP_MINORS_GROW_TEST=N` hace N pasadas al abrir la pantalla de plantilla para verlo en la ficha.
   - **Reserva de agentes libres en el draft** (11/12/2026, hecha): la clase pide rondas × equipos + 10 prospectos y cada uno necesita un id y un lugar en la bolsa (500). Si no entran, los agentes libres menos buscados (los más viejos, después el sueldo más bajo) esperan el draft en el almacén (nivel de reserva, nunca a la vista) y vuelven a la bolsa al terminar, con id nuevo. Probado con la partida del tester: 279 agentes libres, 144 reservados, 310 prospectos y 10 de 10 rondas, los 144 de vuelta.
3. **Interfaz.** Las listas de AA y A en las pantallas de plantilla del juego y subir o bajar jugadores. Ingeniería inversa: `local/analysis/player-table/ui-aa-a.md`.
4. **Más ids (opcional).** Capacidad de 1686 a 2000 (§5.1 del estudio), si con AA y A siguen faltando.

## Riesgos conocidos
- Un jugador que vuelve del almacén recibe un id nuevo: lo que el juego guarde con el id viejo (historial, premios) se pierde o queda huérfano. La fase 1 lista cada sitio que guarda ids.
- La lista de ids libres puede atascarse (el último id apunta a un registro ocupado) y la bolsa de agentes libres llena borra o pisa jugadores: hay que tratarlo antes de importar.
- MLB Life tiene su propio reparto (`fn_1_4E008C`) y sus constantes.
