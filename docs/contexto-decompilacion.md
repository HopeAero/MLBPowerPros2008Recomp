# Contexto compartido de decompilación

La decompilación privada de Wii está en `D:/MLBPowerPros2008Recomp/local/decomp/RL8E54`.
Sus coincidencias exactas, los hooks nativos del port y las mediciones de rendimiento
son resultados distintos. Consultar uno no demuestra los otros.

## Fuentes para los ayudantes

- `references/prior-work/INDEX.md`: catálogo revisado de investigación, símbolos
  candidatos y referencias a implementaciones nativas. Las notas `PRIOR-WORK`
  asociadas a funciones conservan los límites de esa evidencia.
- `references/research/INDEX.md`: índice de todos los Markdown de la raíz y de
  `docs/`, con secciones, líneas y SHA-256; conserva las rutas ES/EN por separado.
  Incluye las implementaciones propias de `hle/mlb` de los árboles locales del port
  principal, PC/Switch y optimizaciones de PC. Los árboles pueden diferir.
- Las notas `PRIOR-WORK MD` permiten encontrar secciones por tema o direcciones
  mencionadas. Una dirección mencionada puede ser un dato o una dirección de carga
  del REL: estas notas no la convierten en una función ni calculan su offset.
- Los matches y los intentos guardados siguen siendo los de la aplicación.
  Reutilizarlos antes de iniciar otro intento.

Las instrucciones del proyecto piden consultar estas fuentes antes de trabajar.
Esto facilita el acceso al contexto; no certifica que cada ayudante haya leído
cada documento. Las copias tienen versión: si cambia la investigación, volver a
sincronizar y consultar el original actual antes de confiar en notas históricas.

## Actualizar las referencias

Usar el Python del entorno fijado de decompdecomp, con la aplicación del proyecto
en marcha. La herramienta muestra una previsión sin modificar nada por defecto:

```powershell
$project = 'D:/MLBPowerPros2008Recomp'
$python = "$project/local/vendor/decompdecomp/.venv/Scripts/python.exe"
& $python tools/decomp_context.py --root $project
& $python tools/decomp_context.py --root $project --apply
```

Actualiza el índice general y las referencias nativas; conserva el catálogo
revisado `prior-work` ya importado. No sustituye su importación inicial.
Añade las notas por la API autenticada, conserva las instrucciones existentes y
rechaza exceder el límite de 4.000 caracteres. No modifica fuentes reconstruidas,
estados de funciones, compiladores ni la asignación de ayudantes. Una ejecución
repetida con las mismas fuentes no añade notas duplicadas. Si cambia una fuente,
sus notas anteriores se conservan con su hash; el índice apunta a la copia actual.

La copia SQLite previa y el manifiesto se guardan exclusivamente en
`local/decomp/logs/`. Las fuentes de referencia quedan exclusivamente en el
proyecto privado, nunca en este repositorio.

Comprobaciones de la herramienta:

```powershell
python -m unittest discover -s tools -p test_decomp_context.py -v
```

No hay una optimización del juego implícita en esta sincronización. Para elegir
trabajo útil, consultar las mediciones y pendientes de `docs/traspaso.md`,
`docs/roadmap/rendimiento.md` y la referencia de ingeniería inversa. Una nueva
nativa necesita comparación de comportamiento y una medición comparable antes
de atribuirle ahorro.

## Continuación del 5 de noviembre de 2026

Tres funciones reconstruidas directamente y verificadas al 100 % con el compilador
del proyecto y con objdiff sobre el archivo completo: `0x8004E598` (64 bytes),
`0x80043F64` (80 bytes) y `0x80043F0C` (88 bytes). Los intentos anteriores perdían
el primer argumento de llamadas encadenadas o avanzaban cuatro elementos en una
lista de enteros de 32 bits donde el original avanza uno. Los cuerpos reconstruidos
y sus pruebas permanecen privados en `local/decomp`.

La auditoría encontró seis coincidencias registradas que ya no se reproducían en
el archivo REL `auto/ovl_main/text_0001F874.c`. Una prueba aislada del archivo
completo conservó 13 de sus 19 matches con GC/2.6 o GC/1.3.2 y los 19 con Wii/1.3
o Wii/0x4201_127. Se fijó Wii/1.3 solo para ese archivo; el enlazador sigue siendo
GC/2.6. Esto demuestra compatibilidad, no la identidad del compilador histórico.

El ajuste es reproducible con
`tools/patches/decompdecomp-rl8e54-overlay-compiler.patch`. Desde la raíz de la
copia de D, aplicar **una sola vez** al proyecto privado existente:

```powershell
git apply --directory=local/decomp/RL8E54 --check tools/patches/decompdecomp-rl8e54-overlay-compiler.patch
git apply --directory=local/decomp/RL8E54 tools/patches/decompdecomp-rl8e54-overlay-compiler.patch
```

`ninja -k 0 -j 4 all_source` pasó. El informe completo de objdiff conservó las
3.357 funciones registradas al iniciar la auditoría, sin regresiones, y encontró
nueve coincidencias adicionales en otros archivos. El panel y el informe completo
coincidieron en **3.366 funciones / 99.592 bytes** al cerrar la comprobación.
Las nueve adicionales no se atribuyen al ajuste de este archivo REL.

La comprobación de reconstrucción del DOL y del REL también pasó: ambos archivos
siguen siendo idénticos a sus originales. La reconstrucción todavía usa objetos
originales para archivos `NonMatching`; no significa que todas estas funciones C
estén enlazadas en el port ni en la reconstrucción de Wii.

Evidencia privada: `local/decomp/logs/continue-match-audit-20261105.json`,
`continue-objdiff-final-20261105.json`, `continue-rebuild-result-20261105.json`
y `compiler-check-20261105/`. Los hallazgos y los intentos que siguen sin coincidir
quedaron anotados en la aplicación. Sin prueba de gameplay ni medición nueva de
rendimiento; los ayudantes externos estaban esperando por su límite de uso.
