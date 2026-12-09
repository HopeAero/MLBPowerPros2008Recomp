# Decompilación de Wii: inicio y estado

Inicio: 2 de noviembre de 2026. Copia de trabajo: `D:\MLBPowerPros2008Recomp`.
Objetivo: reconstruir C/C++ que produzca el mismo código PowerPC de `RL8E54`.
Esto se mide aparte del código traducido por Wiicompiled y del rendimiento del port de Switch.

Lecciones de otros proyectos de decompilación con IA y plan propuesto: [decompilacion-con-ia.md](decompilacion-con-ia.md).

## Herramientas

- [decompdecomp](https://github.com/n-delic/decompdecomp), `v1.0.9-alpha.3`,
  commit `e112ea1168a0ca53f6df9f34ca194af909a40254`, en `local/vendor/decompdecomp`.
- Entorno Python 3.12 en su `.venv`, instalado con `uv sync --frozen`.
- Herramientas fijadas por el registro de esa versión en `local/tools/decompdecomp`:
  dtk 1.8.4, binutils 2.42-2, objdiff-cli 3.8.2, sjiswrap 1.2.2, dtk-template,
  m2c y el paquete de compiladores CodeWarrior.
- El usuario aceptó explícitamente instalar y usar CodeWarrior el 2 de noviembre.
  Esa aceptación no se presupone para otras instalaciones.

Abrir la aplicación desde la raíz del proyecto:

```powershell
.\tools\decomp.ps1
```

El launcher usa `local/decomp` como `DECOMP_HOME` y las herramientas locales.
Restaura las variables de entorno al salir. No instala paquetes ni inicia agentes por sí mismo.
La aplicación conserva su edición de desarrollo y su puerto separado del de una instalación global.
Con este home explícito no limpia las configuraciones MCP del usuario.

## Archivos y comprobaciones

Los originales usados son `local/disc/DATA/sys/main.dol` y
`local/disc/DATA/files/ovl_main.rel`. Sus SHA-256 se comprobaron contra el análisis inicial.
La importación parte de `local/images/MLB Power Pros 2008 (USA).iso` e incluye el REL.
La consistencia de estos ejecutables no demuestra que el disco expandido sea un dump Redump;
ver [informe de fase 0](phase0-report.md).

Todo el proyecto generado está en `local/decomp/RL8E54`.
La importación terminó: 183 archivos de trabajo cubren el DOL y el REL.
La aplicación lo registra como `rl8e54`, actualmente con diez funciones coincidentes.
Se desactivó el commit automático inicial: este proyecto no tiene `.git` propio.
Las fuentes reconstruidas, objetos y resultados permanecen privados, excluidos de Git.
No añadir un repositorio Git a ese directorio: la aplicación intenta hacer commits de los matches.

Primeras comprobaciones independientes contra los bytes del DOL:

| Función | Bytes | Resultado |
| --- | ---: | --- |
| `fn_8000A7EC` | 32 | idéntica |
| `fn_8000A80C` | 32 | idéntica |
| `fn_8000AB2C` | 48 | idéntica con `-O4,s` |

Las nueve variantes Wii del paquete coinciden en estas pruebas: **la versión exacta del
compilador sigue sin identificar**. Las dos primeras también coinciden con `-O4,p`;
el bucle de la tercera difiere con esa opción. No extrapolar sus flags a todo el juego.
No tienen relocaciones externas; se compararon sus instrucciones completas, incluidos los
saltos internos. Una variante con un campo incorrecto fue rechazada como control negativo.

Repetir las pruebas privadas:

```powershell
& .\local\vendor\decompdecomp\.venv\Scripts\python.exe .\local\decomp\probes\compiler-survey.py
```

Resultados: `local/decomp/probes/compiler-survey.json`.
Las tres funciones también están en `src/auto/text_80007360.c` dentro del proyecto privado:
compiladas con `-O4,s`, objdiff confirma un 100 % para cada una usando el flujo de
decompdecomp. Resultado: `local/decomp/logs/integrated-matches.json`.
El archivo sigue `NonMatching`, porque sus demás funciones aún no están escritas.
Estas coincidencias no están enlazadas en el ejecutable del port.

El enlazador y el compilador de cada archivo se configuran por separado. Para la
reconstrucción se verificó **GC/2.6 como enlazador**, con objetos de dtk en formato
`.comment` 11. El archivo de los primeros matches conserva explícitamente
**Wii/1.3 y `-O4,s` como compilador**: cambiarlo a GC/2.6 rompe el match del bucle.
Estas son herramientas compatibles demostradas; no identifican de forma única
las versiones históricas con que se compiló cada parte del juego.

## Reparaciones de importación

1. La tabla de punteros del REL en `.data:0x0012752C` se había agrupado con los datos
   posteriores. Se limitó a `0x34` bytes (13 entradas) y se separó el rango siguiente
   en `.data:0x00127560`, tamaño `0x4C`. No se modificó el REL original.
2. El dispatch del switch en `.text:0x003B9DFC` se había separado de sus casos.
   Se declaró hasta `0x003BA570` y se quitaron las falsas funciones interiores en
   `0x003B9E2C` y `0x003B9E30`. Los saltos y la tabla del propio juego sustentan esa unión.
3. El reparador de overlaps de decompdecomp escribía siempre los símbolos del DOL,
   incluso cuando el error procedía de un REL. El parche
   `tools/patches/decompdecomp-rel-overlap.patch` selecciona el módulo correcto e incluye
   un test sintético; no contiene código ni datos del juego.
   También evita reescribir una configuración de análisis idéntica al cambiar de
   enlazador, para no repetir todo el análisis del DOL y REL.

Para reproducir el parche sobre el commit fijado:

```powershell
git -C local/vendor/decompdecomp apply --check D:/MLBPowerPros2008Recomp/tools/patches/decompdecomp-rel-overlap.patch
git -C local/vendor/decompdecomp apply D:/MLBPowerPros2008Recomp/tools/patches/decompdecomp-rel-overlap.patch
```

No aplicarlo otra vez a la instalación actual. La prueba de regresión falló antes del
arreglo; después pasaron los 12 tests de `tests/test_dtksplits.py` y el linter de ambos
archivos modificados.

Después se ejecutó la suite completa de decompdecomp: **1.003 tests pasan, 365 se
omiten y ninguno falla**, en 212,92 segundos. Los omitidos no se cuentan como
compatibilidad validada. Log: `local/decomp/forensics/pytest-full.log`.

Los logs de importación y las copias anteriores de los símbolos están en `local/decomp`.

## Reconstrucción completa verificada

La configuración inicial con enlazadores modernos perdía una entrada de constructores
(`__init_cpp_exceptions`) y desplazaba secciones del DOL. GC/2.6 conserva esa entrada
y reproduce el DOL original. Esto se verificó comparando archivos completos.

En el REL, dtk infería dos relocaciones condicionales hacia el inicio de la propia
función, en `.text:0x0031D80C` y `.text:0x0031D844`. La tabla original tiene 200.212
relocaciones; la reconstruida tenía dos adicionales, sin entradas originales ausentes.
Son saltos internos de la misma sección, cuya distancia no cambia al cargar el REL.
Se excluyeron solo esas dos inferencias mediante `block_relocations`, conservando las
instrucciones originales y todas las demás relocaciones.

Con esos cambios, **ambos archivos reconstruidos son idénticos byte por byte**:

| Archivo | Bytes | SHA-1 verificado contra el original |
| --- | ---: | --- |
| `main.dol` | 2.299.840 | `b759c1ae3aac79cf51b41f2e17cbe1841323670e` |
| `ovl_main.rel` | 11.229.928 | `b64d63327297a1c08304930395b198e6732e982b` |

También coinciden los SHA-256. La comprobación compara los archivos enteros, sin
enmascarar campos ni aceptar diferencias. Evidencia:
`local/decomp/forensics/verified-rebuild.json` y
`local/decomp/forensics/blocked-relocations-build.log`.
La aplicación y `local/decomp/logs/import-result.json` reflejan la reconstrucción idéntica.

La reparación está guardada en `tools/patches/decompdecomp-rl8e54-project.patch`.
Se aplica **al proyecto privado generado en el estado anterior de esta sesión**, después
de las reparaciones de símbolos y de incorporar los tres matches descritos arriba:

```powershell
git apply --directory=local/decomp/RL8E54 --check tools/patches/decompdecomp-rl8e54-project.patch
git apply --directory=local/decomp/RL8E54 tools/patches/decompdecomp-rl8e54-project.patch
```

Ejecutar desde la raíz del repositorio; no volver a aplicarlo a la instalación actual.
El parche contiene únicamente configuración de herramientas y metadatos.
Se probó sobre una copia del estado anterior y reprodujo los tres archivos de
configuración actuales. La reconstrucción usa los objetos del código original para
las funciones pendientes: **esa verificación inicial tenía diez funciones decompiladas;
no representa el juego entero pasado a C/C++**. No se modificó ni midió el rendimiento del port de Switch.

## Continuación y panel visible

Se abrió la ventana `decompdecomp dev` con el proyecto `MLB Power Pros 2008 (Wii USA)`.
Esta versión sirve la interfaz web dentro de su propia ventana; no necesita una
pestaña del navegador. **Overview** contiene el mapa y **Functions → Matched** lista
las coincidencias. **Start agents** configura los ayudantes automáticos; el trabajo
de esta sesión se verificó directamente con el mismo compilador y objdiff del proyecto.

La segunda tanda añadió siete funciones del mismo bloque: dos pares de escrituras,
dos setters de 16 bits, un setter de cuatro campos y dos bucles similares al primero.
Las diez funciones, incluidas las tres anteriores, tienen 100 % en objdiff y suman
320 bytes de código coincidente. Registro: `local/decomp/logs/round2-matches.json`.
La base de datos y `local/decomp/logs/project-measures.json` reflejan ese recuento.
Las fuentes permanecen en `local/`; el archivo aún es `NonMatching` porque contiene
otras funciones pendientes, por lo que este avance no añade código C enlazado al port.


## Autopilot con Luna y Sol

**Configuración vigente, 3 de noviembre:** por petición del usuario, Luna fue
detenida y sustituida por Sol. Quedan tres ayudantes `gpt-6.1-sol#high` más Autopilot.
Los intentos de Luna se conservan. El reparto descrito debajo es el historial inicial.

Activado el 2 de noviembre por petición del usuario, con un ayudante de cada modelo:

- `gpt-6-luna#max`: funciones sencillas, `easiest`, hasta cuatro claims por tanda.
- `gpt-6.1-sol#high`: intentos cercanos al original, `closest`, una función a la vez.
- Autopilot continúa en paralelo. Los ayudantes tienen tandas de cuatro funciones;
  la aplicación gestiona su continuidad y las pausas por límites.

Luna comenzó con esfuerzo medio y se cambió a máximo por petición del usuario.
El ayudante anterior se detuvo antes de iniciar el nuevo; sus intentos siguen guardados.

Ambos ayudantes se comprobaron mediante llamadas reales a `compile_and_diff`:
Luna completó dos coincidencias exactas en la primera tanda y Sol compiló ajustes
sobre una función cercana. El panel ya superó las 324 funciones coincidentes durante
el arranque; consultar **Overview** para el recuento actual. Ese contador de funciones
verificadas es distinto de las métricas de la última reconstrucción completa, que
pueden seguir mostrando el estado anterior. No se ha validado comportamiento nuevo
ni rendimiento del port de Switch con estas funciones.

Las instrucciones del proyecto prohíben publicar o hacer commits del código del
juego y piden conservar los matches y la configuración validada. El reparto por modelo
se comunica mediante `tools/patches/decompdecomp-helper-model.patch`, que añade el
modelo configurado al prompt. Se aplica al mismo commit fijado de decompdecomp;
no debe aplicarse de nuevo a esta instalación. Sus 51 tests de ayudantes y el linter
pasaron; la suite completa citada arriba precede a este pequeño parche.

La copia previa al arranque está en `local/decomp/before-autopilot-20261102-215940`.
Los registros y la base de datos permanecen bajo `local/decomp`. **Agents** muestra
el trabajo de cada ayudante. La ventana puede cerrarse mientras trabajan; para detener
la aplicación y sus ayudantes se usa `./tools/decomp.ps1 stop`. Las sesiones de Codex
consumen la cuota de la cuenta, aunque el panel no calcule un importe en dólares.

## Reanudación del 3 de noviembre

Se repararon declaraciones privadas en ocho archivos generados: tipos locales que
faltaban, un typedef duplicado y dos prototipos usados antes de declararse.
Las copias previas están en `local/decomp/repair-backup-20261103`.
`ninja -k 0 all_source` terminó con código 0. Objdiff conservó al 100 % las 2.376
funciones marcadas como matches exactos antes de la reparación, sin regresiones;
el inventario del panel incluye además otros estados y se mide por separado.
La comparación completa del DOL y el REL reconstruidos contra los originales pasó
byte por byte. Evidencia privada: `local/decomp/logs/repair-match-audit-20261103.json`
y `local/decomp/logs/post-repair-rebuild-20261103.json`.

Se reactivaron Autopilot y los ayudantes Luna (`max`) y Sol (`high`). Las instrucciones
ahora distinguen funciones diferentes de llamadas al compilador y piden leer las
notas antes de repetir un intento fallido. No se probó gameplay ni rendimiento.

## Copia privada para continuar en otra máquina

Desde el 10 de noviembre, por decisión explícita del usuario, el estado completo se guarda
en el repositorio **privado** `HopeAero/MLBPowerPros2008-decomp`. Contiene el proyecto,
el volcado de la base de datos de la app y el parche local de decompdecomp.
Es una excepción a la regla de no subir código derivado del juego, y solo para ese repo:
este repositorio sigue sin código del juego. Copia de trabajo: `local/decomp-repo`.
Guardar con `sync.py export --push`; los pasos de restauración están en su `README.md`.

## Reanudación del 9 de noviembre

Los ayudantes se pararon el 8 de noviembre por el límite de uso de cinco horas de
Claude. Antes de reanudarlos se midió el proyecto sin nadie escribiendo:

- `text_80055620.c` no compilaba: `fn_8005B060` estaba declarada como `s32` en un
  ámbito de bloque y como `void *` en otro y en su definición (error 10563). Se dejó
  `void *` con un cast en la llamada.
- **Una unidad que no compila reabre sus funciones.** La primera medición reabrió 16
  coincidencias de ese archivo; al corregirlo volvieron y aparecieron 6 más que no se
  habían contado. Ante una bajada brusca del recuento, mirar primero `FAILED` en el
  registro de `/api/fork/check`.
- Resultado: **13.224 de 45.081 funciones del juego, 8,11 % del código**. Quedan fuera
  3.090 funciones de bibliotecas de Nintendo apartadas. `main.dol` y `ovl_main.rel`
  reconstruidos siguen siendo idénticos, pero los archivos `NonMatching` se enlazan con
  sus objetos originales: esa igualdad no valida el C de esas unidades.
- Búsqueda de trampas en `src/`: sin `asm`, `opword` ni datos de código incrustados.
  Los 30 usos de `__declspec` o `__attribute__` en los fuentes coincidentes no se
  revisaron uno a uno; los vistos eran `aligned(16)` y `section ".data"`.
- Nueve funciones con coincidencia antigua siguen abiertas (siete de 16 bytes en
  `text_8001A740` y `text_8001D980`, además de `fn_8004E598` y `fn_80056328`).
  Causa sin investigar.

Se reanudaron `claude-opus-high-1` y `claude-sonnet-medium-1` y `-2`: 21 coincidencias
en 440 s, sin reaperturas. Una ventana tan corta no fija un ritmo sostenido.

Conocimiento compartido: ninguna propuesta está aceptada, así que el prompt de los
ayudantes solo muestra propuestas abiertas. Las #5, #6 y #28 esperan la decisión del
usuario en la aplicación. No se probó gameplay ni rendimiento.
